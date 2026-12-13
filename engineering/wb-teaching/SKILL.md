---
name: wb-teaching
version: 1.6.0
description: 教用户学一个新技能/概念（跨会话持续学习）。当用户要求"教我 X / 讲解 X / 我想学 X / 带我入门 X"，或需要为用户规划学习路径、产出课程式讲解时使用。方法论：使命锚定（MISSION）+ 学习记录（ADR 式）+ 流利度≠存储强度（检索练习/间隔/交错）+ 最近发展区 + 课时=自包含可复用组件课件。触发词：教我、讲解、操作说明、让用户照做、步骤怎么写、新手友好、学习路径、入门、带我学、课程、练习、复习、巩固、知识点。
module: KI
modules: KI
---

# wb-teaching — 跨会话教学工作区

来源：mattpocock/skills `teach`（skills.sh /hot 2026-09-15 榜单命中，1377 周装量榜首系同仓库）。用户要学的是一个**有状态的多会话过程**，不是一次性回答。

## 工作区五件套

教学状态落在文件里，跨会话续用：

| 文件 | 装什么 |
|---|---|
| `MISSION.md` | 用户**为什么**想学这个主题——所有教学围绕它锚定；使命变化要经用户确认并记一条学习记录 |
| `RESOURCES.md` | 高质量、高信任的资料清单；**资料不足先补资料，不靠参数记忆硬讲** |
| `learning-records/0001-<name>.md` | 学习记录，编号递增不回收——相当于 ADR：记**非显而易见的领悟**与可能要修订的旧结论 |
| `lessons/0001-<name>.html` | 课时：自包含、教**一个**紧扣使命的小东西，排版干净（Tufte 式），用户以后会回头复习 |
| `assets/` | 可复用组件：共享样式表是每个工作区的第一个组件； quiz/模拟器/图示助手等第二个课时能复用的都做成组件，**复用是默认，内联复制是例外** |

## 教学哲学

- **知识 / 技能 / 智慧三分**：知识来自高信任资料；技能靠相关的互动练习；智慧来自与同行交流。理论物理偏知识，学软件偏技能——按主题配比。
- **流利度 ≠ 存储强度**：当场能想起来（流利度）会制造虚假掌握感；**长期留存（存储强度）才是目标**。课时设计要制造"合意困难"：① 检索练习（先凭记忆回想再看答案）② 间隔（练习分散到时间中）③ 交错（技能类练习混入相关但不同的主题）。
- **最近发展区**：从学习记录计算用户当前在哪、下一步够得着什么——太简单是浪费，够不着是挫败。
- **课时要短、要有单点可赢**：工作记忆很小，一课时给一个**能立刻用上的小胜利**，且直接扣回使命。
- **每课时链回**：用锚点链接相关课时与参考文档；推荐一个该主题最优质的**一手来源**；提醒用户可以随时追问。

## 与本机技能系统的关系

