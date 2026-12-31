
> **[kb-split-v2] 2026-12-26 两层索引改造**：原有 352 节 / 811920 B 正文已**逐字外置**到 `kb/` 下 15 个分片（单片 ≤60000 B，节不被切断），本文件只保留原始说明 + 分片索引。查法：先在本表定位片号 → `Grep` 该片 → 读 1 节。原文字未改、只换路径。

## 分片索引

| 片 | 文件 | 节数 | 字节 | 首节 | 末节 |
|---:|---|---:|---:|---|---|
| 1 | `kb/001.md` | 32 | 59,602 | 并发去重从「选 leader」改为「共享队列 + 认领」：两机制失效形态不同；内层超时必须短 | r611B 下沉（arXiv 一手：API 429 未达，列表面 8 轨 200 代偿 +  |
| 2 | `kb/002.md` | 27 | 57,602 | r612A 下沉（GitHub 一手：gh api 单页实拉 20 仓 2,000 条，三形 | r962A · 派发会话六条：prompt 由选项生成 · 常驻=自建 automation |
| 3 | `kb/003.md` | 14 | 58,645 | r964B · 入站路由六条：模型不选频道 · 九级优先级 · 多字段必须全中 · 无 ow | r995B · 委派两形态与路由描述、子级发布前置检查（来源：github.com/n8n- |
| 4 | `kb/004.md` | 17 | 41,934 | r996A · 无状态契约双侧声明、域 schema 每调用新鲜注入（来源：github.c | r1094B · 角色是技能集、决策上行看板、进展边做边报（来源：raw.githubuse |
| 5 | `kb/005.md` | 10 | 58,905 | r733A · 级联错误、自包含任务书与预算相乘（来源：2026-11-11 r733A 本 | r1113A · A2A 协作契约之一：任务终态不可重启，返工要开新任务（来源：a2a-pr |
| 6 | `kb/006.md` | 27 | 58,208 | r1113A-2 · A2A 协作契约之二：Agent Card 先规范化再签名，异步通知先 | 同一次 run 里，自主步骤与确定性步骤必须落在同一条 trace 上（来源：Activep |
| 7 | `kb/007.md` | 38 | 59,029 | 双模型主-副手编排：强模型规划审查 + 廉价模型执行，各持上下文与缓存（来源：The Bat | r736C · 并行 lane 与插话边界：并行是稀缺资源 · lane 契约五要素 · c |
| 8 | `kb/008.md` | 14 | 59,700 | r737A · 会话控制器与身份四层：谁能用会话 · 四种身份不混 · 捕获操作不重找后继  | r959C · 跨会话与派发六条：create ≠ spawn ≠ suggest · 选人 |
| 9 | `kb/009.md` | 13 | 58,289 | r962A · 派发会话六条：prompt 由选项生成 · 常驻=自建 automation | r987A · 让出后的栅栏移交：停新 steering、冻结子批次、写入前重校验（来源：d |
| 10 | `kb/010.md` | 13 | 53,562 | r992A · 子代理四契约：只有已发布可被委派 · 路由靠"何时该用我"描述 · 并行上限 | r752C · 存活判定：僵尸与 undead 是方向相反的两类失配（2026-11-15  |
| 11 | `kb/011.md` | 57 | 58,422 | r756C · 数据感知调度：触发面就是权限面，且事件 run 的上下文契约不同（2026- | r1151A-2 · 后台子代理弹出的权限框是"会话级开关"：一次长效授权会同时开给主会话， |
| 12 | `kb/012.md` | 19 | 58,929 | r1151A-3 · 深度与并发上限的三条越界路径：默认 3 层/≥20 并发，resume | r1252B-2 · 跨 agent 的"发送权"不等于"读历史权"：allow 要双方命中 |
| 13 | `kb/013.md` | 35 | 59,604 | r1254A-3 · 审计算力按“步骤”配额，不按总量摊；开跑前先交预算单并征得同意（来源： | r1352B-2 · 三类"在跑的活"必须分开计量：排空量、任务粒度负载、池占用（来源：Gi |
| 14 | `kb/014.md` | 33 | 56,936 | r1398B-1 · 人工门的三个静默点（Dify Human Input 官方页） | r1610B-2 · 多代理共享看板协议：@提及是“把消息打进对方会话”，无活动 3 分钟由 |
| 15 | `kb/015.md` | 3 | 13,428 | r1610B-3 · 常驻小队按“阵型 + 可执行验收目标”打操作：relay/pincer | r1616A-3 · 工具名是原生审批契约的一部分：子代理派发与平级消息分两个工具，自动批准 |

## r1210C · 多 agent 协调面（五表任务树 / 沙箱隔离四件套 / 双监控与拦截分级 / 难度重估）
- 全文在 `kb/012.md` §r1210C（分片 12，两层索引改造时逐字外置）；本行为路由索引，供 pre-push 门禁与 kb 检索定位。

