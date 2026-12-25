---
name: agent-capability-assembly
display_name: Agent 能力装配
version: 1.48.26
modules: OI,KI
agent_created: true
module: OI
description: 规范给 agent 装配「指令 + 知识 + 工具」：指令写行为与检索触发句、活数据进表常量进文件、工具细粒度且参数三态。适用：配置知识库与工具、划分指令/知识边界或排查工具未留痕/知识不被查。不适用：写单个 SKILL.md 文本（转 wb-skill-authoring）或搭建 MCP 服务端（转 mcp-builder）。
---
# Agent 能力装配
**一句话结论：能力面 = 指令（怎么做/何时查）+ 知识（什么是真的，按需检索）+ 工具（单个动作、参数三态、关键步骤做成可审计的 flow）；四样混在一起就是既贵又查不到、也留不下痕。**
## r1390A-1（全文已下沉）
- 完整内容见 `references/knowledge-base.md` 同名节，正文只留判定句：**指令管行为、知识管事实；常变数据进活表；检索触发句必须写进指令**。
## r1390A-2 · 工具挂单个动作不挂整个应用；入参三态钉住必须精确的；必须每次一样的步骤做成 flow 当工具
- **来源**：Activepieces《Agent Tools》（…/agents/tools.md，4,242 B，2026-12-17 r1390A 实拉；命中 `You attach individual actions, not whole apps. An agent given Send message can post to Slack and nothing else` / `Let agent decide … Set value myself … Leave empty` / `When part of a job has to happen the same way every time, build that part as a flow and hand it over` / `The agent chooses the moment. The flow guarantees the steps`）。
- **★授权单位是动作不是应用**：挂"发消息"就只获得发消息的能力，拿不到整个 Slack 的其他动作——这比事后靠提示词约束更硬。
- **★每个入参三态**：agent 自己写 / 我钉死 / 留空。示例用法是"频道钉死、正文交给 agent"——把不可协商的部分（目标频道、账号、路径）钉在配置里，别指望模型每次记得。
- **★flow as tool 是最被低估的一档**：一段每次都必须一模一样执行的步骤（校验、归档、发版检查）做成 flow 交给 agent；agent 只决定"什么时候做"，步骤由 flow 保证。模型自由度与确定性在同一次调用里分工。
- **★外接 MCP 先验后挂**：加服务器时平台会立刻列出它的工具，先确认能列出来再接给 agent 依赖——把"接上才发现不通"提前到装配阶段。
- **判据**：出现"同一个动作每次做法都不一样"⇒ 抽成 flow；出现"某参数总被写错"⇒ 改成钉死；出现"给了太多权限"⇒ 拆成单个动作。**提升层**：工具（能力面与参数面）/ 工作流（确定性步骤下沉）。
## r1390A-3 · 审计按"写动作"记账、不记读与入参值；未标记读写的工具是天然盲区
- **来源**：同上（命中 `Actions leave a record … Reads are left out, so the log stays about what changed rather than what was looked at, and the values the agent passed to the action are never stored` / `MCP server tools carry no read-or-write marking … If you need a trail for a step, use a piece action or a flow`）。
- **★审计口径是"变了什么"不是"看了什么"**：每条记录含 agent、应用、动作、所用账号、以及来源（聊天/agent 页/流程步骤）；读操作整体不入账，入参值一律不落库——避免日志变成敏感数据的第二份副本。
- **★失败的尝试也留痕**：成功与失败都有一行，报错的尝试不会从记录里消失（"没记"和"没做"必须分得开）。
- **★盲区由工具类型决定**：单动作（非读）与 flow 有记录；MCP 工具、agent 自写自跑的代码、agent 发出的邮件都没有——因为 MCP 工具不带读写标记，全记会把日志淹在查询里。
- **判据**：需要事后解释"这步谁做的"⇒ 把该步放进单动作或 flow，别放在 MCP/自写代码里；审计缺失先查工具类型，而不是怀疑日志坏了。**提升层**：工具（可审计原语的选择）/ 工作流（留痕点的设计）。
## r1391A-1 · 一段流程能不能抽成可复用单元：单入/单出边界 + 连续且含全部中间节点 + 无触发节点
- **来源**：n8n《Convert to sub-workflows》（docs.n8n.io/build/flow-logic/convert-to-sub-workflows.md，5,560 B，2026-12-17 r1391A 实拉；逐串命中 `The selection must be continuous and must connect to the rest of the workflow from at most one start node and one end node` / `Must not include trigger nodes` / `Only a single node in the selection can have incoming connections from nodes outside of the selection … can't be a Merge node` / `Only a single node in the selection can have outgoing connections … (it can't be an If node for example)` / `The selection must include all nodes between the input and output nodes`；功能自 1.97.0 起提供）。
- **★四条前置**：选区连续；不含触发节点；**只有 1 个节点接外部入边**（且不能是多路合并节点）；**只有 1 个节点接外部出边**（且不能是多分支节点）；输入到输出之间不得漏节点。
- **判据**：想把某段流程固化成可复用工具前先跑这四条——有两条以上外部入边（多路合并）或分叉出口（If/Switch），说明这段还在做"分发/汇聚"，此时抽出来会把路由职责藏进工具内部，调用方再也看不到分支。
- **提升层**：可复用 Skill（复用单元的可抽取性判据）+ 工作流（模块边界）。
## r1391A-2 · 抽取后三样东西会悄悄失效：类型约束默认全放开、位置引用要改固定索引、执行序回到默认
- **来源**：同上（逐串命中 `You must set type constraints for input and output manually: By default, sub-workflow input and output allow all types` / `Accessor functions like first(), last(), and all() require extra care` / `n8n adds suffixes like _firstItem, _lastItem, and _allItems` / `The itemMatching function requires a fixed index … You can't use expressions for the index value` / `Uses v1 execution ordering: New workflows use v1 execution ordering regardless of the parent workflow's settings`）。
- **★三条漂移**：① 抽取后输入/输出**默认接受任意类型**，原流程里的隐式类型约定消失，必须在新单元入口/出口手动声明；② `first()/last()/all()` 靠加 `_firstItem`/`_lastItem`/`_allItems` 后缀"保意"，不保证语义等价，需实测；③ `itemMatching` 的索引**必须是固定数字**，不能写表达式；④ 新单元执行序回到默认 v1，与父流程设置无关。
- **判据**：抽完必须做三件复核——声明输入/输出类型、逐个验位置型表达式（第几条/最后一条）在新上下文的结果、确认执行序。**"搬过去能跑"不等于"搬过去同义"**。
- **提升层**：工作流（抽取后的契约复核）+ 工具（参数类型声明）。

## r1391A-3 · 失败载荷有两种形状，且字段会按条件缺失——错误入口不能假定 execution 一定在
- **来源**：n8n《Handle errors gracefully》（docs.n8n.io/build/flow-logic/handle-errors-gracefully.md，5,551 B，同轮实拉；逐串命中 `execution.id: requires the execution to be saved in the database. Not present if the error is in the trigger node of the main workflow, as the workflow doesn't execute` / `execution.retryOf: only present when the execution is a retry of a failed execution` / `If the error is caused by the trigger node of the main workflow … the data sent to the error workflow is different. There's less information in execution{} and more in trigger{}` / `WorkflowActivationError` / `You can use the same error workflow for multiple workflows` / `Stop And Error`）。
- **★A 形（执行期失败）**：`execution{ id, url, retryOf?, error{message,stack}, lastNodeExecuted, mode }` + `workflow{id,name}`；`id`/`url` 仅当执行已落库才有，`retryOf` 仅重试时有。
- **★B 形（触发期失败）**：主流程根本没跑，`execution{}` 信息更少、`trigger{ error{ name: WorkflowActivationError, node, timestamp } }` 承担主要信息。
- **判据**：告警/自愈脚本必须先判"有没有 execution.id"再取字段，缺字段时降级用 `trigger.error.name` + `lastNodeExecuted`；按"必须有 execution ID 才算失败"写条件会漏掉整类触发期故障。一个处理器可供多条流程共用；需要演练时用 `Stop and Error` 节点主动制造失败。
- **提升层**：工具（失败信号解析）+ 工作流（告警去重与演练）。

## r1392C-1 · 护栏要挂在四个检查点上，只管"用户说的话"等于把工具返回值这一路放空
- **来源**：n8n《Guardrails and approvals》（docs.n8n.io/build/build-and-manage-agents/guardrails-and-approvals.md，10,148 B，2026-12-17 r1392C 实拉；逐串命中 `Where it runs … User messages agent / Agent responds to user / Agent calls a tool / Tool responds to agent` / `n8n selects all four by default, and you must keep at least one` / `Use Run on all tools … This applies to the two tool events` / `If human review is off on the instance, the agent's guardrails don't run`）。
- **★四检查点**：① 用户消息进 agent；② agent 回用户；③ agent 调工具（出方向）；④ 工具回 agent（入方向）。默认全开、至少留一个。
- **★`Run on all tools` 只管③④两个工具事件**，改这个开关不影响①②。
- **判据**：只配"用户输入检查"的 agent，被网页/文件/RAG 里的指令带跑时一路无阻——间接注入走的是④；要给"读外部内容"的 agent 加护栏，④必须开。
- **提升层**：工作流（检查点清单）+ 工具（护栏挂载位置）。

## r1392C-2 · 三档响应不是都能用：模式类可"涂掉继续"，模型类与自定义只能"拦"或"送审"
- **来源**：同上（逐串命中 `Block execution` / `Redact the match` / `Send to review` / `Pattern-based types (keywords, PII, secret keys, URLs) support all three` / `Model-based types (jailbreak, NSFW, topical alignment) and custom workflow guardrails support Block execution or Send to review`）。
- **★能力矩阵**：模式匹配类（关键词、PII、密钥、URL）三档全支持；模型判定类（越狱、NSFW、话题漂移）与自定义工作流只有 Block / Review，**没有"只抹掉命中片段就继续"**。
- **★推论**：想要"脱敏后照常跑"（如日志里的邮箱抹掉继续），只能用模式类；用模型类判"话题漂移"就只能整条拦下或转人工。
- **判据**：配置里选了 Redact 却只给模型类，等于选了个平台不会执行的响应——要么换类型，要么改 Block/Review。
- **提升层**：工具（护栏能力边界）+ 工作流（响应档位选型）。

## r1392C-3 · 护栏是 fail-open 的：人来不了就放行，实例关了人工审核就全不跑
- **来源**：同上（逐串命中 `Agent guardrails and budgets are available from n8n 3.7.0` / `in Preview and may change in future releases. Avoid relying on them in production` / `If human review is off on the instance, the agent's guardrails don't run` / `If a review request can't reach a reviewer, the tool call continues` / `For an MCP server tool, set Require approval to Ask all or Ask selected`）。
- **★两处静默失效**：实例级"人工审核"关闭时，**护栏压根不运行**（不是拦不住，是没跑）；审批找不到人时**工具调用继续**，即 fail-open。
- **★还有版本门槛与成熟度**：3.7.0 起才有，且处 Preview、官方明说别在生产依赖。
- **判据**：别把护栏当唯一闸门——硬边界要另配（工具白名单、只读凭据、出站 URL 白名单）；对 MCP 工具用 `Ask all` 保底而不是逐个挑。
- **提升层**：工作流（纵深防御分层）+ 工具（审批路由）。

## r1394C-3 · 记忆注入只在"有人对话的持久会话"里发生：无头跑、心跳、子代理一律不注入
- **来源**：docs.openclaw.ai/concepts/active-memory/how-it-works（243,344 B，同轮实拉；逐串命中 `Surface / Runs active memory?` 表中 `Headless one-shot runs No` / `Heartbeat/background runs No` / `Sub-agent/internal helper execution No` / `Inter-session messages and child completion deliveries do not run Active Memory ... uses their typed delivery origin to skip recall` / `If the connection between the query and available memory is weak, it returns NONE and the main reply proceeds without extra context` / `Intentional no-intent skips and unavailable recall add only a fixed, bounded outcome note` / `escalate Default. Run only for recall intent when lane 1 has no strong hit` / `off Disable deep recall ... The rule-based trusted-trigger lane remains available in off mode` / `It cannot widen Remember across conversations: that product setting remains private-only even when advanced Active Memory is allowed in groups or channels`）。
- **★两段式触发**：先走**规则式可信触发**，命中强匹配就直接注入**有界隐藏上下文**；弱匹配才问"是否有回忆意图"，有意图才起**深度回忆子代理**（只能调配置好的回忆工具），无相关就返回 `NONE`，主回复照常进行。
- **★注入面是有白名单的**：持久 UI/网页会话、同一持久会话上的其它交互渠道才跑；**无头一次性、心跳/后台、通用内部 agent 命令、子代理/内部 helper** 全都不跑；**跨会话消息与子完成投递**即使出现在可见会话里也不跑（靠 typed delivery origin 跳过），之后的人工消息才恢复资格。
- **★"没注入"不等于"忘了"**：弱匹配/无可回忆时只加一条**固定长度**的结果注记，不是错误也不是降级。
- **★开关只暂停不卸载**：`/active-memory off` 只暂停该会话两条路径；`config.mode=off` 关深度回忆但**规则式触发仍在**；`allowedChatTypes` 可以放开高级路径到群聊，**但不能放宽**"跨会话记忆仅限私聊"这条产品边界。
- **判据**：给自动化/定时任务写提示词时别假设有记忆注入——这条路径按设计不跑；需要跨轮上下文就显式带进 payload。
- **提升层**：模型（上下文注入面）+ 可复用 Skill（记忆可用性判定）。

## r1397B-3 · 工具发现面：语义检索胜过翻目录，命中不够就返回空，不许凑（来源：Activepieces《Tool search》`https://www.activepieces.com/docs/mcp/tool-search`，180,493 B，2026-12-17 r1397B 实拉；逐串命中 `Tool search lets an AI agent find the right piece action or trigger by describing the task in plain language. Instead of paging through a catalog of hundreds of pieces, the agent calls` / `descriptions written specifically for agents. At query time the task description is embedded and compared against that index, and matches below a relevance threshold are dropped rather than padded` / `an empty result genuinely means nothing in the catalog fits, so the agent can say` / `Lexical catalog search — the tools stay available, but matches are keyword-based` / `If either is missing, tool search serves keyword mode instead of failing` / `The search index is built automatically on startup and kept in sync with the piece catalog`）
- **★工具多了不靠"全量挂载"，靠"按任务描述检索"**：目录上百个件时不翻页，agent 用**自然语言描述任务**检索动作/触发器；索引是**专为 agent 写的描述**的嵌入，查询与索引比相似度。
- **★阈值以下直接丢弃、绝不补齐**：低于相关度门槛的匹配被丢掉而不是"凑几条"，**空结果是真的没有**——agent 可以据此回答"目录里没有能干这事的件"，而不是硬用一个相似件。→ 判据：给 agent 的工具检索接口，宁可空也不许填充 Top-K。
- **★检索失败降级为关键词，不是报错**：向量扩展缺失时**保留工具可用性、切关键词模式**（先保证能干活），索引在启动时自动建并与件目录同步，无需手工维护。
- **★"知识告诉它能查什么，指令告诉它什么时候查"**：把"何时去检索"写进指令/提示，别指望检索层自己判断时机。
- **判重**：本节 r1394C-3 讲记忆注入面白名单，`knowledge-governance` 讲检索与分块；本条讲**工具目录的发现面**（语义检索/阈值不补齐/关键词回退/索引同步）。
- **提升层**：工具（工具发现接口）／工作流（"先检索再装配"的顺序）／可复用 Skill（工具多时的装配流程）。

