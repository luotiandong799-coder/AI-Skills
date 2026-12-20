# r1489C · 死信队列 DLQ（EI · 2026-12-20 实拉）

> 判重五重锁：SKILL 节标题 + refs 目录（24 篇无同名）+ module-memory/EI + co-learn 全库 0 专节；四态=增（加厚现有 ei-reliability）。与 r1384C 镜像/单测、r1381C 蓝绿正交：本条专管"反复失败的消息如何隔离、诊断、重放"。

## 一、定义与要解决的两坏结局
- DLQ 是独立队列，收容系统无法成功投递/处理的消息，供检查而非静默丢弃或永久重试（AWS SQS / Azure Service Bus 定义，insightful-data-lab.com/2026/03/03/dead-letter-queue/）。
- 没有 DLQ 时，永远失败的消息只有两种坏下场：①无休止重投、堵住队列、烧消费者容量；②被丢弃、失败无声消失。DLQ 给第三条路——隔离、诊断、修复后重放（redisson.pro/glossary/dead-letter-queue.html）。
- **毒消息（poison message）**：无论重试多少次都不会成功的消息——畸形 payload、消费者不认识的 schema 变更、缺反序列化器、业务逻辑直接拒绝的字段。重试纯属浪费；在严格有序队列里单个毒消息还能堵住后面所有消息、把一个坏 payload 变成整体停顿（redisson.pro；vetoralabs.com/system-design/concepts/messaging/dead-letter-queues）。

## 二、进入 DLQ 的触发与三个旋钮
- **投递次数耗尽**：SQS 用 redrive policy 的 maxReceiveCount 控制消费端可接收次数；Azure Service Bus 在 peek-lock 被 abandon 或锁过期时递增 delivery count，默认上限 10 以 MaxDeliveryCountExceeded 移入 DLQ（insightful-data-lab）。
- **过期/消息级问题**：开启 dead-lettering 后 Service Bus 把过期消息以 TTLExpiredException 移入；超大 header、session entity 缺 session id、超过转发跳数也会 dead-letter。应用也可显式决定（收到畸形 payload 主动 dead-letter），并把异常类型与堆栈写进 dead-letter reason/description 供日后诊断（insightful-data-lab）。
- **三参数**：①maxReceiveCount（典型 3–5：太低则瞬时故障也进 DLQ、太高则毒消息耗重试资源）②visibility timeout（设得比真实处理时间短会在消息仍在处理时重投、把正在成功的活耗尽次数；AWS 建议 ≥函数 timeout 6×）③DLQ retention（vetoralabs；awslabs.ai/aws/sqs/lambda-and-dlq）。
- **retention 算术陷阱**：SQS 标准队列过期基于原始入队时间戳、移动到 DLQ 不改变它——在源队列待 1 天的消息，在 retention=4 天的 DLQ 里 3 天后即被删。故 DLQ retention 必须设得比源队列长。Service Bus 走另一套：DLQ 里不遵守 TTL、无自动清理，消息一直留到人取走并 complete（insightful-data-lab）。

## 三、监控、重放与工程要点
- **按深度报警而非只按错误**：AWS 文档支持对"消息移入 DLQ"设 alarm；响应目标由业务影响、时限、留存期决定（如要求 1 小时内响应的工作流就设 1 小时），要指定 owner 而非假设通用间隔（insightful-data-lab）。DLQ 深度突增常是新 bug/schema 变更/下游 outage 的第一信号（vetoralabs）。
- **重放（redrive）纪律**：修根因→用小批 DLQ 消息测试→再小批重放全量；未修根因就重放会再次失败并循环回 DLQ。**重投意味着记录可能被应用两次，批量重放前目的端写入必须幂等**（接 r739A 幂等键 / r1413B）（insightful-data-lab；vetoralabs）。
- **顺序与 FIFO**：AWS 建议不要在 FIFO 队列上用 DLQ，若打乱精确消息/操作顺序会改变语义（insightful-data-lab）。
- **区分可重试/不可重试**：校验失败永远别重试（每次同样失败）；immediate/fixed/exponential backoff/exponential+jitter 按场景选（高并发用 jitter）（blog.michaelsam94.com/message-queue-dead-letter-handling）。
- **partial batch response**：Lambda 事件源映射开启 ReportBatchItemFailures 后只让失败消息重试，否则一个坏消息让整批（含已成功）重投（awslabs.ai）。
- **通用化**：数据管道里叫 error table / rejects folder / validation set-aside，操作问题相同——谁被告警、原因如何分类、修正记录如何重新引入、期间上报总数是否已知短缺（insightful-data-lab）。**最该点名的失败模式：没人读的 DLQ 与数据丢失无异，还多一层"数据是安全的"错觉。**

## 来源（≥5 独立域一手逐字，均 2026-12-20 检索）
1. Insightful Data Lab https://insightful-data-lab.com/2026/03/03/dead-letter-queue/
2. Redisson glossary https://redisson.pro/glossary/dead-letter-queue.html
3. Vetora system design https://vetoralabs.com/system-design/concepts/messaging/dead-letter-queues
4. AWS Unofficial Labs https://www.awslabs.ai/aws/sqs/lambda-and-dlq
5. Michael Sam 工程博客 https://blog.michaelsam94.com/message-queue-dead-letter-handling
