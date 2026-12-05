# di-decision-tradeoff 细则下沉（SKILL.md 正文预算内留索引行，原文在本文件）

## §r001 · 十五、信息价值的四把尺与「必要 ≠ 充分」门槛阶梯（r748B 实拉 · 2026-11-15，3 独点）


> 适用：「要不要再查一轮 / 买数据 / 做一次调研 / 起一个验证实验」这类**为决策追加信息**的请求。
> 与 §八分工：§八已给 EVPI=EV|PI−EMV 与「报价 > EVPI 就拒买」的硬上限；本节不重述定义，补的是**四量测各回答什么**、**门槛的充分性方向**、**研究设计怎么择优**。与 §十四 DQ 分工：那条管决策时刻的六要素过程质量，本节管「这个决策值不值得再买信息」。

### 15.1（r748B-1）★EVPI / EVPPI / EVSI / ENBS 是四个不同问题的四把尺，不是同一个数的四种算法
- ISPOR 官方 2020-03-31 公告逐字：Report 2「details methods for computing **4 specific VOI measures**: (1) the expected value of perfect information, (2) expected value of partial perfect information, (3) expected value of sample information, and (4) expected net benefit of sampling」；Report 1 面向「decisions about the adoption of healthcare or the funding of healthcare research」，Report 2 面向 methodologists/analysts——**读者不同、问题不同**。
- 四个量各自回答：EVPI＝消除**全部**参数不确定性值多少；EVPPI＝只消除**一组**参数值多少（用来排研究优先级）；EVSI＝**某个具体研究设计**带来的部分信息值多少（Report 2 逐字 `EVSI = E_X[max_d E_θ|X {U(d,θ)}] − max_d E_θ{U(d,θ)}`）；ENBS＝population EVSI − 该研究总成本。EVPPI 是「任何以该组参数为对象的研究」的**上界**。
- 判据：决策记录第一行先写「本轮问的是哪一把尺」。**禁止把 EVPI 上限当作「这项研究值多少」**——EVPI 假设全知，实际有限样本只能买到部分信息；按 §八「报价 > EVPI 拒买」只能得出否结论，正结论必须落到具体设计的 EVSI/ENBS。

### 15.2（r748B-2）★门槛是阶梯，且「必要」与「充分」方向相反；研究成本含三项不只是调研费
- Report 2 官方逐字：「A population EV(P)PI that is **less than** the estimated costs of any research study is a **sufficient condition** for establishing that research is **not of value**. A population EV(P)PI that is **greater than** the estimated cost … is a **necessary, but not sufficient** condition」；ENBS≥0 才是「conducting the study」的充分条件（「A positive ENBS … provides a sufficient condition regarding the worth of a specific research study」）。
- 成本结构（Report 1 逐字，GPR/正文）：① 固定成本（setup、salaries）；② 每受试者/样本的可变成本；③ **机会成本**——「some participants will receive a non-optimal intervention **during the study**」，即研究期间相关方持续承受次优方案的损失。只算调研费会系统性高估「值得做」。
- 判据：**判定表按结论强度排四行**：`EV(P)PI < 成本` ⇒ 直接否、停（充分）；`EV(P)PI > 成本` ⇒ 仅进入下一门（必要非充分）；`EVSI > 成本` ⇒ 仍只是必要；`ENBS = EVSI − 成本 ≥ 0` ⇒ 才够判「这个设计值得做」。写「EVPI 很大所以该做这项研究」是把必要条件当充分条件，按 §14.2 同族的学习机制污染处理。

### 15.3（r748B-3）★研究优先级按「会不会改决策」排，不按「哪个最不确定」排；最优设计 = ENBS 最大
- Report 1 GPR6 逐字：「**EVPPI should be undertaken for groups of parameters** where it is likely that a new study … would be informative for the whole group, rather than for individual parameters」；同页反直觉事实：「**the parameters with the highest EVPPI will not necessarily correspond to the parameters that are most uncertain** … Eliminating uncertainty in a very uncertain but unimportant parameter … will have **no value**」。
- GPR9 逐字：「**Identify the most efficient study design as that with the greatest expected net benefit of sampling (ENBS)**」；EVSI/ENBS 须对**一组设计**（样本量、分配、随访长度、终点）分别算并取最大；「**When no design has a positive ENBS, the current available evidence should be considered sufficient for decision making**」。
- 判据：调研清单按 **decision relevance**（该参数不确定性是否会翻转最优选项）排序，不按方差/置信区间宽度排；输出物是「最有效设计 + 其余设计的 ENBS 对照」，不是「最大样本量」或「最全的调研」。全设计 ENBS≤0 时正确动作是**按现有证据拍板**（接 §13 门型：双向门不必等），而不是继续找更好看的设计。
- 结构不确定性补充（Report 2 逐字）：VOI 结果「always **conditional on the characterization of the decision problem**」；忽略结构不确定性「is equivalent to assuming that the model is perfect」，应参数化/情景/模型平均/差异分析显式纳入。⇒ 报告须写明「模型结构里哪些假设没被 VOI 定价」。

