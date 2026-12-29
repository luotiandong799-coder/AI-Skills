# 技能同步运营

**一句话结论：同步是"拉候选、审一遍、接受即升版"的供应链，不是实时挂载——线上永远只跑"最后被接受的版本"，阻断态与未审完的变更都不许进。**

## r1389A-1 · 接受更新才升版、已发布使用方钉旧版；审阅期间源又变 ⇒ 一次都不应用

- **来源**：n8n《Skills》（docs.n8n.io/build/agentic-context-management/skills，1,072,841 B 原始页，2026-12-17 r1389A 实拉；命中 `Each accepted update creates a new version of the skill` / `Published agents keep their version until you publish them again` / `If the repository changes while you review, n8n applies none of the updates and asks you to review the latest changes`）。
- **★更新的原子单位是"一次接受"**：源里改了不等于技能变；改动先存为待审更新，接受那一刻才生成新版本。
- **★版本对使用方是钉住的**：已发布的 agent 继续用旧版，直到重新发布——所以"改了源"和"线上生效"之间隔两道门（接受 + 重发）。
- **★审阅期间源又动 ⇒ 全部作废重审**：不是"应用一部分"，而是提示按最新变更重来；否则你验的和你装的是两份内容。
- **判据**：上游 commit 已合但线上行为没变 ⇒ 先查待审更新与重发这两个闸。**提升层**：工作流（技能供应链的接受与发布闸门）。

## r1389A-2 · 连接冲突按作用域判：全局已连直接拒、同域拒并指路、他域可见告警、不可见静默

- **来源**：同上（命中 `n8n compares the repository, not the branch or the folder in the link` / `Global … n8n blocks the import` / `A project that you can't see … n8n shows no message`）。
- **★比较的是"仓库"不是分支或子目录**：同一仓库换分支/换子目录都算同一个源。
- **★四种冲突处理**：已在 **Global** 连过 ⇒ 直接拒（人人已可用，不必再导）；在**你选的同一作用域**连过 ⇒ 拒并给出"查看已有源/继续导入其余技能"的路；在**你能看见的别的项目**连过 ⇒ 提示但允许继续（各作用域独立持有副本与审阅）；在**你看不见的项目**连过 ⇒ 什么都不说（不泄露他人结构）。
- **★一源一凭据、凭据随作用域**：团队项目的源只能用该项目自有/共享给它的/全局凭据；个人项目用自己或他人共享的；Global 源落成实例管理员的个人项目凭据。
- **判据**：导入被莫名拒绝 ⇒ 先查仓库是否已在别的（尤其全局）作用域连过。**提升层**：工作流／工具（多作用域下的源去重与凭据归属）。

## r1389A-3 · 同步态只读、只能随源迁移；解绑不可逆且保留全部版本

- **来源**：同上（命中 `You can't edit its content in n8n or move it on its own` / `select Stop syncing … You can't undo this` / `delete the source … choose whether its skills stay`）。
- **★同步来的技能：能挂、能看版本、能下载、能删，不能就地改、不能单独搬**——要改回源仓库改，再回来接受更新。
- **★解绑是单向门**：Stop syncing 后技能留在原作用域、版本全保留、可编辑可搬，但**再也不会收到上游更新且不可逆**。
- **★删源要选两义之一**：`Delete skills`（连技能一起删，不可逆）或 `Stop syncing`（只断链、技能留下继续被用）；**有 agent 正在用时，不许删技能**，须先逐个摘除。
- **判据**：想"临时本地改一下再继续同步" ⇒ 做不到，只能解绑或改源。**提升层**：可复用 Skill（同步态边界与解绑决策表）。

## r1389A-4 · 自动发现与限额是可预期口径：只认 SKILL.md、8 层、200 个、超限按目录优先级保

- **来源**：同上（命中 `up to 8 folders below the link` / `It lists at most 200 skills` / `skips the node_modules, .git, vendor, and third_party folders` / `A skill folder inside another skill folder belongs to the outer skill` / `name … 128 characters` / `description … 1,024 characters` / `65,536 characters`）。
- **★发现规则**：只收含 `SKILL.md` 的文件夹、最多下探 8 层、单链接最多 200 个（更多就改链到子文件夹）；跳过 `node_modules`/`.git`/`vendor`/`third_party`；**技能套技能时内层归外层**（内层不会被单独导入）。
- **★超限时按目录优先级保**：先 `references/`，再 `scripts/`+`assets/`，再其他，依赖目录最后；审阅页会列出被舍弃的文件，并对脚本与二进制打标。
- **★字段限额**：name 128 字符且同作用域内唯一、description 1,024、指令正文 65,536；文件数 500、每文本 1,048,576 字符、总计 2,097,152 字符（二进制按 Base64 长度算）。
- **★脚本永不执行**：同步只搬内容，运行时不会跑技能里的脚本——"带脚本的技能"等于带文档，不是带执行能力。
- **判据**：仓库明明有技能却没导进来 ⇒ 查深度/200 上限/被跳过的目录/内层归外层。**提升层**：工具（导入器口径）／可复用 Skill（仓库整理规范）。

## r1389A-5 · 同步失败按"最后接受版本"降级，不等于能力下线

- **来源**：同上（命中 `Credential issue` / `Source unavailable` / `Checking delayed` / `With any status, your skills keep their last accepted version`）。
- **★三种故障态各有指向**：`Credential issue`＝凭据不可用（换凭据）；`Source unavailable`＝读不到源（仓库/分支没了、无权限、上游宕）；`Checking delayed`＝被上游限流（稍后再查，源操作里"立即检查"每源最多一分钟一次）。
- **★故障时行为固定**：技能保持最后接受版本、代理继续可用——同步是增强，不是运行前置依赖。
- **★无状态的源＝健康**：正常源不显示状态文字，悬停才看上次检查时间；"没报错"不等于"刚检查过"。
- **判据**：同步挂了但线上照跑 ⇒ 正常；此时不要"为了修复"去删源或重装技能。**提升层**：工作流（降级路径）／工具（状态语义）。

## r1396A-3 · 技能包的依赖声明是契约：可选变量不许写进必填、声明与实现不一致会被判 mismatch

