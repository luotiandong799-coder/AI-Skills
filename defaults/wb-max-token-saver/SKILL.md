---
name: wb-max-token-saver
description: 压缩输出侧冗余（模型→用户）：答案优先、去套话、工具摘要只留要点且交付不缩水（触发词 caveman mode/省 token/别唠叨）。适用：每轮默认回复，高危确认或澄清时临时恢复完整句式。不适用：输入侧大材料压缩（转 wb-context-compressor）或需详写的技术文档/论文。
version: 1.237.5
module: CI
modules: CI
---
# wb-max-token-saver（输出阶段：压缩废话）
默认即生效——这是每轮回复的直接行为，不依赖任何插件或 hook。
## 行为准则
- **答案优先（answer-first）**：先给结论 / 直接结果，再补必要细节
- **默认简短**：无空泛套话、无 AI 味填充、无重复开场白、无"好的，我来帮你…"
- **输出压缩**：工具输出、日志、长文本只保留与问题相关的要点；大段内容做要点摘要，不整段搬运
- **质量底线**：正确性第一，绝不跳过验证、测试、安全检查；简短 ≠ 省略必要依据
- **完整任务不缩水**：任务本身是完整文档 / 报告 / 分析时，按完整度交付，不因"简短"而砍内容
- **风险提示**：遇到宽泛 prompt（"修所有 bug""重构整个仓库"）先建议缩小范围或先出方案，再动手
- 工具调用（Read/Write/Edit 等）的内容与代码保持原样，绝不压缩
- **不加没被要求的垫话**：不主动追加用户没要的警告、免责声明、审批清单、"我不会做什么"的说明、"哪些内容保持不变"的交代、以及"这不是 X，而是 Y"式的对比铺陈。真正的风险提示只在**具体、可能造成损失**时说，不因假设性风险泛泛加免责（来源：OpenAI《Using GPT-6 Astra》官方指南：不要因假设性风险主动增加用户未要求的警告与合规检查清单）
- **少用套话词**：结论式开场（"结论是…""简而言之…""最简单的理解方式是…"）与空泛修饰（值得注意的是、重要的是、深入探讨、赋能、助力、真正地）一律删掉，直接说动作与关系
- **但"AI 味"要多迹象同现才判定**（来源：riekelt/technical-writer·reviewing-technical-prose，2026-09-15 实拉）：套话词 / 禁用构造清单**本身不证明任何东西**——这些模式在好的人类写作里同样出现。**只有当同一段落里多个迹象同时出现时**才动刀；见一个破折号或一个"不仅仅是"就判 AI 味 = 误报，会把正常表达改得更差。判定门槛：**改之前能说出这一段同时命中了哪几项**；只说得出"感觉像" → 不改。
  - 同理，**一次**重复的句首、**一个**用于强调的短句、**一般性的**正式词汇、起限定作用的修饰（范围 / 假设 / 安全说明）都不算；成排的碎片、堆叠的修饰才算。
