# r880C PDI · 粒子滤波 / 序贯蒙特卡洛（SMC）

> 学习轮 r880C · 2026-12-01 · 一手实拉存档 · 模块 PDI · 主技能 meta/pdi-forecasting

## r880C · 粒子滤波：非线性非高斯状态空间用带权粒子云逼近后验

### 独点1 · Bootstrap filter 三动作与似然估计
Bootstrap filter（Gordon 1993）每步三动作：
1. **投影**：从状态转移分布 `P(X_t | X_{1:t-1}, θ)` 采样粒子。关键优势——"only requires sampling from the state-space transition distribution, rather than evaluating its density"，适合似然仅由模拟器隐式定义的复杂模型；renewal 模型中状态依赖完整历史（非马尔可夫）。
2. **加权**：按观测模型给粒子打分 `w_{i,t} = P(y_t | x̃_{i,t−L:t}, y_{1:t−1}, θ)`。这一项必须能评价概率/密度。
3. **重采样**：按权重有放回重采样（Multinomial/systematic），得到等权粒子代表 t 时刻后验；这一步降低粒子退化、把算力集中到高权粒子。

权重边缘均值 `w̄_t = (1/N)Σ P(y_t | x̃_{i,t})` 是一步预测似然 `P(y_t | y_{1:t−1}, θ)` 的 Monte Carlo 估计；`log-likelihood = (1/T)Σ log w̄_t`（似然的 predictive decomposition）。这个无偏似然估计可喂给 PMMH（particle MCMC）做参数后验：用 bootstrap filter 估计似然 + Metropolis-Hastings 采样 θ。粒子似然估计标准差最佳落在 1.2–1.3，可据此指导 N 选择。

### 独点2 · 滤波 vs 平滑、粒子退化与 fixed-lag
- **滤波** `P(X_t | y_{1:t}, θ)`：只重采样当前粒子 x_t，实时分析只能用这个。
- **平滑** `P(X_t | y_{1:T}, θ)`：每步重采样整段历史 x_{1:t}，用了未来数据、不确定性更低。原因——"resampled past particles are effectively re-weighted according to current data"。

particle degeneracy：T 大时若每步重采样完整历史，早期时间点只剩少数不同轨迹，平滑近似变差。缓解 = **fixed-lag resampling**，只重采最近 L 步 `x_{t−L:t}`，得 `P(X_t | y_{1:t+L}, θ)`；当 `X_t` 在给定 `y_{1:t+L−1}` 下与超过 L 步未来的数据条件独立时该近似精确。renewal 模型中 L 须大于最大 serial interval，若有报告延迟还须大于最大 reporting delay。非马尔可夫模型即使只求滤波后验也必须用 fixed-lag 保历史一致。

粒子数 N：越大近似越准但越慢。判据——跨多次运行隐藏态估计是否稳定（"if the estimates are stable between runs, N is likely sufficient"）；验证可模拟数据看是否恢复真值，或对比有解析解的模型（如 EpiFilter）。示例中 N=1000 估似然、N=100000 做最终推断。自适应重采样常用 ESS：`Neff = 1/Σw²`，当 `Neff < N/2` 触发系统重采样（arXiv:2511.01281 代码逐字）。

### 独点3 · 预测、边界与报告四件
多步预测：把未来数据当 "missing by design"，从 X_T 反复采样状态转移生成 `X_{T+1..T+k}`，再从观测分布采样 `Y_{T+k}`。"消除概率"转成投影问题：未来 28 天零新增的粒子轨迹占比即消除概率估计。缺失数据（如废水只在特定日采样）令观测分布=1 并跳过当天重采样（所有隐藏态等可能）。

边界：SMC 是序贯重要性采样的蒙特卡洛近似、非解析推断；非马尔可夫必须用 fixed-lag；似然估计有方差（标准差 1.2–1.3 为宜）会影响 PMMH 混合；PMMH 收敛诊断用 `R̂ < 1.05` 且 ESS > 100。

报「用了粒子滤波」四件 = ①状态转移是否只需采样（不必算密度）/ ②观测模型是否可评价 / ③目标是滤波还是平滑及 L 取值 / ④N 与似然标准差。

与 §r836C GPR（核结构假设 + 解析后验）、§r864B conformal（任意预测器套分布无关覆盖区间）分工。

### 来源与判非（2026-12-01 全文逐字）
- arXiv:2503.18875 v1《A primer on inference and prediction with epidemic renewal models and sequential Monte Carlo》：bootstrap filter 投影/加权/重采样原文、Algorithm 4.1 fixed-lag、滤波 vs 平滑、退化、N 选择、predictions/projections/elimination，WebFetch 200 全文逐字。
- arXiv:1703.06206《Sequential Monte Carlo Methods in the nimble R Package》：bootstrap filter Gordon 1993、权重公式、degenerate 定义、Algorithm 1 bootstrap filter 逐字。
- arXiv:2511.01281《Particle Filter Made Simple: A Step-by-Step Beginner-friendly Guide》：1D 跟踪代码、`Neff = 1/sum(weights²)`、`Neff < N/2` 触发系统重采样逐字。
- arXiv:1810.09920《Clustering Time Series with Nonlinear Dynamics》补充材料：BPF 似然无偏估计 `p̂(y|θ)=∏_t (1/S)Σ_s g(x_t^s, y_t; θ)` 逐字。
- 豆包自留地 WB 0 落地。
