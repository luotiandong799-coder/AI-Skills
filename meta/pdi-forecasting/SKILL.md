---
name: pdi-forecasting
description: 预测与概率判断（PDI）：估计事件/量级、配概率。含超预测五步法、费米拆解、Pre-Mortem；只出可结算判断。回测（purge+embargo/CPCV/PBO+DS）；事件预警（point-adjustment虚高F1/事件级检出）；X05/X50/X95/Cooke；预测组合（adaptation/improvement/mAFTER）；MCMC收敛（R-hat/ESS）；ES/VS·DM 检验；pinball分位评分（min=τ分位/coverage gap>5pp）；分位交叉（q90<q80·单调）；split conformal（qhat·set size是信号）；CUSUM变点（累积偏差·k/h双侧·ARL）；Prophet分解预测；GARCH波动率（聚集·α+β<1）；CausalImpact。ARIMA/Box-Jenkins（p/d/q·ACF/PACF·AICc）。MIDAS混频预测。Theta（SES+半斜率漂移）。EVT（GEV/GPD·尾部外推非有限覆盖）。Holt-Winters（level·trend·seasonal·季节m）。协整与VECM（Π=αβ′·Johansen定秩）。DeepAR（全局·自回归LSTM·采样）。GPR（核分解·函数/观测后验·边际似然）。粒子滤波SMC（bootstrap·重采样）。TFT（多视界分位）。卡尔曼KF（线性高斯·五方程）。临界慢化。STL季节分解（LoESS·robust）TBATS（傅里叶谐波·非整数周期）。灰色GM(1,1)（AGO·白化）。ARFIMA（分数差分d·|d|<0.5·ACF拖尾）；小波多分辨率（cA/cD·重构）；PatchTST分块时序Transformer（patch token·通道独立·自监督迁移）；N-BEATS/N-HiTS（双残差MLP·基函数展开·多速率插值）；Chronos（量化token+T5）；TimeMixer多尺度混合预测（平均池化·PDM季节bottom-up趋势top-down·FMM各尺度预测器求和）；Informer概率稀疏注意力ProbSparse(O(LlogL)·蒸馏减半·生成式解码·AAAI2021最佳)TiDE密集编码（MLP编解码·协变量高速公路·全局线性残差含DLinear）Crossformer跨维度依赖（DSW二维嵌入·TSA两阶段router·HED分层融合）
module: PDI
modules: PDI,TI,DI
version: 1.60.0
---
# PDI · 预测与概率判断（Predictive Intelligence）
> 本技能是 Personal AI OS 13 模块中 **PDI（预测智能）** 的唯一载体。TI 想明白因果、DI 在多方案中选择、PDI 负责"给未来事件配一个可结算的概率并持续校准"。
> 方法论实拉自 2026-11-07 WebSearch（真实可核验）：judgmentcallpodcast.com（Tetlock/IARPA ACE、超预测 Brier≈0.14）、duelduck.com（五步框架、基率先行、单因素调整上限 10–15pp）、predictionmarketsindex.com（超预测者 Brier 0.166 vs 普通 0.259）、soul-atlas.github.io/souls/superforecaster（Tetlock 序列/似然比/参考类/Pre-Mortem）、xueqiu.com（费米化/双视角/贝叶斯更新/Brier 闭环）。

## 一、何时用
- 用户要"评估可能性 / 押个概率 / 会不会发生 / 何时发生 / 量级多大"。
- 需要把"云状问题"（战略、市场、项目风险）拆成可结算的判断。
- 情景推演、风险预判、对某结论标注置信度。
- **不适用**：需要执业资质的高风险结论（医疗/法律/重大投资）→ 只做概率整理，交有资质方；纯事实查询；已确定的历史事实。

## 二、超预测五步法（核心流程）

| 步 | 动作 | 要点 |
|---|---|---|
| 1 精化问题 | 改写成可判定的二元/分档问题 + 明确结算来源与日期 | "会不会涨"→"BTC 于 2026-12-31 收盘价是否 > $X（来源 CoinGecko）"。两个陌生人能否对结果达成一致=前提 |
| 2 参考类基率 | 先找最可辩护的参考类，写下 base rate（外部视角） | 问"这类事历史上发生过多频繁"。忽略基率=最有把握地犯错 |
| 3 内部视角微调 | 当前案特异性只作**小额调整**，锚定基率 | 单因素调整上限 **10–15pp**；大幅偏离必须给明确因果机制（非"感觉"） |
| 4 贝叶斯小步更新 | 新证据按**似然比**小幅更新，记录每次修订 | "若为真/若为假，这条新闻概率各多少"；似然比≈1 的新闻再响也无信息 |
| 5 Brier 记分闭环 | 记录每个概率，结算后算 Brier，诊断过度/不足自信 | Brier=概率与结果(1/0)差的平方均值；0 完美、0.25=永远猜 50%、1 全错。超预测者≈0.14–0.17，普通≈0.26 |

## 三、关键技法

- **费米拆解**：大问题拆成若干可独立估的小量，加权合成；每小量各自给概率+依据。
- **范围敏感性**：概率必须随"时间窗/量级"变化——"6 个月内"须低于"5 年内"；不随范围变=在讲叙事不是建模。
- **预测版 Pre-Mortem（Gary Klein）**：假想该预测以意外方式结算，解释"怎么会这样"，暴露中枢估计忽略的尾部路径。
- **0.1–0.9 校准带**：未训练判断天然过度自信（把薄证据当近乎确定）；公开概率先压在 0.1–0.9，只有在具名因果机制支撑时才越界。
- **多源平均 + 适度极端化**：多个独立估计（自拆解/模型/他人/市场）取平均后，向 0/1 方向适度 extremize，回收分歧掩盖的信号。
- **越更新越准的前提**：快、重复、被记分的反馈；无记录时记忆会抹掉失误只留命中。

## 四、硬护栏（实拉共识）

- **绝不编造概率依据**：缺数据/缺基率时明确标"基率未知，仅给区间"，不硬造精确数字。
- **区分「预测」与「决策」**：PDI 只给可结算概率；采不采纳、投多少仓是 DI/EI 的事，PDI 不替用户下注。
- **区分「事实 / 推断 / 猜测」**：基率有来源=事实级；内部视角调整=推断；纯直觉=猜测，必须标注。
- **概率非真理**：是"当前证据下的最佳可校准判断"，随新证据变；Brier 需长期批量评估，不以单次命中/失误论英雄。
- 高利害场景引导用户核实事实、咨询有资质方，不把概率当专业建议。

## 五、与 OS 协作

- 概率结果 → **DI**：把概率喂进决策矩阵/期望值权衡。
- 情景与尾部风险 → **EI**：生成预案与回滚触发条件。
- 预测台账与 Brier → **RI**：复盘时用记分诊断校准度。
- 因果结构（该不该调、调多少）→ 委派 **TI**（`meta/ti-critical-reasoning`）。

## 六、Brier 分解三病灶诊断（BS = 可靠性 − 分辨率 + 不确定性；来源：brierscore.com / inferensys.com，2026-11-07 实拉）

Brier 分数只是一个数，分解才知道**错在哪**，避免修错方向：
| 病灶 | 症状 | 修法 |
|---|---|---|
| **可靠性差**（校准错误） | 说 70% 的事不是约 70% 发生；校准曲线偏离对角线；系统性过/欠自信 | 修概率映射（按桶收缩/拉伸）；从基率出发、有证据才偏离；不混不同类别/周期的校准视图 |
| **分辨率低**（区分度差） | 预测全挤在 0.5 附近——校准好了但没信息量；或大胆但错（sharp 无 resolution） | 只在真有信号的类别下注；建立一致的更新规则让概率随证据移动；监控预测分布别钉死在 0.5 |
| **不确定性高**（题目本身难） | 基率接近 50/50 时 BS 下限高（=0.25） | 不可行动项；跨数据集比较 BS 无意义，用 Brier Skill Score 对基准 |
**周度复盘流水线（brightlearn.ai）**：结构化日志（预测概率/结果0-1/时间戳/问题引用）→ 按桶算三分量 → 可靠性主导→修校准；分辨率主导→改信号；样本小时分解不稳定，勿过度解读。
**诚实边界**：BS 混合了你的行为与数据集难度；miscalibrated 时"更敢押"反而更差——先修可靠性再追分辨率。

## 七、评分规则的选择与「同一个分数不能同时当三把尺」（2026-11-08 r706B 实拉 · 全文下沉 `references/r706B_评分规则选择与校准曲线.md`）

§六 用 Brier 分解诊断病灶，本章管**选哪把尺/这把尺能否证明结论**：严格适当规则才使「报真实信念」最优；BS 同时测 reliability/resolution/uncertainty 三项、单报 BS 不能证明校准改善（须给分解或可靠性图）；log score 对 0/1 极端自信发散而 Brier 有界，高风险题加算。可靠性图分箱自带估计误差、校准器须独立于预测数据。五步落地清单见下沉文件。

## 八、校准指标自身也是一把尺：ECE 的三个结构性缺陷与重校准的连锁代价（2026-11-08 r717B 实拉）

> 与 §七 分工：§七管「评分规则与 Brier 三量分解」，§7.3 管「可靠性图这个估计量自带偏差-方差误差」；本节管 **ECE 作为单一数字的可比性 / 抵消盲点 / 忽略 sharpness**，以及**把概率重新映射之后下游阈值会怎样**。

### 8.1 ★ECE 只测校准，不测 sharpness（信息量）
- mbrenndoerfer 逐字："ECE also only measures calibration, not sharpness. Sharpness is the property that the model's confidence scores are informative: a model that always predicts the marginal class probability (for example, predicting 0.7 confidence for a class with 70% base rate) is perfectly calibrated but useless"；mlmentorship 逐字："Doesn't measure sharpness: a model that predicts 0.5 for everything has ECE = 0 if base rate is 0.5, but is useless."
- ⇒ **「ECE 降到 0」不等于「判断变得有用」**：恒定报基率即可拿到完美校准分。PDI 台账里报校准必须与适当评分规则（Brier / log，见 §7.1–7.2）及分辨率同时报；校准与 sharpness 是两个独立目标，理想是「既准又有区分」。全库 `sharpness` 唯一命中是豆包自留地 KB 的「continuity vs sharpness」（上下文卫生），不同维度；`MCE` / `debiased` 词边界 0 命中。

### 8.2 ★ECE 是分箱协议的函数，且两个盲点会互相掩护
- mbrenndoerfer 逐字："Different researchers use different bin counts (typically between 10 and 20), making it difficult to compare ECE values across papers without knowing the exact evaluation protocol. A model with ECE of 0.03 reported with 15 bins may not be directly comparable to one with ECE of 0.04 reported with 10 bins."；"Equal-width binning can produce misleading ECE estimates if the confidence distribution is imbalanced"；Adaptive binning "complicates comparison across models and implementations"。
- thelion 逐字："ECE has two blind spots. Overconfidence in one bin and underconfidence in another partly cancel. And if almost all predictions fall in the top bin, ECE mostly measures that bin."（实例：ECE 0.031 / 1,200 题 / 990 题挤在 0.9–1.0 箱，低箱每箱仅 handful）；lifeofresearch 预印本补：「等宽箱 plugin 估计量有偏且小样本偏差大」（Roelofs 2022 等质量箱/去偏、Kumar 2019、Nixon 2019「重校准方法排名随校准度量选择而变」、Blasiok 2023「ECE 甚至不是预测器的连续函数」）。
- mlmentorship 变体清单：MCE=最坏箱（安全关键视角）、Adaptive ECE=等频箱、Class-wise ECE、Top-label ECE（多类只用 top-class 概率 ⇒ "ignoring whether the full distribution is well-calibrated"）。
- ⇒ **报 ECE 必须附「箱数 + 分箱策略 + 每箱样本数 + 是否 MCE」四件套**，否则跨轮 / 跨台账的 ECE 数字不可比；单看一个下降的 ECE 不能证明校准改善（可能被抵消、可能只测了顶箱）。与 §7.3 的分层：那条是「校准曲线的估计误差」，本条是「把曲线压成一个数之后丢掉的信息」。

### 8.3 ★重校准不是无损操作：argmax 不变 ≠ 下游决策不变
- thelion 逐字："Temperature does not change which Choice option wins, but it changes every Noul probability and every Score expectation, so every threshold tuned before the fit has to be tuned again."（实例：0.8 的退款路由阈值 + 拟合 T=2.2 → 自动批准份额 "drops by half overnight"，"Nothing was wrong with the fit"）。
- mlmentorship 逐字："Shared positive scaling preserves multiclass argmax, not every probability-threshold action."；Platt 的截距可改变 0.5 处决策、isotonic 的平台可造平局或把分数推过操作阈值、**vector / matrix scaling "can change class ordering and accuracy"**；收口 "Calibration is not generally lossless on accuracy or decision cost."
- 两个连带失效面：① **子群反向** thelion "A single temperature can also help the average and hurt a subgroup. Nimble's fit improved average calibration, while the ECE of its Score questions rose from 0.105 to 0.177"；② **分布漂移** "Laya's English checkpoint scored 0.000 accuracy on Khmer text while reporting 0.952 confidence ... No threshold on confidence can catch that"。
- ⇒ 任何「把历史预测重新映射 / 重校准」的动作，必须连带做：重验所有基于概率阈值的护栏（弃权线、0.1–0.9 带、升级线）→ 分子群报校准 → 声明「仅分布内有效」；否则「我调了校准」不等于「概率可用了」。mlmentorship 四个 common pitfalls（拟评同批、报 ECE 不配可靠性图、假设重缩放必有帮助、把校准与 accuracy 混淆）并入落地清单。
- 判非：§7.3 的 cube_root / 空箱 / 独立校准集、§7.2 的 BS 三量分解、§7.1 严格适当规则均不重复；`vi-fact-verification` L96 只讲「温度缩放用留出集、ECE 与分类质量并列报」，未覆盖阈值失效 / 子群 / 漂移三连。

## r001 下沉条目（原文已下沉 references/knowledge-base.md §r001）

## 十、预测对象形态决定评分规则：从二元事件到分位／区间／全分布／多变量（2026-11-11 r734A 实拉，四独立域交叉）

