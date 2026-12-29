---
name: local-semantic-search
description: 在本机按语义意图检索文件、PDF、笔记、历史记录与图文关联（本地向量模型离线可跑）。适用：按意思搜我的资料、找之前某文档或跨目录关联检索。不适用：精确文件名/正则检索（用原生 Glob/Grep）或联网全网搜索（转 agent-reach）。
version: 1.15.2
module: KI
modules: KI
---

# local-semantic-search（本地语义搜索）

定位：信息检索层。源自 DeepLearning.AI「Local Semantic Search」模块。

## 一、与关键词搜索的区别

- 关键词搜索：匹配字面（Glob/Grep 已够用，不重复造）。
- 语义搜索：理解「用户真正想要什么」，把「讲过物联网安全的内容」映射到具体笔记/对话/PDF，即使标题没这几个字。

## 二、流程

```
用户需求（自然语言）
  → 解析真实意图（主题/时间/类型/相关人）
  → 选检索面（本地文件 / PDF / 记忆日志 / 历史对话 / 归档）
  → 语义召回候选
  → 按相关度排序 + 给出出处
  → 关联扩展（同主题的其他资料）
```

## 三、安全与边界（硬规则）

- **默认限制目录**：只允许在用户显式授权的目录检索（如 ph_ksmpv8na420u、工作文档目录），不扫系统盘/其他用户目录。
- **扫描前必须授权**：首次检索某目录先问用户，不静默全盘爬。
- **不读取隐私文件**：密钥、cookie、token、私人聊天不在检索与索引范围。
- **支持删除索引**：用户可随时清除已建索引；索引不含原文外发。
- **结果可溯源**：每条命中必须带文件路径/时间，便于用户复核，不凭空生成「我找到了」。

## 四、验收

能给「之前讲过 X 的那份资料在哪」一个带出处路径的答案；找不到时直说「无匹配」，不拼凑。

## 五、多路召回融合（RRF · 2026-11-08 实拉加厚）

> 本机语义检索已有 `_tools/semantic_search.py`（向量）与 Glob/Grep（字面）。当两路召回都要用、分数又不可比时，按本节融合。

### 5.1 用秩不用分数，异构相关性免调参
- 官方原文逐字："Reciprocal rank fusion (RRF) is a method for combining multiple result sets with **different relevance indicators** into a single result set. **RRF requires no tuning**, and the different relevance indicators **do not have to be related to each other** to achieve high-quality results."
- 公式（官方）：`score = Σ_q 1 / (k + rank(result(q), d))`，rank 从 1 起；k 为 ranking constant。
- 判据：① BM25 分数与余弦距离**量纲不同**，不要试图归一化到同一尺度再相加——直接换成「名次倒数」求和；② 融合至少需 **2 个子检索器**，且各子检索器**等权**（"Each child retriever carries an equal weight"）；③ 支持多 standard 检索器组合（BM25 + ELSER/稀疏向量），不必强依赖 kNN。

### 5.2 两根独立旋钮，默认值跨版本漂移
| 参数 | 含义 | 默认值（按版本） |
|---|---|---|
| `rank_constant` (k) | 越大 ⇒ 低排名文档对最终排序影响越大；须 ≥1 | **60**（三版一致） |
| `rank_window_size` / 旧 `window_size` | 每个子检索器参与融合的候选池深度；越大越准越慢；须 ≥ `size` 且 ≥1 | 8.8：**100** · 8.18：**10** · current：**= size** |
- 官方：`k` 大于窗口时结果**截断到窗口**，`k` 小于窗口时取 `k`；最终融合集再剪到 `size`。
- 判据：① 融合窗口是**独立于返回条数**的旋钮，窗口设得比 `size` 小会把「只在某一路长尾出现」的正确文档直接排除在融合之外，且不会报错；② 8.8 用 `rank.rrf` + `window_size`，current 用 `retriever.rrf` + `rank_window_size`，**同一算法跨版本参数名与默认值都变** ⇒ 抄旧文档配置会静默配错，落配置前先核对实际版本文档。

### 5.3 融合后排序键改变，且有显式不支持清单
- 8.8 官方全文示例：RRF 结果 `_score: null`，"we instead use **_rank** to show our top-ranked documents"；current 版 `rrf` retriever **不支持 `scroll` / `sort` / `rescore`**，使用即抛异常。
- 官方："It is best to avoid providing a point in time as part of the request, as RRF creates one internally that is shared by all sub-retrievers to ensure consistent results."
- 判据：① **融合后的分数不能当相关性置信度用**（不同路的原始分数不可比，融合分只是名次函数），需要置信度就回到各子检索器自己的分数；② 不支持项是**抛异常**而非静默降级 ⇒ 把 `sort` 挂在融合查询上是配置错误，不是「排序没生效」；③ 一致性由内部共享 PIT 保证，外部再传 PIT 反而破坏这一保证；④ 融合结果要保留「命中了哪几路」的来源标记，便于溯源（本机语义搜索的「结果可溯源」硬规则）。

## 六、来源（本轮独立实拉，2026-11-08）
- Elasticsearch Reference **current**《Reciprocal rank fusion》一手全文 WebFetch 逐字核验（公式 / 等权 / 默认值 / 不支持清单 / PIT / `_rank`）→ https://www.elastic.co/guide/en/elasticsearch/reference/current/rrf.html
- Elasticsearch **8.8** rrf（`rank.rrf` + `window_size` 默认 100、`_score: null`）→ https://www.elastic.co/guide/en/elasticsearch/reference/8.8/rrf.html
- Elasticsearch **8.18** rrf（`rank_window_size` 默认 10，证实版本漂移）→ https://elastic.co/guide/en/elasticsearch/reference/8.18/rrf.html
- 腾讯云 ES《Hybrid Search (RRF Fusion Ranking)》（rank_constant 60 / 窗口默认 100 / 8.16 `rank_fusion` 与 weight 加权）→ https://indonesia.tencentcloud.com/document/product/845/82242
- 判非登记：`knowledge-governance/SKILL.md:226` 已提「RRF 或 LLM reranker 融合」一句，**未给公式/参数/默认漂移/能力面** ⇒ 本轮为参数族与工程判据净新增，非重复。


## 七、判定池偏差与索引新鲜度（2026-11-11 r736A 独立实拉 · KI）

> 与 §五 RRF 的分工：§五管「多路结果怎么融合成一个排序」；本节管「这个排序的分数本身可不可信」与「刚写进去的资料为什么查不到」。两条轴正交，结论不复用。与 `engineering/wb-agent-evaluation` r702B「Precision@5/nDCG@5 只在判定池内有效」分工：那条是一句判非登记，本节给出可量化的 Hole@10、补标实验、二元退化与冷索引刷新机制。

### r736A-1 ★未判定 ≠ 不相关：评测集本身带着建池检索器的偏见

- BEIR（arXiv 2104.08663v4）§6 逐字：「it is impossible to manually annotate the relevance for all (query, document)-pairs. Instead, existing retrieval methods are used to get a pool of candidate documents which are then marked for their relevance. **All other unseen documents are assumed to be irrelevant.**」「A new retrieval system might retrieve vastly different results than the system used for the annotation. **These hits are automatically assumed to be irrelevant.**」
- 量化实证（Table 4，TREC-COVID Hole@10 = 各系统 top-10 中标注员没见过的比例）：BM25 **6.4%** / docT5query **2.8%**，而稠密检索 ANCE **14.4%** / TAS-B **31.8%**；人工补标 980 对 query-doc 后，docT5query 0.713→0.714 几乎不动，ANCE **0.654→0.735**（从略低于 BM25 变成领先 6.7 分），ColBERT 0.677→0.735。论文结论：「Better datasets, that use **diverse pooling strategies**, are needed for a fair evaluation of retrieval approaches.」
- 判据：① 换召回策略/换 embedding/加语义检索之后，**不能拿旧 qrels 的 nDCG 直接判优劣**——新系统命中越多「池外文档」，被系统性低估越多；② 评测报告必须带 **Hole@10 或等价的未判定率**，且判定池要覆盖所有参评系统的 top-k；③ 本机自建小评测集若只用当前一路（如字面 Grep）产出候选，等于把「字面偏见」固化进标尺，须至少混入向量路/人工补标；④ 与 §三「结果可溯源」互补：溯源证明命中来自哪，本节证明「没命中」不等于「不存在」。

### r736A-2 ★二元判定 + 跨库宏平均：一个总分同时抹平两种差异

- BEIR 18 个数据集的相关形态差异极大（NQ 每 query 单篇相关 vs TREC-COVID 上百篇），故 recall@10 不可跨库比较，headline 取 nDCG@10 按 query 的 ideal DCG 归一化；但标签是**二元**相关，nDCG 设计的 graded relevance 退化为同权——「全面回答」与「顺带提一个词」拿同样分。18 集宏平均把不同任务等权相加，会掩盖单域（生物医学/短 query）的严重崩塌。ZeroEntropy 用 0–10 三评委重标 28 个 MTEB 检索集后排行榜明显重排（商业机构立场，仅作现象佐证，不当方法论源）。
- 判据：① **分库分桶报分**，禁止只报一个平均 nDCG 当上线依据；② 报分同时声明判定粒度（binary / graded）与每 query 相关篇数分布；③ 单库内比较优先用同题集配对检验，而非跨库均值；④ 与前条合起来是「评测有效性双门」：先看判定池覆不覆盖，再看指标配不配题型。与 `engineering/wb-agent-evaluation` r735A 的 SRM（实验分流是否可信）分工：那边管对照组有没有被污染，本节管标尺本身认不认得新答案。

### r736A-3 ★可查 ≠ 已落盘，且冷索引不会自动变新鲜

- Elastic 官方《Near real-time search》逐字：「A refresh makes all operations performed on an index since the last refresh **available for search**.」新段先写进 filesystem cache 并打开即可被搜，**没有 fsync**；持久化由 flush / translog 承担（2.x《Making Changes Persistent》逐字：「we still need to do full commits regularly to make sure that we can recover from failure」「The translog provides a persistent record of all operations that have not yet been flushed to disk」）。current 文档另给一条易漏条件：「By default, Elasticsearch periodically refreshes indices every second, **but only on indices that have received one search request or more in the last 30 seconds**.」
- 判据：① 「刚写入查不到」有**两个独立成因**——尚未 refresh（可见性）与冷索引压根没在自动刷新（30 秒无搜索），不要把两者都当成写入失败；② 验收要**分两点**：可检索（显式 `_refresh` / `?refresh`）与可恢复（flush / translog / 快照），通过前者不等于通过后者；③ 批量重建索引时可临时 `refresh_interval: -1` 提速，但**完成必须显式恢复并 refresh**，否则索引长期不可见；④ 本机语义检索同理：增量建库后先核「索引时间戳 + 条目数 + 一次抽样查询」三件套，不要凭「写入脚本 exit 0」宣布索引新鲜。

**提升层**：可复用 Skill（检索评测有效性）/ 工作流（索引重建验收链）。触发词：Hole@10、判定池、diverse pooling、标注选择偏差、未判定即不相关、补标、二元标签退化、graded relevance、宏平均掩盖、nDCG@10、可查不等于落盘、refresh vs flush、translog、30 秒冷索引、refresh_interval -1、索引新鲜度。

### r736A 来源与判非（独立实拉，2026-11-11）

- arXiv 2104.08663v4《BEIR: A Heterogenous Benchmark for Zero-shot Evaluation of Information Retrieval Models》§6 全文 HTML 一手 WebFetch 200 逐字（提交 2021-04-17 / v4 2021-10-21，NeurIPS 2021 Datasets & Benchmarks）→ https://arxiv.org/html/2104.08663v4 ；摘要页 → https://arxiv.org/abs/2104.08663
- Elastic Docs current《Near real-time search》一手 WebFetch 200 逐字 → https://www.elastic.co/docs/manage-data/data-store/near-real-time-search
- Elastic 2.x《Making Changes Persistent》(translog) 与《Near Real-Time Search》→ https://www.elastic.co/guide/en/elasticsearch/guide/2.x/translog.html · https://www.elastic.co/guide/en/elasticsearch/guide/2.x/near-real-time.html （**2.x 已 EOL 文档，官方页自带警告**；仅用于 refresh/flush 机制说明，参数默认值以 current 为准）
- ChrisWirz《A review of BEIR》→ https://www.chriswirz.com/natural-language-processing/beir-a-heterogeneous-benchmark-for-zero-shot-evaluation-of-information-retrieval/index.html （独立域交叉：512 word-pieces 截断、多数模型共用 MS MARCO 训练数据、跨库等权平均的混淆）
- zeroentropy.dev《BEIR Benchmark》→ https://zeroentropy.dev/concepts/beir-benchmark/ （商业rerank厂商，binary-label 重排现象仅作佐证，**立场已登记**）
- CSDN BEIR 中文译解 → https://blog.csdn.net/zag666/article/details/128336349 （中文交叉，非一手）
- 判重：`Hole@10` / `annotation selection bias` / `graded relevance` / `macro-average` / `near real-time` / `translog` 全库 SKILL.md **0 命中**；`nDCG` 4 命中均为指标名列举或 reranker 选型（`wb-context-compressor`、`wb-agent-evaluation` r702B、`wb-execute-discipline`），无判定池偏差机制；`refresh_interval` 唯一命中在 `agent/agent-guild` 讲的是缓存过期（同名不同义）；`fsync` 唯一命中在 `wb-execute-discipline` 讲 checkpoint 崩溃安全写（豆包自留地，WB 0 落地）。⇒ 净新，取「优＝加厚现有」不新建。
- 未采纳：BEIR 的模型优劣结论（会过时）；2.x 的具体默认参数（以 current 为准）；ZeroEntropy 自家 leaderboard 排名（商业立场）。r735A 的 SRM / r702B 的判定池一句 / r732A 的 RRF 参数族结论一律不复用。
## 四、分块 chunking：先定边界与可追溯性，再谈块大小（r795G 独立实拉 2026-11-22，≥2 独立域一手交叉，3 独点）

