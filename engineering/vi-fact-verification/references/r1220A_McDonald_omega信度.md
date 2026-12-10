# r1220A · McDonald's ω 内部一致性信度（VI · 2026-12-10 实拉）

> 一手来源（≥2 独立域，均逐字 WebFetch 全文）：
> 1. ChatSPSS/ChatSRS《Cronbach α vs McDonald ω — 哪个信度指标更可靠？τ-等价假设、因子载荷不等与选用指南》https://chatsrs.com/blog/cronbach-alpha-vs-omega （发布 2026-06-24，全文 200）
> 2. MetricGate《Congeneric Reliability (Coefficient Omega) Calculator》https://metricgate.com/docs/congeneric-reliability （全文 200）
> 3. ERIC EJ1417464《Comparison of cronbach's alpha and McDonald's omega for ordinal data》http://files.eric.ed.gov/fulltext/EJ1417464.pdf （WebSearch 返回正文逐字；PDF 直链本地回退禁用如实登记）
> 4. Cogn-IQ《McDonald's Omega (ωt)》https://cogn-iq.org/statistical-tools/mcdonalds-omega/ （全文摘要）

## 一、α 的隐含前提与 ω 的动机
- ChatSRS 逐字「α 的数学推导隐含了一个前提——τ-等价测量（tau-equivalent measurement）：量表中每道题对潜在构念的因子载荷相等，允许各题项误差方差自由变化」「要求误差方差也相等的更严格条件称为平行测量」。
- 「当不同题项载荷不等（本质上τ-等价失败，即 congeneric 结构）时，α 是信度的有偏低估值（underestimate）——题项载荷差异越大，α 低估越严重。这正是 McDonald（1999）提出 ω 系数的动机：完全放开 τ-等价约束，基于因子分析实际载荷来估计信度。」
- MetricGate 逐字「It is the modern replacement for Cronbach's alpha when the equal-loadings (tau-equivalent) assumption is implausible, which is the usual situation with real test data」「When loadings are heterogeneous, alpha is a lower bound and omega is the less biased estimate」。

## 二、公式
- α = k/(k−1)·(1−Σσ_i²/σ_T²)；k 题项数、σ_i² 第 i 题方差、σ_T² 总分方差。α 不依赖因子分析，可直接由相关矩阵算，代价是 τ-等价。
- ω(total) = (Σλ_i)² / [(Σλ_i)² + Σθ_i]；λ_i 单因子载荷、θ_i 唯一性（误差）方差，MetricGate 给 θ_j = 1−λ_j²。
- MetricGate 逐字「When all loadings are equal the numerator and denominator collapse to the alpha formula, which is why alpha is a special-case lower bound of omega under the congeneric model」「at least three [items] are required to identify the factor」。
- ChatSRS「ω >= α（等号当且仅当严格 τ-等价时成立），实际数据中 ω 通常高于 α，差距反映了 τ-等价假设被违背的程度」。

## 三、ω 的两个版本
- ω_total 含因子间相关（公式分母加 2ΣCov(factors_ij)），估总分信度，单/多因子总分场景。
- ω_hierarchical 只取一般因子 g 的载荷 λ_ig，剔除组因子贡献，回答「量表总分中，有多少比例来自单一公共因子（而非子维度）」即总分解读单一构念的合法性。
- 实操：单维度量表报 ω_t（=ω）；多维度量表用总分必须报 ω_h；只用子量表得分则每个子维度单独算 ω_t。

## 四、选用判据
- CFA 载荷差异显著（相差 > .15）→ ω；Δ(ω−α)<.03 实质等价、.03≤Δ<.08 注明差值与原因、Δ≥.08 τ-等价实质偏离优先报 ω（引 McNeish 2018 / Hayes & Coutts 2020）。
- τ-等价近似成立的五类违反信号：长题 vs 短题、反向题重编码后仍差异显著、多子维度强制单因子、探索阶段题目质量参差、小样本 N<200。
- MetricGate 阈值：0.70 acceptable / 0.80 good / 0.90 excellent。报四件：题项数、样本量、系数到两位小数、CI；若算了 α 与 ω 两者都报，不 cherry-pick。
- 短量表（<5 题）ω 优于 α（α 波动大）；量表开发/方法学论文 α+ω 都报。

## 五、边界
- ERIC 逐字「the alpha produced more accurate estimates under a small sample size and number of items」「under small sample sizes and unequal factor loadings omega estimation becomes biased」「the difference between alpha and omega has 'no practical consequences' when the average factor loadings are .7 or higher and the difference among the loading values is .2 in absolute values」。
- MetricGate 限制：ω 假设基本单维（多维需 hierarchical/bifactor ω）；一因子快速抽取近似 CFA 解；Heywood 截断在有近冗余题时有偏；连续题处理，强分类/偏态需 polychoric 变体；点估计忽略抽样误差除非配对 bootstrap CI。
- ChatSRS 误解澄清：「ω > α 说明 ω 的值更好」不对——ω 通常更高是修正 α 的低估偏差，并非更宽松；τ-等价成立时两者相等。选择逻辑在假设是否成立，不在数值高低（α=.85 但 τ-等价违反也应重算 ω）。两者都不证明量表单维或有效。
- Rho_C（组合信度，SEM 文献 Raykov1997）与 McDonald ω（经典测量理论）公式相同、单因子模型下结果一致，异名可互换，注明来源即可。
