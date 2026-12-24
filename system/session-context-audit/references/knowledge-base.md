# 知识库镜像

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

## r1319A-1 · 压缩锁三条硬规：先开锁后收锁留孤儿证据、标记是时间点不是排他容器、旧生命周期的 start 要忽略（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/compaction.md`，SHA `474daa160bdca695eecc937098aee5fa6a44cdd9`，2026-12-14 r1319A 经 GitHub 工具实拉全文；逐串命中 `compaction/start` is appended first, then summarization, the `compaction/summary` record, and the `user/message` replacement all land, and only then `compaction/end` / `turns a crash mid-operation into a detectable orphaned lock` / `The markers are lock time points, not an exclusive container` / `revalidates only its selected positional span` / `An unmatched start before a newer session/end-seed is stale evidence from a prior lifecycle and is ignored` / `returns null without writing when no useful range exists`；全库 `孤儿锁` 0 · `compaction` 0 · `end-seed` 0 · `no-op` 0）

- **★锁括住整个操作，`end` 必须最后落**：`start` 先落，然后摘要、`summary` 记录、替换消息依次落地，最后才 `end`。崩溃发生在中途 → 留下“有 start 无 end”的**孤儿锁**，可被检出，而不是被一条 `end` 谎称已完成。→ 判据：**先释放锁再写结果 = 把崩溃伪装成成功**。
- **★锁是时间点，不是排他容器**：手动压缩在 start 与 end 之间允许无关的空闲注入插进来；手动路径**只重验它选中的那一段位置跨度**是否稳定，两标记之间飘进来的上下文在替换后仍然存活。→ 判据：**按“区间内不许有任何别人”校验 = 白丢合法注入**。
- **★未配对的 start 分两种**：活着的未配对 start 阻塞所有入口；但比更新的 `session/end-seed` 更旧的未配对 start 属于上一生命周期，是陈旧证据，**直接忽略**。→ 判据：**一条陈年孤儿锁永久堵死压缩 = 把历史当现状**。
- **★no-op 不写**：没有安全且有用的区间就返回 `null`，不落 start、不落 summary、不落替换。→ 判据：**为了“跑过一遍”写空记录 = 日志里多一条假动作**。
- **分工**：r1317B-1 管日志三态、r1318A-2 管紧凑流；本条管**压缩过程的锁与生命周期**，重叠约 15%。→ **提升层**：工作流（压缩脚本的加锁顺序与异常退出）／可复用 Skill（三问：锁最后放了吗、期间允许注入吗、这条 start 是哪个生命周期的）。触发词：orphaned lock、lock time points、positional span revalidation、stale start before end-seed、no-op no write。

## r1319C-3 · 价格分两套：路由价做门控、启发式价做替换记账，折叠账必须与追加账同价（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/token-meter.md`，SHA `1aa56a8d2412ee44f1c2cd30123ec0693d54bc7d`，2026-12-14 r1319C 经 GitHub 工具实拉全文；逐串命中 `image occurrences carry the route's declared visual price when the routed adapter declares one` / `Fixed-heuristic tokens for the same message, independent of any route` / `The shadow-price protocol prices replacements with this value so the O(1) projection fold stays in agreement with its own appends` / `Surface order is authoritative; replacement nodes can have higher durable seqs than later positional nodes`；全库 `两套价格` 0 · `heuristic` 0 · `视觉 token` 0 · `计价` 0）

- **★同一节点两个价，各有各的用途**：`tokens` 按当前有效信封的路由定价（声明了图片价的路由，每张图按“视觉 token + 模型可见文本”计；未声明才用固定启发式）；`heuristicTokens` 与任何路由无关。→ 判据：**只留一个价 = 要么换路由后门控失真，要么记账对不上**。
- **★替换记账固定用启发式价**：影子计价协议用 `heuristicTokens` 给替换定价，目的是让 O(1) 投影折叠**与自己追加的那条记录同价**；用路由价记就会在换路由后两边打架。→ 判据：**记账价跟着路由飘 = 折叠账与追加账永久不一致**。
- **★门控读路由价，且路由要随信封解析**：触发、保留、区间选择都读节点路由价；图片是否计价取决于当前路由是否声明，不能全局写死。→ 判据：**门控用固定启发式 = 多图请求被系统性低估**。
- **★位置序是权威，持久 seq 不是**：`nodes` 按位置从头到尾排列，替换节点可以有比它后面节点更大的 seq（同 r1319A-2）。→ 判据：**按 seq 排序当位置序 = 折叠顺序错、账错位**。
- **分工**：r1318C-3 管三段不相交、C-1 管快照可比性、A-2 管跨度记账；本条管**两个价格面与折叠一致性**，重叠约 20%。→ **提升层**：工具（两价字段分开存）／工作流（记账用启发式、门控用路由价）／可复用 Skill（两问：这个价给谁用、换路由后还对得上吗）。触发词：route-priced tokens、heuristicTokens、shadow-price agreement、O(1) fold、positional authority。

## r1322A-2
- **★事件只存指针，大对象由服务现取**：`workspace/changes` 事件体只有 `{ turn }`，摘要用 `summary(sessionId, seq)` 按事件序号现取；差集用 `diff(sessionId, seq, index, signal)` 按文件下标懒算。→ 判据：**把整份 diff 写进日志 = 日志被展示数据撑爆，回放变慢**。
- **★生命周期跟着会话走，别假设“写进日志就等于永久可查”**：摘要只活到 Session 释放；宿主重启后重开的会话，**早期回合没有改动卡**。→ 判据：**宣称“历史改动随时可查” = 跨重启必打脸**；要留就另行落盘。
- **★同回合后发事件替换先前事件**：客户端只保留最新一条，避免一个回合出现两张互相矛盾的清单。→ 判据：**同回合叠加多份摘要 = 用户看到两份都像真的**。
- **★两个事件都不进模型上下文**：`deliverables/presented` 与 `workspace/changes` 都是 log-only，模型看到的是自己那次 `present` 的返回值，不是审计事件。→ 判据：**把展示事件当模型可见事实 = 上下文被重复计费且可能自相矛盾**。
- **★声明式交付只声明、不复制**：`PresentedFile` 的语义是“该文件当前内容仍在原路径”，每个回合**只对最后一次成功的 `present` 结果**追加一次声明；中间态 present 不进交付档。→ 判据：**把中间稿也记成交付 = 交付清单里混进废弃版本**。
- **★对比失败分两级**：超 `diffTimeoutMs` 降级为 `coarse`（整文件按“全替换”呈现）而不是报错；只有**活会话**的快照读失败才抛异常。→ 判据：**超时直接抛错 = 大文件永远看不了差**；**死会话也抛错 = 打开历史就崩**。
- **分工**：r1318B-1 管作用域例外登记、r1319C-1 管测量快照；本条管**log-only 事件与惰性服务的持久边界**，重叠约 20%。→ **提升层**：工具（事件存指针 + 服务按需算）／工作流（交付清单只认最终一次）／可复用 Skill（三问：日志里存的是指针还是对象、会话没了还算不算数、失败是降级还是抛）。触发词：log-only pointer、summary(sessionId, seq)、disposed session、latest replaces earlier、declared not copied、coarse fallback。

## r1322B-1
- **★每个会话事件都必须被回合包住，所以选择只能“等门”**：用户的选择先记成 pending，由**下一次被接受的回合内 pre-step**在派生请求之前落盘；提示准入发生在回合开始之前，**没有写事件的能力**，所以提示阶段做的选择由它开启的那一轮的第一个被接受 pre-step 落盘（第 1 回合第 1 步也算、请求恢复重试也算）。→ 判据：**在准入期硬写事件 = 要么写进日志但没有回合边界、要么直接丢**。
- **★选择从不“顺带续命”**：一个回合的最后一个被接受 pre-step 之后做出的选择，不会强行再开一步，而是留到下一个回合。→ 判据：**改个开关就把回合拖长 = 状态变更在冒充工作**。
- **★四态返回比布尔值信息量大**：`committed`（已落盘）/`queued`（等下一次 pre-step）/`cancelled`（反向 pending 被清、日志本就已是目标态，**不改日志**）/`noop`（目标与已落盘或已 pending 相同）。→ 判据：**只回 true/false = 调用方分不清“已经生效”和“排着队”**。
- **★通知只在“跨状态”时发一条**：落盘时只当**最后一条请求头描述的是另一状态**，才追加一条插件来源的 `user/message` 通知，模型因此恰好在上下文变化时被告诉一次。→ 判据：**每次选择都发通知 = 同一个状态被反复告知，白烧上下文**。
- **★落盘失败不能挡住回合**：append 失败时回合照跑，选择继续 pending 等后续 accepted pre-step；但**回合最后一个 pre-step 之后的选择是进程内状态，进程退出即丢**。→ 判据：**把“没落盘”当“已生效” = 重启后状态回退且没人发现**。
- **★恢复只认日志**：resume、fork、压缩恢复都从日志重建日志态与 pending；客户端只拿到裁剪过的 `{ active, pending }`。→ 判据：**恢复读内存 = fork 出来的会话状态对不上**。
- **分工**：r1314A-3 管 `session/event` 与 `agent/*` 双通道；本条管**回合内事件唯一的落盘窗口与选择四态**，重叠约 25%。→ **提升层**：工具（pending + pre-step 落盘）／工作流（不在准入期写状态）／可复用 Skill（三问：这事件有回合边界吗、能落盘吗、落盘失败了会怎样）。触发词：turn-enclosed event、pending until pre-step、prompt admission cannot append、committed/queued/cancelled/noop、notice only on transition、process-local loss。

## r1323A-3 · 目录消息是会话历史不是世界状态；正文不缓存、只改正文不惊动目录；调用策略加载前后各查一次（来源：同上 `docs/subsystems/skills.md`，SHA `867507467471fddd33d0e6d7c266546d18db8a2a`，2026-12-14 r1323A 经 GitHub 工具实拉全文；逐串命中 `injects the initial durable user-role <system-reminder> at the first agent/pre-step` / `compares the entries and completeness with the newest recognizable visible catalog message in the session log` / `deleting every skill appends an explicit empty replacement` / `Recovery republishes the catalog even when its entries are unchanged` / `If compaction hides every historical catalog message, the next observation re-establishes the current catalog` / `a complete empty view with no prior catalog emits nothing` / `These catalog messages are session history, not World State` / `Full definitions are not cached by the registry` / `Body-only edits therefore change later tool calls without producing catalog messages or rewriting earlier tool results` / `rechecks the policy before returning content`；全库 `目录消息` 0 · `正文不缓存` 0 · `正文热更新` 0 · `两轴策略` 0）

- **★目录只在"变了"时追加一条持久替换**：首个 `agent/pre-step` 注入一条 durable user-role `<system-reminder>`；此后每步把条目与完整性同"会话日志里最新一条可识别的可见目录消息"比对，变了才追加 replacement；**删光技能要追加显式空替换**；**恢复时即使条目没变也重发**；压缩把历史目录消息全藏起来后，下一次观测重建；"完整空视图且此前无目录"则什么都不发。→ 判据：**每步重发目录**＝每步白烧一份清单；**从不重发**＝恢复/压缩后模型还在按已经不存在的技能选。
- **★目录只渲染名字 + 转义的描述**：模型侧目录只有 `name` 与 XML 转义的 `description`（上限默认 500、最小 3），**不含正文、路径、source、provider、路由提示**。→ 判据：**把路径与来源塞进目录**＝目录变长、内部布局外泄、且改一次目录就要重发。
- **★正文永不缓存，正文编辑不产生目录消息**：每次 `get()` 都由胜出 provider 重读；返回的名字与候选不符则拒绝并让该 provider 重发现；**只改正文**会改变后续工具调用，却**不产生目录消息、也不重写早先的工具结果**。→ 判据：**把正文缓存进目录**＝改完技能，模型这一轮用的还是旧正文；**反过来以为改正文会让目录刷新**＝等不到任何通知。
- **★两轴调用策略相互独立，且加载前后各查一次**：`disable-model-invocation` / `user-invocable` 两个键缺省为 true、**四种组合全部保留**，每个 summary/candidate/definition 都带这对布尔值；工具先按目录 summary 拒掉不可模型调用的，再按调用方 cwd 重读完整定义、**返回内容前复核一次策略**；两轴都为 false 的只留给可信的进程内 `get()`。→ 判据：**只在目录阶段过滤**＝调用方换了 cwd 或预设后策略变了没人拦；**把两轴合并成一个"可见/不可见"开关**＝永远做不出"只给人用"的技能。
- **分工**：r1322A-2/B-1 管 log-only 指针与选择落盘窗口；本条管**技能目录消息的生命周期与正文/策略的二次校验**，重叠约 20%。→ **提升层**：工作流（目录随变更发布、随压缩重建）／工具（正文热读、策略复检）／可复用 Skill（三问：目录什么时候重发、正文从哪读、策略查了几次）。触发词：durable replacement catalog、explicit empty replacement、republish on recovery、body not cached、body-only edit no catalog message、two orthogonal invocation flags、policy recheck before return。

