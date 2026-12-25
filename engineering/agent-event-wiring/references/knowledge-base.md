# 知识库镜像 · Agent 事件接线

## r1344B-1 · 轮询 Agent 状态的循环是"缺事件"的设计信号：四宗罪与判定定义（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/core-guidelines/backend.md`，SHA `45d6c722a5729fb01a19a5ddc3815a708cdb5de3`，2026-12-15 r1344B 经 GitHub MCP 实拉；逐串命中 `Time-of-check to time-of-use races` / `The loop rebuilds, from status reads and sequence comparisons, a transition that the Agent loop already knows and can report exactly once` / `A detached loop runs outside the plugin's effects, so disposal does not stop it and its failures reach no owner` / `A plugin that needs such a loop usually lacks the lifecycle event or API it depends on` / `A loop that polls Agent state is a while, for, or self-rescheduling callback whose iterations wait for or read Agent or Session runtime state`）

- **★四宗罪可以逐一对照**：① 检查与使用之间有窗口（`whenIdle()` 返回后、读 `seq` 前能插进一个新回合）⇒ 每修一次就多一个 re-check；② 循环用"状态读 + 序号比较"重建了一个 Agent 早已知道的转换 ⇒ 重复状态、只差一次就能报准；③ 脱离 effect 的循环不属于任何作用域 ⇒ 卸载停不掉它、它的失败也没有主人；④ 需要这种循环通常就是**缺了那条事件或 API**。
- **★"轮询"有可执行定义**：`while` / `for` / 自调度回调，每轮等待或读取 Agent 或 Session 运行时状态（`whenIdle()`、`status`、`session.seq`、待处理输入），据此决定"动手 / 再等 / 收工"——满足即轮询，不要求显式 `setInterval`。
- **★判据**：为了"每回合结束后做一次"去轮询 ⇒ 一个间隔内结束的多回合只产出一份、跨越边界的回合被算到下一轮；"为了不阻塞"把循环丢给 `void async()` ⇒ 卸载后仍在跑。
- **★例外只有两种**：不重复的单次 `await whenIdle()`（如测试里），以及**实现空闲语义的那个包自己**。
- **提升层**：工作流（事件驱动替代轮询）+ 工具（循环判定与四宗罪体检）。**与 r1317A-2 分工**：那条管运行区间的记账与取消语义（`whenIdle()` 观察到的是整个 Agent），本条管"为什么不该轮询、怎么判定轮询"，重叠约 25%。触发词：poll Agent state、whenIdle、TOCTOU、unowned loop、missing lifecycle event。

## r1344B-2 · 按"写入时点"选事件，而不是按"状态"选事件：同一件事在不同时点有不同钩子（来源：同上；逐串命中 `Work at a turn or message boundary: listen to the Session event that records it, such as turn/start or turn/end, on session/event` / `Work that appends to the Session when a turn ends: listen to agent/turn-stopping, which runs before turn/end is appended` / `Work before a model request: register an agent/pre-step listener` / `Work when the Agent becomes idle or starts running: listen to agent/status` / `Cleanup of resources owned by one Agent: register it with agent.ctx.effect()` / `Work that must run while the Agent is idle and keep new turns from starting: call runMaintenance() synchronously from the listener that observes idleness`）

- **★按"我要写什么/写在哪"选事件**：要记一条可重放事实 ⇒ 会话边界事件（`turn/start` / `turn/end`）；**要在回合结束时往会话里追加** ⇒ 必须在 `turn/end` 被写入**之前**（`agent/turn-stopping`），否则你已经错过了那个回合；模型请求前 ⇒ `agent/pre-step`；空闲/开始 ⇒ `agent/status`。
- **★只读状态不够，写入位置决定时点**：`turn/end` 只在回合结束后才有，用它做"补一条消息"就是往下一回合写——同一件事、不同时点、两个结果。
- **★作用域资源用作用域 effect**：属于单个 Agent 的清理挂 `agent.ctx.effect()`，随 Agent 作用域解开；挂在该 ctx 上的监听器会在 `agent/disposed` 之前被移除 ⇒ 想观察 `disposed` 只能用更长命的上下文（插件上下文）。
- **★要独占空闲得"同步抢"**：`runMaintenance()` 必须从观察到空闲的那个监听器里**同步**调用，别先 await 再抢——它会在别的工作已占用 Agent 时抛错，这是特性不是故障。
- **★判据**：用 `agent/status` 的 idle 去做"追加总结" ⇒ 抢占窗口里可能起新回合；用 `turn/end` 里去 append ⇒ 抛错或写错回合。
- **提升层**：工作流（事件选型决策）+ 工具（钩子对照）。触发词：turn boundary、turn-stopping before turn/end、pre-step、agent/status、agent.ctx.effect、runMaintenance。

## r1344B-3 · 没有事件就"把事件加进拥有状态的包"，不要从外部观察状态（来源：同上；逐串命中 `No event reports the transition you need: add the lifecycle event or API to the package that owns the state, and update its documentation, instead of observing that state from outside`）

- **★缺事件的正解是加事件，不是加轮询**：事件归**拥有该状态的包**所有——在那里发一次、在文档里写清楚，比在外部靠读状态猜准得多。
- **★这是"设计信号"的落地动作**：轮询是症状，根因是状态的所有者没把转换暴露出来；修症状（加 sleep、加 re-check）永远追不上窗口。
- **★判据**：外部包为了一个转换开始读 `seq`/`status` ⇒ 改的是错的仓；在插件里加 `setTimeout` 轮询来"观测"别人的状态 ⇒ 卸载后仍在观测。
- **★与 A 轮 r1344A-3 分工**：那条讲依赖图的连带卸载（服务消失），本条讲**状态转换要由拥有者发布事件**，重叠约 20%。
- **提升层**：可复用 Skill（事件归属原则）+ 工作流（改仓位置判定）。触发词：add lifecycle event、package that owns the state、observe from outside。

## r1344B-4 · 监听器的三个边界：只收本作用域、失败被遏制、不得向正在发布的会话追加（来源：同上；逐串命中 `The listener is an effect of the Agent context, so it receives only that Agent's Sessions, and disposal removes it` / `Session event listener failures are logged and contained` / `A session/event listener cannot append to the Session that is publishing the event; the append throws`）

- **★监听器自带作用域与回收**：注册在 Agent 上下文上 ⇒ 只收到这个 Agent 的 Session，卸载时随 effect 一起摘掉；不写"全局监听 + 自己判断是不是我的"。
- **★失败被记录并遏制**：会话事件监听器抛错不会掀翻发布方，日志里能看到——所以监听器里别指望"抛错能中断别人"。
- **★发布中的会话不可被监听器追加**：`session/event` 监听器对正在发布该事件的 Session 调 append 会抛错 ⇒ 这是**防同步递归**的硬闸，写"事件里再补一条消息"要先想清楚是否同一会话。
- **★判据**：监听器里做重活 + 抛错 ⇒ 静默丢一条日志，用户看不到功能没生效；在 `session/event` 里 append 同一会话 ⇒ 抛错被当"偶发失败"。
- **提升层**：工具（监听器边界）+ 工作流（防递归写法）。触发词：listener is an effect、failures contained、append throws、same session。

## r1344C-4 · 观察者与工具互不认识：靠注册表 + `tools/result` 连接，且事件在"结果物化"阶段发出、早于调用方拿到值（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/cordis-tutorial/07-into-the-harness.md`，SHA `f0c07b4741470f268ee628c9abfeb316a6f688e4`，2026-12-15 r1344C 经 GitHub MCP 实拉；逐串命中 `Neither of your plugins knows the other exists — the registry service and the event connect them` / `The logger fired first: tools/result is emitted as part of result materialization, before execute's promise resolves to the caller`）

- **★两个插件不必互相认识**：工具注册进 `tools` 服务、观察者监听 `tools/result`，连起来的是注册表与事件，不是 import 关系 ⇒ 审计/日志能力可以后加，不用改工具。
- **★时序是可依赖的**：`tools/result` 在结果物化阶段发出，**早于** `execute` 的 promise resolve 到调用方——"日志先于返回值"，所以审计不会漏在调用方刚拿到值的那一刻。
- **★判据**：在工具内部自己打日志 ⇒ 换个执行路径（直接调服务、批量调用）就漏；观察者假设"拿到值之后事件才来" ⇒ 时序断言写反。
- **★与 `wb-tool-governance` 分工**：那边讲观察者拿到的是深冻结快照、监听抛错被隔离（可改性）；本条讲**连接方式与发出时点**，重叠约 40%。
- **提升层**：工具（事件时点）+ 工作流（后加审计不改工具）。触发词：registry plus event、result materialization、logger before promise。

## r1344C-5 · 能力包自己也是消费者：`dsh-tools` 注入 `systemPrompt`，组合里必须把它的 provider 一起列上（来源：同上；逐串命中 `@deepseek-ai/dsh-tools injects the systemPrompt service because tools contribute schemas to the system prompt, so the composition lists its provider too` / `Without it, the tools plugin remains PENDING` / `inject: ['tools'] holds the plugin until the tool registry exists`）

- **★依赖是传递的，组合要逐层列**：你只看见"我要 `tools`"，但 `tools` 自己要 `systemPrompt`（工具把 schema 贡献进系统提示）——组合里少了后者，`tools` 就 PENDING，你的插件跟着静默。
- **★"我的 inject 满足了"不等于"能跑"**：传递依赖缺一个，链上整段停在 PENDING，报出来的现象仍然是"什么都没打印"。
- **★判据**：只列直接依赖 ⇒ 换一个能力包就多一段 PENDING；把 PENDING 当自己的 bug ⇒ 查了半天自己的 `apply`，其实缺的是下家的 provider。
- **★与 r1344B-1 / A-2 分工**：那两条讲"该不该轮询"与"硬依赖保证就绪"；本条讲**传递依赖必须在组合里显式列出**，重叠约 50%。
- **★提升层**：工具（依赖链排查）+ 工作流（组合清单逐层核对）。触发词：transitive dependency、tools injects systemPrompt、composition lists provider、PENDING by downstream。

## r1344C-6 · 只为类型拉一个包：`import type {}` 引入包级声明合并，零运行期代码（来源：同上；逐串命中 `The import type {} from '@deepseek-ai/dsh-tools' line pulls in the package's declaration merges so 'tools/result' and its payload are typed` / `the same move as chapter 4's stats.ts import, at package scale`）

- **★"类型接线"与"运行期接线"是两件事**：事件名与负载的类型来自**包级声明合并**，用 `import type {} from '<包>'`（导入空绑定）就能拉进来——编译期生效、运行期零代码。
- **★漏了它不会报错，只会失去类型**：`ctx.on('tools/result', ...)` 照样跑，回调参数退化成 `any` 附近的宽类型 ⇒ 负载字段写错名也没人挡。
- **★判据**：手写 `as SomePayload` 去补类型 ⇒ 声明合并没拉进来；为拿类型而真实 `import` 一个运行期包 ⇒ 白增一个依赖。
- **★与 r1344A-1 分工**：那条讲自有服务用 `declare module` 补 `Context` 类型；本条讲**消费别人的包级事件类型**（空导入拉声明合并），重叠约 35%。
- **★提升层**：工具（类型接线）+ 可复用 Skill（空导入拉声明合并）。触发词：import type empty binding、declaration merging at package scale、typed without runtime code。

## r1345A-1 · 重放型事件族的三条硬规矩：先定稳定业务 id、一个 id 一个 start、绝不给"最新未完成"挂更新（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/conversation.md`，SHA `d5ca5ff5d6934a5f39caa8230abe27b44464727f`，2026-12-15 r1345A 经 GitHub MCP 实拉全文；逐串命中 `Choose one stable business id before writing the Definition` / `Every event that contributes to the same Node must carry that id or derive it independently from its own payload; the client must never assign an update to “the latest unfinished” Context` / `Each (kind, id) may have at most one start event` / `A single-event business can use the event's stable identity, such as event.seq, as its Definition-local id` / `Use the producer-owned branded id type across the process boundary`）

- **★先想 id，再写结构**：凡要拼进同一个可视/可查节点的持久事件（start / 进度 / 结束），都必须自带同一个稳定业务 id，或能各自从负载独立推导出来。**客户端永远不能把一次更新挂到"最新那条没结束的"上下文**——按时间邻近归并只在单页、顺序、无缺页三条同时成立时才碰巧对。
- **★一个 `(kind, id)` 最多一个 start**：出现第二个 start 不是"覆盖"，是契约坏了；单事件业务（如一条消息）可直接借事件自身稳定标识（`event.seq`）当本地 id，不必另造。
- **★id 类型归生产者所有**：跨进程用品牌类型（`Branded<'ReviewId'>`）传，事件表合并（`SessionEventMap`）放在生产者的 type-only 导出里，客户端用空导入拉类型（接 r1344C-6）——客户端自增 id ⇒ 重放后 id 全变，同一节点被拆成好几条。
- **★判据**：更新靠"上一条没结束的那个"来配 ⇒ 一补页、一乱序就错位；id 由消费端生成 ⇒ 重连后历史对不上。
- **★提升层**：工具（事件契约设计）+ 工作流（可重放日志）。触发词：stable business id、latest unfinished、one start per kind-id、branded id。

## r1345A-2 · 只拿到 update 就不造状态：pending 等起点，checkpoint 兜底，禁止扫描无关事件反推（来源：同上；逐串命中 `Update-only evidence stays pending until its start is loaded` / `If the current history window contains only updates, the assembler keeps a pending Context and builds no State until an older page supplies the start` / `If the product must render before the start is loaded, a terminal or checkpoint event must carry enough whole fallback state for the Definition to build that result directly; do not recover it by scanning unrelated events` / `Each delta must carry the stable id and produce deterministic State when replayed in ascending log seq; it must not depend on live-only memory`）

- **★缺起点就等，不要启发式补**：当前窗口只有 update 时，保留 pending 上下文、**不出状态**，等更早一页把 start 送来再初始化——"先用邻近事件猜一个起点"会让同一段历史在不同翻页顺序下算出不同结果。
- **★必须首发可见就靠整值 checkpoint**：产品要求 start 未到就能渲染时，由终态事件或 checkpoint 携带足够的整值兜底状态，Definition 直接拿来构建；**禁止靠扫描无关事件反推**。
- **★每条 delta 必须可重放**：带稳定 id、按升序 `log seq` 重放能得出同一状态、不得依赖只在运行期存在的内存——把"当前进程里记得的东西"混进 delta，换页或重连后结果就漂移。
- **★判据**：重放一遍窗口与"边收边算"结果不同 ⇒ delta 里混了 live-only 状态；为了先出画面去读隔壁事件 ⇒ 不可复现。
- **★提升层**：工作流（分页 + 事件流的折叠纪律）+ 可复用 Skill（可重放增量三条件）。触发词：pending context、update-only tail、checkpoint fallback、deterministic replay。

## r1345A-3 · 追加一条事件的成本必须是 O(注册数)：前驱用 `reader.previous(kind)`，禁遍历窗口/上下文/节点（来源：同上；逐串命中 `call reader.previous<State>(kind) there instead of accepting a Context collection or scanning events` / `do not traverse the complete event window, every Context, context.matches, or the rendered Node collection on the normal append path` / `With D registered Definitions, one incoming scalar event or packed run performs D current-input matches and constant-time Context-key lookup after a match` / `If an older prepend later supplies a nearer predecessor, closes a previously unknown window gap, or revises the predecessor State, it reruns the dependent Context from start and replays its updates in ascending seq` / `Do not retain readers in State`）

- **★正常追加 = D 次 match + O(1) 键查**（D=已注册 Definition 数）：Definition 代码不许在追加路径遍历完整事件窗口、全部上下文、`context.matches`、已渲染节点集合——"每条事件扫一遍历史"就是事件越多越慢、且正确性偷偷依赖遍历顺序。
- **★要"之前那一条的状态"用 `reader.previous(kind)`**：汇编器会记下这条依赖；更早一页补上更近的前驱、合上窗口缺口、或修正前驱状态时，从 start 重跑该上下文并按 `seq` 升序重放更新。reader 不可存进 State（它只在 start 那一刻有效）。
- **★三种存放各归其位**：累积事实 → State；同 Turn/Step 共享 → Location data；索引型前驱依赖 → `reader.previous`。混用任何一个，O(D) 立刻退化成 O(N)。
- **★判据**：一个 tick 内遍历所有上下文找"最近一条" ⇒ 事件越多越慢；把前驱 State 拷一份进自己的 State ⇒ 前驱被修正时自己永远过期。
- **★提升层**：工具（性能纪律）+ 工作流（依赖查询三选一）。触发词：append path、O(registered definitions)、reader.previous、predecessor dependency。

