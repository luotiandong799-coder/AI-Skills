# r900B · IRL 逆强化学习：从演示反推奖励，奖励函数不唯一是本质困难

> AI · 2026-12-07 实拉，≥3 独立域一手交叉（arXiv GAIL Ho&Ermon 2016 + arXiv CIRL Hadfield-Menell et al. 2016 + Ziebart 2008 MaxEnt IRL 经 Google Scholar/UT Austin 讲义著录）。零虚构，逐字来源见末节。
> 定位：与 §r733C 离线策略评估（propensity/IPS）、§r808B DPO（偏好对分类）、§r760A 安全探索（学的过程受约束）分工——那些都假设奖励/偏好信号已知或可评估，本章管"奖励函数本身要从专家演示里推出来"这一前置问题。全库 IRL/逆强化 0 专节。

## 一、问题设定：IRL 与 RL 方向相反

- RL：给定奖励函数 R，学最优策略 π。
- IRL：给定专家演示轨迹（最优 agent 在 (s₀,a₀),(s₁,a₁)… 的行为），**输出一个奖励函数，使最优 agent 在该奖励下复现这些动作**；再用 RL 从该奖励生成策略。
- GAIL 原文逐字："Consider learning a policy from example expert behavior, without interaction with the expert or access to reinforcement signal. One approach is to recover the expert's cost function with inverse reinforcement learning, then extract a policy from that cost function with reinforcement learning. This approach is indirect and can be slow."
- UT Austin 讲义逐字："In many cases, we can treat humans as optimal agents and try to mimic humans — If we can learn a reward function from examples, then we can use that reward function to generate a policy using RL"，举自动驾驶为例——奖励调参几乎不可能，但有人类驾驶的海量数据。

判据：**IRL 的产出是"奖励函数"，不是策略本身**；直接学策略那是 imitation learning / behavioral cloning，不是 IRL。

## 二、本质困难：奖励不唯一（ill-posed / 歧义）

- UT Austin 讲义逐字："Extremely difficult — there are infinite possible reward functions to generate a given policy"；"Slight variations in reward function components and weights lead to wildly different policies"。
- 硅基参考著录 Ziebart 2008 明言 IRL 针对"reward function ambiguity problem"。
- 歧义的具体来源（讲义）：① 专家并非最优时"which reward function is optimal"无法判定；② 多条策略可能生成同样轨迹，无法消歧；③ **偏好早分支的路径**（prior work "favors paths that branch earliest"）。
- MaxEnt IRL（reinforcementlearningworkbook 逐字）："IRL needs additional principles to choose a good reward from many possible explanations"——必须加一个归纳偏置才能从众多可行奖励里选一个。

判据：**看到"从演示学到了奖励"就要问"用什么原则消歧"**——没有消歧原则的 IRL 是不可识别的。

## 三、三条主流解法（消歧原则各不同）

1. **Maximum Entropy IRL（Ziebart et al. AAAI 2008, pp.1433-1438）**：在匹配专家特征期望的策略中，选**熵最大**的那个（"among policies that match expert feature expectations, choose the one with maximum entropy"），解释演示但不变得过度自信。Google Scholar 著录原文摘要："we develop a probabilistic approach based on the principle of maximum entropy. Our approach provides a well-defined, globally normalized distribution over decision sequences"。机制：轨迹概率 P(τ)∝exp(Σr(s,a))，目标 L=E_{τ∼π_E}[r(τ)]−log Z，梯度 ∇L=E_{expert}[f(τ)]−E_{model}[f(τ)]（**专家行为减模型行为，在特征空间里匹配**）；用前向-后向算法在大规模状态空间算轨迹概率。UT Austin 讲义注"Principal of maximum entropy: given prior information about a distribution, the best approximation is the distribution matching the data with the largest uncertainty"。
2. **GAIL（Generative Adversarial Imitation Learning, Ho & Ermon, arXiv:1606.03476）**：绕开"先 IRL 再 RL"的两步间接路径，**直接从数据抽策略**——原文逐字："We propose a new general framework for directly extracting a policy from data, as if it were obtained by reinforcement learning following inverse reinforcement learning. We show that a certain instantiation of our framework draws an analogy between imitation learning and generative adversarial networks, from which we derive a model-free imitation learning algorithm that obtains significant performance gains over existing model-free methods in imitating complex behaviors in large, high-dimensional environments." 本质：判别器区分专家与学习者轨迹（对抗），生成器（策略）骗过判别器，等价于隐式学奖励。
3. **CIRL（Cooperative Inverse Reinforcement Learning, Hadfield-Menell/Dragan/Abbeel/Russell, arXiv:1606.03137）**：把 IRL 重构成**合作部分信息博弈**——原文逐字："A CIRL problem is a cooperative, partial-information game with two agents, human and robot; both are rewarded according to the human's reward function, but the robot does not initially know what this is. In contrast to classical IRL, where the human is assumed to act optimally in isolation, optimal CIRL solutions produce behaviors such as active teaching, active learning, and communicative actions that are more effective in achieving value alignment." 并证"optimality in isolation is suboptimal in CIRL"、可归约成 POMDP。这是**价值对齐（value alignment）的形式化定义**。