## r1323C-2 · 递送目标三态：复用 / 预留后复用 / 每次新建；预留 id 先落盘、失败重试同一会话；缺能力就在保存前拒绝（来源：同上 `docs/subsystems/schedule.md`，SHA `24fd59567e5a85877738702809bec90745846043`，2026-12-14 r1323C 经 GitHub 工具实拉全文；逐串命中 ``new_once` | Reserve a Session id before first delivery, create that exact Session when needed, then store `session` and reuse it. Retries and restart keep the reservation` / `Persist `pendingDelivery.targetSessionId` before creation so a failed attempt retries the same Session` / `An omitted creation target defaults to `new_once`` / `Arming checks inside the management FIFO that it exists, is not archived, and is not a delegated child. Delivery rechecks archived destinations` / `SDK compositions without it reject those requests with `invalid_rule` before saving` / `A created Session joins the Workspace registered at its directory, if any, and takes the task title while untitled`；全库 `new_once` 0 · `递送目标` 0 · `预留会话` 0 · `pendingDelivery` 0）

- **★三态不是"新不新建"，而是"谁拥有那个会话"**：`session` 投给一个**已存在**会话；`new_once` **先预留 id**、首次需要时按这个 id 建、之后改存 `session` 复用，**重试与重启都保留该预留**；`new` 每次新建，但**创建前先把 `pendingDelivery.targetSessionId` 落盘**，失败重试仍打同一个会话。→ 判据：**重试时又新建一个**＝一次失败在用户那儿留下两个半成品会话。
- **★默认是 new_once**：省略创建目标按"建一个并复用"处理，不是每次新建、也不是丢进随便一个会话。
- **★缺能力就拒绝，不许静默降级**：组合里没有会话创建 provider 时，`new` / `new_once` 请求在**保存前**以 `invalid_rule` 拒绝；已有 `session` 目标不受影响。→ 判据：**把"建不出来"退化成"投给现有会话"**＝任务产物跑到别人的上下文里。
- **★目标校验要做两次**：武装时在管理 FIFO 内校验——存在、未归档、**不是委派子会话**；投递时**复查归档**。新建会话按目录加入已注册工作区、未命名期间沿用任务标题；加入或改名失败只记日志、不阻塞投递。→ 判据：**只在武装时查**＝武装后会话被归档，投递仍发进死会话。
- **分工**：r1323A-3 管技能目录消息，r1322B-1 管选择落盘窗口；本条管**投递目标的会话归属与预留/校验时机**，重叠约 20%。→ **提升层**：工具（先落盘再创建）／工作流（重试幂等于同一会话）／可复用 Skill（三问：这目标是三态里的哪种、id 何时预留、校验查了几次）。触发词：session / new_once / new、reserve before first delivery、pendingDelivery.targetSessionId、default new_once、invalid_rule when no provider、arming + delivery recheck。

## r1324A-3 · 摘要投影与全量投影分离：类型标记与运行期键集必须双写一致（来源：docs/subsystems/session-projection.md，SHA 40f8fa71）

- **★两个开关各管一半，缺一就漂**：类型侧的排除标记是**纯类型**（无运行期表示），决定客户端看到的类型；运行期键集由 `wire.summary` 决定（省略＝true）。带类型标记的键必须显式声明 `summary:false`，让两边一致——类型系统**不会替你强制**。
- **★列表行只承载摘要，不承载全量**：列表行承诺的只有摘要键集，全量投影留给"打开会话"的基线。摘要键集由活注册派生，**同一实例保持到注册或释放改变键表**，直接传给已有的带 key 读面即可，不要再造一套摘要专用读接口。
- **★集合按原样使用，列表才复制**：读面的 key 选择既接受显式列表也接受现成 Set；Set 直接使用、只复制列表，避免每行一次深拷贝。
- **★跨格式版本读的开关要"点名信任"**：从缓存读时，只有调用方愿意**点名自己信任哪些键**才开"接受更低格式版本"；更高版本的记录永不服务。行可以陈旧，但绝不错、绝不来自无关日志。
- **分工**：r1323A-3 管目录消息生命周期与正文不缓存，本条管**摘要读面与全量读面的键集契约**；重叠约 20%。→ **提升层**：可复用 Skill（读面分层与键集契约）。

## r1324B-3 · 上下文面三分类：current / shadowed / log-only，位置替换链与引用来源必须分开（来源：docs/subsystems/session-query.md，SHA 1de45c10）

- **★每个事件在折叠后的上下文面里只有三种位置**：`current`（当前模型上下文）、`shadowed`（被后续事件位置替换）、`log-only`（只在原始日志里、从不进模型上下文）。分类用的是与"推导模型历史"同一套折叠转移，不允许另立一套判定。
- **★位置替换链与"被引用为来源"是两种关系，绝不合并**：`replacedBy`/`replacementChain`（从直接替换者一路到最终位置替换者）回答"这条被谁顶掉了"；`sourceEventSeqs`/`derivedEventSeqs`（更早被引用 / 更晚引用它）回答"这条被谁引用过"。同一条事件可以既被替换又被引用，两条链各自独立。
- **★替换执行者自带"被它移除的节点"清单**：当目标事件本身执行了替换，要回带它直接移除的面节点集合——否则"谁删了上下文"只能靠时间差猜。
- **★语义文本的收录面写死**：消息、工具调用/结果、待办、失败/状态明细贡献可检索语义文本；推理块、被拦截的提示、结构事件、流式块**不贡献**——检索命中不能来自模型从没"看见"的内容。
- **分工**：r1323A-3 管目录消息生命周期，r1324A-3 管摘要读面键集，本条管**上下文面的位置分类与两类关系链**，重叠约 20%。→ **提升层**：可复用 Skill（上下文审计三问：这条在哪、被谁顶掉、被谁引用）／工作流（压缩前先分清 shadowed 与 log-only）。

## r1326A-1 · 输出环保留三档：live 超限丢最旧、结算下调到 settled 档并终止流，读者永远拿 lossy 标记而不是报错（来源：deepseek-harness docs/subsystems/jobs.md，SHA d6c0d63a）

- **★保留有两档，不是一档**：运行期按 live 上限截留（默认 262144 字节），**超出即丢最旧字节**；结算时把保留下调到 settled 上限（默认 16384）并**终止流**——环没有独立生命周期，别为它另造清理器/定时回收。
- **★丢字节不等于失败**：读者起点落在保留窗口之前，返回 `lossy: true` 并从**当前保留头部**续读；错误只留给"负偏移/非整数/未知或越权任务"。截断是正常态，报错会逼调用方把正常截断当故障。
- **★`next` 永远落在块边界**：追加整块落地、裁剪只推进块起点，消费方按"块首偏移 + 整块拼接"拼文本；若服务端给半块，下游会**静默重复**同一段文本（不报错、只错内容）。
- **★两套读面互不干扰**：模型消费游标（读后推进）与观察者绝对偏移（不推进）读的是同一批字节；`log` 通道是生产者自述，**只进观察者、永不进模型消费读**。
- **★落盘定位是任务元数据，不是分块元数据**：`spillPaths` 每次泵读刷新、后一次读缺席即表示文件已撤回；它比任何分块活得久——字节被淘汰、gap 块都没了，通知仍能点名完整流在哪。
- **判据**：把"被截断"和"读失败"混成一个错误码，等于让上层无法区分该续读还是该改参数；把保留上限写死在读取侧，等于两处各降一次容。
- **分工**：r1324C-2 管引用快照的省略事实（跨会话预算），本条管**本进程输出环的保留/续读/落盘三元语义**，重叠约 20%。→ **提升层**：工作流（长输出预算与截断可解释）／可复用 Skill（截断三件套：lossy 标记 + 块边界续读 + 落盘定位）。

## r1328A-2 · 资源工具随 provider 首末开合，连接成功不等于内容入上下文：按需读、二进制只给描述（来源：deepseek-harness docs/subsystems/mcp.md，SHA a2a93941）

- **★共享工具的生命周期跟"有没有 provider"，不跟单条连接**：scope 内出现第一个资源 provider 就启用共享资源工具，移除最后一个才撤掉；继承来的 provider 仍算可见。共享工具的注册独立于任何一个 client。
- **★连接失败不等于撤工具**：只要还有一条可见的 client 条目在，连接失败也不移除共享资源工具——否则一次网络抖动会把"能用的读资源能力"整片摘掉。
- **★调用必须点名，不可用就别发请求**：资源调用要显式给已配置的 server 名；共享注册表先在调用方 scope 里解析该名，解析不到直接失败，**不发网络请求**（省掉一次必然超时的等待）。
- **★连上不等于取回**：返回文本进入普通工具历史，但内容**不会因为 server 连上就被拉进上下文**；二进制资源对程序化调用方保留原样，对模型的文本投影只给描述。判定"这次会话为什么这么贵"时，连接数与工具数是噪声，真正要看的是实际读回的字节。
- **判据**：把"接上了"当"已经注入" ⇒ 预算归因全错；把 provider 生命周期绑到某条连接 ⇒ 断线即能力消失。
- **分工**：r1326A-1 管输出环保留，r1324A-3 管投影键集，本条管**资源侧注入的按需性与 provider 生命周期**，重叠约 25%。→ **提升层**：工作流（上下文按需注入）／工具（能力面生命周期）。

## r1328C-3 · 坏一条记录不该拖垮整份数据：权威数据整开失败，派生缓存逐条备份跳过（来源：deepseek-harness docs/subsystems/storage.md，SHA 5a4ba61d）

- **★默认是"整份拒绝"**：打开一份数据时若某条记录过不了 schema，默认**整个 open 失败**（`invalid-record`，并指出是哪张表哪个键）。这是给权威数据的正确默认——宁可起不来，也不要在缺一条的情况下继续用。
- **★派生数据可以逐条降级**：声明 `invalidRecords: 'backup-and-skip'` 后，后端把坏记录的文档挪到一边（`backupRecord`）、把失败原因记进日志、open 继续，并把该记录当作**不存在**。这只适用于"丢了可以重建"的派生数据（典型是投影/缓存）。
- **★降级能力依赖介质**：后端没有 `backupRecord`（没有可挪的单条文档）时，声明也回落到默认的拒绝；全局单例槽永远拒绝，不参与跳过——因为它是单点状态，跳过等于静默清空。
- **★无副作用代价必须写进日志**：跳过不是静默，失败必须带原因落日志；否则"某条数据为什么消失"永远查不出来。
- **判据**：给权威数据开 backup-and-skip ⇒ 丢一条主数据却照常启动，错误被掩盖；给派生缓存用整份拒绝 ⇒ 一条坏缓存让整个会话功能不可用。
- **分工**：r1326B-1 管产物回收、r1328A-2 管资源按需注入，本条管**打开时的记录级容错分档**，重叠约 20%。→ **提升层**：工作流（数据完整性分档）／工具（打开期容错策略）。

## r1329B-3 · 同一载荷只记一处：默认记账可关，结果用事件引用衔接而不是解析文本（来源：deepseek-harness docs/subsystems/commands.md，SHA bc64f1a7）

- **★`recordInput` 默认 true，但领域事件已拥有该载荷时设 false**：命令输入默认进会话日志；若该命令自己的领域事件已经完整承载这份输入，再记一遍就是同一事实两次落库，检索与回放都会重复计入。
- **★成功结果可带 `sourceEventSeq`，指向更早的领域事件**：`command/done` 会持久化同一引用，客户端据此把"命令生命周期"接到"领域投影"上，不必解析 `text`。
- **★引用只挂在成功上**：错误结果没有 sourceEventSeq；想表达失败原因只能靠 `text`，所以错误文案本身就是契约的一部分。
- **★客户端不许靠相邻行推断**：`text` 是给人看的展示，`sourceEventSeq` 才是给机器接的锚点；用"下一行大概就是那个事件"来关联，日志一重排就断。
- **判据**：同一输入在日志出现两次 ⇒ 统计/回放翻倍；用文本当结构化信号 ⇒ 改一句文案就断链。
- **提升层**：工作流（留痕去重与关联）／模型（结构化引用优先于文本解析）。

## r1330A-3 · 目录类变化用无载荷通知：先订阅再重读全量，且不污染会话序列（来源：同上 permission-presets.md，SHA 446bad35）

- **★可选项目录变化只发无载荷通知**：`permission-presets/catalog-changed` 故意不带载荷，消费者必须先订阅、收到后重读 `catalog()` 的全量进程级快照。带载荷的通知一旦漏一条就永久错位；无载荷把正确性压在"每次都重读"上。
- **★目录变化不进会话**：注册或移除 Auto 只发这条进程级通知，不追加会话事件、不发会话投影帧、会话序列号不变；`permissions` 投影只保留 `currentValue`。"有哪些可选"是进程快照，不是对话事实。
- **判据**：把可选项目录塞进会话事件 ⇒ 每接入一个集成就要动一次对话历史，回放和 diff 全被噪声淹没；把通知当增量补丁 ⇒ 并发注册时必然丢条目。
- **提升层**：工具（事件面设计：快照 vs 增量）／工作流（进程态与对话态分离）。

## r1331B-3 · 目录当必需用户上下文下发、永不进 system prompt，通知可丢但状态必达（来源：同上 working-directory.md，SHA 22a79ae1）