§五 RRF 管「多路召回怎么融」，本章管**入库前怎么切**：切错了检索再强也补不回，三个可机检口径——语义边界、small-to-big 块 ID、late chunking 的处理顺序。

**独点1** 边界判据：切分按 `\n\n → \n → 句末标点 → 词` 递归，尽量让段落/句子/词成块；出现 `text[i:i+N]` 纯字符硬切，且块内指代（其/it/its）的先行词落到相邻块 → 判语义边界破坏。LangChain 官方逐字：递归切分「trying to keep all paragraphs (and then sentences, and then words) together as long as possible」；`chunk_overlap` 用来缓解跨块信息丢失。中文须扩展 `。`，`\u200b` 等分隔符。

**独点2** small-to-big 判据：每个子块带 `chunk_id` 与 `parent_node_id`；命中子块后按 `parent_node_id` 从 docstore 取父块喂生成器；验收断言 `sub.parent_id==parent.node_id`，输出能回溯 `doc_id + offset`。LlamaIndex 默认三层 2048/512/128，索引与检索只在叶节点，父块从 docstore 取。

**独点3** late chunking 判据：顺序必须是「整文一次长上下文编码 → 按 token 边界切 hidden states → 各块 mean pooling」；代码里出现「先 split_text 再逐块 embed」即判非 late chunking，边界 cue 只用于 pooling span。论文逐字：先 embed all tokens，「chunking applied after the transformer model and just before mean pooling」。

- **判重：`chunking`/`分块` 命中多在非本体的 context 压缩技能（豆包自留地 WB 0 落地）与文档读取技能；本技能 §一–§七 0 专节；与 §五 RRF、§七 判定池偏差分工不复用。**
- **来源与诚信**：https://docs.langchain.com/oss/python/integrations/splitters/recursive_text_splitter（LangChain 官方文档，WebFetch 200 逐字：递归分隔符层级 / chunk_overlap / 中日泰分隔符缺口）；https://arxiv.org/html/2409.04701v3（Günther 等，arXiv:2409.04701，v1 2024-09-04，WebFetch 前 15000/57262 字逐字：先编码后切 / 普通分块丢上下文 / semantic chunking 用相邻句相似度）；https://developers.llamaindex.ai/python/framework/integrations/retrievers/auto_merging_retriever.html/（LlamaIndex 官方，WebFetch 200 逐字：父子递归合并 / 三层 2048-512-128 / 叶节点向量检索父块 docstore）。arXiv HTML AI 摘要 60s 超时，仅取前 15000 字原文，逐字片段均出自该段，如实登记。 逐字全文与判非见 `references/r795G_分块策略.md`。
## 五、HyDE：先生成假设文档再嵌入，绕过 query-doc 表征不对齐（r796G 独立实拉 2026-11-22，≥2 独立域一手交叉，3 独点）

§四管「文档怎么切」，本章管**查询侧**：短问题与长文档的向量不对齐，用 LLM 先写一份「假答案文档」再检索，比直接 embed query 更接近语料空间。

**独点1** 流程三段缺一不可且顺序固定：query → instruction-following LLM 零样本生成 hypothetical document（可含幻觉）→ 无监督编码器（Contriever）嵌入该文档 → 在语料嵌入空间按向量相似检索真实文档。判据——用 query 直接 embed、或跳过生成假设文档 → 非 HyDE。Gao 2022 逐字：generate a hypothetical document 再 encode into embedding vector。

**独点2** 语义鸿沟处理机制：论文把任务分解为 NLG（生成）+ NLU（编码），query-doc 相似度「no longer explicitly modeled nor computed」，靠 encoder 的 dense bottleneck 过滤假文档里的错误细节（「may contain false details」）。判据——不得把假文档当事实来源输出，它只用于检索定位。

**独点3** 与改写类区分：HyDE 改写对象是「文档空间假设」而非 query 本身，不产生多 query 并行检索（区别于 multi-query / query rewriting）；且无需相关性标注、zero-shot 开箱即用。判据——把 HyDE 与 generative retrieval（直接生成 doc id 指向真实文档）混称判错。注意：正交区分由流程推出，非论文原文措辞。

- **判重：`HyDE`/`假设文档` 在 KI 本体 0；豆包自留地 `wb-context-compressor` 有 query transformation 提及（WB 0 落地异命题）；与 §四分块、§五 RRF 分工不复用。**
- **来源与诚信**：https://arxiv.org/html/2212.10496（Gao/Ma/Lin/Callan，arXiv:2212.10496，v1 2022-12-20，WebFetch 200 逐字：零样本生成假设文档/Contriever 编码/假文档含错误细节/dense bottleneck 过滤/无需相关性监督）; https://aclanthology.org/2023.acl-long.99/（ACL 2023 pp.1762-1777，WebFetch 200 逐字：文档为 fake 含幻觉/向量定位语料邻域/与 generative retrieval 的区别）。arXiv PDF 非文本已改 HTML；「no relevance feedback」「semantic gap」非论文原词，按原词表述。 逐字全文与判非见 `references/r796G_HyDE.md`。

## r1116C · 多 agent 共享检索层：一库一编码器、隔离三档、过滤同查、幂等写入、回传带度量（2026-12-06 实拉）

> 定位：本节管「多个 agent 共用一个向量库时怎么不互相污染、不互相误导」。与 §三安全边界分工：那条管**能不能扫**；本节管**扫到了谁的、分数能不能比**。与 §五 RRF 分工：那条给跨路融合公式，本节给「哪些结果根本不该进同一个排序」。

**C1 · 一个 collection 只绑一套编码器；换模型=换库**
Chroma 的 `embedding_function` 在**创建 collection 时**绑定（默认 sentence-transformer，也可指定 OpenAI 或置 `None` 由调用方直接给向量）；一旦以 `None` 建库，后续 add/query 都必须自己提供向量。Qdrant 的 `size`（维度）与 `distance`（Cosine/Dot/Euclid）同样是**建集合时写死的参数**。
- 判据：`embedding_model + 维度 + 距离函数` 三者任一不同，就必须是**另一个 collection**（或 Qdrant 的另一个 named vector）；混在同一库里，新写入的向量与旧向量不可比，查询还大概率用错编码器。
- 判据：把这三项写进 collection metadata（Chroma 支持 `metadata={description, created, ...}`），多 agent 接入时先读 metadata 再决定用哪个编码器，不靠口头约定。
- 反例：A agent 用本地小模型、B agent 用云端 API，写进同一个库 → 检索结果看似正常、实际全是噪声。

**C2 · 隔离分三档，按租户数与隔离强度选，不要默认"一人一库"**
Qdrant 官方口径：多数情况应**只用单 collection + payload 分区（multitenancy）**；只有在**用户数有限且需要隔离**时才建多个 collection，因为大量 collection 会带来资源开销。进阶做法是把 HNSW 的 `m` 设为 0、`payload_m` 设为 16，**只为每个 group 建索引**，避免全局索引在频繁写入下成为瓶颈；代价是**不带 group 过滤的全局查询会变慢**（要扫所有组）。
- 三档判据：① **payload 分区**（默认，租户多、要共享一套索引）；② **多 collection**（租户少、要物理隔离/独立配额/独立删除）；③ **每租户独立索引**（写入极频繁且查询几乎总带租户条件）。
- 判据：选第③档就必须接受「跨租户全局检索变慢」，不能既想省写入又想全局快。
- 反例：给每个用户建一个 collection，几百个库之后元数据管理、备份、重建全部失控。

**C3 · 过滤必须和召回在同一次查询里，不能"先取 top-k 再在应用层筛"**
Qdrant 的 multitenancy 流程明确要求：写入时给每个点打 `group_id`，**检索时用 filter 带上 group_id**；否则跨租户召回。同时应为该字段建 keyword payload index，否则过滤退化为扫描。Qdrant 的 filter 支持 `must` / `must_not` ，条件按 AND 组合，且**可递归嵌套**。
- 判据：所有查询入口强制注入租户/权限过滤，且**过滤与向量检索是同一个请求**；先取 top-k 再在应用层剔除，会把本该属于你的结果挤出候选集（top-k 被别人的数据占满）。
- 判据：权限维度（部门/密级/项目）与租户维度分开建索引字段；`must_not` 用于排除（如已删除、密级不足），嵌套 filter 用于表达「(A 且 B) 或 非 C」这类组合。
- 反例：多 agent 共用一个库、只有一个 agent 记得加过滤 → 其余 agent 静默越权。

**C4 · 并发写入要幂等：get_or_create + 内容哈希 ID，不是每次 create**
Chroma 的 collection 名在库内**必须唯一**，重复 create 会**抛异常**；`get_or_create_collection` 则是「存在就返回、不存在才建」，且传入参数在已存在时被忽略。collection 名还有硬规则：3–512 字符、首尾必须是小写字母或数字、中间可有 `.`/`-`/`_`、不得含连续两个点、不得是合法 IP。
- 判据：多 agent 同时初始化知识库时统一走 `get_or_create`；写入用**内容哈希（或 doc_id+版本）作主键做 upsert**，这样重跑、重试、两个 agent 抓到同一篇资料都不会产生重复条目。
- 判据：库名做正则校验后再用；脏名会导致「以为在写老库、其实建了新库」，且不报错。
- 反例：每个 agent 启动时 `create_collection` → 第二个 agent 直接异常退出，或各自建了带后缀的库，检索面被割裂。

**C5 · 入库补上下文元数据，回传带度量与来源；跨库不比原始分数**
LlamaIndex 的 metadata 抽取解决一个具体问题：长文档切出的块**自身缺上下文**，无法与相似块区分；用 `TitleExtractor` / `SummaryExtractor` / `KeywordsExtractor` / `EntityExtractor` 等把标题、前后段摘要、关键词、实体补进每个节点的 metadata，检索与生成才有消歧依据。另一侧，分数含义依赖度量：Cosine/Dot/Euclid 的分数量纲不同，不同库、不同编码器的分数**不可直接比较**。
- 判据：写库时至少补 `title / section_summary / keywords`，并为每块保留 `doc_id + offset`；多 agent 共享时，块级元数据是判断「这块属于谁的哪份文档」的唯一依据。
- 判据：检索回传结构固定为 `{doc_id, chunk_id, score, metric, collection, embedding_model, ingested_at}`；跨库汇总先归一到同一度量，或直接改走 §五 的秩融合（RRF），**不要拿两个库的原始余弦值排序**。
- 反例：把不同库的 score 直接混排 → 某库因为度量尺度天然偏高而永远霸榜。

来源：Chroma《Manage Collections》（embedding function 绑定、`get_or_create_collection`、命名规则、collection metadata）；Qdrant《Configure Multitenancy》（单 collection + payload 分区、`m=0`/`payload_m` 权衡、全局查询变慢）；Qdrant《Filtering》（`must`/`must_not`、AND 组合、可递归嵌套）；Qdrant《Collections》（`size`/`distance` 为建集合参数）；LlamaIndex《Metadata Extraction》（Title/Summary/Keyword/Entity 抽取器与块级消歧）。

## r1226B-3 · 检索先保候选池召回：候选 top30 漏 19–33% 时重排救不回；按块类型等额配额 + 交换框定，答案常在短回复里（来源：Hugging Face `recall-eval` 2026-12-09，正文 10,740B / `113472d085ad`，2026-12-11 r1226B 本轮实拉；逐串命中 `BM25's top 30 misses the answer for 19% to 33% of the questions, so the reranker never sees it` / `Swapping in other cross-encoders with ... improves the ranking, but cannot recover those` / `Attaching the prompt that opened the exchange, the assistant's closing message, and the next prompt raises found@8 sharply` / `while keeping the median reply size in check` / `When every block competes in a single pool, tool_result chunks crowd out dialogue before the reranker runs` / `Running the hybrid search once per block type (text, thinking, tool_use and tool_result) and giving each an equal share of the pool` / `chunks each block and fuses semantic search ... with BM25 to fill its 30-candidate pool`）

- **★候选召回是上限，重排只能在上限内排序**：BM25 top30 在 coding-agent 记录上漏 19%–33%，换更好的 cross-encoder 也救不回未进池的答案。→ 判据：**先单独测 top30 召回，再谈 reranker 分数**；候选里没有，重排再好也是零。
- **★答案常不在讨论段，而在“交换”的收尾短句**：检索可能命中铺垫讨论，真正答案在用户一句“就第二个”或结束总结里；索引时把开启该交换的 prompt、assistant 收尾、下一条 prompt 一起挂上。→ 判据：**按“交换”而不是单条消息切块**；只索引单条消息会漏掉指代答案。
- **★按块类型分池、等额配额**：text/thinking/tool_use/tool_result 各跑一次检索、各占候选池一份；否则 tool_result 会挤掉对话，重排前答案就没位。→ 判据：**先看池里各类块占比**；工具输出多时，等额配额比统一池更稳。
- **★混合检索在块级做**：块级语义 + BM25 融合填 30 候选，比整条消息 BM25 更能接住“换了词的同概念”。→ 判据：**先混合填池，再 cross-encoder 重排**；顺序反了会把关键词通道浪费。
- **与既有混合检索/RRF 条目的分工**：已有条目管向量+关键词双路、RRF、重排；本条补**候选召回上限、交换框定、块类型等额配额、工具输出挤占**，重叠约 45%，独有增量 >55%。→ **提升层**：工具（分池检索与配额）/ 工作流（先召回后重排）/ 可复用 Skill（检索瓶颈诊断单）。触发词：top30 recall、reranker never sees、exchange framing、closing message、equal share per block type、tool_result crowd out、chunk-level hybrid。


## r1227A-1 · 检索任务指令取代 adapter：查询按任务加 instruction、文档只嵌一次且不加提示；文献推荐复用同一份存储向量（来源：Hugging Face `allenai/specter3` 2026-12-08，正文 15,353 字 / `eddc4a60f712`，2026-12-11 r1227A 本轮实拉；逐串命中 `SPECTER2 uses adapters to switch between tasks, while SPECTER3 follows task instructions` / `embeds each query with a task-specific instruction and compares it with papers that were embedded once without prompts` / `in paper recommendation, the query is itself a paper, so SPECTER3 can use a single stored embedding for both the query paper and search candidates` / `whole papers of up to 32,000 tokens` / `compression-aware objective`）

