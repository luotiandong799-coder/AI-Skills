
> **[kb-split-v2] 2026-12-26 两层索引改造**：原有 786 节 / 1442731 B 正文已**逐字外置**到 `kb/` 下 25 个分片（单片 ≤60000 B，节不被切断），本文件只保留原始说明 + 分片索引。查法：先在本表定位片号 → `Grep` 该片 → 读 1 节。原文字未改、只换路径。

## 分片索引

| 片 | 文件 | 节数 | 字节 | 首节 | 末节 |
|---:|---|---:|---:|---|---|
| 1 | `kb/001.md` | 34 | 59,141 | 本地来源（file:// 与本地路径）必须与远端同权入锁，否则本地安装就是审计盲区（来源：v | 破坏面预检可以做成「产品内版本化规则集」：升级时对存量自动检测，检测器自身须容错（来源：n8 |
| 2 | `kb/002.md` | 34 | 57,138 | 供给面一致性要能机检：in-tree == lockfile == upstream 三方比 | r541B · 退场记两个日期（服务停止日≠数据删除日）+ 保留期可调但有硬顶，未选定时用硬 |
| 3 | `kb/003.md` | 17 | 58,577 | r545B · 实例-分支拓扑与单向流动纪律：同一实例不要既 push 又 pull（双向流 | r558B · 模型请求参数的能力假设按「家族 × 版本」维护：关闭型优化在新家族上从优化变 |
| 4 | `kb/004.md` | 26 | 59,236 | r559A · schema 变更的兼容窗口 = 活跃进程里已缓存计划的寿命，须「自愈 +  | r572C 下沉条目：并发限流器的槽位必须在同一执行上下文中获取与释放（来源：pydanti |
| 5 | `kb/005.md` | 34 | 58,012 | r573A/C 下沉条目（2026-10-15，来源见文末，均为一手实拉） | r606A · 上游版本更新后索引快照必须重索引并重新审计，陈旧快照等于错误分发（来源：gi |
| 6 | `kb/006.md` | 33 | 57,860 | r609A 下沉（GitHub 面一手 `gh api` 200 逐串命中，2026-10- | r637A 下沉条目 · 依赖上界有三种成因，两条常见修复路径都会失效（来源：api.git |
| 7 | `kb/007.md` | 33 | 59,815 | r637C 下沉条目 · 技能"摘除"不是单一动作：目录可见性 / 已装副本 / 命名空间  | r652C-1 · diff 必须覆盖引用型字段：只改连接引用过去会被判「无变更」而根本不被 |
| 8 | `kb/008.md` | 44 | 59,789 | r652C-2 · 每个阶段的超时要各自有名、有默认值、有关闭码，集中在一张常量表里；心跳静 | r681A-5 · 可恢复性要声明谱系形态：线性无分支 vs 可分叉，两形的验收不同（来源： |
| 9 | `kb/009.md` | 30 | 59,836 | r682A · 发布不可变的反例判据：审核中间态会推进「最新指针」，在无人改动的情况下打断在 | 同一份变更事实要出两份产物：Release notes 给人读（可折叠分区），Changel |
| 10 | `kb/010.md` | 28 | 58,718 | 回溯式巡查必须周期性「全量重扫」，而不是只从上一次回移游标往前推进：游标会固化当年"判定为不 | 权限面收紧只对新签发的凭证生效：存量凭证保持旧作用域，且「不带资源标识的端点」必须给出自己的 |
| 11 | `kb/011.md` | 28 | 54,385 | 运行时可得性由制品档位决定而不是配置项：同一版本号下不同镜像档位能力集不同，停供只作用于新增 | r717A · 备份与版本契约：活文件不是备份、恢复不在原地、兼容闸门是双向的（来源：doc |
| 12 | `kb/012.md` | 15 | 56,912 | r955C · 发布修复五条：修复入口按"有没有已验证回滚"分流 · 修复器不能跑在被修对象 | r1008B · 基础设施迁移回滚纪律（AP K8s 升级 12–24h 事故）：回滚计划须 |
| 13 | `kb/013.md` | 18 | 58,431 | r1008C · AP canary 部署架构：DB 成员资格+Redis 缓存运行时切换  | r1037A · 自动回滚的前提是"可验证的未变"，不是"手里有备份"：未知状态永不算 sc |
| 14 | `kb/014.md` | 29 | 58,612 | r1037B · 异步接管的退出码必须说"受理"而不是"完成"：exit 75；而停服务会顺 | r1042B · Git 的渠道语义：stable/beta/dev 各选什么，以及"更新不 |
| 15 | `kb/015.md` | 25 | 59,094 | r1042C · 插件"拿不到/不兼容"是具名警告，核心更新继续；但"精确 pin 的工件完 | r1045A · 自更新的"第一跳"修不了自己：修好的是下一版，坏的这一版只能手动过一次（来 |
| 16 | `kb/016.md` | 32 | 58,767 | r1045A · 快路径查"身份"，慢路径查"内容"：全量指纹只留给恢复与修复（来源：同上； | r1047B · 多 agent 库迁移：彩排能在还能回滚时做，活迁移前必须"每个库都有验过 |
| 17 | `kb/017.md` | 30 | 59,566 | r1047B · "包提交"是回滚能力的分水岭：提交后只剩 doctor --fix，且回滚 | r1049B · 降级的三道硬墙：迁移不反演、服务忽略覆盖变量、新库缺旧表（来源：同上；逐串 |
| 18 | `kb/018.md` | 28 | 58,641 | r1049C · 快照能不能用来恢复，由"写入指纹有没有变"决定，不由"文件在不在"决定（来 | 持久小存储的「结构演进作用域」与「删除可逆性」必须写进契约：改结构只作用新数据，删记录无回滚 |
| 19 | `kb/019.md` | 33 | 58,016 | 生命周期钩子要按「触发次数」分档（deploy 型一次 / activate 型每次），撤除 | r557A/B 两条下沉条目：① **编辑态字段会顺着部署路径泄进持久层与 git**——编 |
| 20 | `kb/020.md` | 21 | 59,998 | r557C 下沉条目：**依赖冲突的修法是「取最小放宽量 + 在约束旁记录理由 + 上界不触 | r985B · 发布是"校验→pending→扫描→可见"的四段闸，过审扫描不阻断发布但也不 |
| 21 | `kb/021.md` | 47 | 59,779 | r985B · 发布是内容寻址的：文件没变就跳过，但"改分类/话题"会解除跳过并强制发下一  | 运行时可得性由制品档位决定而不是配置项：同一版本号下不同镜像档位能力集不同，停供只作用于新增 |
| 22 | `kb/022.md` | 83 | 57,079 | 发布治理要管「存储体积」这一维度：匿名快照按引用关系回收，快照创建必须原子，替换命名快照不得 | r1215C-3 · 迁移前盘“画布外依赖”：连接不随平台走、专用账号、旧 key 视为暴露 |
| 23 | `kb/023.md` | 25 | 59,590 | r1216A-1 · 环境不是“多开一个实例”，是三层各堵一个洞：构建隔离 / 变更留痕 / | r1307B-3 · 变更激活默认只读 plan：留档原始字节与哈希，回滚先全量校验再动手， |
| 24 | `kb/024.md` | 36 | 59,390 | r1323C-3 · 回执两时间不同义：scheduledAt 按投递类型分叉、delive | §r1576A-2 · 升级失败回滚要保住"已迁走的数据"与"原文件可再导入"（全文见 `r |
| 25 | `kb/025.md` | 23 | 37,812 | §r1576C-2 · 预演 exit 0 也可能"不可升级"：必须读结构化失败清单（全文见 | r1618C-2 · 可空列的三段部署与回滚地板：schema-only → reader  |

## r1200C-1 · 升级检查六状态：只有 SAFE 能自动写，CUSTOMIZED/RETIRED 必须人工决策（来源：docs.langflow.org `lfx-compatibility` 37,355B，2026-12-09 r1200C 实拉；逐串命中 `[OK]` / `[SAFE]` / `[BREAKING]` / `[BLOCKED]` / `[CUSTOMIZED]` / `[RETIRED]` / LFX 发布包内的 `component_index.json`（位于其 `_assets` 目录） / `langflow upgrade-check`）
- **`lfx upgrade` 默认只读**：逐组件对照随 LFX 发布的 LFX 发布包内的 `component_index.json`（位于其 `_assets` 目录），每个节点打一行状态，**不改文件**。
- **六状态各管一件事**：`[OK]` 与当前注册表一致；`[SAFE]` 代码变了但升级能**保住每条连接和已存值**，`--write` 可自动应用；`[BREAKING]` 升级会丢连接/存值，或需要一个没人给的输入；`[BLOCKED]` 该组件类型在当前 LFX 构建里不存在（常见于 bundle 未安装）；`[CUSTOMIZED]` 组件代码在 flow 里被改过或在可视化编辑器里 dismiss 过更新；`[RETIRED]` 组件已退役，**运行时必失败**，行内会写清哪个版本退役、由谁替代。
- **写回规则不对称**：`--write` 只应用 `[SAFE]`，对 `[CUSTOMIZED]` 和 `[RETIRED]` 一律不动；`[RETIRED]` 即使不加 `--strict` 也返回非零，`[CUSTOMIZED]` 只在 `--strict` 下失败。→ 判据：**"能自动修"只等于 SAFE**，别把 BREAKING/CUSTOMIZED 交给 `--write` 静默处理。
- **升级服务器前先全库体检**：`langflow upgrade-check` 检查服务器数据库里所有已存 flow，是只读报告；`lfx run/serve --upgrade-flow=check` 要求全部最新否则非零，`=safe` 只在内存应用安全升级后运行。
- **版本钉法**：`lfx~=1.14.0` 允许 1.14.x 的补丁、不跨到 1.15；主次版本必须与导出 flow 的 Langflow 对齐。
- **提升层**：工具（六状态判读）/ 工作流（升级前体检与写回边界）。

## r1200C-3 · 归档是"下线"不是"删除"：保留状态、切断接入、恢复要重新发布（来源：docs.n8n.io/changelog n8n 3.3 段 1,399,893B，2026-12-09 r1200C 实拉；逐串命中 `archive an agent instead of deleting it` / `Show archived agents` / `Unarchive` / `archive_agent` / `includeArchived`）
- **归档动作 = 取消发布 + 断渠道 + 停定时**：n8n 归档 agent 时**取消发布**，断开它的渠道、停掉定时任务，但**保留配置、版本、会话、执行日志、记忆、知识库与渠道设置**；不是删除数据。
- **归档态是只读且默认隐藏**：从 agent 列表消失，打开 `Show archived agents` 才看得到；仍可在 builder 打开，但**只读、不能发布、不能运行**。
- **恢复不等于回到原状**：`Unarchive` 后返回的是**未发布态**，必须再次 publish 才会重连渠道与定时；要永久删除也必须**先归档再删除**。
- **调用方会留下悬空引用**：把归档 agent 当 sub-agent 的 agent 会保留引用并显示 `Archived` 徽标，调用时报错要求先恢复。→ 判据：**归档前先查"谁在调它"**，否则断的是下游。
- **接口与导出同步改名**：MCP 的 `archive_agent` 取代 `delete_agent`；项目导出参数 `includeArchivedWorkflows` 改为 `includeArchived`，置位后连归档 agent 一起导出。
- **提升层**：工具（归档/恢复接口）/ 工作流（下线前依赖盘点与恢复后重发布）。

## r1215A-3 · 升级先按“影响级别 + 运行量”排序，再按发现顺序修（来源：n8n《n8n v3 is here - what you need to know》2026-12-02，32,344B / 7,209 字，2026-12-10 r1215A 本轮实拉；逐串命中 `Every issue has one, from 'Upgrade blocked' to 'Capability removed', so you know what to fix first` / `sort by most runs to fix your busiest workflows first` / `mark them 'won't fix' in one go` / `there's no direct path from 1.x to 3.x` / `Upgrade a test or staging instance first, then production` / `moving to 3.x is one way`）
- **影响级别决定修复顺序，不是严重程度形容词**：报告把每个问题归到 `Upgrade blocked` → `Capability removed` 等级别；先修“会挡住升级”的，再修“能力被移除”的。→ 判据：**升级计划里必须有一列“影响级别”，只写 P0/P1 而不写它挡不挡升级，排序仍是拍脑袋**。
- **按运行量排序，先修最忙的工作流**：`sort by most runs to fix your busiest workflows first`——同样级别下，先处理跑得最多的；修一个高频流程等于消掉大部分暴露面。→ 判据：**修复清单要带“近 30 天运行次数”**，否则会把时间花在几乎不跑的僵尸流程上。
- **“不会修”也要成批落状态，不能留在待办里**：报告支持批量选中后迁移、通知 owner、或一次性标 `won't fix`。→ 判据：**每条发现必须有终态（已修 / 不会修 / 待定）和 owner**；只标“待定”等于把风险留到升级当天。
- **跨大版本没有直达路径**：1.x 必须先到 2.x，再到 3.x；升级是单向的，回退只能靠完整备份恢复。→ 判据：**升级单要写“从哪版到哪版、经不经过中间版、回滚靠什么”**，不能写“直接升最新”。
- **先在测试/预发跑，再上生产**：`Upgrade a test or staging instance first, then production`；Cloud 也不会自动跨大版本，保持原大版本直到你主动切。→ 判据：**没有预发验证记录的升级，不算可执行计划**。
- **报告可交给 agent 做重复搬运，但行为要人工复验**：报告能被 MCP 客户端读取并批量迁移；机器适合做“改配置、搬节点”的重复部分，升级后行为是否等价仍要人跑关键路径。→ 判据：**自动化只覆盖“改”，验收必须覆盖“跑”**。
- **与既有迁移条目的分工**：已有条目管破坏性变更三件套、数据库单向迁移、静默忽略与迁移报告自查入口；本条补**影响级别排序、按运行量排优先级、won't fix 终态、跨版本路径与预发顺序**，重叠约 35%，独有增量 >65%。
- **提升层**：工作流（升级排序与预发门禁）/ 工具（Migration Report 与批量状态）/ 可复用 Skill（升级排期检查单）。触发词：Migration Report、Upgrade blocked、Capability removed、most runs first、won't fix、no direct path、one way、staging first。

