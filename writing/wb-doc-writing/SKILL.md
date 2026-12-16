---
name: wb-doc-writing
description: >-
  技术文档写作与评审（写给人看的文档：设计文档 / RFC / 提案 / 迁移方案 / ADR 决策记录 / 决策日志 / 评审报告）。当用户要求"写设计文档""写方案/RFC""写 ADR""记录一下为什么这么决定""评审这份文档""帮我改/润色这段技术文字""这份文档交付前过一遍""找找文档里的问题"时应用。核心方法论：编辑即诊断（每次编辑必须点名它修的具名缺陷，最小编辑胜出；无缺陷就改写自然或已批准的语言，本身就是缺陷）；缺口标记法（事实无来源写 [source wanted]、主张缺失写 [input wanted]、未完成段写 [DRAFT - input wanted]，删除留洞优于编造）；控制三问（改写后问"哪句还像语言模型 / 增删了事实吗 / 是否以新修辞形式重建了被删模式"，增和删都算错）；不受理清单（禁用构造清单本身不证明任何东西，同一段落多个迹象同时出现才标记）；Why & What 决策框（替代方案必须带最强论点，否则是稻草人）；设计文档完备性五缺陷；ADR 的 Negative 强制非空 + 接受后不可编辑 + append-only 决策日志；评审报告的判决先行与命名空情况；交付前去名测试与冷读整读。触发词：设计文档、RFC、提案、ADR、决策记录、决策日志、superseded、评审文档、文档评审、改文档、润色、技术写作、语言模型味、AI 味、去名测试、source wanted、input wanted、稻草人、Why & What、Negative 不得为空。不适用：做事前的规约与验收标准（走 wb-spec-driven）；交互式教学课程（走 wb-teaching）；生成物的正确性验证（走 wb-artifact-verification）。、复制断言要重新取证、假移植比遗漏更糟、镜像结构可以镜像结论不行、逐字搬移、保住块形态、表格折成散文是编辑、真重复要上报
version: 1.53.0
agent_created: true
module: KI
modules: KI,TI
---

# wb-doc-writing（技术文档写作与评审）

来源：GitHub `riekelt/technical-writer`（同作者另有 `principal-engineer` / `multi-agent-review`，均已在前轮落地）——其 9 个技能里取 4 个方法论点：`technical-writing` 核心纪律 / `reviewing-technical-prose` / `writing-design-docs` / `recording-decisions`。整包不装，只取独有点（2026-09-15 实拉）。

**为什么单独立技能**：全库有"做事前的规约"（`wb-spec-driven`）、"教人"（`wb-teaching`）、"验生成物"（`wb-artifact-verification`），**没有"写给人看的文档 / 评审别人的文档"**——而写报告、写方案、审材料是高频真实需求。

## 一、编辑即诊断（第一原理）
**编辑就是诊断。每一次编辑都要点名它修的那个具体缺陷；能修好它的最小编辑胜出。**

- **没有具名缺陷就改写自然或已批准的语言，这本身就是缺陷。** 看着"还能更好"不是缺陷；说不出改的是哪条问题，就不要改。
- 一次编辑只修一个具名缺陷，不顺手重排、不顺手改风格。
- **只改正文**：代码块、前言区（frontmatter）、表格数据、链接目标原样保留。
- **改写必须保持内容完全一致**——只许改表达，不许改事实。

### 控制三问（改写他人文本后必答）
1. **哪一句还像语言模型写的？**（语感自查）
2. **这次改写增加或丢掉了哪个事实、数字、日期、名称、来源、主张？**
3. **改写是否用新的修辞形式把刚删掉的模式又建了一遍？**

然后**把改写后的段落当源文本再扫一遍**（视角切换，防自证）。
> **增和删都算错，即使读起来更好。** 需要补事实才能把句子写完 → 去问作者，或换一句更简单的话。
> 同一句改两次还是僵硬 → 围绕该段主旨重写整段，不要继续磨单句。

### 逐字对照与评审语言
- **作者可达时，diff 就是提案**：先给改写稿再覆盖原文。不可达（仓库无人值守）时，commit 就是提案，评审做同样的事。
- **改写保持原文档语言**：荷兰语文档回荷兰文；英文特有的词表检查换成该语言自己的清单。

## 二、缺口标记法：删除 + 留洞，优于编造

三类标记，用途不同，都**不能**用编造或静默省略替代：

| 标记 | 用在哪 | 语义 |
|---|---|---|
| `**[source wanted: <该主张>]**` | 数字 / 事实**没有来源** | 事实保留，来源待补——**绝不编造引用，也绝不静默丢弃这个事实** |
| `**[input wanted: <该句应作出的主张>]**` | 源文本**没有可恢复的主张**（铺垫句、释义句、意义句） | 正确改法是**删除该句 + 留下标记缺口**，不是硬凑一句 |
| `**[DRAFT - input wanted]**` | 段落**未完成** | 显式声明未完成，而不是省略不写 |

- **一篇满是标记缺口的改写，"无主张源文本"场景下是预期结果，不是失败。**
- 未被标记的缺口才是缺陷；标记过的缺口是刻意的。

## 三、不受理清单：误报防护（评审纪律的另一半）

**"禁用构造清单"本身不证明任何东西**——这些模式在好的人类写作里同样出现。**只有当同一段落中多个迹象同时出现时，才标记。**

以下**不报**（除非同段落多处并发）：
- 抛光过的语法与一致的格式
- **一次**重复的句子开头（只在重复毫无增益时才修）
- **一个**用于强调的短句（只有成排的碎片才是问题）
- 一般性的正式词汇（清单点名的是**特定词**，不是所有正式词都该简化）
- **事实性对比**："流水线设标签，开发者不设"是陈述，不是对偶修辞
- **读者会真正权衡的严肃替代方案**——它属于文档
- **起限定作用的修饰**：范围、假设、安全与法律说明要留，只有**堆叠**才砍
- 迁移文档 / 发版说明里**对上一版情况的引用**——在那里"变化"本身就是主题
- **引号内的词**：引用、标题、讨论该词的例句里，一律不改
- **解释性的隐喻**：只砍它周围的装饰
- 刻意的笨拙：清晰的碎片句或不对称句，不因为"能被抛光"就成为缺陷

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

## 八、AI 改既有文档要“只动点名处、改已保存版、先看差异再保存”（r1206B-3）

来源：GitHub `langbot-app/LangBot`·`docs/zh/usage/workflows.mdx`（SHA `6cb14e52a82e83d151341dd75ebac72a3c5040f4`，2026-12-10 r1206B 实拉）；逐串命中 `没提到的步骤保持不变` / `助手修改的是已保存的版本，请先保存自己的改动` / `修改时标出新增、修改和删除` / `确认前不会保存任何内容` / `新建的工作流默认停用，用试运行试过之后再启用`

- **范围等于点名范围**：用户只说改 A，B/C 原样保持；不许顺手“优化一下相邻段落”。要扩大范围，先问。
- **改已保存版，不改未保存稿**：先提醒用户保存当前修改，再让 AI 基于已保存版本改；否则 AI 的基线是用户还没定稿的内容，差异会互相覆盖。
- **确认前不出稿**：先列出“新增 / 修改 / 删除”三类差异，逐条可点开，用户确认后才落盘；AI 说“已改好”但没给差异，等于没改。
- **新产物默认停用/草稿**：新建的文档或流程先停在未启用/草稿态，试读、试运行通过后再发布；不要“创建即上线”。
- → 判据：**AI 编辑的验收不是“读起来更好”，而是“差异里只有我点名的那几处”**；出现未点名改动就是越权，不是贴心。
- **提升层**：工作流（范围锁、基线锁、确认门）/ 可复用 Skill（AI 改稿核对单）/ 模型（最小编辑纪律）。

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

## r1219B-1 · 先定文档模式，再按句子载重与歧义边界写（来源：GitHub `backnotprop/pstack`·`skills/technical-writing/SKILL.md`，SHA `6f53776d935064370738bebe79f9fc8f39987ade`，2026-12-10 r1219B 实拉）

- **一篇文档只服务一个模式**：教程=边做边学，每步有可见结果；How-to=假定读者已会，只给动作与分叉；Reference=只描述、干燥、完整、按被描述对象的结构镜像；Explanation=讲为什么，允许观点。混模式就拆文并互链，不在一篇里既教学又查表。
- **规则是诊断器不是模板**：某条规则让句子更差时，换一种改法或不动；不为凑短句把事实切碎。写真实符号/文件/参数名，不写同义词或“那个东西”的描述。
- **一句一载重**：操作句只装一个动作；操作句超过约 20 词、其他句超过约 25 词就拆；条件与警告放在被保护的步骤之前；保留 `the/a`；一个动作只用一个动词；步骤写命令句，不写叙述、不用被动、少用 -ing。
- **消歧四查**：`only/not` 紧贴被修饰词；拆长名词串；`it/they/this` 必须指向唯一先行词，禁止用 `this/which` 指代整句；并列项重复冠词，明确 `and/or` 的结合范围；用句号不用分号/破折号；不用斜杠与 `(s)`；同一个东西全篇同名；不用习语、拉丁缩写、比喻。
- **交付前抽查四项**：模式是否单一、句子是否超载、指代是否唯一、术语是否同名；按抽查改，不逐条机械套。
- **提升层**：模型（写作判断）/ 工作流（模式先定→逐句载重→消歧）/ 可复用 Skill（文档模式判定+消歧抽查单）。触发词：Diátaxis、one document one mode、tutorial/how-to/reference/explanation、sentence load、20 words、25 words、long noun strings、only/not、this/which、Global English。

