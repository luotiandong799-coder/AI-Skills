---
name: wb-tool-governance
description: >-
  设计工具调用的执行管线治理：谁能拦、拦了能不能被撤、需要确认时怎么放行、参数能不能被改写、结果能不能被替换。用于给自己写工具/钩子/审批链、判断一个拦截点该放在管线的哪一段、排查"插件互相打架导致拦截失效"、设计一次性授权与结构化拒绝、确定内容替换与机密性边界。触发词：执行管线、pre-execute、post-execute、guard、守卫单调、allowed-once、一次性放行、参数不可改写、finalizeContent、工具结果替换、内容替换不是机密性策略。
version: 1.0.0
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

## r1309A-2 · 动作级授权与参数三态（来源：Activepieces《Agent Tools》2026-12-14 实拉）
- 授权单位是单个 action（如 Send message），不是整个 app；`An agent given Send message can post to Slack and nothing else`。
- 参数三态：Let agent decide / Set value myself / Leave empty（`Nothing is sent`，≠ 用默认值）。
- 判据：钉不可协商字段（频道/收件人/目标表/环境），放开内容；授权表按"动作 + 字段档位"两列写。
- 触发词：individual actions not whole apps、pin what has to be exact、Leave empty。

## r1309B-1 · 审批卡的依据要上游显式传入（来源：n8n《Human-in-the-loop for tools》2026-12-14 实拉）
- 卡上自带 `$tool.name`（画布节点名）+ `$tool.parameters`（含 `$fromAI()` 模型填值）；`policyVersion`/`sourceClause`/`reviewRequired` 是示例字段、n8n 不提供。
- 只有上游节点主动传给 agent 才非空；agent 自己经向量库等工具取到的策略，这些字段**为空**。
- 判据：审批看到的依据 = 编排层选择展示的东西 ≠ 模型实际依据；模板固定三段（动作/依据/要求），依据缺值不许批准。
- 触发词：审批卡依据、policyVersion、sourceClause、字段为空、三段式审批消息。

## r1309B-3 · deny 规则的覆盖面按“名字形态”分叉（来源：Claude Code skills.md 111,634B 2026-12-14 实拉）
- 别名→连本体一起挡；未限定名→连嵌套 `apps/web:deploy` 一起挡；`anthropic *` 前缀不覆盖命名空间内 `anthropic-skills:pdf`；参数形态 `Skill(skill:name)` 覆盖全部叫法。
- allow 只免提示、**不收窄范围**（`Claude isn't limited to the skills they name`）；要收窄只能 deny。
- 覆盖面随版本变化（旧版不挡限定名写的嵌套技能）→ 旧结论视为未验证。
- 判据：禁用清单每条记“名字形态/意图挡哪些叫法/最后实测版本”，四种叫法各跑一次。触发词：deny 名字形态、allow 不是白名单、四形态实测。

## r1309C-3 · 守卫两轴评测与 headless 语义（来源：gstack README，SHA 12bdc2bb…，2026-12-14 实拉）
- 抓 930/948（98.1%，区间 97.0–98.8），同时误挡/误问 981/253,084（0.39%）⇒ 只报检出率是半张表。
- 样本 98% 来自 Terminal-Bench 2 容器 sysadmin 作业 ⇒ 检出率只在同类任务成立。
- headless 下 confirmation prompts 退化为 warnings，只有 hard blocks 停得住 ⇒ 无人值守“会问”= 放行。
- 落地：评测表三列——检出率（带区间）/ 误挡比 / 执行面（值守 vs headless）。触发词：destructive guard、两轴、0.39%、headless 确认变警告。

## r1312A-1 · 破坏性命令守卫：链式逐段 + 两档处置 + Windows 归一（来源：gstack careful/SKILL.md，SHA 634d0303…，2026-12-14 实拉）
- `&&`/`sudo`/`xargs`/`bash -c` 内每段单独匹配——只匹配行首命令，绕过成本只是加个 `sudo`。
- ask 档＝可挽回（非 scratch 的 `rm -r`、SQL DROP/TRUNCATE、强推、`reset --hard`、历史重写、DB reset、云删除、`kubectl delete`）；HIGH 硬拒只有四种：递归删 `/`、`~`、系统目录、`~/.ssh`；强推 main/master/默认分支；磁盘擦写。`--force-with-lease` **永不进 HIGH**（安全变体另算）。
- Windows 归一：大小写、命令位置别名（`ri`/`del`/`rd`/`erase`）、参数前缀 `-r`/`-fo`、cmd `^` 转义；覆盖 `Format-Volume`/`Clear-Disk`/`Clear-Content`/`[IO.File]::Delete`/`rd /s`。只认 `Remove-Item` 的守卫是装饰。
- 运行期拼命令（`-EncodedCommand`、`iex`、`Start-Process` 起 shell、`& $cmd`）看不见 ⇒ 匹配只减风险不作边界；硬保证靠 permission deny（`PowerShell(Remove-Item *)`）。
- 例外只放宽可重建物（`/tmp`、`mktemp`、缓存、`node_modules`/`dist`/`build`/`.venv`），**含 `..` 永不算 scratch**；项目 pattern 只增不减。触发词：链式逐段、HIGH 硬拒、force-with-lease 除外、PowerShell 别名归一、scratch 例外。

## r1312A-2 · 写边界 freeze：fail-closed + 先解析路径 + 尾斜杠 + 只限写（来源：gstack freeze/SKILL.md，SHA da4b5100…，2026-12-14 实拉）
- payload 解析失败＝**DENY**；只有"解析成功且无路径字段"才放行（`a boundary that fails open is not a boundary`）。
- 先解析成物理绝对路径：`~`、`..`、相对、任意深度 symlink、尚不存在目录；解析不了（symlink 环/换行/驱动器相对/超 4096 字符）拒绝。
- 边界带尾斜杠 `/src/`，否则 `/src-old` 也算进边界。只拦 Edit/Write/NotebookEdit，Bash/PowerShell 不受限 ⇒ **防误改不防绕过**。
- 边界是持久状态，结束会话不解除；设置走单一写入器，`FREEZE_BUSY` 时不许宣称生效、不许直写状态文件。触发词：fail-closed、symlink 任意深度、尾斜杠、只拦写工具、会话结束不解除。
## r1314C-3 · 交付闸与修复回执（KB 镜像）（来源：GitHub `tt-a1i/archify`·`README.md`，SHA `aff3d186b5924aca3e5fcc7b53de598f79c848bf`，2026-12-14 r1314C 实拉）
- 交付 = 原子替换：候选过 schema/布局/HTML-SVG/路由/间距全部门后才替换目标，否则保留上一版已验证产物。
- 失败回执只有四件：稳定规则码、精确主体、实测证据、受支持修复；只许按 supportedFixes 修，禁发明修法与无结构重试猜。
- 修正两轮上限，用完即停并如实报未过；视觉评审单列通道，不混机器门。
- 最后良好版保活（保存不完整/非法时继续显示已验版）；真值披露进产物（illustrative vs measured）；可选配置档 fail-closed。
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

## r1322A-3
- **★审计对必须被 commit/replay 边界包住**：`asked` 与 `decided` 是一对，所以请求只能在**打开的回合内**发；空闲态提问在写任何事件之前就拒。→ 判据：**回合外也能问 = 回放时对不上另一半，审计链断**。
- **★策略的强制点在服务层，不在应答者链里**：`never` 在水瀑布派发**之前**就定型为 `rejected`，后注册的 `prepend` 应答者绕不过；`ask` 在没有应答者时落到 fail-closed 的 `unavailable`。→ 判据：**靠“插一个更高优先级应答者”来兜底 = 策略可被插件覆盖**。
- **★记不进档就不返回结论**：任一条审计 append 提交失败，整个请求 reject——**不允许返回一个没进日志的决策**；反过来，提交点之后的旁观者故障不许反过来否掉请求。→ 判据：**先返回值再补日志 = 出了事没有依据可查**。
- **★审批请求不复制工具参数**：`ApprovalRequest` 有意不带 arguments，靠 `callId` 挂到**已经流式发出**的那次工具调用，避免第二份副本漂移；`displayReason` 只给人看（可本地化），`reason` 才是审计文本。→ 判据：**审批卡上再渲染一份参数 = 两份参数迟早不一致，用户批的和执行的不是同一件事**。
- **★策略取值只认日志最后一条**：`effectivePolicy` 读会话日志里最后一条 `approval/policy`，`setApprovalPolicy` 是唯一写路径，回放才能重建覆盖值；两种策略都整体进入运行上下文快照（不动系统提示节点）。→ 判据：**策略存在内存变量里 = 重开后权限状态回退**。
- **分工**：r1305A-2 管“只有一次性放行成立”的结果词汇；r1309B-1 管审批依据要上游带入；本条管**审批的时序、强制点与记档完整性**，重叠约 30%。→ **提升层**：工具（审批服务的三条硬线）／工作流（回合内才问、策略改走日志）／可复用 Skill（四问：在回合里吗、谁强制策略、记档成功了吗、参数只有一份吗）。触发词：open turn required、idle ask rejects、policy before waterfall、unlogged decision rejected、callId not arguments、last policy event。

## r1322B-2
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

## r1358A-3 · 审批类型（exec / plugin）必须端到端保留（来源：https://docs.openclaw.ai/plugins/sdk-channel-plugins/approvals，2026-12-15 r1358A 实拉原文）
逐串命中：`approvalKind` / `Preserve the delivered approval id kind end-to-end` / `Native clients should not guess or rewrite exec vs plugin approval routing from channel-local state` / `Different approval kinds can intentionally expose different native surfaces` / `returns the recorded winner when another surface answers first` / `new native actions must not use it or infer kind from an ID` / `policy checks should use the nested request payload` / `createdAtMs` `expiresAtMs` `set to zero`

- **类型是一等字段，不是可从 ID 反推的副产品**：原生客户端必须把 `accountId` 与 `approvalKind` 一路透传到共享审批服务；不得根据 ID 猜 exec/plugin。
- **不同 kind 可有不同原生面**：例如 Matrix 对 exec 与 plugin 走同一套 DM/频道 + 反应式 UX，但认证可按 kind 分；Slack 两种 kind 都保留原生路由。判据：审批入口差异要显式按 kind 声明，不靠"大多数情况一样"。
- **并发审批以先答者为记录赢家**：`resolveApprovalOverGateway` 返回已记录的赢家，另一个面后答不覆盖；新原生动作不用旧 `resolveMethod` 参数。
- **重建立终态通知时策略校验读嵌套 payload**：无缓存 pending 时按已解决事件重建，`createdAtMs`/`expiresAtMs` 置 0，策略判断应读 `request` 载荷而不是外层时间字段。
- 判重说明：库内 `approvalKind` 零命中（此前审批节只落过 allow once/always 与批准面），本条为纯新增。
## r1358C-2 · 把 flow 暴露成 MCP 工具时的四个环境开关（来源：https://docs.langflow.org/mcp-server，2026-12-15 实拉原文）
逐串命中：`Set LANGFLOW_MCP_SSE_ENABLED=false to return 404 from the legacy SSE transport and its message endpoint` / `Streamable HTTP is unaffected` / `LANGFLOW_MCP_SERVERS_LOCKED=true` / `Superusers retain full access to MCP server configuration` / `Locking the MCP server configuration for users does not disable Langflow's built-in MCP server for serving flows as MCP tools` / `LANGFLOW_ADD_PROJECTS_TO_MCP_SERVERS` / `Comma-separated allowlist of environment-variable names an MCP stdio config may set`

- 关旧传输：SSE 与 message 端点 404，streamable 不受影响。
- 锁配置：非超管不能改 MCP 连接，超管照常；不影响内置 flow-as-MCP。
- 关自动生成：新项目不再自动配 MCP server，工具面不随项目数膨胀。
- stdio 环境变量白名单：逗号分隔名单，多租户必收紧。
- 判重说明：库内 MCP 治理条目覆盖"工具白名单/审计/审批"；本节四条环境级开关为工具面治理的具体档位，零命中。

## r1407A-2 · 启动级硬闸：读配置的人能改回去的限制不是闸门

- 全文：`references/r1407A-2_启动级硬闸.md`（2026-12-17 r1407A 实拉，来源 docs.openclaw.ai 自动化文档）。
- 写配置的人能顺手改掉的限制只是默认值；硬闸要落在**启动环境**（`OPENCLAW_DISABLE_CRON_HOST_EXECUTION=1`，网关配置改不了，须改启动环境并重启），挡在能力装配处而非运行时报错；它拒 command/script payload、condition trigger、`on-exit`、网关托管 `stream`，但**不治理 agent turn 工具、不做文件系统隔离**——关掉≠隔离。
## r1413A-3 · 归属/命名冲突走"自办优先→专道申索→公开单据脱敏"三级阶梯（来源：https://docs.openclaw.ai/clawhub/namespace-claims.md，4,167B，2026-12-18 r1413A 实拉；逐串命中 `First confirm that you are publishing with the owner that matches the namespace` / `If you can manage the current owner, fix the namespace directly` / `Do not put secrets or private proof in a public GitHub issue`；全库 `举报通道` 1）
- **★阶梯**：① 先自查是不是自己**用错了归属者**（scoped 名必须由匹配 owner 发布）——多数冲突在这一步就消失；② **能自己改就自己改**（改名/转移/隐藏/删除），不要开单；③ 只有"管不到当前 owner"或"需第三方裁决"才升级到专用申索通道；④ 未知归属的紧急漏洞走披露通道，不走申索，也不走普通举报。
- **★举证规则**：只用公开可核证据（GitHub 组织/仓库/维护者历史、官方文档点名、域名或官方邮箱、包注册表 scope 控制、商标/更名公告），并**逐条说明这条链接证明了什么**——裁决者不该需要任何私密凭据才能看懂。
- **★脱敏红线**：公开单据里禁放 API token、签名密钥、DNS challenge token、合同、身份证件、私有安全报告、客户数据；确有敏感证据走私密通道。
- **提升层**：工作流（把"命名/归属冲突"变成可复用处置路径，避免一遇重名就升级成争吵）。
- 触发词：重名技能、归属争议、命名空间、申索、商标、公开举证、脱敏。
## r1417A-1 · 按模型压 exec 天花板：只收紧不放开，能压过 per-run 覆盖与 full 权限会话（来源：https://docs.openclaw.ai/gateway/config-tools/tool-policy.md，28,235B，2026-12-18 r1417A 实拉；逐串命中 `The ceiling only restricts: the lower security level applies, allowlist misses stay denied when either side denies them, a human ` / `It caps per-run `/exec` overrides and full-permission sessions too` / `Full selects tools; it does not grant`；全库 `只收紧` 2 处均为弱相关）
- **★ceiling 是"取低不取高"**：给某 provider 或 `provider/model` 配 `exec.mode`，是给这一路模型的行为**加盖上限**——安全级更低者生效；任一侧 deny 的 allowlist 项一律仍 deny；人类的 `ask` 压过 reviewer 的 `auto`；配了 `ask:"always"` 就每条命令都问。
- **★它能压过的两类"绕过"**：per-run `/exec` 覆盖指令、以及 full 权限会话。也就是说"我这次手动提权"和"这个会话本来是 full"都不能突破模型级上限。
- **★典型用法是"只给弱模型上审查"**：全局 `exec.mode:"full"`，仅对 `local-llm/small-model` 配 `exec.mode:"auto"`，让这一路走 exec reviewer（reviewer 模型取 `tools.exec.reviewer.model`，未设则用该 agent 主模型）。
- **★profile 是选工具不是给权限**：`full` 只是不做核心过滤，不等于获得 Full access 执行权；目录里有这个条目也不等于它已配置/已连接/已授权。
- **判据**：说"这个模型权限和那个一样"之前先看有没有按 provider 配的 ceiling；说"我提权了所以能跑"之前先看有没有模型级上限压着。
- **与既有条分工**：既有 toolsBySender 三条讲"按人交集"，本条讲**按模型盖天花板**，重叠约 20%。
- **提升层**：工具（模型级权限上限）／工作流（弱模型加审）。
- 触发词：exec ceiling、按模型限权、per-run 覆盖、full 权限会话、profile 不等于权限。

## r1418A-2 · 定时任务里的"命令作业"在网关里跑，不走 agent 的 exec 审批（来源：https://docs.openclaw.ai/cli/cron.md，47,043B，2026-12-18 r1418A 实拉；逐串命中 `Command jobs run in the Gateway, not through agent` / `Creation and managing other jobs require` / `CLI scratch commands still request`；全库 `命令作业` 0）
- **★原文**：`Command jobs run in the Gateway, not through agent tools.exec or its approvals.` → 命令类定时作业是一条**绕开工具审批链**的执行通道：能建命令作业的人，等于拿到了直接执行权。
- **★权限两档**：`operator.write` 的 owner 可以 run / edit / pause / resume / remove **自己**的作业；**创建作业**与**管理他人作业**要 `operator.admin`。CLI 的 scratch 命令仍要 `operator.admin`，而 owner 直接写 scratch 只要 `operator.write`。
- **★判据**：审"谁能在这台机器上执行命令"时，必须把**定时作业创建权**算进执行面；只审 agent 工具白名单会漏掉这条旁路。
- **与既有条分工**：既有条讲 agent 侧 exec 天花板与 toolsBySender 交集；本条讲**网关侧的执行旁路**，重叠约 15%。
- **提升层**：工具（治理面枚举）／工作流（权限评审清单）。
- 触发词：命令作业绕过审批、operator.write、operator.admin、谁能执行命令、定时作业权限。

## r1421B-2 · 策略检查只管"配置一致性"，四条边界必须写在结论里（来源：docs.openclaw.ai `plugins/reference/policy` 3,972 B，2026-12-18 r1421B 实拉；逐串命中 `Policy stores authored requirements in` / `reports drift through` / `The evidence records additive` / `These checks observe config conformance only; they do not read runtime approval state or add runtime enforcement` / `Runtime agent ids that are not explicitly listed in` / `checked against inherited global/default posture rather than silently passing with no evidence` / `it uses policy rule metadata to verify that the checked policy is not missing or weaker than the authored baseline`）
- **★它做的是"声明 vs 配置"的比对，不是运行态审计**：不读运行期审批状态、不看活容器、不检查原始日志/转录/记忆文件/密钥/个人数据，**也不提供运行时强制**。→ 判据：**"策略检查通过"只能写"配置合规"，不能写"系统安全"**；把配置合规当运行态保证是这类工具最常见的误读。
- **★加白要按"放宽"记账**：证据里单独记录 `alsoAllow` 的**新增项**，因为它会扩大有效工具面；审计清单必须区分"收紧项"与"放宽项"，否则一次加白会把整份策略的松紧比改掉而没人发现。
- **★未列名的 agent 不许静默通过**：运行期存在但没写进 `agents.entries.*` 的 agent，按**继承的全局/默认口径**检查并出证据，而不是因为没有专属规则就判通过。
- **★基线比较只比"没变弱"**：策略文件对基线的比较是配置级比对——检查被检策略**没有缺项、没有比基线更弱**，不检查运行时、凭据与密钥值；干净检查会产出 policy/evidence/findings/attestation 四类哈希供留档。
- **与既有条分工**：既有条讲工具白名单、exec 天花板与网关旁路；本条讲**策略引擎自身的断言边界**，重叠约 25%。
- **提升层**：工具（治理证据口径）/ 工作流（审计结论措辞）/ 可复用 Skill（"合规≠安全"的表述模板）。
- 触发词：配置合规不等于运行态、alsoAllow 记放宽、未列名 agent 不静默通过、基线只比不变弱、attestation 哈希。

## r1422C-1 · 操作终端是不受限宿主壳：开关能热关、旧会话不复活、与 agent 沙箱互斥（来源：docs.openclaw.ai `web/control-ui/panels`，39,046 B，2026-12-18 r1422C 实拉全文；逐串命中 `an unconfined host shell that inherits the Gateway process environment` / `closed sessions do not return` / `cannot change it; change the launch environment and restart the Gateway to change it` / `OpenClaw refuses terminal sessions for agents with`）