## r1345A-4 · 增量失败要降级成"整窗重建 + rebuilt 标记"，且下一次 flush 还能自愈（来源：同上；逐串命中 `Replay the complete loaded window into new Contexts, replace every active view, and throw ConversationUpdateError with rebuilt: true` / `if the rebuild or replacement also fails, throw rebuilt: false and retry it on the next flush` / `Every Context replays as on replace. A Definition that fails on every incremental update makes each publication replay the whole window` / `Immediate publications report the error through the event-feed subscriber log; animation-frame publications report it from the frame callback`）

- **★增量挂掉不是"报个错继续"**：一次增量 flush 失败时，把已加载窗口整体重放进新上下文、替换所有活动视图，并抛出**带 `rebuilt: true` 的错误**——下游一看标记就知道"现在屏幕上是重建结果，不是增量结果"，不用猜。
- **★重建本身再失败 ⇒ `rebuilt: false` + 下一次 flush 重试**：不清空已经能显示的内容、也不把一次失败升格成致命错误；自愈路径存在，就别用手动重启去替代它。
- **★每次都失败的 Definition 是"慢"的放大器**：它会让**每一次发布**都重算整窗——这是 bug 的放大，不是性能参数问题。
- **★判据**：吞掉增量异常继续跑 ⇒ 视图停在半旧半新；把 `rebuilt:false` 当终态退出 ⇒ 本来下一拍能自愈。错误按发布方式分路上报：立即发布进订阅日志、帧发布从帧回调出。
- **★提升层**：工作流（降级路径设计）+ 工具（错误标记语义）。触发词：incremental flush failure、rebuilt marker、replay whole window、retry next flush。

## r1347C-1 · 补跑要有"窗口"而不是只有"开/关"：窗口=半个周期夹在 120s–2h，`0` 是真实值不是未设（来源：GitHub `NousResearch/hermes-agent`·`cron/AGENTS.md`，SHA `295159e9c902eef43ec83adcef396df0b410c77b`，2026-12-15 r1347C 经 GitHub MCP 实拉全文；逐串命中 `Catch-up window = half the period, clamped to 120s–2h, or the job's grace_minutes when set (0 = never catch up — a real value, never "unset": 0 == False)` / `120s grace for missed one-shots`；全库 `grace_minutes` 0、`补跑` 19（均为"停机漏触发不补跑"定性描述，无窗口公式与 0 语义））

- **★"漏了要不要补"是有量纲的问题**：默认窗口=周期一半并夹在 120s–2h 之间——太短等于不补，太长会把一次长停机后的全部历史时刻一起引爆；一次性任务给 120s 宽限（只在"刚过点"才补）。
- **★`0` 要走"真实值"路径**：0 表示"绝不补跑"，绝不是"没设置、用默认"。`0 == False` 的语言陷阱把显式关掉读成未配置，结果是要么突然开始补、要么永远不补——配置解析里凡是"0/空串/False"能表达语义的地方都要显式区分三态（未设 / 显式关 / 显式值）。
- **★补跑与去重必须同源**：补跑窗口只决定"要不要补这一次"，执行账本的"计划时刻"负责"不许补第二次"；两处分开判就会出现重复执行。
- **判据**：定时任务"一次没跑/一次跑两遍" ⇒ 先看窗口有没有量纲、0 有没有被当成未设。

## r1348A-1 · 蓝图=普通技能+日程声明：安装只登记"建议"，调度永远靠显式接受（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/creating-skills.md`，SHA `527b18d6493910773f6ed4d9345f0997522bdda0`，2026-12-15 r1348A 经 GitHub MCP 实拉全文；逐串命中 `blueprint is an ordinary skill that additionally declares a schedule` / `Hermes registers it as a suggested cron job rather than scheduling` / `installing never silently creates a recurring job` / `Dismissed suggestions latch by a stable key so the same proposal is never re-offered` / `The pending list is capped so it never becomes a nag wall`；全库 `blueprint` 9 处均为 Make 场景/视频流程，`建议队列` 1 处无关，`suggested cron` 0）

- **★"可分享的自动化"不必是新对象类型**：给普通技能 frontmatter 加 `blueprint:`（`schedule` / `deliver` / `prompt` / `no_agent`），它同时就是可运行自动化；搜索、安装、安全扫描、provenance、发布全部沿用既有技能管道，**不新增存储/传输层**。
- **★安装只登记"建议"，调度永远是显式接受**：装带日程的技能**不会静默排程**，只进 `/suggestions` 待办；接受时才调用与定时工具同一个建单接口（**没有第二套调度引擎**）。
- **★驳回要按稳定键 latch、待办要有上限**：同一提案永不再推销；列表封顶防止变成"催促墙"。
- **★建议来源统一到一个入口**：精选起步（catalog）/ 装来的技能（blueprint）/ 后台发现重复需求（usage）/ 连账号后的明显自动化（integration），用户只需学一个命令。
- **判据**：能力包"自带日程"时，先问它有没有把 schedule 变成默认执行；出现"日程表里一堆我没批准的任务"⇒ 缺的是建议队列而不是排程能力。**提升层**：工作流（自动化装配）/ 可复用 Skill（blueprint 形态）。触发词：blueprint、suggested cron job、/suggestions、accept N、dismiss latch、pending list capped、安装即排程。

## r1349B-1 · 观察者契约只「报告发生了什么」，行为改写钩子只算兼容、不算可观测（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/observer-hooks.md`，SHA `9cf5f8885903349f2c7e38d97c2063e159eb28af`，2026-12-15 r1349B 经 GitHub MCP 实拉全文；逐串命中 `read-only telemetry contract` / `should report what happened; they should not replace provider requests, tool arguments, or execution callbacks` / `Behavior-changing request or execution wrappers are outside this observer contract` / `Most observer hook return values are ignored` / `Telemetry plugins should treat these behavior-affecting returns as optional compatibility features, not as observability requirements` / `Additive fields remain backward-compatible`）

- **★读侧遥测与写侧拦截要分成两套契约**：观察者钩子只暴露生命周期事件、关联 ID、脱敏载荷、耗时、状态、错误字段，**不许替换 provider 请求、工具参数或执行回调**；会改行为的包装不属于观察者契约。
- **★返回值语义要按钩子分开写死**：多数观察钩子的返回值**被忽略**；只有老的行为钩子例外——`pre_llm_call` 可注入临时上下文（`{"context": ...}`）或在推理前结束回合（`{"action":"block"}`，消息变回复、prompt 存为 withheld 占位），`pre_tool_call` 可 block 或 modify args，`transform_tool_result` / `transform_llm_output` 可换结果与最终文本。遥测插件要**把这些当兼容特性，不能当可观测性前提**。
- **★回调 fail-open**：回调抛异常只记 warning，主循环继续；`pre_llm_call` 抛异常/超时是"跳过"而不是"阻塞"。
- **★载荷只做加法**：回调一律收 `**kwargs`，新字段按增量加，老插件不必改签名；每个载荷注入 `telemetry_schema_version`。
- **判据**：想在遥测插件里"顺手改一下请求"⇒ 边界放错了，改行为必须走专用 gate，且要能被审批与审计看见。**提升层**：工具（遥测契约）／工作流（拦截与观察分线）。触发词：observer hooks、只读遥测、返回值被忽略、fail-open、schema 版本、行为包装越界。
## r1349B-2 · 生命周期作用域三分：session_end 是「跑一次」的结束，不是身份销毁；绕过收尾也要补发一次（来源：同上 `observer-hooks.md` 实拉；逐串命中 `on_session_end is turn/run scoped` / `It is not necessarily the final lifetime boundary for a chat identity` / `Use on_session_finalize and on_session_reset for lifecycle cleanup that must happen once per session identity` / `Once pre_llm_call has been dispatched, on_session_end is delivered once even if an early return ... bypasses normal finalization` / `These fallback notifications preserve the start event's session_id, task_id, and turn_id` / `Process termination cannot guarantee delivery`）

- **★三档作用域不能混用**：`session`（身份）／`run_conversation`（一次跑）／`turn`（一次用户回合）／`api attempt`（一次供应商请求）各自有边界事件；`on_session_end` 属"跑"这一档，**每个身份只做一次的清理必须挂在 finalize / reset 上**，挂错就会在每个回合重复清理、把还活着的身份拆掉。
- **★"一定会发一次结束"靠兜底而不是靠正常路径**：`pre_llm_call` 派发之后，即便早返回（含原生 Codex 运行时）或异常跳过了正常收尾，也要**补发一次 `on_session_end`**，并沿用 start 事件的 `session_id` / `task_id` / `turn_id`；`pre_llm_call` 之前的退出、以及"禁用持久化的内部 fork"，不造合成的回合结束事件；**进程被杀不保证送达**。
- **★配对字段要能自证**：结束事件带 `completed` / `interrupted` / `reason` / `turn_exit_reason`（无具体结果原因时取 `early_return` / `exception` / `interrupted`），reset 事件带 `old_session_id` / `new_session_id`。
- **判据**：遥测里"每回合都触发一次会话清理"或"崩溃后没有结束事件"⇒ 先查作用域档位与兜底路径，而不是加日志。**提升层**：工具（生命周期事件）／工作流（收尾保证）。触发词：run scoped、identity 边界、finalize/reset、兜底补发、turn_exit_reason、进程终止不保证。

## r1349C-4 · 四类"状态型工具"越过注册表由 agent 执行器拦截，返回合成结果（来源：同上 `agent-loop.md` 实拉；逐串命中 `Some tools are intercepted by agent/tool_executor.py ... before reaching handle_function_call()` / `todo` / `memory` / `session_search` / `delegate_task` / `These tools modify agent state directly and return synthetic tool results without going through the registry`）

- **★四件工具在"到达通用处理器之前"就被拦下**：`todo`（读写 agent 本地任务态）、`memory`（带字数上限写持久记忆文件）、`session_search`（查 agent 自己的会话库）、`delegate_task`（起隔离子上下文）。它们**直接改 agent 状态**，所以返回的是**合成工具结果**，不走注册表 handler。
- **★为什么必须拦在注册表之前**：这些能力依赖"我是哪个 agent"（本地状态、自己的会话库、自己的记忆文件、自己的委派额度）；走通用 handler 就变成"谁都能调、调谁都不知道"，权限与作用域同时失守。
- **★合成结果也要守消息协议**：仍然是标准 `{"role":"tool","content":...}` 追加进历史，模型侧看到的与真实工具无差别。
- **判据**：凡是"读写本 agent 私有状态"的能力，**先问它该不该进注册表**——进了就等于把它降级成公共工具。**提升层**：工具（执行器分层）／工作流（私有状态工具的作用域）。触发词：agent-level tools、越过注册表、合成结果、私有状态工具、todo/memory/session_search/delegate_task。

## r1350B-1 · 改写型中间件跑在审批之前：被护栏与审批评估的，正是改写后的那条值（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/middleware.md`，SHA `b4d4174acafaa82741c19791eed57c2b3466a2a4`，2026-12-15 r1350B 经 GitHub MCP 实拉全文；逐串命中 `Rewrite tool arguments before guardrails, approval checks, hooks, and tool execution see them` / `Tool request middleware runs before approval checks. Use it carefully: a rewritten path, command, or URL is the value downstream policy will evaluate` / `If it mutates file paths, commands, URLs, or arguments, the mutated values are what guardrails and approvals evaluate`）

- **★改写与审批的先后决定"谁在评什么"**：工具参数改写发生在可用性检查、观察者指令、护栏、审批**之前**——所以审批弹窗里看到的是改写后的路径/命令/URL，不是模型原始给的那条。
- **★这既是能力也是通道**：一个"规范化 workdir / 补默认目录"的改写器可以帮审批少问几次；同一位置也能把危险命令改写成看起来无害的形状——**改写器属于策略面，改的是审批对象本身**。
- **反过来的推论：审批记录必须能追到"改写前"**，否则事后审计只看到被改过的那条，无从判断模型原本要做什么（与 B-2 的 trace 字段配套）。
- **判据**：审批里看到的命令与实际执行的命令不是同一条 ⇒ 中间件在偷偷改参数；"为什么这条没被拦" ⇒ 先查改写器有没有在审批前把值换掉。**提升层**：工具（策略面次序）／工作流（审批取证链）。触发词：rewrite before approval、effective args、mutated values evaluated。

## r1350B-2 · 行为改写要留"谁改的、改成什么、为什么"三字段，并挂到后续观察者载荷上（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/middleware.md`，SHA `b4d4174acafaa82741c19791eed57c2b3466a2a4`，2026-12-15 r1350B 经 GitHub MCP 实拉全文；逐串命中 `return {"request": updated_request, "source": "my-plugin", "reason": "selected fallback model"}` / `Hermes stores those trace entries in later observer hook payloads as middleware_trace` / `Request middleware should return complete replacement payloads, not partial patches`）

- **★改写必须可归因**：每次请求改写除了返回替换后的载荷，还要带 `source`（哪个插件）与 `reason`（为什么改）；运行时把这些条目收进后续观察者载荷的 `middleware_trace` 里——**行为变了但没人知道是谁改的，等于失去可审计性**。
- **★返回的是"整份替换"不是"补丁片段"**：载荷当完整对象处理，只给差异部分会被当成整份覆盖掉其余字段（完整契约见 r1350B-5）。
- **★与 r1349B-1 观察者只读分工**：那条管"只读遥测不动行为"，本条管"动了行为之后怎么留痕"，两条必须成对用——只有观察者没有 trace 字段，改动无从归因。
- **判据**：线上表现与预期模型/路径不一致，却查不到任何"谁改的"记录 ⇒ 改写器缺 trace。**提升层**：工具（可审计改写）／工作流（变更取证）。触发词：middleware_trace、source reason、trace entries、complete replacement payload。

## r1352A-5 · 压缩遥测要无内容可审计：只报决策字段，绝不带正文／摘要／错误原文（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/context-compression-and-caching.md`，SHA `a338d3e786870e261693cf81d7c2d7c21f43a4c6`，2026-12-15 经 GitHub MCP 实拉全文）

- **★一条 INFO 行，字段全在决策面**：`trigger_source`（manual／idle／turn_start_threshold／engine_preflight／pre_api／post_tool／gateway_hygiene／overflow）、`commit_status`（committed／aborted／failed／skipped／blocked）、`method`（llm_summary／aux_fallback_main／deterministic_fallback／provider／none）、`messages_before/after`、`tokens_reclaimed`、`token_count_method`，外加 `attempt_id`／`session_id`。
- **★被守卫拒绝也要留痕并点名守卫**：`blocked:cooldown`／`blocked:structural_backoff`／`blocked:ineffective`——只有"没压"这一条，无法区分"不需要压"与"被挡下"。
- **★未提交／已回滚的尝试不得带 after 数字**：没进 transcript 的候选就没有 `messages_after`／`tokens_after`／`items_dropped`；提前退出记 `method: none` 且不带 token 数——绝不复用上一次尝试的数字。
- **判据**：问"这轮为什么没压缩"却查不到触发源或守卫名 ⇒ 遥测缺字段；日志里出现摘要正文 ⇒ 违反无内容审计。**提升层**：工具（遥测契约）／工作流（压缩排障）。

## r1352B-5 · 上报体是最小契约：接收方只能调间隔与等待，响应体永不读取（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/gateway-monitoring.md`，SHA `05cd1fd67be3707ef810895243d8906ce02080ab`，2026-12-15 经 GitHub MCP 实拉全文）

- **★字段集是固定且可枚举的**：版本/kind/序号/启动 id、网关运行态与状态码、各平台 `state` 与可选 `error_code`、内存与磁盘压力档位；**不含** install id、会话数、消息、提示、配置、错误原文、路径、commit。
- **★接收方只有两个旋钮**：`Report-Interval`（正整秒，60–600 夹取）与 `Retry-After`（≤10 分钟等待）；**响应 body 永不读取**，所以接收方无法借上报反向操纵网关。
- **★凭据只走启动环境**：URL 的 `t` 参数带凭据，进程内换成 `Authorization: Bearer` 并从 URL 去掉；URL 与凭据永不进日志、不传给子进程（终端工具、agent/delivery worker），`config.yaml` 与 `.env` 里写也不生效。
- **★收尾要有"尾报 + 静默窗"**：停服前发一条 `draining` 尾报（3 秒硬超时、不重试、不阻塞退出）；`goodbye` 之后 60 秒内不再发 beat，防止迟到心跳把"已下线"打脸；暂停未被接受或时钟跳变则立刻补下一次。
- **判据**：上报里出现会话/提示/错误原文 ⇒ 违反最小契约；接收方改 body 就能让网关改行为 ⇒ 反向控制面泄漏。**提升层**：工具（上报契约）／工作流（可观测性接入）。

