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

## 七、决策日志与校准训练（来源：brierscore.com / digitaladvisory.com，2026-11-07 实拉）

**核心原则：决策 ≠ 结果**。好决策（当时信息下合理）可能结果差，坏决策可能侥幸赢——只评过程，因为过程是唯一可控的。

**决策日志七字段（结果出来前写，防事后偏差）**：
1. 决策内容与备选方案 2. 最强证据 3. 概率估计（必须给数字，"大概"不可结算）4. 最大不确定性/最大假设 5. 预期结果+置信度 6. **改主意触发器**（什么证据出现我会改变判断）7. 评审日期（何时对账现实，过期不评=日志退化为档案）

**日志腐坏四征兆（digitaladvisory）**：事后补写（=给未来写的新闻稿）、预期写得太模糊（怎么都不算错）、只记舒服的决策、写给未来读者看的体面话。有任一征兆，日志已失效。

**按桶校准复盘（brierscore.com 预测日志法）**：定期按概率桶（0.5-0.6/0.6-0.7…）汇总——说 70% 的事是否约 70% 发生？哪类问题主导错误？一次只修一个重复错误（如基率忽视/过度自信），下 5 个决策强制应用（如">500 元支出前必须找一个反证来源"）。

**与 MCDA 的分工**：本节管"决策后学习闭环"（时间维度）；§六 MCDA 管"单次多方案结构化对比"（空间维度）。

## 八、期望价值/期望效用 + 信息价值（EVPI）（2026-11-08 实拉）

把"拍分/加权"升级为**概率化期望决策**：当选项结果含不确定状态（各状态有概率 pⱼ）时，用期望而非单点估值，并能量化"是否值得再调研"。

**① 期望货币值 EMV / 期望效用 EU**
- EMV(i)=Σⱼ pⱼ·Rᵢⱼ（Rᵢⱼ=选 i 时状态 j 的收益）；选 argmaxᵢ EMV。
- 期望效用 EU=Σ pᵢ·u(结果ᵢ)；u(·) 为效用函数（风险厌恶者 u 为 concave，如 u(W)=√W 或 log W）。**EU 与 EMV 排序可能不同**——EMV 只看钱，EU 看"钱的效用"；大额/高风险下 EU 更稳（圣彼得堡悖论即因线性期望失真，D. Bernoulli 1738 用对数效用解）。
- 适用：结果有概率、金额大、风险态度显著时（保险/投资/赌注），优先 EU 而非 EMV。

**② 信息价值 EVPI（决定"该不该再调研/买情报"）**
- EV|PI = Σⱼ pⱼ·(maxᵢ Rᵢⱼ)（若事先已知状态 j，每状态选最优 i 的期望）；
- EVPI = EV|PI − EMV。即"消除不确定性"最多值多少钱。
- **判读**：报价 > EVPI → 拒买情报（不值）；报价 ≪ EVPI → 可买；EVPI≈0 → 当前不确定性不影响最优选择，无需再调研（直接定）。这是"调研/等待/买数据"决策的硬上限。
- 偏信息价值 EVPPI：只对少数关键参数求完美信息，比全模型 EVPI 更常用于研究优先级（PCORI）。

**③ 风险 vs 不确定性（Knight 1921）**
- 风险=结果集与概率可知（保险/频率）；不确定性=概率本身未知、无参照类（Knightian）。EVPI/EU 仅适用于"风险"；纯不确定性须降级为情景分析+专家判断，不可硬套概率。

**④ 行为边界（防过度迷信期望）**
- Allais(1953)/Ellsberg(1961) 悖论：真实人在同批选择中会违反独立性/确凿性原则且偏好稳定不改——EU 是**规范基准**非描述模型；选项含"确定性组件"或"模糊概率"时，结论须标注"与 EU 偏离风险"。
- EU 计算对输入敏感：u(·) 形态、概率估计、结果取值任一错 → 排序翻转；须做 §六④ 敏感性。

## 九、来源（2026-11-07 + 2026-11-08 实拉）

### 2026-11-08 新增（期望效用/EVPI，WebSearch 交叉核验）
- EVPI 定义与公式 EVPI=EV|PI−EMV、投资三选项例：en.wikipedia.org/wiki/Expected_value_of_perfect_information（2026-11-08）
- EVPI=WS−RP、报童问题例：lancaster.ac.uk STOR-I 讲义 Rebekah Fearnhead (2025)
- EVPI=E_Θ maxⱼ NB − maxⱼ E_Θ NB、EVPPI 公式：pcori.org Value of Information and Research Prioritization（2026-11-08）
- 自适应管理 EVPI=E_s[max_a U(a,s)]−max_a E_s[U(a,s)]：Springer 10.1007/978-3-031-99739-6_23（2026-11-08）
- 期望效用 EU=Σ pᵢ·u(结果ᵢ)、风险态度、圣彼得堡悖论：biz.libretexts.org Risk Management 3.4 Choice under Uncertainty（2026-11-08）
- vNM 四公理(完备/传递/连续/独立)、Allais/Ellsberg 悖论、Knight 风险vs不确定性：pressbooks.calstate.edu criticalthinking ch12（2026-11-08）

### 2026-11-07 原来源

- Weighted Decision Matrix / Pugh：skillmd.ai/skills/decision-matrix-1；ruleskill.com/skills/iflytek/decision-matrix
- Pre-Mortem / Opportunity Cost / ICE / RICE / Eisenhower / 10-10-10：hub.decision.ai/skills/nickcrew/decision-maker；skilld.dev/gh/iflytek/skillhub/decision-matrix
- 加权 Pros&Cons + Type1/Type2 门（贝索斯）：github.com/alivirgo/Major-AI-Skills/blob/master/skills/pros-and-cons-table/SKILL.md
- MCDA 敏感性分析（OAT/阈值/蒙特卡洛/情景）+ AHP 加权求和：ecologysci.com/posts/multicriteria-decision-analysis-for-ecosystem-services-a-comprehensive-framework-for-assessment-optimization-and-validation
- AHP 成对比较/一致性比率 CR/±25% 敏感性：mdpi.com/2071-1050/13/23/13483
- 加权和 V(a)/归一化/超排序一致性指数/排名稳定性 RS：sustainablecatalyst.com/?p=2841
- TOPSIS 正负理想解 + AHP/TOPSIS 敏感性：tandfonline.com/doi/full/10.1080/14786451.2023.2167999

## r708A 下沉：深不确定下不预测、改压力测试（RDM / DMDU，2026-11-08 实拉）

> 与上文 EU/EVPI 分工：EU/EVPI **假定概率分布已知或可估**，回答"再调研值不值"；RDM 处理**多方连概率分布与模型都无法达成一致**的深不确定，回答"不预测未来也能选什么"。两者是互补的两条决策轴，不互相替代。

- **XLRM 是决策框架，不是分析产物**：`X` 外部不确定因素 / `L` 可控杠杆（策略）/ `R` 二者到结果的关系（模型）/ `M` 绩效度量。**先定 XLRM 再跑模型**；缺 M 就无法定义"策略失败"，缺 X 的杠杆清单会把假设藏进模型里。判据：说不出这四格，就别开始算。
- **目标从"最优"换成"跨未来够用"（satisficing）**：深不确定下不找单个最可能未来去优化，而是让策略在**大量似然未来**里都达到阈值；用"牺牲峰值表现换低敏感性 / 保留未来选项"作为鲁棒定义。判据：报结论时给**达标比例与阈值**，不给"最优方案"四个字。
- **核心动作是压力测试而非概率加权**：RDM 在成百上千组假设上跑模型、把每组当**同等可能**来试探，不赋似然权重；与蒙特卡洛（按分布抽样估期望）方向相反。经典提问是"**要我们相信哪些假设成立，才会弃 A 选 B**"，把分歧从"谁预测得准"转成"结论依赖哪条假设"。
- **场景发现（scenario discovery）找的是失败箱，不是叙事场景**：用 PRIM / CART 在参数空间里圈出"策略未达阈值"的输入组合；箱体三指标同时权衡 **coverage**（覆盖多少政策相关案例）/ **density**（箱内尽量少决策无关输入）/ **interpretability**（能用少数关键参数说清）；用 **resampling test** 验可复现、**quasi-p-value** 估"这个约束是否偶然"。判据：输出的是可机检的**参数边界**，不是三五个故事线。
- **鲁棒性判据的选择本身会改变排序**：domain criterion / regret（`Max_i(u_ij) − u_ij`）/ satisficing 三档没有"所有情形下最好"的一档，**不同判据常给出不同策略排序** ⇒ 判据必须在问题框架阶段选定并写明，不允许跑完再挑一个支持既定结论的。
- 判据：**深不确定下的产出是"策略 + 它在哪些假设下失效 + 补救触发条件"，不是单点最优解**；自适应策略（随新信息演化）通常比静态策略更鲁棒，代价是复杂度与近/远期投资拆分。

**来源（2026-11-08 实拉，逐串核验）**：
- `uncertainfutures.github.io/theory/scenario-discovery/` — HTTP 200 / 19,687B，命中 coverage·density·interpretability·PRIM·CART·quasi-p-value·resampling·threshold。
- `www.rand.org/content/dam/rand/pubs/research_reports/RR1900/RR1932/RAND_RR1932.pdf` — **HTTP 403（正文未取到，如实登记不冒充命中）**；其 XLRM / satisficing / 与蒙特卡洛的分工由下列 4 个独立域交叉补足：
- `tile.loc.gov/.../2024739970.pdf`（RAND 科罗拉多河报告，WebSearch 摘要正文命中 XLRM / satisficing / scenario discovery）；`www.edgechat.ai/robust-decision-making`（XLRM 四要素 / regret / PRIM-CART 细节）；`sciencedirect.com/science/article/abs/pii/S2215016126003183`（OSeMOSYS-RDM：LHS 抽样 + PRIM 场景发现）；`onlinelibrary.wiley.com/wol1/doi/10.1111/j.1539-6924.2007.00940.x/references`（Lempert & Collins 2007：三种鲁棒判据与预防原则对照）。

## 十、排序反转与权重—量表对齐（2026-11-08 实拉，r715C）

> 与 §六④ 敏感性分析的**分工声明（判重结论）**：§六④ 处理「**权重变了**排名会不会翻转」（OAT / 阈值 / 蒙特卡洛 / 情景，输出 RS）；本节处理「**选项集变了**（增删或复制一个备选）排名会不会翻转」——成因是相对归一化而非权重假设，属另一条轴，互补不覆盖。来源：`sciencedirect.com/science/article/pii/S0895-7177(11)00785-0`《On rank reversal in decision analysis》+ `sciencedirect.com/science/article/abs/pii/S0377221799000405`《On the relativity of relative measures》+ 墨尔本大学 CEBRA《Uses and Misuses of MCDA in Environmental Decision-Making》PDF + USP 收录 Dyer《Remarks on the Analytic Hierarchy Process》PDF，4 独立域交叉；`rank reversal` 全库仅 1 处泛用、`秩反转` / `IIA` / `Distributive` / `Ideal mode` / `absolute scale` 全 0 命中。

- **r715C-1 排序反转（rank reversal）与无关方案独立性 IIA**：增删（甚至复制）一个备选会改变既有 A/B 的排序，极端情形 **total rank reversal**（最优直接变最差）；ScienceDirect 逐字 `the alternatives' order of preference changes when an alternative is added to or removed from the decision problem`、`Such rank reversals violate the invariance principle of utility theory`。IIA 公理源流：Luce & Raiffa 1957 axiom 7 `If an act is non-optimal ... it cannot be made optimal by adding new acts`；Belton & Gear 1983 发现「加入新副本」即可翻转；Dyer 1990 据此判定 AHP 不可接受；Harker & Vargas 反驳为理论误用。TOPSIS 同样有此现象。⇒ 判据：**决策结论必须声明「在哪个选项集下成立」**；增删候选后重跑，不沿用旧排序；与 §六④ 并列两条必检轴（权重扫描 + 选项集扰动），只做前者不算稳健。
- **r715C-2 Distributive / Ideal 两种合成模式须先选，且「保序」不总是对的**：EJOR 逐字 AHP `now supports two types of synthesis procedures – one that preserves rank and one that does not`；`Distributive` 把每准则下备选得分归一到和为 1 ⇒ 得分依赖**其他备选表现**，是排序反转的机制根源；`Ideal` 只除以该准则最优得分 ⇒ 保序。但**不能为了「不反转」盲目换法**：Luce & Raiffa 自己承认全保序 `yields unreasonable results`，Tversky 等给出一批「反转本应发生」的实证（context-dependent preference），Vargas 1997 反例证明乘法合成虽保序却在已知真值下给出无效答案；保序方法有无穷多种。⇒ 判据：先判本次决策**该不该受无关备选影响**，再选模式并写明理由；选项集是封闭固定的用 Ideal，允许「参照系随候选变化」的用 Distributive 并对扰动做复核。禁止把 rank reversal 一律当 bug 修掉。
- **r715C-3 权重脱离量表无意义；swing 式诱导与多利益相关方聚合前提**：墨尔本 CEBRA 逐字 `criteria weights, taken on their own, are meaningless`、`weights and performance scales must be aligned`；权重反映的是**该准则上备选的实际取值范围**（Edwards & Barron 1994 逐字 `weights reflect the range of the attribute (criterion) being weighted, as well as its importance`），改量表必须同步改权重，否则只重标定评分尺度就能翻盘（`the final ranking of options can be sensitive to changes in the performance scoring scales`）。Dyer 1990 p.256 诱导法：先告知决策者各准则**实际变动区间**，再问「从最差到最好这一整段变化」相对另一准则同等变化的重要度（SMART/swing 思路），而非抽象问「哪个更重要」。多利益相关方在未定义指标尺度时各按心中不同量表给权重，`any aggregation of these individual weights into group weights rather meaningless`。改用**绝对标度**（高/中/低，Saaty 1987 absolute scale）可使排名不随选项集变化。⇒ 判据：与 §四硬护栏「权重必须由用户确认」互补——那条管**谁来定**，本条管**定之前必须先固定 0/1 端点含义**；报加权结论时附「量表端点定义」，跨方比较先统一量表。

**提升层**：可复用 Skill（多方案权衡）/ 工作流（结论稳健性声明）。触发词：rank reversal、秩反转、total rank reversal、IIA、Luce-Raiffa axiom 7、Belton & Gear、Dyer 1990、Distributive/Ideal 合成模式、absolute scale、权重与量表对齐、swing weighting、量表端点、组权重不可聚合、选项集扰动复核。

## 十一、来源（2026-11-08 r715C 实拉，逐串核验）

- `www.sciencedirect.com/science/article/pii/S0895-7177(11)00785-0` —《On rank reversal in decision analysis》：定义、total rank reversal、IIA 公理源流、AHP/TOPSIS 双方法、Belton&Gear/Dyer/Harker&Vargas/Saaty 论争。
- `www.sciencedirect.com/science/article/abs/pii/S0377221799000405` —《On the relativity of relative measures》：Distributive vs Ideal 两模式逐字、Saaty 1994 要求显式选择、Tversky 等「反转本应发生」、Vargas 1997 乘法合成反例。
- `cebra.unimelb.edu.au/__data/assets/pdf_file/0011/2220887/0607_0610.pdf` —《Uses and Misuses of MCDA》：权重脱离量表无意义、Edwards&Barron 原句、Dyer p.252/p.256 诱导法、多方聚合前提、绝对标度。
- `edisciplinas.usp.br/pluginfile.php/8024038/mod_resource/content/2/Paper%202.Remarks-on-the-analytic-hierarchy-process.pdf` — Dyer《Remarks on the AHP》：A4 稀释 8/18→9/12 的数值例、hierarchic composition 失效、supermatrix 175 次比较的成本量级。

## r733B · 非补偿性决策、优超关系与输出类型（全文见 `references/down_DI_r733B_补偿性优超输出类型.md`，零丢失）

摘要：①加权求和是补偿型，致命短板可被高分抹平，有硬约束准则须换非补偿结构并显式列 veto；②权重语义随方法变（TOPSIS 汇率 vs 优超法投票权），阈值是外生决策人输入非数据估计，须做阈值敏感性；③先定输出类型（选择集/全序/归类）再选 ELECTRE 成员，不可比与不完整排序是合法结果。详情查存档文件。

## 十二、多主体偏好聚合：循环、不可能与议程（2026-11-11 r736B 独立实拉 · DI）（全文见 `references/down_DI_r736B_多主体偏好聚合.md`，零丢失）

本节全文已下沉至 `references/down_DI_r736B_多主体偏好聚合.md`，摘要：保留主题标题与关键判据，详情查存档文件。

## 十三、先分类决策门，再定流程权重（r740C 实拉，2026-11-14）

> 本技能 description 已声明「单向/双向门 + EVPI 停手线」但正文此前无对应章节，本轮补齐结构性缺口。与 §八 EVPI 的分工：EVPI **算**「再调研值不值」，门型 **定**「该用多重的流程、谁拍板、多快拍」，两者互不替代；与 §七 决策日志（Brier 校准）互补：那条管「预测准不准」，本条管「选错能不能退」。
> 来源：rework.com《One-Way vs Two-Way Door Decisions: Bezos's Decision Framework》（Tara Minh，更新 2026-10-12）WebFetch 200 全文逐字（内含 2015/2016 股东信原文引述与对照表）；rufuspollock.org 转录的 2016 / 2017 股东信英文原文；澎湃新闻中文一手（贝索斯高速决策四条）；fasterthannormal.co / Dialogue Review（Colin Powell 40/70 与 70% 阈值）交叉。厂商/媒体二手立场一律登记，不作结论来源。

### 13.1 ★ 可逆性决定流程权重，与金额/风险/重要性不是同一问
官方逐字："A decision can be large and still reversible. A decision can be small and still locked in."（带退出罚则的三年合同、公开承诺日期、裁员公告 = 小但锁死；区域试点 = 大但可退）、"the framework is about the process, not the topic"、"Reversibility asks something sharper: what does being wrong cost, and how long does that cost last?"。Bezos 点名的失败模式是 "the heavy-weight Type 1 decision-making process on most decisions"。
- 判据：**跑 §六 MCDA 打分之前先出「门型」一行**；门型定的是流程重量、谁拍板、谁被咨询、要不要书面异议。把双向门送进重型流程，或把单向门当快决策，都是流程错配而非打分误差。与豆包自留地「按不可逆性选 HITL 审批模式」分工：那条是**动作执行层的确认门**，本条是**方案选择层的流程门**。

### 13.2 ★ 70% 是双向门专用启发式，不是研究阈值
官方逐字："The 70% rule belongs to the second column, not the first. Using it on a one-way door is a misreading, and it's the most common one."；"Both letters are Bezos's own statements of a management practice. Neither is a controlled study, so treat the framework as a judgment tool, not a measured result."；"It's a nudge to stop waiting, not a formula"。
- 判据：引用 70% 必须同时写「门型 = 双向」+「启发式、非实测」两个标签；**单向门上不能用它砍调研预算**（对照表信息门槛：单向门 "High, with time spent closing gaps"，双向门 "Around 70%"）。Colin Powell 40/70（40% 下限防赌博、70% 上限防拖延）是另一独立口径，别与 Bezos 70% 混成一个数。

### 13.3 ★ 双向门成立要靠「可设计的退出 + 回看日期」，不是口头可撤销
官方逐字："Often you can turn a one-way door into a two-way door by piloting, phasing, or adding an exit clause"、"Many 'irreversible' decisions are only irreversible because nobody tried to design the exit"、"A two-way door is only two-way if somebody looks back. Put a date on it"、"A reversible choice nobody revisits is effectively permanent"、"Confusing reversible with free. A reversible decision can still cost money, time, and credibility. The point is that the cost is bounded."
- 判据：决策日志固定三栏 **owner / 反转触发条件 / review date**；缺 review date 的「可逆」判定为事实单向门。可逆性是**可设计属性**（试点、分期、退出条款），不是固有属性；且可逆 ≠ 零代价，只是代价有界。输出推荐时先问五问：能否撤销 / 撤销代价（钱·时间·信任·士气）/ 谁被一起锁住 / 窗口多久关闭 / 能否缩小。

**提升层**：可复用 Skill（决策门分类前置门）/ 工作流（决策日志三栏）。触发词：one-way door、two-way door、Type 1 / Type 2 decision、可逆性、door classification、70% rule、nudge to stop waiting、exit clause、review date、disagree and commit、process not the topic。
**来源**：rework 2026-10-12 更新页 WebFetch 200 全文逐字 + 2016/2017 股东信原文转录 + 澎湃中文一手 + 两处二手交叉（2026-11-14 实拉）；`process, not the topic` / `nudge to stop waiting` / `exit clause` / `look back` 全库 0 命中，`单向门` 仅见于 `engineering/wb-artifact-verification` 的「上传是单向门」产物可达性隐喻（登记不复用）⇒ 净新。`wb-execute-discipline` / `wb-context-compressor` 为豆包自留地，WB 0 落地。

## 十四、决策质量 DQ：打分之前的六要素准入与最弱环（r744C 实拉，2026-11-14）

> 与 §十三（门型定流程权重）分工：门型答「这轮流程该多重」，本节答「这轮流程本身哪一段不合格」。与 `meta/ri-retrospective` §r742C（**复盘层**「决策质量与结果质量分栏」）分工：那条的落点在事后评价对象分离，本节的落点在**决策时刻、结果未知时**的准入清单；两轮结论不复用。≥3 独立域一手交叉。

