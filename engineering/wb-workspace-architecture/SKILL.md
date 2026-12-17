---
name: wb-workspace-architecture
description: >-
  把重复性知识工作设计成“文件夹即架构”的可解释工作区，或把已有目录重构成这种结构。用于做第二大脑、团队大脑、上下文地图、把访谈/研究/转录整理成知识包、把仓库或资料库梳理给 Agent 接手、判断一个流程该不该搭工作区、目录迁移前的引用审计与冷启动走查。触发词：ICM、工作区架构、文件夹即架构、第二大脑、团队大脑、上下文地图、知识包、重建目录、目录重构、walk test、冷启动走查、检查点、契约文件、工厂与产品分离、目录迁移、引用审计、大小写碰撞、复制验证再删除。
version: 1.16.0
agent_created: true
module: EI
modules: EI,TI
---

# wb-workspace-architecture（文件夹即架构）

**核心判断：当一件知识工作会重复、且每一步都有“停下来检查”的位置时，编排不必写成代码——编号目录表达顺序、层级表达上下文范围、纯 Markdown 表达状态，一个 Agent 按需读文件就能完成多 Agent 框架的活。**

来源：RinDig/icm-architect `SKILL.md` + `README.md`（MIT，2026-12-09 r1188A 本轮实拉，逐串命中 `folder structure is the agent architecture` / `numbered folders carry sequencing, hierarchy carries context scoping, plain markdown files carry state` / `Every step ends at a check` / `an agent with no memory must orient, act, and report status from the files alone`；方法论文 arXiv:2603.16021）。本条只取体系与判据，不搬其模板清单。

## 一、三原语与最小不变量

**任何工作区只由三样东西搭出来**：

- **Sequence**：编号目录，上一步 `output/` 是下一步输入。
- **Shelf**：同一形状文件的目录，每个文件从同一模板复制。
- **Catalog**：只指向下层、不装内容的小文件（入口 `AGENTS.md`、每步 `CONTEXT.md`、生成的索引）。

**四条硬不变量**（其余风格可依场景调整，但这四条破了就不是这个架构）：

1. **一个目录只做一件事，并在目录内自述用途**——结构本身就是文档。
2. **入口文件小且稳定，只路由不装内容**：根 `AGENTS.md` 回答“我在哪、东西在哪、做 X 去哪”，控制在一屏内；别处已有的 `CLAUDE.md`/`GEMINI.md` 只留一行指针，不复制第二份。
3. **每个工作目录有契约**：`CONTEXT.md` 必须写清 inputs（精确路径，分本轮输入与常驻参考）、process、outputs、check 四项；写不出 check 的步骤说明还没想清“什么算做完”。
4. **工厂与产品分离**：规则、口吻、schema、模板等每次运行都稳定的“工厂件”放 `_shared/`；每次运行新生成的草稿与产物放步骤 `output/`。二者对模型的要求相反——参考件约束，输入件被处理。

**判据**：`grep -rm1 '^# ' .` 能列出整棵树的第一标题；任一目录打开就能说出“这步读什么、写什么、怎么验”；同一事实只有一个家，其余是链接。目录数量按真实步骤长，不为想象中的步骤预建空壳。

## 二、检查点与按需装载

**每一步都以 check 收口，且检查结果落盘**：check 可以是人、脚本或小模型；非人检查在产物旁写 `check.md`，首行只能是 `pass` 或 `fail: <原因>`，fail 就地停住。停住不是失败，是防止错误在下一步被放大。

**只装这一步需要的东西**：一步只读自己的契约、参考件与输入，不读整个工作区；单步上下文目标 <8,000 tokens。**预防优于压缩**——结构把无关内容挡在外面，比事后摘要更便宜、更无损。

**判据**：① 任何一步的产物都应是人能打开、编辑、保存的纯文件；② 检查点必须能回答“错了在哪、为什么停”，只写“已检查”不算；③ 需要跨步共享的稳定知识放参考件，不靠每轮重复粘贴；④ 状态只从磁盘事实读——文件存在与否、`check.md` 的判定，不靠聊天记忆补。

## 三、选形态与“爬梯”边界

五种形态都是三原语的配方，可嵌套；每层保留自己的小目录，指下去就停：

- **Pipeline**：同一套步骤反复跑、每次交一个交付物。
- **Record library**：单位是会累积的记录（客户、人、会话），每条一行状态。
- **Knowledge bundle**：产品就是知识本身（某人怎么想、一个作品由哪些观点搭成），引用要逐条回源核对。
- **Context map**：主体是组织，用 `consumes:` / `produces:` 连接团队、流程与数据。
- **System map**：一棵后续 Agent 会修改的树，名词/动词分架，加影响索引，用带门的序列填充。

**爬梯判据（防过度结构化）**：聊天 → 一条保存下来的 prompt/skill → 文件夹 + 一个 Agent。**只有下一级已被真实重复验证、且上一级确实自动化不了时才往上爬**；一件事只做两次，搭工作区就是脚手架不是架构。整个任务若一条保存的 prompt 就能覆盖，直接说“不用搭”。

**它在哪里会输**：实时多 Agent 协作、高并发多用户服务、管线中途自动分支，确实需要框架代码；本方法只适合**顺序、有检查、可重复**的知识工作。判据：出现“边跑边改路线且无人检查”或“多人同时写同一状态”，换框架，不要硬套目录。

## 四、冷启动走查（walk test）与重构审计

**新搭或重构完，必须让一个“没有记忆”的 Agent 冷走一遍**，而不是由搭建者解释一遍：

1. 只读根入口 + 最多两次额外读取，能否回答“我在哪、当前任务去哪”？
2. 任一工作目录的契约，是否点名精确输入路径、做什么、输出什么、怎么检查？
3. 能否只凭磁盘现状（含 `check.md`）说出进度？
4. 是否有路由文件装了内容、同一事实存了两处、链接或输入路径解析不了？
5. 一个契约加它的输入，是否仍 <8,000 tokens？
6. 每条被故意打破的不变量，是否在最近的 `CONTEXT.md`/`AGENTS.md` 写明了原因？

**重构已有目录的顺序**：先盘点，不动手；再从“重复单位、工作从哪进哪出”反推隐藏形态；然后给每个文件分五类——**Catalog（身份与路由）/ Contract（步骤怎么工作）/ Factory（稳定参考）/ Product（本轮产物）/ Dead（陈旧、重复、被取代）**；Dead 只提议进 `_archive/`，不直接删。

**移动前先找引用**：工作区内链接、兄弟 `../` 路径、软链，以及工作区外的仓库、配置、定时任务、Agent 配置里硬编码的路径——树本身不会告诉你外部消费者，必须问所有者。有活引用的文件要么不动，要么在同一变更里把所有引用一起改。

**迁移三拍**：先确认已纳入版本控制或有备份；复制到新家并核对一致性（文件数与内容哈希，压缩格式比对解压后内容）；最后删原件，并在原引用处留链接。**Windows/macOS 上先查大小写折叠碰撞**：把 `context.md` 改名成 `CONTEXT.md` 可能静默覆盖，普通文件清单看不出来；所有命中都要在审批门前摆出来。

**判据**：走查失败时，修结构——移动或拆分文件，而不是在入口里多写解释。解释变多而结构没变，说明问题被藏起来了。

## 五、落地用法（本机）

- 给一个新流程搭工作区：先问五个问题（重复单位是什么、完整跑一遍在哪停、什么每次不变/什么每次新、什么算完成、还有谁要不用问就能找到），再选形态、搭最小结构、写契约、冷走查。
- 接手陌生目录：先出“目标树 + 迁移图（旧路径/新路径/角色/找到的引用）”，批准后才动；复制验证后再删。
- 做知识包：每条引用挂 `source`，用脚本或人工逐条回源；`keep-out.txt` 类排除词在生成时就要生效。
- 每次用完：把没人再编辑的步骤折叠、把永不失败的检查脚本化、把持续变长的契约拆开。

**提升层**：工作流（目录级编排与检查点）/ 可复用 Skill（第二大脑、知识包、目录重构）/ 工具（链接检查、索引生成、引用回源脚本）。触发词：ICM、folder structure as agent architecture、sequence/shelf/catalog、AGENTS.md 路由、CONTEXT.md 四段、check.md、factory vs product、8,000 tokens、walk test、five roles、case-fold collision、copy-verify-remove。

## r1236C-1 · 浅克隆边界是共享的：链接工作树跟着基库一起浅；修浅只能在维护窗口里做，且未修完不能撤边界

来源：docs.openclaw.ai `concepts/managed-worktrees` 27,442 词，2026-12-11 r1236C 本轮实拉；逐串命中 `Linked worktrees share the base's shallow boundary.` / `Do not run git fetch or git pull with --depth, --shallow-since, or --shallow-exclude in a managed base or its linked worktrees.` / `Git has no repository setting that prevents an explicit depth fetch, so an already-running agent can still make the shared clone shallow until an operator repairs it.` / `The shallow boundary is removed only after complete history arrives, with Git's shallow lock held for the maintenance operation.`

- **一个基库一套历史边界**：所有链接工作树共享基库的浅边界——基库被弄浅，所有工作树跟着浅，工作树里“历史不全”不是它自己的问题。
- **禁止在受管基库/工作树里带深度拉取**：不要用 `--depth`、`--shallow-since`、`--shallow-exclude`；要某个 ref 就整取，blob 过滤器照样生效。
- **Git 拦不住**：没有仓库级设置能阻止显式深度拉取，所以“已经跑起来的 agent”仍可能把共享克隆弄浅，只能靠人工修。
- **修浅是维护窗口操作**：整史拉取可能耗时数分钟并一直持有 checkout 生命周期租约，失败会留浅（含认证失败）；只有完整历史到齐、且持有 Git shallow 锁时，才移除浅边界；上游本身是浅的，原边界保持不变。
- **落地口径**：工作区“历史不全”先看基库边界，不要在工作树里反复 fetch 补历史；要修就停下来做一次整史维护，不要边跑边补。
- **提升层**：工具（clone/worktree 配置）/ 工作流（维护窗口与租约）。触发词：shallow boundary、linked worktree、--depth、checkout lifecycle lease。

## r1237A-2 · shell 沙箱默认继承全部环境变量（含密钥），且它对文件工具/网络工具/钩子/MCP 一律无效，默认还是 fail-open
- **原文事实**（Claude Code《Configure the sandboxed Bash tool》`https://code.claude.com/docs/en/sandboxing.md`，2026-12-11 r1237A 本轮实拉 15,406 词；逐串命中 `Environment variables | Inherited from Claude Code, including any secrets in its environment` / `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB` / `The sandbox covers shell commands only` / `command hooks, local MCP servers, plugin monitors, LSP servers, and helper commands such as your status line command and apiKeyHelper run with your full access` / `By default, when the platform doesn't support the sandbox or the dependency check at startup fails, Claude Code runs commands without sandboxing` / `sandbox.failIfUnavailable` / `Network | No direct route out. Connections go through a proxy on your machine ... which start empty`）
- **判据**：① **边界三问**——挡不挡文件、挡不挡网络、挡不挡环境变量。大多数“沙箱”只做前两项，环境继承这条缝会把 `ANTHROPIC_API_KEY`/云凭证直接递给被沙箱的子进程；要做的是子进程环境清洗（`CLAUDE_CODE_SUBPROCESS_ENV_SCRUB`）或干脆不把密钥放进父进程环境。② **覆盖错位**：只包 shell 的边界，对 Read/Write/WebFetch/hooks/MCP/LSP/状态栏脚本全量放行，所以“已开沙箱”不等于“整体受控”，整体隔离必须把进程本身放进容器或 VM。③ **默认方向是 fail-open**：平台不支持或依赖检查失败就退化为无沙箱执行，需要“安全门”语义时必须显式设 `failIfUnavailable`，否则一次依赖缺失就静默降级。④ 网络侧默认 allowlist 为空、无直连、只走本机代理；验证方法：`curl --noproxy '*' https://example.com` 应报 DNS 失败，`touch ~/sandbox-probe` 应报 `Operation not permitted`——**在 `!` 提示符里自己敲是测不出来的，那里通常不走沙箱**。

## r1238B-3 · 大仓作用域的三把闸：启动目录决定“能读什么/装什么规则/用哪份设置”，排除表是静态的，额外目录的加载规则还分两种