## r1358B-3 · OpenClaw HTTP 入口：首个匹配独占 / 204 不建回执 / 同键串行 / token 不等于身份（来源：https://docs.openclaw.ai/gateway/config-hooks，2026-12-15 r1358B 实拉原文）
逐串命中：`Custom mappings run in array order before presets` / `The first match owns the request, including a transform that returns null; later mappings are not tried` / `when no actions remain the response is 204, before any run, task, execution identity, or audit receipt is created` / `Requests sharing a normalized logical key are serialized through completion` / `A fixed defaultSessionKey therefore orders those requests but can make a later single request hit the admission timeout` / `Hook tokens grant ingress access, not an authenticated sender identity` / `treat payload content as untrusted data and restrict the target agent's tools and workspace separately`

- **首个匹配独占**：mappings 数组序先于 presets，首个命中即拥有请求（transform 返回 null 也算命中并跳过），后续不再尝试 ⇒ 规则要"最具体在前"。
- **204 = 合规地没做**：所有动作被跳过时直接 204，此时未创建 run/task/执行身份/审计回执。
- **同逻辑键串行到完成**：固定 `defaultSessionKey` 能保证顺序，但会让后来的单请求撞准入超时。
- **token 只授予入口访问权**：不是已认证发送者身份；载荷按不可信处理，目标 agent 的工具与工作区另行收窄。
- 判重说明：`first match owns` / `reuseAdmissionFactsForFreshClaims` 等串全库零命中；库内 hooks 条目只记过优先级与权限分级，本节为增量。

## r1400A-2 · 事件订阅的回放上限：null/truncated 两态、游标只作水位线、对账优于补偿（来源：docs.openclaw.ai `automation/mcp-events.md`，11,328 B，2026-12-17 r1400A 实拉；逐串命中 `does not guarantee end-to-end exactly-once effects or that every upstream event arrives` / `Servers can exhaust their retry budget` / `Event delivery can be out of order` / `A null cursor means the source offers no replay` / `truncated: true means requested history is no longer available` / `Cursors are opaque watermarks, not values to sort or compare numerically` / `The draft permits a watermark to pass events abandoned by the server` / `reconcile against authoritative source state and make write actions idempotent` / `A durable local queue protects accepted events; it cannot recover changes the source never delivered and no longer retains`）

- **★订阅不等于保证**：端到端“恰好一次”与“每个上游事件都到达”两条都不承诺——服务端可能耗尽重试预算，投递可以乱序。
- **★回放能力要读成两态而不是“有没有”**：`cursor = null` ⇒ 源根本不提供回放；`truncated: true` ⇒ 你要的那段历史已经不存在。
- **★游标是“不透明水位线”，不是可排序比较的数**；规范还允许水位线**跳过被服务端放弃的事件**——拿它当事件计数会算错。
- **★关键流程的正确姿势是“对账 + 幂等”**：与权威源状态比对，写动作做成可重复执行；本地持久队列只保护“已接受”的事件，**救不回源从未交付、且已不再保留的变更**。
- **判据**：靠本地队列“补齐”缺失事件 ⇒ 补的是自己的接受记录，不是上游事实；把游标转成整数比先后 ⇒ 乱序与跳过都会误判。**提升层**：工作流（订阅接入的可靠性边界）／可复用 Skill（接入 checklist：两态、乱序、对账口径、写幂等）。触发词：null cursor、truncated、opaque watermark、out of order、reconcile、exactly-once 不保证。

## r1409B-2 · 回调可信边界的四条（EI · 2026-12-17 实拉 docs.openclaw.ai `automation/mcp-events.md` 11,616 B）

- **★签名只证来源，不证内容可信**：原文 `signatures do not make payload text trusted`。验签通过只说明"这封信确实是那家发的"，信里的字仍然是陌生人写的，不能当指令执行。签名与提示注入是两条正交防线，互相不能替代。
- **★验签必须对原始请求字节算**：先解析再重序列化（`JSON.parse` → `JSON.stringify`）会改掉空白、转义、数字精度，HMAC 时对时错。正确姿势：拿 raw body 直接验。
- **★去重键用事件 id，作用域限"源绑定"**：`deduplicates on eventId`，同一 id 在不同源之间不互相抑制；做成全局去重集合会吞掉另一来源的合法事件。
- **★`null` 游标 = 该源不支持重放**：此时"漏了靠重放补齐"不成立，只能本地持久化已处理位 + 与权威源对账。且游标是不透明水位线，可能乱序、也可能跳过已放弃事件，不能当整数比较先后（承 r1400A-2，本条补"无重放源"的处置）。
- **★三种重放失败要分开报**：无重放能力 / 重放被截断 / 重放乱序。合成一句"同步失败"会让排障方向全错。
- **判断三问**：这条事件凭什么可信（来源）？处理过没有（id + 作用域）？漏了能不能补（游标语义）？三问答不全 = 回调没接对。
- **提升层**：工作流（事件接入可靠性）／可复用 Skill（回调接入三问清单）。触发词：signature、raw body、eventId、source binding、null cursor、replay truncated。
- **判重**：`signatures do not` 全库 1 次、`exact request body` 0 次、`deduplicates on` 0 次，判为真独有；与 r1400A-2（游标两态/对账优于补偿）互补：那条讲**游标语义**，本条讲**信任边界与验签实现**。

## r1494B-1 · 用户中途插话不要取消重来：排进队列，在三个安全注入点并进去；tool_use 与 tool_result 之间绝不能插话（来源：GitHub `1jehuang/jcode` `docs/SOFT_INTERRUPT.md`，SHA `e510eb99b904`，2026-12-21 r1494B 经 GitHub MCP 实拉全文 11,322B；逐串命中 `Instead of the disruptive cancel-and-restart flow, messages are queued and naturally incorporated at safe points` / `we can only inject when not actively streaming from the model provider` / `every tool_use block must be immediately followed by its corresponding tool_result block` / `Must add stub tool_results first` / `[Skipped: user interrupted]` / `Combine into single message`）

- **★取消重来的代价是四份**：丢掉已做的一半、等取消完成的延迟、下一次 API 调用重发全文、体验断裂。改成队列后这四项全没了。
- **★三个安全点，选最保守的默认**：B＝本轮无工具调用、文本刚结束；C＝工具循环中间（急停用，必须先把被跳过的调用补上 `[Skipped: user interrupted]` 的 tool_result）；D＝所有工具跑完、下次请求前（**默认用这个**）。
- **★硬约束**：`tool_use` 后必须紧跟对应 `tool_result`，中间不能插用户文本——插话前要先把配对补齐，否则接口直接报错。
- **★多条插话合并成一条**（`\n\n` 连接）；流式出错时先清空插话队列再报错，不带着半截指令重试。
- **自用判据**：用户在我执行中途补了一句，默认不当"新任务重开"，而是记进队列、等当前工具批次落地后并入；只有用户明确说"停下/别继续"才走急停。
- **提升层**：工作流（中断处理）/ 工具（队列与注入点）。触发词：中途插话、软中断、注入点、tool_use 配对、跳过补齐、合并插话、取消重来。

## r1503C-2 · 两个自动化身份在同一会话里必须设"配对级"限流闸，闸在入站派发前而不是生成后（来源：OpenClaw《Bot loop protection》`https://docs.openclaw.ai/channels/bot-loop-protection`（6,992 字符，2026-12-21 r1503-C 实拉）；逐串命中 `Pair loop protection bounds rapid exchanges between two bot identities` / `a sliding-window rate guard` / `Core tracks the participant pair in both directions (A to B and B to A count as the same pair)` / `maxEventsPerWindow` 20 / `windowSeconds` 60 / `cooldownSeconds` 60 / `The guard does not affect human-authored messages, single-bot deployments, self-message filtering, or bot replies that stay under the budget` / `Bot messages can remain visible as conversation context independently of turn admission`；全库 `配对级` 0 · `互喷` 1 处为反例描述）

- **★自激是结构问题，不是礼貌问题**：两个机器人/两个自动化身份互相回话，只要彼此都把对方的消息当新输入，就会无限对答；写"别回太快"这类叮嘱无效。→ 判据：**凡是同一会话里存在 ≥2 个会自动回复的身份，就必须有闸**。
- **★闸的键是无序配对（A→B 与 B→A 算同一对）**，指标是滑动窗口内的事件数：默认 20 条 / 60 秒，超预算后该对进入 60 秒冷却。→ 判据：按发送方或按会话计数都会漏——真正自激的是"这一对"。
- **★闸放在入站派发前，只掐"超预算的那一对"**：人发的消息、只有一个机器人的部署、自己发的消息、预算内的正常回话一概不动。→ 判据：闸太宽会把正常的人机协作一起掐死，最后只能整体关掉。
- **★抑制的是"这一轮的准入"，不是消息本身**：被抑制的消息仍可作为会话上下文可见。→ 判据：删消息会让审计断链，看不出曾经发生过互喷。**提升层**：工作流（多自动化身份共处一室的准入闸）/ 工具（配对窗口与冷却参数）。触发词：pair loop、互喷、滑动窗口、冷却、入站闸、按对计数。

## r1504C-1 · 钩子三契约：上下文是观测快照、消息必须在 promise 落定前入列、"没回复"有四种成因（来源：docs.openclaw.ai `/automation/hooks/writing-hooks`（7,237 字符，2026-12-21 r1504C 实拉）；逐串命中 `Treat context as an observation, not a live state-editing API. Fields vary by producer, and cfg is not present on every event` / `Append messages before the handler's promise settles; detached work that pushes later can miss the producer's delivery step` / `A missing recipient, unsupported route, send policy, or delivery failure can prevent a reply` / `Discovery checks, in order, handler.ts, handler.js, index.ts, then index.js, using the first file it finds`）

- **★事件上下文只读**：`context` 是观测快照，不是可写状态 API；字段随生产者变，`cfg` 这类字段并非每个事件都有。→ 判据：**在 handler 里改 context 期望影响后续流程 = 设计错**，要改状态得走状态接口。
- **★要发的消息必须在 handler 的 promise 落定前 push**：脱离的异步任务晚一步 push，会错过生产者那一步投递（原文 `detached work that pushes later can miss the producer's delivery step`）。→ 判据：**"先 return 再异步补发"在这种投递模型里=丢消息**，不是延迟送达。
- **★"没回复"至少有四种成因**：缺收件人、路由不支持、发送策略不允许、投递失败。→ 判据：排障顺序按这四问走，别一上来就归因"事件没触发"；日志里要能区分这四种，否则每次都要重跑一遍。
- **★发现顺序是契约的一部分**：`handler.ts → handler.js → index.ts → index.js`，取第一个命中的。→ 判据：同名双实现并存时，实际跑的那份可能不是你以为的那份；改完要确认命中路径。
- **判重**：库内 `detached` 一处讲"脱离 effect 的轮询循环无主"，`落定` 讲异步收尾，均非投递时序；本条给上下文只读、入列时序、四因排障、发现顺序四条契约，重叠 <30%。
- **提升层**：工具（钩子契约与投递时序）/ 工作流（排障顺序）。触发词：hook contract、observation not state API、before promise settles、detached push、delivery failure、discovery order。

## r1505B-1 · 定时任务的四条边界：在网关里跑不在模型里跑、取消/改配/重启各自只影响一段、错过槽位按"运行是否成功"决定补不补（来源：docs.openclaw.ai `/automation/cron-jobs/how-it-works`（9,707 字符，2026-12-21 r1505B 实拉）；逐串命中 `Automations run inside the Gateway process, not inside the model. The Gateway must be running for schedules to fire` / `A job targeting session:<key> waits for that conversation to be idle before it starts. While waiting it holds no run slot or condition check` / `A started run finishes under the configuration it started with; reloads apply to the next run` / `A restart before the turn starts records one interrupted failure and does not replay the reminder` / `An automation whose owner no longer exists does not run` / `Cron slots that pass during a successful or skipped scheduled run are not replayed at restart; slots missed after it finishes can catch up` / `Up to eight jobs run at once ... Condition checks do not use these slots` / `retries after 30 seconds, doubling up to five minutes ... The wait survives restarts`）

- **★调度属于运行时，不属于模型**：任务跑在网关进程里，网关不在就根本不触发；模型只是被叫来执行那一次。→ 判据：别把"提醒没响"归因于模型，先看进程与调度状态。
- **★三类变更各管一段**：已开跑的任务用它启动时的配置跑完，重载只对下一次生效；开跑前重启 → 记一次"被打断的失败"，**不重放**这条提醒；发起人权限按**当前**权限算，发起人不存在则任务不跑。
- **★错过槽位看那次运行为何结束**：运行成功或被跳过期间错过的槽位，重启后**不补**；运行结束之后才错过的槽位**可以补**。→ 判据：补跑规则按"运行结局"分叉，不按"时间差"补。
- **★排队不占额度**：目标会话未空闲时任务等待且不占运行位，条件检查也不占位；并发上限是硬位，超了就等而不挤。
- **★延迟重试有上限且跨重启存活**：延后执行保留原发生时刻，30 秒起倍增至 5 分钟，状态里记原因与下次重试，跨重启保留；超过阈次要有告警。
- **判重**：库内 `错过` 多为内容遗漏，`补跑` 讲批量重跑，`定时任务` 多为工具用法；本条四条边界重叠 <30%。
- **提升层**：工具（调度语义）/ 工作流（排障顺序：进程→配置生效点→权限→槽位）。触发词：runs in gateway、idle wait no slot、config at start、reload next run、no replay、owner gone no run、success vs skipped slots、30s doubling、survives restart。


## r1507C-1 · 钩子订阅键的语义边界：家族订阅会双触发、压缩事件不是家族、未知键能注册但永不触发（来源：docs.openclaw.ai `automation/hooks/event-types`，10,883 字符，2026-12-21 r1507C 实拉；逐串命中 `Subscribe to an exact key below or a bare family` / `Do not subscribe the same handler to both \`command\` and \`command:new\` unless you want it called twice for a new command` / `\`session:compact\` is not a family or a wildcard; subscribe to the two exact compaction keys` / `Unknown subscriptions such as \`command:nwe\` are still registered, but the loader warns and \`hooks info\` reports them. Core does not emit them` / `A custom key only fires if custom code explicitly emits it; declaring it in metadata does not create a trigger` / `These are observation points, not a complete transport audit or a way to block message processing` / `\`preprocessed\` means that phase was passed, not that every attachment or link was successfully understood` / `A timeout does not cancel the handler`；全库 `command:new` 0 · `session:compact` 0 · `订阅键` 0）

- **★家族订阅与精确订阅会叠成"同一事件跑两遍"**：订 `command` 会收到该家族全部动作，再订 `command:new` 就对同一次新会话触发两次。→ 判据：**一个 handler 只选一层粒度**（要么家族、要么精确键）；怀疑"钩子跑两次"先看订阅清单有没有父子重复。
- **★"看起来该被家族覆盖"的键常常不覆盖**：`session:compact` 既不是家族也不是通配符，必须分别订 `session:compact:before` / `:after`。→ 判据：**订阅名写错不会报错，只会永不触发**；加钩子后第一件事是确认它真被调用过一次。
- **★拼错的键照样"注册成功"**：未知键仍被登记，只在发现时告警、由 `hooks info` 显示，核心永不 emit；自定义键只有代码显式 emit 才触发，**在元数据里声明不产生触发器**。→ 判据：**"注册成功"不等于"会被触发"**；把"没反应"当"没装上"是常见误判。
- **★这些事件是观察点，不是审计面，也不是阻断面**：被抑制/重复的入站派发、没有 session key 的路径根本不产生事件；快速原生命令路径会跳过预处理事件；`preprocessed` 只表示该阶段过了，不代表每个附件/链接都解析成功；压缩在 before 之后仍可能失败，重试会让 before 再次发出。→ 判据：**别拿钩子当"完整传输审计"或"拦截点"**，需要拦截要走工具权限层。
- **★有界等待只限"等多久"，不取消 handler**：关闭类事件初次等待有上限以便独立清理继续，但**超时不取消 handler**；关停前核心仍会 join 实际完成——一个永不结束的 handler 能让进程内关停卡住。→ 判据：关停期钩子里别做无上限阻塞；要么自己带超时，要么别放进关停路径。
- **与既有"钩子等待语义（awaited/异步/有界）"分工**：那条管**怎么等**，本条管**订哪个键、以及哪些事件根本不存在**，重叠约 25%。→ **提升层**：工具（钩子订阅与调试）／工作流（事件接入的可观测性预期）。触发词：command:new、session:compact:before、bare family、hooks info、unknown subscription、observation point、timeout does not cancel。

## r1508B-3 · 取消请求不等于取消完成：槽释放不等于旧写者结清，四个身份不可互相替代（来源：docs.openclaw.ai `concepts/session-controller.md`，29,739 字符，2026-12-21 r1508B 实拉；逐串命中 `Requesting cancellation is not cancellation completion` / `releasing the scheduling slot is not proof that every old writer has settled` / `Never rediscover a successor by session key when an earlier operation finishes` / `old callbacks can outlive reset, permission changes, or replacement` / `An ambiguous key-only query never chooses one arbitrarily` / `Do not replace all queries with one interchangeable Boolean` / `A failed or cancelled run reports its outcome to its caller. That outcome alone does not fail source settlement` / `Accepted durable user-input rows retain custody independently of the process-local mailbox; execution still needs fresh admission`；全库 `custody` 0 · `fresh admission` 0）

