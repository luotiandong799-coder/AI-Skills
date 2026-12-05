---
name: local-semantic-search
description: >-
  本地语义搜索：在个人电脑上按「意图」而非关键词找内容。覆盖本地文件搜索、PDF 搜索、工作资料查找、历史记录检索、图片与文档关联搜索。核心是理解用户需求后找到相关内容，而非字符串匹配。当用户要在本机找资料、搜历史对话/文档、按意思查文件、跨 PDF 与笔记关联检索时使用。触发词：帮我找、本地搜索、搜一下我的、按意思搜、相关文件、历史记录里、之前那个文档、跨资料检索、语义搜索、找讲过的内容。不适用：联网全网搜索（走 web-scrape/agent-reach）、精确文件名查找（用 Glob/Grep）。
version: 1.5.0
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

- **默认限制目录**：只允许在用户显式授权的目录检索（如 D:/腾讯AI、工作文档目录），不扫系统盘/其他用户目录。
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
