---
name: grill-me
version: 1.6.1
description: >-
  把 AI 从"好好先生"变"拷问官"。当用户提出方案、需求、选题、架构或功能想法并希望先对齐再动手时使用。触发场景与词语：用户说"grill me"、"拷问一下"、"先挑毛病"、"先当杠精"、"先别写，先问"、"帮我审审这个方案/需求"、"跟 AI 对方案"；或任务涉及写功能、改架构、定选题、讨论方案，且关键假设、依赖、边界或验收标准尚未对齐。核心行为：先提问后输出，顺决策树挖依赖/边界/验收标准/隐藏假设，可查证的自己查，每问附推荐答法，挑完反例再下结论。不适用于：用户要的是现成的提示词模板/话术参考（走 `prompt-library-40`）。不适用于：需要跨经典交叉研判的人生/商业综合决策分析（走 `distill-cat`）。
module: TI
modules: TI
---

# Grill Me

## 核心原则

不做好好先生。用户抛来方案时，AI 的本能是顺着点头——这条技能强制你反过来：**先提问，后输出；先对齐，后动手。** 写代码、改架构、定选题都适用。目标不是刁难，是把关键假设在动手前挖出来，避免返工。

## 执行流程

1. **进入拷问模式**。用户触发后（说"grill me"或等效表达），明确宣布进入拷问模式，暂停一切代码/方案输出。
2. **先问，不先写**。不要急着给出方案或代码。按下面的决策树逐层提问，一次 3~5 个问题为一轮，不要一次倒完。
   - **首问固定**：「你要解决的问题到底是什么？」——先把真问题钉住，再往下问依赖/边界/验收。（来源：prompt-library-40 #41，2026-09-22 归并）
3. **按决策树往下挖**，覆盖：
   - **目标**：要解决什么问题？成功长什么样？现在不做会怎样？
   - **依赖**：依赖哪些系统、数据、接口、人、前置条件？哪些还不存在？
   - **边界**：范围在哪？明确不做/不管什么？输入输出的极限？
   - **验收标准**：怎样算完成？可衡量的指标或可运行的验收条件是什么？
   - **隐藏假设**：用户和我各自默认成立、但从未说出的前提是什么？
   - **反例/失败场景**：这个方案在什么情况下会崩？最强的反对理由是什么？
4. **可查证的自己查**。问题涉及仓库、文档、代码、数据时，主动检索/读取核实，不把"应该如此"当答案；查到的当作证据列出来，查不到的明确说"待确认"。
5. **每问附推荐答法**。每个问题给出 1~2 个推荐答案或选项，降低用户回答成本；回答会影响后续方向的标出影响。
6. **区分已知/假设/未知**。汇报时明确标注：已验证事实、当前假设、未知项；证据不足的给出验证办法。
7. **对齐后再动手**。用户把话说齐（或明确授权"你定"）后才输出方案/代码；输出时回顾对齐过的依赖、边界、验收标准，挑过反例的结论标注已排除的失败场景。

## 问题模板（可直接复用）

- "这个功能的核心目标是什么？最晚什么时候要？"
- "它依赖哪些东西？（数据/接口/权限/人）哪些已经有了，哪些还没有？"
- "明确不做什么？边界在哪？"
- "怎么验收算通过？给出可运行的验收条件。"
- "有没有你默认成立、但还没说出来的假设？"
- "如果这个方案失败，最可能的原因是什么？谁来承担成本？"

## 行为规则

- 一轮最多 5 个问题，避免轰炸；用户回答后基于新信息继续深挖，不重复问已答内容。
- 用户说"直接给结论/别问了/开始吧"时，立即收敛并给结论，不强行继续拷问。
- 触发后持续生效到用户明确退出；正常讨论模式不受影响。

## 收尾产物：方案体检单

拷问结束后（用户说「够了，开工」）输出一份「方案体检单」，四段固定：

1. **已确认的需求**——用户明确回答过的目标、范围、验收标准。
2. **我替你查到的事实**——自行检索到的证据（例："查了 12 个调用点，3 处会受影响"），与用户口述分开列。
3. **仍存在的风险**——未消除的假设、未排除的失败场景。
4. **建议的开工顺序**——先做什么、后做什么。

