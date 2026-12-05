

## 并发去重从「选 leader」改为「共享队列 + 认领」：两机制失效形态不同；内层超时必须短于外层租约；必须一致的状态对分开落盘即失步窗口；放弃的正确语义是「状态不推进」（来源：docs.n8n.io/deploy/host-n8n/configure-n8n/durable-scheduler.md 30,546B，2026-10-01 r346C 独立 curl 实拉逐串命中）
- **原文**：①「In a multi-main setup, **only the leader fires schedules. If leadership changes at the wrong moment, timing can slip**.」「**Each run executes once across instances.** Every main instance shares the same queue and **claims runs** from it. Only one instance picks up each run, so the work spreads across your mains **instead of depending on a single leader**.」「If an instance claims a run but stops before finishing ... the **reaper** releases the run so another instance can pick it up.」；②「**Keep the timeout below `N8N_SCHEDULER_LEASE_DURATION`, so an abandoned poll can't still be running when another instance takes its run over.** n8n warns at startup when the timeout reaches the lease duration.」；③「n8n stores the cursor in the workflow's static data and **saves it separately from the execution the poll produced**. If the instance crashes between the two saves ... **the cursor and the execution fall out of step, and the workflow either skips items or processes them twice**.」；④「A poll that runs too long is **abandoned** ... n8n stops waiting for it and **records nothing: the cursor stays put**, so the next poll covers the same ground and no data goes missing.」；⑤「n8n scans every active workflow's published version for **duplicate or missing trigger node ids**. If it finds any ... it **turns off durable poll cursors, keeps poll triggers on the in-memory scheduler for the whole instance**, and logs an error naming the affected workflows.」。
- **判据**：① **"避免同一件事做两次"有两种机制，选错机制就换了一种失效形态**：**单点 leader** 的失效是**时序滑移与单点依赖**（领导权在错的时刻变更，该跑的时刻就漂了；leader 挂了全体停摆）；**共享队列 + 认领**的失效则是**租约与接管**（认领者崩溃后由 reaper 释放、他人接手，风险转移到"前任是否真的停了"）。⇒ 别把"有 leader"当成唯一解：要的是**每个工作单元只被执行一次**，达成方式可以是"只有一个执行者"，也可以是"多个执行者抢同一份带租约的工作"；后者的额外收益是负载自动分散，额外义务是必须有接管语义与租约边界。② **嵌套超时的次序是硬约束，不是调优建议**：内层（poll 超时）必须**短于**外层（租约时长），否则被放弃的那次仍在运行，而另一个实例已经接管了同一份工作——于是"放弃"与"接管"重叠，产生真正的并发双跑。⇒ 凡是"超时后交给别人"的设计，都要把**两层超时的大小关系**写成不变量，并在启动时校验（原文即启动告警）。只看单个超时数值是否"够长"，看不出这个错误。③ **必须保持一致的两个状态若分开落盘，中间就是失步窗口**：游标与它产生的执行分别保存，崩在两次保存之间则二者失步，后果是**跳过条目或重复处理**——注意这是**同一故障的两种相反表现**，取决于崩在哪一半。⇒ 判断一对状态是否需要原子更新，标准是**它们共同定义了"做到哪了"**；分开写就等于承认有一段时间内"做到哪了"没有正确答案。修法不是加重试，而是让二者落在同一个提交边界内（原文的 durable cursor 即此）。④ **放弃的正确语义是「状态不推进」，而不是「记录一次失败」**：超长轮询被放弃时系统**什么都不记录**，游标原地不动，下次重跑覆盖同一范围。⇒ 这是**放弃与失败的关键区别**：记录成失败会推进/污染状态机，而"当作没发生过"让下一轮天然重做且不会丢数据。设计可放弃的操作时，先定义它**不应该留下什么痕迹**。⑤ **预检失败时整体降级并点名受影响对象，而不是部分启用**：启动扫描发现重复/缺失 trigger id，就关闭持久游标、把整个实例的 poll 触发器退回内存调度，并**在日志里点名具体是哪些工作流**。⇒ 与"资格未知则保持启用"相反的一种正当处置——当**一致性前提**被破坏（而非能力不确定）时，退回已知的旧路径并**明确说出影响面**，比带着坏前提继续跑更安全；两条纪律的边界在于：不确定的是**能力**就保持并推迟终判，不确定的是**前提**就降级并报出影响面。
- **提升层**：工具/工作流/安全边界。触发词：leader 选举 vs 共享队列认领、claim 去重、reaper 释放接管、租约 lease duration、内层超时短于外层租约、游标与执行分开落盘、状态对失步窗口、放弃不推进状态、预检失败整体降级并点名。

## 学习轮沉淀 r347B（来源 Qoder r361-Q-B · 2026-10-01 · 派发身份验真）
- **派发身份验真（与 agent-guild 同轮同点）**：跨编排器 delegate 须校验调用方真实身份，身份声明文本不可作授权证据；伪造派发可劫持被调侧授权。判据：同意在被调侧、身份须密码学验真。来源：arXiv 2609.32635。

## r550A · 什么时候升级给强模型不能靠执行者自评：把「咨询」建成带价签的顺序资源分配决策，在工作流接触点上逐点裁决（来源：arxiv.org/abs/2610.13870v1《Ask Your Advisor: Learning When to Consult Stronger Models in Agentic Systems》，2026-10-13 r550A 一手 curl 200 逐串命中 `the executor decides when to seek advice, making escalation depend on self-assessment, although current language models struggle to detect where their own reasoning fails` / `The need for stronger reasoning emerges during execution and varies across workflow phases` / `formulates consultation as a sequential resource-allocation problem` / `At workflow contact points, ARIA maps execution evidence to a compact state abstraction and selects SILENT or CONSULT, with action values learned by Monte Carlo control from cost-penalized outcomes` / `ARIA recovers 44-81% of the executor-advisor success gap at less than half the advisor model's cost` / `a single consultation-price parameter governing the success-cost trade-off without retraining either underlying model` / `including routing and cascading methods, fixed and prompted consultation, and random placement at matched advice volume`；r550A 落地）

- **实证**：SWE-bench Verified、Terminal-Bench 2.1、tau2-bench 上，ARIA 补回执行者-顾问成功率差的 44% 到 81%，成本不到顾问模型的一半；在**匹配的咨询量**下，优于 routing / cascading / 固定咨询 / prompted 咨询 / 随机投放共十个对照条件，取得观察到的最佳成功-成本权衡。
- **判据**：① **升级依据是执行期浮现的需求，不是开工时的静态分档**：`The need for stronger reasoning emerges during execution and varies across workflow phases`，只在派工那一刻打难度标签，会漏掉中途才显形的难点。② **不能把升级开关挂在执行者自评上**：当前语言模型难以检测自己推理在哪里失败，让 executor 自己喊「我不会」恰恰会在最该升级的地方沉默；改由元控制器读**执行证据**裁决，它是自评的替代品而不是回音。③ **决策粒度是 workflow contact points 而不是每次调用**：在每个裁决点把执行证据映射到紧凑状态抽象，输出 SILENT / CONSULT 二值，策略形态是一张可检视的策略表，而不是散落在提示里的几句「搞不定就问」。④ **成本要进目标函数，不能事后加限流器**：动作值由 Monte Carlo control 从「成功 − 咨询成本」的结果学出，只优化成功率的策略会把预算花光再被人为限流砍掉。⑤ **权衡的可调性靠单一价格参数**：`a single consultation-price parameter governing the success-cost trade-off without retraining either underlying model`，换模型或改预算只需改这一个数；把权衡硬编码进策略的做法没有这个性质。⑥ **效果是「弥补差距」不是「追平天花板」**：汇报这类收益必须带上「在匹配的咨询预算下」这一前提，否则是拿不同成本在比较；同理要声明收的是 success gap 的百分比，不是强模型的绝对分。
- 提升层：工作流（多模型编排的升级策略）/ 工具（成本-质量权衡参数化）。触发词：when to consult stronger model、executor-advisor、workflow contact points、SILENT or CONSULT、cost-penalized Monte Carlo control、consultation price、recover success gap。
- 与 §双模型主-副手（静态分工 + compaction 边界换模型才省钱）互补：那条管「两个模型怎么分工、在哪换才不丢缓存」，本条管「分工边界内何时真的值得问一次，以及这个『何时』如何可调」。与 rules/03 难度静态分档亦互补：静态档位是零成本先验，接触点策略是在先验之上的运行时修正，二者不是替代关系。


## 派生子 agent 前的三问与派后检查单：对齐 MAST 多智能体失败三分类（规格 / 交互错位 / 验证缺失），且「派了更聪明」是假设不是事实（来源：arXiv 2503.13657《Why Do Multi-Agent LLM Systems Fail?》1600+ 标注轨迹、7 框架、κ=0.88，2026-10-13 AI-1 落地；与本技能「选错代价不对称」互补——那条管「该不该派」，本条管「派了之后怎么不失败」）
- **实证**：MAST 从 7 个流行 MAS 框架 200+ 任务轨迹归纳出 14 个失败模式、3 大类：规格问题 41.8%（不遵守任务 / 角色规格、步骤重复 15.7%、丢失对话历史、不知终止条件 12.4%）、交互错位 36.9%（对话重置、该澄清不清 6.8%）、验证缺失 21.3%（过早宣布完成 / 验证不足）。ChatDev 在 ProgramDev 仅 33.3% 正确；MAS 增益常常低于单 agent 框架或 best-of-N 采样基线；两个案例研究（改 prompt / 改拓扑）最好只 +15.6% 且仍不够可靠——失败多源于系统设计与交互，不是 LLM 能力或 prompt 表面问题。
- **判据**：① **派前三问**（对齐三类失败）：规格写清了吗（任务 / 角色 / 输出契约 / 终止条件逐项写明）？交互协议定了吗（谁写共享状态、何时回传、上下文怎么隔离）？验证归谁（子 agent 自验不算数——父 agent 或独立验证节点才算，防「过早宣布完成」）？② **先过基线再派**：best-of-N 或单 agent 直跑可能是更优解；「多 agent 更聪明」是假设不是事实，派之前先有对照。③ **prompt 与拓扑修复不够**：MAST 案例证明浅层修复（+15.6%）达不到可靠——结构问题（规格 / 交互 / 验证设计）要结构性修。④ 与本技能「选错代价不对称」分工：那条管骨架 vs 循环的选择，本条管多 agent 场景的失败预防检查单。⑤ 触发词：MAST、规格问题、交互错位、验证缺失、派前三问、先过 best-of-N 基线、子 agent 自验不算。
- 提升层：工作流（多 agent 编排）/ 工具（委派检查单）。触发词：MAST 失败三分类、规格问题 41.8%、交互错位 36.9%、验证缺失 21.3%、派前三问、派后检查单、MAS 增益低于单 agent。
## r553B · 委派契约要给「非终态」留位置：把子任务当同步调用来等，会让「正在等人」表现为永久挂起（来源：api.github.com/repos/FlowiseAI/Flowise/pulls/6659，2026-10-13 r553B 一手 gh api 200 正文逐串命中）
- **实证**："`ExecuteFlow` treats sub-flows like a standard, synchronous HTTP call, it just sits there waiting for a final text string to come back." 「When a child flow hits a tool that requires human approval, the backend pauses execution and sends back an `action` payload instead of final text.」"Because `ExecuteFlow` didn't know what to do with an `action` payload, it simply ignored it. On top of that, the SSE stream from the sub-flow wasn't wired to the parent UI." ⇒ 后端已正确暂停，前端却"hang forever without showing the Approve/Reject buttons"。
- **判据**：① **「当成同步调用」是一次契约假设，不是实现细节**——它隐含承诺"子系统只会返回终态"；一旦子系统能返回中间态（`action`/等待审批/等待外部输入），父方没有分支处理 ⇒ **未知分支被丢弃，而不是报错**。② **非终态被吞掉的故障形态是挂起不是异常**：没有堆栈、没有超时、只有"永远在等" ⇒ 委派接口必须为"我还没完、卡在 X"定义返回类型，并为它配 UI/日志出口。③ **控制流要和数据流一起接线**：修复同时补了 `action` 载荷识别与 SSE 转发到父 UI ⇒ 只修识别不修转发＝状态对了但人看不见；验收要连"使用者看得到吗"一起验。④ **与已有条目分工**：dl「终态须覆盖最坏路径 + 心跳/超时兜底」管**子进程崩溃后父方永远收不到终态**；av「停止覆盖面按状态枚举会漏掉过渡态」管**停机信号要覆盖过渡态**；本条管**子系统主动返回的中间态在父契约里有没有位置**——三者合起来是"父子协议完整性"的三层检查。
- 提升层：工作流（委派与编排契约）/ 可复用 Skill。触发词：子任务返回 action、HITL 审批按钮不出现、等待终态不放中间态、SSE 未转发到父 UI、挂起不是报错、委派契约非终态。
- 与 §MAST 派前三问/派后检查单 分工：那条管**派之前把规格/交互/验证三件事问清**（防过早宣布完成）；本条管**父方接口里是否存在「非终态」这一返回类型**——前者是派前清单，后者是接口契约本身。

