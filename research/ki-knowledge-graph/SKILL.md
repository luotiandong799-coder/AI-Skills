---
name: ki-knowledge-graph
version: 1.1.7
description: 基于 GraphRAG（实体关系抽取→Leiden 社区→分层摘要）与 LightRAG 构建多文档知识图谱并做多跳问答与全局归纳。适用：大规模语料关系推理、跨文档主题综合或选型图谱 vs 向量。不适用：单点事实或模糊查文件（转 local-semantic-search）。
module: KI
modules: KI,CI
---

# KI · 知识图谱 / GraphRAG（Knowledge Intelligence）

> 本技能覆盖 Personal AI OS 13 模块中 **KI（知识智能）** 的图谱侧。与 `research/local-semantic-search`（向量检索）互补：向量管"点查/模糊匹配"，图谱管"多跳/跨文档/全局归纳"。
> 方法论实拉自 2026-11-07 WebSearch（真实可核验）：aiwiki.ai/wiki/knowledge-graph（GraphRAG 四阶段/Leiden）、lightrag.github.io（双层检索/增量/去重）、callsphere.ai（GraphRAG vs LightRAG 成本/决策树/坑）、bloss0m.com（query policy/local-global 分工）、lup.lub.lu.se（KG 三元组/LightRAG keyword 双层）。

## 一、何时用（Graph vs Vector 判据）

| 问题形态 | 选 | 理由 |
|---|---|---|
| 单点事实 / 模糊语义匹配（"合同里付款条款是什么"） | **向量 RAG** | 就近块检索最快最省 |
| 跨文档多跳（"这个人→公司→投资人→竞品"链路） | **图谱** | 沿实体关系遍历，块检索拼不出 |
| 全局主题归纳（"这 5000 条评论的主导主题"） | **图谱（GraphRAG global）** | 社区摘要 map-reduce，向量只能取最近邻 |
| 实体约束查询（"X 是否在 Y 的网络内"） | **图谱** | 结构化约束遍历 |
| 混合（多数生产栈） | **向量+图谱，按 query 类型路由** | 各取所长 |

**判据**：需要"跨整份语料归纳"或"多跳关系推理"才上图谱；纯点查上图谱是过度工程。

## 二、GraphRAG 四阶段流水线（Microsoft 路线）

1. **索引（Indexing）**：文档分块 → LLM 抽取（subject, predicate, object）三元组 + 实体描述；实体按嵌入相似度**去重**；边按共现加权。
2. **社区检测**：用 **Leiden 算法**把图划分成密集连通社区（典型语料几十到几百个社区）。
3. **分层摘要**：LLM 为每个社区生成多抽象层级摘要（粗到细的语料地图）。
4. **查询**：全局问题 → 每个社区摘要各出部分答案 → 再 reduce 成总结；局部问题 → 取实体邻域。

**代价**：索引阶段每块多次 LLM 调用，全量 GraphRAG 成本高（实拉：1M token 约 $20–40 @gpt-4o）。

## 三、LightRAG（低成本替代）

- 保留实体/关系抽取，**砍掉昂贵的社区摘要**，改用**双层检索**：低层关键词（具体实体/术语）→ 匹配实体嵌入取邻域；高层关键词（抽象主题）→ 匹配关系嵌入取主题连接；两路合并 + 图扩展。
- 实体/关系各自嵌入，并带 **provenance 回链**到源块（需要原文时可回溯，不必整块检索）。
- **增量更新**：新文档走同样抽取→与旧图合并节点/边，不重建全图。
- 成本对比（实拉）：LightRAG ~$0.50 vs GraphRAG $20–40 / 1M token，质量相当或更好。

## 四、查询策略（当 query policy，不是全局开关）

- GraphRAG：`local`（实体展开）/ `global`（社区摘要 map-reduce）/ `drift`（逐步探索）。
- LightRAG：`naive` / `hybrid`（低+高层关键词）/ `mix`（图上短描述 + 回链原始 chunks）。
- **铁律**：GraphRAG 的 global ≠ "更大的 local"；extractive 精确定值问答用 local/hybrid，别用 global 吃掉细节。

## 五、坑与护栏

- **实体漂移**：同一人变 3 个实体（"Sagar S"/"Sagar Shankaran"）→ 用嵌入 + 别名规则做实体消解（resolution）。
- **陈旧图**：重建贵 → 用增量更新或接受每日刷新；标注图的新鲜度。
- **索引成本**：先小规模试，优先 LightRAG；只在必须社区级推理时才上全量 GraphRAG。
- **问题形态错配**：graph 强在 global/多跳，vector 强在点查；别拿错工具。
- **图不完整**：KG 天生不完整，缺边会导致错误推断；关键结论须回溯源块核验（provenance 回链）。
- **抽取提示词定生死**：实体/关系抽取 prompt 钉死并版本化，它决定整图质量。

## 六、与 OS 协作

- 检索选型与预算 → **CI**（`wb-context-compressor` 的检索降级链）。
- 图谱上的概率/趋势推断 → 委派 **PDI**（`meta/pdi-forecasting`）。
- 图谱结论的事实核验 → **VI**（`engineering/vi-fact-verification`）。
- 图规模大、需分治构建 → **OI/EI** 编排多步抽取流水线。