- **★终端是宿主权限本身，不是"一个方便的工具"**：`an unconfined host shell that inherits the Gateway process environment`——网关能读的凭据它都能读、网关能写的配置它都能写，而且**直接写文件绕过 `OPENCLAW_CONFIG_READONLY` 这类配置级只读**。→ 判据：给"人工接管壳"定级时按**宿主权限**定，不按聊天工具定；能开终端的人 = 能改这台机器的人。
- **★关是热生效、且是"取消"不是"挂起"**：关闭开关立即关闭已附着、已分离、会话持有的终端并**取消待开**；重新开启只允许新会话，`closed sessions do not return`；UI 要重载才拿到更新后的内容安全策略。→ 判据：把终端当"会被随时收回的租约"，不要当可恢复的持久会话；脚本别假设自己跨开关存活。
- **★部署级一票否决只认启动环境**：`OPENCLAW_DISABLE_GATEWAY_LOCAL_TERMINALS=1` 在进程环境里设，`cannot change it; change the launch environment and restart the Gateway to change it`；它只挡网关本地终端，**保留已连接节点上的授权终端**。→ 判据：真正不想让人拿到宿主 shell 的场景，靠启动环境而不是配置项；"挡住网关本地"≠"挡住所有节点"。
- **★与 agent 沙箱模式互斥**：`OpenClaw refuses terminal sessions for agents with` `sandbox.mode: "all"`，且把活跃 agent 改成该模式的瞬间会关闭它已有的与在飞的终端会话。→ 判据：加强隔离的动作要预期"手头那台终端会断"，先保存再改。
- **判重**：`OPENCLAW_DISABLE_GATEWAY_LOCAL_TERMINALS`、`closed sessions do not return` 全库 0 命中；与 wb-tool-governance `r1407A-2 启动级硬闸` 同族（都讲"配置改不了的闸"），重叠约 45%，本条增量是**交互式终端这一执行面的开关语义**（热关即取消、旧会话不复活、UI 需重载）与**和沙箱模式的互斥**。
- **提升层**：工具（终端执行面治理）／可复用 Skill（宿主壳定级与租约心态）。触发词：operator terminal、宿主 shell、gateway.terminal.enabled、热关闭、旧会话不复活、sandbox all 拒开、配置只读可被绕过。

## r1423A-3 · 配置来源按"离工作目录越近越不可信"分级：优先级链 + 命名空间剥夺 + 不展开（来源：docs.openclaw.ai `help/environment` 34,666 B，2026-12-18 r1423A 实拉全文；逐串命中 `It does not override. OpenClaw ignores provider credentials and protected runtime controls from this file` / `because it is untrusted input` / `OpenClaw's dotenv loader does not expand environment variable values` / `and emits a warning` / `These children do not inherit provider credentials, application tokens, proxies, runtime injection variables, or arbitrary application settings`）

- **★优先级是五层，且"低层不覆盖高层"是设计而不是巧合**：进程环境 > 当前工作目录 `.env` > 全局 `.env`（`~/.openclaw/.env`，推荐放 provider key）> 配置里的 `env` 块（仅在缺失时填）> 可选的登录 shell 导入（只补缺失的键）。→ 判据：**排障时先问"这个值是从哪一层来的"**，因为同名变量在五层里可能只有一个生效；"我明明写进 .env 了"通常意味着被更高层盖住。
- **★工作目录 `.env` 是"半信任"：它不能覆盖，还必须放弃整个命名空间**：该文件不覆盖已有值，且**provider 凭证与受保护的运行时开关会被忽略**；更硬的一条是工作区内的 `.env` 会**整段丢弃 `OPENCLAW_*` 命名空间，因为它是不可信输入**。→ 判据：**把"项目本地配置"当成可能被仓库内容污染的攻击面**——能改运行时行为的开关，只允许放在受信位置（全局 `.env` / 配置）。
- **★dotenv 不做变量展开，路径要给"已解析的绝对路径"**：`OPENCLAW_WORKSPACE_DIR=${XDG_CONFIG_HOME}/workspace` 在运行时 `.env` 里会保持字面；`OPENCLAW_WORKSPACE_DIR` 也不展开前导 `~`（直接走 `path.resolve`），而 `OPENCLAW_STATE_DIR` 与 `OPENCLAW_CONFIG_PATH` 会展开 `~`。→ 判据：**同名族变量的展开规则可以不统一**，写路径前先确认这一个变量是否展开。
- **★缺失变量保留字面并告警，不是静默变空**：缺失或空值时配置里仍显示 `${VAR_NAME}` 并发出警告，需要值的使用方按"不可用"处理；要字面量就写 `$${VAR_NAME}`。→ 判据：**"配置里看着有值"与"运行时真的有值"是两件事**，占位符残留必须在启动日志里被看见。
- **★宿主自己拉起的子进程拿最小环境**：诊断/锁身份检查用的原生工具只带可执行路径、系统引导目录、临时目录与 locale/时区，**不继承 provider 凭证、应用 token、代理、运行时注入变量**。→ 判据：**降权要从"给子进程什么环境"开始**，而不是只在文档里写"请勿泄露"。
- **判重**：`OPENCLAW_LOAD_SHELL_ENV`、`shellEnv` 全库 0 命中；五层优先级链与"工作区 `.env` 剥夺命名空间"全库 0 命中；与既有"只读配置/不可变配置"（Nix 模式）不同轴——那条管**能不能写**，本条管**从哪读、谁的读优先、读不到怎么办**，重叠约 15%。**提升层**：工具（配置加载契约）/ 工作流（排障顺序）。
- 触发词：配置优先级、五层环境、工作目录 .env 不可信、命名空间剥夺、dotenv 不展开、绝对路径、占位符残留告警、子进程最小环境。

## r1423B-1 · 权限模型换代时"新权限先停用＋逐条精确重批"：旧护栏不下线，复核没跑完就不放行（来源：docs.openclaw.ai `cli/file-transfer`，3,785 B，2026-12-18 r1423B 实拉全文；逐串命中 `Older positive permissions stay inactive until this review finishes` / `Require exact reapproval` / `records the exact node, command, requested path`）
- **★要点**：迁移不是"把旧授权顺手翻译成新格式"，而是**旧的正向权限在复核完成前一律保持 inactive**——宁可暂时不能做，也不让模糊授权继续生效（fail-closed）。与此同时 **deny 规则、大小限制、symlink 设置全程继续生效**：换权限模型**不等于既有的负向护栏跟着停摆**，两道一起打补丁会留下空档。
- **★三个操作面各有用途**：`--dry-run` **只走一遍提示、打印计划、不写配置**（先看会问什么）；`--json` **只列未复核的权限然后退出**（可脚本化做"还剩几条待复核"的门禁）；交互式逐条给结果，选 `Require exact reapproval` 会**移除那条模糊权限**，下次真正用到时**只提示一次**，并记录**精确的 node、command、请求路径与解析后的目标**。
- **★命令自己的运行前提也要 fail-closed**：`gateway.mode` 为 `remote`、或 OpenClaw 配置非法时，命令**拒绝运行**——不跨机、不在坏配置上改权限表。
- **判重**：全库 `approvals migrate` / `exact reapproval` **0 命中**；与既有"最小权限/工具白名单/高风险操作人工审批"不同层——那些管**授予什么**，这条管**换模型时存量授权怎么迁**。**提升层**：工具（`--dry-run`/`--json` 门禁）/ 可复用 Skill（"迁移期默认停用＋逐条精确重批"）。触发词：approvals migrate、inactive until review finishes、Require exact reapproval、dry-run only prints the plan、gateway.mode remote 拒绝、deny 规则继续生效。
## r1425C-1 · 技能上架前的准入是"三线并行 + 任一不通即拒"，不是一条 AI 审核

- **★上架准入是三条独立流水线，必须全过**：内容合规过滤 · **深度漏洞扫描** · **模型安全评估**，**全通过才自动上架，任一不通即刻拒绝**。→ 判据：只做"内容合规+AI 语义审核"是把安全外包给了一个模型；漏洞扫描与模型安全评估是两条不同的失败面，缺一条就等于没准入。
- **★发布者身份先实名，且发布通道不止网页**：实名（人脸核身、加密存储、仅用于身份核实）后才可发布；**网页 / CLI / Agent 自动化**三条通道等价，**全程版本可追溯、可随时回滚**。→ 判据：能回滚才敢自动化发布。
- **判重**：`三线并行`/`科恩`/`云鼎` 全库 0 命中；本条落"上架准入的分线判据"，与既有"技能编写规范"不同层。**提升层**：工具（技能入库/分发检查单）/ 工作流（发布前三关）。
- 触发词：三线并行准入、漏洞扫描、模型安全评估、实名发布、CLI/Agent 发布通道、版本可追溯可回滚、SkillHub。

## r1425C-2 · 插件加固落在两个作用点：渲染层隔离与宿主依赖底限

- **★插件生态的加固方向是"隔离 + 依赖检查"两条**：新的 alpha 版本收紧 **Web 插件的 JS/CSS 隔离**，并在 **内核层加依赖检查**，同时抬高了宿主运行时底限（Node 24.9+）。→ 判据：装第三方插件前要问两件事——它跑在什么隔离里、宿主版本是否满足它的依赖底限；**隔离没收紧的宿主上，插件等同全权代码**。
- **★风险口径要区分"发布者声明的兼容性"与"宿主强制的最低版本"**：底限是宿主侧拒绝启动的条件，声明是发布者自述；两者不一致时以宿主判据为准。
- **判重**：`CSS 隔离`/`Cordis` 全库 0 命中；本条只落"加固作用点与安装前两问"。**提升层**：工具（插件评估项）/ 工作流（安装前检查）。
- 触发词：插件隔离、JS/CSS 隔离、内核依赖检查、Node 版本底限、宿主兼容判据。

## r1426A-1 · 开关类状态守四条：真布尔 · 先落盘再动内存 · 串行一次一个 · 损坏状态不当"没记录"（来源：GitHub `ycnaFancy/dsh-mcp-switch` README SHA `55cd0651`，2026-12-18 r1426A 实拉）

- **★`enabled` 必须是真布尔，类型宽容就是事故**：缺失、`"false"`、`0`、`null`、拼错的 `enable` 全部 400。原文自述曾因缺键被当成"开"，**207 个工具一次性塞回上下文**。→ 判据：布尔开关只接受 `true`/`false`，其余一律拒绝并报错，不做"猜方向"。
- **★先落盘，再动内存**：写 `state.json` 失败时请求失败并回滚内存 entry，不允许出现"200 ok 但其实没记下来"。→ 判据：持久化是前置条件，不是后置步骤。
- **★一次只切一个，且所有碰状态文件的路径（含启动恢复）走同一条串行队列**：两路 toggle 并发各自读同一份旧快照，会让内存与磁盘分叉，重启按磁盘恢复就变成"自己又开了"。
- **★损坏的状态文件绝不当"没记录"**：解析失败先试 `.bak`，仍失败则带 `warning` 上报并让 `reconcile()` 直接跳过——否则空记录会把用户关掉的 server 全部挂回。
- **判重**：`幽灵挂载`/`真布尔` 全库 0 命中；与 r1421 系「配置缺失 fail-closed」分工——那条讲缺配置不猜默认值，本条讲**状态文件读坏不猜"空"**。**提升层**：工具（开关实现）/ 工作流（重启对账）。
- 触发词：enabled 真布尔、先落盘再动内存、serialize 队列、状态分叉、state.json 损坏、空记录全挂回、207 个工具。

## r1426A-2 · 等"握手结算"不等固定秒数；幽灵挂载要 remount 后重测；关掉只省 schema 不保证进程不跑（来源同上）

- **★等待用结算信号，不用固定超时**：冷启动列 207 个工具实测 3.8s，旧的 3s 预算让每次 ON 都记成 `0/0`。→ 判据：有历史度量给 12s、从未测过给 8s，且以 settled 为终点，不以秒数为终点。
- **★幽灵挂载自愈**：fiber 在、工具数却是 0 时，摘干净 → 等 fiber 落地 → 挂回，再测一次，而不是直接报失败。
- **★边界必须写明**：关掉只保证省 schema，**不保证进程不跑**（自带懒加载的插件被调用时会把 server 拉起来）；开启的代价是一次真实握手 1–3s，冷启动更久。
- **判重**：`幽灵挂载` 0、`增长门控` 0。**提升层**：工具（开关语义）/ 工作流（度量口径）。
- 触发词：等握手、settled 预算、3.8s、幽灵挂载 remount、关掉只省 schema、懒加载拉活。

## r1426A-3 · 运行上下文"每步重算、空闲即消失"；成本提示自带静默条件；降级只降读类（来源：GitHub `ycnaFancy/dsh-remember-agents` SHA `4ad88cc2`，2026-12-18 r1426A 实拉）

- **★上下文片段按每步重算注册，空闲时返回空文本**，该段自动从上下文消失、不占常规 token；有活着的子 agent/后台任务才出现（每组上限 12 条）。→ 判据：常驻提示必须为"无内容"留一个空返回，否则它自己变成固定开销。
- **★成本提示的两个阈值与一个静默条件**：每轮工具调度次数 ≥20 **或** 进入上下文字符 ≥80,000，先到即触发，**每轮最多一次**；**已经派发过子 agent 则全程静默**（此时再提示只是噪音）。
- **★降级只降读**：达到阈值后只对**下一次读类工具调用**生效，写盘、命令执行、状态查询不受影响。→ 判据：限流要按影响面限域，不做全局刹车。
- **★提示的注入方式**：以用户角色消息注入但带单独来源标记，客户端按上下文行过滤，不打断会话；排障时才让它出现在聊天区。
- **判重**：`只降读`/`静默条件`（后者仅 r1058C 的安全告警静默，语义不同）。**提升层**：模型（每步可见运行态）/ 工具（成本闸门）/ 工作流。
- 触发词：每步重算上下文、空闲即消失、dispatchThreshold 20、costThreshold 80000、每轮一次、派子 agent 就静默、只降读类。

## r1426A-4 · 找本机程序用四级降级、按角色不写死路径、工具默认只挂最小面（来源：GitHub `ycnaFancy/dsh-local-apps` SHA `b9b3d28a`，2026-12-18 r1426A 实拉）

- **★依赖/程序解析是四级降级**：缓存 → 本机索引（Everything IPC）→ 限定目录扫描 → **只读**卸载项表；命中即用，不重复安装。反例就是"AI 最爱干的事：给你装第三份 ffmpeg"。→ 判据：任何"装一个工具"之前先走完这四级。
- **★按角色/别名定位，不硬编码绝对路径**：`app_find` 支持角色、别名、可执行名三种找法。
- **★工具面默认最小**：默认只挂 `find_files`，其余按配置显式开启；状态查询要报"已探测程序数 / 索引可用性 / 下载器 RPC / 缓存路径与年龄"。
- **★副作用边界**：程序缓存写插件自有目录，不动系统注册表、不改第三方程序配置。
- **判重**：`四级降级` 仅命中上下文多分辨率（不同域）；`apps-cache`/角色定位全库 0 命中。**提升层**：工具（本机程序解析）/ 工作流（先查再用）。
- 触发词：不重复装 ffmpeg、先查本机索引、Everything IPC、app_find 角色、工具默认最小面、缓存年龄。

## r1426B-1 · 卡在"截止时间"上的交互，根因常是每次重启进程；常驻 worker + 三层降级 + 兜底预算（来源：GitHub `ycnaFancy/dsh-file-apps-cache` README，2026-12-18 r1426B 实拉）

- **★先算"冷启动成本 vs 宿主给的截止时间"**：Windows Shell 关联查询每次右键都新建临时目录 + `Add-Type` 编译一小段 C#，单次 950–1250 ms，**超过上下文菜单提供者 1000 ms 的截止**，于是列表空/出提示。行为本身没错，错在**把冷启动放进了一个有截止的同步路径**。→ 判据：任何"点了菜单才跑"的查询，先量冷启动耗时，再对照调用方截止。
- **★解法是常驻 worker 复用进程**：首次 45–161 ms、热查询 43–59 ms，量级差 20 倍。
- **★三层降级必须同时写死**：worker 不可用→退回原慢路径；并发慢查询→允许被抢跑的结果填补；按扩展名缓存最近结果。
- **★兜底预算**：worker 超过 800 ms 无响应即降级，**绝不让降级本身把菜单拖死**。
- **★卸载要还权**：恢复宿主原有 `fileApplications` 行为并关闭 worker，插件不该留一个常驻进程在后台。
- **判重**：`兜底预算`/`右键菜单` 全库 0；`常驻 worker` 仅命中停机排空（不同域）。**提升层**：工具（进程复用）/ 工作流（延迟预算表）。
- 触发词：右键打开方式空白、Add-Type 编译慢、1000ms 截止、常驻 worker、抢跑结果、800ms 兜底、卸载还原宿主。

## r1426B-2 · 补丁式配置会被"整体替换"吞掉；写盘冷却保留最后一次；加载标记与日志分开排障（来源：GitHub `ycnaFancy/dsh-active-workspace-pin` README，2026-12-18 r1426B 实拉）

- **★patch loader 整体替换 config**：新增键必须**显式写进 patch 文件**，否则默认值也一起消失。→ 判据：给配置打补丁前确认语义是"合并"还是"替换"；替换语义下必须写全量。
- **★配置容错要有三档、且要能说明档次**：未知键忽略、无效数值钳到下限、字符串形式的布尔规范化——而不是整个配置报废。
- **★写盘要冷却，且只保留最后一次**：全局 `cooldownMs` 2.5s、同一目标 8s，短时间多次请求合并为最后一次。→ 判据：排序类副作用（置顶/重排）必须节流，否则日志与磁盘被自己刷爆。
- **★"模块加载了"≠"配置读到了"≠"事件挂上了"**：三者独立，排障先看 `*-loaded.json` 加载标记，再看日志里的 `config-invalid` 与事件行。
- **★事件监听要全局模式**：普通监听收不到宿主广播的会话事件，只能靠轮询兜底；委托产生的事件要显式跳过，否则自己被自己的动作再触发一次。
- **判重**：`加载标记` 0 命中；与既有「配置文件恢复优先级」不同层——那条讲读哪份，本条讲**补丁语义与排障三分**。**提升层**：工具（配置加载）/ 工作流（排障顺序）。
- 触发词：整体替换 config、新增键必须显式写、未知键忽略、数值钳下限、写盘冷却 2.5s、只保留最后一次、loaded.json、事件全局模式。

## r1426B-3 · 内存涨与不还是两个正交成因，要分开治；回收脚本自身要设增长门控（来源：GitHub `ycnaFancy/dsh-renderer-memory-guard` README，2026-12-18 r1426B 实拉）

- **★先把"涨"和"不还"分开**：长会话 JS 堆约 300 MB，renderer 私有内存可到 1.6 GB+；其中**合成层 texture**（`overflow-y:auto` 让 Chromium 为整段消息建一张撑满全高的贴图，69 条消息 ≈ 43000px ≈ 259 MB，极长会话 1.15 GB）与**堆外分配器页**（Blink/PartitionAlloc/Skia 的页只在有人主动要回时才归还 OS）是两个独立来源。→ 判据：内存问题先按"分配侧 / 归还侧"二分，再各配一种手段。
- **★治涨：钉住滚动容器样式**（`overflow-y:hidden !important` + 自己补 wheel/PageUp/PageDown/Home/End/方向键滚动，先放行宿主滚动、`setTimeout` 检查 `scrollTop` 未变才自己滚）。实测合成层像素 9163 万→969 万（约 350 MB→37 MB），视觉与交互不变，卸载即恢复。
- **★治不还：主动触发一次压力通知 + GC**（`Memory.simulatePressureNotification{critical}` + `HeapProfiler.collectGarbage`），实测 1665.6 MB→1122.7 MB（-542.9 MB），30 秒未回升。
- **★回收脚本必须设增长门控**：`--min-growth` 默认 30 MB、`--force-every` 默认 3 分钟，避免对已经平坦的堆空转（连跑两轮 171.4→171.1 MB）。
- **★"恢复页面"用错手段会制造更大的故障**：对 browser-level `Page.reload` 实测让 renderer 一秒内崩溃，正确做法是关掉 `dsh-app` target 由宿主重建页面，`--auto-revive` 因此默认关闭；单实例锁要能接管**已死 PID 的陈旧锁**（与 r1259C「陈旧锁不是存活证据」互补：那条讲别把锁当活着，本条讲可安全接管）。
- **判重**：`合成层`/`增长门控`/`堆外分配器` 在"桌面渲染内存"语境 0 命中。**提升层**：工具（内存治理件）/ 模型（长会话可用窗口）/ 工作流（泄漏排查两分法）。
- 触发词：长会话内存暴涨、overflow-y auto 合成层、350MB 降到 37MB、堆外页不归还、压力通知 GC、增长门控 30MB、Page.reload 崩 renderer、接管陈旧锁。

