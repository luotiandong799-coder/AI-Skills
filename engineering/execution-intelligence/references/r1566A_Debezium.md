# r1566A · Debezium 日志型 CDC（EI · 2026-12-23 真实来源实拉）

- 载体：`engineering/execution-intelligence/SKILL.md` v1.12.0
- 模块：EI｜判重五重锁：SKILL.md / module-memory / KB / co-learn / 文件名 0 专节；四态=增（加厚现有，0 新建）；豆包自留地 0 落地；GH 自用仓 `luotiandong799-coder/AI-Skills` 0 同主题专节。
- 核心判据：读事务日志做变更捕获，用事务发件箱把业务写与事件发布绑进同一事务

## 三独点
1. 日志型 CDC 从数据库事务日志（WAL/binlog）捕获行级变更，不轮询、不侵入业务查询，保持行变更顺序与事务边界
2. Outbox 模式：业务表写入与 outbox 事件插入在同一本地事务提交，Debezium 再异步捕获 outbox 表，消除「写库成功、发消息失败」的双写裂缝
3. 至少一次语义要求下游幂等：崩溃重放与 snapshot 切换会产生重复事件；捕获的是数据变更而非领域语义，事件命名与版本需额外契约

## 一手证据与 URL（2026-12-23）
- https://debezium.cn/blog/2019/02/19/reliable-microservices-data-exchange-with-the-outbox-pattern
- http://debezium.cn/blog/2020/02/10/event-sourcing-vs-cdc
- https://debezium.cn/documentation/reference/integrations/outbox

## 模块记忆落点
- 日志型 CDC 从事务日志捕获行级变更，避免轮询与双写，但只保证行变更顺序与至少一次投递
- Outbox 把业务写与事件插入放进同一本地事务，由 CDC 异步外表捕获，消除跨库双写失败窗
- 至少一次投递要求消费者幂等；CDC 给的是数据变更流而非领域事件，需另立事件命名与版本契约
