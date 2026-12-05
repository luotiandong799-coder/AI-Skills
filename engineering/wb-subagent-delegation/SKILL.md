---
name: wb-subagent-delegation
description: >-
  子Agent委派纪律（Subagent Delegation Workflow）。只有当任务能真正并行或明显提升效率时才调用子Agent；主Agent负责目标、任务拆分、分工、结果汇总；子Agent只处理明确范围，不重复调查他人已负责内容；子Agent返回结构化结果；主Agent统一去重、冲突检查与最终整合；简单任务禁止为"看起来高级"而调用多个Agent。触发词：子Agent、子代理、委派、并行处理、分给几个Agent、多Agent、并行跑、delegate、能不能并行、分工、派活、同时跑、并发、聚合结果、去重整合、等不等子代理、A2A、Agent2Agent、任务终态、contextId、referenceTaskIds、artifact 版本、Agent Card 签名、Agent Card 规范化、推送通知验签、handoff 授权、is_enabled、on_handoff、input_filter、remove_all_tools、nest_handoff_history、多 agent 拓扑、subagents 调用次数、handoffs 成本、AgentWorkflow、Orchestrator agent、Custom planner、五模式编排、manager_llm、ExternalTermination、CancellationToken、ParallelAgent、session.state 写冲突、HandoffMessage、parallel_tool_calls、allow_repeated_speaker、selector_func、candidate_func、Task Ledger、Progress Ledger、MAST、context rot、上下文腐化、compaction、结构化笔记、执行图、消息图、MessageFilterAgent、activation_group、agents as tools、allow_delegation。
version: 2.26.0
agent_created: true
module: OI
modules: OI
---

# 子Agent委派纪律（能一次完成就不要拆多个Agent）

## 核心判断
调用多个Agent是手段不是目的。多数任务主Agent直接做更快、更省、更少出错。**只有"真能并行"或"明显提效"才委派**——这与 `personal-ai-os` 的"最短路径"和 AGENTS §0.12 的反过度流程化一致。

## 何时委派（准入）
满足其一才派：
1. 子任务之间**无依赖**、可真并行（如同时抓 N 个独立来源、同时读 N 个独立文件、同时跑 N 个独立验证）。
2. 单个子任务**明显更重**（长上下文、独立探索），放进主上下文会挤占或串味。
3. 需要**隔离上下文**避免互相污染（如互相矛盾的假设各自验证、互不信任的来源各自取证）。

**禁止**：为"看起来高级"派多个Agent；简单任务（单文件 / 单来源 / 一步到位）派多个Agent；把本可顺序做的串行任务硬拆并行；派出去却无汇总。

## 主Agent职责（四件必须做）
1. **定目标**：一句话说清总目标 + 验收标准；说清"哪些算完成"。
2. **拆 + 分工**：拆成最小独立子任务；每个子Agent的**范围、输入、输出契约、截止产物**写死，且边界**不重叠**。
3. **派发**：用 Agent 工具；prompt **自包含**（含背景、范围、返回格式、明确"不该碰哪些已由他人负责的领域"）。
4. **汇总**：统一**去重、冲突检查、最终整合**成一份交付物，并对受影响结果重新核对。

## 子Agent职责
- 只处理分配到的明确范围，**不重复调查其他子Agent已负责的领域**（派发时显式列出"你不该碰 X/Y"）。
- 返回**结构化结果**，固定字段便于主Agent直接拼接去重：
  - `结论`：直接给答案
  - `关键事实`：事实性内容
  - `证据来源`：出处 / 文件 / 页码 / URL
  - `未覆盖`：哪些没做到
  - `不确定项`：标注假设 / 待验证 / 信息不足
- 失败或超出范围 → **显式回报**，不编造、不静默跳过、不伪装完成。

## 与现有技能分工
| 场景 | 走哪 | 本技能只补什么 |
|---|---|---|
| 领域角色路由（8 岗分派） | `personal-ai-employees` | 它管"派给哪个领域角色"；本技能管"是否 / 如何用 Agent 工具并行做" |
| 跨Agent共享记忆 / 交接 | `agent-guild` | 子Agent共享身份 / 规则 / 记忆走它；本技能管运行时委派纪律 |
| 子任务需规约驱动实现 | `wb-spec-driven` | 每个子任务落地可交给它的计划-实现-验证循环 |
| 子任务内部失败根因 | `wb-debug-loop` | 子Agent内部排障走它，本技能不管具体排障 |

## 失败处理
- 子Agent失败 / 超时：主Agent先**重试一次并收紧范围 / 澄清输入**；仍失败则主Agent**自己补做该块**或明确标注"未覆盖 + 原因 + 可继续位置"。
- **严禁**：为"继续执行"掩盖子Agent真实失败；把未完成的块伪装成已完成；把冲突块擅自选边不报。
- 整合后必须对**冲突块与受影响结果重新核对**（尤其多个子Agent结论互相打架时）。

## 执行环境隔离 → 中间产物必须走显式句柄，不能假设共享工作区（来源：Pipedream `docs/connect/components/files.md` File Stash，2026-09-27 r198-A 实拉 12,405B）
- **★每一步执行都在自己的隔离环境里**：上一步写到临时目录的文件，下一步默认**看不见**。跨步骤要传产物，必须把它同步到外部存储并拿到一个**可复用的句柄**，后续步骤显式带上同一个句柄。判据：**"它应该还在那儿"是链式执行最常见的静默失败——不报丢文件，只报结果为空**。
- **★句柄要复用而不是每步新建**：新建句柄会生成新的存储空间，同链上多步之间就断了关联；正确做法是第一步生成、后续步骤传入同一个值（服务端通常允许用空串 / 布尔真 / "NEW" 触发新建，之后一律回填）。判据：**每步新建句柄 = 每步都在一个新的空目录里找上一步的产物**。
- **★"要不要句柄"由结构化能力声明决定，不是按名字猜**：组件元数据里带 `stash: required|optional` 这类字段时，`required`=该步必然产出文件、必须给句柄；`optional`=看输入是本地路径还是远端 URL 二选一。名字里含 file/upload/download 之类的**名称启发式只在声明缺失时才用，且要标注为猜测**。判据：**声明是契约，名字是巧合；把巧合当契约会漏掉所有不按套路命名的产物**。
- **★产出物与访问凭证时效要分开看**：产物本体与它的临时访问链接通常是两套时效（本体可存更久、签名链接短期失效）。判据：**把"链接过期"当成"文件没了"会触发无谓的重跑；把"文件已过期"当成"链接还能刷"会拿到空结果**。

## 拓扑选型：先定连接形状，再谈要不要并行（来源：Activepieces `blog/ai-agent-orchestration` 六种编排模式 + `blog/agent-harness-vs-agent-loop` 对比表，2026-09-27 r198-B 实拉 23,416B / 16,866B）
- **★六种基础连接形状，按判据选而不是按喜好选**：
  | 形状 | 判据 | 典型误用 |
  |---|---|---|
  | 顺序（pipeline） | 后一步依赖前一步产物、阶段清晰 | 本可并行却排队 |
  | 并行（fan-out） | 子块互不依赖、要速度 | 有依赖硬拆并行，汇总时对不上账 |
  | 交接（handoff） | 首步是分拣/分类，不同类别流向不同专能 | 用顺序链路模拟分支，每个分支都白跑一遍无关节点 |
  | 评审团（group） | 需要多视角 / 有质量门 / 发布前必审 | 草拟与复核用同一视角，评审变成复读 |
  | 集中路由（centralized） | 下一步取决于上一步结果，需要动态路由 | 编排者自己下场干活，变成瓶颈 |
  | 分层（hierarchical） | 规模大到一层管不过来，需子编排者 | 层数超过实际需要，沟通成本吃掉并行收益 |
- **★先问"这一步的序列能不能预先枚举"**：能枚举（路径固定、工具顺序已知）→用确定性骨架（harness），模型只在指定节点做判断；不能枚举（要探索未知页面/非结构化材料）→才放自主循环。**判据：序列化不等于自动化——用自主循环跑一条已知路径，付出的是不可预测的成本与不可复现的结果，换不来任何额外能力。**
- **★选错的代价是不对称的**：该用骨架却用了循环 → 失败模式是"转圈烧预算且从不收敛"；该用循环却用了骨架 → 失败模式是"遇到没预料到的分支就断"。**宁可直接报错，也不要让它假装跑完。**
- 与 §委派准入 的分工：那条管"要不要派"；本条管"派出去之后怎么连"。

## 编排模式正式化：Anthropic 五工作流模式 + 汇聚语义 + HITL 门（来源：Anthropic《Building Effective Agents》2024-12 + buildingeffectiveagents.com/patterns + Orloj AgentSystem docs + devops.com durable runtime，2026-11-07 实拉）

> 上节"六连接形状"是拓扑直觉；本节补业界统一的五模式词汇 + 两个本文原先缺的模式（evaluator-optimizer、orchestrator-workers 动态拆解）+ 汇聚/人在环的硬语义。两者互补不重复：六形状选"怎么连"，五模式选"用什么范式、花多少成本"。

- **★先判 workflow vs agent**：工作流=预定义控制流（可枚举、可审计、便宜、可复现）；agent=模型自定控制流（开放式、贵、风险高）。**先上最简单能解决的工作流，量测证明不够再升 agent**；多数任务停在链式/路由即可。
- **★五模式（成本递增，可组合）**，映射上节形状（不重展开）：
  | 模式 | 一句话 | 对应/补充 |
  |---|---|---|
  | Prompt Chaining 链式 | 固定步骤串，步间可插**质量门**（输出不合格即停链） | ≈顺序 pipeline |
  | Routing 路由 | 分类器分派到 N 个专能处理（分类器本身是单点故障，要单独测） | ≈交接/集中路由 |
  | Parallelization 并行 | sectioning（独立子任务并行）+ **voting（同题多次取共识/多数）** | ≈fan-out；补 **voting** |
  | Orchestrator-Workers 编排-执行 | 中心模型**动态拆**子任务再分派——子任务**不预先确定** | ≈分层；补"**动态拆解**" |
  | Evaluator-Optimizer 评估-优化 | 生成→批判→修订循环到评估通过或预算耗尽 | **新**：接 `agent-evolution` Reflexion/GEPA |
  | （第六）Autonomous Agent | 模型自循环，需停止条件 + 沙箱 | =上节"自主循环" |
- **★成本类必须声明**：链式最便宜；并行线性于 N（延迟=最慢那路，非总和）；orchestrator **最贵**（要 worker 上限 + 每任务预算上限，防过度拆解）；evaluator 成本由**迭代数**主导（要迭代上限）。**组合**：路由→链；orchestrator 包 evaluator；并行嵌任意；多数生产系统 2–3 个模式组合。
- **★fan-in 汇聚语义必声明（三选）**：`wait_for_all`（等全部）/ `quorum`（达 quorum_count 或 quorum_percent 即触发）/ 单路直通。上游失败时 `on_failure` 三档：`deadletter`（默认，进死信待查）/ `skip`（跳过继续）/ `continue_partial`（带部分结果继续）。条件路由把分支数减少时，**join 期望分支数要自动收缩**，否则永远等不满。
- **★部分失败用"类型化失败结果"，不抛异常**：抛异常会中断整批（"first exception wins"，其他块白跑）；应每个 worker 返回 typed failure（成功/失败/未覆盖 三态 + 原因），主 Agent 据类型决定降级/重试/标未覆盖。
- **★HITL 门（人在环）不是边缘情况**：不可逆 / 高影响 / 低置信 → 设 review checkpoint：暂停到 `WaitingApproval`、记录 blocked_on；`allow_request_changes` + `max_review_cycles` 限制反复打回；**HITL 必须带超时升级分支**（批准事件 与 定时器 竞速，超时 escalate；成功路径要 cancel 定时器，否则实例悬挂在 Running）。
- **判据落点**：① 控制流能预先枚举→工作流（链式/路由/并行），不能→agent 循环；② 编排者保持"编排"角色别自己下场干活（否则成瓶颈）；③ 每类模式声明成本上限（worker 数 / 迭代数 / 预算）。
- 与本文分工：§拓扑选型管"选形状"，本条管"选范式 + 花多少 + 怎么汇聚 + 什么时候停给人"；§双模型主-副手管"两个档位模型怎么省"，本条 evaluator 与它互补。

## 并行度不是免费的：顺序保证、写冲突与超限语义必须先声明好（来源：Pipedream 官方 `docs/workflows/building-workflows/settings/concurrency-and-throttling`，2026-09-27 r199-A 实拉 10,537B）
- **★并行会取消顺序保证，而且覆盖是静默的**：文档举的例子是两个事件同时往同一张表写同一行，后写的把先写的盖掉，**不抛任何错**（"one event can overwrite data from another event … and no error will be thrown"）。**判据：只要多个并行块写同一个目标（同一文件 / 同一行 / 同一外部资源），就降级为串行（单 worker）；只有目标集合互不相交时才谈并行。**
- **★限并发不只是填个数，还要定"超了怎么办"**：待处理事件进队列，队列有**上限**（免费档每工作流 100 条，付费可提到 10,000），满了之后**直接丢弃**，只在事后留下 `Event Queue Full`。→ 委派并行任务前必须写明三件事：**允许的同时执行数 / 超限是排队还是丢弃 / 丢弃时有没有可见信号**。漏写任何一项 = 默认"静默丢"，而主 Agent 拿到的结果看起来只是"少了几条"。
- **★固定窗口 ≠ 均匀间隔**：节流 `1 次 / 5 秒` 的含义是"任意固定 5 秒窗口内至多一次"，**不是"每次执行相隔 5 秒"**；突发流量下二者实际速率差一个数量级。声明速率要求时必须写清是哪种窗口语义。
- 把速率上限设为 `0` 是暂停的正确写法：队列停投递但事件保留，比直接关掉触发器少一个"开关状态与业务状态不同步"的坑。
- 与 §执行环境隔离、§拓扑选型 的分工：那两条管"中间产物要不要落显式句柄""块之间怎么连"；本条管"**连好之后允许几块同时跑、以及跑不上的那块最后去了哪**"。
- 提升层：工作流。

## 同一次 run 里，自主步骤与确定性步骤必须落在同一条 trace 上（来源：Activepieces《AI Agent Security vs Application Security in 2026》§Auditable logs，2026-09-27 r200-B 实拉 22,167B）

- **★自主决策与固定逻辑跑在同一个 run 里，trace 就不能按类型分家**：原文——因为两类步骤在同一个 run 内执行，安全团队能在 Run Details 里检查整条链，**而不是跨系统去拼碎片记录**。判据：**主代理要能在一处看完"哪个决定是模型做的、哪个是固定逻辑做的、它们怎么串起来"**；只要子代理的轨迹写在另一处，归因就退化成人工拼图。
- **★委派协议里除了"回报什么结论"，还要写"轨迹写到哪个共同位置、以什么格式能被整条取走"**：同一条 trace 还要支持整条导出（原文导出为 event stream 进 SIEM），否则审计只能看截图。判据：**能逐条取走的轨迹才算证据**，只能在 UI 里翻的不算。
- **★trace 要能区分"基础设施失败"与"prompt 里的逻辑错误"**：原文按步记录输入输出，用来分辨是基础设施挂了还是 agent 的指令写错了。判据：**子代理回传失败时必须带足够信息让主代理判断"重试有没有用"**——基础设施类重试有效，逻辑类重试只会再错一次。
- 与 §执行环境隔离（显式句柄）、§拓扑选型 的分工：那两条管"产物放哪""块怎么连"；本条管"**连起来之后整条链的记录在不在一处、能不能整条取走**"。
- 提升层：工作流 / 可复用 Skill。

## 双模型主-副手编排：强模型规划审查 + 廉价模型执行，各持上下文与缓存（来源：The Batch issue-372「One Agent Works, Another Directs」Devin Fusion / Sakana Fugu 实测，2026-09-27 r232-A 实拉，Cognition 独立评估 + Artificial Analysis Coding Agent Index v1.5）

- **★一个强 lead 管规划与审查，一个廉价 sidekick 干大部分执行活**：lead 负责消解用户请求歧义、写 plan、审 sidekick 的产出；sidekick 读/改/测并回报。两者**各自持有自己的工具与上下文（各自的 prompt cache）**，不是把任务从一个模型顺次交给另一个。判据：**"用两个模型"的省法不是路由切换，是"让贵的只做贵的活（规划/审查/难块），便宜的做重复执行活"**；lead 在 sidekick 卡住时收回任务重派。
- **★交换的是 brief / 结果 / 反馈，不是整段对话**：lead 给 sidekick 的 task brief 写明约束与成功标准；sidekick 回传结果与问题；彼此不搬对方的全量上下文。判据：**每个 agent 保住自己的上下文与缓存折扣的前提是"只传契约不传历史"**——把全文塞给对方就退化成单 agent 长上下文，缓存红利消失。
- **★换模型必须在 compaction 边界做，否则省下的钱被重填缓存吃掉**：普通"中途把任务交给另一个模型"会清空缓存，按 frontier 价格重填就把路由省下的钱抵消掉；compaction（agent 总结前文缩小上下文，缓存本就被丢弃）是换模型的零成本时机——轻量分类器在 compaction 时判断是否把 sidekick 的活交回 lead、或把 sidekick 角色升级成更强模型。判据：**模型路由的净收益 = 省下的 token − 重填缓存的成本；换模型必须挑缓存本来就要丢的时机，否则路由是负优化**。
- **★实证锚点**：Devin Fusion（lead Claude Fable 5.1 + sidekick SWE-2）在 Coding Agent Index v1.5 上匹配 Claude Code 用同模型（62分），但每个任务便宜 **36%**（$7.90 vs $12.40）；Sakana Fugu 走 dispatcher 派单（低成本模型拆任务派给池里最合的模型）是另一种已被验证的形态。判据：**多模型不是噱头——架构对，能在同质量下明显降本；但"哪个模型当 sidekick"要按实测效率选，不是按单 token 单价选**（SWE-2 比更便宜也更聪明的 GPT-5.6 Luna 又快又省）。
- 与 §拓扑选型（分层 hierarchical）、§同 run 同 trace 的分工：那条管"派出去之后怎么连""记录在一处"；本条补"**连的是两个不同档位的模型、且各自保缓存**"这一具体成本形态，与 `wb-max-token-saver` 的"整体成本四层"互补但本体是委派架构（重叠 <60%）。
- 提升层：工作流 / 成本。