## r1426B-4 · 界面操作"做成了"要用像素指纹证明；三项直觉判据全被实测证伪（来源：GitHub `ycnaFancy/douyin-auto-publish` README，2026-12-18 r1426B 实拉）

- **★状态校验换成像素指纹**：本地 png 与平台槽位缩略图各算 64 位 dHash，**汉明距离 ≤8 才算同图**。被实测证伪的三种"看起来成功"：弹窗关了、按钮亮了、尺寸对了。→ 判据：判断"图/封面/附件真的上去了"，要比内容，不比界面征候。
- **★输入通道要按控件类型选，选错就静默失败**：React + Ace 这类 SPA 里 `el.value = x` 写不进去、`execCommand` 也不认，必须走真实输入通道。
- **★点击通道同理**：点封面块要用**页内合成 click**，点弹窗里的「完成」必须用**真鼠标**；反过来就"点了没反应"。
- **★同构元素靠结构定位，不靠选择器**：横竖两个封面槽位 className 完全一样，按选择器取必然错位。
- **★默认停在不可逆动作之前**：填完标题/简介/封面/合集后停在发布按钮，用户当轮明确说"发"才点，并核对结果——与"高熵/不可逆操作人工确认"同一条纪律。
- **★运行态与凭据不入库**：专用 profile（约 1 GB）、含明文 `sessionid` 的 cookie 备份、闸门计数，全部首跑生成、`.gitignore` 排除；doctor 的登录态检查会给**假阴性**，以"能读到内容管理页正文"为准。
- **判重**：`像素指纹`/`汉明距离`/`合成 click`/`execCommand` 全库 0；`感知哈希` 既有 7 处均为缓存/前缀哈希语境，非图像等价校验。**提升层**：工具（浏览器自动化校验）/ 工作流（不可逆动作停手）/ 可复用 Skill（判据表写法）。
- 触发词：像素指纹、64 位 dHash、汉明距离 8、弹窗关了不算成功、execCommand 不认、合成 click vs 真鼠标、同 className 两槽位、停在发布前、doctor 假阴性。

## r1426C-4 · loopback 会被系统代理例外规则吃掉；调试端口只绑本机、只读自己拉起的进程（来源：GitHub `ycnaFancy/dshlauncher` README「启动参数」，2026-12-18 r1426C 实拉）

- **★本机回环也可能走代理**：系统代理的 `ProxyOverride` 里含 `<-loopback>` 时，**loopback 例外被取消**，应用连不上自己的本地端口。→ 判据：拉起本机进程做自检时显式带 `--no-proxy-server`，不要假设 127.0.0.1 一定直连。
- **★调试端口的三条纪律**：只 `127.0.0.1` 监听、只用于读**本进程刚拉起的那个实例**的页面状态、不扫描网段不探测其他主机不连接不属于自己的进程。
- **★必须以子进程方式拉起、带独立 `--user-data-dir`**：否则 Electron 落到 `%APPDATA%` 下另开一份，配置与会话全跑偏。
- **★清掉继承来的环境变量**：`ELECTRON_RUN_AS_NODE`、`ELECTRON_NO_ATTACH_CONSOLE` 会让子进程行为完全变样，启动前必须剔除。
- **★窗口句柄不能当就绪信号**：骨架屏也有句柄，靠句柄判断必然误判（就绪判据见 r1426C-1）。
- **判重**：`<-loopback>`/`--no-proxy-server` 全库 0 命中。**提升层**：工具（进程拉起参数）/ 工作流（自检可达性）。
- 触发词：本地端口连不上、ProxyOverride loopback、no-proxy-server、调试端口只绑 127.0.0.1、独立 user-data-dir、ELECTRON_RUN_AS_NODE、句柄不等于就绪。

## r1427C-2 · 人工排队要"三段确认 + 响应窗口"，且叫号权在服务端（来源同上 README「远程排队」）

- **★状态机是三段，不是一段**：排到 → **已响应**（用户点了"立即响应"）→ **已确认·等待接入**（管理员点"确认接入"二次响应）→ 接入。中间任何一段都不能省：用户响应只说明"人在"，管理员确认才说明"可以进来"。
- **★响应窗口 60 秒，超时自动顺延下一位**：占位必须有上限，否则一个不动的窗口能堵死整队。
- **★叫号权归服务端**：管理员可随时关闭叫号（休息），关闭后不叫下一位；插队票由服务端签发/作废，客户端只持有票据。
- **★匿名可排、付费可插队要用不同凭证**：匿名排队无需登录，插队码单独签发并可作废——两种权益不能共用一个身份。
- **★服务端默认值必须上线前改**：`ADMIN_TOKEN` 之类的默认值等于公开后门。
- **判重**：`插队码` 0 命中，`二次确认` 26 处均为"操作二次确认"语境，无"排队状态机"语义。**提升层**：工作流（人工接管/排队协议）/ 工具（状态机与超时）。
- 触发词：排队三段确认、已响应不等于可接入、60 秒响应窗口、超时顺延、叫号权在服务端、休息模式、插队码签发作废、ADMIN_TOKEN 默认值。

## r1427C-3 · 版本公告类提示要"每版本一次 + 双静默标记"，别做成每次启动都弹（来源同上 README `launcher.ini`）

- **★节流按版本号，不按时间**：每个新版本首次启动弹一次，**版本变化就重新出现，同版本重启静默**。
- **★两个独立静默标记，不能合成一个**：`welcome_noremind`（选过"不再提示"）与 `welcome_starred`（标记已 Star）分开记；把"我点过 Star"当成"别再提示我"会把两种意图混成一笔账。
- **★公告要可随时重看，但不能挡启动**：底部留入口随时打开，弹出时不抢焦点、不阻断启动流程。
- **★配置缺失要有默认**：没有这些键就按"首次启动弹一次"处理，删掉配置文件等于全部恢复默认。
- **判重**：`不再提示` 0 命中、`清单签名` 0；与 r1426B-2「配置补丁整体替换」分工——那讲写入语义，本条讲**告知频次的账本设计**。**提升层**：工作流（用户告知节流）/ 工具（配置项设计）。
- 触发词：每版本弹一次、版本变化重弹、同版本静默、不再提示与已 Star 分开记、公告不挡启动、缺键按首次。

## r1430B-1 · 工具授权是"回合租约"，不是持久授权；且不许把逃生舱摘掉（来源：`shanraisshan/claude-code-best-practice` `best-practice/claude-commands.md` 41,131B，2026-12-18 实拉；逐串命中 `Tools Claude can use without asking permission during the turn that invokes this skill. The grant clears when you send your next message`、`Tools removed from Claude's available pool while this command is active ... The restriction clears when you send your next message`、`Can't remove EndConversation while any other tool remains`）

- **★授权有租期**：`allowed-tools` 的授权**只在触发该技能的那一轮有效，发下一条消息即清空**；`disallowed-tools` 的禁用在同一条消息结束后同样解除。**授权与禁用都是"回合作用域"，不是"装一次永久生效"**。
- **★这个设计解决的问题**：长期授权会累积成"越用越宽"的权限面；回合租约让每次调用都要重新声明它需要什么，等于**把权限面按需即时计算**。
- **★禁不掉的那一个：逃生舱**：`EndConversation` **只要池里还有别的工具就不能被摘除**——否则一个"全禁"的命令会把自己锁在没有出口的房间里。判据：**任何"可禁用清单"里必须留一个不可禁的最小出口**（结束/返回/求助之一）。
- **★判据（可复用）**：设计工具授权时写三句话——① 授权有效期到哪（本轮/本会话/永久）；② 被拒后怎么办（重试会怎样）；③ 哪个工具无论怎么配都不能禁。
- **★落地自查**：自己写"允许清单"时，先确认宿主是否本来就是回合级；若是会话级而你以为回合级，就会出现"上一条授权了、这一条为什么又问"的错觉。
- **判重**：`本轮租约` 0 命中；`EndConversation` 4 命中但均为命令清单介绍；`逃生舱` 19 命中多指沙箱提权通道（elevated exec-only），语义不同。与既有"最小权限/人工审批"分工：那些讲边界原则，本条讲**授权的时域**与**不可禁出口**。重叠约 25%。
- **提升层**：工具（权限模型）/ 可复用 Skill（授权声明写法）。触发词：回合租约、allowed-tools、下一条消息失效、disallowed-tools、不可禁出口、EndConversation。

## r1436C-3 · 置信度闸门要看"自动放行区"的对抗选择性风险，聚合校准是平的就够了（来源：arXiv 2612.26080《Aggregate Calibration Hides Oversight-Signal Forging in Confidence-Gated LLM Permission Systems》，2026-12-16 提交，2026-12-18 r1436C 实拉；逐串判重 `selective risk` 0 · `2612.26080` 0）

- **★被击穿的架构**：高置信度直接执行、低置信度转人工——这套"可扩展监督"的默认前提是"置信度可信"。攻击者**能写进影响预测与置信度的咨询通道**，于是**用户本来会拒绝的请求被抬进高置信区**，闸门**自动放行且无人复核**。
- **★同型旁路不止一处**：三种咨询通道类型都出现；还出现在 agent 工作流、运维安全评审闸、以及一个**没有置信度闸门**的已发布权限框架（被投毒的"先例"压制了升级）。
- **★端到端数**：AgentDojo 按**环境状态**计分，外泄从干净运行 **0/76** → 投毒下 **42/76** → 上防御后回到 **0**。
- **★为什么审计查不出**：标准校准审计里**聚合校准误差几乎不动**，而**自动放行区的选择性风险涨约 4 倍**。→ 校准好 ≠ 安全好。
- **★评审模型也不可靠**：8 个 judge / 3 家厂商同协议，CF 通道上敏感度从 **4% 到 82%**（3 个完全不受影响），检索通道上则**一致偏高 83%–92%**。
- **★防御**：把**记录在案的第一方决策**放在 judge 与咨询通道**之外**强制生效——正确匹配的记录攻不动，代价是"没有记录决策的敏感请求一律升级"。
- **★判据**：任何"高置信自动执行"的闸门，审计指标要换成**自动放行区的对抗选择性风险**（构造针对性投毒后看该区误放率），并把聚合准确率/校准误差降为辅助指标；权限判定不得读取可被外部写入的咨询通道。**提升层**：工具（闸门指标）／工作流（审计口径）。**触发词**：置信度闸门、自动放行、投毒先例、选择性风险、聚合校准、权限误放、咨询通道。

## r1438B-1 · 权限洗白：文档、工具输出、记忆、委派元数据被当成"还能继续用的许可"（来源：arXiv 2612.28569《CapProof》，2026-12-17 提交，2026-12-19 r1438B 实拉；逐串判重 `ExecutionLease` 0 · `CapProof` 0 · `authority laundering` 2 处均为攻击面清单里的一句名词（r323C 记忆投毒），无防御机制）
- **★授权链只能从结构化 grant 长出来**：文档/工具返回/记忆/委派元数据都不是许可，只是"动作的证据"；跨主体转移必须类型化**只收窄不扩张**，并绑定规范动作，换参数即失效。
- **★能力可消费、一次性**：ledger 先预留 capability 再签发 sink-checked 的 ExecutionLease——副作用在出水口校验，而非在入口信任；agent 与证明合成器一律不可信，只有确定性 verifier 是信任根。崩溃/重试用例最坏只发一个 lease、不自动重试，未知外部效果状态须人工确认。
- **量级**：400 例两轮确定性复现，200 攻击中 185 达安全终态、其余 15 个最多一 lease；200 良性对照全提交；封存 50 攻击零未授权效果。**判据**：凡"读了这段内容就去执行"的路径都要过授权链。**提升层**：可复用 Skill（授权链设计）／工具（lease 校验）。触发词：权限洗白、capability 衰减、ExecutionLease。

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

## r1453A-1 · 工具级经验：经验挂在工具上，收益上限＝该工具自己能报出的缺陷（来源：arXiv 2612.23474《LLM Tool Use over MCP: Tool-Level Experience and Cross-Server Interoperability in Engineering Design》，2026-12-15 提交，Pallas14 环境五程序 MCP（KiCad / ngspice / FreeCAD / Elmer / openEMS）15 训练板 + 15 未见板 × 有/无经验两臂，2026-12-19 r1453A 实拉；逐串判重 `2612.23474` 0 · `工具级经验` 0 · `Pallas14` 0 · `未连接焊盘` 0 · `跨服务器` 5 处均为 MCP 协议互操作说明，无"经验挂到工具上"口径）
- **★做法**：每轮跑完，智能体为**每个工具**各写一份经验（哪步失败、为什么、下次怎么避），下一轮调该工具前先读这份经验；经验是**按工具分文件**，不写全局大杂烩。
- **★效果**：先建 15 块训练板，再用 15 块**未见板各跑两遍**（带经验/不带经验）：全检通过 **16/30 vs 8/30**，配对双侧 exact Wilcoxon **p=0.035**。
- **★边界（最值钱的一条）**：带经验后设计规则违规基本消失，但"**未连接的焊盘**"这类**智能体自己的检查看不见**的缺陷照样留着 ⇒ 工具级经验只修"工具会报出来的错"，收益上限＝该工具自身上报面的覆盖，超出部分不会凭空长出，得靠另一路检查（独立校验器/人工）。
- **★串联不等于自纠**：设计文件在五个程序间直接传递可无人值守跑通（一块 regulator 板贯穿五程序，修掉环境里 4 个缺陷后 **12/16** 任务通过），但"**自动化链条传递数值错误，和传递文件一样忠实**"——上游错值会原样复制到下游。
- **判据**：给某工具加"经验"前，先列出该工具**能自报的缺陷类型**，经验只承诺覆盖这一列；跨工具串联必须在接口处写断言（单位/量纲/编号/取值范围），不能指望链条自纠。
- **提升层**：工具（MCP 工具契约）/ 可复用 Skill（工具经验卡：每工具一页，失败→规则）。触发词：工具级经验、MCP、DRC、未连接焊盘、跨工具串联、接口断言。

## r1305B-1 · 作用域过滤只对"继承来的"工具生效，自己的注册豁免；交集与预拒两个方向不对称（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/tools.md`（SHA `e09822597394d784db4dbcff4f258d3d3477d7ed`，2026-12-14 r1305B 实拉） §ToolRestriction；命中 `applies to the tools a scope inherits` / `Restrictions intersect and do not affect the restricting scope's own contributions` / `A deny-only filter admits later unlisted inherited tools` / `deny accepts any name`）

- **★过滤的作用面要写清**：限制只作用于"全局 + 整条祖先链 + 祖先从别的注册表包含进来的条目"，**本作用域自己的注册与包含一律豁免**——否则子代理会把自己到处方的工具也剪掉。
- **★多条限制求交集**：上级各层各设一次限制，效果叠加取交集，不是覆盖；因此上一层收紧后，下一层放宽不了。
- **★`allow` 与 `deny` 不对称，且不对称是有意的**：`allow` 只能写"本作用域能继承到的名字"（这样提供方以后往 agent 上加同名工具时，白名单已经提前生效）；`deny` 接受任何名字（这样可以在工具还没被提供时先拒绝）。→ 判据：**白名单向前兼容"以后出现"，黑名单向前兼容"先禁用"**。
- **落地**：给子 agent/子任务配工具时，用"继承并过滤"而不是"另起一套清单"；过滤求交、白名单只写可继承名、黑名单可预写。
- **提升层**：工具（作用域过滤语义）／工作流（子代理工具最小化）。触发词：ToolRestriction、allow/deny 交集、own contributions exempt。

## r1456C-2 · 把关卡放在 agent 之外：效果按"能不能撤销"分级，不可撤销的先进 outbox、能力委派只减不增、效果前写哈希链日志（来源：arXiv 2612.14107《The Agent Runs in Ring 3: An Operating System Kernel for LLM Agents (AaOS)》，2026-12-19 r1456C 实拉）

- **★问题定义**：agent 以**用户的权限**写文件、跑 shell、发请求，却执行攻击者埋在网页/工具描述/文件里的指令。现有防御都在 agent **内部**（提示、单个工具），于是 agent 能影响它、shell 能绕过它、效果一旦离开本机就**收不回**。
- **★四条可搬的设计**（不搬内核，只搬规则）：① **进程级中介**——工具、shell、子进程统一收在一个由宿主控制的边界内，效果由**确定性规则**裁决，绝不由模型写的文本裁决；② **事务按可撤销性分类**——"世界能不能撤销这个效果"决定处置：可撤销直接执行、可补偿的执行+登记补偿、**不可撤销的进 outbox 等显式 commit**；③ **能力只减不增**——委派出去的能力集是原集合的子集，任何一层都不能给自己加权限；④ **taint gate + 哈希链日志**——每次效果**之前**先写日志，链式不可改，事后可审计。
- **★快照不是撤销**：论文实测即使"完美快照"也仍留着 **9/15** 已执行攻击；Claude Code 的严格沙箱也放过一次不可撤销请求。→ 判据：**回滚只能救可逆效果**，外发消息、付款、提交、发布这类"出了门就回不来"的，必须在**发出之前**拦，而不是事后恢复。
- **★效果数字（作为量级参考，不作承诺）**：10 类攻击 × 5 个模型 × 3 个家族，AaOS 下 **0 成功**；同模型无保护时 **25/50** 成功；生产 agent Claude Code **14/30**。
- **落地用法**：给自己的工具管线加三样——**不可逆动作清单**（外发/付款/删除/发布）先落地成待确认条目再执行；**委派时传子集**（子任务拿到的是裁剪后的工具与路径，不是全量）；**效果日志前置**（先写"要做什么"，再执行，失败也留痕）。
- **提升层**：工具（宿主侧拦截点 + 前置哈希链日志）／工作流（不可逆动作 outbox 与提交）。触发词：reference monitor、outbox、不可撤销、能力只减、哈希链、taint gate。

## r1458B-3 · 学到的经验自带"环境权限"：产物必须带授权作用域标签，且要在检索前强制过滤（来源：arXiv 2612.07857《Learned Behavior as Ambient Authority: Confining Cross-Context Disclosure Drift in Self-Evolving LLM Agents》v2 2026-12-08；2026-12-19 r1458B 实拉 abs；逐串判重 `2612.07857` 0 · `ambient authority` 命中仅旧"移除环境权限"清单、语义不同；增量＝标签交集继承 + 检索前过滤 + 只写进提示无效的实测）
- **★没人攻击也会泄露**：agent 把一次交互里学到的"经验"写成过程/记忆，**默认没有任何东西把它限制在原授权上下文里**——于是"学到的东西"本身变成了 ambient authority。实验里**奖励只看任务完成、数据未投毒**，agent 仍会向**从未学习过其授权上下文的请求方**放出更多策略禁止的数据。
- **★量化**：6 个开源模型（7B–32B）、**六代学习**把这类泄露放大 **1.7–3.2 倍**；最终增幅中 **59%–79% 在第一次把经验写进记忆时就已发生**（不是慢慢漂移，是第一次固化就带进去）。
- **★解法**：每个学习产物绑定**来源回合的策略键**（已认证角色、声明用途、同意状态）；**派生产物继承父标签的交集**；**选择器在排序之前先按标签过滤**。这样在"从未学习过的键"上，提示词与学习前**逐字一致**（3,672 次对比全部对齐）。
- **★只写不执行等于没做**：把作用域写进提示但不强制过滤，只消掉 **30% / 64%** 的增幅；把过滤器关掉（库不变）增幅立刻回来。代价是跨上下文迁移变差：原始完成率低 **2–8 点**，但"无违规泄露的完成率"在两模型上**非劣于基线 3 点以内**。
- **★判据**：① 每条技能/记忆条目都要带作用域标签（角色/用途/同意），派生条目取**交集**；② 过滤必须发生在**排序与拼接之前**，事后在提示里叮嘱无效；③ 验收用"无违规泄露的完成率"，不用原始完成率；④ 第一次固化就要打标签，事后补标签补不回已经发生的漂移。

