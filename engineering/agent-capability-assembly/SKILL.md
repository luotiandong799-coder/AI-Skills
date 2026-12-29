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

## r1392C-3 · 护栏是 fail-open 的：人来不了就放行，实例关了人工审核就全不跑（全文见 references/knowledge-base.md）
## r1394C-3 · 记忆注入只在"有人对话的持久会话"里发生：无头跑、心跳、子代理一律不注入（全文见 references/knowledge-base.md）
## r1397B-3 · 工具发现面：语义检索胜过翻目录，命中不够就返回空，不许凑（全文见 references/knowledge-base.md）
## r1400B-2 · 提问工具的可得面与降级：只有 primary 会话能问（全文见 references/knowledge-base.md）
## r1402B-4 · 审批订阅是"逐次 opt-in"的临时面：重订阅不带即撤（全文见 references/knowledge-base.md）
## r1402C-2 · 能力装配的所有权分割：核心管编排/回退/配置/凭据，插件只管厂商行为（全文见 references/knowledge-base.md）
## r1404B-1 · 技能的三态要分开查：库存、就绪、可见；`always（全文见 references/knowledge-base.md）
## r1405A-3 · 能力包用一份清单声明全部依赖：技能二选一、共享件必须精确匹配（全文见 references/knowledge-base.md）
## r1405C-1 保留 ID 冲突与"保全历史"的迁移判据（全文见 references/knowledge-base.md）
## r1419A-2 · 模板包：发布 ≠ 可装，官方源 fail-closed，引用一律（全文见 references/knowledge-base.md）
## r1433A-3 · 宽作用域不许放大：`all` 也要先派生显式有效集合，派生为空就保持空（全文见 references/knowledge-base.md）
## r1433A-4 · 安全门先于运行、清单只是控制面（全文见 references/knowledge-base.md）
## r1433B-5 · 安装根是持久安装态，不是缓存；`npm-pack:` 只证明安装形状（全文见 references/knowledge-base.md）
## r1433C-1·2·3 · 撤下能力要"显示可滞后、执行必拒"，合并呈现不许压掉策略粒度（全文见 references/knowledge-base.md）
## r1434B-1·2·3·4 · 授权分三把锁、破坏性操作查不清就拒、绑定漂移只许阻断不许回退（全文见 references/knowledge-base.md）
## r1434C-2·3 · 惰性入口省启动成本，窄契约面才是可依赖面（全文见 references/knowledge-base.md）
## r1437A-1 · 工具集不是"按相关性挑出来的"，是"按前置闭包编译出来的（全文见 references/knowledge-base.md）
## r1437B-3 · 多 agent 不是默认升级项：新骨干上单（全文见 references/knowledge-base.md）
## r1437C-1 · 技能"有没有被装载"是独立指标：单 prompt 生成的技能零增益（全文见 references/knowledge-base.md）
## r1438B-3 · 教技能的三条通道效力不同：笔记/示例只在"已经会做"时有增益（全文见 references/knowledge-base.md）
## r1439A-3 · 装配示例前先测"可观测性"：输入里没有判断所需的信息，这条示例在教猜（全文见 references/knowledge-base.md）
## r1440C-2 · 检索能力按需"现造工具"，别先定死一套固定工具（全文见 references/knowledge-base.md）
## r1443A-3 · 新工具要"缝进既有调用面"：单给一个导航接口，agent 不会主动切过去（全文见 references/knowledge-base.md）
## r1444B-1 · 工具契约改了"单位/口径"而函数名没改，旧调用历史会把首次调用带偏（全文见 references/knowledge-base.md）
## r1444C-2 · harness 是"能力替代品"不是拐杖：把有确定规范的决策搬进可审查代码（全文见 references/knowledge-base.md）
## r1445A-3 · 让 agent 先"预测工具会返回什么"会伤控制（全文见 references/knowledge-base.md）
## r1446C-1 · "该不该答"要靠证据消融校准：把图/检索结果去掉或改错来训（全文见 references/knowledge-base.md）
## r1448C-2 · 自动筛选器只能当"召回器"不能当"判定器"：召回 93% 而标签精度（全文见 references/knowledge-base.md）
## r1453B-3 · 能力获取按"执行依赖"选，不按"语义相似"选：给 agent 看缺口（全文见 references/knowledge-base.md）
## r1456B-3 · 选技能要同时算"适用条件 + 阅读成本"，并用"使用绑定"在执行中回查已读（全文见 references/knowledge-base.md）
## r1462A-3 · 技能库不是平铺检索：原子技能 + 成功轨迹沉淀的 Skill-DAG（全文见 references/knowledge-base.md）
## r1462C-2 · 排序不等于决策：按"继续找的期望收益"决定取几个工具，暴露工具数少（全文见 references/knowledge-base.md）
## r1463B-2 · 组合式技能路由的瓶颈在"拆题"不在"检索"：拆完再按技能库反馈迭代对齐（全文见 references/knowledge-base.md）
## r1466B-3 · 叶子动作落地抽成可复用模板层，语义检索 + 允许弃用（全文见 references/knowledge-base.md）
## r1467B-1 · 技能组合落成栈清单：只读校验、安装前预演、发现清单与栈清单分离（全文见 references/knowledge-base.md）
## r1470A-1 · 技能组合：子集数量顺序联合决策（全文见 references/knowledge-base.md）
## r1479A-3 · 别问 agent "你还需要什么能力"，要问"你在哪一步执行卡住了（全文见 references/knowledge-base.md）
## r1479C-3 · 弃权阈值随候选池 K 漂移：库越大固定阈值越不准（全文见 references/knowledge-base.md）
## r1480A-3 · 状态型工具的"什么都不做"必须写进契约：省略字段是保持还是重置（全文见 references/knowledge-base.md）
## r1480B-1 · 工具目录超过几十个就要"剪枝+按需检索"：60–443 个 schema（全文见 references/knowledge-base.md）
## r1480B-3 · 开发力气该花在"知识包"而不是编排层：把四个多 agent（全文见 references/knowledge-base.md）
## r1480C-2 · 跨 CLI 与 MCP 交接要携带"已花的额度和数据标签（全文见 references/knowledge-base.md）
## r1481B-2 · 长会/长文摘要别端到端压缩：把"查询条件"和"阅读计划"先定下来（全文见 references/knowledge-base.md）
## r1492A-2 · 目录工具不排序也不推荐：选哪个是 agent 的事，而且必须讲出理由（全文见 references/knowledge-base.md）
## r1493B-2 · 把请求编译成"带检查的流程"要定五个决策，且收益集中在可机械检查的要求上（全文见 references/knowledge-base.md）
## r1494A-3 · 代码检索的输出该带结构并按"已看过什么"裁剪：只给函数名与位置就够判断（全文见 references/knowledge-base.md）
## r1494C-3 · 合成提示与压测必须"三重私有"再跑：私有 HOME + 私有（全文见 references/knowledge-base.md）
## r1504A-2 · 能力装配按"维度全覆盖"走：缺的显式记 gap，不适用标 N/A（全文见 references/knowledge-base.md）
## r1504C-2 · 路由规则只决定"谁来做"，不决定"能不能做"：鉴权在前、具体度优先（全文见 references/knowledge-base.md）
## r1506A-3 · MCP 把流当工具时，"名字与描述"就是函数名与注释：默认名是流（全文见 references/knowledge-base.md）
## r1506B-2 · 超时按"最内层显式 → 全局 → 默认"三层解析，`0（全文见 references/knowledge-base.md）
## r1507A-1 · 工具元数据只做"告知面"：`audience` 是发现过滤不是权限（全文见 references/knowledge-base.md）
## r1508A-1 · 工具档只"选工具"，不授执行权；代理的工具清单是快照，全局后加不会回填（全文见 references/knowledge-base.md）
## r1509A-4 · 工具检索的选择器只改"看不看得见"，不改"允不允许（全文见 references/knowledge-base.md）
## r1519A-2 · 同一模型换 harness 涨 18.8 个百分点（全文见 references/knowledge-base.md）
## r1542B-1 · 工具策略只要含"执行方自我实施不了"的规则（全文见 references/knowledge-base.md）
## r1570B-2 · 能力可见性不是执行守卫：`isAvailable` 读的是启动配置快照，执行时必须现算（全文见 `references/knowledge-base.md` §r1570B-2，本行仅留路径）
## r1571A-4 · 不可信邮件只交给"受限读者"：权限写在执行体上，并用一封自寄攻击邮件来验收（全文见 `references/knowledge-base.md` §r1571A-4，本行仅留路径）
## r1573A-2 · 装配"先证明能答再落盘"：保存前真答一次、本地模型未过激活不给入口、未鉴权暴露前置拦停（全文见 `references/knowledge-base.md` §r1573A-2，本行仅留路径）