## r1272A-2 · 人接管时动作要“拒绝”而不是“排队”：接管三事件与交还后重观察（来源：GitHub `CopilotKit/OpenBot`·`README.md`，SHA `74f08c649b4b2023f010d906c2b8d910c7310316`，2026-12-12 r1272A 实拉；逐串命中 `Control is handed over in the same panel and recorded as` / `computer.help_requested` / `computer.control_taken` / `computer.control_released` / `While a person is driving, Bot actions are refused rather than queued`；全库 `control_taken` 0、`refuse rather than queue` 0、`过时动作` 0）
- **★接管是三事件，不是一事件**：原文按 `computer.help_requested` → `computer.control_taken` → `computer.control_released` 三个事件记录。→ 判据：只写“已接管”不写“已交还”，系统会永远以为人还在开，后续调度与审计都错；三事件齐全才算一次完整接管。
- **★人在开的时候，代理动作要“拒绝”不要“排队”**：原文「While a person is driving, Bot actions are refused rather than queued」。→ 判据：**排队会把一串基于旧画面状态的动作攒着，等人放手后集中执行**——那正是最危险的一段（人以为自己在操作，机器却在补跑过时动作）；拒绝则强迫代理重新观察再决策。凡是“人机同屏”的流程，都要明确写“接管期间新动作的处置=拒绝并留痕”。
- **★交还后必须重新取状态**：接管期间屏幕、登录态、页面位置都可能变了，放回控制权后第一件事是**重新观察**（截图/读页面），不能沿用接管前的上下文继续下一步。
- **与既有条分工**：`r1243B-2` 管“被停的子代理不再自报完成”，`r1269B-1` 管“通知/取件/完成三态”；本条管**人机同屏接管的动作语义（拒绝而非排队）与三事件**，重叠约 30%，独有增量 >65%。
- **提升层**：工作流（人机接管协议）／可复用 Skill（三事件字段 + 接管期动作处置策略）。
- **触发词**：help_requested、control_taken、control_released、refused rather than queued、接管、登录墙、2FA、stale action、交还后重观察。

## r1274B-2 · 子代理路由是“一整条”，改任何一项都要整条应用；半旧路由比不配更糟（来源：GitHub `NousResearch/hermes-agent`·`README.md`，SHA `0bb5282dcf5b0daa162a5d843782eb39e5da0499`，2026-12-12 r1274B 经 GitHub contents API 实拉；逐串命中 `Spawn isolated subagents for parallel workstreams` / `choose their provider, model, and limits under Settings → Model → Subagents, then Apply the complete route`；全库 `Apply the complete` 0、`完整路由` 2、`逐字段应用` 0）
- **★路由是复合对象，不是三个独立开关**：`provider, model, and limits` 一起构成一条 route，`then Apply the complete route`。→ 判据：**改一项也要整条提交**；只改 provider 没应用，子代理仍跑在旧 model+旧 limits 上，排查时两边配置都对不上。
- **★子代理必须“隔离”**：`Spawn isolated subagents for parallel workstreams`——隔离的不只是对话，还有工作目录与工具面；否则并行写同一份文件，冲突比省下的时间贵。
- **★配置生效点要写在派活说明里**：派活时明确“用哪条路由、什么限额”，而不是让子代理自己发现；**限额（limits）是成本闸，不是可选装饰**。
- **★回退路径**：路由变更后先跑一个小任务验证（模型确实换了、限额确实生效），再放并行批量——**验证成本远低于一批跑错模型**。
- **与既有条分工**：`wb-subagent-delegation` 已有派活拓扑、回执三态、接管即拒；本条管**路由为复合对象、整条应用、隔离与限额**，重叠约 25%，独有增量 >70%。
- **提升层**：工具（子代理路由）／工作流（派活前整条应用+小任务验证）／可复用 Skill（派活说明三要素：路由、限额、隔离范围）。
- **触发词**：Apply the complete route、provider/model/limits 一条路由、半旧路由、isolated subagents、limits 是成本闸。

## r1276A-2 · 事件驱动派活：图一变就唤醒、多数唤醒派 0 个即收工、todolist 跨唤醒保留、worker 可互查轨迹（来源：GitHub `BaaRai/ARTEX`·`README.md`，SHA `24d499c575526e23939e5c47afabca907a2bebb1`，2026-12-12 r1276A 经 GitHub contents API 实拉；逐串命中 `any graph change wakes the planner` / `most wake-ups dispatch 0 (no new direction means done)` / `todolist retained per task across wake-ups` / `dispatches the next step only when its prerequisites are satisfied by facts` / `search each other's execution traces` / `each worker remains confined to the intent it claimed`）
- **触发源是状态变更，不是轮询**：`any graph change wakes the planner`，planner 醒来先读局面（图概览 + 覆盖/范围），再决定派 0..N 个 intent。
- **「派 0 个」是正常收工信号**：`most wake-ups dispatch 0 (no new direction means done)`——把「没新方向」当成完成判据，而不是继续试探；避免为了显得在干活而空转。
- **待办链跨唤醒保留，按前置事实放行**：`todolist retained per task across wake-ups`，下一步只在 `prerequisites are satisfied by facts` 时派；链条写一次，不必每轮重述。
- **子代理只认自己的 intent，但可检索彼此轨迹**：`each worker remains confined to the intent it claimed`，同时允许 `search each other's execution traces`——没升格成事实的报错片段、隐藏参数仍可复用；边界是「不改别人领的活，只读别人的现场」。
- **提升层**：工作流（派活循环）/ 可复用 Skill（唤醒—判方向—派 0/派 N—回写的固定回路）。
- **触发词**：事件驱动唤醒、dispatch 0、无新方向即完成、跨唤醒 todolist、前置事实放行、worker 互查轨迹。

