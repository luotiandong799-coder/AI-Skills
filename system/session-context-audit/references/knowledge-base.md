# 知识库镜像

## r1317B-1 · 日志有三种"不存在"：未落盘、半截尾、未收尾的回合不能混读（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/persistence.md`，SHA `73ff865358113648f52848de189b3cad6c7664c2`，2026-12-14 r1317B 经 GitHub 工具实拉全文；逐串命中 `Persistence is best-effort: on resolution the batch is accepted, ordered, and visible to reads on this backend instance, but only a resolved flush promises it survives a crash` / `a session that never materialized before a crash never existed` / `a torn physical tail is never returned` / `complete records recovered from it ... are durably rewritten by the write path before the handle's first new append` / `A log crashed mid-turn ends with an open turn/start and no turn/end` / `Persistence does not truncate or repair it` / `interrupted is the one TurnEndReason no loop emits`；全库 `torn tail` 0 · `持久屏障` 0 · `append 是` 0）

- **★`append` 成功 ≠ 落盘**：append 只承诺"已接收、已排序、本实例可见"，**只有 resolve 的 `flush` 才承诺崩后还在**；"日志里有这条"不等于"当时已持久"，复盘时间线时不能把 append 时刻当持久时刻。
- **★从未物化的会话，崩后根本不存在**：`create` 解析即可被本进程看见，物理物化可以延后；崩溃前没物化过 = 这段历史没有发生过。→ 判据：**"我明明建过这个会话"不能当证据**。
- **★半截尾要丢，帧里已完整的记录要留**：撕裂的物理尾从不返回给读者，写路径在第一次新 append 前截断它；**能从撕裂帧中完整解出的记录会被先持久重写**。→ 判据：**"日志坏了"要分"哪段是半条"与"哪段其实完整"，整段丢弃 = 丢证据**。
- **★回合未收尾是崩溃的正常形态，不是损坏**：崩在回合中会留 open `turn/start` 而没有 `turn/end`；持久层**既不截断也不修**，`interrupted` 是唯一没有任何循环会发出的 `TurnEndReason`。→ 判据：**看到 open turn 先判"崩过"，别判"日志异常"**。
- **分工**：本技能原有节管"字节成本排行与最慢步"；本条管**读日志时的可信度分层**，重叠约 15%。→ **提升层**：工具（审计脚本的三态判定）／工作流（复盘时间线按 append / flush 分开）／可复用 Skill（三问：这条在盘上吗、这段完整吗、这个回合收尾了吗）。触发词：best-effort append、flush barrier、never materialized、torn tail truncation、open turn/start、interrupted TurnEndReason。