- **来源**：docs.openclaw.ai `clawhub/skill-format`（8,160 B 正文，2026-12-17 r1396A 实拉；逐串命中 `Use requires.env for environment variables that must be present before the skill can run` / `Do not add optional entries to requires.env, because requires.env means the skill cannot run without them` / `If your code references TODOIST_API_KEY but your frontmatter doesn't declare it ... the analysis will flag a metadata mismatch` / `It only discovers SKILL.md or legacy skills.md files in public, non-fork repositories owned by the signed-in GitHub account` / `Total bundle size: 50MB` / `Embedding text includes SKILL.md + up to ~40 bounded UTF-8 files` / `name should match the parent directory and use 1–64 lowercase letters, numbers, or hyphens` / `All skills published on ClawHub are licensed under MIT-0`）
- **★必填与可选分两个字段**：`requires.env` = 缺了就跑不起来的硬门槛；可选变量只能进 `envVars` 并标 `required: false`——**把可选项写进 requires.env 等于把它变成装不上的前置条件**。
- **★声明要跟代码对得上**：安全分析拿"frontmatter 声明"逐项比对"代码实际引用的变量"，漏声明即 `metadata mismatch`。→ 判据：**加一个 env 就同时改声明**，两处不同步等于给自己埋一个过审失败。
- **★三个上传口的规则不一致**：网页端 GitHub 导入只收"登录账号自己名下、public、非 fork、非归档"仓库里的 `SKILL.md`；本地发布宽松得多。跨账号/第三方仓库走导入必失败，只能本地发。
- **★"文件多"不等于"能被搜到"**：单包上限 50 MB，但用于检索的 embedding 文本只含 `SKILL.md` + **最多约 40 个 UTF-8 文件**——其余文件能下载、不进检索面。判据：要被人搜到的方法，必须落在 SKILL.md 或它明确指向的工作文件里。
- **★命名与授权是平台定死的**：`name` 与父目录同名、1–64 位小写字母/数字/连字符；全站 MIT-0，**不能在 SKILL.md 里加冲突条款，也不支持付费技能**（接第三方付费服务只能在正文写清外部成本）。
- **提升层**：工具（发布前声明自检）／可复用 Skill（技能包目录与声明规范）。
- 判重：`wb-skill-sync` r1389A-1~5 管 n8n 侧的"接受即升版/作用域冲突/限额 8 层 200 个/失败降级"；本条管 **ClawHub 侧的声明契约与上传口差异**，轴在"包内元数据与代码一致性"，不重叠。

## r1518B-1 · 外部技能源只做"审阅式更新"：不自动跟随上游 · 来源：n8n《Skills》`https://docs.n8n.io/build/agentic-context-management/skills.md`（41,598 B，2026-12-22 r1518B 实拉）

- **★接仓库≠跟随仓库**：导入后 `n8n checks the repository for changes, and you decide which updates your skills get`。上游一改就自动生效的技能库，等于把别人的 main 分支变成自己的生产配置。→ 规矩：**外部源默认手动接受更新，每次接受先看 diff**；只有自己写的技能才允许自动同步。
- **源是一等对象，不是一次性导入**：一个 source 可以改 scope、改凭据、整源删除；且关掉同步后 `The sources and the synced skills stay, and agents keep using the skills`——"停止跟随"与"立即失效"是两件事。→ 判据：**先停跟随、再评估、最后才删**，别把停同步当撤回。
- **接受范围三级可选**：整仓 / 某个文件夹 / 单个 `SKILL.md`（repo / folder / one skill）。→ 大户仓库只挑目录接，别整仓拉进来再删。
- **导入前跑安全检查，作用域移动按删除处理**：导入时 `checks each one for security issues`；改作用域时 `You need permission to delete the skill in its current scope, because a move removes it from there`，且**使用者够不到新作用域时直接拒绝移动**。→ 跨域搬迁前先确认下游 agent 能看见新域，否则搬完等于下线。

## r1519B-1 · 导入分两阶段：先全量计划再落笔，被拒时一次吐全部原因且零写入

- **来源**：n8n《How import works》`https://docs.n8n.io/build/manage-workflows/n8n-packages/how-import-works.md`（29,741 B，2026-12-22 r1519B 实拉；逐串命中 `An import runs in two phases. First n8n plans it: it reads the package, works out what it would do with every entity, and collects any reason the import can't go ahead` / `You get every problem at once. A refused import returns all the reasons together in an issues array, rather than stopping at the first one` / `A refused import writes nothing` / `There's no rollback` / `Checking first makes this rare, not impossible`）
- **★先"计划"再"写"是两步，不是一步带校验**：第一阶段只做只读推演——读包、对每个实体算出"会新建/会覆盖/会跳过"、把阻断原因全收进 issues；再加许可、配额、授权校验；**零阻断才进入写阶段**。只读推演让人可以在动手前把整张变更单看完。
- **★一次给全所有问题，不是报第一个就停**：`issues` 数组一次返回全部原因，所以修一轮能修完，而不是"改一个、重跑、再报下一个"。→ 判据：批量导入/合并时，校验器如果只吐第一个错，说明它的设计目标写错了。
- **★被拒绝 = 一个字都没写**：没有工作流、文件夹、凭据、数据表、变量、标签被创建或改动。这让"先试一次"变成零成本动作。
- **★别把"先检查"当回滚**：原文直说没有事务、`no rollback`，承诺只覆盖"它能预测的问题"；写到一半掉连接，已经落盘的部分就留着，且没有清理。→ 规矩：**导入前对目标侧做快照/备份**，别指望导入器自己回滚。
- **判据**：一次导入失败后目标库"干净"⇒ 走的是两阶段；失败后留下半套实体 ⇒ 边写边校验，需要补快照。
- **提升层**：工作流（导入流程两阶段）／工具（批量导入器的 issues 聚合口径）。触发词：plan then write、issues array、refused import writes nothing、no rollback。
## r1519B-2 · 写序有理由：改动既有数据的那一步排最后，发布单独一趟且被调用者先发、依赖环最后

