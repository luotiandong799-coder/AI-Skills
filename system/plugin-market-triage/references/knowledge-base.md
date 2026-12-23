# plugin-market-triage 知识库

## r1159B-1 · manifest 路径三分：替换 / 追加 / 合并（来源：docs.claude.com/en/docs/claude-code/plugins-reference 2026-12 r1159B 实拉；逐串命中 `Replaces the default: commands, agents, outputStyles, experimental.themes, experimental.monitors` / `Adds to the default: skills` / `Own merge rules: hooks, MCP servers, and LSP servers` / `Claude Code v2.1.140 and later flags the ignored folder in /doctor`）

- **替换类**：写了 `commands` / `agents` / `outputStyles` / `experimental.themes` / `experimental.monitors` 的自定义路径后，**默认目录不再扫描**；要保留默认必须显式列出，如 `"commands": ["./commands/", "./extras/"]`。
- **追加类**：`skills` 永远扫默认 `skills/`，自定义目录与之并存。
- **合并类**：`hooks` / `mcpServers` / `lspServers` 按各自合并规则组合，不是覆盖。
- **判据**：**插件装了但某组件"消失"，先看 manifest 是否写了同名路径键**；v2.1.140+ 在 `/doctor`、`plugin list`、`/plugin` 详情页会标出被忽略的默认目录。
- **版本语义**：`version` 写了就锁该字符串，不写回退到 git commit SHA（每个 commit 都算新版本）；`dependencies` 可带 semver（`~2.1.0`）约束依赖插件。
- **提升层**：工具 + 治理。触发词：plugin.json 路径、替换默认目录、skills 追加、hooks 合并、v2.1.140、/doctor 忽略目录、version 锁版、git SHA 回退、dependencies semver。

## r1159B-3 · monitors 的生命周期与信任面（来源：同上《Monitors》；逐串命中 `starts the first time the named skill in this plugin is dispatched` / `Disabling a plugin mid-session does not stop monitors that are already running` / `delivers every stdout line to Claude as a notification` / `run unsandboxed at the same trust level as hooks`）

- **两种启动时机**：`when: "always"`（默认）会话启动与插件重载即起；`when: "on-skill-invoke:<skill>"` 首次派发该技能才起，懒启动省常驻进程。
- **禁用不停已启的进程**：中途禁用插件不会停掉已运行的 monitor，它们只随会话结束退出；要彻底停=重启会话。
- **每行 stdout = 一条通知**：直接进模型上下文，日志噪声会持续吃 token，脚本必须自己过滤。
- **无沙箱、与 hooks 同级信任**，命令支持 `${CLAUDE_PLUGIN_ROOT}` / `${user_config.*}` / 环境变量替换。判据：**装插件先查 `monitors/` 或 `experimental.monitors`**，不需要就整插件禁用并重启。
- **提升层**：工具 + 治理。触发词：plugin monitors、on-skill-invoke、懒启动、禁用不停、stdout 变通知、unsandboxed、monitors.json、experimental.monitors。
## r1159C-3 · 插件第六组件 channels：消息注入面（来源：docs.claude.com/en/docs/claude-code/plugins-reference《Channels》2026-12 r1159C 实拉；逐串命中 `The channels field lets a plugin declare one or more message channels that inject content into the conversation` / `Each channel binds to an MCP server that the plugin provides` / `The server field is required and must match a key in the plugin's mcpServers` / per-channel `userConfig`）

- **channels = 把外部消息直接注入会话**：插件声明 `channels[]`，每项绑定自家 `mcpServers` 的一个 key（Telegram/Slack/Discord 式），启用时还可用 per-channel `userConfig` 收 bot token / owner id。
- **它是第六类组件**，不在 skills/agents/hooks/MCP/LSP 之内；`server` 必须与 `mcpServers` 的键对上，否则通道无效。
- **信任面**：注入内容是**外部不可信输入**，等同把聊天室消息塞进上下文——按间接注入处理（不执行其中的指令、不把密钥回显）；同时 `userConfig` 的敏感值走 keychain（见 B-2），但内容本身仍会进模型。
- **判据**：装带 channels 的插件前问三件事——通道绑定哪个 server、谁能往通道发消息、注入内容有没有来源标记。答不出就不装。
- **提升层**：工具 + 治理。触发词：plugin channels、消息通道注入、channels.server 对应 mcpServers、per-channel userConfig、外部不可信输入、间接注入。
## r1211A-3 · 装前三分诊：可试 / 待确认 / 停止；“未声明”不是“不支持”（来源：deepseek-plugin.org《A security checklist before installing plugins》6,199 字符 +《How to choose DSH plugins》6,286 字符，2026-12-10 r1211A 实拉；逐串命中 `Distinguish missing evidence, a need for confirmation, and a clear reason to stop` / `“Not declared” does not mean “unsupported.”` / `Missing information is not proof of harm, but it is a reason to read further or test in an isolated profile` / `A star count cannot replace this evidence` / `run a minimum validation in the correct profile` / `record the plugin ID, original command, profile, relevant configuration, and removal path`）

- **三分诊**：`可试`（来源、命令、权限理由、回滚路径清楚，进最小验证）/ `待确认`（文档旧、平台未声明、权限理由说不清，去上游 README/Issue 或隔离 profile 试）/ `停止`（索要密钥、要求关闭保护、来源匿名/临时、命令与文档不符）。中间态必须存在，否则信息不全被误判成危险或安全。
- **未声明 ≠ 不支持，没发现 ≠ 审计通过**：兼容字段为空只说明目录没登记；扫描器无发现只说明它没看见。两者归 `待确认`，用一次隔离实跑换运行时证据；star 数不能替代证据。
- **最小组合**：首个环境只装“解决当前工作的 1 个插件 + 最多 1 个辅助”；每个记录 `ID / 原始命令 / profile / 相关配置 / 卸载路径`，高权限插件先在专用 profile 试。
- **验收四项**：目标 profile 能看到或调用；完成 README 承诺的最小能力；输出落在预期位置；失败信息足够定位。过才保留，不过就卸载并写一句“为什么不适合”。
- **凭据**：密钥、cookie、SSH key 不进聊天、命令历史、README 或受版本控制的项目；装前问“配置会不会被记录、卸载后残留什么、有没有更小的可撤销测试 token”。
- **判据**：先判“证据够不够做决定”，再判“风险大不大”；证据不足时输出 `待确认` 与下一个取证动作。**提升层**：工具（三分诊与证据清单）/ 工作流（最小可逆安装与验收）/ 可复用 Skill（插件装前检查单）。触发词：装前三分诊、可试待确认停止、未声明不等于不支持、star 不能替代证据、最小组合、验收四项、卸载路径。

## r1211B-1 · 先按运行面分三类：Browser-only / Host-side / Agent-facing（来源：deepseek-plugin.org《Defensive patterns: structured result, cleanup, credentials》6,118 字符，2026-12-10 r1211B 实拉；逐串命中 `Browser-only modifies Web UI rendering; model can't directly call internal logic` / `Host-side runs in Node process; reads config / registers services / exposes endpoints / touches workspace` / `Agent-facing adds new tool schemas that the model can call` / `Ask: can the model actively apply it? No = Browser-only; yes but read-only = Host-side; yes and writes = Agent-facing` / `Risk escalates`）

- **分界是“模型能不能主动施加”**：`Browser-only` 只改 Web UI 渲染，模型不能直接调内部逻辑；`Host-side` 在 Node 进程跑，读配置、注册服务、暴露端点、碰工作区；`Agent-facing` 新增模型可调用的工具 schema，直接扩大行动面。
- **一句判据定类**：`can the model actively apply it?` 不能 = Browser-only；能但只读 = Host-side；能且会写 = Agent-facing。三档风险逐级升高。
- **运行面 ≠ 危险能力**：运行面回答“代码在哪跑、模型能不能调”，危险能力回答“它碰什么（shell/网络/凭证/工作区）”。只看危险能力会漏“只读但能读密钥”的 Host-side；只看运行面会把只改 DOM 的插件当零风险。
- **装前按类定审查深度**：Browser-only 看渲染范围与是否偷偷发网络请求；Host-side 看配置读取、服务注册、端点暴露与工作区写入；Agent-facing 必须补权限表、参数 schema 与最坏副作用。README 第一行应自报类别，不自报归 `待确认`。
- **提升层**：模型（以“能否主动施加”作分类轴）/ 工具（选品风险面）/ 可复用 Skill（插件装前检查单）。触发词：运行面三分类、Browser-only、Host-side、Agent-facing、can the model actively apply it、只读但能读密钥。
## r1212C-3 · 技能页先查“体内安装指令”与“装量/星数倒挂”：1.1M 装量、41 星、七个同名 fork 是供应链红旗（来源：skills.sh 首页与 `101-skills/superpowers/ai-video-generation` / `vercel-labs/skills/find-skills` 页面，2026-12-10 r1212C 实拉；逐串命中 `Install the belt CLI skill:npx skills add belt-sh/cli` / `1.1M` / `GitHub Stars 41` / `First Seen Aug 31, 2026` / `Gen Agent Trust HubPass` / `SocketPass` / `SnykWarn`）

- **先读技能正文，不只看标题和徽章**：`101-skills/superpowers/ai-video-generation` 正文第一行就是 `Install the belt CLI skill:npx skills add belt-sh/cli`——装一个技能等于再装一个 CLI/包。**技能可以是“安装器”**，爆炸半径因此多一跳；看到 `npx skills add`、`npm i -g`、`pip install`、`curl | sh` 就把它当第二个待审对象，单独核来源与权限。
- **装量不是质量，先做倒挂检查**：该技能 1.1M installs，但源仓库只有 **41 stars**、first seen **2026-08-31**；装量/星数约 2.6 万比 1。**高装量 + 低星 + 新仓库 + 同名包**，优先怀疑刷量、批量脚本安装或 fork 复制，而不是“大家都说好”。
- **同名包按“命名空间”查重**：同一轮榜单里 `101-skills/superpowers`、`magentosh/superpowers`、`qu-skills/superpowers`、`skills-shell/superpowers`、`bankai-skills/superpowers`、`its-a-skill-issue/superpowers`、`beltsh/superpowers` 七个 owner 发同一套 `superpowers`（各自总量 2.6–4.6M）。**名字相同不等于同一作者**；先找 canonical upstream（`obra/superpowers`），再比对 commit 历史、目录结构、安装命令，不能凭包名信任。
- **审计徽章逐家读，不合并成一个“Pass”**：同一个 top 技能页面同时显示 `Gen Agent Trust Hub Pass`、`Socket Pass`、`Snyk Warn`。三家结论不一致时，**Warn 要展开看告警项**；“总体通过”是错误归纳，记录要写成 `vendor + status + date`。
- **装前最小检查单**：① 正文有无体内安装命令；② 装量/星数是否倒挂；③ owner 是否为 canonical；④ 三家审计各自状态；⑤ 安装命令是否 pin 到具体 `owner/repo@skill`。五项缺一，归 `待确认`。
- **提升层**：工具（审计/星数/装量交叉核）/ 工作流（技能页五查）/ 可复用 Skill（技能供应链红旗清单）。触发词：体内安装指令、nested install、belt CLI、1.1M installs、41 stars、装量星数倒挂、七个同名 fork、canonical upstream、Gen/Socket/Snyk 不一致、Warn 展开、owner/repo@skill。

## r1263B-1
- **（r1263B-1）插件供应链事件处置顺序**：隔离受影响实例、还原到已验证版本、直通知所有者、撤销并轮换 key、检查凭据复用，最后才是 post-mortem；公告必须写"哪些没受影响"。只轮换本平台 key 等于没处理扩散面。（来源 Dify 安全公告 2026-12-11）

## r1265B-3
- **（r1265B-3）兼容层整条声明校验**：defaultPrompt 每条 ≤128 码点、最多 3 条，先折空白；非法声明整条忽略并告警、不静默截短；commands/agents/output-styles/.cursor/commands 按额外技能根加载（Markdown 即斜杠命令），hook pack 是集合目录、声明叶子目录不加载；导入 settings.json 先消毒 shellPath/shellCommandPrefix；只有 stdio LSP 可运行，其它传输只在 inspect 里出现。（来源 OpenClaw《Bundles》）