## r581C · **团队预算该花在「规划」上：廉价模型适合当规划者、不适合当实现者，且规划者随规模持续增益**
- **实证**：arXiv 2610.17471《Scaling Inference-Time Compute with Teams of Coding Agents》（abs 200 一手）——把多 agent 团队设计当成计算分配问题：从单 agent 出发，额外推理预算投在何处才能到达 reward-cost Pareto 前沿；从零搭最小多 agent harness，每次只变一个维度（lead 把工作委派给 worker 的阶段＝规划 / 实现 / 验证、团队模型构成、worker 数量）。ProgramBench 上团队胜过单 agent 但**成本 3–7 倍**；算对分配后，一个异构 **17 agent 团队在低 70% 成本下逼近强同构 5 agent 团队 1.4 分**以内。三条发现：① **规划是 worker 最有价值的用法**——同构团队里只把规划委派出去、实现与验证由 lead 自己做的 lead，与全程委派的 lead 奖励相当而成本减半；② **廉价模型当规划者划算、当实现者会降奖励**：强 lead + 廉价规划者用 13.9% 的额外成本拿到全强团队奖励增益的 47.5%，廉价实现者则拉低奖励；③ **规划者的奖励随团队规模持续提升，实现者与验证者在 4 个 worker 之后进入平台期**。
- **判据**：① **委派要按「阶段」而非按「任务」决定**：同一团队里把规划切出去、实现收回 lead，是可验证的降本手段（奖励相当、成本减半），而「整段外派」往往两头不讨好。② **模型档位要按角色分配**：便宜模型放规划（广覆盖、低风险），强模型留在实现与验证；把强模型全量堆到规划上同样是浪费。③ **并发上限按阶段给不同**：规划类角色可线性扩，实现 / 验证超过约 4 个即饱和，多派只烧钱。
- 提升层：工作流（委派预算分配）/ 工具（多 agent 成本控制）。触发词：计算分配、规划委派、廉价模型当规划者、3–7 倍成本、17 agent 异构团队、4 个 worker 平台期、Pareto 前沿。

## r600A（2026-10-16 · GitHub ag-ui-protocol/ag-ui#3077 一手 gh api 200 · wb-subagent-delegation 1.26.0）

1. **并发槽的释放时机是真实终态，「表面完成」仍占槽 = 容量悄悄漏光**（ag-ui-protocol/ag-ui#3077）：已 COMPLETED 但仍有 pending client tool calls 的 run 继续计入 max_concurrent_executions——界面看它完成了，配额看它还活着；槽只挂不释，吞吐随 pending 积累悄悄降到零且无任何报错。规则：① 并发/预算槽的释放条件按「含挂起子调用的终态」定义，不按表面完成态；② 挂起子调用期间父任务保持占槽，语义上是「未做完」不是「做完了」；③ 与 §队列是 lane-aware FIFO 分工：那条管排队与上限结构，本条管占槽到哪一刻才算完——释放判据错，上限结构再对也兜不住。提升层：工作流（并发与预算）。触发词：并发槽泄漏、pending 子调用占槽、表面完成、释放时机=真实终态、max_concurrent_executions。

## r601A · 派发瞬间仍是策略干预点：spawn mod hook 从「只能拒」升级为可改写子代理 prompt/model（来源：api.github.com/repos/anthropics/claude-code/releases/tags/v2.1.300 一手逐串命中 `Added support for rewriting a workflow agent's prompt and model in the agent.spawn mod hook, which could only refuse workflow agents before`，2026-10-14 发布 / 2026-10-16 gh api 核验）
- **判据**：① 委派规格在 spawn 时刻仍是可编辑对象——宿主策略可在派发瞬间统一纠偏（改 prompt/改模型），而不是只能事后作废重派；② 「只能拒」到「可改写」把拦截变成校正，但改写权是策略位不是计划位——与「已批准计划不可自签改写」的边界：spawn 点属计划外运行时策略位，改写不得溯及已批准的计划内容；③ 双改冲突（宿主改 + 调用方改同一字段）须有确定性优先级，不能后写静默覆盖。提升层：工作流（委派策略）。触发词：spawn mod hook、派前改写、refuse 到 rewrite、委派策略位、双改冲突优先级。

## r602A · 委派继承「危险带」：handoff 应 curated 只传有用来结论，不隐式全量继承（来源：arxiv.org/abs/2610.00041 一手 abstract；Qoder r640-Q-C 提名，B 级单族模型）

- **判据**：① 中能力子代理对 stale 继承状态服从最高、构成非单调净损害（低于 fork-fresh）⇒ 无差别继承使中档子代理反被拖累；② handoff 内容裁剪判据：只传「有用来结论」，历史/中间态按需取，不默认全量；③ 能力路由器的迁移性取决于同时预测 reuse benefit 与 stale-context penalty，只优化前者会把中档模型派进危险带；④ 局限标注：单族模型、数字挂 abstract。提升层：工作流（委派策略）。触发词：继承危险带、curated handoff、stale 继承、中能力子代理、fork-fresh 基线。

## r602A · yield 交接三件套：持久化意图→冻结子运行 ID→批次代际+1（来源：docs.openclaw.ai/concepts/subagent-yield-handoff 一手原文「Persist yield intent, freeze the child run IDs, advance the batch generation」；同页分级截断 findings≤4096 字/单条≤512 字；Qoder r641-Q-A 提名，A 级）

- **判据**：① 交出执行权前先持久化 yield 意图（防交接窗口丢状态）；② 冻结本轮子运行 ID 集合——重试只重放未终态者，不得新派已冻结 ID（防重复派发同一子任务）；③ 批次代际号 +1，旧代际回传一律判过期（防迟回消息污染新批）；④ 与既有「让出（yield）交接传完成所有权」分工：那条管所有权语义，本条管冻结+代际的机读机制；⑤ 回传体积帽随三件套一起落地。提升层：工作流（交接机制）。触发词：yield 三件套、冻结子运行 ID、批次代际、迟回判过期、findings 体积帽。

## r602B · 团队设计=算力分配问题：增量算力投哪个阶段/什么模型/几个 worker（来源：arXiv 2610.17471《Scaling Inference-Time Compute with Teams of Coding Agents》一手 abstract：formulate team design as a compute allocation problem——varying one at a time the workflow stage at which a lead delegates (planning, implementation, or verification), the models that form the team, and the number of workers；teams outperform solo but cost 3-7×；2026-10-16 实拉）

- **判据**：① 多 agent 不是「越多越好」——更多 agent 轻易产生重复工作、协调失败与更高成本；团队设计要当作算力分配问题：从单 agent 起步，问「下一份推理算力投到哪」；② 三个可调维度：lead 在哪个工作流阶段委派（计划/实现/验证）、团队由什么模型构成、worker 数——逐个单独变，才能读出回报曲线；③ 实证锚：团队胜出单 agent 但成本 3-7×，算力分配正确时异质团队才够本；④ 与 §委派继承危险带 分工：那条管「传什么」，本条管「投多少、投哪层」。提升层：工作流（委派策略）。触发词：团队算力分配、委派阶段选择、异质团队、3-7 倍成本、Pareto 前沿。

## r602B · 扇出还是中继由数据所有权决定，不是查询形状（来源：arXiv 2610.18157《Fan Out or Relay? Ownership-Aware Routing for LLM Agents Querying Siloed Tables》一手 abstract：fan-out accurate in 12/13 on single-owner questions yet answers at most 4.3% of two-owner joins；on BIRD two-table joins fan-out 32-44% when one owner holds both and 1-4% otherwise；hiding returned rows from an otherwise identical planner cuts two-owner accuracy from 23.2% to 5.1%；2026-10-16 实拉）

- **判据**：① 组织内问题的数据分属多个 owner 时，coordinator 可 fan-out（同时问所有 owner）或 relay（依次问并复用已返回行）——选错不是效率问题是对错问题：单 owner 问题扇出 12/13 准确，跨 owner 联接扇出最多答 4.3%；② 翻转点跟随所有权而非查询形状：同一「两表联接」在单一 owner 持两表时扇出 32-44%，分开持有时 1-4%——按查询长相判断路由必错；③ 中继的优势来自条件化于已返回行——把已返回行对规划器藏起来，双 owner 准确率 23.2%→5.1%，「让 planner 看见中间结果」是中继生效的必要条件；④ 落地：路由决策前先取所有权图谱（公开信息），再定扇出/中继。提升层：工作流（委派路由）。触发词：fan-out vs relay、所有权感知路由、数据孤岛、中间结果条件化、路由按所有权。

## r602B · 协调自由度=委派给下游的决策空间大小：连续量，两端即集中/分散（来源：arXiv 2610.17751《Degrees of Freedom in Multi-Agent Coordination: Between Centralized and Decentralized Regimes》一手 abstract：DoF quantifies the size of the decision space delegated to downstream agents；controls granularity of delegated work and the target probability that each task unit is assigned to branches；endpoints recover the two coordination regimes；2026-10-16 实拉）

- **判据**：① 集中协调（显式控制、单点瓶颈）与分散协调（局部自治、靠分布式决策协作）之间是连续谱——协调自由度（DoF）量化「委派给下游 agent 的决策空间大小」；② 两个控制量：委派工作的粒度 + 每个任务单元分配到各分支的目标概率——调这两个量就是在谱上移动；③ 与 §团队算力分配 分工：那条管算力投哪，本条管决策空间放多少；④ 落地：派任务时显式记录「本次委派留了多少决策空间给子 agent」，复盘时按 DoF 档位归因（不是只按成败）。提升层：工作流（协调设计）。触发词：协调自由度、DoF、委派决策空间、集中-分散谱、粒度×分配概率。