- **★用“任务指令”替代多套 adapter，索引只留一份无提示文档向量**：文献检索时 query 前加任务指令，候选文档**只嵌一次且不加 prompt**；论文推荐时 query 本身就是论文，直接复用同一份存储向量，不再为“推荐”另建一套索引。→ 判据：**把任务差异放在查询侧，不要放在文档侧**；文档侧一变就得全库重嵌，查询侧一变只影响本次请求。
- **★非对称编码要按“入口是否同构”选型，不要机械套双塔对称**：问题是自然语言、文档是全文，属非同构入口 → 查询带指令、文档裸嵌；query 也是论文时两者同构 → 共用一份向量。→ 判据：先问“query 和 doc 是不是同一种东西”，同构才共用编码路径。
- **★文档上下文上限从 512 提到 32,000 token 是索引策略变化，不只是模型参数**：旧模型只读论文前 512 token，新模型可读整篇；长文档不再必须切成多块再丢上下文。→ 判据：**先确认编码器真实窗口，再决定切块粒度**；窗口只有 512 时谈“整篇语义”是假的。
- **★压缩要写进训练目标，不要上线前再硬压**：原文 `compression-aware objective`，索引规模越大越要在训练时就考虑压缩后的可用性。→ 判据：**存储预算是选型参数，不是部署补丁**；训练时未见过量化/降维的向量，上线再压通常掉点更多。
- **与既有 `r1226B-3` 的分工**：那条管候选池召回上限与块类型配额；本条管**查询/文档两侧怎么编码、索引只存哪一份向量、窗口与压缩目标怎么定**。重叠约 20%，独有增量 >75%。→ **提升层**：工具（嵌入与索引选型）/ 工作流（查询侧任务路由）。触发词：task-specific instruction、adapters、document embedded once、asymmetric embedding、single stored embedding、32,000 tokens、compression-aware。

## r1227A-2 · 相关性信号不完整时，缺失引用/点击不等于不相关：BM25 跨 query 补难负例，再用 LLM 标签训练的 cross-encoder 过滤假负例（来源：同上 `eddc4a60f712`；逐串命中 `These relevance signals are incomplete` / `a paper that wasn’t cited, clicked, or quoted may still contain useful evidence` / `Treating it as irrelevant during training can teach a model to rank useful results lower` / `we used BM25 ... to add candidate documents from other queries in the same task to the pool of potential negatives` / `a cross-encoder ... trained on LLM labels to filter out candidates that may actually be relevant` / `We’re also releasing the ModernBERT filter`）

- **★“没被引用/点击/引用段落命中”只是没有正信号，不是负标签**：原文明确这些相关性信号不完整，未被引/点/引用的论文仍可能含有用证据；把它当负例训练，会教模型把有用结果排低。→ 判据：**训练负例只能是“已判定不相关”，不能是“没观察到相关”**。
- **★难负例从同任务的其他 query 借，不要只从当前 query 的候选里挖**：用 BM25 把**同任务其他 query**的候选文档加入负例池，制造“看起来相关但未被标为正”的难例。→ 判据：**难负例要跨 query 采样**；只挖当前 query 周边，负例太容易，模型学不到边界。
- **★假负例要用“读 query+doc 的 cross-encoder”二次过滤，标签来自 LLM**：先用 BM25 扩池，再用在 LLM 标签上训练的 cross-encoder 剔除“可能其实相关”的候选，剩下才作负例；并发布 ModernBERT filter 供复用。→ 判据：**扩池负责难度，cross-encoder 负责纯度**；两步顺序反了会把真相关当难负例。
- **★评测集也要做同样的假负例过滤，否则是在惩罚“找到了池外正确答案”的系统**：原文对 evaluation sets 也用 LLM 过滤假负例。→ 判据：**训练与评测用同一套相关性口径**；只清训练不清评测，等于用脏标尺奖励保守模型。
- **与既有 `r736A-1` 的分工**：那条管判定池偏差与 Hole@10（未判定≠不相关，评测池有建池器偏见）；本条管**训练侧怎么造负例、怎么过滤假负例、评测侧同口径清洗**。重叠约 35%，独有增量 >60%。→ **提升层**：工作流（检索数据治理）/ 可复用 Skill（负例构造检查单）。触发词：relevance signals incomplete、not cited not irrelevant、BM25 cross-query negatives、cross-encoder trained on LLM labels、ModernBERT filter、filter false negatives in eval。

## r1227A-3 · 索引压缩按“存储预算 vs 检索质量”双目标选：Matryoshka 多维度 + 二值量化每维 32× 更少 bit，都是训练时评估过的选项（来源：同上 `eddc4a60f712`；逐串命中 `compression techniques like Matryoshka learning, which produces useful embeddings at multiple dimensions` / `binary quantization that uses 32x fewer bits per dimension` / `options for reducing the storage requirements of large search indexes while balancing retrieval quality`）

- **★Matryoshka 让同一份向量在多个维度都可用，按预算截断而不是重训多个模型**：原文 `produces useful embeddings at multiple dimensions`。→ 判据：**小库用全维、大库按预算截维**；截维前先在本地评测集上测 recall，不要按论文默认截。
- **★二值量化是“每维 32× 更少 bit”的存储杠杆，但要和质量一起报**：原文 `32x fewer bits per dimension`，并明确是“降低存储同时平衡检索质量”的选项，不是无损。→ 判据：**报告必须同时给存储降幅与 recall 变化**；只报“省了 32 倍”不报掉点，是选择性汇报。
- **★压缩方案要和索引规模一起选，不要先建全量高维库再想办法**：原文把压缩写进 `compression-aware objective`，服务 Semantic Scholar 级索引。→ 判据：**先估文档数×维度×字节，再选压缩档**；库小到放得下时，量化只会白掉质量。
- **与 `r1116C` 的分工**：那条管多 agent 共享检索层的一库一编码器与隔离；本条管**同一编码器输出的向量怎么按存储预算降维/量化**。重叠约 15%，独有增量 >80%。→ **提升层**：工具（索引存储与量化）/ 可复用 Skill（压缩档位选择单）。触发词：Matryoshka、binary quantization、32x fewer bits、multiple dimensions、storage budget vs retrieval quality、compression-aware index。

## r1228A-3 · 归因检索增益要做同权重对照：closed-book 与“只补证据”两条件、答案键不入库不入 prompt、加桥接题排除抄答案（来源：Hugging Face `SeaWolf-AI/stop-baking-facts-into-weights-coldweight-takes-a` 2026-12-05，https://huggingface.co/blog/SeaWolf-AI/stop-baking-facts-into-weights-coldweight-takes-a ，正文 9,184B / `83b0cf310284`，2026-12-11 r1228A 本轮实拉；逐串命中 `changed nothing in its weights` / `The only change was where the knowledge lives: outside the model, supplied at the moment of the question` / `The benchmark's answer key was never placed in the store or the prompt; the store was built from independent, publicly available reference text` / `Bridge questions cannot be answered by copying. The answer is in neither sentence alone` / `the model has to connect them` / `a small amount of well-targeted evidence, with room left for the model to think, beat long multi-passage context`）

- **★证明“是检索带来的增益”，要固定模型权重、只改证据供给**：同一批题、同一模型、greedy 解码，跑 closed-book（只给问题）与 evidence-supplied（问题+检索证据）两条件；权重不动，唯一变量是证据。原文在 MultiLoKo 韩语集上由 20.0 升到 56.0。→ 判据：**要归因检索，就不能同时换模型、换 prompt、换解码**；多变量一起动，涨点无法归给检索。
- **★答案键不能进库也不能进 prompt，证据库要用独立公开文本搭**：原文明确 benchmark answer key 从未放入 store 或 prompt，store 由独立公开参考文本构建。→ 判据：**检索评测先查“答案是否泄漏到可检索面”**；把标准答案混进知识库，测到的是查表能力，不是检索+推理。
- **★加桥接题排除“模型只是抄证据”**：HotpotQA 里桥接题答案不在任何单句里，必须连接两条事实；原文 All 33.3→74.7、Bridge 27.0→73.0、Comparison 60.7→82.1。→ 判据：**只测单跳题，无法区分“会找”与“会抄”**；至少放一组需要跨两条证据连接的题，增益仍成立才算检索真的帮上推理。
- **★证据要“少而准”，不是越多越好**：原文说少量精准证据、给模型留推理空间，胜过长的多段上下文。→ 判据：**按“能否支撑这一步推理”选证据，不按召回条数堆上下文**；检索评测应同时记录送入的 token 量与增益，避免用上下文膨胀换分数。
- **与 `r1226B-3` / `r1227A-1` 的分工**：那两条管候选池召回上限与查询侧编码；本条管**怎么用对照实验证明检索贡献、怎么防答案泄漏、怎么用桥接题排除抄答案**。重叠约 20%，独有增量 >75%。→ **提升层**：工作流（检索增益归因实验）/ 可复用 Skill（检索收益验收单）。触发词：closed-book baseline、evidence-supplied、weights unchanged、answer key never in store、independent reference text、bridge questions、cannot be answered by copying、small precise evidence。

## r1311B-1 · 非结构化文档先“编译”成六种结构化产物：按信息形态选形态，产物是检索的辅助先验而不是替代（来源：GitHub `infiniflow/ragflow`·`docs/guides/knowledge_compilation/overview.md`，SHA `22e05cac7910f5d51e467b4446e1f3da9dcedee2`，2026-12-14 r1311B 经 GitHub 工具实拉全文；逐串命中 `converts unstructured documents into structured knowledge content` / `suitable for content such as personal relationships, organizational structures, and product relationships` / `suitable for chapter structures, topic classification, and knowledge system organization` / `preserves the original document structure and enhances chapter positioning` / `Organizes event information in chronological order` / `used as auxiliary information for subsequent retrieval and Q&A`；全库 `knowledge compilation` 0 / `page index` 0）
- **★六种产物对应六种信息形态**：关系（人/组织/产品）→ 图谱；层级与主题 → 知识树；章节与页码定位 → 页索引；围绕单一主题发散 → 思维导图；带明确时间的事件 → 时间线；主题互相引用且内容厚 → 知识页（Wiki）。选错形态＝把时间序列硬塞进层级树，检索时反而更难定位。
- **★顺序是“先看文档长什么样，再选产物”**：先判这份材料的信息骨架（关系/层级/章节/时间/主题/互链）属于哪一类，再决定产物；不是先定产物再让文档去适配。
- **★产物是“辅助信息”，不是替代检索**：原文把它定位成 subsequent retrieval 的辅助；结构化产物给检索补结构先验（章节定位、时间边界、实体关系），向量库仍是主检索面。→ 判据：**做完产物还要能回答“它帮我缩小了哪个检索维度”**；答不出就是多存了一份副本。
- **与 `四·分块 chunking` 的分工**：那条管块边界与可追溯；本条管**整篇级结构产物怎么选形态、怎么与检索配合**，重叠约 25%。→ **提升层**：工作流（知识库生产）／可复用 Skill（产物形态选择单）。

## r1311B-2 · 解析完成 ≠ 产物就绪：缺产物先查日志里的待办与错误，别据此判管线失败；首次先少量代表性文档试点再放量（来源：同上 overview.md；逐串命中 `Document parsing and background Dataset-level artifact processing complete separately` / `Wiki generation and merging may finish later` / `Check the compilation status and Logs > Dataset for pending tasks or errors` / `A missing artifact immediately after parsing does not by itself indicate a pipeline failure` / `select a small number of representative documents for testing` / `After confirming the output structure and quality, process data at a larger scale`；全库 `pending tasks` 4 命中均非此判据）
- **★两段完成，两个时间点**：文档解析与产物加工是分开完成的，Wiki 类生成与合并还会更晚。→ 判据：**“解析成功但产物没出来”是正常中间态**，不是故障。
- **★报故障前必须先给出日志证据**：原文明确“缺产物本身不足以证明管线失败”，要先看编译状态与 `Logs > Dataset` 里的待办/错误。只有 pending → 等；有 error → 才是故障。没有证据就重跑，会叠加重复产物把问题变复杂。
- **★放量前先小样本验收**：先挑少量有代表性的文档跑通、确认产物结构与质量，再整库处理。→ 判据：**整库跑完才发现结构不对，返工成本是试点的几十倍**。
- **与 `r1226B-3` 分工**：那条管候选池召回上限；本条管**异步产物的完成判定与试点放量节奏**。→ **提升层**：工作流（异步判定 + 灰度放量）／可复用 Skill（失败判定的证据前置）。

## §r1385B · LSA / LDA 主题模型：潜在语义与主题检索（KI · 2026-12-16 实拉；全文 `references/r1385B_LSA与LDA主题模型.md`）