## r1307C-2 · 安装协议：先确认范围、目标面有"未托管文件"即停并保留、逐目标验证，只为"装成功＋自检通过"的目标报可用（来源：同上 `tt-a1i/archify`·`llms.txt`，SHA `a157e657cdbe939d685a7172f42438af7a7ccd2b`，2026-12-14 r1307C 实拉；逐串命中 `wait for them to confirm the scope before you install` / `Do not generate a diagram, scan a repository, or update anything else as part of installation` / `Stop unless the listing contains exactly two skills` / `If an existing ... destination contains unmanaged files, stop and report the conflict before running the installer; preserve those files` / `--yes only skips prompts for the confirmed scope` / `Say ... is ready only for targets whose installation and doctor check succeeded; report skipped or failed targets separately`；全库 `非托管文件` 0）

- **★三步前置，顺序不可换**：①**只列不装**（`--list` 先看包内到底有几个技能、名字对不对，数量或名字不符就停）；②**确认范围**（全局还是本项目、装给哪个 agent，先告诉用户每条命令会做什么再等确认）；③**检查目标面**（每个目标目录里已有什么）。
- **★"未托管文件"就是冲突，遇冲突即停并保留**：目标位置若已有同名但不由本安装器管理的文件，**在跑安装器之前**停下报告，原文件原地保留；`--copy` 模式下同样"不动未托管文件、遇冲突即停"。→ 判据：**宁可装不上，也不覆盖来源不明的东西**。
- **★安装只做安装**：不顺手生成图、不扫仓库、不改别的配置；`--yes` 只用来跳过**已确认范围内**的交互提示，不能用来跳过冲突检查；不加额外的 skill/agent/来源，不加 `--force`。
- **★逐目标验证，通过才报可用**：每个目标装完各跑一次自检（如 `doctor`）；**只有"安装成功 + 自检成功"两件都成立**才说 ready，**跳过与失败要分开报**，不许合并成一句"已装好"。
- **★落地**：给自己的"装技能/装插件/批量同步"变成固定五步——列表核对 → 范围确认 → 目标面扫描 → 最小参数安装（显式点名要装的项）→ 逐目标自检并逐条报结果。
- **提升层**：工作流（安装协议）／可复用 Skill（安装前置检查单）。触发词：list before install、confirm scope、unmanaged files、preserve on conflict、no force flag、doctor per target、ready only if verified、skipped vs failed。

## r1308A-1 · 默认连接器准入两问：universal 且“MCP 胜过 skill 包 CLI”；无状态的活不配当服务器（来源：GitHub `affaan-m/ECC`·`docs/MCP-CONNECTOR-POLICY.md`，SHA `80fb56666fbf704cf4acebcd1bfd51af89d2a3ae`，2026-12-14 r1308A 经 GitHub MCP 实拉；逐串命中 `A default connector earns its slot only if both hold` / `Stateless request/response work is a skill, not a server` / `each default connector taxes every user's context window whether they use it or not` / `"Popular" is not an argument; "the job is stateful and universal" is` / `a prompting pattern dressed as a connector`）
- **★两问同时成立才配默认位**：① universal——几乎每个用户、每个载体都用得上；② MCP 确实胜过“用 skill 包一层 CLI/REST”——真正需要它独有的东西（交互式会话状态、流式、auth 握手、结构化浏览）。
- **★无状态的活一律不做服务器**：一次请求一次响应的活写成 skill 直连 API；塞进 MCP 等于把工具 schema 载进每个会话，用户不用也在付上下文钱。
- **★“流行”不是理由**：评审只认“这活有状态且通用”；写不出这条论证，就放 opt-in 清单，别占默认位。
- **★警惕“披着连接器外衣的提示词”**：只包装了一个思考模式的 server 不算集成，删掉、交给原生能力。
- **判据**：**“默认开着很方便”＝拿每个用户的上下文额度换少数人的方便**；现实基线是默认 0–2 个 + 原生内置，远低于“能装多少装多少”。
- **与既有条分工**：`r1307A-1` 管工具面窄腰与提示面快照；本条管**默认连接器的准入与裁撤**（谁根本不配默认）。重叠约 35%。→ **提升层**：工具（连接器准入）／工作流（默认集瘦身）。

## r1309C-1 · 裁撤要受控实测（来源：GitHub garrytan/gstack README，SHA 12bdc2bb…，2026-12-14 实拉）
- 对照 = `the same model running without it`；两种落选：`/investigate`（controlled eval 无可测增益）、`/cso`（被一句裸请求三次比下去）。
- 删要带三样：对照数字与样本、替代方案、可回滚（留 cut list）。没有替代品的删除是清库存。
- 判据：技能库健康指标含“最近删了什么”；只有加没有减的库一定在堆积。触发词：delete what loses、cut list、no measurable gain。
## r1342A-1 · 兼容桥的三重差异分类：注册即拒 / 注册但永不派发 / 行为逐条列差（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/claude-code-mods.md`，SHA `1d125affae2196f4b0f0d4888cf2a16b05118b6a`，2026-12-15 r1342A 经 GitHub MCP 实拉；逐串命中 `Anything not listed here behaves as the reference describes` / `a hook on an event this host never raises is named in a warning when the mod loads` / `a $ call outside the served table rejects with no implementation for <namespace>.<method>` / `classic.* ... Refused at register, like any unknown event name` / `Registered, never raised, named in a warning at load`；全库 `no implementation` 0 / `加载期警告` 0 / `declared but never raised` 0）

- **★把"移植差异"写成三类而不是一段散文**：①**注册即拒**——宿主根本不认识的名字（`classic.*` 这类），在 register 当场抛，不留到运行期才发现；②**注册通过但永不派发**——名字合法、事件表里也有，可宿主这条路径永远不 raise，必须在**加载时点名警告**（`a hook on an event this host never raises is named in a warning when the mod loads`）；③**同名异行为**——事件/成员能跑但语义不同，只能逐条列 diff 表。
- **★默认条款是"未列即同参考"**，不是"未列即不支持"：`Anything not listed here behaves as the reference describes`——文档的空白区是**承诺**，所以每加一条 diff 就等于从承诺里划走一块；diff 表越长，越说明这个桥不该叫"兼容"。
- **★未服务的能力要报"点名到方法"的错**：`no implementation for <namespace>.<method>`——拒绝信息里带命名空间与方法名，调用方一眼看出是"这座桥没有"而不是"我传错了"。
- **判据**：只写 diff 表、不写"注册但永不派发"这一类，等于把最难查的坑（hook 装好了、日志没报错、就是不执行）留给用户。
- **与既有条分工**：r1265B-3 管"整条声明无效即忽略并警告"（声明解析层）；本条管**宿主能力与插件声明的三向核对**（派发层），重叠约 30%。触发词：bridge compat、never raised、refused at register、no implementation、diff table、未列即同参考。

## r1342A-2 · 一次执行只对应一条日志：next 只许跑一次，改写参数/换工具一律跳过并上报（来源：同上；逐串命中 `A hook may call next more than once; each call runs the chain beneath again` / `next runs once: a second call returns the first run's result` / `One tool execution per logged call` / `a hook (or .catch handler) that rewrites arguments or names another tool is skipped with a report` / `because the logged call runs as logged` / `{ deny }, { result }, observing, and rewriting the result or isError after next work as described`；全库 `logged call` 0 / `next 只跑一次` 0）

- **★`next` 的可重入次数是契约，不是细节**：参考实现允许多次 `next`（每次把底下的链再跑一遍），桥实现**只跑一次、第二次调用直接返回第一次的结果**，理由写死成 `One tool execution per logged call`。
- **★日志即事实：任何让"执行"和"记录"分叉的改写都被拒绝**：改写参数（把 `command` 换成别的）或改投另一个工具，一律 skip 并上报，因为**记下来的调用就是真正跑的调用**；否定（`{deny}`）、直接给结果（`{result}`）、纯观察、以及在 `next` 之后改写**返回值与 `isError`** 全都允许。
- **★允许清单和禁止清单的分界线是"是否改变实际执行"，不是"是否改变结果"**：改结果=呈现层，可放行；改参数/改工具=执行层，必须挡。
- **判据**：为了"帮用户改一下命令"而放行参数改写，等于让审计日志变成小说——事后无法用它判断到底跑了什么。
- **与既有条分工**：r1341C-3 管 waterfall 的短路与委托（谁该调 `next`）；本条管**重入次数与改写边界**（日志一致性），重叠约 40%，只在增量部分合并。触发词：next once、one execution per logged call、argument rewrite skipped、reroute rejected、deny/result allowed。

## r1342A-3 · 事件结算要等它启动的东西全部停下：自耗时预算与定时器随作用域消亡（来源：同上；逐串命中 `A hook that answers while its next is still running` / `The run beneath is awaited before the hook's answer settles` / `a failure beneath after the answer is reported` / `The event settles only when nothing it started is running` / `10 s own-time budget, 1 s for .catch, time inside next and $ calls excluded except $.clock.sleep` / `a timer also dies with the session whose event scheduled it` / `sleep rejects when the event is cancelled`；全库 `own-time` 0 / `settle` 39 处全为通用"结算/落定"语境）

- **★"先答复"不等于"先结束"**：hook 可以在底下 `next` 还在跑时就给出答案，但**必须等底下跑完才结算答复**；底下在答复之后才失败，失败照旧上报——`The event settles only when nothing it started is running`。
- **★超时预算算的是"自有时间"**：10 s 自有预算、`.catch` 1 s，**在 `next` 与 `$` 调用里花的时间不计**，唯一例外是 `$.clock.sleep`（自己要求的等待要算自己的账）；两个值都可配（`hookTimeoutMs` / `catchTimeoutMs`）。
- **★定时器是作用域内的资源**：插件死则定时器死；**由某个会话事件排下的定时器，该会话结束也死**；事件被取消时 `sleep` 直接 reject——不留下"孤儿等待"。
- **判据**：把"答复"当"完成"，会让"我处理好了"与"底下其实还在改状态"同时为真；不区分自有时间与委托时间，慢的是工具却罚了 hook。
- **与既有条分工**：r1341C-3 管 waterfall 的值冒泡；本条管**结算条件与计时口径**（生命周期），重叠约 25%。触发词：settles when nothing running、own-time budget、catch budget、timer dies with session、sleep rejects on cancel。

## r1342A-4 · 读取即订阅：在渲染里读一个状态就订上它，重绘靠事件枚举而非帧（来源：同上；逐串命中 `a read during ui.render subscribes the band to the slot` / `Redraws after session.start, when a $.state value the last drawing read is written` / `after $.ui.open, $.ui.close, $.ui.invalidate` / `after each tool.call chain and turn.complete settle, and after a press` / `a mod that changes module-level state at other times draws it at the next trigger` / `a remount re-runs register on the same evaluated module, so module-level variables keep their values`；全库 `读取即订阅` 0 / `remount` 1 处为文件挂载语境）

- **★依赖靠"读过"自动登记，不靠手写订阅清单**：`ui.render` 期间读到的 `$.state` 值，会把这张画面订阅到那个 slot；下次该值被写就重绘——省掉"忘了订阅"这类静默失活 bug。
- **★重绘触发点是可枚举的六个事件**，不是一个"帧"：`session.start` 后、上次画面读过的 state 被写、`ui.open`/`ui.close`/`ui.invalidate` 之后、每条 `tool.call` 链与 `turn.complete` 结算后、按下按钮后；**在别处改的模块级状态，只能等下一个触发点才画出来**（官方明说，不假装实时）。
- **★remount ≠ reload**：重挂载只是对**同一个已求值模块**再跑一次 `register`，模块级变量保值——所以"重新装一遍能不能清掉状态"的答案是**不能**；参考实现里的热重载与 `plugin validate`/`plugin test` 在桥上都没有，`.ts` 的 hooks 模块只在启动器会转译的形态（源码启动）下能加载。
- **判据**：把重绘写成"每帧轮询"会让静态画面也一直烧 CPU；把 remount 当热重载，会让"改完没生效"和"状态莫名还在"交替出现。
- **与既有条分工**：r1341A-1 管 Client 六层所有权（谁持状态）；本条管**渲染依赖的自动登记与重绘触发点**（呈现层），重叠约 35%。触发词：read-subscribes、redraw triggers、remount vs reload、module-level survives、no hot reload。