判据：**三法消歧原则不同**——MaxEnt 用"熵最大"、GAIL 用"对抗判别"、CIRL 用"人机合作博弈+主动教/主动学/交流"。不要说"用了 IRL"而不点名是哪一种。

## 四、边界与现代困难

reinforcementlearningworkbook 逐字列出 classic IRL 三个问题（在 tabular 小规模好用，高维暴露）：
1. 常需**手工特征 f(s,a)**——在基于图像的机器人/运动控制/杂乱真实场景里会崩塌（AIRL 用深度网络训练的判别器替代手工特征匹配）；
2. 从窄训练轨迹学到的奖励在**新状态漂移**（不同光照/姿态/动力学）；
3. 匹配特征期望可能要**在每次梯度步里跑一遍 RL**，在深度 RL 里昂贵、有噪、不稳定（GAIL 的动因）。

其他边界：MaxEnt IRL 假设专家近最优、特征线性组合奖励；CIRL 是人类在环的博弈设定，不是纯离线演示；GAIL 要求与专家同分布的状态访问。判据：**奖励可迁移性（OOD 稳健性）是 IRL 落地的真门槛**，别把"匹配了训练轨迹"当"学到了真奖励"。

## 五、判非与分工

- 与 §r733C OPE：OPE 用 propensity/IPS 评估"新策略是否更好"，假设奖励已知；IRL 连奖励都未知，是更前置的问题。
- 与 §r808B DPO：DPO 把 RLHF 重参数化成偏好对分类，仍以人类偏好标签为信号；IRL 从行为演示反推，无需偏好标签或奖励信号（GAIL 原文"without interaction with the expert or access to reinforcement signal"）。
- 与 §r760A 安全探索：那条约束"学的过程"，本条解决"奖励从哪来"；正交。
- 与 §r784A MAML / §r792B 课程学习 / §r801C SAC 等：那些是给定目标下的策略优化/元学习，IRL 是目标（奖励）推断层。
- 豆包自留地 `wb-execute-discipline` / `wb-context-compressor` WB 0 落地。

## 来源（一手，逐字核验）

1. **arXiv:1606.03476**《Generative Adversarial Imitation Learning》Jonathan Ho, Stefano Ermon，2016-06-10 ——WebFetch 200 摘要逐字（IRL→cost→RL 间接且慢；GAIL 框架直接抽策略；GAN 类比；model-free 大规模高维性能增益）。第一独立域，原始论文一手。
2. **arXiv:1606.03137**《Cooperative Inverse Reinforcement Learning》Dylan Hadfield-Menell, Anca Dragan, Pieter Abbeel, Stuart Russell，2016（v4 2024）——WebFetch 200 摘要逐字（value alignment 形式化；合作部分信息博弈；双方按人类奖励但机器人初始不知；active teaching/active learning/communicative actions；POMDP 归约；isolation 最优在 CIRL 次优）。第二独立域，原始论文一手。**抓错 ID 如实登记**：初拉 1606.03137 以为是 MaxEnt IRL，实为 CIRL，改作第二域独立点。
3. **Ziebart, Maas, Bagnell, Dey《Maximum Entropy Inverse Reinforcement Learning》AAAI 2008 pp.1433-1438** ——Google Scholar 著录页（WebSearch 逐字摘要"probabilistic approach based on the principle of maximum entropy / well-defined globally normalized distribution over decision sequences"）+ UT Austin CS391r 讲义 PDF（WebSearch 逐字：奖励不唯一/奖励微变策略巨变/无限奖励函数/专家非最优歧义/早分支偏好/最大熵原理）+ reinforcementlearningworkbook 与硅基参考中文著录（MaxEnt 公式 P(τ)∝exp、梯度=专家特征−模型特征、三问题、AIRL 动因）三源交叉。第三独立域。AAAI 官方 PDF 直链 WebFetch 本地回退禁用如实登记未纳入。

均 2026-12-07 实拉。
