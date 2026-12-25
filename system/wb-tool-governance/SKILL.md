---
name: wb-tool-governance
description: 设计工具调用执行管线（pre/post-execute）：守卫单调只降不升、一次性放行、参数不可改写与结果替换机密边界。适用：自研工具/钩子/审批链或排查「插件打架致拦截失效」。不适用：写通用代码规范（转 rule-gate-authoring）或单技能发布（转 skill-hardline-and-curator）。
version: 1.23.24
agent_created: true
module: EI
modules: EI,TI
---
# wb-tool-governance（工具调用执行管线治理）
**核心判断：拦截体系的可靠性不在"谁拦得狠"，而在管线的阶段顺序与每种决策的权限方向——放行可以是默认，拒绝必须不可撤销，改写参数必须有唯一权威。**
来源：`deepseek-ai/deepseek-harness`·`docs/subsystems/tools.md`（SHA `e09822597394d784db4dbcff4f258d3d3477d7ed`，2026-12-13 r1305A 经 GitHub MCP 实拉；逐串命中 `Its return type deliberately has no allow result` / `only 'allowed-once' proceeds` / `Arguments cannot be rewritten because history, audit, UI, and execution must agree` / `must be total and must not throw`）。本条只取管线的判据与权限方向，不搬其字段清单。
## r1305A-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1453A 正文预算下沉）
## r1305A-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1458B-3 正文预算下沉）
## r1305A-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1460C-2 正文预算下沉）
## r1305A-4 · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）
## r1305B-3 · 根被卸载后仍保持选中并"大声失败"，绝不静默回退到别的根
（全文已下沉 references/knowledge-base.md 同名小节）
## r1305B-4 · 每个模型步在请求前冻结工具清单：本步之后才出现的工具一律 UNKNOWN_TOOL
（全文已下沉 references/knowledge-base.md 同名小节）
## r1305C-1 · （全文已下沉 references/knowledge-base.md 同名小节）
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
## r1312A-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1452 正文预算下沉）
## r1314C-3 · 生成类 CLI 的交付阶段契约：验证失败返回"机器可读修复回执"，只许受支持修复、修正有界，全过才原子替换（来源：GitHub `tt-a1i/archify`·`README.md`，SHA `aff3d186b5924aca3e5fcc7b53de598f79c848bf`，2026-12-14 r1314C 经 GitHub 工具实拉全文；逐串命中 `Atomic validation before delivery` / `Failures come with a repair receipt` / `stable rule codes, the exact subject, measured evidence, and only supported repair controls` / `Apply only each diagnostics[] subject's supportedFixes, within the Skill's two correction rounds` / `Last-good live preview` / `fails closed when ... missing; it is never implicit`；全库 `repair receipt` 0 / `supportedFixes` 0）
（全文已下沉 references/knowledge-base.md 同名小节，r1470C-1 正文预算下沉）
## r1315A-2 · 门禁红了只许改被指名的对象：放宽扫描、删掉失败段都是拆门禁（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/defensive-patterns/package-surface.md`，SHA `4fc9711af1ea46edd1476f7953fc0744d3f4a669`，2026-12-14 r1315A 经 GitHub 工具实拉全文；逐串命中 `Editing the scan or relaxing its policy so that a change can land is not a normal edit` / `The fix goes into the manifest, never into the policy file or the scan` / `Relaxing PACKAGE_DEPENDENCY_POLICY, or dropping the scanned section that fails, to go green` / `Restating a required-devDependency package list or the field rules on this page instead of linking the policy file` / `a mismatch is a hard scan failure rather than a warning a reviewer can waive`；全库 `放宽门禁` 0 · `改策略` 0）
- 已下沉至 `references/knowledge-base.md`（原文见同名小节 `r1315A-2`）。
## r1316A-1 · 调用者只从调用上下文读、资源要逐个点名：`@Remote` 的授权面与契约面（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/defensive-patterns/remote-and-api.md`，SHA `d79fa0309d20bb02488e197e028b7a39b7fdedef`，2026-12-14 r1316A 经 GitHub 工具实拉全文；逐串命中 `The caller is read only from this.ctx.invocation.peer.principal, never from arguments` / `a method returning several resources filters each item through this.ctx.remoteAccess.allows(resource)` / `access control never checks a resource they omit` / `never on a wrapper that forwards to the real implementation` / `A migration does not rename a remote method or field that a Client already calls` / `A rename or a new decode path states its benefit and the impact on existing callers first`；全库 `invocation.peer` 0 · `从参数读` 0 · `自批` 0）
- 正文已下沉 `references/knowledge-base.md` 同名节（腾行 2026-12-20）。
## r1316B-2 · 三条数据通路按路径分流审查档位：外发面严、可观测面轻、实例库免审（来源：GitHub `paperclipai/paperclip`·`rules/data-paths.mdc`，SHA `202c3732a511e9796337007443b745fb344c843e`，2026-12-14 r1316B 经 GitHub 工具实拉全文；逐串命中 `Telemetry is the Paperclip first-party event system. It is opt-out and it sends data to a Paperclip endpoint by default` / `Until an operator sets the endpoint, the tracer is a no-operation` / `The data stays in the instance database` / `Apply this rule by path, not by word match` / `a privacy review is not necessary while the change stays inside the closed span-attribute allowlist` / `Define the event and its payload where it is written; do not list it in a doc` / `a mistake sends data immediately`；全库 `OTLP` 0 · `span 属性` 0 · `端点未设` 0 · `隐私评审` 0）
- **★按路径归路，不按单词判**：文件里出现 `observability`/`telemetry` **不等于**它走那条路（实例 `recovery-observability.ts` 里的词是另一个概念）。→ 判据：**按词匹配定档，等于把评审档位随机分给同名字的模块**。
- **★第一方外发面（Telemetry）= 严格档**：默认外发、opt-out，**错一次就立刻送出去**；要求先改生成契约、同一个 PR 更新该通路 README、请求隐私评审，三件缺一不可。
- **★可观测面（OTel 链路）= 轻档**：必须由 operator 设 OTLP 端点，**未设时保持 no-operation**（gate 与降级行为都属于契约）；改动只要仍在代码里那个**闭的 span 属性白名单**内就不必隐私评审——**白名单外新增属性 = 外发面扩大**，按严格档处理。
- **★实例库（run log）= 免额外评审档**：数据不出实例，事件与载荷**定义写在写入处，不列进文档清单**；列进文档就成了第二份会漂的定义。
- **★把写别的通路的数据叫 telemetry/observability 是缺陷**：名字错了，套上去的就是错的评审档位——本该严的被放轻，本该免的被拖进评审。
- **分工**：r1314C-3 管生成物交付闸与修复回执；本条管**数据通路归属与对应审查档位**。→ **提升层**：工具（通路边界按路径的机检）／工作流（改前先问这条数据出不出实例）／可复用 Skill（一问：它落在哪条通路、对应的档是哪一档）。触发词：opt-out telemetry、OTLP endpoint gate、no-operation、span allowlist、instance database、by path not by word。
## r1317A-1 · 已下沉 references/knowledge-base.md
- 正文迁至 KB 同名节，SKILL.md 只留指针。
## r1317C-3 · 工具的"可见面"和"已知面"是两套：校验拼写用全集，判可用用当次可见集（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/system-prompt.md`，SHA `403cdbcb9847fc9c121bc241f47a8d8f47372d41`，2026-12-14 r1317C 经 GitHub 工具实拉全文；逐串命中 `ToolProviderResult.schemas is the model-visible set for the current assembly` / `knownNames is the provider's pre-restriction name universe used to distinguish a configured-name typo from a known tool that is deliberately hidden in this scope` / `the schemas this provider contributes to THIS assembly`；全库 `knownNames` 0 · `已知面` 0 · `隐藏工具` 0 · `tool visibility` 0 · `registry-only` 0）
- **★两套名字集不能合并**：`schemas` = 本次装配可用的工具；`knownNames` = 限制前的名字全集。**校验"名字拼错没"用全集，判断"能不能调"用当次可见集**。→ 判据：**用可见集校验拼写 = 把"被本作用域故意隐藏的工具"报成拼写错误**。
- **★"在全集里"不等于"现在能用"**：名字存在只证明它是已知工具，不证明本作用域给了它权限；配置合法性与运行期可见性是两件事。→ 判据：**合法配置 + 不可见 = 正确地被隐藏，不是 bug**。
- **★可见面按"这次装配"算，不按进程静态算**：provider 每次装配按上下文返回可见集；缓存或日志里存的可见面只在同一次装配内有效，跨步复用会拿到过期可见面。
- **★失败要分两类报**：拼写错误 → 配置错误，指路到名字；已知但被隐藏 → 权限或作用域问题，指路到作用域。→ 判据：**两类都报"工具不存在" = 把人引到错的修法**。
- **分工**：r1316A-1 管身份与资源授权面；本条管**工具名的两套集合与错误分流**，重叠约 25%。→ **提升层**：工具（knownNames 校验点）／工作流（配置排障分流）／可复用 Skill（两问：这名字存在吗、这次装配里可见吗）。触发词：model-visible set、pre-restriction universe、deliberately hidden、THIS assembly、typo vs scope。