- **来源**：同上（逐串命中 `tags → folders → credentials → data tables → workflows → variables → publish` / `Variables go last because overwriting one is the only step that changes pre-existing data, and nothing before it reads a variable` / `Publishing is a separate pass at the end` / `The publish pass is what's ordered by the sub-workflow graph, leaves first` / `Workflows in a dependency cycle are published last`）
- **★固定写序**：标签 → 文件夹 → 凭据 → 数据表 → 工作流 → 变量 → 发布。理由不是"顺手"：标签先是因为"贴标签"本身是写工作流的一部分；**变量最后，因为它是整条链上唯一会覆写既有数据的动作，而它之前没有任何步骤读变量**（变量按名在运行时解析，不在导入时）。
- **★发布是独立的一趟，不是写入的最后一步**：所有实体的内容先全部写完，再统一做发布；否则会发出"引用了还不存在的东西"的工作流。
- **★发布顺序按依赖图拓扑**：被调用者（叶子）先发，调用者在后——被调用者没发布就发调用者必失败；**成环的一组排到最后**，因为环内谁先发都不满足。
- **★判据**：迁移/批量合并时，把"覆写既有配置"（变量、密钥、阈值、默认参数）单独排到最后一步并单独确认；发布/启用另起一趟，按依赖顺序发，环单独人工看。
- **与 r1389A-1 分工**：那条讲"接受更新才升版、审阅期源变即作废"（什么时候允许升版）；本条讲**同一批写入内部的顺序与发布趟次**（按什么顺序落）。重叠 <35%。
- **提升层**：工作流（批量写入与发布排序）。

## r1525B-3 · 增量导入的进度单位是"单个文件完成"，不是"这一批跑过"：读不完全的留着下次重试（来源：docs.openclaw.ai `plugins/knowledge/scribes`，2026-12-22 r1525B 实拉；逐串命中 `saves progress as each file finishes` / `Starting again with the same files skips unchanged files it already finished` / `the reply reports what this run processed` / `A conversation that cannot be read completely stays pending and the run reports with the count; a later run retries it` / `After a Gateway restart` / `continues eligible runs in the same session`）

- **★每完成一个文件就落一次进度**：不是整批结束后记一笔；中断后用同一批文件重跑，会跳过"已完成且未改动"的，并在回复里报本轮实际处理了什么。
- **★"没读完"不等于"读完了但没内容"**：读不全的条目保持待处理并**报出数量**，下一轮重试。→ 判据：报告里必须能区分"0 条新增"和"3 条没读进来"。
- **★重启后续跑而不是重来**：网关重启后仍在同一会话里继续符合条件的运行。→ 判据：进度必须落在能被下一次进程读到的地方，而不是只在内存里。
- **判重**：库内 `每个文件完成即落进度` · `读不全保持待处理` 均 0；与 §r1524C-1（删除验收）不同轴——那条管删，本条管增量读。**提升层**：工作流（增量导入/同步的进度语义）／可复用 Skill（增量任务检查单：进度粒度、失败可见、重启续跑）。触发词：增量导入、进度单位、未读完、pending 重试、跳过未改动、重启续跑。

## r1531C-3 · 外部技能包的可复核性：钉住"安装器版本＋commit"双指针、只按精确技能名选装、每个脚本自带测试 · 来源：GitHub `scenario-labs/skills`·`README.md`（SHA `2fd06e569b48a2aa81412c52f9de1c3a85d89837`），2026-12-22 r1531C 经 GitHub MCP 实拉

- **★"钉住一个已复核的版本"要同时钉两样**：只钉安装器版本不够，还要钉 commit——`npx skills@1.7.4 add <repo>#<commit> --skill …`；要跟进就换一个更新的 commit 再跑一次。判据：**安装器与内容各自会变**，只钉一头，另一头照样漂。
- **★装什么按"精确技能名"匹配，组名不是选择器**：CLI 的 `--skill` 只对**完全一致的技能名**生效，安装菜单里的"主题分组"无法从命令行选中（上游 issue 仍开放）。脚本/CI 场景要用默认命令或 INSTALL.md 里的角色命令加 `-y` 跳过所有交互；安装菜单默认**一个都不预选**，必须先选再回车。判据：**"能点选的东西"不一定"能命名"**——自动化路径只能依赖名字，不能依赖 UI 分组。
- **★变更可见性走 release，不走 diff 心情**：合并到 `main` 的改动由 release-please 暂存成 release PR，合并即打 tag、更新 CHANGELOG、发 GitHub release 并同步到产品 changelog；单技能改动在条目里带技能名，跨技能改动才用 `skills` 这种宽作用域。判据：**"这个技能什么时候变的"必须能从一个可订阅的地方回答**。
- **★每个族要写清"怎么造的、验证到哪一步"**：专家工具族（ZBrush/Blender/Maya/Unreal/Unity/Godot/Roblox/3ds Max/After Effects）明说来自专家教程、会议演讲与官方文档的蒸馏，**每个族目录的 README 记录构建方式与验证深度**，且必须有本机应用才能用，不依赖 MCP。判据：**"蒸馏自哪里"和"验证到什么程度"是两条必填元数据**，缺一条就无法判断该不该信。
- **★带脚本的技能必须带测试，且 lint 与 CI 同源**：每个核心技能附带的脚本在 `tests/<name>/` 有测试套件，专家工具按族各一套；`pnpm run validate` 跑的就是 CI 那套内容检查，提交信息与 PR 标题由 commitlint 单独校验（PR 标题会成为 squash 提交头）。判据：**"本地能过"必须等于"CI 能过"**，否则校验只是仪式。
- **判重**：`wb-skill-sync` §r1389A-1~5 管"接受即升版/作用域冲突/发现限额/失败降级"，§r1396A-3 管声明与代码一致；本条管**可复核安装的双指针、精确名选择器、release 变更可见性、构建与验证深度元数据、脚本测试与 CI 同源**，重叠约 35%。
- **提升层**：工作流（外部技能包引入与复核）／工具（pin 安装）／可复用 Skill（第三方技能包验收清单）。触发词：pin installer and commit、`--skill` exact name only、group not selectable、`-y` for CI、release-please changelog、how it was built and how far verified、every script has a test suite、validate equals CI。