- **原文事实**（Claude Code《Set up Claude Code in a monorepo or large codebase》`https://code.claude.com/docs/en/large-codebases.md` 4,606 词，2026-12-11 r1238B 实拉；逐串命中 `Where you launch claude determines which files Claude can read and edit without an additional permission grant, which CLAUDE.md files load into context at startup, and which project settings apply` / `Project settings in .claude/settings.json aren't inherited from parent directories the way CLAUDE.md files are` / `The exclusion list is static, not a per-task switch` / `Arrays merge across scopes` / `a pattern that matches it doesn't skip it, whichever scope sets the pattern` / `Its directory patterns end with /**/* rather than /**` / `A Bash search such as grep -r or find over a directory that contains denied files includes them in its output` / `additionalDirectories setting` / `Never` / `Only with the environment variable below` / `All worktrees in a session share the same sparsePaths` / `Root-level files … are always checked out` / `the session's working directory is the worktree root, not the subdirectory you launched from`）
- **判据**：① **启动位置是作用域开关**：从仓库根启动=能读全部、只装根 CLAUDE.md、子目录文件按需加载；从子目录启动=只能读写该子树（除非再授权）、装该目录及父级 CLAUDE.md。多包任务从根起，单包任务从包目录起。② **设置不继承，规则会继承**：`.claude/settings.json` 不随父目录继承（子目录 settings 必须自包含），而 CLAUDE.md 会沿父链加载——两者别混为一谈。③ **排除表是静态配置不是任务开关**：`claudeMdExcludes` 用 glob 匹配**绝对路径**（相对式要写 `**/` 前缀），跨 scope 数组**合并**；按任务切换请换启动目录，不要改排除表。托管 CLAUDE.md 不被任何排除模式跳过。④ **deny 的粒度陷阱**：`Read(./**/dist/**/*)` 用 `/**/*` 才覆盖目录内文件而保留目录本身可 `ls`/`cd`；deny 只覆盖内置文件工具与可识别的 Bash 文件命令，`grep -r`/`find` 仍会把被拒文件出现在输出里。⑤ **两种“加目录”加载不同**：`additionalDirectories` 只给文件权限，**从不**加载 CLAUDE.md/rules/skills；`--add-dir` 会加载 skills，但要额外设 `CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD=1` 才加载 md。⑥ **worktree 的 sparse 语义**：`sparsePaths` 相对仓库根，根级**文件**总签出、根级**目录**不签出（要 `.claude` 就得显式列）；同会话所有 worktree 共用一份列表；worktree 创建后工作目录变成 worktree 根，子目录的 settings 不再生效，权限/hook 要复制到根 `.claude/settings.json`。

## r1243A-1 · 换工具前先做「动作级」能力覆盖审计：应用数不等于可用动作数（来源：Activepieces《Power Automate Migration Guide: Fixing Connector Gaps》2026-12-11 实拉全文 2,487 词；逐串命中 `You often mistake a high connector count for functional coverage` / `The distinction between missing apps and missing actions` / `Because legacy platforms often bind their connectors to specific API versions, functionality is lost when the vendor releases new features or deprecates old endpoints` / `verify that the source application supports outbound webhooks for the specific events being monitored` / `A mismatch in how two systems handle null values or nested JSON arrays will result in downstream data corruption`）

- **★清单粒度是「动作」不是「应用」**：集成菜单里有某个应用的 logo，不代表它有你要的那个动作——原文 `The distinction between missing apps and missing actions`，例子是连接器支持「新建记录」但没有「更新辖区归属」，季度组织调整时才炸。判据：迁移/换工具前，逐条流程拆到「触发器 + 每个动作」，再标原生 / 需自建 / 不支持；只数应用数等于自欺。
- **★API 版本钉死会制造看不见的缺口**：连接器绑在旧 API 版本上，供应商上新能力或下线旧端点后，连接器看不到新字段——原文 `functionality is lost when the vendor releases new features or deprecates old endpoints`。判据：审计时问「这个动作走哪个 API 版本」，版本落后就要按缺口算，不要按「有连接器」算。
- **★拉取式改推送式，先验源端有没有 webhook**：原文要求 `verify that the source application supports outbound webhooks for the specific events being monitored`；没有原生 webhook 就得加桥接服务或常驻监听，复杂度是迁移预算的一部分。判据：轮询迁移前先查事件级 webhook 支持，别默认「换个平台就能推」。
- **★数据搬运要对齐语义细节，不是只看字段名**：原文 `A mismatch in how two systems handle null values or nested JSON arrays will result in downstream data corruption`。判据：迁移前用真实样本跑「null / 空数组 / 嵌套数组」三类对照，差异写进映射表。
- **★阈值型静默失败比报错更危险**：附件 90 MB、消息 28 KB、表格 5 MB 这类上限被打穿时，平台可能报成功而目标端截断/拒收——原文称之为 silent failures where a workflow reports success despite the destination service truncating or rejecting the data。判据：把每个连接器的硬上限写进矩阵，并在迁移后做一次「超限样本」实测。
- **提升层**：工作流（迁移前的动作级审计与实测）/ 可复用 Skill（五列矩阵：流程·触发器·动作·目标态·风险）。

## r1252B-3 · 会话状态只能有一个持有者，客户端是投影不是副本（来源：docs.openclaw.ai `concepts/session-attachment.md` 14,018 字符，2026-12-12 r1252B 本轮实拉；逐串命中 `project that Gateway-owned state instead of keeping independent session copies` / `The Gateway owns session rows, transcript history, routing metadata, and active runs` / `Clients select a session key and read or update that same state through the Gateway protocol` / `A mobile node remains a peripheral connected to the Gateway; it does not become a second session owner` / `openclaw attach when you want a coding harness beside the session with a temporary, session-scoped MCP grant`）

- **★多端接续的前提是"状态单一持有者 + 客户端只投影"**：会话行、transcript、路由元数据、正在跑的 run 都归 Gateway；Control UI、移动端、CLI、coding harness 只是投影同一份状态，**不各自保存副本**。→ 判据：**一旦某个客户端私自存副本，多端就必然分叉**——"我在手机上看到的是旧版本"不是同步 bug，是架构选错。
- **★移动端永远是外围，不当第二持有者**：移动节点连回 Gateway，只做外围设备，不成为第二个 session owner。→ 判据：**"离线在手机上继续跑"这种设计，要么把执行留在 Gateway（回来取结果），要么明确承认它是独立会话**，别假装是同一个。
- **★在旁挂 harness 时授"临时、会话级"的工具权限**：需要 coding harness 陪跑时用 attach，给的是**session-scoped 的临时 MCP 授权**，会话结束即失效。→ 判据：**旁挂工具的权限要绑在会话上，而不是绑在账号上**；否则一次 attach 变成永久扩权。
- **★会话键由客户端选，状态由 Gateway 改写**：客户端只选 session key 并读写同一份状态，不能自己造本地的"第二份真相"。→ 判据：**跨端排查先核 session key 是否同一个**，键不同就是两个会话，不必再查同步。
- 与既有条分工：既有条管上下文在不同端之间的截断与注入；本条管**状态所有权与投影关系**（谁是唯一持有者、旁挂权限的生命周期），重叠约 35%，独有增量 >60%。
- 提升层：工作流（多端/多 harness 接续架构）/ 工具（attach 的会话级授权）。触发词：session attachment、投影不是副本、second owner、session key、session-scoped MCP grant、多端接续、旁挂 harness。

## r1269C-1 · 并行先分树：共享克隆只做维护源，任务目录不得建在克隆里；"已快照"必须能和"尝试过"分开看

来源：docs.openclaw.ai `concepts/managed-worktrees`（621,398 字节，2026-12-12 r1269C 本轮实拉）；逐串命中 `Managed worktrees give an agent task its own git branch and checkout without placing temporary directories inside the source repository` / `The shared clone is the maintenance-owned source for refreshes, Git objects, and templates` / `Do not create task worktrees inside a shared project clone` / `snapshots their tracked and non-ignored untracked contents before ordinary removal` / `Capacity eviction also preserves the checkout if its recovery snapshot cannot be completed` / `Omitting worktree or setting it to false does not opt out`

- **★并行单位是"任务一棵树"，不是"大家轮流改同一目录"**：每个任务拿独立分支 + 独立 checkout，临时目录不放源仓库里。→ 判据：**两个任务会同时写同一个仓库时，先分树再并行**；共用一个工作目录的"并行"只是在抢同一把锁，越并行越慢。
- **★共享克隆是维护源，不是工作区**：刷新、Git 对象、模板都由共享克隆提供，任务树从它派生。→ 判据：**共享克隆里出现任务留下的脚本、临时构建或产物，就说明架构被绕过了**——它一旦被写脏，所有任务树都跟着脏。
- **★别把任务树建在克隆内部**：任务目录放进共享克隆，会让"删树"和"删源"的边界消失；而且默认克隆不允许用 `worktree: false` 退回共用 checkout，**想隔离就得新开一棵树**，不是关掉开关。
- **★删除前先快照，并且必须区分"已快照"与"尝试快照"**：普通删除前快照"已跟踪 + 未被忽略的未跟踪"内容；快照失败降级为 `path=paused` 并记 `attemptedSnapshot=true` 与原因码（自适应直捕 / 非 subvolume 根 / 后端不可用 / 克隆失败 / 嵌套 subvolume 回退）；**容量驱逐遇到快照未完成则保留 checkout 不删**。→ 判据：**只有 `path=snapshot` 算有备份**；`path=paused` + `attemptedSnapshot=true` 一律按"没有备份"处理，不得继续删。
- 与既有条分工：`r1236C-1` 管浅边界共享与修浅窗口、`r1238B-3` 管 worktree 的 sparse 语义；本条管**任务级隔离的目录布局与删除前备份的判真**，重叠约 30%。
- **提升层**：工具（worktree/克隆布局与快照日志字段）／工作流（并行隔离 + 删除前备份）。触发词：managed worktree、shared clone、task worktree、snapshot before removal、attemptedSnapshot、path=paused。

## r1269C-2 · 临时文件根是"属性"不是"位置"：钉在工作区里、不随 cd 移动、落不下时宁可回退也不改权限

来源：同上页 `concepts/managed-worktrees`（2026-12-12 r1269C 本轮实拉）；逐串命中 `Agent shell commands receive TMPDIR , TMP , and TEMP pointing to the checkout's .openclaw/tmp/` / `Changing a command's working directory does not move its scratch root` / `This puts default temporary files on the workspace filesystem instead of a host /tmp tmpfs` / `When scratch creation fails with EACCES or EROFS , OpenClaw uses its private temporary directory` / `This fallback leaves workspace permissions unchanged and is outside the checkout's snapshots and workspace scratch cleanup` / `AF_UNIX path too long`

- **★scratch 根由环境变量钉死，不跟 cd 走**：命令拿到 `TMPDIR`/`TMP`/`TEMP` 指向 checkout 内的 `.openclaw/tmp/`，换工作目录不会换 scratch 根；本地原生 shell 与 CLI agent 同策。→ 判据：**临时文件一律写成 `$TMPDIR` 下的路径**（如 `mktemp -d "$TMPDIR/validation.XXXXXXXX"`），不要写相对路径或写死 `/tmp`。
- **★临时文件要落在工作区磁盘上，不落宿主 tmpfs**：默认临时文件放工作区文件系统，因为这些目录要参与快照与暂存清理；容器里没挂载时默认写容器私有 tmpfs，容器退休即释放。→ 判据：**"临时"不等于"不用管"**——放 tmpfs 的东西没有清理策略，也没有快照，容器一停全丢。
- **★创建失败才回退，且回退不许改权限**：`EACCES`/`EROFS` 时退回私有临时目录，**不改工作区权限**，并且该目录不在 checkout 快照与 scratch 清理范围内。→ 判据：回退日志要写明"未改权限 + 不参与清理"，否则下一次会把那里当备份、或者以为它会被自动收走。
- **★Unix socket 要短路径**：工作区嵌套太深会撞 `AF_UNIX path too long`；这类工具要么选短路径，要么显式覆盖临时变量并在命令结束时删掉——**显式覆盖不自动获得 scratch 保留**。
- **★程序自己选 `/tmp` 就绕开策略，平台也不按目录名清扫宿主临时项**：所以"清理"不能靠猜名字，只能靠工作区内的受管 scratch + 显式登记的路径。
- 与既有条分工：`r1237A-2` 管沙箱边界与 fail-open、`r1269C-1` 管任务树布局；本条管**临时目录的归属、回落与清不清得掉**，重叠 <25%。
- **提升层**：工具（TMPDIR/scratch 策略）／工作流（可清理、可快照的临时目录布局）。触发词：TMPDIR、scratch root、.openclaw/tmp、EACCES、EROFS、AF_UNIX path too long。

