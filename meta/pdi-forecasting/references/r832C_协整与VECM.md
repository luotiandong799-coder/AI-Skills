# r832C · 协整与 VECM 全文

> 来源：statsmodels 0.9.0 官方 `coint_johansen` 文档 + Number Analytics《Complete Guide to VECM for Time Series Analysis》（均 WebFetch 200 全文逐字，2026-11-30 实拉）。落地：SKILL.md §三十九（1.32.1→1.33.0）。

## 选型
Situation → model（逐字）：All series I(0) → VAR in levels；I(1) and **not** cointegrated → VAR in first differences；I(1) and cointegrated → VECM（equivalently, a VAR in levels with the cointegration restriction）；I(1) cointegrated 却硬差分 → "Misspecified: the differenced VAR omits the long-run information in the levels."
Cointegration："Two series y_t and x_t, both I(1), are cointegrated if some linear combination z_t=y_t−βx_t is stationary, I(0)."；n 变量系统可有 0..n−1 个独立组合，其数 r 是 cointegration rank，系统有 n−r 个 common stochastic trends。是否协整是经验问题不可假定。

## 方程与 Π 秩
水平 VAR(p)：`y_t=A_1 y_{t−1}+…+A_p y_{t−p}+u_t`。两边减 y_{t−1} 重组：
`Δy_t = Π y_{t−1} + Σ_{i=1}^{p−1} Γ_i Δy_{t−i} + u_t`，
`Π = A_1+…+A_p−I_n`，`Γ_i = −Σ_{j=i+1}^{p} A_j`。
rank(Π)=0 → Π=0，无协整，退化为差分 VAR；=n → 满秩，水平平稳，用水平 VAR；0<r<n → 协整，`Π=αβ′`，α、β 均 n×r。β 列=cointegrating vectors（长期关系，`β′y_{t−1}` 是 equilibrium errors 向量）；α=loading/adjustment matrix，`α_ij` 表示变量 i 对关系 j 上期偏离的反应强度，`α_ij=0` → 变量 i 不向该关系调整（对其 weakly exogenous），恢复均衡的担子落在其他变量上。Γ_i 抓差分短期动态。
Identification and signs：α、β 不可单独识别——任意可逆 r×r 矩阵 Q 有 `αβ′=(αQ)(βQ^{−1}′)′`；软件一般把 β 前 r 行归一为单位块，读系数前先确认归一化；对 `y_t−βx_t`，稳定调整要 `α_y<0`（y 高于均衡 `z_{t−1}>0` 时必须回落）。

## Johansen 定秩
最大似然估全系统，用特征值 `λ̂_1>…>λ̂_n`：
- Trace：`λ_trace(r) = −T Σ_{i=r+1}^{n} ln(1−λ̂_i)`，H0: rank≤r vs H1: rank>r。
- Max-eigen：`λ_max(r,r+1) = −T ln(1−λ̂_{r+1})`，H0: rank=r vs H1: rank=r+1。
从 r=0 逐级检验，"the estimated rank is the first r you fail to reject"。临界值非标准、依变量数与 deterministic case，用软件对该情形给的值。两检验小样本可冲突、对滞后阶与确定性设定敏感 → 邻近滞后阶 + 邻近确定性情形做稳健性检查。
statsmodels `coint_johansen(endog, det_order, k_ar_diff)`：endog=(nobs_tot x neqs) with presample；det_order −1=no deterministic terms / 0=constant / 1=linear trend；k_ar_diff=Number of lagged differences in the model。返回 `eig` 特征值、`evec` 特征向量、`lr1` trace statistic、`lr2` max eigenvalue statistic、`cvt`(neqs x 3) trace 临界值 90/95/99%、`cvm` max-eig 临界值、`method="johansen"`、`r0t` residuals for ΔY、`rkt` residuals for Y−1、`ind` 特征值顺序。Reference：Lütkepohl 2005, *New Introduction to Multiple Time Series Analysis*, Springer。
R `urca::ca.jo` 的 `K` 是**水平 VAR 阶数** → `K = k_ar_diff + 1`；`ecdet` ∈ none/const/trend；`type="trace"` 或 `"eigen"`；urca 只对 <11 变量系统给临界值。

## Engle–Granger vs Johansen（逐字对照）
| Feature | Engle–Granger two-step | Johansen |
|---|---|---|
| Idea | Regress one level on the others, then test the residual for a unit root | Maximum likelihood on the full VECM; tests the rank of Π |
| Number of relations | Finds at most one, and depends on which variable is on the left-hand side | Tests for several, symmetric in the variables |
| Adjustment coefficients | Obtained in a second step | Estimated jointly with the cointegrating vectors |
| Typical use | Two variables, a quick check | Systems of three or more variables, or when more than one relation is plausible |
残差基础检验要自己的临界值（residuals 来自估出的回归，常规 Dickey–Fuller 表不适用）。原始来源 Engle & Granger (1987)、Johansen (1991)。混合单整阶 → ARDL bounds testing。

## 诊断与预测
诊断四件：① 残差自相关 `res.test_whiteness(nlags=10)`（portmanteau/Ljung–Box，通常意味滞后不足）；② 正态 `res.test_normality()`（Jarque–Bera 型；Johansen 估计受非正态影响小于检验，但厚尾/异常值仍要注意）；③ 稳定性——VAR 表示的特征多项式根除选定 rank 隐含的 n−r 个单位根外应在单位圆外，多出单位根=rank 设太高、爆炸根=误设；④ 结构突变——单次 regime shift 可伪装单位根或掩盖协整，画均衡误差 `β̂′y_t` 应均值回复而非游走。
其他工具：`res.irf(periods)` 脉冲响应、`res.test_granger_causality(...)` 短期 Granger 因果；协整系统里变量可经调整项响应，即使其滞后差分各自不显著——下结论前看联合证据含 α。
预测：`res.predict(steps=5)` 给水平点预测、`alpha=0.05` 给区间；长期性质 "long-horizon forecast errors of the equilibrium error stay bounded, whereas the levels' own forecast intervals keep widening because the common stochastic trends remain."。与简单基准（random walk、differenced VAR）滚动样本外用 RMSE/MAE 比，MAPE 在序列近零时失真，差异显著性用 Diebold–Mariano。协整在真实且稳定时改善长期预测；短视界优势可能很小，rank 选错可变负。
Common mistakes：跳过单整阶检验（单位根检验短样本低功效）；选错确定性情形（改检验分布与常数解释）；变量/滞后过多（参数量随变量数平方增长）；不看 β 归一化；把无约束 β 当经济理论；无协整硬上 VECM（rank=0 用差分 VAR、I(0) 用水平 VAR）；忽略结构突变。

## 判非
与 §r820C ARIMA（单序列自相关）、§r815C GARCH（方差聚集）、§r762C 回测协议（DM 检验引用）分工；不覆盖混合单整阶（ARDL）、非线性协整、threshold cointegration。全库 0 机制专节（协整/Johansen/VECM/ARFIMA/长记忆/高斯过程均 0）；豆包自留地 WB 0 落地，按「增＝加厚现有」0 新建。
