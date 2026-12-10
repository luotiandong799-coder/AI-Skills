# wb-teaching 知识库

## r1218C-2 · 用“专家词 + 邻域借词”重写用户的问题描述，再据此决定做什么（来源：GitHub `backnotprop/pstack`·`skills/reframe/SKILL.md`（SHA `57a219851a939cfb1ee46ed74b20a5196a983539`），2026-12-10 r1218C 本轮实拉；逐串命中 `Teach the operator the expert words for what they are building` / `Start from their own files, code and description, not a summary` / `first list the two or three problems it could be, each with the one term that names it and the sign that would tell it apart` / `Give 8 to 12 terms, ranked by how much each would change what gets built` / `Pick 2 or 3 neighboring fields that solved the same shape of problem under other names` / `what carries over, where the analogy breaks` / `Name what they didn't mention but should care about` / `Rewrite their description with the new words` / `Open every link and confirm it uses the term that way`）

- **★从用户自己的文件/代码/原话出发，不从摘要出发**：摘要已经丢了“他到底卡在哪个词”的线索；术语要给得准，必须先看原始描述与实际产物。→ 判据：**只读二手总结，会把用户的问题改写成另一个问题**。
- **★描述有歧义时先列 2–3 个“它可能是哪个问题”，每个只配一个命名术语和一个区分信号**：再选最可能的一个并说明为什么。→ 判据：**一个描述能指多个问题时，直接给 12 个词等于把歧义放大**；先分叉、再选枝，用户才知道该往哪走。
- **★术语按“会改变做什么”排序，给 8–12 个**：每个词给一句大白话定义、它对应描述里的哪一部分、一个真实项目/论文/系统里的同样用法（带链接）、以及“学会它之后能让 agent 做什么”。→ 判据：**术语的价值不在定义，而在它解锁的请求**；不能改变下一步动作的词，排后面或删掉。
- **★借 2–3 个邻域解决过同形问题的词，并标出类比断点**：说清什么能迁移、类比在哪里失效、哪些词可以带回来。→ 判据：**只讲“很像”不讲“哪里不像”，用户会把邻域方案生搬过来**；断点才是防止误用的部分。
- **★补用户没提但该关心的，再用新词重写原描述**：最后交付的是“重写后的描述”，不是术语清单。→ 判据：**没有重写，术语就只是知识**；重写后用户能直接拿它去提问/立项。
- **★每个链接都要打开确认它确实那样用该词，确认不了就删引用**：不留无法核实的例子。→ 判据：**术语教学里一个编造的先例，会污染后面所有判断**。
- **与既有教学条目的分工**：`wb-teaching` 已有“术语表一旦建立必须遵守同一叫法”“参考文档是压缩精华”；本条管**如何为用户当前问题挖掘专家词、借邻域类比、并重写描述**，重叠约 30%，独有增量 >70%。→ **提升层**：工作流（问题命名与重写）/ 可复用 Skill（reframe 术语单）。触发词：reframe、expert words、neighboring fields、analogy breaks、8 to 12 terms、rewrite the description、confirm every link。