## r1274B-3 · 外来工具与导入产物的落位：自带副本不替换系统、第三方进独立子目录、密钥显式开关（来源：GitHub `NousResearch/hermes-agent`·`README.md`，SHA `0bb5282dcf5b0daa162a5d843782eb39e5da0499`，2026-12-12 r1274B 经 GitHub contents API 实拉；逐串命中 `it stages the verified Git for Windows archive in Hermes' tool store. It does not replace your system Git` / `user-created skills → ~/.hermes/skills/openclaw-imports/` / `allowlisted secrets ... only with --migrate-secrets` / `--dry-run preview what would be migrated`；全库 `tool store` 0、`openclaw-imports` 0、`migrate-secrets` 0、`不替换系统` 0）

- **★安装器要自带依赖，不覆盖系统副本**：缺 Git 时把它 stage 在 `Hermes' tool store`，并明说 `It does not replace your system Git`。→ 判据：**系统工具是别人的契约**（别的程序按旧版本写的），安装器只该在自己的目录里放一份受控副本；覆盖系统副本是把“我的依赖”变成“所有人的依赖”。
- **★导入产物进独立子目录，不与自有资产混层**：`~/.hermes/skills/openclaw-imports/`。→ 判据：**导入即分类**——独立命名空间让“整体回滚/重新导入/只读审阅”都变成一次目录操作，而不是逐条挑。
- **★密钥迁移默认关闭、显式开关加白名单**：`allowlisted secrets ... only with --migrate-secrets`。→ 判据：**迁移默认只搬结构与内容，不搬凭据**；要搬就点名白名单（原文只列 5 类），不做“全搬”。
- **★迁移先预览**：`--dry-run preview what would be migrated`。→ 判据：**先看清单再动手**；导入是覆盖式风险操作，预览是唯一低成本的后悔药。
- **与既有条分工**：`wb-workspace-architecture` 已有三层配置面与目录约定；本条管**依赖副本落位、导入命名空间、密钥迁移开关**，重叠约 30%，独有增量 >65%。
- **提升层**：工具（安装/迁移落位）／工作流（先预览后导入）／可复用 Skill（迁移四答：自带还是覆盖、放哪个命名空间、密钥搬不搬、预览了吗）。
- **触发词**：tool store、does not replace your system Git、openclaw-imports、migrate-secrets、dry-run 预览、导入即分类。


## r1276A-1 · 工作区状态拆成「事实图 + 探索图」两张：程序算去重与包含、agent 只交原始观测，靠锚点算覆盖（来源：GitHub `BaaRai/ARTEX`·`README.md`，SHA `24d499c575526e23939e5c47afabca907a2bebb1`，2026-12-12 r1276A 经 GitHub contents API 实拉；逐串命中 `one for what you know about the target, one for how the test is progressing` / `Parent-child relationships and deduplication keys are computed by the program; agents only submit raw observations` / `goal / intent / fact / finding / hint` / `spawns / derived_from / yields / proves` / `exploration_anchors(node_id, asset_id)` ties intents, facts and findings to concrete assets` / `This also powers asset test coverage`）
- **两张表各管一件事**：资产图是跨任务共享的**事实源**（`root_domain / subdomain / ip / service / app / endpoint`），父子关系与**去重键由程序算**，agent 只交原始观测；探索图是每任务的血缘链（`goal / intent / fact / finding / hint`，边为 `spawns / derived_from / yields / proves`）。
- **锚点把两图接起来才算覆盖**：`exploration_anchors(node_id, asset_id)` 记录「哪条 intent 碰过哪个资产」，覆盖度 = 有锚点的资产 ÷ 在范围资产；只看「做了多少步」永远算不出漏了什么。
- **落地**：长任务台账拆「事实表 + 轨迹表」——事实表只收原子观测（对象、属性、证据 id），去重与归类交给脚本；轨迹表记 intent→fact→finding 的派生边；两边用同一对象 id 做锚点，交付前先跑覆盖清单。
- **提升层**：工作流（状态分层）/ 可复用 Skill（台账两表 + 锚点覆盖）。
- **触发词**：事实图、探索图、anchors、asset coverage、只交原始观测、去重键程序算、覆盖分母。


## r1278A-3 · 工作目录三分与「带起止标记的忽略段」：共享工件入库、报告默认本地、截图缓存一律忽略（来源：GitHub `pbakaus/impeccable`·`README.md`，SHA `a7227e8cf1af591264f72b9827f60529bf8a17e2`，2026-12-12 r1278A 经 GitHub contents API 实拉；逐串命中 `Shared artifacts stay tracked: config.json, live/config.json, design.json, surfaces/*.md, critique/ignore.md.` / `Critique reports stay local unless reports.commit is true.` / `The rest is screenshots, caches, and runtime state.` / `# impeccable-ignore-start` / `# impeccable-ignore-end` / `A .gitignore can't untrack a file git already tracks; if you committed one earlier, run git rm --cached <path>.`）
- **三类分家**：①配置与规格类共享工件随仓库走（他人拿到就能复现同一套设置）；②报告默认留本地，要入库必须显式开关；③截图、缓存、运行时状态一律忽略。
- **忽略段用起止标记包住**：`*-ignore-start` / `*-ignore-end` 之间只放本工具的条目，重复注入幂等，也不会把用户自己的规则卷进去。
- **忽略对已跟踪文件无效**：早先提交过的得先 `git rm --cached`，并在同一提交里把忽略段加好，否则别人本地继续是脏的。
- **落地**：新建工作区先列三张清单（入库 / 开关后入库 / 忽略），忽略段带标记；交付前跑一次 `git status --porcelain`，出现截图或报告路径就是分类错了。
- **提升层**：工作流（目录与版本控制治理）/ 可复用 Skill（三张清单）。
- **触发词**：共享工件入库、报告默认本地、ignore 起止标记、git rm --cached、运行时状态忽略。

## r1280A-1 · 单写者准入：写权限由多方合取、路径/心跳/超时不构成授权、先作废旧版再改状态（来源：OpenClaw 官方《Writer admission authority》`https://docs.openclaw.ai/architecture/writer-admission-authority`，49,071 字符清洗正文，2026-12-13 r1280A 实拉；逐串命中 `Admission composes these owners; none alone authorizes a write` / `A pathname, heartbeat or expiry alone grants nothing` / `unknown outcome never reopens authority on timeout` / `Synchronously invalidate the old revision/status before changing authoritative state or granting the native effect that changes it` / `complete writer inventory: all paths that change a consumed fact must invalidate first` / `This is not a durable capability or permission to use a prior answer after an await`）

- **★一次写要多方合取，单方"我有权限"不算**：`Admission composes these owners; none alone authorizes a write`。→ 判据：落盘至少要同时成立三件事——**这条事实归谁管 + 变更边界在哪 + 目标身份/代际对得上**；任何一张"授权单据"单独拿出来都不够。
- **★路径、心跳、过期时间都不构成授权**：`A pathname, heartbeat or expiry alone grants nothing`。→ 判据：**能写某个路径 ≠ 被授权写**；租约还活着、进程还心跳，都只说明"它没死"，不说明"它可以改"。
- **★超时/不确定不得恢复授权**：`unknown outcome never reopens authority on timeout`。→ 判据：写入超时、断连、回执丢失一律按**结果未知**处理——先读真实状态确认到底写没写，再决定是否重放；不能因为"没等到回包"就再写一次（这就是双写与脏数据的来源）。
- **★发布顺序强制：先作废旧版，再改状态**：`Synchronously invalidate the old revision/status before changing authoritative state`；完整的写清单要求**所有会改动该事实的路径都先作废**（`all paths that change a consumed fact must invalidate first`）。→ 判据：多 Agent/多进程写同一批文件时，顺序是"旧版本标记失效 → 写新内容 → 广播新版本就绪"；反过来会让读者拿着过期事实继续决策。
- **与既有条分工**：`r1269B-1` 管任务树并行与共享克隆、`r1278A-3` 管工作目录三分；本条管**谁能写、按什么顺序写、写不确定时怎么办**，重叠 <30%。
- **提升层**：工作流（多 Agent/多进程并发写治理）／可复用 Skill（写入三问：谁授权、旧版作废了吗、超时算不算数）。触发词：writer admission、single writer、invalidate before mutation、unknown outcome、pathname/heartbeat/expiry grants nothing、writer inventory。

## r1280C-2 · 写边界由挂载点与文件描述符决定，不由路径字符串决定：根只读 + 单点可写 + 临时区进内存，项目内误删另靠 git（来源：WaytoAGI《从零设计 Agent Sandbox：Linux Mount 与 Namespace 原理》`https://www.waytoagi.com/kb/ai-agents/agent-sandbox-linux-basics`，2026-12-10 22:15 发布、2026-12-13 r1280C 实拉 244,765 字符；逐串命中 `--ro-bind / /` / `--tmpfs /tmp` / `--unshare-net` / `门上贴着 readOnly: true` / `只连通你当前正在开发的项目文件夹` / `哪怕脚本先 cd 进目录再用相对路径写入，只要拿着这个句柄去操作，内核一查标签就照样拦截` / `项目内部主要靠 git 兜底，或者只在查代码时把门 2 也锁成只读`）

- **★交给 bash 子进程后，应用层路径校验不再是边界**：原文说得很直白——单文件工具还能在代码里校验路径，但**控制权一旦交给 `bash`/`sh` 子进程，脚本里可以跑任何二进制甚至软链接，应用层根本拦不住**。→ 判据：**"我不许它写到 D 盘"这种规则只能靠挂载实现**；只写正则/前缀白名单的路径检查，是给单文件工具用的，不是沙箱。
- **★权限跟着 fd 走，不跟着字符串走**：同一个目录可以经两扇门进入——只读门（`--ro-bind / /`，`readOnly: true`）与可写门（只连当前项目目录）；内核在**句柄**上记录"这个编号来自哪扇门"，所以**先 `cd` 再用相对路径写照样被拦**。→ 判据：自查沙箱时不要问"路径对不对"，要问"这个可写句柄是从哪扇门拿到的"；`cd` 换目录不等于换权限。
- **★三件套的最小可用组合**：`--ro-bind / /`（根只读，借用宿主 Python/Node/Git 但不复制字节）＋ `--tmpfs /tmp`（临时区在内存，不落盘、宿主看不见、进程退出即回收）＋ `--unshare-net`（默认断网）。→ 判据：**做执行型沙箱先抄这三条**，再按需开网络；临时区放宿主 `/tmp` 会让脚本读到别的程序的临时文件，甚至把盘写爆。
- **★可写门之内，沙箱管不了误删**：项目目录既然可写，`rm -rf ./*` 就是合法的。原文给的取舍是——**项目内部靠 git 兜底，或只在"查代码"场景把门 2 也锁成只读**；要连项目被误删都能一键还原，就得上 **COW/OverlayFS 或云 VM**，代价是架构与生命周期管理重得多。→ 判据：**"沙箱"承诺的是"出不了这个目录"，不是"目录里不会丢东西"**；给 AI 派活前先确认项目已在 git 里、或本轮只需读。
- **与既有条分工**：`r820A` 管容器 tmpfs 上限与 container-only 报错、`r1280A-1` 管谁能写；本条管**写边界的技术实现与"目录内误删"的兜底归属**，重叠约 35%。
- **提升层**：工作流（执行边界与回滚策略）／可复用 Skill（沙箱三问：根只读了吗、可写门开在哪、误删谁兜底）。
- **触发词**：ro-bind、tmpfs /tmp、unshare-net、bwrap、fd 标签、cd 不换权限、项目内误删、git 兜底、COW 快照。

## r1294C-1 · 提交时自动检查按"快→慢"排序、装完拿这次提交当冒烟测试：门禁脚本可缺即省、不可静默跳过（来源：GitHub `mattpocock/skills`·`skills/misc/setup-pre-commit/SKILL.md`（SHA 1b970816），2026-12-13 r1294C 经 GitHub contents API 实拉；逐串命中 `Detect package manager` / `npx lint-staged` / `npm run typecheck` / `npm run test` / `prettier --ignore-unknown --write` / `no shebang needed for Husky v9+` / `This will run through the new pre-commit hooks: a good smoke test` / `If repo has no typecheck or test script in package.json, omit those lines and tell the user`；全库 `lint-staged` 0 / `husky` 0 / `--ignore-unknown` 0）

