# 知识库（Knowledge Base）

## r1525B-2 · 时间归属四律：文件名日期不是事实日期、相对表达按文档日期解析、无日期就留空、精度可停在年月（来源：docs.openclaw.ai `plugins/knowledge/scribes`，2026-12-22 r1525B 实拉；逐串命中 `A daily note's filename dates the note, not its facts, unless the text says so` / `relative expressions resolve against the note's date, not the import date` / `Explicit event dates take precedence, and undated facts stay undated` / `Occurrence dates can stay at year or month precision` / `a deadline without a known day stays in the claim's words` / `a file with an unresolved proposed date stays pending for the next import` / `The saved time identifies the source, not the date of the event`）

- **★文件名/保存时间只证明"这份文件是什么时候的"，不证明"事情发生在什么时候"**：日记文件名是笔记日期，保存时间是来源时间；两者都不能顶替事件发生时间。→ 判据：把"导入时间"写进"发生时间"字段，是最常见也最难回滚的一类脏数据。
- **★相对表达按文档自身日期解析，不按导入日期**：文档里写"上周三"，基准是那份文档的日期；显式写明的日期优先于任何推断。
- **★无日期就留空，允许粗粒度**：没有日期的事实保持无日期；发生日期可只到年或月；截止期限若不知道具体哪天，就保留当事人的原话，别替它造一个日子。
- **★解析不出就挂着，别硬填**：日期提案未解决的文档保持待处理，留给下一次导入，而不是先塞一个猜测值。→ 判据：宁可一条待办挂着，也不要一条编出来的时间线。
- **判重**：库内 `文件名日期` · `相对表达` · `时间归属` 均 0；与 §r1521C-1（检测分数证据边界）不同轴——那条管"分数能证明什么"，本条管"时间能证明什么"。**提升层**：工作流（导入的日期处理）／可复用 Skill（四条日期规则清单）。触发词：日期归属、文件名日期、相对时间、无日期、精度到月、待处理。

## r1525C-2 · 时间字段的空值纪律与区间语义：未知就省略、有效期左闭右开、过期自动离场，而"发生日期/截止日期"不参与生命周期（来源：docs.openclaw.ai `plugins/knowledge/records-and-ontology`，2026-12-22 r1525C 实拉；逐串命中 `Unknown values must be omitted, not empty strings` / `inclusive start and exclusive end` / `expired, not-yet-valid, and ended assertions leave active lookup, search, and connections` / `occurrence and due dates do not affect` / `UTC instant after which the assertion leaves active results` / `Never schedules work` / `The UI shows it as \"Saved by\"` / `Source and speaker attribution are separate`）

- **★未知值必须省略，不能写空字符串**：`""` 会被读成"已知且为空"，与"不知道"是两种语义。→ 判据：字段校验里把空串当缺失，等价于给数据编了一个假值。
- **★有效期是左闭右开区间**：`valid_from` 含、`valid_to` 不含；另有一个 UTC 时刻 `expires_at` 决定断言何时离开活跃结果。过期、未生效、已结束的断言自动退出检索与连接，**不需要人来清理**。
- **★四类日期各管各的**：发生时间（事件何时发生）、有效期（断言何时成立）、截止时间（谁的期限，**永不用于排程**）、失效时刻。混成一个 `date` 字段，后面所有查询都会错。
- **★署名三态要分开**：agent 保存当前版本才带 "Saved by"；运营手工保存、外部编辑、导入都没有署名。**来源归属与说话人归属是两件事**，不能互相顶替。
- **判重**：库内 `空值纪律` · `左闭右开` · `Saved by` 均 0；与 §r1525B-2（日期归属四律）分工——那条管"这个日期属于谁"，本条管"没有日期怎么办、有效期怎么算"。**提升层**：工作流（记录/字段设计）／可复用 Skill（时间字段四问）。触发词：空值、有效区间、过期离场、occurrence、expires_at、Saved by。

## r1528A-3 · 遗忘的"整条移除"语义与执行顺序（在 §r1524C-1 验收线之上只补增量）

前置：可清范围五类残留、空预览不是证明、curated 文件牵连、按 agent 分别复核、先核对会话 ID——已在 §r1524C-1，不重复。本条只补删除**语义与顺序**：

- **★命中任一来源就整条删，拒绝做"减法"**：`A tracked entry with any selected origin is removed whole, even when it also has unselected origins`；系统明确不会让模型把某人的贡献从合并文本里减出来（`does not ask a model to subtract one person's contribution from merged prose`）。→ 判据：**要能按人删，就得写入时按来源分条**；先合成一段散文、再想事后剥离，物理上做不到。
- **★没有 origin 行就没有血缘删除**：`No origin row means no lineage-based deletion`——手写笔记、agent 直改、血缘机制上线前入库的内容都删不掉，只能靠精确引用或整篇 scrub；事后补录**不会**追溯补血缘。→ 判据：入库那一刻没记来源，等于放弃了日后按来源删除的能力。
- **★顺序是"先写遗忘标记 → 再删产物 → 索引发布前再查一次"**：`Indexing checks again before publishing chunks`，这样删之前生成好的索引结果无法把数据复活；preview 是从当前状态现算的、不是存档的删除计划（`computed from current state, not saved as a deletion plan`），敏感清理要先暂停直写与外部写入再重跑 preview。重复 purge 不会解除排除——遗忘是粘性的。
- **与 §r1115A 分工**：那条管"写进来时按断言记出处"，本条管"删出去时按出处删、删不掉要如实承认"。
- **提升层**：工作流（入库即分源的记录设计）／可复用 Skill（删除三段式执行顺序）。

来源：docs.openclaw.ai `concepts/memory-provenance`（256,896 B，2026-12-22 r1528A 重拉，英文串逐字命中）。

## r1529A-3 · 索引分块的两个细节：标题块并到下文、带召回标注的标题独立；以及检索的硬上限与"永久降级"

- **纯标题不单独占检索位**：内置引擎给 Markdown 建索引时，把"仅标题"的块**附到紧随其后的正文块上**（`attaches a heading-only chunk to the following content chunk`），既避免短标题独自占掉结果名额，又保住章节上下文与源行号；末尾没有正文的标题仍可被搜到；标题本身已被切开的分片保留原碎片。→ 判据：索引里出现"只返回一个标题、点进去没内容"的结果，就是没做这一步。
- **带召回标注的标题例外**：自带作用域/触发词/重要性的标题**保持独立**，不被并进正文——否则它的 project scope、triggers、importance 会被正文块吞掉。
- **查询侧硬上限写死**：单次查询 ≤4,096 UTF-16 代码单元、≤128 个词，返回 ≤200 条，每条片段 ≤700 字符；超限在检索前就报可操作错误，而不是截断后静默返回。
- **嵌入端点不可用要"一次性永久降级"，不是每次重试**：首次嵌入请求返回 404/405/501 即判定该端点无嵌入能力，**记录该端点+模型**、只记一条告警，之后（含后续进程）直接走关键词检索、不再发嵌入请求。→ 判据：每次启动都白白试一次嵌入=每次多一轮延迟；正确做法是把"此路不通"持久化。
- **结构变更后旧索引自动重建一次**：分块规则升级后，既有内置索引在下次正常搜索/同步时自动重建，无需改配置或 `--force`；重建未完成期间关键词检索仍可用（优雅降级）。
- 与 §r1528C-2 分工：那条管"看视频怎么抽帧"，本条管"给知识库建索引时块怎么切、检索硬顶怎么定、坏端点怎么退"。
