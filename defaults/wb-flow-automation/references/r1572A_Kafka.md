# r1572A · Kafka 消费者组（OI · 2026-12-23 真实来源实拉）

- 载体：`defaults/wb-flow-automation/SKILL.md` v1.32.0
- 模块：OI｜判重五重锁：SKILL.md / module-memory / KB / co-learn / 文件名 0 专节；四态=增（加厚现有，0 新建）；豆包自留地 0 落地；GH 自用仓 `luotiandong799-coder/AI-Skills` 0 同主题专节。
- 核心判据：分区是并行与顺序的单位，组内一个分区只交给一个消费者，offset 由组自行提交

## 三独点
1. 每个 topic 分区是有序不可变追加日志、记录有唯一 offset；消费者组订阅全部分区，组内分区独占保证分区内顺序，组间互不干扰实现广播
2. rebalance 在成员增减或分区数变化时重分配 ownership，期间消费暂停；提交 offset 决定恢复点，先提交后处理会丢消息，先处理后提交会重复
3. 增加消费者不能超过分区数，否则空转；分区键决定同键有序，键倾斜会造成热点分区，扩容需改分区数并注意键重映射

## 一手证据与 URL（2026-12-23）
- https://kafka.apache.org/0100/documentation.html
- https://kafka.apache.org/documentation/
- https://docs.confluent.io/kafka/design/consumer-design.html?ref=200lab.io

## 模块记忆落点
- Kafka 消费者组内单分区仅由单个消费者读取，保证分区内有序；组间独立实现发布/订阅广播
- offset 提交时点决定语义：先提交后处理会丢、先处理后提交会重复，配对下游幂等才能构建可靠消费
- 有效并行度上限为分区数，rebalance 期间暂停；分区键决定同键有序，键倾斜导致热点需单独治理