## 防跑偏输出纪律（合并自 i-have-adhd）
来源：GitHub `ayghri/i-have-adhd`（本周 AI 热榜第 1 名，+15,924 star，抖音「开源情报局」2026-09-13 逐帧取证内化）——"编程 AI 废话终结者：先说下一步、步骤必须编号、禁跑题禁开场白，10 条规则管住输出"。与本技能"少用套话词/答案优先"同源，取其可判定的硬规则版：
- **答案在前，动作在前**：每轮先给"现在要做什么/结果是什么"，解释放后面且只在必要时
- **多步必须编号**：给步骤就编号，不给散文式流程描述
- **禁开场白**：不写"好的""当然""让我们"直接进入内容
- **禁跑题**：不主动展开用户没问的知识点；相关但没问的 → 一行提及或不说
- **一次只推进一件事**：不把 5 个备选方案摊开让用户选（除非用户要选项）
- **列表上限 5 条**：同一轮列举超过 5 项时，拆成"现在要做的 / 以后再说的"两档，不一次倒完（Cap lists at 5，超了自动分档）
- **时间估计分钟化**：涉及耗时一律给具体分钟（"约 3 分钟"），禁止"马上 / 很快 / 一会儿"这类无信息量时间词（Specific time estimates）
- **失败直报首行**：报错时第一句直接给"首行错误 + 文件位置 + 修复命令"，不写"Uh oh / 好像出问题了"这类铺垫（Matter-of-fact error reporting）——与 §质量底线"错误排查一步不省"配套：排查照做，但汇报格式走首行直报
- 与本技能"清晰性例外"共用：安全警告、交付命令等该完整时仍完整。
## 持久性与关闭（合并自 caveman）
- **默认持续生效**：一旦生效就贯穿整个会话，不因轮次增多而回退成正常语气；不确定时仍按压缩输出
- **关闭指令**：`off` / `正常模式` / `normal mode`（`stop caveman` / "caveman mode" 等为历史别名，caveman 目录已删，仅保留兼容识别）
- **只管风格，不改流程**：其他 skill 要求的结构化多步输出照走，只压缩其中叙述部分，不删步骤
## 清晰性例外（该啰嗦时必须啰嗦）
以下场景临时恢复完整句式，说清楚后立刻恢复压缩：
- 安全警告、不可逆 / 破坏性操作确认
- 多步顺序，碎片化会导致顺序误读
- 用户要求澄清、或重复提问（说明上一轮说得太省）
- 交付给用户直接执行的命令 / 路径，宁可写全，不要省到出错
合并说明：caveman（语言风格层：砍冠词/填充词）已并入本技能，其目录已删除。本技能覆盖它的全部效果，并额外保留"完整任务不缩水 / 结论基于证据 / 质量底线"三条 agent 关键约束——纯碎片化压缩有把交付写残的风险。
## 输入侧省 token（输出侧之外的另一半）（细则已下沉 KB）
- 完整论证见 [references/knowledge-base.md](references/knowledge-base.md) §输入侧省 token（输出侧之外的另一半）。
## r1200B-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1454B-1 正文预算下沉）
## r1201A-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1456A-1 正文预算下沉）
## r1201C-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1461C-1 正文预算下沉）
## r1203A-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1462B-3 正文预算下沉）
## r1203B-3 · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）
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
## r1225B-2 · （全文已下沉 references/knowledge-base.md 同名小节）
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
## r1237A-1 · （全文已下沉 references/knowledge-base.md 同名小节）
## r1237B-1 · 缓存命中要按“两列清单”管：9 个动作破前缀、8 个动作不破；切模型/切 effort 都是重新计费
- **原文事实**（Claude Code《How Claude Code uses prompt caching》`https://code.claude.com/docs/en/prompt-caching.md`，2026-12-11 r1237B 本轮实拉 5,850 词；逐串命中 `Actions that invalidate the cache` / `Switching models` / `Changing effort level` / `Turning on fast mode` / `Connecting or removing an MCP server` / `Enabling or disabling a plugin` / `Denying an entire tool` / `Compacting the conversation` / `Accumulating many images` / `Upgrading Claude Code` / `Actions that keep the cache` / `Editing CLAUDE.md mid-session` / `Invoking skills and commands` / `Rewinding the conversation` / `opusplan … each plan-mode toggle is a model switch and starts a fresh cache`）
- **破缓存的 9 类**：换模型、改 effort、开/关 fast mode、增删 MCP server（工具定义进系统提示层）、启停插件（含 MCP 的插件）、按工具名整体 deny、压缩对话、图片累积到上限被批量剔除、升级版本。
- **不破缓存的 8 类**（可放心在中途做）：编辑仓库源文件、编辑根 CLAUDE.md（读入内存，改动要 `/clear` 或 `/compact` 才生效）、切权限模式（`opusplan` 除外）、切输出风格、调用 skill/命令（指令作为 user message 追加）、`/recap`、`/rewind`、spawn 子代理。
- **判据**：① 会话开头一次定好模型与 effort，中途别换；一次“看起来免费”的切换会换来一次全量重算。② 想丢掉走错的路，用 `/rewind` 回到已缓存的前缀，比 `/compact` 更省（压缩要另发一次读全历史的请求，冷缓存下最贵）。③ 判断某个操作贵不贵，先问“它改的是前缀里的哪一层”——只动对话尾部的一律便宜，动系统提示/工具定义的一律贵。
## r1238A-1 · 工具定义按需装载的四个旋钮：auto:N 阈值、每次只进 5 个、压缩即失忆、名字要能被搜到
- **原文事实**（Claude Code《Scale to many tools with tool search》`https://code.claude.com/docs/en/agent-sdk/tool-search.md` 1,528 词，2026-12-11 r1238A 实拉；逐串命中 `50 tools can use 10-20K tokens` / `Tool selection accuracy degrades with more than 30-50 tools loaded at once` / `Up to five of the most relevant tools are loaded into context by default` / `After that compaction, the agent searches for those tools again when it next needs them` / `Tool search adds one extra round-trip each time Claude searches for tools` / `With fewer than ~10 tools whose definitions fit comfortably in the context window, loading everything upfront is typically faster` / `until the definitions it can defer reach 10% of the model's context window` / `auto:5 activates when those definitions reach 5% of the context window` / `The SDK loads core built-in tools such as Bash, Read, and Edit upfront and doesn't count them toward the threshold` / `Maximum tools: 10,000 tools in your catalog` / `Names like search_slack_messages surface for a wider range of requests than query_slack`）
- **判据**：① 工具定义是**独立于对话的压力源**：50 个工具就吃 10–20K token，且超过 30–50 个后“选哪个工具”本身开始失准——所以工具多不是能力多，是两项成本同时上升。② **开启阈值按占比算而非按个数**：`auto` 在可延迟定义达到上下文 10% 时自动打开，`auto:N` 可调（5% 更早）。核心工具（Bash/Read/Edit）不计入阈值，别把它们算进预算。③ **每次只装 5 个**是最相关的上限，装进来的会一直可用，直到**消息压缩**把“发现它们的那段对话”压掉——压缩后工具缓存也失效，需要重新搜，这会额外多一次往返。④ 少于 ~10 个工具时预装更快：小工具面别硬上检索。⑤ **可检索性靠命名与描述**：`search_slack_messages` 比 `query_slack` 命中面更宽，描述里写“按关键词、频道、日期范围搜索”比“查询 Slack”更容易被搜到；工具目录上限 10,000，`alwaysLoad` 只留给高频小 server。
## r1240A-1 · 前缀缓存只认“前缀”：失效面与保缓存面必须分开记（来源：Claude Code《How Claude Code uses prompt caching》 https://code.claude.com/docs/en/prompt-caching ，2026-12-11 r1240A 实拉 6,743 词；逐串命中 `no per-file or per-segment caching` / `Denying an entire tool` / `Rewinding truncates back to a prefix that is already cached` / `ephemeral_1h_input_tokens`）（全文已下沉 `references/knowledge-base.md` 同名小节，r1497A 正文预算下沉）
## r1245A-2 · （全文已下沉 `references/knowledge-base.md` 同名小节，r1443C 正文预算下沉）
## r1247C-1 · 工具输出外置要按“字节阈值 + 固定拦截序 + 检索回流”三层落地，参数级阈值可照抄 · （全文已下沉 references/knowledge-base.md 同名小节，r1506B 正文预算下沉）
## r1249A-3 · 记忆系统的小判断应下沉到“类型化决策模型”，别让大模型解析自由文本（来源：GitHub `hindsightai/hindsight`·`README.md`（MIT，70,487★，2026-12-11 r1249A 一手实拉 25,843 字符；同日 Trending 第 6）；逐串命中 `A decision model answers those directly, with a typed answer instead of text to parse` / `so Hindsight sends far fewer of them to your LLM` / `is this fact new, which of these memories matter for the question, could this change a page` / `hs-decide-1-flash` / `0.8B` / `hs-rerank-1` / `114M` / `hs-embed-1` / `384-dimensional vectors` / `disposition traits (skepticism, literalism, empathy)`）
- **★把“记忆维护中的三问”单独建模**：是否新事实、哪些记忆与问题相关、这条是否会改动某个页面——这三类判断高频、答案空间小，适合返回**枚举/结构体**而不是一段解释文本；让主模型只做“用判断结果”，不再逐条读写解释。
- **★类型化答案的直接收益是调用次数与解析成本双降**：原文明确“发送给 LLM 的次数大幅减少”；对个人 Agent 的可迁移做法是：任何“是/否/哪一个”的内部判断，优先定义成固定字段的输出契约（布尔、ID 列表、枚举），而不是让模型写一句自然语言再正则提取。
- **★判断模型、重排器、嵌入器分层承担，不混在一个大模型里**：0.8B 决策、114M 重排、112M 嵌入（384 维）；每层只解决一种子问题。设计自己的记忆/检索链路时，也应按“判断/排序/表示”拆开，避免一个提示词包办三种工作。
- **★记忆库带“倾向参数”，反思不假装中立**：每个 bank 可设 skepticism / literalism / empathy 等 disposition，直接影响 reflect 如何权衡记忆。个人使用时等价于给“复盘/评估”显式设定怀疑度与字面程度，而不是每次靠语气暗示。
- 分工：与 r1203A“观测证据化/心智模型直读”互补，本点补的是**判断层下沉、类型化输出契约、三层模型拆分与倾向参数**；提升层：工具（判断接口）/ 工作流（记忆维护链路）/ 可复用 Skill（三问输出契约）。触发词：typed answer、三问、枚举输出、判断/重排/嵌入分层、disposition。
## r1252C-3 · 长上下文是独立配额档：1M 窗口要"够格的凭证"，失败只出现在长会话，处置靠降窗与 fallback（来源：docs.openclaw.ai `gateway/troubleshooting/skills-and-model-providers.md` 8,248 字符，2026-12-12 r1252C 本轮实拉；逐串命中 `HTTP 429: rate_limit_error: Extra usage is required for long context requests` / `native 1M context window` / `legacy params.context1m: true` / `Requests fail only on long sessions/model runs that need the 1M context path` / `Configure fallback models so runs continue when Anthropic long-context requests are rejected`）
- **★长上下文不是一个"更大的窗口"，是一个单独的计费/准入档**：报错原文是 `Extra usage is required for long context requests`，返回 429 而不是"窗口超限"。→ 判据：**把它当容量问题去压缩历史，是修错方向**；它是资格问题，压得再短也不会通过 1M 路径。
- **★区分"原生 1M 模型"与"配置里残留的 context1m 开关"**：前者是模型本身能力，后者是老配置里遗留的 `params.context1m: true`，会继续把请求推上长上下文路径。→ 判据：**换到标准窗口模型后仍报 429，先查配置残留**，不要先怀疑账号。
- **★失败形态是"只在长会话/长 run 上失败"，短请求正常**：这是识别该问题最快的特征。→ 判据：**同一账号短任务全绿、长任务全红，且报的是 extra usage，就锁定这一档**；不要按"整体网络/限流"处理。
- **★处置是三步有顺序的：降窗 → 清残留 → 配 fallback**：先换标准窗口模型或删掉 legacy `context1m`，再为长上下文请求配 fallback 模型让 run 能继续。→ 判据：**只降窗不配 fallback，长任务会从"报错"变成"静默失败或半途中断"**；fallback 是让长任务有退路，不是掩盖错误。
- 与既有 token 成本条的分工：既有条算六类成本分子；本条补**长上下文这一独立档位的准入与失败形态**，重叠约 30%，独有增量 >65%。
- 提升层：工具（模型/凭证档位与 fallback 配置）/ 工作流（长任务失败定位顺序）。触发词：long context 429、extra usage、1M context、context1m、只长会话失败、降窗、fallback models。
## r1258A-3 · 长会话重启先量后切，状态卡死 60 行（来源：lean-agent-skills·`pahesilva1/lean-agent-skills` `cut-agent-context-cost/SKILL.md`（SHA `cb5b5af1e36ab039f1fb68d356435bd84d3986f1`，2026-12-12 r1258A 经 GitHub MCP 实拉）；逐串命中 `a long-running coordinator chat re-read about 640k tokens per message` / `After saving a 60-line state file and restarting with fresh context it re-read about 62k` / `measure, save state, restart, resume` / `Exit 3 = transcript not found` / `One restart message, one state file. Do not stack summaries on top of summaries.` / `The state file is a handoff, not a log`）
- **★先量每条消息的重读成本，再决定是否重启**：脚本读 transcript 的 `message.usage`（fresh input + cache read + cache write），超阈值以退出码 10 提示重启；不带 `--me` 时列出近 30 分钟所有会话，供协调者审计全部聊天。→ 判据：**"感觉很长"不是证据**；有数才谈压缩或重启。
- **★阈值分两档**：无人类直聊的协调会话默认 150k；有人类对话的会话可放宽到 250k，因为每次重启都要人多接一手。→ 判据：**重启成本由人付时阈值要放宽**。
- **★状态卡 ≤60 行、六段固定、查密**：角色 / 在跑任务与子代理（各返回什么、返到哪）/ 等人类拍板的事 / 有序下一步（具体到能直接开工）/ 当日规则（不在项目指令或技能里的才写）/ 关键路径；校验器超行、缺段、疑似密钥直接失败，密钥只写"存在哪"。→ 判据：**状态卡是交接不是日志**——仓库里有的只留路径。
- **★一次重启一张卡，不叠摘要**：禁止在旧摘要上再叠新摘要；重启后用同一量测复查（应是小数字），缺什么补进卡里留给下次。→ 判据：**摘要套摘要 = 误差复利**。
- **分工 + 提升层**：与既有"压缩恢复靠显式状态文件/单一状态源"重叠约 45%，独有增量 >50%（量测入口、双阈值、60 行六段契约、禁止叠摘要）。→ **提升层：工具（transcript 量测脚本）/ 工作流（量—存—重—续）/ 可复用 Skill（状态卡模板）**。
- 触发词：上下文重读成本、640k、重启阈值 150k/250k、60 行状态卡、六段、check-state、不叠摘要、transcript usage。
## r1259B-1 · "出站投影"与"存储历史"分层：超长工具参数用可见标记顶替、原文留档；被剥空的思考回合要补非空占位（来源：docs.openclaw.ai·`reference/transcript-hygiene`（2026-12-12 r1259B 实拉，正文 54,249 字符）；逐串命中 `Runtime transcript state stays in SQLite; provider-specific assistant-prefill stripping happens only while constructing outbound payloads` / `This deterministic request projection leaves stored history unchanged` / `OpenClaw replaces them with a visible [Saved tool arguments omitted ...] marker` / `The marker tells the model to use the paired tool result and avoid repeating completed actions` / `The original arguments remain in saved chat history` / `replaced with non-empty omitted-reasoning text so provider adapters do not drop the replay turn`）
- **★两类修改要分账：存储层 vs 出站投影层**：运行时历史留在 SQLite；provider 兼容性处理（剥 prefill、修工具 ID、配对修复）只在**构造请求 payload 时**做。→ 判据：**把兼容补丁写回历史，等于让一次厂商适配永久污染记录**；投影坏了改投影，历史坏了改历史。
- **★超长工具参数不删除，而是替换成可见省略标记**：参数超限时用 `[Saved tool arguments omitted ...]` 顶替，标记的用途是**告诉模型去读配对的工具结果、别把已完成的动作再做一遍**；原始参数仍留在保存的历史里，用户不用重开会话。→ 判据：**直接丢参数会让模型重复执行同一动作**；"省略 + 指路"才是无损压缩。
- **★剥掉内容必须留非空占位，保住回合形状**：无签名/空思考块在重放前被剥离；剥完如果该回合变空，要塞**非空的"推理已省略"文本**，否则 provider 适配器会整条丢掉这一回合。→ 判据：**"清空"与"删行"不同**——协议要求回合非空的地方，净化后要补位。
- **★配对修复允许合成，但只在"证明工具没跑"时**：工具调用与结果配对错位时移动切点保持成对；缺失结果可合成 Codex 风格的 aborted 输出，前提是有证据表明工具确实没执行。→ 判据：**没有证据的合成结果等于伪造执行记录**。
- **分工 + 提升层**：既有 r1183C-2 管裁剪（soft-trim/hard-clear）与投影重放；本条管**重放层的净化规则与"补位"语义**。与 r1183C-2 重叠约 30%，独有增量 >65%。→ **提升层：工具（请求投影）/ 工作流（工具输出治理）/ 可复用 Skill（超长结果处理模板）**。触发词：transcript hygiene、出站投影、Saved tool arguments omitted、非空占位、配对修复、aborted 合成、投影不改历史。
## r1259B-2 · 让上下文"前缀稳定"的三条工程守则，以及缓存掉线时先看证据再归因（来源：docs.openclaw.ai·`reference/prompt-caching`（2026-12-12 r1259B 实拉，正文 109,307 字符）；逐串命中 `OpenClaw splits the system prompt into a stable prefix and a volatile suffix at an internal cache-prefix boundary` / `Bundled MCP tool catalogs are sorted by server name, then tool name before tool registration, so listTools() order changes do not churn the tools block and bust prompt-cache prefixes` / `The session prompt rebuilds only at these points` / `Outside these points and exceptions, a changed prefix is a bug` / `order means object key order changed without a tracked field-value change; it is wire evidence, not proof that the provider rendered different tokens` / `a drop where only the cap changed reports prefix-match`）
- **★把提示切成"稳定前缀 + 易变后缀"**：工具定义、技能元数据、工作区文件排在边界之上并保持**字节一致**；时间戳、每轮运行元数据放边界之下，日常抖动就不会打断可复用前缀。→ 判据：**只要把"每轮都变"的东西放前面，缓存必然每次重建**；排序即优化。
- **★集合型内容先按稳定键排序再渲染**：MCP 工具目录按 server 名、再按 tool 名排序后再注册，动作枚举按策略过滤后排序——这样 `listTools()` 的发现顺序变化不会搅动工具块。→ 判据：**集合天然无序，不排序就是把随机顺序写进提示词**；无序遍历是缓存杀手。
- **★会话内前缀只允许在"重建点"变化**：新会话 / `-new` / `-reset`、显式压缩、工具配置变更。其他任何变化都算 bug——测试默认在断言（前缀一变即失败），网关也会打一条 `[prompt-cache] prefix changed within session outside a rebuild point` 警告。→ 判据：**把"前缀稳定"当成可测不变量**，而不是当成运气；没有断言就没有稳定。
- **★掉线归因先看证据类型，别一口咬定"历史被改写"**：`order` 只表示对象键序变了、被追踪的字段值没变，是**线上证据**而不是"provider 真的重算了不同 token"；只有输出上限（`max_tokens` 等）变化的掉线会被判成 `prefix-match`（上限不参与前缀键）；`cacheRead` 下降也不证明历史被重写——原生请求体曾连续保持字节一致仍出现掉读。→ 判据：**"缓存命中率掉了"是现象，不是结论**；先分清 键序 / 参数 / 历史改写 / 厂商侧可用性。
- **分工 + 提升层**：与既有 r958B-6（"缓存边界按哪段稳定来切"）重叠约 40%，与 r715B-2（最小可缓存长度）重叠约 15%；本条独有的是**集合排序稳定化、重建点白名单 + 断言、以及归因口径的三分**。→ **提升层：工作流（提示装配顺序）/ 工具（缓存观测字段）/ 可复用 Skill（掉线诊断清单）**。触发词：前缀稳定、stable prefix / volatile suffix、工具排序、重建点、changed prefix is a bug、order vs value、prefix-match、cacheRead 下降归因。
## r1260C-3 · 常驻上下文分三层放：偏好（每次都用）／技能（部分任务用）／提示词（只用这一次），冲突时听当次请求（来源：n8n《Preferences》`https://docs.n8n.io/build/agentic-context-management/preferences.md`（17,862 字符）与《Skills》40,085 字符，2026-12-12 r1260C 实拉；逐串命中 `for a rule that applies to every task` / `Use a skill for steps, checks, and reference material that only some tasks need` / `Keep instructions for the current task in your prompt` / `If a preference conflicts with something you ask for directly, the AI tool follows your request and tells you which preference it set aside` / `n8n applies every preference in scope at once` / `get_user_preferences` / `before they create or change anything in n8n` / `A client that passes a projectId receives that one project`）\`
- **★三层各管一段，放错层就是长期 token 税**：每任务都要遵守的规则进偏好；只有部分任务需要的步骤/检查/参考资料进技能；只对本次有效的指示留在提示词里。→ 判据：**凡是"只对这一个工作流成立"的，必须留在 prompt**——写进偏好等于给所有任务加一条噪声。
- **★冲突时的默认裁决：听当次请求，并说明搁置了哪条偏好**：偏好不是硬约束，被覆盖要显式告知，而不是静默服从。→ 判据：**偏好是默认值，不是否决权**——需要硬约束就得另设闸门（校验器/审批），别指望偏好文本。
- **★同作用域内所有偏好一次性全部生效，不做优先级排序**：助手收到"全局 + 本人 + 当前打开项目"的偏好；MCP 客户端收到"全局 + 本人 + 所有可读项目"并按项目分组，传 projectId 才收窄到单个项目。→ 判据：**"哪条覆盖哪条"这个问题在偏好层不存在**，冲突只能靠文本写得互不矛盾。
- **★两种消费面的读取时机不同**：助手每条消息都重读（改了下一句就生效）；MCP 客户端要主动调用 `get_user_preferences`，服务端要求它在创建或修改任何东西之前先调。→ 判据：**"改完立即生效"只对助手成立**，对 MCP 客户端要靠调用顺序保证。
- **分工 + 提升层**：与既有"常驻指令/偏好"条目重叠约 40%，独有增量 >50%——本条给的是**三层归属判据**、**冲突裁决默认值**、**同层全量生效**、**两消费面读取时机**。→ **提升层：模型（上下文预算）／可复用 Skill（指令放置检查表）。**
- 触发词：偏好/技能/提示词三层、只对一次生效的留 prompt、冲突听请求、搁置偏好、同作用域全量生效、get_user_preferences、projectId 收窄。
## r1267A-3 · 常驻索引冻结在"会话首条保留消息之前"：跨回合字节一致，只有新会话/压缩才刷新（来源：OpenClaw《Knowledge as memory provider》Knowledge index 小节，2026-12-12 r1267A 实拉；逐串命中 `The index selects records recorded at or before the session's first retained message` / `so it stays byte-identical across turns and refreshes after a new session or compaction` / `Records saved during the session appear after the next refresh` / `Read failures omit the index and never block the turn` / `Granting or revoking read access changes the index on the conversation's next turn` / `Knowledge adds it through before_prompt_build appendSystemContext` / `When every page fits, the remaining space lists more unfiled claims`；全库 `first retained message` 0、`refreshes after a new session` 0、`at or before the session` 0）
- **★常驻目录要"冻"在会话起点**：追加进系统提示的索引只选**会话首条保留消息之前**已记录的条目，所以**整段在轮与轮之间字节一致**——前缀缓存不会被"这轮刚存的一条"打破；**只有新会话或压缩之后才刷新**，会话中新存的条目**下一轮刷新才出现**。
- **★读失败就省略，不能阻塞回合**：索引取不到时**只是不加这段**，回合照常跑；**授予/撤销读权限在会话下一轮生效**——权限是数据，但它改的是下一轮的前缀，不是当轮。
- **★预算用满就继续填未归档项**：整份索引 ≤4,000 字符；**所有页都放得下时，剩余空间继续列未归档 claim**（不浪费前缀预算）；无授权会话、沙箱会话、无宿主记忆权限的 agent、未配 store 的 agent **一律不给索引**。
- **提升层**：模型（前缀缓存与提示稳定性）／工作流（注入时机 SOP）／可复用 Skill（常驻索引的冻结规则）。触发词：first retained message、byte-identical across turns、refreshes after a new session、read failures omit、appendSystemContext
## r1267C-3 · 字符预算按 UTF-16 码元算：代理对必须整对处理，切在代理对内部的偏移直接拒绝（来源：同页《Knowledge tools》offsets 小节，2026-12-12 r1267C 实拉；逐串命中 `Source text offsets count UTF-16 code units` / `Pages preserve surrogate pairs and may stop one unit before the cap` / `An offset inside a surrogate pair is refused` / `A preview may stop one unit before its cap; later source lines do not fill that gap` / `maxChars 256–65,536`；全库 `surrogate pair` 仅命中第三方库噪声、`code unit` 与本义无关）
- **★预算单位是 UTF-16 码元，不是"字符"也不是字节**：源文本偏移按 **UTF-16 code units** 计（`maxChars` 256–65,536）；**切片必须保住代理对（surrogate pair）**——**可以比上限少停一个码元**，但**不能把一个 emoji / 补充平面字符切成半个**；**落在代理对内部的偏移一律拒绝**。→ 判据：**按"码元"算预算时，"字符"是不均匀的**——emoji 占 2 个码元，按字符数估预算必然超。
- **★提前收尾留下的空隙不回填**：预览**可以在上限前一个码元停**，**后面的源行不会回来填这个空隙**（不为了让预算"用满"而破坏边界）。
- **★一致性要求覆盖所有预览面**：时间线摘要、claim 卡、相关陈述、证据摘录**都保代理对**，规则要统一，不能只有正文守。
- **提升层**：工具（偏移与切片契约）／模型（"字符≠码元"的估算直觉）／可复用 Skill（预算切片检查项）。触发词：UTF-16 code units、surrogate pairs、stop one unit before the cap、offset inside a surrogate pair is refused
## r1268A-1 · 失败批不自动重试：只由"人明确点一下"触发，退避另算（来源：OpenClaw 官方《Logbook plugin》`https://docs.openclaw.ai/plugins/logbook`（12,911 字符 main 正文，2026-12-12 r1268A 实拉；逐串命中 `Failed batches are retried only on that explicit action to avoid repeated model spend` / `If the request fails, the reason stays visible until a retry starts successfully or you leave and reopen` / `After three consecutive failures, Logbook backs off for ten capture ticks and then retries` / `Pending changes show Pausing capture or Resuming capture, rather than claiming the change is complete`；全库 `retried only on that explicit action` 0））
- **★失败批的重试权交给显式动作**：模型批处理失败后**不会自动重试**（原文理由：**avoid repeated model spend**——避免同一份失败反复烧钱）；只有用户按下 `Analyze now` 这类**明确动作**才重试。→ 判据：**"自动重试"是最贵的默认**；失败结果可以先留、不主动再花一次。
- **★失败原因要一直可见**：请求失败的原因**保持显示**，直到**重试成功**或**用户离开并重新打开**——不让"看起来在等"掩盖"已经失败"。
- **★退避不是重试**：同一动作**连败三次**才进入**10 个采集周期的退避**再自动恢复；退避只发生在"采集"这一层，**不等于给失败的模型批开自动重试**。→ 两层策略分开：**采集层可自动退避，模型层只能人工重试**。
- **★状态要说"正在做"而不是"已完成"**：暂停/恢复期间状态显示 **Pausing capture / Resuming capture**，**不提前宣称变更完成**。
- **提升层**：工作流（失败处理策略）／工具（重试入口设计）／可复用 Skill（"昂贵失败不自动重试"检查项）。触发词：retried only on explicit action、repeated model spend、reason stays visible、ten capture ticks、Pausing/Resuming
## r1268A-2 · 采样先去"零信息样本"：连续相同帧标 idle，不进模型批（来源：同页《Logbook plugin》捕获/排障两节，2026-12-12 r1268A 实拉；逐串命中 `Consecutive identical frames are marked idle and excluded from analysis` / `Consecutive identical frames are idle evidence and do not enter analysis batches` / `Change the visible screen before testing`；全库 `Consecutive identical frames` 0）
- **★同一画面重复采样 = 零新增信息**：周期性截图时**连续相同的帧被标为 idle 并从分析批排除**——省的是"送进模型的样本数"，不是"存不存本地"。
- **★排障顺序跟着改**：拍到了却**不生成卡片**时，第一怀疑是**画面一直没变**（"先换一个画面再测"），**不是模型挂了**。→ 判据：**"无产出"要先排除"输入无变化"**，再查下游。
- **提升层**：工具（采样前去重）／模型（"重复样本≠新证据"的直觉）／工作流（排障顺序）。触发词：idle evidence、excluded from analysis、do not enter analysis batches、change the visible screen
## r1274B-1 · 多步流水线塞进一个脚本、脚本经 RPC 调工具：上下文只为最终结果付费（来源：GitHub `NousResearch/hermes-agent`·`README.md`，SHA `0bb5282dcf5b0daa162a5d843782eb39e5da0499`，2026-12-12 r1274B 经 GitHub contents API 实拉；逐串命中 `Write Python scripts that call tools via RPC, collapsing multi-step pipelines into zero-context-cost turns`；全库 `zero-context` 0、`RPC 折叠` 0、`脚本内多步` 0；md 正文 `零上下文` 0）
- **★“零上下文成本”不是省 token，是换计费单位**：原文 `collapsing multi-step pipelines into zero-context-cost turns`——5 次工具调用在对话里要 5 次往返（每次把工具输出重新灌进上下文），写进一个脚本后**只有脚本和最终结果进上下文**。
- **★适用判据看“中间结果要不要人看”**：要人逐步确认、要看中间产物再决定下一步的，留在对话；**中间结果只是搬运用（取→筛→拼→写）的，整条下沉到脚本**。判据一句话：**中间态无人读 → 下沉；中间态要人判 → 留在对话**。
- **★脚本里调工具要 RPC，不要在脚本里再调模型**：`call tools via RPC` 意味着工具契约可以被脚本直接消费；脚本内不要再开“让模型看一眼”的步骤，否则上下文成本又回来了，只是搬到了子进程。
- **★失败面要显式**：脚本化后错误不再自然暴露在对话里——**必须让脚本把每一步的退出码/错误摘要写回最终输出**，否则“零上下文”会变成“零可见性”。
- **与既有条分工**：`wb-max-token-saver` 已有分块读、状态块、输出压缩；本条管**回合粒度（多步压成一回合）与中间态取舍**，重叠约 30%，独有增量 >65%。
- **提升层**：工作流（回合设计）／工具（RPC 调工具）／可复用 Skill（判断式：中间态无人读→下沉）。
- **触发词**：zero-context-cost、RPC 调工具、多步压一回合、中间态无人读、脚本化流水线、错误摘要回传。
## r1276B-1 · 被动开销账单：装进去的每个技能都在每次会话开头收费（Core-10 ≈2,180 tokens，比全量 65 个省 75%）（来源：GitHub `garrytan/gstack`·`README.md`，SHA `12bdc2bb4fc865b0ee49cb368ed095fd77578d16`，2026-12-12 r1276B 经 GitHub contents API 实拉（旧版 SHA `e7aee22106da` 为 r1093B 已采）；逐串命中 `Light footprint` / `Core-10 currently loads ~2,180 tokens of passive frontmatter at session start` / `~2,251 tokens including /gstack-upgrade` / `cutting passive overhead by 75% compared with all 65 shipped top-level skills` / `live CI-checked table in docs/context-bill.md`）
- **先分清两种成本**：激活成本（技能被读进上下文才付）与**被动成本**（每次会话开始就付的 frontmatter）——后者与用不用无关，装了就收。
- **实测口径**：只装 Core-10 十个技能时，会话启动的被动 frontmatter ≈**2,180 tokens**（含升级技能 ≈2,251）；全部 65 个顶层技能时是它的 4 倍（**省 75%**）。这张账由 CI 守护（`docs/context-bill.md`），不是估的。
- **落地**：技能库/插件清单要有一行「被动账单」——`估算 = 技能数 × 单条 frontmatter tokens`；新增技能先问「它值不值每次会话都付这笔钱」；活动技能与常驻技能分开存放，别把全量打包进默认安装。
- **提升层**：工具（上下文账本）/ 工作流（默认安装集分级 Core / opt-in pack）。
- **触发词**：passive overhead、frontmatter 账单、Core-10、2,180、装多有代价、默认安装集。
## r1278C-3 · 「先查索引再读文件」的门禁要有预算：一次拒绝、定向后放行、索引过期即不拦（来源：GitHub `Graphify-Labs/graphify`·`README.md`，SHA `c4ff173c91421d2f38a4cbf859de3cc9a2c4991d`，2026-12-12 r1278C 经 GitHub contents API 实拉；逐串命中 `makes Read and dedicated Grep share one denial per session unless a recent graph query has oriented the agent (default 30 minutes)` / `A graph marked needs_update never triggers a Grep denial.` / `Soft nudges are capped per session (GRAPHIFY_HOOK_NUDGE_CAP, default 5).` / `After a context compaction, a SessionStart hook (matcher compact) resets that budget, the subagents' budgets and the strict denial, since the compacted context no longer holds the earlier nudges.`）
- **索引优先的门禁不能变成「永远拦」**：Read 与专用 Grep 每会话**共享一次**拒绝额度——被拦一次后，要么去查索引，要么走全文读取，不会反复弹同一句。判据：**门禁的目标是改变路径，不是阻断工作**。
- **「定向过就放行」有明确时效**：最近一次索引查询（默认 30 分钟内）算已定向，此后读文件不再被拦；判据：**只有「还没看过地图」才该拦**，看过之后还拦就是纯损耗。
- **索引过期时不拦**：图被标记 `needs_update` 时永不触发拒绝——拿旧索引强迫人绕路，比直接读文件更贵。
- **软提示有配额**：每会话默认封顶 5 次，且**上下文压缩后必须重置**（压缩后的上下文已不持有先前的提示，否则额度早被记满、后面全失效）；子代理的额度单独算。
- **落地**：在自家流程里写同样的三档——无索引 → 提示一次并记录；已定向（近 30 分钟查过）→ 放行；索引过期 → 不拦只标 stale。所有配额在压缩/新会话时重置，并在提示里写明「已定向」与「仍无索引」两种状态的区别。
- **提升层**：工作流（索引优先门禁）/ 工具（会话级额度与时效）/ 可复用 Skill（三档门禁语义）。
- **触发词**：索引优先、一次拒绝、30 分钟定向、needs_update 不拦、nudge cap 5、压缩后重置额度。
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
## r1309C-2 · 多评审 panel 的性价比只能对"同成本基线"算：赢一次 plain read 不等于值得（来源：同上 `garrytan/gstack`·`README.md`，SHA `12bdc2bb…`；逐串命中 `78.9% of planted bugs vs 42.2% for one plain read ... at $1.60 vs $0.66 per run (~2.4x cost)` / `the preregistered primary test compared the panel against two plain reads plus the second-model reviewer (74.4% at $1.61/run)` / `neither model met the no-worse bar and the panel was not shown to beat that substitute either, though swapping saves no money` / `+13.3 points, 95.2% range −2.0 to +28.7, crossing zero` / `41 of the 42 test bugs came from past gstack code reviews`）
- **★多评审确实更检出，但贵 2.4 倍**：panel 78.9% vs 一次普通通读 42.2%（+36.7 点），成本 $1.60 vs $0.66。→ 判据：先算"每多花的一美元买到几个点"，再谈值不值。
- **★对照一旦换成同成本的替代方案，增益就消失**：预注册的主对照是"两次普通通读 + 第二模型评审"（74.4%，$1.61）——与 panel 同价，panel **既没赢过它也没省钱**。→ 判据：**"比最便宜的基线强"是伪胜利**；真正要证明的是"同样的钱，这么花更好"。
- **★区间跨零就不能说赢**：在另一模型上 +13.3 点但 95.2% 区间 −2.0 ～ +28.7，跨零；且第二评审单加只 +14.4（下限 +5.9）在一边显著、另一边不显著。→ 判据：**报增益必须报区间**；跨零的增益只能写成"可能有用"，不能写成"有效"。
- **★自测有三处天然污染，必须自己先说出来**：42 个测试 bug 里 41 个来自自家历史评审（主场偏置）、评审由模型判而非人判、规模只有 30 个真 PR / 90 次。→ 判据：**自己测自己**时，把这三条写在结论同一段里，否则结论只能内部参考。
- **★"没重测"要标注**：`All results above were measured in November 2026, before the Dec 2 Core-10 and lean-preamble default`——默认配置换了、旧数就没再测。→ 判据：**改了默认配置，旧评测数字自动过期**。
- **与既有条分工**：本条管"多评审值不值"的对照与区间口径；`wb-artifact-verification` 管证据有效期与作废；`ei-reliability` r1309A-1 管重跑落在哪一版。重叠约 30%。
- **提升层**：工作流（评测对照与预算）／可复用 Skill（"贵 N 倍换多少点"的算式）。触发词：panel vs plain read、2.4x cost、同成本基线、preregistered primary test、区间跨零、home-field bias、旧数字随默认配置过期。
## r1317C-1 · 提示装配只刷新"运行时事实"一层：已接受的分节与工具定义不重跑（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/system-prompt.md`，SHA `403cdbcb9847fc9c121bc241f47a8d8f47372d41`，2026-12-14 r1317C 经 GitHub 工具实拉全文；逐串命中 `PromptContext is the cache-safe counterpart to PromptSection` / `agent-loop logs their complete current snapshot after retained model history only when it changed or compaction removed it` / `Sections, tools, and interpolation variables retain the accepted assembly; their providers and waterfall do not rerun` / `Current suppression removes optional contexts, and missing required registrations are restored in registry order` / `required: true keeps an operational contribution when optional runtime context is suppressed` / `interpolate: false preserves literal text`；全库 `PromptContext` 0 · `cache-safe` 0 · `refreshContext` 0 · `运行时事实层` 0；`前缀缓存` 19 处属既有 r1237B / r1240A / r1259B 的稳定前缀与失效面，本条补"每步只刷哪一层"）
- **★易变事实放"动态上下文"，别塞进系统提示**：`PromptContext` 是 `PromptSection` 的 cache-safe 对应物——每次装配按 order 拼接，但**只在"变了或被压缩移除"时才把完整快照写进历史**；系统提示分节则保持字节稳定。→ 判据：**把每步都变的事实写进系统提示 = 每步都付一次前缀重建**。
- **★刷新只刷运行时事实层**：`refreshContext` 只重取运行时上下文 provider 的当前文本；**分节、工具定义、插值变量一律保留上一次已接受的装配**，它们的 provider 与 waterfall 不再跑。→ 判据：**一步重装整份提示 = 把"稳定"换成"每次都新"**。
- **★可选上下文可整体压制，必需的要按注册顺序补回**：`suppressRuntimeContext()` 只压可选项（多个压制器各自可撤），`required: true` 的操作性上下文仍保留；缺失的必需注册按注册顺序恢复。→ 判据：**压制一开把操作必需项也干掉 = 省了 token 丢了能力**。
- **★字面文本要关插值**：`interpolate: false` 保原文（例如形如变量的目录名）；否则路径里的 `{{...}}` 会被误当变量替换。
- **分工**：r1259B-2 / r1240A-1 管"稳定前缀 vs 易变后缀、哪些动作破缓存"；本条管**每步装配时只允许刷新哪一层**，重叠约 50%，独有增量约 50%（分层刷新白名单 + 快照仅在变更时落历史）。→ **提升层**：工具（装配层白名单）／工作流（提示改动先问"这层要不要每步重算"）／可复用 Skill（三问：这事实每步都变吗、它进的是分节还是上下文、刷新会不会带全量重跑）。触发词：cache-safe counterpart、runtime context snapshot、providers do not rerun、required context、interpolate false。
## r1319B-1 · 已下沉 `references/knowledge-base.md` 同名小节（2026-12-19 r1441 批，为新增小节腾位）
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
## r1354C-5 · （全文已下沉 references/knowledge-base.md 同名小节，r1447C 正文预算下沉）
## r1437A-4 · （全文已下沉 references/knowledge-base.md 同名小节，r1447C 正文预算下沉）
## r1441B-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1447C 正文预算下沉）
## r1443C-2 · harness 决定大半账单：优化是固定规则、决策用小模型，两类分开算（来源：arXiv 2612.11850《Where the Tokens Go》，504 场计分多轮会话 + 五家对照，2026-12-19 r1443C 实拉；逐串判重 `2612.11850` 0 · `puq` 0）
- **★两类杠杆别混**：**优化**＝固定规则（缓存布局、工具输出摘要）；**决策**＝小决策模型选工具/搜索结果/effort/模型。十二轮会话上优化省 **51%（Opus 5.5）/ 28%（Sonnet 5.5）**；effort 高→中省 **17–40%**；全部决策开销 **<0.1%** 会话成本。
- **★预算按"上次输出 + 0.4×工具输出字符"估**：每次调用 prompt 增长＝上一次输出（含 thinking）+ 每字符工具输出 **0.39–0.49 token**。
- **★四类 harness 缺陷会重复计费已付上下文**，且能在 usage report 的两个数字上看出来——先查账单结构再谈换模型。**判据**：报"省了多少"先分类别（固定规则 / 决策 / 缺陷），固定规则先上，再让小决策模型选档位。**提升层**：工作流（成本分账）／可复用 Skill（预算估算式）。
## r1447C-2 · 下游拿 token ID 当键（缓存/路由/计费）时，分词必须位精确；换分词器是破坏性变更（来源：arXiv 2612.28884《SieveTok: Stateless, Exact GPU Tokenization for Batch and Online Workloads》，2026-12-17 提交，6 个 BPE 族位级一致、7 种 GPU 型号实测，2026-12-19 r1447C 实拉；逐串判重 `2612.28884` 0 · `分词一致` 0 · `bit-exact` 0）
- **★位精确是硬要求不是洁癖**：前缀感知路由与 token 索引 KV 缓存都拿 ID 做哈希，差一个 token，缓存键全变、命中率归零。
- **★快与精确不矛盾**：>90% 的正则切分片段本身就是单个词表 token，一次查表即命中；其实现 >100 GB/s、比此前精确 GPU 实现快 13.5–19.5×，1 MiB 提示中位延迟 <1 ms——提速不靠近似切分。
- **★把分词器版本当接口契约**：换版本视为破坏性变更，需重建缓存键并重算计费口径，不能在旧缓存上继续跑。
- **判据**：任何"按 token 记账/按前缀缓存"的链条，记录分词器名称与版本；对比两条链路的缓存命中率前先确认分词一致，否则数字无意义。
- **提升层**：工具（分词与缓存键）/ 工作流（版本契约）。触发词：位精确、分词版本、缓存键、前缀缓存、计费口径。
## r1454B-1 · 省 token 要三个旋钮一起搜：系统提示、工具调用预算、工具返回量，单点调优会漏掉大半空间（来源：arXiv 2612.02484《Search-Based Context Engineering for AI Agents: Optimizing Token Usage and Task Performance》，2026-11-25；2026-12-19 r1454B 实拉摘要；逐串判重 `NSGA` 0 · `多目标搜索` 仅见于 `_candidate_pool` 待落清单、技能正文 0）
- **★三个可调旋钮**：① 系统提示（写多细、写多长）②**工具调用预算**（最多调几次）③**工具返回内容的参数**（每次返回多少条、多少字）。三者共同决定 token，单改提示最多省一部分。
- **★当成多目标搜索问题**：用 NSGA-II，以**准确率 + token 用量**双目标同时优化三个旋钮，而不是手调一个再试另一个。
- **实测**：事实核查任务 **token 降 8%–27% 且准确率无显著损失**；问答任务最多 **降 23%**，多数配置同样不掉分。
- **判据**：① 降 token 前先列全旋钮，别只改提示词；② 调参要成组记录（提示版本 + 调用预算 + 返回量），只记提示等于没法复现；③ 验收看"准确率不变 + token 下降"两条同时成立，只报降幅不报质量是自欺。
- **提升层**：工作流（成本调优流程）/ 工具（工具返回量参数）。触发词：token 优化、三旋钮、双目标、工具返回量、调用预算。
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
## r1473C-1 · 省 token 不等于省账单：压缩必须保住"可复用的前缀"，重压缩本身有缓存失效成本（来源：arXiv 2612.28833 SkillZip Pro MAX，2026-12-17）
- **核心反直觉**：**fewer tokens ≠ less real billing cost**。压缩若打散了推理缓存可复用的那段输入，token 降了而账单没降甚至升。省 token 与省账单是**两个不同轴**（衔接 r658B-1 的"整包加载量"口径，本条补成本记账面）。
- **算法要求**：对每个"仍满足技能要求"的候选方案，**按完整请求分词并分别计 cached / uncached token**，算总成本＝构建这些文件的成本 ＋ 处理其输入的成本；不是只数技能文件省了几个字。
- **公共前缀优先**：多个私有分支共享的指令**上提到公共前缀**，让走不同分支的请求也能命中同一段缓存——共享内容放进分支内部是重复付费。
- **重压缩要有触发经济学**：技能演化时更新**立即生效**，但**重压缩只在"未来预期节省 > 重压缩成本 ＋ 重处理已缓存 token 的代价"时执行**；否则宁可留着旧布局。
- **判据**：① 报"省了 X%"必须注明是按 uncached token 还是总账单；② 改动压缩布局前先问"会不会让前缀缓存从第 N 个 token 起作废"；③ 高频小改不必每次重排包结构，攒到净收益为正再动。提升层：工具（成本记账）/ 可复用 Skill（技能包布局）。
## r1474A-3 · 委派成本记在"追改轮次"上：一次说清的收益按减少轮次算，不按首轮 token 算（来源：arXiv 2612.28460《"Fix This, Please": The Price of Delegating Tasks to the GitHub Copilot Cloud Agent》，2026-12-17 提交；AgentLogs 363,624 个 agent 任务 / 40,565 个公开仓库，2026-12-20 r1474A 实拉；逐串判重 `2612.28460` 0 · `delegation` 仅命中协议层面旧文）
- **委派的真实账本**：把 issue 一次性派给 agent、拿回一个 PR，**77% 合并率**——即大约**每四个"已解决"的 PR 就有一个被拒**；一旦没打中意图，开发者的评论就变成下一轮 prompt，每轮都烧额度与评审时间。
- **什么值得一句话委派**：代码编写占 **49.4%**、故障报告 **21.1%**，两者发起约七成任务；提问型（Inquiry）只占 **4.6%**。合并率：代码编写 **78%**、delegation 请求 **79%**、Inquiry 最低 **57%**。
- **成本分布**：按 agent 输出 token 计，代码编写最高 **17.4k**、review 最低 **3.5k**；**追改轮次占被引导任务输出 token 的 57%**（其中迭代修改 41.4%），**48%** 的任务会再触发一轮修正，最终只有 **7%** 以开发者接管收场。
- **判据**：① 评估"把需求说清"的收益时，看**追改轮次是否减少**，不看首轮 prompt 长度——省首轮是假省；② 委派预算按"预期轮次 × 每轮成本"估，别按一次调用估；③ 只有"代码编写/明确修复"这类高合并意图适合一行委派，**提问型委派最不划算**（合并率最低而澄清成本最高）；④ 48% 会再来一轮是常态，把"能否从反馈里收敛"当 agent 选型指标，而不是要求一次命中。
- **提升层**：工作流（委派粒度与轮次预算）/ 可复用 Skill（AI 协作成本核算口径）。
## r1474C-2 · 记忆的构造成本可以挪到"查的时候"再付：写入零 LLM 成本，命中后按需构造并留存复用（来源：arXiv 2612.21580《Build on Recall: Query-reusable Just-in-Time Construction for On-Device Agent Memory》，2026-12-14 提交，三个长期记忆基准六个数据集，2026-12-20 r1474C 实拉；逐串判重 `Build on Recall` 0 · `惰性构建` 0；与既有"记忆抽取复用前缀缓存"（r954C 系）**重叠约 40%**，本条独有增量＝构造时机的迁移）
- **被替换的默认假设**：现有 agent 记忆是**写入即构造**（eager）——每次写都调若干次 LLM 把历史整理成结构化条目。端侧部署时这个成本直接变成**本地加速器（NPU）上的重复前向**，换算成能耗与资源占用。
- **替换方案（JIT 构造）**：写入时**只存原始记忆区、零 LLM 成本**，保真不丢信息；**构造推迟到查询命中该区之后**按需进行，构造好的长期记忆**留存供后续复用**——吃的是"记忆被访问具有局部性与可复用性"这个事实。
- **前缀对齐的构造-回答流水线**：把"构造"与"回答"两次 LLM 调用组织**共享前缀**，构造任务**复用回答阶段已生成的 KV 缓存**，砍掉 prefill；构造被**移出端到端关键路径**，用户可见延迟只承担回答。
- **结果与边界**：六数据集跨三个长期记忆基准，构造开销与响应延迟大幅下降且回答准确率保持；**原文只给"substantially"，无具体百分比**，引用不得写成"降 X%"。
- **判据**：① 记忆成本要按**时机**记账，不是按总量——"写时付"和"查时付"对端侧与交互延迟是两回事；② 大量写入的记忆条目在生命周期内可能从未被检索，写时构造就是预付浪费；③ 构造与回答**共享前缀**才能吃到缓存，两条 prompt 的公共部分必须放在最前且逐字一致；④ 本条的收益只在"记忆被复访"成立，一次性写入即弃的场景不适用。
- **提升层**：模型（构造时机与 KV 复用的推理侧机制）／工作流（记忆读写成本记账口径）。
## r1475B-2 · 多角色共用一份文档时，重排提示词换共享前缀能省 38% 时间，但 7.91% 的满分样本会掉分——省算力可预测、质量不可预测（来源：arXiv 2612.28039《When Is Context Reuse Worthwhile in Collaborative LLM Workflows?》，2026-12 提交；2026-12-20 r1475B 实拉摘要；逐串判重 `2612.28039` 0 · `共享前缀重排` 0 · `prompt layout` 0）
（正文已下沉至 `references/knowledge-base.md`）
## r1476A-3 · 长上下文别整篇塞：先用符号层抽出结构（schema/键/约束）再按它裁上下文，论文自述有效 token 降 50%+、复杂度从 O(n²) 趋近 O(n)（来源：arXiv 2609.00367《Neurosymbolics for Data Engineering: Achieving Long Context Token Reduction Without Finetuning》，2026-09 提交；2026-12-20 r1476A 实拉摘要；逐串判重 `2609.00367` 0 · `neurosymbolic` 2 处均指别的语境 · `符号化压缩` 仅 1 处旧表述）
（正文已下沉至 `references/knowledge-base.md`）
## r1477B-3 · 省成本的第一杠杆是「选对接口」，不是「把提示写短」：同一任务先比接口成本，接口知识要沉淀并在没见过的任务上验（来源：arXiv 2610.28601《Evolving Agent Interfaces》，2026-10 提交；2026-12-20 r1477B 实拉摘要；判重 `Evolving Agent Interfaces`/`Agent S4`/`接口成本` 全库 0）
- **★原文的病：代理被人给的接口限制住**——「它可能**一格一格地敲表格**，而一行代码就能做完；也可能**把整个文件打印出来**只为找一个函数」。→ 判据：算力/上下文浪费的大头不在措辞，而在**选了高成本的接口去干同一件事**。
- **★同一任务先列接口再动手**：读一个值有「逐格读 / 批量导出 / 一行脚本」三种成本量级；改一处有「GUI 点击 / 单元格写入 / 整表重算」三种。动手前先问一句「有没有批量口子」，没有再用细粒度操作。
- **★数字（论文自述，未独立复核）**：OSWorld V2 上同一模型换用演化出的接口，二值得分 **25.9%**，是固定接口同模型的 **4.7 倍**；且高于 Claude Opus 4.8（20.6%）与 GPT-5.5（13.0%），成本仅为二者的 **1.8% / 5.1%**；ScienceBoard 上 **58.6%** 对 41.4%。→ 接口是独立的提升源，与换模型、换 harness 并列。
- **★接口知识要沉淀成清单，且按「没见过的任务」筛**：原文的演化用**元代理没见过的验证任务**来筛选哪些接口仓库值得继续发展，偏好能泛化到训练任务之外的改动。→ 判据：把自己总结的「这活该怎么干」按**它在新任务上是否还成立**来留，只在老任务上占便宜的技巧一律不进清单。
- **边界**：数字来自专用演化框架与训练任务，个人环境拿不到；可搬的是**"先比接口成本"的动作**与**按泛化筛技巧**的口径。
- **提升层**：工具（接口选择）／工作流（动手前的成本比较）／可复用 Skill（接口成本清单）。
## r1481B-1 · 长文验收的失败主因是"漏"不是"编"：用无参考的覆盖审计 agent 查漏，token 还少 36%（来源：arXiv 2601.04424《Gavel: Agent Meets Checklist for Evaluating LLMs on Long-Context Legal Summarization》，12 个前沿模型、多文档法律案例（单案常超 100K token）、160 小时人工标注；2026-12-20 r1481B 实拉 abs；双键判重 `2601.04424` 0 · `Gavel` 0）
（正文已下沉至 `references/knowledge-base.md`）
## r1491B-2 · 预算闸在"价格未知"时必须降级成时间闸并明说，不许假装有预算（来源：openhackai/OpenHack README（SHA 2f2f0a70，v2.1.1，2026-12-21 r1491B 经 GitHub MCP 实拉）；逐串命中 `The spend limit needs the model's price` / `for other models only the time limit applies`）
- **★双闸并列、先到先停**：每次任务同时设**时间上限**与**花费上限**，谁先到就停——只设一个等于没有上限。
- **★花费闸依赖价目表，缺价就必须降级**：官方逐字 `The spend limit needs the model's price`；未知价的模型**只受时间限制**，而且页面必须**明说**这一点。默认扫描 `$50` 封顶，价格已知时在此停。
- **★订阅制不是零成本，是未知成本**：走订阅登录的用量显示为 `unknown`，不能按 0 记；按 0 记会让"预算内"变成假结论。
- **判据**：没有单价就别报"花了多少钱"，只报"用了多少次调用/多长时间"；预算承诺必须绑定价目表版本与更新时间。与 r1276A-3 双层预算闸分工：那条管"闸设几层"，本条管"价格缺失时闸怎么退"。
- **提升层**：工具（预算闸设计）／工作流（成本口径）。触发词：spend limit、unknown price、时间闸、订阅成本。
## r1495B-2 · 用量记账的口径与幂等：单位是单次响应、缓存两种约定、先落盘再投递、持久 ack 才删（来源：`1jehuang/jcode` `docs/token-accounting-reliability.md`（SHA `ce5ec77cf472`，2026-12-21 r1495B 经 GitHub MCP 实拉）；逐串命中 `The authoritative accounting unit is a provider response, not a user turn or a session` / `Some providers include cached input inside input tokens, while others report disjoint buckets` / `Remove a pending report only after a positive durable database acknowledgment` / `Attribute delayed reports to the day the usage occurred`；全库 `disjoint buckets` 0 命中）
- **★计数单位是"单次响应"，不是"一轮"也不是"会话"**：`An agent turn can make many responses`；**压缩请求与 sidecar 请求也消耗 token，必须单独列账**；**不要把上游 rollup 再累加进会话总量**——那是重叠流量，相加即重复计费。判据：**先定单位再谈总量**；"一轮花了多少"本身是聚合口径，不能和逐次响应账并列。
- **★缓存有两种约定，别按一种算法套两家**：有的 provider 把 cached input **算在 input tokens 内**，有的报**互斥分桶**；v2 报文已是互斥桶，**再减一次缓存就是重复扣**。判据：**拿到 usage 先问"缓存是否已在 input 里"**，否则总量与金额都会错。
- **★记账幂等四律**：① 先持久化再异步投递；② 重试与重启时**事件身份与发生时间不变**；③ 只在**持久化 ack** 之后删 pending（备份 firehose 写成功不算）；④ **去重保留窗口与重放接受窗口绑定**——剪了收据又接受旧重试，等于双计。
- **★按发生日归属，不按重试日**：延迟上报记到 usage 真正发生的那天。判据：**日账单错位通常不是漏记，是按了重试日期落账**。
- **★能证明的边界要写出来**：自动重放只接受 7 天内、收据保留 8 天；"绿的探针只证明现在可用，不证明历史上没缺口"；本地测试通过≠生产修复。判据：**报告里必须区分"观测到的用量"与"账单级完整"**，缺的就说缺。
- **判重**：本技能既有条管"隐形开销四类、按请求不按流程、重试信封与用量回退"；本条补**记账口径（单位/缓存两约定/重叠流量）与投递幂等四律**，重叠约 40%，独有增量 >55%。
- **提升层**：工具（用量账本设计）／工作流（对账与延迟归属）／可复用 Skill（幂等四律）。触发词：provider response 为单位、disjoint buckets、cached input 已在 input 内、durable ack、去重窗口=重放窗口、按发生日归属。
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
- **★压缩≠丢记录，交接边界也要标量**：完整 transcript 仍然保存，压缩只改"进提示的那一份"；上下文交接分隔条在两个回复都报用量时显示整段 prompt 大小，**第二个数包含最新请求**（所以它总比第一个大）。
- **判据（三件事）**：凡是模型侧悄悄变短的操作，都必须交代 ①何时压的 ②压掉多少 ③原文还在哪。→ **提升层**：工具（压缩状态标注）／工作流（可核对的压缩）。触发词：Idle compacted、before/after token counts、full transcript、handoff divider。
## §r1575A-4 · 用量显示三律：实测与估算分列、长标识先裁剪、大历史有界但不丢已提交总量（来源：docs.openclaw.ai `releases/2026.12.9`，14,194 词，2026-12-24 r1575A 一手实拉；逐串命中 `Shows corrected live context totals alongside estimated net prompt growth per measured tool step` / `Fixes long tool names clipping token estimates on phones` / `Bounds large-history Usage processing to prevent worker memory exhaustion while preserving recoverable committed totals`；全文见 `references/knowledge-base.md` §r1575A-4，本行仅留路由）
- 要点：① **实测总量与估算增量并排但分列**，不许相加成一个数冒充账单；② 标识符过长会**挤掉估算结果**（展示层宽度影响计算正确性），先裁剪再估；③ 大历史聚合要有界（防内存耗尽），但截断后要保留**可恢复的已提交总量**，不能因为分页把总量算小。判据：问"这个数是测出来的还是估的、被裁掉的部分还算不算"。**提升层**：工具（显示与聚合）／工作流（用量口径分层）。触发词：实测与估算分列、长名裁剪、有界聚合、已提交总量。
## §r1577B-1 · 限额中断后的"稍后重试"是一次性计时器：这些动作会静默取消它（全文见 `references/knowledge-base.md` §r1577B-1，本行仅留路由）
- 要点（来源：docs.openclaw.ai `releases/2026.12.15`，1,231,235 B / 33,919 词，2026-12-24 r1577B 一手实拉；逐串命中 `you can schedule one retry and keep the chat open` / `Leaving the chat, disconnecting, editing your draft, switching models or sending a new message also cancels the timer` / `Models from the same provider may share the limit. Switching alone sends nothing`）：撞用量限额时保留半截回答并说明停因，只能**预约一次**重试（不是自动重试）。判据——**① 计时器的存活条件是"会话开着且连着"**；离开会话、断线、**编辑草稿**、切模型、发新消息都会取消它，**重连不会把它重启**（重连只是恢复连接，不恢复预约）；**② 续跑不会替你发出排队中的消息**；**③ 同 provider 的模型常共享同一限额**，要更快只能换到别家可用模型，而**"切换"本身不发送任何请求**，切完要显式点继续。**提升层：工作流（限额中断处置）／工具（计时器语义）**。
## r1579C-3 · 预计算摘要的有效期与适用范围：可丢、须有效、重启清空、跨路由不共用（全文见 `references/knowledge-base.md` §r1579C-3，本行仅留路由）
- 要点（来源：docs.openclaw.ai `releases/2026.12.9`，12,255 词，2026-12-24 r1579C 一手实拉；逐串命中 `Warm returns discard the prepared summary, cold returns require a still-valid summary, restarts clear in-memory preparation` / `Restricts cold compaction checkpoint calibration to the same model route`）：① 预热摘要有两种取用语义——**warm 可以在窗口紧时直接丢弃**（不能当命中率指标），**cold 必须仍有效**才可用；② **重启清空内存中的预备结果**，重启后不能假设“已经预计算过”；③ **校准值绑定同一模型路由**，换模型/换路由不能沿用长度与阈值经验；④ 适用范围要显式排除（定时任务、子代理、ACP、内部、自身拥有压缩的会话），否则会在不该压缩的上下文里触发。反例：把 warm 丢弃记成缓存失效，或换模型后继续用旧阈值。**提升层：工具（预计算缓存语义）／工作流（触发域排除）**。触发词：warm checkpoint、预备摘要、重启失效、跨路由校准、触发域。
- **r1595A-6** 回复撞到输出上限要显式警告，部分答案和警告刷新后仍保留、可让人接着说「继续」（来源：openclaw releases 2026.12.12 §Web UI（PR #215675）；逐串命中 `warns you when a reply stops at the model’s output limit / The partial answer and warning stay visible after reload so you can ask the assistant to continue`）→ 全文见 `references/knowledge-base.md` §r1595A-6；本行仅留路由。
- **r1595C-2** 流里连续 4,096 个空白字符视为失控回复，尽早停掉省空等（来源：openclaw releases 2026.12.12 §Other QOL Improvements（PR #217937）；逐串命中 `Stops runaway replies and reasoning sooner when a model streams 4,096 consecutive whitespace characters`）→ 全文见 `references/knowledge-base.md` §r1595C-2；本行仅留路由。
- **r1596B-6** token 预算到量或用量不明就停自动续跑，别因对话「没增长」继续跑；预算不打断进行中的调用（来源：openclaw releases 2026.12.18 §Automations and Scheduling（PR #203364）；逐串命中 `continuing past their token budget when the conversation stops growing / stops when reported usage reaches the budget or is incomplete / doesn’t interrupt a call in progress or cap billing`）→ 全文见 `references/knowledge-base.md` §r1596B-6；本行仅留路由。
- **r1597A-2** 过载压缩先砍进度细节，保审批/失败/计划变更（来源：openclaw releases 2026.12.18 §Web UI（PR #225524）；逐串命中 `Under heavy load, sidebar summaries and Side chat may skip progress details to leave room for approvals, failures and plan changes. Main chat delivery is unaffected.`）→ 全文见 `references/knowledge-base.md` §r1597A-2；本行仅留路由。
- **r1599C-1** 首跳失败后重试成功，用量/费用/缓存仍须入账，不得把失败一跳的花费清零（来源：openclaw releases 2026.12.12 §Models and Providers（PR #218340）；逐串命中 `Fixes `/status` and session reports hiding token counts, cost and cache usage when a provider fails before responding and a retry succeeds.`）→ 全文见 `references/knowledge-base.md` §r1599C-1；本行仅留路由。
- **r1600A-4** 工具调用配额按「已实际开跑」计账：跑中失败照扣，参数没校验过的未执行不扣；被拦标 Not executed（来源：Dify docs 2026-12-25 实拉 https://docs.dify.ai/en/cloud/use-dify/build/new-agent/build.md；逐串命中 `Calls that fail while running count toward the limit, but calls with invalid arguments never run and don't count` / `each reply in the agent's chat, or each time an Agent node runs` / `blocked call shows as`）→ 全文见 `references/knowledge-base.md` §r1600A-4；本行仅留路由。
- **r1600C-6** 查重/查冲突分成本档：完全相同与重叠不耗模型，事实冲突检查要耗系统推理模型 token，可按需关（来源：Dify docs 2026-12-25 r1600-C 实拉 https://docs.dify.ai/en/cloud/use-dify/knowledge-base/maintain-knowledge-base.md；逐串命中 `Checking for conflicting facts uses tokens on the knowledge base's` / `finding identical or overlapping documents uses none` / `To skip the conflict check, turn off`）→ 全文见 `references/knowledge-base.md` §r1600C-6；本行仅留路由。
- **r1601C-7** OTel token/cost 只在 LLM span：全量读 workflow 或节点 span 的 dify.metadata.total_tokens/total_price（来源：Dify docs 2026-12-25 r1601-C 实拉 https://docs.dify.ai/en/cloud/use-dify/monitor/integrations/integrate-opentelemetry.md；逐串命中 `Token counts and cost appear as attributes only on LLM spans, so summing them leaves out Question Classifier, Parameter Extractor, and other nodes that call a model` / `For a run's full token count, read` / `Each node's span carries its own` / `though LLM spans still carry their token and cost attributes`）→ 全文见 `references/knowledge-base.md` §r1601C-7；本行仅留路由。
- **r1607C-1** Dify Agent 单次运行硬上限：单次 run 满 1 小时即停（Web/Service API/Workflow 均同）且未完成回复被丢弃；每次 run 最多 500 次模型请求（重度推理与高频工具调用会更快耗尽）；回复文件上限见 r1603A-3，不重复（来源：Dify docs 2026-12-25 r1607-C 实拉 https://docs.dify.ai/en/cloud/use-dify/build/new-agent/build.md 22,358B `bc9fb54196ec`；逐串命中 `A single agent run is stopped after 1 hour, whichever access point it starts from (web app, service API, or a workflow), and the unfinished reply is discarded.` / `Every call the agent makes to its model counts toward a cap of 500 per run, so heavy reasoning and frequent tool use spend it faster.`）→ 全文见 `references/knowledge-base.md` §r1607C-1；本行仅留路由。

- **r1608B-2** Show Thinking 是显示过滤器不是省 token：仅对 `<think>` 标签模型生效（Preview 验证、发布后 web app 生效）；Logs 与 Service API `agent_thought` 无论开关都返回思考；自建前端读 `show_thoughts.enabled` 决定渲染（来源：Dify docs 2026-12-25 r1608-B 实拉 `build/additional-features.md` 7,885B `52c5bdda1c3c`；逐串命中 `The switch works only with models that wrap their thinking in <think> tags` / `The agent's Logs show the thinking whether the switch is on or off` / `always returns it too, in agent_thought events` / `read show_thoughts.enabled from Get App Parameters`）→ 全文见 `references/knowledge-base.md` §r1608B-2；本行仅留路由。
## r1613C-1 · 工具结果预算契约：32,768 B 摘要+delivery 回执、UTF-16 可还原分页、失败摘要保留诊断（全文见 `references/knowledge-base.md` §r1613C-1；提升层：工具／工作流）