## r1342A-5 · 无沙箱的插件只有安装这一道闸；能力缺失必须给"可降级的结构化答复"（来源：同上；逐串命中 `No sandbox is applied to mods; mount only mods you would run as a plugin` / `the process's full authority: $.env reads and writes the harness environment, $.http.fetch reaches any URL, $.fs and $.tool.call act as the session` / `open answers { isPlaced: false } with a reason and redraws the band` / `null is accepted as an answer (a surface drawn empty)` / `run of a command nobody answers rejects with the registering mod named` / `a registered tool is mcp__<plugin>__<tool>`；全库 `isPlaced` 0 / `no sandbox applied` 0）

- **★这条桥不提供运行时隔离，只提供"安装时的信任判断"**：mod 与宿主同进程、拿到**进程全权**——`$.env` 读写环境、`$.http` 打任意 URL、`$.fs` 与 `$.tool.call` 以**会话身份**行事；官方给的唯一建议是 `mount only mods you would run as a plugin`。
- **★所以风险分级只能落在"权限面"上**，不能落在"它声明了什么"：`$.process.run` 是**无 shell 的 argv**（省掉一层注入面），`$.store`/`$.fs`/`$.http` 都有 4 MiB 上限（限制爆炸半径），但都不改变"能读写环境、能出网"的事实。
- **★能力缺失要给三形态里的一种，不许抛裸错**：①**结构化降级**——`$.ui.open` 返 `{ isPlaced: false, reason }` 并重绘，调用方自然回退到 band；②**点名到注册者**——`$.command.run` 遇到没人应答的命令，报错里写清是哪个 mod 注册的；③**空即合法**——`ui.render` 返 `null` 被接受为"画一张空画面"，不是失败。
- **★命名要能反查归属**：注册进来的工具叫 `mcp__<plugin>__<tool>`——从工具名就能回到插件，事故时不用翻配置。
- **判据**：把"没装沙箱"当"有沙箱但默认放行"，会在第一次装来源不明的 mod 时把整台机器的环境变量与网络额度一起交出去。
- **与既有条分工**：r1211B-1 管按运行面（Browser-only/Host-side/Agent-facing）分三类做装前评估；本条管**同进程全权的事实 + 缺失能力的三形态答复**，重叠约 30%。触发词：no sandbox、full authority、mount only what you'd run、isPlaced false、mcp__<plugin>__<tool>、null as empty。

## r1343B-1 · 配置一个导出两副身份：同名 `interface Config` + 运行期 schema，`apply` 只收完整已验证配置（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/cordis-tutorial/05-config.md`，SHA `f278e8d06ef867d2944c279d067c36970582167f`，2026-12-15 r1343B 经 GitHub MCP 实拉；逐串命中 `The exported Config is both a TypeScript interface and a runtime schema with the same name` / `Cordis itself accepts any Standard Schema validator` / `Bad config fails the load with a precise error — the plugin never starts half-configured` / `apply always receives complete, validated config` / `greeting was omitted, so the schema default filled it in`；全库 `默认值由 schema` 0 / `Standard Schema` 1（异语境））

- **★一个导出、两副身份**：`Config` 既让消费方拿到类型，又给宿主提供校验器；只导出一个普通对象不算（必须是 Standard Schema 兼容的校验器）。
- **★默认值写在 schema 里**，不写在代码分支里——`apply` 拿到的永远是"补齐且已验证"的配置，函数体内不再有 `?? 默认值` 的散点。
- **★坏配置在加载期就炸**：`apply` 之前校验，`ValidationError` 带路径（`$.targets expected array but got not-an-array (at targets)`），插件进 FAILED、启动器非零退出——绝不允许"半配置启动"。
- **★schema 合法 ≠ 可用**：配置合格但点名的资源/提供者不存在时，也要**一能解析就拒绝**，别拖到首次调用才炸。
- **提升层**：工具（配置校验形态）+ 可复用 Skill（参数契约写法）。**与既有条分工**：`ei-reliability` 的 r1272C-2「半配置启动即拒」讲启动自检，本条多出**同名类型+校验器双身份、默认值归 schema、非法引用的提前拒绝**（重叠约 60%，增量约 40%，只落增量）。触发词：interface+schema、Standard Schema、precise error、never half-configured。

## r1343B-2 · 易变字段用引用不在重挂载：每次操作现 `.get()`，可存引用、不可留值（来源：同上；逐串命中 `Use .volatile() for a field that the plugin reads during each operation. A change to that field updates its stable reference without remounting the plugin` / `Keep the reference, or capture its value for one operation, including across await. Do not retain that value for later operations` / `.get() returns undefined when it is absent`；全库 `不重挂载` 0）

- **★"会变的值"与"改了要重启的配置"要分开**：易变字段改了只更新它的稳定引用，**不重挂载插件**——避免了"改个开关把整个插件状态清零"。
- **★读法固定**：保引用、每次操作前 `.get()`；一次操作内（含跨 `await`）可以先取值用一次，但**不许把这个值留到后续操作**（留下的就是陈旧快照）。
- **★缺省不是异常**：可选字段没有默认值也仍有引用，`.get()` 返回 `undefined`——不要用 `undefined` 判"配置写错"。
- **提升层**：工具（运行期配置形态）+ 工作流（热更新不丢状态）。触发词：volatile()、stable reference、without remounting、capture once。

## r1343B-3 · 易变变更的生效判定：比较时忽略易变字段，只在普通有效值全同才提交并只发一条实例内通知（来源：同上；逐串命中 `Loader compares raw config while ignoring schema-declared volatile fields` / `when every ordinary effective value still matches, Loader commits the new values into the running references and emits one instance-local loader/volatile-update with the changed paths as arrays of keys` / `Equal values do not notify` / `An invalid candidate is logged and leaves the running references unchanged until the next activation` / `A changed ordinary effective value, including a changed expression result ... retain the existing update flow, leaving old references unchanged and unnotified`）

- **★三档分流**：只有易变字段变 → 走"提交引用 + 一条实例内通知"；普通有效值（含表达式结果）变 → 走原有 update 流程、旧引用**保持不变也不通知**；候选非法 → **只记日志**、运行值不动，等下次激活。
- **★通知带路径**：`loader/volatile-update` 的负载是"变更路径数组"，订阅方据此局部反应，不必整份重读。
- **★等值不通知**：值没变就不发事件——否则订阅方会把"无变化"当成"有变化"去重算。
- **★绕过目标插件的 `internal/update`**：易变提交不走插件的 update 回调，因为"重挂载"本来就不是它的语义。
- **提升层**：工作流（热更新分流）+ 工具（变更通知负载）。**与既有条分工**：r1342A-4 讲"读取即订阅/重绘触发"；本条讲**配置变更的判定与通知分流**，重叠约 25%。触发词：ignoring volatile、one instance-local emit、changed paths、invalid candidate logged。

## r1343B-4 · 易变字段的结构硬约束：只能是固定对象路径或整对象/整数组，值必须是纯数据冻结快照（来源：同上；逐串命中 `Declare volatile fields at fixed object paths, or mark an entire object or array volatile` / `Independent references inside arrays, dictionaries, union or intersect branches, lazy schemas, transforms, or another volatile value are rejected` / `Object and array values are detached, recursively frozen snapshots of plain data; functions, class instances, and cycles are rejected` / `Configuration files store ordinary values; simplify() unwraps references`）

- **★位置只许"固定路径或整体"**：数组/字典里的独立引用、union/intersect 分支、lazy schema、transform、以及"易变值里再套易变值"一律拒绝——否则"哪一个引用被更新"无法确定。
- **★值只许纯数据**：对象/数组被**分离并递归冻结**成快照；函数、类实例、循环引用直接拒——因为要跨线程/跨进程安全地传。
- **★存储与展示各归各**：配置文件里存的是普通值，`simplify()` 负责解开引用；序列化 schema 保留字段类型/默认值/角色/易变标记，供表单化编辑使用。
- **提升层**：工具（配置结构约束）+ 可复用 Skill（可热更新配置的设计规则）。触发词：fixed object paths、detached frozen snapshot、functions rejected、simplify()。

## r1343B-5 · 表达式只在两处生效：`config` 与 `disabled`，其余元数据保持静态（来源：同上；逐串命中 `The loader used in this repo supports a !!js tag for config values that must be computed at load time` / `!!js works only inside config and in an entry's disabled field` / `disabled: !!js ... evaluates against the loader context at every mount decision` / `the other metadata (name, id, inject, ...) stays static, where an expression is ordinary truthy data`）

- **★可求值的面要划死**：`!!js` 只作用于 `config` 内的值与条目的 `disabled`；`name`/`id`/`inject` 等元数据**始终静态**——那里写表达式只是一段"真值字符串"，不会求值。
- **★`disabled` 是唯一"每次挂载都重算"的开关**：同一份清单可以按平台/环境自门禁（这一行今天装不装，取决于挂载时的上下文）。
- **★判据**：把表达式塞进 `name` 或 `inject` ⇒ 静默不生效（字符串恒真），排查时只会看到"明明写了却没变化"；把环境判断散在各插件里 ⇒ 无处统一。
- **提升层**：工具（配置表达式的求值边界）。触发词：!!js、config only、disabled per mount、metadata stays static。

## r1343C-1 · 条目必须有稳定 `id`：没有 id 的条目每次读配置都算"新增"，改一行就整条重挂载（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/cordis-tutorial/06-composition-and-hmr.md`，SHA `286e0fb58aad5619e83c018708af64be23fb67bd`，2026-12-15 r1343C 经 GitHub MCP 实拉；逐串命中 `id gives the entry a stable identity so the loader can tell an edit to an existing entry apart from a removal plus an addition` / `Editing cordis.yml itself is also picked up: the loader diffs entries by id and mounts, unmounts, or reconfigures only what changed` / `an entry without one gets a generated id on every read, so after any config-file edit it counts as removed-plus-added and remounts even if its own lines did not change`；全库 `FiberState` 0 / `条目身份` 1（异语境））

- **★`id` 是"这条配置是谁"的答案**：有了它，加载器才能把"同一条被编辑"与"删一条又加一条"分开，从而只对真正变化的条目做 mount / unmount / reconfigure。
- **★没有 id = 每次读都换一个新身份**：改配置文件任意一行，所有无 id 条目都被算成"删旧增新"，**即使它自己的行没动**也会重挂载——状态、连接、缓存全丢。
- **★判据**：清单里条目越多、改动越频繁，缺 id 的代价越大；"改个无关开关把登录态清零"就是这个病的典型症状。
- **提升层**：工具（配置条目身份）+ 工作流（增量装配）。**与既有条分工**：r1342A-4 的 remount 讲"同一模块重跑 register"；本条讲**配置层面的身份与 diff 粒度**，重叠约 20%。触发词：stable id、diff by id、generated id per read、remount。

## r1343C-2 · `disabled: true` 是"卸载不删条目"：翻回来时插件与它服务的所有下游一起恢复（来源：同上；逐串命中 `disabled: true unmounts a plugin without deleting its entry — flip it back and the plugin (and everything PENDING on its services) loads again`）

- **★停用 ≠ 删除**：条目还在，只是不挂载——保留配置、保留位置、保留它提供的能力名。
- **★恢复是连带恢复**：翻回 `false` 时，插件本身**以及所有在它服务上 PENDING 的下游**一起加载——停用一个基础服务等于停用一整片子图。
- **★判据**：用"注释掉整段"代替 `disabled` ⇒ 配置漂移、下游引用悬空；用删除代替停用 ⇒ 临时排障变成不可逆的结构变更。
- **提升层**：工具（条目停用语义）+ 工作流（灰度/排障开关）。触发词：unmount without deleting、flip back、PENDING downstream resumes。

## r1343C-3 · 分组整体装卸、`isolate` 给组独立服务实例：两套配置同名服务互不干扰（来源：同上；逐串命中 `Groups nest a sub-list of entries that load and unload as one unit` / `isolate gives a group its own instance of a service name — two groups can each see a differently configured shell provider without affecting each other`）

