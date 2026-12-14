---
name: session-context-audit
display_name: 会话上下文体检
version: 1.0.2
agent_created: true
module: SI
description: >-
  给一次 DSH 会话做上下文成本体检：解压会话日志，统计轮次/步数/工具调用，按「参数 + 回吐字节」给工具排行，
  找出最慢的步和最大的上下文浪费，输出可执行的中文优化建议。当用户问"这次会话花了多少""为什么这么慢/这么费 token"
  "哪一步最烧上下文""我该不该删插件/换做法"时使用。本地复刻市场插件 dsh-context 的核心能力，不装插件。
  触发词：上下文体检、token 浪费、会话成本、哪步最慢、工具输出太大、会话复盘、审计这次对话。
---

# 会话上下文体检

## 用法

```powershell
# 最新会话
node D:\腾讯AI\skills\system\session-context-audit\scripts\audit.mjs
# 指定会话目录或文件
node ...\audit.mjs "C:\Users\26719\.dsh\sessions\<会话目录>"
# 机器可读
node ...\audit.mjs --json
```

输出四块：概览 → 工具成本排行 → 最慢的步 → 优化建议。

## 指标怎么读

| 字段 | 含义 | 什么时候算异常 |
|---|---|---|
| 工具「结果」字节 | 工具回吐进上下文的量（含随后被压缩前的原文） | 单个工具 > 200 KB |
| 参数字节 | 调用时写进上下文的入参 | 与结果量倒挂说明在写长脚本而不是让工具算 |
| 推理 / 回复 字符比 | 探索深度 | > 10 倍属于探索型任务，正常；同题反复探索才算浪费 |
| 每步工具调用数 | 串行依赖密度 | > 3 且无并行，检查能否合并 |
| 最慢的步 | 单步墙钟 | 与工具排行交叉看：慢且回吐大 = 首先优化 |

## 判定与处置（按影响排序）

1. **回吐最大的工具** → 收窄输出：`Select-Object -First N`、`grep` 取行、先落盘再读摘要。
2. **调用次数最多的工具** → 合并批量（一次 pwsh 跑多条命令，别拆 5 次）。
3. **最慢步 + 大回吐** → 换实现：远程/大目录场景先采样再全量。
4. **推理远超回复** → 不一定要减；但要检查同一结论是否被重复推导。

## 边界

- 只读会话日志，不改任何文件；日志是 zstd 多帧拼接，逐帧解压才完整。
- 会话日志里**没有** token 计数（usage 不进事件流），这里的「字节」是上下文成本代理指标，不要当成计费数字。
- 结果与 `wb-max-token-saver` 的纪律一致：砍的是浪费，不砍验证、测试、安全检查。

## 脚本要点（改脚本前先读）

- 多帧 zstd：按 magic `28 B5 2F FD` 切帧，逐帧 `zstdDecompressSync`；半帧失败跳过。
- 工具结果关联：`tool/result.data.message.source.callId`（旧版是 `data.toolCallId`），两者都试，否则全部落到 `unknown`。
- 事件类型以 `session.v4` 为准；`step/start` + `step/end` 配对算单步耗时。

## r1317B-1 · 日志有三种"不存在"：未落盘、半截尾、未收尾的回合不能混读（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/persistence.md`，SHA `73ff865358113648f52848de189b3cad6c7664c2`，2026-12-14 r1317B 经 GitHub 工具实拉全文；逐串命中 `Persistence is best-effort: on resolution the batch is accepted, ordered, and visible to reads on this backend instance, but only a resolved flush promises it survives a crash` / `a session that never materialized before a crash never existed` / `a torn physical tail is never returned` / `complete records recovered from it ... are durably rewritten by the write path before the handle's first new append` / `A log crashed mid-turn ends with an open turn/start and no turn/end` / `Persistence does not truncate or repair it` / `interrupted is the one TurnEndReason no loop emits`；全库 `torn tail` 0 · `持久屏障` 0 · `append 是` 0）

