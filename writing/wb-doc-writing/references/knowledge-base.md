
> **[kb-split-v2] 2026-12-26 两层索引改造**：原有 129 节 / 221117 B 正文已**逐字外置**到 `kb/` 下 4 个分片（单片 ≤60000 B，节不被切断），本文件只保留原始说明 + 分片索引。查法：先在本表定位片号 → `Grep` 该片 → 读 1 节。原文字未改、只换路径。

## 分片索引

| 片 | 文件 | 节数 | 字节 | 首节 | 末节 |
|---:|---|---:|---:|---|---|
| 1 | `kb/001.md` | 45 | 59,351 | r690B 下沉：证据匹配主张类型——数字、缺席、改名与示例的四类硬约束 | r938C · 四点增量：**协作写文档走三段（上下文收集 → 逐节精修 → 读者测试）、每 |
| 2 | `kb/002.md` | 27 | 59,630 | r1067B · 变更说明/PR 正文三段式：最小视图、证据分级、合并风险（来源：raw.g | r1363A-3 · 脚注编号是「文档级属性 + 节级覆盖」两级，重启粒度只有连续/每节/每 |
| 3 | `kb/003.md` | 31 | 58,734 | r1364A-1 · 表格的“列”由 `tblGrid` 定义，合并只是格子的外观（来源：M | r1373B-3 · `bookFoldPrintingSheets` 定“每个书帖页数”， |
| 4 | `kb/004.md` | 26 | 43,631 | r1373B-1 · `consecutiveHyphenLimit` 的 `val=0`  | r1551C-2 · 长文别一次成稿：先搭全节占位骨架，再逐节"编号选项→按号取舍→最小改动 |

## 四、评审报告格式
- **判决写在第一行**，发现按最严重优先排序。
- **严重度词汇必须在使用它的报告里定义**：
  - **BLOCKER**：不能继续（硬规则违反；**任何所引来源不支持、或追溯不到任何来源的主张**）
  - **WARNING**：很可能返工（禁用构造、结构性缺陷：问句标题 / 结论被埋 / 段落可任意重排；主张只有松散支撑）
  - **OBS**：歧义、缺抛光、细心作者大概率自己会抓到的
- **每条发现**：一句话说明缺陷 + 位置（`file:line` / 章节 / 任务 ID）+ **建议修法** + **置信度**。
- **命名空情况**：无发现就明确写 `FINDINGS: none`，不留空。
- **文档主张被代码反驳 → 是文档的缺陷**，报出来并附上冲突来源；顺手看到的不相关 bug 不算你的发现（另开）。
- **重审只列剩下的问题**（已修的不复述）。
- **认可写得好的部分**——不只是挑错。
- 评审**全文**，不看摘要；不用评审去重开已定的决定、扩范围、或把文档改成自己的口味。

## 五、设计文档（提案类）
**设计文档 = 一份可以讨论的提案**：结论先行，每个非平凡选择进 Why & What 框，成本紧挨收益，事实与提案可区分。

### 骨架
```
# 标题：这份文档做什么
**一句话钉住范围的小标题**
| Status | Draft / Request for comments |
| Owner | [团队或角色] |
| Scope | [明确写出，含"什么不在范围内"] |
| Related | [同目录兄弟文档链接] |
| Audience | [谁必须读] |
---
1. Summary            ← 结论立刻给出（不是缘由，不是方法）
2. 背景 / 分析了什么
3. 分析（按问题拆章）
n. 开放问题            ← 每条要有 owner：人名、角色，或显式"待 X 填"
n+1. 收益与成本        ← 两者都要；只有收益 = 推销稿
n+2. 残留风险与"不要做什么"  ← 当设计把工作交给别的团队时才写
---
*收尾行：哪部分事实、哪部分提案、哪里需要输入*
```

### 结构规则
- **章节编号**，引用写 `ch. 7.1`。
- **目标与**非目标**都写**：非目标段说明什么保持不变。
- **有歧义的术语先定义后使用**（先把"已响应""符合条件""过期"钉死再往下写）。
- **一个 grounding 段**钉住设计依赖的事实：事实/来源表 + 对着**具名 commit** 核对过的标记；把已验证事实与将要构建的东西分开。
- **事实只住一处**：链接过去，绝不重复——同仓库跨文档也不重复。
- **开放问题要有 owner**；**残留风险与"不要做什么"**收尾（当设计把工作交出去时）。
- **没有行数预算**，但因重复或强调产生的长度要砍；**超过约 800 行就拆分**，主文档链接到各分册。
- 附录用字母编号（Appendix A/B），放会埋掉正文的东西：配置样例、术语表、清单。