- 要求可视化讲解时，课件配合 Visualizer（图表/交互件）产出；课件本体是文件（落 `D:\腾讯AI\yt\outputs\<日期>_<主题>\`）。
- 学习记录的写法与「经验固化」同源：**非显而易见才记，显而易见的不记**。（原指向的 `wb-loop-engineering` 已于 2026-09-13 删除，此处保留判据本身。）
- **与 `wb-doc-writing` 分工**：教学课时与学习记录走本技能；**写给人看的技术文档**（设计文档 / RFC / ADR / 评审报告）与其评审走 `wb-doc-writing`。学习记录里的"决定记录"格式可参考那边的 append-only 决策日志（写错不编辑，新增覆盖条）。

## 让用户亲手照做的操作说明写法（2026-11-22 外部共学 EXT-S1）
教学产出常含「请用户本人点一下」的步骤（对应 rules/01 沙箱提权须用户亲手双击）。写给不了解内情的新手：
- **一次一步 + 预期反馈**：每步只有一个动作，写完必须说「做完会看到什么」（颜色变、开关到右、某行出现）；没看到预期结果→「停下，截图发我，别接着点」。不写「应该就行了」。
- **点名唯一 + 不碰清单**：屏幕上有多个相似按钮时必须点名对的那个，粒度=第几行＋该行开头的字＋点哪边哪个图标，其余相似项显式写「不碰」。
- **位置不凭猜**：按钮字样/位置没亲眼核过或没对照当前截图，先别写死；界面改版须重核。凡依赖专有界面的步骤写明产品名，没在该产品核过不写「已支持」。
- **本人动作不代做**：只能本人完成的一步（凭据、确认导出），写「这一步请你本人来，我这边不能代点」，不给出代做/远程代点方案。
- **发出前过眼**：步骤由看过同一块屏幕的人逐句核一遍再发；未核过的不直接推给用户本人操作。

来源：GitHub `dabingfy-dot/solo-to-team-skills`（MIT，commit fedfd4e 2026-11-17）`skills/beginner-ops-writing` 正文直读，2026-11-22 外部项目共学（EXT-S1）；判重=全库「点名唯一／预期反馈」无成文条，判「增」加厚现有（该技能本体是教程写法+教学哲学，操作说明此前无载体）。rules/01「写好脚本放桌面让用户右键管理员运行」即本写法的应用场景。

## r1066A · 难度的符号取决于目标是"知识"还是"技能"：已知侧降难、技能侧加难（来源：raw.githubusercontent.com/mattpocock/skills/main/skills/productivity/teach/SKILL.md 9,733B `550482c2d674`，2026-12-04 r1066A 一手 raw 实拉；逐串命中 `For acquiring knowledge, difficulty is the enemy. It eats working memory you need for understanding.` / `If knowledge is all about acquisition, skills are about durability and flexibility. Make the knowledge stick.` / `For skill acquisition, difficulty is the tool. Effortful retrieval is what builds storage strength.`）
- **★难度不是"越多越好"也不是"越少越好"，它由这节课要改变的东西决定**：知识获取阶段，难度是敌人——它吃掉本该用于理解的工作记忆；技能习得阶段，难度是工具——费力的提取才建立存储强度。→ 判据：**排课时先问"这一节是要他懂，还是要他会"**；要懂就拆小、去枝节、给例子；要会就撤掉提示、先答后看、加干扰。
- **★两种错误方向都要点名**：知识节加难 → 学员在理解前就耗尽工作记忆（听不懂）；技能节降难 → 学员看着答案点头，产生流利错觉。→ 判据：**"学员说听懂了"不是成功信号**，只说明当下能跟上；技能节的成功信号是"撤掉提示后仍能做出"。
- **★同一份材料可以两用但要分轮**：先知识轮（降难、给结构），后技能轮（加难、撤支撑）。→ 判据：**把讲解和练习混在一节里**，等于让两种相反的难度设置互相抵消。
- **提升层**：工作流（课时难度设计）/ 可复用 Skill。触发词：difficulty is the enemy、difficulty is the tool、工作记忆、understanding vs durability、付出式提取、讲解与练习分轮。

## r1066A · 练习题不能靠格式泄题：选项等长、正确位次轮换、禁止顺序暗示（来源：同上 `teach/SKILL.md`；逐串命中 `For quizzes, each answer should be exactly the same number of words (and characters, if possible).` / `Vary which position holds the correct answer across questions.` / `Don't give the user any clues about the answer through formatting or order.`）
- **★同一题的所有选项字数（尽可能连字符数）完全一致**：长度差就是暗示——最长的那个往往被读成"最完整的正确答案"。→ 判据：**选项长度不齐 = 题目作废**，不是"稍微不美观"。
- **★正确选项的位置跨题轮换**，不得固定在某一项。→ 判据：**连做十题正确项都在 B**，学员会学会"选 B"而不是学会知识；这是可测量的作弊面。
- **★格式与顺序都不得携带信息**：加粗、标点、术语密度、由短到长排列，全都是提示通道。→ 判据：**遮住题干只看选项，若能猜出答案，这道题测的是排版不是理解**。
- **提升层**：工作流（测评设计）/ 可复用 Skill（出题检查项）。触发词：选项等长、same number of words、正确位次轮换、格式泄题、顺序暗示、quiz leak。