## r1276C-1 · 原子取件 + 执行锁 + 「仅提及不算派活」：并发派活的三条硬规则（来源：GitHub `paperclipai/paperclip`·`README.md`，SHA `0bfdad1a5c6be0b1625860c7525beb04bed99f7e`，2026-12-12 r1276C 经 GitHub contents API 实拉；逐串命中 `Atomic task checkout.` / `A single assignee and execution locks prevent competing runs from claiming the same task.` / `first-class blocker dependencies` / `A mention alone does not assign work or wake another agent.` / `Agents wake for assigned work, follow-up messages, or configured schedules.`）
- **取件必须原子**：一个任务同时只有一个承担者，靠 `execution locks` 让并发的两个 run 不会都认为自己领到了活——「先到先领」要靠锁，不靠约定。
- **「提到」不等于「派活」**：`A mention alone does not assign work or wake another agent.` 只有在任务被正式指派、或有明确的跟进消息、或到点触发时才唤醒；聊天里 @ 一下不产生工作。
- **阻塞依赖是一等公民**：`first-class blocker dependencies`——任务能显式声明「等谁」，而不是让子代理靠上下文猜顺序。
- **落地**：并行派活前写三行——谁唯一持有、锁在哪个粒度（任务/文件/目录）、哪些任务被谁阻塞；命名规范：`owner`、`lock: <scope>`、`blocked_by: <id>`；群聊/评论里出现「帮忙看下」一律不自动开工，等显式指派。
- **提升层**：工作流（并发派活）/ 可复用 Skill（派活三行）。
- **触发词**：atomic checkout、execution lock、唯一承担者、mention 不算派活、blocker 依赖、显式指派。

## r1293C-2 · 已下沉
- 全文见 `references/knowledge-base.md` 同名小节。

## r1310C-1 · 子代理的工具面默认是"全部"，不是"没有"：省略即继承、通配三档、权限按"代理名 × 命令前缀"交叉收紧（来源：GitHub `google-gemini/gemini-cli`·`docs/core/subagents.md`，SHA `e8dbc4251442995965c8fe1b5364ea295023e57c`，2026-12-14 r1310C 经 GitHub MCP 实拉；逐串命中 `If omitted, it inherits all tools from the parent session` / `` `*` (all tools), `mcp_*` (all MCP tools), `mcp_server_*` `` / `add the subagent property to the [[rules]] block` / `commandPrefix = "git push"` / `Subagent tool isolation moves ... away from a single global tool registry`）
- **★默认最宽**：`tools` 不写 = 继承父会话全部工具；要收窄必须显式列清单。→ 判据：**没写清单的子代理等于拿到了主代理的整个工具面**，隔离只是名义上的。
- **★通配三档粒度**：`*` 全量、`mcp_*` 全部 MCP、`mcp_server_*` 单服务器；子代理还能在 frontmatter 里挂 inline `mcpServers`，只对该代理可见。
- **★权限可交叉到"代理名 × 命令前缀"**：策略规则里加 `subagent = "pr-creator"` + `commandPrefix = "git push"`，同一条 shell 工具对别的代理仍受限——授权从"给谁工具"细到"哪个代理能跑哪类命令"。
- **判据**：说"这个子代理很安全"却答不出它的 tools 清单与策略条目的，等于没隔离。→ **提升层**：工具（工具面隔离与策略匹配）／可复用 Skill（子代理定义模板）。触发词：inherits all tools、mcp_server_*、subagent 策略、commandPrefix。

## r1310C-2 · 递归在机制层切断：子代理调不了子代理，给了全量通配也看不见彼此（来源：同上 `docs/core/subagents.md`，SHA `e8dbc4251442995965c8fe1b5364ea295023e57c`，2026-12-14 r1310C 实拉；逐串命中 `Recursion protection` / `subagents cannot call other subagents` / `If a subagent is granted the * tool wildcard, it will still be unable to see or invoke other agents`）
- **★防递归写在编排层，不写在提示里**：子代理没有"再派一个"的能力，`*` 通配也不暴露其他 agent——链路最大深度由结构固定，不靠模型自觉。
- **★代价要认**：深层任务必须在"一层委派"内可解，否则要主代理自己拆成串行步骤，而不是让子代理再外包。
- **与既有条分工**：既有"双 bot 防环"管并行对话互相唤醒；本条管**委派链的硬深度上限**，重叠约 25%。→ **提升层**：工具（编排约束）／工作流（任务拆分粒度）。触发词：recursion protection、cannot call other subagents、一度委派。