- **★钩子内部按"快→慢"排序：先只查暂存区，再全量类型检查，最后跑测试**：`npx lint-staged`（只处理 staged、秒级）→ `npm run typecheck` → `npm run test`。→ 判据：**顺序反了就是"先花两分钟跑测试，才发现还有个格式化没跑"**；越便宜的检查越要早挡住。
- **★只格式化暂存文件，且用 `--ignore-unknown` 兜住不可解析文件**：`.lintstagedrc` 写 `"*": "prettier --ignore-unknown --write"`，一张图片进来不会把提交搞崩。→ 判据：**全仓库格式化会改到你没打算提交的文件**，钩子只该碰本次变更。
- **★装完立刻用这次提交本身当冒烟测试**：把所有改动 stage 后直接 commit，让新钩子真跑一遍，"a good smoke test that everything works"。→ 判据：**写完钩子不跑一次真提交，等于把配置当成了功能**（与 §r1294B-3 的"喂假命令验真"同族：都要用真实触发路径证明）。
- **★脚本不存在就省略并明说，不要留一行永远通过的假门禁**：仓库 `package.json` 里没有 `typecheck`/`test` 就删掉对应行，同时告诉用户少挡了什么。→ 判据：**假门禁比没门禁更坏**——它会让人以为检查过了。
- **★先探测包管理器再写命令**（`package-lock.json`/`pnpm-lock.yaml`/`yarn.lock`/`bun.lockb`，看不清就默认 npm），且钩子里统一用同一个管理器。→ 判据：**混用 npm/npx 与 pnpm 会让钩子在你机器上过、在 CI 上挂**。
- **与既有条分工**：`r1278A-3` 管什么该入库、`r1280A-1` 管谁能写；本条管**提交这一道自动闸**（顺序、作用域、验真、可缺即省），重叠 <30%。
- **提升层**：工作流（提交前门禁）/ 工具（husky + lint-staged 装配）/ 可复用 Skill（门禁装配清单：探测→装→排序→只暂存→真提交验→缺则省并告知）。
- **触发词**：pre-commit、lint-staged、--ignore-unknown、typecheck 在 test 之前、commit 当 smoke test、no test script omit、detect package manager。

## r1302C-3 · 能力接缝必须是“定义/提供者/消费者”三角，单有一个角色不算接缝（来源：同上 `docs/architecture.md`·Capability seams 段；逐串命中 `A package may combine roles, but one role alone is not a seam` / `pointing them at a remote sandbox moves Bash, PTY, and LSP with them`；全库 `provider swap` 0）

- **★三角齐全才算可替换**：服务定义（接口）＋提供者（实现）＋消费者（通常是面向模型的工具）；一个包可以同时扮多角，但**只有一个角色不构成接缝**。→ 判据：**“能换”要先能说清换的是哪一角**。
- **★共享执行世界：换一处带走一片**：文件系统与子进程提供者共用同一个执行世界，指向远端沙箱时 Bash、PTY、LSP 一起搬走，不需要分叉提供者。→ 判据：**换执行环境按“世界”整体切**，别逐个工具改。
- **★新能力=同时设计三角**：加能力不是加一个工具函数，而是定义接口、给提供者、接消费者三件事。→ 判据：**只写 consumer 的“能力”下次就得重写**。
- **★接缝是“一处换、全局变”的原因**：因此接缝要少而稳，跨接缝的耦合要显式。→ 判据：**接缝数量是架构复杂度，不是灵活性指标**。
- **与 `wb-workspace-architecture` 既有分层条分工**：既有条管目录/状态分层；本条管**能力接缝的三角定义与替换半径**，重叠约 25%、独有增量 >70%。→ **提升层**：模型（架构判断）／工作流（能力接入）／工具（接口设计）。触发词：seam、service definition、provider、consumer、execution world。

## r1318A-3 · 派生快照只留窗口，可执行历史一条不动，合并后必须重验保留集（来源：GitHub `paperclipai/paperclip`·`rules/database-migration-snapshots.mdc`，SHA `f1e9fff8f2749161878076f755a2e8fa556827a7`，2026-12-14 r1318A 经 GitHub 工具实拉全文；逐串命中 `They are not database backups or the executable migration history` / `Keep only the five newest *_snapshot.json files, ordered by their numeric migration prefix` / `Always retain the newest snapshot` / `Commit those deletions with the generated migration; do not restore them to reduce the diff` / `A branch that was correctly pruned before a merge can contain too many snapshots afterward` / `Preserve historical SQL migrations and every existing _journal.json entry` / `the numbering check validates SQL files and journal entries, but does not enforce snapshot retention`；全库 `派生快照` 0 · `剪枝只删` 0 · `journal 条目` 0 · `合并后重验` 0）

- **★三类产物先分家，再谈清理**：生成用的 schema 快照 ≠ 数据库备份 ≠ 可执行迁移历史；**剪枝只动第一类**，另外两类一条都不许删。→ 判据：**把“生成用中间件”当历史一起删 = 删掉了能重放过去的证据**。
- **★窗口规则要能一句话复述**：按数字前缀排序只留最新 5 份，不足 5 份就全留，**永远保最新一份**；删旧件与新增件同一次提交，不许为缩小 diff 把删掉的恢复回来。→ 判据：**“清理”单独一个 PR = 新件与旧件对不上号**。
- **★合并/变基/重编号后必须重查窗口**：一条各自合规的分支，合并后可能超出上限；重编号会改变“最新”的判定，改完要重跑同一个剪枝命令。→ 判据：**“我分支上是干净的”不能当合并后的证明**。
- **★只删快照，不动骨架**：SQL 迁移与 `journal` 条目全留，保留下来的快照**不改内容也不改 ID**；纯 SQL 迁移不许为凑数造一个快照。→ 判据：**清理顺手重写保留件 = 改了历史还叫清理**。
- **★编号检查与保留检查是两套**：前者验 SQL 文件与 journal 条目，**不校验快照保留**；后者要单独核对保留件的名字。→ 判据：**跑绿了编号检查就宣布保留合规 = 漏掉一整类检查**。
- **分工**：既有分层条管目录与状态分层、能力接缝；本条管**派生物保留窗口与历史不可动边界**，重叠约 20%。→ **提升层**：工作流（提交时同删同增、合并后重跑）／工具（保留检查独立于编号检查）／可复用 Skill（三问：这是派生物吗、窗口怎么算、合并后重验过吗）。触发词：snapshot retention、five newest、numeric prefix、journal preserved、prune after merge、retention check ≠ numbering check。

## r1319A-2 · 替换用“位置跨度 + 成员清单”记账，不能拿数值区间当真相（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/compaction.md`，SHA `474daa160bdca695eecc937098aee5fa6a44cdd9`，2026-12-14 r1319A 经 GitHub 工具实拉全文；逐串命中 `a surface-POSITION span, not a numeric seq interval` / `start can be GREATER than end` / `shadowedSeqs` is the authoritative set of shadowed nodes, in surface order` / `SurfaceEventType is deliberately NOT extended` / `surfaceOp: { op: 'replace', startSeq, endSeq }` / `Region boundaries preserve tool-call/result pairing but not whole turns`；全库 `位置跨度` 0 · `非单调` 0 · `跨度记账` 0）

- **★区间只是对外的边界表述，真相是成员清单**：被替换范围的 `start/end` 记的是**首末两个面上的节点**，是位置跨度不是数值区间；前一次替换把高 seq 的摘要节点放到旧范围的位子上以后，**start 可以大于 end**。→ 判据：**用 start < end 做合法性校验 = 把合法状态判成损坏**。
- **★审计“到底删了哪些”只认 `shadowedSeqs`**：按面上顺序列的成员集合才是权威集合，任何对账、回滚、报告都以它为准，不要从区间反推。→ 判据：**从区间反推成员 = 一旦 seq 非单调就漏节点**。
- **★摘要不许挤进消息面**：替换走独立的 `user/message` 并带 `surfaceOp: { op: 'replace', startSeq, endSeq }`，而 `SurfaceEventType` **故意不扩展**——只有产生消息的事件才进模型。→ 判据：**把记录型事件塞进消息面 = 摘要被模型当成一条新指令**。
- **★跨度边界保持工具配对，但不保持整回合**：边界的合法性要求 tool call 与 result 仍成对，却不要求切成完整回合，所以**超大回合里已闭合的早期步骤**可以单独被压。→ 判据：**非要整回合才敢压 = 一个巨长回合永远压不动**。
- **分工**：本技能 r1318A-3 管派生快照窗口；本条管**替换这件事的记账口径**，重叠约 15%。→ **提升层**：工具（校验与对账按成员集）／工作流（回滚按清单）／可复用 Skill（两问：这是位置还是 seq、权威集合在哪）。触发词：positional span、non-monotonic seqs、authoritative shadowedSeqs、surfaceOp replace、balanced not whole turn。

## r1319B-3 · 落盘目录四条硬线：私有根、仅属主独占创建、名字派生不等于建议名、会话作用域且 fork 只继承不复制（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/spill.md`，SHA `5a6eb91c8dc3932ab56bd7afc4a4cc60b509180d`，2026-12-14 r1319B 经 GitHub 工具实拉全文；逐串命中 `a configured or lazily-created private (0700) root` / `an exclusive owner-only (open(path, 'wx', 0o600)) write so a planted symlink cannot redirect it` / `a collision-free name derived from — never equal to — the caller's suggestedName` / `Forked sessions inherit locators already present in the seeded log; those artifacts are not copied or re-owned`；全库 `0700` 0 · `0600` 0 · `wx` 0 · `符号链接` 0 · `软链` 0）

- **★私有根 + 独占创建**：目录 0700，文件用 `open(path, 'wx', 0o600)` 只属主独占创建——**预埋的符号链接无法把写入改向**。→ 判据：**可写目录 + 跟随软链写入 = 任意文件被覆盖**。
- **★实际名由后端派生，永不等于调用方建议名**：`<random>-<safeName>` 保证碰撞自由；建议名先清洗成单段。→ 判据：**直接用建议名当文件名 = 同名覆盖别人产物、或借名穿越**。
- **★按会话分组，但归属只认产出会话**：路径里放 `sha256(sessionId)` 子目录；fork 继承种子里已有的句柄，**不复制、不改归属**；fork 之后的新产物用子会话 id。→ 判据：**fork 时把旧产物搬进新会话 = 归属错乱、删谁都可能误删**。
- **★过期由上层统一处理**：本层不定义逐会话清理，保留期清理可以连旧句柄一起过期。→ 判据：**本层自建清理 = 与统一保留策略打架**。
- **分工**：r1318A-3 管派生快照的保留窗口；`wb-tool-governance` r1319B-2 管句柄契约；本条管**产物落盘的目录与文件权限语义**，重叠约 15%。→ **提升层**：工具（落盘函数的安全写法）／工作流（fork 后不改归属）／可复用 Skill（四问：根私有吗、独占创建吗、名字派生吗、归属谁）。触发词：0700 root、open wx 0600、planted symlink、derived name、fork inherit not copy。

## r1322A-1 · 一回合“改了什么”要两路取证：git 树差 + 文件工具整文件捕获；列表可截、统计不可截（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/deliverables.md`，SHA `078c2f9ba90ac6e87d6ad22f77195f977c3cb671`，2026-12-14 r1322A 经 GitHub 工具实拉全文；逐串命中 `summarized from git working-tree snapshots taken at turn start and turn end plus whole-file captures around each file-tool edit for the paths git does not cover` / `Changed files in \`display\` order, capped at the plugin's \`maxFiles\`` / `Complete changed-file count, including files omitted by the cap` / `a \`../\` path for repository files above it, a \`~\` path under the home directory, otherwise the absolute path. Always slash-separated` / `Present when git reported the file as binary, or when a captured side holds a NUL byte` / `the file is listed without counts or comparison` / `a move contributes a deleted source and an added destination; a stopped commit contributes only actual net file changes`；全库 `maxFiles` 0 · `oversized` 0 · `display 排序` 0 · `整文件捕获` 0 · `净变化` 0）

