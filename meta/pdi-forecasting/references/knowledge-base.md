# pdi-forecasting 细则下沉（SKILL.md 正文预算内留索引行，原文在本文件）

## §r001 · 九、来源


### 2026-11-07 首拉

- 超预测 / IARPA ACE / Brier≈0.14 超基线 30%：judgmentcallpodcast.com/2026/08/82361-forecasts-3-archetypes-why-the-hedger-wins-in-2026
- 五步框架 / 基率先行 / 单因素 10–15pp 上限 / Metaculus 0.111：duelduck.com/blog/how-to-price-a-prediction-beginners-framework
- 校准可训练 / Brier 0.166 vs 0.259 / 0.25 参考：predictionmarketsindex.com/learn/calibration-and-forecasting-skill
- Tetlock 序列 / 似然比 / 参考类 / 范围敏感性 / Pre-Mortem / extremize：soul-atlas.github.io/souls/superforecaster
- 费米化 / 双视角 / 贝叶斯更新 / Brier 闭环：xueqiu.com/9169772982/394454891

### 2026-11-08 r706B 增补（逐字核验）

- scikit-learn.org/dev/modules/calibration.html §1.16（严格适当评分规则同时测三量、「limited use for assessing calibration alone」、低 Brier ≠ 更好校准、n_bins 偏差-方差与 cube_root、校准器须独立数据）（WebFetch 全文）
- scikit-learn.org/stable/modules/generated/sklearn.calibration.calibration_curve.html（空箱不返回、uniform/quantile 策略）
- metricgate.com/docs/scoring-rules-brier（strictly proper 定义、Murphy 分解、BSS=1−BS/UNC、log loss 在尾部发散而 Brier 有界）
- handwiki.org/wiki/Brier_score（BS=REL−RES+UNC、reliability=0 才完美、BSS=1−BS/BS_ref）
- sciencedirect.com/science/article/pii/B978044318681300026X Ch.14（UNC 不同不可比、「inappropriate to compare forecasts for systems with significantly different UNC values」）
- onlinelibrary.wiley.com/doi/10.1002/2013JD020195（Murphy 分解实证：人类预报 reliability 差但 resolution 高 ⇒ 单看总分误判）
- JMLR 23-0106 / Gneiting & Raftery 2007（严格适当定义式，经 ima.qq.com 索引实拉）
- 判非：BS 三病灶表、周度复盘流水线已在 §六（brierscore.com / inferensys.com / brightlearn.ai），本轮不重复落；`wb-agent-evaluation` 的评测集有效性亦不在此重复。

### 2026-11-08 r717B 增补（逐字核验，四独立域交叉）

- mbrenndoerfer.com/writing/calibration-machine-learning-confidence-accuracy-ece/limitations-and-impact（2026-02-26；ECE 箱数 10–20 不可比、0.03@15箱 vs 0.04@10箱、equal-width 失衡误导、只测校准不测 sharpness、恒报基率 0.7 完美校准但无用、温度缩放假设跨类均匀；WebFetch 全文逐字）
- www.thelion.ai/guide-to-decision-models（Ch.7 Calibration；"Temperature ... changes calibration without changing accuracy at all"、0.8 阈值 + T=2.2 → 份额腰斩、"every threshold tuned before the fit has to be tuned again"、ECE 两盲点 0.031/1200/990、Nimble Score ECE 0.105→0.177、Laya Khmer 0.000 accuracy / 0.952 confidence；WebFetch 逐字核验）
- mlmentorship.com/concepts/expected-calibration-error（2025-08-18；ECE 加权定义、MCE/Adaptive/Class-wise/Top-label 变体、"Shared positive scaling preserves multiclass argmax, not every probability-threshold action"、Platt/isotonic/vector-matrix 对决策的影响、"Calibration is not generally lossless"、四个 common pitfalls；WebFetch 全文逐字）
- lifeofresearch.com/preprints/133/files/136/calibrated-is-not-informative.pdf（预印本；binned ECE 有偏、Roelofs 2022 等质量箱/去偏、Kumar 2019、Nixon 2019 排名随度量变、Blasiok 2023 ECE 非连续、分布漂移 Ovadia 2019；WebSearch 结果全文，逐串命中）
- metricgate.com/blogs/predictive-uncertainty-calibration-methods/（交叉佐证：ECE/MCE/Brier 三者并用、子群漂移 overall ECE 0.01 可藏 0.15、Platt/isotonic 不改 AUC、堆叠校准两次会劣化；WebSearch 结果全文）
- 判非：`ECE` 全库 46 命中经词边界复核仅 6 文件且为 `recent` 等子串噪声；`vi-fact-verification` L96、`00_AI智慧进化研究主线` 的 AUROC/ECE、`wb-agent-evaluation` KB 的 isotonic vs temperature scaling 均属不同命题；`sharpness` / `温度缩放` 命中在豆包自留地 KB（上下文卫生 / 评测阈值诊断），WB 0 落地。

## §r002 · 十二、聚合多个概率时"取平均"本身会系统性压扁信心（PDI · r742A 2026-11-14 实拉，四独立域交叉）


§七管"用哪把尺评分"、§八管"校准指标自己有什么缺陷"、§十管"预测对象形态决定尺"、§十一管"区间/集合预测保证什么"。本节管更前置的一层：**多个独立预测合成一个数时，简单平均这个动作本身就是一个有偏估计量**。§三 那句"多源平均 + 适度极端化"只是技法口号，本轮补上它为什么成立、什么时候反而不该极端化、以及怎么验收。

### r742A-1 ★两个彼此独立的压扁机制，只有一个能靠换统计量躲开
Baron / Mellers / Tetlock / Stone / Ungar（Decision Analysis 2014, 11(2):133-145）官方摘要逐字：把多人概率估计合成共识时通常用简单加权平均，而"Such aggregated probabilities correspond more closely to the real world if they are transformed by **pushing them closer to 0 or 1**"。两个 distorting factors：
- **因素一＝概率尺度两端被压缩**：逐字 "The first factor is the **compression of the probability scale at the two ends**, so that random error tends to push the average probability toward 0.5. This effect **does not occur for the median forecast, or, arguably, for the mean of the log odds** of individual forecasts." ⇒ 这是**算术平均这种统计量自带的**偏差，换中位数或对数几率均值即可绕开，不是"人太保守"。
- **因素二＝每个人都把自己只见部分信息这件事算进了谨慎里**：逐字 "the result of forecasters taking into account their **individual ignorance of the total body of information** available. Individual confidence in the direction of a probability judgment (high/low) thus fails to take into account the **wisdom of crowds** that results from combining different evidence available to different judges." ⇒ 群体合并后掌握的信息多于任何个人，但平均把每个人的谨慎原样保留了；这一条**对 mean / median / mean of log odds 三者都生效**。
- 官方结论逐字："We show that the same transformation function can approximately eliminate both distorting effects **with different parameters for the mean and the median**. And we show how, in principle, **use of the median can help distinguish the two effects**." ⇒ 判据：① 报聚合数必须写明用的是 mean 还是 median、有没有做 log-odds 变换；② 两种成因的修正强度参数不同，不能拿一个 extremize 系数一套用到底；③ 想判断"偏保守到底来自哪一个"，用中位数与均值之差做诊断，而不是凭直觉调系数。与 §7.2「一个 BS 同时测三件事」分工：那条讲单个分数不能证明校准，本条讲**聚合这个动作**本身带偏。

### r742A-2 ★极端化强度是"信息重叠度"的函数，不是可调超参
Satopää / Pemantle / Ungar《Modeling Probability Forecasts via Information Diversity》（arXiv:1406.2148，v1 2014-06-09 / v5 2015-09-10）官方摘要逐字：主观概率估计的异质性"is often more important than **measurement noise**"，论文建模"experts that use **partially overlapping information sources**"，并"shows how the **optimal amount of extremizing of the average probability forecast** (shifting it closer to its nearest extreme) **varies as a function of the experts' information overlap**. Our model thus gives a more principled understanding of the **historically ad hoc practice** of extremizing average forecasts."。UQAM 学位论文（GJP/ACE 综述）逐字佐证："An ideal opinion pool maximizes both calibration and sharpness (Ranjan & Gneiting, 2010)"、"linear opinion pools are **necessarily uncalibrated and lacking in sharpness**… too close to the marginal event frequency… leading to **underconfidence**"。
- 判据：① 信息完全重叠 → 最优聚合退化为平均；完全不重叠 → 趋向投票；**同一个模型在同一批新闻上跑 5 次不是 5 个独立信息源**，对它做极端化等于凭空造信心；② 极端化系数 a 必须**从已结算的同类问题上学出来**（在 log-odds 上取均值再乘 a 映射回概率，a=1 即赔率几何平均，a>1 才产生极端化），不许在事后挑让 Brier 好看的 a；③ 登记每个来源的信息集（看了什么、与谁重叠），否则"多源"只是重复计数。与 §8.3「重校准不是无损操作」分工：那条改的是概率值到下游阈值的映射，本条改的是**多个概率如何合成一个**。

### r742A-3 ★聚合器可以比"平均 + 极端化"更省，且同时做偏差校正与极端化
Satopää / Baron / Foster / Mellers / Tetlock / Ungar《Combining multiple probability predictions using a simple logit model》（International Journal of Forecasting 2014, 30(2):344-356）官方著录摘要逐字："construct a **likelihood-based aggregation formula**… The resulting aggregator has a simple analytical form that depends on a **single, easily-interpretable parameter**. This makes it computationally simple, attractive for further development, and **robust against overfitting**. Based on a large-scale dataset in which **over 1300 experts tried to predict 69 geopolitical events**, our aggregator is found to be **superior to several widely-used aggregation algorithms**."；UQAM 综述逐字："Satopää et al. (2014) used a recalibration technique based on the logit function which was able to **out-perform both the unweighted mean and the Beta-transformed linear opinion pool** algorithm suggested by Ranjan and Gneiting (2010)"。DataField《Further Reading》独立第三方逐字："Introduces the logistic recalibration approach to finding the optimal extremizing factor. Shows that this approach outperforms simple extremizing and provides **both bias correction and extremization simultaneously**."；同页另立"**Forecast Combination Puzzle**"（Stock & Watson 2004 / Smith & Wallis 2009）："simple combination methods frequently outperform more sophisticated approaches"、"the **estimation error in optimal weights** is often large enough to offset the theoretical advantage of optimization"。
- 判据：① 聚合方案升级前先问"多了几个待估参数"——单参数 logit 聚合器优于多参数的复杂加权，是因为后者在有限已结算题上把权重估歪；② 结算台账把「偏差校正」与「极端化」分两栏记，别用一次 Brier 改善同时给两者发奖；③ 简单平均是强基线（forecast combination puzzle），声称"新聚合更好"要在**同类题的样本外**比，不能只在拟合集上比。与 §7.1「严格适当规则」分工：那条约束评分尺，本条约束聚合器选型。