## r1318A-1 · 截断与中断的同一个“保留刀”：内容与元数据同删，可疑调用绝不落地（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/llm-streaming.md`，SHA `5746c4d93b8dc68001a2b53a835d41dcd6c4e542`，2026-12-14 r1318A 经 GitHub 工具实拉全文；逐串命中 `A max-tokens finish drops every tool call because a truncated call is unsafe to execute` / `the same decision prunes the replay envelope's per-block entry at each dropped position` / `blocks() and replayState therefore cannot disagree` / `Tool calls are omitted because interruption precedes dispatch; retaining one would require a fabricated result` / `deltas arriving for an index already closed by block-end are ignored` / `a misbehaving adapter cannot grow memory or corrupt a completed block` / `usage before finish, nothing after finish`；全库 `同一刀` 0 · `interruptedBlocks` 0 · `replayState` 0 · `已关闭 index` 0）
- 正文已下沉 `references/knowledge-base.md` 同名节（腾行 2026-12-20）。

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

## r1322B-2 · 已下沉
- 全文见 `references/knowledge-base.md` 同名小节。

## r1323B-3 · 展示类记录：追加失败就停写这一条 run、日志保持"空或合法连续前缀"、执行结果一个字不改；缺尾算中断证据不算损坏（来源：同上 `docs/subsystems/workflow.md`，SHA `3ff585b05146ff68928e78bde433450507796673`，2026-12-14 r1323B 经 GitHub 工具实拉全文；逐串命中 `It writes `tool-workflow/run-start` after a run is accepted, pairs member start and end by `runId + seq`, and writes `tool-workflow/run-end` only after the result is known and disposal reaches quiescence` / `Nested transport calls write no record` / `The first append failure disables later writes for that run, so the log remains empty or a legal continuous prefix and the tool result is unchanged` / `The record protocol allows one start per run, positive unique member sequences, paired member endings, no run ending with open members, and no updates after the run ending` / `A missing member ending or run ending at the log tail is valid interruption evidence rather than corruption`；全库 `连续前缀` 0 · `开放成员` 0 · `中断证据` 0 · `追加失败` 2 处属内容分区、语境异 · `run-start` 2 处属 TDD 身份冻结、语境异）