> 与 §七（Brier 三分解／可靠性图）、§八（ECE 三缺陷／重校准）分工：那两节全在处理**二元事件的点概率**；本节处理**预测对象本身是什么形状**——分位数、区间、完整分布、多变量场景各需要不同的尺，且这些尺是同一族的不同投影，不是彼此独立的指标。
- **r734A-1 ★先声明预测对象，再选评分规则；拿 Brier 评区间预测是范畴错误**：MDPI《Recent Advances in Probabilistic Electricity Price Forecasting》§6.7 逐字给出按形态的尺表——"**Quantile forecasts** should primarily be evaluated using the pinball loss or the CRPS approximated from quantiles"／"**Prediction intervals** should be assessed using both coverage and sharpness information"／"**Full marginal predictive distributions** are naturally evaluated using CRPS"／"**Multivariate scenarios** require multivariate scores, such as the energy score or variogram score"；二元事件才是 "the Brier Score is a natural evaluation metric"。且四把尺并非并列发明：arXiv 2609.37273 EC.2.2 逐字 "The CRPS is therefore the **integral of the so-called Brier scores** for the associated binary probability forecasts at all real-valued thresholds"、"S(P̂,y) = 2∫₀¹ ℓᵤ(y,Q(u))du"（CRPS = 所有分位 pinball loss 的平均）、"The interval score defined here is **the sum of the pinball losses at its two endpoint quantile levels**: Sα([L,U],y)=ℓ_{α/2}(y,L)+ℓ_{1−α/2}(y,U)"；"CRPS aggregates quantile performance across all quantile levels, whereas the interval score samples that same quantile-based scoring idea at only two levels"。判据：① 预测台账先登记「本次输出是事件概率／单点分位／区间／CDF／场景向量」，再登记用哪把尺；② 只评一个分位数（如 P90）的 pinball loss 不能用来宣称「整个分布更好」；③ 给区间或连续量套 Brier/ECE 属于把二元事件的尺误用到别的对象上，与 §8.1「ECE=0 不等于判断有用」是两类错误。
- **r734A-2 ★coverage 与 width 必须作为联合约束，且只有 proper interval score 能把两者折成一个数**：MDPI §6.2 逐字 "A calibrated interval should have PICPα ≈ 1−α. Nevertheless, **interval coverage should not be interpreted separately from interval width. A model can achieve nominal coverage by producing excessively wide intervals**"；"PIAW and its normalized version, PINAW, **reward narrow intervals regardless of whether the empirical coverage is adequate**. Therefore, they are best interpreted jointly with PICP and, preferably, with a proper interval score"；Winkler 分数式 (6) `ISα(L,U;y) = (U−L) + (2/α)(L−y)1{y<L} + (2/α)(y−U)1{y>U}`——"This score **rewards narrow intervals but penalizes observations that fall outside the interval**, with larger penalties for more severe violations. It is therefore consistent with the calibration-sharpness principle"。temporalcv 官方文档逐字同式并标注 "Reference: **Gneiting & Raftery (2007, equation 43)**"、"Alias for compute_interval_score(). **Winkler (1972)** is the original formulation"、CRPS = `E|X−y| − 0.5·E|X−X′|`。判据：① 只报「95% 区间覆盖率 94.8%」等于允许无限宽区间刷满，必须同时报平均宽度与 IS；② PIT 直方图近似均匀只诊断**边际**校准（MDPI §6.5 "average scores may hide systematic failures during specific hours, price regimes or high-renewable periods"），不评依赖结构；③ AWD 是诊断量不是评分规则，不能拿来排名模型。
- **r734A-3 ★分数差要做显著性检验，且统计分数改进不等于决策价值**：MDPI §6.6 逐字 "Forecast comparisons should **not rely only on differences in average scores**. Since electricity prices are serially dependent ... apparent improvements may be driven by sampling variability"；给出 Diebold–Mariano（`DM = d̄ / sqrt(σ̂²_d/T)`）、Giacomini–White 条件预测能力检验（`H₀: E[g_t]=0`，`g_t=z_t·d_t`），多模型并列时 "pairwise testing can lead to multiple-testing problems. In such cases, researchers may use **model confidence set** procedures"；§6.7 又给出两条边界——"**CRPS is scale-dependent** and does not assess cross-hour or cross-market dependence. Therefore, comparisons across markets with different price levels or volatility should be interpreted carefully"、"**a statistically superior probabilistic forecast does not always imply higher decision value**"，须报完整 forecast-to-decision 链。判据：① 宣称「新版比旧版好」必须附分数差检验与所用尺，不能只比两个平均数；② 跨题目集／跨波动期比原始 CRPS 无意义（与 §7.2「跨题目集比原始 BS 无意义」同构，但那是 UNC，这是尺度与依赖）；③ 预测台账的「结算」栏须包含「尺 + 差检验 + 决策映射」三项，缺任一不许写「预测能力已提升」。
**提升层**：工作流（预测台账与结算协议）+ 可复用 Skill。触发词：评分对象形态、CRPS、pinball loss、Winkler／interval score、PICP/PINAW、energy score、variogram score、PIT、Diebold–Mariano、Giacomini–White、model confidence set、scale-dependent、forecast-to-decision。
**判非（本轮独立机检，登记不落地）**：`CRPS`／`pinball`／`Winkler`／`interval score`／`PICP`／`energy score`／`variogram`／`Diebold-Mariano`／`Giacomini-White`／`model confidence set` 全库 SKILL.md **0 命中**；`PIT` 11 命中经查为 `pit`/`pivot` 等子串与其他命题，非 PIT 直方图；§7 的 Murphy 分解、§8 的 ECE 分箱均属点概率层，本节不重立论；MDPI 综述中 QRA／conformal／normalizing flows 等**建模方法**族不属 PDI 评分规则，不搬。arXiv PDF 与 MIT 系 PDF 的 WebFetch 二进制拒绝如实登记（见下来源），未冒充一手全文直读。

### 2026-11-11 r734A 增补来源（逐字核验，四独立域交叉）

- `www.mdpi.com/1996-1073/19/15/3552`（Energies 2026, 19(15), 3552, Dudek/Piotrowski/Kopyt/Baczyński；WebFetch 200 全文 87,081 字符，§6.1–6.7 逐字：pinball 式(1)、PICP 式(4)、PIAW 式(5)、Winkler IS 式(6)、CRPS 式(8)(9)(10)、energy/variogram 式(11)–(13)、PIT、DM 式(15)、GW 式(17)、§6.7 按形态选尺清单）
- `arxiv.org/pdf/2609.37273`《When Stress Tests Miss the Risk》EC.2.2（**WebFetch 返回 application/pdf 二进制被丢弃**；改由 WebSearch 快照 + `ar5iv.labs.arxiv.org/html/2609.37273` 交叉，逐串命中 strictly proper 定义、CRPS=阈值 Brier 积分、CRPS=全分位 pinball 平均、IS=两端点 pinball 之和；ar5iv 可见正文在 §5.2 处截断、EC.2.2 未取到，如实登记不冒充全文）
- `temporalcv.readthedocs.io/en/stable/api/metrics.html`（WebFetch 200 逐字：`L(y,q;τ)=τ·max(y−q,0)+(1−τ)·max(q−y,0)`、`CRPS=E|X−y|−0.5·E|X−X′|`、`IS=(u−l)+(2/α)(l−y)I(y<l)+(2/α)(y−u)I(y>u)`、"A well-calibrated narrow interval scores better than a wide one"、Gneiting & Raftery (2007, eq.43) / Winkler (1972) / Koenker & Bassett (1978)）
- `www.mdpi.com/1996-1073/14/6/1679/html`（Energies 2021, 14(6), 1679；WebSearch 快照：IS/QS/IGN/CRPS 分解、reliability/resolution/sharpness 三分、PIT 直方图 "cannot be considered a decisive attribute to compare different models"）
- `umatechnology.org/probabilistic-forecasting-learning-uncertainty`（WebSearch 快照：coverage 与 sharpness 定义、"Two models may both achieve 90% coverage, but one may produce intervals that are half as wide"、评分须按 horizon 与 subgroup 分报、预测与过高／过低代价对齐）

## 十一、边际覆盖与条件覆盖不可兼得（2026-11-11 r737C 实拉，≥2 独立域一手交叉）

### r737C-1 ★「90% 覆盖」默认是边际覆盖，不是「每个 x / 每个子群都 90%」

conformal 只承诺 P(Y_{n+1}∈Ĉ(X_{n+1})) ≥ 1−α（对随机测试点平均）；条件覆盖 P(Y∈Ĉ(X)|X=x)=1−α 是更强要求，且 (2)⇒(1) 反之不成立。JRSSB 逐字：无分布假设 / 有限样本有效 / 条件覆盖三者「impossible to obtain all three … simultaneously (Barber et al., 2020; Vovk, 2012)」，conformal 是主动「relaxes the third criterion to the marginal coverage guarantee」。Springer Theorem 1 明写靠 **exchangeability** 证明，连续分数下还有上界 1−α+1/(n+1)。⇒ 结算栏必须写「保证类型 = 边际」，并声明 exchangeability 前提（时序/分布漂移下保证不自动成立）；禁止把平均有效讲成人人有效。

### r737C-2 ★精确条件覆盖不可得，实务折中是「预先声明关心的有限维平移族」

JRSSB 2025 把条件覆盖改写成「一族协变量 shift 上的覆盖」：目标类有限维时可「simultaneously obtain exact finite-sample coverage over all possible shifts」（例如每个**预指定**子群都精确覆盖），无限维类只能「quantifying the coverage errors」并用超参控制误差；ASA JSM 摘要同源佐证「impossible to form non-vacuous prediction intervals that give valid conditional coverage in finite samples」。⇒ 预测区间必须随附「保证的是哪一类覆盖、覆盖哪些预声明子群、gap 上界多少」；与 §十 r734A 的 PICP≈1−α 分工：那条讲覆盖率与宽度要联合约束（防无限宽刷分），本条讲这个覆盖率数字的作用域。

### r737C-3 ★边际有效掩盖高风险子群，且往往不知道该查哪个子群

JRSSB「Marginal validity does not preclude substantial variation in coverage among relevant subpopulations」；NeurIPS 2023 ImageNet 实例：名义 90% 下整体 89.8%，water jug 类仅 **50.8%**、flamingo **99.2%**；Springer 举末期患者被 undercover、少数族裔风险被误估，并逐字「oftentimes we do not have prior knowledge that what subpopulations may be at stake, or do not have access to the sensitive attribute information」（Fairness under unawareness）。⇒ 高风险预测必须分子群报覆盖 + 显式列出「未核验的子群」；仅报一个总覆盖率等于把最脆弱的那部分藏进平均数。
**提升层**：PI 输入保真 / AI 验收协议 / PDI 结算台账（按轮）。触发词：边际覆盖、条件覆盖、exchangeability、covariate shift、coverage gap、子群覆盖、PICP 作用域。

### r737C 来源与判非（逐字核验）

- `academic.oup.com/jrsssb/article-abstract/87/4/1100/8058684`（JRSSB 2025, 87(4) 1100–1126, Gibbs/Cherian/Candès《Conformal prediction with conditional guarantees》，WebFetch 200 摘要+引言逐字）：「Prior work has shown that it is impossible to provide exact conditional coverage universally in finite samples.」；三目标逐字「(1) make no assumptions on the underlying data-generating mechanism, (2) be valid in finite samples, and (3) satisfy the conditional coverage guarantee … Unfortunately, prior work has shown that is impossible to obtain all three of these conditions simultaneously (Barber et al., 2020; Vovk, 2012).」；「conformal prediction, which relaxes the third criterion to the marginal coverage guarantee」；「Marginal validity does not preclude substantial variation in coverage among relevant subpopulations.」；「When the target class of shifts is finite-dimensional, we show how to simultaneously obtain exact finite-sample coverage over all possible shifts. For example, given a collection of subgroups, our prediction sets guarantee coverage over each group.」；无限维类「quantifying the coverage errors」+ 可调超参。**一手期刊官方全文逐字**
- `link.springer.com/10.1007/s10994-024-06627-7`（Machine Learning《Adjusting regression models for conditional uncertainty calibration》，WebFetch 200 全文逐字）：「Conformal Prediction methods have finite-sample distributional-free marginal coverage guarantees. However, they generally do not offer conditional coverage guarantees, which can be important for high-stakes decisions.」；Theorem 1「We can prove that C(·) satisfies the marginal coverage guarantee by exchangability」，连续分数时「P(Y_{n+1}∈C(X_{n+1})) ≤ 1−α + 1/(n+1)」；「marginal coverage does not guarantee predictive sets with valid coverage for certain subgroups, especially for rare events or minorities」；「significantly undercover end-stage patients in survival year estimation, or misestimate the risk of minorities in tasks like recidivism prediction」；「oftentimes we do not have prior knowledge that what subpopulations may be at stake, or do not have access to the sensitive attribute information (Chen et al., 2019)」。**一手期刊官方全文逐字（第二独立域）**
- `papers.nips.cc/paper_files/paper/2023/file/cb931eddd563f8d473c355518ce8601c-Paper-Conference.pdf`（NeurIPS 2023《Class-Conditional Conformal Prediction with Many Classes》，WebSearch 快照逐字）：ImageNet 实例「Running STANDARD using a nominal coverage level of 90% on 50,000 examples … yields prediction sets that achieve very close to the correct marginal coverage (89.8%). However, this marginal coverage is achieved by substantially undercovering some classes and overcovering others. For example, water jug … only include it in 50.8% of the cases … flamingo … 99.2%」；形式化「class-conditional coverage: P(Y_test ∈ C(X_test) | Y_test = y) ≥ 1 − α, for all y」，且「(2) implies (1)」。**学术一手交叉（PDF 未全文直取，仅快照数值）**
- `ww2.amstat.org/meetings/jsm/2023/onlineprogram/abstract.cfm?sid=3157&tid=3157-p3`（ASA JSM 2023 摘要，WebSearch 快照逐字）：「In general, it is impossible to form non-vacuous prediction intervals that give valid conditional coverage in finite samples. Thus, popular predictive inference methods only provide marginal coverage over the covariates.」；同一组作者给出「coverage over a class of covariate shifts」的折中路径与「exact coverage over each group」。**独立学会摘要交叉**
- `econstor.eu/bitstream/10419/308058/1/1913045811.pdf`《An Introduction to Conformal Inference for Economists》：**WebFetch 返回 Anubis 反机器人验证页，正文未取到**；WebSearch 快照含 Proposition 1（Lei et al. 2018 / Foygel Barber et al. 2021）与 exchangeability 论证，但按先例**不冒充一手全文直读**，本轮仅作现象登记，结论一律由 JRSSB + Springer 两篇一手交叉支撑。**访问受阻，如实登记不采纳**
- **判非**：窄串词边界全库 SKILL.md：`marginal coverage` / `conditional coverage` / `exchangeability` / `calibration set` / `undercover` **全 0 命中**；`conformal` 唯一命中在本技能 §十 r734A 的**判非段**（明确写「QRA／conformal／normalizing flows 等**建模方法**族不属 PDI 评分规则，不搬」）。本轮不引入任何建模方法/算法流程，只取**统计保证的验收语义**（覆盖类型、三目标不可兼得、exchangeability 前提、子群 gap），与 r734A 判非不冲突且正好补齐其留下的元层；与 §十 的 PICP/PINAW/IS 分工：那节是「怎么打分」，本节是「这个分数保证不了什么」。豆包自留地 WB 0 落地。
- **换道/未采纳**：换道：clustered conformal / CLASSWISE / normalized conformal 等**生成预测集的算法族**按 r734A 判非一律不搬；econstor PDF 被 Anubis 反爬拦截，其 Proposition 1 仅作 WebSearch 快照登记、不冒充一手全文；Springer 的端到端训练改条件校准方案属建模方法，不采纳。A/B 两轮结论一律不复用。

## r002 下沉条目（原文已下沉 references/knowledge-base.md §r002）

## 十三、先判「这题能不能结算」：题面规范是评分规则之前的门槛（PDI · r746A 2026-11-14 实拉，四独立域交叉）

> 本轮取的是**题面（question specification / resolution criteria）**这一层：§7 管选哪把评分尺、§10 管预测对象形态、§11 管覆盖保证、§12 管多人聚合，但都默认「题目已经能被无争议地结算」。本轮补的是这个默认前提本身。

### r746A-1 ★ 结算三要素：什么算、何时算、谁裁定；「我看见就知道」不是阈值
Good Judgment《What's a month?》（Superforecaster Ryan Adler，事件 2025-08-04）逐字："**Ambiguity Kills Forecasts**"、"If a term or clause could be interpreted reasonably in different ways, we define that term and include examples as needed"、"everybody must be contemplating the same elements of an event they are asked to forecast"。实例：CNBC 两位评论员争 Tesla 股价"过去一个月"涨跌，一个用 7/3 收盘价约 $315（8/4 往前一个月是 7/4 休市），另一个用 7/7 开盘价约 $300——**两人都没算错，错在 "month" 没有共享定义**。原文引 Potter Stewart 在 *Jacobellis v. Ohio* 的 "I know it when I see it"，判词逐字："may work when deciding that a movie is not obscene, but it is **no way to set a threshold for a forecasting question**. Otherwise, we would invite **static from the crowd instead of signal**." 结论逐字："**Define upfront what counts, when it counts, and who decides**, and leave as little as possible to interpretation. Good forecasting starts with good question writing."
- **判据**：写概率前先填三格——① 什么算发生（判定对象与阈值）② 何时算（截止时刻/时区/数据源发布日）③ 谁裁定（数据源还是仲裁人）。三格任一留白 ⇒ 该概率**不可结算**，禁止进入 Brier 台账；"等结果出来再看"就是把噪声当信号。与 §7.1「先选尺」分工：那条约束评分尺，本条约束**被评分的题面**。Good Judgment 另页登记：随机抽样研究中约 **5%** 预测市场题目存在严重缺陷可能作废、2025-03 Polymarket 美乌矿产协议在未签署情况下结算 Yes（**厂商立场，仅作交叉，不作结论来源**）。