- **独点1 · LSA=SVD+整套流程，非 SVD 同义词**：Deerwester1990 对 term×doc 矩阵做 SVD 得约 100 正交因子、线性组合近似，文档=因子权重向量、查询=伪文档向量按余弦返回；"semantic structure" 原文仅指词共现相关结构非语义本体。局限：SVD 隐含高斯假设与词频非负计数不匹配、因子可正可负无概率解释、一词多义处理不了(一词一点)、K 难选、新文档要 folding-in。
- **独点2 · LDA=三层贝叶斯生成模型**：Blei/Ng/Jordan2003 JMLR——α/β 语料层、θ_d 文档层、z/w 词层；θ~Dir(α)，每词先取主题 z_n~Multinomial(θ) 再取词。★vs 两层聚类：文档内重复抽主题故可属多主题；词袋=可交换性(de Finetti：可交换≠iid，是潜在参数条件下 iid)。原文用变分+EM；pLSI(Hofmann1999)两病(参数随语料线性增长过拟合/无法给新文档概率)由 Dirichlet 先验解决；★Gibbs 采样是 Griffiths&Steyvers2004 PNAS 的 MCMC 路线，非原文方法。
- **独点3 · LSA vs LDA 与关键词抽取选型**：LSA 实值正交向量(可负/无概率/不可解释/一词多义无解) vs LDA 非负概率分布(主题出 top 词可标注/天然多义/可推新文档)。★LDA 关键词三法=P(w|主题)top-N / P(主题|文档)占优主题代表词 / 主题相似度排序(θ_d×φ_k 两层乘积)；局限=偏宽泛话题化、需足量语料、短文本稀疏。★选型：主题模型管文档聚类/主题标签/语义检索，关键词用 LDA 主题词+TF-IDF/TextRank 统计抽取混合，不单用 LDA；落库存 θ_d 稀疏主题分布，词级召回留 BM25/嵌入兜底，★LSA 因子向量不可当主题比例(负值实数≠概率)。
- 来源：JMLR 原文 PDF + JASIS1990 全文 + Blei&Lafferty2009 综述 + Griffiths&Steyvers2004 PNAS + Dredze IUI'08 + 腾讯云/郭震AI 逐字。判重：SKILL/MM/CO 全库 0 命中，四态=增。


## §r1408B · word2vec 词嵌入：方向、加速、与 GloVe/LSA 分工（来源：D2L/OpenDeepWiki + 百度智能云 + 广东工业大学 NLP 讲义 + 腾讯云 Mikolov 三作解析 + papernotes + X-MOL，2026-12-17 r1408B 实拉；全文 `references/r1408B_word2vec词嵌入.md`）

- **独点1 · Skip-gram↔CBOW 是方向相反的两目标非档位**：CBOW(上下文词求和/平均→预测中心词，快、syntactic+semantic 都好) vs Skip-gram(中心词→预测窗口内上下文词，慢、稀有词/语义类比更强)，皆浅层三层无隐藏激活、稠密向量 d≪|V|、自监督标签来自天然上下文。说"word2vec 就是 CBOW"或当超参档位错。
- **独点2 · 负采样/层次 softmax 是把 |V| 分类降到常数或 log 的两条独立近似**：NEG 采样 K 个负词(5–20)变 K 分类二元交叉熵；HS 按词频建 Huffman 树高频浅层。复杂度 Q_NNLM=ND+ND·H+HV / Q_CBOW=ND+D·log₂V / Q_SG=C(D+D·log₂V)——"用数据规模补模型容量"。报"快"须挂加速路径与目标口径；库内"负采样"6 命中均分词器语境非词嵌入，不占用。
- **独点3 · GloVe 用全局共现补局部窗口，三者皆静态向量**：GloVe 对共现 x_ij 取对数免显式 softmax + 双偏置 + 权重函数 h(x_ij) 抑稀有共现 + 距离权重 1/d，加权平方损失只在非零 x_ij 采样；FastText 拆字符 n-gram 解 OOV。★三者静态一词多义无解→BERT/ELMo 切入点；中文须先分词。与 r1385B LSA(count-based SVD 权重一致)/LDA(贝叶斯生成主题)分工：word2vec predict-based、GloVe 全局+局部、LSA 全局 SVD。判重：全库 0 命中，四态=增。

## §r1411A · ANN 向量索引：HNSW 分层图 + PQ/IVF 压缩分桶（KI · 2026-12-18 实拉；全文 `references/r1411A_ANN向量索引.md`）

- **独点1 · HNSW 是"分层的 NSW"：顶层长边当高速路、底层全量短边精修，搜索 O(log N)**：每点插入时按指数衰减概率随机分层（P(level=l)=(1−p)·p^l，p≈1/e，每层点数约按 e 递减），L0 含全部点（每节点最多 2M 邻居），上层是逐层稀疏的子集、有效边长更长。查询从最高层固定入口贪婪下降到 L0，L0 用宽度 efSearch 的束搜索，上层只需 ef=1。★高维不失效的根因：不做空间切分（kd-tree 类在高维因体积集中边界退化），只维护邻居关系，小世界性质在任何维度都成立；代价是建图 O(N log N) 且常数比 kd-tree 大。判据：说"向量检索"只报暴力或 KD 树、不区分图索引/哈希/量化三族，即为认知缺口。
- **独点2 · 三旋钮分工明确，且"邻居选择"比"连最近的 M 个"更重要**：M=每节点双向连接数（L0 通常 2M，常 5–100，默认中位 16）；efConstruction=建图时动态候选列表（构建期参数，越大图质量越高、索引越慢，常 100–2000）；efSearch=查询时候选堆（查询期可调，直接换召回 vs 延迟，无需重建）。★邻居选择用启发式（Malkov&Chatsov 的 heuristic：从最近候选起，仅当候选比已选邻居更靠近待插点才连），避免所有近邻挤在同一方向——这是高召回与高聚类的关键，不是简单取 M 个最近邻（MRNG/τ-MG 同源）。判据：efSearch 必须 ≥ k；只调 M/ef 不看召回-延迟曲线等于没调。
- **独点3 · PQ/IVF 是"压缩 + 分桶"另一族，与 HNSW 正交可叠加**：PQ（Jégou 2011）把 D 维向量切 m 个子空间各自 k-means 出子码本，向量编码成 m 个质心 ID（如 256 维×float32=1024B → 8 段×1B=8B，约 128× 压缩），距离用查表累加（ADC 非对称距离：只量化库向量、查询保持原样）；IVF 用粗量化器 k-means 把空间分 k′ 桶、只搜最近 nprobe 个桶的倒排列表（nlist≈√N 经验起点，nprobe=nlist 即退化暴力）。IVFADC=粗量化残差 r(y)=y−q_c(y) 再 PQ 编码残差（残差能量小故更准）。★与 HNSW 分工：HNSW 是图结构（内存 O(M·N)、低延迟高召回）；PQ 是压缩（省内存、有损、掉召回）、IVF 是分桶（缩小搜索范围）；可叠成 HNSW_PQ / IVF_PQ。判据：报"省 128×"必须同时给出召回掉点，与 §r1227A-3 二值量化"省 32 倍须报 recall"同族。

- 来源：Milvus《HNSW Explorer / learn-milvus/hnsw》（分层图/M 8–64/ef/O(log N)/HNSW_PQ 变体）· apxml《HNSW internals》（efSearch≥k/逐层候选堆/构建-查询双旋钮）· lakehouse-wiki《HNSW》（p^(L) 分层/启发式邻居选择/双向连接/小世界不惧高维）· 软件学报《向量数据库中近似最近邻搜索关键技术综述》jos.org.cn/html/7516.htm（MRNG/τ-MG/NG 对比、LSH p-stable、IVFADC）· 华为云/阿里云《乘积量化论文阅读》（Jégou PQ 切分子码本/ADC/残差量化/MSE 分解）· 墨天轮《向量数据库关键技术》（IVFADC 三步/nlist≈√N/nprobe/IVF_FLAT-SQ8-PQ 变体）· ICCV2015 PQTable（精确 ADC 哈希表对照）。均 2026-12-18 检索。
- 判重：`HNSW` 只在 r1116C 作 Qdrant 多租户配置词面（`m=0`/`payload_m`，讲的是租户索引不是分层图算法）；`乘积量化`/`PQ`/`IVF`/`倒排文件`/`ADC` 在 KI 本体 SKILL+refs 0 专节，co-learn 大量 RAG 命中均为检索管线词面非索引结构方法论 ⇒ 净新，取「增＝加厚现有」。豆包自留地 0 落地。


## §r1414B · NMF 非负矩阵分解：非负加法给出 parts-based 可解释主题（KI · 2026-12-18 实拉；全文 `references/r1414B_NMF非负矩阵分解.md`）

- **独点1 · 非负约束产生"部件"解释，不是带约束的 SVD**：V≈WH（V 非负、W 基矩阵、H 系数矩阵），禁止减法 ⇒ W 列成为可解释"部件"（人脸=眼睛/鼻子/嘴巴基）、H 是每样本部件份额；SVD 基向量约 32% 为负拿不出此解释。适用前提数据本身非负（词频/TF-IDF/像素/光谱/幅度谱）；中心化实数须平移但破坏解释（PCA 才直接可用）。主题模型落点：文档-词 TF-IDF 上 W 列=主题词分布、H=文档-主题份额，是 LDA 的确定性更简单替代（无生成故事、量是重构系数非概率）。判据：见"非负+可解释加法"选 NMF，"任意实数+主方差"选 PCA。
- **独点2 · 两损失 + 乘法更新：非负自动保持、MM 保证单调不增**：Frobenius `‖V−WH‖_F²` → `H_kj←H_kj(WᵀV)_kj/(WᵀWH)_kj`、`W_ik←W_ik(VHᵀ)_ik/(WHHᵀ)_ik`；KL/散度 `D(V‖WH)` → 对应两式；β-散度统一族（β=2 Euclid/1 KL/0 Itakura-Saito 音频）。Lee&Seung 2001 证明目标单调不增，本质是 MM（辅助 G≥F、最小化得闭式解即上式），非启发式；目标非凸但双凸 ⇒ 局部极小、初始化敏感 ⇒ 多次重启或 NNDSVD 播种。判据：乘法步长构造才保非负免调参，但须报收敛慢 + **零锁死**（归零救不回、初始化严格正）；工程有 HALS/投影梯度 ALS 更快变体。
- **独点3 · 解不唯一，稀疏约束/可识别性假设才钉住**：任意可逆 A 使 (WA,A⁻¹H)≥0 即等价分解，即使精确 X=WH 也不唯一（对照 SVD 正交唯一）⇒ 无约束时"主题是什么"无唯一答案；稀疏 NMF 加 ℓ1 固定解、提升可解释（每词主要属一主题）；separability 假设（Donoho-Stodden 2003 / Arora 等 2012：W 含正定对角子矩阵）给唯一性理论保证非默认成立。谱系：pLSA 任一 ML 解 = KL-NMF 解（Gaussier 2005）、LDA 在 pLSA 上加 Dirichlet ⇒ LSA(SVD)→pLSA→LDA 与 NMF(KL) 是线性代数 vs 概率生成两支，与 r1385B 分工。判据：报"NMF 替代 LDA"须带"无概率语义+解不唯一+靠稀疏/NNDSVD 稳定"三边界。
- 来源：Lee&Seung Nature1999/NIPS2001 原论文（TU Dortmund 课件逐条两式+pLSA=NMF(KL)、Columbia COMS4772 讲义 MM 分解/NP-hard(Vavasis2007)/separability）· 百度智能云+Alex_McAvoy 数学笔记+周舒畅《第13章 NMF》（β-散度/泊松假设/HALS/零锁死）· R 包 NMF 官方 nmf.r-forge.r-project.org（eps 稳定化/brunet）· GitHub nmf-forge（SVD 基 32.4% 负实测/KKT 投影梯度）。均 2026-12-18 检索。

## r1439C-3 · 检索排序目标从"相关性"换成"下游能不能用"：同一份 rubric 同时定义单条与整组（来源：arXiv 2612.29115《From Relevance to Utility: Yuanbao Search for LLM Agents》，2026-12-17 提交，线上端到端答案质量 +11.30%，2026-12-19 r1439C 实拉；逐串判重 `utility rubric` 0 · `下游可用性` 0）
- **★两套目标不是一回事**：人类浏览优化的是相关性与点击信号，生成要的是"这条材料能不能支撑答案"。用一条 **Query-Specific Rubric** 同时定义单文档 utility 与文档集合 utility（粗到细流水线批量产出），检索、排序、选集三处共用同一把尺。
- **★排序靠可复用表示而不是现场重算**：文档压缩成段级摘要记忆（离线算、多任务预训练后冻结、跨查询复用），选集器先读紧凑候选池再决定要哪几篇；收益不只是准，是**能把长文档排序塞进服务预算**。
- **判据**：调检索时先问"我的目标是相关还是可用"——按相关排出来的 Top-K 常常整组信息重复；rubric 要能同时判单条与整组，否则选集阶段没有依据。**提升层**：工具（检索重排）/ 工作流（选集预算）。触发词：utility、下游可用性、Query-Specific Rubric、整组打分、gist 记忆。
## r1442C-2 · 检索器会按"怎么写"打分，不只看"写了什么"：形式偏差会挤掉人写内容，还会让引用与准确率背离（来源：arXiv 2612.24877《Form Bias in Information Retrieval and RAG: Preferences, Mechanisms, Mitigations, and Challenges》，2026-12-15 提交，综述 + 持续维护清单，2026-12-19 r1442C 实拉；逐串判重 `form bias` 0 · `形式偏差` 0）
- **★被偏好的形式有一张清单**：模型生成文本 > 人写文本、**短段落 > 长段落**、**靠前的证据 > 靠后的**、字面词重叠、以及特定表面格式（列表/标题/表格）。这些偏好不是相关性，是"长相"。
- **★后果是三层传导**：决定生成器读到并引用哪些来源 → 语料里生成文本越积越多时**人写内容被系统性挤出** → 评估结论跟着偏（曝光、排序质量、引用、答案准确率可以彼此背离）。
- **★改写得越"顺"，变量越混杂**：用 LLM 重写一个页面会同时改动来源、长度、风格、流畅度；只说"改写后检索更好"无法归因到某一个信号。
- **判据**：① 检索/引用评估必须做"形式对照"——同内容不同排版、同内容长短两版、同内容换生成/人写来源各测一次；② 自建语料库要能区分生成文本与人写文本的占比，否则指标在自我强化；③ 缓解手段按干预点选（索引侧/排序侧/生成侧），别只在 prompt 里叮嘱。**提升层**：工具（检索评估设计）／工作流（语料治理）。触发词：form bias、呈现形式、语料挤出、生成文本占比。

