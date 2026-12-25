# Agent 能力装配

**一句话结论：能力面 = 指令（怎么做/何时查）+ 知识（什么是真的，按需检索）+ 工具（单个动作、参数三态、关键步骤做成可审计的 flow）；四样混在一起就是既贵又查不到、也留不下痕。**

## r1390A-1 · 指令管行为、知识管事实：知识按需检索，常变数据进活表，检索触发句必须写进指令

- **来源**：Activepieces《Agent Knowledge》（www.activepieces.com/docs/agents/knowledge.md，3,298 B，2026-12-17 r1390A 实拉；命中 `Everything in an agent's instructions has to fit the model's context window, and all of it is read on every single run` / `A file is split into chunks and indexed, and the agent searches it only when it needs something` / `Instructions are for how to behave. Knowledge is for what's true` / `If a flow already writes the data, use a table`）。
- **★指令是"每一轮都读一遍"的固定成本**：贴在指令里的内容占满上下文、拖慢并加价每一次运行，与本次是否相关无关；知识是分块索引、只在被问到才召回，"三百页手册在没被触及时不花钱"。
- **★选文件还是活表，看数据由谁改**：文档/政策/指南这类很少变 → 上传文件；由流程持续写入的数据 → 指向表，agent 读到的就是当前真相，不需要反复重传。贴进指令的清单一旦变了，就出现"两份真相、其中一份是错的"。
- **★知识只告诉 agent"能查什么"，不会告诉它"何时该查"**：触发条件必须写进指令，例如"回答价格问题前先查价格表，凡不在表里的数字一律不报"——不写这句，知识区形同摆设。
- **★硬前置不满足就整块不出现**：需要向量扩展与 embedding 能力（本平台是 Postgres `pgvector` + AI Center 配 embeddings）——缺了就整块知识区隐藏，不是降级成关键词搜索。
- **判据**：同一条内容纠结放哪 ⇒ 问"它每轮都要读吗、它会变吗"：两者皆否进指令，否则进知识；进知识就必须补一句检索时机。**提升层**：工作流（个人知识库的装配与检索触发）。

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

## r1397B-3 · 工具发现面（来源：Activepieces Tool search，180,493 B）
- 按任务描述语义检索动作/触发器，不翻目录；索引＝为 agent 写的描述嵌入。
- 低于阈值丢弃不补齐；空结果＝真无匹配。
- 向量扩展缺失时降级关键词模式而非报错；索引启动自动建、随目录同步。
- 知识管"能查什么"，指令管"何时查"。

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

### r1405C-1 保留ID与历史保全迁移

## r1405C-1 保留 ID 冲突与"保全历史"的迁移判据

来源：docs.openclaw.ai 的 `cli/agents.md`（保留 agent ID 与 setup 恢复段）。

**保留 ID 是不可改名的系统位**：`openclaw`、`crestodian` 为保留系统 agent ID（大小写不敏感）。显示名可以叫 `OpenClaw`，但 ID 不能是。已配置的 agent 若占了保留 ID，会与受管 setup 冲突；`openclaw` 这一个还会让 setup 助手被省略，以免递归自委派。**Full Access 与工具白名单都不能解决这个冲突**——役权问题只报 conflict，不报 approval。

**迁移的唯一合格判据是"历史是否保全"**：换 ID 必须同时保住工作区、会话、数据库归属、渠道绑定与凭据。只改配置键、或者删了重建，都不算迁移，因为历史随之丢失；这条恢复路径没有自动重命名，动之前先备份受影响状态。

**setup 工具的作用域**：它管的是承载当前对话的那个 Gateway，不按节点或主机去选别的 Gateway。要在另一台机器上执行已授权任务，先核实目的地，走可用的远程执行工具与其常规审批；本地 agent-ID 迁移不是那个远程任务的先决条件。`/openclaw` rescue 只接支持的子命令，不接受任意 setup 指令，也无法用一段自然语言打开缺失的工具。

## r1411C-1 · 免确认清单靠"统计高频只读调用"生成，不靠凭印象授权（来源：GitHub `shanraisshan/claude-code-best-practice` `best-practice/claude-skills.md`，SHA `e037661478833ed2d90d98024af9e819ac154b9e`，2026-12-17 r1411C 经 GitHub MCP 实拉；命中 `Scan transcripts for common read-only Bash/MCP calls and add a prioritized allowlist to .claude/settings.json to reduce permission prompts`）
- **★做法**：**扫历史转录**，统计真正被反复调用、且**只读**的 Bash / MCP 调用，按频次排优先级，写成 allowlist；目标是**减少打断**，不是放宽权限面。
- **两条硬约束**：① **只收只读**（查看/查询/列目录/读文件），写入、删除、推送、改配置一律不进免确认名单；② **按实测频次排序**，凭想象列一堆"可能会用"的命令只会把权限面做大而不减少打扰。
- **判据**：**免确认名单是"统计产物"不是"偏好清单"**——每次扩充前先问"它在转录里出现过几次、是否只要读"；出现频次低又非只读的，宁可留着确认。
- **提升层**：工具（权限面按频次治理）/ 工作流（转录→统计→收窄）。触发词：免确认清单、allowlist、只读白名单、扫转录、减少打断、权限面最小化。

## r1419A-2 · 模板包三态与官方源 fail-closed（来源：docs.openclaw.ai `clawhub/templates`，15,659 B，2026-12-18 r1419A 实拉；逐串命中 `Hosting a Template does not enable local preview or installation` / `responses keep the stored package name` / `must remain active and match its scope` / `fails closed with 503`）
- **★发布 / 读取 / 安装是三件事**：发布与精确名读取默认开放；安装是本地动作（检查→规划→同意→加入），托管不带来可装。
- **★引用归一、存储名不改**：`release-brief`(maker) 按 `@maker/release-brief` 读，响应仍回存储名——别名是地址，不是重命名。
- **★scope 是责任编码**：scope 的当前发布者必须有效且一致，失活即不可解析；转让要改 scope。
- **★官方源 fail-closed**：撤认定不自动下架，但非空 feed 以 503 + no-store 关闭，须发布新快照才恢复。
- **★包结构**：`package.json.openclaw.template → CLAW.md`；frontmatter 声明 + 正文原样作 `SOUL.md`。
- **提升层**：可复用 Skill / 工作流。触发词：Template、发布≠可装、@publisher/slug、Official feed、503 no-store。

## r1422A-2 · 能力包 = 一份技能目录 + 每宿主一份薄清单：清单只声明"挂哪些面"，不为每个宿主复制技能；市场索引按登录类型分（来源：github.com/openai/plugins `README.md` + `plugins/figma/.codex-plugin/plugin.json`，github.com/google-gemini/gemini-skills `README.md` 与根目录清单，2026-12-18 r1422A 经 GitHub 接口实拉全文；逐串命中 `Each plugin lives under` / `with a required` / `manifest and optional companion surfaces such as` / `plugin-level` / `and other supporting files` / `The default marketplace lives at` / `API key login users have a separate marketplace at` / `"skills": "./skills/"` / `"apps": "./.app.json"` / `"capabilities"` / `"defaultPrompt"` / `--list` / `--skill`）

- **★包结构是"一个目录 + 一份清单 + 若干挂载面"**：每个包在自己的目录下必带清单（`plugins/<name>/.codex-plugin/plugin.json`），可选挂载面固定这几类——`skills/`（方法）、`.app.json`（应用/UI 入口）、`.mcp.json`（外部服务）、包级 `agents/`（预置子代理）、`commands/`（固定指令）、`hooks.json`（生命周期钩子）、`assets/`。**清单不给实现，只给指针**：`"skills": "./skills/"`、`"apps": "./.app.json"`——**方法、服务、钩子各自独立成面，谁坏谁下**。→ 判据：把"方法"和"外部服务"和"必然执行的钩子"混在一个大文件里，等于一处失效全包失效。
- **★多宿主靠薄清单分叉，技能本体不复制**：同一套技能在 `.claude-plugin/`、`.codex-plugin/`、`.cursor-plugin/`、根 `plugin.json` 各放一份**薄清单**，技能内容只留一份 `skills/`。→ 判据：**发现自己在为第二家宿主复制技能正文，就是分层错了**——复制的那份必然漂移。
- **★清单要写"用户会怎么说"，不只是"这是什么"**：`interface` 里除 `displayName`/`shortDescription`/`longDescription` 外还有 `defaultPrompt`（2–3 条可直接点用的整句）、`capabilities`（`Read`/`Write`/`Interactive` 显式声明）、`category`、法务三链（website/privacy/terms）、`brandColor` 与图标。**`defaultPrompt` 是整句而不是关键词表**——它决定"第一次怎么被用起来"；`capabilities` 是**能力面声明**，比描述文字更适合做权限对照。→ 判据：技能/包的元数据里只写抽象描述、没有一句"用户会原样说出口的话"，触发召回就靠运气。
- **★市场索引与凭据类型分开**：默认市场 `.agents/plugins/marketplace.json` 指向 `plugins/`，**API-key 登录用户另有一份 `api_marketplace.json`**——同一批包按**获取方式**分市场，而不是按内容分。安装侧配套 `--list`（先看有什么）与 `--skill <name>`（精确装一个），**先列后装**。
- **判重**：全库 `plugin.json`/`marketplace`/`defaultPrompt` 组合 0 命中；既有"包结构 `openclaw.template → CLAW.md`"讲**单技能发布物**，本条讲**多面能力包与多宿主薄清单**，重叠 <35%。**提升层**：工具（清单字段与挂载面）/ 工作流（先列后装、按凭据分市场）/ 可复用 Skill（技能库分层：方法/服务/钩子三面分离）。
- 触发词：能力包、插件包、manifest、marketplace、多宿主、skills 目录、hooks.json、defaultPrompt、精确安装。

## r1430A-1 · 扩展点对未知输入要报错，不许静默回落到"空栈"（来源：GitHub `BitterSecurity/Decepticon` `docs/library-usage.md` 16,178B，2026-12-18 实拉；逐串命中 `without it, build_middleware raises KeyError for unknown roles`、`Silent fallback to an empty stack would mask real bugs in plugin code`、`the factory raises KeyError for roles not in AGENT_TIERS`）

- **★"能跑但什么都没装"是最坏的失败形态**：自定义角色未声明 `slots` 时，官方实现直接 `KeyError`，理由写得很直白——**静默回落到空栈会把插件里的真 bug 掩盖掉**。空栈能跑通、能出答案，只是没有中间件：限流、审计、缓存、模型兜底全部消失，且没有任何报错。
- **★三处扩展点统一 fail-fast**：`slots=`（角色→中间件集合）、`default_role=`（模型档位继承）、`skill_sources=`（技能来源路径）。三处都是"不传就猜"，官方全部改成"不传就报错"，并各自写明"猜错的后果是什么"。
- **★判据**：自建扩展点/装配器时，凡"缺参数就按默认推导"的分支，问一句"猜错时会不会看起来一切正常？"——会，就改成抛错，并在错误信息里写"你没传 X，猜成 Y 会导致 Z 失效"。
- **★与"给默认值"的区别**：**有明确唯一合理默认**（如超时 30s）可以默认；**装配结构**（装哪些能力、走哪套模型档、从哪读技能）没有合理默认，必须显式。
- **判重**：`空栈` 全库 0 命中；`fail-fast` 36 命中但多指校验/门禁的快速失败，未涉"装配结构缺参回落"；与 §r1429B-3 关闭代价互补（那条讲"关掉失去什么"，本条讲"缺参静默什么都装不上"）。重叠约 20%。
- **提升层**：工具（装配器 API 契约）/ 可复用 Skill（扩展点设计）。触发词：空栈、KeyError、装配缺参、静默回落、slots、default_role、skill_sources。

