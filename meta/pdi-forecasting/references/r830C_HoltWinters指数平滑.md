# r830C · Holt-Winters 季节指数平滑

> 来源：Hyndman & Athanasopoulos《Forecasting: Principles and Practice》3rd ed. §8.3（otexts.com/fpp3 WebFetch 200 全文逐字）+ statsmodels 0.15.0 ExponentialSmoothing 官方 API 文档（WebFetch 200 全文逐字）；2026-11-29 独立实拉。

## 一、三成分三参数，季节周期 m

FPP3 逐字「Holt and Winters (1960) extended Holt's method to capture seasonality. The Holt-Winters seasonal method comprises the forecast equation and three smoothing equations — one for the level ℓ_t, one for the trend b_t, and one for the seasonal component s_t, with corresponding smoothing parameters α, β* and γ. We use m to denote the period of the seasonality ... quarterly data m=4, monthly data m=12.」

## 二、加法 vs 乘法：判据是季节波动是否随水平变化

逐字「The additive method is preferred when the seasonal variations are roughly constant through the series, while the multiplicative method is preferred when the seasonal variations are changing proportional to the level of the series.」加法：季节成分以绝对量表示、level 方程减季节项 `α(y_t−s_{t−m})+(1−α)(ℓ_{t−1}+b_{t−1})`、每年季节和≈0；乘法：相对量（百分比）、level 除季节项 `α y_t/s_{t−m}+...`、每年季节和≈m。季节方程加法 `s_t=γ(y_t−ℓ_{t−1}−b_{t−1})+(1−γ)s_{t−m}`、乘法 `s_t=γ y_t/(ℓ_{t−1}+b_{t−1})+(1−γ)s_{t−m}`。预测 `ŷ_{t+h|t}=ℓ_t+h b_t+s_{t+h−m(k+1)}`（加）或 `(ℓ_t+h b_t)·s_{...}`（乘），k=⌊(h−1)/m⌋「ensures that the estimates of the seasonal indices ... come from the final year of the sample」。γ 另一写法 `γ=γ*(1−α)`，传统约束 `0≤γ*≤1 ⇒ 0≤γ≤1−α`。阻尼版加 φ：逐字「φ rarely less than 0.8 ... restrict φ to a minimum of 0.8 and a maximum of 0.98」。

## 三、ETS 状态空间等价：同点预测、多预测区间、可模型选择

逐字「The statistical models ... generate identical point forecasts to the methods ... but also generate prediction intervals. Furthermore, this statistical framework allows for genuine model selection between competing models.」ETS(Error,Trend,Seasonal)：Error={A,M}、Trend={N,A,A_d}、Seasonal={N,A,M}，(A,A)=加法 HW、(A,M)=乘法 HW、(A_d,M)=阻尼 HW。「The point forecasts produced by the models are identical if they use the same smoothing parameter values. They will, however, generate different prediction intervals.」「ETS point forecasts ... equal to the means of the forecast distributions, except for the models with multiplicative seasonality.」参数经最大似然估（加法误差下等价于最小 SSE），初始状态 `ℓ_0,b_0,s_0,s_{−1},…,s_{−m+1}` 一并估。预测方差示例 ETS(A,N,A) `σ_h²=σ²[1+α²(h−1)+γk(2α+γ)]`。

## 四、statsmodels 落地五件

`ExponentialSmoothing(endog, trend=None, damped_trend=False, seasonal=None, seasonal_periods=None, initialization_method='estimated', ...)`；trend/seasonal 取值「add / mul / additive / multiplicative / None」；seasonal_periods「4 for quarterly data or 7 for daily data with a weekly cycle」；`initialization_method` ∈ {None, 'estimated', 'heuristic', 'legacy-heuristic', 'known'}，'known' 须传 initial_level（及 applicable 时 initial_trend/initial_seasonal）；initial_seasonal 数组长 m 或 m−1（后者补使平均效应为零）；`use_boxcox` 可 True/False/'log'/float(lambda)；bounds 字典可约束 smoothing_level 等。报「用了 Holt-Winters」写五件：trend/seasonal 加乘选择+damped(φ)/m/初始化方式/Box-Cox 或 bounds/ETS 误差加乘与区间。

## 边界与判非

不防结构突变/趋势拐点（§r808C CUSUM 分工）/外生变量（§r823C MIDAS 分工）/多季节；加法 assumes 波动恒定、乘法 assumes 波动成比例，误选致区间失真；ETS 点预测对乘法季节不等于分布均值。与 §r803C ETS 自动选模（区间）分工：本章专述三式 HW 与加乘判据；与 §r820C ARIMA（自相关建模）互补。全库 0 专节，豆包自留地 WB 0 落地，按「增＝加厚现有」0 新建。