## r1534C-2 · 同名技能谁生效由七级来源定序；改了文件不等于当前会话生效，revision 冲突下先回滚再合并 · 来源：docs.openclaw.ai `tools/skills.md`（24,539 B）＋`concepts/agent.md`，2026-12-22 r1534C 逐站实拉；逐串命中 `When the same skill name appears in several places, the highest source wins` / `Workspace skills` / `<workspace>/.agents/skills` / `~/.agents/skills` / `<state-dir>/skills` / `workshop-skills` / `Bundled skills` / `skills.load.extraDirs` / `up to 6 levels deep` / `A skill's name, slash command, and allowlist entry come from its name field, or from the directory name when name is missing` / `An existing session keeps the revisions it has until you attach or refresh the skill` / `A new session selects up to 64 enabled library skills, personal skills first` / `If someone else saved first, your edit fails with a conflict` / `You can roll back to a kept revision` / `Do not edit library files on disk`

- **★同名技能不是"后装的赢"，是"位置高的赢"**：工作区 `skills/` ＞ 工作区 `.agents/skills/` ＞ 个人 `~/.agents/skills/` ＞ 托管库 `<state-dir>/skills` ＞ workshop ＞ 内置 ＞ `extraDirs`/插件。**子目录最深 6 层，技能名取自 frontmatter 的 `name`，缺省才取目录名**——所以把技能塞进多层子目录不会改它的名字，也不会改它的优先级来源。判据：出现"我明明改了却没生效"，先看是不是被更高优先级的同名副本压住了，而不是去改版本号。
- **★"改完文件" ≠ "当前会话生效"**：新会话取最新 revision；**已开的会话沿用旧 revision，直到你 attach/refresh 那个技能**；新会话最多选 64 个库技能，个人技能优先。判据：改完必须开新会话或显式刷新，否则你会拿旧版验证新版然后得出"没生效"的错误结论。
- **★revision 是并发安全的粒度，冲突是特性不是故障**：保存即发布新 revision；**别人先存，你的编辑直接失败（冲突），而不是静默覆盖**；可回滚到保留的 revision。判据：多 agent / 多设备同时改同一技能，正确做法是"冲突 → 取最新 → 重放自己的改动"，而不是放宽成后写覆盖。
- **★限额是硬的，会决定技能怎么切**：每技能 256 个文件、单文件 1 MiB / 单技能 8 MiB、每轮读入的技能文件合计 8 MiB。判据：往技能里塞大二进制/大语料必然撞墙，语料放仓库、技能只留入口。
- **★库文件不许在磁盘上直接改**：要走控制台、库 CLI 或 agent。判据：绕过接口手改会让 revision 与磁盘不一致，回滚和冲突检测全部失效。
- **判重**：§r1531C-3 管"外部技能包钉安装器版本 + 精确技能名选装"，§r1525B-3 管增量导入的进度单位；本条管**运行时的加载定序与生效边界（优先级 / 会话快照 / revision 冲突 / 限额 / 不许绕接口）**，重叠约 20%。
- **提升层**：工具（技能落位与命名）／工作流（改完先刷新会话再验证）／可复用 Skill（技能库治理五问：谁压谁、何时生效、冲突怎么并、限额多少、能否绕接口）。触发词：highest source wins、workspace skills、agents/skills、state-dir/skills、workshop skills、extraDirs、refresh skill、64 skills、revision conflict、256 files、8 MiB。

## r1537C-1 · 同名技能"谁赢"由七级来源决定，而"能不能用"另由 frontmatter 门控决定——两套规则别混着排障（来源：docs.openclaw.ai `tools/skills.md`（24,539 B，2026-12-22 r1537C 实拉）；逐串命中 `When the same skill name appears in several places, the highest source wins` / `Workspace skills` / `Personal agent skills` / `Managed / local skills` / `Bundled skills` / `Extra directories` / `You can group skills in subfolders, up to 6 levels deep` / `A skill's name, slash command, and allowlist entry come from its name field, or from the directory name` / `If a session runs in a different workspace, OpenClaw also loads that workspace's skills/ and .agents/skills/ at the lowest precedence. It does not load skills from a parent repository` / `always ... bypassing requires.bins, requires.anyBins, requires.env, requires.config` / `os ... Hard platform filter ... always does not override it` / `requires.bins is checked on the host. A sandboxed agent also needs the binary inside the container` / `Downloads are capped at 256 MiB` / `OpenClaw does not read the pre-July 2026 metadata.clawdbot block`；全库 `加载顺序` 0 · `requires.bins` 0 · `256 MiB` 0）

- **七级来源、高者胜**：工作区 `skills/` ＞ 工作区 `.agents/skills` ＞ 个人 `~/.agents/skills` ＞ 受管 `<state-dir>/skills` ＞ Workshop ＞ 内置（与 Custodian 同级）＞ `extraDirs`+插件。**同名不同源时不会合并，也不会报冲突**，直接按级取一；排障先问"这份到底来自哪一级"，而不是改内容。
- **跨工作区只加最低优先级的两个目录**，且**不向上级仓库找技能**；`OPENCLAW_STATE_DIR` 若不是 `~/.openclaw`，个人目录 `~/.agents/skills` 不加载。子目录可分组到 6 层；技能名取自 `name` 字段，缺省才用目录名——**改名会影响斜杠命令与 allowlist 键**。
- **门控是 eligibility 不是加载顺序**：`metadata.openclaw.requires.{bins,anyBins,env,config}` 与 `os` 共同决定"能不能被选中"；`always: true` 可越过 requires 但**越不过 `os`**。没写 `metadata.openclaw` 的技能默认恒可用。
- **`requires.bins` 查的是宿主**：沙箱里的 agent 还需要容器内有该二进制（用 `setupCommand` 或自定义镜像）；只在宿主装了 → 技能被判可用但一跑就失败，这是最常见的"技能加载了却不工作"。
- **安装器有固定挑选顺序**：brew → uv → node 管理器 → go → download；全为 download 时逐条列出。download 必须有 `url`，可选 `sha256`、`archive`、`extract`、`stripComponents`、`targetDir`（默认 `~/.openclaw/tools/<skillKey>`），**下载封顶 256 MiB**；brew 不自带、Linux 容器无 brew 时该类安装器直接隐藏。
- **旧元数据键会被静默忽略**：2026 年 7 月前的 `metadata.clawdbot` 不再读，门控与安装提示全部失效——升级后"技能突然不被识别"先查这个键名。