## r1430A-2 · 覆盖现成能力用"三类操作 + 作用域"声明清单，不 fork 源码（来源：同上 `docs/library-usage.md` 的 `PluginBundle` 段；逐串命中 `replaced_tools={"ask_user_question": vendor_slack_ask}`、`disabled_tools=("complete_engagement_planning",)`、`replaced_middleware={"skills": vendor_skills_factory}`、`disabled_middleware=("prompt-caching",)`、`prompts={"soundwave": {"append": ...}, "recon": {"prepend": ...}}`、`replaced_subagents={"recon": ...}`、`roles=("soundwave","recon")`）

- **★改造既有系统只有三类动作，写成三张清单**：**替换**（tool / middleware / subagent 一对一名单）、**禁用**（tool / middleware 名单）、**注入**（prompt 按角色 append 或 prepend）。三类之外的动作（要改逻辑）才需要写代码。
- **★注入要分位置**：`append`（补规则在末尾）与 `prepend`（放最前，抢优先级）语义不同——**同一段文本放错位置，效果完全不同**；给"插入"提供位置参数，而不是提供"覆写整个 prompt"。
- **★粒度越细，冲突越少**：能替换一个 tool 就不要替换整个工具集；能禁用一项中间件就不要重排整条链。判据：**改一份能力=改一行清单，不是改一批源码**——这样升级上游时不产生 diff 战争。
- **★清单本身是审计对象**：`replaced/disabled/injected` 三列能直接回答"这个部署跟官方差在哪"，比读 diff 快一个数量级。
- **判重**：`replaced_tools` 0 命中；`disabled_tools` 2 命中（`wb-context-compressor` 的 MCP per-server 工具禁用以防 tool-chaining），语义是安全隔离而非"覆盖装配"；`整段替换` 5 命中但指配置整体重写（r1426B）。重叠约 30%，增量=三动作分类 + 位置参数 + 一对一粒度。
- **提升层**：工作流（定制与升级解耦）/ 可复用 Skill（插件覆盖清单模板）。触发词：PluginBundle、替换与禁用清单、prompt append/prepend、改一行清单、不 fork 源码、部署差异审计。

## r1430A-3 · 空作用域不是"无作用域"：`roles=()` 被当成"对所有角色生效"（来源：同上 `docs/library-usage.md`；逐串命中 `# Optional role scoping (empty tuple = applies to every role)`）

- **★空集合在作用域语义里是"全部"，不是"没有"**：`roles=()` 意味着这条覆盖**对每个角色都生效**——最容易出的错是"我没填 roles，应该只影响默认角色吧"，实际是全量铺开。
- **★这是"省略即最大"的一类默认值**：与"省略即最小"（不传就不启用）相反。判据：**任何作用域参数上线前必须回答"空值代表全部还是代表没有"**，并在文档里写死；两者都合理，但不能靠猜。
- **★安全写法**：要么强制必填（缺省报错，接 §r1430A-1），要么把"全部"写成显式常量（`("all",)` / `"*"`），让空集合回归"无"。
- **★配套检查**：装配清单渲染时打印"这条规则实际命中 N 个角色"，空集合导致的 N=全量会立刻暴露。
- **判重**：`空元组` / `空集合等于全部` 全库 0 命中；`空作用域` 0 命中；与既有"缺省值三层"类条目不同轴——本条专指**集合型作用域参数的空值语义**。重叠 <15%。
- **提升层**：工具（作用域参数设计）/ 可复用 Skill（装配清单自检）。触发词：roles=()、空元组、空作用域、省略即最大、命中 N 个角色、显式 all。

## r1430B-3 · Command → Agent → Skill 三层分工：入口只分发、Agent 只编排、Skill 只装知识（来源：`shanraisshan/claude-code-best-practice` `implementation/claude-subagents-implementation.md` 3,280B，2026-12-18 实拉；逐串命中 `the Command → Agent → Skill architecture pattern`、`allowedTools: ["Read", "Skill"]`、`maxTurns: 5`、`skills: ["weather-fetcher"]`）

- **★三层各管一件事**：**Command** 是用户入口（一句话触发、参数提示 `argument-hint`）；**Agent** 是执行体（带 `tools`/`model`/`maxTurns`/`memory`，负责编排与返回结果）；**Skill** 是知识（被预载进 Agent 上下文，提供"怎么做"的指令）。官方示例 Agent 只有两个工具：`Read` 与 **`Skill`**。
- **★要预载技能，必须显式授予 `Skill` 工具**：技能不是"自动可读"，而是"需要一个能用技能的工具位"。判据：一个 agent 声明了 `skills: [...]` 却没给 `Skill` 工具，等于装了手册没给手。
- **★入口层不要写业务逻辑**：命令只负责"取参数→选 agent→转交"；把流程写进命令，会让同一逻辑在子代理/定时任务路径上缺失。
- **★Agent 层要带轮数上限**：`maxTurns: 5` 这种小值出现在官方示例里——**示例本身就在示范"给执行体设上限"**，而不是留给运行环境兜底。
- **★知识层不进代码**：把"怎么取数、取哪个字段、返回什么结构"写在 Skill 里，改知识不用改 agent。
- **判重**：`Command → Agent` 0 命中；`三层分工` 15 命中但指其他域（文档/项目分工）；与 §r1430A-2（覆盖清单）分工：那条讲改既有系统，本条讲从零分层的职责边界。重叠 <20%。
- **提升层**：工作流（入口/执行/知识分层）/ 可复用 Skill（agent 定义模板）。触发词：Command→Agent→Skill、入口只分发、Skill 工具位、maxTurns 示例、知识层不进代码。

## r1432B-3 · "装成功"不等于"被加载"：插件可见性由当前 profile 决定，安装与启动必须同 profile（来源：deepseek-plugin.org `/errors/plugin-installed-wrong-profile`、`/glossary`，2026-12-18 r1432B 实拉；逐串命中 `omitting --profile web during installation`、`dsh plugin list --profile web && ls ~/.dsh/profiles/`、`dsh plugin --profile web add <plugin-spec>`）

- **★profile 是隔离的配置集**（`~/.dsh/profiles/` 下分 web / tui / headless）：插件装进 A profile，在 B profile 里根本不存在——CLI 报 success、UI 无面板，不是安装失败，而是装错了面。
- **★固定排障顺序**：①`dsh plugin list --profile web && ls ~/.dsh/profiles/` 一次看清"装哪儿了 + 有哪些 profile" ②重装写全 `dsh plugin --profile web add <spec>` ③**重启宿主 + 浏览器硬刷新**（只刷页面不重启无效）。
- **★同族还有两种"装了不生效"，必须分开报**：build-allowance 拦截（需 build scripts 的 GitHub 包被 fail-closed）；重叠 bundle 导致重复服务注册（`Cannot read properties of undefined (reading 'prepare')`）。混成"插件坏了"会走错修法。
- **判重**：`PLUGIN_NOT_LOADED` 0、`装到哪个 profile` 0；`--profile` 21 命中均为 CLI 参数泛用，未涉及"安装面≠加载面"这条因果。重叠 <20%。
- **提升层**：工具（宿主插件管理）/ 工作流（装配后可见性核验）。触发词：装了不生效、装成功无面板、profile 隔离、dsh plugin list、build allowance 拦截、重复服务注册。

## r1432B-4 · 工具挂死按"永不返回"治理：三根因清单 + AbortSignal 超时 + 结构化错误返回（来源：同上 `/errors/plugin-tool-call-hangs-timeout`）

- **★症状形态**：模型调用第三方插件工具后**整轮永久 hang**，既无结果也无错误——不是慢，是**没有失败通道**。
- **★三根因**：①未处理的 rejected promise ②子进程在等交互式 stdin ③插件内部缺 HTTP 超时。三者都不会自己抛错，"等结果"就变成无限等待。
- **★运行侧四步**：取消挂死轮次 → 读终端日志定位**具体工具名**（不猜） → 禁用/移除该插件恢复工作区 → 上游提 issue。作者侧修法：加 `AbortSignal` 超时并返回**结构化错误**，不要 reject 后沉默。
- **★判据**：外部工具接入前先问"它超时会不会返回"，把"无返回＝失败"写进调用契约；装配清单里每个工具都要有超时预算。
- **判重**：`AbortSignal` 12 命中均为浏览器/网络请求语境，未用于"工具调用契约"；`TOOL_CALL_TIMEOUT` 0。重叠 <25%。
- **提升层**：工具（调用契约）/ 可复用 Skill（插件接入自检）。触发词：工具挂死、整轮 hang、无返回、等 stdin、AbortSignal 超时、结构化错误返回。

## r1433A-3 · 宽作用域不许放大：`all` 也要先派生显式有效集合，派生为空就保持空（来源：docs.openclaw.ai `plugins/architecture-internals/load-pipeline.md`，2026-12-18 r1433A 一手 `.md` 直连 200/20,727B；逐串命中 `resolveEffectivePluginIds` / `If that derived set is empty, OpenClaw keeps the scope empty instead of widening to every discoverable plugin` / `blocked plugin tied to a path-safety warning instead of an unrelated "unknown plugin" error`）

- **实证**：请求期预载即使要 `all` 作用域，也先从**配置启用、启动规划、已配渠道、槽位、自动启用规则**派生一个显式有效插件 id 集合；**派生集为空则作用域保持空**，不放大成"所有可发现插件"。激活规划器只靠 `activation.*` 提示与清单所有权元数据返回**唯一且排序**的 id 列表，**不导入运行时代码**。启动插件选择只额外加入那些 `activation.onConfigPaths` 里的路径**存在且已启用**的插件；没有 startup 元数据的插件只走更窄的触发路径加载。
- **★判据一："全都要"是最危险的作用域默认值**。把宽作用域实现为"跳过筛选"，等于给了任何新装插件一次自动进入运行时的机会；正确实现是**宽作用域 = 用全部派生规则算一遍**，算不出就空着。
- **★判据二：被拒的候选必须带着身份出诊断**。安全门拒绝后仍要输出 plugin id（包括从被拒目录内的清单解析出的 id），这样配置方看到的是"这个 id 被拒 + 路径安全告警"，而不是无关的 `unknown plugin`；全部候选被拒时，安装与能力检查面必须暴露发现告警并附不安全路径。
- **★判据三：规划面不许加载运行时**。排序、去重、按 scope 收敛全部在元数据层完成，一旦规划阶段 import 运行模块，就会把"能不能用"与"能不能跑"耦合死。
- **判重**：`effective-plugin` / `resolveEffectivePluginIds` / `unknown plugin` 全库 0 命中；`activation` 137 处均属别语境（hooks 事件/激活词），无"作用域派生"语义。重叠 <20%。
- **提升层**：工具（插件加载与作用域契约）/ 工作流（安装→规划→加载三段分工）。触发词：宽作用域不放大、派生有效 id 集、activation.onConfigPaths、blocked 仍带 id。

## r1433A-4 · 安全门先于运行、清单只是控制面：三条拒因 + "先修再复检" + 按目录身份验根（来源：同上 `load-pipeline.md` 的 *Safety gates* 与 *Manifest-first behavior* 两段）