### Why & What 框（每个非平凡选择一个）
```markdown
> **Why & What - [四个词概括这个选择]**
>
> **What:** [选择本身，一句话，不加论证]
>
> **Why:** [理由。同时写明这个选择**不解决**什么]
>
> **Alternatives considered:**
> - *[替代方案]:* [它最强的论点，以及为何仍然落选]
>
> **Fallback:** [这个方案不成立时，什么还活着]
```
- **被驳回却不给最强论点的替代方案 = 稻草人。** 那条最强论点必须写出来。
- **承认"这个选择不解决什么"会让文档更可信。**
- **没人会争的选择不设框**——那是噪音。
- **文档别处从未出现的替代方案，不属于这个框**（读者根本不会考虑它）。偶尔一个可以理解，**连着好几个短的 = 这个框在凑数**。

### 语气
- 文档**保持提案身份**："我们提议""是否信服由你判断"，不是"这将成为工作方式"。它定方向，把细节选择留开。
- **点名代价**：收益章节要以下面这些收尾——什么变难了、谁必须改掉旧习惯、哪项自由消失了。
- 无最高级、无承诺式语言；要具体数字与可验证陈述。
- **预期结果可以是否定的，而且要写在前头**："预期结果是当前队列打败提议的重写，这也是有用的结果。"

### 完备性检查（交给评审者/执行者之前查五类含糊缺陷）
| # | 缺陷 | 判据 |
|---|---|---|
| 1 | **未解决的占位符** | 任何字面 TBD / TODO / "稍后补" / 明显不完整的句子（**带标记的 `[DRAFT - input wanted]` 块是刻意的；未标记的缺口才是缺陷**） |
| 2 | **缺验收标准** | 有要求，但没有具体、可独立验证的成功条件 |
| 3 | **未定义的引用** | 提到了某类型 / 端点 / 组件 / 表，但全文没有定义 |
| 4 | **无可验证产物** | 这个任务产不出评审者能检视的东西（无文件路径、无命令、无可观察行为） |
| 5 | **有 what 无 how** | 有结果、无实现方向（"妥善处理错误"而没定义什么叫妥善） |

> 第 1–3 项与 `wb-spec-driven` §三·十「执行前评审·完整性镜头」同源，那边管**动手前的 spec**；本节管**要给人看的文档**。**第 4、5 项是本技能补的增量**（那边没有）：任务必须产出可检视的东西，且"what"必须带可实现的"how"。
> 执行计划类文档额外按任务列：目标、确切文件、改动展示、带具体场景的测试、验证命令。**任何让人困惑的遗留物**（怪异的目录名、旧别名）要解释，不要留着让人猜。

## 六、记录决策：ADR 与决策日志
**两种格式按重量分**：有架构级后果的决定写完整 ADR；日常小决定的流水写决策日志条目。**两者都是 append-only**：已接受的决定不可变，新情况写新条目覆盖旧条目。

- **先记录再引用**：聊天不是持久来源。把带日期的实质内容写进台账 → 引用决策者原话（措辞重要时）→ 提交条目 → 然后才引用它。**记录最小的完整决定，不是转录。**
- **主动捕捉"正在溜走的未记录决定"**：出现"我们决定用 X 不用 Y""就这么定吧"、在 PR 评论或聊天里解决掉的权衡、**有人已经解释过第二遍的理由** → 提议记录下来。
- 不适用于"还在争论中的决定"（那是设计文档；它的 Why & What 框在决定被接受后就变成 ADR）。

### ADR（Nygard 格式，一决定一 ADR）
```markdown
# ADR-[编号]: [决定的短标题]
| Status | Proposed / Accepted / Superseded by ADR-XXX |
| Date   | YYYY-MM-DD |
| Deciders | [参与的人] |

## Context
[起作用的力：技术、组织、政治。要解决什么。陈述事实，不提前泄露决定。]

## Decision
[决定了什么。主动语态："我们在 tag 上发版"，不是"据说决定…"]

## Consequences
**Positive:** [什么变容易]
**Negative:** [什么变难，我们接受哪个权衡]
**Neutral:**  [什么变了但无所谓好坏]

## Alternatives considered
**[替代方案]** - For: [...] Against: [...] Why not chosen: [...]

## References
[证据、相关决定、度量]
```