**提升层**：可复用 Skill（调研准入清单）/ 工作流（研究设计择优）/ DI 决策（信息采购）。触发词：EVPI、EVPPI、EVSI、ENBS、necessary but not sufficient、sufficient condition、opportunity cost、groups of parameters、most efficient study design、decision relevance、structural uncertainty、ISPOR VOI Task Force。

**来源（r748B 独立实拉 2026-11-15，≥2 独立域交叉）**：
- `https://www.ispor.org/heor-resources/news-top/news/view/2020/03/31/ispor-value-of-information-task-force-publishes-two-new-good-practices-reports`（ISPOR 官方公告，**Published Mar 31, 2020**，WebFetch **200 全文逐字**：四量测清单、Report 1/2 受众分工、Value in Health 2020 年 2 月/3 月两期）——**第一独立域（学会官方一手）**。
- `https://pmc.ncbi.nlm.nih.gov/articles/PMC7373630/`（ISPOR VOI Task Force **Report 2** 全文，PMC 官方 HTML，WebFetch **200**；**AI 摘要 60s 超时 → 返回前 15,000/95,031 字原文逐字，如实登记**：四量测摘要、参数/结构不确定性、GPR1–4、EVPI/EVPPI 定义与公式、risk-neutral 前提）——**第二独立域（PubMed Central 官方全文）**。
- `https://pmc.ncbi.nlm.nih.gov/articles/PMC7373630/pdf/nihms-1604682.pdf`（Report 2 PDF，WebSearch 快照逐字：`EVSI` 公式 (10)、`ENBS` 定义、**necessary, but not sufficient**、population EV(P)PI 的 sufficient condition、研究成本含机会成本）——**第三独立域（同一报告的 PDF 版逐串核对）**。
- `https://eprints.whiterose.ac.uk/id/eprint/158024/1/ISPOR_TF_Report_1_-_final_submitted.pdf`（Report 1 作者定稿，WebSearch 快照逐字：GPR6/7/8/9、ENBS 正负判据、三项成本、EVPPI 高≠最不确定、模型假设须声明）+ `https://ris.utwente.nl/ws/files/179932151/PIIS1098301520300279.pdf`（Report 1 另一机构仓储，WebSearch 快照逐字：informativeness、研究设计各要素、报告须按阈值范围图形化）+ `https://www.valueinhealthjournal.com/servlet/linkout?...doi=10.1016/j.jval.2020.01.004`（期刊页，WebSearch 快照逐字：EVPI/EVPPI/EVSI 公式 (4)(7)(10)、EVPI＝expected cost of uncertainty）——**第四、五独立域（学术仓储与期刊，交叉核验）**。
- **实拉诚信登记**：`eprints.whiterose.ac.uk` 与 `ris.utwente.nl` 两份 PDF 经 Bash `curl -sL` 直取均返回 **000 / 0B（TLS 连接被拒）**，`WebFetch` 对 PDF 返回 `application/pdf` 字节丢弃；故上述两条按**搜索快照逐字**引用，**未冒充一手 PDF 直取**。按 r731/r745 先例如实登记，结论仅采可与 PMC 官方 HTML + ISPOR 官方公告互相印证的部分。ISPOR 为专业学会、报告为 Task Force 专家共识（非随机对照实测），价值观前提（risk-neutral、社会视角成本）已登记，不作普适事实。
- **判非**：`expected value of perfect` / `decision curve` / `threshold probability` / `net benefit` / `reference point` / `loss aversion` 全库 **0 命中**；`value of information` / `EVPPI` 命中在**本文件 §八**（基础定义与本轮互补，不重述、不覆盖）；`EVSI` 1 命中在豆包自留地 `engineering/wb-execute-discipline` r687A（EVSI 与延迟成本比较，只读判非，**WB 0 落地**）。本轮净新在「四尺分工 + 必要/充分阶梯 + GPR6/9 设计择优 + 三项成本 + 结构不确定性」。按 rules/07「优＝加厚现有」，0 新建 / 0 合并 / 0 删除。

