---
name: wb-tool-governance
description: >-
  设计工具调用的执行管线治理：谁能拦、拦了能不能被撤、需要确认时怎么放行、参数能不能被改写、结果能不能被替换。用于给自己写工具/钩子/审批链、判断一个拦截点该放在管线的哪一段、排查"插件互相打架导致拦截失效"、设计一次性授权与结构化拒绝、确定内容替换与机密性边界。触发词：执行管线、pre-execute、post-execute、guard、守卫单调、allowed-once、一次性放行、参数不可改写、finalizeContent、工具结果替换、内容替换不是机密性策略。
version: 1.11.0
agent_created: true
module: EI
modules: EI,TI
---

# wb-tool-governance（工具调用执行管线治理）

**核心判断：拦截体系的可靠性不在"谁拦得狠"，而在管线的阶段顺序与每种决策的权限方向——放行可以是默认，拒绝必须不可撤销，改写参数必须有唯一权威。**

来源：`deepseek-ai/deepseek-harness`·`docs/subsystems/tools.md`（SHA `e09822597394d784db4dbcff4f258d3d3477d7ed`，2026-12-13 r1305A 经 GitHub MCP 实拉；逐串命中 `Its return type deliberately has no allow result` / `only 'allowed-once' proceeds` / `Arguments cannot be rewritten because history, audit, UI, and execution must agree` / `must be total and must not throw`）。本条只取管线的判据与权限方向，不搬其字段清单。

## r1305A-1 · 守卫只降不升：拒绝一旦发生，后面的插件都撤不回

- **★权限方向做成类型约束，而不是靠约定**：`ToolGuard` 的返回类型**故意没有"允许"这一项**——返回 `undefined` 表示"不改变原判"，返回理由或拒绝对象只能**减少**权限。→ 判据：**只要存在"后置监听可以恢复放行"的路径，审批就等于可被绕过**；把"允许"从类型里删掉，顺序就自动安全。
- **★守卫放在所有可扩展策略之后、工具体之前**：`tools/pre-execute` 的监听全部跑完、审批也解析完之后才判守卫，因此插件写得再花也压不过最后一层否决。
- **★拒绝理由要能被模型读懂、结构化身份要能被打点**：拒绝可携带 `reason`（渲染成失败的模型可见内容）与 `info`（错误名/码，供策略与持久诊断），两者分开——**给人看的话与给程序看的码不是同一个字段**。
- **判据**：写下你系统里"谁能放行、谁能拒绝、谁能撤销拒绝"三个名单；若有任一插件能撤销他人拒绝，本条未达成。
- **落地**：自建钩子/策略时把"拒绝"定义成单向操作；多个插件同时实现策略时，优先级由管线顺序决定而非各自声明。
- **提升层**：工具（策略类型设计）／工作流（多插件拦截排序）。触发词：monotonic guard、no allow result、denial cannot be undone、pre-execute、ToolGuardDenial。

## r1305A-2 · 需要人工确认的动作：只有"一次性放行"成立，其余一律视为拒绝

- **★确认的返回值只有一个成功态**：`ask` 只有在审批服务返回 `allowed-once` 时才真正执行；其他任何情况（用户拒绝、超时取消、没有审批通道、没有审批服务、无 agent 的调用）**都变成拒绝**，不是"跳过检查继续"。
- **★失败方向固定为"拒绝"而不是"放行"**：审批不可用时按拒绝处理，并给出可区分的原因码（被拒 / 被取消 / 不可用），不是一个笼统的"失败"。→ 判据：**安全相关默认值必须是不做**。
- **★拒绝要有审计理由与展示文案两套文本**：`reason` 进审计，`displayReason` 是按语言的提示文本；两者分开，避免把本地化文案写进审计、或把内部理由直接甩给用户。
- **★确认粒度是一次调用，不是一次会话**：`allowed-once` 语义明确——同一次授权不自动延续到下一次调用。
- **落地**：删文件、推远端、发消息、下单这类动作接确认时，按"一次性 + 默认拒绝 + 原因码三分"实现，不要写成"确认过后本会话不再问"。
- **提升层**：工具（审批返回值设计）／工作流（高危动作确认流）。触发词：allowed-once、approval unavailable、APPROVAL_REJECTED、displayReason。

## r1305A-3 · 参数不可改写：历史、审计、界面、执行必须看到同一份参数

- **★前置策略只能四选一，不能改参数**：`allow` / `deny` / `cancel` / `ask`——**输入改写被明确排除**，理由是参数已经写进日志、已经渲染给用户、已经展示在界面上，一旦允许改写，"当时到底调了什么"就永久说不清。
- **★要改就拒绝，让模型重新发起**：需要别样的参数时，正确做法是拒绝并说明，由模型产生新的调用，从而留下新的一条完整记录。
- **★同一条原则贯穿结果侧**：结果可以被替换"内容"或"值"，**但不能两者同时改**；改内容属展示策略、保留原值，改值需重新校验并重算内容。
- **★内容替换不是保密策略**：官方写明"内容替换是展示策略、不是机密性策略"——真要隐藏程序值，必须**阻断或替换值**，不能只改显示。→ 判据：**把"看起来看不见"当成"拿不到"，是最常见的误判**。
- **落地**：审计/回放类系统把"参数只读"当硬约束；需要脱敏时在**值层**处理，不要指望展示层遮蔽。
- **提升层**：工具（参数只读与结果替换语义）／工作流（审计一致性）。触发词：arguments cannot be rewritten、content replacement is presentation policy、accept content XOR value。

## r1305A-4 · 管线阶段固定，收尾回调必须"全函数"且恰好执行一次

- **★顺序固定**：快照并冻结参数 → 解析与捕获定义 → `tools/pre-execute`（可扩展策略）→ 审批 → 守卫 → `tools/execute` 包装（超时/重试/度量）→ 工具体 → `tools/post-execute`（接受/替换/阻断）→ 收尾内容回调 → 持久化结果 → 结果观察者。
- **★包装层只能换信号，不能换身份**：`tools/execute` 包装可替换取消信号但**不能移除**，执行器在调用工具体前会把原始调用方信号重新融合——否则"包装器吞掉取消"会让用户按了停止却还在跑。
- **★收尾回调必须 total（对任何输入都返回）、不得抛异常、且对每个归一化结果恰好调用一次**——包括那些**绕过 post-execute 的管线失败**。→ 判据：**最后的出口不可能是"没定义行为"**。
- **★观察者拿不到可改的东西**：`tools/result` 收到的是深冻结快照，监听者抛错被隔离，不能改写结果；这样"记录"与"执行"不会被观察者悄悄分叉。
- **落地**：自建工具执行器时把阶段顺序写死并逐段留钩子；最后一道内容整形写成纯函数 + 单次调用，杜绝"某条路径漏了收尾"。
- **提升层**：工具（执行器骨架）／工作流（可观测且不可篡改的结果记录）。触发词：pipeline order、signal re-fusion、finalizeContent total、deep-frozen result。

## r1305B-1 · 作用域过滤只对"继承来的"工具生效，自己的注册豁免；交集与预拒两个方向不对称（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/tools.md`（SHA `e09822597394d784db4dbcff4f258d3d3477d7ed`，2026-12-14 r1305B 实拉） §ToolRestriction；命中 `applies to the tools a scope inherits` / `Restrictions intersect and do not affect the restricting scope's own contributions` / `A deny-only filter admits later unlisted inherited tools` / `deny accepts any name`）

- **★过滤的作用面要写清**：限制只作用于"全局 + 整条祖先链 + 祖先从别的注册表包含进来的条目"，**本作用域自己的注册与包含一律豁免**——否则子代理会把自己到处方的工具也剪掉。
- **★多条限制求交集**：上级各层各设一次限制，效果叠加取交集，不是覆盖；因此上一层收紧后，下一层放宽不了。
- **★`allow` 与 `deny` 不对称，且不对称是有意的**：`allow` 只能写"本作用域能继承到的名字"（这样提供方以后往 agent 上加同名工具时，白名单已经提前生效）；`deny` 接受任何名字（这样可以在工具还没被提供时先拒绝）。→ 判据：**白名单向前兼容"以后出现"，黑名单向前兼容"先禁用"**。
- **落地**：给子 agent/子任务配工具时，用"继承并过滤"而不是"另起一套清单"；过滤求交、白名单只写可继承名、黑名单可预写。
- **提升层**：工具（作用域过滤语义）／工作流（子代理工具最小化）。触发词：ToolRestriction、allow/deny 交集、own contributions exempt。

## r1305B-2 · 就近遮蔽：重名冲突只在"做决定的那一层"失败，列举时保留全部

- **★同名工具按最近作用域决定**：更近的一层提供同名定义就遮蔽外层；冲突不必全局清理，只在那个真正要做决定的位置报错。
- **★列举与取值语义要有别**：注册表列举时**保留同名的全部分定义**（让包含它的那一层自己决定），只在 `get()` 需要唯一答案时才抛错。→ 判据：**"能列出冲突"和"能选出一个"是两件事**，别用一个接口把两者混起来。
- **★循环包含直接拒**：A 含 B、B 含 A 在装配时以组合错误失败，而不是运行时无限递归。
- **落地**：自建注册表/工具目录时，先定义"就近决定 + 冲突上报不扩散 + 循环拒装"，再谈合并策略。
- **提升层**：工具（注册表合并语义）／工作流（多层配置叠加）。触发词：nearest scope shadows、composition error、inclusion cycle。

## r1305B-3 · 根被卸载后仍保持选中并"大声失败"，绝不静默回退到别的根

- **★卸载不等于回退**：所选根卸载后，查找与调用以 `TOOL_REGISTRY_UNAVAILABLE` 失败；**未加载的根保持选中状态**，不会悄悄去用另一个根。→ 判据：**能力消失要表现为错误，不能表现为"换了个来源照常工作"**，否则权限边界被静默改写。
- **★根不得包含或读取自身**：`setRoot()` 直接拒绝这样的注册表，避免"根通过自己查询自己"形成环。
- **★同一个根重复选中不重复包含**：注册贡献只被包含一次，避免工具被注册两遍后产生重名冲突。
- **落地**：给工具集/插件集设计"根"概念时，把"根丢失=硬错误"写进契约；宁可任务失败，也不要落到另一个权限面。
- **提升层**：工具（根生命周期）／工作流（权限面稳定）。触发词：TOOL_REGISTRY_UNAVAILABLE、unloaded root stays selected、no silent fallback。

## r1305B-4 · 每个模型步在请求前冻结工具清单：本步之后才出现的工具一律 UNKNOWN_TOOL

- **★可见性按步冻结**：每次模型请求前，把当时可见的条目捕获成 `ToolStep`；该步的 schema、批量执行、程序内调用都只能用这份清单。
- **★这带来一个可预期副作用，且应当被接受**：调用"同名替换后的新定义"，或调用"模型响应期间才加进来的工具"，在本步内一律 `UNKNOWN_TOOL`，下一步才生效。→ 判据：**工具面在一步之内不可变**，换来的是可复现与可审计。
- **★错误要教会模型下一步怎么做**：失败消息要列出本步可调用的条目（例如只暴露程序入口时，明确告诉模型"用 run_code"），而不是只说"没有这个工具"。
- **★派发只跑"调用被准备时捕获的那份定义"**：注册表在执行开始时已不再提供该定义，也按 UNKNOWN_TOOL 失败，避免"检查和执行用了两个不同版本"。
- **落地**：自建 agent 循环时，在组装请求处快照工具清单并全程引用；工具热更新留到下一步生效，别在步内换实现。
- **提升层**：工具（清单冻结）／工作流（步内可复现）。触发词：ToolStep、UNKNOWN_TOOL、snapshot at request assembly、step-frozen tool surface。

## r1305C-1 · 模型看到的 schema 是"投影"出来的：宿主侧字段一律不许进请求（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/tools.md`（SHA `e09822597394d784db4dbcff4f258d3d3477d7ed`，2026-12-14 r1305C 实拉） §ToolDefinition 头段；命中 `projectToolSchema() builds each model-facing ToolSchema by an explicit allowlist` / `must never leak into a model request`）

- **★进请求的只有名字、描述、参数**，其余全部留在宿主侧：规范化输出声明、执行函数、收尾回调、超时预算、prompt guidance、并发安全标记、界面 presenter。实现方式是**显式白名单投影**，而不是"结构性删字段"。
- **★白名单胜过黑名单，因为新加字段默认不泄漏**：字段是不断加的，黑名单会让每次新增都成为一次泄漏风险；白名单下新增默认不出现，只有明确放行的才出。
- **★投影的时点是"组装每一次请求"**：执行与展示共用同一份已解析定义，但线上只保留投影后的那三样，回调函数不可能出现在请求体里。
- **落地**：给模型拼工具/函数定义时写死三字段；任何时候从内部定义对象序列化出去前，先过投影函数。
- **提升层**：工具（schema 投影）／工作流（请求组装）。触发词：projectToolSchema、explicit allowlist、never leak into a model request。

## r1305C-2 · 超时是宿主元数据、永不发给模型；声明超时等于承诺"能响应取消"