### 14.1 ★决策质量 = 决策时刻的六要素过程判定，整体等于最弱一环
Spetzler / Howard / SDG 谱系（*Decision Quality*, Wiley 2016）定义六要素：**appropriate frame**（在解正确的问题、范围与人对）、**creative doable alternatives**（真选择集，「A decision with one option is not a decision」）、**meaningful reliable information**（证据及不确定性诚实陈述，非 advocacy）、**clear values and trade-offs**（事前声明要什么、愿意放弃什么）、**sound reasoning**（把证据连到选择的逻辑）、**commitment to action**（「A decision nobody executes was a conversation」）。链式规则逐字：「**overall quality equals the weakest element**」「**100% on five elements with a broken frame is a low-quality decision**」；「**Improvement effort goes to the weakest link, and stops when more effort isn't worth it**」。
- 判据：跑 §六 MCDA 打分**之前**先出六要素逐项评分（每项问「距 100% 差多少」，100% = 再投入不值得改善），整体取最小值；改进资源只投最弱项且边际收益转负即停。**禁把加权矩阵总分当决策质量**——那是方案排序，不是过程质量；五项满分而 frame 错仍是低质量决策。

### 14.2 ★按结果评分是学习机制污染，且无结构化记录时记忆会按结果重写决策
按结果给决策打分叫 **resulting**（Annie Duke, *Thinking in Bets* 2018）：逐字「**systematically promotes lucky recklessness and punishes sound judgment**」；学术一手 Vlek 1984 引文「**A decision is, therefore, a bet, and evaluating it as good or not must depend on the stakes and the odds, not on the outcome**」——理由是决策时刻 unchosen alternative 的结果永远不可观测，评价天然含不确定分量。Argumentree 逐字：「**A structured record makes the measurement honest; without one, post-hoc memory grades the decision the outcome deserved rather than the one that was made**」；可复核性判据是「could a **skeptic** inspect the frame, the alternatives considered, the evidence and its uncertainty, the stated trade-offs, the reasoning chain, and the execution plan — and find them adequate?」。
- 判据：决策日志必须在**结果未知时**写六要素评分并冻结留痕（含证据与不确定性、权衡、推理链、执行计划），事后补写一律标注为重构而非原始记录；DQ「**tests one decision**」，而「**enterprise decision excellence is the system that makes good decisions repeatable**」（治理 / 文化 / 有效性 / 组织记忆）是另一层 ⇒ 别把「同类决策反复出问题」当单次 DQ 打分去修。

### 14.3 ★诊断顺序由最弱项决定；更多数据 / 更强推演只补 information 一项
Grafium 官方逐字诊断例：「**A decision rich in alternatives but built on a poor frame should not have more alternatives generated; the frame should be reworked**」；「A decision with a clear frame, alternatives, information and values but **no commitment to action is a decision in name only**」；「The framework keeps both visible **without establishing in advance which element will be weakest**」。规范性边界逐字：「decision quality is **normative**」而 bounded rationality「is a **descriptive** theory of how humans actually decide」——混用会把「人常这么决策」当成「这样决策合格」。工具边界逐字：数字孪生输出「may contribute **conditional, modelled evidence** to the useful-information element … **They do not supply decision quality or sound reasoning by themselves**」；Argumentree 并列「**Sound reasoning — the element that turns those inputs into a defensible choice — is the one no framework supplies**」「**Better data inside a wrong frame is still a low-quality decision — the chain rule spares no element**」。
- 判据：拿到更强工具 / 更多数据 / 更多备选时，验收动作是**重跑六要素评分看最弱项是否已转移**，而不是继续往已达标项加料；六要素里只有 information 能被情报与模型抬高，frame / alternatives / values / reasoning / commitment 不随数据自动改善。

**提升层**：可复用 Skill（决策准入清单）/ 工作流（决策日志冻结留痕）/ RI 复盘（分层边界）。触发词：decision quality、six elements、appropriate frame、commitment to action、chain rule、weakest link、resulting、Annie Duke、Spetzler、100% 边际停手、normative vs descriptive、enterprise decision excellence、conditional modelled evidence。

**来源**：`https://www.argumentree.com/what-is/decision-quality?hl=en`（Last updated 2026-08-24，WebFetch **200 全文逐字**，含中英双页 `https://www.argumentree.com/zh/what-is/decision-quality`）+ `https://grafium.io/glossary/decision-quality-framework`（官方 glossary，WebFetch **200 全文逐字**）+ `https://symposium.org/wp-content/uploads/2021/12/global_perspectives_barometer_2016_final.pdf`（St. Gallen Symposium《Global Perspectives Barometer 2016》Info Box 3-1 六要素逐条与「linked as a chain … the weakest link will define the overall quality」，WebSearch 快照逐字）+ `https://dx.doi.org/10.1080/01446193.2019.1577559`（*Construction Management and Economics* 2019 论文，Howard 1988 / Spetzler 2016 六要素与 Vlek 1984 赌局引文，WebSearch 快照逐字）。四域交叉；Argumentree 自述为 argument-tree 产品方、其「第五要素无工具供给」属产品立场，仅取可迁移判据并登记；Bain *Decide & Deliver* 与 McKinsey 相关性证据按其自身口径标为 correlation，不作因果结论。
**判非**：`chain rule` / `weakest link` / `appropriate frame` / `commitment to action` / `Spetzler` / `six elements` / `Annie Duke` / `normative` 全库 `SKILL.md` **0 命中**；`decision quality` 1 命中与 `outcome bias` 1 命中均在 `meta/ri-retrospective` §r742C（复盘层评价对象分离，本轮取决策时刻准入层，互补不重述）；`resulting` 5 命中经查为 `resulting in` 类英文子串噪声。按 rules/07 去重铁律拍板「优＝加厚现有」，不新建、不覆盖复盘层结论。豆包自留地 **WB 0 落地**。A/B 两轮结论一律不复用。

## 十五、信息价值的四把尺与「必要 ≠ 充分」门槛阶梯（r748B 实拉 · 2026-11-15，3 独点）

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

## 十六、程序不变性：偏好是诱导方式构造出来的（2026-11-15 r752B 实拉，3 独点）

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

## 十七、AHP 一致性检验的能力边界与规模陷阱（r756A 实拉 · 2026-11-15，3 独点）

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

## 十八、影响图：把决策基（备选/信息/偏好）画成一张可校验依赖的有向无环图（r760C 实拉，≥2 独立域一手交叉，3 独点；正文下沉 `references/r760C_影响图.md`）：BN+决策/价值节点，三类节点+三类弧对应决策基三要素；信息弧表「决策时已知」的时序非因果、多决策须信息弧串成序列且图无环；相对决策树靠共享节点压指数分支，精度仍受概率/效用值质量约束、团队决策可显式表达信息不共享。是 §十五 VOI 的结构前置（信息弧画错 EVPI 也错）。

## 十九、前景理论：同一个决策换个说法就翻转，权重不是稳定偏好（r764C 独立实拉 2026-11-18，≥2 独立域一手交叉，3 独点）

> DI 前面各章假设「权重/排序能被稳定诱导出来」——§十六证明诱导方式会构造偏好，本章再进一步：**参照点本身可被措辞移动**，同一客观选项在「收益框」与「损失框」下被归到价值函数不同侧，风险偏好直接翻转。这解释了为什么用户「刚才稳健、现在激进」未必是前后矛盾，而可能是你换了表述。

- **r764C-1 ★评价的是相对参照点的变化量，不是绝对量；编辑阶段 situation-dependent，评价阶段才稳定**：前景理论（Kahneman & Tversky 1979）把决策分两阶段——「an editing phase, in which the problem is recognized and the decision framework is determined, and an evaluation phase, in which the alternatives are evaluated according to the problem recognition」；一手逐字「The former phase is situation-dependent and can be altered by slight differences in linguistic expression, whereas in the latter phase, once the problem is identified, situation-independent evaluations and decisions are made」。参照点是价值函数的原点、「is determined at the editing stage」，且「can easily be shifted depending on how the decision problem is edited」。⇒ 决策矩阵先固定「参照点写死是什么」（现状？预期？目标？——三参照点理论分底线/现状/目标），再 elicitation；同一批选项改了措辞（「保住 400」vs「损失 200」）后若权重变了，先归因于参照点被移动，不要直接改原始权重表或判用户非理性。

- **r764C-2 ★价值函数 S 型 + 损失侧更陡 + 小概率超权：四条可检验的行为预测**：ScienceDirect 逐字——价值函数「S shaped … convex below the reference point (people are risk seeking in the domain of losses) and concave above it (people are risk averse in the domain of gains)」，且「asymmetric, steeper below the reference point than above it … loss aversion」；概率权重函数「small probabilities are overweighted, and large probabilities are underweighted」。由此四条：**确定性效应**（面对收益偏确定选项）、**反射效应**（面对损失偏冒险）、**损失厌恶**（损失痛苦 > 等量收益快乐，1992 量化版至少约 2 倍）、**禀赋效应**（拥有后估值抬高：Kahneman 1990 马克杯实验，拥有者要价高于未拥有者出价，WTA>WTP 违背新古典「估值不受所有权影响」）。⇒ 把选项摆进决策矩阵前先标注它落在 gain 还是 loss 域；报「loss aversion 系数约 2」须标来源（1992 量化版）与实际是否本地验证；2020 跨国复制研究（n=4,098 / 19 国 / 13 语言）验证大部分原始结论可复制，但不是精确系数普适。

- **r764C-3 ★框架效应是偏好翻转不是噪声；参照点可以是「期望」而非现状**：ScienceDirect 逐字「the framing effect occurs when the same decision problem is perceived differently in different linguistic expressions in the editing stage」，且「By shifting the reference point, the same decision problem becomes risk-averse when the decision maker grasps the options in the gain domain, and risk-oriented … in the loss domain. Thus the framing effect can explain the reversal of preferences」。心理所 PDF（Lu 等）引入 Köszegi & Rabin 2006：参照点可以是**期望**而非现状——「an unexpected wealth of $400 is a gain, but receiving $500 with an expectation of $600 can be viewed as a loss」；并指出决策对象是「自己」还是「他人」会移动参照点（为自己决策时期望拿到 100% 作参照点，为他人决策时以 0% 作参照点），从而同一收益分配在自/他框架下风险偏好相反。⇒ 涉及「代用户做决定/给团队提方案」时，先声明以谁的期望为参照点；用户先稳健后激进，排查顺序=表述框架→参照点归属→gain/loss 域，与 §十六「诱导方式→输出量纲→诱导一致性」串联成完整诊断链；不靠「再问一遍求一致」掩盖框架效应。

**来源（r764C 独立实拉 2026-11-18，≥2 独立域一手交叉）**：
- `https://www.sciencedirect.com/topics/economics-econometrics-and-finance/prospect-theory`（ScienceDirect《Prospect Theory》百科条目 WebFetch 200 全文逐字）— 编辑/评价两阶段与 situation-dependent、参照点为价值函数原点且可移、价值函数 concave gain/convex loss/损失侧更陡、概率权重小超权大低权、框架效应致偏好翻转、Econometrica 1979 47:263-292 著录。**第一独立域·一手百科**。
- `https://www.sciencedirect.com/topics/neuroscience/prospect-theory`（ScienceDirect neuroscience 版《Prospect Theory》WebFetch 快照逐字）— 确定性/反射/损失厌恶/禀 endowment、Kahneman 1990 马克杯 WTP/WTA、S 型价值函数与 4.1 节、Tversky-Shafir 1992 sure-thing 违反。**第二独立域·一手百科**。
- 交叉快照（不冒充一手全文）：`https://ir.psych.ac.cn/bitstream/311026/32444/1/...pdf`（中科院心理所《Risk preferences in self-other decisions》PDF WebSearch 快照逐字，Köszegi-Rabin 参照点=期望、$400/$500/$600 例、自/他分配框架参照点 100% vs 0%）· 百度百科前景理论/风险决策机制（2020 跨国复制 n=4,098/19 国/13 语言、损失痛苦≥2 倍收益快乐、三参照点理论底线/现状/目标）。原始 1979 Econometrica 论文全文 PDF 未直接取得，按百科一手转述登记不冒充原文。
- **判非 / 去重**：`前景理论` / `prospect theory` / `损失厌恶` / `参照点依赖` / `框架效应` / `禀赋效应` 全库 SKILL.md 0 落地；`loss aversion`/`reference point` 仅在本技能 §十五 r748B 的判非串（明确写「全库 0 命中」，那里主落地是 VOI 四把尺）。r748B 判非已预留本主题，本轮正式展开、不覆盖其 VOI 结论。与 §十六程序不变性（诱导方式构造偏好）、§十五 VOI（该不该再调研）、§十七 AHP（逻辑自洽门）分工，不并存。与 r762/r761/r760 九模块结论不复用。**豆包自留地 WB 0 落地**。
- **未采纳**：价值函数/权重函数的具体参数拟合（α≈0.88/λ≈2.25 等）、累积前景理论的秩依赖权重公式、前景理论在金融/营销的具体应用案例（建模与场景细节，留给后续）。

## 二十、没有可信概率时的决策准则：minimax regret 与深度不确定性鲁棒性（r768C 实拉，≥2 独立域一手交叉，3 独点；正文下沉 `references/r768C_minimax_regret.md`）：Knightian 深不确定下 EU/EVPI 失灵，改用 Savage 极小化最大后悔；RDM/DMDU 用鲁棒性而非最优性选策略。与 §19 前景理论、§一 RDM 分工：本节点明「无概率时用什么准则」。

## 二十一、全局敏感性分析：在决策模型的诸多不确定输入里，谁真正驱动结果波动（r772C 独立实拉 2026-11-19，≥2 独立域一手交叉，3 独点）
> §十五 VOI 回答「该不该再收集信息」，但没有回答「先收集哪一个」；§二十 RDM 用 exploratory modeling 找稳健策略，其 vulnerability analysis 也要靠敏感性分析定位脆弱假设。本章补的是这个前置环节：**当决策模型有 k 个不确定输入时，用全局敏感性分析（GSA）把所有输入一起在其分布上变动，量化每个输入对结果波动的贡献，从而分清"该优先搞清的少数"与"可以直接固定的多数"**。
- **r772C-1 ★OAT 在非线性/有交互模型里会系统性漏判，十维一次一动留下 >99.75% 输入空间没探索**：一手逐字（healtheconomics.wiki 引 Saltelli 2019）「moving factors one at a time in ten dimensions leaves over 99.75% of the input space unexplored」，且局部导数「a valid measure only when the model is linear」——对 Xi 非线性时导数随取点变、输入间有交互时导数随其他输入值变；OAT 共享此缺陷，因为每次只动一个、其余固定，故**看不到交互**（一个输入的影响依赖于另一个输入的取值）。GSA 则让所有输入同时在其分布上变动，所以其指数能捕捉交互、并按"输入自身有多不确定"加权。更隐蔽的坑：不加权不确定性的排序会错——一个模型对某输入极敏感但该输入范围很窄时，它其实不是波动主因；GSA 的方差分解把"模型敏感度"与"输入不确定性"两者都计入。⇒ 决策模型做敏感性前先问：模型是否非线性、输入是否交互——只要有一条成立，OAT/单因素扰动就不能作为"谁重要"的结论依据。
- **r772C-2 ★Morris 筛选（便宜、定性）与 Sobol 方差分解（贵、定量）是两步，不是二选一**：两类方法按目的分工。Morris（elementary effects）：把每个输入离散成 levels，从随机点反复做 OAT 步长，得 elementary effect `E_j^i=[f(X^i+Δe_j)−f(X^i)]/Δ`，用 μ*（绝对值均值，衡量影响力）与 σ（标准差，标记非线性或交互）概括；r 次重复、d 个输入需 r(d+1) 次运行（r 常 4–10），便宜，主用于 **factor fixing**（低 μ* 与低 σ 的输入可在任意点固定）。σ/μ*>1 表示强交互/非线性（Nature 尾矿坝实例五参数全 >1 ⇒ 单因素法完全失效）。Sobol（variance-based）：无需线性/单调假设，把输出方差分解为各输入及交互项，一阶 `S_i=Var_Xi[E(Y|Xi)]/Var(Y)`（固定 Xi 可消除的方差份额），总效应 `S_Ti`（含所有涉及 i 的交互），**交互份额 = S_Ti − S_i**；Saltelli 设计两簇指数要 `N(k+2)` 次运行、N≥500（Nature 实例 N=2048、k=5 → 24,576 次），故工程上常先用 Morris 降维再对少数关键输入做 Sobol（Morris 可比 Sobol 省至多两个数量级）。S_i 高≈S_Ti 判"主效应加性"，S_i 低但 S_Ti 高判"只通过交互起作用、不能固定"。⇒ 报告固定两栏：输入 ×（μ*,σ）或（S_i,S_Ti,交互份额），并写明运行预算 r(d+1) 或 N(k+2)；结论分"factor prioritisation（优先搞清）"与"factor fixing（可固定）"两类，不要混为一谈。
- **r772C-3 ★GSA 结果条件于你给的分布，且"方差占比大"不等于"值得研究"——后者是 VOI 的判据**：三条边界逐字（healtheconomics.wiki 引 Saltelli 2010）：①「Every global result is conditional on the input distributions supplied, so an input given an arbitrarily narrow range ranks low even when the model responds strongly to it」——人为给窄范围会把强影响输入排低，排名只在所设不确定性空间内成立；②经典 Sobol 分解假设输入独立，相关参数要分组或用 Shapley effects，估计带 Monte Carlo 误差需对样本分块 bootstrap 给置信界；③最关键——「a large variance share also says nothing about research value unless resolving that uncertainty could change the decision」，Oakley & O'Hagan 证明平方误差损失下方差测度恰等于该组输入的完美信息期望值（接 §十五 EVPPI），但"一个输入即使占很大方差，若其任何合理取值都不改变最优选项，就无决策价值"。⇒ 决策落地顺序：GSA 先分清"哪些输入驱动波动"（factor prioritisation/fixing）→ 对关键输入接 §十五 VOI/EVPPI 判"搞清它值不值"→ 深不确定下再接 §二十 RDM 找稳健策略；GSA 给的是"看哪里"，VOI 给的是"值不值得看"，RDM 给的是"看不清时怎么选"，三者串联不互相替代。

**来源（r772C 独立实拉 2026-11-19，≥2 独立域一手交叉）**：
- `https://healtheconomics.wiki/concept/global-sensitivity-analysis`（HealthEconomics.wiki GSA 词条 WebFetch 200 全文逐字）— Saltelli 2019 定义、OAT 十维 99.75% 未探索、局部导数仅线性有效、Morris elementary effect 与 μ*/σ、Sobol S_i 公式与 S_Ti−S_i 交互、factor prioritisation vs fixing、N(k+2) 与 N≥500、输入分布条件性/相关输入/Monte Carlo 误差/Oakley-O'Hagan 研究价值。**第一独立域·一手百科**。
- `https://www.nature.com/articles/s41598-026-71253-3`（Nature Scientific Reports 尾矿坝滑动距离预测 WebFetch 摘要逐字）— Morris μ* 定主因、σ/μ*>1 判强交互非线性单因素法失效、Sobol Saltelli N=2048×2k+2=24,576 次、ΣS1=0.3596 而交互占 64.04%、S_Ti 与 S_i 分工实证。**第二独立域·期刊论文一手**。
- 交叉快照（不冒充一手全文）：`https://skillmd.com/skills/tools-only/sensitivity-analysis-guidelines`（SkillMD 方法分类表：Local OAT / Morris / Sobol 成本、μ*/σ 四象限、S_i 与 S_Ti 交互解读、Saltelli 采样数表）· `https://iris.unitn.it/retrieve/handle/11572/418690/796421/Di_Santo_PhD_thesis%20(25).pdf`（特伦托大学博士论文：Morris OAT 局限、Sobol 方差分解、Morris 作 Sobol 前置省两数量级）· `http://iris.unipa.it/retrieve/handle/10447/101163/131251/Mannina%20et%20al_iemss2014_207.pdf`（巴勒莫大学：μ* 因子固定、S_i/S_Ti 交互、相关因子分组）。
- **判非 / 去重**：`全局敏感性分析` / `Sobol` / `Morris 筛选` / `一阶效应` / `总效应` / `因子固定` 全库 SKILL.md **本体 0 命中**（初判命中串分散在 ci-context 配额、agent-guild 安全策略等异命题）。与 §十五 VOI/EVPI/EVPPI（该不该收集信息）、§二十 RDM/minimax regret（深不确定怎么选）逐条分工——那两章管"要不要查/怎么选"，本章管"先查哪个输入、哪些可直接固定"；与 §十六 AHP 权重敏感性（准则权重微调看排序翻转）不同层——那是单一方法内的稳健性检查，本章是对决策模型全部不确定输入的系统方差分解。与 r771/r770/r769 九模块结论不复用。**豆包自留地 WB 0 落地**。
- **未采纳**：Shapley effects 处理相关输入的数学、Sobol 各阶指数的 Jansen/Saltelli 估计量推导、Morris 轨迹采样设计、DTAR 等 moment-independent 方法（建模细节与异命题，留给后续）。