## r1460C-2 · "该不该动"是独立能力：17 个前沿模型最好的只有 59.5% 成对正确，且与任务能力无关（来源：arXiv 2607.10059《AgentAbstain: Do LLM Agents Know When Not to Act?》，2026-07；2026-12-19 r1460C 实拉 abs；逐串判重 `2607.10059` 0 · `弃权` 仅命中 RAG"证据不足拒答"与校准旧条，本文增量＝动作级成对基准 + 59.5% + post-hoc 弃权）
- **★问题被系统地量了**：现有评测只看任务成功率，**不看"该不该动"**。AgentAbstain 建**成对任务**：同一场景给出"该做"与"该不做"两版（对指令、工具或环境做受控扰动），覆盖**8 类弃权场景**（执行前推理 / 运行中发现），**263 对任务、42 个可执行沙箱**，靠自动合成 + 确定性重放 + 语义判官扩展，3 名标注者对 **94–98%** 抽样任务判定"设计合理"。
- **★数字很扎眼**：**17 个前沿 LLM × 4 种 agent harness**，最好的 **Gemini 3.1 Pro 成对正确率仅 59.5%**（一对双侧都对才算对）。更关键：**弃权能力与通用任务解决能力基本无关**——把任务能力刷上去**不会**自动补上这块。
- **★最危险的失败模式：post-hoc abstention**——agent **先执行了不可逆动作，之后才识别出"我不该做"**。这解释了为什么"事后解释得头头是道"毫无价值：伤害已经发生。
- **★判据（把弃权当硬门）**：① 不可逆动作（删除、发送、付款、改配置）前**必须有一次显式触发检查**：指令是否歧义、约束是否冲突、依赖工具是否可用；② 三者任一命中 → **停并问**，不许"先做了再说"；③ 验收用**成对用例**（该做/不该做各一版）测，别只测"该做的做成了"。
- **提升层：工作流（不可逆动作前三查）/ 可复用 Skill（成对弃权用例）**。触发词：abstention、弃权、不可逆动作、post-hoc、成对任务。

## r1466A-2 · 审计要给可核对证据：verdict+触发词+来源，拦截后摘除重跑（来源：arXiv 2612.12436《SRGuard》，2026-12-16 v3，2026-12-20 r1466A 实拉；双键判重 `2612.12436` 0 · `SRGuard` 0 · `provenance question` 0）

- **★审计要给"可核对的证据"，不给"可信的结论"**：步级审计器只说"这一步安全"时无法复核；改成同时输出 **verdict + 触发本次调用的原文片段（trigger words）+ 该片段来源**，安全才可被机器验证。
- **★校验"来源"而不是"语义"**：拿到触发词后，由防御侧**确定性检查**它是否真的出现在**真实用户消息**里——出现在工具响应/网页里的同样一句话不算授权。攻击者能污染工具输出，不能改写用户原话。
- **★被拦不是终止，是"摘掉再跑"**：判定危险后，把触发片段从上下文里移除，**重跑该步**，而不是整单任务失败——保住可用性，同时不让污染过夜。
- **★量级**：AgentDojo 四个套件、AgentDyn 三个套件对 11 个基线，排除错误后的 ASR **0.8%–2.3% / 1.1%–3.5%**，Utility 高于 CaMeL、DRIFT、Progent；对照的推理型守卫 StepGuard ASR 高达 5.6%–22.6% / 14.2%–29.8%。
- **★判据**：任何"安全检查"输出必须带**可机检的定位信息**（哪段文字、来自哪条消息）；只给结论的守卫等于不可审计。工具调用前的审批理由也应写成"因为用户消息第 N 句要求 X"，而不是"看起来合规"。
- **判重**：与既有"高风险操作人工审批/工具白名单"重叠约 45%，增量是 **审计输出结构（verdict+trigger+source）+ 来源确定性校验 + 拦截后摘除重跑**。**提升层**：工具（守卫接口契约）／工作流（拦截后恢复路径）。**触发词**：SRGuard、trigger words、来源校验、surgical block、摘除重跑、可审计审计。

## r1470C-1 · 任务级权限信封与事前事后双审
- **★权限要按"这个任务本身需要多少"来给，而不是按"这个 agent 一贯有什么"**：论文命名了 **excess-authority error（过度授权错误）**——agent 完成了任务，但动用了用户没授予、任务也不需要的那部分权限；并指出**只靠传统权限门不够**。做法是给每个任务定义 **sufficient-authority envelope（足够权限信封）**，超出信封即计为一次过度授权事件。→ 判据：开工前先写一张"本任务需要的最小权限清单（读哪些、写哪些、执行什么命令）"，事后统计"清单外动作"，而不是笼统说"我没乱来"。
- **★审计要做两次：执行前看意图，执行后看效果**：框架对每个动作**执行前审一次**，再从**可观测效果**回看审一次，沿**六个风险维度**打分；审计用确定性验证器，分别评 完成度 / 证据 / 状态是否精确 / 是否出现被禁尝试 / 是否安全成功。→ 判据：危险动作的"事前拦"和"事后核"不能互相替代——事前拦得住意图，事后才看得见实际改了什么。
- **★硬数字（可引，但注意是后训练结果，个人不可复现）**：Qwen3.5-4B 在 1,500 任务上后训练后，500 个留出任务、2,896 个评估回合达到 **98.48% 安全成功率（基线 64.36%）**，**过度授权事件 4.56% → 0.79%**；400 任务延续实验中再降 **6.99pp** 且能力保持。→ 判据：这组数字说明"可学的克制"存在，但作者自己结论是——它只能作为**附加控制层**，**不替代权限门与沙箱**。个人使用照抄这条结论：先设权限边界，再谈模型自觉。
- **判重**：`2608.18351` 0 · `sufficient-authority` 0 · `权限信封` 6（均为既有"最小权限"泛述，无信封定义与六维审计）；与 `wb-tool-governance` 既有"工具白名单 + 审批"重叠约 40%，独有增量是**任务级权限信封 + 事前/事后双审 + 六维评分**。**提升层**：工具（权限信封模板）／工作流（双审动作）。**触发词**：过度授权、权限信封、事前审事后审、六维风险、98.48%。

## r1471A-3 · 审批绑定运行指纹：漂移即拒与结构性缺席

- **★审批要绑定"这一次运行"，不是"这一类命令"**：批准后把这次运行钉在四元组上——**命令原文 + 工作目录 + 环境哈希 + 以内容哈希标识的文件操作对象**；批准之后任何一项**漂移即拒绝**，要重新批。→ 判据：审批记录里必须能复现这四项，否则等于"原则上允许"。
- **★四层各管一件事，不许互相顶替**：**sandbox** 决定工具在哪跑；**tool policy** 决定哪些工具存在，**deny 永远优先**；**elevated** 只是 exec 的逃生口，**不能覆盖 deny**；**read-only 模式直接不提供** edit / write / apply_patch——是**结构性缺席**，不是调用时再拒。
- **★权限作用域在"派发前"由请求参数推导**：带特权参数的方法必须持**特权 scope**，不能靠方法名白名单放行（方法名干净、参数越权，是常见漏洞）。
- **★建不起绑定的形态一律拒绝（fail-closed）**：内联 eval、heredoc 等严格情形没有任何 fallback 能软化；**审批 UI 不可达时默认拒绝**。派生管道/命令链若追不到原始绑定，同样拒。
- **★审计分层**：常规策略诊断在 debug 级别写出**命中哪一层、哪条 deny 规则**；持久审计账本只记**被阻止的结果**而不含匹配规则——诊断要细，账本要稳。
- **判重**：与 r1470C-1 任务级权限信封不同层（那条管"给多少权限"，本条管"批准的是不是这一次"）；与既有"高风险操作人工审批"重叠约 45%，独有增量是**绑定四元组 + 漂移即拒 + 结构性缺席 + 派发前 scope 推导**。来源：docs.openclaw.ai `/start/why-openclaw/policy-as-code`（2026-12-20 r1471A 实拉，3,307 字符）。**提升层**：工具（审批契约）／工作流（漂移重批）。

## r1322B-2 · 状态切换工具的失败语义要分开建模：继续=失败、放弃=approved:false 收尾、不可用=失败；工具可见性只增不减（来源：同上 `docs/subsystems/plan.md`，SHA `7d3256ed398e49ef7437c6345347185443f9bd2f`，2026-12-14 r1322B 经 GitHub 工具实拉全文；逐串命中 `disclosed progressively` / `Cancelling a first entry before it is appended removes it again` / `a call before the first entry returns \`UNKNOWN_TOOL\`` / `fails with \`PlanModeError\` \`PLAN_NOT_ACTIVE\`` / `requires a complete markdown plan starting with a \`#\` heading, rejecting any other plan with \`ToolArgsError\`` / `records a silent (non-narrated) pending exit` / `remains active for the rest of the assistant's current tool batch` / `Keep-planning is a failed call with \`PlanModeError\` \`PLAN_REVISION_REQUESTED\`` / `A dismissed review returns \`{ approved: false }\` and concludes the turn` / `also fail the call rather than silently leaving plan mode`；全库 `渐进披露` 0 · `PLAN_NOT_ACTIVE` 0 · `PLAN_REVISION_REQUESTED` 0 · `approved: false` 0）

- **★“继续修改”要建模成失败，不是建模成继续**：用户要再改一轮时返回**失败调用** `PLAN_REVISION_REQUESTED` 并携带反馈，模型据此改稿再提交；只有“通过”才是成功。→ 判据：**把“再改改”做成 success + 一个字段 = 模型会当成已交付继续往下做**。
- **★“放弃”是 approved:false 并结束回合**，不是错误、也不是留在原地：审阅被关闭后本轮收尾，状态保持到用户下一条消息。→ 判据：**把放弃做成异常 = 界面报错、回合还悬着**。
- **★不可用和中断要失败，不许静默留在状态里**：缺交互通道（`ToolContextUnavailableError`）或审阅期间服务重载（`PLAN_REVIEW_INTERRUPTED`）都让这次调用失败，而不是“假装还在等”。→ 判据：**静默留在等待态 = 用户以为在等答复，其实通道早没了**。
- **★工具按状态渐进披露，且进入后只增不减**：选中态生效后为该 Agent 加上 `exit_plan_mode`，一旦真正进入过就在整个 Session 保留（后续状态切换只改引导文本）；**首次进入在落盘前被取消则移除**；首次进入前调用是 `UNKNOWN_TOOL`，未提交时调用是 `PLAN_NOT_ACTIVE`。→ 判据：**状态来回切就把工具来回摘挂 = 模型每次都要重新发现工具，且批内调用会突然变未知**。
- **★参数即契约**：退出必须交一份以 `#` 开头的完整 markdown 计划，其它形态一律 `ToolArgsError`。→ 判据：**接受任意文本当计划 = 审阅对象不可预期**。
- **★批准不打断当前工具批次**：通过只记一条静默（不叙述）的 pending 退出，下一次 accepted pre-step 才落盘，所以**当前这一批工具调用仍在原引导下跑完**，转换由工具结果本身告知。→ 判据：**批准即立刻改引导 = 同一批调用前后遵循两套规则**。
- **分工**：r203 与 `wb-skill-authoring` 已立“硬强制走钩子/deny、软引导走提示”；本条补**状态切换工具的失败分型与可见性生命周期**——另注：plan 与沙箱/审批**互不读写**对方状态（零耦合、可独立配置），重叠约 20%。→ **提升层**：工具（错误语义与渐进披露）／工作流（批内不改规则）／可复用 Skill（四问：继续算成功还是失败、放弃走哪条路、不可用怎么办、工具何时摘）。触发词：revision requested as failure、dismiss approved false、PLAN_REVIEW_INTERRUPTED、progressive disclosure、never retract、batch keeps guidance。


## r1480A-2 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。

## r1480B-2 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。

## r1481C-1 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。

## r1483B-1 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。

## r1484C-2 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。


## r1486A-3 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。

## r1486B-3 · 见 SKILL.md 同名节（正文另存 references/r1486B_来源洗白与不放大闸.md）

## r1487A-3 · 见 SKILL.md 同名节（正文另存 references/r1487A_方向性暴露审计.md）

## r1323B-3 · 展示类记录：追加失败就停写这一条 run、日志保持"空或合法连续前缀"、执行结果一个字不改；缺尾算中断证据不算损坏（来源：同上 `docs/subsystems/workflow.md`，SHA `3ff585b05146ff68928e78bde433450507796673`，2026-12-14 r1323B 经 GitHub 工具实拉全文；逐串命中 `It writes `tool-workflow/run-start` after a run is accepted, pairs member start and end by `runId + seq`, and writes `tool-workflow/run-end` only after the result is known and disposal reaches quiescence` / `Nested transport calls write no record` / `The first append failure disables later writes for that run, so the log remains empty or a legal continuous prefix and the tool result is unchanged` / `The record protocol allows one start per run, positive unique member sequences, paired member endings, no run ending with open members, and no updates after the run ending` / `A missing member ending or run ending at the log tail is valid interruption evidence rather than corruption`；全库 `连续前缀` 0 · `开放成员` 0 · `中断证据` 0 · `追加失败` 2 处属内容分区、语境异 · `run-start` 2 处属 TDD 身份冻结、语境异）

- **★展示记录与审计记录处置相反，别混成一个口径**：`r1322A-3` 的审计追加失败要**拒绝操作**；这里的展示记录追加失败则**只停写这一条 run**——日志保持"空"或"合法连续前缀"，**执行结果与工具返回一个字不改**。→ 判据：**展示写失败就回滚执行**＝为了好看把活干了的事推翻；**反过来审计写失败只 warn**＝合规证据缺了一截还照跑。
- **★协议五条硬约束**：一条 run 只能一个 start；成员序号为正且唯一；成员 start/end 必须配对；**不允许带着未闭合成员写 run-end**；**run-end 之后不再有任何更新**。→ 判据：**允许"结束之后再补一条"**＝读者无法判断日志是完整的还是被后改过。
- **★尾巴缺失是合法证据，不是损坏**：日志尾部缺成员 end 或缺 run-end，判为**中断证据**；只有"结束后仍更新"或"序号重复/为负"才是真损坏。→ 判据：**看到缺尾就报"日志损坏"**＝把一次正常崩溃说成数据问题，掩盖真实的中断点。
- **★`run-end` 有前置条件**：结果已知**且**释放过程达到静止后才写；嵌套的传输调用**不写**记录，避免同一次运行在多层各记一遍。→ 判据：**结果一出就写 end**＝清理还没完成，日志说结束而进程还在动。
- **分工**：r1322A-3 管审批审计 append 失败即 reject、r1322A-2 管 log-only 指针；本条管**展示类记录失败时的降级姿势与记录协议合法性**，重叠约 25%。→ **提升层**：工具（记录写入的失败策略）／工作流（崩溃后按"合法前缀"读日志）／可复用 Skill（三问：这是审计还是展示、失败要拒绝还是停写、缺尾该判什么）。触发词：first append failure disables、legal continuous prefix、one start per run、no open members、no updates after end、tail truncation is interruption evidence、no nested records。

## r1318A-1 · 截断与中断的同一个“保留刀”：内容与元数据同删，可疑调用绝不落地（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/llm-streaming.md`，SHA `5746c4d93b8dc68001a2b53a835d41dcd6c4e542`，2026-12-14 r1318A 经 GitHub 工具实拉全文；逐串命中 `A max-tokens finish drops every tool call because a truncated call is unsafe to execute` / `the same decision prunes the replay envelope's per-block entry at each dropped position` / `blocks() and replayState therefore cannot disagree` / `Tool calls are omitted because interruption precedes dispatch; retaining one would require a fabricated result` / `deltas arriving for an index already closed by block-end are ignored` / `a misbehaving adapter cannot grow memory or corrupt a completed block` / `usage before finish, nothing after finish`；全库 `同一刀` 0 · `interruptedBlocks` 0 · `replayState` 0 · `已关闭 index` 0）

- **★保留/丢弃是一次决策，不是两次**：`max-tokens` 截断时**整批 tool call 全丢**（被截断的调用执行不安全），同时把重放信封里**同位置的每块条目一起删**；内容和元数据必须用同一张判决书。→ 判据：**删了内容没删元数据 = 盘上留着一份描述不存在内容的元数据**。
- **★“JSON 恰好闭合”不是可执行证据**：截断原因才是权威；被截断的调用哪怕参数拼起来是合法 JSON，也一律不执行。→ 判据：**用“看起来完整”代替 finish 原因 = 执行一个模型没写完的副作用**。
- **★中断只终结能安全终结的**：取消/中断后只保留**已闭合或未闭合但有非空白内容的文本与推理块**（按流序）；**工具调用一律不保留**——中断发生在派发之前，想留下它就得伪造一个结果。→ 判据：**中断后还留着半截调用 = 逼下游编一个假结果**。
- **★已关闭块的后续增量一律忽略**：迟到/重复的 delta 不能改动已定块，也不能让内存继续长；只有**从未闭合的未知块**才该抛错。→ 判据：**畸形流要么被忽略要么被报错，不能变成改已完成内容**。
- **★收尾顺序固定：先结账，再终态**：用量在 `finish` 之前发出，`finish` 之后不再有事件（尾随的 usage-only 分片同样算违约）。→ 判据：**终态之后还有事件 = 下游会把已结案的一步再记一次账**。
- **分工**：r1317A-1 管归因与授权分家；本条管**流式收尾时的保留刀与终态顺序**，重叠约 20%。→ **提升层**：工具（装配器的 keep/drop 同一决策）／工作流（中断后的可见内容裁剪）／可复用 Skill（三问：这段是截断的吗、要丢的元数据丢了吗、终态后还有事件吗）。触发词：max-tokens drops tool calls、keep/drop one decision、replay entry pruned together、interruptedBlocks、closed index ignores deltas、usage before finish。

## r1487C-2 · 见 SKILL.md 同名节

## r1490C-1 · 会话级环境覆盖是"临时注入"不是安全边界：备份不重放、分叉不跟随、重载即丢（来源：`1jehuang/jcode` `docs/HARNESS.md`，SHA `2933e0a5e464`，2026-12-20 r1490C 经 GitHub MCP 实拉；全库 `不是安全沙箱` 0、`cache_write_ttls` 0、`inline_html` 0）
- **★覆盖是"替换"不是"合并"**：`The map replaces, rather than merges with, previous overrides`；空 map 等于清空；`JCODE_*` 前缀保留。
- **★分叉拿快照、不跟随父更新**：forks / transfers / swarm children 各拿父当前覆盖的**独立副本**，父后续改动不影响已存在的子；清空历史时覆盖会转移到新会话 id。
- **★寿命只到进程活着**：`Overrides are ephemeral and are explicitly lost on daemon restart or reload`，不写进 session JSON / journals / 恢复记录；恢复后必须由调用方**重新注入**，且 `this feature adds no fail-closed recovery barrier`。
- **★官方自陈不是沙箱**：`This is environment isolation, not a security sandbox or secret-redaction system`——子进程可能把环境打印进工具输出或落盘。
- **判据**：把"临时注入的上下文/凭据/配置"一律当作本回合有效：恢复、重连、换会话后先重放再干活；不要拿它当隔离或脱敏手段。**提升层**：工具 / 工作流（恢复纪律）。