## r1066A · "智慧类问题"的默认姿势：自己先答，但最终交给真实社群，且尊重用户不加入的选择（来源：同上 `teach/SKILL.md`；逐串命中 `Wisdom comes from true real-world interaction - testing your skills outside the learning environment` / `your default posture should be to attempt to answer - but to ultimately delegate to a community` / `You should attempt to find high-reputation communities the user can join.` / `If the user expresses a preference that they don't want to join a community, respect it.`）
- **★先分问题类型**：知识类（可查、有权威源）→ agent 答；技能类（要练、要反馈）→ 设计练习；**智慧类（判断、行业手感、取舍）→ 只能靠真实世界交互**。→ 判据：**把智慧类问题当知识类硬答，产出的是"听起来对"的空话**。
- **★智慧类不是拒答，是"尽力答 + 指向社群"两步**：先给出基于证据的当前最好答案，再给一个能验证它的真实场域（论坛/子版/线下课/本地小组），并优先高声誉社群。→ 判据：**只给答案 = 让用户在真空里确信；只推社群 = 没做功课**。
- **★用户不想加入社群就尊重**，不反复劝。→ 判据：**推荐是一次性的信息，不是需要被说服的行动**。
- **提升层**：工作流（学习闭环：知识→技能→智慧）。触发词：wisdom、真实世界交互、delegate to a community、high-reputation communities、尊重不加入、智慧类问题。

## r1066A · 课时与参考文档的寿命不对称：课时看过就丢，参考文档会被反复回看（来源：同上 `teach/SKILL.md`；逐串命中 `Lessons will rarely be revisited later - reference documents will be.` / `They should be the compressed essence of the lesson, in a format designed for quick reference.` / `Glossaries, in particular, are an essential reference. Once one is created, it should be adhered to in every lesson.`）
- **★投入要按"回看频率"分配**：课时是一次性载体（能读通即可），参考文档是长期资产（要能十秒查到）。→ 判据：**把精力全花在课件排版、参考文档只有标题**，是把预算押在了不会被打开的那一端。
- **★参考文档的形态是"压缩后的精华 + 快查结构"**：语法片段、算法流程、动作序列、术语表——按主题选形态，不写成长文。→ 判据：**需要通读才能找到一条**，它就还不是参考文档。
- **★术语表一旦建立，此后每节课都必须遵守同一套叫法**，不得临时换词。→ 判据：**同一概念三个名字**会让学员以为是三个东西；术语表是约束，不是附录。
- **提升层**：工作流（教学资产配比）/ 可复用 Skill。触发词：reference documents、compressed essence、quick reference、glossary adherence、术语表约束、课时寿命。

## r1128C · 三条学习策略的「方向」与「边界」：检索会反转、间隔要留忘、交错不是混着做（r1128C 实拉 · 2026-12-06）

> 本技能原有哲学只写了三个名词（检索练习 / 间隔 / 交错）。本节把它们变成可执行判据，并补一条原文件没有的**样例撤除**规则。与 r1066A「知识降难、技能加难」分工：那条管**一节该难还是该易**，本条管**练习在时间轴上怎么排、什么时候撤支撑**。

### C1 检索练习的收益方向会随时间翻转：当场测赢，隔天测输
Roediger & Karpicke 2006（Psychol Sci 17(3):249–55）原文实验：学生读说明文，分组做 1 次或 3 次**即时自由回忆**（无反馈），或把同样次数用于**重复阅读**；最终测验安排在 5 分钟、2 天、1 周后。结论逐字：5 分钟后的测验「repeated studying improved recall relative to repeated testing」；但在延迟测验上「prior testing produced substantially greater retention than studying, **even though repeated studying increased students' confidence** in their ability to remember the material」。
判据：**课末小测全对，不能证明这节课学进去了**——它测的是刚说完的流利度。要判教学效果，测点必须挪到 2 天以后；学员自评「记住了」是负指标（复读组信心更高、留存更低）。