### r746A-2 ★ 规格缺陷是三类正交故障，不是一种「没写清楚」
Rethink Priorities《Types of specification problems in forecasting》（Juan Gil，2021-07-20）逐字三分类：**Ambiguous**（"not tight enough for it to be clear how it should resolve"）／**Misaligned**（"the **letter of the question diverges from the spirit of the question**"）／**Uncompelling**（"not interesting or important enough to incentivize forecasters to think about it"，在兴趣驱动型平台尤甚）。Misaligned 实例：朝鲜导弹确已发射，但解析条件要求美国国防部确认，DoD 以涉国家情报为由拒发声明 ⇒ 结算为否；逐字 "**a confirmation source is, by definition and necessity, an integral part of the proposition**"。原文明确三类 "not 'crisp'"、一题可同时中多类，且代理量与目标量在长视界上会脱钩（"what if that organization changes methodology, leadership, focus"）。
- **判据**：题面复核按**三行分别打勾**，不能只查歧义：① 无歧义（同一事实只解出一种结算）② 对齐（结算条件就是决策者真正关心的量；用代理量必须写明代理与目标的关联假设及失效条件）③ 有投入价值（有人愿意为它花时间，否则收不到有效预测）。歧义的两种收场各有代价，原文逐字：作废 "resolves neither positively or negatively"（预测者投入沉没）或交仲裁人 "some arbiter has final say"——此时 "**The forecaster would need to predict how they might decide (rather than the object-level question)**"，即预测对象被悄悄替换成"仲裁人会怎么判"，还额外引入仲裁人腐败空间。⇒ 仲裁兜底不得当作题面合格证明。

### r746A-3 ★ 解析条件七条硬清单 + 时间跨度放大 + 标题与条件必须同向
经 Metaculus《Guidelines for resolution conditions》在 Rethink Priorities 文内逐字转录的七条：**Aim for tight resolution conditions**（"limit the scope for ex-post quarrels"）／**Define your terms**（"Don't worry about being a little pedantic here!"）／**Be concrete**／**Use authoritative sources**（"be sure that the sources will be available at the time of resolution"）／**Consider and account for edge-cases**／**Consider fall-back criteria**（数据源停刊怎么办）／**Try to account for unknown unknowns**。原文："This problem becomes harder on **longer time scales** since there's more time for the world to change in a way that makes your question no longer make sense." Forecasting Wiki《How to Write Forecasting Questions》独立逐字补三条："**Questions do not resolve against "reality" they resolve against whatever source is stated**"；"**Compare the resolution criteria to the title question**. Is there any possibility where the criteria will go one way but the title question the other? ... It is unsatisfying when questions resolve on a **technicality**"；"The further into the future the more you want clarity as to what happens if the **resolution criteria disappears**." 同页 checklist 逐字要求 "written clearly enough as to leave no room for **ex post facto quarrels** over what really happened—and who was right"，并设"假想一位千里眼能否不问'原本是什么意思'就结算"的自检。
- **判据**：题面模板固定七格（紧／定义／具体步骤／权威源+存续性／边缘案例／回退源／未知未知），**视界越长格数不减反增**；另加「标题↔解析条件同向检查」与「结算所依据的数据源是否仍在发布」两项。题目对象是所写数据源而不是"现实"⇒ 数据源停刊时若无回退条款，此题必须判为作废而非按印象结算。与 §11「结算栏写保证类型」互补：那条写统计保证，本条写**结算可执行性**。

### r746A 来源与判非（逐字核验，2026-11-14）
- `goodjudgment.com/whats-a-month/`（Good Judgment，Ryan Adler；WebFetch 200 全文逐字；事件日 2025-08-04）— **第一独立域（从业者一手）**
- `rethinkpriorities.org/research-area/types-of-specification-problems-in-forecasting/`（Rethink Priorities，Juan Gil，2021-07-20；WebFetch 200 全文逐字，含 Metaculus 七条指南转录）— **第二独立域（研究机构一手）**
- `forecasting.wiki/wiki/How_to_Write_Forecasting_Questions`（Forecasting Wiki；WebFetch 200 全文逐字；外链 Metaculus question-writing guidelines / checklist、Foretold、AI Forecasting Dictionary）— **第三独立域（社区规范一手）**
- `goodjudgment.com`（《What the ForecastBench "Rematch" Still Won't Measure》，WebSearch 快照逐字：约 5% 题目有严重缺陷／2025-03 Polymarket 案例／GJ question team 题目失败率近零）— **厂商立场，仅交叉不作结论唯一来源**
- `joyful-slides-532925.framer.app/threshold-2030/part-3-forecasting`（Threshold 2030，WebSearch 快照逐字：五要素 specificity/reliable sources/edge cases/fallback/unknowns 及严格适当评分+多重比较的示例解析条件）— **第四独立域交叉（会议教程）**
- **判非**：三轮窄串全库 SKILL.md 精确扫描——`resolution criteria` / `question failure` / `ambiguity kills` / `fall-back criteria` / `unknown unknowns` / `misaligned question` / `letter of the question` / `operationalization` / `voided` / `Potter Stewart` **全 0 命中**；`arbiter` 唯一命中在 `defaults/wb-context-compressor/SKILL.md` §r608C 的 `StackArbiter` 产品名（子串噪声，非仲裁人命题）。`10-90 rule` / `clairvoyant` 等未纳入。B/C 两轮结论一律不复用；豆包自留地 `wb-execute-discipline` / `wb-context-compressor` **WB 0 落地**。
- **未采纳**：评分系统激励失配、"Dead people can't get paid"、预测市场平台对齐整篇论文、arbiter 腐败的经济学讨论、题目类型（binary/category/range/conditional）分类学——属平台机制研究，与可迁移判据无关。

## 十四、层次预测的一致性（coherence）与对账：分解预测不会自动加总（PDI · r750C 2026-11-15 实拉，3 独点）

> 与 §十（预测对象形态决定评分规则）、§十一（边际/条件覆盖）、§十二（概率聚合）、§十三（题面可结算性）分工：那四族管**单个概率怎么报、怎么结算**；本节管**把一件事拆成多个层级分别预测后，这些数还加不加得起来**——是预测台账的结构性验收，不是又一把评分尺。四独立域交叉：Hyndman《FPP2》§10 /《FPP3》§11 官方教材全文逐字 + Hyndman et al. `dow_hts.pdf` 作者论文 + CRAN `hts` 官方 refman + Monash 与斯里兰卡央行 staff study 综述。

### 14.1 数据按结构加总，预测不会自动加总；「一致性」是独立验收门
- FPP3 逐字：「**Forecasts are often required for all disaggregate and aggregate series, and it is natural to want the forecasts to add up in the same way as the data**」；「**we require forecasts that are coherent across the entire aggregation structure**」。FPP2 给矩阵式 `y_t = S b_t`，S 是 **summing matrix**，其下 m 行是单位阵、上方各行编码聚合约束；同一组数据若属性是**交叉**而非嵌套（grouped time series），存在多条合法聚合路径，S 的行数 n > m。
- Hyndman 论文逐字：「**while time series data naturally aggregate according to a hierarchical structure, forecasts usually do not**」。传统三法各有结构性代价：**bottom-up** 只预报底层再求和（丢掉聚合层自身的信息，聚合层精度常不如直接预报）；**top-down** 先报总量再按历史比例分摊，「**will always produce biased forecasts even if the original forecasts are unbiased**」（Monash 综述补：历史比例会随时间变化、低层精度差、middle-out 集两者之短）。
- 判据：任何「总体 + 分项」预测必须先声明 ① 聚合结构 S（嵌套 / 交叉 / 时间聚合） ② 一致性是不是硬要求 ③ 各层是独立预报还是由其他层导出。**分项加总 ≠ 总量**若未显式处理，是台账缺陷不是四舍五入误差；禁止用「分别预测完再手工凑齐总量」当作已做对账。

### 14.2 MinT 是带前提的最优化：W_h 的四种近似决定它能不能用
- FPP2 §10.7 逐字：使协调预测误差协方差迹最小且满足 `S G S = S` 的 `G = (S' W_h⁻¹ S)⁻¹ S' W_h⁻¹`，最优协调预测 `ỹ_h = S(S'W_h⁻¹S)⁻¹S'W_h⁻¹ ŷ_h`（式 10.8），称 **MinT (Minimum Trace)**；CRAN `hts` 逐字著录 Wickramasuriya, Athanasopoulos & Hyndman《Forecasting hierarchical and grouped time series through trace minimization》(JASA)，`MinT()` 参数含 `covariance = c("shr","sam")`、`nonnegative`、`algorithms = c("lu","cg","chol")`。Hyndman 论文逐字：MinT「**guaranteeing minimum variance unbiased forecasts**」——**无偏**是前提不是附赠。
- W_h 四种近似各有适用面（FPP2 逐字）：① `W_h = k_h I`（OLS，`G` 与数据无关、最省算力，但**忽略层间尺度差与序列相关**）；② `W_h = k_h diag(Ŵ_1)`（WLS 方差缩放，用一步残差方差）；③ `W_h = k_h Λ, Λ=diag(S1)`（**structural scaling**，只依赖结构、**残差不可得时唯一可用**，如判断性预测 / 无残差模型）；④ `W_h = k_h W_1` 样本协方差，但 m 相对 T 很大时估计差，须**收缩到对角阵**（`covariance="shr"`）。FPP2 结论逐字：「**optimal reconciliation forecasts are generated using all the information available within a hierarchical or a grouped structure**」。
- 判据：报协调结果必写「用了哪种 W_h + 是否有残差 + 基预测是否有偏」。Monash 实证反例逐字：「**MinT becomes infeasible for datasets with many repeated values or zeros**」（间断需求 / 多零值序列协方差奇异），此时退 WLS。把 MinT 当默认开关而不查前提 = 把带条件的无偏性当成无条件保证。

### 14.3 「加总对得上」与「预测更准」是两本账
- Hyndman 论文逐字引 Panagiotelis et al. (2021)：「**the predictive accuracy of reconciled forecasts cannot be worse than unreconciled forecasts in the mean squared error sense**」——这是**准确性收益**，但成立在基预测无偏、协方差可估、结构 S 正确之上；coherence 本身只保证**加总一致**，既不保证更准，也不保证概率校准 / 适当评分规则下的分数变好（与 §七「严格适当规则」分工）。
- 时间维度是另一条轴：斯里兰卡央行 staff study 逐字记 Athanasopoulos et al. (2017) **THieF**（时间聚合层面对账）与 Kourentzes & Athanasopoulos (2019) **cross-temporal**（截面 × 时间两维同时对齐）；并明确 Spiliotis et al. (2020) 的**顺序**执行「**does not guarantee coherent forecast across all dimensions**」。⇒ 分层与分时间尺度各做一遍对账，不等于全维一致。
- 判据：预测台账把「一致性验收（S 约束是否满足、哪些维度未对齐）」与「精度 / 校准验收（§七~§十三 的尺）」分成两栏分别报；对账只修加总，不拿它当「模型变好了」的证据。与 §十三 分工：那条管题面能不能结算，本条管多个可结算题之间的数是否自洽。

### r750C 来源与判非（2026-11-15 实拉，逐字核验）
- `https://otexts.robjhyndman.com/fpp2/hierarchical-forecasting.html`（Hyndman & Athanasopoulos《Forecasting: Principles and Practice》2nd ed. §10）— **curl 200 全文 42,387 字逐字提取**（WebFetch 首轮 AI 摘要 60s 超时仅返回前 15,000 / 48,944 字，改 curl 取全文）：coherent 定义、`y_t=S b_t` summing matrix 与展开、§10.3 bottom-up、§10.4 top-down 三种比例、§10.7 MinT 式 (10.8) `G=(S'W_h⁻¹S)⁻¹S'W_h⁻¹`、四种 W_h 近似（OLS / WLS variance scaling / structural scaling `weights="nseries"` / sample covariance + `covariance="shr"`）、「optimal reconciliation forecasts are generated using all the information available」。**第一独立域（教材作者官方全文）**。
- `https://otexts.com/fpp3/hierarchical-forecasting.html`（FPP3 §11）— **WebFetch 200 前 15,000 / 66,039 字全文逐字**（AI 摘要 60s 超时，如实登记）：「forecasts to add up in the same way as the data」、coherent 定义、hierarchical vs grouped（嵌套 vs 交叉、`parent/child` 与 `attribute1*attribute2` 语法）、多聚合路径式 (11.3)(11.4)、澳大利亚旅游 / 监狱人口例。**第二独立域（同作者新版教材）**。
- `https://robjhyndman.com/papers/dow_hts.pdf`（Hyndman et al.《Improving out-of-sample forecasts of stock price indexes with forecast reconciliation and clustering》）— **WebSearch 快照逐字**：「while time series data naturally aggregate ... forecasts usually do not」、top-down「will always produce biased forecasts even if the original forecasts are unbiased」、MinT「guaranteeing minimum variance unbiased forecasts」、Panagiotelis et al. (2021)「cannot be worse than unreconciled forecasts in the mean squared error sense」、reconciliation 两优势（coherence + 类似 forecast combination 的精度增益）。**第三独立域（作者论文，作交叉）**。
- `https://cran.stat.unipd.it/web/packages/hts/refman/hts.html`（CRAN `hts` 6.0.3，**Date/Publication 2024-07-30**）— **WebSearch 快照逐字**：包功能含 bottom-up / top-down / optimal combination / **trace minimization (Wickramasuriya et al. 2018 JASA)**，`MinT()` 的 `covariance=c("shr","sam")` / `nonnegative` / `algorithms=c("lu","cg","chol")` 参数与著录。**第四独立域（官方包文档）**。
- `https://www.cbsl.gov.lk/sites/default/files/cbslweb_documents/statistics/otherpub/staff_studies_Vol_51_2021.pdf`（斯里兰卡央行 Staff Studies Vol.51 §2.2）+ `https://researchmgt.monash.edu/ws/portalfiles/portal/637762132/517222219-oa.pdf`（Monash《Forecasting system's accuracy》）— **WebSearch 快照逐字**：Hyndman 2011 OLS 权重「completely independent of the data」、Wickramasuriya 2019 MinT 最小化迹、THieF 时间维度、cross-temporal 两步法、Spiliotis 2020 顺序法「does not guarantee coherent forecast across all dimensions」、Monash「**MinT becomes infeasible for datasets with many repeated values or zeros**」与退 WLS、top-down 三比例法偏差。**第五 / 六独立域（机构综述与同行评审实证，作交叉）**。
- **判非**：窄串全库 `SKILL.md` 精确扫描 — `coherence` / `summing matrix` / `MinT` / `trace minimization` / `top-down` / `bottom-up` / `base forecast` / `加总一致` / `层次预测` / `THieF` / `P.1204` **全 0 命中**（本技能 §十~§十三 全无分层加总命题）；`reconcil` 命中在 `engineering/execution-intelligence`（执行结果对账 / effect reconciliation）、`engineering/wb-debug-loop`（owner reconciliation）、`system/wb-spec-driven`（配置 reconcile）与 `system/skills-security-check`（策略合成），均为**执行态/配置态异命题**；`coherent` 命中在 `defaults/wb-context-compressor`（豆包自留地，coherent prompt）与 `engineering/wb-skill-authoring`（skillset 输出互洽），均非预测数值加总。按 rules/07 四态判「优＝加厚现有 `meta/pdi-forecasting`」，不新建并行层。豆包自留地 **WB 0 落地**。A / B 两轮结论一律不复用。
- **未采纳**：MinT 的 shrink 协方差估计量具体形式、cross-temporal 一步法的维数灾难推导、各法在 M5 / 旅游数据上的数值对比、股票指数聚类实证结论 —— 属数值与专门领域，不迁移为通用判据。

## 十五、多步预测策略与视界台账：误差累积、随机依赖与训练窗口（2026-11-15 r754C 实拉，3 独点）

> 分工：§十 管「用哪把尺结算一个概率/区间」，§十三 管「题面能不能结算」，§十四 管「多个题之间加总自洽」；本节管「这串 H 步预测是**用哪种策略生产出来的**、训练窗口被谁约束」。四层不同，不复用结论。

### 15.1 生产 H 步的策略是设计决策，不是超参；五策略与三大并发症
- NN5 原论文逐字：「**Multi-step ahead forecasting is still an open challenge**」；相比一步预测「**they have to deal with various additional complications, like accumulation of errors, reduced accuracy, and increased uncertainty**」。五策略逐字定义：**Recursive**「iterates, H times, a one-step ahead forecasting model ... After estimating the future series value, it is fed back as an input for the following forecast」；**Direct**「estimates a set of H forecasting models, each returning a forecast for the ith value」；**DirRec**「a different model is used at each step but the approximations from previous steps are introduced into the input set」；**MIMO**「In order to preserve, between the predicted values, the stochastic dependency characterizing the time series ... returns a vector of future values in a single step」；**DIRMO**「aims to find a trade-off between the property of preserving the stochastic dependency between the forecasted values and the flexibility of the modeling procedure」。
- 官方自陈结论逐字：「**the collective outcome of these studies regarding forecasting performance has been inconclusive. So the modeler is still left with little guidance as to which strategy to use**」——原文并列了支持 Recursive、支持 Direct、支持 DirRec、认为 MIMO 更差、以及支持 MIMO/DIRMO 的互相冲突文献；结论「**the larger the forecast horizon, the higher is the uncertainty**」。2025 河流盐度实证（二手快照）在 4h/24h/48h 三视界上「**Direct, MIMO, and DirMO strategies consistently outperformed others**」，但同一段明写「**Strategy choice depends on the accuracy vs. computational efficiency trade-off**」。
- **判据**：任何多步预报台账必写 ① 策略名 ② 视界 H ③ 是否把预测值回灌为输入；只写模型名（LSTM / ARIMA / Transformer）不足以复现，也不足以解释误差形状。「哪个策略更好」不得跨数据集/配置照搬论文结论（一手原文自陈 inconclusive），须报本域本视界的对照结果。

