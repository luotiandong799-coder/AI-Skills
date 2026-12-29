**一句话结论：令牌不该"发给调用方"，而该"按目的地一次性释放"——调用方拿到的是可直接发送的头，不是可以乱用的字符串；撤销必须带匹配条件，撤回权只属于放手的那一方。**

> **[kb-split-v2] 2026-12-26 两层索引改造**：原有 92 节 / 179681 B 正文已**逐字外置**到 `kb/` 下 4 个分片（单片 ≤60000 B，节不被切断），本文件只保留原始说明 + 分片索引。查法：先在本表定位片号 → `Grep` 该片 → 读 1 节。原文字未改、只换路径。

## 分片索引

| 片 | 文件 | 节数 | 字节 | 首节 | 末节 |
|---:|---|---:|---:|---|---|
| 1 | `kb/001.md` | 32 | 59,217 | r1342C-1 · 凭据按目的地释放：调用方拿"可直接发送的 headers"，拿不到令牌 | r1506A-1 · 读侧可见性跟随凭据可用性：看得见"跑过"，看不见"跑出什么"（来源：d |
| 2 | `kb/002.md` | 25 | 59,728 | r1506C-1 · 多跳 MCP 的凭据有两条路：静态全局变量 header（服务身份）v | r1544C-2 · 把修复交给外部编码 agent 时，它会用"你的账号 + 你自己的权限 |
| 3 | `kb/003.md` | 34 | 54,991 | r1545A-3 · 移动会话要带乐观并发令牌：三元组、原值重试、离线设备弃源 | r1611C-1 · OAuth 凭据生命周期与单写者：credentials.json/h |
| 4 | `kb/004.md` | 1 | 5,730 | r1618A-2 · 沙箱包住不可信子进程之前：先保证可信运行时不能被写坏，凭据只留父进程， | r1618A-2 · 沙箱包住不可信子进程之前：先保证可信运行时不能被写坏，凭据只留父进程， |

## r1387B-2 · 受众绑定是双向隔离、scope 只是上限：token 进不了管理面，Web 会话也重放不成 MCP bearer（来源：同上；逐串命中 `A token minted for MCP (RFC 8707 resource binding) is valid at /mcp and nowhere else — it cannot drive the management API or the web UI, and a web session cannot be replayed as an MCP bearer` / `Scopes are only a limit on the application` / `Conduit still checks your live role and access policies on every listing and direct call` / `so selecting a scope cannot grant a connector or admin action you could not otherwise use` / `The token works at that URL alone: it is refused at /mcp and at the workspace's URL` / `a token from any other authorization ... is refused at the toolkit's URL`；全库 `双向隔离` 0、`重放不成` 0）
- **★受众绑定（RFC 8707）是双向的**：为 MCP 铸的令牌**只在 `/mcp` 有效**，驱动不了管理 API 与 Web UI；反过来，**Web 会话也不能当 MCP bearer 重放**。判据：只写"token 绑定资源 URI"不够——要同时断言**另一条通道不接受这类凭据**。
- **★更细的绑定按 URL 落地**：toolkit 的 URL 只认该 toolkit 的令牌，`/mcp` 与 workspace URL 上的令牌到这里都被拒 → **拿到哪条 URL 就只走哪扇门**。
- **★scope 只是"申请上限"，不是授权**：每次列举与直调仍查**实时角色与访问策略**，所以**选了 scope 也给不了你本来没有的连接器或管理动作**。判据：把 scope 当"能开就开" ⇒ 把上限误当权限；scope 扩张≠越权可行。
- **★管理权限默认不勾选**：实例级管理员能力要显式 opt-in（默认未勾），工作区工具仍留在该授权的 workspace 内。
- **★分工+提升层**：与 `system/credential-scoping` r1342C-1（按目的地释放）同向，本条给出**凭据受众的反向断言**；与 `si-safety` 的权限分级重叠约 20%。**提升层：工具（凭据受众面）／可复用 Skill（授权检查双向清单）**。触发词：RFC 8707、audience-bound、web session replay、scope is only a limit、live role checked every call。

