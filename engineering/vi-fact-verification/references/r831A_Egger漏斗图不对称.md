# r831A · 漏斗图不对称 / Egger 回归检验：截距显著是「小研究效应」，不是「发表偏倚」的判决书（VI · 2026-11-29 实拉，≥2 独立域一手交叉，3 独点）

> 定位：本节管「拿到一组研究的效应量与标准误后，怎么判断证据体有没有系统性缺失，以及为什么不能把不对称当成发表偏倚铁证」。与 §r795D 统计功效 / §r796D TOST / §r802B peeking / §二十一 IRR 分工：那几节验**单个研究内的推断**，本节验**一整组证据的完整性**。§二来源分级 / §三 FEVER 三态管有外部证据时的逐条核验，本节管证据集合层面的形状诊断。与 TI 域 `r813A 孟德尔随机化` 的 **MR-Egger 异命题**：MR-Egger 截距诊断工具变量方向性多效（βGY 对 βGX 回归的无约束截距），本节的 Egger 检验诊断 meta 分析里小研究效应，**同名不同对象，不得互引**。

## 三独点

### 独点1 不对称至少五类来源，Egger 检验把它们压成一个截距，不能反推是哪一类

Cochrane Handbook v6.5 Ch13（Page/Higgins/Sterne，last updated August 2024）§13.3.4.3 逐字：「the funnel plot should be seen as a generic means of displaying **small-study effects**: a tendency for the intervention effects estimated in smaller studies to differ from those estimated in larger studies」；Table 13.3.b 列五类来源——① Non-reporting biases（小研究报告因结果性质不可得）；② Bias in study results leading to spuriously inflated effects in smaller studies（有缺陷的小研究报告更大效应）；③ True heterogeneity（高危及患者更常进入早期小研究；大试验干预实施更不充分）；④ Artefactual（OR/SMD 与自身 SE 天然相关，产生假性不对称）；⑤ Chance。§13.3.4.5 结论逐字：「**funnel plot asymmetry should not be considered to be diagnostic for the presence of non-reporting bias**」。

Sterne 等 BMJ 2011;343:d4002 Box 1 同源逐字分四类（reporting biases / poor methodological quality / true heterogeneity / artefactual / chance），并写「Funnel plot asymmetry should not be equated with publication bias, because it has a number of other possible causes」。

- **判据**：报「漏斗图不对称 ⇒ 存在发表偏倚」是**不可识别的因果归因**，判违规。正确输出三行：① 截距方向与数值（不只是 p 值）；② 五类来源逐项排除/保留的理由；③ 结论保留不确定性（「小研究效应显著，原因未定」）。BCG 疫苗与结核病 meta 分析中漏斗图明显不对称，根因追到纬度/地理带来的真实效应异质性，而非发表偏倚——只看 p 值会把真实生物学信号误判成学术不端。

### 独点2 Egger 回归的截距语义 + 三个适用硬门槛（≥10 研究 / SE 不得雷同 / 二分类换检验）

Cochrane Ch13 §13.3.4.4 逐字：「Tests for funnel plot asymmetry (small-study effects) examine whether the association between estimated intervention effects and a measure of study size is greater than expected to occur by chance」；「The tests typically have **low power**, which means that non-reporting biases cannot generally be excluded」。Sterne 2011 Box 2 逐字四项推荐：
- 「As a rule of thumb, tests for funnel plot asymmetry should **not be used when there are fewer than 10 studies** in the meta-analysis because test power is usually too low to distinguish chance from real asymmetry」（大异质性下门槛可远超 10；2020 年索引的 300 篇系统综述随机样本中仅 28% 的 meta 分析含 ≥10 研究 ⇒ 检验只适用于少数 meta 分析）；
- 「Tests … should **not be used if the standard errors of the intervention effect estimates are all similar**（studies are of similar sizes）」；
- 「Test results should be interpreted in the context of **visual inspection** of funnel plots」；
- 「When there is evidence of funnel plot asymmetry, publication bias is only one possible explanation」。

效应量与轴：Cochrane §13.3.4.2 逐字建议纵轴用**标准误**而非总样本量（把握度还取决于事件数/连续结局 SD，10 万人 10 事件不如 1000 人 100 事件），标准误反向刻度使大研究靠上；比值类（OR/RR）用对数刻度使 OR=0.5 与 2 离 1.0 等距。Egger 回归本体：标准化效应（effect/SE）对精度（1/SE）回归，或等价地效应量对 SE 逆方差加权回归，看截距是否离 0（BMJ 1997;315:629-634 原始定义）。

二分类陷阱与替补检验：BMJ 2011 逐字「the standard error of the log odds ratio is **mathematically linked** to the size of the odds ratio, even in the absence of small study effects」；OR 改用 Harbord 或 Peters 检验；τ²>0.1（大异质性）时仅 Rücker arcsine 随机效应检验表现合理，τ²<0.1 可用 Harbord/Peters/Rücker，性能随 τ² 增大而劣化。Cochrane Ch13 同样写「Some tests, including the original Egger test, are not recommended for application to odds ratios and SMDs because of artefactual correlations」。