## 二十二、实物期权：当决定不可逆且环境高波动，「等待/扩张/放弃」本身是有价的权利（r776C 独立实拉 2026-11-19，≥2 独立域一手交叉，3 独点）
> §十三「双向门」管「可逆性决定流程权重」，但只给了启发式（pilot/phasing/exit clause），没有给「灵活性值多少」；§十五 VOI 管「再调研值不值」。本章补的是：**当投资不可逆、不确定性高时，把「未来还能改主意」这件事当期权定价，它可能是 NPV 之外的正价值**。
- **r776C-1 ★传统 NPV/DCF 假设「now-or-never + 被动持有」，实物期权给「管理灵活性」定价：Project Worth = NPV + Value of Options**：LibreTexts 官方教材逐字「Traditional capital budgeting techniques such as NPV, IRR, and PI assume that investment decisions are now-or-never: the firm either accepts or rejects a project today and then passively receives future cash flows」「Real options analysis recognizes that many investment projects contain managerial flexibility—the option to delay, expand, contract, abandon, or modify a project in response to new information」「This flexibility has value, especially in uncertain environments, and is often ignored by standard NPV analysis」。Investopedia 逐字「A real option gives businesses the flexibility to adjust their investments or projects in response to changing economic or market conditions」「the right, but not the obligation」。⇒ DI 落地：对高风险/不可逆选项，决策日志在 NPV 之外单列「本案保留了哪些后续权利（延迟/扩张/放弃/转换）」，它们可能是把「拒绝」变成「接受」的那一项；例（researchlab.pk 教学例）初始 NPV −$3M，50% 概率市场增长下扩张期权加 $5.5M 期望价值 ⇒ 项目价值 +$2.5M ⇒ 接受。
- **r776C-2 ★不确定性与价值的关系在传统 DCF 和实物期权里方向相反**：传统 DCF 里风险↑→折现率↑→NPV↓；实物期权里「greater uncertainty can increase project value when flexibility exists」「Upside outcomes can be pursued aggressively. Downside outcomes can be limited through abandonment or delay. As a result, uncertainty creates opportunity, not just risk」（LibreTexts §9.6.4）。ScienceDirect 实证（《Managerial flexibility, uncertainty, and corporate investment》）逐字「irreversibility creates an option value from waiting for the arrival of new information」「increased uncertainty reduces the amount invested ... due to an options value from waiting」，且该负效应在财务约束少、规模大的企业更明显（灵活性代理）。⇒ 落地：不要一见「不确定性高」就只调高折现率；先问「本案能否通过等待/分阶段把不确定性消解后再决定」，若能，不确定性可能是正价值而非纯扣分项；但不能反过来说「不确定性总是好事」——Investopedia 明写「ROV is applicable only when ... sufficient information flow, and sufficient funds to cover potential downside risks」。
- **r776C-3 ★期权是一组具体权利不是一句口号，估值既借金融期权术语又须承认主观性**：三类（Investopedia）—①项目规模：扩张/收缩；②项目寿命：启动/延迟/放弃/排序分阶段；③运营：工艺柔性/产品组合/运营规模；LibreTexts 另列 switch（换投入/产出）。估值映射：标的价格≈项目 NPV、行权价≈不可回收成本、到期≈决策时限、波动率≈风险；方法含二叉树、Black-Scholes、Monte Carlo（Investopedia；Aberdeen 油田论文用 binomial lattice 与 Black-Scholes 对延迟/扩张/放弃定价，报「DCF values lag those of the option values for the deferral and expansion options, ... abandonment option exhibited only a marginal change」）。但必须同时报主观性：「real options analysis is still often considered to be a heuristic」「the choice of the model itself is based on judgment and often a trial-and-error approach」「objective values cannot be mathematically determined with any degree of certainty」（Investopedia）。⇒ 落地：决策记录写「期权类型（哪一类）+ 行权触发条件（看到什么信号才扩张/放弃）+ 估值方法 + 主观性声明」四栏；不确定下用情景/区间而非单一 ROV 数，并注意「放弃期权对价值改变可能很小」这种实证反例（不是每个期权都值钱）。
**来源（r776C 独立实拉 2026-11-19，≥2 独立域一手交叉）**：
- `https://www.investopedia.com/terms/r/realoption.asp`（Investopedia 词条 WebFetch 200 全文逐字，Updated 2026-04-24）— right but not obligation、三类权利、NPV≈spot/不可回收成本≈strike/决策时限≈expiration、Monte Carlo、heuristic 主观性、适用与不适用条件。**第一独立域·金融教育一手**。
- `https://biz.libretexts.org/Courses/Aurora_University/Principles_of_Financial_Management/09%3A_Capital_Budgeting/9.06%3A_Real_Options_in_Capital_Budgeting_Overview`（LibreTexts 大学教材 WebFetch 200 全文逐字）— now-or-never 假设、delay/expand/abandon/contract/switch 五类、A vs B 项目例、uncertainty↑抬高价值、NPV 的 conceptual complement not replacement。**第二独立域·教材一手**。
- 交叉快照（不冒充一手全文）：`https://www.sciencedirect.com/science/article/abs/pii/S1059056008001275`（ScienceDirect 摘要逐字，irreversibility/等待期权价值/不确定性抑制投资与灵活性代理）· `https://blog.researchlab.pk/?p=524`（Project Worth=NPV+Value of Options 教学例与三类期权整理）· `https://abdn.elsevierpure.com/en/publications/on-the-valuation-of-natural-resources-real-options-analysis-of-ma`（Aberdeen 油田 ROA 论文摘要逐字延迟/扩张/放弃期权对比）。
- **判非 / 去重**：`实物期权` / `real options` / `管理灵活性` / `ROV` 全库 SKILL.md 本体 0 命中。与 §十三 双向门（可逆性定流程权重，给的是 pilot/phasing/exit clause 启发式）、§十五 VOI/EVPI（调研信息值不值）、§二十 minimax regret（无可信概率怎么选）、§二十一 GSA（先看哪个输入）分工：那四章管「要不要查/怎么选/先看哪里」，本章管「把未来可调整的权利本身当资产定价」。与 r772C GSA、r768C minimax regret 不复用。
- 豆包自留地 `wb-execute-discipline` / `wb-context-compressor` WB 0 落地。与 r775/r774/r773 九模块结论不复用。
- **未采纳**：Black-Scholes 在实物期权上的完整推导、二叉树格点定价数学、跳跃扩散与随机利率扩展（建模细节，留给后续）。

## 二十三、参考类预测：用同类历史结果的分布，替掉「我们这个项目不一样」的自估（r780C 独立实拉 2026-11-20，≥3 独立域一手交叉，3 独点）
> §十九前景理论管「参照点与框架怎么让偏好翻转」，是描述性偏差；本章管一个直接可用的去偏差程序：**当团队从本项目细节自底向上估成本/工期/收益时，强制先把同类项目的实际结果分布当基准，再允许有证据的偏离**。它落在决策前的输入校准层，不改 MCDA/VOI 的排序逻辑。
- **r780C-1 ★三步法与「先定参考类再看它指向哪里」的纪律**：三方一手一致（Wikiwand/Kahneman-Tversky、GovLoop/Flyvbjerg、becisions）：①识别一组过去的相似项目；②为要预测的参数建立这组项目的概率分布；③把当前项目放进该分布定位最可能结果。GovLoop 的 Flyvbjerg 版本补两条：样本「must be large enough to be statistically meaningful, but narrow enough so that the parameters closely match your planned project」；调整顺序是「First: Base Rate Then: Case-Specific Adjustment Not the reverse」，且必须是「Evidence-Based not Confidence-Based Adjustment」。Edinburgh Tram Line 2 实证（Wikiwand）：原估 £320M 含 25% 应急，RCF 算得 P80=£400M（57% 应急）/P50=£357M（40%），实际 2014 年开通晚三年、终值 £776M。⇒ 决策日志在自估之外固定三栏：参考类是什么/样本量多少/基准分布的中位数与 P80；没有参考类的成本工期估计按「未做外部视角校准」标注。
- **r780C-2 ★偏差有三类，RCF 只直接治第一类，后两类要靠 Governance**：一手期刊（Taylor & Francis 2025 研究议程）逐字区分：optimism bias（「a cognitive predisposition ... to judge future events in a more positive light than is warranted by actual experience」）/ uniqueness bias（「our project is different」致拒绝考虑分歧信息）/ strategic misrepresentation（「the deliberate distortion of information to steer a decision ... in the direction the advocate supports」）。Kahneman-Tversky 的原始机制是 inside view「focus is on the constituents of the specific planned action instead of on the actual outcomes of similar ventures」+ 忽略 distributional information；Flyvbjerg&Sunstein 把低估成本/时间/风险+高估收益称「planning fallacy writ large」。⇒ 报告「已用 RCF 去偏差」不能顺便宣称也防了Strategic misrepresentation——后者是激励问题，RCF 的 uplift 反而会被「故意先报低、等上调」利用（期刊原文：「project sponsors may intentionally set lower initial estimates knowing that later uplifts will increase the budget」）。
- **r780C-3 ★参考类选择本身是决策，且 RCF 的实测收益有条件、不是无条件更好**：「reference class tennis」问题（Wikiwand）：写心理学教材该取全部书/全部教材/只取心理学教材，越窄越接近 inside view、越宽样本越大但可比性越差；期刊逐字「If the reference class is too broadly constituted, it will not allow for accurate comparisons, while too narrowly selected and the resulting class would be too small to permit statistical smoothing」，且「RCF only outperforms EVM and Monte Carlo simulation when the degree of similarity ... is sufficiently high」。另有硬边界：罕见项目类型（核电站）凑不到足够样本、企业不愿披露敏感数据；批判性研究指出「clear evidence for the existence of optimism bias ... was mixed」、某丹麦大型公共项目纵向案例「the use of RCF did not improve the accuracy of cost estimates」，且「risk and uncertainty」被混同——历史分布可量化风险，unknown-unknowns 无法事后平滑。⇒ 落地：参考类须在看到它指向哪个结论之前冻结（防 reference class shopping / 幸存者偏差），先写纳入排除标准；报 RCF 结论同时报相似度、样本量、是否被操纵的可能与 uplift 依据，禁把「做了 RCF」当「成本Estimate已校准」。
**来源（C 独立实拉 2026-11-20，≥3 独立域一手交叉）**：
- `https://www.tandfonline.com/doi/full/10.1080/09537287.2025.2578708`（《Reference class forecasting: promises, problems, and a research agenda moving forward》WebFetch 200 全文逐字）— 三类偏差定义、inside/outside view、UK/Denmark 强制采用、参考类太宽/太窄、相似度门槛、罕见类型与披露问题、乐观偏差证据 mixed、丹麦纵向案例无改善、risk vs uncertainty、RCF 可被操纵。**第一独立域·期刊论文一手**。
- `https://www.wikiwand.com/en/Outside_view`（Outside view / Reference class forecasting 条目，WebFetch 失败；以 WebSearch 返回的一手全文逐字登记，不冒充 WebFetch 成功）— Kahneman-Tversky 发现、RCF 三步、reference class tennis 教科书例、Edinburgh Tram £320M/P80 £400M/P50 £357M/终值 £776M。**第二独立域·百科一手（降级登记）**。
- `https://govloop.com/have-you-fallen-victim-to-the-planning-fallacy`（GovLoop WebSearch 逐字）— 厨房改造 $18,658 预期 vs $38,769 实际、outside view 定义、Flyvbjerg 三步与样本「large enough but narrow enough」。**第三独立域·政策实践一手**。
- 交叉快照（不冒充一手全文）：`https://signalb4noise.com/en/reference-class-forecasting-strategic-decisions`（三步、P20–P90 超支分布表、Decision Sheet 十二栏、reference class shopping 幸存者偏差、均值不是决策数要用 P80/P90 配风险偏好）· `https://becisions.com/dictionary/terms/reference-class-forecasting`（outside view 替代 inside view、规划谬误与乐观偏差、选择参考类与诚实数据之难）· `https://probsee.com/p/Reference_class_forecasting`（base-rate neglect 起源、学生论文 34 天预估 vs 55 天实际、超支从 >30% 降到 <10%）。
- **判非 / 去重**：`参考类预测` / `reference class forecasting` / `planning fallacy` / `outside view` 在 DI 技能正文 0 命中；全库命中在 `meta/pdi-forecasting` §二表「参考类基率」一行（预测流程的基率步骤，异命题——本章管决策输入去偏差与参考类选择的治理）与 `meta/ti-critical-reasoning` 判非句里 base rate 一次提及。按去重铁律取「优＝加厚现有」落 DI 唯一技能，不改 PDI/TI。与 §十九前景理论（描述性偏差）、§十三双向门（可逆性定流程）、§二十 minimax regret/RDM（无可信概率怎么选）逐条分工。与 r779 三轮结论不复用。
- **未采纳**：RCF 与 EVM/Monte Carlo 的混合模型数学、uplift 货币化与风险缓解的定量权衡、超级预测者整合 base rate 的实证细节（建模细节与异命题，留后续）。

## 二十四、博弈论决策：当结果取决于他人怎么回应，单人加权矩阵就是框架错配（r784C 独立实拉 2026-11-20，≥2 独立域一手交叉，3 独点）
> §十二管「多人偏好怎么聚合成社会序」（社会选择/Arrow），本章管「对方会根据我的选择做最优回应」的策略互动——前者聚合给定偏好，后者把回应内生化。§十八影响图"未采纳"里 game tree 一句被本轮按不同粒度取用（策略互动判据，非影响图求解细节）。
- **r784C-1 ★先分四轴再选解概念，占优≠最优回应，Nash 是"无人能单方改进"不是"大家好"**：四轴逐字（fiveable/theeconprofessor）：同时 vs 序贯、合作 vs 非合作、零和 vs 非零和、完全 vs 不完全信息。占优策略"consistently outperforms other strategies regardless of opponents' choices"（fiveable 逐字）；best response 是给定他人策略下最大化自己收益，与占优不同。Nash 均衡逐字："no player can improve their payoff by unilaterally changing their own strategy, assuming all other players keep theirs fixed. In other words, each player's strategy is a best response to the strategies of the others."（theeconprofessor）；"Nash proved that every finite game has at least one Nash equilibrium, though it may involve mixed strategies"，多均衡时协调成为问题（Battle of Sexes）。⇒ 决策日志在跑 MCDA 前先写「对手是谁/同时还是序贯/能否签约束协议」，有策略依赖却用单人加权打分=框架错配。
- **r784C-2 ★混合策略的反直觉规则与序贯博弈的不可信威胁剔除**：混合均衡里"each player's probabilities are chosen to make the opponent indifferent between their pure strategies ... my probabilities are pinned down by your payoffs, not by mine"（econtutorials WebSearch 逐字，Matching Pennies p=½ 推导），随机化用于不可预测（bluffing/deterrence）。序贯用逆向归纳从终局倒推，得子博弈精炼均衡 SPNE——"a strategy profile that constitutes a Nash equilibrium in every subgame, including subgames that are never reached in equilibrium"（Selten 1965，econtutorials 逐字）；进入威慑例（在位者容纳 5/5、价格战 −2/−3）"The threat was never credible. Nash equilibrium tolerated a threat no rational player would carry out; subgame perfection rules it out"（econtutorials 逐字）。theeconprofessor 逐字补"Sequential games ... are analyzed using backward induction ... subgame perfect equilibria, which refine Nash equilibrium by eliminating non-credible threats"⇒ 报"对手威胁/承诺"先过 SPNE 筛不可信项，不把口头威胁当既定约束。
- **r784C-3 ★承诺=主动毁掉自己选项把不可信威胁变可信；有限重复会倒推瓦解合作**：Schelling《The Strategy of Conflict》(1960)"a player can gain enormously by destroying their own options. Burn the bridge behind your army, and retreat becomes impossible ... Your loss of freedom is the source of your power"；经济例子=过剩产能/违约罚金/ sunk cost into high-output technology，"Each of these changes the payoffs in the subgame, converting a non-credible threat into a credible one"（econtutorials WebSearch 逐字）。有限重复反向归纳：round 100 无未来双背叛→round 99 同理→全背叛，"Selten's chain store paradox (1978) ... A known endpoint destroys cooperation all the way back to the beginning"（econtutorials 逐字）；重复博弈才可能靠未来惩罚维持合作。⇒ 决策记录固定写「我能否可信承诺/毁掉哪些退路/博弈是否有明确终点」，有终点就要预期合作倒推瓦解。
**来源（r784C 独立实拉 2026-11-20，≥2 独立域一手交叉）**：
- `https://library.fiveable.me/microeconomic-analysis-for-business-decisions/unit-9/basic-concepts-game-theory/study-guide/CKAIKnAZV4QFEr52`（WebFetch 200 全文逐字）— players/strategies/payoffs、占优定义、混合策略、SPNE 精炼序贯 Nash、backward induction 从尾到头、合作/非合作、Shapley/Nash bargaining/core、CKR/贝叶斯均衡。**第一独立域·一手教学页**。
- `https://theeconprofessor.com/understanding-game-theory-a-beginners-guide-to-economic-decision-making`（WebFetch 200 全文逐字）— Nash 定义与每有限博弈至少一均衡（可混合）、混合策略不可预测用于 bluffing/deterrence、序贯用逆向归纳与 SPNE 剔不可信威胁、零和/非零和、完全/不完全信息。**第二独立域·一手教学页**。
- 交叉快照（WebSearch 逐字，WebFetch 被 Cloudflare 拦如实登记）：`https://econtutorials.com/game-theory-introduction/`（混合策略"我的概率由你的收益定"、Matching Pennies p=½、SPNE Selten 1965 定义、进入威慑不可信威胁、Schelling 承诺毁退路、chain store paradox）· `https://www.pearson.com/channels/ko-kr/microeconomics/study-guides/game-theory-and-strategic-decision-making-microeconomics`（占优/SPNE/可信威胁 sunk cost）· `https://www.codartium.com/strategic-interaction-and-game-theory-in-managerial-economics`（承诺与可信性、先手后手效应、战略互补替代）。
- **判非/去重**：`纳什均衡`/`Nash equilibrium`/`逆向归纳`/`backward induction`/`占优策略`/`可信承诺`/`subgame perfect` 全库 SKILL.md 本体 0（agent-evolution §r741C 命中是 performative prediction 的 Nash/Stackelberg 反馈均衡、异命题；DI §十八来源句仅"game tree 扩展"一句、§十八未采纳仅提"game theory 扩展形式博弈建模"，均非本体）。与 §十二社会选择、§十八影响图、§二十深不确定准则分工。豆包自留地 WB 0 落地。
- **改了就删**：§十八未采纳中"game theory 扩展形式博弈建模"一句，本轮按"策略互动判据"粒度取用（非影响图求解），不删除该未采纳（它说的是影响图求解细节，仍有效）。
- **未采纳**：Shapley 值公理化推导、重复博弈 folk theorem 完整条件、贝叶斯博弈均衡求解细节（建模细节与异命题，留后续）。

