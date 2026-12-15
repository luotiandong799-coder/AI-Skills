# r1356B · SRK 三层行为 × GEMS 差错分类

> RI · 2026-12-15 实拉，≥4 独立域一手；SKYbrary GEMS 官方页（EUROCONTROL 描述 + 三层 × 差错 + 错层失误）+ KMCenter SRK 模型（三层定义 + 四类失误例子 + 释放心智资源）+ Pilot Syllabus（slip/lapse/mistake 定义与违反三分）+ 玻尔科学百科 CPS 人因（W=需求/资源过载 + 三层差错机制）+ 狼叔医质管《Human Error》读书（处置方式随层级变）。

## 一、SRK 三层级（Rasmussen）

Jens Rasmussen（人因工程专家、电气工程师）提出技能-规则-知识（Skill-Rule-Knowledge, SRK）框架：人在人机界面决策/解决问题时经历三类认知活动层级，框架帮助确定信息最佳呈现方式，设计时须考虑注意力、反应时间、记忆力、手眼协调。

| 层级 | 特征 | 心智资源 | 差错类型 |
|---|---|---|---|
| 基于技能 Skill-based (SB) | 高度熟悉、行为自动、几乎无意识 | 极少 | slip 动作疏漏 / lapse 记忆遗忘 |
| 基于规则 Rule-based (RB) | 识别熟悉情境、套「如果…那么…」规则 | 部分 | rule-based mistake |
| 基于知识 Knowledge-based (KB) | 全新/独一无二情境、无现成规则、靠心智模型推理 | 最多最慢 | knowledge-based mistake |

KMCenter 例子：技能层「周六想去电影院却习惯性驶向上班出口」（自动驾驶、没意识确认目的地）=行动型失误；规则层「按惯例每次加 40 美元油、油价涨后仍不变致油不够」=思维型失误；知识层「陌生城市返程路施工封闭、无规则可循靠推测选路而迷路」。737 MAX 空难中飞行员不知新增系统存在、只能靠原有认知操控=知识层困境。

## 二、GEMS：两维整合（Reason）

SKYbrary 逐字："The Generic Error-Modelling System (GEMS) integrates, within the same framework, the different error mechanisms (slips, lapses and mistakes) and the three levels of performance (Skill, Rule, Knowledge (SRK))." EUROCONTROL 描述："an error classification scheme developed by [Dr. James] Reason that focuses on cognitive factors in human error as opposed to environmental or other context-related factors. GEMS is based heavily on Rasmussen's three major categories of errors: skill-based slips and lapses, rule-based mistakes, and knowledge-based mistakes (SRK). ... a useful method to assess cognitive determinants in complex technological environments."

各层差错原因（SKYbrary 逐字）：
- SB：slips & lapses — "usually errors of inattention or misplaced attention"。
- RB：mistakes — "usually a result of picking an inappropriate rule caused by misconstrued view of state, over-zealous pattern matching, frequency gambling, deficient rules"。
- KB：mistakes — "due to incomplete/inaccurate understanding of system, confirmation bias, overconfidence, cognitive strain, ..."。
- 错层失误："humans are reluctant to move from a RB to KB level even if rules aren't working"。

差错类型定义（Pilot Syllabus 逐字）：Slips（Action Error）correct intention, wrong execution，skill-based；Lapses（Memory Error）forgetting to do something，skill-based；Mistakes（Planning Error）wrong intention, the plan is flawed，分 rule-based（applying the wrong rule or a bad rule）与 knowledge-based（failure in reasoning/understanding the system）。Violations 是刻意偏离规则，分 routine（corner cutting）/situational（压力下破规）/optimising（个人刺激）。

## 三、处置方式随层级变（落点）

狼叔《Human Error》读书逐字：失误（计划对、执行偏，根源是注意/记忆/被打断，not knowledge）靠**防呆、强制核对、减少打断**；错误（计划本身错，缺知识/规则）靠**培训、指南、决策支持**；「为什么非要分？因为处置方式完全不同。失误要靠防呆、强制核对、减少打断；错误要靠培训、指南、决策支持。搞混了，就会出现那种熟悉的场景：对流程失误的人说『以后要更认真』，对诊断错误的人说『以后核对一下』。」

KMCenter 逐字："如果我们能够为熟悉任务中的基于技能、基于规则的行为提供支撑，作业人员就可以释放更多心智资源投入到基于知识类的行为当中。这对于处置突发意外事件、减少失误至关重要。"

玻尔科学百科 CPS 人因：认知负荷 W=需求 D / 可用资源 R，W>1 过载时再努力也补不齐，须改任务或提能力；「将事故原因简单归结为『人为失误』是极度无益的，这相当于医生将病因诊断为『生病了』」。

## 四、判据与分工

- 复盘写「人为失误」=无效诊断；须标层级（SB/RB/KB）+ 差错类型（slip/lapse/mistake/violation），行动项对型，「加强责任心」不是任何一层的有效干预。
- 与 §r763C HRO（事前组织姿态）、§r1324B 自利偏差（事后归因扭曲）、§r888B STPA（组件正常仍不安全的交互危害）、§r795E AcciMap（六层因果）分工——本条专管**个体认知层级与差错类型错配**。
- 触发词：SRK、Rasmussen、GEMS、Reason、slip lapse mistake、skill-based rule-based knowledge-based、frequency gambling、错层失误、人为差错分类、human error not carelessness。

## 来源（2026-12-15 实拉，≥4 独立域一手，逐字）

- SKYbrary（EUROCONTROL/ICAO 合作伙伴）《Generic Error-Modelling System (GEMS)》 https://skybrary.aero/articles/generic-error-modelling-system-gems （WebFetch 200 全文逐字，UID 22700，2023-08-30：GEMS 定义、EUROCONTROL 描述、三层差错原因、错层失误）——第一独立域·航空安全权威库。
- 知识管理中心 KMCenter《技能-规则-知识（Skills、Rules、Knowledge，SRK）模型》 https://www.kmcenter.org/jinengguizezhishi-skillsrules-knowledge-srk-moxing/ （WebFetch 200 全文逐字：三层定义、四类失误例子、737 MAX、释放心智资源）——第二独立域·中文知识管理专业站。
- Pilot Syllabus《Human Error Types》 https://pilotsyllabus.com/en/human-performance-limitations/basic-aviation-psychology/human-error-and-reliability/ （WebSearch 逐字：SRK 三层、slip/lapse/mistake 定义与例子、violations 三分）——第三独立域·航空理论题库。
- 玻尔科学百科《CPS设计中的人因与认知工效学》 https://www.bohrium.com/sciencepedia/feynman/digital_twins_and_cyber-physical_systems_graduate-human_factors_and_cognitive_ergonomics_in_CPS_design 与《监控控制》 https://scipedia.bohrium.com/sciencepedia/feynman/keyword/supervisory_control （WebSearch 逐字：W=需求/资源、三层差错、不是「人为失误」）——第四独立域·科学百科。
- 狼叔的医质管空间《〈Human Error〉：错的从来不只是那个人》 https://byl-hqm.cn/posts/cuid00pOuZLqBsTGf1NUT6Zzi （WebSearch 逐字：处置方式随层级变、对流程失误说「更认真」的错配、主动/潜在差错锋利端/钝端）——第五独立域·质量医疗从业者读书笔记。