## 意图路由双轨：模型只解释意图，执行保持确定性（来源：Dify blog intent-based email routing，2026-09-27 r232 并发线手交 / WorkBuddy 实拉核验）

- **★分类场景先问"模型输出直接决定动作吗"——应改成"模型决定类别，路由逻辑决定动作"**：原文 "Interpretation is model-based; execution remains deterministic"——LLM 作为固定节点上的路由分析者，从预定义类别集里选 intent + confidence + structured verification，taxonomy 在流程内固定、模型不能发明新类别。判据：**让模型做"解释/归类"这种它擅长且可逆的判断，把"执行动作"钉死在确定性逻辑里**。
- **★高置信非敏感自动路由，敏感或低置信进人工审查**：人工审核位提供三种恢复决策（approved / edited / rerouted），不只是"批/不批"。判据：**凡是"模型吐个标签就直接触发业务动作"的设计，都是把不确定性的代价转嫁给下游；双轨把解释与执行解耦，模型只负责它该负责的**。
- 与 §拓扑选型（集中路由）、§双模型主-副手 的分工：那些管"派出去之后怎么连""两个模型怎么省"；本条管"**单步里，模型的判断权该到哪为止**"——解释归模型，动作归逻辑。
- 提升层：工作流。

## 让出（yield）交接：传的是"完成所有权"，不是"执行授权"；已完成义务不可再装填；进度文本不是完成证据（来源：docs.openclaw.ai/concepts/subagent-yield-handoff 11,858B + tools/subagents/thread-bound-sessions 6,691B，2026-10-01 r344B 独立 curl 实拉；与 §同 run 同 trace / §双模型主-副手 互补——那两条管"轨迹在一处""两个模型怎么省"，本条管"委派方让出后，谁拥有完成、以谁的授权继续"）
- **★让出转移的是完成义务与任务谱系，不转移工具/审批/通道/回调权限**：原文 "Yield transfers ownership before closing the old execution"；"**No revived authority** — Neither a stored run ID nor provenance revives a closed execution. The successor … receives **fresh execution authority**. **Adoption preserves task lineage, not old tool, approval, channel, or worker callbacks.**" 判据：**交接面上跑的是"谱系 + 义务"，不是"权限"**；把 run ID 或出处当授权凭据，等于让一次已结束的执行继续签发新动作。
- **★完成源托管与执行分离，权限上限在发起时刻快照**：注册处把"活的 operator source"与执行分开保留，个体投递与结算用**当时捕获的权限上限**，而不是后来调度清理的异步调用者；"Retained results do not retain usable authority after that release"；取消专用批次保留**原取消调用者的准入**，不用已吊销的目标去授权新回合；混合结果/取消批次要求每个原始 source 仍存活且兼容。判据：**"谁发起的"决定"能用多大权限"，且这个上限在发起那一刻被冻结**——后来的调用者不继承，被吊销的目标不得反向授权。
- **★一个完成只能有一个 owner，已履行的义务不可再装填**："An existing visible-final receipt for the exact turn and child batch prevents rearming an already fulfilled obligation"；"a repeated callback cannot finalize it again"；迟到的公告失败 "cannot replace the batch's delivery state; **already committed delivery evidence remains valid**"。判据：**完成是幂等的单 owner 义务**——一次迟到报错若能把"已交付"改写成"未交付"，重试链会被反复重新武装。
- **★进度文本不是完成证据**："**progress text is not proof that a child finished or that its result was delivered**"；"Yield closes the old execution, not the delegated work"；等待确认只解决"没静默"。判据：**进度 / 等待回执 / 子任务已完成且结果已送达 是三件事**，验收只能认第三条。
- **★确定性批次 + 三档有界投递**：冻结的 run ID 排序、以创建/完成时间与子会话身份打破平局、被取代的子行排除，批次身份含 requester 身份 + 子 ID + 让出代数；投递上限 **3 次尝试 / 3 次歧义重放 / 10 次陈旧延迟**（活动后代不消耗陈旧延迟预算），findings 4,096 字符、单条结果 512、路由通知 1,024；"ambiguous replay reuses its attempt key; it does **not** assert global exactly-once delivery across Gateway restarts"。判据：**批次要确定性可复现（排序 + 平局规则），投递要三档封顶并显式声明"不承诺跨重启全局恰好一次"**——不写这条声明，下游会把重试键当成恰好一次的证明。
- 与 §拓扑选型 / §并行度 的分工：那两条管"块怎么连""允许几块同时跑"；本条管"**委派方中途离场后，完成归谁、继任者凭什么继续、什么才算真的完成**"。
- 提升层：工作流 / 安全边界。

- **并发去重：leader 选举 vs 共享队列 claim（失效形态不同）+ 内层超时须短于外层租约 + 状态对分开落盘即失步窗口 + 放弃=状态不推进 + 预检失败整体降级并点名**：本章已下沉 references/knowledge-base.md §r346C。

## 多 agent 的软/硬边界：路由建议不是调度器；默认作用域不共享，共享必须是显式动作（来源：docs.openclaw.ai/concepts/multi-agent.md 30,442B，2026-10-01 r348A 独立 curl 实拉）
- 原文：①「`delegationMode:"prefer"` — prompt guidance, not a scheduler」；`subagents.allowAgents` 才是硬 spawn 边界。②跨 agent 记忆 builtin 只搜自身语料，共享须显式 `memory.search.extraPaths`；vault 按 `scope:"agent"` 追子目录。③次级 agent OAuth 过期时 read-through 借 main 同 profile 的 **freshest** token，但**不回拷 refresh token**；静态 `api_key/token` 才可按 `copyToAgents` 移植。
- 判据：① **「建议性路由」不能当硬闸用**：`prefer` 只是给模型的提示，真正可派发的集合由硬边界名单决定；两者混用会出现「配了却没生效」或「以为限制了其实没限制」。② **默认作用域是各搜各的**：跨 agent 记忆与凭据默认不共享，共享必须写成显式路径/显式许可。⇒ 判两个 agent 有没有共享知识，看的是有没有那条显式声明，不是看它们是不是同一个系统。③ **凭据借道是有方向的**：借到的是当前最新访问令牌，refresh material 不回拷 —— 次级 agent 到期后仍须回主 profile 续期，不会自立门户；而静态密钥一旦 `copyToAgents` 就是真复制，传播面与吊销半径差一个数量级。
- 提升层：工作流/安全边界。触发词：delegationMode prefer 软路由、allowAgents 硬边界、extraPaths 显式共享、凭据 read-through 不回拷 refresh、copyToAgents 静态密钥。

## 子代理的三个预算不可互换；「等不到」不等于「已终止」，取消的作用域还要再分一档（来源：docs.openclaw.ai/tools/subagents/nesting.md 5,380B + operations.md 11,501B，2026-10-01 r348B 独立 curl 实拉；经 llms.txt 210,587B 定位真实路径）
- 原文：①嵌套深度 `maxSpawnDepth: 2`、`range 1-5`；每 agent 子代数与全局并发各自独立计数；②`Cascade stop` 分「`cascades through its descendant`」与「`cancels children only if the captured`」两档；③`cancellation does not cancel`；`completion is delivered does not move its execution`。
- 判据：① **深度、每节点子代数、全局并发是三个独立预算，任一耗尽即停止扩张，其余两维仍有余额**。⇒ 排障时不能用「并发还有余量」推断「还能继续下钻」，也不能用「深度够了」推断「并发不会打满」；三个计数器要分别断言。② **取消的作用域本身就是一档配置**：级联停分「只停本支」与「连后代一起停」。⇒ 写停止逻辑时先声明作用域，否则一次取消会越过预期边界（或反过来，以为停了整链其实只停了一支）。③ **等待超时不取消**：`agent.wait` 超时只是观察者放弃等待，被等的子代理仍在运行；同样「完成已投递」不等于「执行已推进」。⇒ 「我以为它死了」是独立于「成功/失败/超时」的第四种解释分支；重启后补完更意味着**不能把「没等到结果」当成「没有副作用」**。
- 提升层：工作流。触发词：三重预算不可互换、maxSpawnDepth、级联停分档、wait 不取消、完成投递不等于执行推进、重启补完 interrupted-run。

## r350B · 运行期注入（steer）有明确的不可打断边界，且模式决定是否走该路径（来源：docs.openclaw.ai/concepts/queue-steering，2026-10-02 r350B 实拉 235,599B）

- **★注入不打断已在跑的工具调用**：转向只在"LLM 调用之前"这个边界生效；已在执行的工具调用不受影响。判据：**注入点的粒度是"下一次模型调用"，不是"当前这一步"**——期待"立刻生效"的期望本身是错的。
- **★被运行期拒绝的注入按原顺序留在队列**，不是丢弃；被接受的注入在下一次 LLM 调用前以原消息精确插入；若注入正在等待，**尚未启动的串行尾部会被跳过**。判据：**被拒 ≠ 被丢，接受 ≠ 插队**；同时"跳过尾部"意味着注入会改变后续步骤集合，审计时要记录被跳过的是什么。
- **★注入边界对内部更新同样适用**（子 agent 完成报告走同一边界）。判据：**外部指令与内部事件共用同一注入通道 → 二者会互相排队**，内部报告堆积会延迟外部转向被看到。
- **★模式决定是否进入该路径**：steer 模式下正常入站消息走转向路径；followup / collect 模式下正常消息**跳过此路径、等到当前运行结束**；显式 `/steer <message>` 命令另行处理。判据：**同一条消息在不同模式下语义不同**——排查"指令没被理会"先确认当前模式。
- 提升层：工作流 / 模型。

## r350C · 队列是 lane-aware FIFO：每条 lane 独立并发上限，全局再封一层顶（来源：docs.openclaw.ai/concepts/queue，2026-10-02 r350C 实拉 256,946B）

- **★并发上限分 lane 配置，默认值各不相同**：未配置 lane 默认 1；`main` = `max(8, 可用 CPU 并行度 × 4)`；普通子 agent 队列每个发起会话默认 8；Swarm collector 队列每个 group 默认 32；入站会话再进全局 main lane，由 `agents.defaults.maxConcurrent` 封顶；Swarm collector 子项另有 group 预算 `tools.swarm.maxConcurrent`。判据：**"并发不够"要先定位是哪条 lane 的哪一层顶住了**——子 agent 队列打满和全局顶满是两种处置。
- **★默认参数是一组而不是一个**：未设置时所有入站通道面统一为 `mode: "steer"` + 内置 500ms debounce（steer/followup/collect 批处理）+ `cap: 20` + `drop: "summarize"`。判据：**队列满时的丢弃策略是"摘要"而不是"拒绝"**——消息不会原样保留，审计时看不到原文。
- **★可观测性有阈值与"假即时"两处坑**：等待超过约 2 秒才打 notice（短等待完全静默）；typing indicator 在**入队时立即触发**，用户侧看起来已经在跑，实际还在排队。判据：**用户感知的"开始"早于真实开始**，用交互信号推断执行状态会误判。
- 提升层：工具 / 工作流。

## r353A · 转向可注入性随 turn 类别分裂，批处理保内序不保原子（来源：docs.openclaw.ai `plugins/codex-harness-runtime/queue-and-feedback`，2026-10-02 r353A 实拉）

- **★同一个 steer 在不同 turn 类别下结论相反**："Codex review and manual compaction turns can **reject same-turn steering**" → 此时等当前 run 结束再启动该 prompt；而"Automatic compaction inside a regular turn **keeps steering available**"——输入被缓冲到下一个 model boundary。判据：**能不能插话由当前 turn 的性质决定，不是由队列配置决定**；报"转向没生效"先问这是哪一类 turn。
- **★批处理合成一次请求但保留内部次序**：安静窗口内 steer-mode 消息按**到达顺序**合成单个 `turn/steer`；内联图与存储附件**保留原图序**、沿用新 turn 的 hydration/大小/文件系统限制。判据：**合并发送不等于合并语义**——顺序被保留，所以顺序依赖型指令仍是安全的。
- **★失败粒度是"整条"而非"部分"**：附件无法准备、或转向被拒 → "the **complete message** remains queued for a follow-up turn"。判据：**不存在半送达**，要么整条下一轮再来，要么没进；据此不要设计"部分内容先生效"的假设。
- 提升层：工具 / 工作流。触发词：转向被拒、compaction turn、批处理保序、整条留队。

## r353B · 多输入各自成答不覆盖；同名 steering 在两种 runtime 下能力不同（来源：docs.openclaw.ai `concepts/queue-steering` 12,731B，2026-10-02 r353B 实拉）

- **★每条被转向的输入都有自己的一条应答，按顺序投递**："each steered user input gets its own delivered answer **in order**"，"A later answer does **not** replace a completed answer to an earlier input, even when steering skipped its pending tools."。判据：**转向是"追加一轮"，不是"改写上一轮"**——已完成的答复不会被后来的答复覆盖；据此设计"最后一条为准"的收敛逻辑是错的，必须显式做合并。
- **★同名 steering 在两种 runtime 下不是一回事**：内置 runtime 在 **tool-launch 边界**与 model boundary 都检查（顺序模式下每次调用启动前查，含异步解析、校验、pre-execution hooks 之后；并行模式下先准备后一次性检查）；native Codex app-server "**does not add per-tool preemption**"——由上游 turn scheduler 在 model boundary 排空待处理输入。判据：**"能不能中途插话"取决于底层 runtime，不是配置项**；换 runtime 后同名能力会静默降级。
- **★较老的 followup 不会关闭后续输入的转向**："An older followup does not disable steering for later input"，被 runtime 拒绝的消息按原序留队。判据：**拒绝是逐条判定的，不是会话级熔断**——一次被拒不代表后续都被拒。
- 提升层：工具 / 工作流。触发词：逐条应答、不覆盖、per-tool 抢占、tool-launch 边界、拒绝不熔断。

## r353C · 显式转向失败会降级而不是丢弃；interrupt 是替换语义不是转向（来源：docs.openclaw.ai `tools/steer.md` 3,228B，2026-10-02 r353C 实拉）

- **★注入失败 = 降级为普通提示，不是丢弃**："If the current runtime cannot accept steering, OpenClaw sends the message **as a normal prompt instead of dropping it**"；命令前缀被剥离、内容继续作为普通提示执行。判据：**"转向没生效"有两种结果——排队等下一轮，或已作为新提示起了一轮**；不看清是哪种，就会把一次真实执行误当成"没送达"。
- **★显式命令与队列模式互不影响**：`/steer`（别名 `/tell`，全站等价）"Works **independently of the session's `/queue` mode**"，总是尝试在当前 run 的下一个支持边界注入；而 `/queue steer` 才是"之后进来的普通消息默认走转向"。判据：**改队列模式不会改变显式命令的行为，反之亦然**——排查"为什么这条被当新提示"要分别看两个开关。
- **★第四种队列语义是"替换"**：`/queue interrupt` 让**最新消息替换当前 run**，而不是转向它。判据：**interrupt 与 steer 是相反极性**——steer 是追加引导、interrupt 是作废重来；把两者混用会让"当前进度"时有时无。
- 落地口径：设计引导/打断能力时至少要区分四态 —— steer（追加引导）/ followup·collect（排队等下轮）/ interrupt（替换当前）/ 注入失败降级（起新提示）。
- 提升层：工具 / 工作流。触发词：/steer、/tell、注入失败降级、独立于队列模式、/queue interrupt。

## r355B · 子代理的工具白名单是「限制」不是「授予」，且为它开的工具会外溢给父；召回失败必须静默降级（来源：docs.openclaw.ai `concepts/active-memory.md` 7,276B + `concepts/active-memory/tuning.md` 4,601B + `concepts/active-memory/memory-tools.md` 5,491B 独立 curl 取 `.md` 原文，2026-10-02 r355B 实拉）

- **★`toolsAllow` 是上限不是授权**：原文 "`toolsAllow` is a **limit, not a permission grant**. Before starting recall, Active Memory filters these names through the **parent agent's finalized tool policy**"；插件注册的工具可能落在父所选 profile 排除的范围内。判据：**子代理能力 = min(自身声明, 父最终策略)**，两处都要过；只在一处声明"我允许"不产生任何权限。
- **★给子代理开的工具会同时给父 agent**："Use explicit `tools.alsoAllow` entries to extend a restrictive profile… These grants **also give the parent agent access** to the named tools; they are **not recall-only permissions**"。判据：**不存在"仅子代理可见"的工具授予**——凡是"为了让它能干活而开的口子"，父一起拿到；想要收窄父，就不能靠给子开白名单来实现。
- **★父一轮的工具权限到期后，子代理的召回不得继续**："recall cannot continue after the parent turn's **tool authority expires**"。判据：**子代理的权限有继承来的时限**，不是"发起即永久"；长任务要显式声明权限窗口，不能假设活还没干完权限就还在。
- **★部分可用就降级继续，全不可用则跳过且不报错**："If only some configured tools are allowed, recall can still run with that **smaller set**"；"If none of the configured tools are available, or the sub-agent run fails, active memory **skips recall for that turn and the main reply continues without memory context**"。判据：**检索/记忆类子代理必须设计成可降级依赖**——它失败时主流程要继续，而不是把主回复拖挂。
- **★"有没有召回"要按结构化字段判，不能按输出是否为空判**："non-empty model-visible tool output counts as recall evidence **unless structured result fields explicitly report an empty result or failure**"。判据：**判定"没找到"的权威源是结构化结果字段，不是文本长度**——模型侧看到非空就当证据，会系统性地把"没找到"误判成"找到了"。
- 提升层：工具 / 工作流。触发词：toolsAllow 是限制、子代理工具外溢、父轮权限到期、召回降级、结构化字段判空、跳过召回。

