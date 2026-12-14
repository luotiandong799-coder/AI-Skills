# local-semantic-search 知识库

## r1227A-1 · 查询按任务加 instruction，文档只嵌一次
- **来源**：Hugging Face `allenai/specter3` 2026-12-08，正文 15,353 字 / `eddc4a60f712`，2026-12-11 r1227A 本轮实拉；逐串命中 `SPECTER2 uses adapters to switch between tasks, while SPECTER3 follows task instructions` / `embeds each query with a task-specific instruction and compares it with papers that were embedded once without prompts` / `in paper recommendation, the query is itself a paper, so SPECTER3 can use a single stored embedding for both the query paper and search candidates` / `whole papers of up to 32,000 tokens` / `compression-aware objective`。
- **判据**：任务差异放查询侧 instruction，文档侧只存一份无提示向量；推荐场景查询文档同构可复用同一向量；长文档窗口与压缩目标训练时评估。
- **提升层**：工具 / 工作流。

## r1227A-2 · 相关性信号不完整：BM25 跨 query 补难负例，LLM 标签 cross-encoder 过滤假负例
- **来源**：同上 `eddc4a60f712`；逐串命中 `These relevance signals are incomplete` / `a paper that wasn’t cited, clicked, or quoted may still contain useful evidence` / `we used BM25 ... to add candidate documents from other queries in the same task to the pool of potential negatives` / `a cross-encoder ... trained on LLM labels to filter out candidates that may actually be relevant` / `ModernBERT filter`。
- **判据**：未引用/未点击不等于不相关；难负例从同任务其他 query 的 BM25 候选补；假负例用 LLM 标签训练的 cross-encoder 过滤；评测集同口径过滤。
- **提升层**：工作流 / 可复用 Skill。

## r1227A-3 · 索引压缩按“存储预算 vs 检索质量”双目标选
- **来源**：同上 `eddc4a60f712`；逐串命中 `Matryoshka learning, which produces useful embeddings at multiple dimensions` / `binary quantization that uses 32x fewer bits per dimension` / `options for reducing the storage requirements of large search indexes while balancing retrieval quality`。
- **判据**：Matryoshka 多维度截断与二值量化（每维 32× 更少 bit）都要在训练时评估；按存储预算与质量损失双目标选档，不按单一压缩比。
- **提升层**：工具 / 可复用 Skill。

## r1228A-3 · 检索增益归因：同权重 closed-book 对照、答案键不入库、桥接题防抄
- **来源**：Hugging Face `SeaWolf-AI/stop-baking-facts-into-weights-coldweight-takes-a` 2026-12-05，正文 9,184B / `83b0cf310284`，2026-12-11 r1228A 本轮实拉；逐串命中 `changed nothing in its weights` / `The only change was where the knowledge lives` / `The benchmark's answer key was never placed in the store or the prompt; the store was built from independent, publicly available reference text` / `Bridge questions cannot be answered by copying. The answer is in neither sentence alone` / `a small amount of well-targeted evidence, with room left for the model to think, beat long multi-passage context`。
- **判据**：同模型同题同解码，只切换 closed-book 与 evidence-supplied；答案键不入库不入 prompt；桥接题验证不是抄答案；证据少而准，记录 token 成本。
- **提升层**：工作流 / 可复用 Skill。

## r1226B-3 · 检索先保候选池召回：候选 top30 漏 19–33% 时重排救不回；按块类型等额配额 + 交换框定，答案常在短回复里（来源：Hugging Face `recall-eval` 2026-12-09，正文 10,740B / `113472d085ad`，2026-12-11 r1226B 本轮实拉；逐串命中 `BM25's top 30 misses the answer for 19% to 33% of the questions, so the reranker never sees it` / `Swapping in other cross-encoders with ... improves the ranking, but cannot recover those` / `Attaching the prompt that opened the exchange, the assistant's closing message, and the next prompt raises found@8 sharply` / `while keeping the median reply size in check` / `When every block competes in a single pool, tool_result chunks crowd out dialogue before the reranker runs` / `Running the hybrid search once per block type (text, thinking, tool_use and tool_result) and giving each an equal share of the pool` / `chunks each block and fuses semantic search ... with BM25 to fill its 30-candidate pool`）

- **★候选召回是上限，重排只能在上限内排序**：BM25 top30 在 coding-agent 记录上漏 19%–33%，换更好的 cross-encoder 也救不回未进池的答案。→ 判据：**先单独测 top30 召回，再谈 reranker 分数**；候选里没有，重排再好也是零。
- **★答案常不在讨论段，而在“交换”的收尾短句**：检索可能命中铺垫讨论，真正答案在用户一句“就第二个”或结束总结里；索引时把开启该交换的 prompt、assistant 收尾、下一条 prompt 一起挂上。→ 判据：**按“交换”而不是单条消息切块**；只索引单条消息会漏掉指代答案。
- **★按块类型分池、等额配额**：text/thinking/tool_use/tool_result 各跑一次检索、各占候选池一份；否则 tool_result 会挤掉对话，重排前答案就没位。→ 判据：**先看池里各类块占比**；工具输出多时，等额配额比统一池更稳。
- **★混合检索在块级做**：块级语义 + BM25 融合填 30 候选，比整条消息 BM25 更能接住“换了词的同概念”。→ 判据：**先混合填池，再 cross-encoder 重排**；顺序反了会把关键词通道浪费。
- **与既有混合检索/RRF 条目的分工**：已有条目管向量+关键词双路、RRF、重排；本条补**候选召回上限、交换框定、块类型等额配额、工具输出挤占**，重叠约 45%，独有增量 >55%。→ **提升层**：工具（分池检索与配额）/ 工作流（先召回后重排）/ 可复用 Skill（检索瓶颈诊断单）。触发词：top30 recall、reranker never sees、exchange framing、closing message、equal share per block type、tool_result crowd out、chunk-level hybrid。


## r1311B-1 · 非结构化文档先“编译”成六种结构化产物（KB 镜像）（来源：GitHub `infiniflow/ragflow`·`docs/guides/knowledge_compilation/overview.md`，SHA `22e05cac7910f5d51e467b4446e1f3da9dcedee2`，2026-12-14 r1311B 实拉）
- 六种产物对应六种信息形态：关系→图谱；层级与主题→知识树；章节页码→页索引；单主题发散→思维导图；带时间事件→时间线；主题互链且厚→知识页。
- 顺序是“先看文档长什么样再选产物”：先判信息骨架（关系/层级/章节/时间/主题/互链）再定产物。
- 产物是检索的辅助先验而非替代：要能回答“它帮我缩小了哪个检索维度”。与「分块 chunking」分工：那条管块边界，本条管整篇级结构产物选型；重叠约 25%。

## r1311B-2 · 解析完成 ≠ 产物就绪；缺产物先查日志待办，放量前先小样本试点（KB 镜像）（来源：同上 overview.md，2026-12-14 实拉）
- 两段完成两个时间点：文档解析与产物加工分开完成，Wiki 生成与合并更晚；“解析成功但产物没出来”是正常中间态。
- 报故障前必须有日志证据：先看编译状态与 `Logs > Dataset` 的待办/错误；有 pending → 等，有 error → 才是故障；无证据重跑会叠加重复产物。
- 放量前小样本验收：先挑代表性文档确认产物结构与质量，再整库处理。
- 与 `r1226B-3` 分工：那条管候选池召回上限；本条管异步产物完成判定与灰度节奏。