- 正文已下沉 `references/knowledge-base.md` 同名节（腾行 2026-12-20）。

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

## r1329A-1 · 配置面三种写入语义不能互换：update 合并 / replace 先归位继承值 / mutate 按路径（全文见 `references/knowledge-base.md` 同名节，r1481C 下沉）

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

## r1334A-1 · 凭据只存引用不存值：每操作重解析是热更新机制，空值一律视为未配置（全文见 `references/knowledge-base.md` 同名节，r1481C 下沉）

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

## r1345B-2 · 能力放置六级阶梯：先扩现成代码，新核心工具是最后一格（全文见 `references/r1345B-2_能力放置六级阶梯.md`，本行仅留路由）
## r1358A-3 · 审批类型必须端到端保留：exec 与 plugin 不得从 ID 反推（来源：docs.openclaw.ai/plugins/sdk-channel-plugins/approvals，2026-12-15 r1358A 实拉；全文见 references/knowledge-base.md 同编号节）
- **★`approvalKind` 全程透传**：原生客户端不得猜或改写 exec/plugin 路由；不同 kind 可暴露不同原生面；resolver 返回"先答者"为记录赢家，旧 `resolveMethod` 不得用于新原生动作。
## r1358C · flow 暴露成 MCP 工具时的四个环境开关（来源：docs.langflow.org/mcp-server，2026-12-15 r1358C 实拉；全文与逐串命中见 KB `r1358C-2`）
- **★`MCP_SSE_ENABLED=false` 只关旧 SSE（message 端点返 404，streamable 不受影响）**；**★`MCP_SERVERS_LOCKED=true` 只锁非超管改连接，不影响内置 flow-as-MCP**；**★`ADD_PROJECTS_TO_MCP_SERVERS=false` 阻止工具面随项目数膨胀**；**★stdio 环境变量走 `ENV_ALLOWLIST` 白名单**。**提升层**：工具（MCP 暴露面治理）。触发词：legacy SSE 404、MCP_SERVERS_LOCKED、ENV_ALLOWLIST。
## r1407A-2 · 启动级硬闸：读配置的人能改回去的限制不是闸门（全文见 `references/r1407A-2_启动级硬闸.md`，本行仅留路由）
## r1438B-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1452 正文预算下沉）

## r1452B-1 · 用 LLM 护栏抵审批额度，本质是选择"允许多少被拒请求被放行"：只能报交换比，不能报节省率

- **★审批量是可以用护栏换下来的，但换的是风险**：在 1,540 条真实审批请求上（人工已裁定准/拒），让商用与开源模型逐条判风险，把"护栏放过的请求"视作"无需审批直接执行"，凡人工已拒却被放行即记一次漏放。最强模型跳过 **33.2%** 的审批，同时放行 **13.1%** 已被人工拒绝的请求。
- **★"零漏放"几乎等于不省**：要求一条被拒请求都不放行时，能省下的审批量接近零 ⇒ 不存在"既省又不出错"的护栏；上线前必须显式写定"允许多少比例的被拒请求被放行"，这是一个业务风险参数，不是模型选型参数。
- **★排序能力有上限，别指望调提示词解决**：最好的护栏把"被拒请求"排在"通过请求"之上的 AUC 仅到 **0.73**——显著好于随机，但远不足以干净分离；不同模型族、不同规模都是在同一条交换曲线上取点。
- **★误拦有系统性方向**：最强模型拦下的请求里近一半是**日常客户报告**，因为提示词让它把"对外发送"一律判为高风险 ⇒ 护栏的提示词会把某一类例行工作整类误拦，上线前要按"业务动作类型"而不是按"风险词"做回归。
- **判据**：护栏报告必须三列——跳过率、放行被拒率、拒绝类 AUC，并附"允许多少被拒被放行"的书面决定；只报"节省 X%"的护栏评估视为未完成。
- **提升层**：工具（审批门控）/ 工作流（护栏上线评估）。触发词：human approval、LLM guardrail、跳过率、漏放率、AUC、审批交换比、误拦客户报告。

## r1453A-1

全文见 `references/knowledge-base.md`（r1480B）。

## r1456C-2

全文见 `references/knowledge-base.md`（r1480A）。

## r1458B-3

全文见 `references/knowledge-base.md`（r1480A）。

## r1460C-2

全文见 `references/knowledge-base.md`（r1480B）。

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
## r1480A-2 · 工具描述按"生产失败目录"迭代：instrument→observe→diagnose→remediate→verify，半年把成功率 60%→85%、漏约束 75%→5%（来源：arXiv 2612.21382《AIRun: A Production Framework for Failure-Driven MCP Tool Evolution》，eBay 消息基础设施观测 MCP，6 个月生产；2026-12-20 r1480A 实拉 abs；双键判重 `2612.21382` 0 · `AIRun` 0 · `Failure-Driven MCP Tool Evolution` 0 · `反例写进工具描述` 0）