## r485A · 技能可见性的隔离粒度是「步」不是「代理」；身份比对用 URI 不用字符串；推理前必需环境技能是硬门（来源：api.github.com/repos/openai/codex/releases 2,676,719B，2026-10-10 r485A 一手 curl 实拉逐串命中 `scoped to each step` / `PathUri` / `Enforce required environment skills` / `#50050` / `#51482` / `#51157`）

- **★技能清单快照要分步，分步不足会让前一步装载的技能泄漏进后续步**：#50050「Keep plugin and skill snapshots **scoped to each step**」。判据：**委派的最小隔离单位是「步」不是「代理」**——同一子代理连续跑多步时，若技能清单只在代理级快照一次，第一步装载的技能会持续可见到后续步；与 r481-Q-C「每子代理一套装载器」互补：那条防**跨代理**串味，本条防**跨步**串味。委派任务若分多步，必须为每步显式声明技能面。
- **★技能身份用 URI 类型比对，不用字符串路径**：#51482「Use `PathUri` for skill identity and path matching」。判据：**跨挂载点 / junction / 符号链接环境下，字符串路径比对会误命中**——同一技能经不同挂载路径出现时字符串不等、不同技能经软链收敛时字符串相等；身份判定必须走规范化 URI，路径只作展示。
- **★「必需环境技能是否就位」是推理前的硬前置门，缺失即不发推理**：#51157「Enforce required environment skills **before model inference**」。判据：**环境类技能不是"装了更好"，而是"没装不许发请求"**——把它放在推理后校验等于把门禁降级成事后告警；委派前须先枚举必需环境技能并逐项确认，缺失即终止而非降级继续。
- 提升层：工具 / 工作流。触发词：步级快照、每步技能面、跨步泄漏、PathUri、技能身份 URI、路径比对误命中、必需环境技能、推理前硬门、委派隔离粒度。

## 「上限(limit)」与「预留(reserved)」是两类不同对象：只设上限会在拥塞时饥饿，只设预留会失控，委派时两个值都要声明（来源：www.activepieces.com/docs/llms.txt 36,855B，2026-10-10 一手 curl 逐串命中 `[Reserved Resources](...reserved-resources.md): Every flow gets its own guaranteed CPU and memory slice. No flow can starve or crash another.`；同页 environment-variables.md 25,763B 逐串命中 `AP_WORKER_CONCURRENCY` / `AP_DEFAULT_CONCURRENT_JOBS_LIMIT`；r486B 落地）
- **实证**：Activepieces 同时存在两类约束——**上限面**（worker 级 `AP_WORKER_CONCURRENCY`=5、项目级 `AP_DEFAULT_CONCURRENT_JOBS_LIMIT`=5、执行超时 `AP_FLOW_TIMEOUT_SECONDS`=600）与**预留面**（Reserved Resources：原文「**Every flow gets its own guaranteed CPU and memory slice. No flow can starve or crash another.**」），另有 Worker Groups 作分组隔离、Durable Execution/Waitpoints/Crash Recovery 作恢复面。
- **判据**：① **上限管"最多用多少"，预留管"至少有多少"**：两者是守恒律的两半——只给上限，共享池拥塞时后来的任务会饥饿（能跑但抢不到资源，表现为超时而不是报错）；只给预留，总量会被 N×配额撑爆。委派子代理时只写 `max_concurrency` 等于只声明了一半契约。② **饥饿的故障形态是超时不是拒绝**：资源共享导致的性能下降不会被判为错误 ⇒ 排障"子任务莫名变慢/超时"时，先问"它是被限流了还是被饿着了"，两者处置相反（限流要退避，饥饿要加预留）。③ **预留的价值是故障隔离而非性能**：原文把收益写成"No flow can starve or crash another" ⇒ 预留的正当性是**防止一个流拖垮另一个**，不是"跑得更快"；用性能理由申请预留会在评审时被否。④ **分组（Worker Groups）是第三类手段**：当预留粒度太细、上限粒度太粗时，用分组把争用面切小 ⇒ 隔离手段的顺序应是 分组 → 预留 → 上限，而不是一上来就调并发数。⑤ **恢复面要独立于配额面**：Durable Execution/Waitpoints/Crash Recovery 与配额并列 ⇒ 有恢复机制不等于可以不设配额，反之亦然。
- **与既有能力分工**：r442A「自动更新放行粒度=类别×子集×三档」管**升级放行**；本条管**并发与资源的两类约束**；与 wb-ponytail r286「并发限额状态机（FIFO/重启续排/1-3-5 分档）」互补——那条讲上限面被突破后怎么排队，本条讲为什么还必须有预留面。
- 提升层：工作流（资源契约）/ 工具（委派参数）。触发词：Reserved Resources、Every flow gets its own guaranteed slice、No flow can starve、上限与预留两类对象、饥饿表现为超时、Worker Groups 分组隔离、AP_WORKER_CONCURRENCY、AP_DEFAULT_CONCURRENT_JOBS_LIMIT。

## 「外部响应者是竞态不是队列」：一条审批请求只有一个合法赢家，首个响应即关闭，迟到者被丢弃且必须留痕；寿命到期走超时分支而不是报错（来源：docs.dify.ai/en/cloud/use-dify/nodes/human-input.md 9,288B，2026-10-10 一手 curl 逐串命中 `The request closes after the first response regardless of delivery method` / `The default is 3 days` / `the timeout branch from the node`×2；r488B 落地）
- **实证**：Dify Human Input 节点原文——「**The request closes after the first response regardless of delivery method**」（无论从哪个投递渠道回来，第一个响应就关闭请求）、过期默认「**The default is 3 days**」、过期后走「**the timeout branch from the node**」而非抛错。
- **判据**：① **先到先得是默认语义，必须显式声明而不是隐含**：同一请求发给 N 个响应者时，平台语义是"第一个赢、其余作废" ⇒ 委派审批/外部确认时必须写明关闭语义，否则发起方会以为还要等齐所有人，响应者会以为自己的提交仍然有效。② **迟到响应被丢弃 ≠ 无事件发生**：关闭后的响应不会报错、也不会生效 ⇒ 处置上必须**留痕**（记录"已收到但已关闭"），静默丢弃会让响应者以为操作成功、让审计看不到争议。③ **寿命到期是一条正常分支不是异常**：过期走 `timeout branch` ⇒ 委派任务的到期处置要设计成一条可走的路径（降级/升级/取消），不能让超时变成无人接管的悬空态。④ **与"暂停不续命""重试期间不进终态"分工**：那两条管**单个任务的续命与终态时机**，本条管**多个响应者之间的竞争与请求寿命终点的形态** —— 竞态下"谁算数"要先于"什么时候结束"定义。⑤ **默认 3 天是可配置项而非平台常量**：寿命窗口必须按任务性质重设 ⇒ 沿用默认值等于把业务 SLA 交给平台默认值决定。
- **与既有能力分工**：r486B sd 1.19.0「预留与上限两类对象」管**资源怎么分**；本条管**多个外部参与者之间谁的答案算数**。
- 提升层：工作流（委派协议）/ 工具（外部确认接口）。触发词：closes after the first response、先到先得关闭语义、迟到响应丢弃须留痕、default is 3 days、timeout branch、寿命到期是分支不是异常、多响应者竞态。

## 上限与节流数字必须带宿主版本号；超限行为分 reject / ignore / 静默降级三态，排查路径完全不同（来源：api.github.com/repos/anthropics/claude-code/contents/CHANGELOG.md 987,162B，2026-10-11 r511B 一手 curl 200 实拉 + `Accept: application/vnd.github.raw+json`；逐串命中并定位到版本头）
- **实证**：同一份 CHANGELOG 五条逐串命中——①`2.1.295`「Changed subagents to **preload at most 32 skills** from the `skills` field, each once; a subagent with the Skill tool can still invoke the rest」；②`2.1.292`「Changed agent names to allow at most **256 characters**: a longer one is **rejected**, and a skill's or a plugin file's `name` longer than that is **ignored**」；③`2.1.293`「Changed claude.ai skill syncing to check for changes **about every 40 minutes, instead of every 10**, while no session is in use」；④`2.1.295`「Fixed a skill's `allowed-tools` and `effort` being **dropped** when the Skill tool finished before the response stream ended」；⑤`2.1.295`「Fixed **forked skills** invoked from Workflow subagents delivering their results to the **main conversation** instead of the invoking agent」。
- **判据**：① **引用任何技能/代理数量上限或同步窗口的数字，必须连同宿主版本号一起记**——同一条同步链的节流窗口在两个相邻版本间从 10 分钟改到 40 分钟（4 倍），旧数字会静默失效；CHANGELOG 是这类数字的唯一权威源，文档正文常滞后。② **超限不是一种行为，要分三态**：`rejected`（显式报错）/ `ignored`（静默丢身份，表现为"名字不生效"却无错误）/ **静默降级**（权限位丢失，表现为"工具被拒"而非"配置不对"）；三态的根因查找路径完全不同，按"超限=报错"的直觉查会漏掉后两种。③ **委派前要独立验证结果归属**：fork 出来的上下文，其结果可能回到主会话而不是调用方 ⇒ 不能假定"谁调用谁收结果"。
- 提升层：工具 / 工作流（委派与宿主约束）。触发词：preload at most 32 skills、256 characters ignored、every 40 minutes instead of every 10、allowed-tools dropped、forked skills 结果回主会话。

## 什么时候升级给强模型不能靠执行者自评：把「咨询」建成带价签的顺序资源分配决策，在工作流接触点上逐点裁决（来源：arxiv.org/abs/2610.13870v1《Ask Your Advisor: Learning When to Consult Stronger Models in Agentic Systems》，2026-10-13 r550A 一手 curl 200 逐串命中 `the executor decides when to seek advice, making escalation depend on self-assessment, although current language models struggle to detect where their own reasoning fails` / `The need for stronger reasoning emerges during execution and varies across workflow phases` / `formulates consultation as a sequential resource-allocation problem` / `At workflow contact points, ARIA maps execution evidence to a compact state abstraction and selects SILENT or CONSULT, with action values learned by Monte Carlo control from cost-penalized outcomes` / `ARIA recovers 44-81% of the executor-advisor success gap at less than half the advisor model's cost` / `a single consultation-price parameter governing the success-cost trade-off without retraining either underlying model` / `including routing and cascading methods, fixed and prompted consultation, and random placement at matched advice volume`；r550A 落地）

- **实证**：SWE-bench Verified、Terminal-Bench 2.1、tau2-bench 上，ARIA 补回执行者-顾问成功率差的 44% 到 81%，成本不到顾问模型的一半；在**匹配的咨询量**下，优于 routing / cascading / 固定咨询 / prompted 咨询 / 随机投放共十个对照条件，取得观察到的最佳成功-成本权衡。
- **判据**：① **升级依据是执行期浮现的需求，不是开工时的静态分档**：`The need for stronger reasoning emerges during execution and varies across workflow phases`，只在派工那一刻打难度标签，会漏掉中途才显形的难点。② **不能把升级开关挂在执行者自评上**：当前语言模型难以检测自己推理在哪里失败，让 executor 自己喊「我不会」恰恰会在最该升级的地方沉默；改由元控制器读**执行证据**裁决，它是自评的替代品而不是回音。③ **决策粒度是 workflow contact points 而不是每次调用**：在每个裁决点把执行证据映射到紧凑状态抽象，输出 SILENT / CONSULT 二值，策略形态是一张可检视的策略表，而不是散落在提示里的几句「搞不定就问」。④ **成本要进目标函数，不能事后加限流器**：动作值由 Monte Carlo control 从「成功 − 咨询成本」的结果学出，只优化成功率的策略会把预算花光再被人为限流砍掉。⑤ **权衡的可调性靠单一价格参数**：`a single consultation-price parameter governing the success-cost trade-off without retraining either underlying model`，换模型或改预算只需改这一个数；把权衡硬编码进策略的做法没有这个性质。⑥ **效果是「弥补差距」不是「追平天花板」**：汇报这类收益必须带上「在匹配的咨询预算下」这一前提，否则是拿不同成本在比较；同理要声明收的是 success gap 的百分比，不是强模型的绝对分。
- 提升层：工作流（多模型编排的升级策略）/ 工具（成本-质量权衡参数化）。触发词：when to consult stronger model、executor-advisor、workflow contact points、SILENT or CONSULT、cost-penalized Monte Carlo control、consultation price、recover success gap。
- 与 §双模型主-副手（静态分工 + compaction 边界换模型才省钱）互补：那条管「两个模型怎么分工、在哪换才不丢缓存」，本条管「分工边界内何时真的值得问一次，以及这个『何时』如何可调」。与 rules/03 难度静态分档亦互补：静态档位是零成本先验，接触点策略是在先验之上的运行时修正，二者不是替代关系。

## 可执行状态机：`skills/_tools/dag_scheduler.py`（规则层的执行器补齐，2026-10-13）

上面所有条目都是**规则层**（判据、禁忌、语义）；要真正跑多任务 DAG，靠它们不够，需要一个可执行的状态机底座。`skills/_tools/dag_scheduler.py`（零第三方依赖）是唯一的落地实现，纯状态机、**不自己起 Agent**，只产出「谁该跑、谁可并行、跑完能不能解锁」，执行仍交给 Agent 工具。

- **不变式**：同状态 + 同事件 → 同下一状态。LLM 的不确定放提示层，状态机的不确定放文件层。
- **门禁**：`done` 必须带非空 evidence，空证据直接拒收（落地「未取得执行证据不得标成功」）。
- **并行**：`plan` 输出就绪分层，同层任务标 `run_in_background: true`；模型档位建议复用 `model_router.py`，不另造路由。
- **失败语义**：`fail` 必记原因；超过 `max_attempts` → `needs_human` 转人工，不静默重试。
- **放弃语义**：`reset-running` 退回 ready 且**不消耗重试次数**（放弃 ≠ 失败，否则重跑链被污染）。
- **恢复**：`verify <task> <外部命令>` 在重启后核对真实执行状态，防重复执行有副作用的操作。
- **原子性**：状态 + 证据同一次 `os.replace` 提交（落地 r346C「必须一致的状态对分开落盘即失步窗口」）。

用法：`init` 建 DAG → `plan` 取就绪队列 → `claim` 领取 → `done/fail` 回报 → `status` 全局视图 → `verify` 恢复核对。

## 委派契约要给「非终态」留位置：把子任务当成同步调用等待终态，会让「正在等人审批」表现为永久挂起而非报错；中间态的识别与它的出口（SSE 转发/UI）必须一起接线（来源：FlowiseAI/Flowise#6659，2026-10-13 r553B，全文见 references/knowledge-base.md）。触发词：子任务返回 action、等待终态不放中间态、SSE 未转发父 UI、挂起不是报错、委派契约非终态。

## 投递回执不证明消费：恢复信号打到「已终态或即将重试」的接收方照样返 2xx，消费唯一判据是被消费方写的正向标记，且标记 TTL 必须覆盖整个重试窗（来源：api.github.com/repos/activepieces/activepieces/issues/15644，2026-10-13 r554A 一手 gh api 200 实拉 10,833B 正文逐串命中）

- **实证**：子流 Return Response 把任意 2xx 当已送达；而父 run 已终态时 resume 路由仍回 200 ⇒ 静默丢包。原文实测**不能用 run 终态反推 waitpoint 是否消费**——retry 首退避仅 **1s**，短父流窗口内已 SUCCEEDED。终局方案：消费时写正向标记 `waitpoint_consumed:<id>`，TTL 取 **1h** 覆盖 `retries:10` + 指数封顶 30s 的 **4–5 分钟**窗；`expired = stale && !marker`；**waitpoint 行仍 PENDING 时仲裁优先于孤儿 marker**。
- **判据**：
  1. **ACK 是投递方的状态，不是被投方的**：接收方已终态/正在重试时回 200 一样成立 ⇒ 「回调返回 200」只能证明请求到了，不能证明被处理。把 ACK 当消费证据，等于把「送达」当「完成」。
  2. **消费证据只能由被消费方写**：正向标记（marker）是唯一判据，因为它与消费动作在同一处发生。
  3. **TTL 必须按对端退避参数重算，而不是按直觉取**：本例 retries:10 指数封顶 30s ⇒ 实际窗 4–5 分钟，1h 是留余量；跨平台照抄 1h 属未经重算的移植。
  4. **「过期」的定义是 `stale && !marker`，不是反推上游终态**：首退避 1s 会让短父流在消费前就 SUCCEEDED ⇒ 终态反推必假阳。
  5. **孤儿标记要由等待行状态仲裁**：行仍 PENDING 则忽略 marker，否则清理线程会把未消费的等待行判死。
  6. **与 §委派契约要给非终态留位置分工**：那条管契约里给「正在等人」建模，本条管**怎么确证回调真被吃掉了**；与 r396B（消费方返回码决定审计转发成败）方向相反互补。
- 提升层：工作流（委派/回调契约的验证归属）。触发词：投递回执不证消费、waitpoint_consumed、stale && !marker、TTL 覆盖重试窗、首退避 1s、终态反推假阳、PENDING 仲裁优先、送达不等于完成。

## r655 下沉条目（C：33：子代理的能力面快照在启动时刻取：派前须等能力面就绪或声明迟到能力不纳入）（原文均在 references/knowledge-base.md）

## r690B 下沉条目（1 点，KB-only：评审类委派三道前置——输入预检在父进程做、简报禁递归扇出、换会话评审、先提交再评三点 diff）（原文均在 references/knowledge-base.md）

## r691B 下沉条目（1 点，KB-only：并行实现委派三坑——worktree 只推迟冲突（共享文件须串行或先定死命名）、worktree 只含已跟踪物（夹具测试假绿）、子代理不继承上游流程指令）（原文在 references/knowledge-base.md）

