---
name: wb-workspace-architecture
description: 将重复性知识工作设计为「文件夹即架构」的可解释工作区，含冷启动走查与迁移前引用审计。适用：搭第二大脑、上下文地图、整理研究包或重构资料库给 Agent 接手。不适用：磁盘空间清理（转 wb-storage-audit）或普通目录按内容归档（转 file-semantic-filing）。
version: 1.19.2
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

## r1236C-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1456B-1 正文预算下沉）

## r1237A-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1458A-1 正文预算下沉）
## r1238B-3 · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）

## r1243A-1 · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）

## r1252B-3 · （全文已下沉 references/knowledge-base.md 同名小节）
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

## r1274B-3 · 外来工具与导入产物的落位：自带副本不替换系统、第三方进独立子目录（全文见 references/knowledge-base.md）
## r1276A-1 · 工作区状态拆成「事实图 + 探索图」两张：程序算去重与包含、agent（全文见 references/knowledge-base.md）
## r1278A-3 · 工作目录三分与「带起止标记的忽略段」：共享工件入库、报告默认本地（全文见 references/knowledge-base.md）
## r1280A-1 · 单写者准入：写权限由多方合取、路径/心跳/超时不构成授权（全文见 references/knowledge-base.md）
## r1280C-2 · 写边界由挂载点与文件描述符决定，不由路径字符串决定：根只读 + 单点可写（全文见 references/knowledge-base.md）
## r1294C-1 · 提交时自动检查按"快→慢"排序、装完拿这次提交当冒烟测试（全文见 references/knowledge-base.md）
## r1302C-3 · 能力接缝必须是“定义/提供者/消费者”三角，单有一个角色不算接缝（全文见 references/knowledge-base.md）
## r1318A-3 · 派生快照只留窗口，可执行历史一条不动，合并后必须重验保留集（全文见 references/knowledge-base.md）
## r1319A-2 · 替换用“位置跨度 + 成员清单”记账，不能拿数值区间当真相（全文见 references/knowledge-base.md）
## r1319B-3 · 落盘目录四条硬线：私有根、仅属主独占创建、名字派生不等于建议名（全文见 references/knowledge-base.md）
## r1322A-1 · 一回合“改了什么”要两路取证：git 树差 + 文件工具整文件捕获（全文见 references/knowledge-base.md）
## r1323A-1 · 能力注册面：层与层内是两套裁决，失败根不贡献候选，发现只认两种形态（全文见 references/knowledge-base.md）
## r1324C-3 · 候选发现只读投影、同目录只给布尔；发现面 ≠ 授权面要写成已知限制（全文见 references/knowledge-base.md）
## r1326B-1 · 产物归属与落位：调用方持有字节、生成侧只留输出库（全文见 references/knowledge-base.md）
## r1326C-2 · 工作树池的位置与写权限：池随当前 checkout（全文见 references/knowledge-base.md）
## r1328B-2 · 执行强度是“报告事实”不是“承诺”：partial 必须显式暴露（全文见 references/knowledge-base.md）
## r1329B-2 · 附件准入由能力声明决定：缺省即拒绝，判定在服务端执行处而非提交端（全文见 references/knowledge-base.md）
## r1330B-3 · 受管环境命名空间：先剔继承的 DSH_* 再按快照最后合并，调用方（全文见 references/knowledge-base.md）
## r1330C-3 · 外部事件建会话的顺序：先快照→校验预设→建或取（全文见 references/knowledge-base.md）
## r1331A-3 · 可执行查找与执行世界：与挂载文件系统同一命名空间，含分隔符的相对路径必须（全文见 references/knowledge-base.md）
## r1331B-2 · 会话目录一个读取点、一个事件，变更只属单会话（全文见 references/knowledge-base.md）
## r1332B-3 · 存储位置与可读性分离：host path 只回答"在哪（全文见 references/knowledge-base.md）
## r1333A-3 · 路径先解析成不透明目标，跨能力只换坐标不解析身份；文件 IO 不设超时（全文见 references/knowledge-base.md）
## r1333B-3 · 一个 provider 槽位不等于独占桌面；取消追不回已送达的输入（全文见 references/knowledge-base.md）
## r1337B-1 · 标识用合成 id、名字与路径三方解耦：路径化 id 会漂（全文见 references/knowledge-base.md）
## r1337B-3 · 两处写可能分家时先落"意图标记"：启动只解有标记的未完成变更——创建回滚（全文见 references/knowledge-base.md）
## r1337B-4 · 归属以记录的顺序账为准、不从 cwd 反推；目录"查不到"保留既有归属（全文见 references/knowledge-base.md）
## r1340A-1 · 标签页认领按“优先带→最长匹配→注册序”三级排序；一个 kind（全文见 references/knowledge-base.md）
## r1340A-2 · 打开是“认领→聚焦→落座→展开”一步一历史；四个选项各管一件事（全文见 references/knowledge-base.md）
## r1340A-3 · 标签身份是 `(kind, address)`，标题开页即定格（全文见 references/knowledge-base.md）
## r1340A-4 · 文档渲染器注册表保留全部实现并可热切（与 kind 替换相反）；后缀匹配（全文见 references/knowledge-base.md）
## r1340A-5 · 文件观察先给 ready 再给变化帧；`absolute（全文见 references/knowledge-base.md）
## r1341A-1 · 六层所有权固定：Host 独占权威，Client model 只做镜像（全文见 references/knowledge-base.md）
## r1341A-2 · boot 分两级准入，根挂载只许一次（全文见 references/knowledge-base.md）
## r1341A-3 · 每代必给完整基线，换代即原子换窗，page 只补旧史与洞（全文见 references/knowledge-base.md）
## r1341A-4 · 重连三分：物理与逻辑、可重试与终态、按数据语义恢复（全文见 references/knowledge-base.md）
## r1341A-5 · 读态与内容分离：位置单向推进、只认有序订阅、只认可见主视图（全文见 references/knowledge-base.md）
## r1347B-1 · 扩展点先于特例：插件/子能力不碰核心，缺能力就加通用缝，不为一家硬编（全文见 references/knowledge-base.md）
## r1398B-2 · 可复用片段的契约：没有进出点、外部变量要声明、只有发布版被引用、插入即拷贝（全文见 references/knowledge-base.md）
## r1399B-3 · 同一份清单文本，用户级与工作区级解析到两个不同目录（全文见 references/knowledge-base.md）
## r1404B-2 · 技能加载是"会话快照"：默认复用、显式才刷、同摘要静默；30（全文见 references/knowledge-base.md）
## r1456B-1 · 快照只存"不可重生成"的文件：可重建的产物留在版本外，回滚时重跑生成（全文见 references/knowledge-base.md）
## r1458A-1 · 回滚必须"代码与对话同一事务"：把会话树、快照、压缩、子代理分支（全文见 references/knowledge-base.md）
## r1466B-1 · 上下文文件：路径陈述会自愈，规则陈述必须配校验（全文见 references/knowledge-base.md）
## r1502B-2 · 挂载路径要校验两遍，第二遍按"最深已存在祖先"解析后再判（全文见 references/knowledge-base.md）
## r1557C-2 · 自动化的会话归属：后续请求排进正在跑的那一次，摘要换版也不许跳到别的会话（全文见 references/knowledge-base.md）