## r1295C-1 · 改既有 docx 是改 OOXML：先合并碎片 run、删除段落标记等于并入下一段、点线右对齐用定位制表符（来源：GitHub `anthropics/skills`·`skills/docx/SKILL.md`（SHA a95379e1bb058bbca8c51edbd30de4d31ae4785b），2026-12-13 r1295C 经 GitHub contents API 实拉；逐串命中 `A .docx` `is a ZIP archive of XML files` / `zipfile.ZipFile(sys.argv[1]).extractall('unpacked')` `# not unzip, which restores symlinks` / `coalesce fragmented runs so text is findable` / `do NOT reformat or pretty-print` / `(cd unpacked && rm -f ../out.docx && zip -XrDy ../out.docx .)` / `the text element is` `<w:delText>` `, not` `<w:t>` / `The` `<w:del/>` `must come before the rPr's other children; their order is schema-enforced` / `A deleted paragraph mark ... means "merge this paragraph into the next"` / `pandoc --track-changes=accept` `never joins the paragraphs` / `PositionalTab` / `leader: PositionalTabLeader.DOT` / `zip -d output.docx '*/'`；全库 `positionaltab` 0 / `dot-leader` 0 / `accept_changes` 0 / `keepnext` 0）

- **★改文件之前先"合并相邻同样式的 run"**：Word 会把一句话拆成很多 `<w:r>`（修订 id、拼写检查标记），你在文档里看得见的句子在 XML 里常常**不是连续字符串**，直接做替换会替换不到。先跑合并脚本（不动内容、不改渲染），再改。→ 判据：**搜索命中 0 不一定是文字不存在，可能是被 run 切碎了**。
- **★解包用 `zipfile.extractall`，不要用 `unzip`**：后者会还原符号链接，而**外来的 docx 是不可信输入**；回包在解包目录里执行且**先删旧包**（`rm -f ../out.docx`），否则删掉的部件会留在旧包里；**不要重新格式化或漂亮打印 XML**。→ 判据：**"体积没变但改动没生效"，先查是不是打进了旧包**。
- **★修订痕迹的两个语义陷阱**：删除的文本元素是 `<w:delText>` 不是 `<w:t>`；`<w:del/>` 元素必须排在该 `rPr` 其他子元素之前（schema 强制顺序，换位置文件就打不开）；**删除段落标记的含义是"把本段并入下一段"**，所以彻底删一段 = 删标记 + 每个 run 包 `<w:del>`。→ 判据：**验收时用 `--author "<你用的名字>"` 跑一遍**，它会报出"改了文字却没包 ins/del"的地方——那类漏包在"接受所有修订"的视图里完全看不见。
- **★"接受修订"后出现空项目符号，多半是视图伪影不是文档缺陷**：`pandoc --track-changes=accept` 从不合并段落；LibreOffice 版能合并，但"被删段落后面跟一个空段"时也不合并。→ 判据：**看到孤立空 bullet，去 XML 查那段是不是整段删除**，不要为了消掉它去改正文。
- **★同一行左右对齐的目录/条款编号用定位制表符，不要用句点或空格填充**：`PositionalTab`（右对齐 + 点线引导）放在 `TextRun` 里。→ 判据：**用 `.` 或空格堆出来的点线，一改字号/换行就散**。
- **★交付前必须转成图看一遍**：docx → PDF → 每页出图逐页读；打包前顺手删掉 ZIP 的目录条目（`zip -d output.docx '*/'`），否则某些云协作服务会拒开。→ 判据：**没渲染过的 docx 不算交付**，XML 校验通过只说明结构合法。
- **提升层**：工具（OOXML 解包/回包与校验脚本）/ 工作流（合并 run → 改 XML → 回包 → 转图看）/ 可复用 Skill（修订痕迹与段落删除判据）。触发词：merge_runs、extractall 不用 unzip、delText、del 元素顺序、删段落标记=并入下段、PositionalTab、转图验收。
## r1300B · 论证接地 / 长文协作节奏 / 格式五问 / explore-exploit 分离（4 点，正文在 references/knowledge-base.md）

## r1361A-1 · 目录域不自算页码：生成端只能“标脏”，让 Word 打开时算（来源：Microsoft Learn《Generating Table of Contents and Applying a Custom Style》档案帖 3,830B 与《Open XML SDK v2 FAQ Part 1》§8/§9，2026-12-15 r1361A 实拉；逐串命中 `Creating a table of contents requires some kind of layout engine in order to determine page numbers` / `the Open XML SDK does not perform layout functionality` / `Set the dirty attribute to have a value of true within the fldChar element` / `Set the upateFileds element in Settings.xml to be true` / `let Word update the TOC on open` / `{ TOC \o "1-3" \h }`；全库 `updateFields` 0 / `目录域` 0）

- **★目录不是正文，是一段域代码**：TOC 由 `fldChar/instrText` 组成，页码必须由排版引擎算；程序化生成只能把内容与标题写进去，算不出页码。→ 判据：**打开文档目录为空或页码是 0，不是“没生成”，是“域没更新”**。
- **★两个开关缺一不可**：`<w:fldChar w:dirty="true"/>` 标记该域待重算；`settings.xml` 里 `<w:updateFields w:val="true"/>` 让 Word 打开文档时统一更新域。只置其中一个，多数版本仍显示旧值。→ 判据：**交付前必须真打开一次看目录，XML 里有 instrText 不等于用户看得到页码**。
- **★收录层级写在域指令里**：`TOC \o "1-3" \h` 的 `1-3` 是标题级别范围，`\h` 生成可点击跳转；要四级标题进目录就改成 `1-4`，不是去加样式。→ 判据：**“目录里少了某级标题”先看 `\o` 范围，再看那级是否真用了 Heading 样式**。
- **提升层**：工具（OOXML 域与 settings 写入）/ 工作流（生成 → 标脏 → 打开重算 → 转图验收）/ 可复用 Skill（目录域判据）。触发词：TOC、updateFields、dirty、fldChar、instrText、目录页码为 0。

## r1361A-2 · 编号是三层引用：抽象定义 → 实例 → 覆盖，计数“自上次重启以来”（来源：Microsoft Learn《在 Open XML WordprocessingML 中使用编号列表》33,533B 与 Technet Wiki《Office Word Basic operations: Open XML SDK 2.5》28,196B，2026-12-15 r1361A 实拉；逐串命中 `w:startOverride` / `w:lvlOverride` / `w:num w:numId="2"` / `w:abstractNumId` / `AbstractNum comes first and then NumberingInstance` / `The order seems to matter or it will not pass the ... validation test` / `calculated ... since the last restart` / `w:numPr`；全库 `startOverride` 0 / `abstractNumId` 0）

- **★编号分三层，段落只引用最外层**：`abstractNum`（每级编号格式与文本模板）→ `num`（numId 指向某个 abstractNumId，可有多个实例）→ `lvlOverride/startOverride`（实例级覆盖起始号）；段落用 `w:numPr` 的 `numId/ilvl` 指实例，样式也能挂 `numPr`，此时段落不必重复写。→ 判据：**要“同样格式但重新从 1 开始”，新建一个 num 实例，不是复制 abstractNum**。
- **★同一个 numId 就是同一条编号流**：编号值按“自上次重启以来该级段落数”计算，两份不相干列表复用同一 numId 会**接着上一个列表继续编号**。→ 判据：**第二份列表从 5 开始，先查它是不是复用了第一份的 numId**。
- **★numbering.xml 内部有强制顺序**：`AbstractNum` 必须排在 `NumberingInstance` 之前，顺序颠倒过不了验证、部分客户端直接判文件损坏；新增定义要插在“最后一个 AbstractNum 之后、第一个 NumberingInstance 之前”。→ 判据：**手写 numbering part 后跑一次 Open XML 验证，别只看 Word 能不能开**。
- **提升层**：工具（numbering part 三层结构与顺序）/ 工作流（样式挂编号 → 需要重开时建新实例）/ 可复用 Skill（编号续号与重启判据）。触发词：numId、abstractNumId、lvlOverride、startOverride、编号从中间开始、多级列表。

## r1361A-3 · 段落属性修订存的是“改前状态”；行插入不管单元格；移动靠 range id 配对（来源：Microsoft Learn《How to: Accept all revisions in a word processing document》4,693B（引 ISO/IEC 29500），2026-12-15 r1361A 实拉；逐串命中 `The child element of this element contains the complete set of paragraph properties which were applied to this paragraph before this revision` / `when these properties became a "former" set` / `This setting shall not imply any revision state about the table cells in this row or their contents` / `must be revision marked independently` / `w:moveFromRangeStart w:id="0" w:name="aMove"` / `pertains solely to the paragraph's existence as a distinct entity`；全库 `pPrChange` 0 / `moveFromRangeStart` 0）

- **★`pPrChange` 里装的是旧值**：该元素子节点是“这次修订之前”的完整段落属性，属性上是时间（date/author）。→ 接受=删掉 `pPrChange`（保留当前 pPr）；拒绝=用它的子 `pPr` 覆盖当前 pPr。→ 判据：**“拒绝后格式没回退”，八成是把它当新值用了**。
- **★行级 `ins/del` 不覆盖单元格**：`trPr/ins` 只声明这一行是插入的，格内文字与单元格本身要各自带修订标记；只包行会得到“半新半旧”的表。→ 判据：**审修订表时按行、按格两层查，不要看到 tr 有 ins 就收工**。
- **★移动 ≠ 先删后插**：`moveFrom/moveTo` 用 `moveFromRangeStart/End` 与 `moveToRangeStart/End` 的 `w:id` 配对成一次移动，不改变段落内文字的修订状态。→ 判据：**把移动按 ins+del 重写，会丢掉“同一段被搬走”的语义，审稿人看到的是删一段又加一段**。
- **提升层**：工具（修订元素语义与接受/拒绝映射）/ 工作流（改属性前先取旧 pPr，改后包 Change）/ 可复用 Skill（修订三件套判据）。触发词：pPrChange、trPr ins、moveFrom、moveTo、range id、拒绝修订没回退。
## r1362A-1 · 页眉“跟着章标题走”是域不是文字：STYLEREF 按样式取当前页文本（来源：Microsoft Support《字段代码：StyleRef 字段》3,842B，2026-12-16 r1362A 实拉；逐串命中 `The StyleRef field inserts text that's formatted with the specified style` / `prints the first or last text formatted with the specified style in the document body of the current page` / `Inserts the last text formatted with the style on the current page` / `searches the page for the style from bottom to top` / `the entire paragraph number for a referenced paragraph without trailing periods` / `suppress nondelimiter, or nonnumerical, text` / `you can reference "Section 1.01," and only "1.01" is displayed`；全库 `STYLEREF` 0）