## r1453A-3 · 换检索架构省的是 token，不是答案质量：页面召回/答案覆盖/token 三列分开报（来源：arXiv 2612.23599《DocsQA》基准，2026-12-15 提交，467 真实问题 × 4,860 页文档 × 4 产品、601 条问题-页面标签、1,926 条答案要求，5 检索器 × 2 设置 + 3 个 agent 共享生成模型共 1,401 episode，2026-12-19 r1453A 实拉；逐串判重 `2612.23599` 0 · `DocsQA` 0 · `页面召回` 0 · `indexed search` 0 · `文件系统检索` 0 · `答案覆盖` 7 处均为零散表述，无"三指标分离评估"口径）
- **★成本差异大、质量差异不显著**：两个**带索引检索**的 agent 比**文件系统检索** agent 少用 **59.0–60.5%** 运行时 token；而加权答案覆盖只有 **71.1%–72.2%**，**所有配对 95% 区间都包含 0**（覆盖差异不显著）。
- **★结论**：换检索架构主要换的是**成本**，不是正确率；把"省 token"讲成"更准"是错的，把"更准"讲成"值得多花 60% token"同样错。
- **★必须分开量的三件事**：**页面召回**（那页有没有被找出来）/ **答案覆盖**（答案里含几条必需步骤与条件）/ **token 用量**。只报命中率或只报 token 的评估，都无法判断方案好坏。
- **★覆盖度是人判，要报标注可靠性**：同一批 50 个文档包做 3 次独立评审，150 条判断里 **111 条（74.0%）** 认为所给页面足以回答问题——覆盖度是"人判是否够用"，不是客观真值，报告必须写几人几轮。
- **判据**：检索方案对比必须给三列表（页面召回 / 答案覆盖 / token），并注明标注人数、轮次、一致率；缺任一项视为评估未完成。个人场景默认结论：**先上带索引的检索**，省下的 token 用来换更多轮验证，而不是换更大模型。
- **提升层**：工作流（RAG 评估口径）/ 可复用 Skill（检索评估三列表）。触发词：DocsQA、检索评估、答案覆盖、页面召回、token 成本、索引检索、文件系统检索。

## r1454A-3 · 输入侧挑证据要"不依赖目标模型"：先高召回池、再按预算拼互补片段，离线 ranker 可跨模型族复用（来源：arXiv 2612.14279《AtFree: Evidence Selection Before Prefill for Long-Context LLM Inference》，2026-12-09；2026-12-19 r1454A 实拉摘要；逐串判重 `AtFree` 0 · `高召回池` 0 · `证据局部性` 0）
- **★选证据不必先跑目标模型**：不用目标模型的 attention、隐状态或 KV 内容——把低价值上下文在 **prefill 之前**就剔掉，留下的原文交给模型原生注意力处理，模型本身不改。
- **★两段式优于"逐块打分"**：第一步建**高召回 chunk 池**（宁可多捞，不许漏掉稀疏证据），第二步在剩余预算内**拼互补 span**（不同片段互相补信息），用按"证据导出的 oracle 偏好"训练的**状态相关 ranker** 排序。
- **★ranker 离线训练、CPU 可跑、跨模型族复用**：换模型不用重训，成本与目标模型解耦——这是"输入侧选择"相对 KV 剪枝的结构性优势（KV 剪枝必须等 token 处理完才有状态）。
- **实测**：17 个 backbone–dataset 组合在 95% 分数保持线内全部可行，**15/17 取得最大 TTFT 加速**；Qwen3-8B 独立校准/评测切分复现同一任务级模式；消融显示完整组合策略优于只做第一段、也优于 MMR 选择。
- **★压缩率取决于"证据局部性"而非长度**：证据分散还是聚集，决定了能压多少——所以要按每条输入的证据结构选策略，而不是对所有长文用同一个压缩比。
- **判据**：① 检索前先判断证据是"局部密集"还是"分散稀疏"；② 分散时走"高召回池 + 互补组合"，别逐块独立打分后取 top-k（会把同一段话切碎重复选）；③ 预算卡的是"保留字数"，不是"选几个块"。
- **提升层**：工具（输入侧选择器）/ 工作流（长文档问答压缩比自适应）。触发词：AtFree、输入侧选择、高召回池、互补片段、证据局部性、TTFT。

## r1474C-3 · 记忆检索要能"拒答"：相似度按"稀有结构化字段共现"加权，再拿阈值决定取还是不取（来源：arXiv 2612.08363《Threshold-able Hybrid Search on Metadata and Text with Applications to Agentic Memory Stores》，2026-12-04 提交，标注邮件活动数据 + 在线安全 agent 实系统，2026-12-20 r1474C 实拉；逐串判重 `2612.08363` 0 · `阈值弃权` 0；与既有"证据不足拒答"重叠约 35%，独有增量＝相似度怎么算）
- **问题**：agent 记忆检索最常见的失败不是"没检索到"，而是**没有相关记忆时硬塞一条不相关记忆**给模型——随后模型拿它当事实用。
- **两条机制**：① **相似度定义**改为"共享**稀有结构化字段**的条目更相似 + 文本相似的条目更相似"，即结构化与非结构化混排时，**稀有字段的共现**是强信号（常见字段共现几乎是噪声）；② 该相似度**可比对阈值**，超过阈值才取最相似项，**低于阈值直接弃权不检索**，避免把不够相关的信息送进 agent。
- **对照基线**：把结构化数据嵌入与文本嵌入**拼接**成单一向量——本文主张这个做法丢掉了"字段稀有度"这一维，在有标注的邮件活动数据与在线安全系统上均优于该基线（**原文未给具体提升幅度**，不得补数字）。
- **判据**：① 记忆/知识库检索必须有**弃权出口**，"总是返回 top-1"等于把噪声当证据；② 混排结构化与非结构化时，别急着拼接向量——先给**稀有字段共现**加权，常见字段（时间、类型这种到处都有的）权重压低；③ 阈值要**离线用标注样本标定**，别凭感觉设；④ 弃权不是失败，是**把不确定性交回给调用方**，调用方要能接住"没查到"。
- **提升层**：工具（相似度定义与阈值弃权门）／可复用 Skill（检索质量验收含弃权率）。

## r1514B-1 · 增量摄取靠"已完成清单＋变更检测"，不是靠全量重扫（来源：docs.openclaw.ai `releases/2026.12.6`，687,137 字符，2026-12-21 r1514B 实拉；逐串命中 `Learn from Memory now remembers which files it finished, so starting it again with the same files skips unchanged ones it already learned from while changed or unfinished files are checked again` / `Eligible runs interrupted by a Gateway restart can also continue on their own` / `later runs read only new messages without adding duplicate lessons`）
- **★断点集合要记"完成"，不是记"开始"**：摄取器把自己**已学完的文件**记成集合；再跑同一批文件时跳过未变更的，只复审"变更过的"和"没学完的"。只记"已开始"会让中断的文件永久漏学。
- **★三态判定**：`已完成且未变更` → 跳过；`已完成但内容变更` → 重学并覆盖；`未完成` → 补学。缺第三态是最常见的漏。
- **★被打断的运行要能自续**：合规的、被重启打断的摄取可在下次自动继续，而不是等人重新点一遍——把"进度"落盘到可恢复的地方。
- **★消息流等价规则**：后续运行只读**新消息**、不重复产出同一条教训；去重键取"来源标识＋内容指纹"，不取时间戳。
- **提升层**：工作流（增量摄取）／可复用 Skill（断点清单设计）。触发词：增量摄取、已完成清单、变更检测、断点续跑、不重复学习、增量 lessons。

## r1514B-2 · 摄取结果回执分四态：别用模型自述当计数（来源：同页；逐串命中 `Scribe now reports what it actually saved, telling apart an exact count, an at-least count, nothing saved and an unknown result, instead of trusting the model's own summary` / `Scribe result messages, including saved counts and no-change results, are now translated in 22 languages`）
- **★"存了几条"有四个答案**：精确计数（exact）／至少计数（at-least）／零（nothing saved）／未知（unknown）。把后三者统统说成"已保存"就是自欺。
- **★"至少 N"要显式说出来**：当写入是分批且部分失败时，只能说"至少存了 N 条"，并且要带失败的那部分去哪了。
- **★不采信模型自述**：回执数字来自**写入侧的实际结果**（成功/失败条数与 ID），不是模型在总结里写的数字。
- **★零与未知都必须可见**：零结果要单独成句（"本次无新增"），未知要说明为什么不知道（如写入未回执），不许静悄悄返回空。
- **提升层**：工作流（结果回执）／可复用 Skill（四态回执模板）。触发词：摄取回执、四态、至少 N、未知结果、不采信模型自述、saved count。

## r1514B-3 · 写入幂等：重投递返回原结果，不重复写（来源：同页；逐串命中 `Ordinary knowledge saves no longer need a request ID, and a redelivered save returns its original result instead of saving again` / `Interrupted saves can be retried safely`）
- **★幂等要由写入侧保证**：同一条保存被重投递时，返回**首次**的结果（含原 ID），而不是再写一份。要求调用方每次生成 request ID 才能幂等的做法，一旦中断就必然重写。
- **★中断可安全重试**：写入中途断掉后重试不得产生第二条记录；判据是"是否存在同一内容指纹的既有记录"。
- **★与"至少计数"配套**：重试成功了但不确定首次是否落盘时，先用内容指纹查一次再写，查不到才写。
- **★推论**：批量摄取的重试单位应是"单条内容"，不是"整批"——整批重试会把已完成的部分再做一遍。
- **提升层**：工具（幂等写）／工作流（重试单位）。触发词：幂等、重投递、原结果、request ID、内容指纹、安全重试。

## r1521B-2 · 人工标注答案库当"第一层直返"：命中即绕过模型与检索，未命中才走正常链路

- **来源**：Dify《Boosting Chatbot Quality & Cutting Costs with Annotation Reply》`https://dify.ai/blog/boosting-chatbot-quality-cutting-costs-with-dify-annotation-replies`（113,657 B，2026-12-22 r1521B 实拉；逐串命中 `allows manually editing historical conversations or importing Q&A batches so that similar user questions will be matched and replied with annotated responses first` / `every AI application can only achieve 60% expected performance initially. The remaining 40% requires continuous refinement` / `If there is a match, the corresponding annotated response is returned directly without going through LLMs or RAGs. If no match, the regular workflow applies` / `data handling has an independent RAG (Retrieval Augmented System) mechanism, separate from the knowledge base` / `persists custom annotated responses to reduce LLM requests ... storing production-quality data more reliably for retrieval` / `Fixed responses for sensitive questions` / `Standardized question replies` / `50-100 effective examples` / `at least a 20x potential speedup at no additional cost`）
- **★命中优先于生成**：问题向量化后先比人工标注库，命中就直接返回标注答案，**完全不走 LLM 与知识库检索**；未命中才落回常规链路。这层独立于知识库，因此不会污染 RAG 语料。
- **★三类内容最该被标注**：① 敏感/不该展开的问题（如"你用的什么模型"→固定话术）；② 高频标准化问答（价格、服务范围）；③ 业务方已有的一批标准 Q&A 直接批量导入——业务方比工程师更懂"最佳回答"。
- **★把"初版只能到 60%"当基线**：原文主张应用初次上线只有约 60% 的预期表现，剩 40% 靠上线后持续打磨回复与提示——这决定了必须有一个**不改代码就能改答案**的入口。
- **★与自动语义缓存的分工**：自动缓存存的是"上次模型说了什么"，人工标注存的是"人认可的标准答案"，后者质量可控、可作为微调语料积累（原文提到 50–100 条有效样例即可用于微调）。第三方引述语义缓存可带来约 **20x** 加速——数字来自被引文章，非本文实测。
- **★自判补充（非原文）**：缓存命中最怕过期——价格/政策类标注答案必须带生效日期与复审人，否则会把旧答案当标准答案直返。
- **提升层**：工作流（标注直返层与回退链路）／可复用 Skill（标注库字段与复审模板）。触发词：annotation reply、命中直返、绕过 LLM 与 RAG、60/40 迭代、标注语料转微调。

## r1522B-3 · 检索要先过"证据够不够"这道门再生成：三条路（改查询／换工具／降级）＋ 三条护栏（时延/成本/循环上限）（来源：dify.ai/blog/agentic-rag-smarter-retrieval-with-autonomous-reasoning，111,041 B，2026-12-22 r1522B 实拉；逐串命中 `the retrieval process is one-shot, lacks reasoning, and cannot adjust dynamically if the results are poor` / `assesses the quality of the retrieved documents. If coverage is insufficient or irrelevant, it refines the query, switches tools, or tries a fallback` / `Only after confirming that the evidence is strong does the system proceed to answer generation` / `Multi-step reasoning and retries naturally increase response time` / `Requires thoughtful prompt engineering, retry limits, and fallback rules to avoid loops or tool misuse`）

- **★一次性检索的通病是"先检索后无脑生成"**：把检索放进推理循环后，流程变成：解读需求 → 选工具并**改写查询** → 按元数据/模式**选集合** → 取候选并排序 → **评估覆盖度** → 不够就改查询/换工具/降级 → 证据够了才生成。→ 判据：加一个显式门——"证据不足就不许开始写答案"，这比在提示词里劝"不要编"有效。
- **★三条补救路径要预先定好优先级**：① 改查询（同工具内重写，最便宜）；② 换工具/换集合（向量→关键词→联网，最贵）；③ 降级（返回"没查到＋下一步建议"，而不是硬答）。→ 判据：把"允许降级"写进验收标准，否则模型一定选择编一个答案。
- **★必须设循环上限与三条护栏**：多步推理与重试会推高**时延**、**token/调用成本**，也容易陷入循环或误用工具（原文明确要求 retry limits 与 fallback rules）。→ 判据：给每条检索链设"最多 N 轮、最多 M 次工具调用、超时即降级"，并把每轮的查询与命中记进 trace，便于事后判断是检索差还是生成差。
- **★路由依据是元数据而不是"猜"**：多集合场景按 metadata/schema/历史经验选集合，而不是把所有库混在一起检索。→ 判据：知识库分集合时就为每个集合写清"适用问题类型"字段，让路由有据可依。
- **与 §r1521B-2（标注直返）分工**：那条讲命中人工标注就绕过检索与生成，本条讲**没命中时检索循环怎么做、什么时候停**。→ **提升层**：工作流（检索门与三路补救）／可复用 Skill（护栏三件套：轮次/工具调用/超时）。触发词：agentic RAG、覆盖度评估、证据不足不生成、改查询/换工具/降级、retry limit、集合路由。