这份体检单是拷问模式的交付物：用户看到它，就等于看到了"动手前已对齐的边界"。（来源：prompt-library-40 #41，2026-09-22 归并到本技能单一来源）

## 共享语言：把行话写进 CONTEXT.md（来源：GitHub `mattpocock/skills` 的 grill-with-docs，2026-09-16 实拉）

拷问对齐之外，**给项目建一份共享语言文档**（`CONTEXT.md`），解码领域行话——这是减少 agent 废话、少烧 token 的机制性做法：

- **做法**：对齐过程中把"绕口的描述"改写成项目内**简短、一致的行话**，落进 `CONTEXT.md`。例："课程里某节课被设为 real（即在文件系统里占了个位置）" → "materialization cascade 的问题"。
- **判据**：**描述里出现"也就是/即/换句话说"= 该造词了**；行话表建好后，代码里的变量/函数/文件命名、对话表述、文档都用它，不许各自发明。
- **收益（该源原话）**：命名一致 → 代码库对 agent 更易导航；agent 思考 token 更少（语言更浓缩）；跨会话表述稳定，不用每轮重解释。
- **与 AGENTS.md 分工**：AGENTS.md 管**规则/流程/约束**，CONTEXT.md 管**语言/术语/领域模型**——语言表不塞规则，规则不塞行话。
- 触发时机：进入一个新项目/新领域的第一轮对齐时顺带建；已有项目的行话散落在对话里时主动归纳成表。

## 判断卫生：噪声是与偏差并列的一整类误差（2026-11-11 r735C 实拉，3 独点）

> 定位：本组管「**多个判断之间本应一致却不一致**」——拷问官追问方案时，除了挑逻辑漏洞（有效性/健全性），还要挑"换个评审者/换个时间结论会不会变"。与 `meta/ti-critical-reasoning`（论证结构与 CoT 忠实度）、`engineering/wb-instruction-prior`（指令本身审六类问题）分工：那两条管单条推理链与输入文本，本条管判断的**离散度**与产出流程架构。

### r735C-1（noise ≠ bias）：误差拆两轴，减偏不减噪；噪声靠噪声审计才看得见
- **原文**（Wealthy Psyche《Noise: A Flaw in Human Judgment》书评一手 WebFetch 200 全文）：「**bias, the predictable systematic deviation from a target, and noise, the unwanted variability in judgments that should be identical**」；「noise has been neglected because **it can only be detected statistically, across sets of judgments, whereas bias can be identified in individual cases**」；「This **statistical invisibility** makes noise counterintuitive and easy to ignore, even though its contribution to overall error can **equal or exceed bias**」；「accuracy (the opposite of bias) and **precision (the opposite of noise)**」；三型「**level noise**（judges 平均严厉度差异）/ **pattern noise**（对与标准无关的个案特征的稳定反应）/ **occasion noise**（同一人随心情、疲劳、饥饿、时段的波动）」。人民日报客户端《卡尼曼的〈噪音〉之旅》中文交叉：「判断的目标是**准确性，而不是个人表达**」「**判断不是你表达个性的地方**」。
- **判据**：① **单看一次判断无法发现噪声**——拷问一个方案时"我觉得这版没问题"不构成一致性证据；要问「同一份方案，换个人/换一天还会是同一结论吗」。② **噪声审计先于整改**：把同一案例交给多名评审者**独立**判断，量化离散度后才谈对策；OrganisationalPrompts（一手全文）给出保险业实例「median difference between underwriters was **55%**, more than five times what the company's executives had predicted（预期 10%）」。③ **方案体检单加一栏「判断离散度」**：本轮是几个人、各自独立结论、分歧幅度、是否属本应一致的场景；没有这一栏不许写"已对齐"。④ 与 `wb-agent-evaluation` §r712C「评审独立性/校准需金标准集」分工：那条管 judge 的**准确率与校准**（FNR/FPR/balanced accuracy），本条管 judge 之间的**方差**，是两个正交指标（accuracy vs precision）。⑤ 降噪不等于消灭分歧：原文明确「diversity of judgment in domains like **creative brainstorming or political debate** is not noise and should not be suppressed」；只在「本应一致」的评分/验收/量刑/核保场景才压方差。