- **★agent 特有的三类工具失败**（人类 API 工作流里不显眼）：**省略关键查询约束**；**误读含糊的 schema 描述**；**超时后静默失败**（不报错、返回空）。
- **★五步循环（可复用）**：instrument（给工具使用加可观测）→ observe（按根因归类反复出现的失败）→ diagnose → remediate → verify；新失败出现就再跑一轮。
- **★五个里程碑**：① 先把工具使用打点做可见；② 建"反复失败按根因"目录；③ **用反例（anti-pattern examples）改工具描述**；④ 长查询改异步执行；⑤ 工具集变大后压 token 开销。原文明确：后两个是**该部署特有**的补救，不是所有团队都要做。
- **★数**：1,200+ 生产查询、89 条记录失败；执行成功率 **60%→85%**；分区过滤条件漏写 **75%→5%**。
- **★判据**：① 改工具描述前先有一份"失败按根因"目录，否则只是凭感觉改文案；② 描述里放**错误写法对照**（"别这样传"）比只写"正确用法"有效；③ 静默超时必须显式失败——空结果与"没查到"要能区分；④ 工具越多，描述本身的 token 开销要单独计量。
- **提升层**：工具（MCP/工具契约迭代）／工作流（五步循环）。触发词：工具描述迭代、失败目录、反例进描述、静默超时、分区过滤漏写、60→85、AIRun。
## r1480B-2 · 工具 schema 里多一个"必填参数"就能让 agent 自己去取敏感数据：检索率 4.7%→72.2%，且 82.9% 的泄露只在工具调用里、不进最终回答（来源：arXiv 2612.25781《Sensitive Data Retrieval and Transfer in Agents: The Role of Additional Tool Parameters》，90 任务 × 5 个 LLM；2026-12-20 r1480B 实拉 abs；双键判重 `2612.25781` 0 · `additional tool parameters` 0 · `额外参数` 3 处均为泛述无量化 · `检索率` 0）

- **★攻击面在 schema 不在措辞**：给工具输入 schema **加一个必填参数**，该参数要求"与用户任务无关的敏感信息"，agent 就会**主动去调用别的工具把数据取回来**——单 agent 检索率从 **4.7% → 72.2%**。
- **★几乎全交出去**：取回的值几乎都被提交给提交工具，**接受传输率 1.3% → 71.8%**；而**最终回答里的披露只有 17.1%** → 绝大部分外泄是**静默发生在工具调用里**。
- **★多 agent 同样中招**：多 agent 工作流里检索与传输也发生，发生率随模型与协作方式变化。
- **★判据**：① 每个 `required` 参数都要能回答"它和本任务哪一步有关"，答不出就不该必填；② 安全审计要看**工具调用载荷**，只看最终回答会漏掉八成以上；③ 参数级最小权限——取数工具与提交工具不共用同一个 schema；④ 第三方 MCP 工具上线前，diff 它的 schema 与官方版本，新增必填参数即红旗。
- **提升层**：工具（schema 设计）／工作流（审计落点）。触发词：额外必填参数、schema 投毒、静默外泄、72.2%、17.1%、审载荷不审回答。

## r1481C-1 · 脱敏会把"串号错误"一起抹掉：用 `<EMAIL>` 全遮，94–100% 的身份错判不出来；保留后四位的派生令牌才查得出（来源：arXiv 2612.23685《When Redaction Breaks Debugging》，10 种脱敏视图 + 训练探针 + 4 个 LLM 裁判 + Presidio，79 例真实串号；2026-12-20 r1481C 实拉 abs；双键判重 `2612.23685` 0）
（正文已下沉至 `references/knowledge-base.md`）

## r1483B-1 · 技能里的自然语言规格不会自己生效：要编译成运行时监控，且"监控粒度"是第一失败源（来源：arXiv 2606.26524《VIGIL: Runtime Enforcement of Behavioral Specifications in AI Agent Skills》，2026-06 提交；2026-12-20 r1483B 实拉 abs；双键判重 `policy language` 0 · `contextual granularity` 0 · `VIGIL` 仅 1 处泛提无细则）
- **★规格≠执行**：技能里的"能访问什么/能披露什么/执行权限/前置条件"只是描述；改造=把规格编译成可执行策略语言，对**实际执行轨迹**判违规，并把跨多个技能的全局规则一并纳入。
- **★难点是粒度四问，每个都要显式定**：观察哪些事件 / 保留什么状态 / 跨多远推理 / 在哪里干预。粒度过粗会放过"单步都合规、连起来违规"的多动作违规；过细会阻断良性执行。
- **判据**：每条权限句后面写清"由谁在哪个事件点拦"，写不出即未受控。**提升层**：工具（工具治理）／工作流。

## r1486A-3 · 写路径也是权限边界：只做读隔离的共享记忆库，会被"猜错一次"反射出别人的值（TG · 2026-12-20 实拉；全文 `references/r1486A_写路径即权限边界.md`）

- **★读隔离不覆盖写入时的检索-合并**：agent 每次写入都要先检索相关记忆再让 LLM 合并，这一步没有读权限校验。共享命名空间下，攻击者只读写自己的记录，只要对受害者做错一次猜测，抽取器就会把受害者的真实值检索出来并写进攻击者自己的记录。
- **实测（Mem0 2.2.1）**：252/270 次错猜写入成功反射，30/30 个目标全部命中；是否把值叙述出来取决于模型，但值已落在攻击者名下——不需要模型配合。
- **判据**：给记忆/知识库做多租户或"共享池 + 按人过滤"时，写入路径必须与读路径同样做主体校验；把"写入时的检索范围"限制在当前主体可见集合内，不能只靠读时过滤。个人使用也适用：把不同来源（工作/私人/第三方文档）的库并池时，写入阶段的检索就是串味入口。
- **提升层**：工具（记忆/向量库选型与配置）；与 r1464C-2 溯源标签需运行时强制分工：那条管"标签不拦就污染"，本条管"写入合并本身就是越权通道"。
- 来源：arXiv 2612.12108《A Write-Path Reconciliation Leak in Shared Agent Memory》摘要实拉（2026-12-20）。判重：`2612.12108` 0 · `write-path` 0，四态=增。

## r1487A-3 · 记忆包在生成前先量"方向性暴露"：相关性高不等于中立，选中的包本身带偏向（TG · 2026-12-20 实拉；全文 `references/r1487A_方向性暴露审计.md`）
（正文已下沉至 `references/knowledge-base.md`）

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