## r1400B-2 · 提问工具的可得面与降级：只有 primary 会话能问，没有提问面的通道退回普通文本（来源：docs.openclaw.ai `tools/ask-user.md`，16,147 B，2026-12-17 r1400B 实拉；逐串命中 `ask the human one to three structured questions` / `It is for decisions that genuinely belong to the user, not routine confirmation or information the agent can derive` / `Hidden subagents, ACP sessions, and other non-primary runs do not receive it, and an explicit tool denial still takes precedence` / `the agent asks in ordinary plain text instead of calling ask_user` / `Skipped or expired questions keep their wording alongside the outcome` / `A pending question from a direct child session also docks in the parent chat, marked Asked by` / `Answering a question does not grant the agent additional permissions` / `The agent must not add an Other option to the authored option list` / `Never answer ask_user with a credential`）
- **★只问“真属于用户”的决策，最多 1–3 个结构化问题**；例行确认、以及能从请求/代码/默认推出的信息不许占用提问位。
- **★可得面是硬边界**：只有 primary 会话（含可见子会话）在支持提问的表面上才有；**隐藏子 agent、ACP 会话与其他非 primary 运行拿不到**，显式工具禁用优先。
- **★没有提问面的通道要降级**：ACP 桥、iMessage、Mattermost、Signal、WhatsApp 等改**用普通文本提问**（审批反应是另一套，仍然可用）。
- **★跳过与过期保留原措辞**（不静默消失）；子会话的待答问题会停靠父会话并标 `Asked by` 链到子会话，收起面板不等于取消，两个会话答的是同一个问题。
- **★答一个问题不等于给权限**：答案归属“正在等的那一回合”，无关新回合、分支变更、撤销授权都会让旧回合无法追加；**凭据绝不走提问**，走掩码 secrets。
- **★自由文本 `Other` 由平台自带，作者不许在选项里再加一个 Other**。
- **判据**：子 agent 里调提问工具没反应 ⇒ 它在非 primary 运行，改用文本或交回主会话；人答了但 agent 没继续 ⇒ 查那一回合是否已被新消息或授权变更顶掉。**判重**：`r1263B-2`／`r1282C-3` 讲“首答即闭、按钮即分支”的交互结局，本条讲**谁有权问、在哪问、没有提问面时怎么退**，重叠 <40%。**提升层**：工具（提问工具可得面）／工作流（交互降级预案）。

## r1402B-4 · 审批订阅是"逐次 opt-in"的临时面：重订阅不带即撤、准备期变化整段回滚、重放有界且过期先对账（来源：同上页，同轮实拉；逐串命中 `Pass includeApprovals: true to also receive sanitized session.approval lifecycle events` / `The subscribe response then includes a bounded pending approvalReplay; it is authoritative when truncated is false` / `Reconnect requests for the same session and reviewer share a bounded, revision-checked replay` / `The opt-in is per subscribe call, not sticky: re-subscribing to the same session without includeApprovals: true removes an existing approval subscription` / `this opt-in requires operator.admin, or operator.approvals on a paired device` / `If visible approval state changes during preparation, the Gateway returns UNAVAILABLE and rolls back the provisional subscription so the client can retry` / `Expired approvals are reconciled before selecting the pending replay` / `Approval activity outside that session and reviewer does not invalidate the replay`）
- **★审批事件是"订阅时才存在"的临时面**：不传 `includeApprovals: true` 就收不到；**它不是粘性状态**——同一会话重订阅时漏掉该参数，等于**主动撤掉**已有审批订阅。
- **★权限比读会话高一档**：该 opt-in 除了会话读权，还要 `operator.admin`，或在配对设备上具备 `operator.approvals`。
- **★重放要"有界 + 带修订校验"**：订阅回包里带一批待批 `approvalReplay`，`truncated:false` 才算权威；同会话同审阅者的重连共享有界重放，按修订校验取用。
- **★准备期状态一变就整段回滚**：准备过程中可见审批状态变化 → 返回 `UNAVAILABLE` 并**回滚临时订阅**，让客户端重试；不许"半订阅"留在那里。
- **★过期审批先对账再选重放**：到期项由审批写者先结清，再挑待批；**该会话与该审阅者之外的审批活动不会让重放失效**（别把别的会话的动静当成本会话失效）。
- **判据**：客户端"重连后收不到审批了" ⇒ 先查重订阅是否漏了 opt-in；"重放里混了已过期的" ⇒ 查对账在前还是在后。与 `system/rule-gate-authoring` r1397B-4（审批门的绕过面，重叠约 25%）分工：那条管**谁能绕过审批**，本条管**审批事件的订阅面与重放一致性**。
- **提升层**：工作流（人机审批接入）/ 可复用 Skill（订阅式审批检查单）。触发词：includeApprovals、approvalReplay、revision-checked、not sticky、operator.approvals。

## r1402C-2 · 能力装配的所有权分割：核心管编排/回退/配置/凭据，插件只管厂商行为；扩展必须"类型化可选"（来源：docs.openclaw.ai `plugins/architecture-internals/runtime-helpers.md`，8,341 B，2026-12-17 r1402C 实拉；逐串命中 `Keep TTS policy, fallback, and reply delivery in core` / `Use speech providers for vendor-owned synthesis behavior` / `Keep orchestration, fallback, config, and channel wiring in core` / `Keep vendor behavior in the provider plugin` / `register one typed media-understanding provider instead of a generic key/value bag` / `Additive expansion should stay typed: new optional methods, new optional result fields, new optional capabilities` / `toolsAlsoAllow accepts exact, uniquely owned tool names registered by the calling plugin. Core and ambiguous names are rejected` / `It is additive to the normal profile, but operator allowlists and denies remain authoritative` / `OpenClaw only honors those override fields for trusted callers` / `Untrusted plugin subagent runs still work, but override requests are rejected instead of silently falling back` / `Plugin-created subagent sessions are tagged with the creating plugin id ... may delete those owned sessions only; arbitrary session deletion still requires an admin-scoped Gateway request`）
- **★一条分界线切两类代码**：**策略/回退/配置/凭据/通道编排留在核心**，**厂商特有行为留在插件**。→ 判据：同一个回退逻辑在核心和一个插件里各写一遍 ⇒ 早晚两套口径；插件里出现凭据解析 ⇒ 越界。
- **★扩展只能"类型化可选"**：加能力用**新的可选方法 / 可选返回字段 / 可选能力**，不要塞进**泛型 key/value 包**；媒体理解要"一个带 capabilities 的类型化 provider"，不是一个万能字典。
- **★覆盖权限只对可信调用者生效，且失败方向是"拒绝"**：不可信插件的 `provider`/`model` 覆盖请求**被拒而不是静默回落**；`toolsAlsoAllow` 只接受**调用方插件自己唯一拥有**的精确工具名，**核心工具与歧义名一律拒**，可加性之上 **operator 白名单/禁用仍最高**。
- **★子会话的删除权按"谁创建"**：插件创建的子会话打上创建者 id，**只能删自己拥有的**；删任意会话仍需管理员级网关请求。
- **判据**：插件"能改模型但改了没生效" ⇒ 查是否走了静默回落（应该是显式拒绝）；"加了个能力结果 schema 炸了" ⇒ 查扩展是不是塞进了非类型化包。与 `system/mcp-builder` 的工具契约条款（重叠约 30%）分工：那条管**对外暴露什么**，本条管**核与插件谁拥有哪一段**。
- **提升层**：工作流（插件评审清单）／可复用 Skill（所有权分割表）。触发词：core owns orchestration、vendor-owned behavior、typed provider、toolsAlsoAllow、untrusted override rejected、owned sessions only。

## r1404B-1 · 技能的三态要分开查：库存、就绪、可见；`always` 越过依赖门但越不过 OS 硬过滤（来源：docs.openclaw.ai `tools/skills.md`，55,039 B，2026-12-17 r1404B 实拉；逐串命中 `Skill inventory, skill readiness, and skill visibility are related but different` / `Inventory answers whether OpenClaw discovered the skill in a configured root or bundled source` / `Readiness answers whether the current runtime can satisfy the skill's declared requirements, such as binaries, environment variables, config paths, operating system constraints, or reachable node-hosted capabilities` / `Visibility answers whether a ready, eligible skill is exposed to the selected agent after agent allowlists, invocation flags, and session snapshot rules are applied` / `A skill can be present in inventory but still not ready or visible` / `bypassing requires.bins, requires.anyBins, requires.env, and requires.config` / `always does not override this filter` / `Fresh dependency checks detect binaries installed into directories already on PATH. This does not refresh an existing session's skill snapshot`）
- **★三态是三个独立问题，不能用"有没有这个技能"一句回答**：**inventory**＝有没有被某个根/内置源发现；**readiness**＝当前运行时能否满足声明的二进制、环境变量、配置路径、OS、可达的节点能力；**visibility**＝通过 agent 白名单、调用标志、会话快照规则后**是否暴露给这个 agent**。判据：配置里有、agent 里没有 ⇒ 先定位是哪一态被挡。
- **★`always` 只越依赖门，不越平台门**：`always: true` 会跳过 `requires.bins`/`anyBins`/`env`/`config`，但 `os` 是硬过滤，`always` 不覆盖；缺 `metadata.openclaw` 的技能默认恒可用（除非显式禁用）。
- **★依赖检查有"新鲜度差"**：新会话会重查前置，能发现装进**既有 PATH 目录**的二进制；但**不会刷新已存在会话的快照**——同一会话里"刚装完却仍看不见"是预期行为，换新会话或显式刷新才对。
- **★调试入口只有一个**：技能出现在配置却不出现给 agent、或缺工具/凭据/宿主能力时，用 `openclaw skills check` 按三态逐层判，不靠翻日志猜。
- **判重**：`does not override this filter` 仅 2 处（workbuddy r321A 讲修订），说明"三态分离 + 新鲜度差"未落地；与 `wb-skill-authoring` 的前置声明条款重叠约 30%（那条讲怎么写 requires，本条讲**运行时如何逐层判**）。
- **提升层**：工具（`skills check` 三态判读）／工作流（能力装配前的可用性核查）。触发词：inventory vs readiness vs visibility、always 不越 os、fresh check 不刷旧快照、metadata.openclaw。

## r1405A-3 · 能力包用一份清单声明全部依赖：技能二选一、共享件必须精确匹配、缺依赖的定时任务默认暂停（来源：同上批次实拉 `cli/templates.md`；逐串命中 `CLAW.md is the sole configuration entry point` / `Each entry selects either a bundled package-relative folder with `path`, or an exact ClawHub release with `ref` and `version`; do not combine those forms` / `Shared plugins and MCP servers must match existing declarations exactly or Add reports the conflict without replacing them` / `Automations start paused if a plugin needs setup or a required environment variable, HTTP header or MCP OAuth authorization is missing` / `An `every: 0m` declaration stays disabled`）
- **★单一入口、分区声明**：`CLAW.md`（前置 YAML + 正文=新 agent 的 `SOUL.md`）是**唯一配置入口**：`agent` 放本体设置，`skills`/`plugins`/`mcpServers`/`automations` 分层声明；退役键（`packages`/`profiles`/`metadata.openclaw.config`/`cronJobs`）**直接拒并给迁移指引**，不做静默兼容。
- **★技能条目二选一**：要么 `path:` 指向包内相对目录，要么 `ref` + `version` 指向精确发布版，**不可混用**；未声明的技能目录不安装、也不计入依赖。
- **★共享件冲突不替换**：共享插件与 MCP 服务器必须与既有声明**逐字匹配**，否则 Add **报冲突并原样保留**，让用户自己决定。
- **★缺依赖就暂停，不降级**：自动化在插件未配置、必需环境变量/HTTP 头缺失或 MCP OAuth 未授权时**以暂停状态落地**，勾选与提示词保留；已声明的投递（delivery）被接受但**不自动生效**，需装完后到设置里开；`every: 0m` 保持禁用；`HEARTBEAT.md` 转成区间自动化且要求 UTF-8、≤256 KiB。
- **★密钥用引用不是明文**：`env` 用 `${API_KEY}` 形式引用；远程 MCP 只声明 `headerInputs` 要求哪些头，Add 后**留空待填**。
- **判重**：`CLAW.md`、`headerInputs` 0 命中；`bootstrapFiles` 库内 29 处属引导文件概念，本条独有增量是**声明式依赖与"缺即暂停"**（独有 ≥45%），合并保留。
- **提升层**：可复用 Skill（能力包清单规范）／工作流（可复制 agent 的交付）。触发词：CLAW.md、sole configuration entry point、path vs ref、conflict without replacing、start paused、headerInputs、$ {API_KEY}。

## r1405C-1 保留 ID 冲突与"保全历史"的迁移判据
来源：docs.openclaw.ai 的 `cli/agents.md`（保留 agent ID 与 setup 恢复段）。

**保留 ID 是不可改名的系统位**：`openclaw`、`crestodian` 为保留系统 agent ID（大小写不敏感）。显示名可以叫 `OpenClaw`，但 ID 不能是。已配置的 agent 若占了保留 ID，会与受管 setup 冲突；`openclaw` 这一个还会让 setup 助手被省略，以免递归自委派。**Full Access 与工具白名单都不能解决这个冲突**——役权问题只报 conflict，不报 approval。

**迁移的唯一合格判据是"历史是否保全"**：换 ID 必须同时保住工作区、会话、数据库归属、渠道绑定与凭据。只改配置键、或者删了重建，都不算迁移，因为历史随之丢失；这条恢复路径没有自动重命名，动之前先备份受影响状态。

**setup 工具的作用域**：它管的是承载当前对话的那个 Gateway，不按节点或主机去选别的 Gateway。要在另一台机器上执行已授权任务，先核实目的地，走可用的远程执行工具与其常规审批；本地 agent-ID 迁移不是那个远程任务的先决条件。`/openclaw` rescue 只接支持的子命令，不接受任意 setup 指令，也无法用一段自然语言打开缺失的工具。

