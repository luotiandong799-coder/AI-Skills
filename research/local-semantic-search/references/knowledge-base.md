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

## r1474C-3 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。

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

## r1524B-4 · 关键词检索也要有"召回集"：16 条查询跑 recall@8，0/16 → 16/16 的四步改造（来源：同上《从第一性原理构建 Personal Agent》`https://www.waytoagi.com/kb/ai-agents/personal-agent-first-principles`，2026-12-22 r1524B 实拉；逐串命中 `我跳过了向量数据库，因为我不想在本地运行嵌入模型，也不想把个人笔记发给第三方嵌入 API` / `为了测试 SQLite 全文搜索，我用昵称、词干和同义词构建了一个 16 查询的召回集` / `原始 FTS5 在 recall@8 上得分 0/16` / `加入 porter 词干提取、别名和关键词列、一个小型同义词映射以及作用域安全的人员扩展后，它在本地以不到 5 毫秒达到 16/16`）；全库 `recall@8` 0，与 `mi-memory` r1266B-3（NFC/NFD 与 Porter 词干边界）不同轴：那条讲匹配语义，本条讲"如何用召回集验收关键词检索"）

- **★先有不做的理由**：不引入向量库的两条现实理由——不想在本地跑嵌入模型、不想把私人笔记发给第三方嵌入 API。→ 判据：能在本地 5ms 内解决的检索，别为了"先进"引入外部依赖与隐私面。
- **★验收方法**：自己构造 **16 条查询**（覆盖**昵称、词干、同义词**三类真实说法），量 **recall@8**。原始 FTS5 直接 **0/16**——关键词检索"能用"是错觉。
- **★四步改造，全部是本地零模型调用**：① porter 词干提取；② 别名 + 关键词列；③ 小型同义词映射；④ 人员等实体的作用域安全扩展。改造后 16/16、<5ms。
- **★判据**：任何"检索不好用"的抱怨，先补召回集再谈换引擎；没有 recall 基线就无法判断改造是否真的变好。
- **★提升层**：工具（FTS 配置）／工作流（召回集验收）。触发词：召回集、recall@8、FTS5、porter 词干、别名列、同义词映射、作用域扩展。

## r1524C-2 · Markdown 分块：把"只有标题的块"绑到紧跟的内容块上，别让短标题单独占检索位（来源：docs.openclaw.ai `concepts/memory-search`（2026-12-22 r1524C 实拉；逐串命中 `the builtin engine attaches a heading-only chunk to the following content chunk` / `This keeps short headings from taking search result slots on their own while preserving section context and source line references` / `A final heading with no following content stays searchable` / `Oversized headings already split across chunks keep their fragments` / `Headings with their own recall annotations remain independent, preserving their project scope, triggers, and importance` / `existing builtin indexes rebuild once on the next normal search or sync` / `keyword search remains available if the rebuild cannot finish immediately`）；全库 `heading-only` 0 · `标题块` 0，与 §r1266B-3（NFC/Porter 匹配语义）不同轴）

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

## r1602B-1 · Agent 知识库访问边界：旧应用搜不了、Workflow/API 两个总开关会连带停用，Coding Agent 两条通道语义不同（来源：Dify docs 2026-12-25 r1602-B 实拉 `https://docs.dify.ai/en/cloud/use-dify/knowledge-base/use-knowledge-in-apps.md` 7,143B `b3fd24f9147f`；逐串命中 `Chatbot, legacy Agent, and Text Generator apps can't search an agent knowledge base` / `To stop every workflow from searching the knowledge base, test runs included, turn off **Workflow access**` / `Workflows that already use it fail at that node until you turn it back on` / `always at the Fast retrieval depth` / `The same switch cuts off the Service API` / `browses documents like files in folders and finds exact words, but doesn't search by meaning` / `Allow members to connect personal agents` / `Every member's connections pause, and new ones are blocked` / `Each change applies from the agent's next request`；双键来源+Dify agent knowledge base access 0，`Workflow access` 仅 r1600C-9 迁移段提及）