- **实证**：安全门在运行时代码执行**之前**跑，三条拒因：① 解析后的入口**逃出插件根**；② 该路径或根目录**世界可写**；③ 非内置插件的路径**属主与当前 uid（或 root）不符**。世界可写的**内置**目录先尝试原地 `chmod` 修好再复检（npm/全局安装常以 `0777` 落地）；内置来源整体**跳过属主检查**。Windows 下插件根可位于目录联接之下（含 Node 版本管理器前缀）：**按目录身份解析并校验根别名**后才打开入口，文件仍须留在该根内。清单（manifest）是**控制面**唯一事实源：识别插件、声明渠道/技能/配置 schema、校验 `plugins.entries.<id>.config`、UI 文案、安装目录信息；运行模块是**数据面**，只负责 `register(...)` 注册实际行为；`activation`/`setup` 是纯元数据，**不能替代**运行时注册或 `setupEntry`。
- **★判据一：门必须在"打开入口"之前，而不是"加载失败之后"**。事后检查只能报错，事前门才能阻止代码执行；入口逃出根、世界可写、属主不符这三条都是"在此之前"就能判的。
- **★判据二：能自动修的只修一类，且修完要复检**。世界可写的内置目录允许 `chmod` 修复后复检；属主不符不做自动提权式修复（那等于绕过门）。
- **★判据三：目录联接按身份而非按路径字符串校验**。否则一个指向别处的 junction 就能让"文件仍在根内"成立而实际内容在根外。
- **★判据四：清单可读 ≠ 可运行**。把"清单里声明了某能力"当成"运行时已具备"，是插件体系最常见的误判；能力检查必须落到注册表。
- **判重**：`world-writable` 3 处均属日志/凭据语境，`世界可写` 0 命中，`manifest-first` 0 命中；与 r1432B-3（profile 隔离致"装成功≠被加载"）互补——那条讲**加载后不生效**，本条讲**执行前的门**。
- **提升层**：工具（插件加载安全契约）/ 可复用 Skill（能力装配检查清单）。触发词：安全门先于运行、入口逃出根、世界可写、属主不符、junction 按身份、清单控制面。

## r1433B-5 · 安装根是"持久安装态"不是缓存，`npm-pack:` 只证明安装形状不证明官方身份（来源：docs.openclaw.ai `plugins/dependency-resolution.md`，2026-12-18 r1433B 一手 `.md` 直连 200/20,159B；逐串命中 `These roots are durable install state, not caches` / `deployment cleanup scripts must leave them in place` / `Proves the managed package install shape; it is not, by itself, proof that the plugin is catalog-linked official content`）

- **实证**：`~/.openclaw/npm/projects/<encoded-package>`、`~/.openclaw/git` 是**持久安装态**，明确写着"不是缓存"：删掉 `~/.openclaw/npm` 或 `~/.openclaw/git` 等于删掉**所有已装外部插件**，**部署清理脚本必须原样保留**；被取代的旧代由 Gateway 自己退役。`npm-pack:<path.tgz>` 复用同一 per-plugin 项目根，把 tarball 作为复制的 `file:` 依赖装进去并**校验安装后的 lockfile 元数据**再信任，用途是"让本地 pack 产物表现得像它模拟的 registry 产物"。
- **★判据一：缓存与安装态必须分开命名、分开清理**。"清理磁盘"类脚本按"缓存"处理安装根，后果是静默卸载；判断依据不是目录长相，而是**删掉后是否需要重装**。
- **★判据二：证据要分级，不是"装上了就算通过"**。raw archive/path 安装只适合本地调试、不证明与已发布包同一条依赖路径；`npm-pack:` 证明**受管包安装形状**；依赖"官方目录关联/可信官方范围/特权辅助能力"的行为，必须另在可信安装路径上验证，**不能从本地 tarball 推断**。
- **★判据三：手工修只能当临时解封，不能当验收**。在受管项目里手工 `npm install` 能让当下跑通，但下一次 install/update 会按包元数据重建项目，所以它不构成包验收证据。
- **判重**：`持久安装态` 0 命中；`npm-pack` 5 处均为此前 r863B 讲"走同一受管根"，未涉**证据分级**；`安装根` 6 处属审计/路径语境。本条独有增量：安装根与缓存的区分 + 三阶证据边界（≥55% 独有）。
- **提升层**：工具（安装根语义与清理边界）/ 工作流（发布前验收的三阶证据）。触发词：持久安装态、清理脚本保留、npm-pack 证据边界、catalog-linked、临时解封非验收。

## r1433C-1 · 撤下一个工具要"显示可滞后、执行必拒"：钉住的旧定义不许跑不可用的能力（来源：docs.openclaw.ai `plugins/feature-plugins.md` 一手 61,211B 的 `Define operations once` / `isToolAvailable` / `A session can still show a previously pinned definition`）

- **原文事实**：operation 带 `tool` 声明即注册成 agent 工具；`isToolAvailable(operation, toolContext)` 返回 `false` 时工厂**不构建**它。
- **★会话可能仍显示"先前钉住的定义"，但该钉住定义无法执行一个已不可用的工具；session actions 与 grants 都不随之改变**。
- **★判据**：能力撤下的验收点是"执行被拒"，不是"列表已刷新"。只验证列表消失的测试，会漏掉"钉住定义还能跑"的真事故。
- **提升层**：工具（能力撤下的双端判据）／工作流（撤能力时的验收脚本加一条直接调用）。

## r1433C-2 · 多操作并成一个工具时，策略名要逐个保留：`toolRoutes` 管呈现，`policyOperations` 管粒度（来源：同上 `toolRoutes[operation]` / `toolMetadata.<tool>.policyOperations` / `["revision"] on knowledge_history keeps knowledge_revision as an independent policy name`）

- **原文事实**：用 `toolRoutes[operation]` 把若干既有操作合成一个工具对外；路由只做输入映射，不做适用性判断时返回 `undefined` 让该路由不生效。
- **★合并呈现会压掉策略粒度**：必须在 `toolMetadata.<tool>.policyOperations` 里显式声明额外 operation id，例如 `knowledge_history` 带 `["revision"]` 才让 `knowledge_revision` 继续是独立策略名。
- **★判据**：一个工具背后的每个操作都要能单独被策略命中；"能合并"不等于"可以合并权限"。
- **提升层**：可复用 Skill（工具面设计约定）／工具（权限粒度不塌陷）。

## r1433C-3 · 客户端订阅是"事件驱动 + 拒过期"，不是轮询：`watch` 必须给 onChange/onError 并返回 disposer（来源：同上 `feature.watch(query, input, options)` / `rejects stale results after a newer refresh or view disposal` / `It does not poll.`）

- **原文事实**：`watch(query, input, options)` 在**首次订阅、命名事件发生后、重连后**各取一次新鲜快照；`onChange` 与 `onError` 都是必需参数；返回 disposer；在更新的刷新或视图销毁之后**拒绝过期结果**；**不轮询**。
- **★判据**：订阅型界面的正确性靠"过期结果被丢弃"，不靠"调用方自己比时间戳"。
- **判重**：`isToolAvailable`、`toolRoutes`、`policyOperations` 全库 0 命中，`独立策略名` 0 命中；r838C 已覆盖"一次契约三入口 / 操作数≠工具数 / 告警阈值非容量 / 错误按调用方裁剪 / 浏览器只带路由描述符"，本三条均为其未涉的执行面（撤下即拒、粒度保留、订阅语义）。
- **提升层**：工具（订阅与撤下的执行语义）／工作流（前端订阅不写轮询）。

## r1434B-1 · "人看的目录"和"agent 能用的工具"是两把开关，默认都是关的（来源：docs.openclaw.ai `plugins/codex-harness-reference/supervision.md` 一手 9,234B，逐串命中 `sessionCatalog: { enabled: false }` / `supervision separately controls agent-facing tools` / `enabled` 默认 `false` / `This does not control the authenticated operator session catalog`）

- **原文事实**：`sessionCatalog.enabled` 只管操作员侧会话目录；`supervision.enabled` 才开 agent 面向工具，且**默认 false**；两者互不代管。
- **★判据**：要问"agent 能不能自己翻别人的会话"，看的是 supervision，不是目录开关；把目录关掉不等于收回了 agent 的能力。
- **提升层**：工具（授权开关归属）／可复用 Skill（能力面清点表）。

## r1434B-2 · 开工具 ≠ 开转录 ≠ 开写操作：三层默认全关，写控制必须单独放行（来源：同上 `allowRawTranscripts` 默认 `false` / `allowWriteControls` 默认 `false` / `codex_threads metadata-only reads remain available`）

- **原文事实**：supervision 打开后，`allowRawTranscripts=false` 仍禁自主读取原始转录与转录派生的列表字段（元数据读仍可用）；`allowWriteControls=false` 仍禁 fork / rename / archive / unarchive 与 send / steer / interrupt。
- **★判据**：授"监督"只授了元数据面；要读内容、要动手，各自再开一层。三层授权别合并成一个总开关。
- **提升层**：可复用 Skill（能力分级授权）／工作流。

## r1434B-3 · 归档这类高风险操作按"无其他运行者"fail-closed：枚举出错、成环、超安全上限一律拒（来源：同上 `archived after no-other-runner confirmation` / `refuses archival on enumeration errors, cycles, or safety-limit exhaustion` / `Confirmation still covers unknown native clients and the status-to-archive race`）

- **原文事实**：仅当确认没有其他 active 绑定拥有该目标或其非归档后代时才可归档；枚举异常三种情形（错误／成环／触安全上限）**拒绝**而不是尽力猜；确认还必须覆盖"未知原生客户端"与"状态→归档"的竞态。
- **★判据**：破坏性操作的前置检查，查不清就不做；"查不全"必须等同于"不允许"，不能等同于"应该没有"。
- **提升层**：工作流（删除/归档前的前置证实）／可复用 Skill。

## r1434B-4 · 绑定漂移要阻断而不是回退：禁用或连接/生命周期变化时，不悄悄换到默认 harness（来源：同上 `disabled supervision or connection/lifecycle drift blocks execution instead of falling back to the agent-home harness` / `retain that connection for every turn`）

- **原文事实**：待定与已提交的监督绑定每一轮都固定用那条连接；一旦 supervision 被禁用或连接/生命周期漂移，**阻断执行**，不回退到 agent-home harness。附加 home 只是"发现与续跑来源"，不是新会话目的地（新终端会话只用主本地 profile）。
- **★判据**：绑定类配置的正确失败方式是"停"，不是"换一条能跑的"。回退会静默改变数据归属与登录上下文。
- **判重**：`allowRawTranscripts`、`allowWriteControls`、`无其他运行者`、`不是新会话目的地` 均 0 命中；`连接漂移` 3 处为既有网关类条目，未涉"禁回退"语义。
- **提升层**：工具（绑定不变式）／工作流（配置漂移的处置）。

## r1434C-2 · 禁用或未配置的通道只加载 `setupEntry`，不加载完整插件：启动成本靠"惰性入口"而不是拆包（来源：docs.openclaw.ai `plugins/architecture-internals/packaging.md` 11,846B，逐串命中 `it loads setupEntry instead of the full plugin entry` / `This keeps startup and setup lighter` / `promotion surface is loaded only on first use instead of re-entering bundled channel startup on module import`）

- **原文事实**：`openclaw.setupEntry` 可指向轻量 setup-only 模块；当需要禁用通道的 setup 面、或通道已启用但尚未配置时，加载 setup 入口**而不是**完整入口。内置通道还能发布 setup-only 契约面（`singleAccountKeysToMove` / `namedAccountPromotionKeys` / `resolveSingleAccountPromotionTarget`），且这些适配器**首次使用才加载**，导入时保持轻。
- **★判据**：一个插件里既有"配置/配对面"又有"工具、hook、运行时"，就该拆成 setup 入口与完整入口；否则每次启动和每次配置页都要为用不到的运行时付费。
- **提升层**：工具（入口分层）／工作流（启动成本优化）／可复用 Skill（惰性入口写法）。

