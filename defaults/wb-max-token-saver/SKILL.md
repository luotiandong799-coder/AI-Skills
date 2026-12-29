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
## r1222A-1 · Agentic FinOps：按「成功任务」计价，不按 token（全文见 references/knowledge-base.md）
## r1225A-2 · 同一模型换 harness，单任务 token 成本可差近三倍（全文见 references/knowledge-base.md）
## r1225B-2 · （全文已下沉 references/knowledge-base.md 同名小节）
## r1230A-4 · 单任务总成本按六面算：换便宜模型可能是假省，重试与人工返工照样进账（全文见 references/knowledge-base.md）
## r1233C-1 · 能把回合固化成脚本的判据：一次比较 + 双向证据 + 四连一致（全文见 references/knowledge-base.md）
## r1237A-1 · （全文已下沉 references/knowledge-base.md 同名小节）
## r1237B-1 · 缓存命中要按“两列清单”管：9 个动作破前缀、8 个动作不破；切模型/切（全文见 references/knowledge-base.md）
## r1238A-1 · 工具定义按需装载的四个旋钮：auto:N 阈值、每次只进 5 个（全文见 references/knowledge-base.md）
## r1240A-1 · 前缀缓存只认“前缀”：失效面与保缓存面必须分开记（来源：Claude Code《How Claude Code uses prompt caching》 https://code.claude.com/docs/en/prompt-caching ，2026-12-11 r1240A 实拉 6,743 词；逐串命中 `no per-file or per-segment caching` / `Denying an entire tool` / `Rewinding truncates back to a prefix that is already cached` / `ephemeral_1h_input_tokens`）（全文已下沉 `references/knowledge-base.md` 同名小节，r1497A 正文预算下沉）
## r1245A-2 · （全文已下沉 `references/knowledge-base.md` 同名小节，r1443C 正文预算下沉）
## r1247C-1 · 工具输出外置要按“字节阈值 + 固定拦截序 + 检索回流”三层落地，参数级阈值可照抄 · （全文已下沉 references/knowledge-base.md 同名小节，r1506B 正文预算下沉）
## r1249A-3 · 记忆系统的小判断应下沉到“类型化决策模型”，别让大模型解析自由文本（全文见 references/knowledge-base.md）
## r1252C-3 · 长上下文是独立配额档：1M 窗口要"够格的凭证"，失败只出现在长会话（全文见 references/knowledge-base.md）
## r1258A-3 · 长会话重启先量后切，状态卡死 60 行（全文见 references/knowledge-base.md）
## r1259B-1 · "出站投影"与"存储历史"分层：超长工具参数用可见标记顶替、原文留档（全文见 references/knowledge-base.md）
## r1259B-2 · 让上下文"前缀稳定"的三条工程守则，以及缓存掉线时先看证据再归因（全文见 references/knowledge-base.md）
## r1260C-3 · 常驻上下文分三层放：偏好（每次都用）／技能（部分任务用）／提示词（只用这）（全文见 references/knowledge-base.md）
## r1267A-3 · 常驻索引冻结在"会话首条保留消息之前"：跨回合字节一致（全文见 references/knowledge-base.md）
## r1267C-3 · 字符预算按 UTF-16 码元算：代理对必须整对处理（全文见 references/knowledge-base.md）
## r1268A-1 · 失败批不自动重试：只由"人明确点一下"触发，退避另算（全文见 references/knowledge-base.md）
## r1268A-2 · 采样先去"零信息样本"：连续相同帧标 idle，不进模型批（全文见 references/knowledge-base.md）
## r1274B-1 · 多步流水线塞进一个脚本、脚本经 RPC 调工具：上下文只为最终结果付费（全文见 references/knowledge-base.md）
## r1276B-1 · 被动开销账单：装进去的每个技能都在每次会话开头收费（Core-10）（全文见 references/knowledge-base.md）
## r1278C-3 · 「先查索引再读文件」的门禁要有预算：一次拒绝、定向后放行、索引过期即不拦（全文见 references/knowledge-base.md）
## r1282B-1 · 读文档站先取索引再取页：站点给 agent（全文见 references/knowledge-base.md）
## r1284B-3 · 每个技能每轮都在付上下文税：按"从未调用 × 单位成本"排序关停（全文见 references/knowledge-base.md）
## r1285B-2 · 技能正文按「模型会不会错」裁剪：没有这条指令它会不会做错，答否则删（全文见 references/knowledge-base.md）
## r1288B-1 · 批量生成的三档节流是参数化的，不是"一次发一批（全文见 references/knowledge-base.md）
## r1289A-2 · 入口闸门：在执行开始"之前"就拒掉请求（全文见 references/knowledge-base.md）
## r1290C-3 · 让 Agent 改配置：先取真实枚举值，再只补该改的节点（全文见 references/knowledge-base.md）
## r1301C-2 · 可重启会话边界：把“能接着干”落成五项持久化，重启先读、不靠对话记忆续命（全文见 references/knowledge-base.md）
## r1302C-1 · 模型可见即入日志：改消息内容只能注册“纯投影”，不得就地改写（全文见 references/knowledge-base.md）
## r1308A-3 · 上下文余量按任务敏感度分级：大重构/多文件不许吃进最后 20%（全文见 references/knowledge-base.md）
## r1309C-2 · 多评审 panel 的性价比只能对"同成本基线"算：赢一次 plain（全文见 references/knowledge-base.md）
## r1317C-1 · 提示装配只刷新"运行时事实"一层：已接受的分节与工具定义不重跑（全文见 references/knowledge-base.md）
## r1319B-1 · 已下沉 `references/knowledge-base.md` 同名小节（2026-12-19 r1441 批，为新增小节腾位）
## r1319C-2 · 状态条投影不是定价：三个字段来自三个时刻，只作展示、不作门控或计费（全文见 references/knowledge-base.md）
## r1345B-1 · 保护缓存前缀的政策层：改提示状态的命令默认延后到下一会话（全文见 references/knowledge-base.md）
## r1354C-5 · （全文已下沉 references/knowledge-base.md 同名小节，r1447C 正文预算下沉）
## r1437A-4 · （全文已下沉 references/knowledge-base.md 同名小节，r1447C 正文预算下沉）
## r1441B-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1447C 正文预算下沉）
## r1443C-2 · harness 决定大半账单：优化是固定规则、决策用小模型，两类分开算（全文见 references/knowledge-base.md）
## r1447C-2 · 下游拿 token ID 当键（缓存/路由/计费）时，分词必须位精确（全文见 references/knowledge-base.md）
## r1454B-1 · 省 token 要三个旋钮一起搜：系统提示、工具调用预算、工具返回量（全文见 references/knowledge-base.md）
## r1456A-1 · 缓存命中率 89.9% 仍可能烧掉大半输入预算：要看"写占比（全文见 references/knowledge-base.md）
## r1461C-1 · 复核不该每步都调：按"动作歧义"门控，ALFWorld（全文见 references/knowledge-base.md）
## r1462B-3 · 前缀缓存会"坍塌"：200 会话突发把命中率打到 0 且不自愈（全文见 references/knowledge-base.md）
## r1465C-4 · 缓存读占 94.8%：会话膨胀与任务膨胀分开算，任务边界处切上下文（全文见 references/knowledge-base.md）
## r1470B-3 · 省 token 的评测口径：匹配视野与降档（全文见 references/knowledge-base.md）
## r1471B-1 · 三杠杆成本归因：schema 线性、内容压缩 N²、重取有界（全文见 references/knowledge-base.md）
## r1472C-3 · 已知好答案走阈值快路径：命中即返回、零命中反查缺口、换底座全量重建（全文见 references/knowledge-base.md）
## r1473C-1 · 省 token 不等于省账单：压缩必须保住"可复用的前缀（全文见 references/knowledge-base.md）
## r1474A-3 · 委派成本记在"追改轮次"上：一次说清的收益按减少轮次算，不按首轮（全文见 references/knowledge-base.md）
## r1474C-2 · 记忆的构造成本可以挪到"查的时候"再付：写入零 LLM 成本（全文见 references/knowledge-base.md）
## r1475B-2 · 多角色共用一份文档时，重排提示词换共享前缀能省 38% 时间，但（全文见 references/knowledge-base.md）
## r1476A-3 · 长上下文别整篇塞：先用符号层抽出结构（schema/键/约束）再按它裁上下（全文见 references/knowledge-base.md）
## r1477B-3 · 省成本的第一杠杆是「选对接口」，不是「把提示写短」：同一任务先比接口成本（全文见 references/knowledge-base.md）
## r1481B-1 · 长文验收的失败主因是"漏"不是"编"：用无参考的覆盖审计 agent（全文见 references/knowledge-base.md）
## r1491B-2 · 预算闸在"价格未知"时必须降级成时间闸并明说，不许假装有预算（全文见 references/knowledge-base.md）
## r1495B-2 · 用量记账的口径与幂等：单位是单次响应、缓存两种约定、先落盘再投递、持久（全文见 references/knowledge-base.md）
## r1497A-2 · 反复重写的临时脚本要固化成"块库"：只提示不拦截，每块留一个更贵的反例（全文见 references/knowledge-base.md）
## r1503C-1 · Shell 输出该不该压，看命令语义分三类：精确读文件原样、单条盘点可压（全文见 references/knowledge-base.md）
## r1506B-1 · 计价单位是"生产执行"而不是"运行次数"：按触发器类型分别计数（全文见 references/knowledge-base.md）
## r1512C-2 · 把日期时区放进"当轮上下文"而不是系统提示词，才能既准又不破缓存（全文见 references/knowledge-base.md）
## r1557A-3 · 压缩必须可见：恢复会话时标 `Idle compacted` 并给前后（全文见 references/knowledge-base.md）
## §r1575A-4 · 用量显示三律：实测与估算分列、长标识先裁剪、大历史有界但不丢已提交总量（全文见 references/knowledge-base.md）
## §r1577B-1 · 限额中断后的"稍后重试"是一次性计时器：这些动作会静默取消它（全文见 references/knowledge-base.md）
## r1579C-3 · 预计算摘要的有效期与适用范围：可丢、须有效、重启清空、跨路由不共用（全文见 references/knowledge-base.md）
## r1613C-1 · 工具结果预算契约：32,768 B 摘要+delivery 回执、UTF-16 可还原分页、失败摘要保留诊断（全文见 `references/knowledge-base.md` §r1613C-1；提升层：工具／工作流）