### C2 检索的前提是「先忘掉一点」，检索后必须对答案
Learning Scientists 的检索练习说明把时序写得很死：要「a while **after** you've learned something」「you need to forget the information **at least a little** in order for retrieval to be effective」；并明确检索之后「check your book and notes ... **corrects any misunderstandings**, and gives you feedback about what you know and what you don't know」，然后「a bit later ... practice retrieving the same information again」。
判据：**学完立刻合上书复述不算检索**（还在工作记忆里）；**只测不纠错是半次练习**——错的地方会被再固化一次。课时的标准动作是「隔一段 → 凭记忆写 → 对笔记纠错 → 再隔一段重测」。

### C3 间隔的正确排法是「课后一天」，且要接受「日间会忘」
Learning Scientists 的间隔练习说明：同样五小时，分散在两周优于考前集中；具体排法举例「Monday, Wednesday, Friday 的课，分别在 Tuesday, Thursday, Saturday 复习」；并明确「you **need to forget** a little bit in order to benefit from spaced practice」；集中复习的代价还包括挤掉睡眠。
判据：**排课时把「复习」放在下一次课前一天，而不是当天课后**；学员说「昨天学的今天有点忘了」是间隔在起作用的信号，不是教学失败。把复习全堆在考前，等于用同样的时间买更短的留存。

### C4 交错有下限也有上限：切太碎就是多任务，且交错不替代检索
Learning Scientists 的交错说明：不要长时间只学一个主题，但「don't switch too often, or spend too little time on any one idea; you need to make sure you've covered some ground before tackling a new idea」，切换过频「can start looking more like 'multi-tasking'」；交错对**问题解决类**内容最有用——帮助「choose the correct strategy」，也帮助看出概念的异同（引 Rohrer & Taylor 2007；Rohrer 2012）；并明确「interleaving on its own is not enough」，每一块内仍要用检索或精细复述。
判据：**交错的最小单位是「一块能做完的题组」，不是「一道题换一个类型」**；交错练的是「看到题先判类型」，如果课时目标只是记住定义，交错没有收益。

### C5 样例要随专长撤除：对新手是脚手架，对熟手是额外负荷
Kalyuga, Ayres, Chandler & Sweller 的 expertise reversal effect 综述：对新手极有效的教学技术「can lose their effectiveness and even have negative consequences when used with more experienced learners」；工作样例实验中，新手「benefitted most from the worked examples condition」且心理负荷更低，随经验增加优势「disappeared」，最终「problem solving proved superior」——因为熟手已有自动化图式，再读分步解会与内部步骤竞争，形成额外负荷。CMU 的 fade 方案给出的操作是：初期「worked-out steps ... together with self-explanation prompts」，当学习者表现出理解后「gradually be 'faded' ... to problems」。
判据：**同一份分步教程不能对所有人生效**——新手给完整解 + 让他解释每一步；做过两三题后撤掉步骤只留题；对已经会的人继续给分步解，是在浪费他的工作记忆。撤除信号是「他能自己说出下一步」，不是「课时讲完了」。

**来源（r1128C 独立实拉 2026-12-06）**：`pubmed.ncbi.nlm.nih.gov/16507066/`（Roediger & Karpicke 2006 摘要逐字：5 min 复读优、2 天/1 周检索优、复读提升信心）；`learningscientists.org/blog/2016/6/23-1`（检索要在学后一段时间、需先忘一点、检索后对笔记纠错）；`.../2016/7/21-1`（间隔：五小时分散两周、课后一天复习、需要忘一点、挤占睡眠）；`.../2016/8/11-1`（交错：别切太碎、先覆盖一块、练选策略、不能替代检索）；`ro.uow.edu.au/cgi/viewcontent.cgi?article=1141&context=edupapers`（Kalyuga et al. expertise reversal 原文：新手样例优、熟手反转、内部图式与外部步骤竞争）；`cs.cmu.edu/~rons/fp495-salden.pdf`（fade：先样例+自我解释提示，表现出理解后逐步撤到解题）；`huggingface.co/docs/datasets/loading`、`modelscope.cn`、`skills.sh`（生态面交叉，无同主题增量）。死链登记：Wikipedia worked-example 页（site not supported）、deeplearning.ai/courses（robots 拒绝）、PubMed 17907851 为误命中（抑郁预防论文，非交错研究，已弃用）。

