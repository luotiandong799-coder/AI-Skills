---
name: wb-release-maintain
description: 梳理代码 diff 提炼用户可读的 Changelog/Release Notes，并评估依赖升级的破坏面与遗漏变更。适用：写更新说明、发版清单、依赖升级风险评估。不适用：日常 git 提交流程或本地 .git 损坏恢复（转 git-repo-recovery）。
version: 1.225.7
agent_created: true
sources:
- Claude Code 自动化 Skill 清单（Changelog Miner + Release Notes + Dependency Guard，用户提供文章 2026-09-17）
module: EI
modules: EI
---
# wb-release-maintain（发布维护：改动要讲人话，升级要先看破坏面）
## 核心原则
**发布说明写给用户看，不是写给代码看**。从 diff 里提炼的是"用户感知到的变化"，不是文件列表；**升级依赖前先算破坏面**，不拍脑袋升级。
## 一、Release Notes：从 diff 提炼用户可读的更新说明
1. **取改动范围**：git log 最近一段（如 `git log --oneline -20`）或指定版本区间，列出提交清单。
2. **按提交逐个提炼**：每个提交问三个问题——
   - 用户会感知到什么？（新功能/修复/性能/行为变化）
   - 有没有破坏性变更？（接口/格式/默认值/删除项）
   - 一句话怎么说人话？
3. **分类整理**：新功能 / 修复 / 改进 / 破坏性变更（放最前标注⚠️）/ 其他。
4. **写人话**：不用代码术语堆砌，每条以"现在可以…/修复了…/提升了…"开头；破坏性变更必须写清"升级前要改什么"。
## 二、Changelog Miner：找关键改动，补遗漏风险
1. **diff 里找高信号区域**：新增/删除函数签名、配置项、环境变量、依赖版本、数据格式、对外接口——这些最容易产生遗漏风险。
2. **对照 changelog 找缺口**：已有 changelog 时，逐条核对提交是否都覆盖；缺失的提交按影响判断补不补。
3. **标注风险级**：
   - 🔴 破坏性/涉及对外契约（接口、格式、权限、依赖大版本）
   - 🟡 行为变化（默认值、边界、报错方式）
   - 🟢 无感改动（重构、注释、内部实现）
4. **重点查"悄悄改掉的东西"**：删除的配置、废弃的选项、改名的字段——diff 里不明显但用户会踩。
## 三、Dependency Guard：升级依赖前先看破坏面
升级依赖前按序检查，**先看后升，破坏面不清晰就不升**：
1. **查升级跨度**：当前版本 → 目标版本跨了几个大版本？大版本升级（major）默认破坏性变更，先读升级指南/迁移文档。
2. **查依赖树**：目标包的依赖是否变了（新增传递依赖、Python 版本要求、Node 版本要求、系统库）——`pip show` / `npm view` / `gh api` 或包管理器依赖树命令。
3. **查破坏性变更清单**：目标包 release notes / migration guide 里列出的 breaking changes，逐条对照本项目用没用受影响 API。
4. **查使用面**：仓库里哪些文件 import/require 了这个包（grep 包名），每个使用点核对是否受影响。
5. **判定**：
   - 破坏面小（无受影响 API）→ 可升
   - 破坏面中（少数使用点受影响）→ 升 + 逐个修 + 回归测试
   - 破坏面大或迁移文档缺失 → **不升**，记原因，等补丁版或迁移就绪
