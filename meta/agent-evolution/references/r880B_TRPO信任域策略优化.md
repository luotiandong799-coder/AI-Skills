# r880B AI · TRPO 信任域策略优化

> 学习轮 r880B · 2026-12-01 · 一手实拉存档 · 模块 AI · 主技能 meta/agent-evolution

## r880B · TRPO：把策略更新钉在 KL 球内换单调改进

### 独点1 · 动因与"约束 KL 而非参数距离"
vanilla policy gradient 的危险：一次过大的更新可能让原本可用的策略彻底崩溃且无法挽回。TRPO（Schulman, Levine, Moritz, Jordan, Abbeel，UC Berkeley，ICML 2015 / arXiv:1502.05477）约束的不是参数距离，而是新旧策略**动作分布**之间的 KL 散度。

关键判据：参数差小 ≠ 行为差小——两个差别很大的参数向量可以编码近乎相同的策略，而一个微小的参数变化也可能翻转动作概率（函数逼近的不规则性）。所以约束 `||θ_new − θ_old||` 没有行为意义，约束 KL 才是行为层的信任域。这正是"trust region 是 parameterization-invariant 的"的原因：按策略变化而非原始 θ 计量，约束可跨网络设计迁移。

### 独点2 · 代理目标、单调保证与工程三件
目标：在代理优势上最大化
`max_θ E[ π_θ(a|s) / π_old(a|s) · A^π_old(s,a) ]`，约束 `mean KL(π_old || π_θ) ≤ δ`（δ 典型 0.01、经验区间 0.001–0.05）。其中 `r(s,a)=π'/π` 是 importance ratio，把"新策略下的动作期望"用旧策略样本估计回来。

单调改进定理（Schulman 2015）：`J(π') ≥ L(π') − C · D_max_KL(π || π')`，C 与 γ、reward 范围相关。含义：只要新策略在 KL 意义下离旧策略不远，代理目标 L 就是真实 J 的下界，优化下界即保证真实改进——这是 vanilla PG 没有的保证。论文另有惩罚版（把 KL 当 penalty 加权），单调下界保证针对惩罚版成立；约束版以严格保证换可用步长。

工程三件（为何 TRPO 贵）：
1. 费雪信息矩阵 `F = ∇²_θ D_KL`。
2. **共轭梯度**解 `F⁻¹g` 得自然梯度方向 `ŝ = F⁻¹∇L`——不显式构造/求逆 F，只用 Fisher-vector product；自然梯度是参数化不变的步。
3. **line search** 回退步长，确保 mean-KL ≤ δ 且确实带来改进；步长初值 `β = √(2δ / gᵀF⁻¹g)`。

两变体：single-path（model-free 可用）、vine（需把系统恢复到特定状态，通常只在仿真中可行）。论文实证：同一 TRPO 方法学游泳/跳跃/行走步态与直接从像素打 Atari，"tends to give monotonic improvement, with little tuning of hyperparameters"。

### 独点3 · 与 PPO 的分工与选型
同一信任域的两种解法：
- PPO（Schulman 2017）把 KL 硬约束换成 `clip(ratio, 1−ε, 1+ε)` 的一阶软约束（ε 常 0.1–0.2），可 Adam + GPU 批处理，成工业默认。PPO-Penalty 把 KL 变软惩罚、β 自适应但效果不稳。
- TRPO 是二阶精确版：CG + line search 每步都做，贵、难 GPU 向量化、更新频率低于 PPO。

如今 TRPO 多用于：安全关键 / 难评估环境要原则性保证；PPO 的 clip 太钝时；作为 PPO 裁剪的理论锚点（两者解同一 trust-region 问题的两条路）；自然梯度观点影响了 policy-metric RL 与许多现代方法。

边界：单调保证针对惩罚版、约束版换可用步长；实践中观测到的是鲁棒性而非逐次严格单调。报「用了 TRPO」四件 = δ 取值 / KL 是 mean 还是 max / 是否 CG 求自然梯度 / 是否 line search 兜底。

### 来源与判非（2026-12-01 全文逐字）
- arXiv:1502.05477 v1 / v2 / v3 + pdf（Schulman 等，surrogate objective、单调定理、two variants single-path 与 vine、"robust performance ... little tuning" 原文逐字，WebFetch 200）。
- sgdbs.github.io《RL Chapter8 TRPO 与 PPO：信赖域与策略梯度的工程化》：代理优势推导、单调不等式、δ≈0.01、CG + line search、PPO-clip 软约束逐字。
- techlearnbase《Trust Region Policy Optimization: Constrained Policy Updates》：natural gradient 参数化不变、F⁻¹∇L、CG 不求逆、对照表（Vanilla PG / TRPO / PPO 的 bound、solve cost、robustness、GPU-friendly）、Fisher-vector product 逐字。
- essentials-of-eai research readthedocs《信赖域方法：TRPO 与 PPO》：步长公式 `β = √(2δ / gᵀF⁻¹g)`。
- jovanaeducation《信賴域策略最佳化》：惩罚版单调保证、约束版以严格保证换可用步长。
- 与 §r797C PPO 裁剪（一阶软约束）分工；豆包自留地 WB 0 落地。