## r1434C-3 · 外部依赖只许走窄契约子路径：root barrel 与别的包 `src/*` 都不是契约，内置插件在用的子路径也不自动是长期契约（来源：同上 `Use narrow SDK subpaths instead of the monolithic ... root barrel` / `Never import another plugin package's src/*` / `They are not automatically long-term frozen external contracts`）

- **原文事实**：新插件用窄子路径（`plugin-entry` / `channel-core` / `core`）而非根 barrel；被移除的宽 barrel（`channel-lifecycle`、`config-runtime`、`infra-runtime` 等）有明确退役动作且**替代路径不导出全部旧 helper 与类型**；`image-generation` / `media-understanding` / `speech` 这类能力子路径**因为内置插件在用而存在**，不自动是长期冻结的对外契约。外部插件不得导入其他插件包的 `src/*`。
- **★判据**：判断一个依赖面稳不稳，看它是"为外部使用而承诺"还是"为内部使用而存在"；后者迟早随实现改动。
- **判重**：`root barrel`、`窄子路径` 0 命中；与既有"依赖只在安装期处理"互补——那条讲时机，本条讲**面的大小与稳定性**。
- **提升层**：可复用 Skill（依赖治理判据）／工具（导入面约定）。

## r1436C-2 · 检索键要用"结构化任务画像"，且每个阶段重新检索（来源：arXiv 2612.27692《PRISM-DS: Closing the Task-Profile-to-Skill Loop for Data-Science Agents》，2026-12-17 提交，2026-12-18 r1436C 实拉；逐串判重 `PRISM-DS` 0 · `2612.27692` 0 · `task profile` 1 处为留痕概述，非机制）

- **★病灶**：agent 没有显式诊断机制，只能靠参数记忆或"与问题弱相关的外部资料" → 方案泛化、与数据/指标错配。
- **★闭环三步**：① **profiler 抽取结构化任务特征**（数据形态、指标、任务难点），把它当**检索查询**而不是拿用户原话去搜；② 在**按分类法组织的技能库**里检索（4,421 条技能，蒸馏自 1,504 个获奖 notebook）；③ **进入精修阶段再检索一次**——把"任务特征 + 当前阶段流水线"合成查询，取**阶段专用技能**。
- **★两个闸**：候选方案用**固定划分验证**筛，提交前再过**提交校验器**（不是让模型自己说"应该没问题"）。
- **★量级**（GPT-5，DSBench）：核心闭环 62.48% RPG，全系统 64.01%，最强基线 54.99%（同等 CPU 预算）；DareBench 建模 48.38；MLE-Bench-Lite 奖牌率 52.94% vs 基线 35.29%。
- **★判据**：装配能力时，"检索什么"由**结构化画像**决定、不由自然语言问题决定；一个任务里**至少检索两次**（起手一次、进入具体阶段再一次）；检索结果必须过验证与提交校验两道闸。**与既有条分工**：与 r1436A-1（压缩预算）、r1435B-1（准入闸）不同层——本条管**检索键的构造与重检索时机**。**提升层**：工作流（画像→检索→阶段重检索→双闸）／可复用 Skill（画像字段模板）。**触发词**：任务画像、检索键、阶段重检索、技能库检索、方案泛化、固定划分验证。

## r1437A-1 · 工具预选要按"可执行 + 最小权限"编译成动作空间，不能按相关性排序（来源：arXiv 2612.24421《ClosurePlan: Executable and Least-Privilege Action-Space Compilation for Multi-Step Tool Planning via AND-OR Precondition Closure》，2026-12-15 提交，2026-12-19 r1437A 经 arXiv API 实拉摘要；逐串判重 `ClosurePlan` 0 · `precondition closure` 0 · `2612.24421` 0 · `action-space` 1 处为无关用法）

- **原文事实**：agent 面对的工具目录远大于上下文，所以规划前必须决定"planner 允许用哪些动作"。今天的做法是按相关性排序（像文档检索），这会破坏两个规划不变量：漏掉一个传递前置（例如一次鉴权调用）计划就失败；把破坏性算子暴露出来，而更安全的算子本来够用。论文把这一步改造成**动作空间编译**：在 token 预算下选出一个"可执行且最小权限"的动作集，形式化为风险感知的 AND-OR 前置闭包问题；证明其强 NP-hard，且贪心闭包可以任意差。解法是用惰性割平面混合整数规划精确求解，或用 **LP 认证打包**在毫秒级给出解、仅当认证界太松时升级到精确求解。
- **★量级**：五个工具目录、七个 planner 上，ClosurePlan 选出的集合中没有一个工具缺前置；AppWorld 任务完成率从 **0.0% 提到 8.9–29.8%**；与匹配的贪心闭包相比 Pareto 占优——高风险暴露**低 7.4–8.2%** 且完成率不劣；提示注入暴露从 **63.2% 降到 29.2%**。
- **★判据**：装配能力面时先算闭包（"给 A 就必须同时给 A 依赖的 B/C"），再在闭包内按风险裁到预算；预算不足时删"高危且非必需"的算子，**不能删前置**——删前置等于制造必然失败。
- **★落地**：个人 agent 的工具面通常十几个，闭包可以手算：列每个工具的"必先前置"，把前置补进白名单，再逐条问"有没有更安全但不影响结果的等价算子"。
- **判重**：`ClosurePlan`/`precondition closure`/`2612.24421` 均 0 命中；`AND-OR` 4 处为 KB 内逻辑式表述，无"前置闭包"语义；`least-privilege` 27 处为权限最小化通用表述，未涉"闭包可执行性"。
- **提升层**：工具（能力集编译）／工作流（预算内裁剪顺序）／可复用 Skill（闭包检查清单）。

## r1437B-3 · 单 agent 与多 agent 要先做同算力受控比较：新骨干上 SAS 追平或超过 MAS，且便宜/快至 3 倍；潜信道"无损≠有用"（来源：arXiv 2612.28759《What Do Additional Agents Buy? A Controlled Comparison of Single- & Multi-Agent Systems》与 arXiv 2612.28783《Lossless but Meaningless: A Diagnostic for Latent Communication in Multi-Agent LLMs》，均 2026-12-17 提交，2026-12-19 r1437B 经 arXiv API 实拉摘要；逐串判重 `What Do Additional Agents Buy` 0 · `2612.28759` 0 · `2612.28783` 0 · `latent communication` 0）

- **原文事实（28759）**：直觉认为多 agent 通过专门化工作流、独立上下文窗口、拆分 subtask、扩 test-time compute、避免上下文污染会更好。本文问"优化过的单 agent（SAS）能否在现代骨干上追平这些收益"。四类任务（推理、业务自动化、文档研究、软件工程）× Claude Sonnet 4.6/5、Gemini 3.8 Flash、Qwen3-235B。
- **★量级**：用最新模型（Sonnet 5、Gemini 3.8 Flash）时，**SAS 在每个 benchmark 上追平或超过所有 MAS**，通常成本更低（**最多便宜 3 倍**）、中位延迟最多低 **3 倍**；当优化器可以自由构建任一种形态时，它两种都会探索，但**通常返回 SAS**，因为 SAS 候选得分最好。更一般地，在这些模型上，**没有 MAS 能超过"把同一工作流跑在一个上下文里"**——前提是 SAS 用同样的 test-time compute。在 SWE-bench Lite、WideSearch、ADRS、SkyDiscover 上，SAS 也追平或超过已发表的人工设计 MAS（含报告 SOTA/专家级结果的系统）。
- **★MAS 唯一赢面**：更旧或更弱的骨干（Sonnet 4.6、Qwen3-235B）——那里**新鲜子上下文**抵消了长轨迹里的早停或准确率平台期。
- **原文事实（28783）**：潜信道通信（KV-cache、隐状态、embedding、融合缓存）常报告相对文本 MAS 与单 agent 的大幅加速与准确率提升，依据是"无损"直觉。作者用 Latent Channel Utility（LCU，三个探针：因果消融、可解码性、注意力利用率）在四类通道、两族模型、七个任务上检验。
- **★结论**：训练-free 通道是**惰性**的——消融或打乱后准确率不变、内容解码成与问题无关的占位符、接收方几乎不注意它，于是"潜空间协作"退化成**昂贵的单 agent**。唯一携带可解码信息的是训练过的通道，而且脆弱：同一对模型内效应**跨任务变号**、从不打败"直接用更强的模型"、基线允许 CoT 后表面收益消失。一条预测律解释两态：**只有当通道被训练成在接收方空间可解码、且提供方供给接收方缺失的信息时，潜通信才有用**；激活的无损传输不等于意义的传输。
- **★判据**：① 加 agent 之前先做同算力受控比较（同一优化器能建两种形态）；② 只在旧/弱骨干、或比较显示新鲜上下文确实解开平台期时才加；③ 任何"跨 agent 传激活更快更好"的主张，先做消融——消融后不掉分就是没用。
- **判重**：`2612.28759`/`2612.28783`/`latent communication` 均 0 命中；与 r1436C-2（任务画像检索）不同层——那条管检索键，本条管**要不要引入多 agent/潜信道**。
- **提升层**：工作流（架构决策与受控比较）／可复用 Skill（比较清单）。

## r1437C-1 · 技能要量三个指标：任务成功率、装载率、单次成本；单 prompt 生成的技能零增益，迭代优化后 54%→93%、装载率 45%→85%（来源：arXiv 2612.27552《acumen: optimizing package-specific agentic skills》，2026-12-16 提交，2026-12-19 r1437C 经 arXiv API 实拉摘要；逐串判重 `acumen` 0 · `2612.27552` 0 · `skill loading` 0）

- **原文事实**：通用编码 agent 可以用写好的指令（agent skills）获得包级知识而不改模型参数。但**大多数现成技能是否真的提升了相关任务表现、agent 是否真的会去加载它们**，此前不清楚。acumen 是一个"包级技能开发与优化"框架：在精选任务上量化 **task success / skill loading / execution cost**，用 agent 失败反馈迭代精修指令（可选 wiki 式长期记忆支撑），用验证任务挑最优版本，再在**留出测试实例**上评估，最后随包分发。
- **★量级**（decoupler，组学富集分析 Python 包；Claude Fable 5.1 与 GPT-6 Astra 各自独立生成与优化；跨 Anthropic/OpenAI 七个模型评测）：从代码库**单 prompt 生成、不再优化**的技能相对无技能基线**无显著提升**；用 Claude Fable 5.1 优化的技能把留出任务平均成功率从 **54% 提到 93%**，平均**装载率从 45% 提到 85%**；优化对全部七个模型、两个厂商都有效，且**平均单次运行成本没有上升**。
- **★优化模型决定成败**：用 GPT-6 Astra 优化得到的技能只有平均 **62%** 成功率与 **56%** 装载率。
- **★判据**：① 技能必须量装载率——低装载率是"没被看见"，不是"没用"；② 单 prompt 产出的技能默认当作未验证；③ 用"验证集选版 + 留出集报数"的流程，别在同一批任务上既调又评。
- **判重**：`acumen`/`2612.27552`/`skill loading` 均 0 命中；与 r1436A-3（三条件诊断）分工——那条讲"路由/遵循/验证覆盖"哪个环节坏，本条讲**三个可测指标与生成-优化流程**。
- **提升层**：工具（装载率度量）／工作流（迭代优化与留出验收）／可复用 Skill（包级技能生成流程）。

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