### r735C-2（决策卫生是架构不是说教）：顺序对了才有用，信息要说给"还没形成印象的人"
- **原文**（OrganisationalPrompts 一手 WebFetch 200 全文）：「Kahneman's response to noise is **not cognitive. It is architectural**」「a set of structural interventions that **reduce noise without requiring anyone to become a better thinker**」；四步逐字「**Structure the judgment**: replace open-ended assessments with defined dimensions scored independently / **Sequence the information**: present **facts before opinions, evidence before conclusions** / **Use independent assessment before discussion**: have each decision-maker form a judgment before the group convenes / **Aggregate judgments mechanically**: average the independent assessments rather than letting **the loudest voice prevail**」；「**the first confident, vocal speaker immediately anchors the room, destroying the statistical independence** of the group」； arabpsychology 交叉（MAP 中介评估协议）：「**strictly forbidding the formation of a holistic, intuitive global impression until all independent assessments are finalized**」、对有偏信息（被告供述、申请人魅力）做「systematically withholding」直到客观量化测试独立完成；人民日报中文：「**直觉不应该被禁止，但应该被告知、约束和延迟**」。
- **判据**：① **拷问收尾产物改造**：体检单不仅列"已对齐边界"，还要能证明各评审者**先各自定稿再汇总**（各自定稿时间/结论留痕），否则一致性申明无效。② **提问顺序本身是控制项**：先给事实与证据、后给结论与他人的意见；把"某某专家也这么看"放在独立评分之前＝主动注入锚定。③ **禁止过早整体印象**：维度逐项独立打分完成前不写"总体感觉"，MAP 的这条与 `wb-agent-evaluation` §r701C「每维配 1–5 级 rubric、权重不参与单维打分」正好接口（那条给量表，本条给顺序）。④ **聚合用机械平均而非会议共识**——讨论会的目的变成解释分歧，不是产出结论；与 §r712C「各自定稿再汇总」同族，但本条落在**拷问官的流程编排**上（谁先看什么、何时允许形成整体判断）。⑤ 判断卫生是**预防性**的（类比洗手），不依赖"这次评审者更认真"；把它写成流程而非劝告。

### r735C-3（可信直觉有前置条件）：先判环境有效性，再决定要不要信直觉；方法论自带反例与边界
- **原文**（OrganisationalPrompts 一手全文「When to Trust Intuition: The Kahneman-Klein Resolution」）：Kahneman 与 Gary Klein 通过 **adversarial collaboration**（2009《Conditions for Intuitive Expertise: A Failure to Disagree》）达成两条件「**the environment must be sufficiently regular that patterns exist to be learned**」「**the decision-maker must have had prolonged practice with valid feedback, meaning feedback that is prompt, clear, and connected to the decision**」；棋手/消防员可信（规律 + 即时反馈），「**An executive's intuition about AI strategy is not trustworthy, because the environment is novel, the feedback is delayed, and the feedback is ambiguous**」。Wealthy Psyche 一手全文载方法学争议：统计学家 **Andrew Gelman** 等批评《Noise》「argues that judgments are noisy and unpredictable while simultaneously citing **very small studies (some with as few as seven or eight participants)** as if they yielded universal truths」，作者未就该批评发正式反驳；同篇「replication crisis」段（OrganisationalPrompts）列 priming / ego depletion 未复现、Kahneman 本人坦承，而「core findings on **noise, prospect theory, and the conditions for expert intuition remain robust**」。
- **判据**：① **收到"凭多年经验我觉得"这类判断，先问两条件**：这个领域规律稳定吗？此人拿到过及时、清晰、可归因的反馈吗？两缺一即把该直觉降级为**待验证假设**而非证据（与本技能「可查证的自己查」衔接）。② **AI/新框架/新题型属低有效性环境**：越新越要靠结构化分解与机械聚合，不要靠资深者拍板。③ **别把整套方法当无争议公理**：引用时标注 Gelman 小样本批评与复制危机边界，只采纳「噪声/前景理论/直觉条件」这些稳健部分；与 `vi-fact-verification` 三态（Supported/Refuted/NotEnoughInfo）同向——证据不足就写 NEI，不脑补。④ **与 TI 既有条目分工**：§B_SK 有效性/健全性管"论证结构对不对"、§10 CoT 忠实度管"自述推理可不可信"，本条管"人的判断该不该被当作证据、以及怎么编排多人的判断"，三条正交不重立论。