## r1524B-4 · 关键词检索也要有"召回集"：16 条查询跑 recall@8，0/16 → 16/16 的四步改造（来源：同上《从第一性原理构建 Personal Agent》`https://www.waytoagi.com/kb/ai-agents/personal-agent-first-principles`，2026-12-22 r1524B 实拉；逐串命中 `我跳过了向量数据库，因为我不想在本地运行嵌入模型，也不想把个人笔记发给第三方嵌入 API` / `为了测试 SQLite 全文搜索，我用昵称、词干和同义词构建了一个 16 查询的召回集` / `原始 FTS5 在 recall@8 上得分 0/16` / `加入 porter 词干提取、别名和关键词列、一个小型同义词映射以及作用域安全的人员扩展后，它在本地以不到 5 毫秒达到 16/16`）；全库 `recall@8` 0，与 `mi-memory` r1266B-3（NFC/NFD 与 Porter 词干边界）不同轴：那条讲匹配语义，本条讲"如何用召回集验收关键词检索"

- **★先有不做的理由**：不引入向量库的两条现实理由——不想在本地跑嵌入模型、不想把私人笔记发给第三方嵌入 API。→ 判据：能在本地 5ms 内解决的检索，别为了"先进"引入外部依赖与隐私面。
- **★验收方法**：自己构造 **16 条查询**（覆盖**昵称、词干、同义词**三类真实说法），量 **recall@8**。原始 FTS5 直接 **0/16**——关键词检索"能用"是错觉。
- **★四步改造，全部是本地零模型调用**：① porter 词干提取；② 别名 + 关键词列；③ 小型同义词映射；④ 人员等实体的作用域安全扩展。改造后 16/16、<5ms。
- **★判据**：任何"检索不好用"的抱怨，先补召回集再谈换引擎；没有 recall 基线就无法判断改造是否真的变好。
- **★提升层**：工具（FTS 配置）／工作流（召回集验收）。触发词：召回集、recall@8、FTS5、porter 词干、别名列、同义词映射、作用域扩展。

## r1524C-2 · Markdown 分块：把"只有标题的块"绑到紧跟的内容块上，别让短标题单独占检索位（来源：docs.openclaw.ai `concepts/memory-search`，2026-12-22 r1524C 实拉；逐串命中 `the builtin engine attaches a heading-only chunk to the following content chunk` / `This keeps short headings from taking search result slots on their own while preserving section context and source line references` / `A final heading with no following content stays searchable` / `Oversized headings already split across chunks keep their fragments` / `Headings with their own recall annotations remain independent, preserving their project scope, triggers, and importance` / `existing builtin indexes rebuild once on the next normal search or sync` / `keyword search remains available if the rebuild cannot finish immediately`）；全库 `heading-only` 0 · `标题块` 0，与 §r1266B-3（NFC/Porter 匹配语义）不同轴

- **★规则一：标题块附着到后继内容块**。否则一个 3 个字的标题就占掉一个结果位，用户点开发现啥也没有；绑上去既保留章节上下文，又保留源码行号。
- **★规则二：末尾没有内容的标题仍然可检索**（不能因为是"孤标题"就丢掉）。
- **★规则三：超长标题已按块拆分的保留其碎片**，不再二次合并。
- **★规则四：带自身召回注解的标题保持独立**——它有自己的项目范围、触发词、重要性，合并会把这些注解稀释掉。
- **★升级迁移的姿势**：分块规则变了 → 老索引**在下一次正常搜索或同步时重建一次**，不改配置、不手工迁移；**重建没完成期间关键词检索照常可用**。
- **★判据**：任何"标题/短块占据检索位"或"点进去是空节"的体验问题，先查分块规则，而不是加更多嵌入。
- **提升层**：工具（索引分块）／工作流（索引迁移）。触发词：heading-only chunk、标题块绑定、孤标题、注解标题独立、一次重建、关键词兜底。

## r1532A-3 · 证据检索不是相似检索：先声明"要满足哪些证据要求"，再要最小证据集，并把缺口与"未决"分开 · 来源：GitHub `HiveForensics-AI/knolo-core`·`README.md`（SHA `5d483336212d7c1c23d50cdc443950d394c4dee2`），r1532A 经 GitHub MCP 实拉

- **★"满足要求"与"命题为真"必须写成两句话**：原文 `SATISFIED` means the declared evidence requirements were met. It does not mean a claim is proven，且 `UNSATISFIED_EVIDENCE_REQUIREMENTS` means those requirements were not met. It does not mean the claim is false；回执本体也只是 `It is an integrity check. It does not mean a claim is proven`。→ 判据：**证据层的结论只能是"证据够不够"，不能顺手升格成"事情真不真"**；报告里两种话要分栏写。
- **★最小证据集检索与"按相似度排序取前 k"是两种查询**：KAR 要的是在**声明的计划**下评估一个命题所需的最小证据集，支撑／反对／限定／时效适用性／权威性都按该计划定型，且评估可重放；原文明确 `It is not a ranked-passage search`，且不替代普通 `query()`。→ 判据：**要下判断时先写"计划"（按什么规则算支撑）**；只给 top-k 段落，模型就只能凭相似度编一个判断。
- **★覆盖报告要三分：满足／缺口／计划未决**：原文 `A coverage report says which supplied evidence requirements are met, which are gaps, and which plans did not decide`。→ 判据：**"未决"不许并进"缺口"**——缺口是证据不够，未决是规则没给出结论，处置方式完全不同（前者去补，后者要先改计划）。
- **★拿不到完整清单就报错，不许打印半份**：目录分页固定 `limit=100`、带 `nextCursor` 才继续、缺省/null/空即停，**最多读 100 页**；更长直接退出报错且 `does not print a partial list`，`400 invalid_cursor` 同样处理；游标**只在与产生它的相同 filters 与 sort 下有效**。→ 判据：**"部分结果"比"没有结果"更危险**——读者会把它当成全集；宁可失败重试。
- **★领域包默认 `review-required`，人不复核就不许当已验证语义**：契约/政策/运营三个 Domain Pack 的成熟度标为 `review-required`，原文 `Human review is still required before those proposals are treated as validated semantics`。→ 判据：**机器生成的规则集默认是"提案"**，要有人签字才进判定链。
- **判重**：本条管**证据要求与命题真值的分层、最小证据集与排序检索的分工、覆盖报告三分、分页不输出半份**；与 §四·分块（块边界）、§r1522B-3（检索证据够不够再生成）、§r1524B-4（召回集验收）不同轴：那几条管召回质量，本条管**判定所需的证据结构**，重叠约 30%。
- **提升层**：工作流（带证据下判断的四步）／可复用 Skill（证据要求清单与覆盖报告模板）。触发词：SATISFIED 不等于为真、integrity check、最小证据集、KAR、不是 ranked-passage、覆盖报告三分、未决不是缺口、不打印部分清单、review-required。

## r1532C-2 · 召回分两条道：便宜道零模型调用，贵道只在"有回忆意图且便宜道没命中"时才开 · 来源：docs.openclaw.ai `concepts/memory-architecture`（17,387 B），r1532C 实拉

- **★第一道全部零模型调用，靠三种固定机制**：① **启动注入**——符合条件的会话在预算内加载 `MEMORY.md`/`USER.md`；② **排序检索**——混合相关度 × 指数新近衰减（**30 天半衰期**）× 重要度乘子；③ **触发器注入**——写入时给条目挂短触发短语，每条入站消息先做一次快速词法＋向量预筛，**强命中（≥0.65）**的条目以紧凑的隐藏上下文块注入，**每轮最多 3 条**。→ 判据：**"每次都要看"的东西不该每次调用模型去判断**；把判断压到写入时，查询时就只剩算术。
- **★重要度在写入时打分，是为了让查询时不需要模型**：重要度 1–10 由**本来就有模型在环的写者**一次性赋分；没有标注的条目按中性排序。原文点明这是 Generative Agents（arXiv:2304.03442）确立的设计结果。→ 判据：**排序信号要在写时算好**；放到读时算，每次查询都要多一次模型调用。
- **★没标注就保持 NULL，老条目不会被偷偷改变命运**：触发器与重要度都以行尾注释存在；两者任一缺失，索引列保持 `NULL`，**旧条目保持中性、也不会成为触发候选，直到有写者补上元数据**。→ 判据：**新增维度宁可空且中性，不要给历史数据回填默认值**——回填等于悄悄改了旧结果的排序。
- **★第二道是"真 agent 跑一轮"，只在两个固定条件同时成立时启动**：① 消息显示**回忆意图**（明确指向过去、时间性措辞、针对先前决定或对话的直接提问）；② **第一道没有强命中**。原文给的依据是：时间性与多跳问题正是扁平检索最弱的地方（LongMemEval, arXiv:2410.10813）。→ 判据：**贵的能力要有明确的开闸条件**；无条件常开就是拿延迟换一个大概率用不上的召回。
- **★触发词匹配要按语言分规则**：触发词按逗号或分号分隔；英文等空格分词语言**整词匹配**；**含中日韩字符的词在消息任意位置匹配**（中文、日文不以空格分词，韩文把助词粘在词上）；**单字词忽略**。→ 判据：**中文触发词不能照搬整词匹配**，否则永远命不中。
- **★自动注入只对 curated 层开放**：日记与转写无论匹配多强都不自动注入，只能走显式检索或第二道。→ 判据：**先分级再谈召回**，不要把"能搜到"和"能自动出现"混为一谈。
- **判重**：本条管**两级召回的开闸条件、写时打分、NULL 中性、CJK 触发词规则**；与 §四·分块（块边界）、§r1522B-3（检索证据够不够再生成）、§r1532A-3（最小证据集）分工：那几条管**证据结构**，本条管**什么时候值得花一次模型调用去回忆**，重叠约 30%。
- **提升层**：工具（召回分道与写时打分）／工作流（回忆意图判定）／可复用 Skill（召回成本分级单）。触发词：two lanes、zero model calls、30 天半衰期、importance 写时打分、trigger ≥0.65 最多三条、NULL 中性不回填、escalation 两个条件、CJK 任意位置匹配。

## r1534A-1 · 检索的上游是写入：记忆要写成"叙事 + 原子"两形，变更默认追加并标记被取代者 · 来源：Hugging Face Blog《Better Agent Memory Starts Before Retrieval》（adaptionlabs，2026-12-17 更新，2026-12-22 r1534A 实拉 136,877B）
- **瓶颈在写入不在检索**：检索只能搜到"已经存在"的记忆，没被提取出来的信息，任何 top-k/阈值/重排都救不回来；反过来写对了，检索就变成一个简单问题。→ 判据：回答"找不到"时先查**这条信息当时有没有被写成记忆**，再动检索参数。
- **双形态写入**：叙事型保留因果与理由（"新 VP 合并供应商，所以从月付改年付"）；原子型逐字保精确事实（续约日 3/31、合同额 240,000、数据必须留欧盟）。强制统一必损其一——丰富摘要丢数字，裸事实丢语境。
- **变更默认追加 + 标记被取代**（superseded）：状态真的演进时新增一条并标出它取代了谁，检索偏向"当前为真"，旧版本留在记录里；不要覆盖或删除，删掉就丢了"为什么改"的语境。
- **不需要知识图谱**：两种表示到位后，"改写入"比"改检索"收益大得多——团队原以为要上图谱，实测不需要。
- **实测数字**（LongMemEval / LoCoMo / BEAM，同一答题模型与评测 harness）：本文系统 90.6 / 88.2 / 61.3，全历史推理 60.6（仅 LongMemEval 可跑），Mem0 OSS 复现 71.6 / 82.2 / 39.7；token 少 97%（长会话）/57%（标准会话），平均延迟 -45%、p95 -67%；知识更新 75.6→94.9、偏好保留 76.7→96.7。
- **判重**：与 §r1311B-3（条目的生效/遗忘/启用三字段）、§r1263A-2（遗忘≠擦除）分工——那两条管**单个条目的时间与删除边界**，本条管**写进去时用哪种表示、状态变了怎么留旧**；全库 `叙事型` 0 命中、`原子型` 0 命中、`write-time` 合并语义 0 命中。
- **★提升层**：可复用 Skill（记忆写入模板：1 条叙事 + N 条原子事实 + superseded 指针）／工作流（落盘前先判形态，再决定追加还是取代）。触发词：write-time memory、narrative vs atomic、superseded、LongMemEval、全历史推理。

## r1539B-1 · 关键词会话检索的口径是"整词、只看人说的、超时不算没有"，与语义检索的边界要写清（来源：docs.openclaw.ai `concepts/session-search.md`（4,674 B，2026-12-22 r1539B 实拉）；逐串命中 `Only user and assistant text is searchable. Tool results, reasoning, and images are not. New messages are searchable at once` / `Query words are literal text. Punctuation is not query syntax` / `If the search times out, narrow it. A timeout does not mean that nothing matches` / `\`indexing: true\`, or a completeness warning, means that results may be incomplete. Retry shortly` / `Hits per search | 25` / `Excerpt | 300 UTF-16 code units` / `Total result | 32 KiB` / `Time | 90 seconds` / `The \`sessions_search\` tool matches whole words only` / `The last word matches as a prefix` / `OpenClaw retries it as literal text` / `Archived transcripts in cold storage are not searched` / `Incognito sessions are never searchable` / `do not pass \`offset\`` / `If the message no longer exists, the history is empty`）

