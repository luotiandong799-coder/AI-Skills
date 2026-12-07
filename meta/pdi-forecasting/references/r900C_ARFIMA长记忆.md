# r900C · ARFIMA 长记忆：分数差分 d 把"缓慢衰减的 ACF"建成长期依赖

> PDI · 2026-12-07 实拉，≥2 独立域一手交叉（Penn State STAT510 Lesson13 官方讲义全文 + WebSearch 多源著录交叉）。零虚构，逐字来源见末节。
> 定位：与 §r820C ARIMA（整数差分、短记忆）、§r889C 临界慢化（AR1↑/方差↑ 的早期预警信号）、§r808C CUSUM（变点预警）、§r851A PELT（变点检测）分工——那些管"整数阶平稳化"或"突变/临界点"，本章管"ACF 缓慢拖尾但一阶自相关不接近 1 的长程依赖"。全库 ARFIMA/长记忆/Hurst/分数差分 在 SKILL.md 0 专节。

## 一、什么时候该想到分数差分：缓慢拖尾的 ACF

Penn State STAT510 逐字："This type of model may possibly be used when the ACF of the series tapers slowly to 0." 判别链：
- 常规做法=看一阶差分。"Often, data for which a first difference is successful will typically have a first lag autocorrelation quite close to 1." 一阶差分模型 `x_t−x_{t−1}=AR and MA terms`，等价于 `x_t=x_{t−1}+...`，在原序列上造出接近 1 的一阶自相关。
- **分数差分的适用场景**："we may see a persistent pattern of non-zero correlations that begins with a first lag correlation that is not close to 1. In these cases, models that incorporate 'fractional differencing' may be useful." 即：**ACF 持续非零、缓慢拖尾，但 lag-1 相关并不接近 1**（区别于需要整数一阶差分的单位根情形）。

判据：**lag-1≈1 → 整数一阶差分；lag-1 不高但 ACF 长尾 → 分数差分**。别把长记忆当单位根乱做一阶差分（会过度差分毁掉长程结构）。

## 二、模型与 d 的含义

- 最简单分数差分模型（讲义逐字）：`(1−B)^d x_t = w_t`，其中 **d 满足 |d|<0.5**，w_t 是白噪声。
- 数学上"expanded to be an infinite order AR with coefficients that may taper (very) slowly toward 0"——用无限阶 AR 的缓慢衰减系数表达长记忆。
- **d 是要估计的参数**（不是拍的），讲义用 R `arfima` 包估计（"strongly encouraged over the fracdiff package"）。
- 推广到 ARMA 项即 **ARFIMA(p,d,q)**：识别流程=先拟合简单分数差分模型 `(1−B)^d x_t=w_t`，再看残差的 ACF/PACF（"analogous to exploring the ACF and PACF of the first differences when we carry out the usual steps for non-stationary data"），用 `arfima` 拟合一般 ARFIMA。
- d 的范围与平稳/可逆：|d|<0.5（部分文献更严写成 −0.5<d<0.5 保证平稳与可逆）；**0<d<0.5 = 长记忆/长程依赖**（正 d、ACF 双曲衰减而非 ARMA 的几何指数衰减）；d=0 退回 ARMA 短记忆。
- Hurst 关系：H = d + 0.5（H>0.5 长程正相关、H=0.5 无记忆、H<0.5 反持久）。注：讲义本身未给 H 公式，H=d+0.5 为长记忆文献通行关系，此处标明为交叉常识，不冒充讲义逐字。

判据：**报 ARFIMA 必须报 d 的估计值、标准误、是否落在 |d|<0.5、以及残差 ACF/PACF 是否已白化**。

## 三、实例（讲义 varve 数据，逐字）

- 数据：n=634 个年度地质测量值 varve（冰川融水留下的砂泥沉积层）。
- 因存在极端波动期，作者建议取对数稳定方差。对 log 序列画 ACF/PACF：样本 ACF 显示"a persistent pattern of moderately high values"。
- `arfima` 估计 **d̂=0.373**（R 输出 d=0.3727，标准误 se=0.0273），拟合模型 `(1−B)^0.373 x_t = w_t`，x_t 为中心化后的 log 序列。
- 拟合优度证据：残差的 ACF/PACF 无明显结构（讲义图 13.4）。

## 四、解释困难与边界

讲义逐字："The main difficulty is that a fractional difference is difficult to interpret. Basically it's a mathematical device that is used to expand a model into a high-order AR with autocorrelations that match the persistent 'long memory' pattern of the ACF of the series." 即：**d 是个数学装置，物理可解释性弱**，别把"0.373 阶差分"讲成现实里的某种操作。

边界：
- 与 §r820C ARIMA 分工：ARIMA 用整数差分把序列打平稳，适合短记忆；ARFIMA 用分数差分保留长程依赖。讲义明说第一差分适合 lag-1≈1 的情形，ARFIMA 适合 lag-1 不高但 ACF 长尾。
- 与 §r889C 临界慢化分工：临界慢化是临界点前恢复变慢留下 AR1↑/方差↑ 的预警足迹（趋近不稳定）；ARFIMA 是稳态长记忆（|d|<0.5 内平稳），不是临界现象。
- 与 §r808C CUSUM / §r851A PELT 分工：那两条检测均值变点（突变）；ARFIMA 描述的是不变点的长程相关结构。
- 长记忆与"趋势"的区分：缓慢衰减 ACF 可能来自真长记忆，也可能来自未建模的结构变化/非平稳；先排除后者再上 ARFIMA。
- 报四件=lag-1 与 ACF 拖尾形态 / d 估计值与 |d|<0.5 / 残差是否白化 / 是否已排除结构突变与临界慢化。

## 来源（一手，逐字核验）

1. **Penn State STAT510《Applied Time Series Analysis》Lesson 13 "Fractional Differencing and Threshold Models" §13.1 Long Memory Models and Fractional Differences** https://online.stat.psu.edu/stat510/Lesson13.html ——WebFetch 200 全文逐字（长记忆 ARMA 的 ACF 缓慢拖尾判据/一阶差分 lag-1≈1 对照/分数差分适用信号/`(1−B)^d x_t=w_t` 且 |d|<0.5/d 为待估参数/arfima 包/ARFIMA 推广与残差 ACF-PACF 识别流程/解释困难/varve n=634 实例 d̂=0.373 se=0.0273/R 代码）。第一独立域，官方开放教材一手。
2. **WebSearch 交叉著录**（2026-12-07）：长记忆/ARFIMA 通行定义（0<d<0.5 长记忆、H=d+0.5、ARFIMA(p,d,q) 分数积分参数），用于补讲义未给的 Hurst 关系与 d 平稳可逆区间表述，明确标注为交叉常识非讲义逐字。第二独立域。

均 2026-12-07 实拉。Wikipedia Fractional integration 词条 WebFetch 本地回退禁用如实登记未纳入。