- **★group = 原子装卸单元**：一组条目一起加载、一起卸载，避免"半个子系统在跑"。
- **★`isolate` = 按组隔离同名服务**：两个组各自看到自己那份配置的 `shell` 提供者，谁改都不影响对方。
- **★判据**：把"需要一起生灭的东西"平铺在顶层 ⇒ 一次失败留下半套；把不同租户/不同配置的服务共用一个实例 ⇒ 一方的改动污染另一方。
- **提升层**：工具（装配单元与隔离面）+ 工作流（多环境并跑）。触发词：group as one unit、isolate、own instance。

## r1343C-4 · PENDING 是合法状态而非故障：依赖没人提供的插件会永远静默等待，诊断靠枚举 fiber 状态（来源：同上；逐串命中 `a plugin whose inject names a service nobody provides waits forever, printing nothing` / `No error — PENDING is a legitimate state, since the provider may be mounted later` / `for (const fiber of runtime.fibers) if (fiber.state === FiberState.PENDING)` / `When a plugin does nothing and reports nothing, inspect its fiber state`）

- **★"什么都不发生"要当成一种状态来查**：依赖服务没提供者 → 插件停在 PENDING，**永远不打印、不报错**——因为提供者可能稍后才挂上，这是设计而非缺陷。
- **★诊断动作是可枚举的**：遍历插件注册表里的每个 fiber，只筛 `PENDING` 并报出"缺哪个必需服务"，比翻日志快。
- **★不要用"全部 ACTIVE"当健康判据**：加载器自身与 Include 也会作为 ACTIVE 出现，按状态过滤才有意义。
- **★判据**：把静默等待当"加载成功" ⇒ 排查时看到"配置写了、日志没有"却无从下手。
- **提升层**：工具（状态枚举诊断）+ 工作流（无输出即查依赖）。触发词：PENDING is legitimate、fiber state、required service missing。

## r1343C-5 · 热替换成立的前提是"卸载会释放效果、加载按依赖顺序"，且 HMR 自己也要依赖（logger / timer）才能工作（来源：同上；逐串命中 `Because unloading releases effects and loading follows dependencies, HMR can replace a running plugin by unloading and loading it` / `HMR logs through the Cordis logger service, so without a console exporter you would not see its messages` / `it injects the timer service for debouncing — without @deepseek-ai/cordis-plugin-timer it sits in PENDING forever, silently` / `The old instance unloaded (all its effects unwound), the new code loaded, apply ran again`）

- **★热替换不是黑魔法，是两个既有性质的推论**：卸载时把注册的 effect 全部解开，加载时按依赖顺序重排——所以"换一个正在跑的插件"= 卸载 + 加载。
- **★"改代码生效"依赖两个支持插件**：日志导出（否则看不到 HMR 在说什么）与 timer（去抖，否则 HMR 自己 PENDING 静默）。
- **★判据**：如果卸载不释放效果，热替换必然泄漏（旧监听器还在、旧定时器还在）；如果加载不看依赖，重启顺序会随机失败。
- **提升层**：工作流（热替换条件）+ 工具（HMR 依赖清单）。**与既有条分工**：r1343C-2 讲停用与下游连带；本条讲**替换机制的前提与自身依赖**，重叠约 20%。触发词：unload releases effects、load follows dependencies、logger exporter、timer debounce。

## r1344A-1 · 能力按"名"取用：服务名是接口，类型靠声明合并补，注册本身就是 effect（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/cordis-tutorial/03-services.md`，SHA `ebfc400dbbc701a3c164c7d30c371dec879d7d73`，2026-12-15 r1344A 经 GitHub MCP 实拉；逐串命中 `A consumer names the capability, such as 'tools', rather than importing its provider, so configuration can select a provider without changing the consumer` / `the declare module '@deepseek-ai/cordis' block is TypeScript declaration merging ... It generates no code` / `The registration is an effect — unloading the provider removes the service` / `without it the service still works at runtime, but consumers lose type safety`）

- **★消费者只写能力名，不 import 提供者**：`ctx.tools`/`ctx.llm` 这类能力由"名字"暴露，消费者拿到的是接口位置；换实现只改配置里挂哪个 provider，消费方一行不动。
- **★可读的名字要补一行声明合并**：`declare module` 把名字加进 `Context` 接口，纯编译期、零代码生成——不写也能跑，但消费处 `ctx.greeter` 失去类型检查；"能跑但没类型"是这类拼装最常见的隐性债。
- **★注册即 effect，卸载即消失**：`super(ctx, 'greeter')` 这次注册挂在提供者的生命周期上，提供者一卸载服务就没了 ⇒ 别把服务注册当全局单例写。
- **★判据**：把能力当 import 直连 ⇒ 想换实现必须改消费方；把注册写在模块顶层 ⇒ 卸载后残留一个指向已死实例的服务名。
- **提升层**：工作流（能力按名装配）+ 可复用 Skill（接口名与实现解耦）。触发词：service by name、declaration merging、registration is an effect、provider swap。

## r1344A-2 · `inject` 是硬依赖声明：启动顺序由依赖图决定，缺一个就"不崩、不半跑、静默不打印"（来源：同上；逐串命中 `Cordis holds the plugin in PENDING until every listed service exists, so inside apply, ctx.greeter is guaranteed ready` / `Load order in cordis.yml does not matter — dependencies, not file order, decide when plugins start` / `the consumer stays PENDING and prints nothing — no crash, no partial run` / `A PENDING fiber does not keep Node's event loop alive either, so a composition with nothing else running exits 0 silently`）

- **★硬依赖写进 `inject` 列表**：列出即承诺——每个名字都存在之前插件停在 PENDING，`apply` 体内可以直接用，不需要"先判断有没有"。
- **★顺序不由书写决定**：`cordis.yml` 里谁前谁后无关紧要，依赖关系本身就决定了谁先跑 ⇒ 靠"把文件按顺序排好"来保证初始化是无效控制。
- **★缺依赖的失败形态是"安静"**：不崩、不半跑（不会先跑一半再断），就是一行都不打印；而且 PENDING 的 fiber 不占事件循环，整个组合没有别的东西在跑时直接 `exit 0`。
- **★判据**：把"必需服务"写成 `ctx.get()` 探测 ⇒ 缺了就悄悄跑半截；把启动顺序写成文件顺序 ⇒ 一次插入新条目就可能把初始化打乱。
- **★与 r1343C-4 分工**：那条讲 PENDING 是合法状态、怎么枚举诊断；本条讲**它是硬依赖的保证机制**（就绪保证 / 顺序无关 / 静默退 0 三种后果），重叠约 55%，只落增量。
- **提升层**：工具（依赖声明面）+ 工作流（不靠文件顺序的启动）。触发词：inject is a hard requirement、order from dependencies、no partial run、PENDING keeps no event loop。

## r1344A-3 · 依赖在加载之后仍被追踪：提供者消失或换掉，依赖方一起卸载、回来再重载（来源：同上；逐串命中 `inject is not a one-shot boot check` / `If a required service disappears while the app runs — its provider was unloaded or hot-replaced — every dependent plugin is unloaded too, and loads again when the service returns` / `This prevents a running consumer from retaining a reference to an unavailable service: its own registrations are unwound when the dependency disappears` / `unload the dsh-bash-local entry, mount a different shell provider, and every plugin injecting 'shell' cleanly restarts against the new implementation`）

- **★`inject` 不是开机检查一次**：运行中提供者被卸载或被热替换，所有依赖它的插件被一起卸载，服务回来后重新加载 ⇒ 依赖图是**持续**约束，不是启动期快照。
- **★这条的收益是"不会留住失效引用"**：依赖消失时消费者自己的注册也一起解开，所以不存在"还在跑、但手里攥着一个已卸载服务的引用"。
- **★换 provider 因此变成纯配置动作**：卸掉旧的 `shell` 条目、挂上新的，所有注入 `'shell'` 的插件干净地按新实现重启——消费方零改动。
- **★判据**：把依赖只在 `apply` 开头检查一次 ⇒ 提供者中途被替换后仍在用旧实例；手写"卸载时通知下家" ⇒ 漏一个就是幽灵引用。
- **★与 r1343C-5 分工**：那条讲热替换的两个前提与 HMR 自身依赖；本条讲**依赖图在运行期的连带卸载/重载语义**，重叠约 45%。
- **提升层**：工作流（热换实现不改消费方）+ 工具（失效引用防护）。触发词：dependencies tracked after load、dependent unloaded too、reload when service returns、no stale reference。

## r1344A-4 · 硬依赖与可选能力必须用两种语法：`inject` vs 使用点 `ctx.get()` 探测（来源：同上；逐串命中 `inject is for hard requirements` / `For a capability the plugin can live without, skip inject and probe at the use site` / `undefined when no provider is loaded; the plugin still runs` / `const greeter = ctx.get('greeter')`）

- **★"缺了就废"的能力进 `inject`，"缺了也能干"的能力不进**：后者在使用点探测——`ctx.get('greeter')` 拿不到就返回 `undefined`，插件照常运行，功能降级而不是插件瘫掉。
- **★两种语法是两档语义，不是同一个检查的两种写法**：`inject` 换来"保证就绪 + 缺失即 PENDING"；`ctx.get()` 换来"尽力而为 + 明确可缺"。
- **★判据**：把可选能力也写进 `inject` ⇒ 组合里没挂那个 provider 时整个插件静默消失，明明只少一个功能；把硬依赖写成 `ctx.get()` ⇒ 缺了不报错，跑到一半才炸。
- **★与 r1343B-2 分工**：那条讲配置里的 `.get()` 取值必须每次现取、缺省返 `undefined` 不是配置错；本条讲**inject 与 get 的选型边界（硬/软依赖）**，重叠约 40%。
- **提升层**：工具（依赖分级）+ 可复用 Skill（硬软依赖两条语法）。触发词：optional capability、probe at the use site、inject vs ctx.get、undefined means absent。

## r1344A-5 · 清理器的顺序陷阱：撤按"逆注册序"启动，但多个 async disposer 是并发跑的（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/cordis-tutorial/02-lifecycle-and-effects.md`，SHA `8e75708eb0cba1aceb7fa3dae5ae334995eb113f`，2026-12-15 r1344A 经 GitHub MCP 实拉；逐串命中 `The effect body runs during load; the disposer it returns runs during unload. You never call the disposer yourself for a plugin-lifetime resource` / `fiber.dispose() resolves after all of the plugin's cleanup — including async disposers — has finished, and recursively unloads any child plugins it mounted` / `disposers start in reverse registration order, but multiple async disposers run concurrently. If teardown steps must run in sequence, keep them in one disposer and await them there` / `disposers start in reverse registration order`）

- **★别把"逆序"当成串行**：清理器按逆注册序**启动**，但多个 async disposer 是**并发**跑的 ⇒ 两个都 `await` 外部释放的清理器，完成顺序不确定。
- **★需要先后关系就合并**：必须"先停写、再断连、再删文件"的收尾，写进**同一个 disposer** 里逐个 `await`，而不是指望三个 disposer 的注册顺序。
- **★资源的生命周期只有两个时点**：effect 体在加载时跑、返回的 disposer 在卸载时跑；插件生命期的资源**不要自己调 disposer**，交给卸载路径（含热重载）。
- **★父句柄的完成语义**：`fiber.dispose()` 在**全部**清理（含异步）结束后才 resolve，并递归卸载它挂过的子插件 ⇒ 验收"真的清干净了"要等这个 promise，不是等一个 tick。
- **★判据**：把有依赖的收尾拆成多个 async disposer ⇒ 随机顺序的偶发失败；在自己的代码里手动调 disposer ⇒ 卸载路径再调一次，双重释放。
- **★与 r1343C-5 分工**：那条讲热替换前提（卸载释放效果）；本条讲**清理的顺序与并发语义**，重叠约 30%。
- **提升层**：工具（清理语义）+ 工作流（有序收尾）。触发词：reverse registration order、async disposers run concurrently、keep them in one disposer、dispose resolves after cleanup。

## r1344B-5 · 独立条目一行一条、经注册表登记：把"一组可独立增删的东西"塞进一个插件的 `config` 里，四个能力全丢（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/core-guidelines/backend.md`，SHA `45d6c722a5729fb01a19a5ddc3815a708cdb5de3`，2026-12-15 r1344B 经 GitHub MCP 实拉；逐串命中 `A bundle patch replaces a row's config wholesale. Another bundle cannot add, override, or remove one entry of a list; it must restate the whole list` / `An entry inside config has no disabled field, so it cannot be turned off on its own` / `Editing one entry reloads the plugin that owns the list, and one invalid entry fails every entry` / `Each row registers its definition with ctx.agentPresets.register() and yields the disposer from [Service.init]` / `Declare a registry service whose register(entry) returns the disposer` / `Values without their own identity that together form one setting, such as a set of retryable failure codes or a list of allowed hosts`）