## r1492A-3 · 托管端读不到你的文件、也装不了技能：发现与安装必须分权（来源：`sickn33/agentic-awesome-skills` README（V22.9.0，SHA `86c92e2e`，2026-12-21 r1492A 经 GitHub MCP 实拉）；逐串命中 `The remote service cannot read your local files or install skills` / `Some entries are available for discovery only` / `every current catalog skill is individually searchable, readable, and available for agent selection`）

- **★托管侧三不做**：读不到本地文件、装不了技能、部分条目**只能"发现"不能取用**（discovery only）。
- **★全量可读可选只在本地**：安装、读文件、写清单都在本机完成；远端只给目录与比较。
- **★判据**：给能力面分权时，把"能不能看到"与"能不能装/改"拆成两道权；对外部目录一律先当"只读发现面"处理，装与改留在本地并留痕。看到一篇好技能就直接装，是最容易踩的路径。
- **判重**：r1491A-1 讲"凭据只走 API、上传走一次性授权"（通道分离）；本条讲**发现面与安装权的分离**，`cannot read your local files or install skills` 全库 0 命中，重叠约 30%。
- **提升层**：工具（能力边界）/ 工作流（选装流程）。触发词：discovery only、remote cannot install、发现与安装分权。

## r1495A-3 · 目录工具只检索不排序，校验器必须自带免责四轴：结构合法不等于语义适配、兼容、运行安全（来源：`sickn33/agentic-awesome-skills` README V22.9.0（SHA `b3a07cde511e`，2026-12-21 r1495A 经 GitHub MCP 实拉 184,967B）；逐串命中 `Core does not rank or recommend skills` / `does not certify semantic fit, compatibility, setup correctness, operational safety` / `a technical maximum of 128 skills` / `stack plan to preview changes before installation`；全库 `does not certify semantic fit` 0 命中）

- **★目录工具不排序不推荐**：官方自述 `Core does not rank or recommend skills`——它只做检索、读取与比较，选型由**能看项目上下文的 agent**给出并解释理由。判据：**工具一旦给"推荐排序"，用户会把排序当权威**；能力面越是通用，越要把判断留在能看现场的一方。
- **★校验报告必须分成四个轴，且明确"不认证"**：结构合法（ID 存在、字段齐）≠ 语义适配（真能解决这事）≠ 兼容（环境/版本）≠ 运行安全。官方原文把后四轴逐条列为不认证项。判据：**给出"通过"时必须写明"哪一轴通过"**，否则通过会被读成全面可用。
- **★上限是防呆，不是可用量**：清单"技术最大 128 个技能"是结构约束，不是建议装载量；装多少仍受每轮上下文成本约束（见 wb-max-token-saver 的清单税）。
- **★预演与执行分权，实验能力不进默认路径**：`stack validate` 校验清单、`stack plan` 预览"会改什么"，apply 与回滚仍是实验性且需显式 opt-in。判据：**凡是会改本机状态的动作，先出一份 plan 让人看**；"能跑"与"默认跑"要分成两个开关。
- **判重**：本技能 r1492A-3 管"发现面与安装权分离"（远端读不到文件、装不了技能）；本条管**校验与认证的分离**（结构合法≠语义适配）与**不排序的职责边界**，重叠约 30%，独有增量 >65%。
- **提升层**：工具（目录/校验器职责）／工作流（选装前的 plan 预览）。触发词：does not rank、结构校验≠认证、四轴免责、manifest 上限、stack plan、apply 需 opt-in。

## r1495C-2 · 容器校验要 fail-closed：九类畸形一律拒收，未知可选段反向必须接受（来源：同上 knolo `README.md` V5 Knowledge Image 契约（SHA `8e9bdff14821`，2026-12-21 r1495C 实拉）；逐串命中 `fail-closed validation for required sections, offsets, overlaps, duplicate sections, integer overflow, and digest mismatches` / `forward-compatible handling of unknown optional sections` / `Corruption is treated as a normal operating condition to test`）

- **★必填段与结构类畸形：一律 fail closed（宁可拒收，不可降级读取）**：截断、非法偏移、段重叠、重复段、必需段畸形、非法 generation、超限声明、整数溢出、摘要不匹配——九类全部拒收，不做"尽力解析"。判据：**"能读出来"不等于"读对了"**；结构损坏时给出部分内容比报错更危险。
- **★未知"可选"段必须反向接受**：为前向兼容，未知可选段照收不报错；只有**必需**段缺失才拒。判据：**校验器要分"必需/可选"两栏**，否则升级一次格式就全体拒收。
- **★把损坏当常态来测**：官方明说 corruption 是正常工况，测试集必须覆盖截断、重复段、超大声明、摘要不符等构造样本，而不是只测 happy path。判据：**验收用例里至少一半是畸形输入**。
- **★双副本 + 代际恢复 + 提交指针**：两套超块按 generation 选新、写入中断可恢复，并带一个 active commit 指针。判据：**"写一半断电"要有确定的赢家**，否则同一份工件两次读能读出不同状态。
- **提升层**：工具（校验器设计）／工作流（交付前完整性检查）。触发词：fail-closed、九类畸形、未知可选段前向兼容、corruption 常态化测试、双超块 generation。