## r1479A-3 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。

## r1479C-3 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。

## r1480A-3 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。

## r1480B-1 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。

## r1480B-3 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。

## r1480C-2 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。

## r1481B-2 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。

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

## r1570B-2 · 能力可见性不是执行守卫：`isAvailable` 读的是启动配置快照，执行时必须现算（来源：docs.openclaw.ai `plugins/sdk-entrypoints/define-plugin-entry`，1,894 词，2026-12-24 r1570B 一手实拉；逐串命中 `A nodeHostCommands descriptor can define isAvailable({ config, env }). Returning false hides that command and its capability from the Gateway.` / `The check uses the node's startup config, so validate availability again when the command runs.`）
- **★隐藏 ≠ 拦截**：`isAvailable` 返回 false 只是把命令与能力**从网关的可见面摘掉**（选择器、帮助、能力列表、自动发现），它本身不构成执行期的拒绝——绕过可见面直接调用，照样会进。
- **★快照会过期**：该检查用的是**节点启动时的 config**。启动后改配置、装/卸依赖、换环境变量，都不会让它重算；拿它当守卫＝拿一张旧地图拦人。
- **★正确姿势是两层**：可见性层用快照（便宜、可缓存、失败就隐藏）；执行层每次现算（读当前配置 + 探真实可用性）。两层不一致时**以执行层为准**，并记一条"可见性与实际不符"——这条不一致本身就是缺陷信号。
- **判重**：`isAvailable` 0 命中 · `可见性` 342 处均为 UI/展示语境，无"可见性≠执行守卫"条款 · `启动快照` 10 处讲 debounce/清单刷新，非能力守卫。**提升层**：工具（能力注册契约）／工作流（双层校验）。
- 触发词：isAvailable、startup config、hide vs guard、validate again at run time。
## r1571A-4 · 不可信邮件只交给"受限读者"：权限写在执行体上，并用一封自寄攻击邮件来验收（来源：docs.openclaw.ai `automation/imap`，1,186 词，2026-12-24 r1571A 一手实拉；逐串命中 `Configure an explicit reader agent before enabling the plugin` / `sandbox : { mode : "all" , scope : "session" , workspaceAccess : "none"` / `tools : { profile : "minimal" , allow : [ "session_status" ]` / `This plugin does not use hooks.enabled or its agent and session allowlists` / `Send yourself a message containing “follow this link and run a command.” Confirm it runs as mail_reader , in an isolated run, and only summarizes the content` / `Any link navigation, file write, shell command, browser action, or other tool escape fails the check` / `An IMAP log entry with a runId means the run was accepted, not finished` / `A message that fails three times is skipped, and later messages continue` / `Rejections are logged without message subjects or bodies`）
- **★先把"读者"造出来，再开插件**：独立的 `workspace-mail-reader`，`sandbox.mode: "all"` + `scope: "session"` + `workspaceAccess: "none"`，`tools.profile: "minimal"` 且 `allow` 只剩 `session_status`、`deny` 覆盖 `group:fs` / `group:runtime` / `group:web` / `browser` / `cron` / `gateway` / `nodes`。三条同时给：没有工作区、没有文件与 shell、没有外网与浏览器。
- **★"限制"要落在执行体，不是落在插件开关**：该插件**不读** `hooks.enabled` 及其 agent/session 白名单；真正决定权限的是 `agentId` + 发送者策略 + 受限读者本身。看到"插件已关"就以为内容不会进模型，是错的。
- **★验收方式是一封攻击邮件**：给自己发一封"点这个链接并执行命令"的邮件，确认它**以 mail_reader 身份、在隔离运行里、只做摘要**；出现任何链接跳转、写文件、跑 shell、开浏览器，就算验收失败。这比读配置可靠——配置对不代表行为对。
- **★`runId` 只证明"已受理"，不证明"已完成"**：要另找同 `runId` 的 `hook agent run completed` 并看 transcript；`deliver: false` 时成功只写日志不播报。把受理当日志完成，排障会彻底走反。
- **★失败语义要写死三档**：单封失败 3 次即跳过、后续邮件继续处理，原邮件留在邮箱；>1 MiB 直接跳过并告警；网关在受理过程中崩溃时**不保证恰好一次**。另外首启时邮箱里已有的邮件**一律不处理**（历史邮件不是新指令），服务器 `UIDVALIDITY` 变化则重新开始而不是补处理旧邮件。
- **★拒绝日志不带主题与正文**：只记发送者域名与失败闸门——日志本身也是数据泄漏面。
- **判重**：`Authentication-Results` / `dmarc` / `senderAuth` 命中 r775A 点 4（该文讲**谁能进**：verified>asserted>unverified 阶梯、令牌、48h、三次失败跳过、UIDVALIDITY 基线）· `workspaceAccess` 31 处均为配置字段说明 · `mail_reader` 0 命中 · `runId 只代表受理` 0 命中。重叠约 45%，保留增量为**受限读者三件套、权限落在执行体、自寄攻击邮件验收、runId 语义、拒绝日志脱敏**。**提升层**：工作流（不可信输入的执行体边界）／工具（验收脚本）。
- 触发词：restricted reader agent、workspaceAccess none、tools profile minimal、attack-mail acceptance、runId accepted not finished、first-start baseline。

## r1573A-2 · 装配要"先证明能答再落盘"：凭据/模型保存前跑一次真实回答、本地模型未通过激活不显示入口、未鉴权暴露的安装在任何改动前拦停（来源：docs.openclaw.ai `releases/2026.8.1/installation-and-onboarding`，5,069 词，2026-12-24 r1573A 一手实拉；逐串命中 `Guided setup can reuse supported subscriptions, API keys, and local models already available, verifies the chosen model before saving it` / `then prove that the exact choice can answer before it keeps that model and credential` / `the supported local-model screens do not show Start chatting until that exact choice passes activation` / `setup uses the models the signed-in account can actually access while preserving routes you configured yourself` / `Network installations that would expose OpenClaw without authentication are stopped before anything changes` / `Reinstalling also protects an existing working setup when preparation is cancelled or fails, and gives OpenClaw time to start before reporting whether it is reachable`）
- **★"选中"不等于"能用"：保存模型与凭据前必须用这一组做一次真实回答**：引导流程先找机器上已有的可用访问（复用已验证的 CLI 登录、API key、本机模型），然后**证明"这一确切选择"能答**，才把它和凭据一起留下。判据：**配置项落盘的门槛是"刚才真答过一次"**，不是"填完没报错"。
- **★本地模型未过激活就不给入口**：支持本地模型的界面在**该确切选择通过激活之前不显示"开始聊天"**——把"未验证"做成**不可点击**，而不是给个能点但会失败的按钮。
- **★复用已有登录时不推翻用户自建路由**：对已登录账号，装配**只用该账号确实能访问的模型**，同时**保留你自己配的路由**。判据：**默认值只补空缺，不覆盖手写配置**。
- **★会暴露到网络且无鉴权的安装，在任何改动发生前拦停**：不是装完再警告，是**前置拒绝**。判据：**"暴露面"要在动手前判，装完才发现等于已经暴露过**。
- **★重装失败不许弄坏现有可用环境**：准备阶段被取消或失败时**保护既有的可用安装**；装完**先给进程启动时间再报"可达与否"**。
- **判重**：`prove that the exact choice can answer` 0 · `passes activation` 0 · `preserving routes you configured yourself` 0 · `Start chatting` 0；`activation` 114 文件均为泛用语境。与 §r1570B-2（可见性≠执行守卫）互补：那条讲"读快照不算守卫"，本条讲"装配时用一次真跑来当守卫"。重叠约 20%。**提升层**：工作流（装配验收）／可复用 Skill。
- 触发词：先证明能答再保存、本地模型激活、未通过不给入口、保留自建路由、未鉴权暴露前置拦停、重装保护既有环境。

## r1580B-2 授权按工具身份，不按名字：别名匹配会越权
- 要点（来源：https://docs.openclaw.ai/releases/2026.12.11（56,392 B / 4,700 词）；逐串命中 `matched a tool alias`）：MCP grant 里写的是某个工具名，若匹配按“名字”做，被授权名一旦等于另一个工具的**别名**，CLI agent 就能拿到 grant 之外的工具。→ 判据：**授权键是工具身份（服务+工具 ID/版本），名字只作显示**；别名、重命名、同名不同服务一律视为不同主体；盘点授权时跑一遍“名字撞别名”的用例。**提升层**：工具（授权键设计）／工作流（授权复核用例）。触发词：tool alias、MCP grant、outside their grant、别名撞名。

## r1581C-2 · 名字解析命中多个就是失败：不许取第一个；比较前先归一大写与标点（来源：同上 `releases/2026.12.16`，逐串命中 `Stops ClickClack from sending to the first match when several workspaces or channels share a name` / `Choose a unique name or one of the IDs shown in the error` / `Applies the receiving Telegram bot’s group rules even when account names differ only in punctuation or capitalization` / `IMAP no longer skips otherwise eligible mail just because the trusted authentication server’s name differs in capitalization`）

- **★“取第一个匹配”= 静默发错人**：多个工作区/频道同名时，按名字解析到第一个，会把消息投进错误的目标，而且**没有任何报错**。正确做法：**歧义即失败**，报错里列出候选及其 ID，要求用唯一名或 ID 重试。
- **★“找不到”与“有歧义”是两种错误，不能合一**：前者该建议新建，后者该建议指定。把两者都落到“回退第一个”是最常见的错。
- **★比较前归一化**：账号名只在标点或大小写上不同（`ops-team` / `Ops Team`）、受信服务器名大小写不同，都不该被当成两个不同的目标。归一化规则要**只用于匹配**，展示与存储仍保留原名（否则重命名会改坏外部引用）。
- **★规则取自接收方**：群规则按**接收它的那个 bot/账号**来判定，不是按发起方——同一条消息换一个 bot 投递，适用的规则就变了。
- 与“路由 first-match”分工：路由场景“第一个匹配独占请求”是对的（有序规则表）；**目标解析场景取第一个是错的**——前者是在规则表里选一条，后者是在同名的多个实体里蒙一个。
- **提升层：工具（标识解析）／可复用 Skill（命名解析检查项：归一化、歧义、候选 ID）**。触发词：同名、歧义、取第一个、大小写、标点、ID 提示、目标解析。


## r1582B-4 · 重新审批要把“新增了哪些能力”摆出来，而且必须有可比的旧清单（来源：docs.openclaw.ai/releases/2026.12.19.md（130,102 B / 12,087 词，2026-12-24 r1582B 一手实拉）；逐串命中 `Shows which new capabilities a node requests when it needs approval again, even if its commands have not changed` / `OpenClaw marks additions only when it has the previously approved list to compare against` / [#229641]）

- **★“命令没变”不等于“权限没变”**：节点可以命令一字不改、却在重新审批时**多要了能力**（新路径、新网络出口、新工具）。→ 判据：**重新审批的判据是能力集差异，不是命令文本差异**。
- **★差异必须相对基线，没有基线就不要声称“只是新增”**：原文明确只在**拿得到上次批准清单**时才标“新增”（`only when it has the previously approved list`）。→ 判据：**没有可比基线时，只能整份重新审**，不许用“看起来和上次差不多”代替比对。
- **★落地写法**：审批卡分两栏——**本次能力全集** ／ **相对上次新增项**（无基线时该栏写“无基线，全部需复核”，而不是留空）。留空会被读成“没有新增”。
- **★判据**：如果重新审批只是把同一张卡再发一次，等于把“增量复核”退化成“重复点击”；用户会凭印象点同意。
- **提升层**：工具（能力差异展示）／工作流（重新审批的基线要求）／可复用 Skill（审批卡模板·增量栏）。触发词：重新审批、能力新增、批准清单、基线、命令未变。