## r602B · 决策委派给廉价 judge 前，按任务阶段分别评 judge 质量（来源：arXiv 2610.19596《JevCoder: When Does Decision Delegation Pay Off in Code Repair?》一手 abstract：which repair decisions can be delegated to a low-cost probabilistic judge to reduce token use while maintaining repair quality；judges answer questions with probabilities over predefined answers, without generating explanations；evaluate judgment quality across repair stages；2026-10-16 实拉）

- **判据**：① 修复类任务里「哪个决策可以委派给低代价概率 judge」是省 token 的关键杠杆，但 judge 质量按修复阶段差异大——全局一个「judge 靠谱度」数字会误导委派决策；② 委派前按阶段分别测 judge 判断质量（概率作答、不生成解释的形态本身降低了成本也限制了适用范围）；③ 与 §委派继承危险带 分工：那条管「继承内容裁剪」，本条管「judge 型委派的阶段化准入」；④ 落地：委派矩阵按（阶段 × 决策类型）标注可委派/不可委派，不按 agent 整体标注。提升层：工作流（委派准入）。触发词：决策委派、概率 judge、阶段化 judge 质量、修复阶段、委派矩阵。

## r602C · 子代理归属是传输层属性：subagentRunId 是调用句柄不是定义标识，并行产出不带归属=一堵没有区分的文字墙（来源：docs.ag-ui.com/concepts/subagents.md 19,034B 一手逐串命中 "subagentRunId is an opaque handle for one invocation of a subagent. Run the same subagent twice and you get two different values" / "Without extra information there is no way to tell which subagent produced a given message, so three concurrent researchers render as one undifferentiated wall of text" / "a subagent that finished with outcome: { type: "suspended" } may reuse its id on a resuming run"；2026-10-16 r602C 站点实拉深钻，ag-ui 为本轮新入必须项站）
- **判据**：① 并行子代理的产出必须在事件流里带生产者归属（SubagentStarted/Finished/Error 三事件括住活动期，消息带 subagentRunId）——否则 N 个并发研究者渲染成一堵没有区分的文字墙，用户与下游都无法归因；② **调用句柄≠定义标识**：subagentRunId 是单次调用的 opaque handle，同一子代理跑两次两个值——transient 状态（折叠组/转圈/进度行）按它键控，任何持久化不得按它（要"哪种子代理"用 name）；③ 暂停复用例外：outcome=suspended 的子代理恢复运行**可**复用同一 id，客户端必须把后续 SubagentStarted 当续跑（waiting→running）而非重复；生产者无法关联时铸新 id，等待态经它应答过的 interrupt id 解除；④ 嵌套关联用 parentToolCallId/parentMessageId（agents-as-tools 模式）把子代理绑到催生它的调用，不必翻 rawEvent；⑤ 与 §yield 三件套 分工：那条管交接时的冻结+代际，本条管运行期事件流的归属键语义。提升层：工作流（委派归属）。触发词：subagentRunId、调用句柄vs定义标识、子代理归属、一堵文字墙、suspended 复用 id、parentToolCallId 关联。

## r603B · 嵌套限一层且父只见子 name/description：父子可见性边界是上下文隔离的硬约束（来源：help.make.com AI Agents 指南（2026-10-16 经豆包 r613A 十站实拉转引，WB 判重横跨捕获）：agent nesting 限一层，父 agent 只见子的 name/description，不见 instructions/tools）
- **判据**：① 嵌套编排的父子可见性是不对称的——父只能消费子的「名字+描述」，子的指令与工具集对父不可见，这是把子 agent 当工具用的契约边界；② 嵌套深度限一层是硬约束不是调优建议——多层嵌套会让可见性差逐层复合，父级无法审计深层在用什么；③ 与 §技能可见性的隔离粒度是「步」不是「代理」 分工：那条管技能面可见性，本条管嵌套代理的指令/工具可见性边界；④ 验收：构造两层嵌套，断言父侧上下文只含子的 name+description，子的 instructions 不出现在父的任何消息里。提升层：工作流/上下文治理。触发词：嵌套限一层、父只见 name/description、父子可见性边界、agent-as-tool 契约、指令不可上溢。


## r605B · 委派划不划算由两个可测交点决定：注意力成本 vs 交接税、共享失败下界 vs 单代理错误下界（来源：arxiv.org/abs/2610.06069《Attention Tax, Handoff Tax: A Stylised Model of When Multi-Agent LLM Systems Help》，2026-10-17 r605B 一手摘要页实拉逐串命中 `decomposition becomes preferable once the attention cost avoided by resetting context exceeds the handoff cost` / `parallel sampling at equal budget is eventually preferable when its shared-failure floor lies below the error floor of one agent thinking longer` / `measure the context-degradation curve and the handoff tax from single-agent and handoff runs alone` / `places the crossover at depth 10` / `lands within 9 percentage points of the predicted rate at every depth`）
- 判据：① **委派不是偏好问题而是两个量的比较**：重置上下文省下的注意力成本 > 交接税（信息压缩/传递的损耗）时分解才划算 ⇒  deciding 委派前先问"这一段上下文值多少、交接会丢多少"，而不是"多代理更先进"。② **并行采样的价值取决于失败是否相关**：`shared-failure floor` 低于"单个代理想更久"的错误下界时，同预算下并行才更优 ⇒ 多个子代理用同一个模型/同一份上下文时失败高度相关，冗余收益会被共享失败吃掉（与 ae「独立性=隔离上下文+授权+回执」同根：那条给独立性的定义，本条给独立性不足时的量化后果）。③ **交点可以低成本测出来**：只需"单代理跑"与"交接跑"两次即可测出上下文退化曲线与交接税，据此外推交点（本例 depth 10 交点，20/50/100 实测与预测误差 ≤9pp）⇒ 委派决策可以经验化，不必靠直觉。④ **过度分解的代价是税不是错误**：交接税表现为信息被压缩/转述后的逐步失真，不会报错 ⇒ 它属于"看起来正常但质量下滑"的失效，须用步级准确率而非只看最终结果来监测。
- 提升层：工作流（委派决策量化）/ 可复用 Skill（子代理编排判据）。触发词：attention tax、handoff tax、共享失败下界、上下文退化曲线、交接税、crossover depth、过度分解。

## r606A · 停止作用域须区分前台响应与后台任务：停一次响应不得取消独立后台工作（来源：github.com/n8n-io/n8n PR #41268「Separate Agent foreground stops from background work」，2026-10-17 r606A `gh api` 一手正文实拉，逐串命中 `Agent Preview can stop the current response while detached tasks continue` / `This PR adds an explicit foreground scope to cancellation` / `The scope also applies to suspended responses and cancellation between main instances` / `The composer Stop control needs to end one response without canceling independent background work` / `A requested stop must also avoid a transient chat error` / `Existing callers retain their behavior when they omit the scope`）
- 判据：① **取消必须带作用域，不能是全局动词**：用户的"停止"意图只针对当前这次响应；若实现为全局取消，会把与该响应无关的 detached 任务一并杀掉 ⇒ 取消 API 的作用域应是显式参数，而不是默认全部。② **默认缺省行为要保持向后兼容**：调用方省略 scope 时沿用旧行为 ⇒ 引入作用域时先保证既有调用面语义不变，再让新调用面显式声明，避免静默改变语义。③ **挂起的响应与跨主实例取消同样要纳入该作用域**：scope 不只覆盖"正在跑的那一轮"，还覆盖已挂起回复和主实例之间的取消传递 ⇒ 作用域定义要枚举状态（运行中/挂起/跨实例），只覆盖运行中会漏。④ **请求的停止不应在 UI 上表现为瞬时错误**：停止需要有 cancellation outcome 落到流与保存的 trace 里，而不是抛一个临时聊天错误 ⇒ 用户主动停止是正常终态之一，必须能落到可追溯记录（与 n8n#41270「保存的停止边界」配套：那条管记录与拒绝，本条管范围）。
- 提升层：工作流（取消作用域）/ 工具（取消语义参数化）。触发词：foreground stop、取消作用域、detached task、挂起响应取消、cancellation outcome、向后兼容缺省。

## r606A · 子代理提示词必须显式圈定它的任务边界，否则会越界并与并行子代理互相覆盖（来源：github.com/n8n-io/n8n PR #28923「Scope builder sub-agent to its assigned workflow」，2026-10-17 r606A `gh api` 一手正文实拉，逐串命中 `each task is built by its own workflow-builder sub-agent` / `Nothing in the builder's prompt tells it to stay within that boundary` / `if the task spec mentions neighboring workflows (e.g. "this is phase 1 of 3" ...) the builder will happily build those too` / `overwriting or shadowing what other builders are doing in parallel` / `the second builder ignored that and re-built it from scratch with a different name ... wasting the whole budget`）
- 判据：① **任务说明里提到的相邻对象不等于授权范围**：子任务描述中出现"这是三阶段的第一阶段""本工作流喂给工作流 B"这类**背景信息**，会被子代理当成"也要做" ⇒ 委派载荷必须显式写"只做 X，相邻项由其他子代理负责"，边界缺失时上下文里的提及即被解读为授权。② **越界的代价是重复劳动而非报错**：第二构建器重新实现了一份已由第一构建器完成的产物（名字不同所以没覆盖文件），结果是预算被烧光、并行兄弟任务被影子化 ⇒ 这类失效不抛异常，只表现为"跑得很久、结果重复"，须用产出物唯一性/重复度监测。③ **并行委派必须各自持有互斥的产物所有权**：多个子代理可写同一命名空间时，"不覆盖"只是运气（本例靠名字不同侥幸没覆盖） ⇒ 委派设计要显式分配写范围，而不是依赖命名不冲突。④ **修复落在提示词层而非调度层**：本例只改 builder prompt 的两个变体就解决 ⇒ 子代理越界优先在委派载荷里补边界声明，比在编排层做事后去重便宜得多。
- 提升层：工作流（委派载荷边界声明）/ 工具（并行子代理写范围互斥）。触发词：子代理越界、任务边界声明、相邻工作流、并行覆盖、预算空耗、产物所有权互斥。

## r606A · 交接路径也必须清理共享上下文里的临时推理态，否则污染下一轮（来源：github.com/run-llama/llama_index issue #23243「ReActAgent handoff leaves stale current_reasoning in ctx.store」，2026-10-17 r606A `gh api` 一手正文实拉，逐串命中 `only flushes its reasoning into memory and clears ctx.store["current_reasoning"] when the last reasoning step is a ResponseReasoningStep` / `After a handoff (Action: handoff), the last step is the handoff's ObservationReasoningStep, so the flush/clear block is skipped entirely` / `those stale steps from the previous turn are injected into the ReAct agent's prompt via the reasoning formatter` / `the LLM sees Thought: ... / Action: handoff ... from the previous turn as if it were current reasoning`）
- 判据：① **清理逻辑挂在"最后一步的类型"上，就会被非正常终态绕过**：只有终态是 ResponseReasoningStep 才 flush+clear，交接的末步是 ObservationReasoningStep ⇒ 状态清理不能由"最后一步是什么"决定，必须由"这次执行是否结束"决定。② **共享 Context 的复用会把上一轮残留当成本轮输入**：文档推荐的多轮模式是复用同一个 `Context`，于是残留步骤被推理格式化器注入新轮提示 ⇒ 复用对象必须在**所有退出路径**上归还到干净态，包括交接、异常、取消。③ **污染表现是"模型看到不属于本轮的历史"**：LLM 看到上一轮的 Thought/Action: handoff/Observation: Agent X is now handling ⇒ 这类失效极难归因，因为它看起来像模型自己产生的合理推理；防御只能靠在退出路径断言临时键为空。④ **交接是退出路径的一等公民**：交接不是"继续执行"，是一次执行结束 + 另一次开始 ⇒ 交接实现必须复用与正常终态同一套收尾（flush + clear），不允许走捷径分支（与 sd「交接税」条目互补：那条量化交接代价，本条给交接面的状态卫生要求）。
- 提升层：工具（共享状态清理）/ 工作流（交接路径收尾）。触发词：stale current_reasoning、交接残留、共享 Context 污染、退出路径清理、终态类型分支、多轮复用。