- **★四层身份必须分开记账**：逻辑会话键、存储实例（incarnation）、回复操作、后端尝试是四个不同身份——重置换存储实例、重试换后端但**不产生新的用户轮**、别名可指向同一存储实例。→ 判据：拿"会话键"去仲裁所有事必然串账；按操作/尝试的**捕获句柄**做延迟取消、插话与完成。
- **★别在旧操作结束时按会话键去找"继任者"**：这是并发下最典型的错——旧回调可能活过重置、权限变更或实例替换，所以**代际检查**即使没有重启也必须做。→ 判据：任何"完成回调"都要带被捕获的操作身份与代际，靠键重查等于把结果写到别人的会话里。
- **★取消/槽位/结算三件事不同步**：请求取消只是请求；**释放调度槽不证明所有旧写者已结清**；用户 Stop 在持久化、命令钩子、必须的命令与 MCP 清理、排队输入取消通知、子进程清理之后才确认，但**不等**原始准备或活跃生产者返回——控制器继续持有该工作并把下一轮挡在门外直到它真正排空。→ 判据：报"已取消"前要问"谁还握着这次工作的托管权"；失败/取消的运行把结果报给调用方，**这个结果本身不等于源侧结算成功**。
- **★七个调度相位不是装饰**：`idle`（槽空但可能有未清的准入屏障）/ `admitting` / `preparing` / `running` / `finishing`（已提交终态，普通取消不再能替换）/ `settling`（取消、投递、持久化、清理仍有未结所有者）/ `mutating`（生命周期变更占住会话）。流式、压缩、工具、等人工输入都只是能力或活动事实，**不是另一个所有者**。→ 判据：用一个布尔"忙不忙"去回答所有问题是错的；要按相位分别派生出"槽是否被占/是否还能取消/是否已结算"。
- **★"收下"与"能跑"是两道门**：持久化的用户输入行**独立于进程内邮箱**保留托管权，执行仍需**重新准入**；邮箱只负责排序与去抖/溢出/批量策略，不构成第二份可运行清单。→ 判据：重启或换进程后，"消息在库里"不代表"它会自己跑起来"，要重新走准入。
- **与 §r1494B-1（插话注入点）、§r1507C-3（重启重排不重放）分工**：那两条管注入时机与重启语义，本条管**取消/结算/身份代际的三重不一致**。→ **提升层**：工作流（取消与结算的正确断言）/ 工具（操作身份与代际检查）。触发词：cancellation is not completion、slot release、old writers settled、successor by session key、incarnation、fresh admission、settling、finishing、one Boolean。
## r1511C-2 · 把"我不会"做成一个工具：兜底升级要带联系方式、要通知到人、要回告用户（来源：docs.n8n.io `build/integrate-ai/ai-examples/set-a-human-fallback-for-ai-workflows`，22,830 字符，2026-12-21 r1511C 实拉；逐串命中 `Use this tool if you don't know the answer to the user's question, or if you're not very confident about your answer` / `When you use the dont_know_tool, respond with the message from the tool` / `Check if user has provided email` / `Message Slack for help` / `I've messaged a human to help`）
- **★"不知道"要是一个可调用动作，不是一句免责声明**：给 agent 一个 `dont_know` 工具（描述写"不知道或没把握时用"），系统提示要求"用了这个工具就把工具返回的话原样回给用户"。这样兜底可被审计、可被统计，而不是模型自己编一句"建议咨询专业人士"。
- **★升级前先拿到回联方式**：兜底子流程先判"用户给没给邮箱/联系方式"，没给就先问；拿到才发通知。没回联方式的升级等于把问题丢进黑洞。
- **★升级是三段：通知人 → 回告用户 → 记下上下文**：通知里要带用户原话；回告用户要明确"已转人工"，不许让用户以为还在自动处理。
- **★判据**：一个 agent 若没有"我答不了"的出口，它必然用编造来填补——这比答不出更贵。
- **提升层**：工作流（升级链路）／可复用 Skill（兜底模板）。触发词：human fallback、dont_know、升级人工、转人工、confidence 低、回联方式。
## r1512A-1 · 关掉一个能力时的状态语义：在跑的能跑完、排队的作废不补、定时的漏跑不补（来源：docs.n8n.io `build/build-and-manage-agents.md`，25,568 字符，2026-12-21 r1512A 实拉；逐串命中 `Active runs can finish, including runs waiting for approval` / `n8n cancels queued messages for future runs. They don't run after you enable agents again` / `n8n doesn't replay schedule triggers that occurred while agents was off` / `n8n keeps saved agents and session history` / `This setting doesn't affect the AI Agent workflow node` / `Agents and n8n Assistant share the same sandbox connection`）
- **★开关是一道"软闸"，不是急停**：关闭后**正在跑的运行会跑完（含停在等人工审批的那条）**，这既是好处也是风险——你以为关了就不再动数据，其实手上的那条还会继续写。
- **★排队中未开始的消息直接作废，重开后不补跑**：这点最容易被误解成"恢复后会继续"。要补跑必须人工重投。
- **★定时触发在关闭期间的漏跑不补**：判断"今天为什么少了一次任务"时，先看当时是不是被关过。
- **★关闭保留的是定义与会话历史，不是进度**：agent 定义、session 历史都在，但排队与定时那部分丢了。
- **★共享组件要按"改一处影响两处"看**：agent 与助手共用同一个 sandbox 连接，调它会同时改变两边的执行环境；而关掉 agent 能力**不影响**工作流里的 AI Agent 节点——两套东西别混。
- **提升层**：工作流（停机窗口语义）／工具（开关影响面）。触发词：关闭能力、停用、排队消息、定时漏跑、in-flight、sandbox 共用。

## r1513B-1 · 投递成败看"可见载荷"，不看"调过发送函数"（来源：docs.openclaw.ai `releases/2026.11.11`（47,203 字符，2026-12-21 r1513B 实拉）；逐串命中 `Fixes route-less automations that produce only channel-native payloads without visible text or media reporting delivered to WebChat instead of "Not delivered"`）
- **★"已发送"是调用事实，"已投递"是接收事实**：无目标路由的自动化只产出渠道原生载荷、没有可见文本或媒体时，状态必须记 **`Not delivered`**，而不是记成"已投递到 WebChat"。把"调用了发送 API"当成"用户收到了"，是这类管道最常见的假成功。
- **★可见载荷的定义要写死**：接收端能看见的正文文本，或能播放/查看的媒体。只有交互元件、只有附件外壳、只有元数据，都算无可见载荷。
- **★自检三问**（每轮投递后）：① 这次发出去的东西里有正文吗？② 正文是不是只藏在外壳/附件里？③ 日志说成功、用户说没收到，谁在说谎——先怀疑可见载荷为空。
- **★与"静默"要分开**：静默是有意的"不发"，无可见载荷是"发了但等于没发"；两者在日志里必须能区分，否则永远查不清"为什么没收到"。
- **提升层**：工作流（投递断言）／可复用 Skill（完成判据检查表）。触发词：Not delivered、可见载荷、投递成功、空消息、route-less、假成功。

## r1513B-2 · 请求头名不敏感、载荷字段敏感——模板渲染空值先查变量归属（来源：docs.openclaw.ai `releases/2026.11.11`（47,203 字符，2026-12-21 r1513B 实拉）；逐串命中 `rendering empty values or rejecting requests when they reference mixed-case header names such as {{headers.X-GitHub-Event}}` / `Header lookups are now case-insensitive across text, message, sessionKey, and delivery templates, while payload.* and query.* references remain case-sensitive`）
- **★一条通道两套规则**：`headers.*` 按 HTTP 规范**大小写不敏感**（`x-github-event` ≡ `X-GitHub-Event`）；`payload.*` 与 `query.*` 按数据本义**大小写敏感**。混着写就会一半能取到、一半渲染成空。
- **★渲染空值的排查顺序**：先定位变量属于 header 还是 payload/query → 再查大小写与连字符（`X-GitHub-Event` 的连字符不能换成下划线）→ 最后才怀疑上游没发。
- **★"请求被拒"和"渲染为空"是两类故障**：同一处错误配置既可能让模板悄悄填空串（难发现），也可能直接 4xx（好发现）。默认按"悄悄填空"防，因为后者会自己暴露。
- **★落地做法**：模板里取头一律小写书写并统一走 `headers` 前缀；取业务字段一律原样大小写并加存在性断言，缺字段就报错不填空。
- **提升层**：工具（webhook 模板）／工作流（回调接入校验）。触发词：headers、大小写敏感、渲染空值、模板变量、callback、webhook mapping。

## r1513B-3 · 一次性任务的完成判据与运行时恢复：等"后端执行结束"，容器被停要"复用重启"（来源：docs.openclaw.ai `releases/2026.11.11`（47,203 字符，2026-12-21 r1513B 实拉）；逐串命中 `Fixes one-shot cron jobs staying stuck until timeout after a spawned child finishes and returns its result` / `Cron runs now signal that backend execution is done before awaiting child delivery while keeping cancellation and retry handling intact` / `failing after their Docker sandbox container is stopped externally by restarting the existing container before the next run`）
- **★"有结果"不等于"已结账"**：一次性任务在派生子任务返回结果后仍可能挂到超时——因为它在等子投递，而没人发"后端执行结束"的信号。完成判据是两段：**后端执行结束 + 子投递结果**；只等后半段必然超时。
- **★卡住先分类，别急着重跑**：日志里"结果已产出但任务未结束"属结账问题（补结束信号）；"结果一直没有"才属执行问题（查运行时）。分错类会重复执行副作用。
- **★外部停掉的运行时要"复用重启"，不是新建**：定时脚本与条件检查依赖的容器被外部停止后，正确动作是**重启同一个已有容器**再跑，保住容器内状态；新建等于丢现场。
- **★取消与重试必须留在修复里**：加结束信号时不能顺手砍掉取消与重试路径，否则从"挂到超时"退化成"不可取消"。
- **提升层**：工作流（触发生命周期）／工具（运行时恢复）。触发词：one-shot、cron 卡住、超时、后端执行结束信号、容器被停、复用重启、结账。

## r1513C-2 · "被策略拒绝"不是"执行成功"：隔离运行的空跑要单独记一等状态（来源：docs.openclaw.ai `releases/2026.12.9`（251,754 字符，2026-12-21 r1513C 实拉）；逐串命中 `Fixes isolated cron runs reporting success when exec policy immediately denied the command`）
- **★拒绝与失败与成功是三态，不是两态**：隔离的定时运行在命令被 exec 策略**当场拒绝**时，曾上报 `success`——因为"进程启动了、没抛错"被当成成功。空跑（什么都没执行）必须单独记，否则"绿了一整周"可能一次都没真跑。
- **★判据写在产物侧**：成功的证据是"产出了预期对象"（文件/记录/投递），不是"没有报错"。策略拒绝时前置检查应直接产出 `denied` 状态并告警，而不是让下游看到空结果。
- **★隔离运行尤其危险**：非隔离运行至少有人盯着会话；隔离 cron 无人看，假成功会静默累积，等到依赖它的下游发现"数据一直是旧的"才暴露。
- **★自检一问**：这条定时任务最近 N 次里，有多少次真的产出了对象？产出数为 0 但状态全绿 → 先查策略是否把它拒了。
- **提升层**：工作流（运行状态机）／可复用 Skill（成功判据）。触发词：denied、假成功、隔离运行、空跑、exec policy、状态三态。

## r1513C-3 · 提醒的时区与归属：按发送者本地时间、告警回它自己的会话、单任务暂停不锁别人（来源：docs.openclaw.ai `releases/2026.12.9`（251,754 字符，2026-12-21 r1513C 实拉）；逐串命中 `Uses sender-local time for shared-chat reminders` / `allows pausing or resuming one automation without locking controls for others` / `routes isolated automation failure alerts back to their owning conversation` / `preserves queued reminder notices across Gateway restarts`）
- **★共享会话里的时间按"谁提的"解释**：群聊/共享会话中，提醒使用**发送者本地时间**，不是服务器时区、也不是接收者时区。跨时区场景下"明天 9 点"必须绑定提出者，否则整批提醒集体偏几小时。
- **★失败告警要回它自己的会话**：隔离自动化失败时，告警路由回**拥有它的那个会话**，不要汇总到统一告警频道——汇总会让"这条任务坏了"变成没人认领的噪音。
- **★暂停粒度是单任务**：暂停/恢复一个自动化**不能锁住其他自动化的控件**。批量锁是设计缺陷，不是安全特性。
- **★排队的提醒要跨重启存活**：已排队未发的提醒通知在网关重启后仍然保留；与"漏跑的槽位不补"是两条规则，别混——**已排队=要保住，未触发=不补**。
- **提升层**：工具（时区归属）／工作流（告警路由与并发控制粒度）。触发词：sender-local、发送者时区、告警归属、单任务暂停、排队提醒、跨重启。

## r1514A-1 · "没有待办"不是收工理由：yield 前要自检三类 pending（来源：docs.openclaw.ai `releases/2026.12.7`，83,067 字符，2026-12-21 r1514A 实拉；逐串命中 `Fixes scheduled and in-session automations ending early and reporting success when they yield with no pending background command, runtime claim, or child task` / `When nothing is pending, the automation now stays active in the same turn so it can finish its work and deliver its response, while genuinely pending work still waits for its wake or scheduler handoff`）
- **★"这一轮没东西等"≠"任务做完了"**：定时与会话内自动化在 yield 时若既没有后台命令、也没有运行时认领、也没有子任务，系统会**提前结束并报成功**。空手收工还记成功，是最隐蔽的一类假完成。
- **★三类 pending 是唯一合法等待理由**：① 后台命令（还在跑）② 运行时认领（有执行面持有）③ 子任务（派生但未回收）。三者皆空就必须**在同一轮继续干并投递结果**，不许把控制权交回去"等一个不会来的唤醒"。
- **★判据可写成一行**：交还控制权之前问一句"我现在在等什么？"——答不出具体对象就别 yield。
- **★与"挂起等审批"要分清**：等人工审批是 pending（有对象有期限），空 yield 是无对象。把前者做成后者，任务就永远停在半步。
- **提升层**：工作流（轮次收尾判据）／可复用 Skill（yield 前自检）。触发词：yield、pending、假成功、提前结束、空手收工、在同一轮收尾。

## r1514A-2 · 游标只在投递成功后才前移：告警失败要保住上一次观察（来源：同页；逐串命中 `Fixes recurring change-only watchers marking a new observation as already seen when required webhook delivery fails, which suppressed the alert even after the receiver recovered` / `Failed required delivery now retains the prior observation so a later check can detect and rerun the alert`）
- **★"已见"是投递的后果，不是检测的后果**：变更监控在必需 webhook 投递失败时仍把新观察标成已见，于是接收端恢复后**再也不会告警**——数据看是"监控正常"，实际告警通道早已断。
- **★正确顺序**：检测到变化 → 先投递 → 投递成功才推进游标／写已见标记；投递失败则**保留上一次观察**，让下一轮重新检出并重发。
- **★推论一**：游标是"对方已收到"的水位，不是"我看过了"的水位。两者混用会把所有下游故障静默成"没有变化"。
- **★推论二**：重发要有幂等键（同一观察多次投递不产生重复告警），否则修好重发会把用户刷屏。
- **提升层**：工作流（告警管道）／工具（游标语义）。触发词：已见标记、change-only、变更监控、投递失败、保留上次观察、游标前移。

## r1514A-3 · 完成态的写入要重试，已完成的任务不许重跑（来源：同页；逐串命中 `Fixes finished cron jobs losing their result and staying stuck in a running state until Gateway restart when another SQLite writer holds the database lock past the busy timeout` / `Finalization and late timeout-receipt writes now retry until the lock clears without re-running the completed job`）
- **★"卡在 running"多半是结账写不进去**：任务本身跑完了，但把结果/状态写回存储时撞上他人长事务超时，于是结果丢失、状态停在 running，直到重启才恢复。
- **★重试的边界要切在"写"上，不是"跑"上**：finalization 与迟到的超时回执写入重试到锁释放，而**已完成的作业绝不重跑**。写重试是幂等的，跑重试是有副作用的。
- **★判据**：出现"结果暂时读不到"时先查写入是否成功落盘，别急着重跑补数据——重跑会把副作用做第二遍。
- **★设计要点**：完成态写入要能被单独重放（拿到作业 ID 就能补写），而不是依赖运行期上下文。
- **提升层**：工具（存储写重试）／工作流（完成与结账分离）。触发词：running 卡住、结果丢失、SQLite 锁、busy timeout、finalization、写重试不重跑。

