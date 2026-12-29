---
name: agent-event-wiring
display_name: Agent 事件接线
version: 1.18.37
agent_created: true
module: EI
modules: EI
description: 把轮询 Agent 状态改为监听生命周期事件，遵循稳定业务 id、作用域隔离、监听器遏制与可重放契约。适用：实现「等空闲再动/每轮结束回调/监听会话变化」等接线逻辑。不适用：低代码平台 webhook 工作流（转 wb-flow-automation）或普通 bug 调试（转 wb-debug-loop）。
---
# Agent 事件接线
**一句话结论：需要"等某个状态出现再动手"的循环，基本都是缺了一个生命周期事件——把循环换成事件，TOCTOU、重复状态、无人回收三个问题一起消失；事件选错时点，则会把"读到的旧状态"变成"写进错位置"。**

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

## r1345A-1 · 重放型事件族的三条硬规矩：先定稳定业务 id、一个 id 一个（全文见 references/knowledge-base.md）
## r1345A-2 · 只拿到 update 就不造状态：pending 等起点（全文见 references/knowledge-base.md）
## r1345A-3 · 追加一条事件的成本必须是 O(注册数)：前驱用（全文见 references/knowledge-base.md）
## r1345A-4 · 增量失败要降级成"整窗重建 + rebuilt 标记"，且下一次（全文见 references/knowledge-base.md）
## r1347C-1 · 补跑要有"窗口"而不是只有"开/关"：窗口=半个周期夹在 120s–2h（全文见 references/knowledge-base.md）
## r1348A-1 · 蓝图=普通技能+日程声明：安装只登记"建议"，调度永远靠显式接受（全文见 references/knowledge-base.md）
## r1349B-1 · 观察者契约只「报告发生了什么」，行为改写钩子只算兼容、不算可观测（全文见 references/knowledge-base.md）
## r1349B-2 · 生命周期作用域三分：session_end 是「跑一次」的结束（全文见 references/knowledge-base.md）
## r1349C-4 · 四类"状态型工具"越过注册表由 agent 执行器拦截，返回合成结果（全文见 references/knowledge-base.md）
## r1350B-1 · 改写型中间件跑在审批之前：被护栏与审批评估的，正是改写后的那条值（全文见 references/knowledge-base.md）
## r1350B-2 · 行为改写要留"谁改的、改成什么、为什么"三字段，并挂到后续观察者载荷上（全文见 references/knowledge-base.md）
## r1352A-5 · 压缩遥测要无内容可审计：只报决策字段，绝不带正文／摘要／错误原文（全文见 references/knowledge-base.md）
## r1352B-5 · 上报体是最小契约：接收方只能调间隔与等待，响应体永不读取（全文见 references/knowledge-base.md）
## r1358B · OpenClaw HTTP 入口的路由归属：第一个匹配独占、204 不建回执（全文见 references/knowledge-base.md）
## r1400A-2 · 事件订阅的回放上限：null/truncated 两态、游标只作水位线（全文见 references/knowledge-base.md）
## r1409B-2 · 回调的可信边界：签名只证来源、验签对原始字节、去重按源作用域（全文见 references/knowledge-base.md）
## r1445C-3 · 停机开关必须配"证据通道"：看得到伤害的人没有权限、有权限的人没有证据（全文见 references/knowledge-base.md）
## r1494B-1 · 用户中途插话不要取消重来：排进队列，在三个安全注入点并进去（全文见 references/knowledge-base.md）
## r1503C-2 · 两个自动化身份在同一会话里必须设"配对级"限流闸（全文见 references/knowledge-base.md）
## r1504C-1 · 钩子三契约：上下文是观测快照、消息必须在 promise 落定前入列（全文见 references/knowledge-base.md）
## r1505B-1 · 定时任务的四条边界：在网关里跑不在模型里跑（全文见 references/knowledge-base.md）
## r1507C-1 · 钩子订阅键的语义边界：家族订阅会双触发、压缩事件不是家族（全文见 references/knowledge-base.md）
## r1508B-3 · 取消请求不等于取消完成：槽释放不等于旧写者结清，四个身份不可互相替代（全文见 references/knowledge-base.md）
## r1511C-2 · 把"我不会"做成一个工具：兜底升级要带联系方式、要通知到人、要回告用户（全文见 references/knowledge-base.md）
## r1512A-1 · 关掉一个能力时的状态语义：在跑的能跑完、排队的作废不补、定时的漏跑不补（全文见 references/knowledge-base.md）
## r1513B-1 · 投递成败看"可见载荷"，不看"调过发送函数（全文见 references/knowledge-base.md）
## r1513B-2 · 请求头名不敏感、载荷字段敏感——模板渲染空值先查变量归属（全文见 references/knowledge-base.md）
## r1513B-3 · 一次性任务的完成判据与运行时恢复：等"后端执行结束"，容器被停要"复用重启（全文见 references/knowledge-base.md）
## r1513C-2 · "被策略拒绝"不是"执行成功"：隔离运行的空跑要单独记一等状态（全文见 references/knowledge-base.md）
## r1513C-3 · 提醒的时区与归属：按发送者本地时间、告警回它自己的会话、单任务暂停不锁别人（全文见 references/knowledge-base.md）
## r1514A-1 · "没有待办"不是收工理由：yield 前要自检三类 pending（全文见 references/knowledge-base.md）
## r1514A-2 · 游标只在投递成功后才前移：告警失败要保住上一次观察（全文见 references/knowledge-base.md）
## r1514A-3 · 完成态的写入要重试，已完成的任务不许重跑（全文见 references/knowledge-base.md）
## r1515A-3 · 编辑与预览的对象完整性：部分校验失败不落半盘（全文见 references/knowledge-base.md）
## r1516B-2 · 一次性作业必须静态拒绝"需要下一回合"的工具：挂着等一个不会来的回合（全文见 references/knowledge-base.md）
## r1517A-1 · 编辑不改写正在跑的那一轮：改动从下一次生效，运行体与起源会话生命周期解耦（全文见 references/knowledge-base.md）
## r1517A-2 · 可操作按钮由错误的终态性决定：终态不给重试，"已创建"只认调度器确认（全文见 references/knowledge-base.md）
## r1517A-3 · 派生任务归属"提出请求的那个真人"：不是 agent、不是原会话发起者（全文见 references/knowledge-base.md）
## r1519C-2 · 错误处理器的载荷有两种形状：主流程节点失败 vs 触发节点自身失败（全文见 references/knowledge-base.md）
## r1520C-2 · 错误分支按状态码分诊：403 提示权限、404 记缺失、429 延后重试（全文见 references/knowledge-base.md）
## r1521B-1 · 有界智能：LLM 只当"固定检查点里的分类员（全文见 references/knowledge-base.md）
## r1522A-1 · 拆子流程不是拆文件：被调用方是要签契约的边界（输入三模 + 零错误 +）（全文见 references/knowledge-base.md）
## r1522B-2 · 节点"跑成功了"不等于链路对：调 AI 流程要按节点留"上次运行录像（全文见 references/knowledge-base.md）
## r1522C-1 · 常驻 Agent 的五个原语各守一条不变量；真正的坑是"定时直开（全文见 references/knowledge-base.md）
## r1523C-2 · 委派要过两道状态机：先"事务性发件箱"保证派发可靠，再"Dispatch（全文见 references/knowledge-base.md）
## r1524B-1 · 别用"每 5 分钟唤醒 LLM"做监视：先让普通代码比字节（全文见 references/knowledge-base.md）
## r1525A-3 · 常态维护 pass 的设计：定时、无模型、幂等重放、单点失败隔离、宁缺勿猜（全文见 references/knowledge-base.md）
## r1526A-2 · 多 agent 并发同仓：让"读旧"的 agent 自己决定重读（全文见 references/knowledge-base.md）
## r1526C-1 · 事件订阅是"有限租约 + 代际"：续期时重读定义（全文见 references/knowledge-base.md）
## r1527A-1 · 中途插话（steering）的接管语义：回执≠已消费，撤回退回（全文见 references/knowledge-base.md）
## r1527B-3 · 暂停只有三种合法理由：等工作、等用户登录、任务不可能（全文见 references/knowledge-base.md）
## r1530C-3 · 别人动了你的会话，通知一次就够：只记账不通知的三类（全文见 references/knowledge-base.md）
## r1570B-3 · 回调是加速器不是事实源：签收不下发、幂等窗按 ID、上游会丢回调、限流按"谁能伪造"分桶（全文见 `references/knowledge-base.md` §r1570B-3，本行仅留路径）
## r1571A-2 · 回调通路的可达性要三层同时成立，探活只认“方法错”不认“不存在”（全文见 `references/knowledge-base.md` §r1571A-2，本行仅留路径）
## r1571B-1 · 回执要分级声明：只在落盘后回 200，并用响应头把持久化级别告诉上游（全文见 `references/knowledge-base.md` §r1571B-1，本行仅留路径）
## r1581C-3 · “已交付”要落成持久标记：重启后不得把同一条最终回复再生成一遍（全文见 `references/knowledge-base.md` §r1581C-3，本行仅留路由）
## r1584C-1 · 队列保序要按会话切，且永久失败的消息必须“摘链”否则队头永久阻塞（来源：docs.openclaw.ai/releases/2026.12.19（Messaging 段首条，130,102 B / 12,087 词，2026-12-24 r1584C 实拉）；逐串命中 `Keeps queued messages in order`／`waits for the earlier message in the same conversation without holding up other recipients`／`A permanently rejected message stops holding up the next one`；全文见 references/knowledge-base.md §r1584C-1，本行仅留路由）
## r1585A-2 · 已投递是终态：旧历史晚到只能补空洞，不得把消息重新排回队列（来源：docs.openclaw.ai/releases/2026.12.11（56,392 B / 4,700 词，2026-12-24 r1585A 实拉），Web UI 段；逐串命中 `delivered messages reappearing in the Chat queue when older history finishes loading after a live update`；全文见 references/knowledge-base.md §r1585A-2，本行仅留路由）
## r1585C-3 · 进度播报不是轮次结束；无事可等时完成通知也不得吞掉最终消息（全文见 references/knowledge-base.md）
## r1617B-3 · 发前队列放客户端：排队=未 POST 的可编辑草稿，POST 即升气泡（全文见 references/knowledge-base.md）
## r1618C-1 · sidebarConfig 这类动态开关是事件源（全文见 references/knowledge-base.md）
