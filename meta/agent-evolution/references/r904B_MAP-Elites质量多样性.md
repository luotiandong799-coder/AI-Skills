# r904B · MAP-Elites / 质量多样性（Quality Diversity）

> AI · 2026-12-08 实拉。≥2 独立域一手：Edgepedia 中英双词条《MAP-Elites》全文 WebFetch 200 逐字（含 11 条原始文献著录）+ arXiv:1504.04909（Mouret & Clune 2015《Illuminating search spaces by mapping elites》）+ alphaXiv arXiv:2303.12803（PBT-MAP-ELITES）交叉 + pyribs / pymap_elites 实现。

## 一、定位：照亮搜索空间，不是找单一最优
- Edgepedia 逐字："MAP-Elites (Multi-dimensional Archive of Phenotypic Elites) is a quality-diversity optimization algorithm that maintains a grid archive of the best solution found in each cell of a user-defined feature space, so that it returns a large set of high-performing but qualitatively different solutions rather than a single optimum."
- 由 INRIA 机器人研究者 Jean-Baptiste Mouret 与 Jeff Clune 2015-04-20 提出（arXiv:1504.04909），与 Novelty Search with Local Competition（NSLC）并列为质量多样性（QD）两大奠基算法。
- 目的逐字："to 'illuminate' a search space: to create a map of high-performing solutions at each point in a space defined by dimensions of variation the user chooses"；药厂例子=看药效如何随分子大小与生产成本变化。
- 论文自陈三好处：①揭示性能与关注维度的关系；②产出多样且强的解集；③"broader coverage of the search space means it usually arrives at a superior overall result compared with leading search techniques"。

## 二、机制：两次评价 + 网格存档
- 每个解的评价返回两样东西，逐字："a fitness value measuring quality, and an n-dimensional behavioral descriptor (also called a feature descriptor) describing how the problem is solved." 描述符是问题相关、用户定义的属性（如机械臂末端位置、机器步态）。
- 行为空间切成 niches，集合叫 map / archive；每格只存该 descriptor 下已知最优解（elite）。
- 迭代逐字："random elites are chosen, variation operators such as mutation and crossover are applied, and the new solutions compete with existing elites according to their behavioral descriptors: a candidate is stored if its cell is empty or if it outperforms the current occupant."
- 初始从固定分布采样填存档；Mouret & Clune 的表述里"each iteration then selects cells uniformly at random and perturbs each occupant with fixed-variance isotropic Gaussian noise"。因选择均匀，"diversity is acquired passively: more bins tend to fill over time and, once filled, they are not forgotten"。

## 三、指标与度量
- 原论文引入 global performance / global reliability / opt-in reliability；QD-score 指标由 Pugh et al.（2015/2016 Frontiers in Robotics and AI《Quality Diversity: A New Frontier for Evolutionary Computation》）提出。

## 四、变体谱系（判重用，别混为一谈）
- **CVT MAP-Elites**：存档不必是规则网格，用 centroidal Voronoi tessellation 按质心划 niche，允许规则网格难表达的形状与分辨率。
- **MENOV（MAP-Elites + Novelty）**：原始 MAP-Elites "does not preferentially explore under-represented behaviors"，MENOV 让选择概率正比于 novelty 来修正。
- **MEPGD（+ Passive Genetic Diversity）**：每 bin 存两个个体，对抗严格 per-bin elitism 在"需穿过低适应度区才能进步"时的停滞。
- **CMA-ME（Fontaine et al. 2019 arXiv:1912.02400）**：把 MAP-Elites 存档与 CMA-ES 自适配结合，用 full-rank 高斯分布替固定方差扰动，按"对存档的改进"排序，"candidates that discover new cells ranked above those that only improve existing cells"；标准连续基准上"more than doubles MAP-Elites performance"，Hearthstone 上同时比 CMA-ES 与 MAP-Elites 更高质量更广多样。
- **ME-MAP-Elites（Cully 2020 arXiv:2007.05352）**：多 emitter 异质启发式 + bandit 动态选择，六任务（100 维优化到机器人运动）上更快得多样高质解集，无协同场景优雅退化到最优对比算法。
- 后继还有 Differentiable Quality Diversity（Fontaine & Nikolaidis NeurIPS 2021）；软件实现 pyribs 与 pymap_elites（含 CVT 变体）。
- 与 NSLC 关系逐字："NSLC stores solutions in an unstructured container using a distance threshold in feature space, whereas MAP-Elites uses a structured grid in which niches are explicitly defined rather than passively emergent." 后有统一框架把两者视为不同算子组合的同一 QD 算法。

## 五、与 RL/自改进的接口（PBT-MAP-ELITES）
- alphaXiv arXiv:2303.12803：PBT-MAP-ELITES 把 PBT（§r894B）与 MAP-ELITES 结合，完全去中心化、各自进化群体；"in any environment containing 'traps' or deceptive rewards, PBT-MAP-ELITES's pursuit of diversity makes it possible to find high-fitness solutions that standard PBT misses"。
- 每个 agent 独立 replay buffer（不共享）——共享缓冲会引入 off-policy 问题，隔离才能扩到大规模群体而训练稳定；用 JAX + QDax 向量化群体与环境。
- PGA-MAP-ELITES 则结合 MAP-ELITES 与策略梯度，是 SOTA 基线之一。

## 六、报"用了 MAP-Elites"四件事
① 行为描述符 BC 是什么、几维（用户定义，决定网格）；② 存档粒度（规则网格/CVT）与更新规则（格空或更优才存）；③ 用哪个 emitter/变体（原始均匀 / CMA-ME / MENOV / ME-MAP-Elites）；④ 指标报 QD-score 而非只看单最优 fitness。

## 七、判非（与既有 AI 节分工）
- 与 §r894B PBT：PBT 联合优化种群 θ 与超参 h、发现 schedule、目标单一最优；MAP-Elites 目标是一整张多样高质解图，PBT-MAP-ELITES 是二者结合而非同义。
- 与 §r823B RND 好奇心 / §r792B 课程学习 / §r885B DAgger：那些改奖励或数据分布，MAP-Elites 改的是"选择谁、按什么维度存档"。
- 与 §r776A Hyperband/§r780A BO/§r784A MAML：那些找单一最优配置/初始化，MAP-Elites 出解集。
- 与 §r838B QMIX 多智能体价值分解异命题。全库 0 专节（仅 knowledge-base 配套词）；豆包自留地 WB 0 落地。