## r1397A-3 · 分享只委派"动作"不委派"身份"：执行主体是调用者，依赖必须调用者自己拥有（来源：docs.langflow.org/authorization，52,400 B，2026-12-17 r1397A 实拉；逐串命中 `A share delegates an action on a resource; it does not delegate the owner's identity or credentials` / `the authenticated caller is the execution principal` / `Variables, files, nested flows, messages, jobs, and other dependencies resolve in that caller's namespace. A dependency must therefore be owned by the caller or shared with the caller separately` / `Revoking a share prevents new runs and rechecked continuations, including HITL resume. It does not change the principal of work that is already running or terminate that work` / `entry points execute with a stable, non-persisted anonymous principal under visitor-isolated session and storage namespaces. They never inherit the published flow owner's credentials, variables, files, or Memory Bases` / `An A2A HITL resume requires the stored checkpoint's principal to match the principal the current request was admitted under` / `There is no compatibility read for these rows on purpose` / `Drain or cancel paused public A2A tasks before upgrading`）
- **★共享流程不是"借 owner 的身份跑"**：被授权的调用者才是执行主体，**变量、文件、嵌套流程、消息、任务都在调用者命名空间里解析**——所以每个依赖都必须由调用者拥有、或单独共享给调用者。→ 判据：共享出去跑起来报"找不到变量/文件"，先查依赖归属，别查权限。
- **★撤销分享只拦"新跑 + 需要重检的续跑"（含 HITL 恢复），不改变在跑工作的主体、也不终止它**：撤销之后仍在跑的实例，依旧代表撤销前的那个调用者。
- **★公开入口是"匿名主体"**：稳定、不持久化，访问者隔离会话与存储命名空间，**永不继承发布者（owner）的凭据、变量、文件、Memory Base**；公开请求也不能提交图数据或组件参数微调。
- **★人工介入（HITL）检查点绑主体**：恢复要求**存储检查点的主体 ＝ 当前请求准入的主体**；平台连"兼容读"都故意没有（读旧行就等于放行"受保护→公开"的跨越）。→ 上线顺序：升级前先把暂停中的公开任务**排空或取消**，升完再重新发起。
- **判重**：`system/skills-security-check` r1265B-1 讲外部应用授权上限不超过当前角色；本条讲**分享的委派边界**（动作 vs 身份、依赖解析归属、匿名主体、检查点主体绑定）。
- **提升层**：安全（委派与撤销）／工作流（公开入口上线清单）／可复用 Skill（"共享一个流程前要问的五件事"）。

