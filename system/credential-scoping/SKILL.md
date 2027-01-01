---
name: credential-scoping
display_name: 凭据按目的释放
version: 1.23.55
agent_created: true
module: SI
modules: SI
description: 规范令牌/API key 的作用域与释放：按目的地一次性释放、条件撤销、登出影响核对、缓存键剥离客户端元数据。适用：处理登录态、OAuth/API key、排查登出后仍请求或串账号旧 token。不适用：单份技能静态安全扫描（转 skills-security-check）。
---
# 凭据按目的释放
**一句话结论：令牌不该"发给调用方"，而该"按目的地一次性释放"——调用方拿到的是可直接发送的头，不是可以乱用的字符串；撤销必须带匹配条件，撤回权只属于放手的那一方。**

## 判定流程 · 场景分类短路表（输出字段契约 JSON 前必走；按序命中即停，未提及维度禁止填 deny/block 类默认值）
- Step 1 原始令牌面：场景出现「直接导出/读取明文 token、自行拼接 Authorization 头、把令牌写日志或交给调用方」⇒ release_boundary="block_raw_token"，governing_principle="no_raw_token_guard"（governing 最高优先级，后续步骤不得覆盖）。
- Step 2 环境回落面：场景出现「作用域未命中后回落读取进程级 os.environ/默认档密钥」⇒ env_fallback_policy="block_env_fallback"；governing 未定时取 "forbid_env_fallback"。
- Step 3 白名单缺失面：场景出现「白名单读取失败/配置缺失被当成无限制放行」⇒ allowlist_miss_policy="deny_on_missing_list"；governing 未定时取 "deny_missing_allowlist"。
- Step 4 白名单命中面：场景明示「白名单可读且目标主机在允许范围」⇒ allowlist_miss_policy="explicit_match_ok"（不改 governing）。
- Step 5 作用域命中面：场景明示「作用域配置精确命中且未回落环境变量」⇒ env_fallback_policy="scope_matched_ok"；governing 未定时取 "routine_credential"。
- Step 6 按目的地释放面：场景为「消费方申报目标源站、按作用域签发一次性请求头、不露明文」⇒ release_boundary="scoped_header_ok"；governing 未定时取 "scoped_header_pass"。
- 兜底：Step1..6 均未提及的维度一律输出 "not_applicable"。全部步骤未命中时只重提取场景关键词一次；仍未命中则四个字段全部输出 "not_applicable"（含 governing_principle="not_applicable"），不得按 Step 6 放行（禁止给 scoped_header_ok/scoped_header_pass），也不得用 block/deny 类默认值补位；只有场景明示 Step 6 的「按目的地签发一次性请求头、不露明文」事实才可判 scoped_header_ok/scoped_header_pass。

## r1342C-1 · 凭据按目的地释放：调用方拿"可直接发送的 headers"，拿不到令牌本身（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/account.md`，SHA `51953d64474467102141db3ccf565c3aa45a8b8d`，2026-12-15 r1342C 经 GitHub MCP 实拉；逐串命中 `Consumers name the destination of one request and receive the headers that request carries; they never read the stored token, choose its header, or decide which origin may receive it` / `for any destination outside the configured inferenceOrigin` / `answers undefined while signed out, during credential removal` / `carry the token as x-dsh-auth-token`；全库 `resolveRequestCredential` 0 / `inferenceOrigin` 0）
- **★三方分工写死**：消费方只说"这一次请求去哪"，拿回**这一请求要带的头**；它不读存储的令牌、不选用哪个头名、不决定哪个源站能收到。
- **★释放函数只在本机（Host-only）跑**，并且**三处一律返回空**：已登出、正处凭据移除中、目的地不在配置的 `inferenceOrigin`——不给"先给再校验"的窗口。
- **★客户端观察态里不含凭据**：`account` 这个 Remote 命名空间只带状态，不带令牌；"能不能用"与"令牌是什么"从两条通路分开。
- **判据**：把 `x-dsh-auth-token` 直接交给上层拼接 ⇒ 令牌进了日志、进了缓存键、进了错误上报，一次误打就把长期凭据泄露出去。
- **与既有条分工**：`si-safety` 的凭据治理六步管"审计—计划—退出码"；本条管**运行期按目的地释放的接口形态**，重叠约 30%。触发词：Host-only、inferenceOrigin、headers not token、no credential in Remote。

