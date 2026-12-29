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
## r1200C-1 · 升级检查六状态：只有 SAFE 能自动写，CUSTOMIZED/RETIR（全文见 references/knowledge-base.md）
## r1200C-3 · 归档是"下线"不是"删除"：保留状态、切断接入、恢复要重新发布（全文见 references/knowledge-base.md）
## r1215A-3 · 升级先按“影响级别 + 运行量”排序，再按发现顺序修（全文见 references/knowledge-base.md）
## r1215C-1 · 无导入器的平台迁移：先盘点成资产表→按“关键度”而非复杂度选第一个→同输入（全文见 references/knowledge-base.md）
## r1215C-3 · 迁移前先盘“画布外依赖”：连接与凭据不随平台走，新建自动化专用账号、旧（全文见 references/knowledge-base.md）
## r1216A-1 · 环境不是“多开一个实例”，是三层各堵一个洞：构建隔离 / 变更留痕 /（全文见 references/knowledge-base.md）
## r1216C-2 · API 契约冻结要进发布门：三模式各自能收什么、未知适配器 422（全文见 references/knowledge-base.md）
## 学习轮沉淀区（本段）（全文见 references/knowledge-base.md）
## r1217C-1 · （全文已下沉 references/knowledge-base.md 同名小节，2026-12-21 r1502C 正文预算下沉）
## r1218A-3 · 计划内重写按终态收敛：过渡期可断，但断点必须声明、可逆、完成时全量验证（全文见 references/knowledge-base.md）
## r1221C-3 · Agent 生命周期七阶段：每阶段有门，退役要写进计划（全文见 references/knowledge-base.md）
## r1222B-1 · 状态升级不是换包：数据库契约、双向版本门、备份可验、恢复不在原地（全文见 references/knowledge-base.md）
## r1225C-3 · （全文已下沉 references/knowledge-base.md 同名小节，2026-12-21 r1502C 正文预算下沉）
## r1229B-3 · 备份与迁移副本是秘密的第二份拷贝：capture 目录默认排除（全文见 references/knowledge-base.md）
## r1241A-1 · 复核要有基线：同一缺陷不重复报、已知缺陷不阻塞、下轮只读变更单元（全文见 references/knowledge-base.md）
## r1247A-1 · API 进 GA 就冻结契约：三种调用模式各有一套产出物，非法组合必须（全文见 references/knowledge-base.md）
## r1247C-3 · 技能分发要认“唯一通道”：插件装带命名空间前缀、与手动复制不可并存（全文见 references/knowledge-base.md）
## r1263C-1 · 版本回退是"不支持"操作：降级会把整个物理库阻塞为只读（全文见 references/knowledge-base.md）
## r1264C-2 · 证据迁移先干跑：预览只报字节与关联数、不发布任何东西（全文见 references/knowledge-base.md）
## r1265C-3 · 冷清单不等于已加载；安装写盘不等于运行成功——修完 Reload，不要重装（全文见 references/knowledge-base.md）
## r1270C-1 · 自动化上线四步闸：生成 → 真跑一次 → 确认 → 启用（全文见 references/knowledge-base.md）
## r1272C-3 · 契约变更用“生成客户端”做破坏性门禁；退役要一次做完（全文见 references/knowledge-base.md）
## r1280B-1 · 把"只联网到这几个出口"写成测试守门，而不是文档承诺（全文见 references/knowledge-base.md）
## r1283A-2 · 发布验收要验"用户真正装上的那个包"：包验收与源码 CI 分离（全文见 references/knowledge-base.md）
## r1284A-2 · 改动验收三件同报：主任务、副作用、旧能力回归；环境先与真实实现对拍（全文见 references/knowledge-base.md）
## r1286A-2 · 提交前闸门靠「技能名」挂载，不是靠提醒自己（全文见 references/knowledge-base.md）
## r1286C-2 · 插件出包的四步只保证「三处一致」，元数据必须是常规 UTF-8 文件，坏（全文见 references/knowledge-base.md）
## r1287B-1 · 发布是「先挂起后放行」：过不了检查就不进任何可见面（全文见 references/knowledge-base.md）
## r1289B-2 · 调度相位从"钟面对齐"改成"发布时刻锚定"，且升级即改（全文见 references/knowledge-base.md）
## r1291C-1 · 跨环境提升是一道"可审的闸"：秘密不进仓库、缺失先列 Blockers（全文见 references/knowledge-base.md）
## r1292C-1 · 发布闸门的三个真话：收据≠通过、dry-run 不校验注册表、scope（全文见 references/knowledge-base.md）
## r1302C-2 · 会话代际迁移四律：旧代不改名不删、相邻迁移各管一步、读开不发布（全文见 references/knowledge-base.md）
## r1307B-3 · 变更激活默认只读 plan：留档原始字节与哈希，回滚先全量校验再动手（全文见 references/knowledge-base.md）
## r1323C-3 · 回执两时间不同义：scheduledAt 按投递类型分叉（全文见 references/knowledge-base.md）
## r1326C-3 · 归档清理要可观测、恢复要诚实：revision + 四态（全文见 references/knowledge-base.md）
## r1328C-2 · 版本兼容=“还能解码”，不等于“已经迁移”（全文见 references/knowledge-base.md）
## r1329C-2 · 握手兼容只由 major 判生死：minor 只做加法，裁决对连接固定（全文见 references/knowledge-base.md）
## r1337C-1 · 安装前先声明"预期装成什么"、装完按它核对（全文见 references/knowledge-base.md）
## r1337C-4 · 更新是"先卸旧（旧代码必须先停）→ 装新 → 失败按原 spec 装回（全文见 references/knowledge-base.md）
## r1348C-5 · "恢复"只搬行表、不搬运行账本：部分账本会重放已开始的效果、收养别人的（全文见 references/knowledge-base.md）
## r1388C-1 · 迁移的唯一回退点是"升级前备份"：新库已是新 schema 产物（全文见 references/knowledge-base.md）
## r1388C-2 · 原地迁移的前置是硬条件：单进程、本地盘、≈4 倍余量、平台有对应（全文见 references/knowledge-base.md）
## r1388C-3 · 已下沉 `references/knowledge-base.md` 同名小节（2026-12-19 r1441 批，为新增小节腾位）
## r1416A-1 · 发布绑三段身份：候选／资格／准入分开，有发布权不等于能补测（全文见 references/knowledge-base.md）
## r1439A-4 · 归档≠能力保留：端点通过≠谱系连续，必须逐次交接门禁（全文见 references/knowledge-base.md）
## r1441C-3 · 可靠性来自"更少的表面 + 更硬的约束"：能力清单要标已实现/计划中/未建（全文见 references/knowledge-base.md）
## r1500C-2 · 多组件仓库要专设「静默漂移」检查：三处不报错却失真的地方各配一条对齐检查（全文见 references/knowledge-base.md）
## r1502C-3 · 大版本升级先换环境再换版本：身份密钥随数据同搬（全文见 references/knowledge-base.md）
## r1511C-3 · "命令回 OK"不等于"已生效"：升级/发布后要独立核验在线版本与构建号（全文见 references/knowledge-base.md）
## r1572B-4 · 换"谁负责更新"之前，先钉住 profile 与版本（来源：docs.openclaw.ai `platforms/mac/switch-to-npm`，685 词，2026-12-24 r1572B 一手实拉）→ 全文见 `references/knowledge-base.md` §r1572B-4。要点：每个终端先 `export OPENCLAW_PROFILE`（否则可能选中"装 App 时"的 profile）；卸 LaunchAgent 会丢它独有的环境，先搬进配置/`.env`；`gateway status --deep --require-rpc` 读出当前版本并**装同一版本**，读不出就停手；`<state>/git-install` 不搬走则 `gateway install` 会把服务挂回 App 发布目录、`update` 直接拒（`Managed by OpenClaw.app`）。**提升层**：工作流（更新通道接管）／可复用 Skill（换管理者先对齐版本与 profile）。触发词：OPENCLAW_PROFILE、LaunchAgent 丢环境、装同版本、git-install。
## r1573B-2 · 卡住的更新先解租约（"已在运行"多半是残留 updater 持锁），回退要"备份 + 对应构建"成对留（全文见 `references/knowledge-base.md` §r1573B-2，本行仅留路径）
## §r1574C-3 · 恢复选档三序：先规范化路径、再按元数据筛、最后才哈希（全文见 references/knowledge-base.md）
## §r1575B-4 · 换包前先查"谁占着要改的库"：迁移会被阻塞就停手并点名 PID（全文见 references/knowledge-base.md）
## §r1575C-2 · 换进程先交还状态句柄；启动先结算未完成升级计划（全文见 references/knowledge-base.md）
## §r1576A-2 · 升级失败回滚要保住"已迁走的数据"与"原文件可再导入（全文见 references/knowledge-base.md）
## §r1576C-2 · 预演 exit 0 也可能"不可升级"：必须读结构化失败清单（全文见 references/knowledge-base.md）
## §r1577A-3 · 步骤成功不等于已激活：维护动作跑完只证明"做过了（全文见 references/knowledge-base.md）
## §r1577C-1 · 清理旧版本前先查"谁还指着它"，而新保护要重启后才生效（全文见 references/knowledge-base.md）
## r1578A-1 · 升级/重装的结局是四态机，「不确定」不是失败、取消也不是原子回滚（全文见 `references/knowledge-base.md` §r1578A-1，本行仅留路由）
## r1579A-1 · 恢复/回滚时“库+它的诊断日志”必须成对搬，顺序固定为（全文见 references/knowledge-base.md）
## r1579C-5 · 代码降级不会回退 `doctor --fix` 改过的配置（全文见 references/knowledge-base.md）
## r1584A-2 · 重装/更新不许动用户的本地分支与未推送提交：用 detached checkout 取远端 commit（来源：docs.openclaw.ai/releases/2026.12.8（Updates and Maintenance 段，Git 重装与 marker 校验两条）；逐串命中 `resetting the local branch`／`unpushed commits`／`.openclaw-launcher`；全文见 references/knowledge-base.md §r1584A-2，本行仅留路由）
## r1585C-5 · 发布目标不得被工作区可写配置重定向：目标地址属于发布方，不属于仓库（全文见 references/knowledge-base.md）
## r1618C-2 · 加列迁移要三段发布：schema-only→全 reader（全文见 references/knowledge-base.md）