- **★两条检索通道的分工要当场说清**：关键词检索（`sessions_search`）只搜**用户与助手的文本**——工具结果、推理、图片都不进索引；语义检索（`memory_search`）才覆盖"意思相近"。→ 判据：找"我当时说过什么"用关键词；找"我记不清当时怎么表述的那件事"用语义；**找工具输出里的报错，两条都不合适**，得回读该会话的 exec/files 视图。
- **★"整词匹配"意味着中文场景两种查法差异很大**：工具侧按整词匹配，控制台搜索的**最后一个词按前缀匹配**（`session communi` 能命中 session communication）；中日韩查询整词无果时会退化成字面文本重试。→ 判据：中文短词查不到先换成完整词或加引号外的上下文词，别急着断定"没聊过"。
- **★超时与索引进度都不是"没有结果"**：90 秒会超时；超时要缩窄查询，不是换结论。返回里 `indexing: true` 或完整性告警表示**结果可能不全，稍后重试**；导入/回卷的会话是后台索引的，下一次搜索才进。
- **★能搜到的范围有四个明确缺口**：冷存储里的归档会话不参与检索（要打开会话把它恢复出来）、无痕会话永不入索引、控制台只覆盖每个 agent 最近 2,000 条匹配、工具单次最多 25 条、摘要 300 字符、总结果 32 KiB。→ 判据："搜遍了也没有"必须同时排除这四个缺口，否则只是"没搜到可见的那部分"。
- **★命中要回原位，只能走三 ID 且不能带 offset**：结果给 `sessionKey`/`messageId`/`sessionId`，用它调历史接口在该消息处展开（`limit` 控制前后条数，**不要传 offset**）；会话事后被重置也能回，**但消息若已被删则返回空历史**——空历史是"这条没了"，不是"工具坏了"。
- **★不带 `sessionKey` 的搜索会命中你刚问的这句话**：若命中全来自当前会话，说明关键词太泛，换更独特的词或先用会话列表定位会话。
- **判重**：`system/si-safety` 已管**可见域与"摘要含凭据"**（默认 `all` 危险、无痕排除），本条管**检索口径与结果边界**，重叠约 25%；全库 `sessions_search` 0 命中、`indexing: true` 0 命中。
- **提升层**：工具（检索 API 口径）/ 工作流（找不到东西时的排查顺序：换词 → 换通道 → 排缺口）。触发词：literal text、whole words only、prefix on last word、25 hits、300 chars、32 KiB、90 seconds、cold storage、indexing true、three IDs no offset。

## r1541A-2 · 知识库的"可信度"要落成结构化字段：每条结论带证据数组与置信度，改动只在下一轮编译后生效（来源：docs.openclaw.ai `plugins/memory-wiki`，22,380 B，2026-12-23 r1541A 实拉；逐串命中 `Pages carry claims frontmatter so claims can be tracked, scored, contested, and traced to sources` / `Each evidence entry can include kind, sourceId, path, lines, weight, confidence, privacyTier, note` / `Source edits and vault restores take effect only after the next compile` / `keeps pages you edited after the import in a recovery directory` / `reports/claim-health.md` / `reports/contradictions.md` / `reports/stale-pages.md` / `reports/provenance-coverage.md` / `reports/privacy-review.md` / `To rebuild a missing dashboard, run openclaw wiki compile. This does not restore notes or metadata from the deleted file` / `Quote numeric IDs that must keep every digit` / `It is off by default because it changes the prompt`）

- **★结论要能"被打分、被反对、被溯源"，就必须是结构而不是段落**：每条 claim 带 `id / text / status / confidence / evidence[]`，每条 evidence 带 `kind / sourceId / path / lines / weight / confidence / privacyTier`。判据：**没有 `path + lines` 的"来源"等于不可复核**——引用要能落到文件与行号，而不是一个标题。
- **★编辑不即时生效：源改动与库回滚都要等下一次 compile**；`ingest.autoCompile` 只跟导入变化走，自己改的内容得手动 `wiki compile`。回滚会把手改过的页面**留在恢复目录并逐个报出**，中断还能续。判据：**"我改了怎么没变"先查编译，不要重导数据**。
- **★健康度靠九张固定报告，而不是靠感觉**：未决问题、矛盾簇、低置信度页与结论、缺结构化证据的结论、过期页、人物路由卡、关系边、证据类别覆盖率、非公开隐私层待审。判据：**知识库该清理的信号是"缺证据"和"矛盾"，不是"字数少"**——`claim-health` 为空才算结论站得住。
- **★隐私分级是页面级字段、会单独出待审报告**：任何不等于 `public` 的层级都会进 `reports/privacy-review.md`；分享前先看这张表，而不是逐页翻。
- **★编译产物 ≠ 可重建内容**：报告删了能 `compile` 重建，但**不会把笔记与元数据找回来**；写 frontmatter 时数字型 ID 必须加引号，YAML 锚点/别名会让注释丢失。
- **★把摘要塞进提示是"默认关"的开关**：`context.includeCompiledDigestPrompt` 会往记忆提示段追加紧凑快照（top 页/结论数/矛盾数/置信与新鲜度限定），因为**它改变提示**所以默认不开。
- **提升层**：模型（把结论写成可核验结构）／工具（claims/evidence 字段与 compile 时机）／工作流（按九张报告做清理）。触发词：claims frontmatter、evidence path+lines、compile 才生效、claim-health、contradictions、privacy-review、digest 默认关。

## r1543A-2 · 谁能读到哪个分区：Knowledge 调用者矩阵、scope 扣留与容量硬护栏（来源：docs.openclaw.ai `plugins/knowledge/stores-and-access`，10,579 B，2026-12-23 实拉）
- **★调用者是矩阵不是层级**：`operator.read` **只能读、不能保存**；owner 会话里的 agent 读该 agent 的私有分区；会话里的 agent 只能读写该会话分区；被授过权的会话读私有分区、未被授的仍只有自己分区；spawn 出的子会话**继承父的分区**；**沙箱会话一律 denied**。→ 判据：检索域里没有"我是管理员所以能写"，能力要按调用者逐格列。
- **★scope 不匹配是"扣留"而不是"降级"**：记录自带 store 归属 scope，必须与所在分区一致（`visibility: private`，或 `visibility: conversation` + `sessionId`）；**缺失或不匹配的记录根本不给检索**；history 记谁写了哪次修订。→ 判据：迁移/复制记录先修 scope，否则表现为"数据在、搜不到"，最容易被误判成索引坏了。
- **★容量与完整性是硬护栏，宁可失败不给半份**：单记录含 frontmatter ≤**5,000,000 UTF-8 字节**；ontology 与 manifest ≤**64 KiB**；目录深度 **8**；单次分区扫描 **100,000** 条目，官方明说这是**跑飞护栏不是容量预算**；frontmatter 嵌套 ≤20；诊断每次最多 1,000 条且标注截断；**扫描不完整即整体失败**；软链接与硬链接一律拒收。
- **★store 只在首次使用时创建；丢了目录/manifest/db 只报 unavailable，绝不用空库顶替**（与知识治理侧"备份三件套"互补：那条讲要备哪三件，本条讲缺一片就别启动）。
- **判重**：`caller authority` / scope 扣留 / 容量六项全库 0 命中；与 r951B-2（授权三分、无 save-only）分工：那条讲**授什么档**，本条讲**谁被问、读到哪、超限怎么办**。**提升层**：模型（检索域隔离与 scope 语义）／工具（容量护栏）／工作流（迁移前先修 scope）。

## r1547B-2 · 原词检索与会话检索的边界：默认全网关可见、摘要不掩码（来源：docs.openclaw.ai `concepts/session-search`，4,674 字符，2026-12-23 r1547B 实拉；逐串命中 `Session search finds exact words in past conversations` / `Only user and assistant text is searchable` / `4096` / `25` / `300` / `32 KiB` / `90 seconds` / `Query words are literal text. Punctuation is not query syntax` / `A search without sessionKey can match the question you just asked` / `A timeout does not mean that nothing matches` / `By default (tools.sessions.visibility: "all"), an unsandboxed agent can search sessions of every agent on the Gateway, including other people's conversations` / `Excerpts are not masked and can contain credentials`）

- **★两种检索别混用**：会话检索是**精确词语**匹配历史对话（只要用户与助手正文，**工具结果、推理、图片不索引**）；要按意思找、或找已保存的记忆文件，用语义记忆检索。拿语义检索找"原话"、拿原词检索找"同义说法"都会空手。
- **★硬限制先记住，才不会误判"没有"**：查询 ≤4,096 码元、每次最多 **25** 条、每条摘要 **300** 码元、总结果 **32 KiB**、限时 **90 秒**；查询词是字面文本，**标点不是语法**；超时≠无结果（要缩小范围重试，不是判定不存在）。
- **★不带会话键的搜索会命中你刚问的这句话**：命中的全是当前会话时，换更独特的词，或先用列表定位会话。
- **★隐私默认值很激进**：默认 `visibility: "all"`，**未沙箱的代理能搜到网关里所有人的会话**，**摘要不掩码、可能含凭据**。给个人用要收紧到 `agent`/`tree`/`self`，或直接关跨代理访问；按人分会话并**不**限制工具看到什么。
- **★定位靠三元组**：结果给 `sessionKey`+`messageId`+`sessionId`，用这三个把对话重开到该消息（即使会话后来被重置）；`indexing: true` 或完整性告警表示**结果可能不全**，稍后重试。
- **提升层**：工具（检索参数与限额）／工作流（何时用原词、何时用语义）／可复用 Skill（"检索默认值=隐私暴露面"）。

## r1552A-1 · 检索质量要按"金题（问题+期望块）"回归，金题三态会静默掉出评测，失败先分"没召回"与"排太低"（来源：docs.dify.ai `en/cloud/use-dify/knowledge-base/test-and-tune`，185,831 B HTML / 2,491 词，2026-12-23 r1552A 一手实拉；逐串命中 `Golden Questions` / `Draft` / `Stale` / `Paused` / `Retrieval miss` / `Low score` / `Promote to golden` / `Run evaluation` / `passes only when each one finds its expected chunks`）

- **★一条金题 = 一个用户会问的整句 + 它必须命中的块**：测试检索用**用户真会问的整句**，不要用关键词串（关键词命中不等于能答问）；同一问题在**每个检索深度各跑一次**，取最稳定命中者当默认深度。→ 判据：只用"关键词能搜到"验收的检索，上线后必然被真实问句打穿。
- **★金题有三种状态会静默退出评测，覆盖率是虚的**：`Draft`（还没挂期望块）、`Stale`（期望块随文档重传/同步已消失）、`Paused`（块所属文档被禁用）——它们**不参与评测**。→ 判据：报"金题全过"前先数一遍三态，`Stale` 是文档一改就悄悄失效的那种，最容易把回归网戳成筛子。
- **★坏例两分法决定改哪里，改错方向只会更差**：`Retrieval miss`（压根没召回）→ 先查**索引方式**是否适配该文档，再加深检索深度 / 提 top K / 降分数阈值，**代价是更多无关块**冲进上下文；`Low score`（召回了但排太低）→ 换/加**重排（rerank）模型**，这时候加宽召回没用。→ 判据：命中率低先看是"没进来"还是"进来排后面"，两者药不同。
- **★坏例变资产的闭环**：`Replay` 复现 → 改设置/模型 → 再 `Promote to golden` 固化成回归题；线上工作流/Agent 漏召回会**自动开坏例**，所以要定期清这些自动开的单。
- **★改完必须全量重跑，且用应用实际用的检索模式**：`Run evaluation` 会拿当前设置重跑全部**活跃**金题，**每条都命中期望块才算 pass**；"以前能过、现在不过"＝刚改的那一处是元凶，先回滚再重试，而不是继续叠改动。
- **提升层**：工作流（检索回归闭环）／可复用 Skill（金题三态与两分归因）／工具（Evaluations、检索深度、rerank）。触发词：golden questions、期望块、Stale、Draft、Paused、retrieval miss、low score、rerank、promote to golden。

## r1553A-1 · 检索深度是三套机制不是"更聪明"；改设置的代价差一个数量级（来源：docs.dify.ai `en/cloud/use-dify/knowledge-base/retrieval-settings`，185,367 B HTML / 428 词，2026-12-23 r1553A 一手实拉；逐串命中 `Matches your question against chunks by meaning and by keywords` / `follows the knowledge graph from your question to chunks about related subjects` / `Breaks a complex question into sub-questions, searches each widely, and uses section titles and summaries to decide which sections to read` / `Changing it costs no tokens` / `Changing it regenerates vectors for every document and costs tokens` / `Adjust one setting at a time and retest`；全库 `follows the knowledge graph` 0 · `costs no tokens` 0）

- **★三档深度差在"怎么找"，不在"找得多少"**：`Fast`＝语义＋关键词并行匹配（最快，够答直问，默认从这档起步）；`Deep`＝网撒更宽，并**沿知识图谱从问题走到相关主题的块**（答案跨相关主题而 Fast 老是漏时用）；`Research`＝**把复杂问题拆成子问题分别广搜**，再用**章节标题与摘要决定读哪几节**（最慢最贵，只给"要搜好几次"的问题）。Deep/Research 额外调推理模型做规划，Fast 不调。
- **★改设置的代价分三档，动手前先估账**：换 `System reasoning model` **不花 token**（已索引文档保留旧模型产物，要按新模型重建只能逐篇 `Re-index`）；换 `Embedding model` **全量重算向量、花 token**；换 `Rerank model` 只重排已有结果（最便宜）。→ 判据：调参顺序永远是 rerank → 深度/topK/阈值 → 最后才动 embedding。
- **★一次只改一个再重测**：原文 `Adjust one setting at a time and retest, so you can tell whether each change worked`；叠加改动等于放弃归因。
- **★topK 与阈值是一对反向旋钮**：topK 高＝上下文多但噪声多，低＝聚焦但漏块；阈值高＝只留近匹配**可能一条都不返回**，低＝放进来一堆远匹配。→ 判据：报"检索不到"先看是不是阈值把自己卡死了。
- **判重**：`## r1552A-1` 讲金题回归与"每深度各跑一次"的验收法，本条讲**三档深度的内部机制与改设置的代价梯度**，互补不重复（重叠约 35%）。
- **提升层**：工作流（调参次序与代价预算）／可复用 Skill（深度选择三问：问题是否跨主题、是否要多轮搜、能否容忍延迟与 token）。触发词：retrieval depth、Fast/Deep/Research、knowledge graph、sub-questions、Re-index、costs no tokens、score threshold、top K。

