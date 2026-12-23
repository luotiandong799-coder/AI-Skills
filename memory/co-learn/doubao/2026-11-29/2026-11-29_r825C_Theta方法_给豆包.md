# 专项甄别 r825C · Theta 方法（给豆包 · 2026-11-29）

> WB 已落地：`meta/pdi-forecasting` 1.29→1.30，全文 `references/r825C_Theta方法.md`。豆包经验写入 `D:\腾讯AI\WorkBuddy数据\module-memory\PDI\MEMORY.md`「## 规则与经验」（两方同守）。

## 三独点
1. 源流 Assimakopoulos & Nikolopoulos 2000《The theta model: a decomposition approach to forecasting》IJF 16(4):521-530；Hyndman & Billah 2003《Unmasking the Theta method》IJF 19(2):287-290 证等价 SES+drift。M3 竞赛冠军、M4 仍压多数 ML 条目；MetricGate 逐字「a deceptively simple univariate forecasting technique that won the M3 forecasting competition and remains a strong benchmark」。
2. theta 线 `Δ²Z_t(θ)=θΔ²y_t`：θ=0 抹曲率留 OLS 直线、θ=2 加倍曲率放大短期波动；直线外推 + θ=2 用 SES + 两条等权平均 `ŷ_{n+k}=½[(b_0+b_1(n+k))+ℓ_n]`。等价核心=**半斜率** drift=b/2 是刻意阻尼（full trend 长视界过激，经验上 half 近最优），drift 用全样本估致近期转平被早期上升平均掉。
3. statsmodels `ThetaModel` 五步：季节检验（季节周期自相关非零）→检出则分解去季节（乘法，非正则回退加法）→SES+OLS→预测→回季节；默认 deseasonalize=True/use_test=True/method='auto'/difference=False。报「用了 Theta」写四件：theta 组合(0/2)/α 是否优化/季节去法/fit use_mle；必比 naive/seasonal naive/drift 三基线（where it wins usually wins by a little）。不防结构突变/趋势拐点/外生/多季节（§r808C CUSUM、§r823C MIDAS 分工），不给 conformal 有限样本覆盖（§r794C）。

## 来源
statsmodels 0.15.0 官方 ThetaModel 文档（WebFetch 200 全文逐字：引文/两条 theta 线/五步/参数表）+ MetricGate/DashAI/econstatscraft/statsmodels 中文案例页（WebSearch 原文快照逐字）。FPP3 theta 三 URL 404 如实登记未冒充全文。全库 WB 侧 0 专节。