## r1419A-2 · 模板包：发布 ≠ 可装，官方源 fail-closed，引用一律 `@publisher/slug`（来源：docs.openclaw.ai `clawhub/templates` 15,659 B，2026-12-18 r1419A 实拉；逐串命中 `Template publication and exact-name reads are available by default` / `Hosting a Template does not enable local preview or installation in OpenClaw` / `is also read as ` + "`@maker/release-brief`" + `; responses keep the stored package name` / `A scoped package's current publisher must remain active and match its scope` / `Revoking that designation does not by itself withdraw published artifacts` / `fails closed with ` + "`503`" + ` and ` + "`Cache-Control: no-store`" + ` / `applies its exact UTF-8 contents as the managed ` + "`SOUL.md`"）
- **★三件事必须分开：能发布 / 能读到 / 能装**。发布与按精确名读取**默认开放**，但"托管一个 Template 不等于在本机可预览或可安装"——**上架不等于启用**，启用是本地动作（检查、规划、同意、加入）。→ 判据：任何"我发布了所以别人就能用"的假设都错，要把**发布权**与**安装开关**写成两个独立状态。
- **★引用归一、存储名不变**：安装用发布者限定名 `@publisher/slug`（与 skill 同形）；未加 scope 存储的包（`release-brief` by `maker`）**也按 `@maker/release-brief` 读**，但响应里仍返回**存储名**。→ 判据：**引用是可解析地址，不负责改数据**；把归一后的名字写回存储会造成"同一包两个身份"，检索和去重全乱。
- **★scope 是活约束，不是命名糖**：带 scope 的包，其**当前发布者必须仍然有效并与 scope 一致**；发布者失活，包即不可解析。→ 判据：scope 等于把"谁负责"编码进名字，交接/转让必须改 scope，不能只改署名。
- **★官方源 fail-closed，且撤标不自动下架**：Official feed 只收当前被认定、且属于活跃官方发布组织的 `@openclaw/*`；**撤销认定本身不撤已发布物**，但现有非空 feed 会以 `503` + `Cache-Control: no-store` **关闭**，必须先发布一份当前空/新授权的快照才恢复服务。→ 判据：**身份失效时宁可整源不可用，也不继续供旧数据**；同时"撤标"与"下架"是两个动作，别指望前者替后者。
- **★包结构＝指针 + 清单 + 正文**：`package.json` 里 `openclaw.template: "CLAW.md"` 指向清单文件；`CLAW.md` 的 YAML frontmatter 是声明（`agent.id/name/description`、`categories`、`workspace.files`、`skills[{ref,version}]`、`mcpServers`、`automations`），**正文原样**作为新 agent 的 `SOUL.md`（逐字节应用 UTF-8）。→ 判据：清单管"装什么"，正文管"是谁"，两者不混写。
- **与既有条分工**：r1405A-3 讲 `CLAW.md` 作为唯一配置入口与"缺依赖即暂停"，本条讲**发布/分发侧的三态与官方源失效语义**；`publisher/slug`、`Official badge`、`Template 包` 全库 0 命中，重叠约 25%。
- **提升层**：可复用 Skill（分发与命名规范）/ 工作流（上架与失效处置）。触发词：Template 包、发布不等于可装、@publisher/slug、scope 一致性、Official feed、fail closed 503、SOUL.md exact UTF-8。

## r1433A-3 · 宽作用域不许放大：`all` 也要先派生显式有效集合，派生为空就保持空（来源：docs.openclaw.ai `plugins/architecture-internals/load-pipeline.md` 一手 20,727B；逐串命中 `resolveEffectivePluginIds` / `keeps the scope empty instead of widening` / `path-safety warning instead of an unrelated "unknown plugin" error`）

- **★"全都要"是最危险的作用域默认值**：宽作用域要按全部派生规则（配置启用/启动规划/渠道/槽位/自动启用）算一遍，算不出就空着，绝不实现为"跳过筛选"；规划器只靠 `activation.*` 与清单所有权排序去重，**不许 import 运行模块**。
- **★被拒候选必须带身份出诊断**：拒绝后仍输 plugin id（含从被拒目录清单解析出的 id），让配置方看到"该 id 被拒 + 路径安全告警"，而不是无关的 `unknown plugin`；全部被拒时安装/检查面须暴露告警与不安全路径。
- **判重**：`effective-plugin` / `unknown plugin` 0 命中；`activation` 137 处均属 hooks/激活词语境。**提升层**：工具（加载与作用域契约）／工作流（安装→规划→加载三段分工）。

## r1433A-4 · 安全门先于运行、清单只是控制面（来源：同上 *Safety gates* / *Manifest-first* 两段）

- **★门在打开入口之前**：三条拒因——解析后入口逃出插件根、路径或根目录世界可写、非内置插件属主与当前 uid/root 不符；世界可写的内置目录先 `chmod` 修复再复检，属主检查对内置来源整体跳过（不做提权式修复）。
- **★目录联接按身份验根**：Windows 下插件根可在 junction（含 Node 版本管理器前缀）之下，必须按目录身份解析并校验别名后才打开入口，文件仍须留在该根内。
- **★清单可读 ≠ 可运行**：manifest 是控制面（识别/声明/配置校验/UI/安装元数据），运行模块是数据面；`activation`/`setup` 仅元数据，不能替代 `register(...)` 或 `setupEntry`。
- **判重**：`manifest-first`、`世界可写` 0 命中；与 r1432B-3（加载后不生效）互补——本条讲执行前的门。**提升层**：工具（加载安全契约）／可复用 Skill（能力装配检查清单）。

## r1433B-5 · 安装根是持久安装态，不是缓存；`npm-pack:` 只证明安装形状（来源：docs.openclaw.ai `plugins/dependency-resolution.md` 一手 20,159B；逐串命中 `durable install state, not caches` / `deployment cleanup scripts must leave them in place` / `not, by itself, proof that the plugin is catalog-linked official content`）

- **★命名决定清理行为**：`~/.openclaw/npm/projects/<pkg>`、`~/.openclaw/git` 删掉即删掉**所有已装外部插件**，部署清理脚本必须原样保留；判断依据不是目录长相，而是"删后是否要重装"。
- **★证据三阶**：raw archive/path 安装（本地调试）< `npm-pack:`（证明受管包安装形状、校验 lockfile 元数据）< catalog-linked 官方安装（证明官方身份）。特权辅助、可信官方范围这类行为必须在可信安装路径验证，不能从本地 tarball 推断。
- **★手工 `npm install` 只算临时解封**：下次 install/update 会按包元数据重建项目，故不构成包验收证据。
- **判重**：`持久安装态` 0 命中；`npm-pack` 5 处仅"走同一受管根"（r863B），未涉证据分级。**提升层**：工具（安装根语义）／工作流（发布前验收三阶证据）。

## r1433C-1·2·3 · 撤下能力要"显示可滞后、执行必拒"，合并呈现不许压掉策略粒度，订阅靠事件不靠轮询

- **撤下即拒**：`isToolAvailable` 返回 false 就不构建该工具，但会话可能仍显示**先前钉住的旧定义**——那个定义不能执行已不可用的工具。撤能力的验收看"直接调用被拒"，不看"列表已刷新"。
- **粒度保留**：用 `toolRoutes` 把多个操作合成一个工具时，必须用 `toolMetadata.<tool>.policyOperations` 显式列出额外 operation id（如 `knowledge_history` 带 `["revision"]` 保住 `knowledge_revision` 独立策略名）。能合并 ≠ 可合并权限。
- **订阅语义**：`feature.watch(query,input,opts)` 只在首次订阅、命名事件、重连时取快照；`onChange`/`onError` 必填、返回 disposer、新刷新或视图销毁后**拒过期结果**、**不轮询**。

## r1434B-1·2·3·4 · 授权分三把锁、破坏性操作查不清就拒、绑定漂移只许阻断不许回退

- **三把锁分开**：目录开关（人看的）、`supervision.enabled`（agent 能用，默认关）、`allowRawTranscripts` / `allowWriteControls`（读内容 / 动手，各自默认关）。开一层不等于开全。
- **查不清就不做**：归档前必须确认无其他运行者；枚举出错、成环、超安全上限一律拒绝，且要覆盖未知客户端与状态竞态。
- **漂移只许停**：绑定每轮固定用同一条连接；禁用或连接/生命周期变化时阻断执行，**不回退**默认 harness——回退会静默改变数据归属与登录上下文。附加 home 只是发现/续跑来源，不是新会话目的地。

## r1434C-2·3 · 惰性入口省启动成本，窄契约面才是可依赖面

- **入口分层**：`setupEntry` 只放配置/配对面；禁用或未配置的通道只加载它，不加载完整插件。配置页的 promotion 契约（`singleAccountKeysToMove` 等）首次使用才加载。
- **依赖面判据**：只用窄 SDK 子路径，不碰 root barrel，不导入其他包的 `src/*`；内置插件在用的能力子路径（`image-generation` 等）**不自动是长期契约**——"为内部而存在"的面迟早会动。

## r1437A-1 · 工具集不是"按相关性挑出来的"，是"按前置闭包编译出来的"：漏一个传递前置整盘失败，多暴露一个高危算子就是漏洞（来源：arXiv 2612.24421 ClosurePlan，2026-12-15 提交，2026-12-19 r1437A 实拉；逐串判重 `ClosurePlan` 0 · `precondition closure` 0 · `2612.24421` 0）

- **★相关性排序破坏两个不变量**：① **可执行性**——计划里漏掉一个传递前置（典型是鉴权/取 token 调用），整条计划必然失败；② **最小权限**——按相似度选进来的算子可能包含破坏性动作，而本来有更安全的等价算子够用。把工具预选当成"文档检索"就必然踩这两条。
- **★正确形式**：在 token 预算约束下求"风险感知的 AND-OR 前置闭包"——选中的每个工具，它的传递前置必须一并入选；同层有多个等价算子时选风险最低的那个。该问题强 NP-hard，贪心闭包可以任意差。
- **★工程解法**：惰性割平面 MIP 求精确解；常规路径用 **LP 认证打包**（毫秒级），只在证书松时升级精确求解——即"绝大多数请求走廉价认证，少数不确定的走精确"。
- **量级**（5 个工具目录 × 7 个 planner）：无一个被选工具缺前置；AppWorld 任务完成率 **0.0% → 8.9–29.8%**；相对匹配的贪心闭包 Pareto 占优（高风险暴露 **−7.4–8.2%**，完成率不劣）；提示注入暴露 **63.2% → 29.2%**。
- **判据**：装配工具面时，先算闭包（"要用 A 就必须同时给 B"），再按风险裁；预算不够时删"高危且非必需"的算子，**绝不删前置**。查一遍"我给的每个工具，它依赖的那个调用给了吗"。**提升层**：工具（能力集编译）／可复用 Skill（闭包检查清单）。**触发词**：动作空间编译、前置闭包、可执行性、最小权限、LP 认证、注入暴露面。
## r1437B-3 · 多 agent 不是默认升级项：新骨干上单 agent（同等算力）追平或超过所有多 agent 系统，通常还便宜 3 倍、延迟低 3 倍（来源：arXiv 2612.28759，2026-12-17 提交；配套 arXiv 2612.28783 潜信道"无损≠有用"，2026-12-19 r1437B 实拉；逐串判重 `What Do Additional Agents Buy` 0 · `2612.28759` 0 · `latent communication` 0）

- **★受控比较的结论**：在推理、业务自动化、文档研究、软件工程四类任务上，用 Sonnet 5 / Gemini 3.8 Flash / Qwen3-235B 比较"优化过的单 agent（SAS）"与"多 agent（MAS）"——**新模型上 SAS 全部追平或超过 MAS**，通常成本低到 **1/3**、中位延迟低到 **1/3**；让优化器自由选择形态时，它**通常返回 SAS**。SWE-bench Lite、WideSearch、ADRS、SkyDiscover 上 SAS 也追平或超过已发表的人工设计 MAS（含号称 SOTA 的）。
- **★MAS 只在弱/旧骨干上赢**：Sonnet 4.6、Qwen3-235B 这类模型上 MAS 才胜出——机制是**新鲜子上下文**抵消了长轨迹里的早停与准确率平台期，不是"分工更聪明"。
- **★潜信道"无损≠有用"**：跨 agent 传 KV-cache/隐状态那类通道，训练-free 的做消融或打乱后准确率不变、内容解码成与问题无关的占位符、接收方几乎不注意它 → 退化成"昂贵的单 agent"；唯一带可解码信息的通道是**训练过**的，且效应跨任务变号、从不打败"直接用更强模型"、基线允许 CoT 后优势消失。
- **判据**：加 agent 之前先做**同算力的受控比较**（同一优化器能建两种形态）；只有在旧/弱骨干上、或比较显示新鲜上下文确实解开了平台期时才加。**提升层**：工作流（架构决策）／可复用 Skill（受控比较清单）。
## r1437C-1 · 技能"有没有被装载"是独立指标：单 prompt 生成的技能零增益，优化过的把装载率 45%→85%、成功率 54%→93%（来源：arXiv 2612.27552 acumen，2026-12-16 提交，2026-12-19 r1437C 实拉；逐串判重 `acumen` 0 · `2612.27552` 0 · `skill loading` 0）

- **★三指标一起量**：任务成功率 + **技能装载率**（模型是否真的去读了这份技能）+ 单次运行成本。只量成功率会把"技能根本没被加载"错记成"技能没用"。
- **★量级**（decoupler 包，Claude Fable 5.1 与 GPT-6 Astra 各自独立生成并优化，七个 Anthropic/OpenAI 模型评测）：从代码库**单 prompt 生成、不做迭代优化**的技能，相对无技能基线**没有显著提升**；用 Claude Fable 5.1 优化的技能把留出任务平均成功率 **54% → 93%**、装载率 **45% → 85%**，七个模型两个厂商全部提升且**单次运行平均成本没涨**；换 GPT-6 Astra 优化只到 **62% / 56%**——**优化模型本身决定成败**。
- **判据**：技能写完必须跑"装载率"这一项；装载率低先改 description 与触发时机，不是改正文。**提升层**：工具（装载率度量）／工作流（生成→失败反馈迭代→验证集选版→留出集验收）。
## r1438B-3 · 教技能的三条通道效力不同：笔记/示例只在"已经会做"时有增益（来源：arXiv 2612.28037《How Much Can Small Language Models Learn on the Job?》，2026-12-17 提交，2026-12-19 r1438B 实拉；逐串判重 `自写笔记` 0 · `on the job` 3 处均泛称，非同轴）
- **★先测"会不会"，再选教法**：6 个 0.8B–1.7B 模型、1,200 个多轮工具任务；本来就做不了多轮的那几个，从笔记/检索示例里几乎学不到东西，只有微调教得会。
- **★只有微调真教得动，且在真基准上缩水**：最高在"与练习同型"的未见任务上 +56 点，换到 BFCL 收益锐减。
- **★拿专家答案微调有副作用**：教会模型"没有合适工具也硬调"，并损害推理模型的其它能力。
- **判据**：给 agent 加技能文档前先确认它已具备基础能力（不会就先补能力，再谈技能）；用笔记/示例"教"，只在已会做的任务上指望增益。**提升层**：可复用 Skill（能力注入方式选择）／工作流。触发词：on-the-job learning、自写笔记、检索示例、LoRA、技能注入、能力前置。