## r1557C-1 · 装/换技能与插件前先判"源与目标是否重叠"：重叠就停，并指名重叠文件夹（来源：docs.openclaw.ai `releases/2026.12.16`（60,156 B，2026-12-23 r1557C 一手实拉）；逐串命中 `Stops plugin, hook and skill replacements before they can delete or modify the local files you're installing from` / `The error explains which folders overlap`）
- **★替换前先做路径重叠判定**：源目录与目标目录**相等，或一方是另一方的祖先目录** → 直接拒绝执行，不做"先备份再覆盖"的补救。判据：替换动作本身会改写安装源时，任何中断都会留下半个技能。
- **★错误信息必须点名文件夹**：报出**具体哪两个路径重叠**，不要只说"路径冲突"——否则用户只能靠猜去改配置。
- **★适用范围写成清单**：plugin / hook / skill 三类替换都走同一道闸；从"解压后原地安装"、"技能来源就在技能库里"这类场景最容易踩。
- **判据**：源与目标的关系只有三种——相等、互不相关、一方包含另一方；只有第二种可执行。
- → **提升层**：工具（安装器前置校验）／工作流（技能库自装自检）。触发词：overlap、source equals target、ancestor directory、skill replacement blocked。

## r1558A-1 · 技能发现有两个隐形天花板：默认扫描上限 200 条，且深审覆盖面不能被功能开关剪掉（来源：docs.openclaw.ai `releases/2026.12.18`（正文 296,580 B / sha256 9e6c5f50b5035188，2026-12-23 r1558A 一手实拉）；逐串命中 `Fixes lists and lookups missing skills saved directly in Skill Workshop's own unshared folder beyond the scan limit, which defaults to 200` / `Deep security audits also check direct entries beyond that limit, even if Workshop is disabled or shares its folder`）
- **★清单长度 ≠ 库里数量**：直接存进产品自有"未共享文件夹"的技能，**超出扫描上限（默认 200 条）就不再出现在列表与查找里**。→ 判据：报"技能找不到/没被选中"之前先数上限，别先怀疑名字或优先级。
- **★深审的覆盖面由"文件在哪个目录"决定，不由功能开关决定**：Workshop 被关掉、或该文件夹已经被共享出去，**深审仍要扫到超出上限的那些直接条目**。→ 判据：安全审计不许继承"功能已关闭/已共享"这类状态，否则关一个开关就把审计面关了。
- **★三个数要分开记**：可见清单条数 / 扫描上限 / 审计范围。混成一个数，就会出现"扫到了但没显示"（以为没有）和"显示了但没审"（以为安全）两种误判。
- **★排障顺序**：是否同名被更高优先级压住（见 r1534C-2）→ 是否超出扫描上限（本条）→ 是否功能开关把它挡了。顺序反了会把枚举问题当内容问题改。
- **判重**：§r1534C-2/§r1537C-1 管"同名谁赢、能不能被选中"；本条管**枚举与审计的覆盖边界（扫描上限 / 功能开关 / 直接条目）**，重叠约 25%。
- → **提升层**：工具（枚举与审计边界）／工作流（技能缺失排障顺序）／可复用 Skill（发现完整性三问：扫到没、显示没、审到没）。触发词：scan limit、200 skills、unshared folder、audit beyond limit、workshop disabled。

## r1559A-1 · 技能目录要外置成"按需拉的清单"，且单行大清单被截断后会伪装成"只有前几条"（来源：GitHub `google/skills`（官方 Agent Skills 集合）·`skills/developers/finding-google-skills/SKILL.md`（SHA 7dc7d1d3d57ae0cd278e33b05a8a033289f5bbd2，2026-12-23 r1559A 经 GitHub MCP 实拉全文）；逐串命中 `The catalog lives outside this file and is fetched on demand, so loading this skill costs almost nothing until a lookup actually happens` / `The catalog is over 250 KB on a single line and may not fit in a single tool result; a truncated preview is alphabetical, so it reads as though only the first few products exist` / `Fetch the file and narrow it in the same command, with && between the steps` / `Make that one filter wide enough to show every candidate (several terms at once, such as "gke|kubernetes"), so the catalog is searched only once per request` / `Carrying one into a later run is not`）
- **★路由技能自身要薄到几乎不占上下文**：把几百条技能元数据放进仓库里的 `index.json`（外置目录），技能正文只写"去哪拿、怎么过滤、怎么装"；查一次才拉一次。
- **★单行大 JSON 被工具结果截断后，会伪装成"只有前几个"**：截断预览是**按字母序**的，看起来产品只有 A 开头那几个——这是"目录不完整"最隐蔽的形态，比报错更危险。
- **★解法是"拉取与过滤同一条命令"**：`fetch && filter`，filter 一次放宽到多个词（`"gke|kubernetes"`），保证每个请求只搜一遍目录；不要"先拉全文再慢慢读"。
- **★目录的生命周期按会话**：同一会话内已成功取回的目录可复用；**跨会话一律重拉**（目录在变，存下来的副本会静默过期），也别把目录摘要写回对话。
- **判重**：库内 `skills_index.json`（agent-capability-assembly r1433B 区）讲"发现清单 vs 组合清单两份"，`wb-max-token-saver` r1238A 讲 tool search 的按需加载；本条讲**目录外置 + 单行截断假象 + 一次过滤**，重叠约 35%。
- → **提升层**：工具（技能目录外置与检索）／工作流（fetch+filter 一体）。触发词：skill catalog、index.json、按需拉取、截断预览、alphabetical preview、fetch and filter。