- **★两路取证，缺一路就会漏文件**：git 覆盖的路径用回合起止两次工作树快照做差（快照以 `snapshot.before/after` 两个树 id 落档）；git 管不到的路径（被忽略目录、仓库外文件）用**每次文件工具编辑前后各存一份整文件**再算行数。→ 判据：**只跑 `git diff` 报“本回合改了 3 个文件”＝被忽略目录里的产物全漏**。
- **★列表可截断，统计不许截断**：`files` 按 `maxFiles` 截到前 N 条，但 `total / added / deleted` 必须覆盖**包含被截掉的全部文件**。→ 判据：**用列表长度当改动数 = 永远报得比实际少**。
- **★排序键与展示标签共用一个字段**：`display` 同时是排序键和给人看的标签——工作目录内相对路径、仓库内上层文件用 `../`、家目录下用 `~`、其余绝对路径，分隔符永远是 `/`。→ 判据：**排序与展示各算一套 = 同一份清单在不同平台排得不一样**。
- **★不可算的就要标出来，不要给 0 冒充行数**：git 判为二进制、或捕获侧含 NUL 字节 → 打 `binary` 标；单侧超 `maxFileBytes` → 打 `oversized` 标且只列不算行。→ 判据：**二进制文件给 added:0 = 让人以为没改动**。
- **★移动与中断提交按净变化算**：路径外的一次移动记成“删源 + 增目标”两条；被中止的提交只算实际净变，不把中间态算进清单。→ 判据：**把 rename 算成一次修改 = 少报一条删除**。
- **分工**：r1318A-3 管派生物保留窗口、r1319A-2 管替换跨度记账；本条管**一回合改动清单的取证口径与展示边界**，重叠约 15%。→ **提升层**：工作流（交付前拿清单自查“到底动了哪些文件”）／工具（两路采集与全量统计）／可复用 Skill（三问：git 覆盖到了吗、统计含截断项吗、不可算的标了吗）。触发词：turn-start snapshot、whole-file capture、maxFiles cap、complete total、display key、binary / oversized marker。

## r1323A-1 · 能力注册面：层与层内是两套裁决，失败根不贡献候选，发现只认两种形态（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/skills.md`，SHA `867507467471fddd33d0e6d7c266546d18db8a2a`，2026-12-14 r1323A 经 GitHub 工具实拉全文；逐串命中 `A read merges the global layer with the viewing scope's chain — the nearest layer's entry wins a duplicate skill name outright` / `the rank order below decides duplicates only within one layer` / `Discovery caches are keyed by the resolved scope chain` / `A failed root contributes no candidates, so a lower-priority same-name skill from another root may supply both the catalog description and loaded body until recovery` / `Nested recursive **/SKILL.md discovery is not supported` / `Skill names are kebab-case`；全库 `project-dsh` 1 处仅在本仓库 `_tools/README.md` 记了裸排名表、无分层语义 · `bundledSkillDir` 0 · `collectCacheMaxEntries` 0 · `SKILL_INVALID_DEFINITION` 0 · `排名只在` 1 处属统计排名、语境异）

- **★两层裁决必须分开写：层内排名压不过"更近的层"**：注册按**调用上下文的 scope** 归层（宿主行与仓库插件进全局层，agent preset 的常设组合进该 preset 层）；读取时合并全局层与查看 scope 链，**最近层的同名条目整条胜出**，排名（100 `project-dsh` / 200 `project-agents` / 300 `custom` / 400 `user-dsh` / 500 `user-agents` / 600 `bundled`）**只在同一层内决定同名重复**。→ 判据：**把排名当全局顺序**＝上层那份 100 的老技能会压掉下层 200 的正确版本，而人以为是"就近优先"。
- **★发现缓存按"解析后的 scope 链"为键，重新挂父不必改注册表**：空会话重组后重新挂父，下一次读就能看见新链，且缓存键天然区分不同链。→ 判据：**缓存键只用单个 scope key**＝重组后仍命中旧目录，看起来像"改了没生效"。
- **★一个根坏了，别把"整库少了个技能"当结论**：失败根不贡献候选，于是**低优先级同名技能会同时供应目录描述与加载正文**，直到该根恢复——同一时刻的"名字"与"正文"可能来自两个根。→ 判据：**排障先问"哪个根失败"**；恢复后必须重发目录（见 r1323A-3），否则模型仍按旧描述选技能。
- **★发现面只认两种形态，别指望递归**：目录包 `<name>/SKILL.md` 与扁平 `<name>.md`；**不支持 `**/SKILL.md` 递归发现**；名字必须是 kebab-case `^[a-z0-9]+(?:-[a-z0-9]+)*$`。→ 判据：**把技能塞进 `skills/foo/bar/SKILL.md`**＝永远不进目录，且没有任何报错提醒你。
- **分工**：r1318B-2 管作用域层的创建/回收/身份；本条管**能力目录的层裁决与发现面边界**，重叠约 25%。→ **提升层**：工具（注册与查找的层/排名两段判定）／工作流（排障先查根，再查层）／可复用 Skill（三问：这条该落哪一层、排名只管哪一段、发现形态对不对）。触发词：nearest layer wins、rank within one layer、scope-chain cache key、failed root、bundle vs flat、no recursive discovery、kebab-case。

## r1324C-3 · 候选发现只读投影、同目录只给布尔；发现面 ≠ 授权面要写成已知限制（来源：docs/subsystems/session-reference.md，SHA 1fca7a82）

- **★发现跑在按键速率，只许读投影**：候选的标题与展示名只来自投影读（最新标题 / 子 agent 的持久创建标签），两者都没有就回落会话 id，**绝不读会话正文**——自动补全不得变成"每敲一键读一次全文"。
- **★过滤与排序是两层，搜索词不改排序主键**：label/展示名做模糊匹配，会话 id 与工作目录做子串匹配；**工作目录亲和决定顺序**，相关性只在同一亲和档内打平。搜到远处会话不等于把它提到同目录之前。
- **★"是否同目录"给布尔，不给路径**：只展示"同目录/不同目录"的宿主读 `sameWorkspace` 布尔即可，不必接收它从未收到过的路径。
- **★发现面与授权面分离必须记为已知限制**：候选列表**不按调用者身份收窄**（share viewer 能看到全会话索引的 id、标题、工作目录），准备阶段也不校验"谁引用了它"。文档把它写成**已记录的 LiveShare 限制而非授权**、收窄被显式延后——照抄前必须把这条缺陷边界一起抄进来，不能当成"设计如此"。
- **分工**：r1323A-1 管同名条目落哪层，本条管**发现面 / 正文读取 / 授权面三层分离**，重叠约 20%。→ **提升层**：可复用 Skill（发现三问：读什么、按什么排、暴露给谁）／工作流（列表与正文读取分离）。

## r1326B-1 · 产物归属与落位：调用方持有字节、生成侧只留输出库，缓存键是"代际×内容标识"且每读重查三件（来源：deepseek-harness docs/subsystems/office-kit.md，SHA 35fcc126）

- **★字节归调用方，存储归生成侧，两不相混**：转换结果以 caller-owned 字节返回（provider 销毁后仍有效）；生成侧只在**自己的输出库**里留文件，源字节与产物都**不写会话存储/事件**；私有 scratch 目录在返回前删除，不留可被误读的半成品。
- **★输出库的四种回收触发写死**：超过保留期、超输出库容量（旧的先删）、产物所属会话销毁、provider 销毁。只写"定期清理"＝删除条件靠猜。
- **★缓存键＝代际 × 内容标识，且每读重查三件**：`cacheKey` 由渲染器代际 + 扩展名 + 源内容身份组成；代际在渲染/字体/引擎配置任一变更或 provider 重建时更换。**每次复用前重查**代际、源授权、源版本，任一变了就作废缓存，再判断是否共享 in-flight。
- **★不透明值不许解析**：代际与内容键都是品牌值，消费方只做整体比较。
- **判据**：把产物放进工作区/会话＝用户在目录里看到一堆中间文件且无法回收；只在"第一次转换"时校验授权＝改了源文件仍拿到旧图。
- **分工**：r1324C-3 管发现面的只读投影与 cwd 亲和，本条管**产物落在哪、谁能持有、何时作废**，重叠约 20%。→ **提升层**：工作流（产物落位与回收）／可复用 Skill（产物复用三查）。

## r1326C-2 · 工作树池的位置与写权限：池随当前 checkout、`.gitignore` 只在新建池时写、Git 建置成功才切目录（来源：deepseek-harness docs/subsystems/worktrees.md，SHA 1d846852）

- **★池归属当前 checkout，不是主库**：默认落在 `<当前 checkout 根>/.agents/worktrees/<name>`；`repositoryRoot` 取调用方当前 checkout 顶层——**linked checkout 自带一个池**，别把工作树都塞进主库。
- **★`.gitignore` 只在"本次分配新建了池目录"时写**：内容仅 `*` 加一个换行；**已有文件与忽略规则一律保留**。每次创建都重写＝覆盖用户手写的忽略规则。
- **★写权限要连"共享 Git 管理目录"一起要**：沙箱必须同时允许写目的地与共享 Git 管理目录；在 linked worktree 里工作的会话靠 linked-worktree grant 拿后者（只放行目的地＝`git worktree add` 失败）。
- **★切目录是最后一步**：成功的 Git 建置**先于**工作目录变更；失败绝不留"会话已经在半成品目录里"的状态。
- **★建置期禁用 clean/smudge/process 过滤器且不改 git config**：避免过滤器改写检出内容或拖慢大批量检出；仓库本地 replacement refs 仍生效，`baseCommit` 报的是解析后的对象名。
- **分工**：r1236C-1 管浅克隆边界共享，本条管**池位置、写权限与建置顺序**，重叠约 20%。→ **提升层**：工具（多检出落位与权限契约）／工作流（建置失败不切目录）。

## r1328B-2 · 执行强度是“报告事实”不是“承诺”：partial 必须显式暴露，Windows 额外写根只管文件工具（来源：deepseek-harness docs/subsystems/sandbox.md，SHA 24c6a358）

- **★`full` / `partial` 是后端报出来的事实**：`full` 表示该模式承诺的每一种文件效果都被管住；`partial` 表示后端或老内核 ABI 只覆盖一部分（老 Landlock ABI、Windows ACL runner 的硬链接/非受限读/AppContainer ACL 边界都属此列）。**需要绝对边界的调用方遇到 `partial` 必须拒绝或显著暴露**，不能当 `full` 用。
- **★同一个模式在不同平台上不是同一件事**：`read-only` 在 POSIX 后端额外放行 `/dev/null` 这个 shell 必需的汇，在 Windows ACL 后端则不给任何显式可写根并直接报 partial；`workspace-write` 在 Windows 上**子进程完全忽略额外目录授权**，只有 harness 的文件工具自己去执行这些授权。
- **★文件模式不证明网络与进程面**：这套词汇只管文件效果，网络与进程可见性明确不在其中。用 `read-only` 去论证"这个进程上不了网/看不到别的进程"是无效推理。
- **★`danger-full-access` 是不进 provider 的那条**：consumer 自己起原始 argv、根本不调沙箱服务；只有前两种模式能交给 provider，且 provider 只会在同一根下**收窄**模式。
- **判据**：把 partial 当 full ⇒ 以为写不进敏感目录，实际硬链接/非受限读仍在；把额外写根当成"进程也能写" ⇒ Windows 上子进程一写就失败，还找不到原因。
- **分工**：r1324A-3 的发现面/授权面分离讲"谁看得见"，本条讲**执行强度的事实性与平台差异**，重叠约 20%。→ **提升层**：工作流（边界声明口径）／工具（跨平台授权差异）。

## r1329B-2 · 附件准入由能力声明决定：缺省即拒绝，判定在服务端执行处而非提交端（来源：deepseek-harness docs/subsystems/commands.md，SHA bc64f1a7）

- **★没声明就是不能用**：定义里 `input.attachments` 缺省或 false，带附件的调用**直接结算为错误**，handler 根本不跑；能力足够的 composer 也会在派发前拒掉提交。声明为 true 才把"已持久接纳的图像/文件块"按提交顺序交给 handler。
- **★声明只负责准入，不负责用法**：拿到块之后怎么用（含拒绝本次用不了的子命令）由 handler 自己的语法决定；注册表从不替它调度这些块。
- **★准入在注册表执行处强制，不在 UI**：composer 的预拒是体验，真正的判定在服务端——换个客户端也绕不过。
- **★三种准入失败都在 handler 之前结算**：未声明附件、附件存储缺失、超出图片上限。校验型拒绝**不产生任何附件写入**；存储失败最多留下不可达的 content-addressed 对象，等延迟回收。
- **判据**：把"能不能带附件"交给界面判断 ⇒ 换端即绕过；把校验放到 handler 里 ⇒ 垃圾已经写进存储，收不回来。
- **提升层**：工具（能力声明即准入）／工作流（先校验后写入）。