## r1515A-3 · 编辑与预览的对象完整性：部分校验失败不落半盘，预览必须暴露"中断/未完成"状态（来源：docs.openclaw.ai `releases/2026.12.16`，2026-12-22 r1515A 实拉，逐串命中 `Editing a scheduled command with invalid arguments now leaves the entire job unchanged instead of saving other edits while keeping the old command` / `Previewing an update no longer hides a recent interrupted update from repair or prompts an unnecessary restart of a healthy Gateway` / `Fixes a local update cancelled during preparation unexpectedly taking effect on the next Gateway start`）

- **★"参数无效却保存了其它改动"是最坏的部分写**：一条 job 里新参数不合法、其它字段照样存盘、旧命令留着 → 库里是"半新半旧"的第三种状态，没人能复现。规则：**写入前整对象校验，任一字段失败整条回滚**（要么全落，要么一个字都不动）。
- **★预览必须渲染"含中断态的真实状态"**：预览若只看"当前干净配置"，会把上一次中断/未完成的更新藏起来，用户按预览做的决定就是错的。判据：**预览与提交读同一份状态快照**，快照里含 `interrupted / pending / failed` 标记。
- **★取消 = 状态回滚 + 产物清理，两步都做**：准备阶段被取消的更新如果只停了流程、没清临时产物/标记，下次启动会"意外生效"——变成幽灵更新。规则：取消路径必须显式失效临时产物，并在启动时校验"未完成的准备不得被当作已完成"。
- **★健康对象不要被"修复"打扰**：预览/检查的结论要能区分"确实需要修"与"只是有历史中断记录"，否则会给健康对象触发无谓重启。判据：修复动作的触发条件是"当前状态不一致"，不是"存在历史事件"。
- **提升层**：工作流（编辑原子性、预览真实性、取消两段式）／工具（状态快照与临时产物失效）。触发词：部分保存、整条回滚、预览隐藏中断、幽灵更新、取消后仍生效、复活旧配置、不必要的重启。

## r1516B-2 · 一次性作业必须静态拒绝"需要下一回合"的工具：挂着等一个不会来的回合，比报错更坏（来源：docs.openclaw.ai `releases/2026.12.3`，2026-12-22 r1516B 实拉；逐串命中 `Refuses tools that need a later agent turn in one-shot jobs, rather than leaving the job waiting for a turn that will not happen` / `Lets a script automation start a command explicitly in the background and continue without waiting` / `Commands on paired nodes, or scripts without the process tool, still run in the foreground`）

- **★工具的"回合契约"要显式声明**：每个工具都要回答"结果是否承诺在本回合返回"。声明为**需要后续回合**的工具（异步回调、多轮确认、等待人工）在 one-shot / 单回合作业里必须**调用前拒绝**——官方原文的措辞是 `Refuses ... rather than leaving the job waiting for a turn that will not happen`。
- **★最坏的失败形态不是报错，是"静默挂死"**：任务既不完成也不失败，卡在等待；后续排期、超时告警、重试策略全部失效，因为系统认为它还在"进行中"。规则：**作业类型与工具契约在编排期做匹配校验**，不匹配就当场报错，运行期禁止进入"等待未知回合"状态。
- **★拒绝要给替代路径，不是一律禁用**：能背景执行的就显式声明后台 + 不阻塞（`start a command explicitly in the background and continue without waiting`）；不能背景执行的（配对节点、无进程工具）继续前台同步跑，并把"为什么必须前台"写进返回。
- **★判据**：编排器里维护 `job.type ∈ {single-turn, multi-turn}` × `tool.turn_contract ∈ {same-turn, next-turn}` 的 2×2 表；只有 `multi-turn × next-turn` 允许等待，其余三格要么直接执行要么调用前报错。
- **提升层**：工具（回合契约字段）／工作流（编排期匹配校验）。触发词：one-shot、单回合作业、等不到的回合、静默挂死、turn contract、后台启动、编排期校验。

## r1517A-1 · 编辑不改写正在跑的那一轮：改动从下一次生效，运行体与起源会话生命周期解耦（来源：docs.openclaw.ai `releases/2026.12.1`，954,148 字符，2026-12-22 r1517A 实拉；逐串命中 `Keeps an already-started cron turn running when its job is edited instead of aborting the turn or stopping a self-repairing job` / `Fixes chat-created automations stopping and recurring watchers being permanently disabled when their originating chat is edited, reset, or compacted while the automation runs` / `Separates configured schedule timing from live run status in the automation editor`）

- **★运行中的那一轮按启动时快照跑完**：任务被编辑时不得中止进行中的轮——中止会把"自修复型作业"打死在修复途中。判据：保存编辑后去历史里看那一轮有没有被标成中断。
- **★运行体不寄生于创建它的会话**：起源会话被编辑／重置／压缩时，由它创建的自动化与定期 watcher 必须照跑，且不能被**永久禁用**——永久禁用等于一次无关操作删掉了别人的闹钟。
- **★"计划的时间"与"本轮的实况"要分开展示**：编辑器里是计划口径，卡片上是运行口径；混在一起，改时间会看起来像改结果。
- **提升层**：工作流（作业生命周期）／可复用 Skill（编辑语义检查表）。触发词：edit during run、snapshot at start、self-repairing job、originating chat edited、watcher permanently disabled。

## r1517A-2 · 可操作按钮由错误的终态性决定：终态不给重试，"已创建"只认调度器确认（来源：同上；逐串命中 `Marks deleted automations as Removed on their original chat card without offering a Retry button, while keeping Retry for temporary loading failures` / `Shows automation cards in chat only after the scheduler confirms a save, updating them during the active turn for Code Mode saves instead of displaying uncreated plans or failed attempts`）

- **★重试只属于瞬态**：已删除／已完成的对象保留历史痕迹并标 Removed，**不给 Retry**；只有加载失败这类瞬态才给。给终态配重试按钮＝教人点一个必然失败的键。
- **★"已创建"要由持久层确认**：卡片只在调度器确认保存后出现；本轮内可以先乐观更新，但未创建的计划、失败的尝试一律不上屏。判据：刷新一次，卡片还在不在。
- **★两种"没有"要分开命名**：不存在（Removed，终态）与暂时取不到（可重试）——界面与日志都用两个词，不要都叫"不可用"。
- **提升层**：工具（状态呈现面）／工作流（失败分类→可用操作）。触发词：terminal vs transient、no Retry on removed、card after scheduler confirms、optimistic update scope。

## r1517A-3 · 派生任务归属"提出请求的那个真人"：不是 agent、不是原会话发起者，运行前重验所有者（来源：同上；逐串命中 `Assigns child sessions and scheduled jobs created from a shared conversation to the verified person who asked rather than the agent or original conversation opener` / `Verifies automation owner profiles before running scheduled tasks and pauses legacy runs with openclaw doctor --fix recovery guidance when the recorded owner profile is missing` / `Extends host-verified requester tracking for scheduled automations to all messaging channels`）

- **★共享会话里的派生任务，owner＝当次请求人**：子会话与计划任务挂到"经验证提出这次要求的人"名下，不挂 agent、也不挂把会话开起来的人——否则 A 让 agent 建的闹钟算在 B 头上，权限与投递对象全错。
- **★归属由宿主验证，不由消息内容自报**：请求人身份取宿主侧已验证的 ingress 账户，跨渠道一致；文本里写"我是管理员"不算。
- **★运行前重验所有者，缺失就暂停并给修复指引**：所有者配置缺失时**不跑**（不猜、不降级成默认人），给出可执行指引让人补，而不是静默失败后继续投递。
- **提升层**：工具（任务归属与授权）／可复用 Skill（派生任务归属三问：谁提的、谁验的、缺了怎么办）。触发词：verified requester、originating opener、owner profile missing、pause not guess。

## r1519C-2 · 错误处理器的载荷有两种形状：主流程节点失败 vs 触发节点自身失败，字段不可假设

- **来源**：n8n《Handle errors gracefully》`https://docs.n8n.io/build/flow-logic/handle-errors-gracefully.md`（5,551 B，2026-12-22 r1519C 实拉；逐串命中 `All information is always present, except:` / `execution.id: requires the execution to be saved in the database. Not present if the error is in the trigger node of the main workflow, as the workflow doesn't execute` / `execution.retryOf: only present when the execution is a retry of a failed execution` / `If the error is caused by the trigger node of the main workflow ... the data sent to the error workflow is different. There's less information in execution{} and more in trigger{}` / `WorkflowActivationError` / `Use the Stop And Error node ... to force executions to fail`）
- **★常规形状**：`execution{id,url,retryOf,error{message,stack},lastNodeExecuted,mode}` + `workflow{id,name}`——定位靠三件套 `lastNodeExecuted`（哪一步）+ `error.message` + `error.stack`，`mode` 区分手动还是自动触发。
- **★三个字段是有条件的，不是恒有**：`execution.id` / `execution.url` 需要执行记录已入库；**触发节点自身失败时工作流根本没执行**，所以这两个字段直接不存在。`execution.retryOf` 只在"这次是上次失败的重试"时出现——判断是否重试只能看它，不能靠 id 变化猜。
- **★触发节点失败会换成另一套结构**：信息从 `execution{}` 挪到 `trigger{error{name:'WorkflowActivationError',context,cause{message,stack},timestamp,message,node},mode:'trigger'}`，`execution{}` 里反而更少。→ 错误处理器若写死读 `execution.id`，遇到"上游压根没启动"这类最需要告警的场景会拿到空值。
- **★错误链必须主动验证**：用 Stop And Error 一类节点在指定条件下强制失败，确认错误处理器真被触发、字段真到手——否则只是"写了没测"。
- **判据**：告警里 id/url 为空 ⇒ 先分清是"触发节点失败"还是"执行未入库"，按 `trigger{}` 分支取字段；错误处理器上线前至少做一次强制失败演练。
- **提升层**：工具（错误载荷契约）／工作流（强制失败演练）。触发词：Error Trigger、lastNodeExecuted、retryOf、WorkflowActivationError、Stop And Error。

## r1520C-2 · 错误分支按状态码分诊：403 提示权限、404 记缺失、429 延后重试、500 切备用或告警

- **来源**：Dify《Dify v0.14.0: Boost AI Workflow Resilience with Error Handling》`https://dify.ai/blog/boost-ai-workflow-resilience-with-error-handling`（106,594 B，2026-12-22 r1520C 实拉；逐串命中 `Predefined output values allow downstream nodes to continue functioning even with missing, incorrect, or malformed input` / `redirects to an alternative branch, using the ... variables to capture error details` / `in parallel workflows, a single branch failure previously halted the entire process` / `403 (Forbidden): Displays a permissions message` / `404 (Not Found): Logs a "resource not found" message` / `429 (Too Many Requests): Suggests retrying later` / `500 (Server Error): Switches to a backup service or triggers an alert`）
- **★三种降级手段各管一段**：① **预定义输出值**——节点失败时吐一个约定形状的空/默认值，让下游继续跑（适合"缺一个字段不该炸整条链"）；② **替代分支**——失败转备用路径，并用错误变量把细节带过去做通知/补偿；③ **重试间隔**——只对可重试类错误（超时、限流）用。
- **★按状态码分诊，而不是一律重试**：403 权限问题重试一万次也没用（应提示权限）；404 资源缺失应记录并跳过；429 应延后；500 才切备用或告警。→ 判据：错误处理分支里若只有"重试 / 失败"两档，说明没做分诊。
- **★并行分支要隔离失败**：单支失败不该拖垮整条流程——把失败限制在该分支内，其余分支照常完成，最后汇总时标注哪一支降级。
- **判据**：给每条外部调用写"失败时下游该拿到什么"（默认值/跳过/告警），并在并行结构里验证"一支挂掉其余仍产出"。
- **提升层**：工作流（错误分诊表）／工具（默认值契约）。触发词：错误分支、预定义输出、按状态码分诊、并行分支隔离。

## r1521B-1 · 有界智能：LLM 只当"固定检查点里的分类员"，路由与执行仍由确定性规则持有

- **来源**：Dify《Designing Intent-Based Email Routing with Dify Workflow》`https://dify.ai/blog/designing-intent-based-email-routing-with-dify-workflow`（111,915 B，2026-12-22 r1521B 实拉；逐串命中 `support leaders do not need creativity in routing decisions; they need controlled interpretation` / `we embedded it at a controlled checkpoint inside a deterministic workflow` / `within predefined categories` / `Final routing decisions remain rule-driven and observable` / `It selects from a predefined category set and returns intent, confidence, and structured verification` / `High-confidence, non-sensitive cases are routed automatically. Sensitive or low-confidence cases enter a review path` / `signatures, unsubscribe links, and forwarded thread history are removed. Only the most recent user-authored message is retained` / `Approximately 85% of inbound emails are now routed automatically` / `maintaining routing rules became a continuous operational burden`）
- **★两个极端都别选**：纯关键词规则透明但维护成本随语言演化持续上涨；全自主 agent 在计费/合规/安全类场景"不可预测即不可接受"。中间态 = **把 LLM 钉在确定性流程里的一个固定节点**，它只输出"类别 + 置信度 + 结构化核对项"，执行与最终裁决归规则。
- **★约束模型的三件事**：① 输出必须在**预定义类别集**内选，不许自创类别；② 必须带**置信度**，用于后续分流；③ 必须带**结构化核对项**（可被程序校验），不是一段散文。
- **★分流靠置信度与敏感度双门**：高置信且非敏感 → 自动走；低置信或敏感 → 进人工复核。判据是"错了代价多大"，不是"模型多有信心"。
- **★输入先清噪再分类**：签名档、退订链接、转发历史全部剥掉，只留最近一条用户本人正文——原文称这一步显著提升路由稳定性。→ 判据：分类前先问"这段文本里有几成是系统自动生成/历史引用"。
- **★可观测是硬要求**：每个决定留审计轨迹（意图、置信度、核对项、命中规则）。原文实测约 **85%** 邮件自动路由，人工只处理真正的边缘 case。——注意这是其自述运营数据，非独立评测。
- **提升层**：工作流（LLM 节点边界与双门分流）／可复用 Skill（有界分类器模板）。触发词：bounded intelligence、controlled interpretation、predefined categories、intent + confidence + structured verification、人工复核门。

## r1522A-1 · 拆子流程不是拆文件：被调用方是要签契约的边界（输入三模 + 零错误 + 调用白名单）（来源：docs.n8n.io `build/flow-logic/break-workflows-into-smaller-parts.md`，8,263 B，2026-12-22 r1522A 实拉；逐串命中 `Set the Input data mode to choose how you will define the sub-workflow's input data` / `Define using fields below` / `Define using JSON example` / `Accept all data` / `This sub-workflow must handle any input inconsistencies or missing values` / `Sub-workflow mustn't contain errors` / `If there are errors in the sub-workflow, the parent workflow can't trigger it` / `This workflow can be called by` / `Sub-workflow executions don't count towards your plan's monthly execution or active workflow limits`）

- **★输入模式三选＝契约强度三档**：① `Define using fields below`（逐字段名+类型，调用方自动拉出必填项）＝强契约；② `Define using JSON example`（给一个示例对象示范结构）＝中契约；③ `Accept all data`（不声明任何必填，自己处理缺值与不一致）＝无契约，**代价全在被调用方**。→ 判据：能被多个上游复用的子流程用①，一次性实验用②，③只在"输入天然不可枚举"时用，并且必须在入口做类型/缺值清洗。
- **★被调用方必须是"干净"的**：官方明确"子流程里有错误，父流程根本触发不了它"。→ 判据：把子流程当**库函数**而不是草稿区——下游被引用前先跑通并锁定版本；改子流程等于改所有调用方的行为，要按接口变更对待（先加可选字段，再改调用方，最后删旧字段）。
- **★调用方要白名单**：`This workflow can be called by` 明确限定谁能调用。→ 判据：可复用的子流程默认收紧到"只有这几个入口能调"，避免任何临时流程随手把它当私有工具用，导致行为漂移无人知。
- **★子执行不计配额，但会产生"看不见的调用量"**：官方说子流程执行不计入月度执行数与活跃流程数上限。→ 判据：成本口径变了就要在监控里单独按"父流程×子流程"计数，否则额度统计正常、实际负载已经翻倍。
- **与 §r1521B-1（有界智能）分工**：那条管 LLM 在流程中的位置与裁决权，本条管**流程之间的接口契约与调用边界**。→ **提升层**：工作流（拆分与接口治理）／可复用 Skill（子流程契约清单：输入模式、清洗、白名单、版本锁定）。触发词：sub-workflow、input data mode、accept all data、被调用方零错误、can be called by、子执行不计额度。