## 七、来源（2026-11-07 实拉）

- GraphRAG 四阶段 / Leiden / 分层摘要 / global map-reduce：aiwiki.ai/wiki/knowledge-graph
- LightRAG 双层检索 / 增量更新 / 去重 / provenance：lightrag.github.io
- GraphRAG vs LightRAG 成本与决策树 / 实体漂移 / 陈旧图 / 问题形态：callsphere.ai/blog/vw6g-microsoft-graphrag-knowledge-graph-2026
- query policy（local/global/hybrid/mix）非全局开关：bloss0m.com/blog/101-unified-knowledge-graph-rag
- KG 三元组 / LightRAG keyword 双层 / 与向量混合：lup.lub.lu.se/student-papers/record/9239602
## r712C 下沉：建图的三级取证与边级置信——确定性优先、LLM 只碰语义层（来源：GitHub `Graphify-Labs/graphify`·`docs/how-it-works.md` 5,903B + `docs/node-summaries-rfc.md` + `docs/superpowers/specs/2026-05-04-incremental-updates-dedup-design.md`，★144k，2026-11-08 一手实拉）

- **三级取证，按成本从零到贵**：**Pass 1** 用 Tree-sitter 抽类/函数/import/调用图/注释，**纯本地零 API 成本**；**Pass 2** 音视频本地转写（faster-whisper），转写 prompt 用已建图里的 top god nodes 做领域偏置，转写结果缓存；**Pass 3** 只有文档/论文/图片/转写文本才交给 LLM 子代理并行抽 nodes/edges。→ 判据：**代码不进 LLM 语义抽取**——把"结构化能拿到的"交给解析器，把"只有语义能拿到的"才花钱；纯代码语料整个 Pass 3 跳过。
- **每条边必须带取证等级，不许一律平等**：`EXTRACTED`（源码里直接可见：调用/import，置信恒 1.0）/ `INFERRED`（模型推断，带 0–1 分）/ `AMBIGUOUS`（不确定，进报告待人工复核）。INFERRED 用**离散档**而非连续小数：0.95 近确定（显式跨文件引用且目标唯一）/ 0.85 强证据（命名+上下文吻合）/ 0.75 合理（有上下文但不显式）/ 0.65 弱（仅命名相似）/ 0.55 推测。
- **重复证据不丢，压到 `also_seen`**：同一对节点同一关系的多次发现，边只保留**置信最高**的那份，其余每次的 confidence/score/source_file/location 依弱到强列进 `also_seen`。→ 判据：**去重不等于删证据**——保留"还有谁这么说过"，才能事后判断这条边是不是同一来源反复自证。
- **增量靠内容哈希，不靠时间戳**：每个文件按内容 SHA256 指纹，重跑只处理新增/改动文件，缓存落在 `graphify-out/cache/`。→ 判据：**时间戳会骗人（重新 checkout、touch 都改 mtime），内容哈希不会**。
- **结构本身就是相似度信号**：社区发现用 Leiden 按边密度聚类，模型抽出的 `semantically_similar_to` 边直接参与聚类，**不另建 embedding 与向量库**。→ 判据：小语料（6 文件）图的价值是结构清晰不是压缩，语料越大 token 收益才复利（52 文件实测 71.5×）。

## r1115A · 多 agent 共享知识：按写入者分图、按断言记出处、摘要与增量分家（来源：W3C PROV-O、W3C RDF 1.1 Concepts、Microsoft GraphRAG 文档与论文、LightRAG 论文、CrewAI Knowledge，2026-12-06 实拉）

- **★多个 agent 写同一张图 = 无法回滚、无法追责**：RDF dataset 由「一个 default graph + 零或多个 named graph」组成，图名在数据集内唯一，可整图替换或合并。给每个 agent（或每次任务）一个 named graph，冲突时按图回滚，不污染他人写入。→ 判据：**写入前先确定 graph name，共享图谱的写权限按图分配**；只有一个大图时，"谁改的"只能靠日志猜。**提升层**：工具 / 工作流。
- **★出处要能表达"委托链"**：PROV-O 的三个起点类是 Entity / Activity / Agent，用 `wasGeneratedBy`（谁生成）、`wasAttributedTo`（归谁）、`actedOnBehalfOf`（代表谁）串链。A 委托 B 写入时，只记 B 不够，要记 B `actedOnBehalfOf` A。→ 判据：**每条断言至少记 who / when / derived-from；委托写入记两跳**，否则冲突时不知道是谁授权的。**提升层**：模型 / 工具。
- **★社区摘要适合"全局归纳"，不适合高频写入**：GraphRAG 在索引期预生成社区摘要，查询时每个摘要出部分答案再汇总，适合百万 token 级的全局性问题；但语料持续更新会让摘要变陈旧。多 agent 持续写入用 LightRAG 式增量（图结构 + 向量、双层检索、增量更新算法），并接受"摘要按周期重建"。→ 判据：**写入频率高于摘要重建周期时，不要承诺"全局视图实时"**。**提升层**：模型 / 工作流。
- **★共享层与私有层分开**：CrewAI 的 crew-level 与 agent-level 知识各用独立 collection，agent 同时读两层，但私有知识不会广播给全队。→ 判据：**默认只下发角色所需，共享层只放"所有人都该知道"的规则与事实**；把全量知识灌给每个 agent 是信息泄露 + 上下文浪费。**提升层**：工作流 / 可复用 Skill。
- **★冲突不静默覆盖**：同一 (subject, predicate) 出现多值时，保留多值 + 各自 provenance + 时间，查询按信任或时间选；`last-write-wins` 会丢掉"谁在什么时候说过不同的话"。→ 判据：**合并前先做实体消歧（canonical ID + alias），冲突条目进待裁决队列**，不自动抹平。**提升层**：工具。

