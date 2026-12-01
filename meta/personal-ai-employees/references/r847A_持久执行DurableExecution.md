# r847A OI · 持久执行DurableExecution

> 学习轮 r847A（遍1）· 2026-12-01 · 一手实拉存档

## r847A · 持久执行（Durable Execution）：事件历史重放把崩溃吞成一次 await

**独点1** Durable Execution=把工作流状态持久化为 Event History，崩溃后 Worker 用历史 replay 重建到崩溃前状态并从断点续跑（"像在每个 await 点原子持久化"）；Durability=无强加时限(秒到年)、Reliability=失败后完全可恢复、Scalability=Continue-As-New。Command 由 Worker 发给 Service 映射为持久 Event。

**独点2** 确定性是代价：工作流代码内禁随机数/系统时间/外部 API/LLM/文件 IO（放 Activity）、禁遍历无序 HashMap（排序或 LinkedHashMap）、禁依赖 runId；Replay test 验证当前代码与历史 Event 兼容，失败=非确定性(intrinsic 或 code change)；SDK 提供 Workflow.currentTimeMillis()/Workflow.sleep() 替代。LLM/agent 步骤本质非确定但放 Activity 后编排仍可靠。

**独点3** 语义=工作流逻辑 exactly-once、Activity at-least-once（event history 避免重复副作用）；Signal-With-Start 解决离线（信号到达时若工作流未启动则先启再投）；幂等成为工作流身份+消息契约属性（连点三次 clock-in 只产生一次）；retry 按原因分类（可重试连接错误 vs 立即 nonRetryable 的文档不存在）；saga 补偿与 happy path 同函数 try/catch。边界：不适合大规模并行 GPU 仿真（新数据便宜时 PPO 类更优）、需版本管理计划。

**来源与判非**：docs.temporal.io workflow-execution + docs.temporal.io Event History + learn.temporal.io Java durable execution guide + temporal.io/blog field operations（WebSearch 2026-12-01 全文逐字）。与 §r777A reconcile/§r785A finalizer/§r807B Process Manager 分工（那些管协调/补偿/状态机落地，本条管"崩溃后从事件历史重放回退"的执行语义）。豆包自留地 WB 0 落地。