## r1215C-1 · 无导入器的平台迁移：先盘点成资产表→按“关键度”而非复杂度选第一个→同输入双跑→先切触发再暂停旧系统（来源：Activepieces《How to Migrate From Gumloop to Activepieces by Hand》2026-12-10，180,193B / 19,394 字，2026-12-10 r1215C 本轮实拉；逐串命中 `Rebuild each Gumloop workflow by hand` / `there is no automated import` / `Inventory every workflow: its trigger, its steps, the apps it touches, who depends on its output, and how often it runs` / `Document each one well enough that someone else could rebuild it without opening Gumloop` / `Rebuild the smallest workflow first` / `Rank by criticality first, then by app count. The simplest valuable workflow goes first` / `run both side by side on the same inputs and compare outputs until they match` / `Switch the trigger to the new workflow, then pause the Gumloop one rather than deleting it` / `A rebuild has a real price in hours and risk, and a migration with no clear gain only spends both`）
- **没有导入器就按“重建”排期，不按“导入”排期**：源与目标都没有 export-to-import 路径时，每个流程都是一次手写重建；这反而给了你一次“哪些流程值得活下来”的筛选机会。→ 判据：**计划里不能出现“导入完成”这种里程碑**，只能有“某流程重建并验收完成”。
- **先盘成一张工作流资产表**：每行至少 **流程名 / 触发方式 / 涉及应用 / AI 步骤 / 凭据 / owner / 月运行量 / 关键度 / 重建顺序**。文档要写到“别人不打开旧平台也能重建”的程度；这张表是旧平台关掉后唯一的地图。
- **第一个重建对象按关键度选，不按复杂度选**：先做“应用少、凭据少、风险低，但坏了团队会立刻注意到”的最小有价值流程；不要拿一个无人关心的玩具流程练手，也不要一上来啃业务关键流程。同关键度下再按应用数从少到多。
- **同输入双跑是唯一验收证据**：新旧两套吃同一批真实输入，逐字段比到一致；触发源不能在两边不同。切流顺序固定为 **先切触发源 → 再暂停旧系统**，旧系统暂停而不是删除，保留回退位。
- **先问“不迁会怎样”**：流程正常、团队熟悉、成本/托管/控制都没有推力时，不迁。重建的小时数与风险是真实成本，没有明确收益的迁移只会同时花掉两者。
- **与既有迁移条目的分工**：已有 Strangler 条目管代码模块的叶→中→根替换，数据库条目管 expand-contract；本条补**自动化平台无导入器时的资产表、关键度排序、双跑验收、切触发后暂停不删、无收益不迁**，重叠约 30%，独有增量 >70%。
- **提升层**：工作流（迁移排期与回退位）/ 可复用 Skill（平台迁移检查单）。触发词：no importer、rebuild not import、workflow inventory sheet、criticality first、smallest valuable、side by side、switch the trigger、pause not delete、no clear gain。

