# r860B OI · Saga补偿事务编排

> 学习轮 r860B（遍2）· 2026-12-01 · 一手实拉存档

## r860B · Saga 模式：长事务靠补偿而非回滚，隔离性是被放弃的代价

**独点1** Saga(Hector & Kenneth 1987)=长事务方案：每步提交本地事务, 任一步失败则对已成功步做反向补偿。相较 TCC：Saga 在 try 阶段直接提交、rollback 靠逆操作。优点=一阶段提交本地事务无全局锁、高并发、事件驱动异步、补偿易实现；缺点=不保证隔离性(中间态对其他进程可见)。适用：流程长且多步、参与者含他司/遗留系统(无法提供 TCC 三接口)。

**独点2** 两协调方式：choreography(事件驱动、松耦合, 服务各自订阅反应) vs orchestration(集中协调器、易理解调试, Temporal/Seata 状态机)。Seata 用状态图 JSON(每 ServiceTask 配 CompensateState)驱动, 异常时反向执行补偿节点, 支持单选/并发/子流程/参数映射/异常捕获。Temporal 建议：补偿先注册再执行(覆盖部分完成/no-op)、补偿幂等、用 idempotency key 防重试重复、补偿设 StartToCloseTimeout 但不设 ScheduleToCloseTimeout、工作流级不设超时让补偿重试到成功、payload 传 ID 引用避 2MB 限。

**独点3** 常见坑：非幂等补偿、忘记注册补偿(已成功步永久留副作用)、补偿永久失败(需 generous retry+告警)、取消时用 disconnected context 跑补偿(Go NewDisconnectedContext)。补偿失败记日志但继续跑其余、补偿后重抛原异常报真实失败原因。与 §r847A durable execution 分工：那条管「崩溃后事件历史重放」, 本条管「跨服务长事务的补偿编排」(Temporal 把 Saga 建在 durable execution 上)。

**来源与判非**：Temporal docs.temporal.io/design-patterns/saga-pattern(best practices/common pitfalls/对比表) + Apache Seata seata.apache.org/docs/user/mode/saga(1987论文/状态机/JSON示例) + Apache ServiceComb Pack README(alpha/omega/前后向恢复)（WebSearch 2026-12-01 全文逐字）。豆包自留地 WB 0 落地。