- **★目录值以 required user-context 快照给模型**：即使可选运行上下文被整体关掉，这份也照发；每轮 prompt 组装前先 `ensure` 校验一次；**它永不进 system prompt**——随请求变化的是数据，不是稳定指令。
- **★变更通知是"尽力"通道，持久事件才是结果**：每次提交的移动只尝试经普通 Agent inbox 排一条通知，取消或释放可能把它丢掉；但 `workspace-root/change` 已落，下一个被准入的请求一定能拿到当前值。判据：把通知当唯一传递通道 ⇒ 丢一条整轮用旧目录；把目录写进 system prompt ⇒ 破坏提示缓存、旧值黏住。
- **★选中执行主机时快照报该主机的目录**：`host(session)` 读的是上次 `workspace-root/change` 选中的执行主机（它选的是 checkout，不是目录）；项目指令与技能发现读该主机文件，用户全局指令链与已装技能仍留本地——只有当模型不能切主机时，该主机 home 的文件才 join/replace 它们。
- **判据**：按本机路径做项目发现 ⇒ 远程 checkout 上的 AGENTS.md/技能根本读不到；把全局指令也搬去远端 ⇒ 两份指令链叠加冲突。
- **提升层**：工具（上下文注入与宿主选择）／工作流（丢通知后的补偿读取）。

## r1331C-1 · 账本与运维双通道：运维信号刻意无身份、严重度在采集时预映射（来源：deepseek-harness docs/subsystems/session-telemetry.md，SHA 4b99fc8f）

- **★每条出站记录只归两个通道之一**：`ledger` 一条对一条镜像规范会话事件（含 assistant 消息的完整紧凑流与插件合并的自定义类型），`ops` 只装两类"没有日志归属"的信号——`agent-error` 与 `shutdown`；后端把两通道放进不同的 instrumentation scope，互不污染。
- **★ops 记录刻意不带事件序号身份**：它不是账本行而是告警信号，**容忍重复、不能被求和**；只有 ledger 带 `session.id / session.format_version / event.seq` 供接收方去重。身份字段只放最小集，能从 body 还原的一律不复制。
- **★严重度在采集时预映射**：`error` 只给自身结果标志为错的事件（工具消息的 `isError`、回合结束的错误原因）与 `agent-error`，其余默认 `info`，`warn` 留给策略层；接收方零配置即可按 severity 告警。
- **判据**：把 ops 与 ledger 混在一起求和 ⇒ 报错数被重复计；身份字段再从 body 抄一份 ⇒ 两处迟早漂移。
- **提升层**：工具（可观测通道契约）／工作流（告警与审计分流）。

## r1332C-2 · 迟答走新回合，投影只留 active/settled 两半且不记等待态（来源：同上 user-questions.md，SHA bcef2624）

- **★一旦 `continued`，答复只能排队成新 user message**：`answer` Remote 把回复 steer 成 `source=user-question-reply`、`outcome=answered`、payload `answer_to_pending_question` 的用户消息，必要时唤醒 idle agent；对 open/未知 call 返回 false，同一问题已有回复排队则拒 `REPLY_QUEUED`（Host 重启后仍拒），批次不完整或重复拒 `BAD_ANSWER`。
- **★投影只有两半**：`userQuestions` 会话投影把事件折成 `active`（还能答的，按提问顺序）与 `settled`（已结算的，含批次；迟答则该批次只存在这里，因为那次调用自己的结果记的是超时）。等待态、焦点态、deadline **一律不入日志**。
- **★只有 timed 版本被追踪**：只有当 `request/header` 声明了带 `timeout` 的 `ask_user_question` schema 时该调用才进投影；blocking 旧工具从不声明，所以既不进 active 也不进 settled——同一件事有没有被记账，取决于当时声明了哪个 schema。
- **判据**：把答案只写进工具结果 ⇒ 迟答的批次无处可读，历史里只剩一次超时；把焦点/倒计时也写成事件 ⇒ 日志被 UI 状态污染、回放不可信。
- **提升层**：工作流（迟答可追溯）／工具（投影与 schema 门槛）。

## r1333C-2 · 反馈只挂在"追加来源的助手消息"上，fork 的父反馈不归子（来源：同上 feedback.md，SHA 54e81b65）

- **★只有被接受、非空、且来源为 `append` 的 `assistant/message` 才是反馈目标**：替换来源（replacement）、只带 usage 的空消息、非助手消息一律不是目标，报 `target-not-found`。
- **★三个操作自己按 wire `sessionId` 解析活会话**：活着的 continuable 子代理子会话可直接读/评——不经过 Agent 绑定的 lookup（那个 lookup 按设计拒子代理）；解析不到的 id 交给 session controller 恢复，仍失败则返回 controller 的错误码，而不是业务错误。
- **★fork seed 可以带父会话的反馈事件，但 payload 的 `sessionId` 仍是父的**，所以**不会成为子会话的当前反馈**；统计自身反馈时还要排除 `seq < seed_length` 的那段。
- **判据**：按"消息文本相同"判断反馈归属 ⇒ fork 后父子互相污染；用 Agent 绑定 lookup 找会话 ⇒ 子代理的日志永远评不了。
- **提升层**：工作流（评测与学习记录的归属）／可复用 Skill（多会话评分汇总）。

## r1333C-3 · 反馈词汇是七类固定值，记录即授权释放日志前缀，但永不进模型上下文（来源：同上 feedback.md，SHA 54e81b65）

- **★七类 durable 词汇**：`task-result` / `instruction-following` / `product-interaction` / `service-stability` / `resource-cost` / `security-privacy-permission` / `other`；分类与备注都可缺省，**两者都不填的提交仍然有效**——它记录的是"这个人要求审查这个会话"，而这正是授权日志投递的那个动作。
- **★三条反馈事件全是 log-only**：`feedback/message-put`、`feedback/message-delete`、`feedback/record` **永不出现在模型上下文**；记录反馈不触发一次 LLM 请求，也不单独上传，默认随下一次合资格的 DeepSeek 请求作为 session log 后缀带出。
- **★备注只按 UTF-8 字节限额**（Web 组合设 8192），**不做输入时预检**，超限在提交时才报 `note-too-large`；列表保留每条可评消息 id 与当前项，无条数或总字节上限；服务不记录操作者身份，假定可信调用边界。
- **判据**：把反馈当"给模型看的上下文" ⇒ 污染对话并让评分左右回答；把"空提交"当无效 ⇒ 丢掉用户要求审查这一授权信号。
- **提升层**：工具（遥测与反馈门）／工作流（用户反馈驱动的迭代闭环）。

## r1334B-2 · 目标状态只从 `goal/change` 事件派生，重放校验拒绝"尽力恢复"（来源：同上 goal.md，SHA a52ec08f）

- **★每次持久变更是一条 `goal/change` 会话事件，payload 是变更后的完整快照或 clear 的 tombstone**；严格 fold 与持久投影**只从这些事件派生**生命周期，别处写的状态一律不算——完整快照而非 delta，避免"半条补丁"让折叠不可判定。
- **★replay 是硬门不是尽力恢复**：拒绝非正 round、round 空洞、过期 revision、已停相位、超过 `maxGoalRounds`；投影里读到的当前相位必须能被事件重放复现。
- **★`GoalRef{id, revision}` 做 CAS，durable 变更一律 revision+1**；`clear` 保留 tombstone 并把 revision 推进到被清快照之后一步，历史与"已清"这件事都留在日志里。
- **判据**：从投影读相位而不重放 ⇒ 事件被改或被漏写也照单全收；允许 round 跳号 ⇒ 续跑次数可被伪造。
- **提升层**：工作流（事件溯源）／工具（重放校验）。

## r1334B-3 · blocked 是唯一"被问题停住"的相位，reason 一半给机器路由一半给人读（来源：同上 SHA a52ec08f）

- **★blocked 与 paused 不可合并**：blocked 是**唯一**装有 `GoalBlockReason{code, message}` 的相位，`code` 为策略选定的 stable lower-kebab 供路由，`message` 非空给人和模型看；paused 是人类主动停，blocked 是撞上问题。
- **★相位转换图是闭合的**：`complete` 可被新目标替换，其余相位必须 `clear` 或 `resume` 之后才能建新目标——不允许 create 直接覆盖 active/blocked/paused。
- **★edit 是部分替换但运行时校验"至少一个字段"**；create 省略 `maxGoalRounds` 时由服务配置补默认，**调用方的省略与部署的选择分开解析**。
- **判据**：把 blocked 当"没在跑" ⇒ 路由拿不到失败原因，重启后又去重试注定失败的事；允许 create 覆盖 active ⇒ 旧目标的轮次预算与历史被静默丢弃。
- **提升层**：工作流（目标生命周期）／可复用 Skill（长任务状态机）。

## r1348C-1 · 就地压缩留下"压缩两代"：归档行与当前行合法同名同内容，别当重复删（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/session-storage.md`，SHA `f5c4a2568e9a43f5a9c06ebe7c1091cebf61e3d7`，2026-12-15 r1348C 经 GitHub MCP 实拉全文；逐串命中 `In-place compaction archives old rows with active=0 and inserts the retained context as active=1 rows` / `A protected message can therefore legitimately appear in both generations with identical content and timestamp` / `Do not delete these archive rows as duplicates` / `Diagnose duplicate *live* writes using active=1, and check the database's agent as well as the session ID when investigating history that appears to revert`；全库 `两代并存` 1 处为插件热替换契约，压缩代维度 0）

- **★两代是设计，不是脏数据**：旧行 `active=0` 归档、新行 `active=1`；受保护消息可以在两代里**同内容、同时间戳**出现。**删"重复"= 删掉归档代**，之后历史再也回滚不了。
- **★查"重复的活写"只看 `active=1`**：把两代一起数，必然数出双份。
- **★"历史看起来回退"要同时核"库归属的 agent"与"会话 id"**：同名会话在两个 agent 的库里是两份；只比 session_id 会读到另一个 agent 的历史。
- **判据**：压缩后审计"这条消息怎么出现两次" ⇒ 先分代（active 位），再分库（agent）。**提升层**：工具（归档语义）/工作流（历史核对）。触发词：in-place compaction、active=0/1、protected message、archive rows not duplicates、agent + session ID。

## r1348C-2 · 每条消息一个稳定 uid：克隆、压缩、轮转、重发都复制同一个身份（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/session-storage.md`，SHA `f5c4a2568e9a43f5a9c06ebe7c1091cebf61e3d7`，2026-12-15 r1348C 经 GitHub MCP 实拉全文；逐串命中 `message_uid is the durable per-message id (32 hex, uuid4().hex): minted once at a row's first insert and copied by every clone` / `so one logical message keeps one uid while its physical id changes` / `Row-addressed rewrites leave it alone` / `stripped from provider requests` / `absorbed_message_uids is the merge witness` / `tool_call_uids ... because provider tool-call ids repeat`；全库 `message_uid` 0）

- **★逻辑身份与物理行号分离**：uid 在首次插入时生成，**所有克隆路径**（就地压缩代、轮转出的子会话、并发尾克隆、整段替换重发、导入导出）都复制它；行号变、身份不变。
- **★行地址改写不动 uid，发给 provider 的请求里要剥掉**：内部 id 不该进模型上下文。
- **★合并要留"见证"**：被折进本行的 uid 列成清单（交替修复的用户/助手合并、压缩的在飞重述与锚点折叠、相邻用户合并），幸存者保留**第一个成员**的 uid——否则事后无法回答"这行吞了谁"。
- **★工具调用 id 会重复，所以要按"每次出现"给 uid**：同一响应内重复的 id 共享一个 uid；两次助手轮折叠后，一个 id 映射成 uid **列表**，按调用顺序；工具结果行存配对值。原始 `tool_calls` JSON 不许改。
- **判据**：上下文引擎/记忆/审计要按消息做状态 ⇒ 键必须是 uid，**不能用行号、时间戳或 provider 的 tool id**。**提升层**：工具（消息身份）/工作流（跨代记账）。触发词：message_uid、物理 id 变身份不变、absorbed_message_uids、tool_call_uids、按出现次数的 id。

## r1349A-1 · 最小吸收单位是「一个 exchange=一整轮」，不是单条消息（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/micro-compaction.md`，SHA `3c3f3190862b4499b01868cf3ae260a307317615`，2026-12-15 r1349A 经 GitHub MCP 实拉全文；逐串命中 `an exchange is one full agent turn: an assistant message together with its tool results and any follow-up assistant iterations, up to the next user message` / `one exchange per turn` / `a full turn is always bounded by user messages on both sides` / `taking the whole turn (rather than a single assistant+tools group) also keeps the transcript's role alternation strictly valid`）