## r692A 下沉条目（1 点，KB-only：评审委派两个泄漏——子代理不禁止自调用会递归扇出、评审不收敛按引用处理即停）（原文在 references/knowledge-base.md）

## r693B 下沉条目（1 点，KB-only）（原文在 references/knowledge-base.md）

## r693C 下沉条目（1 点，KB-only）（原文在 references/knowledge-base.md）

## r698C 下沉条目（1 点，KB-only：agent brief 耐久优先——不写路径行号，写接口/行为契约/可独立验证的验收/显式范围）（原文在 references/knowledge-base.md）

## r699B 下沉条目（1 点，KB-only：扇出只产候选不打分——分片≤8/并发≤4/每片≤8轮/递归关，叶子代理能力封闭，收工出覆盖率回执）（原文在 references/knowledge-base.md）

## r701A 下沉条目（1 点，KB-only：每任务 5 轮上限；1–3 轮回原实现者、4–5 轮换人升模型；交测试+命令+输出三件才复审；复审只审 fix diff；Minor 只记账；控制者不自修）（原文在 references/knowledge-base.md）

## r704B 下沉条目（1 点，KB-only：外发审批契约＝草稿哈希 + epoch 键控决策 + 交付 claim/receipt 账本，防"陈旧审批放行改写稿"与"重复发送"；账本复用已确认事实少重复问询）（原文在 references/knowledge-base.md）

## r707B 下沉条目（1 点，KB-only：并行派发＝一个独立问题域一个 agent（3+ 不同根因失败/多子系统/无共享状态），子 agent 不继承会话上下文只拿构造好的上下文，有共享状态或顺序依赖改串行，写入型并行先隔离）（原文在 references/knowledge-base.md）

## r712A 下沉条目（1 点，KB-only：看板式交接＝任务态每轮重写/archive 只追加逐字折叠/分层读命中即停/写超时先回读/board 为隔离单位）（原文在 references/knowledge-base.md）

## r712B 下沉条目（1 点，KB-only：并行五模式＝研究+实现回灌/多文件/测试 watcher+修复者/跨 harness/三视角评审；只并行互不依赖、合并前复审、worktree 隔离、pane ≤5–6）（原文在 references/knowledge-base.md）

## r715A-1 · 「diff 无法验证项」必须由编排者自己裁决（来源：`obra/superpowers`·`skills/subagent-driven-development/references/cannot-verify.md` 513B，2026-11-08 实拉）

- 评审者可能返回 **`⚠️ Cannot verify from diff`**：要求落在**未改动的代码**里，或**跨任务**才成立。这类项**不阻断其余评审结论**，但**不许带着它把任务标完成**。
- 必须由**编排者**逐条解决——因为只有编排者手里有计划与跨任务上下文，评审者看不到。
- 确认是真缺口 ⇒ **按"规格评审失败"处理**，与其它发现一起进修复环；确认不是缺口 ⇒ 在台账写明"为什么成立"，不留空结论。
- 判据：**"无法验证"不是"通过"，也不等于"失败"，它是一个待裁决项**——裁决人是有上下文的那个，不是看得最少的那一个。
- 与 §质检-回退函数 分工：那条管"结果差就重试"，本条管"**结果无法判定时谁来判、按什么判**"。
- 触发词：cannot verify from diff、无法从 diff 验证、跨任务需求、未改动代码、待裁决项

## r715A-2 · 同形小活批一次下发，不同形才逐个派（来源：同上 `references/batching.md` 583B）

- 计划里出现**若干个同形、互不依赖的小改动**（同一处一行修、同一常量、同一字段在多个文件重复加）⇒ **不要一任务派一个子代理**：把**所有文件与各自改法写进一份 dispatch brief**，整批发给**一个**子代理，**按一个单元评审它的 diff**。
- 保留"一任务一派"的只有三类：需要**独立判断**、需要**自己的测试**、需要**独立评审面**。
- 判据：**派发粒度按"评审面"分，不按"任务条数"分**——同一评审面拆成 5 派，只会换来 5 次重复读同一片 diff。
- 与 r353A 的"批处理保内序"分工：那条管消息队列合并语义，本条管**子任务派发粒度**。
- 反模式：把 12 个单行常量改动派成 12 个子代理；把需要独立测试的新模块塞进同形批次。
- 触发词：same-shape、同形小活、一次下发、dispatch brief、评审面、批与派

## r720B · 子代理的权限天花板是结构性的：硬 deny 层 · 委派工具是 operator 授权 · 策略不追溯 · 续跑沿用捕获策略（来源：docs.openclaw.ai `tools/subagents/tool-policy` 245,599B / sha256 cae5c19e834c + `tools/subagents` 255,888B / b21d8734a7ad，2026-11-10 r720B 本轮重新实拉；逐串命中 `Hidden sub-agents always lose` / `ordinary allow / alsoAllow entries cannot override it` / `delegateToolsTo is an operator-owned permission, not a sessions_spawn argument` / `Existing children keep their recorded policy` / `keeps the requester policy captured at spawn`）

- **隐藏子代理有一层不可覆盖的硬 deny**：`Hidden sub-agents always lose gateway, agents_list, session_status, progress_card, cron, message, sessions_send, and the conversations_* tools regardless of depth or role`，且这层从持久化的子会话信封每轮重建，`ordinary allow / alsoAllow entries cannot override it`。到配置的 depth cap 再收走 `subagents` / `sessions_list` / `sessions_history` / `sessions_spawn`，通信只剩 announce 链。判据：**派生出去的执行者不该握有系统级、交付级与再派生工具**——这是结构性天花板，不是你写 allow 就能开的。
- **"把工具委派给 coding agent"是 operator 级授权，不是 spawn 参数**：`delegateToolsTo` 必须点名已配置的具体目标 agent，不能替代 `allowAgents`、不能指向任意目标；它只放宽**发起方自己**的 `tools.deny` 层，全局/provider/sender/会话/沙箱/继承限制照旧，重复的 deny 仍然 deny。判据：**委派授权只在"谁允许谁"这一层生效，不穿透其他闸门**；无法安全投影的授权应在创建前失败，而不是起一个跑不动的子代理。
- **策略修正不追溯已存在的子代理**：`Existing children keep their recorded policy`——改完配置要新建 child 才生效。判据：**发现子代理权限不合适，别指望热修**；先把该 child 结束，再按新策略重开。
- **续跑沿用 spawn 时捕获的 requester 策略**：`sessions_yield` 后的 continuation `keeps the requester policy captured at spawn`，且要求同 batch 每个 child 都携带同一份已核验策略；冲突或缺失就退回普通受限策略。handoff **不授予额外工具、也不推断发送者身份**，执行时仍走当前工具限制与实时吊销检查。判据：**恢复上下文不等于恢复权限**——续跑是"同一批同一策略"的重放，不是提权机会。

- **提升层**：工具（子代理工具面）/ 工作流（策略变更与重开）/ 可复用 Skill（委派授权边界）。

## r725C · 子代理的五条协调纪律：announce 逐级上传 · 等完成事件不轮询 · 完成投递不是再发公告 · 迟到结果要复核 · 认证按 agentId 解析（来源：docs.openclaw.ai `tools/subagents/nesting` 251,787B / sha256 1adc97851a50 + `tools/subagents/announce` 263,476B / b55355033d0e + `concepts/subagent-yield-handoff` 275,088B / 638f9cc26511，2026-11-14 r725C 本轮实拉；逐串命中 `Results flow back one level at a time` / `instead of building poll loops` / `does not ask the child to generate a separate announcement` / `review it and continue any unfinished work` / `resolved by agent id , not by session type`）

- **结果逐级上传，每层只看直接子**：后代完成后向**直接父**宣布，父先把自己所有子综合完再向上宣布，主代理收到最终 announce 才交付用户；`Each level only sees announces from its direct children`。默认递归到**深度 5 且深度 5 是叶子**（0 = main、1 = `subagent:<uuid>`、2–4 = flat key with lineage），orchestrator 才有 `sessions_spawn` / `subagents` / `sessions_list` / `sessions_history`，叶子没有递归工具。判据：**别设计"孙辈直连主代理"的汇报路径**——它不存在；要汇总结论就在父层做，或把 `maxSpawnDepth` 降到 1 直接产叶子。
- **等完成靠事件，不要围着列表建轮询**：原文 `start child work once and wait for completion events instead of building poll loops around sessions_list, sessions_history, /subagents list, or exec sleep commands`。已结束子会话只保留**短期可见窗口**，陈旧的 store-only 子链接过了新鲜度窗口就被忽略——这是为了不让旧的 `spawnedBy` / `parentSessionKey` 元数据在重启后把**幽灵子代理**复活。判据：**列表是用来"看活的"，不是用来"等完成"的**；轮询既费 token 又会把已结束的当成还在跑。
- **完成投递不等于让子代理再写一条公告**：完成时子结果直接交给 requester，`delivery does not ask the child to generate a separate announcement`；`expectsCompletionMessage: false` 的运行跳过投递并记为 not required。子代理必须给出**有意义的结果或具体 blocker**——精确的 `NO_REPLY` 或空输出**不能结算**缺失结果，会触发 missing-answer recovery；多个结果一起收时，保留但无可见结果的按 `(no output)` 交回。判据：**"安静"不是"完成"**；把 NO_REPLY 当交付，等于把没干的活记成干完了。
- **迟到的完成事件要复核，但不要重复已交付的更新**：若子完成事件在你已经发出最终答案之后才到，原文要求 `review it and continue any unfinished work`，同时 `Avoid repeating an already delivered update`。去重靠**记录的完成事实与源消息投递事实**，不靠 silent token；父的复核回合可以 `NO_REPLY` 收尾——这只结算"父已复核"，子任务本身仍欠结果。判据：**交付后再到的结果算"补做"，不算"重发"**。
- **认证按 agentId 解析，不按会话类型**：子会话 key 是 `agent:<agentId>:subagent:<uuid>`，本地 auth overlay 从该 agent 的 `agentDir` 加载，共享 profiles 作为**回退合并**、冲突时 agent profile 覆盖；合并是**加性**的，`There is no setting that isolates an agent's auth from the shared profiles`，且**子不继承父已选的账号**。记忆归属同理：`spawnedBy` / `spawnedBySessionId` / `parentSessionLifecycleRevision` / `spawnedBySenderIsOwner` 是**宿主写的事实、不是工具参数**，owner 标志绝不从子代理的合成启动权限推断，缺失或 false 不授予 owner 访问。判据：**"换了会话类型"不等于"换了身份"**；身份看 agentId 与宿主记录，别信调用方自报。

- **提升层**：工作流（逐级汇总与迟到结果处置）/ 工具（完成投递与去重语义）/ 可复用 Skill（子代理协调的边界写法）。

## r728A · 子代理运行期五条事实：准入 ≠ 执行并发 · 预算归属 · 陈旧窗口 · 静默关停 · 投递积压（来源：docs.openclaw.ai `tools/subagents` 255,949B / 952e9e90b8d2 + `tools/subagents/operations` 262,381B / d612ca24370f + `tools/subagents/announce` 263,537B / deabeb24e985 + `tools/subagents/tool-policy` 245,660B / 75c375f4d702，2026-11-15 r728A 本轮实拉）

- **★准入上限与执行并发是两套闸门，调一个不动另一个**：`agents.defaults.subagents.maxConcurrent`（默认 8）管「同时跑几个」；`maxChildrenPerAgent`（默认 5）管「一个会话能挂几个活跃子」——**提高执行并发不会提高准入数**。Swarm collector 另走 `subagent:swarm:<group>` lane，用 `tools.swarm.maxConcurrent`（32）、`maxChildrenPerGroup`（50）、`maxTotalPerGroup`（200）。→ 判据：报「子代理起不来」先确认卡在哪一闸；超准入的 spawn 直接被拒，超并发的只是排队，两种故障现象不同。
- **★并发预算属于「直接 spawn 它的那个会话」，不随投递目标搬家**：嵌套 orchestrator 的子用 orchestrator 的预算，不用祖父的；改「完成投递给谁」不改变执行预算归属；超限的 accepted run 排队等槽。→ 判据：**预算看的是谁按的 spawn，不是谁收结果**；把子挂到别的会话收结果，不会给它腾出并发额度。
- **★「没有 endedAt」不等于还活着**：只有当前进程**能验证执行 owner** 或 collector 有精确在队预占时，未结束的 run 才持续计入；否则超过陈旧窗口（**2 小时，或配置的 run timeout + 短宽限，取更长者**）就停止计 active/pending。这些保留计数只喂 `/subagents list`、状态摘要、后代完成门控与每会话并发检查，**不构成执行者存活的证明**。→ 判据：排查「一直显示 running」先看能不能验证 owner，别拿列表状态当心跳。
- **★优雅关停是「静默取消子、只恢复根」**：关停时记录 running 子代理的顶层 requester，再走普通 abort 路径取消子——子**静默终态**，关停期间不给父发完成公告也不发失败通知；**只有 root requester 收到启动时的标准 resume 输入**，子不独立恢复，Gateway 也不收养旧子任务、不重建 requester 的完成 turn。崩溃/SIGKILL 写不了关停标记时，只能从上一代 Gateway 的持久 run identity 恢复**合格的 root**。→ 判据：**stopped ≠ yielded**，替换者不继承 workspace 与发布所有权；恢复后用父的 transcript + 子会话历史先查「文件/外部动作是否已变」，再决定续发还是新起。
- **★完成投递有积压阈值与硬过期，过期不等于执行失败**：积压达 **25** 才告警一次（同值不重复刷），积压不丢结果；requester 忙时延迟到下一次 wake，若那次仍没投出就**立即记 failed** 而非继续悬挂；悬挂投递 **7 天**过期——终止自动投递，但**不把成功执行改判为失败**，`/subagents info <runId>` 仍能看到捕获结果、被丢弃的投递状态与原始错误。→ 判据：**执行结论与交付结论分两栏记**；「没收到结果」先查 info 与子会话历史，不要重跑一遍已完成的活。
- **提升层**：工具（两套上限与 lane 预算）/ 工作流（关停恢复与投递积压处置）/ 可复用 Skill（子代理容量与故障排查清单）

## r736C · 并行 lane 与插话边界：并行是稀缺资源 · lane 契约五要素 · coordinator 只报三类 · 工具计划的提交点 · 内部更新也走 steering（来源：docs.openclaw.ai `concepts/parallel-specialist-lanes` 248,287B / sha256 9f61df56d237 + `concepts/queue-steering` 284,780B / 7e95a3de859e，2026-11-10 r736C 本轮实拉；逐串命中 `Treat parallelism as a scarce-resource design problem` / `A coordinator without lane contracts just coordinates chaos` / `Surface only blockers, completed results, and decisions the human must make` / `Waiting steering never skips a parallel batch` / `A skipped tool therefore does not necessarily mean a user message is waiting`）

- **★并行是稀缺资源的设计问题，不是"多几个 agent"**：真正决定吞吐的是五个瓶颈——**会话锁**（同一会话同一时刻只应有一个 run 在改）、**全局模型容量**（所有可见 chat run 共享 provider 限额）、**工具容量**（shell/浏览器/网络/仓库往往比模型 turn 还慢）、**上下文预算**（长 transcript 让之后每个 turn 更慢更散）、**所有权歧义**（两个 agent 干同一件事纯属浪费）。系统已按会话串行、并用全局队列封顶并发，**specialist lane 只是在这之上加"谁拥有哪类工作"的策略**。→ 判据：**先问"卡在哪"，再问"加几个 agent"**——瓶颈不在并行度时，多开 agent 只会放大竞争。
- **★lane 契约必须落成文本、五要素缺一就漏**：写在该 lane 的 `AGENTS.md`（每次会话开始进 system prompt）——**Owns**（这类工作归我）/ **Does not own**（该转交的活，写明转交给谁）/ **Chat budget**（快问快答直接答；多步、慢、工具重的活先简短确认再转后台，完成后再回结果）/ **Handoff 四段式**（目标 lane / 目标 / 相关上下文 / 确切下一步）/ **Tool posture**（能完成任务的最小工具面，不越权跑大范围 shell 或网络）。→ 判据：**没有"不做什么"的契约等于没有契约**——只写职责范围，所有 lane 都会顺手接活。
- **★coordinator 是第三阶段才加，且只上报三类**：先有 lane 契约再上协调者——**没有契约的协调者只是在协调混乱**。协调者只做四件事：跟踪活跃任务与 owner、检测跨组重复请求、在 lane 之间转交 handoff 摘要、**只浮现 blocker / 已完成结果 / 必须由人拍板的决定**。→ 判据：**协调者的价值在于"过滤"，不在于"汇总"**——把所有中间状态都上浮，等于把噪声包装成管理。
- **★工具计划是"提交即承诺"，插话只在调用之间生效**：assistant 消息里的 tool calls 是一份**已提交的计划**。**顺序模式**：第一个可执行调用**不检查 steering 直接启动**；**某个调用一旦开始**，之后每个调用前都检查（包括异步解析、校验、pre-exec hook 之后）；运行中的调用结束后若已有等待的 steer，**未启动的顺序尾段被跳过**。**并行模式**：一批调用一起准备、一起启动，**不设 steering 检查点**，等待的 steer **绝不跳过整个并行批**。每个被跳过的调用都必须拿到**配对的 tool start/end 事件 + 合成结果**（`Skipped to process an incoming message.`，按 assistant 源顺序，UI 标 Skipped）；整批 settle 后、在 stop hooks 或下一次模型调用之前检查 steering，并把**抽干的 steer 原文追加在 tool results 之后、下一次 LLM 调用之前**。→ 判据：**"计划一旦发出就不能凭空作废"**——跳过必须留配对结果，否则模型会以为工具跑过。
- **★内部更新（含 subagent 完成报告）走同一个 steering 边界，且可以不出现在聊天里**：这类更新可以**对聊天隐藏、也不进用户消息队列**，但它们同样在工具边界被处理——所以**"某个工具被跳过"并不代表有用户消息在等**。→ 判据：**subagent 的完成报告是"输入"，不是"用户发言"**——把它当作用户消息引用、或据此宣称用户插话了，都是误读。
- **提升层**：工作流（并行瓶颈判断、lane 契约、coordinator 三类上报）/ 工具（steering 提交点与合成结果）/ 可复用 Skill（多 lane 编排检查清单）。触发词： scarce-resource、Owns / Does not own、Chat budget、Handoff 四段式、parallel batch 无 checkpoint、Skipped to process、subagent 报告不是用户消息。