## r1330B-3 · 受管环境命名空间：先剔继承的 DSH_* 再按快照最后合并，调用方 env 永远顶不掉受管键（来源：同上 shell.md，SHA fadedd0c）

- **★每次 shell 调用重建受管命名空间**：执行器先丢掉从宿主进程继承的全部 `DSH_*`，再把注册表当次快照**最后**合并——"当次事实取不到"时宁可缺失，也绝不继承上一代残留值。
- **★合并顺序固定**：凭据擦洗 → 调用方 `env` → 受管快照。因此同名键上调用方永远不能顶替受管键；受管键属主是注册表（内置键保留），插件只能注册可枚举的新键，并随插件 fiber 释放自动注销。
- **判据**：直接透传宿主环境 ⇒ 上一轮残留的 `DSH_*` 被当成当次事实，排查时会怀疑命令本身；让插件 `env` 覆盖受管键 ⇒ 受管语义被静默改写且无日志。
- **提升层**：工具（环境隔离）／工作流（可复现执行）。

## r1330C-3 · 外部事件建会话的顺序：先快照→校验预设→建或取 Workspace→attach→再铺权限与首条消息（来源：同上 webhook.md，SHA 8bc71ab1）

- **★顺序固定**：规则返回值先快照（防回调后续改），再校验 permission/agent 预设，解析或创建 canonical Workspace，创建 Session cwd 等于 Workspace 路径的 Agent，发布前挂 agent preset，durable attach 之后才应用权限、标题与首条 follow-up。
- **★首条 follow-up 是普通 durable 用户消息**，带 `source.kind:"webhook"` 与 provider/source/delivery/rule 四标识；它的 accepted 入箱才提交这次 webhook 操作，运行时不特殊 flush、也不等回合结束——后续走普通会话持久化与 Agent 生命周期。
- **★失败处置不覆盖原错**：attach 失败 → 在还没有 prompt 时就销毁新 Agent；attach 之后、prompt 入箱之前失败 → 尝试 detach Workspace 并销毁 Agent，但保留原始错误。preflight 期间自动创建的 Workspace **不回滚**（并发的另一个调用方可能已经在用）。
- **判据**：先建 prompt 再 attach ⇒ 失败留下"有消息没会话"的孤儿；失败时顺手回滚共享 Workspace ⇒ 把别人的工作区一起删掉。
- **提升层**：工作流（创建顺序与失败处置）／工具（来源标识与提交点）。

## r1331A-3 · 可执行查找与执行世界：与挂载文件系统同一命名空间，含分隔符的相对路径必须 fail loud（来源：同上 subprocess.md，SHA eeae0dec）

- **★一个 provider 的 spawn 工作目录、可执行路径、普通进程与终端会话，和它挂载的文件系统 provider 处在同一路径与进程命名空间**：所谓"执行世界"不是抽象层，就是同一个 mount；跨 provider 拼路径必然错位。
- **★`resolveExecutable()` 三条规矩**：绝对路径逐项验证；裸名走 provider 擦洗后的 PATH 加显式覆盖；**含分隔符的相对路径直接拒绝**——解析基准未定义时，provider 必须 fail loud，不能拿当前 cwd 去猜。
- **★平台事实由 provider 报告**：`terminalEnvironment()` 给的 `posix/windows` 与 `defaultShell` 来自执行环境本身，不取 Web 服务器或浏览器的推断；`SubprocessExecutableNotFoundError` 专指可执行缺失，provider/传输故障保持普通错误，两类不混。
- **判据**：用服务端或浏览器 env 猜用户机器 shell ⇒ 静默选错 shell；把 `./tool` 丢给 provider 猜 ⇒ 解析基准随 cwd 漂移，同一配置在两台机器上结果不同。
- **提升层**：工具（查找与错误分类）／工作流（跨平台可复现执行）。

## r1331B-2 · 会话目录一个读取点、一个事件，变更只属单会话（来源：同上 working-directory.md，SHA 22a79ae1）

- **★`get(session)` 是会话目录的唯一读取点**：相对路径解析、后续 checkout 的 workspace root、写边界、文件树与变更摘要全从它取；服务记录的所有移动只落一个 `workspace-root/change` 事件。
- **★旧事件被显式忽略**：模型还能移动目录的年代留下的 `working-directory/change` 事件已无写入方，服务不认它们；这类日志恢复时落在原项目或最后一次 `workspace-root/change` 的目录。判据：兼容旧日志时"顺手也认旧事件" ⇒ 会话被搬回早已废弃的目录。
- **★变更只作用于一个会话**：已开终端与持久 shell 保留它们各自的目录；项目成员关系仍锚定原始项目，而不是"当前目录"。**目录是会话状态，不是全局状态**。
- **判据**：让终端跟着会话目录一起变 ⇒ 正在跑的命令中途换目录；用当前目录推项目归属 ⇒ 在 worktree 里就把成员关系认错。
- **提升层**：工作流（目录状态机）／工具（单一事件源）。

## r1332B-3 · 存储位置与可读性分离：host path 只回答"在哪"，能不能读由当前执行世界判定（来源：同上 attachment.md，SHA 36fdf24e）

- **★`imageHostPath()`／`fileHostPath()` 只给位置**：它们返回 provider 拥有的对象在宿主上的绝对路径（或 undefined 表示该后端不由宿主文件承载），**不判定当前工具执行世界能否读到它**；消费者必须用**当前执行文件系统**自己去判。
- **★文件与图片两套准入语义**：文件逐字节原样存（任意内容与长度，存储对象就是提交字节）；图片有准入上限——每消息至多 20 张 / 200MiB，单张 50MiB、6400 万像素、任一边 65535 像素，且这些**源限制先于**独立的规范化阶段（默认长边 2048、编码 4MiB）。
- **★流式与保留边界**：`saveFileStream()`／`readFileStream()` 必须施加背压、不得把整份文件收进内存；服务对保留是中立的——恢复与 fork 的会话可能共享对象，所以**引用感知的垃圾回收被推迟**，不能绑在某个会话的删除上。
- **判据**：把 host path 当"模型一定可读的路径" ⇒ 容器/远端执行世界下读回空；按会话删除对象 ⇒ 共享引用的 fork 会话图片集体碎掉。
- **提升层**：工具（存储与可读性分离）／工作流（流式与保留策略）。

## r1333A-3 · 路径先解析成不透明目标，跨能力只换坐标不解析身份；文件 IO 不设超时（来源：同上 filesystem.md，SHA 4cc00537）

- **★每个操作先把用户路径 `resolve` 成 `FsTarget{targetKey, displayPath}`**：`displayPath` 可展示，`targetKey` 是 branded 不透明键（本地后端用 realpath 形字符串）；消费者**禁解析、禁当本地绝对路径**。跨能力取坐标走 `processPath(target)`、`processPathFromHostPath(host)`、`fileUrl(target)`、`contains(parent, child)`，全程不碰 key。
- **★`lstat` 是路径级 no-follow 探针**：`resolve` 有意跟随符号链接以得到稳定身份，需要信任边界检查的调用方先 `lstat` 拿到 `symlink` 再决定是否 `resolve`——这是"拒仓库自带的链接"的唯一入口。
- **★文件 IO 一律没有 `timeoutMs`**：本地 syscall 至多 best-effort 中断，`fsync`/`rename` 不可能被 deadline 停住，加超时只会给出一个这道缝根本执行不了的承诺；取消仍经工具执行 signal 在 syscall 边界尽力传播。只有 bash/web 与 subprocess 支撑的 `glob`/`grep` 有超时（进程可被杀）。
- **★流式与字节边界分工**：`streamText` 按块解码（后端负责跨块 UTF-8 与二进制拒绝）；`readBytes` 必须带 `maxBytes`，超限报 `FS_TOO_LARGE` 而**不是截断或无限缓冲**；`readByteRange` 以窗口而非文件为界；`listDir` 只回元数据，绝不读内容。
- **判据**：把 `targetKey` 当路径拼给自己用 ⇒ 一换后端（远程/工作区 URI/file id）立刻失效；给本地写加超时 ⇒ 超时后文件可能已改完，模型却收到"失败"。
- **提升层**：工具（路径身份与 IO 边界）／可复用 Skill（跨后端文件操作）。

## r1333B-3 · 一个 provider 槽位不等于独占桌面；取消追不回已送达的输入（来源：同上 computer-use.md，SHA 6a4b3ebc）

- **★`register(name)` 占唯一槽位**：第二个注册**即使同名也失败**；provider 释放前必须先停掉自己的工具并等自有工作结束，MCP provider 在重连期间保持注册。
- **★注册成功不等于为某个会话保留桌面**：完整的 observe→act→verify 由调用方跨会话、跨 DSH 进程自己协调——"我注册了 provider"不是互斥锁。
- **★已取消的调用不能撤销桌面已经收到的输入**：取消只是停止继续发，已按下/已点击就是既成事实；恢复要靠重新观察当前状态，而不是按原脚本重放。
- **★截图按模型路由分化**：能收图的模型路由 + 附件存储才拿到持久截图，不支持的走既有 MCP 图像诊断；宿主把截图外转时用 `screenshotRequestTarget` 对齐坐标空间。
- **判据**：把注册当独占 ⇒ 两个会话同时点同一个应用互相踩；取消后照原脚本重放 ⇒ 在已被自己改动过的界面上重复动作。
- **提升层**：工具（资源所有权）／可复用 Skill（桌面任务中断恢复）。

## r1337B-1 · 标识用合成 id、名字与路径三方解耦：路径化 id 会漂，标题只在创建时定格，自动标题在展示层本地化（来源：deepseek-harness `docs/subsystems/workspace.md`，SHA `57edb7cbdf9adee6eb8e2fcb9b112d685409cee7`，2026-12-15 r1337B 经 GitHub 工具实拉全文；逐串命中 `A generated uuid, never the path: path normalization rewrites paths, and a reference anchor must stay stable` / `realpathNormalize` / `the initial title is the requested directory's own final segment — not the canonical one` / `No language reaches the Host`）

- **★id 必须是合成 uuid，绝不用路径**：路径归一化会改写路径，而引用锚点必须稳定；路径身份另立一条 canon（`fs.realpath` 归一：尾斜杠、`..`、符号链全部解析），**唯一性就是规范化路径字符串相等**——指向自有目录的符号链会撞上本体。
- **★标题只在创建时定格**：`title ?? 路径末段`；`initializeDefault` 的初始标题取**请求拼写的末段而非规范化结果的末段**——该路径上的符号链后来指向别处也不会被改名；标题重复允许，**不参与唯一性**。
- **★语言不下沉到 Host**：自动标题只是"还没被改名"的标记，浏览器侧按读者语言渲染；Host 里永远存那串固定名，换语言不改数据。
- **判据**：拿路径当 id ⇒ 目录改名或软链切换后引用全断；把标题当身份 ⇒ 两个同名工作区互相覆盖视图；在 Host 存本地化文案 ⇒ 本地化变成数据迁移。
- **提升层**：工具（标识设计）／模型（名字不承担身份）／可复用 Skill（"id／名字／路径"三分写法）。
## r1337B-3 · 两处写可能分家时先落"意图标记"：启动只解有标记的未完成变更——创建回滚、删除补完，无标记的不一致直接报损坏（来源：同上，SHA `57edb7cb`）

- **★两写前先持久化意图**：create/delete 各要写"记录表 + 顺序表"两处，写入前先落 **pending-mutation 标记**；启动时**只解这一个有标记的变更**——删掉被标记的表行：对"被中断的删除"是补完，对"被中断的创建"是回滚。
- **★方向按"哪边可重建"选**：创建侧可重建 ⇒ 回滚是安全方向；删除侧删完就是终态 ⇒ 补完。**不是统一"全回滚"或"全补完"**——统一方向总有一类中断丢数据。
- **★没有标记的不一致一律 fail loud 当损坏**：不猜、不自动修；自动"修复"会把真损坏当断点续传。
- **判据**：两写之间崩了没标记 ⇒ 重启后顺序与表分家且无人知；有标记还顺手"修"别处 ⇒ 真损坏被静默吞掉。
- **提升层**：工作流（多写原子性）／工具（恢复方向选择）／可复用 Skill（意图标记三段式）。

## r1337B-4 · 归属以记录的顺序账为准、不从 cwd 反推；目录"查不到"保留既有归属，只在下次变更时剪枝（来源：同上，SHA `57edb7cb`）