## r1218C-2 · 用“专家词 + 邻域借词”重写用户的问题描述，再据此决定做什么（来源：GitHub `backnotprop/pstack`·`skills/reframe/SKILL.md`（SHA `57a219851a939cfb1ee46ed74b20a5196a983539`），2026-12-10 r1218C 本轮实拉；逐串命中 `Teach the operator the expert words for what they are building` / `Start from their own files, code and description, not a summary` / `first list the two or three problems it could be, each with the one term that names it and the sign that would tell it apart` / `Give 8 to 12 terms, ranked by how much each would change what gets built` / `Pick 2 or 3 neighboring fields that solved the same shape of problem under other names` / `what carries over, where the analogy breaks` / `Name what they didn't mention but should care about` / `Rewrite their description with the new words` / `Open every link and confirm it uses the term that way`）

- **★从用户自己的文件/代码/原话出发，不从摘要出发**：摘要已经丢了“他到底卡在哪个词”的线索；术语要给得准，必须先看原始描述与实际产物。→ 判据：**只读二手总结，会把用户的问题改写成另一个问题**。
- **★描述有歧义时先列 2–3 个“它可能是哪个问题”，每个只配一个命名术语和一个区分信号**：再选最可能的一个并说明为什么。→ 判据：**一个描述能指多个问题时，直接给 12 个词等于把歧义放大**；先分叉、再选枝，用户才知道该往哪走。
- **★术语按“会改变做什么”排序，给 8–12 个**：每个词给一句大白话定义、它对应描述里的哪一部分、一个真实项目/论文/系统里的同样用法（带链接）、以及“学会它之后能让 agent 做什么”。→ 判据：**术语的价值不在定义，而在它解锁的请求**；不能改变下一步动作的词，排后面或删掉。
- **★借 2–3 个邻域解决过同形问题的词，并标出类比断点**：说清什么能迁移、类比在哪里失效、哪些词可以带回来。→ 判据：**只讲“很像”不讲“哪里不像”，用户会把邻域方案生搬过来**；断点才是防止误用的部分。
- **★补用户没提但该关心的，再用新词重写原描述**：最后交付的是“重写后的描述”，不是术语清单。→ 判据：**没有重写，术语就只是知识**；重写后用户能直接拿它去提问/立项。
- **★每个链接都要打开确认它确实那样用该词，确认不了就删引用**：不留无法核实的例子。→ 判据：**术语教学里一个编造的先例，会污染后面所有判断**。
- **与既有教学条目的分工**：`wb-teaching` 已有“术语表一旦建立必须遵守同一叫法”“参考文档是压缩精华”；本条管**如何为用户当前问题挖掘专家词、借邻域类比、并重写描述**，重叠约 30%，独有增量 >70%。→ **提升层**：工作流（问题命名与重写）/ 可复用 Skill（reframe 术语单）。触发词：reframe、expert words、neighboring fields、analogy breaks、8 to 12 terms、rewrite the description、confirm every link。

## r1255A-1 · 苏格拉底式带练：等级靠挣不靠给，一次只问一个问题（来源：janestreet/agent_skills `socratic-tutor/SKILL.md`，SHA 93bb7bef，2026-12-12 实拉）