## 二十五、效用函数 elicitation：先把「风险态度」问出来，再谈期望效用最大化（r788C 独立实拉 2026-11-22，≥2 独立域一手交叉，3 独点）
> §八算 EU/EVPI、§十五算信息价值四把尺——它们都**假设效用函数已知**；本章管更前置的一步：**决策者自己的效用函数怎么测出来**。跳过这步直接用金额/人数当量代效用，等于把"风险态度"偷偷设成线性（风险中性），在涉及生死/大额不可逆的决策里框架就错了。
- **r788C-1 ★三种 elicitation 问法相同点不同：标准赌局变概率、确定等价变金额、权衡法消概率权重**：标准赌局（vNM）逐字（unict MCDA 综述）："what probability p would make you indifferent between receiving x amount for certain and a lottery, where you receive 100,000 dollars (max) with probability p and nothing with probability (1−p). Then, the indifference probability p is simply u(x). Then, we repeat the exercise for a number of other x-values (typically 5–7)."；50-50 变体："What is the sure payoff x for which you would be indifferent between a lottery that gives a 50%–50% chance to 100,000 and 0 and the sure payoff x? ... u(x)=0.5×u(100,000)+0.5×u(0)"；硬约束："the branches must be chosen so that the utilities of the corresponding consequences are known"。确定等价（CE）逐字（Myerson）："U(CE)=E(U(X))"，固定赌局问"多少确定金额与它等效"；SEP 逐字：风险规避判据"CE(X)<EU(X)，风险中性 CE=EU，风险寻求 EU<CE"，50-50 中 10 utiles/0 值 5 utiles、若 3 utiles 确定即无差异则是 risk averse。权衡法（TO，FDA 评论逐字）："robust to distortions in probability perception, because the same probability p is used on both sides of the indifference, the weight of the probability cancels out"。⇒ 决策日志写效用时须注明用哪种问法、p 或 x 的无差异点、5–7 个锚点是否齐。
- **r788C-2 ★曲线凹性=风险态度，且同一个人不同健康/财富水平态度相反**：凹（log）风险规避、凸风险寻求、直线风险中性（ejsei/SEP 逐字）；Arrow-Pratt 测度逐字（SEP）："the agent's risk aversion at any point x is equal to −u″(x)/u′(x)"，且"invariant under transformations of the utility function that preserve the preference relation (multiplication by a positive constant and addition of an arbitrary constant)"——效用只到正仿射变换唯一，绝对值无意义。FDA 评论逐字："individuals tend to be risk-seeking at low levels of health or survival and risk-averse at high levels. Gravely ill patients with few options often prefer a long-shot therapy, whereas healthy patients ... prefer safe bets." ⇒ 不能给决策者贴"你就是风险规避"的固定标签，须按结果水平分段问；概率轮（probability wheel）逐字（Lippincott）用于"minimizing cognitive biases that accompany the elicitation of percentages"。与 §十九前景理论分工：前景理论描述"参照点移动导致框架翻转"的**偏差**，本节能动地**测出**基准效用曲线供 EU 使用，二者互补不并存。
- **r788C-3 ★多属性效用的加性形式要过独立性门槛，否则须换乘性**：加性逐字（unict）："U(x1,…,xn)=k1·u1(x1)+…+kn·un(xn), k_i>0, Σk_i=1"，成立需两条件"(1) the criteria are mutually preferentially independent, and (2) ... additively independent"；若只满足 mutual utility independence 则用乘性形式"U=(∏(1+k·k_i·u_i)−1)/k，k>−1 且 k≠0，1+k=∏(1+k·k_i)"（Keeney & Raiffa 1976 给出独立性检验操作）。常风险容忍简化逐字（Myerson）："U(x)=−EXP(−x/τ)，τ 是风险容忍常数；只要测一个简单赌局的 CE 就能算出 τ，之后任意复杂赌局的 EU/CE 都可估"——但这是"常数风险容忍"假设下的便利，非普适。⇒ 决策日志用加权和前先问"准则是否偏好独立/加性独立"，不满足却仍用加权和是把乘性交互硬拍平；与 §六 MCDA 加权、§r733B 补偿性决策分工：那里给"补偿 vs 非补偿"的结构，这里给"效用值本身从哪来"。
**来源（r788C 独立实拉 2026-11-22，≥2 独立域一手交叉）**：
- `https://plato.stanford.edu/entries/risk/`（WebFetch 200 全文逐字）— 期望效用定义、CE/EU 风险态度判据、凹性/凸性、Arrow-Pratt −u″/u′ 与正仿射不变性、50-50 10 utiles 例。**第一独立域·一手百科**。
- `https://home.uchicago.edu/rmyerson/teaching/util206.pdf`（WebSearch 全文片段逐字）— U(CE)=E(U(X))、vNM 1947 论证、常风险容忍 U(x)=−EXP(−x/τ)、单赌局 CE 定 τ、独立赌局 CE 可加。**第二独立域·一手教材 PDF**。
- 交叉快照（WebSearch 逐字，WebFetch 被 Cloudflare/CloudFront 拦如实登记）：`https://www.iris.unict.it/retrieve/...S0377221724005988-main.pdf`（MCDA 五十年综述：标准赌局 p=u(x)、5–7 x 值、50-50 CE 变体、分支已知效用、加性 U=Σk_i u_i 两独立条件、乘性形式与 k、Keeney&Raiffa 1976）· `https://ejsei.com/EJSE/article/download/55/54/62`（vNM 1944 必要充分公理、CE 法 U(C)=pU(A)+(1−p)U(B)、$0=0/$40000=1 与 $10000 给 50-50 得 U($10000)=0.5、凹/凸/线性风险态度）· `https://www.regulations.gov/comment/FDA-2025-D-3217-0008`（SG/CE/TO 三法逐字、低健康 risk-seeking 高健康 risk-averse）· `https://journals.lww.com/plasreconsurg/Fulltext/2014/10000/...`（标准赌局概率轮、u 值 0–1、风险偏好 u 曲线）。
- **降级如实登记**：unict PDF（Just a moment 拦截）、regulations.gov（CloudFront 403）、iris/ejsei WebFetch 均未取全文，以 WebSearch 逐字片段登记，不冒充 WebFetch 200；核心三独点由 SEP WebFetch 200 全文 + 多源逐字支撑。
- **判非/去重**：`效用函数 elicitation`/`standard gamble`/`certainty equivalent`/`Arrow-Pratt`/`多属性效用` 全库 SKILL.md 本体 0（§八 EU/EVPI、§十九前景理论、§六 MCDA 加权均异命题）。豆包自留地 WB 0 落地。
- **未采纳**：vNM 四公理（完备/传递/连续/独立）的形式化证明、多属性效用独立性检验的操作题设计、Savage 主观期望效用公理（异命题/建模细节，留后续）。

## 二十六、非补偿性排序 ELECTRE / PROMETHEE：一个准则差到不可接受，别的准则优异补不回来（r792C 独立实拉 2026-11-22，≥2 独立域一手交叉，3 独点；正文下沉 `references/r792C_非补偿性排序_ELECTRE_PROMETHEE.md`）：§六 MCDA 加权、§r788C 效用 elicitation 管「权重怎么定、效用从哪来」，本章管前置问题——**加权和默认可补偿，out ranking 默认不可**。选方法=选补偿逻辑（SINTEF 逐字），方法选择对结果影响可大过换决策者。**独点1** out ranking 假设 DM 不愿/不能给准则间 trade-off，故一准则的极差不能被另一准则极好补偿；out ranking relation 四态（A P B 严格偏好 / 逆偏好 / A I B 无差异 / **A R B 不可比**），不可比是一等输出不强行全序。**独点2** ELECTRE 走 concordance（多数准则支持）+ non-discordance（无准则强烈反对）双门槛、veto 可否决，ELECTRE III 有时排不出唯一最优（适合做短名单）；PROMETHEE 每准则定偏好函数 `P_i=F_i[d_i]∈[0,1]`、聚合 `π(a,b)=ΣP_i w_i`，PROMETHEE I 偏序图、**II 用净流 Φ=Φ⁺−Φ⁻ 给全序**，六种偏好函数可选。**独点3** 输出须附敏感性分析（权重/得分/阈值一微调排序可能翻），代价是要 elicitation 出 indifference/preference/veto 阈值（对 DM 常不直观）；与 §r788C 分工：那里测效用值本身，这里定能否用加权和的补偿结构。判重：ELECTRE/PROMETHEE/outranking/concordance/净流 全库本体 0，豆包自留地 WB 0 落地。**三独立域逐字来源 + 判非全段见下沉文件。**

## 二十七、决策滞后 hysteresis：单阈值必震荡，切换规则要有状态与滞回带（r795B 独立实拉 2026-11-22，≥2 独立域一手交叉，3 独点）

§八 EVPI 管「该不该再调研」、§十五 VoI 四把尺管「买哪种信息」，本章管**执行层的切换决策**：在噪声信号下，「超过阈值就切」会因反复越线产生高切换成本，正确形态是带锁存状态的双阈值。

**独点1** 判据：实现必须含锁存状态——ON 条件 `PV≤T_low`、OFF 条件 `PV≥T_high`、带内 `state:=prev`；只有单一比较器 `PV vs T` 即判为必 chattering。CMU 讲义逐字：hysteresis 源于「internal state causes the output response to vary based on the history of the input」，双阈值使「small noise variations around a threshold level will not trigger a change」。

**独点2** 滞回带 `ΔH=T_high−T_low` 必须成对配置且 `T_high>T_low`；`ΔH` 要覆盖信号峰峰值噪声，并与最大允许切换频率联动。混合系统实现须让 flow 集 `μ≤δ` 与 jump 集 `μ≥δ` 重叠；边界无缝拼接时「噪声 ε<δ 不误切换」不成立（arXiv:1910.02026 逐字：hysteresis gap prevents chattering）。

**独点3** 决策记录须写明切换成本与滞回带取值理由；若策略切换、告警升降级、资源扩缩容只有一条阈值，判为「未计入切换成本」。与 §十五「单向/双向门」分工：门定流程与谁拍板，本条定状态机的上下界。

- **判重：`hysteresis`/`滞后阈值`/`双阈值` 本体全库 0；与 §八 EVPI、§十五 VoI、单向/双向门分工不复用。豆包自留地 WB 0 落地。**
- **来源与诚信**：https://courses.ideate.cmu.edu/16-223/f2018/text/ex/Arduino/input-hysteresis/input-hysteresis.html（CMU IDeATe 16-223，2018 秋，WebFetch 200 逐字：历史依赖定义 / light_threshold 高于 dark_threshold / 小噪声不触发）；https://arxiv.org/html/1910.02026（Casau 等，arXiv:1910.02026，2019-10-04，WebFetch 200 逐字：hysteresis gap prevents chattering / flow μ≤δ 与 jump μ≥δ 重叠）。无。`2–3×噪声` 一类具体倍数非一手来源给出，未写入。 逐字全文与判非见 `references/r795B_决策滞后.md`。

## 二十八、Cynefin 分域：先定因果可知性再选动作链（r796B · 全文下沉）

> 四域（Clear/Complicated/Complex/Chaotic）+ 第五域 Confusion + 四条动作链（sense-categorize-respond / sense-analyze-respond / probe-sense-respond / act-sense-respond）+ 域迁移条件 + Cynefin.io 与 OpenLearn 一手逐字与判非，全文见 `references/r796B_Cynefin.md`（23 行）。使用本方法时以该 references 为准，本节仅留路由，不内联正文。

> 心理账户三独点（交易效用/fungibility违反·四MAP编码与剧院票·账户预算与沉没成本处置效应）全文见 `references/r799A_心理账户.md`（18 行）。本节仅留路由，以该 references 为准。

## 三十、随机占优：不指定效用函数也能排除劣选项（r803A 独立实拉 2026-11-23，≥4 独立域一手交叉，3 独点；正文下沉 `references/r803A_随机占优.md`）
> 3 独点路由：① 阶数是「效用假设松紧」阶梯 `FSD⊆SSD⊆TSD`、低阶蕴含高阶不可逆、报优须写清几阶；② 偏序不是全序、many pairs 互不占优合法、SSD 尾部等价与均值-方差的边界；③ 与前景理论有正式冲突边界不可跨框架搬运、要已知 CDF、不替代效用 elicitation。五来源与判非全段见下沉文件。

## 三十一、OODA 决策循环：靠更快完成观察-取向-决策-行动取胜（DI · r805B · 正文下沉 `references/r805B_OODA.md`）
> 3 独点路由：① 四阶段持续循环、Orient 核心含隐性引导控制；② 优势来自相对速度（进入对方决策周期）、late commitment vs PDCA early commitment；③ 批评定义宽泛缺唯一性、承认-启动决策 RPD 是其战术形态。五独立域来源与判非全段见下沉文件。与 §r796B Cynefin / §27 hysteresis / §一 RDM 异命题。

## 三十二、德尔菲法：无可信概率时把专家判断收敛成可审计的群体结论（DI · r809B 独立实拉 2026-11-26，≥2 独立域一手交叉，3 独点；正文下沉 `references/r809B_德尔菲法专家共识.md`）

> 与 §二十九社会选择/投票悖论 r736B（偏好既存，管聚合规则缺陷）、§二十 minimax regret r768C（已知选项+未知概率）、§十五 VOI 分工：本节点管**偏好/判断待生成**时用匿名多轮把专家意见收敛成群体结论。

### 32.1（r809B-1）★四特征缺一不可，去掉匿名就不是德尔菲法
- **原文**（RAND《THE DELPHI TECHNIQUE》NSA 官方 PDF WebSearch 逐字，WebFetch Access Denied 如实登记）：「Three features distinguish the Delphi technique from a simple round-table or panel technique: 1. Anonymous response, 2. Iteration and controlled feedback, and 3. Statistical derivation of a group response.」匿名避 rank/reputation/personality 支配、怕丢面子、bandwagon、噪声四类偏倚；自陈风险「the persons tabulating responses and coordinating the Delphi exercise can consciously or accidentally distort the feedback and bias the results.」
- **判据**：① 「大家开会讨论到一致」不是德尔菲——无匿名则权威压制/怕丢面子/从众三偏倚全在。② 去掉可控反馈只剩多轮问卷、去掉统计聚合只剩定性归纳，四特征逐条落地。③ 回灌统计表由协调者编制 ⇒ 固化「回灌内容生成规则」并留痕。

### 32.2（r809B-2）★共识 ≠ 正确；阈值事前冻结，未达即报「no consensus」不硬凑
- **原文**（Lotus《Delphi Method for Consensus Research》WebFetch 200 全文逐字）：「≥70% agreement within a predefined range」「IQR ≤ 2 indicates acceptable agreement」「Items not reaching consensus after 3 rounds are classified as 'no consensus.'」Wikipedia 逐字「reaching consensus does not necessarily show that the correct answer has been found but only that agreement has been reached among the experts.」
- **判据**：① 阈值（70%/IQR≤2/轮数）发第一轮问卷前写死，事后改阈值=操纵结论，与 §r736B 候选项冻结同构。② 三轮未达按「no consensus」如实上报、共识与未共识条目并列。③ 报告附每轮回应率/退出原因/稳定性分析/panel 组成局限（CREDES）。

### 32.3（r809B-3）★专家排序/自评是陷阱；与投票节分工在「收什么」
- **原文**（RAND Critique 逐字）：「ranking the experts may be as difficult as making the original decision, and attempts to use self-ratings by each expert may measure ego as much as expertise.」ArabPsychology 逐字：极端值者「required to provide a written justification」且理由匿名传播「allows experts to be persuaded by logical arguments rather than social pressure.」
- **判据**：① 选人标准（专业/经验/视角多样/地域）先于问卷设计，不用自评排序加权。② 「探索分歧不强制一致」明选 Policy Delphi，不拿共识率当成功指标。③ 先用德尔菲生成并收敛判断，再进入 minimax regret/EVPI 准则——前者造输入、后者算选择。

### 来源与诚信（r809B · 2026-11-26 实拉，≥2 独立域一手）
- `https://media.defense.gov/2021/Jun/30/2002752865/-1/-1/0/THE%20DELPHI%20TECHNIQUE.PDF`（RAND/NSA 官方 PDF WebSearch 逐字：三特征与四类问题/迭代回灌/专家选择自评陷阱；WebFetch Access Denied 未采纳为全文如实登记）——第一独立域·官方方法原始文献一手。
- `https://lotusaiplatform.com/resources/delphi-method-for-consensus-research`（Lotus WebFetch 200 全文逐字：四特征/10–30 专家/四轮流程/70%·IQR≤2/CREDES/三变体）——第二独立域·研究方法平台一手。
- `https://en.wikipedia.org/wiki/Delphi_method`（Wikipedia WebSearch 逐字 consensus≠correct、实时 Delphi 无轮次）——第三独立域·百科一手。
- `https://www.survey.org/academy/fundamentals/key-principles`（Survey.org WebSearch 逐字四原则，WebFetch fetch failed 如实登记）——第四独立域·教学一手。
- **判重**：全库 SKILL.md/module-memory/co-learn 对 `Delphi`/`德尔菲` 0 专节（SKILL「群体决策」命中经逐串核为 §r736B 投票悖论提升层非本体）；与 §r736B/§二十/§十五 异命题。豆包自留地 0 落地。按 rules/07「增＝加厚现有」，0 新建/0 合并/0 删除。

## 三十三、成本效果分析：把「值不值」落到 ICER 与机会成本阈值上（DI · r813B 独立实拉 2026-11-27，≥2 独立域一手交叉，3 独点；正文下沉 `references/r813B_成本效果分析ICER与QALY.md`）
> 与 §r788C 效用 elicitation（测风险态度）、§二十三 参考类预测（基率）、§六 MCDA（多准则加权）、§r803A 随机占优（未知CDF偏序）分工：本章管**成本 vs 单一健康产出的效率前沿与阈值判定**，增量分析 `ICER=ΔC/ΔE`。
- **33.1 QALY 与贴现**：CUA 用 QALY（0=死亡/1=完全健康，效用值加权）把不同疾病折算同一单位才能跨病种比；CEA 自然单位不可跨病种；DALY 标度相反不可混用；未来成本与 QALY 须同一贴现率 `PV=ΣX_t/(1+r)^t`。
- **33.2 四象限与负 ICER 双义**：东南（ΔE>0,ΔC<0）绝对优势直接采纳、西北（ΔE<0,ΔC>0）绝对劣势直接排除，二者 ICER 均为负 ⇒ 禁只报「ICER 为负」不报 ΔC/ΔE 符号；只有东北（更贵更有效）/西南（更便宜更差）才用 ICER 比较。「ICER=每多获得一个 QALY 多花的钱」。
- **33.3 阈值是机会成本 + 效率前沿逐级爬梯**：λ 应取预算约束下被挤出服务的边际健康产出（非主观支付意愿），报值须标国家/年份/支付方视角（0.5–1.5×人均GDP/QALY、NICE £20,000/QALY）；多方案先剔劣势与扩展劣势（某策略相邻 ICER 高于后更有效者的增量 ICER 即被扩展优势），按效果升序排效率前沿、只比相邻两级；NMB=λ·ΔE−ΔC 与 ICER≤λ 等价且在概率敏感性分析中更稳健，须标研究视角与不确定性。
- 来源与诚信（r813B · 2026-11-27）：玻尔科学百科转化医学页 WebFetch200 全文逐字（QALY/四象限/λ=机会成本/效率前沿/NMB）+ 玻尔药学本科与 ICER 词条 WebSearch 逐字 + 百度百科 WebSearch 逐字（0.5–1.5×GDP/NICE £20k 实证）+ Astellas 日本官方术语页 WebSearch 逐字（EQ-5D-5L）。诚信降级：PMC5668200 号错配（实为 PKC 癌症综述）整篇弃用未采信。逐字全文见下沉文件。全库 DI 本体 0 命中、豆包自留地 0 落地。

## 三十四、DEA 数据包络分析：多投入多产出下评相对效率、不设权重不设生产函数（DI · r818B · 全文下沉 `references/r818B_DEA数据包络分析.md`）
> 3 独点路由：①相对效率而非绝对产出、DMU 同质集且权重与生产函数都由数据内生；②CCR(CRS) vs BCC(VRS，`Σλ=1`) 与 TE/PTE/SE=TE/PTE 分解、Σλ 判规模报酬方向；③有效性双条件=效率 1 且 slack 全零、DMU≥3×(投入+产出) 经验法则、有效单元过多用超效率。四独立域来源与逐字见下沉文件。与 §三十五 委托代理（契约激励设计）异命题。

## 三十五、委托—代理：PC/IC 双约束与激励—保险的第二最优（DI · r828B 独立实拉 2026-11-29，≥2 独立域一手，3 独点；全文下沉 `references/r828B_委托代理与激励契约.md`）
> 与 §r784C 博弈论（策略互动/可信威胁）、§r788C 效用 elicitation（测风险态度）、§r813B ICER（单产出效率阈值）分工：本章管**签约后行动不可观测 / 签约前类型私有**时如何设计补偿方案，被激励方不是对手方。
- **35.1 先分隐藏行动与隐藏信息，再写 PC 与 IC**：moral hazard 是缔约**后**行动不可观测，adverse selection 是缔约**前**类型私有；委托人只见受噪声干扰的 `π=π(a,θ)`，无法区分高努力与好运气。参与约束 `E[u(w(π))∣a]−c(a)≥Ū`（至少拿到保留效用），激励相容 `E[u(w(π))∣a*]−c(a*)≥E[u(w(π))∣a′]−c(a′), ∀a′∈A`。IC 是它区别于标准优化的根源：**不能指令行动，只能靠契约间接引导**。
- **35.2 第一最优固定工资 vs 第二最优线性契约**：完全信息下风险中性委托人承担全部波动、风险规避代理人获完全保险（固定工资，`E[∂π/∂a]=c′(a)`）；信息不对称下提高激励强度 β 会把噪声风险转给代理人，福利损失须与额外努力的产出增益做边际平衡。`w=α+βπ`，噪声方差越大或风险规避越强，最优 β 越低；Holmström 1979 单次隐藏行动的最优方案**从不线性**，Holmström–Milgrom 1987 把努力改为序列行动（代理人连续见结果、委托人只见区间汇总）才证出对汇总产出线性最优——「实践常见线性」不是普适定理。
- **35.3 代理成本不可清零，行为预测须留实验边界**：代理成本=监督成本+绑定成本+剩余损失；给定信息约束剩余损失不可能压到零，禁声称「契约已消除代理问题」。多任务下高激励任务挤占低激励任务（只考成绩使教师忽视非认知能力）、锦标制按相对绩效滤共同风险、职业关注提供隐性激励。实验证据（6 处理相同 Nash 均衡但行为系统偏离、logit 均衡更贴近）说明一阶模型不是行为预测器，公平/互惠须单列。决策记录写「谁是谁的代理人 / 不可观测的是行动还是类型 / PC 与 IC / 可验证信号 / 剩余损失」，不写「已对齐利益」。
- 来源与诚信（r828B · 2026-11-29）：知经 WebFetch200 全文逐字（PC/IC 公式/第一第二最优/线性契约/多任务·锦标·职业关注）+ ScienceDirect《Scandinavian Journal of Management》17(3) 2001 WebFetch200 摘要与引言逐字（Holmström1979 单次行动/HM1987 线性证明/信息可见性差异）+ EconStor 机构库着陆页 WebFetch200 摘要逐字（Erlei & Schenk-Mathes 2012 六处理实验反例）；EconStor PDF WebFetch 本地回退禁用未取全文如实登记。全库 0 专节、豆包自留地 0 落地。

## r840A · AHP 层次分析法：相对判断 + 一致性比率是入屋门槛

