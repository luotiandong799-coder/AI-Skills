---
name: session-context-audit
display_name: 会话上下文体检
version: 1.23.5
agent_created: true
module: SI
modules: SI
description: 本地解析 DSH 会话日志，按「参数+回吐字节」排行工具消耗并定位最慢步与浪费点，输出中文优化建议。适用：查「这次会话花了多少/哪步最烧 token/为何这么慢」。不适用：运行中实时压缩长材料（转 wb-context-compressor）。
---
# 会话上下文体检
## 用法
```powershell
# 最新会话
node ph_ivj21dz3qjmm\skills\system\session-context-audit\scripts\audit.mjs
# 指定会话目录或文件
node ...\audit.mjs "C:\Users\ph_je4qis7qy78t\.dsh\sessions\<会话目录>"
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

## r1318C-2 · 私有重放状态：对齐失败整封丢弃，只在同一实现实例内传递，读不了就降级并记诊断（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/llm-streaming.md`，SHA `5746c4d93b8dc68001a2b53a835d41dcd6c4e542`，2026-12-14 r1318C 经 GitHub 工具实拉全文；逐串命中 `entries whose length does not match the emitted block count discard the whole envelope` / `LlmRuntime passes the state only when the historical provider and target provider are currently registered to the exact same adapter instance` / `other adapters receive the provider-neutral content plus provider/model fields without the private state` / `Durable content stays authoritative` / `a stored state the reading adapter cannot use degrades that one message to provider-neutral conversion with a diagnostic instead of failing the request` / `Replay state is adapter-owned; its split is shared`；全库 `整封丢弃` 0 · `中立内容` 0）

- **★对齐不上就整封丢弃，不做部分采信**：每块条目数必须等于实际发出的块数；不等就丢掉**整个信封**，而不是“能用几条用几条”。→ 判据：**部分采信 = 用错位元数据描述对不上的内容**。
- **★私有状态只在“同一实现实例”内传递**：只有历史产出方与目标消费方当前注册到**同一个适配器实例**时才交私有状态；否则对方只拿中立内容 + provider/model 字段。→ 判据：**跨实例硬塞私有状态 = 让读方解析它没实现的格式**。
- **★持久内容永远权威，元数据只是加速器**：读方用不了这份状态时，**降级为该条消息的中立转换并留一条诊断**，不许让整个请求失败。→ 判据：**元数据读不懂就报错 = 把加速器当成了数据本身**。
- **★“分裂”是共享词汇，两半都不透明**：响应级元数据 + 每块级元数据是公共结构，具体内容归产出方所有；只有这条分裂线是双方都认的约定。→ 判据：**让消费方去解释产出方的私有字段 = 耦合到实现细节**。
- **分工**：r1318A-1 管截断时内容与元数据同删；本条管**对齐失败、跨实例传递与降级诊断**，重叠约 30%。→ **提升层**：工具（信封校验与降级分支）／工作流（跨实例只传中立内容）／可复用 Skill（三问：对齐吗、同一实例吗、读不懂时降级了吗）。触发词：whole envelope discarded、same adapter instance、provider-neutral conversion、durable content authoritative、diagnostic not failure、opaque replay halves。

## r1318C-3 · 用量记账三段不相交：未缓存输入、缓存读写单列、推理已含在输出；总额只在可复算时保留（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/llm-streaming.md`，SHA `5746c4d93b8dc68001a2b53a835d41dcd6c4e542`，2026-12-14 r1318C 经 GitHub 工具实拉全文；逐串命中 `Counts are disjoint: inputTokens is uncached input only` / `cached input is reported separately as cacheReadTokens/cacheWriteTokens` / `billed input is the sum of the three` / `Adapters whose providers fold cache hits into a single prompt total ... subtract them back out` / `reasoningTokens, when present, is informational detail already included in outputTokens; totals must not add it again` / `adapters omit it when unavailable or inconsistent`；全库 `reasoningTokens` 0 · `不相交` 3 处属区间不相交，语境异 · `billed` 8 处属节省率计分口径，语境异）