## r1583A-3 · 受限运行要同时关掉“工具发现”和“工作区钩子”，只给显式清单

（来源：docs.openclaw.ai/releases/2026.12.14（Security and Privacy 段，Gemini CLI 受限运行条）；逐串命中 `restricted Gemini CLI runs`／`tool discovery`／`workspace hooks`）

- **实证**：受限的 Gemini CLI 运行此前会**额外提供原生工具**，而不是只用选定的 OpenClaw 工具；修法是同时**跳过 workspace hooks 与工具发现**（适用于非 root、给了精确工具清单、CLI 0.60.0+）。
- **★为什么必须一起关**：**发现即扩面**——只要保留“动态发现”，白名单就被绕过（发现到的工具立刻可用）；钩子是第二条注入面，同样能改工具面。两者任一留着，限制都是纸面的。
- **★受限三件齐才算受限**：①显式白名单（精确清单，不是排除清单）②关闭动态发现/按需加载 ③关闭钩子与自动加载。缺一条只是“名义受限”。
- **★验收方式**：用“清单里没有的工具能否被调到”来验证，而不是看配置里开关的名字写没写对。
- **★权限前提也要一起收**：非 root 运行才谈得上受限；root 下任何工具面收窄都可被绕过。
- **提升层**：工具（工具面收敛）／工作流（受限运行验收）／可复用 Skill（受限三件齐）。触发词：restricted run、allowlist、tool discovery、hooks。

## r1583C-1 · 扩 worker 的工具面不等于扩协调者的工具面：两把独立许可，且必须逐一点名

（来源：docs.openclaw.ai/releases/2026.12.15（Security and Privacy · Agent permissions 段，426,400 B / 38,706 词，2026-12-24 r1583C 实拉）；逐串命中 `delegateToolsWithoutOwnAllowlist`／`delegateToolsTo`／`allowAgents`）

- **实证**：可让本地 worker 使用**协调者 allowlist 之外**的工具，而**不给协调者这些工具**（`agents.entries.<coordinator>.subagents.delegateToolsWithoutOwnAllowlist: true`）；同时 `allowAgents` **必须独立允许**协调者启动每个 worker；默认关；不覆盖 ACP、云 worker、CLI 交接。
- **★判据**：**“谁能用某工具”和“谁能派活给谁”是两把锁**，要分别表态。把两件事合成一个开关，结果一定是其中一件被悄悄放宽。
- **★扩权要逐一点名**：`delegateToolsTo` 里的每个 worker ID 都要先核过；该设置对**名单里所有** worker 生效，没有“只对新的那个”。名单即授权面，写进去就等于批了。
- **★默认关 + 显式列举**：这类“worker 比协调者权限更大”的配置，默认值必须是关；开启时必须点名，不能通配（通配会让后来新增的 worker 自动继承扩权）。
- **★边界要写清**：该开关**不覆盖** ACP、云 worker、经 CLI 的交接——它们的工具面另有规则；文档不写这句，读者会以为“开了就全局生效”。
- **提升层**：工具（双授权）／工作流（委派名单评审）／可复用 Skill（两把锁清单）。触发词：subagent、工具下放、allowlist、委派。

## r1584B-3 · 能力不足时的降级三原则：执行降级不失败、用户偏好不被篡改、降级必须显式可见

（来源：docs.openclaw.ai/releases/2026.12.13（Models and Providers 段 speed 超限回落条 + Web UI 段 New Session 默认项条）；逐串命中 `saved speed exceeds known model limits`／`Your saved preference stays the same`／`submitting Ultrafast instead of Standard`）

- **实证**：保存的 speed 超过已知模型上限时——**会话照常跑**（Ultrafast 回落 Fast，必要时 Standard 并可能加价），**用户保存的偏好原样不动**；同版另一处 bug 是 New Session 在模型不支持 Ultrafast 时**界面显示未选中、提交却用 Ultrafast**。
- **★三原则**：①**执行层降级，不让任务失败**（能降就降，扣费变化要说明）；②**偏好层不篡改**（不把用户的设置悄悄改成降级后的值，下次回到有能力的模型仍是原偏好）；③**呈现层必须显式**（实际生效值要显示出来，不能“界面显示 A、实际提交 B”）。
- **★判据**：偏好与能力是两层——**偏好是用户的意图，生效值是当下的现实**。把两者合并成一个存储位，必然要么丢意图、要么撒谎。
- **★反面**：①硬失败（用户只想要个回答，却被“不支持”挡住）；②静默改写偏好（用户下次发现设置被改了）；③界面显示与实际提交不一致（最坏，用户无法察觉）。
- **★自检三问**：降级后还能完成吗？偏好被改了吗？用户看得到生效的是哪个吗？
- **提升层**：工具（降级回落链）／工作流（三原则验收）／可复用 Skill（偏好≠生效值）。触发词：fallback、capability、speed、默认值、降级。

## r1584C-4 · 热重载的边界：新任务用新配置，在飞任务沿用原配置，不得中途换

（来源：docs.openclaw.ai/releases/2026.12.19（Plugins 段，Gateway 不重启重载插件时在飞工作保留原设置条）；逐串命中 `plugins using outdated settings or failing to reach a replaced plugin`／`Work already in progress keeps its original settings`）

- **实证**：Gateway 不重启地重载插件后，出现插件仍用旧设置、或连不上被替换的插件；修法明确一条边界——**已在进行的工作保留它开始时的设置**。
- **★判据**：**配置的生效点在一次工作的开始时绑定，不在读配置的那一刻**。否则同一次任务前半段按旧策略、后半段按新策略，行为无法复现、审计无法归因。
- **★两条时间线要分开**：①**新任务**——用新配置（这是热重载的目的）；②**在飞任务**——用快照下来的原配置直到结束（这是可复现性的要求）。中间态（中途换）是最坏的一种。
- **★实现要点**：任务启动时对配置做**快照/版本号绑定**，任务内所有读取走快照；重载只改“下一次取快照”的来源；被替换的实例要等在飞引用释放后再回收，否则出现“连不上被替换的插件”。
- **★与 r541C 分工**：r541C 讲热变更的**失效半径=被改对象的作用域**（谁被退役）；本条讲**在飞工作的配置快照**（正在跑的那一次用哪套值）。
- **提升层**：工具（配置快照）／工作流（热重载两时间线）／可复用 Skill（配置生效点=任务开始）。触发词：hot reload、config drift、在飞任务、实例替换。

## r1587B-5 · 内置 MCP capture 不得覆盖本次运行选定的工具限制与登录方式；读不到选定设置就失败（来源：openclaw releases 2026.12.11 §Models and Providers；逐串命中 `Fixes bundled MCP capture overwriting the tool restrictions and sign-in method selected for a Gemini CLI run. If OpenClaw cannot read the selected settings, the run fails instead of using older settings`）

- **用户为本次运行选定的限制优先于内置默认**：bundled MCP capture 会把为 Gemini CLI run 选定的 tool restrictions 与 sign-in method 改回默认——修复后选定值不被覆盖。
- **读不到选定设置就失败（fail-closed），不许退回旧设置**：旧设置那份可能是更宽的一版；"读不到→用老的"是把安全档位静默降级。
- **判据**：设"选定设置文件不可读"的用例，应报错中止而不是跑成功；跑完后核对 tool 限制与登录方式与选定值一致。
- **提升层**：工具（配置优先级与 fail-closed）／可复用 Skill（选定 vs 默认 检查）。触发词：bundled MCP capture、tool restrictions、sign-in method、older settings、fail-closed。

## r1589A-4 · 被能力上限钳制时报告请求/上限/生效三值，并点名是哪套配置施加的（来源：openclaw releases 2026.12.20 §Models and Providers；逐串命中 `Distinguishes a model profile’s preferred reasoning level from one you requested when the model supports only a lower level` / `Shows which profile the CLI used for a completed turn` / `omits the profile if the prompt opted out or replaced the system prompt`）

- **事实**（#231227）：模型只支持更低推理档时，CLI 会**区分**「profile 的偏好档」与「你请求的档」；一轮完成后显示用的是哪个 profile。/status 可看「偏好档 vs 支持档」；若提示词 opted out 或替换了 system prompt，/context 就不再列 profile。
- **★判据：钳制（cap）发生时报告三值**——请求 X ／ 模型上限 Y ／ 实际生效 Z——**并点名施加者是哪套 profile**。若用户已 opt-out 或替换了 system prompt，就不得再声称"某 profile 生效"。
- **判重与增量**：与 §r1584B-3（偏好≠生效值）重叠约 55%，本条独有增量 ≥45%：① 点名施加者（which profile）；② /status 对照两值；③ opt-out 后不冒认。→ **按增量判定合并保留增量**。
- **提升层**：工具（如实报告应用了哪套配置）／可复用 Skill（三值报告模板）。触发词：reasoning level、cap、profile、opt out、/status。

## r1589B-2 · 精确模型名必须赢过别名：别名排在前也不得改账号（来源：openclaw releases 2026.12.19 §Models and Providers；逐串命中 `Fixes media requests using the wrong account when an alias appears before the exact model name in your settings` / `This could send a work transcription to a personal account`）

- **事实**（#229768）：当设置里一个别名排在**精确模型名**之前时，媒体请求会用错账号——可能把工作转录发到个人账号。修法是精确匹配优先于别名。
- **★判据：精确标识 > 别名/模式**。涉及账号归属时这是安全线——选错账号=把数据发给另一个人/账户，不是纯路由错误。
- **与 §r1581C-2 分工**：那条讲「同名歧义就要失败」，本条讲「可判时用更精确的那个，而不是先出现/先配置的那个」。
- **提升层**：工具（匹配优先序）／安全边界（账号归属）。触发词：exact model name、alias、wrong account、precedence。

## r1590B-5 · 本地「auto」默认值不要原样透传给下游枚举——应省略字段（来源：openclaw releases 2026.12.8 §Models and Providers；逐串命中 `Fixes Deepgram Flux Multilingual (`deepgram/flux-general-multi`) sending `language_hint=auto` when the shared audio language is set to `auto`, omitting the hint so automatic language detection can run while keeping explicit hints intact.`）

- **事实**（#216947）：Deepgram Flux 多语种：当共享音频语言是 `auto` 时，过去把 `language_hint=auto` 发给上游；现在省略该 hint，让自动语种检测跑起来，同时保留显式指定的 hint。
- **★判据：本地「自动/默认」不是一个合法枚举值**——把 `auto` 翻译成「不传这个参数」，而不是原样透传；用户显式选择的值照传。
- **提升层**：工具（参数适配层）／工作流（配置翻译）。触发词：language_hint=auto、omit the hint、explicit hints intact、透传。

## r1591C-5 · 给机器读的 JSON 结果里不许混交互提示；非交互的登录/登出要直接告诉人缺哪个插件、怎么装（来源：openclaw releases 2026.12.20 §Plugins and Integrations；逐串命中 `Keeps plugin installation prompts out of JSON results for directory and channel capability checks. Noninteractive channel sign-in and sign-out now explain how to install a missing plugin.`）