- **★`append` 成功 ≠ 落盘**：append 只承诺"已接收、已排序、本实例可见"，**只有 resolve 的 `flush` 才承诺崩后还在**；"日志里有这条"不等于"当时已持久"，复盘时间线时不能把 append 时刻当持久时刻。
- **★从未物化的会话，崩后根本不存在**：`create` 解析即可被本进程看见，物理物化可以延后；崩溃前没物化过 = 这段历史没有发生过。→ 判据：**"我明明建过这个会话"不能当证据**。
- **★半截尾要丢，帧里已完整的记录要留**：撕裂的物理尾从不返回给读者，写路径在第一次新 append 前截断它；**能从撕裂帧中完整解出的记录会被先持久重写**。→ 判据：**"日志坏了"要分"哪段是半条"与"哪段其实完整"，整段丢弃 = 丢证据**。
- **★回合未收尾是崩溃的正常形态，不是损坏**：崩在回合中会留 open `turn/start` 而没有 `turn/end`；持久层**既不截断也不修**，`interrupted` 是唯一没有任何循环会发出的 `TurnEndReason`。→ 判据：**看到 open turn 先判"崩过"，别判"日志异常"**。
- **分工**：本技能原有节管"字节成本排行与最慢步"；本条管**读日志时的可信度分层**，重叠约 15%。→ **提升层**：工具（审计脚本的三态判定）／工作流（复盘时间线按 append / flush 分开）／可复用 Skill（三问：这条在盘上吗、这段完整吗、这个回合收尾了吗）。触发词：best-effort append、flush barrier、never materialized、torn tail truncation、open turn/start、interrupted TurnEndReason。

## r1318A-2 · 紧凑流记录：折叠保留时间戳骨架，展开是验票器，单遍读不算还原（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/llm-streaming.md`，SHA `5746c4d93b8dc68001a2b53a835d41dcd6c4e542`，2026-12-14 r1318A 经 GitHub 工具实拉全文；逐串命中 `Consecutive text, reasoning, or tool-argument deltas for the same block become one record with time0, exact timestamp gaps, and one array entry per original delta` / `removes repeated event envelopes without joining token boundaries or dropping terminal, usage, block, failure, or replay facts` / `expandAssistantStream() strictly checks record keys, member counts, indexes, timestamps, tool-call identity, and lossless JSON` / `snapshot() returns a detached immutable stream` / `answer consumer questions in one pass over the records with early exit` / `a large history costs O(records) per settlement instead of O(members) expansion` / `expandAssistantStream() remains the validating path for records read at a durable boundary`；全库 `紧凑记录` 0 · `expandAssistantStream` 0 · `单遍读取` 0 · `O(records)` 0）

- **★折叠的是信封，不是事实**：同一块连续的文本/推理/工具参数增量并成一条记录，但**保留 `time0`、每段精确时间戳间隔、每个原始增量各占一个数组项**；终态、用量、块边界、失败、重放信息一项都不许被折掉。→ 判据：**压完还原不出 token 级时序 = 压掉了证据**。
- **★展开路径本身就是验票器**：还原时严格校验记录的键集合、成员数、索引、时间戳、工具调用身份、无损 JSON，全过才重建精确时序；快照必须是**脱离的不可变值**，不能是活对象引用。→ 判据：**能展开不等于展得对，校验缺一项就可能在坏记录上静默重建**。
- **★读者按“记录”单遍扫，别按“成员”展开**：首 token 时间、有无可见内容、有无可见文本、最后一块、拼文本等问句，一次遍历记录+早退即可，复杂度是 O(records)；只有**持久边界与需要每个成员的消费者**才走展开验票。→ 判据：**为一句“有没有可见输出”展开整段历史 = 用最贵路径答最便宜的问题**。
- **★记录落在哪要按“有没有对外消息”分**：有对外消息的一次尝试嵌入 `assistant/message`，没有消息的尝试嵌入 `assistant/attempt`；两种都带同一份紧凑流。→ 判据：**只记有消息的那次 = 失败与空转的账全丢**。
- **分工**：r1317B-1 管 append/flush 三态与撕裂尾；本条管**压缩格式、还原校验与读取复杂度**，重叠约 20%；与 `execution-intelligence` r1314A-3 的 `assistant/attempt` 归属重叠约 15%。→ **提升层**：工具（审计脚本改单遍读）／工作流（还原前先跑校验）／可复用 Skill（两问：折掉的是信封还是事实、这条路径是读还是还原）。触发词：compact records、time0 gaps、detached snapshot、strict expand、O(records) early exit、durable boundary。