- **★三段计数必须不相交**：`inputTokens` 只算**未缓存输入**；缓存读/写各自单列；**计费输入 = 三者之和**。→ 判据：**把缓存算进输入 = 同一批 token 记两次账**。
- **★供应商把缓存折进单一 prompt 总数时要反解**：拿到的是“含缓存的 prompt_tokens”就先减出缓存读/写再加回，别直接当新输入。→ 判据：**不反解 = 缓存命中越多，账面输入越虚高**。
- **★推理 token 已含在输出里**：`reasoningTokens` 只是说明性明细，**总额不得再加一遍**。→ 判据：**输出 + 推理相加 = 凭空多出一段成本**。
- **★总额只在“可复算”时保留**：供应商给了精确 total，或能从权威聚合计数器复算，才写 `totalTokens`；拿不到或不一致就**省略**，不许拼凑估算。→ 判据：**估算总额与分项对不上 = 审计表自相矛盾**。
- **★审计先声明口径**：报“这次花了多少”必须说清用的是计费输入、输出还是总额；同一份报告混用两种口径，两次审计就不可比。→ 判据：**口径不写死 = 优化前后无法对照**。
- **分工**：r1318A-2 管紧凑流与单遍读；本条管**用量字段的分解口径**，重叠约 20%；与 `wb-max-token-saver` 的节省率计分口径分工：那边管“分子分母怎么定”，本条管“分项怎么不相交”。→ **提升层**：工具（审计脚本按三段读字段）／工作流（报告先写口径）／可复用 Skill（两问：这段是缓存吗、推理加了几次）。触发词：disjoint counts、uncached input、cacheRead/cacheWrite、billed input sum、reasoning already in output、total only when recomputable。

## r1319A-1 · （全文已下沉 references/knowledge-base.md 同名小节，2026-12-21 r1502C 正文预算下沉）

## r1319C-3 · 价格分两套：路由价做门控、启发式价做替换记账，折叠账必须与追加账同价（全文见 references/knowledge-base.md）
## r1322A-2 · 只记指针不记大对象：改动摘要活在宿主内存、会话释放即没（全文见 references/knowledge-base.md）
## r1322B-1 · 状态选择只有一个落盘窗口：下一次被接受的回合内 pre-step（全文见 references/knowledge-base.md）
## r1323A-3 · 目录消息是会话历史不是世界状态；正文不缓存、只改正文不惊动目录（全文见 references/knowledge-base.md）
## r1323C-2 · 递送目标三态：复用 / 预留后复用 / 每次新建；预留 id 先落盘（全文见 references/knowledge-base.md）
## r1324A-3 · （全文已下沉 references/knowledge-base.md 同名小节，2026-12-21 r1502C 正文预算下沉）