### 15.2 误差累积与随机依赖是两根独立轴，单看误差率会漏掉断裂轨迹
- 天大 Seq2Seq 论文页逐字：「**the Direct strategy does not accumulate errors. However, since H models are learned independently, which prevents this approach from considering the complex dependencies between the predicted values**」；「**Although the DirRec strategy avoids the disadvantage of the Direct strategy, it still has the disadvantage of the Recursive strategy, i.e., error accumulation**」；「**The MIMO strategy can avoid error accumulation and overcome the problem caused by using independently single-step predictor at different steps in the Direct strategy. However, The MIMO strategy imposes a constraint that all horizons being predicted must use the same model structure and the same set of input training data**」。
- NN5 逐字把 MIMO 的动机写成保留预测值之间的 stochastic dependency；2025 实证逐字「**the Recursive and DirREC strategies exhibited error accumulation, particularly in long-term forecasts**」。
- **判据**：验收固定两栏 —— **逐视界误差曲线（累积面）** 与 **轨迹连贯性 / 相邻步依赖（依赖面）**。Direct 逐点误差可能更优但曲线不连贯；MIMO 两头兼顾却要求所有视界共用同一模型结构与同一输入集，不能对每个 H 单独调参；DirRec 补齐依赖却把误差累积带回来。单报 MAPE/SMAPE 会把「分数不错 + 轨迹断裂」判成合格。

### 15.3 训练窗口被视界反向约束；「跨视界可比」与「逐视界最准」是互斥装配
- sktime v0.22.0 官方 `make_reduction` 逐字：`strategy`「**Must be one of "direct", "recursive" or "multioutput"**」；「**By construction, a recursive reducer always targets the first data point after the window, irrespective of the forecasting horizons requested**」；`windows_identical=True`（默认）「**Number of windows = total observations + 1 - window_length - maximum forecasting horizon**」、direct「**will create multiple models, one for each forecasting horizon ... the windows used to train the model are defined by the maximum forecasting horizon**」、「**All other forecasting horizons will also use those two (maximal) windows**」；`False` 时「**= total observations + 1 - window_length - forecasting horizon**」。官方给例：14 观测 / window_length=9 / fh=[2,4] → True 时各视界只有 2 个窗口，False 时 fh=2 可得 4 个。
- 官方取舍逐字：「**Use windows_identical = True if you want to compare the forecasting performance across different horizons, since all models trained will use the same windows. Use windows_identical = False if you want to have the highest forecasting accuracy for each forecasting horizon.**」
- 二手逐字（教学站，登记立场）：direct 目标矩阵 off-by-one 泄漏「**for model f_h predicting y_{t+h}, the most recent observation allowed in the input is y_t. Not y_{t+1}**」；「**Ordinary K-fold validation is not a safe default for forecasting**」、「**Purge rows whose label windows cross the forecast cutoff**」。
- **判据**：台账固定写四项 —— **strategy + windows_identical + 划分器（时序切分/滑窗）+ 泄漏检查**。同一套装配不能同时宣称「H=1..N 的误差可比」与「每个 H 用了最多训练样本」；recursive 训练时根本看不到视界（永远只学窗口后第一个点），故它的 H=h 与 direct 的 H=h 不是同一训练条件，横向比较须显式注明。与 §十一 conformal 覆盖保证分工：那条写统计保证的作用域，本节写训练装配与可比性口径。

### r754C 来源与判非（2026-11-15 实拉，逐字核验）
- `https://www.sciencedirect.com/science/article/abs/pii/S0957417412000528`（**Ben Taieb, Bontempi, Atiya, Sorjamaa**,《A review and comparison of strategies for multi-step ahead time series forecasting based on the NN5 forecasting competition》，**Expert Systems with Applications 39(8): 7067–7083, 2012-06-15**）— **WebFetch 200 全文逐字**：摘要三发现（Multiple-Output best / deseasonalization uniformly improves / input selection 与去季节化协同）、三并发症、五策略逐字定义与文献分歧段「inconclusive ... little guidance」、结论「the larger the forecast horizon, the higher is the uncertainty」、NN5 = 111 条序列 / 56 天视界。**第一独立域（同行评审期刊一手全文）**。
- `https://sktime-backup.readthedocs.io/en/v0.22.0/api_reference/auto_generated/sktime.forecasting.compose.make_reduction.html`（sktime v0.22.0 官方 API）— **WebFetch 200 全文逐字**：strategy 三值、windows_identical 两公式与 14 观测/9 窗口/[2,4] 图示、True/False 取舍逐字、recursive 恒定目标、`pooling` 与 `transformers` 仅支持 Recursive 的约束、Bontempi 2013 引用。另 `https://sktime-backup.readthedocs.io/en/v0.15.0/api_reference/auto_generated/sktime.forecasting.compose.make_reduction.html` 与 `https://sktime.readthedocs.io/en/stable/examples/01_forecasting.html`（SlidingWindowSplitter / ForecastingGridSearchCV 时序调参）**WebSearch 快照逐字**。**第二独立域（框架官方文档一手）**。
- `https://www.sciencedirect.com/science/article/abs/pii/S0301479725034139`（2025 河流盐度 LSTM 五策略实证，**Direct/Recursive/DirREC/MIMO/DirMO**）+ `https://cam.tju.edu.cn/en/research/downAchiev.php?id=710`（天津大学 Seq2Seq 多步负荷预测，DirRec 式 (6) 与 MIMO 约束）— **WebSearch 快照逐字**：Direct/MIMO/DirMO 优于 Recursive/DirREC、误差累积在长期尤甚、DirRec「still has the disadvantage ... error accumulation」、MIMO 同结构同输入约束、4h/24h/48h 三视界。**第三 / 四独立域（同行评审实证与高校论文，作交叉）**。
- `http://letsdatascience.com/blog/multi-step-time-series-forecasting-recursive-direct-and-hybrid-strategies` + `https://lacuna.tiptreesystems.com/work/a-review-and-comparison-of-strategies/version/art_ee0e8c0872a0babb188ec1c9058ab4b7` — **二手逐字**：direct 目标 off-by-one 泄露与最新允许 `y_t`、K-fold 不安全与 purge、38/39 配置去季节化改善、MIMO-ACFLIN SMAPE 20.28%、训练/推理成本与四种策略适用表。**教学/转述立场登记，不作唯一结论来源**。
- **判非**：窄串全库 `SKILL.md` 精确扫描 —— `windows_identical` / `DirRec` / `MIMO` / `multioutput` / `recursive reducer` / `forecast horizon` **全 0 命中**；`误差累积` 命中在 `media/pi-audio` §四（Whisper 长转写 `condition_on_previous_text=False`，音频转写异命题）；`视界` 命中在 `meta/agent-evolution` §r737B-1（固定视界检验只读一次，实验设计异命题）、本技能 §十三（题面「视界越长失效面越大」，可结算性异命题）与 `engineering/vi-fact-verification` §176（`TimeSeriesSplit` 匹配预测视界，交叉验证切分异命题）。按 rules/07 四态判「**优＝加厚现有 `meta/pdi-forecasting`**」，不新建并行层。豆包自留地 **WB 0 落地**。与 r753/r752/r751 九模块结论不复用；本技能 §七~§十四 全无「多步生产策略」命题。
- **未采纳**：NN5 的 Lazy Learning / 去季节化 38/39 数值与 Friedman test、MIMO-ACFLIN SMAPE 20.28%、2025 盐度各点 SMAPE 区间、DIRMO 分块参数、Seq2Seq encoder-decoder 结构与四种策略训练成本表 —— 属 benchmark 数值、模型实现与成本工程，不迁移为通用判据。

## 十六、强调特定结果时的评分规则：加权必须保适当性，否则诱发对冲（r758C · 2026-11-16 实拉；正文下沉 `references/down_PDI_r758C_强调结果加权评分.md`，零丢失）

## 十七、回测验证协议：purge/embargo + CPCV + PBO（r762C · 全文下沉）

> 三漏（标签重叠/序列相关/一条历史路径）、purge≥标签视界与 embargo≥特征记忆且预处理只在训练折 fit、CPCV 的 φ=(k/N)·C(N,k)（splits≠独立路径）、PBO+Deflated Sharpe 计试验数四独点，全文见 `references/r762C_回测验证协议.md`。本节仅留路由，以该 references 为准。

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

## 十九、专家概率引出：分位数法与结构化启发协议（r770C · 2026-11-19 实拉，≥2 独立域交叉）（全文见 `references/down_PDI_r770C_专家概率引出.md`，零丢失）

本节全文已下沉至 `references/down_PDI_r770C_专家概率引出.md`，摘要：保留主题标题与关键判据，详情查存档文件。

## 二十、预测组合的场景依赖：组合之谜有一半是「没先判场景」

> r774C（2026-11-19）实拉。§七管「用哪把尺评分」、§九管聚合器选型（logit 单参数为何胜过复杂加权）。本节补更前置的一层：**在选任何组合方法之前，先判这些候选预测到底可不可能被超越**——这是 Qian 等对 forecast combination puzzle 的场景化解释，§九只用「估计误差」一因解释，本节补上另一半。

### 20.1（r774C-1）CFA vs CFI：组合的目标由「候选本身还有没有提升空间」决定
- Qian/Rolling/Cheng/Yang（arXiv:1505.00475 / Econometrics 2019, 7(3):39）逐字：Stock & Watson 2004 造词「Forecast Combination Puzzle」指「**the repeated finding that simple combination forecasts outperform sophisticated adaptive combination methods in empirical applications**」。核心新解——「**A key factor missing … is the true nature of improvability of the candidate forecasts**」，于是有两场景（Yang 2004）：
  - **Combining for Adaptation（CFA）**：「**One of the candidates is pretty much the best we can hope for … any attempt to beat it will not succeed**」，正确目标是**追平那个未知的最佳单候选**，不是超越全部。
  - **Combining for Improvement（CFI）**：「**a significant gain of accuracy over all the individual candidates can be materialized**」，正确目标是**找到优于所有单候选的组合**以克服各自缺陷。
- 「**Applying combining methods without consideration of the underlying scenario can itself cause the puzzle**」「**Failure to recognize these scenarios can itself result in the FCP**」——在 CFA 场景套一个为 CFI 设计的优化加权方法，结果自然输给简单平均。
- **判据**：① 组合前先问「这些候选里是不是已有一个基本到顶」，是 → 目标是 CFA（选稳健追平的方法），否 → CFI（才追求优化加权）；② 不看场景就比「SA vs 复杂方法谁好」是苹果比橘子，结论不可迁移；③ 盲用 SA 也可能次优（CFA 里 SA 未必命中最佳单候选，CFI 里 SA 放弃可得增益）。

### 20.2（r774C-2）估计误差只是一因；「最优权重增益本就很小」是互补的另一半
- Smith & Wallis 2009（经 arXiv 逐字转述）：「**the estimator targeting the optimal weight can have large variance and consequently, the estimated optimal weight can be very different from the true optimal weight, often even more so than simple equal weight**」——估权重要 MC 个参数，样本不够时估歪，这解释了一部分 puzzle。
- Elliott & Liao 2025（UCSD working paper《On Why Averaging beats Optimal Linear Weights》）补互补论证：要让「估计误差」成为解释，前提是「**gains from using optimal weights must be small**」；他们问「**how big can the gains from optimal combination be**」，结论「**gains can indeed be small, and that for gains to be large the best approach to forecast combination is to discard some of the forecasts and average over the remaining ones**」。鲁利亚（Lirias）理论文给出分解：var(y_c)=(Ew)'Σ_yy(Ew)+tr(Σ_ww Σ_yy)，等权组合方差只有 ι'Σ_yy ι/m² 一项，估计权重多了 Σ_ww 与偏差项。
- **判据**：① 「复杂方法输给 SA」别只归咎样本小——也可能是**最优权重相对 SA 的理论增益本来就小**；② 授予「优化加权」前先估潜在增益，增益小就别付估计成本的价；③ 增益要大时正确动作常是**丢掉部分候选再平均**（而非给全部候选估精细权重），与 §九「待估参数越少越稳」同向。
### 20.3（r774C-3）把简单平均当候选：mAFTER 自适应场景，避免 SA 的不稳也保留其稳健
- Qian 等逐字：multi-level AFTER（mAFTER）——「**first, we construct three new candidate forecasts using SA, AFTER and LinReg; second, we apply the AFTER algorithm on these new candidate forecasts**」「**by treating the simple average as a candidate forecast, the proposed strategy is shown to avoid the heavy cost of estimation error and, to a large extent, solve the forecast combination puzzle**」。「**mAFTER can perform aggressively to target the optimal weight when information is sufficient … and perform conservatively like SA when the degree of estimation error is high**」。
- Tinbergen《The Evolution of Forecast Density Combinations》逐字核对 Bates & Granger 1969 正统：最优权重 = 对实现值回归各点预测、约束 Σw=1 的最小二乘估计（"optimal" 仅限最小化 RMSE）；「**it is often hard to beat an equal weighted combination**」这一 stylized fact；Smith & Wallis 用参数估计误差解释、Elliott 2017 用序列可预测性解释（不可预测成分越大、优化加权潜在增益越小）。
- **判据**：① 把 SA 作为**一个候选**纳入自适应选择，而不是「SA vs 优化」二选一——信息足时激进用权重、估计误差大时自动退回 SA；② 与 §九的分工要记清：§九管聚合器选型（logit 单参数 vs 复杂加权），本节管**组合场景判定 + 是否把 SA 纳入候选**，均不改 Brier/评分尺（§七）；③ 组合结论迁用前声明场景（CFA/CFI）与样本相对候选数的比例。
### r774C 来源与判非（2026-11-19 实拉，逐字核验）
- `https://arxiv.org/html/1505.00475`（Qian 等《On the Forecast Combination Puzzle》，arXiv:1505.00475 / Econometrics 2019）— **WebFetch 200 全文逐字**：FCP 定义（Stock&Watson 引文）/ CFA vs CFI 两场景原文 / failure to recognize scenarios causes FCP / Smith&Wallis 估计误差 / mAFTER 两步与把 SA 当候选。**第一独立域（一手论文全文，主证据）**。
- `https://www.mdpi.com/2225-1146/7/3/39/htm`（同文 MDPI 正式发表版）— **WebFetch 200 摘要与引言逐字**：puzzle 三解释（estimation error / invalid weighting formulas / screening）、CFA-CFI 区分、multi-level AFTER。**第二独立域（正式发表版，与第一交叉校核）**。
- `https://econweb.ucsd.edu/~gelliott/Combination.pdf`（Elliott & Liao 2025《On Why Averaging beats Optimal Linear Weights》）— **WebSearch 逐字快照**：gains-from-optimal 互补论证、增益小、增益大则丢弃部分预测再平均。**第三独立域（一手工作论文，互补解释主证据）**。
- `https://lirias.kuleuven.be/retrieve/373254`（鲁利亚《forecast combination puzzle: simple theoretical explanation》）＋ `https://papers.tinbergen.nl/18069.pdf`（Tinbergen《Evolution of Forecast Density Combinations》）— **WebFetch/WebSearch 逐字快照**：方差分解式 + Smith&Wallis 三条结论 + Bates&Granger 最优权重正统 + equal-weight hard to beat。**第四～五域（理论论文/机构工作论文，交叉登记）**。
- **失败与降级如实登记**：Elliott & Liao 与 Tinbergen 两篇 PDF 仅取 WebSearch 索引摘要/页面逐字，未逐页核 PDF 全文（WebFetch 对 PDF 返回 non-text resource），按摘要口径登记；Bates & Granger 1969 原论文未直读，最优权重定义经 Tinbergen 转述；Smith & Wallis 2009 经 Qian 与 Lirias 转述，不冒充直读原论文。
- **判非**：窄串全库 `SKILL.md` 精确扫描 —— `combining for adaptation` / `combining for improvement` / `mAFTER` / `discard some` **全 0 命中**；`forecast combination puzzle` / `简单平均` 在 §九（r746 聚合器选型）已命中——故本轮**换道**取 §九未覆盖的「CFA/CFI 场景区分 + 估计误差互补论证 + mAFTER 把 SA 当候选」正交子面，不重述 §九「logit 单参数 vs 复杂加权/偏差校正与极端化分栏」。按 rules/07 四态判「**优＝加厚现有 `meta/pdi-forecasting`**」。TI 模块 r769(OI/EI/SI)/r768(AI/VI/DI) 六模块结论不复用；A/B 两轮结论亦不复用。豆包自留地 WB 0 落地。
- **未采纳**：AFTER/mAFTER 算法的逐步实现与损失界证明、CFA/CFI 的统计判别检验公式、Bates-Granger 协方差矩阵估计细节、密度组合的 linear opinion pool 展开 —— 属专项统计实现，不迁移为通用判据。