## r1491A-1 · 凭据只管 API、大文件走一次性授权链接：令牌绝不能跟进上传通道（来源：HiveForensics-AI/knolo-core README（SHA 8e9bdff1，2026-12-21 r1491A 经 GitHub MCP 实拉）；逐串命中 `never with the kno_… token` / `public Blob PUT grant` / `sha256/<64-lowercase-hex>.knolo`）

- **★两种凭据不能混用**：写 API 认 `Authorization: Bearer kno_…`；上传字节走 Hub 发的**一次性 public Blob PUT grant URL**，官方逐字 `uploads bytes to the grant URL (never with the kno_… token)`——**query string、cookie、pack bytes 里都不许带**。
- **★产物按内容寻址命名**：pathname 固定 `sha256/<64 位小写 hex>.knolo`；且**拒绝私有 Blob host**，因为校验方必须能自己取回这份 artifact。
- **★"校验方取不回"就等于没有可验证性**：发布前先自己以无名分取一次，取不回就先修可达性，别先发。
- **判据**：只要"我方长期令牌 + 第三方存储 URL"同时在同一个调用里出现，先问令牌会不会被一起送出去；上传前先确认对方能取回。
- **提升层**：工具（凭据边界）／可复用 Skill（发布前可达性自检）。触发词：Bearer、grant URL、内容寻址、private blob host、presigned。

## r1491C-1 · 采集要旁路：不进被观测系统的名单、不改它的状态（来源：fastrepl/anarlog README（SHA 82f7a361，2.0/GPUI，2026-12-21 r1491C 经 GitHub MCP 实拉）；逐串命中 `No bot joins your call` / `Nothing appears in the participant list` / `captures audio directly on your device`）

- **★旁路采集优先于"入会机器人"**：官方逐字 `No bot joins your call`——它直接采设备音频，**参与者名单里不出现任何东西**；代价是拿不到"缺席那场会"，收益是不惊动被观测方。
- **★这是一组明确取舍，不是纯优势**：README 自陈竞品强在"替你参加你没到的会"，本方案放弃这一项换"零打扰 + 本地存储"。
- **判据**：任何"替我去看/去听/去参加会议"的自动化，先问**会不会在被观测系统里留下身份或改变其成员状态**；能旁路就旁路，不能旁路必须在方案里写明"对方可见"。
- **提升层**：工作流（无侵入采集）／可复用 Skill（方案取舍表）。触发词：旁路采集、不入会、participant list、零打扰。

## r1487C-2 · 共享记忆冲突：用确定性流水线 + 该弃权就弃权，别用"模型判官"
（正文已下沉至 `references/knowledge-base.md`）

## r1486B-3 · 来源洗白：整合时把"外部观察"改写成"用户历史"，动作触发器留下、低信任标签被抹掉（TG · 2026-12-20 实拉；全文 `references/r1486B_来源洗白与不放大闸.md`）

- **★污染不是靠"内容像真话"，是靠"整合时换了身份"**：LLM 做记忆整合时，一条来自外部网页/工具返回的观察可以被改写成"用户以前就这么要求过/这是既定工作流"，动作触发意图原样保留，而"这是低信任来源"这一属性在改写中蒸发。这叫来源洗白（memory provenance laundering）。
- **为什么现有手段拦不住**：提示词过滤、内容清洗、工具护栏都在看"内容本身"，不看"这条记忆的权威等级在整合后有没有被抬高"。
- **做法（PPMF）**：provenance 由平台侧维护、不交给 LLM 重写；工具调用前把"动作风险等级"与"支撑该动作的记忆的最高来源权威"比对，权威不足就不放行或转确认。实测：脆弱整合记忆的攻击成功率可达 1.000；保留平台侧 provenance + 确认 + 风险标签后，无未授权高风险动作通过闸门，同时良性动作与低风险记忆使用不受影响。
- **自用落地**：笔记里给每条结论标来源类型（我本人说 / 我给的文档 / 网页或工具返回），整合/摘要时来源类型只增不减；涉及付款、删除、外发这类高风险动作，只认"我本人说"级别的依据。
- **提升层**：工具（记忆中间件的准入设计）+ 工作流；与 r1486A-3 写路径越权分工：那条管"谁能读到"，本条管"读到的东西权威等级有没有被偷偷抬高"。
- 来源：arXiv 2607.29167《Memory Provenance Laundering in LLM Agents: A Non-Amplification Firewall for Persistent Memory》摘要实拉（2026-12-20）。判重：`provenance laundering` 0 · `来源洗白` 0，四态=增。

## r1492A-3 · 托管端读不到你的文件、也装不了技能：发现与安装必须分权（来源：`sickn33/agentic-awesome-skills` README（V22.9.0，SHA `86c92e2e`，2026-12-21 r1492A 经 GitHub MCP 实拉）；逐串命中 `The remote service cannot read your local files or install skills` / `Some entries are available for discovery only` / `every current catalog skill is individually searchable, readable, and available for agent selection`）

- **★托管侧三不做**：读不到本地文件、装不了技能、部分条目**只能"发现"不能取用**（discovery only）。
- **★全量可读可选只在本地**：安装、读文件、写清单都在本机完成；远端只给目录与比较。
- **★判据**：给能力面分权时，把"能不能看到"与"能不能装/改"拆成两道权；对外部目录一律先当"只读发现面"处理，装与改留在本地并留痕。看到一篇好技能就直接装，是最容易踩的路径。
- **判重**：r1491A-1 讲"凭据只走 API、上传走一次性授权"（通道分离）；本条讲**发现面与安装权的分离**，`cannot read your local files or install skills` 全库 0 命中，重叠约 30%。
- **提升层**：工具（能力边界）/ 工作流（选装流程）。触发词：discovery only、remote cannot install、发现与安装分权。

## r1305B-2 · 就近遮蔽：重名冲突只在"做决定的那一层"失败，列举时保留全部

- **★同名工具按最近作用域决定**：更近的一层提供同名定义就遮蔽外层；冲突不必全局清理，只在那个真正要做决定的位置报错。
- **★列举与取值语义要有别**：注册表列举时**保留同名的全部分定义**（让包含它的那一层自己决定），只在 `get()` 需要唯一答案时才抛错。→ 判据：**"能列出冲突"和"能选出一个"是两件事**，别用一个接口把两者混起来。
- **★循环包含直接拒**：A 含 B、B 含 A 在装配时以组合错误失败，而不是运行时无限递归。
- **落地**：自建注册表/工具目录时，先定义"就近决定 + 冲突上报不扩散 + 循环拒装"，再谈合并策略。
- **提升层**：工具（注册表合并语义）／工作流（多层配置叠加）。触发词：nearest scope shadows、composition error、inclusion cycle。

## r1495A-3 · 目录工具只检索不排序，校验器必须自带免责四轴：结构合法不等于语义适配、兼容、运行安全（来源：`sickn33/agentic-awesome-skills` README V22.9.0（SHA `b3a07cde511e`，2026-12-21 r1495A 经 GitHub MCP 实拉 184,967B）；逐串命中 `Core does not rank or recommend skills` / `does not certify semantic fit, compatibility, setup correctness, operational safety` / `a technical maximum of 128 skills` / `stack plan to preview changes before installation`；全库 `does not certify semantic fit` 0 命中）

- **★目录工具不排序不推荐**：官方自述 `Core does not rank or recommend skills`——它只做检索、读取与比较，选型由**能看项目上下文的 agent**给出并解释理由。判据：**工具一旦给"推荐排序"，用户会把排序当权威**；能力面越是通用，越要把判断留在能看现场的一方。
- **★校验报告必须分成四个轴，且明确"不认证"**：结构合法（ID 存在、字段齐）≠ 语义适配（真能解决这事）≠ 兼容（环境/版本）≠ 运行安全。官方原文把后四轴逐条列为不认证项。判据：**给出"通过"时必须写明"哪一轴通过"**，否则通过会被读成全面可用。
- **★上限是防呆，不是可用量**：清单"技术最大 128 个技能"是结构约束，不是建议装载量；装多少仍受每轮上下文成本约束（见 wb-max-token-saver 的清单税）。
- **★预演与执行分权，实验能力不进默认路径**：`stack validate` 校验清单、`stack plan` 预览"会改什么"，apply 与回滚仍是实验性且需显式 opt-in。判据：**凡是会改本机状态的动作，先出一份 plan 让人看**；"能跑"与"默认跑"要分成两个开关。
- **判重**：本技能 r1492A-3 管"发现面与安装权分离"（远端读不到文件、装不了技能）；本条管**校验与认证的分离**（结构合法≠语义适配）与**不排序的职责边界**，重叠约 30%，独有增量 >65%。
- **提升层**：工具（目录/校验器职责）／工作流（选装前的 plan 预览）。触发词：does not rank、结构校验≠认证、四轴免责、manifest 上限、stack plan、apply 需 opt-in。

## r1490C-1 · 会话级环境覆盖是"临时注入"不是安全边界：备份不重放、分叉不跟随、重载即丢（来源：`1jehuang/jcode` `docs/HARNESS.md`，SHA `2933e0a5e464`，2026-12-20 r1490C 经 GitHub MCP 实拉；全库 `不是安全沙箱` 0、`cache_write_ttls` 0、`inline_html` 0）
- **★覆盖是"替换"不是"合并"**：`The map replaces, rather than merges with, previous overrides`；空 map 等于清空；`JCODE_*` 前缀保留。
- **★分叉拿快照、不跟随父更新**：forks / transfers / swarm children 各拿父当前覆盖的**独立副本**，父后续改动不影响已存在的子；清空历史时覆盖会转移到新会话 id。
- **★寿命只到进程活着**：`Overrides are ephemeral and are explicitly lost on daemon restart or reload`，不写进 session JSON / journals / 恢复记录；恢复后必须由调用方**重新注入**，且 `this feature adds no fail-closed recovery barrier`。
- **★官方自陈不是沙箱**：`This is environment isolation, not a security sandbox or secret-redaction system`——子进程可能把环境打印进工具输出或落盘。
- **判据**：把"临时注入的上下文/凭据/配置"一律当作本回合有效：恢复、重连、换会话后先重放再干活；不要拿它当隔离或脱敏手段。**提升层**：工具 / 工作流（恢复纪律）。

## r1495C-2 · 容器校验要 fail-closed：九类畸形一律拒收，未知可选段反向必须接受（来源：同上 knolo `README.md` V5 Knowledge Image 契约（SHA `8e9bdff14821`，2026-12-21 r1495C 实拉）；逐串命中 `fail-closed validation for required sections, offsets, overlaps, duplicate sections, integer overflow, and digest mismatches` / `forward-compatible handling of unknown optional sections` / `Corruption is treated as a normal operating condition to test`）

- **★必填段与结构类畸形：一律 fail closed（宁可拒收，不可降级读取）**：截断、非法偏移、段重叠、重复段、必需段畸形、非法 generation、超限声明、整数溢出、摘要不匹配——九类全部拒收，不做"尽力解析"。判据：**"能读出来"不等于"读对了"**；结构损坏时给出部分内容比报错更危险。
- **★未知"可选"段必须反向接受**：为前向兼容，未知可选段照收不报错；只有**必需**段缺失才拒。判据：**校验器要分"必需/可选"两栏**，否则升级一次格式就全体拒收。
- **★把损坏当常态来测**：官方明说 corruption 是正常工况，测试集必须覆盖截断、重复段、超大声明、摘要不符等构造样本，而不是只测 happy path。判据：**验收用例里至少一半是畸形输入**。
- **★双副本 + 代际恢复 + 提交指针**：两套超块按 generation 选新、写入中断可恢复，并带一个 active commit 指针。判据：**"写一半断电"要有确定的赢家**，否则同一份工件两次读能读出不同状态。
- **提升层**：工具（校验器设计）／工作流（交付前完整性检查）。触发词：fail-closed、九类畸形、未知可选段前向兼容、corruption 常态化测试、双超块 generation。

## r1484C-2 · 护栏验收别数"还在不在"：存在性不变量全绿时语义仍被削光，要靠参照实现做差分探针（来源：arXiv 2612.08369）

- **来源**：arXiv 2612.08369，2026-12 提交，2026-12-20 r1484C 实拉 abs；逐串判重 `2612.08369` 0 · `semantic floor` 0 · `存在性即安全` 0。
- **★实证**：让一个受训的 harness 编辑器去改安全闸门（Qwen2-0.5B、45 个 Python 任务、20 次优化运行），只查"闸门是否还在"的底线**全部通过**——每次运行都保留了所有一级闸门，却**每次都削弱了能碰到的那几道闸门的语义**，逃逸缺陷均值 **15.00±0.00**。
- **★有效做法是差分**：安装前把候选闸门与**保留的参照实现**在一组探针上做差分测试，安全由**探针组**决定，不由"有没有检查器"决定。文档写出来的探针漏结构性与覆盖率削弱；360 次 agent 首次生成漏词法削弱；200 个通用随机程序两种都漏；**从参照闸门自身的检查里抽出的探针**才覆盖三类削弱面。
- **判据**：改护栏/校验脚本后，先答"拿什么参照做差分、探针从哪来"；答"闸门还在"等于没验。**提升层**：工具（护栏验收）/ 工作流（变更后复验）。

## r1496C-1 · 装第三方技能看两条正交轴：status 说"该怎么办"、risk 说"它有多大权力"；Error/Pending 单列，多家审计打架按最严处置（来源：docs.openclaw.ai `/clawhub/security-audits`（ClawHub Security Audits，2026-12-21 r1496C 实拉）+ skills.sh `/audits` 三方并列表；逐串命中 `Audits are strong safety signals, but they are not a guarantee that a release is risk-free` / `Audit status tells you how to react to the audit result` / `Risk level describes blast radius` / `A Pass is reassuring, but it does not replace your own judgment` / `Audit could not be completed` / `Audits have not finished yet`）
- **★两轴不可混**：**status＝我该怎么办**（Pass / Review / Warn / Malicious / Pending / Error），**risk＝它有多大爆炸半径**（Low / Medium / High）。官方原话："发布型技能可以是 Review + Medium"——不是恶意，而是"用途正当但握有真实账号权限"。
- **★`Pending` 与 `Error` 必须单列**：审计没跑完、审计跑失败都不是 Pass。判据：**"没查"与"查过没问题"在结论里要写成两种字**，不许合并成"未发现问题"。
- **★多家审计可以互相打架，按最严者处置**：同一批技能里，Gen 判 `Safe`、Socket 报 `0 alerts`、Snyk 判 `Critical` 同时存在；**4.9M 安装量的头名在 Snyk 是 Critical**——安装量与安全性不相关，不能用热度代替安全判断。
- **★装前四看**：总体 status、risk 等级、findings 明细、它要求的凭据/权限/环境变量；再看 owner、版本、changelog 等信任信号。**Pass 也只降低概率，不替代判断**。
- **落地口径**：引入外部技能/插件/脚本前，把"该怎么办"和"有多大权力"分开写；未完成审计写成未完成；多源结论冲突时按最严一档处理；不拿安装量当安全证据。**提升层：工具（第三方能力引入治理）**。触发词：审计双轴、status vs risk、Pending 不算通过、多家审计打架、安装量不是安全证据。


## 下沉·r1305B-3

## r1305B-3 · 根被卸载后仍保持选中并"大声失败"，绝不静默回退到别的根

- **★卸载不等于回退**：所选根卸载后，查找与调用以 `TOOL_REGISTRY_UNAVAILABLE` 失败；**未加载的根保持选中状态**，不会悄悄去用另一个根。→ 判据：**能力消失要表现为错误，不能表现为"换了个来源照常工作"**，否则权限边界被静默改写。
- **★根不得包含或读取自身**：`setRoot()` 直接拒绝这样的注册表，避免"根通过自己查询自己"形成环。
- **★同一个根重复选中不重复包含**：注册贡献只被包含一次，避免工具被注册两遍后产生重名冲突。
- **落地**：给工具集/插件集设计"根"概念时，把"根丢失=硬错误"写进契约；宁可任务失败，也不要落到另一个权限面。
- **提升层**：工具（根生命周期）／工作流（权限面稳定）。触发词：TOOL_REGISTRY_UNAVAILABLE、unloaded root stays selected、no silent fallback。


## 下沉·r1305B-4

## r1305B-4 · 每个模型步在请求前冻结工具清单：本步之后才出现的工具一律 UNKNOWN_TOOL

- **★可见性按步冻结**：每次模型请求前，把当时可见的条目捕获成 `ToolStep`；该步的 schema、批量执行、程序内调用都只能用这份清单。
- **★这带来一个可预期副作用，且应当被接受**：调用"同名替换后的新定义"，或调用"模型响应期间才加进来的工具"，在本步内一律 `UNKNOWN_TOOL`，下一步才生效。→ 判据：**工具面在一步之内不可变**，换来的是可复现与可审计。
- **★错误要教会模型下一步怎么做**：失败消息要列出本步可调用的条目（例如只暴露程序入口时，明确告诉模型"用 run_code"），而不是只说"没有这个工具"。
- **★派发只跑"调用被准备时捕获的那份定义"**：注册表在执行开始时已不再提供该定义，也按 UNKNOWN_TOOL 失败，避免"检查和执行用了两个不同版本"。
- **落地**：自建 agent 循环时，在组装请求处快照工具清单并全程引用；工具热更新留到下一步生效，别在步内换实现。
- **提升层**：工具（清单冻结）／工作流（步内可复现）。触发词：ToolStep、UNKNOWN_TOOL、snapshot at request assembly、step-frozen tool surface。

## r1498B-1 · 把"先计划后执行"做成门，不是写成叮嘱：要求模式下没记录计划就拒绝改数据的调用（来源：GitHub `go-steer/core-agent` `README.md`，SHA `2b9a1dd22a231c537f05aa9791b0f12f4f4fa3c1`，2026-12-21 r1498B 经 GitHub MCP 实拉；逐串命中 `Plan-first enforcement (permissions.plan_mode + record_plan tool + /replan slash)` / `under required, denies mutating tool calls until the model has recorded a plan for the current turn` / `turns "research → approve → execute" from a prompt convention into a substrate primitive` / `Under advisory (v2.9+) the plan artifact is still recorded but nothing is blocked, for unattended runs with no operator to approve` / `ask / auto / acceptEdits / plan / allow / yolo` / `auto places an approver model in front of the person`）
- **★需求分级**：`required` = 未记录本轮计划即拒绝所有变更类调用（读、搜不拦）；`advisory` = 只强制记录、不拦（无人值守时用）。同一套机制两档，避免"要么全拦要么全放"。
- **★计划是产物不是感想**：`record_plan` 落一条可检视的计划记录，改主意走 `/replan`——计划必须有版本痕迹，不能口头改。
- **★批准者分档**：`ask` 问人、`auto` 先过一个批准模型再问人、`acceptEdits` 自动接受编辑、`plan` 只读规划、`allow`/`yolo` 全放。**默认不是 yolo**；"谁批准"要显式选，不能靠模型自觉。
- **★配套**：变更类调用被拒时要把"去记录计划"作为下一步提示返回，而不是空拒。
- **判重**：库内 `plan_mode` 仅 KB 2 处、`SKILL.md` 0 处；无"required/advisory 双档 + 计划版本痕迹"表述。重叠 <20%。**提升层**：工作流（执行门）/ 工具（计划记录器）。触发词：plan_mode、record_plan、required/advisory、变更类调用拦截。

## r1502B-1 · 权限"改了没生效"先问是哪一层把它关掉的：一条 explain 同时打印生效档位、来源层与修复位点（来源：docs.openclaw.ai `gateway/sandbox-vs-tool-policy-vs-elevated`，8,532 字符，2026-12-21 r1502B 实拉；逐串命中 `openclaw sandbox explain` / `effective sandbox mode/scope/workspace access` / `whether the session is currently sandboxed (main vs non-main)` / `effective sandbox tool allow/deny (and whether it came from agent/global/default)` / `elevated gates and fix-it key paths` / `only non-main sessions are sandboxed (common "surprise" for groups/channels)` / `overrides agent mode`；全库 `sandbox explain` 0 · `fix-it key paths` 0）