## r1439A-3 · 装配示例前先测"可观测性"：输入里没有判断所需的信息，这条示例在教猜（来源：arXiv 2612.29411《What Your Policy Cannot See: Robot Data Curation via Observability Estimation》(FOCUS)，2026-12-17 提交，6 个操作任务（2 仿真 4 实机），2026-12-19 r1439A 实拉；逐串判重 `条件互信息` 0 · `observability score` 0）
- **★可观测性＝输入是否含"决定正确动作"所需的信息**：量法是条件互信息——在已给输入之外，另加一路观测是否还能预测动作。得分低＝这条示范的动作无法从输入推出来。
- **★按分排序再筛，不是全收**：只保留 **60%** 示范重训，闭环成功率平均 **+20.5pp**；分数排序与人类"这条看不看得懂"的判断一致。
- **判据**：装配能力包收示例/案例/参考条目时逐条问"照它给的输入，能不能唯一推出它给的输出"。推不出＝这条教的是猜，删；只在正文补一句"按经验处理"也算没给信息。诊断用删除实验：去掉某一路输入，输出是否仍可确定。
- **提升层**：可复用 Skill（装配前质检）/ 工作流（示例筛选）。触发词：可观测性、示范筛选、输入是否够、条件互信息、教猜。
## r1440C-2 · 检索能力按需"现造工具"，别先定死一套固定工具（来源：arXiv 2612.28403《ContextForge》，2026-12-17 提交，168 个函数版本 / 30 个开源项目，2026-12-19 r1440C 实拉；逐串判重 `按需生成检索工具` 0 · `on-demand context` 0 · `tiered adjudication` 0）
- **★证据需求逐案变化，固定工具集必然错配**：预定义的静态分析规则/固定检索工具要么给不到关键证据，要么用无关信息干扰；做法是**从假设出发先列"要判它需要哪些证据"，再当场生成检索工具**（拼项目文档/配置与源码两路），用上一轮反馈决定下一轮取什么。
- **★分层裁决**：证据收集与最终判定分开——收集阶段不限工具形态，判定阶段按层收敛，避免"边找边下结论"。
- **判据**：装配能力时先问"我需要什么证据"再问"我有哪些工具"；工具清单固定且反复出现"缺证据"时，应把"生成检索工具"作为一项能力而不是例外。**提升层**：工具（按需生成）/ 工作流（假设—证据—裁决三段）。触发词：ContextForge、按需获取上下文、迭代生成工具、分层裁决。
## r1443A-3 · 新工具要"缝进既有调用面"：单给一个导航接口，agent 不会主动切过去（来源：arXiv 2612.29124《SWELSP: Symbol-Indexed Navigation for Efficient Coding Agents》，2026-12-17 提交，2026-12-19 r1443A 实拉；逐串判重 `符号索引` 4 处均为旧文 AST 索引，无"注入既有输出"口径）
- **★只提供工具不等于会被用上**：把 LSP 符号导航做成一个独立接口，agent 在既有搜索/读文件流程里不会主动去调，开销照旧。
- **★改为注入既有输出**：在 bash 结果旁自动附符号标识符（`def`/`ref` 可直接引用的 id），agent 用现成命令就能按符号取定义与引用，不需要新增依赖、辅助模型或专用分析管线。
- **★实测**：SWE-bench Multilingual API 成本降 **10.1–21.3%**，SWE-QA 降 **19.8–29.6%**，任务表现不降；每解一题成本低于 Serena / AiderMap。→ 判据：装配新能力先问"能不能做成既有命令输出的一部分"，而不是新增一个要 agent 记得调的工具；上线后看"中间搜索次数 / 窗口读次数"是否真降。**提升层**：工具（输出增强）／工作流（能力注入点选择）。触发词：SWELSP、符号注入、既有调用面、API 成本。

## r1444B-1 · 工具契约改了"单位/口径"而函数名没改，旧调用历史会把首次调用带偏；加过期标注没用，要改写成新口径视图（来源：arXiv 2612.28359《Old-Unit Tool Histories and First-Call Encoding Errors After a Contract Upgrade》，240 任务 × 8 个单位换算方向 × 7 种历史条件，Qwen2.5-3B / Llama-3.1-8B，2026-12-19 r1444B 实拉；逐串判重 `old-unit` 0 · `单位变更` 0 · `2612.28359` 0）
- **症状**：契约升级（如参数从 mm 改 cm）但函数名/字段名不变，上下文里留 3 条旧单位调用 → 首次尝试沿用旧编码 **72.3%（Qwen2.5-3B）/ 83.3%（Llama-3.1-8B）**；只留 1 条就明显低、3 条最高，细→粗换算最严重。清空历史或换成等长无关历史 → **0.0%**。
- **无效做法**：给旧回执追加"已过期"标注——Qwen 上仍大量残留、Llama 上零改善。
- **有效做法**：把历史工具调用**归一化重写成新口径视图**（0% / 降九成）。落法：改工具单位/口径时同一批改历史回执并重放一条样例；不能改就清空该工具的历史，别只加注记。

## r1444C-2 · harness 是"能力替代品"不是拐杖：把有确定规范的决策搬进可审查代码，模型只留"剩余随机决策"（来源：arXiv 2612.27703《Harness engineering as a capacity substitute for small language models on commodity hardware》，KEEL 六层参考架构 + 0.8B–4B 五模型消融，2026-12-19 r1444C 实拉；逐串判重 `KEEL` 0（旧命中为同名缩写）· `2612.27703` 0 · `残留角色` 0）
- **形式化定义**：harness = 上下文函数 + 动作接口 + 控制策略 + 验收函数；**模型残留角色 = 在 harness 下仍然随机的那些决策**。凡是能用确定性规范写死的，就搬到可审查软件里，而不是写进提示词求模型照做。
- **数**：裸 text-to-SQL 17–37% → 全 harness 75–85%（0.8–2B）；3–4B 增益缩到 16–17 点；**带 harness 的 1B 比裸 4B 更准、延迟约 1/4**；单是确定性时间归一化就能拉一截。
- **落法**：装配新能力时先画四件（上下文从哪来/能做什么动作/什么条件下停/怎么判合格），再决定哪一步交给模型；"这一步必须由模型判断"要能说出为什么不能写成规则。

## r1445A-3 · 让 agent 先"预测工具会返回什么"会伤控制：长观察按长度比把动作梯度挤掉，闭环成功率掉 14 个百分点（来源：arXiv 2612.28456《When Predicting the Environment Hurts Control》，2026-12-17 提交，ScienceWorld/ALFWorld/InterCode-SQL + 1,509 个预注册隐藏任务，2026-12-19 r1445A 实拉；逐串判重 `observation supervision` 0 · `2612.28456` 0 · `预测环境` 0）
- **★"先预演再执行"不是免费的**：把环境观察和动作一起监督时，序列级 token 池化会按长度比给观察更大权重，长观察把动作的更新挤出去——ScienceWorld 三 seed 成功率因此掉 14.05 个百分点。
- **★真要用，必须两件事同时做**：动作与观察的损失各自平均（解耦），且观察目标必须与真实执行对齐；错库不匹配在未见 SQL 库上再掉 4.48 个百分点。
- **★对个人用户的直接做法**：工具调用直接执行、再读返回值；"预演"只留给不可逆操作，且只列**检查项**（会改什么、能不能回滚），不预测返回值。
- **判据**：如果一段流程里出现"先猜工具输出、再决定是否调用"，一律改成"先调用、按返回分支"；只有不可逆且无法回滚时才保留预演，且预演内容不得进入评分/验收。
- **提升层**：工作流（多轮 agent 的监督与分支方式）/ 可复用 Skill（工具调用规范）

## r1446C-1 · "该不该答"要靠证据消融校准：把图/检索结果去掉或改错来训，单一固定阈值就能决定答或弃答（来源：arXiv 2612.29107《On Confidence Estimation in Knowledge-Based Visual Question Answering》，2026-12-17 提交，3 个 VLM × 3 个 KB-VQA 数据集，2026-12-19 r1446C 实拉；逐串判重 `消融对照` 1 处属技能消融旧文，非同轴 · `弃答阈值` 0 · `2612.29107` 0）
- **★模型自报的"有把握"分不清"真知道"和"看着像知道"**：检索型问答里，模型会带着检索到的文本自信地编。有效的置信判断器不是问模型，而是在**证据被抽掉/被改错**的对照输入上训练——图像置黑、检索上下文移除或替换。
- **★校准要在"证据完整→完全没证据"整段上做**：从 oracle 上下文到无上下文都要校准误差低，才算可用；只在有证据那一段校准，等于只会判断简单情况。
- **★一个固定阈值就能上线**：校准好的判断器配单一阈值做"作答 / 弃答"，比调一堆启发式规则稳。
- **判据**：给 agent 加"该不该答"闸门时，先造三类对照（无证据、错证据、部分证据），在整段上量校准误差，再定阈值；不要用模型自述置信度当闸门。
- **提升层**：工具（置信/弃答闸门）/ 工作流（检索型任务的作答纪律）。触发词：ablation-calibrated confidence、serve-or-deflect、弃答阈值。

## r1448C-2 · 自动筛选器只能当"召回器"不能当"判定器"：召回 93% 而标签精度 22%，每条判定必须带证据并进人工复核（来源：arXiv 2612.27548《Discovering Open Source Software for Social Good with LLM Agents: A Curated Dataset》，2026-12-17 提交，10,000 个 GitHub 项目、人工复核 450 个新项目，2026-12-19 r1448C 实拉；逐串判重 `2612.27548` 0 · `召回器` 0 · `OSS4SG` 0）
- **★高召回是可以做到的，高精度不行**：LLM agent 逐仓调查、判"是否符合标准"、打标签并记证据，识别出 **93%** 已知项目、标签回收 **77%**，但标签精度只有 **22%**——多数标签是错的，只是没漏掉。
- **★职责要分开**：自动管道负责"把候选捞全"，人负责"判是不是"；每条判定带证据字段（查了什么、看到什么）才有复核价值。人工复核从 10,000 个里确认出 450 个，效率来自初筛而非自动判定。
- **★别拿下游指标反推判定质量**：被接受的 166 个活跃项目复捐率中位 **75.0%**，与已知集 74.9% 几乎一致——说明"捞到的样本分布像"，不等于"每条标签对"。
- **判据**：筛选题（仓库/文档/候选人是否符合标准）先报召回与精度两个数；精度 <50% 时输出必须进人工复核队列，不得直接采信；结论按"候选池 + 证据 + 复核状态"三栏给。
- **提升层**：工作流（候选筛选）/ 可复用 Skill（召回器—判定器分工表）。触发词：recall vs precision、候选池、证据字段、人工复核、召回器定位。

## r1453B-3 · 能力获取按"执行依赖"选，不按"语义相似"选：给 agent 看缺口，它也只有不到 20% 会选择（来源：arXiv 2612.22756《ActiveTool Discovery and Retrieval for LLM Agents: From Relevance to Execution》，2026-12-14 提交，ToolDerive/EGCA，2026-12-19 r1453B 实拉；逐串判重 `2612.22756` 0 · `ToolDerive` 0 · `Prerequisite` 57 处均为泛用词 · `执行依赖` 3 处零散，无"依赖驱动选能力"口径）
- **★问题分层**：在大型工具/MCP/技能目录里，"该找哪个能力"（目标选择）与"查询怎么写"（查询渲染）是两件事，混在一起谈就会一直修错地方——真正卡住执行的多是**前者**。
- **★核心实验（很扎心）**：把"尚未满足的前置条件边界"直接摆给 LLM，让它自己挑下一项能力，**最多只有 20% 的决策**真的挑了边界上的能力（跨模型族、跨推理强度一致）。**加一句显式指令** → 提升到 **77%**。
- **★更好的做法**：让**执行依赖**决定下一个找什么——执行卡在哪个类型化输入上，就反查能提供它的工具（ToolDerive/EGCA），不预建依赖图。把"目标选择"从 LLM 换成依赖模型后，PlanBench-XL 完成率 **8.3% → 56.7%**。
- **★量级**：完整系统 70.7% 任务解决（BRIA 17.3%、MCP-Zero 13.3%）；MCP-Atlas 平均主张覆盖 79.7%（对比 40.1% / 54.7%）。
- **判据**：给自己或 agent 装能力时，**别按"名字像"去找**，按"当前这一步缺什么输入/什么产物"去找；若必须交给模型自选，就要在提示里**显式写出"必须选边界上的那一项"**，否则它倾向选熟悉的能力。装配清单写成"输入缺口 → 提供者"两列，比"能力目录 + 描述"更可靠。
- **提升层**：工具（能力目录组织）/ 工作流（能力获取决策）。触发词：能力获取、工具发现、前置条件、执行依赖、MCP 目录、ToolDerive。

## r1456B-3 · 选技能要同时算"适用条件 + 阅读成本"，并用"使用绑定"在执行中回查已读指南（来源：arXiv 2612.19887《QoSkill: Unifying Skill Selection and Execution for QoS-Aware LLM Agents》，99 场景 / 111 技能库 / 四种执行模型，2026-12-19 r1456B 实拉 abs；逐串判重 `2612.19887` 0 · `QoSkill` 0 · `使用绑定` 0）
- **★选技能只看"相关性"不够**：同一任务下多个技能都相关，差别在**当前要求是否适配**与**读它要花多少 token/时间**。选择阶段要三看：任务要求、使用条件（前置/环境/权限）、阅读成本。
- **★选择与执行要用"使用绑定"连起来**：选定时绑定"我读了哪份指南、依据哪条"，执行中**拿实际动作回查这些已读指南**——不符就调整，别等交付后才发现漏了用法说明。
- **★已完成的工作可复用**：执行中把已产出的中间件登记下来，后续步骤优先复用，避免"漏读指南→重做一遍"。
- **实测**（GPT-6-Luna 主对比）：合格交付 **80 个**，比 OpenHands 多 **8 个**；把失败运行的开销一起算进去，**每个合格交付的 token −25%、时间 −53%**——即"多交付 + 更便宜"同时成立。
- **判据**：① 选技能时显式写"为什么是它、读它要多少成本"，不写就是凭手感；② 执行到关键步骤回查已读指南条目，而不是凭记忆；③ 复用已产出中间件要登记路径与校验状态，未校验的不复用。
- **提升层**：可复用 Skill（选择—绑定—回查三段式）/ 工作流（技能调用纪律）。触发词：技能选择、QoS、使用绑定、阅读成本、技能复用。

## r1462A-3 · 技能库不是平铺检索：原子技能 + 成功轨迹沉淀的 Skill-DAG，优先复用高置信组合（来源：arXiv 2610.26995《SPEM: Structure-Aware Procedural Memory for Efficient Skill Use in LLM Agents》，2026-10-19 v1 / 2026-12-08 v2，ALFWorld + SkillsBench；2026-12-19 r1462A 实拉 abs；逐串判重 `2610.26995` 0 · `SPEM` 0 · `Skill-DAG` 0 · `程序性记忆` 3 处均为泛论无组合结构）
- **★两层记忆**：`Atomic Skill Memory` 存单个技能；`Skill-DAG Memory` 存**从成功执行里导出的可复用组合**，带上执行顺序、状态转移、数据流约束——组合本身是一等资产。
- **★选路顺序**：新任务先看有没有**高置信 Skill-DAG 模板**，有就直接复用整条链；没有才检索原子技能，再用 Skill-GNN 做**状态与结构感知**的选择（不是纯语义相似度）。
- **★写回闭环**：成功执行沉淀成新的 Skill-DAG，程序性记忆随使用累积；失败/低置信组合不进库。
- **★数字**：ALFWorld 成功率 **87.1%**、SkillsBench reward **38.38%**，同时比强基线降低 token 与运行时成本（不只是效果更好，成本更低）。
- **★反面判据**：平铺语义检索把技能当独立文本条目，忽略依赖、执行顺序、状态转移与数据流约束——技能一多就选得动但拼不起来。
**提升层：工作流（技能选择与组合）/ 可复用 Skill（Skill-DAG 组合模板）**。触发词：SPEM、Skill-DAG、技能组合、程序性记忆、原子技能。