### r742A 来源与判非（逐字核验，2026-11-14）
- `pubsonline.informs.org/doi/10.1287/deca.2014.0293`（INFORMS 官方期刊页，Published Online 19 Mar 2014，WebFetch 200 摘要全文逐字）— 一手
- `econpapers.repec.org/article/inmordeca/v_3a11_3ay_3a2014_3ai_3a2_3ap_3a133-145.htm`（RePEc/EconPapers 著录，Decision Analysis 2014 vol.11 iss.2 pp.133-145，WebFetch 200 摘要逐字，双域交叉）— 一手著录
- `arxiv.org/abs/1406.2148`（arXiv 官方 abs 页，WebFetch 200 摘要逐字 + v1/v5 提交史）— 一手
- `www.econbiz.de/Record/.../10011051471`（IJF 30(2):344-356 官方著录，1300 experts / 69 events / single parameter / robust against overfitting 摘要逐字）— 一手著录
- `archipel.uqam.ca/20294/1/D5145.pdf`（UQAM 机构库学位论文，GJP 聚合算法综述，WebSearch 快照逐字：linear opinion pool / necessarily uncalibrated / logit 优于 unweighted mean 与 beta-transformed linear pool）— 学术一手交叉
- `datafield.dev/learning-prediction-markets/part-04/chapter-25/further-reading.html`（独立教材书目页，WebFetch 200 全文逐字：Clemen 1989 / Ranjan & Gneiting 2010 / forecast combination puzzle / Satopää 2014 同时做 bias correction + extremization）— 独立域交叉
- `olivlaw.com/en/us/cugetari/prognoza-20-extremizarea`（第三方课程笔记，含 log-odds 幂次 a 的算例与"a 从已结算题上学"的操作口径；**商业/教学立场，仅作算例交叉，不作结论唯一来源**）
- **判非**：`extremiz` 全库 SKILL.md 仅 1 命中＝本技能 §三「多源平均 + 适度极端化」的一句技法口号（无机制、无适用边界、无验收）；本轮把它展开为两个独立成因、信息重叠度函数与聚合器选型，**不重复口号本身**。`Ranjan` 命中在 `engineering/wb-execute-discipline/SKILL.md`（Ranjan Kumar，人名巧合，非 Ranjan & Gneiting 2010），不同命题。`log odds` / `logit aggregat` / `information overlap` / `wisdom of crowds` / `opinion pool` / `linear pool` / `under-confident` / `1300 experts` / `calibrated forecasts` 全库 SKILL.md **0 命中**；`extremiz` co-learn 台账 1 命中经查为 r710A 之外的历史建议引用，非本命题。豆包自留地 WB 0 落地。
- **未采纳**：具体极端化系数 a 的拟合值、GJP 各年 Brier 数字、beta-transformed linear pool 与 QRA/conformal 等建模方法族（沿用 §十 r734A 判非不搬）。B/C 两轮结论一律不复用。

## §r003 · 七、评分规则的选择与「同一个分数不能同时当三把尺」（2026-11-08 r706B 实拉）


> 与 §六 分工：§六 用 Brier 分解诊断**病灶**（修校准还是修信号）；本节管**该用哪把尺、这把尺能不能证明结论**，以及校准曲线本身的测量误差。避免「算了个 BS 就宣布校准变好」这类越界。

### 7.1 评分规则是激励设计，不是中性计分器

- **严格适当（strictly proper）** 的定义：期望分在「报出真实信念」时唯一取最优（JMLR 23-0106 原文 "It is strictly proper if inequality (1) is strict unless p = q"；另有定义式 `E_{Y~q}[s(q,Y)] > E_{Y~q}[s(p,Y)]`，"A prediction of p = q is truthful, as the agent simply reports her belief q"）。⇒ **用适当评分规则记账，才使「不装、不迎合、不硬造概率」成为最优策略**；换成命中率/准确率就会奖励把 0.4 说成 1。
- **Brier 与 log score 惩罚尾部的行为不同**：两者都严格适当，但 Brier 有界（二元 0–1）、log score 在 `p→0` 而事件发生时**发散到 ∞**；metricgate 逐字 "log loss diverges, Brier remains bounded"、"When the cost of overconfidence dominates, log loss is the more discriminating choice"。⇒ **0/1 极端断言的代价用 Brier 会被大幅低估**；本技能 §三 的 0.1–0.9 校准带在高风险题上应配 log score 复核，不能只报 BS。
- 判据：**选尺先于下注**。结算后再挑对自己好看的分数 = 把评分规则变成可博弈对象；台账必须事先写明本题用哪个规则、为什么。

### 7.2 ★一个分数同时测三件事 ⇒ 不能用它单独证明校准

- scikit-learn 原文逐字："Strictly proper scoring rules … assess calibration (reliability) and discriminative power (resolution) of a model, as well as the randomness of the data (uncertainty) at the same time. **As it is not clear which term dominates, the score is of limited use for assessing calibration alone** (unless one computes each term of the decomposition). **A lower Brier loss, for instance, does not necessarily mean a better calibrated model, it could also mean a worse calibrated model with much more discriminatory power**."
- ⇒ **BS 变好 ≠ 校准变好**：可能是分辨率涨了压过可靠性恶化。要宣称「校准改善」，必须同时给出分解后的 CAL/REL 分量或可靠性图；单报 BS 的趋势不构成证据（接 §六 三病灶，但结论方向相反：§六 用分解诊断，本条禁止用未分解的分数做结论）。
- **UNC 由题目难度决定，不是预测者水平**：ScienceDirect 原文 "It is inappropriate to compare forecasts for systems with significantly different UNC values"；BSS = 1 − BS/BS_ref 才把基率难度归一。⇒ 跨题目集/跨周期比原始 BS 排名无意义；要给出同参考基线的 BSS。

### 7.3 可靠性图（校准曲线）自带估计误差，别把图当真相

- **分箱是偏差-方差权衡**：scikit-learn 原文 "a higher number of bins provides a more granular view (less bias), it also requires more data to ensure that each bin has a sufficient number of samples to produce a stable estimate of the fraction of positives (variance)"；`n_bins="cube_root"` 自动取 ⌈n^(1/3)⌉，"For a small number of samples, say 100, it might return slightly too low number of bins"。⇒ **个人预测台账样本少时，校准曲线的每个点都不稳**；必须同时报每箱样本数，箱数少就别下细粒度结论。
- **空箱与分箱策略**：`calibration_curve` 文档 "Bins with no samples … will not be returned, thus the returned arrays may have less than n_bins values"；`strategy` 有 `uniform`（等宽）/`quantile`（等样本）。⇒ 曲线点数少于箱数不是 bug；混用两种策略画的图不可直接比。
- **★校准器必须独立于生成预测用的数据**：scikit-learn 原文 "Ideally, the calibrator is fit on a dataset independent of the training data used to fit the classifier … Using the classifier output of training data to fit the calibrator would thus result in a **biased calibrator that maps to probabilities closer to 0 and 1 than it should**"；`CalibratedClassifierCV` 用交叉验证保证无偏。⇒ **用自己那批已结算预测去拟合自己的校准映射，会把概率系统性推向极端**；留一份独立校准集，或至少交叉验证。

### 7.4 落地清单

1. 登记预测时同时写死：本题评分规则（Brier / log）、结算来源与日期、参考基线 BS_ref。
2. 报告改善前先算三分量；只报 BS 一律标注「未证明校准改善」。
3. 高风险题（0.1–0.9 带边缘）加算 log score，检查极端自信是否被 Brier 掩盖。
4. 画可靠性图必带每箱样本数；样本 <100 只作定性参考。
5. 校准映射用独立集或 CV 拟合，禁止在同一批结算样本上自校准。



## r1117B · 多 agent 预测聚合：几何均值赔率 + extremizing，α 由独立性定（PDI · 2026-12-06 实拉）

> 定位：本节管「N 个 agent 各给一个概率，怎么合成一个数」。与 `meta/di-decision-tradeoff` r1117A 分工：那条管离散选项的投票前提；本条管**连续概率**的合成与 extremizing。

**B1 · 别用算术平均，用几何均值赔率**
Satopää 等的模型给出 MLE 形式的合成器：`p̂_G(a) = exp(a·ȳ)/(1+exp(a·ȳ))`，其中 `ȳ` 是各专家 **log-odds 的均值**；等价写法是「各预测赔率的几何均值，再取 a 次幂」。同文说明该形式便于扩展权重与交换聚合/变换次序。EA Forum 的实测总结：非 extremize 的几何均值赔率**稳健优于算术平均与中位数**，extremize 版本在该数据集上 Brier 最好。
- 判据：拿到的是一串概率 p 时，先转 `o=p/(1-p)`，再取几何均值（等价于 log-odds 算术平均），最后 `p=o/(1+o)` 转回。**直接平均概率会系统性压向 50%**，把一致的高置信信号摊薄。
- 反例：三个 agent 给 75%/75%/75%，算术平均仍是 75%；但在赔率空间它们是 3:1 的三份证据，合成应当高于 75%（见 B2）。

**B2 · extremizing 的强度 a 由"独立性"决定，不是越大越好**
Ornstein 的推导（贝叶斯更新视角）：若每人证据完全独立，`o_group = o_1×o_2×…×o_n`（等价 a=n，全贝叶斯更新）；若**完全没有**独立信息，a=1，合成退化为平均；现实在两者之间。同文给出经验值：**超级预测者数据集上 Satopää 等（2014）用 a≈2.5**。
- 判据：多 agent 用同一模型、同一检索、同一上下文时，**a 应取接近 1**——它们不是独立证据，强行 extremize 等于伪造信心。
- 判据：agent 之间有真正不同的信息来源（不同语料、不同工具、不同角色视角）时才把 a 调大；a 的取值要写下依据。
- 反例：五个 agent 读同一份 PDF 各报 70%，主 agent 按 a=5 合成到 95% → 把一次证据放大了五倍。

**B3 · 相关性吃掉有效样本量：团队要分享信息，不是分享结论**
Ornstein 同文对实践的直接推论：读多方简报时要判断「each author is bringing a different perspective, or if everyone is relying on the same evidence」，并主张「Organize teams so that they **share information rather than just sharing conclusions**」。Satopää 等（arXiv:1406.2148）用"部分重叠信息集"模型把 extremizing 解释为**信息多样性**的函数——重叠越多，可 extremize 的空间越小。
- 判据：多 agent 编排时，**先分流信息源，再汇总结论**；让 A 查官方文档、B 查 issue、C 跑实验，比让三人各自"综合判断"更有价值。
- 判据：汇总时记录每个 agent 的**信息源清单**；来源高度重合的几条预测应当合并计为一条，而不是当成多票。
- **提升层**：工作流（信息分流）/ 可复用 Skill（来源清单模板）。

**B4 · 等权优先；加权需要强证据，否则是过拟合**
Satopää 同文明确：多位作者（Armstrong 2001、Clemen 1989、Graefe 等 2014）都主张**除非有强证据支持不等权，否则用等权**；加权版本会引入 N 个参数，「computationally complex and susceptible to overfitting」。
- 判据：没有该 agent 的历史校准记录（Brier/命中率）时，一律等权；有记录才按记录加权，且要留出样本外验证。
- 判据：不要因为某个 agent"看起来更专业"就给它更高权重——那是印象，不是校准数据。
- 反例：给"资深 agent"2 倍权重、其余 0.5 倍，却从未验证过它在同类问题上的准确率。

**B5 · a 必须在历史事件上用 Brier 拟合，且不可跨人群移植**
Satopää 同文的方法：用 K 个已知结果的事件及对应预测池，扫不同 a 的 mean score，取最优；EA Forum 亦载「the extremizing parameter a that attains the best Brier score」需在数据集上确定，并指出 log-odds 与概率两种聚合的最优 a 并不相同。
- 判据：a 是**数据集属性**，不是通用常数；换任务域、换 agent 组合就要重新拟合，superforecaster 的 2.5 不能直接搬到"多 agent 技术决策"上。
- 判据：没有历史结果可拟合时，**取 a=1（纯几何均值）并标注"未校准"**，不要拍一个 2 或 3。
- 反例：把文献里的 a=2.5 直接用于内部 agent 池，且从不回测。

来源：Joseph T. Ornstein《Aggregating Forecasts》课程讲义（贝叶斯更新推导、完全独立 a=n、完全不独立 a=1、superforecasters a≈2.5、共享信息而非结论）；EA Forum《When pooling forecasts, use the geometric mean of odds》（几何均值赔率优于算术平均与中位数、extremize 后 Brier 最优、两种聚合最优 a 不同）；Satopää et al. 2014《Combining Multiple Probability Predictions Using a Simple Logit Model》（`p̂_G(a)` 公式、几何均值赔率、等权主张、过拟合风险）；Satopää/Pemantle/Ungar《Combining Probability Forecasts and Understanding Probability Extremizing through Information Diversity》(arXiv:1406.2148)（部分重叠信息集、extremizing 与信息多样性）。

## r1219L · iTransformer：不改模块，只把「token」的轴倒过来——变量成 token，序列成特征（正文下沉 `references/r1219L_iTransformer.md`，零丢失）