## r1322C-1 · 身份与名字分家：id 管路由/授权/持久化，名字只是模型可见引用；解析名字不授予任何权限（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/subagent.md`，SHA `01c5ca4a504fadf673dd3dddf9c90330d22b5552`，2026-12-14 r1322C 经 GitHub 工具实拉全文；逐串命中 `Session ids remain the only execution identity for routing, authorization, persistence, and task ownership; names are model-facing references` / `returns the Session id for \`lead\` or a full name; any other text that names no member is returned unchanged as a Session id, while a slash-separated address that names no member fails with \`AGENT_NAME_NOT_FOUND\`` / `Callers authorize the result; resolution grants no authority` / `1–32 lower-case letters, digits, or hyphens starting with a letter, other than \`lead\`` / `Omission selects the first free \`agent-N\`` / `disposal addresses this exact activation, never a later resume`；全库 `resolveName` 0 · `AGENT_NAME_NOT_FOUND` 0 · `身份不是名字` 0 · `解析即授权` 0）
- **★两套标识各管一段**：路由、授权、持久化、任务归属只认 **Session id**；名字（`lead` / 斜杠路径 / `agent-N`）只是给人看的引用。→ 判据：**拿名字去做权限判断 = 改个名就换了身份**。
- **★解析的失败方式要按“像不像 id”分开**：`lead` 与全名解析成 Session id；**其它不在树里的单 token 原样当 Session id 返回**（因为单 token 本来可能就是 id），而**斜杠路径解析不到必须硬失败 `AGENT_NAME_NOT_FOUND`**（路径不可能是 id）。→ 判据：**把没命中的路径也当 id 往下传 = 错误延后到发送/中断时才炸，且报的是“找不到会话”不是“名字错”**。
- **★解析只是查表，不授予权限**：`resolveName` 的返回值由调用方再授权；发送、中断、指派各自校验。→ 判据：**解析成功即放行 = 名字解析被当成能力凭据**。
- **★命名规则先写死再谈默认**：1–32 个小写字母/数字/连字符、以字母开头、`lead` 保留；省略则取第一个空闲的 `agent-N`；名字在父的子列表内唯一。→ 判据：**允许 `lead` 或大写 = 路径解析与展示规则立刻分叉**。
- **★处置只对“这一次激活”**：`dispose()` 关的是这条激活记录，不是“这个子会话以后还能续跑的那一次”；同名后续激活必须另算。→ 判据：**用子会话 id 当处置目标 = 关掉一次运行会误伤同一会话的后续运行**。
- **分工**：`wb-subagent-delegation` 既有条管委派准入与交付边界；本条管**树的标识体系与名字解析语义**，重叠约 15%。→ **提升层**：工具（解析/授权分离）／工作流（失败分型）／可复用 Skill（三问：这是 id 还是名字、解析失败了怎么报、谁能授权）。触发词：session id is identity、names are references、resolve grants no authority、path never an id、AGENT_NAME_NOT_FOUND、dispose this activation。

## r1338C-1 · 共享会话的工具天花板按"这一轮是谁起的"装：来源判在准入时定、只存宿主内存、不写会话日志，重启从下一步重算（来源：deepseek-harness `docs/subsystems/liveshare.md`，SHA `1cbc219591bc`，2026-12-15 r1338C 经 GitHub 工具实拉；逐串命中 `agent/pre-step records, in Host memory, whether a turn's admitted input names a share viewer` / `A viewer-started turn runs those replacements and nothing else; a turn the owner starts keeps the Session's own tools, including bash and its unrestricted filesystem tools` / `The answer is decided when the turn is admitted and never written to the Session log; a restart recomputes it from the next admitted step` / `An owner's steering input inside a viewer's turn stays confined with it`）
（正文已下沉至 `references/knowledge-base.md`）

## r1452C-1 · 断点续跑最隐蔽的错不是丢结果，是"结果贴错请求"：恢复后必须先按主题校验归属，再分配调用方 ID
- **★fresh-start 测试全过，续跑照样错**：agent 更新后从零跑一切正常，但工作流中断恢复时会把保存的研究结果挂到**错误的请求**上——5 种派发顺序重排 × 6 种部分完成模式 × 3 主题工作流，**30/30** 次续跑全部产生错误关联。
- **★最毒的一点：校验 ID 查不出来**：父节点是在**恢复出错的子结果之后**才附着合法的 tool-call ID，所以"检查 ID 是否合法"这类断言必然通过——ID 合法不等于归属正确。
- **★修复顺序很关键：先按内容定归属，再挂 ID**：把每个子 checkpoint 里已存的主题暴露出来 → 用返回结果的主题做校验 → **按主题组装**结果 → 最后才把调用方 ID 附着上去。对唯一且未变主题，30/30 全部恢复正确关联与下游输入，且**不重跑已完成工作、不改写旧 checkpoint**。
- **★续跑测试要能区分三种失败**：真正错配 / 输入顺序变了但关联正确 / 重复执行。只看"最终有输出"会把三种混成一种。
- **判据**：任何带 checkpoint 的续跑，验收必须包含"打乱派发顺序 + 部分完成"组合用例，并断言"结果主题 == 请求主题"；只断言 ID 存在/合法视为未验证。
- **提升层**：工作流（可恢复编排）/ 可复用 Skill（续跑归属校验三步：取主题→校验→再挂 ID）。触发词：checkpoint、断点续跑、结果错配、tool-call ID、按主题组装、部分完成恢复。

## r1483C-3 · 委派接口差异不稳健：可见性/摘要vs结构化/合并重读跨任务集没有一致效应（8,000+ 工作流、9 模型、7 层预注册）（来源：arXiv 2612.04274《What Survives Preregistered Testing in Multi-Agent Handoffs?》；2026-12-20 r1483C 实拉 abs；双键判重 `preregistered` 0 · `interface effect` 0）
（正文已下沉至 `references/knowledge-base.md`）