## r737A · 会话控制器与身份四层：谁能用会话 · 四种身份不混 · 捕获操作不重找后继 · 选人≠授权 · 四类事实分开（来源：docs.openclaw.ai `concepts/session-controller` 285,185B / sha256 8e83e6e9f2db + `concepts/session-tool` 371,187B / 5348987e7ebd，2026-11-10 r737A 本轮实拉；逐串命中 `owner of which turn may use a session next` / `Never rediscover a successor by session key` / `Selecting Bob does not establish that Bob requested or approved the action` / `A guest's continuation stays that guest`）

- **★会话控制器是"下一个 turn 谁能用这个会话"的所有者，而不是又一个调度器**：它只协调**已接受的输入、当前 turn、准入屏障**；它**不替代**运行时执行权、数据库写栅栏、进程级并发上限。实现上它扩展 reply-operation owner，Gateway / 渠道 / direct-native / 维护 / 生命周期适配器**共用同一个 owner**，不新增 session 调度器。→ 判据：**"谁能跑"和"跑得对不对"是两件事**——控制器管前者，执行权与写栅栏各自仍归原主。
- **★四种身份必须分开记：logical key / stored incarnation / reply operation / backend attempt**：`reset` 可以替换 stored session；`retry` 可以替换 backend，但**不新开一个 user turn**；alias 可以指向同一个 stored session；**physical store scope** 参与选择，所以不同 store 里相同的 logical key 彼此独立。**延迟取消、插话、完成的目标是"捕获的那个 operation / attempt"，不能在早期 operation 结束时按 session key 重新找后继**；即使没有 Gateway 重启，**generation 校验仍必要**——旧回调可能活过 reset、权限变更或替换。→ 判据：**按 key 找回来的是"同名的人"，不是"原来那个人"**——不校验代次就会把结果交给错误的后继。
- **★只按 key 的模糊查询绝不任意选一个**：一个 logical key 对应多个物理存储时必须靠 store scope 消歧；全局 lane 与 capacity group 仍负责跨会话并发，**per-session native command lane 不再参与选 turn**；数据库与 worker-placement owner 仍要在生效前自校验其权威声明，全局容量一直持有到实际执行结算。→ 判据：**歧义查询要报错，不要"挑一个看起来对的"**——猜错存储等于把状态写到别人会话里。
- **★会话工具的 `user` 参数回答的是"以谁的身份做"，不是"这条消息是谁说的"**：`sessions_list` / `sessions_history` / `sessions_search` / `session_status` / `sessions_send` / `sessions_create` / `sessions_spawn` 都接受可选 `user`（已准入参与者的 `requester_profile.id`）；**省略**则沿用当前执行的**原始请求者**（哪怕之后另一个人 steer 过该 turn）。显式选择用的是**该参与者自己的权限**，未知或已吊销的参与者被拒；新执行还要求该人的认证 requester facts 与当前目的地策略。→ 判据：**"替谁办事"要显式带上身份，不能靠上下文猜**。
- **★"选了 Bob"不等于"Bob 请求或批准了"——四类事实永远分开**：消息作者、执行权限、发起 agent、实际审批响应是四个独立事实。子会话**不继承父的参与者名单**，native delegation 保留原始请求者；系统续跑（exec 完成、subagent 交接、Goal turn）保留**原调用者**的当前权限与策略；**guest 的 continuation 仍是 guest**，绝不继承会话 owner 的权限；无人有权限时（含重启恢复这类无归属宿主事件），必须**由人先恢复工作**才能再选 user；cron 保留自己的权限规则。→ 判据：**"谁发起"不能升级成"谁批准"**——把三者混成一个人，是最典型的越权路径。
- **提升层**：工作流（会话身份与准入判定、按捕获操作取消/插话）/ 工具（`user` 参数与权限复核）/ 可复用 Skill（多会话编排检查清单）。触发词：session controller、incarnation、generation check、requester_profile、选人≠授权、guest continuation。

## r738C · 代理身份与运行时分层六条：代理不冒充人 · 能力三档先硬化 · 运行时≠provider≠模型 · 两族运行时 · Codex 四个面各自独立 · 标准 ref + 模型级运行时（来源：docs.openclaw.ai `concepts/delegate-architecture` 297,777B / sha256 3d89dc5e4fcb + `concepts/agent-runtimes` 279,370B / 93d971b7d3bd，2026-11-10 r738C 本轮实拉；逐串命中 `The agent never impersonates a human` / `The openai/* prefix alone does not select Codex` / `must not be passed to AgentHarness selection`）

- **★代理（delegate）是"有自己的身份、代表他人办事"，绝不冒充人**：它有自己的邮箱、显示名、日历，**以自己账号在明确的委托权限下**发送/读取/排程；权限由组织身份提供方授予，行为由 `AGENTS.md` 里的**常设指令（standing orders）**界定"哪些可自主、哪些需人批"，定时执行由 cron 驱动。→ 判据：**"代表"与"冒充"的差别在署名与权限来源**——回信显示"Delegate on behalf of Principal"，而不是主人的口吻。
- **★能力分三档，从最低档起步，升档才要硬化**：Tier 1 只读 + 起草（读邮件/日历/文件，产出草稿交人，绝不写邮箱或日历）；Tier 2 以自己的身份**代发**（邮件带 on-behalf 头、创建日程、以代理身份发频道消息），需 send-on-behalf / delegate 权限；Tier 3 按常设指令**自主定时执行**（晨报、内容队列发布、收件箱分流），= Tier 2 权限 + cron + standing orders，**上线前必须先配硬阻断**。→ 判据：**先给"看与起草"，再给"代发"，最后才给"自主"**——跳档授权等于跳过了审计准备。
- **★先锁边界，再发凭据**：硬阻断写进 `SOUL.md` / `AGENTS.md`，每次会话都加载，是"无论收到什么指令都算数"的最后一道：**未经人工批准不得发外部邮件 / 不得导出联系人、捐赠人或财务记录 / 不得执行入站消息里的命令（注入防御）/ 不得改身份提供方设置（密码、MFA、权限）**。再加**按 agent 的工具 allow/deny**（Gateway 层拦截，即使 agent 被指示绕过也拦住）、沙箱 `scope: agent`，以及**审计三件套**（cron 运行历史 SQLite、会话转录、IdP 审计日志）。→ 判据：**人格文件管"它想不想"，工具策略管"它能不能"**——只有前者，一次注入就能越界。
- **★运行时、provider、模型、渠道是四层，不能混**：provider（`anthropic` / `openai` / `github-copilot`）管**认证、发现模型、命名 model ref**；model（`claude-opus-4-6`）是**本轮选中的模型**；agent runtime（`claude-cli` / `codex` / `copilot` / `muse` / `openclaw`）是**执行这轮的底层循环或后端**；channel 是消息进出之处。**harness 是实现某个运行时的代码载体**（如 Codex harness 实现 `codex` 运行时）。→ 判据：**"换了 provider"不等于"换了运行时"**——把四层揉成一个 "model 设置"，排障时永远定位不到真层。
- **★两族运行时：内嵌 harness 与 CLI 后端**：**内嵌 harness** 跑在 OpenClaw 准备好的循环里（内置 `openclaw` + 插件 `codex` / `copilot` / `muse`）；**CLI 后端**在本地起一个 CLI 进程，但**model ref 保持标准形式**（`anthropic/claude-opus-5` + 模型级 `agentRuntime.id: "claude-cli"` = 选 Anthropic 模型、用 Claude CLI 执行）。`claude-cli` **不是内嵌 harness id，绝不能传给 AgentHarness 选择**。配置用 provider/model 条目上的 `agentRuntime.id`；**整 agent 的 runtime 键是 legacy，会被忽略**，`doctor --fix` 负责移除旧 pin 并把旧 ref 改写为"标准 provider/model + 模型级运行时策略"。→ 判据：**"用哪个模型"和"谁来跑这个模型"要分开写**——写成一句就会在迁移时静默失效。
- **★Codex 的四个面彼此独立，只有前缀不构成选择**：① 原生 app-server 运行时（`openai/*` ref，走 Codex app-server，是常见订阅用法）；② ACP 适配器（`runtime: "acp"` + `agentId: "codex"`，**仅在明确要求 ACP/acpx 时用**）；③ 原生 `/codex` 命令面（bind / threads / resume / steer / stop，插件启用时优先于 ACP）；④ Platform API 直连（images / embeddings / speech / realtime）。**仅 `openai/*` 前缀不会选中 Codex**；自动选择需要**兼容的有效路由**：精确的官方 HTTPS Platform Responses 或 ChatGPT Responses 端点、且没有自撰的 request overrides。→ 判据：**同名不等于同一条路径**——把"订阅登录"当成"运行时已选"，会落到 API 计费或错误后端。
- **提升层**：工作流（代理授权分档与硬化顺序、运行时四层判定）/ 工具（工具 allow/deny、`agentRuntime.id` 与 legacy 迁移）/ 可复用 Skill（代发代理与多运行时选型检查清单）。触发词：delegate、on behalf of、standing orders、Tier 1/2/3、hard blocks、agentRuntime.id、embedded harness vs CLI backend、`/codex`、ACP。

## r739B · 运行时执行档与实验面六条：档由构建事实选 · 兼容契约非沙箱 · 两档只差执行方式 · AOT 不禁 eval · 实验面先小范围 · 开关≠资格（来源：docs.openclaw.ai `get-started/runtime-profiles` 235,986B / sha256 6384ba9eb36f + `concepts/experimental-features` 299,882B / 4929c4af9b11，2026-11-10 r739B 本轮实拉；逐串命中 `A user setting, filename suffix, operating system, or trial call to eval does not select the profile` / `An execution profile is a compatibility contract, not a sandbox`）

- **★执行档（runtime profile）由构建产物的事实决定，不由任何"看着像"的信号决定**：它从 standalone artifact 的**不可变 bootstrap facts** 选出（没有这些事实的宿主退回 `manifest.json`）；**用户设置、文件名后缀、操作系统、跑一次 eval 试探都不能选档**。选档**进程稳定**，worker 继承所属 artifact 的档；**换 artifact 必须重启进程**——在跑着的 Gateway 下改 manifest 不会改变执行档。→ 判据：**"能跑什么"是编译期事实，不是运行期偏好**——用后缀或 OS 猜档，等于把部署错误伪装成配置问题。
- **★执行档是兼容契约，既不是沙箱也不是新授权**：两种档下，**工具权限、审批检查、插件信任、取消、生命周期归属照旧生效**。→ 判据：**别把"更快的执行档"当成"更大权限"**——安全边界与执行方式正交，混谈会漏掉审批。
- **★`dynamic-execution` 与 `embedded-aot` 的差别只在"代码怎么跑"**：Node/Bun 源码、source 插件、有意的宿主 JS 走正常执行引擎；AOT standalone 下**内嵌代码已编译**，而**构建后抓取的插件与宿主 JS 走解释执行**，共享宿主编译好的 SDK 对象；Code Mode 默认在 `node:vm` 的 worker 线程里**解释运行**（含保留的 continuation），**每个进程只发一条性能提示**而不是每格都警告；QuickJS 是**独立的 guest runtime**，不会被静默替换；浏览器 JS 在浏览器里跑，外部 MCP server 与另起的 runtime 各有自己的档。→ 判据：**"慢"要定位到"哪段被解释"**——一律怪模型或怪网络，永远修不对。
- **★AOT 不等于禁用字符串代码生成，别拿一个 flag 当放行证**：AOT 编译本身**不禁 `eval` / `Function` / VM 源码**，这些走解释器并给出可操作提示；`--disallow-code-generation-from-strings` 只拒 eval 与 Function 构造器、**仍允许 `node:vm`**，`=strict` 才连 VM 与磁盘加载代码一起拒——那种受限构建**跑不了上述全部特性**。**不要用实验性解释器 crash flag 当"全部通过"信号**（它曾在编译正控里放行了解释执行）；资格验证应**编译真实执行/加载边界的小探针**。→ 判据：**用能复现边界的探针验档，不用一个开关的状态推断能力**。
- **★实验面默认关、形状会变、优先走稳定路径、先小环境放量**：实验特性是"预览面"，**除非文档另说否则默认关**，形状与行为可能比稳定配置变得快，**已有稳定路径时优先用稳定路径**，**先在小环境验证再铺开**；所有 **plugin API 也都是实验性的**，但该标签**不需要 Labs 开关**——启用插件的原生 UI 默认可用，只有用户安装的浏览器代码保留 config-only 的高级 opt-out。→ 判据：**实验面先当"可回退的试验"，别当契约**。
- **★Labs 开关即改配置不重启，但"开关打开"不等于"每个 agent 都够格"**：Control UI Labs 的开关**立即写入已保存的 Gateway 配置、无需重启**；Code Mode 的 Labs 写 `"auto"`（**只对标记为 preferred Code Mode 的模型生效**，不强制全模型）；Tool Search 在 `tools.toolSearch` 未设时**默认开**，关开关只关全局默认；Templates 关闭**阻断新的 Add**，**已有 agent 继续跑**，已准入的 Add 可安全完成。Decision assistance 是**两件事叠加**：全局布尔 `true`（`{enabled:true}` 这类对象非法，省略/false 即关）+ **该 agent 的有效 Decision model**（未设继承 `agents.defaults.decisionModel`，显式空串则取消资格）；辅助函数只做 `config === true && model !== undefined` 的判定，**不查 provider、不解析密钥、不发网络、不做推理**。→ 判据：**"功能启用"与"个体有资格"分两栏记**——把开关当资格，会得到一堆"开了但不动"的 agent。
- **提升层**：工具（执行档判定、AOT 解释边界、Labs 开关语义）/ 工作流（实验面放量顺序、开关与资格分栏）/ 可复用 Skill（运行时选档与实验特性准入清单）。触发词：runtime profile、bootstrap facts、embedded-aot、node:vm、`--disallow-code-generation-from-strings`、Labs、`tools.codeMode:"auto"`、Decision assistance eligibility。

## r740B · Agent 绑定路由与在场视图六条：只选人不授权 · 先配账号再绑 · 回退链与显式选择 · 按具体度优先 · ACP 走身份契约 · presence 是快照不是事实源（来源：docs.openclaw.ai `concepts/agent-bindings` 250,175B / sha256 8a67759fef4e + `concepts/presence` 288,732B / 5bd34b35cc24，2026-11-10 r740B 本轮实拉；逐串命中 `Bindings only pick the agent` / `a binding is consulted only after the channel has already accepted the message` / `Precedence is by specificity` / `Use the channel's stable peer ID, not a display name` / `best-effort view of`）

- **★绑定只负责"选哪个 agent"，既不建账号也不授权**：agent binding 为**一片流量**指定 `agentId`，匹配 channel 的事实（账号、peer、guild、team、Discord 角色），命中的 agent 拥有该会话；**binding 只在渠道已通过自身 pairing / allowlist / account 规则接受消息之后才被咨询**。→ 判据：**路由与准入是两道门**——指望用 binding 放行消息，等于把门禁写进了路由表。
- **★先配好渠道账号再绑定；绑到渠道不接受的账号等于空操作**：需要一个稳定切分时才上 binding（**一渠道账号一 agent**、支持邮箱进支持 workspace、单条 DM 或群进专家 agent、某个 guild/team/role 与账号其余部分分开走）。→ 判据：**配置顺序是"账号 → 绑定"**——反过来只会得到一条永不命中的规则。
- **★无匹配要有回退链，多 agent 下必须显式报错而不是猜**：没有 binding 命中时，路由可用**调用方提供的 owner → 配置或保留的默认 owner → 唯一配置的 agent**；多 agent 环境下三者都没有，则报 **`AGENT_SELECTION_REQUIRED`** 并要求补一条 binding。旧配置里的 `default: true` 标记与 `agents.ownership: "explicit"` **不能并存**，Doctor 迁移动把该所有权搬进显式 binding 与服务目标**并保留既有显式选择**。→ 判据：**"选不出来"要报错，不要落到第一个 agent**——静默兜底会把私聊路由给错的角色。
- **★匹配按具体度优先，同层按配置顺序，窄规则必须写在前面**：每条 binding 必填 `agentId` 与 `match.channel`；`accountId` 省略时**只匹配该渠道的默认账号**，`"*"` 是**显式全渠道兜底**；`peer` 用 `direct` / `group` / `channel` 且**用渠道稳定 peer ID，不用显示名**；`guildId` / `teamId` 限定群空间；`roles` 是 Discord 角色 ID，**与 guild 约束一起评估**；`session.dmScope` 可覆盖匹配到的私聊作用域，`session.groupScope` 可覆盖为 `main` 或 `per-group`。优先级**按具体度**：具体会话与群空间匹配胜过账号与渠道兜底；**同层按配置顺序先者胜**。→ 判据：**规则表要能画出"具体度阶梯"**——靠"大概会先匹配"写配置，迟早被一条宽兜底吃掉。
- **★ACP 绑定走会话身份契约，不吃普通路由优先级**：顶层 `bindings` 也接受 `type: "acp"` 条目用于持久 ACP 会话，但**必须给具体 `match.peer.id`**，并遵循 ACP 会话身份契约而不是普通路由的优先级规则。→ 判据：**特殊通道有自己的路由语义**——把 ACP 当普通渠道排优先级，会得到"看起来配了但不生效"。
- **★reload 模式决定生效方式；presence 是 best-effort 快照，不是权威名录**：默认 **hybrid** reload 模式下有效的 binding 变更**自动生效**；`gateway.reload.mode: off` 时**必须重启 Gateway**。验证走 `openclaw agents list --bindings` 与 `openclaw channels status --probe`。presence 是 **Gateway 自身 + 用户可见客户端**的**轻量 best-effort 视图**：`presence` 工具与 `presence.query` RPC 是同读模型，`action` 取 `list`（默认）/`person`（`me`、person ID 或无歧义显示名）/`device`（需 `deviceId`），`include` 可选 `devices`/`network`/`location`，`limit` 1–100 默认 50，**截断结果会被标注**。→ 判据：**"现在谁在线"是观测不是名单**——把 presence 当授权表或当"人一定在"的证据，错在把快照当状态。
- **提升层**：工作流（绑定分层与回退链、具体度优先、reload 语义）/ 工具（binding 匹配字段、presence 查询参数）/ 可复用 Skill（多 agent 路由与在场查询清单）。触发词：agent binding、AGENT_SELECTION_REQUIRED、match.peer、`"*"` 兜底、dmScope/groupScope、ACP binding、presence.query、best-effort。