## 二十一、校准诊断不能被聚合评分替代：PIT 只是入口，条件校准才是硬门（PDI · r778C 2026-11-20 实拉，全文见 references/r778C.md）
### 21.1 ★严格适当评分只能排序系统、不证可信/校准：评分栏与校准诊断栏分列，评分排名不单独当可信证据（接 §7.1/§16）。
### 21.2 ★PIT 平坦/独立只是弱校准：U 形太窄/驼峰太宽/倾斜系统偏差，须按 horizon 与 regime 分层；弃 ECE 改 CORP(PAV+90%带)+MCB(零 iff 校准)+DSC 分力；校准声明须写明是哪一层。
### 21.3 ★按已发生高影响事件筛样本画 PIT 会让校准系统也显失准（forecaster's dilemma）：正解 cPIT `G(x)=[F(x)−F(t)]/[1−F(t)]`，且 cPIT≠普通 PIT 右侧 bins；条件校准轴另有分组损失 GL(p)，与 ECE 边际轴正交。
### r778C 来源与判非（arXiv2209+2108+omni+bohrium 四域逐字；全文见 `references/r778C.md`）｜**判重**：评分/校准诊断补正交子面，豆包自留地 WB 0 落地。

## 二十二、MCMC 收敛诊断：R-hat/ESS 是预测生产链的前置门禁（PDI · r782C 2026-11-20 实拉，全文见 references/r782C.md）

> R-hat split+rank-normalize 与 folded 取 max、bulk/tail ESS 三项达标、`lp__` 全局收敛、诊断只验失败不证收敛（Stan 官方逐字），全文见 `references/r782C.md`（30 行）。本节仅留路由，以该 references 为准。

## 二十三、多变量概率评分：ES 测整体、VS 测相关，两者互补不可只报一个（PDI · r786C 2026-11-20 实拉，全文见 references/r786C.md）

> ES=CRPS 高维推广严格适当但相关误设判别力有限、VS 显式测相关仅适当非严格、p 与 h_ij 事前冻结、DM 检验 + skill score 正向，全文见 `references/r786C.md`（34 行）。本节仅留路由，以该 references 为准。

## 二十四、pinball 评分与分位数交叉：单点分位不等于全分布，尾部外推不可信（PDI · r790C 2026-11-22 实拉，全文见 references/r790C.md）
> 逐字、四域来源与判非见 `references/r790C.md`；本节只留三条可执行判据。
### 24.1（r790C-1）★pinball 是分位严格适当尺：minimizer=条件 τ 分位、非对称惩罚 τ 与 1−τ、τ=.5 退化为 MAE 半；newsvendor 最优订量=`cu/(cu+co)` 分位，业务比率直接点名报哪个 τ。
### 24.2（r790C-2）★mean pinball 必配经验覆盖与气候基线 skill score：coverage gap>5pp 判系统偏差、quantile sweep 无明显极小说明瞄准了别的分位、skill≤0 不如气候态；结算栏写 τ+n+mean pinball+MAE/RMSE+经验覆盖+skill，单点分位好不代表全分布好（全分布转 §十 CRPS）。
### 24.3（r790C-3）★分位数交叉 q90<q80 会静默破坏下游 CRPS/覆盖：单调参数化/联合拟合优先、事后排序是权宜；极端分位无尾部数据即外推、不可与中心同置信度报；边际分位非联合分布、跨期决策要场景路径（§二十三）。
### r790C 来源与判非（MetricGate+PraveenTN+r-statistics+marketmaker 四域逐字；全文见 `references/r790C.md`）｜**判重**：pinball/分位数交叉本体 0 专节（§十仅点名），按四态判「增＝加厚现有」；豆包自留地 WB 0 落地，与 r789/r788/r787 九模块及 A/B 两轮不复用。

## 二十五、Split conformal 的构造与有限样本可认证上限（PDI · r794C 2026-11-22 实拉，全文见 references/r794C.md）
> 与 §十 r734A / §十一 r737C 分工：那两章管「覆盖率的评分（与宽度联合，Winkler/PICP）」与「保证的作用域（边际 vs 条件、子群覆盖）」；本节管「一个 conformal 预测集到底怎么构造、小样本能承诺到什么水平」——构造机制层，逐字与四域来源见 `references/r794C.md`。
### 25.1（r794C-1）★四步构造与 qhat 的 (n+1) 有限样本修正
训练/留出校准/取分位/纳入候选四步；非一致分数常用 1−P(真类)；qhat = ⌈(n+1)(1−α)⌉ 分位，(n+1) 项让覆盖保证 exact；exchangeability 使新样本在 n+1 个分数中秩均匀，落进前 α 比例的概率 ≤ α，故覆盖 ≥ 1−α（Ultralytics / Scixa 逐字）。
### 25.2（r794C-2）★小样本有可认证上限 n/(n+1)：数据撑不住的水平 conformal 拒绝承诺
n=8 残差排序 {0.2,0.3,0.4,0.5,0.6,0.8,0.9,1.1}，α=0.125 时 k=⌈9×0.875⌉=8、q̂=1.1、区间 ŷ±1.1 覆盖≥87.5%；要 90% 需 k=9>n 故区间无界，最大可认证 8/9≈0.889；要 95% 须 n≥19。conformal 不承诺数据支撑不了的水平，这是诚实特性不是缺陷（Scixa 逐字）。
### 25.3（r794C-3）★坏预测器付宽度不付有效性；conformal set ≠ 置信区间/置信分数/温度校准
「A bad predictor pays in the width of the set, never in the validity of the coverage」——保证把模型无知从正确性换算成集合大小；所有有效方法都达到目标覆盖，竞争在集合多小。set size 是信号：APS/RAPS 用累计概率让集合随难度变、CQR 在噪声大处变宽、Mondrian 每类单独 qhat。三类区分：置信分数是无保证的单数；温度缩放改善分数匹配但不自带覆盖；统计置信区间描述总体参数（如均值）的不确定性，conformal 集描述单个新结果落在何处。校准集须来自部署数据且漂移时刷新，否则 exchangeability 不成立（Ultralytics 逐字）。
### r794C 来源与判非（逐字、四域来源见 `references/r794C.md`）｜**判重**：split 构造（qhat 修正/可认证上限/三类区分）在 PDI 本体 0；§十 r734A 管 width×coverage 评分、§十一 r737C 管边际 vs 条件覆盖作用域，本条补构造机制层，明确交叉引用不重述；豆包自留地 WB 0 落地，与 r793/r792/r791 九模块及 A/B 两轮不复用。

## 二十六、层级预测协调：分别预测各层会加总不一致，协调是投影不是归一化（r795M · 全文下沉）

> `SGS=S` 与 `ỹ=SGŷ` 一致性判据、OLS/WLS/MinT/MinT-shrink 按 W 结构分族、概率协调须验分布线性约束、FPP3 + JASA 114(526) + arXiv:2103.11128 三一手逐字与判非（含抓错论文登记），全文见 `references/r795M_层级协调.md`。本节仅留路由，以该 references 为准。

## 二十七、校准诊断：可靠度图读方向、ECE/MCE 与 held-out 分箱稳健性（r796M · 全文下沉）

> `conf_b`/`acc_b` 分箱方向判据、`ECE=Σ(n_b/N)|acc−conf|` 与 `MCE=max|acc−conf|` 同时报、Murphy 三项 `REL−RES+UNC`、分箱数敏感性 M∈{10,15,20} 与 scikit-learn/Nixon2019/Guo2017 一手逐字与判非，全文见 `references/r796M_校准诊断.md`（25 行）。本节仅留路由，以该 references 为准。

> Croston/SBA/TSB 三独点（两分量分解·ADI/CV²四象限·TSB与MASE/RMSSE口径）全文见 `references/r799C_Croston间歇需求.md`（17 行）。本节仅留路由，以该 references 为准。

## 二十九、ETS 指数平滑状态空间：把点预测升级为可自动选模+给区间的统一框架（r803C · 全文下沉）

> E/T/S 三成分 30 变体与 α/β/γ 约束、状态空间化带来的似然/AIC 自动选模/预测区间、ETS vs ARIMA 靠滚动起点 CV 选型与残差诊断，全文见 `references/r803C_ETS指数平滑状态空间.md`。本节仅留路由，以该 references 为准。

## 三十、CUSUM 累积和变点预警（r808C · 全文下沉）

> 累积偏差 `S_m=Σ(x̄_i−μ̂_0)` 把 ≤2σ 小偏移攒成信号、k/h 双侧递推与 ARL 表、报警时刻≠变点时刻，全文见 `references/r808C_CUSUM变点预警.md`。本节仅留路由，以该 references 为准。

## 三十一、Prophet 分解预测（r812C · 全文下沉）

> `y(t)=g(t)+s(t)+h(t)+ε_t` 的 GAM 式曲线拟合、三组件与 Simulated Historical Forecasts 诊断，全文见 `references/r812C_Prophet分解预测.md`。本节仅留路由，以该 references 为准。

## 三十二、GARCH 波动率预测：条件方差自己随时间变，先修均值方程再谈聚集（PDI · r815C 2026-11-27 实拉，2 独立域一手交叉，3 独点；全文见 `references/r815C_GARCH波动率预测.md`）

§r812C Prophet 管可解释曲线拟合、§r803C ETS 管状态空间点预测+区间、§r758C 管加权评分是否保适当性；本章管**方差本身的时间动态**——条件方差递推决定了预测区间宽度与 VaR/ES，而非均值点预测。
**独点1 先辨真伪再建模**：看起来像波动率聚集，可能只是均值方程漏了结构断点——均值跳变而模型仍假设恒定，跳后回报被当成一连串大冲击，平方后伪装成持续高波动。故**先把均值方程建到残差白噪声**，再对残差平方做 ARCH 效应检验。ARCH 对 ε_t² 拟合 AR、GARCH 拟合 ARMA；GARCH(1,1) `σ_t²=ω+α₁ε_{t−1}²+β₁σ_{t−1}²`（ω>0、α₁,β₁≥0、α₁+β₁<1 弱平稳），长期方差 `ω/(1−α−β)`，α+β 是波动率持久性，近 1 时冲击衰减极慢。β 项一参数承载对所有过去冲击的无限递减记忆，是 GARCH(1,1) 常胜高阶 ARCH 的简约性来源。
**独点2 四道检验与估计定阶不可混**：①对 ε̂_t 做序列相关检验判均值方程充分；②对 ε̂_t² 做 Q 检验判 ARCH 效应（IBM 日收益 Q(12)=726.34/p≈0）；③估计后对标准化残差 v̂_t 做 Q 检验判均值方程；④对 v̂_t² 做 Q 检验判波动率方程。Engle LM：辅助回归 `ε̂_t²=α₀+Σαᵢε̂_{t−i}²`，`LM=T·R² ~ χ²(q)`，q 按 ε̂² 的 PACF 定。因非线性用 QMLE（正态似然即使 v_t 非正态仍大样本一致但不有效）；厚尾改 Student-t 并估自由度（IBM 案例峰度 7.98→t 分布 df≈5.8、AIC −5.542→−5.628）。定阶试 GARCH(2,1)/(1,2)，出现负 ARCH 系数或不显著高阶系数即退回 (1,1)——EViews 不自动施正性约束须人工查。
**独点3 预测与不防**：一步 `σ_{t+1}²` 在信息集 F_t 内已知；多步递推 `E_t(σ_{t+j}²)=α₀+(α₁+β₁)E_t(σ_{t+j−1}²)` 收敛到无条件方差；区间 `ŷ_{t+1}±1.96σ̂_{t+1}`，标准化残差服从 t 时临界值按估出的自由度取分位。GARCH(1,1) 基于平方残差对冲击**符号不敏感**（+2% 与 −2% 同效），杠杆效应须 EGARCH（对 log σ² 建模自动保正，γz_{t−1} 项，γ<0 时负冲击推高未来波动）或 GJR；波动率建模改变的是区间与风险测度，不替代均值方向预测。与 §r754C 多步策略、§r762C 回测防泄漏分工。
**来源与判非**：`https://aipm.ac/business/14-financial-econometrics/04-volatility-modeling-arch-and-garch`（WebFetch 200 全文逐字：波动率聚集/方差方程与约束/四检验/QMLE/模型诊断/定阶/一步与多步预测/EGARCH·GJR 扩展）· `https://scipedia.bohrium.com/sciencepedia/feynman/keyword/garch_model_estimation`（WebFetch 200 全文逐字：三成分/祖母比喻/持久性/长期方差 ω/(1−α−β)/EGARCH 方程/标准化残差验证/异常检测跨域）· 百度百科与 MBA 智库 WebSearch 逐字交叉（Engle 1982 ARCH / Bollerslev 1986 GARCH / GJR 1989 / EGARCH 1991）。判重：全库 SKILL.md 对 `GARCH`/`条件异方差`/`波动率聚集`/`ARCH 效应` 0 专节（仅 wb-context-compressor 波动率注入时机、vi-fact-verification Bland-Altman 异方差一句，均异命题），豆包自留地 WB 0 落地。

## 三十三、CausalImpact 反事实预测：没有随机实验时，把「干预未发生」的响应拟出来再结算（PDI · r817C 2026-11-28 实拉，3 独立域一手交叉，3 独点；全文见 `references/r817C_CausalImpact反事实预测.md`）

§r812C Prophet 管趋势/季节曲线拟合、§r815C GARCH 管条件方差与区间、§r762C 管回测防泄漏；本章管**观察数据里怎么做因果归因**——用未受干预的对照序列拟合结构时间序列，预测 post 期反事实，观测减预测得因果效应。
**独点1 模型与三类优于 DiD 的能力**：Brodersen et al. 2015《Annals of Applied Statistics》9(1):247-274 逐字用 diffusion-regression state-space model 预测「synthetic control that would have occurred had no intervention taken place」，MCMC 后验；相对经典 difference-in-differences 的三增量=(i)影响随时间的演化 (ii)全贝叶斯纳入经验先验 (iii)灵活容纳 local trends/seasonality/时变协变量影响（合成控制）。实测场景=在线广告对 search-related site visits 的影响，R 包 CausalImpact 为实现。
**独点2 结构分量与结算口径**：输入=响应+一组**自身未被干预**的对照序列；pre 期训练、post 期响应置 NA 预测反事实；local level 高斯随机游走 `prior.level.sd` 默认 0.01（拿不准用 0.1 但区间可能过宽）、`nseasons=7` day-of-week 且接口**只支持一个季节**、`dynamic.regression=TRUE` 与时变 level/trend 同用常 overspecification；`standardize.data=TRUE` 用 pre 期矩标准化=经验贝叶斯且线性变换不变。三图=数据+反事实 / **pointwise** 效应 / pointwise 累加的**cumulative** 效应；`summary()` 的 **Average** 是 post 期时间平均、**Cumulative** 是逐点求和——只流量型（clicks/sales）适合累计，存量型（订阅数/股价）不能跨时相加须只画 original+pointwise；示例真值 10、观测 99 vs 预期 89、95% posterior interval [9.8,11] 不含 0 判因果效应。
**独点3 强假设与 placebo 自检**：官方逐字「valid conclusions require strong assumptions」——对照序列**必须未被干预**（污染则低估/高估甚至假阳性）、pre 期建立的协变量关系在 post 期保持稳定；检查=逐条论证协变量未受影响+画全部协变量视觉 sanity check+「running CausalImpact() on an imaginary intervention」假干预期应**无显著效应**；先验（尤其 `prior.level.sd`）须显式列出告知受众；响应列可 NA、**协变量列不可 NA**。不防结构突变/干预溢出/先验误设、不等于随机实验内部效度、不给 conformal 式有限样本覆盖保证。判重全库 `CausalImpact`/`BSTS`/`反事实预测` 0 命中（TI 因果森林/CATE 异命题），豆包自留地 WB 0 落地。
**来源**：Google Research pub41854 官方摘要（WebSearch 逐字，WebFetch 本地回退禁用如实登记）+ Project Euclid IMS 官方摘要（WebSearch 逐字，WebFetch Incapsula 拦截如实登记）+ Google CausalImpact 官方 README 与 vignette raw GitHub（WebFetch 200 全文逐字）。

