# r1457C · 公平队列调度：WFQ/GPS 虚拟完成时刻 vs DRR 赤字轮询（EI · 2026-12-19 实拉）

> 来源：≥6 独立域一手，均 2026-12-19 实拉。
> 1. Wikipedia《Weighted fair queuing》https://en.wikipedia.org/wiki/Weighted_fair_queuing （PGPS 定义、O(log n)、"within one packet transmission time"、virFinish 公式、WF²Q 修正超前、权重比例、leaky bucket 延迟界）
> 2. Wikipedia《Deficit round robin》https://en.wikipedia.org/wiki/Deficit_round_robin （Shreedhar-Varghese1995、DC/Qi 算法伪码、O(1) vs WFQ O(log n)、长包负权重、PQ+DRR 混合）
> 3. 华为技术支持《拥塞避免和拥塞管理概述》https://support.huawei.cn/enterprise/zh/doc/EDOC1100352666/8e515729 （WRR 按报文个数/DRR 按报文长度、WFQ 短报文优先降抖动、时延敏感业务短板、PQ+WRR/PQ+DRR）
> 4. Emory 大学 CS《Deficit Round Robin》https://www.cs.emory.edu/~cheung/Courses/558/Syllabus/11-Fairness/DRR.html （量子/赤字计数器伪码、加权公平保证公式、NS 实现与 UDP/TCP 争用实证）
> 5. 波士顿大学《WFQ》https://ipsit.bu.edu/sc546/sc441Spring2003/wfq/wfq.htm （GPS 理想不可实现、虚拟完成时刻 F(i,k,t)=max{F(i,k−1,t),R(t)}+P、WFQ 逐包模拟 GPS、IP precedence 权重、RSVP 带宽保证）
> 6. algorithm.tamnd《Deficit round robin》https://algorithm.tamnd.com/deficit-round-robin/ （O(1) 证明、Qi≥M 每轮至少发一包、FIFO per flow、无空闲信用、FQ-CoDel RFC8290、surplus DRR/DRR+/hash flow、四个坑）
> 7. SIGCOMM2003《Stratified Round Robin》https://conferences.sigcomm.org/sigcomm/2003/papers/p239-ramabhadran.pdf （时间戳调度 O(log N) 排序瓶颈、DRR 简单但延迟界差、WFQ/WF²Q O(N)、O(log N) 以下必有 ∝N 的 GPS 相对延迟下界）

## 独点 1 · GPS 是理想参考，WFQ/PGPS 是它的逐包近似（差一个最大包发送时间）

- **GPS（Generalized Processor Sharing）**：流体模型，各流按权重连续共享链路，理想完美公平；但要求无限小包、不可实现。
- **WFQ（=PGPS, packet-by-packet GPS）**：并行模拟一个参考 GPS 服务器，给每个包算**虚拟完成时刻** `virFinish = virStart + packet.size / R_i`，`R_i = w_i/Σw · R`；每次链路空闲时选 virFinish 最小的包发送。波士顿大学公式 `F(i,k,t) = MAX{F(i,k−1,t), R(t)} + P(i,k,t)`。
- **★保证**：WFQ 近似 GPS"to within one packet transmission time, regardless of the arrival patterns"——每包相对 GPS 最多晚一个最大包发送时间。若某流漏桶约束，可给端到端延迟界。
- **★WF²Q 修正一个不对称**：WFQ 可以"超前" GPS（比 GPS 还早发）；WF²Q 给每包加虚拟开始时刻，只选"在参考 GPS 下已开始服务"的包，得到 worst-case fairness。代价：维护参考 GPS 服务器，复杂度 O(N)。
- 复杂度：WFQ 每包要选最小 virFinish → O(log n)；权重由管理员定，无唯一"公平"定义。

## 独点 2 · DRR 用赤字计数器把复杂度压到 O(1)，代价是短期粗粒度