6. **升级后必回归**：跑测试/构建/关键路径，验证"升级本身没引入问题"——参考 wb-debug-loop 的修复验证纪律。
## 四、发布态语义：草稿/发布不可变快照与提升安全
（来源：Activepieces `flows/versioning.md` + `about/changelog.md`，2026-09-30 实拉）
1. **发布态=不可变只读快照，草稿=可变工作副本**：已发布版本一经发布即锁定、不可改；任何修改都先生成新的草稿（从已发布版复制），已发布版不被触碰。线上跑的永远是「某个已发布快照」，编辑中的永远是「草稿」——两者解耦，编辑永不污染线上。
2. **回滚=重发旧快照，不是「删掉新版」**：要回到旧行为，把某一历史已发布版重新发布为新发布态即可；旧版本始终保留、可随时重发，回滚因此是无损、可逆的一等公民操作，不依赖「撤销提交」或「删除最新版」。
3. **提升（发布）自动扇出到下游**：被引用的构件（如 agent）发布后，所有已引用它的下游（flow）在下次运行即生效，无需各下游手动重发——提升是「推广播」，不是「等各消费者手动拉」。
4. **停用/删除必须挡在用或显式声明受影响面**：仍在被已发布流程引用的构件不可直接删除/移动（删除前须先暴露其波及的下游清单）；「删除」操作要诚实列出后果，而不是静默留孤儿。
## 判定纪律
- **用户可读 ≠ 代码术语**：写不出人话的条目要么没提炼到位，要么这条对用户无感（删掉）。
- **破坏性变更永远放最前并加 ⚠️**：用户最怕升级后悄悄坏掉。
- **依赖升级是待验证假设**：升级完成 ≠ 升级成功，必须回归测试通过才算。
- **不越权**：本技能负责"提炼/评估/建议"，实际升级动作与改动以用户指令为准。
## r1199B-1 · 平台导出是“已部署版本的结构存档”，不是可运行迁移：草稿、凭据、数据、私有组件代码都不在包里（来源：Pipedream 官方 `docs/workflows/export-workflows.md` 6,640B，2026-12-09 r1199B 本轮实拉；逐串命中 `Each workflow file contains the latest deployed version` / `skipped_never_deployed` / `The export describes the structure and configuration of your workflows. It does not contain their data or credentials` / `Credentials and OAuth tokens are never exported` / `The authProvisionId identifies the account only inside your Pipedream workspace` / `Code for private multi-file components` / `The export includes the component key, but not its code`）
- **★导出钉的是“最新已部署版本”，不是当前草稿**：草稿改了但没部署，包里没有；从未部署过的工作流状态是 `skipped_never_deployed`。判据：**导出前先确认“要保的是线上行为还是编辑中改动”**——要保草稿就先发布，否则导出的和你屏幕上看到的不是同一份。
- **★“结构完整”不等于“能跑起来”，缺的是四类运行前提**：凭据/连接账号（只留 `authProvisionId`，且该 ID 只在原 workspace 有效）、环境变量、事件历史/数据存储/File Store 文件、私有 multi-file component 的源码都不导出。判据：**迁移验收按“结构 + 凭据 + 数据 + 私有代码”四栏逐项打勾**，缺一栏就只是重建参考，不是可运行迁移。
- **★导出物要能指导重建，所以保留 prop 名而抹掉值**：凭据类值被写成 `<redacted>`，但 prop 名保留，`warnings` 会逐步列出“哪个 step 的哪个 prop 要重录/重连”。判据：**脱敏不能把“需要什么”也抹掉**——保留键名与警告，才能在新平台按图索骥。
- **提升层**：工作流（迁移前的四栏清单）/ 工具（导出物作为重建参考）。
## r1199B-2 · 导出清单必须“全量入账 + 三态 + 告警”：manifest 列出所有工作流，包括没导出的（来源：同上 Pipedream 官方页同轮实拉；逐串命中 `manifest.json` `lists every workflow in the project, including workflows that were not exported` / `so nothing is left out without a record` / `exported` / `skipped_never_deployed` / `skipped_export_limit` / `schema` `project-export/2026.01` / `workflow_schema` `workflow.json/2026.01` / `project_hashid` / `exported_at` / `truncated` / `truncated_reason` / `warnings`）
- **★清单要“全量入账”，不是“只记成功项”**：`manifest.json` 列出项目里每一个工作流，没导出的也留一条记录与原因。判据：**没有记录的缺失等于静默丢失**——只列成功项，用户无法知道原本有几个、少了谁。
- **★状态只设三态，每态对应一个可执行下一步**：`exported`（在包内，路径可查）、`skipped_never_deployed`（从未部署，没有可导内容）、`skipped_export_limit`（撞限额，需拆项目重导）。判据：**状态不是装饰，是路由**——看到 `skipped_*` 必须能直接回答“补部署还是拆项目”，否则状态没意义。
- **★清单自身要可审计**：`schema` 与 `workflow_schema` 钉两代契约、`project_hashid` 钉项目、`exported_at` 钉时点、`truncated`/`truncated_reason` 钉是否被截、`warnings` 逐步列出需重录项。判据：**没有时点与 schema 的清单无法判断“这是哪一版、全不全”**；这四项是迁移证据的最小集。
- **提升层**：工具（manifest 契约）/ 工作流（导出后按状态补课）。
## r1199B-3 · 导出有硬配额与单飞约束：500 个工作流或 256 MB 先到先截，一次一个项目、一个项目一份包，重导必须先删旧包（来源：同上 Pipedream 官方页同轮实拉；逐串命中 `One export includes a maximum of 500 workflows or 256 MB of workflow content, whichever comes first` / `truncated` is `true` / `skipped_export_limit` / `move some workflows to a different project and export each project` / `Export runs one project at a time` / `Each project can have one export at a time` / `delete the existing project_export-<project_id>.zip file from the File Store` / `Export writes the archive to the project's File Store, so your plan must include File Stores`）
- **★配额是“双阈值、先到先截”，不是只算条数**：上限 500 个工作流或 256 MB 内容，任一先到就停；超出部分标 `skipped_export_limit`，`truncated=true`。判据：**只按条数估会在大工作流上翻车**——迁移前先算两个维度，超了就把工作流拆到多个项目分别导。
- **★导出是项目级单飞**：一次只导一个项目；同一个项目同时只能有一份导出，要重导必须先删掉 File Store 里的旧 `project_export-<project_id>.zip`。判据：**“再点一次”不会覆盖，而是被旧包挡住**——操作顺序固定为删旧包 → 重导 → 校验新包。
- **★导出落地依赖 File Store，迁移计划必须把它算进去**：归档写到项目 File Store，所以套餐必须包含 File Stores；不含则导不出来。判据：**迁移前置不只查权限，还要查存储能力**——否则到最后一步才发现没有落盘位置。
- **提升层**：工作流（迁移配额与重导顺序）/ 工具（File Store 依赖前置）。
## r1200B-1 · 冷启动预热只省"导入与建图"，不省单次运行（全文已下沉 KB，见 `references/knowledge-base.md` 同名小节）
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
## r1217C-1 · （全文已下沉 references/knowledge-base.md 同名小节，2026-12-21 r1502C 正文预算下沉）
## r1218A-3 · 计划内重写按终态收敛：过渡期可断，但断点必须声明、可逆、完成时全量验证（来源：GitHub `backnotprop/pstack`·`skills/principle-outcome-oriented-execution/SKILL.md`（SHA `c49be0bc74783f0dee013101365ae09b2abb48a2`），2026-12-10 r1218A 本轮实拉；逐串命中 `Optimize for the intended, verifiable end state rather than preserving smooth intermediate states` / `Keeping every intermediate step fully stable often creates temporary compatibility code that becomes long-lived debt` / `Prioritize end-state integrity over transitional stability` / `Intermediate breakage is acceptable when it is planned, scoped, and reversible` / `Use this for planned rewrites and migrations with explicit phase boundaries` / `Declare where temporary breakage is acceptable` / `Keep high-signal checks for actively touched areas while migrating` / `Require full static and runtime verification at plan completion`）
- **★优化目标写成"可验证的终态"，不是"每一步都平滑"**：为了让每个中间步骤都保持完全可用，常会造出一批临时兼容代码；迁移结束后它们变成长期债。→ 判据：**过渡代码必须有删除日期与删除条件**，否则它不是过渡，是新架构的一部分。
- **★允许中间断，但断点必须同时满足三点：计划内、范围受限、可逆**：没有回退路径的"先断再说"不是本原则，是事故。→ 判据：**断之前先写清"断哪一块、影响谁、怎么退回去"**；三项缺一就改用 expand-contract / Strangler 的并存式迁移。
- **★迁移中只保留"正在改的区域"的高信号检查，完成时再上全量静态 + 运行时验证**：中途追求全绿会迫使你维护大量临时兼容代码；完全不检查又会把错误带进终态。→ 判据：**检查强度随阶段变化**——迁移中盯 touched area 的核心路径，收口时静态检查与真实运行全量跑一遍，不能拿"中途一直绿"代替终态验证。
- **★这条只适用于有计划阶段边界的重写/迁移**：真实用户在线、无回退位、或外部契约必须连续的场景，不能拿"终态优先"当借口跳步。→ 判据：**先确认有没有"计划阶段边界"与"回退位"**；没有就老老实实并存迁移。
- **与既有条目的分工**：r1215C-1/3 管平台迁移的资产表、双跑、切流与画布外依赖；expand-contract 管数据库扩缩；本条管**计划内代码重写的终态优先、过渡债清除、断点三条件与阶段化验证**，重叠约 30%，独有增量 >70%。
- **提升层**：工作流（重写阶段门与回退位）/ 可复用 Skill（终态收敛检查单）。触发词：outcome-oriented execution、end-state integrity、transitional stability、intermediate breakage、planned rewrite、explicit phase boundaries、temporary compatibility code、long-lived debt、full static and runtime verification、reversibility。
仓库发布与依赖维护（合并 Claude Code 自动化 Skill 的 Changelog Miner、Release Notes、Dependency Guard 三个能力：从代码改动找关键变更补遗漏、从 diff 提炼用户可读的更新说明、升级依赖前先看破坏面）。当需要为仓库写更新说明/发布说明、梳理一段改动里哪些是关键变更哪些有遗漏风险、升级依赖前评估影响范围时使用。不用于日常 git 操作（走 github skill / gh CLI）、不用于排障（走 wb-debug-loop）。、输入集版本化、评测集版本、复现门票、未版本化不许续、增量版本、旧引用钉旧版、兼容面判定、存量自动升级、新老行为并存、版本区间声明、特性声明单一来源、轻量版本化、发布态语义、草稿发布不可变快照、回滚重发旧版、提升扇出、停用挡在用、交付证据门槛、3 个真实可访问不重复案例、完整交互过程、评分项与否决项分列、证据可复跑、配对按稳定 id 优先于名称、改名因此降为非破坏性、rename-column、破坏性判定只留丢数据操作、拒绝集显式枚举且拒写、swap cycle 拒绝、id 跨表冲突、包内重复 id 拒绝、旧包按名配对静默采纳包 id、竞态限制诚实声明、diff 面板锚点、top panel 将被更新的一方、推拉面板互换、节点级 JSON diff、trustedSource、clearBindings、credential blanking、一路由一读模型、license 只 gate 写、RBAC_ACCESS_POLICY_BINDING_LOCKED、replace vs append、aes-256-gcm、MAX_BYTES_OVERHEAD、CBC fallback、多段推送第二段被拒、stable vs beta tag、renovate 只取稳定、apiKeyId 计数键、轮换不重置预算、ms_outlook 重命名、回调 URI 变化、required_mcp_variables、默认租约载体、重启丢租约、active_slots 不释放、os.path.exists 对远端恒假、python_version.txt unknown、加入与移除判据不对称、发布提交重解析锁、release 夹带依赖升级、缓存失效、先删叶子再删父、删除失败保留行可重试、重发布不影响在飞、恢复前先落定草稿、停服窗口零工作、候选自检只读、恢复凭证前置、raised-floor preimage、restore manifest 契约、null preimage、旧备份不盖新数据、跨账户只换包、runuser 探测、node 服务占库、service-definition warning 不回滚、候选代判准入、admission installed、不代启 node、wrapper 不改写、报告脱敏闭集 code、candidate-config-read、单子进程读取、Control UI helper、managed-service-stop-failed、restart-unhealthy 竞态、ownership deadline、第一跳修不了自己、快慢双轨校验、路径按值重写、运行时由服务钉、插件故障不进 readiness、安全拒绝不换源、诊断可后置实证不可、每秒回问授权、进度不顶替原因、预演只带引用、分期预算绝对总限、恢复作业活过更新器、回滚以迁移为界、前置闸门零改动、读连接先交还、元数据只读快照一次、停服前查插件、回滚保留后改动、恢复票一票一操作、权限只修位、收据非授权、修复验现装、外部替换只退役、缺租约看是否已动、关账不清场、补装空隙、五类拒绝、交接只观察、三验不看时间戳、回滚不重放、内容先行版本后发、每库恢复归档、提交即分水岭、号同不等于物同、确认三绑、通知先解析身份、等通知10秒、报告为准、授权随活、按副作用授权、回收持有者白名单、sd-pam不算持有、未启用插件结算、结算不等于已迁移、二十分钟预捕获、我停的我起、清理只放弃迁移原件、中断条目不是否决项、收据不跨单、目标选定即冻结、按回滚状态分流、unit卸载重载身份、报告失败不回滚、空闲七类持有、形状精确匹配、倒计时不可重置、按副作用退避、同版本补欠账、状态未知要显式、失败归档看现役、读不抢写锁、选择不等于可用、回滚换锚点、校验面写死、三处身份独立、降级三道硬墙、指纹定资格、未停即手工、恢复记录总闸、中性库两问
> 学习轮/来源条目共 369 节，原文已整段下沉 `references/knowledge-base.md`（按 `rXXXX` 或关键词检索）；正文只保留常驻操作手册。
## r1221C-3 · Agent 生命周期七阶段：每阶段有门，退役要写进计划（来源：Dify《AI Agent Lifecycle Management: Stages, Challenges, and Best Practices》`https://dify.ai/blog/ai-agent-lifecycle-management`，2026-12-10 r1221C 本轮实拉；逐串命中 `1. Plan` / `2. Build` / `3. Test` / `4. Deploy` / `5. Operate` / `6. Improve` / `7. Retire` / `Keep a small set of representative cases and expected outcomes` / `Match oversight to impact` / `Make retirement part of the plan`）
- **★七阶段各有一道门，不能跳到“上线”再补**：Plan 定 task / owner / success criteria / limits，并先问“更简单的规则能否可靠处理”；Build 连 instructions / model / knowledge / tools / safeguards；Test 覆盖普通请求+缺信息+过期政策+工具失败+需人工审批，看步骤不只答案，留一小套代表案例与预期结果；Deploy 小范围发布、有 owner、有 fallback、记录上线版本；Operate 看真实请求的任务完成、错误、时延、成本；Improve 先找受影响请求与根因，改知识/指令/工具后重测再发，也可缩范围或转人工；Retire 通知用户、禁用、撤权、留记录。→ 判据：**每个阶段缺门，问题就会延迟到生产才暴露**。
- **★每个 agent 一张轻量生命周期记录**：purpose / owner / current version / connected data & tools / permitted actions / test results / recent review decisions。→ 判据：**下一个人能凭这张表说清“它为什么这样运行”**；记录不必复杂，但必须能交接。
- **★监管强度按影响配，不搞一刀切**：只起草建议的 agent 用轻量复查；会改客户记录或触发付款的 agent 要更严的测试、审批与复查频率。→ 判据：**所有 agent 一套监管=没有监管**；先写清它能访问什么、错了会怎样，再定检查强度。
- **★退役是计划的一部分，不是失败后的临时动作**：先定谁能禁用、访问怎么撤、工作谁接管；任务消失、被新流程替代、维护不划算时就退；无明确目的或 owner 的 agent 不能因为还在跑就保留。→ 判据：**没有退役路径的 agent 最终会变成无人负责的活连接**。
- **与 r1216A-1 的分工**：那条管三层环境、生产保护与发布晋升；本条补**七阶段门、生命周期记录、按影响配监管、退役清单**，重叠约 30%，独有增量 >70%。→ **提升层**：工作流（Agent 全生命周期治理）/ 可复用 Skill（阶段门检查单与生命周期记录模板）。触发词：agent lifecycle、Plan/Build/Test/Deploy/Operate/Improve/Retire、representative cases、limited release、fallback、oversight to impact、retirement plan、named owner。
## r1222B-1 · 状态升级不是换包：数据库契约、双向版本门、备份可验、恢复不在原地（来源：OpenClaw《Versioned state, guarded upgrades》`https://docs.openclaw.ai/start/why-openclaw/versioned-state-guarded-upgrades`，2026-12-10 r1222B 逐字复拉 550B；逐串命中 `Runtime state is database-first` / `a build refuses to open a database newer than itself` / `refuses targets whose declared schema support is older than your on-disk databases` / `single owner of file-to-SQLite migrations and records a receipt` / `restore never happens in place` / `crashes deliberately resume nothing` / `missing or inconsistent registry data is an error, never a fallback to latest`）
- **★运行时状态数据库优先，JSON sidecar 不得当活动状态**：一个全局 SQLite + 每个 agent 一个库；书面契约明确 runtime code 不读写 JSON sidecar，契约由 CI 机器校验。→ 判据：**两套状态源并存，迟早出现“文件改了、库没改”**；迁移只能用单一入口。
- **★schema 版本是双向门，不是单向兼容**：数据库带两处版本契约；构建拒绝打开比自身新的数据库；更新器拒绝 schema 支持比磁盘库更旧的 target。没有 schema 元数据的旧包无法预检，不能假设能升。→ 判据：**“新代码读旧库”和“旧代码读新库”都要判**；只防一个方向，另一半会在回滚时爆。
- **★迁移只有一个 owner，并且每次留 receipt**：`doctor --fix` 是 file-to-SQLite migration 的唯一拥有者，每次迁移记录 receipt。→ 判据：**迁移散落在启动脚本/插件/手工命令里，失败后无法知道哪一步做过**；receipt 是恢复与审计的锚点。
- **★备份要可验，恢复不能原地覆盖**：SQLite 备份走 online-backup API，创建与发布时都做完整性和哈希校验；整包哈希不绑定普通文件载荷，所以恢复不能 in-place。→ 判据：**备份文件存在 ≠ 可恢复**；先验哈希与完整性，再恢复到旁路路径，确认后再切换。
- **★优雅重启与崩溃恢复是两套策略**：优雅关停后，每个仍在运行的 root session 发一条普通 resume 输入；崩溃则故意不恢复任何 session；crash-loop breaker 保持 control plane 可达，但抑制 channel autostart。→ 判据：**“重启后自动接着跑”只适用于优雅关停**；崩溃后盲目重放会把半完成副作用再执行一遍。
- **★发布走不可变包与保守通道，缺数据就报错不回退 latest**：四条通道（stable / extended-stable / beta / dev）+ 日历版本 + 不可变 npm publish；extended-stable 重新抓取并校验所选精确包，registry 缺失或不一致直接报错，绝不 fallback `latest`；发布串行化并有 Sigstore/npm provenance。→ 判据：**“找不到指定版本就装最新”是把可复现升级变成赌博**；升级目标必须可预检、可验证、可回滚。
- **与既有发布/回滚条目的分工**：既有条目管 canary/回滚/版本钉住；本条管**有状态 agent 的数据库契约、schema 双向门、迁移 receipt、备份验证与崩溃恢复策略**，重叠约 35%，独有增量 >65%。→ **提升层**：工作流（有状态升级与恢复）/ 工具（schema 门与备份校验）/ 可复用 Skill（升级前检查单）。触发词：database-first、schema two-place version、build refuses newer DB、doctor --fix receipt、online-backup hash、restore never in place、graceful resume、crash resume nothing、crash-loop breaker、never fallback latest。
## r1225C-3 · （全文已下沉 references/knowledge-base.md 同名小节，2026-12-21 r1502C 正文预算下沉）
## r1229B-3 · 备份与迁移副本是秘密的第二份拷贝：capture 目录默认排除、迁移原件默认包含、删 agent 本地 auth 不撤销共享登录（来源：OpenClaw `gateway/security/secrets-and-storage` 273,022B / `be8b6fc33904`，2026-12-11 r1229B 本轮实拉；逐串命中 `OpenClaw's ordinary backups and support exports exclude this directory` / `By default, openclaw backup create archives include originals that sit inside the backed-up directories, and --exclude-migration-backups omits them` / `Existing captures are never overwritten, may be kept until they are retired, and may contain the same secrets as their sources` / `Removing only agent-local auth tables or legacy auth-profiles.json files does not remove shared model sign-ins` / `Full archives preserve both stores`）
- **★“备份=安全副本”要改成“备份=又一份秘密”，排除项要逐项确认**：常规备份与支持包默认排除 `<stateDir>.update-captures/`（它在 state 目录旁边而不是里面）；但 `backup create` 默认会把**位于被备份目录内的 pre-startup-migration 原件**一起打包，需要 `--exclude-migration-backups` 才排除。→ 判据：**默认包含 vs 默认排除取决于路径位置，不取决于“是不是秘密”**；发备份前逐目录问一句“这里面有凭据副本吗”。
- **★capture 永不覆盖、可留到退役，且可能和源一样含密钥**：原文明确 existing captures are never overwritten、may contain the same secrets as their sources；最新 sealed Doctor capture 永远保留。→ 判据：**轮换密钥后要清点 capture 与迁移原件**；只改现役配置，旧值仍躺在磁盘上，等于没轮换。
- **★删掉 agent 本地 auth 表不等于吊销共享登录**：只删 agent-local auth tables 或 legacy `auth-profiles.json` 不会移除 shared model sign-ins；完整归档同时保存两处。→ 判据：**“已删除凭据”要按存储位置逐个断言**；删一处就宣布吊销，是最典型的假阴性。
- **★备份计划要配一张凭据存储地图**：页面列出 WhatsApp `creds.json`、Telegram `tokenFile`（只接受常规文件、拒绝符号链接）、Slack tokens、pairing allowlist（共享库）、shared/agent-local model auth profiles、MCP OAuth stores、legacy `oauth.json`。→ 判据：**没有这张图的备份/迁移计划一定漏 store**；恢复后“能登录”与“登录的是同一个账户”要分开验。
- **与既有条目的分工**：`r822C` 管 `sandboxes/**` 沉淀文件副本与组可写 state root；`r955C-4` 管 capture 作为证据与恢复授权；`r1048A` 管 migration originals 的清理作用域；本条管**备份产物里的秘密副本与“吊销完整性”**，重叠约 35%，独有增量 >60%。→ **提升层**：工具（备份排除参数）/ 工作流（轮换后清点）/ 可复用 Skill（凭据存储地图）。触发词：update-captures、exclude-migration-backups、never overwritten、same secrets as their sources、shared model sign-ins、full archives preserve both stores、credential storage map。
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
## r1270C-1 · 自动化上线四步闸：生成 → 真跑一次 → 确认 → 启用，验收落在目标渠道的真实消息上（来源：GitHub `langbot-app/LangBot`·`README.md`，SHA `e45687fe6c3b0ff39ee555e88b3b8613ea7898e5`，2026-12-12 r1270C 经 GitHub MCP 实拉；逐串命中 `builds the flow on the canvas, runs a test and enables it after you confirm` / `verify a real message and reply on my target chat app` / `reuse an existing instance when possible`；全库 `verify a real message` 1、`runs a test and enables` 0）
- **★四步上线闸：生成 → 真跑一次 → 确认 → 启用**：工作区助理按需求在画布上**生成流程**，随后**跑一次测试**，**用户确认后**才**启用**（`it builds the flow on the canvas, runs a test and enables it after you confirm`）。→ 判据：**保存≠生效、测试通过≠已启用**；"启用"必须是显式的人工确认步骤，不能由生成动作顺带完成。
- **★验收落在目标渠道的真实消息上**：部署/接入类任务的验收动作写成"**在目标聊天应用上验证一条真实消息与真实回复**"（`verify a real message and reply on my target chat app`）。→ 判据：**本地模拟跑通不算验收**；验收必须穿过真实渠道的鉴权、路由与回复链路，否则上线即暴露"本地好好的"问题。
- **★复用优先于新建**：同一契约要求"**能复用现有实例就复用**"（`reuse an existing instance when possible`）。→ 判据：**先查在跑实例再谈部署**，重复部署会带来两套状态与两份配置漂移。
- 与 `wb-debug-loop` §启用闸（r1255C-2）重叠约 45%（都讲"不达标不启用"）；独有增量是**四步顺序、真实渠道验收、复用现有实例**，>50%。
- **提升层**：工作流（上线闸顺序）/ 工具（目标渠道验收脚本）。触发词：builds the flow on the canvas、runs a test and enables it after you confirm、verify a real message、reuse an existing instance。
## r1272C-3 · 契约变更用“生成客户端”做破坏性门禁；退役要一次做完，例外进带理由的豁免清单（来源：GitHub `CopilotKit/OpenBot`·`README.md`，SHA `74f08c649b4b2023f010d906c2b8d910c7310316`，2026-12-12 r1272C 实拉；逐串命中 `CI fails a pull request whose spec breaks an existing client` / `The web app's client is generated from the spec` / `The earlier /api/... addresses are retired, except those that stay outside it for a named reason` / `which api/client-boundary.allow.ts lists in STAYS`；全库 `breaks an existing client` 0、`生成客户端` 1）
- **★契约变更的验收不是“spec 合法”，是“现有客户端还能生成、还能跑”**：`CI fails a pull request whose spec breaks an existing client`——客户端由 spec 生成，所以破坏性由生成结果直接暴露。→ 判据：**把“下游能不能活”变成 CI 的一步**，而不是发版后靠用户报错；只校验 schema 语法查不出“字段改名/必填化”这类真破坏。
- **★退役一次做完，别留“暂留”**：`The earlier /api/... addresses are retired, except those that stay outside it for a named reason`。→ 判据：**“暂时保留”没有到期日就会变成永久双轨**；要么删，要么进清单并写理由。
- **★例外必须有清单与理由，且清单本身可审**：`api/client-boundary.allow.ts` 的 `STAYS` 收 sign-in、runtime、machine callbacks、webhooks、health checks。→ 判据：**服务间回调/webhook/健康检查留在外面是设计，不是漏网**；审查迁移完成度时，去清单里查“为什么它还在”，查不到就是漏。
- **与既有条分工**：`wb-release-maintain` 已有 r441B 批量退役三闸（PRUNE_CAP / 解析失败停删 / 期望集+豁免清单）、r1264C-2 干跑证据迁移；本条管**契约破坏性门禁与 API 边界豁免**，重叠约 35%，独有增量 >55%。
- **提升层**：工作流（契约变更门禁）／可复用 Skill（豁免清单三字段：路径、理由、责任人）。
- **触发词**：breaks an existing client、spec→client、retired addresses、STAYS、豁免清单、双轨、迁移验收。
## r1280B-1 · 把"只联网到这几个出口"写成测试守门，而不是文档承诺（来源：GitHub `mksglu/context-mode`·`README.md`，SHA `85b89dba5c380b5f42eefd56076f24d8028e181a`，37K stars，2026-12-13 r1280B 经 GitHub contents API 实拉；逐串命中 `The guard test D-PRIVACY-NET-1 ... scans the source for HTTP clients, sockets, DNS lookups, git network calls and gh or npm spawns` / `It flags each new call site, so this table stays true` / `Doctor and the debug report remove secrets by their structure before they print` / `zero telemetry`）
- **★"零遥测/只连四个出口"由测试守着，不靠自觉**：`D-PRIVACY-NET-1` 扫源码里的 HTTP 客户端、socket、DNS 查询、git 网络调用、gh/npm 子进程，**每出现一个新调用点就报警**（`It flags each new call site, so this table stays true`）。→ 判据：凡是"本工具只对外连 X"的声明，都要有一条扫源码的测试固定住；只写进文档的承诺，下个版本就会被悄悄破坏。
- **★网络清单要写到"何时、由谁发起"**：原文四类——①`ctx_index` 抓 URL（由 agent 请求触发）；②`doctor` 读 npm dist-tags（`git ls-remote` 兜底）；③`upgrade` 跑 `npm i -g` 或 `gh issue create`；④安装/更新时走 agent 自己的命令。→ 判据：审计第三方技能/插件时，按这四类逐条问"触发条件是什么、能不能关"，比看一句"隐私友好"有用。
- **★隐私清单是活文档**：测试通过＝清单仍真；测试失败＝要么改代码、要么改清单，二选一，不许放着。→ 判据：把"声明—测试"配成对，任何一侧漂移都会被 CI 抓到。
- **★调试报告按结构去敏**：`remove secrets by their structure before they print`——按字段结构识别密钥与邮箱，不靠正则猜关键词。→ 判据：要外发诊断包时，先去敏再落盘；靠"扫 `sk-` 开头"会漏掉结构化但无前缀的凭据。
- **与既有条分工**：`skills-security-check` 已有对抗性验证与留存面（r1280A-3）；本条管**把声明固化成测试门禁**，重叠约 25%。
- **提升层**：工作流（发布门禁）／可复用 Skill（"声明—测试"对照表）。触发词：guard test、D-PRIVACY-NET-1、new call site flagged、zero telemetry、网络出口清单、structure-based secret removal。
## r1283A-2 · 发布验收要验"用户真正装上的那个包"：包验收与源码 CI 分离，安装后再算一次树预算，首个失败不许降级（来源：docs.openclaw.ai `ci/release-validation/package-acceptance`（52,658 字符清洗正文），2026-12-13 r1283A 实拉；逐串命中 `normal CI validates the source tree, while package acceptance validates a single tarball through the same Docker E2E harness users exercise after install or update` / `installs that exact artifact through the public Linux installer under npm 12 in an isolated home/prefix, then verifies the CLI version and lifecycle-completion guard and enforces the installed-package tree budget` / `counts the root and every directory entry without following symlinks` / `Hardlinked paths count separately` / `per-platform optional-dependency variance` / `Selected lanes keep their first failure; callers cannot downgrade a failing test to a warning`；全库 `树预算` 0、`tree budget` 0）
- **★源码 CI 与包验收回答两个问题**：前者问"这棵树对不对"，后者问"用户装上的那个 tarball 能不能用"（`validates a single tarball through the same Docker E2E harness users exercise after install or update`）。→ 判据：凡是要分发的产物，必须有一条**只吃产物、不吃源码树**的验收车道；只跑源码 CI 等于没验过安装包。
- **★安装路径要用用户那条，且隔离**：通过**公开 installer**装进**隔离的 home/prefix**，再验 CLI 版本与生命周期完成守卫（`isolated home/prefix` / `lifecycle-completion guard`）。→ 判据：验收脚本自己 `npm pack && node index.js` 是假验收；它绕开了用户在装包时真正会踩的路径与残留。
- **★完整性门单点校验，下游不重复全检**：解析处算 SHA-256 并写进步骤摘要，后续传输只比对该值、不重做整包检查（`does not repeat the resolver's full tarball check`），Docker 导入保留自己的完整校验。→ 判据：同一份完整性证据不要在多处重复计算，但**每一道跨边界的搬运都要有自己的对账**。
- **★tarball 校验看不到依赖展开后的体积**：所以再加一道"安装后树预算"——计**根节点与每个目录项、不跟随符号链接、硬链接单独计**（`without following symlinks` / `Hardlinked paths count separately`）。→ 判据：只看压缩包大小会被"依赖膨胀"骗过；预算要落在安装后的真实文件树。
- **★平台可选依赖差异会造成"能装但超预算"的假红**：`per-platform optional-dependency variance` 比日常依赖升级波动更大，检查会失败、而每个 updater 仍能装。→ 判法：树预算按平台分别设阈值并把最大贡献项列出来，别用一个全局数字跨平台判死刑。
- **★多车道准备一次、跑时分叉；首个失败保持失败**：包与共享镜像只准备一次，再并行 fan-out 到多个目标 Docker 车道；`Selected lanes keep their first failure; callers cannot downgrade a failing test to a warning`。→ 判据：**"失败可降级为警告"是验收门最常见的自欺**——调用方没有这个权限，写进契约里。
- **与既有条分工**：`wb-release-maintain` 已有 r441B 批量退役三闸、r1264C-2 干跑证据迁移、r1272C-3 契约破坏性门禁；本条管**产物级验收与安装后预算**，重叠约 30%。
- **提升层**：工作流（发布验收车道）／工具（安装后树预算脚本）。触发词：package acceptance、installed package tree budget、isolated prefix、first failure、cannot downgrade、optional-dependency variance。
## r1284A-2 · 改动验收三件同报：主任务、副作用、旧能力回归；环境先与真实实现对拍（来源：Hugging Face `rick00767/homeguard` 2026-12-09，正文 22,463 字符，2026-12-13 r1284A 本轮实拉；逐串命中 `1,521 of 1,521 automation checks` / `solved 61% per try, up from 40%` / `Safety violations fell from 2.9% to 0.9%` / `ARC-Challenge fell from 96.0% to 86.8%` / `A 16-step chat-only LoRA brought it back to 94.8%`；全库 `Home Assistant` 0 命中）
- **★模拟环境先与真实实现对拍，不一致不许开工**：自建 Home Assistant 环境要与真实 Core 2026.12.0 在 `1,521 of 1,521 automation checks` 上完全一致。→ 判据：**环境不保真，练出来的提升只是环境的提升**；对拍项要能枚举、能全过，不能只抽样。
- **★一次改动要同表报三项，缺一项就是没测**：400 道没见过的新房任务 61% / 原 40%（主任务↑）＋安全违规 `2.9% to 0.9%`（副作用↓）＋ARC-Challenge `96.0% to 86.8%`（旧能力↓）。→ 判据：**只报主任务涨的改动不算通过验收**；副作用与回归必须同表，否则是选择性汇报。
- **★能力回归用最小补丁修，不推倒重来**：`A 16-step chat-only LoRA` 把 ARC 从 86.8% 拉回 94.8%，主任务不回退。→ 判据：发现退化先找最小补丁面，补完再复测主任务没被拖回去。
- **★约束进分数，不进提示词**：安全三条白话策略做成 White Circle 奖励项、权重 0.2，与代码 grader 1.0 并列。→ 判据：**写在提示里的约束只是建议，写进评分表的才是约束**；权重直接决定愿意拿多少任务成功率换安全。
- **★判官不可用按中性处理**：判不了记 neutral，避免"判官抖动＝答案不合格"。→ 判据：验收链路里的第三方判官必须有"不可用"档，默认 0 会把基础设施故障算成质量。
- **与既有条分工**：`r1214` 生命周期、`r441B` 退役三闸、`r1264C-2`/`r1272C-3` 管发布闸与退役边界，本条只补**改动验收的三项同报、环境对拍与回归补丁**，重叠约 30%，独有增量 >65%。→ **提升层**：工作流（改动验收表）／可复用 Skill（对拍清单 + 回归补丁模板）。触发词：1,521 of 1,521、61% vs 40%、safety violations 2.9%→0.9%、ARC 96.0→86.8、16-step LoRA、reward weight 0.2、neutral。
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
## r1289B-2 · 调度相位从"钟面对齐"改成"发布时刻锚定"，且升级即改（来源：docs.n8n.io `changelog/readme.md` §Durable scheduler on by default for Schedule Trigger nodes（2.45，2026-10-20），85,388 字符，2026-12-13 r1289B 实拉；逐串命中 `run a steady N apart, counted from when you published the workflow` / `They no longer align to clock boundaries` / `one main claims each run` / `Existing Schedule Trigger nodes switch over on upgrade, without republishing`；全库 `clock boundaries` 0 / `one main claims each run` 0）
- **★"每 N 分钟"的相位变了：从发布时刻起算，不再对齐钟面**：原文写 `every N seconds` / `every N minutes` 现在**稳定相隔 N、从发布工作流的那一刻起算**，`They no longer align to clock boundaries`。→ 判据：**"每小时整点跑"这类隐性预期会失效**——发布在 10:37 就变成 :37 起每小时的相位；凡是对"整点对齐"有下游依赖（对账、报表窗口、对外接口的分钟约定）的流，都要显式改成 cron 表达式，而不是靠 interval。
- **★发布/升级都会换相位，且不需要重新发布就生效**：`Existing Schedule Trigger nodes switch over on upgrade, without republishing`。→ 判据：**"我没动过这条流"不是相位没变的证据**——平台升级本身就是一次时间语义变更，排障时先核相位再看业务。
- **★日/周/月与 cron 不变，只修边界 off-by-one**：原文说日常行为不变，差异只在闰年、53 周、夏令时这类边界，durable scheduler 修的是"多/少一个周期"的错误。→ 判据：**边界 bug 才需要换调度器**，平常跑得好不代表日历边界安全；做年度报表/夏令时地区业务时这条是真收益。
- **★多 main 时"一个 main 认领一次运行"，不是 leader 全发**：`one main claims each run`。→ 判据：**水平扩容的调度器要"认领"语义**；靠"只有 leader 发"在 leader 切换窗口会双发或漏发，认领式则在数据库层天然去重。
- **★回退开关已被弃用，别当长期方案**：`N8N_SCHEDULER_TRIGGER_NODE_MODE=legacy` 保留钟面对齐、`N8N_SCHEDULER_ENABLED=false` 退回内存调度器，但**两者都已弃用并在启动时告警**。→ 判据：**回退只用于迁移窗口**，把它写进长期运维手册等于给未来埋一次强制迁移。
- **与既有"调度先落库再等到点"条目分工**：那条管**持久化与重启不丢**（store-before-due、grace period、misfire policy）；本条管**相位语义、升级副作用、多 main 认领、回退弃用**，重叠约 30%、独有增量 >60%。→ **提升层**：工作流（定时任务相位核对单）/ 可复用 Skill（"平台升级是否改了我的时间语义"自查）。触发词：steady N apart、clock boundaries、counted from when you published、switch over on upgrade、one main claims each run、misfire policy、N8N_SCHEDULER_TRIGGER_NODE_MODE legacy。
## r1291C-1 · 跨环境提升是一道"可审的闸"：秘密不进仓库、缺失先列 Blockers、评审期间锁项目（来源：n8n `changelog/readme.md` §Promote selected workflows between instances through Git（3.1，2026-11-03）＋§Review and approve promotions through GitLab merge requests，88,820 字符，2026-12-13 r1291C 实拉；逐串命中 `credential secrets never go to the repository` / `Blockers` / `You can't promote that project again` / `Approve and merge is disabled automatically`；全库 `credential secrets never go to the repository` 0 / `Blockers tab` 0）
- **★提升是"逐条选 + 画布 diff"，不是整库同步**：在源实例挑工作流、逐个看变更，n8n 连同它们用到的 credentials、variables、data table schemas、folders、tags 一起带过去；而 `credential secrets never go to the repository`——秘密留在目标端"创建一次、以后复用"。→ 判据：**跨环境搬东西，搬"结构与引用"，不搬"秘密本体"**；把密钥塞进 Git 就是把仓库变成第二份凭据库。
- **★落地前先亮"缺什么"**：目标实例有 Blockers 标签页，列出缺失的凭据/变量/访问，apply 之前就把缺口摆出来。→ 判据：**差异要先变成清单再动手**；等到 apply 失败才发现缺凭据，等于把一次可控迁移变成一次线上中断。
- **★破坏性变更要二次确认**：`Changes that would remove data table columns or delete projects need your confirmation first`。→ 判据：**"会丢东西"的变更必须单列成一道确认**，和"普通新增"混在一个按钮里迟早误删。
- **★审批落在 Git 平台侧，审批人留名**：Approve and merge 会合并 MR、删分支，并把审批人姓名写成 note；目标实例**只有审批之后才看到变更**。→ 判据：审批不能只是"我们这个系统里点了个绿勾"——要留痕在真正的变更通道上，事后能追到人。
- **★评审期间锁住该项目的再次提升**：`While a review is open for a project, you can't promote that project again`。→ 判据：**分支干净靠"一次只开一个评审"**；允许叠加提升，reviewer 看到的就是移动靶。
- **★三个条件下"批准"自动禁用**：reviewer 在 GitLab 请求改动、存在冲突、载入评审后又推了新 commit。→ 判据：**按钮要跟着事实失效**；靠人记得"刚才有新提交别点"，等于把正确性押在记性上。
- **★闸门按环境可选**：开 MR 走评审，或直接提交；仓库配置两种方式都不改。→ 判据：同一套流程要能"严/松"两档切换，否则严的那档会被绕过而不是被遵守。
- **与 `wb-release-maintain` 既有依赖升级/变更说明条分工**：那些管"改了什么、怎么写说明"；本条管**变更怎么跨环境落地、谁批、批完留什么痕**，重叠约 25%、独有增量 >70%。
- **提升层**：工作流（跨环境提升与评审闸门）／工具（Git 分支 + MR）／可复用 Skill（提升检查单：逐条 diff → Blockers 清单 → 破坏性确认 → 审批留名 → 评审期锁项目）。触发词：Git-based promotion、canvas diff、Blockers tab、credential secrets never go to the repository、Approve and merge、review 期间锁项目。
## r1292C-1 · 发布闸门的三个真话：收据≠通过、dry-run 不校验注册表、scope 必须归你（来源：OpenClaw `clawhub/publishing` 正文 22,061 字符，2026-12-13 r1292C 实拉；逐串命中 `A submission receipt means ClawHub received the release, not that it has passed review or is publicly available` / `The scope must match the selected publish owner` / `--dry-run does not check slugs` / `other is dropped when it is passed alongside a specific category`；全库 `A submission receipt means ClawHub received the release` 0 / `The scope must match the selected publish owner` 0）
- **★收据只证明"收到了"，不证明"通过了"**：`A submission receipt means ClawHub received the release, not that it has passed review or is publicly available`；校验失败就什么都不发，pending 的发布在安全检查通过前**不进搜索、安装、下载面**；发现恶意内容、反复失败或超时，一律不发。→ 判据：**"提交成功"和"对外可用"是两件事**，把它们合成一个成功提示，就是把未审的东西当成已审的用。
- **★`--dry-run` 通过不等于能发**：`--dry-run does not check slugs`，类别 slug 是**注册表在真正发布时**校验的，拼错大小写（`Development`）直接失败。→ 判据：**本地预检的边界要写在预检输出里**；让人以为"干跑绿了就能发"，等于制造一次必到的失败。
- **★元数据的合并规则要写成表，不能靠直觉**：重复项**丢弃而不报错**（且归一化后再匹配，`git,Git` 只算一个）；`other` 与具体类目同时出现时**丢弃 other 再算 3 个上限**；省略 flag = 保留旧值，传空值 = 清空字段；**只改元数据也会产生一个新 patch 版本**（因为"内容未变就跳过"的规则被 flag 打断）。→ 判据：**默认、清空、追加三种意图必须有三种不同写法**；用同一种"省略"表达前两者，用户永远不知道自己的类目是被保留还是被清掉。
- **★保留词在归一化后查**：`official`、`verified`、`certified`、`staff-pick`、`trusted` 等由平台保留，所以 `Official`、`staff pick` 也照样被拒。→ 判据：**"自称可信"的字段要归平台所有**；不拦这类词，最会自我加冕的发布者最先受益。
- **★命名空间跟着所有者走**：`The scope must match the selected publish owner`——`@openclaw/dronzer` 只能用 `@openclaw` 身份发；不属于你的 scope 就得改名。→ 判据：**发布身份与命名空间必须一对一**；允许"用别人的 scope 发自己的包"，等于给仿冒开了官方通道。
- **★静态资产的失败不阻塞发布，安全扫描的缺位要记成"扫描缺位"**：无效主题/无效 prompts/无效主题包会被忽略，发布照常；Plugin Inspector 不在发布时运行、也**从不阻塞发布**，发布后与夜间各扫一次，若 Inspector 自身失败或超时，记为 **Inspector 的结果**，不算你插件的问题，稍后重扫。→ 判据：**区分"产物坏了"与"检查器没跑成"**；把后者算成前者，会让好产物背锅，把前者算成后者，会让坏产物过关。
- **★不重打包**：已有 `.zip/.tgz/.tar.gz` 直接上传原始归档，"发布的就是上传的"；中断可 Retry upload，存储已接受但提交失败可 Retry release 复用那次上传。→ 判据：**发布链路里每一段重打包都是一个可能改内容的黑箱**。
- **与 `wb-release-maintain` 的 r1291C-1「跨环境提升闸门」分工**：那条管"改怎么落到另一个环境"；本条管**首次对外发布的 pending/审查/元数据/命名空间**，重叠约 20%、独有增量 >75%。
- **提升层**：工作流（发布前检查单）／工具（dry-run 与注册表校验的边界）／可复用 Skill（发布检查单：预检边界 → 元数据三态 → 保留词 → 命名空间 → 收据含义 → 扫描缺位归因）。触发词：submission receipt、pending release、dry-run、slug、reserved topics、scope must match、Plugin Inspector。
## r1302C-2 · 会话代际迁移四律：旧代不改名不删、相邻迁移各管一步、读开不发布、写开才独占发布（来源：同上 `docs/architecture.md`·Session log 段；逐串命中 `committed generation paths are never renamed, replaced, or deleted` / `exactly one vN -> vN+1 step` / `A read open uses that in-memory result without publishing a successor`；全库该三串命中 0）
- **★旧代只增不改**：已提交的 `session.vN.jsonl`/`.zstd` 路径**永不重命名、替换或删除**；迁移产物是**写在旁边的后继代**。→ 判据：**回滚窗口靠“原件还在”撑着**，就地改写等于把回滚删掉。
- **★相邻迁移各管一步**：每个迁移包只负责 `vN → vN+1` 一步，链条静态、可单测。→ 判据：**N 步链由 N 个可单独验证的步骤组成**，一个包跳两级就无法定位坏在哪。
- **★读开不发布，写开才发布**：读打开只在内存里组装当前逻辑视图、不产生后继代；写打开才编码、校验并**独占发布**。→ 判据：**“打开看一眼”不许改变磁盘**，否则审计、diff、备份全被噪声污染。
- **★选代按数值最高，遇未来版本直接拒**：`stat/list` 选数值最高的规范代；打开到未来版本要拒绝，而不是“尽力解析”。→ 判据：**未知版本读成旧版是最坏的静默损坏**。
- **与既有“状态迁移/版本契约”条分工**：既有条管版本字段与迁移触发；本条管**代际文件的发布与保留四律**，重叠约 30%、独有增量 >65%。→ **提升层**：工作流（会话持久化）／工具（SessionPersistence 契约）。触发词：generation、vN -> vN+1、exclusive publish、read open、future version refuse。
## r1307B-3 · 变更激活默认只读 plan：留档原始字节与哈希，回滚先全量校验再动手，并拒绝覆盖他人后续编辑（来源：同上 `thedotmack/claude-mem`·`docs/native-memory-bridge.md`，SHA `e6144b60f7d54d6d2cb768ee99f8493148c63a1a`，2026-12-14 r1307B 实拉；逐串命中 `The default is a read-only plan` / `records original bytes and hashes` / `Rollback validates every affected file before restoring any of them, and refuses later independent edits` / `It preserves the note folder and any new user-authored notes`；与既有 dry-run/回滚影响面清单重叠约 40%、独有增量 >60%）
- **★默认只读 plan，写盘要显式授权**：任何"装/改/同步 → 现成安装"类脚本，默认只产出计划（读哪些、复制什么、改哪几行），必须显式 `--apply` 才落盘。→ 判据：**默认不写**比"写了再回滚"便宜一个数量级。
- **★写前留档要留"原件身份"，不是留个副本**：记录每个受影响文件的**原始字节 + 哈希**到固定目录。→ 判据：**没有哈希的备份无法证明恢复回来的是原件**；后续要判"这个文件是不是被我自己改过"也靠它。
- **★回滚是"先全量校验，再整体恢复"**：恢复前逐个验证每个受影响文件，全部通过才开始；**任何一个已被他人独立编辑过就整体拒绝**，不做部分恢复。→ 判据：**部分恢复＝制造半旧半新的混合态**，比不回滚更难查。
- **★回滚只碰自己动过的，保留此后新增**：用户/他人新建的产物一律不动（例：保留笔记目录与其后新增笔记）。→ 判据：**恢复的正确范围是"我改过的那几处"，不是"整个目录回到过去"**。
- **★前置条件要先验**：至少一个受支持安装存在、版本与构建标记匹配、未知设置原样保留——条件不满足就停在 plan，不进 apply。
- **落地**：给自己的"激活/迁移/批量替换"脚本固定三档：`plan`（默认，只打印）→ `apply`（写前存字节+哈希）→ `restore`（校验全通过才恢复，遇到外部改动即整体拒绝）。
- **提升层**：工作流（变更激活与回滚协议）／可复用 Skill（plan/apply/restore 三段式脚本模板）。触发词：read-only plan、original bytes and hashes、validate before restore、refuse later independent edits、preserve user-authored、unknown settings preserved。
## r1323C-3 · 回执两时间不同义：scheduledAt 按投递类型分叉、deliveredAt 在持久确认后才采样；先 inbox 后回执可重复；历史按追加序、缺历史要标不可用（来源：同上 `docs/subsystems/schedule.md`，SHA `24fd59567e5a85877738702809bec90745846043`，2026-12-14 r1323C 经 GitHub 工具实拉全文；逐串命中 `For timed delivery, receipt `scheduledAt` is the delivered occurrence's target time. For manual and source delivery, it is the time sampled after target resolution and before enqueue` / ``deliveredAt` is sampled after Session persistence acknowledgment` / `Session inbox persistence precedes the task receipt write, so a crash between stores can repeat a delivery` / `History follows append order despite clock rollback` / `keeping at most 200 records and 30 days by default while retaining the latest receipt` / `an old row without `deliveryHistory` exposes its latest receipt, if present, and sets `earlierRecordsUnavailable: true`` / `A receipt without either an explicit destination or a known reusable target rejects decoding`；全库 `deliveryHistory` 0 · `earlierRecordsUnavailable` 0 · `回执` 576 处均属别的领域（ACK/收据/票据），无本条口径）
- **★回执里两个时间不是一回事**：定时投递的 `scheduledAt` = 被投递那次 occurrence 的**目标时刻**；手动/源投递 = **目标解析之后、入队之前**采样的时刻（不是任务存的 occurrence）；`deliveredAt` **只在会话持久确认之后**才采样。→ 判据：**拿 deliveredAt 推算下一次**＝投递延迟把整条排期往后推。
- **★顺序定了最坏情况**：会话 inbox 持久**先于**任务回执写入 ⇒ 两次写之间崩溃**可能重复投递一次**；回执只证明"inbox 已持久"，**不证明模型答完**。→ 判据：**把回执当"已完成"**＝上游按成功回执重算排期，实际模型还没跑。
- **★历史按追加序，不按时钟**：时钟回拨也按 append order；确认与剪枝**在同一次任务提交里**，默认最多 200 条 / 30 天并**保最新一条**；查询最新在前、用**独占 message-id 游标**翻页。→ 判据：**按时间戳排序**＝时钟一乱顺序就反，剪枝剪掉刚写的。
- **★老数据不许编造**：旧行没有 `deliveryHistory` 时只暴露最新回执、并标 `earlierRecordsUnavailable:true`；**既无显式目标又无已知可复用目标的回执直接拒绝解码**；重复 message id、或最新回执与 `lastDelivery` 不一致同样拒绝解码。→ 判据：**补一条"默认目标"当历史**＝把一次迁移写成一次伪造的去向。
- **分工**：r1323C-2 管投递目标三态、r1322A-2 管 log-only 指针；本条管**回执时间口径与历史可解释性**，重叠约 20%。→ **提升层**：工具（回执字段语义与解码拒绝）／工作流（按回执判断"到哪一步"）／可复用 Skill（三问：这个时间是目标还是采样、回执证明到哪、缺历史怎么标）。触发词：scheduledAt by delivery type、deliveredAt after persistence、inbox before receipt、repeat on crash、append order not clock、200 records / 30 days、earlierRecordsUnavailable、reject decoding。
## r1326C-3 · 归档清理要可观测、恢复要诚实：revision + 四态、retained 要说谁留的、restore 只重建分支不找回 commit 与未提交改动（来源：deepseek-harness docs/subsystems/worktrees.md，SHA 1d846852）
- **★清理是可等待的一次尝试，不是一个布尔**：每次尝试带单调 `revision`，状态 `scheduled → retained / removed / failed`；`retained` 必须说明是**仍在使用、策略、还是 Git 状态**留下的；`failed` 意味着可能留下半截目录。只报"清理成功/失败"＝无法判断该不该重试。
- **★读清理状态不产生副作用**：查询既不启动清理、也不加载或恢复会话；`revision=null` 立即读当前值，给匹配的 revision 则等那一次结算。要"读一下"就触发删除＝审计变破坏。
- **★restore 只重建分支，不找回历史**：分支还在就按原目录检出；分支没了才用 `baseCommit` 重建**同名**分支——**它后来多出来的 commit 不会回来**，未提交改动也不恢复；目标目录已存在直接失败。
- **★失败保留产物但必须指明位置**：分配之后失败会留下 Git/文件系统残留，错误要带位置并保留原始 `name`/`code`；取消保持 `AbortError` 不被包装成业务错误；`onPhase` 在每阶段开始前回调且**不得抛**（抛错视为编程错误）。
- **判据**：把 restore 当"恢复现场"＝用户以为未提交的活还在；把清理状态做成一次性返回值＝并发两次清理互相覆盖。
- **分工**：r1214B-2 管删前快照，本条管**清理的可观测状态与恢复的能力边界**，重叠约 25%。→ **提升层**：工作流（归档可审计）／可复用 Skill（恢复能力要写在明面上）。
## r1328C-2 · 版本兼容=“还能解码”，不等于“已经迁移”：不兼容变更必须有可恢复的升级通道（来源：deepseek-harness docs/subsystems/storage.md，SHA 5a4ba61d）
- **★两个字段各管一件事**：`version` 是当前读写的格式号；`compatibleVersions` 只列"当前 schema 仍能解码"的**更老**版本，且必须是非负整数、严格小于 `version`。只写 `version` 而没声明兼容，读就是精确版本匹配，老数据一律读不出。
- **★"接受"不削弱校验、也不放过未来**：兼容只影响版本号判定，记录仍逐条过 schema 校验；比 `version` 更新的未知版本一律拒绝，不会因为"看起来像"就放行。
- **★读不归一是常态**：普通兼容读**不回写、不补默认、不重打版本戳**；一个 v3 单元里可能同时躺着 v1 与 v2 的原样值，读方必须能解混合代际。跳版的用户（v1→v3）要求 v1 仍可解——删掉旧解码前，必须把所有受影响记录重写并校验，包括那些已经带着当前版本戳的记录。
- **★版本戳只证明"格式被接受"，不证明值已归一**；删表与改布局各自需要保留与升级策略，兼容戳不能替代。
- **★不兼容变更要走显式可恢复升级**：存储域本身**没有值迁移器**，需要退回旧读取方时必须在写新格式前留一份一致备份——因为旧读取方在第一次写之后就会拒绝新版本戳，手动把戳改低也换不回已转换的值；换后端路由不搬数据。
- **判据**：把兼容声明当迁移完成 ⇒ 混合代际里读到"看起来合法"的旧值；只加 `version` 不加兼容 ⇒ 一次发版让全部老档案读失败。
- **分工**：r1236C-1 管克隆边界、r1326C-3 管清理恢复，本条管**格式代际的兼容声明与升级通道**，重叠约 25%。→ **提升层**：工作流（版本演进纪律）／可复用 Skill（兼容声明清单）。
## r1329C-2 · 握手兼容只由 major 判生死：minor 只做加法，裁决对连接固定（来源：deepseek-harness docs/subsystems/exec-host.md，SHA 15974ac0）
- **★连接先握手再干活**：本端发 `protocol {major, minor}`、要求对端必须具备的能力清单、自己的包版本、可接受的认证机制、本连接限额；对端回自己的 protocol 与能力表。
- **★major 不等、或对端缺一个"本端要求"的能力，就关连接**：错误码 `EXEC_HOST_PROTOCOL_UNSUPPORTED`，消息里必须给全双方版本与协议号、缺失的能力清单、daemon 的绝对路径和"该怎么办"——可执行的诊断，不是一句"握手失败"。
- **★minor 只做加法**：每一端丢弃自己不识别的字段，因此任何单边升级的 minor 都不破连接；能力清单可以为空（本版 1.0 未定义任何能力名），空不代表不支持。
- **★裁决对连接固定**：一旦判定通过，这条连接不再重协商；中途对端能力变化只影响新开的连接。
- **判据**：用"字段齐全"判兼容 ⇒ 加个字段就断；用 major 以外的东西判 ⇒ 老客户端被新 minor 拒。判据要落在"我要求的能力你有没有"，不是"你和我长得像不像"。
- **提升层**：工作流（协议兼容与升级策略）／工具（可执行诊断消息）。
## r1337C-1 · 安装前先声明"预期装成什么"、装完按它核对；不合格撤到"清单+模块"这一最小可重建层，已下载文件允许留着（来源：deepseek-harness `docs/subsystems/boot.md`，SHA `17ee5a2ffdb6c22b8e9c5f07cbd3c5d4f7b6b285`，2026-12-15 r1337C 经 GitHub 工具实拉全文；逐串命中 `expected` / `a run that installs anything else is undone with its profile files and modules and fails with unexpected-package` / `one whose package declares no bundle fails with not-bundle` / `restores package.json and pnpm-lock.yaml as they were; downloaded files can stay`）
- **★`expected` = 包名 + manifest 版本，装完必须核对**：装上别的 ⇒ **连同 profile 文件与模块一起撤销**并报 `unexpected-package`；包不声明 bundle ⇒ `not-bundle`；bundle 的 patch 加载不了 ⇒ 操作错误。三种都发生在"装完才知道"，所以核对落在**装完之后、启用之前**。
- **★撤销范围是可重建的那一层**（`package.json`、lock、模块），**已下载的文件允许留着**：回滚目标是"配置态一致"，不是"磁盘零残留"；把两者混为一谈会做出又慢又脆的回滚。
- **★与 r1038A 分工**：那条是"先装临时前缀、验完再整体换入"，防半成品进主前缀；本条管**已经进了主前缀之后怎么退**。
- **判据**：只信 spec 不信装成什么 ⇒ 镜像/别名塞进别的版本；回滚要求磁盘零残留 ⇒ 每次清缓存，慢且易二次失败。
- **提升层**：工作流（安装事务边界）／工具（预期校验）／可复用 Skill（回滚范围判据）。
## r1337C-4 · 更新是"先卸旧（旧代码必须先停）→ 装新 → 失败按原 spec 装回"；查结果不等于取消，无记录既非成功也非失败（来源：同上，SHA `17ee5a2f`）
- **★热更新下顺序是删旧 → 装新**（保持同一启用选择）：旧版插件必须停，否则两代代码同进程；失败或被取消 ⇒ **按原来源装回**（registry 副本回原 registry、git 副本回保存的 spec）。
- **★回滚=重装，不是文件还原**：旧版要先卸载才能装新版，所以恢复只能再装一次——**spec 必须持久保存**，否则回不去。
- **★`waitForInstall` 只读结果不取消**；**完成的结果不保留**，返回 `null` 既不建立"成功"也不建立"取消"——未知就是未知。
- **判据**：覆盖安装 ⇒ 旧插件还在跑、新代码半生效；失败只报错不装回 ⇒ 用户停在"没装成也没旧版"；把 `null` 当失败重试 ⇒ 二次安装打在同一份被改过的状态上。
- **提升层**：工作流（更新事务）／工具（结果查询语义）／可复用 Skill（"卸载先行 + 按 spec 装回"）。
## r1348C-5 · "恢复"只搬行表、不搬运行账本：部分账本会重放已开始的效果、收养别人的 worker（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/session-storage.md`，SHA `f5c4a2568e9a43f5a9c06ebe7c1091cebf61e3d7`，2026-12-15 r1348C 经 GitHub MCP 实拉全文；逐串命中 `hermes sessions recover copies the row-bearing tables above into the recovered database` / `The four runtime-ledger tables (runtime_epoch, session_admissions, worker_executions, worker_receipts) are inventoried and reported as excluded, not copied` / `a partial ledger could replay started effects or adopt another owner's workers` / `A full hermes backup restore keeps the complete ledger for startup reconciliation instead` / `its row count is verified like sessions/messages`；全库 `state.db` 0）
- **★恢复与备份是两个承诺**：`recover` 到"能读"（行表搬过去，派生面如全文索引与 schema 版本**重新生成**）；`backup` 到"能续跑"（**完整账本**留着，启动时对账）。
- **★四张运行账本表一律不复制、只登记为"排除"**：所有者栅栏、输入队列、worker 执行记录、worker 回执——半套账本会**重放已开始的效果**或**收养别人的 worker**。
- **★懒创建的表也要清点**：投递义务账本在源库存在时必须一起验行数，别因为"平时没有"就静默漏一表。
- **★判据**：灾难恢复后出现"任务重复执行 / 结果串到别人的任务" ⇒ 查是不是把运行账本一起搬了过去。**提升层**：工作流（备份/恢复边界）/工具（账本清点）。触发词：sessions recover、row-bearing tables、runtime-ledger excluded、replay started effects、adopt another owner's workers、full backup restore。
## r1388C-1 · 迁移的唯一回退点是"升级前备份"：新库已是新 schema 产物，救不回旧版
- **来源**：Langflow《Upgrade Knowledge and Memory storage》（docs.langflow.org/knowledge-storage-upgrade，38,099 B，md5 `2f4264a4`，2026-12-17 r1388C 实拉；命中原句 `Langflow writes its own database file while the copy runs. That file is created after the 1.13 schema upgrade, so it cannot be used to return to 1.12`）。
- **★拷贝一开始就不可逆**：新版首次启动即把旧本地向量库拷进新库（**沿用盘上已有向量、不调用 embedding provider**，所以不产生重算成本）；但新版自己写的库文件是**升级后 schema 生成的**，不能拿来回旧版。
- **★备份要在首次启动新版之前做完、留到"验过"为止**：应用库 + 知识库目录（默认 `~/.langflow/knowledge_bases`，设了 `LANGFLOW_KNOWLEDGE_BASES_DIR` 就按该路径）一并备、放一处，**保留到逐库跑通一条用到它的 flow** 才可归档/删旧目录。
- **★外部向量服务不走这条线**：OpenSearch / pgvector 继续用原 provider，无需迁；托管服务退役（如 Chroma Cloud）**不自动重连**，必须显式迁。
- **判据**：升完才发现要退版、手上只有新版库 ⇒ 已不可逆；按"备份留在旁边"处理则随时可退。**提升层**：工作流（升级即改数据格式时的"备份—迁—验—再删旧"顺序与保留期）。
## r1388C-2 · 原地迁移的前置是硬条件：单进程、本地盘、≈4 倍余量、平台有对应 wheel
- **★单进程**：拷贝期间只允许一个 Langflow 进程，先停掉其他所有进程（含旧版 worker）。
- **★本地盘**：知识库目录必须在本地盘——共享/网络文件系统不合格，Docker Desktop 报 `fuse.grpcfuse` 的 bind mount 也不合格（先搬到本地命名卷）；VirtioFS（含 `fakeowner`）合格。
- **★留 ≈4 倍空间**：每个本地向量库按四倍预留；平台要能装 `sqlite-vec` wheel（如 Windows ARM64 + Python 3.14 装不了）。
- **★多主机共享同一批库 ⇒ 跳过自动迁移**：改 pgvector/OpenSearch，并在启动前把 `LANGFLOW_KNOWLEDGE_BASE_AUTO_MIGRATE` 设 false；`LANGFLOW_KB_DISK_RECONCILE_ENABLED`（默认 false）只在"目录有数据、库里没记录"的遗留目录上才开。
- **判据**：迁移跑到一半报空间/锁/挂载类型问题时，回查这四条前置，而不是加大超时。**提升层**：工具／工作流（迁移前置自检清单）。
## r1388C-3 · 已下沉 `references/knowledge-base.md` 同名小节（2026-12-19 r1441 批，为新增小节腾位）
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
## r1500C-2 · 多组件仓库要专设「静默漂移」检查：三处不报错却失真的地方各配一条对齐检查，且测不到必须判 undecidable 而不是"一致"（来源：同仓 `README.md`「Three checks for version drift」节，SHA `689cf299134e90685a263de9ad58092017d76c14`，2026-12-21 r1500C 实拉；逐串命中 `In three places a drift makes nothing fail, so each has its own check` / `A Skill's branch is skipped without raising an error` / `the result is not "drift" but undecidable, and the script exits 2` / `so that "could not measure" is never counted as "match"` / `does not rewrite anything` / `it reports only the places that name a future version`）
- **★漂移按"是否报错"筛，不按"是否重要"筛**：真正危险的是**改了但什么都不失败**的三类——① 组件清单/文档里的版本表与真实发布版不一致（表停在旧版）；② 技能分支依赖的字段与已发布版本的返回不一致（对方把 `metadata` 改成 `null`，分支**静默不触发**）；③ 散文里提到的版本与现存版本不一致（写着"某版本已存在"，其实还没发）。
- **★每类配一条专用检查，且要真起服务调用**：只比对静态文件不够，第 ② 类必须**真的启动 MCP server 并调一次**，比对"分支所依赖的字段"是否还在、类型是否变了。
- **★测不到 ≠ 一致**：网络/`npm view` 无响应时结果判为 **undecidable 并退出码 2**，独立于"有漂移（退出码 1）"，让"没法测"永远不会被算成"对得上"。
- **★顺序有依赖**：发布后先跑"生成/同步"把真源对齐，再跑"散文版本提及"检查；反序会把刚发布的版本报成"尚不存在的未来版本"（曾一次误报 7 条）。
- **★检查只报不改**：历史陈述（"2026-08-27 发布的 0.13.0"）当时是对的，不得重写；只报"提到了尚不存在的版本"。唯一真源（`stack.json`）由测量生成，README 表格是生成物、禁手改。
- **判重**：库内 `undecidable` 0、`不可测量` 0、`版本表格` 0；与 `wb-release-maintain` 既有"版本号纪律"重叠约 30%，增量在**三类静默漂移清单 + 真起服务探字段 + undecidable 三态退出码**。**提升层**：工具（三查脚本）/ 工作流（发布后顺序）。
- 触发词：silent drift、版本表漂移、契约探针、字段被改成 null、散文版本提及、undecidable 退出码 2、测不到不算一致、生成物禁手改。
## r1502C-3 · 大版本升级先换环境再换版本：身份密钥随数据同搬、原地升级会留下不兼容的可选依赖、先隔离实例试导入（来源：docs.langflow.org `release-notes`，1.14.x 版，6,308 字符，2026-12-21 r1502C 实拉；逐串命中 `An in-place package upgrade can retain incompatible optional providers` / `preserves the instance's database, encryption key, files, and knowledge storage` / `Keep backups taken before the first new-version startup` / `Install the new version in a new virtual environment` / `Python 3.10 support is discontinued` / `templates only support top-level fields` / `headers are no longer accepted` / `Create backup flow before updating`；与 r1388C-1/r1388C-2 分工：那两条管回退点与原地迁移的硬前置，本条管"选哪种升级方式 + 身份密钥必须同搬"）
- **★默认路径是新环境装新版本，不是原地升级**：官方明确**原地包升级会保留旧全量安装里不兼容的可选 provider**；正确做法是新虚拟环境/新容器装新版本，把 flows 导入测试，主安装保持可用。
- **★必须随数据同搬的四样：实例数据库、加密密钥、文件、知识库存储**。密钥不搬 → 数据还在但已存的凭据/密钥字段解不开，表现为"升级后全都要重配"。→ 判据：迁移清单里没有"密钥"这一行 = 迁完必返工。
- **★首次用新版本启动前先留备份**，否则回退点消失（r1388C-1 同轴，此处是它的操作前置）。
- **★隔离实例先跑通再动主实例**：桌面版可原地升级，但要隔离必须装到另一台机器再导入 flows；Docker 用独立容器并行跑；隔离实例里改过的 flow 要导回主实例，避免组件升级做两遍。
- **★组件升级前先自动建 flow 备份**（"Create backup flow before updating"），没有导出过的项目靠它兜底。
- **★升级前先读 breaking 段，别按旧口径写调用**：本例 1.14 的破坏性变更是——Python 3.10 停止支持（3.11–3.14，3.15 仅实验）；请求级全局变量从 `X-LANGFLOW-GLOBAL-VAR-*` 头改到 body `globals`，且**仅 sync 接受**，stream/background 带 globals 直接 422；含 Human Input 组件的 flow 不能再跑 sync/stream，必须 background；Parser 模板只支持顶层字段。→ 判据：**"升级后跑不通"先查这类请求形态与组件模式的收窄，而不是先怀疑环境**。
- → **提升层**：工作流（升级方式选择与迁移清单）／可复用 Skill（升级四查：新环境了吗、密钥同搬了吗、备份在哪、breaking 段读了吗）。触发词：new virtual environment upgrade、encryption key 迁移、in-place 保留不兼容 provider、隔离实例导入 flows、globals 仅 sync、Human Input 仅 background、Parser 顶层字段。
## r1511C-3 · "命令回 OK"不等于"已生效"：升级/发布后要独立核验在线版本与构建号，预期失败也要证明旧版仍在服务（来源：docs.openclaw.ai `concepts/qa-e2e-automation/extending-the-stack`，15,119 字符，2026-12-21 r1511C 实拉；逐串命中 `An update.run acknowledgement starts work; it does not prove the update activated` / `compares the live Gateway version and build ID with package/dist/build-info.json` / `An already-current run can pass without a new trial only when the selected build is already serving` / `must leave the previous build serving` / `missing or invalid evidence still fails verification`）
- **★受理回执 ≠ 生效**：`update.run` 的 ack 只说明"工作开始了"；必须跟 run ID、再比对**实际在线版本与构建号**和包内 `build-info.json`。判据：报告里写的是"在线版本＝X、构建号＝Y"，不是"已下发更新"。
- **★"本来就是最新"与"刚升成功"要分开判**：只有所选构建本来就在服务时，才允许不跑新 trial 直接判过；否则必须看到新 trial。
- **★故意失败也要验证**：预演（preparation）与回滚（rollback）两类预期结果，必须保持**旧版本继续服务**——把"没升上去"当成通过，前提是旧版确实还在跑。
- **★证据缺失/无效就算失败**，不因命令退出码为 0 放行；读不到在线版本等于未验证。
- **提升层**：工作流（发布后核验）／工具（版本与构建号比对）。触发词：发布核验、update 回执、build-info、在线版本、回滚验证、old build still serving。
## r1572B-4 · 换"谁负责更新"之前，先钉住 profile 与版本（来源：docs.openclaw.ai `platforms/mac/switch-to-npm`，685 词，2026-12-24 r1572B 一手实拉）→ 全文见 `references/knowledge-base.md` §r1572B-4。要点：每个终端先 `export OPENCLAW_PROFILE`（否则可能选中"装 App 时"的 profile）；卸 LaunchAgent 会丢它独有的环境，先搬进配置/`.env`；`gateway status --deep --require-rpc` 读出当前版本并**装同一版本**，读不出就停手；`<state>/git-install` 不搬走则 `gateway install` 会把服务挂回 App 发布目录、`update` 直接拒（`Managed by OpenClaw.app`）。**提升层**：工作流（更新通道接管）／可复用 Skill（换管理者先对齐版本与 profile）。触发词：OPENCLAW_PROFILE、LaunchAgent 丢环境、装同版本、git-install。
## r1573B-2 · 卡住的更新先解租约（"已在运行"多半是残留 updater 持锁），回退要"备份 + 对应构建"成对留（全文见 `references/knowledge-base.md` §r1573B-2，本行仅留路径）
## §r1574C-3 · 恢复选档三序：先规范化路径、再按元数据筛、最后才哈希；守卫检查不许每次全量复制（来源：docs.openclaw.ai `releases/2026.11.8`，7,687 词，2026-12-24 r1574C 一手实拉；逐串命中 `selecting the wrong archive on POSIX systems when the archive path contains a symlinked directory followed by ..` / `hashing unrelated or incomplete retained recovery captures before rejecting them, saving disk I/O on large databases` / `avoiding 12 redundant full-database copies and main-thread pauses per update` / `extending the timeout to 20 minutes, during which a managed Gateway may stay stopped`；全文见 `references/knowledge-base.md` §r1574C-3，本行仅留路由）
- 要点：① 归档路径先 **realpath 规范化再比较**——符号链接目录后跟 `..` 会解析到别处，选错归档；② 候选**先按元数据筛掉不相关/不完整的，再算哈希**（大库上省大量 IO），但最终选中的那个必须完整校验；③ 守卫/体检类检查**不许每次整库复制**（一次更新里 12 次全量拷贝 + 主线程停顿），改成只读快照或增量；④ 慢存储上的超时预算要按"**期间服务可能一直停着**"来给，而不是按正常 I/O 估。**提升层**：工具（路径规范化与筛选顺序）／工作流（恢复与体检成本）。触发词：symlink 加 ..、选错归档、先筛后哈希、守卫全量复制、停服窗口超时。
## §r1575B-4 · 换包前先查"谁占着要改的库"：迁移会被阻塞就停手并点名 PID（来源：docs.openclaw.ai `releases/2026.11.13`，14,006 词，2026-12-24 r1575B 一手实拉；逐串命中 `Stops openclaw update before replacing the package when an unmanaged running Gateway would block a required database migration` / `showing the pending schema changes and Gateway PID so you can stop it first`；全文见 `references/knowledge-base.md` §r1575B-4，本行仅留路由）
- 要点：① 升级含 schema 迁移时，**先探有没有未受管进程占着那个库**；② 会阻塞就在**替换包之前停手**，并报出待执行变更与占用 PID，让人先停；③ 不能"先换包再看能不能迁"——换完迁不动，回退面更大。判据：升级前问"这次迁移谁会让路"。**提升层**：工作流（升级前置探测）／工具（占用者识别）。触发词：迁移前探占用、unmanaged Gateway、停手点名 PID。
## §r1575C-2 · 换进程先交还状态句柄；启动先结算未完成升级计划（全文见 `references/knowledge-base.md` §r1575C-2，本行仅留路由）
- 要点（来源：docs.openclaw.ai `releases/2026.11.12`，4,413 词，2026-12-24 r1575C 一手实拉；逐串命中 `releasing database custody before starting the replacement process` / `settling pending upgrade plans before loading config` / `If an interrupted upgrade plan is invalid or unreadable, Gateway startup refuses to proceed and preserves the plan file for recovery`）：更新/重启换进程前的动作顺序固定为「**先交还 SQLite 状态句柄，再起新进程**」，带着句柄启动替换进程会互相锁死；启动顺序固定为「**先结算未完成的升级计划，再加载配置**」——否则读到旧元数据或跳过恢复；计划文件非法/不可读时**拒绝启动并保留计划文件**，不许"跳过继续跑"。判据：任何"换进程"与"读配置"的动作，前面都必须有一个"先清未结算事务"的步骤。**提升层：工作流（启动与交接时序）**。
## §r1576A-2 · 升级失败回滚要保住"已迁走的数据"与"原文件可再导入"（全文见 `references/knowledge-base.md` §r1576A-2，本行仅留路由）
- 要点（来源：docs.openclaw.ai `releases/2026.12.19`，11,782 词，2026-12-24 r1576A 一手实拉；逐串命中 `Keeps existing chats available after a failed update rolls back, even if OpenClaw had already started moving them to the new database` / `OpenClaw keeps the original chat files available for another import if you restart or retry the update`）：回滚的目标不是"回到旧版本"，而是"**旧数据仍可读、且原文件还在，能再导一次**"。半迁移状态最常见的事故是：新库写了一半、旧索引已删，回滚后两边都不完整。判据：迁移类升级先保证「原文件只读副本」在回滚窗口内不删；回滚验收要能打开升级前的历史，而不是只看进程起来了。**提升层：工作流（升级/回滚时序）**。
## §r1576C-2 · 预演 exit 0 也可能"不可升级"：必须读结构化失败清单（全文见 `references/knowledge-base.md` §r1576C-2，本行仅留路由）
- 要点（来源：docs.openclaw.ai `releases/2026.12.17`，10,396 词，2026-12-24 r1576C 一手实拉；逐串命中 `Lists database compatibility problems and invalid or unreadable settings in the JSON failure list when they would block an update. A preview can still exit successfully, so check that list in your automation` / `Inspect failures in openclaw update --dry-run --json for database-schema-preflight , invalid-config and config-read-failed`）：`--dry-run` 成功退出只说明"预演跑完了"，不说明"能升"。判据：自动化里必须解析 JSON 的 failures 数组，按三类硬失败分别处理——**库结构预检**（不可逆的 schema 迁移）、**配置非法**（读不懂的字段）、**配置读不出**（权限/IO）；只有清单为空才算可升。**提升层：输出校验（预演判据）／工作流（升级门禁）**。
## §r1577A-3 · 步骤成功不等于已激活：维护动作跑完只证明"做过了"（全文见 `references/knowledge-base.md` §r1577A-3，本行仅留路由）
- 要点（来源：docs.openclaw.ai `releases/2026.12.16`，8,511 词，2026-12-24 r1577A 一手实拉；逐串命中 `A successful plugin maintenance step alone does not establish activation` / `The summary may be omitted if the report exceeds its size limit` / `Rerunning the Linux npm installer now switches a running managed Gateway to the newer release when that release supports staging. Stopped Gateways stay stopped until you start them` / `The installer verifies the running build`）：安装/构建/校验任一步成功，都只说明那一步做完了。判据——**① 激活是独立状态**，必须单独验证运行中的构建（读版本/健康检查），不能由前置步骤的成功推断；**② 报告可能因为超长被省略**，摘要缺失不是"全都好"，缺证据就按未验证处理；**③ 装完不等于在跑**——已停止的服务保持停止，要显式启动。**提升层：输出校验（激活证据）／工作流（升级收尾）**。
## §r1577C-1 · 清理旧版本前先查"谁还指着它"，而新保护要重启后才生效（全文见 `references/knowledge-base.md` §r1577C-1，本行仅留路由）
- 要点（来源：docs.openclaw.ai `releases/2026.12.14`，313,330 B / 2,877 词，2026-12-24 r1577C 一手实拉；逐串命中 `Keeps update cleanup from deleting a release that a node host, its supervisor, or a terminal session still uses` / `Restart older processes on the updated release to get this protection`）：旧版本目录不是"升级完就是垃圾"。判据——**① 删除前枚举占用者**（节点宿主、监督进程、仍开着的终端会话）任一在用即保留；**② 保护机制自身也要激活**：旧进程跑的是旧代码，重启到新版之前那条保护根本不存在，所以"已升级"不等于"清理安全"；**③ 收尾顺序是先重启占用者、再清旧版**。**提升层：工作流（升级收尾顺序）／工具（占用者枚举）**。
## r1578A-1 · 升级/重装的结局是四态机，「不确定」不是失败、取消也不是原子回滚（全文见 `references/knowledge-base.md` §r1578A-1，本行仅留路由）
## r1579A-1 · 恢复/回滚时“库+它的诊断日志”必须成对搬，顺序固定为 停服务→快照→导出新诊断→恢复旧备份（全文见 `references/knowledge-base.md` §r1579A-1，本行仅留路由）
- 要点（来源：docs.openclaw.ai `releases/2026.12.18`，46,131 词，2026-12-24 r1579A 一手实拉；逐串命中 `keep the database and its matching private log directory together` / `export newer diagnostics and restore your pre-upgrade backup to a fresh location` / `A crash can lose recent diagnostics even after a turn finishes` / `Keep a pre-upgrade backup because older versions cannot read these logs`）：诊断日志拆成独立文件后，"库"不再是一个文件而是一个**集合**（库 + 匹配的私有日志目录）。判据——**① 成对搬**：只搬库，恢复后当轮诊断读不到；只搬日志，日志会挂到别的库上；**② 顺序固定**：停服务 → 取当前快照 → 导出更新的诊断 → 把升级前备份恢复到**新位置**，顺序反了就是拿新日志配旧库；**③ 日志不是事后可补的**——崩溃会丢最近诊断，即使那一轮已经跑完，所以升级前必须先留备份；**④ 老版本读不了新格式日志**，回滚前先把新诊断导出留存。反例：升级后把 state 目录整体覆盖回去，库回来了、日志与新库对不上。**提升层：工作流（备份/回滚配对与顺序）／工具（诊断目录定位）**。触发词：成对备份、库与日志、回滚顺序、升级前备份、诊断丢失。
## r1579C-5 · 代码降级不会回退 `doctor --fix` 改过的配置：版本与配置要分别回滚（全文见 `references/knowledge-base.md` §r1579C-5，本行仅留路由）
- 要点（来源：docs.openclaw.ai `releases/2026.12.9`，12,255 词，2026-12-24 r1579C 一手实拉；逐串命中 `configuration changes are not reversed automatically by a code downgrade`）：--fix 类工具会**就地改配置、迁移数据**；把代码降级后，配置仍是新格式，二者不配套就会出“程序在跑、行为不对”。判据——**① 回滚清单分三层**：代码 / 数据 / 配置，各有版本与回滚步骤；**② 回滚前先导出配置 diff**，否则无法分辨哪些字段是 --fix 改的；**③ “程序起来了但行为不对”先查配置版本**，不要继续降级；**④ 升级前留一份配置快照**，与数据快照同批。反例：降级后旧版读到新配置字段，静默用默认值覆盖用户设置。**提升层：工作流（回滚分层）／工具（配置快照）**。触发词：doctor --fix、配置不回退、三层回滚、配置快照。
## r1584A-2 · 重装/更新不许动用户的本地分支与未推送提交：用 detached checkout 取远端 commit（来源：docs.openclaw.ai/releases/2026.12.8（Updates and Maintenance 段，Git 重装与 marker 校验两条）；逐串命中 `resetting the local branch`／`unpushed commits`／`.openclaw-launcher`；全文见 references/knowledge-base.md §r1584A-2，本行仅留路由）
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