## 三十四、ARIMA / Box-Jenkins：用自相关结构建模，与 ETS 互补而非包含（PDI · r820C 实拉；全文见 `references/r820C_ARIMA_BoxJenkins.md`）

`φ(B)(1−B)^d y_t=c+θ(B)ε_t`，p/d/q；d 用 KPSS 定、过度差分引入伪自相关；p,q 均正时 ACF/PACF 失效须 AICc 网格；Box-Jenkins 三阶段（识别/估计/诊断，残差 portmanteau 自由度 ℓ−K）；区间偏窄不含参数变异。三独点全文见参考文件。

## 三十五、MIDAS 混频抽样回归：高低频不等频时别先压到低频（PDI · r823C 实拉；全文见 `references/r823C_MIDAS混频预测.md`）

MIDAS 属分布滞后家族非 ARIMA 频率变体：`Y_t=β0+B(L^{1/m})X_t^{(m)}+ε_t`，m=高频倍数；函数化约束把参数 d 降到 q 但需 NLS/QMLE（简约不免费）。报「用了 MIDAS」写五件=参照频率+m/权重函数/jmax/估计方式/混频对齐缺失。三独点全文见参考文件。

## 三十六、Theta 方法（PDI · r825C 2026-11-29 实拉；全文见 `references/r825C_Theta方法.md`）

两条 theta 线等权平均，后验等价 SES+半斜率漂移（drift=b/2 刻意阻尼）；statsmodels 五步含季节检验与分解。3 独点全文见参考文件。

## 三十七、EVT 极值理论：块最大值 GEV 与超阈值 GPD 两条采样路径（PDI · r827C · 全文见 `references/r827C_EVT极值理论.md`）

两条路径：Block Maxima 取每块最大→GEV（每块只用 1 值丢尾部信息）；POT 取超阈值 u 的超出量→GPD。形状参数 c 定尾部分族，阈值稳定性须诊断；渐近结论 "as n becomes large"，尾部外推无有限样本覆盖。3 独点全文见参考文件。

## 三十八、Holt-Winters 季节指数平滑（PDI · r830C 2026-11-29 实拉；全文见 `references/r830C_HoltWinters指数平滑.md`）

level+trend+seasonal 三式递推；加乘判据看季节波动是否随水平变，误选致区间失真。3 独点全文见参考文件。

## 三十九、协整与 VECM：I(1) 序列长期均衡由 Π=αβ′ 承载，Johansen 定秩（PDI · r832C · 全文见 `references/r832C_协整与VECM.md`）

选型（I(0) 水平 VAR / I(1) 不协整差分 VAR / I(1) 协整 VECM）、Johansen trace 与 max-eigen 逐级定秩、α/β 识别归一化与诊断四件全文见参考文件。

## 四十、DeepAR 概率预测：多条相关序列共用一个全局模型直接输出分布参数（PDI · r834C · 全文见 `references/r834C_DeepAR概率预测.md`）

自回归 LSTM 反馈隐状态、直接输出分布全部参数、极大似然无需推断；ancestral sampling 联合路径、冷启动、异质尺度 ν_i 缩放三独点全文见参考文件。

## 四十一、高斯过程回归预测（GPR）：核按结构分解，结算要分清函数后验与观测后验（PDI · r836C 2026-11-30 实拉，2 独立域官方一手全文交叉，3 独点；全文见 `references/r836C_高斯过程预测GPR.md`）

§r803C ETS 自动选模、§r820C ARIMA 建自相关、§r834C DeepAR 输出分布参数；本章管**核协方差定义分布、 posterior 给均值与不确定性**。

**独点1** `model(test_x)` 是函数后验 `p(f*|x*,X,y)`（模型不确定性），`likelihood(model(test_x))` 才是含观测噪声的后验预测 `p(y*|x*,X,y)`；`confidence_region`=±2σ 不是有限样本覆盖保证。超参走边际对数似然 Type-II MLE，`return_std` 与 `return_cov` 互斥。
**独点2** Mauna Loa CO2 官方核分解=长期趋势 `50²·RBF(50)` + 季节 `2²·RBF(100)·ExpSineSquared(periodicity=1,fixed)`（locally periodic）+ 不规则 `0.5²·RationalQuadratic` + 噪声 `0.1²·RBF(0.1)+WhiteKernel(0.01², bounds 1e-5..1e5)`；只减均值且 `normalize_y=False` 保 ppm 语义。拟合后 ≈45ppm/52 年趋势、2.6ppm/90 年衰减季节、白噪声 0.04ppm。
**独点3** 报「用了 GP 预测」写四件=核分解/噪声项与边界/超参学习口径/外推区间随视界如何变且用哪个后验结算。边界=核结构来自假设非自动发现、外推区间依赖平稳性、大数据精确 GP Cholesky 成本上升；与 §r794C conformal（有限样本覆盖）、§r827C EVT（尾部）、§r812C Prophet（分解拟合）分工。
**来源与判非**：scikit-learn 1.9.1 官方 CO2 GPR 示例 + GPyTorch 1.15.2 官方 Regression Tutorial（均 WebFetch 200 全文逐字；GPML 第 2 章 PDF 本地回退禁用如实登记）。全库 0 机制专节；豆包自留地 WB 0 落地，按「增＝加厚现有」0 新建。

## 四十二、TFT 时序融合 Transformer：多视界分位预测 + 内置可解释性（PDI · r838C 2026-11-30 实拉，2 独立域一手全文逐字交叉，3 独点；全文见 `references/r838C_TFT时序融合Transformer.md`）

§r834C DeepAR 全局自回归采样路径、§r836C GPR 核后验、§r750C 层次预测加总一致；本章管**直接多视界分位预测 + 内置可解释性**（全库 0 命中）。

**独点1** 三类输入=static covariates（时间不变）/ observed inputs $\bm{z}_{i,t}$「can only be measured at each step and are unknown beforehand」/ known inputs $\bm{x}_{i,t}$「can be predetermined (e.g. the day-of-week)」——**只有已知输入能跨预测窗**；分位公式 `ŷ(q,t,τ)=f(q,τ,y_{t−k:t},z_{t−k:t},x_{t−k:t+τ},s)` 直接输出 τ∈{1..τ_max} 各视界第 q 分位（10/50/90），输出层对 decoder 做线性变换。把仅历史观测变量误当已知未来即前视泄漏——这是 TFT 落地第一判据。
**独点2** 五组件（逐字）：① GRN 门控 `GRN_ω(a,c)=LayerNorm(a+GLU_ω(η1))`，GLU「potentially skipping over the layer entirely if necessary」——小/噪声数据走浅路径；② instance-wise Variable Selection Networks，`v_χt=Softmax(GRN(Ξ_t,c_s))` 加权各变量并去噪；③ 四个 Static Covariate Encoders 出 `c_s/c_c/c_h/c_e`，后两者初始化 LSTM 的 cell/hidden state；④ LSTM encoder-decoder 局部处理 + **可解释多头注意力**（各头「share values ... and employ additive aggregation of all heads」，注意力权重才能聚合为单一可解释矩阵）+ causal mask 只看过去；⑤ 分位区间输出。
**独点3** 可解释三用途（跨全数据集聚合而非单例）=VSN 权重看变量重要性（Retail 上 item/store number 与促销/假日权重最大）/ 固定 lag 注意力看持续季节（电力交通 24h 日模式）/ 注意力分布距离 `dist(t)>0.3` 标 regime（2008 高波动期模式偏移）。实证 TFT 全数据集最优，中位「7% lower P50 and 9% lower P90 losses」vs 次优（Electricity 0.055 vs DeepAR 0.075 +36%、Retail 0.354 vs MQRNN 0.379），消融时间组件影响最大。边界=分位 loss 非有限样本覆盖保证、注意力是聚合洞察非因果、成本随 τ_max 增长。报四件=三类输入可得性切分 / 分位集合 / 可解释落地方式 / 数据规模与门控需求。
**来源与判非**：arXiv:1912.09363 原论文 ar5iv/html/pdf 全文（WebFetch 200 全文逐字）+ arXiv:2405.08293 机场延误应用（三类输入优势 / 回看 8 步预测 16 步，WebFetch 200 逐字）。与 DeepAR 自回归路径、Prophet 分解拟合、GPR 核后验、conformal r794C（有限样本覆盖）分工。豆包自留地 WB 0 落地，按「增＝加厚现有」0 新建。

> 历史条目（r851A PELT / r864B Conformal / r877C 加权区间调度+最优停止 / r880C 粒子滤波SMC / r885C 卡尔曼KF / r889C 临界慢化 / r892C STL / r894C TBATS / r896C 灰色GM(1,1) / r003 下沉）已下沉 `references/knowledge-base.md` 或对应全文文件，零丢失。

## r939C · 预警工程四条：结构化 finding · severity 与 category 正交 · detect/repair 分离 · 修复后定向复检（来源：OpenClaw 官方《Structured health check contract》`docs.openclaw.ai/cli/doctor/health-contract`，2026-11-18 实拉，237,642 B / hash `aafe2be28bc3`；同站 `automation/cron-jobs/troubleshooting` 253,694 B / `01b595589fbe` 为旁证，无新增独立点）（全文下沉 `meta/pdi-forecasting/references/r908C_down_capacity.md`，零丢失）
## r945C · 容量预测五条：额度按"面/键/并发"建模 · 错误形状决定可预测性 · 只算错的不算对的 · 优先级只是有界抢跑 · 合并看准入生命周期（来源：OpenClaw 官方《Rate limiting》`docs.openclaw.ai/gateway/security/rate-limiting.md` 13,490 B / `327af7244423` +《Command queue》`docs.openclaw.ai/concepts/queue.md` 31,190 B / `b3d7e7378044`，2026-11-18 实拉）

- **（r945C-1）容量预测先把"面 → 额度 → 键 → 可否配置"列成表**：各面独立、各有各的键——未认证 WS 握手 **128 个并发槽/客户端 IP**（"a concurrent handshake budget, **not** a requests-per-minute limit"）；失败鉴权 **10 次/60s → 锁 5 分钟**（键是 IP + 凭据类别）；Webhook `/hooks` **20 次/60s → 锁 60s**；控制面写 RPC **30 次/60s/每方法**（键是方法+设备+IP）；ACP 会话创建 **120/10s**（键是 translator 实例）；重启 **30s 冷却**（键是进程）。→ 判据：**把并发预算当速率预算算，预测必错**；建模前先回答"它数的是并发还是每分钟"。**提升层**：工作流（预测建模）。
- **（r945C-2）能不能预测"多久恢复"，取决于错误里有没有可算的量**：超握手预算返回 **HTTP 503 `Too many unauthenticated sockets`，且不带 `Retry-After`**；而鉴权锁返回 `AUTH_RATE_LIMITED` + `retryAfterMs`（示例 297000）+ `recommendedNextStep: "wait_then_retry"`。→ 判据：**有 `retryAfterMs` 的可以给出明确时间，没有的只能给退避+错峰方案**；对无 `Retry-After` 的 503 编一个等待秒数就是编造。**提升层**：模型（预测精度）。
- **（r945C-3）只算"错的"不算"对的"，而豁免要按路径逐条核**：只有**错凭据**消耗预算——缺失凭据（根本没带 token）与成功鉴权都不算；成功鉴权一般重置该凭据类计数，但**device token 成功不会清掉 shared-secret 的失败**（反之亦然）；环回默认豁免，但**带浏览器 `Origin` 的 WS 路径上环回豁免永远关闭**（"a malicious page in a local browser is still an untrusted client"），且从环回地址来时按**页面 origin** 记失败。→ 判据：**预测攻击面要问"哪条路径没有豁免"**；"本机所以安全"在带 Origin 的请求上不成立。**提升层**：模型（边界假设）。
- **（r945C-4）优先级只给"有界抢跑"，且两个队列计数不可混用**：lane-aware FIFO 每条 lane 有并发上限（未配置默认 1；`main` 用 `max(8, CPU 并行度*4)`；普通子代理每个父会话 8；Swarm collector 每组 32）；优先级是**有界领先**——前台最多超前正常任务 **15s**、后台 **30s**，超过之后"newer foreground arrivals cannot keep passing the older work"；**运行中的轮次从不被抢占**；`queueAhead` 记的是**入队时积压、不是准入顺序预测**；会话可以 `queueDepth=0` 却仍在等——**会话信箱深度与全局 lane 占用是两个计数**。→ 判据：**估完成时间 = 积压 + 并发上限 + 有界抢跑**，把优先级当无限插队必然低估；报"没在排队"之前先确认用的是哪个计数。**提升层**：工作流（延迟预测）。
- **（r945C-5）合并/丢弃策略要显式，且"能不能合"取决于准入生命周期是否独占**：默认 `mode: "steer"`、`allowCollaborativeSteering: true`、steer/followup/collect 有 **500ms debounce**、`cap: 20`、`drop: "summarize"`；`collect` 只能把**共享路由、授权、执行设置且没有独立独占准入生命周期**的消息合并成**一个** followup 轮；而**durable ingress 渠道（Discord、Telegram）上 `collect` 退化为 `followup`**——每条消息独占准入生命周期，"so one source cannot commit before another rejects a combined turn"。→ 判据：**独占生命周期的批次不许合**，硬合会出现"一半已提交、一半被拒"；预测吞吐也要按**退化后的真实行为**算，而不是按配置字面。**提升层**：工具（策略参数）。（全文下沉 `meta/pdi-forecasting/references/r908C_down_capacity.md`，零丢失）
- **（r950C-5）自动恢复必须写清"不救什么"**：`CI Boat Recovery` 只处理**第一次尝试中、唯一失败的工作负载作业停在 Boat runner setup**（带 sandbox-start plan-limit 注解）的情形：**重新核对当前同仓库 PR/分支头**后，请求**一次**失败作业重试；**不重试真实测试失败、被取消的运行、被取代的头，也不重试第二次尝试**；恢复工作流**只读 GitHub 元数据、从不 checkout 失败运行的代码**。→ 判据：**重试规则要有排除清单**；否则自动恢复会把真失败洗成"基础设施抖动"，预测的失败率也会被系统性低估。**提升层**：工作流（故障处置）。

## r1117B · 多 agent 预测聚合（几何均值赔率 + extremizing，α 由独立性定）（全文见 references/knowledge-base.md 对应 §r1117B）
## r898C · Mann-Kendall + Theil-Sen 稳健趋势检验：非参数判单调趋势、中位斜率给速率（PDI · 2026-12-07 实拉，2 独立域一手交叉，3 独点；全文见 `references/r898C_MannKendall趋势检验.md`）
- **★MK 不要求正态但要求独立**：基于秩、有同值/离群值优于参数 OLS；S=ΣΣsign(yj−yi)，Var(S)=[n(n−1)(2n+5)−Σtp(tp−1)(2tp+5)]/18（忽略同值修正会抬高 p 值降功效），连续性修正 Z；N>10 用正态、N≤10 要精确分布。正自相关会在无趋势时报显著正趋势→先查 lag-1 自相关，走预白化（Von Storch PWMK，AR(1) 去 lag-1）或方差膨胀；聚合到月/季不保证去自相关且受 MTUP 影响；季节性走 Hirsch 1982 seasonal MK。
- **★Sen 斜率与置信区间**：β̂=median{(yj−yi)/(tj−ti)}，截距取 yi−b·xi 中位数；正态下约 OLS 95% 效率但远更抗离群；CI 由有序成对斜率的秩分位数导出、用 Var(S) 定秩（分布无关推断）。统计显著≠实际显著→同时报 Theil-Sen 中位斜率与相对均值变化百分比。
- **★边界与分工**：样本需求随显著性水平/幅度/方差变（某研究 power0.9 时方差0.08 约50、方差1.7 约400）；确定趋势去趋势、随机趋势差分，用错有偏；不替代变点（Bayesian change point/CUSUM）与季节分解（STL）。报四件=lag-1 自相关与预白化 / 季节与同值修正 / 斜率+CI+实际变化百分比 / 与变点·STL·平稳性分栏。与 §r889C 临界慢化、§r896C GM(1,1)、§r892C STL 异命题。
- 来源：MetricGate《Climate Trend Analysis》官方全文逐字（公式与 R 代码）+ Copernicus AMT amt-2020-178 与法国科学院 Comptes Rendus 两独立域交叉，2026-12-07；Copernicus PDF 直链本地回退禁用如实登记。（全文下沉 `meta/pdi-forecasting/references/r908C_down_capacity.md`，零丢失）

