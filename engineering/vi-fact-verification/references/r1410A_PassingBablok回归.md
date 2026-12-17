# r1410A · Passing–Bablok 回归（方法学比对）

来源（2026-12-17 实拉，≥4 独立域一手）：
- CLSI EP09 Ed3《Measurement Procedure Comparison and Bias Estimation Using Patient Samples》官方页 https://clsi.org/shop/standards/ep09/ （2018-06-20；明确列 regression descriptions including weighted options, Deming, and Passing-Bablok techniques；本版修正了 Passing-Bablok 描述）
- 中华医学期刊网《新指南 CLSI EP9–A3 在方法学比对及偏移评估中的应用》https://cs.medjournals.cn/article/doi/full/10.3760/cma.j.issn.0376-2491.2015.12.005 （Deming 与 P-B 均可用于混合变化，Deming 有时不能消除高值标本差异变化较大时的影响，P-B 更适合；P-B 的 95%CI 推荐 bootstrap）
- 医学界《CLSI EP9-A3 在生化方法学比对中的应用》https://www.yxj.org.cn/detailPage?articleId=28155 （P-B 是一种非参数方法，适用于异常值较多、两种方法测量误差遵循同一分布、方差比例恒定、任意样本分布；OLR/WLS/Deming/P-B 各有适用与局限，不能固定某一模型）
- 医谷网 CLSI EP9–A3 应用 https://rs.yiigle.com/cmaid/125298 （按差值变化类型选模型：恒定 SD→OLR；恒定 CV→WLS 或恒定 CV Deming/P-B；混合 SD+CV→P-B 更适合；非线性→偏差图不回归）
- 国家学术搜索《肌酐酶法与苦味酸法检测结果可比性分析》https://search.napstic.cn/literature/periodical/010xtyx201923011 （四模型实算：OLR/WLS/Deming/P-B 回归方程与斜率 95%CI 对比）

## 三独点

1. **先判误差结构再选回归，不存在"默认 OLR"**：EP09-A3 要求先散点图+偏差图（数值/百分比/排序偏差图）+柱状图联合看，判差值随浓度是恒定 SD / 恒定 CV / 混合 / 线性 / 非线性；恒定 SD 且 R²≥0.95 才 OLR，恒定 CV 用 WLS 或恒定 CV Deming/P-B，混合 SD+CV 用 Deming/P-B（高值差异变化大时 Deming 仍可能残留、P-B 更适合），非线性根本不回归改偏差图。判据：R² 只说明线性密切度，检不出恒定/比例偏倚；固定一个回归模型评价可比性是 EP9-A2 旧做法的片面性。

2. **P-B 是非参数方法，适用边界与 OLR/WLS/Deming 不同**：P-B 基于两两斜率的中位数估计，不要求样本分布正态、允许较多异常值、要求两法测量误差同分布且方差比恒定；Deming 是考虑 X 方向误差的参数回归（需指定误差方差比 λ）；WLS 假定恒定 CV  Weighted。判据：数据非正态/异常值多/方差比恒定 → P-B；两法误差分布不同或方差比随浓度变 → P-B 前提不成立须换模型或改偏差图。

3. **偏移的置信区间算法绑模型，不可跨模型套用**：OLR/WLS 的医学决定水平偏移、斜率、截距 95%CI 可由公式直接算；Deming 推荐 Jackknife；P-B 推荐 bootstrap 迭代；EP09 第三版专门更正了 P-B 描述并新增 bootstrap 迭代详述与 ESD（extreme studentized deviate）离群值检验。判据：报「斜率95%CI」必须写明用哪个模型+哪种 CI 算法；把 OLR 公式套到 P-B 上是口径错误。

判重：Passing-Bablok / Passing Bablok / 约登 在 skill 全文、refs、co-learn、module-memory 全库 0 命中，VI 验证域真空；与 r1378D CCC（一致性系数）、r788B Bland-Altman（差值±LoA）、r1381D 不确定度传播（误差合成）分工——本条管两种方法测量结果比对时的回归模型选择与偏倚量化。四态=增（加厚现有）。