- **★页眉里的“第一章 现状分析”不许手打**：`{ STYLEREF "Heading 1" }` 取当前页正文里该样式的第一个文本（默认自上而下），`\l` 改为取最后一个（自下而上）——期刊式双栏页眉、跨页章节都靠这个开关。→ 判据：**手工写的章名，正文一改标题页眉就过期，属于结构性错误不是笔误**。
- **★域是惰性的**：与 r1361A-1 同一条机理——写完 instrText 不等于有显示值，仍需 `dirty` + `updateFields` 才会在打开时算；交付前必须真打开看页眉。→ 判据：**页眉空白/显示 `{ STYLEREF ... }` 原文，是域没更新，不是样式名写错**。
- **★编号要“干净”就加开关**：`\n` 取整段段号但去掉尾点；`\t` 与 `\n`/`\r`/`\w` 连用时剥掉非数字前缀，`\"Section 1.01\"` 只留 `1.01`；`\p` 输出的 above/below 是相对书签位置的判断，书签内出现会报错。→ 判据：**页眉编号带“第”“节”字样，是没加 `\t`**。
- **提升层**：工作流（正文标题 → 页眉自动跟随的生成链）/ 工具（域指令与开关）/ 可复用 Skill（页眉跟随判据）。触发词：STYLEREF、页眉章名、StyleRef、`\\l`、`\\t`、页眉显示域代码。

## r1362A-2 · 页眉页脚是“三类型引用 + 继承”，不是三个独立开关（来源：Microsoft Learn《HeaderReference 类》16,146B、《TitlePage 类》13,918B、《EvenAndOddHeaders 类》14,332B 与 [MS-OE376] §2.10.6，2026-12-16 r1362A 实拉；逐串命中 `there can be up to three different types of headers` / `If a headerReference for the first page is not specified but the titlePg element is specified, the first page header is inherited from the previous section` / `In Word, for all sections other than the first section in the document ... the first page header of the previous section is used` / `evenAndOddHeaders` / `If this element is omitted, its value shall be assumed to be false` / `If this element is set to false and an even page header is specified, it should be ignored`；全库 `headerReference` 0 / `titlePg` 0 / `evenAndOddHeaders` 0）

- **★一节最多三种页眉，靠 type 区分**：`headerReference` 的 `type` 取 `default`（奇数页）/`first`/`even`，`r:id` 指向 header 部件且关系类型必须是 `.../header`；没有 `headerReference` 就没有页眉，不是在 sectPr 里写文字。→ 判据：**“页眉文字写在 sectPr 里没显示”= 根本没建 header part**。
- **★缺引用不是空白，是继承上一节**：设了 `titlePg` 但没给 first 页眉 → 继承上一节首页页眉；第一节才创建新的空白页眉。Word 还偏离标准：非首节时用上一节的首页页眉（[MS-OE376] 明确记录）。→ 判据：**第二节首页冒出第一节的页眉，是继承不是串页**。
- **★两个开关住的地方不同**：`titlePg` 在 `sectPr`（节级），`evenAndOddHeaders` 在 `settings.xml`（文档级）；两者省略都按 false。若 `evenAndOddHeaders=false` 却给了 even 页眉，该页眉被忽略、统一显示奇数页页眉。→ 判据：**“首页不同”改了不生效先查 sectPr，偶数页改不动先查 settings，别在两个文件里互相找**。
- **提升层**：工具（header/footer part 与关系装配）/ 工作流（多节文档页眉设计）/ 可复用 Skill（页眉继承与开关位置判据）。触发词：titlePg、evenAndOddHeaders、headerReference、首页页眉、偶数页空白、页眉继承。

## r1362A-3 · 内容控件 sdt 是带身份与显示策略的容器，不是一段带框文字（来源：Microsoft Learn《Use Office Open XML (OOXML) in Word add-ins for rich content insertion》66,589B 与 MSDN Magazine《Generating Documents from SharePoint with Open XML Content Controls》23,557B，2026-12-16 r1362A 实拉；逐串命中 `the title of the content control in the w:alias element and the content control tag in the w:tag element` / `The contents of the content control are defined in the w:sdtContent element` / `Alias` / `showingPlcHdr` / `hide the control container` / `w15 namespace` / `ensures that the control is placed in its own paragraph` / `XML data binding ... bind content controls to data`；全库 `showingPlcHdr` 0 / `w:sdtContent` 0）

- **★三段结构：`w:sdt` → `w:sdtPr`（身份） + `w:sdtContent`（内容）**：`w:alias` 是控件标题、`w:tag` 是标记、`w:id` 必须唯一且是程序绑定用的键；只写内容不写 sdtPr，控件在 Word 里“看得见但取不到值”。→ 判据：**表单式文档要程序回填，先查 alias+tag+id 三件是否齐**。
- **★隐藏容器要 w15 命名空间**：`w:appearance w:val="hidden"` 去掉控件外框（Word 2013 起），代价是 document.xml 开头必须声明 w15；漏声明在老客户端上直接判文档损坏。→ 判据：**“去框后打不开”，查命名空间不用查内容**。
- **★`showingPlcHdr` 决定占位内容是“提示”还是“数据”**：置真后控件内默认文本是占位符，用户一点整块选中、直接覆盖；不置真则被视为真实内容，用户得先全选删除。前置一个空 `w:p` 可让控件独占一段（否则与前后文同段，边界不清）。→ 判据：**模板里提示语被当成正文交出去，是漏了 showingPlcHdr**。
- **★与 customXml 的 XML 数据绑定是另一条链**：sdt 可绑定到文档属性/customXml 部件，值随数据源走；这与“加载项绑定到控件”是两套独立机制，别混为一谈。→ 判据：**改了 customXml 控件不更新，先确认绑定的是数据源而不是控件名**。
- **提升层**：工具（sdt 三段结构与命名空间）/ 工作流（模板表单 → 程序回填）/ 可复用 Skill（控件身份三件与占位语义判据）。触发词：sdt、内容控件、sdtPr、alias、tag、showingPlcHdr、appearance hidden、customXml。
## r1363A-1 · 脚注是「三处锚」：正文引用 run + footnotes 部件条目 + 条目内的自动编号标记（来源：Microsoft Learn《FootnoteReference Class》与《Footnote Class》9,5xxB（引 ISO/IEC 29500-1 §17.11.13）、ECMA-376 中文版 §17.11（80,165B），2026-12-16 r1363A 实拉；逐串命中 `a run of automatically numbered text which references a particular footnote` / `inherits the footnote reference mark's numbering` / `If an footnote reference is specified within a footnote or endnote, then the document shall be considered non-conformant` / `<w:footnoteReference w:id="2" />` / `<w:footnoteRef />` / `<w:rStyle w:val="FootnoteReference" />`；全库 `footnoteReference` 0 / `footnotes.xml` 0）

- **★正文只放引用，不放数字**：脚注号在正文是一个 run（段落 run 内 `<w:footnoteReference w:id="N"/>`，通常带 `rStyle=FootnoteReference`），它自己按序号自动编号；手打“1”再配脚注，删一条就全乱。→ 判据：**“删了脚注编号不对/对不上”先查是不是手打数字**。
- **★脚注内容里的编号也是标记，不是文字**：条目内首段先放 `<w:footnoteRef/>`（同样带 FootnoteReference 样式），渲染时才出现与正文一致的号；替换成文字则失去联动。→ 判据：**脚注区号与正文号不一致，查 footnoteRef 有没有被文字顶掉**。
- **★id 必须全局唯一且成对**：`w:footnote w:id` 与正文 `w:footnoteReference w:id` 一一对应，重复 id 判文档不合规；`w:id` 是程序键，不是编号——改编号改 `numFmt/numStart`，别改 id。→ 判据：**“脚注错位/串行”先做 id 配对检查**。
- **★脚注里不能再放脚注引用**：ISO 明写脚注/尾注内出现 footnoteReference 即不合规，嵌套注释只能当普通文字处理。→ 判据：**脚注文本里再插入脚注，是规范级错误不是 Word 脾气**。
- **提升层**：工具（footnoteReference/footnoteRef 三处锚）/ 工作流（脚注增删后编号自洽）/ 可复用 Skill（编号错乱排查顺序）。触发词：脚注、尾注、footnoteReference、footnoteRef、FootnoteReference 样式、脚注编号错乱。

## r1363A-2 · 分隔线是“特殊脚注”，在 footnotes 部件里是条目不是边框（来源：ECMA-376 中文版 §17.11.23 separator 与 §17.11.22（80,165B）、Microsoft Learn《Footnotes Class》（引 ISO/IEC 29500-1 §17.11.15）、Microsoft Support《删除脚注、尾注或分隔符》，2026-12-16 r1363A 实拉；逐串命中 `<w:footnote w:type="separator" w:id="0">` / `<w:separator />` / `<w:footnote w:type="continuationSeparator" w:id="1">` / `This indicates to the consumer that the ... with an id attribute value of 0 and 1 are special` / `双击文本正文中的任何脚注或尾注`；全库 `separator` 概念在脚注域 0 命中）