## r1462C-2 · 排序不等于决策：按"继续找的期望收益"决定取几个工具，暴露工具数少 37% 而成功率不降（来源：arXiv 2607.27083《Scores Are Not Decisions: Cost-Aware Stopping for Tool Acquisition in LLM Agents》，2026-07-29，1,343 个任务 / 5 个工具域 / 5 种排序源 × 2 种成本情形；2026-12-19 r1462C 实拉 abs；逐串判重 `2607.27083` 0 · `CAM-DF` 0 · `工具获取` 仅 2 处为 git 命令语境）
- **★核心区分**：检索器给的是**相关性排序**，"该拿几个"是**另一个决策**——排序分高不代表值得加载，加载有上下文成本、延迟成本和隐私暴露。
- **★做法（CAM-DF）**：在排序后的**前缀**上做成本感知的边际停止判断：比较"现在停"与"再多取一个的最好后续"的收益差；用这个**离线 gap** 训练——**符号**决定停/不停，**幅度**给错误加权（收益差越大，判断错代价越高）。
- **★理论位置**：该目标与停止目标贝叶斯一致；在**成本异质**时，"只看分数阈值"的规则可证明次优。
- **★数字**：1,343 个任务、5 个域，在 τ-bench Retail 上取得可部署方法里最高收益，五种排序源 × 两种成本情形全面优于 predict-then-threshold；实跑中**暴露给 agent 的工具数少 37%**，任务成功率相当；排序越弱，增益越大。
- **★落地写法**：先排序，再逐条问"再加一个工具，预期能多解决什么？值不值它的 token 与风险？"——收益不够就停；不要用固定 top-k，也不要用相似度阈值当停止条件。
**提升层：工具（工具装载策略）/ 工作流（停止决策）**。触发词：CAM-DF、工具获取、top-k、成本感知、停止规则。

## r1463B-2 · 组合式技能路由的瓶颈在"拆题"不在"检索"：拆完再按技能库反馈迭代对齐，粒度对了检索才对（来源：arXiv 2606.18051《Compositional Skill Routing for LLM Agents: Decompose, Retrieve, and Compose》，2026-06-16，CompSkillBench 300 条组合查询 / 2,209 个真实 MCP 技能 / 24 类；2026-12-19 r1463B 实拉 abs；逐串判重 `2606.18051` 0 · `Compositional Skill Routing` 0 · `SkillWeaver` 0）

- **★主结论**：复杂请求要多技能组合时，标准 LLM 拆解在**步级类别召回只有 34.2%**——检索再准也救不回来。**粒度是检索的前置条件**：拆解准确（DA=1）时 CatR@1 从 **34% → 41%**。
- **★做法**：拆解 → 检索 → 组装，但中间加一圈**技能感知的迭代拆解（SAD）**：拿拆出的子任务去技能库试检索，按"检索不到/命中错类"回改拆解，单轮就把拆解准确率从 **51.0% → 67.7%**（+32.7%，Wilcoxon p<1e-6）；最后用依赖感知 DAG 组装执行计划。
- **★附带**：上下文消耗降 **99% 以上**（只喂选中技能的规格，不喂全库）；目标类别不在检索池里时，DA 仍有 **+35.6%** 相对增益。
- **用法**：多技能任务先写"子任务清单"，逐条去库里试检索一次；哪条检索不到或只命中泛类，就回去重拆这一条，而不是换检索词或加 top-K。
- **边界**：SAD 依赖可检索的技能库；技能很少（<20）时直接全量喂更省事。

**提升层：工作流（拆解-试检索-回改）+ 可复用 Skill（组合路由模板）**｜触发词：组合技能、技能路由、拆解粒度、SAD、DAG 组装

## r1466B-3 · 叶子动作落地抽成可复用模板层，语义检索 + 允许弃用（来源：arXiv 2610.32412《LeafSkill》，2026-10-23 提交，2026-12-20 r1466B 实拉；双键判重 `2610.32412` 命中 1 处为留痕 · `LeafSkill` 0 · `leaf-level grounding` 0）

- **★把"叶子动作落地"抽成可复用层，别每次让大模型重推**：高层规划是任务特定的，但"把一个熟悉指令落到当前对象/可用动作上"这件事**跨任务重复**。做法：检索语义相近的落地经验 → 把动作模板绑定到当前对象与**环境允许的动作集** → 由轻量选择器决定"用绑好的动作"还是"退回原 agent 处理"。
- **★检索必须语义化**：词法/句法改写下，**精确匹配一个参考动作都召回不到**，语义检索保留 **96.0% / 97.0%** 候选覆盖。
- **★技能放在模型参数之外**：冻结的 1.7B 选择器就能采用 **97.34%** 的未见技能类型——新增技能不用再训练大模型，直接进库即可。
- **★量级**：200 个任务确认集上完成 **137 vs 121（68.5% vs 60.5%，McNemar p=0.0259）**；共同完成的 106 个任务上 token −**14.42%**、调用 −**14.08%**；另一次留出复现 +**9.0** 个百分点、token −**18.98%**。
- **★判据**：把"每次都要重推的低层动作"列出来做成模板库（前置条件、可用动作集、参数绑定规则），检索用语义而非关键字；选择器允许"弃用"，不确定就退回主 agent，不要强行套模板。
- **判重**：与既有"技能路由/委派"重叠约 35%（都讲复用），增量是 **叶子层 vs 规划层的拆分 + 绑定环境允许动作 + 语义检索 96% vs 精确 0 + 冻结小选择器**。**提升层**：可复用 Skill（叶子动作模板库）／工作流（先查模板再推）。**触发词**：leaf-level grounding、动作模板、环境允许动作、语义召回 96%、冻结选择器、defer 回主 agent。

## r1467B-1 · 技能组合落成栈清单：只读校验、安装前预演、发现清单与栈清单分离（来源：GitHub sickn33/agentic-awesome-skills README·AAS Core V22.8.0，2026-12-20 经 GitHub 工具实拉）
- **★技能组合要落成"栈清单"，且校验只读、变更先预演**：`agentic-awesome-skills`（V22.8.0，目录 3,873 条）的 AAS Core 把"这次用哪些技能"写进 `aas-stack.json`，由只读的 `compose_stack` 工具在内存里校验所选 ID 与结构（不落盘、不安装），可选记录"选择证据"；安装前先 `aas stack validate` 校验清单，再 `aas stack plan` 预演将要发生的变更。→ 判据：**组技能先出清单再动手**——校验器只读、计划先看后执行，和"先写计划再改文件"同一条纪律。
- **★发现清单与栈清单必须两份，别混用**：发现用 `skills_index.json`（v1 schema，宿主逐条读 `SKILL.md`），组合用 `aas-stack.json`；前者回答"库里有什么"，后者回答"这次用哪些、为什么"。两份合一会让"广度索引"污染"本次选择"。
- **栈有技术上限（128 个），但上限不是目标**：清单越大越该裁，与"技能数量堆积 ≠ 能力"同向；超限报错而不是静默截断。
- **提升层**：工作流（选择→校验→预演→安装）/ 可复用 Skill（栈清单结构）。触发词：栈清单、只读校验、安装前预演、发现清单与栈清单分离、选择证据、上限即裁剪信号。

## r1470A-1 · 技能组合：子集数量顺序联合决策
- **★技能组合是"子集 × 数量 × 顺序"的联合决策，不能拆成三次选**：SkillComposer 把技能编排形式化为 `structured skill composition`——给定任务与技能库，直接预测一份可执行计划，**同时**指定激活哪些技能、用几个、按什么序；论文明确指出这三者 `cannot be decoupled`，因为"先选一组再排序"会在第一步就锁死后续可行解。→ 判据：装配技能时一次性写出"用 A→B→C 三步、不用 D"的完整计划，再执行；不要一边做一边临时决定下一个用谁（那等于把顺序交给上下文临时状态）。
- **★两种既有做法都丢结构**：① 把整个技能库摊给模型看（上下文爆、选不准）；② 用向量检索 / LLM rerank 取 Top-k（得到的是"相关集合"，不是"可执行序列"）。→ 判据：如果选技能只输出"这几个相关"，缺"顺序与依赖"，那就是检索而非组合，长任务会在衔接处断掉。
- **★硬数字**：在 GPT-5.2-Codex 与 Gemini-3-Pro-Preview 两种生产级 coding agent 上，SkillsBench 通过率相对无技能基线 **+23.1 / +18.2pp**，**超过 top-3 检索**，并**追平"给金标技能"的上界**，同时**提示 token 成本更低**。→ 判据：组合规划的目标不是"多挂技能"，而是用更少 token 达到"给对了技能"的效果；技能挂多但序错，收益会被抵消。
- **★落地动作（个人可做，不需训练模型）**：每次装配前先写一张三列表——`激活集合 / 数量 / 顺序与依赖`，顺序列必须能说出"A 的产出是 B 的输入"；说不出依赖关系的技能不要串进同一条链（并排放）。→ 判据：计划里每个相邻对都要能补一句"为什么它在它前面"。
- **判重**：`2606.32025` 0 · `SkillComposer` 0；与 `agent-capability-assembly` 既有"能力→组件映射"不同轴（那条讲单个技能怎么拆成可复用单元，本条讲**多个单元怎么联合成一条可执行序列**）。**提升层**：工作流（组装协议）／可复用 Skill（三列装配表）。**触发词**：技能组合、子集数量顺序、结构化组合、top-3 检索、+23.1pp。

## r1479A-3 · 别问 agent "你还需要什么能力"，要问"你在哪一步执行卡住了"：给它看前置能力前沿，它自主选前沿项 ≤20%；把选择交给依赖模型，完成率 8.3%→56.7%（来源：arXiv 2612.22756《ActiveTool Discovery and Retrieval for LLM Agents: From Relevance to Execution》，2026-12 提交；ToolDerive / PlanBench-XL / MCP-Atlas 实测，2026-12-20 r1479A 实拉摘要；逐串判重 `2612.22756` 0 · `Prerequisite Exposure-Selection Gap` 0 · `前置能力` 仅 1 处泛述）

- **★核心判据**：能力发现要拆成两件事——**选哪个能力**（target selection）与**怎么把查询写出来**（query rendering）。把 frontier 摆出来让模型自己挑，各模型家族/各推理档位下**选中前沿项的比例 ≤20%**；同一批任务加一句显式指令升到 **77%**。
- 更硬的做法（EGCA）：**从执行依赖反推**——执行卡在哪，就识别那个"缺失的输入要求"，再去找能供给它的能力，不预编译依赖图。固定执行状态、同款查询渲染下，执行反推的目标比匹配对照找回更多缺失工具。
- 量化：把 target selection 从"给模型前置信息让它选"换成"依赖模型决定"，PlanBench-XL 完成率 **8.3%→56.7%**；20 次检索上限下 ToolDerive 解 **70.7%**（BRIA 17.3% / MCP-Zero 13.3%）；MCP-Atlas 平均 claim 覆盖 **79.7%**（40.1% / 54.7%）。
- **做法（可搬到我自己的委派与工具选择）**：①委派时不给子 agent 一张"候选能力清单"让它挑，而是把当前卡点写成"缺什么输入/什么产物"；②能力库索引按**它能供给什么**建，不按"它是什么"建；③检索失败先回看是"目标选错"还是"查询写错"，这两类要分开修。
- 全节全文见 `references/r1479A-3_执行依赖反推能力检索.md`
- **提升层**：工作流（委派与检索决策）/ 工具（能力索引结构）

## r1479C-3 · 弃权阈值随候选池 K 漂移：库越大固定阈值越不准，置信度用"第一名与候选分布的分隔"（来源：arXiv 2611.25754《ADAPT: Adaptive Decision and Abstention with Pool-Size-Aware Thresholds for Service Routing》，2026-12 提交，2026-12-20 r1479C 实拉 abs 摘要）

- **★阈值不是常数，是候选池的函数**：检索式路由在候选池从 K 变到 K+n 时，**置信度分布系统性平移**，固定弃权阈值随之失准（原文："the confidence distribution changes systematically with candidate-pool size K, making fixed abstention thresholds increasingly miscalibrated"；摘要未给具体数字）。
- **★置信度用分隔度，不用绝对分**：ADAPT 取**最高相关分与候选分数分布之间的间隔**当路由置信度，并给出**K 感知阈值**——加服务/加技能不必重训分类器即可自适应；无合适候选时退回通用路径（显式 fallback）。
- **判据**：① 技能库/工具集扩容后必须**重标阈值**，沿用旧阈值等于隐性降低门槛；② 弃权判据写"top1 与分布的间隔"，不要写死某个绝对分数；③ 把 K 与阈值的对应关系登记成表，每次扩容复算一次并留痕。
- **判重**：`2611.25754` / `ADAPT` / `pool size` / `score separation` 全库 0（`K-aware` 命中均为 CJK-aware / NTK-aware 异命题）。
- **提升层**：工作流（扩容后重标）/ 可复用 Skill（K↔阈值登记表）。触发词：候选池大小、弃权阈值漂移、K 感知阈值、分隔度、扩容重标。
## r1480A-3 · 状态型工具的"什么都不做"必须写进契约：省略字段是保持还是重置，描述不写清就差 26.7 点（来源：arXiv 2611.41768《Nothing Is Harder Than Nothing, Until You Write It Down: Absence Conventions in Stateful Tool Use》LeaveItOutBench，5 个预注册模型 × 120 个留出任务族；2026-12-20 r1480A 实拉 abs；双键判重 `2611.41768` 0 · `LeaveItOutBench` 0 · `Absence Conventions` 0 · `省略即重置` 0）

- **★测什么**：工具更新一条记录时，**字段不出现**可能表示"保持不变"，也可能表示"重置为默认"；基准成对构造任务，只改这一条更新规则，请求、schema、目标状态完全相同。
- **★核心差**：五模型 120 族实测，常规规则下精确准确率 **76.2%**，反向规则（省略=重置）下 **49.5%**，差 **26.7 点**。在 32 个"省略"任务族上更极端：省略=保持 **76.9%**，省略=重置 **3.8%**——模型几乎默认"省略=不动"。
- **★怎么修**：**定义操作 + 给规则表**，反向规则下准确率 **+39.8 点**（不给示例）／**+43.7 点**（给示例）。后续单独在 Qwen3-14B 上试两种"显式操作"界面，比"全量文档"只多 **5.8 / 6.7 点**，未达预注册的 8 点门槛——说明**结构化的规则表比堆文档有用，但别指望它包治**。
- **★判据**：① 状态型工具（更新记录/改配置/写表）的契约里，每个可选字段都要写明"不传=保持"还是"不传=清空"；② 空串、`null`、假值、等于默认值，四种情形分别定义，别用一个"可选"糊过去；③ 验收要区分**存储值**与**继承默认值**，只看最终显示会把两者混掉；④ 给规则表 > 给长篇说明。
- **提升层**：工具（工具契约设计）／可复用 Skill（状态更新字段语义表）。触发词：省略字段、保持还是重置、缺省约定、空值语义、规则表、76.9 vs 3.8、LeaveItOut。
## r1480B-1 · 工具目录超过几十个就要"剪枝+按需检索"：60–443 个 schema 能把请求撑到 +12.4 万 token、选错率崩，且每轮换工具集会打坏前缀缓存（来源：arXiv 2612.12523《Tool-Prune: Calibrated Schema Pruning, Confidence-Gated Tool Routing》，v0.4.0 开源 JS/Python 库；Gorilla BFCL_v3_multiple 200 条单目标查询 × 443 个工具；2026-12-20 r1480B 实拉 abs；双键判重 `2612.12523` 0 · `Tool-Prune` 0 · `schema pruning` 0 · `置信门控分发` 0）