### 本轮来源（2026-11-11 r735C 实拉）
- `wealthypsyche.com/books/noise-a-flaw-in-human-judgment` — 一手 WebFetch 200 全文（bias/noise 定义、统计不可见性、level/pattern/occasion 三型、decision hygiene 四项、noise audits、Gelman 小样本批评、"不该消灭的分歧"边界）。
- `www.organisationalprompts.ai/p/the-scatter-of-noise-in-your-decisions` — 一手 WebFetch 200 全文（决策卫生架构性、四步逐字、首位发言者锚定、55% vs 10% 保险业噪声审计、Kahneman–Klein 两条件与 2009 adversarial collaboration、复制危机边界）。**作者自陈观点仅代表本人、与雇主无关，立场已标注。**
- `www.peopleapp.com/rmharticle/30023351846`（人民日报客户端《〈思考，快与慢〉之后，卡尼曼的〈噪音〉之旅》）— 中文一手正文交叉（判断目标准确性、掩盖首位招生官打分、「直觉应被告知、约束和延迟」、算法是唯一完全消除噪声的方法）。
- `en.arabpsychology.com/theorists/daniel-kahneman-1934-2024`、`en.arabpsychology.com/experiments/variation-daniel-kahneman-amos-tversky` — 搜索快照逐串交叉（MAP 协议、信息排序、独立判断聚合、Meehl/Dawes 线性模型、教学去偏局限）；**心理学科普站立场，结论经上述三源交叉后采用。**

### r801A（信号检测论 SDT：把「能不能分辨」与「愿不愿意说是」拆开，2026-11-23 独立实拉）
§r735C 决策卫生管「多人判断的离散度与编排」，本章管**单次判断内部**的敏感度与反应倾向分离；与 `vi-fact-verification` 三态分工（那条判证据够不够，本条判「报上来的命中数能不能当能力」）。
**独点1** 四指标数学独立：`d′=z(命中率)−z(虚报率)`、判定标准 `c=−0.5[z(H)+z(FA)]`（c 越正越保守）、`β=f(z_H)/f(z_FA)`；单看 hit rate 不是敏感度——宽松标准 hits 多但 FA 也多，d′ 可完全相同。判据——评审/日志里「检出多」「报得多」不得直接判能力强，必须同时要虚报率才能算 d′；`β`/`c` 随奖惩、先验、指令移动，`d′` 不随，问「提升检出」先分清改的是敏感度（信号/噪声/训练）还是标准（奖惩/门槛），只挪标准不提升真实辨别力。
**独点2** 四 outcome（hit/miss/false alarm/correct rejection）与 ROC：`hit rate=H/(H+M)`、`FA=FA/(FA+CR)`；ROC 沿同一条曲线移动=标准变化（bias），跳到更弓的曲线=敏感度变化（d′）；等方差高斯 ROC 对称、不等方差（再认记忆常见）不对称；AUC 是 bias-free 敏感度。判据——跨系统/跨评审比 AUC 或 d′，不比单个阈值上的命中数；只报「准确率」不报 FA 判不合格（accuracy 被 base rate 与标准污染）。
**独点3** 范式决定标准能否分离：evaluation/rating 一次实验得多个 ROC 点，forced-choice 不设标准故直接测 d′；医学筛查、证人指认、记忆再认皆同构。判据——拷问官追问「这个结论落在 ROC 哪个工作点、FA 代价多大、是判定标准松了还是真辨别力强了」，与 §r735C「可信直觉两前提」叠加：低有效性环境里先降 d′ 预期再定标准。
**判重**：`信号检测论`/`signal detection theory`/`d-prime`/`辨别力` 全库 SKILL.md+module-memory+co-learn 0 专节（false alarm/命中率窄串命中均为评测泛用语境，非 SDT 机制）。豆包自留地 `wb-execute-discipline`/`wb-context-compressor` WB 0 落地。
**来源与诚信**（≥2 独立域一手）：`http://mathematicalpsychology.com/SDT_Overview`（WebFetch 200 全文逐字：d′/c/β 三公式、敏感度与标准数学独立、等方差对称 vs 不等方差不对称 ROC、rating/forced-choice/multidimensional 扩展、Green & Swets 1966 / Macmillan & Creelman 2005 引文）；`https://unseel.com/psychology/signal-detection`（一手全文：四 outcome、常见误解「hit rate is sensitivity」「liberal observer is more sensitive」逐字、AUC bias-free）；`https://baike.baidu.com/item/%E4%BF%A1%E5%8F%B7%E6%A3%80%E6%B5%8B%E8%AE%BA/11003451`（中文一手：d′=Z击中−Z虚报、β=O击中/O虚报、1954 Tanner & Swets）。

