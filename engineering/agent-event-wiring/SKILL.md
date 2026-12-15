---
name: agent-event-wiring
display_name: Agent 事件接线
version: 1.0.0
agent_created: true
module: EI
description: >-
  把"等状态"改成"接事件"的接线纪律：轮询 Agent 状态是缺事件的设计信号（TOCTOU、重复建状态、
  无人拥有的生命周期、静默失败），按写入时点选事件而不是按状态选，没有事件就把事件加进拥有状态的包，
  监听器限在本作用域、失败被记录遏制且不得向正在发布的会话追加。
  当要写"每轮结束后做某事""等 Agent 空闲再动""监听会话变化"这类逻辑时使用。
  触发词：轮询 Agent、whenIdle、turn/end、turn-stopping、pre-step、agent/status、生命周期事件、监听器遏制。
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