## r1221C · TimesNet：把 1D 序列按多个周期折成 2D 张量，让视觉 2D 核同时看见周期内与周期间变化（PDI · 2026-12-10 实拉，≥2 独立域一手交叉，3 独点；全文见 `references/r1221C_TimesNet时序二维变化建模.md`）
- **★观察与升维**：论文逐字「real-world time series usually present multi-periodicity ... overlap and interact」，每个时间点的变化既受同周期相邻时刻（intraperiod 短期）又受相邻周期同相位（interperiod 长期趋势）影响；1D「can only present the variations among adjacent time points」。→ 判据：多周期叠加 + 两类变化是升维动机，无清晰周期时退化为无限周期、只剩 intraperiod。
- **★1D→2D 变换与 TimesBlock**：FFT 取 top-k 幅值频率 → `p_i=⌈T/f_i⌉` → 零填充后 `Reshape_{p_i,f_i}` 成 k 个 2D 张量，**列=intraperiod、行=interperiod**（逐字）；每个 TimesBlock 残差 `X^l=TimesBlock(X^{l-1})+X^{l-1}`，对**深层特征**做变换（非仅原始输入，消融 85.49%→84.85%）、共享参数 Inception 多尺度 2D 核、按 FFT 幅值 softmax 加权融合 k 个表示，模型规模与 k 无关。→ 报四件：top-k 与 p_i、行列映射、是否每层变换、共享 Inception+幅值聚合。
- **★五任务通用与边界**：论文逐字「consistent state-of-the-art in five mainstream time series analysis tasks」短/长期预测·插补·分类·异常检测；分类均 accuracy 73.6% 超 Rocket 72.5%/Flowformer 73.0%。边界=k 对预测/异常检测更敏感、只取 top-k 丢高频弱周期、不给有限样本覆盖（§r794C conformal）、不替变点(§r808C/§r851A)/趋势显著(§r898C)/临界慢化(§r889C)判定。→ 与 §r904C PatchTST（patch+通道独立）/§r1219L iTransformer（变量成 token）/§r908C Chronos（预训练零样本）/§r902C 小波（时频分解+重构）分工：本条是 FFT 发现周期+2D 视觉骨干+幅值融合的任务通用 backbone。
- 来源：arXiv:2210.02186v3 HTML 全文 WebFetch200 逐字 + 清华官方 PDF（Table 8/9 消融）+ alphaXiv 中文全文 + 腾讯新闻 ICLR2023 解读。均 2026-12-10；arXiv:2302.06360 误命中群机器人论文如实登记弃用。

## r1223C · DLinear：用分解+两层线性反证「Transformer 赢在注意力抓时序」（PDI · 2026-12-10 实拉，≥2 独立域一手交叉，3 独点；全文见 `references/r1223C_DLinear线性预测.md`）
- **★排列不变自注意力丢时序（机制判据，逐字）**："the nature of the permutation-invariant self-attention mechanism inevitably results in temporal information loss"——语言任务词与词有点对语义相关、打乱顺序影响小；时序原始数值点间几乎无点对语义相关、顺序本身最关键。位置编码+token 嵌子序列只能"保留部分顺序信息"，不能消除排列不变性。→ 说"加了位置编码就够"要反问：注意力对 token 对仍排列不变，位置只是弱注入。
- **★真归因=DMS 不是注意力（最易误读处，逐字）**："the relatively higher long-term forecasting accuracy ... has little to do with the temporal relation extraction capabilities of the Transformer architecture. Instead, it is mainly due to the non-autoregressive DMS forecasting strategy"——既有工作比的基线是自回归 IMS（误差累积），Transformer 赢在直接多步 DMS。DLinear 结构逐字：移动均值分解 `X_s=X−X_t`，`X̂=W_s X_s + W_t X_t`（`W_s,W_t∈R^{T×L}` 两个单层线性）；变体 DLinear-S（各变量共享，默认）/DLinear-I（逐变量），变量季节性趋势不同时 S 可能差。四优点逐字：O(1) 最大信号路径、高效（仅一线性层/推理快）、可解释（可视化分支权重）、易用（几乎不调参）。
- **★实证口径与边界/分工**：九个真实数据集 LTSF-Linear "outperforms ... in all cases/most cases, often by a large margin"（v1/v2 措辞差异如实并列）；作者是倡导复查 Transformer 在异常检测等其他任务的有效性，非宣告一切时序任务无效。中文二手边界如实登记：平稳序列 Transformer 杀鸡用牛刀，复杂趋势/季节/非平稳下简单线性可能学不到深层关系。→ 与 §r904C PatchTST（patch+通道独立真正反超线性，官方 21.0% MSE 降）说明 DLinear 非终局；§r1219L iTransformer（变量成 token）/§r1221C TimesNet（FFT 折 2D）/§r908C Chronos（预训练零样本）/§r906C N-BEATS 分工。报四件=分解与否、DMS vs IMS、S/I 变体、归因（注意力能力 vs DMS 策略）。arXiv:2205.13504v2 HTML 全文 WebFetch 本地回退禁用如实登记，改 WebSearch 命中 PDF/HTML 逐字。
- 来源：arXiv:2205.13504v2 HTML/PDF 全文逐字 + AAAI 2023 官方著录（DOI 10.1609/aaai.v37i9.26317）+ CSDN 中文解读。均 2026-12-10。


### r1242C
- **★多尺度混合视角替代「单一尺度分解/多周期」**：摘要逐字「time series present distinct patterns in different sampling scales. The microscopic and the macroscopic information are reflected in fine and coarse scales respectively, and thereby complex variations can be inherently disentangled」；做法=平均池化下采样成 x₀..x_M（x₀ 最细含微观季节、x_M 最粗含宏观趋势），投射嵌入后堆叠，全 MLP 只有 PDM + FMM 两块。→ 判据：**细尺度看季节、粗尺度看趋势是设计假设不是数据自动给出**；与 §r906C N-BEATS / §r1223C DLinear（都在单尺度做分解+线性）分工，不并存。
- **★PDM 两分量反向混合，方向由「微观/宏观分别聚合」定**：每尺度先移动平均分解（借 Autoformer）得季节 S/趋势 T；季节 fine→coarse 逐字 `S_i^mixed=MLP(S_i, Upsample(S_{i+1}^mixed))`（把细粒度季节细节往上聚），趋势 coarse→fine 逐字 `T_i^mixed=MLP(T_i, Downsample(T_{i−1}^mixed))`（拿粗尺度稳定宏观趋势往下引）。消融逐字：分解后分开混优于不分解直接混，且季节 bottom-up + 趋势 top-down 双向最优、反转方向变差。→ 判据：**分解后按分量走相反方向是消融验证的设计，不是随便拼接**；方向是作者设计理由非独立因果证明。

## r1246 下沉（自 SKILL.md 正文 395-428 行 · 2026-12-11）

## r851A · PELT 变点检测（全文下沉 `references/r851A_PELT变点检测.md`）

PELT 剪枝掉"未来永不可能最优"的候选点求带惩罚最优分割，平均 O(n) 全局精确最优（vs binary segmentation 近似）；β=2log n 对应 BIC、β=2 对应 AIC，过低误报过高漏检须 penalty sensitivity。与 §r808C CUSUM 分工（在线监控 vs 离线全段分割）。

## r864B · Conformal Prediction（全文下沉 `references/r864B_Conformal预测区间.md`）

Split conformal：k=⌈(n+1)(1−α)⌉ 取第 k 小不一致性分数，n+1 是有限样本保证关键；保证是边际/平均覆盖非条件覆盖（小值99.1%/大值66.1%）；时序用序列切分保可交换性、漂移用 adaptive conformal 调 α。与 §r851A PELT 分工：PELT 离线定位变点，conformal 套覆盖区间。

## r877C · 加权区间调度 + 最优停止：什么时候做、做哪个，都是可递推的最优决策

加权区间调度按结束时间排序 + OPT(j)=max{OPT(j−1), w_j+OPT(p(j))}，贪心对加权版可任意坏须用 DP；最优停止用 α/β 边界判「再观察还是拍板」，同秘书问题族。预测给分布、调度/停止把分布变成行动决策。全文见 `references/r877C_加权区间调度与最优停止.md`。

## r880C · 粒子滤波 / SMC（全文下沉 `references/r880C_粒子滤波SMC.md`）

## r885C · 卡尔曼滤波 KF（全文下沉 `references/r885C_卡尔曼滤波.md`）

## r889C · 临界慢化与早期预警信号：临界点前「恢复变慢」留下 AR1↑/方差↑ 足迹（PDI · 2026-12-04 实拉，2 独立域一手交叉，3 独点；全文见 `references/r889C_临界慢化早期预警.md`）
> 独点 1-3 + 来源判非全文已下沉 `references/r889C_临界慢化早期预警.md`（含 Scheffer2009 统计足迹/IOP 诚信边界/报四件与 PELT·conformal 分栏），零丢失。

## r892C · STL 季节分解（全文下沉 `references/r892C_STL季节分解.md`，含四优势/两窗口/robust/不自动日历效应）

## r894C · TBATS 复杂季节性预测：三角傅里叶把长周期/非整数季节压成少量谐波（PDI · 2026-12-05 实拉，≥2 独立域一手交叉，3 独点；全文见 `references/r894C_TBATS复杂季节性预测.md`）
**独点1** TBATS=Trigonometric seasonality+Box-Cox+ARMA errors+Trend+Seasonal（De Livera/Hyndman/Snyder 2011 JASA 106(496):1513-1527）。ETS/ARIMA「CANNOT handle」复杂季节的根因「Too Many seasonal components lead to over-parameterization」；BATS 每季需 m_i 个 seed state 长周期 intractable、「DOES NOT solve the complex seasonality problem」。适用=多重（每小时 24/168、每日 7/365.25、半小时 48/336）+非整数(365.25)+长周期/双历法。与 §r892C STL（分解非预测区间）、§r830C Holt-Winters（单季）、§r820C ARIMA（单整季）分工。
**独点2** 季节分量傅里叶对 `s_t^(i)=Σ_j[s_{j,t}cosλ_j+s*_{j,t}sinλ_j]`、`λ_j=2πj/m_i`，谐波上限 k_i=m_i/2(偶)/(m_i−1)/2(奇)；「most seasonal components will require fewer harmonics」⇒参数量 O(k)≪O(m)、可建非整数频率。实证 seed states BATS52 vs TBATS `2×5=10`。Box-Cox 稳定方差(需正值)、ARMA(p,q) 抓残余短期自相关、阻尼 φ 衰减长期趋势；AIC 自动选 λ/ARMA 阶/阻尼/谐波/是否趋势。识别式 TBATS(ω,φ,p,q,{m₁,k₁},…)。
**独点3** 边界=多谐波长序列计算昂贵、不能纳外生回归变量（改 SARIMAX/Prophet）、假设季节稳定不建突发体制转变、Box-Cox 需正值、Ljung-Box 显著=仍漏结构。步骤 msts→tbats()→forecast→保留集→残差诊断。报告四件=季节周期+谐波/Box-Cox λ/ARMA 阶与阻尼/逆变换区间与 Ljung-Box。
**来源与判非**：一手1 MetricGate TBATS 文档 WebFetch200 全文逐字；一手2 Chen Xing《Why TBATS?》WebFetch200 全文逐字（BATS vs TBATS/seed 52→10/AIC/R 实测）。交叉 docs.rs scirs2-series + 巴黎萨克雷 NY Taxis 报告。全库 0 专节（ETS reference 仅一句提及）、豆包自留地 0 落地。