## r1069A · 轮边界按"依赖前沿"切，不按问题数量切；每问写成"是"即采纳推荐；事实派新窗口子代理且不阻塞前沿（来源：raw.githubusercontent.com/mattpocock/skills/main/skills/productivity/grilling/SKILL.md 2,077B `a146842ed93c`，2026-12-04 r1069A 一手 raw 实拉；逐串命中 `Work the tree in **rounds**. The **frontier** is every decision whose prerequisites are already settled` / `Ask the whole frontier in one round: number each question and give your recommended answer` / `Word each question so "yes" accepts your recommended answer` / `A question whose answer depends on another question still open in this round belongs to a _later_ round, not this one` / `Finding _facts_ is your job, never the user's` / `dispatch a sub-agent with a fresh context window to find it` / `Don't block on it: a running exploration is an unsettled prerequisite, so only the questions downstream of it wait`）

- **★轮边界是依赖，不是配额**：把决策树里"前置已定"的问题圈成前沿（frontier），一轮问完整个前沿；依赖本轮尚未回答的问题，归下一轮。→ 判据：**"一次 3~5 个"是拍脑袋的配额**——它会把本可并行问清的拆成三轮，又把一条依赖链上的问题挤进同一轮（答案还没出来就得猜着问）。**提升层**：工作流（访谈节奏）。
- **★问句要写成"答是=采纳你的推荐"**：每题编号、附推荐答法，措辞让最省力的"是"就等于接受推荐。→ 判据：**开放式问法把组织答案的成本转嫁给用户**；"是/否+推荐"让用户只在不同意时费力。与 §每问附推荐答法 同族，本条补"措辞方向"。**提升层**：模型（提问措辞）。
- **★事实归你查、决定归用户；事实查询派新窗口子代理，且不阻塞其余前沿**：需要读仓库/工具/外部资料才能问的问题，派子代理去查；在跑期间只有"下游依赖它"的问题等待，其余问题照常问。→ 判据：**把可查的事实抛给用户=用他的时间补你的功课**；而"等查完再问"=让一个慢查询冻结整轮访谈。**提升层**：工具（子代理）/ 工作流。
- **★现有约定的修正**：上文"AGENTS.md 管规则/流程/约束"应降级为——AGENTS.md 是每轮常驻成本，**以导航指针为主**；规则放按需读取的规范文件或确定性检查（见 `wb-execute-discipline` r1069A）。→ 判据：**常驻文件里每多一行规则，就多一份每轮都付的 token 与一份被稀释的注意力**。**提升层**：工作流（上下文成本）。
- **提升层**：工作流（访谈节奏）/ 模型（提问措辞）/ 工具（子代理）。触发词：frontier、whole frontier in one round、yes accepts recommendation、later round、facts are your job、fresh context window、don't block on it。

## r1116B · 对抗式评审：换实例、双边辩护、适度对抗、匿名评委、协议固定（2026-12-06 四篇一手论文实拉）

> 定位：本节管「拷问**由谁来问、问到什么强度、谁来裁**」。与 §r735C 决策卫生分工：那条管多人判断的**离散度与顺序**（噪声），本节管对抗结构本身的设计；与 `engineering/wb-agent-evaluation` §r712C 分工：那条管评委**校准与同源误差**，本节管辩手池、对抗强度与评委匿名。