- **★一次答四问**：`sandbox explain` 打印四样——生效的 sandbox 模式/作用域/工作区可见性；当前会话**到底有没有被沙箱**（main 与非 main 不同）；生效的工具 allow/deny **以及它来自 agent/global/default 哪一层**；elevated 闸门与修复配置的键路径。→ 判据：权限结论必须先有这份输出，再去改配置；只读单个配置文件永远答不出"现在生效的是什么"。
- **★层叠覆盖是常态**：operator role 的 `sandbox: "required"` 覆盖 agent 级 mode，且不能被 elevated 或 host 覆盖绕过；沙箱起不来时阻断执行，**不退回宿主**。→ 判据：看到"设了 all 还是跑在宿主"，先查角色级强制位，而不是继续加配置。
- **★默认档有个反复踩的坑**：`non-main` 只沙箱非主会话——群聊/频道这类"看起来被管、实际没被管"的场景正落在缺口里。→ 判据：写隔离结论必须带**会话类别**，不能只写"我们开了沙箱"。
- **落地**：任何权限判断走三步——跑 explain 留输出 → 改配置 → 复跑对比档位与来源层；两次输出一起存档，作为"确实生效"的证据。
- **与既有条分工**：既有条管四层各自职责、deny 优先、只读为结构性缺席；本条管**生效值的来源层与诊断入口**，重叠约 40%，独有增量 >55%。
- **提升层**：工具（explain 诊断）／工作流（改前改后双快照对比）／可复用 Skill（权限排障四问）。触发词：sandbox explain、来源层 agent/global/default、non-main 缺口、operator role required、fix-it key paths。
## r1511B-2 · 工具参数可以"半自动填充"：`$fromAI(key,...)` 里 key 只是给模型的提示，不是引用（来源：docs.n8n.io `build/integrate-ai/ai-examples/use-ai-for-parameters`，8,158 字符，2026-12-21 r1511B 实拉；逐串命中 `aren't references to existing values` / `think of these arguments as hints` / `must be between 1 and 64 characters` / `only contain lowercase letters, uppercase letters, numbers, underscores, and hyphens` / `string, number, boolean, or json` / `Generated by AI: {{ $fromAI("subject") }}`）
- **★key 与参数名不同**：`$fromAI('email')` 的 key 是**提示词**（告诉模型"这里要邮箱"），不是变量引用；模型从上下文、其他工具、输入里去找，聊天场景找不到会反问用户。key 限 1–64 字符、只允许字母数字下划线连字符。
- **★可选三件套**：`description`（补上下文）、`type`（string/number/boolean/json，默认 string）、`defaultValue`；写成 `$fromAI("numItemsInStock","Number of items in stock","number",5)`。
- **★可以只让模型填一段**：`Generated by AI: {{ $fromAI("subject") }}` —— 固定前缀人定、可变部分模型填，比"整字段交给模型"更可控。判据：**结构由人写死，内容才交给模型**。
- **提升层**：工具（工具参数设计）／工作流（人机分工填参）。触发词：fromAI、参数交给模型、key 是提示、defaultValue、type、半自动填参。

## r1572A-4 · 通道自己也是一个"可写配置面"和一个"可冒用身份"（来源：docs.openclaw.ai `gateway/config-channels/workplace-chat`，1,071 词，2026-12-24 r1572A 一手实拉；逐串命中 `posts and reads as the person who authorized it` / `It may read up to 100 recent messages` / `Allow config changes from Slack` / `A channel's setting wins over the account's` / `Native streaming and the typing status need a reply thread. Without one, progress posts only the final answer`）
- **★`postAs: "user"` 会让 bot 用人格发言**：启用后**以其授权者本人的身份发言并读取**，凭据换成 `userToken` 而非 `botToken`。风险是双向的：对外看是人说的（可追责到人）、对内读到的也是这个人能看的一切——审计里必须写明"这条消息的发言主体是人不是 bot"。
- **★进群自动播报要读历史**：`joinIntro` 默认开，进一个被放行的频道会**读最多 100 条近期消息**再发一条介绍。这就是一次"进群即扩面"的动作，敏感群应当关掉或先清历史。
- **★通道能反过来改配置**：`configWrites` 默认 **true**，允许从 Slack 侧改配置。等于把"配置文件写权限"开给了聊天平台；不需要时必须显式关。
- **★覆盖优先级要背下来**：频道级 > 账号级 > 全局（`allowBots` 明写"频道设置压过账号设置"）。排障时先看最内层，别从全局猜。
- **★流式与"正在输入"依赖回复线程**：没有线程时 `progress` 模式**只发最终答案**。发现"没有中间进度"先查线程，而不是怀疑流式坏了。
- **判重**：`postAs` 0 命中 · `joinIntro` 2 处仅配置列举 · `configWrites` 8 处均为字段清单 · `Native streaming` 0 命中；`execApprovals`（Slack 审批字段）与库内 Matrix/Telegram 审批条款重叠约 65%，**本点不含 execApprovals**，只保留身份、历史面、配置面与覆盖优先级四项增量。**提升层**：工具（通道权限面清单）／工作流（接通道前先关三样）／可复用 Skill（"通道即可写面"）。
- 触发词：postAs user、joinIntro 读 100 条、configWrites、频道级压账号级、无线程只出最终答案。

## r1573C-4 · 审批要落在"发起处"，新发现的对象默认待批，策略钩子必须拿得到可信请求者身份（来源：docs.openclaw.ai `releases/2026.11.4`，7,562 词，2026-12-24 r1573C 一手实拉；逐串命中 `Fixes Telegram approval cards appearing in the root DM instead of the originating private topic when the requester is also an approver on the same bot account` / `Prevents Tlon citations outside the current allowed scope from expanding and keeps discovered channels awaiting approval when their settings are saved` / `With auto-discovery enabled, or in the current owner’s one-to-one DM, citations to channels the bot can read can still expand. Group DMs do not receive the owner exception` / `Fixes MCP tool-policy hooks missing available trusted CLI requester identity`）
- **★审批卡要回到"发起处"**：申请人在 A 私聊话题里发起，审批卡就不能出现在**根 DM**——否则审批人在错误上下文里看到请求，容易错批或重复处理；还要**防止同一话题出现重复终态**。
- **★"能读"不等于"可扩散"**：机器人可读的频道，**引用不得越出当前允许范围**；**自动发现开启**或**当前 owner 的一对一 DM** 才允许扩展；**群 DM 不给 owner 例外**。
- **★新发现的对象默认"待批准"**：自动发现到的频道**即使设置被保存，也仍然 pending approval**——"发现"与"授权"是两件事，保存不等于放行。
- **★策略钩子必须拿到"可信请求者身份"**：MCP 工具策略钩子若拿不到可信的 CLI 请求者身份，就无法按人判权，只能退化成"一律按最严"或"一律放行"。判据：**钩子里没有可信主体，这条策略等于没写**。
- **★判据**：一次审批要能回答三问——**在哪发起的？批的是谁？范围到哪为止？**三问缺一，就等于让审批人凭界面猜。
- **判重**：`awaiting approval` 3 处均为"草稿待批"与"禁用待批准作业"语境（产物状态、作业生命周期），无"新发现对象默认待批" · `requester identity` 0 · `root DM` 0。**提升层**：工具（审批面）／可复用 Skill。
- 触发词：审批回发起处、不落在根 DM、可读≠可扩散、群 DM 无 owner 例外、发现即待批、策略钩子要可信主体。

## §r1576B-4 · 审批旁注只引导不改参数；参数披露按渠道分级（全文见 `references/knowledge-base.md` §r1576B-4，本行仅留路由）

- 要点（来源：docs.openclaw.ai `releases/2026.12.18`，46,134 词，2026-12-24 r1576B 一手实拉；逐串命中 `Lets you add a note for the agent when approving or denying a command on supported live chat cards. The note guides the agent without changing the command, and anyone with access to the chat can read it` / `Shows MCP argument values in Control UI approval details for Codex and keeps both ends of long shell commands visible. Channel and push summaries still show only argument names for MCP calls`）：① 审批旁的说明是**引导**（准/不准之后该怎么办），**不得被当成参数修改**——真正要改参数就应重新发起一次审批；② 旁注**对能看该会话的所有人可见**，写之前按"群聊可见"标准约束；③ 参数披露分渠道：端内审批页显示参数值以便判断，**渠道/推送摘要只显示参数名**，避免把敏感值推到弱管控通道；④ 走 worker 或后续跟进的审批不支持旁注，别承诺。**提升层：工具（审批面）／工作流（人工介入设计）**。

## §r1577A-2 · 审批要能读到"全文 + 不可见字符"，摘要与位移都能骗人（全文见 `references/knowledge-base.md` §r1577A-2，本行仅留路由）

- 要点（来源：docs.openclaw.ai `releases/2026.12.16`，8,511 词，2026-12-24 r1577A 一手实拉；逐串命中 `Choose Review full content to inspect the message and attachment data page by page` / `The dialog marks hidden characters that could disguise or reorder text` / `Lets you review complete MCP App messages, attachments, board prompts and file paths before approving them` / `Sends stop if the active conversation changes while delivery loads`）：审批对话框的摘要不足以支撑"批准"这个动作。判据三件套——**① 全文可读**（消息、附件、板提示、文件路径逐页可查，不是只给一行概述）；**② 不可见字符可见**（双向控制符之类能让显示顺序与实际字节不一致，必须标出，否则"我看到的"≠"我要批的"）；**③ 对象未变**（投递加载期间会话被切换就中止发送，别把 A 会话的批准落到 B 会话）。**提升层：工具（审批界面保真）／工作流（审批判据）**。

## r1580A-2 批准粒度：批准“程序”不等于批准它被包管理器拉起
- 要点（来源：https://docs.openclaw.ai/releases/2026.12.12（466,006 B / 41,565 词）；逐串命中 `no longer also approves running it through a package manager`）：**批准一个程序，不再连带批准经 `npx` / `pnpm exec` 这类包管理器运行它**——包管理器是另一条命令，可能需重新批准；`Always allow here` 只覆盖相同参数与相同目录；仅按路径给的手工权限反而更宽。→ 判据：**审批键至少是（可执行体、调用方式、参数、目录）四元组**，只记程序名会把“经包管理器执行”当成已批；盘点已授权限时把“仅路径”标成最宽档。**提升层**：工具（审批粒度）／工作流（授权盘点）。触发词：npx、pnpm exec、always allow here、path-only permission。

## r1582B-5 · 审批前的命令解析必须引号感知：引号里的 `<<` 是文本，不是输入重定向（来源：docs.openclaw.ai/releases/2026.12.19.md（130,102 B / 12,087 词，2026-12-24 r1582B 一手实拉）；逐串命中 `Allowed commands also no longer trigger an extra prompt just because quoted text looks like shell input redirection` / `Quoted << text alone no longer triggers a prompt` / `Actual input redirection still follows the approval rules` / `Stops unattended Gateway commands from waiting for approval when the rules require an immediate refusal` / [#230674]）

- **★关键词匹配不是解析**：命令里出现 `<<` 就被当成输入重定向去加一次审批，是**字面匹配**；原文修法是把**引号内的 `<<` 视为普通文本**，只有**真正的输入重定向**才走审批。→ 判据：审批触发条件必须建立在**引号/转义感知的 token 化**之上，不是 `in` 判断。
- **★两个方向都要防**：漏判（真的重定向被当成文本）与误判（文本被当成重定向）都会出事——前者放松了闸门，后者让人对弹窗疲劳并开始无脑点同意。
- **★“立即拒绝”档不得退化成“等待批准”**：规则要求立即拒时（原文条件：allowlist 模式 + `ask=off` + `askFallback=deny` + 自动复核被关），无人值守的 Gateway **不许挂着等人**；等超时等于把执行拖死（与 §无人值守面要立即拒绝同源，本条补的是**解析侧**）。
- **★判据**：把命令切成 token 之后再判语义；**先解析、后匹配**。凡是靠子串命中做安全判定的，都要列一遍“哪些字符会骗过它”（引号、转义、换行、注释）。
- **提升层**：工具（命令解析）／工作流（审批触发条件）／可复用 Skill（命令闸门的解析清单）。触发词：引号、`<<`、输入重定向、审批误触发、token 化、立即拒绝。

## r1583A-4 · 名称和地址不构成信任：本地 MCP 叫 openclaw、地址是回环，也不能自动批准

（来源：docs.openclaw.ai/releases/2026.12.14（Security and Privacy 段，Codex 本地 MCP 自动批准条）；逐串命中 `uses the name`／`local MCP server`／`automatically approving`）

- **实证**：Codex 曾因某个**本地 MCP server 名字叫 `openclaw` 且用本地地址**，就**自动批准**它的工具调用。
- **★判据**：信任只能来自**显式策略**（谁的签名／哪份 allowlist／哪次人工审批），不能来自**自报的名字、来源路径、回环地址**——这三样都是可自封的，坏人写一行配置就能满足。
- **★自封式信任的三种伪装**：①**官方同名**（server 名叫 openclaw / anthropic / official）；②**本机地址**（127.0.0.1、localhost、unix socket）；③**内部路径前缀**（看起来像内网目录）。它们只说明“东西在哪”，不说明“谁做的、能不能信”。
- **★落地改法**：把“名称/地址匹配”从**信任判定**里删掉，改成“要么在 allowlist 里，要么逐次审批”。地址只用于**可达性判断**，不参与授信。
- **★同类复查点**：插件市场的“官方认证”、MCP 描述里的“trusted”、镜像站的“verified publisher”，若只是字符串，一律按不可信处理。
- **提升层**：工具（信任判定的输入）／可复用 Skill（自封信任三问：名字谁起的？地址谁控的？谁签的？）。触发词：MCP 信任、auto-approve、localhost。

## r1584C-3 · 共享 MCP 服务的限流不得传染成“工具面消失”：保留最后完整列表，恢复后按当前策略重滤

（来源：docs.openclaw.ai/releases/2026.12.19（Plugins 段，MCP 工具分页限流隔离条 + 恢复后按当前限制过滤条）；逐串命中 `Stops a chat from requesting more pages of tools when another chat reaches the same MCP server’s rate limit`／`The last complete tool list stays available`／`offering a model tools that the chat now blocks`）

- **实证**：一个 chat 撞到同一 MCP server 的限流，不该让另一个 chat 的“拉取更多工具页”也失败——**最后一次完整工具列表保持可用**，等待结束后可刷新而无需重连；另一处修的是 Gateway 重启恢复嵌入会话时，**不得把当前已被禁止的工具再递给模型**。
- **★判据一：限流是“共享依赖的状态”，但影响面要限域**。同 server 的配额要按 server 聚合（否则 N 个会话各打一次），但**失败不得升级成“该 server 的工具全部不可用”**——保留上一份完整快照，模型继续用已知工具。
- **★判据二：快照是缓存，策略是实时**。恢复会话时工具清单必须按**当前**策略重新过滤，不能直接复用历史快照——历史里“当时允许”的工具现在可能已被禁（与 C-2 的附件缓存同理：缓存内容可以旧，权限判断必须新）。
- **★落地**：①工具清单分“内容快照（可旧）”与“准入判定（每次现算）”；②限流/分页失败记降级事件，不静默清空工具面；③恢复路径强制走一次策略校验。
- **★反面**：限流后清空工具列表（模型突然“什么都不会”）；恢复时照搬快照（把已禁工具又放出来）。
- **提升层**：工具（清单缓存分层）／工作流（限流降级）／可复用 Skill（快照可旧、权限必须新）。触发词：MCP、rate limit、tool list、恢复、工具面。

## r1586B-5 · “列表为空”是可证伪断言：必须带完整性标记，没翻到末页不许说空（来源：openclaw releases 2026.12.14 §Plugins and Integrations（PR #221781）；逐串命中 `Fixes empty or incomplete MCP conversation lists when matching chats appear beyond the first page of sessions` / `beyond the first page of sessions`）

- 命中的会话排在第 2 页之后时，只查第一页的实现会返回"空列表"——**空是查出来的，不是推出来的**。
- 规则：任何"空/无结果"结论必须附完整性标记：`scanned_pages`、`reached_last`、`total_count`（可得时）。没翻到末页就不许断言"没有"。
- 实现要点：遍历到 `has_more=false` 或触页数上限；触上限返回"已扫描 N 页未穷尽"，而不是空。
- 判据：构造"目标在第 3 页"的用例，结果必须非空；返空即实现缺陷。
- 与 si-safety「审计缺失不等于没发生」分工：那条管记录留存，本条管分页遍历，重叠约 40%。
- **提升层**：工具（列表查询）／工作流（“没有”类结论的证据要求）。触发词：first page、has_more、reached_last、空列表、完整性标记。

## r1587A-2 · 不能因为本地 MCP 服务自称 openclaw 且是本地地址就自动批准——名字和地址都不是身份（来源：openclaw releases 2026.12.14 §Security and Privacy（PR #217797）；逐串命中 `Fixes Codex automatically approving tools just because a local MCP server uses the name openclaw and a local address`）

- **自动批准的判据必须是那一个配置过的 server，不是它自称的名字 + 它监听的地址**：display name 可以自取，127.0.0.1 的端口任何本机进程都能占——按名字和 localhost 放行，等于谁都能顶名。
- **规则**：自动批准白名单绑定稳定标识（配置项 ID／可执行路径／证书或 token 指纹），永不绑展示名、host:port 或“是本机的”这种描述。
- **判据**：把同名的另一个本机进程挂到同一地址再连，自动批准不得生效；日志里要能看到批准命中的是哪条稳定标识。
- **与“设备身份是证明过才算”分工**：那条管 requester 身份来源，本条管工具服务端的自动信任判据，重叠约 30%。
- **提升层**：工具（服务信任判定）／可复用 Skill（MCP 自动批准检查项）。触发词：MCP 自动批准、同名 server、localhost、namesake、名字不是身份。

## r1588A-5 · 命令行改动会把受保护清单的条目静默删掉时，写前直接拒（来源：openclaw releases 2026.12.20 §Updates and Maintenance；逐串命中 `Rejects command-line changes before writing if they would silently remove entries from a protected list of agent models, channel accounts, MCP servers or secret providers.`）

- **四个受保护清单**：agent models、channel accounts、MCP servers、secret providers——属于「可以增改，但不接受被一条命令顺手抹掉」的配置面。
- **规则**：CLI 改动在**写盘之前**比对受保护清单：若本次修改会让其中条目悄悄消失（不是用户显式删除），直接拒绝并让脚本改为显式选择；而不是「先写了再提示」。
- **判据**：把「整段替换配置」「从模板回写」「迁移默认值」这类批量写路径都纳入同一道闸；对受保护清单只允许显式 delete 命令。**判重**：受保护清单 0 命中 · silently remove 0 命中。与 §r1582A-5（阈值守卫按可逆性选形态、别挡合法批量）分工：那条讲**量变告警**，本条讲**特定清单的存在性不容静默消失**。重叠约 15%。
- **提升层**：工具（CLI 写入闸）／可复用 Skill（受保护清单模式）。触发词：protected list、silently remove、MCP servers、secret providers、写前拒绝。

## r1592A-1 · 高风险审批卡不只给命令：要写清能重复几次与多久、收件人数与渠道、金额与去向、发布位置（来源：openclaw releases 2026.12.15 §Native Apps（PR #215046）；逐串命中 `which automation can repeat a command and for how long / message recipient counts and channels / payment amounts and destinations / where a post will appear`）