**独点1** Saaty AHP 四步：目标-准则-方案分层 → 1-9 标度两两比较(a_ij、a_ji=1/a_ij；1/3/5/7/9=同等/稍强/强/很强/绝对，2/4/6/8 中间值) → 求最大特征值 λmax 与归一化主特征向量作权重(Aw=λmax·w) → 一致性检验；完全一致时 λmax=n，不一致 λmax>n。
**独点2** 一致性比率 CR=CI/RI，CI=(λmax−n)/(n−1)，RI 为 500 随机矩阵的平均 CI(n=3:0.58, 4:0.90, 5:1.12, 6:1.24, 7:1.32, 8:1.41, 9:1.45)；CR<0.10 才接受，否则重做判断矩阵。价值在只需相对判断而非绝对打分，比直接赋权更易 elicitation。
**独点3** 全局优先度=Σ(准则权重 w_j × 方案在该准则下的局部权重 l_kj)，取最高；必须配敏感性分析（扰动准则权重看排名是否翻转）。边界：准则/方案过多时两两比较爆炸、主观性强（排序因专家而异）、与加权求和/TOPSIS 分工在"相对判断+一致性检验"；不确定收益须结合决策树敏感性。
**来源与判非**：ScienceDirect《Consistency Index》（Saaty 1977 CI/RI 表）+ PMC9793316 AHP 综述（AW=λmax·W、CR 公式、九点标度）+ MetricGate AHP 文档（WebSearch 2026-12-01 全文逐字）。与 §r736B 投票悖论（偏好既存）分工：AHP 管偏好待生成、须过一致性门。豆包自留地 WB 0 落地。

## r853B · 前景理论：价值函数以参考点为原点、概率权重非线性

**独点1** 价值函数 v(x−r) 以参考点为原点、S 形：收益区凹(risk-averse)、损失区凸(risk-seeking)，损失斜率绝对值约为收益的 2 倍(loss aversion)。概率权重 w(p)=p^α(0<α≤1)：小概率高估、中大概率低估 → 阿莱悖论。ΔU=Σv(x_i−r)·w(p_i)/Σw(p_i)。定位为描述性(人实际怎么做)而非期望效用的规范性(应该怎么做)。
**独点2** 四效应：确定性效应(确定收益 vs 赌一把→选确定)、反射效应(确定损失 vs 赌一把→选赌)、损失厌恶、参考点依赖(跟公交车省2元 vs 跟出租省10元)。决策两段：编辑阶段(编码收益/损失、去共性、构架)→评估阶段(价值函数×决策权重)。保险案例：小概率高估(1%遇险)压过保费的小损失→买保险。
**独点3** 与期望效用之别：EU 看绝对财富、概率线性；PT 看相对参考点、概率非线性。价值函数在参考点有 kink(斜率突变)→小赌注也风险厌恶, 与 EU「小额近风险中性」相反。Samuelson 赌局(单局拒、百局接受)=短视损失厌恶(Benartzi-Thaler 1995), 可解股权溢价之谜。与 §r764C 框架效应/偏好反转同族：本条聚焦价值函数+权重函数的形式与参考点机制。
**来源与判非**：Yale econ.yale.edu Shiller p1025 PDF(KT1979 价值函数 kink 原文+Samuelson 赌局) + 搜狗百科前景理论(w(p)=p^α/四效应) + Wikiwand 展望理論 + 科普中国卡尼曼(编辑-评估两阶段/决策权重三性质)（WebSearch 2026-12-01 全文逐字）。豆包自留地 WB 0 落地。

## r866C · 沉没成本与承诺升级：已投入的不可收回，就该从未来决策中消去

**独点1** 沉没成本(sunk cost, retrospective cost)=已发生且不可收回, 与前瞻成本(future cost, 可因决策避免)相对。Bygones/marginal principle：理性决策只看未来后果, 过去错误无关——期望效用理论的 cancellation 性质(无论选什么结果都相同的状态应被消去)与 separability(决策不依赖如何走到当前节点)是其形式基础, 也是 folding-back 算法与子博弈精炼的前提。反例判据：工厂已投 3000万、剩余 7000万、完工后值 6500万→放弃(总投 3000万 < 完工 9500万>值 6500万)；值 7500万→继续。
**独点2** 承诺升级(escalation of commitment, Arkes & Blumer 1985 / Concorde fallacy)：明知先前决策错误仍追加投入以证明其正确。四机制：loss aversion(放弃=坐实损失)、self-justification(向自己辩护)、impression management(向他人显得不一致=软弱)、确认偏误(只找支持信息)。加重因素：个人责任(自己最初拍板)、公开可见、接近完成(目标替代: 完成目标压过盈利目标)、把失败归咎外生事件。群体决策降低升级概率但一旦升级更极端(Staw 1973 越战/1976 世博会启动研究)。
**独点3** 处方=主动找反证、把损失重框为收益(破 risk-seeking)、激励不惩罚"改主意"、把追加投入的决定交给新决策者(切断个人责任)。边界：存在"理性坚持"——管理者想被看作坚韧、或持有"放弃更糟"的私有信息时, 外人眼中的沉没成本谬误其实理性。与 §r853B 前景理论分工：那条给损失区风险偏好的形式, 本条给"跨期自我辩护如何把决策锁死"的机制。豆包自留地 WB 0 落地。
**来源与判非**：Wikipedia Sunk cost(bygones/cancellation/separability 形式化) + Wharton faculty PDF escalation draft(四机制/加重因素/处方) + becisions.com sunk cost fallacy(Arkes & Blumer 1985) + 中大商学院(柯达/协和/升级策略) + 百度百科承诺升级(Staw 1973/1986)（WebSearch 2026-12-01 全文逐字）。

## r878B · 情景规划：不预测单一未来，找跨情景稳健战略

**独点1 预确定性要素先抽离、再围绕不确定性建轴**：Wack 在壳牌定义 predetermined elements＝已发生但后果尚未完全展开的力量（70 年代中东民族主义浪潮＋石油需求增长），把它们当所有情景共享底座，只在真正高不确定维度上分叉；IPCC SSPs 把人口增长/基础设施碳锁定视为预确定性、政策路径/技术突破为真不确定。Kahn 1950s 在 RAND 用多个思维实验故事代替单一核战预测；壳牌预研油价暴涨情景，比同行更快应对 1973 危机（Wack 1985）。
**独点2 Schwartz 2×2 轴法＋叙事合理性优于概率**：STEEP 列驱动→按「影响×不确定」评分→取右上两轴→四象限各写因果相连故事并命名（Schwartz《The Art of the Long View》1991/1996；GBN）；追求内部逻辑自洽 plausibility 而非给某未来赋最高概率，不赋概率、平等对待多未来——补过度自信与隧道视野（Schoemaker 1995）。南非 Mont Fleur 1991–92 项目 22 位不同阵营领袖建四叙事「鸵鸟/跛鸭/伊卡洛斯/火烈鸟起飞」，价值在理解路径逻辑而非押中概率。4 个未来须 lane 隔离各自展开，禁混成「平均未来」（LobeHub 并行子代理做法）。
**独点3 产出必须含跨情景稳健战略＋路标，否则只是编故事**：每项决策找在所有情景下都有效的战略＋每情景先行指标（leading indicators）作触发路标；与 r809B 德尔菲分工——德尔菲造输入（专家匿名收敛）、情景规划构造多未来叙事，常联用；与 RDM/satisficing 分工——RDM 是量化压测找脆弱条件与达标比例、情景规划是叙事构建；Knightian 纯不确定性用本方法，已有可信概率的风险决策仍用 EU/EVPI 不硬套。局限：轴选错遗漏未来、2×2 过度简化（超 2 轴场景爆炸）、耗时、不挂决策即无效。与 L77「权重方案翻转」敏感性分析、L109「纯不确定性降级情景分析」原则句分工：本条补可操作机制。
**来源与判非**：CampusDown Wiki 情景规划六步＋壳牌瓦克＋蒙弗勒尔＋Schoemaker＋局限 + SkillsMP scenario-planning-skill 两页（预确定性要素/IPCC SSPs/Schwartz 2×2/Herman Kahn RAND/蒙弗勒尔 Reos/2×2 简化局限）+ LobeHub scenario-planning（4 futures/并行子代理/robust vs fragile+leading indicators/前向与 backcast）+ 百度百科《远见的艺术》Schwartz 1996/2002（WebSearch 2026-12-01 全文逐字）。豆包自留地 WB 0 落地。

## r883B · 双曲贴现：贴现率随延迟递减，计划会被未来的自己推翻

**独点1 指数与双曲的形式差别即时间一致性差别**：Samuelson 1937 贴现效用 V=A·e^(−kD) 恒定贴现率 ⇒ 时间一致偏好，今天 vs 明天与一年后 vs 一年零一天结论相同；Ainslie 1975 / Mazur 1987 双曲 V=A/(1+kD) 使贴现率随延迟增大而下降 ⇒ 「今天 100 还是明天 110」选今天、「一年后 100 还是一年零一天 110」选更晚者，即偏好逆转；Strotz 1955 已指出非恒定贴现率会让人推翻先前计划；Thaler 1981 问卷显示期限越短折算年率越高。⇒ 出现跨期反转时不能靠「给未来收益定个统一年化率」修补，那是模型错配。
**独点2 准双曲 β-δ 与两类行为人**：Laibson 1997 在当下与所有后续时点间额外乘 β<1、此后再按 δ 指数贴现，以此同时解释持有低流动性「金蛋」与背信用卡债务；O'Donoghue & Rabin 1999 分天真型（不知道自己有现时偏差，提前享受愉快事、不断拖延不快事）与成熟型（预见）；McClure 2004 脑成像显示边缘系统对即时报酬反应更强、前额叶对延迟报酬更强（按 rules/08 §五标推断，非决策规则）。Frederick/Loewenstein/O'Donoghue 2002 提醒不同研究估计的贴现率差异极大，不可报单个数当普适常数。
**独点3 承诺装置是解法，但双曲不是定论**：Thaler & Benartzi 2004「明天储蓄更多」让员工事先承诺把未来加薪一部分存起来；Ashraf/Karlan/Yin 2006 菲律宾限制自行取款的承诺型储蓄产品显著提升储蓄；DellaVigna & Malmendier 2006 按月付费健身房会员实际到访少、单位 visits 成本高于按次付费。诚信边界：Ericson/White/Laibson/Cohen 2015（Psychological Science）样本外交叉验证发现简单启发式模型（绝对值差与相对百分比差加权）比指数与双曲贴现模型都能更好解释时间-金钱选择——不可把双曲写成已证实的人类跨期机制。与 §r866C 沉没成本（过去成本应从未来决策消去）、§r788C 效用 elicitation、§r853B 前景理论分工：本条管跨期偏好反转与自我控制。豆包自留地 WB 0 落地。
**来源与判非**：cognitivebiases.academy 粤语《雙曲折現》全文逐字（Samuelson1937/Herrnstein1961/Ainslie1975/Laibson1990s 脉络）+ CampusDown Wiki《双曲贴现》(V=A/(1+kD)/Strotz1955/Thaler1981/β-δ/天真成熟/承诺实证，WebSearch 2026-12-02 全文逐字；WebFetch 403 如实登记) + Princeton PNI Ericson et al 2015 PDF（启发式优于双曲的样本外结论）+ ScienceDirect S0376635708003094（四模型比较/双曲 vs 指数逐字）+ S0376635705000318（真实与假想奖励无系统差异）。全库 SKILL.md + module-memory/DI 判重 0 专节，0 新建 / 0 合并 / 0 删除。

## r887B · 多臂老虎机：探索—利用权衡有可证明的对数下界（DI · r887B 独立实拉 2026-12-03，3 独点；正文下沉 `references/r887B_多臂老虎机探索利用.md`）
> 与 §r878B 情景规划（深度不确定性叙事）、§r883B 双曲贴现（跨期偏好）分工：本章管**同一决策反复执行、每次只见所选动作回报时的在线分配**。
- **B1 遗憾与下界**：`R(T)=T·μ*−E[ΣR_t]=Σ_a(μ*−μ_a)E[N_{a,T}]`；Lai–Robbins 下界 `liminf E[N_i(T)]/lnT ≥ 1/K(μ_i,μ*)`（K 为与最佳臂的 KL 散度）⇒ 最优遗憾只能对数增长，达此速率才算解决问题。
- **B2 三族算法判据**：ε-贪心（1−ε 利用、ε 均匀探索；固定 ε 线性遗憾，须 ε_t∝1/t）；UCB（指数=经验均值+`√(α·log t/(2N_i(t)))`，探索内置）；汤普森采样（从各后验抽样、拉最大者，Bernoulli 用 Beta(1,1)→Beta(s+1,f+1)，对延迟/批量反馈更稳健）；对抗设定用 EXP3。
- **B3 理论≠实测**：Kuleshov 跨十二设定实测 softmax 在几乎所有实例比 UCB1-Tuned 遗憾少 ≥50%，且随臂数/方差剧变；非平稳（昼夜季节切换）、反馈延迟、大动作空间是硬边界；要统计置信或回报严重延迟时用 A/B 而非老虎机。
- 来源与诚信（r887B · 2026-12-03）：Edgepedia《老虎机算法》WebFetch 200 全文逐字（遗憾公式/UCB(α)/Lai–Robbins/TS Beta 更新/Kuleshov 实测/三种形式化/局限清单），页内一手按二手聚合登记不冒充原文；WebSearch 交叉 Columbia INFORMS tutorial 等未取全文。全库 0 专节，0 新建/0 合并/0 删除。

## r890B · 拍卖理论与机制设计：先选规则使真话成为均衡（DI · r890B 独立实拉 2026-12-04，3 独点；正文下沉 `references/r890B_拍卖理论与机制设计.md`）
> 与 §二十四博弈论（给定规则求均衡）、§二十五效用 elicitation（测效用值本身）分工：本章管**设计规则让私有信息被如实报告**。
- **B1 第二价格拍卖**：密封投标，最高者得标付第二高价；报高有「被迫亏损买下」风险、报低有「别人以低于你愿付价买走」风险 ⇒「a truthful bid is thus the dominant strategy」；配置给愿付最高者、付社会机会成本（第二高报价）。
- **B2 策略等价 + 收益等价三条件**：English≡second-price、Dutch≡first-price；收益等价只在「估值统计独立 + 区间均匀分布 + Nash 均衡」下四拍卖期望价格相同；第二价格只需 individual rationality、最优出价不依赖对他人预期，第一价格依赖均衡预期故较不稳健。
- **B3 机制设计三概念**：直接机制（要求所有人提供私有信息）/ 激励相容（说真话对所有人最优）/ 显示原理（任一期望配置都存在直接+激励相容机制实现，把搜索空间缩小）；Clarke-Groves 把说真话补贴推广到公共项目；一阶不完全信息=不知彼此愿付但对其赋概率分布且知道分布。
- **agent 落点**：设计「让对方报私有信息」流程（报价/招标/资源申请/偏好收集）先问说真话是否占优；想策略简化优先第二价格类；引用「四拍卖收益一样」必须写出三条件；不替代反串通/身份核验/支付能力核验。
- 来源与诚信（r890B · 2026-12-04）：NobelPrize.org 官方《1996 Advanced information》+《Vickrey Facts》WebFetch 200 全文逐字（同站两页按来源族合一域）；Wikipedia/CMU/SEP/Investopedia 第二域 WebFetch 失败如实登记未冒充。原 §二十四「未采纳」中「机制设计/拍卖最优性」一句已按「改了就删」移除。全库 0 专节。

## 十二、二阶决策四条：三时间尺度 · 后果表 · 生态响应 · 一阶负二阶正（来源：Farnam Street《Second-Order Thinking: What Smart People Use to Outperform》`fs.blog/second-order-thinking/`，2026-11-18 实拉，112,897 B / hash `56d49e3074a9`）

- **（r940C-1）"然后呢？"要配三个时间尺度一起问，而不是问一次就收**：原文的落地动作是"**Always ask yourself, 'And then what?'**"再叠加"**Think across time — 10 分钟 / 10 个月 / 10 年分别长什么样**"。→ 判据：**只写即时后果的方案，就是一阶思维**；把同一决策在三个尺度上各写一行，能立刻暴露"短期好看、中期反噬"的选项。**提升层**：模型（决策推演）。
- **（r940C-2）把后果拆成 1 阶 / 2 阶 / 3 阶写成表，才叫推演**：原文建议"**create templates with 1st, 2nd, and 3rd order consequences**——写下决策与各级后果，**定期回看以校准判断**"。→ 判据：**能写成三列表的才叫推演，只存在脑子里的叫感觉**；回看这一列是校准器——它把"我当时以为"和"实际发生"对上，长期才有一阶/二阶的判断力。**提升层**：可复用 Skill（决策模板）。
- **（r940C-3）二阶效应大多来自"别人对你的动作做出反应"，要按生态逐方问**：原文点名四类回应者——**员工、竞争者、供应商、监管者**，并提醒"**答案常常是几乎无影响，但你要在看清楚一阶与二阶之后再决定**"。→ 判据：**凡是"别人也会跟着调整"的决策，效应会被对冲**（你降价、对手也降，份额不变、利润全掉）；不问生态响应就做二阶推演，等于默认世界静止。**提升层**：工作流（决策评审）。
- **（r940C-4）"一阶为负、二阶为正"的机会最容易被筛掉**：原文："**A lot of extraordinary things in life are the result of things that are first-order negative, second order positive**"——即时没回报不等于错，只意味着**按一阶思考的人不会去做，竞争更少**。→ 判据：**用"是否立刻见效"筛机会，会系统性错过二阶为正的选项**；评估这类决策要把"短期难看"从否决理由里摘出来，单独记为成本。**提升层**：模型（机会评估口径）。

## r944C · 取舍五条：能力档位要列成"档位→禁用项"表 · 收敛要降档留证 · 取不到不退回更宽 · 控制面默认 deny · 污点后看授权归属（来源：OpenClaw 官方《Workspace access》`docs.openclaw.ai/gateway/sandboxing/workspace-access.md` 37,627 B / `5152b8945597` +《Tool and agent permissions》`docs.openclaw.ai/gateway/security/tool-permissions.md` 17,172 B / `b48a92a7b0d3`，2026-11-18 实拉）

- **（r944C-1）访问档位要写成"档位 → 具体禁用项"的表，不要只写形容词**：`agents.defaults.sandbox.workspaceAccess` 三档——`none`（**默认**，只在隔离的沙箱工作区读写，agent 工作区**不暴露**）/ `ro`（agent 工作区**只读挂载**在 `/agent`，并且**同时禁用 `write`/`edit`/`apply_patch`**）/ `rw`（读写挂载在 `/workspace`）。→ 判据：**"只读"必须落到工具层**——只把挂载改成 ro、却留着写工具，等于给了一条绕过路径；做取舍时把每个档位对应的**禁用项**一次列清，比写"低/中/高权限"可执行得多。**提升层**：工作流（决策表）。
- **（r944C-2）收敛用"降档 + 留证"，比硬拒或偷放都强**：对 **role-required sandbox**，OpenClaw 把配置的 `rw` **上限压到 `ro`**，并记一条 `agent/sandbox` **警告**；guest 保留自己的独立沙箱工作区，共享工作区只以只读挂载出现；`none`/`ro` 不变，没有 role-required sandbox 的会话仍按配置执行。→ 判据：**降档要说得出"谁被降、降到哪、依据哪条"**；静默放行与直接失败都不如"降档+可查的警告"，前者埋洞、后者挡住可用性。**提升层**：工作流（策略落地）。
- **（r944C-3）取不到就报不可用，绝不退回更宽的范围**：`none` 档下，Files 的列表/搜索/预览/下载都走该会话的**私有沙箱工作区**（含普通非编码聊天产出的文件），原文明确："**An unavailable private workspace never falls back to the shared agent workspace**"；查看他人的共享会话时用**那会话**的工作区、不切到查看者自己的沙箱；**仅"会话可见"不构成**让沙箱读者去浏览无沙箱宿主工作区的授权。→ 判据：**"取不到就退回更宽处"是权限设计里最常见的洞**——失败路径必须指向"更窄或报错"，不能指向"更宽"。**提升层**：模型（安全默认）。
- **（r944C-4）控制面工具默认 deny，按危险面而非功能强弱排序**：`gateway` **owner-only**（读配置可能暴露密钥与主机拓扑，能触发更新/重启/清理，清理会**永久移除回滚副本**）；`cron` 建的任务**在原聊天/任务结束后继续跑**；原文对"任何处理不可信内容的 agent 或面"给出**默认拒绝清单**：`gateway`、`cron`、`sessions_spawn`、`sessions_send`。→ 判据：**评估一个能力要不要开，先问"错一次的影响面多大、是否持续"**——持久型（cron）、拓扑型（gateway）、跨会话写入型（sessions_send）天然该默认关；"这功能很强所以留着"是反了的判断顺序。**提升层**：工具（默认权限）。
- **（r944C-5）网络读取会打污点，但"谁在授权"决定它是否剥夺权限**：网络工具结果会把**当前轮**标记为 tainted，**污点跨重试保留**；但它**不自动移除被明确归属的 owner 的活权限**——例如 owner 让 agent 查一个 GitHub 主页，查完仍可继续分配角色；而**继承来的 operator 权限、没有明确 owner 归属**仍受网络污点否决，并只能保留更窄的工具集。授权在执行前**重新校验**，撤销仍然即时生效。→ 判据：**同一条污点规则，对不同授权来源给不同结论**——明确归属的人可带污点继续，匿名继承的不能；折中要写清"谁可以、凭什么、什么时候失效"，别用"读过外网就一律锁死"敷衍。**提升层**：模型（授权归属）。