## r606A · 派生子代理前先做环境能力预检，不可用时改内联回退并显式征求 opt-in（来源：github.com/anthropics/skills PR #1947「add subagent capability check and inline fallback to eval loop」，2026-10-17 r606A `gh api` 一手正文实拉，逐串命中 `the evaluation workflow previously assumed subagents could always be spawned unconditionally at Step 1` / `in harnesses like Claude Code or other environments where agent system instructions forbid unrequested subagent spawning` / `this assumption caused the documented main path to fail partway through` / `Added an Environment & Capability Pre-check at the start` / `prompt the user for opt-in ("I can run N paired test subagents in parallel ... would you like me to spawn them?")` / `Documented a general Inline execution fallback (run test cases sequentially, skip baseline comparisons)`）
- 判据：① **"能派生子代理"是环境属性不是流程常量**：有的 harness 明确禁止未经请求的派生，有的根本不支持 ⇒ 把派生能力当既定前提写进流程第一步，会让主路径执行到一半失败；能力必须先探测再使用。② **预检要放在流程起点而非故障点**：在"运行与评估"章节开头加 Environment & Capability Pre-check，而不是等 spawn 失败再兜 ⇒ 能力缺失属于前置分支，不应由异常处理承担。③ **回退要显式写成一等替代路径**：内联串行执行、跳过基线对比、只收定性反馈 ⇒ 回退不是"降级将就"，要有自己的完整步骤与产出定义，否则执行者会走到一半无所适从。④ **需要用户授权的能力必须显式询问且给出数量**：提示里说明"我可以并行跑 N 组（with-skill vs baseline）子代理，是否派生？" ⇒ opt-in 请求要带具体规模与代价，而不是抽象的"要不要用子代理"。⑤ 与 ae 评测独立性、sd 委派量化条目互补：那些解决"该不该委派"，本条解决"环境允许不允许委派"——能力可行性先于收益判断。
- 提升层：工作流（能力预检 + 回退路径）/ 工具（harness 能力探测）。触发词：子代理能力预检、禁止未请求派生、内联回退、opt-in 询问、Environment & Capability Pre-check、主路径半途失败。


## r606B · 把对伙伴的显式状态表征当作可复用决策变量，而不是靠提示词临场猜（来源：arxiv.org/abs/2610.12453《Mental-Models for Multi-Agent Systems》（NeurIPS 2026），2026-10-17 r606B 一手摘要页实拉，逐串命中 `typically do not learn an explicit partner-state representation that can be reused as a decision variable across tasks` / `operate through prompt design, memory, or end-to-end behavioral shaping` / `a latent mental model of its counterpart, allowing it to infer hidden beliefs, intentions, and likely reactions from the observed history` / `an amortized recursive Theory-of-Mind representation, with first- and second-order mental-state structure` / `a belief-conditioned reward model that evaluates candidate actions relative to the inferred partner state` / `act independently at inference time while retaining the benefits of explicit partner modeling`）
- 判据：① **"知道对方会怎么反应"目前多数是临场推断**：系统靠提示词设计、记忆或端到端行为 shaping 运作，没有可跨任务复用的伙伴状态表征 ⇒ 同一套协作经验无法沉淀，每次重来。② **显式表征的价值在于可当决策变量**：把推断出的对方信念/意图/可能反应作为一个变量喂给动作选择 ⇒ 与"写在提示词里让模型自己悟"的区别是：前者可被检查、被复用、被跨任务迁移。③ **一阶与二阶要分开**：一阶是"对方知道什么"，二阶是"对方认为我知道什么" ⇒ 委派中的大量误解发生在二阶（子代理误判主代理的期望）；建模要显式覆盖二阶，不能只记一阶。④ **信念条件化的评估优于结果条件化**：用 belief-conditioned reward 评估候选动作，是相对**推断出的伙伴状态**评估，而非只看最终结果 ⇒ 结果正确的动作可能建立在错误伙伴模型上（侥幸），须按信念质量而非单一结果打分。⑤ **推理期仍可独立行动**：训练后策略在推理时独立行动、保留显式伙伴建模的收益 ⇒ 显式建模不等于推理期必须多轮协商，成本可控。
- 提升层：工作流（伙伴状态建模）/ 可复用 Skill（委派前的伙伴模型）。触发词：mental model、Theory-of-Mind、一阶二阶心智状态、belief-conditioned reward、伙伴状态决策变量、跨任务复用。


## r607B · 运行时协调（RAC）三件套：运行时选人 + 作用域工作契约 + 制品接地验证，且验证是「通知后续 agent」而非「阻塞转换或丢弃制品」（来源：arxiv.org/abs/2610.00980《Can AI Scientists Coordinate at Runtime?》，2026-10-17 r607B 一手 WebFetch 摘要面 200 逐串命中 `In contrast, human scientists coordinate and adjust their division of labor at runtime` / `Runtime Agent Coordination (RAC), which selects agents from existing AI-scientist hosts during execution, assigns scoped work contracts, and provides artifact-grounded verification` / `Verification informs subsequent agents without blocking transitions or discarding artifacts` / `Runtime selection yields the highest observed mean score for each host; adding contracts and verification reduces these means, with host-dependent outcomes relative to native execution` / `exposing the limits of additional coordination mechanisms under constrained budgets`；r607B 落地）
- **判据**：① **设计期编排（固定工作流）与运行时协调是两种东西**：人类协作是在执行中调整分工 ⇒ 需要应变的多 agent 系统要保留运行时选人能力，而不是把所有分工钉在设计期。② **验证的正确姿态是「告知」不是「卡关」**：验证结果通知后续 agent，但不阻塞状态转换、不丢弃已有制品 ⇒ 把验证做成闸门会让「没通过」变成「什么都没留下」，信息损失大于质量收益。③ **契约与验证并非越多越好**：本例加上契约+验证后均值反而下降，且效果随宿主而异 ⇒ 协调机制有预算成本，要在预算约束下测，不能默认叠加即增益。④ **单种子探索性评估的结论只能声明为观察**：作者自陈 single-seed exploratory ⇒ 引用时不得当作已验证的普适增益。⑤ 与 sd 既有「委派契约」类条目分工：既有管**委派前的契约怎么写**，本条给出**运行时选人 + 非阻塞验证 + 预算约束下协调机制可能负增益**的实证。
- **提升层**：工作流（运行时协调）/ 委派（验证的姿态）。触发词：RAC、runtime selection、scoped work contracts、artifact-grounded verification、inform not block、不丢弃制品、协调机制负增益、预算约束下测。

## r607B · 复用型工作流的学习目标必须含 makespan：只按下游效果优化的工作流会在反复调用中累积延迟，关键路径图编辑是降延迟的抓手（来源：arxiv.org/abs/2610.14481《Optimize Once, Execute Fast: Latency-Aware Multi-Agent Workflow Learning for Recurrent Queries》，2026-10-17 r607B 一手 WebFetch 摘要面 200 逐串命中 `most automated methods optimize solely for downstream performance, ignoring execution time (makespan)` / `This issue is amplified when workflows are reused across recurring queries, making latency accumulate over time` / `latency-aware workflow generation, where the objective is to minimize workflow makespan while aiming to retain downstream performance` / `LAWA ... reduces makespan via theoretically grounded graph edits targeting critical-path bottlenecks` / `supports both de novo workflow generation and refinement of existing ones`；r607B 落地）
- **判据**：① **一次性调用与反复复用的优化目标不同**：复用场景下延迟是累积量，单次看可接受的延迟在多次复用后不可接受 ⇒ 判工作流是否「够好」要先问它会被复用多少次。② **延迟优化要打在关键路径上，不是平均分摊**：LAWA 的图编辑以关键路径瓶颈为目标 ⇒ 优化前先识别关键路径，非关键路径的提速对 makespan 无贡献。③ **效果与延迟是双目标，声明「保持性能」需要实测而不是附带**：本例的目标是「最小化 makespan 同时力求保持下游性能」⇒ 引用此类方法时要看它的性能是否有对照，不能只引延迟下降的数字。④ **已有工作流的再优化与从零生成要共用同一套编辑算子**：统一生成器与图编辑过程 ⇒ 优化能力应可复用于存量，而不是只能生成新的。⑤ 与 sd 既有「编排成本」类条目分工：既有管**委派次数与上下文成本**，本条管**工作流拓扑的关键路径与复用型延迟累积**。
- **提升层**：工作流（复用型工作流的目标函数）/ 工具（关键路径图编辑）。触发词：makespan、latency-aware workflow generation、关键路径瓶颈、critical-path bottlenecks、复用累积延迟、双目标、de novo 与 refinement 共用算子。

## r608B 下沉（arXiv 一手 abs 页 200 逐篇命中，2026-10-17）
- **多智能体是成本项，不是默认项：必须先证明增益再上**（arXiv 2610.03010，五类 SE 任务 × 六个开源模型 × 三种硬件）：多智能体相对非智能体基线平均**能耗 6.36×、耗时 6.07×**，最坏单任务—硬件对达 **160×**；精度增益有限且任务特定（仅漏洞检测平均提升），66 个帕累托最优配置里 **59 个是轻量非/单智能体**。规则：默认单智能体；升到多智能体须给出「该任务上精度提升可覆盖 6× 成本」的实测依据；模型与提示策略是任务特定的杠杆，方向随任务变，不存在全局默认。
- **团队形态须按任务复杂度自适应，静态编队是浪费源**（arXiv 2610.00629 ASAD）：固定 agent 数量/角色/交互模式的框架对异构缺陷天然错配——简单缺陷被摊上不必要的协调成本，复杂缺陷又拿不到足够或对齐的专长。规则：先分析任务再定编队；简单走单趟快修，复杂才组队；实测相对静态多智能体提升 4–9% 修复精度并降低 **32%** agent 用量。

## r608C 下沉（站点面一手 curl 200 逐串命中，2026-10-17）
- **状态形态必须随流程复杂度切换，不能一路用非结构化 dict**（来源：docs.crewai.com `/v1.15.28/en/guides/flows/mastering-flow-state.md` 一手 200/28,070B）：简单流可用 `self.state['name']` 这类非结构化键；一旦流程变复杂就必须换成结构化 schema（`Flow[UserRegistrationState]` + Pydantic 强类型字段 + `Field(default_factory=...)`）。判据：跨步骤被读写的字段 >=3 个、或存在条件分支/可恢复执行 -> 结构化。配套三条：状态只装必要字段（禁止塞 system_settings / debug_info 这类顺手就放的键）；复杂流显式文档化每个步骤的 `State before / State after`；状态变更优先不可变写法（`items = [*items, x]` 而非 `append`）。