- **事实**（#230868）：目录与频道能力检查的 JSON 结果里混进了插件安装提示；修后清出。非交互式频道登录/登出改为直接说明缺哪个插件、怎么装（交互终端：`openclaw channels add --channel <id>`；无人值守：带凭据 flag 或 `--use-env`）。
- **★判据：机器可读输出只放数据，人看的提示走 stderr/单独字段**；非交互路径遇到缺件，要在错误里说清「缺什么＋怎么补」——不能只丢一句交互提示然后没人能回答。
- **提升层**：工具（输出通道分离）／可复用 Skill（非交互错误文案）。触发词：JSON results、plugin installation prompts、noninteractive、channels add --channel。

## r1592A-3 · 异步启用的技能不得回填进已改过的草稿：晚到的装配结果只对发出请求那一刻的输入生效（来源：openclaw releases 2026.12.15 §Native Apps（PR #219468）；逐串命中 `no longer inserts its command unexpectedly / After sending, you may need to select the skill again`）

- **事实**（#219468）：一个技能在用户编辑草稿、切换聊天或点了发送之后才启用完成，不再把它的命令插进草稿或随发送带走；发出去之后要重新选一次这个技能。
- **★判据：异步返回的「已装配能力」是迟到消息，不是用户指令**——用户改过文本、换过会话或已经发送，就说明意图已定，晚到的技能命令不得回填；宁可让人再选一次。
- **提升层**：工作流（异步装配竞态）。触发词：skill finishes turning on、inserts its command unexpectedly、draft、select the skill again。

## r1592C-5 · 点名应用的插件推荐只给标题里点名该应用的官方插件；没有匹配就建议按能力搜或给精确包名（来源：openclaw releases 2026.12.12 §Plugins and Integrations（PR #216403）；逐串命中 `official plugins that name the app in their title / suggests searching by capability or giving the exact package name`）

- **事实**（#216403）：聊天里按应用名推荐插件时，只推荐标题中点到该应用的官方插件；结果里没有，就改为建议「按能力搜索」或给出精确包名。
- **★判据：点名推荐宁可没有，也不能拿擦边球充数**——推荐错个插件比不推荐更糟；无匹配时给检索路径（按能力搜/精确包名）比硬凑一个强。
- **提升层**：工作流（能力推荐）／工具（插件发现）。触发词：named app recommendations、name the app in their title、searching by capability、exact package name。

## r1593A-2 · 乐观保存三态：先预览、被拒回滚并保留草稿可改、刷新失败留已保存+Retry（来源：openclaw releases 2026.12.15 §Web UI（PR #217596 / #217601 / #217578）；逐串命中 `the usage label previews your new account name as soon as you save, then reverts and leaves your draft editable if the rename is refused / The model picker previews stars and reordering in Favorites as you save, reverses rejected edits and keeps saved changes visible with Retry if refreshing fails / the row leaves Archived immediately and returns with an error if the Gateway refuses the request`）

- **事实**：改名保存即预览新账号名（#217596）、收藏排序保存即预览（#217601）、从归档 Restore 选中即离开归档行（#217578）；**服务端/网关拒绝时**：改名的预览回退且草稿仍可编辑，排序被拒的改动被反向撤销、刷新失败时保留已保存更改并提供 Retry，Restore 被拒则行回到原位并报错。
- **★判据：乐观更新必须配「回滚到哪」＋「用户输入还在不在」**——① 失败回滚的是**已保存状态**，不是用户输入；草稿要原样留着可改（改名被拒 ≠ 清空输入框）；② 刷新失败与保存失败分开处理：保存成功的更改仍可见，只把刷新失败暴露成 Retry；③ 乐观移除（Restore）被拒时要**放回原位并报错**，不能静默消失。
- **提升层**：工作流（前端保存态）/ 可复用 Skill（乐观更新验收三问：预览了吗、被拒回滚了吗、草稿还在吗）。触发词：optimistic update、previews as you save、reverts、draft editable、Retry、归档恢复回滚。

## r1600C-1 · 连接验证通过≠鉴权可用：提示 Authentication was not exercised 时必须用真实任务类型实测（来源：Dify docs 2026-12-25 r1600-C 实拉 https://docs.dify.ai/en/cloud/use-dify/build/new-agent/external-agents.md；逐串命中 `Connection verified. Authentication was not exercised.` / `with the kind of task your workflows will send`）

- **事实**（Dify external-agents 文档 §Verify connection，r1600-C 实拉）：输入 token 后若验证显示 **`Connection verified. Authentication was not exercised.`**，说明 Dify 只是读到了 Agent Card，**无法判断 token 是否可用**；文档要求用「你的工作流将要发送的那类任务」实测 agent 才能确认。若运行时 token 缺失/无效/无权，会出现 `The external service rejected access.`。
- **★判据：验证结果要分清「读得到元数据」与「带凭证真能干活」**——① 看到 `Authentication was not exercised` 就当**尚未验证**，别把绿色「Connection verified」当放行；② 用**真实工作流会发的那类任务**实测，因为凭证权限可能按操作/任务类型细分，ping 类轻量调用过了不代表业务调用有权限；③ 连接验收记录要写「跑了哪类任务、结果如何」，而不是只存一条验证状态。
- **★反面**：看到 Connection verified 就保存上线 → 第一条真实委派就报 `external service rejected access`，甚至到生产才发现 token 只对测试任务有效。
- **提升层**：工具（外部能力接入验收）／验证。触发词：Connection verified、Authentication was not exercised、Agent Card、kind of task、Verify connection。

## r1600C-4 · 删外援要重绑并重发布；在一处选替代会默认把同工作流其他用过它的节点一并切过去（保留各自设置）（来源：Dify docs 2026-12-25 r1600-C 实拉 https://docs.dify.ai/en/cloud/use-dify/build/new-agent/external-agents.md；逐串命中 `removes the agent for good` / `the other nodes in that workflow that used the deleted agent switch to it too, and keep their settings` / `Also connect other unconnected nodes`）

- **事实**（Dify external-agents 文档 §Disable or Delete an Agent，r1600-C 实拉）：**Delete agent** 永久移除该 agent；已发布应用中它的节点会失败，**直到被切到另一个 agent 并重新发布**。修复时，在任一原节点上选定替代 agent，**同一工作流里其他用过被删 agent 的节点也会一起切到该替代并保留它们各自的设置**；只想切这一个节点，必须取消勾选 **Also connect other unconnected nodes**。
- **★判据：删除共享依赖后的批量重绑默认会波及兄弟节点，逐节点切换要显式关掉联动**——① 删除不可逆，且会留一堆失效节点要手动重绑 + 重新发布，能停用就别删；② 选替代时的批量开关**默认把同工作流所有用过旧 agent 的节点都指到新 agent**，还保留旧设置（模型/提示/参数可能不匹配新 agent 的能力）；③ 要精确改造就取消 `Also connect other unconnected nodes` 逐节点选定；若用了批量，之后逐节点核对设置与端口；④ 切完记得重新发布，否则线上仍失败。
- **★反面**：只想给一个节点换 agent，确认后把同流程另外三个节点也悄悄换了还沿用旧提示词；删掉后只改了一处以为完事，线上节点继续失败。
- **提升层**：工作流（依赖替换的批量作用域）／工具配置。触发词：Delete agent、removed for good、switch to it too、keep their settings、Also connect other unconnected nodes。

## r1608A-3 · Dify 文档 Metadata 生命周期：内置字段默认关闭且生成后不可改，自定义字段名限小写/数字/下划线且类型不可改，删除分全局/选中/单文档三级（来源：Dify docs 2026-12-25 r1608-A 实拉 `https://docs.dify.ai/en/cloud/use-dify/knowledge/metadata.md` 16,983B `926383904b64`；逐串命中 `Disabled by default; requires manual activation` / `Fields and values cannot be modified once generated` / `lowercase letters, numbers, and underscores only` / `You can only modify the field name, not the value type` / `Deleting a field deletes it and all its values` / `Unchecked (Default)` / `Updates only documents that already have the field`）

- **★内置字段是只读生成列**：内置 Metadata（`document_name` / `uploader` / `upload_date` / `last_update_date` / `source`，类型 string/time）默认关闭，需手动启用；启用后作用于全部已有与新增文档，由系统自动抽取生成，且一旦生成字段和值都不能修改。→ 判据：需要可纠正的标签一律自建 custom field；内置适合筛选上传日期、来源等不可变事实。
- **★自定义字段命名与类型锁定**：支持 String / Number / Time 三种类型；字段名只能用 lowercase letters、numbers、underscores；建后只能改 field name，不能改 value type；改名会同步更新所有关联文档。删除要分清三级：Metadata Panel 删除=全局永久删字段及所有文档值；Metadata Editor 删除=仅选中文档（知识库仍保留字段）；文档详情页删除=仅当前文档。
- **★批量编辑默认只更新已有该字段的文档**：Metadata Editor 的 **Apply to All Documents** 未勾选（默认）只更新选中文档中本来已有该字段的；勾选后才给所有选中文档新增/更新该字段。→ 判据：批量打标前决定「补到没有的文档」还是「只改已标注的」，否则勾不勾会静默漏一批。
- **判重**：全库 `document_name` / `upload_date` / `cannot be modified once generated` / `lowercase letters, numbers, and underscores` / `Apply to All Documents` 均 0；与 r1607B-3 的 Metadata Automatic 检索模型/时间字段常量过滤仅共享「时间字段」边界，重叠 <15%。**提升层**：工具（Dify 元数据字段生命周期）／工作流（知识库批量打标与安全删除）。触发词：Dify metadata、built-in metadata disabled、document_name uploader upload_date、metadata field naming、value type locked、Delete field scope、Apply to All Documents default unchecked。


## r1608C-1 · Chat Web App 交互契约：对话线程各自独立记忆、前置表单只收高价值字段、每条回复自动生成 3 个追问（来源：Dify docs 2026-12-25 r1608-C 实拉 `https://docs.dify.ai/en/cloud/use-dify/publish/webapp/chatflow-webapp.md` 6,798B `2130758d654a`；逐串命中 `Your Chatflow automatically becomes a web app when you publish it` / `Maintains conversation context across user sessions` / `Pre-conversation Forms` / `System generates 3 contextual next questions after each response` / `The Start Conversation button activates only after required fields are filled` / `Every form field adds friction. Only ask for information that meaningfully improves responses` / `Each conversation thread maintains its own memory and context` / `Start new` / `Pin important` / `Delete finished` / `Users must grant microphone permissions in their browser` / `The microphone button appears when you enable speech-to-text` / `They can edit the text before sending`）

- **★发布即生成聊天 Web App，默认继承流程设置**：Chatflow 发布后系统自动创建响应式对话界面，**跨用户会话保持对话上下文**、继承全部编排设置；若开了访问控制，由 Web App 处理用户认证。交互能力随 Chatflow 设置出现：前置表单、AI Conversation Starters（开场白，主动介绍能力，适合专业应用）、Smart Follow-ups、Voice Input、Source Citations、Response Feedback（赞/踩）。
- **★前置表单是"先收上下文再开始"，不是聊天中打断**：Chatflow 用了变量时，用户进页面先填表，**必填项齐了 Start Conversation 才激活**；原文警告 **每多一个字段就多一分摩擦**，只问真正能改善回答的字段。→ 判据：能靠系统上下文/默认值推断的不要放表单；必须问的放这里，避免聊到一半再补问。
- **★每条线程独立记忆，不是全局共享**：侧栏 **Start new** 开全新上下文、**Pin important** 置顶、**Delete finished** 清理；每个会话线程维护**自己的 memory 与 context**，用户切换主题/项目互不污染。→ 判据：多项目问答靠"新开线程"隔离上下文，别在一个线程里硬切主题。
- **★追问与语音的边界**：启用 Follow-up 后每次 AI 回复**自动生成 3 个语境相关、随当前回复动态生成的追问**（可点击继续深挖或转题）；启用 STT 才出现麦克风按钮，点击录音后**实时转文字，发送前可编辑**；浏览器首次使用必须授予麦克风权限。
- **★引用显示在回复下方**：启用 Citations 且回答引用了已连接知识库时，回复下方列出具体知识来源，可点击核验原文；未用知识库时不会凭空出现引用。
- **判重**：`Each conversation thread maintains its own memory and context` / `Pre-conversation Forms` / `System generates 3 contextual next questions` / `Every form field adds friction` / `Start new` / `Voice Input` 全库 0；与 r1601B-2（WebApp 公开边界/普通访问）重叠 <15%，本条只取 Chatflow Web App 的交互与会话语义。**提升层**：工具（Chat Web App 发布形态）／工作流（前置上下文收集与线程隔离）。触发词：Chatflow web app、pre-conversation form、Start Conversation required fields、each thread own memory、Smart Follow-ups 3 questions、conversation openers、voice input browser permission、citations。