## r1559C-1 · 清单校验有作用域：默认档连编造的 ID 都能过，导入/改过的必须升档且"通过≠适配"（来源：GitHub `sickn33/agentic-awesome-skills` · `docs/users/aas-core.md`（SHA 956da878fb17a91b6ce22509a660d8bbcd0a385d，2026-12-23 r1559C 经 GitHub MCP 实拉全文）；逐串命中 `validationScope: "structure"` / `catalogChecked: false` / `A made-up ID can pass this check` / `stack validate --catalog` / `validationScope: "catalog"` / `Structural and identity validity does not certify semantic fit, compatibility, setup correctness, operational safety, or safety to apply`）
- **★校验必须回显"校到了哪一层"**：默认只查结构（字段齐全、ID 语法、去重），返回值里写清 `validationScope` 与 `catalogChecked:false`——不写这两个字段，用户会以为"绿了=能用"。
- **★结构档拦不住假 ID**：原文直说"编造一个 ID 也能过"。凡清单来自**导入或手改**，一律升到 catalog 档（连包裹名＋版本＋摘要＋每个 ID 一起核），否则装到一半才发现有空 ID。
- **★四类失败要对号入座**：清单本身坏（改字段）／本地缓存的目录没通过摘要验证（换检查点或给缓存）／清单钉的目录与手里这份不一致（比 package+version）／ID 在钉住的目录里查不到（回搜索重选）——四件事的修法完全不同，报同一个"校验失败"等于没报。
- **★边界要写进结论**：结构＋身份有效，**不证明语义适配、兼容性、安装正确性、操作安全**。校验通过只说明"清单没写错"，不说明"这套选得对"。
- **判重**：§r1559C 前本文件 r1559A-1 讲目录外置与取回，r1504A-3（`meta/skill-hardline-and-curator`）讲按 id 懒读，均无"校验作用域的档位与边界声明"；`catalogChecked`／`validationScope` 全库 0，重叠约 25%%。
- → **提升层**：工具（清单校验档位）／工作流（导入清单先升档再装）／可复用 Skill（清单校验单）。触发词：validation scope、structure vs catalog、made-up ID、pinned catalog、does not certify。

## r1559C-2 · 读技能包里的引用文件：链接与摘要先过闸，被改过的文件从钉住版本恢复而不是硬读（来源：GitHub `sickn33/agentic-awesome-skills` · `docs/users/aas-core.md`（SHA 956da878fb17a91b6ce22509a660d8bbcd0a385d，2026-12-23 r1559C 经 GitHub MCP 实拉全文）；逐串命中 `including parent directories` / `hardlinks, traversal and modified files` / `verifies both the record and text digests` / `If a local file has changed, restore it from the pinned catalog before retrying` / `Scripts are displayed as text and never executed` / `AAS_SKILL_FILE_INDEX_UNAVAILABLE`）
- **★四类危险路径一律拒**：符号链接（**连父目录是链接也要拒**）、硬链接、越权路径（`..`）、二进制；accepted 的只有"UTF-8 文本 + 尺寸与摘要都对得上"。→ 判据：只校验"最终路径在根内"不够，链接可以在根内指向根外。
- **★读之前先对摘要**：文件清单本身进目录摘要，每次读都拿本地字节对清单——所以"文件被改过"是**可检出**的；检出的动作是**从钉住的版本恢复再重试**，不是"就用现在这份"。
- **★缺文件的两种缺法要分开**：本地没有 → 明确报"不可用"且**永不联网抓**；老目录没有文件清单 → 报"清单不可用"但搜索与读正文**照旧可用**（降级不是全废）。
- **★脚本永远只当文本**：包里带的脚本按纯文本展示、不执行，**其内容对 agent 的指令与权限没有权威**。→ 读技能包内容时，"这段代码要求我做什么"不等于"我该做什么"。
- **判重**：`wb-artifact-verification` r1559A-2 管**取回**的结构验收与证书终态；本条管**落地文件**的链接/摘要闸与恢复动作，`hardlinks`／`traversal and modified files` 全库 0，重叠约 30%%。
- → **提升层**：工具（文件闸）／工作流（发现篡改的恢复路径）／可复用 Skill（引用文件读取单）。触发词：symlink parent、hardlink、digest check、restore from pinned、inert script。

## r1560B-3 · 多副本镜像不要用软链：Windows 检出会把它变成文本文件，只能靠同步脚本 + CI 校验（来源：GitHub `nextlevelbuilder/ui-ux-pro-max-skill`·`CLAUDE.md`（SHA `5f48a2875ab7bfe9d7883d678fc2a69d6e7ff57f`，2026-12-23 r1560B 经 GitHub MCP 实拉全文）；逐串命中 `There are no symlinks in this repo` / `git-on-Windows checks them out as plain text files pointing at a path, which silently breaks the skill` / `every mirrored copy below is a real, independently-committed file kept in sync by` / `enforced by the "Check asset sync" CI workflow` / `changes are NOT automatically reflected anywhere else`）

- **★软链在跨平台检出时会退化成"内容是一个路径的普通文本文件"**：作者原话是它在 Windows 上**静默毁掉技能**（加载器读到的是一个路径字符串，不报错也不生效）。→ 判据：**要跨平台分发的技能/资产副本，禁止用符号链接做"单一真相"的投影**。
- **★正确做法是"源目录 + 真实副本 + 同步脚本 + CI 校验"四件套**：每个镜像副本都是独立提交的**真实文件**，由 `sync-assets` 脚本从源目录镜像过去，再由 CI 的"Check asset sync"作业比对；编辑只改源目录，**改完不跑同步就等于没改**。
- **★同步与校验要分成两条命令**：一条写（sync），一条只验（check，且不需装依赖）——CI 与本地预检复用同一条校验，才不会出现"我这儿是新的、CI 说是旧的"。
- **★判据**：把"手动复制一份"当同步机制 ⇒ 迟早漂移；把软链当同步机制 ⇒ Windows 上静默坏。两者都要换成**可校验的生成步骤**。
- **判重**：`软链`/`符号链接` 在库内 28/51 文件，讲的多是**安全边界与越根逃逸**（如 `skills-security-check` 的 symlink-escape、`wb-execute-discipline` 的 `allowSymlinkTargets`）；本条讲**分发形态选择**（副本 vs 软链）与 CI 同步守卫，重叠约 20%。**提升层**：工具（同步/校验命令对）/ 工作流（改源→同步→校验→提交）。触发词：no symlinks、git-on-Windows、plain text file、mirrored copy、sync-assets、check assets、CI 校验。