## r1397B-2 · 外部密钥库的三条边界：只在凭据字段解析、库按项目分级、自动探测共用一个身份（来源：docs.n8n.io《External secrets》`https://docs.n8n.io/administer/manage-credentials/use-external-secret-stores`，782,100 B，2026-12-17 r1397B 实拉；逐串命中 `Credentials stored in an external secrets store only resolve in credential fields, not in any other fields supporting expressions` / `Once you assign a vault to a project, only that project's credentials can reference its secrets` / `In personal projects, only instance owners and admins can use secrets from global vaults in credentials` / `it resolves whatever identity is available in its runtime environment. That means every vault you configure with Auto Detect on the same n8n instance shares one IAM identity and one set of permissions` / `If you need to scope secret access per vault, per project, or per team, use IAM User instead: create a separate IAM user and access key per vault` / `From n8n 2.10.0 you can connect multiple vaults per secret provider` / `From n8n 2.13.0 ... project editors can use external secrets within their projects, and project admins can also manage project vaults`）
- **★解析面只有"凭据字段"这一处**：外部库里的值**不能**出现在任何支持表达式的普通字段里——想在内联表达式里用，就得把值落到普通字段（等于脱离密钥库保护）。→ 判据：迁移到密钥库前先全库搜"引用那段值的表达式字段"，它们会静默解析成空。
- **★库有作用域：全局库 vs 项目库**：项目库绑定后**只有该项目自己的凭据能引用**；全局库在个人项目里**仅实例所有者/管理员可用**。→ 判据：跨项目共用一把库＝所有项目共享一份权限，隔离要靠"项目库 + 各自 IAM 身份"。
- **★"自动探测"把多个库合并成一个身份**：同一实例上所有用 Auto Detect 的库**共用一个 IAM 身份与一套权限**，无法按库区分。→ 判据：要按库/项目/团队分级，只能**每个库一个 IAM 用户 + 各自 ARN 限定策略**；自动探测只适合"全都允许"的场景。
- **★能力是逐步放开的**：多库同供应商（2.10.0+）、项目库（2.11.0+）、项目编辑可用外部密钥（2.13.0+）——升级前先确认版本，否则界面上根本没有那一栏。
- **★换环境靠"库环境"而不是换凭据**：多环境（dev/prod）由密钥库自己的 project/environment + 每环境一个 token 提供，而不是在每个实例里维护两套凭据。
- **判重**：本节 r1347A-2（秘密只进 .env）、r1348A-3（文件类凭据按后端挂载）讲"秘密放哪"；本条讲**外部库的解析面与身份作用域**（表达式不可用、库/项目/身份三档隔离），轴不同。
- **提升层**：工具（密钥库语义）／安全（身份隔离）／可复用 Skill（密钥库接入检查单：解析面、库作用域、身份数）。

## r1404C-3 · 技能环境的注入是"运行内、宿主机、用后即弃"：沙箱收不到，Docker env 还会被元数据看见（来源：docs.openclaw.ai `tools/skills.md` 55,039 B 与 `tools/skills-config.md` 19,856 B，2026-12-17 r1404C 实拉；逐串命中 `skills.entries.<key>.env` and `skills.entries.<key>.apiKey` are added to the environment of commands and CLI backends the run starts` / `The Gateway's own process.env is not changed` / `After the run ends, child processes started later no longer receive them` / `Env injection is scoped to the host agent run, not the sandbox` / `a skill that depends on GEMINI_API_KEY will fail with apiKey not configured unless the sandbox is given the variable separately` / `Users with Docker daemon access can inspect sandbox.docker.env values through Docker metadata` / `Use a mounted secret file, a custom image, or another delivery path when that exposure is not acceptable`）
- **★注入对象是"该轮起的子进程"，不是网关自己**：`env`/`apiKey` 只加进本轮命令与 CLI 后端的环境，**网关 `process.env` 不变**；**轮次结束即撤**，之后起的子进程拿不到——判据：靠"启动时导出一次"实现注入，会让后续所有子进程长期持有密钥。
- **★作用域是宿主运行，不是沙箱**：沙箱里这两个字段**完全无效**，依赖 `GEMINI_API_KEY` 的技能会报 `apiKey not configured`；沙箱必须**另行给变量**（如 `sandbox.docker.env`）。
- **★沙箱 env 有旁路暴露**：能访问 Docker daemon 的人可通过 **Docker 元数据**读到 `sandbox.docker.env` 的值；不可接受时改用**挂载密钥文件 / 自定义镜像 / 其它投递路径**。
- **★CLI 后端两种物料形态**：无库选择时会话把合格技能**物化成临时 Claude Code 插件**经 `--plugin-dir` 传入；有库选择时改用提示目录 + **固定修订路径**，并**省略 `--plugin-dir`** 以免 Claude 原生别名与库命令身份冲突。
- **判重**：`process.env is not changed` 0 命中；与 `credential-scoping` 既有"凭据作用域"条款重叠约 35%（那条讲凭据归属，本条讲**注入生命周期、沙箱盲区与 Docker 暴露面**），独有增量 ≥40%，合并保留。
- **提升层**：工具（技能 env/apiKey 注入点）／工作流（沙箱密钥投递选型）。触发词：host run only、process.env unchanged、dropped after run、apiKey not configured、docker metadata leak、--plugin-dir。