## r1215C-3 · 迁移前先盘“画布外依赖”：连接与凭据不随平台走，新建自动化专用账号、旧 key 视为暴露、入站调用方最后改指（来源：同上，2026-12-10 r1215C 本轮实拉；逐串命中 `Find credentials and webhooks that live outside the workflows` / `workflows hide dependencies in places the canvas doesn't show` / `every app the workflow touches needs a fresh connection created from scratch` / `an account dedicated to automation where you can, not a personal login that disappears when someone leaves` / `treat it as exposed once the migration ends` / `Revoke the old keys only after the side-by-side stage confirms the new flow is carrying the load` / `Only after the later side-by-side stage should you repoint real senders`）
- **画布只显示节点，不显示依赖**：迁移前要单独盘三样——账号里的已保存连接、节点里粘贴的 API key、以及画布外调用旧 webhook URL 的系统。→ 判据：**依赖清单要包含“谁在调这个 URL”，否则切流当天才发现漏了调用方**。
- **连接不随平台迁移，每个应用都要从零新建**：用**自动化专用账号**授权，不用某个人的登录；个人登录会随人离职一起失效，把整条流程变成孤儿。
- **旧平台的 key 一律按“已暴露”处理**：它曾长期住在一个你正在离开的系统里；吊销时机在双跑确认新流程已承载负载之后，不是迁移开始就删。
- **真实调用方最后才改指**：试点阶段只用手工构造的真实历史 payload 打新 webhook，旧发送方保持不动；直到双跑通过，旧流程仍是 source of truth，再把真实 sender 指到新地址。
- **切流后四类典型故障按因修**：sender 408→先立即应答再异步处理；payload 过大→传链接或拆请求；运行超时→拆小流程、裁慢步骤；认证/连接不存在→重连账号并用真实数据重跑。先修应答模式，避免 sender 重试造成重复运行。
- **与既有 webhook 条目的分工**：已有条目管签名校验、幂等键、200 只代表准入；本条补**迁移场景的域外依赖盘点、专用账号、旧 key 暴露与吊销时机、调用方改指顺序、切流四症状**，重叠约 30%，独有增量 >70%。
- **提升层**：工具（连接与凭据盘点）/ 工作流（切流顺序与回滚位）/ 可复用 Skill（迁移依赖清单）。触发词：credentials outside workflows、saved connections、dedicated automation account、treat as exposed、revoke after side-by-side、repoint senders、inbound webhook callers、408、payload too large、connection not found。

## r1216A-1 · 环境不是“多开一个实例”，是三层各堵一个洞：构建隔离 / 变更留痕 / 单向晋升（来源：blog.n8n.io《Why you need environments: how one tweak can have consequences》2026-12-01，43,363B / 14,234 字，2026-12-10 r1216A 本轮实拉；逐串命中 `One instance did three jobs` / `Test data was real data` / `There was no record of the previous version` / `There was no way back` / `n8n doesn't sync credential or variable values between environments, only stubs` / `users can't edit source-controlled resources in that instance. Changes have to arrive from Git` / `Pulling overwrites changes in n8n that aren't stored in Git, so push your work before you pull` / `n8n also pushes the saved version of a workflow, not the published one` / `n8n recommends against pushing to and pulling from the same instance`）
- **单实例同时承担构建、测试、生产，是环境缺失而不是操作失误**：原文的周五事故里，同一个人在生产画布上改规则、拿真实线索当测试数据、没有上一版可回退；四件事合起来才导致“改完就上线、坏了只能凭记忆重建”。→ 判据：**一次改动同时要负责“试”和“跑”，就没有环境**；不是靠提醒“小心一点”能补的。
- **第一层：两个实例 + 生产受保护 + 凭证值各自配**：开发/生产分实例，开发用沙箱 CRM 的独立凭据；`Protected instance` 打开后，生产里的源码受控资源不能手改，变更只能从 Git 进来。环境同步的只有 credential/variable **stubs**，值必须各实例自己填——这正是让开发连沙箱、生产连真实系统的机制。→ 判据：**验收不是“有两个 URL”，而是“生产不可手改 + 两套凭证值确实不同”**。
- **第二层：Git 记作者与一句话变更，但 n8n 里是保存版不是发布版**：每次 push 带上选中的工作流、tag、凭据/变量桩，形成一条有作者和 message 的 commit；`Pulling overwrites changes ... not stored in Git`，所以 **先 push 再 pull**；push 的是 saved version，生产还要单独 publish。→ 判据：**“Git 里有”只证明草稿在，不证明线上在跑**；pull 前没 push 的本地改动会被静默覆盖。
- **第三层：晋升门放在 Git 的 merge，回滚是 revert 后 pull**：多实例多分支=PR 合并后在生产的 Pull，安全层更厚、支持两个以上实例但手工步骤多；多实例单分支=一实例 push 另一实例 pull，最快但误推可直达生产。回滚不靠重建：在 Git provider revert 那次 merge，再在生产 Pull，上一版规则回来。官方明确不建议同一实例既 push 又 pull，工作流应单向（要么流向 Git，要么从 Git 流出）。→ 判据：**“谁批准上线”发生在 merge，不在 n8n 的发布按钮**；没有 merge 门就没有晋升，只有直接改生产。
- **何时值得上**：自己一个人、周末实验，一个实例够用；一旦有别人依赖这条工作流，就必须先决定“在哪构建、在哪测试、谁批准”。合理的第一步是两个环境 + 一种分支模式，团队变大再加 Protected instance 与 review。→ 判据：**先有依赖者，再有环境**；在周五下午之前搭，比周一早上收拾便宜。
- **与既有发布条目的分工**：已有条目管发布说明、依赖破坏面、版本与回滚语义；本条补**环境三层的职责划分、Protected instance 的“只能从 Git 来”、stubs 与值分离、单向流、merge 门与 revert+pull 回滚**，重叠约 35%，独有增量 >65%。
- **提升层**：工作流（环境晋升与回滚）/ 工具（Protected instance、credential stubs、两种分支模式）/ 可复用 Skill（环境上线检查单）。触发词：environment、Protected instance、credential stubs、push before pull、saved not published、multi-branch、single branch、revert then pull、one-way flow。

## r1216C-2 · API 契约冻结要进发布门：三模式各自能收什么、未知适配器 422、破坏性变更先列清单（来源：Langflow《Langflow 1.14》2026-12-08，6,035 字，2026-12-10 r1216C 本轮实拉；逐串命中 `The API contract is now frozen` / `POST /api/v2/workflows runs a flow in sync, stream, or background mode` / `A sync response, and a completed background result, include outputs and session_id` / `Submitting a background run returns a job_id` / `stream_protocol must name a registered adapter. An unknown value returns 422` / `Request-level variables are passed in the globals field in sync mode. A stream or background request that includes globals returns 422` / `The Workflow API no longer accepts X-LANGFLOW-GLOBAL-VAR-* headers` / `Python 3.10 is end of life, and Langflow 1.14 no longer supports it`）
- **★“契约冻结”不是“以后不会变”，而是“再变必须走破坏性变更流程”**：Workflow API 从 beta 转正式并冻结契约；冻结的价值是客户端可以按版本钉住，代价是每次破坏都要显式列清单、给迁移路径。→ 判据：**发布门要问“这次改了契约没有”，而不是“这次是不是 GA”**；GA 只说明稳定承诺开始生效。
- **★三种模式不是同一个接口的三种性能档，返回值与身份都不同**：`sync` 直接返回 `outputs` 与 `session_id`；`background` 先返回 `job_id`，再靠 `GET /api/v2/workflows?job_id` 读结果、`POST /api/v2/workflows/stop` 停止、`GET /api/v2/workflows/{job_id}/events` 读事件；`stream` 走事件流。→ 判据：**调用方要按模式写三套处理**，不能拿 sync 的字段去解析 background。
- **★输入约束是逐模式的，不是全局的**：请求级变量只在 `sync` 的 `globals` 字段里收；`stream` 或 `background` 带 `globals` 直接 422。`stream_protocol` 必须写已注册的 adapter，未知值同样 422。→ 判据：**发送前先按模式校验参数**；422 是契约拒绝，不是可重试的瞬时错误，重试只会再撞一次。
- **★破坏性变更要单独列，不要混在“新功能”里**：`X-LANGFLOW-GLOBAL-VAR-*` 请求头不再接受，必须改到 JSON body 的 `globals`；Python 3.10 已 EOL、1.14 不再支持；Python 3.15 仍是 preview。→ 判据：**升级前置扫描三件事**——旧 header、Python 版本、模式专属参数；三项任一命中就先迁移再升。
- **★契约冻结后，客户端要钉版本并跑契约测试**：把 `x-api-key`、JSON body、三模式返回结构、422 条件写成可重复的契约用例；每次升级先跑用例，不靠“上次能通”推断这次能通。判据：**没有契约测试的升级只是祈祷**。
- **与既有 API 条目的分工**：已有条目管三模式与鉴权、同步/异步/流式选择；本条补**契约冻结的发布门含义、三模式返回身份差异、逐模式输入约束与 422 判据、两个破坏性变更的前置扫描、契约用例钉版本**，重叠约 40%，独有增量 >60%。
- **提升层**：工具（三模式客户端与契约用例）/ 工作流（升级前置扫描→迁移→回归）/ 可复用 Skill（API 契约冻结检查单）。触发词：API contract frozen、sync stream background、job_id、stop job、job events、registered adapter、422、globals field、X-LANGFLOW-GLOBAL-VAR、Python 3.10 EOL、contract tests。

## 学习轮沉淀区（本段）
（r历史 起的连续学习轮章节共 262 章已下沉 references/knowledge-base.md §≤200迁移，正文留此指针）