## r1560C-2 · 名字分两套、版本分两件：slug 是路由键，tag 是指向版本的指针（来源：同上 skill-format 页面，2026-12-23 r1560C 实拉）；逐串命中 `ClawHub keeps the routable slug and catalog display name separate` / `so existing names from other clients remain publishable and are not silently rewritten` / `Catalog lists may shorten long names visually without changing the stored name` / `Package scopes must match the ClawHub publisher handle exactly` / `Package slugs must be lowercase and npm-safe` / `Each publish creates a new version (semver)` / `Tags are string pointers to a version; latest is commonly used`

- **★路由名与展示名分开存**：`slug`（由目录名派生、小写、npm 风格、作用域必须与发布者 handle 完全一致）决定**能不能被解析到**；展示名可以另外叫，别的客户端带过来的名字不会被静默改写；列表里对长名的缩短只是**视觉**处理，不改存储值。→ 判据：**改名改的是展示层，改 slug 等于换身份**（旧链接断）。
- **★版本不可变，tag 才是可移动的指针**：每次发布**新建**一个 semver 版本，`latest` 之类只是指向某个版本的字符串；"升级/回滚"是移动指针指向另一个既有版本，而不是改写版本本身。→ 判据：**想"改已发布的 1.2.0"就是错的**，只能发 1.2.1；想回滚就移 tag。
- **★作用域是身份的一部分**：包作用域与发布者 handle 必须逐字一致，跨账号接管同名包在格式层就被挡。
- **判重**：`wb-skill-sync` r1396A-3 已落"name 与父目录同名、1–64 小写、MIT-0、不支持付费"，本条补的是**两套名字的分离**与**版本/tag 语义**（`routable slug` 全库仅 2 处且非此义），重叠约 25%。**提升层**：工具（注册表身份模型）/ 工作流（发布与回滚的正确动作）。触发词：routable slug、catalog display name、npm-safe、scope 必须匹配 handle、semver 新建、tag 指针、latest 可移动。

## r1562C-3 · 安装预览只生成命令不执行，且 tag 会漂移必须钉 commit；顺带三条协议硬上限（来源：GitHub `sickn33/agentic-awesome-skills` `docs/users/aas-core.md`（SHA `63d0205fa12ca87a58d775069141237b83c0fc82`，2026-12-23 r1562C 重拉）；逐串命中 `always prepares --dry-run` / `reads no project source, chooses no skills, executes nothing` / `Release tags can move. Verify the full commit against the release, add --commit <full-sha> if missing and repeat the preview with this pin before authorizing installation` / `characters such as ? or reserved names such as CON are rejected before a command is prepared` / `bounds every complete JSON line, including its newline, to 256 KiB` / `The stdio queue accepts at most 32 pending frames` / `Notifications have no reply ... they must not be used for operations that require a confirmed result`）
- **★预览命令必须是"可复制但不会执行"的**：`stack install-preview` 只读清单与已验证目录，**不读项目源码、不选技能、不执行任何东西**，并**始终带 `--dry-run`**；返回的是 shell 引号处理过的命令字符串 + executable/argument 字段。→ 判据：任何"帮我装一下"的动作都先产出干跑命令给人过眼，别让工具自己拍板落盘。
- **★tag 会移动，安装前必须钉完整 commit**：原文 `Release tags can move`——要核对 release 对应的完整 commit，缺 `--commit <full-sha>` 就补上并**带着 pin 重跑一次预览**再授权安装。→ 判据：按 tag 安装 = 按"当前指针"安装；同一条命令换个时间可能装到不同字节。
- **★目标路径的非法字符在"生成命令前"就拒**：与安装器同一套文件名校验，`?` 之类字符、`CON` 之类保留名在**准备命令阶段**直接失败，不留给执行阶段报错。→ 判据：路径校验前置到预览，能把失败挡在"还没动手"。
- **★协议层的三条硬上限（超了不是慢，是收不到）**：stdio **每个完整 JSON 行（含换行）≤256 KiB**，普通请求与无关元数据仍保留 4 KiB 基础限制，只有清单/台账类大参数工具可用大帧；待处理帧队列**最多 32**，超载返回带请求 ID 的 `AAS_MCP_QUEUE_FULL` 让人减少并发重试；**通知没有回复**，包括超载时——需要确认结果的操作一律不能用通知。→ 判据：大 JSON 一次发不进去，改用紧凑 JSON 或走 CLI 检查器；批量并发请求要预留队列余量。
- **判重**：`install-preview` 0 · `AAS_MCP_QUEUE_FULL` 0 · `queue full` 0 · `reserved names` 0 · `--commit` 与 `release tag` 仅 `wb-skill-authoring`/`wb-release-maintain` 的发布语境（谈版本号与发布，非"tag 漂移钉 sha 后重跑预览"）。**提升层**：工具（预览/钉 sha）/ 可复用 Skill（安装前检查单）。触发词：install-preview、--dry-run、--commit full-sha、CON 保留名、256 KiB 帧、queue full。