## r1416B-1 · 全局覆盖凭据三默认：env 方式不推荐、无 token 端点只能调一次、持久化默认关
- **★** 覆盖＝平台值接管字段，用户看不见但自动生效；父凭据参数下发所有子凭据（`googleSheetsOAuth2Api` 继承 `googleOAuth2Api`）。
- **★** `CREDENTIALS_OVERWRITE_DATA`（env）官方明示会在 n8n 内泄漏给用户、不推荐；端点无 `..._AUTH_TOKEN` 时**只能调一次**；`CREDENTIALS_OVERWRITE_PERSISTENCE` 默认关 ⇒ 只在内存、不广播 worker、重启即失。
- **判据**：接管前问清通道、token、持久化三件事。**提升层**：工具／工作流。

## r1506A-1 · 读侧可见性跟随凭据可用性：看得见"跑过"，看不见"跑出什么"（来源：docs.n8n.io《Understand executions》，2026-12-21 r1506A 实拉；逐串命中 `If an execution used a credential you can't use, n8n hides its data from you` / `You still see the execution's status and timing` / `This includes data that came back from a sub-workflow that used the credential, even when the parent workflow doesn't use it itself` / `The same rules apply to executions you read through the public API or the n8n MCP server`）
- **★缺凭据只藏数据、不藏状态与耗时**：用了你没有的凭据的执行，数据对你隐藏，但**状态与耗时照常可见**。→ 判据：排障时"跑没跑、跑多久"和"它处理了什么"是两条独立可见度；看见 Failed 与时长，不等于有资格读输入输出。
- **★遮蔽沿子流程向下传染，与父流自己用没用凭据无关**：`even when the parent workflow doesn't use it itself`。→ 判据：父流全用自有凭据也可能整段被遮；查"为什么这条全看不见"要往嵌套里查，别只盯父流节点。
- **★三个入口同一套规则**：界面、public API、n8n MCP server 一致。→ 判据：**换接口不能绕过遮蔽**；给 agent 接 MCP 时，这条直接决定它读到的是空还是数据，别在提示词里许"能看全部执行记录"。
- **与 `si-safety` §r1289A-3（三向分离：看得见用了谁 ≠ 能跑 ≠ 能看它产出的数据）分工**：那条管授权面分离与发布前核对；本条补**半遮蔽形态（状态可见/数据不可见）**、**子流程向下传染**、**API 与 MCP 同规则**，重叠约 45%，独有增量 >50%。→ **提升层**：工作流（排障先分状态面与数据面）／工具（API／MCP 读执行数据的预期）。触发词：execution data hidden、status and timing、sub-workflow data、public API、n8n MCP server、半遮蔽。

