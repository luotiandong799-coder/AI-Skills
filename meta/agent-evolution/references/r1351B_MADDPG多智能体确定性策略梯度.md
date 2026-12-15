# r1333B · MADDPG：集中训练一个看全局的 critic，分散执行时每个 actor 只看自己

- 模块：AI｜落地技能：`meta/agent-evolution` SKILL §r1333B → 2.26.0
- 实拉日期：2026-12-15；三轮 B（13 模块实拉主线第 162 批 r1333）
- 独立来源（≥4 域一手，逐字交叉）：
  1. arXiv 原论文 Lowe et al.《Multi-Agent Actor-Critic for Mixed Cooperative-Competitive Environments》`https://arxiv.org/abs/1706.02275` / PDF `https://arxiv.org/pdf/1706.02275`（NeurIPS 2017）
  2. NeurIPS 官方 proceedings `https://proceedings.neurips.cc/paper/2017/file/68a9750337a418a86fe06c1991a1d64c-Paper.pdf`
  3. 腾讯开发者社区《探秘多智能体强化学习-MADDPG算法原理及简单实现》`https://cloud.tencent.com.cn/developer/news/246458`（中文逐字：非平稳性、集中训练分散执行）
  4. 玄策 XuanCe 中文文档 `https://xuance-zh.readthedocs.io/documents/algorithms/marl/maddpg.html`（特性表：CTDE✅/同策略❌/异策略✅/连续离散✅）
  5. Walking Labs《12.2 多智能体强化学习》`https://walkinglabs.github.io/hands-on-modern-rl/chapter14_exploration_marl_hierarchical/marl`（梯度逐项拆解 + 三类 CTDE 方法分工）
  6. FACMAC 论文（NeurIPS 2021）`https://livrepository.liverpool.ac.uk/3141744/1/main_neurips2021.pdf`（§2 回顾 MADDPG 数学形式）

## 独点 1 · 非平稳性根因：同伴策略漂移让"经验回放"和"策略梯度"同时失效
- 传统 RL（Q-learning/policy gradient）不适用于多智能体：训练中每个 agent 策略都在变，从单个 agent 视角环境变得不稳定（其他 agent 行动带来环境变化）。
- 对 DQN：经验回放不再适用——不知道其他 agent 状态时，相同自身状态在不同情况下转移不同（transition 不再服同一分布）。
- 对 PG：环境不断变化使学习方差进一步增大。
- MADDPG 用 DDPG 作基线，核心是**集中训练、分散执行**（CTDE）：训练时 critic 能拿到额外信息（其他 agent 的状态与动作）得到更准 Q；执行/测试时只用 actor，不要 critic 反馈。
- 判据：报"用了 MADDPG"必须点明非平稳性这一动机；只说"多智能体版 DDPG"不算抓住独点。

## 独点 2 · 机制：每个 agent 一个 actor + 一个看联合动作的 critic，梯度只对自己动作求
- 形式：agent i 持 actor μ_{θ_i}(o_i)（只看本地观测 o_i）与集中 critic Q_i(x, a_1,…,a_N)；x=(o_1,…,o_N, 附加全局信息) 可含所有 agent 观测。
- Actor 梯度（玄策/Walking Labs/FACMAC 三源一致）：
  `∇_{θ_i}J(μ_{θ_i}) = E_{x,a~D}[ ∇_{θ_i}μ_{θ_i}(a_i|o_i) · ∇_{a_i}Q_i^μ(x,a_1,…,a_N) |_{a_i=μ_{θ_i}(o_i)} ]`
  ——只对**自己的 a_i 求梯度**，其他 agent 的动作当已知条件（从回放缓冲采样）。
- Critic 目标：`y_i = r_i + γ Q'_i(s', a'_1,…,a'_N)`，目标策略用延迟参数，target actor/critic 软更新（tau）降方差防震荡。
- 特性表（玄策官方）：完全去中心化❌、完全中心化❌、CTDE✅、同策略❌、**异策略✅**、无模型✅、离散动作✅、连续动作✅。
- 为什么稳定：把"同伴会怎么做"从价值评估的隐式假设变成 critic 的**显式输入**；critic 看到实际发生的联合动作，备份目标只依赖后继状态与目标策略，不要求预测同伴当前策略分布 → 非平稳被限制在 actor 面对的同伴采样上，价值评估建立在固定联合转移结构上。
- 每 agent 独立 reward → 适用合作、竞争、混合（predator-prey 等）；OpenAI 同时开源合作/竞争/通信多场景仿真环境。
- 判据：三件必写——critic 输入是否含联合动作 / 梯度是否只对自己 a_i / CTDE 还是完全集中或完全分散。

## 独点 3 · 边界与加固：critic 维度随 N 线性增长；策略漂移可加近似策略/子策略集成
- 可扩展性：critic 输入含所有 agent 观察与动作，维度随 agent 数 N 线性增长，N 很大时 critic 难训练；训练需访问全局信息，部署时未必可得。
- 超参敏感：继承 DDPG 的学习率、网络大小、探索噪声敏感度。
- 对竞争 agent 策略变化的鲁棒性加固（小象学院两条）：
  ① 维护对其他 agent j 真实策略的近似 μ̂_i^j(o_j)（最大化动作对数概率 + 熵正则 λH），目标值中的后继同伴动作用近似策略代替真实目标策略；
  ② 维护 K 个子策略，每回合随机选一个执行、各自回放缓冲，集成目标对子策略取期望。
- 历史定位与现代边界：2017 连续动作 MARL 的 CTDE 基线；现代常与参数共享、agent 间通信网络、值分解组合。论文贡献上仿真实验（合作/竞争/通信环境）的重要性被社区评价为大于算法设计本身。
- 与 CTDE 三大类分工（Walking Labs）：价值分解 VDN/QMIX（§r838B QMIX，单调混合）、actor-critic 型 MADDPG/MAPPO、显式通信 CommNet/TarMAC。MADDPG 是 off-policy 确定性 actor-critic、连续动作；MAPPO 是 on-policy；与 §r902B DDPG（单 agent）、§r900B GAIL（对抗 imitation）异命题。
- 判据：报"多智能体CTDE"要分清是哪一类——值分解/actor-critic/通信；MADDPG 不能与 QMIX 混为一条。

## 与既有条目分工
- §r838B QMIX（价值分解、单调 mixing、离散动作）、§r902B DDPG（单智能体确定性策略梯度）、§r832B IQL（离线 expectile）、§r815B CQL（保守 Q 下界）、§r900B GAIL（对抗模仿）均为不同机制；本条补**多智能体 actor-critic + 联合动作 critic + CTDE** 空位。
- 提升层：AI 技能 MARL 分支的 CTDE 判据检查单。触发词：MADDPG、multi-agent actor-critic、CTDE、centralized training decentralized execution、joint action critic、non-stationarity、deterministic policy gradient、Lowe 2017、1706.02275、QMIX vs MADDPG。