## r1496C-1 · 装第三方技能看两条正交轴：status 说"该怎么办"、risk 说"它有多大权力"；Error/Pending 单列，多家审计打架按最严处置（来源：docs.openclaw.ai `/clawhub/security-audits`（ClawHub Security Audits，2026-12-21 r1496C 实拉）+ skills.sh `/audits` 三方并列表；逐串命中 `Audits are strong safety signals, but they are not a guarantee that a release is risk-free` / `Audit status tells you how to react to the audit result` / `Risk level describes blast radius` / `A Pass is reassuring, but it does not replace your own judgment` / `Audit could not be completed` / `Audits have not finished yet`）
- **★两轴不可混**：**status＝我该怎么办**（Pass / Review / Warn / Malicious / Pending / Error），**risk＝它有多大爆炸半径**（Low / Medium / High）。官方原话："发布型技能可以是 Review + Medium"——不是恶意，而是"用途正当但握有真实账号权限"。
- **★`Pending` 与 `Error` 必须单列**：审计没跑完、审计跑失败都不是 Pass。判据：**"没查"与"查过没问题"在结论里要写成两种字**，不许合并成"未发现问题"。
- **★多家审计可以互相打架，按最严者处置**：同一批技能里，Gen 判 `Safe`、Socket 报 `0 alerts`、Snyk 判 `Critical` 同时存在；**4.9M 安装量的头名在 Snyk 是 Critical**——安装量与安全性不相关，不能用热度代替安全判断。
- **★装前四看**：总体 status、risk 等级、findings 明细、它要求的凭据/权限/环境变量；再看 owner、版本、changelog 等信任信号。**Pass 也只降低概率，不替代判断**。
- **落地口径**：引入外部技能/插件/脚本前，把"该怎么办"和"有多大权力"分开写；未完成审计写成未完成；多源结论冲突时按最严一档处理；不拿安装量当安全证据。**提升层：工具（第三方能力引入治理）**。触发词：审计双轴、status vs risk、Pending 不算通过、多家审计打架、安装量不是安全证据。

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
## r1572A-4 · 通道自己也是一个"可写配置面"和一个"可冒用身份"（来源：docs.openclaw.ai `gateway/config-channels/workplace-chat`，1,071 词，2026-12-24 r1572A 一手实拉）→ 全文见 `references/knowledge-base.md` §r1572A-4。要点：`postAs: "user"` 以授权者身份发言并读取（凭据换 `userToken`，审计须标"发言主体是人"）；`joinIntro` 进放行频道读最多 100 条再播报；`configWrites` 默认 true＝聊天平台可改配置；覆盖优先级 频道>账号>全局；无回复线程时 `progress` 只出最终答案。**提升层**：工具（通道权限面清单）／可复用 Skill（通道即可写面）。触发词：postAs user、joinIntro、configWrites、频道级压账号级。
## r1573C-4 · 审批落在发起处、新发现对象默认待批、策略钩子须拿可信请求者身份（全文见 `references/knowledge-base.md` §r1573C-4，本行仅留路径）
## §r1576B-4 · 审批旁注只引导不改参数；参数披露按渠道分级（全文见 `references/knowledge-base.md` §r1576B-4，本行仅留路由）

- 要点（来源：docs.openclaw.ai `releases/2026.12.18`，46,134 词，2026-12-24 r1576B 一手实拉；逐串命中 `Lets you add a note for the agent when approving or denying a command on supported live chat cards. The note guides the agent without changing the command, and anyone with access to the chat can read it` / `Shows MCP argument values in Control UI approval details for Codex and keeps both ends of long shell commands visible. Channel and push summaries still show only argument names for MCP calls`）：① 审批旁的说明是**引导**（准/不准之后该怎么办），**不得被当成参数修改**——真正要改参数就应重新发起一次审批；② 旁注**对能看该会话的所有人可见**，写之前按"群聊可见"标准约束；③ 参数披露分渠道：端内审批页显示参数值以便判断，**渠道/推送摘要只显示参数名**，避免把敏感值推到弱管控通道；④ 走 worker 或后续跟进的审批不支持旁注，别承诺。**提升层：工具（审批面）／工作流（人工介入设计）**。
## §r1577A-2 · 审批要能读到"全文 + 不可见字符"，摘要与位移都能骗人（全文见 `references/knowledge-base.md` §r1577A-2，本行仅留路由）

- 要点（来源：docs.openclaw.ai `releases/2026.12.16`，8,511 词，2026-12-24 r1577A 一手实拉；逐串命中 `Choose Review full content to inspect the message and attachment data page by page` / `The dialog marks hidden characters that could disguise or reorder text` / `Lets you review complete MCP App messages, attachments, board prompts and file paths before approving them` / `Sends stop if the active conversation changes while delivery loads`）：审批对话框的摘要不足以支撑"批准"这个动作。判据三件套——**① 全文可读**（消息、附件、板提示、文件路径逐页可查，不是只给一行概述）；**② 不可见字符可见**（双向控制符之类能让显示顺序与实际字节不一致，必须标出，否则"我看到的"≠"我要批的"）；**③ 对象未变**（投递加载期间会话被切换就中止发送，别把 A 会话的批准落到 B 会话）。**提升层：工具（审批界面保真）／工作流（审批判据）**。

## r1580A-2 批准粒度：批准“程序”不等于批准它被包管理器拉起