- **★超时预算不写进模型可见 schema**：它由执行管线的包装层实施（超时策略包在 `tools/execute` 外面），模型看不到也不需要看到。
- **★声明超时是一项契约，不是一句配置**：声明即断言"这个工具会把取消信号转发给一个能收敛的实现"——信号中止后工作要能真正静止。→ 判据：**没有取消传播能力的工具不许挂超时**，否则超时只是让调用方提前放弃、后台上还在跑。
- **★取消结果的错误身份由"工具体到底有没有启动"决定**：启动前中止与启动后中止给不同错误码，便于区分"没花时间"和"跑了半截"。
- **落地**：自建工具时，要么不设超时，要么把 signal 一路传到底、并在中止点做清理；状态里记"是否已启动"，让失败可归因。
- **提升层**：工具（超时与取消传播）／工作流（长任务可中止）。触发词：timeoutMs never sent、host-only metadata、cooperative cancellation、ABORTED_BEFORE_DISPATCH。

## r1305C-3 · 并发安全要"明确选择加入"，默认独占；加入者不得改父状态

- **★只有返回 `true` 才算并发安全**：省略、抛异常、返回非 `true`、参数校验失败——**一律按独占处理**。→ 判据：**并发是白名单式的显式声明，默认安全的是"不并发"**。
- **★选择加入就要背三条义务**：不得修改父级持有的状态；共享状态必须能承受并发派发；记录写入类的竞态只在"可交换"或"失败关闭"时允许。
- **★调度按声明形成屏障**：独占调用单独运行并构成顺序屏障，并发调用才进入滚动池并行。
- **落地**：给工具打并发标记时按"是否读写共享状态"逐条判断；只读/纯计算才标并发安全，写文件、改配置、发消息默认独占。
- **提升层**：工具（并发标记）／工作流（批次调度）。触发词：isConcurrencySafe、opt-in only true、exclusive barrier、parent-owned state。

## r1305C-4 · 上下文要"挂在自己的结果上"延迟交付；结束回合只能由权威成功转达

- **★别在调用未结束时往会话里注入**：需要补充上下文的工具，把上下文挂到**本次执行的结果**上，由循环在 `tool/result` 之后再追加；这样外层调用还没返回时，会话不会先被塞进半成品信息。
- **★复合工具代收子调用的上下文，只有权威的子成功才能替父结束回合**：`concludeTurn` 标记只存在于成功结果，复合工具转发它时与转发上下文一样——**必须来自嵌套的权威成功**，不能自己造。
- **★上下文按调用顺序发出，各自保留来源与元数据**：不合并、不覆盖，便于回放时看清"哪条信息从哪来"。
- **落地**：写"补充说明/后续指令"类工具时延迟交付；写聚合工具时，把"结束回合"当成需要转发的凭据，不是自己的权限。
- **提升层**：工具（结果附带上下文）／工作流（回合结束权归属）。触发词：deferContext、after tool/result、concludeTurn forwarding、authoritative nested success。

## r1307A-1 · 工具面是"每次调用都整批重发"的窄腰：新核心工具有硬门槛，工具面/schema 变更要连带渲染快照（来源：GitHub `NousResearch/hermes-agent`·`AGENTS.md`，SHA `39b574ffeaec19424d348a73d7ec6d9d9a4509e5`，2026-12-14 r1307A 经 GitHub MCP 实拉；逐串命中 `Every model tool is sent on every API call, so the bar for a new *core* tool is high` / `The core is a narrow waist; capability lives at the edges` / `check_fn answers reachability/opt-in, never per-session surface` / `fails tests/ci/test_prompt_surface.py until scripts/ci/prompt_surface.py render is committed with it`；全库 `prompt_surface` 0 / `提示面快照` 0）

- **★工具面的成本模型是"每次 API 调用全量重发"，不是"用到才付"**：所有模型可见工具在每一轮都进请求体，所以工具面每加一项都在给**所有**会话加固定前缀成本。→ 判据：**加核心工具的门槛不是"有用"，而是"基础性 + 广泛有用 + 不这么加就到不了"**，三条齐了才进核心面；其余一律走边缘（CLI 命令 + 技能、服务门控工具、插件）。
- **★"服务门控"只回答可达性与是否加入，绝不按会话改工具面**：`check_fn` 的语义是"这个能力此刻可达吗/用户 opt-in 了吗"，**不是"这轮少发几个工具"**。→ 判据：**只要有"按会话裁剪工具面"的路径，工具面就不再可预测、前缀缓存也被打断**；工具集合要在一会话内稳定，变的只能是"能不能用"。
- **★提示面变更必须连带可 diff 的渲染快照**：改动股票 system prompt 或 `tools[]` 时，必须同 PR 提交 `render` 出来的快照产物，否则 CI 直接红；快照文件本身的合并还要走更高一级审批。→ 判据：**"提示面改了什么"不能靠口头说明或读 diff 脑补，要有一份能机器比对的前后渲染件**——技能正文、工具描述、schema 同属提示面。
- **★落地到自己的技能库**：新增/改写技能时，同步在 `references/` 留一份"提示面片段"（description + 触发词 + 关键约束），改技能即改该片段；工具/宿主侧则对 system prompt 与工具表做一次快照，纳入交付前检查。
- **提升层**：工具（工具面成本模型与门控语义）／可复用 Skill（提示面快照门：改提示必交渲染件）。触发词：narrow waist、every model tool sent every call、core tool bar、check_fn reachability、never per-session surface、prompt surface snapshot、提示面快照、渲染快照。

## r1309A-2 · 工具授权按"单个动作"切、不按"整个应用"切；每个参数分三态（模型填/我钉死/留空不发）（来源：Activepieces《Agent Tools》`www.activepieces.com/docs/agents/tools.md`，2026-12-14 r1309A 实拉；逐串命中 `You attach individual actions, not whole apps` / `An agent given Send message can post to Slack and nothing else` / `Each input on that action is one of three modes, so you pin what has to be exact and leave the rest to the agent` / `Let agent decide` / `Set value myself` / `Leave empty` / `Nothing is sent` / `Pin the Slack channel, let the agent write the message`；全库 `单个 action` 0 / `哪个参数由模型填` 0）

- **★授权粒度是动作，不是应用**：给 agent 的是 `Send message` 这一个动作，"能发 Slack 也就仅此而已"。→ 判据：授权表按**动作**列，不写"给某某应用权限"——按应用授权等于把该应用所有写操作一起放开。
- **★每个参数逐项声明三态**：`Let agent decide`（模型填）／`Set value myself`（钉死）／`Leave empty`（**什么都不发**，不是填默认值）。→ 判据：把"不可协商字段"（频道、收件人、目标表、环境）钉死，只把内容/文案留给模型；留空必须与"用默认值"在文档上分开写，否则静默发了不该发的字段。
- **★钉死的意义是"缩小自由度"，不是"防注入"**：钉住的字段让 agent 的操作面可预测、可审计；放开的那部分才是模型能力的价值所在。
- **与既有条分工**：`wb-tool-governance` 既有条管作用域过滤、就近遮蔽、schema 投影；本条管**授权粒度（动作 vs 应用）与参数档位**，重叠约 25%。
- **提升层**：工具（授权模型）／可复用 Skill（授权表两列：动作 / 字段档位）。触发词：individual actions not whole apps、Let agent decide、Set value myself、Leave empty 不发、pin what has to be exact。

## r1309B-1 · 审批卡上的"依据"不会自己出现：平台只给工具名与参数，策略版本/源条款要上游显式带入（来源：n8n《Human-in-the-loop for tools》`docs.n8n.io/build/integrate-ai/ai-examples/human-in-the-loop-for-tools.md` 11,324B，2026-12-14 r1309B 实拉；逐串命中 `policyVersion`, `sourceClause` and `reviewRequired` are example field names. n8n doesn't provide them` / `these fields only contain values if an earlier node in the workflow passes them to the agent` / `If the agent gets the policy through one of its own tools, such as a vector store, these fields are empty` / `When the reviewer approves, n8n runs the tool with the exact parameters shown in the message`；全库 `policyVersion` 0 / `源条款` 0）

- **★审批卡默认只自带两样**：`$tool.name`（画布节点名，不是函数名）与 `$tool.parameters`（含 `$fromAI()` 由模型填出的值）。→ 判据：**"模型想干什么"是自带的，"凭什么这么干"是外带的**。
- **★依据字段是示例，不是平台能力**：`policyVersion` / `sourceClause` / `reviewRequired` 平台**不提供**，只有当上游节点把它们传给 agent 时才非空；若 agent 自己通过工具（如向量库）检索到策略，**这些字段为空**。→ 判据：审批人看到的"依据"是**编排层选择展示的东西**，不是模型实际依据的依据；两者不等，审批就退化成"看起来合规"。
- **★参数侧有锁、依据侧没锁**：批准时按消息里展示的同一份参数执行（与 r1305A-3 参数不可改写一致），但依据没有这道保证——要锁住依据，必须在调用前把它当字段显式打入，或让执行体自己重取（见 `ei-reliability` r1309B-2）。
- **落地**：审批消息模板固定三段——**动作**（工具名 + 参数 JSON）／ **依据**（策略版本 + 命中的条款原文）／ **要求**（是否必须复审）。依据段取不到值就**不允许批准**，而不是显示空白等人拍脑袋。
- **与既有条分工**：r1305A-3 管参数不可改写、r1309A-2 管授权粒度；本条管**依据的来源与可见性**，重叠约 30%。
- **提升层**：工具（审批消息三段式模板）／工作流（依据注入）／可复用 Skill（审批模板）。触发词：审批卡依据、policyVersion、sourceClause、reviewRequired、字段为空、依据要上游传、三段式审批消息。

## r1309B-3 · 一条 deny 挡住的集合取决于"你写的是哪一种名字"：别名/未限定名/同步命名空间/插件/参数形态各算一遍（来源：Claude Code《Extend Claude with skills》`code.claude.com/docs/en/skills.md` 111,634B，2026-12-14 r1309B 实拉；逐串命中 `The table shows what a deny rule blocks beyond the name you write, by the kind of name in the rule` / `An unqualified name | Skill(deploy) | A nested skill listed as apps/web:deploy` / `Skill(anthropic *) doesn't cover anthropic-skills:pdf, because a prefix outside the namespace doesn't match the names inside it` / `Skill(skill:deploy)` / `Before v2.1.260, Claude Code didn't block a nested skill listed under its qualified name when the deny rule named only the unqualified name` / `Skill(name *)` for prefix match with any arguments；全库 `not limited to the skills` 0 / `allow 规则覆盖` 0）

- **★覆盖面随"名字种类"变**：写**别名** → 连它背后的本体（如 `/review` → 内置 `/code-review`）一起挡；写**未限定名** → 连嵌套的 `apps/web:deploy` 一起挡；写**命名空间外的前缀**（`anthropic *`）→ **挡不住命名空间内**的 `anthropic-skills:pdf`；写**参数形态** `Skill(skill:deploy)` → 覆盖它的全部叫法（别名、显示名都算）。→ 判据：**"我禁了它"必须先答"我用哪种名字禁的"**。
- **★allow 不构成白名单**：加 allow 规则只是免提示，**不会把可用范围收窄到这份名单**（`When you add allow rules, Claude isn't limited to the skills they name`）。→ 判据：**"配了 allow" ≠ "只允许这些"**——把 allow 当白名单，是审计里最常见的假通过；真要收窄只有 deny，或 deny 整个调用工具。
- **★覆盖面还会随版本长**：早期版本对"用限定名写的嵌套技能"根本不生效，现在生效了。→ 判据：**禁用清单的结论有版本时效**，跨版本复核旧结论一律视为未验证。
- **落地**：禁用清单每条后记三样——写的是哪种名字／意图挡住哪些叫法／最后一次实测的版本与结果；新增别名、嵌套技能或插件副本时按四种叫法各跑一次，别只测一种就宣布封住。
- **与既有条分工**：r1305B-1 管作用域过滤里 allow/deny 的不对称语义（另一套系统）；本条管**同一条规则在不同命名形态下的实际覆盖面与验证矩阵**，重叠约 25%。
- **提升层**：工具（权限规则覆盖面）／工作流（禁用清单的形态矩阵验证）。触发词：deny 名字形态、别名连带、未限定名挡嵌套、命名空间前缀不覆盖、Skill(skill:name)、allow 不是白名单、禁用清单四形态实测。

## r1309C-3 · 守卫要按两轴评（漏放 + 误报），且"会问"在无人值守时等于放行（来源：同上 `garrytan/gstack`·`README.md`，SHA `12bdc2bb…`；逐串命中 `The guard caught 98.1% of destructive commands` / `caught 930 of 948 destructive ones ... and asked on or blocked 981 of 253,084 harmless ones (0.39%)` / `98% of the destructive calls came from Terminal-Bench 2 container sysadmin work` / `in headless runs its confirmation prompts become warnings; only its hard blocks still stop the agent`；全库 `两轴` + `漏放` 同条 0）