## §r002 · 十六、程序不变性：偏好是诱导方式构造出来的（2026-11-15 r752B 实拉，3 独点）


> 与 §十（r715C rank reversal）分工：那条是**选项集增删**导致排序反转（AHP 归一化、IIA）；本节是**同一批选项换提问方式**导致偏好反转，两条轴不并存。与 §十五 VOI 分工：那条管「该不该再研究」，本节管「权重/排序从哪来」。

### 16.1（r752B-1）选择与定价给出相反偏好序，偏好不是稳定待测量
- **原文**：经典范式——「Lottery A provides a **9/12 chance of winning $110** and a 3/12 chance of losing $10（**P bet**）；Lottery B provides a **3/12 chance of winning $920** and a 9/12 chance of losing $200（**$ bet**）」；「When individuals are asked to **choose** between these two lotteries, they tend to choose **Lottery A**… When asked to select a **cash equivalent price** for each lottery separately they tend to place a **higher selling price on Lottery B**」。首报 Lichtenstein & Slovic 1971 / Lindman 1971，Tversky, Slovic & Kahneman 1990 系统复核。
- **判据**：决策矩阵中的「权重 / 排序 / 打分」必须声明是哪种诱导得来（选择 / 定价 / 匹配 / 评级 / 吸引力判断），**禁止把不同诱导方式产出的权重混进同一个加权矩阵**；用户说「我更看重 X」与「我给 X 打更高分」冲突时先记为诱导方式差异，不急着判用户前后矛盾。

### 16.2（r752B-2）主流解释是程序不变性违反 + 尺度兼容，不是传递性崩坏
- **原文**：三类解释「(a) violations of **transitivity**… (b) violations of the **independence axiom**… (c) violations of **procedure invariance**」；「According to Tversky et al. (1990), however, the violations of transitivity and independence axiom can account for **only a small fraction** of observed preference reversals. Therefore, violations of procedure invariance (usually considered as arising from effects of **scale compatibility**) are **nowadays the most widely accepted explanation: Due to the identical scale, the payoffs of a lottery are weighted more heavily in pricing than in choice**」（ResearchGate 快照另给出该小比例约 **10%**）。机制族：contingent weighting「The exponential weight of the probabilities is **low under the pricing condition and high under the choice**… while **monetary outcomes are assumed to be weighted more heavily in pricing than in choice**」；change-of-process「The **bids are a multiplicative function** of probability and amount, whereas **ratings are an additive function**」；expression theory 把成因放在「changes in the mapping from a gamble's components to the response」。Columbia 综述逐字「the weight of a stimulus attribute is **enhanced by its compatibility with the response scale**」「**the answer to how much you like a decision option can depend greatly on how you ask the question**」。
- **判据**：打分前先问「输出量纲与哪个属性同量纲」——同量纲属性会被系统性放大（收益与货币出价同量纲 ⇒ 定价时收益权重被抬高，选择时概率维度更突出）；改打分方式（金额 / 1–5 分 / 排序 / 两两匹配）等于改权重，须重跑而非沿用旧权重。

### 16.3（r752B-3）反转可被参数设计制造或消掉，且「出价」是否等于「偏好」本身存疑
- **原文**：Li 1994 / 该文三组赌局，原始参数下「**only 29%** of participants put a higher price on `$ bet` and, at the same time, actually choose the `$ bet`」；把最坏结果拉近（Problem 2：120/−10 vs 395/−15）后「**68%**」一致；反转最坏结果关系（Problem 3：270/−56 vs 930/−23）后「**66%**」。Columbia 综述「the preference-reversal phenomenon may be so robust because there are **multiple underlying causes, each of which may be operative in some situations but not others**」。作者质疑前提：「**The key issue is whether or not giving a price is the same as giving a preference**」；并指出同为货币的 bidding 与 subsidizing 两任务之间也出现排序反转，「make the existing explanations irrelevant」（expression theory / contingent weighting / change-of-process 三模型都不预测定价-补贴差异）。
- **判据**：出现「选了 A、却给 B 更高分」时，排查顺序 = 属性参数设计（最坏结果/概率/金额的相对差）→ 输出量纲兼容 → 诱导方式一致性；**不要归因为「用户非理性」或「权重没调好」，也不要靠再问一次求一致来修**。反转本身是设计信号：它告诉你哪个属性维度在被输出量表放大。

