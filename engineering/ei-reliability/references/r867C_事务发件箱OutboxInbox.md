# r867C EI · 事务发件箱OutboxInbox

> 学习轮 r867C（遍3）· 2026-12-01 · 一手实拉存档

## r867C · 事务发件箱 + Inbox：分布式"恰好一次"是 at-least-once 加边界幂等拼出来的

**独点1** dual write 问题：先写 DB 再发消息, 两步无共享事务——commit 成功但 publish 崩→订单存在却无人知晓；反之 publish ACK 但 commit 回滚→幽灵事件。重试只在进程存活时有效, 两阶段提交需 DB 与 broker 共协调器(多数 broker 不支持且阻塞)。Outbox：业务行与事件行在同一本地事务写入, relay 事后读已提交行发出；DB 成唯一真相源。

**独点2** 完整保证链：outbox(at-least-once) + queue(at-least-once) + inbox(消费者幂等)= 实际 exactly-once；两军问题决定端到端"恰好一次"不可能。Inbox：consumer 用 inbox 表 message_id 唯一约束去重, 且 inbox 插入与业务更新在同一事务、broker offset 在事务提交后才提交。outbox 行 id 在写入时生成一次并全程携带, relay 不得重新生成。Polling publisher 用 `published_at IS NULL` + `FOR UPDATE SKIP LOCKED`(勿用 seq 高水位——seq 分配顺序≠commit 顺序, 会永久漏发)；CDC/Debezium 读 WAL 得 commit 序、低延迟, 但须监控 replication slot 滞后(默认无上限会撑爆磁盘, 设 max_slot_wal_keep_size)。

**独点3** 陷阱与选型：relay publish 后崩在标记前→重发, 故消费者幂等必需; outbox 是 at-least-once 不是 exactly-once。Saga 不是 outbox 的竞争方案而是其消费者(每步本地提交后通知下一步正是 dual write, 编舞式 Saga 每步事件都经 outbox 发)。真正替代是 2PC/XA(强原子但同步阻塞)。边界：一致性是最终一致、读模型短暂陈旧；表会膨胀须按批删或分区 drop。与 §r743B(双写不可原子)、§r854B 幂等键分工：本条给完整链路与 CDC 运维边界。豆包自留地 WB 0 落地。

**来源与判非**：happyin.space/kafka/transactional-outbox(保证链/两军问题/WAL CDC/gotchas) + Redisson glossary outbox pattern(polling vs CDC/outbox vs Saga vs 2PC) + scalablesystem.dev inbox-outbox-pattern(seq高水位陷阱/SKIP LOCKED/per-key序/replication slot防护) + OneEnv Debezium CDC guide（WebSearch 2026-12-01 全文逐字）。