- **★应用类型有硬门槛**：Chatbot、legacy Agent、Text Generator **不能搜索 Agent 知识库**；要基于 Agent 知识库回答，必须把应用重建为 Chatflow 或 Agent。新 Agent 在配置里加库后，**由 Agent 自己按库名与描述决定何时查，且始终使用 Fast 检索深度**，没有可选 Deep/Research 的开关。
- **★两个总开关各自连带什么**：关某库 **Workflow access** → 停止所有工作流（**包含 test runs**）搜索该库，已经引用它的工作流会**在该节点失败直到重新打开**；关 **API access** → 已发布 Agents 仍继续运行但搜不到该库，**同一开关也切断 Service API**。
- **★Coding Agent 两条只读通道语义不同**：**MCP Connector** 像应用一样**按语义搜索**，每条结果链接回 Dify 文档；只能选在设置中开了 **Personal agents** 的库；可浏览器登录，或脚本/CI 用 **`KNOWLEDGE_MCP_TOKEN`** 令牌；用更深检索深度时会消耗该知识库**系统推理模型**的 token。**Dify CLI** 像文件夹里浏览文件，**只做精确词匹配、不做语义搜索**，能读你在 Dify 可见的每个 Agent 知识库。两条通道都只读、且**看到的不会超过你本人在 Dify 的权限**。
- **★撤权路径与生效时机**：自己的 agent → 在 MCP Connector 面板 **My connections** 删除；成员的 agent → Workspace Owner/Admin 在 **Member connections** 删除；单库 → 关闭该库 **Personal agents**；全工作区 → Owner/Admin 关 **Allow members to connect personal agents**（所有成员连接暂停，并禁止新连接）。**每次改动从 agent 的下一次请求生效**，不是即时断当前请求。
- **判据**：选知识载体前先按应用类型分流（旧应用只能重建）；排障“搜不到/工作流失败/API 403”先看 Workflow access 与 API access 两个总开关及是否已发布；给 Coding Agent 配只读资料时，要语义检索选 MCP Connector、只找精确词可选 CLI；撤权后接受下一次请求才生效并同步检查成员连接。
- **判重**：`Personal agents` / `KNOWLEDGE_MCP_TOKEN` / `Allow members to connect personal agents` / `always at the Fast retrieval depth` / `browses documents like files` 均 0；与 r1600C-9（升级保留 Workflow/API access 与旧键作用域）仅共享“迁移后权限漂移”主题，重叠约 20%，本条增量是运行期访问边界、总开关连带面与 Coding Agent 双通道。**提升层**：工具（知识库访问与 MCP Connector）／安全边界（撤权与最小可见）／工作流（应用能力迁移）。触发词：agent knowledge base、Personal agents、KNOWLEDGE_MCP_TOKEN、Workflow access test runs、API access Service API、Fast retrieval depth、Dify CLI exact words。


## r1608B-1 · Agent 知识库更新守恒：同名上传不覆盖、失败保旧版、删源不删文档、质量看板三分类（来源：Dify docs 2026-12-25 r1608-B 实拉 `https://docs.dify.ai/en/cloud/use-dify/knowledge-base/maintain-knowledge-base.md` 4,891B `e5cbea3edfc8` + `https://docs.dify.ai/en/cloud/use-dify/knowledge-base/review-indexed-documents.md` 3,630B `a45b1fe87573`；逐串命中 `Uploading a file with the same name adds a second document instead of replacing the first` / `If an earlier version was indexed, retrieval keeps serving it until the update goes through` / `Removing a source doesn't delete its documents` / `They stay in the knowledge base but stop refreshing` / `disable the document instead of deleting it` / `last successful sync was more than 7 days ago` / `No evidence` / `Low confidence` / `It appears only while **Score Threshold** is on` / `Answered` / `Chunks are capped at 1,200 characters` / `only an image's caption or alt text is kept`）

- **★上传文件没有"覆盖"只有"追加"**：上传同名文件会**新增第二篇文档**而不是替换旧篇。→ 更新上传文件必须**先删旧文档再上传新版本**；连接型数据源则改源头后下次同步自动更新，或点 **Sync now** 立即拉取。
- **★失败不立刻丢旧版，但删源不删文档**：最新版处理失败时，若更早版本已索引，**检索继续服务旧版直到更新成功**；在 Document 页悬停状态看原因后 **Retry**。从 Source 页**移除数据源不会删除其文档**——文档留在库里但停止刷新，不需要时须另行删除。
- **★临时过期用 disable 不用 delete**：文档只是暂时过时，**禁用（disable）**即可退出检索，恢复后重新启用；删除后无法保检索兜底。
- **★Source stale 的硬口径是 7 天**：Overview 的 **Source data is stale** = 该源从未成功同步，或**上次成功同步已超过 7 天**；先手动 Sync now，若显示 Error 先修错误再 Retry。其余看板项：Document processing failed（重试/修源头）、Query quality needs review（重跑 Retrieval Test，仍差则 Make bad case）、Model configuration incomplete（补 Settings→Retrieval 模型）。
- **★Query outcomes 三分类，Low confidence 只在开阈值时存在**：`No evidence`=完全没召回任何块；`Low confidence`=召回了块但**每个块都低于 Score Threshold**，且**仅当 Score Threshold 开启时才出现这一档**；`Answered`=其余一切。No evidence / Low confidence 上扬就去做检索测试调参，而不是先怪模型。
- **★索引产物两处硬约束**：chunk **上限 1,200 字符**，更长内容（如长代码块）会在上限处被切断；文本型 reasoning/embedding 模型只保留图片的 **caption/alt text**，图片要能被搜就得补 caption/alt 或换视觉 embedding 后 Re-index。源头标题清晰、每段只讲一个主题、必须一起召回的内容放同一标题且在字符上限内。
- **判重**：`Uploading a file with the same name adds a second document` / `retrieval keeps serving it until the update goes through` / `Removing a source doesn't delete its documents` / `last successful sync was more than 7 days ago` / `Query outcomes` / `It appears only while` / `Chunks are capped at 1,200 characters` 全库 0；与 r1604B-4（同页 Tidy 冲突检查）重叠仅 10%，本条只取更新/源同步/看板/索引上限。**提升层**：工作流（知识库运维与更新 SOP）／工具（Overview 看板、Retrieval Test）。触发词：same name adds second document、stale 7 days、Query outcomes、Low confidence、Source removal keeps documents、1,200 characters chunk cap。