## r1324B-3 · 上下文面三分类：current / shadowed /（全文见 references/knowledge-base.md）
## r1326A-1 · 输出环保留三档：live 超限丢最旧、结算下调到 settled（全文见 references/knowledge-base.md）
## r1328A-2 · 资源工具随 provider 首末开合，连接成功不等于内容入上下文（全文见 references/knowledge-base.md）
## r1328C-3 · 坏一条记录不该拖垮整份数据：权威数据整开失败，派生缓存逐条备份跳过（全文见 references/knowledge-base.md）
## r1329B-3 · 同一载荷只记一处：默认记账可关，结果用事件引用衔接而不是解析文本（全文见 references/knowledge-base.md）
## r1330A-3 · 目录类变化用无载荷通知：先订阅再重读全量，且不污染会话序列（全文见 references/knowledge-base.md）
## r1331B-3 · 目录当必需用户上下文下发、永不进 system prompt（全文见 references/knowledge-base.md）
## r1331C-1 · 账本与运维双通道：运维信号刻意无身份、严重度在采集时预映射（全文见 references/knowledge-base.md）
## r1332C-2 · 迟答走新回合，投影只留 active/settled 两半且不记等待态（全文见 references/knowledge-base.md）
## r1333C-2 · 反馈只挂在"追加来源的助手消息"上，fork 的父反馈不归子（全文见 references/knowledge-base.md）
## r1333C-3 · 反馈词汇是七类固定值，记录即授权释放日志前缀，但永不进模型上下文（全文见 references/knowledge-base.md）
## r1334B-2 · 目标状态只从 `goal/change` 事件派生，重放校验拒绝"尽力恢复（全文见 references/knowledge-base.md）
## r1334B-3 · blocked 是唯一"被问题停住"的相位，reason（全文见 references/knowledge-base.md）
## r1348C-1 · 就地压缩留下"压缩两代"：归档行与当前行合法同名同内容，别当重复删（全文见 references/knowledge-base.md）
## r1348C-2 · 每条消息一个稳定 uid：克隆、压缩、轮转、重发都复制同一个身份（全文见 references/knowledge-base.md）
## r1349A-1 · 最小吸收单位是「一个 exchange=一整轮」，不是单条消息（全文见 references/knowledge-base.md）
## r1349A-2 · 压缩的不对称原则：派生材料可压、事实源不可压；滚动摘要只留最新（全文见 references/knowledge-base.md）
## r1349A-3 · 摘要自身要「碎片整理」，坏 exchange 三次失败后强制跳过（全文见 references/knowledge-base.md）
## r1349A-4 · 增量压缩的验收指标是「占用率」与「批量压缩触发次数」，不是省了多少（全文见 references/knowledge-base.md）
## r1350C-1 · 时间不是会话边界：不活动与日历时间永不轮转，只有显式命令切新会话（全文见 references/knowledge-base.md）
## r1350C-2 · 硬挂起压过软恢复，恢复标记要活到"下一次成功回合"才清（全文见 references/knowledge-base.md）
## r1350C-3 · 崩溃恢复只认"耐久活动回合标记"而不是时间近因，补投与续答互斥（全文见 references/knowledge-base.md）
## r1352A-1 · 压缩要分两层且阈值必须错开：85% 是安全网、50% 才是主压缩（全文见 references/knowledge-base.md）
## r1352A-2 · 估算只能提示不能定案：整段超阈先等一次真实用量，再决定压不压（全文见 references/knowledge-base.md）
## r1352C-4 · 轨迹导出先分"成/败"两条文件，别把失败样本混进训练集（全文见 references/knowledge-base.md）
## r1352C-5 · 导出表的列结构必须"归一化到全集+零默认"，否则下游加载直接崩（全文见 references/knowledge-base.md）
## r1352C-6 · 导出规范化三条：think 块必在、system 保存时重生成（全文见 references/knowledge-base.md）
## r1401B-2 · 会话事件编码一次就记账：留编码字节与字节长度，解码只给要字段的消费者（全文见 references/knowledge-base.md）
## r1401C-1 · 观测面五条硬约束：高基数标签禁入、原始 id 只出哈希、内容只给尺寸（全文见 references/knowledge-base.md）
## r1402A-2 · 观测导出的两条硬规矩：身份与内容同门、截断先脱敏后截断（全文见 references/knowledge-base.md）
## r1402B-2 · 会话读取是"连接绑定"的观测：断连即取消、快照带采样时间（全文见 references/knowledge-base.md）
## r1403A-3 · 重启对账要"凭终态记录"，空客户端进程不是证据；只有按时（全文见 references/knowledge-base.md）
## §r1403C-1 · 跨会话投递的用户回合必须自带"我不是用户"标记（全文见 references/knowledge-base.md）
## r1406A-1 导入 transcript 不是"恢复会话"，而是生成不可信参考副本 · （全文已下沉 references/knowledge-base.md 同名小节，r1452 正文预算下沉）
## r1406B-2 进度视图：省掉什么、留下什么，以及"空选择也成功"（全文见 references/knowledge-base.md）
## r1406C-1 交接载荷是最小集：只带"哪个会话 + 哪个 Gateway"，且要能跨壳直接粘（全文见 references/knowledge-base.md）
## r1409C-1 · 会话级偏好的三态建模：未设 / 显式关 / 显式开（全文见 references/knowledge-base.md）
## r1435A-1 · 撤销记忆有两种相反的错：留住了 vs 删多了（全文见 references/knowledge-base.md）
## r1435A-2 · 人称指代必须绑说话人：按短语分组只有 14.5% 归对人（全文见 references/knowledge-base.md）
## r1435B-3 · 记忆结构本身可以作为搜索对象：候选改动上验证集，只见效才留（全文见 references/knowledge-base.md）
## r1437C-2 · 上下文自管理交给执行模型自己决定"何时整理、留什么、何时回原文"：1M（全文见 references/knowledge-base.md）
## r1439B-4 · 上下文有界时，要同时满足"够推理"和"够回溯"：证据要么留着（全文见 references/knowledge-base.md）
## r1442B-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1452 正文预算下沉）

## r1452B-3 · 条件稀释：长推理里"原题给的条件"会被自己写下的副本挤掉，输出越长越可能错（全文见 references/knowledge-base.md）
## r1502C-1 · 审计回执的证明强度只有三档：enforced /（全文见 references/knowledge-base.md）
## r1503A-2 · 后台产出回灌上下文必须投影成"带来源标签的用户消息"：重放成助手回合（全文见 references/knowledge-base.md）
## r1503C-3 · 主动记忆召回只对"持久且面向人"的会话开放，后台与子代理一律不召回（全文见 references/knowledge-base.md）
## r1567A-3 · 会话"删除"vs"转移"：同 key 新 id＝转移不清绑定；回退用上下文重置、压缩不触发；清理幂等可重试（全文见 `references/knowledge-base.md` §r1567A-3，本行仅留路由）
## r1573A-3 · 续跑权归"拥有会话的运行时"：目录能看≠能续、外部 transcript 不搬家、导入改名不覆盖后续编辑（全文见 `references/knowledge-base.md` §r1573A-3，本行仅留路径）

## r1578B-2 · 旧索引项会挡住检索；修索引只收可验证者，验证不了的原样留档（全文见 references/knowledge-base.md）