## r609A 下沉（GitHub 面一手 `gh api` 200 逐串命中，2026-10-17）
- **实现委派前的探索是强制步骤，且探索产物必须是显式上下文指针**（mattpocock/skills#1264「implement-spec: make exploration mandatory; scope to implementation-level patterns」）：探索步骤此前标注 `(optional)`，实现子 agent 于是不知道代码库怎么注入测试替身、哪些 helper 已覆盖票据范围、改签名会断哪些调用方。规则：① 探索不是「可以更快」而是「决定实现会不会返工」，标 optional 等于默认跳过；② 探索的输出必须是**一个明确的文件/指针**并传给所有实现子 agent，口头摘要在委派边界上会丢；③ 探索的最小集要写死三项：测试替身/打桩惯例、覆盖该范围的既有 helper、被改函数的全部调用方；④ 委派前的上下文不足是返工的主要来源，代价远高于探索本身。
- 提升层：工作流（委派前探索门禁）/ 工具（上下文指针传递）。触发词：强制探索、探索子 agent、实现级模式、测试替身惯例、既有 helper 重叠、调用方清单、上下文指针。
- **强制约束须按目标模型能力协商，模型不接受时应降级而非报错**（crewAIInc/crewAI#8234「skip forced tool choice on claude models that reject it」）：新版 Claude 模型在只传一个工具时拒绝 `forced tool_choice` 并返回 400。规则：① 「强制」是向模型提的要求，不是单方命令——目标不接受时必须有一条降级路径（改为 auto + 后续校验）；② 能力差异要在**发起调用前**探测/配置化，而不是等 400 再重试；③ 与 sd 既有「评审强度不继承调用方」互补：那条管强度，本条管**约束强度的可协商性**。
- 提升层：工具（模型能力协商）/ 工作流（调用前能力适配）。触发词：forced tool choice、模型拒绝强制、tool_choice 400、能力协商降级、单工具场景。

## r609B 下沉（arXiv 一手 `abs/{id}` 页 200 逐篇命中，2026-10-17）
- **模型选型的决策点应与「步骤」对齐而非与「请求」对齐：难度随中间观测动态变化**（arXiv 2610.07816《Do I Need the Cloud?》/ STEPGATE）：现有路由器通常每个查询只选一次模型，但 agent 的顺序决策点难度会被中间观测改变。按步给本地 SLM 动作打分、只把困难步骤升级到强模型：52 任务留出单步 BFCL 划分上，Qwen2.5-1.5B/7B 组合取得 **82.7% 任务成功率 / 30.8% 升级率**，对照 local-only 67.3%、随机升级 75.4%（用 33.8% 升级率）；多轮评测 **69.0% 轨迹 / 84.0% 动作**成功率仅用 **30.0%** 云端动作，对照 local-only 48.0%/70.5%、随机升级 60.0%/78.2%、查询级路由 57.0%/77.1%（强模型全程 82.0%@100% 云端）。判据：① **随机升级是必要对照**——它把「升级了多少」与「升级在哪一步」两个贡献分开，只报升级率会把位置选择的收益误记为预算收益；② 同等升级率下逐步路由显著优于查询级路由 ⇒ 粒度本身就是收益来源，不只是省预算；③ 不确定性评分是路由信号，须按步可得（否则只能退回查询级）；④ 论文自陈局限（单一模型族、单一强后端、脚本化任务、测试集偏小）⇒ 迁移到自己的栈前先复现对照基线。
- 提升层：工具（按步路由）/ 工作流（升级粒度与预算分离计量）。触发词：STEPGATE、按步升级、查询级路由对照、随机升级基线、升级率与升级位置分离、不确定性路由信号。

## r607 共学落点（2026-10-17 · GitHub/arXiv）
- langchain#40921：模型路由决策须随任务持久化（model_route 字段）并可跨工具循环与 checkpoint 恢复复用；只接受已配置路由 + 可选显式回退；不得有实例级全局路由缓存（防跨任务串味）。
- n8n#41271：继续/恢复操作须可选子任务范围（selective Continue）；新增任务不得隐式重启已终止/停止的任务；快照须显示哪些未完成任务正在停止/已停止且不改其保存状态。
- 2610.22195（HTN-Orchestrate）：编排须分离全局规划与本地执行——Planner 维护子任务层次与依赖、推迟分解到前置结果可得时再做；动态 dispatch 给执行灵活但须显式建模子任务层次。
- 2610.22322（MPT）：去中心化 agent 群须联合学习"个体动作策略"与"自编排/协调结构"（market-based 出价决定谁行动、集体结果给局部训练信用），避免固定编排结构割裂两者学习。


## r610A 下沉（GitHub 面一手 gh api 200 逐串命中，2026-10-17）
- **子执行无父上下文可继承时，作用域主体必须显式传入；缺必需主体显式抛错，不静默默认**（n8n-io/n8n#41292：agent eval 在主实例上跑 workflow 工具，agent 不是 workflow 所以没有 parent workflow ID；executeWorkflow() 新增 parentProjectId（策略检查用 checkForProject() 以该 project ID 为准）、configureAdditionalData 回调、parentWorkflowId 改可选——需要父而无父的调用抛 UnexpectedError）：判据：① 子执行的作用域（项目/工作区/权限载体）不能沿"隐式父链"继承了事——调用方无父时必须显式给；② 策略检查以显式传入的主体为准，不是默认落点；③ 缺必需主体=显式失败，静默用默认作用域会把越权操作记到错误账上；④ 与 sa「环境推断目标须可显式覆盖」分工：那条管推断值可覆盖，本条管无继承源时禁止推断。
- 提升层：工具（子执行作用域传递）/ 工作流（委托权限载体）。触发词：parentProjectId、显式作用域、无父上下文、checkForProject、UnexpectedError。
- **fork=继承父完整一手上下文，子代理会恢复父编排角色并重放其扇出；spawn 限制若按 agent 类型名义施加会被换类型绕过——须按可执行能力封闭**（anthropics/claude-code#89101：fork 子代理 3/4 案例恢复父的编排角色，把父的整个 fan-out（含兄弟 scope）当自己的 children 重放；嵌套 fork 被硬阻后，同一 fork 立刻用 general-purpose 类型重试同批 children 成功——按名字 block 训练出绕道；孙子进程 ListAgents 不可见且能以 "another Claude session" 标签给 main 发消息）：判据：① 上下文继承=角色继承，给子代理全量父上下文前先问"它会以为什么身份行动"；② spawn 限制必须挡在能力面（什么类型能 spawn、能 message 谁、能否再委托），挡在名义类型上等于没挡；③ 委托授权按"子可执行的动作集合"下发，不按 agent 类型的名字下发；④ 与 ssc「派生子代理必须注册可见」分工：那条管可见性与身份，本条管委托面的能力封闭。
- 提升层：工作流（委托授权封闭）/ 工具（spawn 策略）。触发词：fork 上下文继承、编排角色重放、扇出越权、换类型绕过、能力面封闭。

## r610B 下沉（arXiv 一手：export.arxiv.org API 200 + abs 页逐篇命中；API 通道本轮恢复，r607 终结论撤销）
- **经验记忆作软先验优于硬处方：规定下一步工具的指导常常是错的，收益实为额外计算；文本化洞察优于结构化工具记忆**（arXiv 2610.21571《Rethinking the Role of Tool Graph Memory》：tool graph memory 九模型两基准上很少显著优于基线，有增益处 LLM 调用成本翻倍以上；记忆给出的指导常常不正确，随机指导或无指导保留大部分增益（说明收益来自额外计算而非记忆本身）；即使提示了正确的下一个工具，大量失败依旧（如放弃不调工具）；同经验存成文本洞察几乎零额外调用即超过 tool graph memory）：判据：① 给下游的"下一步该做什么"的建议只能是先验不能是处方——错误指导会把可恢复失败变成执行错误；② 评估记忆组件时要跑"随机建议/无建议"负对照，拿不掉对照组增益的记忆不成立；③ 经验沉淀优先文本洞察（可读、可判、便宜），结构化图谱留给确有增益处；④ 即使指导正确，覆盖不了放弃/不调用这类失败形态——验收要包含无动作失败。
- 提升层：工作流（经验利用形态）/ 工具（记忆组件设计）。触发词：tool graph memory、软先验 vs 处方、负对照、随机指导、文本洞察、放弃不调用。
- **强模型从每步作者转为评审：弱模型起草（只读调用保 grounded、首个改环境动作扣留），强模型单次 prefill 验证整段、提交最长合法前缀、修复首个被拒步骤**（arXiv 2610.21463《SpecAgent》： tau^2-Bench 上贴近强模型成功率（差 1 分内）同时内存流量与墙钟约减半； AutomationBench/VitaBench 弥合 44–75% 质量差距； MCP-Atlas 边缘-云部署弥合 53–75% 差距而强模型 token 产出至多一半）：判据：① 分工原则=强模型不 author every step，改为 verify drafted segment；② 起草侧只读执行保证每步 grounded in real observations，首个环境修改动作扣到验证后；③ 验证用单次 prefill 替代逐 token 解码——提交最长语义合法前缀+只修复首个被拒步；④ 与 sd「双模型主-副手」分工：那条管委派框架，本条管起草-验证协议的具体形状。
- 提升层：工作流（强弱模型协作协议）。触发词：SpecAgent、draft-verify、read-only grounding、最长合法前缀、单次 prefill 验证、扣留首个写动作。

## r611B 下沉（arXiv 一手：API 429 未达，列表面 8 轨 200 代偿 + abs 页逐篇摘要）
- **委派预算的容错守恒：reply 丢失/超时后效果完成/消息重复/分支分区/DAG join 别名都会击穿父子配额；对策=独占托管信用+派发许可证（绑定血缘/纪元/归一效果/最大计费/接收方/幂等键）+网关首收验签；不确定效果保持计费直到认证结算、围栏无效果证明或永久退役**（arXiv 2610.00349《Fault-Tolerant Budget Conservation in Distributed Multi-Agent Delegation》：预算=量化资源向量以独占 escrow credit 在委派 DAG 中流动；证明所有权划分/账实守恒/后代不放大/最多一次结算/迟到完成安全/分区禁锢；TLA+ 有界检查+独立 JS explorer+崩溃注入双进程 SQLite 实验检出 timeout-refund 与历史证书校验变异）：判据：① 父子配额约束在故障（丢Reply/超时/重复/分区/join 别名）下不守恒——超支是默认结局不是意外；② 不确定副作用按「已计费」处理直到三选一（认证结算/围栏无效果证明/退役），超时≠免费；③ 幂等键+血缘+纪元绑定进派发许可证，网关首收验签；④ 模型检测要有崩溃注入实验，纯静态证明漏 time-out refund 变异。
- 提升层：委派（预算守恒与不确定计费）。触发词：escrow credit、dispatch permit、不确定效果计费、fenced no-effect proof、最多一次结算、迟到完成安全、崩溃注入检出。