## r1524B-2 · 读到不可信内容就在会话上打持久污点标记：跨回合、跨重启、跨分叉都保留，被污染线程连"装连接器"都先拦住（来源：同上《从第一性原理构建 Personal Agent》`https://www.waytoagi.com/kb/ai-agents/personal-agent-first-principles`，2026-12-22 r1524B 实拉；逐串命中 `来自邮件和网页的不可信文本在每次调用时都会被包进一个全新的 64 位随机标签，正文中任何匹配的标签相似物都会被重写，因为静态标签一旦邮件里包含闭合标签就会失效` / `读取任何外部来源还会在 SQLite 中给对话设置一个污点标记，该标记会在后续回合、重启和分叉后依然存在，因为第 2 回合读过的页面到第 6 回合仍在上下文中` / `一旦某个线程被污染，安装连接器、监视器或技能的工具就会在创建任何审批卡片之前被阻止` / `保存记忆等持久写入会经过一个单独的、无历史检查，任何错误都会失败关闭为一张受污染的审批卡片` / `系统提示词适合表达语气和偏好，所以实际的限制现在都放在 SQLite 或运行时代码里` / `因为一旦你点了卡片上的"批准"，运行时就会把 approved 传为 true，所以返回 requiresApproval true 会把一次本地文件读取变成我可能不小心确认的普通审批提示`；全库 `污点` 0，与 §r1523C-2 及 `si-safety` 的"输入过滤"不同轴：那类管"内容本身"，本条管"这条会话此后还能做什么"）
- **★围栏必须每次随机化**：不可信文本每次调用都包进**全新的 64 位随机标签**，并把正文里相似标签重写掉——静态标签只要邮件正文里出现同款闭合串就失效。
- **★污点要落库、不能只在上下文里说**：读过外部来源 → 在 SQLite 给**该会话**打标记，后续回合、重启、分叉都保留（因为第 2 轮读的页面到第 6 轮仍在窗口里）。→ 判据：污点只存在提示词里 = 一次压缩或重启就洗白。
- **★污染的后果是"降权"，不是"提醒"**：装连接器/监视器/技能这类动作**在创建审批卡之前就被拦**；持久写入走另一条**不看历史**的检查，任何异常都 fail-closed 成需要审批的卡片。
- **★"禁止"必须写成 `requiresApproval=false`**：把本该无条件阻止的本地文件 URL 交给审批流程，用户点一次"批准"就放行了——因为批准本身会把 `approved` 传成 `true`。→ 判据：高危动作要么 hard-block，要么明确审批；别让它落进"可批准"的通道。
- **★语气归提示词，限制归代码**：系统提示词写风格偏好；真正的边界放在 SQLite 与运行时代码（提示词在 9 万 token、夹着乱 HTML 时就不管用了）。
- **★提升层**：工具（污点与围栏机制）／工作流（降权路径）。触发词：污点标记、taint、64 位随机围栏、fail-closed、hard-block vs 审批、限制写进代码。

## r1549C-3 · 同为"秘密"，两套系统的保证不一样：一套承诺不进上下文，另一套明说会留在 transcript（来源：docs.openclaw.ai `plugins/onepassword`，12,118 B，2026-12-23 r1549C 一手实拉；逐串命中 `A successful` get `value reaches the model and stays in tool results and saved transcripts without masking` / `Agents can list and read only the slugs you register, never a whole vault` / `Each slug has an` auto `,` approve `, or` deny `policy` / `Every access attempt is recorded, including the reason the agent gave`；对照本技能 r1509C-1 的 `The value never appears in the chat, the session transcript, the tool result, or the model's context`）
- **★两句"密钥不进上下文"不是同一件事**：secrets store 承诺值**不进** chat / transcript / tool result / model context（agent 只拿 SecretRef）；1Password 插件的 `get` **会把值交给模型**，并明说 `stays in tool results and saved transcripts without masking`。→ 判据：引用"我们的密钥不进上下文"时必须点名**哪套系统**，混用就是把弱保证当强保证；值一旦进了模型，后续调用与回复都可能带上它，分享 transcript 前人工过一遍。
- **★1Password 侧的护栏靠"范围 + 策略 + 审计"**：agent 只能列/读你注册的 slug，永远拿不到整库；每个 slug 有 `auto` / `approve` / `deny`；每次访问都记录（含 agent 给的理由，理由别写敏感信息），审计里不落密文与 token。
- **提升层**：工作流（按"会不会进模型"选哪套取秘密）／工具（slug 与三态策略）／可复用 Skill（取秘密前先问：这会进模型吗）。触发词：`onepassword` slug、auto/approve/deny、without masking、SecretRef 对比。

## §r1566C-3 · 远端接入密钥四状态各配一种修法（本地访问不受影响）；v1→v2 是单向门，先备份名字再换身份（全文见 `references/knowledge-base.md` §r1566C-3，本行仅留路由）
- 要点：**`keys_missing`/`key_mismatch`/`binding_superseded`/`needs_link_code` 逐状态处置**；**接管前先停旧实例**；**解绑即永久退役名字、切换后回不去**——按"设备重批＋节点重配＋恢复包落盘＋核对地址与 kit ID＋2 分钟窗口"清单执行。提升层：工具／工作流／可复用 Skill。

