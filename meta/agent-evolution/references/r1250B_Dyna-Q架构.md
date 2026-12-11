# r1250B · Dyna-Q / Dyna 架构：一次真实转移用三次（AI · 2026-12-11 实拉，≥4 独立域一手交叉）

> 全文。正文摘要见 `SKILL.md` §r1250B。来源均为 2026-12-11 WebSearch 逐字，URL+日期在末节登记。与既有 AI 条目分工：§r780A 贝叶斯优化 / §r1219K RND / §r1242B NoisyNet 改的是探索或目标；本条是 **model-based RL 的最简原型——学模型 + 用模型生成数据训 Q**。

## 一、Dyna 架构：直接学习 + 模型学习 + 规划，一次转移用三次

- chenk.top 逐字：`Dyna 是首个清晰阐述 Model-Based 循环的系统。每次真实的状态转移会被使用三次`：① 直接学习，用真实 `(s,a,r,s')` 更新 Q；② 模型学习，把转移存入表格模型 `M(s,a)→(r,s')`；③ 规划，随机采样 n 个曾见过的 `(s,a)` 对查询模型，基于这些"想象"的转移额外执行 n 次 Q 更新。
- ben-air 三组件逐字：`Agent / Environment / Model M / Q-Learning` 四块：环境返回真实 `(s,a,r,s')`；模型存 `(s,a)→r,s'`（确定性或计数估计 `P(s′|s,a)`）；规划从已访问 `(s,a)` 均匀采样，用模型生成 `(s,a,r̂,ŝ')` 对 Q 做同样的 Q-learning 更新。`Model M:表格记录 R̂(s,a)、ŝ′=f(s,a)(确定性)或计数估计 P(s′|s,a)`。
- 伪代码（ben-air 逐字）：`Direct RL: Q[s,a] += α(r + γ·max Q[s_next] − Q[s,a])`；`Model[(s,a)]=(r,s_next)`；`Planning: for _ in range(n_plan): s_p,a_p = random.choice(visited_sa); r_p,sp_p = Model[(s_p,a_p)]; Q[s_p,a_p] += α(r_p + γ·max Q[sp_p] − Q[s_p,a_p])`。
- 判据：**Dyna 是「学模型 + 用模型生成数据训 Q」的最简原型**；三组件可独立替换（模型结构与学习算法 / 搜索控制即假设状态动作选择 / 强化学习规则 / 反应策略表示）——CSDN 地瓜逐字。

## 二、用计算换样本：规划步数 n 的杠杆与代价

- chenk.top 逐字：`在确定性 GridWorld 中，将规划步数 n 从 0（即普通 Q-Learning）增至 50，收敛所需的 episode 数量骤降一个数量级，因为每次真实交互现在触发了 51 次 Bellman 更新，而非仅 1 次`。
- datascience 图解逐字：`使用 Dyna-Q，我们找到了可以在 17 步内解决网格世界问题的最优路径`；`规划步骤的另一个好处是对整个网格的动作价值有更好的估计。由于间接更新针对的是存储在模型内部的随机转换，远离目标的各个状态也会得到更新。相比之下，在 Q-learning 中，动作价值从目标缓慢传播，导致对网格的映射不完整`。
- 代价逐字：`规划在计算成本和现实世界探索之间引入了权衡`。
- 判据：**n=0 退化为普通 Q-learning**；规划的价值在「一次真实样本撬动多次虚拟更新」，但计算成本与探索权衡不可忽略——不是「规划越多越好」。

## 三、Dyna-Q+：非平稳环境的探索 bonus（κ√τ）

