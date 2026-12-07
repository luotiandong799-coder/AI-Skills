# r898C · Mann-Kendall + Theil-Sen 稳健趋势检验

> 一手来源：MetricGate《Climate Trend Analysis》官方文档（WebFetch 200 全文逐字，含公式与 R 代码）；Copernicus AMT 预印本 amt-2020-178《Effects of the prewhitening method, the time granularity and the time segmentation on the Mann-Kendall trend detection and the associated Sen's slope》（WebSearch 逐字）；法国科学院 Comptes Rendus《Trend analysis and ARIMA modelling of pre-monsoon rainfall data》（WebFetch 200 逐字）；Edgepedia《Trend estimation》（WebFetch 200 逐字）；TrueSight《祛魅趋势分析》（WebFetch 200 逐字）。均 2026-12-07 实拉。
> Copernicus PDF 直链 WebFetch 返本地回退禁用如实登记，正文用其 WebSearch 摘要逐字。

## 一、定位与假设
Mann-Kendall（MK）+ Sen's slope 是大气/水文研究中最广泛应用的非参数单调趋势分析（Edgepedia 逐字「the most widely applied non-parametric trend analysis」）。MK 检验是否存在显著单调上升/下降趋势，Sen 斜率给变化速率的稳健估计。
- **不要求正态分布**——非参数、基于秩；有同值（ties）、有离群值时优于参数最小二乘（MetricGate）。
- **要求序列独立同分布**：MK 对数据分布无要求，但「it must be applied on serially independent and identically distributed variables」（Copernicus 逐字）。季节性破坏同分布假设→用 Hirsch et al. 1982 的 seasonal Mann-Kendall。

## 二、公式（MetricGate 逐字）
S 统计量，对所有观测对 (y_j, y_i), j>i：
```
S = Σ_{i=1}^{n-1} Σ_{j=i+1}^{n} sign(y_j − y_i)
```
无趋势原假设下 S 均值为 0。含同值修正的方差：
```
Var(S) = [ n(n−1)(2n+5) − Σ_p t_p(t_p−1)(2t_p+5) ] / 18
```
t_p = 第 p 个同值组的数据点数。忽略同值修正会抬高 p 值、降低检验功效（MetricGate 逐字）。
连续性修正 Z：S>0 取 (S−1)/√Var(S)，S<0 取 (S+1)/√Var(S)，S=0 取 0；N>10 时 S 近似正态，N≤10 要用精确 S 分布（Copernicus/Edgepedia 逐字）。
Sen's slope：所有不同时间点成对斜率的中位数：
```
β̂ = median{ (y_j − y_i)/(t_j − t_i) : t_j ≠ t_i }
```
截距常用 y_i − b·x_i 的中位数。斜率置信区间由有序成对斜率的秩分位数导出，用 MK 的 Var(S) 定秩→分布无关的斜率推断。Sen 斜率在正态下相对 OLS 约 95% 效率，但远更抗离群（MetricGate 逐字）。

## 三、自相关陷阱与两类对策（核心）
**正自相关会让 MK 在根本没有趋势时报出显著正趋势**（法国科学院逐字：positive autocorrelation 时 shows a positive trend even when trend is not present；Bayazit & Önöz 2007）。机制：自相关减少有效自由度，序列"带记忆"，波动被误判为趋势（TrueSight 逐字）。
两类应对（Copernicus 逐字）：
1. **预白化 prewhitening**：去掉自相关（如 Von Storch 的 PWMK，假设 AR(1) 去 lag-1 自相关后再跑 MK）；代价是可能降检验功效、增 type 2 error（TrueSight）。
2. **方差膨胀**：用独立测量数而非数据点数重估检验统计量方差。
聚合到月/季/年尺度是另一种降自相关做法，但粗粒度不保证去掉自相关，且损失信息密度、受 MTUP（Modifiable Temporal Unit Problem：时间单元长度/与季节一致性/起始相位/平均方法）影响（Copernicus 逐字）。
季节数据先去季节或走 seasonal MK；栅格/空间数据还要考虑空间邻域相关，否则出现伪造的"马赛克效应"（TrueSight）。

## 四、诚信边界（必报）
- MK 给**统计显著性**，Sen 给**量级**；统计显著未必实际显著，反之亦然→用 Theil-Sen 中位斜率 + 相对均值变化百分比一起评估实际意义（法国科学院 Yue & Hashino 2003）。
- 样本需求取决于显著性水平、趋势幅度、方差，不只是方差：某研究目标 power 0.9 时，方差≈0.08 约需 50 个观测、方差≈1.7 约需 400 个（Edgepedia 逐字）。
- 确定性趋势用去趋势（detrending）、随机/单位根趋势用差分（differencing）；用错方法（对随机趋势去趋势、对确定趋势差分）导致有偏估计（Edgepedia 逐字）。
- 不替代变点检测：突变/结构断裂用 Bayesian change point 或 CUSUM，MK 只管单调渐变（MetricGate/Edgepedia）。
- 不替代季节分解：先 STL 去季节再检验（MetricGate 交叉指向 ARIMA/STL）。

## 五、落地报四件
① 是否先查 lag-1 自相关并预白化/方差膨胀（否则假趋势）；② 是否有季节/同值并用 seasonal MK 与 Var(S) 同值修正；③ Sen 中位斜率 + 置信区间 + 实际变化百分比同报（不只 p 值）；④ 与变点/STL/平稳性检验分栏，确定趋势去趋势、随机趋势差分。

## 分工
与 §r889C 临界慢化（早期预警信号，非单调趋势检验）、§r896C 灰色预测 GM(1,1)（小样本近指数外推）、§r892C STL（季节分解）、§r885C 卡尔曼（状态估计）、§r820C ARIMA/§r803C ETS（预测模型）异命题——本条管「非参数判定单调趋势是否存在+稳健估计其速率」。