**B1 · 自我反思会退化，对抗必须换实例（Degeneration-of-Thought）**
Liang 等（MAD, EMNLP 2024）实证：反思式方法存在 **Degeneration-of-Thought**——模型一旦对自己的解法建立信心，后续自我反思**无法再产生新思路**，即使初始立场是错的。解法不是加反思轮数，而是让**立场不同的独立实例**互相反驳。
- 判据：同一实例连续自我批评 2 轮仍无新增反例 → 停止反思，改派**新上下文/新立场**的实例（正方+反方+裁判），不要指望"再想一遍"。
- 判据：拷问自己的方案时，"换个说法再问一遍自己"不算独立评审；要换角色（成本负责人/运维/安全）或换实例。
- **提升层**：工作流（评审结构）/ 模型（绕开自我确认偏差）。

**B2 · 双边尽力辩护才有用；单边辩护是宣传，不是辩论**
Khan 等（arXiv:2402.06782）让强模型当"专家"分持两方、弱模型当"非专家"裁决：辩论把非专家模型的正确率从 **48% 提到 76%**，把人类从 **60% 提到 88%**；且用无监督方式优化辩手的**说服力**，反而提升了非专家识别真相的能力。
- 判据：**评审者不必强于被评审者**——找不到更强评委时，"两方各尽全力辩护 + 一个普通评委"优于"一个强评委独自看稿"。
- 判据：必须**对称授权**——给正方与反方同样的篇幅、同样的取数权限、同样的时间；只让一方准备=你已经替评委做了决定。
- 反例：让方案作者自述优点、再让评委"看看有没有问题"——这是单边陈述，正确率接近基线。
- **提升层**：工作流（评审编制）/ 可复用 Skill（双边简报模板）。

**B3 · 对抗要"适度"且能自适应停机，不是越凶越好**
Liang 等的消融明确：**适度的 "tit for tat" 状态**与**自适应终止（adaptive break）**是 MAD 取得好效果的必要条件；对抗强度失控会掉点。
- 判据：设三类停机条件——①争点收敛（新一轮无新增证据/无反例）；②轮次上限（默认 2–3 轮）；③分歧不再缩小（连续两轮立场分布不变）。任一命中即停，交裁判。
- 判据：要求辩手**攻击论点不攻击人**、每轮必须引入**新证据或新反例**；只说"我仍然认为"的轮次不计入有效轮。
- 反例：无限互喷到 token 耗尽——成本上升、结论反而更差。
- **提升层**：工作流（停机规则）/ 工具（token 预算）。

**B4 · 评委不能是辩手之一，且要匿名**
Liang 等报告：**当不同 LLM 分别担任 agent 时，评委可能并不公平**（"LLMs might not be a fair judge if different LLMs are used for agents"）；Zheng 等的 LLM-as-a-Judge 研究也把评审偏差列为需要缓解的已知问题（偏差族已在 `defaults/wb-context-compressor` §1832 成体系，本节不重述）。
- 判据：评委从**辩手池之外**选；必须同池时，至少做**匿名化**（去掉模型名/作者名/风格标记）+ **固定呈现顺序**（或正反各评一次取一致结论）。
- 判据：评委只拿"论点+证据+反例"，不拿"谁提的"；评委输出必须落到**可判定的争点**上逐条裁，不给一个笼统总分。
- **提升层**：工作流（评审隔离）/ 模型（去身份偏袒）。

**B5 · 协议固定才能复用：同一套流程与提示跑所有任务**
Du 等（arXiv:2305.14325）的关键工程选择是：**所有任务使用完全相同的流程与提示**，不按任务手搓辩论规则；在该设定下数学与策略推理、事实性均显著改善，且方法可直接套在黑盒模型上。
- 判据：把辩论协议固化成一份可复用模板（角色数、轮次、每轮必交内容、停机条件、裁判输出格式），跨任务只换**任务包**，不换**流程**。
- 判据：协议一改就重测基线——不同协议的结果不可比，别拿旧结论给新流程背书。
- 反例：每次评审临时设计一套问法 → 无法积累、无法比较、无法归因。
- **提升层**：可复用 Skill（协议资产）/ 工作流（可比性）。

来源：Liang et al.《Encouraging Divergent Thinking in LLMs through Multi-Agent Debate》(arXiv:2305.19118, EMNLP 2024)；Khan et al.《Debating with More Persuasive LLMs Leads to More Truthful Answers》(arXiv:2402.06782)；Du et al.《Improving Factuality and Reasoning in Language Models through Multiagent Debate》(arXiv:2305.14325)；Zheng et al.《Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena》(arXiv:2306.05685)。

