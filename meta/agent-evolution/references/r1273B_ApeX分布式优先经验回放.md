# r1273B · Ape-X 分布式优先经验回放：行动与学习解耦，百级 actor + 集中式优先 replay + 单 learner（AI · 2026-12-12 实拉，4 独立域一手交叉，3 独点）

> 主题判重：全库 SKILL.md + references + module-memory + co-learn 对 `Ape-X`/`Distributed Prioritized Experience Replay` 无专节（r1250 判重登记「Ape-X/Decision Diffuser 仍 0 专节」）；与 §r796L/§r1244B1 PER（单机优先级采样）、§r1246B PER、§r830B 分布式 RL/QR-DQN（价值分布）、§r902B DDPG（连续动作单线程）、§r797C PPO（在线 on-policy）均异命题。豆包自留地 WB 0 落地，按「增＝加厚现有」0 新建。

## 一手来源（4 独立域，均 2026-12-12 实拉）
- arXiv:1803.00933《Distributed Prioritized Experience Replay》Horgan/Quan/Budden/Barth-Maron/Hessel/van Hasselt/Silver，ICLR 2018——WebFetch 200 摘要 + HTML v1 全文逐字（架构三组件/优先级两阶段/两变体/全部实验数字）。第一独立域·原论文一手。
- alphaXiv 中文镜像 `alphaxiv.org/abs/1803.00933`——WebSearch 逐字（三组件架构中文拆解）。第二独立域·论文解读一手。
- 微信公众号深度解读《当我们以为 Rainbow 就是 Atari 巅峰时，Ape-X 出来把 Rainbow 秒成了渣》——WebSearch 逐字（360 actor/性能翻倍/Pong 半小时/收益归因）。第三独立域·中文技术一手。
- arXiv:2110.13506《Accelerating Distributed Deep RL by In-Network Experience Sampling》——WebFetch 200 全文逐字（Ape-X 架构图+Actor/Learner 算法伪代码+优先级公式）。第四独立域·学术交叉一手。
- PDF 直链本地回退禁用如实登记；Decision Diffuser 因多次 arXiv 号误判（2304.08033/2304.03050/2306.03050 均非该文）本轮弃用，换真空度同等且论文号确证的 Ape-X。

## 独点1 · 三组件解耦：行动(actor)与学习(learner)分离，shared replay 居中
- 摘要逐字：「The algorithm decouples acting from learning: the actors interact with their own instances of the environment by selecting actions according to a shared neural network, and accumulate the resulting experience in a shared experience replay memory; the learner replays samples of experience and updates the neural network.」
- 三组件（论文 HTML + alphaXiv 中文逐字）：① **hundreds of actors 跑在 CPU**，各自环境实例、用共享网络选动作、各自探索；② **集中式共享优先 replay memory** 存所有 actor 的经验；③ **单个 learner 在 GPU** 按优先级采样、更新网络。原文「we use 360 actor machines (each using one CPU core) ... approximately 139 FPS each, for a total of ~50K FPS, which corresponds to ~12.5K transitions」；learner「asynchronously prefetches up to 16 batches of 512 transitions, and computes updates for 19 such batches each second, meaning that gradients are computed for ~9.7K transitions per second」。
- 与 Gorila（分布式 SGD）的关键差异（论文逐字）：「In contrast to Gorila, Ape-X uses a shared, centralized replay memory, and instead of sampling uniformly, it prioritizes, to sample the most useful data more often.」且「All communications are batched with the centralized replay, increasing the efficiency and throughput at the cost of some latency」——批量通信换吞吐、容忍延迟；off-policy 使其能合并多 actor 数据。
- 参数同步频率逐字：「Actors copy the network parameters from the learner every 400 frames (~2.8 seconds)」；replay「soft-limited to 2 million transitions ... median actual size 2035050」。
- 判据：**规模化的是「数据生成」而非「算法本体」**——微信号逐字「整个算法也就是训练架构上发生改变，算法实质并没有变化」「使用的 Frame 是之前方法的 100 倍（极大 exploration）」；单 learner 保持学习集中，扩展靠加 actor。