### 本轮来源（2026-11-15 r752B 实拉）
- `https://www.thefreelibrary.com/Preference+reversal%3a+a+new+look+at+an+old+problem.-a0149975067`（《Preference reversal: a new look at an old problem》）— **WebFetch 200，AI 摘要 60s 超时 → 返回前 15,000/51,331 字原文逐字**：P bet/$ bet 具体概率金额、三类解释、Tversky 1990「only a small fraction」、程序不变性为最广泛接受解释、expression / contingent weighting / change-of-process 三模型、29%/68%/66% 三组参数、「giving a price is the same as giving a preference」、bidding-subsidizing 反例。**第一独立域（期刊论文全文）**。
- `https://business.columbia.edu/sites/default/files-efs/pubfiles/1134/annual_review_constructive.pdf`（《Behavioral Decision Research: A Constructive Processing Perspective》Annual Review 综述）— **curl 200 / 4,394,813B，但 PDF 为扫描件，pypdf 46 页仅提取 45 字符 ⇒ 按 WebSearch 搜索快照逐字登记，未冒充一手 PDF 直取**：标准范式「two bets of comparable expected values… When asked to choose… most people prefer the bet with the higher probability of winning. When asked to bid… most people assign a higher value to the low-probability, high-payoff bet」、scale compatibility 定义、strategy compatibility、Schkade & Johnson 过程追踪、「multiple underlying causes」、「how you ask the question」。**第二独立域（学术综述，快照口径如实标注）**。
- `https://pmc.ncbi.nlm.nih.gov/articles/PMC11652196/`（《Preference reversal in intertemporal decision making》2024）— WebFetch 仅返回 HHS 页眉、Bash `curl` **000/0B（TLS 拒连）** ⇒ 按 WebSearch 快照逐字：choice「qualitative reasoning / ordering strategy」、bidding「measuring an independent object with a caliper」、compatibility effect、loss 域同样反转、DFT/DDM 证据累积。**第三独立域（PubMed Central，快照口径）**。
- `https://www.researchgate.net/publication/379803705_Preference_reversals_in_judgment_and_choice`（快照逐字：intransitivity + independence「only account for a small proportion of the reversals (**10%**)」、overpricing 归因 scale compatibility、Expression Theory / Change-of-Process 细节）+ `https://baike.baidu.com/item/偏好反转现象`（中文快照：Karni & Safra 1986 / Holt 1986、兼容性假设、权变加权、齐当别模型、为自己/为他人决策诱发反转）。**第四、五独立域（学术仓储与中文百科，立场已登记，不作唯一结论来源）**。
- 判非：`preference reversal` / `程序不变` / `scale compatibility` / `尺度兼容` / `Lichtenstein` / `Slovic` / `权变加权` / `突出假说` 全库 SKILL.md **0 命中**；`elicitation` 3 命中全部属 MCP 客户端「向用户索取信息」（form/URL 两模式）与豆包自留地评测取样，异命题；`兼容性假设` / `procedure invariance` 在 DI 现有条目无覆盖。与 r715C（选项集增删）、r733B（ELECTRE 权重语义）、r736B（Arrow 偏好聚合）、r744C（决策质量六要素）、r748B（VOI 四尺）逐条分工，均不并存。按 rules/07「优＝加厚现有」，0 新建 / 0 合并 / 0 删除。

## §r003 · 十七、AHP 一致性检验的能力边界与规模陷阱（r756A 实拉 · 2026-11-15，3 独点）


> 与 §十 r715C（选项集增删导致排序反转）、§十六 r752B（诱导方式构造偏好）分工：那两条管**结论依赖什么外部条件**，本条管**输入自身那道自洽门到底证明了什么**。§「加权决策矩阵」Step 的一致性比率 CR 是口号级要求，本节给出它的能力边界，按 rules/07「优＝加厚现有」不新建。