- **★切分口选在「整轮」而不是「单条消息」或「单次 assistant+工具组」**：一个 exchange 从 assistant 消息起，含它的工具结果与后续 assistant 迭代，止于**下一条 user 消息**。工具密集任务里 token 大头在工具输出（"一次文件读取或命令输出就压过周围散文"），所以按整轮吸收才真有回收量。
- **★整轮边界同时解决协议合法性**：摘要 marker 是 assistant 角色，整轮两端必被 user 消息夹住，角色交替不会被打断；按"半轮"切就会造出连续两条 assistant。
- **★每轮只吸收一个 exchange，单轮成本有界**：会话再长，每回合的压缩账单都是常数，不会因为历史变长而膨胀。
- **判据**：要"分片压缩历史"时，先问**分片边界是不是完整回合**——按消息条数或按 token 数硬切，必然会切出半轮、破坏交替、让后续注入对不上位。**提升层**：工作流（历史切分）／可复用 Skill（压缩器切分口）。触发词：exchange 粒度、整轮边界、role alternation、一轮一吸收、工具结果才是大头。
## r1349A-2 · 压缩的不对称原则：派生材料可压、事实源不可压；滚动摘要只留最新 marker（来源：同上 `micro-compaction.md` 实拉；逐串命中 `Your messages are never compacted` / `walks straight past user messages` / `compact the derived material, keep the source of truth` / `cannot be reconstructed from the work that followed` / `only the newest marker is kept` / `Earlier markers are strictly redundant` / `flagged display_metadata.model_only` / `every display projection (resume, paged history, prompt timeline) skips the join, so a resumed session shows each input exactly once`）

- **★user 消息永不进摘要，从 assistant 消息起算**：assistant 产出大多是"做了什么"的叙述（读了这文件、跑了那命令、得到那结果），压成"它这样做的"几乎不损失；用户的指令是**一切派生物的源头**，压丢就无法重建——把"用现有 retry helper，别新建"改写成"处理了重试逻辑"，正是 agent 六轮后自信地做反事的成因。
- **★代价要认**：user turn 会累积、永不吸收，形成"中部最小能到多小"的硬下界；常贴 10–20K token 长 prompt 的人，这份重量是**设计上永久留在上下文里的**。
- **★滚动摘要只保留最新一个 marker**：摘要是累积的，旧 marker 严格冗余；留着会堆出近乎重复的副本，每份各带标题与结束标记脚手架，结果是 transcript **每轮变大而不是变小**。
- **★删 marker 造成的"两侧 user 相邻"要合并成一行，并打 `model_only` 标**：显示层（resume、分页历史、prompt timeline）必须跳过这次 Join，否则用户会看到自己的输入出现两次。
- **判据**：压缩后"用户抱怨我明明说过"⇒ 先查用户消息是否被卷进摘要；压缩后上下文**越压越大**⇒ 查是不是留下了历史 marker 副本。**提升层**：工作流（压缩边界）／可复用 Skill（摘要累积策略）。触发词：user 消息不可压、source of truth、只留最新 marker、model_only、输入显示两次。
## r1349A-3 · 摘要自身要「碎片整理」，坏 exchange 三次失败后强制跳过（来源：同上 `micro-compaction.md` 实拉；逐串命中 `defrags` / `crosses a token threshold (2000 by default)` / `re-summarizes the running summary itself` / `rewritten in place` / `Defrag never touches the transcript's structure` / `If the same exchange fails three times in a row, the cursor is advanced past it anyway` / `one bad exchange would be retried on every single turn forever` / `Those skipped messages stay in the transcript and get picked up by the next batch compaction`）

- **★累积摘要会"变胖"，要设自身阈值再压一次**：滚动摘要越过 **2000 token**（默认）时，下一趟不吸新内容，只把**摘要本身**重写成一份更紧的新摘要，就地替换 marker。碎片整理**只处理摘要文本**，不吸收/拼接任何消息，游标不动，user turn 不动——所以"用户消息不可压"的保证在 defrag 期间依然成立。
- **★防死循环的硬规则**：同一个 exchange 连续失败 **3 次**后，游标**照样强制推进**越过它；否则一个坏 exchange 会在之后每一轮被无限重试。被跳过的消息留在 transcript 里，交给下一次批量压缩收尾。
- **★摘要器指令要内置两条**：合并新材料的决策、需求、文件路径与未决问题，丢掉已无关细节，保持既有结构；遇到凭据一律替换为 `[REDACTED]`。
- **判据**：压缩后"摘要越来越长、越来越重复"⇒ 缺 defrag 阈值；"每轮都在重试同一段、永远压不动"⇒ 缺失败计数与游标推进。**提升层**：可复用 Skill（压缩器可靠性）／工作流（长会话止损）。触发词：defrag、摘要膨胀、2000 token、三次失败跳过、坏 exchange 重试循环。
## r1349A-4 · 增量压缩的验收指标是「占用率」与「批量压缩触发次数」，不是省了多少 token（来源：同上 `micro-compaction.md` 实拉；逐串命中 `judging it on tokens saved will undersell it` / `occupancy_pct` / `as a share of the compaction threshold` / `The second number is how many batch compactions actually fired` / `Inserting the summary marker carries a fixed ~400 tokens of scaffolding` / `A first pass showing tokens_delta: +330 is not a malfunction` / `From the second pass on, the marker is replaced rather than added` / `The break-even is normally the second or third pass` / `judge the feature on a session's trajectory, not on one turn`）

- **★主指标 = 占用率**：`occupancy_pct = tokens_after / 压缩阈值`。稳定在 ~40% 表示还有余量继续跑；爬到 90% 就是要停顿的前兆。**次指标 = 批量压缩实际触发了几次**，理想值是 0。会话"账面上没省 token"也可能在这两项上是明显赢家。
- **★首趟通常净增，别误判成故障**：插入摘要 marker 带固定约 **400 token** 脚手架（压缩前言 + 历史标题 + 结束标记），首趟只抵一个 exchange，`tokens_delta: +330` 属正常；**从第二趟起 marker 是替换而非新增**，脚手架已付过，盈亏平衡一般在第 **2–3** 趟。
- **★回收只在尾部预算之上才发生**：尾部保护窗口（示例 64,000 token，占 40K 窗口的 16%）以内几乎全是受保护内容，早期会话**出现 0 趟是合法的**。实测 equilibrium：连续两趟都是 84→80 条消息，期间新增 4,841 token、回收 4,395。
- **★遥测必须无内容**：每趟只发一行 JSON（outcome、tokens_before/after/delta、occupancy_pct、threshold、context_limit、exchange_tokens、rolling_summary_tokens、passes_total、tokens_saved_total、duration_ms），不含任何 transcript 正文；窗口未解析时 `occupancy_pct` 为 null 而不是去同步探测 `/models`——**遥测永远不许成为挡回合的东西**。
- **判据**：想证明压缩"有用"却拿单轮 token 差值说话 ⇒ 结论必然错；要判就拉**整个会话的轨迹**看占用率是否走平。**提升层**：工具（遥测口径）／工作流（压缩验收）。触发词：occupancy_pct、batch compactions fired、首轮 +330、break-even 第二三趟、按轨迹不按单轮。

## r1350C-1 · 时间不是会话边界：不活动与日历时间永不轮转，只有显式命令切新会话，长历史交给压缩（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/gateway-session-lifecycle.md`，SHA `e33b6c2c61440130d700938896b400ce2973720b`，2026-12-15 r1350C 经 GitHub MCP 实拉全文；逐串命中 `Inactivity and wall-clock time never rotate a conversation` / `/new and /reset create an explicit boundary; context compression continues to manage long histories` / `Legacy timer configuration is ignored` / `It never ends a transcript because of inactivity or the time of day`；全库 `resume_pending` 0）

- **★轮转与压缩职责分离**：长历史由压缩管理，"换一段新对话"只由 `/new`、`/reset`（以及显式挂起、崩溃恢复）决定；空闲时长与"跨天"都不构成边界，旧版按时间自动重置的配置被直接忽略。
- **★为什么必须这样**：按时间轮转会让"昨天聊的事今天问"必然断片，而且用户看不见边界在哪；压缩则是有损但连续的。**判据：期待"这个话题明天还能接着说"，就不能让时间参与轮转。**
- **★资源回收 ≠ 会话结束**：缓存驱逐、空闲 TTL、WebSocket 孤儿回收只释放内存，transcript 保持可恢复；真正的 teardown 只留给会话边界与关停。
- **判据**：早上第一句话"接不上昨晚"⇒ 有定时轮转；空闲一会儿回来上下文清空 ⇒ 把资源回收当成了会话结束。**提升层**：工作流（会话边界语义）／可复用 Skill（压缩与轮转分工）。触发词：inactivity never rotates、explicit boundary、legacy timer ignored、long histories via compression。

## r1350C-2 · 硬挂起压过软恢复，恢复标记要活到"下一次成功回合"才清（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/gateway-session-lifecycle.md`，SHA `e33b6c2c61440130d700938896b400ce2973720b`，2026-12-15 r1350C 经 GitHub MCP 实拉全文；逐串命中 `suspended=True → always force-reset (hard wipe)` / `resume_pending=True → preserve session_id (soft recovery)` / `Will NOT override suspended=True` / `The marking is not cleared here — it survives until the next successful turn completes` / `If the resumed turn is interrupted again, the resume_pending flag remains set, and the next restart will retry` / `3 retries → suspended`）

- **★两个状态方向相反，优先级固定**：`suspended` 是"强制新会话"（用户主动停止或卡死升级），`resume_pending` 是"保留同一会话继续"（重启/排水超时后的恢复）。同一会话两者同时在 ⇒ **挂起赢**，恢复标记绝不覆盖硬挂起。
- **★恢复标记的清除时机是"下一次成功回合返回之后"**，不是"下次被读到"：读到时只保留 session_id 与原 transcript，标记继续留着；这样恢复的回合**又被打断**时，下一次启动还会再试一次。
- **★重试要有终点**：连续 3 次以上重启仍在同一会话里活动 ⇒ 升级为挂起，给用户一个干净起点，而不是无限复活卡死的会话。
- **判据**：用户按了停止却又自动续上 ⇒ 优先级写反了；恢复标记一读就清、第二次崩溃后无人再管 ⇒ 清除时机错。**提升层**：工作流（恢复状态机）／可复用 Skill（恢复语义检查表）。触发词：suspended vs resume_pending、hard wipe、preserve session_id、clear after successful turn、3 restarts then suspend。

## r1350C-3 · 崩溃恢复只认"耐久活动回合标记"而不是时间近因，补投与续答互斥（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/gateway-session-lifecycle.md`，SHA `e33b6c2c61440130d700938896b400ce2973720b`，2026-12-15 r1350C 经 GitHub MCP 实拉全文；逐串命中 `It acts only on durable active-turn markers, never on recency` / `The marker is set when a turn starts and is held until the final reply is in the delivery ledger` / `The turn is not regenerated` / `A turn already in the ledger is redelivered by the ledger sweep, which also clears any resume_pending for that session, so it is never both delivered and re-answered` / `compared as epoch seconds`）

- **★判"有没有欠用户一条回复"，靠回合开始置的标记，不靠"最近有活动"**：崩溃前刚活跃过但已答完的会话不受影响；只有标记还在，才说明有回合没走完。
- **★标记存续到"最终回复进了投递台账"才释放**，于是启动时看到标记只有两种分流：① 回复已落盘但没投递 → 记为无主台账行、**补投一次且带"已恢复的回复"提示、绝不重新生成**；② 没有回复落盘 → 置恢复标记，自动续答一次。
- **★同一回合不允许既补投又重答**：台账 sweep 重投时会同时清掉该会话的恢复标记——两条通道必须由同一处裁决，否则用户收到两遍。
- **★时间要按 epoch 比较**：标记时间以带时区的 UTC 存、读时按秒比较，换时区/换容器不会把新标记误判过期、也不会把上一回合的回复认成本回合的。
- **判据**：重启后同一条回复发了两遍 ⇒ 台账与续答没有互斥；跨时区部署后"新鲜回合被判过期" ⇒ 时间没按 epoch 比。**提升层**：工作流（崩溃恢复分流）／可复用 Skill（补投与重答互斥判据）。触发词：durable active-turn marker、never on recency、not regenerated、ledger sweep clears resume_pending、epoch seconds。

## r1352A-1 · 压缩要分两层且阈值必须错开：85% 是安全网、50% 才是主压缩（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/context-compression-and-caching.md`，SHA `a338d3e786870e261693cf81d7c2d7c21f43a4c6`，2026-12-15 经 GitHub MCP 实拉全文）

- **★两层的职责不同，阈值故意不相等**：网关侧会话卫生（pre-agent，进 agent 之前跑）钉在 **85%**，专门兜"隔夜堆积、跨轮暴涨"这类逃过 agent 自身压缩的长会话；agent 内压缩在 **50%** 主跑，因为它手上有真实 usage。把网关阈值也设成 50% 的后果是长会话**每个回合都先被提前压一次**，这条是被回退过的实测结论。
- **★度量来源有优先序**：真实 API 上报 token → 会话行上持久化的 usage 锚点（真实数 + 之后追加部分的粗估）→ 字符粗估。前两者都不可用才退回粗估。锚点让"网关重启后重读历史"不必重新估全量。
- **★触发还有最小长度门槛**：`history` 少于 4 条不压，避免开头就把唯一上下文压没。
- **判据**：长会话每开口一次就被摘要 ⇒ 两层阈值相等；刚开聊就被摘要 ⇒ 缺最小长度门槛。**提升层**：工作流（上下文治理门禁）／工具（阈值配置）。