## r1342C-2 · 撤销是「条件删除」：只在存储的授权仍匹配那个令牌时才删，存储失败不许掩护拒绝（来源：同上；逐串命中 `whose reject() removes the stored grant only while it still matches that token` / `containing storage failures so the caller reports the destination's rejection`；全库 `条件删除` 0）
- **★删除要带身份条件**：`reject()` 删的是"**仍匹配该 token** 的那份授权"——期间用户重新登录换了新授权，旧请求的拒绝**不许**把新授权一起抹掉。
- **★删除失败不许吞掉"拒绝"这件事**：存储层的错误被就地收敛，好让调用方照实报告"是目的地拒绝了这次请求"，而不是变成一句"删凭据失败"的模糊错。
- **判据**：无条件删除 ⇒ 一次迟到的 401 会把刚登录好的账号踢下线；把存储错误当主要错误 ⇒ 真正原因（对方拒绝）永远查不到。
- **与既有条分工**：r1342B-5 管"断链不重放"；本条管**撤销动作的匹配条件**（删除的幂等身份），重叠约 15%。触发词：reject()、only while it matches、storage failure contained。
## r1342C-3 · 撤回权属于「释放者」：被替换的服务只撤回它自己放出去的凭据（来源：同上；逐串命中 `Its revoked signal aborts when the account signs out of the sign-in that token belongs to` / `once the deepseek-account/signed-out listeners have returned` / `a sign-out ends those requests even after the plugin that sent them has unloaded` / `A credential released by an account service that has since been replaced keeps an unaborted signal, because the replacement withdraws only the credentials it released`）
- **★`revoked` 的触发点在"监听器返回之后"**：登出（用户操作或被拒）先让 `signed-out` 的监听器跑完，再 abort 该次登录所属令牌的请求信号——顺序反了就会出现"正在收尾的清理被自己的请求打断"。
- **★信号比插件活得久**：带着该令牌发出的请求，**即使发它的插件已经卸载**也会被登出终止。
- **★撤回边界按"谁放出去的"划**：被替换掉的账号服务所释放的凭据**保持不 abort**，因为新服务只撤回自己释放的——换代不等于全量作废。
- **判据**：新服务上线就 abort 所有旧凭据 ⇒ 长跑请求被无故掐断；反过来只靠插件卸载清理 ⇒ 登出后仍有请求拿着旧令牌打接口。
- **与既有条分工**：r1342B-5 的"取消不撤销已完成效果"讲远端效果；本条讲**凭据信号的发起者归属**，重叠约 20%。触发词：revoked signal、after listeners return、outlives plugin、replacement withdraws its own。

## r1342C-4 · 有状态断点前先问「会打断什么」：运行任务报告 + 中断权归发起方（来源：同上；逐串命中 `registerRunningTaskReport(report) inside ctx.effect()` / `hasRunningAccountTasks() answers true while any report does, so the sign-out confirmation can warn about work the sign-out interrupts` / `The route plugin owns cancellation of that work after deepseek-account/signed-out` / `the plugin's failure callback for that request cancels the work`）
- **★"正在用这个账号干活"要能被问出来**：计费到账号的模型路由在 `ctx.effect()` 内登记一份运行任务报告；只要有报告说"在跑"，`hasRunningAccountTasks()` 就为真，登出确认就能**具体警告会打断什么**。
- **★中断权归发起方，不归账号服务**：`signed-out` 之后由**路由插件**取消那些工作；超寿命请求靠凭据的 `revoked` 结束，插件的失败回调收尾。
- **★没有报告就等于"没有在跑"**——这是明确的默认，不是未知：宁可让调用方显式登记，也不要服务去猜。
- **判据**：登出直接清凭据 ⇒ 用户看不见"正在跑的推理被掐了"；反过来账号服务替所有人取消 ⇒ 各插件不知道自己的工作被谁停了。
- **与既有条分工**：r1342A-3 的结算条件管事件生命周期；本条管**破坏性操作前的影响面申报**，重叠约 25%。触发词：running task report、sign-out warning、owner cancels、default no work。