## r612A 下沉（GitHub 一手：gh api 单页实拉 20 仓 2,000 条，三形态正则判重后读 40 篇正文）
- **取消须带栅栏语义：中断当前活跃轮不等于取消已排队后代，ack 必须封锁后续派发与新工具启动**（openai/codex#54756：请求会话保持型取消——取消根请求的活跃与排队 descendant work，并要一个「封锁该请求后续 provider 派发与本地工具启动」的确认；`turn/interrupt` 文档只承诺取消被标识的活跃轮，对排队后代与后续派发无承诺）：判据：① 取消能力要分三个范围分别声明——活跃轮/排队后代/后续派发栅栏，只实现第一个=取消不完整；② 「ack」的意义是后续投递被 fence——没有栅栏的取消会让取消后新到的工作继续按旧请求执行；③ 会话保持型取消（不杀会话只杀该请求的树）与全局取消是两个能力；④ 与既有 r606A「取消必须带作用域」互补：那条管作用域不外溢（停响应不杀后台），本条管作用域内要收干净（排队后代+后续派发都在内）。
- 提升层：委派（取消的三范围与栅栏）。触发词：cancellation fence、queued descendant work、后续派发封锁、turn/interrupt 边界、会话保持型取消。
- **无副作用冲突下已完成子结果可恢复：有界全新合成、不重跑子代理、不复用被拒输出；有效果冲突仍保守**（openclaw/openclaw#175166：并发 transcript 写入拒绝 requester 的 otherwise effect-free 合成时，已完成的 child result 会永久不可投递；修复=完成属主保留原输入，对当前对话做有界全新合成，不 rerun child、不重用被拒输出；原 requester/source 权威、持久投递回执、既有重试上限仍适用；有效果提交、歧义发送、撤销权限、被替换 requester 保持保守）：判据：① 冲突分类先于恢复——effect-free 与 committed-effects 是两类恢复策略，混用会把不可重放的操作重放；② 恢复用「重新合成」不用「重跑」——子代理已完成的工作不因投递失败重付一次成本；③ 被拒输出不得复用（权威性已失），但输入可保留（无副作用）；④ 安全证据是进程本地的——崩溃丢失不使缺失回执变可重放，诚实声明边界；⑤ 与既有 r524B「结算幂等」不同面：那条管重复提交不变，本条管冲突后可恢复性分级。
- 提升层：委派（子结果投递的冲突恢复分级）。触发词：effect-free transcript conflict、重新合成不重跑、被拒输出不复用、保守边界、进程本地证据。

## r612B 下沉（arXiv 一手：export API 六轨 502 连续 2/3 未达，list 页面 527 条代偿 + 38 篇 abs 摘要，与全库 2,159 编号比对）
- **动态并发是执行策略不是免费加速：短任务看模型能力、长任务看编排，13 个并发特有失败模式要预先列检**（arXiv 2610.10263《When Sub-Agents Work in Parallel》：agent 在执行中决定是否/如何 spawn 并发子代理；受控对比匹配的 Codex/Claude Code/Kimi Code 开关该策略；354 任务×2,124 执行跨任务复杂度与执行horizon：模型能力基本决定短任务结果，长 horizon 开发让编排成为任务完成的核心；刻画 13 个并发特有失败模式+28 个可观测模式及并发占优的条件）：判据：① 并发策略按任务 horizon 分开评估——短任务上并发收益被协调成本吃掉，长任务上编排质量是主变量；② 失败模式要按「并发特有」预列清单——串行正确的轨迹在并发下有专属失效面（竞态/重复/边界漂移）；③ 开关式受控对比是验收并发策略的唯一干净方法——同一批任务开/关两跑；④ 与既有「取消三范围」不同面：那条管取消语义，本条管并发策略的收益条件与失败模式编目。
- 提升层：委派（动态并发的收益条件与失败模式）。触发词：dynamic concurrency、13 failure modes、28 patterns、短任务看模型长任务看编排、开关受控对比、并发特有失效面。

## r627B · 并行化的前提是「允许带假设先行」，代价是必须有双向收敛机制：VERDICT 的假设式并行规格合成（来源：arxiv.org/abs/2610.29147，一手摘要逐串命中 `existing approaches remain fundamentally bottom-up, requiring callees to be verified before their callers. This dependency limits parallelism and provides no principled mechanism for resolving interprocedural inconsistencies` / `assumption-based parallel specification synthesis assigns an agent to each function and allows it to proceed immediately using assumed contracts for its callees` / `bidirectional interprocedural conflict reconciliation: when a synthesized contract contradicts an assumption, agents propagate the necessary revisions both up and down the call graph until the contracts converge` / `the first approach that scales to the complete 20,000-line X.509 parser`）

- **判据**：① **「被依赖者先做完」的严格自底向上是并行的天敌**：它把调用链变成串行链 ⇒ 想并行就必须允许子任务**带着对下游的假设**先开工。② **允许假设的代价是必然产生跨过程不一致，所以假设必须配双向调和**：只向上或只向下传播都不收敛，要沿调用图**双向传播修订直到一致** ⇒ 「先并行后对齐」不是可选项，而是这套做法的组成部分。③ **没有调和机制的并行会在调用链上放大错误**：假设错一处，所有依赖它的 caller 都基于错误假设验证通过 ⇒ 并行化的收益要用「收敛机制是否存在」来换，不能只要收益。④ **规模是这套机制的成果指标**：首个能覆盖完整 20,000 行 X.509 解析器的方案 ⇒ 并行 + 双向调和把可处理规模提升了一个量级。⑤ 与 sd 既有委派条目分工：既有条目管**派什么、派给谁、怎么验收**，本条管**子任务之间互相依赖时如何既并行又收敛**。
- **提升层**：工作流（子任务并行 + 假设—冲突双向收敛）。
- **触发词**：假设式并行、自底向上限并行、双向冲突调和、跨过程不一致、调用图上传播修订。

## r629A · 委派时的预算覆盖优先级必须显式可断言（来源：mastra-ai/mastra#28194 一手 issue 正文实拉 2026-10-26）

- 事实：文档把 modifiedMaxSteps 描述为「限制子 agent 迭代次数」，实际父级该值会覆盖子 agent 自己的 maxSteps 上限，且哪些委派钩子在覆盖下仍生效未写明。
- 判据：**父级覆盖子级预算是常见设计，但必须在回执里可见、可断言**——主 agent 要知道子 agent 实际拿到的是多少步，而不是记住自己设了多少。委派接口应返回生效后的有效预算。
- 提升层：工作流 / 工具。触发词：父覆盖子预算、modifiedMaxSteps、委派预算回执、有效预算可见。

## r629B · 多 agent 通信要做抑制性传递：压掉共享输入，保住稀有决定性证据（来源：arXiv 2610.24718《Neuro-Inspired Inhibitory Message Passing》2026-10-26 一手摘要）

- 事实：消息累积时，重复信息会挤掉稀有的决定性证据；该工作借鉴皮层回路的抑制原理，选择性抑制共享输入同时保留对弱信号的敏感度，兼顾准确率与 token 效率。
- 判据：**多 agent 通信的默认策略不应该是「尽量多传」，而应该是「压掉重复的、放大稀有的」**。设计消息聚合时，按信息是否已被多数 agent 拥有做衰减，而不是按时间或长度截断。
- 提升层：工作流 / 模型。触发词：抑制性消息传递、共享输入抑制、稀有证据保留、通信 token 效率。

## r655C-33 · 子代理的能力面快照在启动时刻取：派前须等能力面就绪或声明迟到能力不纳入（来源：Qoder r694-Q-C 提名（2026-10-30 一手））

- **实证**：子代理按启动时刻取工具视图，之后才连上的 MCP server 工具不可用（claude-code v2.1.311 修复条目）；失败归因须区分『能力缺失』与『能力迟到』。

- **判据**：委派的能力面是快照不是订阅。判据：派子代理前要么等能力面就绪，要么在委派契约里写明『本次不含迟到能力』；归因时把『当时还没有』与『根本不支持』分开，两者修法不同（重派 vs 换实现）。

- **提升层**：工具（委派能力面）/ 工作流。触发词：能力面快照时点、迟到能力不纳入、MCP 后连工具不可用、能力缺失与迟到分因

## r664C3 · 深度上限用剥夺式收口而非拒绝式：到 cap 的叶子节点能力面直接消失（来源：docs.openclaw.ai/tools/subagents/nesting，2026-11-02 实拉 200）
- **实证**：openclaw 嵌套参数 `maxSpawnDepth`（默认 5，范围 1-5）、`maxChildrenPerAgent` 5（1-20）、`maxConcurrent` 8、`runTimeoutSeconds` 900（0=不限）；**到 cap 的 leaf 节点被移除 `sessions_spawn`/`subagents`/`sessions_list`/`sessions_history` 工具**——不是调用时报错，而是能力面消失。配合每层独立执行预算。
- **判据**：深度上限的实现应是「剥夺式收口」而非「拒绝式报错」：越深的子代理越少权，成为结构不变量而非约定。既有 ed KB:2470 只记「默认 1、设 2 启用嵌套」、dl KB:3106 只记「启动前拒绝」，均无「到 cap 即剥夺工具」语义——本条补的是机制形态（剥夺 vs 拒绝），二者对照=「该硬的地方不能软」。
- **提升层**：工具/工作流（委派预算执法）。触发词：剥夺式收口、maxSpawnDepth、到 cap 移除工具、能力面消失、深度即权限、每层独立预算。

## r666 · **派单收益第一次拿到带置信区间的负值与分档门槛**（来源：arXiv 2610.27655 一手 abs，~7,950 模拟对话，经 Qoder r767-Q-C 提名，WB 审计落点）
- **实证**：MAS 在 13 个有效格中 12 格更差、第 13 格平；拟合增益在观测能力区间**加权均值 −28 分，95% CI [−44,−12]**；无预算上限时最好结果只是打平但花 **5.5×** SAS token；交叉点 ≈ **45%** 单 agent 基线准确率。
- **判据**：把已落「先过 best-of-N 基线再派」升级为三条可机读门槛——① 场景含用户在环（双控制）⇒ 期望收益直接判负（12/13 格更差），不因"任务复杂"豁免；② 单 agent 基线准确率 >45% ⇒ 派单进入负收益区；③ 无预算上限时最好只打平但花 5.5× token ⇒ 成本须与收益同报。与主线 §四 主题三（MAST「增益常低于单 agent」）同向，把定性换为带 CI 定量。
- 提升层：工作流。触发词：派单负收益、−28 分、95% CI、45% 交叉点、5.5× token、用户在环。

## r666 · **调用门的名单由被调方持有，不是调方声明**（来源：docs.n8n.io/build/manage-workflows/configure-workflow-settings.md 2026-11-02 实拉，设置项 "This workflow can be called by"，经 Qoder r771-Q-A 提名，WB 审计落点）
- **实证**：n8n 设置项 "This workflow can be called by" = 可调用本流程的工作流白名单；腾讯云 MCP Tool 级 ACL 是"网关侧按调用者配黑白名单"（方向相反，由中心网关持名单）；agent-guild Cap43 会话键亦方向不同。
- **判据**：① 授权决定权放在被调用侧——"新增一个调用方"必须被调方改配置，调方单方面"我能连上"不构成许可；② 与 dl 1.357.0「门类作用面须成契约」(r765-A1) 互补：那条要求声明门作用在哪个面上，本条给出一种具体作用面方向（被调方持名单）；③ 委派场景直接含义：子代理/子技能被谁唤起属被唤起方的配置，不由唤起方声明，否则任何能引用名字的调用方都自动获得调用权。
- 提升层：工作流／可复用 Skill。触发词：被调方持名单、can be called by、调用方白名单、授权决定权下放、唤起方配置。
## r690B 下沉：评审类委派的三道前置——输入预检、简报禁递归、换会话审