## §r1574A-2 · 同一状态目录只许一个所有者：`--local` 与常驻服务争用即报错退出，不许"并行共写"（全文见 `references/knowledge-base.md` §r1574A-2，本行仅留路由）
- 要点（来源：docs.openclaw.ai `releases/2026.11.8` 正文 7,687 词，2026-12-24 r1574A 一手实拉；逐串命中 `exclusive Gateway ownership` 语境 `exits with an error while a Gateway owns the same state directory` / `leave the running Gateway using stale credentials`）：**两个进程共写同一 state dir 会刷新共享 OAuth 凭据**，让常驻进程拿着过期凭据继续跑——所以更新脚本要**去掉本地模式改用常驻通道**；确需本地执行先**按服务归属停掉常驻进程并等它释放目录**；没有常驻进程时默认仍走本地。判据：先问"谁拥有 state dir"，再决定在不在进程内跑。提升层：工具／工作流。

## r1580B-3 撤销设备须连带吊销其未消费的一次性令牌
- 见 references/knowledge-base.md §r1580B-3（撤销设备须连带吊销未消费的一次性令牌，验收=旧令牌再用被拒）。

## r1581A-1 换 token 后旧设备令牌被当成猜密码，自己的自动重连把客户端锁死
- 见 references/knowledge-base.md §r1581A-1（失败计数按原因分桶、退役即暂停重连并清凭据）。

## r1581A-2 解析报错本身就是泄密通道：畸形配置的诊断里带着原始密钥
- 见 references/knowledge-base.md §r1581A-2（只报 provider 级错误、不回显值；修复不追溯历史日志）。