## r1563C-3 · 跨体系迁移的字段映射与安全边界：先 dry-run 预览、源文件不动、迁移前先备份（来源：docs.openclaw.ai `install/migrating-claude`（4,681 字符），2026-12-23 r1563C 一手实拉；逐串命中 `You see a preview first, with secrets hidden, and your Claude files do not change` / `also makes a verified backup` / `Project CLAUDE.md and .claude/CLAUDE.md content is copied or appended into the OpenClaw agent workspace AGENTS.md` / `User ~/.claude/CLAUDE.md content is appended into workspace USER.md` / `Claude skills with a SKILL.md file are copied into the OpenClaw workspace skills directory` / `Onboarding can import only into a fresh OpenClaw setup`）
- **★迁移必须"三不"**：**先预览**（secrets 隐藏）→ **源文件不改** → **迁移前先做已验证备份**。→ 判据：任何"顺手把旧目录搬过去"的做法，都在拿原环境做赌注。
- **★按语义层级映射，不是整体搬运**：项目级 `CLAUDE.md` / `.claude/CLAUDE.md` → 工作区 **AGENTS.md**（复制或追加）；用户级 `~/.claude/CLAUDE.md` → **USER.md**；MCP 定义来自 `.mcp.json` / `~/.claude.json` / `claude_desktop_config.json`；**带 `SKILL.md` 的技能**才复制进 skills 目录；`.claude/commands/` 下的命令 Markdown 单独迁。→ 判据：项目纪律与个人偏好混进同一个文件，之后无法按层回滚。
- **★已有环境不要用 onboarding 导**："Onboarding 只能导入到全新环境"，已成型的装法走 `migrate` 通道。→ 判据：导入工具选错会覆盖现有配置，先看当前是否"全新"。
- **★dry-run 与 apply 分两条命令**：先 `migrate claude --dry-run`，确认后 `migrate apply claude --yes`，可用 `--from <path>` 指定具体 home 或项目根。→ 判据：没有 dry-run 一步的迁移工具，不要直接跑。
- **判重**：`migrating-claude` 相关路径此前未被挖（该页在"全库从未提过"的 181 页清单内）；库内 `dry-run` 468 处均为各工具自身的演练开关，与**跨体系字段映射**无关；`CLAUDE.md` 537 处多为对照提及，未落映射规则，重叠约 25%。**提升层**：可复用 Skill（迁移映射表 + 三不原则）／工作流（导入前 dry-run 与备份）。触发词：migrate claude、dry-run then apply、CLAUDE.md → AGENTS.md、USER.md、verified backup。

## r1580C-1 撤销只还原声明，不还原构建产物
- **★`Undo does not restore node_modules`**（来源：https://docs.openclaw.ai/releases/2026.12.19（130,102 B / 12,087 词）；逐串命中 `Undo does not restore` / `Reinstall those packages before running scripts that need them`）：回滚一个装过 npm 包的技能，只恢复 `package.json` 等声明，**依赖树不会跟着回来**。→ 判据：**恢复后第一动作是照恢复的 `package.json` 重装依赖，再跑脚本**；“恢复成功”的证据是脚本能跑，不是文件回来了。清单里把“声明已恢复／产物已重建”分两列记。**提升层**：工具（回滚覆盖面）／工作流（恢复后重装再验证）。触发词：Undo、package.json、node_modules、恢复后重装。

## r1580C-2 技能来源三档优先级：自身来源 > 保存记录 > 全局配置
- **★`Undo does not restore node_modules`**（来源：https://docs.openclaw.ai/releases/2026.12.19（130,102 B / 12,087 词）；逐串命中 `Undo does not restore` / `Reinstall those packages before running scripts that need them`）：回滚一个装过 npm 包的技能，只恢复 `package.json` 等声明，**依赖树不会跟着回来**。→ 判据：**恢复后第一动作是照恢复的 `package.json` 重装依赖，再跑脚本**；“恢复成功”的证据是脚本能跑，不是文件回来了。清单里把“声明已恢复／产物已重建”分两列记。**提升层**：工具（回滚覆盖面）／工作流（恢复后重装再验证）。触发词：Undo、package.json、node_modules、恢复后重装。

- **★`An installed skill’s own source takes priority`**（来源：https://docs.openclaw.ai/releases/2026.12.19（130,102 B / 12,087 词）；逐串命中 `recorded registry` / `a skill with the same name from another publisher does not replace them`）：恢复或更新技能时按三档解析来源——**① 技能包自身声明的 source；② 该技能的保存记录（recorded registry）；③ 全局配置的默认 registry**。同名不同发布者不得互相替换；两处都没写来源才落到全局。→ 判据：**“同名”不是同一技能**，更新前先看它记的是哪个 registry；迁移/换源时把记录一起搬，否则会被全局默认悄悄换掉。**提升层**：工具（来源解析顺序）／工作流（迁移带记录）。触发词：recorded registry、same name、another publisher、source 优先级。

## r1581C-1 · 替换式安装要先做“源/目标目录重叠”检查：装的过程会删掉你正在装的来源（来源：docs.openclaw.ai `releases/2026.12.16`，105,278 B / 9,350 词，2026-12-24 r1581C 一手实拉；逐串命中 `Stops plugin, hook and skill replacements before they can delete or modify the local files you’re installing from` / `The error explains which folders overlap`）

- **★“替换”= 先删后写**：插件/钩子/技能的替换安装会把目标目录清空再落新内容。如果**目标目录与来源目录重叠**（同一目录、父目录含子目录、软链指向同处），删除阶段就会把**正在安装的那份源**一起删掉——安装到一半源没了，结果要么残缺、要么静默留下旧文件。
- 正确顺序：**① 解析两边真实路径（含软链与大小写归一）→ ② 判重叠（相等 / 一方是另一方祖先）→ ③ 有重叠直接中止并报出是哪两个文件夹重叠**；报错必须点名目录，否则用户只能靠猜。
- 判据：任何“清空目录再放入”的安装动作，前置条件里必须有一条“目标不在来源路径上”。反例：把新版本解压到 `skills/foo/` 内部再执行替换。
- 通用化：迁移/同步/覆盖式复制同一套判据——**写目标与读来源不得为同一棵子树**。
- **提升层：工具（安装前置校验）／可复用 Skill（替换式操作的检查表）**。触发词：替换安装、目录重叠、软链、自毁、清空目录、迁移覆盖。

## r1580C-2 技能来源三档优先级：自身来源 > 保存记录 > 全局配置
- **★`An installed skill’s own source takes priority`**（来源：https://docs.openclaw.ai/releases/2026.12.19（130,102 B / 12,087 词）；逐串命中 `recorded registry` / `a skill with the same name from another publisher does not replace them`）：恢复或更新技能时按三档解析来源——**① 技能包自身声明的 source；② 该技能的保存记录（recorded registry）；③ 全局配置的默认 registry**。同名不同发布者不得互相替换；两处都没写来源才落到全局。→ 判据：**“同名”不是同一技能**，更新前先看它记的是哪个 registry；迁移/换源时把记录一起搬，否则会被全局默认悄悄换掉。**提升层**：工具（来源解析顺序）／工作流（迁移带记录）。触发词：recorded registry、same name、another publisher、source 优先级。