## r902C · 小波多分辨率分析预测：把序列拆成近似与细节，各级独立预测再重构（PDI · 2026-12-07 实拉，2 独立域一手交叉，3 独点；全文见 `references/r902C_小波多分辨率预测.md`）
- **★分解机制=逐级高通/低通，末级近似 + 全级细节**：《计算机研究与发展》WDMPM 逐字「每级分解都将上一级得到的近似系数进一步分解为新的近似系数与细节系数，以实现对时序数据更深层次的表征分析」，D(Xᵀ,ψ,m)={X^(m)_A, X^(m)_D, X^(m−1)_D, …, X^(1)_D}；关键取舍「仅保留最终级 m 的近似系数序列，所有级别的细节系数序列均被保留用于后续建模」——低级近似是高级近似的冗余中间态。每条系数序列走**独立分支**，「共有 m 个细节系数序列和 1 个近似系数序列，共构建 m+1 个多元系数序列分支」；重构「采用与分解阶段相同的母小波基函数 ψ，通过逆离散小波变换将上述多尺度预测系数融合，生成统一长度的重构序列」，末了实例反归一化恢复原尺度，形成分解→预测→重构闭环。
- **★为什么要分解=时频紧支撑 vs 傅里叶全局压缩**：海南大学 UniWave（IEEE TII）官方逐字「传统的频域分析方法（如傅里叶变换）虽能提取周期性信息，却会丢失关键的时序定位信息，难以适应非平稳的工业动态」「小波变换在时域和频域均具有紧支撑特性，能够在保留频率信息的同时精确定位时序位置，从而有效适应工业流数据中频漂、突变等非平稳行为」；WDMPM 中文侧「将趋势与细节显式解耦，从而克服了 CNN 建模尺度固定以及 Transformer 类方法对多尺度结构隐式学习的局限」「解决了频域方法因全局压缩导致局部细节分辨率下降的问题」。分解前做逐样本可逆实例归一化（UniWave 的 RevIN）缓解分布偏移，各尺度分量滑窗切 Patch 聚焦短时波动/骤升等局部事件（Wavelet Patch），避免局部信息在全局聚合中被稀释。
- **★边界与常见错法**：WDMPM 贡献逐字批评「现有基于小波变换时序预测方法将小波系数简单拼接或仅保留近似分量的做法」——只留近似或拼接各系数丢掉尺度解耦意义，必须完整保留各级细节并分别处理、用可学习融合强调最有信息量的时频尺度。分解级数 m 与母小波 ψ 是必报超参（WDMPM 原文仅以符号给出、未在参数设置节披露具体取值，如实登记；WT 滤波器设计取决于所选小波基）。报四件=分解级数 m 与小波基 ψ/近似与细节的保留策略/各分支模型与融合方式/是否用同一 ψ 逆变换重构并反归一化。不防什么=不给有限样本覆盖保证（§r794C conformal）、不替趋势（§r898C）、变点（§r808C/§r851A）与临界慢化（§r889C）判定、频域全局压缩仍损局部。
- 判非：TFT 节（r838C）判重逐字对 `N-BEATS`/`Informer`/`Autoformer` 0 命中，小波此前仅在 r889C 作去趋势配套词出现、PDI 本体无专节；与 §r892C STL（加法分解工具、非预测）、§r894C TBATS（傅里叶谐波季节）、§r838C TFT（隐式学多尺度）、§r820C ARIMA（同频自相关）分工。豆包自留地 WB 0 落地。
- 来源：《计算机研究与发展》《基于小波分解与多尺度分块混合的多元时序预测》（WDMPM，crad.ict.ac.cn 官方页）WebFetch 200 全文逐字（§2.3 小波分解/§2.5 小波重构/摘要/引言/贡献/参数设置）+ 海南大学计算机学院官方新闻《UniWave: A Multi-Scale Wavelet Model for Long-Term Time Series Forecasting》(IEEE TII) WebFetch 200 全文逐字（多尺度分解/时频紧支撑/RevIN/Wavelet Patch/TME/七数据集实证），2026-12-07；IEEE Xplore 原文直链未取如实登记。


## r904C · PatchTST 分块时序 Transformer：把单点变 patch token，让 Transformer 重新赢过线性模型（PDI · 2026-12-08 实拉，3 独立域一手交叉，3 独点；全文见 `references/r904C_PatchTST分块时序预测.md`）
- **★两关键设计（摘要逐字）**："(i) segmentation of time series into subseries-level patches which are served as input tokens to Transformer; (ii) channel-independence where each channel contains a single univariate time series that shares the same embedding and Transformer weights across all the series." 动机="a single time step does not have semantic meaning like a word in a sentence"故抽局部语义。Nie/Nguyen/Sinthong/Kalagnanam（Princeton+IBM），arXiv:2211.14730，ICLR 2023。
- **★patching 三重收益 + 对线性模型挑战的回应**：逐字"local semantic information is retained ... attention maps are quadratically reduced given the same look-back window ... model can attend longer history"；引言点出 Zeng et al.2022"a very simple linear model can outperform all of the previous models"挑战 Transformer 有用性，PatchTST 即回应。官方 README：PatchTST/64 比最佳 Transformer 基线 MSE 降 21.0%/MAE 降 16.7%，优于 DLinear；Traffic 案例带 patch L=96 用 40s vs 不带 patch L=336 用 100s（40×）。自监督 masked 预训练微调超监督、跨数据集迁移 SOTA。
- **★工程口径 + 报四件**：HuggingFace PatchTSTConfig=num_input_channels 1/context_length 32/patch_length 1/patch_stride 1/num_hidden_layers 3/d_model 128/num_attention_heads 4；distribution_output∈{student_t,normal,negative_binomial}、loss∈{mse,nll}（点预测 vs 参数化分布）；past_observed_mask 显式标缺失。报四件=patch_length 与 stride/是否通道独立共享权重/监督还是自监督迁移/loss 口径与缺失掩码。边界=patch 是归纳偏置非万能、极短序列收益有限、分布头不给 conformal 有限样本覆盖（§r794C）、通道独立放弃显式跨通道依赖（与 §r838C TFT 的 VSN/注意力分工）。与 §r902C 小波（显式时频分解+多分支重构）、§r838C TFT（三类输入+门控+分位）、§r834C DeepAR（全局自回归 LSTM）、§r820C ARIMA/§r803C ETS/§r830C HW 异命题；全库 0 专节、豆包自留地 WB 0 落地。
- 来源：arXiv:2211.14730 摘要与 PDF 全文 WebFetch 200 逐字 + GitHub 官方实现 yuqinie98/PatchTST README + HuggingFace Transformers PatchTST 文档 WebFetch 200 逐字 + Google Scholar 著录（被引 7799）交叉，2026-12-08。


## r906C · N-BEATS / N-HiTS 神经基展开预测：纯 MLP 双残差堆叠，可解释性几乎免费（PDI · 2026-12-08 实拉，≥2 独立域一手交叉，3 独点；全文见 `references/r906C_NBEATS与NHITS.md`）
- **★N-BEATS 双残差堆叠 + 两配置（Edgepedia 逐字）**："a deep neural architecture for univariate time series point forecasting, built from deeply stacked fully-connected blocks with backward and forward residual connections, using no recurrence, convolution, or attention."（Oreshkin et al. 2019 arXiv:1905.10437 / ICLR 2020）。每块出两组系数：一组投影基函数成**回推 backcast**（输入重构）、一组成**预测 forecast**贡献；回推从输入减去留残差给下一块，最终预测=各块预测之和。N-BEATS-G 不用任何时序专用组件仍强（"残差块等基本构件本身足以解决广泛预测问题"）；N-BEATS-I 固定基（低阶多项式趋势栈先跑→谐波季节栈）自然分解趋势+季节，与 STL 同类但架构产生，局限=解释"怎么组成"非"为什么"、分解随多项式阶数上限变。M3/M4/TOURISM 相对统计基准 +11%、相对 M4 冠军 +3%；两配置准确率差距通常很小→可解释性几乎免费。
- **★N-HiTS 多速率采样 + 分层插值（Nixtla 官方逐字）**："an MLP architecture with multi-rate processing for long-horizon forecasting, 50x faster than Informer."（Challu et al. AAAI 2023）。保留双残差栈，加两信号处理思想：① 每块 MaxPool 不同子采样输入、kernel 跨栈递增滤高频聚焦低频；② 每块在低分辨率预测、插值重建完整时程，跨栈表达比递增。"improved accuracy by 25% on ... the Informer, while being 50x faster"（Edgepedia 另记平均 +20%/50× 口径略异如实登记）；消融中 N-BEATS-I 固定正弦/多项式基是"对长时程预测有害的归纳偏置"。Nixtla 默认 `n_pool_kernel_size=[2,2,1]`/`n_freq_downsample=[4,2,1]`/`pooling_mode=MaxPool1d`/`interpolation_mode=linear`/loss MAE。NBEATSx 加外生变量，电价预测相对原始 +近 20%。
- **★报四件 + 分工 + 不防**：报四件=配置（G/I/N-HiTS/NBEATSx）/是否趋势季节栈及多项式阶数与谐波/长时程多速率与插值参数/单变量无协变量是否满足（有已知未来输入换 §r838C TFT）。不防=不给有限样本覆盖（§r794C）、不做变点（§r808C/§r851A）与趋势显著（§r898C）与临界慢化（§r889C）、长时程 N-BEATS-I 固定基有害、单变量无法用外生解释。与 §r838C TFT（门控分位+可解释）、§r902C 小波（时频分解多分支）、§r904C PatchTST（patch token 通道独立）、§r834C DeepAR（全局自回归 LSTM）、§r820C ARIMA/§r803C ETS 异命题——N-BEATS 家族纯 MLP+双残差+基函数展开，不用注意力/循环；DLinear/NLinear 一层线性层长时程优于多数 Transformer，重申"简单线性/MLP 难超越"。
- 来源：Edgepedia 中英双词条《N-BEATS》全文 WebFetch 200 逐字（11 条原始文献著录）+ Nixtla neuralforecast 官方 NHITS 模型文档全文 + GitHub ml-is-all-you-need N-HiTS 笔记 + CSDN 论文阅读 + Google Scholar 著录交叉；均 2026-12-08。全库 N-BEATS/N-HiTS 仅 r838C/r902C 判非词面 0 专节、豆包自留地 WB 0 落地。

## r908C · Chronos 时序基础模型：把数值量化成 token，用语言模型做零样本概率预测（PDI · 2026-12-08 实拉，≥2 独立域一手交叉，3 独点；全文见 `references/r908C_Chronos时序基础模型.md`）
- **★机制与预训练（arXiv:2403.07815 摘要逐字，Ansari 等 Amazon，2024-03-12 v1 / 2024-11-04 v3，TMLR 2024）**："Chronos tokenizes time series values using scaling and quantization into a fixed vocabulary and trains existing transformer-based language model architectures on these tokenized time series via the cross-entropy loss." 基于 T5 家族（20M–710M），在大规模公开数据集 + 高斯过程生成的合成数据上预训练以提泛化；42 数据集基准含经典局部模型与深度法。核心主张=**不设计时序专用架构，现成 LM + 合适 tokenization 即可竞争**。
- **★零样本结论与其边界**：（a）在训练语料内数据集显著优于其他方法；（b）在新数据集上相较专门为其训练的方法「have comparable and occasionally superior zero-shot performance」⇒ 判据：**语料覆盖域内更可信，全新域需实测再信**，不要因为"基础模型"就默认零样本通吃；给自己用时按"这个域 Chronos 预训练见过吗"分层验收。演进三档：Chronos-Bolt（2024-11）直接多步分位预测、推理快至 250×；Chronos-2（2025-10）零样本多变量 + 协变量、120M encoder-only；Chronos-3（Amazon Science 官方 2026-12-04）自然语言引导：冻结文本编码器 Qwen3-Embedding-0.6B 把文本转 prefix token 加在时序 token 前 + 二值事件标记，训练用合成事件+模板造"受限词表"（文本按构造为真），推理时 LLM 把领域上下文翻译进该词表；fev-text 文本上下文平均降误差约 30%，五档 Tiny/Mini/Small/Base/Large，fev-bench/GIFT-Eval/TIME 三榜第一；新增聚合层原生预测"整段总/最大/最小"（逐点相加会错：商品一周只卖一件时逐日最可能是 0、周总最可能是 1）；HF 累计下载 >13 亿次、Apache 2.0。
- **★报四件 + 分工 + 不防**：报四件=模型代与档位（Chronos/2/3 × Tiny–Large）/是否多变量或协变量（老版单变量无协变量，有已知未来输入换 §r838C TFT）/文本上下文是否走受限词表翻译（翻译质量决定成败）/是否要总量类聚合查询（要则原生聚合层，别逐点相加）。不防=不给因果解释、不做变点（§r808C/§r851A）与趋势显著（§r898C）、零样本在全新域无保证、文本引导依赖 LLM 翻译且受限词表外的细节会丢。与 §r906C N-BEATS/N-HiTS（每数据集训练、基展开）、§r904C PatchTST（patch token 通道独立）、§r838C TFT（门控分位+可解释）、§r834C DeepAR（全局自回归 LSTM）分工——Chronos 是**预训练基础模型做零样本**，前者均为在新数据集上重训的架构；全库 Chronos/时序基础模型 0 专节、豆包自留地 WB 0 落地。
- 来源：arXiv:2403.07815 abs 全文 WebFetch 200 逐字（摘要/T5 20M–710M/42 数据集/代码 github.com/amazon-science/chronos-forecasting/提交历史）；Amazon Science 官方博客《Introducing Chronos-3: Steering forecasts with natural language》2026-12-04 全文 WebFetch 200 逐字（文本引导架构/30% 降误差/三榜第一/聚合层/13 亿下载）；Miraheze AI Wiki《Chronos》与搜索片段交叉（84B 观测语料/Bolt 250×/Chronos-2 120M）。PDF 直链（arxiv pdf / huggingface model card）本地回退禁用如实登记，未绕过。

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


## r1242C · TimeMixer：多尺度混合——季节自下而上聚合细节、趋势自上而下借粗尺度引导，各尺度独立出预测再求和（PDI · 2026-12-11 实拉，≥2 独立域一手交叉，3 独点；全文见 `references/r1242C_TimeMixer多尺度混合.md`）