## r1352A-2 · 估算只能提示不能定案：整段超阈先等一次真实用量，再决定压不压（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/context-compression-and-caching.md`，SHA `a338d3e786870e261693cf81d7c2d7c21f43a4c6`，2026-12-15 经 GitHub MCP 实拉全文）

- **★锚点按内容指纹绑定，跨进程可用**：锚点认的是"被计价的那份 transcript"的指纹，所以网关每回合从库里重读历史、`--resume` 起新进程都能认回同一份；压缩、会话重置、原生压缩会清锚点。
- **★无锚点时（首请求／回退重发／编辑重发）整段粗估超阈，只等一个请求**：`should_defer_preflight_to_real_usage`——估算再大也不证明这次请求会失败。压缩后同样挂一次"看一个响应"的闩，即使该响应没带 usage 也照样消耗掉。
- **★等待不是禁用**：真实用量已超阈、或 provider 明确报上下文溢出，仍立刻压；恢复仍受"尝试预算 + 无进展守卫"约束，不会变成无限重发。粗估只在缺 usage 的回退路径上继续承担触发。
- **判据**：按粗估 120% 就硬压、结果请求本来过得去 ⇒ 误压；"等一次"之后永远不再压 ⇒ 把 defer 当 disable。**提升层**：模型（证据优先于估算）／工作流（压缩前置门）。

## r1352C-4 · 轨迹导出先分"成/败"两条文件，别把失败样本混进训练集（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/trajectory-format.md`，SHA `e22a08bad0dc60bb0b05f3f68fca95acffa8c09c`，2026-12-15 r1352C 经 GitHub MCP 实拉全文；逐字命中 `Conversations that completed successfully (\`completed=True\`)` / `Conversations that failed or were interrupted (\`completed=False\`)` / `Filter to successful completions only` / `Samples with zero reasoning across all turns are automatically discarded`）

- **★落盘即分流**：成功会话写 `trajectory_samples.jsonl`，失败/中断写 `failed_trajectories.jsonl`，每条带 `completed` 布尔。混在一个文件里，下游只能靠二次过滤补，而"过滤漏了"会把半截对话当完整样本喂进去。
- **★失败样本不是垃圾，是负样本**：单独成文件既保住训练集纯度，又留下排障与强化学习用的失败分布；批跑输出另写每批一份（带 `prompt_index`/`metadata`/`api_calls`/`toolsets_used`）。
- **★零推理样本自动丢弃**：全程没有任何推理轨迹的样本在批跑阶段直接剔除，理由是不污染"教模型怎么想"的数据集；这与"每轮必须留 think 块"是配套的两面。
- **判据**：数据集里混着中断对话 ⇒ 没做成功/失败分流；训练样本大量无思考 ⇒ 没设零推理剔除。**提升层**：工作流（样本导出流水线）／可复用 Skill（成/败分流约定）。触发词：trajectory_samples、failed_trajectories、completed flag、drop zero-reasoning。

## r1352C-5 · 导出表的列结构必须"归一化到全集+零默认"，否则下游加载直接崩（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/trajectory-format.md`，SHA `e22a08bad0dc60bb0b05f3f68fca95acffa8c09c`，2026-12-15 r1352C 经 GitHub MCP 实拉全文；逐字命中 `normalized to include ALL possible tools` / `with zero defaults` / `ensuring consistent schema across entries for HuggingFace dataset loading` / `preventing Arrow schema mismatch errors`）

- **★计数表按"全工具名 × 零默认"铺满**：`tool_stats`/`tool_error_counts` 的键不是"这次用到的工具"，而是**全部可能工具**，没用到的补 `count/success/failure = 0`。
- **★原因是列式加载器要 schema 一致**：同一批 JSONL 里某条少一个键，HuggingFace/Arrow 就会因为列集不齐报 schema mismatch——数据没错，是**形状不齐**。宁可多写零行，不留缺口。
- **★统计口径要能分层读**：单工具内 `count = success + failure`，跨条可求和；`toolsets_used` 记"这一条动过哪些工具集"，与逐工具计数分开，避免把"用过"和"调用次数"混成一个维度。
- **判据**：批量加载报 Arrow schema mismatch ⇒ 有键缺失；成功率算出来分母对不上 ⇒ 没按 count=success+failure 校验。**提升层**：工具（导出表结构）／可复用 Skill（计数表归一化模板）。触发词：tool_stats、zero defaults、schema mismatch、count=success+failure。

## r1352C-6 · 导出规范化三条：think 块必在、system 保存时重生成、多工具调用合并成一轮（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/trajectory-format.md`，SHA `e22a08bad0dc60bb0b05f3f68fca95acffa8c09c`，2026-12-15 r1352C 经 GitHub MCP 实拉全文；逐字命中 `Every \`gpt\` turn is guaranteed to have a \`<think>\` block` / `If no reasoning was produced, an empty block is inserted` / `generated at save time (not taken from the conversation)` / `Multiple tool calls in one assistant turn produce multiple \`<tool_call>\` blocks` / `All tool results following an assistant message are grouped into a single \`tool\` turn`）

- **★推理归一到一个标签**：原生 thinking 字段、`REASONING_SCRATCHPAD` XML 一律转成 `<think>…</think>`；**没有推理就插空块** `<think>\n</think>`，保证每轮形状一致——下游按"有无 think 块"切分时才不会错位。
- **★系统提示在保存时按模板重生成，不抄会话里那份**：模板负责 preamble、`<tools>` 工具定义、`FunctionCall` schema、调用示例；会话里的 system 是运行时产物（可能被临时改写），写进数据集就污染了。
- **★工具调用与结果按"一轮一组"归一**：同一 assistant 轮的多条调用合成多个 `<tool_call>` 块；其后所有结果按**位置**对应父轮 `tool_calls` 顺序，合并进**单条** `tool` 轮，内容像 JSON 就解析成对象而不是塞字符串。
- **判据**：某轮没有 think 块导致切分错位 ⇒ 没插空块；结果与调用对不上号 ⇒ 按名字而非位置匹配；数据集 system 里混着临时提示 ⇒ 直接抄了会话。**提升层**：工具（导出转换器）／可复用 Skill（归一化规则表）。触发词：think block guaranteed、system regenerated at save、grouped tool turn、positional match。


## r1401B-2 · 会话事件编码一次就记账：留编码字节与字节长度，解码只给要字段的消费者；编码不等于授权（来源：docs.openclaw.ai `refactor/transcript-event-bytes.md`，8,334 B，2026-12-17 r1401B 实拉；逐串命中 `Encode the canonical event once, preserving property order, text, and existing storage semantics` / `Keep a small record with session identity, sequence, parent, kind, encoded JSON, and byte length` / `Decode only for consumers that need message fields` / `Do not eagerly build both object and byte graphs for forwarding` / `Authorize each history page or subscriber using current owner-held facts before sending` / `Encoded content never certifies disclosure authority` / `A complete frame can be shared only when audience, sequence and recipient stamps match` / `A transfer detaches the sender’s buffer: do not transfer the actor’s retained buffer` / `There is no independent cache, freshness probe, or second transcript authority`；全库 `encode once` 0 · `按字节长度` 0 · `重复序列化` 0）

- **★记账单位是"编码后字节 + 长度"**：入站归一化后只编码一次，保留 (session, seq, parent, kind, bytes, byteLength)；消费者要字段才解码——"再 stringify 一次量大小"等于把同一事件序列化两遍。
- **★编码完成不等于已授权**：每页历史、每个订阅者在发送前都用**当前所有者事实**判权；同一帧只有在"受众、序号、收件戳"全同才可共享，否则按受众拼元数据。
- **★不并建两套图**：为转发提前同时构造对象图与字节图是纯浪费；跨 worker 只在**放弃所有权**时转 ArrayBuffer，**绝不转交 actor 保留的缓冲**（transfer 会 detach 源），多读者要么显式只读共享、要么由传输方自己复制——"transfer 就等于零拷贝"是错觉。
- **★不设第二权威**：replica 复用同一份不可变编码，**不另建缓存、不做新鲜度探测**；要编辑重放/上下文的消费者在编辑点上自己物化。
- 判据：查"上下文为什么越跑越大"先问**同一事件被序列化了多少次、字节长度是不是现成的**；查"越权看到别人内容"先问**有没有把编码完成当成已授权**。与 r1318A-2（紧凑流记录）分工：那条管折叠后的记录形态，本条管**编码次数、记账单位与授权时点**，重叠约 30%。**提升层**：工具（字节记账）／工作流（转写管线审计）。触发词：encode once、byte length record、decode only for fields、encoded never certifies authority、audience+sequence+stamp、detached buffer、no second authority。


## r1401C-1 · 观测面五条硬约束：高基数标签禁入、原始 id 只出哈希、内容只给尺寸、成本归订阅方、缺省不等于 0（来源：docs.openclaw.ai `gateway/opentelemetry/spans-and-events.md`，20,131 B，2026-12-17 r1401C 实拉；逐串命中 `Plugin attribution is span-only. It does not add a plugin dimension to shared OpenTelemetry metrics or change Prometheus metric labels` / `never attached to aggregate usage or turn spans, used for OpenClaw pricing, or exported as a metric label (unbounded cardinality)` / `openclaw.upstreamRequestIdHash (bounded, hash-based) when the upstream provider result exposes a request id; raw ids are never exported` / `safe component sizes only, no prompt text` / `compute prompt component sizes only when a diagnostic subscriber requests them` / `can set includePromptStats: false in their event filter to avoid requesting this work` / `Tracing retains the same pre-provider JSON character counts; these are distinct from the encoded request’s UTF-8 byte count` / `including zero; unreported buckets stay absent`；全库 `upstreamRequestIdHash` 0 · `includePromptStats` 0 · `span-only` 0 · `字符数不等于字节` 0 · `缺省不等于0` 0）

- **★高基数维度只进 span，不进 metric label**：插件归属、实际服务模型（`gen_ai.response.model`）这类"取值可以无限多"的字段**只挂在 span 上**，绝不成为共享指标/告警的标签——否则一条标签就把聚合面打爆。
- **★外部标识只出哈希，不出原值**：上游 request id 只导出**有界哈希** `upstreamRequestIdHash`，原始 id 永不导出；哈希够做关联，原值是泄露面。
- **★内容只给"安全尺寸"，不落文本**：prompt/系统提示/工具定义的字符数可以记，**原文不进 span**；要给内容必须走显式的 `captureContent` 并做有界脱敏。
- **★成本归订阅方**：prompt 分量尺寸只在**有诊断订阅者要**时才计算，默认路径（活动跟踪、稳定性记录、Prometheus、纯指标 OTel）都不请求；不需要的订阅者设 `includePromptStats: false` 省掉这笔活。
- **★字符数不等于字节数**：tracing 记的是**编码前 JSON 字符数**，与"编码后 UTF-8 字节数"是两个口径，不能互相替换来算成本或限流。
- **★缺省不等于 0**：TTL 缓存桶**报了就按原值记（含 0）**，**没报就留空**；把缺失填成 0 会让下游以为"确实没写过缓存"。
- 判据：做用量/成本看板先问五句——哪些维度进了 label、外部 id 有没有出原值、内容字段是不是只有尺寸、谁在付计算成本、缺失值怎么表示；与 r1318C-3（用量三段不相交）分工：那条管账目结构，本条管**导出面的维度、标识与缺失语义**，重叠约 30%。**提升层**：工具（观测导出契约）／工作流（看板与告警设计）。触发词：span-only attribution、unbounded cardinality、hashed request id、sizes not text、includePromptStats、chars vs bytes、unreported stays absent。

## r1402A-2 · 观测导出的两条硬规矩：身份与内容同门、截断先脱敏后截断（来源：同上 `privacy-and-trace-context.md`，7,550 B，同轮实拉；逐串命中 `Raw model/tool content is not exported by default` / `Run-scoped spans ... carry gen_ai.conversation.id` / `the durable identifier OpenClaw assigns at session creation, not the session key` / `A /new reset clears history but preserves the durable session id` / `The raw session key ... is never exported` / `Metric attributes never carry session identifiers` / `a SHA-256 fingerprint of the instructions actually delivered` / `it is not anonymization` / `Every retained string is still redacted before truncation` / `Serialized JSON over 512 KiB goes directly through bounded truncation` / `Inline image data longer than 128 KiB ... is dropped ... the image part and its MIME type remain` / `System prompts remain excluded`）

- **★身份不是独立开关，和内容共用同一道门**：`captureContent` 未开时默认脱敏连会话属性一起去掉；开启后**只有 run 级 span**才带 `gen_ai.conversation.id` 与同名原生键。
- **★导出耐久会话 id，永不导出会话 key**：key 会嵌频道 peer id、并在共用 collector 的多个网关间撞车；`/new` 只清历史、**不改会话 id**，所以续接仍归同一后台会话；**指标属性永不携带会话标识**。
- **★"指纹"只做相关性，不是匿名化**：禁内容时仍可出**实际下发指令正文的 SHA-256**，用于比对同一份指令；但**不哈希未读的支撑文件与目录**、不出正文与路径——把它当脱敏是误读。
- **★截断次序固定**：先脱敏、后截断；序列化 JSON 超 512 KiB **直接走有界截断**（不做"先塞进再截"）；内联图片超 128 KiB **只留部件与 MIME**；系统提示、`thinking`/`redacted_thinking` **永不导出**。
- **判据**：审"这份 trace 会不会泄密"按四问——身份跟内容同门了吗、出的是 id 还是 key、指纹被当成匿名化了吗、截断在脱敏前还是后。与 r1401C-1（维度/哈希/尺寸/成本/缺省语义，重叠约 35%）分工：那条管**导出面维度**，本条管**身份的放行门与保留链次序**。
- **提升层**：可复用 Skill（观测导出审查四问）／工具（采集器配置）。