- **★归属真相是有序的 `sessionIds` 账，永不从会话 cwd 派生**；成员校验只做一件窄事：记录头里的 cwd 是否等于工作区路径。
- **★存在性失败与结构失败分开**：完全限定的 cwd 在 realpath/stat 上**ENOENT（含悬空符号链）⇒ 保留既有候选**（目录可能只是被临时移走）；**其他文件系统错误不保留**。剪枝只发生在**下一次被接受的变更**上，且不因此接纳新会话、不重建目录。
- **★`status()` 是不缓存的存在性探针**：缺目录不改记录；每次被接受的变更都会盖 `updatedAt` 并同步剪掉不再通过校验的候选。
- **判据**：从 cwd 反推归属 ⇒ 目录挪一次全变"无主"；ENOENT 就删归属 ⇒ 临时挂载/移动后回来全丢；把探针结果写进记录 ⇒ 探活变破坏。
- **提升层**：工具（归属判定）／工作流（离线目录恢复）／可复用 Skill（"记录账 vs 派生视图"判据）。

## r1340A-1 · 标签页认领按“优先带→最长匹配→注册序”三级排序；一个 kind 可同时挂 builtin 与 extension，extension 撤下自动回位（来源：deepseek-harness `docs/subsystems/sidebar-right.md`，SHA `7ccdc928fbe4cb75f399010de7d47f51a1680c61`，2026-12-15 r1340A 经 GitHub 工具实拉全文；逐串命中 `Routing is a ranked claim` / `by band, then by the length of the longest matched pattern, then by registration order` / `when the extension unregisters, the builtin resumes` / `An address no type claims throws`）

- **★认领是排序竞争，不是先到先得**：先按 `priority` 带（`extension` ＞ `builtin` ＞ `fallback`），再按**最长被匹配 pattern 的长度**，最后按注册顺序；`candidates()` 只列 pattern 命中且 `canOpen` 未否决者，`claim(address, kind?)` 取第一个候选，或点名 kind。
- **★点名 kind 不是权限豁免**：它只是跳过 glob 匹配，同步否决 `canOpen` 仍要跑；无人认领的地址直接抛错——属接线错误，不该给用户看。
- **★同名 kind 只允许 builtin + extension 各一份**：extension 在生效位（claim / `get(kind)` / `openTab(kind)` / guide 全覆盖），extension 注销后 builtin 自动回位，不经槽位优先级；其他 kind 碰撞与任何重复 `id` 都抛。
- **判据**：先注册就赢 ⇒ 插件加载顺序决定谁能打开 PDF；pattern 长度不参与 ⇒ `*.md` 压过 `dsh-resource://file/**` 这类通配；把 extension 覆盖当永久替换 ⇒ 插件一卸载整类标签变空白。
- **提升层**：工具（路由秩）／可复用 Skill（“可替换实现 + 保底回位”的注册模式）。

## r1340A-2 · 打开是“认领→聚焦→落座→展开”一步一历史；四个选项各管一件事，`float` 吃掉其余四项（来源：同上，SHA `7ccdc928`；命中 `Both run four steps as one history entry` / `Content the user cannot see is not opened` / `a reveal of a tab already on screen makes the pane holding it glow once` / `'float' leaves the column's expansion unchanged`）

- **★四步合并成一条历史记录**：认领 → 同 `(kind, address)` 已显示则聚焦并交 `params` → 否则落新标签 → 展开列；折叠列在**同一步**展开，判据是“用户看不见的内容不算被打开”。
- **★选项边界**：`revealIfOpened` 默认 `true`（置 `false` 则不管已开、另开一个）；`replaceTab` 在同一历史步里换内容并关掉旧标签、**保留 paneId 与矩形**（reveal 场景仍保持打开）；`preferNewPane` 在 pane 预算或列宽不允许分栏时**回落目标 pane**，与 `replaceTab` 同用被忽略。
- **★`destination: 'float'` 忽略以上四项**：已在那儿就 reveal，另一宿主里有副本就整 tab 连同 id 与 body 状态搬过去，都没有才新开；且**不改列的展开态**（新建与搬迁一律如此）。
- **★反馈强度按可见性分档**：已在屏的 reveal 只让该 pane 闪一次，且仅当该会话在屏；会切标签或展开列的 reveal 不闪——不重复打扰。
- **判据**：把展开当后置步骤 ⇒ 用户点了却没看到；`replaceTab` 不带矩形 ⇒ 浮动面板跳位；拿 `preferNewPane` 硬分 ⇒ 小窗口里开出零宽栏。
- **提升层**：工具（导航语义）／工作流（打开动作的原子性）。

## r1340A-3 · 标签身份是 `(kind, address)`，标题开页即定格；悬空动作靠 occurrence + revision 校验（来源：同上，SHA `7ccdc928`；命中 `Tab identity is the pair` / `the same address through two types is two tabs` / `captured into the layout record when the tab opens and never rewritten` / `isTargetCurrent(target)`）

- **★身份取 `(kind, address)`**：注册表把地址原样写成记录 `contentId`——同地址同类型再开命中已有标签，**同地址经两个类型就是两个标签**，所以地址不能当全局去重键。
- **★`title(address)` 只在开页时捕获一次进布局记录、永不重写**；要活标题必须另注册 `sidebar.right.pane.tab.title`，不注册就显示开页那一刻的文本（文件改名后标题陈旧是设计而非 bug）。
- **★捕获的动作要带身份**：`SidebarRightTarget` 记 Session、pane、host、tab occurrence、navigation revision，执行前 `isTargetCurrent` 校验，**重开或导航即失效，绝不被重定向到另一页**。
- **★`navigation.revision` 每次导航都 +1**（`params` 未变也算），body 可只凭“又被导航了一次”行动；按地址打开为 `1`，恢复/种子（没人按地址打开过）为 `0`——用它区分“用户主动来”与“系统还原”。
- **判据**：拿地址当全局键 ⇒ 同一文件在文本预览与文件树里挤成一个标签；把标题写活 ⇒ 要么每次导航重算、要么显示旧名；不校验 revision ⇒ 撤销恢复后旧命令作用在新记录上。
- **提升层**：工具（身份与失效判定）／可复用 Skill（“捕获即校验”的动作句柄模式）。

## r1340A-4 · 文档渲染器注册表保留全部实现并可热切（与 kind 替换相反）；后缀匹配 extension 优先、长后缀优先，二进制后缀要压掉纯文本兜底（来源：同上，SHA `7ccdc928`；命中 `the registry keeps all implementations available` / `Case-insensitive suffix matching ranks` / `binaryExtensions` / `text-pages` / `bytes-complete` / `renderer` / `loaded(version)`）

- **★两类注册策略相反**：kind 替换是“生效位唯一”（extension 顶掉 builtin），文档渲染器是“**全部留存**”——工具栏列出全部匹配项、按 tab 记忆选择。不矛盾：一个是“谁能接管”，一个是“用户可切换”。
- **★匹配按后缀、大小写不敏感**，序为 extension 带 → builtin 带 → 更长后缀 → 注册顺序；`binaryExtensions` 里的后缀**必须压掉纯文本备选**，否则二进制被当文本刷出来。
- **★`loading` 三态决定谁负责加载**：`text-pages`（父按页追加文本）、`bytes-complete`（HTML/PDF 收整份字节，**传 Worker 前先拷贝以保住 owner 的 buffer**）、`renderer`（渲染器自持，父给 `{revision, loaded, failed, reload}`）。
- **★自持加载的失败出口是两个回调**：`loaded(version)` 报已展示版本、`failed()` 让下次文件变更可重试；父**忽略过期回报**并保留共享 reload 与源变更控件；`revision` 变或卸载即取消。
- **判据**：把渲染器当 kind 替换 ⇒ 用户再也切不回内置视图；漏 `binaryExtensions` ⇒ 打开压缩包刷出一屏乱码；自持加载只判 error 不报 `failed()` ⇒ 文件改好也不再重试。
- **提升层**：工具（注册表语义）／工作流（增量与整份两条加载路）／可复用 Skill（“全留存可切 vs 生效位唯一”的选型判据）。

## r1340A-5 · 文件观察先给 ready 再给变化帧；`absolute` 裸地址没有授权会话就直接失败，绝不借用当前会话（来源：同上，SHA `7ccdc928`；命中 `It yields { kind: 'ready' } once subscribed` / `{ absolutePath, absent: true }` / `workspace-file/unknown-workspace` / `shares the observation for the same complete address`）

- **★`changes(path)` 的帧协议**：订阅后先一条 `{kind:'ready'}`，随后 `{kind:'change', change}`，change 要么 `{absolutePath, version}` 要么 `{absolutePath, absent: true}`——删除用 absent 表示，不发空值也不发错误。
- **★观察键是整条完整地址**：同一地址的观察在所有 UI 间共享（含全局组件），不是按路径共享。
- **★授权跟着地址走**：`session/<id>` 地址自带授权会话、交给 Host 原样解析；`absolute/…` 裸地址**没有授权会话**，一律 `workspace-file/unknown-workspace` 失败，**不借用当前会话或标签会话**——地址里没写谁授权，就没有谁授权。
- **判据**：把 ready 当变化 ⇒ 每次订阅都触发一次空刷新；用裸绝对路径读文件 ⇒ 换个会话就能读别人工作区；把删除当 error ⇒ 正常删除被当故障弹窗。
- **提升层**：工具（观察协议与授权绑定）／可复用 Skill（“授权写进地址”的设计判据）。

## r1341A-1 · 六层所有权固定：Host 独占权威，Client model 只做镜像，组件拿不到 ctx（来源：deepseek-harness docs/subsystems/web-client.md，SHA f78a5c3e6088）

- **★分层与职责一一对应**：Host application（权威状态、持久化、变更排序、访问策略、流生产）→ transport/API 组装（连接世代、生成的 `ctx.remote` 方法与流、取消与结果）→ Client model（React-free 镜像、流与 unary 竞态、对象身份与订阅、窄命令服务）→ UI adapter（把 model observable 转成 Slot 源，拥有视图级导航与状态策略）→ Conversation/呈现 → Slots → React。依赖单向，用户动作只经闭包回调回到注入的 Client service。
- **★呈现组件永远收不到 Cordis `ctx`、transport 对象或另一个 feature 插件的实现**：它只拿框架 hooks、owner props、store action 与显式注入。
- **判据**：在组件里再存一份 transport 状态 ⇒ 同一数据两处真相、竞态由组件各自解决；把 Host 的持久化/访问策略搬到 Client 求“快” ⇒ 权威顺序与权限判定失效。
- **提升层**：工作流（分层归属判定）／可复用 Skill（“状态权威在 Host、组件零 ctx”作评审硬判据）。

## r1341A-2 · boot 分两级准入，根挂载只许一次（来源：同上，SHA f78a5c3e6088）

- **★boot 载荷先落地再执行**：Host 把组装好的 `WebBootGraph` 写进 `window.__DSH_BOOT__` 并在 parser 预加载脚本执行前装好 loader 门面；bundle 加载只注册 factory，物化 entry 时才用同步 `require` 跑 factory（平台模块 + 声明的动态依赖）。
- **★激活由 Cordis 注入决定，模块图顺序只决定同步 import 能否物化**：顺序问题不等于激活问题，二者混判会把“加载顺序早”当成“服务已就绪”。
- **★审计分级**：完整 roster 达 settled 且 boot audit 通过才允许 hydrate；浏览器必需清单里的 inactive entry 拒绝启动，其他 inactive 只产一条 console warning；随后 `ui-renderer` 才 hydrate 无框架的 boot DOM，并调用唯一一次 context 级 `renderSlot('root')`。
- **分工**：`wb-harness-audit` r1334C-2 管 SlotMap 声明-授权（注册进未声明槽激活期即报）；本条管启动期准入分级与“根挂载唯一一次”，重叠约 40%。
- **提升层**：工具（boot 审计与挂载单点）／工作流（启动失败归因顺序：先查必需清单 inactive，再查注入）。

## r1341A-3 · 每代必给完整基线，换代即原子换窗，page 只补旧史与洞（来源：同上，SHA f78a5c3e6088）

