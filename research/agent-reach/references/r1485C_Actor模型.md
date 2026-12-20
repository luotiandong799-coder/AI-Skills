# r1485C_Actor模型

## §r1485C · Actor 模型：共享可变状态的替代（OI · 2026-12-20 实拉，Hewitt1973+Agha1986+Lingenic+IMT课件 ≥4 独立域一手，3 独点；全文 `references/r1485C_Actor模型.md`）

**★独点1 · 三原语与无共享状态**：actor 有地址/行为/邮箱，三原语 send/create/become；处理一条消息时可发送、创建 actor、改自己的行为。★没有两块内存被共同触碰⇒按构造无数据竞争，锁在数学上不必要；消息异步、保证送达但跨 actor 无序，计算位置透明(地址不含位置)⇒可迁移/重启。判据：多 agent 协作用消息+隔离状态，别共享可变状态再上锁。
**★独点2 · 监督树容错**：「Let It Crash」——父监督 actor 自动重启失败子 actor 而不拖垮应用；对比线程共享内存模型死锁/竞态/锁争用(线程大量时间等锁)。Erlang/OTP、Akka 为落地实现；ActorRef 是位置无关引用，本地/远程/迁移对调用方透明。判据：把恢复单元显式化为监督层级。
**★独点3 · 诚实边界**：无界非确定性(走出 ω-连续域理论，must-equivalence 依赖公平假设难证)；有损网络无法真正实现「保证送达」，真实系统满足比理论更弱的模型，公平性下证的结论不自动迁移；跨 actor 顺序要靠协议重建；RPC 语义需 client 记住在等回复。判据：别把 actor 模型当万能并发药——共享内存对性能关键代码有时更合适。
- 来源：Hewitt/Bishop/Steiger IJCAI 1973《A Universal Modular ACTOR Formalism》· Agha 1986 配置操作理论 + Agha/Mason/Smith/Talcott JFP 1997 · Lingenic Actor Model 条目 · IMT France《Programmation Concurrente CM7》课件。均 2026-12-20。
- 判重五重锁：全库 `Actor model` 3、`Actor模型` 10(多为泛称)，agent-reach 正文无此节；module-memory OI/co-learn 0 专节。四态=增，豆包自留地 0 落地。触发词：Actor 模型、Hewitt、Agha、mailbox、位置透明、监督树、Let It Crash、share nothing。