## r896C · 灰色预测 GM(1,1)：小样本贫信息下用累加生成把随机序列「白化」成微分方程（PDI · 2026-12-05 实拉，≥2 独立域一手交叉，3 独点；全文见 `references/r896C_灰色预测GM11.md`）
**独点1** 灰色系统=部分信息已知部分未知，邓聚龙 1982 提出，研究对象是「小样本、贫信息」不确定系统；白/黑/灰按信息明确程度分。GM(m,n) 中 m=累加生成次数、n=变量个数，m=n=1 即单变量一阶 GM(1,1)。**适用数据条件**=原始数据非负、近似指数增长且增长速度不很快；长度 n≥4（一组文献给下界）。核心机制=通过灰色序列生成把随机数据列变有规律序列，在时间轴建连续微分方程、微分拟合完成「白化」。与 §r803C ETS（状态空间可自动选模给区间）、§r820C ARIMA（自相关结构）、§r830C Holt-Winters（单季）分工，本条管「少数据+弱规律」这一适用域，不与其并用同一序列。
**独点2** 完整建模链（逐字公式，多域交叉一致）：①1-AGO 累加生成 `x⁽¹⁾(k)=Σᵢ₌₁ᵏ x⁽⁰⁾(i)`，把非负/摆动序列转成非减递增、弱化随机性（累加越多随机性越弱、多次累加多可用指数曲线逼近）；②白化方程 `dx⁽¹⁾/dt + a x⁽¹⁾ = u`，灰微分方程 `x⁽⁰⁾(k)+a z⁽¹⁾(k)=u`，背景值 `z⁽¹⁾(k)=½[x⁽¹⁾(k)+x⁽¹⁾(k−1)]`（相邻均值）；③最小二乘估 `[a,u]ᵀ=(AᵀA)⁻¹AᵀB`，A 列为 `−z⁽¹⁾(k)` 与 1、B 为 `x⁽⁰⁾(2..n)`；④时间响应 `x̂⁽¹⁾(k+1)=[x⁽⁰⁾(1)−u/a]e^(−ak)+u/a`；⑤IAGO 累减还原 `x̂⁽⁰⁾(k+1)=x̂⁽¹⁾(k+1)−x̂⁽¹⁾(k)=[x⁽⁰⁾(1)−u/a](1−e^a)e^(−ak)`。a=发展灰数、u=内生控制灰数。
**独点3** 检验与边界：残差检验 `φ(i)=[x⁽⁰⁾(i)−x̂⁽⁰⁾(i)]/x⁽⁰⁾(i)×100%`，另有后验差检验（方差比 C + 小误差概率 P 定精度等级，灰色预测通用）；改进方向=原始数据序列变换、背景值系数优化、初值修正、首项进入 FGM(1,1)（更充分提取原始序列信息）、GM(1,1)-马尔可夫组合（残差状态转移修正）。局限=只适合近似指数/单调趋势，波动/无规律序列预测差，纯数学外推无区间与不确定性量化——与 conformal/PINBALL 分位评分互补而非替代。报四件=数据是否满足非负近指数/序列长度/背景值与 a·u/残差与后验差等级。
**来源与判非**：一手1 MDPI Information《Forecasting Electricity Consumption Using an Improved Grey Prediction Model》DOI 10.3390/INFO9080204（搜索结果全文逐字：GM(1,1) 完整建模程序/1-AGO/白化方程/背景值/最小二乘/时间响应/还原式/FGM 改进方向；MDPI 直链变体 404 如实登记）；一手2 武汉大学《加权灰色预测模型及其计算实现》PDF（搜索结果全文逐字：GM(1,1) 白化方程 dx/dt+ax=u、最小二乘 (AᵀA)⁻¹AᵀB、背景值 z=½(x_k+x_{k−1})、时间响应式）；交叉科普中国《灰色预测控制》WebFetch200 全文逐字（灰系统定义/邓聚龙1982/GM(m,n)/AGO/IAGO/适用数据条件）+ 鲁东大学学报 GM(1,1)-马尔可夫 PDF。全库 0 专节；豆包自留地 WB 0 落地。

## r003 下沉条目（原文已下沉 references/knowledge-base.md §r003）

### r1246C · Informer / ProbSparse Attention：不是「所有 query 都看所有 key」，按查询稀疏性挑重要对把 LSTF 从 O(L²) 压到 O(L log L)（PDI · 2026-12-11 实拉，≥2 独立域一手交叉，3 独点；全文见 `references/r1246C_Informer概率稀疏注意力.md`）

- **三大特征与 LSTF 问题定义**（AAAI 2021 官方 PDF 摘要逐字，周号益等，AAAI最佳论文）：LSTF 要 `capture precise long-range dependency coupling between output and input efficiently`，Transformer 直接用于 LSTF 有三障碍 `quadratic time complexity, high memory usage, and inherent limitation of the encoder-decoder architecture`；Informer 三特征逐字 ① `ProbSparse self-attention ... achieves O(L log L) in time complexity and memory usage, and has comparable performance on sequences' dependency alignment` ② `self-attention distilling highlights dominating attention by halving cascading layer input` ③ `generative style decoder ... predicts the long time-series sequences at one forward operation rather than a step-by-step way`。`Extensive experiments on four large-scale datasets demonstrate that Informer significantly outperforms existing methods`。→ 判据：**LSTF 的瓶颈是「长程依赖 + 效率」双约束**，只堆更深的注意力不看复杂度与解码方式不算解决。
- **ProbSparse 的判据与两个配套机制**（北航官方新闻 + 百度百科 + HyperAI 中文逐字交叉）：ProbSparse 用 `非启发式` 方式对自注意力做 `长尾显著性分析`，摘取长序列中重要的前后相关性对，按采样方案把复杂度降到对数线性；蒸馏把级联层输入减半以突出主导注意力、让堆叠更深且能吃超长输入；生成式解码一次前向输出整段而非逐步（step-by-step）解码，大幅提推理速度。→ 判据：**「稀疏」不是随机丢 token，而是按 query 的显著性挑对**；与「只取 top-k 周期」的 TimesNet（§r1221C）分工=那是 FFT 找周期折 2D，本条是注意力矩阵本身稀疏化。

## r1250C · VAR 向量自回归：无约束对称系统，定阶-稳定-因果-脉冲四关（PDI · 2026-12-11 实拉，≥4 独立域一手交叉，3 独点；全文见 `references/r1250C_VAR向量自回归.md`）

- **★VAR=每个内生变量对全部变量滞后项回归，不预设谁因谁果**：百度百科逐字「估计联合内生变量的动态关系，而不带有任何事先约束条件」「每一个内生变量作为系统中所有内生变量的滞后值的函数」（Sims 1980 引入）；MetricGate 公式 `y_t=c+A_1 y_{t−1}+⋯+A_p y_{t−p}+ε_t`，`每条方程式皆以 OLS 估计；在所有序列为定态且 ε_t 无序列相关的假设下 OLS 具有一致性与效率`；SPSSAI「互为解释、互为被解释，不预先指定谁是自变量谁是因变量」，k 变量 p 阶每方程估 `k×p+1` 参数。→ 判据：**VAR 是「无事先约束的对称系统」**，与单变量 AR、各方程解释变量不同的 SUR 是不同结构。
- **★建模六步：平稳(ADF/KPSS)→定阶(AIC/BIC/HQ/FPE 最小)→VAR()→稳定(特征值单位圆内)→残差(Portmanteau/Ljung-Box)→Granger/IRF/FEVD**：MetricGate 逐字六步 + numberanalytics `AIC=−2log L+2k`/`BIC=−2log L+k log T`；论文实证五准则二阶星号最多取 2 阶。样本量逐字「T≥50 且 T≥10×(k×p+1)」「行序即时序——把演示数据打乱重跑，显著滞后系数从 4 个变成 0 个，Granger 方向一条不剩」。→ 判据：**定阶有准则不拍脑袋；行序就是时序是第一道门**；非平稳同阶单整直接上水平 VAR＝伪回归（先协整，见 §r832C）。
- **★稳定性是全部动态解读的开关；Granger 是预测改善不是哲学因果**：SPSSAI「AR 特征根表是这一切的开关：所有根的模都大于 1 模型才稳定，不稳定时脉冲响应与方差分解发散、不具解释力」（AR 根=伴随矩阵特征值倒数，模>1 与特征值模<1 等价，口径不可混用）；百度百科「稳定的充分必要条件是所有特征值在单位圆以内」。三类衍生产出逐字「系数表通常不是重点——变量高度相关单个滞后系数难解释；逐方程 R² 回答解释多少、Granger 因果（含 BH-FDR 校正）回答谁能预测谁、FEVD 回答谁对谁波动贡献多大、IRF 看冲击传导路径与持续期」。→ 判据：**先翻 AR 根表确认稳定再看动态结果**；Granger「X 滞后显著改善仅凭 Y 历史的 Y 预测」≠真因果，多重检验须 BH-FDR。与 §r817C CausalImpact（单干预反事实）分工；SVAR/BVAR 是识别约束与参数过多扩展。
- 来源：百度百科 + MetricGate 中文 + Number Analytics + SPSSAI + ResearchGate 论文定阶表，均 2026-12-11；PDF 直链本地回退禁用如实登记。description 996/1024 近上限按 r1220/r1248 先例原样保留未加触发词。

## r1273C · INGARCH 整数值 GARCH：计数序列的条件均值自回归（PDI · 2026-12-12 实拉，3 独立域一手交叉，3 独点；全文见 `references/r1273C_INGARCH计数值GARCH.md`）
- 全文与逐串引文见 `references/r1273C_INGARCH计数值GARCH.md`（r1273C 由 WorkBuddy 落地，本节为 KB 同步补齐）。

## r1277C · Autoformer 自相关序列分解：分解从预处理变内部块，序列级自相关代替点积注意力（PDI · 2026-12-12 实拉，4 独立域一手交叉，3 独点；全文见 `references/r1277C_Autoformer自相关序列分解.md`）
- 条目同步：正文小节见 SKILL.md，全文见同目录 references，本条按 r1277 批 WorkBuddy 落地补录。

## r1281C · TiDE 时间序列密集编码器：无注意力的 MLP 编解码，协变量走高速公路直连、全局线性残差把 DLinear 收为特例（PDI · 2026-12-13 实拉，4 独立域一手交叉，3 独点；全文见 `references/r1281C_TiDE时间序列密集编码器.md`）

- **★通道独立 + 纯 MLP 无注意力/循环/卷积，线性扩展**：原文 `embarrassingly simple without any self-attention, recurrent or convolutional mechanism ... enjoys a linear computational scaling in terms of the context and horizon lengths`；残差块=单隐藏层 MLP+ReLU+线性跳跃（稳梯度）+dropout+层归一化；`TiDE采用通道独立的方法 ... 在整个数据集中共享权重`。→ 判据：**不是「又一个 Transformer 变体」**；与 r1223C DLinear（分解+两层线性基线）、r1242C TimeMixer（多尺度混合）、r1277C Autoformer（自相关序列连接）分工=本条走「无注意力+可处理协变量与非线性」路线。
- **★特征投影→密集编解码→时间解码器「高速公路」（最易误判处）**：动态协变量 `x~_t=ResidualBlock(x_t)` 维度 r→r̃（temporalWidth）使 (L+H) 步拼接可算；密集编码器拼过去 `y_1:L`+投影协变量 `x~_1:L+H`+静态属性 a→展平过残差块出编码 e⁽ⁱ⁾；密集解码器出 H×p 重塑 D⁽ⁱ⁾∈R^{p×H}；时间解码器**每个未来步把 d_t⁽ⁱ⁾ 与 x~_{L+t}⁽ⁱ⁾ 拼接**再过一个残差块出预测——原文 `这种"高速公路"连接确保协变量对预测的直接影响`。→ 判据：**协变量不是一次性拼进编码就完**，未来协变量在解码每步直连；消融显示有时间解码器才捕得住事件尖峰。
- **★全局线性残差 + 实证口径**：回看窗 `y_1:L` 直接线性映射到预测长度加到最终预测，`确保纯线性模型（类似于 DLinear）仍然是 TiDE 的特例，允许模型在复杂的非线性提供无益处时默认采用更简单的线性映射`；实证交通 720 步 MSE 比 PatchTST 低 10.6%、比最佳 Transformer 推理快 5–10×/训练快 >10×、L≥1440 时 PatchTST GPU 内存耗尽而 TiDE 线性扩展、M5 全协变量 WRMSSE 比 DeepAR 高最多 20%；理论=LDS 设计矩阵最大奇异值远离 1 时线性对应物近最优误差率。→ 判据：**快是相对当时最佳 Transformer 的论文口径**，不写成普适常数；来源 arXiv:2304.08424 v5 PDF+alphaXiv 中英全文+Google Scholar，4 独立域逐字。
- **提升层**：工具（长上下文轻量预测 backbone）/ 工作流（协变量丰富时优先）/ 可复用 Skill（线性基线→非线性升级判据）。触发词：TiDE、Time-series Dense Encoder、通道独立、残差块、时间解码器、全局线性残差、协变量高速公路。