## r1608B-3 · Agent KB vs Classic KB 选型矩阵：监控、同步、模型、外接通道四列决定选哪类（来源：Dify docs 2026-12-25 r1608-B 实拉 `https://docs.dify.ai/en/cloud/use-dify/knowledge/overview.md` 5,432B `0181bb9688d8`；逐串命中 `Workflow apps, Chatflow apps, and the new Agent can use either kind` / `Chatbot, Text Generator, and legacy Agent apps can use only a classic one` / `Each source syncs on its own schedule` / `Notion and website documents sync by hand` / `Quality testing` / `Monitoring` / `Service API` / `MCP Connector` / `Dify CLI` / `Files larger than 15 MB` / `up to 50 MB on Professional and Team` / `agent knowledge bases can't be turned into classic ones` / `Both kinds share the same permission choices, document quota, request rate limit, and knowledge base API keys`）

- **★先按"哪类应用要查 + 要不要自动追新 + 要不要外接 Coding Agent"三问分流**：Workflow/Chatflow/新 Agent 两类都能用；**Chatbot/Text Generator/legacy Agent 只能用 Classic**。Agent KB 适合新项目：站点/在线文档/在线云盘**每个源按自己的计划自动同步**，自带 Retrieval Test + golden questions + evaluations + bad cases 质量测试与 **Overview 监控看板**，并且 **Service API + MCP Connector + Dify CLI** 三通道外接；Classic KB 适合要 Chatbot 兼容、要自控分块/索引/检索或整条 Knowledge Pipeline、要外接外部知识库、或**单文件 >15 MB（Pro/Team 最高 50 MB）**。
- **★逐项差异（只列决定选型的列）**：
  - **可配什么**：Agent = 模型 + 检索深度 + Top K + 可选分数阈值；Classic = 模型、chunk 模式/长度、索引方式、检索方式、Top K/阈值，或整条 Knowledge Pipeline 自定义处理链。
  - **用哪些模型**：Agent = 推理模型（分块/摘要/知识图谱/深检索规划）+ embedding 模型；Classic = High Quality 只用 embedding 模型，Economical 不用模型。
  - **追新方式**：Agent = 每个源独立定时同步；Classic = Notion 与网站文档**手动同步**。
  - **质量与监控**：Agent = 检索测试/金题/评测/坏例 + Overview 看板；Classic = 仅检索测试，**无监控看板**。
  - **外接通道**：Agent = Service API、MCP Connector、Dify CLI；Classic = **仅 Service API**。
  - **文件与来源**：Agent = 每文件 ≤15 MB（所有套餐），来源为上传/网站抓取/在线文档/在线云盘；Classic = Sandbox 15 MB、Pro/Team 50 MB，来源含上传/网站抓取/Notion，其他走 Knowledge Pipeline，另支持外部知识库。
- **★升级单向**：多数 Classic 可升级成 Agent KB，但 **Agent KB 不能转回 Classic**；迁移前按 r1604B-3 做全量重索引与 15MB 逐文件校验。两类**共享权限选项、文档配额、请求限流与知识库 API Key**，不能以"Agent 库配额更宽松"为选型理由。
- **判重**：与 r1602B-1（哪些应用能搜 Agent KB）重叠约 15%、与 r1604B-3（升级机制）重叠约 10%、与 r1605A-3（权限与 embedding 重算）重叠约 10%；`Each source syncs on its own schedule` / `Manual sync` / `Monitoring None` / `Classic only Service API` / `Agent cannot turn back` 的组合未落过，总重叠约 35%，独有增量≥65%。**提升层**：工作流（知识库选型决策）／工具（能力边界清单）。触发词：agent vs classic knowledge base、per-source schedule、manual sync、monitoring none、MCP Connector only agent、15 MB every plan、50 MB Pro Team。