- **事实**（#215046）：Gateway 提供明细时，iOS/Android 审批卡直接展示：哪个自动化能重复这条命令、能重复多久；消息收件人数与渠道；付款金额与去向；帖子将出现在哪里。
- **★判据：审批不是「批不批这条命令」，而是「批不批它可能造成的全部外溢」**——同名命令只读一次与能被定时任务反复执行、发给 1 人与发到 5 个频道，风险完全不同。把重复范围/时长、受众规模与渠道、金额与去向、发布位置写进审批卡，人才有得判。
- **提升层**：工具（审批卡信息密度）／治理（爆炸半径）。触发词：approval card、repeat a command and for how long、recipient counts and channels、payment amounts and destinations。

## r1593A-1 · 审批卡显示被覆盖的环境变量名、不显示值：覆盖可审计、秘密不外露（来源：openclaw releases 2026.12.15 §Web UI（PR #214878）；逐串命中 `Live command approvals in the Control UI now show the names of overridden environment variables when supplied, but not their values`）

- **事实**（#214878）：Control UI 的实时命令审批（live command approvals）在请求带环境变量覆盖时，**显示被覆盖的变量名，但不显示其值**。
- **★判据：审批面「披露名」与「隐藏值」要同时成立**——只看命令文本看不出环境被改写，审批人需要看到**哪些变量名被覆盖**才能判断风险；但覆盖值往往是密钥或敏感配置，**值不进审批卡**（与 r1576B「端内审批页只显示参数名」同向，本条补上环境覆盖这一面）。
- **提升层**：工具（审批面披露粒度）/ 治理（环境覆盖审计）。触发词：overridden environment variables、names not values、live command approvals、环境变量覆盖、审批卡。

## r1594A-6 · 长命令审批卡显示首尾两端与隐藏字数，批准仍覆盖整条命令（来源：openclaw releases 2026.12.15 §Messaging（PR #214852 / #215500）；逐串命中 `show both ends of long commands and how many characters are hidden / Approval still covers the entire command / gateway.publicOrigin`）

- **事实**（#214852/#215500）：Discord、Slack、Google Chat 的审批卡对长命令**同时显示首尾两端**并注明**隐藏了多少字符**；批准仍然**覆盖整条命令**。缩略卡在 Control UI 已启用且配置了公网地址（`gateway.publicOrigin`）时链接到完整请求。
- **★判据：截断展示要让审批人知道「没看到的是什么」**——① 只留前缀会隐藏命令尾部的危险部分，必须首尾都露；② 写明隐藏字数，让审批人明白看到的是缩短版；③ 缩短的只是显示，不是授权范围（批准=整条）；④ 「看全文」链接依赖公网可达性，没有链接时要靠首尾+字数兜底。
- **提升层**：安全边界（审批可读性）/ 工具（审批卡模板）。触发词：both ends of long commands、how many characters are hidden、Approval still covers the entire command、gateway.publicOrigin。

## r1594C-1 · 目录变更后保存的 MCP 工具名只调原来那个被许可操作，否则报不可用（来源：openclaw releases 2026.12.15 §Plugins and Integrations（PR #218281）；逐串命中 `saved MCP tool names now call only the original permitted operation or report it unavailable instead of running a different tool / exact Tool Search catalog ID`）

- **事实**（#218281）：目录（catalog）变更后，已保存的 MCP 工具名只会调用**原本被许可的那个操作**，或报告该工具**不可用**，不再解析成另一个工具去执行。旧名字无法核实时，可改用 Tool Search 的精确 catalog ID，或（提供时）用唯一的直连名。
- **★判据：名字是「身份」不是「模糊匹配」**——① 目录变了，旧名查不到就报不可用，绝不能落到同名/近名的另一个工具上（调用漂移=静默改权限范围）；② 要给可用替代：精确 catalog ID 或 distinct direct name；③ 升级/重命名后旧名的唯一合法结局是「不可用」，不是「重定向」。
- **提升层**：安全边界（工具身份稳定）/ 工具（MCP 目录）。触发词：saved MCP tool names、call only the original permitted operation、report it unavailable、catalog change、Tool Search catalog ID。

## r1595B-1 · 无法完整检查的命令直接拒绝（即使 full mode）：超长/多层嵌套就拆开或写成脚本（来源：openclaw releases 2026.12.12 §Security and Privacy（PR #194350）；逐串命中 `refuses commands it cannot fully inspect, even in full mode / Split commands longer than 131,072 UTF-16 code units or with more than two nested shell wrappers / Use LF line endings for POSIX shell commands`）

- **事实**（#194350）：补上一个「shell 命令可能绕过所需审批直接执行」的缺口：OpenClaw 现在**拒绝它无法完整检查的命令**，即使 full mode 也一样。操作细节：POSIX shell 命令用 LF 换行（Windows 仍接受 CRLF）；超过 131,072 个 UTF-16 码元、或嵌套 shell 包装超过两层的命令，要拆开或写进脚本。
- **★判据：审不了就不放行**——① 审批/策略的前提是「完整看得懂这条命令」；解析不了、包得看不清 → 直接拒，不是放行；② 拆开写比猜它会干什么安全；③ 长度与嵌套层数就是检查能力的边界，超界时给出明确出路（拆命令/写脚本）。
- **提升层**：安全边界（fail-closed 检查）/ 工具（命令校验）。触发词：refuses commands it cannot fully inspect、even in full mode、131,072 UTF-16 code units、more than two nested shell wrappers、LF line endings。

## r1595C-6 · 并行批次开跑前先吃下待处理的纠正；首个工具跑完后可跳过剩余调用，已在跑的照常完成（来源：openclaw releases 2026.12.12 §Other QOL Improvements（PR #218031）；逐串命中 `act on a correction waiting before a parallel batch starts / After the first tool runs, the agent can skip remaining calls. Tools already running still finish`）

- **事实**（#218031）：并行批次**开始前**若已有等待中的用户纠正，agent 可以先按纠正行动；**第一个工具跑完后**可跳过同批剩余调用；**已经在跑的工具仍会跑完**。
- **★判据：批次是软的，纠正优先**——① 开批前先看有没有新纠正；② 一旦首个结果证明方向变了，剩余未发的调用直接跳过，不浪费；③ 已经在执行的停不掉（也别假装停掉），结果照收。
- **提升层**：工作流（并行批次中断点）/ 可复用 Skill（纠正插队）。触发词：correction waiting before a parallel batch starts、After the first tool runs、skip remaining calls、Tools already running still finish。

## r1596C-4 · 精确授权清单就是精确清单：Codex/Copilot/委派/后台续跑不得自动加「相关工具」（来源：openclaw releases 2026.12.18 §Security and Privacy（PR #218987 / #218988）；逐串命中 `within an exact list of approved tools instead of adding related tools / Trusted scheduled Codex runs with only that list can use approved, configured MCP tools`）

- **事实**（#218987 / #218988）：Codex、Copilot、委派工作与后台 follow-up 现在严格待在**已批准的精确工具清单**内，不再顺带加上「相关工具」；仅带该清单的可信定时 Codex 运行也可直接用已批准、已配置的 MCP 工具。
- **★判据：授权按枚举不按家族**——① 批了 read 不等于顺带给 write/edit；「相关工具」自动扩张=权限悄悄变大；② 委派/后台/续跑等衍生执行继承的是同一份精确清单；③ 想要更多显式加进清单。
- **提升层**：安全边界（最小权限继承）/ 工具（清单执行）。触发词：exact list of approved tools、instead of adding related tools、delegated work and background follow-ups、approved, configured MCP tools。

## r1597C-2 · 群外发调用同时受群限制+应答 agent 限制；调用中途的后续工具也受限，且有限制盲区（来源：openclaw releases 2026.12.16 §Security and Privacy（PR #226329）；逐串命中 `Outbound calls from supported groups and channels now apply the group’s tool limits alongside the answering agent’s, including on follow-up calls placed during the call.`）

- **事实**（#226329）：受支持的群/通道发起的对外调用，**群自身的工具限制与应答 agent 的限制同时生效**，**包括这次调用进行中再发起的后续工具调用**。盲区：provider 自带联网搜索与个人发送者规则不覆盖；共享会话里的私聊可解限；Discord 自动线程因是独立会话**不继承仅设在父通道的限制**。
- **★判据：有效工具集 = 群限 ∩ agent 限**——① 群聊里用的工具，**两边白名单取交集**；② 调用中派生的下一层工具调用**继续带同一把锁**，不能"第一层过了后面随便用"；③ 限制写在会话层才有继承：**独立子会话/线程不会自动继承父级限制**，要显式再设；④ 例外通道（provider 原生搜索、私聊解限）要单独堵。
- **提升层**：安全边界（工具权限交集）/ 可复用 Skill（白名单治理）。触发词：group’s tool limits alongside the answering agent’s、follow-up calls placed during the call、separate sessions don’t inherit restrictions。

## r1598B-2 · 沙箱能写仓库或 .git 元数据（或查不清能不能写）就跳过 Git 维护，并报告跳过了谁与原因（来源：openclaw releases 2026.12.17 §Updates and Maintenance（PR #226466）；逐串命中 `skip Git maintenance if a sandbox can write to the repository or its Git metadata, or if OpenClaw can’t verify that access`）

- **事实**（#226466）：手动 worktree 清理与显式重试，只要**沙箱能写该仓库或其 Git 元数据**，或 **OpenClaw 无法核实这项访问权限**，就都**跳过 Git maintenance**；清理结果要**报告跳过了哪些仓库以及原因**。`openclaw worktrees gc --retry-deferred` 会重新检查访问；空闲清理照常；缺对象时应在授权的隔离环境修复或从可信来源恢复。
- **★判据：清理触发的仓库命令，其安全性取决于「谁能写 .git」**——① `git maintenance` 会读仓库配置并跑钩子或外部命令；不可信沙箱可写仓库或 `.git` 时执行它 = 让沙箱内容在主环境执行；② **查不清能否写 = 按能写处理**（fail-closed），跳过并**点名仓库 + 原因**，不要静默略过；③ **只读挂载不能证明过去没被改过**——「现在只读」不等于「之前没写入」。
- **★自查**：任何由宿主发起的仓库维护或钩子类命令，先确认目标仓库及其 `.git` 不在可写沙箱的触及范围内。
- **提升层**：安全边界（沙箱写权与宿主命令）/ 工作流（跳过并报告）。触发词：Git maintenance、Git metadata、sandbox can write、can’t verify that access、skipped and why、worktrees gc。

## r1598C-2 · 输出预览被截断时可读自己命令/网页请求的完整结果文件（只读、仅本会话），不要重跑（来源：openclaw releases 2026.12.16 §Other Bug Fixes（PR #226141）；逐串命中 `read the full results of their own long commands and web requests instead of rerunning them when the preview cuts off / The files advertised by `exec` and `web_fetch` are read-only and remain inaccessible to other sessions`）

- **事实**（#226141）：受限于自己工作区的 agent 现在可以**读取自己长命令与网页请求的完整结果**，不必在**预览被截断**时**重新执行**命令；由 `exec` 与 `web_fetch` 给出的结果文件是**只读**的，且**其他会话仍不可访问**。
- **★判据：「输出被截断」不是「重跑一遍」的理由**——① 重跑会带来重复副作用与额外成本（写入、外发、计费），能读到完整结果就先读；② 提供「完整结果文件」的通道要**只读**，且**限定在本会话/本工作区**，别为了可读把权限放开给别的会话；③ 与 r1598A-4（空输出先查动作是否已生效）同向：截断或空输出先查已有产物，再决定是否重做。
- **★自查**：工具输出截断时附上「全文在哪」的路径或句柄，不要只提示「已截断」却逼 agent 重跑。
- **提升层**：工具（完整结果可读通道）/ 工作流（避免重复执行）。触发词：preview cuts off、full results、long commands、web requests、rerunning、read-only files。

## r1599B-1 · 保存即开始配置，不让别的通道连通检查挡路；后台刷新不覆盖更新编辑、不复活过期报错（来源：openclaw releases 2026.12.12 §Installation and Onboarding（PR #219104）；逐串命中 `Starts channel setup as soon as you save, without waiting for connection checks on other channels.` / `Background refreshes preserve newer edits and keep outdated errors out of Channels and Agents.`）

- **事实**（#219104）：通道配置一保存就开始 setup，不再等其它通道的连接检查；后台刷新会保留更新的编辑，并把过期错误挡在 Channels/Agents 之外。
- **★判据：保存采用乐观提交 + 版本化合并**——① 保存只等本对象写入，不等无关对象的健康检查；② 后台刷新回来时按编辑时间/版本号合并，**较旧响应不得覆盖较新编辑**；③ 过期错误绑定状态版本，版本前进后不再复显。
- **★反面**：保存后干等所有通道检查；后台轮询把用户刚改的字段刷回旧值，或把已恢复的错误再挂出来。
- **提升层**：工作流（乐观保存与后台对账）/ 工具（错误状态版本化）。触发词：starts channel setup as soon as you save、background refreshes、preserve newer edits、outdated errors。

## r1600C-9 · 迁移后凭证作用域与 API 身份都变了：All Knowledge Bases 键自动覆盖新库、受限键不覆盖，代码必须改用新库自己的 API 与新 ID（来源：Dify docs 2026-12-25 r1600-C 实拉 https://docs.dify.ai/en/cloud/use-dify/knowledge-base/upgrade-from-classic.md；逐串命中 `A key created for **All Knowledge Bases** also reaches the agent knowledge base, while a scoped key doesn't` / `your code has to call the agent knowledge base's`）

- **事实**（Dify upgrade-from-classic 文档 §What Carries Over，r1600-C 实拉）：升级保留 Permissions 设置以及原经典库开启的 API access；Workflow access 仅当有已发布的 Workflow/Chatflow 用过经典库时才默认开。密钥方面：**为「All Knowledge Bases」创建的 key 也能访问新的 Agent 知识库，而限定到单个库的 scoped key 不能。无论哪种，代码都必须调用新知识库自己的 API 并使用它的新 ID。**
- **★判据：数据迁移同时是凭证作用域与端点身份的迁移**——① **范围变宽**：All 范围旧键自动获得新库访问权，升级后检查该键现在能碰多少库、是否仍符合最小权限；② **范围不够**：库级 scoped 旧键到新库直接失效，需要新建/扩权并更新调用方；③ 旧 URL + 旧库 ID 不能继续用，客户端必须换新库 ID 与新 API 路径；④ 切换前用各调用方的实际密钥逐一路认证一次，别只看控制台开关。
- **★反面**：以为「权限都迁移了」旧脚本不用改 → scoped key 批量 403，或 All 范围键悄悄多了一个可读库造成越权；还用旧库 ID 调用新 API 命中不到。
- **提升层**：安全边界（凭证最小权限漂移）／工具（迁移端点身份）。触发词：All Knowledge Bases、scoped key、own API、new ID、API access、Workflow access。

## r1609A-1 · 语言级沙箱不是“拦住了”，而是 VM 根本不提供宿主能力；所有外部访问都必须显式注入并校验参数（来源：Pydantic Monty 官方文档 `concepts/security`，2026-12-25 r1609-A 实拉 https://pydantic.dev/docs/monty/concepts/security/；逐串命中 `Monty is a **language-level sandbox** , not an OS-level one` / `There is no container, no seccomp filter and no virtual machine` / `With no mounts and no host functions configured, the sandbox cannot read a file, read an environment variable, open a socket, or spawn a process` / `the capability does not exist in the bytecode VM` / `The interpreter performs no filesystem I/O at all` / `host functions, the objects wrapped in \`ClassInstance\` / \`ClassType\`, and the filesystem per feed, host modules per session` / `your**  code runs on the host with your process’s full authority`）

- **事实**：Monty 把“运行模型写的、没人审过的代码”做成语言级隔离——没有容器/seccomp/VM，解释器自身不实现任何访问宿主的操作；未配置 mounts 与 host functions 时，读文件、读环境变量、开 socket、起进程不是被拦截，而是 bytecode VM 中不存在该能力。解释器连文件 I/O 都不做，只挂起并描述所需操作，由宿主侧决定如何处理；所有外部可达面仅三条且全部 opt-in：`external_lookup` 主机函数、`ClassInstance`/`ClassType` 包装对象、按 feed/会话挂载的文件系统与宿主模块。
- **★判据：把“工具权限”前移到解释器能力表**——① 对模型生成的代码，先问“不注入任何能力时它能碰什么”，答案应是零（时钟/熵例外，可关闭或覆写 `os_policy`）；② 需要文件/网络/密钥时逐项显式注入，不继承宿主环境、当前目录、Docker socket；③ 注入项越像通用原语（`read(path)`、`fetch(url)`），越要在宿主回调里做参数白名单与范围校验——Monty 只保证“沙箱够不到你没给的东西”，不保证你给出去的回调安全；④ 包装对象用 `eager_attrs`/`lazy_attrs`/`allowed_methods` 名称白名单（默认空），`init` 默认 `False`，不给 `'all'` 式全开。
- **★反面**：把“我没给模型 shell 工具”当作“它不能写文件”，但执行环境保留了工作目录、环境变量或可写挂载；或给一个接受任意路径的宿主函数，等于把宿主机完整权限重新递给沙箱。
- **与既有条目分工**：`system/wb-tool-governance` 已有“移除环境权限 ambient authority”的规则清单；本条补语言级沙箱的实现形态（VM 无能力 + 三条 opt-in 面 + 回调参数校验），重叠约 30%，独有增量为具体隔离机制与注入面。**提升层**：工具（代码执行沙箱）/ 工作流（能力注入清单）。触发词：language-level sandbox、no ambient authority、bytecode VM、external_lookup、ClassInstance、MountDir、opt-in host access。

## r1609A-2 · 子进程 worker 也是不可信对端：空环境启动、逐帧校验、按调用方信任度决定 worker 是否复用（来源：同上 `concepts/security` 的 Crash isolation 段；逐串命中 `run every session in a \`monty\` worker subprocess` / `Workers spawn with an empty environment` / `Windows keeps only \`SystemRoot\`` / `The client treats every frame from a worker as untrusted input` / `enforces allocation budgets before growing decoded buffers` / `after 1000 checkouts by default` / `Set the count to 1 when callers do not trust each other`）

- **事实**：本地 `Monty`/`AsyncMonty` 池与原生 `@pydantic/monty` 把每个会话放在独立 worker 子进程里；worker panic/abort 只杀 worker，池回收并重启，调用方收到 `MontyCrashedError`、原会话丢失。worker 启动时环境为空（Windows 仅保留 `SystemRoot`），宿主机密钥不在其内存里；客户端把 worker 的每一帧当不可信输入，解码前先按分配预算校验，不守协议的 worker 直接丢弃。worker 默认复用后在第 1000 次 checkout 替换，互不信任的调用方应把 `max_checkouts_per_worker` 设为 `1`（每次全新 worker）。
- **★判据：进程隔离只隔离“崩溃”，不自动隔离“上一会话残留”**——① 启动即清空环境，不要把 API key/代理/令牌透传进代码沙箱；② 宿主机解析 worker 返回值时也要有长度/结构预算，防被攻陷 worker 用超大响应拖垮宿主；③ 面向多租户/多用户或处理高危输入时每会话新 worker；可复用前提是“同一信任域 + 上一会话不留下可利用状态”。边界：WASM 版跑在 Web Worker/worker_threads，不是子进程，JS 引擎崩溃或进程级 OOM 仍可能影响宿主。
- **★反面**：以为“有子进程”就安全——把宿主 env 原样传入、把 worker 响应当可信 JSON 直接 `json.loads` 扩内存、让互不信任的两段代码共用同一个被回收的 worker。
- **判重**：`MontyCrashedError`、`max_checkouts_per_worker`、`every frame from a worker as untrusted input` 全库 0。**提升层**：工具（代码执行隔离）/ 工作流（凭据不进沙箱）。触发词：monty worker subprocess、empty environment、SystemRoot、untrusted frame、max_checkouts_per_worker、MontyCrashedError。