## r1321C
- **★正样本对=Contextual Consistency，不是 subseries/temporal/transformation**：腾讯云逐字指出三类旧构造在 level shifts、anomalies 下「显然不具有正样本对具有相似性的性质」；TS2Vec 核心「两个不同增强视图的时间序列，在相同时间步的表示距离更接近」，两法=① Timestamp Masking（FC 映射每步成向量后随机 mask 再 CNN 抽表示）② Random Cropping（取有公共部分的两个子序列互为正样本）。→ 判据：**正样本对齐的是「同一时间戳」，不是「长得像的两段」**；这是突变/异常下仍有效的根因。与 Informer(r1246C)/Autoformer(r1277C)/TiDE(r1281C) 分工=那些是预测 backbone，本条是自监督表示层。
- **★层次对比=逐点表示 + maxpool 逐级变粗 + 每层双 loss**：空洞卷积（Dilated CNN）出等长特征，按 2 的幂分组组内取 max（窗口 2）重复到长度 1，每层算 NT-Xent；两类 loss=Temporal Contrastive Loss（同时间步近/异时间步远）+ Instance-wise Contrastive Loss（batch 内随机负采样）。→ 判据：**不是只出整序列一个 embedding**；逐点/子窗口/实例三粒度同一编码器给出，任意子序列表示=对应时间戳表示简单聚合。
- **★下游三用法与实证边界**：分类=maxpool 取 instance 表示+SVM；预测=末时间步表示+FC 映射未来；异常检测=对末点 mask 前后表示算距离超阈值判异常（非重建误差）。Bohrium 摘要逐字 `125 个 UCR 数据集和 29 个 UEA 数据集上实现了比现有无监督时间序列表示 sota 的显著改进`。**arXiv 号纠偏=2106.10466**（早期候选记 2010.12806 系误记作废，避免重演 Decision Diffuser 论文号误判）。→ 判据：**先问下游要实例级还是逐点级表示**；表示层不替代预测 backbone 的不确定性校准。
- **提升层**：工作流（下游任务选表示粒度）/ 可复用 Skill（时序表示学习正样本构造检查单）。触发词：TS2Vec、Contextual Consistency、Timestamp Masking、Random Cropping、层次对比、dilated CNN、通用时序表示。来源=Bohrium 摘要+腾讯云北大微软 AAAI2022+CSDN devpress+GitHub ts2vec_pp，4 独立域均 2026-12-14。

## r1325C · Crossformer：显式跨维度依赖，把多变量时序嵌入成 2D 数组（PDI · 2026-12-14 实拉，OpenReview 官方 PDF + 腾讯云 DSW/TSA/HED 全文 + 高校学术报告多独立域一手交叉，3 独点；全文见 `references/r1325C_Crossformer跨维度依赖.md`）

- **★根因=既有 Transformer 只看跨时间、漏掉跨维度依赖**：原论文摘要逐字「existing Transformer-based models mainly focus on modeling the temporal dependency (cross-time dependency) yet often omit the dependency among different variables (cross-dimension dependency), which is critical for MTS forecasting」。做法=DSW（Dimension-Segment-Wise）把每个维度的邻近点切成 segment 嵌入成 2D 向量数组（两轴分别是时间与维度），而非把同一时间步所有维度点嵌成一个向量。→ 判据：**变量间相关性是显式建模而非靠 embedding 隐式带出**；与 §r1219L iTransformer（变量成 token）/§r904C PatchTST（通道独立）分工=那些或换 token 轴或彻底通道独立，Crossformer 明确利用跨维度交互。
- **★TSA 两阶段+router 是关键**：跨时间阶段对所有维度共用 MSA，复杂度 O(DL²)；跨维度阶段不直接对 D 个维度做 MSA（那是 O(D²)，D 大时爆炸），而是**为每个时间步设一个固定且远小于 D 的可学习 router 向量作 Q** 从所有维度（作 K/V）收集信息，再以维度向量作 Q、聚合信息作 K/V 分发，构建 D 维全连接。→ 判据：**router 是把 O(D²) 降下来的核心**，不是普通 attention；报 Crossformer 必须说清两阶段顺序（先跨时间后跨维度）与 router 降复杂度。
- **★HED 分层+实证边界**：分层编码器解码器（3 层 encoder，上层向量覆盖更长时-range 形成更粗尺度），decoder 在每个尺度各出一预测再相加做最终预测（尺度间求和融合）；六真实数据集 58 案例中 36 个第一、51 个第二（原论文口径）。→ 判据：**尺度是分层融合不是单一尺度**；与 §r1242C TimeMixer（分解后季节 bottom-up/趋势 top-down 双向混）/§r1277C Autoformer（自相关序列分解）分工=那些走分解，Crossformer 走 DSW 分块+跨维度 router+HED 分层。PDF 直链本地回退禁用如实登记（用 WebSearch 返回 OpenReview PDF 正文逐字）。
- **提升层**：工作流（多变量预测是否需显式跨维度依赖）/ 可复用 Skill（MTS 模型选型：通道独立 vs 跨维度交互判据）。触发词：Crossformer、DSW、Dimension-Segment-Wise、TSA、Two-Stage Attention、router、HED、跨维度依赖、ICLR2023。来源=OpenReview 官方 PDF+腾讯云开发者 DSW/TSA/HED 全文+贵州大学学术报告+GitCode，4 独立域均 2026-12-14。

## r1351C · TCN 时序卷积预测：因果卷积+膨胀卷积给可算感受野，残差块堆叠替代循环（PDI · 2026-12-15 实拉，≥4 独立域一手交叉，3 独点；全文见 `references/r1351C_TCN时序卷积预测.md`）
- **★独点1 因果+膨胀=可计算感受野**：TCN=因果卷积（t 时刻只看 ≤t，无未来泄漏）+膨胀卷积（dilation d 使感受野随层指数增长）+残差块（两膨胀卷积+归一+激活+跳跃），输入输出等长。判据：**感受野=1+2·(2^k−1)（k 残差块、d=2^{0..k-1}、kernel=2）是可算设计变量**，须按回看窗 L 反推 k，不能堆层看效果；与 RNN 分工=非自回归、并行可算、梯度路径固定。
- **★独点2 无隐藏状态≠无记忆**：Bai 等（arXiv:1803.01271，ICML2018）序列建模任务 TCN 普遍优于 LSTM/GRU，前提是调好感受野与正则（dropout/weight norm）；记忆来自膨胀卷积覆盖的历史窗口，超出感受野的信息结构性丢失。判据：**长序列先算感受野够不够，再谈用不用**，不是又一个无条件替代 RNN 的万能 backbone。
- **★独点3 与已有技能分工**：与 r1246C Informer/r904C PatchTST（注意力路线）、r1223C DLinear（分解+线性）、r1242C TimeMixer（多尺度混合）分工=TCN 走**卷积归纳偏置+显式感受野**路线。提升层=工作流（回看窗长先算感受野）/可复用 Skill（时序 backbone 选型）。触发词：TCN、Temporal Convolutional Network、因果卷积、膨胀卷积、dilation、感受野、residual block、chomp。来源=Bai 等 arXiv:1803.01271+官方代码+权威解读 ≥4 域逐字，2026-12-15。

## r1355C · DCRNN 扩散卷积时空图预测：路网当有向图做扩散、图游走抓空间+循环抓时间（PDI · 2026-12-15 实拉，arXiv 官方 abs + alphaxiv v3 + Scholar + ima meta 多独立域交叉，3 独点；全文见 `references/r1355C_DCRNN扩散卷积时空图预测.md`）

- **★独点1 定位**：摘要逐字三挑战=路网复杂空间依赖+路况非线性时间动态+长期预测难；DCRNN 逐字 `model the traffic flow as a diffusion process on a directed graph ... incorporates both spatial and temporal dependency`。空间=图上**双向随机游走**、时间=带 scheduled sampling 的 encoder-decoder。判据：时空**联合**建模，非纯时序 backbone 也非图卷积硬塞 RNN。
- **★独点2 扩散卷积+双向**：空间算子是有向图上双向随机游走扩散（上游→下游且下游→上游），嵌入 GRU 成 DCGRU 层。消融 `DCRNN-NoConv` 大降、`DCRNN-UniConv` 差于双向→证明双向空间建模是关键。判据：报 DCRNN 必点"有向图+双向扩散"，不能只说用了图卷积。
- **★独点3 排程采样+实证**：scheduled sampling 治 seq2seq 曝光偏差——训练按概率喂真值或自身预测、概率随训练从真值转向自预测→对推理期自身误差更鲁棒、改善长期预测。METR-LA/PEMS-BAY 上比当时 SOTA 提升 **12–15%**（长时程更显著），ICLR2018，arXiv:1707.01926。判据：12–15% 带数据集与"相对当时 SOTA"口径。
- **分工**：vs §r1351C TCN（纯时间无空间图）/§r1325C Crossformer（学出来的 attention 跨维度）/§r1277C Autoformer（自相关分解）异命题。触发词：DCRNN、1707.01926、bidirectional random walk、DCGRU、scheduled sampling、METR-LA。来源=arXiv:1707.01926 v3 abs WebFetch200+alphaxiv+Scholar+ima meta 多域逐字，2026-12-15。

## r1357C · FEDformer 频域增强分解预测（全文见 `references/r1357C_FEDformer频域分解预测.md`）
- 一句话：point-wise 预测丢全局视图，用分解捕轮廓 + 频域稀疏捕细节；三条独点与来源见该明细文件。

## r1357C · FEDformer 频域增强分解 Transformer：point-wise 预测丢全局视图，用分解捕轮廓+频域稀疏捕细节（PDI · 2026-12-15 实拉，arXiv:2201.12740 PDF + 阿里云开发者 + 达摩院 CSDN + 腾讯云 ICML2022 汇总 4 独立域逐字，3 独点；全文见 `references/r1357C_FEDformer频域分解预测.md`）
- **★独点1 双动机**：①vanilla Transformer **point-wise 独立预测每一步**→留不住序列整体属性/分布（原文 ETTm1 上预测分布与真值不同）；②O(L²) 计算贵。FEDformer=季节趋势分解（捕全局轮廓）+频域增强 Transformer（捕细节结构），复杂度对序列长度**线性**。判据：不是"又一个注意力变体"，是分解+频域稀疏两件事叠加。
- **★独点2 FEB/FEA 五步 + MOE Decomp**：Frequency Enhanced Block/Attention 同流程=频域投影→采样→学习→频域补全→投影回时域；利用多数时序在傅里叶基上**稀疏表示**（保留极少频点即恢复大部分信息）。反复分解 MOE Decomp：编码器每层弃 trend 传 seasonal，解码器 seasonal 经 FEA 做编解码频域关联、trend 逐层累加回还原。傅里叶基全局/小波基局部，小波版复杂数据集更优但更慢。判据：频域采样是核心非普通 attention；报 FEDformer 必点"分解+频域"两支。
- **★独点3 实证/边界**：ICML 2022（PMLR 162），6 基准多变量误差降 14.8%/单变量 22.6%（论文口径）；内存与运行时间比 Informer/Autoformer 更多；作者明说**无法理论证明**频域网络表征更强，是实证发现。判据：14.8%/22.6% 必须带"6 基准、相对当时 SOTA"口径，不写成普适。
- **分工**：vs §r1277C Autoformer（自相关分解，同走分解但连接是时域周期 Roll）/§r1242C TimeMixer（多尺度双向混）/§r1325C Crossformer（跨维度 router）/§r1351C TCN（卷积归纳偏置）异命题。触发词：FEDformer、2201.12740、frequency enhanced、Fourier、wavelet、MOE Decomp、FEB、FEA、sparse representation、ICML2022。来源=arXiv:2201.12740 PDF 摘要/引言逐字+阿里云开发者社区+达摩院 CSDN 论文笔记+腾讯云 ICML2022 汇总 4 独立域逐字，2026-12-15。
（下沉自 SKILL.md，2026-12-19 r1451B，原因：正文达 500 行预算）

## §r1378L · LSTNet 长短期时序预测（PDI · 2026-12-16 实拉，≥2 独立域一手，3 独点；全文见 `references/r1378L_LSTNet长短期预测.md`）

- **独点1 · ** LSTNet=CNN（无池化，抓短期局部依赖与变量间关系）+RNN（抓长期趋势）+Skip-RNN（按周期 p 跳步抓更长周期依赖，p=24 用于小时级电力/交通，非季节需调）+Temporal Attention（周期动态时替代固定 p，对输入窗口隐态学加权组合）。
- **独点2 · ** ★AR 线性分量解决尺度不敏感：CNN/RNN 非线性使输出尺度不随输入尺度变，而真实序列尺度常非周期变化致精度下降；仿 highway 把最终预测拆『线性 AR 部分 h_t,i^L=Σ W_k^ar y_{t−k,i}+b（所有维共享参数）』+『非线性循环部分』相加，让输出响应输入尺度变化。
- **独点3 · ** 应用验证：与 VMD 分解组合（VMD-LSTNet）处理长期短期混合信息，水质溶解氧 MAE 0.0931/准确率 95%、户用光伏预测，均优于 BPNN/SVR/TCN/GRU/LSTM-AT；局限=p 需预设或调、非季节序列 Skip-RNN 不利由 attention 缓解。与 §r1351C TCN/§r1355C DCRNN 分工——那些是纯卷积/图卷积，本条是卷积+循环+AR 混合加周期跳。