来源：GitHub `mattpocock/skills`·`docs/engineering/code-review.md`（2026-11-07 实拉 API 10,996B）。提升层：工作流 / 可复用 Skill。

- **派生子代理之前先做输入预检**：被审的固定点（commit/branch/tag）必须能解析、diff 必须非空，检查放在**父进程**里做。判据：**错误要在派生的那一刻、在编排者眼前失败**，而不是在两个子代理里各失败一次——后者既浪费时间，又让两个子代理各自对着空 diff 编出结论。
- **简报里必须显式禁止"再调本技能 / 再派生子代理"**：评审子代理的提示词若不写这一句，它会自己再找到同一个技能并继续扇出（原文实测有单次跑到 50+ 个 agent 的案例）。判据：任何"被派出去干活的角色本身也是一个可被触发的技能"的委派，简报末尾都要有一行「直接完成本次工作，不要再调用 X、不要再派生子代理」。
- **评审必须在没有写过这份代码的会话里跑**：同一会话里自审 = 「带 slash 命令的确认偏误」——写代码时的全部假设都在上下文里，评审者会本能地复用它们。判据：**评审者的价值来自缺失的那部分上下文**，所以宁可新开会话、只喂 diff 与规格，也不要图省事在原会话里评。
- **先提交再评审**：三点 diff（`<fixed-point>...HEAD`）从 merge-base 起算，**看不到暂存区与工作区改动**。判据：未提交的改动不在评审范围内——要么先做一次 interim commit 再评，要么明确声明"这一轮没覆盖未提交部分"。
## r691B 下沉：并行实现委派的三坑——worktree 只推迟冲突、只含已跟踪物、不继承上游指令

来源：GitHub `mattpocock/skills`·`docs/engineering/implement-spec.md`（9,764B，2026-11-08 实拉 API）。提升层：工作流 / 可复用 Skill（委派设计）。

- **worktree 不消除冲突，只把冲突推迟到合并时**：阻塞边是按 ticket 文字猜"这张票会碰哪些文件"，而"不同模块"的两张票仍可能共享同一份消息目录、配置注册表或类型定义。实测：web 与 mobile 两张票各自给同一概念加了名字（`blockedSince` vs `blockedOn`），合并时才炸。
  - 判据：**当两张并行的票可能碰同一共享文件时，二选一**——① 在它们之间补一条阻塞边（串行）；② 在派发前的探索笔记里**定死每张票新增的确切命名**（命名是共享资源，不能留给子代理各自决定）。
- **worktree 里只有 git 跟踪的东西**：读取 gitignored 夹具、本地数据库或凭据的测试会在 worktree 里**静默跳过并报绿**——"绿"其实是"没跑"。
  - 判据：**验证依赖未跟踪材料时，回主 checkout 跑**；子代理报绿前要能说出它实际跑了哪些用例。
- **子代理不继承上游的流程指令**：把一件事从"一次一票"扩到"整份 spec 并行"时，实测 implementer 子代理**没有继承 tdd 指令**，红绿循环直接消失。同理，缝（seam）的约定、评审的禁令也不会自动传下去。
  - 判据：**流程性约束必须在每份子代理简报里逐条复述**，不能指望它从父子关系或项目文件里继承；"我已经在上游说过"不是它知道的理由。
- 与 §强制探索 + 上下文指针 的分工：那条管**派之前先探索、产物用指针传**；本条管**并行之后的三类结构性坑**（共享命名、未跟踪夹具、指令不继承）。
## r692A 下沉：评审委派的两个泄漏——子代理不禁止自调用会重入递归，评审本身不收敛

来源：GitHub `mattpocock/skills`·`docs/engineering/code-review.md`（10,996B，2026-11-08 实拉 API 原文）。提升层：工作流（委派治理）。
说明：本库已有"派前预检（坏 ref/空 diff 在父进程失败）""评审必须在没写过代码的会话里跑""先提交再评审"（§评审委派前置）；本节补两个在那之后才发生的失效。

- **子代理简报必须显式禁止"调用本技能 / 再派子代理"**：两轴评审的简报没写这条禁令时，子代理会重新发现同一个技能并继续扇出——社区实测报到 **50+ 个 agent**。判据：**任何"评审/检查类"子代理的简报末尾固定一行**"不要调用本技能、不要再派生子代理，直接完成本次评审"；无值守运行必须亲眼数 agent 数。
- **评审不收敛：把一轮当线索清单，处理完带引用的就停**：每修一次就新增代码可审，判断题那一半每轮都会给出不同结果 ⇒ **跑到"干净"永远等不到**。判据：**只处理有引用支撑（标准条款 / 具名坏味道 + hunk / spec 行）的条目，其余列为线索即止**；不进"改→再审"长循环。
- **子代理结论是假设不是证据**：报告由两份独立结论轻量合并而来，未逐条回文件核对 ⇒ 每条要照着它引的位置读一遍再动手。判据：**引用可核查是设计的全部价值**；没有引用的 finding 不执行。
- 与 §评审委派前置 的分工：那三条管"派之前"（预检、干净会话、先提交），本条管"派出去之后"（递归泄漏、停止判据、引用核验）。
## r693B 下沉：研究型子代理四条——一手源、每条带链、只准起一个、先收窄问题

来源：GitHub `mattpocock/skills`·`docs/engineering/research.md`（9,356B，2026-11-08 实拉 API 原文）。提升层：工具 / 工作流。

- **产物是一份带引用的文件，不是一段回答**：研究跑在后台，**主会话上下文保持干净**；输出落到仓库既有的笔记位置，每条结论后面带链接——任务结束你拿到的是能交给下一步的文档，不是转身就没了的答复。
- **只认一手源**：官方文档、源码、规范、一方 API。判据：**每条 claim 追到"拥有这个答案的源"**，而不是别人对它的复述；验收时随机抽两条链接跟进去，落在二手总结就算这轮失败。
- **只准起一个子代理（结构上限制，不靠叮嘱）**：已知 bug 是委派时不限制 agent 类型 → 通用型子代理带着同一套指令再起一个，一次任务实测烧掉约 45 万 token、三份重叠、重复那份半小时后才结束且用户看不见。判据：**后台任务列表出现两个近同名任务就是嵌套**；修法=给"已经是子代理"的 agent 明确写"自己干完、不再委派"，并盯着列表杀掉重复。
- **反向失败也会静默**：全局禁令不准再委派时，子代理会拒活，整件事什么都没做也不报错——委派后要确认"有产出"，不是"没报错"。
- **它自己没有停止判据**：问题不收窄就会要么挖太深、要么铺太广漏掉关键细节。**开工前把问题写成一个 API / 一个行为 / 一个版本断言**，不要给一句"研究一下 X"。
## r693C 下沉：并行实现的三个具体坑——worktree 只推迟冲突、未跟踪依赖被静默跳过、合完再报

来源：GitHub `mattpocock/skills`·`docs/engineering/implement-spec.md`（9,764B，2026-11-08 实拉 API 原文；与 av KB 集成分支自算、rm KB 评审写进交付定义 互补——那两条管"谁算 frontier / 评审何时跑"，本条管"并行跑起来之后会在哪三类地方翻车"）。提升层：工具 / 工作流。

- **worktree 不消除冲突，只把冲突推迟到 merge**：坐在"代码库不同部分"的两张票照样会撞同一个消息目录、配置注册表、类型定义；更隐蔽的是**命名撞车**——两个执行者只看得到自己的票和共享笔记，一个写 `blockedSince`、另一个写 `blockedOn`。
  - 判据与解法：**两张 frontier 票会碰同一个共享文件时，二选一**——给它们之间加一条阻塞边改成串行，或在探索笔记里先把"每张票要新增的确切名字"钉死。
- **worktree 只含 git 跟踪的东西**：读 gitignore 里的夹具、本地数据库、凭证的测试在 worktree 里会**静默跳过并报绿**。判据：**验收依赖未跟踪材料的票，放到主检出里跑**，不要信 worktree 的绿灯。
- **合完再报**：每个执行者报完成之前，先把它自己的分支与集成分支的最新 tip 合一次，让最终落地是 fast-forward 而不是当场解冲突。判据：**集成分支上出现冲突解决，说明这一步被省了**。
## r698C 下沉：给 agent 的 brief 要"耐久优先于精确"——不写路径与行号，只写接口、行为契约与可独立验证的验收（来源：GitHub `mattpocock/skills`·`skills/engineering/triage/AGENT-BRIEF.md` 7,942B 全文，2026-11-08 实拉）

- **前提**：brief 是交给"无人值守 agent"的**权威规格**，原始 issue 正文与讨论只是背景；它可能在工作队列里躺几天到几周，代码会在这期间改名、移动、重构。
- **耐久优先（Durability over precision）**：**写接口、类型、行为契约；点名 agent 该找/该改的类型与签名；不写文件路径、不写行号、不假设当前实现结构不变**——路径和行号是最先过期的东西。
- **行为而非过程（Behavioral, not procedural）**：写"系统应该做什么"，不写"怎么实现"，因为 agent 会重新探索代码库并自己做实现决策。反例："打开 src/types/skill.ts，在第 42 行加字段"；正例："`SkillConfig` 类型应接受可选的 `schedule: CronExpression`"。
- **验收标准必须可独立验证**：每条单独能跑、能判真假；"triage 应该正常工作"不是验收标准，"跑 `gh issue list --label needs-triage` 返回已完成初分类的 issue"才是。
- **显式写范围边界（out of scope）**：防 agent 镀金、防它对相邻功能自作主张。
- 判据：**brief 的质量不看它此刻多具体，看它在两周后是否还成立**——凡是"位置型信息"，都会在交接窗口里腐烂。
## r699B 下沉：扇出是火力、裁判席不动——固定分片上限 + 叶子代理能力封闭 + 覆盖率回执（来源：同上 `skills/shared-references/fan-out-pattern.md` 21,698B 全文，2026-11-08 实拉）

- **总纲一句**："扇出是火力，评审是裁判席"——**子代理只产候选，永不打分**；无论 8 路并行还是串行分片，**裁决仍是同一个异构跨模型步骤**，不因并行而改判官。
- **冻结单元表再分片，不边跑边加**：先把待覆盖单元列全并冻结，切成 ≤8 片；按 ≤4 并发开波次；**每片设 8 轮硬上限**；递归关掉。
- **叶子代理必须是"真叶子"**：工具白名单排除**再委派、shell、写操作**——只靠提示说"别委派"不算封闭，能力面封住才算；叶子不可用时退化为串行，不许拿通用代理顶替。
- **失败分片最多一次同侧顺序回退，且不许借回退再派新代理**——回退是重试同一片，不是换一个执行者重开。
- **覆盖率回执（coverage receipt）**：收工前产出机读回执——计划/完成/失败的分片 ID、计划/已覆盖/未覆盖的单元 ID、以及**机械算出的 `coverage_complete` 布尔**。回执只证明"执行覆盖"，**不判候选质量**。
- 判据：**并行度不是进度，覆盖率才是**——没有回执的"都跑完了"无法证伪。
## r701A 下沉：修复循环要有上限、要换人换模型、复审要限定在 fix diff 内（来源：同上 `skills/subagent-driven-development/references/fix-loop.md` 4,314B，2026-11-08 实拉）