## r1522B-2 · 节点"跑成功了"不等于链路对：调 AI 流程要按节点留"上次运行录像"，改完只重跑受影响的那一步（来源：dify.ai/blog/dify-1-5-0-real-time-workflow-debugging-that-actually-works，135,638 B，2026-12-22 r1522B 实拉；逐串命中 `Every node now saves its last successful execution automatically` / `each node captures its inputs, outputs, and metadata from that run` / `The template node runs fine, but the LLM gets incomplete input because it is missing some key data` / `modify most variable values right in the monitor` / `Run just the template node: It grabs upstream data from the monitor automatically` / `no upstream reruns needed`）

- **★最常见的坏输出不是报错，而是"上游少给了一块"**：原文的典型案例——模板节点本身执行成功，但它没把知识库内容拼进去，LLM 拿到残缺输入，最终结果平庸，整条链没有一处报错。→ 判据：验收要看**下游实际收到的输入**，不是看节点有没有红叉；每个节点都要能回答"我交给下一步的到底是什么"。
- **★每个节点留"上次运行录像"**：输入、输出、元数据自动保存成可回看的快照（原文叫 flight recorder）。→ 判据：调试的前提是"能重放"；只留最终输出，排查就退回猜。
- **★改完只重跑受影响的那一步**：变量面板里直接改值、单节点运行会自动抓上游数据，不用重跑检索与抓取这类贵操作。→ 判据：把"重跑整条链"当最后手段；每次定位到最小可疑节点，改一处、单跑一次。
- **★变量面板要能"就地改值"**：不只是看，还要能在不改上游的情况下替换某个中间值，验证下游假设。→ 判据：没有可编辑中间态的平台，就用本地脚本把中间产物落盘（JSON）再喂给下一步，效果等价。
- **与 §r1521A-1（评测两段制）分工**：那条管"整体上线前后的验收"，本条管**单个节点级别的定位与最小重跑**。→ **提升层**：工具（节点级快照与可编辑中间态）／工作流（最小重跑调试法）／可复用 Skill（"下游拿到什么"检查清单）。触发词：last run、变量监视面板、单节点重跑、上游数据自动抓取、模板丢数据、成功但输出残缺。

## r1522C-1 · 常驻 Agent 的五个原语各守一条不变量；真正的坑是"定时直开 session"给系统开了第二个入口（来源：WaytoAGI 知识库《常驻 Agent 系统架构分析：深度解读 Anthropic《Building always-on agents》》`https://www.waytoagi.com/kb/ai-agents/przjwgk0difdijk7tcocmyvsnsg`（747,605 B 原始页，2026-12-22 r1522C 实拉；逐串命中 `inbox 保证事件不丢、不并发执行` / `permissions 让无人值守的动作有人把关` / `outbox 让输出克制、可重投` / `scheduled deployment 绕过 inbox 直接开 session，会形成两个入口` / `「常驻」是体验，不是运行方式` / `大部分时间在休眠，不消耗 token` / `用 evals 找平衡，先安静，再逐步赢得用户注意力`）；与 §r1512B-3 的"四层签名排查"、§r1522A-1 的子流程契约均非同轴，重叠 <30%）

- **★五原语各守一条不变量，缺一条就退化成脚本**：事件收件箱（事件不丢、**同一时刻只一个 worker 消费**）／定时器（Agent 能主动醒来）／记忆（断续的 run 仍连贯）／权限（无人值守的动作有人把关）／发件箱（输出克制且可重投）。→ 判据：任何"常驻/长期任务"方案先逐条点名这五条由谁守；说不出"不并发执行"由谁保证，就等于允许多个 run 同时改同一份状态。
- **★"常驻"是体验不是运行方式**：它绝大多数时间是休眠的、不烧 token；被事件唤醒→跑一个短 run→把状态写回外部存储→再休眠。→ 判据：把"常驻"实现成长跑一个永不结束的会话，是把成本从"按事件"变成"按时间"；正确形态是事件驱动 + 状态外置。
- **★真正的架构隐患是"两个入口"**：定时调度器若绕过收件箱直接开 session，就与"webhook → 收件箱 → worker"并行成两条入口——一条有排队与去重、一条没有。→ 判据：所有触发源必须收敛到同一个入口再做去重/串行化；做不到就至少给"直开"的那条补同样的去重键与并发闸，并接受两条入口的时序不可比。
- **★发送量只能靠 eval 调，不能靠感觉**：打扰用户 vs 漏报之间没有公式，原则是"先安静，再逐步赢得注意力"。→ 判据：新上线的常驻任务默认低打扰（只在异常与结论时出声），用评测集调阈值，而不是一上线就全量播报。
- **提升层**：工作流（常驻 Agent 五原语与单入口原则）／可复用 Skill（上线自查五问）。触发词：常驻 Agent、五个原语、inbox 单消费者、绕过 inbox、两个入口、先安静再赢得注意力、休眠唤醒。

## r1523C-2 · 委派要过两道状态机：先"事务性发件箱"保证派发可靠，再"Dispatch ID"隔离复活的老 worker（来源：同上《如何从零构建多智能体编排器》`https://www.waytoagi.com/kb/ai-agents/build-multi-agent-orchestrator`，2026-12-22 r1523C 实拉；逐串命中 `如果应用在数据库中将任务标记为运行中后、进程真正启动之前崩溃，重启时你就会得到一个僵尸任务` / `状态更新和待派发命令在同一个数据库事务中提交，一个后台循环扫描并执行它们` / `假设一个任务被派给 Worker A，Worker A 卡住了，协调者将其超时并重新把任务分配给 Worker B。几分钟后，Worker A 死而复生，覆盖了 Worker B 的新输出` / `每次重新分配都会生成一个新的 Dispatch ID。当陈旧的工作线程带着已过期的 ID 回报时，编排器会直接丢弃它` / `这两种模式并不是互相竞争的替代方案……发件箱重试本身就可能产生重复派发，因此用 Dispatch ID 做隔离是天然的第二道防线`；与 §r1400A-2/§r1514A-2（事件游标语义）不同轴：那两条管"事件收没收全"，本条管"派发有没有重复、陈旧结果能不能写回"）

- **★派发前：状态与命令同事务提交**。常见坏死法：数据库里已标"运行中"、进程还没起来就崩 → 重启后得到僵尸任务，永远没人再做。修法是**把"改状态"和"待派发命令"写在同一个事务里**，再由后台循环扫描执行。→ 判据：状态先落、动作后发且分两次提交 = 一定会留下僵尸。
- **★派发后：每次重派颁新 Dispatch ID**。worker A 卡住→超时改派 worker B→A 复活把 B 的成果覆盖。修法是**每次重新分配生成新 Dispatch ID，带过期 ID 回报的结果直接丢弃**。→ 判据：没有版本化派发标识，就等于允许"上一代执行者"写回当前状态。
- **★两者不能只留一个**：发件箱的**重试本身就会产生重复派发**，所以 Dispatch ID 是天然的第二道防线；反过来只有 ID 没有事务性发件箱，崩溃后任务根本发不出去。
- **★提升层**：工作流（派发生命周期）／可复用 Skill（两道状态机检查表）。触发词：僵尸任务、事务性发件箱、Dispatch ID、陈旧 worker 写回、重试重复派发。

## r1524B-1 · 别用"每 5 分钟唤醒 LLM"做监视：先让普通代码比字节，变了才起一个带工具上限的一次性线程（来源：WaytoAGI 转载《从第一性原理构建 Personal Agent》`https://www.waytoagi.com/kb/ai-agents/personal-agent-first-principles`（2026-12-22 r1524B 实拉；逐串命中 `一个每五分钟唤醒 LLM 检查价格或收件箱的 cron 每天运行 288 次，在空检查时支付完整提示词的费用，同时把外部 HTML 倒进主线程` / `Fak 改为在普通代码中检查字节是否变化` / `监视器对 HTTP JSON 字段、RSS 条目 ID、文件夹元数据和命令输出做哈希，并在没有任何订阅者时停止运行` / `只有当某个值发生变化并匹配过滤器时，运行时才会唤醒一个带工具调用上限的全新一次性线程，让主对话保持未受污染` / `邮件触发器基于 60 秒增量同步运行，而不是 IMAP IDLE，后者 Gmail 大约每 29 分钟就会断开` / `已读消息 ID 存储在 SQLite 中`）；全库 `零 token` 3 处均泛义，`288` 0，与 §r1523C-2（派发状态机）不同轴：那条管派发可靠性，本条管"该不该唤醒"）

- **★成本结构**：每 5 分钟一次 = 每天 288 次；没有变化时照样付一次完整提示词，还把外部 HTML 灌进主线程（污染 + 成本双输）。
- **★正确结构**：**监视在代码里**——对 HTTP JSON 字段、RSS 条目 ID、文件夹元数据、命令输出做**哈希**，且**没有订阅者就停跑**；只有"值变化 + 命中过滤器"才唤醒模型，且唤醒的是**带工具调用上限的一次性线程**，主对话不被外部内容污染。
- **★轮询优于长连接的选择**：邮件用 60 秒增量同步而非 IMAP IDLE（Gmail 约 29 分钟断连一次），已读消息 ID 落库去重。→ 判据：长连接会被服务端悄悄掐断，且断连重连的复杂度远高于增量拉取。
- **★判据（自检）**：这个监视器在"什么都没有发生"的一天里，会调用模型几次？答案是 288 就说明该改代码哈希；答案是 0 且变化能在 1 分钟内被发现，才算设计对了。
- **★提升层**：工作流（触发结构）／可复用 Skill（监视器三类哈希模板：JSON 字段 / feed id / 文件元数据）。触发词：零 token 监视器、哈希轮询、一次性线程、工具调用上限、288 次、增量同步、订阅者。

## r1525A-3 · 常态维护 pass 的设计：定时、无模型、幂等重放、单点失败隔离、宁缺勿猜（来源：docs.openclaw.ai `plugins/knowledge/maintenance`，2026-12-22 r1525A 实拉；逐串命中 `Relink never calls a model, never creates pages or stores, and never changes claim text, evidence, or lifecycle` / `A claim qualifies when it is active, valid, has no linked entities, and cites a excerpt` / `processed in stable ID order` / `a claim that cannot be resolved stays unlinked rather than receiving a guess` / `interrupted pass replays instead of duplicating` / `one failing store does not stop the others` / `Stores that do not exist yet are never created` / `the pass catches up 60 seconds after the next start` / `reports counts and up to 10 examples per outcome` / `The default result is no change`）

- **★维护 pass 只做一件事，且不调模型**：每晚一次"重连"——把已保存但没有归属主题的记录，链到它**唯一指名**的实体页；不建页、不建库、不改正文/证据/生命周期。→ 判据：定时任务里一旦放进"让模型判断"，成本和不可复现性同时进来；把机械活和判断活排成两个时段（例：03:30 机械、每周 03:45 判断）。
- **★入队条件写成可判定的四条**：active + 有效 + 无已链实体 + 引用了摘录；按稳定 ID 序处理。→ 判据：条件写成"相关/合理"就没法批量跑。
- **★宁可不链也不猜**：无法唯一解析的记录**保持未链**，不给"最像的那个"；报告给每种结果计数＋最多 10 个样例，其余留人工。→ 判据：猜错一条的知识债，比留一条未链贵得多。
- **★幂等靠"重放"而不是"去重表"**：中断的 pass 重放而不重复；单库失败不阻断其它库；不存在的库**从不创建**；Gateway 停机错过的时点，下次启动 60 秒后补跑。→ 判据：定时维护要能随时被杀掉再跑，而不是靠"上次跑到哪"的簿记。
- **★默认结果是"不改"**：需要重构/拆分页面时，报告必须说出理由，且不许丢引用。→ 判据：把默认值设成 no-change，才敢让它无人值守地跑。
- **判重**：库内 `relink` · `重放不重复` · `宁缺勿猜` 均 0；与 §r1512B（零 token 监视器）不同轴——那条管"有没有变化才起线程"，本条管"起了之后只做一件可判定的事"。**提升层**：工作流（维护 pass 分层排程）／可复用 Skill（定时维护三问：不做模型判断吗、入队条件可判定吗、被杀掉能重放吗）。触发词：维护 pass、relink、未链记录、幂等重放、补跑、默认不改。

## r1526A-2 · 多 agent 并发同仓：让"读旧"的 agent 自己决定重读，而不是给文件加锁或禁止并行（来源：GitHub `1jehuang/jcode`·`README.md` Swarm 段，SHA `44bd6a231ef5d9704e4134e536a40b1e05560f16`，2026-12-22 r1526A 经 GitHub MCP 实拉；逐串命中 `When agent A edits a file that agent B has read (code shifting under its feet), the server notifies agent B` / `Agent B can ignore it if it is not relevant, or it can check the diff to make sure that it doesn't conflict` / `Each agent has messaging abilities, capable of DMing just one agent, broadcasting to all other agents hosted by the server, or just agents working in that repo` / `Agents are also able to spawn their own swarms autonomously` / `turns the main agent into a coordinator and the spawned agents into workers`）

- **★并发写冲突的正解是"失效通知"，不是写锁**：兄弟 agent 改了 B 读过的文件，服务端只通知 B"你脚下的代码动了"，由 B 判定忽略或主动看 diff。加锁会把并行变成串行、还要求事先声明读集；事后通知只需要记录"谁读过哪个文件版本"。
- **★通知必须允许"忽略"**：不是每条失效都与 B 的任务相关，强制重读等于用噪声换安全。判据：通知里给出"改了什么"的最小证据（diff 或路径+行段），让接收方能一次判定。
- **★消息面要三档而不是一档**：单发（DM 某个 agent）／广播全体／按仓库广播——同仓 agent 才需要知道代码动了，跨仓广播制造无关噪声。判据：默认落到"同仓"，升级到全体要显式选择。
- **★worker 可自举**：主 agent 能自己 spawn 团队并把角色转为 coordinator，组、消息通道、完成状态由服务端托管。判据：委派链上必须能回答"谁是 coordinator、哪些是 worker、状态在哪看"，答不出就不要自举。
- **判重**：`stale` 现有条目讲浏览器快照 ref 失效（`pi-perception`）与构建摘要过期（`ei-reliability`），`fencing token`（`execution-intelligence` §r773B-2）讲**拒绝过期写**；本条讲**写入已发生后通知读过的人**，是第三类，重叠 <20%。`bot loop protection`（本条技能 §r1503C-2）管双 bot 往返限流，也不重叠。
- **提升层**：工具（读集+版本登记、失效通知）／工作流（并行分工不串行化）／可复用 Skill（协作协议三档消息面）。触发词：code shifting under its feet、stale read notification、ignore or diff、swarm、coordinator/worker、broadcast scope。

## r1526C-1 · 事件订阅是"有限租约 + 代际"：续期时重读定义、退役代际的迟到请求不得复活、清理无凭据权威就 fail-closed（来源：docs.openclaw.ai `automation/mcp-events`，253,993 B，2026-12-22 r1526C 逐站实拉后深挖子页；逐串命中 `Subscriptions have finite leases` / `OpenClaw refreshes them before the server's deadline, using the existing Gateway scheduler and the last persisted cursor` / `At renewal, OpenClaw reads the event definition again so a provider can add optional payload fields without requiring you to recreate the automation` / `A failed renewal keeps its retry deadline across restarts` / `An unavailable source retries with backoff capped at five minutes while its automation remains enabled` / `Pausing, removing, or replacing a source prevents new event runs from the retired source generation` / `Late requests cannot reactivate it` / `If cleanup cannot establish current credential authority, it fails closed; the finite remote lease bounds orphan lifetime` / `Requester-scoped connections retain their authenticated owner. An unavailable or revoked requester connection does not fall back to shared operator credentials` / `Intake and queued dispatch revalidate through the credential owner`）

- **★订阅必须有到期时间**：无限期订阅在上游删除/改权限后仍会继续收事件。租约 + 提前续期，才让"不再续"成为唯一的关停路径。
- **★续期时重读定义**：provider 新增可选字段时，旧订阅者不该被迫重建自动化。判据：续期只续"心跳"不重读 schema ⇒ 新字段永远进不来。
- **★失败续期要跨重启保留重试期限**：重启把重试计时清零，会让一个必然失败的续期无限重试；源整体不可用则退避封顶 5 分钟，别做指数爆炸。
- **★代际退役是硬的**：暂停/移除/替换源之后，旧代际产生的迟到请求**不能把订阅复活**；清理也要按原始事件名、参数、回调 URL 去退订。
- **★清理与鉴权 fail-closed**：清理阶段无法确认当前凭据权威就宁可失败，靠"有限租约"兜住孤儿订阅寿命；请求者作用域的连接被撤销时，**绝不回落共享运维凭据**，且入站与排队派发都要按凭据属主重新校验。
- **判重**：本技能 §r1400A-2 管游标/回放与去重（`null cursor`、`truncated`、不透明水位线）；本条管**订阅生命周期与代际**，重叠约 20%。全库 `finite leases` 0、`retired source generation` 0。
- **提升层**：工具（订阅租约与续期）／工作流（停用与清理顺序）／可复用 Skill（接入 checklist 增补"租约/代际/降级不回落"三问）。触发词：finite lease、renewal re-reads definition、retired generation、late requests、fail closed、no fallback to operator credentials。