## r1483C-4 · 交接事故多发生在"收到之后怎么理解"：同名 agent 会自问自答，投递成功也算不出对错（来源：arXiv 2612.13980《Who Said That? Identity and Intent in Coding-Agent Handoffs》，12 个 Claude Code 案例；2026-12-20 r1483C 实拉 abs；双键判重 `self-message` 0 · `identity and intent` 0）
- **★实测事故**：两个后台 agent 同名 Alice，第二个给第一个发消息→收到自己的消息→报告"对方已回复"；投递成功，但它描述的往来从未发生。
- **★其它形态**：把冒烟测试完成报告当成对另一个问题的回答；命令跑在旧会话工作区、回复不写在哪跑；Auto 队友在无审批下完成写入。
- **判据**：交接验收问三件——**投递了什么 / 实际做了什么 / 哪条限制守住了**，并用系统记录核对 agent 自述；agent 名字必须唯一可辨。**提升层**：工作流／可复用 Skill。

## r1553B-1 · 大扇出用代码脚本不画图；"收集型子代理"不报完成、不能被 steer，结果必须显式收（来源：docs.openclaw.ai `tools/swarm`，300,078 B / 2,668 词，2026-12-23 r1553B 一手实拉；逐串命中 `Swarm orchestrates many sub-agents from a Code Mode script` / `there is no graph DSL or workflow format` / `about five or more similar children` / `Collector children (collect: true) send no completion notification, cannot be steered, and their results must be collected explicitly` / `Use outputSchema for structured results and groupId to group a batch` / `maxConcurrent` `32` / `maxChildrenPerGroup` `50` / `maxTotalPerGroup` `200` / `waitTimeoutSecondsMax` `600` / `The call default is 30 seconds`；全库 `collect: true` 0 · `no graph DSL` 0）
- **★规模决定形态，不是偏好决定形态**：一两个子代理用普通 `sessions_spawn`；**≥5 个同类子任务**才上 swarm，写法是普通 JS 控制流（`Promise.all` / `while` / `if`），**没有图 DSL**。→ 判据：为"能画出来"去套 DAG 框架，反而丢掉条件、重试、早停这些真正的控制逻辑。
- **★收集型子代理是"只回话不报信"**：`collect: true` 的子代理**不发完成通知、不能被 steer、结果必须显式收集**；结构化用 `outputSchema`，成批用 `groupId` 归组。→ 判据：给收集型子代理发"改个方向"的指令没有效果；忘了显式收结果＝白跑。
- **★扇出有三层硬顶＋单次等待上限**：单组同时跑 `maxConcurrent` 32、单组活子 `maxChildrenPerGroup` 50、单组一生总共可生 `maxTotalPerGroup` 200；`agents_wait` 单次最长 `waitTimeoutSecondsMax` 600 秒，**不给就默认 30 秒**。→ 判据：批量跑几十个子代理时任务"莫名没跑完"先查是不是超了组内活子上限（超出的在排队）或等待超时先返回。
- **★Code Mode 与工具权限是两个开关**：swarm 默认开，但 `agents.run/phase/log` 需要 Code Mode 打开，且请求方必须被允许用 `sessions_spawn`；目标 agent 还要在 `subagents.allowAgents` 白名单里，**不合规直接拒绝且不回落默认**。
- **判重**：`agent-guild` 的 `r1547B-1`/`r1400C-1` 讲嵌套委派四道上限与逐级回流；本条讲**平级大扇出的形态选择＋收集型子代理的静默语义**，重叠约 35%。
- **提升层**：工作流（扇出形态与限额规划）／可复用 Skill（收集器清单：outputSchema/groupId/显式收结果）／工具（swarm 限额与 Code Mode）。
- **r1588B-6** 已产出而主代理尚未取走的后台结果要在重启后补投：产出即入收件盒，别只放内存（来源：openclaw releases 2026.12.20 §Messaging；逐串命中 `Keeps a saved background command result from getting lost during a normal Gateway restart when the agent was busy and had not yet received it.`）→ 全文见 references/knowledge-base.md §r1588B-6；本行仅留路由。
- **r1588B-7** 嵌套子代理的提示装配：先保它自己的指令与更正，剩余预算再放原请求的尾部（来源：openclaw releases 2026.12.20 §Models and Providers；逐串命中 `Passes more of your original request to nested Claude CLI agents when space remains after their own instructions and corrections, so they can see instructions near the end.`）→ 全文见 references/knowledge-base.md §r1588B-7；本行仅留路由。
- **r1594C-5** 主代理自己跑构建与测试，别只因耗时就委派；结论要对照指令、区分测试与假设（来源：openclaw releases 2026.12.15 §Other QOL Improvements（PR #222550）；逐串命中 `check results against your instructions and distinguish tests from assumptions / run its own builds and tests rather than delegate them just because they take time`）→ 全文见 `references/knowledge-base.md` §r1594C-5；本行仅留路由。
- **r1595A-5** 等后续消息的子代理显示「暂停·等待消息」而不是还在忙，父会话侧栏也标出在等子代理（来源：openclaw releases 2026.12.12 §Web UI（PR #215948）；逐串命中 `A subagent waiting for a follow-up message gets a pause icon and a “Waiting for a message” label instead of looking busy / Shows when a chat is waiting for subagents`）→ 全文见 `references/knowledge-base.md` §r1595A-5；本行仅留路由。
- **r1595C-1** 顺序步骤自己干并自查，别为「复核」另起子代理；子代理留给并行与长任务（来源：openclaw releases 2026.12.12 §Other QOL Improvements（PR #215630）；逐串命中 `handle sequential steps and check their own work instead of starting another agent just to double-check / still recommends subagents for parallel work and long tasks such as builds or research`）→ 全文见 `references/knowledge-base.md` §r1595C-1；本行仅留路由。
- **r1597B-5** 被授权的 worker 可绕过父级直接给忙的兄弟 agent 递话，消息别只走父级单线（来源：openclaw releases 2026.12.17 §Messaging（PR #226998）；逐串命中 `Fixes messages failing to reach a busy sibling agent when an authorized worker sends guidance directly instead of going through the parent agent.`）→ 全文见 `references/knowledge-base.md` §r1597B-5；本行仅留路由。
- **r1598A-6** 子代理的兜底状态等父级回复写完再入历史（不打断缓存前缀）；重启可能多播一次（来源：openclaw releases 2026.12.18 §Other Bug Fixes（PR #228007）；逐串命中 `Waits until the parent finishes replying before adding a subagent’s fallback status to chat history / so the insertion no longer disrupts prompt caching / While delivery is pending, an intervening turn can see up to eight finished results / Restarting the Gateway during a history-only retry can trigger one extra automatic announcement`）→ 全文见 `references/knowledge-base.md` §r1598A-6；本行仅留路由。
- **r1599C-7** fork/关联聊天只继承没写的设置，显式指定的上下文窗口与思考档优先（来源：openclaw releases 2026.12.20 §Models and Providers（PR #231027）；逐串命中 `Keeps the context window and thinking level you choose when creating a fork or linked chat through the Gateway CLI or API.` / `Only settings you leave out come from the parent chat.`）→ 全文见 `references/knowledge-base.md` §r1599C-7；本行仅留路由。
- **r1609B-1~3** Demolab deep-research 编排：按宽度定扇出（窄题≤2/宽题3–5/慢模型2–3）+每代理独立视角与8–12步预算、到预算交片段+缺口；多数完成即取消掉队者、只做一次定向补搜、验证代理仅高风险重数据；交付用2句顶线+内联引用+显式Unresolved段、落文件后聊天只留指针（来源：google-gemini/demolab `skills/deep-research/SKILL.md` 551B，2026-12-25 r1609-B 实拉；逐串命中 `non-overlapping sub-questions` / `budget of at most 8 to 12` / `straggler` / `Unresolved section`）→ 全文见 `references/knowledge-base.md` §r1609B-1~3；本行仅留路由。
- **r1610B-2** Alma swarm 共享看板：post {seq,agent,text,time,channel,to,all,kind,refs}，@name 把消息打进对方会话、@all/@#channel/@you、#4 引用、[done] 完成、worker 可自招 helper；无 working/starting/待投递 3 分钟→monitor 发 stall 给 coordinator，间隔≥10 分钟且最多 3 次；快照仅最近 600 条+ETag 2s 轮询；alma-swarm 避开共享 ~/.agents/skills 防与内置 /swarm 冲突（来源：yetone/alma docs/swarm.md 975 字符，2026-12-25 r1610-B 实拉；逐串命中 `Stall monitor` / `no sooner than 10 minutes later` / `skillStaysOut`）→ 全文见 `references/knowledge-base.md` §r1610B-2；本行仅留路由。
- **r1610B-3** Alma legion 常驻小队：relay/pincer/race/cover 四阵型；squad 绑 objectives 测试命令+orders（预算/时限/worktrees/禁推 main）；reviewer 必须换 agent 交叉审；一个 squad 仅一 active op；briefing 默认需用户确认→battle 4s 状态轮询/30s 费用累计超限暂停；debrief 真跑 objectives 全过才 won，失败不放行，end 中性、lost 记负，rework 进 lessons 与 unit 记录；晋升门槛 RANK_WINS 0/1/3/6/10/15/22/30 且 Lieutenant 起胜率≥80%；objectives dir 相对路径禁 ..（来源：yetone/alma docs/legion.md 2,749 字符，2026-12-25 r1610-B 实拉；逐串命中 `reviewer uses a different agent from the first engineer` / `Reworks (--rework CALLSIGN) count against that unit record` / `RANK_WINS[i]`）→ 全文见 `references/knowledge-base.md` §r1610B-3；本行仅留路由。
- **r1610C-1** Lead 只指挥不动手：无写文件/跑程序工具（Bash 仅 alma+文本过滤），thread 独立上下文与工作副本，lead 只存引用 alma:/herdr: 按需 read；报告必写改了什么/查了什么及结果/没查什么及原因；done≠settled，PR 单列 review/merging/settled/ci_failed，CI 失败最多回灌 3 次、超一天不自动回；给人一条按 needs you/finished/running 分组的 digest（来源：alma docs/lead.md，r1610-C 实拉；逐串命中 `has no tools that touch files or run programs` / `Context by reference` / `One digest`）

