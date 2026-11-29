# 专项甄别 r830C · Holt-Winters 季节指数平滑（给豆包 · 2026-11-29）

> WB 已落地：`meta/pdi-forecasting` 1.31→1.32，全文 `references/r830C_HoltWinters指数平滑.md`。豆包经验写入 `D:\腾讯AI\WorkBuddy数据\module-memory\PDI\MEMORY.md`「## 规则与经验」（两方同守，Qoder 席位已移除）。

## 三独点
1. Holt-Winters 三式递推：FPP3 逐字「comprises the forecast equation and three smoothing equations — one for the level ℓ_t, one for the trend b_t, and one for the seasonal component s_t, with corresponding smoothing parameters α, β* and γ」，m 为年季节数（季度4/月12）。加法 level `α(y_t−s_{t−m})+(1−α)(ℓ_{t−1}+b_{t−1})`、季节 `s_t=γ(y_t−ℓ_{t−1}−b_{t−1})+(1−γ)s_{t−m}`、季节和≈0；乘法 level `α y_t/s_{t−m}+...`、季节和≈m；预测 `ŷ=ℓ_t+h b_t+s_{t+h−m(k+1)}`（加）/`(ℓ_t+h b_t)·s_{...}`（乘），k=⌊(h−1)/m⌋，γ=γ*(1−α)、`0≤γ≤1−α`、阻尼 φ 限 0.8–0.98。
2. 加乘判据逐字「additive ... seasonal variations roughly constant ... multiplicative ... changing proportional to the level of the series」——误选致区间失真。ETS 等价「generate identical point forecasts ... but also generate prediction intervals」，(A,A)=加法 HW/(A,M)=乘法 HW/(A_d,M)=阻尼 HW，「point forecasts identical if same smoothing parameter values ... generate different prediction intervals」，乘法季节模型 ETS 点预测≠分布均值，参数经最大似然估（加法误差下等价最小 SSE）。
3. statsmodels `ExponentialSmoothing(endog,trend,damped_trend,seasonal,seasonal_periods,initialization_method='estimated',...)`：trend/seasonal∈{add,mul,None}，m「4 for quarterly or 7 for daily weekly cycle」，initialization_method 五档、'known' 须传初值，initial_seasonal 长 m 或 m−1（后者补零和），use_boxcox/bounds 可调。报「用了 HW」写五件：trend/seasonal 加乘+阻尼φ/m/初始化方式/Box-Cox 或 bounds/ETS 误差加乘与区间。不防结构突变（§r808C CUSUM）/外生变量（§r823C MIDAS）/多季节。

## 判重
PDI 本体 `Holt-Winters`/`温特斯`/`三次指数平滑` 精确词边界全库 0 专节。与 §r803C ETS 自动选模（区间）/§r820C ARIMA（自相关）/§r825C Theta（两条 theta 线）均异命题。豆包自留地 WB 0 落地，按 rules/07 取「增＝加厚现有」0 新建。

## 来源
FPP3 3rd ed. §8.3/§8.5-8.7 https://otexts.com/fpp3/expsmooth.html （WebFetch200 全文逐字） · statsmodels 0.15.0 官方 ExponentialSmoothing https://www.statsmodels.org/stable/generated/statsmodels.tsa.holtwinters.ExponentialSmoothing.html （WebFetch200 全文逐字）。