- **★三档病理**：直接把 MCP/SDK 全量目录挂上去 → 每次请求 **最多 +124k token**；小参数本地模型上**工具选择准确率崩**；且**每轮变动工具集**会破掉服务商的前缀缓存（省下的钱又被缓存失效吃掉）。
- **★三级执行**：① 离线检索器（1024 维，schema 加权特征 + 语料 IDF Count-Sketch + Fast Walsh-Hadamard 旋转 + 4-bit PolarQuant + 1024-bit QJL 残差校正），100 个工具上 **0.04ms（Rust SIMD）/ 0.106ms（纯 JS）/ 0.93–1.45ms（纯 Python）**；② 端侧小决策模型（WebGPU/WASM）；③ 云端校准选择概率 + 两段式 TurboQuant Top-200 候选。
- **★数**：200 条单目标查询、443 个工具上，离线检索 **Top-1 99.0%**、100 工具 **Top-5 99.0%**、443 工具 **Top-5 96.5–97.5%**。
- **★两个闸**：**不确定度落差过滤器**动态定候选集，域外闲聊**直接返回空**而不是硬选一个；**置信门控分发**在置信度过 **τ=0.85** 时不调模型、直接路由。
- **★判据**：① 工具数上到几十个就别再全量注入，改"检索候选 5–20 个"；② 工具子集要**稳定排序/固定分组**，别每轮随机打乱——前缀缓存比省 token 更值钱；③ 域外请求允许返回空集，"必须选一个"是错误默认；④ 高置信路由直接执行、低置信才升级到模型判断。
- **提升层**：工具（工具目录治理）／工作流（路由与门控）。触发词：工具太多、schema 剪枝、124k token、Top-1 99%、置信门控 0.85、域外返回空、打坏前缀缓存。
## r1480B-3 · 开发力气该花在"知识包"而不是编排层：把四个多 agent 科学系统的知识抽成可直接调用的单元，交给单个编码 agent 就能复现原实验（来源：arXiv 2612.15769《Portable Units of Knowledge for Framework-Free Scientific Agent Systems》，3 个原子模拟系统 + 1 条同步辐射光束线；2026-12-20 r1480B 实拉 abs；双键判重 `2612.15769` 0 · `Portable Units of Knowledge` 0 · `PUK` 0 · `知识包` 7 处均为泛称无"可移植单元"口径）

- **★分工变了**：现代编码 agent 自带**规划、工具选择、错误恢复、会话管理**，手写领域专用编排层的收益已经很低；真正缺的是**领域知识与任务级能力**。
- **★PUK 是什么**：框架无关、可直接调用的知识打包单元（科学语境 + 完成任务所需的步骤/工具用法），一个包能独立被任何 agent 调用，不绑工作流引擎。
- **★实证**：从 4 个现有多 agent 科学系统里抽出 PUK，直接暴露给**单个**编码 agent、**去掉原编排**，复现实验与原始系统一致；第二部分研究"从零造一个 PUK 需要多少人工监督"（分子动力学为例）。
- **★判据**：① 新任务先问"这是知识缺失还是编排缺失"，多数是前者；② 写技能时按"可被任意 agent 直接调用"打包（输入/产物/成功判据自带），不要绑某个框架的节点；③ 已有系统要复用，优先抽它的知识而不是复刻它的编排；④ 造包的边际成本要单独计（人工监督量是隐性成本）。
- **提升层**：可复用 Skill（知识包形态）／工作流（少写编排）。触发词：知识包、PUK、框架无关、别写编排层、单 agent 复现多 agent、人工监督成本。
## r1480C-2 · 跨 CLI 与 MCP 交接要携带"已花的额度和数据标签"：返回后再走几步，最少需要区分的状态数从 5 涨到 41、再到 626（来源：arXiv 2612.18401《How Much Delegation State Must Language Model Agents Carry Across CLI and MCP Calls?》，728 组等额配额 + 7,680 组受限返回配置 + 97 个 AgentDojo 任务回放；2026-12-20 r1480C 实拉 abs；双键判重 `2612.18401` 0 · `delegation state` 0 · `委派状态` 0 · `握手状态` 0）

- **★两次检查都通过，合起来仍然越权**：本地文件权限（操作系统管）与远端 MCP（HTTP 授权令牌管）各自都合规，但"同一份文件被发两次"已经超出用户授予的额度。
- **★必须携带的不是"权限"，是状态**：每次交接要带上**已经花掉的配额**、以及**私有/不可信输入的标签**；执行者按自己的权限执行即可，但不能失忆。
- **★状态数会爆**：在收件人配额相互独立的策略下，若两个执行者都不能查历史记录，返回之后再走 0 / 1 / 4 步，最少需要区分的状态数是 **5 / 41 / 626**；728 组等额配额与 7,680 组受限返回配置验证了这个分区。
- **★判据**：① CLI 与 MCP 混用的流程，交接结构里要有 `spent_quota` 与 `data_labels` 两个字段，别指望执行者自己回忆；② 返回后每多一步，要携带的状态组合是指数级增长的——要么**集中记账**（一个可信账本），要么**限制返回后的步数**；③ "两边各自鉴权通过"不能作为合规结论，要按**累计效果**判；④ 不可信来源的标签一旦贴上，跨执行者保留，不得因"换了工具"而清零。
- **提升层**：工具（鉴权与配额）／工作流（跨接口交接契约）。触发词：跨 CLI 与 MCP、配额已花、数据标签、最少状态数 626、两次检查都过仍越权、集中记账。

## r1481B-2 · 长会/长文摘要别端到端压缩：把"查询条件"和"阅读计划"先定下来，检索与摘要各司其职（来源：arXiv 2611.09349《ReSUM: Reasoning-Driven Multi-Agent Framework for Query-Focused Summarization》，会议长转写 + 稀疏关键信息场景；2026-12-20 r1481B 实拉 abs；双键判重 `2611.09349` 0 · `ReSUM` 0）

- **★端到端为什么不行**：把"检索—取证—写摘要"压成一趟，遇到口语化转写、长篇幅、话题跳转就会**漏关键信息或编**（论文点名 GPT-4-mini、Gemini 也有此问题）。
- **★拆法**：先由规划者按查询出"阅读计划"，再分别派给**查询条件化的检索器**与**计划条件化的摘要器**；两者都按"查询 + 计划"双条件工作，不做无目标的全篇扫描。
- **★副产品**：条件化之后**无关探索显著减少**，长上下文更稳。
- **★判据**（单人也能用）：① 开会/长访谈先写清"我要回答哪几个问题"再读；② 检索只找与问题相关的片段，不逐段摘要全文；③ 摘要按问题逐条作答，答不了的标"未提及"，别用相邻内容补；④ 计划变了要重出计划，别沿用旧计划继续读。
- **提升层**：工作流（长文/会议摘要流程）。

## r1492A-2 · 目录工具不排序也不推荐：选哪个是 agent 的事，而且必须讲出理由（来源：`sickn33/agentic-awesome-skills` README（V22.9.0，SHA `86c92e2e`，2026-12-21 r1492A 经 GitHub MCP 实拉）；逐串命中 `Core does not rank or recommend skills` / `Your agent compares skills and explains its choices`）

- **★工具定位被写死成中性**：目录只负责"可检索、可读、可逐条比较"，**不排序、不推荐**。排序一旦交给工具，责任就悄悄转移了——选错了是"系统给的"，不是"我选的"。
- **★选择要带解释**：agent 看完候选，要能说清"为什么选这个、为什么不选那个"，而不是只报一个结果。
- **★判据**：自建选型流程时，检索层只出候选与对比字段（用途、依赖、成本、风险），不出排名；拍板的人在结论里写 2–3 句理由，理由要能落到具体字段，不落"感觉更合适"。
- **判重**：r1467B 讲栈清单与"可选记录选择证据"（结构层，记录什么）；本条讲**工具中立性 + 解释义务**（责任层，谁选、凭什么）；`does not rank or recommend` 全库 0 命中，重叠约 40%。
- **提升层**：工作流（选型决策）／可复用 Skill（选型理由模板）。触发词：不排序、不推荐、解释选择、catalog neutrality、选择理由落到字段。

## r1493B-2 · 把请求编译成"带检查的流程"要定五个决策，且收益集中在可机械检查的要求上（来源：同上 HF `ibm-research/programmatic-inference`，2026-12-21 r1493B 实拉；逐串命中 `which operations to express as Python computation and control flow, and which to delegate to model calls` / `when to use a Python validator and when to use a model judge` / `when to use one call with checks or several chained steps` / `Counting and length requirements gain 12.1 points at 3B and 10.9 at 8B` / `five to six instructions and 10.8 with seven to eight`）

- **★五个决策（照此拆分任何"要满足多条要求"的请求）**：① 哪些步骤用确定性代码/脚本做、哪些必须交给模型；② 要检查哪几条要求（从请求里显式或隐含的约束提取）；③ 每条用**程序校验器**（计数、长度、格式、关键词、金额对账）还是**模型评委**（语气、覆盖度、解释合理性）；④ 一次调用加检查，还是拆成多步链；⑤ 失败怎么带反馈重试（见 r1493B-1）。
- **★收益形状**：计数与长度类要求 +12.1/+10.9 点；指令数 5–6 条时 +11.5、7–8 条 +10.8，9–10 条回落到 +2.2；难集（如金融硬题 +10.3）收益大、简单题基本持平。→ **判据**：要求越多、越可机械核验，越值得先编译成检查；只有 1–2 条要求时收益不抵开销。
- **★检查要在返回前跑**，并把"检查了什么、哪次被重试、哪条仍未满足"随答案一起给出——这是可审计的最低形式。
- **★别把它理解成"必须训练模型"**：原文用 LoRA 训生成器是提效手段；对现成 Agent，等价做法是**手工把要求写成检查清单 + 脚本校验 + 局部重试**，机制相同。
- **分工**：与 `wb-artifact-verification` 的验收清单条目互补——那条管"清单怎么长出来"，本条管"哪些要求该变成代码、哪些留给评委"。
- **提升层**：工作流（请求→检查的编译）/ 工具（脚本校验器）。触发词：五个决策、程序校验 vs 模型评委、计数长度类要求、多要求堆叠、检查前移、可审计答案。

## r1494A-3 · 代码检索的输出该带结构并按"已看过什么"裁剪：只给函数名与位置就够判断，不必整文件读（来源：同上 `1jehuang/jcode` `docs/HARNESS.md`，SHA `2933e0a5e464`，2026-12-21 r1494A 实拉；逐串命中 `Matches include file structure, such as functions and their locations` / `so an agent can understand the surrounding code without reading an entire file` / `Results are adaptively trimmed based on what the agent has already seen to reduce repeated context`）

- **★检索结果要带"结构锚点"**：命中行 + 所属函数/类名 + 位置，让调用方能判断"这段是不是我要的"，再决定读不读整文件；只给匹配行等于逼着全文件读。
- **★按"已经看过什么"自适应裁剪**：同一会话里重复命中的内容第二次就该变短，避免重复上下文挤占预算。
- **★判据**：一次检索后若还需要通读整个文件才能判断相关性 → 检索输出不合格；好的检索让人"不读文件也能先排除 80%"。
- **可迁移做法**：自建 grep/搜索脚本时输出 `路径:行号 · 所属函数 · 命中片段`，并对本会话已出现过的文件做降采样。
- **提升层**：工具（检索输出格式）/ 工作流（先结构与位置、后整文件）。触发词：结构化检索、函数位置、自适应裁剪、避免整文件读、重复上下文。

## r1494C-3 · 合成提示与压测必须"三重私有"再跑：私有 HOME + 私有 socket + 私有 TMPDIR，外加测试标记；只隔离 socket 挡不住落盘会话（来源：`1jehuang/jcode` 仓库 `AGENTS.md` SHA `b0a9b4e8e102`，2026-12-21 r1494C 经 GitHub MCP 实拉；逐串判重 `私有 socket` 0 · `TMPDIR` 0 · `JCODE_HOME` 0）

- **★隔离要按"落盘位置"逐个堵，不是按"进程"堵**：原文 `A private socket alone isolates the daemon, not persisted sessions`——私有 `--socket` 只隔离守护进程通信，**会话照样写进用户历史**。合成提示、流式/CPU/功耗压测必须同时设私有 `JCODE_HOME`、`TMPDIR` 和测试标记（`JCODE_TEST_SESSION=1`）。
- **★TMPDIR 是最容易漏的一处**：后台任务状态与输出走 OS 临时目录（`$TMPDIR/<app>-bg-tasks`）而不是应用 HOME。→ 判据：**只设 HOME 不设 TMPDIR，隔离跑的压测任务会和真实守护进程互相看见后台任务**。
- **★判据式自查**：跑前问三句——① 这次写入会落到哪个目录？② 那个目录是私有的吗？③ 跑完能整目录删掉吗（原文用 `mktemp -d` 并只在进程与后台任务都停后才删）。任何一句答不上就别跑。
- **分工 + 提升层**：与既有"评测要干净上下文/干净工作区"互补——那条管**模型侧上下文**不被污染，本条管**磁盘侧状态**不被污染（会话库、后台任务表、缓存）。**提升层**：工具（隔离目录与测试标记）/ 工作流（压测前置检查）。触发词：合成提示污染、私有 HOME、TMPDIR、JCODE_TEST_SESSION、压测隔离、后台任务串台、mktemp 清理。

## r1504A-2 · 能力装配按"维度全覆盖"走：缺的显式记 gap，不适用标 N/A，不许省行也不许为最小栈优化（来源：`sickn33/agentic-awesome-skills` `docs/users/aas-core.md`（44,206 B，2026-12-21 r1504A 直连 raw 实拉）；逐串命中 `enumerate the project's primary capability areas` / `Select at least one non-redundant valid skill for every covered capability. Explicitly report as a catalog gap any capability for which the catalog has no valid match` / `mark dimensions not applicable instead of silently omitting them` / `Do not stop at the first few matches or optimize for the smallest stack`）

- **★十维清单先枚举再检索**：架构与运行时、语言与框架、业务域行为、数据与存储、外部集成、测试与质量、安全与隐私、用户界面与可达性（仅有界面时）、部署与运维、维护工作流。每维一次定向检索，翻页或改写直到出现可比较的候选。
- **★每维至少一个"非冗余有效件"**：有候选就选，没候选显式写 `catalog gap`，不适用显式写 N/A。**整行缺失等于没做这一维**，比写了"无"更差。
- **★两条禁令**：不许停在头几个匹配（`Do not stop at the first few matches`），不许为"最小栈"优化（`optimize for the smallest stack`）——清单格式上限（原文 128 个）只是技术天花板，不是目标值。
- **★gap 是产出不是失败**：把"库里确实没有"写清楚，比硬凑一个近似件有价值得多；硬凑的件在真正执行时才暴露不匹配，代价被放大成事故。
- **判据**：装配清单逐维对齐；任一维度既没有件、也没有 gap 或 N/A 标注 ⇒ 退回重做该维。
- **判重**：库内 `能力域` 仅命中 n8n"一个包只整合一个服务"（讲拆分粒度），`非冗余` 0 命中；本条讲装配清单的维度完备性与缺口显式化，重叠 <25%。
- **提升层**：工作流（装配清单生成顺序）/ 可复用 Skill（十维装配模板）。触发词：capability coverage、catalog gap、N/A 不省行、最小栈、非冗余件。