## 独点2 · 优先级两阶段：actor 在线算初始 |TD|，learner 采样后修正；多样性 ε 探索
- 为什么两阶段（论文逐字）：Prioritized DQN 用「max priority 给新数据」在大规模下失效——actor 推送太快会让新数据永远是最高优先级、造成「myopic focus on the most recent data, which is by construction the least useful」；故让 actor 用本地 Q 值**在线**算初始优先级，「actors compute an initial priority from the temporal-difference error before sending experiences to replay」。
- 优先级机制（论文 + arXiv:2110.13506 逐字）：比例式 `p_t = |δ_t|`，`δ_t = Q(s_t,a_t;θ) − Q(s_{t-1},a_{t-1};θ)`（n-step 版），采样概率 `P(i)=p_i^α/Σp_j^α`，IS 权重 `(N·P(i))^{-β}`；本文 α=0.6/β=0.4（论文实验配置），learner 采样后用新 TD error 覆写优先级（`SetPriority`）。
- 多样性探索逐字：「each actor executes a different policy ... relying on the prioritization mechanism to pick out the most effective experiences」，`ε_i = ε^{1 + i/(N−1)·α}`，ε=0.4、α=7；「Low ε policies allow exploring deeper in the environment, while high ε policies prevent over-specialization」。
- 两个变体（论文逐字）：**Ape-X DQN**=double Q-learning + multi-step bootstrap（n=3）+ dueling 网络，`G_t = R_{t+1}+γR_{t+2}+…+γ^{n−1}R_{t+n}+γ^n q(S_{t+n}, argmax_a q(S_{t+n},a,θ), θ⁻)`（末项为 double-Q bootstrap）；**Ape-X DPG**=DDPG 式确定性策略梯度，Q 网络与策略网络分别优化，策略梯度 `∇_φ q(S_t, π(S_t,φ), ψ)`。
- 判据：**优先级前移到数据生产端 + 不同 actor 不同 ε** 是规模化的两个支点；单机 PER（§r796L）只改「从 replay 按什么概率取」，Ape-X 还改「谁产生数据、初始优先级从哪来」。

## 独点3 · 实证口径与收益归因：墙钟时间减半、数据百倍、多样性而非新鲜度
- 主结果（论文 Table 1 逐字）：57 个 Atari 游戏 median 人类归一化分——**Ape-X DQN 5 天 / 22800M 帧 / 376 CPU 核+1 GPU / no-op starts 434% / human starts 358%**；对比 Rainbow 10 天 / 200M 帧 / 1 GPU / 223%/153%、C51 178%/125%、UNREAL 331%/250%、DQN 79%/68%。摘要逐字「better final performance in a fraction of the wall-clock training time」「without per-game hyperparameter tuning」。
- 数据效率的正确读法：约 114 倍数据（22800M vs 200M）但**一半墙钟时间**（5 天 vs 10 天）、分数近 2 倍 Rainbow——是「用大规模并行换时间 + 最终性能」，不是「更省样本」；样本效率反而低。判据：**「数据效率高」与「墙钟快」是两个不同指标，Ape-X 赢在后者**。
- 扩展性（论文逐字）：8/16/32/64/128/256 actor 各训 35 小时（6 个游戏子集），「performance consistently improved as the number of actors increased」「Speed of data generation scales linearly with the number of actors」；但「the number of learning updates performed does not depend on the number of actors」——加 actor 只加快数据生成，不直接增加学习更新次数。
- 收益归因（附录逐字）：256 actor 时 prioritized 在 9 局中 7 局 ≥ uniform；用 32 actor 每条数据重复 8 次模拟 256 actor 的「新鲜度」**无法复现**同等性能→收益主要来自**数据多样性 + 更多经验**，而非 recency；论文假设「Using a large number of actors with varying amounts of exploration helps to discover promising new courses of action, and prioritized replay ensures that when this happens, the learning algorithm focuses its efforts on this important information」（缓解策略陷入参数空间局部最优）。连续控制 Ape-X DPG 64 actor 在 4 任务上「outperforming a standard DDPG baseline trained for over 10 times longer」。
- 分工与边界：与 §r796L/§r1244B1 PER（单机优先级采样）、§r830B 分布式价值分布（C51/QR-DQN）、§r892B Dreamer（世界模型规划）分工=本条改**数据生成架构 + 优先级生产时机**；局限=依赖大量 CPU（376 核）、主要适用 off-policy（replay 是前提）、on-policy 不适用；代价是数据量巨大与通信批量化带来的延迟。

**不防什么/边界**：不解决 on-policy 算法的并行化；不解决单 learner 成为吞吐上限（学习更新数不随 actor 增）；prioritized 在 256 actor 下并非 9 局全胜（7/9）；100 倍数据换来的是墙钟时间与最终分，不是样本效率。