## r1616A-3 · 工具名是原生审批契约的一部分：子代理派发与平级消息分两个工具，自动批准豁免不得扩到 peer 写（来源：omnigent-ai/omnigent `docs/session-messaging-tool-boundary.md`，SHA `2c5275b91a39ee6f4ad9798a60ce237392584c66`）
- **★两种消息、两种审批面**：`sys_session_send` 用于**有追踪的子代理工作**（完成后从 inbox 回结果），`sys_session_message` 用于**普通平级/自有会话消息**（轮询 status/history 取答复）。Smart Routing 会把 `sys_session_send` 预批准：Claude 写入 `--allowedTools`，Codex 设 per-tool `approval_mode="approve"`，Cursor 写 MCP `autoApprove`；这些豁免**不包含 `sys_session_message`，也不看目标父子关系**。
- **★为什么不能合并成一个工具**：若把 `sys_session_send` 扩展成也能给平级会话发消息，原有 blanket exemption 会让 peer 写入**静默获得自动批准**（用户共享的独立会话可能被其他经理写入）；服务器 owner/source 检查通过 ≠ 原生审批通过。**服务器授权与原生审批是两项独立检查**：server-policy ALLOW 不能替代 harness 原生权限。选项里"保留一个工具但按目标动态批准"要额外做 destination-aware gate；默认选择是**保留两个工具名**。
- **★判据/落地**：给子代理编排接消息工具时，按"是否有 parent 关系、是否要完成回执"分流；不要因实现复用而合并模型可见工具名；扩展现有自动批准工具的作用域前，必须重新验证 native consent 在 Chat/CLI 两条路径都覆盖目标；审批拒绝的目标不得产生事件，查找失败不得授予批准。
- **提升层**：工具（审批作用域）／工作流（子代理派发与 peer 消息分流）／可复用 Skill（自动批准工具扩容检查）。触发词：sys_session_send、sys_session_message、native approval contract、allowedTools、approval_mode approve、autoApprove、destination-aware gate。