- datascience 逐字：`Dyna-Q+ 会持续跟踪每个状态-动作对在与环境的真实交互中最后一次尝试后的时间步数。考虑一个产生奖励 r 的转换，该转换在 τ 时间步内未被尝试过。Dyna-Q+ 在进行规划时会表现得好像该转换的奖励为 r + κ√τ，其中 κ 足够小（实验中为 0.001）`。`这种奖励设计上的改变鼓励智能体持续探索环境。它假设一个状态-动作对未被尝试的时间越长，该对的动力学发生变化或模型不准确的可能性就越大。`
- CSDN 地瓜逐字（更新式）：`Q(s,a) ← Q(s,a) + α[r + κ√τ(s,a) + γ·max_a′ Q(s′,a′) − Q(s,a)]`；`τ(s,a) 表示自上次在真实环境中执行 (s,a) 以来经过的时间步数，而不是累计执行次数`；`用 τ 而不是 n，是为了与规划步数 n 区分`。
- 原论文做法逐字：`Dyna-Q+ 为了让探索奖励能通过规划传播，还允许规划访问从未尝试过的动作。原论文的做法是以非空的初始模型启动，对未尝试动作假设其奖励为 0、状态不变，并在假设经验上随机选择动作`。
- datascience 实证：基础 Dyna-Q 与环境都「迅速收敛到保持不变的最优解」，100 步后出现的最佳路径（紫色传送门）两种算法都没找到；Dyna-Q+ `在第 100 个回合之前，智能体探索了整个网格...一旦紫色传送门在第 100 个回合出现，智能体就找到新捷径...直到 400 个回合结束，智能体将持续更新`。
- 判据：**τ 是「距上次真实尝试的时间」不是累计次数**；bonus 用于对抗模型过期（非平稳），不是通用探索奖励。基础 Dyna-Q 只对真实试过的 (s,a) 建模，Dyna-Q+ 要额外允许虚拟访问未试动作才能让 bonus 传播。

## 四、Dyna 家族与关系边界

- CSDN 地瓜逐字：`Dyna-AHC:学习规则是 AHC(Adaptive Heuristic Critic 自适应启发式评价器)，用状态价值与动作偏好描述策略，规划近似策略迭代`；`Dyna-Q:学习规则是 Q-learning，只维护 Q(s,a) 一张表，规划近似值迭代`；`Dyna-Q+:在 Dyna-Q 上加入探索奖励`；`Dyna-Q−:不带探索奖励的 Dyna-Q，作为对照`。
- 与相邻方法分工（ben-air 逐字表格）：动态规划=已知 P,R 全状态 Bellman 迭代；Dyna-Q=在线学习表格模型+随机采样 (s,a) 模拟 Q 更新；MCTS=可模拟环境/规则+树搜索；Dreamer/MBPO=神经网络动力学+隐空间/ensemble rollout。
- 错误模型风险逐字（chenk.top）：`用计算换样本。但它也暴露了一个所有现代方法都必须面对的问题：在错误模型上规划会直接将偏差注入价值函数。在表格化、确定性环境中，这几乎不可见；但一旦使用神经网络建模并在长时程任务中 rollout，误差会指数级累积。`
- 判据：**模型误差在表格确定性环境几乎不可见，在神经模型+长时程 rollout 指数累积**；这是 Dreamer/MBPO 等现代方法要额外处理的核心问题。与 agent-evolution 已落 PER（样本选择分布）/ RND（奖励分布）/ NoisyNet（权重噪声）分工：Dyna 改的是**数据来源层**（模型生成的虚拟转移）。

## 五、边界

- GridWorld 17 步/n=50/κ=0.001/第 100 回合传送门均为论文或教程设定下的例证数值，绑原设定，不写成通用工程事实。
- Sutton 1990/1991 年份在不同来源表述为「1990 提出」或「1991 论文」，如实登记分歧，不强行统一。

## 六、来源（URL + 日期）

- `https://chenk.top/zh/reinforcement-learning/05-model-based强化学习与世界模型`（Chen Kai《Model-Based 强化学习与世界模型》Dyna 蓝图/一次转移三次/n=50 收敛骤降，WebSearch，2026-12-11；第一独立域）
- `https://www.ben-air.cn/02.开发-21.Reinforcement_Learn/RL-03.算法分类与选型-13.Dyna-Q/`（Ben-air Dyna-Q 三组件/伪代码/Dyna 家族对比表，WebSearch，2026-12-11；第二独立域）
- `https://datascience.org.cn/temporal-difference-learning-and-the-importance-of-exploration-an-illustrated-guide`（Towards Data Science《TD 学习与探索的重要性》图解，Dyna-Q/Dyna-Q+ κ√τ/17 步/传送门实验，WebSearch，2026-12-11；第三独立域）
- `https://d-robotics.csdn.net/6b0937d3e5f4ca4eff945326.html`（地瓜机器人《Dyna 从核心架构到 Dyna-Q 与 Dyna-AHC》四可替换组件/家族/τ 更新式，WebSearch，2026-12-11；第四独立域）
- `https://modelers.csdn.net/69a78cc27bbde9200b9d1930.html`（魔乐社区《Dyna-Q 算法》Q-planning 流程，WebSearch，2026-12-11；交叉）
