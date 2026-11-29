# r826A · Grubbs 异常值检验（VI · 2026-11-29 实拉，NIST 官方两页 + GraphPad 官方教程，≥2 独立域一手）

> 全文落地。摘要节见 `engineering/vi-fact-verification/SKILL.md` §r826A。r814A（GR&R）曾把 Grubbs 列为候选但因「未取得 ≥2 独立域一手」未采纳，本轮补齐。

## 独点 1：只检「一个」异常值，正态是前提；G 是「以 SD 为单位的离均值最大偏差」

- NIST Handbook §1.3.5.17.1 逐字：Grubbs' test（Grubbs 1969 / Stefansky 1972）"is used to detect a **single** outlier in a univariate data set that follows an **approximately normal** distribution"；"also known as the maximum normed residual test"。
- 假设 H0: no outliers / Ha: exactly one outlier。统计量双侧 `G = max|Yi − Ȳ| / s`，Ȳ 与 s 为样本均值与标准差——NIST 逐字 "the largest absolute deviation from the sample mean in units of the sample standard deviation"。单侧：最小值 `G=(Ȳ−Ymin)/s`、最大值 `G=(Ymax−Ȳ)/s`。
- 显著性 α；双侧拒绝域用 `t_{α/(2N),N−2}` 构造（NIST 逐字以 α/(2N) 与 N−2 自由度），单侧用 α/N。
- NIST 例：8 个铀同位素质谱读数 199.31 199.53 200.19 200.82 201.92 201.95 202.18 **245.57**；`G=2.4687`，α=0.05 上单侧临界值 2.032 ⇒ 拒绝 H0，最大值确为异常值。检查前先做正态概率图（NIST：除最大值外正态性合理）。
- **验收固定四行**：`前提(近似正态)/G 值与双侧还是单侧/临界值与 α/结论(是否拒绝 H0)`；缺前提或 α 的「检出异常值」判不完整。

## 独点 2：掩蔽效应——多个异常值把 SD 撑大，Grubbs 会把真异常值判成正常；禁迭代 Grubbs

- GraphPad Prism 10/11 官方教程逐字：「虽然格鲁布斯检验在查找数据集中的单个异常值方面表现良好，但在处理多个异常值时效果并不理想。在小型数据集中，第二个异常值的存在可能导致第一个异常值无法被检测到。这种现象称为**掩蔽效应**。」机制逐字：「标准偏差是根据所有数值（包括异常值）计算得出的。当存在两个异常值时，标准偏差可能会变得很大，从而导致该比值降至用于定义异常值的临界值以下。」
- GraphPad 明令「**请避免使用迭代式格鲁布斯法**」（发现一个删一个再检验的循环）——NIST ESD 页同向逐字："If there is significant **masking**, applying Grubbs test sequentially **may stop too soon**"；举例广义 ESD 在 5% 水平识别出三个异常值，而顺序 Grubbs 第一次迭代即停、宣布无异常值。
- NIST ESD 页逐字："The primary limitation of the Grubbs test and the Tietjen-Moore test is that the suspected number of outliers, **k, must be specified exactly**. If k is not specified correctly, this can distort the conclusions"。广义 ESD（Rosner 1983）只需给定上界 r，逐次剔除并重算 `R_i`，临界值随 i 调整；`R_i > λ_i` 的最大 i 即异常值数。
- **选型判据**：能确信「没有或只有一个」异常值 → Grubbs；可能多个 → 广义 ESD / Tietjen-Moore / ROUT；**绝不**把 Grubbs 迭代当「找多个」的手段。

## 独点 3：α 是全实验级而非每点级；「检出」不等于「该删」

- GraphPad 逐字：「α 适用于**整个实验**，而非每个单独的值。假设您将 α 设为 5%，并对一个包含 1000 个值的数据集进行检验……最极端的值被识别为异常值的概率为 5%。如果将 5% 乘以样本量 1000，并据此推断预计会识别出 50 个异常值，那便是错误的。」「目前尚无关于异常值识别的标准。我们建议您首先将 Q 设为 1% 或将 alpha 设为 0.01。」
- NIST 逐字："If the data point is in error, it should be corrected if possible and deleted if it is not possible. **If there is no reason to believe that the outlying point is in error, it should not be deleted without careful consideration.** However, the use of more robust techniques may be warranted. Robust techniques will often **downweight** the effect of outlying points without deleting them."
- NIST「Histogram Interpretation: Symmetric with Outlier」警示自动剔除的代价：南极臭氧损耗数据曾被卫星 outlier-rejection 代码把低臭氧读数当异常值自动筛掉，"Automatic outlier-rejection ... particularly dangerous"，地面读数先发现后才回查发现「它早就测到了，只是被扔掉了」，结论 "outliers are our 'friends' ... we should not stop until we are comfortable in the explanation for each outlier"。
- **agent 验收口径**：异常值处理产出固定为 `每个异常值一条解释/是错误还是真信号/采取纠正、降权还是保留/依据`；无解释即自动删除判违规（与 §r795D「P>0.05 不等于无效果」、§r824A「低 Brier 不等于校准更好」同族的「单一数字不得替代判断」）。

## 判重与来源

- 判重：全库 SKILL.md / module-memory / co-learn 对 `Grubbs`/`Dixon Q`/`Newcombe` 0 机制专节；r814A 的 references 只在判重与「未采纳（未取得 ≥2 独立域一手）」提及；`outlier`/`异常值` 命中为通用词或异命题。豆包自留地 `wb-execute-discipline`/`wb-context-compressor` WB 0 落地 ⇒「增＝加厚现有」0 新建。
- 来源一（一手方法页）：`https://itl.nist.gov/div898/handbook/eda/section3/eda35h1.htm`（WebFetch 200 全文逐字：定义/单双侧统计量/临界值/质谱例/异常值处置态度）。
- 来源二（一手方法页）：`https://itl.nist.gov/div898//handbook/eda/section3/eda35h3.htm`（WebFetch 200 全文逐字：k 必须精确指定/掩蔽致顺序 Grubbs 过早停止/广义 ESD 上界 r 与 λ_i/Rosner 模拟 n≥25 精确）。
- 来源三（一手厂商教程）：`https://www.graphpad-prism.cn/guides/prism/10/statistics/stat_how_to_removing_outliers.htm` 与 prism/11 同页（WebFetch 200 中文全文逐字：掩蔽机制/禁迭代 Grubbs/α 全实验级/α=0.01 建议）。
- 交叉快照（WebSearch 逐字，未冒充全文）：`https://wikii.one/Grubbs%27s_test`（Grubbs 1950 命名、α/(2N) 双侧、n≤6 不应用）、`https://medcalc.acadtechs.com?p=421/`（单侧比双侧敏感、正态性检验、确定异常值后不要自动删除）。ASTM E178 仅经 NIST 引文提及，未取标准原文，不作原文引用。
- 未采纳：Tietjen-Moore 与 ROUT 的算法细节、Dixon Q 检验的样本量分档（属替代方法的建模细节，本章只回答「何时该换方法」不展开阈值表）。