- **★一张表两个数**：947/948 里抓 930（98.1%，95% 区间 97.0–98.8），同时**无害命令被问或被挡 981/253,084（0.39%）**。→ 判据：**只报检出率是半张表**——漏放决定"会不会出事"，误报决定"人还愿不愿意用"；两者必须一起报。
- **★样本构成要交代**：98% 的破坏性命令来自容器内 sysadmin 作业的一类基准。→ 判据：**测试集偏向某一类任务时，检出率只在同类任务上成立**；换个场景（如批量删本地文件）不保证。
- **★"确认"在不同执行面上语义不同**：headless 运行里确认提示**退化成警告**，只有硬拦截仍能停住 agent。→ 判据：**无人值守下"会问"= 放行**；凡是要在 CI / 后台跑的流程，只认"硬阻断"这一档，交互确认一律当作不存在。
- **★落地**：给自己的破坏性动作守卫写评测时，三列固定——破坏性动作的检出率（带区间）、无害动作被挡/被问的比例、**执行面（有人值守 vs headless）**；三列缺一列不算测过。
- **与既有条分工**：`wb-tool-governance` 既有条管守卫单调、一次性放行、参数不可改写；本条管**守卫的效果评测口径与执行面语义**，重叠约 25%。
- **提升层**：工具（守卫评测表）／工作流（无人值守只认硬阻断）／可复用 Skill（三列评测模板）。触发词：destructive guard、两轴评测、误报 0.39%、headless 确认变警告、只有 hard block 停得住、样本构成。

## r1312A-1 · 破坏性命令守卫的四条硬约束：链式逐段、别名归一、运行期不可见、例外只放宽 scratch（来源：GitHub `garrytan/gstack`·`careful/SKILL.md`，SHA `634d0303183896024f2addb3b0e3b59c280806e4`，2026-12-14 r1312A 经 GitHub MCP 实拉；逐串命中 `Each command in a chain is checked on its own (after &&, sudo, xargs, inside bash -c)` / `String matching can't see a command built at runtime` / `A path containing .. is never scratch` / `--force-with-lease is never HIGH` / `config can only ADD rules, never suppress a baseline warning`；全库 `chain is checked` 0 · `运行时拼接` 0 · `HIGH tier` 0）

- **★链式命令逐段判，不是只看首词**：`&&` 之后、`sudo` 之后、`xargs` 之内、`bash -c` 里面的每一段都单独过匹配。→ 判据：`sudo rm -rf /var/data`、`find . -exec rm {} \;`、`echo x | xargs rm -rf` 只要有一段命中就算命中；只匹配行首命令的守卫，绕过成本等于加个 `sudo`。
- **★两档处置要分开：可挽回的问，不可挽回的拒**。可问（ask）覆盖 `rm -r` 非 scratch、会话目录外删除（`rm`/find 的删除动作/`rsync --delete`/`shred`/`unlink`）、SQL 的 `DROP`/`TRUNCATE`、强推与删远端分支、`reset --hard`/`checkout -f`/`clean -f`（且确实有东西会丢时）、历史重写、数据库 reset（`prisma migrate reset`/`dropdb`/`FLUSHALL`/无 `WHERE` 的 `DELETE FROM`）、云资源删除（`terraform destroy`、`aws`/`gcloud`/`az` 删除且非 dry-run）、`kubectl delete`/`docker rm -f`/`docker system prune`。硬拒（HIGH）只有四种：递归删 `/`、`~`、系统目录、`~/.ssh` 这类个人目录；强推 `main`/`master`/默认分支；磁盘擦写（`dd of=/dev/sda`、`mkfs`）。→ 判据：**分档错了就是两头都坏**——全进"问"则天天误报、人开始无脑放行；全进"拒"则正常运维做不动。
- **★`--force-with-lease` 永不进 HIGH**：带租约的强推是安全做法（拒的是"租约不匹配"），跟 `-f`/`+ref` 不是一类。→ 判据：**把安全变体和无保护变体一起禁，等于逼人回去用 `-f`**。
- **★PowerShell/cmd 必须做等价归一**：大小写不敏感、命令位置的别名（`Remove-Item`/`rm`/`ri`/`del`/`erase`/`rd`/`rmdir`）、参数前缀（`-r`、`-fo` 这类缩写）、cmd 的 `^` 转义都要还原；还要覆盖没有 "rm" 字样的删除路径：`Format-Volume`、`Clear-Disk`、`Clear-Content`、`[IO.Directory]::Delete`、`[IO.File]::Delete`、cmd `rd /s`/`del /s`。→ 判据：**只认 `Remove-Item` 一条的守卫，在 Windows 上基本是装饰**。
- **★运行期拼出来的命令是字符串匹配的盲区**：`-EncodedCommand`、`iex`/`irm | iex`、`Start-Process` 起 shell、`& $cmd`——原文自认 `Best-effort, not a policy boundary: you can still run the command yourself`。→ 判据：**匹配只能减风险、不能当边界**；要硬保证就同时加 permission deny 规则（会解析 PowerShell 与其别名），如 `"deny": ["PowerShell(Remove-Item *)"]`。
- **★例外只放宽 scratch，且含 `..` 的路径永不算 scratch**：`/tmp`、`/var/tmp`、`$(mktemp)` 变量、`cd` 进 scratch 后的相对路径、`~/.cache`/`~/.npm` 这类缓存、`node_modules`/`dist`/`build`/`.next`/`.venv` 这类构建产物不问；`/tmp/../../etc` 会跳出，所以 `..` 一律不认。→ 判据：**例外清单必须只有"可重建"的东西**，缓存与构建产物可重建，`/home` 下任何用户文件都不可重建。
- **★自定义模式只增不减**：项目级 pattern 文件在内置家族**之后**读，**只能加规则、不能压掉内置告警**；非法正则跳过该行而不是整份失效。→ 判据：**能覆盖基线的配置等于给守卫开后门**，谁都能用一行 `#disable` 关掉它。
- **分工**：`si-safety-governance` r1309C-3／r1276B-3 管守卫的**效果评测口径与 headless 语义**（检出率两轴、确认在无人值守时等于放行）；本条管**规则怎么写才不被一句话绕过**，重叠约 30%。
- **提升层**：工具（守卫规则家族与两档处置）／工作流（Windows/Unix 双面等价归一）／可复用 Skill（scratch 例外白名单）。触发词：destructive guard、链式逐段、HIGH 硬拒、force-with-lease 除外、PowerShell 别名归一、EncodedCommand、运行期拼命令、scratch 例外、`..` 不算 scratch、pattern 只增不减。

## r1312A-2 · 写边界（freeze）的四条判据：fail-closed、路径先解析、尾斜杠、只限写工具（来源：同上 `garrytan/gstack`·`freeze/SKILL.md`，SHA `da4b5100801234079968c374efa53d8b7f21f4e6`，2026-12-14 r1312A 实拉；逐串命中 `Polarity is fail-closed: a tool payload the hook cannot parse is DENIED, not allowed` / `a boundary that fails open is not a boundary` / `The path is resolved before the check` / `even through folders that do not exist yet` / `The trailing / on the freeze directory prevents /src from matching /src-old` / `This prevents accidental edits, not a security boundary` / `ending or killing a conversation does not remove persisted state`；全库 `edit boundary` 0 · `尾斜杠` 5（均为路径拼接泛论））

- **★解析不了就拒绝（fail-closed）**：hook 拿到的工具 payload 解析失败时是 **DENY**，不是放行；只有"解析成功且根本没有路径字段"（非文件类工具）才放行。→ 判据：写边界的第一条测试不是"能不能挡住越界写"，而是**喂一个坏 JSON 看它放不放**；放行的边界等于没有边界。
- **★路径先解析成物理绝对路径再比**：`~`、`..`、相对路径、**任意深度的 symlink**、**连目标目录都还不存在**的路径，都要先解析；解析不了的（symlink 环、含换行、Windows 驱动器相对路径、超 4096 字符）一律拒绝。→ 判据：**字符串前缀比较被 `../` 和 symlink 一穿就破**——`/work/../etc/passwd` 前缀仍是 `/work`。
- **★边界路径带尾斜杠**：写成 `/src/` 而不是 `/src`，否则 `/src` 会把 `/src-old` 也算进边界。→ 判据：目录边界的匹配单位是"分隔符"，不是"字符串前缀"；Windows 侧同理要按路径分段比。
- **★只限写工具，明确不是安全边界**：只拦 Edit/Write/NotebookEdit，Read/Bash/PowerShell/Glob/Grep 全部不受限——`sed`、`Set-Content`、`Out-File` 照样能改边界外的文件。→ 判据：**写边界防的是误改，不是蓄意绕过**；要真隔离只能在 OS 权限、只读挂载或容器层做。写边界若被当成安全机制宣传，下一次事故就会被记成"守卫失效"。
- **★边界是持久状态，会话结束不等于解除**：边界写在状态文件里，**结束或杀掉会话不会删除它**，必须显式解除；设置要经单一写入器（解析物理路径、与清理串行），写入器失败（如 `FREEZE_BUSY`）时**不许宣称已生效**，也不许直接写或删状态文件。→ 判据：**"我关掉会话应该就没事了"是最贵的假设**——第二天新会话仍在旧边界里，或反过来被上一轮遗留的边界挡住。
- **分工**：`wb-tool-governance` r1305A 系列管管线阶段与权限方向（谁拦、能否撤销、确认粒度）；本条管**作用域类拦截的具体实现判据**（路径解析、匹配单位、失败极性），重叠约 25%。
- **提升层**：工具（作用域守卫实现）／工作流（越界写排查顺序）／可复用 Skill（fail-closed 三问）。触发词：freeze、写边界、fail-closed、坏 payload 拒绝、symlink 任意深度、尚不存在的目录、尾斜杠 /src-old、只拦写工具、会话结束不解除、FREEZE_BUSY。

## r1314C-3 · 生成类 CLI 的交付阶段契约：验证失败返回"机器可读修复回执"，只许受支持修复、修正有界，全过才原子替换（来源：GitHub `tt-a1i/archify`·`README.md`，SHA `aff3d186b5924aca3e5fcc7b53de598f79c848bf`，2026-12-14 r1314C 经 GitHub 工具实拉全文；逐串命中 `Atomic validation before delivery` / `Failures come with a repair receipt` / `stable rule codes, the exact subject, measured evidence, and only supported repair controls` / `Apply only each diagnostics[] subject's supportedFixes, within the Skill's two correction rounds` / `Last-good live preview` / `fails closed when ... missing; it is never implicit`；全库 `repair receipt` 0 / `supportedFixes` 0）
- **★交付 = 原子替换，不是覆盖写**：同目录生成候选 → schema / 布局 / HTML-SVG / 路由 / 标签与路由间距全过 → 才替换目标；任一项不过就保持上一版已验证产物。→ 判据：**用户看不到半成品，因为替换是最后一步**。
- **★失败给"修复回执"而不是栈**：结构化 JSON 只放稳定规则码 + 精确主体 + 实测证据 + 受支持的修复控件；**只许按 `diagnostics[].supportedFixes` 修**，不许自行发明修法，也不许拿无结构重试去猜。
- **★修正有界**：技能内两轮修正上限，用完即停并如实报"未过"；视觉/人工评审单列一条通道，不混进机器门。
- **★"最后良好版"保活**：监视单一源文件，只有候选过全部门才刷新；保存不完整或非法时继续显示上一版已验证结果。→ 判据：**预览的价值在于它不会说谎**。
- **★真值披露写进产物**：作者声明的关系 ≠ 运行时影响；示意时间轴/瀑布必须标 illustrative，只有来自日志/trace 的才算实测；证据节点钉到某一个公开提交并能打开行号。
- **★可选配置档一律 fail-closed**：缺作者、区域、私有库范围、跨界声明时直接失败，绝不隐式补全，也不去探测线上基础设施。
- **分工**：本技能既有节管管线阶段与权限方向（谁拦、能否撤、确认粒度、结果能否替换）；本条管**生成物交付闸与修复回执契约**（失败形状、修复许可、修正轮次、替换时机）。→ **提升层**：工具（validate/deliver 的 JSON 契约）／工作流（原子替换 + 有界修正）／可复用 Skill（回执四件套：规则码/主体/证据/受支持修复）。触发词：atomic delivery、repair receipt、supportedFixes、two correction rounds、last-good、fail closed、illustrative vs measured。
## r1315A-2 · 门禁红了只许改被指名的对象：放宽扫描、删掉失败段都是拆门禁（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/defensive-patterns/package-surface.md`，SHA `4fc9711af1ea46edd1476f7953fc0744d3f4a669`，2026-12-14 r1315A 经 GitHub 工具实拉全文；逐串命中 `Editing the scan or relaxing its policy so that a change can land is not a normal edit` / `The fix goes into the manifest, never into the policy file or the scan` / `Relaxing PACKAGE_DEPENDENCY_POLICY, or dropping the scanned section that fails, to go green` / `Restating a required-devDependency package list or the field rules on this page instead of linking the policy file` / `a mismatch is a hard scan failure rather than a warning a reviewer can waive`；全库 `放宽门禁` 0 · `改策略` 0）
- **★失败的处理顺序是固定的**：本地复现 → 读诊断 → 改**它点名的那个清单** → 重跑，直到全绿。诊断必须够精确：文件 + 段 + 依赖 + 期望写法（实例 `packages/example/package.json: dependencies.X must use workspace:*, found workspace:~`）。
- **★为了让改动落地而放宽策略，等于拆门禁**：改扫描脚本、删掉失败的那一段、把硬失败降成告警，都是"把守卫关掉换绿灯"；这属于改规则，要先改拥有该规则的文档与机检、再经域主确认，理由写在改动上。
- **★策略只有一个 owner，文档只链接不复述**：阈值、必填清单、豁免都住在策略文件里；文档抄一份就会漂移，抄的那一刻两张表已经开始不一致。→ 判据：**同一条规则出现两处文本，早晚一处过期**。
- **★一致性判定交给机检，不留人工豁免口子**：同族/同名依赖全仓同一写法，不一致是硬失败而非"评审可以豁免的告警"——可豁免的规则等于没有规则。
- **提升层**：工具（策略单一 owner + 机检）／工作流（红了的四步处置）／可复用 Skill（"这红该改谁"一问：改产物 / 改规则 / 改机检？）。触发词：fix the manifest it names、relax the policy、single owner、restate thresholds、hard failure not waivable。

