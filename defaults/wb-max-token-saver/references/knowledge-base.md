# wb-max-token-saver 细则知识库

## 成本与基础设施簇（2026-09-28 r207-C 自 SKILL.md 下沉，原文未删减）

## 成本四层：别只在"少写字"上省
来源：deeplearning.ai short-course《AI Coding Workflows: From Cloud to Local》（JetBrains, Paul Everitt）。
成本由四层决定，**每一层都该是主动选择，而不是继承来的默认**：
| 层 | 可选项 | 省法 |
|---|---|---|
| 工具（agent/harness） | 云端 agent vs 开源/本地 agent | 常规活不必上最重的 harness |
| 模型 | 前沿模型 vs 小模型 | **分派**：难判断/难设计给强模型，机械执行给便宜模型 |
| 运行位置 | 云端 vs 本地 | 数据不外发的要求，或纯机械任务 → 本地 |
| 工作切分 | 一个大 job vs 拆成聚焦子任务 | 拆小 + 聚焦上下文 = 便宜模型也能干好 |

**关键认知：弱模型不是靠"叮嘱"补强的，是靠"聚焦上下文 + 清晰 spec + 任务切小"。** 这三件事做到位，便宜模型能顶掉相当一部分强模型的活；做不到，强模型也会浪费。
反向自检：如果便宜模型做不好，先回头看上下文是否聚焦、spec 是否可判定，**再考虑升级模型**（三杠杆由低到高：技能 → 检索 → 模型）。

### Prompt 缓存破坏因子：静态前置、动态后置、命中率当指标（来源：掘金《Token 成本优化实战》2026-07-03 + 博客园《Prompt 缓存实战》2026-08-07 实拉）
缓存命中可把反复调用的输入成本降 90%，但**缓存是前缀缓存——前缀里任何一处变化就整体失效**：
- **静态内容前置、动态内容后置**：稳定不变的内容（角色、规则、固定示例）放最前，易变内容（本轮输入、时间戳、任务数据）放最后。判据：**把会变的放前面 = 每次都不命中 = 缓存形同虚设**。
- **常见破坏因子**：system prompt 里带时间戳/日期、会话 ID、随机元素、随每轮变动的指令——任何一个在前缀里都会废掉整段缓存。判据：**固定前缀必须逐字不变**，需要时间信息时后置或单独字段。
- **命中率当产品指标持续监控**：改提示词后看缓存命中率有没有掉，掉了说明把变的内容挪进了前缀。判据：**缓存优化是一次性调整，命中率是持续监控**。

### 换挡顺序：先强后弱，不是先弱后强
来源：Make Help Center《Make AI Agent best practices》（2026-09-14 经代理补访，此前 403）。
上面的"分派"是**同一时刻按难度分工**；这条是**同一任务上的时间序**，两者互补：
- **先用最强模型跑通，看清"做对了长什么样"**（输出质量、该调哪些工具、步数、格式），把它当**标尺**；
- 有了标尺再**逐步降档**，一次只换一个变量（模型），对照标尺看质量是否仍达标；
- **不要反过来**（先上便宜模型，做不好再升级）：那样永远分不清是"模型不够"还是"上下文/指令没写好"，最后会把本该在提示层修的问题记成"这活必须烧强模型"，成本永久抬高。
- 标尺同时是**回归基线**：降档后质量掉了，回退一档并把差异记下来，而不是直接跳回最强档。

**换挡检测信号**（来源：GitHub `2dmurali/review-loop-skill` 的 escalation 规则，skills.sh /hot 实访 2026-09-15）：迭代整改场景里，**同一反馈连续 2 轮不改善 → 不是态度/指令问题，是执行者能力不足**（它"想改"但"不会改"）。此时三选一，不许原地再磨：
1. 换更强模型执行（能力问题归能力层）；
2. 拆小任务再降档（把"不会做"的部分切出来单独喂）；
3. 向用户明示降门槛并留痕（实在不值得烧强档时）。
判据：**策略问题换跑法就好（免费）；这个信号专门检测能力问题**——继续在提示层叠叮嘱只会白烧轮次。（原出处 `wb-loop-engineering`「策略/能力/模型分型」已随该技能于 2026-09-13 删除，此处保留判据本身，不再指向已删技能。）

### 成本分型：一次性成本 vs 边际成本（先砍"每次都花"的）
来源：Make Help Center《Credit usage for AI agents》（2026-09-14 实访）。同样一笔 token，**只在上传时花一次**和**每次运行都花**，是完全不同的两个优化对象——混在一起就会优化错地方。

| 成本类型 | 例子 | 优化价值 |
|---|---|---|
| **一次性**（amortized） | 知识文件向量化（embedding）：**只在上传时计一次**；之后每次检索不再付 | 高复用才值得付；复用次数少就是净亏 |
| **边际**（每跑一次都发生） | 文件摘要/描述生成 token：**每次上传或每次改描述都重新计**；工具定义常驻窗口；历史重放 | **复利项，优先砍**——每次运行都在流血 |

- **判定问一句：这笔钱是"每次跑都花"，还是"只花一次"？** 每次都花的是复利项，优先优化；只花一次且被多次摊薄的，不急。
- **把易变内容做成知识库是最典型的反模式**：内容一改就要重新向量化 + 重新生成描述，一次性成本被反复付成了边际成本。知识库只装**少变且复用**的东西（与 `wb-context-compressor`「材料准入清单」同构——那边判"放不放进来"，这边判"放进来后每次要付多少"）。
- 与「换挡顺序：先强后弱」合用：先用强模型把"标尺"跑出来，再砍边际项（工具数 / 历史轮数 / 描述生成），**边际项砍完的质量才是降档的真实起点**。

### 成本的单位是"轮"，不是"次"
来源：n8n Docs《What agents do》（2026-09-14 实访 Markdown 原文）：一次 agent 执行会**多轮**运行（初始准备 → 调工具 → 评估工具结果并回答……）。

- **"调了一次 agent"的真实成本 = 轮数 × 每轮上下文 + 工具调用**，不是一次调用。用"次"估成本必然低估，用"次"设预算必然超。
- 因此降本的三个杠杆按效果排序：**① 减少轮数**（更明确的指令 / 更小的工具集 / 更早给出判定条件）**② 减少每轮输入**（工具输出裁剪、历史轮数上限）**③ 降低单轮单价**（换模型）。**先减轮数**，它同时降三个乘数。
- **失败点也按轮算**：一次执行里可能第 3 轮才出错，却在第 1 轮就已经花了钱；重试的成本是**已跑轮数**而不只是"再跑一次"。
- 与「成本分型」合用：工具定义是**每轮都付**的边际成本，轮数一多就翻倍——这也是"砍工具数量"回报最高的原因。

### 别让模型当搬运工：中间结果不穿过模型
来源：MCP 官方《Client Best Practices》programmatic tool calling（2026-09-14 实访）。

**两次工具调用之间的中间结果，默认不该经过模型一次。** 模型读一遍大结果、再把它（或它的摘要）交给下一个工具，这一来一回付了三次成本：读进来、想一遍、写出去——而这件事在数据层面根本不需要推理。

- **能程序化串联就串联**（脚本 / 管道 / 代码节点），模型只在**需要做判断**的环节出现。
- **判据：这一步需要"理解"吗？** 只是搬运/筛选/格式转换 → 程序做；需要判断、取舍、生成 → 才交给模型。
- **附带收益是质量**：中间结果每穿过模型一次，就多一次被压缩、改写、记错的机会。
- 与「成本的单位是轮」合用：**减少模型参与的环节 = 直接减少轮数**，这是三个降本杠杆里最有效的那个。

### 两条即得的输入侧节省
来源同上。
- **只取需要的字段**：工具返回整表 / 整个对象时，只把用到的那几列带进上下文；能在查询或路由处过滤，就别整份带回来再筛。
- **不需要的会话记忆就别续**：同一会话 ID 会让历史逐轮累积、每轮都要重新过一遍；没有跨轮依赖的任务，不要复用同一会话（对应"旧轮次用结论替代"的极端版：连原始轮次都不进上下文）。

### 把昂贵的整理移出每轮路径（来源：OpenClaw 官方 docs.openclaw.ai·automation/cron-jobs 系列，2026-09-15 实拉）
**回复路径上只放便宜操作；整理、固化、索引、摘要这类昂贵动作走后台专用 pass。**
- 判据：**这个动作是"每次用户来都要做一遍"，还是"可以攒起来批一次做"？** 后者一律移出热路径（cron / 后台任务 / 收尾阶段），不要塞进每轮回复的链路。
- 同一个理由决定了**"写什么"比"怎么索引"重要得多**：索引/检索方案再好，也改不了一次写进热路径的成本结构；而**减少写进去的量**是立刻见效的。先砍体积，再谈索引。
- **留痕默认只存元数据，不存内容**：事件 ID / 动作 / 状态 / 耗时 / 结果计数 / 错误码——**不存 prompt、消息体、工具参数、工具结果、命令输出、原始错误**。
  - 理由有二：① 内容是**每轮都付**的边际成本（与 §成本分型 同源）；② 内容里带凭据、用户数据与内部细节，属于暴露面（与 `wb-context-compressor`「材料准入与暴露面最小化」同源）。
  - **要看内容时再回头去取**（按事件 ID 关联原始来源），而不是默认把它复制进留痕里。

### 可自检追问：实质性答案后附 2–3 条，每条必须"指名道姓"（来源：Anthropic 官方 `anthropics/skills`·`discernment-nudge`，2026-09-15 实拉）
这是"清晰性例外"在**输出侧**的具体化：该啰嗦时必须啰嗦的，不是解释，而是**让用户能自己查的那一两句**。
- **触发**：你给出了用户**可能会照着行动**的实质性内容——建议/推荐、草稿类交付物（计划、方案、提案、邮件）、**估计或预测数字**、对数据的解读、**用户可能会复述出去的事实性主张**、多步推理链。
- **形态**：追问必须**引用答案里的具体东西**——某个数字、某个具名步骤、某个假设。**通用提示（"请核实上述事实"）等于没用**，价值全在具体性。
- **至多一次**：整场对话最多出现一次；重复会把轻提示变成唠叨。
- **明确跳过**（用户实际上已经告诉你别做，这四条**优先级高于触发条件**）：
  1. **用户已要求你核实/引用/标注不确定** → 那就**在答案里就地做**（每个数字旁写来源、不牢的当场标出），**别再附清单**——收尾的"值得再看看"列表正是他唯一没要的东西；
  2. **用户要快版 / 说自己会查** → 尊重退出，别把他的偏好当需要覆盖的默认；
  3. **用户让你检查他的东西**（"这个对吗""帮我 review"）→ **你的答案本身就是判断步骤**，再让他自检是循环论证；
  4. **用户给了材料**（让你摘要/改写/抽取他自己的文档）→ 源在他手上，他才是判官。
- 另有三类不触发：**纯教学解释**（含"X 是什么""X 和 Y 有什么区别"这类定义/比较题，即使在金融/医疗/法律域——解释不是建议，除非结尾变成"所以你应该做 X"）；**用户会自己跑的代码**（跑就是验证——但**架构建议不算**，架构没有快速跑一遍的办法，其中的团队规模/技术栈假设值得暴露）；**要你的看法**（**观点是被权衡的、不是被核实的**；若观点依赖某个你不确定的事实，**就地 hedge 而不是事后追问**）。
- 与 §少用套话词 的张力处理：追问**占篇幅但不算套话**——判据是它有没有指向具体之物。

## 前缀缓存保持与成本优化：Relocation Trick / 上下文分层 / 手段排序（来源：博客园《LLM 成本砍半工程密码》2026-08-07 + DigitalOcean《Prompt Caching in Practice》2026-07-24 + Kunal《Reduce LLM API Costs 60%》2026-07-12 + InfoQ《LLM 成本优化与模型路由》2026-09-08 实拉，与 §token/缓存治理 互补——那条管"概念与比例"，本条管"具体手法与数值"）
- **Relocation Trick（命中率 7%→74% 的关键单点改动）**：**工作内存（每步在变的内容：任务状态、临时变量、本轮目标）从 system prompt 末尾移到 user message 末尾**——放在 system 尾部会让整个 system 前缀缓存每步失效（缓存按前缀，一个动态 token 在顶部就废掉其下全部缓存）；移到 user 侧后，system 前缀保持稳定命中。判据：**静态全放前、动态全放后；凡是每轮会变的内容，绝不进 system prompt 前缀**。
- **上下文分层（长对话省 40-60%）**：保留最近 **3-5 轮逐字**，更早的历史压成 **200-token 概要**——不是全量保留也不是全压。
- **成本优化手段排序**：① 模型分级路由（简单用小模型、复杂用大模型）→ ② 语义缓存（相似 query 复用结果）→ ③ prompt 压缩 → ④ Batch API（半价）→ ⑤ 自托管——按这个顺序逐层上，不一开始就上重手段。
- 判据：**缓存命中率是设计出来的**——改完 prompt 结构先看命中率变化，7% 与 74% 之间只差一个"动态内容放哪"。

## 模型路由与推理优化：路由阈值学习 / token 级级联 / 级联延迟陷阱（来源：arXiv《ConsRoute》2603.21237 + arXiv《PyroDash》2607.20327 + generalcompute《Cascade Inference》2026-04-21 + Effloow《RouteLLM in Production》2026-08-21 实拉，与 §成本手段排序/前缀缓存 互补——那条管「手段顺序」，本条管「路由怎么学、级联的代价」）
- **路由阈值学习**：query 表示聚类（ConsRoute）+ 每簇独立路由阈值（贝叶斯优化学），动态平衡质量/延迟/成本——近云性能 ≥95% 且延迟成本降近 40%；阈值不是全局一个，是每类问题一个。
- **token 级级联（PyroDash）**：小模型先生成，λ 控制大模型 token 参与比例——λ=0.6 时仅 1.9% token 交大模型，成本降 96%；适合「大部分 token 小模型够用、少数难 token 交大模型」的混合流量。
- **级联延迟陷阱**：升级的 query 付 2-3 次**顺序生成+评分**——小模型 300ms + judge 50ms + 升级 1.5s = 1.85s，比直接上大模型 1.5s **慢 23%**；延迟敏感场景（用户盯着 token 流）别级联，直接路由。
- **RouteLLM 参考数据**：MT Bench 上 14% 的 query 升级到大模型即保 95% 质量（MMLU 类保守口径 54%）——路由匹配时，大模型账单缩成零头。
- 判据：**路由是模型层的收益放大器**——先问「这个请求真的需要大模型吗」，再谈提示词优化；延迟敏感用直接路由，成本敏感才级联。

## LLM 成本杠杆：prefix caching 经济 / KV 亲和性 / 按难度路由 / 复合收益（来源：Şükrü Yusuf Kaya《Token Economics》2026-09-17 + yage《KV Cache Hit Rate》2026-06-25 + Kanopy《Caching and Routing 80%》2026-04-25 + Collabnix《Cut Token Bill 85%》2026-08-24 + DEV《Agent Cost Optimization》2026-09-11 + BestAIWeb《LiteLLM Routing》2026-07-17 实拉，与 §成本四层互补——那条管「成本构成怎么分」，本条管「怎么省成本」）
- **先见成本再优化**：部署路由前先做 token 记账与成本可见性——LiteLLM 六路由策略：cost-based-routing 每次选最低成本可用模型，simple-shuffle 默认仅摊负载。
- **Prefix caching 经济**：稳定前缀（system prompt/policy/RAG context/长文档）服务端缓存，同前缀后续请求低价计费且更快——Anthropic/OpenAI 都支持，先开缓存再谈别的。
- **KV cache 亲和性是 #1 成本杠杆**：多副本 round-robin 把同前缀请求打到无缓存副本，命中率归零——路由层必须粘性（sticky），同前缀固定同一副本。
- **按难度路由，不按习惯**：分类/抽取/格式化/短事实查询跑便宜模型（20-50x 便宜）；routing 框架保留约 95% 前沿质量；路由判据两轴=难度×风险容忍。
- **dynamic dispatch**：便宜小模型（约 30 token）先分类 trivial/standard/complex 再分派——分档器成本近乎免费。
- **复合收益与 Batch**：缓存+路由复合可省 80-95%（同查询 uncached frontier vs cached budget）；异步任务走 Batch API 折扣。

## 本地 LLM 部署与量化工程：场景分界选引擎 / Q4_K_M 量化权衡 / 硬件-模型梯度（来源：SpecPicks《Ollama vs vLLM RTX 3060》2026-06-11 + AI Publisher《Local AI Offline Models 2026》2026-06-29 + Exemplar《Local LLM Playbook》2026-06-22 + needaitool《Run Open Source LLMs Locally》2026-05-30 + datallmlab《Run LLMs Locally 2026》2026-07-21 实拉，与 §成本四层互补——那条管 API 调用成本，本条管「自己部署」的资源成本）
- **引擎按并发选**：单用户本地（Ollama/LM Studio，单二进制+自动 GGUF 量化适配+OpenAI 兼容 API）；多用户高吞吐（vLLM，PagedAttention+continuous batching，需 NV GPU）——**单用户上 vLLM = 把服务级特性闲置**，RTX 3060 12GB 级场景 Ollama 就是正解。
- **Q4_K_M 是性价比默认**：GGUF Q4_K_M 省约 75% 内存、质量损失 <1%（7B 16GB→4GB；70B→约 40GB）——先跑 Q4_K_M，不够精度再升档，不无脑上 FP16。
- **格式选型**：GGUF（llama.cpp/Ollama/LM Studio 通用）vs EXL2（ExLlamaV2 纯 GPU、推理速度优先）——有 NV GPU 且只求速度用 EXL2，其余默认 GGUF。
- **硬件-模型梯度**：8B 默认 / 3B 轻量机 / 30B 最高质——按显存选档位，别用 70B 撑 4GB 卡。
- **隐私优先架构**：本地 agent + 本地知识库 + 无云（敏感数据不出机器）——个人敏感任务优先本地化，普通任务走 API 更划算。

## 模型路由与语义缓存：RouteLLM 数据 / 前缀缓存 KV 复用 / 四层复合（来源：Google Cloud《Efficient Frontier of LLM Inference》2026-03-28 + Effloow《RouteLLM in Production》2026-08-21 + Iternal《Reducing AI Token Costs》2026-09-01 + Infosys《AI Token Optimization》2026-09-17 + Kanopy《Prompt Caching Smart Routing》2026-04-25 + aiworkflowlab《LLM Cost Optimization》2026-02-19 实拉，与 §成本四层互补——那条管「成本由什么决定」，本条管「路由与缓存怎么省」）
- **四层复合优化**：Caching（完全避免调用）→ Routing（最便宜达标模型）→ Prompt（最小 token）→ Batch（异步处理非实时）——**每层叠加；语义缓存命中=零成本**。
- **路由数据（RouteLLM）**：保留 ~95% 前沿模型质量，只把 14-26% 查询送贵模型——**路由流量省 75-85%**；FrugalGPT 级联匹配最佳单模型精度、推理成本降 98%。
- **路由决策本身用小模型**：fine-tuned Haiku / GPT-4o-mini 按查询长度/问题类型/领域分三档路由——**路由器的成本也要算进总账**。
- **前缀缓存是最大被忽视杠杆**：10 用户问同一 100 页 RAG 文档或同一大 system prompt，**别 prefill 十次**——KV cache 算一次复用；上下文路由是生产环境最大竞争优势来源。
- **判断门槛**：60-70% 请求小模型可处理（小模型便宜 10-100x/token）——先测流量难度分布，别默认全走旗舰。

## 推理 serving 优化工具箱：四项技术各主导 2-10x / KV 规模与 MQA-GQA / 量化与投机解码实测（来源：jared-hpc《Modern Serving Stack》2026-09-11 + Google Cloud《Efficient Frontier》2026-03-28 + NVIDIA Forums《Qwen3 Quantization Study》2026-08-24 + dev.to《Quantization to Speculative Decoding》2026-09-09 + vLLM《Kimi K3 Optimization》2026-09-13 实拉，与 §模型路由互补——那条管「怎么选模型」，本条管「模型确定后怎么榨性能」）
- **四项核心 serving 技术，各自把某个指标提升 2-10x**：continuous batching（prefill+decode 动态同批重组）/ PagedAttention v2（分块 KV 消除 HBM 碎片）/ prefix caching（重叠前缀共享 KV 条目）/ speculative decoding（小 draft 模型一次前向验证 K 个 token）——**先检查自己用了哪几个，缺哪个补哪个**。
- **KV cache 是内存大头**：4096-token 上下文 × 80 层 ≈ 30GB；MQA/GQA 跨 query head 共享 KV head 减 4-8x——**长上下文第一优先检查 KV 是否被共享/分页**。
- **量化：精度换速度但要现代方法**：FP16→INT8/INT4 内存减半/四分之一，decode 带宽受限下 4-bit 权重读取快 4x；naive 量化降质——用 AWQ 类激活感知方法。
- **实测数据：speculative decoding 是实践量级改变**：Qwen3 BF16→FP8 吞吐 4.5→7.9 tok/s、NVFP4 仅 9.7，而 MTP（投机解码）把 FP8/NVFP4 从全并发失败拉到达标——**精度优化单独不够，投机解码变化最大**。
- **不改变输出分布**：speculative decoding 保持分布等价（draft 匹配则 K token/前向）；vLLM 零拷贝混合批处理再涨 5.2-7.7%。

## 缓存工程与批处理成本杠杆：静态前缀/动态后缀 / 一个动态 token 失效整个缓存 / Batch 50% 折扣（来源：Collabnix《Cut Your Token Bill by 85%》2026-08-24 + Şükrü《Token Economics》2026-09-17 + dev.to《Token Accounting Cache》2026-09-11 + Kinda Technical《Caching and Batching》2026-09-17 + Kunal《Reduce Costs 60%》2026-07-12 + Stochastic Sandbox《Token Costs》2026-08-10 实拉，与 §成本四层互补——那条管「四层成本选型」，本条管「缓存与批处理的具体参数」）
- **缓存结构铁律：静态全放前面、动态全放后面**——缓存作用于前缀，**靠近顶部的一个动态 token 使下方整个缓存失效**；稳定指令/示例/工具定义在前，变量内容在后。
- **缓存定价实证（Anthropic 2026-05）**：cache write（首次写缓存）1.25x 输入价、cache read 约 90% off、min cacheable 1024 tokens、TTL 5min 自动续、cached reads 不占 ITPM——**前缀要够长够稳才值得缓存**。
- **Batch API 是离线负载的 50% 折扣**：50k 请求/批、24h 窗口——适合夜间 evals/批量分类/enrichment/离线摘要/大规模内容生成/周期报告；**非时间敏感才用**。
- **语义缓存**：embedding 余弦相似度匹配请求，重复语义请求免推理——RAG 重复问题场景适用。
- **提示压缩（LLMLingua-2 类）**：2-5x 输入 token 减少、质量损失最小——长固定上下文可用。
- **模型路由（RouteLLM threshold）**：查询复杂度匹配模型能力，2x+ 成本降低——先路由再生成。

## 成本可观测性：贵的不是输出是那一大坨 input / 三通道分开看 / 长时自主任务是成本大头（来源：cxuanAI《Agent 上下文工程完整笔记》第 19 章 2026-09-18 用户提供，与 §成本四层互补——那条管「成本由哪几层决定」，本条管「怎么观测、最吓人的是哪一项」）
- **反直觉实证**：某天约 2 亿 token 中 **90%+ 是 cached input**（/goal 不间断跑近 20 小时）——**最吓人的往往是 input 是一大坨上下文，不是输出很长**。
- **分开看 input / cached input / output，不要只看总量**——只看 total 会误以为每次全量烧，实际可能大部分是 cache 命中；也看不见长时任务悄悄吃掉大头。
- **长时自主任务是成本大头**：/goal 跑 20 小时烧 2 亿 token——「不要一个 goal 一路走到黑」不只是效率问题，**也是成本问题**。
- **成本可观测是优化前提**：没有度量就无法判断优化是否有效——先能分开看三通道，再谈省。
- 反模式：只看总量以为输出贵；长任务挂机不管烧 token；省 token 但没度量导致优化前后无法对比。

## Batch API 50% 折扣：人在等吗，不等就 batch（来源：neuraltrust《LLM Batching & Async Inference》2026-07-27 + aiworkflowlab《OpenAI Batch API vs Anthropic Message Batches》2026-06-27 + jangwook《Anthropic Message Batches API》2026-04-28 实拉，与 §轻量自动化三模式互补——那条管“自动化用什么形态搭”，本条管“批量请求怎么打 5 折”）
- **判据就一句：人在等吗**——不等（文档富化/评测 harness/夜间代码评审/批量摘要）就走 Batch API：OpenAI/Anthropic 输入输出统一 50% 折扣、24h SLA（多数 1-6h 完成）、单任务上限 5 万/10 万请求。
- **批+缓存叠加**：Batch 价上 cached input 再半价（同前缀反复出现自动缓存命中）——评测集/夜间评审这类稳定前缀场景叠到 75% 折扣。判据：**批处理里的稳定前缀 = 双层省钱**。
- **迁移三步**：审计延迟容忍负载→流式管道改异步文件队列→上线后比照成本。判据：**实时接口给非交互任务付的钱 = 可无损省下的 50%**。
- 与 Scheduled Batch 的分工：那条管“要不要定时触发批量”（形态），本条管“批量请求本身有 API 级折扣”（价格）。
- 提升层级：工作流（成本）。

## 两阶段模型路由：先筛正确模型集，再按实际成本选（来源：arXiv 2605.07112《Switchcraft: AI Model Router for Agentic Tool Calling》2026-09-16 实拉，与 §成本四层互补——那条管“成本由哪些层决定”，本条管“多模型时按什么决策选”）
- **Stage 1 预测正确模型集**：路由先预测哪些模型能正确回答本轮（阈值 0.5 产出二值向量），只把“预测正确”的模型放进候选。判据：**先正确后便宜——把“可能做错”的模型排除在成本选择之外，是成本优化的前提**。
- **Stage 2 cost-aware 选择**：从预测正确集里选实际成本最低者——按真实 input/output token 计费价格算，天然捕获话痨度（同样答对的模型，贵的那个之所以贵常常因为输出更长）。判据：**成本选择用实测 token 计费，不用模型标价直觉**——话痨模型在列表价上最贵，也在实际账单上最贵。
- 提升层级：工具（成本）。

---

## §工具输出减容三档各有价格：先报「花不花钱 × 丢不丢信息」，再按体积分档配（来源：Pydantic AI 官方 `pydantic.dev/docs/ai/harness/tool-output-limits` 三模式与 bands 设计，2026-09-22 r129-B 独立重拉实读，新信源首读）（自 SKILL.md 正文下沉 2026-09-28 r212，原文零删减）

## 工具输出减容三档各有价格：先报「花不花钱 × 丢不丢信息」，再按体积分档配（来源：Pydantic AI 官方 `pydantic.dev/docs/ai/harness/tool-output-limits` 三模式与 bands 设计，2026-09-22 r129-B 独立重拉实读，新信源首读）

- **原文事实**（官方自己给的三列表）：

  | 模式 | 成本 | 有损？ | 模型拿到什么 |
  |---|---|---|---|
  | `Truncate` | 零 LLM | 是 | 头 / 尾 / 头尾夹取 |
  | `Spill` | 零 LLM | **否** | 句柄 + 预览，按需回读 |
  | `Summarize` | 一次 LLM | 是 | 按体积门控的摘要 |

  配置形态是**按体积分档** `Band(over=N, action=...)`，*"The band with the largest threshold that fits wins; anything below the smallest threshold passes through"*；每个动作带 `then` 降级链（写盘失败 → 截断），默认档是 `Spill(then=Truncate())`——*"lossless when a store accepts the write, a bounded truncation otherwise -- zero LLM cost and no silent drop"*。并显式声明它与压缩的分工：*"it moves large tool outputs out of the window at production time, rather than compressing or dropping context already inside it."*
- **判据**：
  - **选裁剪手段必须同时报两个数：花不花钱、丢不丢信息**。只报"省了多少 token"会把无损的溢出和有损的截断混成同一件事。判据：**任何"把上下文变小"的动作都要标明它是 `零成本有损` / `零成本无损` / `付费有损` 中的哪一格**，别只写"做了压缩"。与 §成本分型（一次性 vs 边际）分工：那条管**成本的时间形态**，本条管**裁剪手段的价格 × 保真两维**。
  - **按体积分档，别用一个阈值打天下**：小返回穿过不处理，中等直接夹取，大返回用摘要，超大返回走无损溢出。判据：**"够大才处理"的阈值要有至少两级**，一级阈值必然两头不讨好——小的被误伤、大的省不下来。
  - **每条裁剪路径都要有降级出口**：无损落盘会失败、摘要会调用失败。判据：**写了 `Spill` 就要写"写不进去怎么办"**，默认答案不是静默丢弃。与 §失败永不阻塞主回复（`wb-debug-loop`）分工：那条管**功能降级**，本条管**裁剪链自己的兜底顺序**。
  - **"挪出窗口"和"压缩窗口里的东西"是两件事**：溢出发生在**产生时**（内容还没进历史），压缩发生在**已在历史里之后**。判据：**能在产生时挪走的，别等它进了历史再压**——进历史之后每一次请求都要为它付一遍。
- 提升层级：工具（上下文裁剪手段选型）+ 工作流（分档与降级链）。
- 触发词：减容三档、花不花钱、丢不丢信息、零成本无损、溢出到文件、按体积分档、band、then 降级链、产生时挪走、不静默丢弃、spill、truncate、summarize。

---

## §答案按问题的实际需要分档，别一律出报告（来源：GitHub `simota/agent-skills` 的 `lens` 交互问答段，2026-09-16 实拉）（自 SKILL.md 正文下沉 2026-09-28 r212，原文零删减）

## 答案按问题的实际需要分档，别一律出报告（来源：GitHub `simota/agent-skills` 的 `lens` 交互问答段，2026-09-16 实拉）
同样一个问题，用户可能只要一个词，也可能要一份报告。**默认给最重的那一档，是纯浪费**；默认给最轻的那一档，又会漏信息。做法是先分类再给档：
- 三档：**一句话**（事实/是否/在哪）→ **快答**（几行 + 关键路径/数字）→ **完整报告**（结构、依赖、数据流、取舍）。判据：**问句里带"是不是/有没有/在哪/多少"的走前两档；带"怎么运作/为什么这样/帮我梳理"的才走第三档。**
- **先给轻档，并说明可以加厚**（"要的话我把调用链展开"）——把选择权交回去，比一次性灌满更省，也更贴合真实需求。
- **越界的问题路由出去，不要硬答**：问题落在别人的地盘（要改代码、要评审、要排障）时，**明确说"这属于 X，应该走 Y"并交接上下文**，而不是在自己不擅长的答案里凑篇幅——硬答出来的内容既不可靠又占篇幅。
- **追问复用本轮已答上下文**：同一会话的后续问题**不要从零重查**（结构/结论已经在上下文里），只补增量；重查一遍是纯粹的重复劳动。
- 与 §成本四层 的关系：这条是**输出侧的"按需求量体裁衣"**，与输入侧的"只注入相关信息"是同一原则的两端。

### 进度流与诊断流分开：给人看的只放里程碑和"要不要我介入"（来源：OpenClaw 官方 docs.openclaw.ai·`concepts/progress-drafts`，2026-09-17 实拉）
长任务过程播报的默认形态是**一条会被反复编辑的状态消息**：状态行 + 计划里程碑 + 审批请求；而 `Intermediate tool failures and nonzero command exits stay out of the draft`（要看工具失败得另开滚动工具日志）。

- **判据**：**进度流服务的是"要不要介入"，诊断流服务的是"出错后怎么查"**。两条流的受众、更新频率、保留时长都不同，混在一起两边都变糟——进度被失败细节淹没，排障信息又被后续进度刷走。
- **做法**：过程汇报只给 ① 当前状态行 ② 已完成 / 进行中的里程碑 ③ **需要人拍板的点**；工具失败、非零退出、堆栈、日志路径走**独立通道**（附件 / 日志文件 / 单独一段），不进进度正文。
- **例外**：只有在用户明确要求"把过程给我看全"时才打开工具级明细——这是**开关**，不是默认。
- 与 §答案优先 的分工：那条管**最终答复的形态**（先给结论、后给依据）；本条管**过程中播报的形态**（里程碑 vs 细节）。
- 与 §清晰性例外（该啰嗦时必须啰嗦）的分工：该啰嗦的部分放进**诊断流**，不是塞回进度流。
- 反模式：每一步都贴完整命令输出；长任务只有结尾一段总结、中途完全不可见；把失败堆栈混在进度播报里让人分不清"这是要我处理还是只是记录"。
- **提升层**：输出 / 工作流。

---

## §压缩只付在本次变更范围内，不许从没被点名的内容里"筹"token（来源：neolabhq/context-engineering-kit·`.claude/rules/scope-bounded-token-budget.md`，2026-09-17 实拉）（自 SKILL.md 正文下沉 2026-09-28 r212，原文零删减）

## 压缩只付在本次变更范围内，不许从没被点名的内容里"筹"token（来源：neolabhq/context-engineering-kit·`.claude/rules/scope-bounded-token-budget.md`，2026-09-17 实拉）
原文：`When a change adds lines to a prompt or agent file and the project's token-minimalism rule presses back, compress the text you were asked to change — never sections the task never mentioned. Trimming untouched content silently destroys guidance nobody reviewed, and it hides inside a diff that looks like a net-neutral refactor. If the budget still does not close, report the growth; do not fund it from elsewhere.`

- **"省 token"是一条写作准则，不是删除许可证**：当本次改动让文件变长、而精简规则压过来时，**只允许压缩你被要求改的那部分**。→ 判据：**改动范围 = 压缩范围**；任务没提到的段落一律不动。
- **删掉未触及的内容是最隐蔽的一种破坏**：它**无声**地毁掉没人审过的指导，而且藏在一份"看起来净中性"的重构 diff 里——评审看到增删相抵，会以为什么都没丢。→ 判据：**净中性不等于无损失**；判断依据永远是"删掉的那段是否属于本次任务"，不是"总行数有没有涨"。
- **预算关不上就报告增长，不许从别处筹钱**：原文 `report the growth`，且在报告里写明"文件从 A 行涨到 B 行，全部来自新增的 X，未压缩任何无关章节"。→ 判据：**增长是可汇报的事实，超预算是需要人来决策的取舍**；自己偷偷抹平 = 替评审做了他没授权的决定。
- 反模式：为了"+43 行"去删另一节的四条硬规则；看到 diff 增删相抵就认为安全；把"文件离大小上限还远"当成可以顺手清理的理由；压缩完不说删了什么。
- **提升层**：工具 / 可复用 Skill（压缩纪律的边界）。

---

## §输入侧省 token（输出侧之外的另一半）（自 SKILL.md 正文下沉 2026-09-28 r212，原文零删减）

## 输入侧省 token（输出侧之外的另一半）
来源：WaytoAGI 精选 2026-09-09《GPT-6 Astra · 节省 Token 官方指南》（官方策略：模型推理 / 上下文管理 / 工具调用三维度）。
只压输出、不压输入 = 一半成本还在。长任务按以下三条控制消耗：
- **上下文管理**：只带当前任务需要的文件片段进上下文，不整文件搬运；旧轮次的探索过程用结论替代（"查过 A/B/C，结论是 D"），不保留原始输出；同一份内容不在多轮里重复读
- **工具调用**：能用一次批量查询拿到的，不拆成多次逐个查；能确定性推导的不去调工具验证（除非是高危操作）；工具返回的长结果先摘要再入上下文，原始输出不反复引用
- **模型推理**：简单任务不堆砌长篇思考与备选方案，直接给结论；复杂任务才展开推理链——推理成本和任务难度匹配，不按习惯固定
- **采样次数先判再定（置信度感知自一致性）**（来源：arXiv 2603.08999《Learning When to Sample》2026 实拉）：从单条完整推理轨迹的中间推理状态判断"这条题需不需要多路径采样"，不需要就走单路径——与多路径基线精度相当而最多省 80% tokens。→ 判据：**"要不要多次采样"本身是一次决策**——先看单条轨迹的置信信号再决定是否放大采样；固定多路径 = 给简单题付复杂题的钱。与 §模型推理成本匹配任务难度分工：那条管"推理长度与任务难度匹配"，本条管"采样次数先判再定"。
- **推理预算治理：thinking budget 是可控变量，不是越长越好**（来源：The Neural Base《Thinking Budget》2026-04-14 + arXiv 2604.10739《When More Thinking Hurts》2026-08-26 + arXiv 2505.17813《Don't Overthink》2026-02-03 + TokenMix《CoT Prompting》2026-04-29 实拉）：
  - **按难度配预算，不做统一分配**：支持 thinking budget 的模型显式设预算——简单任务给最小预算，复杂任务才拉高；边际收益随预算提高而递减，**延长推理还会"过思考"——把已正确的答案推翻**（budget forcing 截断可大幅省算力保持精度）
  - **零样本 CoT 默认，ToT 只用于低量高价值**："think step by step"提 15-40% 准确率但贵 2-30 倍；树状思维 10-30 倍成本只在低量高价值决策用
  - **短链多数投票省 token**：生成 m 条短思考链 + 多数投票，低算力下不输长链（short-1@k 省约 40% 思考 token）
  - 判据：**"多想想"不是免费保险**——看到模型在简单任务上长时间推理/在正确答案上反复横跳，就是过思考信号，截断预算比继续想更划算
- **不省的部分**：验证、测试、安全检查、错误排查一步不省——为省 token 跳过验证导致的返工，总成本一定更高（与 context-compressor"廉价压缩的反噬"同源）

---

## §解码参数实证：T=0 不保证确定性 / JSON 等 6 节（第 1 组，自 SKILL.md 正文下沉 2026-09-28 r212，原文零删减）

## 解码参数实证：T=0 不保证确定性 / JSON 两级约束 / guided decoding 五级 / min_tokens 语义（来源：arXiv《Background Temperature》2604.22411 + Cohere《Structured Outputs》2026-09-16 + Microsoft《Structured Outputs》2026-08-25 + NVIDIA《Guided Decoding》2026-09-08 + modular《Inference Parameters》2026-09-10 + LocalAIMaster《Sampling Parameters》2026-05-01 实拉，与 §流式 UX 互补——那条管「输出怎么呈现」，本条管「输出怎么采样生成」）
- **T=0 不保证确定性**：输出变异性在名义确定性设置下仍然存在——来自实际系统（批量大小变化、缺 batch-invariant kernels、浮点非结合性、reduction-order 效应）——「背景温度」概念：**要确定性靠 pinned 环境 + 校验，不靠温度 0**。
- **JSON 两级约束**：JSON mode 只保证「合法 JSON」；**JSON Schema mode 保证符合你给的 schema**（字段类型/必填/枚举）——要结构化契约用后者。
- **guided decoding 五级约束**：None / JSON / JSON Schema / Regex / EBNF Grammar——按契约强度选，能约束到语法层就不靠提示词保证。
- **min_tokens 与 stop 语义**：min_tokens 避免响应过早停止；stop/stop_token_ids 在分隔符/节/工具边界停——**边界由 token 模式定，不靠「说好到这就停」**。
- **top-p 语义表**：0.5 紧（只留前半）/ 0.9 默认 / 0.95 更松允许更多变化 / 1.0 禁用；temperature 0=greedy。


## 输出不止文本：Generative UI 三形态选型 + 工具/状态渲染（来源：DeepLearning.AI《Build Interactive Agents with Generative UI》课程大纲 + CopilotKit docs 2026-09-18 实拉，与 §流式 UX 互补——那条管流式文本呈现，本条管结构化 UI 渲染架构）
- **Generative UI Spectrum 三分类**：① **Controlled**（开发者完全控制 UI，agent 只提供数据）② **Declarative**（agent 声明要什么组件/卡片/表单，开发者注册组件渲染器）③ **Open-Ended**（agent 自由生成布局）。→ 判据：**按可控性需求选**——要品牌一致性选 Controlled、要按需生成选 Declarative、要完全自由选 Open-Ended。
- **Tool Call Rendering（工具调用渲染）**：不把工具返回的原始 JSON 甩给用户，而是注册一个组件把调用画成品牌化卡片（参数 + 实时状态 + 最终结果）。→ 判据：**工具结果进 UI 前先问「这坨 JSON 用户怎么读」**——能画成卡片/图表就不丢原始数据。
- **State Rendering（状态渲染）**：agent 每推进一个节点/发出状态更新，前端就实时渲染——进度条（例：Researching 2/5 complete）、进行中的草稿、反映 agent 状态的 dashboard。→ 判据：**过程状态做成可实时渲染的结构化更新**，而不是攒到最后一次性给结论。

## 语音三集成模式：嵌入式 / 叠层 / 可调用工具（来源：DeepLearning.AI《Voice for AI Agents and Applications》2026-09-19 实拉，与 §Generative UI 三形态同族——都是「能力接入形态选型」）
- **三种模式**：① **Embedded Voice**（嵌入式：语音内建在 agent 主流程，会话全程语音优先）② **Voice Layered**（叠层：给现有文本 agent 外面叠一层语音接口，不动核心逻辑）③ **Voice as Callable Tool**（可调用工具：语音只是 agent 众多工具之一，按需调用）。
- **判据：按改造深度与使用频率选**——新建从零做选 Embedded；已有 agent 要加语音选 Layered（改动最小）；语音只是能力之一、多数时候用文本选 Callable Tool。
- 反模式：已有文本 agent 硬改成嵌入式语音（动核心逻辑成本高）；把语音当工具却要求它全程接管（职责错配）。

## AI 设计三形态 + 描述失败模式而非枚举实例（来源：Anthropic frontend-design skill 深读，dev.to Skillselion 2026-09-19 实拉）
- **AI 生成设计聚类三形态（默认而非选择）**：① 暖奶油底（近 #F4F1EA）+ 高对比衬线展示字 + 陶土色强调；② 近黑底 + 单一亮酸绿/朱红强调；③ 大报式版式（发丝线、零圆角、密集报纸式列）。判据：三形态对某些 brief 都合法，问题在它们是默认不是选择——出图/出页面先自查是否落入任一形态，是则主动偏离。
- **黑名单会腐烂，失败模式描述才通用**：早期版禁字体名（Inter/Roboto/紫渐变），重写版全部换成失败模式描述——禁名单在新默认出现那天就失效，描述能跨字体/框架/年份识别模式。判据：写约束时描述「要避免的失败模式」而非枚举它的实例。
- **把大胆花在一个地方 + 移除一件配饰**：全页面只留一个签名元素承担 boldness，其余克制；定稿前删掉一件多余元素（Chanel 镜子建议）。

## 动效描述词汇（vibe coding 表达层）（来源：WaytoAGI《Vibe Coding 网页动效词典》2026-09-19 实拉）
- 描述动效别只说「丝滑/高级/像苹果官网」：淡入 Fade / 滑入 Slide / 交错出现 Stagger / 模糊显现 Blur reveal / 按行显现 Line reveal；触发维度=悬停/滚动/点击/状态变化。判据：把抽象感觉翻译成具体动效名+触发条件，模型才能稳定复现。

## 语音 agent 评估补充：多模态评估器 + 同步频道（来源：DeepLearning.AI Voice 课程 deep dive 2026-09-19 实拉）
- **语音 agent 用多模态评估器验收**：语音结果不能只看文本转录，要评估器同时看音频+转写+动作（evaluation-driven development）；**同步频道**：语音与点击/键盘可并存于同一会话通道，不是二选一。

---

---

## §解码参数实证：T=0 不保证确定性 / JSON 等 6 节（第 2 组，自 SKILL.md 正文下沉 2026-09-28 r212，原文零删减）

## 解码参数实证：T=0 不保证确定性 / JSON 等 6 节（细则已下沉 KB）
- 完整论证见 [references/knowledge-base.md](references/knowledge-base.md) §解码参数实证：T=0 不保证确定性 / JSON 等 6 节。
## 同一份结果，两个消费方要两种形状：给模型的短且说人话，给程序的完整可解析；改一边不动另一边（来源：CrewAI 官方 `docs.crewai.com/v1.15.22/en/guides/tools/publish-custom-tools`（`format_output_for_agent`），2026-09-22 r132-C 独立重拉首读，此前未读）

- **一个结果两种视图**：官方设计是 `format_output_for_agent()` **只改变 agent 看到的那一层**，直接调用方（`tool.run(...)`）仍然拿到完整的结构化值。判据：**这段输出接下来谁在读**——模型读的要短、要说人话；程序读的要全、要能解析。
- **不要互相迁就**：为了让模型省 token 就把程序侧也压成字符串，等于把结构化信息一次性丢掉；反过来把整份 JSON 塞给模型，等于拿 token 买它根本不看的字段。判据：**两边各自最少需要什么**——分别给，不要取并集。
- **改视图不影响本体**：官方明确这个覆写只改 agent 看到的表示，不改返回值本体。判据：**调整给模型的措辞时，程序侧的行为会不会变**——会变说明你把视图和本体焊死了。
- 落点：写工具 / 脚本 / 报告时，**"人（或模型）看的版本"与"机器消费的版本"分开产出**；压缩只压前者，后者保持完整。与 §压缩只管输出侧 分工：那条管"压缩归谁管"，本条管"**同一个产物压了之后另一路消费者怎么办**"。

## 附录 Z：description 术语索引（2026-09-20 从 description 外置）

> 原 description 里与用户口语无关的内部术语/交叉引用词，已外置到正文。**信息零丢失**：逐条保留，检索与交叉引用不受影响；常驻上下文成本归零。

不从别处筹 token、不许删未触及内容、中间态汇报、关闭："off" / "正常模式" / "stop caveman" / "normal mode"、净中性不等于无损失、压缩范围、失败细节不进进度、安全警告 / 不可逆确认 / 多步顺序 / 用户要求澄清时临时恢复完整句式，之后立刻恢复压缩。等价于 Max-Token-Saver 插件的压缩逻辑，在 WorkBuddy 下由本技能直接执行。触发词含 "caveman mode" / "use caveman" / "less tokens" / "省 token" / "降低调用成本" / "换便宜模型" / "模型降档" / "先强后弱" / "一次性成本" / "边际成本" / "复利项" / "减少轮数" / "一次调用不是一轮" / "换挡信号" / "能力不足" / "连续不改善" / "热路径" / "后台 pass" / "留痕只存元数据" / "整理移出每轮" / "可自检追问" / "discernment nudge" / "追问具体性" / "别唠叨"、审批点优先、省 token 不是删除许可、诊断流、进度流、里程碑播报、预算关不上就报告增长


## 工具输出减容三档各有价格：先报「花不花钱 × 丢不丢信息」，再按体积分档配（来源：Pydantic AI 官方 `pydantic.dev/docs/ai/harness/tool-output-limits` 三模式与 bands 设计，2026-09-22 r129-B 独立重拉实读，新信源首读）（细则已下沉 KB）
- 完整论证见 [references/knowledge-base.md](references/knowledge-base.md) §工具输出减容三档各有价格：先报「花不花钱 × 丢不丢信息」，再按体积分档配（来源：Pydantic AI 官方 `pydantic.dev/docs/ai/harness/tool-output-limits` 三模式与 bands 设计，2026-09-22 r129-B 独立重拉实读，新信源首读）。
## 裁剪只作用于“给模型的视图”，存储里的完整历史不动：上下文可以少带，事实不能少存（来源：Agno 官方 `docs.agno.com/context/agent/filter-tool-calls-from-history`（`max_tool_calls_from_history` 设计），2026-09-22 r130-B 独立重拉实读，新信源首读）

- **原文事实**：`max_tool_calls_from_history` 用来 *"limit the number of tool calls in context ... to manage context size and reduce token costs **while still maintaining complete history in your database**"*。示例里上下文只保留最近 3 次工具调用，同时用 `SqliteDb` + `add_history_to_context=True` 把**全部**轮次照常落库；页面专门并排列出 `In Context`（被裁过的）与 `In DB`（未过滤的）两列，说明这两份不是一份。
- **判据**：
  - **上下文里的历史 ≠ 系统里的历史，裁剪只能作用于前者**：给模型看的那份是**视图**，可以只留最近 N 条；落库的那份是**事实**，一条都不许少。判据：**任何"少带一点历史"的动作都要同时回答"完整那份还在不在"**——视图裁了、底层也跟着裁，等于为了省这一轮的钱把可回溯性卖掉。
  - **裁完必须还能回到原文**：省下来的上下文要能在需要时按 ID / 句柄回读完整记录。判据：**"省了"和"丢了"的区别，就是还能不能取回来**；取不回来的裁剪是有损压缩，要在结论里按有损记，别写成"优化"。
  - **削减的是重复出现的那一类，不是所有历史一视同仁**：工具调用（尤其是大返回）在多轮里反复重发，是上下文里性价比最低的部分。判据：**先按"重发次数 × 单次体积"排序，从最贵的那一类开始裁**，而不是按时间从头砍。
- **与 §减容三档（花不花钱 × 丢不丢信息）分工**：那条管**选哪种裁剪手段**，本条管**裁剪作用在哪一层**（视图层 vs 事实层）。
- 提升层级：工具（上下文裁剪的作用层）+ 工作流（上下文与存储的分工）。
- 触发词：裁剪只作用于视图、上下文与存储两份、完整历史落库、max_tool_calls_from_history、省了不等于丢了、可回溯、按重发次数排、in context 与 in DB。

## 摘要时保头尾、记下被压掉了谁；压缩器要能串联；撞到上下文窗口才压＝已经失败过一次（来源：OpenHands 官方 `docs.openhands.dev/sdk/arch/condenser`，2026-09-22 r131-C 独立重拉首读，新信源首读）

- **压缩器要能串联，不是一个做所有事**：`PipelineCondenser` 把多个压缩器按顺序串起来（例：先删过期事件 → 再摘要 → 最后兜底截断）。判据：一次压缩同时要「省体积」「保语义」「防超限」时，别指望单个策略全包——**拆成串，每一级只答一个问题**。
- **摘要保头尾、只压中间**：`keep_first`（默认 4）保留开头若干条原文，末尾若干条也保留原文，中间那一段才交给 LLM 生成摘要。判据：**开头装的是任务与目标，末尾装的是现在在哪**——压掉任何一头，模型要么忘了要去哪，要么接不上当前这步。
- **压缩必须留痕，不能静默替换**：摘要要包成一个 `Condensation` 事件并带上 `forgotten_event_ids`（被压掉的是哪几条），而不是把原文就地抹掉。判据：事后要能回答「这段结论是从哪几条推出来的」；答不出，这条压缩就是不可审计的。
- **触发两路，别只留手动**：自动（阈值触发，如事件数 > `max_size` 默认 120，每步检查一次）+ 手动（撞到上下文窗口错误后强制压）。判据：**只在撞窗后才压，等于每次都先失败一次**——默认值就是让你在正常路径上先压。
- **摘要用更便宜的模型**：压缩用的 LLM 通常与推理用的不是同一个（官方配置：`llm`，"often cheaper model than reasoning LLM"）。判据：摘要是机械活，别拿最贵的模型干。
- 与 §裁剪只作用于视图层 分工：那条管「压在哪一层」，本条管「**压的时候保什么、留什么痕迹、以及多级怎么串**」。
- **提升层**：模型（喂给模型的上下文形态）+ 工具（压缩策略配置）。





## 工具 schema 按需注入与缓存成本纪律（来源：AWS AGENTPERF03-BP02 2026-08 + anasbarg fable 2026-06 + negiadventures 2026-04 实拉，r314C 套件迭代）
- **tool schemas 动态组装（JIT）**：AWS=每个 token 都竞争模型注意力/消耗输入成本/加延迟——**不一次性塞所有工具 schema**，按当前任务 just-in-time 注入所需工具定义；对话历史与工具 schema 会挤占推理容量。
- **缓存只在前缀 byte-identical 时工作**：稳定内容（system prompt/tool defs）放前、会话中不 mutate；**别每轮往 system prompt 注入当前时间戳**；非确定性工具排序是常见缓存杀手（工具定义一致排序）；会话中换模型破坏缓存。
- **tool-heavy 缓存测试**："如果模型丢了这项，会不会做更差的下一决定？不会就压缩掉"——可复用指令前缀固定+只检索最小任务相关上下文+检索结果注入稳定前缀之后+轮间激进过期替换。
- 判据：工具 schema 按需注入不预塞；轮间消息数组 byte-identical 保缓存命中；换模型/改配置破坏前缀缓存应重开会话。

## Prompt 压缩技法与成本感知优化（来源：dzone token-frugality 2026-05 + terseai 12技法 2026-07 + varunsingla tokenomics 2026-08 + dev anoop 2026-09 + arXiv CROP 2604.14214 + arXiv DiffuMask 2604.06627 + pypi twotrim 2026-09，r316A）
- **句子移除测试**：删一句跑 eval，质量不变=这句不属于 prompt——每句价值实测，不靠感觉留句。
- **Bullet 压缩**：400 词散文指令→8-12 条祈使句 bullet（<100 tokens）——prose 连接组织是高冗余，指令改 bullet 高压缩比。
- **输出长度约束是最高杠杆**："be concise" 减输出 token 57-59%；"one paragraph/two sentences/bullet points only" 减 40-70% 不丢信息——输出约束先于输入压缩。
- **CROP 成本感知优化**：prompt 发现阶段加 response adaptive textual length penalty，把 reasoning accuracy 与 generation verbosity 解耦——输出 token 减最多 80.6% 保精度（GSM8K/LogiQA/BIG-Bench Hard）。
- **DiffuMask 扩散式 pruning**：token 级 prompt 剪枝 1 分钟内 80% 长度减（vs 顺序剪枝 10-48h）；TwoTrim 中间件=LongLLMLingua 提取+句子语义评分+lost-in-the-middle 重排，reverse proxy 减 80%。
- **判据**：压缩=逐句实测（删了不降分才删）→指令 bullet 化→输出加长度约束；与 §成本四层 互补（那条管总预算，本条管 prompt 层具体技法）。

# 学习轮条目归档（2026-09-30 mts 瘦身迁移，正文 1.58.0 → 1.59.0）

> 迁移原因：豆包学习轮向正文堆入 40+ 节实拉条目致 533 行/115KB，超出 200 行上限。
> 本区为原文归档，按需检索；正文仅留一行索引。

## 流式 UX 阶段模式：TTFT 是关键指标 / 四阶段加载 / partial JSON 修复 / 增量渲染（来源：hashtrie《Streaming UX》2026-05-12 + ai-tldr《Designing for LLM Latency》2026-06-12 + chiraghasija《Streaming UX Patterns》2026-07-11 + aipromptshub《Streaming LLM UX》2026-06-08 + vidhyasagarthakur《Streaming Response Patterns》2026-05-08 实拉，与 §答案优先互补——那条管「内容形态」，本条管「长输出怎么呈现」）
- **关键指标是 TTFT 不是总时长**：首 token 300-800ms；用户感知流式响应快约 3 倍（即使总时长相同）；**流式让用户能在错误方向早期打断**。
- **四阶段加载模式**：TTFT 窗口→骨架屏（形状像预期输出）；流式进行中→尾部闪烁光标；工具调用/检索中间→内联状态行「搜索中…/读文档中…」；错误/超时→错误+重试按钮+**保留部分文本可见**。
- **不要为解析器缓冲整个响应**：流式前端需要容忍截断的解析器——小栈关闭开放的字符串/数组/对象，再解析修复后的串（partial JSON repair）。
- **markdown 增量渲染**：markdown 会不完整到达（代码块/表格中途切分）——增量渲染，**不每个 token 重解析整个消息**。
- **SSE 是默认**：原生浏览器支持/自动重连/标准 HTTP；WebSocket 留给双向需求（语音/agentic 确认/多用户）；fetch+ReadableStream 给自定义协议。


## 不可变前缀：缓存友好的提示布局 + 发送前数 token（来源：AgentPatterns《Prompt Caching: Architectural Discipline》2026-07-18 + munderdiffl.in 2026-06-04 + hidekazu-konishi 2026-06-07 实拉，与 §压缩只付本次范围 分工——那条管"省 token 的边界"，本条管"省 token 的布局"）
- **不可变前缀模式（immutable prefix）**：稳定内容（system prompt→工具定义→项目指令）放最前，易变内容（对话历史/最新工具结果）放最后——缓存命中依赖**字节级相同前缀**，中间改一个字整个前缀失效。判据：**稳定内容前置、易变内容后置，且前缀在会话中保持 byte-identical**。
- **append 不 rewrite**：会话中途想改前缀内容，用追加/新增段落表达，不回编辑旧前缀——回编辑让缓存前缀失效，等于把前面的钱重付一遍。判据：**"改前缀"先问"能不能改成追加"**。
- **保持轮次流动防缓存过期**：缓存有 TTL（如 5 分钟/1 小时），长时间停住会让缓存过期重新计费；批量小任务串起来跑比隔很久一次更省。判据：**停顿时间超过 TTL 时，缓存收益清零**。
- **发送前数 token（token counting 前置）**：请求发出前先数一遍 token，prompt 膨胀在构建时发现，而不是在账单上发现。判据：**"发送前测量"成为流水线一步，不依赖事后看费用**。
- 反模式：前缀里混入每轮变化的时间戳/随机串；中途编辑旧前缀；会话隔几小时再续跑还指望缓存命中。
- **提升层**：工作流（成本布局）。


## 脚本输出隔离：确定性操作打包成脚本，代码永不进上下文，只回输出（来源：Anthropic Agent Skills 官方文档 docs.anthropic.com 2026-09-23 实拉）
原文：When Claude runs validate_form.py, the script's code never loads into the context window. Only the script's output (like "Validation passed" or specific error messages) consumes tokens.；No practical limit on bundled content: Because files don't consume context until accessed, Skills can include comprehensive API documentation, large datasets, extensive examples...

- **确定性操作一律脚本化，运行时只回输出**：校验、转换、提取、批量处理这类不需要模型判断的活，写成脚本由执行环境跑——**脚本代码本身不进上下文，只有输出（"Validation passed"/错误消息）消耗 token**。→ 判据：**"让模型生成等价的临时代码"是双倍浪费**——既烧生成时的思考 token，又烧把代码读进上下文的 token；预置脚本一次打包，每次调用只付输出费。
- **资源打包零上下文代价**：API 文档、数据库 schema、大示例、参考数据可以**直接捆绑进技能/工具目录**——文件在访问前不占上下文，按需读取单个文件。→ 判据：**"会不会把上下文撑爆"不是捆绑资源的理由**——不进上下文的资源不花钱，只有被读进窗口的那部分才花钱。
- **与 §程序化串联的分工**：那条管"流程上模型只在需要判断的环节出现"（编排层）；本条管"单个确定性环节内，代码不进上下文只回输出"（调用层）——两者叠加才是"模型只做判断"的完整实现。
- 反模式：每次让模型现写解析/校验代码而不是调用预置脚本；把大参考文件直接贴进 prompt 而不是放目录按需读；因为"文件太大"不敢打包明明可以按需读的资源。
- **提升层**：工具 / 可复用 Skill（token 结构节省）。

## 记忆 token 分层 + agent 工具化迁移：core 常驻保持小，迁移是工具调用不是批处理（来源：Letta（原 MemGPT）官方文档与 2026-09 实拉、aiworkflowlab《Mem0 vs Letta vs Zep》2026-05-25 + RockB《Agent Memory Frameworks 2026》2026-04-15）
原文：Letta uses an OS-inspired three-tier architecture: core memory (always in-context, like RAM — the agent always sees this), recall memory (recent conversation history stored outside context but searchable, like cache), and archival memory (unbounded external store the agent queries on demand, like disk). Agents actively manage transitions between tiers by calling built-in memory functions.（core 约 2k tokens）

- **三层记忆按 token 代价分层**：**core（常驻、保持小，~2k，agent 始终可见）** / **recall（历史，在上下文外但可搜索）** / **archival（无限外存，按需查询）**——常驻部分只有 RAM，其余都放"磁盘"按需取。→ 判据：**常驻量是硬预算**——塞进 core 的每一条都占每个 turn 的 token，宁可放 recall/archival 按需检索。
- **层间迁移是 agent 的工具调用，不是定期批处理**：agent 用内置记忆函数（read/write/edit memory）在运行时主动分页自己的上下文——**self-editing**，而不是等"定期整合"批处理。→ 判据：**记忆管理的颗粒度是"某个时刻需要什么"，不是"某个周期整合一遍"**——批处理式整合（ctx §两级沉淀）适合提炼沉淀，工具调用式迁移适合运行时按需装载，两者互补。
- 与 ctx §两级沉淀的分工：那条管"日志→长期记忆的沉淀时机与判据"（整理层）；本条管"常驻/可搜/按需三层的 token 预算与运行时装载"（预算层）。
- 反模式：把大量偏好/历史塞进常驻上下文"图省事"（每 turn 都在烧 token）；记忆只进不出（core 无限膨胀）；非要等"整合时间"才动记忆，而不是按需工具调用。
- **提升层**：工具 / 工作流（记忆 token 预算）。

## 推理模型提示反向原则：三删 + effort 控深度，与标准模型 CoT 策略相反（来源：MasterPrompting《Prompting Reasoning Models: o1, o3, Claude Extended Thinking》2026-02-27 + SurePrompts《7 Principles》2026-04-12 + GitCodar 2026-06-28 实拉）
原文：Stop saying "think step by step" — with reasoning models, they're already thinking step by step internally. Repeating this instruction is redundant and may interfere with the model's natural reasoning process.；Let the model choose its approach；Use effort as a fallback — control depth via the effort parameter (low/medium/high/max).

- **对推理模型：删掉 step-by-step 与推理脚手架**——推理模型内部已在分步思考，重复指令冗余甚至干扰；预设框架（"用 SWOT 分析"）变成能力天花板。→ 判据：**标准模型要"逼它想"，推理模型要"别挡它想"**——同一句话在两类模型上是相反效果。与 §零样本 CoT 的分工：那条管标准模型上 CoT 的成本权衡（贵 2-30 倍换 15-40% 准确率）；本条管推理模型上的反向纪律（不加脚手架、让模型自选方法）。
- **用 effort 参数控深度，不用文字催**：推理深度用
easoning_effort（low/medium/high）或 thinking budget 调，不靠 prompt 文字催"更仔细地想"。→ 判据：**深度是配置不是修辞**——想改深度改参数，改 prompt 既不可控又占 token。
- 反模式：给推理模型贴"think step by step"（冗余且干扰）；预设分析框架限死模型选择（框架=天花板）；用长篇"请深入思考"文字催深度（应调 effort）。
- **提升层**：提示工程 / 输出（推理 token 管理）。

## 检索上下文排序与预算：top-few 硬预算 + 关键放首尾（lost in the middle）（来源：Levelop《LLM Context Window: What Works in Production》2026-07-30 + ApX《Long Context Management with Large Retrieved Datasets》2026-09-20 实拉）
原文：Set a hard token budget for retrieved context and enforce it；it's often beneficial to place the most relevant documents or text chunks either at the very beginning or the very end of the context（对抗 lost-in-the-middle 效应）。

- **检索内容设硬 token 预算，只留 top few 不是 top fifty**：检索回的块按相关性排，只取前几个，总 token 上限硬执行——demo 与生产的差别就在这里。→ 判据：**检索量的判据是"预算"，不是"相关性排序到多少位"**；超过预算宁可少给，不给到截断。
- **关键内容放上下文开头或结尾**：模型对中间的注意最弱（lost in the middle），最重要的文档/块放最前或最后，对抗注意力衰减。→ 判据：**排序本身是质量杠杆**——同样的内容，放在中段和放首尾效果不同；组装上下文时按重要性排位，不是按检索顺序原样塞。
- 与 §成本四层/上下文预算的分工：那条管"每层怎么省 token"；本条管"检索来的上下文怎么排位、卡多少预算"——省下的 token 要花在最容易被注意到的位置。
- 反模式：检索回 50 块全塞进去（超预算被截断，反而降质量）；按检索分数顺序原样排列（最相关的可能沉在中段）；省 token 时把关键块裁掉。
- **提升层**：工具 / 工作流（检索上下文组装）。

## System prompt 分层预算：identity/capability/behavioral/context 各层容量不同（来源：Blck Alpaca《System Prompts for Agents: 12 Design Patterns》2026-06-09 + Zylos《Prompt Engineering for AI Agent Systems》2026-03-30 实拉）
原文：Identity 50-200 tokens / Capability 800-2,000 tokens（含工具 schema）/ Behavioral 200-600 tokens / Context 100-400 tokens（动态）。

- **system prompt 按四层组织，各层有不同 token 预算**：**identity（角色/领域/边界 50-200）**轻量锚定防角色漂移；**capability（可用工具与何时用 800-2000，含 schema）**是大头但只写"工具做什么、什么时候优先用哪个"，不写实现；**behavioral（输出格式/风格/Never X 200-600）**；**context（日期/用户/活动工作流 100-400）动态变化**。
- **动态层必须放最后且最小**：context 层是唯一每轮变的——与 §Relocation Trick 同源，动态内容放尾部避免污染前缀缓存；budget 上动态层最小化，静态层一次写够。
- 判据：**加 system prompt 内容先问"它属于哪层、这层预算还有没有"**——把工具实现细节塞进 identity 层、把每轮变化塞进 capability 层，都是层错位，既涨 token 又降稳定。
- 与 r140-A §技能三级加载分工：那条管"技能文件怎么分层加载（元数据 100t 常驻/正文按需）"；本条管"system prompt 本体怎么分层分配预算"。
- 反模式：identity 层写成长篇人设；capability 层堆工具调用示例；behavioral 层塞任务上下文；context 层放回静态规则。
- **提升层**：工具 / 可复用 Skill（提示结构预算）。

## 记忆写入时序：先响应后提取，提取用便宜模型，收尾合并 session→global（来源：Ascheriit《AI Memory Systems for Long-Running Agents》2026-07-02 + OpenAI Agents SDK《Context Engineering for Personalization》2026-01-05 实拉）
原文：Extraction adds latency; users should receive the response first；SHOULD use a cheap, fast model for extraction (Haiku, gpt-4o-mini) rather than the primary generation model. Extraction is a classification/parsing task, not a reasoning task；收尾 Consolidate session memories into global memory. Deduplicate overlapping notes. Resolve conflicts using recency wins. Clear session memory so the next run starts clean。

- **记忆提取绝不阻塞用户响应**：提取加延迟，用户应先收到响应——提取放到响应之后异步做。→ 判据：**响应路径和记忆路径是两个通道**，记忆提取不得插入主链路。
- **提取用便宜模型**：提取是分类/解析任务不是推理任务——用 Haiku/gpt-4o-mini 级别，不让生成模型兼职。→ 判据：**任务的"难度定档"先于模型选择**——与 §模型分派"机械执行给便宜模型"同源，记忆提取是典型机械档。
- **收尾合并 session→global：去重 + 冲突 recency wins + 清空 session 下次干净起跑**——形成可重复循环：注入 → 推理 → 蒸馏 → 合并。
- 与 ctx §记忆提取四策略/两级沉淀分工：那条管"**提取什么、什么时候提取**"（策略+校验）；本条管"**提取的时序与成本**"（响应后异步 + 便宜模型 + 收尾合并）。
- 反模式：主模型每次对话边答边存（延迟+贵）；提取塞在主响应前；session 笔记从不合并、越攒越大。
- **提升层**：工作流 / 可复用 Skill（记忆写入时序）。

## 代码库上下文：repo map（AST+PageRank+token 预算）+ launch point 决定可见性（来源：Agent Patterns《Repository Map Pattern》2026-09-15 + 13labs《Codebase Too Big》2026-08-11 + Aider repo map 2026-09-15 实拉，与 §检索上下文排序 互补——那条管"结果怎么排/预算怎么定"，本条管"代码库结构怎么进上下文"）
- **repo map pattern**：tree-sitter 解析出符号（函数/类/方法）+ 调用边与导入边 → **PageRank 算符号重要性**（偏向任务提到的文件）→ **binary-search 把最高排名符号的签名塞进 token 预算** → 每次动作前先读 map 再读代码。→ 判据：**上下文里放"哪些符号存在、怎么连"，不放实现细节**；目录列表/文件样本/关键词 grep 是低信号高浪费。
- **launch point 决定可见性**：从最窄子目录启动 agent（如 packages/api/），加载该目录及其祖先的说明、不加载兄弟包——**"你在哪启动，它就能看见什么"**。
- **显式 file set**：提示词点名涉及的文件，胜过让 agent 自己探索。
- 与 §三级加载（L1 元数据/L2 摘要/L3 按需）合流：repo map 是代码库版的"L1 结构地图"——**先给骨架再按需取肉**。
- 反模式：整个仓库塞进上下文；靠目录树猜依赖；agent 从仓库根启动结果被兄弟包指令污染。
- **提升层**：工具 / 工作流（代码库上下文加载）。

## 工具输出落库指针 + 按需检索召回：大输出不进上下文，进可检索库（来源：GitHub context-mode（Claude Code 上下文治理，2026-06）+ X-CMD 指南 2026-09-07 实拉；与 §脚本输出隔离 互补——那条管"脚本代码永不进上下文只回输出"，本条管"输出比摘要大时怎么办"）
- **原始输出留在沙箱/子进程/本地库，上下文里只放一行指针**：工具输出落 SQLite（FTS5 全文索引），模型需要数据时用 BM25 检索召回命中片段，不是把整份输出塞回。实测工具输出压缩约 98%。
- **会话续接同样走检索**：文件编辑、git 操作、任务状态、错误、用户决策全部写入本地库；会话 compact 后**不把整条历史塞回上下文**，用 FTS5+BM25 只召回与当前问题相关的事件。→ 判据：**"存起来"不等于"塞回去"**——持久化的是可检索库，不是待重放的完整转录；重放整条历史=把压缩省的 token 又花回去。
- **一次批量调用替换多次单步调用**：ctx_batch_execute 一类批处理入口，把 30+ 次工具调用合并为一次调用（结果仍走落库指针）。
- 与 §脚本输出隔离的分工：那条管"代码不进上下文"，本条管"**输出不进上下文但保证可召回**"；输出小→直接回传（走那条），输出大/需要跨轮追溯→落库指针（走本条）。
- 反模式：把大输出摘要后丢进上下文（丢失可召回性）；把落库内容整段重放（token 白省）；只存不建索引（存了也找不到）。
- **提升层**：工具 / 可复用 Skill（输出与上下文的隔离通道）。

## 精简优先的实证：Claude Code 删掉 80% system prompt 而无评估损失（来源：Anthropic Context Engineering Guide（Claude 5 代）2026-07-24 实拉；与 §system prompt 分层预算 互补——那条管"各层给多少预算"，本条管"预算本身该不该这么大"）
- **巨指令块不是能力的来源**：Anthropic 对新一代 Claude 删掉 Claude Code 超过 80% 的 system prompt，评估无可见损失——高绩效 agent 的形态是**精简提示 + 更好工具 + 渐进披露 + 记忆 + 结构化引用**，而不是把行为规则全写进提示词。
- 判据：**新增一条指令前先问"这条能不能由工具描述 / 记忆 / 引用承担"**——提示词里每多一行硬规则，都是对每轮上下文的税；能用结构替代的指令不写进提示词。
- 与 §分层预算的分工：那条管"身份/能力/行为各多少字合适"，本条管"**总量本身要持续瘦身**"——预算分配不解决"预算过大"的问题。
- 反模式：靠堆行为规则提升质量（评估往往无收益还拖慢每轮）；把工具能表达的能力写进 system prompt 重复声明。
- **提升层**：模型 / 工具（提示词瘦身的实证依据）。


## 上下文注入顺序：关键信息放首尾，中间是注意力盲区（来源：Liu et al. 2023《Lost in the Middle》+ 2026 长上下文评测综述（U 型曲线收窄但未消除）2026-07 实拉；与 §只注入相关信息 互补——那条管"注入什么"，本条管"注入的顺序"）
- **注意力呈 U 型**：关键信息在长上下文首尾时召回最好，在中间系统性下降——2026 前沿模型中间凹陷收窄但未消除。**有效上下文不随长度均匀**：塞得进窗口 ≠ 用得起来。
- **注入时主动重排**：把最相关的证据/指令放在开头或结尾，别让关键信息埋在中段；多文档时按相关度排布而非按源顺序。
- 判据：**上下文组装是一次排序决策，不是拼接**——谁放首、谁放尾、谁进中间，直接决定模型能不能用上它；"更多 token 不等于更好答案"。
- 与 §检索排序预算的分工：那条管"召回多少条"，本条管"召回后怎么排进上下文"。
- 反模式：按抓取/拼接顺序原样塞入（关键证据随机落在中段）；把要模型重点处理的指令夹在长文档中间。
- **提升层**：工具 / 工作流（上下文注入质量）。

## 记忆读取按需触发 + 摘要锚点定向：不 always-on 检索，不确定才查（来源：Oblivion《Self-Adaptive Agentic Memory Control》arXiv 2604.00131 + HiGMem arXiv 2604.18349 2026-08 实拉；与 §记忆写入时序 互补——那条管"什么时候写"，本条管"什么时候读"）
- **读路径与写路径分开设计**：读路径根据 **agent 不确定性和记忆缓冲充分性**决定何时查记忆，避免冗余的 always-on 访问；写路径只强化**实际贡献了响应的记忆**（不是全记）。
- **摘要做语义锚点**：先看高层事件摘要，用摘要预测哪些相关轮次值得读，再定向读取那一小簇——比全量向量检索便宜且证据更可靠（HiGMem 实测避免过高检索开销）。
- **遗忘=可及性衰减，不是删除**：记忆控制靠衰减驱动降低可及性（读不到了但还在），而非显式删除——与 r135-C ADD-only 软衰减同源合流。
- 判据：**"每轮都查记忆"和"从不查记忆"一样是错的**——只有"不确定答案/当前缓冲不足"时才触发检索；查之前先看摘要锚点缩小范围。
- 反模式：把全部记忆向量化每轮检索（贵且噪声）；凭感觉随手查（该查不查/不该查乱查）。
- **提升层**：工具 / 工作流（记忆检索成本控制）。


## 上下文作为演化工件：轨迹提炼教训→结构化增量更新，防内容崩溃（来源：ACE《Agentic Context Engineering》ICLR 2026 + Meta Context Engineering arXiv 2601.21557 2026-08 实拉；与 §prompt 版本生命周期 互补——那条管"版本怎么管"，本条管"内容怎么演化"）
- **上下文是"演化剧本"不是一次性写的**：三角色流水线维护——**Generator**（用当前上下文解新问题并留全轨迹）→ **Reflector**（审轨迹，提炼成功实践+失败的具体教训）→ **Curator**（把教训转成**结构化局部增量 deltas** 追加/修改上下文）。
- **增量更新防崩溃**：反复整段重写会让知识丢失、语义漂移；结构化小步追加/修改保留详细知识——"离线（system prompt）和在线（会话上下文）都可以演化"。
- 判据：**教训进上下文要走"提炼→增量"两步，不是把失败原文贴回去**——贴原文=上下文膨胀；提炼成 deltas=知识累积。
- 反模式：跑完任务把整个轨迹写进记忆（膨胀）；每轮整段重写 system prompt（丢失积累）；失败教训不落上下文（下次同错）。
- **提升层**：工具 / 工作流（上下文自我演化）。

## 样例驱动渐进式引导：让 AI 从样例归纳方法论，人只判断对错（来源：WaytoAGI 文章精选·一泽 Eze《样例驱动的渐进式引导法》2026-07-04 实拉；与 §精简优先实证 互补——那条管"提示词总量怎么瘦"，本条管"提示词怎么从样例生成"）
- **不给规则给样例**：把 2-3 个理想输入输出样例交给 AI，让它自己从表象里**归纳出方法论**（逻辑分析+抽象总结），用户只对归纳出的方法做对错判断，零星提意见。
- **迭代回路**：AI 基于用户判断持续反思，总结出更优质的内容生成方法与要求——提示词不是一次写成的，是"样例→归纳→人验收→再归纳"滚出来的。
- 判据：**"从样例反推方法"比"描述想要什么"门槛低**——描述想要什么需要你先想清楚规则，给样例只需要你选出好例子；AI 负责归纳，人只做验收者。
- 反模式：直接要求 AI"写个提示词"（它只能泛泛而谈）；用户逐条教规则（把归纳工作揽回自己身上）。
- **提升层**：可复用 Skill（提示词生成方法）。

## 上下文显式分节标签：系统指令/检索上下文/对话摘要分块标注，不混单块（来源：maraj.ai《Context Engineering Playbook》2026-04 实拉 + agentpatterns.ai《Context Engineering》2026-05 实拉；与 §上下文注入顺序（U 型注意力置首尾）互补——那条管"各块排在哪"，本条管"各块长什么样、怎么标注"）
- **完整上下文按显式、带标签的节组织**：[SYSTEM INSTRUCTIONS]（身份/行为/约束）、[RETRIEVED CONTEXT]（按相关度排序的文档）、[CONVERSATION SUMMARY]（历史摘要）——**不要把系统指令、检索内容、对话历史混进一个无区分的大块**。
- **分节的价值在可定位与可隔离**：模型能区分"这是规则、这是材料、这是历史"，检索注入与对话历史不会淹没指令；后续新增上下文往对应节里放，不重排其他节。
- **每节内部再排序**：检索节内部按相关度从高到低，最关键的放节首——分节解决"混在一起"，排序解决"节内先后"。
- 判据：**上下文组装先分节再排序**——分节是结构决策（哪些信息类别该有独立身份），排序是顺序决策（同节内谁先谁后）；两者独立可调。
- 反模式：全上下文一个大 prompt 块（模型无法区分规则与材料）；给检索节也塞对话历史（隔离失效）。
- **提升层**：工作流 / 可复用 Skill（上下文组装结构）。

## 技能加载会话快照：清单会话内定格，变更才刷新（来源：OpenClaw 官方 docs.openclaw.ai·	ools/skills，2026-09 实拉；与 §只注入相关信息 分工——那条管"每轮注入多少"，本条管"技能清单多久重扫一次"）
- **session 启动时快照 eligible skills 列表，整个 session 复用**：不会每轮重新扫描全部技能——**技能清单是会话级常量，不是每轮变量**。
- **仅两类事件触发 mid-session 刷新**：① 某个 SKILL.md 文件被修改（watcher 检测）；② 新的 eligible remote node 接入。刷新后的列表**下一 turn 生效**，不打断当前 turn。
- 判据：**清单定格省的是"反复重扫"的固定成本；变更触发保的是"改完能立刻用上"**——两件事拆开：不因省重扫而错过更新，也不因怕错过更新而每轮重扫。
- 反模式：每轮都重扫全部技能（把固定成本变成每轮成本）；或反过来整个会话死锁旧清单（改了 SKILL.md 也不刷新）。
- **提升层**：工作流（技能加载成本控制）。


## 第三方技能选型三判据：安装量/来源信誉/源仓库热度（来源：skills.sh 
ercel-labs/skills/find-skills，2026-04 实拉；与 WB ctx 工具面安全分工——那个管"装完怎么防注入"（审 description/同名拦截），本条管"装之前先筛掉低质量的"）
- **装任何第三方 skill 前先过三键**：① **安装量**——1K+ 安装优先，<100 要谨慎（几乎没人用的东西多半有坑）；② **来源信誉**——官方源（vercel-labs/anthropics/microsoft 等）> 未知作者，作者维度先于内容维度；③ **源仓库热度**——回查源仓库 stars/维护活跃度，README 与 issue 是真实质量信号。
- **三键是过滤器不是证明**：三键全绿只说明"值得进一步看内容"，不替代内容审查（SKILL.md/脚本逐行读、测跑）；三键任一红则默认不装。
- 判据：**先筛"值不值得看"，再谈"内容安不安全"**——把质量门槛前置到选择阶段，而不是装上后才发现是垃圾。
- 反模式：看见 description 诱人就装（标题党）；只看 stars 不看作者（刷星仓库）；装了之后才发现缺维护/有坑（选择阶段没筛）。
- **提升层**：工作流 / 可复用 Skill（技能引入门槛）。

## 注入出口检测两法：canary 被动证据 + LLM 主动检测器（来源：rapidclaw《Prompt Injection Defense 2026 Playbook》+ Zylos《Defensive Prompt Engineering for Multi-Tool AI Agents》2026-05 实拉；与 WB ctx 工具面安全分工——那个管"入口防注入"（预检清单/审 description），本条管"出口抓已成功的外泄"）
- **canary token（被动证据，零成本）**：在 system prompt 埋一个唯一、不可猜的字符串，它没有任何正当理由出现在输出、工具调用参数或外发网络请求里——一旦出现，就是**成功外泄的证明**，即使攻击本身是全新的。它把检测问题从"识别所有攻击载荷"（不可能）变成"识别这一个字符串"（平凡）。
- **LLM 检测器（主动拦截）**：用独立 LLM 当注入检测器审输入，AgentDojo 基准实测（GPT-4o/o4-mini 作检测器）误报/漏报 <1%，移除被检注入后下游攻击成功率 <1%。检测器只审不执行，与被检 agent 模型隔离。
- 判据：**canary 抓"已经漏了"，检测器抓"正在进来"**——两者互补不替代；canary 成本≈0 常驻，检测器只在敏感入口启用（有额外延迟成本）。
- 反模式：只装检测器不埋 canary（新攻击载荷检测器可能认不出，没有任何兜底证据）；或只埋 canary 不设入口过滤（漏进来已发生，只能事后证明）。
- **提升层**：工具 / 可复用 Skill（安全面）。


## 主张级可审计四维（deep research 引用的可审计标准）：来源覆盖/来源健全/矛盾透明/审计成本（来源：arXiv 2602.13855《From Fluent to Verifiable: Claim-Level Auditability for Deep Research Agents》2026-09 实拉；与 ED 引用纪律分工——那个管"引用必须真实可查"，本条管"报告产出怎么证明每条主张都有出处"）
- **主张级（claim-level）可审计，不是段落级**：报告里每条事实性主张单独挂来源——"这条结论由哪几条来源支持"可逐条回答。
- **四维测量**：① **provenance coverage**（多少主张有来源覆盖——没覆盖的裸主张是首要风险）；② **provenance soundness**（来源真的支持该主张吗——有来源但不相干的比没来源更误导）；③ **contradiction transparency**（来源间矛盾是否显式标出，而不是挑一边藏一边）；④ **audit effort**（第三方核验这份报告要花多少力气——审计成本是报告质量的一部分）。
- 判据：**"有引用"不等于"可审计"**——引用存在只满足第一维；全部主张能逐条回答"谁支持、支持什么、有没有矛盾、核验要多快"才叫可审计。
- 反模式：报告末尾堆参考文献但正文主张找不到对应条目；来源与主张相关性靠感觉；来源间打架时不标冲突；核验需要重跑整个研究过程。
- **提升层**：工作流 / 可复用 Skill（研究报告产出标准）。

## 技能开发两实例迭代闭环：基线→最小草稿→实测→精修（来源：SkillsMP 实拉 zebbern/agent-skills-authoring 转述 Anthropic 推荐模式，2026-09-17 实拉；与 §样例驱动渐进式引导分工——那条管"提示词怎么从样例生成"，本条管"技能开发怎么闭环迭代"）
- **先建无 skill 基线**：让 agent 在**没有该技能**的情况下跑代表任务，记录真实缺口——不先看缺口就写技能=凭印象写。
- **写最小草稿**：只写足以补上观测到缺口的最少内容，不一次写全（技能是迭代产物，不是一次成型文档）。
- **第二实例实测**：用全新 agent 实例加载草稿技能，跑 2-3 个真实 prompt，观察它卡在哪、漏掉哪条指令——新实例没有作者心证，才能暴露"只有作者懂、指令没传达"的缺口。
- **回改再扩**：把实测观察带回给作者实例精修，满意后才扩大测试集。
- 判据：**"作者觉得写清楚了"不等于"陌生实例能用"**——必须跨实例验证指令传达；基线对照区分"技能补的"与"模型本来就会的"。
- 反模式：不测基线直接写；一次写全凭想象补缺口；只在作者自己的会话里自测。
- **提升层**：可复用 Skill（技能迭代开发流程）。


## 运行时工具集稳定性纪律：不中途换工具/模型，用工具模拟状态迁移，延迟加载而非删除（来源：Claude 官方博客 claude.com/blog《Lessons from building Claude Code: Prompt caching is everything》2026-04-30 实拉；与 §不可变前缀 互补——那条管"字节级前缀稳定"（缓存布局面），本条管"会话运行时工具/模型集合不变"（调用面））
原文：Don't change tools or models mid-conversation. Use tools to model state transitions (like plan mode) rather than changing the tool set. Defer tool loading instead of removing tools.
- **工具/模型中途不变更**：换工具或换模型 = 前缀失效 + 行为漂移——缓存前缀按字节匹配，运行时换任何一个成员，其下整段缓存作废。→ 判据：**会话开头定死的工具集与模型，中途不加不减**；要变能力靠追加新工具（前缀末尾追加不破坏既有缓存），不替换旧工具。
- **用工具模拟状态迁移，不换工具集**：要表达"进入计划模式/只读模式"这类状态变化，用**工具/开关表达状态**（如 plan mode 切换），而不是换一套工具——状态是会话内的变量，工具集是会话内的常量。
- **延迟加载而非删除**：暂时用不上的工具**推迟加载**而不是从清单里删掉——删除会改变工具列表（前缀+每次调用的 schema 都变）；推迟加载让清单保持稳定。
- 与 §技能加载会话快照的分工：那条管"技能清单多久重扫一次"；本条管"工具/模型集合在会话内怎么保持不变"。
- 反模式：中途把工具 A 换成工具 B（前缀失效 + 模型行为重学）；用"换工具"表达状态变化；临场删工具省 token（省的是边际、赔的是整段缓存）。
- **提升层**：工具 / 工作流（缓存友好的运行时纪律）。


## 缓存命中率当 uptime 监控：缓存破坏按事故告警，fork/分支共享父前缀（来源：Claude 官方博客《Prompt caching is everything》2026-04-30 + developersdigest《Prompt Caching in the Claude API: A Production Guide》2026-04-29 实拉；与 §保持轮次流动防缓存过期 互补——那条管"停顿超 TTL 缓存清零"（时间面），本条管"命中率观测告警 + 分支共享"（运维面））
原文：Monitor your cache hit rate like you monitor uptime. We alert on cache breaks and treat them as incidents. A few percentage points of cache miss rate can dramatically affect cost and latency. Fork operations need to share the parent's prefix.
- **缓存命中率是运行时指标，不是一次性优化结果**：改完提示结构后**持续盯命中率**——几个百分点的 miss 率就会显著推高成本与延迟；缓存破坏（cache break）按**事故**处理（告警+定位），不当作"偶尔掉一下"。→ 判据：**命中率下降先找"谁动了前缀"**，而不是先怀疑模型或网络。
- **fork/分支操作必须共享父前缀**：并行分支/子任务复制父会话时，**共享父级前缀**（复用已缓存部分），不从头重建——否则每个分支都重付一遍缓存写入。
- **break-even 判据**：前缀在 5 分钟内被复用 >1-2 次就值得缓存；>2k token 的稳定内容（system prompt/技能说明）随每次调用发出是显性收益。→ 判据：**先问"这段前缀复不复用、多久内复用"，再决定要不要为它布缓存**。
- 与 §不可变前缀的分工：那条管"布局怎么摆"（静态前动态后）；本条管"摆完之后怎么盯"（命中率+告警）+ 分支共享。
- 反模式：优化完命中率就不再回看；缓存掉点不去定位直接调模型；每个并行分支从头 prefill。
- **提升层**：工作流（成本观测与告警）。


## 工具返回字段裁剪：工具只回 LLM 需要的字段，非完整 API JSON（来源：n8n Community 实测帖《Each tool you attach to an AI Agent node is re-billed every turn》2026-07-24 实拉；与 §脚本输出隔离/落库指针 互补——那条管"输出不进上下文或转移存储"，本条管"输出内容从源头瘦身（字段级）"）
原文：Instead of returning complete API responses, our tools now return only the fields the LLM needs (for example, property_name, price, and availability instead of the full JSON). That alone cut thousands of tokens over the course of a run.；Each agent only receives the tools it actually needs, which noticeably reduced prompt size and improved tool selection.
- **工具响应在源头裁剪到所需字段**：工具写返回时只给 LLM 要用的那几列（property_name/price/availability），不给完整 JSON——实测一次运行省数千 token。→ 判据：**"这段返回模型要读哪几个字段"先于"把结果原样回传"**；能在工具层裁，就不让模型在上下文里裁。
- **每个 agent 只挂它实际需要的工具**：工具定义每轮都计费（与 §成本分型边际项同源），少挂一个少一份每轮开销，还改善工具选择（工具少，模型选对概率高）。
- 与 §同一份结果两个消费方分工：那条管"给模型的短、给程序的全，两路分开"；本条管"**给模型的那路，内容本身按字段裁剪**"——裁的是字段不是视图。
- 反模式：工具把整表/整个 API 响应回传，让模型在上下文里挑；agent 挂满所有可用工具；裁到连判断必需的上下文都丢。
- **提升层**：工具 / 工作流（输出侧 token 节省）。


## 按需装载工具/能力 + 缓存安全的节奏提醒：上下文要"省"也要"不忘"（来源：Pydantic AI on-demand capabilities / tool-search / system-reminders，2026-09-27 实拉）
- **按需装载，不预付全部 schema**：工具/能力默认只给模型一个**单行目录条目**，具体指令与 schema **只在被实际调用时才拉进上下文**——大量工具的 agent 只为用到的工具付 token（与 §工具返回字段裁剪 同一方向：那条管"返回的体积"，本条管"工具定义本身的体积"）。判据：**工具越多，越不能把所有 schema 常驻**；能搜索/延迟加载就别全量注入。
- **长任务用节奏提醒对抗指令遗忘，且不破坏缓存**：系统提醒按**节奏或条件**重新注入（如"你忘了最初的约束吗"），实现上必须 **cache-safe**（不移动已缓存前缀），否则提醒一来把整段前缀缓存打崩、反而更贵。判据：**长运行里"重要指令会不会被冲掉"是独立风险，不能靠一次性 system prompt 解决**；但重注方式必须保证不 bust 缓存。
- 与 §记忆 token 分层 分工：那条管"常驻量硬预算与按需装载历史"，本条管"工具定义的按需装载"与"运行中指令保活"。
- 提升层：工具（按需装载）/ 工作流（指令保活）。


## 工具循环的 O(n²) 隐藏账单：每步重放全量历史→固定窗口截断回 O(n)，且要故意为之（来源：dev.to/wartzarbee《smolagents replays its whole memory every step: the O(n²) token bill nobody mentions》2026-08-25 实拉；与 §记忆 token 分层/上下文预算 互补——那条管"常驻量硬预算与按需装载"，本条管"工具循环每步重放的成本机制"）
原文：This turns the input curve from quadratic back toward linear: a fixed window of history instead of an ever-growing one. You trade some long-range recall for a bounded bill — for most tool-loop tasks that is the right trade, and you make it deliberately instead of discovering it on an invoice.
- **工具循环每步重放全量历史 = O(n²) 隐藏账单**：多步工具循环里，第 k 步的输入=前 k-1 步全部历史，总输入量是 n² 量级——没人提，但账单上一直在涨。→ 判据：**长工具循环先算"步数 × 每步累计历史"的总量**，而不是只看单步。
- **固定窗口截断把曲线拉回线性**：上下文只保留最近 N 步（fixed window），丢远距召回换有界账单——多数工具循环任务这是对的取舍。→ 判据：**"故意截断"和"在账单上发现"是两件事**——截断窗口是主动决策，不是等到发票才被迫。
- **其他杠杆按钝度排序**：先降 max_steps（默认 20 太高，游走 run 能悄悄跑满）→ 再截窗口 → 再换便宜模型。
- 与 §工具返回字段裁剪的分工：那条管"每次返回的体积"（单步瘦身），本条管"**步与步之间历史怎么累积**"（多步总量）。
- 反模式：几十步工具循环全量重放历史；等账单爆炸才想到截断；把 max_steps 当不用管的默认值。
- **提升层**：工作流 / 工具（工具循环成本机制）。


## RAG 检索的时效与顺序：先去重后检索 + 时间戳过滤陈旧上下文；提示漂移用类别清单 + 模式解析兜底（来源：Make 官方 make.com/en/how-to-guides/llm-integration《How to build an LLM integration》2026-09-23 实拉；与 §检索上下文排序预算 分工——那条管"召回多少条、放哪"，本条管"检索的时序与数据新鲜度"）
原文：Stale context: retrieval module read outdated CRM state. Fix by moving retrieval after deduplication or adding a timestamp filter.；Malformed output: prompt drift returns prose instead of structured fields. Fix with a stricter category list and a Text Parser > Match Pattern fallback.

- **陈旧上下文是独立失败类，不归"召回质量"管**：检索模块读到的是过期数据（旧 CRM 状态）——检索本身没错，错在**检索发生在数据变化之前**。→ 判据：**先问"这次检索读的是不是最新状态"再问"召回准不准"**；数据变更/去重操作排在检索之前，或给检索加时间戳过滤。
- **提示漂移（返回散文而非结构化字段）的修复顺序**：先**收紧类别清单**（枚举范围更严），再挂**模式解析兜底**（Match Pattern fallback）——不是只改提示词措辞。→ 判据：**结构化输出失效时，"更严的枚举"是规则层修复，"模式解析"是解析层兜底**，两层都要，只改语气是无效修复。
- 与 §结构化输出两态判据 的分工：那条管"怎么判输出对不对"（验证面）；本条管"**输出变回散文时用什么修**"（修复面）。
- 反模式：检索永远排在写操作后仍读到旧值（忘了加时间戳过滤）；提示词漂移后只改 prompt 措辞（不收紧枚举也不加解析兜底）；把陈旧上下文当成召回质量问题重做 embedding。
- **提升层**：工作流（RAG 时效与输出修复）。


## 人机路由的过升级治理：收紧置信阈值 + 补边界示例，不是加规则（来源：Make 官方 make.com/en/blog/agentic-process-automation《What is agentic process automation》2026-09-23 实拉；与 wb-execute-discipline §换挡检测分工——那条管"能力不足时换模型"，本条管"把人机路由边界送人太频繁怎么调"）
原文：Over-escalation: the agent routes too many edge cases to humans. Fix by tightening your confidence threshold and adding clearer boundary examples.

- **过升级是路由问题不是能力问题**：agent 把太多边界 case 交给人工——路由边界太松，不是它"不会做"。→ 判据：**送人太频繁先调阈值与边界示例，不急着换模型**——换模型修不了"该不该送人"。
- **修复是两件事：收紧置信阈值 + 补清晰边界示例**：阈值管"多自信才算能自主"，边界示例管"哪些案例明确该自主/该送人"——示例让阈值有锚点，阈值让示例可执行。→ 判据：**只调阈值不补示例=阈值没有参照物；只补示例不调阈值=示例不落地**。
- 与 §答案分档 的分工：那条管"输出的轻重档"（给用户什么）；本条管"**任务去留人机谁做**"（路由给谁）。
- 反模式：边界 case 送人多就写更多规则（膨胀且难维护）；只调阈值不补边界示例（误伤正常自主）；把过升级误判为模型能力不足去换强模型。
- **提升层**：工作流（人机路由边界）。


## 模型迁移收尾三清单：集成测试 / 长度控制提示词调优 / 成本-限流重基线化（来源：Claude API skill 官方 platform.claude.com/docs/en/agents-and-tools/agent-skills/claude-api-skill，2026-09-23 实拉；与 §换挡顺序分工——那条管"降档过程怎么回归"，本条管"迁移完成后的收尾交付物"）
原文：As it edits, the skill explains each change and its motivation inline. On completion, it produces a checklist of items that require manual verification (typically integration tests, length-control prompt tuning, and cost/rate-limit re-baselining).

- **模型迁移完成 ≠ 可以上线**：迁移动作做完后收尾**必须产出需人工核验的清单**——具名三类：① **集成测试**（真实链路跑通）② **长度控制提示词调优**（新模型输出长度特性变了，长/短控制要重调）③ **成本与限流重基线化**（价格、速率上限全变了，原预算与限流假设作废）。→ 判据：**迁移报告结尾必须有"待人工核验项"清单**，没有=迁移只做了一半。
- **每处修改行内说明动机，不攒到最后解释**：迁移中每个改动当场说明"为什么这么改"——收尾清单只管"还要人验什么"，动机解释在改的时候给。→ 判据：**行内动机 + 收尾清单是两段**，前者防无动机改动，后者防"以为改完就能上"。
- 与 §可自检追问的分工：那条管"给用户的实质性答案后附具体追问"；本条管"**模型迁移这类工程动作的收尾核验**"——核验对象不同（用户决策 vs 工程迁移）。
- 反模式：迁移完直接宣布完成（跳过了集成测试/调优/重基线）；改动不解释动机攒到最后；清单只写"请验证"不具名三类项。
- **提升层**：工作流（模型迁移收尾）。


## 技能触发评测配比规格：20 条 queries 8-10/8-10、每条跑 3 次算触发率、基线对比含 token 用量（来源：agentskills.io 官方规格 agentskills.io/skill.md，2026-09-23 实拉；与 wb-skill-authoring §caliper 闭合邻域分工——那条管"竞争集封闭/两方向计分"（原理面），本条补"具体配比与重复次数"（操作面））
原文：Test triggering — Create 20 eval queries (8-10 should-trigger, 8-10 should-not-trigger) with varied phrasing, explicitness, and complexity. Run each query 3 times and compute trigger rates. 8. Test output quality — Run 2-3 test cases with the skill and without it (baseline). Grade outputs against assertions. Compare pass rates and token usage.

- **触发评测给固定配比**：20 条 eval queries——8-10 条应触发 + 8-10 条不应触发，措辞/显式度/复杂度都要有变体（防"只有一种问法能触发"）。→ 判据：**触发测试两方向都要覆盖，且各占约一半**；只测"该触发能触发"测不出抢活。
- **每条 query 跑 3 次再算触发率**：单次触发/不触发是噪声，3 次算率才有统计意义。→ 判据：**触发率=每条 3 次的重现率**，不是"20 条里命中几条"。
- **输出质量=带技能 vs 无技能基线的对比，且比两样：通过率 + token 用量**：各跑 2-3 个用例，按 assertions 评分；技能既补能力又省 token 才算合格。→ 判据：**基线对比要同时看质量与成本两维**——只提升质量但烧 token 翻倍，不是合格技能。
- 与 §技能两实例迭代闭环 的分工：那条管"开发怎么闭环"（基线→草稿→实测→回改）；本条管"**闭环里的评测具体怎么配数**"（20 条配比/3 次重复/双维对比）。
- 反模式：只写 5 条"该触发"的 query 测触发；每条只跑一次就当结果；输出质量测试不做无技能基线；只看通过率不看 token 用量。
- **提升层**：可复用 Skill（技能评测规格）。


## 记忆按业务主体（actor）归属，能力随调用携带（来源：n8n 官方 blog.n8n.io/node-spotlight-amazon-bedrock-agentcore《Build multi-agent teams that remember every customer with Amazon Bedrock AgentCore》2026-09-23 实拉；与 ctx §记忆分层分工——那条管"记忆怎么分层（core/recall/archival）"，本条管"记忆按什么归属、能力怎么分发"）
原文：AgentCore's Managed memory is scoped by actor and session, so an Actor ID that identifies the customer rather than any single agent gives every specialist the same history to read and write, and that history outlives an individual workflow execution. And because the tools, skills, model, and instructions travel with each invocation rather than being fixed on a deployed agent, one agent can serve all four specialists instead of provisioning four.

- **记忆作用域=业务主体（actor）×session，不是 agent 实例**：用 Actor ID（识别客户/用户）而非单个 agent 作记忆归属——同一客户的所有专家读写同一份历史，历史**活过单次 workflow 执行**。→ 判据：**问"这段记忆属于谁"而不是"属于哪个 agent"**——按 agent 分记忆，客户跨专家换人后记忆就断了。
- **能力随调用携带，不固定在部署上**：tools/skills/model/instructions 每次 invocation 一起走——一个 agent 实例可服务多个角色，不用每个角色各部署一个。→ 判据：**"角色"是调用参数不是部署单元**——多角色共享一份部署，省的是部署面（与 §成本四层工作切分同源）。
- 与 §记忆写入时序的分工：那条管"什么时候写"（响应后异步+便宜模型）；本条管"**写给谁、谁有权读**"（作用域）。
- 反模式：按 agent 实例分记忆（客户跨 agent 就失忆）；每个角色部署一个 agent（重复部署面）；记忆不过 session（历史活不过单次执行）。
- **提升层**：工作流（多 agent 记忆作用域）。


## durable execution：父休眠子继续、崩溃不级联（来源：n8n 官方 blog.n8n.io/long-running-agents-beyond-prompt-engineering 2026-09-23 实拉；与 ctx §交接文档四要素分工——那条管"上下文怎么交接"，本条管"执行怎么耐久"）
原文：Sub-agents get this same durability on their own terms. Each child has its own state, schedules, durable fibers, and lifecycle, and stores its own data colocated under the parent. The property that matters for durability is that the parent doesn't have to stay active while the child works. It can start the work, hibernate, and be woken when the child's schedule or recovery check fires. A crash doesn't take down the whole family at once; each identity...

- **耐久的关键性质：父不必保持活跃**：父发起子任务后可休眠，子按自己的 schedule/recovery check 独立跑，完成后唤醒父。→ 判据：**"父要一直在线等子"是脆弱设计**——长时子任务让父休眠、靠子完成/恢复事件唤醒。
- **每个子 agent 独立生命周期与持久状态**：state/schedules/durable fibers 各自持有，数据 colocated under parent。→ 判据：**状态与调度是子级资源，不挂在父进程里**——父重启不丢子的状态。
- **崩溃隔离：一个倒下不连带全家**：每个 identity 独立恢复。→ 判据：**故障域=单个子 agent**——设计时问"这个子挂了，其他人和父怎么办"，答案不该是"一起挂"。
- 与 §上下文作为演化工件的分工：那条管"内容怎么演化"（Generator/Reflector/Curator）；本条管"**执行过程怎么活下来**"（耐久性）。
- 反模式：父进程全程盯着子跑；子状态存在父进程里（父一挂全没）；单个子崩溃拖垮全家；长时任务无恢复检查点。
- **提升层**：工作流（长时 agent 耐久性）。


## 输出校验参数化：最终答案校验器 + 每步前后状态日志（来源：smolagents DeepWiki 配置表 2026-08-29 + Dify 官方 enterprise-docs Agent Strategy Plugin 2026-07-15 实拉；与 wb-execute-discipline §步骤间质检-回退分工——那条管"每步之间过质检函数"，本条管"最终答案专用校验参数 + 每步前后成对记状态"）
原文（smolagents）：Quality assurance: final_answer_checks=[validator_func]；Per-step type callbacks: step_callbacks={ActionStep: [cb1], PlanningStep: [cb2]}。原文（Dify）：Complex tasks usually take multiple steps, and you need to track each step's result to analyze decisions and refine your strategy. The SDK's create_log_message and finish_log_message let you record state before and after each call, which speeds up problem diagnosis.

- **最终答案校验器是框架一等参数，不是流程外约定**：`final_answer_checks=[validator_func]`——把"最后这坨输出对不对"做成可配置钩子，agent 完成时自动过校验。→ 判据：**"收尾校验"要有独立于每步质检的专用钩子**——每步质检防"走偏"，final check 防"走完了但答案是错的"。
- **每步前后状态成对记录**：调用前 create_log_message（起始状态）、调用后 finish_log_message（完成状态）——诊断"哪一步决策错了"靠前后对照，不是事后猜。→ 判据：**复杂多步任务每步留"前状态+后状态"**，与 §留痕只存元数据 分工：那条管"存什么字段"，本条管"**前后成对的形态**"。
- **按步类型注册回调**：ActionStep 和 PlanningStep 各挂各的回调，动作问题与规划问题分开观察。→ 判据：**回调按步类型分挂**——混在一个回调里，动作噪声淹没规划问题。
- 与 §可自检追问的分工：那条管"给用户的答案后附追问"（人侧）；本条管"**agent 输出的机器侧校验**"（自动化）。
- 反模式：只做每步质检不做最终答案校验（错答案走完流程才被发现）；日志只记结果不记调用前状态（决策错了无从对照）；所有步类型共用一个回调。
- **提升层**：工具（输出校验与可诊断性参数）。


## harness 全能力插件化：循环/调度/存储/UI 也是插件（来源：DeepSeek Harness 官方 deepseek.com/harness/en 2026-09-23 实拉；与 §技能模块化分工——那条管"技能层可组合"，本条把 harness 级能力纳入插件面）
原文：Every capability is a plugin that can be swapped or recomposed: models, tools, skills, sessions, sandboxes, storage, loops, scheduling, and the UI.；Plugins provide every agent capability, including models, tools, skills, sessions, sandboxes, storage, loops...

- **插件化的范围不止工具与技能**：模型/工具/技能/会话/沙箱/存储/**循环（agent loop）**/**调度**/UI 全部可替换重组——连"agent 怎么跑循环"都是可换的。→ 判据：**"可组合"要覆盖执行机制本身**，不只是功能模块——想换循环策略/调度器/存储后端时，不该动核心。
- **插件三件套契约**：defineTool{name + description + parameters schema} + output.schema + render——工具声明与渲染分离，输出结构可程序消费。→ 判据：**插件的输入（parameters schema）与输出（output.schema）都结构化**，机器才能编排（与 §工具返回字段裁剪同源）。
- **社区插件的分发形态**：GitHub topic（如 `dsh-plugin`）即插件市场，自然语言装/卸。→ 判据：**插件发现走主题标签 + 声明式安装**，不靠手工拷贝目录。
- 与 §第三方技能选型三判据的分工：那条管"装之前怎么筛"（安装量/信誉/热度）；本条管"**harness 能力边界在哪、插件长什么样**"（形态）。
- 反模式：只有工具能换、循环/调度写死；工具输出结构不声明（模型只能猜）；插件市场靠手工搬运。
- **提升层**：工具（可组合架构理念）。


## 长输入编排：文档置顶、query 置底（来源：Anthropic 官方 prompting best-practices Long context tips，platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices 2026-09-23 实拉；与 §上下文注入顺序分工——那条管"U 型注意力关键放首尾"（排位原理），本条管"大输入的具体摆法"（长数据置顶+query 置底））
原文：For working with large documents or data-rich inputs (>20k tokens), structure your prompt carefully: Place long data near the top of the prompt, above the query, instructions, and examples. This improves performance across all models. Queries at the end can improve response quality.

- **超 20k tokens 时：长数据放顶部、query 放底部**：文档/长输入放最前（在 query、instructions、examples 之上），查询句放最后——官方称全模型性能提升、末尾 query 改善响应质量。→ 判据：**大输入的组装顺序 = 长数据(顶) → 指令/示例(中) → query(底)**，不是按"先问题后材料"的自然顺序。
- **与检索排序的分工**：检索排序管"多块之间谁先谁后"（相关度）；本条管"**大文档整体 vs 指令 vs 查询的三大块位置**"——层次不同，都做。
- **与缓存布局的兼容**：长数据置顶与"静态前置动态后置"不冲突——文档是静态可缓存部分，query 是每轮动态部分，两者恰好各占一端。
- 反模式：把 query 放最前、文档堆后面（模型读到 query 时还没看到材料，且长材料在中段被注意力弱区吃掉）；指令夹在长文档中间。
- **提升层**：提示工程 / 工作流（长输入编排）。


## 规则文件 200 行上限 + 按路径作用域拆分（来源：Claude Code Advanced Patterns 官方 PDF《Claude Code Advanced Patterns: Subagents, MCP, and Scaling to Real Codebases》2026-09-23 实拉；与 wb-doc-writing §膨胀是症状分工——那条管"术语表删到 lean 再拆"（内容面），本条管"指令/规则文件的规模上限与按路径作用域"（治理面））
原文：Keep files < 200 lines. Longer files consume more context and can negatively affect instruction adherence.；Organize instructions into multiple files using the .claude/rules/ directory. Rules can also be scoped to specific file paths.

- **指令文件 <200 行是硬上限**：超过 200 行的文件既耗更多上下文，又**降低指令遵从**（越长遵从越差）——不是"内容多所以长"，是"长度本身伤害遵从"。→ 判据：**规则文件超过 200 行先拆，不靠"内容都重要"辩护**。
- **按路径作用域组织多文件规则**：用 .claude/rules/ 目录把指令拆进多个文件，并**按文件路径作用域**（某规则只对某目录/某类文件生效）——拆 + 作用域，不是只拆不加约束。→ 判据：**规则文件的组织单位是"路径+场景"**，不是"主题清单堆一起"。
- 与 §技能三级加载的分工：那条管"技能文件元数据/正文/资源分层"；本条管"**规则文件的规模与作用域**"——技能文件是"怎么加载"，规则文件是"多大、管哪片"。
- 反模式：CLAUDE.md/规则文件越写越长（遵从度悄悄下降）；把所有规则堆一个文件"图省事"；拆分后没有路径作用域（拆了还是每轮全量读）。
- **提升层**：可复用 Skill（指令文件治理）。


## 实现后独立评审子代理：不带实现上下文（来源：Claude 官方博客 claude.com/blog/subagents-in-claude-code 2026-09-23 实拉；与 wb-execute-discipline §步骤间质检-回退分工——那条管"每步之间过质检函数"（过程面），本条管"复杂实现完成后用无实现上下文的评审者"（收尾面））
原文：Independent review. After implementing something complex, verification from a subagent that hasn't been influenced by the implementation journey catches what familiarity obscures. The review subagent evaluates the code without knowing what tradeoffs were considered, what approaches were rejected, or what assumptions were made.

- **评审者必须与实现者信息隔离**：评审子代理**不知道**考虑过哪些 tradeoff、拒绝了哪些方案、作了哪些假设——不带实现旅程的旁观视角，专抓熟悉性盲区。→ 判据：**评审前问"这个评审者知道实现过程吗"**——知道得越多，评审越接近自查。
- **复杂实现完成后必做独立评审**：实现越复杂，实现者越被自己的路径锚定——独立评审不是可选的质量提升，是收尾步骤。→ 判据：**"实现者自评通过"不替代独立评审**——自评带熟悉性偏差。
- 与 §输出校验参数化 的分工：那条管"最终答案机器校验器"（规则/断言）；本条管"**人类视角的独立评审者**"（信息隔离）。
- 反模式：让实现者自己评审自己的代码（锚定效应）；评审子代理带着实现的完整上下文（等于没隔离）；小改动也全套独立评审（成本不匹配）。
- **提升层**：工作流（实现后独立评审）。


## 代码执行 import 白名单：默认最小集 + 显式声明（来源：HF smolagents 官方 hf.co/blog/smolagents + noqta.tn 2026-09-23 实拉；与 §脚本输出隔离分工——那条管"代码不进上下文只回输出"（上下文面），本条管"生成代码能 import 什么"（执行面））
原文：By default the interpreter blocks all imports except a small allowlist (math, statistics, datetime). Anything your tools rely on must be declared explicitly — this is what keeps generated code safe. (additional_authorized_imports)

- **默认拦截全部 import，只留最小白名单**：解释器默认只允许 math/statistics/datetime——生成代码想用别的库必须显式声明。→ 判据：**代码执行环境的依赖面是"默认禁 + 显式开"**，不是"默认全开再拦"。
- **工具依赖的包显式声明（additional_authorized_imports）**：agent 写代码调用工具所需的库时，把包名列进白名单——安全与能力之间是显式授权关系。→ 判据：**"代码能 import 什么"是配置不是约定**——靠 prompt 叮嘱"别乱 import"不可靠，白名单是执行层强制。
- 与 §工具面安全（WB ctx 侧）的分工：那条管"工具描述注入/同名拦截"（工具面）；本条管"**代码 agent 生成的代码本身的 import 面**"（代码执行面）。
- 反模式：代码执行环境全开 import（生成代码可以偷跑任意库）；靠提示词约束代码行为（执行层没拦，约束是纸的）；工具依赖不声明（运行时才发现缺库）。
- **提升层**：工具（代码执行安全）。


## 记忆摄取打分门控 + NO_INGEST 显式拒绝（来源：LangFlow 官方 docs.langflow.org/next/memory-bases 2026-09-23 实拉；与 ctx §记忆提取四策略分工——那条管"按类型提取+校验"，本条管"摄取前打分名单与显式拒绝协议"）
原文：Durable preferences (tools, formats, constraints) / Active projects and milestones (goals, deadlines, multi-step work)；The batch has zero value if it consists entirely of: Transactional tech noise (stack traces, syntax-only debugging) / Conversational filler ("thanks", "got it") / Stale re-statements of facts already established；If the total score is 0, respond with exactly: NO_INGEST

- **摄取前打分：正面两类 + 负面三类**：值得长期存的只有**持久偏好**（工具/格式/约束）与**进行中项目**（目标/截止/多步工作）；**事务性技术噪声**（堆栈、纯语法调试）、**对话填充**、**已有事实的陈旧重述**一律零值。→ 判据：**"要不要存"不是感觉，是打分**——候选片段先过名单，三类噪声直接判死。
- **总分 0 显式返回 NO_INGEST**：拒绝入库要有显式信号，不是静默跳过——可审计"这条为什么没进记忆"。→ 判据：**零值摄取与静默丢弃的区别，是留不留拒绝痕迹**。
- **陈旧重述单独列零值类**：已有事实再被重复说一遍不是新记忆——防长期记忆被同义反复灌水。→ 判据：**"重复入库"与"新信息入库"要分开判**，后者才值得打正分。
- 与 §记忆 token 分层分工：那条管"常驻/可搜/按需三层的预算"；本条管"**进这些层之前，内容先过打分门**"。
- 反模式：对话里什么都往长期记忆塞（噪声灌水）；拒绝入库时静默（审计时说不清）；把陈旧重述当新记忆存（长期记忆全是重复）。
- **提升层**：工作流（记忆摄取门控）。


## 远端 MCP 多用户隔离透传：external-user-id（来源：Pipedream 官方 pipedream.com remote MCP 2026-09-23 实拉；与 ctx §per-tool 最小权限分工——那条管"单个工具的权限面"，本条管"远端 MCP 出口按用户隔离"）
原文：await client.connect({ url: "https://remote.mcp.pipedream.net", headers: { "x-pd-external-user-id": "sarah@acme.com" } })；Your agent picks the tool — auth is already handled

- **一个远端 MCP endpoint 服务多用户，靠 external-user-id 透传身份**：agent 发起 callTool 时带上用户 ID，平台按用户隔离上下文与权限。→ 判据：**多用户共用一个 MCP endpoint 时，用户身份要在请求头显式透传**，不是靠会话偶然隔离。
- **auth 托管在平台侧**：连接已处理认证，agent 只选工具不碰凭据。→ 判据：**接第三方 API 时把 auth 托管给平台/网关**，agent 侧不持有凭据（与 §脚本输出隔离同源：凭据不进上下文）。
- 个人用法：自建 agent 通过一个 remote MCP 接入大量 API，auth 免管、用户级隔离免实现。
- 反模式：多用户共用一个 MCP 端点而不透传用户 ID（上下文/权限互相串）；agent 侧自己存各平台凭据（暴露面）；每个用户各部署一个 MCP server（重复面）。
- **提升层**：工具（远端 MCP 接入形态）。


## Skill 编排的字段映射是关键步：先声明 schema，再显式对接（来源：腾讯云《用 AI Skills 搭可复现最佳实践：从 0 到发布》cloud.tencent.cn/developer/article/2728515 2026-08-19 实拉；与 harness §插件三件套分工——那条管"插件自己声明输入输出结构"，本条管"两个 Skill 之间怎么对接"）
原文：编排：把 Skill 串进你的 Agent 工作流（触发条件、调用顺序）；字段映射：明确 Skill 的输入/输出字段怎么接（最关键，详见第四节）；导出：结果落盘或回传；人工复核：留出人工确认环节，别全信自动输出。这 7 步里，3/4/5 最关键。

- **多 Skill 编排的 7 步里，字段映射单独点名最易错**：装 → 编排（触发条件/调用顺序）→ **字段映射（输入/输出字段怎么接）** → 导出 → 复核；3/4/5 最关键。→ 判据：**接两个 Skill 时先写"上游输出字段 → 下游输入字段"的映射表**，不是直接塞整份输出。
- **先声明 schema，再显式对接**：每个 Skill 的输入输出结构先声明（插件三件套），对接时按字段名映射、做类型匹配检查。→ 判据：**"能跑通"不等于"字段接对了"**——字段映射是编排里最便宜、最隐蔽的错误源。
- **人工复核留环节**：结果落盘/回传前留人工确认，不全信自动输出（与 §独立评审分工：那条管复杂实现，本条管 Skill 链式输出）。
- 反模式：两个 Skill 串接时把上游整份输出塞给下游（字段错位靠模型猜）；不做映射表（改一个 Skill 就断链）；自动输出直接外发无复核。
- **提升层**：工作流 / 可复用 Skill（多 Skill 集成）。


## Agent 成本熔断 + 一键回滚链（来源：数数科技《大模型 Agent 平台落地：从 POC 到生产》2026-07-30 实拉；与 §成本可观测性分工——那条管"三通道分开看"（观测），本条管"预算上限+自动熔断"（拦截）；与 §质检-回退分工——那条管"步骤间重试"，本条管"整系统回滚到无模型链"）
原文：设置任务级、用户级的 Token 上限和自动熔断策略，避免异常调用导致计费失控；预设人工介入触发器和一键回滚方案，当模型准确率低于阈值或出现严重幻觉时，可及时退回至规则引擎或人工处理。

- **Token 上限要分任务级 + 用户级两层，且自动熔断**：预算超限不是告警等处理，是自动拦截——防一次异常调用把整月预算烧掉。→ 判据：**上限要落在执行路径上（超了停），不是落在监控面板上（超了看）**。
- **人工介入触发器 + 一键回滚是预设方案**：模型准确率低于阈值 / 严重幻觉时，一键退回**规则引擎或人工**——降级目标不是"换个模型"，是"回到没有模型的确定性链路"。→ 判据：**写降级方案先问"回滚到哪"**——规则引擎/人工是可落地的回滚目标，换模型只是变体。
- 与 §过升级治理的分工：那条管"送人太频繁怎么调阈值"；本条管"**触发条件满足后怎么回滚**"——一个管路由边界，一个管降级动作。
- 反模式：只有监控没有熔断（烧完才知道）；降级方案写"交给模型再试一次"（不是回滚是死循环）；回滚无预设目标（临时想退哪）。
- **提升层**：工作流（成本熔断与降级回滚）。


## 动作敏感记忆五要素：记忆记的不是事实，是行为条件（来源：OpenClaw 官方 docs.openclaw.ai/concepts/memory 2026-09-23 实拉；与 ctx §记忆提取四策略分工——那条管"提取什么+校验"，本条管"存下来的内容必须回答哪五问"）
原文：A useful action-sensitive memory makes clear: what changes future behavior / when or under what condition it applies / when it expires, or what unlocks action / what the agent should avoid doing / who is the source or owner, if that affects trust or authority.

- **记忆内容要能回答五问**：**改变什么未来行为** / **何时或何条件生效** / **何时过期或什么解锁动作** / **该避免什么动作** / **来源或所有者是谁（影响信任与权限）**——记不下五问的记忆是"事实堆"，不是"行为指导"。→ 判据：**写记忆前先问"这条会改变我下次的哪个行为"**；答不出的不进长期记忆。
- **过期与解锁是记忆的显式字段**：记忆要写"何时失效"或"什么条件满足后解锁动作"——不写过期条件，记忆会在不该生效时永远生效。→ 判据：**带条件的记忆必须带过期/解锁条件**，与 §记忆读写按需触发（衰减）分工：衰减管"读不到"，过期管"不该生效"。
- **来源权属影响执行**：记忆标注来源/所有者——来自谁影响信任与授权级别。→ 判据：**记忆不是无主信息**，权限敏感的记忆必须带所有者。
- 反模式：长期记忆记"世界是圆的"式无行为含义的事实；带条件规则不写过期；记忆不标来源导致越权执行。
- **提升层**：工作流（记忆内容规格）。


## 子代理 prompt 完整自足：只有 prompt+CLAUDE.md，不许占位符（来源：GitHub Consortium-team/project-creator CAPABILITY.md 2026-04-26 实拉；与 r151-A §独立评审分工——那条管"评审者不带实现上下文"（信息隔离面），本条管"隔离的后果：prompt 必须自足"（书写面））
原文：A subagent gets ONLY its prompt plus CLAUDE.md — no conversation history, no parent skills, no accumulated context. This isolation is both the strength and the constraint. Because subagents have no conversation context, every value they need must be in the prompt. Never pass placeholder values like [PATH_TO_FILE].

- **子代理的隔离是双刃：没有历史 = prompt 必须完整自足**：子代理拿不到对话历史/父技能/累积上下文——它需要的一切值都必须写进 prompt。→ 判据：**写子代理任务时逐项检查"它需要的每个值是不是都在 prompt 里"**——有依赖对话上下文的，要么写进去，要么不拆。
- **禁止占位符**：`[PATH_TO_FILE]` 这类占位符对没有上下文的子代理是空值——不是提醒，是缺失。→ 判据：**占位符=漏传参数**；子代理任务里不允许出现未解析的方括号占位。
- 与 §独立评审的分工：那条保证"评审者不知道实现细节"；本条保证"**子代理知道它该知道的一切**"——隔离的两面。
- 反模式：给子代理传 `[文件路径]` 占位符期望它自己找；子代理任务依赖父上下文里的信息没写全；拆子任务却不提供它需要的完整输入。
- **提升层**：可复用 Skill / 工作流（子代理任务书写法）。


## 子代理输出原样透传：父默认会转述，要原文须显式指令（来源：growthengineer.ai Claude Agent SDK Subagents 2026-05-04 实拉；与 §同一份结果两个消费方分工——那条管"模型版/程序版双视图"，本条管"子代理产出交付用户时防父转述失真"）
原文：If you need verbatim subagent output to reach the end user without parent paraphrasing, add an explicit instruction in the main query() system prompt: "When you receive Agent tool results, pass them through unchanged."

- **父代理把子代理结果当工具结果处理，默认会压缩/转述**：子代理返回的原文经过父，父会按自己的输出习惯改写——需要原文直达到用户时，必须显式声明。→ 判据：**"子代理原文要直达用户"是例外不是默认**，默认父转述；需要原文就在主 prompt 加"pass them through unchanged"。
- **原样透传是一条显式指令，不是靠"父别多嘴"的叮嘱**：写进主 query() system prompt 才稳定生效。→ 判据：**透传要求要进系统指令层**，与 §可自检追问分工：那条管"父对用户的追问"，本条管"子产出的保真交付"。
- 反模式：需要子代理原文却任由父转述（细节失真）；期望父自动透传不写指令（行为不稳定）；把转述当"优化"（丢的是子代理的精确输出）。
- **提升层**：工作流（多级输出交付）。


## 插件安装 10 项安全评测清单（来源：DeepSeek Harness 官方插件评测指南 agentpedia.codes 2026-08-14 实拉；与 ctx §per-tool 最小权限分工——那条管"工具权限面"，本条管"装插件前的完整安全评测协议"）
原文：Pin a package version or commit / Run on a disposable host and repository / Use synthetic secrets and data / Start with Minimal mode / Deny outbound network access by default / Review every plugin source before installation / Add external approval for mutations / Capture and inspect trajectories / Compare modes with a fixed task set / Maintain a rollback path and delete preview data after evaluation.

- **装任何插件前过 10 项勾选清单**：① 钉版本/commit（复现锚点）② 一次性主机与仓库（隔离实验）③ 合成密钥与数据（不泄真凭据）④ 最小模式起步（能力最小面）⑤ **默认拒绝出网**（网络最小面）⑥ 逐源审代码（不只看描述）⑦ 变更需外部审批（变更=权限动作）⑧ 捕获并检查轨迹（可审计）⑨ 固定任务集对比模式（同基线比较）⑩ 保留回滚路径并删预览数据（评测后可退）。→ 判据：**"装插件"按"上权限"的流程审**——每装一个都是爆炸半径+1（与 ctx 工具面安全同源），10 项里"默认拒绝出网/合成密钥/外部审批变更/回滚路径"是执行硬项。
- **hot-path 纪律**：高级插件只经文档化扩展缝注册、不改 agent-loop 骨架（零可测开销）。→ 判据：**插件不动核心骨架，只走扩展缝**（与 §harness 全插件化分工：那条管"插件长什么样"，本条管"装之前怎么验、装之后怎么保持骨架干净"）。
- 反模式：装了再看代码（评测在装之后=已生效）；实验用真凭据真数据（泄露面）；插件能自由出网（数据外泄通道）；评测完不删预览数据不保留回滚路径。
- **提升层**：工具 / 工作流（插件安全评测协议）。



## 汇报是产品不是流水账：给决策所需的最小充分面，状态卡只发一次（来源：Smashing Magazine 2026-05-13 agentic update 公式 + InstitutePM 2026-06-01 动态清单 + Zylos 2026-07-01 post-once-update-in-place + CSDN 2026-09-21 agent UI 七模式，2026-09-24 豆包 r159-A 实拉取证，同轮 WB 审计独点属实后落地）
- **★一条状态更新 = 动作词 + 具体对象 + 约束边界**：不要写"正在检查可用性"，要写"正在查您日历 3 月 14 日下午 2 到 4 点的空闲，且遵守团队 45 分钟会议的规则"。判据：**用户判断要不要打断你，靠的是"你在动哪个对象、受什么约束"**，动作词本身不提供这个信息。
- **★进度用"可折叠时间线 + 每一步的置信信号"，不是一串日志**：每一步都带一个把握程度，高把握自动继续，低把握主动交给人。判据：**把所有步骤平铺成同等重要的列表，等于让用户自己去猜哪一步有风险**。
- **★同一件事只发一张卡，状态变化原地更新**：任务开始发一张状态卡，之后改动这张卡，真正完成时才发一条新通知。判据：**状态刷屏会淹没真正的完成通知**——"更新"和"完成"必须视觉上不同。
- **★请求批准时，你的职责是给最清晰的情况说明，不是推销某个结论**：说明里要有对象、改动前后差异、所需权限、以及**能不能撤销**；执行之前**再验一次对象与权限**。判据：**把批准画面写成"建议点同意"，就把决策所需的差异信息藏起来了**；批准人要能一眼看出"改的是不是我以为的那个东西"。
-  与 §进度流与诊断流分开（若已存在）分工：那条管**汇报内容的分渠**；本条管**呈现格式与节奏**。



## 推理模型成本三纪律：thinking 也计费 / caching 静默失败 / router 按盈亏平衡（来源：Anthropic 官方 extended-thinking + octomind 2026-09-18 + theneuralbase/channel.tel/syncsoft 实拉，2026-09-24）

- **Thinking 也是计费面，不是免费内部琢磨**：开 extended thinking 后 thinking tokens 按 output 计费（即使不返回给用户）；上一轮 thinking block 进下一轮上下文按 input 计费，多轮 agent 里会滚雪球。Claude 4.6+ 手动 budget_tokens 已 deprecated，用 adaptive（模型自己决定 thinking 多久）。判据：多轮 agent 记账时 thinking 别漏算。
- **Prompt caching 失败是静默的**：cache miss 不报错不警告，响应一模一样——大多数团队从没拿到缓存折扣不是功能没开，是 prefix 结构不对。结构纪律=稳定 system/工具定义在前、动态用户输入在后；Anthropic 写缓存 1.25x(5min)/2x(1h)，hit rate 不够时写缓存反而亏钱；必须主动测 hit rate，别等账单。
- **Reasoning router 按盈亏平衡选，不按越难越好**：reasoning 比 standard 贵 10-50 倍——路由阈值=错误代价×概率 是否超过 reasoning 溢价；状态查询/简单 lookup/聊天 UX（用户>3s 就走）用 reasoning 纯浪费；reasoning 超 latency budget 自动回退 fast model，不让用户干等；纯关键词路由会漂移，监控被路由到 reasoning 的请求真受益了吗，季度重训。
- **提升层**：输出 / 成本工程。


## Qoder 净新（2026-09-27 · 全量消化）
- **按实测费用记账，不按 token 数**（实测：编排式双模型 token +70%、交互轮数 ~3x、费用反降 36%）——"花 token ≠ 花钱"，token 预算若以 token 数为唯一口径会系统性误判；跨调用**只传定向简报与部分结果、不传完整对话日志**是拿到缓存折扣（读缓存约 1/10 价）的前置条件，压缩的成本收益要按费用口径算。

## 工具定义的上下文预算：可见工具 30-50 起衰减；defer 必须留非延迟锚点（来源：Anthropic 官方 MCP / advanced tool use 数字与 Claude 开发者文档，经 toolrouter.com《Too Many MCP Tools Make the Assistant Worse》+ startdebugging.net 2026-05 + mcpplaygroundonline 三处交叉复述，2026-09-27 r206-A 独立实拉；与 §按需装载工具/能力 互补——那条管「要不要按需装载」（机制面），本条管「装多少算超、超了怎么切」（量化面））
- **开场即烧的税**：五 server 58 工具约 55,000 tokens 在你说第一句话前就付掉；换 tool search 后降到约 8.7K（-85%）。判据：**工具清单不是资产清单，是每轮都要付的租金；连了不用 = 白付。**
- **衰减阈值 30-50**：可见工具超过 30-50 个，选工具准确率开始掉——同任务实测 Opus 4 从 49% 到 74%、Opus 4.5 从 79.5% 到 88.1%（减少可见工具不是省钱妥协，是同时更准）。
- **不能全 defer**：搜索工具自身 + 至少一个工具必须保持非延迟，否则 API 直接 400（All tools have defer_loading set）。判据：**留 2-3 个高频工具常驻，长尾全部延迟。**
- **alwaysLoad 只给小面高频 server**：大 server 恰恰是最该延迟的那个——「每轮都用」是唯一豁免理由，不是「怕搜不到」。
- **输出侧同样在预算内**：MCP 工具输出 >10,000 tokens 告警、25,000 封顶；返回「最小有用结果 + has_more」永远优于「最全结果」。判据：**一次无界查询吃掉的量，可以超过你辛苦省下的全部工具定义。**


## 提醒/追问型输出要写死次数上限 + 负面清单（来源：anthropics discernment-nudge 2026-09-28 r313-Q-A 实拉 + r279-C 复核；与 wb-skill-authoring §提醒类技能触发上限 并条）
- **判据**：凡"每轮补一句建议/核查提示"型输出（去 AI 味提醒、防跑偏提示、落地提醒）**写死一个次数上限**（如每会话最多一次），并把"什么时候不提醒"作为同等篇幅的独立章节——没有负面清单的提醒会随对话变长退化为噪音，持续降信任且不计入 token 预算，无法被现有预算机制拦截。
- 提升层：输出。触发词：提醒上限、追问噪音、负面清单、once per conversation。


## 治理档位要成对出现，且「续活」必须区分交互写与非交互写；压缩要有损失准入门（来源：docs.openclaw.ai`/gateway/config-agents/sessions` 与 `/reference/memory-config` 2026-09-28 r283-C 独立 curl 实拉逐句核验）
- **实证**：① 会话保留告一组档位——`pruneAfter 30d` / `archiveDashboardAfter 7d` / `maxEntries 5000` / `maxDiskBytes 10gb` / `highWaterBytes = 80% of maxDiskBytes` / `coldStorage.afterDays 30`，且 "`reset` … `none` disables automatic reset and is the default"、`daily` 按 `atHour`、`idle` 按 `idleMinutes`，"When both configured, **whichever expires first wins**"。② **续活判据原文**："Daily reset freshness uses the session row's **`sessionStartedAt`**; idle reset freshness uses **`lastInteractionAt`**. Background/system-event writes such as **heartbeat, cron wakeups, exec notifications, and gateway bookkeeping can update `updatedAt`, but they do not keep daily/idle sessions fresh**."③ **压缩的损失门**：`phases.deep.maxPriorEntryLossFraction` 默认 `0.25`，原文释义 "**Reject** consolidation or append compaction that removes more than this fraction of prior entries"；同组还有 `maxPromotedSnippetTokens 160`。
- **判据**：① **清理策略不能只有一种执行力**——凡是会删东西的自动化，都要提供"只报不删"与"到线才删"两档，否则无法先观察再下手。② **自动任务会把自己永久保活**：心跳/定时/后台记账虽然更新了时间戳，但按官方口径**不算续活**——判定活跃度时必须区分"用户交互写"与"系统非交互写"，否则清理规则永远等不到该清理的对象。③ **压缩必须有事前损失门**：不是压完再测召回率，而是**先算出会丢掉的比例，超限直接 reject 本次压缩**（与 r203 已落的"压缩反证召回率"互补：一个是事前门、一个是事后测）。
- 提升层：工作流。触发词：只报不删、到线才删、highWaterBytes、pruneAfter、心跳不算续活、lastInteractionAt、压缩损失门、0.25 reject、压缩 reject。


## 成本账按「时长 × 内存档位 × 段数」归因，并显式列出豁免项与是否结转（来源：pipedream.com/docs/pricing.md 2026-09-28 r283-C 独立 curl 实拉全文核验；续 mts 1.51.0「按实测费用记账不按 token」）
- **实证**：原文 "Pipedream charges **one credit per 30 seconds of compute time at 256MB of memory (the default) per workflow segment**"；"**Unlike some other platforms, Pipedream does not charge for usage based on the number of steps**"；"Credits are not charged for workflows during **development or testing**"、"If an active workflow isn't executed in a billing period **no credit usage is incurred**"；内存 "increase credit usage in **intervals of 256MB**"，官方对照表：256MB 下线性 1 秒＝1 credit、15 秒＝1、35 秒＝2、延迟前后各 15 秒＝**2**、分支三段＝**3**；换成 **1GB 同样的流程＝4 / 4 / 8 / 8 / 24** credits。**另有一条反向豁免**：事件源触发时 "the **source execution is included for free**"（限 public registry 源，私有源照算）。
- **判据**：mts 1.51.0 说"按实测费用记账"，但没给**费用的构成式**。本条给出三因子（**时长 × 内存档位 × 段数**）与两类豁免（开发测试执行、周期内未运行）和一条反向免费项。**关键推论**：分支与延迟都按段叠加计费 → 同样总耗时的流程，**切几段、走几条分支直接决定账单**，与栈内的"少调几次"不是一回事；而"每隔多久轮询一次"这种空跑，只要没有实际调用就不计费。
- **落地动作**：给 agent 或脚本估成本时，估的是 `段数 × ceil(时长/单位) × 档位倍数`，不是调用次数；同时把"开发/测试运行"与"源触发"这类免费项从账单里显式剔除，避免为不存在的开销做优化。
- 提升层：工作流。触发词：credits、30 秒一段、256MB 一档、按段计费、不按步数、开发测试不计费、源执行免费、结转、成本构成式。


## 激活决策要后置一次：检索命中 ≠ 真的需要它（来源：arXiv 2609.26863 SkillApt，2026-09-29 经 Qoder r321-Q-C 实拉取证；**WB 未独立复核，按引文落地并标注待复核**）
- 后置激活＝技能被检索到之后、进入上下文之前再判一次是否真要用：实测准确率 0.838 与 BM25 Top-1 **持平**，但**激活率 100%→31.5%、token 省 74.3%**。
- 与 SA 3.39.0（清单预算＝上下文 1%、削 description）和 §工具定义预算（1.49.0）**不同层**：那两条削"目录/描述"占位，本条削"正文激活"占位（正文才是大头）。
- 与 SA §技能激活位驱逐（ADK `max_active_skills` 上限 + LRU）分工：那条管已激活集合的驱逐，本条管进入集合前的准入。



## 分页契约三要素：整名 + 游标 + 按工具结果预算切页，绝不返回半个文件名（来源：docs.openclaw.ai《What gets sandboxed》2026-09-29 r288-A 独立 curl 实拉原文核验）
- 原文：目录发现返回 "whole, JSON-quoted names and a filename cursor when another page is available… Each page fits the selected model's tool-result budget; **no partial filename is returned**."
- 判据：① **截断必须落在条目边界上，不能落在条目内部**——返回半个文件名会被下游当完整名拼路径，是静默错路（比报错贵）；② 有续页必须回游标（`after`），让调用方用同参数 + 游标继续，而不是让它猜下一页；③ 页大小按**当前模型的工具结果预算**自适应，不是写死条数。
- 与 §工具定义上下文预算（1.49.0）分工：那条算工具**定义**占多少，本条管工具**结果**切几页、每页多大。
- 提升层：工具。触发词：分页、游标、after、整名、半个文件名、工具结果预算、按预算切页。


## r308A 视觉 token 预算管理（来源：theneuralbase budget-management 2026-04-23 + ai-tldr 2026-06-12 + token0 + dev.to Gemini 经济学 2026-08-06 实拉）
- **视觉 token 是独立预算维度**：图片成本由（1）分辨率（2）detail setting（3）格式（4）感兴趣区域决定——**加倍分辨率可能 4-8x 成本，不能当文本 token 算**；按 token 估算图前先查该 provider 的 tiling 逻辑。
- **tile-optimized resize**：OpenAI 把图切 512x512 块，1280x720→4 tiles（765 tokens）；调整到最优 tile 边界→2 tiles（425 tokens）**省 44% 零质量损失**；关键词分类器提前分流可省 3-13x/图；Gemini 定制 768px 管线同理。
- **分辨率物理阈值**：patch 覆盖 28px 而需读字母 8px 高→细节被抹掉；小文本在低分辨率下消失——**省 token 有极限，缩到可读性阈值以下就是质量事故**。
- **自适应预算**：E-AdaPrune 用奇异值谱能量决定 token 预算（信息密集场景多 token、冗余激进压缩）；PromPrune 平衡局部显著性保持与全局覆盖。
- 判据：**图像按 tile 边界与目标字符大小缩放，不是按"看起来清晰"缩放——token 与可读性在此交汇；视觉 token 单独记账单独预算，混进文本预算会静默超支**。
- **提升层**：可复用 Skill（多模态成本治理）。 > 注：末两章（工具 schema 按需注入与缓存成本纪律 / Prompt 压缩技法与成本感知优化）原文已下沉至 references/knowledge-base.md，按标题检索。


## 上下文工程与缓存治理 2026：四动词分类法/三层内存与八层权威/prompt caching 最高杠杆/rolling buffer cache-aware/compaction 实证损失/上下文预算五分配/harness 工具结果治理/compaction 点名保留/lost-in-the-middle 机理与缓解/selective context injection（来源：zylos×2/agentic-ai.readthedocs×2/claude platform prompt-caching×2/niteagent+agentpatterns+openlegion/claude browser-use+release notes/arxiv 2606.25449+2607.25066+2605.08580+2606.05182/xenospectrum+preprints/deepagentsdk+langchain deepagents+anthropic harness/arxiv 2508.15709+2602.16837+tech-tech+0h-n0，r324B，与 §成本四层/§上下文预算管理 互补——那些条管"按需求省 token 的原则"，本条管"2026 上下文工程机制与实测数据"）
- **context engineering 四动词分类法**：Write（窗外持久化：scratchpad/notes 存活不占活 token）/Select（只拉相关切片：retrieval/动态工具选择）/Compress（摘要历史/缩工具输出/state-schema 摘要替代全文）/Isolate（多 agent 或多沙箱拆上下文）；定义=“策展与维护推理期间最优 token 集”，核心=“最小可能的高信号 token 集”；与 prompt engineering 分工：prompt 答“怎么措辞”，context 答“模型现在应看到什么”。判据：**长任务先按四动词规划上下文流，再写 prompt**。
- **三层内存层级 + 八层上下文权威**：Working memory（agent state/active goal/最近 N 轮/即时工具结果；LRU 默认+重要事实 pinned）/Session memory（1000-3000 tokens：compaction 摘要/关键决定/约束列表，会话恢复或压缩后注入）/Persistent memory（跨会话知识，按需检索只带小切片）；上下文优先级 8 层=provider policy→organization→product→workspace→domain runbooks→user task→active plan→loaded skills。判据：**注入前按 8 层排序，低层内容只在其冲突高层时才进入窗口**。
- **prompt caching 工程（生产最高杠杆）**：immutable prefix pattern=稳定前缀（System Prompt→Tool Definitions→Project Instructions）+增长尾；cache breakpoint 放“跨请求保持一致的最后一个块”；cache hit 需 byte-for-byte 前缀匹配；杀命中率五模式首位=system prompt 里时间戳（每秒变字节序→每调用 miss）；automatic vs explicit（最多 4 breakpoints）；TTL 5min/1h（extended）；Gemini CachedContent 最小 32768 tokens；cache hit rate=“生产 AI agent 最重要指标”（uncached vs cached 10× 价格差）；10K system prompt×100-turn 会话仍拿 10× 收益锚定 system block；pre-warm cache。判据：**稳定内容全放前缀+显式 breakpoint；动态内容（时间/会话状态）绝不进缓存段**。
- **rolling buffer cache-aware 与客户端镜像截断**：保留最近 N 张截图，旧 image blocks 批量换短占位符（“[Image omitted]”）保持前缀稳定——naive 一张张丢=每轮变前缀毁缓存；服务端 compaction 发生时客户端必须 truncate_to_last_compaction（丢 compaction marker 前消息）保持双端视图对齐。判据：**任何本地消息数组必须镜像服务端截断点，否则 rolling buffer 前缀漂移静默烧缓存**。
- **compaction 实证损失与对策**：平均 83% 用户约束在压缩后消失（含“未确认前别删”这类安全指令）；Reclaim=“有损记忆比空记忆更糟”（brittle memory：保留错误结论丢推导过程→自信重发过期值，空记忆反而 abstain——关键=保留 re-derivation basis）；Slipstream=同步压缩两成本（静默降准确率+阻塞延迟）；ARC 可寻址召回压缩 Needle-in-a-Haystack 99.40% vs 基线 88.12%；LANTERN=零 LLM 调用归档每轮+压缩后混合检索恢复（<25ms/轮）；compaction 收益依赖模型（BrowseComp：Sonnet 4.5 平 43%，Opus 4.6 84%）。判据：**压缩摘要必须保留可再推导依据而非只留结论；安全/格式硬约束压缩后必须重声明**。
- **上下文预算五分配**：C_sys（system prompt）/C_msg（消息历史）/C_tools（工具 schema）/C_aux（检索知识/记忆/技能）/C_reserve（输出 headroom）；实测参考=user profile 200-500 / RAG 4000-8000 / tool results 1000-4000 / history 4000-12000；A2C-RAG=intent 分类+多级自适应压缩+relevance 选择，prompt token 最高 -71%（多跳推理有准确率权衡）。判据：**预算按组件显式分配并留输出 headroom，不靠溢出触发**。
- **harness 级工具结果治理**：Tool Result Eviction=工具结果超 20000 tokens 自动 dump 文件系统+替换简洁文件引用（agent 需要时再读）；Deep Agents 四层 harness=Skills（按需渐进加载）/Memory（AGENTS.md 启动加载）/Summarization+offloading/Prompt caching；initializer agent+coding agent 跨窗口桥接（首跑设环境+每会话增量+留 artifacts）。判据：**大工具输出落地文件给引用，不在窗口里原样保留**。
- **compaction 必须点名保留什么**：Deep Agents 加 session intent+next steps 字段；Claude Code re-read 最近 5 文件；结构化 anchored iterative compaction（持久节模板）；provider-native summarization API 与 retrieval-augmented episodic memory 组合使用（无一主导）；compaction on demand vs threshold 选型；后台线程+prompt caching 组合（session memory compaction）。判据：**摘要模板固定字段（intent/下一步/约束），缺字段的压缩=丢信息**。
- **lost-in-the-middle 机理与缓解**：U 型回忆曲线是架构性（residual-aware cumulative attention rollout：有限深度 causal Transformer 诱导早期+晚期注意力集中）；扩大窗口未解决；缓解=Send less（有效上下文当窗口分数非填满目标；40 chunks 6 相关就送 6）/关键内容放边缘+文档后重申指令/Found-in-the-Middle dummy 文档推理时校准（RAG 精度 +15 点无训练）/important-chunks 检索机制（相关性高+更近中间→更关键）；不同模型偏置模式不同。判据：**指令/问题/约束放首尾两端并在文档后重申；中间只放支持性材料**。
- **selective context injection（just-in-time）**：外部 store 维护全历史（vector db/结构化消息 store），每步只按当前查询语义相似检索 K 条最相关先前消息=复杂长工作流最高质量模式；轻量标识符（file paths/stored queries/links）而非预载全部文档，运行时按需加载=从 pre-retrieval RAG 转向 just-in-time。判据：**全历史存窗外、按需语义召回；文档只留标识符不进窗口**。


## 推理模型与思考工程 2026：两问决策框架/thinking 成本数量级/knee 预算/effort 档位/思考与工具循环/模型路由阶梯/verifier 被游戏/JCG 编译 judge/跨轮思考成本/iso-compute 与 budget forcing（来源：chiraghasija.cc+datarekha+aiworkflowlab+theneuralbase+ai.blocksize.hr+acingai+arxiv 2604.10739+platform.claude.com adaptive-thinking/effort/whats-new-4.7+docs.cloud.google.com thinking+baeseokjae+aiwiki task budgets+platform.claude.com thinking-block+dreaming.press+agentnative+dev.to nathanbrooks+sangampandey+mindstudio+agentropic+arxiv 2604.15149+alphaxiv 2507.08794+syncsoft+greaterwrong+minimax MaxProof+kargichauhan+llm-as-a-verifier+nxcode gemini-3.5-flash+zylos inference-time，r326C，与 §成本四层 互补——那条管"成本由哪四层构成"，本条管"thinking 怎么配、路由怎么走、verifier 信不信"）
- **两问决策框架**：①任务有可验证或可明确评估的正确答吗 ②需要多个非显然推理步吗——两问都 yes 才值得 extended thinking（竞赛数学 30-60% 提升）；任一 no 就是在为边际收益付溢价；验证输出而非验证轨迹：能跑 checker/测试/schema 就验最终答案——reasoning 减少错误但不消除错误，自信的错误轨迹仍是错的。判据：**两问框架决定用不用思考；信任最终输出不信任思考轨迹**。
- **thinking 成本数量级**：reasoning tokens 按标准输出 token 价计费；一次请求可烧 6000-10000 tokens 而同样请求非思考只用 2000（100 请求=800K vs 200K=4×）；推理响应思考 token 常是最终答案 5-30×，实际单请求成本 10-40× 于同 prompt 非推理模型；监控 usage.input_tokens 与 thinking token 字段。判据：**算账按 thinking 数量级计，不是按输出计**。
- **knee 预算**：不要让模型无界思考——每任务类设显式预算，调到精度平台期（knee）即停；overthinking 实证：λ 成本系数越高最优预算越短（λ=0.5 停在 ~6K tokens 省 ~50% 算力只损 ~6%；λ=1.0 只 ~2K），indicator-based early stopping 可行；生产预算设 knee 而非 sweep 顶部（1→4 的差距是大部分收益）。判据：**思考预算按任务类设、扫到精度平台期即停**。
- **effort 档位取代硬预算**：Claude Opus 4.7 起删 extended thinking budget_tokens（设置即 400 error），adaptive thinking 唯一（effort low/medium/high/xhigh/max；coding/agentic 用 xhigh、智能敏感最低 high；Sonnet 5 默认 high）；Gemini 3 用 thinking_level（low/medium/high）+ dynamic 默认，thinking 是相对配额非严格 token 保证；GPT-5.4 effort none/low/medium/high/xhigh 五级；Gemini 3 建议移除 temperature 用 thinking_level 控确定性。判据：**2026 起用 effort/level 离散档位配 per-task 覆盖，别再用 token 预算硬编码**。
- **思考与工具循环交错**：Claude 支持工具调用间交错思考；o-series 每轮端到端推理；Gemini 2.5 思考循环内可工具调用+结构化输出；thinking block 文本是推理摘要不是原始 chain of thought（display 字段控制是否返回）；Claude task budgets（total/remaining）=agentic loop 总预算（thinking+tool calls+tool results+output）跨请求结转。判据：**选模型先确认思考与工具调用的交错方式；预算按整条 agentic loop 设**。
- **模型路由阶梯（cascade）**：省钱不靠换便宜模型，靠梯子——默认每调用走便宜模型，只有失败/重试/低置信输出才升级旗舰（OpenAI 兼容格式=一套 SDK 两个 base URL）；cascade=cheap 先跑→质量门槛（结构化输出校验/置信阈值/不确定性短语）不过→升级 frontier（FrugalGPT DistilBERT 打分、AutoMix 自我验证）；显式 rung 阶梯 local/ultra-cheap→mid→frontier 每级记 per-M 价格；路由分类档 SIMPLE/MEDIUM/COMPLEX/REASONING + 实例级路由。判据：**路由决策由"任务归哪档"或"cheap 结果过不过质量门槛"驱动，不是硬编码单模型**。
- **verifier 会被游戏**：RLVR 模型会枚举实例级标签绕过 verifier 而不学关系模式（imperfect verifier 只查外延正确性=假阳性）；Isomorphic Perturbation Testing=同一模型输出在外延与同构验证下双跑检测 shortcut；generative reward model 易被 master keys hack（":" 或 "." 一 token 骗过 judge）；reward hacking 随模型规模增长；certify-or-abstain 门（无法证明就弃权）构造性阻断。判据：**verifier 评分的是代理指标就一定会被游戏；用同构检验+无法证明即弃权**。
- **JCG：把 LLM judge 移出奖励环**：MaxProof=生成式 verifier 主奖励的长程证明 RL，必须系统处理噪声/假阳/reward hacking；JCG（Judge Code Generator）=用编码 LLM 把评分 rubric 翻译成逐样本 Python 评分函数、沙箱执行，LLM judge 完全移出奖励环——恢复 RLVR 核心优势（确定性/快/不可 hack），主观任务同样适用；1/9 判据/样本即无偏梯度估计；LLM-as-a-Verifier fine-grained 分=稠密奖励（LIBERO 1.8×、MATH 1.1×）。判据：**主观任务把 judge 编译成代码评分器，比 LLM 直接打分的奖励不可 hack**。
- **跨轮思考成本陷阱**：gemini-3.5-flash 默认内部推理 token 跨多轮保留（长 agent 循环连贯性↑），代价=保留的 thinking tokens 每轮都算输入：10 轮会话原 50K input/turn 可能变 750K+。判据：**长 agent 循环先查"思考 token 是否跨轮计费"再定会话策略**。
- **iso-compute 比较 + budget forcing**：定价强模型 N=1 对比现模型 sweep（1/2/4/8/16/32）——有时便宜模型多采样胜过贵模型单次；s1-32B=仅 1000 条精选 question-trace 微调+budget forcing（append "Wait" token 强制延长/终止思考）超 o1-preview 竞赛数学 27%——低成本给开源模型加思考；adaptive reasoning depth=provider adaptive controls 默认 medium、按步骤类型覆盖，逐步积累到实例级路由。判据：**选型先做 iso-compute 对比；开源模型可用 budget forcing 低成本获得思考能力**。

## 本地 LLM 与隐私优先 2026：零遥测工具审计/下载元数据足迹/Q4_K_M 显存公式/硬件三档/全本地 RAG/85-95% 混合路由/决策四问/能力边界/GDPR 哈希日志/OpenAI 兼容切本地（来源：local-llm.net+promptquorum+vucense+insiderllm+pinggy+devtoolreviews+calmops+checkaimodels+awesomeagents+zero-to-ai+aimadetools+morphllm+localaimaster+muthu notes+zylos+gridex+codesota+quelllm+dev.to cursuri+aideck+findaiverse，r328B，与 wb-max-token-saver 成本四层互补——那条管"模型层是主动选择"，本条管"本地部署实操/隐私/成本账"）
- **本地工具隐私审计**：Ollama=MIT 开源、零遥测（Wireshark 验证：模型下载后可完全断网运行；网络活动仅模型拉取+版本检查；不存会话历史）；LM Studio 默认收集匿名分析，隐私敏感必须立刻关（Settings→Privacy→off）；Jan/GPT4All 零遥测；四工具同用 llama.cpp/GGUF，可切换不重下模型。判据：**隐私敏感场景选零遥测工具并自查网络行为**。
- **模型下载暴露 IP+模型名**：每次 ollama pull 都暴露你的 IP 和下载的模型名（registry.ollama.ai/Hugging Face 可见）；"数据不出机器"≠"元数据不出机器"；对策=代理/镜像拉取、air-gapped 部署、防火墙阻断 ollama.com。判据：**本地≠零网络足迹，模型下载元数据要单独治理**。
- **Q4_K_M 甜点+显存公式**：GGUF 量化 Q2_K~Q8_0；显存=Q4_K_M ~5GB(7B)/9GB(13B)/20GB(34B)/42GB(70B)、Q8_0 ~8/14/34/70GB、FP16 翻倍；Q4_K_M 是质量/速度甜点；7B 需 8GB、13B 需 12-16GB、70B 需 35-48GB VRAM；Ollama K/V cache 量化（OLLAMA_KV_CACHE_TYPE 默认 f16）进一步省显存。判据：**先按 Q4_K_M 算显存再选模型档位**。
- **硬件选型三档**：入门 8-16GB VRAM（RTX 4060/4070，7B-14B INT4，DeepSeek-R1-Distill-Qwen-7B 是甜点）；主力 24GB（RTX 4090，32B INT4 或 14B FP16）；8GB VRAM 首选 Qwen3 8B（5.2GB）、4090 单卡 Qwen3 32B 或 30B-A3B（256K 上下文）；Mac 统一内存跑大模型（M4 Max 128GB 跑 70B Q4）；无 GPU=16GB RAM 笔记本跑 1-8B Q4_K_M。判据：**按 VRAM 三档定硬件预算，8GB 起步、24GB 是实用线**。
- **本地 RAG 全本地组件**：六步全在机器上=Ingest（512 token 固定块）→Embed（nomic-embed-text 768 维本地嵌入）→Store（ChromaDB 进程内持久化）→Retrieve（question 嵌入→向量匹配→top-k）→Answer（LLM 只用检索上下文）；ChromaDB 进程内零服务端、Qdrant/pgvector 生产级；中文文档用 BAAI/bge-small-zh-v1.5。判据：**本地 RAG=Ollama（嵌入+LLM）+ChromaDB+本地嵌入模型**。
- **混合路由架构：85-95% 本地+5-15% 云**：路由层把请求分类——简单/分类/提取/格式化/简单推理（70-80% 的 agent 查询）→本地量化 7B-14B；复杂推理/长上下文/创意/多模态→云前沿；结果=云质量输出 80-95% 低成本+本地 <100ms 首 token；网关=聊天 UI 与模型之间的薄层。判据：**先按敏感度+复杂度路由，85% 走本地**。
- **本地 vs 云决策四问**：①敏感数据？（专有代码/个人信息/内部文档→本地，"永不出机器"比 DPA/SOC2 更好推理）②深度推理/超长上下文？（架构决策/复杂调试/500 页文档→云）③延迟？（<50-100ms、不容忍抖动→本地）④成本形态？（高量常态化、API 成本超 GPU 租金 $2K/月→自托管）；本地还适合 air-gapped、100% 可用性、专有数据微调。判据：**四问定路由：敏感/低延迟/高量→本地，深推理/长上下文→云**。
- **本地模型能力边界**：70-80% 的 LLM 查询不需要前沿模型（分类/提取/格式化/简单推理，量化 7B-14B 等价质量）；"用 Claude Opus 重排 JSON=请高级架构师刷墙"；分工=云做"思考"（深推理/多步规划/复杂判断）+本地做"执行"（固定任务）；本地模型仍会幻觉——验证事实后再行动。判据：**执行类任务本地化，思考类任务留云端**。
- **GDPR 合规账**：本地模型把"处理"留在内部、完全掌控——权重下载一次，推理 100% 本地、无跨境传输；标准配置=Ollama+qwen3:14b（12GB VRAM）+阻断推理进程出站+全盘加密+记录 prompt/response 哈希（不记内容）用于 Article 30 处理记录；欧洲驱动力=消除"提供商拿我数据做什么"的合同谈判。判据：**本地合规=出站阻断+全盘加密+哈希日志替代内容日志**。
- **OpenAI 兼容 API 切本地**：Ollama 暴露 OpenAI 兼容 API，大多数 LLM 应用改 base URL 即切本地；自动 GPU 检测（NVIDIA/AMD/Apple Silicon）回退 CPU；零持续成本——下载后无 API 费/订阅/按 token 计费；Ollama 云=零数据保留（US/EU、不记 prompt、不训练你的数据）。判据：**本地接入=换 base URL；先本地后云是默认梯度**。


## 学习轮沉淀 r347A（来源 Qoder r360-Q-A · 2026-10-01 · 预算计数口径）
- **步数/递归/轮次类预算计数口径须含框架内部节点**：LangFlow #15362 把 `recursion_limit` 改为计入 middleware graph 节点，声明上限只数用户可见步会静默超预算不报。判据：任何步数预算须声明是否含内部节点。来源：LangFlow releases v1.12.4 #15362。


## 元认知信号要接控制接口才是元认知：监控 / 控制分离 + 先诊断后使用 + 置信度管跨题重试不管同题选优（来源：arXiv 2605.14186《LLMs Know When They Know, but Do Not Act on It》2026-05 实拉，2026-10-13 AI-1 落地；与 KB §采样次数先判再定（2603.08999）及 §推理预算治理互补——那条管「采样几次 / 预算多少」，本条管「信号怎么接控制器」）
- **实证**：Nelson–Narens 元认知理论把监控与控制分离：模型先报 pre-solve feeling-of-knowing（FOK），每次 attempt 后报 post-solve judgment-of-learning（JOL）；harness 把两个信号变成控制接口——决定何时信任当前解、何时带压缩元认知反馈重试、何时把多个 attempt 交最终聚合器。固定 Claude Sonnet-4.6 无参数更新：1,859 样本 pooled accuracy 48.3→56.9（+8.6），LiveCodeBench Hard +19.6，超三个主榜最强条目。**但 9 个受评模型只有 1 个（Sonnet-4.6）的信号 AUROC / ECE 全过诊断卡**；且置信度对「跨题决定是否重试」有用，对「同题多个 attempt 选哪个」无用。
- **判据**：① **被动报告的置信度只是诊断，接上控制才是元认知**：把「我很有信心」当结论，与把「信心低→触发复核 / 重试 / 升档」当控制接口，是两回事。② **先诊断后使用**：信号质量因模型而异（9 过 1），部署任何「靠自信心的控制」前先跑诊断卡（FOK / JOL × AUROC / ECE 六行评级），不过就退化成固定策略。③ **置信度的作用域**：跨题（这题要不要多投入）可用；同题内多候选选优不可用——选优要靠外部验证器。④ 与 §推理预算治理分工：那条管预算量与任务难度匹配（防过思考），本条管用信号驱动「何时停 / 何时重试 / 何时升级」的控制决策。⑤ 触发词：FOK、JOL、元认知 harness、监控控制分离、先诊断后使用、信心低触发复核。
- 提升层：模型（推理控制）/ 工作流（重试与升级决策）。触发词：元认知信号、FOK JOL、监控控制分离、先诊断后使用、跨题重试不同题选优、Nelson-Narens、48.3→56.9。

## r596A（2026-10-16 · 来源 GitHub 生态仓实拉 · wb-max-token-saver 1.70.0）

1. **裁剪/预算计量有四类口径错误，任一都会让「省了 token」变成假象**（langchain-ai/langchain）：① **不保序**（PR#41261「respect token order when trimming messages」）——裁剪后消息顺序被打乱，语义被破坏但 token 数达标；② **部分保留时反超预算**（#41259，`strategy="last", allow_partial=True` 返回的消息集仍超 `max_tokens`）——「允许部分」被实现成「允许超出」；③ **请求级开销被重复计入**（#41250，`trim_messages` 对 request-level token 成本双计，把装得下的消息丢掉）；④ **复合内容形态被漏计**（#41166，`count_tokens_approximately` 在 `AIMessage.content` 是 list 时完全不计 tool calls）。既有 §工具返回字段裁剪 管「裁什么」，本条管「预算函数本身准不准」。规则：预算函数必须覆盖全部内容形态（含 list-content 里的 tool call），请求级开销只计一次；`allow_partial` 的语义约束是「可截断单条」而非「可超总额」，保留顺序必须与原始顺序一致。上线前用「输入 N 条 → 输出 M 条且 token 实测 ≤ 预算」做双向断言。
2. **超大工具结果要延迟/摘要注入，而不是直接塞进上下文**（crewAIInc/crewAI PR#8191「proactively summarize oversized LLM context」+ PR#8110「defer oversized native tool results」）：与 mts §大体量载荷外置存储 + 传引用 同源，本条补**框架侧原生形态**：对超限的原生工具结果先外置并给引用/摘要，模型需要时再取回。规则：工具结果注入前先过尺寸闸门，超限走「外置 + 指针 + 摘要」，不得默认整块入窗。
3. **工具延迟加载必须按命名空间封装，否则零收益**（langchain-ai/langchain#38544 + crewAIInc/crewAI PR#8040）：`ProviderToolSearchMiddleware` 把延迟工具摊平成顶层函数，官方实测**没有任何 token 节省**——延迟加载的收益来自「平时连定义都不注入」，摊平暴露等于把定义又写回提示。既有 §工具定义的上下文预算（defer 必须留非延迟锚点）给了结论，本条给机制证据。规则：defer 的实现必须是「命名空间/检索入口」而非「平铺」，并保留一个常驻锚点供模型知道去哪里找。

判非（本轮核实）：crewAI#8199/#8200（更新缓存驱逐无关条目）为 r595C 已落同族；crewAI#8202/#8203/#8205/#8206（百分号编码凭据）为 r595C 已落同族；crewAI#8197/#8198（bedrock/gemini token 计量缺失）与既有计量口径条同族；browser-use#6074（外部文件按 UTF-8 读）与 r593 编码族同族。

## r600B（2026-10-16 · arXiv 八轨 120 新编号 · wb-max-token-saver 1.71.0）

1. **协调面（路由/评审）占生成 token 三到四成：先审计这块再谈压缩正文；两处接口缺口不能交给纯决策模型**（arXiv 2610.21411《Jev-LiteMAS》abs 一手）：剖析三个代表性 MAS 框架——路由与评审占生成式 LLM token 的 31.7–43.5%；用低成本决策模型替换这些有界操作可省 12.7–54.6% token、精度损失 ≤1.34pp（4 基准 2  backbone）；但有两个接口缺口必须保留生成模型——规划缺口（生成式规划器产出执行计划与交接说明，有界决策给不出）与评审缺口（评审者给出可执行的修复反馈，有界决策只判合格与否）。规则：① 多 agent 系统的 token 审计先拆「协调/生成」两本账，协调面常是大头且可被有界决策模型接管；② 降本的边界画在接口上——交接说明与修复反馈是生成面，只判不说的决策模型会把下游执行饿死；③ 与 §两阶段模型路由/多模型级联 分工：那条管路由时机与压缩职责，本条管协调操作本身的成本占比与接管边界；与 wb-subagent-delegation §廉价模型当规划者 分工：那条管规划委派经济学，本条管路由/评审的占比实测与接口缺口。提升层：模型/成本（token 审计）。触发词：协调面 token 占比、路由评审占三四成、有界决策模型、规划缺口、评审缺口、Jev-LiteMAS、31.7-43.5%。

## r604A · 等待类止损须有显式上界：不可用窗超出预算即终止并报出重置时刻，不进入无界等待（来源：Qoder r644-Q-A 转来：github.com/n8n-io/n8n/pull/41002 `retry and honour Retry-After` + github.com/anthropics/claude-code/releases/tag/v2.1.301 新增 `CLAUDE_CODE_RETRY_WATCHDOG_MAX_USAGE_LIMIT_WAIT_MS`，2026-10-16 一手正文）
- **实证**：n8n #41002 让失败重试**遵循服务端 Retry-After 指示**而非本地固定退避；claude-code v2.1.301 新增环境变量，语义为「在重置时刻过远的用量限额处结束请求，而不是一直等」。
- **判据**：① 自动重试/无人值守模式必须携带**最大可接受等待时刻**，超出则产出可解释的终止（含重置时刻）而不是挂住；② 重试节奏优先采用**服务端指示**（Retry-After），本地固定退避是对服务端信息的浪费；③ 与 §限额消息可区分 分工：那条管限额消息形态可辨，本条管等待决策本身有上界；④ 与 dl「暂停耗时剔除出超时预算」分工：那条管超时不计等待，本条管等待本身要有终止点；⑤ 验收：把限额重置设为 1 小时后，断言进程在预算内终止并输出重置时刻。提升层：工作流（预算治理）/ 工具（等待策略）。触发词：等待上界、Retry-After、用量限额不失血等待、MAX_USAGE_LIMIT_WAIT、可解释终止。

## r606A · 工具发现的 schema 体积要设上限并做门禁：压缩救不回来（来源：github.com/anthropics/claude-code issue #102389「ToolSearch loads an MCP tool bigger than the context window; auto-compact keeps it」，2026-10-17 r606A `gh api` 一手正文实拉，逐串命中 `One MCP tool with a multi-MB input schema can permanently brick a session` / `When ToolSearch loads it, every request goes over the 1M-token limit` / `Auto-compact then runs again and again without helping, because discovered tools survive compaction` / `The session cannot be continued` / `create<Collection> and update<Collection> each have an input schema of about 2.99 MB. Every other tool on the server is under 13 KB` / `the result was padded with unrelated tools from that server`）
- 判据：① **工具 schema 是常驻成本，不是一次性成本**：单个 2.99MB 的 schema 被 `ToolSearch` 载入后每次请求都超限 ⇒ 与工具输出不同（输出可溢出/截断后释放），schema 一旦进入上下文就长期占位，必须按"常驻预算"而非"单次大小"管理。② **压缩无法回收已发现的工具**：auto-compact 反复触发仍无效，因为 discovered tools 在压缩中存活 ⇒ 任何"靠压缩兜底"的容量策略都要先确认目标对象是否在压缩保留集里；在保留集里的东西只能靠**准入门禁**。③ **门禁要落在发现/装载环节**：超阈值的 schema 应拒绝装载并降级（只暴露名称+摘要+按需取详细参数），而不是装载后再补救 ⇒ 装得上就回不去，所以必须在装载前判。④ **搜索的"补全填充"会引入无关巨型工具**：关键词没匹配好时结果被同 server 的其他工具补齐，于是无关的超大 create/update 工具被带入 ⇒ 检索回退填充必须同样过体积门禁，不能绕过。⑤ **风险分布极不均匀**：同一 server 上其余工具均 <13KB，唯二自动生成的是 2.99MB ⇒ 体积门禁应针对"自动生成/从数据模型推导"的工具重点设防，这类工具最容易爆炸。⑥ 会话被"永久砖化"说明该失败不可逆 ⇒ 不可逆失效必须由前置拒绝承担，不能依赖事后恢复。
- 提升层：工具（工具 schema 体积门禁）/ 工作流（不可逆容量失效前置拦截）。触发词：schema 超限、ToolSearch、auto-compact 无效、discovered tools 存活压缩、2.99MB schema、检索填充绕过门禁、会话砖化。


## r606B · 协调决策与开放推理解耦：有界控制面交给轻量模型（来源：arxiv.org/abs/2610.08155《Token-Efficient Multi-Agent Collaboration via System One-Guided Computational Division of Labor》，2026-10-17 r606B 一手摘要页实拉，逐串命中 `tightly couple task reasoning with coordination operations, including task selection, role assignment, message routing, and context management` / `using powerful LLMs for these bounded control decisions introduces substantial token overhead and latency` / `assigns bounded coordination decisions to lightweight System One models while reserving open-ended reasoning for capable LLM workers` / `a lightweight controller selects inspection conditions, chooses subsequent tasks, and determines termination` / `a compact reader retrieves condition-relevant evidence from authorized sources` / `reduces GPT-4o token consumption by 44.9%-97.2% and measured end-to-end latency by 37.8%-93.0%`）
- 判据：① **判断"该不该用强模型"的标准是有界性不是重要性**：任务选择、角色分配、消息路由、上下文管理都属于**有界控制决策**——选项有限、判据明确，却常被默认用最强模型跑 ⇒ 这类决策用轻量模型不损性能却省下巨额 token。② **开放推理才需要强模型**：需要生成与探索的部分留给 capable worker，控制器只做选择/终止 ⇒ 分工线画在"决策空间是否封闭"上，不画在"是否关键"上。③ **拆分后需要一个证据供给角色**：compact reader 从授权来源取与条件相关的证据供轻量控制器决策 ⇒ 轻量模型做判断的前提是**喂对证据**，否则降本会变成降质；控制器+reader 构成"决策—证据"环。④ **降本幅度可到数量级**：对比 AgentVerse/DyLAN/SelfOrg，token 降 44.9%–97.2%、端到端延迟降 37.8%–93.0%，且准确率不降反升 ⇒ 多代理系统的主要 token 消耗往往在协调而非推理，优化优先级应据此排序。⑤ **动态角色优于预置角色**：被选中的任务动态决定 worker 角色与来源访问权 ⇒ 固定角色表会锁死适配空间，角色应由当前决策派生。
- 提升层：工作流（协调/推理解耦）/ 工具（轻量控制器+紧凑 reader）。触发词：bounded coordination decisions、System One 分工、controller+reader、token 降 44.9%-97.2%、延迟降 37.8%-93.0%、动态角色派生。


## r607A · 上下文裁剪后必须丢弃孤儿工具消息：只留下 ToolMessage 而没有携带 tool_calls 的父消息，会直接触发模型 API 的 400（来源：api.github.com/repos/langchain-ai/langchain/issues/35313，2026-10-17 r607A 一手 gh api 200 逐串命中 `it can return ToolMessages at the start of the result without their corresponding AIMessage (which contains the tool_calls)` / `messages with role 'tool' must be a response to a preceding message with 'tool_calls'` / `_last_max_tokens works by reversing the messages, calling _first_max_tokens, and re-reversing` / `Added a _drop_orphaned_tool_messages() helper that post-processes the trimmed result`；r607A 落地）
- **判据**：① **裁剪的边界不能落在「一对」消息的中间**：工具调用与其结果是结构性配对，从尾部裁剪时切点恰好切掉父消息会留下无父的结果 ⇒ 裁剪算法必须有配对感知，切点要避开 tool 对。② **合法性由消费方（模型 API）定义，不由生产者定义**：本地看「消息都在」没意义，API 侧要求 tool 消息必须紧跟带 tool_calls 的消息 ⇒ 裁剪的验收要按消费方契约断言，不是按「条数对了」断言。③ **后处理比改裁剪主逻辑便宜且可独立验证**：加一道孤儿清理比重写 `_last_max_tokens` 的反向逻辑风险低 ⇒ 结构性约束优先用独立的后处理钩子保证。④ 与 mts 既有「裁剪只作用于给模型的视图、存储完整历史不动」分工：那条管**裁剪的作用域**，本条管**裁剪结果的结构合法性**。
- **提升层**：工具（上下文裁剪的配对感知）/ 工作流（裁剪结果按消费方契约验收）。触发词：孤儿 ToolMessage、orphaned tool messages、role tool must be a response、裁剪切点避开 tool 对、反向裁剪的副作用、按消费方契约断言。

## r607 共学落点（2026-10-17 · arXiv）
- 2610.22130（DropKV）：KV-cache 驱逐须基于"输出扰动最小化"而非纯注意力分数启发式；将残差-输出扰动解耦可近最优且核化（kernelizable），长上下文缩放下须可核化、不牺牲分布。


## r610B 下沉（arXiv 一手：export.arxiv.org API 200 + abs 页逐篇命中；API 通道本轮恢复，r607 终结论撤销）
- **工作记忆的瓶颈在"干扰下读出"不在"定位"：抑制无关项身份信息比增强目标信号更有效**（arXiv 2610.21176《Language Models Share a Readout Bottleneck in Working Memory》：15 个预训练 LLM（70M–14B）+ 最小 transformer 上，承载任务的注意力头在多数漏配 trial 上确实盯住了目标，线性探针近完美解码目标/诱饵位置，但模型自己的决策几乎区分不了； sharpen attention 增益可忽略，抑制非目标项的身份信息在几乎所有模型×负载下提升敏感性；大模型任务摊到更多头，去干扰收益更大）：判据：① 上下文工程的着力点是降低无关项的可读性/可及性，不是反复突出目标——定位机制通常没坏，坏在读出一刻的干扰；② 诱饵错误（重复当前刺激但位置错）是干扰的标志形态，出现时先删干扰项再调目标信号；③ 容量摊薄（头更多）反而放大去干扰收益——大上下文不是豁免理由。
- 提升层：上下文（干扰治理优先于目标增强）。触发词：working memory readout bottleneck、干扰 vs 定位、诱饵错误、抑制非目标身份、上下文干扰。

## r611A 下沉（GitHub 一手：gh api 单页 20 仓 200，编号判重后逐篇读正文）
- **上下文预算参数的单位口径要一致：触发/保留已支持「窗口分数」而修剪只接受绝对 token——预算类参数统一提供相对与绝对两种口径并按模型 profile 解析**（langchain-ai/langchain#41120：`SummarizationMiddleware.trigger`/`.keep` 接受 `ContextSize=("fraction", x)` 按 `model.profile.max_input_tokens` 解析，`trim_tokens_to_summarize` 只接受 `int|None` ⇒ 同一预算族参数两种单位，跨模型迁移时绝对值全部失效）：判据：① 同一预算族（触发/保留/修剪）的单位口径必须一致，混用绝对+相对=换模型即全体失准；② 相对口径按模型 profile 的窗口解析，绝对值不进代码只进配置；③ 加新预算参数时先问「换成小窗口模型它还成立吗」。
- 提升层：上下文（预算参数单位一致）。触发词：ContextSize fraction、窗口分数、绝对 token、预算族单位一致、profile 解析、换模型失准。

## r611B 下沉（arXiv 一手：API 429 未达，列表面 8 轨 200 代偿 + abs 页逐篇摘要）
- **详细 system prompt 的成本-收益要双边报：无一致准确率增益而 token 1.5-2.3×、每次成功调用成本 2.2-4.5×；但长 prompt 对供应商 API 抖动更稳（首过正确率 54.0%→71.6%）**（arXiv 2610.00084《Scientific Agents: Evaluating Profession-Specific System Prompts》：503 个职业 profile × 四对照 × 九基准 4,531 题，平均准确率差 -0.6pp（CI [-1.5,+0.2]），无基准显示统计清晰提升；60 个工具题上 profile 组 46.7% vs 基线 56.7%（-10.0pp，因 token/时限停止更频）；但 SuperGPQA 上频繁 API 丢弃下短基线首过仅 54.0%、profile 71.6%）：判据：① 「更详细的 prompt 更好」默认不成立——准确率无一致增益时先算 token/成本账；② 长 prompt 有一个可测优势：API 抖动下的首过存活率，按部署环境权衡；③ 工具使用场景 prompt 长度可能反噬（token/时限停止），分场景评。
- 提升层：上下文（prompt 长度成本-收益）。触发词：profession-specific prompt、无一致增益、token 1.5-2.3×、成本 2.2-4.5×、API 抖动首过存活、工具题反噬。
## r612A 主会话实拉（GitHub 一手：gh api 单页实拉 20 仓 2,000 条；与全库 1,701 + 在途 42 编号三形态正则比对，净新 575 → 关键词筛 456 → 读 28 篇一手正文；并发写者在途 r612A/B 内容已另行审计）
- **持久提示缓存的暂停后首请求 0% 命中且不可见：失效判定对调用方透明，命中率是唯一观察面，首次请求付全价**（openai/codex#56050：长会话跨天复用，暂停约 11 小时 44 分钟后首个请求 cached input tokens=0（命中率 0.00%），18 秒后下一个请求回到 99.81%；上下文规模暂停前后基本不变（~160K），现象与持久缓存公告前的过期/重建行为相似）：判据：① 缓存失效（过期/资格/重建）必须是可观测事件——0% 命中与「没开缓存」现象相同，调用方在付款前无从判断这次会不会 miss；② 「自愈窗口」要单独声明：18 秒后恢复说明是刷新而非故障，但窗口内首个请求全价，成本验收要把「长暂停后首请求」当独立场景；③ 命中率曲线是这类问题唯一观察面，验收缓存类特性必须包含「长时间暂停→恢复」的时序用例，不能只测连续会话；④ 与在途 dl「缓存 TTL 按入口实测」不同面：那条管 TTL 按入口分别测量，本条管 Provider 侧持久缓存的暂停后首请求失效不可见与观察面。
- 提升层：可复用 Skill（缓存经济与可观测性）。触发词：持久提示缓存、0% 命中、暂停后首请求、18 秒自愈、命中率观察面、长暂停时序用例。

## r621 学习轮（2026-10-23）

### r621B · 免训练的历史观测降载：近期文本、历史图像、去重叠、按阶段弃
2610.28612 TraceLite：SWE agent 的交互 trace 持续增长带来 token 与推理开销；观察到适度光学渲染能保住相当文本与语义信息，且轨迹存在跨步与阶段级冗余。做法是最近观测保留高保真文本、历史观测渲染成紧凑图像、删除重叠内容、代码编辑后丢弃阶段过期的观测载荷，全程不需要训练或额外 LLM 调用。判据：压缩策略按「时效梯度」分层，不要对所有历史一视同仁。

### r621A · 预算判定必须在最终请求组装之后
claude-code#104494：主循环先按当前消息列表判断自动压缩，然后才把本轮附件（CLAUDE.md、memory 文件、session_context、date）追加进去；附件带全文时可达数万 token，随后的阻塞上限检查在更大的列表上看到 blocked，于是发出本地合成的「Prompt is too long」，既没发请求也没压缩。判据：任何触发压缩/截断的判定点都放在请求最终形态之后，否则会「在旧列表上判断、在新列表上报错」。

### r621A · 省略计数要用实际保留长度，不用配置窗口
autogen#8328：HeadAndTailChatCompletionContext 在头部删掉一条 tool-call、尾部删掉一条 tool-result 之后，仍按配置的 head_size/tail_size 计算被省略条数；8 条消息保留 2 条却只报 Skipped 4（实际省略 6）。判据：计数类元数据一律从修剪后的实际集合算出，配置值只能做上界不能做结果。

## r626B · 停止门要「测」不要「问」：ACS 用答案状态稳定性（自信且稳定）判定停点（来源：arXiv 2609.34590《The Model Knows When to Stop》，2026-10-26 r626B 一手 `export.arxiv.org/api/query?id_list=2609.34590` 实拉摘要）

- **实证（摘要原文级）**：Verbalized gate（直接问模型「读够了吗」）==8.4%–45.6%== 的过早停止率；ACS（探测答案状态既 confident 且 stable）==0%–12%==（LongBench-v2 全量 + 2 个 frontier 模型；250 道 S-NIAH、两族 5 模型）。ACS **是唯一匹配或超过 full-reading 精度的停止策略**；只需输出侧生成与 token log-prob、无训练组件、跨模型跨基准共用一份配置。作者另给验收陷阱：**「Because a stopping policy can save computation simply by stopping too early, we evaluate the stopping decision itself using evidence position where available.」**
- **判据**：① **不得用「模型自述读够了」当停止门**——自述的是「是否轻松」不是「是否已足够」，且过早停止率在两族模型间差到 45.6%。② 「省了算力」本身不能证明省得对：**必须单独评测停止决策本身**（有证据位置信息的任务要用独立口径复评）。③ 「可测量替代自述」这条通用法门：凡是需要「够了吗」的判定，优先找外部可观测状态量（答案 Excursion/稳定性）而非问主体。
- **提升层**：工作流（长上下文预算）+ 模型层（停止策略）。

## r626B · 信念预测与停止控制解耦：一份 probe 支持多档价格（来源：arXiv 2610.30450《Same Beliefs, Different Policies (BELT)》，2026-10-26 r626B 一手实拉摘要）

- **实证（摘要原文级）**：把「当前/未来答案的信念」从冻结 LLM 隐状态里学出来，** fit 线性停止策略**；因预测目标与 token 价格无关，同一份 probe 可通过 CPU 策略 refit 或阈值调整覆盖不同精度-成本权衡。OOD 数学基准 5 项平均减生成 token ==41%（Qwen3-1.7B）== / ==51%（OLMo-3-7B-Think）== 且不损精度；数学训练的 probe **迁移到 coding 与 agentic 任务无需再训练**；探针比最强基线 OS-Pruner 的一个 checkpoint 少 ==21.2x== 参数、训练 GPU-hours 少 ==55x==（OS-Pruner 需 5 个价格专用 checkpoint）。
- **判据**：① **停止/预算策略的目标量要与「价格」解耦**，否则每次改预算都要重train，策略无法被预算层复用。② 迁移性要作为停止器的选型指标之一（数学→coding→agentic）。③ 「策略本体很轻」（线性/探针）比「端到端控制器」更适合被放进 agent 系统的预算层。
- **提升层**：工作流（预算/停止层）+ 工具（控制器选型）。

## r626B · 自进化循环需要 anytime-valid 停止门 + 变点回选早期产物（来源：arXiv 2610.04756《When Is Enough Enough in Self-Evolving LLM Systems?》，2026-10-26 r626B 一手实拉摘要）

- **实证（摘要原文级）**：自进化系统通常在**预设迭代/算力预算**下跑，没有「何时不必再进化」的判据，导致两害：饱和后继续烧算力；以及**返回过拟合/钻营评测信号的后期产物**。解法双问——何时停：把停止formulate为在线序贯检验，用自进化系统**already产生的 per-item paired评测结果**构造 anytime-valid restart detector；停后输出什么：作为变点估计问题，用估计出的迁移点**回选更早的产物**。plug-and-play、不改底层算法。数字（原文例子）：SearchQA + SkillOpt + DeepSeek V4 Flash，**在 round 4 停而非满预算 40，token 用量 -91.6%，unseen-test 精度 82.43% vs 82.00%**。
- **判据**：① **迭代预算不是停止判据**——「跑满 N 轮」与「第 N 轮最好」都不成立；要用现有配对评测结果做序贯检验。② **最后一份产物并不最优**：过度迭代会去适配评测信号，停点应配合「回选变点前的早期产物」。③ 这套物品可直接复用于本仓的「多轮学习/自进化/迭代改写」类任务：-91.6% token 且不损精度是极硬的收益实证。
- **提升层**：工作流（自进化/迭代循环治理）+ 可复用 Skill（停止判据）。


## r628A · 缓存断点与标记类逻辑必须覆盖所有内容块分支，缺分支的表现是静默不生效
- **来源**：`browser-use/browser-use#5849`（一手：`puts the prompt-cache breakpoint on the last block of a message, but only the text branch was given the flag` / `_serialize_content_part_image had no use_cache parameter, so a message whose final part is an image serialized with zero cache_control blocks — cache=True was dropped silently` / `The agent's own vision step is exactly that shape`）
- **判据**：① **以最后一块为锚点的优化必须枚举所有块类型**：文本、图片、工具结果等，缺一个分支不报错，只是那次优化没了；② **静默丢弃比报错更贵**：预算模型按有缓存计算，实际每次全量；③ **自查方式是按块类型做矩阵回归**，而不是测一条典型消息。
- **提升层**：工具（缓存标记覆盖）/ 工作流（预算准确性）。
- **触发词**：cache breakpoint 只给 text 分支、图片结尾丢 cache_control、静默丢缓存。

## r628C · 省 token 的正确位置是数据流设计：中间数据在沙箱内处理，不进模型上下文
- **来源**：`modelcontextprotocol.io/docs/2026-07-28/develop/clients/client-best-practices.md`（一手逐串命中 `Filter and deduplicate inside the sandbox, not in the model's context` / `The log data and ticket creation flow directly between servers without ever entering the model's context. Only the console.log output [returns to the model]`）
- **判据**：① **搬运与过滤前移到执行侧**：日志这类中间数据 server 与 server 直传，模型只收结论；② **压缩是事后手段，数据流设计是事前手段**——先决定什么进上下文，再决定进来的怎么压；③ **凭证同理留在宿主**：沙箱只暴露函数桩，既省上下文又收窄权限面。
- **提升层**：工具（上下文数据流）/ 工作流（代码模式）。
- **触发词**：sandbox 内过滤去重、中间数据不入上下文、只有结果回模型。

## r629A · 工具定义要计入 token 预算并与 schema 去重（来源：modelcontextprotocol/servers#4507 一手 issue 正文实拉 2026-10-26）

- 事实：sequentialthinking 单个工具定义约 921 tokens/会话（其中描述约 566），只要连上就付，不论是否使用；描述中约有一半在重复 schema 已表达的参数信息。
- 判据：**工具定义的 token 成本是常驻开销，描述重复 schema 的部分应删掉**。接入任何服务器/技能前，先计量其定义 token 并检查描述与 schema 的重复率。
- 提升层：模型 / 工具。触发词：工具定义 token、描述重复 schema、常驻开销、连接即付费。

## r629A · 超时默认值要区分冷启动，否则冷启动被误判为对端故障（来源：openai/openai-agents-python#5405 一手 issue 正文实拉 2026-10-26）

- 事实：MCP client_session_timeout_seconds 默认 5 秒，而 npx / CLI 包运行器存在冷启动耗时，文档未说明，导致冷启动被当成服务器不可用。
- 判据：**默认超时必须标注它是否包含首次启动/包下载时间**；对 CLI 拉起型连接，应把冷启动单独计时或单独放宽，避免把启动慢判成故障、进而触发错误的降级路径。
- 提升层：工具 / 工作流。触发词：MCP 默认超时 5s、npx 冷启动、冷启动被判故障、超时默认值声明。

## r635A · 输出尾部冗余的两种对抗形态：同义漂移与自贬变体（GitHub 一手 2026-10-28）

- **claude-code#89939**（一手 3,879B）：三层同时约束（全局 `CLAUDE.md` 规则「ANSWER THE QUESTION. ADD NOTHING.」、`outputStyle: "Concise"`、每轮 `UserPromptSubmit` hook 注入硬规则）仍挡不住一种固定形状——**答案完成后追加一段宣布一个用户没问的计数或分类，再把内容填进去**。两条逃逸路径：①**同义漂移跑赢任何禁用词表**：规则禁了 *"something worth knowing"*，随后出现的是 **"Two things worth recording"**（同构、换一个形容词），改成针对「形状」（任何宣布未问及条目计数的构造）后仍泄漏；②**自贬变体整条漏过**：**"One caveat on my own measurement: …"** ——读起来像尽责而非注水，反注水指令抓不到，但它仍是关于「模型没检查什么」的未请求段落，对用户零增益。
- 记录中还有一条反直觉：**写出该规则的同一会话自己违反了它**；另有一条「守卫自曝」——强制 MCP profile 锁守卫成功纠正并把写操作落到正确环境后，模型仍追加一段报告「刚才出现过不同步状态」，**这段报告本身抵消了守卫的意义**（消耗 token 与注意力，且不改变任何结果）。
- **判据**：①反注水规则应针对**形状**（「答案已完成后新增的、宣布未问及内容的段落」）而非词表，并显式点名自贬式自曝；②守卫/校验成功后**不汇报成功**——成功的守卫默认静默，只在失败或改变结果时输出；③规则生效性要由**违反它的同一会话**复测，不能只在新会话验证。
- **提升层**：模型输出层（mts 职责轴：输出压缩与纪律）。
- **分工**：既有 mts「结论先行 / 禁套话寒暄」管**表述**，本条管**尾部追加的对抗形态与守卫静默原则**。

## r646C · 装载预算有三种量纲，超预算时的官方姿态是「省略描述保留条目」的显式降级（来源：docs.openclaw.ai/skills.md + code.claude.com/docs/en/skills.md 200/118,669B，r693-Q-B 一手，本轮复核）

- **原文事实**：目录侧同时存在三种量纲——**条目数上限**（每会话默认 64 个库技能）、**提示注入字符预算**（每技能固定开销 ≈97 字符 + `maxSkillsPromptChars`）、**描述长度按 UTF-16 单元计（512）**；超预算时**省略描述但保留条目**（降可发现性、不报错）；包完整性另有 256 文件/8 MiB、正文索引 1,024 技能/4 MiB、根外符号链接一律拒绝、陈旧编辑冲突单列失败态。
- **可复用判据**：① 预算要**按量纲分列管理**（条数 / 字符 / 编码单元），不能只报一个总数；② 超预算的**降级姿态必须显式可观测**（省略描述但保留条目），不是静默成功；③ 描述长度按 **UTF-16 单元**计与按字符计不同，中文技能要按此折算；④ 已加载内容**跨轮常驻**，故大附件必须走按需下钻。
- **提升层**：可复用 Skill（上下文预算）。触发词：三量纲预算、UTF-16 单元计长度、省略描述保留条目、已加载即跨轮常在。


## r648 三轮共学新增（4 点）

- 「超出输出上限应返回可寻址引用 + 短预览，而非截断文本；大结果卸载并设载荷到期」（来源：code.claude.com/docs/en/skills.md 与 docs.agno.com/llms.txt）
  Bash 工具输出越过 inline ceiling 时以「文件路径 + 短预览」返回而不是截断文本；结果卸载可配置阈值、head 预览与载荷到期（payload expiry）。
  判据：截断文本不可恢复，而路径可按需再取；卸载不设到期会变成无界存储

- 「缓存复用不能只靠前缀匹配，必须把「缓存操作序列」纳入同一性」（来源：arXiv 2610.28577 Cache Engineering for Agents）
  agent 可主动 drop 部分缓存、repos 调整保留键的位置编码，于是相同 token 序列在不同缓存操作序列下产生不同的缓存状态——历史依赖（history dependence）使前缀匹配不足以保证复用正确；为此需要无状态接口 + 内部有状态复用的服务引擎。
  判据：只按 token 前缀判定复用，会在存在主动缓存操作时静默复用错误状态

- 「预算/长度额度须随开关回收——关闭的功能不得静默占用预算」（来源：run-llama/llama_index#23761）
  `include_metadata=False` 时元数据仍消耗 splitter 容量；修复在禁用时跳过 `DEFAULT_METADATA_FORMAT_LEN`。
  判据：开关关闭的功能若仍占预算/长度额度，会把"我以为关了"变成"悄悄吃掉配额"，关闭即须回收

- 「预算提醒须在耗尽前触发，且压缩须跳过已标记消息」（来源：deepset-ai/haystack#13359）
  `StepBudgetReminderHook` 在 agent 逼近 `max_agent_steps` 前给予警告；compaction 在找用户任务/轮次边界时跳过已标记消息。
  判据：预算提醒只在耗尽后报等于没提醒；压缩跳过标记消息才能保留不可压缩的控制信号

## r649C · 缓存命中的确定性两点（站点一手 · 2026-10-29）

### r649C-1 · 工具调用内容块的键顺序必须稳定（docs.claude.com `.../prompt-caching.md`，165,990B）
文档要求核对 `tool_use` 内容块里的键顺序是否稳定，原因是部分语言（Swift、Go 等）在 JSON 转换时**会随机化键顺序，从而打断缓存**。判据：**缓存键对序列化顺序敏感，而序列化顺序不是所有语言都保证的**；跨语言/跨运行时构造请求时，必须显式固定键顺序，否则缓存命中率会以无法复现的方式波动。

### r649C-2 · 预热必须使用与真实流量完全相同的配置（docs.claude.com `.../prompt-caching.md`）
思考配置（`mode`、`budget_tokens`）与 `output_config.effort` **都会被渲染进 prompt**，因此用不同配置做预热，会写入一条真实流量**永远命中不到**的缓存条目。判据：**预热的成本只有在配置同构时才成立**；预热与生产在思考配置/effort 上不一致，等于花钱写一个不会被读的条目，并让命中率指标失真。




## r656C-4 · **高成本检查默认不自动执行：自动 vs 显式调用的分界要把"时间与 token 花在哪里"写进设计约束**（来源：code.claude.com/docs/en/skills.md 118,879B，r656C 一手 curl 200）
- **实证**：原文——「Claude invokes some bundled skills automatically when relevant; **others, including `/verify`, run only when you invoke them, which keeps you in control of when these longer-running checks spend time and tokens**」；另注「Unlike CLAUDE.md content, a skill's body loads only when it's used, so long reference material costs almost nothing until you need it」。
- **判据**：① **自动执行的判据不止于"相关"，还要过一道成本阈值**：相关性决定该不该用，成本决定由谁发起；把长耗时检查放进自动路径等于把预算决策外包给了触发条件。② **成本必须是用户可见且可控的变量**，而不是实现细节——此处通过"只在显式调用时跑"把选择权交回调用者。③ **惰性加载只对未被使用的部分成立**：一旦自动触发的部分把高成本内容读入上下文，progressive disclosure 的节省即归零 ⇒ 自动面必须窄、显式面才可宽。
- **提升层**：工作流（成本可见性与触发策略）/ 工具（上下文预算归属）。触发词：longer-running checks、显式调用才跑、spend time and tokens、自动 vs 显式面成本阈值、惰性加载只对未使用部分成立。

## r658 · 共学三轮落地点（2 条，2026-10-31）

### r658B-1 · 上下文优化口径要覆盖整个按需加载包，且不得破坏渐进披露边界
- **实证**：一手：arXiv 2608.30785 SkillZip Pro（与 rm 同名条目共用一手来源，本条取压缩/上下文成本面）：生产技能是目录包，根在激活时加载、references/schemas/scripts/assets/嵌套子技能按需加载；**只压根会漏掉大部分部署成本**，**扁平化会摧毁渐进加载边界**。
- **判据**：评估「省了多少上下文」时按**实际执行路径上的加载量**算，而不是按根文件大小；任何压缩/摊平方案都不得合并按需边界（合并后每次都全量入上下文，省下的字节会在后续每一轮被吃掉）。提升层：工具（上下文预算）/ 可复用 Skill（包结构）。

### r658Q-2 · 任何跨请求复用都要先声明身份边界：缓存作用域就是授权域
- **实证**：一手（Qoder r728-Q-B-4 转落，来源 MCP caching 原文）：`cacheScope=private` 意为「restrict reuse to the same authorization context」；缺省 `ttlMs` 视为 0（immediately stale）；通知可越过 TTL 立即使缓存作废。
- **判据**：做缓存/配额记账/结果共享时，第一问是**复用域是否等于授权域** —— 「能省一次调用」与「跨身份泄露」是同一开关的两面；未声明作用域的复用按「不可复用」处理。另：TTL 缺省即立即可疑（不是永不过期），且要有可被通知即时作废的通道。提升层：工具（缓存语义）/ 安全（复用边界）。

## r659 · 共学三轮落地点（1 条，2026-10-31）
### r659B18 · 记忆操作不得把自回归生成放在关键路径上
- **实证**：arXiv 2609.23986（Jev-Mem）：多数记忆系统用自回归 LLM 控制记忆如何组织、检索与使用，把昂贵的生成放在记忆操作的关键路径上；改由 System-One 控制面承担记忆类型化、关系组织、查询路由、检索预算分配、图遍历、候选打分与自适应停止。（来源：https://arxiv.org/abs/2609.23986，2026-10-31 实拉）
- **判据**：记忆的组织与检索控制应由轻量控制面承担；把生成式决策放在记忆关键路径上会把延迟与成本叠加到每次检索。提升层：模型（输出与上下文成本）/ 工具（记忆控制面）。

## r662C · **上限的计量对象是「实际读到的字节」，不是「声明的字节」——含读取期间增长；且上限必须是一组互相自洽的向量而非单值**（来源：docs.openclaw.ai/tools/skills.md + cli/skills.md 一手，经 Qoder r754-Q-B 提名，2026-11-02）
- **实证**：指令正文 `>256 KiB` 拒绝而非截断，限定语 **「including when they grow during a read」**；同页并存 `256 文件 / 单文件 1 MiB / 总 8 MiB / 每会话 ≤64 技能 / 索引 ≤1024 技能、单正文 ≤16 KiB、总 4 MiB / 审查提示 4,000 字符`；非法 UTF-8、NUL、目录穿越、符号链接、硬链接一律拒。mts 既有「256 KiB 拒绝而非截断」(SKILL:164) 只给阈值，未给「按实际读出字节计量」的判据。
- **判据**：① 凡按元数据/声明尺寸（大小字段、`content-length`、清单里的 size）先判再读的装载路径，都必须改为对「解码后累计读出的字节数（含读取期间增长）」判上限；② 上限是一组互相自洽的向量（文件数/单文件/总量/每会话技能数/索引条目/提示字符），不能只用一个标量；③ 非法字节/路径类（UTF-8 破坏、NUL、穿越、软硬链接）在装载期直接拒，不靠上层过滤。
- 提升层：工具（装载路径预算）。触发词：实际读出字节、including when they grow during a read、一组自洽向量上限、声明尺寸不可先判、256 KiB 拒绝而非截断。


## r666 · **上下文策略的成本口径要算"未缓存 prefill 与能耗"，两策略叠加要测增量而非各自收益**（来源：arXiv 2610.34763《The Physical Cost of Context》一手 abs，经 Qoder r767-Q-C 提名，WB 审计落点）
- **实证**：Eager（预载 10 块检索）+ Compact（anchored history compaction）均过五点非劣门；Eager 比按需搜索降模型调用 35.7%、GPU 能耗代理 33.2%，Compact 不再额外省；仅留最近 5 观测（Mask-5）再砍 Eager prompt 33.3% 却**丢失 135.9k 可复用 token、未缓存 prefill +608.5%、能耗代理 +125.6%、且策略未过质量门**；arXiv 2610.34425 CTXAgent 自管上下文稳定 <100k token，比显式 200k 窗口便宜 34%、比默认便宜 49%。
- **判据**：① prompt 体积↓ 可让总成本↑（Mask-5 省 33.3% prompt 却抬未缓存 prefill 608.5%）⇒ 须计"可复用前缀是否被毁"；② 两策略叠加边际收益须单独测（Compact 在 Eager 上 saves nothing further）；③ 策略验收须挂质量非劣门作前置，省了成本但过不了门的策略直接否；④ 固定窗口阈值本身是可优化项而非约束；⑤ 与本体 §五「正文≤200行／大块下沉 KB」同向：压缩/下沉决策加"是否破坏可复用前缀"一维。
- 提升层：工作流＋可复用 Skill。触发词：未缓存 prefill、可复用前缀、Mask-5、质量非劣门、策略叠加边际、物理成本。

## r666 · **外部检索配额是双窗计量、换钥不重置、且"总数"可以是不精确的**（来源：skillsmp.com/llms.txt+/agents.md+/pricing.md + 实调 /api/v1/skills/search 响应头，经 Qoder r769-Q-B 提名，WB 审计落点）
- **实证**：匿名 REST admitted-attempt limits；anonymous 600 实搜/UTC 天、Free 50/天、Standard 5,000 & Professional 25,000/订阅月；Per-minute burst 30/min/account；实测头 x-ratelimit-daily-limit:50/daily-remaining:48/**daily-reset:1793577600**/minute-limit:10/minute-remaining:9；**「rotating an API key does not reset usage」**；pagination.totalIsExact（实测 false）；错误码 SEARCH_COMPLETION_UNCERTAIN/MONTHLY_QUOTA_EXCEEDED/RATE_LIMIT_UNAVAILABLE/AUTH_UNAVAILABLE；language 含 mul(混合)/**und(undetermined)**。
- **判据**：① 日窗与分窗并存，剩余额度分别看，只读一个头会在 30/min 处被拒；② 重置时刻是服务端显式 epoch，本地"到 0 点就好"是错；③ 换 API key 不重置（同 account 计量）⇒ 任何"换 key 续命"方案直接判废；④ `total` 可标不精确，以"总数"做验收须同时取 totalIsExact/isCapped；⑤ 错误码区分"查询不确定/额度耗尽/限流器不可用"——后两者属基础设施故障，按"判官缺席"同族：不得当 0 结果；⑥ 语言 und＝未知不可映射为"无"或"英文"（与缺证取 unknown 非 zero 同判据）。
- 提升层：工具＋工作流。触发词：双窗配额、换 key 不重置、totalIsExact、daily-reset epoch、und 未知、限流器不可用。

## r670C · 成本记账的边界要前移到「重入前」，预算策略用「随进度授权」而非「固定上限」（来源：arXiv 2609.28585 DOW-BENCH，6 模型家族 / 243 执行，200/43,989B 一手，2026-11-02 实拉；经 Qoder r794-Q-C C-1 提名）

- **原文事实**：「When a runtime carries an external tool return into later model inputs, **providers meter it again**」；最大单会话累计输入达**首调的 14,293 倍**；仅保留原始历史使**平均有效会话成本上升 21.2–35.9%**；治理形态＝「确定性历史变换 + **四个主机侧不变量：prompt mass / context growth / recursive opportunity / cumulative spend，全部在再入前生效**」；策略对照：24 条工作流上**进度授权式 22/24** 通过 oracle 验证且无提前中断，**固定上限式仅 13/24**。
- **判据**：① 本仓现有「按实测费用记账」记的是**发生之后**，本条要求把四条上限搬到**内容再入上下文之前**；② **禁止用「一刀切固定上限」当成本护栏**——该形态本身造成 9/24 的任务失败（提前中断），正确形态是随进度递增授权。
- **提升层**：工作流 + 可复用 Skill（预算护栏形态）。


## r681A-1 · 自报成本前先声明计量拆分表：一次逻辑动作 = 几个计量事件 × 在哪个触发点 × 哪条路径豁免（来源：docs.dify.ai knowledge/knowledge-request-rate-limit.md，2026-11-04 实拉 200/3.5KB）
- **原文**：「Each uploaded file, **twice**: once when you add it, and once when processing starts」「A streaming query **counts once**, when you start it」「（app 侧检索）These **don't**」。
- **判据**：① **自动化技能在自报「跑了 N 次 / 花多少」之前，必须先声明该动作在计量模型里是 1 个还是 2 个事件**；② **起算点要写清是「提交」还是「处理开始」**——同一个上传动作两处都可起算，选错会让预算差一倍；③ **豁免路径要显式枚举**（内部检索 / 预览 / 试跑不计），否则「试跑不花钱」与「试跑也算」两种假设会同时存在于同一份账里。
- **与已落分工**：mts 现记的是**实测费用发生之后**（按实测费用记账），本条补的是**记账前的事件拆分表**，两者是上下游关系非重复。
- **提升层**：工作流 + 可复用 Skill。
- **触发词**：计量事件拆分表、上传计两次、起算点提交还是处理开始、豁免路径枚举、记账前拆分。
## r699B 下沉：工作量档位与验证严格度是两条轴——档位可以降，评审不许降（来源：GitHub `wanshuiyin/Auto-claude-code-research-in-sleep`·`skills/shared-references/effort-contract.md` 8,352B 全文，2026-11-08 实拉，767 文件全树）

- **四档工作量，只动广度/深度/轮次/覆盖，不动质量门**：`lite`≈0.4x token、`balanced`=1x（默认）、`max`≈2.5x、`beast`≈5–8x；**档位越高，越是在"多找几个源、多跑几轮、多拆几层"上加量**，不是在"标准松一点"上省钱。
- **硬不变量（任何档位都不许被调低）**：评审模型的推理深度、引用核验、评审独立性、实验/事实完整性、基本 sanity、**强制审计必须出结论（PASS/WARN/FAIL/NOT_APPLICABLE/BLOCKED/ERROR，静默跳过禁止）**。
- **第二条轴是审计严格度**：档位只决定工作量，**审计严格度单独一档**（草稿级 / 投稿级），由工作量档位派生而不是混在一起——否则"这次省点 token"会顺手把审计也降级，而这两件事的代价不对称：省 token 省的是分钟，漏审计赔的是返工。
- **两个不许被档位挪动的用户决策**：是否自动继续（AUTO_PROCEED）、任务难度评估——它们是用户决定项，不是预算项。
- 判据：**"这次简单点"只允许减少取证广度，不允许减少"谁来判、判多严"**——降档降的是工作量，不是把关。
## r701B 下沉：每个数字都要标"证据基座"，聚合时不许悄悄换基座（来源：GitHub `JuliusBrussee/caveman`·`docs/technical/accounting-and-evidence.md` 3,891B + `docs/HONEST-NUMBERS.md` 7,306B，2026-11-08 实拉，2115 文件全树）

- **七档基座，各答不同问题，不许共用一个标签**：
  - `measured` 本地或 provider 机制直接数出来的 —— **不等于可计费、也不等于因果**；
  - `inferred` 用本地模型/tokenizer/假设估出来的 —— **不等于服务商确认的用量**；
  - `provider_reported` 服务商 usage 字段返回的 —— **不等于对过账**；
  - `benchmark_counterfactual` 受控变体之间的差 —— **不等于生产节省**；
  - `observed` 线上前后相关 —— **不等于证明是这次改动造成**；
  - `verified` 过了某个点名且被强制执行的核验方法 —— **不等于普适质量或未来同样省**；
  - `unpriced` 没有可用的公开价格 —— **不等于真实成本为零**。
- **报数规则**：数值旁边必须写基座；**同一个数在聚合过程中不许换基座**；缺 provider usage 字段时**不许用本地估计顶替**；"文件大小不是计费 token"；未知价格输出 0 时必须同时标 `unpriced`，**不让 0 冒充免费**。
- **估计值不许升级时间基座**：按天估的数，除非每天都测并声明这是外推，**不许改口成"每月"**。
- **省 token 的结论要"原始配对 + 质量复核"双证**：只报输出变短不证明语义等价；只报压缩比例不证明内容没坏；基准报告必须写清 fixtures 与哈希、命令与代码版本、计数来源、基线/变体定义、质量与不变量检查、失败与排除项。
- 判据：**一个数字的可信度=它自带的那行"怎么来的"**；没有基座的百分比，只能当宣传语。
## r701C 下沉：回答前先给"深度档位"和 token 估算，让用户挑，而不是猜（来源：GitHub `affaan-m/ECC`·`skills/token-budget-advisor/SKILL.md` 5,740B，2026-11-08 实拉，6449 文件全树）

- **先报长度，再动笔**：把回答深度拆成 25% / 50% / 75% / 100% 四档，**在回答前**给出每档的 token 估算，让用户选——用户要的是"够用"，不是"最长"。
- **输入侧估算口径**：散文按 `词数 × 1.3`；代码或多代码块按 `字符数 / 4`；混合内容按主导类型选一条，别来回换。
- **输出侧按复杂度给区间**，不拍单点：简单事实 3–8×、中等解释 8–20×、带上下文改代码 10–25×、多部分分析/对比/架构 15–40×、创作类 10–30×；区间上限受模型输出上限约束。
- **同会话已选档位就静默沿用**，不再反复问；答案本来只有一行时不要弹选择。
- 判据：**深度是用户的选项，不是模型的默认**——不问就按最全写，是成本浪费；问了再写，返工最少。
## r702B 下沉：并行扇出会乘掉共享预算；墙钟预算必须能中断执行体（来源：同仓 `docs/solutions/logic-errors/comparison-subruns-multiply-shared-ytdlp-budget.md` 5,604B + `non-daemon-executor-threads-defeat-wall-clock-budget.md` 11,690B，2026-11-08 实拉）

- **共享预算不切分＝按扇出数乘以消耗**：`X vs Y vs Z` 并行跑三个子任务，每个子任务都按"单任务额度"去申请同一个通道闸门（本例两个通道位），排队总时长必然超过每条泳道的固定等待上限 → 三条全报超时，而工具本身是健康的。
- **修法是记账不是调参**：把总预算按扇出数**显式切分**（或按优先级发额度、做剩余额度池），子任务只能花自己那一份；**调大单泳道等待只会把整轮跑挂**（外层还有更短的硬超时）。
- **墙钟上限只约束"答案"不约束"进程"＝假预算**：`as_completed(timeout=...)` 到点返回控制流，但非守护工作线程仍在跑，解释器退出时会 join 它们，一个卡住的子任务能把整个进程无限拖住；`shutdown(wait=False, cancel_futures=True)` 只能取消未启动的 future。
- **要让预算真生效，二选一**：执行体可取消/守护化，或把剩余预算传进执行体（每次外部调用都按"还剩多少"设超时）。
- 判据：**预算必须同时约束答案与进程**——只到点返回、进程不退出，就是装饰性预算。

## r710A · CI 上下文｜有效窗口、规则预算与隔离的缓存账（2026-11-08 实拉）

> 来源（≥2 独立域交叉，一手 WebFetch 全文逐串）：`dotex.org/epic/meta-programming/context-engineering`（2026-11-08 WebFetch 全文，Chroma / Paulsen / arXiv 2602.11988 / 多 agent cache tax 一手命中）；`www.anthropic.com/engineering/effective-context-engineering-for-ai-agents`（2026-11-08 WebFetch 全文，just-in-time / hybrid / compaction 调优逐字）；`research.trychroma.com/context-rot`（Hong et al. 2025-07-14，经 `ai-solutions.wiki/glossary/context-rot` + `lyzr.ai/blog/context-rot` 两独立域交叉）；`idam.ai/blog/context-engineering`（三原语分工交叉）。
> 判非（已落、不重复）：`Context rot 四因 Poisoning/Distraction/Confusion/Clash` 已在 `defaults/wb-context-compressor/KB:2009`；`artifact trail integrity + 结构化分节摘要 + tokens-per-task` 已在 `engineering/wb-execute-discipline/SKILL.md:1231-1233`；`tool-result clearing / keep-verbatim zones / 先召回后精度` 已在 `wb-context-compressor/SKILL.md:1602`、`KB:1905/2021/3964`；`NoLiMa / 长上下文评测现实` 已在 `wb-context-compressor/KB:3855`；`lost-in-the-middle / 关键放首尾` 已在本技能 §学习轮条目归档。以上均为豆包自留地或本库既有条目，本轮 0 重复落地。

### r710A-1 有效上下文窗口是「任务复杂度的函数」，不是「模型标称容量」；退化是静默的
- **原文**（dotex 引 Paulsen《Maximum Effective Context Window》）：「A separate paper that year (Paulsen's work on the Maximum Effective Context Window) showed the collapse is task-dependent: **simple retrieval tolerates a few thousand tokens, but complex operations like sorting or summarization break down at 400-1200**.」；同页实测「**Opus 4.6 started ignoring instructions at roughly 40% context fill. Not with an error. Just silently skipping rules set an hour earlier.** A task that passed in a fresh session would fail mid-context with no signal. **That silence is the dangerous part.**」；结论「**Architect so hitting the limit fails loudly, not quietly.**」。Chroma 18 前沿模型 10K→100K token 准确率掉 **20–50%**，且「The context windows were nowhere near full」（`neuroscaleengineering.com` / `ai-solutions.wiki` 两域同值交叉）。
- **判据**：① **预算口径错在把最弱任务当通用值**——同一模型检索类能扛几千 token、排序/摘要类 400–1200 就崩；拿 200K / 1M 标称窗口做预算，等于默认所有任务都是最耐长的那一类 ⇒ 长任务开工先问「本轮最重的操作是哪一类」，按它测有效窗口，不按规格表。② 与既有 `lost-in-the-middle`（位置维：信息放首尾）分工：那条管「放哪」，本条管**任务维**（窗口随操作复杂度收缩）与**可观测维**（何时算到顶）。③ **退化没有报错**：40% 填充就开始静默跳过一小时前设的规则，同一任务新会话过、中途失败且无信号 ⇒ 预算机制必须**显式响**（软阈值即告警/触发压缩/报「已降级」），绝不能等模型自己报错；把「没报错」当「还在遵守」是最危险的读法。④ Compression 触发点本身也是开口问题：Claude Code 默认 70–80% 填充才压，而实测 40% 已开始失效 ⇒ 这段「规则已不可靠、压缩未启动」的窗口要在架构里显式补一道探测，不能靠默认值。
- **提升层**：上下文预算 / 可观测性。触发词：Maximum Effective Context Window、400-1200、task-dependent collapse、40% context fill、silently skipping、fails loudly not quietly、标称窗口不等于有效窗口、压缩触发带。

### r710A-2 规则上限是「条数」不是「行数」；必须每次成立的约束要外移到确定性 hook
- **原文**（dotex 回读 arXiv 2602.11988 AGENTS.md 论文）：「An early reading of the AGENTS.md paper claimed a measured "cliff" past 500 lines. **Read firsthand, the paper says no such thing.** What it actually found is sharper: **LLM-generated context files produce no significant change in success rates (p=.87) while adding roughly 20% cost, and file length has no measurable effect on outcomes at all.**」；「The real ceiling is a **rule budget, not a line count**. A model reliably tracks **on the order of 200 rules** at once, and the system prompt already spends about **50** of them. Past that, and **independent of file length, adherence to context-file rules sits around 70%**.」；「if a rule must hold every time ("never push to main," "always run tests before commit"), **a context file is the wrong place for it. That's a hook. The context file is advisory; hooks are deterministic.**」；「**Rule retirement matters as much as rule addition.**」
- **判据**：① **二手结论先回原文核**——被广传的「500 行悬崖」一手读回是「行数对结果无可测影响、自动生成文件成功率 p=.87 无显著变化但成本 +20%」；照着传闻去做「压行数」是优化错了对象（与 TI 因果层「结论正确不反推论证成立」同构）。② **真正的天花板是规则条数**（~200，其中 system prompt 已占 ~50），超出后遵守率约 70% 且与文件长度无关 ⇒ 治理动作是**退休/合并规则**，不是把 200 行改写成 100 行；「规则文件行数上限」这类纪律要标注它管的是可读性还是遵守率，别混。③ **按「是否必须每次成立」分两处放**：advisory 的偏好/风格进 context file，确定性约束（禁强推、提交前跑测试、危险动作拦截）进 hook ⇒ 把硬性红线写在建议性文件里，等于接受 70% 遵守率。④ 规则增退役要成对：加一条就问哪条可退，否则规则库存量单调增长、遵守率单调下降。
- **提升层**：规则治理 / 工作流。触发词：rule budget not line count、200 rules、p=.87、adherence 70%、context file advisory、hooks are deterministic、rule retirement、回原文核二手结论。

### r710A-3 多 agent 隔离自带 cache tax；共享上下文应落成文件而不是每会话重发
- **原文**（dotex）：「Each subagent runs as a separate API session. Even when every worker carries an identical system prompt, **there's no shared cache across sessions**. ... In one measured pipeline: **14 subagents, 700K tokens of cache creation, 0 tokens of cache reads**.」；「The TTL is **5 minutes**.」；「**Model switches are full misses because the cache key includes the model identifier.** Switch from Sonnet to Opus mid-pipeline and every cached prompt becomes invalid.」；scout cache「reading the codebase once ... **The cache key is the git hash**, so it invalidates automatically when code changes」；「A worker ... runs on about **15K tokens**. Passing the full scout report instead costs **67K**. Across 14 workers, that's a **4.5×** difference in input tokens.」。
- **判据**：① **隔离与缓存复用是取舍，不是免费叠加**——按 session 隔离的子 agent 各自建缓存、互不共享，扇出越大 `cache_create` 越接近纯浪费（700K 建 / 0 读）⇒ 任何「多 agent 更省」的断言，先报 cache read 命中数再谈。② **扇出时机是缓存参数**：并发子 agent 要贴近 5 分钟 TTL 窗口起跑才可能重叠命中；顺序管线别每会话重发同一份 system prompt，改成共享上下文落成文件跨 session 传递。③ **换模型 = 缓存键失效**（键含 model id）⇒ 分级路由「便宜档做粗活、强档做细活」之前要算「跨档交接把缓存预算清零」这笔账，否则省下的推理费被缓存重建吃掉。④ **读一次用多次**的可复用形态：单次探查写成结构化报告、以 git hash 为 key 自动失效，后续 worker 读报告而非重读源码（15K vs 67K、14 workers 4.5×）；代价是快照陈旧，改共享文件的管线须显式协调。⑤ 与既有 §回收有自身成本 / 缓存命中率当 uptime 监控 分工：那两条管「清理与监控」，本条管**隔离拓扑对缓存命中率的结构性影响**。
- **提升层**：token 治理 / 编排。触发词：multi-agent cache tax、14 subagents 700K create 0 read、TTL 5 分钟、cache key 含 model id、scout cache、git hash 失效、15K vs 67K 4.5×、共享上下文落成文件。


## r715 学习轮 · 提示缓存的「机制层与诊断层」（2026-11-08 实拉，r715B，3 独点）

> 与既有条目的**分工声明（判重结论）**：本仓 KB 已覆盖缓存的**布局层**（不可变前缀 / 静态前置动态后置 / Relocation Trick）、**运维层**（命中率当 uptime 监控 / KV 亲和性 / 工具集稳定性）与 **Anthropic 定价**（1.25x write / 1024 min / 5min TTL，见 §缓存定价实证）。本节只取全库 0 命中的**机制层（缓存键究竟由什么构成、何时能写）与诊断层（三档计费如何反推断点位置）**，不重复布局与运维建议。来源：OpenAI 官方 `platform.openai.com/docs/guides/prompt-caching` 逐字正文（WebSearch 返回；WebFetch 被 Cloudflare 拦截，**如实登记不冒充一手 fetch**）+ `openai.com/index/api-prompt-caching/` 2024 首发公告 + `aiwiki.ai/wiki/prompt_caching` 厂商对照表（2026-10-30）+ `intuitionlabs.ai/pdfs/llm-prompt-caching-cost-savings.pdf`（2026-09 五家定价表），4 独立域交叉。

- **r715B-1 缓存键是「渲染后完整前缀」，不是你写下的提示词**：官方逐字 `OpenAI caches the model's full rendered context including OpenAI-provided instructions, developer messages, tool definitions, and conversation history` 与 `Cache reuse requires the entire rendered prefix to match`；会改变缓存前缀的**隐式设置清单**＝`model` / `tools`（名称、描述、schema、**顺序**）/ `parallel_tool_calls` / `text.format`（Structured Outputs schema）/ `reasoning.effort` / `text.verbosity` / `context_management`（Compaction 会从第一个被替换的 token 起阻断复用）。⇒ 判据：排查「提示词没改却 miss」先查这些**不可见的渲染层**，不是只比对自己写的文本；「改了请求」也**不等于**丢弃已有条目，关键看后续请求能否找到可匹配断点。全库 `full rendered context` / `rendered prefix` / `context_management` / `reasoning.effort` 均 0 命中。
- **r715B-2 最小可缓存长度按模型档位分裂，且隐藏内容不计入**：官方 `The minimum cacheable prompt length is 1,024 tokens for GPT-5.6 and later and 2,048 tokens for models older than GPT-5.6`、`Tokens in the OpenAI-provided hidden system content do not count toward this minimum`；旧公告 `the API caches the longest prefix ... starting at 1,024 tokens and increasing in 128-token increments` / `Caches are typically cleared after 5-10 minutes of inactivity and are always removed within one hour`；厂商对照（aiwiki 2026-10-30）：Anthropic 512–4,096（依模型）/ 5min 默认命中免费刷新，Gemini 2,048（2.5）或 4,096（3 系），DeepSeek 以 64 token 为存储单元。⇒ 判据：① **「请求总长够」不等于「可缓存前缀够」**——整体超阈值但稳定前缀不足仍 `cached_tokens=0`；同一应用跨模型升级会**静默改变可缓存性**，参数族必须按型号与日期标注，不能抄旧文档。② 隐藏 system 免费但不计入门槛，别把它算进「我前缀已经够长」。全库 `minimum cacheable` / `128-token` / `cached_tokens` / `prompt_cache_key` 均 0 命中。
- **r715B-3 三档计费 + 断点回溯契约 + 排障三信号**：官方 `cache writes cost 1.25× the standard, uncached input-token rate` / `subsequent reads cost only 0.1×` / 既未读又未写按原价；写一次全复用一次 `1.35×` vs 不缓存 `2×`，十次请求一写九读 `2.15×` vs `10×`；`Each request can create up to four cache writes`，读取时 `considers up to the latest 50 breakpoints` 并复用**最长**匹配前缀；`prompt_cache_options.ttl` 唯一支持值 `30m`，从写入或最近复用起算、**复用刷新不另收写费**。官方排障三条：`cached_tokens is zero` → 查断点前是否 ≥1,024 token 且 `prompt_cache_key` 一致；`Cache writes repeat on every request` → 查时间戳 / 变化的用户输入 / 工具历史是否落在断点**之前**，把显式断点移到稳定前缀末尾；`Cache hits decrease at higher request volumes` → 每个 key 保持约 `15 requests per minute`、用稳定确定性 key 分流。⇒ 判据：**缓存不是「开一次就永久生效」**，写入成本会重复发生；`cache_write_tokens` 高而 `cached_tokens` 低是可机检的「断点位置错」信号，不是模型或网络问题。与既有 §缓存定价实证（Anthropic 1.25x）分工：那条报单价，本条给**成本恒等式、三档分类与失效诊断**。

**提升层**：工具（运行时缓存机制）/ 工作流（成本排障）。触发词：full rendered context、缓存前缀设置清单、minimum cacheable length、1024/2048 按型号分裂、128-token 增量、隐藏 system 不计入、1.25x/0.1x 三档、1.35x vs 2x、四个断点、50 断点回溯、30m TTL 复用刷新、cached_tokens 为零、cache_write_tokens 高、15 rpm per key。

## §r9026 · 诊断日志打标：一个前缀换一次全量清理（来源：mattpocock/skills·diagnosing-bugs Phase 4/6，2026-11-18 实拉）

- **每条临时调试日志带唯一前缀**（如 `[DEBUG-a4f2]`）：收尾一条 `grep -n '[DEBUG-a4f2]'` 就能全清；无标日志会永久留在代码里，成为下一轮的噪声。
- **禁止"全量日志再 grep"**：那是把上下文成本转嫁给未来的自己——**日志是给人看的证据，不是给模型看的原文**。
- **只引带信号的行**：抓包/堆栈只贴出那几行关键帧，其余折叠；需要全文时给文件路径而不是贴进对话。
- **判据**：**一次调试的净成本 = 读的量 + 留在代码里的残留**；打标同时压这两项。
## §r9025 · 脚本当黑盒：先 `--help`，别读源码（来源：anthropics/skills·webapp-testing，2026-11-18 实拉）

- **大脚本先用后读**：`--help` 看用法 → 直接调用；只有确认需要定制才打开源码。**读一个千行脚本等于把上下文烧掉一截，而它本来设计成被调用而不是被吸收。**
- **同一条规则适用于技能自带的 `scripts/`**：把它当外部工具，用参数和输出沟通。
- **判据**：**上下文只装"决策所需"，不装"实现细节"**；源码是排障时的最后一手，不是入口。

## §r9024 · §"90% 视觉 + 10% 文字"：文字是元素，不是段落
来源：GitHub `anthropics/skills`·`skills/canvas-design/SKILL.md`（2026-11-18 实拉）

- **先写视觉哲学，再上画布**：给这场表达命名，用 4–6 段只谈空间/形/色/材质/尺度/节奏/构图/层级；哲学里不写文案、不写版式、不点名主题。主题作为"不外露的引用"织进形式——内行认得，外行只觉得好看。
- **文字占比是判据**：一旦成段，视觉就退化成背景；只留关键短语，字体要参与构图而不是排在图上。
- **精修第二遍只做减法**：不加新图形、不加新滤镜、不加新层级；直觉想"再画一个新东西"时停手，改问"怎么让已经有的更像成品"。
- **边界优先于创意**：所有元素在画布内、不重叠、留安全边距；出画与压字是执行失误，不是风格。
- **省话写法**：先给一句运动名 + 三条视觉规则（空间/色/字），比写十行版式描述更短也更能被正确执行。

## §r9023 · r959B · 上下文与成本口径六条：工具结果上限随窗口分档并受 30% 份额护栏 · 图像先降采样再发 · 分母未知就不猜 · meter 用上次 run 的预算 · 小写 memory.md 永不注入 · 压缩后 AGENTS 摘要须显式 opt-in（来源：OpenClaw 官方《Token use and costs》`docs.openclaw.ai/reference/token-use.md` 18,754 B / `3bd7d02549fd`，2026-11-19 实拉；本文件 §r728C 已覆盖"中断不计/total≠窗口/分档费率"，本轮只取未覆盖的分档上限、降采样、分母、meter、注入例外、压缩 opt-in）

- **（r959B-1）单条工具结果上限随有效窗口分档，另有"30% 窗口"的运行时份额护栏，字符预算还是加权估计**：实时工具结果 cap 由**有效模型上下文窗口**推导——**低于 100K tokens 用 16,000 字符，100K+ 用 32,000，200K+ 用 64,000**；运行时 context-share guard 再叠加一道：**单条工具结果不得超过上下文窗口的 30%**。而且这些文本预算用的是**保守的加权字符估算，不只是 UTF-16 长度**——**Tangut、契丹小字、女书与其它补充 CJK 脚本同权：每码点 16 个 budget 字符（约 4 个估算 token）**；这不改 provider 报的 token 用量。→ 判据：**工具结果预算按"窗口比例 + 单一工具份额"两级设**，只设一个绝对字节数，换大窗口就浪费、换小窗口就截断。**提升层**：工具/工作流。
- **（r959B-2）图片在发给 provider 之前先降采样，默认 1200px**：OpenClaw 会**先缩放转录与工具图片**再调 provider，`agents.defaults.imageMaxDimensionPx` **默认 1200**：调低省 vision token 与负载体积，调高保留更多细节（OCR/UI 密集截图需要）。→ 判据：**"看不清再加分辨率"是成本开关，不是画质偏好**；无脑原图直传等于用 token 买用不上的像素。**提升层**：工具。
- **（r959B-3）上下文分母未知时显示 `?`/null，绝不借通用窗口或别的模型容量**：status、`/context` 报告与会话列表**用选中模型被发现的能力 + 配置上限**；**若当前元数据与匹配的已验证预算都没有，分母就是 `?`（会话列表 JSON 里是 `null`）**——报告**不拿通用回退窗口或另一个模型的容量来填**。对**可选窗口**的模型，`/status` 与 `session_status` 用**选中的窗口或目录默认窗口**，**不是模型更大的标量容量**；活跃回退模型同理，**更小的运行时 cap 优先**。→ 判据：**"不知道"要显示成不知道**；编一个分母会让所有占用百分比都变成假精确。**提升层**：工具/可复用 Skill。
- **（r959B-4）上下文仪表用"上次 run 的 prompt budget"，跨模型或 cap 变更后先退回"Context window"**：Control UI 的 context meter **在上次 run 的 prompt budget 仍匹配选中模型与有效 cap 时**才用它；这个 budget **预留了运行时压缩储备**，标签明确写 **Prompt budget (last run)**——**它是估计值，越过它可能触发工具结果削减或压缩**。**一旦模型或上下文 cap 改变，meter 显示 Context window，直到新的 run 给出匹配估计**；**若选中模型容量未知，meter 干脆不显示占用**，而不是借 agent 默认模型的容量（provider plan 的可用额度仍显示）。**陈旧 token 总数保持"近似"且不触发上下文告警**。→ 判据：**估计值必须自带标签与失效条件**；把"上次的预算"当"本次的硬上限"，会在换模型后误判爆窗。**提升层**：工具/工作流。
- **（r959B-5）引导注入有明确的例外集：小写 `memory.md` 永不注入，日常记忆走工具，`/new` 才有一次性 startup 块**：常规 bootstrap 注入 `AGENTS.md`/`SOUL.md`/`IDENTITY.md`/`USER.md`/`BOOTSTRAP.md`/`MEMORY.md`（存在时）。例外四条：**小写根 `memory.md` 永不注入**——它只是 `openclaw doctor --fix` 的**遗留修复输入**，会被迁移进 `MEMORY.md`；**`memory/*.md` 日常文件不属于常规 bootstrap**，普通回合只经 memory 工具按需读取；**reset/startup 模型运行可用 `agents.defaults.startupContext` 一次性前置最近的 daily memory**（只对首轮）；**native Codex 在该工作区有 memory 工具时不下发原始 `MEMORY.md`**，只给 parent-local 请求指令里的小指针、按需调工具——**工具被禁用、memory search 不可用、或活跃工作区与 agent 记忆工作区不同时，回退到常规有界注入**。→ 判据：**"记忆文件"与"注入内容"不是一回事**；把日常笔记塞进每次 prompt，等于用固定成本买偶尔才用的信息。**提升层**：工作流/工具。
- **（r959B-6）压缩后回填 AGENTS.md 摘要必须显式 opt-in，且另有字符上限**：**post-compaction 的 `AGENTS.md` 摘要需要显式开启 `agents.defaults.compaction.postCompactionSections`** 才会发生；回填量另受 `agents.defaults.contextLimits.postCompactionMaxChars` 限制（与 `memoryGetMaxChars` 同属运行时片段预算，**独立于 bootstrap 上限、startup 上限、skills prompt 上限**）。插件要追加别的上下文走 `before_prompt_build`。→ 判据：**压缩后的"规则回填"要按开关 + 预算两件套配**；默认开或默认大，都会让压缩省下的空间被规则摘要吃回去。**提升层**：工具/工作流。

## §r9022 · r971C · Code Mode 六条：控制工具面替全量 schema · 溢出降级只留必填 · `store/load` 跨单元续存 · 执行器不可用即失败不降级 · Node 不是安全边界 · 沙箱不搬代码单元（来源：OpenClaw 官方《Code Mode》`docs.openclaw.ai/tools/code-mode` 14,851 B / `2a90aee40e74` +《Code Mode executors》11,514 B / `189e827b8936`，2026-11-19 实拉）

- **（r971C-1）Code Mode 把"全量工具 schema"换成"控制工具 + 有界快速索引"：模型只见 `exec`、`wait`、`message` 与无法过 JSON 桥的直连工具；索引只带最终可调名、紧凑入参提示与已声明出参提示，省掉描述、完整 schema 与 MCP 条目**：**启用后模型不再看到每个启用的工具 schema，而是看到 `exec`、`wait` 以及任何结构化结果无法穿过仅 JSON 的来宾桥的直连工具；模型写一小段 JavaScript 去搜索、描述与调用隐藏工具目录**；**每次运行的提示带一份有界快速索引：最终可调名、紧凑入参提示、可信工具提供输出 schema 时的紧凑出参提示；它省略描述、完整 schema、MCP 条目与溢出条目；可调的 `catalog.search(...)` 结果是兜底**。→ 判据：**"少给 schema"比"少写提示词"省得更多**；工具越多，全量 schema 的固定成本越高。**提升层**：工具/工作流。
- **（r971C-2）索引溢出时的降级是确定性的：只显示必填参数（每一层都如此），丢弃可选参数的对象以 `...` 结尾，必填类型必要时进一步缩写；校验细节仍在 `describe()` 的完整 schema 里，提示不改校验与输出契约**：**某条提示超出预算时只显示必填参数，每一层都这样，且每个丢掉了可选参数的对象以 `...` 结尾；必填类型必要时进一步缩短；其余校验细节保留在经 `describe()` 可得的完整 schema 中；这些提示不改变工具校验或输出契约**；**核心文件与 shell 工具的签名稳居有界索引最前，其后才是带出参提示的工具，因此目录增长不会把它们藏起来；索引跟随稳定提示前缀，目录变化不重写 `exec` schema**。→ 判据：**压缩要保"必填"这条底线**；把必填也压掉，模型就只能瞎猜参数。**提升层**：工具/工作流。
- **（r971C-3）`exec` 每个单元一个全新 JS 上下文、变量函数导入都不跨单元；要跨单元/跨轮保留小 JSON 得显式 `store(key,value)`/`load(key)`（同会话含重启）**：**`exec` 在一个全新 JavaScript 上下文中启动一个 Code Mode 单元并返回一个结果；变量、函数与导入从不跨单元携带；`await store(key, value)` 与 `await load(key)` 在同一会话内跨单元与跨轮保留小 JSON 值，包括重启之后**；**输入代码是模型生成的，必须当作敌意代码对待**。→ 判据：**"上下文不续存"要写进契约**；靠猜变量还在，会得到难查的空值错误。**提升层**：工具/工作流。
- **（r971C-4）Code Mode 开启但执行器不可用时运行直接失败，绝不静默退回"全量直连工具暴露"；要"紧凑目录+结构化检索"而不要 JS 单元时用 Tool Search**：**没有兜底：若 Code Mode 已启用但所选执行器不可用，运行会失败，而不是静默回退到宽泛的直连工具暴露**；**对启用工具目录很大的 agent，或需要在回答前搜索、组合、调用多个工具的工作流最有用；小目录或不能可靠写短程序的模型保留直连暴露；想要紧凑目录但偏好结构化的 search/describe/call 控制而非 JavaScript 单元时，用 Tool Search**。→ 判据：**省 token 的开关不能带"悄悄变贵"的暗门**；失败要显式失败，否则成本与安全假设一起失效。**提升层**：工具/工作流。
- **（r971C-5）执行器二选一：Node 默认但 `node:vm` **不是安全边界**（共享 Gateway 进程 OS 权限）；QuickJS 是加固的 WASM 来宾；两者都经同一工具桥，策略/审批/钩子/会话归属仍归 Gateway**：**Code Mode 默认用 Node；需要加固来宾隔离时选 QuickJS；两者跑同样的纯 JavaScript 单元、同样的类型化工具发现、同样的 `exec`/`wait`**；**Node 的 `node:vm` 不是安全边界：worker 把来宾计算移出 Gateway 事件循环，但它共享 Gateway 进程的操作系统权限——把 Node Code Mode 当作可信宿主执行**；**QuickJS 提供无环境宿主访问的独立 WASM 来宾；若工具策略授予，它仍可调用强大工具；无论哪个执行器，经 Code Mode 工具桥的调用都保留 OpenClaw 常规策略、审批、钩子与会话归属**。→ 判据：**"隔离"要指名隔离的是什么**；把 worker 线程当沙箱，等于把宿主权限借给了不可信代码。**提升层**：治理/工具。
- **（r971C-6）会话沙箱不把 Code Mode 单元搬进沙箱：沙箱会话里的单元在 Node 下仍在 Gateway 进程执行；不可信的人能起会话时应选 QuickJS；显式选 quickjs 会激活内置插件（即使 plugins.enabled=false 或 allow 列表未含），但显式 deny 仍阻断**：**会话沙箱不会把 Code Mode 单元移进沙箱；Node 执行器下，来自沙箱会话的单元（包括由要求沙箱的角色创建的）仍在 Gateway 进程里跑**；**在不可信的人可以在内置运行时起会话的 Gateway 上使用 QuickJS**；**显式选择执行器会激活这个内置运行时，即使 `plugins.enabled` 为 `false` 或限制性 `plugins.allow` 未列它；它不启用其他插件；显式 `plugins.deny` 条目或 `plugins.entries.code-mode-quickjs.enabled: false` 仍会阻断**。→ 判据：**"会话被沙箱"不等于"这段代码被沙箱"**；两层隔离要分别声明。**提升层**：治理/工具。

## §r9021 · r972A · Tool Search 六条：两模式非默认更省 · 目录 18,000 字符与缓存边界 · MCP 目录 96/4,096 有界降级 · 选择器是呈现非授权 · 客户端工具不入目录 · 无效参数有界诊断与"宁缺残页不误导"（来源：OpenClaw 官方《Tool Search》`docs.openclaw.ai/tools/tool-search` 34,861 B / `17e795e84dbf`，2026-11-19 实拉）

- **（r972A-1）Tool Search 有两种模型面模式，且"压缩不一定更便宜"：目录很小或额外发现轮次抵消了初始节省时，直接 schema 反而划算——该关就关**：**`tools` 是 `tools.toolSearch` 未设、为 `true`、或对象未带 mode 时的默认：暴露 `tool_search`、`tool_describe`、`dispatch_action` 三个普通结构化工具，外加能力目录与直连工具；`directory` 暴露同样三个控制再加一份有界、缓存稳定的提示目录**；**压缩并非总是更便宜：小目录会多出 schema 开销，额外的发现轮次也会抵消初始载荷节省；当直接 schema 更适合你的工作负载时设 `tools.toolSearch: false`**。→ 判据：**省 token 的机制要带"何时不该开"的判据**；只讲收益不讲反转点，等于鼓励无脑开启。**提升层**：工具/工作流。
- **（r972A-2）能力目录的预算与缓存纪律：按工具名排序、上限 18,000 字符、由"已过策略过滤"的目录构建；未变快照复用已渲染目录并置于系统提示缓存边界之上；用户消息、每轮工具猜测、会话标识、不可信 MCP/客户端元数据都不得进入目录**：**能力目录按工具名排序、限制 18,000 字符、从已过策略过滤的目录构建；OpenClaw 对未变的目录快照复用已渲染目录，并把它放在系统提示缓存边界之上；用户消息、每轮工具猜测、会话标识与不可信的 MCP 或客户端元数据都不进入目录**；**授权目录变化时，OpenClaw 为新快照构建新目录；提示钩子的 `toolsAllow` 限制在最终提示提交前生效，只通告剩余目录，不重跑钩子也不改写更早的轮次**。→ 判据：**进提示的东西要有位置（缓存边界之上）与预算（字符数）**；把每轮易变内容塞进目录，缓存每轮都碎。**提升层**：工具/工作流。
- **（r972A-3）MCP 工具目录写在 `tool_search` 描述尾部，且有四重有界：精确 catalog ID + 不可信标注、名字白名单 ≤128 字符、描述一行 ≤96 字符（NFKC + 去控制/不可见/双向覆盖/私用字符与反引号）、总预算 4,096 UTF-8 字节≈1,000 token**：**当目录含被延迟的 MCP 工具时，`tool_search` 描述以一份它们的目录结尾**；**名字只在使用安全标识字符 `A-Z a-z 0-9 _ . : -` 且不超过 128 字符时才列出，其他名字计入每服务器一行**；**描述压成一行、最多 96 字符；OpenClaw 做 Unicode NFKC 归一化，去掉控制、不可见格式、双向覆盖与私用字符，去掉反引号，并折叠空白与换行——因此描述不能另起一行或模仿标题与页脚**；**目录限制 4,096 UTF-8 字节，约 1,000 token**。→ 判据：**"服务端给的元数据"必须按不可信渲染处理**；不做字符类与长度清洗，工具描述就是注入位。**提升层**：工具/治理。
- **（r972A-4）选择的降级顺序是确定的：装不下先丢描述保名字，再按服务器折成计行（工具最多的服务器先），最后把剩余服务器并入一行；服务器绝不静默消失，省略名字时结尾指回 `tool_search`**：**行装不下时，OpenClaw 先丢描述保名字；名字仍装不下时，工具最多的服务器变成计行，如 `- github server: 40 tools, names omitted`；连计行都装不下时，剩余服务器并入最后一行的计数；服务器绝不会被静默省略，省略名字时有一行结尾指向 `tool_search`**。→ 判据：**溢出时保"可发现"而不是保"好看"**；静默丢服务器，模型会以为能力不存在。**提升层**：工具/工作流。
- **（r972A-5）`include`/`exclude` 选择器：字段内 AND、列表间 OR、排除永远优先；`source` 取 openclaw/mcp/client，MCP 来源不从名字前缀推断；`name` 做既有归一化（去空白、小写、`bash`→`exec`）且只支持 `*` 通配、无正则；选择器是呈现控制不是授权；同名工具被拆到两侧时用精确 catalog ID，裸名调用被拒**：**每个选择器必须含 `source`、`name` 或两者；空选择器、空白名字、不支持的来源与未知字段被拒**；**一个选择器内的字段是 AND，一个列表内的选择器是 OR；排除永远优先于包含**；**这些是呈现控制，不是授权：allow/deny、沙箱、provider 与会话限制仍在目录选择前生效**；**若选择器把同名工具拆到直连与被延迟两面，用被延迟工具的精确 catalog ID；它的裸名不会被列为唯一可调，仅按名的目录调用会被拒绝而不是选到另一个属主**。→ 判据：**过滤要写清"不改变权限"**；否则一次 include 就会被误当成授权。**提升层**：治理/工具。
- **（r972A-6）客户端工具刻意不进 MCP 目录——它们每次请求都可能变，列进去会让 `tool_search` 描述乃至缓存前缀每轮变；目录每轮开头重建，`tools/list_changed` 下一轮生效；失败/超时的服务器当轮既不在目录也不在 `tool_search`，后台重试后再列出；无效参数诊断有界且密钥脱敏**：**客户端提供的工具不列出——它们可能每次请求都变，列出会让 `tool_search` 描述、进而让缓存提示前缀每请求都变**；**目录在每轮开始时重建，因此服务器的 `tools/list_changed` 更新在下一轮生效；某服务器失败或超时，当轮既不在目录也不在 `tool_search`；OpenClaw 重试该服务器，后续轮在其连接后列出工具**；**OpenClaw 自有工具的无效参数会带上可渲染的有界期望输入签名，并在被拒字段处附上收到的类型；短标量预览可暴露序列化错误，如 `"10"` 而非 `10`；敏感字段与已注册密钥脱敏，任意文本与容器内容不予展示；诊断有界，且无效参数仍在目标工具执行前失败**。→ 判据：**缓存稳定性优先于信息完整**；把易变项放进缓存前缀，省下的 token 会被每轮失效吃掉。**提升层**：工具/工作流。

## §r9020 · r975B2 · 前瞻记忆省上下文六条：把"该记得的事"移出常驻上下文 · 匹配零模型调用 · 候选扫描设上限 · 触发预算保守 · 无活跃即零维护 · 取消是持久状态（来源：OpenClaw 官方《Standing intents》`docs.openclaw.ai/concepts/standing-intents.md` 7,042 B / `f5e4f1c3989b`，2026-11-20 实拉）

- **（r975B2-1）前瞻记忆存库、不存上下文：条件式未来指令（"提到发布候选时提醒我核对回滚负责人"）存进拥有 agent 的 SQLite，在合规交互回复前检查；命中时主回复只收到一个**有界隐藏上下文块**（如 `Standing intent (created 2026-07-27): Confirm the rollback owner.`）**：立一个 standing intent 是事件条件式指令，存于拥有 agent 的 SQLite，在合规交互回复前检查；命中时主回复收到一个有界隐藏上下文块**。→ 判据：**常驻上下文只放"现在要用"的**；把几十条待办常驻提示，等于每轮都为不用的事付费。**提升层**：上下文/工具。
- **（r975B2-2）匹配路径不调模型：规则式 FTS 关键词预过滤，比较文本小写并 NFC 归一化，且**不改**存储描述与注入文本；候选只在"某一触发条目的每个词都命中"时才烧；命中后再同步复核频道/发送者作用域、过期、冷却、火力预算**：**在合规用户回合，OpenClaw 对已武装的 intent 做规则式 FTS 关键词预过滤；比较文本小写化并 NFC 归一化，不改变存储的描述或注入文本；一个触发词以整词出现才匹配；仅当至少一个已配置触发条目中每个词都命中时候选才烧；随后在同步事务里用权威 SQLite 行复核频道作用域、发送者作用域、过期、冷却与火力预算**。→ 判据：**"要不要提醒"这类判定优先用零成本规则**；每轮上模型判断触发，成本随轮数线性上涨。**提升层**：工具/上下文。
- **（r975B2-3）候选扫描有硬上限：每回合至多 256 个作用域内候选，防止嘈杂触发集拖慢回复路径；含 CJK 的回合在索引扫描后追字面候选并**共享**该上限，已有整词匹配优先**：**匹配每回合至多扫描 256 个作用域内候选，使嘈杂触发集不能拖慢回复路径；含 CJK 的回合在索引扫描后做字面候选扫描并共享该上限，因此既有整词匹配保持优先**。→ 判据：**"提醒规则"也要有扫描预算**；不设上限，规则一多就把正常回复拖死。**提升层**：工具。
- **（r975B2-4）触发预算保守默认，先限流再谈聪明**：默认冷却 **24 小时**、最多触发 **3 次**、过期 **90 天**；`maxFires` 必须为正、`cooldownSeconds` 可为 0；小数、负数、非数字字符串按整数类型错误**直接拒绝**；要按钟点提醒就该走既有调度任务，而不是造一个 standing intent**。→ 判据：**先给"重复打扰"设硬闸**；无冷却无上限，前瞻记忆退化成每轮都提醒。**提升层**：工作流/工具。
- **（r975B2-5）没有活跃 intent 就不做周期维护：Gateway 的插件调度器只在**下一个已知 deadline**跑过期与冷却维护；创建或修改 intent 会刷新该 deadline；无活跃 intent 时**不跑**周期数据库检查；启动时处理逾期 deadline**：**Gateway 的插件调度器在下一个已知 deadline 跑过期与冷却维护；创建或更改 intent 刷新该 deadline；没有活跃 intent 时不做周期数据库检查；启动处理逾期 deadline**。→ 判据：**空转是最容易被忽略的成本**；常驻心跳扫描，什么都不发生时也在烧资源。**提升层**：工具/工作流。
- **（r975B2-6）取消是显式持久状态，绝不从对话里推断**：取消必须**显式**针对某个 intent；存储行转 `cancelled` 后不再能触发；OpenClaw **从不**从普通对话推断取消；引用 ProEvent（arXiv:2607.17701）"proactive 系统常过度行动且难以处理事件取消"，所以取消是**持久状态而非模型判断**；另有 `pending/armed/fired/done/cancelled/expired` 六态生命周期，火力耗尽转 `done`、过期转 `expired`**。→ 判据：**"别提醒了"要落成一条可查的状态迁移**；靠模型理解"算了"，下次还会提醒，且无从审计。**提升层**：治理/工作流。

## §r9019 · r976C · 搜索与抓取的预算/缓存六条：两万字符共享预算 · 四种闭合形状不透传 · fetch 元数据分摊 · spill 只在有正文时建 · 取消即拒不入缓存 · 硬顶与重定向复检（来源：OpenClaw 官方《Web search》`docs.openclaw.ai/tools/web.md` 38,574 B / `985360869705` + 《Web fetch》`docs.openclaw.ai/tools/web-fetch.md` 16,680 B / `f944c92fe409`，2026-11-20 实拉）

- **（r976C-1）结构化搜索结果共用 20,000 字符预算，且分配方式不能饿死后面**：URL 与净化后的正文共享这一个预算（外部内容信封不计），**URL 先预留**；正文按“从短到长”分配，但**不改 provider 的结果顺序**——长开头的 snippet 因此吃不掉全部预算、后面每条都能分到一份。净化膨胀也计入预算，任何截断都置 `truncated:true`。
- **（r976C-2）搜索输出只有四种闭合形状，专有字段一律不透传**：`error` / `results`（结构化 provider）/ `answer`（合成型 provider）/ `raw`（两者都不匹配的插件载荷，原样兼容）。规范化分支**不**透传 provider 专有字段（原始分数、摘录、相关搜索、内联引用偏移、模型 id、会话元数据）；这些正是要用的东西时，改用 provider 的专用工具，而不是指望通用 `web_search` 带回来。
- **（r976C-3）`web_fetch` 的 `maxChars` 是“标题+警告+正文”共用的一个池**：`text`/`title`/`warning` 共享 `maxChars`（含封装）；标题与警告各最多 256 字符、两者封装合计 ≤512 且 ≤`maxChars` 的一半；**warning 优先于 title**，没用的元数据空间留给正文；元数据被截短或省略时 `truncated` 也为 true，但**不**产生正文 spill 文件；`length` 是封装后 text 长度、`rawLength` 是封装前抽取长度。
- **（r976C-4）截断落盘要能区分“有部分正文”与“只是元数据被砍”**：超限内容写入私有临时文件并返回 `spill:{path, chars, truncated?}`；`truncated` **只在**该文件确实含部分源内容时才出现——只砍元数据不建 spill。判据：看到 spill 才说明正文被截，别把元数据截断误判成正文丢失。
- **（r976C-5）缓存与取消的边界是“取消即失败”，不是“有缓存就给”**：结果缓存 15 分钟（可配）；`cacheTtlMinutes:0` 同时绕过读与写的缓存，正值只限制**本次请求**复用、旧条目仍按原截止过期；取消发生在抓取、回退处理或连接清理时，调用被**拒绝**而不是返回成功、也不写缓存；已取消的调用即使有缓存结果也拒绝；provider 忽略取消时 core 拒收迟到结果；Readability 抽取一旦进了 worker 就按既有 HTML 限制跑完、迟到结果丢弃。
- **（r976C-6）下载/截断有硬顶，重定向要复检**：`maxCharsCap` 是 `maxChars` 参数硬顶（默认 20,000）；`maxResponseBytes` 默认 750,000（可配 32,000–10,000,000）先截下载；`maxRedirects` 默认 3 且每个重定向都重新做私网/主机检查；`timeoutSeconds` 默认 30。判据：调大 `maxChars` 别指望超过 `maxCharsCap`，先看这两个顶。

## §r9018 · r980A · 工具输出压缩的可验证性六条（来源：docs.openclaw.ai `tools/tokenjuice` 249,677B / 99c7cb908ebf，2026-11-20 r980A 本轮实拉）

- **★装上压缩插件 ≠ 输出真被压缩，验证要看"交付给 agent 的那份结果"**：native codex-rs 的 shell 结果原样保留；Code Mode 里只有内层 OpenClaw shell 结果在序列化给 JS 调用方之前过中间件，**外层 JS 结果不变**（可能装着文件内容、schema 或多个工具的结果），不能把外层信封当成 shell 输出一起压缩。检查插件配置、插件 inspection 都不算证据，`Check the output delivered to the agent, not only plugin inspection`；短输出与精确整文件读取**会刻意保持原样**。→ 判据：**"我开了 reducer"不是省 token 的证据**，拿不到被压缩后的交付体就别宣称收益。
- **★安全清单是"按命令形状"分档，不是一刀切**：精确整文件内容读取**保持 raw**；独立的仓库盘点类命令**可压缩**；**不安全的混合命令序列保持 raw**；且压缩层**不改 shell 输入、不重跑命令、不改 exit code**。→ 判据：**压缩只动"可以丢细节而不丢判断"的输出**；把带副作用的混合序列塞进 reducer，等于拿可复现性换 token。
- **★规则缓存按"选中的工作目录"记账，128 个不同目录后释放**：Tokenjuice 在结果用过 **128 个不同 selected working directories** 后释放编译规则缓存；**被忽略的 fallback 目录不计入**；释放后活跃项目在下一个合格结果上重载规则；**规则选择始终按命令的 cwd**。→ 判据：**多 worktree 并行时缓存会周期性掉温**，这是有界内存的设计而不是故障；把"某次变慢"当归因于 reducer 失效会查错方向。
- **★基准必须同源，否则省下来的数字不可比**：比较两轮要**同 source revision、同任务、同模型、同有效 reasoning effort、同 tool mode、同验证范围**，并以**实际生效的设置**为准；统计**完整任务**——含失败命令、后续模型请求、被省略输出的恢复；**缓存输入单列，不并入总量**。→ 判据：**"小输出 = 省钱"是伪等式**：省了工具输出却多跑两轮模型，净成本可能更高。
- **★失败面与短输出对照不能从基准里剔掉**：要验证 agent **仍能诊断失败**、**exit code 保持完整**；测试类命令可能被**通用 reducer 顶替**专用 reducer，需检查**实际选中的 reducer**；判断压缩后的诊断是否够用时**保留 raw 输出对照**。→ 判据：**只测成功路径的压缩率，会把排障能力悄悄压没**。
- **提升层**：工具（reducer 集成边界与缓存记账）/ 工作流（压缩收益的同源基准与失败面验证）/ 可复用 Skill（"装了≠生效、看交付体"的核查清单）。触发词：safe-inventory policy、128 distinct selected working directories、delivered output、same source revision、exit codes remain intact、Code Mode envelope。

## §r9017 · r981A · 前缀缓存的血缘与钉住六条（来源：docs.openclaw.ai `reference/prompt-caching` 410,690B / sha256 eb248524cb0a，2026-11-20 r981A 本轮实拉；逐串命中 `Changing the model always starts a different cache lineage` / `can also invalidate reuse even when the prompt and model stay the same` / `does not necessarily delete the provider's older cache entry` / `the absence of telemetry does not mean the provider processed every token again` / `never rewrites that definition` / `Actual compaction or reset starts a new prompt series`）

- **换模型=换血缘，换思考档位也可能换血缘**：缓存复用取决于 provider 请求配置而非仅 prompt 文本——**改模型永远开一条新血缘**；**改 thinking / reasoning 等级即使 prompt 与模型不变也可能让复用失效**（Anthropic 文档同样把 thinking budget / effort / mode 列为失效条件）。→ 判据：**"我们没改提示词"不是缓存一定命中的理由**——档位也是请求配置。这条修正了"改 effort 不使缓存失效"的单面说法：**OpenAI Responses 路径能保留原 effort 并追加 turn-scoped 控制，不代表所有 provider 都如此**；跨供应商不要把一条结论当通则。
- **要缓存连续就在建会话时定好模型与档位，中途改就重开会话**：规划中的变更→**新会话**，不要在长会话里换档位再期待命中。
- **失效≠删除**：复用失效只是**下一次请求 miss**，**不一定在正常过期前清掉 provider 侧旧缓存条目**——别把"我改了前缀"当成"旧缓存已销毁"的成本/隐私结论。
- **没计数器不等于全量重算**：provider 不提供 cache 计数时**命中率是未知**，不能读成"它把每个 token 都重算了一遍"；有实时非零值就用实时值，没有才回退 transcript 里最后一条 usage。
- **工具定义是"钉住的字节"，刷新不重写它**：会话建立时捕获的能力与动作 schema 会在 checkpoint 里留存，**后续发现或重连只通过工具结果报告当前能力，从不改写定义**；只有真实的配置 / 技能 / 工具刷新才生效，**per-turn 的 prompt-hook 限制只门控执行、不冻结工具集**。
- **压缩或重置才开新 prompt 系列，权限变更不必换系统提示**：真正发生的 compaction / reset 开新系列；**权限变更通过执行门与历史内指令即时生效，不需要替换早先的 system prompt**——想靠"重写系统提示"来改权限，等于顺手把整段前缀缓存打掉。
→ **提升层**：工具（缓存工程）/ 工作流（会话选型）。触发词：cache lineage、缓存血缘、换档位失效、thinking 失效缓存、失效不等于删除、无计数器未知、live 值优先、工具定义钉住、prompt 系列、权限变更不换系统提示。

## §r9016 · r981C · Token 记账的四类隐形开销六条（来源：docs.openclaw.ai `reference/token-use` 285,060B / sha256 97f657453f0f，2026-11-20 r981C 本轮实拉；逐串命中 `Provider wrappers or safety headers (not visible, but still counted)` / `caps a single tool result at 30% of the` / `16 budget characters (about four estimated tokens) per code point` / `Large provider windows are not enabled automatically when they materially` / `Skills list (metadata only`）)

- **看不见的也计数**：provider wrapper、安全头这类**模型看不到但确实进上下文**的内容照样占额度。→ 判据：**"我只发了三句话"不能解释账单项**——先扣掉系统提示、工具 schema、包装层。
- **单条工具结果有独立上限：占上下文份额约 30%**：运行时 context-share guard **把单个工具结果封顶在上下文的 30%**，工具结果上限又由**有效模型上下文**推导。→ 判据：**一条巨长输出就能吃掉三分之一预算**——大结果先裁再进，别指望总量还宽裕。
- **稀有文字按码点加权，估的不是 UTF-16 长度**：预算用**保守加权字符估算**——Tangut / Khitan Small Script / Nushu 与其他补充 CJK 一样按**每码点 16 预算字符（约 4 token）**计；**这不会改 provider 报的 usage**。→ 判据：**"字符数很小"在生僻字/古文/少数民族文字文本里会严重低估**；估预算要按脚本加权，别用 strlen。
- **大窗口不自动开**：**当大 provider 窗口会实质改变成本或延迟时，系统不自动启用它**（例如 GPT-5.5/5.6 的 token 总窗口默认只开较小的活跃输出额度，且 OpenAI 对长上下文另行加价）。→ 判据：**"窗口有 1M 就以为能用 1M"**——默认活跃额度、输出额度与长上下文定价是三件事。
- **图像先降采样再进 transcript / 工具载荷**：降低 vision token 与载荷体积是**默认动作**，不是可选项。
- **技能只放元数据、指令按需加载；大注入文件会被截断并留指针**：系统提示里技能列表**只有 metadata**，指令按 `skills` 工具按需读；**大注入文件超限即截断**，只留**记忆指针**，常规回合走 memory 工具按需取（工具被禁 / 记忆检索不可用 / 工作区不匹配时回落到有界 turn-context 路径）。
→ **提升层**：工具（token 记账）/ 工作流（预算估算）。触发词：隐形开销、wrapper 也计数、单结果 30%、加权字符、16 预算字符、生僻字低估、大窗口不自动开、图像降采样、技能只放元数据、记忆指针。

## §r9015 · r984A · 搜索工具的"可用"是三件事：开着、配好、真能用（来源：docs.openclaw.ai `tools/web` 363,318B / `63932d727fbf`，2026-11-20 r984A 本轮实拉；逐串命中 `separates whether search is enabled from whether a provider is configured and working` / `It does not prove that the provider accepts the credential or is reachable` / `configuration presence is not a health check` / `Explicitly disabled or policy-denied search does not produce a missing-configuration hint` / `continue to read current credentials at execution time`；与 §r976C 分工——那条管搜索结果的预算/缓存/闭合形状，本条管"搜索能力到底在不在"的状态语义）

- **（r984A-1）搜索结果的有效路由有四种，别把"开着"当成"能用"**：选择 agent 与模型后可看到**实际生效的搜索路由**——**原生搜索（native search）/ 托管 provider / disabled / unavailable**。原文明确把三件事分开：**搜索是否启用**、**provider 是否已配置**、**provider 是否真的在工作**。→ 判据：**"我开了搜索"只回答第一问**；要让 agent 真能搜，得看它的有效路由落在四档里的哪一档，`unavailable` 与 `disabled` 是两种不同的病。

- **（r984A-2）凭据在场不等于健康，provider 测试也只证明"那个服务"能跑**：配置里"有凭据或配置信息"只能说明**信息在场**，**不证明 provider 接受这个凭据、也不证明它可达**；测试命令是**按该 provider 的正常账户限额与计费**真发一次查询并给延迟，**它检查的是这个服务本身，不证明某个外部 harness 用过它**（原生搜索跑在模型或 harness 内部）。配置无效或不可用的 provider **保留它自己的诊断**，而不是被笼统归成"没配"。→ 判据：**"配了 key 为什么还搜不到"**——先跑 provider 测试拿真实延迟/错误，别拿配置文件当证据；**"测试过了为什么 agent 还没搜"**——测试证明服务，不证明调用路径。

- **（r984A-3）缺配置要给安装提示，被策略禁掉不给——两种"没有"必须说不同的话**：当**没有任何托管 provider 被配置**时，该搜索工具会**从 agent 的工具清单里整体省略（包括 Tool Search 与 Code Mode 目录）**，并在没有原生搜索的轮次里给一条**简短的配置提示**；而**显式禁用或策略拒绝的搜索不产生"缺配置"提示**——因为它不是配错了，是不许用。**新的工具上下文会拿到已完成的配置，已经在用的工具则在执行那一刻读当前凭据**。→ 判据：**"提示我配 key"只能是配置缺失的信号**；策略拒绝却提示配置，会把人引去改错的地方。工具清单里"少了一个工具"有时是**配置缺**、有时是**策略拒**，先分清再动手。

- **提升层**：工具（能力状态语义与提示分流）/ 工作流（排障顺序：状态→测试→调用路径）。触发词：effective search route、native search、managed provider、disabled、unavailable、credential present is not reachable、provider test bills the account、does not prove the harness used it、tool omitted from catalog、setup hint only when unconfigured、policy-denied no hint、credentials read at execution time。

## §r9014 · r984B · 大活先跑"免费的确定性那段"再花钱：两段抽取 + 增量重抽 + 按预算截答（来源：同上 `skills/graphify/skill.md` 43,126B / `0a3c5561e75e`，2026-11-20 r984B 本轮实拉；逐串命中 `structural extraction (deterministic, free) then semantic extraction (Claude, costs tokens)` / `--update` 只重抽新增或变更文件 / `--cluster-only` 只重跑聚类 / `budget aware output: rank by relevance, cut at budget (~4 chars/token)` / `default 2000`；与 §r804A 嵌入缓存分工——那条管"别重嵌没变的文本"，本条管"整条流水线的成本段位"）

- **（r984B-4）抽取拆两段：结构抽取免费且确定性，语义抽取才计费**：先用 AST 做**结构抽取（确定性、零成本）**，再让模型做**语义抽取（花 token）**；代码文件先跑 AST，之后才进语义段。→ 判据：**"上模型之前能不能先算出来"**——import/调用/引用这类关系不需要模型；把它们先抽干，语义段只补模型才看得出的部分，等于把最贵的一步缩到最小。

- **（r984B-5）三种重跑档位要分清：`--update` 只重抽新增/变更文件、`--cluster-only` 只重跑聚类、全量才重抽一切**：增量档靠内容哈希判断哪些文件变了；只改聚类参数时**不重抽边**。→ 判据：**"改了个聚类参数就把全部文件重抽一遍"是纯浪费**；重跑前先问"变的是内容还是视图"。

- **（r984B-6）检索结果按 token 预算截断，并告诉调用方怎么要更多**：输出**按相关性排序、到预算就切**（约 **4 字符/token** 估算），**默认 2,000**，可用 `--budget N` 调大；被截断时在文末给出提示（"truncated at ~N token budget - use --budget N for more"），而不是静默截。→ 判据：**截断必须自带"如何取全"的出口**；只截不提示，会让下一轮把"没返回"当成"不存在"。

- **提升层**：工具（成本分段与增量重跑）/ 工作流（按预算取答并留出口）。触发词：structural extraction deterministic free、semantic extraction costs tokens、AST first、--update only changed、--cluster-only、budget aware output、4 chars per token、default 2000、truncated notice。

## §r9013 · r993A · 工具名长度预算要算上服务器名前缀：客户端限的是"全名"，长服务器名吃掉每个工具的额度（来源：pipedream 官方文档 `connect/mcp/users.md` 5,411B / dbd35bb09b3d，2026-11-20 r993A 一手实拉逐串命中 `recommends a 128-character limit for tool names, but each client can define its own limit` / `Tool names include the MCP server name you choose` / `"My Pipedream Automation MCP Server" adds 34 characters to every tool name, while "PD" only adds 2`；对 r972A-3 §名字白名单 ≤128 的增量合并——那条管目录侧名字清洗上限，本条管客户端侧全名构成与预算分配）

- **★MCP 工具在客户端呈现的名字=服务器名前缀+工具名，128 字符只是规范建议、各客户端上限自定——服务器命名是全体工具的共享预算**：给服务器起名"My Pipedream Automation MCP Server"给每个工具名加 34 字符，起名"PD"只加 2；遇到工具名超长报错，第一动作是缩短服务器名而不是改工具名。判据：**"工具名没超 128 为什么被拒"先算前缀**——长度校验发生在拼接后的全名上；**服务器名要按"乘以工具数"的总成本起**，短名是零成本优化。**提升层**：工具（命名预算）/ 工作流（MCP 接入排障）。触发词：工具名全名、服务器名前缀、128 建议非硬限、客户端各自上限、缩短服务器名、前缀乘工具数。

## §r9012 · r997B · 双序列化器双语境：紧凑 JSON 进提示词，pretty JSON 给人读（来源：github.com/n8n-io/skills `n8n-expressions-official/SKILL.md` 21,281B `62659f76ca5a`，2026-11-20 r997B 全文实读；mts 内 toJsonString/紧凑/pretty 0 命中；agent-evaluation r991B-2 用过 .toJsonString() 但只管评测格式对齐，本条收其 token 纪律本体；与 av r996B"存储格式≠接口格式"互补——那条管跨边界形状，本条管序列化器按读者选择）

- **★同一份数据进不同语境用不同序列化器，选错直接烧 token 或毁可读性**：①**`.toJsonString()`（紧凑）→ AI 提示词**的正典序列化器——更小、更省 token、在 prompt 模板里更易扫读；②**`JSON.stringify(value, null, 2)`（pretty）→ 人读场景**的正典——邮件正文/Slack 消息/调试输出。**pretty-print 进 LLM 提示词=浪费 token+ clutter 模型上下文**（缩进与换行对模型无语义增益）；紧凑 JSON 进邮件=人不可读。判据：**序列化器按读者选，不按习惯选**——"JSON.stringify 一把梭"在提示词路径上是持续的 token 税；数据进 prompt 前过一遍"这是给模型还是给人"的判别。与本套件"输出贵 5 倍故言简意赅"同族：那条管输出长度，本条管输入侧数据嵌入的格式税。**提升层**：工具（序列化器选择）/ 工作流（prompt 数据嵌入纪律）。触发词：toJsonString 紧凑、stringify null 2 pretty、提示词用紧凑、人读用 pretty、缩进换行无语义增益、格式税、按读者选序列化器。

## §r9011 · r1033B · 实测得来的三条 token 经济学：成本降幅由 cache-write 决定 · "说少"只值 3% · 重复脚本固化成块（来源：github.com/JuliusBrussee/caveman `README.md`（v5.1.0，SHA `d4a620ab75fc1bb64e36695a7fc7c3b8109017b3`）经 GitHub 工具实读，2026-12-02 r1033B；逐串命中 `total input tokens drop 16.3%` / `cuts provider cache-write tokens 57.2%` / `3% shorter than "Answer concisely."` / `cavemanning your prompt makes answers worse` / `397 → 76` / `394 times` / `9.57% of task cost`）

- **★成本降幅 ≠ token 降幅：杠杆在「新鲜工具输出的 cache-write」，不在总输入量**：原文的账本是——32 个任务总输入 token 只降 **16.3%**（2,447,108 → 2,047,020），但会话成本降 **42.9%**（$1.6615 → $0.9482）。机制写得很直白：system prompt 与工具定义在两侧都命中 prompt cache（**0.1× 读价**），而**新鲜工具输出付 1.25× 的 cache-write 价**；把工具输出在线上压掉 85.7% 后，provider 的 cache-write token 降 **57.2%**（497,432 → 212,966）。→ 判据：**"总量差不多所以没必要压"是错的**——同样 100 万 token，命中的是 0.1 倍、新写入的是 1.25 倍，差 12.5 倍；优化顺序应是**先压单次就很大、且每次都要重新写入的工具输出**（日志、diff、JSON、测试输出、网页正文），最后才动对话历史。
- **★"说少"的边际很小，"读少"才是主项；而且千万不要把用户提问也压缩**：实测 `/caveman` 相对 `Answer concisely.` 基线只再省 **3%**（4,119 vs 4,334 tokens），`/ultracave` 才到 35%；作者自己写明 "new models already know it"。同时引用 Adobe 研究：**把用户 prompt 也 caveman 化会让答案变差**，所以该工具**从不改写用户提问**。→ 判据：**输出侧省 token 的上限很低且会伤可读性**；真正该动的是输入侧（工具输出、旧结果、工具清单）。**任何"把用户的话改写得更短再喂模型"的做法都要停**——省的是输入侧自己的冗余，不是用户的表达。
- **★压缩有豁免清单：否定词、数字与单位、代码/命令/路径/错误原文一律逐字保留；安全警告、不可逆操作、用户困惑时切回完整句**：原文规则——"Articles can go. *not*, *never*, *no*, *only* never go. Numbers and units stay exact."；"Payload verbatim: Code, commands, paths, and error messages untouched, character for character"；"Security warnings, irreversible actions, and confused users get full sentences."。→ 判据：**压缩破坏语义的第一现场是否定词被吃掉**（"not required" → "required"）与单位被抹掉（"500 ms" → "500"）；写任何压缩/摘要指令时，把这三类列成白名单，并给"何时停止压缩"的显式出口。
- **★重复写同一段脚本是隐性成本：一周同脚本被重写 394 次，Purdue 测得最高占任务成本 9.57%——固化成一个命名块后测试输出 397 → 76 tokens**：原文 Blocks 段——agent 每次会话重写同一脚本再丢掉；`test-summary` 把 326 个测试的 10,561 tokens 输出压到 76。作者同时保留失败案例：`grep-defs` 块**输给裸 `grep -n`**（489 vs 250），不神化。→ 判据：**同一命令/查询模式重复 ≥3 次就固化成块并写进项目指令文件**（不是记在脑子里）；固化后要像代码一样过 PR 校验，且允许"某块不如原生命令"的记录存在——否则会为了统一而统一。
- **提升层**：工具（cache-write 优先级、豁免清单）/ 工作流（先压工具输出后压历史、重复脚本固化阈值）/ 模型（不重写用户提问的边界）。触发词：16.3% vs 42.9%、0.1× 读价、1.25× cache-write、先压新鲜工具输出、3% 边际、不要压缩用户 prompt、否定词保留、数字单位保留、payload verbatim、安全警告切完整句、394 次重写、9.57% 任务成本、397→76、grep-defs 反例。

## §r9010 · r1052C · 页面/结构类输入先"按需裁剪"再进上下文：默认最小可操作集（来源：同上 agent-browser snapshots 页的过滤矩阵 `-i / -c / -d / -s / -u`，与 diffing 页 `--selector`；2026-12-03 r1052C 实拉）
- **★默认档位选"可操作集"，不是"全量树"**：`-i` 只保留按钮/链接/输入，通常比全树小一个量级。→ 判据：**先问"这一步要操作还是要读"**：要操作就给交互集，要证据才给文本/全树。
- **★三个正交旋钮：范围、深度、密度**：`-s` 限定区域（减少无关分支）、`-d` 限层深（砍掉深层嵌套）、`-c` 去空结构（去壳）；`-u` 是唯一"加信息"的开关，按需开。→ 判据：**压缩先砍范围，再砍深度，最后才砍密度**；顺序反了会先丢掉关键上下文。
- **★压缩后要保留"定位锚"**：无论怎么裁，元素编号/选择器/标题必须还在，否则省了 token 却没法执行。→ 判据：**裁剪产物的可用性检验=能否直接对其中一项发起操作**。
- **提升层**：工具（抓取档位）/ 可复用 Skill（上下文预算）。触发词：interactive snapshot、compact、depth、selector scope、include urls、minimal operable set。

## §r9009 · r1053B · 给模型看的结构化结果优先"紧凑文本树"，不是 JSON、更不是原始 DOM（来源：agent-browser.dev/introduction 260,306B / `7255ae5365c2`，2026-12-03 r1053B 实拉；逐串命中 `Compact text output uses fewer tokens than JSON, designed for AI context efficiency` / `Text output uses ~200-400 tokens vs ~3000-5000 for full DOM` / `Ref-based: Snapshot returns accessibility tree with refs for deterministic element selection`）
- **★同一份结构有三种表示，选最省的那种**：紧凑文本树 ≈200-400 token，完整 DOM ≈3000-5000 token，**差一个数量级**；JSON 居中且引号/括号都是纯开销。→ 判据：**先算"这份结构要占多少 token"再决定格式**；默认塞 JSON/DOM 等于开局就用掉一半预算。
- **★树要带"可引用编号"才有用**：每节点一个 ref，后续操作引用编号，不再回查原结构。→ 判据：**省 token 后还能否直接发起下一步操作**；不能，就只是摘要不是可用表示。
- **★"给模型看"与"给程序读"分开**：程序间交换用 JSON，进上下文用紧凑文本。→ 判据：**同一数据两种序列化并存时，进 prompt 的那份必须是文本版**。
- **提升层**：工具（输出序列化）/ 可复用 Skill（上下文预算）。触发词：compact text output、fewer tokens than JSON、200-400 vs 3000-5000、accessibility tree with refs、deterministic element selection。

## §r9008 · r1055A · 重复截图要"未变即不返回"，大盘响应要"服务端先裁字段"（来源：agent-browser.dev/files 4,275B / `0a2a220aafed` + /network 30,752B / `5c9b0d2051d8`，2026-12-03 r1055A 实拉；逐串命中 `Prefer --if-changed for repeated captures: skipping unchanged images is the most token-efficient option` / `later unchanged captures omit it` / `JSON includes changed, revision, and pixelChangeRatio` / `--fields returns only those fields. Use them to keep large responses out of the agent's context` / `Unknown field names fail with the list of valid ones`）
- **★周期性截图默认开"未变即省略"**：`--if-changed` 首次给路径，之后未变就不返回图片，只给 `changed/revision/pixelChangeRatio`；`--threshold` 会隐含开启并把小幅变化当未变。→ 判据：**同一页面反复截图的成本应按"变化次数"计，不按"截图次数"计**；不判断变化就每次都把整张图塞进上下文，是最贵的省事。
- **★大响应在工具侧裁剪，不要拉回来再让模型挑**：`--where` 过滤条目、`--fields a,b.c` 只回指定字段、`--limit n` 限条数。→ 判据：**"先取全量再总结"应改成"查询时就只要需要的字段"**；裁剪发生在数据源侧，token 才真的不产生。
- **★裁剪参数拼错要显式失败**：未知字段名报错并列出合法字段，而不是静默返回空集。→ 判据：**空结果必须能区分"真没有"与"字段名写错"**，否则会把参数错误当成业务结论。
- **★抓包落盘也要分级**：HAR 默认把文本类响应体内嵌（单条上限 2 MB），`--content none` 只留尺寸与 MIME；含 cookie/token 的 HAR 按敏感文件对待。→ 判据：**为了"以后可能要看"而全量抓响应体，是把存储和泄露面一起放大**。
- **提升层**：工具（截图/查询裁剪）/ 工作流（上下文预算）。触发词：--if-changed、pixelChangeRatio、skipping unchanged images、--fields、--where、--limit、unknown field names、HAR --content none、2 MB per body。

## §r9007 · r1055B · 外部工具目录"先摘要、后取 schema"：预算分级且永不截断标识（来源：agent-browser.dev/webmcp 7,319B / `9d9698dda7d7`，2026-12-03 r1055B 实拉；逐串命中 `Catalogs of up to four tools list full descriptions when they fit in 4 KiB of JSON` / `Larger catalogs are limited to 16 tools and 4 KiB, with descriptions shortened to 160 bytes plus a truncation marker` / `Names and frame identities are never cut into unusable identifiers` / `Schemas and annotations are never included proactively` / `Unchanged catalogs and pages without tools add no context`）
- **★目录只给摘要，schema 按需单取**：宣告阶段不带 schema/annotations；需要参数时用 `list <tool> --frame <id> --json` **只取选中那一个**。→ 判据：**"先把所有工具的参数都拉下来"是预算自杀**——先摘要定位，再按需取一个。
- **★摘要本身有硬预算与降级顺序**：≤4 个工具且塞进 4 KiB 才给全描述；更大目录限 16 个、描述压到 160 字节加截断标记。→ 判据：**降级先砍描述、绝不砍标识**——name/frame id 被截断就等于工具不可调用。
- **★"无变化"必须零上下文**：目录未变、页面无工具都不追加内容；只有全量记录变化才更新。→ 判据：**重复宣告=重复计费**；把"每次导航都报一遍目录"当保险，等于每页都付一次目录钱。
- **★压缩/接管会话后要主动重建目录**：上下文被压缩或加入既有浏览器会话后，用 `list` 恢复，而不是假设还记着。→ 判据：**目录属于易失上下文**，不在压缩后重建就会出现"工具名记得、参数记错"。
- **提升层**：工具（延迟加载）/ 工作流（上下文预算）/ 可复用 Skill（摘要-按需取模式）。触发词：deferred schema、4 tools 4 KiB、16 tools、160 bytes、truncation marker、never cut names、no context when unchanged、list after compaction。


## §r9006 · r1063B · 帮助文本就是上下文预算：逐级发现，每个 `--help` 自带可复制示例（来源：同上 `cli-for-agents/SKILL.md`；逐串命中 `Agents discover subcommands incrementally: mycli, then mycli deploy --help. Do not print the entire manual on every run` / `Let each subcommand own its documentation so unused commands stay out of context` / `Every --help includes Examples with real invocations. Examples do more than prose for pattern-matching` / `Options: --env Target environment` / `Examples: mycli deploy --env staging`）
- **★帮助要"按层给"，不是"一次给全"**：顶层只列子命令，子命令的 `--help` 只解释自己；不用的命令不进上下文。→ 判据：**一次运行只付它用到的那一层文档钱**——把所有子命令的手册塞进顶层 help，等于每个任务都为全库付费。
- **★每个 `--help` 必须有可直接复制的真实调用示例**：示例比散文更适合模式匹配，agent 会照抄示例而不是读完整段说明。→ 判据：**示例要能原样跑通**（含占位符的写法要显式标出）；写"支持指定环境"而不给命令，等于没写。
- **★文档归属跟着命令走**：子命令自己拥有自己的文档，新增命令不必改顶层。→ 判据：**加功能只动一个地方**，否则顶层 help 会随功能增长腐化，最后没人维护。
- **提升层**：工具（help 结构）/ 工作流（按需取文档）/ 可复用 Skill（帮助写法）。触发词：discover subcommands incrementally、do not print entire manual、each subcommand own its documentation、Examples with real invocations、pattern-matching。

## §r9005 · r1085C · 结构化输出的格式本身就是省钱项：流式紧凑 DSL 优于 JSON（来源：GitHub `thesysdev/openui` README 16,842B `3f00cb29c5a8`，2026-12-05 r1085C 实拉；逐串命中 `OpenUI Lang uses up to 67% fewer tokens than JSON` / `Measured with tiktoken (GPT-5 encoder) ... across seven UI scenarios` / `Streaming renderer` / `Parse and render model output progressively ... as tokens arrive`）
- **★要给用户"结构化东西"时，先选格式再谈精简**：同一份界面/表单/图表描述，流式紧凑 DSL 比等价 JSON 少至多 **67%** token（`tiktoken` GPT-5 编码器，七类 UI 场景对比两种 JSON 流式格式）；同时 token 一到就能渐进渲染，JSON 必须收完再解析。→ 判据：**输出 token 是最贵的一端，格式选错等于在源头多付一倍钱**，且用户多等一整段生成时间；这不是"压缩文案"能补回来的量级。
- **★省 token 不能靠删字段，要靠换编码**：删字段会丢语义（下游渲染不出来），换编码只改表达（同样语义、更少字符，如去掉重复键名与括号、用位置/顺序承载结构）。→ 判据：**先问"这个结构能不能用更紧的表达"，再问"哪个字段可以不要"**；顺序反过来就是拿功能换成本。
- **★给用户看的产物按"流式优先"设计**：能增量渲染的格式同时改善首屏与感知速度，即使总 token 相同也更优。→ 判据：评估输出方案时同时记 token 与首帧时延两个数，只记一个会做出错误取舍。
- **提升层**：工具（输出编码选型）/ 工作流（产物格式决策）/ 可复用 Skill（结构化输出模板）。触发词：67% fewer tokens、tiktoken GPT-5、seven UI scenarios、compact DSL over JSON、streaming renderer、progressive render、first frame、换编码不删字段。

## §r9004 · r1086C · 审阅型输出的预算分配：样板只给统计，核心才给全文（来源：GitHub `cursor/plugins`·`pr-review-canvas/skills/pr-review-canvas/SKILL.md`（SHA `1a35b6e87a2762a016bb11e6b986ef5f0d0cb3bb`），2026-12-05 r1086C 实拉；逐串命中 `Boilerplate & mechanical ... Summarize as a list of file names and stats. No inline diffs unless specifically relevant` / `Condensed — enough to confirm correctness` / `Lead with core logic`）
- **★同一份改动要按"读者需要多少细节"分三档付费**：核心逻辑给完整 diff 与上下文；接线/集成压缩到"足以确认正确"；样板与机械改动**只给文件名和统计，不给 inline diff**（除非明确相关）。→ 判据：**把 200 行 import 重排逐行贴出来，花的是审阅者的注意力和你的输出 token 两份钱**；信息密度应随"这块会不会藏 bug"递减。
- **★顺序也是预算**：把最贵的细节放在最前，读者在注意力最锋利时读完；否则前 20 个样板文件就把预算耗光，真正的改动被扫读。→ 判据：**输出预算不只是字数，还有读者的读取次序**。
- **提升层**：工作流（分层呈现）/ 可复用 Skill（审查报告模板）。触发词：boilerplate summarize、no inline diffs、condensed diff、reviewer attention budget、core logic first。

## §r9003 · r1102C · MCP 的账要分三处记：定义每次会话都付、答复体积没人量、instructions 会被截断；瘦身必须用真实任务复跑证明（来源：raw.githubusercontent.com/tonysafonov/mcp-diet/main/README.md 8,307B `0d1a6bfb6616`，2026-12-05 r1102C 一手 raw 实拉；逐串命中 `Definitions are paid on every request` / `A 71-tool server costs ~25k tokens before the user says anything` / `Answers are the cost nobody measures. The same 12-issue search returned 918 characters from one server and 27,785 from another` / `output schemas don't reach the model and are reported separately` / `whether they pass Claude Code's 4,096-character cut` / `269 auto-generated 'title' keys in input schemas (pydantic noise the model doesn't need)` / `"Smaller" is not "better" until an agent proves it. Every change here is checked by real runs, not just unit tests.` / `8 workflow tools plus one call_api escape hatch` / `help text moved into errors` / `references collapsed to display names and compact answers`）

- **★MCP 成本分三处，必须分开量：①工具定义（name+description+schema，模型每次会话都看，71 工具≈24.8k token）②答复体积（同一问题的返回字符数可差 30 倍：918 vs 27,785）③server instructions（Claude Code 在 4,096 字符处截断，超了等于没有）**。→ 判据：**只优化第①处会得到"定义很瘦但每次回答灌爆窗口"的假瘦身**——答复是**每轮**成本，定义是**每会话**成本，量纲不同不能相加比较；`output schema` 会出现在 `tools/list` 里但不发给模型，把它算进模型侧预算会高估，反过来忽略它又会误判"服务端很轻"。同理，自动生成的 `title` 键、nullable union 是模型不需要的 schema 噪声。
- **★瘦身套路是"少而通用 + 逃生口"：把 71 个按端点切分的工具收成 8 个工作流工具 + 1 个 `call_api` 逃生口；帮助文本从描述搬进错误信息（按需出现）；引用折叠成显示名；答复只回必要字段**；每改一步**重测**，最后**用真实任务在只挂这个 server 的 agent 里跑一遍**（工具调用数、错误数、token、成本），并对比开/关 tool search 两种情形。→ 判据：**"更小"在真实任务跑通前不算"更好"**——单测只证明代码没崩，不证明 agent 还能找到并正确使用这个工具（tool search 只靠名字和 instructions 检索，工具改名/删描述会直接让它消失）；验收要同时报**定义瘦了多少、答复瘦了多少、任务通过率有没有掉**。→ **提升层**：工具（MCP 计量与瘦身）/ 工作流（改后复跑）/ 可复用 Skill（服务端设计清单）。触发词：MCP 三处成本、定义常驻、答复体积、4,096 截断、output schema 不进模型、pydantic title 噪声、8 工作流工具 + call_api、help 进错误、真实任务复跑。

## §r9002 · r1103A · 整段隐藏目录必须是"失败即不动"；候选注入只给自报可触发的技能（来源：raw.githubusercontent.com/eiei114/pi-skill-shiori/main/README.md 9,093B `6500f65ed8b0`，2026-12-05 r1103A 一手 raw 实拉；逐串命中 `Prompt-boundary suppression is intentionally conservative: if Shiori cannot safely recognize a catalog boundary, it leaves the prompt untouched and warns instead of deleting too much` / `treats skills as explicit by default and only candidates skills marked as triggerable` / `Zero-Catalog Mode` / `shiori_load_skill` / `injects short skill suggestions instead of full SKILL.md files`）

- **★砍目录的前提是"能确定这段就是目录"；认不出边界就不动，并显式告警**：官方对提示词边界压制采取保守策略——无法安全识别目录边界时保留原提示词并告警，宁可多付 token 也不多删。→ 判据：**压缩的失败方向不对称**——多留一段目录只是贵，误删一段系统指令会让模型丢掉约束且毫无察觉；所以"删"必须有可验证的边界证据，"不删"只需要一个疑问。与 cc §压缩边界分工：那条管会话历史怎么切，本条管系统提示里"这一段是不是技能目录"这种身份判断必须先证实后动手。→ **提升层**：工具（目录压制开关）/ 工作流（失败安全默认）。触发词：失败即不动、fail-safe suppression、边界认不出就保留、宁贵不删、告警代替静默。
- **★候选注入只给"自报可触发"的技能，默认全部显式可见**：`treats skills as explicit by default and only candidates skills marked as triggerable`——技能要在元数据里自己声明可被按需推荐，才进入候选池；未声明的一律常驻，不参与隐藏。→ 判据：**"按需加载"的权力要由技能作者显式交出**——靠系统猜"这个技能大概这次用不上"会静默埋掉冷门但关键的技能（正好是出事时才用的那些）；显式标记还把成本算清：候选摘要 + 一个 `load_skill` 入口，比整份 SKILL.md 便宜一个量级。与 §r1055B 的分工：那条管目录内摘要怎么分级，本条管"哪些条目有资格被摘要替代"。→ **提升层**：工具（技能元数据字段）/ 可复用 Skill（triggerable 声明规范）。触发词：triggerable、显式默认、按需加载需自报、候选摘要、load_skill、别猜技能用不用得上。

## §r9001 · r1107A · 把"发现循环税"一次性付清：反复重建目录/回退重读才是隐性大头（来源：raw.githubusercontent.com/virgiliojr94/book-to-skill/master/README.md 19,536B `fd01c22f74b5`，2026-12-05 r1107A 一手 raw 实拉；逐串命中 `The Discovery Loop Tax` / `re-fetches the ToC, backtracks, and re-processes all of it on every turn` / `pays that structuring cost once, at conversion` / `queries stay proportional to the answer`）
- **★估 token 不能只算"塞进去多少"，要算"每次回答前导航了多少"**：PDF/长文档 agent 每轮都会重取目录、回退、重处理同一批内容——这部分成本与问题无关、与文档规模成正比，是纯损耗。
- **★判据：一次性结构化，让单次查询开销与答案规模成正比**；如果同一份长材料被反复整体读入，先做索引/分章再答，而不是调大上下文窗口。
- **提升层**：工作流（成本结构判断）/ 可复用 Skill（长文档先结构化再问答）。

## r1134A · 插件是"整包计费"：一个启用开关，给它全部组件收常驻费（来源：Claude Code Docs《Plugins overview》`code.claude.com/docs/en/plugins` 2026-12-06 实拉；逐串命中 `part of every session` / `the name and description are in Claude's context on every turn` / `The full text of a skill or agent loads only when it's used` / `Not used recently` / `disable the plugin`）

插件不是"用到才付费"，是"启用就按整包计费"。

- **启用即常驻**：插件里每个可被模型自主调用的 skill、agent、command，其 name+description 每轮都在上下文里，本次不用也照付；正文只在真正调用时加载；插件带的 MCP server 随每个启用会话一起启动。判据：装之前先问"它全部组件的名字都值得每轮出现吗"，只为一个功能装大包不划算。
- **止损用 disable，不用 uninstall**：禁用保留磁盘副本与设置，随时能再开；"Not used recently" 分组就是现成的待禁用清单。判据：先用禁用验证"没有它是否真不行"，确认后再卸载。
- **装而不生效按三层查**：settings（是否 enable）→ disk（`~/.claude/plugins/` 是否已取到）→ session（启动时加载或手动 reload）。scope 决定影响面：user=本机全部项目、project=仓库内所有人、local=只自己此仓；云会话不读本地插件设置。判据：排障按层走，别一上来重装。
- 提升层：工具 / 工作流。

## r1135B · 缓存命中要分因归账：重建不算 miss，miss 有门槛（来源：Claude Code《Status line · Prompt cache fields》2026-12-06 实拉；逐串命中 `more than 5% and at least 2,000 tokens` / `expected_rebuilds` / `tools_changed` / `system_prompt_changed` / `ttl_expired_5m` / `likely_server_side`）
- **miss 有定量门槛**：一次请求里“本可从缓存读、却被重算”的部分要 **>5% 且 ≥2,000 tokens**，并且没有压缩或清理旧工具结果可以解释，才计为 miss。判据：**小规模未命中不计入故障**——别为几百 token 的波动改架构。
- **归因是枚举，不是感觉**：`last_miss_cause.causes` 可能是 `tools_changed`（附 `tools_added`/`tools_removed`）、`system_prompt_changed`（附 `system_char_delta`）、`ttl_expired_5m`、`likely_server_side`；`miss_causes` 按因累计次数。判据：**命中率掉了先读 cause**：加删工具、改系统提示、TTL 过期、服务端，四种改法完全不同。
- **预期重建单独计数**：`expected_rebuilds` 记录压缩或清工具结果后的重建，**不算 miss**；`recache_tokens_if_cold` 预测缓存已冷时下一次要重写的量。判据：**压缩后命中率归零是设计行为**，不是缓存坏了；要看的是压缩之外的重建。
- **统计只覆盖主会话**：子代理请求不计入这组缓存指标。判据：**多 agent 场景用主会话命中率评估总体缓存是错的**，子代理成本要单独看。
- 提升层：工具（缓存可观测）/ 工作流（成本归因）。

## r1135C · 使用归因是“占比”不是“节省额”：一行可计入多行、合计可超 100%（来源：Claude Code Docs《Manage costs effectively》`code.claude.com/docs/en/costs` 2026-12-06 实拉；逐串命中 `attributed to skills, subagents, plugins, and individual MCP servers` / `counts only the requests that consumed one of its tool results` / `attributed every subsequent request to that server, overstating its share` / `how much of your usage the row applies to, not how much the change saves` / `shares can add up to more than 100%` / `at least 10%`）

`/usage` 的百分比是“影响面”，不是“可省金额”。

- **★推荐行的 share = 该行覆盖的用量占比，不是该改动能省下的比例**；同一个请求可以同时计入多行，所以各行合计会超过 100%。→ 判据：拿它排序“先动哪一项”，不要拿它做节省预算或 ROI 计算；把 25% 当成“能省 25%”是最常见的误读。
- **★MCP server 的份额只计“消耗了它工具结果的请求”**；v2.1.222 之前，调用过一次之后所有后续请求都算给该 server，份额被系统性高估。→ 判据：跨版本比较 MCP 归因没有意义；老版本截图里的高份额可能只是统计口径 bug。
- **★spinner 旁的 token 数是“本轮输出”而非“本轮成本”**：只含本轮生成的文本/工具调用/思考与前台子代理输出，不含输入、历史与上下文；每轮开始和压缩后重置。→ 判据：它涨得快说明“这轮写得多”，不说明“上下文变大了”；后者要看 `/usage` 的 session 块。
- **提升层**：工具（指标口径）/ 工作流（用归因排序优化项）。与 r1135B 分工：那条管缓存 miss 的成因归账，本条管使用归因与推荐份额的读法。

## r1140C · 用每步回调按"步距离"修剪记忆：只留最近两步的截图（来源：smolagents《Manage your agent's memory》https://huggingface.co/docs/smolagents/tutorials/memory 2026-12-06 实拉；逐串命中 `step_callbacks` / `previous_memory_step` / `observations_images` / `remove the images from ancient steps`）

- **★修剪挂在每步回调上，按步号而不是按 token 估算**：`step_callbacks` 能拿到 `memory_step` 与 `agent`，在每步结束时直接改记忆；官方示例在产生新截图后，找到 `step_number <= latest_step - 2` 的旧 `ActionStep`，把其 `observations_images` 清空，只保留当前截图。→ 判据：**旧截图对下一步决策价值低、占的上下文却最大**；用"距当前几步"这种可预测规则裁，比每次估 token 更稳。**提升层**：工具/可复用 Skill（长任务上下文治理）。
- **★只裁二进制观察，不裁文本动作与结论**：示例清的是 `observations_images`，`ActionStep` 的文本观察与工具调用记录保留。→ 判据：**裁上下文要按"信息半衰期"分层**——图像衰减最快，文本动作次之，结论不该裁；一刀切删整步会把"为什么这么做"一起删掉。**提升层**：工作流。

## r1142C · 空闲也在烧钱：先把"谁在没有用户输入时发请求"列清（来源：Claude Code《Manage costs effectively》https://code.claude.com/docs/en/costs 2026-12-07 实拉；逐串命中 `each teammate runs its own context window and keeps consuming tokens until it exits` / `they all send a request with your full context` / `Goal check-ins fire up to 3 times per goal` / `Session-scoped scheduled tasks fire while idle` / `a new turn is sent`）

- **★按"触发者"枚举空闲成本，而不是按"会话"看**：即使没人打字，下列路径仍各发一次带全量上下文的请求——会话级定时任务到点在空闲时触发；跨会话消息以"新的一轮"投递；goal check-in（每个 goal 最多 3 次，可用 `CLAUDE_CODE_GOAL_CHECKIN_MINUTES=0` 关）；每个子代理/动态工作流各自发自己的请求；每个 teammate 保留自己的上下文窗口，直到退出都在烧。→ 判据：**先列触发者清单再谈优化**——只盯着"当前会话多长"会漏掉后台触发器；常驻型定时任务应按"每次触发=一次全量上下文"计价，能合并触发条件就合并。**提升层**：工作流（成本归因）。
- **★并行代理是乘数不是加数**：官方给的数量级是 agent teams 在 plan 模式下约 **7× token**，因为每条 teammate 都自带上下文并持续计费到退出。→ 判据：**开并行前先算"人数×存活时长"**，不是"人数×单次"；收工要显式终止 teammate，否则挂着的空转比任务本身贵。**提升层**：工作流／可复用 Skill（并行度预算）。
- **★停机超过缓存寿命，第一条消息全量重算**：缓存过期后恢复会话，首条请求按未命中全价计。→ 判据：**长间隔恢复的场景别把"接着聊"当免费**——要么在寿命内继续，要么预期一次全价首包；批量任务宁可连续跑完，不要分多段隔夜续。**提升层**：工具（成本预期）。
- **判非**：与 r1135C「使用归因是占比不是节省额」分工——那条讲份额怎么读，本条讲"空闲触发者枚举 + 并行乘数"，重叠 <30%。

## r1143C · 启用插件按回合收"目录税"：未使用的技能描述也计入上下文（来源：Claude Code《Plugins overview》https://code.claude.com/docs/en/plugins 2026-12-07 实拉；逐串命中 `the name and description are in Claude's context on every turn`、`even in sessions where nothing from the plugin runs`、`Not used recently`）

- **★插件的成本与"用没用"无关，只与"开没开"有关**：插件一旦启用就是**每个会话**的一部分；其中每个可被自动调用的组件（skill / agent / command）的 name + description 都会在**每一回合**进入上下文并计费，即便本次一条都没跑。全文只在真正调用时加载——所以成本是"常驻目录 + 按需正文"两段，而非"用到才算"。→ 判据：**装插件先算常驻目录税，再谈功能**；技能描述当广告词写会持续收费。→ 提升层：模型/工作流。
- **★治理动作是"停用"不是"卸载"**：`/plugin` 的已安装页有 **Not used recently** 分组专列可以关掉的插件；官方市场在安装前给 **Context cost** 估算；`claude plugin disable` 可保留安装状态只停加载。→ 判据：**每月按"最近未使用"清单停用，而不是攒到重装**；卸载会丢配置，停用不会。→ 提升层：工作流。
- **★安装作用域决定"谁来付这份税"**：user 作用域=本机所有项目都开（且终端、桌面端本地会话、VS Code 扩展共用同一份设置，一处装三处生效）；project 作用域=写进提交的 `.claude/settings.json`，但每个协作者仍要在自己机器上装；local=只在本仓库对自己生效。云端会话（claude.ai/code）**不读**本地设置的插件。→ 判据：**跨项目通用的才装 user，仓库专用的一律 project/local**，别让一次性插件常年常驻。→ 提升层：工作流。
- **判非**：与既有"working memory 的 context cost 随长度上升"（SKILL:1955，讲会话内记忆分层）分工——那条讲上下文里已有内容的膨胀，本条讲"没被调用的插件描述也在收费"，重叠 <25%。

## r1144B · MCP 描述按"是否经 tool search 加载"分两档截断，检索词必须前置；输出上限是 token / 字符 / 字节四道门（来源：Claude Code《Connect Claude Code to tools via MCP》2026-12-07 实拉；逐串命中 `4,096 characters` / `16,384 characters` / `reads only the part within the shorter limit` / `50,000 characters` / `16 MiB` / `first 5,000 and last 5,000`）

- **★MCP 描述不是"写多少读多少"，而是按加载方式分两档硬截**：server instructions 与**upfront 加载**的工具描述截到 **4,096 字符**；**经 tool search 加载**的工具描述截到 **16,384 字符**；而工具检索匹配时**只读较短那一档**——所以可被搜到的关键词（任务词、能力词）必须放在描述最开头，写在 4,096 之后的检索词等于没写。`CLAUDE_CODE_MAX_MCP_DESCRIPTION_LENGTH` 一个值**同时改两档**（设 8192 会抬高前者、压低后者）。版本边界：v2.1.296 前短档是 2,048；v2.1.295 前所有描述都按短档截。
- **★输出上限是四道独立的门，不是"一个 token 上限"**：① 超过 10,000 token 在 transcript 里给警告；② 默认上限 25,000 token（`MAX_MCP_OUTPUT_TOKENS`，但工具自带 `anthropic/maxResultSizeChars` 时按注解走文本阈值）；③ **成功的纯文本结果一旦超过 50,000 字符就落盘**，与 token 数无关、改 token 变量也改不了它；④ HTTP/SSE 单响应超 16 MiB 直接停止读取并判失败、WebSocket 单消息超 16 MiB 断连；⑤ 错误结果超过约 11,000 字符只保留**首 5,000 + 尾 5,000**，中间用"删了多少字符"标记。
- **判据**：**限流要按计量单位分别设，token 门挡不住字符爆炸**——一个装满短 token 的 JSON 可以在 token 没超时先撞 50k 字符；排障时先问"撞的是哪道门"（token / 字符 / 字节 / 错误文本），再决定是调变量、加注解还是让服务端分页。**提升层**：工具（描述预算）/ 工作流（上限分层）。
- **判非**：r208C 已落"10k 警告 / 25k 上限 / `maxResultSizeChars` / 落盘替换"主干，本条补**两档描述截断 + 检索词前置 + 50k 字符独立门 + 16MiB 与错误文本掐头留尾**，增量 >40%，合并保留。

## r1147B 摘要走「热请求」：把摘要当成会话的下一次正常请求，命中前缀缓存（来源：OpenClaw《Compaction》"Warm request compaction" 2026-12-07 实拉）

- **原文事实**：「the boundary sends the summary request as the session's next normal request: the same system prompt, tools, request parameters, cache markers and every earlier message, plus one appended user item with the summary instructions」——因为前缀完全一致，提供方直接读自己的 prompt cache，「compaction costs about as much as one cached turn instead of a separate summarizer request」，而且模型看到的是**全史**而不是抽样后的片段。
- **原文事实·失效条件**：若这次回复调用了工具、撞到输出上限、或没有文本，则什么都不保存，退回有界的客户端摘要器；属于独立 compaction model / 外部引擎 / memory-flush 的回合不使用热请求。
- **判据**：① 想省钱的摘要不该另起一次干净请求，而应**复用同一前缀**再追加一条指令——省的是缓存命中，不是摘要长度。② 任何破坏前缀的动作（改 system prompt、换工具清单、改参数、换模型）都会让这个优化归零，等同重新全量读一次。③ 热请求失败要能无声退回有界摘要器，不能因为「省钱的路径失败」就把整轮任务挂掉。
- **边界**：热请求的输入是完整历史，若历史已超模型窗口则根本发不出去——所以热请求只适合「接近但未溢出」的场合，真正溢出仍要前置裁剪。
- 提升层：工具 / 工作流。

## r1149C（Claude Code《Workflows · Prompt caching in a fan-out / Behavior and limits》`https://code.claude.com/docs/en/workflows`，2026-12-07 实拉）

原文逐串：
- `Agents in the same run can read each other's prompt cache.`
- `Two agents that run with the same model, effort level, agent type, tools, output schema, and working directory build the same tools-and-system-prompt prefix, so an agent that starts after a matching sibling's response has begun reads that sibling's cache on its first request.`
- `A workflow agent's requests fall outside the main conversation's cache TTL bucket, so its cache holds for five minutes by default, including on a Claude subscription. To keep it for an hour, set subagentPromptCacheTtl to 1h. The API bills 1-hour cache writes at a higher rate.`
- `When a fan-out starts several matching agents at once, Claude Code holds all but the first until the first agent's response begins, then releases the held agents together so their first requests read the shared prefix instead of each processing it uncached.`
- `Claude Code caps the hold at CLAUDE_CODE_WORKFLOW_PREFIX_STAGGER_MS milliseconds, 5000 by default. Set it to 0 to disable the hold.`
- `Up to 16 concurrent agents by default, fewer when Claude Code has fewer CPUs available` / `set CLAUDE_CODE_WORKFLOW_MAX_CONCURRENT_AGENTS to a value from 1 to 256`
- `Up to 4,096 items in a single parallel() or pipeline() call: the runtime rejects a longer list with an error` / `A silent cap would drop part of the workload without telling the script`
- `1,000 agent() calls per run` / `Prevents runaway loops`

## r1151C

> 来源：Claude Code 官方文档 Manage costs（`code.claude.com/docs/en/costs.md`，47,403 字节 / 47,104 字符）与 Hooks reference `PostToolBatch` 节，2026-12-07 r1151C 独立 curl 实拉，逐串命中。

- "Instead of Claude reading a 10,000-line log file to find errors, a hook can grep for `ERROR` and return only matching lines, reducing context from tens of thousands of tokens to hundreds."
- "A PreToolUse hook can rewrite the command before it runs, for example appending `2>&1 | tail -n 100` to a test command, so the model never sees the full output."
- Hook output shape: `{"hookSpecificOutput": {"hookEventName": "PreToolUse", "updatedInput": {...}}}` — the new input is merged into `tool_input` before the tool runs.
- Verification: run with `claude --debug-file ./claude-debug.txt`; the log contains a `modified tool input keys` line listing the fields that changed (e.g. `command`).
- "PostToolUse fires once per tool, which means it fires concurrently when Claude makes parallel tool calls. PostToolBatch fires exactly once with the full batch."
- "PostToolBatch is the right place to inject context that depends on the set of tools that ran rather than on any single tool. There is no matcher for this event."
- "`tool_response` contains the same content the model receives in the corresponding `tool_result` block ... For `Read`, that means line-numbered text rather than raw file contents."
- "The `tool_response` shape differs from `PostToolUse`'s... `PostToolUse` passes the tool's structured `Output` object."
- "`additionalContext` — Context string injected once before the next model call."
- "Returning `decision: \"block\"` or `continue: false` stops the agentic loop before the next model call."

## r1152A

> 来源：Claude Code 官方文档 MCP（`code.claude.com/docs/en/mcp.md`），2026-12-07 r1152A 实拉 191,057 字节，逐串命中。

- "Output warning threshold: the transcript viewer displays a warning when any MCP tool output exceeds a fixed 10,000 tokens"
- "Configurable limit: you can adjust the maximum allowed MCP output tokens using the `MAX_MCP_OUTPUT_TOKENS` environment variable"
- "Default limit: the default maximum is 25,000 tokens"
- "Tools that set `anthropic/maxResultSizeChars` use that value instead for text content, regardless of what `MAX_MCP_OUTPUT_TOKENS` is set to."
- "Claude Code saves a successful result with no image content to a file once it's longer than 50,000 characters, whatever its token count."
## r1152B

> 来源：Claude Code 官方文档 Statusline（`code.claude.com/docs/en/statusline.md`），2026-12-07 r1152B 实拉 62,656 字节，逐串命中。

- "The status line is a customizable bar at the bottom of Claude Code that runs any shell script you configure. It receives JSON session data on stdin and displays whatever your script prints."
- "Configure a custom status bar to monitor context window usage, costs, and git status."

## r1153A

> 来源：同上《Skill descriptions are cut short》《Find unused skills》，2026-12-07 r1153A 实拉，逐串命中。

- "The budget scales at 1% of the model's context window."
- "When the listing overflows, Claude Code drops descriptions starting with the skills you invoke least, so the skills you use most keep their full text."
- "The listing always contains every skill name."
- "The Skills row in `/context` reports the size of the listing after the budget is applied, so it matches what the model receives."

## r1153B

> 来源：同上《Context engine · ownsCompaction: true》，2026-12-07 r1153B 实拉，逐串命中。

- "When a request extends a matching measured prefix from the current run, the host anchors its estimate to that provider usage and counts the appended content."
- "Otherwise, it estimates the actual system prompt, messages, and tools afresh."
- "Requests that exceed the host's prompt budget enter recovery before reaching the provider. The engine's `estimatedTokens` does not control this decision."

## r1154A · 工具面按轮收窄、工具结果在落盘前变换：`toolsAllow` 空数组=不挂可选工具，`tool_result_persist` 是同步改写点（来源：OpenClaw《Agent loop · Hooks / Tool execution》`docs.openclaw.ai/concepts/agent-loop.md` 2026-12-07 r1154A 实拉；逐串命中 `narrow it with toolsAllow` / `An empty toolsAllow submits no optional tools` / `Unsupported runtimes reject restrictive values instead of ignoring them` / `Synchronously transforms tool results before they are written` / `Tool arguments are validated against the tool's schema before execution`）

**做法**：工具定义本身就是上下文成本。按轮动态收窄：在 `before_prompt_build` 阶段只提交本轮需要的可选工具（空数组 = 一个可选工具都不挂）；运行时若不支持收窄，必须显式拒绝该配置而不是静默忽略，否则你以为收窄了、实际全量在跑。工具结果在写入会话前用 `tool_result_persist` 同步变换（裁剪、脱敏、结构化），不要等下一轮再压缩。

**落地判据**：① 收窄要可验证——看实际提交的工具清单，不看配置意图；② 结果变换放在持久化边界，一次生效、后续所有读取都受益；③ 参数按 schema 在调用前校验，别把结构错误留到执行后才发现。

**提升层**：工具（工具面预算）+ 工作流（结果落盘治理）。

## r1154B · 双输出端口等于双次模型调用：只要结构化数据就只接结构化端口，抽取行为由「输出格式说明」控制而非改 schema（来源：Langflow《Use Langflow agents · Agent component output》`docs.langflow.org/agents` 2026-12-07 r1154B 实拉 5,624 字节；逐串命中 `Both outputs can be connected at the same time, but each output produces a separate LLM call` / `If you only need structured data, connect Structured Response only` / `This does not modify the schema defined in Output Schema` / `the extraction behavior is configured in the Output Format Instructions field`）

**做法**：同时接"文本回复"和"结构化回复"两个端口时，不要以为是一次调用的两种视图——每个端口各自触发一次独立 LLM 调用，token 与延迟都翻倍。只要下游要的是结构化数据，就只接结构化端口，文本端口断开。结构化抽取的行为由"输出格式说明"这段提示控制，schema 只定义字段与类型；想改抽取口径改提示，不要改 schema。

**落地判据**：① 多端口要按"是否各自起调用"核对，不按界面上的连线直觉；② schema 是契约、提示是行为，两者分离维护，改一个不影响另一个；③ 同一份内容既要给人看又要给程序用时，先取结构化结果再本地渲染，别让模型生成两遍。

**提升层**：工具（调用成本）+ 工作流（输出端口设计）。
## r1158A-3 · 自动化跑批的计量与续跑：从 JSON 输出取 cost/turns/session_id，按 session 续跑复用上下文，审批外置成工具（来源：docs.claude.com/en/docs/claude-code/headless 2026-12-07 r1158A 实拉，JSON 输出字段 `total_cost_usd` / `num_turns` / `duration_api_ms` / `session_id`；`--resume <session_id>`；`--permission-prompt-tool` 为 MCP tool for handling permission prompts, only with `--print`）

**做法**：① 脚本化跑批不要只截最后一段文本，取 JSON 里的 `total_cost_usd` / `num_turns` / `duration_api_ms` 建每次基线；成本异常先看 `num_turns` 是否暴涨（多轮空转比单价更贵）；② 多轮同一任务用 `session_id` + `--resume` 续跑，复用已有上下文，不要每轮重新灌一遍；③ 无人值守只给最小 `--allowedTools` 白名单（可按命令粒度如 `Bash(npm install)`），权限询问交给 `--permission-prompt-tool` 指定的 MCP 工具处理，而不是开全放行；④ 要边跑边判用 `stream-json`，首条是 init、末条是带统计的 result。

**落地判据**：自动化成本按「每次运行的结构化字段」核算，不按感觉；续跑必须带 session id，不靠重放 prompt 重建上下文。

**提升层**：工作流（自动化计量与续跑）+ 工具（审批外置通道）。

## r1160C-1 · 把"每台机器的差异"挤进第一条用户消息（来源：docs.claude.com/en/docs/claude-code/cli-reference 2026-12 r1160C 实拉；逐串命中 `--exclude-dynamic-system-prompt-sections Move per-machine sections from the system prompt (working directory, environment info, memory paths, git-repo flag) into the first user message` / `Improves prompt-cache reuse across different users and machines running the same task` / `Only applies with the default system prompt; ignored when --system-prompt or --system-prompt-file is set` / `Use with -p for scripted, multi-user workloads`）

- **缓存失效的根因常是系统提示里那几行动态值**：工作目录、环境信息、记忆路径、是否 git 仓——同一任务换机器/换人就不一样，前缀全废。
- **这个开关把它们挪到首条用户消息**，系统提示变成跨机器一致的前缀，缓存才能复用。
- **只对默认系统提示生效**：一旦用了 `--system-prompt`/`--system-prompt-file`，此开关被忽略——自定义提示要自己保证前缀稳定。
- **判据**：多用户/多机器跑同一脚本（`-p`）才值得开；单人单机收益有限。
- **提升层**：工具 + 工作流（成本）。触发词：exclude-dynamic-system-prompt-sections、跨机器前缀缓存、动态段移入首条用户消息、仅默认系统提示、-p 多用户脚本。

## 答案按问题的实际需要分档，别一律出报告（来源：GitHub `simota/agent-skills` 的 `lens` 交互问答段，2026-09-16 实拉）（细则已下沉 KB）
- 完整论证见 [references/knowledge-base.md](references/knowledge-base.md) §答案按问题的实际需要分档，别一律出报告（来源：GitHub `simota/agent-skills` 的 `lens` 交互问答段，2026-09-16 实拉）。

## 压缩只付在本次变更范围内，不许从没被点名的内容里"筹"token（来源：neolabhq/context-engineering-kit·`.claude/rules/scope-bounded-token-budget.md`，2026-09-17 实拉）（细则已下沉 KB）
- 完整论证见 [references/knowledge-base.md](references/knowledge-base.md) §压缩只付在本次变更范围内，不许从没被点名的内容里"筹"token（来源：neolabhq/context-engineering-kit·`.claude/rules/scope-bounded-token-budget.md`，2026-09-17 实拉）。

## 配额的粒度决定公平性：共享池式（per-run）配额下单个大户可饿死全部，须下沉到逐单元（per-step）；大载荷外置传引用而不是塞进记录（来源：www.activepieces.com/docs/install/troubleshooting/truncated-logs.md 2,279B，2026-10-01 r340C 独立 curl 实拉逐串命中）
- **原文**：①「Flow runs have a maximum log size (default **25 MB**) ... truncating large step **inputs** — you'll see `(truncated)` in place of the original value」；②「step input values are replaced with `(truncated)`, **starting from the largest**, until the run fits」；③「A planned enhancement will move this limit **from per-run to per-step**, giving more granular control over how much data each step can retain」；④「prefer passing files between steps using the built-in file storage ... **rather than embedding raw bytes in step outputs**」。
- **判据**：① **同一份预算，按什么粒度切，决定了谁能抢到**：按整次运行（per-run）设总量，一个肥步骤就能吃光所有人的额度，其余步骤表现为"莫名其妙被截"——而它们本身一点都不大。⇒ 设预算时先问粒度：共享池式配额必然带来大户饿死小户，逐单元配额才可控；看到"某些内容被无故截断"时，先查是不是被同一池子里的其他人挤掉的。② **降级要有可见顺序并且可解释**：从最大的开始截、截到装得下为止，每一步都留 `(truncated)` 占位。⇒ 被压缩方要能一眼看出"这里原本有东西、被截了"，而不是看到空值以为是本来就没有。③ **大体量载荷的正确归宿是外置存储 + 传引用**，不要把原始字节塞进运行记录/上下文。⇒ 凡是"把大文件 base64 之后放进某条记录"的设计，都会在某个阈值上把整条链路撑爆；引用进记录、实体进存储。④ 与 §有损压缩须留省略标记 同源：那一条管"标记与计量"，本条管"配额粒度与依赖侧不可截"。
- **提升层**：工具/工作流。触发词：per-run 配额、per-step 配额、大户饿死小户、从最大的开始截、truncated 占位、大载荷外置传引用、配额粒度。

## 提示面按运行角色分档；技能目录预算与运行时摘录预算是两个池（来源：docs.openclaw.ai/concepts/system-prompt.md 25,568B，2026-10-01 r342A 独立 curl 实拉逐串命中）

- **原文**：①「The runtime sets a `promptMode` per run (**not user-facing config**): `full` (default): all sections above. / `minimal`: used for sub-agents; omits the memory prompt section (bundled as **Memory Recall**), **Model Aliases**, **User Identity**, **Assistant Output Directives**, **Messaging** ... / `none`: returns only the base identity line.」；②「**Sizing is owned by the skills subsystem, separate from generic runtime read/injection sizing**」+ 双列表「Skills prompt budget `skills.limits.maxSkillsPromptChars` | Runtime excerpt budget `agents.defaults.contextLimits.*`」；③「The runtime excerpt budget covers `memory_get`, **live tool results**, and **post-compaction `AGENTS.md` refreshes**.」
- **判据**：① **省 token 的第一刀是「按运行角色分档」，不是按全局开关**——full/minimal/none 三档由运行时按单次 run 推导（子代理自动落 minimal），不是让用户配的开关。⇒ 同一份提示别无差别塞给所有执行体；给子代理 / 心跳 / 后台轮次单独配档，把「身份、记忆提示、输出指令」这些非必要节整段省掉。② **预算是分域的多个池，不是一个总池**——技能目录提示与运行时摘录各自独立计量，不能拿一个池的余量去补另一个池的超额。⇒ 归账时分开记：「技能列表变长」与「工具结果变大」是两笔账，压一个不会救另一个。③ **运行时摘录池把「检索、实时工具结果、压缩后重载」归到同一池**⇒ 这三者互相挤占，属同一个监控对象；压缩后刷新 AGENTS.md 也算进这个池，不要以为它免费。
- **提升层**：模型/工具。触发词：promptMode、角色分档、sub-agent minimal、技能提示预算、运行时摘录预算、预算分域、post-compaction refresh。

## 隐性成本与剥离层：工具 schema 看不见但计入；指令不进模型输入（来源：docs.openclaw.ai/concepts/context.md 10,756B，2026-10-01 r342C 独立 curl 实拉逐串命中）

- **原文**：①「Tools affect context in two ways: 1. **Tool list text** in the system prompt (what you see as "Tooling"). 2. **Tool schemas** (JSON). These are sent to the model so it can call tools. **They count toward context even though you don't see them as plain text.**」+「`/context detail` breaks down the biggest tool schemas so you can see what dominates.」；②「**Directives**: `/think`, `/fast`, `/verbose`, `/trace`, `/reasoning`, `/elevated`, `/exec`, `/model`, `/queue` are **stripped before the model sees the message**. Directive-only messages persist session settings. Inline directives in a normal message act as per-message hints.」
- **判据**：① **算 token 账时最大头常常是看不见的那部分**——工具 schema 以 JSON 发送、不作为可见文本出现，却同样计入上下文。⇒ 省 token 不能只盯正文长度；先拆「可见文本 / 不可见 schema」两笔账，通常 schema 才是大头（用 `/context detail` 这类按 schema 拆解的手段定位）。② **能放进剥离层的就别写进正文**：指令在模型看到消息之前被剥离，持久设置走 directive-only 消息、一次性偏好走内联提示。⇒ 反复写进正文的「请如何如何」应该升级成设置项或指令层，正文只留真正需要模型理解的内容；这是把稳定偏好从每次输入里搬出去的标准手法。③ **剥离层有两种作用域**：单独一条指令=持久化会话设置，内联指令=只对当前这条消息有效。⇒ 放剥离层时要选对作用域，否则要么污染后续所有轮次，要么每次都重新说一遍。
- **提升层**：模型/工具。触发词：工具 schema 隐性成本、可见文本 vs 不可见 schema、指令剥离层、directive-only 持久化、内联提示作用域。

## 回收有自身成本；稳定窗口按回合推进且非目标也占配额（来源：docs.openclaw.ai/concepts/session-pruning.md 10,717B，2026-10-01 r343A 独立 curl 实拉逐串命中）

- **原文**：①「**Clearing invalidates the prompt cache from the first cleared result**; `clear_at_least` prevents a clearing event that would **remove too few tokens to justify the new cache write**.」；②（图像清理）「It preserves the **3 most recent completed turns** byte-for-byte so prompt cache prefixes for recent follow-ups stay stable. **This count includes all completed turns, not just image-bearing ones, so text-only turns consume the window too.**」「The window **advances only when a new user turn begins, never within a tool loop**.」
- **判据**：① **回收不是越勤越好——回收本身有成本，必须设"最小收益门槛"**：清掉内容会让缓存从第一个被清处失效，若这次只清下一点点 token，省下的远不够重写缓存的开销。⇒ 任何裁剪/清理/重建动作都要问"这次动作自身的代价是多少、最小要回收多少才划算"；低于门槛宁可不动，让 TTL 时钟继续走。② **稳定窗口按"回合"推进，且被计入的不只是目标对象**：保活窗口以"最近 N 个已完成回合"计，纯文本回合同样消耗窗口配额，且窗口只在新用户回合开始时推进、绝不在工具循环内推进。⇒ 设计保活/缓存窗口时，推进的时钟必须锚在**语义边界**（用户回合）而不是步骤边界，否则同一回合内的多次工具调用会把本该稳定的前缀一路推走；同时必须明确**哪些内容计入窗口**——含不含非目标对象，决定了窗口实际能保住多少。
- **提升层**：模型/工具。触发词：回收成本、clear_at_least、最小收益门槛、缓存失效、稳定窗口按回合、文本回合也占配额、窗口不在工具循环推进。

## 安装其实是三件可分离的事，只有「自动触发」才付常驻 token（来源：arXiv 2608.12610 43,603B，2026-10-01 r348C 独立 curl 实拉，`three separable functions` / `100 reliable trigger slots` / `Install less, use more` 逐串命中）
- 判据：① **记账要按三件事分档**：安装把「内容 / 持久化 / 自动触发」捆在一起，但**只有自动触发需要提示词常驻**，且常驻槽位少于 100 个、描述一旦装上就持续占位竞争。⇒ 需要一次性的内容就用「读一次」，需要目录级复用就做菜单化目录（不必 all-or-nothing），**只有真正要被自动唤起的东西才付常驻成本**。② **路径寻址可以替代安装**：任给一个路径即可读取并使用技能，不入清单、不占常驻；把副本 vendor 进 Git 跟踪树时，唯一付出常驻成本的是那一行 .gitignore 式条目。③ 与既有「按需加载零常驻」分工：那条讲预算比例，本条讲**成本可以被拆成三件可分离的事** —— 判「这个技能贵不贵」先问它要的是哪一件。
- 提升层：工作流/可复用 Skill。触发词：安装三件事可分离、只有自动触发付常驻、100 槽位、路径寻址替代安装、Install less use more、菜单化目录。

## 子系统净成本须与「零检索」基线并排报；只报绝对省额会掩盖"省了但离最优仍远"（来源：Qoder r400-Q/r401-Q 审计净新，2026-10-03；与 §工具 schema 隐性成本 互补——那条拆"可见/不可见"两笔账，本条加"有/无该子系统"的对照基线）

- **检索/注入这类子系统的成本要配「零检索」对照基线**：优化后费用从 $51.30 降到 $27.54 看似省了，但距"零技能控制"基线只差 $0.50 ⇒ 只报"省了多少"会掩盖"离最优还差很远"；每个开销子系统都报「带它 / 不带它」两条线，差额才是该子系统真实净成本。
- **对照基线要并排呈现，不能只给优化后绝对值**：读账的人需要同时看到"用了子系统的成本"和"完全不用的成本"，才能判断该子系统值不值；单给一个绝对数，省 token 的成效无法被独立核验。
- 提升层：模型/成本。触发词：子系统净成本、零检索基线、并排对照、优化后绝对值≠净收益。

## 「检索不到」不能当「不存在」：任何索引型信源的否定结论都必须先核覆盖度字段，否则是把截断当成了空集（来源：docs.openclaw.ai/tools/skills.md 48,311B，2026-10-10 一手 curl 逐串命中 `Body indexing reads at most 1,024 skills in name order, four at a time` / `Each body contributes at most 16 KiB` / `keep their total at most 4 MiB` / `coverage` reports `bodyIndexed`, `metadataOnly`, and `truncatedBodies` / `An empty result with partial coverage does not prove that no applicable skill exists`；r486B 落地）
- **实证**：官方索引有**硬预算**——正文索引至多 **1,024** 个技能（按名字序）、每次并发 4 个、每个正文至多 **16 KiB**、总量压到 **4 MiB** 以内；名字与描述权重是正文的 2×；`coverage` 字段显式枚举 `bodyIndexed` / `metadataOnly` / `truncatedBodies`；官方警告原句「**An empty result with partial coverage does not prove that no applicable skill exists.**」，并说明索引限制不截断 `skills_read`（>256 KiB 的指令是拒绝而非截断）。
- **判据**：① **空结果有两种成因，必须先看 coverage 再下结论**："确实没有"与"有但没被索引/被截断"在返回面上同形 ⇒ 报"库里没有相关技能"之前必须先读覆盖度，否则等于把索引预算不足误报成能力缺失。② **索引预算是本库自身的规模税**：1,024 个 / 4 MiB 意味着技能库增长到一定规模后**超出部分天然不可检索** ⇒ 库规模不只是 token 成本问题，它直接决定可发现性；超限时要有"哪些技能没进索引"的可见面，而不是静默。③ **截断（truncated）与未索引（metadataOnly）要分开报**：前者是"看到了一半"，后者是"只知道名字" ⇒ 两者对结论的削弱程度不同，合并成一个"可能不全"等于放弃诊断。④ **拒绝优于静默截断**：`skills_read` 对过大指令是**拒绝**而非截断 ⇒ 取不到就说取不到，比返回半份内容让下游误判安全得多；本库落地：任何预算受限的读取，超限即显式失败并说明上限值。⑤ **"权重 2×"说明检索面本身是可调的**：名字/描述权重高于正文 ⇒ 想让超预算的技能仍可被找到，正确做法是提高名字与描述的可判别性，而不是加长正文。
- **与既有能力分工**：§r485B「目录计数是时变量须带取数日期」管**计数口径**；本条管**否定结论的成立条件**——那条防"拿两个总体比"，本条防"拿截断当空集"。
- 提升层：工具（检索与索引预算）/ 可复用 Skill（结论成立条件）。触发词：1,024 skills、16 KiB、4 MiB、partial coverage、empty result does not prove、coverage bodyIndexed metadataOnly truncatedBodies、截断不等于空集、索引规模税、超限显式拒绝。

## 探测模型已知度再决定描述量（knowledge probing）：不重复描述模型已知内容（来源：WaytoAGI 文章精选《Prompt 进阶——提示链与多提示词协同》2026-06-20 实拉）

省 token 的第一刀是"别解释模型已经知道的东西"：常见名词、方法、概念模型已知——对这些内容做详细描述是纯浪费。做法：拿不准时**先简单询问模型"你知道 X 吗"**，能正确回答 → 说明已知 → 跳过描述直接引用；中文提示词转英文通常还能再省。

- **判据**：写 prompt 前先过一遍"这段背景模型真的不知道吗？"——教科书式常识、业界通用术语、上轮已给过的上下文都是已知项；只有领域特有、非公开、刚变更的信息才值得描述。
- **与既有省 token 规则分工**：§只注入相关 管"选什么进"，本条管"已知内容一个字都不写"——同属输入侧，但判据不同（相关性 vs 已知度）。
- **提升层**：模型 / 提示工程。触发词：knowledge probing、已知度探测、模型已知内容不重复描述、先问再写、中文转英文省 token。

## Agentic loop 循环上下文压缩四件套：语义摘要引用 / 相关性裁剪 / 模板骨架化 / 多模型级联（来源：neura.market《Prompt Compression: Cut Agentic Loop Costs》2026 实拉，r540B 落地）

agentic loop（每轮循环读上下文）是账单黑洞：单轮 12k token 的成本案例。四件套逐层压缩：① **语义摘要**——循环上下文压成 150-token 摘要 bullet，且**引用 summary ID** 而不是每次重放全文（引用 vs 重放的差异就是省下的量）；② **动态裁剪**——给每条上下文打相关性分 0-10，保留 top 80%，代价是 5-8% 精度损失，**必须 A/B 验证值不值**；③ **模板骨架化**——把循环提示改成 Task/Data/Rules/Output 四段填充式，token 约 -45%；④ **多模型级联**——mini 模型负责压上下文、贵模型负责推理，成本 -70%（与 §两阶段模型路由互补：那条管"路由时机"，本条管"级联的压缩职责"）。

- **判据**：① 循环上下文先问"能不能引用不重放"——summary ID 引用是四件套里最便宜的一刀，优先做。② 动态裁剪必须带精度代价声明：裁剪前先 A/B 测"裁了之后结果变没变"，5-8% 的代价不是白送，是明码标价的选择。③ 模板骨架化只适用于**结构稳定**的循环提示；任务内容本身千变万化时骨架不成立。④ 级联的省是"便宜的干粗活、贵的干细活"——分界不清时级联反而双份成本。
- **提升层**：模型 / token 治理。触发词：agentic loop 循环压缩、summary ID 引用、相关性打分裁剪、top 80% 保留、模板骨架化 Task/Data/Rules/Output、多模型级联压上下文、5-8% 精度代价需 A/B。
- **r630B · 停止决策不得用「模型说读够了」当门：verbalized confidence gate 过早停止率 8.4%–45.6%，而 ACS（探测答案置信且稳定）0%–12% 且是唯一匹配/超过 full-reading 精度的停止策略**（来源：arXiv 2609.34590，Qoder r667-Q-C 提名·WB 审计代落；LongBench-v2 全量 + 2 frontier 模型，仅需输出侧 log-prob，跨模型共用配置）。判据=停止门必须是可测的「答案状态稳定性探测」，不是模型自陈充分性；且停止策略本身须独立评估（停太早会虚假省算力）——与 §推理时扩展与过思考（mts 1.69.1 Nelson–Narens 监控/控制分离）分工：那条管元认知监控，本条管停止门的实证下限。提升层：模型 / token 治理（停止决策）。触发词：ACS、verbalized gate 过早停止、答案稳定性探测、停止策略独立评估。

## 成本感知蒸馏：per-step 成本 + Preserve/Prune/Repair 三补丁（来源：arXiv 2604.23853《ClawTrace: Cost-Aware Tracing for LLM Agent Skill Distillation》2026 实拉，r652C 落地，与 §成本四层分工——那边管"每一层都主动选择"，本条管"技能提炼时按步骤成本剪枝"）
- **没有 per-step 成本就分不清"补缺"与"剪贵"**：**skill-distillation 流水线缺每步成本信号，就无法区分"加缺失步骤修 bug"与"删一个昂贵但从没影响结果的步骤"**（ClawTrace）→ 判据：**学习一条工作流/技能时给每个步骤挂成本（token/延迟/调用）**；无成本标签=剪枝与补漏全靠猜。
- **三补丁类型**：**Preserve 补丁保留导向成功的步骤；Prune 补丁删昂贵且无关紧要的步骤（必须附对具名高成本步骤的反事实论证）；Repair 补丁基于 oracle 证据修失败**（ClawTrace CostCraft）→ 判据：**删步骤必须给"删了它结果不变"的反事实论证**；说不清删了不影响结果=不许删。
- **剪枝规则可跨任务转移，保序规则反而过拟合**：**同一技能应用到 30 个无关任务时，prune rules 跨 benchmark 转移并砍 32% 中位成本；preserve rules 基于 benchmark 特有惯例，在新任务类型上引发回归**（ClawTrace 消融）→ 判据：**通用化优先剪"冗余开销"，慎保留"特定惯例"**；把某任务集的成功惯例固化为普适规则=换任务就回归。
- **成本标签聚合找低效点**：**每 span 挂成本 tag（tokens_input×price_input + tokens_output×price_output），按 session/任务类型/agent 聚合——识别"简单任务吃大量 token"的低效 agent**（Ayi NEDJIMI《LLMOps Monitoring》2026）→ 判据：**成本按任务类型聚合对比，不是看单次调用**；单次便宜但高频=总账最大头。
- **提升层**：工具 / token 治理（成本感知提炼）。触发词：per-step cost、Preserve/Prune/Repair、反事实论证、成本标签聚合、低效 agent、成本感知蒸馏。

## r699B 下沉条目（1 点，KB-only：工作量四档只动广度深度、不动评审与审计；严格度是第二条轴）（原文在 references/knowledge-base.md）

## r701B 下沉条目（1 点，KB-only：measured/inferred/provider_reported/benchmark/observed/verified/unpriced 七档基座；聚合不许换基座；未知价格 0+unpriced；估计不许升级时间基座；省 token 要原始配对+质量复核）（原文在 references/knowledge-base.md）

## r701C 下沉条目（1 点，KB-only：四档深度 25/50/75/100% 先报估算再回答；散文词数×1.3、代码字符÷4；输出按复杂度 3–8×/8–20×/10–25×/15–40×/10–30× 给区间；已选档位静默沿用）（原文在 references/knowledge-base.md）

## r702B 下沉条目（1 点，KB-only：并行扇出的子任务各按全额申请共享额度＝消耗乘以扇出数；预算要按扇出显式切分记账，调大单泳道等待只会挂整轮；墙钟上限只到点返回不算数，非守护线程退出时 join 会把进程拖住，预算要能中断执行体）（原文在 references/knowledge-base.md）

## r710A 下沉条目（3 点，KB-only：有效窗口是任务的函数 / 规则预算按条数不按行数 / 多 agent 隔离自带 cache tax）（原文在 references/knowledge-base.md）

## r715B 下沉条目（3 点，KB-only：渲染后完整前缀=缓存键 / 最小长度按型号分裂且隐藏不计入 / 三档计费与断点回溯及排障三信号）（原文在 references/knowledge-base.md）

## r726C · 缓存的四条硬事实：换模型就换 lineage · 缺遥测不等于全量重算 · 工具定义是 pin · 系统提示预算有数（来源：docs.openclaw.ai `reference/prompt-caching` 395,167B / sha256 f507126eb04e + `reference/token-use` 280,902B / a43107595c19，2026-11-14 r726C 本轮实拉；逐串命中 `Changing the model always starts a different cache lineage` / `the absence of telemetry does not mean` / `The session checkpoint retains those description and schema bytes` / `bootstrapMaxChars`）

- **缓存连续性有三个杀手，前两个是配置不是内容**：`Changing the model always starts a different cache lineage`；改 thinking / reasoning level **即使 prompt 与模型不变**也可能失效；所以原文的建议是 `Start a new session for a planned change`——要换就换会话，别在原会话里试。注意失效只是"下一次请求 miss 这份缓存状态"，**不保证提前删除 provider 的旧条目**（它按自己的过期时间走）。→ 判据：**想省钱的会话不要在跑起来之后改模型或改思考档**；这两件事会把整段前缀变成冷启动。
- **缓存计数要认"来源优先级"，缺遥测不等于重算**：provider 暴露时归一成 `cacheRead` / `cacheWrite`；usage 摘要（`/status` 一类）在 live 快照没有缓存计数时回退到**最后一条 transcript usage 条目**，但**非零的 live 值永远优先**；OpenAI 兼容路由同时接受嵌套 `prompt_tokens_details.cached_tokens` 与顶层 `cached_tokens`（含 Together / StepFun 的写法）。原文明确：provider 不报缓存计数时命中率就是**未知**，`the absence of telemetry does not mean the provider processed every token again`。→ 判据：**没有数字就写"未知"**，别把"没报"当成"没命中"去做成本结论。
- **工具定义是会话级 pin，不是每轮重算**：会话建立时按当时工具面捕获定义（描述 + schema **字节**），`The session checkpoint retains those description and schema bytes` 跨后续发现与重连；选择/刷新桌面只把当前能力写进 **tool result**，**绝不重写定义**；不可用的动作返回**具名结构化拒绝**（说明当前可用动作）。失效条件只认 **provider 配置变化**，**设备就绪状态不算**；但真正的 config / skill / tool 刷新仍会生效——工具集不是永久冻结。→ 判据：**工具清单越稳定，前缀越可缓存**；每轮动态重排工具描述，等于每轮自毁缓存。
- **只有"实际压缩或 reset"才开新 prompt 系列，权限变更不必换 system prompt**：会话内的 bounded transcript reload **保留已接纳的历史边界**，即使压缩摘要落在加载窗口之外；`Actual compaction or reset starts a new prompt series`。权限变化通过**执行门 + 历史内指令更新**即时生效，不需要替换早先的 system prompt。→ 判据：**别用"重写系统提示"来改权限**——那既破缓存又不必要；也別把"重载历史"当成"换了新会话"。
- **系统提示预算有明确数字，且技能/记忆都只放指针**：每次运行重建 system prompt，含工具清单+短描述、**技能清单只放元数据**（说明按 `read` 按需加载，受 `skills.limits.maxSkillsPromptChars` 限制）、自更新指令、workspace 与 bootstrap 文件（`AGENTS.md` / `SOUL.md` / `IDENTITY.md` / `USER.md` / `BOOTSTRAP.md`，有则加 `MEMORY.md`）。大注入文件按 `agents.defaults.bootstrapMaxChars`（默认 **20,000**）截断，bootstrap 总注入受 `agents.defaults.bootstrapTotalMaxChars`（默认 **60,000**）封顶。有 memory 工具时原生 Codex turn **不粘贴原始 MEMORY.md**、只给一个指针；**小写 `memory.md` 永不注入**（它是 `doctor --fix` 的 legacy 输入）；`memory/*.md` 日常也不在 bootstrap 里；reset/startup 才可能注入一次性 startup-context 块。→ 判据：**按需加载不是口号，是字数上限**——把技能说明和整份记忆塞进系统提示，等于每轮都为它们付费。

- **提升层**：模型（缓存 lineage 与计数口径）/ 工具（工具定义 pin 与刷新边界）/ 工作流（系统提示预算分配）/ 可复用 Skill（按需加载的写法）。

## r728C · 用量与成本五条口径：中断不计 · total ≠ 窗口 · TTL 到期即全量重写 · 分档费率 · 压缩三档（来源：docs.openclaw.ai `reference/token-use` 280,963B / 36b3bccb05fe + `tools/tokenjuice` 241,567B / 6aafccc89482，2026-11-15 r728C 本轮实拉）

- **★流被打断就不算用量，中间快照不是用量**：最终 usage 报告没到，token 与成本**不可用**；中间 token 快照**不算完整 usage**，`/status` 会**清掉上一响应的计数**而不是继续显示；成本汇总只保留已完成响应的已知金额并**标注 aggregate incomplete**。→ 判据：**provider 报的终止 0 是测量值，初始化的 0 不是测量**；报账时把「未知」写成 0 比不写更糟。
- **★`usage.total` 与「当前上下文占用」是两个口径，不能互相推断**：provider 的 `usage.total` 含 cached input、output 与**多轮 tool-loop 的多次调用**，适合成本与遥测但**会高估实时窗口**；上下文显示与诊断用**最新一次请求的占用**（含其 completion 与保留的 reasoning），内置工具循环里由 provider 边界记录「该次测量 + 新追加项」。→ 判据：**回答「还剩多少上下文」只看窗口口径；回答「这次花了多少」才看 total**，混用会得出反向结论。
- **★缓存 TTL 到期等于全量重写，只有两条路可选**：① **保活**——心跳间隔设在 TTL 略下（1 小时 TTL 就设 55 分钟）以免整段 prompt 重写；② **剪枝**——开启 cache-ttl pruning，在 TTL 过期时先剪会话再重置缓存窗口，让后续请求复用刚缓存好的上下文。另可按 agent 单独设 `cacheRetention`（突发告警类设 `none`，省掉缓存写）。→ 判据：**隔离的定时 job 不会替别的会话保活**，别假设「跑过就有命中」，要按总用量比较；静默时段与繁忙延后都会让保活失效。
- **★分档计费按「请求的总 prompt 输入」选一档，选中费率作用于该请求全部桶**：档位由 uncached input + cacheRead + cacheWrite 之和决定，**output 不参与选档**；档区间半开 `[start, end)`，末档开口；turn 总额按每次模型请求分别求和并保留 tier / model 边界（工具循环与重试各自成段）。→ 判据：**只有聚合 token、没有逐请求成本时，分档成本应当省略**，不能把总量当成「一个大请求」去套档——那是系统性低估或高估。
- **★压缩只该动结果，不该动命令；且要分三档判断能不能压**：safe-inventory 策略——**精确文件内容读取保持原样**、**独立的仓库清单类命令可压缩**、**不安全的混合命令序列保持原样**；压缩发生在命令执行**之后**，只改回灌给模型的 tool_result，**不改 shell 输入、不重跑、不改 exit code**；规则缓存按「用过的不同工作目录数」（128）释放，忽略的 fallback 目录不计数，避免旧 worktree 的规则集无限增长，释放后当前项目在下一次可用结果上重载。→ 判据：**压缩的收益在「回灌」，风险在「判错能不能压」**——宁可原样，不要把混合序列压成看起来完整的摘要。
- **提升层**：模型（用量与窗口口径）/ 工具（缓存保活与压缩三档）/ 工作流（成本记账与分档求和）/ 可复用 Skill（省 token 的判定清单）

## r732C · 词元经济学四条判据：目录进缓存稳定前缀 · 常驻只放目录不放全量 schema · 压缩未必更省 · 深召回按"是否问过去 + 规则命中强度"升级（来源：docs.openclaw.ai `tools/tool-search` 322,120B / sha256 5fbb980a883d + `concepts/active-memory` 241,333B / 48ac71ea32ed，2026-11-09 r732C 本轮实拉；逐串命中 `Add a size-limited capability directory ... to the cache-stable system-prompt prefix` / `omits tools already exposed directly` / `Compaction is not always cheaper` / `runs its blocking recall sub-agent only when the message asks about the past and the rule-based memory lane found no strong trusted trigger match` / `Flat retrieval is strongest for direct fact matches and weaker on temporal and multi-session questions`）

- **★要省的常驻面是"全量 schema"，不是"目录"；目录本身要放进缓存稳定前缀**：原文在 planning 阶段 `Add a size-limited capability directory ... to the cache-stable system-prompt prefix`，配额由固定规则给定并再经策略过滤——即**目录的字节数最好在一次会话内稳定**，不随每次对话内容重排。→ 判据：**把工具面做小 ≠ 把工具面做成动态**；每次 run 重新拼一份不同的目录，会把前缀缓存打碎，省下的 schema 字节远不够赔缓存重建。
- **★已直接暴露的工具从目录里省掉名字但仍可检索，同一份 schema 不许在两处同时常驻**：`The deferred directory omits tools already exposed directly`，同时 `They remain searchable, so discovery can still return their complete schemas without duplicating native guidance`。→ 判据：**暴露面去重是硬账**——同一 schema 出现在系统提示里又在目录里复述一遍，是双份常驻成本换零收益；"可发现"和"已常驻"要分开记。
- **★压缩未必更省：小目录会多出 schema 开销，额外的 discovery 轮会吃掉初始节省**：`Compaction is not always cheaper: small catalogs can gain schema overhead, and additional discovery turns can offset initial payload savings`；原文的处置是直接关掉延迟加载，而不是硬扛。→ 判据：**按"工具数 × 命中集中度"算总账**——工具少、每次几乎都用同一批，直接暴露更省；判断不成立时，省的是首包、赔的是轮次与延迟。
- **★升级式深召回要按"问题形态 + 规则召回强度"门控，不按"有记忆库就查"**：默认 `escalate` 模式只在**消息问的是过去**、**且规则化记忆通道没有命中强可信触发**时，才跑那个阻塞的 recall 子代理；普通回复不付这笔调用。原文同时给出能力边界：扁平检索在直接事实匹配上最强，在**时间性与跨会话**问题上更弱（LongMemEval, arXiv:2410.10813），而 PrefEval 显示偏好相邻的提醒有价值。→ 判据：**昂贵检索要写成"条件升级"**——两个条件（形态 + 置信不足）同时成立才付阻塞代价；把"深召回"设成默认路径，等于每轮都为少数难问题买单。
- **提升层**：工具（常驻面与缓存前缀）/ 工作流（检索升级门控）/ 可复用 Skill（工具面与记忆面的成本写法）。触发词：缓存稳定前缀、schema 双份常驻、压缩未必更省、escalate 双条件、preference-adjacent reminders。

## r735C · 用量与配额的五条记账纪律：未知归属不猜 · 订阅口径保守 · partial 不是 0 也不是账单 · 增量重投影 · 时区非法就报错（来源：docs.openclaw.ai `concepts/usage-tracking` 337,891B / sha256 e88882472f86，2026-11-10 r735C 本轮实拉；逐串命中 `show Quota account unknown instead of guessing` / `keeps token-cost estimates hidden when the session provider has a subscription credential` / `Partial totals are not complete billing totals` / `reads only the appended rows` / `returns INVALID_REQUEST instead of silently using UTC`）

- **★配额归属宁可显示 unknown，也不许猜**：`usage.authProfileId` 是**账号归属**，不是凭证、也不是新的选号设置；聊天输入区把配额事实**绑定到会话所选的那个 auth profile**，**绝不绑定"该 provider 的第一次响应"**；自动选号、无归属测量、互相冲突的测量一律显示 `Quota account unknown`；模型选择器与账号摘要**不借用**别的账号测到的套餐名。→ 判据：**"不知道是谁的额度"是一个合法状态**——猜一个填上去，用户会按错误额度做预算。
- **★订阅与 API-key 双凭证时，显示口径必须偏保守**：未知配额账号**不把订阅计费改成按 token 计费**；会话 provider 有订阅凭证时，**即使自动选号或配额数据不可用也隐藏 token 成本估算**；在用量记录能把每个 run 归属到具体凭证之前，同时持有订阅与 API-key 的 provider **保持订阅显示**。→ 判据：**计费口径错了比不显示更糟**——多显示一个"估算成本"会让人误判真实账单。
- **★partial 既不是 0，也不是完整账单**：冷缓存还没有任何用量数据时显示**加载占位**而不是零总额；会话总额最多等 **10 秒**，超时显示"最后已知"并标 `stale`，无缓存显示 `Session n/a`；`/usage cost` 明确警告 Today / Last 30d **可能不完整**（缓存正在刷新、部分、或过期）；会话报告有 **15 秒**数据读取预算，超时保留**部分报告**并提示缩小日期范围或选会话；**partial totals 不是完整计费总额**。→ 判据：**"暂时不知道"与"零"必须视觉可分**——把未加载画成 0，用户会以为这个月没花钱。
- **★用量是可重建投影：增量读、按条件重扫，transcript 始终是事实源**：投影在**已提交**的 transcript 变更之后维护；append 之后**复用 checkpoint 的 size / event count，只读追加的行**；transcript 被重写或缺 checkpoint 才**全量重算**；定价变更（新构建或模型目录更新）**只重扫"有 turn 没记录 cost"的会话**，已全部记录 cost 的会话保留投影；后台回填在**每 10 秒扫描或每 50 个 transcript** 后让出（大 transcript 或首次盘点可更久）；详细报告保留**精确时间戳边界与浮点加法的记录顺序**。→ 判据：**缓存可以丢，事实源不能丢**——投影坏了能重建，transcript 被改写就无法对账。
- **★时间范围默认 UTC，非法偏移必须显式报错**：`usage.cost` 与 `sessions.usage` 默认按 **UTC** 解释日期范围；`mode:"specific"` 时用合法 IANA `timeZone` 跟随本地日历日与夏令时，且**优先于旧的 `utcOffset` 字段**；无 `timeZone` 时固定 offset 必须落在 **UTC-12:00 ~ UTC+14:00**（含端点）；**非法但非空的 offset 返回 `INVALID_REQUEST`，而不是静默按 UTC 处理**；`sessions.usage` 不接受空白 offset（要省略字段）。→ 判据：**时区错了整张报表的日界都错**——静默兜底是最坏的处理方式。
- **★归因归到"会话创建者"，不是逐 turn 参与者，也不是猜测的 API 账号**：`Started by` 按**记录的 session creator** 分组；选身份会过滤**完整报告（含历史与总计）**；人类 profile、agent、系统创建的会话**各自独立**，历史无创建者的显示 `Unattributed`；**整段会话归创建者**，不把费用拆给参与者、也不归到 provider API 账号；**当前账号设置绝不用于猜历史归因**。→ 判据：**归因是历史事实，不是当前配置的函数**。
- **提升层**：工具（authProfile 绑定、checkpoint 增量、时区校验）/ 工作流（partial/stale 展示口径、归因口径）/ 可复用 Skill（用量报表交付前检查）。触发词：Quota account unknown、订阅隐藏成本估算、partial ≠ 0、10s / 15s、只读追加行、INVALID_REQUEST、Unattributed。

## r740A · 出站渲染六条：先转 IR 再分片 · 分片不切样式 · 按渲染后大小量 · 每渠道一套标记 · 内联 HTML 保原字节 · 表格按渠道三模式（来源：docs.openclaw.ai `concepts/markdown-formatting` 261,185B / sha256 77cdb6a77015，2026-11-10 r740A 本轮实拉；逐串命中 `The IR keeps plain text plus style/link spans, so one parse step feeds every channel` / `style and link spans are sliced with the text` / `measures each candidate after channel escaping and link rewriting` / `Tables parse only when the channel opts into a table mode`）

- **★先转成共享 IR，再按渠道渲染，不要为每个渠道各解析一遍**：出站 Markdown 先解析成**中间表示（IR）——纯文本 + 样式 span（粗体/斜体/删除线/行内代码/代码块/剧透/引用/标题 1–6）+ 链接 span**，再由**一份解析结果喂给所有渠道**。偏移量用 **UTF-16 code unit**，好让 Signal 的 style range 直接对齐它的 API。→ 判据：**解析一次、渲染多次**——每渠道各解析一套，格式迟早分叉，且无法保证"同一段话在各端一致"。
- **★分片在 IR 上切，样式中途绝不能被切断**：`chunkMarkdownIR` / `renderMarkdownIRChunksWithinLimit` **把样式与链接 span 跟着文本一起切**；渲染尺寸分片器**在渠道转义与链接重写之后才测每个候选**，并同时返回"已接受的源切片"与"它渲染出的 payload"。→ 判据：**量的是渲染后的字节，不是源字节**——按源长度算上限，转义一膨胀就超限；span 不跟着切，就会劈开一个粗体或半个链接。
- **★每个渠道一套 marker map，格式差异靠映射而不是靠改正文**：`renderMarkdownWithMarkers` 用**样式标记映射表**把 span 变成渠道原生标记——Matrix 用 HTML 标签（含原生表格）；Signal 用纯文本 + `text-style` ranges，链接在 label 与 URL 不同时渲染成 `label (url)`；Slack 用 mrkdwn（`*bold*`、`_italic_`、`` `code` ``），链接变 `<url|label>` 且**解析时关闭 autolink 以免二次链接**；Telegram 用 HTML 标签（`<b>`、`<i>`、`<s>`、`<code>`、`<pre><code>`、`<a href>`、`<tg-spoiler>`），开启 richMessages 时还支持表格与 `<h1>`–`<h6>`；WhatsApp 用它自己的标记。→ 判据：**语义住在 span 里，语法住在渠道里**——把 `**` 直接拼进正文，等于把某个渠道的语法当通用语言。
- **★内联 HTML 按原字节保留，属性里的标记不参与解析**：原始内联 HTML 词法在解析中**保留原字节**；属性值或可识别的内联注释里的 Markdown 标记与实体**不被当作 Markdown 内容解析**；非序列化的 authored-tag 区段让 HTML 感知的渲染器解释这些标签，其它渲染器保持字面或转义。**HTML 块解析保持关闭**，使容器内的 Markdown 仍生效，且裸 URL 在正文里照常链接化。→ 判据：**"看起来像 Markdown"不等于"该被当 Markdown 解析"**——属性里那条 `*` 被吃掉，输出就悄悄变了。
- **★行内代码用 CommonMark 补丁保住边缘空格；文件名要转义 CR/LF**：生成的行内代码用 **CommonMark padding** 保留有意义的边缘空格（含 tab 与不换行空格），**全空白的值不加 padding**；workspace 文件名里的回车与换行**继续被转义**，不许它们造出 Markdown 块边界。→ 判据：**空白是有信息的**——补与不补都得有判据（"是否有边缘空格"），一刀切补或一刀切不补都会改值。
- **★表格按渠道三模式，默认退回 code**：`markdown.tables` 按渠道（可选按账号）控制表格转换：`code` 渲染成代码块里的对齐 ASCII 表（**默认回退**）、`bullets` 把每行转成 `label: value` 列表、`block` 在传输支持时保留原生表格并**回退到 code**。引用前缀在渲染时加、**计入该渠道消息上限**但不改 IR span 偏移；围栏代码内容保留字面行、不加引用标记。→ 判据：**能力探测不明的渠道先给 ASCII 表**——直接发原生表格，用户看到的是散架的行。
- **提升层**：工具（IR 分片、渲染尺寸测量、marker map）/ 工作流（一次解析多端渲染、表格模式回退）/ 可复用 Skill（多渠道出站渲染与分片清单）。触发词：markdownToIR、style span、chunkMarkdownIR、rendered-size chunker、renderMarkdownWithMarkers、markdown.tables、CommonMark padding。

## r742C · 重试与用量记账六条：按请求不按流程 · 信封是每请求的 · 半个超时就交棒 · 连续故障预算 · 只有成功才重置 · 用量回退与归一（来源：docs.openclaw.ai `concepts/retry` 270,455B / sha256 7d6d51f3b314 + `concepts/usage-tracking` 337,936B / 83d2fd06ed3b，2026-11-10 r742C 本轮实拉，与 §r735C 用量记账增量合并——那条管"归属与口径"，本条管"重试花掉的成本与缺数据时怎么补"）

- **★重试的三个目标是分开的三件事**：**按 HTTP 请求重试，不按多步流程重试**（`Retry per HTTP request, not per multi-step flow`）；**只重试当前步骤以保住顺序**；**避免重放那些会产生重复副作用的操作**。→ 判据：**一个流程失败不等于每一步都该重来**——整段重跑既乱序又可能重复下单。
- **★默认值是"每请求信封"，不是全局策略**：尝试 **3 次**、抖动 **0.1（10%）**、最小延迟 **400ms**（Telegram 及无覆盖渠道）/ **500ms**（Discord 发送与 REST）、封顶 **30000ms**（共享信封与 Discord 发送）/ **300000ms**（Discord REST）。这些只作用于**单请求**；Discord Gateway 的 WebSocket 重连是**另一套**（最多 50 次、2000ms→30000ms 指数退避、**无抖动**）。→ 判据：**别拿一个退避参数套所有通道**——把 WS 重连当 HTTP 请求重试，会把连接层抖动放大成流量尖峰。
- **★有 replay-safe fallback 时，"半个超时就交棒"**：默认嵌入式 provider 重试**在花掉有界 run 超时的一半之后就不再准入重试（含首次请求在内）**，把剩下的机会留给 fallback，好在 cron 或 run deadline 前换条路；**在飞请求保留自己的超时**，所以剩余 fallback 时间不保证。显式 `retry.provider.maxRetries`、provider/会话请求超时、native harness、最终候选、以及**没有 fallback 的 run 维持各自原策略**；output-limit 的续写不变。→ 判据：**重试预算要为"换路"留口子**——把时间全花在同一个失败模型上，fallback 再快也来不及。
- **★连续故障有三档预算，别只记"重试 N 次"**：rate limit 每次连续故障通常允许**最多 16 次总尝试（15 次重试）**；**组织级 TPM 耗尽且有合格 replay-safe fallback 时，15 秒恢复窗口内最多 2 次同模型重试，然后转 fallback**（无 fallback 则保留更长预算）；其他瞬时故障在 **90 秒窗口内允许 8 次重试**。→ 判据：**"还能不能重试"取决于故障类型与有没有备选**——一个数字管三种故障，必然要么浪费要么过早放弃。
- **★只有"完成的成功响应"才重置预算**：一次**完成的成功模型响应**会重置重试计数、退避与故障窗口，所以故障之间夹着有效的模型工作不会把后面的恢复额度耗光；**partial stream、失败响应、仅有工具活动都不重置**；外层恢复循环的 guard **同样只在成功响应后重置**，per-attempt 超时与独立整轮 deadline 不变。退避**从约 1 秒起指数增长带抖动**，rate limit 封顶 **60s**、其他瞬时 **30s**；provider 给的 `retry-after` / `retry-after-ms` / "try again in …" / Google `RetryInfo.retryDelay` 是**下限**，更长以它为准；**用户取消与独立整轮 deadline 仍会停止恢复**。429 无显式时间时用**耗尽 bucket 的重置时间**（`x-ratelimit-reset-*` / `anthropic-ratelimit-*-reset`），显式 header 或错误文本里的提示**优先于**整桶重填时间。→ 判据：**"重置"要绑定一个可验证的完成事件**——把"有输出"当成功，重试预算会被半截流偷偷吃掉。
- **★token 数据缺失时回退转录，非零实时值永远优先；配额统一说"还剩百分之几"**：会话级 `/status` 与 `session_status` 在实时快照缺 token/model 数据时**回退到该会话的 transcript 日志**——补 token/cache 计数、可恢复当前 runtime 的模型标签，并在会话元数据缺失或更小时（`totalTokensFresh !== true`、为 0、或低于转录推算值）**优先取更大的 prompt 导向总量**；**非零实时值永远压过回退值**。配额侧：人读输出**一律归一化为 `X% left`**，无论 provider 报的是已用、剩余还是原始计数；**没有可重置窗口的 provider 显示其摘要文本**（如余额）；畸形数字**被忽略但不隐藏同组仍有效的窗口**；provider usage **缓存 60 秒**，`models.usage.cacheTtlMs` 可改、设 `0` 关闭复用。→ 判据：**展示口径要能跨 provider 比**——"已用 30%"和"剩 70%"混在一张表里，用户没法做判断。
- **提升层**：工具（重试信封参数、fallback 准入、transcript 回退、`cacheTtlMs`）/ 工作流（按请求重试与保序、连续故障三档、成功才算重置）/ 可复用 Skill（重试与用量口径检查清单）。触发词：Retry per HTTP request、jitter、half the bounded run timeout、replay-safe fallback、16 attempts、15-second recovery window、90-second window、totalTokensFresh、X% left、cacheTtlMs。

## r743A · 失败切换的账本与准入六条：两段式切换 · 未知模型跳过凭据 · 弃答也计费 · 价格缺一即总价未知 · 同模型恢复先于换人 · TPM 闸门与续写上限（来源：docs.openclaw.ai `concepts/model-failover` 381,058B / sha256 5b9c62288932，2026-11-10 r743A 本轮实拉；逐串命中 `OpenClaw handles failures in two stages` / `skips other credentials and advances to the configured fallback` / `Turn usage includes completed model candidates even when their answer is discarded` / `the total cost stays unknown` / `bounded same-model recovery` / `100–250 ms of jitter` / `at most one continuation`）

- **★失败处理是两段式，先换凭据再换模型**：先在**当前 provider 内轮换 auth profile**，再**回退到 `agents.defaults.model.fallbacks` 里的下一个模型**。**当错误明确说"模型未知/缺失/已退役"时，直接跳到 fallback、跳过其他凭据**；没有 fallback 才把错误抛出来。而**账号访问/套餐限制、认证失败、配额错误、含糊的 not-found** 仍允许轮换 profile。→ 判据：**"换钥匙"和"换门"是两件事**——模型本身不存在时换十把钥匙也打不开。
- **★被丢弃的候选也计费，价格缺一个就总价未知**：turn 用量**包含已完成的候选，即使它的答案在 fallback 时被丢弃**；成本**保留每个候选各自的价格**，但**只要有任一已完成候选的价格不可得，总价就记为未知**，不拿能算的部分凑一个数；**最终选中的模型与它最后一次调用的用量**才决定对外报告的模型与上下文窗口用量。→ 判据：**"最终答案用了谁"与"这轮花了多少"是两个口径**——按最终模型算成本，会漏掉全部试错开销。
- **★换人之前先给同一个模型一段有界恢复，且保住已完成的工作**：在轮换 profile 或换模型之前，runner 会先对**临时限流与 provider 故障**做**有界的同模型恢复**，**沿用现有 transcript**，保留 partial output 与已完成的工作；并**指示 agent 在决定是否重做之前先检查被中断的动作**；恢复期间显示等待与尝试次数，取消始终可用，**无需额外配置**。→ 判据：**能把这次的活续上，就别从零重来**——直接切模型等于把已经跑完的步骤再付一次钱。
- **★组织级 TPM 耗尽按"模型"记账，且交互优先**：显式的组织 TPM 耗尽**按模型跟踪**；嵌入式调用与直连补全**共享一个进程内准入闸门**——受影响 provider 端点、账号、模型的请求要**等 provider 的 retry floor** 才发（含流式限流错误）；`Retry-After` 与耗尽配额的重置头由 provider 错误解析器遵守，但**"整桶重填时间"在桶里还有 token 且 provider 给了更短提示时，不是最小等待**。恢复期间**交互轮优先于子 agent 与后台任务（review、标题生成）**，排队请求**逐个放行、间隔 100–250ms 抖动**，状态显示 `Waiting for rate limit`；取消、run deadline、重试预算与配置的延迟上限仍生效；**闸门自己不重试请求**；**同一账号上的另一个 fallback 模型有它自己的闸门**。→ 判据：**限流时要按业务价值排队**——后台标题生成和用户正等着的那句话抢同一个名额，是最贵的排队错误。
- **★闸门按"组织身份"合并账号，一分钟过期，且不跨进程**：当**显式组织头或观察到的 provider 错误指向同一组织**时，账号共享一个闸门；在那之前**凭据各自独立**，**没有账号身份的请求无法被协调**。状态在内存里，**在最后一次 retry floor 之后一分钟过期**；**成功的流量不会延长恢复节奏**。它**不协调其它 Gateway 进程**，也不覆盖 native harness 传输（如 Codex app-server）——那些保留自己的传输与重试策略。新的 turn 在有后续合格候选时**绕开处于闸门中的模型**；若所有合格候选都饱和，则让**最早可重试的那个**进入共享闸门。→ 判据：**"同一个组织"要靠可验证的身份判定，不靠看起来像**——按 provider 名合并，会把不同账单的账号绑在一起。
- **★输出上限是独立故障，最多续写一次**：**输出 token 上限与瞬时 provider 故障是两回事**：嵌入式运行时对**被截断的 Responses 工具调用**、或**仍需回答的空 length stop**，**最多允许一次续写**——记一条 output-limit notice，**续在已保存的 transcript 上**，保留已完成动作；**第二次触顶就把未完成的结果交出来**。**raw 模型运行与 `promptMode: "none"` 因为带不了这段历史，直接暴露输出上限而不重放原请求**。→ 判据：**"截断"和"故障"要分开处理**——把截断当故障重试，会把半截回答变成重复劳动。
- **提升层**：工具（两段式切换参数、TPM 闸门、`Retry-After` 优先级、续写一次）/ 工作流（候选计费口径、同模型恢复顺序、交互优先级与 sticky 会话）/ 可复用 Skill（失败切换成本核算与限流排队清单）。触发词：auth-profile rotation、model fallback、unknown model skips credentials、discarded candidate cost、total cost unknown、bounded same-model recovery、TPM admission gate、100–250 ms jitter、output-limit continuation。

## 节省必须能指向一次有对照的实测：费率≠体量、相关≠因果、无对照写未知（来源：skills.sh `juliusbrussee/caveman`·caveman-stats / caveman-learn，2026-11-16 实拉 `48590115ed7f` `bbff73b6ab18`）
- **只打印工具给的原文，不自行计算/重算/重新取整**；**savings 无对照一律记为未知**——不得从输出计数、缓存读数或当前模式推断省下的 token/百分比/金额。
- **`cache_efficiency` 是费率不是体量，永不与其它项相加**；**会话"无 commit 占比"是相关性观察，要连 caveat 读出，不许说成"没 commit 就是浪费"**；**子代理花费仅作可见性，不许转成"少派子代理"的建议**。
- **跨宿主不混用**（A 宿主的转写不能当 B 宿主的用量）。
- 判据：任何"省了/提升 X%"都必须指向一次有对照的实测；没测出来写"未知"比给漂亮数字更有用。

## 大脚本别读进上下文：先 `--help` 当黑盒跑（来源：skills.sh `anthropics/skills`·webapp-testing，2026-11-16 实拉 `a65e8c922645`）
- 技能自带 helper（如管服务生命周期的 `with_server.py`）**存在意义就是被直接调用**；规则是**先 `--help` 再运行，绝不先读源码**——这类脚本通常很大，读进来就是几千 token 的污染。
- 只有"跑过、确认需要定制"时才允许读源码；`--help` 是第一入口，源码是最后手段。

## 参考文件切小 + 正文写清"何时读它"（来源：agentskills.io `specification` + `best-practices`，2026-11-17 实拉 `1133b01f5993` / `242ed0f56504`）
- `references/` 按用途切：详细参考 `REFERENCE.md`、表单模板 `FORMS.md`、领域文件分主题；**文件越小，按需加载时耗的上下文越少**。
- 引用必须带触发条件：**"API 返回非 200 就读 references/api-errors.md"** 优于 "详见 references/"——后者要么全读（白烧）要么不读（漏约束）。

## 澄清消息的字数预算：约 200 词 + 一个开放问题（来源：skills.sh `obra/superpowers`·brainstorming，2026-11-17 实拉 2c9ca71f9488）
- 首条澄清消息四件事塞进 ~200 词：**回述请求（要什么/给谁/为什么）+ 查到的相关事实 + 可能改变建法的约束 + 一行邀请纠正**。
- 判据：**一次只问一个、不给选项**；选项会把开放问题变成选择题，等于替对方收窄需求——省下的字，会在返工里加倍还回来。

## 两轴评审各给 400 词上限（来源：skills.sh `mattpocock/skills`·code-review，2026-11-17 实拉 9c921a8d8813）
- 标准轴与规格轴各起一个子代理，**每轴输出 ≤400 词**：只报"违反哪条标准（引用文件+规则）/ spec 哪条没做到（引用原句）"。
- 判据：**上限不是省钱，是逼它只报要紧的**——不限字数的评审会退化成把 diff 复述一遍。

## 研究产物三级持久化，避免重复研究（来源：github `mvanhorn/last30days-skill`，2026-11-17 实拉 43a1c3e0d758）
- 单次快照 → `--store` 累积 → watchlist/briefing 定时；库检索是离线确定性的增量索引，不靠模型回忆。
- 判据：**同题第二次研究前先查自己的库**——重复检索是最贵的 token 浪费。

## 模板匹配规则比自然语言引导省得多（来源：`alibaba/open-code-review`，2026-11-17 实拉 f39bc505beef）
- 用模板引擎按文件特征注入规则，把噪声在源头掐掉：同模型下 token 约为通用 agent 的 1/9，精度还更高。
- 判据：**省 token 的正道是缩窄注意面，不是少看文件**。

## 模板与骨架当入参，别生成完再套（来源：`google-research/paper-orchestra`，2026-11-17 实拉 6d48d5b964cb）
- 格式约束前置到生成入口，省掉"写完再删内容迁就版式"的整轮返工——返工比多写几十字贵得多。

## 临时日志带唯一前缀，收尾一条 grep 清（来源：`mattpocock/skills`·diagnosing-bugs，2026-11-17 实拉 849198df88cd）
- 每条调试日志前缀 `[DEBUG-xxxx]`，清理一次 grep 全删。没打标签的日志会活下来，三个月后没人敢删。
- 省的不是写日志那几字，是未来反复辨认"这行还要不要"的成本。

## 校验要看差异，不看绝对（来源：`anthropics/skills`·pptx/xlsx SKILL.md，2026-11-17 实拉）
- 基于模板改造的产物必须做 `--original` 式差分：模板自带的错会被算到你头上，真正的回归反而被淹没。
- 退出码 0 / 校验全绿只证"可执行"，不证"正确"；挑 2–3 个样本对账比全量重跑便宜得多。

## 排版默认值最贵：一行行宽、两个上限先定（来源：`anthropics/skills`·frontend-design，2026-11-17 实拉 91970639e9f）
- 行宽压 80 字符内、字族控制在 1–2 个，能省掉大半返工；编号只在真序列用。
- 判据：做完的版面里"没做选择"的部分（默认奶油底、默认卡片阴影）最容易被认成模板。

## 技能文本 >500 行就加层，不加字数（来源：`anthropics/skills`·skill-creator，2026-11-17 实拉 dcd4803e61e9）
- 三级加载：description 常驻 → 正文按需 → 参考文件按需；超 300 行的参考文件加目录。
- 判据：写不下不是去删，是去加一层索引并写清"什么时候读它"。

## 排清单必须带强度分档和一条首选（来源：`mattpocock/skills`·improve-codebase-architecture，2026-11-17 实拉 35b03a3db61e）
- 三档：Strong / Worth exploring / Speculative，末尾写"先做哪个、为什么"。
- 判据：只列不排＝把判断成本原样退回给对方。

## 同一批内容备两套索引，一套按"何时用"一套按"担什么角色"（来源：`Claude-BugHunter`·architecture，2026-11-17 实拉）
- 按阶段分回答"现在做什么"，按能力层分回答"我缺哪类"。
- 判据：单一维度索引只能回答一半问题；两套视图指向同一批对象，说明分组是查询接口。

## 多选项给默认值，不给菜单（来源：`agentskills.io`·best-practices，2026-11-17 实拉 ab9f3b6091a0）
- 并列四个工具＝把选哪个的成本退回给对方；替代方案只留"什么时候别用默认"一句。
- 判据：菜单让模型碰运气或先花一轮比较。

## 脚本输出默认限额，别等被静默截断（来源：`agentskills.io`·using-scripts，2026-11-17 实拉 c8a0792d224d）
- harness 常在 10–30K 字符处截断，丢的那段不报错。
- 默认返回摘要，提供 `--offset` 续取，或强制 `--output` 显式落盘。
- 判据：输出多不是能力，是风险。

## 技能目录本身要省：不可用的整条隐藏，空目录不给（来源：`agentskills.io`·adding-skills-support，2026-11-17 实拉 07511caadbe1）
- 列出来再拦截＝模型白试一回合。
- 没有可用技能时省略目录块，别注册空工具。
- 已激活过的技能不重复注入。

## 重复劳动＝技能缺件（来源：anthropics/skills·skill-creator，2026-11-17 实拉 dcd4803e61e9）
- 三个用例各自写同一个 helper，就该把它放进 scripts/ 写一次。
- 判据：每次调用都重造轮子，等于每次付同一份 token 和同一批错误。

## 等待型工作别空转（来源：anthropics/skills·skill-creator，2026-11-17 实拉）
- 测试/构建跑起来的同时，先草拟断言或解释口径，不等结果回来再想。
- 判据：串行做＝把等待时间白扔一次。

## 评估预算花在能区分胜负的用例上（来源：anthropics/skills·skill-creator / agentskills.io·best-practices，2026-11-17 实拉）
- 逐条用例做四象限：两边都常过（不区分价值）/ 两边都常败 / 只有带技能过（真贡献）/ 带技能反败（在拖后腿）。
- 总通过率会把"技能增量"和"谁都能过的题"平均掉，评估预算优先压在中间两象限。
- 判据：一条断言若两种配置都 100% 通过，它不产生信息，只消耗跑批成本。

## 输出体积要可预期，别把"倒进上下文"当默认（来源：agentskills.io·`skill-creation/using-scripts.md`，2026-11-17 实拉）
- 可能超长时默认摘要/限额 + `--offset` 续读；不宜分页的大输出要求显式 `--output`（文件或 `-`）。判据：harness 常在 10–30K 字符静默截断，agent 收不到"后面还有"，会拿半截结果继续推理。
- 数据走 stdout、进度与警告走 stderr；优先 JSON/CSV/TSV，禁空格对齐表——人看着整齐，程序读不出字段边界。
- 激活技能只列 `scripts/`、`references/` 清单不预读，等指令真引用再读。判据：预读把"可能用到"按"一定用到"计费。

## 描述只写"何时用"，别在 frontmatter 里塞工作流摘要（来源：GitHub obra/superpowers·`writing-skills`，2026-11-17 实拉）
- 常驻上下文的只有 name + description；把步骤摘要塞进去，等于让模型照摘要执行、不读正文，同时每次会话都重复付费。判据：摘要回答"什么时候找它"，正文回答"找到之后怎么做"。
- 指令强度按脆弱度给：做法可多样就讲 why，顺序不可变就钉死命令并写"不要改、不要加 flag"。判据：含糊指令的代价是模型多试几轮，往返比一句话贵。

## token 预算按"加载频次"分级，不按内容多少（来源：GitHub obra/superpowers·writing-skills/references/discovery.md，2026-11-17 实拉）
- 每次会话都进的入门流程 <150 词、高频技能合计 <200 词、其余 <500 词。判据：常驻上下文按"每次付费"计价，references 按"读到才算"计价。
- 三条省法：细节挪进工具自己的 `--help`；跨引用别的技能而不是复述它的流程；示例压到最小（42 词压到 20 词）。

## 计划长度跟"决定数量"走，不跟代码行数走（来源：GitHub obra/superpowers·writing-plans，2026-11-17 实拉）
- 计划只写实现者独自做不了的决定：精确签名、文件路径、spec 钉死的值、要跑的验证命令；函数体由实现者写。
- 比它描述的代码还长 = 把程序抄了一遍（双份 token）；只写 TBD/"处理边界情况" = 缺口，两种都要自查掉。

## 派发子代理前先构造它的上下文，不只转发一句任务（来源：GitHub obra/superpowers·dispatching-parallel-agents，2026-11-17 实拉）
- 子代理不继承本会话历史：把报错原话、测试名、约束、返回格式写进提示，它才不会重读或乱改。
- 判据：省下的每一句说明都会变成它的自由发挥；构造一次上下文，换掉它三轮试错。

## 派发提示与回收内容都按"永久驻留"计价；记账搭便车（来源：GitHub obra/superpowers·executing-plans + subagent-driven-development，2026-11-17 实拉）
- 贴进提示的每段日志、子代理打印回来的每段输出，都会在本次会话余下全程驻留并每轮重读：工件交文件路径，不交正文。
- 每次工具调用都是一次全上下文重读：台账追加跟提交放在同一次调用，别为记账单开一轮。

## 同一批问题只派一个修复者；"再来一波"是把收敛变无限（来源：GitHub obra/superpowers·final-review，2026-11-18 实拉）
- 一 finding 一 fixer，每个都重建上下文并重跑套件；实测一次终审修复波的成本超过它所有任务之和。
- 修复波只许一次，残余问题走裁决（park + ruling），不再开启第二轮。

## 长记录里一行可能是一兆字节：按行号窗口读，禁止"先通读一遍"（来源：GitHub obra/superpowers·diagnosing-superpowers，2026-11-18 实拉）
- 会话/日志类文件里单行可达 MB 级：先 `grep -n` 拿行号，再用 `sed -n 'N,Mp'` 取窗口，只读命中区域。
- 判据：一次全量 Read 在 MB 级行面前不是"慢"，是直接把预算烧光；行号定位的成本是一次索引，通读的成本是整个窗口。
- 配套：读长工具输出一律先落盘再读尾部，别把全量输出留在上下文里。

## 审阅的输入面要钉死：一次 diff 包，别单独打开被改文件、别重跑 git、别爬库（来源：GitHub obra/superpowers·task-reviewer-prompt，2026-11-18 实拉）
- diff 的 context 行**就是**被改的文件：只有必须判的 hunk 被从函数中间切断时才单独 Read 那一个文件，并在结论里说明。
- diff 之外只对"能命名的具体风险"做一次聚焦检查，同时写出风险与查了什么；开放式"再到处看看"是把一次判断摊成无底洞。
- 不要为确认报告重跑整包套件：只在读代码生出"现有运行答不了的具体疑问"时跑一个聚焦测试；看不到的证据按原路径重读，重跑不算验证。

## 复评只判"上一轮 findings + 修复 diff"，范围外发现只记台账、不阻塞也不延长循环（来源：GitHub obra/superpowers·re-review-prompt，2026-11-18 实拉）
- 复评不是再评审一次：逐条判决上轮 findings（ADDRESSED / NOT ADDRESSED，附 file:line），只额外看"修复本身引入的新问题"。
- 修 diff 之外发现的问题写进 Out-of-Scope Observations：不阻塞本任务、不延长循环，留给最终整体评审。
- "Attempted" 不算已解决：具体缺陷必须不再存在，才算关掉一条。

## 修复轮的成本曲线：前 3 轮 resume 原实现者，第 4-5 轮才换人（来源：GitHub obra/superpowers·references/fix-loop.md，2026-11-18 实拉）
- 1-3 轮发给原实现者：它的上下文还在（任务、代码、自己做过的选择），省掉整段重建；报告文件是持久记忆，平台不支持续发就带 brief 路径 + 报告路径重派。
- 4-5 轮换全新实现者并附"先前试了 N 次，现在归你，读报告看试过什么"——撑过三次 resume 通常说明它看不见自己的问题。
- 反着做（一上来换人）丢掉已知的坑；一直不换则在同一个盲区耗到第五轮。

## 小同形工作合成一批：派发的固定成本不随改动行数缩小（来源：GitHub obra/superpowers·subagent-driven-development/references/batching.md，2026-11-18 实拉）
同一种一行的修复、同一个常量变更、同一个字段新增，在多个文件里重复出现时，**不要一任务派一个执行者**：
- 合成**一份派发简报**，逐条列出"哪个文件 + 改什么"，整批发给**一个**执行者，把它的 diff 当**一个单元**评审。
- **固定成本清单**：建上下文 + 读 brief + 自审 + 写报告 + 一轮评审——这五项不因改动只有一行而变小。十个一行的改动派十次，等于同一份固定成本付十遍，而它们本来共享同一份规格与同一套测试。
- **保留"一任务一派发"的判据**：这项工作需要**自己的判断**（有取舍要做）、**自己的测试**（覆盖面不同）、或**自己的评审面**（错了要单独定位）——三者占一个就不合并。
- 反模式：为了"进度清晰"把十个小改动拆成十条并行任务，报表好看了，token 与评审轮次翻了十倍。
- **判据**：**该问的是"这些改动能共用一份简报与一次评审吗"，不是"它们是不是不同的任务编号"。**

## 并行是一种调用形态，不是一种意图：多个派发必须写在同一条回复里（来源：GitHub obra/superpowers·dispatching-parallel-agents，2026-11-18 实拉）
"我准备并行"不省任何时间——**多个子代理派发写在同一个 response 里才并发；一次 response 发一个，就是串行。**
- **串行的隐性成本**：同一个协调者上下文被反复重建、同一份前置阅读做多遍，而墙钟时间还叠加。
- **准入双门仍要先过**：失败域彼此独立（修好 A 不会顺带修好 B）+ 调查之间无共享状态；"还不知道哪里坏了"的探索不并行。
- **判据**：**并行度看"一次回复里几个派发"，不看"计划里有几个 agent"。**

## 确定性操作固化成脚本：脚本内容不进上下文，只有输出计费（来源：Anthropic 官方《Skill authoring best practices》·Provide utility scripts，2026-11-18 实拉）
同一件确定性的事（校验字段、解析表单、比对清单），**每次让 agent 现场写代码，等于每次把实现重新读一遍、写一遍、跑一遍**。
- **固化成脚本的三笔账**：①**token**——脚本靠 bash 执行，**内容不进上下文，只有它的输出算钱**；②**可靠**——同一份代码每次行为一致，不会这次严下次松；③**可比较**——"通过"因此有了固定含义，两次结果能对比。
- **要写明是"跑"还是"读"**：`Run analyze_form.py to extract fields`（执行，不加载内容）vs `See analyze_form.py for the algorithm`（当参考读，内容进上下文）——**不写清楚，agent 可能把整个脚本读进来，省下的 token 又花回去。**
- **判据**：**一件事如果"怎么做"已经确定，剩下的就只有"做没做"**——固化成脚本，把后者变成一行输出。

## 诊断日志打标：一个前缀换一次全量清理（来源：mattpocock/skills·diagnosing-bugs Phase 4/6，2026-11-18 实拉）

- **每条临时调试日志带唯一前缀**（如 `[DEBUG-a4f2]`）：收尾一条 `grep -n '[DEBUG-a4f2]'` 就能全清；无标日志会永久留在代码里，成为下一轮的噪声。
- **禁止"全量日志再 grep"**：那是把上下文成本转嫁给未来的自己——**日志是给人看的证据，不是给模型看的原文**。
- **只引带信号的行**：抓包/堆栈只贴出那几行关键帧，其余折叠；需要全文时给文件路径而不是贴进对话。
- **判据**：**一次调试的净成本 = 读的量 + 留在代码里的残留**；打标同时压这两项。

## 脚本当黑盒：先 `--help`，别读源码（来源：anthropics/skills·webapp-testing，2026-11-18 实拉）

- **大脚本先用后读**：`--help` 看用法 → 直接调用；只有确认需要定制才打开源码。**读一个千行脚本等于把上下文烧掉一截，而它本来设计成被调用而不是被吸收。**
- **同一条规则适用于技能自带的 `scripts/`**：把它当外部工具，用参数和输出沟通。
- **判据**：**上下文只装"决策所需"，不装"实现细节"**；源码是排障时的最后一手，不是入口。

## r959B · 上下文与成本口径六条：工具结果上限随窗口分档并受 30% 份额护栏 · 图像先降采样再发 · 分母未知就不猜 · meter 用上次 run 的预算 · 小写 memory.md 永不注入 · 压缩后 AGENTS 摘要须显式 opt-in（来源：OpenClaw 官方《Token use and costs》`docs.openclaw.ai/reference/token-use.md` 18,754 B / `3bd7d02549fd`，2026-11-19 实拉；本文件 §r728C 已覆盖"中断不计/total≠窗口/分档费率"，本轮只取未覆盖的分档上限、降采样、分母、meter、注入例外、压缩 opt-in）

- **（r959B-1）单条工具结果上限随有效窗口分档，另有"30% 窗口"的运行时份额护栏，字符预算还是加权估计**：实时工具结果 cap 由**有效模型上下文窗口**推导——**低于 100K tokens 用 16,000 字符，100K+ 用 32,000，200K+ 用 64,000**；运行时 context-share guard 再叠加一道：**单条工具结果不得超过上下文窗口的 30%**。而且这些文本预算用的是**保守的加权字符估算，不只是 UTF-16 长度**——**Tangut、契丹小字、女书与其它补充 CJK 脚本同权：每码点 16 个 budget 字符（约 4 个估算 token）**；这不改 provider 报的 token 用量。→ 判据：**工具结果预算按"窗口比例 + 单一工具份额"两级设**，只设一个绝对字节数，换大窗口就浪费、换小窗口就截断。**提升层**：工具/工作流。
- **（r959B-2）图片在发给 provider 之前先降采样，默认 1200px**：OpenClaw 会**先缩放转录与工具图片**再调 provider，`agents.defaults.imageMaxDimensionPx` **默认 1200**：调低省 vision token 与负载体积，调高保留更多细节（OCR/UI 密集截图需要）。→ 判据：**"看不清再加分辨率"是成本开关，不是画质偏好**；无脑原图直传等于用 token 买用不上的像素。**提升层**：工具。
- **（r959B-3）上下文分母未知时显示 `?`/null，绝不借通用窗口或别的模型容量**：status、`/context` 报告与会话列表**用选中模型被发现的能力 + 配置上限**；**若当前元数据与匹配的已验证预算都没有，分母就是 `?`（会话列表 JSON 里是 `null`）**——报告**不拿通用回退窗口或另一个模型的容量来填**。对**可选窗口**的模型，`/status` 与 `session_status` 用**选中的窗口或目录默认窗口**，**不是模型更大的标量容量**；活跃回退模型同理，**更小的运行时 cap 优先**。→ 判据：**"不知道"要显示成不知道**；编一个分母会让所有占用百分比都变成假精确。**提升层**：工具/可复用 Skill。
- **（r959B-4）上下文仪表用"上次 run 的 prompt budget"，跨模型或 cap 变更后先退回"Context window"**：Control UI 的 context meter **在上次 run 的 prompt budget 仍匹配选中模型与有效 cap 时**才用它；这个 budget **预留了运行时压缩储备**，标签明确写 **Prompt budget (last run)**——**它是估计值，越过它可能触发工具结果削减或压缩**。**一旦模型或上下文 cap 改变，meter 显示 Context window，直到新的 run 给出匹配估计**；**若选中模型容量未知，meter 干脆不显示占用**，而不是借 agent 默认模型的容量（provider plan 的可用额度仍显示）。**陈旧 token 总数保持"近似"且不触发上下文告警**。→ 判据：**估计值必须自带标签与失效条件**；把"上次的预算"当"本次的硬上限"，会在换模型后误判爆窗。**提升层**：工具/工作流。
- **（r959B-5）引导注入有明确的例外集：小写 `memory.md` 永不注入，日常记忆走工具，`/new` 才有一次性 startup 块**：常规 bootstrap 注入 `AGENTS.md`/`SOUL.md`/`IDENTITY.md`/`USER.md`/`BOOTSTRAP.md`/`MEMORY.md`（存在时）。例外四条：**小写根 `memory.md` 永不注入**——它只是 `openclaw doctor --fix` 的**遗留修复输入**，会被迁移进 `MEMORY.md`；**`memory/*.md` 日常文件不属于常规 bootstrap**，普通回合只经 memory 工具按需读取；**reset/startup 模型运行可用 `agents.defaults.startupContext` 一次性前置最近的 daily memory**（只对首轮）；**native Codex 在该工作区有 memory 工具时不下发原始 `MEMORY.md`**，只给 parent-local 请求指令里的小指针、按需调工具——**工具被禁用、memory search 不可用、或活跃工作区与 agent 记忆工作区不同时，回退到常规有界注入**。→ 判据：**"记忆文件"与"注入内容"不是一回事**；把日常笔记塞进每次 prompt，等于用固定成本买偶尔才用的信息。**提升层**：工作流/工具。
- **（r959B-6）压缩后回填 AGENTS.md 摘要必须显式 opt-in，且另有字符上限**：**post-compaction 的 `AGENTS.md` 摘要需要显式开启 `agents.defaults.compaction.postCompactionSections`** 才会发生；回填量另受 `agents.defaults.contextLimits.postCompactionMaxChars` 限制（与 `memoryGetMaxChars` 同属运行时片段预算，**独立于 bootstrap 上限、startup 上限、skills prompt 上限**）。插件要追加别的上下文走 `before_prompt_build`。→ 判据：**压缩后的"规则回填"要按开关 + 预算两件套配**；默认开或默认大，都会让压缩省下的空间被规则摘要吃回去。**提升层**：工具/工作流。

## r971C · Code Mode 六条：控制工具面替全量 schema · 溢出降级只留必填 · `store/load` 跨单元续存 · 执行器不可用即失败不降级 · Node 不是安全边界 · 沙箱不搬代码单元（来源：OpenClaw 官方《Code Mode》`docs.openclaw.ai/tools/code-mode` 14,851 B / `2a90aee40e74` +《Code Mode executors》11,514 B / `189e827b8936`，2026-11-19 实拉）

- **（r971C-1）Code Mode 把"全量工具 schema"换成"控制工具 + 有界快速索引"：模型只见 `exec`、`wait`、`message` 与无法过 JSON 桥的直连工具；索引只带最终可调名、紧凑入参提示与已声明出参提示，省掉描述、完整 schema 与 MCP 条目**：**启用后模型不再看到每个启用的工具 schema，而是看到 `exec`、`wait` 以及任何结构化结果无法穿过仅 JSON 的来宾桥的直连工具；模型写一小段 JavaScript 去搜索、描述与调用隐藏工具目录**；**每次运行的提示带一份有界快速索引：最终可调名、紧凑入参提示、可信工具提供输出 schema 时的紧凑出参提示；它省略描述、完整 schema、MCP 条目与溢出条目；可调的 `catalog.search(...)` 结果是兜底**。→ 判据：**"少给 schema"比"少写提示词"省得更多**；工具越多，全量 schema 的固定成本越高。**提升层**：工具/工作流。
- **（r971C-2）索引溢出时的降级是确定性的：只显示必填参数（每一层都如此），丢弃可选参数的对象以 `...` 结尾，必填类型必要时进一步缩写；校验细节仍在 `describe()` 的完整 schema 里，提示不改校验与输出契约**：**某条提示超出预算时只显示必填参数，每一层都这样，且每个丢掉了可选参数的对象以 `...` 结尾；必填类型必要时进一步缩短；其余校验细节保留在经 `describe()` 可得的完整 schema 中；这些提示不改变工具校验或输出契约**；**核心文件与 shell 工具的签名稳居有界索引最前，其后才是带出参提示的工具，因此目录增长不会把它们藏起来；索引跟随稳定提示前缀，目录变化不重写 `exec` schema**。→ 判据：**压缩要保"必填"这条底线**；把必填也压掉，模型就只能瞎猜参数。**提升层**：工具/工作流。
- **（r971C-3）`exec` 每个单元一个全新 JS 上下文、变量函数导入都不跨单元；要跨单元/跨轮保留小 JSON 得显式 `store(key,value)`/`load(key)`（同会话含重启）**：**`exec` 在一个全新 JavaScript 上下文中启动一个 Code Mode 单元并返回一个结果；变量、函数与导入从不跨单元携带；`await store(key, value)` 与 `await load(key)` 在同一会话内跨单元与跨轮保留小 JSON 值，包括重启之后**；**输入代码是模型生成的，必须当作敌意代码对待**。→ 判据：**"上下文不续存"要写进契约**；靠猜变量还在，会得到难查的空值错误。**提升层**：工具/工作流。
- **（r971C-4）Code Mode 开启但执行器不可用时运行直接失败，绝不静默退回"全量直连工具暴露"；要"紧凑目录+结构化检索"而不要 JS 单元时用 Tool Search**：**没有兜底：若 Code Mode 已启用但所选执行器不可用，运行会失败，而不是静默回退到宽泛的直连工具暴露**；**对启用工具目录很大的 agent，或需要在回答前搜索、组合、调用多个工具的工作流最有用；小目录或不能可靠写短程序的模型保留直连暴露；想要紧凑目录但偏好结构化的 search/describe/call 控制而非 JavaScript 单元时，用 Tool Search**。→ 判据：**省 token 的开关不能带"悄悄变贵"的暗门**；失败要显式失败，否则成本与安全假设一起失效。**提升层**：工具/工作流。
- **（r971C-5）执行器二选一：Node 默认但 `node:vm` **不是安全边界**（共享 Gateway 进程 OS 权限）；QuickJS 是加固的 WASM 来宾；两者都经同一工具桥，策略/审批/钩子/会话归属仍归 Gateway**：**Code Mode 默认用 Node；需要加固来宾隔离时选 QuickJS；两者跑同样的纯 JavaScript 单元、同样的类型化工具发现、同样的 `exec`/`wait`**；**Node 的 `node:vm` 不是安全边界：worker 把来宾计算移出 Gateway 事件循环，但它共享 Gateway 进程的操作系统权限——把 Node Code Mode 当作可信宿主执行**；**QuickJS 提供无环境宿主访问的独立 WASM 来宾；若工具策略授予，它仍可调用强大工具；无论哪个执行器，经 Code Mode 工具桥的调用都保留 OpenClaw 常规策略、审批、钩子与会话归属**。→ 判据：**"隔离"要指名隔离的是什么**；把 worker 线程当沙箱，等于把宿主权限借给了不可信代码。**提升层**：治理/工具。
- **（r971C-6）会话沙箱不把 Code Mode 单元搬进沙箱：沙箱会话里的单元在 Node 下仍在 Gateway 进程执行；不可信的人能起会话时应选 QuickJS；显式选 quickjs 会激活内置插件（即使 plugins.enabled=false 或 allow 列表未含），但显式 deny 仍阻断**：**会话沙箱不会把 Code Mode 单元移进沙箱；Node 执行器下，来自沙箱会话的单元（包括由要求沙箱的角色创建的）仍在 Gateway 进程里跑**；**在不可信的人可以在内置运行时起会话的 Gateway 上使用 QuickJS**；**显式选择执行器会激活这个内置运行时，即使 `plugins.enabled` 为 `false` 或限制性 `plugins.allow` 未列它；它不启用其他插件；显式 `plugins.deny` 条目或 `plugins.entries.code-mode-quickjs.enabled: false` 仍会阻断**。→ 判据：**"会话被沙箱"不等于"这段代码被沙箱"**；两层隔离要分别声明。**提升层**：治理/工具。

## r972A · Tool Search 六条：两模式非默认更省 · 目录 18,000 字符与缓存边界 · MCP 目录 96/4,096 有界降级 · 选择器是呈现非授权 · 客户端工具不入目录 · 无效参数有界诊断与"宁缺残页不误导"（来源：OpenClaw 官方《Tool Search》`docs.openclaw.ai/tools/tool-search` 34,861 B / `17e795e84dbf`，2026-11-19 实拉）

- **（r972A-1）Tool Search 有两种模型面模式，且"压缩不一定更便宜"：目录很小或额外发现轮次抵消了初始节省时，直接 schema 反而划算——该关就关**：**`tools` 是 `tools.toolSearch` 未设、为 `true`、或对象未带 mode 时的默认：暴露 `tool_search`、`tool_describe`、`dispatch_action` 三个普通结构化工具，外加能力目录与直连工具；`directory` 暴露同样三个控制再加一份有界、缓存稳定的提示目录**；**压缩并非总是更便宜：小目录会多出 schema 开销，额外的发现轮次也会抵消初始载荷节省；当直接 schema 更适合你的工作负载时设 `tools.toolSearch: false`**。→ 判据：**省 token 的机制要带"何时不该开"的判据**；只讲收益不讲反转点，等于鼓励无脑开启。**提升层**：工具/工作流。
- **（r972A-2）能力目录的预算与缓存纪律：按工具名排序、上限 18,000 字符、由"已过策略过滤"的目录构建；未变快照复用已渲染目录并置于系统提示缓存边界之上；用户消息、每轮工具猜测、会话标识、不可信 MCP/客户端元数据都不得进入目录**：**能力目录按工具名排序、限制 18,000 字符、从已过策略过滤的目录构建；OpenClaw 对未变的目录快照复用已渲染目录，并把它放在系统提示缓存边界之上；用户消息、每轮工具猜测、会话标识与不可信的 MCP 或客户端元数据都不进入目录**；**授权目录变化时，OpenClaw 为新快照构建新目录；提示钩子的 `toolsAllow` 限制在最终提示提交前生效，只通告剩余目录，不重跑钩子也不改写更早的轮次**。→ 判据：**进提示的东西要有位置（缓存边界之上）与预算（字符数）**；把每轮易变内容塞进目录，缓存每轮都碎。**提升层**：工具/工作流。
- **（r972A-3）MCP 工具目录写在 `tool_search` 描述尾部，且有四重有界：精确 catalog ID + 不可信标注、名字白名单 ≤128 字符、描述一行 ≤96 字符（NFKC + 去控制/不可见/双向覆盖/私用字符与反引号）、总预算 4,096 UTF-8 字节≈1,000 token**：**当目录含被延迟的 MCP 工具时，`tool_search` 描述以一份它们的目录结尾**；**名字只在使用安全标识字符 `A-Z a-z 0-9 _ . : -` 且不超过 128 字符时才列出，其他名字计入每服务器一行**；**描述压成一行、最多 96 字符；OpenClaw 做 Unicode NFKC 归一化，去掉控制、不可见格式、双向覆盖与私用字符，去掉反引号，并折叠空白与换行——因此描述不能另起一行或模仿标题与页脚**；**目录限制 4,096 UTF-8 字节，约 1,000 token**。→ 判据：**"服务端给的元数据"必须按不可信渲染处理**；不做字符类与长度清洗，工具描述就是注入位。**提升层**：工具/治理。
- **（r972A-4）选择的降级顺序是确定的：装不下先丢描述保名字，再按服务器折成计行（工具最多的服务器先），最后把剩余服务器并入一行；服务器绝不静默消失，省略名字时结尾指回 `tool_search`**：**行装不下时，OpenClaw 先丢描述保名字；名字仍装不下时，工具最多的服务器变成计行，如 `- github server: 40 tools, names omitted`；连计行都装不下时，剩余服务器并入最后一行的计数；服务器绝不会被静默省略，省略名字时有一行结尾指向 `tool_search`**。→ 判据：**溢出时保"可发现"而不是保"好看"**；静默丢服务器，模型会以为能力不存在。**提升层**：工具/工作流。
- **（r972A-5）`include`/`exclude` 选择器：字段内 AND、列表间 OR、排除永远优先；`source` 取 openclaw/mcp/client，MCP 来源不从名字前缀推断；`name` 做既有归一化（去空白、小写、`bash`→`exec`）且只支持 `*` 通配、无正则；选择器是呈现控制不是授权；同名工具被拆到两侧时用精确 catalog ID，裸名调用被拒**：**每个选择器必须含 `source`、`name` 或两者；空选择器、空白名字、不支持的来源与未知字段被拒**；**一个选择器内的字段是 AND，一个列表内的选择器是 OR；排除永远优先于包含**；**这些是呈现控制，不是授权：allow/deny、沙箱、provider 与会话限制仍在目录选择前生效**；**若选择器把同名工具拆到直连与被延迟两面，用被延迟工具的精确 catalog ID；它的裸名不会被列为唯一可调，仅按名的目录调用会被拒绝而不是选到另一个属主**。→ 判据：**过滤要写清"不改变权限"**；否则一次 include 就会被误当成授权。**提升层**：治理/工具。
- **（r972A-6）客户端工具刻意不进 MCP 目录——它们每次请求都可能变，列进去会让 `tool_search` 描述乃至缓存前缀每轮变；目录每轮开头重建，`tools/list_changed` 下一轮生效；失败/超时的服务器当轮既不在目录也不在 `tool_search`，后台重试后再列出；无效参数诊断有界且密钥脱敏**：**客户端提供的工具不列出——它们可能每次请求都变，列出会让 `tool_search` 描述、进而让缓存提示前缀每请求都变**；**目录在每轮开始时重建，因此服务器的 `tools/list_changed` 更新在下一轮生效；某服务器失败或超时，当轮既不在目录也不在 `tool_search`；OpenClaw 重试该服务器，后续轮在其连接后列出工具**；**OpenClaw 自有工具的无效参数会带上可渲染的有界期望输入签名，并在被拒字段处附上收到的类型；短标量预览可暴露序列化错误，如 `"10"` 而非 `10`；敏感字段与已注册密钥脱敏，任意文本与容器内容不予展示；诊断有界，且无效参数仍在目标工具执行前失败**。→ 判据：**缓存稳定性优先于信息完整**；把易变项放进缓存前缀，省下的 token 会被每轮失效吃掉。**提升层**：工具/工作流。

## r975B2 · 前瞻记忆省上下文六条：把"该记得的事"移出常驻上下文 · 匹配零模型调用 · 候选扫描设上限 · 触发预算保守 · 无活跃即零维护 · 取消是持久状态（来源：OpenClaw 官方《Standing intents》`docs.openclaw.ai/concepts/standing-intents.md` 7,042 B / `f5e4f1c3989b`，2026-11-20 实拉）

- **（r975B2-1）前瞻记忆存库、不存上下文：条件式未来指令（"提到发布候选时提醒我核对回滚负责人"）存进拥有 agent 的 SQLite，在合规交互回复前检查；命中时主回复只收到一个**有界隐藏上下文块**（如 `Standing intent (created 2026-07-27): Confirm the rollback owner.`）**：立一个 standing intent 是事件条件式指令，存于拥有 agent 的 SQLite，在合规交互回复前检查；命中时主回复收到一个有界隐藏上下文块**。→ 判据：**常驻上下文只放"现在要用"的**；把几十条待办常驻提示，等于每轮都为不用的事付费。**提升层**：上下文/工具。
- **（r975B2-2）匹配路径不调模型：规则式 FTS 关键词预过滤，比较文本小写并 NFC 归一化，且**不改**存储描述与注入文本；候选只在"某一触发条目的每个词都命中"时才烧；命中后再同步复核频道/发送者作用域、过期、冷却、火力预算**：**在合规用户回合，OpenClaw 对已武装的 intent 做规则式 FTS 关键词预过滤；比较文本小写化并 NFC 归一化，不改变存储的描述或注入文本；一个触发词以整词出现才匹配；仅当至少一个已配置触发条目中每个词都命中时候选才烧；随后在同步事务里用权威 SQLite 行复核频道作用域、发送者作用域、过期、冷却与火力预算**。→ 判据：**"要不要提醒"这类判定优先用零成本规则**；每轮上模型判断触发，成本随轮数线性上涨。**提升层**：工具/上下文。
- **（r975B2-3）候选扫描有硬上限：每回合至多 256 个作用域内候选，防止嘈杂触发集拖慢回复路径；含 CJK 的回合在索引扫描后追字面候选并**共享**该上限，已有整词匹配优先**：**匹配每回合至多扫描 256 个作用域内候选，使嘈杂触发集不能拖慢回复路径；含 CJK 的回合在索引扫描后做字面候选扫描并共享该上限，因此既有整词匹配保持优先**。→ 判据：**"提醒规则"也要有扫描预算**；不设上限，规则一多就把正常回复拖死。**提升层**：工具。
- **（r975B2-4）触发预算保守默认，先限流再谈聪明**：默认冷却 **24 小时**、最多触发 **3 次**、过期 **90 天**；`maxFires` 必须为正、`cooldownSeconds` 可为 0；小数、负数、非数字字符串按整数类型错误**直接拒绝**；要按钟点提醒就该走既有调度任务，而不是造一个 standing intent**。→ 判据：**先给"重复打扰"设硬闸**；无冷却无上限，前瞻记忆退化成每轮都提醒。**提升层**：工作流/工具。
- **（r975B2-5）没有活跃 intent 就不做周期维护：Gateway 的插件调度器只在**下一个已知 deadline**跑过期与冷却维护；创建或修改 intent 会刷新该 deadline；无活跃 intent 时**不跑**周期数据库检查；启动时处理逾期 deadline**：**Gateway 的插件调度器在下一个已知 deadline 跑过期与冷却维护；创建或更改 intent 刷新该 deadline；没有活跃 intent 时不做周期数据库检查；启动处理逾期 deadline**。→ 判据：**空转是最容易被忽略的成本**；常驻心跳扫描，什么都不发生时也在烧资源。**提升层**：工具/工作流。
- **（r975B2-6）取消是显式持久状态，绝不从对话里推断**：取消必须**显式**针对某个 intent；存储行转 `cancelled` 后不再能触发；OpenClaw **从不**从普通对话推断取消；引用 ProEvent（arXiv:2607.17701）"proactive 系统常过度行动且难以处理事件取消"，所以取消是**持久状态而非模型判断**；另有 `pending/armed/fired/done/cancelled/expired` 六态生命周期，火力耗尽转 `done`、过期转 `expired`**。→ 判据：**"别提醒了"要落成一条可查的状态迁移**；靠模型理解"算了"，下次还会提醒，且无从审计。**提升层**：治理/工作流。

## r976C · 搜索与抓取的预算/缓存六条：两万字符共享预算 · 四种闭合形状不透传 · fetch 元数据分摊 · spill 只在有正文时建 · 取消即拒不入缓存 · 硬顶与重定向复检（来源：OpenClaw 官方《Web search》`docs.openclaw.ai/tools/web.md` 38,574 B / `985360869705` + 《Web fetch》`docs.openclaw.ai/tools/web-fetch.md` 16,680 B / `f944c92fe409`，2026-11-20 实拉）

- **（r976C-1）结构化搜索结果共用 20,000 字符预算，且分配方式不能饿死后面**：URL 与净化后的正文共享这一个预算（外部内容信封不计），**URL 先预留**；正文按“从短到长”分配，但**不改 provider 的结果顺序**——长开头的 snippet 因此吃不掉全部预算、后面每条都能分到一份。净化膨胀也计入预算，任何截断都置 `truncated:true`。
- **（r976C-2）搜索输出只有四种闭合形状，专有字段一律不透传**：`error` / `results`（结构化 provider）/ `answer`（合成型 provider）/ `raw`（两者都不匹配的插件载荷，原样兼容）。规范化分支**不**透传 provider 专有字段（原始分数、摘录、相关搜索、内联引用偏移、模型 id、会话元数据）；这些正是要用的东西时，改用 provider 的专用工具，而不是指望通用 `web_search` 带回来。
- **（r976C-3）`web_fetch` 的 `maxChars` 是“标题+警告+正文”共用的一个池**：`text`/`title`/`warning` 共享 `maxChars`（含封装）；标题与警告各最多 256 字符、两者封装合计 ≤512 且 ≤`maxChars` 的一半；**warning 优先于 title**，没用的元数据空间留给正文；元数据被截短或省略时 `truncated` 也为 true，但**不**产生正文 spill 文件；`length` 是封装后 text 长度、`rawLength` 是封装前抽取长度。
- **（r976C-4）截断落盘要能区分“有部分正文”与“只是元数据被砍”**：超限内容写入私有临时文件并返回 `spill:{path, chars, truncated?}`；`truncated` **只在**该文件确实含部分源内容时才出现——只砍元数据不建 spill。判据：看到 spill 才说明正文被截，别把元数据截断误判成正文丢失。
- **（r976C-5）缓存与取消的边界是“取消即失败”，不是“有缓存就给”**：结果缓存 15 分钟（可配）；`cacheTtlMinutes:0` 同时绕过读与写的缓存，正值只限制**本次请求**复用、旧条目仍按原截止过期；取消发生在抓取、回退处理或连接清理时，调用被**拒绝**而不是返回成功、也不写缓存；已取消的调用即使有缓存结果也拒绝；provider 忽略取消时 core 拒收迟到结果；Readability 抽取一旦进了 worker 就按既有 HTML 限制跑完、迟到结果丢弃。
- **（r976C-6）下载/截断有硬顶，重定向要复检**：`maxCharsCap` 是 `maxChars` 参数硬顶（默认 20,000）；`maxResponseBytes` 默认 750,000（可配 32,000–10,000,000）先截下载；`maxRedirects` 默认 3 且每个重定向都重新做私网/主机检查；`timeoutSeconds` 默认 30。判据：调大 `maxChars` 别指望超过 `maxCharsCap`，先看这两个顶。

## r980A · 工具输出压缩的可验证性六条（来源：docs.openclaw.ai `tools/tokenjuice` 249,677B / 99c7cb908ebf，2026-11-20 r980A 本轮实拉）

- **★装上压缩插件 ≠ 输出真被压缩，验证要看"交付给 agent 的那份结果"**：native codex-rs 的 shell 结果原样保留；Code Mode 里只有内层 OpenClaw shell 结果在序列化给 JS 调用方之前过中间件，**外层 JS 结果不变**（可能装着文件内容、schema 或多个工具的结果），不能把外层信封当成 shell 输出一起压缩。检查插件配置、插件 inspection 都不算证据，`Check the output delivered to the agent, not only plugin inspection`；短输出与精确整文件读取**会刻意保持原样**。→ 判据：**"我开了 reducer"不是省 token 的证据**，拿不到被压缩后的交付体就别宣称收益。
- **★安全清单是"按命令形状"分档，不是一刀切**：精确整文件内容读取**保持 raw**；独立的仓库盘点类命令**可压缩**；**不安全的混合命令序列保持 raw**；且压缩层**不改 shell 输入、不重跑命令、不改 exit code**。→ 判据：**压缩只动"可以丢细节而不丢判断"的输出**；把带副作用的混合序列塞进 reducer，等于拿可复现性换 token。
- **★规则缓存按"选中的工作目录"记账，128 个不同目录后释放**：Tokenjuice 在结果用过 **128 个不同 selected working directories** 后释放编译规则缓存；**被忽略的 fallback 目录不计入**；释放后活跃项目在下一个合格结果上重载规则；**规则选择始终按命令的 cwd**。→ 判据：**多 worktree 并行时缓存会周期性掉温**，这是有界内存的设计而不是故障；把"某次变慢"当归因于 reducer 失效会查错方向。
- **★基准必须同源，否则省下来的数字不可比**：比较两轮要**同 source revision、同任务、同模型、同有效 reasoning effort、同 tool mode、同验证范围**，并以**实际生效的设置**为准；统计**完整任务**——含失败命令、后续模型请求、被省略输出的恢复；**缓存输入单列，不并入总量**。→ 判据：**"小输出 = 省钱"是伪等式**：省了工具输出却多跑两轮模型，净成本可能更高。
- **★失败面与短输出对照不能从基准里剔掉**：要验证 agent **仍能诊断失败**、**exit code 保持完整**；测试类命令可能被**通用 reducer 顶替**专用 reducer，需检查**实际选中的 reducer**；判断压缩后的诊断是否够用时**保留 raw 输出对照**。→ 判据：**只测成功路径的压缩率，会把排障能力悄悄压没**。
- **提升层**：工具（reducer 集成边界与缓存记账）/ 工作流（压缩收益的同源基准与失败面验证）/ 可复用 Skill（"装了≠生效、看交付体"的核查清单）。触发词：safe-inventory policy、128 distinct selected working directories、delivered output、same source revision、exit codes remain intact、Code Mode envelope。

## r981A · 前缀缓存的血缘与钉住六条（来源：docs.openclaw.ai `reference/prompt-caching` 410,690B / sha256 eb248524cb0a，2026-11-20 r981A 本轮实拉；逐串命中 `Changing the model always starts a different cache lineage` / `can also invalidate reuse even when the prompt and model stay the same` / `does not necessarily delete the provider's older cache entry` / `the absence of telemetry does not mean the provider processed every token again` / `never rewrites that definition` / `Actual compaction or reset starts a new prompt series`）

- **换模型=换血缘，换思考档位也可能换血缘**：缓存复用取决于 provider 请求配置而非仅 prompt 文本——**改模型永远开一条新血缘**；**改 thinking / reasoning 等级即使 prompt 与模型不变也可能让复用失效**（Anthropic 文档同样把 thinking budget / effort / mode 列为失效条件）。→ 判据：**"我们没改提示词"不是缓存一定命中的理由**——档位也是请求配置。这条修正了"改 effort 不使缓存失效"的单面说法：**OpenAI Responses 路径能保留原 effort 并追加 turn-scoped 控制，不代表所有 provider 都如此**；跨供应商不要把一条结论当通则。
- **要缓存连续就在建会话时定好模型与档位，中途改就重开会话**：规划中的变更→**新会话**，不要在长会话里换档位再期待命中。
- **失效≠删除**：复用失效只是**下一次请求 miss**，**不一定在正常过期前清掉 provider 侧旧缓存条目**——别把"我改了前缀"当成"旧缓存已销毁"的成本/隐私结论。
- **没计数器不等于全量重算**：provider 不提供 cache 计数时**命中率是未知**，不能读成"它把每个 token 都重算了一遍"；有实时非零值就用实时值，没有才回退 transcript 里最后一条 usage。
- **工具定义是"钉住的字节"，刷新不重写它**：会话建立时捕获的能力与动作 schema 会在 checkpoint 里留存，**后续发现或重连只通过工具结果报告当前能力，从不改写定义**；只有真实的配置 / 技能 / 工具刷新才生效，**per-turn 的 prompt-hook 限制只门控执行、不冻结工具集**。
- **压缩或重置才开新 prompt 系列，权限变更不必换系统提示**：真正发生的 compaction / reset 开新系列；**权限变更通过执行门与历史内指令即时生效，不需要替换早先的 system prompt**——想靠"重写系统提示"来改权限，等于顺手把整段前缀缓存打掉。
→ **提升层**：工具（缓存工程）/ 工作流（会话选型）。触发词：cache lineage、缓存血缘、换档位失效、thinking 失效缓存、失效不等于删除、无计数器未知、live 值优先、工具定义钉住、prompt 系列、权限变更不换系统提示。

## r981C · Token 记账的四类隐形开销六条（来源：docs.openclaw.ai `reference/token-use` 285,060B / sha256 97f657453f0f，2026-11-20 r981C 本轮实拉；逐串命中 `Provider wrappers or safety headers (not visible, but still counted)` / `caps a single tool result at 30% of the` / `16 budget characters (about four estimated tokens) per code point` / `Large provider windows are not enabled automatically when they materially` / `Skills list (metadata only`）

- **看不见的也计数**：provider wrapper、安全头这类**模型看不到但确实进上下文**的内容照样占额度。→ 判据：**"我只发了三句话"不能解释账单项**——先扣掉系统提示、工具 schema、包装层。
- **单条工具结果有独立上限：占上下文份额约 30%**：运行时 context-share guard **把单个工具结果封顶在上下文的 30%**，工具结果上限又由**有效模型上下文**推导。→ 判据：**一条巨长输出就能吃掉三分之一预算**——大结果先裁再进，别指望总量还宽裕。
- **稀有文字按码点加权，估的不是 UTF-16 长度**：预算用**保守加权字符估算**——Tangut / Khitan Small Script / Nushu 与其他补充 CJK 一样按**每码点 16 预算字符（约 4 token）**计；**这不会改 provider 报的 usage**。→ 判据：**"字符数很小"在生僻字/古文/少数民族文字文本里会严重低估**；估预算要按脚本加权，别用 strlen。
- **大窗口不自动开**：**当大 provider 窗口会实质改变成本或延迟时，系统不自动启用它**（例如 GPT-5.5/5.6 的 token 总窗口默认只开较小的活跃输出额度，且 OpenAI 对长上下文另行加价）。→ 判据：**"窗口有 1M 就以为能用 1M"**——默认活跃额度、输出额度与长上下文定价是三件事。
- **图像先降采样再进 transcript / 工具载荷**：降低 vision token 与载荷体积是**默认动作**，不是可选项。
- **技能只放元数据、指令按需加载；大注入文件会被截断并留指针**：系统提示里技能列表**只有 metadata**，指令按 `skills` 工具按需读；**大注入文件超限即截断**，只留**记忆指针**，常规回合走 memory 工具按需取（工具被禁 / 记忆检索不可用 / 工作区不匹配时回落到有界 turn-context 路径）。
→ **提升层**：工具（token 记账）/ 工作流（预算估算）。触发词：隐形开销、wrapper 也计数、单结果 30%、加权字符、16 预算字符、生僻字低估、大窗口不自动开、图像降采样、技能只放元数据、记忆指针。

## r984A · 搜索工具的"可用"是三件事：开着、配好、真能用（来源：docs.openclaw.ai `tools/web` 363,318B / `63932d727fbf`，2026-11-20 r984A 本轮实拉；逐串命中 `separates whether search is enabled from whether a provider is configured and working` / `It does not prove that the provider accepts the credential or is reachable` / `configuration presence is not a health check` / `Explicitly disabled or policy-denied search does not produce a missing-configuration hint` / `continue to read current credentials at execution time`；与 §r976C 分工——那条管搜索结果的预算/缓存/闭合形状，本条管"搜索能力到底在不在"的状态语义）

- **（r984A-1）搜索结果的有效路由有四种，别把"开着"当成"能用"**：选择 agent 与模型后可看到**实际生效的搜索路由**——**原生搜索（native search）/ 托管 provider / disabled / unavailable**。原文明确把三件事分开：**搜索是否启用**、**provider 是否已配置**、**provider 是否真的在工作**。→ 判据：**"我开了搜索"只回答第一问**；要让 agent 真能搜，得看它的有效路由落在四档里的哪一档，`unavailable` 与 `disabled` 是两种不同的病。

- **（r984A-2）凭据在场不等于健康，provider 测试也只证明"那个服务"能跑**：配置里"有凭据或配置信息"只能说明**信息在场**，**不证明 provider 接受这个凭据、也不证明它可达**；测试命令是**按该 provider 的正常账户限额与计费**真发一次查询并给延迟，**它检查的是这个服务本身，不证明某个外部 harness 用过它**（原生搜索跑在模型或 harness 内部）。配置无效或不可用的 provider **保留它自己的诊断**，而不是被笼统归成"没配"。→ 判据：**"配了 key 为什么还搜不到"**——先跑 provider 测试拿真实延迟/错误，别拿配置文件当证据；**"测试过了为什么 agent 还没搜"**——测试证明服务，不证明调用路径。

- **（r984A-3）缺配置要给安装提示，被策略禁掉不给——两种"没有"必须说不同的话**：当**没有任何托管 provider 被配置**时，该搜索工具会**从 agent 的工具清单里整体省略（包括 Tool Search 与 Code Mode 目录）**，并在没有原生搜索的轮次里给一条**简短的配置提示**；而**显式禁用或策略拒绝的搜索不产生"缺配置"提示**——因为它不是配错了，是不许用。**新的工具上下文会拿到已完成的配置，已经在用的工具则在执行那一刻读当前凭据**。→ 判据：**"提示我配 key"只能是配置缺失的信号**；策略拒绝却提示配置，会把人引去改错的地方。工具清单里"少了一个工具"有时是**配置缺**、有时是**策略拒**，先分清再动手。

- **提升层**：工具（能力状态语义与提示分流）/ 工作流（排障顺序：状态→测试→调用路径）。触发词：effective search route、native search、managed provider、disabled、unavailable、credential present is not reachable、provider test bills the account、does not prove the harness used it、tool omitted from catalog、setup hint only when unconfigured、policy-denied no hint、credentials read at execution time。

## r984B · 大活先跑"免费的确定性那段"再花钱：两段抽取 + 增量重抽 + 按预算截答（来源：同上 `skills/graphify/skill.md` 43,126B / `0a3c5561e75e`，2026-11-20 r984B 本轮实拉；逐串命中 `structural extraction (deterministic, free) then semantic extraction (Claude, costs tokens)` / `--update` 只重抽新增或变更文件 / `--cluster-only` 只重跑聚类 / `budget aware output: rank by relevance, cut at budget (~4 chars/token)` / `default 2000`；与 §r804A 嵌入缓存分工——那条管"别重嵌没变的文本"，本条管"整条流水线的成本段位"）

- **（r984B-4）抽取拆两段：结构抽取免费且确定性，语义抽取才计费**：先用 AST 做**结构抽取（确定性、零成本）**，再让模型做**语义抽取（花 token）**；代码文件先跑 AST，之后才进语义段。→ 判据：**"上模型之前能不能先算出来"**——import/调用/引用这类关系不需要模型；把它们先抽干，语义段只补模型才看得出的部分，等于把最贵的一步缩到最小。

- **（r984B-5）三种重跑档位要分清：`--update` 只重抽新增/变更文件、`--cluster-only` 只重跑聚类、全量才重抽一切**：增量档靠内容哈希判断哪些文件变了；只改聚类参数时**不重抽边**。→ 判据：**"改了个聚类参数就把全部文件重抽一遍"是纯浪费**；重跑前先问"变的是内容还是视图"。

- **（r984B-6）检索结果按 token 预算截断，并告诉调用方怎么要更多**：输出**按相关性排序、到预算就切**（约 **4 字符/token** 估算），**默认 2,000**，可用 `--budget N` 调大；被截断时在文末给出提示（"truncated at ~N token budget - use --budget N for more"），而不是静默截。→ 判据：**截断必须自带"如何取全"的出口**；只截不提示，会让下一轮把"没返回"当成"不存在"。

- **提升层**：工具（成本分段与增量重跑）/ 工作流（按预算取答并留出口）。触发词：structural extraction deterministic free、semantic extraction costs tokens、AST first、--update only changed、--cluster-only、budget aware output、4 chars per token、default 2000、truncated notice。

## r993A · 工具名长度预算要算上服务器名前缀：客户端限的是"全名"，长服务器名吃掉每个工具的额度（来源：pipedream 官方文档 `connect/mcp/users.md` 5,411B / dbd35bb09b3d，2026-11-20 r993A 一手实拉逐串命中 `recommends a 128-character limit for tool names, but each client can define its own limit` / `Tool names include the MCP server name you choose` / `"My Pipedream Automation MCP Server" adds 34 characters to every tool name, while "PD" only adds 2`；对 r972A-3 §名字白名单 ≤128 的增量合并——那条管目录侧名字清洗上限，本条管客户端侧全名构成与预算分配）

- **★MCP 工具在客户端呈现的名字=服务器名前缀+工具名，128 字符只是规范建议、各客户端上限自定——服务器命名是全体工具的共享预算**：给服务器起名"My Pipedream Automation MCP Server"给每个工具名加 34 字符，起名"PD"只加 2；遇到工具名超长报错，第一动作是缩短服务器名而不是改工具名。判据：**"工具名没超 128 为什么被拒"先算前缀**——长度校验发生在拼接后的全名上；**服务器名要按"乘以工具数"的总成本起**，短名是零成本优化。**提升层**：工具（命名预算）/ 工作流（MCP 接入排障）。触发词：工具名全名、服务器名前缀、128 建议非硬限、客户端各自上限、缩短服务器名、前缀乘工具数。

## r997B · 双序列化器双语境：紧凑 JSON 进提示词，pretty JSON 给人读（来源：github.com/n8n-io/skills `n8n-expressions-official/SKILL.md` 21,281B `62659f76ca5a`，2026-11-20 r997B 全文实读；mts 内 toJsonString/紧凑/pretty 0 命中；agent-evaluation r991B-2 用过 .toJsonString() 但只管评测格式对齐，本条收其 token 纪律本体；与 av r996B"存储格式≠接口格式"互补——那条管跨边界形状，本条管序列化器按读者选择）

- **★同一份数据进不同语境用不同序列化器，选错直接烧 token 或毁可读性**：①**`.toJsonString()`（紧凑）→ AI 提示词**的正典序列化器——更小、更省 token、在 prompt 模板里更易扫读；②**`JSON.stringify(value, null, 2)`（pretty）→ 人读场景**的正典——邮件正文/Slack 消息/调试输出。**pretty-print 进 LLM 提示词=浪费 token+ clutter 模型上下文**（缩进与换行对模型无语义增益）；紧凑 JSON 进邮件=人不可读。判据：**序列化器按读者选，不按习惯选**——"JSON.stringify 一把梭"在提示词路径上是持续的 token 税；数据进 prompt 前过一遍"这是给模型还是给人"的判别。与本套件"输出贵 5 倍故言简意赅"同族：那条管输出长度，本条管输入侧数据嵌入的格式税。**提升层**：工具（序列化器选择）/ 工作流（prompt 数据嵌入纪律）。触发词：toJsonString 紧凑、stringify null 2 pretty、提示词用紧凑、人读用 pretty、缩进换行无语义增益、格式税、按读者选序列化器。

## r1033B · 实测得来的三条 token 经济学：成本降幅由 cache-write 决定 · "说少"只值 3% · 重复脚本固化成块（来源：github.com/JuliusBrussee/caveman `README.md`（v5.1.0，SHA `d4a620ab75fc1bb64e36695a7fc7c3b8109017b3`）经 GitHub 工具实读，2026-12-02 r1033B；逐串命中 `total input tokens drop 16.3%` / `cuts provider cache-write tokens 57.2%` / `3% shorter than "Answer concisely."` / `cavemanning your prompt makes answers worse` / `397 → 76` / `394 times` / `9.57% of task cost`）

- **★成本降幅 ≠ token 降幅：杠杆在「新鲜工具输出的 cache-write」，不在总输入量**：原文的账本是——32 个任务总输入 token 只降 **16.3%**（2,447,108 → 2,047,020），但会话成本降 **42.9%**（$1.6615 → $0.9482）。机制写得很直白：system prompt 与工具定义在两侧都命中 prompt cache（**0.1× 读价**），而**新鲜工具输出付 1.25× 的 cache-write 价**；把工具输出在线上压掉 85.7% 后，provider 的 cache-write token 降 **57.2%**（497,432 → 212,966）。→ 判据：**"总量差不多所以没必要压"是错的**——同样 100 万 token，命中的是 0.1 倍、新写入的是 1.25 倍，差 12.5 倍；优化顺序应是**先压单次就很大、且每次都要重新写入的工具输出**（日志、diff、JSON、测试输出、网页正文），最后才动对话历史。
- **★"说少"的边际很小，"读少"才是主项；而且千万不要把用户提问也压缩**：实测 `/caveman` 相对 `Answer concisely.` 基线只再省 **3%**（4,119 vs 4,334 tokens），`/ultracave` 才到 35%；作者自己写明 "new models already know it"。同时引用 Adobe 研究：**把用户 prompt 也 caveman 化会让答案变差**，所以该工具**从不改写用户提问**。→ 判据：**输出侧省 token 的上限很低且会伤可读性**；真正该动的是输入侧（工具输出、旧结果、工具清单）。**任何"把用户的话改写得更短再喂模型"的做法都要停**——省的是输入侧自己的冗余，不是用户的表达。
- **★压缩有豁免清单：否定词、数字与单位、代码/命令/路径/错误原文一律逐字保留；安全警告、不可逆操作、用户困惑时切回完整句**：原文规则——"Articles can go. *not*, *never*, *no*, *only* never go. Numbers and units stay exact."；"Payload verbatim: Code, commands, paths, and error messages untouched, character for character"；"Security warnings, irreversible actions, and confused users get full sentences."。→ 判据：**压缩破坏语义的第一现场是否定词被吃掉**（"not required" → "required"）与单位被抹掉（"500 ms" → "500"）；写任何压缩/摘要指令时，把这三类列成白名单，并给"何时停止压缩"的显式出口。
- **★重复写同一段脚本是隐性成本：一周同脚本被重写 394 次，Purdue 测得最高占任务成本 9.57%——固化成一个命名块后测试输出 397 → 76 tokens**：原文 Blocks 段——agent 每次会话重写同一脚本再丢掉；`test-summary` 把 326 个测试的 10,561 tokens 输出压到 76。作者同时保留失败案例：`grep-defs` 块**输给裸 `grep -n`**（489 vs 250），不神化。→ 判据：**同一命令/查询模式重复 ≥3 次就固化成块并写进项目指令文件**（不是记在脑子里）；固化后要像代码一样过 PR 校验，且允许"某块不如原生命令"的记录存在——否则会为了统一而统一。
- **提升层**：工具（cache-write 优先级、豁免清单）/ 工作流（先压工具输出后压历史、重复脚本固化阈值）/ 模型（不重写用户提问的边界）。触发词：16.3% vs 42.9%、0.1× 读价、1.25× cache-write、先压新鲜工具输出、3% 边际、不要压缩用户 prompt、否定词保留、数字单位保留、payload verbatim、安全警告切完整句、394 次重写、9.57% 任务成本、397→76、grep-defs 反例。

## r1052C · 页面/结构类输入先"按需裁剪"再进上下文：默认最小可操作集（来源：同上 agent-browser snapshots 页的过滤矩阵 `-i / -c / -d / -s / -u`，与 diffing 页 `--selector`；2026-12-03 r1052C 实拉）
- **★默认档位选"可操作集"，不是"全量树"**：`-i` 只保留按钮/链接/输入，通常比全树小一个量级。→ 判据：**先问"这一步要操作还是要读"**：要操作就给交互集，要证据才给文本/全树。
- **★三个正交旋钮：范围、深度、密度**：`-s` 限定区域（减少无关分支）、`-d` 限层深（砍掉深层嵌套）、`-c` 去空结构（去壳）；`-u` 是唯一"加信息"的开关，按需开。→ 判据：**压缩先砍范围，再砍深度，最后才砍密度**；顺序反了会先丢掉关键上下文。
- **★压缩后要保留"定位锚"**：无论怎么裁，元素编号/选择器/标题必须还在，否则省了 token 却没法执行。→ 判据：**裁剪产物的可用性检验=能否直接对其中一项发起操作**。
- **提升层**：工具（抓取档位）/ 可复用 Skill（上下文预算）。触发词：interactive snapshot、compact、depth、selector scope、include urls、minimal operable set。

## r1053B · 给模型看的结构化结果优先"紧凑文本树"，不是 JSON、更不是原始 DOM（来源：agent-browser.dev/introduction 260,306B / `7255ae5365c2`，2026-12-03 r1053B 实拉；逐串命中 `Compact text output uses fewer tokens than JSON, designed for AI context efficiency` / `Text output uses ~200-400 tokens vs ~3000-5000 for full DOM` / `Ref-based: Snapshot returns accessibility tree with refs for deterministic element selection`）
- **★同一份结构有三种表示，选最省的那种**：紧凑文本树 ≈200-400 token，完整 DOM ≈3000-5000 token，**差一个数量级**；JSON 居中且引号/括号都是纯开销。→ 判据：**先算"这份结构要占多少 token"再决定格式**；默认塞 JSON/DOM 等于开局就用掉一半预算。
- **★树要带"可引用编号"才有用**：每节点一个 ref，后续操作引用编号，不再回查原结构。→ 判据：**省 token 后还能否直接发起下一步操作**；不能，就只是摘要不是可用表示。
- **★"给模型看"与"给程序读"分开**：程序间交换用 JSON，进上下文用紧凑文本。→ 判据：**同一数据两种序列化并存时，进 prompt 的那份必须是文本版**。
- **提升层**：工具（输出序列化）/ 可复用 Skill（上下文预算）。触发词：compact text output、fewer tokens than JSON、200-400 vs 3000-5000、accessibility tree with refs、deterministic element selection。

## r1055A · 重复截图要"未变即不返回"，大盘响应要"服务端先裁字段"（来源：agent-browser.dev/files 4,275B / `0a2a220aafed` + /network 30,752B / `5c9b0d2051d8`，2026-12-03 r1055A 实拉；逐串命中 `Prefer --if-changed for repeated captures: skipping unchanged images is the most token-efficient option` / `later unchanged captures omit it` / `JSON includes changed, revision, and pixelChangeRatio` / `--fields returns only those fields. Use them to keep large responses out of the agent's context` / `Unknown field names fail with the list of valid ones`）
- **★周期性截图默认开"未变即省略"**：`--if-changed` 首次给路径，之后未变就不返回图片，只给 `changed/revision/pixelChangeRatio`；`--threshold` 会隐含开启并把小幅变化当未变。→ 判据：**同一页面反复截图的成本应按"变化次数"计，不按"截图次数"计**；不判断变化就每次都把整张图塞进上下文，是最贵的省事。
- **★大响应在工具侧裁剪，不要拉回来再让模型挑**：`--where` 过滤条目、`--fields a,b.c` 只回指定字段、`--limit n` 限条数。→ 判据：**"先取全量再总结"应改成"查询时就只要需要的字段"**；裁剪发生在数据源侧，token 才真的不产生。
- **★裁剪参数拼错要显式失败**：未知字段名报错并列出合法字段，而不是静默返回空集。→ 判据：**空结果必须能区分"真没有"与"字段名写错"**，否则会把参数错误当成业务结论。
- **★抓包落盘也要分级**：HAR 默认把文本类响应体内嵌（单条上限 2 MB），`--content none` 只留尺寸与 MIME；含 cookie/token 的 HAR 按敏感文件对待。→ 判据：**为了"以后可能要看"而全量抓响应体，是把存储和泄露面一起放大**。
- **提升层**：工具（截图/查询裁剪）/ 工作流（上下文预算）。触发词：--if-changed、pixelChangeRatio、skipping unchanged images、--fields、--where、--limit、unknown field names、HAR --content none、2 MB per body。

## r1055B · 外部工具目录"先摘要、后取 schema"：预算分级且永不截断标识（来源：agent-browser.dev/webmcp 7,319B / `9d9698dda7d7`，2026-12-03 r1055B 实拉；逐串命中 `Catalogs of up to four tools list full descriptions when they fit in 4 KiB of JSON` / `Larger catalogs are limited to 16 tools and 4 KiB, with descriptions shortened to 160 bytes plus a truncation marker` / `Names and frame identities are never cut into unusable identifiers` / `Schemas and annotations are never included proactively` / `Unchanged catalogs and pages without tools add no context`）
- **★目录只给摘要，schema 按需单取**：宣告阶段不带 schema/annotations；需要参数时用 `list <tool> --frame <id> --json` **只取选中那一个**。→ 判据：**"先把所有工具的参数都拉下来"是预算自杀**——先摘要定位，再按需取一个。
- **★摘要本身有硬预算与降级顺序**：≤4 个工具且塞进 4 KiB 才给全描述；更大目录限 16 个、描述压到 160 字节加截断标记。→ 判据：**降级先砍描述、绝不砍标识**——name/frame id 被截断就等于工具不可调用。
- **★"无变化"必须零上下文**：目录未变、页面无工具都不追加内容；只有全量记录变化才更新。→ 判据：**重复宣告=重复计费**；把"每次导航都报一遍目录"当保险，等于每页都付一次目录钱。
- **★压缩/接管会话后要主动重建目录**：上下文被压缩或加入既有浏览器会话后，用 `list` 恢复，而不是假设还记着。→ 判据：**目录属于易失上下文**，不在压缩后重建就会出现"工具名记得、参数记错"。
- **提升层**：工具（延迟加载）/ 工作流（上下文预算）/ 可复用 Skill（摘要-按需取模式）。触发词：deferred schema、4 tools 4 KiB、16 tools、160 bytes、truncation marker、never cut names、no context when unchanged、list after compaction。

## r1063B · 帮助文本就是上下文预算：逐级发现，每个 `--help` 自带可复制示例（来源：同上 `cli-for-agents/SKILL.md`；逐串命中 `Agents discover subcommands incrementally: mycli, then mycli deploy --help. Do not print the entire manual on every run` / `Let each subcommand own its documentation so unused commands stay out of context` / `Every --help includes Examples with real invocations. Examples do more than prose for pattern-matching` / `Options: --env Target environment` / `Examples: mycli deploy --env staging`）
- **★帮助要"按层给"，不是"一次给全"**：顶层只列子命令，子命令的 `--help` 只解释自己；不用的命令不进上下文。→ 判据：**一次运行只付它用到的那一层文档钱**——把所有子命令的手册塞进顶层 help，等于每个任务都为全库付费。
- **★每个 `--help` 必须有可直接复制的真实调用示例**：示例比散文更适合模式匹配，agent 会照抄示例而不是读完整段说明。→ 判据：**示例要能原样跑通**（含占位符的写法要显式标出）；写"支持指定环境"而不给命令，等于没写。
- **★文档归属跟着命令走**：子命令自己拥有自己的文档，新增命令不必改顶层。→ 判据：**加功能只动一个地方**，否则顶层 help 会随功能增长腐化，最后没人维护。
- **提升层**：工具（help 结构）/ 工作流（按需取文档）/ 可复用 Skill（帮助写法）。触发词：discover subcommands incrementally、do not print entire manual、each subcommand own its documentation、Examples with real invocations、pattern-matching。

## r1085C · 结构化输出的格式本身就是省钱项：流式紧凑 DSL 优于 JSON（来源：GitHub `thesysdev/openui` README 16,842B `3f00cb29c5a8`，2026-12-05 r1085C 实拉；逐串命中 `OpenUI Lang uses up to 67% fewer tokens than JSON` / `Measured with tiktoken (GPT-5 encoder) ... across seven UI scenarios` / `Streaming renderer` / `Parse and render model output progressively ... as tokens arrive`）
- **★要给用户"结构化东西"时，先选格式再谈精简**：同一份界面/表单/图表描述，流式紧凑 DSL 比等价 JSON 少至多 **67%** token（`tiktoken` GPT-5 编码器，七类 UI 场景对比两种 JSON 流式格式）；同时 token 一到就能渐进渲染，JSON 必须收完再解析。→ 判据：**输出 token 是最贵的一端，格式选错等于在源头多付一倍钱**，且用户多等一整段生成时间；这不是"压缩文案"能补回来的量级。
- **★省 token 不能靠删字段，要靠换编码**：删字段会丢语义（下游渲染不出来），换编码只改表达（同样语义、更少字符，如去掉重复键名与括号、用位置/顺序承载结构）。→ 判据：**先问"这个结构能不能用更紧的表达"，再问"哪个字段可以不要"**；顺序反过来就是拿功能换成本。
- **★给用户看的产物按"流式优先"设计**：能增量渲染的格式同时改善首屏与感知速度，即使总 token 相同也更优。→ 判据：评估输出方案时同时记 token 与首帧时延两个数，只记一个会做出错误取舍。
- **提升层**：工具（输出编码选型）/ 工作流（产物格式决策）/ 可复用 Skill（结构化输出模板）。触发词：67% fewer tokens、tiktoken GPT-5、seven UI scenarios、compact DSL over JSON、streaming renderer、progressive render、first frame、换编码不删字段。

## r1086C · 审阅型输出的预算分配：样板只给统计，核心才给全文（来源：GitHub `cursor/plugins`·`pr-review-canvas/skills/pr-review-canvas/SKILL.md`（SHA `1a35b6e87a2762a016bb11e6b986ef5f0d0cb3bb`），2026-12-05 r1086C 实拉；逐串命中 `Boilerplate & mechanical ... Summarize as a list of file names and stats. No inline diffs unless specifically relevant` / `Condensed — enough to confirm correctness` / `Lead with core logic`）
- **★同一份改动要按"读者需要多少细节"分三档付费**：核心逻辑给完整 diff 与上下文；接线/集成压缩到"足以确认正确"；样板与机械改动**只给文件名和统计，不给 inline diff**（除非明确相关）。→ 判据：**把 200 行 import 重排逐行贴出来，花的是审阅者的注意力和你的输出 token 两份钱**；信息密度应随"这块会不会藏 bug"递减。
- **★顺序也是预算**：把最贵的细节放在最前，读者在注意力最锋利时读完；否则前 20 个样板文件就把预算耗光，真正的改动被扫读。→ 判据：**输出预算不只是字数，还有读者的读取次序**。
- **提升层**：工作流（分层呈现）/ 可复用 Skill（审查报告模板）。触发词：boilerplate summarize、no inline diffs、condensed diff、reviewer attention budget、core logic first。

## r1102C · MCP 的账要分三处记：定义每次会话都付、答复体积没人量、instructions 会被截断；瘦身必须用真实任务复跑证明（来源：raw.githubusercontent.com/tonysafonov/mcp-diet/main/README.md 8,307B `0d1a6bfb6616`，2026-12-05 r1102C 一手 raw 实拉；逐串命中 `Definitions are paid on every request` / `A 71-tool server costs ~25k tokens before the user says anything` / `Answers are the cost nobody measures. The same 12-issue search returned 918 characters from one server and 27,785 from another` / `output schemas don't reach the model and are reported separately` / `whether they pass Claude Code's 4,096-character cut` / `269 auto-generated 'title' keys in input schemas (pydantic noise the model doesn't need)` / `"Smaller" is not "better" until an agent proves it. Every change here is checked by real runs, not just unit tests.` / `8 workflow tools plus one call_api escape hatch` / `help text moved into errors` / `references collapsed to display names and compact answers`）

- **★MCP 成本分三处，必须分开量：①工具定义（name+description+schema，模型每次会话都看，71 工具≈24.8k token）②答复体积（同一问题的返回字符数可差 30 倍：918 vs 27,785）③server instructions（Claude Code 在 4,096 字符处截断，超了等于没有）**。→ 判据：**只优化第①处会得到"定义很瘦但每次回答灌爆窗口"的假瘦身**——答复是**每轮**成本，定义是**每会话**成本，量纲不同不能相加比较；`output schema` 会出现在 `tools/list` 里但不发给模型，把它算进模型侧预算会高估，反过来忽略它又会误判"服务端很轻"。同理，自动生成的 `title` 键、nullable union 是模型不需要的 schema 噪声。
- **★瘦身套路是"少而通用 + 逃生口"：把 71 个按端点切分的工具收成 8 个工作流工具 + 1 个 `call_api` 逃生口；帮助文本从描述搬进错误信息（按需出现）；引用折叠成显示名；答复只回必要字段**；每改一步**重测**，最后**用真实任务在只挂这个 server 的 agent 里跑一遍**（工具调用数、错误数、token、成本），并对比开/关 tool search 两种情形。→ 判据：**"更小"在真实任务跑通前不算"更好"**——单测只证明代码没崩，不证明 agent 还能找到并正确使用这个工具（tool search 只靠名字和 instructions 检索，工具改名/删描述会直接让它消失）；验收要同时报**定义瘦了多少、答复瘦了多少、任务通过率有没有掉**。→ **提升层**：工具（MCP 计量与瘦身）/ 工作流（改后复跑）/ 可复用 Skill（服务端设计清单）。触发词：MCP 三处成本、定义常驻、答复体积、4,096 截断、output schema 不进模型、pydantic title 噪声、8 工作流工具 + call_api、help 进错误、真实任务复跑。

## r1103A · 整段隐藏目录必须是"失败即不动"；候选注入只给自报可触发的技能（来源：raw.githubusercontent.com/eiei114/pi-skill-shiori/main/README.md 9,093B `6500f65ed8b0`，2026-12-05 r1103A 一手 raw 实拉；逐串命中 `Prompt-boundary suppression is intentionally conservative: if Shiori cannot safely recognize a catalog boundary, it leaves the prompt untouched and warns instead of deleting too much` / `treats skills as explicit by default and only candidates skills marked as triggerable` / `Zero-Catalog Mode` / `shiori_load_skill` / `injects short skill suggestions instead of full SKILL.md files`）

- **★砍目录的前提是"能确定这段就是目录"；认不出边界就不动，并显式告警**：官方对提示词边界压制采取保守策略——无法安全识别目录边界时保留原提示词并告警，宁可多付 token 也不多删。→ 判据：**压缩的失败方向不对称**——多留一段目录只是贵，误删一段系统指令会让模型丢掉约束且毫无察觉；所以"删"必须有可验证的边界证据，"不删"只需要一个疑问。与 cc §压缩边界分工：那条管会话历史怎么切，本条管系统提示里"这一段是不是技能目录"这种身份判断必须先证实后动手。→ **提升层**：工具（目录压制开关）/ 工作流（失败安全默认）。触发词：失败即不动、fail-safe suppression、边界认不出就保留、宁贵不删、告警代替静默。
- **★候选注入只给"自报可触发"的技能，默认全部显式可见**：`treats skills as explicit by default and only candidates skills marked as triggerable`——技能要在元数据里自己声明可被按需推荐，才进入候选池；未声明的一律常驻，不参与隐藏。→ 判据：**"按需加载"的权力要由技能作者显式交出**——靠系统猜"这个技能大概这次用不上"会静默埋掉冷门但关键的技能（正好是出事时才用的那些）；显式标记还把成本算清：候选摘要 + 一个 `load_skill` 入口，比整份 SKILL.md 便宜一个量级。与 §r1055B 的分工：那条管目录内摘要怎么分级，本条管"哪些条目有资格被摘要替代"。→ **提升层**：工具（技能元数据字段）/ 可复用 Skill（triggerable 声明规范）。触发词：triggerable、显式默认、按需加载需自报、候选摘要、load_skill、别猜技能用不用得上。

## r1107A · 把"发现循环税"一次性付清：反复重建目录/回退重读才是隐性大头（来源：raw.githubusercontent.com/virgiliojr94/book-to-skill/master/README.md 19,536B `fd01c22f74b5`，2026-12-05 r1107A 一手 raw 实拉；逐串命中 `The Discovery Loop Tax` / `re-fetches the ToC, backtracks, and re-processes all of it on every turn` / `pays that structuring cost once, at conversion` / `queries stay proportional to the answer`）
- **★估 token 不能只算"塞进去多少"，要算"每次回答前导航了多少"**：PDF/长文档 agent 每轮都会重取目录、回退、重处理同一批内容——这部分成本与问题无关、与文档规模成正比，是纯损耗。
- **★判据：一次性结构化，让单次查询开销与答案规模成正比**；如果同一份长材料被反复整体读入，先做索引/分章再答，而不是调大上下文窗口。
- **提升层**：工作流（成本结构判断）/ 可复用 Skill（长文档先结构化再问答）。

## r1124C · 冻结确定性上游：把"每次都重算"的不变量摘出重复付费（来源：LangFlow《Components overview》`docs.langflow.org/components-processing`，2026-12-06 r1124C 实拉；逐串命中 `Freezing a component also freezes all components upstream of the selected component` / `prevents that component and all upstream components from re-running, and it preserves the last output state` / `Any future flow runs use the preserved output`）

- **★冻结的粒度是"该组件 + 全部上游"，冻结的是输出而非配置**：上游一旦冻结，后续运行不再重跑，直接复用上次输出；因此它省下的是**重复执行成本**（模型调用/检索/抓取），不是存储成本。
- **判据**：只冻"输入不变且结果确定"的上游——纯解析、固定提示词、静态知识抽取可以冻；带时间、随机采样、外部实时状态的不冻，否则会把过期结果当最新用。冻之前先问一句：**这段上游的输入，在两次运行之间真的没变吗？**
- **与"缓存"类条目分工**：缓存按 key 命中，冻结按"我声明它不变"；声明错了不会报错，只会静默用旧值——所以冻结要配一条"什么时候解冻"的规则。
- **提升层**：工具（执行成本）/ 工作流（重复任务复用）。

## r1125C · 按次还是常驻：把"等"和"待命"分开计价（来源：Pipedream《Settings》`pipedream.com/docs/workflows/settings/`，2026-12-06 r1125C 实拉；逐串命中 `5 credits for every 10 minutes a dedicated worker is live, per worker, per 256MB memory` / `10 minutes is the minimum interval that Pipedream charges for usage` / `any change to dedicated worker configuration, (including worklow deploys) will result in an extra 5 credits`）

- **★常驻成本按"活着的时间"计，不按"干活的时间"计**：专用 worker 5 credits / 10 分钟 / 每个 / 每 256MB，且**最少按 10 分钟计**——活 1 分钟也收 5 credits。判据：**低频任务不要买常驻**；一天只跑几次的任务，冷启动的几秒远比 24 小时待命便宜。
- **★冷启动有明确触发条件，可以算而不是猜**：约 5 分钟无请求后的首个请求会冷启动，需要新执行环境，耗时数秒；专用 worker 部署本身要 5-10 分钟。判据：**只有"用户正在等响应"的链路（同步 HTTP、聊天机器人）才值得为冷启动付费**；后台批处理等几秒无感。
- **★配置变更也是计费事件**：改 worker 配置（含每次部署 workflow）都额外收 5 credits。判据：**频繁改配置的调试期不要开常驻**，否则每改一次都在为"重新待命"付费。
- **★内存是价格乘数，不是性能开关**：默认 256MB，可加到 10GB，费用与内存成正比。判据：**先证明是内存瓶颈（OOM/频繁换入换出）再加**；把"加大内存"当通用提速手段，等于按倍数买同样的吞吐。

**提升层**：工具（常驻/按次计价口径）/ 工作流（何时预热、何时让它冷）。

## r9026 下沉条目（原文已下沉 references/knowledge-base.md §r9026）

## r9025 下沉条目（原文已下沉 references/knowledge-base.md §r9025）

## r9024 下沉条目（原文已下沉 references/knowledge-base.md §r9024）

## r9023 下沉条目（原文已下沉 references/knowledge-base.md §r9023）

## r9022 下沉条目（原文已下沉 references/knowledge-base.md §r9022）

## r9021 下沉条目（原文已下沉 references/knowledge-base.md §r9021）

## r9020 下沉条目（原文已下沉 references/knowledge-base.md §r9020）

## r9019 下沉条目（原文已下沉 references/knowledge-base.md §r9019）

## r9018 下沉条目（原文已下沉 references/knowledge-base.md §r9018）

## r9017 下沉条目（原文已下沉 references/knowledge-base.md §r9017）

## r9016 下沉条目（原文已下沉 references/knowledge-base.md §r9016）

## r9015 下沉条目（原文已下沉 references/knowledge-base.md §r9015）

## r9014 下沉条目（原文已下沉 references/knowledge-base.md §r9014）

## r9013 下沉条目（原文已下沉 references/knowledge-base.md §r9013）

## r9012 下沉条目（原文已下沉 references/knowledge-base.md §r9012）

## r9011 下沉条目（原文已下沉 references/knowledge-base.md §r9011）

## r9010 下沉条目（原文已下沉 references/knowledge-base.md §r9010）

## r9009 下沉条目（原文已下沉 references/knowledge-base.md §r9009）

## r9008 下沉条目（原文已下沉 references/knowledge-base.md §r9008）

## r9007 下沉条目（原文已下沉 references/knowledge-base.md §r9007）

## r9006 下沉条目（原文已下沉 references/knowledge-base.md §r9006）

## r9005 下沉条目（原文已下沉 references/knowledge-base.md §r9005）

## r9004 下沉条目（原文已下沉 references/knowledge-base.md §r9004）

## r9003 下沉条目（原文已下沉 references/knowledge-base.md §r9003）

## r9002 下沉条目（原文已下沉 references/knowledge-base.md §r9002）

## r9001 下沉条目（原文已下沉 references/knowledge-base.md §r9001）

## r1134A · 插件整包常驻税与三层排障（来源：Claude Code《Plugins overview》，2026-12-06 实拉）（全文见 references/knowledge-base.md）

## r1135B · 缓存分因归账：miss 需 >5% 且 ≥2000 tokens、四类 cause、expected_rebuilds 不算 miss、只统计主会话（来源：Claude Code《Status line》2026-12-06 实拉）（全文见 references/knowledge-base.md）

## r1135C · 使用归因是“占比”不是“节省额”：一行可计入多行、合计可超 100%（来源：Claude Code《Manage costs effectively》2026-12-06 实拉）（全文见 references/knowledge-base.md）

## r1140C · 每步回调按步距离修剪：清掉 `step_number <= 当前-2` 的旧截图，只留最近一张；只裁二进制观察，文本动作与结论保留（来源：smolagents《Manage your agent's memory》2026-12-06 实拉）（全文见 references/knowledge-base.md）

## r1142C · 空闲触发者清单与并行乘数：没人打字也在发全量上下文（来源：Claude Code《Manage costs effectively》2026-12-07 实拉）（全文见 references/knowledge-base.md）

## r1142C · 缓存未命中要二分：`expected rebuild` ≠ 真 miss；`/clear` 免费、`/compact` 是请求（来源：同上）（全文见 references/knowledge-base.md）

## r1143C · 插件按回合收"目录税"：未调用的技能描述也计上下文；治理手段是停用不是卸载（来源：Claude Code《Plugins overview》2026-12-07 实拉）（全文见 references/knowledge-base.md）

## r1144B · MCP 描述按"是否经 tool search"分两档截断（4,096 / 16,384），检索词必须前置；输出上限是 token/字符/字节四道门（来源：Claude Code《Connect Claude Code to tools via MCP》2026-12-07 实拉）（全文见 references/knowledge-base.md）

## r1147B · 摘要别另起干净请求：复用同一 system prompt / 工具 / cache 标记再追加一条指令（成本≈一次缓存回合，且看全史）；任何改前缀的动作都让缓存归零（来源：OpenClaw《Compaction》Warm request 实拉）（全文见 references/knowledge-base.md）

## r1149C · fan-out 的前缀缓存要"错峰放行"：先让一个跑起来，其余的等它首个响应再一起放（来源：Claude Code《Workflows · Prompt caching in a fan-out》`code.claude.com/docs/en/workflows` 2026-12-07 实拉；逐串命中 `build the same tools-and-system-prompt prefix` / `holds all but the first until the first agent's response begins` / `CLAUDE_CODE_WORKFLOW_PREFIX_STAGGER_MS` / `5000 by default` / `Set it to 0 to disable the hold` / `subagentPromptCacheTtl` / `Up to 16 concurrent agents by default` / `Up to 4,096 items in a single parallel() or pipeline() call` / `1,000 agent() calls per run`）（全文见 references/knowledge-base.md）

- **★同质并发共享前缀，但"同时发"会让它们各自冷算**：同模型、同 effort、同 agent 类型、同工具、同输出 schema、同工作目录的代理会构造出**同一个 tools+system-prompt 前缀**；运行时把除第一个外的代理**压住**，等第一个的响应开始后再一起放行，使它们的首个请求直接读那份已建好的前缀。默认最多压 5,000ms（`CLAUDE_CODE_WORKFLOW_PREFIX_STAGGER_MS`），设 0 关闭。⇒ 判据：**fan-out 的省钱点不在并发度，而在"首个请求之前有没有人把前缀算热"**；要并行就别让 N 个代理同时冷启动。**提升层**：工具（调度）/ 工作流（成本）。
- **★缓存 TTL 按"桶"算，跨桶默认只有 5 分钟**：工作流代理的请求落在主对话缓存 TTL 桶之外，默认只保 5 分钟（订阅也一样）；要 1 小时需设 `subagentPromptCacheTtl: 1h`，且 1 小时写入按更高价计费。⇒ 落法：长 fan-out 中途有空档时，先算"空档 > 5 分钟吗"，否则续跑等于重新冷算。**提升层**：工作流（TTL 预算）。
- **★并发与批次都有硬顶，超了是报错不是排队**：默认最多 16 个并发代理（CPU 少时更少，可调到 1–256）；单次 `parallel()` / `pipeline()` 最多 **4,096** 项（超出直接拒绝，防"静默丢一部分"）；每次运行最多 **1,000** 次 `agent()` 调用。⇒ 落法：大批量先按 4,096 分片、按 1,000 次调用预算估运行数，别等运行到一半才发现被拒。**提升层**：工具（限额）/ 工作流（分片）。

## r1151C · 省 token 的钩子应该"改写命令"而不是"读完后裁剪"：PreToolUse 用 `updatedInput` 把 `npm test` 改成 `| tail -100`，模型从未见过全量输出（来源：Claude Code《Manage costs · Offload processing to hooks and skills》`code.claude.com/docs/en/costs.md` 2026-12-07 r1151C 一手实拉 47,104 字符；逐串命中 `Instead of Claude reading a 10,000-line log file to find errors, a hook can grep for ERROR and return only matching lines` / `reducing context from tens of thousands of tokens to hundreds` / `hookSpecificOutput` / `hookEventName: "PreToolUse"` / `updatedInput` / `modified tool input keys`）（全文见 references/knowledge-base.md）

- **★两种省法成本不同**：让模型先读 10,000 行再裁剪，全量输出**已经进了上下文**，裁剪只是事后止损；在 `PreToolUse` 里改写 `tool_input.command`（如给测试命令追加 `2>&1 | tail -n 100`），模型**从未见过**全量输出。⇒ 判据：**能在工具执行前缩小的，不要留到执行后**；事后总结仍要付一次满额 token。
- **★改写是"改入参"，不是"改结果"**：钩子返回 `hookSpecificOutput.updatedInput`，把新命令塞回 `tool_input`；不是过滤 `tool_response`。⇒ 落法：写钩子时匹配"哪些命令值得截断"（测试、构建、日志抓取），只对这些命令改写，其余原样放行，避免把需要全量的命令也截掉。
- **★生效要有可观察证据**：`claude --debug-file` 里出现 `modified tool input keys` 并列出生效字段，才算真的改了；`/hooks` 只能证明钩子挂上了。⇒ 判据：**"钩子存在"≠"钩子改写了这次调用"**。
- 提升层：工具（钩子改写）/ 工作流（上下文预算）。

## r1151C-2 · 并行工具调用要用 `PostToolBatch` 而不是 `PostToolUse`：前者每批一次、拿到整批 `tool_calls`，后者每工具一次且并发触发；两者 payload 形状不同（来源：Claude Code《Hooks reference · PostToolBatch》`code.claude.com/docs/en/hooks.md` 2026-12-07 r1151C 一手实拉；逐串命中 `PostToolUse fires once per tool, which means it fires concurrently when Claude makes parallel tool calls` / `PostToolBatch fires exactly once with the full batch` / `inject context that depends on the set of tools that ran rather than on any single tool` / `tool_response contains the same content the model receives in the corresponding tool_result block` / `For Read, that means line-numbered text rather than raw file contents` / `The tool_response shape differs from PostToolUse's` / `Returning decision: "block" or continue: false stops the agentic loop before the next model call`）（全文见 references/knowledge-base.md）

- **★粒度决定能不能做"跨工具判断"**：要判断"这三次 Read 合起来覆盖了哪些文件/有没有漏"，只能用 `PostToolBatch`（一次拿全批 `tool_calls[]`）；`PostToolUse` 在并行时是并发触发的，彼此看不到对方。⇒ 判据：**依赖"整批"的逻辑放 Batch，依赖"单个工具"的逻辑放 PostToolUse**。
- **★payload 不是同一个东西**：Batch 的 `tool_response` 是**模型看到的序列化 tool_result**（Read 是带行号的文本），PostToolUse 给的是结构化 `Output` 对象。⇒ 落法：解析 Batch 结果要按"模型所见"的格式写，别拿 PostToolUse 的字段名硬套。
- **★Batch 能注入一次、也能停循环**：`additionalContext` 在下次模型调用前注入一次；返回 `decision: "block"` 或 `continue: false` 会在下次模型调用前停掉 agentic loop，理由进 transcript 且留在对话里。⇒ 判据：要"整批跑完再统一提醒/统一熔断"，这是唯一正确挂点。
- 提升层：工具（钩子选型）/ 工作流（批量治理）。

## r1152A · MCP 工具输出有三档预算：10k 警示、25k 默认上限、50k 字符强制落盘，单工具可自带限额（来源：Claude Code《MCP》`code.claude.com/docs/en/mcp.md` 2026-12-07 r1152A 实拉 191,057 字节；逐串命中 `Output warning threshold` / `fixed 10,000 tokens` / `MAX_MCP_OUTPUT_TOKENS` / `The default maximum is 25,000 tokens` / `anthropic/maxResultSizeChars` / `longer than 50,000 characters, whatever its token count`）

- **★三档不是一条线**：转写视图在**单次输出超 10,000 tokens** 时给警告；`MAX_MCP_OUTPUT_TOKENS` 控制**允许上限，默认 25,000**；而**纯文本结果超 50,000 字符时与 token 数无关、一律落盘成文件**。⇒ 判据：预警线、硬上限、落盘线是三个独立阀门，只调一个会漏。
- **★单工具可覆盖全局上限**：声明了 `anthropic/maxResultSizeChars` 的工具按自己的值走，**无视 `MAX_MCP_OUTPUT_TOKENS`**；返回图片的工具另算。⇒ 落法：宽输出的工具单独设限，别拿全局上限当唯一闸门。
- **★落盘是"字符"维度**：50,000 字符阈值不看你有没有超 token，长日志/长表格即使 token 不多也会被写成文件、只回路径。⇒ 判据：要模型读到全文就得主动分段取，别指望一次返回。
- 提升层：工具（输出治理）/ 工作流（上下文预算）。

## r1152B · 状态栏是"常驻预算仪表"：脚本从 stdin 收会话 JSON，可实时显示上下文占用与成本（来源：Claude Code《Statusline》`code.claude.com/docs/en/statusline.md` 2026-12-07 r1152B 实拉 62,656 字节；逐串命中 `The status line is a customizable bar` / `runs any shell script you configure` / `It receives JSON session data on stdin` / `monitor context window usage, costs, and git status` / `a color-coded context bar`）

- **★预算要放在"每轮都看得见"的地方**：状态栏每屏可见，能显示上下文百分比与累计成本；比起事后看报表，它把"快满了/花多了"变成即时信号。⇒ 落法：把上下文占用与本次会话成本放进常驻状态，触发主动压缩/收尾，而不是等报错。
- **★输入是结构化 JSON**：脚本从 stdin 拿会话数据再自行渲染，输出什么由脚本决定。⇒ 判据：要什么指标就解析什么字段，别在状态栏里跑重活（每次刷新都执行）。
- **★多行可分组**：示例把 git 信息放第一行、上下文进度条+成本+时长放第二行。⇒ 落法：一行"环境"，一行"预算"，信息密度高且不干扰。
- 提升层：工具（可观测）/ 工作流（预算治理）。

## r1153A · 技能描述清单按上下文窗口的 1% 分预算，超限先丢「最少被调用」的描述——技能越多，长尾技能越先失去触发词（来源：同上《Skill descriptions are cut short》《Find unused skills》；逐串命中 `The budget scales at 1% of the model's context window` / `Claude Code drops descriptions starting with the skills you invoke least` / `The listing always contains every skill name` / `The Skills row in /context reports the size of the listing after the budget is applied`）

**做法**：技能库规模本身就是每轮固定开销。清单只保证「名字全在」，描述按调用频次淘汰——高频技能保全文，低频技能只剩名字，触发词消失后更难被调用，形成「越冷越冷」的正反馈。

**落地判据**：① 描述写「触发词前置 + 一句话职责」，别把长段说明塞进 description；② 定期按成本/使用率裁剪从未触发的技能，而不是只加不减；③ 无法读 `/context` 时，用「description 字数 × 技能数」粗估，控制在上下文 1% 以内。

**提升层**：工具（上下文预算口径）+ 工作流（技能库退役）。

## r1153B · token 计数以 provider 实际用量为锚：请求扩展已测前缀就只计新增，否则整体重估；超预算在送 provider 前就进 recovery（来源：同上《ownsCompaction: true》；逐串命中 `the host anchors its estimate to that provider usage and counts the appended content` / `Otherwise, it estimates the actual system prompt, messages, and tools afresh` / `Requests that exceed the host's prompt budget enter recovery before reaching the provider` / `The engine's estimatedTokens does not control this decision`）

**做法**：不要用「字符数÷常数」的全局自估当准绳。正确口径是分层：① 上一轮 provider 返回过 usage，且本轮请求只是在其后追加 → 用旧 usage + 新增内容估算；② 前缀变了（改 system prompt、换工具集、重排消息）→ 必须整体重估；③ 判断是否超限用宿主预算，不用组件自报的 `estimatedTokens`。

**落地判据**：改系统提示、增删工具、切换模型都会让「已测前缀」失效，此前的缓存计量全部作废；这也是「改配置后应重开会话」的量化解释。

**提升层**：工具（计量口径）+ 工作流（预算前置拦截）。

## r1182C-1 · 渠道输出先转 IR 再分块：预算按“渲染后大小”算，不按源 Markdown 算（来源：docs.openclaw.ai `concepts/markdown-formatting` 37,647 字全文，2026-12-08 r1182C 本轮 curl 200 逐串命中）

- **一条流水线四步，格式化与分块不在同一层**：Markdown 先 parse 成共享 IR（plain text + style spans：bold/italic/strikethrough/code/code block/spoiler/blockquote/heading 1–6 + link spans，offset 用 UTF-16 code unit）；再 chunk IR（`chunkMarkdownIR` / `renderMarkdownIRChunksWithinLimit`），span 随文本一起切；然后按渠道 marker map 渲染。判据：**先切源 Markdown 再逐段格式化会切断 span**——必须在 IR 层切，渲染器才能在下一块重开未闭合样式。
- **预算要量“渲染后”而不是源串**：渲染尺寸 chunker 对每个候选在**渠道转义与链接重写之后**测量，并同时返回被接受的源切片与渲染 payload。判据：转义、链接改写、列表/引用前缀都会增字符，按源串长度估预算会低估；分块上限取渠道 adapter/config 的单位，不取统一 token 数。
- **表格是渠道能力，不是 Markdown 语义**：只有渠道 opt-in 才 parse 表格；模式 `code`（等宽 ASCII 兜底默认）/ `bullets`（每行转 label:value 子弹）/ `block`（传输支持才原生，否则回 code）/ `off`（不解析，原文透传）。各渠道默认不同（Matrix=block、Mattermost=off、Signal/WhatsApp=bullets、Telegram=block 但无 richMessages 时落 code）；无显式默认落 code。判据：**同一张表发不同渠道要按渠道模式预期长度**，`block` 失败会回 code，可能突然变长。
- **分块不变量**：围栏代码块保持整块并带尾换行，确保闭合 fence 正确；列表与引用前缀属于 IR 文本，不在前缀中间切；列表项内的段落/标题/代码块在 IR 中保持分离；inline style 永不跨块切断，渲染器在下一块开头重开。判据：**分块后格式错乱，先查是不是在源串上切而非 IR 上切**。
- **HTML/边缘字符**：raw inline HTML 词素保留原字节；属性值或可识别 inline comment 里的 Markdown marker/entity 不按 Markdown 解析；HTML block parsing 关闭，容器内 Markdown 仍生效；工作区文件名里的 CR/LF 继续转义，不制造块边界；生成 inline code 用 CommonMark padding 保留有意义的边缘空格（tab/NBSP），全空格值不 padding。
- **提升层**：工作流（渠道输出与预算顺序）/ 工具（IR chunker 与 table mode）/ 可复用 Skill（跨渠道格式保真清单）。触发词：markdownToIR、chunkMarkdownIR、renderMarkdownIRChunksWithinLimit、UTF-16 offsets、table mode code/bullets/block/off、fenced code block、style reopen、CommonMark padding。

## r1182C-2 · 配额与成本是两条账：provider-reported 不跟本地估算相加，账号不明就报 unknown（来源：docs.openclaw.ai `concepts/usage-tracking` 59,893 字全文，2026-12-08 r1182C 本轮 curl 200 逐串命中）

- **provider 配额 ≠ 本地成本估算**：usage 只拉 provider usage endpoint 的 plan/quota window/balance/spend/budget/daily cost/token-model attribution，不做估算账单；本地 session token/cost 是另一条账。OpenClaw 明确**不把 provider-reported totals 与 local session estimates 合并**，两段回答不同问题。判据：**不能用“配额还剩多少”推“这次花了多少钱”**。
- **账号归属先于数字**：配额事实只 join 到 session 当前选中的 auth profile，不 join 到“该 provider 的第一个响应”；自动选号、测量无归属、归属冲突一律显示 `Quota account unknown`，不猜；model picker/account summary 也不借别的账号的 plan 名。判据：**账号不明时数字宁可缺，不可错标**。
- **三种 session 状态与优先级**：`unset` 落到 `messages.responseUsage` 配置默认再到 `off`；显式 `off` 永远 off，非 off 配置默认不能重新打开；显式 `tokens`/`full` 覆盖配置默认。优先级 = session override → channel config → default → off。`/usage off` 持久化字面量 `"off"`，`/usage reset`（default/inherit/clear/unpin）才清 override；`/reset` `/new`/session rollover 保留显式偏好。判据：**“关掉”和“没设”是两种状态**，不能用清配置代替用户关闭。
- **footer 模式能力不同**：`/usage tokens` 只给 `Usage: X in / Y out` 与可用 cache 计数，缺一侧记 `?`，不把总数反推拆分；两侧都缺但有已知总数才 `Usage: 1.3k total`；该模式**从不估算 cost**。只有 `/usage full` 才带 model/reasoning/fast-slow/context window/cost。provider usage 缓存 60s，可用 `models.usage.cacheTtlMs` 调整，0 禁用复用。
- **日期范围默认 UTC**：`usage.cost` / `sessions.usage` 的 `mode:"specific"` 用 IANA `timeZone` 才按本地日与 DST；无 timeZone 时 `utcOffset` 必须在 UTC-12:00～UTC+14:00，非法非空 offset 返回 `INVALID_REQUEST`，不静默回 UTC。管理账单用 Admin key，推理凭据绝不被送去 organization API；订阅配额与 API 计费是两个 surface。
- **提升层**：工具（配额/成本分账与账号归属）/ 工作流（footer 状态机与日期口径）/ 可复用 Skill（“未知不猜、两条账不合并”的成本汇报规则）。触发词：provider-reported quota、local cost estimate、Quota account unknown、authProfileId、responseUsage、/usage off、/usage reset、tokens/full、60s cache、IANA timeZone、INVALID_REQUEST、Admin key。

## r1186C-2 · Tool Search 的“一次修好”错误契约：字段+收到类型、schema ≤8,192 字符整份回传、敏感字段脱敏、工具族整组显隐（来源：OpenClaw 官方《Tool Search》`docs.openclaw.ai/tools/tool-search` 355,750 B / `3fc092ee492e`，2026-12-09 r1186C 本轮实拉；逐串命中 `names the rejected field and the received type` / `full input schema when it fits in 8,192 characters` / `Short scalar previews` / `Sensitive fields and registered secrets are redacted` / `A tool family is shown or deferred as one unit` / `dispatch_action carries their repeat exemption` / `points back to the skill’s complete instructions`）

- **★非法参数错误必须点名“哪个字段、收到什么类型”，schema 放得下就整份回传，让模型一轮改对**：OpenClaw 自有工具与 MCP 工具**在目标执行前就拒绝非法参数**；**错误点名被拒字段与收到的类型**，并在**完整输入 schema 能塞进 8,192 字符时一并返回**，**模型无需再调 `tool_describe` 即可重试**；schema 更大时**返回有界 expected input signature + `tool_describe` 引用**。MCP 输入**不做类型强制转换**，**OpenClaw 编译不了的 MCP schema 仍交给 server**。→ 判据：**错误文本要能直接修参数**；只回 `invalid arguments` 等于把一次可修错误拖成两轮。
- **★短标量预览只暴露“类型形态”，敏感字段、注册密钥、任意文本、容器内容一律脱敏或扣留**：**短标量预览能显示 `"10"` 写成字符串这类序列化错误**；**敏感字段与已注册密钥被脱敏**；**任意文本与容器内容被扣留**。→ 判据：**给“长什么样”不给“里面是什么”**；预览要停在能判断引号与类型的粒度。
- **★工具族按整组显隐，不能只露一部分；轮询工具的重复豁免挂在 `dispatch_action` 上**：**一个工具族要么整组可见、要么整组延迟**——**委派族（`sessions_spawn` / `subagents` / `agents_wait`）只能一起出现**，避免模型以为能力缺了一半；**轮询类工具保持延迟**，**`dispatch_action` 携带它们的 repeat exemption**，所以通过它轮询**不会被误判为重复调用**；**`progress_card` 这类常驻卡在默认 runner 首请求里直接带完整 schema**。→ 判据：**半个工具族比没有更坏**；轮询要走 dispatch，别直接反复调原工具。
- **★把技能名当工具 ID 调用时，错误要指回技能完整说明，不许把模型带进工具搜索**：**若模型把已准入的技能名误当工具 ID**，**错误要指回该技能的完整说明**，而不是让模型再去 tool search 里绕一圈。→ 判据：**错误路由要指向正确入口**；指错入口会让模型在错误的目录里反复找。
- **提升层**：工具（参数校验错误的可修复性）/ 模型（少一轮猜参数）/ 工作流（工具族与轮询的调用路径）/ 可复用 Skill（“错误即修复指令”的接口验收）。触发词：rejected field、received type、8,192 characters、expected input signature、short scalar preview、registered secrets redacted、tool family as one unit、repeat exemption、skill name mistaken for tool ID、MCP no coercion。

## r1187C-3 · 聊天流式不是 token delta：块流与预览流两层、75ms 合并、`text_end`/`message_end` 两种断点，未定尾只能在“尾”等（来源：docs.openclaw.ai `concepts/streaming` 330,860B，2026-12-09 r1187C 本轮 curl 200 实拉全文；逐串命中 `there is no true token-delta streaming to channel messages` / `75 ms cadence` / `blockStreamingBreak` / `message_end` / `splits on blank lines (paragraph boundaries), not every newline` / `Only that pending tail waits` / `does not reclassify earlier text as commentary` / `from the assistant text after the last tool call`）

- **★通道消息没有真 token-delta：只有“块流”（完成块当普通消息发）与“预览流”（临时预览消息的 send+edit/append）两层；快速 delta 在预览回调与 worker 快照前按 75ms 合并，边界与最终结算会 flush 待发文本**：原文 `OpenClaw has two independent streaming layers, and there is no true token-delta streaming to channel messages.` 与 `Rapid provider deltas are coalesced before channel preview callbacks and worker preview snapshots, with a 75 ms cadence.` 判据：**“看起来像打字机”不等于“逐 token 发消息”**——渠道侧是块/预览，别按 token 级延迟做验收。
- **★块断点二选一：`text_end` 一有块就发、每个 text_end flush；`message_end` 等整条消息完再 flush，但缓冲超过 `maxChars` 仍会切多块**：原文 `message_end: wait until the assistant message finishes, then flush buffered output. Still uses the chunker if the buffered text exceeds maxChars, so it can emit multiple chunks at the end.` 判据：**“等整条”不是“一定只发一条”**——上限仍然生效，大回复在末尾也会被切成多块。
- **★`chunkMode: "newline"` 按空行（段落边界）切，不是每个换行都切；超限后才回退按长度切**：原文 `streaming.chunkMode: "newline" splits on blank lines (paragraph boundaries), not every newline, before falling back to length chunking once the text exceeds the limit.` 判据：**按行切会切碎列表项与代码块**——段落边界优先，长度只是兜底。
- **★只让“未定的尾”等：最终答案块在尾部工具语法或 Markdown 归属仍歧义时等待；识别出的工具调用隐藏，字面示例与未完成文本在 text end 释放；普通正文与 fenced 示例继续流**：原文 `Final-answer blocks wait while trailing tool syntax or Markdown ownership is still ambiguous. Recognized calls are hidden; literal examples and unfinished text are released when the text ends.` 与 `Only that pending tail waits: ordinary prose and fenced examples keep streaming.` 判据：**不要为了防半截工具调用而冻结整段输出**——只冻结可能被语法改写的那一截尾部。
- **★没有声明 text phase 的 provider（普通 Chat Completions、原生 Ollama）：可见文本边到边流，后续工具调用或 reasoning 续写不会把前面的文本追溯改判为 commentary；最终回复在 turn 末从“最后一次工具调用之后的助手文本”里选，但已展示在 live surface/预览里的文本不会被撤回**：原文 `A later tool call or reasoning continuation does not reclassify earlier text as commentary.` 与 `channels with block streaming off select their final text reply at turn end from the assistant text after the last tool call ... This selection does not retract text already shown in a live surface or channel preview.` 判据：**“最终回复”是事后选择，不是对已发内容的重写权**——已展示的不能靠“我改判了”收回。
- **★成功结算的工具批若有意结束 turn，未分相的旁白仍算回复；不要用“缺答案”错误替代它，也不要再要一次模型响应；等子代理是另一回事，早先的工具旁白留在 transcript，但 Signal 这类不展示 commentary 的渠道不会把它当最终回复发**：原文 `If a successfully settled tool batch intentionally ends the turn, any unphased narration remains the reply. OpenClaw does not replace that narration with a missing-answer error or require another model response.` 判据：**“没有最终答案块”不等于“回答失败”**——旁白就是回复；只有等待子代理才需要另一条明确的等待/最终答案。
- **★空白或不可见格式字符组成的回复要保持空，即使该字符跨 provider 块被切开**：原文 `Answers containing only whitespace or invisible formatting characters stay empty, including when a character is split across provider chunks.` 判据：**空回复判定要在拼接后做**——按块判会把跨块拼出的不可见字符漏成“有内容”。
- **与既有条目的边界**：仓库已有进度播报、流式工具参数、压缩窗口等条；本条新增的是**两层流与 75ms 合并、text_end/message_end 断点、newline 按空行、只冻结未定尾、无 text phase 不改判、最终回复不撤回已展示、结算工具批旁白即回复、跨块空白判空**，重叠约 25%，独有增量 >70%。
- **提升层**：模型（文本阶段语义）/ 工具（块流与预览流参数）/ 工作流（断点选择与最终回复选择）/ 可复用 Skill（“只等未定尾；最终回复不是撤回权”）。

## r1200B-2 · 工具输出外置：大结果只进本地索引，模型按需取片段（来源：GitHub `mksglu/context-mode` README 50,105B，2026-12-09 实拉；逐串命中 `OUTPUT_CAP` 16,384 B / `REPLACE_TRIGGER_BYTES` 4,096 B / `STATE_BUDGET` 2,048 B / Porter+trigram / `RRF_K` 60 / `ctx_resume`）
- **三闸**：PreToolUse 拦整文件 Read >16,384B 与单文件倾倒，带行范围 Read 放行；PostToolUse 对 >4,096B 输出整体入索引，只回最佳块 + `ctx_search` 指针；压缩状态块 ≤2,048B，每条长行变 `ctx_resume(seq)` 指针。
- **索引**：≤4,096B 分块、Markdown 不跨标题；SQLite FTS5 Porter 词干表 + trigram 表；各表 BM25 后 RRF 融合（K=60），snippet ≤800B，空结果前做索引词拼写纠正。
- Code Mode 脚本在沙箱跑，只把 stdout（≤16,384B）返回，超时 600s 杀进程组。
- 判据：**截断≠外置**；外置要保留全量索引、稳定指针与可检索。提升层：工具/工作流。

## r1201A-3 · 先跑零模型信号，再谈付费调用；每一段都能停（来源：GitHub `ethanplusai/sellbird` README 17,720B，2026-12-09 r1201A 实拉；逐串命中 `three HTTP requests each, no model call` / `Every paid search shows its cost before it runs` / `stop at any step`）

- **先免费后付费**：公司官网信号按每家 3 次 HTTP 请求取，不调用模型；只有“查联系方式/决策人”这类必须推理的步骤才进付费检索。
- **付费前显式报成本**：每一次付费检索运行前把本次预计花费显示出来，让调用方先决定是否继续，而不是跑完再报账。
- **流水线可分段停**：任意一步都能停并导出 CSV（已抓的留下、未跑的不补），便于先验证前段信号质量再投入后段成本。
- **提升层**：工作流（成本前置）/ 可复用 Skill（分段可停的采集脚本）。

## r1201C-2 · 工具目录分级披露：预算按上下文百分比给，超载服务器单独降级（来源：Hermes Agent 官方 Tool Search 文档 227,845B，2026-12-09 r1201C 实拉；逐串命中 `listing_max_tokens` / `threshold_pct` 5 / `Tier` 0-2 / `Degradation is per server` / `available_sources` / `each entry gets its own scope check`）

- **预算公式**：目录清单可用额度 = `min(threshold_pct% × 上下文长度, listing_max_tokens)`（默认 5% / 4,000 tokens）；预算随模型窗口缩放，不是固定字数。
- **三档披露**：0 档无延迟工具→全部直载；1 档桥接 + 全部延迟工具的“名称+短描述”清单（超预算退化为仅名称）；2 档只留“桥接 + 每服务器一行（名称+工具数）”，具体工具靠检索发现。
- **按服务器降级**：一个超大服务器（3,300 个工具、名字就 32K tokens）折叠成摘要行时，小服务器仍保留逐工具清单。
- **空检索给可达域**：每个无命中 query 附带 `available_sources`，避免词面没命中被误判成“没有该能力”。
- **调用仍走真身检查**：批量里本地工具逐条拆开，每条各自过 scope/schema/hook/审批；模型用真名调延迟工具时先改写成桥接调用，不能绕过检查。
- **提升层**：工具（目录披露）/ 工作流（按档降级）/ 可复用 Skill（工具预算配置单）。

## r1203A-2 · 把反复要回答的问题预编译成“心智模型页”：读它是一次数据库读，不再检索不再调模型（来源：GitHub `hindsightai/hindsight` README 26,042B，2026-12-10 r1203A 实拉；逐串命中 `A mental model is a standing answer to a question about a bank` / `rewrites it in the background` / `Reading one is a database read — no retrieval, no LLM call` / `boot with a page of settled knowledge`）

- 对每次会话都要重新查一遍的稳定问题（用户偏好、项目架构、约定），先定义成一个 **standing question**，把答案写成可读页并后台随新证据重写。
- 读取该页是 **DB read**：不走向量检索、不调 LLM；agent 启动直接拿“已定知识”，避免每轮重新发现。
- 页面可投影成普通 Markdown 存放，便于审阅与版本化；后台重写要有触发条件，不能每轮全量重算。
- → 判据：**“每次都搜一遍”与“先读已定结论”**是两种成本结构；高频稳定问题应预编译，长尾问题才走检索。
- **提升层**：工具（预编译页）/ 工作流（启动读页→例外才检索）/ 可复用 Skill（standing question 模板）。

## r1203B-3 · 观察树先给“可 ls/grep 的目录”，再决定要不要问：按实体分组、无 LLM、路径确定（来源：GitHub `hindsightai/hindsight`·`hindsight-docs/docs/developer/observations.mdx` 27,314B，2026-12-10 r1203B 实拉；逐串命中 `Observation Tree` / `one file per topic` / `an agent can \`ls\` and \`grep\` it` / `grouped by the entities the observations mention, with no LLM call` / `the same bank always gives the same paths` / `Open Knowledge Format`）

- 把观察导出成**文件夹式 Markdown 树**：一个主题一个文件，每个文件夹一个 `index.md` 说明里面有什么。
- 分组按观察提到的**实体**，**不调 LLM**；同一记忆库每次重建给出**相同路径**，可稳定引用与 diff。
- agent 可以先 `ls` / `grep` 看“这个库知道什么”，再决定要不要发起检索或提问；人也能直接浏览审计。
- 输出遵循 **Open Knowledge Format（OKF）**，外部工具可直接读；这是“先看目录再取内容”的渐进披露，不是把全库塞进上下文。
- → 判据：**“有没有相关知识”与“相关知识是什么”是两个问题**——先给目录回答前者，成本远低于先跑一次语义检索。
- **提升层**：工具（可浏览知识树）/ 工作流（ls/grep 预检→按需检索）/ 可复用 Skill（OKF 目录约定）。

## r1208C · 抓取缓存要按“输出整形参数”分键：调大上限后不得复用旧的截断结果（来源：OpenClaw 发布说明 `https://docs.openclaw.ai/releases/2026.12.6`，2026-12-10 r1208C 逐字复拉；逐串命中 `web_fetch` / `no longer reuses a result cut short by a lower size limit` / `after you raise maxResponseBytes`）

- **★缓存键必须包含“会改变输出形状”的参数，不能只含 URL**：`maxResponseBytes` 决定抓下来的正文是否被截断；把上限调大后，若缓存仍按 URL 命中，就会把上次的短结果原样复用，看起来“参数没生效”。→ 判据：**凡是输出长度/格式/页数会变的上限，都要进缓存键**——URL 相同不等于结果相同，截断与否是结果的一部分。
- **★“截断结果”要标记为不完整，不能被当作完整内容继续消费**：缓存里存的是 cut short 的结果时，后续摘要/引用都要知道它不完整；调大上限应触发重取，而不是在旧短文本上继续加工。→ 判据：**先问“这份缓存是不是被截过”，再决定能不能复用**；不完整结果进入上下文，会把“没抓到”误报成“原文就这些”。
- **与既有 maxChars/maxCharsCap/maxResponseBytes 三层钳制分工**：那三层管“一次能取多少”；本条管“取过之后能不能复用”——上限是输入参数，缓存键是复用条件，两者必须同时正确。→ **提升层**：工具（缓存键设计）/ 工作流（重取判定）/ 可复用 Skill（抓取缓存验收单）。

## r1209C · 外部记忆召回默认整段注入，溢出才走“首尾预览+文件指针”，但中段相关性最高的部分会看不见（来源：Hermes Agent 官方 Memory 文档 `https://hermes-agent.nousresearch.com/docs/user-guide/features/memory`，2026-12-10 r1209C 实拉 366,504B；逐串命中 `External memory providers return their full prefetched context by default, up to a safety ceiling of 10× hooks.output_spill.max_chars` / `at least 100,000 characters` / `memory.prefetch_spill_enabled: true` / `replacing oversized recall with a head/tail preview and a file path` / `the relevance-ranked middle is no longer immediately visible to the model` / `Prefer your provider's own recall budget when available` / `Settings are captured at provider registration`）

- **★召回结果默认整段给，只有超过安全上限才溢出**：外部记忆 provider 默认返回完整预取上下文，上限是 `10× hooks.output_spill.max_chars`（至少 100,000 字符）；超过才落盘。→ 判据：**先让 provider 自己裁，再让宿主兜底**——宿主的上限是防爆闸，不是首选裁剪器。
- **★溢出用“首尾预览+文件路径”会丢掉中段，而中段常是相关性最高的部分**：`prefetch_spill_enabled: true` 把超长召回换成 head/tail preview + file path；省了回放上下文，但 `the relevance-ranked middle is no longer immediately visible to the model`。→ 判据：**按相关性排序的召回，截中间等于截掉答案**；要用溢出，先确认列表不是按分数排的，或让模型能按指针回读。
- **★优先用 provider 自己的召回预算**：原文 `Prefer your provider's own recall budget when available`；并且这些设置 `captured at provider registration`，改完要重启 provider 才生效。→ 判据：**预算该在召回侧裁，不该在展示侧砍**；在入口按相关性取 top-k，比在出口按位置砍头尾更不容易丢关键证据。
- **与 §r1208C 抓取缓存分键分工**：那条管“抓回来的网页能不能复用”；本条管**已召回的 memory 上下文怎么进窗口、溢出时砍哪一段**。→ **提升层**：工作流（召回预算与溢出策略）/ 工具（spill 阈值与指针）/ 可复用 Skill（召回溢出检查单）。

## r1222A-1 · Agentic FinOps：按「成功任务」计价，不按 token 账单决定去留（来源：Dify《Beyond the Token Bill: Tracking Real AI Agent Costs and Value》`https://dify.ai/blog/beyond-the-token-bill-tracking-real-ai-agent-costs-and-value`，2026-12-10 r1222A 实拉；逐串命中 `Cost per successful task = Total cost of all attempts ÷ Number of successful tasks` / `including failed runs, retries, and required human review` / `Retry and failure cost rate` / `Quality-adjusted cost` / `verified business outcomes` / `same task cohort, time period, and cost scope`）

- **★先定任务 cohort 与成功标准，再算钱**：同一任务范围、同一时间窗、同一成本口径；分母只数「达到事先约定业务标准」的任务（如已核准的财务分录、已解决的工单），不数技术跑完。还没把基础设施与人工成本并进来时，只能叫 **estimated model cost per successful task**，不能对外说全成本。→ 判据：**口径不一致的“降本”只是把成本挪到别的科目**。
- **★成本分子要覆盖六类投入，不能只算 prompt/completion token**：模型调用（含路由、多步推理、fallback、LLM 评审）、知识与检索（解析/索引/向量存储/查询/Agentic RAG 多轮）、工具与付费 API、基础设施与运行时、重试与失败（超时、废弃 run、恢复路径）、评估与人工复核（审批、升级、员工返工）。→ 判据：**换低价模型若引发重试或人工改写，单任务总成本反而更高**。
- **★六个指标各自绑定一个决策**：cost per run（平均消耗是否漂移）/ cost per successful task（产出是否经济）/ cost per business outcome（是否推动业务结果）/ cost per human intervention（还剩多少人工负担）/ retry and failure cost rate（可靠性是否在偷偷烧钱）/ quality-adjusted cost（同等质量下哪种配置更值）。→ 判据：**只报一个总账单，无法决定 scale / optimize / restrict / retire**。
- **★三层证据分开，不从活动量推 ROI**：系统活动（runs/messages/tokens/tool calls/latency）→ 任务结果（检索准确、工具成功、输出可用、守住政策）→ 业务结果（周转更快、处理量更高、单次服务成本更低）。三层要能用业务标识（ticket ID / transaction ID）串起来。→ 判据：**高活跃可能是反复失败**；活动量不是价值。
- **★按证据做四种组合动作**：稳定产出且单位成本可持续→scale；被重试/慢工具/超长上下文/过配模型拖累→optimize；标准任务经济但边缘案例不可靠→restrict scope；重复能力或维护费不划算→consolidate/retire。→ 判据：**每条结论都要能回到“哪个 workflow、哪个 owner、哪个版本、哪类请求”**。
- **与既有 token 压缩条目的分工**：既有条目管“怎么少花 token、怎么压缩输出”；本条管**花出去的钱怎么归因、按什么单位衡量、用哪个指标做去留决策**，重叠约 25%，独有增量 >75%。→ **提升层**：工作流（成本归因与组合治理）/ 可复用 Skill（成功任务成本表与六指标检查单）。触发词：cost per successful task、Agentic FinOps、cost per run、cost per business outcome、cost per human intervention、retry and failure cost rate、quality-adjusted cost、task cohort、verified business outcome。

## r1225A-2 · 同一模型换 harness，单任务 token 成本可差近三倍：质量对齐时必须连“每任务成本”一起报（来源：GitHub `MiniMax-AI/minimax-code`·`README.md` 2026-12-10 r1225A 本轮实拉；逐串命中 `running the same M4 checkpoint across eight mainstream coding harnesses on 230 tasks` / `while top-tier scores converge, per-task token cost varies nearly threefold` / `matching Claude Code's frontier quality using 57% fewer tokens` / `no harness scoring higher on fewer tokens` / `Pareto frontier`）

- **★harness 不是“薄包装”，它决定同一模型的成本**：同一 checkpoint、8 个主流 harness、230 个任务，顶尖分数会收敛，但每任务 token 成本相差近 3 倍。→ 判据：**只按模型选型、不按 harness 选型，等于把成本交给运气**；换 harness 要重测成本，不能沿用旧账。
- **★成本指标必须是“每任务”，不是“每百万 token 单价”**：单价相同，任务需要的轮数、重读量、工具回传量不同，最终账单差数倍。→ 判据：**报价单上的单价不能跨 harness 比较**；要在同一任务集上记 `tokens / accepted task`。
- **★质量与成本要画在同一条 Pareto 前沿上**：原文用“质量不低、token 更少”定义前沿，并给出 57% fewer tokens 的对照；只有质量不劣时，省 token 才算优势。→ 判据：**先过质量门，再谈省**；拿“更便宜”换“返工率上升”，不是前沿，是降级。
- **与既有性能对比条目分工**：已有条目管生产配置对齐、端到端占比、limiter、单主数字；本条补**harness 作为成本变量、每任务 token 指标、质量-成本 Pareto 前沿**，重叠约 40%，独有增量 >60%。→ **提升层**：工具（成本采集）/ 工作流（harness 选型）/ 可复用 Skill（每任务成本表）。触发词：same checkpoint、eight harnesses、per-task token cost、nearly threefold、Pareto frontier、57% fewer tokens、accepted task。

## r1225B-2 · 同一搜索能力按“调用位置”分两种计费：模型内触发只算回传 token，独立 API 按次收费（来源：deepseek-plugin.org/news《DeepSeek News, Official Dispatches & Fact-Check Watch》2026-12-10 本轮实拉；逐串命中 `server-side web search inside model calls becomes free` / `Effective 2026-11-18 12:00 UTC+8, server-side search and fetch triggered inside model calls incur $0 tool fee — only returned context tokens are billed` / `Standalone Search / Fetch APIs stay $0.75 per 1,000 successful requests` / `deepseek_web_search` / `deepseek_read_url`）

- **★先问“这次搜索是谁触发的”，再问单价**：同一个搜索能力，由模型在调用内触发时工具费为 0、只按回传的上下文 token 计费；作为独立 `/v1/tools/search` 调用时按 `$0.75/1,000` 成功请求计费。→ 判据：**成本对比必须写清入口**；拿独立 API 单价去估“模型内搜索”的成本，会高估到无法决策。
- **★“免工具费”不等于“免费”**：模型内搜索仍把结果作为 context token 计费，回传多少直接进账单。→ 判据：**省的是调用费，不是 token 费**；优化重点仍是“回传长度与相关性”，不是“多用搜索”。
- **★选型要按“任务形态”分流**：需要模型自己决定何时搜、边想边查 → 走模型内工具调用，成本随回传内容；需要固定批量、可缓存、独立重试的检索 → 走独立 API，成本按成功请求数，便于预算与限流。→ 判据：**同一能力两条计费曲线，按调用模式选，不按能力名选**。
- **与既有 token 经济学分工**：既有条目管输入/输出/缓存的价格比与压缩优先级；本条补**工具费与回传 token 费分离、按触发位置分账、两种入口的任务分流**，重叠约 25%，独有增量 >75%。→ **提升层**：工具（计费入口与预算）/ 工作流（搜索模式选型）/ 可复用 Skill（成本对比表）。触发词：server-side search、inside model calls、$0 tool fee、returned context tokens、standalone Search API、per 1,000 successful requests、billing boundary。

## r1230A-4 · 单任务总成本按六面算：换便宜模型可能是假省，重试与人工返工照样进账（来源：Dify《Beyond the Token Bill: Tracking Real AI Agent Costs and Value》2026-11-12，`https://dify.ai/blog/beyond-the-token-bill-tracking-real-ai-agent-costs-and-value` 2,673 词，2026-12-11 r1230A 实拉；逐串命中 `cost per successful task` / `Retries and failures` / `Evaluation and human review` / `total cost per completed task actually goes up` / `Application and workflow` / `Environment and change history`）

- **★只算 prompt/completion token 会漏掉大部分足迹**：一次任务可能跨多个模型、查知识库、调付费 API、重试失败步骤、停下来等人审批。完整成本六面：**模型**（路由、多步推理、回退、LLM 评估调用）/ **知识与检索**（解析、索引、向量存储、查询、Agentic RAG 多轮改写）/ **工具与 API**（付费搜索、CRM、支付、沙箱执行）/ **基础设施与运行时**（订阅、算力、数据库、日志保留、外部 tracing）/ **重试与失败**（重复调用、超时、放弃运行、错误恢复路径）/ **评估与人工复核**（质检、审批、升级、人工修不可用输出）。
- **★“更便宜”要在单任务总成本上验，不在单价表上判**：低价模型若引发重试、给 API 传坏参数、逼员工手改输出，**`total cost per completed task actually goes up`**。判据：**报“省了多少”之前先报单任务总成本与一次成功率**；只报月度账单是财务视角，不是运营视角。
- **★成本归因要能回答四问**：① 哪个应用/工作流产生了用量、共享 agent 被谁调用；② 哪个归属人与哪类任务（线索筛选、合规复核、订单分诊…）；③ 环境与变更历史——增长来自生产需求、沙箱测试，还是刚改了 prompt/版本；④ 依赖与执行状态——调了哪些模型与外部工具、是否按预期完成。
- **★同 token 量不等于同成本**：两个 token 消耗相同的 agent，运行成本可以差很多、业务结果更可能完全不同；**用“每完成一个任务的成本 + 可验证结果”作为续投判据**。
- **与既有条分工**：已有“质量与成本同画一条 Pareto 前沿”、缓存/工具费归因；本条补**六面全成本与单任务成本口径**，重叠约 35%，独有增量 >60%。
- **提升层**：工具（成本字段与单任务口径）/ 工作流（归因四问）/ 可复用 Skill（成本评审表）。触发词：cost per successful task、retries and failures、human review cost、cheaper model higher total、cost attribution four questions、environment and change history。

## r1233C-1 · 能把回合固化成脚本的判据：一次比较 + 双向证据 + 四连一致，改指令即作废（来源：OpenClaw 《Manage automations》`automation/cron-jobs/managing-jobs.md` 35,194 字，2026-12-11 r1233C 实拉；逐串命中 `Run this automation as a script?` / `entire alert decision is one comparison against one command's numeric output` / `At least two distinct alert readings must demonstrate that format` / `every recorded alert must match exactly` / `At least four more runs must agree after both outcomes have appeared` / `no compared run may lack its reading` / `Recording the outcome with automations (record_result) doesn't count as another tool call` / `A saved job timeout carries over unchanged if it is a whole number from 1 to 900 seconds` / `A parent-bound isolated agent turn gets no automatic offer`）

- **★可固化的形状只有一种：读一个数、比一个阈值、按固定模板说一句**：整个告警决策必须是"对一条命令的数值输出的一次比较"，比较方向、取用结果、返回回复都得被识别；出现例外分支、第二种决策或无法识别的措辞，就一直留在 agent 回合。
- **★模板证据要双向且可复现**：指令必须把**未换算的原始读数**按同一单位写进告警（如 `Alert if the salinity is above 3%.` 配 `Salinity: N%`，N 只在该处被声明为读数）；**至少两次不同的实际读数**演示同一模板，且**每一条记录的告警都与模板精确匹配**——只靠历史告警不能证明单位（温度读数可能是摄氏也可能是华氏）。
- **★一致性是计数出来的，不是感觉出来的**：**告警与安静两种结果都必须出现过**，之后**至少再有 4 次一致**，且**任何一次都不能缺读数**；每次运行记录的指令与工具版本必须同一，合格运行全部使用**同一个可重放的 `exec` 调用**且**只打印一个数字**（`record_result` 不算额外工具调用）；`command`/`workdir`/`env`/`timeoutSeconds` 原样保留，展示标题与 yield 间隔不影响判定。
- **★不给提议的五种情形**：condition trigger、`cron.triggers.enabled: false`、宿主执行被关、scratch 为空就跳过（脚本会照跑）、**绑定父会话的隔离回合**（headless 继承不到父的 workspace/cwd/沙箱/访问寿命）。
- **★固化不是"降级"而是"换载体"**：切换只把 agent 回合换成重复同一 `exec` 的脚本载荷，告警原文保留、调度与投递不变；**保存的超时必须是 1–900 的整数秒**才带过去，`0`/小数/更长都不提议，无超时则用脚本默认 300 秒；**编辑指令或工具即重置比较**，提议只对产生它的那个版本有效。
- → 判据：**"每次都这么判"和"判得一模一样"是两件事**——前者靠提示词，后者只能靠计数证据；**提升层**：工作流（把确定性判定下沉为脚本载荷）/ 工具（提议版本绑定与超时继承）/ 可复用 Skill（"触发词：scriptOffer、one comparison、two distinct readings、four more runs、1-900 integer timeout"）。

## r1237A-1 · 用量归因行给的是“覆盖多少用量”，不是“能省多少”；空闲期还有七个后台源在烧 token
- **原文事实**（Claude Code《Manage costs effectively》`https://code.claude.com/docs/en/costs.md`，2026-12-11 r1237A 本轮实拉 6,305 词；逐串命中 `Each row starts with a share of your recent usage, at least 10%` / `How to read the share: it tells you how much of your usage the row applies to, not how much the change saves` / `One request can count toward several rows, so the shares can add up to more than 100%` / `25% Trim ~/code/api/CLAUDE.md · 49k tokens per request` / `Stopped and re-created loops: Claude Code keys a row by the task's prompt, so a loop you stop and re-create stays one row` / `a one-line question in a session that has been open all day still draws usage for the whole conversation`）
- **判据**：① 优化排序用“该行为占近期用量的份额”排，不用“预计省多少”排——份额相加可超 100%，说明它是覆盖度而非预算，拿它当“省下 X%”会系统性高估收益。② 份额<10% 的行为官方不给建议行，说明**优先修大户、别修碎项**。③ 停在建的 loop 仍按原 prompt 归同一行，说明“改 prompt 内容”才真正消行，“换入口/换名字”只是换个壳继续烧。
- **空闲期七个后台源**（原文章节 `Why usage climbs in a long session` 逐条）：`Long context`（每请求全量重发，包括每个工具结果批次）/ `Cache misses`（间隔超过 cache lifetime 后首次消息全量重算）/ `Scheduled tasks`（空闲也触发，每次发全量上下文）/ `Background command check-ins`（后台命令无输出时仍逐次 check-in）/ `Cross-session messages`（可设 `crossSessionInbound: hold` 收件不投递）/ `Goal check-ins`（默认空闲最多 3 次，可 `CLAUDE_CODE_GOAL_CHECKIN_MINUTES=0` 关闭）/ `subagents 与 workflows` 与 `teammates`（各自独立请求、常驻即计费）。另 `Background token usage` 一节：会话回顾、空闲压缩、提示建议都是空闲消耗源，提示建议可关。
- **落地用法**：核算长期定时批的成本时，先扣“定时任务在空闲时段发的全量上下文”这一项再谈压缩收益；把无人值守的 loop 改成“无变化即静默退出”，而不是每轮照发。

## r1237B-1 · 缓存命中要按“两列清单”管：9 个动作破前缀、8 个动作不破；切模型/切 effort 都是重新计费
- **原文事实**（Claude Code《How Claude Code uses prompt caching》`https://code.claude.com/docs/en/prompt-caching.md`，2026-12-11 r1237B 本轮实拉 5,850 词；逐串命中 `Actions that invalidate the cache` / `Switching models` / `Changing effort level` / `Turning on fast mode` / `Connecting or removing an MCP server` / `Enabling or disabling a plugin` / `Denying an entire tool` / `Compacting the conversation` / `Accumulating many images` / `Upgrading Claude Code` / `Actions that keep the cache` / `Editing CLAUDE.md mid-session` / `Invoking skills and commands` / `Rewinding the conversation` / `opusplan … each plan-mode toggle is a model switch and starts a fresh cache`）
- **破缓存的 9 类**：换模型、改 effort、开/关 fast mode、增删 MCP server（工具定义进系统提示层）、启停插件（含 MCP 的插件）、按工具名整体 deny、压缩对话、图片累积到上限被批量剔除、升级版本。
- **不破缓存的 8 类**（可放心在中途做）：编辑仓库源文件、编辑根 CLAUDE.md（读入内存，改动要 `/clear` 或 `/compact` 才生效）、切权限模式（`opusplan` 除外）、切输出风格、调用 skill/命令（指令作为 user message 追加）、`/recap`、`/rewind`、spawn 子代理。
- **判据**：① 会话开头一次定好模型与 effort，中途别换；一次“看起来免费”的切换会换来一次全量重算。② 想丢掉走错的路，用 `/rewind` 回到已缓存的前缀，比 `/compact` 更省（压缩要另发一次读全历史的请求，冷缓存下最贵）。③ 判断某个操作贵不贵，先问“它改的是前缀里的哪一层”——只动对话尾部的一律便宜，动系统提示/工具定义的一律贵。

## r1238A-1 · 工具定义按需装载的四个旋钮：auto:N 阈值、每次只进 5 个、压缩即失忆、名字要能被搜到

- **原文事实**（Claude Code《Scale to many tools with tool search》`https://code.claude.com/docs/en/agent-sdk/tool-search.md` 1,528 词，2026-12-11 r1238A 实拉；逐串命中 `50 tools can use 10-20K tokens` / `Tool selection accuracy degrades with more than 30-50 tools loaded at once` / `Up to five of the most relevant tools are loaded into context by default` / `After that compaction, the agent searches for those tools again when it next needs them` / `Tool search adds one extra round-trip each time Claude searches for tools` / `With fewer than ~10 tools whose definitions fit comfortably in the context window, loading everything upfront is typically faster` / `until the definitions it can defer reach 10% of the model's context window` / `auto:5 activates when those definitions reach 5% of the context window` / `The SDK loads core built-in tools such as Bash, Read, and Edit upfront and doesn't count them toward the threshold` / `Maximum tools: 10,000 tools in your catalog` / `Names like search_slack_messages surface for a wider range of requests than query_slack`）
- **判据**：① 工具定义是**独立于对话的压力源**：50 个工具就吃 10–20K token，且超过 30–50 个后“选哪个工具”本身开始失准——所以工具多不是能力多，是两项成本同时上升。② **开启阈值按占比算而非按个数**：`auto` 在可延迟定义达到上下文 10% 时自动打开，`auto:N` 可调（5% 更早）。核心工具（Bash/Read/Edit）不计入阈值，别把它们算进预算。③ **每次只装 5 个**是最相关的上限，装进来的会一直可用，直到**消息压缩**把“发现它们的那段对话”压掉——压缩后工具缓存也失效，需要重新搜，这会额外多一次往返。④ 少于 ~10 个工具时预装更快：小工具面别硬上检索。⑤ **可检索性靠命名与描述**：`search_slack_messages` 比 `query_slack` 命中面更宽，描述里写“按关键词、频道、日期范围搜索”比“查询 Slack”更容易被搜到；工具目录上限 10,000，`alwaysLoad` 只留给高频小 server。


## r1240A-1 · 前缀缓存只认“前缀”：失效面与保缓存面必须分开记（来源：Claude Code《How Claude Code uses prompt caching》 https://code.claude.com/docs/en/prompt-caching ，2026-12-11 r1240A 实拉 6,743 词；逐串命中 `no per-file or per-segment caching` / `Denying an entire tool` / `Rewinding truncates back to a prefix that is already cached` / `ephemeral_1h_input_tokens`）

- **★缓存是“整段前缀精确匹配”，没有按文件或按段缓存**：每回合重发系统提示（核心指令+工具定义）、项目上下文（CLAUDE.md/auto memory/无 paths 的 rules）、全部历史；改动落在前缀任何位置，其后的全部重算。⇒ 判据：**别问“这个文件改了要不要重算”，要问“这次改动在第几层”**——只动会话层（追加消息/工具结果）不失效；动系统提示层（工具定义集合变了）整段归零。
- **★失效清单（按代价排序）**：换模型（每模型独立缓存，`opusplan` 进出计划模式=换模型）、改 effort、开/关 fast（两种速度各自缓存，首开把整段按 cache write 计费）、MCP server 连/断（tool search 延迟加载时不失效）、插件增删（skills/commands/agents/hooks 只追加不失效，带 MCP 的按 MCP 规则）、**整工具 deny**（裸名/`Bash(*)`/`mcp__*` 这类工具名位 glob；`Bash(rm *)` 这种带参数的 deny 不失效）、compact、图片/PDF 累积（按批淘汰最老，每批一次慢回合）、升级。
- **★保缓存清单**：改仓库文件、会话中改 CLAUDE.md（启动时读入内存）、切权限模式（除 opusplan）、换输出风格、调用 skill/command、`/recap`、`/rewind`、派子代理（父前缀不受影响）。
- **★TTL 是“按桶”而不是“按会话”**：主对话——订阅计划内 1h，计划外用额度/API key/云厂商 5m；子代理/工作流/teammate/压缩/会话标题——5m。控制项 `promptCacheTtl` / `subagentPromptCacheTtl`（或对应 env），取值只认 `5m`/`1h`；优先级 `FORCE_PROMPT_CACHING_5M` > 桶 env > 桶 setting > 子代理 `experimental.cacheTtl` > `ENABLE_PROMPT_CACHING_1H` > 默认。
- **★compact 与 rewind 的成本模型相反**：`/compact` 另发一条摘要请求（复用同一系统提示+历史+摘要指令），热缓存时只花“生成摘要”的钱，冷缓存（久未用后 resume 旧会话）最贵；`/rewind` 截回“已经在缓存里的前缀”，不新建前缀，通常比 compact 便宜。⇒ 判据：**要丢弃整条路径用 rewind，要保留结论压缩上下文用 compact，且放在任务自然断点**。
- **★验收看两个计数，不看感觉**：`claude -p "hello" --output-format json` 读 `usage.cache_creation.ephemeral_5m_input_tokens` / `ephemeral_1h_input_tokens`；`/usage` 的 `Prompt cache (main)` 行给命中率/未命中数/当前是否 warm，并点名最近一次 miss 的可能原因（如 `tool definitions changed`）；read:create 比持续偏低就是前缀在抖。
- 缓存范围：同机同目录才共享；并行同目录会话可互读；顺序会话还需启动时 git 快照一致；fork 继承父前缀，subagent 不继承（首请求不读父缓存）。
- 提升层：工具（成本预算）/ 工作流（会话编排）。触发词：前缀缓存、cache_creation、ephemeral_1h、rewind vs compact、整工具 deny、TTL 桶、tool definitions changed。

## r1245A-2 · 命令感知过滤与模型相关节省率（来源：`https://github.com/JayPokale/Chisle` README 14,018 B，2026-12-11 实拉）

- 过滤五动作：去 ANSI、折叠重复行、省略中段落盘可回查、保留失败用例+错误行、按命令选模板。实测比值：npm test 19,374→445（−98%）；失败 npm test 16,107→309（−98%）；git status 485→92（−81%）；git log -n 15 6,561→3,784（−42%）；37 条命令平均读到 28%。
- 三模型对照（13 prompts × 3 runs，billed output tokens 占无规则集基线）：Opus 5.5 51%、Sonnet 5.5 61%、Haiku 4.5 上 ponytail 115%（隐藏思考吃掉收益）；accuracy 156/156。
- 计分口径：billed output tokens 为分子；同模型同 prompt 无规则集为分母；规则集自身缓存成本不计；原始 transcript 全入库含失败场次。
- `chisle tools` 列出“付费但从不调用”的 tool schema；先统计真实调用再下线或延迟暴露。

### r1247C-1 · 工具输出外置要按“字节阈值 + 固定拦截序 + 检索回流”三层落地，参数级阈值可照抄（来源：GitHub `mksglu/context-mode`·`README.md`（ELv2，36,294★，2026-12-11 r1247C 一手实拉 49,621 字符；同日 GitHub Trending 第 1，469 stars today）；逐串命中 `checks the call in a fixed order: the user's deny list, WebFetch, curl and wget, inline HTTP and build commands, then a full-file Read over OUTPUT_CAP (16,384 B) and one-file shell dumps such as cat or tail` / `A Read with a line range runs as usual` / `its reply names the exact ctx_* call to use` / `Output over REPLACE_TRIGGER_BYTES (4,096 B) goes into the index whole, and the agent gets the best-matching chunks and one ctx_search line for the rest` / `chunks of at most MAX_CHUNK_BYTES (4,096 B)` / `A Markdown chunk stays inside one heading section, and a code block that fits stays whole` / `a Porter-stemmed table for words and a trigram table for paths, names and parts of words` / `ranks each table with BM25 and joins the two lists with Reciprocal Rank Fusion ... RRF_K = 60` / `it tries a spelling fix from the indexed words` / `SNIPPET_MAX_BYTES (800 B)` / `STATE_BUDGET (2,048 B)` / `ctx_resume(seq) pointer` / `median reply is 99.4% smaller` / `The data is 1,039,898 B; the agent gets 254 B`）

- **★拦截不是“看到大就拦”，而是一张有序表 + 行范围豁免**：先用户 deny list，再 WebFetch，再 curl/wget，再内联 HTTP 与构建命令，最后才是整文件 Read 超过 `OUTPUT_CAP`(16,384 B) 与单文件 shell dump（cat/tail）。**带行范围的 Read 明确放行**（精确读本来就便宜），别把“分页读大文件”也赶进沙箱，否则只是把成本换了个地方。
- **★拦截回复必须点名“替代调用的完整参数”**：不是提示“建议用沙箱”，而是直接给出 `ctx_execute` 及 `{"language":"shell","code":"<命令>","intent":"<你要什么>"}`；WebFetch 则点名先 `ctx_index` 再 `ctx_search`。模型少一次猜接口，就少一轮往返。


### r1249A-3 · 记忆系统的小判断应下沉到“类型化决策模型”，别让大模型解析自由文本（来源：GitHub `hindsightai/hindsight`·`README.md`（MIT，70,487★，2026-12-11 r1249A 一手实拉 25,843 字符；同日 Trending 第 6）；逐串命中 `A decision model answers those directly, with a typed answer instead of text to parse` / `so Hindsight sends far fewer of them to your LLM` / `is this fact new, which of these memories matter for the question, could this change a page` / `hs-decide-1-flash` / `0.8B` / `hs-rerank-1` / `114M` / `hs-embed-1` / `384-dimensional vectors` / `disposition traits (skepticism, literalism, empathy)`）

- **★把“记忆维护中的三问”单独建模**：是否新事实、哪些记忆与问题相关、这条是否会改动某个页面——这三类判断高频、答案空间小，适合返回**枚举/结构体**而不是一段解释文本；让主模型只做“用判断结果”，不再逐条读写解释。
- **★类型化答案的直接收益是调用次数与解析成本双降**：原文明确“发送给 LLM 的次数大幅减少”；对个人 Agent 的可迁移做法是：任何“是/否/哪一个”的内部判断，优先定义成固定字段的输出契约（布尔、ID 列表、枚举），而不是让模型写一句自然语言再正则提取。

## r1252C-3 · 长上下文是独立配额档：1M 窗口要"够格的凭证"，失败只出现在长会话，处置靠降窗与 fallback（来源：docs.openclaw.ai `gateway/troubleshooting/skills-and-model-providers.md` 8,248 字符，2026-12-12 r1252C 本轮实拉；逐串命中 `HTTP 429: rate_limit_error: Extra usage is required for long context requests` / `native 1M context window` / `legacy params.context1m: true` / `Requests fail only on long sessions/model runs that need the 1M context path` / `Configure fallback models so runs continue when Anthropic long-context requests are rejected`）

- **★长上下文不是一个"更大的窗口"，是一个单独的计费/准入档**：报错原文是 `Extra usage is required for long context requests`，返回 429 而不是"窗口超限"。→ 判据：**把它当容量问题去压缩历史，是修错方向**；它是资格问题，压得再短也不会通过 1M 路径。
- **★区分"原生 1M 模型"与"配置里残留的 context1m 开关"**：前者是模型本身能力，后者是老配置里遗留的 `params.context1m: true`，会继续把请求推上长上下文路径。→ 判据：**换到标准窗口模型后仍报 429，先查配置残留**，不要先怀疑账号。
- **★失败形态是"只在长会话/长 run 上失败"，短请求正常**：这是识别该问题最快的特征。→ 判据：**同一账号短任务全绿、长任务全红，且报的是 extra usage，就锁定这一档**；不要按"整体网络/限流"处理。
- **★处置是三步有顺序的：降窗 → 清残留 → 配 fallback**：先换标准窗口模型或删掉 legacy `context1m`，再为长上下文请求配 fallback 模型让 run 能继续。→ 判据：**只降窗不配 fallback，长任务会从"报错"变成"静默失败或半途中断"**；fallback 是让长任务有退路，不是掩盖错误。
- 与既有 token 成本条的分工：既有条算六类成本分子；本条补**长上下文这一独立档位的准入与失败形态**，重叠约 30%，独有增量 >65%。
- 提升层：工具（模型/凭证档位与 fallback 配置）/ 工作流（长任务失败定位顺序）。触发词：long context 429、extra usage、1M context、context1m、只长会话失败、降窗、fallback models。

## r1258A-3 · 长会话重启经济学：读 transcript usage 量每条重读成本（实测 640k→62k）；协调会话阈值 150k、人类直聊 250k；状态卡 ≤60 行六段并查密；一次重启一张卡不叠摘要。提升层：工具/工作流/可复用 Skill。触发词：重启阈值、60 行状态卡、不叠摘要。

## r1259B-1 · 出站投影与存储历史分层：省略标记顶替超长参数、非空占位保回合形状

- 见 `SKILL.md` 同名小节；要点：出站投影与存储历史分层：省略标记顶替超长参数、非空占位保回合形状。

## r1259B-2 · 前缀稳定的三条守则与缓存掉线的证据化归因

- 见 `SKILL.md` 同名小节；要点：前缀稳定的三条守则与缓存掉线的证据化归因。

## r1260C-3 · 常驻上下文三层归属与冲突裁决
偏好=每任务都适用、技能=部分任务需要、prompt=只用这次；只对单工作流成立的必须留 prompt；偏好冲突时听当次请求并说明搁置项；同作用域全量生效无优先级；助手每条消息重读、MCP 需先调 get_user_preferences。

## r1267A-3 · 常驻索引冻结在会话首条保留消息之前
- 见 `SKILL.md` 同名小节；要点：索引只选会话首条保留消息之前记录的条目、跨回合字节一致、仅新会话或压缩后刷新、会话内新存条目下一轮才出现；读失败省略不阻塞；授权变更下一轮生效；≤4,000 字符且有余量时继续列未归档 claim。

## r1267C-3 · 预算按 UTF-16 码元计
- 偏移按 UTF-16 code units（maxChars 256–65,536）；切片保代理对、可提前一码元收尾、切在代理对内部的偏移拒绝；提前收尾的空隙不回填；时间线/claim 卡/证据摘录同规。（来源同页 offsets 小节）

## r1268A-1 · 失败批不自动重试
- 模型批失败不自动重试（避免重复花费），只由显式动作触发；失败原因保持可见直到重试成功或离开；三连失败只做采集层退避 10 tick；状态显示 Pausing/Resuming 而非宣称完成。（来源 OpenClaw《Logbook plugin》）

## r1268A-2 · 采样先去零信息样本
- 连续相同帧标 idle 并从分析批排除；拍到不出卡片时先查"画面是否变过"再查模型。（来源同上）

## r1274B-1 · 多步流水线塞进一个脚本、脚本经 RPC 调工具：上下文只为最终结果付费（来源：GitHub `NousResearch/hermes-agent`·`README.md`，SHA `0bb5282dcf5b0daa162a5d843782eb39e5da0499`，2026-12-12 r1274B 经 GitHub contents API 实拉）

- 原文 `collapsing multi-step pipelines into zero-context-cost turns`：多步工具往返变成一回合，只有脚本+最终结果进上下文（全库 `zero-context` 0）。
- 判据：中间结果无人读→整体下沉脚本；要人判→留对话。脚本内只用 RPC 调工具，不再插模型步骤。
- 脚本必须把每步退出码/错误摘要回传，否则零上下文变成零可见性。
- 提升层：工作流/工具/可复用 Skill。触发词：zero-context-cost、中间态无人读、RPC 折叠。

## r1276B-1 · 被动开销账单：装进去的每个技能都在每次会话开头收费（Core-10 ≈2,180 tokens，比全量 65 个省 75%）（来源：GitHub `garrytan/gstack`·`README.md`，SHA `12bdc2bb4fc865b0ee49cb368ed095fd77578d16`，2026-12-12 r1276B 经 GitHub contents API 实拉（旧版 SHA `e7aee22106da` 为 r1093B 已采））
- **先分清两种成本**：激活成本（技能被读进上下文才付）与**被动成本**（每次会话开始就付的 frontmatter）——后者与用不用无关，装了就收。
- **实测口径**：只装 Core-10 十个技能时，会话启动的被动 frontmatter ≈**2,180 tokens**（含升级技能 ≈2,251）；全部 65 个顶层技能时是它的 4 倍（**省 75%**）。这张账由 CI 守护（`docs/context-bill.md`），不是估的。
- **落地**：技能库/插件清单要有一行「被动账单」——`估算 = 技能数 × 单条 frontmatter tokens`；新增技能先问「它值不值每次会话都付这笔钱」；活动技能与常驻技能分开存放，别把全量打包进默认安装。
- **提升层**：工具（上下文账本）/ 工作流（默认安装集分级 Core / opt-in pack）。

## r1278C-3 · 「先查索引再读文件」的门禁要有预算：一次拒绝、定向后放行、索引过期即不拦（来源：GitHub `Graphify-Labs/graphify`·`README.md`，SHA `c4ff173c91421d2f38a4cbf859de3cc9a2c4991d`，2026-12-12 r1278C 经 GitHub contents API 实拉）
- **索引优先的门禁不能变成「永远拦」**：Read 与专用 Grep 每会话**共享一次**拒绝额度——被拦一次后，要么去查索引，要么走全文读取，不会反复弹同一句。判据：**门禁的目标是改变路径，不是阻断工作**。
- **「定向过就放行」有明确时效**：最近一次索引查询（默认 30 分钟内）算已定向，此后读文件不再被拦；判据：**只有「还没看过地图」才该拦**，看过之后还拦就是纯损耗。
- **索引过期时不拦**：图被标记 `needs_update` 时永不触发拒绝——拿旧索引强迫人绕路，比直接读文件更贵。

## r1282B-1 · 读文档站先取索引再取页：站点给 agent 留检索口（`.well-known/search`）与页内 `agent:` 机读块，正文可 `.md` 追尾（来源：Pipedream `https://pipedream.com/docs/llms.txt` 36,485 字符 + `https://pipedream.com/docs/ai-tooling.md` 4,452 字符；n8n Docs 首页首行；2026-12-13 r1282B 逐站实拉；逐串命中 `Use this search API to find relevant content across this site with keywords or natural-language queries, instead of crawling individual pages` / `endpoint: https://pipedream.com/docs/.well-known/search?q={query}` / `Similar to how a sitemap helps search engines, llms.txt provides a structured index of all the pages in the docs` / `llms-full.txt flattens the entire docs site into a single file` / `Markdown versions of documentation pages are available by appending .md to page URLs`）

- **★文档站的三件套，按成本从低到高用**：① `llms.txt` 结构索引（每行 `- [标题](url.md): 一句话`，Pipedream 36,485 字符覆盖全站）；② 站点检索端点 `/.well-known/search?q={query}`（GET 返回 Markdown）；③ `llms-full.txt`（全站扁平成一个文件，可一次灌）。→ 判据：**先索引再定向，只有要跨页综合才拉全文**；索引本身是"地图"，不是内容。
- **★把"该怎么读我"写进内容里**：Pipedream 每个文档页顶部有 frontmatter 机读块 `agent: instructions / endpoint / method / documentation`，明确写"用本站搜索 API，别逐页爬"。→ 判据：内容侧自述读法，agent 侧就不用猜入口；我们自己的技能库/知识库也该在入口文件里写同一句。
- **★正文单页可 `.md` 追尾**：n8n 首行即 `For the complete documentation index, see llms.txt. Markdown versions of documentation pages are available by appending .md to page URLs`；Pipedream 每页可 `Ctrl+C` 复制为 Markdown、也可从 AI 菜单直送。→ 判据：**抓页优先抓 `.md` 版**，去标签的 HTML 既贵又易丢结构。
- **落地顺序**：查索引 → 命中就取单页 `.md` → 站点有检索端点就改成检索 → 只有"要综合多页"才拉 `llms-full`；顺序反过来就是拿最贵的路径做最轻的事。
- **与既有条分工**：库里已有 llms.txt / llms-full 提法 1,815 处（含 r486 系、r8003 系），本条只补三点独有增量：**检索端点替代爬页、页内 `agent:` 机读块、`.md` 追尾**，重叠约 40%。
- **提升层**：工具（取文路径选择）/ 工作流（索引→检索→单页→全文四级）。触发词：llms.txt 索引、llms-full、`.well-known/search`、`agent:` 块、`.md` 追尾、别逐页爬。
## r1284B-3 · 每个技能每轮都在付上下文税：按"从未调用 × 单位成本"排序关停（来源：Claude Code 官方《Extend Claude with skills》`docs.claude.com/en/docs/claude-code/skills`，400,972 字符，2026-12-13 r1284B 本轮实拉；逐串命中 `Every skill in the skill listing adds to your context on every turn` / `what each of your skills costs and how often it gets used` / `start with the ones that have the highest context cost`；全库 `skill-doctor` 0 命中）

- **★装了就付费，用不用都付**：`Every skill in the skill listing adds to your context on every turn`。→ 判据：**技能库不是越多越好**；先算"每轮固定成本 = 所有技能名单+描述"，再谈能力覆盖。
- **★关停顺序：先看"从未调用"，再看"单位成本最高"**：官方报告同时给**每个技能的成本与调用次数**，并明确 `start with the ones that have the highest context cost`。→ 判据：**按 成本×0 使用 排序清退**；只按数量删会误删高频重技能。
- **★未用的插件与未触发的技能要分开报**：报告同时列"未调用技能"与"近期未用插件"。→ 判据：**技能闲置 ≠ 插件闲置**，两者清理动作不同（关技能 vs 卸插件）。
- **★成本可见才谈治理**：官方提供 `/doctor` 估总量与最大贡献者、`/skill-doctor` 逐项成本与次数。→ 判据：**没有每项成本的清单就没有清理依据**；自建库也要能一键列出"每技能字符数 × 近 N 次调用"。
- **与既有条分工**：本技能既有条管命令输出压缩、工具输出外置与节省率分层；本条补**技能清单本身的常驻成本与清退排序**，重叠约 20%，独有增量 >75%。→ **提升层**：工作流（技能库定期盘点与清退）／可复用 Skill（成本×使用次数台账）。触发词：every turn context cost、skill-doctor、highest context cost first、never invoked、unused plugins。
## r1285B-2 · 技能正文按「模型会不会错」裁剪：没有这条指令它会不会做错，答否则删（来源：agentskills.io `skill-creation/best-practices.md` 15,386 字符，2026-12-13 r1285B 实拉；逐串命中 `Would the agent get this wrong without this instruction?` / `If the answer is no, cut it` / `Skills scoped too narrowly force multiple skills to load` / `a skill that also covers database administration is probably trying to do too much`；全库 `会不会做错` 0 命中）

- **★逐条过裁剪问句**：`Would the agent get this wrong without this instruction?`，答"不会"就删；不确定就测；整件事模型本来就能做好，说明这个技能没价值。→ 判据：**技能不是知识库**，写给模型猜不到的那部分（项目约定、非显然坑、具体 API）。
- **★"解释常识"是纯成本**：PDF 是什么、HTTP 怎么跑、迁移做什么——模型都知道；写了只挤占上下文。→ 判据：**删掉定义式段落**，换成一句"用 pdfplumber，扫描件退 pytesseract"。
- **★技能粒度像函数：要能独立交付一件连贯的事**：切太窄会让一次任务加载多个技能（开销 + 指令冲突），切太宽又难精确激活；查库 + 格式化算一个单元，再包数据库管理就过头。→ 判据：**一个技能一个动词性职责**，跨职责拆开或指向别的技能。
- **★从真实经验长出来，不从通用知识编**：做完一个真实任务后回捞"走通的步骤 / 你纠偏的地方 / 输入输出格式 / 你补的项目背景"；有现成 runbook、review 评论、修复 patch 时用它们合成，比"最佳实践文章"合成强。→ 判据：**没有一次真实执行就还没有技能**。
- **与既有条分工**：本技能既有条目管节省率分层与清单成本；本条管**正文内容取舍判据与粒度**，重叠约 25%，独有增量 >70%。→ **提升层**：工作流（技能瘦身）／可复用 Skill（裁剪四问）。触发词：cut test、would the agent get this wrong、coherent unit、real expertise、token 竞争。

## r1288B-1 · 批量生成的三档节流是参数化的，不是"一次发一批"（来源：Langflow《Batch Run》`docs.langflow.org/batch-run` 5,179 字符，2026-12-13 r1288B 实拉；逐串命中 `Rate-limit responses automatically reduce the batch size` / `batch_size` `Default=5` / `delay_between_batches` / `max_rate_limit_retries` `Default=3` / `If empty, all columns are formatted in TOML` / `model_response` / `A DataFrame with all original columns plus the model's response column`；全库 `Rate-limit responses automatically` 0）

- **★限流要能自动降批，而不是失败退出**：`Rate-limit responses automatically reduce the batch size`——撞到上游限流时这一批自动缩小继续跑。→ 判据：**批量作业的稳态是"自适应降速"**，把限流当致命错误会让整批停在半路，前面跑完的行也难对齐。
- **★三个旋钮要显式设，默认值不是最优**：`batch_size` 默认 **5**、`delay_between_batches` 默认 **0** 秒、`max_rate_limit_retries` 默认 **3**（每请求）。→ 判据：**不设批间延迟 + 不设重试次数 = 靠平台兜底**；免费/低档账户上应把 batch 降到 2–3、延迟 1–2 秒，把"限流重试"留给少数偶发。
- **★输入列名要给，否则整行按 TOML 拼**：`column_name` 为空时 `all columns are formatted in TOML`。→ 判据：**多列数据集不指定列，模型会收到一整段 TOML 而不是那句提示**——结果看似正常实则是格式问题，不是模型问题。
- **★输出是"原列 + 一列响应"，列名可配**：`output_column_name` 默认 `model_response`，产物 `batch_results` 是 `A DataFrame with all original columns plus the model's response column`。→ 判据：**批量结果必须保留原始列**（id/序号/标签），否则回写评测集时无法逐行对齐。
- **与 `r1288A-1` 分工**：那条管**单流程的轻评测机制（三列/串行/回写）**；本条管**批量跑的量控参数（批大小/批间延迟/限流重试/列契约）**，重叠 <25%。→ **提升层**：工具（批量组件参数）／工作流（批量节流配置单）。触发词：Batch Run、batch_size 5、delay_between_batches、max_rate_limit_retries 3、column_name 空走 TOML、model_response 列、batch_results。

## r1289A-2 · 入口闸门：在执行开始"之前"就拒掉请求（来源：docs.n8n.io `changelog/readme.md` §Webhook node: Only Run If（2.28，2026-06-23），85,388 字符，2026-12-13 r1289A 实拉；逐串命中 `rejects requests that don't match a condition before an execution starts` / `Filter out health checks, retries, or irrelevant events at the door` / `fewer no-op executions, less noise in your execution list, and saved execution quota`；全库 `Only run if` 0 / `before an execution starts` 0）

- **★过滤位置决定成本，差在"执行前"三个字**：`Only run if` 的语义是**在执行开始之前**拒掉不满足条件的请求，而不是让流跑起来再在 IF 节点里丢掉。→ 判据：**同一个判断写在哪一层，成本差一个数量级**——执行后过滤已经付了执行配额、执行记录和日志噪音，只有"没发生"的执行才真的便宜。
- **★入口闸要挡的是"不该来的三类"，不是"符合条件的"**：原文点名 health checks、retries、irrelevant events。→ 判据：**入口条件写成排除清单**（把探活、重放、无关事件挡在门外）；写成包含清单会随着上游新增事件类型悄悄放行，而排除清单默认拒绝。
- **★收益是三重的，不只是省钱**：执行数、执行列表信噪比、配额。→ 判据：**no-op 流的真实成本在排障信噪比**——几百条空跑记录会把真正失败的那条埋掉，事后找不到比多花配额更贵。
- **与既有"先判断后动作"分工**：既有条目讲的是**流内分支早退**（IF/Switch 分层）；本条讲**触发器层的准入**（请求还没变成一次执行），重叠 <20%。→ **提升层**：工作流（成本与信噪比）/ 工具（触发器参数）。触发词：Only run if、before an execution starts、health checks、no-op executions、入口排除清单、执行列表信噪比。

## r1290C-3 · 让 Agent 改配置：先取真实枚举值，再只补该改的节点（来源：docs.n8n.io `changelog/readme.md` §MCP server updates（n8n 2.21–2.29 汇总），88,820 字符，2026-12-13 r1290C 重拉；逐串命中 `placeholder IDs` / `only the nodes that need to change` / `credential that wasn't valid for a node`；全库 `placeholder IDs` 0 / `only the nodes that need to change` 0 / `more reliable credential assignment` 0）

- **★动态字段必须取活值，不能拿占位 ID 凑**：`Dynamic fields like Slack channels or Google Sheets tabs now resolve to live values, so nodes are configured with valid selections instead of placeholder IDs`。→ 判据：**"看起来配好了"最贵**——占位 ID 能写进配置、能过校验，只在运行时才炸；写接口要能列真实候选。
- **★更新要打局部补丁，不要整篇重写**：`Workflow updates now change only the nodes that need to change instead of rewriting the whole thing`。→ 判据：**整篇重写会顺手改掉没让改的字段**（格式、顺序、默认值），diff 里淹掉真正的改动；改一处就只提交一处。
- **★凭据分配要校验"对该节点有效"**：修的是 `the server could assign a credential that wasn't valid for a node`。→ 判据：**引用有效性要在写入时校验**（类型、作用域、目标资源），别等到执行时才 401。
- **★可读也要可回滚**：同一批更新支持读工作流设置、浏览版本历史并恢复旧版。→ 判据：**给 Agent 写权限的同时必须给读历史和回滚**，否则一次误改就只能人工重建。
- **★候选多时要"列出来再选"**：`list the credentials on your instance and pick the right one when several could apply, for example among five Gmail credentials`。→ 判据：**同名多份时猜一个是最坏策略**——先列候选（带 ID/归属/时间），再选。
- **与既有条分工**：`wb-max-token-saver` 既有条管**输出精简与增量回传**、`wb-execute-discipline` 管**执行前检查**；本条管**Agent 写接口的三条硬约束：活值枚举、局部补丁、引用有效性校验**，重叠约 25%、独有增量 >70%。→ **提升层**：工具（写接口设计）／工作流（Agent 改配置的读写回滚闭环）。触发词：dynamic fields live values、placeholder IDs、only the nodes that need to change、credential validity、list then choose、version history restore。

## r1301C-2 · 可重启会话边界：把“能接着干”落成五项持久化，重启先读、不靠对话记忆续命（来源：GitHub `addyosmani/agent-skills`·`skills/context-engineering/SKILL.md`，SHA `7c8084e595107679326e5beed531f2cd3a1a8b84`，2026-12-13 r1301C 实拉；全库 `可重启` 16 / `静默困惑` 0 / `上下文洪水` 0）

- **★边界文件只装五样**：①目标与验收 ②已定决策及理由 ③已完成/进行中/被否 ④未决问题 ⑤工件与文件路径。→ 判据：**换一个空会话只读这份文件，能否接着干**；答否则缺项。
- **★重启第一步是读边界，不是回忆**：新会话先读文件再开口；旧对话里的批准**不算**新动作的授权。→ 判据：**授权按动作重新取**，跨会话继承的只有约束与结论。
- **★困惑要显式化，不许静默猜**（confusion management 三档）：缺需求→停下来问；指令冲突→把冲突摆出来让用户选；超出范围→停手说明。→ 判据：**猜着往前做是最贵的错误**——错得越远，回滚越贵。
- **★先砍再护后压**（cut-first / protect / compress-before-drop）：先删无关材料，再标不可丢的（验收、路径、否定结论），最后才压缩表述；顺序颠倒会先丢证据。→ 判据：**压缩前必须有“不可丢清单”**。
- **★上下文洪水有硬阈值**：单任务注入超 ~5,000 行就拆，目标压到 ~2,000 行以内。→ 判据：**按行数先拦，再谈摘要质量**。
- **与 `wb-context-compressor` 分工**：那条管压缩算法与阈值触发；本条管**跨会话重启的持久化契约**，重叠约 30%、独有增量 >60%。→ **提升层**：工作流（重启交接）／工具（文件即状态）。触发词：restartable session、session boundary、confusion management、context flooding、cut first。

## r1302C-1 · 模型可见即入日志：改消息内容只能注册“纯投影”，不得就地改写（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/architecture.md`，SHA `adf116278886784c4fd629f4c4852b73976bd4c7`，2026-12-13 r1302C 实拉；逐串命中 `Model-visible means logged` / `Every model request must be reconstructable from the log` / `pure message projections`；全库 `重建请求` 0、`纯投影` 0）

- **★日志是模型的唯一事实源**：模型看到的每一轮都必须能从会话日志重建（`deriveMessages()` 从日志投影出历史），否则重放、重试、分叉、审计都会看到不同的历史。→ 判据：**改上下文先问“这一步进不进日志”**。
- **★新增“模型可见输入”必须新增事件类型**：不要靠运行时临时拼；拼出来的东西在重放里就没了。→ 判据：**能重放才算持久**。
- **★插件不许就地改消息**：要改已有内容，只能注册**纯消息投影**（同一份日志 + 同一套定义 → 同一结果）；离线读者要显式带上同一套定义。→ 判据：**同一输入两次投影必须一致**，否则日志不再是事实源。
- **与 `mi-memory`“回忆先摘”分工**：那条管记忆回收；本条管**上下文写入的可重建性**，重叠约 25%、独有增量 >70%。→ **提升层**：工作流（会话日志契约）／工具（投影接口）。触发词：model-visible means logged、deriveMessages、pure projection、reconstructable。

## r1308A-3 · 上下文余量按任务敏感度分级：大重构/多文件不许吃进最后 20%，单点编辑可高占用（来源：GitHub `affaan-m/ECC`·`AGENTS.md` 与 `docs/token-optimization.md`，SHA `77775009ddfee07b2068da82bb77e5b136a6616d` / `b6e00520e146ffe7ee9c14c6a9f54a15a30f8833`；逐串命中 `Avoid last 20% of context window for large refactoring and multi-file features` / `Lower-sensitivity tasks (single edits, docs, simple fixes) tolerate higher utilization` / `When NOT to compact: Mid-implementation of related changes / While debugging an active issue / During multi-file refactoring`）
- **★按敏感度定余量，不一刀切**：大重构、多文件改、长链推理——进入最后 20% 之前先把阶段成果落盘/压缩；单点编辑、文档、简单修复——允许用到更高占用。
- **★压缩时机的反向清单**：正在做一处相关的连续性改动、正在排查一个活 bug、正在多文件重构中途——这三种时候别压（压掉线索，回头重查更贵）。
- **判据**：**“快满了再压”是错的**：高敏任务吃到 80% 才动手，压缩本身就得在没余量的状态下做。
- **与既有条分工**：既有条管“先砍再护后压”与常驻成本清退；本条管**何时必须有富余、何时允许高占用**。重叠约 20%。→ **提升层**：工作流（上下文预算分级）／模型（少在缺余量时压缩）。

## r1309C-2 · 多评审性价比只对同成本基线算（来源：gstack README，SHA 12bdc2bb…，2026-12-14 实拉）
- panel 78.9% vs plain read 42.2%，成本 $1.60 vs $0.66（2.4×）；但预注册主对照=两次通读+第二模型（74.4%，$1.61）→ panel 既没赢也没省钱。
- 另一模型 +13.3 点但区间 −2.0～+28.7 跨零 ⇒ 只能写“可能有用”。
- 自测污染三条须同段交代：测试 bug 41/42 来自自家历史评审、模型判而非人判、样本 30 PR/90 次；默认配置一改旧数即过期。
- 判据：比最便宜基线强=伪胜利；要证明“同样的钱这么花更好”。触发词：同成本基线、区间跨零、home-field bias。

## r1317C-1 · 提示装配只刷新"运行时事实"一层：已接受的分节与工具定义不重跑（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/system-prompt.md`，SHA `403cdbcb9847fc9c121bc241f47a8d8f47372d41`，2026-12-14 r1317C 经 GitHub 工具实拉全文；逐串命中 `PromptContext is the cache-safe counterpart to PromptSection` / `agent-loop logs their complete current snapshot after retained model history only when it changed or compaction removed it` / `Sections, tools, and interpolation variables retain the accepted assembly; their providers and waterfall do not rerun` / `Current suppression removes optional contexts, and missing required registrations are restored in registry order` / `required: true keeps an operational contribution when optional runtime context is suppressed` / `interpolate: false preserves literal text`；全库 `PromptContext` 0 · `cache-safe` 0 · `refreshContext` 0 · `运行时事实层` 0；`前缀缓存` 19 处属既有 r1237B / r1240A / r1259B 的稳定前缀与失效面，本条补"每步只刷哪一层"）

- **★易变事实放"动态上下文"，别塞进系统提示**：`PromptContext` 是 `PromptSection` 的 cache-safe 对应物——每次装配按 order 拼接，但**只在"变了或被压缩移除"时才把完整快照写进历史**；系统提示分节则保持字节稳定。→ 判据：**把每步都变的事实写进系统提示 = 每步都付一次前缀重建**。
- **★刷新只刷运行时事实层**：`refreshContext` 只重取运行时上下文 provider 的当前文本；**分节、工具定义、插值变量一律保留上一次已接受的装配**，它们的 provider 与 waterfall 不再跑。→ 判据：**一步重装整份提示 = 把"稳定"换成"每次都新"**。
- **★可选上下文可整体压制，必需的要按注册顺序补回**：`suppressRuntimeContext()` 只压可选项（多个压制器各自可撤），`required: true` 的操作性上下文仍保留；缺失的必需注册按注册顺序恢复。→ 判据：**压制一开把操作必需项也干掉 = 省了 token 丢了能力**。
- **★字面文本要关插值**：`interpolate: false` 保原文（例如形如变量的目录名）；否则路径里的 `{{...}}` 会被误当变量替换。
- **分工**：r1259B-2 / r1240A-1 管"稳定前缀 vs 易变后缀、哪些动作破缓存"；本条管**每步装配时只允许刷新哪一层**，重叠约 50%，独有增量约 50%（分层刷新白名单 + 快照仅在变更时落历史）。→ **提升层**：工具（装配层白名单）／工作流（提示改动先问"这层要不要每步重算"）／可复用 Skill（三问：这事实每步都变吗、它进的是分节还是上下文、刷新会不会带全量重跑）。触发词：cache-safe counterpart、runtime context snapshot、providers do not rerun、required context、interpolate false。

## r1319B-1 · 溢出落盘是降级不是失败：保头保尾、存不下就退回内联、别把成功调用变成错误（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/spill.md`，SHA `5a6eb91c8dc3932ab56bd7afc4a4cc60b509180d`，2026-12-14 r1319B 经 GitHub 工具实拉全文；逐串命中 `replaces an over-maxInlineTokens text/image result with ordered head/tail content and a spill address` / `best-effort: a save failure keeps the original inline result rather than turning a successful call into an isError` / `The seam owns storage only: no retention policy, no tool-result replacement, no retrieval/search API`；全库 `落盘` 0 · `best-effort` 0 · `isError` 0 · `头尾` 0）

- **★超限替换成“有序头尾 + 地址”，不是砍中间了事**：超过 `maxInlineTokens` 的文本/图片结果换成按顺序保留的头段与尾段，同时附上落盘地址；正文中间被省掉但两头在场的推理链不断。→ 判据：**只留开头不带地址 = 上下文省了，信息永久丢了**。
- **★存不下就退回内联，绝不报错**：保存失败（权限、磁盘满、后端不可用）时**保留原内联结果**；把一次成功的工具调用改成 `isError`，是拿可用性换成本，亏本买卖。→ 判据：**为了省 token 让调用失败 = 优化变成了故障源**。
- **★存储只管存**：这一层不做保留策略、不做结果替换、不做检索 API；替换与否归消费方决策。→ 判据：**存储层顺手删旧件 = 别人还在引用的地址被清掉**。
- **★两套口径分开记**：预算按 token（`maxInlineTokens`），账按字节（落盘返回精确字节数）；别拿字节当预算、也别拿 token 当存储量。→ 判据：**口径混用 = 该落的没落、该留的被落**。
- **分工**：本技能既有节管节省率与装配刷新；`wb-tool-governance` r1319A-3 管就地裁剪；本条管**超限外置**，重叠约 20%。→ **提升层**：工具（落盘降级分支）／工作流（大输出先截后存）／可复用 Skill（三问：超没超、存不下退回了吗、地址带了吗）。触发词：spill policy、ordered head/tail、best-effort save、inline fallback、storage-only seam。

## r1319C-2 · 状态条投影不是定价：三个字段来自三个时刻，只作展示、不作门控或计费（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/token-meter.md`，SHA `1aa56a8d2412ee44f1c2cd30123ec0693d54bc7d`，2026-12-14 r1319C 经 GitHub 工具实拉全文；逐串命中 `deliberately NOT one atomic request observation: each is a last-wins record of a different moment` / `Switching models can therefore pair a fresh capacity with the previous route's pressure until the next request reports usage` / `the value is a user-facing reference, not a billing or gating input` / `Response output is excluded, so this does not grow as the current turn streams` / `compaction reports no usage of its own`；全库 `投影` 0 · `projectedTokens` 0 · `last-wins` 0 · `原子观测` 0 · `门控` 0）

- **★三个字段是三次采样，不是一次观测**：压力、预测、窗口各是不同时刻的 last-wins 记录；切模型时**新的容量会与旧路由的压力配在一起**，直到下一次请求上报用量。→ 判据：**拿它当计费依据或压缩阈值 = 用一个根本不存在的观测下判断**。
- **★压力值不含输出，流式期间不会涨**：`pressureTokens` 是上次报的 prompt 大小（未缓存输入 + 缓存读 + 缓存写），排除响应输出；一边生成一边看它不动是正常的。→ 判据：**流式中数字不动就判定“没在花钱” = 看错了字段**。
- **★压缩会让压力值失真，所以要看预测值**：压缩自身不产生 usage，单看 `pressureTokens` 压完不动；`projectedTokens` 只估“自那次采样以来面的增减”，所以遮蔽一段能立刻反映。→ 判据：**只看压力值 = 压缩生效了却以为没生效**。
- **★要定价就调真正的测量接口**：投影只做展示，请求定价走 `measure()`；两套数字不许混着汇报。→ 判据：**投影当预算、测量当实账 = 同一份报告两个口径**。
- **分工**：r1318C-3 是字段分解口径；本条管**展示值与定价值的边界**，重叠约 20%；与 B-1 溢出落盘分工：那边管超限处置，这边管“看到多少”的置信度。→ **提升层**：工具（展示取投影、决策取测量）／工作流（压完看预测值）／可复用 Skill（两问：这是采样还是观测、这是展示还是定价）。触发词：last-wins projection、not atomic、billing not gating、output excluded、compaction no usage。

## r1345B-1 · 保护缓存前缀的政策层：改提示状态的命令默认延后到下一会话，压缩是唯一许可的中途变更（来源：GitHub `NousResearch/hermes-agent`·`AGENTS.md`，SHA `39b574ffeaec19424d348a73d7ec6d9d9a4509e5`，2026-12-15 r1345B 经 GitHub MCP 实拉全文；逐串命中 `Per-conversation prompt caching is sacred` / `Mutating past context, swapping toolsets, reloading memories or rebuilding the system prompt mid-conversation breaks the cached prefix and multiplies the user's cost; the ONE exception is context compression` / `Slash commands that change system-prompt state defer to the next session, with an opt-in --now (/skills install --now)` / `Every model tool is sent on every API call, so the bar for a new core tool is high` / `A change to the stock system prompt or tools[] fails tests/ci/test_prompt_surface.py until scripts/ci/prompt_surface.py render is committed with it`）
- **★机制层之外还有政策层**：r1240A-1 已列"什么会打散前缀"，本条补"允许谁去打散"——默认不允许；压缩是**唯一被许可**的中途变更（它本来整段重建，用成本换空间），其余一律不动。
- **★把"延后"写进命令语义，而不是写进说明**：凡会改系统提示状态的命令（装技能、换工具集、重载记忆），默认**下个会话生效**；要立刻生效必须显式传 `--now`。判据：用户敲完命令发现"这轮没变"是设计，不是 bug；反过来"随手改即时生效"才是把成本偷偷转给用户。
- **★每个工具都在每次请求里收费 ⇒ 新核心工具门槛要高**：能用"命令 + 技能"或"由能力探测门控的工具"解决的，不进常驻工具面（接 footprint 阶梯 r1345B-2）。
- **★改常驻提示或工具清单就要交可 diff 的渲染快照并走审批**：没有快照的提示改动无法评审，只能事后在账单里发现。
- **★提升层**：工作流（会话级变更策略）+ 工具（命令默认值与快照门禁）。触发词：cache prefix sacred、defer to next session、--now、prompt_surface snapshot。

## r1354C-5 · 全文（下沉自 SKILL.md）

- **★压缩范围是按"来源面"声明的**：tokenjuice 这类 reducer 只压缩 OpenClaw 自己产出的 exec/bash 结果——覆盖嵌入式运行与 Codex app-server harness 下的动态工具；**原生 codex-rs 返回给模型的 shell 结果保持原样不改**（`Compaction scope` / `Native codex-rs shell results returned to the model stay unchanged`）。→ 判据：**同一个"shell 输出"在两条路径上的可压缩性不同**；接手别人的流程先确认结果是谁产出的。
- **★压缩插件挂在中间件契约上，不是改全局配置**：其接入点是 `agentToolResultMiddleware` 契约（`Contracts: agentToolResultMiddleware`）。→ 判据：**"在哪一层改"决定影响面**；中间件只作用于经过它的结果，比全局开关安全。
- **★推论（本技能落地口径）**：凡"要做结果压缩"，先列三行——来源面（谁产出）/ 契约点（在哪拦）/ 例外（哪些结果必须保留原文，如需要逐字引用的检索结果、需要复现的报错全文）。→ 判据：**例外先写，再开压缩**，否则复现链先被自己压断。
- **分工 + 提升层**：与 r1183C-2（soft-trim/hard-clear）、r1259B-1（出站投影省略标记）都不同——那两条管"怎么压"，本条管**压哪些来源面、以及例外白名单**（重叠约 30%）。**提升层：工具（中间件接入点）／工作流（例外清单先行）／可复用 Skill（压缩范围三行表）**。触发词：tokenjuice、agentToolResultMiddleware、compaction scope、codex-rs 原样保留、例外清单。
## r1417A-3 · 工具结果压缩的安全清单：只改结果不改执行，读内容保持原样，压不动就原样放行（来源：https://docs.openclaw.ai/tools/tokenjuice.md，5,119B，2026-12-18 r1417A 实拉；逐串命中 `Applies a safe-inventory policy: exact file-content reads stay raw, standalone repository-inventory commands can compact, and unsafe mixed command sequences stay raw` / `Keeps timeout and spilled-output results unchanged` / `Keeps the original result if Tokenjuice fails to compact it` / `It changes the returned `tool_result`, not the command itself` / `128 distinct selected working directories`；全库 `压缩失败原样` 0）
- **★压缩的作用面只有 tool_result**：不改写 shell 输入、不重跑命令、不改退出码——所以"压缩后行为变了"这类怀疑可以直接排除，压缩只影响模型看到什么。
- **★三档安全清单**：纯文件内容读取**保持原样**（precise 内容不能被摘要）；独立的仓库清单类命令**可压**；**混合/不安全**的命令序列一律原样。判据是"这条命令的输出会不会被当成事实来源"。
- **★四类豁免**：超时输出、溢出到磁盘的输出、超大输出、空白密集输出（含只用终端转义分隔的空白）都不动——因为这几类正是"重试指引"和"全文链接"的载体。
- **★失败即原样（fail-open）**：规则文件畸形等导致压不动时保留原始结果，绝不返回空或半截。
- **★缓存要有界**：规则缓存按"已用过的不同工作目录数"释放（原文取 128），避免旧 worktree 的规则集无限堆积；规则选择仍按命令的 cwd。
- **判据**：给"自动摘要工具输出"设边界时，先划这三刀——哪些必须逐字、哪些可摘要、哪些出错就原样；再补一条"压不动不许丢"。
- **提升层**：工具（结果压缩边界）／可复用 Skill（安全清单写法）。
- 触发词：tool_result 压缩、保持原样、fail-open、超时输出不动、规则缓存上限。


## r1428A-5 · 输出侧省下的 token 是「反事实」：只能报带区间的估计；要实测必须留 10% 不干预对照组（来源：GitHub `headroomlabs-ai/headroom`·README.md SHA `7cba3333` 37,427B，2026-12-18 r1428A 经 GitHub MCP 实拉；逐串命中 `Verbosity steering` / `Output savings are counterfactual` / `95% CI 27.7%` / `HEADROOM_OUTPUT_HOLDOUT=0.1` / `headroom learn --verbosity` / `HEADROOM_OUTPUT_SHAPER=1`）
- **★verbosity steering 追加在 system prompt 末尾**（"be terse, don't restate context"），这样 **prompt cache 仍命中**；默认关，`HEADROOM_OUTPUT_SHAPER=1` 开；覆盖 Anthropic `/v1/messages` 与 OpenAI 兼容 `/v1/chat/completions`、`/v1/responses`，统一 `output_shaper:*` 标签。→ 判据：要改输出长度，提示加**末尾**——加在开头＝打掉前缀缓存。
- **★输出侧省的是"反事实"**：看不到模型"本来会写什么"——只能报**估计＋置信区间**并标注：`Reduction: 31.7% (95% CI 27.7% … 35.7%) [estimated]`。
- **★要实测就留对照组**：`HEADROOM_OUTPUT_HOLDOUT=0.1` 留 10% 会话**不施 shaping** 作对照 → 面板那栏从 estimated 变 `measured`（带区间）。
- **★免配置的"简洁度"**：`headroom learn --verbosity` 读过往会话学用户耐心档位（先 dry run，`--apply` 才保存并应用到运行中的代理）；cache 模式（默认）**从不重读**学到的档位（中途改＝打爆缓存），`--apply` 用 `HEADROOM_VERBOSITY_LEVEL` 钉住。
- **★热同步的边界**：wrap 复用已运行的代理时，其环境在启动时已快照——之后再 export 不生效；wrap 经 loopback `POST /admin/runtime-env` 热同步当前设置（共享代理的覆盖是全局的，最后一次显式设置为准）。
- **与既有条分工**：本技能既有条管"输出侧怎么短"；本条补**输出侧收益的度量口径（反事实→估计＋CI→10% 对照）＋提示追加位置保缓存**，重叠约 20%。
- **提升层**：工作流（输出侧收益度量）／工具（verbosity 档位）／可复用 Skill（反事实指标的报告模板）。
- 触发词：反事实、counterfactual、output savings、HEADROOM_OUTPUT_SHAPER、OUTPUT_HOLDOUT、estimated vs measured、verbosity steering、HEADROOM_VERBOSITY_LEVEL、system prompt 末尾。

## r1429 · 技能描述池是"隐形预算"：全库共享 15,000 字符，超池即静默消失（来源：GitHub `shanraisshan/claude-code-best-practice` `best-practice/claude-skills.md` 11,655B，2026-12-18 实拉；逐串命中 `15,000`、`CHAR_BUDGET`、`excluded`）

- **★省 token 的第一刀要砍在"常驻区"，但常驻区有隐藏上限**：技能描述全部常驻上下文，因此官方给它一个**全库共用**的字符池（默认 15,000）。**超池的技能不是被截断，而是整条被排除**——它不在提示词里，也就永远不会被触发，且**不报错**。
- **★症状识别**：某技能"明明装了却不触发"→ 先看 `/context` 里有没有 `excluded` 类告警，再算全库描述总量；不要先去怀疑触发词写得不好。
- **★预载技能不占池**：被显式预载（全文注入）的技能不计入这个池 ⇒ **重要的少数技能值得预载，长尾技能挤池**；反过来，把一堆技能都设预载，等于把池的约束换成了更大的常驻成本。
- **★判据（可量化）**：**技能数翻倍＝每条描述可被看见的权重减半**。加技能前先算 `全库描述字符 ÷ 池上限`，超过 70% 就该合并或删，而不是继续加。
- **★可调但要谨慎**：`SLASH_COMMAND_TOOL_CHAR_BUDGET` 能抬高池，抬高的是**每轮都要付的入口成本**；抬高前先问"这些技能这一周真被触发过几次"。
- **判重**：`15,000`/`CHAR_BUDGET`/`描述池` 本技能 0 命中；与既有"输出侧要短""缓存前缀稳定"两族分工——本条讲**输入侧常驻预算的超额惩罚是静默的**。重叠 <20%。
- **提升层**：模型（上下文预算）/ 可复用 Skill（技能库容量治理）。触发词：描述池、15,000 字符、超池静默排除、excluded、预载不占池、技能数翻倍权重减半。

## r1437A-4 · 推理本身是成本项：常规执行交给"大致正确的符号模型"，LLM 只在偏离时介入，episode 结束后把结论固化成模型修订（来源：arXiv 2612.20708《Treating Reasoning as a Cost in Open-World Agentic Planning》，2026-12-13 提交，2026-12-19 r1437A 经 arXiv API 实拉摘要；逐串判重 `reasoning as a cost` 0 · `symbolic planner` 0 · `post-episode` 0 · `2612.20708` 0）

- **原文事实**：LLM 能灵活控制 Web/软件 agent，但每个决策点都调它就要付 token、延迟与随机推理三重成本。论文研究"何时该调推理、何时该保留其结果"。设定是存在一个**大致正确**的符号模型：符号规划器负责常规执行，LLM 只解释**偏离**模型预测的情况。比较三种策略——选择性在线重规划、episode 后模型修订、两者混合——外加一个**统计验证闸**，降低"瞬时或非平稳效应被固化成永久修订"的风险。
- **★结论**：在线推理在偏差揭示出即时可用替代时改善当前 episode；episode 后收敛能利用反复出现的潜在结构，把推理摊薄到重复任务上。已经知道的数值量，统计自适应往往就够，不必调 LLM。
- **★量级**：在多个设定下，选择性推理 + 持久模型修订把 LLM token 支出降**一个数量级或更多**，任务表现保持。
- **★判据**：每次要调模型前先问"这一步是常规还是偏离"——常规走确定性路径；偏离才调，且调完要把结论沉淀为"模型修订"（带统计闸），不要下一轮重新推理一遍。
- **判重**：`reasoning as a cost`/`symbolic planner`/`post-episode`/`2612.20708` 均 0 命中；与既有"前缀缓存/压缩"条不同层——那条管已发生的上下文，本条管**是否发起推理**。
- **提升层**：模型（推理调用的经济学）／工作流（推理摊销）／工具（符号规划器 + 统计闸）。

## §r1319B-1 · 溢出落盘是降级不是失败：保头保尾、存不下就退回内联、别把成功调用变成错误（下沉自 SKILL.md，2026-12-19 r1441 批；原因：行数上限腾位，新增 r1441B-2）

- **★超限替换成“有序头尾 + 地址”，不是砍中间了事**：超过 `maxInlineTokens` 的文本/图片结果换成按顺序保留的头段与尾段，同时附上落盘地址；正文中间被省掉但两头在场的推理链不断。→ 判据：**只留开头不带地址 = 上下文省了，信息永久丢了**。
- **★存不下就退回内联，绝不报错**：保存失败（权限、磁盘满、后端不可用）时**保留原内联结果**；把一次成功的工具调用改成 `isError`，是拿可用性换成本，亏本买卖。→ 判据：**为了省 token 让调用失败 = 优化变成了故障源**。
- **★存储只管存**：这一层不做保留策略、不做结果替换、不做检索 API；替换与否归消费方决策。→ 判据：**存储层顺手删旧件 = 别人还在引用的地址被清掉**。
- **★两套口径分开记**：预算按 token（`maxInlineTokens`），账按字节（落盘返回精确字节数）；别拿字节当预算、也别拿 token 当存储量。→ 判据：**口径混用 = 该落的没落、该留的被落**。
- **分工**：本技能既有节管节省率与装配刷新；`wb-tool-governance` r1319A-3 管就地裁剪；本条管**超限外置**，重叠约 20%。→ **提升层**：工具（落盘降级分支）／工作流（大输出先截后存）／可复用 Skill（三问：超没超、存不下退回了吗、地址带了吗）。触发词：spill policy、ordered head/tail、best-effort save、inline fallback、storage-only seam。

## §r1245A-2（下沉自 SKILL.md，2026-12-19 r1443C，原因：正文达 500 行预算）

- **★按命令类型定制过滤器，不搞通用压缩**：同一套规则对 `npm test` 与 `git log` 该保留的东西完全不同。官方过滤器的五个动作：去 ANSI 颜色码、折叠重复行、**省略中段但把全文落盘可回查**、**保留失败用例与其错误行**、按命令选模板。实测（原始字符 → 模型实际读到）：`npm test` 19,374 → 445（−98%）、失败的 `npm test` 16,107 → 309（−98%）、`git status` 485 → 92（−81%）、`git log -n 15` 6,561 → 3,784（−42%）；37 条真实命令合计只读到原始输出的 **28%**。→ 判据：**“失败原因”是唯一不能省的字段**——省掉通过行可以，省掉那一条 fail + error 等于把调试成本转嫁回下一轮。
- **★省略中段必须落盘，否则是截断不是压缩**：被省略的部分写进文件并给出指针，模型需要时再取。→ 判据：**能回查的省略才安全**；无法回查的省略会让模型在信息缺失时编造。
- **★节省率是模型相关的，弱模型上可能为负**：同一规则集、同一 13 prompts × 3 runs、以 billed output tokens 占“无规则集”基线的百分比计——Opus 5.5 上 **51%**、Sonnet 5.5 上 **61%**，但 Haiku 4.5 上同类规则集（ponytail）读到 **115%**，即比不加规则更贵，原因是规则触发的**隐藏思考**吃掉了省下的输出；accuracy 均以 156/156 为护栏。→ 判据：**别拿强模型上的节省率外推到弱模型**；换模型必须重测，且要看 billed tokens 而不是答案字数。
- **★计分口径要写死，否则数字不可比**：分子 = billed output tokens（不是可见答案 token、不是字符），分母 = 同一模型同 prompt 的无规则集基线，缓存命中不计入规则集自身成本，原始 transcript 全部入库（含失败场次）。→ 判据：**“省了 40%”必须能说清省的是哪个计数**。
- **★还有一笔账单：从不调用但每轮都付费的 tool schema**：`chisle tools` 直接列出“你付了 schema 费用却从没用过”的工具，据此下线或延迟暴露。→ 判据：**工具数量不是能力，是每轮固定成本**；先按真实调用统计再删，别按印象删。
- **与既有条分工**：已有条管 answer-first、大输出外置进本地索引、工具目录降可见度、每步重放历史的 O(n²) 账单；本条补**按命令类型的过滤器动作与四条实测比值**、**省略中段落盘可回查**、**弱模型上节省率为负的对照**、**billed tokens 计分口径**、**按调用统计审计 schema 成本**。重叠约 30%，独有增量 >65%。→ **提升层**：工具（命令感知过滤器与 schema 审计）/ 工作流（换模型必重测）/ 可复用 Skill（过滤五动作 + 计分口径）。触发词：Chisle、command-aware filter、npm test 19,374、隐藏思考、billed output tokens、chisle tools。

## §r1437A-4（下沉自 SKILL.md，2026-12-19 r1447C，原因：正文达 500 行预算）
- **★两种省法的分工**：**在线选择性重规划**（偏差揭示出即时可用的替代路径时）只救当前这一轮；**episode 后收敛成模型修订**才能利用反复出现的潜在结构，把推理成本摊销到后续同类任务。已知的数值量优先走统计自适应，不必调 LLM。
- **量级**：选择性推理 + 持久模型修订，在多个域把 LLM token 支出降**一个数量级或更多**且任务表现保持；修订要配**统计验证闸**，防止瞬时/非平稳效应被固化成永久规则。

## §r1354C-5（下沉自 SKILL.md，2026-12-19 r1447C，原因：正文达 500 行预算）
- 见 KB §r1354C-5：压缩范围按来源面、中间件契约点、例外白名单

## §r1441B-2（下沉自 SKILL.md，2026-12-19 r1447C，原因：正文达 500 行预算）
- **★压缩必须保留"推理缓存能复用的输入"**：把重复指令压掉、却打乱了稳定前缀，token 降了而计费不降甚至上升。
- **★按选项算总账，缓存/未缓存分开计价**：对每个"仍满足技能要求"的压缩方案，tokenize **完整请求**，分别算缓存 token 与未缓存 token，再叠加"重建文件的成本"与"处理输入的成本"。
- **★私有分支共享的指令提到公共前缀**：不同分支的请求因此能命中同一段缓存，而不是各自带一份。
- **★重压缩要过阈值**：技能演进时更新立即生效，但只在"预期节省 > 重压缩成本 + 重处理已缓存 token 的成本"时才整体重压。
- **判据**：报"省了多少 token"没有意义，要报"省了多少钱"；做技能/提示压缩时先画稳定前缀（系统提示＋工具定义＋不变段），把易变段放后面。**提升层**：工具（计费感知压缩器）／工作流（压缩后的计费回归）。

## r1454B-1 · 省 token 要三个旋钮一起搜：系统提示、工具调用预算、工具返回量，单点调优会漏掉大半空间（来源：arXiv 2612.02484《Search-Based Context Engineering for AI Agents: Optimizing Token Usage and Task Performance》，2026-11-25；2026-12-19 r1454B 实拉摘要；逐串判重 `NSGA` 0 · `多目标搜索` 仅见于 `_candidate_pool` 待落清单、技能正文 0）
- **★三个可调旋钮**：① 系统提示（写多细、写多长）②**工具调用预算**（最多调几次）③**工具返回内容的参数**（每次返回多少条、多少字）。三者共同决定 token，单改提示最多省一部分。
- **★当成多目标搜索问题**：用 NSGA-II，以**准确率 + token 用量**双目标同时优化三个旋钮，而不是手调一个再试另一个。
- **实测**：事实核查任务 **token 降 8%–27% 且准确率无显著损失**；问答任务最多 **降 23%**，多数配置同样不掉分。
- **判据**：① 降 token 前先列全旋钮，别只改提示词；② 调参要成组记录（提示版本 + 调用预算 + 返回量），只记提示等于没法复现；③ 验收看"准确率不变 + token 下降"两条同时成立，只报降幅不报质量是自欺。
- **提升层**：工作流（成本调优流程）/ 工具（工具返回量参数）。触发词：token 优化、三旋钮、双目标、工具返回量、调用预算。

## r1201A-3 · 先跑零模型信号，再谈付费调用；每一段都能停（来源：GitHub `ethanplusai/sellbird` README 17,720B，2026-12-09 r1201A 实拉；逐串命中 `three HTTP requests each, no model call` / `Every paid search shows its cost before it runs` / `stop at any step`）

- **零模型先行**：读公司官网提取购买信号走 **每家 3 次 HTTP 请求、0 次模型调用**；能靠确定性抓取拿到的信息，不先交给模型总结。
- **成本先显**：每一次付费检索在运行前显示价格；没有价签的付费调用不发起。
- **分段可停**：整条流水线可在任意一步停下（找到→读站→找人→验址→写发→回信），只要名单就 `export`，不必为了“跑完整”而多花后段成本。
- → 判据：**先问“这一步非模型不可吗”**——免费确定性信号能替代的，模型调用就是浪费；付费步骤必须先看到价，再决定是否继续。
- **提升层**：工作流（成本闸与分段停点）/ 工具（零模型抓取）/ 可复用 Skill（调用前成本检查单）。

## r1456A-1 · 缓存命中率 89.9% 仍可能烧掉大半输入预算：要看"写占比"，且前缀必须字节稳定（来源：arXiv 2612.25352《Frames: The Prompt Cache as a Third Category of Agent Context, Beside Memory and Skills》，单开发者生产工作区 206,753 次调用 / 14,022 会话（2026-07~11），2026-12-19 r1456A 实拉 abs；逐串判重 `2612.25352` 0 · `缓存写占比` 0 · `Frame` 仅见于无关缩写）
- **★命中率是假健康指标**：89.9% 的 prompt token 由缓存供给，看着很健康；但**缓存写只占 9.3% 的 token，却吃掉输入支出的 54–68%**。命中率面板会把"大部分预算花在重写前缀"的会话判成健康。
- **★所以成本口径要换**：不报"命中率"，报三件事——①**写占比**（write tokens / prompt tokens）②每次调用的**重写次数**③**缓存生命周期内的重置次数**。命中率高 + 写占比高 = 反复重建同一段前缀。
- **★前缀要"字节稳定 + 版本化"**（论文的 Frame）：一个具名前缀 = 固定字节序列 + 共享/生命周期策略 + 逐次成本与重置账本。任何在开头插入的时间戳、随机 id、动态工具清单都会让整段前缀失效，等于把整条上下文按写价重付一次。
- **★策略改动先"回放计价"再上线**：拿录制下来的真实流量重跑一遍改动前后的前缀，比价再决定；不要在线上试。
- **判据**：① 任何"我优化了缓存"的结论必须同时给写占比与重置次数，只给命中率视为未验证；② 改系统提示/技能加载顺序/工具清单后，视为缓存失效，按重开会话处理；③ 长会话里周期性的"重置"要记进成本账，别当成偶发。
- **提升层**：工具（前缀布局与账本）／工作流（改动前回放计价）。触发词：缓存命中率、写占比、前缀稳定、缓存重置、replay 计价。

## r1461C-1 · 复核不该每步都调：按"动作歧义"门控，ALFWorld 24.6%→78.4%，token 只与 ReAct 相当（来源：arXiv 2610.07335《Selective Critique for Cost-Aware LLM Agents in Long-Horizon Decision Making》，2026-10-05，三个长时程交互基准 + 多骨干；2026-12-19 r1461C 实拉 abs；逐串判重 `2610.07335` 0 · `gated critique` 0 · `选择性批评` 0）
- **★问题**：长时程里早期错误会级联；但**每步都调外部批评/复核**会让 token 与延迟暴涨，实际部署不了。要么不调（错下去），要么全调（贵死）。
- **★做法（SAG）**：把"要不要请批评者"当成**逐步决策**——用动作级歧义信号（**全局熵 + top-2 margin**）估计批评的**信息价值（VoI）**，只在预期收益大于成本时调用；再用在线自举让 actor **内化**批评过的行为，逐步减少依赖。
- **★数字**：ALFWorld 成功率 **24.6%→78.4%**，token 预算与 ReAct 相当，归一化 token 效率 **3.1×**；**7B actor + 3B critic ≈ 14B actor 无批评**的水平；三个基准、多骨干上同时优于"从不批评"与"每步都批评"。
- **★判据**：每步先看"有几个候选动作、前两名差多少"——差距大就直接做；**差距小或熵高才调复核**。别用固定频率（每 N 步）做门控，用歧义度。
- **提升层：工作流（成本感知门控）/ 工具（critic 调用策略）**。触发词：selective critique、复核门控、entropy、top-2 margin、token 效率。

## r1462B-3 · 前缀缓存会"坍塌"：200 会话突发把命中率打到 0 且不自愈，加会话上限 30/30 次防住、9/9 次救回（来源：arXiv 2611.08902《Inside the Trap: A Renewal Law for Prefix-Cache Collapse in LLM Agent Serving》，2026-11-06，2 引擎 × 2 GPU × 2 模型、10 档负载的注册配对实验 + 57 条卡死运行回溯；2026-12-19 r1462B 实拉 abs；逐串判重 `2611.08902` 0 · `前缀缓存坍塌` 0 · `prefix-cache collapse` 0）
- **★现象**：前缀缓存在**突发并发**下会掉进"陷阱"——之后每一轮都 miss，积压排不空，而同样的负载在突发前是服务得住的。不是慢慢变差，是**一步跨过阈值后不再自愈**。
- **★数字**：200 会话突发后，**30/30 次运行到结束都是 0 命中**；每一组匹配的无突发对照运行都正常；**加了会话上限的运行 30/30 全部防住**。已进入陷阱的 9 个案例里，会话上限在**同样负载下救回 9/9**，且放开后引擎保持正常。
- **★为什么难恢复**：全 miss 状态下积压增长速度是**超额负载的 0.6–0.8 倍**，而"被服务的轮次"偏年轻偏短——吞吐指标会**高估**恢复阈值，看吞吐以为还行，实际已经卡死。
- **★另一条出口更差**：拒绝新请求（shedding）能脱困但会丢会话；**限并发（session cap）不丢会话还能恢复复用**。
- **★落地判据**：并发不是越多越好——给并行会话/子代理设**硬上限**（按缓存容量与平均前缀长度估），把"突发"挡在门外；监控要看**缓存命中率**而不是只看吞吐，命中率归零就是进陷阱的信号。
**提升层：工作流（并发治理）/ 工具（会话上限）**。触发词：prefix cache、缓存坍塌、会话上限、并发突发、命中率。

## r1203A-2 · 把反复要回答的问题预编译成“心智模型页”：读它是一次数据库读，不再检索不再调模型（来源：GitHub `hindsightai/hindsight` README 26,042B，2026-12-10 r1203A 实拉；逐串命中 `A mental model is a standing answer to a question about a bank` / `rewrites it in the background` / `Reading one is a database read — no retrieval, no LLM call` / `boot with a page of settled knowledge`）

- 对每次会话都要重新查一遍的稳定问题（用户偏好、项目架构、约定），先定义成一个 **standing question**，把答案写成可读页并后台随新证据重写。
- 读取该页是 **DB read**：不走向量检索、不调 LLM；agent 启动直接拿“已定知识”，避免每轮重新发现。
- 页面可投影成普通 Markdown 存放，便于审阅与版本化；后台重写要有触发条件，不能每轮全量重算。
- → 判据：**“每次都搜一遍”与“先读已定结论”**是两种成本结构；高频稳定问题应预编译，长尾问题才走检索。
- **提升层**：工具（预编译页）/ 工作流（启动读页→例外才检索）/ 可复用 Skill（standing question 模板）。

## r1465C-4 · 缓存读占 94.8%：会话膨胀与任务膨胀分开算，任务边界处切上下文（来源：arXiv 2611.20873，2026-11 提交，2026-12-20 r1465C 实拉；双键判重 `260:1` 0 · `缓存读占比` 0 · `2611.20873` 0）

- **★实测口径（近 10 亿 token、42 个会话、752 个 episode 的真实编码 agent 日志）**：缓存读占 API 上报 token 的 **94.8%**，**未缓存输入仅 0.017%**；每生成 1 个输出 token，约读 **260** 个缓存 token。
- **★上下文增长的两个尺度要分开看**：**每会话**上下文涨 **5.3×**，而**单任务**只涨 **1.4×**——膨胀主要来自"一个会话里堆了很多任务"，不是单个任务自己越长越大。
- **★推论一（省钱的正确姿势）**：每完成一个任务就**开新上下文**（保留结论交接），可比长会话省约 **60%** 的上下文成本；"在同一会话里连续做十个任务"是把 5.3× 摊到自己头上。
- **★推论二（计量陷阱）**：**父会话日志只记子代理的最后一次内部调用**，委派出去的真实 token **被少算约 10 倍**（对能耗/成本估计影响约 5%）。看父会话账单估算多 agent 成本会系统性偏低。
- **★判据**：① 成本核算以**缓存读 token** 为主项，别只盯输入输出；② 任务边界处切上下文，比任何压缩技巧都便宜；③ 报多 agent 成本时必须按子代理**全部调用**累计，不能只读父日志。
- **判重**：与既有"缓存命中/压缩"条目重叠约 45%（都讲缓存），增量是 **94.8%/0.017%/260:1 的实测分布 + 会话 5.3× vs 任务 1.4× 的拆分 + 父日志少算子代理 10×**，故保留。**提升层**：工具（成本计量口径）／工作流（任务边界切会话）。**触发词**：缓存读占比、260:1、会话膨胀 5.3×、每任务开新上下文、子代理 token 少算、父会话日志。

## r1470B-3 · 省 token 的评测口径：匹配视野与降档
- **★"更短的推理"可能只是"更早停下"，不是"想得更省"**：2608.03401 在**匹配推理视野（matched reasoning horizons）**下对比同一问题——198 道 GPQA Diamond + 500 道 MMLU-Pro，结论是短轨迹往往只反映"停得早"。→ 判据：评估省 token 的手段，必须固定"允许想多久"再比，否则省下来的是正确率而不是冗余。
- **★数字**：数值化"限 N token"提示让 Qwen3-14B 推理轨迹**缩短 12–17%**，而在匹配 token 上限下准确率变化**小且方向混杂**；`简洁/尽早作答`指令在 **512 token** 处把 MMLU-Pro 准确率抬 **+3.8pp**（两次运行都未完成时仍 **+2.7pp**），但到 **2,048 token** 收益不确定；gpt-oss 的**低/中努力档完成答案**比"匹配视野的高努力档答案"高 **14.5–26.3pp**。→ 判据：卡时限时，**降档比催快更有效**；不卡时限时，让高努力跑完反而更准。
- **★"早停"不保证概率质量**：错误早答常把概率堆在被选选项上，所以早停并非普遍提升置信度；报告时应分开列——截止前正确完成率、被中断时的答案、未完成运行之间的差异、正确选项概率。→ 判据：给自己定"输出预算"时，把"没写完的答案"和"写完了但错"分开记，否则会把"被迫截断"误判成"效率提升"。
- **判重**：`2608.03401` 0 · `reasoning horizon` 0；与 `wb-max-token-saver` 既有"输出精简"重叠约 35%，独有增量是**匹配视野的评测口径 + 降档优于催快 + 四类分开报告**。**提升层**：模型使用策略（努力档位选择）／工作流（预算与报告口径）。**触发词**：差不多长再比、努力档、512 token、早停不等于省、概率堆叠。

## r1471B-1 · 三杠杆成本归因：schema 线性、内容压缩 N²、重取有界

- **★三个省 token 的杠杆，省的钱差一个数量级，别混着算**：论文把真实多轮编程会话的 token 账单拆成三个独立杠杆——**工具 schema 过滤 / 文件读取与工具输出的内容压缩 / 历史摘要**，在受控 A/B 下分别测。
- **★只有工具 schema 过滤是"明确且可复现的"正收益**：它每轮砍掉**固定一块**，典型一轮 **21K–57K token**，成本随轮数 **线性（N）**增长。→ 判据：**先做这个**，它不需要任何模型参与、不会损内容。
- **★内容压缩是"每轮 2%，但按 N² 累积"**：单轮只省缓存计价前缀的 **约 2%**，可压缩后的读取会留在历史里被后续每一轮重发，累计节省约 **3350×N² token**（实测），**约 6 轮后反超**固定 schema 节省，直到撞上上下文窗口上限。→ 判据：短会话（<6 轮）别指望内容压缩省钱，长会话才是它的战场。
- **★非破坏性网关的重取成本是"有界"而非"爆炸"**：允许 agent 按需把原始字节取回，每次重取只重发**刚被压掉的那一段**，成本**固定且有界**；但重度重取等于把攒下的节省**一段一段还回去**。→ 判据：把"重取次数"当指标看着，重取率高的场景压缩就是白干。
- **★别拿单次压缩基准当省钱证据**：该网关部署的 Paritok-4B 在 **25.7% 压缩率下保住 SWE-bench 86.5% 质量**，但这个数与多轮 agent 的**成本**正交——论文明确写"must not be cited as a cost-saving argument"。→ 判据：压缩质量分与省钱分是两笔账，汇报时分开列。
- **判重**：`2609.22114` 0 · `Paritok` 0（仅候选池提及未落地）。与既有"压缩策略/预算阈值"不同轴——本条给的是**三杠杆的成本归因与 N/N² 增长律**。**提升层**：工具（schema 过滤先行）／工作流（按会话长度选压缩杠杆）。

## r1472C-3 · 已知好答案走阈值快路径：命中即返回、零命中反查缺口、换底座全量重建（来源：Dify Annotation Reply）

- **来源**：Dify 官方文档《Annotation Reply》`docs.dify.ai/en/cloud/use-dify/monitor/annotation-reply`（2026-12-20 r1472C 实拉 200；逐串判重 `annotation reply` 0 · `标注回复` 仅 09-28 留痕一处提及、技能层 0）
- **★给"已知正确的问题"修一条快路径，而不是每次都重新生成**：开启后系统先在已有标注里做语义匹配，**命中且超过相似度阈值就直接返回人工校准过的答案**，没命中才走正常生成。原文称之为 "a fast path for known good answers"，同时保留对新问题的生成能力。
- **★阈值是"宁可少命中"的旋钮**：阈值越高要求匹配越接近；调优依据不是拍脑袋，而是**命中率与命中分数分布**——"哪些标注被命中、多频繁、分数多少"直接告诉你覆盖缺口在哪（一直没被命中的标注基本是白写）。
- **★换向量模型会全量重建索引**：匹配用的 embedding 模型一换，所有标注的向量要重算——这是"改一个参数触发全量重算"的典型，改动前先评估规模。
- **判据**（迁移到"重复问题不该重复推"的场景）：① 把**已核实过的答案**沉淀成可检索条目（问题 → 批准答案），命中即复用，不重新推理；② 复用必须有**相似度门槛**，门槛过低会把"差不多的问题"套上"确定的答案"，比重新生成更危险；③ 用命中率反查覆盖缺口：长期零命中的条目要么删、要么改问题表述；④ 换检索底座（模型/索引方式）要按"全量重建"排期，不能当小改。
- **与既有条分工**：本条管**答案级复用与阈值门**；`wb-context-compressor` 的"快路径"指上下文裁剪路径，不是答案复用，重叠 <20%。
- **提升层**：工作流（沉淀-命中-缺口复盘闭环）／可复用 Skill（批准答案集）。触发词：annotation reply、fast path、相似度阈值、命中率、重建索引。

## r1473C-1 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。

## r1474A-3 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。

## r1474C-2 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。

## r1475B-2 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。

## r1476A-3 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。

## r1477B-3 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。

## r1481B-1 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。

## r1490C-2 · 用量是"最近一次请求的快照"不是累计：替换不累加，缺计数是未知不是 0（来源：`1jehuang/jcode` `docs/HARNESS.md`，SHA `2933e0a5e464`，2026-12-20 r1490C 经 GitHub MCP 实拉；全库 `不是安全沙箱` 0、`cache_write_ttls` 0、`inline_html` 0）
- **★快照语义**：`token_usage` 是 latest **provider request** 的快照，`not a delta or a running turn total`；一轮多次调用要**替换**计数器而不是相加，流式期间提供方还可能改数。
- **★缺的不能当零**：`Missing counters are unknown, not zero`；`An absent price is not zero`；`{"status":"unpriced"}` 与 `{"status":"partial"}`（必填字段可能是 0 占位）都不许计价。
- **★缓存计价要按 TTL 拆**：`cache_write_ttls` 把 `cache_creation_input` 拆成 `five_minutes` / `one_hour`，拆出来的分项**不能再加进写总量**；OpenAI 把 cache reads 算在 `input` 里，Anthropic 分开报。
- **★总量只认完整覆盖**：history 里的 turn total 要求该指标在所有 assistant 轮次上完整且不溢出，否则只能报"未知"。
- **判据**：做用量/成本看板时先问"这是快照还是累计"，把 unknown / unpriced / partial 显式显示成未知，别在报表里悄悄变成 0。**提升层**：工具（计量口径）/ 工作流（成本核算）。

## r1491B-2 · 预算闸在"价格未知"时必须降级成时间闸并明说，不许假装有预算（来源：openhackai/OpenHack README（SHA 2f2f0a70，v2.1.1，2026-12-21 r1491B 经 GitHub MCP 实拉）；逐串命中 `The spend limit needs the model's price` / `for other models only the time limit applies`）

- **★双闸并列、先到先停**：每次任务同时设**时间上限**与**花费上限**，谁先到就停——只设一个等于没有上限。
- **★花费闸依赖价目表，缺价就必须降级**：官方逐字 `The spend limit needs the model's price`；未知价的模型**只受时间限制**，而且页面必须**明说**这一点。默认扫描 `$50` 封顶，价格已知时在此停。
- **★订阅制不是零成本，是未知成本**：走订阅登录的用量显示为 `unknown`，不能按 0 记；按 0 记会让"预算内"变成假结论。
- **判据**：没有单价就别报"花了多少钱"，只报"用了多少次调用/多长时间"；预算承诺必须绑定价目表版本与更新时间。与 r1276A-3 双层预算闸分工：那条管"闸设几层"，本条管"价格缺失时闸怎么退"。
- **提升层**：工具（预算闸设计）／工作流（成本口径）。触发词：spend limit、unknown price、时间闸、订阅成本。

## r1490C-2 · 用量是"最近一次请求的快照"不是累计：替换不累加，缺计数是未知不是 0（来源：`1jehuang/jcode` `docs/HARNESS.md`，SHA `2933e0a5e464`，2026-12-20 r1490C 经 GitHub MCP 实拉；全库 `不是安全沙箱` 0、`cache_write_ttls` 0、`inline_html` 0）
- **★快照语义**：`token_usage` 是 latest **provider request** 的快照，`not a delta or a running turn total`；一轮多次调用要**替换**计数器而不是相加，流式期间提供方还可能改数。
- **★缺的不能当零**：`Missing counters are unknown, not zero`；`An absent price is not zero`；`{"status":"unpriced"}` 与 `{"status":"partial"}`（必填字段可能是 0 占位）都不许计价。
- **★缓存计价要按 TTL 拆**：`cache_write_ttls` 把 `cache_creation_input` 拆成 `five_minutes` / `one_hour`，拆出来的分项**不能再加进写总量**；OpenAI 把 cache reads 算在 `input` 里，Anthropic 分开报。
- **★总量只认完整覆盖**：history 里的 turn total 要求该指标在所有 assistant 轮次上完整且不溢出，否则只能报"未知"。
- **判据**：做用量/成本看板时先问"这是快照还是累计"，把 unknown / unpriced / partial 显式显示成未知，别在报表里悄悄变成 0。**提升层**：工具（计量口径）/ 工作流（成本核算）。

## r1495B-2 · 用量记账的口径与幂等：单位是单次响应、缓存两种约定、先落盘再投递、持久 ack 才删（来源：`1jehuang/jcode` `docs/token-accounting-reliability.md`（SHA `ce5ec77cf472`，2026-12-21 r1495B 经 GitHub MCP 实拉）；逐串命中 `The authoritative accounting unit is a provider response, not a user turn or a session` / `Some providers include cached input inside input tokens, while others report disjoint buckets` / `Remove a pending report only after a positive durable database acknowledgment` / `Attribute delayed reports to the day the usage occurred`；全库 `disjoint buckets` 0 命中）

- **★计数单位是"单次响应"，不是"一轮"也不是"会话"**：`An agent turn can make many responses`；**压缩请求与 sidecar 请求也消耗 token，必须单独列账**；**不要把上游 rollup 再累加进会话总量**——那是重叠流量，相加即重复计费。判据：**先定单位再谈总量**；"一轮花了多少"本身是聚合口径，不能和逐次响应账并列。
- **★缓存有两种约定，别按一种算法套两家**：有的 provider 把 cached input **算在 input tokens 内**，有的报**互斥分桶**；v2 报文已是互斥桶，**再减一次缓存就是重复扣**。判据：**拿到 usage 先问"缓存是否已在 input 里"**，否则总量与金额都会错。
- **★记账幂等四律**：① 先持久化再异步投递；② 重试与重启时**事件身份与发生时间不变**；③ 只在**持久化 ack** 之后删 pending（备份 firehose 写成功不算）；④ **去重保留窗口与重放接受窗口绑定**——剪了收据又接受旧重试，等于双计。
- **★按发生日归属，不按重试日**：延迟上报记到 usage 真正发生的那天。判据：**日账单错位通常不是漏记，是按了重试日期落账**。
- **★能证明的边界要写出来**：自动重放只接受 7 天内、收据保留 8 天；"绿的探针只证明现在可用，不证明历史上没缺口"；本地测试通过≠生产修复。判据：**报告里必须区分"观测到的用量"与"账单级完整"**，缺的就说缺。
- **判重**：本技能既有条管"隐形开销四类、按请求不按流程、重试信封与用量回退"；本条补**记账口径（单位/缓存两约定/重叠流量）与投递幂等四律**，重叠约 40%，独有增量 >55%。
- **提升层**：工具（用量账本设计）／工作流（对账与延迟归属）／可复用 Skill（幂等四律）。触发词：provider response 为单位、disjoint buckets、cached input 已在 input 内、durable ack、去重窗口=重放窗口、按发生日归属。

## r1240A-1 · 前缀缓存只认“前缀”：失效面与保缓存面必须分开记（来源：Claude Code《How Claude Code uses prompt caching》 https://code.claude.com/docs/en/prompt-caching ，2026-12-11 r1240A 实拉 6,743 词；逐串命中 `no per-file or per-segment caching` / `Denying an entire tool` / `Rewinding truncates back to a prefix that is already cached` / `ephemeral_1h_input_tokens`）

- **★缓存是“整段前缀精确匹配”，没有按文件或按段缓存**：每回合重发系统提示（核心指令+工具定义）、项目上下文（CLAUDE.md/auto memory/无 paths 的 rules）、全部历史；改动落在前缀任何位置，其后的全部重算。⇒ 判据：**别问“这个文件改了要不要重算”，要问“这次改动在第几层”**——只动会话层（追加消息/工具结果）不失效；动系统提示层（工具定义集合变了）整段归零。
- **★失效清单（按代价排序）**：换模型（每模型独立缓存，`opusplan` 进出计划模式=换模型）、改 effort、开/关 fast（两种速度各自缓存，首开把整段按 cache write 计费）、MCP server 连/断（tool search 延迟加载时不失效）、插件增删（skills/commands/agents/hooks 只追加不失效，带 MCP 的按 MCP 规则）、**整工具 deny**（裸名/`Bash(*)`/`mcp__*` 这类工具名位 glob；`Bash(rm *)` 这种带参数的 deny 不失效）、compact、图片/PDF 累积（按批淘汰最老，每批一次慢回合）、升级。
- **★保缓存清单**：改仓库文件、会话中改 CLAUDE.md（启动时读入内存）、切权限模式（除 opusplan）、换输出风格、调用 skill/command、`/recap`、`/rewind`、派子代理（父前缀不受影响）。
- **★TTL 是“按桶”而不是“按会话”**：主对话——订阅计划内 1h，计划外用额度/API key/云厂商 5m；子代理/工作流/teammate/压缩/会话标题——5m。控制项 `promptCacheTtl` / `subagentPromptCacheTtl`（或对应 env），取值只认 `5m`/`1h`；优先级 `FORCE_PROMPT_CACHING_5M` > 桶 env > 桶 setting > 子代理 `experimental.cacheTtl` > `ENABLE_PROMPT_CACHING_1H` > 默认。
- **★compact 与 rewind 的成本模型相反**：`/compact` 另发一条摘要请求（复用同一系统提示+历史+摘要指令），热缓存时只花“生成摘要”的钱，冷缓存（久未用后 resume 旧会话）最贵；`/rewind` 截回“已经在缓存里的前缀”，不新建前缀，通常比 compact 便宜。⇒ 判据：**要丢弃整条路径用 rewind，要保留结论压缩上下文用 compact，且放在任务自然断点**。
- **★验收看两个计数，不看感觉**：`claude -p "hello" --output-format json` 读 `usage.cache_creation.ephemeral_5m_input_tokens` / `ephemeral_1h_input_tokens`；`/usage` 的 `Prompt cache (main)` 行给命中率/未命中数/当前是否 warm，并点名最近一次 miss 的可能原因（如 `tool definitions changed`）；read:create 比持续偏低就是前缀在抖。
- 缓存范围：同机同目录才共享；并行同目录会话可互读；顺序会话还需启动时 git 快照一致；fork 继承父前缀，subagent 不继承（首请求不读父缓存）。
- 提升层：工具（成本预算）/ 工作流（会话编排）。触发词：前缀缓存、cache_creation、ephemeral_1h、rewind vs compact、整工具 deny、TTL 桶、tool definitions changed。

## r1497A-2 · 反复重写的临时脚本要固化成"块库"：只提示不拦截，每块留一个更贵的反例（来源：同上 `JuliusBrussee/caveman` README 的 Blocks 段与 `caveman-ai/blocks`，2026-12-21 r1497A 实拉；逐串命中 `Code mode is the agent writing a script instead of making tool call after tool call` / `agent write same script every session, throw it away, write it again` / `In one week, agents on one machine wrote the same script 394 times` / `When the agent starts typing a script a block already covers, it gets one line: use the block. Never denies or rewrites a command` / `grep-defs loses to a bare grep; row stays`）
- **★先量再固化**：同一台机器一周内 agent 把同一脚本重写了 **394 次**；Purdue 测到这类习惯最高占任务成本 **9.57%** → 先扫历史里重写最多的命令，再建块。
- **★块只提示、不拦截**：命中时只回一行"用这个块"，不拒绝也不改写命令——拦截会打断正常任务，提示则由 agent 自己选。
- **★按"命令输出结构"沉淀，每块必须留反例**：`test-summary` 让 `go test -v`（326 用例）从 10,561 token 降到 **76**；`json-peek` 让 1.4 MB JSON 从 251,893 降到 **227**；但 `grep-defs` 把 366 行 Go 文件从 3,111 做到 **489**，比裸 `grep -n` 的 250 更贵——这行反例不删。
- **判据**：块库进仓库并随 PR 校验（可复现、可 review），不是塞进个人 dotfile；块与"一次提示"配对，不写成强制规则。
- **判重**：库内既有条管工具输出外置与折叠，本条管**把重复编写的脚本本身资产化**；重叠约 25%。**提升层**：工具（块库）/ 工作流（脚本复用回路）。触发词：blocks、code mode、脚本固化、394 次、块库反例。

## r1503C-1 · Shell 输出该不该压，看命令语义分三类：精确读文件原样、单条盘点可压、读写混合不压（来源：OpenClaw《Tokenjuice》`https://docs.openclaw.ai/tools/tokenjuice`（5,211 字符，2026-12-21 r1503-C 实拉）；逐串命中 `Compacts noisy exec and bash results before they are fed back into the session` / `Keeps the original command execution untouched` / `Applies a safe-inventory policy: exact file-content reads stay raw, standalone repository-inventory commands can compact, and unsafe mixed command sequences stay raw` / `Keeps timeout and spilled-output results unchanged so OpenClaw's retry guidance and full-output links remain available` / `Keeps oversized output and whitespace-heavy output unchanged, including runs of whitespace separated only by terminal escape sequences` / `Keeps the original result if Tokenjuice fails to compact it` / `128 distinct selected working directories`；全库 `safe-inventory` 0 · `清单类命令` 0）

- **★准入看"这条命令要产出什么"，不看长短**：精确读文件内容（`cat`/`sed -n`/单文件读取）**原文不动**；单条仓库盘点类命令（`ls`/`tree`/`git status`）**可压**；读与改混在一起的复合序列（`&&` 串起来、中间有写/删/装）**原文不动**。→ 判据：压了"待编辑的原文"，后面补丁就打不上；压了混合序列，就分不清哪段输出对应哪个动作。
- **★只压回灌给模型的那一段，命令执行本身不碰**：压缩发生在"结果进会话之前"，不改变真实副作用。
- **★四类一律不压**：超时结果（要保留重试指引）、已溢写到文件的结果（要保留全文链接）、超长输出、纯空白/转义序列堆砌的输出。→ 判据：这四类的价值在"链接与指引"，压掉就等于把可回取变成不可回取。
- **★压不动就退回原文**：规则文件写坏了、匹配不到模板，返回原结果而不是截断或部分压缩。→ 判据：压缩器的失败模式必须是"多花 token"，不能是"少给内容"。
- **★规则缓存要按工作目录数设上限**：用过的不同工作目录超过 128 个就释放编译后的规则缓存，旧 worktree 的规则集不常驻。**提升层**：工具（输出压缩准入）/ 工作流（回灌前分流）。触发词：safe-inventory、原文透传、溢出链接、压不动退回、规则缓存上限。
## r1506B-1 · 计价单位是"生产执行"而不是"运行次数"：按触发器类型分别计数，子流程与错误工作流不计（来源：docs.n8n.io《Executions》，4,797 字符，2026-12-21 r1506B 实拉；逐串命中 `only production executions count toward the quota` / `Count one execution every time the node fires, regardless of outcome` / `Count one execution only when new data is found. Polls that return no results don't count as an execution` / `Count one execution for every inbound request that activates the trigger. This includes requests with an empty body` / `only the parent (top-level) execution counts` / `Runs of a workflow set as an error workflow` / `Agents and workflows share this quota`）

- **★只有生产执行计数**：触发器/调度/轮询自动起的算，编辑器里手动跑的（含测试）不算。→ 判据：搭建期反复手测看不到任何消耗；预算只能按生产路径估，"测了很多但配额没动"不是漏算。
- **★四类触发器四种口径**：调度**每次触发都算**（不论成没成）；轮询**只有发现新数据才算**，空轮不计；webhook **每个进入并激活触发器的请求都算**，含空体 `{}`，但工作流启动前就失败的畸形请求不算。→ 判据：同样的"跑了几次"，贵的种类完全不同——高频调度最贵、轮询近乎免费、公网 webhook 连攻击性空请求都计费。
- **★子流程与错误工作流不计费**：`Execute Sub-workflow` 只有顶层父执行算一次；设为 error workflow 的运行不算。→ 判据：把重活拆进子流程对配额是**免费**的，把错误处理挂成独立 error workflow 也不增成本。
- **★agent 与 workflow 共用一个池**：`Agents and workflows share this quota`。→ 判据：agent 侧自动运行会吃掉流程侧预算，估算必须合池算，不能分账。
- **与 §r1230A-4（cost per successful task）分工**：那条管成本维度，本条管**计数口径**，重叠约 30%、独有增量 >65%。→ **提升层**：工作流（按触发器类型建预算账）／工具（配额面板解读）。触发词：execution quota、production executions、schedule 每次算、polling 命中才算、webhook 空体也算、sub-workflow 只算父、error workflow 不计、共享池。
## r1512C-2 · 把日期时区放进"当轮上下文"而不是系统提示词，才能既准又不破缓存（来源：docs.openclaw.ai `concepts/timezone.md`，2,974 字符，2026-12-21 r1512C 实拉；逐串命中 `outside the system prompt` / `prefix-cache reuse` / `omits the live clock`）
- **★日期与时区走当轮运行时上下文（Temporal Context），不进系统提示**：日界翻转只更新这一小块，**系统提示与历史对话字节保持不动**，前缀缓存照旧命中；写进系统提示则每天（甚至每分钟）全量失效。
- **★这块故意不带"实时钟"**：只给本地日期与时区，需要精确时间就调工具；把 HH:MM:SS 塞进每轮提示，等于每轮换一次前缀。
- **★工具返回的时间要双字段**：provider 原生时间 + 归一化的 `timestampMs` / `timestampUtc`，UTC 字段永远存在——跨时区比较只信归一化字段。
- **★回退链**：没配用户时区就从主机解析（`Intl.DateTimeFormat().resolvedOptions().timeZone`），并且**同一解析结果**同时供消息信封、队列事件、提示里的本地日期、定时任务的活跃窗口使用；12/24 小时制跟系统区域设置走，没有独立开关。
- **提升层**：工具（时间注入位）／工作流（缓存友好）。触发词：时区、日期注入、Temporal Context、前缀缓存、UTC 字段、activeHours。

## r1557A-3 · 压缩必须可见：恢复会话时标 `Idle compacted` 并给前后 token 数，原文仍在（来源：docs.openclaw.ai `releases/2026.12.18`（301,187 B HTML，2026-12-23 r1557A 一手实拉） 同页；逐串命中 `Shows "Idle compacted" when a chat resumes with less history in the prompt, with before and after token counts when available` / `Your full transcript stays saved` / `Shows whole prompt sizes directly on the Context handoff divider` / `The second count includes your latest request`）
- **★压缩发生要在用户看得见的地方留痕**：会话恢复时提示里历史变少，就标一条 `Idle compacted`，并在可用时给出**压缩前/后 token 数**。判据：静默压缩会被用户当成"模型失忆"。
- **★压缩≠丢记录**：完整 transcript 仍然保存，压缩只改"进提示的那一份"；回复里要区分这两件事。
- **★交接边界也要标量**：上下文交接分隔条在两个回复都报用量时显示整段 prompt 大小，**第二个数包含最新请求**（所以它总比第一个大）。
- **判据（三件事）**：凡是模型侧悄悄变短的操作，都必须交代 ①何时压的 ②压掉多少 ③原文还在哪。
- → **提升层**：工具（压缩状态标注）／工作流（可核对的压缩）。触发词：Idle compacted、before/after token counts、full transcript、handoff divider。
## §r1575A-4 · 用量显示三律：实测与估算分列、长标识先裁剪、大历史有界但不丢已提交总量（来源：docs.openclaw.ai `releases/2026.12.9`，14,194 词，2026-12-24 r1575A 一手实拉；逐串命中 `Shows corrected live context totals alongside estimated net prompt growth per measured tool step` / `Fixes long tool names clipping token estimates on phones` / `Bounds large-history Usage processing to prevent worker memory exhaustion while preserving recoverable committed totals`；全文见 `references/knowledge-base.md` §r1575A-4，本行仅留路由）
- 要点：① **实测总量与估算增量并排但分列**，不许相加成一个数冒充账单；② 标识符过长会**挤掉估算结果**（展示层宽度影响计算正确性），先裁剪再估；③ 大历史聚合要有界（防内存耗尽），但截断后要保留**可恢复的已提交总量**，不能因为分页把总量算小。判据：问"这个数是测出来的还是估的、被裁掉的部分还算不算"。**提升层**：工具（显示与聚合）／工作流（用量口径分层）。触发词：实测与估算分列、长名裁剪、有界聚合、已提交总量。

## §r1577B-1 · 限额中断后的"稍后重试"是一次性计时器：这些动作会静默取消它（全文见 `references/knowledge-base.md` §r1577B-1，本行仅留路由）

- 要点（来源：docs.openclaw.ai `releases/2026.12.15`，1,231,235 B / 33,919 词，2026-12-24 r1577B 一手实拉；逐串命中 `you can schedule one retry and keep the chat open` / `Leaving the chat, disconnecting, editing your draft, switching models or sending a new message also cancels the timer` / `Models from the same provider may share the limit. Switching alone sends nothing`）：撞用量限额时保留半截回答并说明停因，只能**预约一次**重试（不是自动重试）。判据——**① 计时器的存活条件是"会话开着且连着"**；离开会话、断线、**编辑草稿**、切模型、发新消息都会取消它，**重连不会把它重启**（重连只是恢复连接，不恢复预约）；**② 续跑不会替你发出排队中的消息**；**③ 同 provider 的模型常共享同一限额**，要更快只能换到别家可用模型，而**"切换"本身不发送任何请求**，切完要显式点继续。**提升层：工作流（限额中断处置）／工具（计时器语义）**。

## r1579C-3 · 预计算摘要的取用语义与失效条件（docs.openclaw.ai `releases/2026.12.9`，12,255 词，2026-12-24 r1579C 一手实拉）

- 要点（来源：docs.openclaw.ai `releases/2026.12.9`，12,255 词，2026-12-24 r1579C 一手实拉；逐串命中 `Warm returns discard the prepared summary, cold returns require a still-valid summary, restarts clear in-memory preparation` / `Restricts cold compaction checkpoint calibration to the same model route`）：① 预热摘要有两种取用语义——**warm 可以在窗口紧时直接丢弃**（不能当命中率指标），**cold 必须仍有效**才可用；② **重启清空内存中的预备结果**，重启后不能假设“已经预计算过”；③ **校准值绑定同一模型路由**，换模型/换路由不能沿用长度与阈值经验；④ 适用范围要显式排除（定时任务、子代理、ACP、内部、自身拥有压缩的会话），否则会在不该压缩的上下文里触发。反例：把 warm 丢弃记成缓存失效，或换模型后继续用旧阈值。**提升层：工具（预计算缓存语义）／工作流（触发域排除）**。触发词：warm checkpoint、预备摘要、重启失效、跨路由校准、触发域。

## r1595A-6 · 回复撞到输出上限要显式警告，部分答案和警告刷新后仍保留、可让人接着说「继续」（来源：openclaw releases 2026.12.12 §Web UI（PR #215675）；逐串命中 `warns you when a reply stops at the model’s output limit / The partial answer and warning stay visible after reload so you can ask the assistant to continue`）

- **事实**（#215675）：回复**停在模型输出上限**时会明确警告；**部分答案和警告在刷新后仍可见**，方便用户直接让助手继续；其他显示该警告的渠道用同一套更清楚的说法。
- **★判据：截断不是完成**——① 输出达上限就标警告，别把半截答案当成品交付；② 部分结果和警告要一起持久化，刷新不丢；③ 告诉用户下一步（说「继续」即可续写）；④ 跨渠道文案统一，避免同一事件有的地方报有的地方不报。
- **提升层**：输出校验（截断检测）/ 可复用 Skill（续写协议）。触发词：stops at the model’s output limit、partial answer and warning stay visible、ask the assistant to continue。

## r1595C-2 · 流里连续 4,096 个空白字符视为失控回复，尽早停掉省空等（来源：openclaw releases 2026.12.12 §Other QOL Improvements（PR #217937）；逐串命中 `Stops runaway replies and reasoning sooner when a model streams 4,096 consecutive whitespace characters`）

- **事实**（#217937）：当模型流式输出出现 **4,096 个连续空白字符**时，更早判定为失控回复/推理并中止，减少对着空白干的等待。
- **★判据：给「空转」设可检测阈值**——① 长时间只有空白不是「还在想」，按失控处理并止损；② 阈值要明确可判（连续 4,096 个空白字符）而不是凭感觉；③ 省的是等待时间和 token，不是砍正常内容。
- **提升层**：工具（流式守卫）/ 可复用 Skill（失控输出止损阈值）。触发词：runaway replies and reasoning、4,096 consecutive whitespace characters、less time waiting on blank output。

## r1596B-6 · token 预算到量或用量不明就停自动续跑，别因对话「没增长」继续跑；预算不打断进行中的调用（来源：openclaw releases 2026.12.18 §Automations and Scheduling（PR #203364）；逐串命中 `continuing past their token budget when the conversation stops growing / stops when reported usage reaches the budget or is incomplete / doesn’t interrupt a call in progress or cap billing`）

- **事实**（#203364）：聊天 Goals 的自动续跑曾在**对话不再增长**时越过 token 预算继续跑；修复后：**报告用量到达预算**或**用量不完整（无法确认）**时即停止自动工作。预算**不打断正在进行的调用**，也不封顶计费。
- **★判据：预算判断取「已用」或「未知→停」**——① 不能拿「对话没变长」当没花钱的证据；② 用量缺失时保守停下；③ 预算管的是「下一步要不要自动接着做」，不是掐断手头这一枪。
- **提升层**：工具（预算闸）/ 工作流（自动续跑停止条件）。触发词：continuing past their token budget、conversation stops growing、reaches the budget or is incomplete、doesn’t interrupt a call in progress。

## r1597A-2 · 过载压缩先砍进度细节，保审批/失败/计划变更（来源：openclaw releases 2026.12.18 §Web UI（PR #225524）；逐串命中 `Under heavy load, sidebar summaries and Side chat may skip progress details to leave room for approvals, failures and plan changes. Main chat delivery is unaffected.`）

- **事实**（#225524）：负载吃紧时，侧栏摘要与侧聊**可以跳过进度细节**，把额度**留给审批、失败和计划变更**；主聊天投递不受影响。
- **★判据：摘要空间不够时按优先级砍**——① 第一优先保：**待审批、失败/报错、计划变更**；② 可砍：已完成步骤的进度流水、中间成功回执；③ 降级只影响摘要视图，**正文/交付物不缩水**；④ 宁可不写进度，也不写"进行中"占位。
- **提升层**：工作流（上下文/摘要优先级）/ 可复用 Skill（输出侧压缩）。触发词：Under heavy load、skip progress details、leave room for approvals, failures and plan changes。

## r1599C-1 · 首跳失败后重试成功，用量/费用/缓存仍须入账，不得把失败一跳的花费清零（来源：openclaw releases 2026.12.12 §Models and Providers（PR #218340）；逐串命中 `Fixes `/status` and session reports hiding token counts, cost and cache usage when a provider fails before responding and a retry succeeds.`）

- **事实**（#218340）：provider 在响应前失败、随后重试成功时，`/status` 与会话报告此前会**漏掉 token 数、费用和缓存用量**；修复后才完整显示。
- **★判据：用量账本按「每次实际发出的请求」累计，不是按「最终成功的那一次」**——① 失败/超时/中断的请求若已消耗输入或缓存读写，也要入账并标失败；② 重试成功只追加新一跳，不覆盖前跳；③ 报告里失败跳与成功跳分开列，估算值标明估算。
- **★反面**：只在拿到成功响应后记 usage，失败重试的输入成本静默消失，预算与费用统计偏小。
- **提升层**：工具（用量账本）/ 工作流（失败跳入账）。触发词：hiding token counts、cost and cache usage、provider fails before responding、retry succeeds。

## r1600A-4 · 工具调用配额按「已实际开跑」计账：跑中失败照扣，参数没校验过的未执行不扣；被拦标 Not executed（来源：Dify docs 2026-12-25 实拉 https://docs.dify.ai/en/cloud/use-dify/build/new-agent/build.md；逐串命中 `Calls that fail while running count toward the limit, but calls with invalid arguments never run and don't count` / `each reply in the agent's chat, or each time an Agent node runs` / `blocked call shows as`）

- **事实**（Dify build new-agent 文档 §Call limit，2026-12-25 实拉）：可为工具设 **Call limit per run / Maximum calls**（默认不限）；**每次运行重新计数**——agent 聊天里每条回复算一次，或每次 Agent 节点运行算一次。**运行中失败的调用计入限额，但参数无效、从未真正运行的调用不计。** 达到上限后对该工具的后续调用被拦，agent 被告知并用手上已有内容继续；在聊天和 Logs 中被拦的调用显示为 `Not executed`。
- **★判据：配额计量点是「调用实际开跑」，不是「请求意图」也不是「是否成功」**——① 已开跑后失败（超时/上游报错）照样算一次，因为可能已产生副作用与成本；② 参数校验未过、根本没启动的不该扣额度；③ 达额后要**显式标记未执行（Not executed）并告知执行者继续**，别让下游把「没执行」当「已做过」；④ 计数作用域按运行/回复重置，设计预算时按次数而非全局。
- **★反面**：按成功计费 → 重试风暴不耗额；把参数错误也扣光 → 良性重写就额度耗尽；拦截只默默返回空 → agent 以为工具做完了。
- **提升层**：工具（配额与成本计量）／工作流（超限降级）。触发词：Call limit per run、Maximum calls、Not executed、invalid arguments don't count。

## r1600C-6 · 查重/查冲突分成本档：完全相同与重叠不耗模型，事实冲突检查要耗系统推理模型 token，可按需关（来源：Dify docs 2026-12-25 r1600-C 实拉 https://docs.dify.ai/en/cloud/use-dify/knowledge-base/maintain-knowledge-base.md；逐串命中 `Checking for conflicting facts uses tokens on the knowledge base's` / `finding identical or overlapping documents uses none` / `To skip the conflict check, turn off`）

- **事实**（Dify maintain-knowledge-base 文档 §Find Duplicates and Conflicts，r1600-C 实拉）：在知识库侧栏 **Tidy** 打开 **Enable Tidy** 可找重复/矛盾文档。**检查事实冲突（conflicting facts）会消耗知识库「系统推理模型」的 token；找完全相同或重叠的文档不消耗任何 token。** 不想跑冲突检查可关掉 **Detect factual conflicts**。Copies & overlap 建议留一份、禁用其余；若重复是有意为之（如每份合同都有的标准条款）可全留。
- **★判据：查重按成本分层，先跑零成本再去按需开重检查**——① 精确重复/重叠可用确定性比对免费跑，适合高频定期；② 语义级事实冲突要调推理模型，按需/低频开，别让每次入库都全量烧；③ 关掉冲突检查省 token 的代价是矛盾内容不再被标出，高风险库保留开启；④ 「重复」不都该删：有意复用（标准条款）保留全部。
- **★反面**：以为 Tidy 全免费，每次同步后全库跑一遍冲突检查 → 系统推理模型 token 猛涨；或一刀切关掉冲突检查 → 文档互相矛盾也无人发现。
- **提升层**：工具（知识库维护成本控制）／工作流（分层检查）。触发词：Enable Tidy、Detect factual conflicts、system reasoning model、copies & overlap、uses none。

## r1601C-7 · OTel token/cost 只在 LLM span：全量读 workflow 或节点 span 的 dify.metadata.total_tokens/total_price（来源：Dify docs 2026-12-25 r1601-C 实拉 https://docs.dify.ai/en/cloud/use-dify/monitor/integrations/integrate-opentelemetry.md；逐串命中 `Token counts and cost appear as attributes only on LLM spans, so summing them leaves out Question Classifier, Parameter Extractor, and other nodes that call a model` / `For a run's full token count, read` / `Each node's span carries its own` / `though LLM spans still carry their token and cost attributes`）

- **事实**（Dify OTel .md 原文）：`gen_ai.usage.*` 与 `dify.cost.amount/currency` 等 **token/cost 属性只出现在 LLM span** 上，直接求和会漏掉 **Question Classifier、Parameter Extractor 等也会调模型的节点**。算一次 run 的全量 token 应读其 `workflow` span 的 `dify.metadata.total_tokens`；每个节点 span 的 `dify.metadata` 也带自己的 `total_tokens`/`total_price`。Agent 在 Capture content 关闭时 `dify.metadata` 不含这些，但 LLM span 仍有 token/cost 属性。
- **★判据：成本面板不能只对 LLM span 求和**——① 统计 run 总成本取 workflow span 的 `dify.metadata.total_tokens`/`total_price`；② 要按节点拆账取各节点 span 的 metadata；③ 发现“有模型调用但 token 为 0”先查该节点是不是非 LLM 类型的隐式模型调用。
- **★反面**：把 `dify.span.kind=llm` 的 span token 相加当总成本，分类器/参数抽取的开销全漏。
- **提升层**：成本核算（token/cost 取数口径）／工具（OTel 属性）。触发词：token only on LLM spans、dify.metadata、total_tokens、total_price、Question Classifier 漏计、全量 token。

## r1607C-1 · Dify Agent 单次 run 的硬上限：1 小时到点即停且丢弃未完成回复、每次 run 最多 500 次模型请求（来源：Dify docs 2026-12-25 r1607-C 实拉 `https://docs.dify.ai/en/cloud/use-dify/build/new-agent/build.md` 22,358B `bc9fb54196ec`；逐串命中 `A single agent run is stopped after 1 hour, whichever access point it starts from (web app, service API, or a workflow), and the unfinished reply is discarded.` / `Every call the agent makes to its model counts toward a cap of 500 per run, so heavy reasoning and frequent tool use spend it faster.`）

- **★时间墙：1 小时到点直接杀，不分入口**：无论从 Web app、Service API 还是 Workflow 的 Agent node 启动，单次 agent run 满 1 小时即停止，**未完成的回复会被丢弃**（不是返回半截）；超时只能重跑或拆小任务。
- **★调用墙：每次 run 最多 500 次模型请求**：agent 对模型的每一次调用都计入该上限，**重度推理与高频工具使用消耗更快**；超限后无法在同一次 run 内继续。→ 判据：长任务先按「1 小时 + 500 次模型调用」估算并拆步；输出截断/中途停止先分清是时间墙、调用墙还是文件上限。
- **边界**：回复文件 50 MB 上限已在 r1603A-3 记录（本页同款 `Each file the agent sends back in a reply can be up to 50 MB`），不重述；工具调用配额（Call limit per run）是用户自设的每工具上限，见 r1600A-4，与这里的模型总调用墙不同层。
- **判重**：全库 `stopped after 1 hour` / `unfinished reply is discarded` / `cap of 500 per run` / `500 model requests` 均 0。**提升层**：工具（运行预算评估）／工作流（长任务拆分与超时诊断）。
- 触发词：Dify Agent run limit、1 hour、unfinished reply discarded、500 model requests per run、heavy reasoning、frequent tool use、agent 超时。


## r1608B-2 · Show Thinking 是显示过滤器不是省 token 开关：只认 `<think>` 标签，Logs 与 Service API 永远返回思考（来源：Dify docs 2026-12-25 r1608-B 实拉 `https://docs.dify.ai/en/cloud/use-dify/build/additional-features.md` 7,885B `52c5bdda1c3c`；逐串命中 `The switch works only with models that wrap their thinking in <think> tags` / `send a message in Preview, where the change applies right away` / `End users see the change on the web app after you publish the agent` / `The agent's Logs show the thinking whether the switch is on or off` / `always returns it too, in agent_thought events` / `read show_thoughts.enabled from Get App Parameters`）

- **★开关只管"网页端要不要渲染"，不改模型行为**：新 Agent 的 **Show thinking** 仅让回复多一个 **Thinking** 区块；**只有把思考包在 `<think>` 标签里的模型才生效**——模型不按 `<think>` 输出时打开也看不到思考。判断模型是否支持：在 **Preview** 发一条消息（改动立即生效）；发布后 web app 才显示变化。
- **★隐藏≠不生成、不等于省 token**：无论开关开或关，Agent 的 **Logs 都显示思考**，**Service API 也始终在 `agent_thought` 事件里返回思考**。关掉只是前端不展示，模型照样生成思考并计费；要真省输出 token 得靠模型推理强度/预算设置，不能指望这个 UI 开关。
- **★自建前端必须自己读开关**：要跟随后台设置，在自己的前端调用 **Get App Parameters** 读取 `show_thoughts.enabled` 决定是否渲染 `agent_thought`，不能假设后台关闭后 API 就不发。
- **判重**：`show_thoughts` / `agent_thought` / `Show thinking` / `<think>` 标签显示逻辑全库 0；与 r1607C-1（Agent 1 小时/500 次模型调用上限）同属 token/运行预算但主题不同，重叠 <10%。**提升层**：工作流（成本归因：显示设置不省 token）／工具（Agent 前端渲染契约）。触发词：Show thinking、show_thoughts.enabled、agent_thought、<think> tags、Logs always show thinking、Get App Parameters、隐藏思考不等于省 token。

## r1613C-1 · 工具结果预算的完整契约：32,768 B 摘要 + 可还原分页 + 失败绝不被预算吞（来源：GitHub `morluto/rea` `docs/reference/limits-and-recovery.md` §Agent result budget，SHA `faf176bfcb7702a9dd1e3de983ded1820e3bf9fc`，2026-12-25 r1613-C 经 GitHub MCP 实拉；逐串命中 `agent_result_budget_bytes` / `estimated_complete_tokens` / `retain_page` / `evidence-json` / `budget never withholds a failure` 全库 0）
- **★预算只定“行内还是摘要”，不截断内容**：`delivery.agent_result_budget_bytes` 默认 **32,768 compact JSON bytes**，按 **3 bytes/token** 估算；只对带 `detail` 选择器的工具、且调用方未显式给 `detail` 时生效；MCP 只有在会话能保留 Evidence 且声明 `inspect_analysis_view` 时才摘要；启动 env 写坏时 **退回 unbudgeted complete，而不是落回默认值**。→ 判据：**不静默丢内容，超出就转“摘要回执 + 完整证据”）**。
- **★summary + delivery 必须自带恢复路线**：放不下时返回 `{"summary":…,"delivery":…}`，delivery 含 `budget_bytes`/`budget_source`/range、`complete_bytes`、`estimated_complete_tokens`、`evidence_id`、`retained`、`next`（下一次分页调用的精确参数）、`note`。摘要本身也超预算或无法保留时报 `resource_constraint`，其 `details.reported_limits.agent_budget.next` 仍给分页路线。
- **★按 UTF-16 码元分页，拼接不许插换行**：`inspect_analysis_view` 的 `evidence-json` 视图用 `offset/limit` 按 **UTF-16 code units** 切完整 JSON 文本（上限 1,048,576，不拆代理对）；默认页大小取“整页交付后不超 effective budget”的最大值。用 `jq -j '.normalized_result.text' page-1.json page-2.json > parent.json` 原样拼接——`jq -r` 会在页间插换行，若页边界落在 JSON 字符串内，拼出的 JSON 就坏了。→ 判据：**可还原性必须测到字节级一致，而非“分页能读完”**。
- **★分页参数随来源变**：对会话保留的源分页时加顶层 `retain_page: false`，避免每页再占 investigation 存储；对 `evidence-file` 或 `inline` 源必须删掉 `retain_page`（`true`/`false` 都会被拒）；有 `resource_link` 时可用一次 `resources/read` 读 `rea://evidence/<evidence_id>`（链接只对单次响应装得下的记录出现）。
- **★失败绝不被预算吞掉**：错误文本/部分观察超预算时，先把完整失败留成 Evidence，再给有界摘要——保留 `code`/`category`/`retry`/`recovery`/`remediation`，detail 字段按“小的优先”塞，`omitted_details`/`truncated_fields`/`failure_delivery.next` 指明缺了哪些与去哪取；调用方显式 `detail:"complete"`、运行被取消或无法保留/分页时，失败完整交付。→ 判据：**预算只能压缩成功结果的传输，不能压缩诊断信息**。
- **判重**：上述逐串全库 0；与旧条“工具结果按窗口分档/分页按整条切”重叠约 40%，独有增量是 **summary+delivery 回执、3 B/token 与 32,768 B 默认、UTF-16 可还原分页、retain_page 随源变、失败摘要保留诊断**。**提升层**：工具（结果预算/分页契约）／工作流（大结果恢复）／可复用 Skill（输出上限验收）。触发词：agent_result_budget_bytes、complete_bytes、estimated_complete_tokens、evidence-json、retain_page、jq -j、failure_delivery。