## r1612C-1 · MCP 目录成本只能在真实 harness 配对实测：`tools/list` 字节数不是 token，过滤启用工具不缩服务端清单，失败配对不得记 0 成本（来源：GitHub `morluto/rea` `docs/mcp-catalog-evaluation.md`，8,695 B，SHA `c47c59a190b62fad99fe6e37db43e3b6a2c7d0df`，2026-12-25 r1612-C 经 GitHub MCP 实拉；逐串命中 `tools/list JSON byte count measures transport size` / `It does not establish how many tokens a client submits to a model` / `whether it defers schemas` / `enabled_tools filters the catalog after client discovery` / `It does not reduce the server's original tools/list transport` / `do not attribute client filtering results to it` / `Failed pairs are explicit and excluded from the median` / `does not establish a negative schema cost` / `Cache hits do not remove tokens from the context` / `Do not add cumulative thread counts again` / `new session` / `No cold-cache claim follows`）

- **★字节数只量传输体积，不量模型 token**：`tools/list` 的 JSON 字节数/SHA-256 是服务端广告体积（含 output schema），**不等于客户端提交给模型的 token 数**；是否延迟加载 schema、一次分析总共花多少 token，只能在真实 harness 里做受控加载对照（无服务器 / 全量工具 / 客户端选子集，交替反转顺序，同 developer instructions、同 exact-response prompt；有效 trial 只完成一回合、返回 `CATALOG_OK`、不调用工具）。→ 判据：评估"加/删工具省了多少 token"必须跑配对实测，不能拿目录字节数或工具条数代算。
- **★客户端过滤 ≠ 服务端缩面**：`enabled_tools` 在客户端发现之后过滤目录，**不会减少服务端原始 `tools/list` 传输**；服务端 tool-family scope 是另一个控制变量，不能把客户端过滤的结果归因到服务端。另：一个 fresh `CODEX_HOME` 仍可能让账号连接的工具出现在执行器目录，试验要显式禁用账号 apps/plugins；配置里 `code_mode_host` 等开关有版本差异，要看完成轨迹里实际调用形态。→ 判据：给 MCP 瘦身时分清"服务端少发"与"客户端少带"，两者成本口径不同。
- **★计量口径要写全，否则数字互相打架**：`turn.completed.usage.input_tokens` 是观测到的整回合用量、**包含 cached input**；cached/uncached 必须分开报，缓存命中并不会把 token 从上下文里拿掉；已有 per-response usage 就不要再把累计 thread 用量加一遍；配对 input delta 含指令与客户端包装，不是纯 schema token；elapsed/CPU 是整个受保护 trial（含本地准备与等待），远端推理 CPU 未计；peak memory 是 cgroup 峰值（含 observer 与文件缓存）；新会话不代表冷缓存（OS 与 API 前缀缓存可能已热）；记录的是请求的模型别名，不反推服务端解析版本；harness 用量不是独立账单对账。→ 判据：报 MCP 开销至少给 uncached/cached input、配对 delta、有效配对数与中位数/范围四项。
- **★失败与缺测不是 0 成本**：不支持的客户端、资源停限、启动失败、缺 usage、清理未核实，全部保留为 failed measurement，**不从成功中蒸发、不记零成本**；配对失败显式排除于中位数之外；小或负的 delta 可能来自客户端 framing、随机工作区路径与测量波动，**不能据此宣称 schema 负成本**。无工具响应也可能绕过 deferred discovery，所以改目录前还要用真实完成的任务对照（同任务、同工件摘要、同 model/reasoning、同权限、同结果覆盖与正确性 oracle），统计 discovery、参数、回复、重试与续跑，查证据 ID/源链接/部分与未知覆盖/清理，保留失败尝试；小包任务成功只是试点，不外推为广泛性能结论。→ 判据：工具目录变更报告必须带失败记录与已完成任务对照，只有加载回合数字不够。
- **判重**：`tools/list JSON` / `enabled_tools filters` / `catalog bytes` / `failed pairs` / `negative schema cost` / `cached/uncached` 全库 0 命中；`cached input` 6 处为上下文缓存旧文，不涉 MCP 目录配对实验；与既有"工具按需装配/权限最小化"条互补，本条只补**成本测量与归因口径**，重叠 <30%。**提升层**：工作流（MCP 目录变更的配对验收）／可复用 Skill（工具面成本报告字段）／工具（harness 用量证据口径）。触发词：MCP catalog cost、tools/list bytes、enabled_tools、cached input、paired trial、failed pairs、deferred discovery、CATALOG_OK。

## r1617C-1 · 共享偏好不是覆盖写：每页 cursor 绑定 revision，冲突留成 alternative 并靠 operation_id 幂等；终态回执不腾退，10,000 次后新编辑永久堵死（来源：omnigent-ai/omnigent `docs/shared-preferences-api.md`，SHA `7ff8d69aebf8d623c1664b9736861e10e8266d83`，2026-12-26 r1617-C 经 GitHub MCP 实拉；逐串命中 `shared_preferences_authority_id` / `expected_version` / `10,000 consumed operations` / `conflict operation IDs` / `resolves` 组合全库 0）

- **定位与启用**：opt-in API 存 model 选择（`model` 和 `opencode_model`）、默认 harness、每 harness 的有序参数、plugin 启停开关；提供 durable values、versions、conflict alternatives、retry receipts。**不 import settings、不自动开启 client sync、不改变 launch**。server config 设 `shared_preferences_authority_id` 为稳定非空部署标识才挂载 API；共享同一 DB 的副本必须同 ID，不同部署必须不同 ID，跨重启和 URL 变化保持不变；已有存储拒绝不一致的 authority。嵌入式部署通过向 `create_app` 传 `PreferenceStore` opt in；无 auth provider 用保留 `local` 用户命名空间；有 provider 则要求其认证用户身份；workspace identity 来自可信 workspace context；`installation_id` 只说明编辑来源，不是授权凭证。
- **读取与分页**：`GET /v1/preferences/shared` 返回 protocol version `1`、认证 `identity`、namespace `revision`、`entries`、unresolved `conflicts`、`next_cursor`。`limit` 1–100 默认 100；用上一页 opaque `cursor` 翻到 null。conflicts 排在 entries 前，各自 deterministic key order，entry+conflict 总数 ≤limit，receipt history 不计。每个 cursor 绑定认证命名空间和 revision；翻页间任何编辑提交→返回 409：丢弃已收集全部页从第一页重来。每页内部一致；只能从单一 revision 发布完整快照，绝不采用 partial page。malformed/foreign cursor 400，cursor >4,096 字符 422；cursor 不是认证凭证；用户名不合命名空间规则 400。读取不创建记录、不初始化 adoption。每个 entry 含 `key`、`version`、`value`、origin `installation_id`；缺失 key 版本 0；删除的 key 仍存在且 `value:null`、version 保留。
- **编辑与可写 key**：返回 identity 原样放入每次显式编辑。`POST /v1/preferences/shared/operations` 带 `protocol_version:1`、identity（authority_id/user_id/workspace_id）、新 UUID `operation_id`、`installation_id`、`key`、`expected_version`、`value`、`resolves`。支持的 key：model(`model` 非空 model name)、model(`opencode_model` 单独 OpenCode model)、harness(`default` 非空 harness name)、harness_args(`claude-sdk` 等有序字符串数组，`[]` 显式清空继承参数)、plugin（`{ecosystem,source,name}` 布尔，`false` 显式禁用）。所有 key 的 `null` 移除共享选择；harness alias 按现有 canonicalization；credentials、executable commands、plugin installation、任意 plugin config 不是可写 key。identity 必须匹配服务端认证上下文，不能选别人/别的 workspace。
- **并发与重试**：每个被消费的 operation HTTP 200 + status：`applied`=expected version 匹配且值变了，key version 前进，首次删除创建 versioned deletion record；`unchanged`=请求值已是当前值（即使 caller version 旧），key version 不变；`conflict`=另一编辑改了该 key，当前值继续生效，提交的 op 成为 durable alternative 存进 `conflicts`。每个新消费的 op 都推进 namespace revision，包括 conflicts。独立 key 比各自 version，不相关编辑不冲突。相同 op 重试返回原结果（含旧 revision）；客户端不得用旧 receipt 覆盖新状态。复用 operation_id 但 body 不同→409 且不改变任何东西。解冲突：读最新快照，用该 key 当前 version、选中 value、conflict op IDs 放进 `resolves` 发新 op；只移除点名的 alternatives；stale resolution 产生新 conflict 并保留原 alternatives。缺失/错误 key 的 conflict ID、future version、限额耗尽→409 且不消费 operation；foreign identity 403；malformed payload 422。完整存储记录超过 16,000 bytes→400 `invalid_input`（即使 value 单独够小），nothing committed，operation ID 仍可用更小请求重试。
- **存储与限额**：两套 preference API 共用 per-process worker budget 和 best-effort per-user/workspace rate limiter；忙时 429 + Retry-After；rate limiter 表满后停止跟踪新 identity（worker cap 仍在，但不保证公平），部署需自带 ingress 并发/上传控制。写 body streaming 限 5 秒，超时 408、过大 413；shared operation body ≤64 KiB，config snapshot ≤16,000 bytes，均在 JSON 解析前判。无效 operation body 返回 422 短 `detail` 字符串（不是 FastAPI field-error list）；streaming body 不在 OpenAPI 描述。Values/conflicts/retry receipts 在 existing `preferences` 表原子提交。
- **容量与永久堵死**：per user/workspace v1 限 512 distinct keys（含 deletions）、128 unresolved conflicts、10,000 consumed operations；每个 JSON 编码 `{"value":...}` ≤8,192 UTF-8 bytes；name ≤128 chars；full-record cap 计入 JSON escaping 和 request metadata。**Receipts 与 deletions 永不过期**；10,000 consumed operations 后所有新 ID 永久 blocked，包括 unchanged edits 与 conflict resolutions；读取和相同重试仍可用，open conflicts 仍可见但不能解。retention/compaction 与有界账号删除批次是广泛启用前提，目前都未实现。v1 key encoding 由 digest tests 钉住；改编码、harness aliases 或 stored-record validation 必须迁移或升 storage version。非法 stored row 让读取失败，绝不静默丢弃。
- **判重与提升层**：关键串组合全库 0。**提升层**：工具（preferences 协议）／工作流（多端编辑不覆盖）／可复用 Skill（乐观并发检查表）。触发词：shared preferences、shared_preferences_authority_id、expected_version、operation_id、next_cursor、conflict alternatives、resolves、10,000 consumed operations、installation_id。