- **★四个能力是一次性丢掉的**：塞进一个 `config` 列表后——① 别人的 bundle 只能**整表重述**（两个 bundle 各自重述会互相覆盖）；② 条目**没有 `disabled`**（`disabled` 只作用于 Loader 行，`!!js` 条件也一样）；③ 改一条要**重载拥有整表的插件**；④ **一条非法就让整表失败**。想要逐条 diff/校验/诊断/拆解，就得自己实现一遍。
- **★正解是"一行一条 + 注册表"**：每个条目自己的 Loader 行，插件把它 `registry.register(entry)`，**返回 disposer 并由 `[Service.init]` 产出** ⇒ 删/禁/坏一条只影响那一条；查找、排序、重复身份报错、逐条诊断归注册表所有。
- **★注册表自己的 `config` 只放整组设置**：比如默认条目 id；不是"再放一份条目清单"——那是把同一个病换了个位置。
- **★例外三类要认**：无独立身份的"一组值"（可重试错误码、允许主机列表）、描述单条目的字段（某条 provider 路由下的 `models` 列表）、`group: true` 的子条目（每个孩子本身就是 Loader 行，patch 按 id 插/覆/禁）。
- **★判据**：问"部署/用户能不能在不碰别人的情况下加、换、删这一个"——能，就必须一行一条；"是不是同一个设置的若干值"——是，才留在 `config` 里。
- **★与 r1343A-3 分工**：那条讲共享层不许按业务来源分支（实现面）；本条讲**装配单元与注册表 ownership**（配置面），重叠约 40%。
- **提升层**：工作流（增量 patch 与逐条诊断）+ 可复用 Skill（独立条目三例外）。触发词：bundle patch restates whole list、no per-entry disabled、one invalid fails all、registry.register returns disposer、Service.init。

## r1399B-1 · 插件清单的三个策略位、三种来源、两套清单（来源：GitHub `openai/plugins`·`README.md`（SHA `e901b40b`）与 `.agents/plugins/marketplace.json`，2026-12-17 r1399B 经 GitHub MCP 实拉；逐串命中 `The default marketplace lives at .agents/plugins/marketplace.json` / `API key login users have a separate marketplace at .agents/plugins/api_marketplace.json` / `"authentication": "ON_INSTALL"` 与 `"authentication": "ON_USE"` / `"products": ["CODEX"]` / `"source": "git-subdir"` + `"path": "codex-packages/qodo"` / `required .codex-plugin/plugin.json manifest and optional companion surfaces such as skills/, .app.json, .mcp.json`）

- **★策略位三件写进清单而不是写进说明**：`policy.installation`（如 `AVAILABLE`）、`policy.authentication`（**两档**：`ON_INSTALL` 装时授权 / `ON_USE` 首次调用才授权）、`policy.products`（如 `["CODEX"]`）——后者让同一条目对其它产品不可见。→ 判据：**授权时机是分发决策**：装上就能用选前者，怕空占权限选后者；同一批插件按产品门控制可见性，不必另建清单。
- **★来源三型，后两型直接把第三方仓纳管**：`local`（仓内相对路径）、`url`（整仓 git 地址）、`git-subdir`（整仓 + 子目录 `path`）。→ 判据：能不 fork 就不 fork——`url`/`git-subdir` 指向上游仓，上游更新即生效。
- **★按身份分清单，不是一套清单加开关**：默认清单 + `api_marketplace.json`（**API key 登录用户走另一套**）。→ 判据：不同登录方式的能力面不同，清单本身就要分叉，靠条目里的条件字段补不干净。
- **★清单只做指针，能力自己声明**：`plugin.json` 以 `apps: "./.app.json"`、`mcpServers: "./.mcp.json"` 引外部文件，`interface.capabilities` 显式列出（示例含 `Write`）、`defaultPrompt` 一条、图标与品牌色给相对路径。→ 判据：**写权限不声明就不该有**；清单内联一切会让"同一插件复用给另一产品"变成整段复制。
- **★清单条目可覆盖展示名**：条目加 `interface.displayName` 即换对外名字（同仓条目 `CrowdStrike Falcon Foundry` 这类）。→ 判据：上架名与仓内名解耦，改文案不动包。
- **判重**：全库 `ON_INSTALL` / `ON_USE` / `git-subdir` 在 SKILL 层 **0 命中**；`marketplace.json` 仅出现在 `.research/orchivane` 研究笔记（非 SKILL），与本条不重叠。
- **提升层**：工作流（插件分发与授权时机）／工具（清单字段语义）／可复用 Skill（"上架前四问"：授权在何时、对哪个产品、源在哪、能力声明写了没）。


## r1401C-2 · 无凭据通道永远不会被自动选中：抓页面型免费后端只作兜底，生产走 API 版（来源：docs.openclaw.ai `tools/duckduckgo-search.md`，3,287 B，2026-12-17 r1401C 实拉；逐串命中 `OpenClaw supports DuckDuckGo as a key-free web_search provider. No API key or account is required` / `DuckDuckGo is never auto-selected, since auto-detection only considers providers with usable credentials. Set it explicitly` / `scrapes DuckDuckGo's non-JavaScript HTML search pages -- not an official API. Expect occasional breakage from bot-challenge pages or HTML changes` / `OpenClaw's auto-detect only considers providers with usable credentials, so a key-free provider like DuckDuckGo is never chosen automatically` / `region and safeSearch tool parameters override the plugin config values above on a per-query basis` / `SafeSearch defaults to moderate when not configured` / `For production use, consider Brave Search (free tier available) or another API-backed provider`；全库 `bot-challenge` 0 · `免密钥提供方` 0）

- **★"零配置可用"和"会被默认启用"是两件事**：自动探测**只认有可用凭据的提供方**，所以免密钥通道（DuckDuckGo 这类）**永远要人显式选**——好处是不会在你不知情时启一个爬页面后端，代价是"装了却没生效"要显式配。
- **★抓 HTML 的后端是实验路径，不是生产路径**：它抓的是无 JS 的 HTML 搜索页、不是官方 API，会遇到 bot 挑战页与结构变更；**生产建议换带 API 的提供方**（有免费额度也算），把免费件留在"没凭据也能先跑通"的场景。
- **★安全默认写死在通道侧**：SafeSearch 未配时默认 `moderate`；每次查询的 `region`/`safeSearch` 参数**覆盖**插件配置——按查询分级比全局关掉更可控。
- 判据：选搜索/抓取类插件先问三句——**它有没有凭据面（决定会不会被自动选中）、它是不是抓页面（决定能不能进生产）、默认安全档是多少**；与 r1346A-5/C-3（作用域与回落）分工：那两条管"读到不该读的"，本条管**无凭据通道的选型与启用边界**，重叠约 25%。**提升层**：工具（提供方选型）／工作流（上线前能力核对）。触发词：key-free provider、never auto-selected、usable credentials、scrapes HTML pages、bot-challenge、production use API-backed、safeSearch default moderate。

## r1431A-1 · 会带来运行时副作用的可选模块，安装器必须"停下来要求人拍板"，不许按 profile 默认带上（来源：`affaan-m/ECC` README 119,483B，2026-12-18 r1431A 实拉；逐串命中 `Any install whose profile or modules would materialize the hook runtime requires an explicit decision` / `Without --enable-hooks or --no-hooks, the installer prints what the hooks can do and stops before writing anything`）

- **★判据写法**：只要某个 profile 会"物化"出带运行时副作用的模块（hooks 运行器、后台服务、常驻进程），安装器就不能凭 profile 名字默认装上——必须先**打印这个模块能做什么**，然后**在写入前停下**，等人给 `--enable-hooks` 或 `--no-hooks` 二选一。
- **★为什么不是"默认关"就够**：默认关只是让人少看见；打印能力清单再停，人是在**知道后果**的前提下选的。两者差别在事后追责与误装率。
- **★配套**：可选模块要能"后补"（先装 core，再 `--modules hooks-runtime --enable-hooks` 单独加），这样决定不必在第一次安装时一次做对。
- **★迁移到本地 skill 体系**：安装任何带 hook/常驻进程/定时任务的能力包时，同样三件——能力清单打印、显式开关、可后补；不要用"profile 里默认包含"当默认同意。
- **判重**：`enable-hooks` 0 命中、`explicit decision` 0 命中；与既有"高风险操作人工审批"同族但对象不同（那条管工具调用，本条管**安装期能力选择**）。重叠 <20%。
- **提升层**：工具（安装器交互契约）/ 工作流（安装评审）。

## r1431A-2 · 约定式自动发现与显式声明会打架：能自动加载的配置，一旦在清单里再写一遍就变"重复"，且版本变更会反复翻转（来源：同上 README 逐串命中 `Claude Code v2.1+ automatically loads hooks/hooks.json from any installed plugin by convention` / `Explicitly declaring it in plugin.json causes a duplicate detection error` / `Duplicate hooks file detected: ./hooks/hooks.json resolves to already-loaded file` / `There is now a regression test to prevent this from being reintroduced`）

- **★两种加载模型互斥**：**约定式**（按固定路径自动发现 `hooks/hooks.json`）与**声明式**（在 `plugin.json` 里写 `hooks` 字段）。宿主一旦采用约定式，再写声明就变成"同一份文件被加载两次"，直接报错。
- **★这是版本漂移型故障**：README 自述该行为**随 Claude Code 版本变过**，导致反复 fix/revert（issue #29/#52/#103）。→ 判据：**跨版本会变的加载语义，必须用回归测试钉住**，光写文档会被下一次升级推翻。
- **★可复用判据（写插件/能力包清单时）**：先确认宿主是"按路径自动发现"还是"按清单字段加载"——**二选一，不要两套都写**；不确定就查宿主版本 + 保留一条最小回归用例（装上去看是否报 duplicate）。
- **★同一原理的镜像形式**：凡是"约定文件名"（`SKILL.md`、`hooks/hooks.json`、`agents/*.md`）已被自动扫描，清单里再声明就是重复来源，宁可不写。
- **判重**：`Duplicate hooks` 0 命中、`duplicate detection` 0 命中；与 r1430A-2「三类覆盖清单」不同（那条讲覆盖能力的替换/禁用/注入，本条讲**加载机制的重复登记**）。重叠 <25%。
- **提升层**：工具（插件清单编写）/ 可复用 Skill（回归钉住语义）。

## r1431B-1 · hooks 脚本、MCP 服务器、项目指令是"三类可执行配置"，一视同仁；且"运行期开关"与"安装期过滤器"不是一回事（来源：`affaan-m/ECC` README §Security，119,483B，2026-12-18 r1431B 实拉；逐串命中 `Hooks can run shell commands, MCP servers can hold credentials, and project instructions can enter an agent's context. Treat all three as executable configuration` / `Do not copy raw hooks/hooks.json into ~/.claude/settings.json after a plugin install ... a second copy can make them fire twice` / `Use /mcp for Claude Code runtime disables; Claude Code persists those choices in ~/.claude.json` / `ECC_DISABLED_MCPS is an ECC install/sync filter, not a live Claude Code toggle`）

- **★三兄弟一起审**：hook 能执行任意 shell、MCP 握着凭据、项目指令能直接进上下文——三者都是**可执行配置**，审视标准应与代码相同（来源可信、内容可读、最小权限）。
- **★同一份 hooks 别装两次**：插件安装后自动加载 `hooks/hooks.json`，再把原文件拷进 `settings.json` 会**双触发**（每条 hook 跑两遍：重复写日志、重复拦命令、重复扣费）。
- **★两套开关别混用**：**运行期开关**（如 `/mcp` 停用服务器，选择持久化在用户配置里）管"这次会话用不用"；**安装期过滤器**（如 `ECC_DISABLED_MCPS`）只在安装/同步时决定写不写配置，**不改运行时行为**。→ 判据：**"我关了它"要先分清关的是装载还是运行**；以为关了实际只是不再生成配置，是典型的假安全。
- **★判重**：`ECC_DISABLED_MCPS` 0、`安装期过滤` 0、`二次复制` 0、`可执行配置` 2（非专节）。
- **★提升层**：工具（配置审计）/ 工作流（装后自检）。

