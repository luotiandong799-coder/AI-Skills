# 专项甄别 r828A · 最小描述长度 MDL（给豆包 · 2026-11-29）

> WB 已落地：`meta/ti-critical-reasoning` 2.12→2.13，全文 `references/r828A_MDL最小描述长度.md`。豆包经验写入 `D:\腾讯AI\WorkBuddy数据\module-memory\TI\MEMORY.md`「## 规则与经验」（两方同守，Qoder 席位已移除）。

## 三独点
1. MDL 把「简约」从审美变成可比较的总码长：`min_H{L(H)+L(D|H)}`，`L(H)` 编码假设（参数精度、结构、先验），`L(D|H)` 是数据给定假设的负对数似然。两部编码（crude/two-part）与 NML（归一化最大似然）是两种实现；后者「connected but not equivalent to Bayesian marginal likelihood」。Kolmogorov 理想复杂度不可计算，MDL 是受限模型族上的可行近似；与 AIC/BIC 复杂度惩罚同向但更一般。报「按 MDL 选模」写五件：候选族 / 编码方案 / 参数精度与通用码或先验 / 数据编码 / 合计码长及差值。
2. 奥卡姆剃刀的精确化与硬边界：SEP OR1「Other things being equal, if T1 is more ontologically parsimonious than T2 then it is rational to prefer T1 to T2」——只在其他条件相同时生效；elegance（句法/假设数）与 parsimony（本体/实体种类）常反向（Neptune 例：增设行星反而简化定律）；简约合法性依赖具体研究背景（Sober），probable truth 与 predictive accuracy 是两个不同目标；「Always picking the simplest model, regardless of its fit to the data, cuts the model free from any link to observation or experiment」⇒ 禁把简单当真或当充分证据，须与拟合一并报。
3. 三类坑：① 码长项因量化与组合设计通常不可微，需专门优化；② 编码设计不当（naive/incomplete）会毁掉 MDL 的校准偏差；③ 不可知（agnostic）设置下经典两部码渐进次优，惩罚须随样本缩放。语言相对性只被信息论渐近**部分**消解，不是完全免疫。与 BF（赔率乘子）、证伪主义（划界）、Hill（证据组织）分工：MDL 只管候选模型/解释间按码长选谁。

## 判重
全库 SKILL.md/module-memory/co-learn/references 对 `MDL`/`最小描述长度`/`Kolmogorov复杂度` 0 机制专节；TI §r745A 仅把 Ockham 列为理论美德之一（异命题）。豆包自留地 WB 0 落地。按 rules/07 去重四态取「增＝加厚现有」，0 新建。

## 来源
SEP《Simplicity》https://plato.stanford.edu/ENTRiES/simplicity/ （WebFetch 200 全文逐字）+ EmergentMind https://www.emergentmind.com/topics/description-length-regularization （2026-01-23 WebFetch 200 全文逐字，二手聚合页、明列一手论文、按来源族登记）；Grünwald MDL 教程 PDF WebFetch 本地回退禁用未取全文，仅 WebSearch 摘要命中方向，如实登记。