## r1402B-2 · 会话读取是"连接绑定"的观测：断连即取消、快照带采样时间、授权只准备被请求的那几行（来源：docs.openclaw.ai `gateway/protocol/rpc-session-control.md`，77,445 B，2026-12-17 r1402B 实拉；逐串命中 `sessions.describe and sessions.get are connection-bound observations` / `Disconnecting cancels further row-preparation retries, including preparation during authorization, after in-flight preparation settles` / `Accepted session mutations retain their existing completion lifetime` / `Session rows include snapshotAt, the Gateway's sampling time in milliseconds since the Unix epoch` / `Clients use it to order read snapshots, including runtime-only changes that do not advance persisted updatedAt; request order breaks equal-time ties` / `This read timestamp does not replace event ordering or session-identity checks` / `authorization for direct session targets prepares only the requested rows` / `A dirty target must pass stored-data validation before authorization; unrelated rows continue validating in the background`）

- **★读是观测不是承诺**：`describe`/`get` 与连接绑定，**断连就取消后续行准备重试**（含授权阶段的准备），只有已接受的**变更**保留原完成生命周期。→ 判据：把断线前的读当"还在跑"，结果永远不回来；正确动作是**重连后重读**。
- **★快照必须带采样时间**：`snapshotAt` 是网关采样时刻（epoch ms），缓存行保留原采样时间；用它排序读快照，能纳入"只改运行时、不推进 `updatedAt`"的变化；**同一时刻按请求顺序破平**。它**不替代**事件顺序，也不替代会话身份校验。
- **★授权只准备被点名的那几行**：直接会话目标的授权只准备请求行；**脏行先过存储校验再授权**，无关行在后台继续校验。→ 判据：列表与详情口径不一致（列表能看到、详情被拒），先查"授权前是否已过脏行校验"，再看是否把后台校验当成了前台结论。
- **判重**：r1401B-2（编码一次记账、逐页/逐订阅者按当前所有者事实判权，重叠约 30%）管**发送前的授权**；本条管**读路径的连接寿命、快照时序与准备粒度**。
- **提升层**：工具（读接口语义）／可复用 Skill（快照对账检查单）。触发词：connection-bound observations、snapshotAt、request order breaks ties、prepare only requested rows。

## r1403A-3 · 重启对账要"凭终态记录"，空客户端进程不是证据；只有按时 agent-turn 作业给一次带对账的重试（来源：同上 `how-it-works.md`；逐串命中 `Cron owns recovery and history for its own runs; an empty client process is not evidence that a Gateway run has stopped` / `Restart recovery matches a recorded terminal result to the exact run identity and restores it without running the payload or delivery again` / `Without a recorded terminal result, an active run becomes interrupted with delivery Unknown` / `An enabled, unchanged, time-scheduled agent-turn job interrupted before delivery gets one fresh retry ... The retry restores current job authority and asks the agent to reconcile prior work before continuing; arbitrary interrupted tool effects are not guaranteed exactly once` / `Possible prior delivery, command/script payloads, and event or process-exit schedules are not automatically replayed` / `The interruption does not increase the failure streak` / `Recovering the same interruption again does not add another history entry` / `an early manual run preserves its separate scheduled occurrence ... The interrupted manual run is still failed and is not retried`）

- **★"没有进程"≠"没在跑"**：运行归属在调度器（含历史与恢复），**一个空的客户端进程不能作为 Gateway 运行停止的证据**；要判状态只能读 run identity 与终态记录。
- **★有终态就原样恢复**：按精确 run identity 匹配已记录的终态结果并恢复，**不再执行 payload、不再重复投递**；没有终态记录的活动运行一律标 **interrupted + delivery Unknown**（"可能已投递"必须显式表达，不能猜成成功或失败）。
- **★只给一种作业一次新重试**：**启用、未被改动、按时触发的 agent-turn 作业**在投递前中断可得一次全新重试；重试恢复**当前**作业权限，并要求 agent **先对账前次工作**再继续——但**任意被中断的工具副作用不保证 exactly-once**。命令/脚本 payload、可能已发生的投递、事件或进程退出类调度**一律不自动重放**，需人工看历史与收件人后再决定。
- **★中断不涨失败连击、重复恢复不重复记账**：中断不计入 failure streak；同一次中断被再次恢复**不新增历史条目**；早到的手工运行保留**独立的计划occurrence**，但该手工运行本身仍记失败且不重试。
- **★丢载荷就记"跳过"**：排队中的手工/事件请求若瞬时 payload 丢失，**记 skipped outcome**，不要凭空重建请求。
- **判据**：重启后看到"成功"但没人收到 ⇒ 查是不是把 interrupted 当成功了；看到两条一样的失败 ⇒ 查是否重复恢复记账。与 `engineering/wb-artifact-verification` 的"证据分级"（重叠约 30%）分工：那条管产物证据，本条管**运行态证据与恢复边界**。
- **提升层**：工作流（重启恢复SOP）／可复用 Skill（恢复决策表）。触发词：empty client process、delivery Unknown、one fresh retry、reconcile prior work、not replayed、failure streak。

## §r1403C-1 · 跨会话投递的用户回合必须自带"我不是用户"标记（来源：https://docs.openclaw.ai/reference/transcript-hygiene.md，25,430B，2026-12-17 r1403C 实拉；逐串命中 `isUser=false` / `message.provenance.kind = "inter_session"` / `[Inter-session message]`）

- **★来源落库＋同回合前置标记**：`sessions_send` 把提示推进别的会话时，创建的 user 回合持久化 `message.provenance.kind = "inter_session"`，并在**同一回合**的提示文本前加 `[Inter-session message] ... isUser=false` 标记，尽量带上**来源会话、通道、工具**。
- **★role 只能是 user，语义必须不是 user**：transcript 仍用 `role:"user"` 迁就提供方协议，但**可见文本与来源元数据双重标注**该回合是"别的会话的数据"；只看 role 就当成"用户下的指令"是最典型的误判。
- **★旧记录重建时补标记**：上下文重建对**只有 provenance 元数据、没有可见标记**的旧跨会话回合，同样补上同一标记——否则旧历史里的外来内容永远处在"像用户指令"的状态。
- 判据：只要一条 user 回合来自另一会话/另一 agent/定时投递，就必须同时具备"元数据 kind"与"可见 isUser=false 标记"，缺一即视为注入面。提升层：**模型**（自产与他产内容的身份边界）＋**工具**（会话间投递的溯源契约）。触发词：inter_session、isUser=false、Inter-session message、跨会话投递、provenance.kind、旧记录补标记。

### r1406A-1 导入不等于恢复

## r1406A-1 导入 transcript 不是"恢复会话"，而是生成不可信参考副本

来源：docs.openclaw.ai 的 `cli/sessions.md` 导入段（34,260 B，2026-12-17 r1406A 实拉）。

**语义定性**：导入会把原生会话目录里的 transcript 投影进 Gateway 的持久会话库，但生成的是**一个普通的会话，内容是"不可信参考资料"**。它**不恢复**原生会话，也**不把副本绑定**到原生的模型或机器——所以别把它当"接着上次干"。

**可见性默认最窄**：导入副本先落为草稿，只对**创建者与 Gateway 管理员**可见；要共享得走会话共享控制手动发布。**重复导入保持副本当前可见性**，不会把已发布的东西打回草稿。草稿功能被关掉时，副本改用 Gateway 的默认可见性。

**幂等靠"复用+追加"**：同一份重复导入会**复用已有的那个副本，只追加新增条目**，不会造第二份；标题也保持已有副本的标题（首次导入时用目录行名，去空白后限 500 个 UTF-16 单元）。

**边界与失败**：单次导入最多读 **50,000 条 / 64 MiB**，触限时**保留最新历史**并警告旧历史被略过（不是静默截断）。`--all` 按目录行**顺序**导入，**一个源失败不阻断其余**，但只要有任何导入或目录分页失败，命令仍非零退出。`--dry-run` 只列会选中的源，**既不预测条目数，也不跑写权限检查**——别拿它当权限预演。

**用途判据**：跨机器取历史时，`--host` 要指明确（本地 Gateway 优先，否则必须唯一，否则显式指定）；拿目录行上的 host 与 sourceHomeId 才能选到另一台机器或另一个原生命目录。

### r1406B-2 进度视图字段边界

## r1406B-2 进度视图：省掉什么、留下什么，以及"空选择也成功"

来源：docs.openclaw.ai 的 `cli/sessions.md` tail 段。

**字段边界要明确说清**：进度行**省掉提示词正文与工具结果正文**，但**工具调用会打印工具名与序列化参数，且不做密钥遮罩**——这份输出可能带凭据，复制或外发前必须先看。工具结果只留状态词，模型完成行带 provider/model 与终态。

**状态词表固定**：`ok` / `error` / `done` / `aborted` / `timeout`；**已投递的部分回复也算 `done`**；provider 失败与未投递轮次记 `error`。

**选择与兜底**：不给会话键时先问 Gateway 要运行中的会话，优先本地匹配、否则退回最近活跃的那一个；Gateway 不可达时输出"不可达、显示最近活跃"；显式给存储路径则跳过 Gateway 查找并改按活跃度排序，并以不同提示语区分。

**退出码语义要分开**：显式给的会话键匹配不到任何会话 → 非零退出并给列出合法键的指引；**完全没给键且选择为空 → 打印"未找到会话"但成功退出**（`--follow` 亦然）——"没有东西"不是错误，"指定的东西不存在"才是。空白键与空白 agent 参数直接拒收，不做推断。会话键按终端固定宽度显示，长键在**完整字素边界**截断，中文、组合重音与组合 emoji 才不会错位。

### r1406C-1 交接载荷最小集

## r1406C-1 交接载荷是最小集：只带"哪个会话 + 哪个 Gateway"，且要能跨壳直接粘

来源：docs.openclaw.ai 的 `cli/resume.md`（6,798 B，2026-12-17 r1406C 实拉）。补 r1286A-1 只讲了选择器语义，没讲载荷边界。

**载荷里有什么、没有什么**：控制台给的是一段不透明载荷，**只含限定的会话键与该 Gateway 的 WebSocket URL**（含控制台 base path），**不含 token、密码、设备凭据或引导凭据**；浏览器侧**不执行**它，只是复制。判据：一段跨端交接串只要塞进了凭据，它就从"用于接续"变成了"泄露物"。

**能跨壳傻瓜粘贴是设计目标**：无填充 URL-safe base64，因此 POSIX shell、PowerShell、cmd 下都无需加引号；编码参数上限 4096 字符（内部：会话键 512 个用户感知字符、URL 2048）。

**互斥与组合**：载荷与位置查询、`--url` 互斥（它已权威地给出这两者），但可与 `--token`/`--password`/`--tls-fingerprint` 组合，显式认证值保持最高优先。

**宁可不出，也不出残缺的**：被截断的载荷不要编辑复用，回控制台重取；载荷无效就重新复制。**URL 带 query 时控制台直接不提供这条命令**——认证与设备作用域按 origin 判定、不认 query，系统既不剥 query 也不把它复制进"无凭据"载荷。

## r1409C-1 · 会话级偏好的三态建模（SI · 2026-12-17 实拉 docs.openclaw.ai `concepts/usage-tracking.md` 37,222 B）

- **★"没设"与"设成关"是两种状态**：`undefined`（继承上层）与字面量 `"off"` 都合法且语义相反。用单一布尔存偏好，就永远分不清"用户没表态"与"用户明确要关"。
- **★优先级链四层**：会话覆盖 → 渠道级配置 → 全局默认 → 兜底 `off`；缺省层不参与。
- **★显式关必须压住默认开**：`/xxx off` 持久化为 `"off"`，此后任何非 off 的默认值都不得翻回；否则用户每开新会话就被"默认"重置。
- **★`reset` ≠ `off`**：`reset`（别名 `default`/`inherit`/`clear`）清覆盖回继承；`off` 是显式值。合并成一个命令，用户想"恢复默认"却被永久关掉。
- **★会话滚动保留显式偏好**：`/new`、rollover 都保留用户显式选择，只有显式 `reset` 才清——显式表态属于用户，不属于会话。
- **★循环切换起点是"有效值"**：`off → tokens → full → off` 从生效后的模式起算，否则按一次看到的和实际不符。
- **判据**：偏好机制答不出"没说过／说关／说开／现在生效什么"四问，就会在会话切换时漂移。**提升层**：工作流（配置继承与回退）／可复用 Skill（三态＋四层优先级模板）。触发词：unset vs off、session override、reset/inherit、rollover 保留、effective mode。
- **判重**：`session override` 全库仅 2 次、且均为泛提；"三态＋四层优先级＋reset≠off＋滚动保留"的组合全库 0 命中，判为真独有。