> 来源：arXiv:1703.07015v3《Modeling Long- and Short-Term Temporal Patterns with Deep Neural Networks》（Lai et al.，2018，2026-12-16） · 《科学技术与工程》VMDLSTNet 水质预测模型（stae.com.cn/jsygc，2026-12-16） · 《双向数据扩充和 LSTNet 的户用光伏发电预测》castjournals.cast.org.cn（2026-12-16）。判重：标题/定位/refs/module-memory/co-learn 五重锁真空，四态=增（加厚现有）。
（下沉自 SKILL.md，2026-12-19 r1451B，原因：正文达 500 行预算）


## r902C · 小波多分辨率分析预测：把序列拆成近似与细节，各级独立预测再重构（PDI · 2026-12-07 实拉，2 独立域一手交叉，3 独点；全文见 `references/r902C_小波多分辨率预测.md`）
- **★分解机制=逐级高通/低通，末级近似 + 全级细节**：《计算机研究与发展》WDMPM 逐字「每级分解都将上一级得到的近似系数进一步分解为新的近似系数与细节系数，以实现对时序数据更深层次的表征分析」，D(Xᵀ,ψ,m)={X^(m)_A, X^(m)_D, X^(m−1)_D, …, X^(1)_D}；关键取舍「仅保留最终级 m 的近似系数序列，所有级别的细节系数序列均被保留用于后续建模」——低级近似是高级近似的冗余中间态。每条系数序列走**独立分支**，「共有 m 个细节系数序列和 1 个近似系数序列，共构建 m+1 个多元系数序列分支」；重构「采用与分解阶段相同的母小波基函数 ψ，通过逆离散小波变换将上述多尺度预测系数融合，生成统一长度的重构序列」，末了实例反归一化恢复原尺度，形成分解→预测→重构闭环。
- **★为什么要分解=时频紧支撑 vs 傅里叶全局压缩**：海南大学 UniWave（IEEE TII）官方逐字「传统的频域分析方法（如傅里叶变换）虽能提取周期性信息，却会丢失关键的时序定位信息，难以适应非平稳的工业动态」「小波变换在时域和频域均具有紧支撑特性，能够在保留频率信息的同时精确定位时序位置，从而有效适应工业流数据中频漂、突变等非平稳行为」；WDMPM 中文侧「将趋势与细节显式解耦，从而克服了 CNN 建模尺度固定以及 Transformer 类方法对多尺度结构隐式学习的局限」「解决了频域方法因全局压缩导致局部细节分辨率下降的问题」。分解前做逐样本可逆实例归一化（UniWave 的 RevIN）缓解分布偏移，各尺度分量滑窗切 Patch 聚焦短时波动/骤升等局部事件（Wavelet Patch），避免局部信息在全局聚合中被稀释。
- **★边界与常见错法**：WDMPM 贡献逐字批评「现有基于小波变换时序预测方法将小波系数简单拼接或仅保留近似分量的做法」——只留近似或拼接各系数丢掉尺度解耦意义，必须完整保留各级细节并分别处理、用可学习融合强调最有信息量的时频尺度。分解级数 m 与母小波 ψ 是必报超参（WDMPM 原文仅以符号给出、未在参数设置节披露具体取值，如实登记；WT 滤波器设计取决于所选小波基）。报四件=分解级数 m 与小波基 ψ/近似与细节的保留策略/各分支模型与融合方式/是否用同一 ψ 逆变换重构并反归一化。不防什么=不给有限样本覆盖保证（§r794C conformal）、不替趋势（§r898C）、变点（§r808C/§r851A）与临界慢化（§r889C）判定、频域全局压缩仍损局部。
- 判非：TFT 节（r838C）判重逐字对 `N-BEATS`/`Informer`/`Autoformer` 0 命中，小波此前仅在 r889C 作去趋势配套词出现、PDI 本体无专节；与 §r892C STL（加法分解工具、非预测）、§r894C TBATS（傅里叶谐波季节）、§r838C TFT（隐式学多尺度）、§r820C ARIMA（同频自相关）分工。豆包自留地 WB 0 落地。
- 来源：《计算机研究与发展》《基于小波分解与多尺度分块混合的多元时序预测》（WDMPM，crad.ict.ac.cn 官方页）WebFetch 200 全文逐字（§2.3 小波分解/§2.5 小波重构/摘要/引言/贡献/参数设置）+ 海南大学计算机学院官方新闻《UniWave: A Multi-Scale Wavelet Model for Long-Term Time Series Forecasting》(IEEE TII) WebFetch 200 全文逐字（多尺度分解/时频紧支撑/RevIN/Wavelet Patch/TME/七数据集实证），2026-12-07；IEEE Xplore 原文直链未取如实登记。


## r1242C · TimeMixer：多尺度混合——季节自下而上聚合细节、趋势自上而下借粗尺度引导，各尺度独立出预测再求和（PDI · 2026-12-11 实拉，≥2 独立域一手交叉，3 独点；全文见 `references/r1242C_TimeMixer多尺度混合.md`）

- **★多尺度混合视角替代「单一尺度分解/多周期」**：摘要逐字「time series present distinct patterns in different sampling scales. The microscopic and the macroscopic information are reflected in fine and coarse scales respectively, and thereby complex variations can be inherently disentangled」；做法=平均池化下采样成 x₀..x_M（x₀ 最细含微观季节、x_M 最粗含宏观趋势），投射嵌入后堆叠，全 MLP 只有 PDM + FMM 两块。→ 判据：**细尺度看季节、粗尺度看趋势是设计假设不是数据自动给出**；与 §r906C N-BEATS / §r1223C DLinear（都在单尺度做分解+线性）分工，不并存。
- **★PDM 两分量反向混合，方向由「微观/宏观分别聚合」定**：每尺度先移动平均分解（借 Autoformer）得季节 S/趋势 T；季节 fine→coarse 逐字 `S_i^mixed=MLP(S_i, Upsample(S_{i+1}^mixed))`（把细粒度季节细节往上聚），趋势 coarse→fine 逐字 `T_i^mixed=MLP(T_i, Downsample(T_{i−1}^mixed))`（拿粗尺度稳定宏观趋势往下引）。消融逐字：分解后分开混优于不分解直接混，且季节 bottom-up + 趋势 top-down 双向最优、反转方向变差。→ 判据：**分解后按分量走相反方向是消融验证的设计，不是随便拼接**；方向是作者设计理由非独立因果证明。
- **★FMM 每尺度独立预测器求和 + 效率边界口径**：摘要逐字「FMM further ensembles multiple predictors to utilize complementary forecasting capabilities in multiscale observations」——每个尺度一个 predictor 映到未来长度后相加，不是混完特征只出一个预测；消融 PEMS04（in96/out12）去掉 FMM 只用最细尺度 MAE 19.21→21.67。实证=18 个基准子集/15 基线，Weather 长期 MSE 0.240 vs PatchTST 0.265（−9.4%，四种预测长度平均、3 run 统一超参）；效率 ETTh1 长 3072 batch16：0.016s/iter·1411MiB vs PatchTST 0.094s·16119MiB（训练时间与显存，非推理速度）。边界=全面调参后对 PatchTST 优势缩小（headline margin 属统一设置）、参数随输入长度增长不利移动端；SCINet/Pyraformer 也提取多尺度但不在未来预测同时使用。与 §r904C PatchTST / §r1219L iTransformer / §r1221C TimesNet / §r908C Chronos 分工。
- 来源：arXiv:2405.14616《TimeMixer》官方摘要 + alphaXiv 英文全文 WebFetch200 逐字（摘要/PDM 双向公式/FMM 消融/效率表/边界）+ 腾讯云开发者 ICLR2024 论文精读全文（PDM/FMM 结构、下采样、各尺度预测相加）+ CSDN 清华蚂蚁解读（分解后分向混消融、效率近 DLinear）。均 2026-12-11；arXiv 官方 PDF 直链本地回退禁用如实登记，改以 alphaXiv / 腾讯云全文为逐字依据。

## r1455C · Markov 区制转换（Hamilton Regime Switching）：把固定参数改成隐状态驱动的多套参数（PDI · 2026-12-19 实拉，javiermeseguer 概念页+MS-AR 页+halo 两篇+financetoolkit 官方+SCIRP 论文 ≥4 独立域一手，3 独点；全文见 `references/r1455C_Markov区制转换预测.md`）
- **独点1** 隐离散状态 S_t∈{1..K}+转移矩阵 P=[p_ij]+**期望持续期 1/(1−p_jj)**；可切均值/方差/AR 任一子集（Hamilton1989 切均值、McConnell-Perez-Quiros2000 切方差）。报区制必写切哪块+K+转移概率/持续期，只说"捕捉牛熊"不够。
- **独点2** ★Hamilton 滤波给 `Pr(S_t|F_t)`（只用到 t、可交易）、Kim 平滑给 `Pr(S_t|F_T)`（全样本、仅描述）；halo 2400 天真值模拟：滤波择时 Sharpe −0.154→**0.195**、平滑择时虚高 **0.412**=偷看未来。MLE via EM+quasi-Newton，statsmodels 多随机起点治多局部最优。报参数必写滤波/平滑口径+随机起点数+log-lik 收敛值。
- **独点3** 标签可交换须加排序/符号约束；★单区制零下转移概率不可识别（Davies1977/Hansen1992），LR 不服从标准 χ²，不能普通报 p 值。vs CUSUM（一次性变点）/GARCH（连续波动率）/粒子滤波（通用状态空间）分工：MSM 是可反复进出的循环离散区制。判重五重锁真空，四态=增。触发词：Markov switching、区制转换、Hamilton filter、Kim smoother、期望持续期、label switching。

## r1451B-3 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。

## r1461C · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。


## r1452C-2 · 标定集被「见过」就把区间注水：90% 名义覆盖率实测掉到 59.1%（PDI · 正文下沉 `references/down_PDI_r1452C-2_标定泄漏.md`）
- **覆盖率靠标定集无偏性换来**：8 个模型-基准设置、48 个微调 checkpoint 上，标定样本在微调时见过 → 名义 90% 覆盖率实测只剩 59.1%（未见标定样本为 90.0%）；只暴露一半标定样本平均 81.1%。
- **注水表现为预测集变窄**：平均预测集 2.28→0.98，8.2% 预测集为空——看起来更「精确」，实际是把不确定性压掉；累计得分可拉回 85.3% 但预测集涨到 2.54，退化幅度随模型/监督/分数/种子变化。
- **判据**：凡给「精确度/区间/置信」类结论，必报标定样本与训练样本是否重叠、重叠比例；同一数据既训又标时覆盖率不能当有效区间，只能写「名义覆盖率 + 已知泄漏方向」。触发词：conformal prediction、标定泄漏、覆盖率 59.1%、预测集为空、名义覆盖率。

## §r1534C · GAMLSS 分布回归预测（PDI · 2026-12-22 实拉；全文 `references/r1534C_GAMLSS分布回归预测.md`）
- Rigby & Stasinopoulos (2005)：y~D(μ,σ,ν,τ)，各参数独立加性预测子 g_k(θ_k)=X_kβ_k+Σs_kj(x_kj)，从 X→E(y) 扩到 X→D(y)；gamlss.dist 100+ 分布含截断/删失/零膨胀/混合，直接产区间预测与异常 z-score/百分位曲线。与 §r1412C 分位数回归、§r864B conformal、§r815C GARCH 分工。
- GAIC=GD+#·df（GD=−2lnL，#=2 AIC/#=log(n) SBC）；连续用归一化分位残差 r_i=Φ⁻¹(F(y_i|θ̂))、离散用随机化分位残差，模型正确时真值恒标准正态；诊断四件=QQ / worm plot wp() / Q.stats(|Z|>1.96) / centiles。R 生态 gamlss / gamboostLSS / bamlss。
- 判据写四件（分布族与四参数链接、GAIC 惩罚因子、分位残差诊断、区间口径）；边界=强分布假设、多参数易过拟合、计算贵、不自带有限样本覆盖。触发词：GAMLSS、distributional regression、μ σ ν τ、GAIC、normalized quantile residuals、worm plot、centile curves。