- **★页脚那条横线是 `w:type="separator"` 的脚注**：它的内容就一个 `<w:r><w:separator/></w:r>`，靠这一条渲染出横线；连续页的“接下页”提示是 `continuationSeparator`。→ 判据：**“分隔线不见了”，去 footnotes 部件找 separator 条目，不用找段落边框**。
- **★改分隔线样式＝改这两条的段落属性**：线宽、颜色、长度都随该脚注条目里 `w:pPr` 走；Word 里要在草稿视图的脚注窗格改，正常视图改不到。→ 判据：**页脚线改不动，是改错了层（正文段落 vs 分隔符条目）**。
- **★特殊脚注的 id 要在属性里“声明”**：`footnotePr`/`endnotePr` 内可用 `<w:footnote w:id="0"/><w:endnote w:id="1"/>` 这类空条目指名哪些 id 属特殊用途，消费端据此特殊处理；漏声明时它们只是普通脚注、会被计入内容。→ 判据：**分隔符脚注被当成正文脚注导出，查属性里有没有声明 id**。
- **★删分隔线 ≠ 删脚注**：删掉 separator 条目，页面上的线消失但正文引用不受影响；反过来删正文引用标记才会移除该脚注并触发重编号。→ 判据：**“只想不要那条线”只动 separator，别动引用**。
- **提升层**：工具（separator/continuationSeparator + 属性声明）/ 工作流（页脚视觉定制）/ 可复用 Skill（线消失的定位顺序）。触发词：脚注分隔符、separator、continuationSeparator、页脚横线、草稿视图脚注窗格。

## r1363A-3 · 脚注编号是「文档级属性 + 节级覆盖」两级，重启粒度只有连续/每节/每页（来源：ECMA-376 中文版 §17.11.4/§17.11.5/§17.11.19 与 Microsoft Learn《NumberingRestart 类》（引 ISO/IEC 29500-1 §17.11.19）、《Settings 类》，2026-12-16 r1363A 实拉；逐串命中 `这些属性可以通过章节范围的endnotePr元素为特定章节覆盖` / `<w:numRestart w:val="eachPage" />` / `如果省略此元素，则不应在 连续) (每页或每节之间重启自动编号` / `each footnote/endnote type is handled independently` / `w:footnotePr (Document-Wide Footnote Properties) | §17.11.12`；全库 `numRestart` 0 / `footnotePr` 0）

- **★位置有两处，节级压过文档级**：`settings.xml` 里的 `w:footnotePr`/`w:endnotePr` 是全文默认；`sectPr` 里同名元素只对该节生效并覆盖默认。→ 判据：**“只有某一章编号不对”，改那一节的 sectPr，别改 settings**。
- **★重启只有三个值**：`numRestart` 取 `continuous`/`eachSect`/`eachPage`，**省略等于 continuous**（跨页跨节都不重编）；`numStart` 管起始号，两者要配对设，只设 numStart 不设 numRestart 看不出效果。→ 判据：**“设了起始 1 但第二章还是接着编”，是漏了 numRestart=eachSect**。
- **★脚注与尾注各算各的**：ISO 原文明确“每种脚注/尾注类型独立处理”，尾注重启设置不会波及脚注；一套文档里两套计数器可以不同起点。→ 判据：**脚注尾注号互相串，查是否把它们当同一个计数器在调**。
- **★按章重编依赖真实分节**：Word 侧要“在每章末插入分节符 + 脚注编号选‘每节重新编号’并对本节应用”；没有分节符时选“每节重启”不产生任何效果。→ 判据：**“按章重编按钮点了没反应”，先数文档里有几个 sectPr**。
- **提升层**：工具（footnotePr/endnotePr 两级 + numRestart 三值）/ 工作流（按章编号的落地路径）/ 可复用 Skill（编号不重启的排查链）。触发词：脚注编号重启、numRestart、eachSect、eachPage、numStart、分节符、footnotePr。

## r1364A-1 · 表格的“列”由 `tblGrid` 定义，合并只是格子的外观（来源：Microsoft Learn《TableGrid 类》《GridSpan 类》《TableWidth 类》（引 ISO/IEC 29500-1 §17.4.49 / §17.4.16 / §17.4.60），2026-12-16 r1364A 实拉；逐串命中 `a definition of the set of grid columns which define all of the shared vertical edges of the table, as well as default widths for each of these grid columns` / `the number of grid columns in the parent table's table grid which shall be spanned by the current cell` / `All widths in a table are considered preferred because` / `calculated relative to the text extents of the page (page width excluding margins)`；全库 `tblGrid` 仅 1 处旁证（tblLayout=fixed 段）、`gridSpan` 0）

- **★`tblGrid` 是列的真身**：每个 `gridCol` 定义一条共享竖边与该列默认宽度，布局算法（§17.4.53/§17.4.54）拿它算整表尺寸；表格有几列看 `gridCol` 数，不看某行有几个 `tc`。
- **★横向合并＝少写格子**：`gridSpan` 写“跨几个 grid 列”，只在合并起点那格写；被跨过的格子在那一行根本不出现。→ 判据：**某行 tc 数少于列数不是坏表而是合并；同一行各 `gridSpan` 之和必须等于 `gridCol` 数**。
- **★`tblW` 只是“首选宽度”**：ISO 原文逐条说明“表内所有宽度都算 preferred”，因为表必须满足 `tblGrid` 的共享列，两个宽度冲突时由算法取舍；`pct` 相对版心（页宽减页边距）算，省略 `tblW` 即 auto。
- **★动 `gridCol` 等于动全表**：删列或改宽度会让所有行（含合并区）的列位整体平移，跨列单元格的 `gridSpan` 跟着错位。→ 判据：**改完列宽整表错位，先怀疑 gridCol 改了而 span 没跟**。
- **提升层**：工具（tblGrid / gridSpan / tblW 三者关系）/ 工作流（列宽调整的安全顺序）/ 可复用 Skill（错位归因）。触发词：tblGrid、gridCol、gridSpan、tblW、合并单元格、列宽错位。

## r1364A-2 · 横向与纵向合并写法不对称：横向省格子，纵向每行都要占位（来源：Microsoft Learn《GridSpan 类》《VerticalMerge 类》（引 ISO/IEC 29500-1 §17.4.16 / §17.4.83），2026-12-16 r1364A 实拉；逐串命中 `<w:vmerge w:val="restart"/>` / `<w:vmerge w:val="continue"/>` / `whether this cell continues the vertical merge or starts a new merged group of cells`；全库 `vMerge` 0）

- **★`vMerge` 只有两值**：`restart` 起一组，`continue` 表示延续它上面那个格；合并区每一行的对应位置都必须有一个 `continue` 占位格。
- **★缺一行就断**：纵向合并靠“逐行占位”表达，中间少一行没有 continue 格，合并到那里就终止（视觉上断成两截、文本只留最上一行）。→ 判据：**纵向合并“断掉/文字消失”，数合并区每行有没有占位 tc**。
- **★两种合并可叠加**：起点格可同时 `gridSpan="2"` + `vMerge="restart"` 形成 2×N 的块；此时下方每行都是 `gridSpan="2"` 的 continue 格。
- **★删行先看占位**：删掉合并区中间行后，剩余行的 continue 仍指向“上一个格”，常需把某格改回 `restart` 才不塌。→ 判据：**删行后合并塌陷，检查合并区第一格是不是 restart**。
- **提升层**：工具（vMerge 两值与占位规则）/ 工作流（增删行的安全改法）/ 可复用 Skill（合并塌陷排查）。触发词：vMerge、restart、continue、纵向合并、合并塌陷。

## r1364A-3 · 重复标题行必须从第一行连续标记，否则整条属性被忽略；样式条件格式受 `tblLook` 控制（来源：Microsoft Learn《TableHeader 类》《TableLook 类》《TableStyle 类》《TableProperties 类》（引 ISO/IEC 29500-1 §17.4.80 / §17.4.55 / §17.4.57 / §17.4.60），2026-12-16 r1364A 实拉；逐串命中 `if this row is not contiguously connected with the first row of the table` / `then this property shall be ignored` / `can be applied to any number of rows at the top` / `up to six different optional conditional formats` / `w:firstRow="true" w:lastRow="true" w:noHBand="true"` / `TableCaption`；全库 `tblHeader` 0 / `tblLook` 0）

- **★`tblHeader` 写在 `trPr` 里，是布尔开关**：标了就在每页顶重复；顶部连续多行都标即成多行表头。
- **★必须“从第一行连续”**：原文明确，若该行不是第一行、或它与第一行之间存在未标 header 的行，**该属性被直接忽略**。→ 判据：**第二页没表头，先看表头前面有没有空行/说明行插着**。
- **★`tblStyle` 只是引用样式，`tblLook` 才决定启用哪些条件格式**：一个表样式最多含六类条件格式，`tblLook` 的 `firstRow`/`lastRow`/`firstColumn`/`lastColumn`/`noHBand`/`noVBand` 决定实际启用哪些；不写 `tblLook`，首行加粗、隔行底色常不出现。它可出现在 `tblPr`，也可出现在 `tblPrEx` 作行级例外。
- **★`tblPr` 子元素是有序序列**：`tblStyle` → `tblpPr` → `tblOverlap` → `bidiVisual` → `tblW` → `jc` → `tblCellSpacing` → `tblInd` → `tblBorders` → `shd` → `tblLayout` → `tblCellMar` → `tblLook`（其后才是 2010 的 caption/description/prChange）。→ 判据：**手写 tblPr 后 Word 报“内容有问题”，先按这条顺序重排**。
- **提升层**：工具（tblHeader 连续约束 + tblLook 六开关 + tblPr 顺序）/ 工作流（长表跨页表头交付）/ 可复用 Skill（表头不重复、样式不生效的排查顺序）。触发词：tblHeader、重复标题行、tblLook、tblStyle、条件格式、tblPr 顺序。