## r1218A-3 · 计划内重写按终态收敛：过渡期可断，但断点必须声明、可逆、完成时全量验证（来源：GitHub `backnotprop/pstack`·`skills/principle-outcome-oriented-execution/SKILL.md`（SHA `c49be0bc74783f0dee013101365ae09b2abb48a2`），2026-12-10 r1218A 本轮实拉；逐串命中 `Optimize for the intended, verifiable end state rather than preserving smooth intermediate states` / `Keeping every intermediate step fully stable often creates temporary compatibility code that becomes long-lived debt` / `Prioritize end-state integrity over transitional stability` / `Intermediate breakage is acceptable when it is planned, scoped, and reversible` / `Use this for planned rewrites and migrations with explicit phase boundaries` / `Declare where temporary breakage is acceptable` / `Keep high-signal checks for actively touched areas while migrating` / `Require full static and runtime verification at plan completion`）
- **★优化目标写成"可验证的终态"，不是"每一步都平滑"**：为了让每个中间步骤都保持完全可用，常会造出一批临时兼容代码；迁移结束后它们变成长期债。→ 判据：**过渡代码必须有删除日期与删除条件**，否则它不是过渡，是新架构的一部分。
- **★允许中间断，但断点必须同时满足三点：计划内、范围受限、可逆**：没有回退路径的"先断再说"不是本原则，是事故。→ 判据：**断之前先写清"断哪一块、影响谁、怎么退回去"**；三项缺一就改用 expand-contract / Strangler 的并存式迁移。
- **★迁移中只保留"正在改的区域"的高信号检查，完成时再上全量静态 + 运行时验证**：中途追求全绿会迫使你维护大量临时兼容代码；完全不检查又会把错误带进终态。→ 判据：**检查强度随阶段变化**——迁移中盯 touched area 的核心路径，收口时静态检查与真实运行全量跑一遍，不能拿"中途一直绿"代替终态验证。
- **★这条只适用于有计划阶段边界的重写/迁移**：真实用户在线、无回退位、或外部契约必须连续的场景，不能拿"终态优先"当借口跳步。→ 判据：**先确认有没有"计划阶段边界"与"回退位"**；没有就老老实实并存迁移。
- **与既有条目的分工**：r1215C-1/3 管平台迁移的资产表、双跑、切流与画布外依赖；expand-contract 管数据库扩缩；本条管**计划内代码重写的终态优先、过渡债清除、断点三条件与阶段化验证**，重叠约 30%，独有增量 >70%。
- **提升层**：工作流（重写阶段门与回退位）/ 可复用 Skill（终态收敛检查单）。触发词：outcome-oriented execution、end-state integrity、transitional stability、intermediate breakage、planned rewrite、explicit phase boundaries、temporary compatibility code、long-lived debt、full static and runtime verification、reversibility。
仓库发布与依赖维护（合并 Claude Code 自动化 Skill 的 Changelog Miner、Release Notes、Dependency Guard 三个能力：从代码改动找关键变更补遗漏、从 diff 提炼用户可读的更新说明、升级依赖前先看破坏面）。当需要为仓库写更新说明/发布说明、梳理一段改动里哪些是关键变更哪些有遗漏风险、升级依赖前评估影响范围时使用。不用于日常 git 操作（走 github skill / gh CLI）、不用于排障（走 wb-debug-loop）。、输入集版本化、评测集版本、复现门票、未版本化不许续、增量版本、旧引用钉旧版、兼容面判定、存量自动升级、新老行为并存、版本区间声明、特性声明单一来源、轻量版本化、发布态语义、草稿发布不可变快照、回滚重发旧版、提升扇出、停用挡在用、交付证据门槛、3 个真实可访问不重复案例、完整交互过程、评分项与否决项分列、证据可复跑、配对按稳定 id 优先于名称、改名因此降为非破坏性、rename-column、破坏性判定只留丢数据操作、拒绝集显式枚举且拒写、swap cycle 拒绝、id 跨表冲突、包内重复 id 拒绝、旧包按名配对静默采纳包 id、竞态限制诚实声明、diff 面板锚点、top panel 将被更新的一方、推拉面板互换、节点级 JSON diff、trustedSource、clearBindings、credential blanking、一路由一读模型、license 只 gate 写、RBAC_ACCESS_POLICY_BINDING_LOCKED、replace vs append、aes-256-gcm、MAX_BYTES_OVERHEAD、CBC fallback、多段推送第二段被拒、stable vs beta tag、renovate 只取稳定、apiKeyId 计数键、轮换不重置预算、ms_outlook 重命名、回调 URI 变化、required_mcp_variables、默认租约载体、重启丢租约、active_slots 不释放、os.path.exists 对远端恒假、python_version.txt unknown、加入与移除判据不对称、发布提交重解析锁、release 夹带依赖升级、缓存失效、先删叶子再删父、删除失败保留行可重试、重发布不影响在飞、恢复前先落定草稿、停服窗口零工作、候选自检只读、恢复凭证前置、raised-floor preimage、restore manifest 契约、null preimage、旧备份不盖新数据、跨账户只换包、runuser 探测、node 服务占库、service-definition warning 不回滚、候选代判准入、admission installed、不代启 node、wrapper 不改写、报告脱敏闭集 code、candidate-config-read、单子进程读取、Control UI helper、managed-service-stop-failed、restart-unhealthy 竞态、ownership deadline、第一跳修不了自己、快慢双轨校验、路径按值重写、运行时由服务钉、插件故障不进 readiness、安全拒绝不换源、诊断可后置实证不可、每秒回问授权、进度不顶替原因、预演只带引用、分期预算绝对总限、恢复作业活过更新器、回滚以迁移为界、前置闸门零改动、读连接先交还、元数据只读快照一次、停服前查插件、回滚保留后改动、恢复票一票一操作、权限只修位、收据非授权、修复验现装、外部替换只退役、缺租约看是否已动、关账不清场、补装空隙、五类拒绝、交接只观察、三验不看时间戳、回滚不重放、内容先行版本后发、每库恢复归档、提交即分水岭、号同不等于物同、确认三绑、通知先解析身份、等通知10秒、报告为准、授权随活、按副作用授权、回收持有者白名单、sd-pam不算持有、未启用插件结算、结算不等于已迁移、二十分钟预捕获、我停的我起、清理只放弃迁移原件、中断条目不是否决项、收据不跨单、目标选定即冻结、按回滚状态分流、unit卸载重载身份、报告失败不回滚、空闲七类持有、形状精确匹配、倒计时不可重置、按副作用退避、同版本补欠账、状态未知要显式、失败归档看现役、读不抢写锁、选择不等于可用、回滚换锚点、校验面写死、三处身份独立、降级三道硬墙、指纹定资格、未停即手工、恢复记录总闸、中性库两问
> 学习轮/来源条目共 369 节，原文已整段下沉 `references/knowledge-base.md`（按 `rXXXX` 或关键词检索）；正文只保留常驻操作手册。

## r1241A-1 · 复核要有基线：同一缺陷不重复报、已知缺陷不阻塞、下轮只读变更单元（来源：GitHub `cloudflare/security-audit-skill`·`README.md` SHA `fb9ea87ae96896`，2026-12-11 r1241A 本轮实拉；逐串命中 `the content id of each reviewed file and the findings` / `it does not report again a defect that the audit already listed in the files of the change, and it never blocks a merge on one` / `The next unit review reads only the units whose files changed. A finding that is still present keeps its id.` / `about 13% of the units and 16-20% of the tokens of a full audit`）
- **★第一遍全量复核必须落一份基线**：每个被复核文件的**内容 id**（哈希）＋本轮全部发现，构成 baseline。→ 判据：**没有基线的复核只能一次性用**，下一遍还得全量重读。
- **★变更复核对"已知缺陷"有两种处理，且都不是默认报**：若该缺陷已在基线里、且落在本次改动的文件里——**不重复报**；**也绝不因为它阻塞合并**（历史遗留不该由本次改动背锅）。→ 判据：**新改动只判"这次带进来的"**。
- **★增量轮只读变更单元**：对比内容 id，只复核文件变过的单元；**仍然存在的缺陷保留原 id**（id 稳定才能跨轮追踪与合并）。实测增量约占全量 **13% 的单元、16–20% 的 token**。→ 判据：**先算 diff 再决定读哪些**。
- 落地动作：`unit-review plan --baseline <path> --stale-only` 只产出变更单元的复核包；`--baseline` 把已知发现一并喂给单次改动复核，用于抑制重复报。
- 提升层：工作流（复核节奏与基线治理）/ 工具（内容 id 与 `--stale-only`）。触发词：baseline、content id、增量复核、不重复报、不阻塞合并、finding id 稳定、13% 单元。