## §r1536C · 贝叶斯模型平均 BMA（PDI · 2026-12-22，全文 `references/r1536C_贝叶斯模型平均BMA.md`）
- `p(Δ|y)=Σ_k p(Δ|M_k,y)p(M_k|y)`，`p(M_k|y)∝p(y|M_k)p(M_k)`，边际似然积分、两两比 Bayes factor；适当对数评分下优于任一单模型（Madigan & Raftery 1994），混合方差含 between-model 项；与连续收缩（horseshoe/Lasso）正交。
- 2^p 路线：Occam's window / MC³ / 边际似然近似（闭式 / bridge / Chib / Laplace–Metropolis）；先验散布可主导边际似然。
- M-closed 才渐近最优；M-open 下塌缩到 KL 最近候选，替代=pseudo-BMA(+)=PSIS-LOO ELPD + Bayesian bootstrap。台风 012–048h 显著优于等权、060–120h 不显著；ENSO 仅模式差异大时占优。判据写四件（候选集与先验、边际似然或 ELPD 口径、权重与 between-model 方差、M-closed/M-open）。触发词：BMA、posterior model probability、Occam's window、MC³、pseudo-BMA、M-open。

## §r1537C · 贝叶斯在线变点检测 BOCPD（PDI · 2026-12-22，全文 `references/r1537C_贝叶斯在线变点检测BOCPD.md`）
- 因果运行长度后验：增长 `∝P(r_{t−1})·UPM·(1−H(r_{t−1}+1))`、重置 `∝ΣP(r_{t−1})·UPM·H(r_{t−1}+1)`；常数 hazard `H=1/λ`⇒几何间隔、期望长度 λ；Normal-Gamma 共轭→Student-t UPM 单段 O(1)；不剪枝 Θ(t)/步、总计 Θ(n²)，阈值剪枝或 Fearnhead–Liu 重采样控规模。
- 陷阱：固定 hazard 下平稳期 `P(r_t=0)=1/λ` 被钉住→须用 MAP 运行长度骤降（≥2 步）或热图脊线中断；run-length 约定差 1；检测必滞后真实变点；轻尾似然离群点误报→稳健段；原版无误报率/延迟理论保证，R-BOCPD（AISTATS 2020）给非渐近控制。
- 分工与判据：CUSUM（已知前后分布）、PELT（离线）、Markov 区制（§r1455C 循环隐状态）、粒子滤波（§r880C 通用非高斯）各管一档；报 BOCPD 写四件（段模型与先验、hazard 与 λ、MAP 骤降 vs P(r_t=0)>τ 及约定、剪枝与延迟声明）。触发词：BOCPD、run length、hazard、UPM、Normal-Gamma、MAP run length、R-BOCPD、PELT。

## §r1554C · HAR-RV 异质自回归已实现波动率（PDI · 2026-12-23，全文 `references/r1554C_HAR_RV已实现波动率预测.md`）
- 三跨度近似长记忆：Corsi (2009) 用 `RV^(d)`/`RV^(w)`(5日)/`RV^(m)`(22日) 做 OLS `RV_{t+1}=c+β_d RV^(d)+β_w RV^(w)+β_m RV^(m)+ε`（常 log/√），受约束 AR(22) 压成 3 项；异质市场假说下波动率级联近似双曲衰减，无需分数积分，USD/CHF、S&P500 期货、30Y 美债期货优于 AR(1)/AR(3)、近 ARFIMA；预测波动而非收益方向。
- RV 口径与扩展：日内 `RV=Σr²` 须抗微观结构噪声（二次抽样/realized kernels/pre-averaging），日终 `r_t²` 噪声高、OHLC 估计更有效；扩展=跳跃分解 HAR-RV-CJ/J（连续远更持久）、杠杆/半方差 SHAR/LHAR、四次矩 HARQ/CHARQ；1/5/22 为经验默认，系数跨制度漂移需滚动重估，OLS 标准误须换 HAC。
- 判据与分工：与 §r815C GARCH、§r1412C 分位数回归、§r1537C BOCPD、§r1489M BSTS 正交；报 HAR-RV 写四件（RV 口径与抗噪、跨度窗口、变换与扩展项、HAC/样本外评价）。触发词：HAR-RV、heterogeneous autoregressive、realized volatility、Corsi 2009、volatility cascade、HAR-RV-CJ、HARQ、SHAR、bipower variation。

## §r1561C · 信号检测论 SDT（PDI · 2026-12-23 实拉；全文 `r1561C_信号检测论SDT.md`）
- - **★独点1·d′ 与 c 正交分解**：等方差高斯 SN/N 证据重叠→击中 H/漏报 M/误报 F/正确拒斥 CR 四格；`d′=z(H)−z(F)`（0 机遇、1 中等、≥2 强）、`c=−½[z(H)+z(F)]`（<0 宽松、>0 保守）、`lnβ=c·d′`、`c′=c/d′`。★高命中率若以大量误报换来不等于表现好；H=1 或 F=0 时 z 发散须四格 +0.5 对数线性校正；等方差存疑改无参数 A′(0.5–1)/B″(−1–1)。
- - **★独点2·理想观察者判据与 ROC**：给定 d′ 只有一个判准位置最大化奖励，`c_opt` 由先验概率与奖惩结构共同决定（先验偏斜/奖励不对称均使 c_opt 偏离中点）；ROC 同 d′ 上 β 变化只是沿曲线移动，AUC 汇总全部判准辨别力。→ 阈值不能只按命中率定，须先写清先验与漏报/误报代价。最易误判处=分布偏移伪装成判准偏移（命中与误报同向变化时可能分布本身漂移）。
- - **★独点3·分工与报告四件**：与 §r766C 事件级预警评估（持续区间评分）分工——本条管单点二元判定的敏感度/判准分离；与 §r790C pinball/§r706B Brier（概率校准）分工；与 §r808C CUSUM/§r1538A SPC 互补（那些产连续统计量，SDT 设判准并验辨别力）。报告四件=H/F/M/CR 与校正、d′/c(或 A′/B″)与样本量、先验与代价/理想观察者对照、判准跨时段稳定性。判重五重锁「信号检测论/SDT/d′判准」0 专节，四态=增，豆包自留地 0 落地。触发词：signal detection theory、SDT、d-prime、criterion c、beta、A'、B''、ROC、ideal observer、response bias。

## §r766C · 事件型预警评测（PDI · 2026-11-19 实拉；正文 r1563 预算下沉，原文逐字保留于此，零丢失）

## 十八、事件型预警评测：异常是区间不是点，point-adjustment 能让随机探测器拿高分（r766C · 2026-11-19 实拉，≥2 独立域交叉）

> 与 §十三（题面可结算性）/ §十七（回测防过拟合）分工：那两节判「题能不能结算、模型是不是选出来的」；本节判**预警/异常检测器本身怎么评分**——异常是持续区间，逐点 P/R 与 point-adjustment 都测错对象。VOI/EVPI 已在 `meta/di-decision-tradeoff` §八/§十五落地本体（四把尺、门槛阶梯），本轮按去重铁律**不在 PDI 重述**，只处理预警评分。

### 18.1（r766C-1）逐点 P/R 测错对象：真实异常是区间，一次告警运营上就够
- praveentn 一手逐字：「Real anomalies are intervals, not instants: an outage lasts twenty minutes, a degradation lasts an afternoon」；逐点 P/R 双向失真——「A detector that flags one point inside a long anomaly has detected it operationally and scores near zero on recall. A detector that flags a long window overlapping a short anomaly scores well on recall for a mostly wrong alert」。运营问题是事件级三问：每个异常事件是否检出、延迟多少、发了多少对应不到事件的告警。
- **判据**：异常/预警场景禁直接用逐 timestamp 的 accuracy/F1 当结论；accuracy 在异常占比不足 1% 时无意义，F1 被多数类主导。改报事件级三栏（检出率/延迟/单位时间误报），与 PR 曲线 + 告警预算联读。

### 18.2（r766C-2）point-adjustment 是虚高机器：随机告警器也能拿高分
- 逐字定义与危害：point-adjustment = 「if any point within a ground-truth anomaly window is flagged, mark the entire window as correctly detected, then compute per-point metrics」；「a detector emitting random alerts at a modest rate will hit at least one point in most long anomaly windows, and each hit is credited with the whole window」；「random or trivially simple detectors achieve high F1 under this protocol on standard benchmarks，故 published comparisons using it do not establish what they appear to」。OpenReview 附录逐字：长异常区间被冗余逐点告警多次奖励（artificial inflation），而且 Best-F1 还要扫阈值取最大——阈值选择偏差叠加。
- 诚实的替代协议（逐字）：**Event F1**——「treats each maximal contiguous anomalous interval as a single event and measures precision/recall over events」，任一预测与该区间重叠即判检出，把事件时长与检测能力解耦；**F1-k-delay**（B-F-5/E-F-5，k=5）——「an anomalous interval is counted as detected only if the first predicted alarm occurs within the first k time steps after the onset」，迟到算 miss；**range-based P/R**——显式给 partial overlap 加权（存在/大小/位置），惩罚碎片化告警，防「firing off thousands of short, random alerts」；另有 affiliation metric（预测与 GT 事件的有向距离）、VUS-PR（volume under surface，抗标注滞后）、PA%K（需检出片段达 K% 才给分）。
- ERD（Early Risk Detection）专用 **ERDE** 把时间直接写进误差：`ERDE_θ(d,k)={c_fp,FP; c_fn,FN; lc_θ(k)·c_tp,TP; 0,TN}`，`lc_θ(k)=1−1/(1+e^(k−θ))`——越晚的真阳性罚得越接近 c_tp；与之并列的 F-latency、lead-time 都是时间感知指标。
- **判据**：读任何预警 F1 先问「哪种协议、k 或 θ 多少、是否 point-adjusted」；point-adjusted 高分不作为 detector 可用的证据。报预警能力固定三栏——事件级检出率 / 检测延迟（onset 后多久首个告警）/ 单位时间误报率；三栏缺一即不可判定系统是否可用。

### 18.3（r766C-3）早期预警五分箱与告警负担：On-time 之外还要看 Early/Late/Missed/False
- ScienceDirect 早期预警框架逐字：以 `TWARNING=timeEVENT−timeWARNING`、预设定 `TMIN`（还能采取有意义行动的最小提前量）与 `TMAX`（有意义预警的最大提前量）把每条告警分五箱——**False**（非事件记录）、**Early**（TWARNING≥TMAX）、**On time**（TMAX>TWARNING≥TMIN）、**Late**、**Missed**；「An ideal warning system will have a distribution with bin On Time=1 while other four bins=0」。两条画像：warning-proportion 时间profile 估「事件发生时给预警的概率」（类似 PPV），warning-per-record profile 估「被预警事件占全部事件比例」（类似 sensitivity）与「被预警非事件比例」（类似 FPR）；**单记录多次告警时后四箱之和>1，正是 warning burden（告警负担）**。
- **判据**：预警系统验收把五分箱画成分布，不压成单一 TP/FP；理想不是「预警越多越好」而是 On-time 箱高、其余箱（尤其 False 与 Late）低；TMIN/TMAX 须按应用场景预先由领域知识定，不能看完结果再选。

