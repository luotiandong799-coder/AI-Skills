# wb-teaching 知识库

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
