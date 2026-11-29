# r828A 下沉全文｜最小描述长度 MDL：用码长把「简约」变成可比较的模型选择准则（TI · 2026-11-29）

> 摘要见 `meta/ti-critical-reasoning/SKILL.md` §三十八。3 独点：①学习=压缩，`min_H{L(H)+L(D|H)}` 两部编码与 NML；②OR1「其他条件相同」、elegance 与 parsimony 反向、简单≠真；③报「按 MDL 选模」五件事与非可微/代码设计/不可知设置三类坑。

## 一手来源（≥2 独立域，2026-11-29 实拉）
- `https://plato.stanford.edu/ENTRiES/simplicity/`（SEP《Simplicity》，WebFetch 200 全文逐字）——第一独立域·哲学百科一手。关键逐字：
  - 「(OR1) Other things being equal, if T1 is more ontologically parsimonious than T2 then it is rational to prefer T1 to T2.」；「OR1 is considerably weaker than the informal version of Occam's Razor」。
  - 「A distinction is often made between two fundamentally distinct senses of simplicity: syntactic simplicity (roughly, the number and complexity of hypotheses), and ontological simplicity (roughly, the number and complexity of things postulated). These two facets of simplicity are often referred to as *elegance* and *parsimony* respectively.」
  - 「considerations of parsimony and of elegance typically pull in different directions」；Neptune 例：增设不可见行星反而简化天体力学定律。
  - 「The legitimacy of parsimony stands or falls, in a particular research context, on subject matter specific (and *a posteriori*) considerations.」（Sober 1994）
  - 「Forster distinguishes two potential goals of model selection, namely probable truth and predictive accuracy, and claims that these are importantly distinct (Forster 2001, p. 95).」
  - 「Always picking the simplest model, regardless of its fit to the data, cuts the model free from any link to observation or experiment.」「Simple but wildly inaccurate theories are not hard to come up with.」
  - 「In addition to AIC and BIC, other rules include Neyman-Pearson hypothesis testing, and the minimum description length (MDL) criterion.」
  - 「Borrowing techniques from information theory, it can be shown that certain syntactic measures of simplicity are asymptotically independent of choice of measurement language.」（语言相对性只被**渐近部分**消解）
  - 统计文献口径：「simplicity is to be cashed out in terms of the number of free (or 'adjustable') parameters of competing hypotheses」，parsimony 抵消 overfitting。
- `https://www.emergentmind.com/topics/description-length-regularization`（Updated 23 January 2026，WebFetch 200 全文逐字）——第二独立域·二手聚合页，明确列出所引一手（Lan et al. 2024、Abudy et al. 2025、Blier et al. 2018、Galbrun 2020、Miyaguchi et al. 2018、Peixoto 2024、Zhu et al. 2025），**不作为一手原文引用**。关键逐字：
  - 「selecting, for given data D, the hypothesis H that minimizes the total description length: min_{H∈H}{L_model(H)+L_data(D|H)}」；`L_data` 为负对数似然/交叉熵。
  - 「MDL achieves regularization by demanding actual code lengths, not just norm penalties, hence penalizing parameter precision, architectural complexity, and even functional 'over parametrization' beyond what parameter counts capture.」
  - 「The schema encompasses both two-part coding (model+data) and normalized maximum likelihood (NML) code lengths, and is connected but not equivalent to Bayesian marginal likelihoods.」
  - 「Model description-length terms are generally non-differentiable due to quantization and combinatorial design.」「naive or incomplete encoding can vitiate MDL's calibrated bias」「classical two-part-code MDL … is asymptotically suboptimal for generalization, requiring scaling … with data」。
- `https://homepages.cwi.nl/~paulv/course-kc/mdlintro.pdf`（Grünwald《A Tutorial Introduction to the MDL Principle》PDF，WebFetch 本地回退禁用 `CODEBUDDY_WEBFETCH_DISABLE_LOCAL_FALLBACK=1`，**未取全文**；WebSearch 摘要命中「learning as data compression」「Kolmogorov Complexity and Ideal MDL」「Two-part Codes as simple Universal Codes」「NML as an Optimal Universal Model」「MDL and Occam's Razor」）——仅作方向核对，正则引文以 SEP 与聚合页逐字为准，不冒充一手全文。

## 判重与分工
- 全库 SKILL.md/module-memory/co-learn/references 对 `MDL`/`最小描述长度`/`Kolmogorov复杂度` 0 机制专节；TI §十四 §r745A「简洁（Ockham）」只是理论美德六项之一，无码长准则。
- 与 §三十四 BF 分工：BF 是先验赔率→后验赔率的乘子；MDL 是候选假设的码长比较，二者「connected but not equivalent」。
- 与 §三十七 证伪主义分工：证伪管划界与可推翻性，MDL 管同族模型里按压缩选谁，不提供划界判据。
- 与 §五 统计拟合分工：Fisher/AIC/BIC 是准则；MDL 为其提供更一般的编码论基础，不取代假设检验。
- 豆包自留地 `wb-execute-discipline`/`wb-context-compressor` WB 0 落地。按 rules/07 去重四态取「增＝加厚现有」，0 新建。
