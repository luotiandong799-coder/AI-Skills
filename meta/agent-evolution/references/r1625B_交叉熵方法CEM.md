# r1625B-1 · 交叉熵方法 CEM：用 KL 最小化把搜索分布压到精英样本上（AI · 2026-12-26 实拉）

> 判重五重锁：全库 `Cross-Entropy Method` / `CE method` / `交叉熵方法` / `cross-entropy method` 0 命中（`CEM` 的 3 处命中均为无关缩写，经查非本命题）；GH 自用仓 `gh search code "cross-entropy method"` 0 命中；四态＝增（加厚现有 `agent-evolution`）；豆包自留地 0 落地。

## 来源（≥3 独立域一手，2026-12-26 实拉）

1. Pieter-Tjerk de Boer, Dirk P. Kroese, Shie Mannor, Reuven Y. Rubinstein, *A Tutorial on the Cross-Entropy Method*（2003-09-02）, https://web.mit.edu/6.454/www/www_fall_2003/gew/CEtutorial.pdf
2. Zdravko I. Botev, Dirk P. Kroese, Reuven Y. Rubinstein, Pierre L'Ecuyer, *The Cross-Entropy Method for Optimization*, Handbook of Statistics vol. 31 (2013) ch. 3, https://www.sciencedirect.com/science/chapter/handbook/pii/B9780444538598000035
3. Growbotics Robotics Glossary, *Cross-Entropy Method (CEM)*（MPC 规划器与失效模式）, https://robotics.growbotics.ai/zh-Hant/glossary/terms/cross-entropy-method
4. WalkingLabs《模型预测控制(MPC)与交叉熵方法(CEM)》, https://walkinglabs.github.io/hands-on-world-models/chapters/03-data-and-first-model/04-mpc-and-cem.html ；《基于世界模型的规划》https://essentials-of-eai-research.readthedocs.io/en/latest/zh/world_models/planning
5. 交叉快照：Kurtland Chua et al., *PETS*（arXiv:1805.12114）与 Danijar Hafner et al., *PlaNet*（2019）均以 CEM 作动作序列规划器（引文与摘要见 alphaxiv 1805.12114）。

## 独点 1｜出身与机制：把优化翻成稀有事件估计，再用 KL 最小化迭代重拟合

- **出身**：Rubinstein 1997 为复杂随机网络稀有事件概率估计提出自适应重要性采样，用 **Kullback–Leibler 距离（即交叉熵）** 度量采样分布与「集中在稀有事件上的分布」的差距；Rubinstein 1999/2001 发现「找到近优解」本身可视为稀有事件——随机采样命中近优区的概率极低——于是把优化问题转成稀有事件估计，得到 CEM。名称来自重拟合一步最小化交叉熵（KL）。
- **两阶段主循环**（MIT 教程 Algorithm 3.3）：初始化参数 `v̂₀=u`；第 t 轮 ① **Generate** 从 `f(·; v̂_{t−1})` 抽 N 个样本并打分；② **Update** 取 `γ̂_t = S_(⌈(1−ρ)N⌉)` 即 (1−ρ) 样本分位数为精英阈值，只用 `S(X) ≥ γ̂_t` 的精英样本解交叉熵最小化，得 `v̂_t`。对指数族，闭式解退化为**精英样本的 MLE**（如高斯/伯努利即精英样本均值与方差/成功频率），所以实现常简化成「抽 N → 排序 → 取前 ρN → 用精英重估分布参数」。
- **收敛形态**：序列分布 `f(·; v̂₀), f(·; v̂₁), …` 收敛到退化测度（Dirac），即概率质量压到单个（近）最优解；它统一了许多群体式启发优化（Botev 等：combinatorial、continuous 与 noisy optimization 均适用，目标函数可带噪声/需仿真估计）。
- **升维解释**：`J(a)` 的分布随迭代向高分位移动；每轮把分位阈值 `γ̂_t` 从「稀有」逐步抬到近优，等价于逐层缩小搜索盒。

