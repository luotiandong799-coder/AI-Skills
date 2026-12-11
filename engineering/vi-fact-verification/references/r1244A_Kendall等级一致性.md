# r1244A · Kendall τ 等级一致性 全文（VI · 2026-12-11 实拉）

## 一手来源与逐字证据
- cttir.github.io《Kendall's Tau》(tutorials/decision-tree/associations/kendall-tau.html)：`Kendall's tau ... based on the difference between concordant and discordant pairs`；`preferred over Spearman's ρ in small samples (say n <20) and when many ties are present`；`tau-b corrects for ties and is recommended when the data contain repeated values`；`tau values are systematically smaller than Spearman's rho on the same data`；Cohen 阈值 `small 0.10, medium 0.30, large 0.50`；算例 `τb=0.64, z=3.35, p<.001`。
- formulaquest.net《Rank correlation: Spearman and Kendall》：`rs = Pearson(rank(x), rank(y))`；`τb = (C−D)/√((n0−n1)(n0−n2)), n0=n(n−1)/2`；`n1, n2 pairs tied in x and pairs tied in y (both 0 without ties)`；`Kendall's τ-b uses the exact null distribution when there are no ties and n is small, otherwise a tie-corrected normal approximation`；`τ is usually smaller in size than ρ for the same data; do not compare one with the other`；算例 `Two judges rank five entries x=1,2,3,4,5 y=2,1,4,3,5 · Spearman rs=0.80(p=0.104) · Kendall 10 pairs C=8 D=2 τb=0.60 exact p=0.233`；`Forgetting that a monotone association is still not causation`。
- socscistatistics.com《Kendall's Tau Correlation Calculator》：`Prefer Kendall's Tau when: Sample size is small / There are many tied ranks / Interpretation in terms of probability is preferred`；`Tau-a = (C-D)/[n(n-1)/2]`；`Tau-b = (C-D)/√[(n0-n1)(n0-n2)]`。
- StatsDirect《Kendall's Rank Correlation》：`Spearman's rank correlation is satisfactory for testing a null hypothesis of independence ... but it is difficult to interpret when the null hypothesis is rejected. Kendall's rank correlation improves upon this by reflecting the strength of the dependence`；`In the presence of ties τb is used ... When there are no ties τb = τ`；`gamma = (nc−nd)/(nc+nd)`（对结高度抵抗）；`Tests ... exact form when no tied data ... approximate form through normalised statistic`（n≤1000 精确，>1000 Edgeworth）。
- 玻尔科学百科 Kendall's tau-b：`分母变成了在第一个变量上没有平级的对数与在第二个变量上没有平级的对数的几何平均值`；`即使数据尽可能地一致，τb 系数也无法达到完美的 1 或 −1 ... τb 的最大值将小于 1`（结是数据分辨率天花板）。Tau-c：`对于非方形的列联表 ... X 连续 0–100、Y 二值 ≥50 时 τc=1 而 τb=0.707`。
- TrueSight《Kendall Tau:秩相关背后的工程抉择》：`τa=(C−D)/(n(n−1)/2)` 对平局敏感；`τb 修正不协和对数量`；`τc 对协和对和不协和对都修正，最保守`；复杂度 `Kendall O(n²) / Spearman O(n log n)`；`当所有数据都相等时 τ 的值为 0`。

> WebFetch 直取 cttir / wikipedia 均因 `CODEBUDDY_WEBFETCH_DISABLE_LOCAL_FALLBACK=1` 被拦，按规约如实登记；内容取自 WebSearch 六域逐字片段，未虚构。

## 三条落地判据
1. τ = P(协同)−P(不协同)，自带效应量；同数据 τ 系统性小于 ρ，二者不可互换引用。
2. 结决定变体：τa 全对分母（结多稀释）/ τb √[(n₀−n₁)(n₀−n₂)]（Likert 默认）/ τc 矩形边际可达 ±1；结多时 |τb| 上限 <1 是分辨率天花板。
3. 小样本/结多优先 τ；无结 n 小用精确零分布、有结用结校正正态近似；n 大 O(n²) 劣于 Spearman，无理由别默认 τ。

## 判重
Kendall/τb/协同对/结校正 在本技能正文、references、VI module-memory、co-learn 台账全库 0 本体专节；r822A DeLong 的 jackknife 方差、r798B IRR 的 kappa/ICC 均异命题词面。

触发词：Kendall tau、tau-b、tau-c、concordant、discordant、tied ranks、结校正、等级一致性、rank correlation。