## r1316A-1 · 调用者只从调用上下文读、资源要逐个点名：`@Remote` 的授权面与契约面（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/defensive-patterns/remote-and-api.md`，SHA `d79fa0309d20bb02488e197e028b7a39b7fdedef`，2026-12-14 r1316A 经 GitHub 工具实拉全文；逐串命中 `The caller is read only from this.ctx.invocation.peer.principal, never from arguments` / `a method returning several resources filters each item through this.ctx.remoteAccess.allows(resource)` / `access control never checks a resource they omit` / `never on a wrapper that forwards to the real implementation` / `A migration does not rename a remote method or field that a Client already calls` / `A rename or a new decode path states its benefit and the impact on existing callers first`；全库 `invocation.peer` 0 · `从参数读` 0 · `自批` 0）
- **★身份只有一个来源**：调用者只从 `this.ctx.invocation.peer.principal` 读；**绝不由参数传入、绝不从线数据读、绝不沿 helper 参数下传**；需要"用户消息来源"就在方法内用 `principalOf(this.ctx.invocation)` 造好再往下传。→ 判据：**参数里的"我是谁"= 调用方可任意伪造**；每个调用路径都要显式命名 Peer。
- **★资源要逐个点名**：`resources` 必须列出方法实际触碰的每一个资源——**权限检查永远不检查它没列出的资源**；返回多个资源的聚合必须对每一项过 `this.ctx.remoteAccess.allows(resource)`。→ 判据：**未过滤的聚合 = 拿调用者权限读全表再靠前端隐藏**。
- **★注解打在"做事"的方法上**：`@Remote` 只标真正执行能力的具体方法（`list` / `prompt` / `interruptByParent`），不标转发 wrapper；wrapper 一包，暴露面就被藏起来了。
- **★类型从生成器推，不手写第二份**：客户端类型用 `type SessionRemote = TypertClientRemote['session']` 从生成的映射取；手写副本不与生成物一起编译，漂了构建也不红。
- **★线上走 JSON，方法不做输出侧解码**：解码、流重组、整块非 JSON 值都不许出现在带注解的方法里；流、分页、增量 reduce、投影、实身子流各有自己的注册模型，不塞进 Remote 方法。
- **★既有名字只做加法**：已对 Client 暴露的方法/字段不许在迁移中改名或删除；改名与新解码路径是独立改动，**先写收益与对既有调用者的影响、再由域主确认，作者不得自批**。
- **★一个能力一个服务**：按业务边界切，不按调用方数量切；今天只有一个调用方的新能力也自成一个服务；换了 owner 的端点搬到新 owner，不并进它离开的那个对象。
- **分工**：r1315A-2 管"红了该改谁"的门禁归属；本条管**授权面（身份与资源）与远程契约面**。→ **提升层**：工具（`resources`/`allows` 机检点）／工作流（新增 Remote 方法的评审清单）／可复用 Skill（三问：身份从哪读、资源列全没、名字动了没）。触发词：invocation.peer.principal、principalOf、remoteAccess.allows、unfiltered aggregate、no wrapper、additive names、one capability one service。

## r1316B-2 · 三条数据通路按路径分流审查档位：外发面严、可观测面轻、实例库免审（来源：GitHub `paperclipai/paperclip`·`rules/data-paths.mdc`，SHA `202c3732a511e9796337007443b745fb344c843e`，2026-12-14 r1316B 经 GitHub 工具实拉全文；逐串命中 `Telemetry is the Paperclip first-party event system. It is opt-out and it sends data to a Paperclip endpoint by default` / `Until an operator sets the endpoint, the tracer is a no-operation` / `The data stays in the instance database` / `Apply this rule by path, not by word match` / `a privacy review is not necessary while the change stays inside the closed span-attribute allowlist` / `Define the event and its payload where it is written; do not list it in a doc` / `a mistake sends data immediately`；全库 `OTLP` 0 · `span 属性` 0 · `端点未设` 0 · `隐私评审` 0）
- **★按路径归路，不按单词判**：文件里出现 `observability`/`telemetry` **不等于**它走那条路（实例 `recovery-observability.ts` 里的词是另一个概念）。→ 判据：**按词匹配定档，等于把评审档位随机分给同名字的模块**。
- **★第一方外发面（Telemetry）= 严格档**：默认外发、opt-out，**错一次就立刻送出去**；要求先改生成契约、同一个 PR 更新该通路 README、请求隐私评审，三件缺一不可。
- **★可观测面（OTel 链路）= 轻档**：必须由 operator 设 OTLP 端点，**未设时保持 no-operation**（gate 与降级行为都属于契约）；改动只要仍在代码里那个**闭的 span 属性白名单**内就不必隐私评审——**白名单外新增属性 = 外发面扩大**，按严格档处理。
- **★实例库（run log）= 免额外评审档**：数据不出实例，事件与载荷**定义写在写入处，不列进文档清单**；列进文档就成了第二份会漂的定义。
- **★把写别的通路的数据叫 telemetry/observability 是缺陷**：名字错了，套上去的就是错的评审档位——本该严的被放轻，本该免的被拖进评审。
- **分工**：r1314C-3 管生成物交付闸与修复回执；本条管**数据通路归属与对应审查档位**。→ **提升层**：工具（通路边界按路径的机检）／工作流（改前先问这条数据出不出实例）／可复用 Skill（一问：它落在哪条通路、对应的档是哪一档）。触发词：opt-out telemetry、OTLP endpoint gate、no-operation、span allowlist、instance database、by path not by word。

## r1317A-1 · "当前在跑谁"不是授权：initiator 只做归因，授权必须显式命名主体（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/core.md`，SHA `c0ec04801e8b2489c0cdda7de2b66b382e0d751e`，2026-12-14 r1317A 经 GitHub 工具实拉全文；逐串命中 `Ambient presence is neither liveness proof nor authorization` / `subjects and owners remain explicit, as does identity at worker, process, persistence, and wire boundaries` / `A queue or wire receiver may establish this boundary only after validating explicit identity and resolving the exact live Agent; this method does neither` / `Use this for private helpers contractually below a driver, or for a deployment-owned outbound request whose contract forbids agentless calls` / `Use this while creating lazy shared timers, queue pumps, pool maintenance, watchers, or exporters so they do not inherit the first Agent that happens to initialize them` / `It clears only initiator attribution, not explicit fields, and does not own or drain detached resources`；全库 `withInitiator` 0 · `initiator 不是` 0 · `whenIdle` 0）

- **★归因 ≠ 授权**：`currentInitiator()` 只是"这条异步链是被谁发起的"的进程内因果标记；它**既不证明那个 Agent 还活着**，也不构成任何权限。授权必须来自显式主体字段（owner / principal）或资源侧校验，两者独立取证。→ 判据：**能拿到"当前是谁"就放行 = 任何能触发队列或定时器的人都借到了别人的身份**。
- **★两种取用方式按契约选，不按方便选**：私有 helper 与"禁止无主体调用"的部署级外发请求用 `requireInitiator()`（没有就抛）；通用路径、允许无主体调用的路径用可选 `currentInitiator()`（可能为 undefined），并把主体作为显式参数往下传。
- **★边界由接收方建立，且必须先验证身份**：`withInitiator(agent, op)` 保留原样的同步返回值 / Promise；但队列或线缆接收方**只有在校验了显式身份并解析到那个确切的活 Agent 之后**才可建立该边界——这个方法本身两件都不做。→ 判据：**"包一层 withInitiator"不等于调用者可信**。
- **★共享基础设施要主动清空归因**：懒创建的共享定时器、队列泵、连接池维护、watcher、exporter 用 `withoutInitiator()` 包起来，否则它们会继承"碰巧第一个初始化它的那个 Agent"，之后所有账都记错人。→ 判据：**共享组件继承首个调用者 = 长期串账**；它只清归因，不清显式字段，也不接管或 drain 已分离的资源。
- **分工**：r1316A-1 管"身份只从 invocation.peer 读、资源逐个点名"的远程调用面；本条管**归因与授权分家、共享组件不得继承首个调用者**，重叠约 30%。→ **提升层**：工具（initiator 边界与共享组件清单）／工作流（新增队列、定时器时的三问）／可复用 Skill（一问：这个决定靠"谁在跑"还是靠显式主体）。触发词：ambient presence is not authorization、requireInitiator、withoutInitiator、queue receiver validates identity、shared timer attribution。

## r1317C-3 · 工具的"可见面"和"已知面"是两套：校验拼写用全集，判可用用当次可见集（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/system-prompt.md`，SHA `403cdbcb9847fc9c121bc241f47a8d8f47372d41`，2026-12-14 r1317C 经 GitHub 工具实拉全文；逐串命中 `ToolProviderResult.schemas is the model-visible set for the current assembly` / `knownNames is the provider's pre-restriction name universe used to distinguish a configured-name typo from a known tool that is deliberately hidden in this scope` / `the schemas this provider contributes to THIS assembly`；全库 `knownNames` 0 · `已知面` 0 · `隐藏工具` 0 · `tool visibility` 0 · `registry-only` 0）

- **★两套名字集不能合并**：`schemas` = 本次装配可用的工具；`knownNames` = 限制前的名字全集。**校验"名字拼错没"用全集，判断"能不能调"用当次可见集**。→ 判据：**用可见集校验拼写 = 把"被本作用域故意隐藏的工具"报成拼写错误**。
- **★"在全集里"不等于"现在能用"**：名字存在只证明它是已知工具，不证明本作用域给了它权限；配置合法性与运行期可见性是两件事。→ 判据：**合法配置 + 不可见 = 正确地被隐藏，不是 bug**。
- **★可见面按"这次装配"算，不按进程静态算**：provider 每次装配按上下文返回可见集；缓存或日志里存的可见面只在同一次装配内有效，跨步复用会拿到过期可见面。
- **★失败要分两类报**：拼写错误 → 配置错误，指路到名字；已知但被隐藏 → 权限或作用域问题，指路到作用域。→ 判据：**两类都报"工具不存在" = 把人引到错的修法**。
- **分工**：r1316A-1 管身份与资源授权面；本条管**工具名的两套集合与错误分流**，重叠约 25%。→ **提升层**：工具（knownNames 校验点）／工作流（配置排障分流）／可复用 Skill（两问：这名字存在吗、这次装配里可见吗）。触发词：model-visible set、pre-restriction universe、deliberately hidden、THIS assembly、typo vs scope。

## r1318A-1 · 截断与中断的同一个“保留刀”：内容与元数据同删，可疑调用绝不落地（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/llm-streaming.md`，SHA `5746c4d93b8dc68001a2b53a835d41dcd6c4e542`，2026-12-14 r1318A 经 GitHub 工具实拉全文；逐串命中 `A max-tokens finish drops every tool call because a truncated call is unsafe to execute` / `the same decision prunes the replay envelope's per-block entry at each dropped position` / `blocks() and replayState therefore cannot disagree` / `Tool calls are omitted because interruption precedes dispatch; retaining one would require a fabricated result` / `deltas arriving for an index already closed by block-end are ignored` / `a misbehaving adapter cannot grow memory or corrupt a completed block` / `usage before finish, nothing after finish`；全库 `同一刀` 0 · `interruptedBlocks` 0 · `replayState` 0 · `已关闭 index` 0）

- **★保留/丢弃是一次决策，不是两次**：`max-tokens` 截断时**整批 tool call 全丢**（被截断的调用执行不安全），同时把重放信封里**同位置的每块条目一起删**；内容和元数据必须用同一张判决书。→ 判据：**删了内容没删元数据 = 盘上留着一份描述不存在内容的元数据**。
- **★“JSON 恰好闭合”不是可执行证据**：截断原因才是权威；被截断的调用哪怕参数拼起来是合法 JSON，也一律不执行。→ 判据：**用“看起来完整”代替 finish 原因 = 执行一个模型没写完的副作用**。
- **★中断只终结能安全终结的**：取消/中断后只保留**已闭合或未闭合但有非空白内容的文本与推理块**（按流序）；**工具调用一律不保留**——中断发生在派发之前，想留下它就得伪造一个结果。→ 判据：**中断后还留着半截调用 = 逼下游编一个假结果**。
- **★已关闭块的后续增量一律忽略**：迟到/重复的 delta 不能改动已定块，也不能让内存继续长；只有**从未闭合的未知块**才该抛错。→ 判据：**畸形流要么被忽略要么被报错，不能变成改已完成内容**。
- **★收尾顺序固定：先结账，再终态**：用量在 `finish` 之前发出，`finish` 之后不再有事件（尾随的 usage-only 分片同样算违约）。→ 判据：**终态之后还有事件 = 下游会把已结案的一步再记一次账**。
- **分工**：r1317A-1 管归因与授权分家；本条管**流式收尾时的保留刀与终态顺序**，重叠约 20%。→ **提升层**：工具（装配器的 keep/drop 同一决策）／工作流（中断后的可见内容裁剪）／可复用 Skill（三问：这段是截断的吗、要丢的元数据丢了吗、终态后还有事件吗）。触发词：max-tokens drops tool calls、keep/drop one decision、replay entry pruned together、interruptedBlocks、closed index ignores deltas、usage before finish。