## 独点 2｜可操作参数：ρ、N、α、停止 d，以及与 RL 策略搜索的接法

- **平滑更新**：`v̂_t = α·ŵ_t + (1−α)·v̂_{t−1}`，`0.4 ≤ α ≤ 0.9` 经验最好（α=1 即不平滑）。原因：离散分布（如伯努利各分量）一旦某个概率变成 0 或 1 就永不再变，平滑防止过早锁死。
- **样本量与精英率**：目标分布有 k 个待估参数时须 `N = c·k`（c>1）。节点型（SNN）`N = c·n`，`5 ≤ c ≤ 10`；边型（SEN）`N = c·n²`。`ρ ≈ 0.01`（n≥100 时）；n<100 取 `ρ ≈ ln(n)/n`。例：max-cut/网络问题用 N=1000, ρ=0.1；TSP 实例用 ρ=0.01、α=0.7、N=10n²。
- **停止**：连续 d（常取 5）轮 `γ̂_t = γ̂_{t−1} = … = γ̂_{t−d}` 即停。
- **连续/组合两种形态**：连续问题用高斯族（均值+方差/协方差，常只取对角）；组合问题用独立伯努利族（每分量一个概率），按精英样本中该位为 1 的频率更新，收敛到二进制退化向量。
- **RL 策略搜索**：把每个状态的动作概率当伯努利参数，轨迹总回报当 S；MIT 教程迷宫例（20×20 网格、带失败/穿墙概率与高惩罚）取 N=1000、ρ=0.03、α=0.7，5–10 轮迭代到达目标，不需要 Q 值反向传播。

## 独点 3｜用作采样规划器时的边界：CEM ≠ MPPI ≠ RL 算法，防方差早坍缩

- **模型基 RL 角色**：在 PETS（Chua 2018）与 PlaNet（Hafner 2019）里，CEM 优化的是**长度为 H 的动作序列**，不是策略参数；每个样本经学习到的动力学模型前向 rollout 算累计成本，精英重拟合 `μ,σ`，迭代若干轮后取均值/最优序列（典型：N 500–1000、精英比例约 10%、迭代 5–10、视界 5–30 步）。MPC 滚动时域＝**只执行第一个动作**，下一步用新观测重规划，通常把上一轮均值平移暖启动。
- **与 MPPI 的区别**：CEM 对前 ρN 个精英**硬截断、等权**重拟合；MPPI 用 `exp(−cost/λ)` 给所有样本**软加权**（保留全部样本信息，收敛更平滑）。CEM 更简单、更通用，但更易早熟。
- **三大失效边界**（Growbotics / WalkingLabs）：① 样本成本随视界长度与动作维度快速上升；② 方差过早收缩到局部最优——落地须设**方差下界**（示例代码 `sigma = clamp(sigma, min=1e-3)`）或做时间相关噪声；③ 优化器会钻学习模型的误差空子（对远离训练数据的动作给不该有的低成本）——须对远离数据的动作加惩罚，且迭代不是越多越好。
- **定位**：CEM 是通用无导数优化器，**不是强化学习算法**；在模型基 RL 中它只负责规划，学习发生在模型或价值函数。与现有 AI 技能分工：CMA-ES（按排名学协方差、连续黑盒）、蚁群 ACO（离散构造+信息素）、模拟退火（Metropolis 接受+温度调度）、贝叶斯优化（代理模型+采集函数）、MAP-Elites（质量-多样性档案）、PETS/PlaNet 型世界模型规划（本条即其规划内核）互补不并存。
- **落地报四件**：① 分布族（高斯/伯努利/非参数）与参数；② ρ 与 N（及 c）；③ α 与停止 d；④ 方差下界/暖启动/斥远惩罚，以及对照组（随机射击或 CMA-ES）。

## 触发词

Cross-Entropy Method、CEM、交叉熵方法、CE method、KL 最小化、rare-event simulation、精英样本、elite fraction、smoothing parameter、方差坍缩、variance floor、采样规划、MPC、MPPI、PETS、PlaNet、模型基 RL、组合优化。