### 17.1 一致性比率是「逻辑自洽门」，不是「结论正确性门」
- 官方科普中国（中国科学院大学数学科学学院张三国教授认证词条，2026-02-21）逐字：「**一致性检验是AHP内置的质量控制机制，也是其区别于其他简单加权方法的核心特征**」；「AHP通过成对比较构建了一个相互关联的判断网络。例如，对A与B、B与C的判断，逻辑上蕴含了对A与C的特定判断。最大特征值的数学特性，使其能够**精确度量实际判断与这种逻辑传递性之间的偏差**」；CR 过高时「它向决策者发出明确信号：『您的判断存在矛盾，请重新审视您的偏好。』」，「这种『修正判断-重新计算CR』的迭代循环，极大地提升了**输入数据的质量**」。
- 判据：**CR 绿灯只证明这组成对判断不互相矛盾，不证明权重反映真实偏好、更不证明排序正确**——一个完全一致的矩阵可以整体系统性偏离（每个判断都同样错且不违反传递性）。报告分两栏写「输入自洽性（CR）」与「结论有效性（外部证据/敏感性/选项集）」，禁把 `CR<0.1` 写成「权重可靠」「决策已验证」。与 §十四 DQ 六要素分工：DQ 评的是决策过程，CR 只评其中 information 的一个子面。
- 文献立场（意大利巴勒莫大学学位论文，Saaty 1990 / Ishizaka & Lusti 2004 引述）：「**consistency is not necessary, and certainly not perfectly achievable by human subjects, but it is definitely desirable for the reliability of the results**」⇒ 一致性是**可取**不是**必要**，不得以「人做不到完全一致」为由跳过检验，也不得以「CR 达标」为由宣称结果可靠。

### 17.2 阈值随矩阵阶数分档，RI 是随机基线不是「允许错误量」；整数标度自带不可消除的不一致
- **定义链**（三域交叉逐字）：`CI = (λmax − n)/(n − 1)`；`RI` 是「对大量随机生成的正互反矩阵计算CI的平均值」（科普中国），Sabanci 论文「the average of C.I. values of these randomly generated matrices is defined as a reference point, Random Index (R.I.)」；`CR = CI/RI`（Roszkowska 综述写 `CR = CI/RI · 100%`，`CR≤10%`）。⇒ RI 是**随机判断的参照分母**，不是「可容忍的错误百分比」；引用必须写清用的是哪张 RI 表、n 是多少。
- **阈值分档**（巴勒莫大学学位论文逐字）：「**the upper bound for CR to consider a respondent "sufficiently" consistent is 0.1 for n-dimensional matrices, with n bigger than 5. Only for n=3 the CR upper bound is equal to 0.05 and for n=4 the upper bound is 0.08**」；中文科普/百科统一写「当CR<0.10时可以接受」是**简化口径**。⇒ 小矩阵（n=3/4）照抄 0.1 会放过按分档应判超标的不一致；判定表固定写「n / CI / RI / CR / 该 n 的阈值档 / 阈值出处」六栏。
- **整数标度是结构性不一致源**（Sabanci 大学《Modeling the Supplier Selection Process》逐字）：「**Varying levels of inconsistency are not rare cases in AHP. In fact, inconsistency might be observed due to several reasons even if the decision-maker is very consistent**」；具体反例「if Criterion A is strongly more important than Criterion C, and Criterion C is weakly more important than Criterion B, then it is not possible to make a consistent comparison between Criteria A and C, since the associated ratio is **5/3 which does not exist in the scale**」；「a consistent judgment … would be **15, which is beyond the upper limit of the scale**」；结论「**the inconsistency term is inherent in AHP**」。
- 判据：**CR 超标的第一排查项不是逼决策者反复改判断**，而是 ①矩阵阶数与该档阈值 ②1–9 标度是否无法表达所需比值 ③是否把本该分组的准则塞进同一矩阵。「修正判断-重算 CR」的迭代循环若收敛不了，说明是**标度粒度/结构**问题，继续追问只会把用户的真实偏好磨成能填进标度的数。

### 17.3 一致性检验有层级与规模边界：各层合格 ≠ 总排序合格
- 科普中国逐字：「在完成所有层次的权重计算和一致性检验后……同样，**也可以对整个层次结构进行总的一致性检验，以确保各层次累积的不一致性仍在可接受范围内**」⇒ 每个局部矩阵 CR 全绿时，累积到总排序仍可能超限；报表须同时给「每层 CR」与「总排序 CR」两个数，只列前者判不合格。
- 规模边界（Roszkowska 综述逐字）：「**it is not sensible to use the method for a large set of criteria**」，因成对比较数 `n(n−1)/2` 随准则数平方增长；Sabanci 论文亦点名特征向量法「obligation of a complete comparison matrix and **combinatorial growth of the number of comparisons**」。⇒ 备选/准则规模大时先分组、剪枝或换非两两比较方法，而不是硬填一张大矩阵再靠 CR 兜底。
- 输出模板：决策记录的一致性栏固定六项 —— ①每层矩阵 n 与 CR ②总排序 CR ③各 n 所用阈值档与出处 ④RI 表来源 ⑤标度（1–9 或自定义）与是否出现不可表达比值 ⑥若迭代修正过，记录修正了哪几个判断与修正理由。缺任一项，不得写「已通过一致性检验」。