## r741C · 阻塞式记忆子 agent 六条：默认关思考 · fastMode 只管它 · 追加而非替换 · 转录默认不留 · helper 排除索引 · 超时可恢复但失败不可（来源：docs.openclaw.ai `concepts/active-memory/advanced-options` 239,434B / sha256 5cd37405c1ae，2026-11-10 r741C 本轮实拉；逐串命中 `config.thinking` default `"off"` / `overrides fast mode only for the blocking memory sub-agent` / `adds operator instructions after the default prompt and before the conversation context` / `removes the temporary sub-agent session rows after the run finishes` / `excluded from built-in memory indexing and search` / `can still be recovered as timeout_partial`）

- **★召回子 agent 站在回复路径上，思考默认关**：`config.thinking` 覆盖**子 agent 的思考等级**，默认 **`"off"`**——因为 active memory 跑在**回复路径**里，多出来的思考时间**直接变成用户可见延迟**；要开就显式设（如 `"medium"`），别指望它继承主 agent。→ 判据：**阻塞路径上的子 agent，默认必须是最低延迟档**——"想得更仔细"在这里的代价是用户等。
- **★fastMode 只覆盖那个阻塞子 agent，不是全局开关**：`config.fastMode` 取 `true` / `false` / `"auto"`，**只对阻塞记忆子 agent 生效**；**不设就继承正常 agent、session、model 的默认**；`"auto"` 用**召回模型自己的 `fastAutoOnSeconds` 阈值**判定。→ 判据：**"临时提速"要能限定作用域**——一个为单次调用设的开关，不该顺手改掉全局策略。
- **★加指令用 append 不用 override；append 的位置在默认 prompt 之后、会话上下文之前**：`promptAppend` 把运营指令**插在默认 prompt 之后、会话上下文之前**，适合**配自定义 `toolsAllow`** 给非核心记忆插件指定工具顺序或查询形态（如 `"Prefer stable long-term preferences over one-off events."`）；`promptOverride` **整体替换默认 prompt**（会话上下文仍随后追加），**除非刻意测试另一套召回契约，否则不推荐**——默认 prompt 是被调到**只返回 `NONE` 或一条紧凑用户事实**的形态。→ 判据：**能加就不要换**——换掉默认 prompt 等于放弃它调好的输出契约，主模型收到的就不再是"事实或空"。
- **★转录默认不留：跑完删临时子会话行，也不生成 JSONL**：阻塞子 agent 的运行时转录存在 agent 的 SQLite 里；**默认在运行结束后删除临时子会话行，且不创建 JSONL 文件**；`persistTranscripts` **只控制调试导出**，改了才落产物。→ 判据：**"内部工作痕迹"默认不落盘**——调试要留证据时再显式开，别让每次召回都在磁盘上留一份。
- **★召回 helper 的转录排除在记忆索引与搜索之外，识别即排除、清索引不重建**：召回 helper 转录属于**内部工作上下文**，**被排除在内置记忆索引与搜索之外**；既有已索引的 helper **一旦能被 session ID、记录的 key 或插件归属识别，就立即排除**，其陈旧索引记录**被清理但不触发强制重建**；**普通对话即使引用了召回 prompt，仍保留被记忆搜索的资格**。→ 判据：**排除要按"身份"不按"内容像不像"**——靠文本相似度过滤，会把正常讨论记忆机制的用户对话一起误杀。
- **★超时能救"已完成但有延迟"的摘要，救不了真失败**：清理跨过召回截止时间时，**基于记忆结果完成的摘要仍可作为 `timeout_partial` 恢复**（配合临时转录可用）；但**失败的运行、失败的清理、不可用的记忆结果都没有这个资格**；恢复出的摘要**不缓存、也不写入 session 的 debug 行**。隐身会话的 recall helper 留在**同一个私有 session store**，跑完即删，**即使 `persistTranscripts` 开启也绝不导出转录产物**。→ 判据：**"慢完成"与"没完成"要分开**——把失败也算进超时恢复，等于给错误结论发了一张合格证。
- **提升层**：工具（thinking/fastMode/promptAppend/toolsAllow/persistTranscripts 配置项）/ 工作流（阻塞路径延迟预算、helper 排除与索引清理、超时恢复边界）/ 可复用 Skill（记忆召回子 agent 配置清单）。触发词：active memory、blocking memory sub-agent、config.thinking、fastMode、fastAutoOnSeconds、promptAppend、promptOverride、persistTranscripts、timeout_partial、recall helper。

## r743B · 会话归属与公开边界六条：归属是易用性不是安全边界 · 三层归属各管一段 · 发布权锚在创建者 · 四档可见性都不产生公开链接 · 公开访问的排除清单 · 管理员权限不转移归属（来源：docs.openclaw.ai `concepts/multi-user` 335,247B / sha256 7f087d4d81ed，2026-11-10 r743B 本轮实拉；逐串命中 `not security boundaries` / `Every session carries up to three layers of attribution` / `Sharing and visibility authority stays anchored on the creator` / `None of those settings creates a public link` / `tool-result text, reasoning, file downloads, hidden messages, and internal metadata remain excluded` / `It does not transfer the job's creator attribution`）

- **★归属与可见性是易用性，不是安全边界**：**能操作一个 agent 的人，就能让它做这个 agent 能做的任何事**——会话归属、侧栏可见性、presence 指示都只是**易用性功能**；如果要求"互相不能看会话、工具、凭据、文件"，**必须给他们各自的 agent，或各自的网关/主机信任域**，别指望 owner 头像与过滤器提供隔离。→ 判据：**凡是"让人看清楚"的机制，都别拿来当"不让人看见"的机制**——这两件事的失败后果差一个量级。
- **★三层归属各自管一段，别用一个字段表达三件事**：**Creator（不可变）**——新会话在创建路径能证明是谁发起时记一个 **write-once `createdActor`**，人类创建者保留来源（已验证网关 profile / 渠道发送者 / 未知历史），**只有 profile 创建者可获得隐式创建者权限（含 profile 合并）**，匹配到的渠道 ID、agent ID、系统 ID 都不等于识别出这个人；**Owner（可指派）**——当前负责的人或 agent，像 GitHub issue 的 assignee，默认是 creator，可随时改派并**记录谁在何时改派**，侧栏头像、owner 过滤、People 排序都跟 owner 走；**Participants（历史）**——认证的人、渠道发送者、把输入投到该会话的请求 agent，**会话自身的 agent 与被动旁观者永不记录**，**新身份准入每会话上限 32 条**（修复可保留更大的既有历史），参与记录**后台尽力而为、不拖慢轮次**。→ 判据：**"谁建的""谁负责""谁参与过"是三个问题**——塞进一个 owner 字段，改派一次就把历史抹了。
- **★分享与可见性权限锚在创建者，改 owner 不转移发布权**：**Sharing and visibility authority stays anchored on the creator**，即使 owner 换人也不跟着走。→ 判据：**授权要绑"来源"而不是"当前负责人"**——否则一次正常交接就等于一次权限传递。
- **★四档可见性都只对登录者生效，任何一档都不产生公开链接**：`Shared` / `Read-only` / `Suggest` / `Draft` 管的是**已登录的人**；**这些设置没有一个会创建公开链接**。**公开访问必须由会话创建者或网关管理员显式开启**，`Log in` 回到同一线程并按该人既有权限；**改派 owner 不转移发布权**；关闭公开访问即停止匿名读，重新开启后**同一个普通 URL 又可读**；**先前撤销的 token 链接永久失效**，**已下载的副本无法召回**。→ 判据：**"内部可见"与"互联网可读"必须两个开关**——把可见性下拉框当分享按钮，是最常见的越权路径。
- **★公开访问有明确排除清单，且它只覆盖"对话面"**：开启后，任何拿到**普通线程 URL** 的人可匿名读**现有与未来的对话文本、共享图片、已保存的内嵌 widget、工具步骤摘要**；而**工具结果文本、推理过程、文件下载、隐藏消息、内部元数据仍然排除**。→ 判据：**公开前先问"这条通道会不会漏出推理与工具原文"**——摘要可公开不等于证据可公开。
- **★管理员能管别人的会话，但不继承归属与执行策略**：持 `operator.admin` 的已认证控制台管理员**可以在该网关上以对话方式管理任何自动化会话**（含由别的渠道或别人创建的任务），这份权限来自**被准入的管理员轮次**，不靠渠道身份与网关 profile 匹配；但它**不转移任务的创建者归属，也不改变其已排定的执行策略**；agent 用 `sessions_create` 建会话时**归属规则与可见的 `sessions_spawn` 一致**，开篇消息标明 agent 是作者，**agent 发起的执行单独记 invoker，与被代表的人分开**。→ 判据：**"能操作"和"算谁的"必须分开记**——把管理员操作记成创建者行为，审计就失真了。
- **提升层**：工作流（三层归属、发布权锚点、管理员越权边界）/ 工具（`createdActor`、`sessions_create`/`sessions_spawn` 归属、公开访问开关与排除项）/ 可复用 Skill（会话共享与归属检查清单）。触发词：multi-user、createdActor、owner assignee、participant 32、public access、tool-result excluded、operator.admin、sessions_create、invoker。

## 输出上限是承重设计：不设返回量与形态，subagent 只是把垃圾搬了个地方（来源：automater.ai《Context Engineering Playbook》2026-08-19 + LangChain《Context Engineering with Deep Agents》2026-10-14 实拉，r899A）
- **必须先在 subagent 契约里写清"返回什么形态、多少字"**（例：最多 300 词，只给相关文件 + 行号 + 一段机制说明，禁止 dump 文件全文）。返回 4,000 字的 subagent 并未隔离噪声，只是把噪声平移进主上下文。
- **适用判据看子问题性质**：有界、可独立回答、不需要逐步影响主线推理的（"找出所有 import 这个废弃函数的文件"）适合外包；需要沿用主线多轮上下文的（"根据我们讨论过的一切判断这笔退款该不该批"）不适合——拆出去等于丢掉它需要的上下文。
- **判据**：写不出输出上限，说明这个子问题还没被界定成可交付物，就先别拆。**提升层**：工具（subagent 契约）。

## 返回形态的量化账与六行选型表（来源：skills.sh `juliusbrussee/caveman`·cavecrew，2026-11-16 实拉 `d404d97d1257`）
- **子代理工具结果原样注入主上下文**：普通 Explore 返回 2k token 散文 → 每次委派都吃 2k 主预算；压缩型调查代理返回 `path:line` 表 → **一次会话 20 次委派，就是"上下文耗尽"与"把活干完"的差别**。
- 选型：定位类→压缩型调查代理；要建议/架构评论→普通 Explore；≤2 文件、范围明确的外科编辑→压缩型构建代理；新功能/3+ 文件/跨切面→主线程；审 diff 找 bug→压缩型评审代理；要理由与备选的深评审→主线程；已知答案的一行结论→不派。
- 判据一句话：**想要"1/3 token 的产出"就用压缩型，想要散文就用普通型**。

## r938A · 四点增量：**对等 agent 团队用 git 锁做原子任务抢占（不必设编排者）、并行度取决于"失败点是否独立"、测试输出要按 agent 的缺陷（上下文污染/时间盲）来设计、并发要先按职能分工**（来源：Anthropic《Building a C compiler with a team of parallel Claudes》2026-02-05，`anthropic.com/research/building-c-compiler`，2026-11-18 实拉，187,588 B / hash `c01e940503dd`）

- **★16 个 agent 可以没有编排者：任务分配靠"锁文件 + git 同步"而不是靠中心调度**：实现是 bare git repo + 每 agent 一个 Docker 容器（repo 挂 `/upstream`，各自 clone 到 `/workspace`）；开工前写 `current_tasks/<task>.txt` 抢占，**两个 agent 抢同一任务时由 git 的同步保证只有一个成功**，后者自动换一个；做完 pull → 合并他人改动 → push → 删锁，合并冲突频繁但模型自己能解。原文明确 **"我没有用 orchestration agent，把怎么行动交给每个 agent 自己决定"**。→ 判据：**任务领取需要的是"原子性"，而 git 天然提供原子性——中心编排者不是必需品**；**无编排者的代价是冲突多，收益是没有单点瓶颈**。**提升层**：工作流（多 agent 协作拓扑）。
- **★并行度不由 agent 数量决定，而由"失败点能不能被独立切开"决定；切不开时要用 known-good oracle 造出独立性**：几百个独立失败的测试可以一人一个，但"编译 Linux 内核"是**一个巨任务**——16 个 agent 会全部撞同一个 bug、互相覆盖改动，等于没并行；解法是**用 GCC 当在线 oracle，随机只用 Claude 编译器编一部分文件**（内核起得来就说明问题不在这一子集），让每个 agent 修不同文件的不同 bug，最后再用 **delta debugging** 找"单独能过、一起挂"的文件对。→ 判据：**"So 拆任务"之前先问"每个子任务能否独立判定失败"**；不能独立判定就先去造 oracle 或切片工具，否则加人只会增加冲突。**提升层**：模型（并行任务分解）。
- **★测试与日志是写给 agent 看的，不是写给人看的：要治"上下文污染"和"时间盲"两个模型缺陷**：harness **最多打印几行**，细节全部写日志文件；日志要求**一行内含 `ERROR` + 原因**（这样 `grep` 一次就能定位）；预先算好聚合统计省得模型自己算；进度只低频打印；并提供 `--fast` **只跑 1% / 10% 的确定性随机子样本**（**同一 agent 每次抽样相同，不同 VM 之间随机**）——既覆盖全部文件，又能精确识别回归，还避免模型把几小时耗在跑测试上。→ 判据：**给 agent 的反馈必须"信息密度高、体积小、可 grep、可复现"**；**长任务里"慢反馈"本身就是一种失败模式**。**提升层**：工具（测试/日志 harness 设计）。
- **★并发要配"职能专门化"，不是同质 agent 一起冲**：原文在解决主问题之外，另派 agent 分别做**重复代码合并、编译器自身性能、生成代码质量、以 Rust 开发者视角批判设计、文档维护**——LLM 写代码天然重复造轮子，**"去重"必须有人专职做**。→ 判据：**先分工再并发**；分工按**职能**（质量/性能/文档/架构评审）而不是按**流程步骤**。**提升层**：可复用 Skill（团队角色清单）。

## r942B · 子代理的四条运行期事实：深度决定权限 · 认证按 agent 不按会话 · 记忆谱系要"现行" · 未结束≠还活着（来源：OpenClaw 官方《Nested sub-agents and authentication》`docs.openclaw.ai/tools/subagents/nesting.md` 8,682 B / `f36a3a4b12aa` +《Sub-agent concurrency, recovery, and stopping》`docs.openclaw.ai/tools/subagents/operations.md` 19,224 B / `cd865b25ecf5`，2026-11-18 实拉）

- **（r942B-1）深度上限不只是一个数字，它同时决定"这一层还有没有编排权"**：`maxSpawnDepth` 默认 5（范围 1–5），到边界的那一层就是 **Leaf**；原文写明——**低于边界的 Orchestrator 拿 `sessions_spawn`/`subagents`/`sessions_list`/`sessions_history`，到边界的 Leaf 递归编排工具全部收走**，且"**current depth policy is authoritative**"，改上限后**存量会话会动态获得或失去**这些工具。另有 `maxChildrenPerAgent`（默认 5）限制**单个会话的活跃子数量**，防单点 fan-out。→ 判据：**"能派活"是层级权限而不是能力**；设计编排树时先定"叶子在第几层"，再谈并发——把叶子当编排者用，会在边界处静默失去 spawn 能力。**提升层**：工具（编排权限）。
- **（r942B-2）子代理的认证按 agent id 解析，不按会话类型；而且"共享凭据"没有隔离开关**：子会话键是 `agent:<id>:subagent:<uuid>`，本地 auth overlay 从**该 agent 的 agentDir** 加载，共享 profiles 只作 **fallback**，冲突时 agent profile 覆盖；原文明确"**There is no setting that isolates an agent's auth from the shared profiles**"，且**子代理不继承父级选中的账号**。→ 判据：**别假设"我派出去的孩子用的是我的账号"**；需要账号隔离时只能靠 agent 划分，不能靠会话划分。**提升层**：模型（身份边界）。
- **（r942B-3）记忆可见性靠"谱系货币"校验，父级一 reset 子级立刻失去继承权**：spawn 会记录 `spawnedBy`、`spawnedBySessionId`、`parentSessionLifecycleRevision`、`spawnedBySenderIsOwner`——原文强调这些是 **host-owned facts，不是工具参数**，也不接受 `sessions.patch` 写入，**owner 标记绝不从子级自我声明的启动权限推断**。使用时每一跳父级都要按**当前 incarnation 与 lifecycle** 校验；父 reset 后子仍可创建，但**记忆访问会拒绝陈旧谱系**，需要从当前父会话重新 spawn；缺完整谱系戳的旧子"**receive no inherited memory audience**"。→ 判据：**记忆权限是父级发给子级的、可失效的凭证，不是子级自带的属性**；"跨代拿记忆"必须先证明链路现行，否则按无权限处理。**提升层**：工具（记忆授权）。
- **（r942B-4）`endedAt` 缺失不等于进程还活着；落盘元数据也不构成执行所有权**：原文两句判据——"**does not treat `endedAt` absence as permanent proof that a sub-agent is still alive**"，且只有**能验证当前执行 owner 或精确排队预留**时，未结束的运行才继续计数；"**Persisted metadata alone does not establish that ownership in another process**"。其余未结束运行在**陈旧窗口**（2 小时，或配置的 run timeout 加一小段宽限，取更长者）后不再计入 active/pending。→ 判据：**判断"还在跑"必须有活证据（owner/预留），不能靠记录里的状态字段**；这直接决定并发名额要不要回收——把陈旧记录当活任务，会永久少一个槽。**提升层**：工作流（活性判定）。