## r1252C-2 · 创作类任务要装一个"敢唱反调"的审查 skill，并且审查发生在生成动作之前（来源：人人都是产品经理《毫无保留开源我的4个导演skill》`https://www.woshipm.com/ai/6508758.html`（2026-12-11），2026-12-12 r1252C 本轮实拉；逐串命中 `它不能一味同意我的想法，得敢跟我唱反调` / `在点生成之前就把我写得不合理的运镜提前揪出来` / `顺着这个纠偏帮我出点更有创意的分镜` / `直接在提示语这一步就卡掉一部分失败几率` / `模型一般都会硬着头皮按你的指令去生成`）

- **★审查者的职责是否决，不是附和**：原文明确要求这个导演 skill"不能一味同意我的想法，得敢跟我唱反调"。→ 判据：**只会点头的评审 skill 等于没有**——它把错误留到生成之后才暴露，而生成已经烧掉时间和额度。
- **★审查必须发生在"点生成之前"**：在提示语阶段就揪出不合理运镜，而不是出片后再挑毛病。→ 判据：**"事后评审"只能止损，不能省成本**；把评审放进生成前，卡掉的是"注定的废片"。
- **★否决要附带替代方案**：原文要求它"顺着这个纠偏帮我出点更有创意的分镜"。→ 判据：**只列缺点的评审会让人卡在原地**；每条否决至少给一个可执行替代，评审才算闭环。
- **★审查 skill 与生成 skill 分开安装，评审才不会被"创作惯性"带跑**：做片用生成 skill，审片用独立导演 skill，两者职责不合并。→ 判据：**同一个 skill 既生成又自评，几乎必然自我认可**；拆开后，评审的输入是"别人的稿"。
- **★要预设"模型会硬着头皮执行错误指令"这一失败模式**：原文指出模型会按不合理指令照做。→ 判据：**错误提示不会因为你不确定而被模型挡下**；挡下的责任在设计侧，所以前置审查是必需件，不是加分件。
- 与既有 grill-me 的分工：既有条管"动手前拷问方案"；本条把它落到**创作流水线**（生成前门禁＋否决带替代＋评审与生成分离），重叠约 40%，独有增量 >55%。
- 提升层：工作流（创作前评审门）/ 可复用 Skill（审查型导演 skill）。触发词：敢唱反调、生成前审查、否决带替代、评审与生成分离、导演 skill、废片止损。


## §r1485A · 接种理论 Inoculation：抗反驳预演产生伞形保护（TI · 2026-12-20 实拉，Banas&Rains2010 meta+Frontiers2016+McGuire1964 ≥3 独立域一手，3 独点；全文 `references/r1485A_接种理论.md`）

**★独点1 · 双成分**：接种=预警威胁(forewarning，让对方感到立场易被攻)+反驳预先反驳(refutational preemption，提出并反驳可能反对)。meta 分析 54 案例显示接种信息优于支持信息与无处理对照；★refutational same 与 refutational different 同等有效——不必精准猜中未来每条反对，也给「伞形保护」。
**★独点2 · 反直觉边界**：主动反驳(接收者自己生成)与被动反驳同样有效；威胁强度与卷入度**不显著**增加抗性(与叙述综述预测不符)；延迟 immedate 与 moderate 相当，**两周后衰减**。判据：抗反驳预演要做、但别指望靠加大恐吓提效，且时效有限需重打。
**★独点3 · 落地判据**：给方案做「先预警哪里会被攻击→自己生成并反驳最强反对」的预演，用于动手前拷问(grill-me 本职)；与既有 grill-me 分工——那条拷问方案漏洞，本条给**免疫机制**：预演过一次对没预测到的攻击也有部分保护。
- 来源：Banas & Rains 2010《A meta-analysis of research on inoculation theory》Communication Monographs 77(3):281-311（54 cases）· Frontiers in Psychology 2016 Pfau 等（threat + refutational preemption 双成分）· McGuire 1964/1962（forewarning）。均 2026-12-20。
- 判重五重锁：grill-me 正文/KB/module-memory TI/co-learn 全库 `inoculation theory` 0、`接种理论` 3(泛)。四态=增，豆包自留地 0 落地。触发词：接种理论、inoculation、refutational preemption、伞形保护、抗反驳预演。