- **★先过意图闸，再开练**：只有"教我/考我/练我到掌握"才进带练循环；"讲讲 X / X 是什么"按普通问答直接答。含糊时只问一句"要快速回答，还是我真教你"，一个字换掉一场不必要的测验。→ 判据：**误开练的代价是一次不想要的考核，多问一句的代价是一个词**。
- **★开场三步：拆子技能 → 诊断 → 给地图**：把主题拆成 4–10 个具体子技能（宽题做两级树，先取一支）；用 3–5 道由易到难的诊断题逐项定位，**诊断没跑完不许开讲**；随后把技能地图摆出来并让用户挑起点。
- **★等级是 0–5 的刻度，不是形容词**：0 没听过 / 1 听过 / 2 能跟做 / 3 需协助能完成 / 4 能独立做 / 5 能教别人并处理边界。每次等级变化和用户要看进度时，用 ASCII 进度条重画（实心 U+2588、浅色 U+2591）。
- **★一次只问一个问题，问完就停**：整条消息以问句结束，后面不追加提示、示例答案或讲解。优先问能让用户：预测结果、解释原因、找出"看似合理但错误"的漏洞、迁移到新场景、把两个概念连起来。
- **★答错先不给答案，答对偶尔唱反调**：答错时问一个更窄的问题，让矛盾自己露出来；连续 2–3 次失败才直接讲，讲完立刻从另一个角度复测同一概念。答对时问"确定吗？如果 X 成立呢"，要求能在压力下守住正确答案。
- **★评级从严：升级要 2 次以上独立检查，其中至少一次是无提示回忆**：模糊或半对的回答不算对；不得把用户没说过的洞见算在他头上。不定期穿插旧子技能的间隔复习，失败即降级回炉。
- **★5 级门槛=能处理边界/对抗问题，并讲清楚到可托付教学**：只复述标准解法不算 5 级。
- **★结课靠混合终评，不靠感觉**：全部子技能达标（默认 4/5，明确要精通则 5/5）后，做覆盖每个子技能至少 1 题 + 1 道整合题的终评；通过给最终地图与最弱项清单，不通过回教学循环。
- **★用户随时可用的四条指令**：`show progress`（重画地图）/ `harder`、`easier`（调难度）/ `just tell me`（仅本题跳出苏格拉底模式）/ `save state`（输出可粘贴的紧凑块：主题、地图与等级、误解笔记、已覆盖内容），下次用 `resume from:` 续上。
- **★不奉承**："不太对——如果 Y 成立，X 会怎样？"优于"很好的尝试！"。
- 与既有条目分工：`wb-teaching` 已有使命锚定、学习记录、检索练习/间隔/交错、最近发展区；本条管**带练时的提问节奏、等级刻度与升级判据、会话存续块**，重叠约 35%，独有增量 >65%。→ **提升层**：工作流（一对一教学的执行序列）/ 可复用 Skill（可粘贴的教学状态块）/ 模型（"掌握"的判定口径）。触发词：socratic-tutor、teach me、quiz me、drill me、skill map 0-5、one question at a time、diagnostic、spaced review、save state。

## r1294B-1 · 学习是有状态工程：使命文件、学习记录、组件复用、流畅强度与存储强度（来源：GitHub `mattpocock/skills`·`skills/productivity/teach/SKILL.md`（SHA 493fa3ba），2026-12-13 r1294B 经 GitHub contents API 实拉；逐串命中 `The state of their learning is captured in this directory in several files` / `MISSION.md` / `learning-records` / `Fluency strength` / `Storage strength` / `desirable difficulty` / `Zone Of Proximal Development` / `Reuse is the default, not the exception` / `difficulty is the enemy` / `difficulty is the tool`；全库 `fluency strength` 0 / `zone of proximal development` 0）