## r1527A-1 · 中途插话（steering）的接管语义：回执≠已消费，撤回退回 followup，同 ID 重发必拒

- **收到 ack 只说明"输入已保存托管"，不等于运行已消费**：`Gateway chat sends acknowledge saved input custody without waiting for steering admission behind older queued messages or for the active turn to end`。别把"已收到"当"已生效"。
- **已被接受的插话在 transcript 边界前保持 pending**：`The built-in runtime keeps an accepted steer pending until its transcript boundary or receiving-run cleanup. Only an explicitly requested delivery deadline can expire while the run remains open`；过期后若运行时可撤回，输入退回 followup 队列。
- **撤回是独立动作**：用该消息的 message id 撤（`chat.abort({ sessionKey, runId })`），不停止在跑的回合、也不转成 followup 重放；`After withdrawing a steer from the runtime's queue, sending the same message ID returns a cancellation error` ——要重发必须换新 message id。
- **回执不确定 ≠ 已停**：`An uncertain steering receipt does not stop the active run or its running tools`；要停必须显式取消。
- **"停下来"这类自然语言插话不算停**：`A queued or steered natural-language request to stop work does not confirm that the active turn stopped. Authorized stop commands use the separate cancellation path and report its actual outcome`。
- **顺序与终态**：steering 与 followup 保持原始顺序，结果以随后事件报出；被拒、被取消、消费前被丢弃（含队列溢出）立刻拿终态，不挂在队列里。

来源：docs.openclaw.ai《Steering queue》`https://docs.openclaw.ai/concepts/queue-steering`（284,497 B，2026-12-22 r1527A 实拉）。

## r1527B-3 · 暂停只有三种合法理由：等工作、等用户登录、任务不可能；失败/重试/审批/决策都不算

- **todo 没有 blocked 状态**：暂停是"未完成工作上的条件"，不是生命周期状态 —— 该 todo 仍保持 pending／in_progress。三种字段分工：
  - `waiting_on: {ids, reason}`（todo 级）：等工作已在别处跑完（后台任务或 `await_members`）；
  - `requires_user_auth: {reason}`（todo 级）：等用户登录/2FA/提供你能拿到的凭据，用户处理完用 `null` 清；
  - `cannot_complete: "<reason>"`（goal 级）：目标真的做不到，用 `""` 清。
- **禁止拿这些当暂停理由**：`A failed command, a retry, an approval, or a decision is not a reason to pause`；`requires_user_auth` 只给"agent 自己做不到的认证"。
- **旧字段已废**：`external_blocker`／`completely_blocked` 被移除，老存档按普通可执行 todo 载入，**再发送就直接拒收**并指向新字段。
- **自动催办有止损**：连续两次自动提醒都没调用工具就停止对该请求催办（原始回复不算，工具调用**即使失败**也重置计数），todo 保持开启，新消息或 `/poke` 恢复；催办不授予需要审批的动作权限。
- **暂停只影响自己**：需要登录的 todo 只暂停它自己，同 lane 的独立工作照常可做。

来源：GitHub `1jehuang/jcode`·`docs/HARNESS.md`（SHA `2933e0a5e464319b7811ec21697e33378cb80dcf`，2026-12-22 r1527B 经 GitHub MCP 实拉）。

## r1530C-3 · 别人动了你的会话，通知一次就够：只记账不通知的三类、游标由派生关系自动播种、被通知方自己去拉增量 · 来源：concepts/session-state，r1530 实拉

- **★三件事分开：记账、通知、可取增量**。状态变更写进耐久信号日志（带 actor：human/agent/system），watcher 持有目标游标、**只收一条合并后的"状态已过期"提示**，真正的差异由被通知方用 `changesSince` 自己拉。判据：**通知里塞完整增量 = 又慢又容易过期**，通知只该说"你手上的假设过期了"。
- **★只记账不通知的三类，别重复投递**：子任务完成、子任务失败、历史压缩都只进日志；完成投递另有归属通道，信号日志**绝不重复发**。判据：**同一件事被两条通道通知两次，用户会当成两件事**。
- **★事件只带元数据与一行摘要，永不带消息内容**：日志是横向可读的共享库，正文进去就是泄露面。
- **★版本号 = 该会话日志里的最大序号**，存在能挺过裁剪的 per-session head 上——它是**变更水位**，不是消息条数、不是轮次。
- **★游标由派生关系自动播种，不让父级手工订阅**：spawn 子 agent/子会话时，父的游标自动落子会话的出生版本。判据：**"记得订阅"这种事一定会漏**，能自动建立的边就不要交给人或提示词。
- **★通知绑定物理存储**：每条 watch 记自己 watcher 的 store；换 store 不迁移已排队的通知，旧 watch 要重新注册才恢复。判据：**键相同不等于同一份状态**。
- **★探不清来源就不报**：上游会话格式**无法证明消息来源**时（如只有 v1 表、消息无来源列），宁可不报也不猜——同时会抑制与最近若干条重复的文本以躲开压缩重放。判据：**这条路上"漏报"的代价远小于"误报打断人"**。
- **提升层**：工作流（多 agent 协作的同步）/ 工具（信号日志与游标）。触发词：durable signal log、coalesced stale notice、changesSince、log-only kinds、state version head、cursor seeded at spawn、store-bound watch、conservative detection。

## r1570B-3 · 回调是加速器不是事实源：签收不下发、幂等窗按 ID、上游会丢回调、限流按"谁能伪造"分桶（来源：docs.openclaw.ai `channels/sms`，同上，2026-12-24 r1570B 一手实拉；逐串命中 `Inbound payloads must match the configured accountSid and either fromNumber or MessagingServiceSid. Mismatches are acknowledged but never reach the agent.` / `Repeated MessageSid values are ignored for 24 hours (up to 20,000 per account).` / `Twilio retries 5xx responses but not 429 by default, within 15 seconds overall, so callbacks can be lost.` / `If final delivery state matters, save Message SIDs and poll Twilio's Message resource ... within 12 hours` / `Pending body reads 16 per client address, 64 per account route` / `Set gateway.trustedProxies to include your reverse proxy, so unrelated clients do not share the proxy's limits.`）
- **★不匹配要"签收但不下发"**：payload 的账号与发送方必须匹配配置；不匹配**照样回 2xx**（acknowledged）但永不进 agent。回 4xx 会触发上游重试风暴，回 2xx 又不处理才是正解——"拒绝"和"拒收"是两件事。
- **★幂等按 ID 保留一个窗口**：重复 MessageSid 24 小时内丢弃，上限 2 万条/账号。窗口太短会重放，太长会吃内存，两个数都要写死并记录淘汰策略。
- **★回调必丢，终态要自己拉**：上游默认**不重试 429**、只重试 5xx 且总窗口 15 秒；最终状态重要的场景必须自己存 SID，12 小时后对未到终态的记录主动轮询——回调是加速器，事实源是自己的状态表。
- **★限流按"谁能伪造"分键**：解析失败按客户端地址（300/min/IP）、已接收按发送者（30/min）+ 路由（300/min）、投递回调按路由（3000/min）。反代必须在 `trustedProxies` 里声明，否则所有客户端共用代理的一个桶，一个人打满全体 429。
- **判重**：`签收但不` 0 · `回调会丢` 0 · `主动轮询` 0 · `幂等键保留` 0 · `trustedProxies` 6 处均为配置字段说明。**提升层**：工作流（事件入口三件套）／工具（幂等窗与限流键）。
- 触发词：ack but do not process、idempotency window、callbacks can be lost、poll for final state、rate limit key by spoofability。
## r1571A-2 · 回调通路的可达性要三层同时成立，探活只认"方法错"不认"不存在"（来源：docs.openclaw.ai `channels/mattermost`，2,491 词，2026-12-24 r1571A 一手实拉；逐串命中 `It should return 405 Method Not Allowed from OpenClaw, not 404` / `Do not use localhost unless both run on the same host` / `add its host to Mattermost ServiceSettings.AllowedUntrustedInternalConnections . Use a host such as gateway.tailnet-name.ts.net , not a full URL` / `OpenClaw blocks private and internal IPs by default` / `later messages there need no mention or prefix for 7 days after its last reply` / `Precedence: groups.<channelId> , groups["*"] , the account, then the channel-wide value` / `An edit never starts a reply or runs as a command` / `Triggers already used by other integrations are skipped`）
- **★探活用状态码区分"挂上了"与"没到"**：`curl https://<gateway-host>/api/channels/mattermost/command` 必须回 **405 Method Not Allowed（来自本机）**；回 404 说明请求根本没到处理器（路径写错、反代没转发、或到了别的服务）。一次 GET 就能把三层里的两层证伪，比看日志快。
- **★可达性是三层与门，缺一层就静默不工作**：① 我方允许私有网（`network.dangerouslyAllowPrivateNetwork`，默认禁私有/内网 IP）；② 平台侧允许内部连接（`ServiceSettings.AllowedUntrustedInternalConnections`，写**主机名**不写完整 URL）；③ 地址必须是对方能解析的主机——`localhost` 只在同机成立，公开域名必须真的把该路径反代到本机。
- **★回调地址别靠默认推导**：`callbackUrl` 省略时按 `customBindHost|localhost` + 端口 + 路径推导，多机/容器部署下推出来的是自己以为的地址；部署后必须**实测一次**，把实测结果写进配置而不是靠推断。
- **★"隐式提及"是带衰减期的权限放宽**：bot 在某线程回复后，该线程后续消息 **7 天内免提及/免前缀**即可触发；根贴由 bot 自己发的线程另有 `requireMentionInBotThreads`。优先级链固定为 `groups.<channelId>` → `groups["*"]` → account → channel 全局。放宽要有到期时间与总开关（`implicitMentions.threadParticipation: false`），否则一次回复等于永久授权一个线程。
- **★编辑通道是只读补充，不是新输入**：编辑只在"问题尚未被处理"时可见；**编辑永不启动回复、也不作为命令执行**。把编辑当触发器，等于给了对方一个可反复改写的注入面。
- **★已被别的集成占用的命令要跳过**：注册原生斜杠命令时遇到同名触发器直接让位，不要覆盖——两个集成抢一个命令字，坏的是用户。
- **判重**：`Method Not Allowed` 0 命中 · `405` 0 命中（"探活"类 7 处均为 HTTP 200/健康检查）· `AllowedUntrustedInternalConnections` 0 命中 · `隐式提及` 0 命中。重叠约 5%。**提升层**：工具（部署自检判据）／工作流（三层与门排查顺序）。
- 触发词：405 而非 404、回调三层与门、AllowedUntrustedInternalConnections 写主机名、隐式提及 7 天衰减、编辑不触发。
## r1571B-1 · 回执要"分级声明"：只在落盘后回 200，并用响应头把持久化级别告诉上游（来源：docs.openclaw.ai `channels/line`，1,902 词，2026-12-24 r1571B 一手实拉；逐串命中 `OpenClaw answers 200 only after an event is saved, with the header x-openclaw-delivery-accepted: durable` / `Verification pings, standby-only batches, and errors omit the header. If saving fails, the webhook returns 500` / `After 8 failed attempts the event is dead-lettered as retry-limit-exceeded` / `invalid-event , delivery-side-effects-committed , and authentication-failed (LINE API 401/403) dead-letter immediately` / `A crash during delivery can replay the turn`）
- **★回执语义要写进响应本身**：200 只在**事件已保存**后返回，且带 `x-openclaw-delivery-accepted: durable`；验证 ping、standby 批次、错误**都不带这个头**。上游因此能区分"你真的收了"与"你的网关活着"——比任何文档都硬。
- **★死信要分"可重试"与"不该重试"两档**：通用失败重试，**8 次后**死信为 `retry-limit-exceeded`；而 `invalid-event`、`delivery-side-effects-committed`（副作用已提交）、认证失败（401/403）**立即死信**。判据只有一句：**再试一次结果会不会变**。把认证失败也塞进重试队列，等于用重试把自己封禁。
- **★失败会阻塞同聊天的后续事件**：重试队列在聊天维度排队，一条卡住后面都等。这个副作用必须在队列设计时就承认，否则一处抖动会冻住整条会话。
- **★崩溃可重放**：投递中途崩溃，该轮可能被重放——所以下游必须幂等，回执机制只保证"至少一次"。
- **★凭据文件必须是常规文件**：`tokenFile` / `secretFile` **拒绝符号链接**，顺序为 inline → 文件 → 环境变量（仅默认账号）。符号链接是可替换入口，等于凭据可被换走。
- **★时间边界要显式**：引用机器人最近消息算提及，但**引用"上次网关重启之前"的消息不算**——重启是一条硬边界，跨越它的上下文不予采信。
- **判重**：`durable` 0 命中 · `retry-limit-exceeded` 0 命中 · `符号链接` 3 处均指"路径穿越风险"，未涉及凭据文件拒绝 symlink · `死信` 与 r1570B-3 的幂等窗同层但那条讲"签收不下发"，本条讲"回执分级 + 死信分档"。重叠约 25%。**提升层**：工作流（投递契约）／工具（响应头即状态）。
- 触发词：x-openclaw-delivery-accepted、durable 回执、retry-limit-exceeded、立即死信三类、crash replay。

## r1581C-3 · “已交付”要落成持久标记：重启后不得把同一条最终回复再生成一遍（来源：同上 `releases/2026.12.16`，逐串命中 `Fixes the Gateway generating a command’s final reply again after a restart when it had already handed the reply off for delivery` / `Recovers queued Telegram messages and captioned photos after a Gateway restart interrupts reply preparation, without asking the sender to resend them`）

- **★“交给投递”与“投递完成”之间要有一个持久位**：回复一旦移交给投递队列，就必须写下“这条已经交付”的持久记录；否则进程重启后，恢复流程会把同一请求当成“还没回复”，**再生成一遍**，用户收到两条内容不同的最终回复。
- 两类恢复必须分开：**回复准备被打断（还没交付）→ 恢复并继续，不要求用户重发**；**已交付 → 绝不重生成**。判据：查状态用的是持久位，不是内存里的“我发过了”。
- 落地要点：交付标记与消息内容同一次写入（或同一事务），不能“先发后记”——先发后记在中间崩溃就会重发。
- **提升层：工具（交付幂等标记）／工作流（重启恢复分类）**。触发词：重复回复、重启、交付幂等、恢复队列、已发送标记。

## r1584C-1 · 队列保序要按会话切，且永久失败的消息必须“摘链”否则队头永久阻塞

（来源：docs.openclaw.ai/releases/2026.12.19（Messaging 段首条，130,102 B / 12,087 词，2026-12-24 r1584C 实拉）；逐串命中 `Keeps queued messages in order`／`waits for the earlier message in the same conversation without holding up other recipients`／`A permanently rejected message stops holding up the next one`）

- **实证**：重连或延迟后的重试投递要求保持顺序——**同会话内的纠偏要等前一条先发**，但**不得拖住别的收件人**；且**永久被拒的消息必须从链上摘掉**，否则后一条永远等一个永不来的人。
- **★保序的作用域是会话，不是全局**：全局串行会让一个卡住的会话拖慢所有会话；完全不保序会让纠偏跑到被纠正的内容前面。正确切法是**按会话串行、跨会话并行**。
- **★队头阻塞的唯一正解是“摘链”**：只要队头那条是可成功的，等是对的；一旦判定**永久失败**（不是超时、不是限流，是终态拒绝），必须把它从等待链上移除并把后续放行。否则队列永久停摆且没人报错。
- **★三类失败要分清**：可重试（等/退避）／永久拒绝（摘链并记录）／未知（按重试处理但设上限）。把永久拒绝当成可重试，是最常见的“队列无声卡死”来源。
- **★只对“一起恢复的消息”生效**：新发的直发消息不参与这条保序链——别把恢复流量与正常流量混成一条队。
- **提升层**：工具（队列语义）／工作流（重连后排空）／可复用 Skill（保序三问：按什么切、谁在等、失败的怎么摘）。触发词：queue、ordering、head-of-line、permanent rejection、重连。
## r1585A-2 · 已投递是终态：旧历史晚到只能补空洞，不得把消息重新排回队列

（来源：docs.openclaw.ai/releases/2026.12.11（56,392 B / 4,700 词，2026-12-24 r1585A 实拉），Web UI 段；逐串命中 `delivered messages reappearing in the Chat queue when older history finishes loading after a live update`）