## r1432A-1 · 目录/市场的"证据分"要能机器复算：0–5 分由 8 个可核查信号合成，而不是人工判断或星级（来源：deepseek-plugin.org `/about/methodology` 47,032B，2026-12-18 r1432A 一手 curl 直连实拉；逐串命中 `5-Dimension Plugin Evidence & 168h Freshness` / `a 5-dimension aggregate score (0–5) derived from 8 machine-checkable signals` / 五维信号定义 Source Integrity（README + GitHub mirror + `dsh-plugin` topic 三者齐备）/ Executable Install（安装命令逐字提取且**不剥参数**）/ Maintenance & License（生成双语文档 + 仓库声明**可识别的 SPDX 许可证**）/ DSH Compatibility（compatibility 元数据中**显式声明宿主版本**）/ Risk Pattern Scan（扫安装命令与 README 的 `curl|bash`、`eval`、`base64 -d`）/ `Ruleset Version`）

- **★把"值不值得装"拆成可逐项打勾的五维，而不是一个字的总评**：① **来源完整**——README 抓得到 + 有 GitHub 镜像同步 + 打了生态 topic，三者齐备才算；② **可执行安装**——能从上游 registry 或 README **逐字**取出一条完整安装命令，且**不剥掉参数**（剥参数＝装出来的不是作者要的形态）；③ **维护与许可**——有生成的分析文档 + 仓库声明**可识别的 SPDX 许可证**；④ **兼容声明**——元数据里**显式写宿主兼容目标**，不是"应该能用"；⑤ **风险模式扫描**——安装与运行命令里无 `curl|bash`、`eval`、`base64 -d` 这类即时执行形态。
- **★为什么是五维而不是总分**：单一总分可以被一条强项拉平（星多就能掩掉没许可证）；**五维各自二值**才能定位"差在哪一维"，也才能在装完出问题后回指是哪个信号当时就没满足。
- **★星级不是证据**：目录页把 `77.8k` 星与安全评分并列展示，但星级不进五个维度之一——**星数衡量的是流行度，不是"这份工件是否可核查"**；把星当通过条件等于把流行度当安全性。
- **判据（落到我方选品）**：给候选插件打分时五项逐条写"是/否 + 证据位置"，**不写"整体不错"**；任一项为否就写明后果（如"无 SPDX 许可证"→ 分发与二次修改边界不明，只能自用不能进技能库）。
- **判重**：`5-dimension` 1 命中（非本主题）、`evidence score` 0、`SPDX` 8（均为许可证识别泛述，无评分口径）。
- **提升层**：工作流（选品评分卡）/ 工具（可复算的评分脚本）。

## r1432A-2 · 证据带保鲜期：168 小时后徽章自动失效，且必须显式写出"验证边界"——自动证据≠运行时安全（来源：同上 `/about/methodology`；逐串命中 `168-hour freshness window` / `168-hour freshness expiry` / `Verification Boundary` / `Automated evidence proves what public artifacts declare at the last verification timestamp. It does not guarantee runtime safety, quality, or official DeepSeek endorsement.` / `Always review upstream repositories before installing plugins`）

- **★"Verified" 必须带时间戳与过期规则**：目录把徽章绑在 **168 小时（7 天）** 窗口上，超窗即失效——**证据会腐坏**，一个三个月前的"已核验"等于没核验。
- **★验证边界要写在页面上，不是藏在条款里**：原文明确"自动化证据只证明**公开工件在最后核验时刻的声明**"，**不保证运行时安全、质量或官方背书**，并要求安装前回看上游仓库。
- **★据此改写我方"可信"口径**：任何"已核验/已通过"的结论都必须写成三件套——**核验对象（哪个工件）+ 核验时刻 + 有效期**；无时间戳的"通过"不得进入选品结论。
- **判据**：过期的通过结论按"未知"处理，重新跑一遍五维；对**运行时行为**（装上去会不会做事）另设一道验证，不能拿静态证据顶。
- **判重**：`verification boundary` 0、`徽章有效期` 0；与 r1430B-4「审计徽章逐家读」互补——那条管**多vendor 结论不一致**，本条管**同一结论的时间衰减与适用范围**。
- **提升层**：工作流（证据生命周期）/ 工具（带时间戳的选品记录）。

## r1432A-3 · 门禁规则集自身要版本化+带生效日期，才能重判旧结论（来源：同上 `/about/methodology`；逐串命中 `Ruleset Version` / `Current ruleset v2.0 (2026-12-10): combines automated official-source verification with 5-dimension plugin evidence and 168-hour freshness expiry`）

- **★评分规则本身是版本化对象**：目录公布 `ruleset v2.0 (2026-12-10)`——**同一工件在 v1 与 v2 下可以得出不同结论**，所以"当时通过"必须能追溯到"当时用的是哪版规则"。
- **★为什么必须版本化**：规则一改（新增一维、换阈值、缩窗口），历史结论**自动失真**；不标版本就只能整体重跑或整体作废，两者都浪费。
- **★落地写法**：我方门禁脚本/评分卡在输出里带 `ruleset=<版本> <生效日期>` 一行；规则变更时**只重判受影响的条目**（按版本区间筛选），而不是全量重跑。
- **判据**：结论记录缺 ruleset 版本＝不可复算；改了阈值却不升 ruleset 版本＝历史结论与新结论混在同一口径里，事后无法解释"为什么上周能过这周不过"。
- **判重**：`ruleset` 8 命中均为 GitHub branch rulesets（仓库治理），`规则集版本` 3 命中不含门禁自版本化；本案首次把"规则集版本+生效日期"用于插件选品门禁。
- **提升层**：工作流（门禁治理）/ 可复用 Skill（评分卡模板带版本行）。


## r1507A-2 · 版本钉在"步骤"不在"平台"＋兼容过滤在分发端：不兼容版本直接从目录消失（来源：activepieces.com/docs/install/architecture/piece-syncing.md，3,566 字符，2026-12-21 r1507A 实拉；逐串命中 `Each step is pinned to an exact version` / `Flows never auto-upgrade. Version bumps are explicit, through the builder` / `Every piece declares a minimumSupportedRelease` / `The catalog filters pieces against the running server's release` / `an out-of-range piece is never listed in the builder and never served from the registry` / `Your instance sends its release to the registry` / `Your instance discards the piece versions that the registry didn't return` / `The dialog warns when the change crosses a minor or major boundary`；全库 `minimumSupportedRelease` 0 · `兼容过滤` 0）

- **★版本钉在步骤层，不钉在平台层**：加一步就记下当时的精确版本（如 `0.5.3`），此后不自动跟随；升级是显式动作，跨 minor/major 还会告警。→ 判据：**"平台升级"和"这一步用哪个版本"是两件事**；指望整体升平台把流程都带到新版，等于用可复现性换省事。
- **★兼容过滤发生在分发端，不在客户端**：实例上报自己的 release → registry 只回能跑的版本 → 实例安装 → **registry 没回的版本被丢弃**。→ 判据：**"目录里看不到"不等于"不存在"**，是分发端按你的版本筛过；反过来也意味着不兼容项不会残留成可选项等人误点。
- **★低版本会被整段断供**：新包把 `minimumSupportedRelease` 抬过某条线后，线下实例连新包和修复都收不到（原文：低于 0.82.0 拿不到任何新发布）。→ 判据：自托管要单独盯"最低兼容线"，别等报错才发现已经断供。
- **与 §r1399B-1（清单策略位/来源）、§r1405A-3（能力包 path vs ref 精确版本）分工**：那两条管"装什么、怎么声明"，本条管**分发端如何按运行版本裁剪可用集**，重叠约 35%、独有增量 >55%。→ **提升层**：工具（插件版本解析）／工作流（升级前兼容核对）。触发词：pinned to an exact version、never auto-upgrade、minimumSupportedRelease、catalog filters、discards、minor or major boundary、版本断供。

## r1518C-2 · 插件信任四问 + "路线图不许冒充已发布" · 来源：Dify《Trust is a feature…》同页（129,909 字符，2026-12-22 r1518C 实拉）

- **★信任靠可重复控制，不靠徽章和形容词**：`trust can no longer be communicated with a badge and a reassuring adjective. A marketplace earns confidence through repeatable controls: what enters a package, what a plugin can reach, which version was examined, and what happens when evidence changes`。→ 选型四问，缺一条就不能定：**包里装了什么／它能触达什么／审的是哪个版本／证据变了以后怎么办**。
- **★"证据变化即重审"，审的不是插件而是版本**：四问里 `which version was examined` 与 `what happens when evidence changes` 是两条，意味着一份通过记录只对当时那个版本有效；升级即回到未审状态。→ 判据：**记录里必须钉版本号**，只写"某插件已审"等于没有审。
- **★路线图不许戴假胡子冒充上线**：`trust declines quickly when a roadmap puts on a fake mustache and introduces itself as shipped`。宣称"已有控制"而实际在路线图里，比承认没有更快摧毁信任。→ 对外描述能力时，**已上线／预研／路线图三段必须分开写**，混写一次，后面所有"已完成"都要打折。
- **目标是让风险可见、可测、可处置，而不是承诺零风险**：`make risk visible, testable, and actionable`。→ 安全评审输出三列：可见（谁受影响）／可测（怎么复现）／可处置（谁来修、多久），写不出"可测"的那条不算发现。→ 提升层：工作流（插件选型与复核）/ 可复用 Skill（四问 + 三段声明模板）。

## r1543A-3 · 工具暴露分三档：可搜索、直给、不给——以及"后台占用时工具表冻结"（来源：docs.openclaw.ai `plugins/codex-harness/dynamic-tools`，5,593 B，2026-12-23 实拉）
- **★默认档是"可搜索"而不是全量直给**：`codexDynamicToolsLoading: "searchable"` 下绝大多数工具进 `openclaw` 命名空间的工具检索，**首请求因此很小**；少数必须常驻直给（`agents_list`、`ask_user`、`sessions_spawn`、goal 三件套、message-only 回复等）；标了 `catalogMode: "direct-only"` 的工具（如 `computer`、`openclaw`）走 `openclaw_direct`，**为的是图像结果与审批跟同一次模型调用绑在一起**。
- **★第三档是"不给"**：`read`/`write`/`edit`/`apply_patch`/`exec`/`process`/`update_plan`/`tool_call`/`tool_describe`/`tool_search` 一律不提供给上游——宿主自带同类；还要裁就用 `codexDynamicToolsExclude`。
- **★自动切全量直给的三种情形**：原生工具被禁用、远程 app-server、小模型（如 `gpt-5.4-nano`）——**只有链路远或模型弱时才值得付整张工具表的 token**；有限 allowlist 关掉 Code Mode 时，宿主改用自家 `exec`/`process` 补位。
- **★策略只管网关供的工具**：`tools.gatewayPolicy` 限制不到上游原生工具与子代理；改完必须重启网关，且线程已认知过的工具再调用会返回 policy denial，表现为**"这把工具明明在却被拒"**。
- **★后台还在用这个线程时工具表被冻结**：被移除或修改的工具**立即失效**，新定义要等后台那件事结束才生效；若上下文投递不进该线程，**直接拒收这条消息并保留后台任务**，只能等它结束或停掉再重发。
- **`appServer.directToolEndpoints` 填的是模型推理 base_url（scheme/port/path 都要匹配），不是 app-server 的 WebSocket 地址**；只该给"会拒绝 Code Mode 语法"的严格端点。
- **判重**：searchable/direct-only/不给三档、directToolEndpoints、工具表冻结全库 0 命中；与 r1542B-1（有限 allowlist 导致整轮降级）互补——那条讲降级的触发，本条讲降级后工具怎么补位、什么时候不该直给。**提升层**：工具（工具暴露档位与裁剪）／工作流（线程被占用时的消息处置）／可复用 Skill（工具表瘦身判据）。