## r1435A-1 · 撤销记忆有两种相反的错：留住了 vs 删多了，根因是只记"谁写的"不记"谁支持"（来源：arXiv 2612.28144《Losing Track of Sources: Measuring and Preventing Revocation Errors in Agent Memory Systems》，2026-12-17 提交，2026-12-18 r1435A 经 arxiv.org/abs 实拉摘要全文；作者未在摘要中署名机构；逐串判重 `over-redaction` 0 · `over-retention` 0 · `support set` 0 · `2612.28144` 0）

- **★两种错方向相反，一个 delete 按钮必然二选一错**：记忆系统把多来源合并进一个持久库，撤销时只有 delete——要么 **over-retention**（撤销内容仍在，常经"共享摘要"泄漏），要么 **over-redaction**（把其他来源仍支持的主张一起删掉）。
- **★实测三家：Graphiti 泄漏、Mem0 删多、Cognee 在其检索深度内两错皆无**：三套开源记忆系统 × 10 个真实场景，共 40 个案例（每条两来源合并成一个库，撤销其一）。Graphiti **经共享摘要泄漏已撤销主张**；Mem0 **丢掉其他来源仍在陈述的主张**；Cognee 在其实验检索深度内两种错都没有。
- **★根因一句话**：出错的系统**只保留"哪条来源写了这一项"，不保留"哪些来源支持这条主张"**，因此来源一被撤销，支撑关系已经不存在。
- **★修法已复现**：在 Mem0 上，**写入时带上数据定义的 support sets、撤销时按支撑集剪枝**，丢失消失。**残留限制**：一条记录若**融合了需要不同处置的多个主张**，撤销后那条被撤主张仍留在记录里。
- **判据**：记忆条目必须存**支撑来源集合**；删除 = 从支撑集移除，**支撑集为空才删条目**；融合摘要在入库前先拆到"可分别判定的子主张"粒度。**提升层**：模型（记忆数据模型）／工作流（删除协议）。**触发词**：over-retention、over-redaction、support set、支撑集、撤销残留、共享摘要泄漏。

## r1435A-2 · 人称指代必须绑说话人：按短语分组只有 14.5% 归对人（来源：arXiv 2612.25673《My Mom Is Not Your Mom: Measuring False Merges of Context-Dependent Reference in Agent Memory》，2026-12-16 提交，2026-12-18 r1435A 实拉摘要全文；逐串判重 `speaker-relative` 0 · `2612.25673` 0）

- **★"my mom" 是相对指代，不是实体**：两个人都说"我妈妈是护士"，是两条关于两个女人的事实。**50,793 条标注人物提及里 63.6% 是第一/第二人称**；**只按"my + 关系名词"这个短语分组，只有 14.5% 的分组对落在同一个人身上**。
- **★相对措辞显著抬高合并/错档率**：预注册基准 120 组双说话人历史，每人同一关系对象各给两个属性，一次用相对措辞（"my brother"）、一次用显式孪生（"Kira's brother"）。三套开源系统在同一份 transcript 协议、同一个 reader 下：**Graphiti 39/120 vs 3/120（+30.0 点，95% 区间 +21.7~+39.2）**，只算合并 33 vs 3，**答出另一个人的值 24 vs 2**；**Cognee 写入错误差 +13.3 点，Mem0 +6.7 点**。
- **★效应属于"整句改写"**：显式孪生同时加了名字、又去掉了所有格，因此不能把改善单独归因于"去掉所有格"。
- **判据**：事实抽取时人称指代必须绑定**说话人键**（会话/发言者 id），"my X" 禁止落成全局实体；入库前先问"这个指代靠谁说才成立"。**提升层**：模型（事实抽取 schema）／工作流。**触发词**：speaker-relative、指代错档、my mom 合并、说话人键、false merge。

## r1435B-3 · 记忆结构本身可作为搜索对象：候选改动上验证集，只见效才留（来源：arXiv 2612.19018《HarnessKG: Evolving Hypergraph Memory for LLM Context Engineering》，2026-12-11 提交，2026-12-18 r1435B 实拉；逐串判重 `HarnessKG` 0 · `2612.19018` 0 · `hypergraph` 0 · `超图` 6 处均为表格/多 agent 语境）

- **★harness 决定"存什么、取什么、给模型看什么"**，而这套设计长期靠手工；把外部记忆写成**知识超图**，用进化循环让**记忆候选被改 → 模型在验证数据上评估 → 有实证提升才选中**，于是记忆结构与内容本身成为搜索与优化对象。
- **★选择标准是"验证集上实证提升"**，不是"看起来更结构化"——否则只是把手工偏见换成自动偏见。
- **★选出的超图能迁移**：原样交给第二个冻结模型，平均准确率同样提升——证明选中的是**任务知识**而非单一模型怪癖；论文在医学、化学、法律三类基准上取得所评检索方法中的最高准确率。
- **判据**：任何"自动整理记忆"机制必须三件齐备：候选改动集 / 验证集打分 / 未达标即丢弃；另做一次换模型迁移检查，迁不动说明选的是模型特定模式。**提升层**：工作流（记忆进化循环）／工具（超图存储）。**触发词**：HarnessKG、knowledge hypergraph、记忆进化、验证集选择、跨模型迁移。

## r1437C-2 · Penro Loop：免训练的上下文自管理——由执行模型自己决定何时整理、保留什么、何时按多级摘要目录回查原文（来源：arXiv 2612.27532《Penro Loop: The Endless Ascent Inside a Finite Context Window》，2026-12-16 提交，2026-12-19 r1437C 经 arXiv API 实拉摘要；逐串判重 `Penro Loop` 0 · `2612.27532` 0 · `context self-management` 0）

- **原文事实**：标准 agent 循环里上下文随任务推进持续增长；即便有前缀 KV 缓存，反复读一段膨胀的历史仍然昂贵。扩大窗口只是推迟容量耗尽；把长历史压成有界摘要又有丢关键细节的风险；而且无关或已被取代的历史会干扰推理，所以**更长的上下文不一定带来更好质量**。
- **★方法**：Penro Loop 是**免训练**的上下文自管理方法——让执行任务的模型把**任务语义与推理成本**结合起来，自主决定 ① 何时整理上下文、② 保留什么、③ 何时通过**多级摘要目录**回查原文。摘要不是替代原文的终点，而是可回跳的索引层。
- **★量级**：两个主模型上，128K 多轮数据分析总准确率 69.0%→**70.3%** 且成本 **−19%**；272K 多阶段软件工程平均分 0.773→**0.893** 且成本 **−41%**；1M 下 145 题连续会话分别多答对 **16 / 15** 题，成本 **−93% / −86%**；四组 1M 运行总成本 **−90%**。跨窗口实验：两个模型在三个窗口上比较，最高数据分析得分都出现在 **272K**——不是最大窗口。
- **★阈值要按模型调**：轻量模型 DeepSeek-V4.1-Flash 在 1M/145 题设定下，默认阈值平均低于原生策略；把阈值加倍后三次运行均值从 55.7 提到 **58.3** 正确题，同时平均成本再降 **24%**。
- **★判据**：① 长会话的解法是"可回跳的分层摘要 + 模型自触发整理"，不是"把窗口开大"；② 整理阈值随模型能力调，默认值不可跨模型照搬；③ 验收同时报准确率与成本。
- **判重**：`Penro Loop`/`2612.27532`/`context self-management` 均 0 命中；与 r1436B-2（标记-清扫、租金触发）分工——那条管"何时删"，本条管"删了还能不能按目录找回原文"。
- **提升层**：工作流（长会话整理节奏）／工具（摘要目录与回跳）／可复用 Skill（阈值调参口径）。


## r1442B-3 · 脱敏日志几乎证不了"发给了谁"：收据要记两个地址，检查器要用注入法测灵敏度（来源：arXiv 2612.27678《Did My Agent Email the Right Person? Auditing Recipients in Redacted Agent Logs》，2026-12-16 提交，回放 WorkBench 1,409 条发送，2026-12-19 r1442B 实拉；逐串判重 `recipient` 25 处均为旧文泛称 · `请求的地址` 0 · `注入法` 0）
- **★脱敏后错发与正确发送可以完全同形**：163 次错发里 **94 次**在"每种允许的修正"之后与正确发送的日志**一模一样**——地址换成编号别名后，错的那个和后改对的那个不可区分。
- **★只用查找式检查器几乎抓不到**：只标出 **2.5%**；把同样的错地址**注入到成功历史**里，检出升到 **99.3%**——灵敏度必须用注入法测，不能看它平时报不报。
- **★"有没有查"本身是可审计信号**：成功 agent 通常先查了目录/收件人，错发 agent 跳过了这一步；目录成员校验抓全了这批错发，查"请求的关系"（如 AppWorld 的联系人关系）再多抓 23 条。
- **★收据必须双字段**：同时记录**请求的地址**与**实际接受的投递目标**，两者不一致才是证据；确认丢失后要保留"不确定"而不是补一个看似成功的值。
- **判据**：设计日志/回执时三问——请求目标与接受目标是否分开记、脱敏后是否还留得下审计证据、每个检查器是否做过注入法灵敏度测试。**提升层**：工具（收据字段）／工作流（审计验收）。触发词：redacted logs、recipient audit、收据双字段、注入法。


## r1406A-1 导入 transcript 不是"恢复会话"，而是生成不可信参考副本

来源：docs.openclaw.ai 的 `cli/sessions.md` 导入段（34,260 B，2026-12-17 r1406A 实拉）。

**语义定性**：导入会把原生会话目录里的 transcript 投影进 Gateway 的持久会话库，但生成的是**一个普通的会话，内容是"不可信参考资料"**。它**不恢复**原生会话，也**不把副本绑定**到原生的模型或机器——所以别把它当"接着上次干"。

**可见性默认最窄**：导入副本先落为草稿，只对**创建者与 Gateway 管理员**可见；要共享得走会话共享控制手动发布。**重复导入保持副本当前可见性**，不会把已发布的东西打回草稿。草稿功能被关掉时，副本改用 Gateway 的默认可见性。

**幂等靠"复用+追加"**：同一份重复导入会**复用已有的那个副本，只追加新增条目**，不会造第二份；标题也保持已有副本的标题（首次导入时用目录行名，去空白后限 500 个 UTF-16 单元）。

**边界与失败**：单次导入最多读 **50,000 条 / 64 MiB**，触限时**保留最新历史**并警告旧历史被略过（不是静默截断）。`--all` 按目录行**顺序**导入，**一个源失败不阻断其余**，但只要有任何导入或目录分页失败，命令仍非零退出。`--dry-run` 只列会选中的源，**既不预测条目数，也不跑写权限检查**——别拿它当权限预演。

**用途判据**：跨机器取历史时，`--host` 要指明确（本地 Gateway 优先，否则必须唯一，否则显式指定）；拿目录行上的 host 与 sourceHomeId 才能选到另一台机器或另一个原生命目录。
## r1502C-1 · 审计回执的证明强度只有三档：enforced / attribution-only / unknown，"没查到记录"永远不是"没发生"（来源：docs.openclaw.ai `gateway/audit`，2026-12-21 r1502C 实拉 41,101 字符；逐串命中 `It does not prove authorization` / `An empty result means only that no matching evidence was retained` / `a correlation and can match several executions` / `A restart resume is a new turn with its own evidence` / `Enabling it does not backfill earlier activity` / `Absence of a row proves nothing` / `An approval does not prove that the` `approved action ran` / `decision_context_link_missing`；与 r1401C-1/r1402A-2 分工：那两条管观测面与导出，本条管"回执能证明什么"）