## r949A · 类型化判断五条：三题型各带 rubric · 分数是量表位置 · 布尔须双描述且缺证据≠0.5 · 阈值要校准 · "没答"与"答否"分开（来源：OpenClaw 官方《Decision models》`docs.openclaw.ai/concepts/decision-models.md` 28,957 B / `5affa209f280`，2026-11-18 实拉）

- **（r949A-1）判断先降级成三种类型化问题，rubric 随请求走**：`choice` = 标签→描述映射，返回 `choice` + 同标签 `probabilities`；`score` = **有序 rubric 描述数组**，返回分数 + **按索引对齐**的概率；`boolean` = `true`/`false` 两个描述，返回 `probabilityTrue`（0–1）。每个请求带共享 `state` + `questions` 映射，**rubric 跟请求一起走、没有单独注册步骤**。→ 判据：**"好不好/要不要"必须先写成可判的题面**——题型 + 备选描述 + 锚点，否则同一个人两次会给出两套标准。**提升层**：工作流（决策）。
- **（r949A-2）score 是"零基量表位置"，不是置信度也不是正确率**：分数是 **zero-based rubric 位置**，显示换算的分母是 **`criteria.length - 1`**（最后一个索引），得出的 0–100 只是**量表位置**；rubric 的措辞决定这个量表到底在量什么。→ 判据：**看到"2.85/3"不要读成 95% 把握**；分数量表换了措辞就等于换了一把尺。**提升层**：模型/工作流（判断校准）。
- **（r949A-3）布尔题要给全两个描述；"证据不足"必须显式成一个备选**：给 Boolean 题**同时写 true 与 false 的描述**；**低概率偏向 false**，**接近 0.5 表示两端权重相近**；原文明确 **"证据缺失不保证接近 0.5"**——所以当"没有足够证据"是重要结果时，必须**显式加一个"insufficient evidence"的 choice 备选项**；**互斥备选用 choice，独立标签分别用各自的 boolean**（choice 的备选是竞争关系，不是多标签）。→ 判据：**把"不知道"塞进 0.5 是在制造假确定性**。**提升层**：工作流。
- **（r949A-4）阈值是调用方定并要在代表性样例上校准；判断结果不授予执行权**：动作策略由消费方自己写（例：`probabilityTrue ≥ 0.9` 才升级），并**在代表性样例上验证这个阈值**；概率与可选的 `confidence` 都是**估计，不是已验证的准确率保证**；原文写明 **"an answer does not grant permission to send a message or perform another effect"**。→ 判据：**判定与执行要解耦**——高分只说明"像"，不说明"可以动手"。**提升层**：工作流（权限边界）。
- **（r949A-5）每问只见同一 state、问间互不可见；"不可用"绝不能当"否"**：批量里**每个问题看到同一份 state，但看不到同批其他答案**，有依赖就**分两次调用**；host 在返回前**整体校验批量**；结果保留**显式布尔与概率分开、abstention（`null`）、逐问 error、分数、原始分布、可选 confidence、provider/usage（含 USD 成本）**，**缺失字段保持缺失、不做归一化或推导**；缺凭据、限流、过载、临时故障都返回 **unavailable**——原文明确 **不得把失败当成否定答案**，也不得改用 shell/HTTP 绕过 provider。→ 判据：**"没答"独立成一档**；把 unavailable 记成 false，等于让故障变成结论。**提升层**：工具。

## r953B · 决策边界五条：问人只给真正属于用户的决定 · 人点了按钮≠办成了 · 不许发明审批 · 只读幻觉与逃逸口边界 · 看生效值不看配置意图（来源：OpenClaw 官方《Ask user》`docs.openclaw.ai/tools/ask-user.md` 15,132 B / `27b42eeb4fa4`、《Sandbox vs tool policy vs elevated》9,792 B / `c1869071ba2d`，2026-11-19 实拉）

- **（r953B-1）问人只用于"真正属于用户的决定"，例行确认不算**：`ask_user` 一次问 **1–3 个结构化问题**并等待，适用边界是"决策归属用户"或"代理无法从请求、代码、合理默认推导出来的信息"——**不是例行确认**；自由文本 `Other` 由平台提供，**agent 不得自己往选项列表里塞 "Other"**；**隐藏子代理、ACP 会话与其他非主会话不获得该工具**，在不支持提问的渠道上改用普通文本提问。→ 判据：**能查证、能合理默认的，就不该占用户一次决策**；问人是成本不是礼貌。**提升层**：模型/工作流。
- **（r953B-2）决策问题与"必须人做的一步"是两种等待，而且"人点了按钮"不等于"前提成立"**：`questions` 管决策归属；`requiredAction` 管**阻塞在一个只有人能做的、可观察的外部步骤**（面板给原因、说明、可选"打开链接"），此时**打开链接本身不算回答**；用户点"Ready to recheck" 返回 `status: "ready_to_verify"`，**agent 必须用拥有该目标的工具重新观察原对象**——原文明确：**答复不是认证、权限或成功的证明，也不授予任何额外权限**；`Stop / Skip / 过期` 返回 `action_unresolved`（declined / cancelled / expired），依赖工作**保持阻塞**，**不得用"最佳判断兜底"，也不得反复重发同一个人工请求**；重验失败仍是阻塞，不能记成恢复成功。→ 判据：**人只完成了"他那一步"，剩下的必须自己复核**；把"用户说好了"当证据，是最容易出错的一次交接。**提升层**：模型/工作流。
- **（r953B-3）不许为"已经授权的工作"发明审批门槛**：原文禁止 agent 为用户已授权的工作**自造审批或人工前置条件**；不活跃的 Goal 只停止"自动推进"，**不阻止当前用户请求的这一轮**——在实际权限内可继续执行，**不必在 ask_user 里等 Goal Resume 或任何需要空闲会话的原生控制**；真需要这类控制就说明清楚并结束本轮，让用户去操作。→ 判据：**"我不确定"不能包装成"需要审批"**；伪审批既拖时间，又摊薄真审批的可信度。**提升层**：模型。
- **（r953B-4）"只读"与"提权"两处幻觉：工具策略按名字过滤，不看 exec 内部副作用**：三层控制各管一件事——**sandbox 决定工具在哪跑、tool policy 决定哪些工具可用、elevated 是只在 exec 上生效的逃逸口**。两条硬边界：①**允许了 `exec`，再 deny `write` / `edit` / `apply_patch` 并不能让 shell 变成只读**，策略只按工具名过滤、**不检查 exec 内部的副作用**——只读代理必须同时 deny `group:runtime`，或由沙箱文件系统策略/宿主机边界兜住；②**elevated 不给额外工具、不覆盖 allow/deny、不能突破 creator role 要求的沙箱**，`/exec` 也只改会话默认、不授予工具访问。→ 判据：**"我禁了写工具"和"它写不了"是两件事**；判断只读要看到运行时边界，不是看工具清单。**提升层**：工具/工作流。
- **（r953B-5）排障要看"实际生效"，不看"配置写了什么"**：`openclaw sandbox explain`（可带 `--session` / `--agent` / `--json`）打印**生效**的 sandbox 模式/范围/工作区访问、该会话当前是否被沙箱、**生效的工具 allow/deny 及其来源（agent / global / default）**、elevated 门与对应修复 key；`openclaw logs` 里的 `agents/tool-policy` 审计条目记录**规则标签、配置键与被影响的工具名**。"non-main" 模式下**群/频道 key 不是 main**——这是"我以为我在主会话却被沙箱"的常见误判。→ 判据：**配置是意图，explain 是事实**；两者不一致时以生效值为准再改 key。**提升层**：工具/工作流。

## r1082C · 选型先认任务不认品牌，先看已装再推荐，边界写"什么时候不用"（来源：GitHub `emilkowalski/skills`·`skills/pick-ui-library/SKILL.md`（SHA `0daa705dd8e988bebedbb9f5383667c421273c7e`），2026-12-04 r1082C 本轮实拉；逐串命中 `Identify the task, not the library the user named` / `Check what's already installed` / `flag the recommendation but don't churn the dependency without being asked` / `Recommend one library` / `Don't present a menu of options when the list has a clear answer` / `be clear you've left the curated list` / `A simple hover or fade doesn't need it` / `The split: if data points arrive live`；清单内品牌名只作实例，不作教条）

- **（r1082C-1）先识别"要完成的任务"，不接用户点名的品牌**：用户说"我要一个下拉/一个 toast/一个 ⌘K 面板"时，先把话翻译成任务类（无样式可访问组件、通知、命令面板），再映射到候选；**他点名了哪个库不改变任务归类**，否则会被品牌带着走到一个不合适的类别。→ 判据：**用户问的库解决不了他的任务时，纠的是任务映射，不是比较两个库的参数**。**提升层**：模型（问题归类）/ 工作流（选型入口）。
- **（r1082C-2）先查项目里已经装了什么，再开口推荐**：读 `package.json`/依赖清单；**已在用的候选就直接沿用**；若项目用的是同类竞品，只标注"还有更贴的选项"，**不擅自更换依赖**——换库是改动不是建议。→ 判据：**推荐一个项目里已经有的库，比推荐"更好的库"更能减少重复**；未经要求就 churn 依赖，是把建议变成了迁移成本。**提升层**：工作流（现状优先）。
- **（r1082C-3）有明确答案时只给一个推荐，一句话说用途；不在覆盖范围就明说"已离开清单"**：清单能答就**不要摆菜单**——多选项看着客观，实际是把判断又推回给用户；清单答不了，就**先声明"这条不在清单内"**，再用通用知识推荐，**不许假装清单里有**。→ 判据：**"都可以，看你"=没做选型**；把清单外的东西说成清单内，等于伪造依据。**提升层**：模型（结论强度）/ 可复用 Skill（输出契约）。
- **（r1082C-4）选型判据要写成"什么时候不用"，不是品牌排名**：弹簧/布局动画/退场/手势值才上通用动画库，**hover 与淡入用原生 CSS 就够**；图表只有在**数据实时到达且随时间滚动**时才用流式库，其余走通用图表库；条件类名用轻量拼接，**有真变体（尺寸/意图/状态）需要类型化 API 时才上变体方案**。→ 判据：**一条推荐若说不出"什么情况下不该用它"，就还不是判据，只是偏好**；为简单淡入引入动画库，是拿包体积换不存在的问题。**提升层**：模型（边界判断）/ 工具（依赖取舍）。
- **（r1082C-5）"该用库却在手搓"有固定症状，按症状反查而不是按库名反查**：手写 toast 或拿模态库做通知、`div` 下拉自己处理焦点与关闭、用重渲染文本做数字滚动、上千行列表直接渲染、每个组件一个 `useState` 再用 props 串成网、三层嵌套的三元类名——这些症状各自指向"缺的是能力不是代码量"。→ 判据：**看到"自己在实现焦点陷阱/虚拟滚动/数字过渡"，先停手找现成件**；症状识别比记库名寿命长，库会换、症状不会。**提升层**：工作流（症状→能力）。

触发词：选型、task not brand、先看已装、不擅自换依赖、只给一个推荐、不给菜单、离开清单要声明、什么时候不用、hover 用 CSS、流式图表、clsx vs cva、手搓 toast、焦点陷阱、虚拟滚动。

## r1117A · 多 agent 集体决策的边界：投票两前提、多选项别数票、决策记录四段（DI · 2026-12-06 实拉）

> 定位：本节管「多个 agent 各给意见时，怎么合成一个决策、以及决策怎么留痕」。与 grill-me §r1116B 分工：那条管对抗式评审的编制与裁判；本条管**合成的数学前提**与**决策记录**。

**A1 · 投票只在两个前提同时成立时才有增益：独立 + 能力过半**
SEP《Voting Methods》逐字给出 Condorcet 陪审团定理的两条假设：「**Independence**: The voters'' opinions are probabilistically independent」「**Voter Competence**: The probability that a voter makes the correct decision is **greater than 1/2**」；两条件满足时「as the group size increases, the probability that the majority chooses the correct option **increases and converges to certainty**」。
- 判据：**先测单 agent 准确率再决定要不要投票**。个体准确率 ≤1/2 时，多数票只会放大错误，加人越大越差——不是"人多力量大"，是"人多为患"。
- 判据：**独立性要靠结构保证**，不能靠声称。同模型、同提示、同检索源、同上下文的多份输出，相关度极高，接近"一个人说 N 遍"（与 `meta/pdi-forecasting` r1117B 的 α 同一机制）。
- 反例：派 5 个 agent 用同一模型同一份材料各答一遍再投票 → 成本 ×5，独立性≈0，收益≈0。

**A2 · 多数最优只在二选一时成立；多选项要利用完整排序**
同文：Condorcet 定理先设「only two options」；多于两个选项时，Young 的工作表明 **Borda Count 可视为识别最佳候选的最大似然估计**，而简单多数不再具备这一性质。同文另载 Moulin 1988：「If there are four or more candidates, then **every Condorcet consistent voting method is susceptible to the no-show paradox**」。
- 判据：多 agent 各提不同方案时，**不要数"谁被提名最多"**——那等于把多选项压成二选一再投票，丢掉排序信息。先做两两对决，或让每个 agent 给全部方案打同一量表的分，再按总分/中位数定。
- 判据：候选 ≥4 时要预期"多来一个更好的候选反而让结果变差"这类悖论，别把它当成 agent 出错。
- 反例：三个 agent 各推一个技术方案，主 agent 挑"提到次数最多的"——被提到的次数与方案质量无关。

**A3 · 决策记录四段 + 状态机：只增不改，用新记录取代旧记录**
Fowler《Architecture Decision Record》逐字：ADR 应「contain the decision, the context for making it, and significant ramifications」；状态「**proposed** while it is under discussion, **accepted** once the team accepts it and it is active, **superseded** once it is significantly modified or replaced - with a link to the superseding ADR」；并明确「Once an ADR is accepted, it should **never be reopened or changed** - instead it should be superseded」。文件组织：一决策一文件、**单调编号**（`0001-xxx`）、markdown 存进代码库（`doc/adr`）。
- 判据：多 agent 场景下，每落一个不可忽略的决策就写一条：`context / decision / consequences / status`，并记录**提出者与参与评审的 agent**。
- 判据：改主意时**新建**一条并把旧的标 `superseded` 链接过去；不要回头改旧文，否则决策史断裂、无法回答"当时为什么这么定"。
- 反例：主 agent 在对话里口头定了架构，两周后无人记得依据与备选 → 复盘只能靠猜。

**A4 · 把"信心"和"何时该重估"写进记录**
Fowler 同文：决策常在不确定下做出，「it''s handy to record the **confidence level** of the decision. This is a good place to mention any **changes in the product context that should trigger the team to reevaluate** the decision」。
- 判据：记录里加两行——`信心：高/中/低（依据是什么）`、`重估触发：出现 X / 指标越过 Y 时重开`。这两行是决策的"到期日"，没有它，临时决策会变成永久默认。
- 判据：多个 agent 意见分歧未消时，如实写"未收敛 + 分歧点"，不要用一句"已达成一致"抹平（与 grill-me §r735C 判断离散度衔接）。
- **提升层**：工作流（决策生命周期）/ 可复用 Skill（ADR 模板）。

**A5 · 不是每个决策都值得开评审：按歧义度决定文档成本**
Google《Design Docs》逐字：设计文档的价值在权衡——「The design doc is **the place to write down the trade-offs** you made」；判断要不要写，取决于「whether the solution to the design problem is **ambiguous**–because of problem complexity or solution complexity, or both. **If it is not, then there is little value** in going through the process of writing a doc」；并给出反例：「design docs that are really **implementation manuals**… 'This is how we are going to implement it' without going into trade-offs, alternatives」——那种情况不如直接写代码。同文另给阈值：五个自检问题「**yes to 3 or more** → write a design doc」。
- 判据：**可逆 + 无歧义 + 单方案**的小决定，主 agent 直接做完并留一行记录即可，不要拉三个 agent 开会；反过来，跨模块、难回滚、有争议的决定必须先出备选与权衡。
- 判据：评审文档里必须有 **Alternatives considered**（同文称其"one of the most important ones"）；只写选定方案的文档等于没评审。
- 反例：给"变量命名"开三方评审 → 成本远超收益，且真正的大决策反而没人看。

来源：SEP《Voting Methods》（Condorcet 两假设与定理、Young 的 Borda 最大似然解释、Moulin 1988 no-show paradox）；Martin Fowler《Architecture Decision Record》（四段内容、proposed/accepted/superseded、单调编号、信心与重估触发）；Google《Design Docs at Google》（trade-offs 定位、歧义度判据、implementation manual 反例、Alternatives considered、3/5 阈值）；adr.github.io（ADR 定义、decision log 与 AKM 定位）。

## r1119B · 多 agent 分歧裁决：先造独立答案，再让非同源裁判判，判不了就转中断态（来源：arXiv 2305.14325 / 2402.06782 / 2305.19118 / 2308.07201 / 2501.06322、A2A 1.0 规范、LangGraph《Interrupts》、OpenAI《Human-in-the-loop》、CrewAI《Processes》、Microsoft《AI agent orchestration patterns》，2026-12-06 r1119B 逐站实拉；逐串命中 `76%` / `88%` / `Degeneration-of-Thought` / `adaptive break` / `might not be a fair judge if different LLMs are used` / `TASK_STATE_INPUT_REQUIRED` / `MUST NOT treat the TASK_STATE_AUTH_REQUIRED state transition, by itself, as authorization` / `Side effects called before interrupt must be idempotent` / `That approval surface is run-wide` / `fail closed` / `planning, delegation, and validation`）

多 agent 的分歧不是靠"再讨论一轮"消掉的。可复用的裁决链是：**独立作答 → 交叉质询 → 非同源裁判 → 判不了就中断**。

1. **先要有独立答案，才有可裁的分歧**：辩论有效的证据来自"多实例各自作答再交锋"（arXiv 2305.14325）；两专家对辩、非专家裁决时，模型裁判 76%、人类 88%，而 naive 基线只有 48%/60%（2402.06782）。若一开始就让 agent 互相看答案，分歧被同质化，裁判失去信息。**做法**：并发独立作答，禁止共享草稿。**提升层：工作流/模型调用**。
2. **禁止用"同一个 agent 再想想"当裁决**：自我反思存在 Degeneration-of-Thought——`Once the model becomes confident, it cannot generate novel thoughts`；有效条件是对抗式质询（tit-for-tat）加裁判，并在收益递减处 `adaptive break`。且不同 LLM 混用时 `LLMs might not be a fair judge if different LLMs are used for agents`。**做法**：换角色或换实例，裁判不与任一方同源。**提升层：模型/工作流**。
3. **评审团优于单评委**：ChatEval 用多 agent 模拟多个标注者的协作评审，优于单 agent 打分（2308.07201）；MAS 综述把这类机制归入 coordination protocols（2501.06322）。**做法**：≥3 个评委各给分 + 理由，先各自独立再汇总，不做一轮定音。**提升层：工作流**。
4. **分歧要落成中断态，不要硬选**：A2A 把 `TASK_STATE_INPUT_REQUIRED`（缺信息）与 `TASK_STATE_AUTH_REQUIRED`（缺授权）定义为 interrupted 而非终态，终态只有 COMPLETED/FAILED/CANCELED/REJECTED，且流在终态必须结束。**做法**：裁决输出三值——采纳 A / 采纳 B / 转人工（写明缺什么）。**提升层：工具/契约**。
5. **"要求授权"不等于"已授权"**：规范明确 `Agents MUST NOT treat the TASK_STATE_AUTH_REQUIRED state transition, by itself, as authorization`，授权必须带作用域与单次语义。**做法**：人工批准绑定"谁、对哪一步、一次、有效期"，批准后不得扩散到相邻操作。**提升层：工具/安全**。
6. **中断可恢复，但恢复是节点重跑**：LangGraph 的 `interrupt()` 暂停并存 checkpoint，`thread_id` 是恢复指针；恢复时节点从头执行，因此 `Side effects called before interrupt must be idempotent`，且不可把 `interrupt` 包进 try/except、不可重排调用顺序。**做法**：中断前的写操作做成幂等（带幂等键），恢复只读快照。**提升层：工具/工程**。
7. **审批面是 run-wide，畸形参数一律 fail closed**：OpenAI HITL 说明 `That approval surface is run-wide, not limited to the current top-level agent`——handoff 之后、`Agent.as_tool()` 嵌套里的审批都冒泡到外层 `RunState`；`needs_approval` 传 callable 时，参数无法安全解析（空、空白、坏 JSON、非 object、NaN/Infinity）必须转人工。**做法**：审批按"整次运行"设计一次，别假设深层 agent 能自己收口。**提升层：工具/安全**。
8. **裁决权归层级角色，聚合规则先定**：CrewAI hierarchical 由 manager 承担 `planning, delegation, and validation`，任务不预先分配；Microsoft 的 magentic 由 manager 维护 goals + subgoals 的 task ledger 并动态重建；并明确"没有清晰冲突解决策略就不要并行"（分类用投票、评分用加权、叙事用 LLM 综合）。**做法**：写清谁裁决、按什么规则合并，写不清就别开并行分支。**提升层：工作流**。

## r001 下沉条目（原文已下沉 references/knowledge-base.md §r001）