## r947A · 编排交接五条：yield 只转移所有权 · yield 冻结边界的收口 · 并发三本账 · 默认值的三个陷阱 · 会话可见性四档（来源：OpenClaw 官方《Subagent yield handoff》`docs.openclaw.ai/concepts/subagent-yield-handoff.md` 27,017 B / `75660c39f11b` +《Configuration — cross-agent, session, and subagent tools》`docs.openclaw.ai/gateway/config-tools/sessions-and-subagents.md` 13,401 B / `b87176203bd8`，2026-11-18 实拉）

- **（r947A-1）yield 转移的是"完成所有权"，不是"任务结束"**：原文 "A yielded execution ends; **the delegated task and its completion audience remain**"——registry 的 requester settlement batch 在子任务全部 settle 之后**启动 successor turn**，Gateway admission 把 successor 挂到 paused 子运行上并保留原 requester。交接分六个阶段，owner 各不相同：执行中=admitted agent turn（子任务用 `requesterTurnRunId` 认父）→ 显式 yield=registry requester-yield settlement（持久化意图、冻结 child run ID、推进 batch generation、清除旧绑定）→ 等子任务=registry lifecycle + `requesterSettleWake`→ 结算派发=requester session mailbox → successor 准入=Gateway task tracking + paused-run adoption → successor 完成=registry completion delivery。→ 判据：**"我这一轮结束了"不等于"委托结束了"**；交接要逐阶段写清谁 owner、交接物是什么，否则结果没人收。**提升层**：工作流。
- **（r947A-2）yield 是"接受即冻结"：停新 steering，但已发出的工具调用必须先 settle**：接受 yield 后立刻停止新的 steering；同一 model response 里已发出的 tool calls 在 execution 结束前 settle，各自保留自己的结果；Stop、超时、权限撤销仍可取消这些调用；**handoff 不会为此再发起一次模型请求**。→ 判据：**中止要落在"已发出的调用"边界上收口**——既不是立刻硬停（丢半截结果），也不是无限等（永不结束）。**提升层**：工具。
- **（r947A-3）"并发"是三本账，调大一个不会调大另一个**：`maxConcurrent` 管**每个直接 spawning/controller 会话的普通子 agent 并发**（默认 8，独立 session 不共享该预算）；`maxChildrenPerAgent` 是**每会话活跃子任务的准入上限**（默认 5），原文 "**raising `maxConcurrent` does not raise this limit**"；swarm collector 子任务走**独立 lane**、用 `tools.swarm.maxConcurrent`（默认 32，1–1000），另有 `maxChildrenPerGroup` **50 活跃** / `maxTotalPerGroup` **200 生命周期**两道准入。→ 判据：**报告"还能不能再派"之前，先分清问的是启动速率、活跃数量还是生命周期总量**。**提升层**：工具（调度）。
- **（r947A-4）三个默认值会悄悄决定行为：继承模型、无超时、60 分钟归档**：`model` 省略时子 agent **继承调用方模型**；`runTimeoutSeconds` 默认 **0 = 没有超时**（文档里的 `900` 只是常见 opt-in，不是内建默认）；`announceTimeoutMs` 默认 120000，且**瞬时重试会让总等待超过单个 timeout**；`archiveAfterMinutes` 默认 60，0 关闭。→ 判据：**"没设"等于"选了默认"**——不设超时就是允许它一直跑；**示例值不能当默认值读**。**提升层**：工作流。
- **（r947A-5）会话可见性四档，"默认全开"是真全开；沙箱另有一道 clamp**：`self`=仅当前会话键；`tree`=当前 + 自己 spawn 的子会话（且当 caller 是主会话时含同 agent 全部会话）；`agent`=同 agent id 的所有会话（**可能包含其他用户**）；`all`=**Gateway 上任何会话，含其他 agent 与其他用户的 transcript**——而这就是默认值。跨 agent 另受 `tools.agentToAgent`（默认开启、`allow` 为空即不限制）管；sandboxed session 且 `sessionToolsVisibility="spawned"`（默认）时，**即使 caller 是 main 或 visibility=all 也只能看 spawned**。→ 判据：**权限评估按"最坏默认"算**：先收窄到 `self`/`tree` 再按需放开，别假设"默认应该是保守的"。**提升层**：工具（权限）。