### 本轮来源（2026-11-15 r756A 实拉）
- `https://www.kepuchina.cn/article/articleinfo?ar_id=675994&business_type=100`（科普中国《层次分析法（运筹学理论）》，上传时间 **2026-02-21**，认证专家中国科学院大学张三国教授）— **WebFetch 200 全文逐字**：一致性检验定义、逻辑传递性偏差、CR 作为反馈工具、RI 表 n=1..11（0/0/0.52/0.89/1.12/1.26/1.36/1.41/1.46/1.49/1.52）、CR<0.10、层次总排序一致性、λmax≈5.073→CI=0.01825→CR≈0.016 实例、1–9 标度表、几何平均法权重。**第一独立域（中文权威科普一手，认证立场已登记）**。
- `https://iris.unipa.it/bitstream/10447/105641/1/Anna_Errore_tesi.pdf`（意大利巴勒莫大学学位论文《ADVANCED STATISTICAL TOOLS FOR SIX SIGMA AND OTHER INDUSTRIAL APPLICATIONS》）— **WebSearch 快照逐字**：`CI=(λmax−n)/(n−1)`、Saaty 随机矩阵生成 RI、`CR=CI/RI`、阈值 **n=3→0.05 / n=4→0.08 / n>5→0.1**、`n(n−1)/2`、Ishizaka & Lusti「consistency is not necessary…but definitely desirable」、Belton&Gear/Dyer 批评线索。**Bash curl 403 / 5,549B 拦截页 ⇒ 如实按快照登记，未冒充一手全文**（**第二独立域，学术一手但取证口径降级**）。
- `https://research.sabanciuniv.edu/id/eprint/48891/1/10384999.pdf`（Sabanci 大学《MODELING THE SUPPLIER SELECTION PROCESS FOR MECHANICAL PARTS》）— **WebSearch 快照逐字**：「inherent in AHP」、5/3 不在标度、15 超上限、Saaty 1977 CI 与 1980 CR、RI 为随机矩阵 CI 平均、「acceptably consistent if … ≤ 10 percent of the C.I. of the random index」、1–9 标度五方案比较、特征向量法完整矩阵与组合增长两缺陷。**第三独立域（学术一手，快照口径）**。
- `https://repozytorium.uwb.edu.pl/jspui/bitstream/11320/2189/1/02_Ewa%20ROszkowska.pdf`（《RANK ORDERING CRITERIA WEIGHTING METHODS – A COMPARATIVE OVERVIEW》）— **WebSearch 快照逐字**：`CI=(λmax−n)/(n−1)`、`CR=CI/RI ·100%`、`CR≤10%` 接受、「The calculated priorities are plausible only if the comparison matrices are consistent or near consistent」、「not sensible to use the method for a large set of criteria」、ROC/RR/RS 与 AHP 权重对照表。**第四独立域（学术综述，交叉核验）**。
- `https://baike.baidu.com/item/层次分析法`（中文百科快照，与科普中国**同源表述**，仅作口径一致性交叉，不单列为独立结论来源）+ `https://www.mdpi.com/2071-1050/13/23/13483`（本技能 §十已引，CR/±25% 敏感性，按「合」登记不重述）。
- **判非**：`Random Index` / `RI 值` / `1-9 标度` / `整数标度` / `一致性不等于` / `逻辑传递性` / `一致性检验的能力边界` 全库 SKILL.md **0 命中**；`CI/RI` 1 命中为本技能 §「加权决策矩阵」既有 CR 口径（口号级），`AIP` 3 命中全为 `AIPromptsHub` 子串（异命题）；`Saaty` 命中在 §十 rank reversal 论争（异命题）。与 §十（选项集增删）、§十二（非补偿/veto）、§十三（门型）、§十四（DQ 六要素）、§十五（VOI 四尺）、§十六（诱导方式）逐条分工，均不并存。按 rules/07「优＝加厚现有」，0 新建 / 0 合并 / 0 删除；豆包自留地 **WB 0 落地**。

