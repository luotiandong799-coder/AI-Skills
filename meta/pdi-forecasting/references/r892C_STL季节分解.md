# r892C · STL 季节分解：LoESS 分解 + 可 robust + 季节时变（PDI · 2026-12-04 实拉）

> 全文归档。正文摘要见 `../SKILL.md` r892C 节。两独立域一手逐字：Hyndman FPP3 §3.6 + statsmodels 官方。

## 定义与分解式

Hyndman《Forecasting: Principles and Practice》3rd ed §3.6 逐字：「STL is an acronym for 'Seasonal and Trend decomposition using Loess', while loess is a method for estimating nonlinear relationships. The STL method was developed by Cleveland et al. (1990), and later extended to handle multiple seasonal patterns by Bandara et al. (2025).」加法分解式 `y_t = S_t + T_t + R_t`（§3.2 逐字 additive：`y_t=S_t+T_t+R_t`，乘法 `y_t=S_t×T_t×R_t`）。乘法可先取对数再反变换：`y=S×T×R` 等价于 `log y = log S + log T + log R`；介于加乘之间用 Box-Cox `0<λ<1`（λ=0 乘法、λ=1 加法）。

## 独点1 · STL 相对经典分解/X-11/SEATS 的优势与不覆盖清单

FPP3 §3.6 逐字列优势：①「Unlike SEATS and X-11, STL will handle any type of seasonality, not only monthly and quarterly data.」②「The seasonal component is allowed to change over time, and the rate of change can be controlled by the user.」③「The smoothness of the trend-cycle can also be controlled by the user.」④「It can be robust to outliers (i.e., the user can specify a robust decomposition), so that occasional unusual observations will not affect the estimates of the trend-cycle and seasonal components. They will, however, affect the remainder component.」——注意 robust 的边界：异常值不影响趋势/季节分量，但**仍落在 remainder 里**。
不覆盖清单（FPP3 逐字）：「it does not handle trading day or calendar variation automatically, and it only provides facilities for additive decompositions.」交易日历效应须先手工调整（如每月按营业天数取均值）；乘法靠取对数绕。这是「STL 能干什么」与「STL 不干什么」必须成对声明的边界。

## 独点2 · 两个窗口旋钮：trend(window) 与 season(window)，default 会漏信号

FPP3 逐字：「The two main parameters to be chosen when using STL are the trend-cycle window `trend(window = ?)` and the seasonal window `season(window = ?)`. These control how rapidly the trend-cycle and seasonal components can change. Smaller values allow for more rapid changes. Both trend and seasonal windows should be odd numbers」——trend window=估计趋势用的连续观测数，season window=估计季节每个值用的连续年数；`season(window='periodic')`（无限窗口）强迫季节逐年相同。默认：单季节期 `season(window=11)`、月度 `trend(window=21)`、多季节期 season window 11/15/19。关键实证警告：默认 trend window 太刚性会把 2008 金融危机信号**漏进 remainder**（FPP3 明确说 default trend window produces a trend-cycle too rigid → signal leaked into remainder），换更短 trend window（如 trend=7）才改善。⇒「用了 STL」要报 trend/season window 取值，不能只说「做了季节分解」。

## 独点3 · statsmodels 参数化与 robust 的实现语义

statsmodels.tsa.seasonal.STL 官方（0.15.0）签名 `STL(endog, period=None, seasonal=7, trend=None, low_pass=None, seasonal_deg=1, trend_deg=1, low_pass_deg=1, robust=False, seasonal_jump=1, trend_jump=1, low_pass_jump=1)`。`robust` 逐字：「Flag indicating whether to use a weighted version that is robust to some forms of outliers.」Notes 逐字：「The original code contains a bug that appears in the determination of the median that is used in the robust weighting. This version matches the fixed version that uses a correct partitioned sort to determine the median.」——robust 靠**加权**（bisquare/中位数决定权重），实现曾有中位数 bug 已修。`*_jump` 逐字：「If larger than 1, the LOESS is used every ... points and linear interpolation is between fitted points. Higher values reduce estimation time」（精度换速度）。`trend` 未提供时取「smallest odd integer greater than 1.5*period/(1−1.5/seasonal)」。`seasonal_deg`/`trend_deg` 取 0 常数或 1 常数+趋势。分工：STL 是分解/描述工具（去季节、看趋势转折），与 §r820C ARIMA/§r803C ETS 预测建模、§r827C EVT 尾部、§r830C Holt-Winters 指数平滑是异命题；X-11/SEATS 是官方统计机构季调（处理 trading day/假期），STL 不自动处理日历效应。落点报四件=加法/乘法（是否取 log）/trend window 与 season window 取值/robust 开否；不拿 STL 当有限样本预测区间。

## 来源与判非

- **一手1** Hyndman & Athanasopoulos《Forecasting: Principles and Practice》3rd ed §3.6 STL decomposition（otexts.com/fpp3/decomposition.html#sec-stl，WebFetch 200 全文逐字：STL  acronym/Cleveland1990+Bandara2025 多季节/四优势/两不覆盖/trading day+仅加法/两窗口默认 season11 trend21/金融危机信号漏 remainder/periodic）——**第一独立域·官方教材一手**。
- **一手2** statsmodels 0.15.0 官方 `statsmodels.tsa.seasonal.STL` API 文档（statsmodels.org/stable/generated/statsmodels.tsa.seasonal.STL.html，WebFetch 200 全文逐字：完整签名/seasonal 须奇数≥7/trend 默认公式/robust 加权 description/median bug 修复说明/*_jump 插值提速）——**第二独立域·官方库文档一手**。
- **判非**：全库 `SKILL.md` / `module-memory` 对 `STL` / `MSTL` / `LoESS` / `季节分解` / `trend(window` **0 专节**（`STL` 字面命中 2 处均为 `almost`/`flags` 等单词字母串误命中，非真分解）；`BSTS` 仅在 §r817C CausalImpact 判非语句出现、`§r830C Holt-Winters` 讲指数平滑季节、`§r803C ETS` 讲状态空间分解，均异命题。豆包自留地 WB 0 落地。按 rules/07 四态判「增＝加厚现有 `pdi-forecasting`」，0 新建 / 0 合并 / 0 删除。来源日期 2026-12-04 逐字。