**判非**：本技能原有 GraphRAG 四阶段、LightRAG 增量、实体漂移与 r712C 的"边级取证/also_seen/内容哈希"是**单条抽取流水线**的证据治理；本节新增的是**多写入者并发**场景——写隔离、委托链、共享/私有分层、冲突裁决，重叠 <40%。


## §r1485B · 渐进摘要 Progressive summarization：按复用次数分层蒸馏（KI · 2026-12-20 实拉，Forte2017/2022+mindly+websnips+barside ≥4 独立域一手，3 独点；全文 `references/r1485B_渐进摘要.md`）

**★独点1 · 分层不替换**：L0 原始捕获→L1 加粗最重句→L2 在高亮里再高亮→L3 用自己的话写执行摘要→L5 remix 成自己的产出；每层是下层的门，原文始终保留。Forte CODE 的 Distill 步。判据：同一笔记 5 秒速览与 5 分钟精读都能满足，且不丢细节。
**★独点2 · 机会主义触发**：只在真正复用一篇笔记时加一层，从不给没用的笔记预先压缩（「没再打开就永远停在 L1」是设计生效不是失败）。与单次高亮对比：Dunlosky 2013 把高亮/重读评为十法中的「低效用」，分层摘要强制深层语义加工(Craik & Lockhart 1972 加工层次)。判据：蒸馏在**用的时候(in context)** 做，不搞「蒸馏日」批量处理。
**★独点3 · 边界与知识图谱分工**：压缩过度失上下文(回头不知加粗词指什么)、压缩不足等于没压(一半都加粗则无突出)；约 10-15% 高价值笔记才需到 L3。与既有 GraphRAG/社区摘要分工——那些管**图谱化与多写入者并发**，本条管**单篇笔记的分层蒸馏节奏**。判据：知识条目按被复用次数决定是否精炼。
- 来源：Tiago Forte 2017-12-27《Progressive Summarization》Forte Labs + 2022《Building a Second Brain》Distill 步 · Mindly · WebSnips(引 Dunlosky 2013/Craik&Lockhart 1972) · Barside。均 2026-12-20。
- 判重五重锁：全库 `progressive summarization` 6、`渐进摘要` 1(泛)，ki-knowledge-graph 正文无此节；module-memory KI/co-learn 0 专节。四态=增，豆包自留地 0 落地。触发词：渐进摘要、progressive summarization、Tiago Forte、CODE、分层蒸馏、机会主义压缩、第二大脑。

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
- **r1610A-3** 可验证知识库硬门槛：observations[] 每条必须 source_url+具体 locator（Table/Section/Fig./PR）、证据分 T1–T5、尺度区间显式；requires/synergizes_with/conflicts_with/evolved_from 四类有向边编译 SQLite+graph.json，机检 0 孤立节点/0 时间倒置/0 不对称冲突（来源：Sudhendra/pretrain-index README.md 2,653 字符，2026-12-25 r1610-A 实拉；逐串命中 `Schema-enforced provenance` / `Honest epistemic tiers` / `asymmetric conflicts` / `chronology inversions`）→ 全文见 `references/knowledge-base.md` §r1610A-3；本行仅留路由。

## r1614C-1 · 可并行演化的活知识库：一 entry 一文件、生成物禁手改、按 PR 差异做活引文校验、负结果与退役走一等入口（全文见 `references/knowledge-base.md` §r1614C-1；提升层：工作流／工具）
- 要点：一个条目一个 Markdown 文件，只改相关 entry，`.generated/` 与 `SOURCES.md` 由编译生成绝不手改（零合并冲突）；只有“新机制”才开新文件，后续消融/新尺度复现/失败迁移/新采用一律先搜再追加 `observations[]`（10 行 patch 是默认路径）。失败消融、架构回退、尺度反转与回归是一等公民，标 `outcome: negative|mixed`；被替代的旧技术不删，用 `status: active|superseded|historical|contested` + `last_verified`，易腐链接加 `archive_url`。CI 对变更文件做**差异范围活引文校验**（arXiv ID+标题、DOI/HTTP 真查）并机检图不变量（含传递 requires↔conflicts 矛盾、别名冲突为 0）。