## r1580B-2 授权按工具身份，不按名字：别名匹配会越权（全文见 references/knowledge-base.md）
## r1581C-2 · 名字解析命中多个就是失败：不许取第一个；比较前先归一大写与标点（全文见 `references/knowledge-base.md` §r1581C-2，本行仅留路由）
## r1582B-4 · 重新审批要把“新增了哪些能力”摆出来，而且必须有可比的旧清单（来源：docs.openclaw.ai/releases/2026.12.19.md（130,102 B / 12,087 词，2026-12-24 r1582B 一手实拉）；逐串命中 `Shows which new capabilities a node requests when it needs approval again, even if its commands have not changed` / `OpenClaw marks additions only when it has the previously approved list to compare against` / [#229641]；全文见 `references/knowledge-base.md` §r1582B-4，本行仅留路由）
## r1583A-3 · 受限运行要同时关掉“工具发现”和“工作区钩子”，只给显式清单（来源：docs.openclaw.ai/releases/2026.12.14（Security and Privacy 段，Gemini CLI 受限运行条）；逐串命中 `restricted Gemini CLI runs`／`tool discovery`／`workspace hooks`；全文见 references/knowledge-base.md §r1583A-3，本行仅留路由）
## r1583C-1 · 扩 worker 的工具面不等于扩协调者的工具面：两把独立许可，且必须逐一点名（来源：docs.openclaw.ai/releases/2026.12.15（Security and Privacy · Agent permissions 段，426,400 B / 38,706 词，2026-12-24 r1583C 实拉）；逐串命中 `delegateToolsWithoutOwnAllowlist`／`delegateToolsTo`／`allowAgents`；全文见 references/knowledge-base.md §r1583C-1，本行仅留路由）
## r1584B-3 · 能力不足时的降级三原则：执行降级不失败、用户偏好不被篡改、降级必须显式可见（来源：docs.openclaw.ai/releases/2026.12.13（Models and Providers 段 speed 超限回落条 + Web UI 段 New Session 默认项条）；逐串命中 `saved speed exceeds known model limits`／`Your saved preference stays the same`／`submitting Ultrafast instead of Standard`；全文见 references/knowledge-base.md §r1584B-3，本行仅留路由）
## r1584C-4 · 热重载的边界：新任务用新配置，在飞任务沿用原配置，不得中途换（全文见 references/knowledge-base.md）
## r1617C-1 · 共享偏好不是覆盖写：每页 cursor 绑定 revision，冲突留成（全文见 references/knowledge-base.md）