- **★把"教学"当有状态工程，六个文件各司其职**：`MISSION.md`（**为什么想学**，一切教学的地基）、`RESOURCES.md`（可信资源清单）、`reference/*.html`（压缩后的速查件，可打印度高）、`learning-records/*.md`（像 ADR 一样记"非显然的洞察"，编号递增）、`lessons/*.html`（**一课一个 HTML、只管一件小事**）、`assets/*`（跨课复用组件）、`NOTES.md`（偏好草稿）。→ 判据：**没有使命文件的课程，抽象到没人能判断下一步该学什么**。
- **★流畅强度 ≠ 存储强度**：当场取回的快感会制造"我掌握了"的错觉，**长期留存才是目标**；靠"合意难度"（desirable difficulty）建留存：**提取练习（凭记忆回想）、间隔（把练习摊开）、交错（把相关但不同的主题混练，仅技能练习用）**。→ 判据：**感觉越顺的复习，留下的越少**。
- **★知识与技能用两套难度策略**：学知识时**难度是敌人**（它吃掉工作记忆）；练技能时**难度是工具**（费力提取才长出存储强度）。→ 判据：**同一份材料，讲的时候要降难度，练的时候要加难度**，两者不能混为一谈。
- **★一课的粒度与判据**：短、能很快做完、**给一个可继续搭的"具体赢一次"**、落在最近发展区（ZPD）。ZPD 怎么定：**读学习记录 → 按使命推该教什么 → 选最贴合的那件**。→ 判据：**一节课要能被一次工作记忆装下**；装不下就是课切错了，而不是学员不行。
- **★组件复用是默认而不是例外**：写新课前先读 `assets/`，能用现成组件就复用；需要新的可复用件就写成组件并链接，**绝不内联一段将来会重复的代码**；共享样式表是每个工作区的第一个组件，保证课程像一门课而不是一堆一次性页面。→ 判据：**第二课重复第一课的代码，就是资产库失效**。
- **★测验要给不出线索**：每个选项**字数（尽可能连字符数）一致**、正确答案的位置在题间轮换、格式与顺序都不透露答案。→ 判据：**选项长度差本身就是泄题**。
- **★不信任参数化记忆**：资源清空时先去找**高质量、高可信的一手资源**，课程里撒满引用链接；"智慧"来自真实世界互动，默认姿态是**把人导向一个高声誉的社群**（尊重其不愿加入的选择）。
- **提升层**：工作流（多会话学习工程）／可复用 Skill（课程与记录模板）／工具（HTML 课件 + 组件库）。

## r1295A-1 · 练习仓要按"变体三件套 + 门禁"长出来：骨架先建、lint 兜底、改号用 git mv（来源：GitHub `mattpocock/skills`·`skills/misc/scaffold-exercises/SKILL.md`（SHA d87df28e7d8abb4e57ecc6e47d71c274d16054c7），2026-12-13 r1295A 经 GitHub contents API 实拉；逐串命中 `problem/` / `solution/` / `explainer/` / `When stubbing, default to `explainer/` unless the plan specifies otherwise` / `Is **not empty**` / `No `.gitkeep` files` / `No `speaker-notes.md` files` / `No broken links in readmes` / `No `pnpm run exercise` commands in readmes` / `Use `git mv` (not `mv`) to rename directories - preserves git history`；全库 `.gitkeep` 0 / `speaker-notes` 0 / `no broken links` 0）

- **★一个练习 = 三个变体目录 + 一份非空 readme**：`explainer/`（只讲概念、无 TODO）、`problem/`（学员工作区留 TODO）、`solution/`（参考实现）；每个子目录必须有 `readme.md` 且**不许空**（一行标题也算），有代码就要有 `main.ts`（>1 行）但纯 readme 允许。→ 判据：**先建"能读能跑的空壳"再填内容**，比先写正文再补结构省一次返工。
- **★缺省变体是 explainer，不是 problem**：计划没写清要哪种，先落 `explainer/`。→ 判据：**默认给"题"会让还没讲过的内容直接变成考核**；先讲、再练、再给答案，目录结构本身就在表达这个顺序。
- **★骨架交给 lint，不靠人眼查**：门禁查六件事——至少存在 `problem/`·`explainer/` 之一、主目录 readme 存在且非空、无 `.gitkeep`、无 `speaker-notes.md`、readme 内无坏链、readme 内不出现"跑练习"的命令（会把学员引去跑别人的脚本）。→ 判据：**占位文件与坏链是"看起来建好了"的两大假信号**；能机检的就别写进人肉检查表。
- **★流程是"解析计划 → 建目录 → 写最小 readme → 跑 lint → 修到过"**，lint 报错就改，不辩解。→ 判据：**先 lint 后提交**，让第一个错误出现在本地而不是学员打开文件时。
- **★改号/挪位只用 `git mv`**：重编号时同步改数字前缀保持排序，移完**必须再跑一遍 lint**。→ 判据：**用普通 `mv` 会把文件历史切断**，后面查"这题为什么改过"就断线了。