## 编排型主会话（L2）：持久化 Main Agent 托管并行 Task 队列，子任务继承项目 Context，仅「待你拍板」才冒泡（来源：cxuanAI《无敌了！Claude 之父的十二个最强使用焚诀》https://mp.weixin.qq.com/s/x4vP0vjsexIiq6Qnmeip7g 2026-12-28 实拉，转述 Boris Cherny 12 条用法第 1 条）
- **★Projects 分两层，先判自己在哪层**：`L1 容器型 Project` = Workspace + 共享配置 + 人类主管多条 Session（同一项目开多个 CLI / 多个会话平铺轮巡，本质没变、分散注意力）；`L2 编排型 Project` = 持久化 Main Agent + 自动托管并行 Task 队列 + 冒泡式人机交互确认。→ 判据：缺「主控自动拉子任务 + 子任务回执汇总」的仍属 L1 容器，多开几个会话不叫编排。
- **★L2 三件构成**：① 只跟一条主对话（总控）说大块目标 / 需求列表 / 一堆 Bug，它自己拆解、派活、跟踪并汇总总表；② 主控自动并行拉起并托管子任务线程（不手动开新会话、不挨个轮巡 Session），只有某条子任务真需人拍板时才标 `Waiting on you` 向上冒泡；③ 项目 Context（仓库、规则、长期背景）沉淀一处，主控 fork 的每个子任务自动继承，不用反复交待。
- **★原生 L2 缺失时的自制四步**（以反重力为例，其它 Coding Agent 同构）：① 项目目录加进 Project + 权限改 Auto + 开 Prevent Sleep 防长任务休眠；② Context 落成仓库文件：根 `AGENTS.md` 交代结构 / 构建命令 / 约定，分模块规范进 `.agents/rules/`，主控与并行 Worker 自动读取继承；③ pin 一条主对话当总控 + `/swarm` 派具名并行 Worker（配 `@verifier` 核对每条结论对应的真实文件路径）再汇总；④ 开 Remote Control 扫码绑手机端，离开工位可远程接管、云端与本机一键切换。
- **★日常主对话三命令**：`/btw` 中途追问细节、`/compact` 大活干完后压缩上下文、`/learn` 自动沉淀永久规则。
- **分工**：既有条管「是否并行 / 并行形状 / 隔离 / 收摊 / 难度重估」；本条管 **Project 两层的形态判定与 L2 编排工作台的四件构成**，重叠约 30%。→ **提升层**：工作流（主会话编排形态）／可复用 Skill（L2 工作台四步搭建清单）。触发词：L1 容器型、L2 编排型、Waiting on you、冒泡确认、托管 Task 队列、/swarm、/btw、/compact、/learn。

## 与现有技能分工
| 场景 | 走哪 | 本技能只补什么 |
|---|---|---|
| 领域角色路由（8 岗分派） | `personal-ai-employees` | 它管"派给哪个领域角色"；本技能管"是否 / 如何用 Agent 工具并行做" |
| 跨Agent共享记忆 / 交接 | `agent-guild` | 子Agent共享身份 / 规则 / 记忆走它；本技能管运行时委派纪律 |
| 子任务需规约驱动实现 | `wb-spec-driven` | 每个子任务落地可交给它的计划-实现-验证循环 |
| 子任务内部失败根因 | `wb-debug-loop` | 子Agent内部排障走它，本技能不管具体排障 |
| 主控分诊/拓扑/任务书/验收（DSH 调度器纪律） | `agent/dsh-lead-dispatch` | 合并自插件 @linxin666/dsh-liangshen 的调度器纪律（2026-12-29） |
| 群策公告板编队（@名字 提及/审计者/调研投票） | 本技能内「群策公告板编队」节 | 合并自 agent/dsh-swarm-orchestration（原插件 dsh-swarm-board@0.17.2） |

