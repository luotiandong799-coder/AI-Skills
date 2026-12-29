# wb-max-token-saver 细则知识库

> **[kb-split-v2] 2026-12-26 两层索引改造**：原有 404 节 / 639577 B 正文已**逐字外置**到 `kb/` 下 11 个分片（单片 ≤60000 B，节不被切断），本文件只保留原始说明 + 分片索引。查法：先在本表定位片号 → `Grep` 该片 → 读 1 节。原文字未改、只换路径。

## 分片索引

| 片 | 文件 | 节数 | 字节 | 首节 | 末节 |
|---:|---|---:|---:|---|---|
| 1 | `kb/001.md` | 39 | 59,734 | 成本与基础设施簇（2026-09-28 r207-C 自 SKILL.md 下沉，原文未删减 | 脚本输出隔离：确定性操作打包成脚本，代码永不进上下文，只回输出（来源：Anthropic A |
| 2 | `kb/002.md` | 36 | 59,057 | 记忆 token 分层 + agent 工具化迁移：core 常驻保持小，迁移是工具调用不是 | 记忆摄取打分门控 + NO_INGEST 显式拒绝（来源：LangFlow 官方 docs. |
| 3 | `kb/003.md` | 30 | 59,859 | 远端 MCP 多用户隔离透传：external-user-id（来源：Pipedream 官 | r610B 下沉（arXiv 一手：export.arxiv.org API 200 + a |
| 4 | `kb/004.md` | 33 | 57,514 | r611A 下沉（GitHub 一手：gh api 单页 20 仓 200，编号判重后逐篇读 | §r9023 · r959B · 上下文与成本口径六条：工具结果上限随窗口分档并受 30%  |
| 5 | `kb/005.md` | 22 | 59,382 | §r9022 · r971C · Code Mode 六条：控制工具面替全量 schema  | §r9001 · r1107A · 把"发现循环税"一次性付清：反复重建目录/回退重读才是隐 |
| 6 | `kb/006.md` | 39 | 58,422 | r1134A · 插件是"整包计费"：一个启用开关，给它全部组件收常驻费（来源：Claude | r732C · 词元经济学四条判据：目录进缓存稳定前缀 · 常驻只放目录不放全量 schem |
| 7 | `kb/007.md` | 43 | 55,736 | r735C · 用量与配额的五条记账纪律：未知归属不猜 · 订阅口径保守 · partial | r972A · Tool Search 六条：两模式非默认更省 · 目录 18,000 字符 |
| 8 | `kb/008.md` | 59 | 58,239 | r975B2 · 前瞻记忆省上下文六条：把"该记得的事"移出常驻上下文 · 匹配零模型调用  | r1151C · 省 token 的钩子应该"改写命令"而不是"读完后裁剪"：PreTool |
| 9 | `kb/009.md` | 26 | 59,101 | r1151C-2 · 并行工具调用要用 `PostToolBatch` 而不是 `PostT | r1245A-2 · 命令感知过滤与模型相关节省率（来源：`https://github.c |
| 10 | `kb/010.md` | 40 | 58,994 | r1252C-3 · 长上下文是独立配额档：1M 窗口要"够格的凭证"，失败只出现在长会话， | r1461C-1 · 复核不该每步都调：按"动作歧义"门控，ALFWorld 24.6%→7 |
| 11 | `kb/011.md` | 37 | 54,141 | r1462B-3 · 前缀缓存会"坍塌"：200 会话突发把命中率打到 0 且不自愈，加会话 | r1613C-1 · 工具结果预算的完整契约：32,768 B 摘要 + 可还原分页 + 失 |

## r1249A-3 · 记忆系统的小判断应下沉到“类型化决策模型”，别让大模型解析自由文本（来源：GitHub `hindsightai/hindsight`·`README.md`（MIT，70,487★，2026-12-11 r1249A 一手实拉 25,843 字符；同日 Trending 第 6）；逐串命中 `A decision model answers those directly, with a typed answer instead of text to parse` / `so Hindsight sends far fewer of them to your LLM` / `is this fact new, which of these memories matter for the question, could this change a page` / `hs-decide-1-flash` / `0.8B` / `hs-rerank-1` / `114M` / `hs-embed-1` / `384-dimensional vectors` / `disposition traits (skepticism, literalism, empathy)`）
- **★把“记忆维护中的三问”单独建模**：是否新事实、哪些记忆与问题相关、这条是否会改动某个页面——这三类判断高频、答案空间小，适合返回**枚举/结构体**而不是一段解释文本；让主模型只做“用判断结果”，不再逐条读写解释。
- **★类型化答案的直接收益是调用次数与解析成本双降**：原文明确“发送给 LLM 的次数大幅减少”；对个人 Agent 的可迁移做法是：任何“是/否/哪一个”的内部判断，优先定义成固定字段的输出契约（布尔、ID 列表、枚举），而不是让模型写一句自然语言再正则提取。
- **★判断模型、重排器、嵌入器分层承担，不混在一个大模型里**：0.8B 决策、114M 重排、112M 嵌入（384 维）；每层只解决一种子问题。设计自己的记忆/检索链路时，也应按“判断/排序/表示”拆开，避免一个提示词包办三种工作。
- **★记忆库带“倾向参数”，反思不假装中立**：每个 bank 可设 skepticism / literalism / empathy 等 disposition，直接影响 reflect 如何权衡记忆。个人使用时等价于给“复盘/评估”显式设定怀疑度与字面程度，而不是每次靠语气暗示。
- 分工：与 r1203A“观测证据化/心智模型直读”互补，本点补的是**判断层下沉、类型化输出契约、三层模型拆分与倾向参数**；提升层：工具（判断接口）/ 工作流（记忆维护链路）/ 可复用 Skill（三问输出契约）。触发词：typed answer、三问、枚举输出、判断/重排/嵌入分层、disposition。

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

