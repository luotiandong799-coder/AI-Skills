# r825C · Theta 方法（PDI · 2026-11-29 一手实拉全文）

> 主题：Theta method / Assimakopoulos & Nikolopoulos 2000。落地：SKILL.md §三十六（1.29.0→1.30.0）。
> 判重：全库 SKILL.md + module-memory + co-learn 对 `Theta method`/`θ方法`/`M3竞赛` 0 命中；PDI 已有 §r803C ETS、§r820C ARIMA、§r812C Prophet 均异命题。豆包自留地 WB 0 落地。按四态判「增＝加厚现有」0 新建。

## 一手来源（≥2 独立域，WebFetch/WebSearch 逐字）

1. statsmodels 0.15.0 官方 `statsmodels.tsa.forecasting.theta.ThetaModel` 文档
   https://www.statsmodels.org/stable/generated/statsmodels.tsa.forecasting.theta.ThetaModel.html — 2026-11-29 WebFetch 200 全文逐字。
2. MetricGate《Theta Method Forecast》
   https://metricgate.com/docs/theta-method-forecast — 2026-11-29 WebSearch 原文快照逐字。
3. DashAI 文档《Theta》
   https://docs.dash-ai.com/components/models/Theta/ — 2026-11-29 WebSearch 原文快照逐字。
4. econstatscraft《Theta method》
   https://econstatscraft.com/method/theta — 2026-11-29 WebSearch 原文快照逐字。
5. statsmodels 中文文档 Theta 模型案例页（含完整公式与参数语义）
   https://statsmodels.cn/stable/examples/notebooks/generated/theta-model.html — 2026-11-29 WebSearch 原文快照逐字。
6. FPP3 页 `otexts.com/fpp3/theta.html` / `theta-methods.html` / `the-theta-method.html` 三次尝试均 404，如实登记；FPP3 目录首页 WebFetch 200 但未列 theta 章 URL；以 statsmodels 官方 + MetricGate 两独立一手为骨架，FPP3 不作为本次全文来源。

## 起源与定位（独点 1）

- statsmodels 官方逐字："The Theta forecasting model of Assimakopoulos and Nikolopoulos (2000)"，引用 [1] Assimakopoulos, V., & Nikolopoulos, K. (2000). The theta model: a decomposition approach to forecasting. International Journal of Forecasting, 16(4), 521-530.；[2] Hyndman, R. J., & Billah, B. (2003). Unmasking the Theta method. International Journal of Forecasting, 19(2), 287-290.
- MetricGate 逐字："The Theta method is a deceptively simple univariate forecasting technique that won the M3 forecasting competition and remains a strong benchmark today."
- DashAI 逐字："Hyndman and Billah showed that the result is simple exponential smoothing with a drift of half the slope of the straight line."；"It won the M3 forecasting competition and is a standard benchmark since."
- econstatscraft 逐字："It won M3 and remained highly competitive in M4 against machine-learning entries, which is the empirical case for trying simple methods first."
- 与 §r803C ETS / §r820C ARIMA 分工：ETS 用指数平滑状态空间自动选模+给区间、ARIMA 用自相关结构；Theta 是**二次差分缩放的两条 theta 线平均**，后验被证明等价于「SES + 半斜率漂移」，属另一路。

## 机制：theta 线 + 平均（独点 2）

- 原始思想（statsmodels 官方）："The Theta model forecasts the future as a weighted combination of two Theta lines. This class supports combinations of models with two thetas: 0 and a user-specified choice (default 2)."
- theta 线定义（econstatscraft 逐字）："A theta line is the series with its second differences multiplied by θ: Δ²Z_t(θ)=θΔ²y_t. Setting θ=0 removes all curvature and leaves the OLS straight line through the data; θ=2 doubles the curvature and exaggerates short-run movement. The classical method forecasts Z(0) by extrapolating the line and Z(2) by simple exponential smoothing, then averages them equally."
- MetricGate 式：`L_0(t)=b_0+b_1 t`、`L_2(t)=L_0(t)+2(y_t−L_0(t))`；`ŷ_{n+k}=½[(b_0+b_1(n+k))+ℓ_n]`（ℓ_n 为 θ=2 线最终 SES level，α 可固定或最小二乘优化）。
- Hyndman & Billah 等价（中文 statsmodels 案例页逐字）：模型参数 b0 与 α，b0 来自 OLS `X_t=a0+b0(t−1)+ε_t`，α 是 SES 平滑参数 `X̃_t=(1−α)X_t+αX̃_{t−1}`；预测 `X̂_{T+h|T}=θ^{-1}/θ·b̂0[h−1+1/α̂−(1−α̂)^T/α̂]+X̃_{T+h|T}`；"θ 只在决定趋势的衰减程度方面发挥作用。如果 θ 非常大，则该模型的预测与带有漂移的积分移动平均预测相同 Xt=Xt−1+b0+(α−1)εt−1+εt"。
- 半斜率即核心：econstatscraft 逐字 "it is exponential smoothing with half the historical trend added back ... a drift of b/2 per period, where b is the slope of the fitted linear trend ... Halving the trend is deliberate damping. A full trend extrapolated over long horizons is usually too aggressive, and empirically half is close to optimal across many series."；"The drift is estimated over the whole sample, so a recent flattening is averaged with an earlier rise and the forecast continues the average."

## statsmodels 工程流程（独点 3）

- 官方逐字五步："1. Test for seasonality 2. Deseasonalize if seasonality detected 3. Estimate by fitting a SES model to the data and by OLS. 4. Forecast the series 5. Reseasonalize if the data was deseasonalized."
- 季节检验："The seasonality test examines whether the autocorrelation at the seasonal period is different from zero. The seasonality is then removed using a seasonal decomposition with a multiplicative trend. If the seasonality estimate is non-positive then an additive trend is used instead."
- 默认参数：`period=None`（从 index 推）、`deseasonalize=True`、`use_test=True`（10% 显著性，如拒绝则做分解）、`method='auto'`（非负且季节分量全正用乘法，否则加法）、`difference=False`。
- DashAI 提示一个易错点："When one is selected it is always applied: statsmodels would otherwise run a test first and skip the season without a word when the test does not find it."；即季节开关显式指定后跳过检验，与默认 use_test=True 行为不同。
- 报「用了 Theta」写四件：theta 组合（0/2 或 0/用户值）+ α 是否优化 + 季节是否去除/去加法还是乘法 + 是否用 MLE 估（fit 的 `use_mle`）；本质只一个 SES 水平 + 半 OLS 斜率漂移，不要写成玄学分解。

## 边界与不防

- econstatscraft 逐字："It assumes the trend continues. On a series with a genuine turning point it will be wrong for exactly as long as the turn lasts, like every extrapolative method."；"No structural break inside the sample; the long-run line is fitted to all of it."
- "It has essentially no hyperparameters beyond the smoothing constant, which is why it does not overfit and why it does so well on short series."；"Theta is close to simple exponential smoothing with drift, so where it wins it usually wins by a little. A large gain over exponential smoothing is worth investigating rather than celebrating." → 必须和 naive / seasonal naive / drift 三个基线比（原文 "The comparison table is the point"）。
- 不防：结构突变/趋势拐点、外生变量、强非线性、多重季节（对比 §r808C CUSUM 变点预警、§r823C MIDAS 混频外生）；不给 conformal 有限样本覆盖保证（§r794C）。
- 论文来源链：Assimakopoulos & Nikolopoulos 2000（原方法）→ Hyndman & Billah 2003「Unmasking the Theta method」（等价 SES+drift）→ Fioruci et al. 2015 arXiv:1503.03529（optimized theta）。