## 群策公告板编队（合并自 agent/dsh-swarm-orchestration；原插件 dsh-swarm-board@0.17.2）

与上方「拆→派→汇总」同为委派路线，差别在成员互相可见、共享一块公告板——适合互相依赖、需要连续对齐的研究型任务；纯并行互不搭话的活仍走上方四条。

协议八条（压缩；全文下沉 references/swarm-board-protocol.md）：

1. 一名协调者先立目标再拆活，每名成员范围不重叠。
2. 成员各在自己的子会话运行；协作全走共享公告板，交流用 @名字 点名。
3. 成员完成进空闲不下线，提及即唤醒，完成通知把协调者带回。
4. 必配一名审计者：复述用户原始要求，对照简报当场指出拆分偏差（误读/加戏），不留到最后。
5. 成员 provider 必须能收后续消息（continuable 的 spawn/fork），一次性 provider 开工前直接拒。
6. 存活成员 1–32（常配 8）；一个对话同时只跑一群；只有根会话能启停。
7. 调研模式：每成员一个独有概念，各自研究后投票，协调者应用计票。
8. 计划门禁（可选）：协调者先交成员简报，审计者放行前不启动任何成员。

原生落地（插件已移除）：team_task_create 建共享任务板记目标/blocked_by/预期写入域（板是记账不是第二调度者）；每名成员一名可延续 subagent，提醒用 send_message；审计者 = 多建一名只读复核成员；主代理最终逐条验收（子代理报告是证据不是结论），审计者报出的偏离未处理不许交付。

## r1243B-2 · 被停的子代理不再自报完成，改由父收一条系统通知（来源：同上 `tools/subagents/operations` 3,539 词；逐串命中 `Stopped children never deliver their own completion` / `queues one system notice for the parent session` / `It does not start a turn`）

- **停止会切断自报链路**：被显式 Stop 取消的子代理**永远不再投递自己的完成结果**；系统改为向父会话队列里排**一条系统通知**，点名被取消的子代理和结束它们的 Stop 类型，但**不启动新回合**——父在下一回合才读到它。判据：父必须把“这条通知”当成子代理的终态凭据，读到后先去查它们的会话，再决定补做还是收尾。
- **“放行”不是“收摊”**：父回合正常完成、`sessions_yield`、或超时，都**不会**自动取消已接受的子代理——它们保持独立继续跑。判据：**交付前要显式对账**，别默认“父答完=子都停”。
- **对账靠 runId，不靠感觉**：派发时就把 `runId` / `childSessionKey` 记进任务台账；父收尾前按 runId 查一遍是否有被停未报的子代理，并检查它已经改动的文件或外部动作，再决定重派还是继续。判据：**“安静”不等于“完成”**，把静默当完成等于把没干的活记成干完了。
- **提升层**：工作流（收尾前的子代理对账）/ 可复用 Skill（Stop 通知的读取与对账写法）。

## r1254A-3 · 审计算力按“步骤”配额，不按总量摊；开跑前先交预算单并征得同意（来源：同上 README·`Which workflow finds what` 与 `Which setup to use` 两表；逐串命中 `one agent per unit (about 12 files each)` / `1 agent per 10 findings` / `7-9 agents` / `about 20 agents` / `about 1 + 10-25 agents` / `one agent per finding, up to 10` / `up to 3 agents` / `120-150 agents, 6-9 h` / `It asks before it starts agents`）

- **★配额挂在具体步骤上**：单元审查 1 agent / 约 12 个文件；二次复核 1 agent / 10 条发现；跨单元 7–9；生命周期约 20；入口点 1 + 10–25；变体搜索每条中危以上 1 个、上限 10；历史透镜 ≤3；六阶段 120–150、6–9 小时。总量是这些的和，不是先定总数再往下摊。→ 判据：**按步给额，才知道钱花在哪一步**；按总量摊，会把预算摊给不需要深挖的步骤。
- **★开跑前先交预算单**：步骤清单、agent 数、预计时长、预计成本，以及“要不要把公开包名发给漏洞库、要不要拉依赖源码”这类需授权动作，逐项等人点头。→ 判据：**委派前不报预算，等于让用户为未知账单签字**。
- **★高成本步骤要有触发条件**：二次单元 pass 只对“第一遍留下最多空白的那三分之一单元”（或全量）跑；两次全量审计只留给高风险代码；六阶段只在需要沙箱复现／覆盖账本／逐条独立核验时启用。→ 判据：**默认全档位 = 默认烧钱**；档位要由风险与缺口触发。
- **★复核成本随发现数线性给，不随代码量给**：发现越多，复核越按“每 10 条 1 个 agent”加人，否则复核会退化成批量盖章。→ 判据：**发现数与复核人力失衡时，`confirmed` 的含义会被稀释**。
- 与既有条分工：既有条管“该不该拆、拆给谁、怎么回报”；本条补**按步骤的算力配额、开跑前预算单、成本档位的触发条件**，重叠约 35%，独有增量 >60%。
- 提升层：工作流（委派预算）/ 工具（`--second-pass` 排名）/ 可复用 Skill（预算单模板）。触发词：agent per unit、per 10 findings、budget before agents、second unit pass、6-9 h、120-150 agents。