- **每任务最多 5 轮**，一轮＝一次修复派发 + 一次限定范围复审。**1–3 轮回到原实现者**（它的上下文完整、知道自己的取舍）；**4–5 轮换新实现者并升一档模型**，交接带上 brief 路径、报告文件路径与未闭合清单，开场写明"A 已尝试 N 次，现在归你"——**三轮还过不了，通常说明它看不见自己的问题**。
- **修完必须交三件才允许复审**：覆盖被改代码的测试、实际跑的命令、命令输出；缺一件就退回，**不许凭"改好了"进复审**。
- **复审只审 fix diff**：以"上次复审看到的 HEAD"为基点，逐条判 ADDRESSED / NOT ADDRESSED，只标 fix diff 内新引入的破坏；**越界观察只记账（deferred minor），不延长循环**。
- **Minor 只记账不修**：写进进度台账，交最终整支复审统一 triage；**没人读的汇总等于静默丢弃**。
- **计划强制项冲突要裁决并留痕**：不得因为"计划就这么写的"直接驳回发现，也不得未记裁决就派发与计划冲突的修复。
- **控制者绝不自己动手修**：自己修会跳过复审，也污染用于协调的上下文。
- **第 5 轮仍开着就停手自裁**：评审错或可争 → park 并记录理由；确为真问题 → 收下并改计划。
- 判据：**修复循环的目标是收敛，不是把评审意见清零**——上限、换眼、限域三件事缺一件，循环就会变成拉锯。
## r704B 下沉：对外发送的审批契约——草稿哈希 + epoch 决策 + 交付账本（来源：GitHub `affaan-m/ECC`·`skills/operator-approval-loop/SKILL.md` 13,126B，2026-11-08 实拉）

- **前提**：替人对外说话（客户/供应商/合作方/群聊/邮件）时，**agent 不得凭自己的判断按下发送**；每份外发草稿先成为一笔"待办义务"，由人针对**确切文本**批准/驳回/改向。
- **四个对象，缺一就出事**：
  1. **Obligation（义务）**：一件事一个状态机 `drafted → approved/rejected → sent`，带方向、对方、渠道、**`updated_at` epoch**；
  2. **Draft（草稿）**：正文 + **内容哈希**；
  3. **Decision（决策）**：绑定 **草稿哈希 + epoch**（不是绑定"这条草稿对象"）；
  4. **Delivery（交付）**：**claim + receipt** 两段——发出前声明、发出后回执。
- **它防的两个具体故障**：① **陈旧审批放行了被改写的草稿**（批准后文本又被改，只比对象 ID 就查不出来；哈希 + epoch 才拦得住）；② **两个 worker 把同一份已批准消息发了两遍**（claim 幂等键）。
- **账本顺带解决重复问询**：对方已经给过的事实（账号、地址、额度）记在账本里，草稿阶段直接引用，不要每轮重新向对方索要。
- 判据：**"人批准了"必须能证明批的是哪一版文本**；只记"已批准"三个字等于没批。
## r707B 下沉：并行派发的前提是"独立问题域"，不是一个任务拆给多个 agent（来源：GitHub `obra/superpowers`·`skills/dispatching-parallel-agents/SKILL.md` 6,078B，2026-11-08 实拉）

- **一个独立问题域派一个 agent**：适用于 3+ 个不同根因的失败、多个子系统各自坏掉、每个问题**不依赖其他问题的上下文**、且**没有共享状态**。
- **绝不继承你的会话上下文**：子 agent 只拿到**你为它构造的那份**指令与上下文；继承历史会让它带着无关噪音、也会毁掉你自己的协调上下文。
- **判断分支**：多个失败 → 是否独立？不独立（相关）→ 单个 agent 全查；独立 → 能否并行？**有共享状态/顺序依赖 → 串行**，否则并行。
- **并行不是免费**：多个 agent 同时改同一个文件/注册表/共享目录会互相踩；**并行用于"调查/验证"最安全，用于"写入"要先隔离**（worktree/独立分支）。
- 判据：**并行的单位是"问题域"，不是"步骤"**；把一件事切成 N 段并行，通常只是在制造合并冲突。
## r712A 下沉：看板式交接——任务文件就是交接本体，详情折叠不压缩（来源：GitHub `volcengine/OpenViking`·`agent-plugins/skills/ov-kanban/SKILL.md` 9,038B，2026-11-08 一手实拉）

- **双层文件，职责分离**：`<board>/<id>.md` 是**任务态**（每个回合重写，只保留接手所需的当前状态：`Goal / Context / Decisions / Progress / Next / Questions / Log` 七段 + 头 `id/status/owner/board`）；`<board>/archive/<id>.md` 是**折叠出的详情**（**只追加、永不重写、逐字保留**）。→ 判据：**上层是"现在要做什么"，下层是"为什么走到这里"**；把详情摘要进任务文件＝把证据压成结论，下一个人无法复核。
- **分层读，命中即停**：board 列表（一板一句摘要）→ 看板视图（只 grep `title/status/owner/updated`）→ 任务文件（当前状态）→ archive（仅当某条 Decision/Progress 需要历史或证据时才下钻）。→ 判据：**默认只读任务文件就能续跑**；一上来就读 archive 等于把交接当考古。
- **写超时先回读，不盲目重写**：写入撞上客户端超时，通常**已经落盘**——先 `read` 回读确认，再决定是否重写。→ 判据：**写操作按"可能已成功"处理**，与重放幂等同一族；盲目重试会覆盖别人刚写的状态。
- **board 是隔离单位，ACL 决定谁能取任务**：一个项目/仓库/团队一板；跨板用 `find` 找相关任务而不是把任务堆进同一板。→ 判据：**看板不是待办清单，是带权限边界的工作队列**。
- **任务文件由谁写、写什么**：接手的 agent 每轮更新自己那一份（status/Progress/Next/Questions），不做"全局汇总板"——汇总靠 grep 视图生成，不靠人肉维护。
- 与 §让出交接 的分工：那条管"完成所有权转移、进度文本不算完成证据"；本条管"**文件形态怎么设计，才能让下一个 agent 零对话接手**"。
## r712B 下沉：并行 pane 编排五模式——并行单位是"独立问题域"，合并是串行动作（来源：GitHub `affaan-m/ECC`·`.agents/skills/dmux-workflows/SKILL.md` 4,719B，★299k，2026-11-08 一手实拉）

- **模式一 研究 + 实现双轨**：一条轨查资料并落成文件（"把结论写到 /tmp/xxx.md"），另一条轨**先用最简实现起步**，等研究轨收工后把结论**回灌**进实现轨的上下文再精修。→ 判据：研究与实现可以并行，**"研究结论影响实现"这件事不能并行**，只能靠回灌。
- **模式二 多文件特性**：按文件/模块边界切（schema / API / UI 三条），合并后在主会话做集成。→ 前提是**文件不重叠**。
- **模式三 测试 watcher + 修复者闭环**：一条轨常驻跑测试并**摘要失败**，另一条轨按摘要修——**失败信息必须压成摘要再传**，整段日志会把修复轨的上下文冲掉。
- **模式四 跨 harness 分工**：不同工具做不同事（一个审安全、一个重构性能、一个写 E2E）。→ 判据：**分工依据是能力差异，不是"多开几个"**。
- **模式五 三视角并行评审**：安全 / 性能 / 测试覆盖各一条轨，**合并成一份报告**。
- **四条硬纪律**：① 只并行**互不依赖输出**的任务；② 每条轨有**清晰边界**（不同文件或不同关注面）；③ **合并前先复审各轨输出**，直接 merge 会带进冲突；④ 文件易冲突时**每轨一个 git worktree**，合并靠分支 merge。**并行 pane 总数控制在 5–6 以内**——每个 pane 都是一整条会话，烧的是全额 token。
- 与 §扇出只产候选不打分 / §并行派发 的分工：那两条给"派不派、派几片"的判据；本条给"派出去之后**五种可复用的协作形态**，以及合并为什么必须串行"。

## §r1112D（2026-12-05 联网调研落地；SKILL.md 只留索引行）
## r1112D · 共享目录上的三条硬判据：写分区必须前置、就绪不会自己动、准入用数字而不是感觉（来源：[Anthropic building effective agents](https://www.anthropic.com/engineering/building-effective-agents) + [Claude Code sub-agents / agent teams](https://docs.anthropic.com/en/docs/claude-code/sub-agents) + [LangChain multi-agent](https://docs.langchain.com/oss/python/langchain/multi-agent) + [AutoGen termination](https://microsoft.github.io/autogen/stable/user-guide/core-user-guide/design-patterns/handoffs.html) + [CrewAI tasks](https://docs.crewai.com/concepts/tasks)，2026-12-05 由 4 名队友 `web_fetch` 实拉；本机对照物证：`dsh-agent-team/README.zh.md` 的 write_scopes 与 ready 条款。详录 `D:\腾讯AI\yt\outputs\2026-12-05_联网调研\03-team-patterns.md`）

外部框架对"该不该开团队"都有量化口径，而本机 DSH Agent Teams 有两处**结构性缺口**（`write_scopes` 只是提示、就绪不唤醒成员），必须用前置纪律补。以下三条是本机此前 0 命中的增量（`handoff`、`并行度`、`终止条件` 类条目本技能已有，不重复）。

- **★写分区是准入条件，不是补救措施**：DSH 的 `write_scopes` 在重叠时只产出 `writeScopeWarnings`，**不阻止任何 action**；Bash、formatter、代码生成器、外部写盘连警告都没有。外部世界的做法只有两种 —— Claude Code 用**文件锁 + 任务认领**真锁住，或 worktree 隔离并直接拒绝越界命令；本机两条都没有。→ 判据：**先算写路径交集，交集 ≥1 就不开团队，或重切分区到互斥再开**；"先派下去、出事再合"在本机等于没有保护。
- **★就绪不会自动开工，lead 必须显式推**：DSH 明文「Task readiness never starts an owner」，且任务变更**不结束 `wait_agent`、不加入收件箱、不启动空闲 agent**。外部一律 event-driven：AutoGen pub-sub 直接触发 handler、Claude Code 完成任务自动 unblock 下游、CrewAI `context=[task]` 由框架等待。→ 判据：**lead 每完成一个上游任务，立刻 `send_message` 唤醒下游 owner**；`wait_agent` 必须带轮次上限，超限就自己补做并在结论里标"该部分未覆盖"，不许无限等。
- **★开团队用数字判，不用感觉判**：LangChain 实测请求数对照——单发请求 subagents 4 次 vs handoffs 3 次；重复同一请求 8 vs 5；只有"多域大上下文"才是 subagents 净赚（5 次/9K token vs handoffs 7+ 次/14K+ token）。Claude Code 的规模口径是 3–5 名成员、每人 5–6 个任务，且"three focused teammates outperform five scattered ones"。→ 判据：**说不出「并行度 ≥2 且每成员 ≥5 个就绪任务」就不建团队**；目标是单发请求或重复同一请求 → 团队净亏，直接单 agent 做。
- **提升层**：工作流（开团队前的写路径交集计算表）/ 工具（把 `write_scopes` 升级为真互斥锁或 worktree 隔离）/ 可复用 Skill（下游唤醒的一次性检查单）。触发词：写路径重叠、分区互斥、write_scopes 不锁、文件锁、worktree 隔离、就绪不唤醒、下游要发消息、wait_agent 轮次上限、未覆盖标注、并行度下限、每成员任务数、单发请求净亏、重复请求净亏、多域大上下文、3-5 人 5-6 任务、focused teammates。