- **★三种覆盖度对应三种可用性**：`enforced` = 这条记录**改变过**动作能否继续（可直接当"被拦住/被放行"的依据）；`attribution-only` = 只观察到结果，**不证明授权**；`unknown` = 证据缺失/混杂/不一致。→ 判据：把 `attribution-only` 当授权证据 = 把"看见了"写成"批准了"。
- **★审批回执 ≠ 动作已执行**：审批行只证明有人批过；动作是否落地要另一条工具/运行记录，两者不可互相顶替。审批指向的 run 上下文缺失时返回 `decision_context_link_missing`，只能退回审批历史查，不能推断为"未执行"。
- **★空结果三问先答再下结论**：查的是不是**处理该动作的那个** Gateway、选择器与时间窗对不对、当时采集是否开着。三问答不上，空结果就只能读作"没留证据"。
- **★`runId` 只是相关性**：一个 runId 可匹配多次执行；每次准入回合发新 `executionId` + 不可变 `contextId`，**重启续跑算新回合、有自己的证据**；采集开关只对未来生效，**不回溯补历史**。→ 判据：拿 runId 当唯一执行身份 = 跨回合串证据。
- **★五种诊断态要分别处理**：`unknown`（不存在/上下文损坏或已过期）、`unsupported`（有活动但无上下文，如采集当时没开）、`ambiguous`（多个执行，必须挑一个 id）、`unattributed`（无可用调用者）、`attribution-only`（知道调用者但没做过授权判定）——**别把 unsupported 读成 unknown**。
- **分工**：r1403A-3 管"重启对账凭终态记录"，本条管**回执的证明强度与空结果语义**；重叠约 20%。→ **提升层**：工作流（取证与追责口径）／可复用 Skill（回执解读四问：谁记的、覆盖度是哪档、空结果三问、是否同一 execution）。触发词：attribution-only、enforced、unknown 三态、空结果、approval receipt、executionId、不回溯补历史。
## r1503A-2 · 后台产出回灌上下文必须投影成"带来源标签的用户消息"：重放成助手回合，模型会把它当自己的习惯并续编未来报告（来源：docs.openclaw.ai `reference/transcript-hygiene`，25,082 字符，2026-12-21 r1503A 实拉；逐串命中 `The model never produced these rows in this conversation, and nothing in the conversation prompted them` / `Replayed as assistant turns, a run of consecutive hourly automation results looked like the model's own spontaneous habit, and the model continued it with fabricated future reports` / `an [OpenClaw background result] line says the agent sent the text to the user from a separate background run, the user saw it, and it is a record, not a new request` / `The projection is the same for a row on every request` / `it runs before turn merging, so a result can never merge into an assistant turn on any route` / `Sessions that already hold results get one prompt-cache miss when this projection first applies`）
- **★失败模式是"续编"，不是"读错"**：定时/后台结果按 assistant 回合回放后，模型把连续几条每小时报告当成**自己自发在做的事**，于是继续编造未来的报告——上下文里没有产生过这些行，也没有任何请求催生它们。
- **★投影成带标签的用户消息，标签必须说三件事**：来自另一次后台运行、用户已经看到、**这是记录不是新请求**；能查到来源就把来源写进标签（定时任务 id / 子代理 / 哪个会话发出的），查不到就用通用标签，且**标签只用行上已有的字段**，保证每次请求投影完全一致。
- **★投影先于回合合并**：结果行在合并之前就定形，任何路由下都不能并进 assistant 回合；历史去重过滤器可以删"无标记的投递镜像"，但**永不删后台结果行**，哪怕文本与上一条助手回复一模一样。
- **★代价与失败帧**：这套投影首次生效会让已有会话吃**一次 prompt-cache miss**（前缀变了），是预期而非异常；失败帧同理要投影——空错误回合、没有完成结果的工具帧丢弃，已完成的工具调用连同其签名思考保留。
- **判据**：历史里出现"连续的助手主动汇报"却没有对应请求，就是投影错了；"运行时上下文/系统注入"不得写成可见用户回合（可见回合用 transcript body，不用注入了运行时的 prompt）。
- **判重**：§r1403C-1 管跨会话投递的 user 回合要带 `isUser=false`；本条管**后台/定时产出的角色选择（user 带标签 vs assistant 重放）与续编失效模式**，重叠约 45%，独有增量在"重放成 assistant 会诱发虚构后续报告"与"投影同构 + 失败帧"两点。**提升层**：模型（自产内容与自身行为的边界）／工作流（定时结果回灌规程）。
- 触发词：background result、automation result、assistant 重放、fabricated future reports、isUser=false、投影同构、prompt-cache miss、失败帧投影。

## r1503C-3 · 主动记忆召回只对"持久且面向人"的会话开放，后台与子代理一律不召回（来源：OpenClaw《Active memory · how it works》`https://docs.openclaw.ai/concepts/active-memory/how-it-works`（5,832 字符，2026-12-21 r1503-C 实拉）；逐串命中 `Headless one-shot runs` / `Heartbeat/background runs` / `Sub-agent/internal helper execution` / `Inter-session messages and child completion deliveries do not run Active Memory, even when they arrive in a visible conversation` / `If the connection between the query and available memory is weak, it returns NONE and the main reply proceeds without extra context` / `Intentional no-intent skips and unavailable recall add only a fixed, bounded outcome note`；全库 `主动召回` 3 处均泛指检索，无准入面条款）

- **★准入按"会话类型"判，不按"消息看得见"判**：持久 UI/渠道会话可召回；一次性 headless、heartbeat/后台、子代理与内部助手、跨会话消息与子任务完成投递**一律不召回**——即使它们落在同一个可见会话里，也靠投递来源的类型跳过。
- **★召回是独立子代理，权限只到记忆工具**：关联弱就直接返回 `NONE`，主回复不带额外上下文继续；不因"召回了但没命中"改写答案。
- **★跳过要留痕但不许自由发挥**：无意图跳过与召回不可用只追加一条**固定、有界**的结果说明，避免模型自己编理由。→ 判据：**让后台任务吃"个性化记忆"是事故不是贴心**；个性化只服务人在场的对话。**提升层**：工作流（召回准入面）/ 工具（按投递来源判定）。触发词：active memory、召回准入、NONE、后台不召回、投递来源判定。

## r1567A-3 · 会话"删除"与"转移"是两件事：同 key 换了新 id 是转移，不是删除（来源：docs.openclaw.ai `plugins/sdk-agent-harness/sessions-and-results` 285,410 B HTML / 1,720 词，2026-12-23 r1567A 一手实拉；逐串命中 `A new session ID at the same key is a transfer, not a deletion` / `withSessionContextReset(params, run)` / `Invalidates a binding after a same-key rewind or branch switch, keeping the key and history` / `previousSessionId is the earlier session, so you can retire a binding not yet transferred` / `Compaction does not call it` / `Take your lock on the native session, then call run` / `Cleanup must tolerate an absent session and be safe to retry after a process exit` / `Release subscriptions after run` / `Do not restore bindings after the session transaction committed` / `Post-delete hooks are notifications. Do not use them to remove durable bindings`）

- **★先判"这次是删除还是转移"，再决定要不要清绑定**：同一个 key 上出现**新的 session ID＝转移**（历史与 key 都还在），**不是删除**；真正的删除才会连会话键一起没。→ 判据：**看到 key 相同、id 变了就清空本地绑定，等于把可续跑的历史丢了**。
- **★"回退/切分支"用上下文重置，不用删除**：同 key 的 rewind 或分支切换走 `withSessionContextReset`——**保留 key 与历史，只作废那条尚未转移的绑定**；参数里的 `previousSessionId` 就是"那个还没转走的旧会话"，专门给退役用。→ 判据：**压缩（compaction）不会触发重置**，别把"上下文被压短"误判成"会话换人了"。
- **★清理的三种正确姿态**：清理前**先拿原生会话锁再执行**；清理**必须容忍会话已不存在**并且**进程退出后可安全重试**；**跑完释放订阅**。→ 判据：清理写成"必须成功删掉某个东西"就会在会话已被别处删掉时卡死或报错刷屏。
- **★事务提交之后不要"恢复绑定"，删除后的钩子只是通知**：会话事务已提交后再把绑定写回去＝复活一个已删会话；**post-delete 钩子只能用来通知，不能用来移除持久绑定**。→ 判据：**"删除事件里顺手把 DB 里的绑定删掉"是错的层级**——绑定更新应在事务内完成。
- **提升层**：工作流（删除/转移/重置三路分流）／工具（清理幂等与锁序）／可复用 Skill（"同名不同 id＝转移"判据）。
- **判重**：全库 `transfer, not a deletion` 0 · `withSessionDeletion` 0；`assertCurrent` 已有 16 处（§r963C2-6 等）本条只引用不重复；与 §r1503A-2（后台产出投影）分层：那条管**回放角色**，本条管**会话身份与绑定生命周期**，重叠 <15%。

## r1573A-3 · 续跑权归"拥有会话的运行时"：目录能看≠能续、外部 transcript 不搬家、导入改名不覆盖后续编辑（来源：docs.openclaw.ai `releases/2026.8.1/quality-of-life-improvements`，6,482 词，2026-12-24 r1573A 一手实拉；逐串命中 `Resume support depends on the runtime that owns the session` / `OpenCode and Pi catalogs are view-only, paired-computer actions need an opted-in capable host and an eligible session, and external transcripts remain with their original runtime` / `An eligible Claude Code continuation also brings its chosen color and renamed title into OpenClaw without replacing later edits` / `The observer can be disabled and requires an available utility model` / `Durable progress cards survive reloads and reconnects`）
- **★能不能续跑由"谁拥有这个会话"决定，不由"列表里有没有"决定**：会话目录可以**跨运行时聚合**（Codex / Claude Code / OpenCode / Pi），但**续跑要该运行时自己有这个能力**；**OpenCode 与 Pi 的目录是只读**，配对机上的动作还要**该主机主动开启**且会话本身合格。
- **★外部 transcript 留在原运行时，不搬进来**：外部运行时的记录**不迁移**——要接着干，得回到**原运行时**那条路，而不是把它复制成自己的。判据：**"看得见历史"不等于"能接管历史"**。
- **★导入元信息只增不改**：从别处带过来的**颜色与改名标题**会一起带进来，但**不覆盖之后发生的编辑**——导入是"补一个初始视图"，不是"恢复旧状态"。
- **★旁挂观察者要单独的门槛，也必须能关**：会话观察者能摘要、答疑、出时间线、提醒，但**需要可用的 utility model**，且**必须可禁用**。判据：**辅助角色不能成为硬依赖**。
- **★进度要在重连后仍在**：持久进度卡**跨刷新与重连存活**——进度是状态，不是流式消息的副作用。
- **判重**：`view-only` 0 · `adopted` 0 · `observer` 0（本库）· `utility model` 1 处为进度提醒条件、非会话观察者。与 §r1567A-3（删除 vs 转移）分工：那条讲同一 key 换 id 的绑定语义，本条讲**跨运行时的续跑所有权**。重叠约 20%。**提升层**：工作流（会话接力）／可复用 Skill。
- 触发词：续跑所有权、只读目录、外部 transcript 不搬、导入不覆盖编辑、观察者可选可关、进度跨重连。

## r1578B-2 · 旧索引项会挡住检索；修索引只收可验证者，验证不了的原样留档

- 要点（来源：同上 `releases/2026.12.12`；逐串命中 `Fixes old scheduled-job summaries blocking conversation history and memory search after an upgrade` / `To recover verified conversations in affected archives, stop the Gateway and run openclaw doctor --session-sqlite recover --session-sqlite-all-agents` / `Doctor skips summaries without session IDs and leaves them in the archive`）：升级后"历史搜不到"经常不是数据没了，而是**旧格式的索引条目把新检索挡住了**。判据——**① 先怀疑索引项再怀疑数据**：查索引里是否存在旧版本写入、缺关键键的条目；**② 修索引要在停机窗口做**（会话库被占用时改索引＝一边写一边改）；**③ 收编只收可验证的**：能回溯到真实会话（有会话 ID 等键）的才重建索引；无法验证的**留在归档不删**——删了就永久失去线索，留下最多是搜不到；**④ 索引条目必须带可回溯键**，否则下次升级又是同一类故障。反例：为了"搜得到"把无法验证的条目一并收进去，等于往索引里掺假。**提升层：工具（索引维护与回溯键）／工作流（升级后自检）**。触发词：搜不到历史、旧摘要挡检索、索引重建、无 session ID、留档不删。

## r1596A-6 · 闲置/每日重置不得把同一批消息带过多个新会话，只准带一次（来源：openclaw releases 2026.12.18 §Memory（PR #228304）；逐串命中 `idle and daily resets from carrying the same messages through several new chats / can still carry over once`）

- **事实**（#228304）：闲置重置与每日重置此前会让**同一批消息被连续带进多个新会话**；已修——刚结束会话的近期消息**最多带过去一次**，已保存历史不受影响。
- **★判据：上下文只能搬一次家**——① 跨会话搬运要记「已搬过」的账，避免同一消息在好几个新会话里重复出现、吃 token 还污染摘要；② 「一次」是可接受上限，不是每次都倒一份；③ 归档的历史保持原样，不跟着搬。
- **提升层**：工作流（重置继承）/ 工具（会话切换）。触发词：idle and daily resets、carrying the same messages、several new chats、carry over once、Saved history stays intact。

## r1597A-5 · 配置文件缺失别归罪「手动改过」；旧会话过期下一条即新会话（来源：openclaw releases 2026.12.18 §Web UI（PR #222889）；逐串命中 `Fixes Ask OpenClaw blaming a manual edit when the settings file is missing and clarifies that your next message will use a new session if the old one expires.`）

- **事实**（#222889）：设置文件**缺失**时，Ask OpenClaw 此前会**甩锅成「被手动改过」**（实际只是文件不在）；同时明确：**旧会话一旦过期，你的下一条消息会用新会话**。
- **★判据：缺文件≠有人改坏**——① 状态对不上先查「在不在/读没读到」，**别先下结论说是用户或别人手动改的**；② 会话过期后**下一条消息即新会话**：依赖旧上下文的操作要在发之前续上/重述关键事实；③ 报告原因要区分「缺失」「未加载」「被改过」。
- **提升层**：工作流（会话生命周期）/ 可复用 Skill（归因纪律）。触发词：blaming a manual edit when the settings file is missing、your next message will use a new session if the old one expires。