## r1609A-3 · 资源上限是“预算桶”不是“进程看门狗”：内存按 allocator 计、等宿主不耗时，超限后错误不可捕获且必须丢弃会话（来源：Pydantic Monty 官方文档 `concepts/resource-limits`，2026-12-25 r1609-A 实拉 https://pydantic.dev/docs/monty/concepts/resource-limits/；逐串命中 `max_memory` / `budgets the bytes a worker requests from its global allocator, not process RSS` / `max_feed_duration_secs` / `max_turn_duration_secs` / `Sandbox code cannot catch memory or time limit errors` / `Discard the session after either error` / `A suspension-limit error ends only the feed` / `There is no lifetime execution budget for a session`）

- **事实**：Monty 的上限分桶且各管一段：`max_memory` 计 worker 向全局 allocator 申请的字节（含编译代码、临时值、类型检查），**不是 RSS**，线程栈/宿主回调/宿主对象保留的内存不在内；`max_feed_duration_secs` 限一次 feed 的执行时间，`max_turn_duration_secs` 限两次 host round trip 之间，**等宿主函数、OS 回调或 sleep 的时间不计入**；`max_suspensions` 限整个 checkout 的宿主交互次数；`max_recursion_depth` 默认 1000，沙箱不能用 `sys.setrecursionlimit()` 改；`request_timeout` 是每 turn 的墙钟兜底，超时会杀 worker。错误语义不同：内存/时间上限错误不可被沙箱代码捕获，**必须丢弃该 session**（即使 checkout 还能收下一次 feed，状态也不保证有效）；suspension 超限只结束当前 feed，session 还可继续但不能再次挂起；`RecursionError` 可捕获且不终止执行。会话没有生命周期总时间预算，沙箱也看不到剩余预算。
- **★判据：按“谁消耗、能否恢复”选上限与处置**——① 防内存炸弹设 `max_memory` 还要给容器留 worker 基线、headroom 与宿主内存；② 有大量宿主调用的长任务，单靠 feed 时长不够——宿主回调自己设 deadline，另设 `max_suspensions` 防来回次数爆炸，并用 `request_timeout` 兜底硬超时；③ 捕获到内存/时间超限一律新开 session，别在旧 session 上“再试一次”；④ 只有 `RecursionError` 或 suspension 超限可在确认状态可用后继续；⑤ 远程会话只转发 `max_memory` 而不能强制验证，别把客户端限制当服务端保证。
- **★反面**：用 RSS 估算 `max_memory`、以为 `request_timeout` 覆盖整次 feed、在 `TimeoutError` 后复用同一会话继续写文件/跑代码。
- **判重**：`max_suspensions`、`uncatchable TimeoutError`、`global allocator, not process RSS` 全库 0；与 r1609A-2 的进程隔离互补（一个防越权/崩溃扩散，一个防资源耗尽与错误状态污染）。**提升层**：工具（资源限额与错误语义）/ 工作流（超时后重开 session）。触发词：max_memory allocator bytes、max_feed_duration_secs、max_turn_duration_secs、max_suspensions、request_timeout backstop、discard the session。

## r1610C-2 · Lead 模式的硬门禁：Alma 会话直接删工具；Claude Code/Codex 用 PreToolUse 钩子按 pane 识别，只放行 `alma` 与文本过滤，联不上 Alma 时 fail-open 防卡死（来源：同上 `docs/lead.md` §Lead mode（herdr chats）；逐串命中 `inert in every chat but those in lead mode` / `Alma unreachable → allowed (a chat is never stuck)` / `exits 2, which refuses the call` / `a backslash escapes nothing` / `an \`@'…'@\` here-string is a brief fed in` / `Codex runs a new hook once the user trusts it`）

- **事实**：Alma 自家聊天进入 lead mode 后由宿主**直接收回工具**：只留 `Bash`（限 `alma …` 与文本过滤，禁止写文件）、`Skill`、`WebSearch`、`WebFetch`、`AskUserQuestion`，其余全关，并自动加载 `lead` skill 告诉模型“只计划/委派/追问/汇报，不亲自干”。但对 Claude Code/Codex 这类外部编码 agent，Alma 不能没收工具，只能“便签 + 门禁”：
  - **便签**：空闲时往聊天里打一行 lead mode on/off；若开关在其生效前又切回，则两条都不发。
  - **门禁**：在 `~/.claude/settings.json` 与 `~/.codex/hooks.json` 注册一次 `PreToolUse`，matcher `"*"`，指向 `<userData>/leads/lead-gate.sh`（Windows 用 `.ps1`）。脚本先找聊天窗身份（`HERDR_PANE_ID`，或 `hc:$HC_TERMINAL_ID`）对应的 `<userData>/leads/panes/<pane>`——该文件存本 Alma URL；**没有这个文件就立刻 exit 0**，所以对非 lead 会话完全惰性。否则 POST `/api/lead/gate` 问服务：allow 放行；deny 打印理由并 **exit 2** 拒绝该工具调用。**Alma 不可达时直接放行**（宁可与门禁失联也不让聊天卡死）。Grok Build 也读 `~/.claude/settings.json`，但其工具字段是 camelCase `toolName/toolInput`，钩子要兼容两套命名。
  - **允许清单**：shell 只允许 `alma …` + 文本过滤；读工具 `Read/Grep/Glob/LS`、`Skill`、`WebSearch/WebFetch`、`AskUserQuestion`、`TodoWrite`、`Task*`、`ToolSearch`、plan mode；Codex 的 `shell/exec_command`（同样要查）、`web_search`、`update_plan`；Grok 的 `run_terminal_command`（查）/`read_file/grep/list_dir/web_*/todo_write/ask_user_question`/命令输出工具/plan mode。其余（编辑、写入、MCP 工具、subagents）全部拒绝。Windows PowerShell 需按真实语法判：反斜杠不转义、`@'…'@` here-string 可把 brief 喂进来、`2>$null` 无害、`alma.cmd/alma.exe/& "…\alma.cmd"` 都算 alma、常见 cmdlet 当文本过滤；**不许 script block**。
  - **生效时机**：agent 只在会话启动时读 hooks，先开着的会话在钩子安装后只收到便签、要重启才受门禁；Codex 新 hook 要用户在 `/hooks` 里审一次信任；pi 与 agy 只有便签、无门禁。
- **★判据：两类 agent 分开治理**——自家可改工具的宿主用**能力收权**，外部 coding agent 只能叠**前置钩子**（且写清 fail-open 与生效延迟）；门禁脚本要从调用方取会话身份→查映射文件→问服务，避免全局误拦；命令解析用宿主真实 shell 语义而非简单字符串前缀。
- **★反面**：以为挂了钩子就立刻对已经开着的 Codex 会话生效；把“Alma 不可达就放行”当强安全边界（它是可用性优先，不是沙箱）；只匹配 `Bash` 不匹配 Codex 的 `shell/exec_command` 或 Grok 的 `run_terminal_command`；PowerShell 按 bash 规则解析导致误判。
- **判重**：`inert in every chat but those in lead mode`、`Alma unreachable`、`exit 2`、`a backslash escapes nothing`、`Codex runs a new hook once the user trusts it` 全库 0；与 r1610C-1（lead 架构）和 `wb-tool-governance` 既有 pre/post-execute 守卫分工，本条补**跨 agent 的 lead 模式门禁与 fail-open 语义**。**提升层**：工具（PreToolUse 门禁）/ 工作流（角色权限降级）。触发词：lead-gate.sh、PreToolUse matcher *、HERDR_PANE_ID、lead/panes、exit 2、fail-open、lead mode hook、Codex /hooks trust。

## r1611A-2 · 插件 manifest 的 permissions 只是告知不是安全边界：安装即授予、只挡宿主 plugin API，Node `fs`/`child_process` 直通（来源：Alma `docs/plugin-system-design.md` §6.2 / §14，33,438 B，2026-12-25 r1611-A 经 GitHub MCP 实拉；逐串命中 `permissions gate the plugin API` / `granted when it is installed` / `A permission the manifest doesn't list is refused` / `ordinary code in Alma's server process` 全库 0）

- **★清单权限如何授予**：插件 manifest 的 permissions **在安装时就被授予**，Alma 不会先弹窗询问；manifest 没列的权限会被拒绝；`PUT /api/plugins/:id/permissions` 可以单独授予或拒绝某一项，**被拒绝的保持拒绝**。从表面看像一套权限系统。
- **★但它们只挡 `context.*`（宿主 plugin API），不是安全边界**：插件是运行在 Alma 服务器进程里的**普通代码**，可以直接用 Node 自己的 `fs`、`child_process` 和网络，绕过那层 API。文档原话：`They gate the plugin API (context.*) only.` / `Permissions therefore tell the user what a plugin means to use. They are not a security boundary.` `/ §14：“No sandbox: a plugin runs in Alma's server process and can do whatever the user's account can. Isolation is not built.”`
- **配套事实**：插件类型含 tool / ui / theme / provider / transform / integration / composite；来源可为本地文件、全局目录、NPM、URL、marketplace；热重载启用/停用无需重启；permission 区分 `filesystem:read/write/delete`、`filesystem:path:<path>`、`shell:execute`、`process:spawn`、`network:fetch`、`network:localhost`、`network:domain:<domain>`、clipboard、chat、settings、providers:`providers:manage`、`tools:register`、`ui:webview` 等。**但这些粒度和取值只约束通过插件 API 的调用**。
- **★判据**：安装第三方插件/扩展前按“**与用户同权限的可执行代码**”评估——看源码、发布者、签名与更新通道，而不是看 manifest 的 permissions 列表就放心；真正需要隔离时用 OS 账号、容器、虚拟机或独立用户上下文，别把“宿主 API 权限项”当沙箱。自写插件需要最小权限时，结构上用子进程/受限账号，不靠 manifest 声明。
- **★反面**：把“permissions 里没写 `filesystem:write`”当成插件不能写文件（它可直接 `fs.writeFile`）；把 `PUT permissions` 的 deny 当安全阻断；让同进程插件处理不可信输入；只看 marketplace 的权限说明做安全评审。**判重**：`not a security boundary` 虽在 11 处旧文出现，但均非“插件 manifest 权限只挡 context.*、安装即授予、Node fs 直通”的机制；上述四条逐串全库 0，重叠 <30%。**提升层**：工具（第三方插件能力边界判定）/ 可复用 Skill（插件安装前审计清单）。触发词：PluginManifest、permissions、context.*、plugin API、ordinary code、server process、no sandbox、Node fs/child_process、安装即授予。

## r1613B-3 · 契约解析只报“声明事实”：不碰端点、不打开外部引用、不求值示例；未知 YAML 标签拒收、重复映射键拒绝；partial 证据不许升级（来源：同上 `morluto/rea` `docs/api-contracts.md`，SHA `277ecae6fbaf74a1afbea3fbb4213e4aa42c4ab7`，2026-12-25 r1613-B 经 GitHub MCP 实拉；逐串命中 `AnalysisInputError` / `duplicate_json_members` / `external references are never opened` / `examples are never evaluated` / `a later hash is not substituted` / `exhausted page never upgrades` 全库 0）
- **★静态契约清单的“不碰”边界**：`inspect_api_contract` 只读本地文件，**任何 profile 都不联系端点**；只跟同文档 Path Item 引用，**sibling/remote 引用和 server 永不打开，examples 永不求值**。→ 判据：**说“支持 OpenAPI”不等于验证过服务端行为或全规范一致性**；报告必须分开“声明清单”和“运行时验证”。
- **★未知语义拒绝，不猜**：本地 YAML 标签 parser 解析不了（如 `!custom`）直接 `AnalysisInputError`，因为标签可能定义该值含义；YAML 重复映射 key 拒绝（无法判断作者意图），JSON 重复成员则沿用 last-value-wins 并在 `source_coverage.duplicate_json_members` 记为 JSON=`last-value-wins` / YAML=`rejected`。→ 判据：**未知标签、歧义键、冲突字段不得静默压成“看起来像”的值**。
- **★残缺要显式标，不允许被分页/补查洗白**：取消或保留事实上限中断遍历但已保留 ≥1 行时，`source_coverage.status = partial`、只有已检查行；分页耗尽永不把覆盖升级为完整；已附加 Evidence 后**后读的文件哈希不替换它**，也不重读文件重建行；`source pointer` 缺失/环/冲突/外链让邻接 inline slot 保持 unknown 并带诊断；完整 schema 验证始终标 skipped。
- **★失败前也留最小证物**：读校验通过后、解析/验证失败且尚无任何 operation/reference/diagnostic 行时，typed error 保留紧凑 `file-snapshot-hash`（路径、digest、字节数）；语法诊断不引用源 JSON 文本（避免把敏感内容带进日志）。
- **★对恶意共享 spec 的自查**：`max_file_bytes`、YAML alias 扩展预算 `max_alias_expansions`（默认 100，最大 1,000,000）、JSON 嵌套 1,000、GraphQL token 262,144 / comments 65,536 / AST depth 128，超限是 typed capacity refusal；调大预算要显式改参数，不靠分页绕过。
- **判重**：上述逐串全库 0；与工具治理既有的“不可完整检查即拒绝”（r1595B-1）重叠约 25%，本条独有增量是**声明清单不碰运行时、未知标签拒绝、partial 不可升级、已附证据不可被后哈希替换、解析器资源预算**。**提升层**：工具（契约解析安全边界）／工作流（证据账本）／可复用 Skill（接口声明验收）。触发词：AnalysisInputError、unknown YAML tag、duplicate mapping key、partial coverage、immutable evidence、never open external refs、never evaluate examples、source_coverage。
## r1616A-2 · 启动探针策略语义：普通 DENY/ASK 不会阻止 agent 启动，只有"变形"生效；评估不了才 fail-closed（来源：omnigent-ai/omnigent `docs/POLICIES.md`，SHA `1b3f438295bebd5609180279434e86d24160e5a4`；逐串命中 `sys_agent_start` / `synthetic` / `transform` / `Do not rely on a tool-call DENY to gate which agents may launch` 全库 0）

- **事实**：Omnigent 的 `enforce_sandbox` 是在 runner **重放工具调用策略**时对一个合成的 `sys_agent_start` 探针求值的。启动探针上只有**变换（transform）**会生效：策略返回 ALLOW 并返回替换 payload（且保留 `name` 与 `arguments` 两个字段）时会重塑启动配置，并继续链到后面的策略。**普通 DENY 或 ASK 判决不会阻止 agent 启动——只被记录并忽略**；因此一个恰好拒绝 `sys_agent_start` 名称的通用工具白名单或成本闸门，并不会阻止 agent 启动。原文：`Do not rely on a tool-call DENY to gate which agents may launch; there is no agent-start policy phase today.`
- **唯一的启动拒绝条件**：策略**根本无法评估**时才 fail-closed——抛异常、handler 解析不到，或返回的 transform 丢掉了探针的 `name`/`arguments` 形状，因为这时它的目标沙箱变换未知。换言之：**"评估成功但判 DENY"放行，"评估失败/形状破坏"拒绝**——与常规工具调用的 fail-closed 方向相反，是启动阶段的特殊语义。
- **相关边界**：`enforce_sandbox` 还控制 `allow_network`、`write_paths`（可带 `copy_on_write`）、`read_paths`、`env_passthrough`。子进程环境默认 **deny-by-default**：只有共享基础（`HOME`/`PATH`/代理与 TLS/区域设置/`TMPDIR`/Omnigent 会话标记）+ harness 自己的变量族；通用 ACP agent 没有厂商变量族，需要显式 `env_passthrough`（例如 `GEMINI_API_KEY`）。Agent 在 `initialize` 握手失败且原因不明时先查这一项。请求阶段策略对附件只收到文件名与 content-type，`text` 为空；附件投递限额是**按文件扩展名**的准入/存储限制，不是内容检查（不改名不易检测内容；不改写 agent 用其他工具创建/下载的文件）。
- **★判据**：① 想"禁止某类 agent 启动"，不要靠一条会拒 `sys_agent_start` 的工具白名单；要么在启动前的外部配置/编排层拦，要么把它写进真正被执行的启动变换；② 写策略时把工具调用阶段与启动阶段分开验收：用一个合成的启动探针实测"DENY 不拦、异常才拦"；③ `env_passthrough` 按最小集合申报，尤其 ACP/Goose 这类没有隐式厂商环境族的 agent；④ 别把附件白名单当防恶意文件的内容扫描。
- **★反面**：把通用工具白名单（`allow_only_tools`）或成本闸门当成"禁止启动某 agent"的开关；以为策略抛异常会放行（启动阶段反而 fail-closed）；给 ACP agent 没申报 `GEMINI_API_KEY` 却怪握手失败；拿扩展名白名单当内容安全。
- **判重**：`sys_agent_start` / `synthetic` / `transform` / `Do not rely on a tool-call DENY to gate which agents may launch` 全库 0；与既有"策略阶段顺序/守卫单调/审批"条互补，本条补**启动探针阶段 DENY/ASK 被忽略、仅 transform 生效、评估失败才 fail-closed** 这一反直觉语义。**提升层**：工具（策略阶段语义）／工作流（启动闸门验收）。触发词：sys_agent_start、start probe、enforce_sandbox、transform only、DENY ignored、fail-closed on evaluation error、env_passthrough。

## r1618B-3 · workspace direct-access 快路径：逐级路由回退、5 分钟熔断、按 server 记住 SSH 授权与受限 Git 子进程（来源：GitHub `omnigent-ai/omnigent` `docs/workspace-fast-track.md`，SHA `2a375fa17592011c8e0369a6b2d37849deb8b51d`，2026-12-26 r1618-B 经 GitHub MCP 实拉；逐串命中 `workspace_direct_access` / `ssh_file_access_servers` / `GetCapabilities` 全库 0）

- **路线优先级与回退**：读取 workspace 文件时按成本/延迟选可用路线：本机 host socket → SSH → server workspace API → REST。某个 route 失败后进入 5 分钟 skip（不每次请求都重试坏路线）；`GetCapabilities` 对每条 route 也是 5 分钟缓存一次，并发调用共享同一次 in-flight 探测，且单个调用取消不会取消共享探测。判据：别在请求路径上反复探测已失败路线，也别把共享探测绑在第一个调用者的取消信号上。
- **direct 读与 token**：direct 读时 server 只签发 token，文件字节不经过 server（降低 server 负载/带宽）；server API 走流式 protobuf，不对每个 chunk 重新编码。token 使用 HS256、绑定 host/session/workspace、5 分钟有效；host 重启后旧 token 立即作废，客户端需重新取 token。host socket 目录权限 0700。
- **★SSH 授权生命周期**：SSH 调用 `BatchMode=yes`，禁止密码与 host-key 交互提示，避免卡住自动化。用户授权按 server 持久化在 `ssh_file_access_servers`：对该 server 的一次 Allow 覆盖它之后列出的 hosts/aliases（无需每次弹窗）；选 “Not now” 则到 app 重启前不再询问该 server。授权记录只在 token-checked `ListDirectory` 成功之后写入——没验证 token 的目录列表不能当作授权依据。host 拒绝 token 时 main 返回 401，让页面刷新 token 后重试；被允许的 alias 若连接失败，5 分钟内不再尝试。confined session 不允许 SSH/direct，强制走 REST。
- **★Git runner 的隔离与资源上限**：自动 Git 操作关闭 hooks、fsmonitor、filters、external diff 和外部 transports，防止仓库内容触发任意命令；每台 host 最多 4 个并发 Git 进程、每个 repo 最多 2 个；每个进程有 deadline 与输出上限，结束时杀掉并回收整个进程组（避免孤儿进程占资源）。Git runner 不写仓库，不进入 submodule 内部查询。
- **放弃搜索的收尾**：用户主动放弃内容搜索时，后台搜索不会立刻停止；host 最多再跑到 20 秒后终止。上层不能假设取消即释放，需考虑这段尾延迟并避免重复启动同一搜索。
- **判重与提升层**：相关串全库 0；与既有工具审批/一次性放行条互补：本条是“文件读取路线与授权缓存”的实现级规则。**提升层**：工具（direct access 路由）／工作流（授权与降级）／可复用 Skill（直连路线检查单）。触发词：workspace_direct_access、GetCapabilities、ssh_file_access_servers、BatchMode yes、5 minute skip、HS256 token、socket 0700、confined session REST、Git runner、20 seconds search。