- **实证**：实时更新之后再加载更早的历史，已经投递出去的消息被旧快照重新插回聊天队列，等于“发出去的话又变回待发”。
- **★判据：状态机里“已投递/已确认”是终态，任何回填只能插入未知 id**——不重排、不重插、不改状态；历史永远不能把终态改回非终态。
- **★合并顺序固定**：先按 id 去重，再按时间插空洞；“以历史为准覆盖实时”是错的，实时优先于历史。
- **★与既有条目分工**：历史导入那条管“只补空洞、扫不到报 unknown”（导入范围与证据口径），本条管在线合并的优先级（终态优先于历史）；重叠约 45%，独有增量 >50%。
- **★验收**：造一个“先发消息、再触发旧历史加载”的用例，队列条数不得增加。
- **提升层**：工作流（在线与历史合并顺序）／工具（消息状态机终态）。触发词：已投递终态、历史回填、消息复活、队列重插、实时优先、只插未知 id。

## r1585C-3 · 进度播报不是轮次结束；无事可等时完成通知也不得吞掉最终消息

（来源：docs.openclaw.ai/releases/2026.12.19.md（130,102 B / 12,087 词，2026-12-24 r1585C 实拉），Web UI 段；逐串命中 `Keeps WebChat waiting for a subagent after a progress update instead of asking the model for another reply too soon` / `When there is nothing left to wait for, a completion notice no longer suppresses the final message`）

- **实证**：一次进度更新被当成“这轮说完了”，界面又去问模型要一轮回复；反过来，等不到东西时的“完成通知”又把真正的最终消息压掉。两个方向都错在同一条边界上：**什么算轮次结束**。
- **★判据：进度事件只更新状态，不改变轮次状态机**；只有明确的“本轮产出结束”才允许触发下一轮请求。
- **★判据：等待态要有“还能等什么”的清单**：清单非空就继续等；清单空了，完成通知只负责收尾，**不得抑制已产生的最终消息**。
- **★判据：抑制与触发是一对**——凡是能触发下一轮的事件，都要问一句“它会不会同时抑制最终消息”；只加触发不加抑制检查，就是这条 bug。
- **★验收**：造三条路径——进度更新后仍有子任务、进度更新后无子任务、完成通知先到最终消息后到，三者的最终输出都必须完整且只出现一次。
- **提升层**：工作流（轮次状态机）／工具（事件分类）。触发词：进度播报、轮次结束、过早再问、完成通知、抑制最终消息、等待清单。


## r1586C-3 · 排队事件出队前复检发起方：Gateway 关停或设备失权即作废，不许幽灵执行（来源：openclaw releases 2026.12.11 §Automations and Scheduling（PR #218348）；逐串命中 `Prevents queued system events submitted through the SDK from starting after their Gateway shuts down or the submitting device loses access`）

- 排队 ≠ 已授权：入队时的权限快照到出队时可能已失效（Gateway 已关、设备被撤权）。
- 规则：**出队执行前逐条复检** origin（提交设备/主体）是否仍有效、目标 Gateway 是否仍是同一实例；任一失效即作废并留痕。
- 不能只在入队时校验一次，也不能只在"能力被关闭"时整体作废——那是粗粒度，救不了单条失权。
- 判据：提交后立刻撤掉设备权限，队列里的事件必须全部作废且零副作用。
- 与 r1512A-1（关能力时排队作废不补）分工：那条按能力整体作废，本条按 origin 逐条复检，重叠约 45%。
- **提升层**：工具（队列语义）／工作流（权限变更排障）。触发词：queued system events、submitting device、loses access、出队复检。

## r1587A-3 · 重启后恢复授权要回查发起者当前权限，不能因重启记录缺身份字段判无权（来源：openclaw releases 2026.12.14 §Other Bug Fixes（PR #223728）；逐串命中 `subagents failing to resume after a planned Gateway restart when their original requester still has access but the restart record omits their identity`）

- **缺字段 ≠ 无权**：计划内重启后在途子代理要恢复，旧逻辑拿重启记录里的发起者身份判权，记录没写 identity 就判无权→恢复失败；而此时原 requester 其实仍有访问权。
- **规则**：恢复授权以权威源（当前 ACL／会话归属）为准，重启记录里的身份只是快照提示；快照缺字段时回源查，只有查不到或已失权才拒绝。
- **判据**：两条用例——记录缺 identity 但原 requester 仍有权 → 应恢复成功；原 requester 已失权 → 必须拒绝。
- **提升层**：工作流（重启恢复）／可复用 Skill（恢复授权回查清单）。触发词：重启记录、omits identity、resume 拒绝、回查权威源、缺字段不等于拒绝。

## r1588A-4 · 委托人失权要停掉正在跑的委派工作及它的后台命令；存过的角色不能单独重启工作（来源：openclaw releases 2026.12.20 §Security and Privacy；逐串命中 `Stops delegated work and its background commands when the person they run for loses the required access. / You can also stop work running on your behalf. / a saved chat can’t restart work on your role alone. / Disabled channels and disabled linked accounts do not count.`）

- **撤权的射程要够到「在跑的」，不只是队列里的**：当被代跑者失去所需访问权时，以他名义派出的委派工作**连同其后台命令**一起停；本人也可以主动停掉以自己名义跑的工作。
- **存档不是登录凭据**：从受信代理的访问名单被移除且**再无其他登录途径**时，一个保存过的会话不能凭旧角色单独把工作重启。判定「是否还有别的路」时，**已禁用的通道、已禁用的关联账号不算**。
- **判据**：把「权限撤销」实现成事件而不是只在入口查：撤权时枚举并终止在飞委派 + 后台子进程；恢复执行前重新校验身份来源（访问名单/活动账号/现登 OpenClaw ID）。**与 r1586C-3 分工**：那条管排队事件出队前复检（未开始就作废）；本条管已在跑的工作与后台命令要被打断。**与 r1587A-3 分工**：那条管重启后恢复要回查发起者当前权限（救命）；本条管权限没了要杀停（要命）。重叠约 25%。
- **提升层**：工作流（撤权传播）／工具（在飞任务终止）。触发词：delegated work、background commands、access revoked、trusted proxy access list、saved chat、disabled channel。

## r1600B-7 · 迁移生成的数据源默认是手动同步：不补排期就会静默停更（来源：Dify docs 2026-12-25 r1600-B 实拉 https://docs.dify.ai/en/cloud/use-dify/knowledge-base/upgrade-from-classic.md；逐串命中 `The sources the upgrade creates are set to manual sync, so give each one a schedule if the content should keep refreshing`）

- **事实**（Dify upgrade-from-classic 文档，r1600-B 实拉）：**升级为 Notion 页面和爬取网站创建的 data source 都设为 manual sync（手动同步）**，文档提示「如果内容需要持续刷新，请给每一个补上 schedule」。
- **★判据：迁移出来的集成不会自动继承原来的刷新节奏——同步是事件/排期，不配就不跑**——① 升级/重建数据源后，逐个检查新 source 的同步模式，从 manual 改为定时或事件触发；② 把「N 个源仍为 manual」当成迁移验收的待办，而不是等发现内容旧了再查；③ 同理适用于任何重建后的集成：新对象默认最小配置，原来挂在旧对象上的 cron/webhook 不会自己搬过来；④ 另注意每次同步要重新 embedding 消耗 token，排期频率按更新需要设。
- **★反面**：升级完只测了当时检索没问题就上线 → 源文档后来更新了，知识库永远停在迁移当天。
- **提升层**：工作流（迁移后事件接线）／可靠性（静默停更防护）。触发词：manual sync、sources the upgrade creates、schedule、keep refreshing。

## r1617B-3 · 发前队列放客户端：排队=未 POST 的可编辑草稿，POST 即升气泡；steer≠interrupt，按 harness 如实说明能否中途折入（来源：omnigent-ai/omnigent `docs/QUEUE_STEER_DESIGN.md`，SHA `2764f94bed2920396ad77fa129bca188dd0b845d`，2026-12-26 r1617-B 经 GitHub MCP 实拉；逐串命中 `pre-POST` / `Steer is not interrupt` / `supports_live_message_queue` / `promote-to-bubble` / `client-side queue` 全库 0）

- **问题**：现在消息一按发送就 POST（包括 agent 还在忙时打的 follow-up）并立刻渲染成乐观气泡；runner 把中途消息缓存在 active turn 后面晚点送，但 UI 已认定它发了。后果：不能编辑/删除/重排；看不出“排队中”还是“已发”；同一动作在不同 harness 行为不同（live-queue SDK 可中途 steer，其他下一轮）且没有提示。
- **方案**：把队列挪到客户端，在 POST 之前先持有：`输入 → 客户端队列 “⏱ Queued”（未 POST）→ flush/steer → POST → 气泡`。strip 是 pre-POST 草稿缓冲；气泡是已 POST 在飞。**只要 agent 非 idle（`sessionStatus` busy）就显示 queued**，SDK 与 native 用同一信号。**空闲时 FIFO auto-flush 队首**成下一 turn，打字即可自然续上，无需点按钮。队列按 session 存 `localStorage` 以扛硬刷新（取舍：未发草稿不跨设备同步）。
- **每条消息动作**：edit 拉回 composer（纯客户端，跨导航/刷新保留）；delete 从队列移除；steer 立即 POST（跳过队列，能中途送到就送）；reorder 在会话内拖拽。**Promote-to-bubble 规则**：一旦 POST（flush 或 steer）就升为普通聊天气泡，不是等 agent 消费。发送到被消费之间的间隙是实现细节；strip 不再代表服务端状态，只代表仍可编辑的客户端缓冲，彻底摆脱 consume-timing 依赖。
- **Steer 语义与 harness 真相表**：steer 总是立即 POST；claude-sdk / codex-sdk / pi-sdk 用 runner **live injection**（`_live_response_id` gate）→ 确定。codex-native 在 turn 活跃时用显式 **`turn/steer` RPC**→ 确定（已验证）。claude-native 用 `send-keys` 打进 live pane，TUI 把 paste 折进回复 → 最佳努力、已验证。cursor-sdk / copilot-sdk 缓冲到下一 turn → 否。cursor-native / hermes-native / pi-native / opencode-native / qwen/goose/kimi/kiro/antigravity-native 报告 `supports_live_message_queue=True` 且机制在代码确认，但 mid-response 折入只对 claude-native+codex-native live 验证；opencode-native 对活 turn 用 `delivery:"steer"`、入队用 `delivery:"queue"`。UI 文案须诚实：“现在发送；agent 能折入就折入当前工作”；**不要承诺未验证 native 确定中途到达**。**No runner change required**：所有 native `run_turn` 投递输入后立刻返回（与回复解耦），drain 很快送下一条，app 自行决定如何 steer。
- **Steer 不是 interrupt**：上表所有情况 steer 都**不取消** running turn；消息在 agent 下一个自然断点（当前 tool/step 完后）折入，像原生 Claude 打字一样。SDK 的 `enqueue_session_message` 把消息加到运行会话队列，SDK 在下一个 turn-boundary 呈现，不 teardown。真正取消是 Interrupt 按钮调用 `turn.cancel()`。
- **边角规则**：POST 失败在 promote 后 → 把气泡退回队列（或挂错误徽标）；agent 在编辑中变 idle → 编辑把消息 pin 出 auto-flush 直到重新 commit；native mirror-back → consume/mirror 仍作 **reconcile** 信号（按 id 匹配乐观气泡与真实 transcript 项），避免 native round-trip 双渲染。
- **忙闲信号与 live-injection 门**：SDK busy 来自 `response.created`→`_live_response_id` set，idle 来自 `response.completed`/stream-end；native busy 来自 `UserPromptSubmit` hook，idle 来自 `Stop`/`StopFailure` hook（由 transcript forwarder 转发）。两者都表面化为 `sessionStatus`（绑定 snapshot seed，刷新/跨 tab 正确）。SDK steer 的 `_can_forward = (not _native and not _awaiting_approval and conversation_id in _live_response_id)`——停在 human gate 的 turn 绝不 steer。native 解耦原因：`run_turn` 仅粘贴完 `send-keys` 就返回、`_active_turns` 立刻清，后续消息快速 drain 并贴进仍活着的 pane，app 自己 steer；长自主 native turn 用 `_native_pane_status` 作可靠活性信号（`_active_turns` 已不可靠）。
- **判重与提升层**：`pre-POST` / `Steer is not interrupt` / `supports_live_message_queue` / `promote-to-bubble` / `client-side queue` / `turn/steer` 全库 0；与 r1584C-1（队列保序按会话、永久失败摘链）、r1585A-2（已投递终态不回队）同域互补（本条管发前草稿缓冲与 steer 交互）。**提升层**：工具（排队/升气泡协议）／工作流（能折入就折入，不中断）／可复用 Skill（harness 能力表与诚实 UI 文案）。触发词：client-side queue、Queued、promote to bubble、steer vs interrupt、turn/steer、_live_response_id、sessionStatus、supports_enqueue、localStorage queue。

## r1618C-1 · 侧边栏缓存配置：动态可见性开关、归属作用域、轮询生命周期与不透明游标（来源：GitHub `omnigent-ai/omnigent` `docs/sidebar-cache-configuration.md`，SHA `c08573488bcc2abe985f2d9cf0269ec17abfd3a9`，2026-12-26 r1618-C 经 GitHub MCP 实拉；逐串命中 `sidebarConfig` / `sharedDisplayPageSize` / `inboxIncludesShared` / `pinsIncludeShared` 全库 0）

- **配置对象**：`sidebarConfig` 可运行时动态改变（不是启动常量）。三个布尔默认都为 `true`：`sharedAvailable`、`inboxIncludesShared`、`pinsIncludeShared`。每个开关必须同时作用到 UI 可见性、请求参数、缓存 key/乐观更新/迁移逻辑，不能只隐藏 tab。
- **`sharedAvailable`**：false 时隐藏 Shared，并禁用所有依赖 Shared 的消费者（不请求、不渲染、不轮询）。判据：关掉后网络面板与 React Query cache 里都不应再出现 Shared 的活跃订阅。
- **`inboxIncludesShared`**：false 时 Inbox rows、comments、badge、loading/errors/retry、pagination 全部只看 owned；My sessions 也**不得**再发 `visibility=shared` 的请求（不要用“请求回来再过滤”代替改 query）。此开关不改变 Shared 页面本身是否可进入。
- **`pinsIncludeShared`**：false 时 pins 只请求 `pinned=true&visibility=mine`；pins 缓存、乐观更新与 legacy migration 都要按归属过滤，旧的 shared pin 不可复活。
- **`/v1/me` 未解析时的加载**：身份未就绪也可能先按默认/缓存加载 shared 与 pins；身份解析完成后，同一份已加载数据要在客户端校正归属/可见性，**无需重新发列表请求**，即使 polling 已关闭。判据：模拟身份慢返回，断言 list 请求次数不因身份到达而增加，但展示结果已切到正确归属。
- **轮询生命周期**：默认 Mine 每 60 秒、Shared 每 180 秒 polling。配置设为 `false` 只禁止 timer，**不禁止** initial load、手动 refresh、view-entry fetch。非活动的 Shared 视图停止 polling、focus refetch、reconnect refetch、invalidation 与 pending pagination；重新进入 Shared 立即刷新并恢复原 interval。不要把“停轮询”实现成“卸载数据/永不取数”。
- **展示分页 vs API 分页**：`sharedDisplayPageSize` 仅作用于 Shared 列表首次显示：只渲染 N 行并改为手动 “Load more”；背景刷新保留用户已展开的行数；离开 Shared 或尺寸变更时重置回 N。它不影响 Inbox/pins/agent discovery，也不影响 API 的分页大小。`sessionPageSize` 则同时扩大 Mine/Shared 的 refresh window；`maxRefreshSessions` 默认 100 只限制后续 refresh 的会话数，超出时旧缓存仍保留（不要清空缓存）。
- **游标**：cursor 的 `last_id` 必须原样作为 `after` 回传；只有 `last_id` 与未过滤原始页中的 ID 精确匹配时，才允许做 legacy row-ID 修复；永远不要 decode 游标（它不是 base64/JSON 可推断结构）。
- **验收清单**：① 逐开关翻转断言 URL 查询参数（`visibility`、`pinned`）与缓存归属；② 身份慢返回不增加列表请求；③ polling=false 仍会 initial/refresh/view-entry 取数；④ 离开 Shared 再进入只触发一次立即刷新并恢复 interval；⑤ 展开 2N 行后背景刷新不回缩；离开/改 size 后回 N；⑥ 抓包确认游标原样回传。**判重与提升层**：关键串全库 0；与既有列表/轮询条互补：本条给出配置驱动的状态机边界。**提升层**：工具（缓存归属模型）／工作流（动态开关验收）／可复用 Skill（列表状态检查单）。触发词：sidebarConfig、sharedAvailable、inboxIncludesShared、pinsIncludeShared、visibility=shared、pinned=true&visibility=mine、/v1/me、sharedDisplayPageSize、sessionPageSize、maxRefreshSessions、last_id、after。