## r1247A-1 · API 进 GA 就冻结契约：三种调用模式各有一套产出物，非法组合必须 422 而不是静默忽略（来源：Langflow《Langflow 1.14 released》，2026-12-08，2026-12-11 r1247A 实拉 6,383 字；逐串命中 `The API contract is now frozen` / `runs a flow in sync, stream, or background mode` / `A sync response, and a completed background result, include outputs and session_id` / `stream mode delivers events` / `Submitting a background run returns a job_id` / `read a background job's results with GET /api/v2/workflows?job_id` / `stream_protocol must name a registered adapter. An unknown value returns 422` / `A stream or background request that includes globals returns 422`）
- **★一个端点三种模式，产出物不同，客户端必须先声明再解析**：`sync` 等完成返回单个 JSON（`output.text`）并带 `session_id`；`stream` 只发事件；`background` 立刻返回 `job_id`，结果要另取（`GET ?job_id` 读结果、`POST /stop` 停、`GET /{job_id}/events` 读事件）。→ 判据：**按“一个响应结构”写客户端，切到 stream/background 必然解析崩**；调用前先选模式，再按该模式的字段契约解析。
- **★只在某模式合法的参数，进错模式要报 422，不能当没看见**：请求级变量 `globals` 只在 `sync` 接受，`stream`/`background` 带 `globals` 直接 422；`stream_protocol` 必须是已注册适配器，未知值同样 422。→ 判据：**静默丢弃参数的 API 会把“没生效”伪装成“成功”**；参数-模式矩阵要逐格测，含“故意传错模式”的负例。
- **★GA=契约冻结，破坏性变更另开版本**：1.14 把 Workflow API 由 beta 转 GA 并冻结契约，同时移除旧的 `X-LANGFLOW-GLOBAL-VAR-*` 头，改为 body 内 `globals`。→ 判据：**冻结后才允许下游钉版本**；升级验收要显式测“旧头是否已被拒”，而不是只看新写法能用。
- **★后台任务的四段生命周期要一起交付**：提交（拿 `job_id`）→ 读结果 → 读事件 → 停止。缺任一段，长任务只能靠轮询超时收场。→ 判据：**只做 submit+poll 的客户端无法优雅取消**；上线前确认 stop 是幂等且能拿到终态。
- **与既有「API 契约冻结/版本化」条目分工**：既有条目管“契约变更要不要升版本、兼容面怎么判”；本条管**同一端点多模式下的产出物矩阵、参数-模式非法组合的 422 语义、后台任务四段生命周期**，重叠约 40%，独有增量 >55%。→ **提升层**：工具（模式化 API 契约）/ 工作流（调用前选模式 + 负例验收）/ 可复用 Skill（API 模式验收单）。触发词：sync/stream/background、job_id、stream_protocol、globals、422、contract frozen、x-api-key。

## r1247C-3 · 技能分发要认“唯一通道”：插件装带命名空间前缀、与手动复制不可并存、第三方市场会漏脚本（来源：GitHub `KKKKhazix/khazix-skills`·`README.md`（23,364★，2026-12-11 r1247C 一手实拉 11,889 字符；同日 Trending 第 5，175 stars today）；逐串命中 `插件装出来的 Skill 会带 khazix-skills: 前缀` / `插件和手动复制选一种就行，别两边都装，免得列表里出现两份一样的` / `有些第三方市场同步慢，或者会漏掉里面的脚本和资料，完整版都以这个仓库和 Release 为准` / `第三方插件目录默认不自动更新` / `打开 Enable auto-update` / `装的时候把整个 Skill 文件夹一起放进去，别只复制单个 SKILL.md`）
- **★同一技能只留一条安装通道**：插件安装会产生带命名空间前缀的名字（如 `khazix-skills:leader`），与手动复制到 `~/.agents/skills/` 的副本并存时，技能列表会出现两份同名能力，触发面与版本都不可控。选定插件或手动其一，卸载另一条。
- **★“市场里有”不等于“包是完整的”**：第三方市场同步可能滞后，或漏掉技能包内的脚本与参考资料；完整版以源仓库与 Release 为准。装完先验证 `scripts/`、`references/` 是否到位，再判断技能能不能干活。
- **★第三方插件目录默认不自动更新**：要跟进版本得在 marketplace 里显式打开 auto-update，或手动执行 update；否则“我明明发了新版”与“本机还是旧版”会长期并存。
- **★安装单位是“整个技能文件夹”，不是单个 `SKILL.md`**：只复制正文会丢掉脚本与引用，技能看似加载成功、实际一到执行就断。
- 分工：与 r1209B“合并技能按整包搬”互补，本点补的是**安装通道唯一性、市场漏件与自动更新默认值**；提升层：工具（安装/升级）/ 工作流（分发验收）/ 可复用 Skill（安装检查表）。触发词：命名空间前缀、两份同名、第三方市场漏脚本、auto-update 默认关、整包安装。

## r1263C-1 · 版本回退是"不支持"操作：降级会把整个物理库阻塞为只读，且旧读端只显示过期状态（来源：OpenClaw 官方《Knowledge local history》`https://docs.openclaw.ai/plugins/knowledge/local-history`（240,710 字符原始页、清洗后 35,378 字符，2026-12-12 r1263C 实拉；逐串命中 `Downgrades are unsupported` / `ordinary Knowledge reads and writes, including attachments, are blocked across every partition in that physical vault` / `History and mutation inspection remain available` / `Switch back to a version with bulk publication and resume using any source request ID` / `Older readers can show stale Git badges`；全库 `不支持降级` 0 命中、`过期徽章` 0 命中））
- **★事实**：当有批量组处于 pending 时切到不支持批量发布的旧版本，**该物理 vault 下所有分区的普通读写（含附件）全被阻塞**，只剩历史与变更检查可用；必须切回支持版本，并用任意 source request ID 继续。
- **★判据**：升级可以单向前进，回退要当成"迁移"来处理而不是"换版本"——先确认没有未结算的批量组，再谈回退。把降级当回滚快捷键，会把整个库卡成只读。
- **★读端滞后是已知现象**：组结算后新读端按组解析 Git 状态，**旧读端仍可能显示过期徽章**。判据：跨版本看同一份历史时，先对齐读端版本，别把旧读端的残留状态当事实。
- **★提升层**：工作流（升级与回退纪律）／可复用 Skill（回退前置检查：pending 组清零、版本能力对照）。触发词：Downgrades are unsupported、blocked across every partition、resume with request ID、stale Git badges

## r1264C-2 · 证据迁移先干跑：预览只报字节与关联数、不发布任何东西（来源：OpenClaw 官方《Knowledge evidence》`https://docs.openclaw.ai/plugins/knowledge/evidence`（6,212 字符，2026-12-12 r1264C 实拉；逐串命中 `Run with dryRun: true and choose representation: "compact" or "expanded"` / `Review the byte and association counts; a preview publishes nothing` / `Keep support for historical Timeline statements as well as current State` / `Annotation evidence stays attached automatically` / `Do not remove a source only because the prose no longer mentions it` / `expanded writes full evidence fields as a new revision; it is a data format choice, not a plugin downgrade path` / `There is no automatic bulk migration, citation pruning, or source deletion`；全库 `publishes nothing` 0、`历史语句` 0 命中））
- **★干跑先看两个数**：`dryRun: true` + `representation: compact|expanded`，只输出**字节数与关联数**，**预览不发布任何东西**；数字不对就先停。
- **★替换证据集的覆盖范围**：要同时保住**历史 Timeline 语句的支撑**和**当前 State 的支撑**，不能只按正文现状删源；**注释（annotation）证据会自动保留**。
- **★删除的唯一理由**：**不要因为正文不再提到某源就删它**——正文措辞变化不是证据失效。
- **★执行与回读**：`dryRun:false` 要带**同一批前置条件**（vault/ontology fingerprint/revision/hash + request UUID + reason）；做完**回读校验 evidence、revision、hash**。
- **★展开不是降级**：`expanded` 只是把完整证据字段写成**新修订**，是数据格式选择，不是能力降级；系统**没有自动批量迁移、引用剪枝或删源**。
- **提升层**：工作流（迁移四步：干跑→审数→带原前置执行→回读）。触发词：dryRun true、publishes nothing、historical Timeline statements、annotation evidence、no bulk migration

## r1265C-3 · 冷清单不等于已加载；安装写盘不等于运行成功——修完 Reload，不要重装（来源：OpenClaw 官方《Manage plugins》`https://docs.openclaw.ai/plugins/manage-plugins`（27,558 字符清洗正文，2026-12-12 r1265C 实拉；逐串命中 `plugins list is a cold inventory check: what OpenClaw can discover from config, manifests, and the persisted plugin registry. It does not prove an already-running Gateway imported the plugin runtime` / `An install can remain saved even if its runtime fails to start` / `Fix the reported problem, then choose Reload in its Lifecycle settings or run openclaw plugins reload <plugin-id> ; repeating installation is unnecessary` / `Reload does not rebuild compiled bundled code`；全库 `cold inventory` 0、`install can remain saved` 0））
- **★清单是冷清单**：`plugins list` 只说明"从配置、manifest 与注册表**能发现**什么"，**不证明运行中的 Gateway 已导入该运行时**；要证明生效必须看 runtime inspect 与插件健康状态。
- **★安装与启动是两件事**：安装可以**已保存但运行时启动失败**；页面会刷新该条目并**持续显示失败**——**修好问题后 Reload 或 `plugins reload`，不要重复安装**（重装既不改结果，又可能触发又一次同意流程）。
- **★Reload 的能力边界**：Reload 刷新后端插件与其包条目、保留启用状态与浏览器连接，但**不重建已编译的捆绑代码**；发现型（`plugins.load.paths`）与捆绑插件走同一动作；**声明的能力发生变化时可能先要求复审**。
- **★替换的停顿语义**：替换已启用插件前，Gateway 校验元数据与配置、**暂停新调用**、给在飞工作**最多 60 秒**且旧代仍活跃；超时就**失败一次并恢复调用**（服务与通道不拆）；否则才停服务、排空、完成关闭与释放，再注册替换。**其他插件实例保持活跃**；发布前失败可自动用捕获的旧代码+旧配置回滚（**只恢复运行时，不改外部改过的配置文件**）。
- **★提升层**：工作流（安装/重载/回滚口径）／可复用 Skill（插件生命周期核对表）。触发词：cold inventory、install saved runtime failed、reload not reinstall、does not rebuild compiled code、60 seconds drain

