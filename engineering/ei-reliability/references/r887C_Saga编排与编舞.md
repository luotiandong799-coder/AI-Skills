# r887C EI · Saga 编排 vs 编舞：可补偿/枢轴/可重试三段，决定失败后往哪走

> 学习轮 r887C（遍3）· 2026-12-03 · 一手实拉存档

## r887C · Saga 编排 vs 编舞：先分三段，再选谁来推进

**独点1 三类事务不是术语，是「失败后还能往哪走」的分界**：Microsoft Azure 架构中心逐字——**compensable transactions** 能被相反效果的事务撤销或补偿，某步失败时补偿事务撤销已完成的可补偿步骤；**pivot transactions** 是 Saga 的不可逆节点（point of no return），一旦成功，可补偿事务不再相关，后续动作必须完成才能达到一致终态；pivot 可扮演两种角色——不可逆/不可补偿的事务，或可逆与已提交之间的边界（最后一个可撤销步骤，或第一个可重试操作）；**retryable transactions** 跟在 pivot 之后，幂等，保证临时故障也能最终达到一致状态。⇒ 规则：pivot 之前必须可补偿，pivot 之后必须可重试；易失败且撤销便宜的放 pivot 前，不可撤销的（如发邮件）放 pivot 后。

**独点2 编舞与编排是两种协调拓扑，优劣互补而非替代**：编舞（choreography）无中心控制器，各服务发布领域事件触发其他服务的本地事务——利：适合服务少、无需协调逻辑的简单流程；无额外协调服务；责任分散不引入单点故障。弊：加新步骤易乱；难追踪谁响应哪条命令；参与者互消费命令易成环依赖；集成测试须全服务在跑。编排（orchestration）由中心 orchestrator 处理全部事务、按事件告诉参与者做什么，负责发起请求、存储与解释任务状态、用补偿事务处理失败恢复——利：适合复杂流程或频繁加服务；避免环依赖；职责分离简化服务逻辑。弊：需实现协调逻辑；orchestrator 管理全流程即单点故障。官方判据：简单流程用编舞、复杂流程用编排。

**独点3 补偿不是回滚，隔离与原子性都已放弃**：Saga 把事务拆成一串本地事务，每个在单服务内原子完成并提交，「if a local transaction fails, the saga performs a series of compensating transactions to reverse the changes」；但「Data can't be rolled back because saga participants commit changes to their respective databases」，补偿只是语义抵消而非快照恢复；且「Compensating transactions might not always succeed, which can leave the system in an inconsistent state」。因为没有跨服务隔离，会出现 lost updates（并发 Saga 覆盖更新）、dirty reads（读到未完成的修改）、fuzzy/nonrepeatable reads（同一步内两次读不一致）；对策六项：semantic lock（应用级信号量标记更新中）/ commutative updates（设计成任意顺序可加）/ pessimistic view（把更新挪到 retryable 段消除脏读）/ reread values（更新前复核未变）/ version files（记录操作序）/ 按业务风险选并发机制（低风险用 Saga、高风险用分布式事务）。出处：Garcia-Molina & Salem 1987《Sagas》提出长事务拆分 + 补偿，并区分 backward recovery（补偿已执行步骤）与 forward recovery（继续执行未完成步骤）。

**来源与诚信（r887C · 2026-12-03）**：
- `https://learn.microsoft.com/en-us/azure/architecture/reference-architectures/saga/saga`（Microsoft Learn《Saga distributed transactions pattern》，WebFetch 200 全文逐字：ACID 定义、compensable/pivot/retryable、编舞/编排优劣、不可回滚、补偿可能失败、三类数据异常与六种对策、何时用/何时不用）——第一独立域·厂商架构官方一手。
- `https://learn.microsoft.com/zh-cn/azure/architecture/patterns/saga`（中文同文，WebSearch 2026-12-03 逐字，按来源族折叠）。
- `https://blog.antsmallant.top/2026/08/15/gamesvr-practice-5-transactional-logic` + `https://quant67.com/post/distributed/29-3pc-saga/3pc-saga.html` + `https://scalablesystem.dev/learn/saga-pattern`（WebSearch 2026-12-03 逐字：七条落地前提、Saga 形式定义 S=(T1..Tn) 与补偿序列 (C1..Cn−1)、backward/forward recovery、三段分类）——第二三四独立域·工程博客一手。
- 判重：§二已有「Saga 基础」段（补偿非回滚、编排/合唱、判据、来源 Azure/microservices.io），§二十三 TCC 明示「不重述 Saga 编排」，但**缺 pivot 三段分类与编排/编舞本体对比**；按 rules/07「增＝加厚现有」，0 新建 / 0 合并 / 0 删除。豆包自留地 0 落地。