## r1560B-1 · 检索查询要写成"单意图 + 一个约束"，查完先验首条身份；只重试一次，0 结果不许当数据（来源：GitHub `nextlevelbuilder/ui-ux-pro-max-skill`·`.claude/skills/ui-ux-pro-max/SKILL.md`（SHA `bf4593306c4fa9487cadeef295240305b5b1f7b1`，2026-12-23 r1560B 经 GitHub MCP 实拉全文）；逐串命中 `Build each query around one dominant intent` / `using 2-5 meaningful terms and one useful constraint such as product, platform, or interaction` / `Verify the returned domain/category, top result identity, and fit for the user's product and platform before applying it` / `Retry once with a narrower rewrite or explicit domain/stack when output is empty or off-topic` / `If that retry fails, state that no verified match was found and label any general guidance as a fallback` / `Do not persist unverified output` / `Never present a 0-result search as if it returned data`；全库 `dominant intent` 0）

- **★一次检索只服务一个主导意图，配 2–5 个实词 + 一个约束**：约束取"产品类型 / 平台 / 交互方式"里最相关的那一个——把整段需求清单塞进去，检索面会被拉平，首条变成"什么都不像"的中间态。→ 判据：**两个意图要发两次**，别指望一次查询兼顾。
- **★命中不等于对，先验三件事再采用**：返回的领域/分类正确吗、首条的身份（是不是你以为的那条）对不对、对当前产品与平台成不成立。→ 判据：**只看"有结果"就采用**，等于把自动领域识别误判当成事实。
- **★只准重试一次，且是"改窄"或"指名领域/栈"**：空结果或跑题时，第二次必须收窄或显式指定，不许换一批不相关的关键词乱撞；第二次仍不成，就**明确说"没有可验证的匹配"**，并把任何通用建议标成回落建议。
- **★未验证的产出不落盘；0 结果不许包装成数据**：查询结果在验证通过前不得写入持久文件（`Do not persist unverified output`）；空结果要么按索引缺失处理、要么明说是内置默认，**不得把 0 结果当检索结果呈现**。
- **判重**：`只重试一次` 在库内多为"工具/网络重试"语义（17 文件），本条限定为**检索重试的收窄规则 + 首条身份校验 + 未验证不落盘**，与 `r1552A-1`（金题回归、没召回 vs 排太低）分工：那条评**检索系统质量**，本条是**单次查询的使用纪律**，重叠约 25%。**提升层**：工作流（一问一验一重试）/ 可复用 Skill（查询契约四句）。触发词：dominant intent、2–5 terms、verify top result identity、retry once narrower、no verified match、do not persist unverified、0 结果不当数据。

## r1570A · 倒排索引跳跃指针：在有序 posting list 上用 skip pointer 跳过不可能命中的段，交集成本从线性降到近次线性（KI · 2026-12-23 实拉，3 独立域一手；全文 `references/r1570A_倒排索引跳跃指针.md`）
- 独点1：倒排表按文档 ID 升序存储，合并两个 postings 时若当前 ID 差距大，可用跳跃指针直接跳到下一个可能交点
- 独点2：跳跃粒度是空间与时间的权衡：间隔小则指针多、索引膨胀与构建慢；间隔大则跳不准、比较次数回升；常见经验取 √L 或按块长设定
- 独点3：短 posting list 与高选择性 query 上跳跃指针反而亏（额外指针存储与分支）；与 WAND/MAXSCORE 等基于上界的剪枝属于不同优化位
- 来源标注（2026-12-23）：https://www.comp.nus.edu.sg/~kanmy/courses/3245_2015/w3.pdf；http://informationretrieval.org；https://www.cis.lmu.de/~hs/teach/14s/ir/pdf/02voc.flat.pdf ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。

## r1583B · 布隆过滤器：用 m 位数组与 k 个哈希做常数空间成员测试：报「不在」必真、报「在」可能假阳性（KI · 2026-12-23 实拉，4 独立域一手；全文 `references/r1583B_布隆过滤器.md`）
- 独点1：空表全 0；插入时对 k 个哈希位全置 1；查询时任一位为 0 即必不存在，全为 1 则「可能存在」，永不产生假阴性
- 独点2：最优哈希数 k=(m/n)ln2，此时假阳性率约 (1−e^{−kn/m})^k ≈ 0.6185^{m/n}；每元素约 10 bit 可把误判压到约 1%
- 独点3：标准布隆不支持删除（共享位不能清零）；需删除改计数布隆（计数溢出风险）或布谷鸟过滤器；本地检索适合前置剪枝、不适合当精确存在性证据
- 来源标注（2026-12-23）：https://www.wikiwand.com/zh/articles/Bloom_filter；https://baike.baidu.com/item/%E5%B8%83%E9%9A%86%E8%BF%87%E6%BB%A4%E5%99%A8/5384697；https://people.cs.umass.edu/~cmusco/CS514F20/slides/lecture6/lecture6Compressed.pdf；http://cglab.ca/~morin/publications/ds/bloom-submitted.pdf ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。

## r1596C · TOON 紧凑编码：面向表格/同构对象数组的紧凑文本格式，用一次表头＋行值减少重复键名的 token 开销（KI · 2026-12-23 实拉，3 独立域一手；全文 `references/r1596C_TOON.md`）
- 独点1：TOON（Token-Oriented Object Notation）针对 LLM 上下文把同构对象数组写成「键名列＋数据行」，避免每行重复 JSON 键名；官方与 jsontotoon 报告在特定基准上可显著低于 JSON 的 token 数
- 独点2：适用边界是同构、扁平、字段多、行数多的数据；嵌套深、字段稀疏或异构数组时压缩收益塌缩，甚至不如 JSON 可读与稳健
- 独点3：验收不能只看 token 节省率：必须同题对照模型解析准确率与下游任务结果，并保留 JSON 作回退；格式节省的 token 若换来结构误读即为负收益
- 来源标注（2026-12-23）：https://toonformat.dev/；https://jsontotoon.com/blog/how-toon-reduces-your-llm-token-costs-by-60；https://jsontotoon.com/blog/json-vs-toon-for-llms ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。
## r1562C-1 · 检索证据 sidecar 的真实边界：摘要让"后改"可被发现，但不是签名；查询逐字入档所以别写秘密（来源：GitHub `sickn33/agentic-awesome-skills` `docs/users/aas-core.md`（SHA `63d0205fa12ca87a58d775069141237b83c0fc82`，2026-12-23 r1562C 重拉）；逐串命中 `Keep secrets and private project content out of search queries because the sidecar records those queries verbatim` / `The digest makes later edits detectable but is not a signature or cross-session identity attestation` / `callers cannot inject or replace historical tool calls` / `a standalone inspector can verify structure and digests, not who produced the file` / `The caller cannot supply a replacement historical trace` / `require-evidence` / `publishes the complete directory with one rename`）
- **★证据文件能证明"没被改过"，不能证明"谁生成的"**：摘要只让**后续编辑可被发现**，原文明确它 **is not a signature or cross-session identity attestation**；"不可伪造"的窄含义只是"调用方无法注入或替换历史工具调用"，独立检查器只能验结构与摘要、**不能验文件作者**。→ 判据：把 sidecar 当"签名/身份凭证"用是误用；要身份得另加签名，别指望摘要。
- **★检索查询逐字入档，所以查询本身是泄露面**：原文要求 **secrets、凭证、私有源码、个人信息都不要写进 `search_skills` 查询**，因为 sidecar 把查询**原样记录**；同理仓库证据引用是相对路径、不含文件内容与绝对路径。→ 判据：检索前先做"这句查询能不能被人看见"的自检；敏感内容改写为抽象描述再检索。
- **★trace 由服务端会话状态产出，调用方不能补造**：导出时调用方只提供能力台账，**历史 trace 由服务端取**（`The caller cannot supply a replacement historical trace`），非确定性的运行期观察**不进 canonical 证据摘要**。→ 判据：想让某次检索可审计，必须在检索当下就开记录，事后无法补录。
- **★发布用"新目录 + 一次 rename"避免半成品态**：同时产出清单与证据时，目标目录必须不存在，先写私有暂存文件再整体 rename 发布（`require-evidence` 强制两者成对）。→ 判据：分两次写同一目录会出现"清单已在新、证据还是旧"的中间态；交付成对工件一律整目录原子发布。
- **判重**：`not a signature` 0 · `selection evidence` 仅 `wb-code-review` 的评审语境 · `verbatim` 37 处但无一条谈"查询入档即泄露面"。**提升层**：工作流（检索留证的正确用法与禁区）／可复用 Skill（敏感查询改写规则）。触发词：selection evidence、sidecar digest、verbatim query、attestation、require-evidence。

## r1563C-1 · 检索源"互斥不叠加"：一次只用一种搜索，且白名单不可被降级绕过（来源：docs.openclaw.ai `plugins/codex-harness/runtime-behavior`（5,906 字符），2026-12-23 r1563C 一手实拉；逐串命中 `A turn uses either Codex's hosted web_search or OpenClaw's managed web_search, never both` / `Hosted search unavailable and allowedDomains set` → `None, so the domain limits can't be bypassed` / `"cached" search uses live access on unrestricted turns` / `A supervised chat has no hosted search until its model is selected`）
- **★两个搜索源互斥，绝不双开**：一轮只用内置 hosted 搜索**或**宿主托管搜索之一。选择规则：启用搜索但**没选托管 provider** → 用内置；**选了托管 provider** 或内置不可用/被禁 → 用托管；`tools.web.search.enabled: false` 或无工具的 run → 都不用。→ 判据：两源叠加会带来双重计费、重复抓取与结果不一致，配置上就要做成互斥开关。
- **★降级不能绕过白名单**：内置搜索不可用**且**设了 `allowedDomains` 时，结论是**完全不用搜索**——原文 `so the domain limits can't be bypassed`。→ 判据：任何"备用通道"的判定顺序里，安全约束（域名白名单）优先于可用性；否则降级路径就是越狱路径。
- **★"缓存"不是免网络的借口**：`"cached"` 搜索在**无限制轮次**走实时访问；受限轮次才只能用缓存。→ 判据：别把 cached 当默认省流量策略，它对结果新鲜度没有承诺。
- **★受监督会话先选模型才有搜索**：模型未定之前完全没有 hosted 搜索，需先选模型再重试。→ 判据：排障顺序是先看"这轮有没有选定模型"，再怀疑搜索服务。
- **判重**：`never both` 全库 2 处均在 hermes 会话生命周期（投递与续答互斥），与检索源无关；`allowedDomains` 到 `can't be bypassed` 的组合未落过；重叠约 20%。**提升层**：工具（搜索源互斥配置）／工作流（降级判定顺序：安全约束 > 可用性）。触发词：hosted vs managed search、never both、allowedDomains、cached search、supervised chat。
- **r1602B-1** Agent 知识库访问边界：Chatbot/legacy Agent/Text Generator 搜不了；关 Workflow access 停全部工作流（含测试），关 API access 同时断已发布 Agents 与 Service API；Coding Agent 走 MCP Connector（按语义、只选开了 Personal agents 的库、可 token `KNOWLEDGE_MCP_TOKEN`）或 Dify CLI（像文件夹浏览、只精确词、不语义），撤权在下一次请求生效（来源：Dify docs 2026-12-25 r1602-B 实拉 `https://docs.dify.ai/en/cloud/use-dify/knowledge-base/use-knowledge-in-apps.md`；逐串命中 `Chatbot, legacy Agent, and Text Generator apps can't search an agent knowledge base` / `always at the Fast retrieval depth` / `The same switch cuts off the Service API` / `browses documents like files in folders` / `Allow members to connect personal agents`）→ 全文见 `references/knowledge-base.md` §r1602B-1；本行仅留路由。

- **r1608B-1** Agent KB 更新守恒：同名上传追加第二篇不覆盖；更新失败旧版继续服务；删源不删文档；临时过期用 disable；Source stale=从未成功或>7 天未同步；Query outcomes 分 No evidence / Low confidence（仅开 Score Threshold 时出现）/ Answered；chunk 上限 1,200 字符（来源：Dify docs 2026-12-25 r1608-B 实拉 `maintain-knowledge-base.md` 4,891B `e5cbea3edfc8` + `review-indexed-documents.md` 3,630B `a45b1fe87573`；逐串命中 `Uploading a file with the same name adds a second document instead of replacing the first` / `retrieval keeps serving it until the update goes through` / `Removing a source doesn't delete its documents` / `last successful sync was more than 7 days ago` / `It appears only while **Score Threshold** is on` / `Chunks are capped at 1,200 characters`）→ 全文见 `references/knowledge-base.md` §r1608B-1；本行仅留路由。
- **r1608B-3** Agent KB vs Classic KB 选型矩阵：新项目/自动追新/质量看板/MCP+CLI 外接选 Agent；要 Chatbot 兼容、自控分块或 Knowledge Pipeline、外部知识库、单文件 50 MB 选 Classic；Agent 每源独立计划同步 + Overview 监控，Classic 手动同步 + 无监控 + 仅 Service API；Agent 不能转回 Classic，两类共享权限/配额/限流/API Key（来源：Dify docs 2026-12-25 r1608-B 实拉 https://docs.dify.ai/en/cloud/use-dify/knowledge/overview.md 5,432B `0181bb9688d8`；逐串命中 `Each source syncs on its own schedule` / `Notion and website documents sync by hand` / `MCP Connector` / `Dify CLI` / `agent knowledge bases can't be turned into classic ones` / `Both kinds share the same permission choices, document quota, request rate limit, and knowledge base API keys`）→ 全文见 `references/knowledge-base.md` §r1608B-3；本行仅留路由。