- **★多尺度混合视角替代「单一尺度分解/多周期」**：摘要逐字「time series present distinct patterns in different sampling scales. The microscopic and the macroscopic information are reflected in fine and coarse scales respectively, and thereby complex variations can be inherently disentangled」；做法=平均池化下采样成 x₀..x_M（x₀ 最细含微观季节、x_M 最粗含宏观趋势），投射嵌入后堆叠，全 MLP 只有 PDM + FMM 两块。→ 判据：**细尺度看季节、粗尺度看趋势是设计假设不是数据自动给出**；与 §r906C N-BEATS / §r1223C DLinear（都在单尺度做分解+线性）分工，不并存。
- **★PDM 两分量反向混合，方向由「微观/宏观分别聚合」定**：每尺度先移动平均分解（借 Autoformer）得季节 S/趋势 T；季节 fine→coarse 逐字 `S_i^mixed=MLP(S_i, Upsample(S_{i+1}^mixed))`（把细粒度季节细节往上聚），趋势 coarse→fine 逐字 `T_i^mixed=MLP(T_i, Downsample(T_{i−1}^mixed))`（拿粗尺度稳定宏观趋势往下引）。消融逐字：分解后分开混优于不分解直接混，且季节 bottom-up + 趋势 top-down 双向最优、反转方向变差。→ 判据：**分解后按分量走相反方向是消融验证的设计，不是随便拼接**；方向是作者设计理由非独立因果证明。
- **★FMM 每尺度独立预测器求和 + 效率边界口径**：摘要逐字「FMM further ensembles multiple predictors to utilize complementary forecasting capabilities in multiscale observations」——每个尺度一个 predictor 映到未来长度后相加，不是混完特征只出一个预测；消融 PEMS04（in96/out12）去掉 FMM 只用最细尺度 MAE 19.21→21.67。实证=18 个基准子集/15 基线，Weather 长期 MSE 0.240 vs PatchTST 0.265（−9.4%，四种预测长度平均、3 run 统一超参）；效率 ETTh1 长 3072 batch16：0.016s/iter·1411MiB vs PatchTST 0.094s·16119MiB（训练时间与显存，非推理速度）。边界=全面调参后对 PatchTST 优势缩小（headline margin 属统一设置）、参数随输入长度增长不利移动端；SCINet/Pyraformer 也提取多尺度但不在未来预测同时使用。与 §r904C PatchTST / §r1219L iTransformer / §r1221C TimesNet / §r908C Chronos 分工。
- 来源：arXiv:2405.14616《TimeMixer》官方摘要 + alphaXiv 英文全文 WebFetch200 逐字（摘要/PDM 双向公式/FMM 消融/效率表/边界）+ 腾讯云开发者 ICLR2024 论文精读全文（PDM/FMM 结构、下采样、各尺度预测相加）+ CSDN 清华蚂蚁解读（分解后分向混消融、效率近 DLinear）。均 2026-12-11；arXiv 官方 PDF 直链本地回退禁用如实登记，改以 alphaXiv / 腾讯云全文为逐字依据。


## r1246C · Informer / ProbSparse Attention：不是「所有 query 都看所有 key」，按查询稀疏性挑重要对把 LSTF 从 O(L²) 压到 O(L log L)（PDI · 2026-12-11 实拉，≥2 独立域一手交叉，3 独点；全文见 `references/r1246C_Informer概率稀疏注意力.md`）

- **三大特征与 LSTF 问题定义**（AAAI 2021 官方 PDF 摘要逐字，周号益等，AAAI最佳论文）：LSTF 要 `capture precise long-range dependency coupling between output and input efficiently`，Transformer 直接用于 LSTF 有三障碍 `quadratic time complexity, high memory usage, and inherent limitation of the encoder-decoder architecture`；Informer 三特征逐字 ① `ProbSparse self-attention ... achieves O(L log L) in time complexity and memory usage, and has comparable performance on sequences' dependency alignment` ② `self-attention distilling highlights dominating attention by halving cascading layer input` ③ `generative style decoder ... predicts the long time-series sequences at one forward operation rather than a step-by-step way`。`Extensive experiments on four large-scale datasets demonstrate that Informer significantly outperforms existing methods`。→ 判据：**LSTF 的瓶颈是「长程依赖 + 效率」双约束**，只堆更深的注意力不看复杂度与解码方式不算解决。
- **ProbSparse 的判据与两个配套机制**（北航官方新闻 + 百度百科 + HyperAI 中文逐字交叉）：ProbSparse 用 `非启发式` 方式对自注意力做 `长尾显著性分析`，摘取长序列中重要的前后相关性对，按采样方案把复杂度降到对数线性；蒸馏把级联层输入减半以突出主导注意力、让堆叠更深且能吃超长输入；生成式解码一次前向输出整段而非逐步（step-by-step）解码，大幅提推理速度。→ 判据：**「稀疏」不是随机丢 token，而是按 query 的显著性挑对**；与「只取 top-k 周期」的 TimesNet（§r1221C）分工=那是 FFT 找周期折 2D，本条是注意力矩阵本身稀疏化。
- **实证口径与边界/分工**：AAAI 论文在四个大规模数据集上显著优于既有方法（论文设定口径，不普适成「Informer 全面最优」）；百度百科逐字记 2020 提出/AAAI2021 发表并获最佳论文、代码 github.com/zhouhaoyi/Informer2020 开源。边界=后续 PatchTST（§r904C）用 patch+通道独立重新赢过线性/Informer 系、DLinear（§r1223C）证明分解+线性在多数数据集更优——**Informer 是 LSTF 效率-能力平衡的一个历史解，不是终局**；论文自身给的是「依赖对齐相当 + 复杂度降阶」，不是「预测精度全面第一」。与 Chronos（§r908C，预训练零样本）、TimeMixer（§r1242C，多尺度混合）、iTransformer（§r1219L，变量成 token）分工：那些改 token 轴/尺度/预训练范式，本条改**注意力的稀疏计算方式 + 蒸馏 + 生成式解码三件套**。
- **提升层**：PDI（长序列预测的复杂度-能力权衡）/ 可复用 Skill（LSTF 模型选型表：序列长度 vs O(L²)/O(L log L)/线性复杂度）。触发词：Informer、ProbSparse、长序列时间序列预测 LSTF、self-attention distilling、generative decoder、O(L log L)、AAAI 2021 best paper。

## r1250C · VAR 向量自回归：无约束对称系统，定阶-稳定-因果-脉冲四关（正文下沉 `references/r1250C_VAR向量自回归.md`，零丢失）

## r1273C · INGARCH 整数值 GARCH：计数序列的条件均值自回归（PDI · 2026-12-12 实拉，3 独立域一手交叉，3 独点；全文见 `references/r1273C_INGARCH计数值GARCH.md`）

- **★定义=把 GARCH 的方差递归搬到计数强度 λ_t（递归对象不同，别混用）**：Ferland/Latour/Oraichi 2006（JTSA 27(6):923-942）逐字「an integer-valued analogue of the classical GARCH (p,q) model with Poisson deviates」；模型 `X_t|F_{t−1}:Poisson(λ_t)`、`λ_t=α₀+Σα_i X_{t−i}+Σβ_j λ_{t−j}`、q=0 为 INARCH(p)。**经典 GARCH 递归方差 σ²（连续值平方），INGARCH 递归条件均值强度 λ（非负整数计数 Poisson 参数）**；p=q=1 时 INGARCH 等价标准 ARMA(1,1)（原论文摘要逐字）。→ 判据：非负整数计数用强度递归，连续值波动率聚集用 §r815C GARCH，两者都叫 GARCH 但递归对象不同。
- **★平稳条件 + 过离散（最易误判处）**：`Σα_i+Σβ_j<1` 时过程存在且严格平稳、一二阶矩有限，无条件均值 `μ=α₀/(1−Σα_i−Σβ_j)`——**分母即平稳裕度，先验系数和再建模**。虽条件 Poisson 等离散，边际 `Var[X_t]=μ+Var[λ_t]>μ`——λ 自身随机波动提供过离散，无需换 NB 也能捕一部分。MLE 一致性/渐近正态由 Fokianos/Rahbek/Tjøstheim 2009 用扰动模型证，但「rely heavily on the Poisson assumption」；换 NB（`NB(n,p_t)`,var=nλ(1+λ)）/GP/geometric 变体后矩平稳≠推断有效，须另验 MLE 渐近。→ 判据：**先查系数和、看过离散定分布**。
- **★应用域与边界**：真实数据=Ericsson 每分钟成交笔数、高盛极端事件回报时间、Hackmageddon 网络攻击日计数（「突发性/波动性聚类」）。标准 Poisson INGARCH 不支持负值（差分型用 Skellam/GPD）；与 §r834C DeepAR（计数但用全局 LSTM）/§r799C Croston（间歇需求）/§r900C ARFIMA（实数长记忆）分工=本条是**可解释的参数化强度递归**。来源=Ferland2006 RePEc 原论文摘要 + 中研院统计所 preprint + alphaXiv geometric/GPD-INGARCH 镜像，3 独立域均 2026-12-12，PDF 直链本地回退禁用如实登记。description 997/1024 近上限按先例原样保留未加触发词。触发词：INGARCH、整数值 GARCH、计数时间序列、条件强度、过离散。

## r1277C · Autoformer 自相关序列分解：分解从预处理变内部块，序列级自相关代替点积注意力（PDI · 2026-12-12 实拉，4 独立域一手交叉，3 独点；全文见 `references/r1277C_Autoformer自相关序列分解.md`）

- **★分解从"预处理"变"内部块"（最易误判处）**：传统分解只做过去序列预处理（`only be used as the pre-processing of past series because the future is unknown`），受限于分解效果且忽视未来组分交互。Autoformer 把分解块做成 encoder/decoder 内部算子，边预测边分解、渐进分离趋势与周期项（`alternately decompose and refine the intermediate results`；编码器滑动平均分解、解码器分别建模累积出周期/趋势）。→ 判据：**分解一次性预处理 ≠ 渐进分解内部块**；与 N-BEATS/N-HiTS(r906C 基函数展开栈) 分工=本条滑动平均块+自相关聚合。
- **★自相关=序列级连接，不是又一种稀疏注意力**：随机过程自相关 `R(τ)=lim (1/L)Σ X_t X_{t−τ}` 作周期 τ 未归一置信度；取 Top-k（k=⌊c·log L⌋）周期 → softmax 置信 → `AutoCorrelation(Q,K,V)=Σ Roll(V,τ_k)·R̂(τ_k)`，把同相位子过程回滚对齐后聚合。原文 `different from the point-wise dot-product aggregation in self-attention family`、`O(L log L)`。→ 判据：**self-attention 点级 Q·K，Autoformer 按周期 τ 把连接提到子序列级**；与 Informer(r1246C ProbSparse 点级+蒸馏)、TimesNet(r1221C 折 2D 视觉核) 分工=本条用周期时延 Roll 聚合；无强周期时 R(τ) 置信度低、Top-k 退化是边界。
- **★实证**：六基准 38% 相对提升（energy/traffic/economics/weather/disease 五应用，摘要逐字）；多头 d_model/h、encode 的 K/V resize 到 O、Q 来自解码器前一块。与 ARIMA(r820C) 分工=后者 ACF/PACF 显式线性建模，本条把自相关做深度模型的连接算子。来源=arXiv:2106.13008 v1/v3 PDF 全文逐字+abs+腾讯云清华解读+幻方量化+arxiv.vip，4 独立域均 2026-12-12；PDF 直链本地回退禁用如实登记。触发词：Autoformer、Auto-Correlation、序列分解、渐进分解、时延聚合、Top-k 周期、O(LlogL)、子过程对齐。

## r1281C · TiDE 时间序列密集编码器：无注意力的 MLP 编解码，协变量走高速公路直连、全局线性残差把 DLinear 收为特例（PDI · 2026-12-13 实拉，4 独立域一手交叉，3 独点；全文见 `references/r1281C_TiDE时间序列密集编码器.md`）

- **★通道独立 + 纯 MLP 无注意力/循环/卷积，线性扩展**：原文 `embarrassingly simple without any self-attention, recurrent or convolutional mechanism ... enjoys a linear computational scaling in terms of the context and horizon lengths`；残差块=单隐藏层 MLP+ReLU+线性跳跃（稳梯度）+dropout+层归一化；`TiDE采用通道独立的方法 ... 在整个数据集中共享权重`。→ 判据：**不是「又一个 Transformer 变体」**；与 r1223C DLinear（分解+两层线性基线）、r1242C TimeMixer（多尺度混合）、r1277C Autoformer（自相关序列连接）分工=本条走「无注意力+可处理协变量与非线性」路线。
- **★特征投影→密集编解码→时间解码器「高速公路」（最易误判处）**：动态协变量 `x~_t=ResidualBlock(x_t)` 维度 r→r̃（temporalWidth）使 (L+H) 步拼接可算；密集编码器拼过去 `y_1:L`+投影协变量 `x~_1:L+H`+静态属性 a→展平过残差块出编码 e⁽ⁱ⁾；密集解码器出 H×p 重塑 D⁽ⁱ⁾∈R^{p×H}；时间解码器**每个未来步把 d_t⁽ⁱ⁾ 与 x~_{L+t}⁽ⁱ⁾ 拼接**再过一个残差块出预测——原文 `这种"高速公路"连接确保协变量对预测的直接影响`。→ 判据：**协变量不是一次性拼进编码就完**，未来协变量在解码每步直连；消融显示有时间解码器才捕得住事件尖峰。
- **★全局线性残差 + 实证口径**：回看窗 `y_1:L` 直接线性映射到预测长度加到最终预测，`确保纯线性模型（类似于 DLinear）仍然是 TiDE 的特例，允许模型在复杂的非线性提供无益处时默认采用更简单的线性映射`；实证交通 720 步 MSE 比 PatchTST 低 10.6%、比最佳 Transformer 推理快 5–10×/训练快 >10×、L≥1440 时 PatchTST GPU 内存耗尽而 TiDE 线性扩展、M5 全协变量 WRMSSE 比 DeepAR 高最多 20%；理论=LDS 设计矩阵最大奇异值远离 1 时线性对应物近最优误差率。→ 判据：**快是相对当时最佳 Transformer 的论文口径**，不写成普适常数；来源 arXiv:2304.08424 v5 PDF+alphaXiv 中英全文+Google Scholar，4 独立域逐字。
- **提升层**：工具（长上下文轻量预测 backbone）/ 工作流（协变量丰富时优先）/ 可复用 Skill（线性基线→非线性升级判据）。触发词：TiDE、Time-series Dense Encoder、通道独立、残差块、时间解码器、全局线性残差、协变量高速公路。

## r1321C · TS2Vec（自监督表示层，正文已下沉 `references/r1321C_TS2Vec层次上下文对比表示.md`）：正样本=同一时间戳的 Contextual Consistency，层次 maxpool 出逐点/子窗/实例三粒度表示，下游分类/预测/异常检测；arXiv 纠偏 2106.10466。

## r1325C · Crossformer：显式跨维度依赖，把多变量时序嵌入成 2D 数组（PDI · 2026-12-14 实拉，OpenReview 官方 PDF + 腾讯云 DSW/TSA/HED 全文 + 高校学术报告多独立域一手交叉，3 独点；全文见 `references/r1325C_Crossformer跨维度依赖.md`）

- **★根因=既有 Transformer 只看跨时间、漏掉跨维度依赖**：原论文摘要逐字「existing Transformer-based models mainly focus on modeling the temporal dependency (cross-time dependency) yet often omit the dependency among different variables (cross-dimension dependency), which is critical for MTS forecasting」。做法=DSW（Dimension-Segment-Wise）把每个维度的邻近点切成 segment 嵌入成 2D 向量数组（两轴分别是时间与维度），而非把同一时间步所有维度点嵌成一个向量。→ 判据：**变量间相关性是显式建模而非靠 embedding 隐式带出**；与 §r1219L iTransformer（变量成 token）/§r904C PatchTST（通道独立）分工=那些或换 token 轴或彻底通道独立，Crossformer 明确利用跨维度交互。
- **★TSA 两阶段+router 是关键**：跨时间阶段对所有维度共用 MSA，复杂度 O(DL²)；跨维度阶段不直接对 D 个维度做 MSA（那是 O(D²)，D 大时爆炸），而是**为每个时间步设一个固定且远小于 D 的可学习 router 向量作 Q** 从所有维度（作 K/V）收集信息，再以维度向量作 Q、聚合信息作 K/V 分发，构建 D 维全连接。→ 判据：**router 是把 O(D²) 降下来的核心**，不是普通 attention；报 Crossformer 必须说清两阶段顺序（先跨时间后跨维度）与 router 降复杂度。
- **★HED 分层+实证边界**：分层编码器解码器（3 层 encoder，上层向量覆盖更长时-range 形成更粗尺度），decoder 在每个尺度各出一预测再相加做最终预测（尺度间求和融合）；六真实数据集 58 案例中 36 个第一、51 个第二（原论文口径）。→ 判据：**尺度是分层融合不是单一尺度**；与 §r1242C TimeMixer（分解后季节 bottom-up/趋势 top-down 双向混）/§r1277C Autoformer（自相关序列分解）分工=那些走分解，Crossformer 走 DSW 分块+跨维度 router+HED 分层。PDF 直链本地回退禁用如实登记（用 WebSearch 返回 OpenReview PDF 正文逐字）。
- **提升层**：工作流（多变量预测是否需显式跨维度依赖）/ 可复用 Skill（MTS 模型选型：通道独立 vs 跨维度交互判据）。触发词：Crossformer、DSW、Dimension-Segment-Wise、TSA、Two-Stage Attention、router、HED、跨维度依赖、ICLR2023。来源=OpenReview 官方 PDF+腾讯云开发者 DSW/TSA/HED 全文+贵州大学学术报告+GitCode，4 独立域均 2026-12-14。