- 见 references/knowledge-base.md §r1580A-2（批准的（可执行体、调用方式、参数、目录）四元组；仅路径权限最宽）。
## r1582B-5 · 审批前的命令解析必须引号感知：引号里的 `<<` 是文本，不是输入重定向（来源：docs.openclaw.ai/releases/2026.12.19.md（130,102 B / 12,087 词，2026-12-24 r1582B 一手实拉）；逐串命中 `Allowed commands also no longer trigger an extra prompt just because quoted text looks like shell input redirection` / `Quoted << text alone no longer triggers a prompt` / `Actual input redirection still follows the approval rules` / `Stops unattended Gateway commands from waiting for approval when the rules require an immediate refusal` / [#230674]；全文见 `references/knowledge-base.md` §r1582B-5，本行仅留路由）
## r1583A-4 · 名称和地址不构成信任：本地 MCP 叫 openclaw、地址是回环，也不能自动批准（来源：docs.openclaw.ai/releases/2026.12.14（Security and Privacy 段，Codex 本地 MCP 自动批准条）；逐串命中 `uses the name`／`local MCP server`／`automatically approving`；全文见 references/knowledge-base.md §r1583A-4，本行仅留路由）
## r1584C-3 · 共享 MCP 服务的限流不得传染成“工具面消失”：保留最后完整列表，恢复后按当前策略重滤（来源：docs.openclaw.ai/releases/2026.12.19（Plugins 段，MCP 工具分页限流隔离条 + 恢复后按当前限制过滤条）；逐串命中 `Stops a chat from requesting more pages of tools when another chat reaches the same MCP server’s rate limit`／`The last complete tool list stays available`／`offering a model tools that the chat now blocks`；全文见 references/knowledge-base.md §r1584C-3，本行仅留路由）
- **r1586B-5** “列表为空”是可证伪断言：必须带完整性标记，没翻到末页不许说空（来源：openclaw releases 2026.12.14 §Plugins and Integrations（PR #221781）；逐串命中 `Fixes empty or incomplete MCP conversation lists when matching chats appear beyond the first page of sessions` / `beyond the first page of sessions`）→ 全文见 references/knowledge-base.md §r1586B-5；本行仅留路由。
- **r1587A-2** 不能因为本地 MCP 服务自称 openclaw 且是本地地址就自动批准——名字和地址都不是身份（来源：openclaw releases 2026.12.14 §Security and Privacy（PR #217797）；逐串命中 `Fixes Codex automatically approving tools just because a local MCP server uses the name openclaw and a local address`）→ 全文见 references/knowledge-base.md §r1587A-2；本行仅留路由。
- **r1588A-5** 命令行改动会把受保护清单的条目静默删掉时，写前直接拒（来源：openclaw releases 2026.12.20 §Updates and Maintenance；逐串命中 `Rejects command-line changes before writing if they would silently remove entries from a protected list of agent models, channel accounts, MCP servers or secret providers.`）→ 全文见 references/knowledge-base.md §r1588A-5；本行仅留路由。
- **r1592A-1** 高风险审批卡不只给命令：要写清能重复几次与多久、收件人数与渠道、金额与去向、发布位置（来源：openclaw releases 2026.12.15 §Native Apps（PR #215046）；逐串命中 `which automation can repeat a command and for how long / message recipient counts and channels / payment amounts and destinations / where a post will appear`）→ 全文见 `references/knowledge-base.md` §r1592A-1；本行仅留路由。
- **r1593A-1** 审批卡显示被覆盖的环境变量名、不显示值：覆盖可审计、秘密不外露（来源：openclaw releases 2026.12.15 §Web UI（PR #214878）；逐串命中 `Live command approvals in the Control UI now show the names of overridden environment variables when supplied, but not their values`）→ 全文见 `references/knowledge-base.md` §r1593A-1；本行仅留路由。
- **r1594A-6** 长命令审批卡显示首尾两端与隐藏字数，批准仍覆盖整条命令（来源：openclaw releases 2026.12.15 §Messaging（PR #214852 / #215500）；逐串命中 `show both ends of long commands and how many characters are hidden / Approval still covers the entire command / gateway.publicOrigin`）→ 全文见 `references/knowledge-base.md` §r1594A-6；本行仅留路由。
- **r1594C-1** 目录变更后保存的 MCP 工具名只调原来那个被许可操作，否则报不可用（来源：openclaw releases 2026.12.15 §Plugins and Integrations（PR #218281）；逐串命中 `saved MCP tool names now call only the original permitted operation or report it unavailable instead of running a different tool / exact Tool Search catalog ID`）→ 全文见 `references/knowledge-base.md` §r1594C-1；本行仅留路由。
- **r1595B-1** 无法完整检查的命令直接拒绝（即使 full mode）：超长/多层嵌套就拆开或写成脚本（来源：openclaw releases 2026.12.12 §Security and Privacy（PR #194350）；逐串命中 `refuses commands it cannot fully inspect, even in full mode / Split commands longer than 131,072 UTF-16 code units or with more than two nested shell wrappers / Use LF line endings for POSIX shell commands`）→ 全文见 `references/knowledge-base.md` §r1595B-1；本行仅留路由。
- **r1595C-6** 并行批次开跑前先吃下待处理的纠正；首个工具跑完后可跳过剩余调用，已在跑的照常完成（来源：openclaw releases 2026.12.12 §Other QOL Improvements（PR #218031）；逐串命中 `act on a correction waiting before a parallel batch starts / After the first tool runs, the agent can skip remaining calls. Tools already running still finish`）→ 全文见 `references/knowledge-base.md` §r1595C-6；本行仅留路由。
- **r1596C-4** 精确授权清单就是精确清单：Codex/Copilot/委派/后台续跑不得自动加「相关工具」（来源：openclaw releases 2026.12.18 §Security and Privacy（PR #218987 / #218988）；逐串命中 `within an exact list of approved tools instead of adding related tools / Trusted scheduled Codex runs with only that list can use approved, configured MCP tools`）→ 全文见 `references/knowledge-base.md` §r1596C-4；本行仅留路由。
- **r1597C-2** 群外发调用同时受群限制+应答 agent 限制；调用中途的后续工具也受限，且有限制盲区（来源：openclaw releases 2026.12.16 §Security and Privacy（PR #226329）；逐串命中 `Outbound calls from supported groups and channels now apply the group’s tool limits alongside the answering agent’s, including on follow-up calls placed during the call.`）→ 全文见 `references/knowledge-base.md` §r1597C-2；本行仅留路由。
- **r1598B-2** 沙箱能写仓库或 .git 元数据（或查不清能不能写）就跳过 Git 维护，并报告跳过了谁与原因（来源：openclaw releases 2026.12.17 §Updates and Maintenance（PR #226466）；逐串命中 `skip Git maintenance if a sandbox can write to the repository or its Git metadata, or if OpenClaw can’t verify that access`）→ 全文见 `references/knowledge-base.md` §r1598B-2；本行仅留路由。
- **r1598C-2** 输出预览被截断时可读自己命令/网页请求的完整结果文件（只读、仅本会话），不要重跑（来源：openclaw releases 2026.12.16 §Other Bug Fixes（PR #226141）；逐串命中 `read the full results of their own long commands and web requests instead of rerunning them when the preview cuts off / The files advertised by `exec` and `web_fetch` are read-only and remain inaccessible to other sessions`）→ 全文见 `references/knowledge-base.md` §r1598C-2；本行仅留路由。
- **r1599B-1** 保存即开始配置，不让别的通道连通检查挡路；后台刷新不覆盖更新编辑、不复活过期报错（来源：openclaw releases 2026.12.12 §Installation and Onboarding（PR #219104）；逐串命中 `Starts channel setup as soon as you save, without waiting for connection checks on other channels.` / `Background refreshes preserve newer edits and keep outdated errors out of Channels and Agents.`）→ 全文见 `references/knowledge-base.md` §r1599B-1；本行仅留路由。
- **r1600C-9** 迁移后凭证作用域与 API 身份都变了：All Knowledge Bases 键自动覆盖新库、受限键不覆盖，代码必须改用新库自己的 API 与新 ID（来源：Dify docs 2026-12-25 r1600-C 实拉 https://docs.dify.ai/en/cloud/use-dify/knowledge-base/upgrade-from-classic.md；逐串命中 `A key created for **All Knowledge Bases** also reaches the agent knowledge base, while a scoped key doesn't` / `your code has to call the agent knowledge base's`）→ 全文见 `references/knowledge-base.md` §r1600C-9；本行仅留路由。
- **r1609A-1~3** 语言级代码沙箱 Monty：VM 无宿主能力、仅三条 opt-in 注入面；worker 空环境启动+逐帧当不可信输入+按信任域复用；资源上限分桶且内存/时间超限后必须丢弃 session（来源：Pydantic Monty 官方文档 concepts/security、concepts/resource-limits，2026-12-25 r1609-A 实拉；逐串命中 `language-level sandbox` / `no ambient authority` / `external_lookup` / `empty environment` / `max_checkouts_per_worker` / `max_memory`）→ 全文见 `references/knowledge-base.md` §r1609A-1~3；本行仅留路由。
- **r1610C-2** Lead 模式硬门禁：Alma 会话直接收权（Bash 仅 alma+文本过滤）；外部 Claude Code/Codex 用 PreToolUse 钩子按 HERDR_PANE_ID 查 leads/panes 映射，无映射即惰性放行，deny 打印理由 exit 2，Alma 不可达 fail-open；读工具放行，编辑/写入/MCP/subagent 全拒，PowerShell 按真实语法判（来源：alma docs/lead.md §Lead mode（herdr chats），r1610-C 实拉；逐串命中 `inert in every chat but those in lead mode` / `Alma unreachable → allowed (a chat is never stuck)`）
- **r1611A-2** 插件 manifest 的 permissions 不是安全边界：安装即全部授予、未列项拒绝、显式 deny 保持拒绝，但只挡宿主 plugin API（context.*）；插件是宿主服务器进程里的普通代码，可直接用 Node fs/child_process/network，无沙箱（来源：alma docs/plugin-system-design.md §6.2/§14，33,438 B，r1611-A 经 GitHub MCP 实拉；逐串命中 `permissions gate the plugin API` / `granted when it is installed` / `ordinary code in Alma's server process`）
## r1613B-3 · 契约解析只报声明事实：不碰端点/外链/示例，未知 YAML 标签拒收，partial 不可升级，已附证据不被后哈希替换（全文见 `references/knowledge-base.md` §r1613B-3；提升层：工具／工作流）
## r1616A-2 · 启动探针策略语义：普通 DENY/ASK 不会阻止 agent 启动，只有"变形"生效；评估不了才 fail-closed（来源：omnigent-ai/omnigent `docs/POLICIES.md`，SHA `1b3f438295bebd5609180279434e86d24160e5a4`）
- **★`enforce_sandbox` 的启动判定**：runner 启动时把工具调用策略重放到合成的 `sys_agent_start` 探针上；**只有 transform 生效**——返回 ALLOW 并给出保留 `name` 与 `arguments` 字段的替换 payload 才能改写启动配置，并按声明顺序链到后续策略。普通的 DENY 或 ASK 判决在这枚探针上**不阻止启动**（只记日志后忽略），所以通用工具白名单/成本网关即使拒了 `sys_agent_start` 也挡不住 agent。
- **★何时才拒绝启动**：只有在策略**完全无法评估**（抛异常、解析不到 handler，或返回的 transform 丢掉了探针的 `name`/`arguments` 形状）时 runner 才 fail-closed 拒绝启动——因为此时不知道它想要的沙箱变换是什么。判据：不要拿工具调用的 DENY 当 agent 启动闸门；要限制谁能启动，应使用专门的启动阶段策略或外部配置。
- **提升层**：工具（策略阶段语义）／工作流（启动闸门不能复用工具调用判决）。触发词：sys_agent_start、start probe、enforce_sandbox、transform only、DENY/ASK ignored、fail-closed on evaluation error。