## r1543C-2 · 自检工具的边界："Gateway restarted and verified" 只说明网关健康，不等于每项修复生效（来源：docs.openclaw.ai `cli/doctor/checks`，10,977 B，2026-12-23 实拉）
- **★"已重启并验证"是健康结论，不是修复结论**：Doctor 报 `Gateway restarted and verified` 只代表网关自身健康，**其余 finding 要逐条回看**；同理**非交互/无终端模式下它不提问，但仍会改旧状态**（"没问我"不等于"没动过"）。
- **★两种模式禁止修复**：`OPENCLAW_NIX_MODE=1` 时 `--fix`、`--yes`、`--generate-gateway-token` **全部禁用**，只能改 Nix 源；`exec` 类密钥命令**除非加 `--allow-exec` 否则不执行**。
- **★安装策略修不好，安装就一直被封**：`security.installPolicy.exec` 有错要先改对，再 `openclaw doctor --deep`；**策略可用之前所有安装继续被阻断**——所以"装不上"先看策略而不是重装。
- **★改配置的备份与禁改规则**：每次配置改动都在 `~/.openclaw/openclaw.json.bak` 留一份、另有 `.bak.1`–`.bak.4`；`--fix` 会**删掉不认识的键并逐条列出**；**`openclaw.json` 读不出来且没有可用副本时，Doctor 不动它**，先 `openclaw config validate` 定位错误。
- **★两个容易误判的"坏了"**：bootstrap 文件过大时**被截断的部分 agent 根本看不到**（不是模型忽略）；设了代理变量但 `tools.web.fetch.useTrustedEnvProxy` 关着，`web_fetch` **仍直连**。
- **★权限别想当然**：没配 `commands.ownerAllowFrom` 时不存在频道指令所有者，**只有所有者能跑所有者命令与批准危险动作，配对本身不授予该权限**；Control UI 的管理员入口走 `openclaw dashboard`。
- **判重**：`ownerAllowFrom` 曾出现在 agent-guild，但"配对≠授权"的判定与本条其余四点（verified 语义、Nix 禁修、installPolicy 阻断、读不出不乱改）均未覆盖；与 r1541B-2（迁移四入口）分工：那条讲**配置迁移时机**，本条讲**自检结论的可信范围**。**提升层**：工作流（自检结果怎么读）／工具（doctor 模式开关）／可复用 Skill（"修好了吗"三问）。

## r1544B-2 · Doctor 的修复权有明确边界：`--fix` 不清理服务、不批准配对、也改不了主机策略（来源：docs.openclaw.ai `gateway/doctor/gateway-and-services`，11,615 B，2026-12-23 实拉）
- **★`--fix` 会跳过服务清理**：旧 gateway 服务（launchd/systemd/schtasks）只有**交互式跑 `openclaw doctor`** 时才会点名"可停可删"，回车或选 No 即保留；**`--fix` 跳过这一步**。清理只覆盖自己的服务与被识别的 legacy 启动器，**Windows 服务、未识别的 Linux unit、系统级服务要人工看**；自定义 systemd 设置与 `X-` 元数据只报告不改。
- **★存在系统级服务时它不会装用户级服务**：Linux 上已有系统级 OpenClaw 服务时 Doctor 不装 user service（会用 `gateway status --deep` 发现重复）；由外部 supervisor 托管时设 `OPENCLAW_SERVICE_REPAIR_POLICY=external`。
- **★别的账号的旧系统网关会卡住 schema 迁移**：只要它"使用或可能使用"同一个数据库就阻塞；要么恢复检查权限，要么以服务账号身份跑 Doctor。
- **★配对与令牌它只报告、不动手**：待首次配对或角色/范围升级 → `devices list` 再 `devices approve`；令牌缺失、scope 越界、本地缓存令牌过期 → `devices rotate`；设备身份与批准记录不符 → `devices remove` 后重新批准；退役的 `identity/device-auth.json` 与 `devices/*.json`、`nodes/*.json` → 停网关跑 `--fix`，**SQLite 记录优先、原件归档**。
- **★两个"看着像坏其实是正常"**：服务在跑但尚未监听时 Doctor **只警告并 exit 0**，一分钟后再 `gateway status`，别当失败重装；主机关机超时低于 90 秒的警告是**主机策略，重装网关改不了**。systemd 用户服务会开 lingering 以免登出被杀。
- **★只打默认 agent 的问题**：Skills（允许但不可用）、Plugins（报错/兼容性/加载诊断）、Claude CLI 三类只报默认 agent，全量清单走 `skills check`、`plugins list`。
- **判重**：服务清理矩阵、`OPENCLAW_SERVICE_REPAIR_POLICY`、配对四态修法、"未监听 exit 0"全库 0 命中；与 r1543C-2 分工：那条讲**结论可信范围**，本条讲**哪些动作它根本不做**。**提升层**：工作流（修复分工）／工具（doctor/devices 命令族）／可复用 Skill（"自检只报不改"的边界清单）。

## r1545B-3 · 插件"装上了"的三层证据与各自的修法

来源：docs.openclaw.ai `cli/plugins/inspect-and-diagnose.md`（5,092 B，2026-12-23 r1545B 实拉）。

- **`inspect` 不执行插件**，只报身份、状态、来源、声明能力、策略与诊断；加 `--runtime` 才会真加载并列出 hooks、tools、commands、services、Gateway 方法与 HTTP 路由。
- **三层状态必须分开看**：CLI 里 `status: loaded` 只说明**这条命令**能加载它，不代表网关已加载；JSON 的 `gatewayRuntime` 才是运行中网关的状态，取不到时为 `null`。命令型插件要按 `--runtime` 列出的 `cliCommands` 路径直接调用（如 `openclaw demo-git ping`）。
- **启用前先看契约**：JSON 的 `contracts.agentToolResultMiddleware`、`contracts.trustedToolPolicies` 决定它会插手工具结果与信任策略；形态四类 `plain-capability` / `hybrid-capability` / `hook-only` / `non-capability` 决定该不该指望它有工具。
- **`plugins doctor` 不查运行中的网关**（那是 `health` 的事）；它报加载错误、manifest 问题、兼容性提示、以及配置指向了不存在的插件。
- **修法逐条不同**：加载失败 → `inspect --runtime` 按它点名的路径/属主/依赖/安装项修，**保留插件配置**；`sdk-incompatible` → `plugins update <id>`，点名嵌套 SDK 且更新无效则找作者；`present but blocked` 是路径安全检查拦的，改属主或去掉 world-writable，**不要删 `plugins.entries.<id>` 或 `plugins.allow`**；数据迁移未完成 → 停网关跑 `doctor --fix` 再起；缺 `register`/`activate` 导出 → `OPENCLAW_PLUGIN_LOAD_DEBUG=1` 重跑看导出；版本不匹配 → 先跑 Doctor 打印的更新命令再重启，**没打印说明还没有兼容版本，保持当前版本**。
- **registry 只是元数据**：`plugins registry` 报是否存在/过期并列出差异（JSON 看 `differences`、`refreshReasons`）；`--refresh` 重建前要先停网关，且**只修元数据不激活插件**，若因插件文件持续变动失败则先停那些更新。`doctor --fix` 另会清掉遮蔽内置插件的陈旧 `@openclaw/*` 包并修复指向宿主 `openclaw` 的插件链接。
- **判据**：判断"这插件到底生效没"要三问——inspect 声明对不对、runtime 注册有没有、gatewayRuntime 里网关认不认；三者不能互相替代。
- **提升层**：工具（三层状态与修法）/ 工作流（启用前审契约）/ 可复用 Skill（"声明→加载→网关"三级核验）。

## r1545C-2 · "Signed in / Configured" 只说明保存过，不说明能用

来源：docs.openclaw.ai `cli/mcp/control-ui.md`（2,042 B，2026-12-23 r1545C 实拉）。

- **控制台页面本身不连服务器**：`/settings/mcp` 只展示传输方式、登录态、工具过滤、超时，**Signed in 表示"登录已保存"，不是"服务器能用"**；凭据页的 **Configured 同理，只表示 key 已存**。
- **测活要停网关再探**：真正验证服务器要停掉网关并跑 `openclaw mcp doctor --probe`；在跑着的网关上点来点去看不出链路好坏。
- **插件自带 server 默认随插件生效**：要覆盖就写 `mcp.servers.<id>`，`enabled: false` 才是关掉它；不用先删插件。
- **登录失败按弹窗说的做**：若提示"凭据已保存"，先回去看账号状态再重试；没弹出浏览器标签用 **Reopen browser tab**；被问"确认网关地址"时先核对是不是你自己的（回调中继会把地址交出去）。
- **判据**：把"已登录/已配置/已启用"三种保存态与"能调用"分开验收，验收命令只有 `mcp doctor --probe` 一类真实探测。
- **提升层**：工具（控制台三态与探活命令）/ 工作流（停网关再测）/ 可复用 Skill（"保存态≠可用态"验收清单）。

## r1546A-1 · 插件清单只读一次、不轮询：磁盘上改好文件不等于运行中的网关在用（来源：docs.openclaw.ai `plugins/architecture-internals/load-pipeline`，5,638 字符，2026-12-23 r1546A 实拉；逐串命中 `OpenClaw reads plugin packages, manifests, and discovery paths once, then reuses that inventory` / `OpenClaw does not poll plugin files for changes` / `A running Gateway uses edited, added, or removed plugin files only after an install, update, plugin reload, or Gateway restart` / `A missing file also stays missing until then` / `Repairing files with a standalone registry refresh or openclaw doctor does not prove that a running Gateway uses them. Reload the plugin to be sure` / `plugins.refresh applies a new inventory to the running Gateway and returns restartRequired: false, even when passive config reload is disabled` / `Node keeps a failed native ESM evaluation for the life of the process. Restarting a channel account does not repair it` / `Conflicting plugin IDs from different workspaces are rejected` / `A declared provider that fails to load is not replaced by another plugin's hook alias` / `Enablement, trust, credentials, and account health are checked live. They are not part of the inventory`）

- **★生效点是事件不是文件**：插件包、清单、发现路径只在启动时读一次并复用该清单；**OpenClaw 不轮询插件文件**。改过、加过、删过的插件文件，只有经过一次 install / update / plugin reload / 网关重启之后才对运行中的网关生效；**删掉的文件也会一直"缺失"到那一步**。
- **★"修好了"和"跑起来了"是两个证据**：用独立的 registry refresh 或 `openclaw doctor` 修文件，**不能证明运行中的网关用了它们**——要 reload 才能确定。`plugins.refresh` 是把新清单应用到运行中的网关并返回 `restartRequired: false`，**即使被动配置重载被禁用也成立**。
- **★Node 会把失败的 native ESM 求值留到进程结束**：改好模块后**重启通道账号没用**，必须重启网关；否则一直是那份失败的求值结果。
- **★冲突与兜底都不做"猜"**：不同工作区的同名 plugin ID 直接拒绝；声明了却加载失败的 provider **不会**被别的插件的 hook 别名顶上——所以"某能力忽然由别人接管"不是设计行为。
- **★活检查不在清单里**：启用状态、信任、凭据、账号健康都是每次实查，**不属于 inventory**——清单读过不代表权限还在。
- **判据**：动完插件先 reload 再验行为；排障时先问"网关现在的清单是哪一份"，别拿磁盘上的文件当生效证据。
- **提升层**：工具（reload/refresh 语义）／工作流（改插件后的验证顺序）／可复用 Skill（"磁盘态 ≠ 运行态"的生效判据）。

## r1546C-3 · 包与导入的硬约束：一律走窄子路径、多扩展包按"包名/文件名"定 ID、扩展条目不许逃出包目录（来源：docs.openclaw.ai `plugins/architecture-internals/packaging`，9,330 字符，2026-12-23 r1546C 实拉；逐串命中 `Use narrow SDK subpaths instead of the monolithic ... root barrel` / `the plugin id becomes <manifestOrPackageName>/<fileBase>` / `after symlink resolution` / `Entries that escape the package directory are rejected` / `project-local npm install --omit=dev --ignore-scripts and ignores inherited global npm install settings` / `Avoid packages that require postinstall builds` / `Never import another plugin package's src/* from core or from another plugin` / `do not require an openclaw dependency link`）