## r002 下沉条目（原文已下沉 references/knowledge-base.md §r002）

## r003 下沉条目（原文已下沉 references/knowledge-base.md §r003）

## r1219B · Cynefin 五域：先判「这是哪类因果」，再决定用最佳实践还是做实验（DI · 2026-12-10 实拉，≥2 独立域一手交叉，3 独点；全文见 `references/r1219B_Cynefin框架.md`）
- **★五域 × 五套做法，先分域再选法**：Snowden 1999 提出（Kurtz & Snowden 2003 / Snowden & Boone 2007 HBR）。WUR Tool 21 逐字：Obvious「Sense–Categorise–Respond」用 best practice；Complicated「Sense–Analyze–Respond」需专家分析用 good practice；Complex「Probe–Sense–Respond」因果只能事后回看、用 emergent practice；Chaotic「Act–Sense–Respond」先行动恢复秩序、发现 novel practice；Disorder 是不知属哪域、人们退回舒适区。→ 判据：把 Complex 当 Obvious 硬套最佳实践必败——复杂域没有可复制的最优解。
- **★简单与混乱之间是悬崖**：WUR 逐字「the boundary between obvious and chaotic is seen as a catastrophic one: complacency leads to failure」。Obvious 域的自满会顺时针滑入 Chaotic。→ 判据：越是「一直很顺」的流程越要留异议反馈口，否则顺境本身就是风险源。
- **★同一问题分域处理 + 复杂域靠安全失败实验**：「Usually, parts of the problem belong to different domains: which parts belong where?」（WUR）；复杂域要 probe——「experimentally test out a range of interventions to see which ones work or fail」再放大。→ 报四件：问题各落在哪域、该域对应哪套动作、是否允许失败的探针、是否有 ORDER 让混乱回到复杂。与 §决策矩阵/§情景分析分工：那些在既定域内权衡，本条决定「用不用权衡框架」。
- 来源：WUR e-depot《Tool 21: Cynefin Framework》全文（五域定义/悬崖/分步指南/著录 Kurtz2003 & SnowdenBoone2007 HBR）；MBA 智库百科《Cynefin框架》简繁双页（五场景/深蓝比喻/自满转化）；清华大学出版社《共创的大背景》PDF（四决策场景+失序域）；百度百科《Cynefin框架》。均 2026-12-10 逐字。

> 学习轮/来源条目共 47 节，原文已整段下沉 `references/knowledge-base.md`（按 `rXXXX` 或关键词检索）；正文只保留常驻操作手册。

## r1283C-3 · 设计阶段改成「一次出 3–5 个候选、人只判断」：判断成本远低于创作成本，决策上下文必须进代码库（来源：Dify Blog《Software Engineering: Divide and Converge》`https://dify.ai/blog/software-engineering-divide-and-converge`，2026-12-13 r1283C 实拉 21,912 字符；逐串命中 `three to five or more candidate solutions simultaneously` / `human role shifts from "creating from scratch" to "judging and selecting from candidates."` / `the cost of judgment is far lower than the cost of creation` / `trapped in mockup files -- they become part of the codebase` / `Context must not be lost; losing it creates an information gap` / `Designing a pipeline and working on a pipeline are two entirely different things`；全库 `创作成本` 0、`候选再选` 0）

- **★一个决策点，一次给 3–5 个候选，人只做判断**：原文把 LLM 的作用说成改变决策的成本结构——「for a single problem, have the LLM generate `three to five or more candidate solutions simultaneously`」，随即 `human role shifts from "creating from scratch" to "judging and selecting from candidates."`，因为 `the cost of judgment is far lower than the cost of creation`。→ 判据：凡是「要做一个选择」的任务（选方案/选文案/选版式），先把候选一次性铺开再让人挑，别让人从零想一个；铺候选的边际成本几乎为零，而让人创作的成本很高。
- **★决策产物要落进「会被继续使用的地方」，不能停在草稿**：选中之后组件级原型可直接并入整体原型甚至直通前端工程，于是 `trapped in mockup files -- they become part of the codebase` 的问题消失。→ 判据：设计结论的归宿不是评审文档，而是下游真正消费它的产物（代码、模板、配置）；如果结论只能停在一次性文档里，等于没决策。
- **★被选与未被选的依据都是下游输入，丢了就是信息缺口**：过程里产生的全部上下文——为什么 B 优于 A、哪些交互模式被否、哪些视觉判断背后有产品逻辑——都要留；原文 `Context must not be lost; losing it creates an information gap.`。→ 判据：每个候选都记「选/不选 + 一句理由」并随产物一起交付；只留最终稿会让下游反复重推同一层判断。
- **★自动化程度越高，要审的越是「流水线本身」**：原文点明 `Designing a pipeline and working on a pipeline are two entirely different things.`——DevOps 解决的是「工程师看不见生产环境」，AI 时代的新问题是「整条流水线高度自动化后，怎么保证流水线设计正确」。→ 判据：当产出已经由 agent 批量生成，人的评审重心从「逐件检查产物」移到「检查分工、节点边界、反馈环是否设对」；仍在逐件抠产物，说明审错了层。
- **与既有条分工**：`r1219B` Cynefin 管「这是哪类因果、该用最佳实践还是做实验」，`improve-codebase-architecture` 里的 ADR 条管「被否决候选怎么存档」；本条管**设计阶段的工作模式与判断成本结构**（多候选铺开、判断代替创作、上下文随产物走、审流水线而非审产物），重叠约 30%。全库 `创作成本`/`候选再选` 0 命中。
- **提升层**：工作流（设计决策流程：多候选 → 判断 → 上下文随产物）／可复用 Skill（候选清单模板：候选/理由/否决原因/归宿）。触发词：three to five candidates、judging vs creating、cost of judgment、design decisions in codebase、context must not be lost、design the pipeline。

## r1405B-3 · 卡的"已通过"只是执行者自评；人工移动可绕 claim token，但依赖与排期门不放行（来源：同上批次实拉 `cli/workboard.md`；逐串命中 `Proof statuses in JSON are worker-reported outcomes` / `It is not an independent verification result` / `Operators may move a claimed card without its agent claim token` / `Active dependency and schedule holds still apply` / `JSON output redacts them` / `An invalid --status exits with an error listing the allowed values instead of returning an empty list`）

- **★proof 的 `passed` 不是验收结论**：它只记录 worker 对附着命令/检查的**自我评估**，**不是独立核验结果**；要真结论得另跑验证者（评审/复检），别把卡上的绿勾当证据。
- **★人工越权只越一层**：操作员移动已被 claim 的卡**可以不带该 agent 的 claim token**，但**活跃的依赖 hold 与排期 hold 仍然生效**——绕的是身份，不是门。
- **★claim token 的作用域与脱敏**：token **仅限 agent 工具的变更**使用，JSON 输出**一律脱敏**；人工路径不消耗、不回显 token。
- **★非法过滤值要炸不要空**：--status 给非法值时**报错并列出允许值**，而不是返回空列表——空结果会被读成"没数据"，是典型的假阴性来源。
- **★输出面要分层**：紧凑文本默认**隐藏归档卡**（与 `/workboard list` 一致），JSON 恒含全量（含归档）以兼容既有自动化；要归档进文本得显式加 `--include-archived`。
- **判重**：`self-assessment` 库内 3 处属评分语境，本条独有增量为**卡证明语义 + 人工越权边界 + 非法过滤值不许静默为空**（独有 ≥55%），合并保留。
- **提升层**：可复用 Skill（验收判定清单）／工具（CLI 输出契约）。触发词：worker-reported、not an independent verification、claim token 脱敏、holds still apply、invalid status lists allowed values。

## r1412A · D-S 证据理论：信任区间 + Dempster 组合 + 冲突陷阱（DI · 2026-12-18 实拉，自动化学报 + Wikibooks + Weisberg 讲义 + Mercier PFIA2022 + MDPI Symmetry + PMC + Taylor&Francis + Number Analytics ≥6 独立域逐字，3 独点；全文见 `references/r1412A_D-S证据理论.md`）

- **★独点1 信任区间而非点概率**：BPA(mass) m:2^Θ→[0,1]、m(∅)=0、Σm(A)=1，m(A) 只承诺给集合整体不分子集；Bel(A)=Σ_{B⊆A}m(B)、Pl(A)=1−Bel(Ā)，`Bel≤P≤Pl` 夹住真概率、区间宽度=不精确度。能表达"既不相信 A 也不相信非 A"的未承诺态——贝叶斯做不到（不能在不给否命题信任时对命题保留信任）。当概率本身不确定/多源冲突时用 DST，各命题有可信概率时仍用 §r1378B 贝叶斯/EU。
- **★独点2 Dempster 组合规则 + 冲突陷阱**：`m(A)=(1/(1−k))Σ_{B∩C=A}m1(B)m2(C)`，`k=Σ_{B∩C=∅}m1m2` 为冲突度；满足交换/结合律可串行或并行组合，对相同证据组合有"聚焦"效应（少元素焦元 mass 增、多元素减）。**k→1 或 Zadeh 悖论（两专家都判 b 极不可能、组合后 m(b)=1）时归一化丢冲突会反直觉**——先查 k 与源可靠性，改用 Yager（冲突并入 Θ）/Murphy 平均/Dubois-Prade/PCR5-6，或 Shafer 折扣 `m_λ(A)=λm(A)(A⊂Θ), m_λ(Θ)=λm(Θ)+1−λ` 把不可靠转成"完全未知"。
- **★独点3 决策判据与边界**：多源组合后输出信任区间 [Bel,Pl] 而非硬点概率；DST 是主观概率的推广非替代（深不确定无 mass 依据时仍无效）；"组合顺序无关"仅对可交换/结合的 CRC/DRC/PCR 成立。分工 vs §r768C minimax regret（无概率换准则）/§r760C 影响图（可视化结构）/§一 RDM：本条管有证据要合成的信任融合算子。
- 来源：自动化学报 aas.net.cn/article/id/18921 + Wikibooks DST(两页) + Weisberg 讲义 jonathanweisberg.org/pdf/NIP-DST.pdf + Mercier PFIA2022 + MDPI 1999-4893/19/7/511 + PMC10212963 + Taylor&Francis 10.1080/19479832.2018.1513957（2026-12-18 逐字）。判重五重锁全库 0 专节，四态=增（加厚现有）。

## r1518C-1 · 两个精确数字可能回答两个完全不同的问题：指标口径必须标 population／窗口／计数者 · 来源：Dify《Trust is a feature: how Dify is governing a growing plugin ecosystem》`https://dify.ai/blog/trust-is-a-feature-how-dify-is-governing-a-growing-plugin-ecosystem`（129,909 字符，2026-12-22 r1518C 实拉）

- **★同量级的两个数不等于同一个事实**：一次快照同时给出 263 与 99，前者是"市场快照里打了标签的条目"，后者是"评审人员确认在活跃维护的基线"——`Two precise numbers can still answer two entirely different questions`，把其一当另一的证明是"整洁、方便、且错"（`Treating one as proof of the other would be neat, convenient, and wrong`）。
- **★安装量≠使用量≠可靠性≠价值**：`Installation records show distribution, while invocations show observed use during a defined window; neither alone measures reliability, business value, or maintenance health`。四个问题四套证据，任何单指标都答不了全部。→ 判据：**看到一个漂亮数字先问三件事——population 是谁、时间窗多长、谁在数**；三问答不全就只当"数量"，不当"质量"。
- **★先定义"我们在数什么"再谈治理**：`Good governance starts with an unglamorous question: what, exactly, are we counting?`。跳过定义直接上仪表盘，等于用不同分母的比率互相比较。
- **落到自己的用法**：技能库/工具库体检时，"文件数""被引用次数""最近修改"分别是分发、使用、维护三条线；**不许用"条目多"证明"库健康"**，也不许用"最近改过"证明"在用"。→ 提升层：工作流（指标口径定义）/ 可复用 Skill（三问检查单）。

## r1522B-1 · 三档选择只看一个判据：路径由"流程设计者"还是"运行时模型"决定；混合形态是默认答案（来源：dify.ai/blog/ai-agent-or-workflow-how-to-choose-the-right-approach，119,818 B，2026-12-22 r1522B 实拉；逐串命中 `The distinction is not whether an application uses AI` / `the workflow builder or the model at runtime` / `The route varies by request and cannot be fully specified ahead of time` / `Make exceptions and failure paths explicit` / `The workflow sets boundaries; an agent becomes a part of the workflow and handles a specific variable step` / `Keep the agent's role narrow and observable` / `include unclear requests, conflicting information, unavailable tools, and out-of-scope tasks` / `Have the agent recommend or draft first, then expand its permissions as results prove reliable`）

- **★判据不是"用不用 AI"，而是"谁决定下一步"**：三档——① 一次性任务 → 普通对话就够（别上工程）；② 步骤与规则已知且可复用 → 工作流（把分支和**异常路径显式画出来**）；③ 高复发 + 需要判断 + **结果可评估** → agent（路径无法事先完全指定）。→ 判据：问一句"这条路径能不能在白板上写全？"能 → 工作流；不能且值得反复跑 → agent；都不沾 → 别做。
- **★默认形态是混合，不是二选一**：主流做法是**工作流搭骨架、在一个"真正需要判断"的节点里放 agent**，前后由工作流负责校验、复核、路由。→ 判据：把 agent 的作用域压到"一个可变步骤"，并保持可观察（输出、用了哪些工具、失败原因）；整条链都交给模型＝放弃可解释与可维护。
- **★上线前先对齐四件事（缺一件就别开工）**：① 什么叫"好结果"（验收口径）；② 边界与鉴权：谁能用、怎么认证、每个用户能碰哪些工具与数据、哪些动作必须审批；③ 怎么测结果、错误与升级路径；④ 上线后谁维护应用与知识库。→ 判据：这四条写不进一页纸，说明需求还没成形。
- **★小测集必须含四类坏输入**：模糊请求、互相冲突的信息、工具不可用、超出范围的任务。记录失败与成功同样重要，指标取"任务完成率／解决时长／升级是否正确／需要多少人工返工"。→ 判据：只测 happy path 的测集等于没测。
- **★权限按"证明可靠"逐步放开**：先只让它**建议或起草**，结果稳定后再给写权限与自动执行。→ 判据：新 agent 的第一版一律"只读+建议"，把"能动手"当成一次需要证据的升级。
- **与 `agent-event-wiring` r1522A-1（子流程契约）分工**：那条管流程之间的接口，本条管**该不该用流程/agent、以及两者的边界画在哪**。→ **提升层**：模型（选型判据）／工作流（混合形态与上线四对齐）／可复用 Skill（测集四类坏输入清单）。触发词：agent or workflow、谁决定路径、agent node、四对齐、四类坏输入、先建议后放权。

## r1528C-3 · "先出廉价草稿再定稿"到底省不省：先算被丢弃的条数，再决定

- **单条从不省钱，数学是硬的**：草稿按低分辨率计价，但"草稿 + 定稿"永远 ≥ 直接出成片（作者时点 15 秒：2,040 vs 2,024 CU；4 秒：544 vs 456 CU）。→ 判据：**只出一条时开草稿是纯亏**，别把"草稿便宜"当成结论。
- **省的只是被丢弃的那些条**：五条 15 秒草稿 + 一条定稿 ≈ 3,500 CU，五条直接 1080p ≈ 10,100 CU。→ 判据：先估"预计要丢几条"，丢得少就走直出。
- **草稿是可定稿的同一 take，不是预览图**：定稿不重跑、直接升分辨率；**重跑同一 payload 是新 take，通用放大是软拷贝**（`Re-running the payload at 1080p performs it again differently, and a generic upscaler returns a softer copy`）。→ 判据：想要"就这一条"，只有定稿通道；放大不算交付。
- **草稿有寿命（7 天）**：过期只能重生，且重生是新 take。→ 判据：批准即定稿，别排到下周。
- **验收定稿的证据是"与原草稿逐帧一致"**：一致才证明是定稿而不是重新生成。→ 判据：交付前再扫一遍并留比对记录。
- 同类决策结构可复用：任何"便宜档试错 → 贵档定稿"的供给（云资源预留、打印打样、外包试拍）都套这三步——算单价差、算丢弃率、算窗口期。

## r1530A-2 · 判定层要独立于聊天层：三类答案各有形状、量规随请求走、同批问题互相看不见 · 来源：concepts/decision-models，r1530 实拉

- **★判定是一个角色，不是提示词里的一句"请判断"**：主模型管对话与工具、utility 模型管短文本（标题/摘要）、判定模型管分类/量规打分/谓词判定。三者分开的价值：判定可以复用、可以批量、可以被测量，而塞进对话回合里的判断既不可复算也不可回归。判据：**同一判定每周要做 3 次以上，就该从提示词抬成一次显式调用**。
- **★三类答案必须定形状，别用自然语言回**：`choice` 返回标签 + 同标签的 `probabilities`；`score` 返回有序量规描述数组对应的分数 + **与索引对齐的** probabilities；`boolean` 返回 `probabilityTrue`（0–1）。判据：**没有概率就没有阈值可调**——只回"是/否"的判定器，改判定线只能靠改提示词，无法量化。
- **★量规随请求走，锚点必须可观察**：每题自带 `instructions` + `criteria`，没有"先注册量规"这一步。写量规的硬要求是**用可观察的锚点**（"一个流程被阻塞" / "大面积故障"），不是"低/中/高"。判据：**不可观察的锚点必然导致评分漂移**，而且漂移无法归因到量规本身。
- **★同批问题互相隔离：有依赖关系就分两次调用**：同一批里每个问题都只看同一份 `state`，看不到别的题的答案。判据：**把"先分类再定级"塞进一批，等于让定级在不知道分类结果的情况下猜**；串行依赖必须串行。
- **★证据要显式投喂，工具不吃环境对话**：判定调用只看到你显式传入的 state 与问题，不读环境会话与文件。判据：**"它应该知道我前面说过什么"是最常见的误判**——先收集证据再判定，不要指望它自己去翻。
- **★provider 选择绑定在调用方，输入无法覆盖**：由可信的调用方绑定决定用哪个模型，请求内容改不了这个身份与选择；同时**不配就没有，也不会自动回落到聊天模型**。判据：**"没有判定模型就悄悄用聊天模型顶上"是安全与成本双重事故**——判定线会在无人察觉时漂移，用量也会串账。
- **★接口一致不等于可互换，benchmark 收录更不等于兼容**：共享同一接口的判定模型推理能力与概率**不可互换**，跨 provider 迁移阈值等于重新发明阈值；文档里点名的例子是某模型"长文本被静默截断"，因此被排除在注册表外。判据：**选型第一问是"它会不会静默截断我喂的证据"**，第二问才是分数好不好看；被 benchmark 收录只证明它会做题，不证明它有原生类型化判定接口。
- **★排序模型不做量规打分**：reranker 适合 boolean / choice / sort 这类相关性判定（召回闸门），不适合"按量规打 0–1 分"。判据：**用排序模型做评分，分数会退化成"和某条锚点文本的相似度"**。
- **提升层**：模型（判定角色的分工与概率语义）/ 工具（类型化判定接口）/ 可复用 Skill（量规写法与选型检查单）。触发词：decision model、choice/score/boolean、probabilityTrue、index-aligned probabilities、observable score anchors、rubric travels with request、batch isolation、no automatic fallback、benchmark inclusion is not evidence、reranker not for rubric。

## r1534A · 默认效应与选择架构（DI · 2026-12-22 实拉；全文 `references/r1534A_默认效应与选择架构.md`）
- Samuelson & Zeckhauser (1988) 现状偏见为上位概念；Johnson & Goldstein (2003 Science 302:1338–1339) 器官捐献 opt-out 同意 86–100% vs opt-in 4–28%、在线 42%→82%，但实际捐献率仅差约 16%（16 vs 14 人/百万），登记≠实际；Madrian & Shea (2001 QJE) 401(k) 自动加入参与率高约 50pp。
- 三机制（Dinner 等 2011）=努力/惰性、隐含背书、参照点/禀赋；Jachimowicz 等 (2019) 58 研究 n=73,675 元分析 d=0.68（95% CI 0.53–0.83），异质性大（消费域强、环保域弱、两项负效应），两驱动=endorsement + endowment。
- 判据：登记与实际行为分栏；合伦理设计四件（反思后认可的默认、退出近零、透明、设而忘复核）；强既有偏好或不信任设置者削弱效应。触发词：default effect、choice architecture、opt-in/opt-out、status quo bias、endorsement、endowment、nudge vs sludge。

## r1537A · 最优停止与秘书问题（DI · 2026-12-22 实拉；全文 `references/r1537A_最优停止与秘书问题.md`）
- 1/e 截断：n 位随机顺序、只见相对排名、不可召回、目标唯一最佳时，最优规则「观察 r−1 位立基准→录用首位超过此前全部者」；`P(r)=(r−1)/n·Σ_{i=r}^n 1/(i−1)≈(r/n)ln(n/r)`，导数归零得 r/n→1/e≈0.3679、成功率亦 1/e；Karlin&Robbins 证明其它策略被截断类支配；两失败型=最佳落观察区与行动区先录次优，顶部平坦故 37% 稳健。
- Bruss 胜算算法：独立 Bernoulli `p_k` 已知，赔率 `r_k=p_k/(1−p_k)` 从尾累加至 ≥1 得 s，此后首个成功即停；`V=(Π_{j=s}^n q_j)(Σ_{k=s}^n r_k)>1/e` 为最佳一致下界（秘书问题 `p_i=1/i` 是特例，未知 n 的 Bruss 1984 亦保 1/e）。全信息见绝对分数用 Gilbert–Mosteller 递减阈值 b_m，渐近 0.5802。
- 判据：先确认四前提（n 可建模/随机顺序/不可召回/唯一最佳目标）与信息集再选规则，阈值事先写死；p=1 赔率发散须条件化、依存/随机视界/多次选择需扩展。触发词：optimal stopping、secretary problem、37% rule、1/e rule、odds algorithm、Bruss、Gilbert-Mosteller、last-success problem。