## r1365A-1 · 分页三开关的默认值不对称：孤行控制默认开，与下段同页 / 段内不断默认关（来源：Microsoft Learn《WidowControl 类》《KeepNext 类》《KeepLines 类》（引 ISO/IEC 29500-1；实拉页只印父元素 §17.3.1.25/§17.3.1.26/§17.7.5.2/§17.7.6.1/§17.7.8.2/§17.9.23 与内容模型 §17.17.4，本节号未印），2026-12-16 r1365A 实拉；逐串命中 `shall prevent a single line of this paragraph from being displayed on a separate page` / `then this paragraph shall prevent a single line from being shown on a separate page whenever it would normally occur` / `at least partly rendered on the same page as the following paragraph whenever possible` / `then this property shall not be applied` / `the entire set of paragraphs that are grouped together using this property would exceed a single page`；全库 `widowControl` 0 / `keepNext` 0）

- **★三个开关默认值不一样**：`widowControl` 省略时**默认生效**（原文“shall prevent… whenever it would normally occur”）；`keepNext`、`keepLines` 省略时**默认不生效**（原文“shall not be applied”）。三者的默认态不同，不能当成同一种“默认关”的开关。
- **★`widowControl` 管的是“一两行”**：段首行会被甩到上一页末尾、或段末行落到下一页开头时，把它拽回本段其余部分所在页；这是孤行（widow/orphan）止血，不保证整段不断。
- **★`keepNext` 管跨段、可链式**：要求本段“至少有一部分”与下一段同页（原文“at least partly”），连续多段都标即串成一组；**串起来超过一页时整组从新页开始**，不是放弃约束，所以标题连正文一起被推走是正常结果。
- **★`keepLines` 管段内整块**：本段所有行同页，整段超一页才允许断。
- **★关掉孤行控制要显式写 `w:val="off"`**：省略等于开启，靠“不写”关不掉。→ 判据：**某段首行还留在上一页**，先看它（或其样式）是不是显式 `widowControl off`；**标题孤零零落在页底、正文跑到下一页**，缺的是 `keepNext`；**一段被劈成两页且首尾都完整**，缺的是 `keepLines`。
- **提升层**：工具（三开关与各自默认值）/ 工作流（长文档分页验收顺序：先保段内不断、再保标题不落单）/ 可复用 Skill（分页异常归因链）。触发词：widowControl、keepNext、keepLines、孤行、标题落单、段中断页。

## r1365A-2 · 中西文与数字之间的“空隙”是自动间距，不是空格（`autoSpaceDE` / `autoSpaceDN` 默认 true）（来源：Microsoft Learn《AutoSpaceDE 类》《AutoSpaceDN 类》（引 ISO/IEC 29500-1，实拉页印父元素 §17.3.1.25/§17.3.1.26 等与内容模型 §17.17.4），2026-12-16 r1365A 实拉；逐串命中 `whether inter-character spacing shall automatically be adjusted between regions of Latin text and regions of East Asian text` / `whether inter-character spacing shall automatically be adjusted between regions of numbers and regions of East Asian text` / `These regions shall be determined by the Unicode character values of the text content within the paragraph` / `its value is assumed to be true`；全库 `autoSpaceDE` 0 / `autoSpaceDN` 0）

- **★两条属性分工**：`autoSpaceDE` 管拉丁文与东亚文交界，`autoSpaceDN` 管数字与东亚文交界；分区依据是**段内文本的 Unicode 字符值**，不是字体名，也不是靠插入空格。
- **★默认都是 true**：原文两句都写“若样式层级从未指定，则视为 true”，所以中文段落里“汉字与数字、汉字与英文之间的那点缝”默认就是属性给的。
- **★关掉写 `w:val="false"`**，在段落 `pPr` 设一次即可，全段生效。→ 判据：**“删了空格还有缝”不是脏字符**，是这两条在起作用；**要做严格等距对齐（数字列、编号与正文混排）**，把对应的那条设为 false 再对齐。
- **★实拉页有一处笔误，已记不据以推断**：`autoSpaceDN` 页示例说明句写作“this paragraph automatically adjusts…”，与前文 `val=false` 语境相反，缺否定词；按上下文判为该页笔误，语义以上面的定义段为准。
- **提升层**：工具（两条间距属性与其默认值）/ 工作流（中文排版验收项：缝隙是否该留）/ 可复用 Skill（“缝隙来源”排查：空格 / 自动间距 / 字距 / 网格四选一）。触发词：autoSpaceDE、autoSpaceDN、中西文间距、数字与汉字缝隙、删空格还有缝。

## r1365A-3 · 缩进是“逐属性继承”，中文首行两字符要用字符单位的 `firstLineChars`（来源：Microsoft Learn《Indentation 类》（引 ISO/IEC 29500-1 §17.3.1.25 等父元素与 CT_Ind 内容模型），2026-12-16 r1365A 实拉；逐串命中 `Indentation settings are overriden on an individual basis` / `if any single attribute on this element is omitted on a given paragraph, its value is determined by the setting previously set at any level of the style hierarchy` / `1080 twentieths of a point hanging indent (towards the text margin)` / `Additional First Line Indentation in Character Units` / `Represents the following attribute in the schema: w:firstLineChars`；全库 `firstLineChars` 0 / `首行缩进2字符` 0）

- **★继承是逐属性、不是整块**：`w:ind` 上任意一个属性省略，该属性单独回到样式层取值——只写 `hanging` 而省 `left`，左缩进仍沿用样式层的值，不会归零。
- **★`hanging` 与 `firstLine` 是一对反向量**：`hanging` 表示首行从“左缩进位置”往页边距方向回拉。原文示例 `w:left="1440" w:right="1440" w:hanging="1080"` 得到首行净 1/4 英寸（1440−1080＝360 twips）。
- **★中文“首行缩进 2 字符”要写 `firstLineChars="200"`**：这是字符单位（百分之一字符），随字号自动缩放；写成 `firstLine="480"`（2×240 twips）只是“小四号下正好两字”，换字号即错位。页面上同一元素另有 `FirstLineChars`（Additional First Line Indentation in Character Units）与 `HangingChars` 一对字符单位属性。
- **判据**：**换个字号缩进就不对**，是用了 twips 而非 chars；**左缩进莫名变小**，是只写了 `hanging` 而样式层 `left` 还在参与计算。
- **提升层**：工具（逐属性继承语义 + 字符单位缩进）/ 工作流（论文版式“首行两字符”的写法与复核）/ 可复用 Skill（缩进异常归因）。触发词：firstLineChars、hangingChars、首行缩进2字符、悬挂缩进、w:ind、缩进继承。

## r1366A-1 · 制表位是“逐层累加”，且悬挂缩进会隐式生成一个制表位（来源：Microsoft Learn《tabs 元素》136,880B 与《tab 元素》133,301B，均 2026-12-16 r1366A 实拉 openxml-3.0.1 页；逐串命中 `this property is additive - tab stops at each level in the style hierarchy are added to each other to determine the full set of tab stops for the paragraph` / `A hanging indent specified via the hanging attribute on the ind element (§17.3.1.12) shall also always implicitly create a custom tab stop at its location` / `A tab stop location shall always be measured relative to the leading edge of the paragraph` / `the right edge for a right-to-left paragraph` / `then no custom tab stops shall be used for this paragraph`；全库 `w:tabs` 0 / `制表位` 0 / `tabstop` 0）

- **★样式层的制表位不会被段落“清掉”，只会叠上来**：`w:tabs` 原文写明 “this property is additive”，各级样式里设的制表位**相加**成该段的完整制表位集。→ 判据：**段落里少写一条并不能删掉样式带来的那一条**，要覆盖只能在目标位置重设同一位置（或改样式层）。
- **★悬挂缩进的位置本身就是一个制表位**：原文规定 `w:ind/@w:hanging` “shall also always implicitly create a custom tab stop at its location”。编号列表“编号后正文对齐”那口对齐，靠的就是这个隐式制表位，不必再手写一条 `w:tab`。
- **位置是相对“段落前缘”量出来的**：LTR 段落取左缘、RTL 段落取右缘，同一个 `pos` 值在 RTL 段落里等于从右侧起算。
- **已知原文自相矛盾（留证不推断）**：`tab` 页示例说 “custom tab stops at 1.5””，却写 `w:pos="108"`；1.5 英寸按 2160 twips 才对，判为原文笔误，**不据此反推 `pos` 单位**。
- **提升层**：工具（制表位累加语义 + 隐式制表位）/ 工作流（编号列表与表单式排版的对齐写法）/ 可复用 Skill（“制表位删不掉、对齐偏了”归因）。触发词：w:tabs、w:tab、hanging 隐式制表位、制表位删不掉、RTL 制表位。

## r1366A-2 · 段落底纹是“底色 + 图案 + 图案色”三层叠出来的（来源：Microsoft Learn《shd 元素》144,162B，2026-12-16 r1366A 实拉；逐串命中 `This shading consists of three components` / `Background Color (optional)` / `Pattern (optional)` / `Pattern Color (optional)` / `applied by setting the background color behind the paragraph, then applying the pattern color using the mask supplied by the pattern over that background` / `w:val="pct20" w:themeColor="accent6" w:themeFill="accent3"`；全库 `w:shd` 0 / `pct20` 0）

