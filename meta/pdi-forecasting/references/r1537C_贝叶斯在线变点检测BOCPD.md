# r1537C · 贝叶斯在线变点检测 BOCPD：用运行长度后验做因果预警（PDI · 2026-12-22 实拉）

> 轮次：r1537-C｜模块：PDI｜落地：`meta/pdi-forecasting` 1.73.0 → 1.74.0
> 判重五重锁：PDI SKILL 正文/refs、module-memory/PDI/MEMORY.md、co-learn 台账 0 专节（「变点」19 处均为 CUSUM/§r1455C Markov 区制转换/离线分段等异命题；BOCPD「贝叶斯在线变点」全库 0）；四态 = 增（加厚现有），豆包自留地 0 落地。

## 一、模型与递推（Adams & MacKay 2007, arXiv:0710.3742）

变点 = 序列生成参数的骤然变化。多数贝叶斯方法做**回顾性分段**，BOCPD 做**因果预测滤波**：在时刻 t 只使用 `x_{1:t}` 精确推断当前「运行长度」`r_t`（自上一次变点以来的观测数）的后验分布 `P(r_t | x_{1:t})`，并给出下一步预测分布。

- **更新分解**（hazard + UPM）：
  - 增长（未变）：`P(r_t = r_{t−1}+1 | x_{1:t}) ∝ P(r_{t−1}|x_{1:t−1}) · UPM(x_t | r_{t−1}, x_{1:t−1}) · (1 − H(r_{t−1}+1))`
  - 重置（变点）：`P(r_t = 0 | x_{1:t}) ∝ Σ_{r_{t−1}} P(r_{t−1}|x_{1:t−1}) · UPM(x_t | r_{t−1}, x_{1:t−1}) · H(r_{t−1}+1)`
  - `UPM` = 该运行段下新点的先验预测密度（unconditional prior predictive）；归一化常数之积即边际似然/证据，可用于调 hazard 与先验。
- **危险率 H(r)**：给定已持续 r 点，下一点发生变点的条件概率。常数 `H=1/λ` ⇒ 变点间隔几何分布、期望运行长度 λ；可放宽为依赖 r 或学习的 hazard。
- **共轭指数模型**：每段参数从先验抽取并独立，Normal-Gamma 共轭下 UPM 为 Student-t，只需携带充分统计量，单段更新 O(1)。论文三个真实演示：油井测井（均值跳变，高斯未知均值方差）、道琼斯日收益（零均值、方差分段恒定）、煤矿周事故数（泊松过程）。
- **复杂度**：不剪枝时时刻 t 有 t 个候选运行长度，单步 Θ(t)、总计 Θ(n²)，内存 Θ(t)；丢弃后验质量低于阈值（如 `1e−4`）或设最大运行长度上限（如 200）后平均近似 O(1)，最坏仍线性。Fearnhead & Liu (2007) 的重采样粒子法可给有界复杂度与误差控制。

## 二、判定规则与经典陷阱

- **固定 hazard 下 `P(r_t=0) = 1/λ` 在平稳期也被钉在危险率附近**（dsfb-database 文档明确点破）：用固定 `P(r_t=0)>τ` 会在明显跳变上也退化，应看 **MAP 运行长度骤降**（Adams & MacKay §2.1 图 3 的点判据，如 MAP 连续下降 ≥2 步）或后验热图上「对角脊线中断、新脊线自 0 起」。
- **run-length 约定差 1**：不同实现中 `r_t=0` 表示「变点在下一点」还是「当前点属于新段」，对齐位置时必须核对 Algorithm 1 vs Figure 1(b) 的约定（fchavelli/tsseg 明确记录此坑）。
- **检测时刻必然滞后于真实变点**：在线滤波需要新机制的若干观测才积累起信念；变化幅度相对段内噪声越小，延迟越长。报的是「统计上不可否认的时刻」，不是变点起点。
- **阈值不改变后验**：`τ` 只影响列出哪些报警，可在同一次运行后重新解读；MetricGate 示例 λ=0.01、阈值 0.50 下 0 个报警，因信念分散在多运行长度上，调低到 0.3–0.7 区间才显出候选。
- **误报来源**：轻尾似然下离群点会被当成变点 ⇒ 用 Student-t 或混合似然做稳健段；过度 Informative 先验（如过大 κ）会在早期压制真实变化；多变量注意通道独立性假设。
- **无理论保证的原版**：BOCPD 的误报率/检测延迟长期无严格非渐近分析；R-BOCPD（Alami 等 AISTATS 2020, PMLR v119）重启简化版首次给出匹配下界的误报率控制与高概率检测延迟界，优于 Improved GLR。

## 三、与既有方法的分工与判据

| 方法 | 性质 | 与 BOCPD 的区别 |
|---|---|---|
| CUSUM / 多重 CUSUM（§r1400C 等） | 频率学派在线，需已知/设定前后分布，可用 ARL₀ 校准 | BOCPD 给完整概率后验与预测分布，不需要已知前后密度，只需先验 |
| PELT | 离线精确惩罚分段 | BOCPD 严格因果、不看未来 |
| Markov 区制转换（§r1455C） | 离散隐状态可反复进出的循环区制 | BOCPD 把「段内参数独立、每段重置」建成运行长度增长/归零的 HMM，状态空间随 t 增长 |
| 粒子滤波（§r880C） | 通用非线性非高斯状态空间 | BOCPD 在共轭指数类里可精确推理；非共轭时才回退 SMC/高斯近似 |

- **判据（报 BOCPD 必写四件）**：① 段模型与先验（Normal-Gamma / 已知方差 / Poisson / Student-t）；② hazard 口径与期望运行长度 λ；③ 判定规则（MAP 骤降 vs `P(r_t=0)>τ`，run-length 约定）；④ 剪枝阈值与检测延迟声明。
- **适用**：传感器/服务器指标/市场微结构/生物信号的实时预警，且误报与漏报成本不对称、可据后验设阈值。

## 四、来源（2026-12-22 逐字实拉，≥5 独立域）

| # | 来源 | URL |
|---|---|---|
| 1 | Adams & MacKay《Bayesian Online Changepoint Detection》arXiv:0710.3742 原文 PDF（2007-10-19） | https://arxiv.org/pdf/0710.3742.pdf |
| 2 | arXiv 摘要页 DOI 10.48550/arXiv.0710.3742 | https://arxiv.org/abs/0710.3742v1 |
| 3 | algorithm.tamnd · Bayesian online changepoint detection（递推、复杂度、陷阱、变体） | https://algorithm.tamnd.com/bayesian-online-changepoint-detection |
| 4 | MetricGate 繁中文档与计算器（λ、阈值、Normal-Gamma、解读与限制） | https://metricgate.com/docs/zh-tw/bocpd-online-changepoint |
| 5 | docs.rs `dsfb_database/baselines/bocpd`（MAP 骤降判据与固定 hazard 退化说明） | https://docs.rs/dsfb-database/0.1.0/dsfb_database/baselines/bocpd/index.html |
| 6 | fchavelli.github.io/tsseg《BOCD online》（run-length 约定、剪枝、白噪声误报率） | https://fchavelli.github.io/tsseg/detectors/bocd_online.html |
| 7 | Alami, Maillard & Féraud《Restarted BOCPD achieves Optimal Detection Delay》AISTATS 2020 PMLR v119 | https://proceedings.mlr.press/v119/alami20a/alami20a.pdf |
| 8 | rdocumentation.org · R 包 RegimeChange `bocpd` 文档 | https://www.rdocumentation.org/packages/RegimeChange/versions/0.1.1/topics/bocpd |
