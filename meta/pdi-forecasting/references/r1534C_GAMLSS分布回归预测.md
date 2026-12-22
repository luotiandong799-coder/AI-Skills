# r1534C · GAMLSS 分布回归预测：协变量同时驱动位置、尺度、偏度、峰度（PDI · 2026-12-22 实拉）

> 来源（均 2026-12-22 实拉逐字，≥5 独立域一手）：gamlss.com 官方 About / Diagnostics / `gamlss-packages-21-7-13.pdf` / `visualTools.pdf` · Rigby & Stasinopoulos《A flexible regression approach using GAMLSS in R》PDF · Cambridge 2024《Generalized Additive Models for Location, Scale and Shape》前言 PDF · 《地理科学进展》宜昌站年径流 GAMLSS 趋势分析 PDF · 《体育科学》3~6 岁幼儿 BMI 百分位数曲线 GAMLSS 研制 PDF。

## 一、从 X→E(y) 到 X→D(y)
- Rigby & Stasinopoulos (2005) GAMLSS = Generalized Additive Models for Location, Scale and Shape。经典 LM/GLM/GAM 只让解释变量影响条件均值；**分布回归让 X 影响响应的整个条件分布**：y ~ D(μ, σ, ν, τ)，且每个参数各有自己的加性预测子 `g_k(θ_k) = X_k β_k + Σ_j s_kj(x_kj)`：μ 位置、σ 尺度（波动）、ν 偏度、τ 峰度/尾部。
- `gamlss.dist` 提供 100+ 连续/离散/混合分布，并支持截断、删失（区间响应）、log/logit 变换、有限混合。因设定了完整条件分布，GAMLSS 直接产出**区间预测**与识别异常观测的 **z-score / 百分位曲线**。
- 实现生态：R 包 `gamlss`（惩罚似然）、`gamboostLSS`（boosting）、`bamlss`（Bayesian MCMC）；平滑项含 P-splines/三次样条/loess，降维含 ridge/LASSO/PCR，交互可用回归树/随机森林/神经网络；`gamlss2` 在研。

## 二、模型选择与诊断
- **GAIC = GD + #·df**，其中 GD = −2 ln L 为全局偏差，# 为惩罚因子（#=2 即 AIC，#=log(n) 即 SBC/BIC）；`GAIC()` 比较模型、`stepGAIC()` / `stepGAICAll.A()` / `stepGAICAll.B()` 逐参数或全参数选项、`stepTGD()` 用测试集全局偏差选变量。
- **归一化分位残差**：连续响应用 normalized quantile residuals `r_i = Φ⁻¹(u_i)`，其中 `u_i = F(y_i | θ̂)`；离散响应用 randomized normalized quantile residuals。模型正确时其真值恒服从标准正态，与响应分布无关——这是 GAMLSS 的核心诊断支点。诊断工具：`plot()` 四图、`wp()` 蠕虫图、`dtop()`、`Q.stats()`（Royston-Wright Q 统计，|Z|>1.96 表 p<0.05）、`centiles()` 百分位曲线与 `centiles.fan()`。
- 实例口径：宜昌站年径流用 GAIC 选分布与平滑自由度并以 PPCC 检验标准化残差；3~6 岁幼儿 BMI 用 μ/σ/ν/τ 三次样条曲线 + Q 统计调自由度，建立百分位与 Z 分参考标准。用户含 WHO、GLI、IMF、英格兰银行、美国银行、欧洲议会、大堡礁海洋公园管理局。

## 三、判据与分工
- **报「分布预测」写四件**：分布族及 μ/σ/ν/τ 各自链接与平滑项 / GAIC 惩罚因子与选项方式 / 归一化分位残差（或 Q 统计、worm plot）诊断结果 / 区间是条件分布分位还是 conformal 有限样本覆盖。
- 与 `r1412C` 分位数回归（pinball 损失直接估条件分位、不设全分布）分工：GAMLSS 给全密度与可解释参数曲线；与 `r864B` conformal（无分布假设有限样本覆盖）分工：GAMLSS 依赖分布假设但可同时建模方差/偏度/尾部；与 `r815C` GARCH（仅条件方差时序）分工：GAMLSS 是协变量驱动的全参数回归框架；与 `r706B` 评分规则分工：评分规则检验好坏，GAMLSS 生成分布。
- **边界**：强分布假设 f(Y|X) 不可免，分布选错会系统性歪曲尾部区间；多参数逐步选项易过拟合，须用 GAIC 惩罚与留出集；高维/长时序需正则与平滑，计算成本高于均值模型；不自动提供 conformal 式的有限样本覆盖保证。
- 判重五重锁：全库「GAMLSS / 分布回归 / 贝叶斯模型平均」0 专节（PDI refs 70 篇、module-memory PDI、co-learn 均无）；四态=增，豆包自留地 0 落地。

触发词：GAMLSS、distributional regression、location scale shape、μ σ ν τ、GAIC、normalized quantile residuals、worm plot、Q statistics、centile curves、z-score、conditional distribution forecasting。