## r1554A · 鲁棒优化与预算不确定性（DI · 2026-12-23 实拉；全文 `references/r1554A_鲁棒优化与预算不确定性.md`）
- 不确定集替代分布：min–max 无需概率分布；Soyster 盒集全系数同时最坏过保守，Bertsimas–Sim (2004 OR 52(1):35–53) 加 `Γ_i∈[0,|J_i|]` 限制同时总缩放偏差 `‖z‖∞≤1, ‖z‖₁≤Γ_i`；`Γ=0` 名义、`Γ=n` Soyster、`Γ≈√n` 经验起点；独立对称有界扰动下逐行违反 `≤exp(−Γ_i²/(2n))`，确定性保证最多 `⌊Γ_i⌋` 个系数偏离时必可行（逐行非联合界）。
- LP 强对偶压无穷场景：鲁棒对应 `∑ā_ij x_j+Γ_i z_i+∑p_ij≤b_i`, `z_i+p_ij≥d_ij|x_j|`，新增 `m+m·n` 变量仍为 LP；鲁棒性代价=名义最优−鲁棒最优，画 Γ–代价曲线找拐点（1.54% 名义目标换 0.57% 违反概率界）；对偶激活变量指明最坏绑定项。
- 边界与判据：区间独立不覆盖共同原因联动、非对称需拆 `d⁺/d⁻`、Γ 非整数仅插值无界、组合变体可 NP-hard；与 §r768C 最小最大遗憾、§r772C 敏感性分析、§r1491A VaR/CVaR 正交。报鲁棒方案写四件（区间依据、Γ 取值与逐约束、对偶重构与求解器、代价曲线与概率界前提）。触发词：robust optimization、budget of uncertainty、Bertsimas-Sim、robust counterpart、Soyster、price of robustness、LP duality。

## r1561A · 后悔理论 Regret Theory（DI · 2026-12-23 实拉；全文 `r1561A_后悔理论.md`）
- - **★独点1·状态内反事实效用与反馈不对称**：Bell(1982)/Loomes&Sugden(1982) `U(x;y)=v(x)+ψ[v(x)−v(y)]`，ψ 为预期后悔—欣喜项且损失侧更陡；后悔只在「未选方案结果被揭示」时生效（Bell 1983），故「稳获 $40 vs 猜硬币」若硬币不抛可避后悔、必抛则无从避；彩票交换实验通过密封原票/公告新票号操纵反馈不对称系统改变交换率，愿付「regret premium」放弃直接收益；公开成交价的第一价格拍卖触发失败者遗憾抬高报价。
- - **★独点2·非传递性与双曲正弦唯一性**：偏好结构违反传统传递性但满足弱化传递性（SSA 公理化 Fishburn/Sugden/Diecidue）；独立彩票按效用差加权时**唯有双曲正弦 sinh 遗憾函数保传递性**，保留 FSD 合理性、对数效用风险厌恶并解释 Allais 悖论。判据：后悔理论是解释性非传递族，不可塞进要求全序的加权矩阵；成环按 §r736B 报环路径。
- - **★独点3·分工与反馈结构判据**：与 §r768C minimax regret（无概率保守准则）异命题；与 §r853B 前景理论分工（PT 管参照点与概率权重，本条管同状态下未选结果进入效用，假设概率无扭曲）；与 salience theory 为包含链 `原始后悔 ⊂ 显著性 ⊂ 广义后悔`（JBE 2021）。预期后悔常被高估（差 1 分钟错过列车预期高于差 5 分钟，实际无差异，因低估责任外化）。决策记录单列「未选方案在同一状态下的结果是否可见」与「事后向谁交代」两栏。判重五重锁全库 0 专节，四态=增，豆包自留地 0 落地。触发词：regret theory、anticipated regret、regret premium、feedback asymmetry、SSA、双曲正弦、非传递性、Bordalo salience。

## r1563A · 夏普利值与合作博弈分配：公平份额怎么算、以及它何时仍不稳定（DI · 2026-12-23 实拉，control.education + Wikipedia + IIT-CNR Codenotti Lecture 6 + Dauphine Airiau Lecture 8 + napstic 学位论文摘要 ≥5 独立域一手；全文 `references/r1563A_夏普利值与合作博弈分配.md`）
- **★独点1·四公理唯一性与边际贡献平均**：Shapley (1951) 对可转移效用博弈 `(N,v)` 定义 `φ_i(v)=Σ_{S⊆N\{i}} |S|!(n−|S|−1)!/n! [v(S∪{i})−v(S)] = (1/n!)Σ_{π∈Π} Δ_i(π)`，权重即「均匀随机排列中 S 恰好先于 i」的概率；效率 `Σ_i φ_i=v(N)`、对称（等贡献等分）、哑参与人（零贡献得零）、可加性 `φ(v+w)=φ(v)+φ(w)` 四公理唯一确定该解。Hart–Mas-Colell 势函数给递归算法 `P(N,v)=(1/N)[v(N)+Σ_i P(N\{i},v)]`、`φ_i=Δ^iP`；Young 以「对称+边际贡献」、Myerson 以「平衡贡献」分别唯一刻画。判据：分摊共同成本/收益/贡献前先写特征函数 `v(S)` 与 TU 假设，不能用独立成本占比或平均分摊替代。
- **★独点2·公平≠稳定，凸博弈才保证在核内**：三镇共建供水例（单独 100/60/50，两两 130/120/90，联盟 150）按六种加入顺序平均得 `(76.7,41.7,31.7)`，在核内（118.3≤130、108.3≤120、73.3≤90）；平均分摊 `(50,50,50)` 令镇 3 付 50＝单独成本，合作无收益。加权投票 50/49/1、门槛 51 的 Shapley–Shubik 权力指数为 `(4/6,1/6,1/6)`，49 票并不比 1 票更有权力；该例核为单点 `(1,0,0)`，Shapley 落核外。⇒ 超可加博弈下 Shapley 是 imputation（个体理性），**凸博弈**（边际贡献随联盟增大）才在核内。判据：报分配方案必须同时核检（成本版 `∀S: Σ_{i∈S}φ_i ≤ c(S)` / 收益版 `≥ v(S)`），落核外则联盟可能解体。
- **★独点3·组合爆炸、连续延拓与分工**：精确计算需枚举 `2^n` 联盟或 `n!` 排列，大 n 用随机排列采样估计边际贡献；Aumann–Shapley (1974) 对角公式把值延拓到非原子博弈 `(Sv)(ds)=∫₀¹[v(tI+ds)−v(tI)]dt`；SHAP 把特征当玩家、预测当 `v(S)`，工程上用于共享基础设施成本、节能/排放归因与多智能体奖励分配。与 §r1381B 囚徒困境（非合作均衡）、§r813B ICER/QALY（成本—健康产出效率前沿）分工——本条管「可结盟且效用可转移时总量怎么公平分」。报分配写四件（特征函数与 TU 假设、四公理与精确/采样算法、核检与凸性、分的是份额还是权力）。判重五重锁「夏普利值/Shapley value/合作博弈分配/Shapley-Shubik」SKILL 正文 0 专节，四态＝增，豆包自留地 0 落地。触发词：Shapley value、cooperative game、characteristic function、marginal contribution、efficiency/symmetry/dummy/additivity、core、convex game、Shapley-Shubik power index、Hart-Mas-Colell potential、Aumann-Shapley、cost sharing。

## r1565A · 显示性偏好与 Afriat 定理：观测选择能否被某个效用最大化解释，可判定但不可唯一复原效用（DI · 2026-12-23 实拉，3 独立域一手；全文 `references/r1565A_显示性偏好与.md`）
- 独点1：Afriat 定理（1967）：有限观测数据集可由连续递增效用函数最大化生成 ⟺ 无含严格关系的显示性偏好环（GARP），把「理性」化为可检验的无环条件
- 独点2：WARP/SARP/GARP 层层放松：直接显示偏好、间接显示偏好到广义无环，检验的是选择一致性而非心理动机
- 独点3：可理性化 ≠ 唯一identification：同一数据可对应无穷多个效用表示；因此只证「不矛盾」，不能拿拟合效用反推真实偏好或做福利比较
- 来源标注（2026-12-23）：https://www.sciencedirect.com/science/article/pii/S0304406824000764?utm；https://www.sciencedirect.com/science/chapter/handbook/pii/S1574072207000546；http://tandfonline.com/doi/full/10.1080/07350015.2017.1319372 ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。

## r1578B · 纳什议价解：四个公理唯一确定 bargaining 解：帕累托效率、对称、仿射不变、无关方案独立（DI · 2026-12-23 实拉，3 独立域一手；全文 `references/r1578B_纳什议价解.md`）
- 独点1：Nash (1950) 在两人可转移效用议价问题上，以帕累托效率、对称性、效用仿射不变性、无关方案独立性（IIA）四公理唯一导出最大化 (u1−d1)(u2−d2) 的解
- 独点2：IIA 是最强也最争议的一条：新增一个不会被选中的备选项不得改变结果；举 unavoidably 与「非相关替代」对比可检验其合理性
- 独点3：落地：分歧点 d 决定剩余怎么分，改变 d 或效用标度会改结果；对称解不等于平均主义，且只在合作剩余可兑现、威胁点可信时成立
- 来源标注（2026-12-23）：http://www.springer.com/economics/economic+theory/journal/355；http://www.hindawi.com/journals/gt/；https://encyclopediaofmath.org/index.php?direction=prev&oldid=45209 ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。

## r1591C · 结果偏见 Outcome bias：评价决策质量必须固定在决策当时可得信息，结果好坏不能反推过程对错（DI · 2026-12-23 实拉，4 独立域一手；全文 `references/r1591C_结果偏见.md`）
- 独点1：Baron & Hershey (1988)：同一决策文本仅改结局描述，被试对决策质量的评分显著随结果变好而升高；结果知识污染了对过程的事后评价
- 独点2：与后见之明偏差分工：结果偏见改的是「好不好」的评价，后见之明改的是「当时可不可能知道」的概率记忆；两者常共现但机制不同
- 独点3：落地：决策日志须在结果出来前写下备选、依据、概率与触发条件；复盘分两栏评「决策时质量」与「结果实现」，仅以结果奖惩会系统性诱导过度保守或赌运气
- 来源标注（2026-12-23）：https://cognitivebiases.academy/zh/outcome-bias；https://doi.org/10.1037/0022-3514.54.4.569；https://doi.org/10.5334/irsp.751；https://www.peopleapp.com/rmharticle/30018127186 ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。

## r1612A-2 · 技术选型证据分级与规模迁移门（来源：GitHub `Sudhendra/pretrain-index` `AGENTS.md`，8,667 B，SHA `6a25bffdf50316fe9d33f56f941d77417f959ce8`，2026-12-25 r1612-A 实拉）

- **原始机制**：该索引把每条预训练技术标注 `evidence_tier`（T1_replicated_ablation / T2_single_ablation / T3_production_adopted / T4_practitioner_lore / T5_hypothesis_untested）、`scale_regimes` 与 `scaling_verdict`；要求“Match your scale regime first. Never assume a tiny-speedrun win transfers to large/frontier or vice versa”；实现前 `check-stack` 查缺失前置与冲突；推荐支持 `blast_radius`、`exclude_blast_radius`、`step_overhead`、`budget_mode=wall-clock`、`exclude_ids`、`diverse_categories`；compact 卡片带 `observation_outcomes`（混合/负结果），**计数省略零、无观测则字段缺失**；受控实验无论正负都回写 `observations[]`；每条技术附廉价 100 步 smoke test（not_logit 等）。
- **可迁移规则**：选型时把“规模/前提是否同域”当第一道门；给每个候选标证据层级，T5 只能安排验证实验；把前置/冲突检查放在试用前；给推荐加“跳过已试 + 按主类分散”两个去偏参数；报告里负结果不得省略，0 不伪装成缺失。
- **判重**：与既有“加权矩阵/ICE/Pre-Mortem”互补，不重复打分法；`scaling_verdict` / `evidence_tier` / `T1_replicated_ablation` / `exclude_ids` / `diverse_categories` 全库 0 命中。**提升层**：可复用 Skill（选型证据表）／工作流（选前查栈、负结果回流）。触发词：证据分级、T1-T5、规模不可迁移、check-stack、exclude_ids、diverse_categories。

## r1612C-2 · 改造半径与每步开销分级：选技术前按五档 blast_radius、四档 step_overhead（<5% / 5–20% / >20% 未融合）过滤，scaling_verdict 五值分开读（来源：GitHub `Sudhendra/pretrain-index` `taxonomy.yaml` v0.7.1，SHA `106728965937a39219181eea9b3582309bfcf128`，2026-12-25 r1612-C 经 GitHub MCP 实拉；逐串命中 `config-only` / `local-module` / `optimizer-loop` / `distributed-kernel` / `data-pipeline` / `high-unless-fused` / `small-scale-only` / `regime-dependent` / `untested-at-scale`）

- **原始机制**：`taxonomy.yaml` 是索引的单一事实源（validator、SQLite/graph compiler、API 与 UI 共用）。`blast_radius` 五档：`config-only` 只改超参/调度开关；`local-module` 换局部 PyTorch/JAX 层或损失（10–100 LOC）；`optimizer-loop` 改优化器状态、step 循环、梯度同步或精度缩放；`distributed-kernel` 要自定义 CUDA/Triton/CUTLASS 或改并行/collective；`data-pipeline` 要重分词/重过滤/重打包/重建 loader。`step_overhead` 四档：`zero` 不增每步计算/内核启动；`low` 标准 PyTorch 下 step time 开销 <5%；`moderate` 通常 5–20%（除非融合/编译）；`high-unless-fused` eager PyTorch 中小 shape >20%。`scaling_verdict` 五值：`scales-up` / `small-scale-only` / `large-scale-only` / `regime-dependent`（随过训练比、batch、精度、硬件拓扑强变） / `untested-at-scale`；规模档 `tiny-speedrun` <500M、`small-mid` 500M–10B、`large` 10B–100B、`frontier` 100B+。
- **可迁移规则**：① 选型前先定"最大可接受改造半径"和"每步开销上限"，超过预算的候选直接排除，别用"效果可能更好"绕过成本门；② 写开销档时标注目标形态（eager vs 融合/编译），`high-unless-fused` 是可经融合降档的，不是固有成本；③ 每条经验同时写"规模档 + 五值结论"，`regime-dependent` 要列出依赖条件；④ 查 `requires` / `synergizes_with` / `conflicts_with` / `evolved_from` 选前置与冲突；⑤ 按 `symptoms` 十二类（loss-spike、logit-explosion、grad-norm-explosion、moe-router-collapse、fp8-fp4-underflow-nan、slow-convergence、late-stage-plateau、hp-transfer-failure、low-mfu、oom-activation-memory、long-context-degradation、val-downstream-mismatch）对号入座；⑥ 优化目标按 `optimization_axes` 五轴（样本效率、算力效率、系统吞吐、稳定性、下游与推理耦合）先写主轴。
- **判重**：`blast_radius` / `step_overhead` 各 1 处只在 r1612A-2 字段罗列中；`high-unless-fused` / `optimizer-loop` / `distributed-kernel` / `small-scale-only` / `regime-dependent` / `untested-at-scale` 全库 0 命中；与 A2 重叠约 35%，独有增量 >65%（五档边界、5%/20% 线、五值结论语义、edge/symptom/axis 字典）。**提升层**：可复用 Skill（技术选型成本评级表）／工作流（先定改造半径与开销上限再选型）。触发词：blast_radius、step_overhead、high-unless-fused、scaling_verdict、small-scale-only、regime-dependent、symptoms、optimization_axes。

## r1614B-3 · 带钱的决定要“判定词+来源数字+未知占位+停手线”，建议不得与判定相矛盾（来源：GitHub `adaptyteam/paywall-expert` `SKILL.md`，SHA `a660f937604da87da0d9050e031e05e0602a6c52`，2026-12-25 r1614-B 经 GitHub MCP 实拉）

- **★判定词是承诺，不是修辞**：用 `SHIP`（每用户净收入明显升、修复无实质下行，或可逆改动值得试→写 `SHIP AS A TEST` 并给回滚线）/ `HOLD`（数据太少或无清晰差异，必须说清什么能定案）/ `ROLL BACK`（每用户净收入明显降）/ `FIX FIRST`（有拒绝阻断、埋点坏了或页面看不懂）。首词大写，后跟一句人话。**最终建议必须与判定一致：不许说 HOLD 又劝你改；明显坏选项用一行点名它为什么坏。**
- **★每个数字必须有来源，否则删掉**：数字只能来自用户消息、本次会话里的脚本输出、或本地文件；不凭记忆给“典型”跌幅、样本量或心算金额。**没有来源的数字不是估计，是违规。** 对小数样本更硬：一组 **<25 个买家**永远不够，多于 25 也可能仍不够；**绝不在单日数据上改价**。
- **★固定输出骨架**：`VERDICT: 一句话` → `Why:` 2–4 个数字（先用户自己的）→ `Money:` 差距折合每月多少钱，或还差什么才能算 → `Next:` 改什么 → 给谁看 → 看哪个指标 → 需多少用户/天 → 达到什么保留 → 达到什么回滚。没有的栏位可以省略，不编造。测试样本量要按**真正决定去留的指标**、从**进入这个指标的人**算：若保留线是每观众收入，就数观众，别数 trial；价格/套餐改动同时给 `--net-a`/`--net-b`，样本不够就直说并给更粗的改动或更便宜的检查。
- **★未知用方括号槽位，不用“待核实”的假数**：做方案/文案前先列 **Known**（只说用户说过或项目里看得到的）与 **Missing**；文案与版式只能写 Known，其余一律 `[feature 2]`、`[number of sounds] sounds` 这样的槽位。**“sleep sounds app”不等于有 120 条声音、定时器、混音器或离线模式**；写了数字再加“please verify”仍是编造。读 `references/audit.md` 的 Building a paywall 节再动手。
- **★证据强弱要写在话里**：保留 `tested` / `just what is common` / `winners only` 这类 trust grade；“自己历史 > 基准”，基准只告诉你往哪找、不证明谁赢；“前后对比弱”，必须问同期广告、素材、国家、季节是否改变；“只对赢家测出的提升”是上限不是预测。比较要像比得像：`view_paid`（30 天内付费 ÷ 看到付费墙的人）与 `install → paid` 不是一个指标，没全国转化数据就标 APAC 等区域切片；单套餐分子定义不明时明说这是解释而非事实。
- **判重**：`SHIP AS A TEST` / `FIX FIRST` / `bracket slot` / `25 buyers` / `money behind it` / `trust grade` / `made-up count` / `please verify is still made up` 全库 0；与既有加权矩阵/Pre-Mortem 决策条重叠约 30%，独有增量是**固定判定词与输出骨架、数字来源硬约束、Known/Missing 槽位、小样本停手线与按决定指标算样本**。**提升层**：工作流（建议生成与自检）／可复用 Skill（数字型建议的证据契约）。触发词：SHIP AS A TEST、HOLD、ROLL BACK、FIX FIRST、known missing bracket slot、25 buyers、trust grade、before-after weak、net revenue per user。

## r1615A-1 · 信息缺口决策 IGDT：严重缺信息不用概率，改以无界视界 α 报抗失败与意外成功门槛（来源：arXiv:1110.6460 / 1112.1868 / DOI 10.1111/2041-210x.12046 / 10.1007/978-3-030-05252-2_5，2026-12-26 r1615-A 实拉）

- **原始机制**：Harp & Vesselinov（LANL）区分「严重缺信息」与「概率未知可估」，无法定频率即不能概率刻画；以名义值为锚建无界不确定性模型，鲁棒函数 `α̂(q)=max{α: 所需性能目标被满足}`、机会函数 `β̂(q)=min{α: 达成期望性能目标的可能性的存在}`，二者可协同或对抗。Troffaes & Gosling 证「every info-gap solution is maximal with respect to a suitably chosen imprecise probability model」。McShane 等列四项质疑：名义估计敏感、局部化、误差模型任意、似然度 ad hoc，不得当默认方法。
- **可迁移规则**：① 输出固定四项（名义估计及来源、性能门槛 q、α̂、β̂）并声明误差模型参数化与邻域范围；② 与 r768C minimax regret（有界矩阵）、r1554A Γ 鲁棒优化（有界集合 min–max）、r1459B Ellsberg（质疑单一可加概率）分工；③ 不把 α̂ 称最优解，缺名义锚点时不套用。
- **判重**：`info-gap` / `α̂(q)` / `opportuneness function` 在 SKILL 正文、module-memory、KB、co-learn 全 0（r768C 曾明确留白 Info-Gap 数学）；四态=增（加厚现有），豆包自留地 0 落地。触发词：IGDT、robustness function、horizon of uncertainty、severe uncertainty。