- **Negative 是强制的，且不得为空。**
- **每个替代方案都要带"它最强的一条支持理由"**，没有它的驳回就是稻草人。
- **已接受 ADR 唯一允许的编辑，是 Status 行加上 "Superseded by ADR-XXX"。**
- **被提出但从未被回答的反对意见，要以全强度写进 Negative 后果，并指定具名 owner**：作者**永不**自己编造反驳，**永不**隐瞒 owner 已宣布的决定。（"owner 已决定，我们照办"也是一种记录，不要美化。）
- **写的时候还不知道的人名要标成"归档前补"**——归档记录承载的是真人。
- 当**书面规则与已上线现实已经分叉**，记录团队意图的是哪一个。
- 每份教义文档声明**它拥有什么、它留给别人什么**（scope guard，例："产品想法住 ROADMAP.md；本文件只放工程决定"）。

### 决策日志（轻量流）
```markdown
## YYYY-MM-DD
### [用祈使句陈述的决定]
[一段话：规则是什么。]
Why:
- [理由]
Instead of: [被否掉的选项] - [为何不选]
```
- **append-only**：写错的那条**新增一条带日期的条目去覆盖它，永不编辑**；**相对日期一律转成绝对日期**。
- **记录 why，不只 what。**
- **负面结果与未知要显式捕捉**："四个理论、四个被证伪，原因没找到"**是结果**；"检索无结果"**也是结果**。

## 七、交付前清单（压缩版）
- [ ] **与同目录既有文档匹配**，且已加进 `README.md` 索引（若有）
- [ ] **结论先行**（文档、章、段三层都是）
- [ ] **标题命名内容**：不用问句形式、不用"What X 意味着"、标题不在它的第一句里重复
- [ ] **术语一致**、首次使用处定义；一个概念一个词
- [ ] **每个带数字的主张都能追到文档里点名的来源**
- [ ] **引用逐条跟着点开验证**：章号、相对链接、文件名确实存在（"看过"不算，**点开过**才算）
- [ ] **事实与提案可区分**；估算有标签；未知显式写成未知
- [ ] **提出或决定之处**：每个非平凡选择都有理由、有严肃替代方案，且**成本在内不只收益**
- [ ] **去名测试**（开头与摘要）：删掉产品名，陌生人仍能看出这份文档在讲什么
- [ ] **冷读、整读**：对从没看过这场对话或这些反馈轮次的人读得通；全文一个声音，无拼接缝，**没有哪句话在解释"这份文档为什么要这么写"**
- [ ] 改写稿：**没有增加或丢失任何事实、数字、日期、来源**

## 与相邻技能的分工（防抢触发）
| 场景 | 走谁 |
|---|---|
| **写给人看的文档 / 评审别人的文档 / 改动文字** | **本技能** |
| 动手前的规约、验收标准、执行计划、跨会话交接 | `wb-spec-driven` |
| 交互式教学、课程式讲解、学习路径 | `wb-teaching` |
| 生成物（代码/报告/脚本）的正确性验证 | `wb-artifact-verification` |
| 输出侧的废话压缩（不涉及文档质量判定） | `wb-max-token-saver` |

## 反模式
- 说不出改的是哪个具名缺陷就动手改 → 违反 §一
- 为了句子好读悄悄补了一个事实 → 违反 §一（增和删都算错）
- 事实查不到来源 → 删掉或编一个 → 违反 §二（正确做法是 `[source wanted]`）
- 看到破折号 / "不仅仅是"就判 AI 味 → 违反 §三（要同段落多迹象同现）
- 替代方案只写"被否了"不给最强论点 → 违反 §五（稻草人）
- ADR 的 Negative 写"无" → 违反 §六
- 接受了 ADR 又去改正文 → 违反 §六（只许改 Status 行）
- 决策日志改错条目而不是新增覆盖条 → 违反 §六
- 引用链接没点开就写"已验证" → 违反 §七

> 学习轮/来源条目共 43 节，原文已整段下沉 `references/knowledge-base.md`（按 `rXXXX` 或关键词检索）；正文只保留常驻操作手册。