- **★颜色不是“一个值”，是底色和图案色两个槽**：`themeFill`/`fill` 是**底色**，`themeColor`/`color` 是**图案色**，`w:val` 是图案遮罩（如 `pct20`）。原文顺序写死：先铺底色，再用遮罩把图案色压上去。→ 判据：**两个槽写反，得到的是“深底浅纹”而不是“浅底深纹”**。
- **“淡灰底纹”不是把颜色调浅**：要淡，就用低百分比图案（如 `pct20`/`pct10`），底色用目标色；直接把颜色调浅会连带文字对比度一起掉。
- **省略即继承，且继承不到就不画**：原文 “its value is determined by the setting previously set at any level of the style hierarchy... If this setting is never specified in the style hierarchy, then no paragraph shading shall be applied”。
- **提升层**：工具（shd 三组件与两色槽）/ 工作流（论文/报告里的底纹表头与“重点句底色”）/ 可复用 Skill（底纹发灰、颜色写反的归因）。触发词：w:shd、pct20、themeFill、段落底纹、底纹发灰。

## r1366A-3 · run 文字边框“同属性自动连成一个框”，不是逐 run 画框（来源：Microsoft Learn《bdr 元素》141,850B，2026-12-16 r1366A 实拉；逐串命中 `the presence of the bdr element in run's properties` / `If the set of attribute values specifies on two adjacent runs is identical, then those two runs shall be considered to be part of the same run border group and rendered within the same set of borders in the document` / `these two runs, although each is distinct, are combined when rendering the text border because the bdr elements are identical`；全库 `w:bdr` 0）

- **★开边框靠“元素在不在”，不靠 `val`**：原文第一句就是“元素出现在 run 属性里 = 该 run 要显示边框”。
- **★相邻 run 只要 `bdr` 属性集完全一致，就并成同一个边框组**：原文示例里，一个加粗、一个不加粗的两个 run，因为 `bdr` 的 `val/sz/space/color/themeColor/themeTint` 一模一样，被渲染成**一个**外框。
- **判据**：想让每个词/每段各自成框 → 必须让相邻 run 的 `bdr` 属性**有差异**（哪怕只改 `space` 或 `themeTint`）；反过来“明明每个 run 都写了边框却连成一条”，就是属性集撞了。
- **提升层**：工具（run 边框分组规则）/ 工作流（“高亮框词”的写法：要框住一句话就把 bdr 写在整句的 run 上）/ 可复用 Skill（边框连成一片或碎成多块的归因）。触发词：w:bdr、run 边框、边框连成一片、文字加框。

## r1367A-1 · 奇偶页页眉的开关在 settings，且“默认值”原文自相矛盾（增量：r1362A-2 只讲了开关住在哪，这里补全语义）（来源：Microsoft Learn《evenAndOddHeaders 元素》，2026-12-16 r1367A 实拉；逐串命中 `each section in the document shall use an odd page header for all odd numbered pages in the section, and an even page header for all even numbered pages` / `counting each page in the section starting from one, regardless of the page numbering settings for the section` / `If this element is set to false and an even page header is specified, then it shall be ignored and only the odd page header shall be displayed` / `then a blank header shall be created as needed (another header type shall not be used in its place)` / `If this element is omitted, then its value shall be assumed to be false`；全库 `evenAndOddHeaders` 3 处均为 r1362A-2 语境的“住在 settings.xml”，无语义层）

- **★奇偶计数从“本节第 1 页”起算，不跟页码编号走**：原文 “counting each page in the section starting from one, regardless of the page numbering settings”，页码设成从 0 或续前节都不影响谁是“奇数页”。
- **★关掉后 even 页眉不是“被替换”而是“被忽略”**：`false` 时即使写了 even header 也不显示，只用 odd header —— 想“偶数页不要页眉”不能靠删 even 引用，要靠开关。
- **★打开后缺一类就生成空白页眉，绝不借用另一类**：原文 “another header type shall not be used in its place” —— 常见故障“偶数页莫名出现奇数页内容”恰恰是开关关了。
- **首页页眉是另一套（`titlePg`，节级）**：原文明确本设置“does not affect the presence of a first page header”，且设了首页页眉后“all subsequent pages shall have this setting applied, including the first page in the odd/even page count”。
- **已知原文自相矛盾（留证不推断）**：正文写 “If this element is omitted, then its value shall be assumed to be false”，同页示例却写 “its default value is true”。按规范正文取**默认 false**，示例措辞判为笔误。
- **提升层**：工具（settings 级版式开关）/ 工作流（论文/报告双面打印排版）/ 可复用 Skill（“偶数页出现奇数页内容”归因）。触发词：evenAndOddHeaders、奇偶页页眉、偶数页页眉、titlePg。

## r1367A-2 · 默认制表位间隔来自 settings，超出所有自定义制表位后按它的倍数生成（顺带证伪 r1366A-1 的 `pos=108`）（来源：Microsoft Learn《defaultTabStop 元素》，2026-12-16 r1367A 实拉；逐串命中 `used as the multiplier to generate automatic tab stops in this document` / `occur after all custom tab stops in the current paragraph have been surpassed` / `automatic tab stops should be generated at 720 twentieths of a point (0.5") intervals` / `w:defaultTabStop w:val="360"` / `shall occur every 1/4th of an inch` / `If a custom tab stop was located at 2.28", then the next three automatic tab stops would be at 2.5", 2.75" and 3.0"`；全库 `defaultTabStop` 0）