- **★`follow()` 首帧一次给全**：当前 header、tail page、cursor 与完整投影基线；之后标准 live 事件按 sequence 追加。历史记录带显式 `event`|`chunks` 判别与对齐的内层 `event`。
- **★先校验再保留、且不做逐条转换**：journal 校验每条“含端”逻辑序列范围，通过后原样留为 `SessionEventLikeEntry`，转换留给消费端。
- **★每次物理换代用该代 opening snapshot 原子替换整个保留窗口**；`page()` 只服务更旧历史与后续 range 缺口修复，不是常规刷新路径。
- **★控制流与 Workspace 流同构**：每代以完整基线开头再应用投影增量，Workspace 的增量词表是 `upsert`/`remove`/`order`/`archived`/`pinned`，重连时整体替换为新基线。
- **判据**：拿 `page()` 当“刷新一下” ⇒ 与 live 追加双重计数；把 follow 首帧当纯 header ⇒ 重连后缺投影基线、断点续不上。
- **提升层**：工作流（流式窗口与补洞边界）／可复用 Skill（“每代必基线、换代即替换、增量只追加”）。

## r1341A-4 · 重连三分：物理与逻辑、可重试与终态、按数据语义恢复（来源：同上，SHA f78a5c3e6088）

- **★物理与逻辑恢复分离**：Gateway mux 只负责恢复物理 WebSocket；每个 `RemoteStream` 在 Connection 发布可用 generation 时自己重开逻辑源。
- **★错误分级**：carrier 失败可重试；业务错误、畸形 opening item、协议违规对该逻辑流是终态，不许用自动重连掩盖。
- **★恢复按数据语义分三类**：durable journal 校验序列并换窗、`page()` 补洞；control 与 Workspace 断连时保留最后已发布值、收到新基线后原子替换；普通转发通知不重放，有状态域必须自带 baseline、cursor 或显式查询；scoped waterfall 保留自己的请求生命周期。
- **★架构上禁止 monolithic `Runtime`/`HostFrame`/`events.mux`/通用 `resync()`**：Connection 只暴露 generation 状态，Gateway 管逻辑流监督，每个 Client model 自定义“替换或续接”语义。
- **判据**：一个 `resync()` 打天下 ⇒ 通知被重放、历史错位、不同数据被同一种策略刷新；把协议违规当网络抖动重试 ⇒ 反复打同一个坏请求。
- **提升层**：工作流（断线恢复策略）／可复用 Skill（错误分级 + 语义化恢复表）。

## r1341A-5 · 读态与内容分离：位置单向推进、只认有序订阅、只认可见主视图（来源：同上，SHA f78a5c3e6088）

- **★已读/未读存 Host 内存、在会话日志之外**：读态操作永不改变模型历史——读一下不产生内容。
- **★整条记录五个字段定未读**：`sessionId`、最新已结束轮 `completedTurn`、该轮是否 `failed`（Host 亲见的执行错）、已确认的 `readTurn`、`manualUnread` 旗标；未读 = 旗标置位 或 最新已结束轮 > 已读轮。
- **★三个动作语义分开**：`unread` 只置旗标；`read` 清旗标且把读位推进到 `throughTurn`；`acknowledge` 只推进读位不改旗标。位置永不回退、永不越过 Host 最新完成轮；变更回复只报成功/失败，不回声记录。
- **★只有有序订阅能更新 Client 记录**（`mark` 在 Host 按处理序执行）；`follow` 每代 `baseline` 给全部可访问记录，之后 `changed` 每帧带一条完整已提交 `state`，重连替换上一代。
- **★确认只发生在“可见且聚焦的主视图”**：Host 侧对同一 Host 的每个 Client 都保留一份读态表，后台打开或非聚焦视图不推进。
- **判据**：把已读位塞进会话记录 ⇒ 读一下就多一条历史，重放与分页被污染；用 UI 焦点直接改读位 ⇒ 后台打开即误标已读。
- **提升层**：工具（读态协议字段与动作）／工作流（未读判定与确认时机）／可复用 Skill（“读态与内容分离、位置单向”）。

## r1347B-1 · 扩展点先于特例：插件/子能力不碰核心，缺能力就加通用缝，不为一家硬编（来源：GitHub `NousResearch/hermes-agent`·`plugins/AGENTS.md`，SHA `fa49dc66c24056d94ee9512f16b5ca0870b6b86e`，2026-12-15 r1347B 经 GitHub MCP 实拉全文；逐串命中 `A plugin MUST NOT modify run_agent.py, cli.py, gateway/run.py ...` / `If it needs a capability the framework lacks, widen the generic plugin surface (new hook, new ctx method)` / `never hardcode plugin-specific logic into core (PR #5295 removed 95 lines of hardcoded honcho argparse)` / `A hook with no concrete consumer is speculative infrastructure and is rejected` / `Never add re-export shims for an internal move`）

- **★"给它开个后门"是最贵的写法**：任何子能力（插件/脚本/子代理）都不许改主循环文件；缺能力就**扩通用缝**（新 hook、新上下文方法），然后让子能力自己用。一旦为核心加"某家专属分支"，维护成本按该家节奏绑定。
- **★没有真实消费者的缝不要提前开**：先有第二个使用者再抽象；投机设施会被拒收。同一原则也适用于"内部移动后就加回旧导入路径"——别为兼容预留空壳。
- **★公布的扩展面=对所有人的承诺**：把某名字列进公共 API（或插件白名单）等于宣布"此后不许随便改"；**绝不为过 lint/过检而列名**，需要新缝先单独 PR、写明哪个使用者在等。
- **判据**：主模块里出现"版本/厂商/角色名"分支 ⇒ 该逻辑属于子能力；出现"为了兼容而保留的空导出" ⇒ 该删。

## r1398B-2 · 可复用片段的契约：没有进出点、外部变量要声明、只有发布版被引用、插入即拷贝（来源：docs.dify.ai/en/cloud/use-dify/build/snippet.md，4,234 B，2026-12-17 r1398B 实拉；逐串命中 `it has no Start node (User Input or Triggers) and no end node (Output for Workflows, Answer for Chatflows)` / `Knowledge Retrieval and Human Input aren't supported yet either` / `Any external variables they reference ... become the snippet's Input Variables` / `an LLM node that takes its model from an environment variable keeps that model configuration as a fixed setting` / `A workflow always uses the published version, never a draft` / `The snippet is added to your canvas as a copy` / `Editing the original snippet later won't change workflows that already use it` / `Members with the Normal role don't see the snippet list`）

- **★片段是"没有进出点的中间段"**：无 Start（用户输入/触发器）、无 End（Output/Answer），Knowledge Retrieval 与 Human Input 暂不支持。→ 判据：**能被复用的恰是"纯中间逻辑"**；带入口、带检索、带人工停点的段不要抽成片段，抽了也用不上。
- **★边界靠"输入变量"显式声明，不靠上下文**：被选节点之外引用的所有东西（上游节点输出、环境变量）自动提升为片段的 Input Variables，插入后逐个接到本工作流的对应变量。→ 判据：片段里出现"隐式依赖某个全局配置"，插到别的流就会静默取空——依赖必须显式化成入参。
- **★唯一不跟随的例外是"模型"**：LLM 节点若从环境变量取模型，该配置随片段**冻结为固定值**。→ 判据：想让人换模型就别让它从环境变量取；想钉死模型就反过来利用这条。
- **★只认发布版，草稿永不生效**：编辑自动存草稿，`Publish` 后才可用，插入菜单只列已发布片段；每次发布进版本历史可回滚。→ 判据：改完忘了发布＝以为改了其实没改，排障先看目标用的是哪个发布版本。
- **★插入是拷贝，双向不联动**：改原片段不影响已用它的流，改流也不回写片段。→ 判据：把"统一升级"当卖点就会翻车；要统一就得重新插入或另建版本。
- **★可见性 ≠ 可编辑**：Normal 角色看不到片段列表，删除仅 Owner/Admin，但**任何能编辑目标工作流的人都能插入已发布片段**。→ 判据：片段等于"组织级已审代码"，谁能编辑流谁就能把它搬进自己的流。
- **提升层**：可复用 Skill（复用单元的接缝设计）／工作流（片段库治理：发布、版本、拷贝语义）。

## r1399B-3 · 同一份清单文本，用户级与工作区级解析到两个不同目录（来源：GitHub `openai/plugins`·`plugins/plugin-eval/README.md` 8,271 B，SHA `052a1761`，2026-12-17 r1399B 经 GitHub MCP 实拉；逐串命中 `in ~/.agents/plugins/marketplace.json, ./plugins/plugin-eval resolves to ~/plugins/plugin-eval` / `in <workspace>/.agents/plugins/marketplace.json, ./plugins/plugin-eval resolves to <workspace>/plugins/plugin-eval` / `This makes the plugin available across workspaces` / `Restart Codex so it reloads the local marketplace` / `make sure ./plugins/plugin-eval exists relative to the workspace root, or update the source.path accordingly`）

- **★`source.path` 是相对"清单所在层的父目录"，不是相对仓根**：`~/.agents/plugins/marketplace.json` 里的 `./plugins/x` → `~/plugins/x`；`<workspace>/.agents/plugins/marketplace.json` 里的**同一字符串** → `<workspace>/plugins/x`。→ 判据：**同一段清单文本换位置就变义**；搬清单必须同步改 `source.path`，否则装完指向空目录。
- **★只有两档作用域**：用户级（`~/plugins` + `~/.agents/plugins`，跨工作区可用）与工作区级（`<workspace>/plugins` + `<workspace>/.agents/plugins`，只在该仓）。→ 判据：先定"给谁用"再选目录，不存在第三档折中。
- **★装的是符号链接，不是副本**：把包目录 symlink 进 `~/plugins` 或 `<workspace>/plugins`，改一处全端生效；改完要**重启客户端**才重载清单。→ 判据：复制安装＝以后每次升级都要逐处同步。
- **判重**：`~/plugins` 全库 0 命中；`00_总目录` 里的用户级/工作区级条目讲的是**技能仓库层**（`D:\腾讯AI\skills` 与工作区），与本条讲的**插件清单解析层**不同轴，重叠约 30%。
- **提升层**：工具（安装位置与路径解析）／工作流（分发作用域选择）。

## r1404B-2 · 技能加载是"会话快照"：默认复用、显式才刷、同摘要静默；30 分钟安全重扫兜底（来源：同上页 `tools/skills.md`，55,039 B，同轮实拉；逐串命中 `snapshots eligible skills when a session starts and reuses that list until a refresh trigger below applies` / `Existing snapshots keep their selected skill sources: a newly eligible skill with the same name does not replace another source's implementation during hydration` / `A safety rescan every 30 minutes catches missed events, including on filesystems without reliable native notifications` / `Sessions share immutable parsed skill facts for unchanged files while retaining their own eligibility, allowlists, and prompt selections` / `Supporting-file changes refresh sandbox copies without changing the skill catalog` / `refreshes with the same aggregate digest stay silent` / `The warning cache retains up to 1,024 paths` / `Existing sessions pick up changed file-backed skills on their next agent turn` / `Explicit OpenClaw actions request an immediate rescan`）

- **★会话起步即冻结目录，默认不追新**：启动时快照，之后复用直到触发刷新；**同名新技能不会在 hydration 时顶替另一来源的实现**（来源归属先于名字）。判据：改完技能当场没生效 ⇒ 先看会话是否还没到下一轮/没显式刷新。
- **★刷新的触发只认显式动作**：安装/更新/卸载/编辑技能、改技能相关配置、启动或重启 Gateway、新远程节点上线；`skills.load.watch` 的文件事件与 **30 分钟一次的安全重扫**兜底（无可靠原生通知的文件系统也不会漏）。`watch:false` 只是关被动重扫，显式动作与启动仍立即刷。
- **★共享"解析事实"，不共享"资格"**：未变文件会话间共享不可变解析事实；**eligibility、allowlist、prompt 选择仍各自持有**；支持文件变化只刷新沙箱副本，不改目录本身。
- **★重复刷新要静默**：同名/同配置/同来源/同优先级赢家/同 `SKILL.md` 内容 ⇒ 快照版本不变、不通知消费方；同内容副本不产优先级冲突日志；同聚合摘要的刷新在整个 Gateway 进程内保持静默，只有真正改内容或改冲突技能名才更新摘要；**转义路径告警每进程每路径只报一次（缓存 1,024 条）**，审计诊断照常每扫必报。
- **判重**：`immutable parsed skill facts`、`safety rescan every 30 minutes`、`1,024 paths` 均 0 命中；与 r1404B-1 分工：那条管**三态判定**，本条管**快照何时失效**。
- **提升层**：工作流（技能生效排障顺序）／可复用 Skill（刷新触发清单）。触发词：session snapshot、hydration 来源优先、30-minute safety rescan、shared parsed facts、silent same-digest、1,024 warning cache。