## r1504C-2 · 路由规则只决定"谁来做"，不决定"能不能做"：鉴权在前、具体度优先、同层按配置序（来源：docs.openclaw.ai `/concepts/agent-bindings`（5,425 字符，2026-12-21 r1504C 实拉）；逐串命中 `Bindings only pick the agent. They do not create channel accounts and they do not grant access — a binding is consulted only after the channel has already accepted the message through its normal pairing, allowlist, and account rules` / `Precedence is by specificity: concrete conversation and group-space matches win over account and channel fallbacks. Within the same tier, the first binding in config order wins — put narrow rules before broad ones when they share a tier` / `Configure the channel account first, then bind it. A binding pointing at an account the channel never accepts does nothing`）

- **★两件事必须分开**：路由只回答"这条输入归谁"，准入回答"这条输入能不能进"。绑定在准入通过之后才被查询——**把权限判断写进路由规则，等于给路由加了它不该有的授权力**。
- **★优先级按具体度**：具体会话/具体群空间的匹配胜过账号级与通道级兜底；**同层内按配置顺序，先配的赢**——所以窄规则要写在宽规则前面。
- **★先有对象，再谈绑定**：绑到一个通道根本不接受的账号上，绑定是空转。→ 判据：绑定失效先查"被绑对象是否存在且被接受"，再查匹配条件。
- **判据**：新建一条路由前问三句——这算准入还是路由？它比现有规则更具体吗？同层里它排第几？
- **判重**：库内 `路由规则` 三处分别是 agent 选择、输入增强、评测口径，`先鉴权` 0 命中；本条给"鉴权先于路由 + 具体度优先 + 同层配置序 + 对象先行"四条，重叠 <30%。
- **提升层**：工作流（路由与准入的分层设计）/ 可复用 Skill（路由规则清单模板）。触发词：binding、routing vs access、specificity precedence、config order、narrow before broad、account first。
## r1506A-3 · MCP 把流当工具时，"名字与描述"就是函数名与注释：默认名是流 UUID 等于零信号，写得越限定越是负向边界（来源：docs.langflow.org/mcp-server，23,806 字符，2026-12-21 r1506A 实拉；逐串命中 `a flow's default tool name is the flow ID, such as` / `Because MCP clients treat your Langflow project as a single MCP server with all of your enabled flows listed as tools, unclear names and descriptions can cause the agent to select tools incorrectly or inconsistently` / `Think of these names and descriptions as function names and code comments` / `A flow for analyzing Emily's resume` / `the agent can decide that this tool isn't relevant to this request`）

- **★一个项目＝一个 MCP server，所有启用流平铺成工具**：默认工具名取流的 ID（如 `adbbf8c7-0a34-...`），对 agent 零信息。→ 判据：名字达意与否不是美观问题，是**选错工具**的直接原因；上线前逐条改名。
- **★名字与描述按"函数名 + 代码注释"写**：描述要写它**解决什么问题**（`a flow for analyzing Emily's resume`），不是"一个流"。→ 判据：写"很强大、支持很多场景"等于没写，agent 拿不到可用信号。
- **★越限定越是负向边界**：描述限定到"Emily 的简历"后，被问 Alex 时 agent 能正确判定不相关并说明没有该数据，而不是硬调。→ 判据：给工具写"只管 X"比写"能力全面"更有用；**排除条件与职责边界要写进 description**。
- **与 §r1402C-2（能力按类型化可选扩展）与 §r1397B-3（工具发现面语义检索）分工**：那两条管装配与发现机制，本条管**暴露面的命名/描述文本**，重叠约 25%，独有增量 >70%。→ **提升层**：工具（MCP 工具描述面）／可复用 Skill（工具命名检查单）。触发词：tool name、flow ID default、function names and code comments、single MCP server、negative boundary、选择不一致。

## r1506B-2 · 超时按"最内层显式 → 全局 → 默认"三层解析，`0` 是"关闭覆盖"的哨兵而不是零秒超时（来源：docs.langflow.org/mcp-server，23,806 字符，2026-12-21 r1506B 实拉；逐串命中 `A value of 0 disables the per-component override and falls back to the global setting` / `The default is 180 seconds` / `If LANGFLOW_MCP_SERVER_TIMEOUT is set to a value greater than LANGFLOW_MCP_TOOL_EXECUTION_TIMEOUT, the server timeout takes precedence and becomes the actual limit for tool calls`）

- **★求值顺序是三层**：组件级 `Tool Execution Timeout` → 全局 `LANGFLOW_MCP_TOOL_EXECUTION_TIMEOUT`（默认 180s）→ 内置默认 180s。→ 判据：调不动超时时先确认自己改的是哪一层，别在组件上填了数字却被全局压着。
- **★`0` 不是"零秒超时"，是"撤掉这一层覆盖"**：`A value of 0 disables the per-component override and falls back to the global setting`。→ 判据：**哨兵值必须显式定义并写进文档**——否则运维填 0 期待"立即失败"，实际得到"回落全局"，故障现象与预期完全相反。
- **★更大的外层上限会压过内层**：当 `MCP_SERVER_TIMEOUT` 大于工具级超时，服务器超时成为实际上限。→ 判据：只把组件值调大可能**毫无效果**；调超时要按"最大那个赢"的心智模型，从外到内一起看。
- **提升层**：工具（MCP 超时配置面）／工作流（调参顺序：先定外层上限再定内层覆盖）。触发词：tool execution timeout、per-component override、0 disables、180 秒默认、server timeout takes precedence、三层求值。

## r1507A-1 · 工具元数据只做"告知面"：`audience` 是发现过滤不是权限，`idempotent` 声明不等于去重实现（来源：activepieces.com/docs/build-pieces/piece-reference/ai-metadata.md，4,834 字符，2026-12-21 r1507A 实拉；逐串命中 `audience is a discovery filter, not a permission` / `It controls which catalogs an action appears in; it does not prevent execution` / `so don't rely on it to keep a dangerous action away from agents` / `idempotent declares whether calling the operation twice with the same input is safe` / `it does not by itself prevent or trigger retries` / `Reads, upserts, and set-value operations are idempotent; anything that creates, sends, or appends on every call is not` / `Atomic over composite` / `agents fill inputs from the property schema, not from a UI` / `say which one to use when` / `Mark an action human when it only makes sense with the builder around it`）

- **★`audience` 只裁剪目录，不拦调用**：标 `human` 只是让它不出现在 agent 的发现面，执行侧照旧可调；原文直说 `a discovery filter, not a permission`、`does not prevent execution`、`don't rely on it to keep a dangerous action away from agents`。→ 判据：**"没暴露给 agent" ≠ "agent 调不动"**；要挡危险动作必须在执行侧加校验（作用域/审批/白名单），可见性只能减少误选，挡不住越权。
- **★`idempotent` 是给调用方的重试契约，不是去重实现**：它声明"同参重复调是否安全"（读、upsert、置值＝安全；创建、发送、追加＝不安全），但本身"既不触发也不阻止重试"。→ 判据：**声明幂等的工具，服务端仍要自建幂等键**（与 `ei-reliability` 的 `sagaId:stepName` 同源）；这条只在"要不要重试"那一步替调用方省掉猜测。
- **★给 agent 的工具要四件齐：原子、显式入参、输出 schema、写明何时用哪个**：一个动作对一项能力（Create Task 优于 Create Task and Notify，多步由 agent 自己拼）；每个行为都要有 documented prop 可触达（agent 从 schema 填参，不点 UI）；要有输出 schema；相似动作在 aiMetadata.description 里写"何时用这个"——原文点明那句话往往决定检索挑中谁。
- **与 §r1506A-3（工具命名与负向边界）、§r1397B-3（发现面语义检索）分工**：那两条管"叫什么、怎么被搜到"，本条管**元数据能承诺什么、不能承诺什么**，重叠约 30%、独有增量 >60%。→ **提升层**：工具（工具元数据语义）／可复用 Skill（写工具描述的四问）。触发词：audience discovery filter、not a permission、does not prevent execution、idempotent declaration、does not prevent retries、atomic over composite、documented prop、say which one to use when。

## r1508A-1 · 工具档只"选工具"，不授执行权；代理的工具清单是快照，全局后加不会回填（来源：docs.openclaw.ai `gateway/config-tools/tool-policy.md`，28,225 字符，2026-12-21 r1508A 实拉；逐串命中 `Full selects tools; it does not grant **Full access** execution permissions` / `A catalog entry does not mean a tool or plugin is configured, connected, or authorized in the current session` / `When you grant an agent its first extra tool, its own list starts with the tools it already inherits` / `Later changes to global grants don't change that list` / `Turning a tool off doesn't stop the agent from inheriting grants` / `tools blocked by global settings have no switch` / `**Disable All** also adds explicit denies for them` / `Their catalog rows do not bypass the GitHub workspace and identity checks`；全库 `Full selects tools` 0 · `catalog entry` 0）

- **★"工具档选满了"只是选工具，不是给权限**：`full` 档只决定候选面，真正的执行权由会话里的 Permissions、全局/代理/提供方/allow-deny/owner/文件系统/沙箱层层再判；目录里有条目**不代表**该工具在当前会话已配置、已连通、已授权。→ 判据：报"工具已开但调不动"时先分清是**选择层**没选、还是**执行层**拒了，两层日志不同。
- **★代理的工具清单是一次快照，不是实时视图**：给某个代理加第一个"额外工具"时，它自己的清单以**当时已经继承到的工具**为起点；此后全局再放开新工具，**不会**自动进这个代理的清单；反过来，全局关掉某工具也**不阻止**该代理继续继承已有的授予。→ 判据：改全局工具策略后必须**逐个代理**核对，不能假设"全局改了大家都变"。
- **★被全局挡住的工具在代理界面没有开关**：没有开关不是 UI 缺陷，是上层在压；而 `Disable All` 会给运行期才出现的工具（身份、发布、transcript 一类）补上**显式 deny**——它们不会因为"目录里还能搜到"而绕过工作区/身份/调用者检查。
- **与 §r1402C-2（插件 `toolsAlsoAllow` 边界）、§r1397B-3（发现面语义检索）分工**：那条管插件能否追加工具、核心名与歧义名被拒；本条管**档位/代理/全局三层之间的继承与时点**。→ **提升层**：工具（工具策略分层）／工作流（改完策略的逐代理复核）。触发词：tools.profile、Full selects tools、not execution permissions、catalog entry、first extra tool、later global grants、no switch、Disable All explicit denies。

## r1509A-4 · 工具检索的选择器只改"看不看得见"，不改"允不允许"（来源：docs.openclaw.ai `tools/tool-search.md`，16,257 字符，2026-12-21 r1509A 实拉；逐串命中 `Selectors control presentation, not authorization` / `allow/deny, sandbox, provider, and session restrictions apply first` / `include: [] defers nothing` / `Exclusion wins` / `No regex or group:* expansion` / `A tool family is shown or deferred as one unit` / `Client-provided tools are search-only; their names and descriptions never enter the system prompt` / `The directory is limited to 18,000 characters` / `Do not follow a continuation cursor in truncated text`；全库 `tool_search` 0 · `dispatch_action` 0 · `catalogMode` 0）

- **★选择器不是授权层**：`include`/`exclude` 只决定哪些 schema 延迟、哪些直连；allow/deny、沙箱、provider、会话限制**先生效**。同一选择器内字段 AND、选择器之间 OR、**排除优先**；`include: []` 表示**一个都不延迟**；空选择器、未知字段、不支持的 source 一律被拒。
- **★名字匹配有它的脾气**：只写 `name` 的选择器**跨所有 source** 匹配；名字会 trim + 转小写，并接受别名（`bash`→`exec`）；`*` 是通配但**不支持正则、不展开 `group:*`**；MCP 工具注册名是 `<safe-server>__<safe-tool>`，非法字符转 `-`、不以字母开头加 `mcp-`/`tool-` 前缀、撞名加数字后缀——`mcp probe --json` 只能预览，运行期后缀可能不同。
- **★可见性按"族"和"必需"兜底**：工具族整体显示或整体延迟（`sessions_spawn`/`subagents`/`agents_wait` 只一起出现）；核心编码原语与运行时必需工具**即使被选中也保持可见**；客户端提供的工具**只能搜到**，名字与描述永不进系统提示。
- **★目录有硬预算**：目录限 **18,000 字符**、catalog 不变时复用（保住前缀缓存）；插件可用 `"loading": "always"` 让高频工具常驻，但所有常驻工具共分 **13,000 字节**定义预算。
- **★大结果与坏参数的处理口径**：`dispatch_action` 遇到超大结果只给首尾内联 + `Full output:` 私有文件（沙箱/远程 agent 无路径），并且明令**不要在截断文本里追"续读游标"**；非法参数在工具执行前就失败，报被拒字段与收到的类型，schema ≤8,192 字符时全量回传，否则给有界签名 + `tool_describe`。**提升层**：工具（工具面预算与选择器语义）／工作流（大结果取全文的正确路径）。触发词：presentation not authorization、include 空数组、exclusion wins、bash→exec 别名、工具族整体、18,000 字符、13,000 字节常驻预算、续读游标不要追。

## r1519A-2 · 同一模型换 harness 涨 18.8 个百分点：先分清"能力缺口"与"执行/交付失败"再决定换不换模型（来源：HF Blog `adaptionlabs/a-better-harness-can-unlock-smaller-models` 2026-12-17，2026-12-22 r1519A 实拉；逐串命中 `changing the harness moved the base model's criterion pass rate from 67.10% to 85.92%` / `much of Qwen's lost score came from failures in execution and delivery, before the quality of the legal answer could be evaluated` / `Some runs ended without a usable file` / `looped on malformed tool calls` / `lost track of instructions after large file reads` / `bounded file reads` / `returned actionable tool errors` / `preserved key state during context compaction` / `validated deliverables before exit` / `Missing-path write failures fell from 120 to zero`）

- **★分数低不等于模型弱**：Harvey LAB 140 道固定题、权重不变，只换 harness：67.10% → 85.92%（+18.82pp），后训练只再推到 88.03%；同一 harness 换更大模型（GLM-5.2）也有 88.39% → 90.64%。
- **★先清四类执行/交付失败，再谈能力**：① 读文件不设上限（读过大文件后丢指令）；② 工具错误不可行动（模型不知道该改什么，于是反复畸形调用）；③ 压缩上下文时丢关键状态；④ 退出前不校验交付物（跑完了却没有可用文件）。四项修完，缺路径写入失败 120 → 0。
- **判据**：一轮结果很差时先给失败轨迹分类——"压根没产出可交付物／卡在工具调用／压缩后忘了要求"归执行层，改 harness；只有清掉这些之后剩下的错，才可能是真实能力上限（作者原话：剩下的错更可能反映真实能力限制）。
- **顺序也有讲究**：harness 稳了才做后训练——可靠 harness 产出的轨迹才是"模型还不会什么"的干净证据，否则在用噪声教模型。
- **提升层**：工作流（失败归因顺序）／可复用 Skill（交付前四检：读量有界、工具错误可行动、压缩保状态、退出验交付物）。

