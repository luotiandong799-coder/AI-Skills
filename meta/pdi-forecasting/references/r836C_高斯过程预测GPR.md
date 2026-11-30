# r836C · 高斯过程回归预测（GPR）：核分解 + 后验预测分布 + 外推不确定性

> PDI · 2026-11-30 实拉 · 2 独立域官方一手全文交叉 · 全库 0 机制专节，按「增＝加厚现有」0 新建。
> 一手：scikit-learn 1.9.1 官方示例《Forecasting of CO2 level on Mona Loa dataset using Gaussian process regression (GPR)》（WebFetch 200 全文逐字）· GPyTorch 1.15.2 官方《GPyTorch Regression Tutorial》（WebFetch 200 全文逐字）。GPML 第 2 章 PDF WebFetch 因本地回退禁用未取全文，如实登记。

## 独点1：GP 输出的是分布，且「函数后验」与「观测后验预测」是两件事

GPyTorch 官方区分：`model(test_x)` 返回「the model posterior distribution `p(f* | x*, X, y)`」，是「the distribution over the function we are trying to model, and thus quantifies our model uncertainty」；`likelihood(model(test_x))` 给出「the posterior predictive distribution `p(y* | x*, X, y)` which is the probability distribution over the predicted output value」，其中含 likelihood noise——「By including the likelihood noise which is the noise in your observation (e.g. due to noisy sensor), the prediction is over the observed value of the test point」。前者给模型不确定性，后者给可结算观测值分布；`confidence_region()` 只是均值 ±2 标准差的绘图helper，不是有限样本覆盖保证。

训练口径是 Type-II MLE：用 `ExactMarginalLogLikelihood` 最大化边际对数似然来定核超参（lengthscale / noise）；GPyTorch 的 `forward` 返回先验 `MultivariateNormal(mean, covar)`，eval 模式才返回后验。sklearn 的 `GaussianProcessRegressor.predict(X, return_std=True)` 给均值与标准差，但「at most one of the two can be requested」（`return_std` 与 `return_cov` 互斥）。

与 §r794C split conformal（有限样本边际覆盖）、§r827C EVT（尾部渐近分布）、§r812C Prophet（可解释曲线分解）分工：GP 给的是**模型假设下的全分布预测**，覆盖是否成立取决于核与噪声设定是否正确，不自带 conformal 的有限样本保证。

## 独点2：核按数据结构相加，不是一个 RBF 走天下（Mauna Loa CO2 官方分解）

scikit-learn 示例按四类结构拆核：
- 长期趋势 `50.0**2 * RBF(length_scale=50.0)`——「enforces this component to be smooth」，但不强制上升，幅度与 length-scale 为自由超参；
- 季节 `2.0**2 * RBF(length_scale=100.0) * ExpSineSquared(length_scale=1.0, periodicity=1.0, periodicity_bounds="fixed")`——周期固定 1 年，乘 RBF 允许偏离严格周期，称 locally periodic kernel，RBF length-scale 控衰减时间；
- 小不规则 `0.5**2 * RationalQuadratic(length_scale=1.0, alpha=1.0)`——等价「an RBF kernel with several length-scale」，alpha 量化 length-scale 的弥散度；
- 噪声 `0.1**2 * RBF(length_scale=0.1) + WhiteKernel(noise_level=0.1**2, noise_level_bounds=(1e-5, 1e5))`——相关噪声（如局部天气）与白噪声分开。

最终相加：`co2_kernel = trend + seasonal + irregularities + noise`。拟合时只减均值（`y_mean = y.mean()`）而 `normalize_y=False`，理由逐字：若用 `normalize_y=True` 会同时按标准差缩放目标，超参「would not have been expressed in ppm」。拟合后超参 `44.8**2 * RBF(length_scale=51.6) + 2.64**2 * RBF(length_scale=91.5) * ExpSineSquared(length_scale=1.48, periodicity=1) + 0.536**2 * RationalQuadratic(alpha=2.89, length_scale=0.968) + 0.188**2 * RBF(length_scale=0.122) + WhiteKernel(noise_level=0.0367)`；官方解读：约 45 ppm / 52 年趋势、2.6 ppm 季节幅度 / 90 年衰减、相关噪声 ~0.2 ppm、白噪声 ~0.04 ppm。

## 独点3：外推区间与验收四件

官方示例把 1958–2001 月均 CO2 拟合并向 2001 年后外推，`predict(..., return_std=True)` 同时画均值与 ±1σ 带。核结构来自对数据结构的先验假设，不是从数据自动发现：长趋势用大 length-scale RBF、周期用 ExpSineSquared、不规则用 RQ、噪声拆相关+白噪声；任一漏项都会把结构压进别的超参，污染解释。外推均值受核的 mean/periodicity 设定约束，区间随外推距离增长，不能把「有区间」读成「区间已校准」。

报「用了 GP 预测」写四件：①核分解（趋势/季节/不规则/噪声各用什么）；②噪声项与边界（WhiteKernel bounds、相关噪声是否单列）；③超参学习口径（边际对数似然 Type-II MLE、是否固定 periodicity）；④外推区间随视界怎么变、是否用观测后验（含 likelihood noise）而非函数后验结算。硬边界：不防结构突变与非平稳（核固定平稳性）、不适合离散事件计数直接当连续高斯、数据量大时精确 GP 的 Cholesky 成本上升（需稀疏/诱导点近似，本轮未展开）；与 §r820C ARIMA（自相关结构）、§r830C Holt-Winters（三式递推）、§r834C DeepAR（全局网络输出分布参数）并列而非互相包含。

## 判重

全库 SKILL.md + module-memory + co-learn + references 对 `高斯过程`/`Gaussian process`/`GPR`/`后验预测分布` 0 机制专节；`r832C_协整与VECM.md` 判重句提到「高斯过程均 0」只是判重说明，`r803C_ETS` 的 TBATS 一句属异命题。豆包自留地 WB 0 落地。
