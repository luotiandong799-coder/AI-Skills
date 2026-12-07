# r901A · 多重共线性与 VIF（VI · 2026-12-07 实拉，≥2 独立域一手）

## 来源（均 2026-12-07 逐字）
- `https://metricgate.com/docs/variance-inflation-factor-analysis/`（MetricGate 官方 VIF Analysis 文档，WebFetch 200 全文逐字）— 第一独立域（统计计算平台官方一手）。
- `https://metricgate.com/blogs/zh-tw/how-to-check-multicollinearity` + `http://chatspss.cn/help/vif-standard.html` + `https://baike.baidu.com/item/方差膨胀系数`（WebSearch 全文逐字；科普中国审核词条）— 第二独立域（中文统计口径交叉，Hair 1995/2010 阈值溯源）。
- 失败如实登记：`www.statsmodels.org` 目标页未取到；Wikipedia 未作为一手。

## 定义与公式（逐字）
- 官方："VIF is computed for each predictor individually by regressing that predictor on all remaining predictors and recording the resulting R-squared. A high R-squared means the predictor is nearly redundant, and its regression coefficient in the full model will have a greatly inflated variance. Because VIF diagnoses the source of the problem at the variable level, it is more informative than aggregate condition number checks."
- 辅助回归 Xj = α0 + Σ(k≠j) αk Xk + εj；VIF_j = 1/(1−Rj²)；Tolerance_j = 1−Rj² = 1/VIF_j。
- "VIF_j = 1: predictor is uncorrelated with all others"；"VIF_j → ∞: perfect multicollinearity; coefficient estimate is undefined."

## 独点1 · 阈值是经验法则不是假设检验，且随推断/预测目标变
- 官方："VIF = 1: No multicollinearity"；"VIF > 5: Moderate concern; VIF > 10 signals severe multicollinearity"；"The VIF > 10 threshold is a rule of thumb, not a formal hypothesis test — context matters."
- MetricGate 中文："没有任何单一门槛值(无论是 5、10 或其他数值)是绝对适用的。具體情境、樣本數與研究目標決定了共線性的可接受程度"；"若目標為統計推論,應採取嚴格標準;若目標為大樣本下的預測,即使是中等程度的 VIF 也是可以接受的"。
- 百度百科/科普中国："一般来讲,如果方差膨胀因子超过10,则回归模型存在严重的多重共线性。又根据Hair(1995)的共线性诊断标准,当自变量的容忍度大于0.1,方差膨胀系数小于10的范围是可以接受的"。
- 判据：报结论须写清目标（解释系数 vs 预测）+ 采用的阈值 + 来源惯例；单一"VIF>10 就有害"无视推断目标 = 误用。

## 独点2 · VIF 只膨胀系数方差，不毁预测；高 R² + 大 VIF + 大标准误才是共线性信号
- 官方："Multicollinearity diagnosed by VIF does not invalidate predictions from the model — only individual coefficient interpretation is affected."；"A high model R-squared paired with large VIFs and large standard errors is a classic sign of multicollinearity masking true predictive relationships."
- "VIF 5 to 10: Moderate collinearity. Standard errors may be noticeably inflated; interpret with caution."；"VIF > 10: Severe multicollinearity. Coefficient estimates can flip sign or change dramatically with small data changes."
- 中文交叉："共线性不会影响模型的整体预测能力(R^2 和整体 F 检验),但会导致:个别预测变量的回归系数标准误变大,t 检验不显著...系数符号可能出现「违反常识」的方向...新数据预测时系数不稳定,模型泛化能力差"。
- 判据：预测任务不必因 VIF 高而删变量（交叉验证预测准确度为准）；要解释单个系数、报告显著性/符号时 VIF 才是一等诊断。

## 独点3 · VIF 只测线性依赖；条件数补整体近奇异，结构性共线性用中心化而非删变量
- 官方 Limitations："VIF only detects linear dependencies among predictors; nonlinear or rank-based correlations may be missed."；"VIF does not indicate which pair of predictors is causing the collinearity when three or more are involved; condition indices or pairwise correlations can help localize the problem."；"In designed experiments with orthogonal predictors, VIF is always 1 by construction; the statistic is primarily relevant for observational data."
- "Artificial collinearity: Adding polynomial terms (e.g., X and X²) or interaction terms often creates high VIF; centering variables before computing powers can reduce this."；Mean VIF "values substantially above 1 suggest systemic collinearity"；条件数 >30 严重（MetricGate 中文，相关矩阵最大/最小特征值比平方根）。
-  remedy 官方："Remove one of a highly collinear pair, combine predictors, use principal components, or switch to ridge regression."（Ridge/PCR/PLS 三替代）。
- 判据：多项式/交互项引起的 VIF 高是"结构性共线性"，先中心化再诊断；三变量以上共线性 VIF 定位不到是哪一对，补条件数/成对相关；观测数据才需 VIF，正交设计实验 VIF 恒为 1。

## 落点
- 写入 SKILL §r901A 三独点；与 §r842A FDR（多重检验错误率）/§r768B 似然比（验前迁移）/§r796D TOST（等效性）异命题：那些管"检验结论怎么下"，本条管"回归系数为什么不稳定、要不要处理"。