## r1272C-3 · 契约变更用“生成客户端”做破坏性门禁；退役要一次做完，例外进带理由的豁免清单（来源：GitHub `CopilotKit/OpenBot`·`README.md`，SHA `74f08c649b4b2023f010d906c2b8d910c7310316`，2026-12-12 r1272C 实拉；逐串命中 `CI fails a pull request whose spec breaks an existing client` / `The web app's client is generated from the spec` / `The earlier /api/... addresses are retired, except those that stay outside it for a named reason` / `which api/client-boundary.allow.ts lists in STAYS`；全库 `breaks an existing client` 0、`生成客户端` 1）
- **★契约变更的验收不是“spec 合法”，是“现有客户端还能生成、还能跑”**：`CI fails a pull request whose spec breaks an existing client`——客户端由 spec 生成，所以破坏性由生成结果直接暴露。→ 判据：**把“下游能不能活”变成 CI 的一步**，而不是发版后靠用户报错；只校验 schema 语法查不出“字段改名/必填化”这类真破坏。
- **★退役一次做完，别留“暂留”**：`The earlier /api/... addresses are retired, except those that stay outside it for a named reason`。→ 判据：**“暂时保留”没有到期日就会变成永久双轨**；要么删，要么进清单并写理由。
- **★例外必须有清单与理由，且清单本身可审**：`api/client-boundary.allow.ts` 的 `STAYS` 收 sign-in、runtime、machine callbacks、webhooks、health checks。→ 判据：**服务间回调/webhook/健康检查留在外面是设计，不是漏网**；审查迁移完成度时，去清单里查“为什么它还在”，查不到就是漏。
- **与既有条分工**：`wb-release-maintain` 已有 r441B 批量退役三闸（PRUNE_CAP / 解析失败停删 / 期望集+豁免清单）、r1264C-2 干跑证据迁移；本条管**契约破坏性门禁与 API 边界豁免**，重叠约 35%，独有增量 >55%。
- **提升层**：工作流（契约变更门禁）／可复用 Skill（豁免清单三字段：路径、理由、责任人）。
- **触发词**：breaks an existing client、spec→client、retired addresses、STAYS、豁免清单、双轨、迁移验收。

## r1286A-2 · 提交前闸门靠「技能名」挂载，不是靠提醒自己：verify/simplify 三条件缺一即静默失效（来源：Claude Code《Extend Claude with skills》`https://code.claude.com/docs/en/skills.md` 111,582 字符，2026-12-13 r1286A 实拉；逐串命中 `commit instructions tell Claude to run it right before each commit, except for changes to docs or tests` / `Bundled skills, plugin skills, and skills from your claude.ai account don't count` / `disable-model-invocation: true` / `Turning it off removes this instruction together with the rest of the built-in commit and PR instructions`；全库 `includeGitInstructions` 在发布侧 0 命中）
- **★约定名即钩子**：会话启动时若存在名为 **`verify` 或 `simplify`** 的技能，内置 commit 指令会要求**每次提交前先跑它**，**docs/tests 改动除外**（需 v2.1.286+）。→ 判据：**"每次提交前自检"这类纪律要落到约定名上**，别写成提示词里的一句叮嘱。
- **★三个条件同时成立才生效**：① **位置**——来自 enterprise / personal / project 三处，或同名的 `.claude/commands/` 文件；**bundled 技能、plugin 技能、claude.ai 同步来的都不算**；② **可被模型调用**——设了 `disable-model-invocation: true` 就收不到这条指令；③ **git 指令未关**——关掉 `includeGitInstructions` 会连同内置 commit/PR 指令一起消失。→ 判据：**闸门不响先查这三条**，而不是怀疑模型不听话。
- **★改名等于悄悄关闸**：闸门挂在名字上，所以把 `verify` 改成 `verify-app` 后整条纪律静默消失，没有任何报错。→ 判据：**把约定名写进守卫清单**（新建/重命名技能时比对），并在 CI 里检查"这个名字还在不在"。
- **★豁免面要显式**：只豁免 docs 与 tests；其它改动一律先跑。→ 判据：**豁免清单越短越可信**，想放宽就把它写进技能正文的边界段，而不是关掉闸门。
- **与既有条分工**：`r1284A-2` 管"改动验收三项同报"（测什么）、`r1283A-2` 管"验用户装上的包"（验哪份）、本条管**闸门怎么被强制触发**（谁保证每次提交都跑），重叠约 20%，独有增量 >75%。→ **提升层**：工作流（提交前验收的必然触发）／可复用 Skill（命名闸门 + 三条件体检）。触发词：verify before commit、simplify、disable-model-invocation、includeGitInstructions、bundled 不算、rename 静默失效、docs/tests 豁免。

## r1286C-2 · 插件出包的四步只保证「三处一致」，元数据必须是常规 UTF-8 文件，坏 id 连目录都不建（来源：OpenClaw《Author plugins》`docs.openclaw.ai/cli/plugins/authoring` 242,829 字符，2026-12-13 r1286C 实拉；逐串命中 `plugins validate checks that the generated manifest, package metadata, and current entry export still agree` / `Authoring metadata must be regular files containing valid UTF-8 JSON` / `Symlinks to regular files are supported; pipes and other special files are rejected before reading` / `An invalid ID leaves the target directory untouched` / `without importing plugin code or reading operator configuration` / `Findings do not block installs`；全库 `regular files containing valid UTF-8 JSON` 0）
- **★`validate` 的保证范围写死在三处一致**：生成后的 **manifest、package 元数据、当前入口导出**三者相互一致才算过；`lint` 另外**不导入插件代码、不读运维配置**，所以它给的是"静态兼容性警告"。→ 判据：**别把 validate 当"能跑"证明**，它只证明"声明与导出没打架"。
- **★`build` 才是把源码与元数据对齐的那一步**：它导入构建后的入口、读静态工具元数据、写 `openclaw.plugin.json`，并保持 `package.json` 的 `openclaw.extensions` 一致；脚手架写 TypeScript 源，但**元数据来自构建产物 `./dist/index.js`**。→ 判据：**改了源没重 build，元数据就旧**；CI 里 build 必须在 validate 之前。
- **★元数据只接受常规 UTF-8 JSON 文件**：`Authoring metadata must be regular files containing valid UTF-8 JSON`；**指向常规文件的软链可以**，管道与其它特殊文件**在读之前就拒**。→ 判据：**用 FIFO/设备文件塞配置会被当成恶意输入**，这条也解释了为什么"能读"不等于"该读"。
- **★坏输入连目录都不碰**：`plugins init/build/validate` 各自报具体输入错误（输出目录已存在、入口缺失、包元数据畸形），**都在写文件之前 exit 1**；非法 feature 插件 id（须小写字母开头、只含小写字母/数字/连字符）**目标目录保持原样**。→ 判据：**失败要在副作用之前**，先校验 id 与目录再动手。
- **★lint 的发现不阻断安装**：`Findings do not block installs`——静态兼容性警告与"能不能装"是两回事。→ 判据：**把 lint 结果写进发布说明**，让别人自己决定，而不是拿它当安装闸。
- **与 `r1283A-2`（验用户装上的包）、`r1284A-2`（三项同报）分工**：那两条管"验收哪份、报哪三项"；本条管**出包流水线里每一步各自保证什么、坏输入怎么被挡住**，重叠约 20%，独有增量 >75%。→ **提升层**：工作流（build→validate→lint→pack 的顺序与保证边界）/ 工具（元数据文件类型与 id 规则）/ 可复用 Skill（出包检查单）。触发词：plugins validate、three places agree、openclaw.plugin.json、openclaw.extensions、regular UTF-8 JSON、pipes rejected、invalid ID untouched、lint does not block。