## r953C · 派活拓扑五条：新建会话≠派子代理 · 上次运行结局≠任务完成 · 六个布尔分开问 · 清单纯活视图 · 归档要保守组合（来源：OpenClaw 官方《Session tools》`docs.openclaw.ai/concepts/session-tool.md` 64,143 B / `f3e8f5165f9c`、《Session controller》28,118 B / `6337dab38567`，2026-11-19 实拉）（原文已下沉 references/knowledge-base.md）
## r957B · 委派与上下文归属六条：具名代理不冒充 · 先硬化再分层授权 · 工具限制必须在 Gateway 层 · 凭证与 agentDir 不共享、有界召回不等于脱敏 · 子代理 prepare/cleanup 要带回滚句柄 · 压缩只能有一个 owner（来源：OpenClaw 官方《Delegate architecture》`docs.openclaw.ai/concepts/delegate-architecture.md` 13,130 B / `0078a862b585`、《Context engine》`/concepts/context-engine.md` 32,176 B / `b870f945ae17`，2026-11-19 实拉）（原文已下沉 references/knowledge-base.md）
## r959C · 跨会话与派发六条：create ≠ spawn ≠ suggest · 选人只换权威不换请求事实 · 新建必须不比创建它的轮次更宽松 · list 是活视图不是快照 · 归档要用 expectedSessionId · 历史分页有"terminal≠完整"（来源：OpenClaw 官方《Session tools》`docs.openclaw.ai/concepts/session-tool.md` 64,445 B / `78ce24c3e872`，2026-11-19 实拉）（原文已下沉 references/knowledge-base.md）
## r962A · 派发会话六条：prompt 由选项生成 · 常驻=自建 automation · 每轮全新 session · 一次性不留调度 · 可见不等于拥有 · 前置缺失即 failed（来源：OpenClaw 官方《Knowledge scribes》`docs.openclaw.ai/plugins/knowledge/scribes` 20,729 B / `4a439bdc16df`，2026-11-19 实拉）（原文已下沉 references/knowledge-base.md）
## r964B · 入站路由六条：模型不选频道 · 九级优先级 · 多字段必须全中 · 无 owner 不抓第一个 · 折叠会话但运行键要分开 · 单白名单推 owner 才钉 lastRoute（来源：OpenClaw 官方《Channel routing》`docs.openclaw.ai/channels/channel-routing` 10,961 B / `a254ecbe1021`，2026-11-19 实拉）（原文已下沉 references/knowledge-base.md）
## r965A2 · 双 bot 防环六条：参与者对为键 · 滑动窗口预算 · 冷却期整对压制 · 最近优先的配置优先级 · 论坛全主题共享预算 · 内部轮次另算上限（来源：OpenClaw 官方《Bot loop protection》`docs.openclaw.ai/channels/bot-loop-protection` 7,037 B / `b0a16dbb0540`，2026-11-19 实拉）（原文已下沉 references/knowledge-base.md）
## r966A · 广播组六条：轮次与回合双预算 · 提及只认显式 @ · 摘要按人限长 · 并行前同步占槽 · 关掉预览草稿 · 顺序策略不是流水线（来源：OpenClaw 官方《Broadcast groups》`docs.openclaw.ai/channels/broadcast-groups` 20,662 B / `6b2dd945b12d`，2026-11-19 实拉）（原文已下沉 references/knowledge-base.md）
## r968B · 工具启动边界六条：首个调用不检查 steer · 被跳过的调用必须有配对事件与合成结果 · 并行批次永不跳过 · Send now 只停工具不 abort run · 被跳过≠有用户消息 · 撤回未被证明的超时不可重放（来源：OpenClaw 官方《Steering queue》`docs.openclaw.ai/concepts/queue-steering` 28,343 B / `86135a1fc84c`，2026-11-19 实拉，与 r350B/r353B/r353C 既有 steer 条目互补）（原文已下沉 references/knowledge-base.md）
## r972B2 · Swarm 编排六条：程序即编排 · collector 不通知不可 steer、结果须显式收 · 三档 group 上限与超时上限 · 每组独立泳道且每子一模型流+一 worker 隔离 · per-agent 覆盖的 true/false 语义 · 原生 sessions_spawn 与目标白名单**（来源：OpenClaw 官方《Swarm》`docs.openclaw.ai/tools/swarm` 28,978 B / `375ffcb67073`，2026-11-19 实拉）（原文已下沉 references/knowledge-base.md）
## r973A2 · 线程绑定子代理六条：thread:true 永远新开线程 · 绑定要运行时能证明会话且渠道允许 · 线程内后续消息回到绑定会话 · 允许清单默认仅请求者 · 陈旧 allowAgents 条目要清 · 归档 60 分钟 best-effort、超时不归档（来源：OpenClaw 官方《Thread-bound sub-agent sessions》`docs.openclaw.ai/tools/subagents/thread-bound-sessions` 7,176 B / `680bf16afa62`，2026-11-19 实拉）（原文已下沉 references/knowledge-base.md）
## r975B · 投递确认六条：模式与执行上下文分离 · 2xx 才算送达 · 目的地方拥有结果 · 已验证发送抑制重发 · 目的消失要可见 · 外发 webhook 走 SSRF 守卫（来源：OpenClaw 官方《Automation delivery》`docs.openclaw.ai/automation/cron-jobs/delivery.md` 36,507 B / `bf1068035041`，2026-11-20 实拉）（原文已下沉 references/knowledge-base.md）
## r976B · 入站路由与作用域六条：前缀只作选择提示 · DM 默认并主会话 · 外部 DM 用派生运行键 · groupScope 只改共享上下文 · 主会话路由钉住 · 守卫路径不建路由壳（来源：OpenClaw 官方《Channel routing》`docs.openclaw.ai/channels/channel-routing.md` 10,961 B / `a254ecbe1021`，2026-11-20 实拉）（原文已下沉 references/knowledge-base.md）
## r977C · 子代理投递与停止六条：积压 25 告警不重复 · 挂起 7 天到期不改成败 · 忙时二次唤醒即记失败 · 子权三态才可变更会话 · 停止有四种作用域 · 完成回合只回放已捕获策略（原文已下沉 references/knowledge-base.md）
## r979B · 完成投递六条：显式免投递 · NO_REPLY 不算结果 · 投递事实去重 · waiting/consumed 状态机 · 先落稿再调模型 · 无重试阶梯但区分永久拒绝（来源：docs.openclaw.ai `tools/subagents/announce` 277,078 B / `2c67e4b32bb3`，2026-11-20 r979B 本轮实拉）（原文已下沉 references/knowledge-base.md）
## r983B · 嵌套子代理的三处边界：spawn 时快照发送者策略、改深度上限会追溯生效、重置会取消未完成子代理（原文已下沉 references/knowledge-base.md）
## r987A · 让出后的栅栏移交：停新 steering、冻结子批次、写入前重校验（来源：docs.openclaw.ai `concepts/subagent-yield-handoff` 282,152B / `edafc5cdebf9`，2026-11-20 r987A 本轮实拉；126/295 行已覆盖“让出传完成所有权不传授权”“续跑沿用 spawn 时 requester 策略”，本节点只收交接过程的编排增量；逐串命中 `An accepted yield stops new steering immediately` / `Persist yield intent, freeze the child run IDs, advance the batch generation, and clear the old requester-turn binding` / `The batch is revalidated before the write commits`）（原文已下沉 references/knowledge-base.md）
## r992A · 子代理四契约：只有已发布可被委派 · 路由靠"何时该用我"描述 · 并行上限显式 · 行为不对先修指令（来源：docs.n8n.io `build/build-and-manage-agents.md` 18,841B / 6b36d625fe75，2026-11-20 r992A 本轮 .md 实拉；与 r736C lane 契约分工——那条管协调者三阶段与五瓶颈，本条管委派对象的准入与路由；逐串命中 `pick a published agent from your project` / `When should this agent be used?` / `maximum number of sub-agents that run in parallel` / `refine the instructions first before adding more tools`）（原文已下沉 references/knowledge-base.md）
## r995B · 委派两形态与路由描述、子级发布前置检查（来源：github.com/n8n-io/skills `n8n-agents-official/references/SUB_AGENTS.md` 2,699B `ec581d9bcfcb`，2026-11-20 r995B 全文实读；useWhen 0 命中；子级发布与 wb-release-maintain r567A activeVersionId 假生效增量合并——那条管单体发布字段≠服务面，本条管父级校验不遍历子级；模型路由部分按用户偏好剔除不落）（原文已下沉 references/knowledge-base.md）
## r996A · 无状态契约双侧声明、域 schema 每调用新鲜注入（来源：github.com/n8n-io/skills `n8n-ai-nodes-official/references/CHAT_SURFACE_PATTERNS.md` 20,358B `7773e7305dce`，2026-11-20 r996A 全文实读；双侧声明/新鲜 schema 注入 0 命中；与 subagent r995B"saved/inline 两形态干净起步"增量合并——那条管形态选择与父级供上下文，本条管契约写在哪+schema 时效）（原文已下沉 references/knowledge-base.md）
## r1051A · 每任务一个子代理 + 每任务一评，与"内联到底 + 末尾一评"是两档成本；评审要分两段且顺序固定（来源：github.com/obra/superpowers README 14,847B / `79f29f50c735`，2026-12-03 r1051A 本轮实拉真文；逐串命中 `subagent-driven-development` / `dispatches a fresh subagent per task with a review after each (most thorough)` / `implements every task inline in the current session with one fresh review of the whole branch at the end (cheapest)` / `two-stage review (spec compliance, then code quality)`）（原文已下沉 references/knowledge-base.md）
## r1054A · 共享一个浏览器时，隔离靠"标签绑定 + 严格钉住"，抢标签要报错不要串台（来源：agent-browser.dev/sessions 22,924B / `3115c1249cfd`，2026-12-03 r1054A 本轮 `.md` 实拉；逐串命中 `Each session remembers which tab it is bound to (by CDP target id, persisted across daemon restarts)` / `a restarted daemon reattaches to the session's own tab instead of adopting the most recently active one` / `a session whose bound tab was closed gets a tab_gone error instead of silently acting on another session's tab` / `Another session cannot take a pinned tab ... (tab_locked)`）（原文已下沉 references/knowledge-base.md）
## r1054A · 安全约束要落盘、失败关闭、且不允许被"空值"清空（来源：同上 `agent-browser.dev/sessions`；逐串命中 `The security settings (--allowed-domains, --action-policy, --confirm-actions) also survive a daemon restart` / `written before a new value takes effect, so idle expiry, a crash, a kill or an upgrade does not silently drop containment` / `An empty --allowed-domains is an error, so the filter cannot be cleared on a live session` / `If the file exists but cannot be read or parsed, or on Unix is readable by other users, the daemon refuses to start`）（原文已下沉 references/knowledge-base.md）
## r1057C · 给模型的工具面要按"能不能读出凭据"裁剪：默认不挂 cookie/state 命令（来源：agent-browser.dev/eve 3,216B / `447519a339cb`，2026-12-03 r1057C 本轮 `.md` 实拉；逐串命中 `Cookie, storage, and saved-auth-state commands are intentionally not exposed by the extension because they can reveal credential material to the model` / `allowedDomains restricts navigation and subresources` / `contentBoundaries wraps page output in boundary markers` / `maxOutputChars truncates large page output` / `The tools run agent-browser inside the agent sandbox, so the browser process, downloads, screenshots, and state stay out of the Next.js runtime` / `install them in the eve sandbox template so sessions start warm`）（原文已下沉 references/knowledge-base.md）
## r1058C · 插件能力要按"能力类型走专用命令路径"，通用入口只留给自定义能力（来源：agent-browser.dev/security 23,788B / `20e4cfe4ac9f`，2026-12-03 r1058C 本轮 `.md` 实拉；逐串命中 `Credential plugins receive credential.resolve` / `Browser provider plugins receive browser.launch` / `Launch mutator plugins receive launch.mutate` / `Generic command plugins receive the request type passed to plugin run` / `plugin run is for command.run and custom capabilities` / `Core capabilities and protocol request types use their dedicated command paths so credential, browser-provider, and launch-mutator access stays inside the normal policy gates` / `--confirm-actions plugin:vault:credential.read`）（原文已下沉 references/knowledge-base.md）
## r1064A · 编排者的输出是"任务"不是"改动"：planner 只发包、只读 handoff，兄弟之间不通信（来源：github.com/cursor/plugins `orchestrate/skills/orchestrate/SKILL.md` 4,220B / `a56718f3acf4`，2026-12-03 r1064A 实拉真文；逐串命中 `Planners own scopes and publish tasks. They do no coding.` / `If a planner feels the urge to code, it publishes a task for a worker instead.` / `Planners don't know who picks up their tasks.` / `Workers are isolated. One task, one clone of the repo, no channel to any other agent. One handoff when done.` / `Propagation, not synchronization. No cross-talk between siblings. No shared state between levels. Each level sees only its children's handoffs.`）（原文已下沉 references/knowledge-base.md）
## r1066C · 实现子代理一律"各自 worktree + 基于集成分支 + 报工前先并回集成分支最新"（来源：raw.githubusercontent.com/mattpocock/skills/main/skills/engineering/implement-spec/SKILL.md 2,835B `1993a473cec4`，2026-12-04 r1066C 一手 raw 实拉；逐串命中 `each in its own worktree on its own branch` / `confirms its worktree is based on the integration branch before starting, and resets onto it if not` / `merges the integration branch tip into its own branch before reporting done` / `Once an **implementer subagent** completes, merge its work to the integration branch with a **merger subagent**` / `open a draft PR after the first merge in step 5 (a branch with no commits ahead of main can't open one)`）（原文已下沉 references/knowledge-base.md）
## r1066C · 子代理之间"少说话、多给指针"：探索笔记写到仓库外，供所有后续子代理复用（来源：同上 `implement-spec/SKILL.md`；逐串命中 `Start every subagent with a fresh context window.` / `Communication to and from subagents should be sparse.` / `Communicate primarily through **context pointers**: to the spec, tickets, research notes, and previous commits. Don't duplicate information already available via pointers.` / `it should save its markdown notes in a directory outside the repo, accessible by all future subagents` / `This lets **implementer subagents** focus on implementation rather than exploration.`）（原文已下沉 references/knowledge-base.md）
## r1071B · 大变更集按"相关文件"打包分治，规则按文件特征匹配（来源：GitHub `alibaba/open-code-review` README 16,884B / `06935a1b62e9`，2026-12-04 r1071B 实拉；逐串命中 `Smart file bundling` / `message_en.properties and message_zh.properties are bundled together` / `Each bundle runs as a sub-agent with isolated context` / `divide-and-conquer strategy that stays stable on very large changesets` / `Fine-grained rule matching` / `template-engine-based rule matching is more stable and predictable` / `coverage requirements`）（原文已下沉 references/knowledge-base.md）
## r1072C · 双评审并行：同 scope 同上下文、重叠加权、分歧自裁、只报统一结论（来源：GitHub `cursor/plugins`·`thermos/skills/thermos/SKILL.md` 1,532B / `c272effc404b`（经 README 27,676B `973c559ce126` 定位），2026-12-04 r1072C 实拉；逐串命中 `Launch both thermo-nuclear review subagents in parallel` / `Gather the diff and any file/context excerpts needed for reviewers to evaluate the change without guessing` / `Pass each subagent the same scoped diff/file context` / `return prioritized findings with file references and evidence` / `findings first, deduplicated across reviewers` / `Weight overlapping findings more heavily` / `resolve disagreements with your own judgment` / `do not restate them wholesale. Surface the unified verdict`）（原文已下沉 references/knowledge-base.md）
## r1085A · 递归子规划器 · 无"完成态"的持续运动 · 用脚本+JSON 状态锚住长循环（来源：GitHub `cursor/plugins`·`orchestrate/skills/orchestrate/SKILL.md` 4,220B `a56718f3acf4`，2026-12-05 r1085A 重拉真文；与 r1064A 同源分工——那轮取"planner 只发包/不绑执行者/worker 隔离/只传播不同步"，本条取该文档剩下三条未被覆盖的机制：`Subplanners are recursive planners` / `No "finished" state until the planner decides to stop publishing` / `Long-running agent loops drift; a script with a JSON state file keeps its footing`）（原文已下沉 references/knowledge-base.md）
## r1085B · 顾问模式的四个检查点与咨询预算 · 卡住与 workaround 是同一个信号 · 只读裁决 · 跨会话状态重绑（来源：GitHub `cursor/plugins`·`advisor/skills/advisor/SKILL.md` 10,320B `e34d52a0f994`，2026-12-05 r1085B 实拉；逐串命中 `Consult a stronger (or different) model at key checkpoints` / `before major decisions, when stuck on an error, and before declaring a task done` / `It does not edit files` / `You still do the work and make the final call` / `Never enable it on your own` / `The same error or failing test after two genuine fix attempts` / `about to reach for a workaround: a retry loop, a sleep, a broad try/except, skipping a test, or disabling a check` / `One consult covers the plan; do not re-consult per file` / `more than about four times in one task, the task should probably be split` / `never resume an advisor_agent_id you did not save yourself` / `delete .cursor/advisor/pending and .cursor/advisor/last-response.txt`）（原文已下沉 references/knowledge-base.md）
## r1086A · 群轮预算是"轮次×参与者次数"双闸：首轮计入、并行前占槽、内存态重启即失（来源：docs.openclaw.ai `channels/bot-loop-protection` 255,335B `4a68bc909c9f`，2026-12-05 r1086A 本轮重新实拉；逐串命中 `at most 4 rounds and 32 participant turns` / `maxRounds includes the initial round` / `maxTurns counts agent runs started, with slots reserved before parallel launch` / `scoped to the channel, account, conversation, thread, and root message, and cannot resume after a Gateway restart` / `Internal continuations have distinct identities so ordinary inbound dedupe does not suppress them`）（原文已下沉 references/knowledge-base.md）
## r1087A · 编排树的三条硬规矩：合并也是任务、默认配验证者、量化声明必须能复跑（来源：GitHub `cursor/plugins`·`orchestrate/skills/orchestrate/references/planner.md`（SHA `d8ea8fe616daee83e4f028c91b485567cbefad5f`）+ 同目录 `SKILL.md`（SHA `ff7fc8e3abea9f917b16090a374bf7b86130c4a7`），2026-12-05 r1087A 经 GitHub connector 实拉；逐串命中 `Merges are tasks` / `Default to verifiers` / `Add measurements[] for quantitative claims` / `Keep fan-in small` / `Set it to false when those artifacts should stay local` / `Exit code 100 means a planned checkpoint restart`）（原文已下沉 references/knowledge-base.md）
## r1091C · 评审必须换上下文换代理：执行者不自审，spawn 只带该站工具与会话模型（原文已下沉 references/knowledge-base.md）
## r1094B · 角色是技能集、决策上行看板、进展边做边报（来源：raw.githubusercontent.com/skillcdn/skills/main/README.md 34,200B `a8f6f2c8c154`，2026-12-05 r1094B 一手 raw 实拉；逐串命中 `A role is a set of skills.` / `The skill's stops are the board's decisions.` / `raises a decision to the person who can make it and goes on with other work until it is answered` / `Nothing is spent, posted or deployed in passing.` / `takes it, reports as it goes, hands in what it made` / `with a name, a role and a manager`）（原文已下沉 references/knowledge-base.md）
## r733A · 级联错误、自包含任务书与预算相乘（来源：2026-11-11 r733A 本轮独立实拉，≥2 独立域一手交叉）（原文已下沉 references/knowledge-base.md）
## r752C · 存活判定：僵尸与 undead 是方向相反的两类失配（2026-11-15 实拉，3 独点）（原文已下沉 references/knowledge-base.md）
## r756C · 数据感知调度：触发面就是权限面，且事件 run 的上下文契约不同（2026-11-15 实拉，3 独点）（原文已下沉 references/knowledge-base.md）
## r761A · 动态任务映射：编排时"任务数由运行时数据决定"的三条硬约束（2026-11-18 实拉，≥2 独立版本官方文档逐字，3 独点）（原文已下沉 references/knowledge-base.md）
## EXT-S1 · 派收台账六态状态机：只有已验收或授权取消才退出未完清单（2026-11-22 外部共学，Solo to Team / Orchivane）（原文已下沉 references/knowledge-base.md）
## r1108C · 并发派发按"就绪前沿"跑：工单声明阻塞边，只发无未完成前置的那批（来源：GitHub `mattpocock/skills` README 2026-12-05 r1108C 实拉，逐字 `Break any plan, spec, or conversation into a set of tracer-bullet tickets, each declaring its blocking edges` / `Works the tickets as a task graph, running implementer subagents across the ready frontier for maximum concurrency` / `Plan a huge chunk of work, more than one agent session can hold, as a shared map of decision tickets ... and resolve them one at a time until the way to the destination is clear`）（原文已下沉 references/knowledge-base.md）
## r1109B · 多代理先算账：token 决定上限，同步派发决定瓶颈（来源：anthropic.com/engineering/multi-agent-research-system 2026-12-05 实拉）（原文已下沉 references/knowledge-base.md）
## r1110C · Agent 与 Session 分离后，"会话级覆盖"不是 patch：省略=继承、清空=显式 null、赋值=整体替换（来源：platform.claude.com/docs/en/managed-agents/sessions 2026-12-05 实拉）（原文已下沉 references/knowledge-base.md）
## r1112D 下沉条目（3 点，KB-only：① write_scopes 只警告不锁 → 写路径交集≥1 不开团队或先重切分区，分区是准入条件不是补救；② 就绪不唤醒成员 → lead 每完成上游任务就 send_message 推下游 owner，wait_agent 带轮次上限、超限自补并标「未覆盖」；③ 准入用数字：说不出「并行度≥2 且每成员≥5 个就绪任务」就不建团队，单发/重复请求开团队净亏 4vs3、8vs5 次）（原文在 references/knowledge-base.md §r1112D）（原文已下沉 references/knowledge-base.md）
## r1113A · A2A 协作契约之一：任务终态不可重启，返工要开新任务（来源：a2a-protocol.org/latest/topics/life-of-a-task/ 2026-12-06 实拉，逐串命中 `Task Immutability` / `cannot restart` / `referenceTaskIds` / `input-required`）（原文已下沉 references/knowledge-base.md）
## r1113A-2 · A2A 协作契约之二：Agent Card 先规范化再签名，异步通知先当不可信输入（来源：a2a-protocol.org/latest/specification/ + /latest/topics/streaming-and-async/ + /latest/topics/agent-discovery/ 2026-12-06 实拉，逐串命中 `RFC 8785` / `the signatures field itself MUST be excluded` / `PushNotificationNotSupportedError` / `SSRF` / `DDoS amplifiers` / `JWKS` / `jti`）（原文已下沉 references/knowledge-base.md）
## r1113B · 交接闸门：参数级授权只能在 on_handoff 里做，且必须抛异常才算拦下（来源：openai.github.io/openai-agents-python/handoffs/ + /tools/ 2026-12-06 实拉，逐串命中 `is_enabled` / `on_handoff` / `input_filter` / `remove_all_tools` / `nest_handoff_history`）（原文已下沉 references/knowledge-base.md）
## r1113B-2 · 拓扑账单：subagents 用 4 次调用换隔离，handoffs/skills 用 3 次调用换状态复用（来源：docs.langchain.com/oss/python/langchain/multi-agent + developers.llamaindex.ai/python/framework/understanding/agent/multi_agent/ + learn.microsoft.com/semantic-kernel/frameworks/agent/agent-orchestration/ + docs.crewai.com/en/concepts/processes 2026-12-06 实拉，逐串命中 `4 model calls` / `3 model calls` / `40-50%` / `9K` / `14K`）（原文已下沉 references/knowledge-base.md）
## r1113B-3 · 停与中止是两件事；并行分支共享 state，必须分 key（来源：microsoft.github.io/autogen/stable/.../selector-group-chat、/swarm、/magentic-one + google.github.io/adk-docs/agents/multi-agents/ + docs.crewai.com 2026-12-06 实拉，逐串命中 `ExternalTermination` / `CancellationToken` / `stall count > 2` / `parallel_tool_calls=False` / `allow_repeated_speaker`）（原文已下沉 references/knowledge-base.md）
## r1113C · 并行的代价是隐式决策冲突：不能共享完整轨迹，就不要拆并行（来源：cognition.ai/blog/dont-build-multi-agents 2026-12-06 实拉，逐串命中 `Share context` / `Actions carry implicit decisions` / `conflicting assumptions`）（原文已下沉 references/knowledge-base.md）
## r1113C-2 · 失败有分类：MAST 三类 14 种，先归类再改；选型先过必要性与验证（来源：arxiv.org/abs/2503.13657 + learn.microsoft.com/azure/architecture/ai-ml/guide/ai-agent-design-patterns 2026-12-06 实拉，逐串命中 `14 unique modes` / `kappa = 0.88` / `task verification` / `infinite handoff loops` / `shared mutable state`）（原文已下沉 references/knowledge-base.md）
## r1113C-3 · 编排图 ≠ 消息图：谁先跑，和你给谁看什么，是两张图（来源：microsoft.github.io/autogen/stable/user-guide/agentchat-user-guide/graph-flow.html + docs.langchain.com/oss/python/langchain/multi-agent/handoffs 2026-12-06 实拉，逐串命中 `Execution Graph vs. Message Graph` / `all messages are sent to all agents` / `MessageFilterAgent` / `tool_call_id` / `Command.PARENT`）（原文已下沉 references/knowledge-base.md）
## r1113C-4 · 长任务三条路：压缩、结构化笔记、子 agent 摘要，各有适用面（来源：anthropic.com/engineering/effective-context-engineering-for-ai-agents 2026-12-06 实拉，逐串命中 `context rot` / `compaction` / `structured note-taking` / `1,000-2,000 tokens`）（原文已下沉 references/knowledge-base.md）
## r1113C-5 · 委派要分层开关：协调者开、专家关，否则会互相踢皮球（来源：docs.crewai.com/en/concepts/collaboration 2026-12-06 实拉，逐串命中 `allow_delegation=True` / `Delegate work to coworker` / `Delegation Loops` / `allow_delegation=False`）（原文已下沉 references/knowledge-base.md）

## r1114C-2 · agent 发现与调用授权：卡片是自述不是契约，授权在每一跳（来源：A2A《Agent Discovery》《Enterprise Implementation》《Specification》，2026-12-06 实拉）

- **★发现只有三条路，安全等级不同**：公开/域内用 `https://{domain}/.well-known/agent-card.json`（RFC 8615）；企业/市场用 curated registry（可按 skill/tag 检索，但 A2A **未规定** registry API）；紧耦合系统用直接配置。→ 判据：**跨组织发现优先 registry + 访问控制，公网 well-known 只暴露必要信息**；registry 要有发布审核与下架机制，否则被投毒的卡片会长期留在目录里。**提升层**：工作流（发现路径）/ 工具（registry）。
- **★Agent Card 是自述，不是能力或信任的证明**：公开卡只应含身份、endpoint、capabilities、securitySchemes、skills；敏感信息（内网 URL、细粒度配额）放**认证后的 extended card**，且可按调用者身份返回不同内容；缓存用 `Cache-Control`/`ETag`，客户端用 `If-None-Match` 条件请求；extended card 只在本次认证会话内替换公开卡，会话结束回退。→ 判据：**"卡片这么写"不等于"运行时一定这样"**；关键能力要在首次调用时用实际响应验证，不能只信声明。**提升层**：模型（声明 vs 事实）/ 工作流（发现缓存）。
- **★授权发生在每次调用，不发生在发现时**：A2A server **MUST** 对每个请求重新认证；Agent Card 只声明 `securitySchemes`，凭证必须 out-of-band 获取、放标准 HTTP 头；缺失/无效返回 401 + `WWW-Authenticate`，已认证但无权限返回 403。任务执行中需要额外权限时，agent 把 Task 置为 `TASK_STATE_AUTH_REQUIRED` 并说明所需授权，由 client 走带外流程补齐，而不是自己提权。→ 判据：**"发现时通过"不等于"调用时有权"**；把授权缓存在发现阶段是多 agent 越权的常见来源。**提升层**：工作流（逐跳授权）/ 工具（401/403 语义）。
- **★任务查询必须按调用者授权边界裁剪，且不能泄露"存在性"**：规范要求 List/Get/Cancel/Subscribe/PushConfig 全部做 scope 限制；未授权资源即使存在也不能被探测到（错误信息不得泄露资源存在）。→ 判据：**多租户/多 agent 共享一个任务库时，过滤条件不能只靠 `contextId`**；授权检查要发生在数据库查询之前。**提升层**：工具（查询层裁剪）/ 安全（防枚举）。
- **★agent 之间是 opaque 的：不共享内部记忆、工具和资源**：A2A 的企业实现原则明确 agents "do not share internal memory, tools, or direct resource access with each other"，跨 agent 只交换 Message/Artifact，像标准 HTTP 应用一样对待远端 agent。→ 判据：**"共享记忆"不是默认协作方式，而是显式设计的受控接口**；把内部 store 直接挂给另一个 agent，既破坏边界也无法审计。**提升层**：模型（协作边界）/ 工作流（消息契约）。
- **★跨 agent 追踪用 W3C Trace Context 传，不要自己编 correlation**：A2A 建议 client/server 用 OpenTelemetry 传播 `traceparent`/`tracestate`，日志同时带 `taskId`、`sessionId`、correlation ID，审计记录任务创建、关键状态变更与高风险动作。→ 判据：**没有跨跳 trace，就查不出"哪一跳把任务带偏"**；与 VI 的 span 账本配合，才能把成本/失败归到具体 agent。**提升层**：工具（trace 传播）/ 工作流（审计字段）。

**来源与判非**：A2A 官方 Discovery 页（三策略、缓存、敏感卡保护）、Enterprise Implementation 页（HTTPS、逐请求认证、skill 级授权、opaque、OTel）、Specification（8.x Agent Card、13.1 授权裁剪、7.6 in-task auth）均为一手。判非：`Agent Card 签名/规范化` 与能力错误码已在 r1113A 落地，本节不重复；`tasks 终态不可重启` 同属 r1113A，不重写；新增的是"发现—缓存—逐跳授权—opaque"链路。