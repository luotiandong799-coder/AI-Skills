# r1381H · Gossip 协议与 SWIM 故障检测（OI 模块 · 2026-12-16）

## §r1381H · Gossip 协议与 SWIM 故障检测（OI · 2026-12-16 实拉，≥2 独立域一手，3 独点；全文见 `references/r1381H_Gossip协议.md`）

- **独点1 · ** ★去中心化成员/状态传播：每轮每节点随机联系 k（常1-3）个对等节点，带宽 O(k) 与 N 无关，无单点故障；O(log N) 轮收敛（ epidemic 模型：阶段1感染倍增、阶段2未感染按 e 衰减）。代价=最终一致性而非立即一致。
- **独点2 · ** 两种模式分工：Anti-entropy（反熵，周期比对摘要如 Merkle 树做修复、保证收敛，适合漏更新修复）vs Rumor-mongering（谣言传播，新消息热列表快速扩散+自然冷却，适合实时状态广播）。SWIM 故障检测用 indirect ping（A 探 B 失败请 C/D 代探）消除局部网络抖动误判——★超时不能证明节点死亡（丢包/过载/分区/暂停可同因）。
- **独点3 · ** 与编排器-工人（§r1378H）分工——那条管任务拓扑与委派，本条管节点成员发现/故障检测/状态最终一致。应用于 Cassandra/Consul/Dynamo；UDP 优先（免握手开销）。

> 来源：Cornell CS《Epidemic Protocols/Gossip is Good》讲义（Demers Xerox PARC 1987、抗熵数学推导） · bytedepth.cn Gossip与SWIM 深度解析 · Tencent Cloud Gossip协议详解（六度分隔/fan-out） · tinycto.tv Scuttlebutt 反熵收敛。判重：全库 0 命中，四态=增。