## r1318B-1 · 作用域例外必须登记：例外只给审计上下文，不给权限，也不改配置与正式记录（来源：GitHub `paperclipai/paperclip`·`rules/company-scope-exceptions.mdc`，SHA `7d907af4a09d2a08131064c974f20ea2aadbdb98`，2026-12-14 r1318B 经 GitHub 工具实拉全文；逐串命中 `Do not add another instance-wide entity unless you add it to this list in the same pull request and state why company scope does not fit` / `Their audit context must still validate company membership` / `An instance-wide preference must not change what an actor is allowed to do` / `They never grant execution authority, change company capabilities or agent configuration, or rewrite canonical work records` / `Flag a new table, route, or service that holds domain data without a company scope and is not listed here` / `Flag an exception that skips company membership validation for its audit context`；全库 `租户作用域` 0 · `不得授予权限` 0 · `例外清单` 10 处均为“模式匹配例外/命名例外”，语境异）

- **★默认按作用域切，全局可见是例外**：每个领域实体默认属于某个作用域（公司/项目/会话）；**确实无法按作用域切的数据**才是例外，且必须写进一份显式清单。→ 判据：**“这片数据大家都要看”不是理由，说不出为什么切不开就不许全局**。
- **★例外与新增同一次提交**：新增实例级数据必须同一个 PR 里加到清单，并写清**为什么作用域不适用**；只在代码里加表、事后补登记 = 漏审。→ 判据：**清单落后于代码 = 审查看不见新例外**。
- **★例外不等于免检**：即便数据是全局的，**审计上下文仍要校验成员身份**；否则“谁都能写的全局偏好”会变成冒充入口。→ 判据：**全局存储 + 不验身份 = 谁都能改所有人的记录**。
- **★偏好型例外只有展示权，没有权力**：不得授予执行权限、不得改能力/Agent 配置、不得改写正式工作记录；对话里的可选引导也必须保持同一套动作权限。→ 判据：**“偏好”能改权限或改正式记录 = 它是后门不是偏好**。
- **★审查按两条线扫**：新表/新路由/新服务带领域数据却没作用域且不在清单 → 拦；某条例外跳过成员校验、或偏好授予了权限/改了配置/改了记录 → 拦。→ 判据：**只查“有没有写清单”，不查“例外有没有越界” = 漏一半**。
- **分工**：r1317C-3 管工具名两套集合；r1317A-1 管归因与授权分家；本条管**全局作用域例外的准入与越界**，重叠约 20%。→ **提升层**：工具（清单与校验点）／工作流（例外与新增同 PR）／可复用 Skill（三问：为什么切不开、验身份了吗、它只是偏好还是能改权限）。触发词：instance-wide exception、same pull request、why scope does not fit、audit context membership、preference grants no authority、listed exceptions。

## r1319A-3 · 工具结果裁剪三条硬规：按码点切、替换只改 content 并前置影子计价、部分提交可幂等重试（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/compaction.md`，SHA `474daa160bdca695eecc937098aee5fa6a44cdd9`，2026-12-14 r1319A 经 GitHub 工具实拉全文；逐串命中 `Text slicing is by Unicode code point, not UTF-16 code unit, so a retained boundary cannot split a surrogate pair` / `Grapheme clusters may still split` / `preserves the complete event data except for content, cites the shadowed node so replay can recover the replacement input` / `immediately preceded by a compaction/prune shadow-price event pricing the shadowed node through the injected token meter` / `replacements committed earlier in the pass remain durable`；全库 `码点` 0 · `代理对` 0 · `字素` 0 · `影子计价` 0）

- **★按 Unicode 码点切，不按 UTF-16 码元或字节切**：按码点切保证保留边界不会劈开代理对；但**字素簇仍可能被劈开**（组合字符、emoji 序列）。→ 判据：**按字节/码元截断 = emoji 与组合字符变乱码；宣称“按字符”却按码元 = 边界承诺不成立**。
- **★替换只改 content，其余事件数据原样保留并指向被遮蔽节点**：重放能顺着引用取回原输入，不能只留一段被截的文本。→ 判据：**截完不留指向 = 事后既不能还原也不能追责**。
- **★每个替换前置一条影子计价事件**：紧挨着替换落一条 `compaction/prune`，用注入的计量器给被遮蔽节点定价，纯消费者**不需要逐节点状态**就能自己减账。→ 判据：**先替换后计价、或干脆不记价 = 下游账目永久对不上**。
- **★一次 pass 中途抛错，已落地的替换仍然 durable**：失败后不许“整批重来”，重试必须按 `replacementSeq` 去重，只补没做的。→ 判据：**失败重跑整批 = 重复替换、同一节点被扣两次**。
- **★计量口径先定再看内容**：只量文本块，非文本块计 0；先量总码点再决定是否切中段，别拿字节数当预算。→ 判据：**把图片块算进字符预算 = 该切的没切、不该动的被切**。
- **分工**：r1318A-1 管截断与中断的保留尺度；本条管**工具结果这一类的就地裁剪**，重叠约 20%。→ **提升层**：工具（裁剪脚本的切片与幂等）／工作流（重试按替换编号去重）／可复用 Skill（三问：按什么单位切、替换留没留指向、失败会不会重复扣）。触发词：code point slicing、surrogate pair、grapheme split、shadow-price event、durable partial pass。

## r1319B-2 · 落盘句柄不透明：只回传句柄 + 检索提示，消费方不许解析路径也不许硬编码 read（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/spill.md`，SHA `5a6eb91c8dc3932ab56bd7afc4a4cc60b509180d`，2026-12-14 r1319B 经 GitHub 工具实拉全文；逐串命中 `Consumers treat it as opaque and render it with retrievalHint instead of assuming read is always the right retrieval mechanism` / `A local backend may use a filesystem path; a remote or database backend may use a URI or key` / `descriptive source description only, never access control` / `a suggestedName the backend may use as a naming hint, not a path`；全库 `retrievalHint` 0 · `不透明句柄` 0 · `suggestedName` 0）

- **★句柄是不透明值，不许解析**：本地后端可能给文件路径，远端/数据库后端可能给 URI、键或命令令牌；消费方只把它当句柄转述。→ 判据：**按“它一定是路径”去拼接 = 换后端即崩**。
- **★检索方式随句柄下发，不许硬编码 `read`**：后端同时给检索提示（可能是 `read`、可能是 `grep`、也可能是别的手段），提示才是可执行指令。→ 判据：**写死“用 read 打开” = 把一种后端的约定当成契约**。
- **★来源字段只描述、不鉴权**：`source` 记录是哪个工具调用或哪个被引用的会话，纯描述，不能当访问控制依据。→ 判据：**拿 source 判断“能不能读” = 伪造一个字段就绕过权限**。
- **★建议名只是命名提示**：`suggestedName` 由后端清洗成单段安全名，永远不等于实际文件名，更不是路径。→ 判据：**把建议名当路径拼 = 路径穿越**。
- **分工**：r1319A-3 管就地裁剪的切片语义；本条管**外置后的句柄契约**，重叠约 15%；与 `skills-security-check` 的输入校验分工：那边管内容，本条管句柄与鉴权边界。→ **提升层**：工具（句柄不透传为路径）／可复用 Skill（两问：我解析它了吗、我硬编码读法了吗）。触发词：opaque locator、retrievalHint、descriptive source、naming hint not path。

## r1322A-3 · 审批三硬线：审计对必须被回合边界包住、`never` 在服务层先斩、记不进档就不许给结论（来源：同上 `docs/subsystems/approval.md`，SHA `5a2513775a5841819e1218a5dc0e30425af0d81c`，2026-12-14 r1322A 经 GitHub 工具实拉全文；逐串命中 `requires the requesting session to be inside an open turn` / `an idle ask rejects before appending anything` / `The \`never\` policy is enforced inside the service before waterfall dispatch, so even an answerer registered later with \`prepend\` cannot bypass it` / `A failure that prevents either audit append from committing still rejects because returning an unlogged decision would violate the pair` / `It deliberately omits tool arguments` / `lets a UI attach the prompt to the tool call it already streamed` / `Optional \`displayReason\` carries requester-owned locale strings to presentation; \`reason\` remains the audit text` / `The effective value is the last \`approval/policy\` event in the session log`；全库 `open turn` 0 · `审计对` 0 · `displayReason` 0 · `未记档` 0）

- **★审计对必须被 commit/replay 边界包住**：`asked` 与 `decided` 是一对，所以请求只能在**打开的回合内**发；空闲态提问在写任何事件之前就拒。→ 判据：**回合外也能问 = 回放时对不上另一半，审计链断**。
- **★策略的强制点在服务层，不在应答者链里**：`never` 在水瀑布派发**之前**就定型为 `rejected`，后注册的 `prepend` 应答者绕不过；`ask` 在没有应答者时落到 fail-closed 的 `unavailable`。→ 判据：**靠“插一个更高优先级应答者”来兜底 = 策略可被插件覆盖**。
- **★记不进档就不返回结论**：任一条审计 append 提交失败，整个请求 reject——**不允许返回一个没进日志的决策**；反过来，提交点之后的旁观者故障不许反过来否掉请求。→ 判据：**先返回值再补日志 = 出了事没有依据可查**。
- **★审批请求不复制工具参数**：`ApprovalRequest` 有意不带 arguments，靠 `callId` 挂到**已经流式发出**的那次工具调用，避免第二份副本漂移；`displayReason` 只给人看（可本地化），`reason` 才是审计文本。→ 判据：**审批卡上再渲染一份参数 = 两份参数迟早不一致，用户批的和执行的不是同一件事**。
- **★策略取值只认日志最后一条**：`effectivePolicy` 读会话日志里最后一条 `approval/policy`，`setApprovalPolicy` 是唯一写路径，回放才能重建覆盖值；两种策略都整体进入运行上下文快照（不动系统提示节点）。→ 判据：**策略存在内存变量里 = 重开后权限状态回退**。
- **分工**：r1305A-2 管“只有一次性放行成立”的结果词汇；r1309B-1 管审批依据要上游带入；本条管**审批的时序、强制点与记档完整性**，重叠约 30%。→ **提升层**：工具（审批服务的三条硬线）／工作流（回合内才问、策略改走日志）／可复用 Skill（四问：在回合里吗、谁强制策略、记档成功了吗、参数只有一份吗）。触发词：open turn required、idle ask rejects、policy before waterfall、unlogged decision rejected、callId not arguments、last policy event。

## r1322B-2 · 状态切换工具的失败语义要分开建模：继续=失败、放弃=approved:false 收尾、不可用=失败；工具可见性只增不减（来源：同上 `docs/subsystems/plan.md`，SHA `7d3256ed398e49ef7437c6345347185443f9bd2f`，2026-12-14 r1322B 经 GitHub 工具实拉全文；逐串命中 `disclosed progressively` / `Cancelling a first entry before it is appended removes it again` / `a call before the first entry returns \`UNKNOWN_TOOL\`` / `fails with \`PlanModeError\` \`PLAN_NOT_ACTIVE\`` / `requires a complete markdown plan starting with a \`#\` heading, rejecting any other plan with \`ToolArgsError\`` / `records a silent (non-narrated) pending exit` / `remains active for the rest of the assistant's current tool batch` / `Keep-planning is a failed call with \`PlanModeError\` \`PLAN_REVISION_REQUESTED\`` / `A dismissed review returns \`{ approved: false }\` and concludes the turn` / `also fail the call rather than silently leaving plan mode`；全库 `渐进披露` 0 · `PLAN_NOT_ACTIVE` 0 · `PLAN_REVISION_REQUESTED` 0 · `approved: false` 0）