## r1583C-4 · 轮换父密钥不失效派生配对：撤销要按角色最小化，清空设备会连可信配对一起删（来源：docs.openclaw.ai/releases/2026.12.15（Security · Gateway connections 段，轮换共享密钥后的配对复查条）；逐串命中 `after rotating a shared secret`／`independently paired CLI and node tokens remain valid`／`Clearing all devices`；全文见 references/knowledge-base.md §r1583C-4，本行仅留路由）
- **r1586A-5** 状态刷新只依赖本域凭据：跨域 await 会让"缺一个 key"表现成"登录转圈"（来源：openclaw releases 2026.12.14 §Models and Providers（PR #223724）；逐串命中 `Fixes provider sign-in and account status refreshes waiting for unrelated web search or fetch credentials` / `waiting for unrelated web search or fetch credentials`）→ 全文见 references/knowledge-base.md §r1586A-5；本行仅留路由。
- **r1587B-1** 打码要覆盖机器可读通道：--json 里不再给完整 hook/push token（来源：openclaw releases 2026.12.11 §Security and Privacy；逐串命中 `Masks tokens in Gmail webhook setup summaries, so scripts reading --json no longer receive full hook or push tokens`）→ 全文见 references/knowledge-base.md §r1587B-1；本行仅留路由。
- **r1587C-3** 定时监视用谁的身份读：CLI 创建的走 agent bot，渠道内发起的走本人账号（来源：openclaw releases 2026.12.19 §Automations and Scheduling；逐串命中 `Lets dashboard watches you create from a paired command-line client read Discord through the scheduled agent’s bot instead of your account` / `Watches requested from a channel or limited to conversation participants still use the owning account`）→ 全文见 references/knowledge-base.md §r1587C-3；本行仅留路由。
- **r1589A-3** 凭据预检只查解析后实际会用到的备份（来源：openclaw releases 2026.12.20 §Models and Providers；逐串命中 `Checks credentials for the backup models your automatically selected agent actually uses` / `flagging an unused shared backup`）→ 全文见 `references/knowledge-base.md` §r1589A-3；本行仅留路由。
- **r1589A-6** 未就绪≠未认证：列表没加载出来提示刷新，不弹登录（来源：openclaw releases 2026.12.20 §Models and Providers；逐串命中 `Fixes unnecessary sign-in prompts when you choose a native model in chat or the model picker just after a Gateway restart` / `If the model list cannot load, OpenClaw suggests refreshing it instead`）→ 全文见 `references/knowledge-base.md` §r1589A-6；本行仅留路由。
- **r1589C-4** 配对记录写入未确认时不沿用旧配对；等写进程停后再读一次（来源：openclaw releases 2026.12.19 §Security and Privacy+Other Bug Fixes；逐串命中 `Stops the Gateway from relying on outdated device pairings when it can’t confirm that a change was saved.` / `Affected devices can appear unavailable until OpenClaw reads fresh pairing records.` / `OpenClaw waits for the process to stop and checks the saved pairing again before allowing access.`）→ 全文见 `references/knowledge-base.md` §r1589C-4；本行仅留路由。
- **r1590B-1** 点名了的认证 profile 缺失就报错：不得回落到 provider-wide key 换账号上传（来源：openclaw releases 2026.12.8 §Models and Providers；逐串命中 `Fixes audio transcription entries with an explicit authentication profile silently falling back to a different provider-wide API key.` / `Configured profiles now take precedence, and a missing named profile exits with an error instead of uploading under another account.`）→ 全文见 `references/knowledge-base.md` §r1590B-1；本行仅留路由。
- **r1592A-6** 角色权限不足的提示叫人找管理员改角色，别叫人重新配对（来源：openclaw releases 2026.12.15 §Native Apps（PR #219029）；逐串命中 `your role limits access / ask an administrator to change it instead of pairing again`）→ 全文见 `references/knowledge-base.md` §r1592A-6；本行仅留路由。
- **r1595B-3** 撤销设备访问要连带作废其媒体链接与插件读 cookie；网络层登录不等于管理与文件权限（来源：openclaw releases 2026.12.12 §Security and Privacy（PR #216815）；逐串命中 `Revoking a device’s access also retires its saved media links and plugin read cookies / Tailscale or trusted-proxy sign-in alone no longer grants administration or file access`）→ 全文见 `references/knowledge-base.md` §r1595B-3；本行仅留路由。
- **r1596C-2** 密钥别放会话 worktree：worker 改 ignore 规则，能让先前被排除的文件下一轮进入派发范围（来源：openclaw releases 2026.12.18 §Security and Privacy（PR #224271）；逐串命中 `keep secrets outside the session worktree / Changes a worker makes to ignore rules can make previously excluded files eligible for the next dispatch, even if they stay private during the current one`）→ 全文见 `references/knowledge-base.md` §r1596C-2；本行仅留路由。
- **r1597C-4** 收回设备的最后一个批准角色时，立即吊销其配对凭据，不等自然过期（来源：openclaw releases 2026.12.16 §Security and Privacy（PR #226165）；逐串命中 `Removing a device’s last approved role now revokes its matching setup credentials immediately instead of leaving them valid until they expire.`）→ 全文见 `references/knowledge-base.md` §r1597C-4；本行仅留路由。