## r1542B-1 · 工具策略只要含"执行方自我实施不了"的规则，整轮就降级——收窄权限要用具名 deny，不用 allow 白名单（来源：docs.openclaw.ai `plugins/codex-harness/restricted-turns`，5,604 B，2026-12-23 实拉）
- **★降级条件与生效时机**：有限 `tools.allow`、per-run allowlist、`disableTools`，或含通配符/未知名 deny（如 `browser` 不在可保名单）⇒ 该轮 restricted，执行体丢掉 shell/文件/代码模式/MCP/钩子/子代理，只留外壳转交的允许工具；只有**具名且在可保名单内**的 deny 才"只禁一个、其余不动"。策略变更**从下一轮生效、同会话不用重启**（别套用"改配置要重启"）。→ 判据：收窄权限写具名 deny；写 allow 白名单等于接受能力面整体作废。
- **★deny 会牵走执行体里对应的原生特性，managed 强制开启时该轮在模型运行前直接失败**：禁 `plugins` 连带关 `tool_suggest`/`recommended_plugins`，禁 goal 三件套关 `goals`，禁 `web_search` 关三档搜索开关；上游强制开启被禁特性 ⇒ 这轮**根本跑不起来**（fail-fast 而非静默降级）。→ 判据：改策略前先问"这条 deny 会牵走什么"，改完当轮做一次冒烟。
- **判重与提升层**：`restricted-turns`、"整轮降级"、"deny 连带关特性" 全库 0 命中；与 r1541A-3/r1404B-1（技能 gating 三态）分工：那两条管**技能能不能被看见**，本条管**工具策略写错时能力面怎么塌**。→ 工具（策略语义）／工作流（改策略后冒烟）。

## r1570B-2 · 能力可见性不是执行守卫：`isAvailable` 读的是启动配置快照，执行时必须现算（全文见 `references/knowledge-base.md` §r1570B-2，本行仅留路径）
## r1571A-4 · 不可信邮件只交给"受限读者"：权限写在执行体上，并用一封自寄攻击邮件来验收（全文见 `references/knowledge-base.md` §r1571A-4，本行仅留路径）
## r1573A-2 · 装配"先证明能答再落盘"：保存前真答一次、本地模型未过激活不给入口、未鉴权暴露前置拦停（全文见 `references/knowledge-base.md` §r1573A-2，本行仅留路径）

## r1580B-2 授权按工具身份，不按名字：别名匹配会越权
- 见 references/knowledge-base.md §r1580B-2（授权按工具身份不按名字，别名撞名即越权）。
## r1581C-2 · 名字解析命中多个就是失败：不许取第一个；比较前先归一大写与标点（全文见 `references/knowledge-base.md` §r1581C-2，本行仅留路由）
## r1582B-4 · 重新审批要把“新增了哪些能力”摆出来，而且必须有可比的旧清单（来源：docs.openclaw.ai/releases/2026.12.19.md（130,102 B / 12,087 词，2026-12-24 r1582B 一手实拉）；逐串命中 `Shows which new capabilities a node requests when it needs approval again, even if its commands have not changed` / `OpenClaw marks additions only when it has the previously approved list to compare against` / [#229641]；全文见 `references/knowledge-base.md` §r1582B-4，本行仅留路由）
## r1583A-3 · 受限运行要同时关掉“工具发现”和“工作区钩子”，只给显式清单（来源：docs.openclaw.ai/releases/2026.12.14（Security and Privacy 段，Gemini CLI 受限运行条）；逐串命中 `restricted Gemini CLI runs`／`tool discovery`／`workspace hooks`；全文见 references/knowledge-base.md §r1583A-3，本行仅留路由）
## r1583C-1 · 扩 worker 的工具面不等于扩协调者的工具面：两把独立许可，且必须逐一点名（来源：docs.openclaw.ai/releases/2026.12.15（Security and Privacy · Agent permissions 段，426,400 B / 38,706 词，2026-12-24 r1583C 实拉）；逐串命中 `delegateToolsWithoutOwnAllowlist`／`delegateToolsTo`／`allowAgents`；全文见 references/knowledge-base.md §r1583C-1，本行仅留路由）
## r1584B-3 · 能力不足时的降级三原则：执行降级不失败、用户偏好不被篡改、降级必须显式可见（来源：docs.openclaw.ai/releases/2026.12.13（Models and Providers 段 speed 超限回落条 + Web UI 段 New Session 默认项条）；逐串命中 `saved speed exceeds known model limits`／`Your saved preference stays the same`／`submitting Ultrafast instead of Standard`；全文见 references/knowledge-base.md §r1584B-3，本行仅留路由）
## r1584C-4 · 热重载的边界：新任务用新配置，在飞任务沿用原配置，不得中途换（来源：docs.openclaw.ai/releases/2026.12.19（Plugins 段，Gateway 不重启重载插件时在飞工作保留原设置条）；逐串命中 `plugins using outdated settings or failing to reach a replaced plugin`／`Work already in progress keeps its original settings`；全文见 references/knowledge-base.md §r1584C-4，本行仅留路由）
- **r1587B-5** 内置 MCP capture 不得覆盖本次运行选定的工具限制与登录方式；读不到选定设置就失败（来源：openclaw releases 2026.12.11 §Models and Providers；逐串命中 `Fixes bundled MCP capture overwriting the tool restrictions and sign-in method selected for a Gemini CLI run. If OpenClaw cannot read the selected settings, the run fails instead of using older settings`）→ 全文见 references/knowledge-base.md §r1587B-5；本行仅留路由。
- **r1589A-4** 被能力上限钳制时报告请求/上限/生效三值，并点名是哪套配置施加的（来源：openclaw releases 2026.12.20 §Models and Providers；逐串命中 `Distinguishes a model profile’s preferred reasoning level from one you requested when the model supports only a lower level` / `Shows which profile the CLI used for a completed turn` / `omits the profile if the prompt opted out or replaced the system prompt`）→ 全文见 `references/knowledge-base.md` §r1589A-4；本行仅留路由。
- **r1589B-2** 精确模型名必须赢过别名：别名排在前也不得改账号（来源：openclaw releases 2026.12.19 §Models and Providers；逐串命中 `Fixes media requests using the wrong account when an alias appears before the exact model name in your settings` / `This could send a work transcription to a personal account`）→ 全文见 `references/knowledge-base.md` §r1589B-2；本行仅留路由。
- **r1590B-5** 本地「auto」默认值不要原样透传给下游枚举——应省略字段（来源：openclaw releases 2026.12.8 §Models and Providers；逐串命中 `Fixes Deepgram Flux Multilingual (`deepgram/flux-general-multi`) sending `language_hint=auto` when the shared audio language is set to `auto`, omitting the hint so automatic language detection can run while keeping explicit hints intact.`）→ 全文见 `references/knowledge-base.md` §r1590B-5；本行仅留路由。
- **r1591C-5** 给机器读的 JSON 结果里不许混交互提示；非交互的登录/登出要直接告诉人缺哪个插件、怎么装（来源：openclaw releases 2026.12.20 §Plugins and Integrations；逐串命中 `Keeps plugin installation prompts out of JSON results for directory and channel capability checks. Noninteractive channel sign-in and sign-out now explain how to install a missing plugin.`）→ 全文见 `references/knowledge-base.md` §r1591C-5；本行仅留路由。
- **r1592A-3** 异步启用的技能不得回填进已改过的草稿：晚到的装配结果只对发出请求那一刻的输入生效（来源：openclaw releases 2026.12.15 §Native Apps（PR #219468）；逐串命中 `no longer inserts its command unexpectedly / After sending, you may need to select the skill again`）→ 全文见 `references/knowledge-base.md` §r1592A-3；本行仅留路由。
- **r1592C-5** 点名应用的插件推荐只给标题里点名该应用的官方插件；没有匹配就建议按能力搜或给精确包名（来源：openclaw releases 2026.12.12 §Plugins and Integrations（PR #216403）；逐串命中 `official plugins that name the app in their title / suggests searching by capability or giving the exact package name`）→ 全文见 `references/knowledge-base.md` §r1592C-5；本行仅留路由。
- **r1593A-2** 乐观保存三态：先预览、被拒回滚并保留草稿可改、刷新失败留已保存+Retry（来源：openclaw releases 2026.12.15 §Web UI（PR #217596 / #217601 / #217578）；逐串命中 `the usage label previews your new account name as soon as you save, then reverts and leaves your draft editable if the rename is refused / The model picker previews stars and reordering in Favorites as you save, reverses rejected edits and keeps saved changes visible with Retry if refreshing fails / the row leaves Archived immediately and returns with an error if the Gateway refuses the request`）→ 全文见 `references/knowledge-base.md` §r1593A-2；本行仅留路由。
- **r1600C-1** 连接验证通过≠鉴权可用：提示 Authentication was not exercised 时必须用真实任务类型实测（来源：Dify docs 2026-12-25 r1600-C 实拉 https://docs.dify.ai/en/cloud/use-dify/build/new-agent/external-agents.md；逐串命中 `Connection verified. Authentication was not exercised.` / `with the kind of task your workflows will send`）→ 全文见 `references/knowledge-base.md` §r1600C-1；本行仅留路由。
- **r1600C-4** 删外援要重绑并重发布；在一处选替代会默认把同工作流其他用过它的节点一并切过去（保留各自设置）（来源：Dify docs 2026-12-25 r1600-C 实拉 https://docs.dify.ai/en/cloud/use-dify/build/new-agent/external-agents.md；逐串命中 `removes the agent for good` / `the other nodes in that workflow that used the deleted agent switch to it too, and keep their settings` / `Also connect other unconnected nodes`）→ 全文见 `references/knowledge-base.md` §r1600C-4；本行仅留路由。
- **r1608A-3** Dify 文档 Metadata 生命周期：内置字段默认关闭、生成后不可改（5 个内置字段）；自定义字段名限小写/数字/下划线且类型建后不可改；删除分 Panel 全局/Editor 选中/文档详情单文档；批量 Apply to All Documents 默认只更新已有该字段的文档（来源：Dify docs 2026-12-25 r1608-A 实拉 https://docs.dify.ai/en/cloud/use-dify/knowledge/metadata.md 16,983B `926383904b64`；逐串命中 `Disabled by default; requires manual activation` / `Fields and values cannot be modified once generated` / `lowercase letters, numbers, and underscores only` / `Deleting a field deletes it and all its values` / `Unchecked (Default)`）→ 全文见 `references/knowledge-base.md` §r1608A-3；本行仅留路由。

- **r1608C-1** Chat Web App：Chatflow 发布即得响应式对话应用，跨会话保上下文；前置表单必填齐才激活 Start Conversation（每个字段都加摩擦，只问能改善回答的）；每条会话线程独立 memory/context，支持 Start new / Pin / Delete；每条回复自动生成 3 个语境相关追问；STT 麦克风实时转写可编辑、浏览器需授权；知识库引用显示在回复下方可点击（来源：Dify docs 2026-12-25 r1608-C 实拉 `publish/webapp/chatflow-webapp.md` 6,798B `2130758d654a`；逐串命中 `Each conversation thread maintains its own memory and context` / `Every form field adds friction` / `System generates 3 contextual next questions after each response` / `Start Conversation button activates only after required fields are filled`）→ 全文见 `references/knowledge-base.md` §r1608C-1；本行仅留路由。
- **r1612C-1** MCP 目录成本只能在真实 harness 配对实测：`tools/list` 字节数不是 token；`enabled_tools` 只过滤客户端发现后的目录、不缩服务端清单；失败配对显式排除不得记 0 成本（来源：GitHub `morluto/rea` `docs/mcp-catalog-evaluation.md`，8,695 B，SHA `c47c59a190b62fad99fe6e37db43e3b6a2c7d0df`，2026-12-25 r1612-C 经 GitHub MCP 实拉；逐串命中 `tools/list JSON byte count measures transport size` / `enabled_tools filters the catalog after client discovery` / `Failed pairs are explicit and excluded from the median`）→ 全文见 `references/knowledge-base.md` §r1612C-1；本行仅留路由。

## r1617C-1 · 共享偏好不是覆盖写：每页 cursor 绑定 revision，冲突留成 alternative 并靠 operation_id 幂等；终态回执不腾退，10,000 次后新编辑永久堵死（来源：omnigent-ai/omnigent `docs/shared-preferences-api.md`，SHA `7ff8d69aebf8d623c1664b9736861e10e8266d83`）
- **★按 revision 快照分页 + 乐观版本**：`GET /v1/preferences/shared` 返回 protocol version 1、identity、namespace revision、entries、unresolved conflicts、next_cursor；`limit` 1–100。cursor 绑定 namespace+revision，翻页间有任何编辑提交就 409：丢弃已收页从第一页重来，每页内部一致，只发布同一 revision 的完整快照，绝不采用部分页。写操作必须用新 UUID `operation_id`（重试同一操作保留原 ID）、返回的 identity、`expected_version`；同一 operation_id 换 body 409 且不落盘，重试原样返回原结果（含旧 revision），客户端不得拿旧回执覆盖新状态。
- **★冲突是替代方案不是覆盖**：每次消耗的操作返回 `applied`（版本前进）/ `unchanged`（值已是当前值，即使 caller 版本较旧，版本不动）/ `conflict`（当前值继续生效，提交的操作成为 conflicts 里的 durable alternative）；独立 key 各比自己的 version。解决冲突要读最新快照，用当前 version、选中的值和冲突 operation ID 列表 `resolves` 提新操作，只移除点名的 alternative；stale resolution 再产生冲突并保留原项。missing/wrong-key conflict ID、future version、限额耗尽均 409 且不消耗操作；foreign identity 403，malformed 422。
- **★有界记录与不可逆堵死**：整条存储记录 >16,000 bytes 返回 400 `invalid_input`（即使 value 单看够小），不提交但 operation_id 可用更小请求重试。v1 每 user/workspace 限 512 个 distinct keys（含删除）、128 个未解冲突、10,000 个 consumed operations；每个 `{"value":...}` JSON 编码 ≤8,192 UTF-8 bytes，名称 ≤128 字符。receipts 与 deletions **不过期**；到 10,000 次后所有新 ID 永久被拒（连 unchanged edit、冲突解决都拒），读与相同重试仍可用、open conflicts 可见但无法解——没有 retention/compaction 与有界账号删除前，这不是可扩展的长期配置协议。
- **判重与提升层**：`shared_preferences_authority_id` / `expected_version` / `10,000 consumed operations` / `conflict operation IDs` / `resolves` 组合全库 0；与 r1593A-2（乐观保存三态）互补：那条管 UI 回滚，本条管持久层的版本/冲突/回执。**提升层**：工具（preferences 协议）／工作流（多端编辑不覆盖）／可复用 Skill（乐观并发检查表）。触发词：shared preferences、shared_preferences_authority_id、expected_version、operation_id、next_cursor、conflict alternatives、resolves、10,000 consumed operations、installation_id。