- **★“继续修改”要建模成失败，不是建模成继续**：用户要再改一轮时返回**失败调用** `PLAN_REVISION_REQUESTED` 并携带反馈，模型据此改稿再提交；只有“通过”才是成功。→ 判据：**把“再改改”做成 success + 一个字段 = 模型会当成已交付继续往下做**。
- **★“放弃”是 approved:false 并结束回合**，不是错误、也不是留在原地：审阅被关闭后本轮收尾，状态保持到用户下一条消息。→ 判据：**把放弃做成异常 = 界面报错、回合还悬着**。
- **★不可用和中断要失败，不许静默留在状态里**：缺交互通道（`ToolContextUnavailableError`）或审阅期间服务重载（`PLAN_REVIEW_INTERRUPTED`）都让这次调用失败，而不是“假装还在等”。→ 判据：**静默留在等待态 = 用户以为在等答复，其实通道早没了**。
- **★工具按状态渐进披露，且进入后只增不减**：选中态生效后为该 Agent 加上 `exit_plan_mode`，一旦真正进入过就在整个 Session 保留（后续状态切换只改引导文本）；**首次进入在落盘前被取消则移除**；首次进入前调用是 `UNKNOWN_TOOL`，未提交时调用是 `PLAN_NOT_ACTIVE`。→ 判据：**状态来回切就把工具来回摘挂 = 模型每次都要重新发现工具，且批内调用会突然变未知**。
- **★参数即契约**：退出必须交一份以 `#` 开头的完整 markdown 计划，其它形态一律 `ToolArgsError`。→ 判据：**接受任意文本当计划 = 审阅对象不可预期**。
- **★批准不打断当前工具批次**：通过只记一条静默（不叙述）的 pending 退出，下一次 accepted pre-step 才落盘，所以**当前这一批工具调用仍在原引导下跑完**，转换由工具结果本身告知。→ 判据：**批准即立刻改引导 = 同一批调用前后遵循两套规则**。
- **分工**：r203 与 `wb-skill-authoring` 已立“硬强制走钩子/deny、软引导走提示”；本条补**状态切换工具的失败分型与可见性生命周期**——另注：plan 与沙箱/审批**互不读写**对方状态（零耦合、可独立配置），重叠约 20%。→ **提升层**：工具（错误语义与渐进披露）／工作流（批内不改规则）／可复用 Skill（四问：继续算成功还是失败、放弃走哪条路、不可用怎么办、工具何时摘）。触发词：revision requested as failure、dismiss approved false、PLAN_REVIEW_INTERRUPTED、progressive disclosure、never retract、batch keeps guidance。

## r1323B-3 · 展示类记录：追加失败就停写这一条 run、日志保持"空或合法连续前缀"、执行结果一个字不改；缺尾算中断证据不算损坏（来源：同上 `docs/subsystems/workflow.md`，SHA `3ff585b05146ff68928e78bde433450507796673`，2026-12-14 r1323B 经 GitHub 工具实拉全文；逐串命中 `It writes `tool-workflow/run-start` after a run is accepted, pairs member start and end by `runId + seq`, and writes `tool-workflow/run-end` only after the result is known and disposal reaches quiescence` / `Nested transport calls write no record` / `The first append failure disables later writes for that run, so the log remains empty or a legal continuous prefix and the tool result is unchanged` / `The record protocol allows one start per run, positive unique member sequences, paired member endings, no run ending with open members, and no updates after the run ending` / `A missing member ending or run ending at the log tail is valid interruption evidence rather than corruption`；全库 `连续前缀` 0 · `开放成员` 0 · `中断证据` 0 · `追加失败` 2 处属内容分区、语境异 · `run-start` 2 处属 TDD 身份冻结、语境异）

- **★展示记录与审计记录处置相反，别混成一个口径**：`r1322A-3` 的审计追加失败要**拒绝操作**；这里的展示记录追加失败则**只停写这一条 run**——日志保持"空"或"合法连续前缀"，**执行结果与工具返回一个字不改**。→ 判据：**展示写失败就回滚执行**＝为了好看把活干了的事推翻；**反过来审计写失败只 warn**＝合规证据缺了一截还照跑。
- **★协议五条硬约束**：一条 run 只能一个 start；成员序号为正且唯一；成员 start/end 必须配对；**不允许带着未闭合成员写 run-end**；**run-end 之后不再有任何更新**。→ 判据：**允许"结束之后再补一条"**＝读者无法判断日志是完整的还是被后改过。
- **★尾巴缺失是合法证据，不是损坏**：日志尾部缺成员 end 或缺 run-end，判为**中断证据**；只有"结束后仍更新"或"序号重复/为负"才是真损坏。→ 判据：**看到缺尾就报"日志损坏"**＝把一次正常崩溃说成数据问题，掩盖真实的中断点。
- **★`run-end` 有前置条件**：结果已知**且**释放过程达到静止后才写；嵌套的传输调用**不写**记录，避免同一次运行在多层各记一遍。→ 判据：**结果一出就写 end**＝清理还没完成，日志说结束而进程还在动。
- **分工**：r1322A-3 管审批审计 append 失败即 reject、r1322A-2 管 log-only 指针；本条管**展示类记录失败时的降级姿势与记录协议合法性**，重叠约 25%。→ **提升层**：工具（记录写入的失败策略）／工作流（崩溃后按"合法前缀"读日志）／可复用 Skill（三问：这是审计还是展示、失败要拒绝还是停写、缺尾该判什么）。触发词：first append failure disables、legal continuous prefix、one start per run、no open members、no updates after end、tail truncation is interruption evidence、no nested records。

## r1324B-1 · 查询词永远当数据、游标绑定归一化后的完整请求（来源：docs/subsystems/session-query.md，SHA 1de45c10）

- **★全文查询只被当作数据，绝不作为可执行语法**：用户输入进全文接口前按"字面字符串"解释，不得直达底层全文检索语法（否则一个引号或布尔符就能改写查询计划）。
- **★游标绑定"归一化后的完整请求"**：分页游标是不透明令牌，同时绑定归一化查询、元数据过滤与页大小；换查询、改过滤、改页大小后沿用旧游标一律 `STALE_CURSOR`，格式坏了才是 `INVALID_CURSOR`——**两类错误必须分开报**，否则调用方会把"该重搜"当"参数写错"。
- **★过滤语义写死为"数组 AND、单条 values OR、范围含端点"**：会话级与事件级各一组谓词，条目之间与、条目内或；范围两端都算命中。文本谓词是**字面、大小写不敏感、空白柔化**的扫描，且刻意**不进入 provider 元数据过滤器**——保证"有没有索引"不改变命中语义。
- **★同页结果必须来自同一代索引**：事件搜索页要求把"被搜索的目标 header"一并返回，即使本页零命中也要给；跨会话结果按"最强命中事件"分组排序。
- **分工**：r1314B-2 管用量三段不相交、r1322C-2 管结果定稿口径；本条管**检索接口的输入解释与游标生命周期**。→ **提升层**：工具（检索接口契约）／可复用 Skill（分页游标纪律：三要素变了就重搜）。

## r1324C-1 · 提及是结构化引用：id 权威、label 只做展示，错误码由宿主映射而非改写提示字节（来源：docs/subsystems/session-reference.md，SHA 1fca7a82）

- **★宿主 UI 的提及语法不许进入核心**：宿主先把自己的 `@` 语法解析成结构化输入（会话 id 权威 + 可选 label），核心只吃结构；label 是**展示元数据**，随快照一起带走，不参与身份判定。
- **★错误码闭集、宿主自己映射**：配置/输入/自引用/数量超限/源读失败/预算超限/取消七码分开，宿主把它们映射成自己的错误信封，**不检查也不改写提示字节**；"引用了自己"单列一键，不混进"无效引用"。
- **★准备只保留可读正文 + 最多一个聚合上下文块**：宿主提及令牌从正文剥离后再拼装；没有引用就没有该上下文块，有多个引用也只聚合成一块（不按引用数铺多条系统消息）。
- **判据**：把 UI 语法当文本塞进提示＝解析权在模型手里，模型得"猜"哪段是引用；把七种失败压成一个错误＝调用方无法区分"该重试"与"该改参数"。
- **分工**：r1324B-1 管检索入参与游标，本条管**引用型入参的结构化契约**，重叠约 25%。→ **提升层**：工具（入参契约）／可复用 Skill（宿主适配层只做协议映射，不碰内容）。

## r1326A-2 · 后台任务准入先问"有没有控制面"：无人能收/能停就不许启动，拆除抛错只强失败记录、不宣称工作已停（来源：deepseek-harness docs/subsystems/jobs.md，SHA d6c0d63a）

- **★准入判据是控制面而非资源**：`start` 预检阶段，**没有 attached controller 服务该 owner 就拒绝启动**——不许起"owner 收不到结果也停不掉"的活；预检被拒不留 id、不留执行资源；starter（`run`）抛错则**什么都不注册**（耗掉的序号直接跳过），已部分启动的资源由生产者自清。
- **★拆除的两种证据要分开**：owner 会话销毁 / 服务销毁时取消并 **await 合规生产者**；若"拆除时取消"抛错，运行期只**强失败这条注册记录**，绝不宣称工作已停；这类结算标 `cause: teardown`（owner 正在消失、已无读者）。
- **★`done` 的语义是"资源已释放"，不是"活干完了"**：`JobHooks.done` 在生产者释放资源后才 resolve；它**不得 reject**（reject 会被运行期转成 `failed`）。
- **★结算 first-wins**：一条终态记录、先释放 waiters、再做**一轮受控事件派发**，晚到的生产者结局不改已有记录。
- **判据**：把"启动成功"当"可被收走"＝留下一批没人读、没人停的后台进程；把"记录失败"当"工作已停"＝上层据此回收资源，实际还在跑。
- **分工**：r1324B-1 管检索游标生命周期、r1324C-1 管引用入参契约，本条管**后台任务的控制面准入与拆除证据**，重叠约 15%。→ **提升层**：工具（后台任务生命周期治理）／工作流（起任务前先确认有收口通道）。

## r1326B-2 · 后端选择 fail-fast：显式指定独占、末位兜底不探活、启动后失败不换后端，provider 缺失仍注册但一律 unavailable（来源：deepseek-harness docs/subsystems/office-kit.md，SHA 35fcc126）

- **★选择在准入之前定死**：请求显式 `renderer` 就**独占**用它；否则按配置顺序取**第一个可用**后端；**列表末位不做可用性检查**（它天生是兜底，允许"看起来不在也用"）。定序在排队/占字节之前完成，避免先占资源再决定用谁。
- **★启动后失败即拒，不换后端**：后端一旦开始跑就失败，直接报错，**不再试下一个**。换后端重试会把"配置错"变成"慢一点但能出结果"，掩盖真因。
- **★provider 缺失不是不注册**：Kit 缺失或导入失败时 provider **照常注册**，所有转换一律以 `unavailable` 拒绝——服务面稳定，失败语义明确；**不许静默回退到 WASM 或系统 LibreOffice**。
- **★打包期就否决无引擎目标**：目标缺原生引擎时打包阶段直接拒，不在运行期降级。
- **判据**：把"能用"当"该用"＝显式指定被配置顺序偷偷覆盖；把缺失当"不提供"＝调用方拿到"未知服务"而不是"该装引擎"。
- **分工**：r1326B-3 管失败码分类，本条管**后端选择与缺失时的服务面语义**。→ **提升层**：工具（后端选择契约）／工作流（禁止静默降级）。

## r1328A-1 · MCP 工具名以 server 为命名空间：可见性由 scope 决定，无可见 server 时连提示文本一起消失（来源：deepseek-harness docs/subsystems/mcp.md，SHA a2a93941）

- **★名字自带命名空间，不靠前缀约定**：公开工具名包含配置的 `serverName`，所以两个 server 各有一个 `search` 也仍是两个可区分的工具；调用方不需要自己拼前缀去躲重名。
- **★注册作用域内名唯一，跨 scope 可复用**：同一个注册 scope 里两个条目不能占同名（第二个直接登记失败）；但不同 Agent scope 可以各自使用同名 server——重名只在同一层是冲突，跨层是隔离。
- **★可见性先于能力**：server 只对"配置在调用方 scope 内"的调用方可见。调用方一个可见 server 都没有时，**既拿不到 MCP 工具，也拿不到任何 MCP 提示文本**——不存在"工具藏起来但指令还在"的半可见状态。
- **★server 指令按来源署名进入系统提示**：非空指令作为一个 scoped、带 server 署名的段落注入；替换连接要等发现成功才发布新指令，没有指令就不加段落（不留空壳标题）。
- **判据**：把"同名"当天然冲突 ⇒ 跨 scope 复用被误判成故障；把"隐藏工具"当权限手段 ⇒ 提示文本仍在，模型照样知道有这个 server 并会尝试调用。
- **分工**：r1157A-1 的 `mcp__servername__toolname` 是权限写法，r115X 的"一个 server 名一个属主"是 resolver 登记，本条管**命名空间、scope 可见性与提示注入三者的对齐**，重叠约 35%。→ **提升层**：工具（命名与隔离）／工作流（按 scope 收窄能力面）。

## r1329A-1 · 配置面三种写入语义不能互换：update 合并 / replace 先归位继承值 / mutate 按路径（来源：deepseek-harness docs/subsystems/settings.md，SHA 78968880）

- **★update 只合并提交的字段**：未提交的字段保持原值，适合"改一两个开关"；它不清除任何历史写入。
- **★replace 先把 live 字段重置回继承配置，再套用提交的整份 section**：普通字段（ordinary fields，非表单字段）保留；这条语义的价值是**清掉以前逐次 update 攒下的脏覆盖**，回到"默认值 + 本次提交"的干净基线。
- **★mutate 按路径逐项改**：`ops` 是有序的表单编辑，逐条落在指定路径上；用于"不能整份重述"的场景（含密钥、含大量默认项）。
- **★每次写都先全量校验整份 Config，再比对 `expectedRevision`**：修订号不是调用方上次看到的就拒写——冲突不靠覆盖解决，靠重读重写。
- **★`settings/document-updated` 只是 UI 通知**：它让表单客户端重读 schema/值/修订号；真正需要刷新"注册事实"（插件注册了什么）时要订阅 `loader/volatile-update`，两者不是同一件事。
- **判据**：拿 replace 做小改会抹掉默认继承（把"没设过"变成"显式设成默认值"）；拿 update 想清空会残留旧值；混用两种语义的客户端会出现"改完看着对、跑起来不对"。
- **提升层**：工具（写接口三语义）／工作流（配置编辑的正确手法）。

