# r890C EI · CQRS 与事件溯源

> 学习轮 r890C · 2026-12-04 · 一手实拉存档（Martin Fowler bliki + Azure Architecture Center 官方 WebFetch 200 逐字）

## 定义与核心命题

CQRS = Command Query Responsibility Segregation。Fowler 原文「At its heart is the notion that you can use a different model to update information than the model you use to read information. For some situations, this separation can be valuable, but beware that for most systems CQRS adds risky complexity.」事件溯源（Event Sourcing）Azure 定义「Instead of storing only the current state of the data in a relational database, store the full series of actions taken on an object in an append-only store.」——事件存储成为 system of record，可重放物化当前状态。两者常组合：CQRS 分读写、事件溯源提供 append-only 写侧事实源，读侧走物化视图。

## 三独点

**C1 CQRS 只在特定部分用，且是「有风险的复杂度」**：Fowler「CQRS should only be used on specific portions of a system (a BoundedContext in DDD lingo) and not the system as a whole.」两处真正收益——①复杂领域用同一模型同时管命令与查询会把模型搞复杂到两者都做不好；②读写负载差异大时分开独立伸缩、可对两侧用不同优化。反例警示「so far the majority of cases I've run into have not been so good, with CQRS seen as a significant force for getting a software system into serious difficulties」；不需要全查询分离但个别查询重时，用 ReportingDatabase 而非 CQRS。变体谱系：可共享同一 DB（DB 作通信）、也可分库（查询库成实时 ReportingDatabase）；可不同对象模型、也可同对象不同接口。

**C2 事件溯源用 append-only 换审计/重放/并发，但引入不可变性与 schema 演进难题**：Azure「Events are immutable... append-only writes avoid the row-level lock contention that update-in-place systems create.」每个实体有自己的 event stream，当前状态靠 replay 重建（rehydration）；因重放昂贵而维护 materialized views（只读投影）。并发用乐观锁：「event stores... reject an append if the stream changed since it was read. Upon rejection, the handler reloads the entity, reevaluates, and retries.」（两 handler 同见 5 个座位都接受预订的场景）。不可变性的代价：「if a bug produces incorrect events, those events persist in the store. Fixing the bug in application code doesn't fix the historical events」——要补偿事件或 upcaster；禁止就地改事件（in-place migration breaks immutability、undermines audit trail，last resort）。事件应表达业务意图而非状态（「two seats were reserved」优于「remaining seats changed to 42」，后者把事件存储降成无业务含义的变更日志）。

**C3 落地七道门：最终一致性/幂等/顺序/快照/隐私/查询/循环**：①最终一致性——materialized view 与 event store 间有延迟，客户须理解并按最终一致设计；②幂等——「Event delivery to consumers is typically at least once」，消费者必须幂等，否则「projections drift from the event stream and side effects such as payments or notifications trigger more than once」；③顺序——每事件加时间戳或递增 id，事件存储用 entity id+event id 查重拒冲突；④快照——「Snapshots are an optimization, not a replacement for the eventstream」，load 最近快照+只重放其后的事件，频率权衡存储与重建时间；⑤隐私——append-only 不可变与「right to be forgotten」冲突，把个人数据放事件存储外用 id 引用，或 crypto-shredding（每主体密钥、删密钥使不可恢复）；⑥查询——无标准 SQL 读事件，只能按 event id 取流，故需物化视图；⑦循环——处理一个事件又产生新事件可能无限循环。边界「Don't confuse an event store with an eventstream message broker. Message brokers such as Apache Kafka typically lack per-entity stream queries and optimistic concurrency.」

## agent 落点

- 面对「读写模型要不要分开」：先问是否复杂领域/读写负载悬殊；否→留在 CRUD + ReportingDatabase，把它当「有风险的复杂度」而非默认架构。
- 把「当前状态」与「导致它的事实序列」分开记账：需要审计/回溯/回放/时点重建时才引入事件溯源，支付账本、订单管线适合，用户资料/配置仍用 CRUD；不必全系统采用。
- 事件写「发生了什么（意图）」而非「字段变成什么」，否则存储退化为无语义日志；不可变事件上的修正是新增补偿事件/upcaster，不是就地改。
- 事件消费者默认至少一次投递 ⇒ 必须幂等（记住 last processed sequence）；跨实体冲突（减库存 vs 下单）乐观锁管不到，要业务对账。
- 隐私/删除需求在选事件溯源前就要设计（个人数据外置或 crypto-shredding），否则不可变流与删除权正面冲突。
- 与 §r867C outbox/inbox、§r743B 双写分工：outbox 解决「DB 写+消息发」的双写原子性，事件溯源是把整个持久化模型换成事件流（Fowler/Azure 均明说代价是重架构）；与 §三十 Saga 分工：Saga 管跨服务失败后往哪走，事件溯源管单侧事实如何存储与重建。
- 不防什么：不自动带来事务一致性、不替代幂等键、不解决查询（需物化视图）、不解决隐私删除（需额外设计）。

## 来源与诚信

- Martin Fowler bliki《CQRS》(martinfowler.com/bliki/CQRS.html，2011-07-14) WebFetch 200 全文逐字（定义/CRUD 对照/变体/何时用/两处收益/多数案例不佳/只在 BoundedContext 用/ReportingDatabase 替代/与事件溯源 CQRS 组合），2026-12-04。第一独立域。
- Microsoft Azure Architecture Center《Event Sourcing pattern》WebFetch 200 全文逐字（append-only system of record/rehydration/materialized views/并发乐观锁/不可变性与补偿事件/upcaster/事件设计意图/最终一致性/七道门/快照/Kafka 不是 event store/适合与不适合场景），2026-12-04。第二独立域，官方一手。
- 全库判重：`CQRS/事件溯源/event sourcing/Command Query Responsibility Segregation` 在全部 SKILL.md 的唯一命中是 §r743B-3 六方案对比里「event sourcing solves it completely, but re-architects your whole persistence model」一句（异命题、非专节）；EI module-memory 0 专节；豆包自留地 WB 0 落地。判「增＝加厚现有」，0 新建技能。