## r1287B-1 · 发布是「先挂起后放行」：过不了检查就不进任何可见面，版本号与分类靠注册表裁决（来源：ClawHub《Publishing》`docs.openclaw.ai/clawhub/publishing` 303,770 字符，2026-12-13 r1287B 实拉；逐串命中 `stores the release as pending and runs automated security checks on that exact artifact` / `A pending release stays out of search, install, and download surfaces until the security checks pass` / `Publishing skips unchanged content` / `at most 3 categories and at most 5 topics` / `matched exactly, so Development is rejected` / `--dry-run does not check slugs`；全库 `stays out of search` 0）
- **★发布先落 pending，检查没过就「不存在」**：校验 token 对 owner 的发布权 → 校验 metadata/name/version/files/source → 存为 pending → **对"这一份确切的产物"跑自动安全检查**；`A pending release stays out of search, install, and download surfaces until the security checks pass`，恶意内容/反复失败/超时一律不发布。→ 判据：**可见性是发布闸的一部分**，不是发布后再下架。
- **★内容没变就不发新版本**：`Publishing skips unchanged content`；新技能从 `1.0.0` 起，其后每次改动**自动出下一个 patch 版**，只有需要显式版本时才 `--version`。→ 判据：**版本号交给注册表按内容算**，手写版本容易造出"内容相同、号不同"的假更新。
- **★分类是受控词表，主题才自由**：分类最多 **3 个**且必须是官方 slug **精确匹配**（`Development` 会被拒），主题最多 **5 个**、自由填但展示时归一化（`Git Worktree` → `#git-worktree`）；`other` 与具体分类同传时被丢弃。→ 判据：**分类影响能不能被检索到，主题只影响筛选标签**，先保证分类合法。
- **★`--dry-run` 不校验 slug**：它只演练流程，slug 合法性要等真正 publish 时由注册表判。→ 判据：**本地预检不等于通过注册表**，slug 要用官方清单自查一遍。
- **与 `r1286C-2`（出包三处一致）、`r1283A-2`（包验收）分工**：那两条管**产物内部一致性与验收项**；本条管**发布服务端的挂起/放行、版本推进与目录元数据规则**，重叠约 25%，独有增量 >70%。→ **提升层**：工作流（校验→pending→检查→放行）/ 工具（分类/主题限额）/ 可复用 Skill（发布前自查：owner 权限、slug、限额、dry-run 局限）。触发词：pending release、security checks pass、skips unchanged、1.0.0 patch、3 categories、5 topics、slug exact、dry-run no slug check。

## r1416A-1 · 发布绑三段身份：候选／资格／准入分开，有发布权不等于能补测
- **★** C（候选）／Q（资格证据）／P（准入发布）三者分离，`expected_sha` 不匹配在派发子任务**之前**就失败；P 只有授权与验证权，不能替代测试。
- **★** SHA 只有两种语义：产品验证＝Code SHA、仅改发布日志＝Release SHA，不存在"第三种身份"。
- **判据**：要发的 SHA、证据的 SHA、谁有权发，三者必须同一提交，否则停。**提升层**：工作流／可复用 Skill。

## r1439A-4 · 归档≠能力保留：端点通过≠谱系连续，必须逐次交接门禁（来源：arXiv 2612.29296《Executable contracts and version selection govern capability retention in artificial intelligence agents》(TENET/OmniForge)，2026-12-17 提交，1,753 个冻结程序 / 1,358,528 次重放，2026-12-19 r1439A 实拉；与 r1222B-1「双向版本门」分工：那条管"新库不被旧版本打开"，本条管"跨代际每一次交接都不掉能力"；逐串判重 `交接门禁` 0 · `谱系连续` 0 · `端点通过` 0）
- **★两个端点都过，中间全断**：只按目录清单筛，1,824 个目标里跨五代全程不中断的只剩 **1 个**——尽管有 **246 个**在首尾两端都能通过。
- **★改按"每次交接"判连续性**：逐次交接门禁把 3,770 个端点可过任务的中途掉线数从 **419 压到 7**。
- **★计算身份与资格授权分开**：程序内容哈希与"它被谁认证过"用两套正交哈希，换版本不会顺手继承旧资格；部署按"再次验证过的组合"选择，并保留回滚门。
- **判据**：技能/程序升级只测"改前改后都能跑"是端点验收；要保留能力，得把谱系上每个相邻版本对都跑一遍，并记录丢在哪一次交接。**提升层**：工作流（代际验收）/ 工具（交接回归集）。触发词：谱系连续、逐次交接门禁、端点通过不等于连续、资格与内容分离。

## r1441C-3 · 可靠性来自"更少的表面 + 更硬的约束"：能力清单要标已实现/计划中/未建，变更按不可逆×恢复成本×依赖排序（来源：arXiv 2612.24511《Less Is More: Modern General Agent Paradigm》，2026-12-17 提交，3,242 commits / 386 PR / ≈174k 行 Python 运行时的全历史复盘（2026-10-15→12-15），2026-12-19 r1441C 实拉；逐串判重 `not-built` 2 处为旧文泛指，非同轴）
- **★最小 agent ＝ 一个循环 + 工具调用**，其余能力按"必须在首个真实用户之前到位 vs 可延后"分层，并给每个延后标注代价。
- **★排序公式**：**不可逆性 × 恢复成本 × 依赖度**——越不可逆、恢复越贵、被别的东西依赖的，越先做；反之延后甚至删掉。
- **★两打缺陷归纳成十二条不变量**（症状/修法/可迁移的预防机制），比逐条修 bug 更能防复发。
- **★对外能力清单必须三分**：已实现 / 计划中 / 未建；不许把"计划中"说成"有"。
- **判据**：写发布说明或交接文档时，能力表按三分标；排期时每项先标不可逆与恢复成本。**提升层**：工作流（排序与交付口径）／可复用 Skill（能力分区模板）。

## r1579A-1 · 恢复/回滚时“库+它的诊断日志”必须成对搬，顺序固定为 停服务→快照→导出新诊断→恢复旧备份（全文见 `references/knowledge-base.md` §r1579A-1，本行仅留路由）
- 要点（来源：docs.openclaw.ai `releases/2026.12.18`，46,131 词，2026-12-24 r1579A 一手实拉；逐串命中 `keep the database and its matching private log directory together` / `export newer diagnostics and restore your pre-upgrade backup to a fresh location` / `A crash can lose recent diagnostics even after a turn finishes` / `Keep a pre-upgrade backup because older versions cannot read these logs`）：诊断日志拆成独立文件后，"库"不再是一个文件而是一个**集合**（库 + 匹配的私有日志目录）。判据——**① 成对搬**：只搬库，恢复后当轮诊断读不到；只搬日志，日志会挂到别的库上；**② 顺序固定**：停服务 → 取当前快照 → 导出更新的诊断 → 把升级前备份恢复到**新位置**，顺序反了就是拿新日志配旧库；**③ 日志不是事后可补的**——崩溃会丢最近诊断，即使那一轮已经跑完，所以升级前必须先留备份；**④ 老版本读不了新格式日志**，回滚前先把新诊断导出留存。反例：升级后把 state 目录整体覆盖回去，库回来了、日志与新库对不上。**提升层：工作流（备份/回滚配对与顺序）／工具（诊断目录定位）**。触发词：成对备份、库与日志、回滚顺序、升级前备份、诊断丢失。

## r1579C-5 · 代码降级不会回退 `doctor --fix` 改过的配置：版本与配置要分别回滚（全文见 `references/knowledge-base.md` §r1579C-5，本行仅留路由）
- 要点（来源：docs.openclaw.ai `releases/2026.12.9`，12,255 词，2026-12-24 r1579C 一手实拉；逐串命中 `configuration changes are not reversed automatically by a code downgrade`）：--fix 类工具会**就地改配置、迁移数据**；把代码降级后，配置仍是新格式，二者不配套就会出“程序在跑、行为不对”。判据——**① 回滚清单分三层**：代码 / 数据 / 配置，各有版本与回滚步骤；**② 回滚前先导出配置 diff**，否则无法分辨哪些字段是 --fix 改的；**③ “程序起来了但行为不对”先查配置版本**，不要继续降级；**④ 升级前留一份配置快照**，与数据快照同批。反例：降级后旧版读到新配置字段，静默用默认值覆盖用户设置。**提升层：工作流（回滚分层）／工具（配置快照）**。触发词：doctor --fix、配置不回退、三层回滚、配置快照。