## r1309C-2 · 多评审 panel 的性价比只能对"同成本基线"算：赢一次 plain read 不等于值得（来源：同上 `garrytan/gstack`·`README.md`，SHA `12bdc2bb…`；逐串命中 `78.9% of planted bugs vs 42.2% for one plain read ... at $1.60 vs $0.66 per run (~2.4x cost)` / `the preregistered primary test compared the panel against two plain reads plus the second-model reviewer (74.4% at $1.61/run)` / `neither model met the no-worse bar and the panel was not shown to beat that substitute either, though swapping saves no money` / `+13.3 points, 95.2% range −2.0 to +28.7, crossing zero` / `41 of the 42 test bugs came from past gstack code reviews`）
- **★多评审确实更检出，但贵 2.4 倍**：panel 78.9% vs 一次普通通读 42.2%（+36.7 点），成本 $1.60 vs $0.66。→ 判据：先算"每多花的一美元买到几个点"，再谈值不值。
- **★对照一旦换成同成本的替代方案，增益就消失**：预注册的主对照是"两次普通通读 + 第二模型评审"（74.4%，$1.61）——与 panel 同价，panel **既没赢过它也没省钱**。→ 判据：**"比最便宜的基线强"是伪胜利**；真正要证明的是"同样的钱，这么花更好"。
- **★区间跨零就不能说赢**：在另一模型上 +13.3 点但 95.2% 区间 −2.0 ～ +28.7，跨零；且第二评审单加只 +14.4（下限 +5.9）在一边显著、另一边不显著。→ 判据：**报增益必须报区间**；跨零的增益只能写成"可能有用"，不能写成"有效"。
- **★自测有三处天然污染，必须自己先说出来**：42 个测试 bug 里 41 个来自自家历史评审（主场偏置）、评审由模型判而非人判、规模只有 30 个真 PR / 90 次。→ 判据：**自己测自己**时，把这三条写在结论同一段里，否则结论只能内部参考。
- **★"没重测"要标注**：`All results above were measured in November 2026, before the Dec 2 Core-10 and lean-preamble default`——默认配置换了、旧数就没再测。→ 判据：**改了默认配置，旧评测数字自动过期**。
- **与既有条分工**：本条管"多评审值不值"的对照与区间口径；`wb-artifact-verification` 管证据有效期与作废；`ei-reliability` r1309A-1 管重跑落在哪一版。重叠约 30%。
- **提升层**：工作流（评测对照与预算）／可复用 Skill（"贵 N 倍换多少点"的算式）。触发词：panel vs plain read、2.4x cost、同成本基线、preregistered primary test、区间跨零、home-field bias、旧数字随默认配置过期。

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

## r1557A-3 · 压缩必须可见：恢复会话时标 `Idle compacted` 并给前后 token 数，原文仍在（来源：docs.openclaw.ai `releases/2026.12.18`（301,187 B HTML，2026-12-23 r1557A 一手实拉） 同页；逐串命中 `Shows "Idle compacted" when a chat resumes with less history in the prompt, with before and after token counts when available` / `Your full transcript stays saved` / `Shows whole prompt sizes directly on the Context handoff divider` / `The second count includes your latest request`）
- **★压缩发生要在用户看得见的地方留痕**：会话恢复时提示里历史变少，就标一条 `Idle compacted`，并在可用时给出**压缩前/后 token 数**。判据：静默压缩会被用户当成"模型失忆"。
- **★压缩≠丢记录，交接边界也要标量**：完整 transcript 仍然保存，压缩只改"进提示的那一份"；上下文交接分隔条在两个回复都报用量时显示整段 prompt 大小，**第二个数包含最新请求**（所以它总比第一个大）。
- **判据（三件事）**：凡是模型侧悄悄变短的操作，都必须交代 ①何时压的 ②压掉多少 ③原文还在哪。→ **提升层**：工具（压缩状态标注）／工作流（可核对的压缩）。触发词：Idle compacted、before/after token counts、full transcript、handoff divider。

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
