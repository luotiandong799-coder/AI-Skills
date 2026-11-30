# r835A · 决策曲线分析 DCA 一手来源（VI · 2026-11-30）

## 来源1 Vickers & Elkin 2006（PMC2577036）WebFetch 200 全文逐字
- 「the threshold probability at which a patient will opt for treatment is informative of how a patient weighs the relative harms of false-positive and false-negative results」
- 「d − b is the consequence of being treated unnecessarily ... harm associated with a false-positive result ... a − c ... harm from a false-negative result」
- 「this threshold probability, pt, is where the expected benefit of treatment is equal to the expected benefit of avoiding treatment」
- 10% 阈值算例：「failing to remove the tip of a cancerous vesicle ... is nine times worse than unnecessary tip dissection」
- 「NB = true- and false-positive count」；算例 `(65/902) – (225/902) × (0.1/0.9) = 0.0443`；treat all `(87/902) − (815/902) × (0.1/0.9) = −0.0039`；treat none = 0
- 「the theoretical range of net benefit is from negative infinity to the incidence of disease」
- 8 步作图：选 pt → 算 TP/FP → 算 NB → 变 pt 重复 → 画 NB vs pt → 各模型重复 → treat all → y=0 水平线 treat none
- 「NB of 0.062 at a pt of 5% ... a net 6.2 true-positive results per 100 patients without an increase in the number of false-positive results」
- 「this is the equivalent of a net 0.013 × 100/(0.05/0.95) = 25 fewer false-positive results per 100 patients」
- 「does not require information on the costs or effectiveness of treatment or how patients value different health states」
- AUC：「0.82 vs 0.80 ... makes no practical difference: the two curves are essentially overlapping」；临床规则 AUC 远高但 pt>2% 无差别
- 局限：「interpretation ... requires some understanding of the likely range of patients' values」；「one assumption ... predicted probability and threshold probability are independent」；「not ... a substitute for existing decision-analytic methods」；不确定性未处理

## 来源2 Vickers et al 2008 extensions（PMC2611975）WebFetch 200 全文逐字
- 「Simulation studies showed that repeated 10-fold crossvalidation provided the best method for correcting a decision curve for overfit」
- 「we saw very little optimism where the number of events per variable was greater than 20」
- 「For the 60% and 80% thresholds, the bootstrap method had the least bias」但「these are rare ... of little value」
- CI：「choose a limited number of key thresholds, and ... report the 95% C.I. for the difference in net benefit for pairwise comparisons」；bootstrap n≥1000，2.5–97.5 percentiles
- 删失：`x=1 if predicted ≥ pt`; TP=`[1−s(t)|x=1]×P(x=1)×n`; FP=`s(t)|x=1×P(x=1)×n`；假设删失机制与预测变量独立；30% 删失曲线与未删失「essentially overlapping」
- 竞争风险：TP=`(I(t)|x=1)×P(x=1)×n`; FP=`[1−(I(t)|x=1)]×P(x=1)×n`；「net benefit will be lower when competing risks are taken into account」；膀胱癌高竞争风险下调、前列腺癌低竞争风险曲线重叠
- 直接由预测概率作图：「the curve is not subject to sampling noise and so has a smooth shape」
- 四项扩展：overfit / confidence intervals / time-to-event / outcome-or-predictor-unknown

## 判非
`决策曲线`/`decision curve`/`net benefit`/`净获益`/`阈值概率` 全库 SKILL.md 0 专节；DI `meta/di-decision-tradeoff` r748B 的 `expected net benefit of sampling (ENBS)` 属价值信息研究设计择优，与模型临床净获益异命题。豆包自留地 `wb-execute-discipline`/`wb-context-compressor` WB 0 落地。