- **★自定义制表位之后才有“自动制表位”**：原文 “occur after all custom tab stops in the current paragraph have been surpassed”，且是**按默认间隔的整数倍**继续往后排，不是从自定义点继续按间隔累加。示例：自定义在 2.28"、默认 0.25" → 后续落在 2.5 / 2.75 / 3.0。
- **★默认值 720 twips ＝ 0.5 英寸，省略即此值**：原文 “If this element is omitted, then automatic tab stops should be generated at 720 twentieths of a point (0.5")”；要更密的对齐点就在 `settings.xml` 里写 `<w:defaultTabStop w:val="360"/>`（0.25"），比逐段堆 `w:tabs` 省事。
- **★单位铁证（补 r1366A-1 的坑）**：720 twips=0.5"、360 twips=0.25" → OOXML 长度值单位确为 twips（1/20 磅）。r1366A-1 里 `w:pos="108"` 配 “1.5 inch” 的示例因此确系笔误（1.5" 应为 2160），本批把它从“存疑”升级为“已证伪”。
- **提升层**：工具（defaultTabStop 与自动制表位生成规则）/ 工作流（表单式对齐、目录式排版不逐段写 tabs）/ 可复用 Skill（“对齐点间距不对/数量不对”归因）。触发词：defaultTabStop、默认制表位、自动制表位、twips 单位。

## r1367A-3 · 域是“三字符 + 可选分隔符”的结构，未闭合的域整段作废、结果退化成字面文本（来源：Microsoft Learn《fldChar 元素》，2026-12-16 r1367A 实拉；逐串命中 `a start character, which specifies the beginning of a complex field within the document content; and an end character` / `separated by the optional separator character, which defines the end of the field codes and the beginning of the field contents` / `The omission of this character shall be used to specify that the contents of the field are entirely field codes (i.e. the field has no result)` / `if a complex field is not closed before the end of a document story, then no field shall be generated and each individual run shall be processed as if the field characters did not exist` / `the contents of all field code run content shall not be displayed, and the field results shall be displayed as literal text` / `If a complex field character is located in an inappropriate location, then its presence shall be ignored`；全库 `fldChar` 3 处均为 r1361A-1 的 TOC 语境，无结构级规则）

- **★三段结构：`begin` → 域代码 `instrText` → `separate` → 结果 → `end`**，`separate` 是**可选**的：省掉它就表示“这个域只有代码、没有结果”（如未计算的 TOC 占位）。
- **★未闭合＝整段作废**：域在 story 结束前没关（无 `end`），结果不生成，**域代码内容一律不显示**，结果部分按普通文字原样显示 —— 所以“目录剩一堆裸文件名”多半是 `end` 丢了或跨了 story（正文→页眉）。
- **★位置非法即忽略**：`fldChar` 放在不允许的位置（如段属性里）时该字符直接作废，不会补建域。
- **★可嵌套**：多个域可以互相嵌入，靠 `begin/end` 成对匹配；生成端写域务必**配对计数**再落盘。
- **属性层**：本页属性列表只给出 `w:dirty`（结果已失效）、`w:fldLock`（禁止重算）、`w:fldCharType`；**这三个属性的逐条语义页内未展开，不据常识补全**（与 r1361A-1 的 `dirty` 用法不冲突，那节讲的是 TOC 场景）。
- **提升层**：工具（域结构校验）/ 工作流（生成含域文档时的配对与 story 边界检查）/ 可复用 Skill（“域没算出来/显示成裸文本”归因）。触发词：fldChar、fldCharType、域未闭合、域代码外露、instrText。

## r1368A-1 · 节属性住在两个地方：末节在 body 末尾，前面每一节藏在“该节最后一段”的 pPr 里（来源：Microsoft Learn《sectPr 元素》，2026-12-16 r1368A 实拉；逐串命中 `This element defines the section properties for the final section of the document` / `For any other section the properties are stored as a child element of the paragraph element corresponding to the last paragraph in the given section` / `For all sections except the final section, the sectPr element is stored as a child element of the last paragraph in the section` / `For the final section, this information is stored as the last child element of the body element`；全库 `sectPr` 8 处均在留痕与附录的“手改 pPr 顺序”语境，无位置规则）

- **★一个 docx 里 sectPr 不是一份而是一节一份**：最后一节的 `sectPr` 是 `body` 的**最后一个子元素**；其余每一节都放在**该节最后一个段落的 `pPr`** 里（分节符就落在那个段落上）。
- **★只改 body 末尾那一个 → 只有最后一节变**：调页边距/纸张/栏数时若只动末尾 `sectPr`，前面几节全不变；要统一必须遍历所有 `w:pPr/w:sectPr` 再逐个改。
- **★“某节属性找不到”就往它前面的段落里找**：`python-docx` 的 `doc.sections[i]` 映射的就是这两处，凭空新建 `sectPr` 或插错父节点会整体错位（附录那条“按 OOXML 顺序插 pPr 子元素”正是为此）。
- **判据**：改完只有一个节生效 → 改在了 body 末尾；节数与预期不符 → 段落级 `sectPr` 数量不对。
- **提升层**：工具（节属性的两处存储位置）/ 工作流（多节文档统一版式的正确遍历路径）/ 可复用 Skill（“只改了一节”类故障归因）。触发词：sectPr、分节符、节属性、doc.sections。

## r1368A-2 · 分节符有五种类型；`continuous` 的页级属性是从“后一节”继承来的，所以常“改了不生效”（来源：Microsoft Learn《type 元素（Section Type）》，2026-12-16 r1368A 实拉；逐串命中 `WordprocessingML supports five distinct types of section breaks` / `Next page section breaks (the default if type is not specified), which begin the new section on the following page` / `Odd page section breaks, which begin the new section on the next odd-numbered page` / `Continuous section breaks, which begin the new section on the following paragraph` / `continuous section breaks might not specify certain page-level section properties, since they shall be inherited from the following section` / `can specify other section properties, such as line numbering and footnote/endnote settings` / `Column section breaks, which begin the new section on the next column on the page`；全库 `分节符` 3 处只讲“每节重新编号”的 footnotePr 语境，`continuous`/`oddPage`/`nextPage` 0）

- **★五种类型＋默认是“下一页”**：`nextPage`（省略 `type` 即此值）/ `oddPage` / `evenPage` / `continuous` / `column`。
- **★`oddPage`/`evenPage` 是“凑到指定奇偶”而非“跳到下一页”**：下一节必须落在下一个奇数/偶数页，前节结束位置不对时会**自动补一张空白页** —— 论文“正文/参考文献从右页（奇数页）开始”靠它，凭空多出的空白页也常是它。
- **★`continuous` 不分页，页级属性它说了不算**：原文 “continuous section breaks might not specify certain page-level section properties, since they shall be inherited from the following section” —— 页边距/纸张/页眉这类**从后一节继承**，所以“设了 continuous 分节，改页边距没反应”不是软件毛病，要改就得改它后面那一节的 `sectPr`。
- **★`continuous` 仍能定的属性**：行号、脚注/尾注设置等非页级项照写；`column` 型则从“本页下一栏”起新节，是分栏版面切换的正解。
- **判据**：栏数变了纸没换 → 用了 `continuous`；页面凭空多一张白页 → 用了 `oddPage`/`evenPage` 且前节收在错误奇偶。
- **提升层**：工具（五种分节符 + 页级属性继承方向）/ 工作流（正文另起奇数页、摘要分栏）/ 可复用 Skill（“continuous 后页边距无效”“多出空白页”归因）。触发词：sectionType、分节符类型、continuous、oddPage、evenPage。

## r1368A-3 · `multiLevelType` 只是给界面看的提示，不限制列表行为；真正决定层级的是 `numPr/ilvl`（来源：Microsoft Learn《multiLevelType 元素》《numPr 元素》《lvl 元素》，2026-12-16 r1368A 实拉；逐串命中 `This information shall only be used by a consumer to determine user interface behaviors for this numbering definition, and shall not be used to limit the behavior of the list` / `a list with multiple levels marked as singleLevel shall not be prevented from using levels 2 through 9` / `If this element is omitted, then the list shall be assumed to be of any numbering type desired by the consumer` / `then any numbering level defined using the ilvl element shall be ignored, and the pStyle element ... shall be used instead` / `prevents writing out redundant abstract numbering definitions`；全库 `multilevelType` 0、`ilvl` 在 wb-doc-writing 0）

- **★改 `multiLevelType` 锁不住层级**：原文明确它 “shall not be used to limit the behavior of the list”，标成 `singleLevel` 的列表照样能用 2–9 级；要真的单级，只能删掉多余的 `lvl` 或靠 `numPr/ilvl` 控制。
- **★省略 ≠ 单级**：原文 “the list shall be assumed to be of any numbering type desired by the consumer”，不写就是交给渲染端自己决定。
- **★`numPr` 挂在样式上时 `ilvl` 被忽略**：原文 “any numbering level defined using the ilvl element shall be ignored”，改由 `abstractNum` 里的 `pStyle` 决定级别 —— 样式里写 `ilvl` 白写，这是“标题样式编号级别对不上”的根因。
- **★`lvlOverride` 是为省重复定义的**：原文说它 “prevents writing out redundant abstract numbering definitions”，两套只差一级格式的列表可共用一个 `abstractNum`、各自在 `num` 里覆写那一级（覆写是**替换**该级，不是叠加）。
- **提升层**：工具（类型声明与行为解耦、样式级 ilvl 失效）/ 工作流（多级列表按 lvlOverride 复用定义）/ 可复用 Skill（“单级锁不住”“标题编号级别错”归因）。触发词：multiLevelType、singleLevel、ilvl、lvlOverride、numPr。

## r1369A-1 · 分栏是“两套写法”，`cols/@equalWidth` 决定到底按属性算还是按子元素算（来源：Microsoft Learn《cols 元素》，2026-12-16 r1369A 实拉；逐串命中 `If equalWidth is true , then the columns are defined using the data stored as attributes of the cols element` / `If equalWidth is false , then the columns are defined using the presence and data on each child col element` / `the first column is 2,640 twentieths of a point wide ... with one-half of an inch space after, and the second column is 6,000 twentieths of a point wide` / `This element specifies the set of columns defined for this section in the document`；全库 `equalWidth` 0、`分栏` 0，r1368A-2 只在“未落地候选”里点过名）

- **★`equalWidth` 不是“栏宽相等”的开关，而是取值来源开关**：真 → 栏数/间距读 `cols` 上的属性（`w:num` 栏数、`w:space` 间距）；假 → 栏数由**子元素 `col` 的个数**决定、每栏宽度读各 `col` 的 `w:w`。所以“改了 `col/@w` 栏宽没反应”＝`equalWidth` 还是真值，写进去的 `col` 根本没被读。
- **★两套写法的判据在原文示例里**：不等宽时必须显式 `w:equalWidth="0"` 再配若干 `w:col`；等宽则只写 `num` + `space`，不必铺 `col`。原文示例：`<w:cols w:equalWidth="0"><w:col w:w="2640" w:space="720"/><w:col w:w="6000"/></w:cols>`。
- **★`col/@space` 是“该栏之后的间距”，不是两侧留白**：原文写第一栏“2,640 twips 宽，之后有半英寸间距”，第二栏就干脆不写 space；把间距摊到每栏两侧会算出双倍空隙。
- **★栏是节级属性**：`cols` 的父元素是 `sectPr`，所以栏数可以逐节不同（与 r1368A-1 的两处存储、r1368A-2 的 `column` 分节符配套用）。
- **提升层**：工具（分栏两套写法的取值路径）/ 工作流（按节切分栏版面）/ 可复用 Skill（“改栏宽无效”归因）。触发词：cols、equalWidth、col/@w、栏宽、分栏。

## r1369A-2 · `mirrorMargins` 在 settings 里，作用是把“对开页”的左右边距对调，不是左右相等（来源：Microsoft Learn《mirrorMargins 元素》，2026-12-16 r1369A 实拉；逐串命中 `the left and right margins defined in the section properties shall be swapped on facing pages` / `This setting is generally used when printing on both sides of pages and binding them like a book` / `Parent Elements settings (§17.15.1.78)` / `This element's content model is defined by the common boolean property definition`；全库 `mirrorMargins` 0，r1367A 只在实拉表里现过一次）

- **★它是文档级布尔，不在 `sectPr` 里**：父元素是 `settings`，所以**不能只给某一节开镜像**、也不能给某一节关掉；要局部不镜像只能拆成两个文档。
- **★语义是“对开页互换”而非“左右相同”**：原文 `swapped on facing pages`，配合双面打印 + 书籍装订使用；写成 left=right 只得到对称边距，得不到装订侧加宽的效果。
- **★应用解读（非原文断言）**：开启后 `left`/`right` 应按“内侧（装订侧）/ 外侧”理解，正反页各自对调；它与 `evenAndOddHeaders`（管页眉奇偶）是两个独立开关，别把“奇偶页边距不同”寄望在页眉开关上。
- **判据**：只改了某一节的边距、对开页却没换边 → 没开 `mirrorMargins`；开了却想单节取消 → 做不到。
- **提升层**：工具（settings 级位置 + 对开页互换语义）/ 工作流（书装订双面排版）/ 可复用 Skill（“双面打印装订侧不对”归因）。触发词：mirrorMargins、镜像页边距、对开页、装订线。

## r1369A-3 · 表格行级两件事：`cantSplit` 只保证“整行从新页开始”，`trHeight` 的高度要配 `hRule` 才定得住（来源：Microsoft Learn《cantSplit 元素》《trHeight 元素》《trPr 元素》，2026-12-16 r1369A 实拉；逐串命中 `all contents of a table row shall be rendered on the same page by moving the start of the current row to the start of a new page if necessary` / `If the contents of this table row cannot fit on a single page, then this row shall start on a new page and flow onto multiple pages as necessary` / `If this element is not present, the default behavior is dictated by the setting in the associated table style` / `the table row shall automatically resize its height to the height required by its contents (the equivalent of an hRule value of auto )` / `The resulting table row would be exactly 144 twentieths of a point high` / `can be overridden by individual cell-level properties`；全库 `cantSplit` 0、`trHeight` 0、`hRule` 0，`tblHeader` 3 处为 r1364A-3 的标题行语境、不重叠）

- **★`cantSplit` 是“挪到新页”不是“压缩内容”**：原文 `moving the start of the current row to the start of a new page if necessary`，且内容仍装不下时 `shall start on a new page and flow onto multiple pages as necessary` —— 给超高一页的行加它，换来的是上一页一大块空白。
- **★缺省值不在元素里、在样式里**：原文 `the default behavior is dictated by the setting in the associated table style`；样式层级都没写就“允许拆”。所以“加了 cantSplit 还拆”先查它是否真落进该 `tr` 的 `trPr`，再查表格样式是否把它关掉。
- **★`trHeight` 省略＝按内容自适应**：原文 `automatically resize its height ... (the equivalent of an hRule value of auto)`；固定高度示例写作 `<w:trHeight w:val="144" w:hRule="exact"/>`，只给 `w:val` 不定死高度。
- **★`atLeast` 等其余 `hRule` 取值本页未列**：只据原文落 `auto`/`exact` 两种，其余不补全（避免把“最小高度”写成未核实的枚举）。
- **★行级属性可被单元格级覆盖**：`trPr` 页原文 `can be overridden by individual cell-level properties` —— 行高/间距对不上时先看 `tcPr`。
- **提升层**：工具（行级两属性的真实语义与缺省来源）/ 工作流（长表格防断行、固定行高表单）/ 可复用 Skill（“行还是被拆开”“行高设了没变”归因）。触发词：cantSplit、trHeight、hRule、行不跨页、固定行高。

## r1370A-1 · 页面尺寸 `pgSz`：A4 在规范里是 11907×16839，不是你以为的 11906×16838（来源：Microsoft Learn《PageSize 类（pgSz）》，2026-12-16 r1370A 实拉；逐串命中 `This element specifies the properties (size and orientation) for all pages in the current section` / `must be 11907 twentieths of a point wide (11907 twentieths of a point = 8.269") and 16839 twentieths of a point high` / `Parent Elements sectPr (§17.6.17); sectPr (§17.6.18); sectPr (§17.6.19)`；全库 `pgSz` 1（仅 r1365A 留痕作背景提及、技能正文 0）、`11907` 1（同上）、`orient` 命中均为无关英文词）

- **★A4 的官方示例是 `w:w="11907" w:h="16839"`**：换算 8.269″×11.694″。通行生成器多写 `11906×16838`，两者都落在 A4 的公差内但差 1 twip —— **尺寸校验器不能拿“等于 11906/16838”当判据**，要么按毫米换算取 ±2 twips 容差，要么只校验长宽比与方向。
- **★原文自身有一处笔误**：同一段示例把高度二次写成 `16939 twentieths of a point`，与首现的 `16839` 不符。规范页笔误不当作新数值，只用首现值。
- **★尺寸与方向同处一个元素**：`w:code`＝Printer Paper Code（打印机纸张代码）、`w:orient`＝Page Orientation；三者都在 `pgSz` 上，**换横向不等于只交换 w/h**，`orient` 是独立声明。
- **★逐节独立**：父元素是 `sectPr`（三处 schema 变体），所以同一文档不同节可有不同纸张 —— “第一节横向、后面竖排”是正常的，不是文件损坏。
- **提升层**：工具（尺寸判据与容差）/ 工作流（混合纸张文档的结构检查）/ 可复用 Skill（“页面尺寸校验误报”归因）。触发词：pgSz、页面尺寸、A4、11907、横向页、orient、paperSize。

## r1370A-2 · 页边距六个值：`header`/`footer` 是“页眉到纸边”的距离，不是页边距的一员（来源：Microsoft Learn《PageMargin 类（pgMar）》，2026-12-16 r1370A 实拉；逐串命中 `This element specifies the page margins for all pages in this section` / `<w:pgMar w:header="720" w:bottom="1440" w:top="1440" w:right="1440" w:left="1440"/>` / `This section specifies page margins of 1,440 twentieths of a point (one inch) on all sides` / `Spacing to Top of Header` / `Spacing to Bottom of Footer` / `Page Gutter Spacing`；全库 `pgMar` 0、`gutter` 1（无关上下文））

- **★示例自己就是反例**：它宣称“四边各 1 英寸”，却给出 `header="720"`（0.5″）。说明 `header` 不属于“四边”，而是**页眉顶端到纸张上边的距离**；`footer` 同理是页脚底端到纸张下边的距离。`header` 大于 `top` 时页眉会压进正文区，这正是“页眉盖住第一行”的成因。
- **★六个值都必须给**：`top`/`bottom`/`left`/`right` + `header`/`footer`；只写四边会让页眉页脚按缺省距离落位，Word 里表现为“边距改了、页眉位置没动”。
- **★`gutter` 是独立的第七个量**：原文 `Page Gutter Spacing`，装订线在四边之外另加，不占 `left`/`right` 的额度；与 `mirrorMargins`（对开页互换）配合才是书籍装订的完整写法。
- **★逐节独立**：父元素同为 `sectPr`，页边距可逐节不同；“封面窄边距、正文宽边距”靠分节实现，不靠分页符。
- **提升层**：工具（六值语义与 `header>top` 的表现）/ 工作流（装订/双面排版参数）/ 可复用 Skill（“页眉盖正文”“边距改了页眉没动”归因）。触发词：pgMar、页边距、header 720、装订线、gutter、页眉被压。

## r1370A-3 · 行首标点两个开关默认相反：`kinsoku` 默认开、`topLinePunct` 默认关（来源：Microsoft Learn《kinsoku》《topLinePunct》，2026-12-16 r1370A 实拉；逐串命中 `determine which characters can begin and end each line` / `This property only applies to Simplified Chinese, Traditional Chinese, and Japanese text` / `If this setting is never specified in the style hierarchy, then this property shall be applied` / `applied to the all first and last characters in the paragraph except the first and last character in the paragraph` / `whether punctuation shall be compressed when it appears as the first character in a line` / `then punctuation shall not be compressed in this paragraph, even when it appears at the start of a line`；全库 `kinsoku` 2（r1128B 已落“默认生效”，本轮只并入增量）、`topLinePunct` 0）

- **★增量一：段落的第一个字与最后一个字不受禁则约束**：原文 `except the first and last character in the paragraph`。禁则是**逐行断行时**判定哪些字符不能起行/不能收行，段落首末字由版面本身决定，故允许出现“段落开头就是句号”。
- **★增量二：`kinsoku` 管“能不能起行”，`topLinePunct` 管“起行了之后压不压缩”**，两者阶段不同、不能互相替代；把 `topLinePunct` 打开治不了“句号跑到行首”，那要先查 `kinsoku` 是否被样式层级关掉。
- **★增量三：默认不对称**：`kinsoku` 省略＝**生效**（原文 `then this property shall be applied`），`topLinePunct` 省略＝**不压缩**（原文 `then punctuation shall not be compressed`）。所以新建文档“行首标点有空白”是缺省行为，不是渲染 bug；中文稿要压行首标点须显式 `w:val="on"`。
- **★禁则表是硬清单**：规范页给出简中/繁中/日文/韩文四套“Cannot start a line / Cannot end a line”字符表（如简中不行首 `！），。：；？` 等、不行尾 `（《「【` 等）。要判断某字符是否受约束只能查这些表，不能凭“标点都不该起行”推断 —— 半角 `!` 与全角 `！` 都在表里，但并非所有标点都在。
- **★作用域限于简繁中与日文**：原文 `only applies to ... Simplified Chinese, Traditional Chinese, and Japanese text`；韩文在表里有，但元素描述正文只写了三种语言，落结论时按正文口径。
- **提升层**：工具（两个开关的默认值与阶段分工）/ 工作流（中文排版行首行尾检查）/ 可复用 Skill（“句号跑到行首”“行首标点留白”归因）。触发词：kinsoku、禁则、避头尾、topLinePunct、行首标点、标点压缩。

## r1370A-4 · 网格是节级的，但是否“吃网格”是段落级的：`snapToGrid w:val="off"`（来源：Microsoft Learn《SnapToGrid 类（snapToGrid）》，2026-12-16 r1370A 实拉；逐串命中 `whether the current paragraph should use the document grid lines per page settings defined in the docGrid element` / `If this setting is never specified in the style hierarchy, then the paragraph shall use the document grid to lay out text when a document grid is defined for this document` / `This document grid would effectively specifies that an additional line pitch of 45.6 points must be added to each line` / `zero lines of additional line pitch added` / `Use Document Grid Settings for Inter-Character Spacing`；全库 `snapToGrid` 0、`linePitch` 2（r1128B 节级网格语境，不重叠））

- **★补上 r1128B 的缺口**：`docGrid` 是节级声明（每页多少行/每行多少字），但**每段可以选择不吃**：段落级 `snapToGrid` 为 `off` 时，该段不叠加网格带来的额外行距（原文示例：15 行/页 → 每行额外 45.6 pt；关掉的那段为 `zero`）。所以“同一节里某段行距莫名偏大”第一嫌疑是这个开关，不是段落行距写错。
- **★默认吃网格**：省略且样式层级从未设置时，`use the document grid` —— 只要文档定义了网格，段落默认被网格拉行距。
- **★两处 `snapToGrid` 语义不同**：`pPr` 里的管**行距**（lines per page），`rPr` 里的管**字距**（characters per line，原文 `Use Document Grid Settings for Inter-Character Spacing`）。同名元素不能按“一回事”处理，改行距要动 `pPr` 那个。
- **★原文示例的段序有笔误**：示例文字把“关掉开关的那段”写成 paragraph two 加了 45.6、paragraph one 为 0，与代码块（第一段 `off`）相反；按代码块读，不按叙述读。
- **提升层**：工具（段落级退网格开关与两处同名元素分工）/ 工作流（中文模板行距异常排查）/ 可复用 Skill（“网格行距只在某几段生效”归因）。触发词：snapToGrid、文档网格、每页行数、行距异常、docGrid。