## r1585C-5 · 发布目标不得被工作区可写配置重定向：目标地址属于发布方，不属于仓库（来源：docs.openclaw.ai/releases/2026.12.19.md（130,102 B / 12,087 词，2026-12-24 r1585C 实拉），Security and Privacy 段；逐串命中 `Blocks workspace Git settings that could redirect Gateway publishing to a different GitHub destination` / `Publishing now requires HTTPS`；全文见 references/knowledge-base.md §r1585C-5，本行仅留路由）
- **r1588C-2** 升级前的兼容性检查分两档：已知读不了你的库就拦，兼容性未知就要求先备份（来源：openclaw releases 2026.12.20 §Updates and Maintenance；逐串命中 `Blocks an extended-stable update if the selected version is known to be unable to read your database. / If an older package lacks update support and its compatibility is unknown, OpenClaw recommends a backup in`）→ 全文见 references/knowledge-base.md §r1588C-2；本行仅留路由。
- **r1590C-5** 发布推送屏蔽仓库本地 push.* 配置，不因此拒发 PR；报错不泄露值（来源：openclaw releases 2026.12.8 §Plugins and Integrations；逐串命中 `Fixes `github_publish` refusing to open pull requests from checkouts with ordinary repository-local `push.*` settings (such as `push.default=simple` in linked worktrees), suppresses local push options and signing during publication pushes, and names any remaining unsupported Git transport keys without exposing their values.`）→ 全文见 `references/knowledge-base.md` §r1590C-5；本行仅留路由。
- **r1591A-2** 重装/切换分支别重置本地分支：用远端提交的 detached checkout，本地分支与未推提交保持原样（来源：openclaw releases 2026.12.8 §Updates and Maintenance；逐串命中 `Fixes Bash Git reinstalls targeting a named non-main branch resetting the local branch and discarding references to unpushed commits before dependency installation. Reinstalls now use a detached checkout of the fetched remote commit so your local branch and unpushed commits stay intact.`）→ 全文见 `references/knowledge-base.md` §r1591A-2；本行仅留路由。
- **r1591B-1** 指定 tag 的更新只装该 tag 的已发布版本：dev 通道的 Git 检出不能装成 main 最新提交（来源：openclaw releases 2026.12.11 §Updates and Maintenance；逐串命中 `Fixes `openclaw update --tag` installing the latest `main` commit instead of the requested published release on dev-channel Git checkouts.`）→ 全文见 `references/knowledge-base.md` §r1591B-1；本行仅留路由。
- **r1591B-6** 更新脚本的硬限额要按真实仓库体量留余量（git 历史列表 16 MiB→256 MiB），且修了更新器也修不到已装好的旧更新器（来源：openclaw releases 2026.12.11 §Updates and Maintenance；逐串命中 `Fixes `scripts/update-gateway.sh` failing on source checkouts when the Git history list exceeds 16 MiB, up to a new limit of 256 MiB. This change does not repair an already installed older updater.`）→ 全文见 `references/knowledge-base.md` §r1591B-6；本行仅留路由。
- **r1592C-6** 更新器报「已是最新」不等于装好了：恢复后的插件缺依赖时，可同版本重装修复，不连累健康插件（来源：openclaw releases 2026.12.12 §Plugins and Integrations（PR #215669）；逐串命中 `reporting a restored npm plugin as up to date when required dependencies are missing / reinstall the same version to repair the plugin without reinstalling healthy plugins`）→ 全文见 `references/knowledge-base.md` §r1592C-6；本行仅留路由。
- **r1599A-3** 安装失败回滚只还原自己改的入口，用户编辑过或无关命令一律不碰（来源：openclaw releases 2026.12.12 §Installation and Onboarding（PR #214793）；逐串命中 `If installation fails, the installer restores the previous launcher.` / `It leaves edited or unrelated commands untouched.`）→ 全文见 `references/knowledge-base.md` §r1599A-3；本行仅留路由。
- **r1600B-6** 知识库迁移先双轨并行：旧库原样保留继续答题，新库重建后分块全变要重测，所有消费者切完才删旧库（来源：Dify docs 2026-12-25 r1600-B 实拉 https://docs.dify.ai/en/cloud/use-dify/knowledge-base/upgrade-from-classic.md；逐串命中 `leaves the classic one as it is` / `Sections, summaries, and chunks are built fresh and won't match the classic ones` / `Delete the classic knowledge base only when no app uses it anymore`）→ 全文见 `references/knowledge-base.md` §r1600B-6；本行仅留路由。
- **r1601A-5** 只有已发布触发器才出现在 Trigger 卡；暂停开关关掉即忽略事件（来源：Dify docs 2026-12-25 r1601-A 实拉 https://docs.dify.ai/en/cloud/use-dify/nodes/trigger/overview.md；逐串命中 `Only published triggers appear on the` / `While a trigger is off, its events are ignored`）→ 全文见 `references/knowledge-base.md` §r1601A-5；本行仅留路由。
- **r1601B-2** Web App 两档生效：设置点 Publish 才上线，停用功能立即从线上移除且嵌入页同变（来源：Dify docs 2026-12-25 r1601-B 实拉 https://docs.dify.ai/en/cloud/use-dify/publish/webapp/web-app-settings.md；逐串命中 `changes flow immediately to the live web application` / `Disabling features in your app configuration immediately removes them from the published web app` / `Changes to settings automatically update embedded versions too`）→ 全文见 `references/knowledge-base.md` §r1601B-2；本行仅留路由。

- **r1603B-5** Dify 模板上架 Marketplace：Studio 自动上传会剥离 Secret 环境变量、Creator Center 手工导出须关 `Export secret values`；`.ifpkg` ≤10MB（删未用节点/缩短提示词代码/删 Agent 冗余 skills/files）；Pending 可撤回 Draft；改应用内容要新交一个模板（旧的手动下架），只改文案则下架 Delisted→编辑→重审（来源：Dify docs 2026-12-25 r1603-B 实拉 https://docs.dify.ai/en/cloud/use-dify/publish/publish-to-marketplace.md 7,568B `ec0f5fc49371`；逐串命中 `without any Secret-type environment variable values` / `up to 10 MB` / `Pending` / `Draft` / `Delisted`）→ 全文见 `references/knowledge-base.md` §r1603B-5；本行仅留路由。
- **r1603B-6** Dify 集成的安装来源与权限：Marketplace 安装被别的环境劫持时清 `Install Preference` 保存的 URL；GitHub/本地 `.difypkg` 仅 Professional/Team；安装/升级/调试/移除权限分离且只有 owner/admin 可移除；自动更新按类别设 off / patch only / latest（来源：Dify docs 2026-12-25 r1603-B 实拉 https://docs.dify.ai/en/cloud/use-dify/workspace/plugins.md 4,991B `62e8fe624793`；逐串命中 `Install Preference` / `Professional and Team` / `Who can debug?` / `patch versions only`）→ 全文见 `references/knowledge-base.md` §r1603B-6；本行仅留路由。
- **r1605B-3** Dify Publish 用当前配置整包替换 live app（用户下一次交互即见）；Web App / API / website embeds / MCP Server 共用同一份 app 配置；非 Enterprise 无 staging/production，只有 Dify Enterprise 可跑独立环境；发布前备好描述/图标/访问控制/限流（来源：Dify docs 2026-12-25 r1605-B 实拉 https://docs.dify.ai/en/cloud/use-dify/publish/README.md 4,744B `36de3704ef60`；逐串命中 `Publishing replaces your live app with the current configuration` / `All publishing methods use the same app configuration` / `run an app in separate environments` / `Website embeds`）→ 全文见 `references/knowledge-base.md` §r1605B-3；本行仅留路由。
- **r1611B-2** 大版本配置迁移四步门：冻结备份→离线 validate（不抓取/不调模型/不发消息）→关投递预演一次→再恢复投递，回滚须版本与配置成对（来源：Thysrael/Horizon docs/upgrading.md 4,857 B，2026-12-25 r1611-B 经 GitHub MCP 实拉；逐串命中 `does not fetch articles, call an AI model or send messages` / `with email, webhook and WeChat disabled` / `Do not use the 2.0 config with pre-profile code`）→ 全文见 references/knowledge-base.md §r1611B-2；本行仅留路由。

## r1618C-2 · 加列迁移要三段发布：schema-only→全 reader 兼容→才开写；一旦有锚定行，回滚地板是 reader 版本，不能退回旧 reader（来源：omnigent-ai/omnigent `docs/comment-anchor-migration.md` SHA `9ab77369b85a7e0a079fbe7cc1d9251b6d85af59`，2026-12-26 r1618-C 经 GitHub MCP 实拉；逐串命中 `anchor_metadata` / `CompressedText` / `f9b3e6c2a401` 全库 0）
- **★发布顺序**：① schema-only 加可空列（`comments.anchor_metadata`，1,024 stored bytes 上限仅应用层 `CompressedText` 校验、无 DB CHECK；旧行 NULL、无 backfill/index/consumer）并跑迁移到指定 revision；② 把 reader-compatibility 发到所有 server/runner：映射该列、legacy Files 列表排除锚定行、legacy send 在改状态前拒绝锚定写，但不宣告能力；③ 才发布可写 feature 并对外宣告。第 3 步前绝不写 PR 行，因为旧 reader 会把锚定行当成 offset-zero Files comment。
- **★回滚与验证**：有锚定行后 feature 只能回滚到 reader-compatibility 版本（保留列与 anchors）；schema-only reader 会暴露错位评论。未写锚定行前 reader 可退 schema-only；早于 schema 的二进制重启可能拒绝 migration revision，不能当回滚目标。downgrade 删列删 anchors，只作开发恢复不作生产回滚；新 Cockroach 从 table metadata bootstrap，漏列会静默建不完整 schema。测试要含旧 writer 兼容、fresh DB、1,024 边界与 downgrade 保 body。提升层：工具（迁移发布序）／工作流（回滚地板）／可复用 Skill（加列检查单）。触发词：schema-only、reader-compatibility、rollback floor、nullable column、anchor_metadata、1,024 stored bytes、fresh Cockroach bootstrap。全文见 `references/knowledge-base.md` §r1618C-2。