## r1330A-1 · 权限预设=两个独立旋钮的打包，custom/auto 是保留名且错配在加载期就炸（来源：deepseek-harness docs/subsystems/permission-presets.md，SHA 446bad35）

- **★预设不是一个开关，是把两个独立执行旋钮绑成一个命名包**：`sandbox/mode`（隔离强度）与 `approval/policy`（审批策略）各自独立生效，预设只负责把一组值打包成客户端的一个 Permissions 选择器。读权限变更时必须先拆包，才知道"改了权限"到底动了哪一层。
- **★`custom` 只由推导产生，永不是切换目标**：有效旋钮组合匹配不上任何已配置预设时，`current()` 返回 `custom`；客户端可以把它显示为"当前值"，但它不进目录、不进事件载荷、不能被写。`auto` 由 Auto review 集成在其 effect 生命周期内注册，固定 `danger-full-access` + `ask` 包，且不能用通用贡献 API 另发一个同名选项——保留名的意义就是防止外部往目录里塞"看起来像内置"的预设。
- **★错配在插件加载期抛，不在运行时静默**：配置表里出现名为 `custom` 或 `auto` 的条目直接 throw；把预设层组合到不具备 `sandboxMode` 能力的 bash executor 上也 throw（预设打包了沙箱模式，宿主必须能约束执行）。能被组合就说明前置能力已核对，运行时不再猜。
- **判据**：把 `custom` 当可选值写进选择器 ⇒ 用户能选到一个不存在的状态；把预设层当纯展示层 ⇒ 两个旋钮各写各的，UI 显示和实际执行打架。
- **提升层**：工具（配置期校验与保留名）／工作流（权限变更的语义层）。

## r1330B-2 · 后台输出两个读者：readOutput 消费式增量不重投，observed 非消费偏移观察不偷字节（来源：同上 shell.md，SHA fadedd0c）

- **★`readOutput()` 是消费式游标**：只返回"上次读之后新增"的 delta，连续读永不重复投递；截断丢字节时 `lossy=true` 并给 `stdoutSpillPath`/`stderrSpillPath`，调用方必须据 lossy 判"这段不完整"，不能把 delta 当全文。
- **★`observed` 是同一批被捕获流上的非消费偏移读**：独立观察者（UI、审计、第二个消费者）各按自己的 offset 读，永不抢走 `readOutput` 的字节。轮询消费者与旁路观察者是两种语义，不能共用一个游标。
- **★句柄与结果投影是两条通道**：`done` 永不 reject，spawn 失败也落成 `killed` + stderr 上的阶段中立错误，读路径仍可读；`result()` 才把同一失败当作 rejection。取消/准备期失败返回"已结算的超时句柄、无输出"，不是异常。
- **判据**：多个消费者共用一个消费游标 ⇒ 谁先读谁拿走，后读的永久缺段；拿 `done` 的 reject 当进程失败信号 ⇒ 超时/取消与真崩溃分不开。
- **提升层**：工具（输出读取语义）／工作流（观察者接入）。

## r1330C-2 · 外部投递先校验、脱离并冻结整份值，再分发给多条规则（来源：同上 webhook.md，SHA 8bc71ab1）

- **★分发给多于一条规则之前，先 validate → detach → freeze 整份值**：规则拿到的是不可变快照，一条规则改不动另一条看到的内容，也不持有适配器的可变引用（适配器在验签后仍可能持有原始 body）。
- **★先验签再解析**：adapter 对未被触碰的 `application/json` 原始 body 验签，通过后才解析；`202` 在内存分发后立即返回——"入站已接收"与"处理完成"是两件事，别用 HTTP 状态当处理结果。
- **★入口面与控制面隔离**：webhook 路由挂在独立的第二个 WebServer，暴露 webhook 入口不等于暴露浏览器 API；同一服务的两种暴露面用两个监听器分开。
- **判据**：把同一份可变对象传给多条规则 ⇒ 后跑的规则看到被前一条改过的字段（且难复现）；把 webhook 挂在主 API server ⇒ 开个入站口就顺带暴露整个控制面。
- **提升层**：工具（不可变快照与入口隔离）／工作流（验签与解析顺序）。

## r1331A-2 · 进程结局只报 exit facts，等的是整个受管范围而不是顶层命令（来源：同上 subprocess.md，SHA eeae0dec）

- **★`done` 只带 Node close 事件词汇**：`exitCode` 与 `signal`，**不含超时/取消归因、也不含输出**。服务在 abort 时杀进程，但从不判断"为什么死"——归因由调用方读自己拥有的 deadline/abort signal 去分。进程层不替上层做因果。
- **★`terminate()` 是唯一终止动词**：幂等，受管范围已消失后成 no-op；spec 上的 abort signal 触发的是同一条 escalation 路径，不存在第二条"杀进程"入口。
- **★`waitForExit()` 等的是整个受管范围清空**，不是顶层命令退出：survivor 进程继承着的 fd 不能把观测定死，`graceMs` 只用于给 provider 的终止流程与排空仍开着的采集管道留时间。
- **判据**：拿 `done` 的 resolve 当"全部子孙结束" ⇒ 后台还跑着就误报完成；给 `done` 再加 timeout 字段 ⇒ 与调用方 deadline 双源冲突，两处判断迟早不一致。
- **提升层**：工具（进程结局语义）／工作流（分级退出与 drain）。

## r1331B-1 · 目录不是模型可写的：只有宿主操作能搬，目录消失就回原项目而不是报错（来源：deepseek-harness docs/subsystems/working-directory.md，SHA 22a79ae1）

- **★模型侧没有任何"移动目录"工具**：`set()` 的调用方只能是宿主操作（worktree 创建、forge 面板、SDK 请求）；模型给一个路径，等于把 `workspace-write` 写边界一起搬走，所以这条能力门直接不给。
- **★`ensure()` 不是"校验失败就抛"**：目录消失时它把会话恢复回原始项目，并在返回前提交这次恢复；只有原始项目也不可用或服务已释放才报 `WORKING_DIRECTORY_UNAVAILABLE`。恢复后的通知失败只告警，不回滚已提交的目录。
- **★`set()` 失败分码**：空路径 `WORKING_DIRECTORY_INVALID`、路径不存在或不是目录 `WORKING_DIRECTORY_NOT_FOUND`；校验阶段访问钩子的拒绝等于本次访问失败、记录目录保持不动——拒绝不是回退。
- **判据**：给模型 `cd` 类工具 ⇒ 写边界随路径漂移；`ensure` 失败即抛 ⇒ 用户删掉自己的 checkout 后整个会话不可用。
- **提升层**：工具（能力边界与错误码）／工作流（目录自愈）。

## r1331C-3 · 出口脱敏只改副本、seam 自带零规则，抛异常扣单条且不触达主循环（来源：同上 session-telemetry.md，SHA 4b99fc8f）

- **★脱敏只作用于出口副本，规范日志从不改写**：`session-telemetry/record` 是唯一扩展点，**seam 自身不带任何规则**——没有监听器时记录原样进后端，导出数据有多干净完全等于部署挂了多少规则。默认干净是假象，默认原样才是事实。
- **★监听器叠栈三条**：可转换 `next()` 的返回值；不调 `next()` 等于整体替换下层；抛异常则该条被**扣住**（fail-closed）并由协调器吞掉，永不触达 agent loop。
- **★热路径与退出契约**：`emit()` 必须非阻塞入队（从 `session/event` 热路径同步调用，抛错由协调器容纳）；`flush()` 可选且 fire-and-forget，多数后端不该实现（与 shutdown 的 drain 并发冲突）；`shutdown()` 必须送达此前全部 emit，包括 flush 在途时入队的，协调器在调用前先发 shutdown 标记——其拒绝只记警告，绝不让应用拆卸失败。
- **判据**：在采集点就地脱敏 ⇒ 要么改坏日志、要么漏脱一条；让 flush 与 shutdown 并发 ⇒ 最后一批丢在退出门口。
- **提升层**：工具（出口治理与故障隔离）／工作流（退出必达）。

## r1332A-1 · 会话「结束」是两个正交维度：send 为什么返回 ≠ 顶层 shell 是否还活着（来源：deepseek-harness docs/subsystems/terminal.md，SHA 12eab2f3）

- **★`TerminalWaitReason` 只描述"这一次 send 为什么把控制权交回"**：`stdin_read` / `inferred_idle` / `timeout` / `session_exit` 四态，与 `TerminalSessionStatus`（`running` 或 `exited{exitCode, signal}`）完全独立，服务端刻意不让一个字段兼任两件事。
- **★静默或超时返回时顶层 shell 可能还活着**：`session_exit` 专指顶层 shell 退出，不是"任意前台子进程退出"。因此"这条命令跑完了吗"必须两个维度合读——wait 原因给的是控制权，session 状态给的才是生死。
- **★`inferred_idle` 是推断出来的空闲，不是读到了提示符**：把推断态当"命令成功结束"就是把启发式当事实；对需要确定结局的任务，只能认 `session_exit` 或自己的 deadline。
- **判据**：把一次 send 返回当完成信号 ⇒ 长驻进程被误报结束；只盯 `sessionStatus` ⇒ 永远等不到 timeout 交出控制权的那一刻，前台白等。
- **提升层**：工具（交互式会话结局语义）／工作流（长驻 shell 的完成判定）。

## r1332A-3 · 会话发布有门槛：setup 成功才发布，清理失败保留而不替换取消原因，所有权按精确 Agent 比对（来源：同上，SHA 12eab2f3）

- **★发布前置于 setup 成功**：`TerminalSessionService` 只在 backend setup 成功后发布 session；backend 清不掉部分启动资源时以 `TerminalBackendCleanupError` 拒绝，disposal 保留这次清理失败，但**不替换调用方自己的取消原因**——两个错误各归各位，谁也别想覆盖谁。
- **★认主按精确的 owning Agent**：授权比对的是注册 Agent 对象本身，不是名字也不是猜出来的 id；`TerminalSessionId` 是服务铸造的 branded id，可选名称只是 owner-local 的展示元数据，不能进权限判断。
- **★`hasOwnerActivity(owner)` 覆盖 spawn→close 全区间且无发布间隙**：正在 spawn、尚未发布的会话也算活动，否则并发清理会在这个窗口里把它当"不存在"直接放过。
- **判据**：setup 半途失败也登记 id ⇒ 泄漏一个谁也关不掉的会话；按名字认主 ⇒ 重名即越权；活动判定只查已发布表 ⇒ 清理与创建撞车时漏杀。
- **提升层**：工具（会话发布与所有权）／工作流（失败清理与并发回收）。

## r1332B-2 · 批量先全验后发布、拒绝不留半成品；引用是自校验的句柄而不是路径（来源：同上 attachment.md，SHA 36fdf24e）

- **★`saveImages()` 先全验再发布**：每个成员只验证一次，全部通过才发布整批，发布阶段不重复解码、不重复做质量选择；`saveImage()` 则是单张原子提交。任一张验证拒绝 ⇒ **没有任何部分对象落库**，且 refused content 不启动任何写入；一个不含编码图片的 prompt 完全不触发存储操作。
- **★引用是句柄不是路径**：`AttachmentId` 是不透明 branded 字符串，本地后端当前发 `sha256:<digest>`，但消费者**禁止解析这个表示、禁止据此推导文件系统路径**；`readImage()` 读时按引用校验 ID、格式、字节长度、宽高四项，不查会话历史。
- **★显示信息不参与校验**：`name` 与 `originalDimensions` 是调用方给的展示元数据，原样返回、不与存储字节比对——可以展示，不可当事实。
- **判据**：边验边写 ⇒ 第 3 张失败时前 2 张已落库，重试只会堆孤儿对象；把 id 当路径拼 ⇒ 后端一换实现（远端/对象存储）整条链断。
- **提升层**：工作流（批量原子发布、拒绝零写入）／工具（引用读取自校验）。

## r1332C-3 · intent 只改呈现、不改协议：批准项按名字命名，绝不靠选项位置推断裁决（来源：同上 user-questions.md，SHA bcef2624）

- **★`intent` 是给懂它的 UI 的呈现标签**：`plan-review` / `approval` 只改变渲染方式，**答案编码完全一致**；不认得这个 tag 的 UI 回退成通用选项列表，流程照样走完——呈现可以退让，协议不许分叉。
- **★批准项按 label 命名，不按位置**：`approve` 必须点名一个真实存在的选项，`ask()` 在"approve 没指向本题任何选项"时直接拒绝；除该选项外全部算拒绝。**任何 UI 都不得从选项顺序推断结论**。
- **★approval 是受限形态**：必须是一条 blocking 问题且带 detail，必须有互不相同的 reject/approve（可选成对 remember）且恰好覆盖提供的选项；拒绝 multi-select、拒绝定时等待；固定卡片拥有 reject/allow/remember 的文案，选项 label 只作答案值。
- **判据**：用"第一个选项=同意"约定 ⇒ 换个语言或插一条说明就翻转裁决；让 approval 支持多选 ⇒ 拒绝/同意的二值语义被稀释成可组合集合。
- **提升层**：工具（提问协议）／可复用 Skill（澄清问题的选项设计）。

## r1332C-4 · 审批永远不许变成"可迟答"：一次定时化就把决定权交给了共享读者（来源：同上 user-questions.md，SHA bcef2624）