- **判据**：报「用了 Egger 检验」须写五件：① 研究数 k 与是否 ≥10（<10 只能写「研究数太少无法可靠评估」）；② SE 是否足够分散；③ 效应量类型（连续 MD 可直接 Egger；OR/SMD 须换 Harbord/Peters/Rücker 并报 τ²）；④ 截距的数值/CI/方向而非只写 p；⑤ 与漏斗图目视和 contour-enhanced 图联读。**检验阴性 ≠ 排除偏倚**（低功效），「不显著所以没偏倚」判违规。

### 独点3 contour-enhanced 漏斗图：缺失区域落在哪决定偏倚解释是否可信

BMJ 2011「Interpreting funnel plot asymmetry」逐字：加入 P=0.01/0.05/0.1 显著性等值线后，「If studies seem to be missing in areas of non-significance … then asymmetry may be due to reporting bias」；「If the supposed missing studies are in areas of higher significance or in a direction likely to be considered desirable to their authors … asymmetry is probably due to factors other than reporting bias」。Cochrane Ch13 §13.3.4.3 同义：「if studies appear to be missing in areas where results would be statistically non-significant and unfavourable to the experimental intervention … this adds credence to the possibility that the asymmetry is due to non-reporting biases; conversely, if the supposed missing studies are in areas where results would be statistically significant and favourable … this would suggest the cause … is more likely to be due to factors other than non-reporting biases」。

经典反例（BMJ 2011 静脉镁心梗）：小研究提示降低死亡率，ISIS-4 大试验（58050 例）否定；Harbord/Peters 检验 p<0.001 / 0.002，固定效应下 ISIS-4 权重 90% 且无获益，随机效应因异质性（I²=68%）让小研究主导而「看似有益」——contour 图显示许多小研究获益并不显著，故发表偏倚不能完整解释，真正原因可能是小研究的方法学缺陷或标准治疗变化（后续 MAGIC 试验同样阴性）。Cochrane 补充：随机效应对小研究加权相对更均等，在有 small-study effect 时会把估计拉向小研究，故「random-effects 并非总更保守」。

- **判据**：发现不对称后固定三步：① 画 contour-enhanced 图，定位「疑似缺失」落在非显著区还是高significant/有利区；② 比较固定效应与随机效应估计，若随机更偏有利，追问小研究是否真有不同效应（临床/方法学理由）还是被选择性传播；③ 仍不能判定则如实写「不对称已确认，来源未定」，不得升级为偏倚结论。与 §r824A Brier（单点概率校准）、§r829A 校准斜率/H-L（单模型校准）分工：那是**单个预测模型**的校准诊断，本节是**证据集合**的缺失诊断。

## 来源与判非（2026-11-29 实拉）

- `https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-13`（Cochrane Handbook v6.5 Chapter 13 *Assessing risk of bias due to missing evidence in a meta-analysis*，Page/Higgins/Sterne，last updated Aug 2024，WebFetch 200 全文逐字）— **第一独立域·方法学权威一手**：Key Points、§13.3.4.2 漏斗图轴选择、§13.3.4.3 Table 13.3.b 五类来源、§13.3.4.4 ≥10 门槛/SE 雷同不检/OR 与 SMD 不建议原始 Egger、§13.3.4.5 不对称非诊断性、§13.3.4.6 固定 vs 随机与 selection models、28% 数字。
- `https://www.bmj.com/content/343/bmj.d4002`（Sterne 等 BMJ 2011;343:d4002 *Recommendations for examining and interpreting funnel plot asymmetry in meta-analyses of randomised controlled trials*，WebFetch 200 全文逐字）— **第二独立域·同行评审方法学推荐一手**：Box 1 五类来源、Box 2 四条通用+按结局类型推荐、contour-enhanced 判读、τ²>0.1 用 Rücker arcsine、静脉镁案例与 Harbord/Peters p 值、随机效应非总保守。
- WebSearch 快照交叉：`https://www.edgechat.ai/eggers-test`（Cochrane 推荐转述，300 SR 中 28%、<10 不检、OR 用 Harbord/Peters）· `https://healtheconomics.wiki/concept/egger-test`（CC BY 4.0，Egger 1997 标准化正态离差对精度回归与 P<0.1 阈值）· `https://cibo.hk/en/notes/...`（BMJ 343:d4002 中文转述，三来源与 BCG 反例）。三者为聚合/转述页，仅作交叉，**不作一手结论来源**。
- **判非**：`funnel plot`/`漏斗图`/`小样本效应`/`small-study effect`/`publication bias`/`发表偏倚` 全库 SKILL.md + module-memory + co-learn（WB 侧）**0 命中**；`Egger` 15 命中全部位于 `meta/ti-critical-reasoning/references/r813A_孟德尔随机化.md`（MR-Egger 截距诊断方向性多效、InSIDE 假设、IVW/加权中位数对照）——**异命题，不复用、不互引**；与 §r795D 统计功效、§r796D TOST、§r802B peeking、§二十一 IRR、§r824A Brier、§r829A 校准斜率分工已在上文逐条写明。豆包自留地 `wb-execute-discipline`/`wb-context-compressor` 本轮 **0 落地**。
- **未采纳**：Egger 1997 原始论文的比例风险/生存数据扩展、selection models（Copas / limit meta-analysis）的完整数学、RevMan 未实现检验的软件替代清单（Jin 2015）——本节只取可机检的判据与来源分类，不迁移诊断统计的完整推导。