## r1364A-1 · 表格的“列”由 `tblGrid` 定义，合并只是格子的外观（来源：Microsoft Learn《TableGrid 类》《GridSpan 类》《TableWidth 类》（引 ISO/IEC 29500-1 §17.4.49 / §17.4.16 / §17.4.60），2026-12-16 r1364A 实拉；逐串命中 `a definition of the set of grid columns which define all of the shared vertical edges of the table, as well as default widths for each of these grid columns` / `the number of grid columns in the parent table's table grid which shall be spanned by the current cell` / `All widths in a table are considered preferred because` / `calculated relative to the text extents of the page (page width excluding margins)`；全库 `tblGrid` 仅 1 处旁证（tblLayout=fixed 段）、`gridSpan` 0）
> 本节（tblGrid/gridSpan/tblW 三点 + 提升层）已零删减下沉 `references/knowledge-base.md` §r1364A-1，需要时按标题检索。

## r1370A-1 · 页面尺寸 `pgSz`：A4 在规范里是 11907×16839，不是你以为的 11906×16838（来源：Microsoft Learn《PageSize 类（pgSz）》，2026-12-16 r1370A 实拉；逐串命中 `properties (size and orientation) for all pages in the current section` / `must be 11907 twentieths of a point wide (11907 twentieths of a point = 8.269") and 16839 twentieths of a point high` / `Parent Elements sectPr`；全库 `pgSz` 1 仅 r1365A 留痕作背景）
- 正文见 `references/knowledge-base.md` §r1370A-1（要点在该节）。触发词：pgSz、页面尺寸、A4、11907、横向页、orient。

## r1370A-2 · 页边距六个值：`header`/`footer` 是“页眉到纸边”的距离，不是页边距的一员（来源：Microsoft Learn《PageMargin 类（pgMar）》，2026-12-16 r1370A 实拉；逐串命中 `page margins for all pages in this section` / `<w:pgMar w:header="720" w:bottom="1440" w:top="1440" w:right="1440" w:left="1440"/>` / `page margins of 1,440 twentieths of a point (one inch) on all sides` / `Spacing to Top of Header` / `Page Gutter Spacing`；全库 `pgMar` 0）
- 正文见 `references/knowledge-base.md` §r1370A-2（要点在该节）。触发词：pgMar、页边距、header 720、装订线、gutter。

## r1370A-3 · 行首标点两个开关默认相反：`kinsoku` 默认开、`topLinePunct` 默认关（来源：Microsoft Learn《kinsoku》《topLinePunct》，2026-12-16 r1370A 实拉；逐串命中 `determine which characters can begin and end each line` / `If this setting is never specified in the style hierarchy, then this property shall be applied` / `except the first and last character in the paragraph` / `then punctuation shall not be compressed in this paragraph, even when it appears at the start of a line`；全库 `kinsoku` 2 为 r1128B“默认生效”，本轮只并入增量；`topLinePunct` 0）
- 正文见 `references/knowledge-base.md` §r1370A-3（段首段末豁免、两开关默认相反、四套禁则表三点）。触发词：kinsoku、禁则、避头尾、topLinePunct、行首标点。

## r1370A-4 · 网格是节级的，但“吃不吃网格”是段落级的：`snapToGrid w:val="off"`（来源：Microsoft Learn《SnapToGrid 类（snapToGrid）》，2026-12-16 r1370A 实拉；逐串命中 `whether the current paragraph should use the document grid lines per page settings` / `then the paragraph shall use the document grid to lay out text when a document grid is defined` / `additional line pitch of 45.6 points must be added to each line` / `Use Document Grid Settings for Inter-Character Spacing`；全库 `snapToGrid` 0、`linePitch` 2 为 r1128B 节级语境）
- 正文见 `references/knowledge-base.md` §r1370A-4（要点在该节）。触发词：snapToGrid、文档网格、每页行数、行距异常。

## r1373B-1 · `consecutiveHyphenLimit` 的 `val=0` 是“不限”，不是“禁止断字”；它只在开自动断字时才有意义（来源：Microsoft Learn《ConsecutiveHyphenLimit 类（w:consecutiveHyphenLimit）》wordprocessing.consecutivehyphenlimit 134,085B，2026-12-16 r1373B 实拉；逐串命中 `maximum number of consecutive lines of text that can end with a hyphen` / `Once this limit has been reached, the following line shall not be hyphenated regardless of whether or not it meets the criteria needed for hyphenation` / `shall have no limit on the number of consecutive lines of text that can end with a hyphen` / `<w:consecutiveHyphenLimit w:val="2" />` / `Parent Elements settings`；全库 `consecutiveHyphenLimit` 0）
- 正文见 `references/knowledge-base.md` §r1373B-1（0 的语义反转、连续断字上限、父元素与量纲四点）。触发词：consecutiveHyphenLimit、断字上限。