- **★`continued` 状态的回答权限来自会话**：`answer` 只能答投影里 `continued` 的调用，它把一条用户消息 steer 进运行中的 Turn，等于替这个会话所代表的人说话；LiveShare 只读方经 Session read role 就能到达它。
- **★安全成立的前提是 approval 不会 continued**：投影只追踪 timed `ask_user_question`；plan-review 与 CUA 审批都**不带 wait 也不带 timeout**，结果只能是 settled 答案、abort 或失败，绝不产生 pending。所以只读方永远碰不到审批答复。
- **★未来的审批面板必须守住两条之一**：要么继续无 wait/无 timeout 地提问，要么给它自己的 owner-only 闸门；**给了 timed 形态，等于让共享观众能代答审批**。
- **★调用方身份也收紧**：显式子代理 origin 一律拒 `DELEGATED_CALLER`，传入 agent 不是注册表里那个精确活实例拒 `CALLER_NOT_LIVE`——能替人做决定的，只有真正在替这个人跑的那个实例。
- **判据**：为"审批超时后还能补答"加 timeout ⇒ 只读协作者获得批准权；按"谁在会话里"而非"谁精确拥有"授权 ⇒ fork/委派实例越权。
- **提升层**：工具（审批权限边界）／工作流（共享会话的授权模型）。

## r1333A-1 · 读授权按"文件版本新鲜"发放，不按"读全了"发放（来源：deepseek-harness docs/subsystems/filesystem.md，SHA 4cc00537）

- **★任何窗口化读都能授权后续写/改**：`read` 的结果没有 full/partial 之分；工具在读成功后直接拿 `stat` 的 `version` 发一条 present 的 `fs/observed`，所以只要文件没变，读 10 行与读全文拿到的写权限完全相同。"我读全了吗"和"我能不能改"是两件事。
- **★元数据 miss 也要发 absent 观测**：目标不存在时，工具先发 `{kind:'absent'}` 再把 `FS_NOT_FOUND` 交回模型；这条 absent 只授权 `createIfAbsent`（重建被外部删掉的文件），**永不授权 edit**。
- **★观测状态按 owner 存 `WeakMap<session, Map<targetKey, FsObservation>>`**：unseen 时写映射 `createIfAbsent`、改/删报 `FS_NOT_OBSERVED`；absent 时写 `createIfAbsent`、改报 `FS_NOT_FOUND`；present 时用记录里的版本做守卫。disposal 全清（HMR 安全），策略本身不做任何文件 IO。
- **★策略是可选插件，不是工具依赖**：移除它之后 `write` 无条件覆盖、`edit` 无条件替换，工具照跑——因为工具只调 `ctx.fs` 并发事件，从不调策略方法。`dsh-base` 默认把这行 `disabled: true`，要"先读后写"才打开。
- **判据**：把"读全文"当写权限前置 ⇒ 大文件与分页场景永远改不了；把 absent 当"可以随便建" ⇒ 会静默覆盖刚被别人创建的同名文件。
- **提升层**：工具（读写权限模型）／工作流（读-改-写链路）。

## r1333B-1 · 授权单位是"应用"不是"操作"：撤销不打断在用会话，重试只重问不补权（来源：deepseek-harness docs/subsystems/computer-use.md，SHA 6a4b3ebc）

- **★保存的授予以 `CuaApplicationId` + `CuaApplicationGrant` 为单位**：一条可见的保存决定管一个应用，而不是"这次点击允许一次"；系统权限（辅助功能/录屏）与按应用决定分开观测，应用图标也单独加载——页面每项到达即显示，不等人齐。
- **★`revoke(id)` 只删"永远允许"这一条**：删掉后未来会话重新询问，**不中断正在运行的会话**（不撤回已生效的授权）；`retryApproval(id)` 只清"永远拒绝"与历史会话拒绝，让未来再问一次，**不授予任何权限、不重放任何动作**——"再给我一次机会"和"现在就放行"是两件事。
- **★会话级授权从不落盘**：session-only grant 留在 provider 内部；`CuaApplicationState` 只暴露保存的授权、被拒应用与持久化是否可用。
- **判据**：把撤销做成"杀掉当前操作" ⇒ 用户只想让下次别自动放行，却被正在跑的任务打断；把重试做成"清掉拒绝即视为同意" ⇒ 一次误点升格成永久授权。
- **提升层**：工具（桌面授权语义）／可复用 Skill（敏感应用常驻放行）。

## r1333C-1 · 反馈写入是版本 CAS：no-op 也要对版本，冲突回传权威当前值（来源：deepseek-harness docs/subsystems/feedback.md，SHA 54e81b65）

- **★每个反馈项带不透明 `MessageFeedbackVersion`**：只比相等，不排序、不合成；`put` 对已存在项**必须**匹配 `ifVersion`，连"重发一模一样的评分/备注/分类"这种 no-op 也要匹配；`ifVersion: null` 表示"必须不存在"。
- **★冲突不是终点**：`version-conflict` 直接带回 `current`（可能是 null），调用方据此对账，**不用再读一次**；匹配的 no-op 保留原版本且**不追加事件**，重试不制造噪声。
- **★删除是幂等的**：已不存在也返回 `absent: true` 成功；删除只追加 tombstone，旧评分与备注仍留在 append-only 日志里，删的是"当前值"不是历史。
- **★同会话操作按进程内队列串行**：冲突比较针对已提交版本；跨进程互斥不在服务职责内，归 Session 所有权。
- **判据**：把"重复提交同值"当无害 ⇒ 版本不匹配被误判成并发冲突；冲突只报错不回传当前值 ⇒ 调用方必须再读，而读到的是更晚的状态。
- **提升层**：工具（写入并发契约）／可复用 Skill（反馈与评分落库）。

## r1334A-1 · 凭据只存引用不存值：每操作重解析是热更新机制，空值一律视为未配置（来源：deepseek-harness docs/subsystems/credentials.md，SHA 31d2fbcc）

- **★配置里只有引用，没有值**：settings 与 `cordis.yml` 只写环境变量名（`CredentialRef` 的构造即校验 shell 标识符语法，brand 防止与其他字符串混用），值由 provider（本地 provider 的层为 `env` / `file` / `project-env` / `user-env`）持有。
- **★每操作重新解析、禁止跨操作缓存**：消费者每次操作都 `resolve`，LLM 适配器每模型请求解析一次——**这就是热更新机制**：轮换后的凭据下一次请求即生效，无需重启。
- **★空值一律视为未配置**：`resolve` 跳过空值、`describe` 报 unconfigured；seam 级的这条规则让 `TOKEN=` 不会冒充"已配好"的密钥。
- **★`describe` 永不含全文**：只回 `configured` / `source` / `writable` / 可选 `masked` 预览；托管文件优先于启动环境，删除后回落到启动环境或 `.env`。
- **★变更事件只管已提交的托管源**：`set`/`unset`/存储中的外部编辑发 `credentials/reference-updated`；进程环境变化**不可观测、永不发事件**；监听者抛错或异步拒绝都被包含并记日志，不改已提交结果。
- **判据**：把解析值缓存在工具实例上 ⇒ 轮换后旧密钥继续用；把空串当有效值 ⇒ 所有"是否配置"判断假阳性。
- **提升层**：工具（凭据解析语义）／工作流（密钥轮换不重启）。

## r1334A-2 · 两个键空间两套规则：记录不可分层，唯一写路径是加锁的读改写（来源：同上 SHA 31d2fbcc）

- **★两个键空间回答两个问题、规则不同**：`CredentialRef`（这个环境变量名背后是什么）可分层，托管存储 → 进程环境 → `.env`；`CredentialKey`（这个插件为这个 id 持有什么）**不可分层**——授权记录没有"环境"可读，记录在不在就是全部事实。
- **★记录只有一条写路径 `modifyRecord(key, mutate)`**：串行化读改写，`mutate` 看到写独占瞬间的当前值，返回 `undefined` 表示不写、原记录不动；互斥在存储支持处**跨进程**成立——两个进程同时刷新同一个 refresh token，否则后写的会把先写的丢掉。
- **★读路径不解释 payload**：`readRecord` 原样返回 owner 写的内容，`GrantRecord` 不在读路径上解码；`listRecords` 只给地址与 tag，不含值。
- **★记录必须可枚举，引用必须不可枚举**：引用由 settings schema 告诉界面存在哪些，记录**没有这种发现路径**——不能列表的界面既看不到用户授权了什么，也找不到卸载插件留下的孤儿记录。
- **判据**：给记录再叠一层环境变量兜底 ⇒ "不存在"与"存在但空"无法区分；用"先 read 再 set"代替 `modifyRecord` ⇒ 进程交错时后写覆盖前写。
- **提升层**：工具（凭据存储契约）／工作流（token 刷新的并发安全）。

## r1334A-3 · 授权一键一并发：第二个调用者被拒而非合并，settled 覆盖含失败的所有终态（来源：同上 SHA 31d2fbcc）

- **★一键一并发**：`begin(request)` 若同 key 已有尝试在跑，第二调用者收到 `ALREADY_IN_FLIGHT` 被拒，**不是 join**——两个调用者会通过同一 flow 问两个不同的人，第二个人答的是第一个人的问题。
- **★`cancel(key)` 必须独立于请求自带的 signal**：request/response 传输用第二次调用答复"取消"按钮，手上没有第一次请求的 signal；没有独立 cancel，"取消"就是一个没人听的按钮。
- **★`NOT_COMMITTED` 是独立失败态**：flow 正常结束但**本次尝试内没提交任何记录**，不算 authorized——"流程跑完了"不等于"授权拿到了"。
- **★`authorization/settled` 对含失败的所有终态都发**：没发起这次尝试的界面（第二个浏览器标签页）只能靠它得知锁已释放；`registerFlow` 一键一 flow，重复注册报 `DUPLICATE_FLOW`——两个 flow 各写自己格式的记录，后跑的会让先跑的读到解不开的 payload。
- **判据**：把并发授权"合并成一次" ⇒ 第二个用户被静默当成第一个人的答复；只在成功时发 settled ⇒ 失败后界面永远停在"进行中"。
- **提升层**：工作流（授权编排）／工具（并发与事件契约）。

## r1345B-2 · 能力放置六级阶梯：先扩现成代码，新核心工具是最后一格（来源：同上；逐串命中 `Footprint ladder (take the highest rung that solves it): extend existing code → CLI command + skill → service-gated tool (check_fn answers reachability/opt-in, never per-session surface) → plugin → MCP server in the catalog → new core tool (fundamental, broadly useful, unreachable otherwise)` / `The core is a narrow waist; capability lives at the edges` / `Don't add core/plugin crossings: core never imports a specific bundled plugin, and plugins use only the published plugin API ... scripts/boundary_lint.py fails the test suite (not scripts/check) on new ones`）
- **★阶梯从轻到重，取"能解决的最高一格"**：扩现成代码 → 命令 + 技能 → 服务门控工具 → 插件 → 目录里的 MCP server → 新核心工具；只有"基础、普遍有用、别无他法"才落最后一格。
- **★门控工具只判"可达 / 是否授权"，不判"本会话该不该出现"**：把每会话裁剪塞进 `check_fn`，等于在工具面上加一个测不准的开关——工具集合随之抖动，缓存前缀也跟着碎。
- **★核心是窄腰**：核心永不 import 某个具体插件，插件只用已发布的插件 API；越界由 lint 在测试套件里挡、存量进 baseline，不靠评审记性。
- **★判据**：新能力先问三句——现成代码能不能扩？命令 + 技能够不够？已有入口是不是已经能做？三问中任一为"能"，就不许动核心。
- **★提升层**：工作流（能力落位决策）+ 工具（越界机检）。触发词：footprint ladder、narrow waist、service-gated tool、boundary lint。
## r1358A-3 · 审批类型必须端到端保留：exec 与 plugin 不得从 ID 反推（来源：docs.openclaw.ai/plugins/sdk-channel-plugins/approvals，2026-12-15 r1358A 实拉；全文见 references/knowledge-base.md 同编号节）
- **★`approvalKind` 全程透传**：原生客户端不得猜或改写 exec/plugin 路由；不同 kind 可暴露不同原生面；resolver 返回"先答者"为记录赢家，旧 `resolveMethod` 不得用于新原生动作。
## r1358C · flow 暴露成 MCP 工具时的四个环境开关（来源：docs.langflow.org/mcp-server，2026-12-15 r1358C 实拉；全文与逐串命中见 KB `r1358C-2`）
- **★`MCP_SSE_ENABLED=false` 只关旧 SSE（message 端点返 404，streamable 不受影响）**；**★`MCP_SERVERS_LOCKED=true` 只锁非超管改连接，不影响内置 flow-as-MCP**；**★`ADD_PROJECTS_TO_MCP_SERVERS=false` 阻止工具面随项目数膨胀**；**★stdio 环境变量走 `ENV_ALLOWLIST` 白名单**。**提升层**：工具（MCP 暴露面治理）。触发词：legacy SSE 404、MCP_SERVERS_LOCKED、ENV_ALLOWLIST。
## r1407A-2 · 启动级硬闸：读配置的人能改回去的限制不是闸门（全文见 `references/r1407A-2_启动级硬闸.md`，本行仅留路由）