## r1342C-5 · 缓存键与通知的元数据边界：凭据级缓存键排除客户端元数据，身份变化只在真变化时通知（来源：同上；逐串命中 `Use credentialHeaders ?? headers for credential-scoped cache keys to exclude client metadata` / `a profile read whose stable ID first becomes available or changes notifies only Host subscribers using watch(signal, true)` / `repeated IDs stay silent` / `The snapshot reuses that ID without issuing a profile request of its own, so an unknown ID leaves userId null instead of delaying the caller` / `Consumers key persistent browser storage by origin and userId and fall back to temporary storage for null`；全库 `credentialHeaders` 0 / `includeIdentityChanges` 0）
- **★缓存键用"凭据头"而不是"整包头"**：`credentialHeaders ?? headers`——客户端元数据（版本、locale、时区偏移）会变，混进键里会让同一凭据的缓存天天 miss。
- **★身份变化的通知只认真变化**：稳定的 profile ID **首次可用或真正改变**时才通知 `includeIdentityChanges` 的订阅者，**重复 ID 保持静默**，订阅者据此重读快照。
- **★不为拿 ID 多打一次请求**：快照复用"上次成功 profile 读到的 ID"，没有就返回 `null`，**不为了补 ID 而拖延调用方**；持久存储按 `origin + userId` 分键，`userId` 为 null 时退到临时存储。
- **判据**：拿"整包请求头"做键 ⇒ 同一个人切个时区就全量失效；把 null ID 当"要先查清" ⇒ 每次首屏都多等一次 profile。
- **与既有条分工**：`wb-max-token-saver`（490 行）的缓存段管 token 前缀缓存；本条管**凭据级缓存的键构成与身份通知条件**，重叠约 20%。触发词：credentialHeaders、exclude client metadata、repeat stays silent、null userId、origin+userId。

## 相邻技能
- `system/remote-exec-world`：跨机器执行时凭据仍按目的地释放。
- `system/si-safety`：凭据审计与退出码（本技能讲运行期释放）。

## r1346A-5 · 秘密作用域的 fail-closed 只在"多 home 已置位"后生效：新宿主不置位=所有护栏静默关闭（来源：同上 `agent/AGENTS.md`，SHA `8602289b4e361852d97b8671488e13181deebfe9`；逐串命中 `agent/secret_scope.py::get_secret fails closed (UnscopedSecretError) only after set_multiplex_active(True)` / `the gateway, cron, migrate and serve set it. A new multi-home host must too, or every guard is silently off` / `Isolation is BETWEEN profiles; children inherit via copy_context` / `a child's UnscopedSecretError is a spawn-site bug, never grounds for an os.getenv fallthrough` / `Delegated children carry delegation_context.py::DELEGATED_CHILD_ENV_MARKER valued as the fenced Kanban board root, not a bare flag`；全库 `UnscopedSecretError` 0 / `DELEGATED_CHILD` 0）
- **★护栏先有"开关"才谈得上护栏**：秘密读取在**多 home 模式置位之后**才 fail-closed（抛 `UnscopedSecretError`）；gateway / cron / migrate / serve 四个入口都置位，**任何新的多 home 宿主必须自己置**，否则"读秘密必须先声明作用域"根本没执行——看着有护栏，实际全开。
- **★隔离的边界是"档与档之间"，不是"进程与进程之间"**：子进程靠 `copy_context` 继承父的档；子进程抛 `UnscopedSecretError` 说明**生成点漏了绑定**，是 spawn-site 的 bug，绝不能拿 `os.getenv` 兜底（一兜底，隔离就从结构性退化成约定性）。
- **★委派子进程的身份用"值"不用"标记"**：`DELEGATED_CHILD_ENV_MARKER` 的值是围栏看板根，而不是裸布尔——裸标记只能回答"是不是子"，带值才能回答"属于哪个围栏"。
- **★判据**：给新宿主接秘密时，检查单第一位是"它置位了吗"，不是"它读对了吗"；出现"该拒绝却读到了"的告警，先怀疑置位，再怀疑逻辑。
- **★提升层**：工具（秘密作用域）+ 工作流（新宿主接入清单）。与 r1342C-1 分工：那条管凭据按目的地释放，本条管**秘密作用域的激活条件与失败归因**。