### r766C 来源与判非（2026-11-19 实拉，逐字核验）
- `https://nap.nationalacademies.org/read/12568/chapter/7`（《Environmental Decisions in the Face of Uncertainty》，National Academies Press 2013，Box 5-3）— 本轮曾评估但**判非未落地**：VOI/EVPI/EVSI/EVIU 的「四把尺 + 上限 + 零价值条件」已在 `meta/di-decision-tradeoff` §八/§十五完整落地，按去重铁律不在 PDI 重述；本轮只借其「若没有任何结果会改变决策，则信息价值为零」作为 §十三题面可结算性的旁证，不新增 VOI 章节。**第一域（已落他处，判非登记）**。
- `https://praveentn.live/learn/concepts/evaluating-anomaly-detectors`（异常检测器评测专文）— **WebFetch / WebSearch 逐字快照**：逐点 P/R 两种失真、point-adjustment 机制与「random detectors achieve high F1」、事件级三栏（detection rate / detection delay / false alarms per unit time）、range-based P/R、标签不可靠/基准过易/极端不平衡/必须在线四失效面。**第二独立域（方法一手，主证据）**。
- `https://openreview.net/pdf/306465cef622bba5b8ee62a89e1120cb2d46971b.pdf`（TAD benchmark 线性模型评估，OpenReview 附录）— **WebSearch 逐字快照**：Best F1=point-adjustment 阈值扫描、Event F1（Si et al. 2024）定义、F1-k-delay（B-F-5/E-F-5，k=5 onset 窗）逐字。**第三独立域（会议论文附录，与专文交叉）**。
- `https://www.sciencedirect.com/science/article/abs/pii/S2215016119301785`（早期预警指数告警系统性能刻画框架，ScienceDirect）＋ `https://api.emergentmind.com/topics/early-risk-detection-erd`（ERD 指标：ERDE/F-latency/lead-time 公式）＋ `https://www.mathworks.com/help/predmaint/ref/timeseriesanomalymetrics.html`（MathWorks timeSeriesAnomalyMetrics 官方：standard vs point-adjusted、MinAnomalyFraction、DetectionDelay 参数）— **WebFetch / WebSearch 逐字快照**：五分箱与 TMIN/TMAX、warning burden、ERDE 惩罚函数、MATLAB point-adjusted 实现口径。**第四～六域（期刊/主题聚合/工具官方，交叉登记）**。
- **失败与降级如实登记**：ScienceDirect 仅取摘要页逐字，未冒充已读全文；OpenReview 附录 PDF 为逐字快照，正文主结论未逐页核；ERDE 公式取主题聚合站转述，标注二手。VOI 一手 NAP 页抓取成功但**判非不落地**（他技能已覆盖），如实登记本轮改为事件型预警评分。
- **判非**：窄串全库 `SKILL.md` 精确扫描 —— `point-adjustment` / `Event F1` / `事件级检出` / `ERDE` / `k-delay` **本技能 0 命中**；`VOI`/`EVPI` 命中在 `meta/di-decision-tradeoff` §八/§十五（本体已落地，本轮避开）。按 rules/07 四态判「**优＝加厚现有 `meta/pdi-forecasting`**」，补「预警检测器评分」这一正交层，与 §十三题面结算、§十七回测防过拟合分工不重述；本技能与 `engineering/vi-fact-verification` 的谱偏倚（r764B）分工：那节点评「诊断试验准确率」，本节点评「时序预警评分协议」。PDI 模块记忆前 17 条结论不复用。豆包自留地 WB 0 落地。与 r765(OI/EI/SI)/r764(AI/VI/DI)/r763(MI/CI/RI) 九模块结论不复用；A/B 两轮结论亦不复用。
- **未采纳**：affiliation metric 的有向距离公式、VUS 的完整积分实现、PA%K 的具体 K 值标定、MathWorks 全部无监督指标清单 —— 属专项实现与参数标定，不迁移为通用判据。

## r1563C · 滚动原点评估与时间交叉验证：按部署方式重放历史才测得出真误差（PDI · 2026-12-23 实拉，Alan Turing Institute TEA + CRAN greybox + Hyndman 博客 + tidyecology + kamingfung + cloudmash ≥6 独立域一手；全文 `references/r1563C_滚动原点评估与时间交叉验证.md`）
- **★独点1·四组旋钮必须与部署对齐**：Tashman (2000) 把固定起点 `fixed origin` 与滚动起点 `rolling origin` 分开；滚动原点每次前移原点、只用当时可得数据重放，配置四组旋钮＝①原点步长（按生产发报节奏，如每周一发报则每周一原点）、②训练窗口（expanding 递增 vs sliding 定长，漂移时后者适应快但丢历史）、③重校准 recalibration（每原点重训）vs 更新 updating（只喂新观测不改系数）、④holdout 恒定 vs 非恒定（小样本无余量时可用递减视界），另有数据延迟 `gap`（`TimeSeriesSplit(gap=…)`）。逐字："the refit schedule in the evaluation must match the one planned for deployment or the errors do not describe the deployed system"；至少覆盖一个完整季节周期。判据报回测先写四件（原点与跨度、窗口、重训节奏、gap）。
- **★独点2·预处理泄漏只在原点内部重做才防住**：时间切分只防「切分泄漏」；"Scaling, smoothing, decomposition, feature selection or tuning done on the whole series before splitting, or features summarising a period not yet over at the forecast time, still let future information in." Hewamalage et al. 实证某模型仅因全序列拟合分解就胜过随机游走最优预测；整表切特征时若用 `d.index ≤ origin` 而非 `d.target_time ≤ origin` 会把尚未观测的目标当特征，合成周序列上低估误差 14–21%；打乱 5 折在该序列把 8 周 ahead 误差压低 20%，而滚动原点高 10%；全记录平滑在 year 30 原点给 year 31 权重 0.077–0.219、原点之后合计 0.36–0.44，诚实回测应弃用平滑器。滚动原点 MASE/RMSSE 缩放因子可跨全训练集重算（Hyndman：只影响缩放因子不进入预测，不构成预测泄漏）。判据：所有依赖响应的步骤（缩放/平滑/分解/特征选择/调参）必须在原点内重做，并留最后一段 untouched holdout 防「回测上调 50 组选最优」。
- **★独点3·误差相关性与检验边界**：相邻原点共享大部分训练数据、多步视界测试期重叠 ⇒ 误差自相关："an average over hundreds of origins is less precise than the count suggests, and the spread across origins is not a confidence interval"；比较模型须用 Diebold–Mariano 等面向序列相关误差的检验；误差按视界 h 分列画曲线并报 naive / seasonal-naive 基线，跨序列用 MASE 或业务加权；局限＝只测历史条件表现，新资费/换传感器/结构突变无法预见。例外：纯自回归平稳序列且误差无剩余自相关时 Bergmeir et al. 证明普通 k 折有效，短序列可依此提效。与 §r762C 回测防过拟合（purge/embargo/CPCV/PBO）、§r766C 事件型预警评测（区间评分协议）、§r1536C BMA/M-open 分工——本条管**时间序列预测的原点重放设计与泄漏/相关性边界**。报评估写四件（原点与重训节奏、原点内重做预处理与 gap、按视界分列+基线、序列相关检验与覆盖时段）。判重五重锁「滚动原点/rolling origin/时间交叉验证」全库 0 专节，四态＝增，豆包自留地 0 落地。触发词：rolling-origin evaluation、time-series cross-validation、backtest、Tashman 2000、expanding/sliding window、recalibration vs updating、gap、data leakage、Diebold-Mariano、MASE/RMSSE、TimeSeriesSplit、Darts historical_forecasts。

## r1576A · LOESS / LOWESS 局部加权回归：每个预测点只用邻近窗口加权拟合低阶多项式，带宽与权重核决定平滑与非平稳跟踪（PDI · 2026-12-23 实拉，3 独立域一手；全文 `references/r1576A_LOESS.md`）
- 独点1：Cleveland LOWESS/LOESS：对每个目标 x0 取邻域，用 tricube 权重 w(d)=max(0,1−(|d|/h)^3)^3 与距离成反比加权拟合局部线性/二次模型，只取 x0 处拟合值
- 独点2：带宽 h 是核心偏见—方差旋钮：h 小紧跟突变但易过拟合噪声，h 大平滑稳定但滞后于结构变化；稳健迭代（bisquare 降权离群）可防尖峰带偏曲线
- 独点3：与全局回归/STL 的分工：LOESS 是非参数局部平滑、无显式季节分解，边界处外推不可靠（故预测应停在样本内或改配趋势模型）
- 来源标注（2026-12-23）：https://www.jmp.com/support/help/ja/17.2/jmp/kernel-smoother-report.shtml；https://vsp.pnnl.gov/help/vsample/LOWESS_Plot.htm；https://charlescforgy.github.io/time-series-book/loess ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。

## r1589B · 隐马尔可夫模型 HMM：用不可观测离散状态链驱动可观测输出，把「当前处于哪个 regime」变成概率推断（PDI · 2026-12-23 实拉，3 独立域一手；全文 `references/r1589B_隐马尔可夫模型.md`）
- 独点1：HMM 三要素：初始分布 π、转移矩阵 A、发射分布 B；联合概率 P(O,λ)=Π π_{q1} Π A_{q_{t−1}q_t} B_{q_t}(o_t)，三大问题为评估（前向/后向）、解码（Viterbi）、学习（Baum–Welch/EM）
- 独点2：预测含义：按转移矩阵推进隐状态分布再混合发射，给出未来观测的分布而非单点；Viterbi 给最可能状态路径，二者回答不同问题，不可混用
- 独点3：边界：一阶马尔可夫与条件独立发射是强假设，状态数需按领域意义或 BIC 选定；与 r1455C Markov 区制转换的分工是 HMM 管离散隐状态＋发射，区制回归管状态条件均值/方差方程
- 来源标注（2026-12-23）：https://mmlearn.org；https://skychutt.github.io/traditional-machine-learning-course/learn/markov-model；https://blog.gitcode.com/b406e79be62ee3be81a259edc917c5dc.html ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。

## r1602C · 组合预测 Forecast combination：多模型线性加权往往比选出的单一最优模型更稳，等权平均是难被超越的基准（PDI · 2026-12-23 实拉，4 独立域一手；全文 `references/r1602C_组合预测.md`）
- 独点1：Bates & Granger (1969)：两预测线性组合可降低误差方差；一般形式 ŷ=Σ w_i f_i，权重可由等权、逆误差方差（Bates–Granger）、OLS 回归（Granger–Ramanathan）或 BIC/AIC 模型平均给出
- 独点2：M3/M4 等实证显示简单等权平均常胜过复杂加权：估计权重本身引入方差与过拟合，权重须按滚动原点重估并做误差相关性检查
- 独点3：落地判据：组合前先确认成员模型的误差不完全相关且覆盖不同失效模式；组合后按 r1563C 滚动原点重放评估，并与 r1536C BMA 分工——这里管点预测加权，BMA 管模型后验不确定性
- 来源标注（2026-12-23）：https://www.sciencedirect.com/science/article/pii/S0098135424003193；https://www.sciencedirect.com/science/article/pii/S0165011415002389/pdfft?md5=d68ebd9a9e388a2abf7a52435e7d1a31&pid=1-s2.0-S0165011415002389-main.pdf；https://www.sciencedirect.com/science/article/pii/S0016706114001906/pdfft?md5=cd22e53a62db581b679af9466b067a46&pid=1-s2.0-S0016706114001906-main.pdf；https://www.sciencedirect.com/science/article/pii/S037722179800277X ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。

## r1615C-1 · AR 筛分自助：AR(p(n)) 残差重抽样造预测分布，有效性看一/二阶矩依赖（来源：arXiv:1201.6211 / DOI 10.2307/3318584 / 10.1016/S0378-3758(01)00092-1，2026-12-26 r1615-C 实拉）

- **原始机制**：Kreiss, Paparoditis & Politis (Annals of Statistics 39(4)) 选 `p=p(n)≪n` 用 Yule–Walker 拟合 AR(p)，对中心化残差经验分布 i.i.d. 重抽样递归生成 X*；有效性「extends well beyond the realm of linear time series」，但要求统计量渐近分布「must only depend on the first and second order moments」，样本自协方差即便线性过程亦为反例。Bühlmann 1997 Bernoulli / 2002 JSPI 奠基并直指预测。
- **可迁移规则**：① 报四件=AR 阶数准则与 p(n) 上限、残差中心化与重抽样、统计量矩依赖、滚动原点（r1563C）覆盖与宽度验证；② 与 r794C split conformal 分工（渐近有效+显式依赖 vs exchangeability 有限样本边际覆盖）；③ 长记忆/厚尾改 pre-filtered sieve，高维用因子降维 AR-sieve。
- **判重**：PDI SKILL / module-memory / KB / co-learn 中 `bootstrap` / `sieve bootstrap` / `Bühlmann` 全 0；四态=增（加厚现有），豆包自留地 0 落地。触发词：AR-sieve、Yule–Walker、centered residuals、sample autocovariance counterexample。