## 路由补记（r1603–r1605）
- **r1603C-3** Dify 模型供应商 key 池生命周期：Load Balancing 至少启用 2 把 key 才保存、重复添加高额度 key 可加权、切回单 key 保留负载均衡配置；自定义模型同名同类型挂到已有模型不建重复、删唯一 key 连模型删、移除模型仍留 key 可免重填重加、固定模型列表的 provider 无 Add Model（来源：Dify docs 2026-12-25 r1603-C 实拉 https://docs.dify.ai/en/cloud/use-dify/workspace/model-providers.md 7,041B `5a310152ddc1`；逐串命中 `at least two keys` / `Add a higher-quota or faster key more than once` / `Deleting its only key removes the model too` / `re-add the model later without re-entering its keys`）→ 全文见 `references/knowledge-base.md` §r1603C-3；本行仅留路由。
- **r1605B-1** Dify 数据源授权两条入口（pipeline 节点 Connect / Integrations > Data Source）且后者同时供 knowledge pipelines 与 agent knowledge base sources 使用；Notion 双支持、Jina Reader/Firecrawl 仅 API Key、Google Drive/Dropbox/OneDrive 仅 OAuth；OAuth 分 Default 一键与 Custom 自填 Client ID/Secret 后 Save and Authorize；API key 加密存储（来源：Dify docs 2026-12-25 r1605-B 实拉 https://docs.dify.ai/en/cloud/use-dify/knowledge/knowledge-pipeline/authorize-data-source.md 5,801B `e7a5fb946a06`；逐串命中 `Data sources authorized here serve both knowledge pipelines` / `Use it for data sources without a default client` / `The API key will be securely encrypted` / `Save and Authorize` / `Add OAuth`）→ 全文见 `references/knowledge-base.md` §r1605B-1；本行仅留路由。
- **r1611C-1** OAuth 凭据生命周期与单写者：credentials.json/host.json 分离、owner-only 原子写、文件锁串行刷新、access token 1h 近过期刷新并保存新 refresh token（30 天滑续）、网络失败保留旧凭据；logout 尽力吊销并保留注册与 host ID（来源：Thysrael/Horizon docs/chatgpt.md 6,927 B，2026-12-25 r1611-C 经 GitHub MCP 实拉；逐串命中 `HORIZON_CHATGPT_AUTH_DIR` / `file lock serializes refreshes` / `network failures retain saved credentials`）→ 全文见 references/knowledge-base.md §r1611C-1；本行仅留路由。
- **r1604A-2 / r1604A-3 / r1604C-1** Dify 成员角色变更、72h 邀请链接与 PAT 权限范围（历史路由合并）→ 全文见 `references/knowledge-base.md`。
- **r1604C-2 / r1604C-4** Dify PAT 生命周期与跨工作区账号归属（历史路由合并）→ 全文见 `references/knowledge-base.md`。

## r1618A-2 · 沙箱启动先自证不会被写坏：写授权覆盖解释器/运行时硬链即 fail-closed；凭据只留受信任父进程，子进程只见会话占位与私有代理能力（来源：omnigent-ai/omnigent `docs/CLAUDE_SANDBOX_TESTING.md` SHA `5ea5d22c41c07ee8f7d12f76978dfa0b8fa2f3e0`，2026-12-26 r1618-A 经 GitHub MCP 实拉；逐串命中 `OMNIGENT_CLAUDE_CLI_E2E` / `link-mode = "copy"` / `distutils-precedence.pth` 全库 0）
- **★启动前自检**：sandbox write grants 覆盖 Python 解释器、运行库或框架代码就拒启动；可写 workspace 里的 editable install、指向可信运行时的硬链也会 fail-closed（依赖用 copy/COW，`link-mode = "copy"`）；trusted probe 用 `-I`，不看 `PYTHONPATH`/user site，只允许已知 `.pth` 行。代理能力经 0600 私有 settings 文件下发，不进子进程 env/args/序列化策略；未认证客户端在凭据解析前先收 407；`apiKeyHelper` 子进程只见占位符。
- **★验收要正面证明入口跑过**：再查私文件拒绝、子进程无真凭据、直连网络被阻、授权外无写；只验“进程启动”不验这些等于没测。`os_env` 未启或 `sandbox.type: none` 时 skills/hooks/本地 MCP 不在此围栏内；进程内 Python 工具与远程 MCP 也不由 CLI wrapper 包含。提升层：工具（沙箱启动门）／工作流（隔离验收矩阵）／可复用 Skill（凭据隔离检查单）。触发词：fail-closed、write grants、hard links、-I probe、proxy capability、407 before credential resolution、containment probe。全文见 `references/knowledge-base.md` §r1618A-2。