- **★导入走窄子路径，不碰总入口**：按用途分别引 `plugin-entry`（注册原语）、`channel-core`（通道入口/构建）、`core`（通用工具与伞契约）；通道类再细分到 `channel-setup`/`setup-runtime`/`setup-tools`/`channel-pairing`/`channel-contract`/`channel-inbound`/`channel-outbound`/`secret-input`/`webhook-ingress` 等；审批行为收进**一个** `approvalCapability` 契约。**已删除的旧子路径不能靠"还在导出"续命**，替换路径不会导出全部旧助手与类型。
- **★多扩展包按 `<包名或清单名>/<文件名>` 生成 ID**，清单里有 id 就以清单为准、否则用未加 scope 的包名——所以同一包里加文件会**新增插件**，不是"给现有插件加功能"。
- **★扩展条目必须留在包目录内（解析符号链接之后）**，越界直接拒；跨插件**禁止** import 别人的 `src/*`。
- **★安装依赖的姿势决定能不能跑**：项目本地 `npm install --omit=dev --ignore-scripts`、**忽略继承的全局 npm 设置**——所以**依赖 postinstall 构建的包直接别选**；装了 npm 依赖要在该目录装出 `node_modules`，只拷 `dist`/拍平打包会加载失败。
- **★打包后的插件不需要 `openclaw` 依赖链接**（setup 与 provider 发现回调用运行宿主的 SDK）。
- **提升层**：工具（SDK 子路径与安装命令）／工作流（发版前查包结构）／可复用 Skill（"包的边界=权限边界"）。

## r1556B-1 · 注册表"删掉了"不等于"你机器上没有"：技能南链按平台分级处置（来源：vercel.com/kb/bulletin/security-bulletin-malicious-agent-skills-listed-on-skills-sh，2026-12-21 发布、2026-12-23 r1556B 实拉 330,768 B；逐串命中 `Malicious third-party skills appeared on the Hot and Trending lists` / `under the same names as popular, legitimate skills` / `Compare the full hostname or GitHub owner and repository` / `a repository suffix alone does not identify a malicious copy` / `Installation alone does not confirm that your agent ran the script` / `treat the machine as potentially compromised` / `Removing a listing does not remove a skill from your machine` / `Malicious skills that received one or more security audits were often not flagged as malicious` / `This skill has not been security scanned yet. Use at your own risk.` / `the malware it analyzed exits on these systems without running the Windows payload`）
- **★身份判定只看"完整 hostname 或 owner/repo"，技能名与后缀都不算身份**：投毒用的是**与热门正品完全同名的技能**，挂在 `surge.sh` 站点与**新建的、名字以 `-kit` 结尾的 GitHub 仓库**上。→ 判据：**"名字对得上"零证据力**；要拿安装命令或 shell 历史里的**完整 host 或 owner/repo** 去比对受影响清单，只凭"名字像 / 后缀像"永远判不出仿冒。
- **★"装过"与"跑过"是两个结论，处置动作不同**：官方明确 `Installation alone does not confirm that your agent ran the script`。→ 判据：先取证（该技能是否被读过、脚本是否被执行），再决定是"删技能"还是"当失陷机处理"；**不要因为装过就直接报废机器，也不要因为"没手动跑"就当没事**。
- **★处置按"能否落到 Windows 载荷"分级，不是按"是否中毒"分级**：**Windows 或挂了 Windows 盘的 Linux（含 WSL）→ 按可能已失陷处理**：断网隔离 → 从干净设备改浏览器里存过的密码、吊销活动会话、轮换该机可达的 API key/token（含钱包）；**macOS 或无挂载盘的 Linux → 恶意样本直接退出**，删掉技能即可。→ 判据：**同一份恶意技能在不同机器上的真实后果不同**，处置强度按平台算，不按"中招了没"算。
- **★"有安全审计"不是安全证明，"下架"也不是清除**：官方承认 `Malicious skills that received one or more security audits were often not flagged as malicious`，未扫描技能只挂一条横幅 `has not been security scanned yet. Use at your own risk.`；且 `Removing a listing does not remove a skill from your machine`。→ 判据：**审计标签只能当"有人看过"，不能当"干净"**；**注册表侧的删除/屏蔽只是不再分发，本机副本要自己删**（对照库内 r?「技能来源验证用 owner 限定 + commit 钉定」：那条管"装之前"，本条管"装之后出事怎么收"）。
- **提升层**：工具（按平台分级处置）／工作流（取证→分级→隔离/删除→凭据轮换）／可复用 Skill（"注册表干净 ≠ 本机干净；审计通过 ≠ 无恶意"）。
- **判重**：全库 `-kit` 0 · `surge.sh` 0 · `Removing a listing` 0 · `has not been security scanned yet` 0；`typosquat`/`Slopsquatting` 命中的是"包名幻觉与抢注"（装前），本条是"同名投毒 + 装后处置"，重叠约 35%。

## r1560C-1 · "能被扫描"不等于"被上传白名单限制"：发布收全量常规文件，文本抽取只是渲染面（来源：docs.openclaw.ai `clawhub/skill-format`（265,200 B 页面 / 34,277 字符正文，2026-12-23 r1560C 一手实拉）；逐串命中 `Publish accepts all regular files in the skill folder, regardless of extension` / `Ignore files, hidden paths, symlinks, macOS metadata, and server-side size limits still apply` / `Security scanners receive the complete stored artifact; text detection is a rendering and analysis concern, not an upload allowlist` / `Bounded files that contain valid UTF-8 can be previewed as escaped plain text and are included in bounded text analysis` / `Other files keep their exact bytes and are available for download`）

- **★发布端口不按扩展名放行，而是按"是不是常规文件"放行**：技能夹里所有**常规文件**都会被收（不限扩展名）；真正的边界只有四条——忽略规则（含 `.gitignore`）、隐藏路径、符号链接、服务端体积上限。→ 判据：**"改成非文本就能绕过检查"是错的**，扫描器拿的是完整存档。
- **★文本抽取是渲染与分析的关注点，不是上传过滤器**：能被当作文本预览的只是"有界 UTF-8"子集，其余文件按原字节保存、可下载；**安全扫描与文本检测是两条互不替代的线**。
- **★对作者的反向含义**：想让评审看懂、想被检索到，就必须把关键内容放进会被抽取的那一批文件（`SKILL.md` 与有界 UTF-8）；把说明塞进图片、压缩包或超大有界之外的文件，等于**存在但不可评审**。
- **判重**：`upload allowlist` 全库 2 处（`wb-skill-authoring` r1496C-2 讲"可检索面 50MB / 40 个 UTF-8 文件"），本条讲**上传受理面 vs 扫描面 vs 渲染面三者的分工**，与其"检索预算"不同轴，重叠约 30%。**提升层**：工作流（发布前自查三面）/ 可复用 Skill（包内容分层）。触发词：all regular files、regardless of extension、complete stored artifact、not an upload allowlist、bounded UTF-8、忽略规则四类。

## r1562B-3 · 依赖只在安装时装配：启动与重载从不跑包管理器，装依赖的目录不是缓存（来源：docs.openclaw.ai `plugins/dependency-resolution`（正文 31,840 字符，2026-12-23 r1562B 一手实拉）；逐串命中 `OpenClaw installs plugin dependencies only when a plugin is installed, updated, or repaired` / `Gateway startup and config reload never run a package manager` / `List runtime packages in the plugin's dependencies` / `optionalDependencies and devDependencies are not installed` / `declare openclaw as a peer dependency` / `These directories are not caches` / `npm install --omit=dev --legacy-peer-deps --ignore-scripts --no-audit --no-fund` / `A raw archive or directory install does not test the same dependency setup` / `doctor --fix can recover downloadable plugins that your config references but that are not installed. It does not repair the dependencies of a local plugin` / `--preserve-symlinks`）
- **★装配时机只有三个：安装、更新、修复**；网关启动与配置重载**从不**跑包管理器。→ 判据：启动慢/启动时不装依赖是设计，不是坏了；缺依赖也不会在重启时自愈，必须走 update/repair。
- **★只装运行时依赖**：`dependencies` 会装，`optionalDependencies` 与 `devDependencies` **不装**；用 SDK 的插件把宿主声明成 **peer dependency**，由宿主链接。→ 判据：把运行期要用的包放进 `dependencies`，放错分区等于装完就缺。
- **★安装参数是安全默认**：`npm install --omit=dev --legacy-peer-deps --ignore-scripts --no-audit --no-fund`——**`--ignore-scripts` 是关键**，安装不执行包的生命周期脚本。→ 判据：自己手工装插件依赖时也照这套参数，别为了"装得上"打开 scripts。
- **★四类来源落四个目录，且都不是缓存**：npm → `~/.openclaw/npm/projects/<encoded-package>`；git → `~/.openclaw/git`；ClawHub/归档 → `~/.openclaw/extensions`；本地目录 → 复制或引用**且不装依赖**。删任一目录等于删掉装在那里的全部插件。→ 判据：清理脚本必须整目录排除这四处，"看起来像 node_modules 缓存"就删是事故。
- **★本地目录与本地 tarball 的验证边界不同**：`npm-pack:<path.tgz>` 与注册表包走同一装配流程，能真测依赖；裸归档/裸目录装不出同样的依赖结构；本地 tarball **不获得官方插件的信任**。→ 判据：验依赖用 `npm-pack:`，验信任必须用发布包。
- **★两类"修不了"要知道**：`doctor --fix` 只救"配置里引用但没装"的可下载插件，**不修本地插件目录的依赖**；若网关以 `--preserve-symlinks`/`NODE_PRESERVE_SYMLINKS=1` 启动，外部插件可能每次启动都在 register 阶段失败（嵌套依赖路径落在 `plugin-captures` 下），尽管包本身完整。→ 判据：本地插件缺依赖就自己装；`preserve-symlinks` 环境下的启动失败优先查这个已知缺陷。
- **判重**：`preserve-symlinks` 0 · `optionalDependencies` 0 · `--ignore-scripts` 仅既有条目提及安装硬化；与 §r1433B-5（安装根是持久态、`npm-pack:` 只证安装形状、手工 install 属临时解封）同一文档的上一轮结论，本条新增**装配时机、依赖分区、四目录映射、doctor 与 symlink 两类失效**，重叠约 45%、独有增量 >40%，按增量规则合并保留。**提升层**：工具（安装参数与目录纪律）／工作流（依赖故障三步定位：时机→分区→本地/托管）。触发词：dependencies only、not caches、ignore-scripts、npm-pack、preserve-symlinks、doctor --fix。

## r1563B-2 · 按加载场景分档初始化：八种 registrationMode，受限模式下碰运行时能力直接抛错（来源：docs.openclaw.ai `plugins/sdk-entrypoints/registration-mode`（3,903 字符），2026-12-23 r1563B 一手实拉；逐串命中 `api.registrationMode` / `Channel registration, static CLI descriptors, and inert providers; skip sockets, workers, clients, and services` / `Capability/tool registration only; no channel activation` / `using a runtime capability throws an error that names the plugin and mode` / `Move runtime access out of register()` / `must initialize lazily`）
- **★同一个插件要按"这次为什么被加载"分级初始化**：`full`（正常启动，全注册）／`discovery`（只读能力发现：注册频道、静态 CLI 描述符、惰性 provider，**跳过 socket、worker、client、service**）／`tool-discovery`（只为列/跑某插件工具：只注册能力与工具，不激活频道）／`setup-only`（未配置频道：只注册频道，运行时不可用）／`setup-runtime`（配流程内：频道 + 仅配流程所需的轻运行时）／`cli-metadata`（根帮助：只出 CLI 描述符，运行时不可用）／`memory-backend`（只 `registerMemoryCapability`，其余注册被忽略，服务不起、必须**惰性初始化**）。→ 判据：任何"加载即全量初始化"的插件，在发现/帮助/配置场景都会拖慢或报错。
- **★限制要用错误点名**：在 `cli-metadata`/`setup-only` 下调用运行时能力会**抛错并点名插件与模式**；修法只有两条——把运行时访问移出 `register()`，或在 manifest 声明根命令。→ 判据：报错必须含"你是谁、你在哪个模式、该怎么做"，否则使用者只能猜。
- **判重**：`registrationMode` 0 命中 · `memory-backend` 0 命中；与 r1563A-1 的"预置态不传递"分层（那条管授权作用域，本条管**加载分档与初始化时机**），重叠约 20%。**提升层**：工具（插件/技能分档加载）／工作流（冷启动与发现性能排障：先看被以哪个模式加载）。触发词：registrationMode、discovery load、inert providers、lazy init、setup-only。