- **算法**（Shreedhar & Varghese 1995）：N 个队列各有量子 Qi 与赤字计数器 DCi。轮询到非空队列 i：`DCi += Qi`；只要 `DCi ≥ 队头包长` 就发送并从 DCi 减去该包长；队列空则 `DCi = 0`。
- **★公平性**：长期最小速率 `Qi/(Q1+…+QN) · R`。按**字节**公平，不像按包数的 WRR 那样受包长差异影响（华为：WRR 按报文个数、DRR 按报文长度，包长可变时 WRR 拿不到配置比例带宽；DRR 允许负权重保长包被调度）。
- **★复杂度**：若所有 `Qi ≥ 最大包长 M`，每轮每队列至少发一包 → n 个包 Θ(n)、每包 O(1)；无优先队列、无虚拟时间。若 Qi<M，某流可能要 ⌈M/Qi⌉ 轮才发一包，每包 O(M/Q_min)。
- **代价（诚实边界）**：短期粗（一轮最多发 Qi+M 字节）；延迟随"流数×量子"增长、比 WFQ 差；队列空即清零 → 空闲流不攒信用；必须 PQ+DRR 混合（时延敏感业务进 PQ）补语音类短板。
- **★四个实现坑**（algorithm.tamnd）：量子小于最大包→空转浪费且丢 O(1) 界；队列空不清零→空闲流攒信用后突发；一次 dequeue 一包要记住该队列本轮已开始否则重复加量子；把字节公平上界误读成延迟界。

## 独点 3 · 选型：要严格延迟界上 WFQ/WF²Q，要线速简单上 DRR/FQ-CoDel

| 场景 | 选 | 理由 |
|---|---|---|
| 每流严格延迟界、流数不多 | WFQ / WF²Q | O(log n)，延迟界紧；WF²Q 修 worst-case 公平 |
| 大量流、每包预算几个操作（线卡/软件路由/主机队列） | DRR | O(1)，硬件/内核友好；延迟界松可接受 |
| Linux 默认队列规则 | FQ-CoDel (RFC8290) | hash 流队列上跑 DRR + 新流优先列表（短流先走）+ 每队列 CoDel 控延迟 |
| 大流数又要公平 | hash 到固定桶（stochastic fairness queueing）再桶内 DRR | 流数与队列数解耦 |
- **★下界证据**：SIGCOMM2003 指出复杂度低于 O(log N) 的调度器必有与流数 N 成正比的 GPS 相对延迟——"简单"与"紧延迟界"不可兼得，这是权衡不是实现好坏。
- 其他 GPS 近似：Self-Clocked Fair Queuing / Virtual Clock（不算参考 GPS 但要按时间戳排序，仍 O(log n)）；Leap Forward Virtual Clock 粗化时间戳到 O(log log n) 但需复杂结构。

## 独点 4 · 与 EI 既有可靠性条目的分工

- §r841A 限流令牌桶/漏桶/GCRA 管"以什么速率放行单客户端"；§r1413B 负载卸载管"过载时丢谁保谁"；本条管"多个流/队列之间怎么分带宽"——三者正交：限流定合同速率、卸载定过载丢弃、公平队列定份额分配。
- r769B Bulkhead 舱壁隔离管"资源池切分防耗尽"，本条管"切池后按什么规则分配份额"。
- 与 OI 的竞争消费者（r1219）、加权分流/金丝雀（r1384B）、工作窃取（r1413A）异命题：那些是任务/流量分发拓扑，本条是**队列调度算法**。

## 落地触发词
公平队列 / fair queuing / WFQ / PGPS / GPS / 加权公平 / DRR / deficit round robin / 赤字轮询 / 虚拟完成时刻 / 量子 / 赤字计数器 / FQ-CoDel / WF²Q / 加权轮询 WRR / 拥塞管理。

**提升层**：工具（队列调度选型表与量子下限校验）/ 工作流（带宽份额与延迟界权衡）/ 可复用 Skill（"限流还是卸载还是公平队列"三问分流）。