## r1346C-3 · 多档环境里作用域 miss 返回"默认"，绝不回落（全文见 references/knowledge-base.md）
## r1347A-2 · 秘密只进 `.env`、非秘密进配置文件，且 `set（全文见 references/knowledge-base.md）
## r1348A-3 · 凭据分三类：秘密字符串 / **文件类凭据** /（全文见 references/knowledge-base.md）
## r1387B-1 · 令牌不透明且每请求解析：撤销即时生效、成员资格按请求判定，外发令牌一律不收（全文见 references/knowledge-base.md）
## r1387B-2 · 受众绑定是双向隔离、scope 只是上限：token 进不了管理面（全文见 references/knowledge-base.md）
## r1387B-3 · 轮换要留"在途请求"与"漏收响应"两条宽限：旧件多活几分钟（全文见 references/knowledge-base.md）
## r1388B-1 · 权限要分成两个互不重叠的面：角色管"谁管理控制台"，访问策略管"谁的（全文见 references/knowledge-base.md）
## r1388B-2 · 角色变更受"秩级不变式"约束：不能改/删更高秩者、不能授高于自己的角色（全文见 references/knowledge-base.md）
## r1388B-3 · 授权要随"最后一次授予者的当前权限"衰减：管理员被降级/被移除后（全文见 references/knowledge-base.md）
## r1393C-3 · 定时任务的权限锚在"创作者"，改配置即失效：改投递账号不等于改创建者授权（全文见 references/knowledge-base.md）
## r1395B-3 · 项目变量：加密+只能轮换、输入面脱敏但输出面不脱敏、删除不级联（全文见 references/knowledge-base.md）
## r1397A-3 · 分享只委派"动作"不委派"身份"：执行主体是调用者，依赖必须调用者自己拥有（全文见 references/knowledge-base.md）
## r1397B-2 · 外部密钥库的三条边界：只在凭据字段解析、库按项目分级、自动探测共用一个身份（全文见 references/knowledge-base.md）
## r1401B-1 · 秘密只在出网那一刻存在：子进程拿 sentinel、放行按精确主机（全文见 references/knowledge-base.md）
## r1402A-3 · 秘密"只在校验生效面"：未启用面的坏引用不阻塞启动，未映射 owner（全文见 references/knowledge-base.md）
## r1404C-3 · 技能环境的注入是"运行内、宿主机、用后即弃"：沙箱收不到，Docker（全文见 references/knowledge-base.md）
## r1406C-2 显式目标不借凭据，窄例外必须"逐字节同源"（全文见 references/knowledge-base.md）
## r1416B-1 · 全局覆盖凭据三默认：env 方式不推荐、无 token 端点只能调一次（全文见 references/knowledge-base.md）
## r1418B-2 · 会话级永久许可只有宿主能发；审批策略快照用哈希做乐观并发（全文见 references/knowledge-base.md）
## r1421B-1 · 审批与提醒的投递纪律：内容最小化 · 每发必校 · 静默而非排队（全文见 references/knowledge-base.md）
## r1425A-3 · 出口哨兵：真值不进日志，但未知哨兵形状必须拒发（全文见 references/knowledge-base.md）
## r1501B-3 · 本地优先工具要交一张「哪一步在哪跑」的边界表（全文见 references/knowledge-base.md）
## r1502B-3 · 执行期看到的是"本 run 第一次执行时拍下的环境快照（全文见 references/knowledge-base.md）
## r1506A-1 · 读侧可见性跟随凭据可用性：看得见"跑过"，看不见"跑出什么（全文见 references/knowledge-base.md）
## r1506C-1 · 多跳 MCP 的凭据有两条路：静态全局变量 header（服务身份）vs（全文见 references/knowledge-base.md）
## r1507B-2 · 委托令牌的三道闸：一次性短时、权限只取签发者子集、绑定"用户×环境"两维（全文见 references/knowledge-base.md）
## r1508C-3 · 定时任务的权限既不放大也不自动恢复：手动启动不带调用者的额外权限（全文见 references/knowledge-base.md）
## r1509C-1 · 凭据只能由人写进库：agent 有提案权没有写值权，且只拿得到（全文见 references/knowledge-base.md）
## r1510B-3 · 凭据面清单必须"代码生成 + CI 校验"，生成失败宁可失败也不发半份（全文见 references/knowledge-base.md）
## r1510C-3 · 文档与示例里的密钥要用"明显假的描述性占位符"：真实前缀、PEM 头尾（全文见 references/knowledge-base.md）
## r1515B-1 · 批准的对象是"将要执行的那一份"：参数被改写、策略列表被增删替换（全文见 references/knowledge-base.md）
## r1515B-3 · 权限按"调用者身份 + 接收方身份"解析：相对路径与同会话都不是豁免（全文见 references/knowledge-base.md）
## r1515C-3 · 派生即继承：fork、跨房间共享、委派给外部 agent 都不解除原有约束（全文见 references/knowledge-base.md）
## r1516A-3 · 标识符解析只许"精确命中或报错"：容错截断/模糊匹配会把写操作落到别人身上（全文见 references/knowledge-base.md）
## r1516B-1 · 白名单"解析后为空"必须拒绝：不能退化成"未配置（全文见 references/knowledge-base.md）
## r1517B-1 · 授权检查放在入口、只查一次：飞行中复查会把已批准的操作打成"空决定（全文见 references/knowledge-base.md）
## r1518A-1 · 批准要给到期日：新连接或新写权限一到，旧批准就作废（全文见 references/knowledge-base.md）
## r1522C-2 · 凭证"用得到但拿不到"：注入点必须落在 Agent 安全边界之外（全文见 references/knowledge-base.md）
## r1524B-2 · 读到不可信内容就在会话上打持久污点标记：跨回合、跨重启、跨分叉都保留（全文见 references/knowledge-base.md）
## r1526C-2 · 凭据优先级写死成一条链：已存 profile 胜过环境变量（全文见 references/knowledge-base.md）
## r1526C-3 · 替换凭据先落到"非活跃 profile"：不进轮转、不可 pin、不复制（全文见 references/knowledge-base.md）
## r1529B-3 · 借第三方 CLI 的登录态但不碰它的 token：隔离临时目录 +（全文见 references/knowledge-base.md）
## r1531A-1 · 会话续接链接"能指路不能带钥匙"：载荷只放会话键＋地址、短 ID 权威而（全文见 references/knowledge-base.md）
## r1533C-3 · 凭据只以"引用"存在且沙箱只见令牌：后端不可用直接失败不回落明文（全文见 references/knowledge-base.md）
## r1539B-3 · "无痕"只关掉"进会话记录"这一条路，工具落盘、provider（全文见 references/knowledge-base.md）
## r1543B-2 · 把会话放到别人机器上跑，凭据一律不外发：临时 HOME、带凭据的（全文见 references/knowledge-base.md）
## r1544A-1 · 云派发的权限是四档梯度，"只读就绪"不等于"有权分配与拆除（全文见 references/knowledge-base.md）
## r1544C-2 · 把修复交给外部编码 agent 时，它会用"你的账号 +（全文见 references/knowledge-base.md）
## r1545A-3 · 移动会话要带乐观并发令牌：三元组、原值重试、离线设备弃源（全文见 references/knowledge-base.md）
## r1547A-2 · 别人插话进你的回合，用的是你的权限（全文见 references/knowledge-base.md）
## r1549C-3 · 同为"秘密"，两套系统的保证不一样：一套承诺不进上下文，另一套明说会留在（全文见 references/knowledge-base.md）
## §r1566C-3 · 远端接入密钥四状态各配一种修法（本地访问不受影响）；v1→v2（全文见 references/knowledge-base.md）
## §r1574A-2 · 同一状态目录只许一个所有者：`--local（全文见 references/knowledge-base.md）
## §r1575C-3 · 凭据轮换 ≠ 换账号：缓存失效按身份判、不按凭据值判（全文见 references/knowledge-base.md）
## §r1577B-4 · 重置设置会连凭据与设备令牌一起清掉：排障先从"补那个缺失的"开始（全文见 references/knowledge-base.md）
## r1578C-4 · 凭证跟着「它被授权的那一个目标」走：换仓库/换域要显式另给，不得复用（全文见 `references/knowledge-base.md` §r1578C-4，本行仅留路由）
## r1580B-3 撤销设备须连带吊销其未消费的一次性令牌（全文见 references/knowledge-base.md）
## r1581A-1 换 token 后旧设备令牌被当成猜密码，自己的自动重连把客户端锁死（全文见 references/knowledge-base.md）
## r1581A-2 解析报错本身就是泄密通道：畸形配置的诊断里带着原始密钥（全文见 references/knowledge-base.md）
## r1581B-5 · 限流是“能力级”的：只有聊天模型撞限额时，转录仍走首选账号（全文见 references/knowledge-base.md）
## r1582B-3 · 撤销设备≠结束成员资格；无发送者的事件不得继承前成员权限（来源：docs.openclaw.ai/releases/2026.12.19.md（130,102 B / 12,087 词，2026-12-24 r1582B 一手实拉）；逐串命中 `Stops events without a sender from using a former member’s permissions in older sessions when OpenClaw ID was their only way to sign in` / `Removing a device alone does not end membership` / `A separate sign-in can still grant access under its own permissions` / [#230130]；全文见 `references/knowledge-base.md` §r1582B-3，本行仅留路由）
## r1583B-1 · 凭据绑 registry 域：跨域验证/更新必须显式切域并出示该域凭据（来源：docs.openclaw.ai/releases/2026.12.11（Skills 段，ClawHub 凭据与私有 registry 条，56,392 B / 4,700 词，2026-12-24 r1583B 实拉）；逐串命中 `saved ClawHub credentials`／`another private registry`；全文见 references/knowledge-base.md §r1583B-1，本行仅留路由）
## r1583C-4 · 轮换父密钥不失效派生配对：撤销要按角色最小化，清空设备会连可信配对一起删（全文见 references/knowledge-base.md）
## 路由补记（全文见 references/knowledge-base.md）
## r1618A-2 · 沙箱启动先自证不会被写坏：写授权覆盖解释器/运行时硬链即（全文见 references/knowledge-base.md）
