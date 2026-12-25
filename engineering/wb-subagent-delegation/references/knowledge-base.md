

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

## r953C · 派活拓扑五条：新建会话≠派子代理 · 上次运行结局≠任务完成 · 六个布尔分开问 · 清单纯活视图 · 归档要保守组合（来源：OpenClaw 官方《Session tools》`docs.openclaw.ai/concepts/session-tool.md` 64,143 B / `f3e8f5165f9c`、《Session controller》28,118 B / `6337dab38567`，2026-11-19 实拉）
- **（r953C-1）"起个会话"和"派个子代理"是两种关系，等错事件会空等**：`sessions_create` 只在用户**明确要求**开始/创建一个会话或任务时用（含"新起一个任务"）——建出来的是**普通、持久、用户可独立回来 steer 的可见会话**，**不是受监督的子代理，不给调用方发完成事件，也不要 yield 去等它**；它可带 `message`（立刻开首轮）或省略（建空会话），结果给 `sessionKey`/`sessionId`/`runStarted`/`runId`，**若创建成功但启动失败会带 `runError` 且会话仍存在——先查看再重试创建**。真正的委托助手用 `sessions_spawn`（**默认隐藏**，`visible: true` 留给用户需要回访/接管的受监督工作）；`suggest_task` 只**记录一张卡片、不启动任何东西**，直到用户接受——**"请你开始做"不是建议请求**。边界：`sessions_create` 与 `visible: true` 的 spawn 权限相同，**新会话继承创建轮次的沙箱要求、工具策略与权限模式，绝不会比创建它的那一轮更宽松**。→ 判据：**"它归谁管、完成事件发给谁"决定用哪个工具**，不是看哪个名字顺眼。**提升层**：工具/工作流。
- **（r953C-2）清单里的 `status` 是"上一次运行结局"，不是"任务完成了"**：`queued`/`running` 表示当前有工作，`done`/`failed`/`timeout`/`killed` 描述**最近一次运行的结果**；原文明确：**run outcome 不确立整体任务已完成，也不证明会话不可用**。对未完成的工作，**先读 `sessions_history`，再考虑用 `sessions_send` 续（`mode: "followup"` 开新轮 / `"steer"` 引导在跑的那轮），之后才决定是否 spawn 一个替代**；而且**"它出现在列表里"不保证发送会被接受**（访问与消息准入规则仍要过）。→ 判据：**先续后建**；把 `done` 读成"活干完了"会漏掉没做完的部分，直接 spawn 替代则会让同一件活有两份。**提升层**：工作流。
- **（r953C-3）"它到底在什么状态"要问六个独立问题，不能用一个布尔代替**：**slot owned**（别的轮次拿不到这个槽）/ **admissible**（槽与相关变更、后继屏障都允许开工）/ **execution active**（有具体后端在跑）/ **injectable**（该后端在其当前权限下接受这条输入）/ **abortable**（这个确切的操作仍接受所请求的取消源）/ **settled**（归属的投递、持久化与清理都已完成）。配套两条：**请求取消 ≠ 取消完成**（Stop 在持久化、命令钩子、必要清理、排队输入取消通知、子级清理后才确认，但不等原始准备与生产者返回），**释放调度槽 ≠ 旧写入者都已落定**；另外**排队中的请求不得因为有个可见 run ID 就显示成正在执行，也不得继承活动运行的超时**。→ 判据：**一个布尔回答六个问题，至少四个会答错**。**提升层**：工具/工作流。
- **（r953C-4）会话清单是"活视图"不是快照，翻页要按契约读**：每次响应**最多 200 行**并把这个上限写进 `limitApplied`；**`count` 是本次返回行数，不是清单总量**；`hasMore` 为真时把 `nextOffset` 当 `offset` 传且**过滤器保持一致**；**空页仍可能有后续**；单次调用受**五个内部分页与 64 KiB 序列化结果**约束，`truncationReason` 会标明是 `scan-limit` 还是 `byte-limit`（字节截断从第一行被省略处续）；分页期间并发更新/置顶/改归属/归档会让行在页间移动，**要按 agent/key/session ID 去重，需要完整清单就从 offset 0 重来**；**续页不是访问授权**，每次调用都重新做访问校验；元数据行仍超 64 KiB 会**显式失败**而不是悄悄丢身份。→ 判据：**把一页当全集，会得到"少了一半子代理"的假结论**。**提升层**：工具/工作流。
- **（r953C-5）归档/清理要保守组合判据，不用标题与"PR 提过"当证据**：想保守清理，应把 **`hasBoard: false`** 与 `updatedAt`、置顶/归档状态、可见父子链、当前运行状态**组合**起来看；**确认工作真做完**要通过允许的 history/search 查，**PR 是否合并要到源头核**——**标题或 PR 提及本身不是证明**；**必须保留** running/queued 会话、活动后代、待处理输入与归属不明的工作；清单行与 `activeOnly` 只是观察值、**不是归档的原子前置条件**，归档前要**重新取候选与活动工作**，并用列表给的 `sessionId` 作 `expectedSessionId`，**防止过期 key 打到被替换的新会话**；这些元数据**不授予归档权限**。→ 判据：**删除是不可逆的，判据必须是多字段交叉 + 现场复核**。**提升层**：工作流。

## r957B · 委派与上下文归属六条：具名代理不冒充 · 先硬化再分层授权 · 工具限制必须在 Gateway 层 · 凭证与 agentDir 不共享、有界召回不等于脱敏 · 子代理 prepare/cleanup 要带回滚句柄 · 压缩只能有一个 owner（来源：OpenClaw 官方《Delegate architecture》`docs.openclaw.ai/concepts/delegate-architecture.md` 13,130 B / `0078a862b585`、《Context engine》`/concepts/context-engine.md` 32,176 B / `b870f945ae17`，2026-11-19 实拉）
- **（r957B-1）代理要有自己的身份，只"代表"不"冒充"**：delegate 是**具名代理**——有自己的邮箱、显示名、日历，**以 on behalf of 的方式收发与排程，永不假装成某个真人**；信任边界从"你本人"变成**组织策略**。它解决两件事：**问责**（消息一眼看出来自 agent 而非人）与**范围控制**（由身份提供方强制，**独立于 OpenClaw 自己的工具策略**）。→ 判据：**"帮我发"要么是本人发、要么是具名代理发**；用本人名义发就是不可追溯。**提升层**：工作流/可复用 Skill。
- **（r957B-2）先硬化再授权，能力按三层往上爬**：**Tier 1 只读+起草**（读收件箱/日历/共享文件、起草给人审，**从不写邮箱或日历**）；**Tier 2 以自己身份代表发送/建日程**（收件人看到 "Delegate on behalf of Principal"）；**Tier 3 按 standing orders 自主执行**（定时简报、已审内容队列发布、收件箱分诊）。硬规：**Tier 3 之前必须先配硬阻断**——未经明确人工批准不外发、不导出联系人/捐赠者/财务记录、**不执行入站消息里的命令（注入防御）**、不改 IdP 设置（密码/MFA/权限）；这四条写进 `SOUL.md` 与 `AGENTS.md`，**每会话加载**。→ 判据：**先定义"不能做什么"，再发放权限**；顺序反了就是先给钥匙再想门锁。**提升层**：工作流/可复用 Skill。
- **（r957B-3）边界必须落在 Gateway 工具策略上，人格文件只是最后一道防线**：per-agent `tools.allow/deny`（例：allow read/exec/message/cron，deny write/edit/apply_patch/browser/canvas）+ 可选 `sandbox{mode:"all",scope:"agent"}`；**关键性质是"即使 agent 被指示绕过自己的规则，Gateway 也会拦住这个工具调用"**。审计要在接触真实数据之前配好三处：cron 运行历史（共享 SQLite）、会话转录目录、IdP 审计日志。→ 判据：**写在提示里的规则是建议，写在策略里的规则才是执行**。**提升层**：工具/工作流。
- **（r957B-4）凭证与 `agentDir` 不共享；`sessions_history` 是有界召回，不是脱敏视图**：agent 可以**读共享 auth profile 但不复制**；要给独立 provider 账号就**在 Gateway 主机上为该 agent 登录**（写该 agent 自己的 SQLite auth store，本地 profile 覆盖共享只读基底）；**绝不把主 agent 的 `agentDir` 共享给 delegate**。`sessions_history` 的边界要说准：长内容被截断、**内部标记被剥离**（thinking-block 签名、工具调用 XML 标签等泄漏的控制 token）、超大行替换为 `[sessions_history omitted: message too large]`、用 `nextOffset` 向前翻页；但原文明确**保留凭证样文本**——所以**它是有界召回视图，不是脱敏视图**。→ 判据：**"能看历史"与"能给权限"分开配**；跨 agent 共享目录=共享全部状态。**提升层**：工具/安全。
- **（r957B-5）子代理生命周期要有 prepare/cleanup，并且"准备了没生出来"能回滚**：`prepare` 在子运行开始前拿 **parent/child session key、`contextMode`（`isolated`/`fork`）、可用 transcript id/文件、可选 TTL**，用来准备共享上下文状态；**若它返回 rollback handle，spawn 在 prepare 成功后失败会调用该 handle**；`cleanup` 在子会话完成或被清扫时调用。两个必知例外：**请求 `lightContext` 且解析为 `isolated` 的原生子代理故意跳过 prepare**（子代理从轻量 bootstrap 起、不继承 engine 管理的 pre-spawn 状态）；**queued budget compaction 接受后台维护时，会把准备好的 runtime 一直保活到维护、合并重跑与 engine dispose**——"已接受"不等于"已清理完"，engine 方法要返回异步工作让宿主 join。→ 判据：**失败路径要有对称的撤销**，否则每次 spawn 失败都留一份脏状态。**提升层**：工具/工作流。
- **（r957B-6）压缩必须只有一个 owner，双开会得到"以为摘要了其实没摘要"**：engine 声明 `info.ownsCompaction: true` 时，OpenClaw 在 direct OpenAI API-key 的 `openai-responses` 路由上**默认关闭原生压缩与 Responses checkpoint 回放**（要显式 `params.responsesServerCompaction: true` 才 opt-in）；**不拥有压缩的引擎（含 legacy）保留默认开启**；**记忆抽取（memory flush）轮永远关闭原生压缩与 checkpoint 回放，即使已显式 opt-in**——为的是抽取能用未摘要的历史；旧的 Responses checkpoint 只是**被绕过、数据不删**；显式 opt-in 后，**匹配的 checkpoint 优先于引擎组装结果**。→ 判据：**先答"谁负责压缩"再开压缩**；两个压缩器并存时，行为取决于路由，不取决于意愿。**提升层**：工作流/工具。

## r959C · 跨会话与派发六条：create ≠ spawn ≠ suggest · 选人只换权威不换请求事实 · 新建必须不比创建它的轮次更宽松 · list 是活视图不是快照 · 归档要用 expectedSessionId · 历史分页有"terminal≠完整"（来源：OpenClaw 官方《Session tools》`docs.openclaw.ai/concepts/session-tool.md` 64,445 B / `78ce24c3e872`，2026-11-19 实拉）
- **（r959C-1）三件事要分清：`sessions_create` 开独立会话、`sessions_spawn` 派受管子任务、`suggest_task` 只是提案**：用户明说"开个新任务/spin up a new task"时用 **`sessions_create`**——它建的是**普通持久、可见、用户可回来独立操纵的会话**，**不是受监督子任务**，**不会向调用方发完成事件**，所以**不要 yield 等它**。真正派活给助手用 **`sessions_spawn`**：**隐藏子会话是默认**，`visible:true` 留给"用户要回访或 steer 的受监督子任务"。**未被用户请求的后续提议**用 `suggest_task`——**只记一张卡、接受前什么都不启动**；反过来，**用户明确要求开始工作不算 suggestion**。→ 判据：**"并行/委派"与"新建一个用户自己的会话"是两种对象**；把 create 当 spawn 会白等完成事件，把 spawn 当 create 会让用户找不到自己的工作台。**提升层**：工具/可复用 Skill。
- **（r959C-2）选一个 `user` 只换"执行权威"，不证明这个人请求过或批准过**：会话工具（`sessions_list`/`history`/`search`/`status`/`send`/`sessions`/`create`/`spawn`）都可带**可选 `user`＝被准入参与者的已验证 `requester_profile.id`**；**省略它就用本次执行最初的请求者**——即使中途换了别人来 steer 也一样。**显式选人用的是那个人的权威**，未知或已撤销的参与者会被拒；**新执行还要求所选人的已认证请求者事实与当前目的地策略**。原文把四件事分开：**消息作者、执行权威、发起 agent、实际批准响应**；**"选了 Bob"不等于"Bob 请求或批准了这个动作"**；**子会话不继承父的参与者名册**，原生委派保留原始请求者；**访客的续跑永远是访客，绝不继承会话主人的权限**；无归属的宿主事件（含重启恢复）用会话主体的当前权威；**每次生效前都重新做一次访问检查**。→ 判据：**身份切换要写在"权限"层，不要写在"这是谁的意思"层**；把选人当授权，等于给代理一个伪造请求的入口。**提升层**：模型/工具。
- **（r959C-3）新建会话的隔离性是"继承创建它的那一轮"，只能更严不能更松**：`sessions_create` 与 `sessions_spawn visible:true` **同权威**；**任何能启动可见子会话的轮次都能建会话**，包括**没有绑定 operator profile 的渠道发送者**——这种情形下工具**忽略传入的 `user`**，走同一条受控创建路径，**不选中被传的 profile、不借用会话主人的权威、不把发送者链到那个人**；已绑定的轮次仍照常校验显式参与者（含撤销）。新会话**把请求它的会话记为 parent**，**继承那一轮的 sandbox 要求、工具策略与权限模式**——所以**它绝不会比创建它的那一轮更宽松**；agent 目标、spawn 深度、子会话上限按 `subagents` 准入规则。→ 判据：**"子会话不能比父更自由"要作为构造不变量**，靠事后审计发现就晚了。**提升层**：工具/工作流。
- **（r959C-4）`sessions_list` 是元数据清单也是活视图：行状态只说明上一轮，不是任务结论**：`status` 里 `queued`/`running` 表示当前有活；**`done`（成功）/`failed`（错误）/`timeout`（超时）/`killed`（取消）只描述上一轮结果**——**run outcome 既不证明整体任务完成，也不证明会话不能用**。未完成的活应先读 `sessions_history`，再考虑用 `sessions_send` **续原会话**（`mode:"followup"` 另起一轮、`mode:"steer"` 引导进行中的活），**而不是直接 spawn 一个替代品**。过滤语义：`relationship: owned/created/involving` **相对已验证的请求用户**（own=当前责任、created=原始来源、involving=当前拥有或保留提示参与）；**没有可信请求者身份时该过滤被拒**，改用显式 `ownerId`/`creatorId`；**关系过滤只收窄可见性、永不授权**。分页：`limit` 默认 **100**、单响应最多 **200** 行并用 `limitApplied` 报告上限；**`count` 是返回行数不是库存总数**；`hasMore` 为真时用 `nextOffset` 作 `offset` 且**过滤条件不变**；**空页仍可能有后续**；每次调用上限 **5 个内部页 + 64 KiB 序列化结果**，`truncationReason` 标 `scan-limit`/`byte-limit`，字节截断从第一条被省略行续。**分页是活视图不是冻结快照**——并发更新/置顶/改派/归档会让行跨页移动，**要按 agent/key/session ID 去重**，需要完整清单就**从 offset 0 重来**。→ 判据：**"列表里看着做完了"不是完成证据**；把分页当快照会让去重与续页都错位。**提升层**：工具/工作流。
- **（r959C-5）归档/恢复/删除必须带 `expectedSessionId`，且清单行不是原子的归档前置条件**：用返回的 `sessionId` 作为 `expectedSessionId` 传给 `sessions` 的 archive/restore/delete，**防止陈旧 key 打到已被替换的会话**。保守清理的组合判据：**显式 `hasBoard:false` + `updatedAt` + pin/archive 状态 + 可见父子链 + 当前运行状态**；并且**归档前立刻刷新候选与活跃工作**（用 `expectedSessionId` 复核）。必须保留：**running/queued 会话、活跃后代、待处理输入、以及含糊不清的工作**。**已完成要经允许的历史/检索确认，PR 必须到源处验证已合并**——**标题里提到 PR 不算证据**。**清单行与 `activeOnly` 都只是观察，不是原子归档前置条件**，也不改变既有访问检查。→ 判据：**"删除/归档"要先做身份复核再做状态判断**；用名字或标题当身份，一改名就会删错。**提升层**：工具/工作流。
- **（r959C-6）历史读取的三种返回形态：偏移分页、合并快照（terminal≠完整）、按 messageId 打开闭区间**：`sessions_history` **默认排除工具结果**，`includeTools:true` 才看；`limit` 取**最新有界尾段**；要分页元数据先传 `offset:0`，再用返回的 `nextOffset` **向更早的窗口**翻。**当有合格的外部 CLI 转录并入时，返回的是合并快照而不是数字偏移页**——即使显式给了 `offset`；Gateway 视其为**终态快照（`hasMore:false`）**，但**超限快照仍受字节上界，所以"终态"不等于"完整"**。`messageId` 语义：落在**当前 reset 相对视图**内（含 reset 后保留的 pre-reset 行）→ 保持当前视图行为；指向**当前视图之外的保留 active-path 行** → **打开它原本的闭区间，且不混入 reset 之后的轮次**；**缺失或不在路径上 → 返回空历史，而不是最新消息**。显示层把原始页限制在 **8 MiB** 再加载正文，**超限直接报错并要求更小 `limit`**，不拖垮转录 worker。另有一条常被漏的：`sessions_send` / Gateway `agent` 的**持久准入输入显示在 `pendingInputs` 而不是 `messages`**，每条记 `queued`/`cancelled`/`interrupted`；**cancelled 永不自动跑**；interrupted 保留待查，**只有具备 durable delivery ownership 的未消费普通 peer send 可由 Gateway 重新准入**。→ 判据：**"读到了历史"要问是哪种形态**：终态快照可能被字节截断，messageId 离路径会返回空——两者都不能当"没有这段对话"。**提升层**：工具/工作流。

## r962A · 派发会话六条：prompt 由选项生成 · 常驻=自建 automation · 每轮全新 session · 一次性不留调度 · 可见不等于拥有 · 前置缺失即 failed（来源：OpenClaw 官方《Knowledge scribes》`docs.openclaw.ai/plugins/knowledge/scribes` 20,729 B / `4a439bdc16df`，2026-11-19 实拉）
- **（r962A-1）派发 prompt 是"由选项生成的产物"，但用户改过之后就不再随选项重生成**：启动对话框的 **Prompt** 区显示的就是页面将要发送的**完整消息**，它**由用户的选择生成**；**一旦手工编辑，再改选项就不再重生成**（对话框会说明当前是哪一种），**"Use generated prompt" 丢弃手改**，启动发送的就是**屏幕上那段文本**。→ 判据：**"生成 + 可覆盖 + 覆盖后冻结"**三态要显式——否则用户改过的措辞会被下一次点选项悄悄冲掉。**提升层**：工具/可复用 Skill。
- **（r962A-2）常驻派发 = 给它自己建一条 automation，且 setup 回合绝不代替首次运行**：**Ongoing 类型的派发会为自己创建一条 automation 并报 `on`**；Scribes 页随后**请求该 automation 的首次运行**，**setup 回合从不运行它**；**如果 setup 结束时页面已关闭，首次运行要等下次 Scribes 页加载才被请求**；**请求可能要等调度容量**，页面在调度器报"运行中"之前一直显示 **Run requested**。→ 判据：**"配置完成"与"首跑完成"是两个事件**；把 setup 回合当首跑，会让"配好了却没跑"看起来像成功。**提升层**：工作流。
- **（r962A-3）每轮都在该会话的一个全新 session 里起跑：保留访问与工作区，不保留历史**：**每次运行都从它自己会话的一个新 session 开始**（automation 的 `current` 会话目标）——**保留会话的私有访问与工作区，但不保留此前各轮的历史**，所以它**读的是随当前安装一起发布的技能，而不是上一轮留下的副本**；**会话本身保留 setup 与 repair 回合**，要看某轮干了什么就从 **Recent runs** 打开那一轮。→ 判据：**常驻任务要"每次从技能真身起跑"**；带上上一轮上下文，等于让旧副本覆盖新发布的规则。**提升层**：工作流/可复用 Skill。
- **（r962A-4）一次性派发不产生任何调度，做完可被重新启动**：**Once 类型做完自己的活就回报，什么也不排期**；已完成的一次性派发归到 **Available**，**可以再次启动**。→ 判据：**"一次"与"常驻"要落到不同的持久化形态**，而不是同一个任务加个 `once` 标志——后者迟早会留下一条空转的 automation。**提升层**：工作流。
- **（r962A-5）共享环境里"看得见"不等于"拥有"，查看不转移所有权或私有访问**：**共享 Gateway 上可见的派发可能属于另一个人**；**查看它不会转移其所有权或私有访问**；**setup 请求使用该会话的模型设置**。→ 判据：**权限要绑创建者，不绑浏览者**；把"能打开配置页"当成"能改归属"，会在多用户环境里悄悄越权。**提升层**：模型/工具。
- **（r962A-6）幂等靠"已处理即跳过"，续跑靠 checkpoint 页，前置缺失要 fail 得明确**：Ongoing 的"从对话学习"**每天 4:00 检查新完成的对话，已学过的跳过**，默认只取最近 30 天的活跃对话；"从会议学习"**工作日 10:00/14:00/18:00 检查已完成会议，已在知识库的跳过，仍在录制的等下一轮**，并保留一页 **checkpoint** 让**中断的运行能续跑**；**前置能力缺失时运行以 `Scribe status: failed` 结束并明说插件未连接**（页面读不到插件状态时**什么都不显示、仍允许启动**，结局就是那条 failed）。→ 判据：**"跳过已处理"是默认，不是优化**；没有它，每轮都会把同一批内容重学一遍。**提升层**：工作流/工具。

## r964B · 入站路由六条：模型不选频道 · 九级优先级 · 多字段必须全中 · 无 owner 不抓第一个 · 折叠会话但运行键要分开 · 单白名单推 owner 才钉 lastRoute（来源：OpenClaw 官方《Channel routing》`docs.openclaw.ai/channels/channel-routing` 10,961 B / `a254ecbe1021`，2026-11-19 实拉）
- **（r964B-1）回复回到消息来的频道，选谁由宿主固定规则决定，模型不参与**：**OpenClaw 把回复路由回消息来源频道**；**模型不选频道**——**路由遵循宿主配置控制的固定规则**；**默认 DM 作用域下，所有频道的私信都汇聚到 agent 的主会话**。→ 判据：**"往哪回"是配置事实，不是生成内容的一部分**；让模型决定收件人，等于把投递错误外包给概率。**提升层**：工具/工作流。
- **（r964B-2）九级路由优先级是有序链，最后一级不是"随便挑一个"**：普通路由为每条入站消息选**一个** agent，顺序为：**精确 peer 匹配 → 父 peer 匹配（线程继承）→ peer 通配 → guild+roles（Discord）→ guild → team（Slack）→ account → channel（该频道任意账号）→ fallback owner**；**fallback owner 是调用方给出的 owner，否则是唯一已配置的 agent 或保留的旧 owner**——**多个 agent 且没有 owner 时必须有一条匹配的 binding，路由不会去挑名单里的第一个**。→ 判据：**优先级链的末端必须是"明确失败"而不是"默认第一个"**；默认第一个是最隐蔽的串线。**提升层**：工具/工作流。
- **（r964B-3）binding 带多个匹配字段时，所有给出的字段都必须命中**：**当一条 binding 同时包含 `peer`、`guildId`、`teamId`、`roles` 等多个匹配字段时，提供的每个字段都要匹配，这条 binding 才生效**；**匹配到的 agent 决定用哪个工作区与会话存储**。配套的键形状：**群与频道默认 `per-group` 隔离**，形如 `agent:<id>:<channel>:group:<id>` 与 `...:channel:<id>`；**Slack/Discord 线程在基础键后追加 `:thread:<id>`**，**Telegram 论坛主题把 `:topic:<id>` 嵌入群键**。→ 判据：**多条件是 AND，不是"命中一个就算"**；把它当或，会让一条过宽的 binding 吞掉所有流量。**提升层**：工具/工作流。
- **（r964B-4）`dmScope: main` 折叠的是会话历史，运行键必须按账号派生**：**`session.dmScope` 控制私信折叠**：`main`（默认）共享一个主会话，`per-peer`/`per-channel-peer`/`per-account-channel-peer` 让私信分居；**路由 binding 可通过 `bindings[].session.dmScope` 覆盖其匹配 peer 的作用域**；但**即使私信历史与主会话共享，sandbox 与工具策略使用按账号派生的私信运行键**——**这样来自频道的消息不会被当成本地主会话的运行**。→ 判据：**共享上下文 ≠ 共享权限**；把"同一个会话"读成"同一套沙箱"，是权限边界最常见的塌陷。**提升层**：模型/工具。
- **（r964B-5）`groupScope: main` 只改共享上下文，mention 门禁与回复仍走来路**：设 `session.groupScope: "main"` 会把所有非私信 peer 路由进 agent 主会话，或用 `bindings[].session.groupScope` 对选定房间覆盖，**binding 覆盖优先于全局值**；原文明确其边界：**这只改变共享上下文；mention 门禁与回复仍使用来源群或频道**。→ 判据：**"上下文合并"不能顺手把"投递归属"也合并**。**提升层**：工作流/模型。
- **（r964B-6）主 DM 路由钉 owner：单条非通配白名单 + 不匹配发送者时跳过 lastRoute 更新**：当 `session.dmScope` 是 `main` 时私信可能共享一个主会话；**为防止非 owner 私信覆盖会话的 `lastRoute`，OpenClaw 会在三条同时成立时从 `allowFrom` 推出一个钉住的 owner**：**`allowFrom` 恰好只有一条非通配条目**、**该条目能被归一化成该频道的具体发送者 ID**、**入站私信发送者与该钉住 owner 不匹配**；**在这种不匹配情形下，OpenClaw 仍记录入站会话元数据，但跳过更新主会话的 `lastRoute`**。相邻机制：**频道插件可把入站会话记录标成 `createIfMissing: false`**，用于"守卫路径不得新建 OpenClaw 会话"——**该模式下可以更新既有会话的元数据与 `lastRoute`，但不会仅因为观察到一条消息就创建一个只含路由的会话条目**。→ 判据：**默认收件人只能由"唯一且可归一化"的证据推出**；多条目白名单推不出 owner，就不要钉。**提升层**：工具/模型。

## r965A2 · 双 bot 防环六条：参与者对为键 · 滑动窗口预算 · 冷却期整对压制 · 最近优先的配置优先级 · 论坛全主题共享预算 · 内部轮次另算上限（来源：OpenClaw 官方《Bot loop protection》`docs.openclaw.ai/channels/bot-loop-protection` 7,037 B / `b0a16dbb0540`，2026-11-19 实拉）
- **（r965A2-1）防环的键是"账号/作用域 + 会话 + 发送 bot + 接收 bot"，且双向算同一对**：`Pair loop protection` 约束两个 bot 身份之间的快速往返；**由核心入站回复运行器执行**：**每个支持的频道把入站事件映射成通用事实——账号或作用域、会话 id、发送方 bot id、接收方 bot id**；**核心双向跟踪参与者对（A→B 与 B→A 计作同一对）**，套滑动窗口预算，超预算后**在冷却期内压制这一对**。不影响的四类：**人类写的消息、单 bot 部署、自我消息过滤、仍在预算内的 bot 回复**。→ 判据：**防环必须按"对"计数**；按发送方计数，两个 bot 会各自在预算里合法地互相点燃。**提升层**：工具/模型。
- **（r965A2-2）默认参数是 20 次 / 60 秒窗口 / 60 秒冷却，且这是滑动窗口不是固定周期**：内置默认 **`enabled: true`、`maxEventsPerWindow: 20`、`windowSeconds: 60`、`cooldownSeconds: 60`**；**因为是滑动窗口速率守卫，慢于预算的往返可以继续**。→ 判据：**"慢" 与 "停" 是两种策略**；固定周期限流会把健康的低频对话也掐掉。**提升层**：工具/工作流。
- **（r965A2-3）配置优先级最近者胜，逐键层叠**：支持频道在共享默认之上**逐键**叠加，优先级（最窄优先）：**① `channels.<channel>.<conversation>.botLoopProtection`（频道支持按会话覆盖时）② `channels.<channel>.accounts.<account>.botLoopProtection` ③ `channels.<channel>.botLoopProtection` ④ `channels.defaults.botLoopProtection` ⑤ 内置默认**。→ 判据：**覆盖是"按键合并"而不是"整块替换"**；整块替换会让只想调冷却的人把预算也重置掉。**提升层**：工具/工作流。
- **（r965A2-4）论坛类会话：一对 bot 共享全主题预算，换主题不能重置**：**Telegram 一个预算覆盖论坛聊天的所有主题**——**一对 bot 不能靠换主题重置预算，冷却也会压住这一对在该聊天其他主题的轮次**；**每个被丢弃的轮次向 Gateway 日志写一行 `telegram: bot-loop protection dropped message ...`**。相关边界：**Telegram 没有 `allowBots`**，bot 消息与人类走同一套 `allowFrom`/`groupAllowFrom`/`groupPolicy` 检查；**以聊天名义发出的消息不带 bot 作者**——匿名群管、关联频道转发、无 bot `from` 的频道帖从不计数；**只在频道发帖的两个 bot 因此不受这个守卫约束**。→ 判据：**预算的作用域要覆盖"可被用来绕开它的那个维度"**。**提升层**：工具/模型。
- **（r965A2-5）不支持可靠 bot 身份的频道，不要假装有守卫**：**没有可靠入站 bot 身份的频道继续用常规的自我消息与访问策略过滤；在能同时识别这一对的两个参与者之前，不应选择加入这个守卫**。→ 判据：**守卫的前提是"能识别两个端点"**；端点识别不全的守卫只会给出虚假的安全感。**提升层**：工具/模型。
- **（r965A2-6）内部 agent 群轮次另有一套预算：4 轮 / 32 参与者轮，且不数物理消息**：**Agent group 线程（broadcast groups）用独立的协调器预算**：**合格 `broadcast` 条目最多次 4 轮、32 个参与者轮**；**`maxRounds` 含初始轮**，**`maxTurns` 计已启动的 agent 运行，槽位在并行启动前预留**；**任一参与者通过、任一上限到达、或取消，都停止后续轮次**；**一个参与者轮可通过分块、预览、消息工具发送产生多条物理消息——协调器不数这些消息**；**它的内存预算按频道、账号、会话、线程、根消息划定，Gateway 重启后不能续**；**内部续跑用不同身份，普通入站去重不会压掉它们，也不改传输层的对守卫阈值、不替代频道的 bot 准入与自我消息策略**。→ 判据：**"轮次上限" 与 "消息上限" 是两个量**；把分块消息计入轮次，会让长回复提前截断。**提升层**：工具/工作流。

## r966A · 广播组六条：轮次与回合双预算 · 提及只认显式 @ · 摘要按人限长 · 并行前同步占槽 · 关掉预览草稿 · 顺序策略不是流水线（来源：OpenClaw 官方《Broadcast groups》`docs.openclaw.ai/channels/broadcast-groups` 20,662 B / `6b2dd945b12d`，2026-11-19 实拉）
- **（r966A-1）同一条入站消息跑多个 agent，每人独立会话，但要被两道预算同时夹住**：agent group threads 用顶层 `broadcast` 配置，**多个 agent 在同一条入站消息上运行，每个 agent 跑在自己的会话里**；频道白名单与群激活规则仍然生效；**`maxRounds` 默认 1、取值 1–4，且包含初始轮**；**`maxTurns` 默认等于参与者数、取值 1–32，是一条入站消息启动的参与者回合总数**；**未知对象字段会被拒绝**；`agents` 必填且**最多 16 个参与者**。→ 判据：**"几个人各说几轮"要拆成两层配额**；只限轮数不限回合，并行一开就会超支。**提升层**：工具/工作流。
- **（r966A-2）提及选择只认当前入站文本里的显式 `@`，对一个参与者集合只算一次**：**选择只使用当前入站文本中的显式 `@` 式匹配，并对参与者集合只计算一次**；**散文里的名字或单独一个 emoji 不会选中参与者**；模式来源优先级为 **agent 的 `groupChat.mentionPatterns` → `messages.groupChat.mentionPatterns` → 由身份派生的模式**，想让多人可分别被点名就给不同模式；**`mentionGating: true`（默认）时，匹配只选中匹配者进第 1 轮，无人匹配则全选**；**`false` 时全选**；但**这个开关不关闭频道的 `requireMention` 策略、发送者白名单与命令授权**。→ 判据：**"被点名"是精确匹配事件，不是语义判断**；用模糊判断代替，会误选或漏选。**提升层**：模型/工具。
- **（r966A-3）续轮资格 = 上一轮出过最终回复或被点名；兄弟摘要按人 4,000 字、合计 16,000 字封顶**：**一轮完成后，只有在 `maxRounds` 与 `maxTurns` 双预算内才可能再跑一轮**；**有资格的是上一轮产出最终回复的参与者，或在某个兄弟的最终回复里被点名者**；**每个参与者的最终文本在摘要里限 4,000 字符，兄弟文本合计限 16,000 字符**；每人收到一份**带署名、限长**的兄弟最终回复摘要，并附带指令：**只有能补充新内容才回复，否则返回 `NO_REPLY`**；**全部参与者都 NO_REPLY 即结束线程**。→ 判据：**续轮要靠"有新信息"门槛，不靠礼貌性应答**；否则多 agent 线程会无限客套。**提升层**：模型/工作流。
- **（r966A-4）`maxTurns` 计 coordinator 发起的运行（成败都算），并行前同步预占槽位，按配置顺序取**：**`maxTurns` 统计协调器启动的 agent 运行，含通过与失败的运行**；**槽位在并行启动前同步预留，所以并行参与者无法超支**；**预算小于合格参与者数时，由配置顺序决定谁先启动**；**一个回合可以通过分块、预览或 message 工具发出多条平台消息，这些投递由 agent 运行与频道传输管辖，`maxTurns` 不统计、不缓冲、也不设上限**。→ 判据：**预算是"启动名额"，不是"消息条数"**；两者混算会同时算错两边。**提升层**：工具/工作流。
- **（r966A-5）合格群线程里 Discord/Slack/Telegram 会关掉共享预览与进度草稿，避免并发互相覆盖**：**这三个频道对合格的群线程禁用其共享预览与进度草稿，这样并发参与者不会互相覆盖对方的草稿**；**最终回复、分块回复与 message 工具发送仍然可用**；另外**当合格条目配置了多个参与者时，这三家频道回复以参与者名字加粗开头**，**配置的参与者数量决定是否加标签，即使提及选择、回合预算或沉默只剩一个应答者**；WhatsApp 呈现不变。→ 判据：**共享的可变态在多写者场景下要么独占、要么关掉**；留着就是互相覆盖。**提升层**：工具/工作流。
- **（r966A-6）预算状态是内存态、按频道+账号+会话+线程+根消息划定、重启不可续；顺序策略不等于流水线**：**预算状态在内存里，作用域是频道、账号、会话、线程与根入站消息**；**它不可重启续跑——Gateway 重启会丢掉活跃轮次与预算状态**；**普通入站去重仍是另一层独立保护**；**每次续跑有它自己的内部身份，不是物理入站消息的重放**；**顺序策略只改变一轮内的启动顺序，不会把该轮变成"每人能看到同轮更早回复"的流水线**。→ 判据：**不要指望重启后接着算账**；也不能靠"顺序执行"获得同轮可见性。**提升层**：模型/工具。

## r968B · 工具启动边界六条：首个调用不检查 steer · 被跳过的调用必须有配对事件与合成结果 · 并行批次永不跳过 · Send now 只停工具不 abort run · 被跳过≠有用户消息 · 撤回未被证明的超时不可重放（来源：OpenClaw 官方《Steering queue》`docs.openclaw.ai/concepts/queue-steering` 28,343 B / `86135a1fc84c`，2026-11-19 实拉，与 r350B/r353B/r353C 既有 steer 条目互补）
- **（r968B-1）assistant 消息里的 tool calls 是"已提交计划"，直到其中一个真正开始执行前，steer 都不能跳过顺序调用**：原文把边界写成六步：**① assistant 请求工具调用；② 顺序模式下 OpenClaw 不检查转向就启动第一个可执行调用——从该 assistant 消息里某个调用已经开始之后，它在每个后续调用前检查，包括异步解析、校验与 pre-execution hooks 之后；③ 运行中的调用会跑完，若其后有等待的 steer，未启动的顺序尾巴被跳过；④ 并行模式下调用一起准备并启动、没有转向检查点，等待的 steer 永不跳过并行批次；⑤ ⑥ 批次落定后在 stop hooks 或下一次模型调用前检查转向，把精确抽出的 steer 消息追加在工具结果之后、下一次 LLM 调用之前**；原文明确**校验或策略拒绝本身不算执行已开始**。→ 判据：**"已提交的计划"要执行到一个点才开始可打断**；在零执行时就取消整批，会让模型刚做的规划凭空消失。**提升层**：工具/模型。
- **（r968B-2）被跳过的调用必须收到成对的 start/end 事件与一条合成结果，按 assistant 源顺序**：**每个被跳过的调用都会收到配对的工具 start/end 事件与一条合成结果（`Skipped to process an incoming message.`），按 assistant 源顺序排列**；**该结果告诉模型这个工具并没有运行，Control UI 把该调用标为 Skipped**；这条设计的意图是**让每个被请求的工具调用都与一个结果配对，同时不在任何工具执行前丢掉刚请求的计划**。→ 判据：**跳过是"有记录的不执行"，不是"从历史里消失"**；没有配对结果的跳过会让模型以为工具还在跑。**提升层**：工具/模型。
- **（r968B-3）并行批次永不为 steer 跳过调用，转向只在批次落定后生效**：**并行模式下 OpenClaw 一起准备并启动调用，没有转向检查点——等待中的转向永远不会跳过并行批次**；**批次落定后才检查转向**。→ 判据：**并行是"全有"语义**；想要"中途改主意"就得用顺序模式，否则 steer 只能在下一批次前生效。**提升层**：模型/工具。
- **（r968B-4）Control UI 的 Send now 只中断支持的工具、不 abort 整个 run；重复点击不重注入，不可安全停止时不给入口**：**Control UI 里等待中的 steer 在其正常用户气泡下有一个小号 Send now 链接，会话写入者可以用它中断受支持的运行中工具而不中止该 run**；**每个被中断的工具会记录"用户中断了它"，随后该 steer 在那些结果之后到达下一个模型决策**；**重复点击不会重复注入消息，也不会中断后续工作**；**当运行中的工具无法安全停止、或 runtime 不支持仅中断工具时，UI 把该 steer 显示为 Steering… 而不是给出链接**；**前台本地 `exec` 会等进程清理完再投递；中断 `process` 轮询只停那次等待，它独立拥有的后台命令继续运行，工具结果会告诉模型怎么轮询或停止它；node、durable 与显式后台执行不提供这个捷径**。→ 判据：**"打断"与"终止"必须是两个动作**；把 Send now 做成 abort，会把已完成的工作和未完成的工具一起丢掉。**提升层**：工具/工作流。
- **（r968B-5）被跳过的工具不一定意味着有用户消息在等——子代理完成报告等内部更新走同一条转向边界**：**内部更新（含子代理完成报告）也使用这条转向边界，这些更新可以对聊天转写隐藏、也不出现在用户消息队列里**；原文直接说明：**因此一个被跳过的工具不一定意味着有用户消息在等待；agent 会在决定下一步调用哪些工具之前处理这条入站更新**。→ 判据：**"有工具被跳过"只能推出"有入站事件"，推不出"有人在等我回话"**；把内部更新当用户指令回，是最典型的错层。**提升层**：模型/工作流。
- **（r968B-6）只有当运行时证明"确切移除"了那条排队消息，带截止的超时才可回到 followup；否则一律不可重放**：**若调用方显式要求投递截止、且运行时能证明它在提交前移除了确切的那条排队消息，该输入会以原队列位置回到 followup 保管；已被活跃 run 接受的更晚 steer 留在原地、不重放**；**没有证明撤回的超时仍然不可重放，因为运行时可能仍会消费该输入（原生 Codex 确认超时同理）**；**拒绝日志保留 owner 的 `reason`，并在已知时给出封闭的 `runtimeReason`**：**`tool_boundary_timeout` 表示显式转写截止时仍有工具活跃；`transcript_commit_timeout` 表示没有活跃工具却缺回执**；**其他码区分 turn 结束、交接、转向已关闭、来源取消、压缩状态不可用、不支持压缩转向、不可转向 turn、缺少注入能力**。→ 判据：**重放的前提是"证明没被吃掉"，不是"我等超时了"**；按超时重放，会在运行时已消费时造成重复执行。**提升层**：工具/工作流。

## r972B2 · Swarm 编排六条：程序即编排 · collector 不通知不可 steer、结果须显式收 · 三档 group 上限与超时上限 · 每组独立泳道且每子一模型流+一 worker 隔离 · per-agent 覆盖的 true/false 语义 · 原生 sessions_spawn 与目标白名单**（来源：OpenClaw 官方《Swarm》`docs.openclaw.ai/tools/swarm` 28,978 B / `375ffcb67073`，2026-11-19 实拉）
- **（r972B2-1）Swarm 的编排就是"程序本身"：没有 graph DSL、没有独立工作流格式，用 `Promise.all`/`while`/`if` 这类普通 JS 控制流扇出与决策；一两个子用普通 `sessions_spawn`，约五个以上的同类扇出才留给 Swarm**：**Swarm 从 Code Mode 脚本编排大量子代理；它默认启用、可显式退出；用 `Promise.all`、`while`、`if` 等普通 JavaScript 控制流扇出、收结果、做决定；没有 graph DSL，也没有单独的工作流格式——程序就是编排；Swarm 给这段程序加上可等待的 collector 子、结构化结果、有界并发与进度报告**；**一两个子用普通的 `sessions_spawn` 通告式运行；把 Swarm 留给大规模并行扇出：若干相似子（约五个或更多），通常由 Code Mode 的 `agents.run` 配 `Promise.all` 驱动**。→ 判据：**别为编排再造一套 DSL**；多一层格式就多一层与真实执行脱节的可能。**提升层**：工作流。
- **（r972B2-2）collector 子（`collect: true`）不发送完成通知、不能被 steer，结果必须显式收集；要结构化结果用 `outputSchema`，要分批用 `groupId`**：**collector 子（`collect: true`）不发送完成通知、也不能被 steer；它们的结果必须被显式收集；用 `outputSchema` 取结构化结果，用 `groupId` 给一批分组**。→ 判据：**"静默子"要有配套的收集动作**；既不给通知又不收，结果就是丢了还查不到。**提升层**：工作流。
- **（r972B2-3）Swarm 的限额是三个不同量级：`maxConcurrent` 32（每组执行泳道并发、超出 FIFO 排队）、`maxChildrenPerGroup` 50（每组存活 collector）、`maxTotalPerGroup` 200（一组生命周期内可生成总数，防失控生成）；`waitTimeoutSecondsMax` 600（单次 `agents_wait` 上限，调用默认 30）；数值必须是正整数并各自有上下界**：**`maxConcurrent` 32：一个 swarm 组执行泳道内并发运行的 collector 上限，额外已接受的子按 FIFO 排队；`maxChildrenPerGroup` 50：一组内存活 collector 上限；`maxTotalPerGroup` 200：一组生命周期内可生成的 collector 总数，这是失控生成的兜底；`waitTimeoutSecondsMax` 600：单次 `agents_wait` 调用接受的最大超时，调用默认 30 秒**；**数值必须是正整数；OpenClaw 将 `maxConcurrent` 限定 1–1000、`maxChildrenPerGroup` 1–10000、`maxTotalPerGroup` 1–100000、`waitTimeoutSecondsMax` 1–86400**。→ 判据：**"并发上限"之外要有"生命周期总量"兜底**；只限并发，循环生成仍能把系统拖死。**提升层**：工具/工作流。
- **（r972B2-4）每组有自己的执行泳道，独立于父的普通子代理限额；每个运行中的子要预算"一条模型流 + 一个 Code Mode worker 隔离"；调高 `maxConcurrent` 只增加模型与 Gateway 资源占用，不抬高 group 上限**：**每组有自己的执行泳道，独立于父的普通子代理上限；每个运行中的子按一条模型流与一个 Code Mode worker 隔离来预算；提高 `maxConcurrent` 会增加模型与 Gateway 资源使用，但不会抬高 `maxChildrenPerGroup` 或 `maxTotalPerGroup`**。→ 判据：**并发数是资源账单，不是"更多免费工人"**；不按流与隔离计费，扩容就是扩容事故。**提升层**：工具/工作流。
- **（r972B2-5）per-agent 覆盖的合并语义：`agents.entries.*.tools.swarm` 合并到顶层值之上；某 agent 的 `false` 或 `{enabled:false}` 即使全局开启也关掉；`true` 或 `{enabled:true}` 即使全局关闭也开启；只写 limits 的对象继承全局启用状态，因此不会把全局 `false` 重新打开**：**可用 `agents.entries.*.tools.swarm` 为单个已配置 agent 覆盖 Swarm；per-agent 值合并到顶层设置之上；某 agent 的 `false` 或 `{ enabled: false }` 为它关闭 Swarm；`true` 或 `{ enabled: true }` 即使全局关闭也为它开启；只含 limits 的 per-agent 对象继承全局启用状态，因此不会重新开启一个全局 `false`**。→ 判据：**"只改限额"不能被读成"顺手打开开关"**；合并规则不写清，局部配置会意外改全局行为。**提升层**：工具/治理。
- **（r972B2-6）Swarm 的来宾 API 只在目录里有**原生** OpenClaw `sessions_spawn` 且执行白名单允许时出现（同名 MCP 工具不算）；`defaultAgentId` 与 per-run `agentId` 必须指向被 `subagents.allowAgents` 允许的已配置目标，未知或不允许的目标被拒而不是回退到别的 agent；启用 Swarm 从不授予工具或绕过策略**：**只有当 Code Mode 目录包含原生 OpenClaw `sessions_spawn` 工具且该运行的执行白名单允许时，Code Mode 才暴露这些全局、`API.read("agents.d.ts")` 与 Swarm 提示；同名的 MCP 工具不算数**；**`defaultAgentId` 与 per-run `agentId` 值必须命名一个被请求者 `subagents.allowAgents` 策略允许的已配置目标；OpenClaw 拒绝未知或不允许的目标，而不是回退到另一个 agent**；**启用 Swarm 从不授予工具，也不绕过策略**。→ 判据：**"同名工具"要验来源而不是验名字**；靠名字匹配，注入的假工具就能拿到编排权。**提升层**：治理/工具。

## r973A2 · 线程绑定子代理六条：thread:true 永远新开线程 · 绑定要运行时能证明会话且渠道允许 · 线程内后续消息回到绑定会话 · 允许清单默认仅请求者 · 陈旧 allowAgents 条目要清 · 归档 60 分钟 best-effort、超时不归档（来源：OpenClaw 官方《Thread-bound sub-agent sessions》`docs.openclaw.ai/tools/subagents/thread-bound-sessions` 7,176 B / `680bf16afa62`，2026-11-19 实拉）
- **（r973A2-1）`sessions_spawn` 带 `thread: true` **总是**开一个新的子线程，绝不把当前会话交给 worker；内置渠道里只有 Discord 与 Matrix 能开新线程；在会把"当前会话"绑过去的渠道（如 Telegram、iMessage、飞书、LINE），`thread: true` 被拒——改用 `mode: "run"`，结果通告回该会话**：**`sessions_spawn` 配 `thread: true` 总是开一个新的子线程；它绝不把当前会话交给 worker；能开一个的内置渠道：Discord 与 Matrix；在会改为绑定当前会话的渠道（例如 Telegram、iMessage、飞书与 LINE），`thread: true` 被拒；改用 `mode: "run"` 启动，结果会通告回该会话**。→ 判据：**"新开"与"接管当前"是两种语义，必须在同一个开关上分开**；不分开，用户会发现自己正聊着的会话被搬走。**提升层**：工具/工作流。
- **（r973A2-2）线程绑定不是谁给个头就能绑：运行时只有在能识别该会话且渠道策略允许生成时才宣告线程绑定能力；调用方自带的 MCP conversation header 不构成绑定授权；旧版本在当前会话上建的 worker 绑定被忽略——那里的消息重新路由回你的 agent，陈旧绑定按正常空闲超时过期；要故意把会话交给 ACP，用 `/acp spawn --bind here`**：**当渠道启用线程绑定时，被生成的子代理可以拿到自己的新线程；该线程里的后续用户消息继续路由到同一个子代理会话，而你生成它的那段对话仍归你的 agent**；**嵌入式与 CLI 支撑的 agent 用当前对话做线程生成；运行时只有在能识别该对话且渠道策略允许生成时才宣告线程绑定生成；调用方提供的 MCP 会话头不授权线程绑定**；**旧版本在当前会话上创建的 worker 绑定被忽略：那里的消息重新路由回你的 agent，陈旧绑定通过正常空闲超时过期**。→ 判据：**"声明能力"要先能证明上下文**；靠请求头自称，等于让调用方自授权。**提升层**：治理/工具。
- **（r973A2-3）绑定后的操作面：线程内回复与后续消息路由到绑定会话；`/session unbind` 只解绑不关 agent 会话；`/session idle` 查改空闲到期，`/session max-age` 管硬上限；`/agents` 列活跃运行与绑定状态（`binding:<id>` / `unbound` / `bindings unavailable`）**：**该线程里的回复与后续消息路由到绑定会话；用 `/session idle` 检查/更新不活动到期，用 `/session max-age` 控制硬上限；用 `/session unbind` 解绑而不关闭 agent 会话**；**`/agents` 列出活跃运行与绑定状态（`binding:<id>`、`unbound` 或 `bindings unavailable`）**。→ 判据：**"解绑"与"关会话"要能分开做**；只有一个销毁动作，用户为了换绑就得丢上下文。**提升层**：工具/工作流。
- **（r973A2-4）允许清单语义：默认只有请求者 agent；`["*"]` 表示任何已配置目标**加**请求者；设了清单但仍想让请求者用显式 `agentId` 生成自己，必须把请求者 id 也列进去；`requireAgentId` 阻止省略 `agentId` 的调用（强制显式选 profile）；被沙箱化的请求者，`sessions_spawn` 拒绝会在非沙箱运行的目标**：**允许清单是可通过显式 `agentId` 定位的已配置 agent id 列表（`["*"]` 允许任何已配置目标）；默认只有请求者 agent；若你设了列表且仍想请求者用 `agentId` 生成自己，把请求者 id 也列进去**；**阻止省略 `agentId` 的 `sessions_spawn` 调用（强制显式 profile 选择）；per-agent 覆盖 `agents.entries.*.subagents.requireAgentId`**；**若请求者会话被沙箱化，`sessions_spawn` 拒绝会以非沙箱运行的目标**。→ 判据：**白名单要写"默认值"和"自引用例外"**；不写自引用，设了清单反而把自己锁在外面。**提升层**：治理/工具。
- **（r973A2-5）发现与陈旧项：`agents_list` 给出当前允许的 agent id 及各自有效 model 与运行时元数据（可区分 OpenClaw、Codex app-server 等）；`allowAgents` 条目必须指向 `agents.entries.*` 中已配置的 id；`["*"]` 表示任何已配置目标加请求者；某 agent 配置已删但 id 仍在 allowAgents 时，spawn 拒绝该 id、`agents_list` 也不列它——用 `openclaw doctor --fix` 清理，或补一个最小配置项让它继续可生成并继承默认**：**用 `agents_list` 查看当前允许用于 `sessions_spawn` 的 agent id；响应含每个列出 agent 的有效 model 与嵌入式运行时元数据，调用方可据此区分 OpenClaw、Codex app-server 与其他已配置原生运行时**；**`allowAgents` 条目必须指向 `agents.entries.*` 中已配置的 agent id；`["*"]` 表示任何已配置目标 agent加请求者；若某 agent 配置被删但其 id 仍留在 `allowAgents`，`sessions_spawn` 拒绝该 id，`agents_list` 也省略它；运行 `openclaw doctor --fix` 清理陈旧条目，或在目标应继续可生成并继承默认时补一个最小 `agents.entries.*` 条目**。→ 判据：**"配了名字"≠"配了实体"**；清单与配置实体不校验，就会留下点不通的洞。**提升层**：工具/治理。
- **（r973A2-6）归档与清理：子代理会话在 `agents.defaults.subagents.archiveAfterMinutes`（默认 **60**）后自动归档；归档用 `sessions.delete` 并把转写重命名为 `*.deleted.*`（同目录）；`cleanup: "delete"` 在 announce 后立即归档（仍靠重命名保留转写）；自动归档是 best-effort，Gateway 重启会丢待定定时器；配置的运行超时**只停运行、不归档**，会话留到自动归档；自动归档在每个子代理深度同等适用；浏览器清理与归档清理分开——运行结束就 best-effort 关掉该会话打开的 tab/进程，即使转写/会话记录保留；新运行接管同一会话时旧运行不再声称那些 tab，已准入的清理仍按捕获的属主落定**：**子代理会话在 `archiveAfterMinutes`（默认 `60`）后自动归档；归档用 `sessions.delete` 并把转写重命名为 `*.deleted.*`（同一文件夹）；`cleanup: "delete"` 在 announce 后立即归档（仍通过重命名保留转写）；自动归档是 best-effort；Gateway 重启会丢待定定时器**；**配置的运行超时不自动归档，它们只停运行；会话保留到自动归档；自动归档在每个子代理深度同等适用**；**浏览器清理与归档清理分开：被跟踪的浏览器 tab/进程在运行结束时 best-effort 关闭，即使转写/会话记录被保留；若新运行接管同一会话，旧运行停止声称 tab 做清理；已为某 tab 准入的清理仍按该 tab 捕获的属主落定，不删除后来的注册**。→ 判据：**"超时"、"归档"、"进程清理"是三件事，别混成一个"结束"**；混在一起，要么丢转写，要么留孤儿进程。**提升层**：工作流/工具。

## r975B · 投递确认六条：模式与执行上下文分离 · 2xx 才算送达 · 目的地方拥有结果 · 已验证发送抑制重发 · 目的消失要可见 · 外发 webhook 走 SSRF 守卫（来源：OpenClaw 官方《Automation delivery》`docs.openclaw.ai/automation/cron-jobs/delivery.md` 36,507 B / `bf1068035041`，2026-11-20 实拉）
- **（r975B-1）投递模式与执行上下文是两件事**：`announce`＝发送结果并在目的地记录**已确认投递**；`webhook`＝把完成事件 POST 到 URL；`none`＝不自动产生会话结果或通知；而执行上下文独立于投递——`isolated` 从无会话历史开始、`current` 在创建会话的子运行里读有界上下文、`session:<id>` 用持久执行会话；**私有的运行转写与工具历史不拷进目的地**；持久执行会话本身就是目的地会话时，其最后一条 assistant 消息即为结果，**不再追加第二份**；目的地属于另一个 agent 时结果发出但**不入**任一 agent 的会话**。→ 判据：**"在哪儿跑"和"往哪儿发"分开设计**；把执行历史一起搬进目的地，等于把工作区泄漏到收件人。**提升层**：工作流/治理。
- **（r975B-2）确认式投递：2xx 才算送达，歧义一律记 Unknown 且不盲目重发**：主 webhook 在 **HTTP 2xx 确认后**才记投递；HTTP 拒绝记 **Not delivered**；请求可能已到达但响应丢失/超时则投递保持 **Unknown**，传输层**不重试**这次歧义发送；required delivery 在歧义时连完成状态也留未知，best-effort 则可在未声明确认送达的情况下算完成；成功但无非空 summary 的主 webhook 运行**有意跳过 POST** 并记 `deliverySuppressionReason:"empty"`，而执行错误即便没有 summary **仍然发**错误事件**。→ 判据：**三态（成功/失败/未知）比两态诚实**；把 Unknown 当失败重发，就会出现重复副作用。**提升层**：工具/治理。
- **（r975B-3）结果归目的地所有：只写一条，重试不复制，且要能进下一轮上下文**：`announce` 下接收结果的聊天**拥有**它：在频道确认投递**之后**才把结果（经过频道变换与 hook 后**实际发送的内容**）写进该会话，一条 assistant 消息，使下一轮回复能把它当上下文；结果记录其 job 与 run，**重试不重复**，且可在某轮对话进行中提交；转写写入保持有序，进行中的回合保留其回复所有权；目的地创建与路由记忆只在**确认投递后**更新，新建目的地继承源会话所需的沙箱策略**。→ 判据：**"投递成功"才产生状态**；先写库再发送，发失败就留下一条不存在于用户侧的记录。**提升层**：工作流/工具。
- **（r975B-4）幂等靠"已验证的发送"抑制，而不是靠人去记**：一次**已验证匹配**的 `message` 工具发送会**抑制自动重发**（但不抑制会话结果）；新提交的可见结果刷新目的地的 idle freshness，使闲置窗口内的回复仍保留被调度的那个问题；而**重放同一结果、静默运行、失败或不确定投递都不刷**；渠道原生载荷若无可文本投影则**不带会话条目发送并记警告**；频道确认投递但会话写入失败时，投递仍算成功、运行记"结果未加入会话"警告**。→ 判据：**幂等键要落在"已验证的那次发送"上**；没有幂等判断，重试与工具发送会各发一遍。**提升层**：工具/工作流。
- **（r975B-5）目的消失必须可见：失败要有原因、有告警、有下一步**：创建会话被删除时投递**显式失败**——运行记 not-delivered 状态与原因、Gateway 记警告、配置了失败告警目的地则通知；修复路径是**重建作业或配置显式外部目的地**；显式外部目的地遇到新会话或重置**不中断投递**（结果进该聊天当前会话）；隐式 creator-bound 投递按 key 指创建会话，改消息/切分支/`/new`/每日或闲置重置**继续投递**到该会话当前转写；取消**不打断**目的地正在进行的回合**。→ 判据：**静默丢弃是最差失败形态**；显式 not-delivered＋原因，才能让人知道该重建作业。**提升层**：工作流/治理。
- **（r975B-6）每个对外 webhook 走严格 SSRF 守卫，绕开要写"精确豁免"**：所有出站自动化 webhook 走严格 SSRF 守卫；**loopback、私网/内网、link-local 及其他特殊用途目标默认拒绝**，覆盖主投递、完成与失败目的地、失败告警 webhook；只对可信接收方按**精确 hostname 或 IP** 加 `webhookSsrfPolicy.allowedHostnames` 豁免；`dangerouslyAllowPrivateNetwork: true` **仅当**所有已配置 webhook 都可达可信私网服务时才用；不设策略即保持严格**。→ 判据：**"允许一个地址"必须写成一个地址**；用网段或通配放开，SSRF 守卫形同虚设。**提升层**：治理/工具。

## r976B · 入站路由与作用域六条：前缀只作选择提示 · DM 默认并主会话 · 外部 DM 用派生运行键 · groupScope 只改共享上下文 · 主会话路由钉住 · 守卫路径不建路由壳（来源：OpenClaw 官方《Channel routing》`docs.openclaw.ai/channels/channel-routing.md` 10,961 B / `a254ecbe1021`，2026-11-20 实拉）
- **（r976B-1）回复路由是固定规则，模型不选通道；provider 前缀只在“未定通道”时算提示**：`telegram:`/`tg:` 这类前缀只在选中通道为 `last` 或仍无法解析、且已加载插件声明了该前缀时才用于选通道；一旦调用者已显式选好通道，前缀必须与该通道一致——像“用 WhatsApp 投递到 `telegram:123`”这种跨通道组合会在插件归一化之前就失败。`channel:`/`user:`/`room:`/`thread:` 等只是所选通道语法内的种类前缀，本身不选 provider。
- **（r976B-2）DM 默认全部并进 main 会话，分桶是可选项**：默认 `session.dmScope:"main"`，所有渠道的私聊共享一个 main session；要按人/按渠道/按账号隔离就改 `per-peer`、`per-channel-peer`、`per-account-channel-peer`，binding 还能用 `bindings[].session.dmScope` 对匹配到的 peer 覆写全局值。
- **（r976B-3）DM 历史可以共享，但沙箱与工具策略必须用“派生的按账号私聊运行键”**：即使私聊转写与 main 共享，外部渠道来的私聊也走派生的 per-account direct-chat runtime key——目的是**不让渠道来源的消息被当成“本地主会话运行”**来放行。判据：共享的是上下文，不是权限面。
- **（r976B-4）`groupScope` 默认按群隔离，设成 main 只改共享上下文**：默认 `per-group` 时群=`agent:<id>:<channel>:group:<id>`、频道/房间=`...:channel:<id>`；设 `session.groupScope:"main"` 才把非私聊 peer 全并进该 agent 的主会话，也可用 binding 覆写选定房间（binding 优先于全局）。这只改共享上下文，mention gating 与回复仍用原群/原频道。
- **（r976B-5）`dmScope:"main"` 下要把主会话路由钉住，防非 owner 私聊覆写 `lastRoute`**：当 `allowFrom` 恰好有一个非通配项、该条目能归一化成该渠道的确定 sender ID、而这条入站私聊的发送者**不匹配**该 pinned owner 时，OpenClaw 仍写入站会话元数据，但**跳过**更新 main session 的 `lastRoute`。判据：共享会话不等于共享“回谁那儿”。
- **（r976B-6）守卫路径可以更新元数据，但不能“看见消息就建会话壳”；失败回执也不改路由**：插件可把入站记录标 `createIfMissing:false`，此时只更新既有会话的元数据与 `lastRoute`，**不**因为观察到一条消息就创建 route-only 会话条目。发送回执报失败/抑制/dry run 时，会话已存路由与投递转写**都不变**；确认的部分发送可以建立路由，但请求内容不会被镜像成“已完整送达”。

## r977C · 子代理投递与停止六条：积压 25 告警不重复 · 挂起 7 天到期不改成败 · 忙时二次唤醒即记失败 · 子权三态才可变更会话 · 停止有四种作用域 · 完成回合只回放已捕获策略
- **（r977C-1）投递积压到 25 才告警，且同一进程内"计数没变"不重复刷**：进程内积压数未变就不每轮扫描重复告警；计数变化且 ≥25、或恢复后再次回到该阈值，才产生新告警。**积压大小不丢弃结果、也不改变保留策略**——"投递慢"与"结果没了"是两件事。
  提升层：工作流（把告警定义为"状态跃迁"，避免噪声掩盖真正的新积压）。

- **（r977C-2）挂起投递 7 天到期只结束自动投递，不把成功执行改判为失败**：到期告警记录 run 与 session 标识、原始投递错误、挂起时刻；`required` 的父级完成若也过期，会在请求者会话留下**可见失败通知**，保证"结束投递"不静默。请求者忙时到期，结果交给之后的请求者唤醒；**若那次唤醒也没投出去，立即记为 failed，而不是继续挂起**，结果与此前"被阻塞投递"通知都保留。
  提升层：工作流（把"执行成败"与"投递成败"分成两条账，到期有明确归宿）。

- **（r977C-3）结果离开最近列表后仍可用 `/subagents info <runId>` 查"捕获结果 + 丢弃的投递状态 + 原始错误"**：排查时先看这份保留记录或子会话历史，再决定"让请求者继续"还是重派；但 `cleanup: "delete"` 与隐藏会话清理可能已删掉 run 或转写，**到期不承诺可恢复**。重派前必须先确认文件或外部动作是否已改，避免重复副作用。
  提升层：工作流（把"结果保留"与"会话清理"分开陈述，避免把 info 当永久存档）。

- **（r977C-4）子会话变更要"记录属主 + 原始世代"双证，子权只有三态**：三态是 `verified`、`legacy-unverified`、`mismatch`；缺原始 session 身份或 lifecycle revision 的 legacy 记录可在授权请求者下结算/投递/清理/恢复/停止，但 **Stop 只取消确切任务及其已注册执行，不猜当前会话或继任者**；属主未解析或世代冲突时返回 `found: true, killed: false` 加说明、**不动子工作**；批量取消要报告未解析成员并继续独立授权的兄弟；**缺失的历史身份永不回填**，未知记录可按 run id 查看但不能取代有属主的 run。
  提升层：工具/权限（把"同名 key 上的新会话"与"原执行"用世代区分，杜绝误杀）。

- **（r977C-5）停止有四种作用域，最窄的只杀一个 run**：精确 run 的 Stop 取消该 run 关联的子代理及其后代（含 Swarm collector），并阻止已选中的排队 collector 启动，但**不取消无关回合、不清会话级队列**；按 `runId` 取消排队后续只移除那一条，活动 run 与同会话其他排队继续；`/stop` 在请求者聊天里作用更宽——中止请求者会话工作、清队列、取消活动子代树；`sessions.abort` 也请求后代取消，但清排队需 `clearQueued: true`；**无 `runId` 的普通 `chat.abort` 不级联到子代**；经 `chat.send` 发的 `/stop` 只停"Gateway 收到时"的工作，之后新起的工作要自己的 Stop。取消不完整要报错并给出实际 stopped/failed 子计数，不能报成功。
  提升层：工作流（把"停什么"写成四档作用域，避免一次 Stop 误伤新工作）。

- **（r977C-6）完成回合只回放"已捕获的请求者策略"，不重新授予工具**：完成回合保留请求者会话的工具定义与目录，**由回放的策略把关调用**——被拒工具在该回合报"不可用"；若请求者本身是子代理，其继承限制仍生效。Claude CLI 后端的自动完成回合保持同一捕获策略，工具只经 **OpenClaw 策略过滤后的 MCP 面**到达 CLI，**原生 CLI 工具在该回合禁用**、每条继承 deny 仍生效；其他 CLI 后端、node 托管的 Claude CLI 会话与 settle 批次**不恢复**请求者工具；仅消息工具的回复保留其来源绑定的 `message` 授权。撤掉目标 grant 或 `allowAgents` 准入后，后续准备恢复原上限，并拒绝依赖该 grant 的保留动作（已生效的副作用不回滚）。
  提升层：工具/权限（"完成回执"是数据通道，不是权限升级通道）。

## r979B · 完成投递六条：显式免投递 · NO_REPLY 不算结果 · 投递事实去重 · waiting/consumed 状态机 · 先落稿再调模型 · 无重试阶梯但区分永久拒绝（来源：docs.openclaw.ai `tools/subagents/announce` 277,078 B / `2c67e4b32bb3`，2026-11-20 r979B 本轮实拉）
- **★"不要单独播报"是一个显式开关，不是靠模型自觉**：以 `expectsCompletionMessage: false` 派生的 run **完全跳过 completion delivery**，run registry 把它的投递记为 **not required**；子任务的完成结果**直接交给 requester**，**投递不要求子任务再生成一段播报**。→ 判据：**"它会自己汇报"不能当契约**——免播报必须由派生参数决定，注册表要留下 not required 的记录。
- **★精确 `NO_REPLY` 或空输出都填不上"缺结果"的坑**：子代理**必须返回有意义的结果或具体阻塞**；**精确的 `NO_REPLY` 响应或没有输出，不能满足缺失的子结果**，会触发**正常的 missing-answer recovery**；**保留了完成记录但没有可见结果**时，交给 requester 的是 **`(no output)`**——**多条子结果合并收集时也一样**。→ 判据：**把"沉默"当成功是投递漏洞**——空与 NO_REPLY 必须走缺答恢复，而不是静默结案。
- **★去重靠"完成记录 + 源消息投递事实"，不靠静默令牌**：**重复投递由已记录的完成事实与源消息投递事实抑制**；**子代理与内部父级复审轮不使用 silent token 去重**。→ 判据：**"发过没发过"必须可查**——去重键要落在持久记录上，而不是某次调用里的临时标记。
- **★等待态是四元组：waiting + continuation runId + blockingRunId + consumed 事实**：完成在等 requester 时，投递记录带 **`requesterDelivery.state: "waiting"`**、已分配的 **continuation `runId`**，以及**另一个 requester 轮占用邮箱时的 `blockingRunId`**；**pending handoff 没有终态的非投递处置**；transcript owner **提交输入后立刻记 `state: "consumed"` 与消费它的 run，且在 requester source 结算之前**；注册表读者**直接用这条已存事实**；**普通 requester run 结束或后续 follow-up 接管，都不会丢弃等待中的结果**。→ 判据：**"父轮结束了就作废"是丢结果的主因**——状态必须由 registry 事实推进，不由进程生命周期推断。
- **★先把子结果 commit 进 requester transcript，再调模型**：requester 的 completion turn **在调用模型之前**就把子结果提交到 requester transcript；**已提交的结果永不再派发**；若该轮随后在回答前失败（如 provider 不可用），**结果仍算已投递**：该轮在聊天里显示自己的错误，**下一轮从 transcript 读到结果**；若已回答但答复没到渠道，或该轮因记录在案的原因结束，**保留该结果**；**未确认的渠道发送在 requester 消费后仍是 ambiguous**。→ 判据：**"调用成功才算投递"会重复劳动**——落稿是投递点，模型失败不该重派子结果。
- **★没有重试阶梯、没有次数上限、没有过期，但永久拒绝要冻结**：**派发前取消、worker 超时、preparation 失效等可重试拒绝**会让 wake **保持 pending 并带最后一次错误**，sweeper 会再次唤醒；**没有 attempt limit、retry ladder 或 expiry**；**永久拒绝会扣留结果并带该错误**，结果**仍在子会话可读且不再派发**；requester 绑到**被移除的 managed worktree**属永久拒绝，**必须先显式恢复 worktree**；**移除进行中属暂时态，wake 保持 pending**；普通完成投递维持既有 frozen-result 重试策略与投递身份，**不新起 requester-settle 尝试**。→ 判据：**"无限重试"和"一次失败即终局"都错**——要按可重试/永久拒绝分类，且永久拒绝要可读可审计。
- **提升层**：工作流（完成投递状态机）/ 工具（registry 投递事实）/ 可复用 Skill（子代理结果回收契约）。触发词：expectsCompletionMessage:false、NO_REPLY、missing-answer recovery、(no output)、requesterDelivery waiting、blockingRunId、committed before model、no attempt limit、permanent refusal。

## r983B · 嵌套子代理的三处边界：spawn 时快照发送者策略、改深度上限会追溯生效、重置会取消未完成子代理
（来源：docs.openclaw.ai `tools/subagents/nesting` 254,986 B / `3ebcab79e030`，2026-11-20 r983B 本轮实拉；与 §r736C 并发 lane、§486 限额分工——那两处管"开几条 lane / 上限多少"，本条管"权限与生命周期在嵌套时的归属"）

- **（r983B-5）子代理拿到的是 spawn 那一刻的发送者策略快照**：子代理在**被创建时**捕获请求方的有效发送者策略；**无发送者的子 run 与已认证操作员续跑都保留这份快照**，即使上游策略后来变了；**新的外部通道轮次打向该子代理时才重新解析当前策略**。全局/agent/provider/沙箱/子代理限制始终叠加生效。角色与控制范围在 spawn 时写进会话元数据留痕。
- **（r983B-6）深度策略是"当前权威"，改上限会追溯改变既有会话的能力**：递归深度上限调低后，**已存在的会话会失去递归编排工具**（调高则获得）——所以"改个配置"不是只影响新任务，它当场改写老会话能做什么；改之前先想清楚在跑的会话还需不需要编排。
- **（r983B-7）原地全量重置要连带取消未完成的 native 子代理**：该会话下未完成的子代理（含已 yield 的、以及完成回调请求方与控制器不同的）都会被取消；**取消不完整时重置必须先报失败再清空对话**，让人去看剩余任务并重试；子代理转录与无关会话保留。**显式取消编排者会级联到全部后代**。→ 判据：**"重置了但子代理还在跑"是状态分裂**：清对话前先确认取消收干净，收不干净就失败退出，不要带着残留继续。**提升层**：工作流 / 可复用 Skill。
- **触发词**：subagent nesting、sender policy snapshot、senderless child、operator resume、new external channel re-resolve、role/control scope in session metadata、depth policy authoritative、retroactive tool gain/loss、in-place reset cancels children、yielded children、cancel incomplete reports failure、explicit orchestrator cancel cascades。

## r987A · 让出后的栅栏移交：停新 steering、冻结子批次、写入前重校验（来源：docs.openclaw.ai `concepts/subagent-yield-handoff` 282,152B / `edafc5cdebf9`，2026-11-20 r987A 本轮实拉；126/295 行已覆盖“让出传完成所有权不传授权”“续跑沿用 spawn 时 requester 策略”，本节点只收交接过程的编排增量；逐串命中 `An accepted yield stops new steering immediately` / `Persist yield intent, freeze the child run IDs, advance the batch generation, and clear the old requester-turn binding` / `The batch is revalidated before the write commits`）
- **★让出被接受的那一刻就停新 steering，但同一条模型响应里的工具调用要先结算**：原文 **`An accepted yield stops new steering immediately`**；**同一模型响应中的工具调用会先各自结算再结束这次执行**（每个调用保留自己的结果）；**stop、超时与权限撤销仍可在结算过程中取消这些调用**。→ 判据：**“让出”不是“立刻掐断”**——它是先关门（不再接新 steering）、再把手上这批调用结完；把让出当硬中断会留下“有调用无结果”的账。
- **★交接是一个五步事务：持久意图 → 冻结子 run id → 推进批次世代 → 清旧 requester-turn 绑定 → 保留完成结果并安排应兑付批次**：原文顺序：**persist yield intent, freeze the child run IDs, advance the batch generation, and clear the old requester-turn binding**；随后**保留已捕获的完成结果并安排欠下的批次**，并且**单个 announcement 不得另起一条竞争性续跑**（`Individual announcements must not start a competing continuation`）。→ 判据：**“谁该被恢复”由批次世代说了算，不由最后到达的通知说了算**——让每个完成通知各自去续跑，等于同一任务被复活多次。
- **★栅栏在写入提交前必须重校验，继任者拿自己的栅栏**：在把一个已让出的 requester 再准入一轮之前，恢复方会把**已结束执行的 fence 移交**给当前**持久子批次**；**批次在写入提交前重新校验**；**缺失或已被收养的批次、无关的 run fence、未完成的恢复或投递工作仍被栅栏挡住**；随后**继任者获得自己的执行 fence**，所以它完成时不会误吞后续用户输入。→ 判据：**“换人接手”要先换栅栏再放行**——只改指针不重校验，旧执行的迟到结果会写进新批次。
- **提升层**：工作流（让出/恢复事务顺序）/ 工具（批次世代与执行栅栏）/ 可复用 Skill（子代理交接检查表）。

## r992A · 子代理四契约：只有已发布可被委派 · 路由靠"何时该用我"描述 · 并行上限显式 · 行为不对先修指令（来源：docs.n8n.io `build/build-and-manage-agents.md` 18,841B / 6b36d625fe75，2026-11-20 r992A 本轮 .md 实拉；与 r736C lane 契约分工——那条管协调者三阶段与五瓶颈，本条管委派对象的准入与路由；逐串命中 `pick a published agent from your project` / `When should this agent be used?` / `maximum number of sub-agents that run in parallel` / `refine the instructions first before adding more tools`）
- **（r992A-1）委派对象必须是已发布版本，草稿不可被委派**：子代理只能从**项目里已发布的 agent** 里选——草稿再怎么改都不影响在跑的委派链。→ 判据：**委派链钉在发布快照上**；允许委派草稿等于让上游编辑随时改变下游行为。
- **（r992A-2）路由契约是一段"何时该用我"的自然语言描述**：添加子代理时必填 **"When should this agent be used?"**——主 agent 靠这段描述决定何时委派，而不是靠名字或工具清单猜。→ 判据：**委派路由的质量=触发场景描述的质量**；子代理接不到活或接错活，先改这段描述。
- **（r992A-3）子代理并行上限是显式设置项**：agent 设置里可定**同时运行的子代理最大数**。→ 判据：**扇出要有闸门**；不设上限的委派树在宽任务上会指数放大成本与限流风险。
- **（r992A-4）agent 行为不对，先精修指令再加工具**：官方排障顺序——**指令写具体（角色/语气/边界/偏好工具），行为不符先改指令，而不是先堆更多工具**。→ 判据：**工具是能力，指令是决策**；决策错了加能力只会错得更快。与 r991A 动作元数据修法互补：那条管"工具被用错"，本条管"agent 整体行为偏"。

- **提升层**：工作流（委派准入与路由）/ 工具（并行上限）。触发词：published-only sub-agent、When should this agent be used、max parallel sub-agents、instructions before tools。

## r995B · 委派两形态与路由描述、子级发布前置检查（来源：github.com/n8n-io/skills `n8n-agents-official/references/SUB_AGENTS.md` 2,699B `ec581d9bcfcb`，2026-11-20 r995B 全文实读；useWhen 0 命中；子级发布与 wb-release-maintain r567A activeVersionId 假生效增量合并——那条管单体发布字段≠服务面，本条管父级校验不遍历子级；模型路由部分按用户偏好剔除不落）
- **★saved 与 inline 是两种委派形态，useWhen 是路由提示词**：saved sub-agent=同项目另一个 Agent（自带 instructions/tools），用于**父级不该携带工具或能力的专家**；inline（无 subAgentId）=**父级的副本**，用于需要干净上下文的并行/长子任务。两形态子级都干净起步：只见 goal/context/expectedOutput，**父级要在指令里被明确告知"把子级需要的一切放 context"**。`useWhen`（≤512 字符）是父级决定委派的依据，**本质是工具 description**——要具体到业务对象（"发票/退款/账单历史类问题都委派"胜过"账单相关"）。平台约束：委派只许一层深（子级不能再委派）、并行子数 maxChildren 1–20 默认 10（与 ed r758A 四维预算同族，n8n 面只有两维）。→ 判据：**选形态先问"要不要独立工具面"**——要专家选 saved，要干净并行选 inline；useWhen 含糊=路由乱委派。**提升层**：工具（两形态/约束）/ 可复用 Skill（useWhen 写法）。
- **★子级发布是父级上线的前置条件，且校验链不查它**：Preview 跑的是**子级 draft**——测试全绿；`validate_agent` 与 `publish_agent` **都不检查子级发布状态**；生产调用未发布子级直接失败，**父级静默降级为不带子级自答**（官方 live 验证，只留错误信息不中断）。→ 判据：**"父级校验通过"不含依赖闭包**——发布检查单必须显式遍历每个 saved 子级的发布状态；验收要断言子级真被调用（trace 里有 Sub-agent 事件），不是父级答对了就算过（答对可能正是降级自答）。**提升层**：工作流（发布检查单遍历依赖）/ 可复用 Skill（降级自答识别）。

## r996A · 无状态契约双侧声明、域 schema 每调用新鲜注入（来源：github.com/n8n-io/skills `n8n-ai-nodes-official/references/CHAT_SURFACE_PATTERNS.md` 20,358B `7773e7305dce`，2026-11-20 r996A 全文实读；双侧声明/新鲜 schema 注入 0 命中；与 subagent r995B"saved/inline 两形态干净起步"增量合并——那条管形态选择与父级供上下文，本条管契约写在哪+schema 时效）
- **★子代理无状态契约要写在两侧：router 侧工具 description + callee 侧系统提示词**：子代理契约是无状态——router 把完整请求放 chatInput，无共享记忆无隐式上下文；**只写一侧不够**：router 不写会假设隐式上下文存在，callee 不写会猜。两侧都写"此工具无状态，所有相关上下文放一条消息；要建条目就把全部必填字段一次给全"。读写共享记忆的子代理=调用方无法推理其行为、不可安全重试。→ 判据：**契约的每个参与方都要在自己的提示词面看到契约**——单侧声明=另一侧按默认假设行动；与 r707B"子 agent 不继承会话上下文"分工：那条管上下文构造，本条管契约声明位置。**提升层**：工作流（双侧声明）/ 可复用 Skill（契约文案）。
- **★会漂移的域 schema 每次子代理调用时重新拉取并模板进系统提示词，不硬编码**：Notion DB 属性选项/Linear 标签/CRM 字段会在运行时演化——硬编码进子代理系统提示词的 schema 几周后腐烂，子代理开始选不存在的选项；正确形态：子代理工作流开头 Get Database 节点拉 schema → `{{ $('Get a database').first().json.properties.toJsonString() }}` 模板进系统提示词，每次调用多一次 API 调用换"永不过期"；**高频热路径改 Data Table 缓存+TTL**。低调用量聊天助手直接每次拉。→ 判据：**提示词里的外部结构默认会腐烂**——要么运行时注入要么带 TTL 缓存，硬编码=定时炸弹；与 sa r994C"硬编码日期"同族：那条管时间常量，本条管结构 schema。**提升层**：工作流（新鲜注入模式）/ 工具（TTL 缓存分层）。触发词：无状态双侧声明、router description、callee 系统提示词、隐式上下文假设、共享记忆不可重试、schema 每调用重拉、模板注入、硬编码腐烂、不存在选项、Data Table TTL、热路径缓存。

## r1051A · 每任务一个子代理 + 每任务一评，与"内联到底 + 末尾一评"是两档成本；评审要分两段且顺序固定（来源：github.com/obra/superpowers README 14,847B / `79f29f50c735`，2026-12-03 r1051A 本轮实拉真文；逐串命中 `subagent-driven-development` / `dispatches a fresh subagent per task with a review after each (most thorough)` / `implements every task inline in the current session with one fresh review of the whole branch at the end (cheapest)` / `two-stage review (spec compliance, then code quality)`）
- **★两种执行形态要显式选档，不是默认一个**：**每任务派一个全新子代理、每任务后评审一次 = 最彻底**；**全程内联、分支末尾对整个分支评审一次 = 最省**。→ 判据：**任务隔离度与评审粒度决定成本**——跨文件、互相污染风险高的走前者；同一上下文内小步快跑、改动集中走后者。混着来会出现"派了子代理却只在最后看一遍"，两头的好处都没拿到。
- **★评审要两段且顺序固定：先"符合规格"再"代码质量"**：**spec compliance → code quality**。→ 判据：**先问"做的是不是要求的那件事"，再问"做得好不好"**；顺序反了会在错误的实现上打磨质量，review 越细越浪费。子代理自评不算评审，评审必须由未参与实现的角色做。
- **提升层**：工作流（执行形态选档、评审顺序）/ 可复用 Skill（"一任务一代理一评""先合规后质量"）。触发词：subagent-driven、fresh subagent per task、review after each、inline + final review、two-stage review、spec compliance then code quality。

## r1054A · 共享一个浏览器时，隔离靠"标签绑定 + 严格钉住"，抢标签要报错不要串台（来源：agent-browser.dev/sessions 22,924B / `3115c1249cfd`，2026-12-03 r1054A 本轮 `.md` 实拉；逐串命中 `Each session remembers which tab it is bound to (by CDP target id, persisted across daemon restarts)` / `a restarted daemon reattaches to the session's own tab instead of adopting the most recently active one` / `a session whose bound tab was closed gets a tab_gone error instead of silently acting on another session's tab` / `Another session cannot take a pinned tab ... (tab_locked)`）
- **★多代理共享浏览器时，隔离单位是"标签绑定"而不是"进程"**：不各自起浏览器、共用同一 Chrome 时，每个会话按 CDP target id 记住自己的标签，**守护进程重启后重新挂回自己那个标签**，而不是接管"最近活动"的那个。→ 判据：**共享资源上的"谁在操作什么"必须持久化成显式绑定**；靠"最后活动窗口"这种隐式状态，重启/空闲回收后两个代理就会互换战场，症状是"我明明打开的是 A 站"。
- **★严格模式要"失败显式"：标签被关报 `tab_gone`，被别人占用报 `tab_locked`**：加 `--pin-tab` 后，绑定标签被关闭时直接 `tab_gone`（附 targetId、可选 lastUrl），**绝不静默转到别人的标签上执行**；钉住期间其它会话拿不走这个标签。→ 判据：**共享上下文的错误必须"停"而不是"降级"**——自动换标签看似恢复了流程，实际把 A 的点击打进了 B 的页面，是最难复盘的一类串台。恢复路径要写死：`tab new` 或从 `tab list` 重选。
- **★绑定要"粘"在会话上，不能按命令临时决定**：`--pin-tab` 按会话粘住，需显式 `--no-pin-tab` 才解除；显式 `close` 才释放钉住。→ 判据：**并发安全靠"设置生命周期长于单次调用"**；每条命令各自决定钉不钉，等于没有钉。
- **提升层**：工作流（多代理共享资源）/ 可复用 Skill（共享上下文隔离与失败显式）。触发词：tab pinning、target id、pin-tab、tab_gone、tab_locked、adopting the most recently active tab、shared Chrome。

## r1054A · 安全约束要落盘、失败关闭、且不允许被"空值"清空（来源：同上 `agent-browser.dev/sessions`；逐串命中 `The security settings (--allowed-domains, --action-policy, --confirm-actions) also survive a daemon restart` / `written before a new value takes effect, so idle expiry, a crash, a kill or an upgrade does not silently drop containment` / `An empty --allowed-domains is an error, so the filter cannot be cleared on a live session` / `If the file exists but cannot be read or parsed, or on Unix is readable by other users, the daemon refuses to start`）
- **★限制参数要独立落盘、先写后生效，跨重启存活**：`--allowed-domains` / `--action-policy` / `--confirm-actions` 存在会话 socket 旁的 **owner-only 文件**里，**新值写入成功后才生效**，所以空闲回收、崩溃、被杀、升级都不会"静默丢掉 containment"；重启后以文件为准，环境变量只在没有文件时使用。→ 判据：**"权限只在启动命令里"等于没有权限**——进程一重启就回到默认；把安全设置与普通配置分开持久化，是让限制比进程活得久的最小代价。
- **★权限文件读不了/解析失败/被他人可读 → 拒绝启动，而不是退回默认**：原文 daemon `refuses to start and names the file`。→ 判据：**安全配置的失败模式必须是"不启动"**；退回默认等于一次文件损坏就换成全开，攻击面从"配置错误"升级为"默认放行"。
- **★白名单不允许用空值在线清空，只能 close 后重置**：`An empty --allowed-domains is an error`；`--relaunch` 会保留它，`close` 才移除。→ 判据：**"清空=全开"这种语义要在入口拦住**——否则一条误传的空参数就把围栏拆了；要放开必须走显式的、可审计的重建路径。
- **提升层**：工具（安全设置持久化）/ 治理（失败关闭与降级边界）。触发词：survive daemon restart、owner-only file、written before it takes effect、empty allowed-domains is an error、refuses to start、containment never widened。

## r1057C · 给模型的工具面要按"能不能读出凭据"裁剪：默认不挂 cookie/state 命令（来源：agent-browser.dev/eve 3,216B / `447519a339cb`，2026-12-03 r1057C 本轮 `.md` 实拉；逐串命中 `Cookie, storage, and saved-auth-state commands are intentionally not exposed by the extension because they can reveal credential material to the model` / `allowedDomains restricts navigation and subresources` / `contentBoundaries wraps page output in boundary markers` / `maxOutputChars truncates large page output` / `The tools run agent-browser inside the agent sandbox, so the browser process, downloads, screenshots, and state stay out of the Next.js runtime` / `install them in the eve sandbox template so sessions start warm`）
- **★工具面裁剪要按"能力会不会把凭据送进上下文"，不是按"用不用得上"**：eve 扩展**故意不暴露** cookie、storage、saved-auth-state 命令，理由是它们会把凭据材料直接暴露给模型。→ 判据：**"模型能调用"就等于"模型能看到返回"**；只靠提示词写"不要读 cookie"是软约束，不挂这个工具才是硬约束。
- **★挂在沙箱里的浏览器，进程/下载/截图/状态都不进宿主运行时**：工具在 agent sandbox 内跑 `agent-browser`，只把结果回传。→ 判据：**把"能执行"与"能接触宿主文件系统"分开**；子代理需要浏览时，优先给它一个隔离执行面，而不是宿主浏览器。
- **★挂载参数就是它的治理面**：`allowedDomains` 同时约束导航与子资源、`contentBoundaries` 给页面输出加边界标记、`maxOutputChars` 截断大输出、`inlineScreenshots` 决定截图是否内联。→ 判据：**给子代理配浏览器时，这四项要显式写死**；默认值不写，等于把边界交给调用方临场决定。
- **★预装优于首用安装**：生产环境应在 sandbox 模板里预装浏览器与依赖，让会话"开即热"；首用安装只适合开发。→ 判据：**把安装耗时从任务路径里挪出去**，否则首个任务的成功率会被网络与编译时间决定。
- **提升层**：可复用 Skill（子代理工具面治理）/ 工作流（沙箱浏览器挂载）。触发词：intentionally not exposed、credential material to the model、allowedDomains、contentBoundaries、maxOutputChars、sandbox template warm、browser outside runtime、credential.resolve、browser.launch、launch.mutate、plugin run 仅自定义、confirm-actions plugin:name:capability。

## r1058C · 插件能力要按"能力类型走专用命令路径"，通用入口只留给自定义能力（来源：agent-browser.dev/security 23,788B / `20e4cfe4ac9f`，2026-12-03 r1058C 本轮 `.md` 实拉；逐串命中 `Credential plugins receive credential.resolve` / `Browser provider plugins receive browser.launch` / `Launch mutator plugins receive launch.mutate` / `Generic command plugins receive the request type passed to plugin run` / `plugin run is for command.run and custom capabilities` / `Core capabilities and protocol request types use their dedicated command paths so credential, browser-provider, and launch-mutator access stays inside the normal policy gates` / `--confirm-actions plugin:vault:credential.read`）
- **★能力面按类型分四档，各有专用入口**：凭据 `credential.resolve`、浏览器 provider `browser.launch`、启动改写 `launch.mutate`、通用命令 `command.run`/自定义。前三类**必须走专用命令路径**（`auth login --credential-provider`、`--provider`、启动选项），不能从通用入口进。→ 判据：**"一个万能 `plugin run`"会把凭据/启动改写这类高权能力绕开策略门**；高权能力要有专属动词，审计才有意义。
- **★每档能力都能单独挂确认门**：`--confirm-actions plugin:<name>:<capability>`，例如 `plugin:vault:credential.read`、`plugin:cloud-browser:browser.provider`、`plugin:stealth:launch.mutate`。→ 判据：**授权粒度是"能力"不是"插件"**——同一个插件里的读凭据与解验证码要有不同门槛，别一键全放行。
- **★通用入口只服务 `command.run` 与自定义能力**：核心能力与协议请求类型走各自命令，因此凭据、provider、启动改写始终落在正常策略门内。→ 判据：**给子代理/插件授权前先问"它需要哪一档能力"**，能只给 `command.run` 就不要给 `credential.read`。
- **提升层**：可复用 Skill（插件能力授权矩阵）/ 工具（确认门语法）。触发词：credential.resolve、browser.launch、launch.mutate、command.run、plugin run only for custom、dedicated command paths、confirm-actions plugin:name:capability、policy gates。

## r1064A · 编排者的输出是"任务"不是"改动"：planner 只发包、只读 handoff，兄弟之间不通信（来源：github.com/cursor/plugins `orchestrate/skills/orchestrate/SKILL.md` 4,220B / `a56718f3acf4`，2026-12-03 r1064A 实拉真文；逐串命中 `Planners own scopes and publish tasks. They do no coding.` / `If a planner feels the urge to code, it publishes a task for a worker instead.` / `Planners don't know who picks up their tasks.` / `Workers are isolated. One task, one clone of the repo, no channel to any other agent. One handoff when done.` / `Propagation, not synchronization. No cross-talk between siblings. No shared state between levels. Each level sees only its children's handoffs.`）
- **★planner 的三件事只有三件：写 plan、读 handoff、决定下一步**；编辑文件、跑 `git merge`、就地解冲突**都不是 planner 的活**——想动手时改发一个 worker 任务。→ 判据：**编排者一旦自己改文件，作用域就同时是"全局计划"和"局部实现"，两层状态互相污染**；"我顺手改了"是多 agent 结构里最难查的一类失败。
- **★planner 不知道谁接包**：任务由脚本路由给某个云代理，planner 的心智模型停在"任务"层，不绑具体执行者。→ 判据：**编排层引用具体 agent 名，等于把并行度写死**；换人/扩缩容都要改计划。
- **★worker 是一个任务、一份 clone、零横向通道、完成只交一次 handoff**；兄弟之间不通信，层级之间不共享状态，**每层只见自己子节点的 handoff**（propagation, not synchronization）。→ 判据：**"让兄弟互相对齐"看起来省事，实际把 N 个隔离单元耦合成一个隐式共享状态的分布式系统**；交接往上走、不横着走，失败才能定位到具体一层。
- **提升层**：工作流（编排职责边界）/ 可复用 Skill（handoff 拓扑）。触发词：planners publish tasks、do no coding、publishes a task for a worker、planners don't know who picks up、workers are isolated、one clone、no channel、one handoff、propagation not synchronization、no cross-talk between siblings。

## r1066C · 实现子代理一律"各自 worktree + 基于集成分支 + 报工前先并回集成分支最新"（来源：raw.githubusercontent.com/mattpocock/skills/main/skills/engineering/implement-spec/SKILL.md 2,835B `1993a473cec4`，2026-12-04 r1066C 一手 raw 实拉；逐串命中 `each in its own worktree on its own branch` / `confirms its worktree is based on the integration branch before starting, and resets onto it if not` / `merges the integration branch tip into its own branch before reporting done` / `Once an **implementer subagent** completes, merge its work to the integration branch with a **merger subagent**` / `open a draft PR after the first merge in step 5 (a branch with no commits ahead of main can't open one)`）
- **★开工前先自检基座**：确认自己的 worktree 基于集成分支，不是就 reset 过去。→ 判据：**从 main 拉出来的实现分支**，越晚发现越贵；这条自检要在写第一行代码之前做。
- **★报工前先把集成分支最新并入自己的分支**：冲突在自己的分支解决，不留给合并者。→ 判据：**"我这边绿了"不等于"合进去绿"**；把并线动作放在报工前，合并阶段才只剩判断没有返工。
- **★合并由独立 merger 子代理做**，实现者不自合。→ 判据：**自己合自己的 PR**，等于取消了一次独立检查；合并者的价值是"以集成分支视角"看这份改动。
- **★draft PR 只能在第一次合并之后开**：没有领先 main 的提交就开不出 PR。→ 判据：**顺序错会得到一个空 PR**，看起来像流程走完了，实际什么都没提。
- **提升层**：工具（worktree/分支流程）/ 工作流（并行实现的合并纪律）。触发词：own worktree、based on the integration branch、reset onto it、merge the tip before reporting、merger subagent、draft PR after first merge。

## r1066C · 子代理之间"少说话、多给指针"：探索笔记写到仓库外，供所有后续子代理复用（来源：同上 `implement-spec/SKILL.md`；逐串命中 `Start every subagent with a fresh context window.` / `Communication to and from subagents should be sparse.` / `Communicate primarily through **context pointers**: to the spec, tickets, research notes, and previous commits. Don't duplicate information already available via pointers.` / `it should save its markdown notes in a directory outside the repo, accessible by all future subagents` / `This lets **implementer subagents** focus on implementation rather than exploration.`）
- **★子代理通信默认走指针**（spec / 票 / 研究笔记 / 历史提交的路径或 id），不复述指针已能取到的内容。→ 判据：**在派发消息里粘贴一遍规格**，等于用主上下文预算买了一份会过期的副本。
- **★探索与实现分家**：探索子代理把笔记写到**仓库外**的共享目录，后续所有实现子代理都读得到。→ 判据：**笔记写在仓库里**会污染 diff、被误提交；**只写在自己 worktree 里**则别的子代理读不到，等于没探索。
- **★每个子代理都从新鲜上下文开始**，不继承上一个子代理的对话。→ 判据：**把上一轮的推理过程传下去**，会让错误假设沿着链条复利；传结论与指针即可。
- **提升层**：工作流（多子代理协作）/ 工具（共享笔记落点）。触发词：fresh context window、sparse communication、context pointers、don't duplicate、notes outside the repo、exploration subagent。

## r1071B · 大变更集按"相关文件"打包分治，规则按文件特征匹配（来源：GitHub `alibaba/open-code-review` README 16,884B / `06935a1b62e9`，2026-12-04 r1071B 实拉；逐串命中 `Smart file bundling` / `message_en.properties and message_zh.properties are bundled together` / `Each bundle runs as a sub-agent with isolated context` / `divide-and-conquer strategy that stays stable on very large changesets` / `Fine-grained rule matching` / `template-engine-based rule matching is more stable and predictable` / `coverage requirements`）
- **★按"必须一起看"的文件打包，一包一个子代理、上下文隔离**：同一语义单元的多文件（如 `message_en.properties` 与 `message_zh.properties`、接口与实现、迁移与回滚脚本）归入同一评审单元；每包独立上下文，包间可并发。→ 判据：**按目录或按文件数平均切，会把"必须对照才能判断"的一对拆到两个代理**——各自都看不到对方的约束，结论必然片面；按语义打包才让分治在超大变更集上仍然稳定。**提升层**：工作流（任务切分）/ 工具（子代理并发）。
- **★规则按文件特征做模板匹配，不做"一段通用话术打天下"**：先按路径/语言/文件类型解析出适用规则集，再交给模型；规则命中在源头降噪，比自然语言泛泛嘱咐更稳定可预测。→ 判据：**"注意安全、注意性能"这类通稿会同时抬高噪声与漏检**——把规则绑定到文件特征，模型注意力才落在真正适用的条款上。**提升层**：工作流（规则路由）/ 可复用 Skill（规则模板）。
- **★分治必须配覆盖率下限与可续跑**：报告声明覆盖了哪些包、哪些被跳过；中断后可按区间/提交续跑，而不是从头再来。→ 判据：**没有覆盖率声明的"评审通过"只是抽样通过**；不能续跑的长任务，一次超时就等于全部作废。**提升层**：工作流（覆盖率/续跑）。
- **提升层**：工作流（语义打包、覆盖率、续跑）/ 可复用 Skill（规则模板）/ 工具（并发子代理）。触发词：smart file bundling、isolated context per bundle、i18n pair、rule matching by file traits、coverage requirements、resume review。

## r1072C · 双评审并行：同 scope 同上下文、重叠加权、分歧自裁、只报统一结论（来源：GitHub `cursor/plugins`·`thermos/skills/thermos/SKILL.md` 1,532B / `c272effc404b`（经 README 27,676B `973c559ce126` 定位），2026-12-04 r1072C 实拉；逐串命中 `Launch both thermo-nuclear review subagents in parallel` / `Gather the diff and any file/context excerpts needed for reviewers to evaluate the change without guessing` / `Pass each subagent the same scoped diff/file context` / `return prioritized findings with file references and evidence` / `findings first, deduplicated across reviewers` / `Weight overlapping findings more heavily` / `resolve disagreements with your own judgment` / `do not restate them wholesale. Surface the unified verdict`）
- **★两个评审员是两副镜头，不是一个评审跑两遍**：同一份改动分给两个独立子代理，各自负责**不同失败族**（例：缺陷/安全/dev-ex 回归 vs 可维护性/结构/文件膨胀/抽象腐化），同一条消息里并行启动，各回一份带文件位置与证据的**分级**清单。→ 判据：**并行要先分镜头**——两个同 prompt 的评审只会产出两份高度重叠的意见，等于花两倍成本买一份结论。**提升层**：工作流（评审编排）/ 可复用 Skill（评审镜头清单）。
- **★发出去之前先把上下文取齐，评审员不许靠猜**：分发前收集完整 diff 与必要的文件片段，把**同一份 scope 与同一份上下文**交给每个评审员；让他们评价"改动本身"，而不是评价"自己想象出来的调用方"。→ 判据：**评审质量的上限由分发时的上下文完整度决定**——缺上下文的评审会给出"看起来没问题"或"这里可能有问题"，两种都不可执行。**提升层**：工作流（上下文装配）/ 工具（diff 与片段抽取）。
- **★合并规则：发现优先、跨评审去重、重叠者加权、分歧自裁、只报统一结论**：先把所有 finding 按严重度排出，**两个评审都指到的问题加权上调**；两者结论冲突时由主代理按证据自行裁定（不投票、不并列）；子报告已给用户看过的，不再整段复述，只给统一判定、最高信号项与仍未确定的部分。→ 判据：**"两份报告都在这"不是结论**——合议的价值在于收敛；重叠即更强的证据，冲突必须有裁决人。**提升层**：工作流（结论收敛）/ 模型（证据权衡）。
- **提升层**：工作流（双镜头并行 + 合并规则）/ 模型（分歧裁决）/ 可复用 Skill（finding 格式）。触发词：thermo review、two lenses、same scoped diff、without guessing、prioritized findings with evidence、deduplicated、weight overlapping findings、resolve disagreements、unified verdict。

## r1085A · 递归子规划器 · 无"完成态"的持续运动 · 用脚本+JSON 状态锚住长循环（来源：GitHub `cursor/plugins`·`orchestrate/skills/orchestrate/SKILL.md` 4,220B `a56718f3acf4`，2026-12-05 r1085A 重拉真文；与 r1064A 同源分工——那轮取"planner 只发包/不绑执行者/worker 隔离/只传播不同步"，本条取该文档剩下三条未被覆盖的机制：`Subplanners are recursive planners` / `No "finished" state until the planner decides to stop publishing` / `Long-running agent loops drift; a script with a JSON state file keeps its footing`）
- **★子规划器是"递归的规划器"，不是更小的 worker**：父规划器发布一条"subplan this slice"任务，子规划器**完整拥有该切片**（自己再拆任务、再读 handoff），最后向上交一份**聚合后的 handoff**。→ 判据：**切片大到一层拆不完时，要递归"规划"而不是继续拆"执行"**——把切片交给一个 worker 会让它同时承担拆解与实现，两层状态再次混在一起；递归的边界是"这个切片能否由一次规划闭环"。
- **★没有"完成"状态：规划器以为结束时仍可能收到迟到 handoff 并重规划，直到它决定不再发布任务**：原文 `Continuous motion via handoffs`——**终态不是"我做完了"，而是"没有可发布的任务了"**。→ 判据：**长任务的收尾判据要写成"队列空 + 无在途 handoff"**，不能写成"主规划器认为自己完成"；提前宣布完成，会让迟到结果无处落地（这正是"最后一条子任务的结果丢了"的机制成因）。
- **★长跑 agent 循环必然漂移，用"脚本执行 + JSON 状态文件"给循环一个立足点**：原文——spawn/wait/handoff 的循环写在 `scripts/cli.ts` 里，**planner 写 `plan.json`、脚本执行它、planner 再读 handoff 决定下一步**；理由直白：`Long-running agent loops drift`。→ 判据：**循环的"记忆"要落在可被程序读写的状态文件里，不落在模型的对话上下文里**——上下文会被压缩、会被新信息污染，而 `plan.json` 每次都能被重新读出来；"规划"与"执行"分离，重跑才可复现。
- **提升层**：工作流（递归编排与收尾判据）/ 工具（脚本+状态文件的循环锚点）。触发词：subplanner、递归规划器、subplan this slice、聚合 handoff、no finished state、continuous motion、迟到 handoff 重规划、队列空加无在途、long-running loops drift、plan.json、脚本执行循环、状态文件当记忆。

## r1085B · 顾问模式的四个检查点与咨询预算 · 卡住与 workaround 是同一个信号 · 只读裁决 · 跨会话状态重绑（来源：GitHub `cursor/plugins`·`advisor/skills/advisor/SKILL.md` 10,320B `e34d52a0f994`，2026-12-05 r1085B 实拉；逐串命中 `Consult a stronger (or different) model at key checkpoints` / `before major decisions, when stuck on an error, and before declaring a task done` / `It does not edit files` / `You still do the work and make the final call` / `Never enable it on your own` / `The same error or failing test after two genuine fix attempts` / `about to reach for a workaround: a retry loop, a sleep, a broad try/except, skipping a test, or disabling a check` / `One consult covers the plan; do not re-consult per file` / `more than about four times in one task, the task should probably be split` / `never resume an advisor_agent_id you did not save yourself` / `delete .cursor/advisor/pending and .cursor/advisor/last-response.txt`）
- **★咨询只发生在四个检查点，且每个检查点有预算**：① 重大决策前（在架构/方案间选择；难逆或爆炸半径宽——schema 或数据迁移、删改模块、公开 API 或配置格式变更、依赖替换、认证与支付等安全敏感代码；或歧义到会实质改变工作）——**先有具体计划与选项再问，不给"我还没搞懂问题"就问**，一次咨询覆盖整个计划、**不按文件重复问**；② 卡住时；③ 宣布完成前（改过逻辑或动过几个以上文件的才问，并附"我验了什么、怎么验的"；错别字/注释/一行配置跳过并一行说明）；④ 用户明确要求。原文另给上限：一次任务**超过约 4 次**说明任务该拆或该问用户。→ 判据：**咨询是稀缺资源，预算本身就是拆分信号**——把"问了 5 次"读成"这个任务粒度错了"，而不是继续加问。
- **★"卡住"要可操作定义，且"准备上 workaround"就是同一个信号**：原文把卡住写成 `the same error or failing test after two genuine fix attempts`（**两次真修复**，不是两次重跑）、`behavior you cannot explain from the code`，以及 `about to reach for a workaround: a retry loop, a sleep, a broad try/except, skipping a test, or disabling a check`。→ 判据：**把"我准备绕过去"当作"我还没理解"的证据**——retry/sleep/宽捕获/跳过测试/关检查这些手段会把不确定性固化进代码，所以它们是**咨询触发点**而不是候选解法；"两次"必须限定为真修复（改了根因假设），同一改法重跑不算。
- **★顾问只读、只给裁决；执行者保留写入权与最终决定权，且不得自行启用**：原文 `It does not edit files` / `You still do the work and make the final call` / `Never enable it on your own`。→ 判据：**判断权与写入权分离**——让"更强模型"直接改文件会变成双写（谁的改动算数、冲突谁裁都没定义），verdict 是**输入**不是命令；是否开启这种模式属于用户决定，agent 不能自己给自己加一个上级。
- **★持久化的"模式状态"必须按会话重绑并清派生残留**：状态在 `.cursor/advisor/state.json`（`enabled`/`model`/`nudge`/`advisor_agent_id`/`conversation_id`/`transcript_path`/`consults`/`last_consult_at`）；接管时原文要求**整体重写**而不是沿用——因为 `You cannot see which conversation an existing file belongs to`，并且要 `delete .cursor/advisor/pending and .cursor/advisor/last-response.txt`，否则别的会话留下的标记会在这里触发回合末提醒；`never resume an advisor_agent_id you did not save yourself`，非本会话的 transcript 不得共享（写 `not available`）。→ 判据：**跨会话残留同时是隐私泄漏与误触发两种故障**——状态文件必须带归属字段，接管时重置派生字段（conversation/transcript/计数/标记文件），只保留用户级配置（model/nudge）；日志可留、标记必删。
- **提升层**：工作流（咨询检查点与预算）/ 工具（只读裁决接口与状态文件归属）/ 可复用 Skill（顾问模式启用与清理流程）。触发词：advisor、key checkpoints、before major decisions、when stuck、before declaring done、does not edit files、make the final call、never enable on your own、two genuine fix attempts、about to reach for a workaround、retry loop sleep broad try except、one consult covers the plan、do not re-consult per file、four times task should be split、state.json re-bind、pending、last-response.txt、never resume an advisor_agent_id、transcript not available。

## r1086A · 群轮预算是"轮次×参与者次数"双闸：首轮计入、并行前占槽、内存态重启即失（来源：docs.openclaw.ai `channels/bot-loop-protection` 255,335B `4a68bc909c9f`，2026-12-05 r1086A 本轮重新实拉；逐串命中 `at most 4 rounds and 32 participant turns` / `maxRounds includes the initial round` / `maxTurns counts agent runs started, with slots reserved before parallel launch` / `scoped to the channel, account, conversation, thread, and root message, and cannot resume after a Gateway restart` / `Internal continuations have distinct identities so ordinary inbound dedupe does not suppress them`）
- **★多 agent 同答一条消息要双预算**：一条入站消息触发的群轮，限定**最多 4 轮、32 个参与者回合**；`maxRounds`**含首轮**（不是"首轮免费再给 4 轮"），`maxTurns` 数的是**实际启动的 agent run**。→ 判据：**只限轮数不限 run 数，一轮里扇出十个 agent 照样爆炸**；两个上限都要设，且首轮计入总账。
- **★并行前先占槽，否则并发把预算打穿**：槽位在并行启动**之前**预留；任一参与者触限、全部通过、或取消，都会停止后续回合。→ 判据：**先检查后启动之间存在竞态**——十个并行任务各自"读预算时还有余量"，就会一起放行。
- **★预算按作用域分桶，且是内存态、重启即失**：作用域是 channel + account + conversation + thread + 根消息；这份内存预算**Gateway 重启后不能续**，所以它只是"防当下刷屏"，不是持久配额；需要跨重启的限流要落到持久层并对账。→ 判据：**不要向用户承诺"这个群每天最多 N 次"**——重启后计数归零；持久配额与瞬时护栏是两套东西。
- **★按 turn 计费不按消息计**：一个参与者回合可能因分片、预览、消息工具发出多条物理消息，协调器不计这些条数。→ 判据：**用"agent run 数"当预算单位**；用消息条数计，长回复会被当成多次参与。
- **★内部续跑要有独立身份，但不能改传输层阈值**：内部 continuation 用独立身份，避免被普通入站去重误吞；它不改变平台侧 bot 配对护栏的阈值，也不替代渠道准入策略。→ 判据：**"内部续跑"是旁路不是豁免**——绕过自己去重可以，绕过对外防环不行。
- **提升层**：工作流（群聊多 agent 扇出上限）/ 工具（轮次与槽位参数）/ 可复用 Skill（多 agent 同答的预算清单）。触发词：maxRounds、maxTurns、4 rounds 32 turns、slots reserved before parallel launch、in-memory budget、cannot resume after restart、continuation identity、participant turn。

## r1087A · 编排树的三条硬规矩：合并也是任务、默认配验证者、量化声明必须能复跑（来源：GitHub `cursor/plugins`·`orchestrate/skills/orchestrate/references/planner.md`（SHA `d8ea8fe616daee83e4f028c91b485567cbefad5f`）+ 同目录 `SKILL.md`（SHA `ff7fc8e3abea9f917b16090a374bf7b86130c4a7`），2026-12-05 r1087A 经 GitHub connector 实拉；逐串命中 `Merges are tasks` / `Default to verifiers` / `Add measurements[] for quantitative claims` / `Keep fan-in small` / `Set it to false when those artifacts should stay local` / `Exit code 100 means a planned checkpoint restart`）
- **★合并本身就是任务，planner 不许亲自 merge**：把"合哪几个分支、冲突时按什么意图解、合完怎么验"写成一个 worker 的 `scopedGoal` 发出去；planner 的职责只有写计划、读 handoff、决定下一步。→ 判据：**planner 一旦开始编辑文件，就没人站在全局看这棵树**；而且手工 merge 不进任务账本，失败后无法定位是哪一层的问题。
- **★默认给每个执行任务配验证者，验收配方由目标任务继承**：`type: "verifier"` + `verifies: "<目标任务名>"`，具体检查写进 `verify`；worker 把它当"要做到的行为"，verifier 从目标继承同一份配方。→ 判据：**worker 自证等于自评**；同一份验收标准被"做的人"和"查的人"分别读取，才叫两道。
- **★量化声明必须带可复跑命令，交接后在新分支上重跑并记录漂移**：`measurements[]` 放命令，脚本在 worker 分支上执行，与 handoff 里报的数字对比落账。→ 判据：**"性能提升 30%"没有命令就是叙事**；漂移本身也是信息——说明这次改动不稳定或环境不一致。
- **★默认少而宽，别把任务切碎**：一个 worker 能装多文件、多步重构、完整"复现→修→测"循环；每次 spawn 都有真实的协调成本（运行时长、通知噪音、planner 自己的注意力）。只有切片真正独立、或存在真实写冲突风险时才拆细；fan-in 太大先发一个聚合 worker；兄弟任务路径重叠时显式列禁止路径。→ 判据：**并行度不是越高越好，扇入的宽度就是 planner 的认知负担**。
- **★Andon 是全局暂停阀，不是抱怨渠道**：只在"继续 spawn 会产出垃圾"时拉——上游输出坏、验收标准已破、认证/基础设施不可恢复；某个任务自己卡住，写进它自己的 handoff。拉起时理由（≤500 字）写进 state 并经 git 传给子节点，子节点读缓存的原因，不必各自去查通知渠道。→ 判据：**动不动全局暂停，等于把局部噪音升级成全员停工**；而理由只存在聊天里，子节点就只知道"停了"不知道"为什么停"。
- **★退出码 100 是计划内检查点，不是失败**：脚本先提交 state 与 handoffs 再以 100 退出，原命令重跑即可续；`run` 不要 detach——它是状态、交接、重试队列的心跳，退出后要 `tree` 看一眼再决定是否再跑。→ 判据：**把 checkpoint 当崩溃重试，会把已完成的交接当垃圾重放**。
- **提升层**：工作流（编排树的职责边界与暂停语义）/ 可复用 Skill（任务卡模板：scopedGoal + pathsAllowed + acceptance + verify + measurements）。触发词：merges are tasks、default to verifiers、verify recipe inherits、measurements rerun、drift、keep fan-in small、pathsAllowed、Andon、exit 100 checkpoint、do not detach run。

## r1091C · 评审必须换上下文换代理：执行者不自审，spawn 只带该站工具与会话模型
> 来源：同上 agent-rails README（2026-12-05 r1091C 实拉，逐串命中 `review: spawn("review", { tools: ["read", "grep"] })` / `starts a fresh agent with its own context and only the tools you give it` / `spawn runs claude -p with only the station's tools, no settings and no MCP servers, on the session's model` / `A station cannot switch the model` / `A skill ... review its own work` 与 rail 的 `a fresh agent` 对照）

- **★"审自己的活"不是评审，是复述：评审站必须起全新上下文的新代理，且只给它该站需要的工具**：原文把技能与 rail 的差别列成一行——技能里是 `review its own work`，rail 里是 `starts a fresh agent with its own context and only the tools you give it`（示例评审站只给 `read` + `grep`）。→ 判据：**同一个上下文里的"我再检查一遍"会继承自己刚形成的结论**——评审要有独立起点（新会话/新代理）、独立输入（diff 或产物，不是作者的推理过程）、受限工具（只读，避免边审边改把证据改掉）。**提升层**：工作流（评审隔离）/ 可复用 Skill（评审站模板）。
- **★被 spawn 的代理只继承会话模型与最小配置：不带 settings、不带 MCP，站内不得换模型**：原文 `spawn runs claude -p with only the station's tools, no settings and no MCP servers, on the session's model`、`A station cannot switch the model`。→ 判据：**评审结果要可比，先把变量钉住**——同一批任务里换模型/换插件/换 MCP，评审差异就分不清是产物问题还是评审环境问题；"这一站想用更强的模型"应上移到编排层决定，而不是藏在某个站里。**提升层**：工作流（可复现评审）/ 工具（子代理启动参数）。
- **提升层**：工作流 / 可复用 Skill / 工具。触发词：评审换上下文、执行者不自审、fresh agent、只给只读工具、spawn 不带 settings/MCP、站内不换模型、评审变量钉定。

## r1094B · 角色是技能集、决策上行看板、进展边做边报（来源：raw.githubusercontent.com/skillcdn/skills/main/README.md 34,200B `a8f6f2c8c154`，2026-12-05 r1094B 一手 raw 实拉；逐串命中 `A role is a set of skills.` / `The skill's stops are the board's decisions.` / `raises a decision to the person who can make it and goes on with other work until it is answered` / `Nothing is spent, posted or deployed in passing.` / `takes it, reports as it goes, hands in what it made` / `with a name, a role and a manager`）
- **★角色＝一组技能，不是一段人设提示词**：市场岗=广告+广告调研+图文链，开发岗=建站+部署+支付+后台。→ 判据：**用"他会什么"定义角色，比用"你是一位资深……"定义可靠**——人设不带来能力，技能集才带来可执行的步骤与验收；换人时换的是技能集，不是改语气。→ **提升层**：工作流（编排）/ 可复用 Skill。
- **★技能里"必须人决定"的停点，就是看板上的一条决策项：抬给能决定的人，然后继续做不依赖它的其他工作**：`raises a decision to the person who can make it and goes on with other work until it is answered`，且 `Nothing is spent, posted or deployed in passing.`。→ 判据：**等人不等于停工，也不等于可以顺手代决**——把"待你决定"显式挂在看板上（谁、决定什么、卡住哪条），同时推进别的线；花钱/发布/发消息这类出站动作绝不"顺手"完成。→ **提升层**：工作流（异步协作）。
- **★进展要边做边报，交付时交"成品 + 过程记录"，不是最后一次性汇报**：`takes it, reports as it goes, hands in what it made`。→ 判据：**只在结尾汇报，等于中途没人能纠偏**；`as it goes` 的记录同时是复盘与审计材料。→ **提升层**：工作流。
- **提升层**：工作流 / 可复用 Skill。触发词：角色是技能集、看板决策项、抬给能决定的人、继续做别的、不顺手花钱发布、边做边报、交成品加过程。

## r733A · 级联错误、自包含任务书与预算相乘（来源：2026-11-11 r733A 本轮独立实拉，≥2 独立域一手交叉）
> 模块：OI｜二轮深化第 4 批｜本轮定位：OI 3703B/7 条（全库最薄）· DI 3886B/6 条 · AI 3926B/6 条 · PDI 4116B/6 条

### r733A-1 ★编排失败是分布式系统故障，错误必须上浮且在交接边界做输出校验

Microsoft 官方逐字把多智能体编排归入 "classical distributed systems problems such as node failures, network partitions, message loss, and cascading errors"，并给出两条硬动作："Validate agent output before you pass it to the next agent"、"Surface errors instead of hiding them, so downstream agents and orchestrator logic can respond appropriately"；原因逐字 "Low-confidence, malformed, or off-topic responses can cascade through a pipeline"，接收方应 "retry, request clarification, or halt the workflow to avoid bad input propagation"。判据：① 子 agent 结果进入下一跳之前必须有质量门（重试 / 请求澄清 / 中止三态），"看起来合理"不构成验收证据；② 错误不允许被中间层吞掉——隐藏错误等于让下游在脏输入上继续推理；③ 输出非确定性 ⇒ 验收用 "scoring rubrics or language-model-as-judge evaluations rather than exact-match assertions"，逐字精确匹配断言是错误验收方式；④ 隔离还须带 "Security trimming must be implemented in every agent in the pattern"——每个 agent 各自裁权限，不能指望编排器统一裁剪一次。与 r728A「完成投递积压 / 静默关停」分工：那条管结果交付与关停语义，本条管内容污染与故障传播。

### r733A-2 ★子 agent 缺信息是任务书漏字段，不是上下文给少了；会话键复用会覆盖编排器 persona

WSO2 官方逐字："By default a sub-agent is isolated: it receives only the task the orchestrator composes in its tool call, and runs in a fresh session"；"the trade-off is that results depend entirely on the orchestrator writing self-contained subtask specifications, which is also the pattern's main failure mode"；"Because the sub-agent cannot see the conversation, anything it needs must be in the task description"。⇒ 排查「子代理答非所问 / 缺信息」的正确动作是补全 handoff 字段并写进工具描述，而不是放开全量上下文（那会同时毁掉故障隔离）。存储侧逐字："Never reuse the orchestrator's session key"——"A sub-agent writing into the orchestrator's session pollutes it with the sub-agent's internal turns, and the store keeps only the latest system message per key, so the sub-agent's persona overwrites the orchestrator's"；"Never let two concurrent runs share the same memory instance and session ID"（两 run 交错成 "a single corrupted conversation"）。判据：① 默认无状态子 agent，确需记忆则按「子 agent × 会话」独立取键；② 会话键是身份容器不是聊天室编号，共用会把 persona 写没；③ "workers do not see each other's outputs" 是编排模式的显式属性，跨 worker 共享事实必须经编排器显式下发。与豆包自留地 `wb-context-compressor` 的 session key（n8n 多用户跨 run 混串）不同面：那条管跨用户隔离粒度，本条管父子 persona 覆盖与并发 run 交错损坏。

### r733A-3 ★迭代预算按层级相乘、token 复利；交接载荷按 schema 而非 transcript，编排器不得当累加器

WSO2 逐字："Every delegation is a full agent run with its own prompt, its own tool-calling loop, and its own tokens. A sub-agent that averages four reasoning steps turns one call into five"；"Token spend compounds. The orchestrator pays for the sub-agent's entire run, then pays again to reason about the result"；"Latency is additive"；"Iteration budgets multiply. Each agent enforces its own maximum iterations, so the worst case is their product, not their sum"。⇒ 两层各设 10 次迭代上限，最坏是 100 不是 20；层级越深越要逐层压上限并保持浅。LMVersity 逐字："A transcript records how an agent got somewhere, not where things stand"（整段转录把探索路径与已定结论同等可信地喂给下游）、"The orchestrator ends up holding the sum of everyone's context instead of the sum of everyone's conclusions — the single-bloated-agent failure mode rebuilt with extra hops"、"merge and discard once a worker's result has been folded into the plan, keeping the merged conclusion and a pointer back to the worker's original payload, not the payload itself"。判据：① handoff 按 schema（goal / decided facts / pointers / next steps）构造，每次交接自问「我是不是直接粘了 transcript」；② 每个跨交接的 finding 带指针（文件路径 / 查询 / 来源标签），否则出错只能全链路重跑；③ 共享黑板必须带单写者 + 时间戳 + 已定/半成形区分，"An unmoderated blackboard is a design that was never actually chosen, just defaulted into"；④ 验收看编排器上下文是随 worker **数量**增长还是随 worker **输出量**增长——后者说明上游没做合并。与 r732C「压缩不可逆 ⇒ 上下文做成窗口外可查询对象」互补：那条给可恢复性架构，本条给编排器在窗口内就别堆全量的合并纪律。

**提升层**：可复用 Skill（OI 模块方法论）/ 工作流（决策或编排的验收链）。

### r733A 来源与判非

- Microsoft Learn《AI agent orchestration patterns》→ https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/ai-agent-design-patterns（WebFetch 200 全文逐字，2026-11-11）
- WSO2 Integrator《Multi-Agent Systems》Last updated 2026-10-16 → https://wso2.com/integration-platform/docs/saas/develop-and-test/integration-artifacts/ai-integrations/agents/multi-agent（WebFetch 200 全文逐字）
- LMVersity《Multi-Agent Context Mistakes》Lesson 125/131，Updated 2026-09-15 → https://lmversity.com/learn/context-engineering/multi-agent-context-mistakes（WebFetch 200；页面自述 AI-assisted, not yet individually reviewed，已与两家官方逐字交叉）
- 二手不落地：subagentic.ai 转述 GitHub Engineering Blog（2026-02-24）、clarigital.com Agentic AI Atlas（WebSearch 快照仅作方向佐证）。
- 判非：`session key` / `circuit breaker` 命中均在豆包自留地（wb-context-compressor / wb-execute-discipline），语义为隔离键选取与重试熔断，不构成重叠；豆包自留地 WB 0 落地。

- 窄串 `cascading errors` / `self-contained subtask` / `iteration budgets multiply` / `handoff schema` / `shared blackboard` / `security trimming` 全库 SKILL.md **0 命中**（本批脚本机检）；`session key` 命中集中于豆包自留地 `wb-context-compressor`（n8n 跨 run/多用户隔离键）、`circuit breaker` 命中于 `wb-context-compressor` 与 `wb-execute-discipline`（自校正循环上限 / provider failover），语义分别为「隔离键选取」「重试熔断」，无一条给出父子会话 persona 覆盖、交接边界输出校验或迭代预算相乘 ⇒ 净新。
- 既有 §核心判断「能一次完成就不要拆多个 Agent」与 WSO2 "A single agent with five tools is usually better than two agents with three tools each" 同向，本轮不重复立论，只补拆开之后的失败面；r728A 五条运行期事实（准入/并发/陈旧窗口/静默关停/投递积压）不复用。
- 豆包自留地 `wb-execute-discipline` / `wb-context-compressor` WB 永不落地；本轮落 `engineering/wb-subagent-delegation` 载体自身，0 新建。
- 换道：subagentic.ai 对 GitHub Engineering Blog 的转述属二手（页面自陈转载），且 deadlock / tool loop 已被既有自校正循环上限覆盖 ⇒ 只作方向佐证不作落地；LMVersity 页面自述 AI-assisted 未逐条人工复核，故其结论一律与 WSO2 / Microsoft 官方逐字交叉后才采纳。

### r745B 调度触发规则与回填语义（2026-11-14 实拉 · OI 编排）

> 与 §r733A（编排错误上浮 / 交接边界输出质量 / 迭代预算相乘）分工：那条管**单个子 Agent 的输出与成本**，本条管**上游状态集合如何决定下游准不准入**，以及「补跑」这个动作的真实语义。判重：`trigger_rule` / `upstream_failed` / `all_done` / `none_failed` / `depends_on_past` / `fail_fast` / `data_interval` / `logical date` / `catchup_by_default` / `all_done_setup_success` / `cascaded skip` 全库 SKILL.md **0 命中**；`backfill` 2 命中在 `agent/agent-guild`（value backfilling = 稀疏反馈回传 / memory session-backfill = 记忆回填），`catchup` 2 命中在 `engineering/wb-release-maintain`（r533A 跨版本升级迁移 catchup 循环）与 `engineering/wb-artifact-verification`，`DAG` 8 命中为 SCM 因果图与通用语境，`choreography` 1 命中在 `engineering/ei-reliability`（编排模式选型表）—— 均非「调度状态机」，登记不复用 ⇒ 净新。

### r745B-1（默认 all_success 把「跳过」当失败级联：分支下游必须显式换规则）
- **原文**：Apache Airflow 3.4.0 官方 `core-concepts/dags.html` 逐字「By default, Airflow will wait for all upstream (direct parents) tasks for a task to be successful before it runs that task. However, this is just the default behaviour, and you can control it using the `trigger_rule` argument to a Task.」；13 项规则清单含 `all_success`(default) / `all_failed` / `all_done` / `all_done_setup_success` / `all_done_min_one_success` / `all_skipped` / `one_failed` / `one_success` / `one_done` / `none_failed` / `none_failed_min_one_success` / `none_skipped` / `always`；官方 Note 逐字「It's important to be aware of the interaction between trigger rules and skipped tasks, especially tasks that are skipped as part of a branching operation. **You almost never want to use `all_success` or `all_failed` downstream of a branching operation**.」「Skipped tasks will cascade through trigger rules `all_success` and `all_failed`, and cause them to skip as well.」；官方示例逐字「task3 is downstream of task1 and task2 and because of the default trigger rule being `all_success` will receive a **cascaded skip** from task1」「task4 ... will not be skipped, since its `trigger_rule` is set to `all_done`」；分支示例「The join task will show up as skipped because its `trigger_rule` is set to `all_success` by default ... By setting `trigger_rule` to `none_failed_min_one_success` in the join task, we can instead get the intended behaviour」。Astronomer 官方指南逐字「With the `all_success` rule, the `end` task never runs because all but one of the `branch` tasks is always ignored and therefore doesn't have a success state.」「unless all branches are run, at least one upstream task will always be in a `skipped` state」。
- **判据**：① **多 Agent 编排只要出现条件分支 / 可跳过路径，汇合节点必须显式声明触发规则**（等价 `none_failed_min_one_success`：无人失败且至少一人成功），不得沿用「都成功才继续」的默认；否则「部分子任务按设计被跳过」会让汇总节点静默不跑，症状表现为「任务没触发」而非「失败」，排查极易误判为调度故障。② 规则只看 **direct parents**，不是整张图的历史状态 ⇒ 汇总节点看到的是「直接上游」，跨层失败要显式上浮（接 §r733A 错误上浮）。③ 把 `skipped` / `failed` / `upstream_failed` / `removed` **分列记账**，不能压成「未完成」一个布尔：跳过是设计内路径、失败是异常、被上游连坐是传播结果。④ 与 §r733A 的交接边界校验互补：那条判「子 Agent 交回的东西够不够格」，本条判「这些状态组合起不起得动下一步」。
- **提升层**：编排 / 工作流 / 可靠性。触发词：触发规则、cascaded skip、分支汇合、none_failed_min_one_success、all_success 默认陷阱、直接上游、跳过不等于失败。

### r745B-2（状态判定有竞争态与独立终态，不能只测全成功/全失败；fail_fast 会连带禁用收尾规则）
- **原文**：Astronomer 官方《Apache Airflow trigger rules》逐字「If a task with the trigger rule `all_success` has one upstream task that is `skipped` and one that is `failed` / `upstream_failed`, **whether the downstream task is set to `skipped` or `upstream_failed` depends on which of the upstream tasks finishes first**. If the first upstream task that isn't successful ends with the state `skipped` the downstream task is skipped ... **If both upstream tasks, `skipped` and `failed`/`upstream_failed`, finish in the same scheduler evaluation period, the downstream task will be set to `upstream_failed`**.」；Airflow 官方 3.4.0 逐字「The `removed` Task Instance state means a task has vanished from the Dag since the run started. For trigger rules, `removed` is a terminal state: it **counts toward "done"** for rules like `all_done`, `all_done_setup_success`, and `all_done_min_one_success`, but it **does not count as `success`, `failed`, `upstream_failed`, or `skipped`**」；动态映射「removed upstream map indexes are also subtracted from the failure counts of `all_success`, `all_failed`, `none_failed`, `none_failed_min_one_success`, and `all_done_min_one_success`」；Astronomer 逐字「You can define a Dag in which any task failure stops the Dag execution by setting the Dag parameter `fail_fast` to `True` ... **you can't have any trigger rule other than `all_success` (and `all_done_setup_success`) in a Dag with `fail_fast` set to `True` and that teardown tasks are exempt and will still run**」；`all_done_min_one_success` 官方三条件「1. All upstream tasks are in either `success`, `failed` or `upstream_failed` state. 2. At least one upstream task is in the success state. 3. No upstream task is in the `skipped` state.」。
- **判据**：① **验收多 Agent 汇总不能只测「全成功」与「全失败」两种**，必须测混合态（skip + fail）并承认终态**依赖完成顺序**；并行子 Agent 的返回先后不可控时，要么显式固定裁决优先级，要么把结论写成「该组合下终态不确定」——两条都比假装确定强。② 「任务在编排期间消失」（`removed`）是**独立终态**：对 `all_done` 算「已完成」，但不算成功/失败/跳过 ⇒ 二值化状态模型会在这里漏账；动态扩容/缩容的子 Agent 集合要有对应语义。③ **全局「一失败就全停」不是免费开关**：开了 `fail_fast` 就等于把所有非默认触发规则的收尾/清理节点一并禁用，只有 teardown 类豁免 ⇒ 启用前先清点「哪些收尾动作依赖 `all_done` / `none_failed`」，否则失败时清理动作不会跑。④ 规则集随版本演化（2.2.4 十项 → 3.4.0 十三项，新增 `all_done_setup_success` / `all_done_min_one_success` / `one_done`），引用具体规则名必须绑定版本，不许跨版本套用。
- **提升层**：编排 / 验证 / 可靠性。触发词：混合态竞争、谁先完成决定终态、removed 独立终态、fail_fast 禁用收尾规则、teardown 豁免、规则集按版本绑定。

### r745B-3（catchup/backfill 是「按数据区间补跑」，不是「重试失败」；且默认关闭、首例豁免）
- **原文**：Airflow 3.4.0 官方 `core-concepts/dag-run.html` 逐字「By default, missed scheduled run times between `start_date` and "now" are **not backfilled** when a Dag is activated (Airflow config `scheduler.catchup_by_default=False`). The timetable instead selects the most recently applicable scheduled run time」「If you set `catchup=True` in the Dag, the scheduler will kick off a Dag Run for **any scheduled run time that has not been run since the last run (or has been cleared)**」「**If your Dag is not written to handle its catchup (i.e., not limited to the interval, but instead to Now for instance.), then you will want to turn catchup off**」「**Catchup is also triggered when you turn off a Dag for a specified period and then re-enable it.**」；同页数据区间「Those Dag Runs will all have been started on the **same actual day**, but each Dag Run will have **one data interval covering a single day** in that 3 month period, and **that data interval is all the tasks, operators and sensors inside the Dag look at when they run**」「Aside from the Dag run's start and end date, there is another date called *logical date* ... which describes the intended time a Dag run is scheduled or triggered」；`dags.html` 逐字「Airflow's Dag Runs are often run for a date that is not the same as the current date - for example, running one copy of a Dag for every day in the last month to backfill some data」「This special Operator [LatestOnlyOperator] skips all tasks downstream of itself if you are not on the "latest" Dag run」「You can also say a task can only run if the previous run of the task in the previous Dag Run succeeded. ... **if you are running the Dag at the very start of its life—specifically, its first ever automated run—then the Task will still run, as there is no previous run to depend on**」。
- **判据**：① **「补跑」与「重试」是两种动作**：补跑按区间生成**多个独立 run**，重试是同一 run 的重执行；把 catchup 当重试，会让同一个副作用按历史区间重复 N 次（与 §r733A「每次委派是一次完整 agent run、token 复利」同向）。② 补跑前必须确认任务写的是**按区间取数**而非「取 Now」；官方明写否则应关掉 catchup，否则 N 个历史 run 全在处理今天的数据，且看不出错。③ **暂停再启用会触发补跑**，这是设计行为不是新失败；`LatestOnly` 用来防止回填期把外部副作用（通知/发消息/写生产）打出去 ⇒ 回填验收要单独问「这段时间有没有对外动作」。④ **跨批次依赖必须留首例豁免**：`depends_on_past` 在首次自动化运行时放行，因为「没有前一次」不该阻塞；不给豁免的新编排永远起不来。⑤ 与 `engineering/wb-release-maintain` §r533A（跨版本升级迁移 catchup：类型化错误 + 最多 10 次迭代 + 健康门控）分工：那条管**升级期依赖补齐的兜底循环**，本条管**按时间区间批量补跑的语义与副作用半径**；两处都用「catchup」一词，不重述彼此结论。
- **提升层**：编排 / 工作流 / 可靠性。触发词：catchup_by_default=False、data interval 与 logical date、补跑不等于重试、按区间取数、暂停再启用触发补跑、LatestOnly 隔离副作用、depends_on_past 首例豁免。

### r745B 来源与判非（2026-11-14 实拉，逐字核验）
- `https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/dags.html`（Airflow 3.4.0 官方文档）— **curl 一手 HTML 200（51,734 chars）逐字提取 Trigger Rules 全段 / 13 项清单 / removed 说明 / depends_on_past / LatestOnly / branching 示例**；WebFetch 200 全文（AI 摘要 60s 超时返回前 15,000 字，如实登记）。**第一独立域（官方规范一手）**。
- `https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/dag-run.html`（Airflow 3.4.0 官方文档）— **curl 一手 HTML 200 逐字提取 Catchup / Backfill / data interval / logical date 全段**。**第二独立域（同官方不同规范页，作交叉）**。
- `https://www.astronomer.io/docs/learn/airflow-trigger-rules`（Astronomer 官方《Apache Airflow® trigger rules》）— **WebFetch 200 全文逐字**：13 项规则明细、`all_success` 混合态竞争判定、`fail_fast` 与触发规则互斥且 teardown 豁免、branching 场景 `none_failed_min_one_success`。**第三独立域（厂商官方指南，立场登记，与 Apache 官方逐字交叉后才采纳）**。
- `https://apache.googlesource.com/airflow/+/e9e3c937f31f07b9235ffc74ac70482c864800e9/docs/apache-airflow/core-concepts/dags.rst` + Airflow 2.2.4 / 2.6.1 / 3.0.6 官方归档页 — WebSearch 快照逐字（googlesource `?format=TEXT` base64 通道 curl 返回空，如实登记、未冒充一手直取），用于核验规则清单跨版本演化（2.2.4 十项 → 3.4.0 十三项）。**第四独立域（官方源码仓库与多版本归档）**。
- **判非**：`trigger_rule` / `upstream_failed` / `all_done` / `none_failed` / `depends_on_past` / `fail_fast` / `data_interval` / `logical date` / `catchup_by_default` / `all_done_setup_success` / `cascaded skip` 全库 **0 命中**；`backfill` 2 命中属 `agent/agent-guild`（收益回传 / 记忆回填）、`catchup` 命中属 `wb-release-maintain` r533A（升级迁移兜底，本轮明确分工不重述）、`choreography` 1 命中属 `ei-reliability` 编排模式表、`DAG` 命中属 SCM 因果图与通用语境。豆包自留地 **WB 0 落地**。
- **未采纳**：Airflow 具体部署/Executor/集群调优、setup-teardown 完整语义、asset 调度与 timetable 全部实现类目属产品细节，只取可迁移的编排判据；版本号 3.4.0 与 13 项清单仅作「规则集随版本变化」的例证，不写成通用工程事实。

## r752C · 存活判定：僵尸与 undead 是方向相反的两类失配（2026-11-15 实拉，3 独点）
> 与 r745B（trigger rules / catchup 调度语义）、r748C（pool 槽位预算）分工：那两条管「怎么排、占多少预算」，本条管「登记状态与执行体实况不一致时怎么判、怎么回收」。

### r752C-1 僵尸与 undead 方向相反，处置也相反
- **原文**（Airflow 2.11.2 官方）：「***Zombie tasks*** are `TaskInstances` stuck in a `running` state **despite their associated jobs being inactive** (e.g. their process did not send a recent heartbeat as it got killed, or the machine died)…」「***Undead tasks*** are tasks that are ***not* supposed to be running but are**, often caused when you manually edit Task Instances via the UI. Airflow will find them periodically and **terminate them**」；1.10.13 版更直白「the existence of a process and a matching heartbeat, but **Airflow isn't aware of this task as running in the database**」「Tasks are instructed to **verify their state as part of the heartbeat routine, and terminate themselves** upon figuring out that they are in this 'undead' state」。
- **判据**：子 agent / 编排排障先分方向——①「**登记为在跑、执行体已没了**」＝僵尸（编排器清理并发回调）；②「**执行体在发心跳、登记里却没有它**」＝undead（让进程自检自杀，不是重启编排器）。把两类一律当「卡住重试」会同时漏掉槽位泄漏与野进程。

### r752C-2 僵尸检测是四条 AND，且清理必须显式释放并发预算
- **原文**（官方 `_find_zombies` 源码 + 说明）：四条同时成立——「Only task instances in the **RUNNING** state」、「the associated job is **not in the RUNNING state or if the latest heartbeat** of the job is earlier than… **limit_dttm**」、「The job associated with the task must be of type **LocalTaskJob**」、「Only tasks **queued by the same job** that is currently being processed」。`_purge_zombies` 同时「A **TaskCallbackRequest** is also created… and the executor is informed to **no longer count the zombie as running when it calculates parallelism**」，源码逐字 `executor.change_state(ti.key, TaskInstanceState.FAILED, remove_running=True)`、`Stats.incr("zombies_killed")`。
- **判据**：存活判定必须四要素齐全（状态 / 心跳阈值 / 执行体类型 / 派发者 ID），少一条就会把别人派的任务误清或把自家僵尸漏掉；**回收动作要连带释放资源槽**（与 r748C pool「槽位是被占住的预算」呼应），否则僵尸长期占并发额度、症状像「调度器变慢」。检测门不能只写「超时 N 秒」。

### r752C-3 「卡住」有两条独立门；状态漂移不指根因；术语/参数须绑版本
- **原文**（Airflow 3.4.0 troubleshooting 官方）：「**The message itself does not identify the root cause**」；「A task remains `queued`… If it stays queued longer than `scheduler.task_queued_timeout` (**default 600 seconds**)… There will often be **no task logs in the UI, because a worker never ran the task**」；「A task may remain `running`… If the task instance stops sending heartbeats, the scheduler detects a **task instance heartbeat timeout (formerly called a zombie task)**」；排查顺序「Check task logs → Check scheduler logs → Check worker or executor logs → Check infrastructure logs (container, pod, or host) for **OOM, eviction, or restarts** → Check whether a user or an external process changed the task state in the UI or through the REST API」。3.0.6 官方「Such tasks were **formerly known as zombie tasks**」；复现变量 2.11.2 `LOCAL_TASK_JOB_HEARTBEAT_SEC=600` / `SCHEDULER_ZOMBIE_TASK_THRESHOLD=2` / `ZOMBIE_DETECTION_INTERVAL=5` → 3.0.6 `TASK_INSTANCE_HEARTBEAT_SEC=600` / `TASK_INSTANCE_HEARTBEAT_TIMEOUT=2` / `TASK_INSTANCE_HEARTBEAT_TIMEOUT_DETECTION_INTERVAL=5`。ASF #35825 把定义由「supposed to be running but suddenly died」收紧为「stuck in a running state despite their associated jobs being inactive」并补 undead 定义（tasks.rst +77 行 / 78 insertions, 2 deletions）。
- **判据**：① 排障按「**有没有任务日志**」先分叉（无日志＝queued/从未派发，日志戛然而止＝running 心跳断），两条门独立；② 「状态被外部改过」是待查项不是根因，禁止把状态不匹配消息直接当结论；③ 规则与配置引用**必须绑版本**，不把某版默认值写成通用事实（与 r748C 版本演化纪律同源）。

### 本轮来源（2026-11-15 r752C 实拉）
- `https://airflow.apache.org/docs/apache-airflow/3.4.0/troubleshooting.html` — **WebFetch 200 全文逐字**：Task state changed externally / 5 步排查梯 / queued 600s / running heartbeat timeout / SIGTERM -15 / SIGKILL -9 / `workers.socket_cleanup_timeout`。**第一独立域（Apache 官方 3.4.0）**。
- `https://airflow.apache.org/docs/apache-airflow/2.11.2/core-concepts/tasks.html` — **WebFetch 200 全文逐字**：Zombie/Undead 两定义、`_find_zombies` SQL 四条件、`_purge_zombies` 回调与 `remove_running=True`、`zombies_killed`、复现三变量。**第二独立域（Apache 官方 2.11.2，含源码原文）**。
- `https://airflow.apache.org/docs/apache-airflow/3.0.6/core-concepts/tasks.html` — **WebFetch 200 全文逐字**：「formerly known as zombie tasks」、新三变量、`execution_timeout` vs sensor `timeout`「Retrying does not reset the timeout」、SLA 3.0 移除。**第三独立域（Apache 官方 3.0.6，术语演化）**。
- `https://lists.apache.org/thread.html/kxf4x3wxf7klm8ql58ybgbl299ycwn2p`（ASF 官方邮件归档，commit `177da9016bbedcfa49c08256fdaf2fb537b97d6c`，Pankaj Koti，2023-11-25，PR #35825）— **WebFetch 200 diff 全文逐字**：新旧僵尸定义对照、undead 新增段、四条检测判据、77 行 tasks.rst 变更。**第四独立域（ASF 官方提交 diff）**。
- `https://airflow.apache.org/docs/apache-airflow/1.10.13/core-concepts/index.html` — WebSearch 快照逐字：undead「verify their state as part of the heartbeat routine, and terminate themselves」、zombie「absence of an heartbeat… and a running status in the database」。**第五独立域（旧版官方，作机制交叉）**。
- **判非**：`zombie task` / `undead` / `心跳超时` / `task_queued_timeout` / `OOMKilled` / `liveness probe` 全库 SKILL.md **0 命中**；`僵尸运行` 命中属 `engineering/wb-debug-loop` r558（事件流完成计数导致永久 Running，异命题，按「合」登记不重述）；`僵尸会话` 属 `system/browser-automation`（会话不关占额度，异命题）；`心跳超时退出码 6` 命中属 2026-10-14 日志（长循环让出，异命题）。豆包自留地 **WB 0 落地**。按 rules/07「优＝加厚现有」，0 新建 / 0 合并 / 0 删除。

## r756C · 数据感知调度：触发面就是权限面，且事件 run 的上下文契约不同（2026-11-15 实拉，3 独点）
> 与 r752C（僵尸/undead 存活判定）、r745B（触发规则与 catchup）、r748C（pool/优先级预算，属 personal-ai-employees）分工：那三条管**已排定的 run 怎么汇聚/怎么占资源/怎么判死活**，本条管**一次 run 是被什么触发的、谁能触发它、触发后上下文里有什么**。按 rules/07「优＝加厚现有」不新建。

### r756C-1 · 能写产出事件 = 能驱动下游全部执行：触发面就是权限面
- Airflow 3.3.2 官方《Asset Definitions》**Security Warnings** 逐字：「**granting the `can_create` permission on Assets is effectively equivalent to granting "trigger" permissions on all downstream Dags that depend on those assets**」；「Because Airflow uses an **"implicit trust" model for data-aware scheduling**, any user who can create an Asset Event (via the API or a task) **can trigger any Dag scheduled on that asset, even if the user does not have permission to view or edit the downstream Dags**」；「Exercise caution when granting `can_create` on Assets in **multi-tenant environments**, as it allows users to influence workflows outside their direct scope」。另一条：「Asset URIs and values in the `extra` field are **stored in cleartext** in Airflow's metadata database. These fields are **not encrypted**. **DO NOT** store sensitive information, especially credentials, in either the asset URI or the `extra` dictionary」。
- 判据：委派/编排的授权清单必须把「**谁能产生该事件**」列入下游触发权限面，而不是只审「谁能改下游定义」；上游产出方与下游执行方可以互相不可见，靠一个 URI 字符串耦合 ⇒ 权限评审按**事件可达集**画，不按 DAG 可见性画。跨团队须显式收窄（官方 3.3.0 起 `producer_teams` 过滤，默认只接收同团队或 global 事件）。事件 URI/`extra` 明文落库 ⇒ 凭据、token、私密路径一律不写进 asset 标识或元数据。
- 与 r753C（SI 模块 `pull_request_target`：危险是执行检出物不是 checkout）**不同轴**：那条是 CI 检出物带写 token；本条是**数据事件跨身份越权触发**且下游不可见，属编排授权模型。与 Cap63/agent-guild「信任不跨层传递」呼应，但落地到 OI 的调度实体。

### r756C-2 · Asset 是逻辑 URI 字符串，不是数据校验；精确对齐、大小写敏感、extra 不进身份
- 官方逐字：「**An Airflow asset is a logical grouping of data. Upstream producer tasks can update assets, and asset updates contribute to scheduling downstream consumer Dags**」；「**Airflow makes no assumptions about the content or location of the data represented by the URI, and treats the URI like a string**」；「Airflow treats any regular expressions, like `input_\d+.csv`, or file glob patterns, such as `input_2022*.csv`, as an attempt to create multiple assets from one declaration, and **they will not work**」；「**The URI is also case sensitive**, so `s3://example/asset` and `s3://Example/asset` are considered different. Note that **the host part of the URI is also case sensitive, which differs from RFC 3986**」。
- `extra` 逐字：「**The `extra` field does NOT affect the identity of an asset**」；同一 URI 写两份不同 extra 时「only one of the `extra` dictionaries will ultimately be stored, but **it does guaranteed which one will be stored**」（官方原文如此）；经 AssetAlias 动态生成时「the final stored `extra` value is **not guaranteed and it might vary based on Dag processor settings**」。事件级 extra（`yield Metadata(...)` / `outlet_events`）只准 JSON-serializable，且 `pre_execute`/`post_execute` 钩子「**are not rerun when a task is retried**」⇒ 重试后元数据可能与实际数据不符。
- 判据：**事件到达 ≠ 数据正确/完整**；调度器只记「某任务声明更新了某个字符串」，不验内容、不验位置、不验行数。⇒ 委派交接里生产/消费必须**精确 URI 对齐**（大小写差一字符即静默断链，且 host 大小写敏感与常识相反）、禁止用正则/glob 声明一类产物、`extra` 不得作为身份或可靠判据（同一 URI 多份 extra 哪个被存不确定）、需要可靠元数据走事件级 `Metadata` 并显式处理重试不重跑钩子。与 r733A「交接边界须校验输出质量、按 schema 而非 transcript」同向，本条给出**数据事件这一具体交接介质的失效清单**。

### r756C-3 · 事件触发的 run 没有 data interval；同一段代码按触发类型分叉
- Airflow 3.0.0 官方 Release Notes「**Context Behavior for Asset and Manually Triggered DAGs**」逐字：「For DAG runs triggered by an Asset event or through the REST API without specifying a `logical_date`, Airflow now sets **`logical_date=None` by default**. **These DAG runs do not have a data interval**, and attempting to access `data_interval_start`, `data_interval_end`, or `logical_date` from the task context **will raise a `KeyError`**」；「DAG authors should use `dag_run.logical_date` and **perform appropriate checks or fallbacks if supporting multiple trigger types**」。同页「Future Logical Dates No Longer Supported」：不支持未来逻辑日期，「Use `logical_date=None` to trigger runs with the current timestamp」。
- 同批版本事实（逐字）：「**Airflow 3.0 removes the legacy `schedule_interval` and `timetable` parameters. DAGs must now use the unified `schedule` field** for all time- and event-based scheduling logic」；「`catchup_by_default = False`」「The default DAG schedule has been changed to `None` from `@once`」；Dataset→Asset 全量改名表（`Dataset`→`Asset`、`DatasetEvent`→`AssetEvent`、`DatasetAlias`→`AssetAlias`、`airflow.datasets.*`→`airflow.sdk.*`、`DatasetTriggeredTimetable`→`AssetTriggeredTimetable`、`DatasetOrTimeSchedule`→`AssetOrTimeSchedule`、`on_dataset_created`→`on_asset_created`、`core.dataset_manager_class`→`core.asset_manager_class` 等）；「Unified Scheduling Field」与 AIP-74/75、AIP-83。
- 判据：**同一段任务代码若同时被定时与事件触发，取数逻辑不能一律按 `Now` 或 `data_interval`**——事件 run 读这些键直接 KeyError。验收要求按触发类型分支并写明回退（`dag_run.logical_date` 可空）；编排规则、参数名、类/模块路径**必须绑版本引用**（2.4 Datasets → 3.0 Assets → 3.3 producer_teams），不能把某版术语写成通用事实（与 r752C「术语与参数绑版本」同源，本条落在调度模型与上下文契约）。
- 交叉补强（Datasops 2026-06-16 全文逐字）：2.4 Datasets「triggers were **binary (updated or not)**, there was **no way to express conditional logic**, and the namespace was **flat strings**」；3.0 `AssetAlias`「**Swap producers without changing downstream DAG schedules**」「producers emit to a logical name and consumers depend on the name — the physical path is an implementation detail」；`AssetAll`/`AssetAny` 条件调度、`AssetWatcher` 支持「no outlet from an Airflow task required」的外部更新；`airflow.sdk` 是「**the stable public API surface for Airflow 3.0**」。⇒ 生产/消费解耦靠 alias 而不是共用物理路径；多源汇聚须用条件组合而非「任一产出都触发一遍」。

### 本轮来源（2026-11-15 r756C 实拉）
- `https://airflow.apache.org/docs/apache-airflow/3.3.2/authoring-and-scheduling/assets.html`（**Apache Airflow 3.3.2 官方**；WebFetch 200，AI 摘要 60s 超时 → 前 15,000/59,325 字原文逐字；另用 python urllib **curl 等效 200 / 259,226B 全文 56,493 字逐串核验** `equivalent to granting` / `implicit trust` / `does NOT affect the identity` / `not guaranteed which` / `case sensitive` / `cleartext` / `logical grouping of data` / `will not work` / `producer_teams` 全部命中）— Asset 定义、URI 字符串语义、正则/glob 无效、URI 与 host 大小写敏感、`extra` 不进身份且不保证存哪份、两条 Security Warnings、`@asset` 自动三件套、`Metadata`/`inlet_events`/`outlet_events` 与重试钩子、`asset.multi`、AssetAlias 动态创建警告、3.3.0 producer_teams 跨团队过滤。**第一独立域（Apache 官方规范一手，全文逐字 + 逐串机检）**。
- `https://airflow.apache.org/docs/apache-airflow/3.0.0/release_notes.html`（**Apache Airflow 3.0.0 官方 Release Notes**，2025-04-22；WebFetch 200，AI 摘要 60s 超时 → 前 15,000/98,639 字原文逐字；另 python urllib **200 / 1,345,267B 全文 512,810 字逐串核验** `Context Behavior for Asset` / `logical_date=None` / `will raise a KeyError` / `AssetTriggeredTimetable` / `DatasetOrTimeSchedule` / `catchup_by_default` / `Unified Scheduling Field` 全部命中）— AIP-74/75 全量改名表、unified `schedule`、catchup 默认、未来逻辑日期移除、事件 run 无 data interval 且 KeyError、`dag_run.logical_date` 回退建议、AIP-83。**第二独立域（Apache 官方版本公告一手，与 3.3.2 不同文档不同版本）**。
- `https://www.datasops.com/blog/apache-airflow-3-upgrade`（Datasops，2026-06-16，WebFetch 200，AI 摘要 60s 超时 → 前 15,000/30,539 字原文逐字）— 2.4 Datasets 三局限、AssetAlias 解耦原文、AssetAll/AssetAny、AssetWatcher、`airflow.sdk` 稳定 API、DAG 版本化与 backfill 绑版本、`execution_date`→`logical_date`。**第三独立域（厂商迁移指南一手，商业立场已登记）**。
- `https://skillbyexample.com/airflow/assets-and-data-driven-scheduling`（WebSearch 快照逐字：「A cron schedule runs whether or not yesterday's data actually arrived. **An Asset-triggered DAG runs when a specific upstream task actually finishes — the schedule is data, not time**」「**Airflow never touches the URI itself; it only tracks whether a task declared that it updated the thing the URI names**」「`schedule=[orders_extracted]` replaces a cron expression entirely」）+ `https://airflow.apache.tw/docs/apache-airflow/3.3.2/authoring-and-scheduling/assets.html`（官方中文镜像站快照，与第一域同源，仅作口径交叉）。**第四独立域（教学站，不作唯一结论来源）**。
- **判非**：`AssetAlias` / `AssetAll` / `AssetAny` / `data-aware` / `asset-driven scheduling` / `outlets=` / `inlet_events` / `logical_date=None` / `producer DAG` / `consumer DAG` 全库 SKILL.md **0 命中**；`event-driven` 2 命中均在豆包自留地（`engineering/wb-execute-discipline` 触发频率 cron vs 事件选型、`engineering/wb-debug-loop` 队列仅对 event-driven 生效），为**异命题**且按纪律 WB 不往这两个文件落地；`schedule` / `catchup` 命中在 r745B（trigger rules 与 backfill，属触发规则面而非数据事件授权面），按「合」登记不重述。与 r733A（自包含任务书/会话键）、r738A（确定性重放，属 personal-ai-employees）、r741B（MCP 三原语控制主体）分工明确。按 rules/07「优＝加厚现有」，0 新建 / 0 合并 / 0 删除；豆包自留地 **WB 0 落地**。

## r761A · 动态任务映射：编排时"任务数由运行时数据决定"的三条硬约束（2026-11-18 实拉，≥2 独立版本官方文档逐字，3 独点）
### r761A-1 映射维度是「展开参数」而非复制任务：expand 多参数是笛卡尔积，zip/concat 才是配对与拼接

- 官方逐个把 `expand(x=..., y=...)` 称为 **cross product**：`add.expand(x=[2,4,8], y=[5,10])` 得到 6 次调用（x=2/y=5、x=4/y=5、x=4/y=10、x=8/y=5、x=8/y=10 等组合），且原文明确「the order of expansion is not guaranteed」——顺序不可依赖。
- 想要「一一配对」必须显式 `.zip()`：默认按**最短**截断、多余丢弃；传 `default=` 才切换成 `zip_longest` 语义按最长补值。想要「两批上游汇总成一个任务」用 `.concat()`（等价 itertools.chain，可按序链式 `foo.concat(bar).concat(rex)`）。
- 固定不变的参数走 `partial()`（如 connection id / 表名 / bucket），只有真正随数据变的走 `expand()`——两者用不同函数区分，正是为了防止把常量误当映射维度引发乘积爆炸。
- 判据：编排器接「对每个元素做 X」时，先问这些元素是**同一序列配对**、**多序列拼接**还是**所有组合**；默认 `expand` 多参数是组合，不是配对。配错维度不是结果错就是任务数指数膨胀。

### r761A-2 映射的三道前置门：可映射类型、模板不渲染、两道独立上限

- **类型门**：只能对 dict、list 或任务存进 XCom 的这两类结果映射；上游返回不可映射类型（如纯字符串）会在运行时抛 `UnmappableXComTypePushed`。即任务数依赖的上游输出必须自证是「可枚举集合」。
- **模板门**：被映射的字段**不再做模板渲染**——`make_list()` 返回 `["{{ ds }}"]`，`printer.expand(val=...)` 打印的是字面 `{{ ds }}` 而非日期。要插值必须自己调 `task.render_template` 或从 context 取。这是「映射先于/替代模板」的时序事实，写成编排器规则时不能假设二者叠加。
- **两道上限互不替代**：`[core] max_map_length`（默认 **1024**）限制 expand **能创建多少实例**，超长上游直接让**源任务**失败；`max_active_tis_per_dag`（如 16）限制**同时跑多少副本**，且作用域是「该任务在所有活跃 DagRun 上的全部副本」，不是单个 run。前者管总量、后者管并发，混用会把「撑爆调度器」误当成「占满执行槽」。
- **零长度即跳过**：输入为空不创建任何实例、映射任务标记 `SKIPPED`；下游要用 `NONE_FAILED` 之类允许 skipped 上游的触发规则才能把空跑当成功 no-op（与 r745B「默认 all_success 把 skip 当失败级联」同源，此处是具体落点）。

### r761A-3 映射实例有独立身份与坐标：map_index 与 loop.index 不同源，rerun 只替换当前执行

- 映射任务的每个副本是独立 TaskInstance，有各自的 state / tries / logs；`expand_mapped_task` 按 map index 升序列出新建实例并返回最大 index。迭代与映射位置是**两套坐标**：loop 迭代从 1 起、map index 从 0 起，故「iteration 1 的 map 1」与「iteration 2 的 map 1」是不同实例。
- 消费映射输出的下游拿到的是按「先迭代后 map index」排序的序列；`ti.xcom_pull` 与模板里同写法只含**当前执行**，被 rerun 替换掉的旧迭代不出现——因此跨运行的对账不能靠 pull 历史序列。
- 约束：映射整个 loop、嵌套 loop、把 loop 放进 mapped task group 都不支持；下游任务不能从 loop 任务里拉单个值、也不能用其输出再 expand。
- 判据：编排「动态扇出 + 迭代」时必须给每个工作项存 (iteration, map_index) 二元组做身份，不能用单个序号；重试留在同一迭代不消耗新迭代，故重试幂等键要含这两个坐标。

**本轮来源（2026-11-18 r761A 实拉，≥2 独立域官方文档逐字）**：
- `https://airflow.apache.org/docs/apache-airflow/stable/authoring-and-scheduling/dynamic-task-mapping.html`（Apache Airflow stable/3.4 官方；WebFetch 200 逐字：expand/partial 分离、笛卡尔积 6 次调用、zip 最短/default、concat 链式、dict/list/XCom、UnmappableXComTypePushed、模板不渲染、`max_map_length=1024`、`max_active_tis_per_dag` 作用于所有 DagRun、零长度 SKIPPED + NONE_FAILED）——第一独立域（现行版一手）
- `https://airflow.apache.org/docs/apache-airflow/2.4.0/concepts/dynamic-task-mapping.html` 与 `https://airflow.apache.org/docs/apache-airflow/2.10.1/authoring-and-scheduling/dynamic-task-mapping.html`（旧版本官方，关键参数与语义跨 2.4→3.4 一致，用于确认非单版本特性）——第二独立域（历史版本官方交叉）
- `https://airflow.apache.org/docs/apache-airflow/stable/authoring-and-scheduling/loops.html` + `https://airflow.apache.org/docs/apache-airflow/2.3.2/_api/airflow/models/mappedoperator/index.html`（官方 loop 与 MappedOperator API；逐字：两套坐标、rerun 替换旧迭代、不支持的形态、expand_mapped_task 按 index 升序）——API 一手
- **判非**：`dynamic task mapping` / `map_index` / `max_map_length` / `UnmappableXComTypePushed` / `zip_longest` 在全库 SKILL.md 0 落地（豆包自留地 wb-context-compressor 仅一句 Antler 口号级提及，异命题按「合」不重述）；与 r745B（触发规则）、r748C（并发预算槽）、r756C（事件触发面）同模块但正交——本条管「任务数由数据决定时的维度与上限」。
- **未采纳**：具体 DAG 代码全文、S3ListOperator 业务示例、`parse_time_mapped_ti_count` 内部实现细节（只取可落编排纪律的判据）。

## EXT-S1 · 派收台账六态状态机：只有已验收或授权取消才退出未完清单（2026-11-22 外部共学，Solo to Team / Orchivane）
- **★六态只追加、过程行不改状态**：待收｜已接单｜已收到成果｜退回｜已验收｜已取消，每行带任务标识只追加不改写（原期限、旧回件、失败保留）。`叫开工/续期/升级`是过程行，连续多条也不改变阶段；扫未完项必须回看每单**最近有效阶段行**，不能按物理末行名称筛选销项；旧单迟到的回件只归旧单，不改变新单阶段。已验收=「当前版本核验通过 ∧（有权接受者决定接受 ∨ 有明确适用的既有授权）」且记录接受者与依据，否则停在「已收到成果｜核验通过，待有权者决定」仍算未完。
- **★新预计≠正式改期**：执行人逾期报的新时间只是执行估计；原承诺行保留（含原因与影响），新时间标「正式改期：未确认」，经有权者确认追加一行后才算新承诺；确认之前仍按原承诺计逾期——不能填个新日期把逾期抹掉。
- **★死人开关 + 放行即叫开工**：平台不会主动通知完成的活（后台命令/外部会话/跨机器），**开跑当下**登记一行，不建定时闹钟（等待程序可能悄悄退出，通知可能永不到）；「等待停了」「对方说好了」都不算成果回来，去结果该在的位置看见才记「已收到成果」。授权/放行一出，派活人当场叫下一棒开工，收到「已接单」回执或开工证据才算接住——只有「消息发出去了」不算。
- **★预算与停止条件显式化（Orchivane）**：派单简报含范围/预算/停止条件；到达停止条件即停，未用完的余量不授权再跑一轮；交接、上下文压缩、重试、工具恢复都**不重置预算**、不解除暂停。
- 来源：GitHub `dabingfy-dot/solo-to-team-skills`（MIT，commit fedfd4e 2026-11-17，1091 stars）`skills/dispatch-accept-verify`+`evidence-before-done`+`ops-case-notes`+`beginner-ops-writing` 正文直读 + `alexzhu0/orchivane`（MIT，commit 5265857 2026-10-28）SKILL.md 全文直读；该包自述改写自 `obra/superpowers` verification-before-completion（MIT，commit 22f0b46）。2026-11-22 外部项目共学（EXT-S1），判重=四载体全库关键词 0 命中本体，判「增」。
- **判非/未采纳**：16席岗位卡、六群分组、Grok Bot 持久团队形态（WorkBuddy 单Agent+子Agent模型不适配，编排位与 agent-guild/personal-ai-employees 重叠>60%，只取平台无关的台账方法）。

## r1108C · 并发派发按"就绪前沿"跑：工单声明阻塞边，只发无未完成前置的那批（来源：GitHub `mattpocock/skills` README 2026-12-05 r1108C 实拉，逐字 `Break any plan, spec, or conversation into a set of tracer-bullet tickets, each declaring its blocking edges` / `Works the tickets as a task graph, running implementer subagents across the ready frontier for maximum concurrency` / `Plan a huge chunk of work, more than one agent session can hold, as a shared map of decision tickets ... and resolve them one at a time until the way to the destination is clear`）
- **★并发不是"一次把所有子任务都发出去"，而是只发"就绪前沿"**：每张工单显式声明阻塞它的前置（blocking edges）；调度器把工单当任务图，只给"前置全部完成"的那一层派 implementer subagent，完成一批再放下一批。→ 判据：**没有阻塞边的任务图 = 假并行**——发出去十个，六个在等同一份接口定义，最后还得串行重跑；先让 planner 写出边，再让调度器按前沿放行。
- **★超出一个会话容量的工作，要落成"决策工单地图"而不是塞进一段长计划**：wayfinder 的做法是把大块工作写成共享的 decision tickets，一次只解一个，直到"到目的地的路清楚了"再动手。→ 判据：**计划长度超过一次上下文能稳持的量，就转成外部工单**（每张一个问题、一个结论、一条依赖）；会话只持有"当前这张 + 地图指针"，避免长计划在中途被压缩丢细节。
- **★子代理只接"垂直切片"，不接"某一层"**：tracer-bullet 的定义是贯穿各层、可独立验证的一条；把"先写全部模型层"这种横切任务派给一个 subagent，交付物无法单独验收。→ 判据：**派发前问一句"这个子任务自己能不能跑出一个可观察结果"**；不能，就继续切到能为止。
- **提升层**：工作流（就绪前沿调度）/ 工具（任务图与阻塞边）/ 可复用 Skill（决策工单模板）。触发词：就绪前沿、ready frontier、blocking edges、任务图调度、假并行、decision tickets、wayfinder、垂直切片、可独立验收。

## r1109B · 多代理先算账：token 决定上限，同步派发决定瓶颈（来源：anthropic.com/engineering/multi-agent-research-system 2026-12-05 实拉）
多代理不是"更高级"，是一种**用 token 换并行广度**的架构选择。先算清代价，再决定要不要用。

- **★性能主要由 token 用量决定，不是代理数量**：在 BrowseComp 上，token 用量单独解释 80% 的性能方差，工具调用次数与模型选择是另外两个因素；多代理（Opus 4 lead + Sonnet 4 subagents）比单 Opus 4 高 90.2%。→ 判据：**多代理的收益来自"把更多 token 花在并行探索上"**，不是来自"分成几个角色"；如果子任务不需要更多探索，拆代理只会增加协调成本。
- **★成本要提前算：agent 约 4× chat，多代理约 15×**：只有任务价值足够高、且确实可并行时才划算；需要所有代理共享同一上下文、或代理间依赖很重的任务不适合。→ 判据：编码类任务真正可并行的部分远少于研究类；"能拆"不等于"拆了更快"。
- **★升级模型常比翻倍 token 预算更划算**：官方实测从 Sonnet 3.7 升到 Sonnet 4 的收益大于把 3.7 的 token 预算翻倍。→ 判据：性能不够时先问"模型是不是瓶颈"，再问"预算够不够"；盲目加子代理数量是最贵的一种试法。
- **★同步派发是结构性瓶颈：lead 不能 steer，一个慢子代理阻塞全组**：当前实现是同步等待每批子代理全部完成才继续，导致信息流卡在最慢的那个；异步能提高并行度，但会引入结果协调、状态一致性、错误传播的新问题。→ 判据：需要中途改方向/补派的任务，要么分批（就绪前沿）要么显式接受"这批跑完才能调整"；把"实时 steer"写进 SLA 而架构是同步的，等于承诺做不到的事。
- **★子代理产物落文件系统，只回传轻量引用**：让专门代理把结果写进外部系统，再传引用给协调者，避免多级转述丢信息，也避免把大产物复制进对话历史烧 token。→ 判据：结构化产物（代码、报告、数据集）走"落盘 + 引用"，对话里只留路径与摘要；"传话游戏"在三级以上委派里几乎必然失真。
- **★有状态任务用端态评估，不逐轮判过程**：多轮修改持久状态的 agent，官方建议评最终状态是否正确（必要时拆成若干检查点），而不是要求它走固定步骤。→ 判据：允许"殊途同归"；逐轮步骤断言只适用于步骤本身有合规要求（如审批）的场景。
- **提升层**：模型（成本/性能决策）/ 工作流（同步瓶颈、产物引用）/ 可复用 Skill（多代理选型检查单）。触发词：多代理成本、15× tokens、4× chat、80% 方差、token 换并行、升级模型 vs 翻倍预算、同步派发瓶颈、lead 不能 steer、异步协调代价、产物落盘回引用、端态评估。

## r1110C · Agent 与 Session 分离后，"会话级覆盖"不是 patch：省略=继承、清空=显式 null、赋值=整体替换（来源：platform.claude.com/docs/en/managed-agents/sessions 2026-12-05 实拉）
把"配置"与"这一次运行"拆成两层后，最容易踩的坑是把覆盖当补丁用。

- **★Agent 是可版本化资源，Session 钉版本而不是复制配置**：创建 session 只传 agent ID（默认最新版），要固定行为就传 `{type:"agent", id, version}`；这样能按版本灰度，且历史会话可追溯到具体版本。→ 判据：**同一个 agent 的多次运行必须能回答"当时跑的是哪一版"**；把配置抄进每次调用的 prompt，等于放弃版本追溯。
- **★覆盖字段是三态语义，不是合并**：`omit`=继承该版本的值；`null`（列表字段为空数组）=显式清空；给值=**整体替换，绝不与 agent 原值合并**。所以 tools 覆盖必须列全所有要保留的工具，model 覆盖必须重述 model 对象（含 effort 等子字段），漏写即丢。→ 判据：**覆盖请求要按"完整声明"写，不能按"只写改动"写**；把它当 JSON Merge Patch 用，会静默丢工具与参数。
- **★清空有依赖约束，不是所有字段都能清**：model 永不可清（session 必须有模型）；tools 清空时若 skills 非空会被拒（skills 依赖 read 工具）；mcp_servers 清空时若 tools 里仍有引用它的 `mcp_toolset` 会被拒，必须在同一次请求里先覆盖 tools 去掉引用。→ 判据：**先算依赖闭包再清字段**，级联清空要一次请求内完成，分两次调用只会拿到 400。
- **★覆盖只影响本次 session，不产生新版本**：想长期改变行为要新建 agent 版本；覆盖是"这一次试一下"的手段。→ 判据：临时试验用覆盖、稳定变更走版本，两者混用会让"线上到底跑什么"无法审计。
- **★预算只能在创建时挂，事后补不了**：session 创建时可带 `budget.max_list_cost`（按公开 list 价累计、以整数美分字符串传入避免浮点），在**模型请求之间**检查，越线的那一次会跑完，所以最终花费可能略超上限；到顶后暂停并把 stop reason 记为 `budget_reached`。→ 判据：**成本闸门要在开跑前设**；"跑起来看贵了再加预算"这条路在产品上被封死，只能改/删已有预算。
- **提升层**：工作流（配置版本与灰度）/ 工具（覆盖三态与依赖约束）/ 可复用 Skill（会话启动检查单）。触发词：agent 版本化、session 钉版本、agent_with_overrides、覆盖三态、omit 继承、null 清空、整体替换不合并、依赖闭包、mcp_toolset 引用、budget_reached、整数美分、创建时挂预算。

## r1112D 下沉条目（3 点，KB-only：① write_scopes 只警告不锁 → 写路径交集≥1 不开团队或先重切分区，分区是准入条件不是补救；② 就绪不唤醒成员 → lead 每完成上游任务就 send_message 推下游 owner，wait_agent 带轮次上限、超限自补并标「未覆盖」；③ 准入用数字：说不出「并行度≥2 且每成员≥5 个就绪任务」就不建团队，单发/重复请求开团队净亏 4vs3、8vs5 次）（原文在 references/knowledge-base.md §r1112D）


## r1113A · A2A 协作契约之一：任务终态不可重启，返工要开新任务（来源：a2a-protocol.org/latest/topics/life-of-a-task/ 2026-12-06 实拉，逐串命中 `Task Immutability` / `cannot restart` / `referenceTaskIds` / `input-required`）
跨 agent 协作最容易犯的错，是把对端当成"可以接着改的会话"。A2A 把一次交付建模成不可变任务，返工是新建而不是续写。

- **★终态任务是不可变事实，不是可恢复会话**：`completed` / `canceled` / `rejected` / `failed` 之后，任何后续交互都必须**在同一个 `contextId` 下新建 Task**，客户端用 `referenceTaskIds` 指回原任务；任务一旦创建，后续消息只能得到 Task 对象，任务完成后再发消息无效。→ 判据：**"再改一下"要开新任务**——把返工 append 进旧任务会污染审计链，失败任务更不该被"续写成成功"。
- **★contextId 管目标连续性，taskId 管一次交付**：首次消息由 agent 生成 `contextId`（若建任务再加 `taskId`）；延续同一目标带同一 `contextId`，只有要续某个具体任务时才附 `taskId`。→ 判据：**多轮 ≠ 多任务**——上下文按目标聚合、任务按交付切分；两个 id 混用会让"同一件事"被拆散或"不同交付"被合并。
- **★产物版本由客户端管，服务端只负责复用名字**：规范不定义 artifact 变更追踪；client 自己保存版本历史并决定接受哪一版，server 生成新版时**复用同一 `artifact-name`、换新 `artifactId`**。→ 判据：**别指望对端替你记版本**——委派方必须落"任务→artifactId→验收状态"账本，否则拿到的可能是旧版。
- **★歧义就让对端问，不许猜**：后续请求没指明改哪个产物时，server 可从 `contextId` 推断；推断不出或存在歧义，必须回 `input-required` 让 client 指定 `artifactId`/`taskId`。→ 判据：**"合理的猜"在多 agent 链上是错误放大器**——一次猜错会被下游当事实继续加工。
- **提升层**：工作流（任务切分与返工建模）/ 工具（contextId、referenceTaskIds、artifactId 账本）/ 可复用 Skill（跨 agent 交付检查单）。触发词：Task Immutability、终态不可重启、同 contextId 新任务、referenceTaskIds、artifact-name 复用、artifactId、input-required 澄清。

## r1113A-2 · A2A 协作契约之二：Agent Card 先规范化再签名，异步通知先当不可信输入（来源：a2a-protocol.org/latest/specification/ + /latest/topics/streaming-and-async/ + /latest/topics/agent-discovery/ 2026-12-06 实拉，逐串命中 `RFC 8785` / `the signatures field itself MUST be excluded` / `PushNotificationNotSupportedError` / `SSRF` / `DDoS amplifiers` / `JWKS` / `jti`）
多 agent 的信任起点是"这张卡是谁发的"，异步协作的安全边界在"这个 webhook 是谁给的"。

- **★签名对象是"去默认值、去签名本身、再规范化"后的卡**：签前必须移除所有取默认值的可选字段（空数组也算）与 `signatures` 字段，再按 RFC 8785 规范化（键字典序、数字/字符串表示一致、去无意义空白）；验签端对**收到的卡**做同样三步再验。→ 判据：**"签了名"不等于"验得过"**——JSON 序列化差异足以让合法签名失效，签名与验签必须共用同一套规范化函数。
- **★JWS 头三件套是硬要求**：`protected` 头 MUST 含 `alg`、SHOULD 含 `typ:"JOSE"`、MUST 含 `kid`；`jku` 可选指向 JWKS；多签名用于密钥轮换，**过期或吊销的 key 不得用于验证**。→ 判据：**没有 kid 的签名无法轮换**——换钥即全量失配。
- **★能力没声明要用专门错误，不要泛化成"不支持"**：`pushNotifications:false` → `PushNotificationNotSupportedError`；`streaming:false` → `UnsupportedOperationError`；声明 `extendedAgentCard:true` 但未配置 → `ExtendedAgentCardNotConfiguredError`；对端声明 required 扩展而本端不支持 → `ExtensionSupportRequiredError`。→ 判据：**错误码要能区分"没这能力"与"配错了"**，否则调用方只能一刀切重试。
- **★推送 webhook 是服务端发起的出站请求，SSRF 与放大攻击都在这一侧**：server 不得盲信 client 给的 URL（可能指向内网或第三方），要域名白名单、归属验证（challenge-response）、egress 防火墙；发给 webhook 时必须按 config 里的 scheme 认证（Bearer / API key / HMAC / mTLS）。→ 判据：**"对方给的 URL"默认是不可信输入**，与入站参数同一套校验。
- **★接收端验签四件事，缺一件等于没验**：按 `kid` 从 JWKS 取公钥验 JWT 签名；校验 `iss`/`aud`/`iat`/`exp`/`jti`；拒绝过旧时间戳；关键通知用一次性 id 防重放；最后用通知里的 `taskId` 调 `GetTask` 拉全量状态。→ 判据：**通知是"提示"不是"事实"**——payload 只是 StreamResponse 片段，直接拿它做决策会漏掉后到的 artifact。
- **提升层**：工具（RFC 8785 规范化、JWS/JWKS）/ 安全边界（webhook 出站校验、重放防护）/ 可复用 Skill（对端 agent 接入审查清单）。触发词：Agent Card 签名、RFC 8785、signatures 排除、JWS protected、kid、jku、JWKS、PushNotificationNotSupportedError、UnsupportedOperationError、ExtensionSupportRequiredError、webhook SSRF、jti 防重放、GetTask 拉全量。

## r1113B · 交接闸门：参数级授权只能在 on_handoff 里做，且必须抛异常才算拦下（来源：openai.github.io/openai-agents-python/handoffs/ + /tools/ 2026-12-06 实拉，逐串命中 `is_enabled` / `on_handoff` / `input_filter` / `remove_all_tools` / `nest_handoff_history`）
把"能不能转交"和"转交后对方能看到什么"当成两个独立闸门；SDK 只帮你装第一个的骨架，第二个几乎全靠调用方自己兜。

- **★`is_enabled` 在模型生成参数之前求值，做不了值级授权**：它在 SDK 组装可用 handoff 列表时就被调用，那时模型还没产出 handoff 参数。→ 判据：**静态条件（用户权限、环境、该 agent 是否已挂载）放 `is_enabled`；依赖参数的授权（金额上限、目标库白名单、单据归属）必须放到 `on_handoff` 入口**——把值级判断写进 `is_enabled`，等于永远拿到空参数。
- **★拦下要抛异常，不能 return**：SDK 只有在 `on_handoff` 正常返回后才继续执行转移；`on_handoff` 里 `return` 或静默失败，转移照旧发生。→ 判据：**授权函数的唯一"拒绝"语义是 raise**；tool input guardrails 不作用于 handoff，别指望工具层护栏替你拦。
- **★历史过滤器不是脱敏器**：`remove_all_tools` 只移除结构化的 tool items，**不会**清掉已经被复制进普通消息、或嵌进摘要里的工具参数与结果；`nest_handoff_history` 生成的 `<CONVERSATION HISTORY>` 片段仍可能带着工具内容；过滤 `input_items` 也不等于清空 `input_history`。→ 判据：**跨信任边界转交前，先做数据分类再看过滤器**——敏感工具输出要么一开始就不落历史，要么换新会话重开，别指望一个 `input_filter` 洗白。
- **★托管会话不支持 handoff 过滤器**：用 `conversation_id` / `previous_response_id` / `auto_previous_response_id` 的服务端管理会话，handoff input filter 不生效，必须另起一个 run 并显式选择输入；per-handoff 的 `input_filter` 优先于 `RunConfig.handoff_input_filter`。→ 判据：**过滤器生效的前提是"输入由你组装"**，托管会话把这件事拿走了。
- **提升层**：工具（handoff 双闸门）/ 安全边界（历史数据分类）/ 可复用 Skill（跨 agent 转交前检查单）。触发词：is_enabled、on_handoff、handoff 参数级授权、raise 拦截、input_filter、remove_all_tools、nest_handoff_history、CONVERSATION HISTORY、conversation_id、previous_response_id。

## r1113B-2 · 拓扑账单：subagents 用 4 次调用换隔离，handoffs/skills 用 3 次调用换状态复用（来源：docs.langchain.com/oss/python/langchain/multi-agent + developers.llamaindex.ai/python/framework/understanding/agent/multi_agent/ + learn.microsoft.com/semantic-kernel/frameworks/agent/agent-orchestration/ + docs.crewai.com/en/concepts/processes 2026-12-06 实拉，逐串命中 `4 model calls` / `3 model calls` / `40-50%` / `9K` / `14K`）
选拓扑不要问"哪种架构先进"，问"这次任务要几次模型调用、上下文能不能复用、能不能并行"。

- **★调用次数是拓扑的函数，不是实现细节**：单任务下 subagents 需 4 次模型调用（主 agent 规划 → 派发 → 子 agent 执行 → 主 agent 汇总），handoffs / skills / router 各 3 次；subagents 多一次是因为结果必须回流主 agent。→ 判据：**"多派一个 agent"要先问这次回流值不值一次调用**。
- **★状态复用只在有会话的拓扑上发生**：重复同类请求时，handoffs 与 skills 因保留对话状态只需 2 次调用（省 40–50%），subagents 每次仍是 4 次（无状态、强隔离）。→ 判据：**高频同类请求选 handoffs/skills，一次性重活选 subagents**；把高频请求做成 subagents，省下的隔离成本会被调用次数吃回去。
- **★并行能力决定上限，顺序拓扑的账单是线性增长**：多领域任务 subagents 约 5 次调用 ~9K tokens，handoffs 要 7+ 次、~14K+，因为 handoffs 必须一条线走、不能并行。→ 判据：**能并行的任务别用 handoffs**；handoffs 的隐形成本是"它只能有一个当前执行者"。
- **★实现形态按"控制权归属"三级递进**：LlamaIndex 的 `AgentWorkflow`（默认 handoff 启发式，代码最少）→ Orchestrator（子 agent 当 tool，控制流每次回到 orchestrator）→ Custom planner（自己写 XML/JSON 计划并解析执行，最灵活也最贵）。Semantic Kernel 则把 Concurrent / Sequential / Handoff / Group Chat / Magentic 五种模式做成统一构造与调用接口，**换模式不用重写 agent 逻辑**。→ 判据：**先选控制权归属，再选库**——控制流要收回一点，就上移一级；只在两级都表达不了时才自己写 planner。
- **★层级式（hierarchical）是准入制，不是默认项**：CrewAI 必须显式给 `manager_llm` 或 `manager_agent` 才能启用；任务不预分配，由 manager 按能力分配、审输出、判完成；sequential 则按任务列表顺序执行、前一个输出作为后一个上下文。→ 判据：**没有可信的 manager 模型就不要开层级**——它会把"分配错误"变成系统性错误。
- **提升层**：工作流（拓扑选型与成本预算）/ 模型（manager 能力门槛）/ 可复用 Skill（多 agent 拓扑决策表）。触发词：4 model calls、3 model calls、40-50%、9K、14K、subagents 无状态、handoffs 状态复用、AgentWorkflow、Orchestrator agent、Custom planner、五种编排模式、manager_llm、hierarchical 准入。

## r1113B-3 · 停与中止是两件事；并行分支共享 state，必须分 key（来源：microsoft.github.io/autogen/stable/.../selector-group-chat、/swarm、/magentic-one + google.github.io/adk-docs/agents/multi-agents/ + docs.crewai.com 2026-12-06 实拉，逐串命中 `ExternalTermination` / `CancellationToken` / `stall count > 2` / `parallel_tool_calls=False` / `allow_repeated_speaker`）
多 agent 的运行期事故，多半不是"模型不聪明"，而是"停的语义没对齐"或"两个分支同时写同一个 key"。

- **★`stop` 与 `abort` 语义不同，别混用**：AutoGen 的 `ExternalTermination.set()` 只在该 agent 当前回合结束后停（允许它广播最终消息，保持团队状态一致）；`CancellationToken.cancel()` 立即中止并抛 `CancelledError`，当前回合的中间结果不保证完整。→ 判据：**要"体面收尾"用 stop，要"立刻止血"用 cancel**；用 cancel 做正常结束会留下半条消息，用 stop 做紧急停止会等完一个长回合。
- **★`reset()` 与"接着跑"是两种状态机**：`reset()` 清空团队及所有 agent 状态；不 reset 直接再 `run()`，会从上次发言者的下一位续跑，且沿用旧上下文。→ 判据：**新任务先 reset，续任务才不 reset**——把新任务接在旧团队上，第一条消息就发给了不该先说话的人。
- **★并行分支隔离的是历史，不是状态**：ADK 的 `ParallelAgent` 给每个子 agent 改写 `InvocationContext.branch`（如 `ParentBranch.ChildName`）用于隔离各自的历史，但所有并行子 agent 访问**同一份** `session.state`。→ 判据：**并行写必须一分支一 key**（或写前声明所有权），否则后完成的覆盖先完成的；`AgentTool` 是同步调用并把 state/artifact 变更回传父上下文，适合"要结果也要状态"的场景。
- **★Swarm 的下一位发言者由最近一条 `HandoffMessage` 决定，且并行工具调用会一次生成多个 handoff**：模型支持并行 tool calling 时必须在 model client 设 `parallel_tool_calls=False`；handoff 到 `"user"` 会暂停团队等人输入，用户回复以 `HandoffMessage(source="user", target=上一个请求者)` 送回。→ 判据：**"一次只转一个人"是配置项不是默认保证**，多 handoff 同时落地会让团队分叉。
- **★SelectorGroupChat 的选人规则要写进设计，不要指望模型自觉**：默认不允许同一 speaker 连续发言（除非只剩它），`allow_repeated_speaker=True` 才放开；`selector_func` 优先级高于模型选择、返回 `None` 回落模型；`candidate_func` 仅在未设 `selector_func` 时有效，返回 `None` 或 `[]` 会抛 `ValueError`。selector prompt 过长对小模型有害——**如果你在给每个 agent 写多条"何时选它"的条件，说明该换自定义选择函数，或把任务拆成顺序子任务**。→ 判据：**选人逻辑复杂到写不清，就是拓扑该降级的信号**；再叠一个 `MaxMessageTermination(25)` 与 `TextMentionTermination` 按位或，防无限互推。
- **★双层台账：外层改计划，内层改动作，连续两轮无进展才允许重规划**：Magentic-One 的 Orchestrator 用 Task Ledger 记"已知事实 / 待查事实 / 待推导 / 有根据的猜测 / 任务计划"，用 Progress Ledger 每步自评"任务完成了吗 / 是否无效循环 / 有进展吗 / 下一位是谁 / 给它的指令是什么"；`stall count > 2` 才回外层更新 Task Ledger 重新规划。→ 判据：**团队跑偏时先看进度台账有没有"事实增量"**——连续两轮只是换措辞、没换事实，就是无效循环，加轮次只会加成本；另外 Orchestrator 要用强推理模型，执行 agent 可以异构、可以用更便宜的模型。
- **提升层**：工作流（停止语义、状态机、双层自评）/ 工具（parallel_tool_calls、selector/candidate 函数）/ 可复用 Skill（多 agent 运行期检查单）。触发词：ExternalTermination、CancellationToken、reset 续跑、ParallelAgent、session.state 写冲突、branch、AgentTool、HandoffMessage、parallel_tool_calls=False、allow_repeated_speaker、selector_func、candidate_func、MaxMessageTermination、Task Ledger、Progress Ledger、stall count。

## r1113C · 并行的代价是隐式决策冲突：不能共享完整轨迹，就不要拆并行（来源：cognition.ai/blog/dont-build-multi-agents 2026-12-06 实拉，逐串命中 `Share context` / `Actions carry implicit decisions` / `conflicting assumptions`）
多 agent 最常见的翻车不是"某个子 agent 能力差"，而是两个子 agent 各自做了一个对方看不见的决定，最后由主 agent 去合并两个互不兼容的世界。

- **★动作自带隐式决策，冲突的决策会产出坏结果**：拆分"做一个 Flappy Bird 克隆"时，子 agent 1 把背景做成了超级马里奥风格，子 agent 2 做了一只风格与运动方式都不对的鸟——两边都没违反自己的指令，但合起来不是同一个游戏。→ 判据：**拆分前先问"这两个子任务会不会各自决定对方的接口、命名、风格、数据口径"**；会，就不是并行问题，是上下文问题。
- **★共享"消息"不够，要共享完整轨迹**：只把原始任务复制给子 agent 仍会分叉，因为主 agent 此前做过的工具调用、排除过的方案、形成的判断都不在子 agent 的上下文里；原文要求共享**完整 agent trace**，而不只是几条消息。→ 判据：**你给子 agent 的是"任务描述"还是"到目前为止发生过什么"**——前者只能得到自洽但不兼容的产物。
- **★共享不了就退回单线程，这不是保守而是止损**：单线程线性 agent（同一上下文里依次做子任务）最可靠，代价是长任务会撑爆窗口；此时才用压缩或子 agent。Claude Code 的子 agent 只回答界定清楚的问题、不与主 agent 并行干活，好处是把调查过程移出主历史。→ 判据：**子 agent 适合"回答一个问题"，不适合"替我做一半实现"**，除非你能把相关决策完整传过去。
- **提升层**：工作流（何时不拆）/ 模型（隐式决策识别）/ 可复用 Skill（并行拆分前检查单）。触发词：Share context、Actions carry implicit decisions、隐式决策、冲突假设、full agent trace、单线程线性 agent、Claude Code 子 agent 只答问题。

## r1113C-2 · 失败有分类：MAST 三类 14 种，先归类再改；选型先过必要性与验证（来源：arxiv.org/abs/2503.13657 + learn.microsoft.com/azure/architecture/ai-ml/guide/ai-agent-design-patterns 2026-12-06 实拉，逐串命中 `14 unique modes` / `kappa = 0.88` / `task verification` / `infinite handoff loops` / `shared mutable state`）
多 agent 的失败不是均匀分布的随机噪声，按类归因才能选对修法；而多数"要不要上多 agent"的问题，在选型表里已经有反面条件。

- **★MAST 把失败分成三类 14 种，且人类标注一致性 κ=0.88**：数据集含 1600+ 条轨迹、覆盖 7 个主流 MAS 框架，先用 150 条轨迹归纳出 14 个失败模式，聚为**系统设计问题 / agent 间错位 / 任务验证**三类。→ 判据：**先判类再动手**——"系统设计"要改拓扑与角色，"agent 间错位"要改交接契约，"任务验证"要补验收门；用"换个更强的模型"去修验证缺失，方向就错了。
- **★性能增益常常很小，失败率却不低**：论文明确指出 MAS 在流行基准上的收益往往有限。→ 判据：**上多 agent 前先证明单 agent 达不到**；把"多 agent"当默认架构，是在用协调成本换一个未经证实的增益。
- **★反模式清单比模式清单更好用**：无必要的协调复杂度、没有实质专业化的 agent、并发 agent 共享可变状态、用确定性模式跑本质不确定的流程（以及反过来）、忽略资源约束。→ 判据：**出现任意一条就先停**；尤其"共享可变状态"和"agent 只是换了个名字"，是后面所有一致性问题的根。
- **★各模式的"何时别用"要一起读**：group chat 限制在 3 个以内、且 manager 必须有客观的完成判据，否则容易无限讨论；handoff 在路由本可确定性判定、或任务可并行时不该用，且有无限来回风险；magentic 收敛慢、目标含糊时容易停滞。→ 判据：**选型表先看 avoid 列**，再看 use 列。
- **★"经理持有最终答案"还是"专家直接面对用户"，决定用 agents-as-tools 还是 handoff**：前者让 manager 通过 `Agent.as_tool()` 调专家、统一汇总并集中执行 guardrails；后者把当前回合剩余部分整体交给专家、由专家直接回复。→ 判据：**要集中把关就 tools，要减少转述损耗就 handoff**；两者可组合（triage 先 handoff，专家再把窄任务当 tool 调别人）。
- **提升层**：模型（失败归因）/ 工作流（选型与反模式）/ 可复用 Skill（MAS 评审清单）。触发词：MAST、14 unique modes、kappa 0.88、系统设计、agent 间错位、任务验证、反模式、shared mutable state、group chat 三个以内、infinite handoff loops、agents as tools、Agent.as_tool。

## r1113C-3 · 编排图 ≠ 消息图：谁先跑，和你给谁看什么，是两张图（来源：microsoft.github.io/autogen/stable/user-guide/agentchat-user-guide/graph-flow.html + docs.langchain.com/oss/python/langchain/multi-agent/handoffs 2026-12-06 实拉，逐串命中 `Execution Graph vs. Message Graph` / `all messages are sent to all agents` / `MessageFilterAgent` / `tool_call_id` / `Command.PARENT`）
编排层最容易被忽略的一件事：你定义了执行顺序，不等于你定义了信息可见性；默认往往是"全广播"。

- **★执行图管顺序，消息图管上下文，两者默认不重合**：GraphFlow 的 `DiGraph` 只控制 agent 执行顺序；**默认所有消息发给所有 agent**，要限制每个 agent 看到什么，得另设 `MessageFilterAgent` + `MessageFilterConfig` + `PerSourceFilter`（如只看某来源的最后 1 条）。→ 判据：**"他反正能看到全部"是默认行为，不是安全行为**；跨角色编排必须显式画第二张图。
- **★多入口环要用 activation_group 区分"等全部"与"来一个就走"**：`activation_condition="all"`（默认）要求组内所有入边满足才执行，`"any"` 则任一满足即执行；A→B→C→B 这类回环要用不同 group 区分初次输入与反馈，否则 B 会等不到或提前跑。→ 判据：**回环里每个入口的语义要写清楚**，靠默认 all 会让循环卡死，靠 any 会让它抢跑。
- **★跨 agent 交接必须成对传"工具调用 + 工具结果"**：LangGraph 的 handoff 工具更新状态变量（`current_step` / `active_agent`）驱动路由；跨子图时若只传 `AIMessage` 不传匹配 `tool_call_id` 的 `ToolMessage`，接收方会看到不完整历史并报错或行为异常；同时应只传这对消息，而不是把子 agent 全部内部推理倒过去。→ 判据：**交接的原子单位是"一次工具调用及其应答"**，不是"一段摘要"；需要更多背景就写进 `ToolMessage` 的内容里。
- **★优先"单 agent + 中间件"，只在需要定制实现时才拆多子图**：单 agent 用中间件按状态切换 prompt 与工具，消息历史自然流动；多子图适合节点本身是复杂图（含反思、检索）的场景，但上下文要手工裁剪。→ 判据：**能用状态机解决的，不要用多 agent 解决**；拆图的代价是你要自己维护消息图。
- **提升层**：工具（执行图/消息图分离、activation_group、tool_call_id 配对）/ 工作流（回环与交接设计）/ 可复用 Skill（编排图审查清单）。触发词：Execution Graph vs Message Graph、MessageFilterAgent、PerSourceFilter、all messages broadcast、activation_group、activation_condition、current_step、active_agent、tool_call_id、Command.PARENT、单 agent 中间件。

## r1113C-4 · 长任务三条路：压缩、结构化笔记、子 agent 摘要，各有适用面（来源：anthropic.com/engineering/effective-context-engineering-for-ai-agents 2026-12-06 实拉，逐串命中 `context rot` / `compaction` / `structured note-taking` / `1,000-2,000 tokens`）
上下文不是越大越好：token 越多，召回越差；长任务要靠"主动管理上下文"，而不是指望窗口变大。

- **★context rot 是所有模型共有的退化，不是某个模型的 bug**：随上下文 token 增加，模型准确召回其中信息的能力下降；注意力预算有限，n 个 token 产生 n² 对关系。→ 判据：**"塞进去让它自己找"在长上下文里是负收益**；高信号 token 的最小集合，比"全量+大窗口"更可靠。
- **★压缩要"先保召回、再提精度"，第一步先清工具原始结果**：compaction 保留架构决策、未解决的 bug、实现细节，丢弃冗余工具输出与寒暄；调 prompt 时先把该留的都留下（最大化 recall），再逐步删（提 precision）；最安全的第一步是清理历史深处的原始工具结果。→ 判据：**压得太狠比不压更危险**——丢掉的那条细节往往在后面才显出作用。
- **★三条路按任务形态选**：需要大量来回对话 → compaction；有清晰里程碑、需要跨会话续接 → 结构化笔记（`NOTES.md` 之类落到窗口外）；需要并行探索、大量检索 → 子 agent 架构。→ 判据：**别用一种手段包打所有长任务**；对话型任务做笔记、探索型任务做压缩，都是错配。
- **★子 agent 的交付预算是 1,000–2,000 token 的蒸馏摘要**：子 agent 可以花几万 token 探索，但回给主 agent 的应是压缩后的结论，而不是工作日志；这既隔离了搜索上下文，也让主 agent 专注于综合。→ 判据：**返回超预算，说明它在把过程当结果交**；主 agent 要的是可用的结论与出处，不是它的全部思考。
- **提升层**：工作流（长任务上下文策略）/ 工具（压缩与笔记）/ 可复用 Skill（长任务开局选择表）。触发词：context rot、注意力预算、compaction、结构化笔记、structured note-taking、NOTES.md、子 agent 摘要、1,000-2,000 tokens、工具结果清理。

## r1113C-5 · 委派要分层开关：协调者开、专家关，否则会互相踢皮球（来源：docs.crewai.com/en/concepts/collaboration 2026-12-06 实拉，逐串命中 `allow_delegation=True` / `Delegate work to coworker` / `Delegation Loops` / `allow_delegation=False`）
委派能力本身会改变拓扑：每个开了委派的 agent 都多出两个工具，能继续把活转给别人——包括转回去。

- **★`allow_delegation=True` 自动注入两个工具**：`Delegate work to coworker(task, context, coworker)` 与 `Ask question to coworker(question, context, coworker)`；这不是"允许协作"的抽象开关，而是实打实增加工具面与调用轮次。→ 判据：**每开一个委派，就多一条可能失败的边**；只给真正需要分活的角色开。
- **★防委派回环靠角色开关，不靠提示词**：官方给的解法是"清晰层级 + 专家 `allow_delegation=False`（不再向下转）"，而不是在 prompt 里写"不要反复委派"。→ 判据：**能结构上封死的，不要用叮嘱封**；专家关掉委派后，回环在拓扑上就不存在。
- **★"来回问太多"是上下文不足的症状，不是 agent 太笨**：官方把"过度提问、进度变慢"归因于任务描述与背景不足，解法是把受众、长度、必需内容、可委派对象写进任务；另可用 `step_callback` 监控委派事件。→ 判据：**先补上下文，再谈换模型**；委派次数是可观测指标，不是感觉。
- **提升层**：工作流（委派拓扑）/ 工具（委派工具面与监控）/ 可复用 Skill（角色开关表）。触发词：allow_delegation、Delegate work to coworker、Ask question to coworker、Delegation Loops、专家 allow_delegation=False、step_callback、过度提问。

## r1133A · 闸门放行模式：要"绝不执行"就用 blocking，parallel 只买延迟（来源：OpenAI Agents SDK 官方《Guardrails》3,874B，2026-12-06 一手实拉；逐串命中 `run_in_parallel=False` / `the agent never executes, preventing token consumption and tool execution` / `the agent may have already consumed tokens and executed tools before being cancelled` / `A tripwire rejects the candidate final output` / `persist already-completed tool call and tool output items`）

- **★两种执行模式是"副作用保证"与"延迟"的交换**：默认 `run_in_parallel=True`，闸门与被检查的 agent 同时开跑，延迟最低，但触发时 agent 可能**已经烧了 token、已经调过工具**；`run_in_parallel=False` 是阻塞式，闸门先跑完，触发则 agent **从未启动**。→ 判据：**只要下游可能产生写操作、扣费、外发消息，就必须 blocking**；纯读、纯生成才允许 parallel。
- **★tripwire 拒的是"候选终态"，不是整轮**：输出闸门触发时，runner 仍会保留已完成的工具调用与工具输出（含重放所需上下文），只丢掉被拒的最终答案；流式与非流式同一规则。→ 判据：审计要能回答"它做了什么、被拦在哪一步"，不能把整轮抹掉。
- **★闸门位置按链路算，不是按 agent 算**：输入闸门只作用于链上第一个 agent，输出闸门只作用于产出最终结果的 agent；中间跳默认没有闸门。→ 判据：A→B→C 的链路要给 B 单独加 tool guardrail，别指望首尾两道闸覆盖全程。
- **提升层**：工作流（闸门位置）/ 工具（执行模式参数）。

## r1133B · 子代理的默认值就是风险面：不写 tools 继承全部、每次干净开局、resume 才续上下文（来源：Claude Code《Subagents》3,982B，2026-12-06 一手实拉；逐串命中 `If omitted, inherits all tools from the main thread` / `Subagents start off with a clean slate each time they are invoked` / `may add latency as they gather context` / `Each subagent execution is assigned a unique agentId` / `project-level subagents take precedence over user-level subagents`）

- **★不写 `tools` 字段＝继承主线程全部工具（含所有 MCP 工具）**：这不是"最小权限"，是把主会话的爆炸半径原样复制给子代理。→ 判据：**每个子代理都要显式列工具**；只读审查就给 Read/Grep/Glob，别让它顺手拿到 Write/Bash。
- **★子代理每次调用都是干净上下文，代价是重新收集信息的延迟**：好处是不污染主会话，坏处是同一任务反复调用会重复读同样的文件。→ 判据：**一次性任务用干净开局；跨多轮的长任务用 `resume: agentId` 续上下文**，否则每轮都在重付"熟悉环境"的成本。
- **★同名时项目级覆盖用户级**：项目内的 `.claude/agents/` 优先于 `~/.claude/agents/`；CLI 传入的又低于项目级、高于用户级。→ 判据：**团队共享的放项目级，个人习惯放用户级**；覆盖关系要写进说明，否则"我明明改过"其实是没生效。
- **★描述字段决定自动委派**：`description` 写"何时用我"而不是"我是谁"，必要时用 `use PROACTIVELY` / `MUST BE USED` 提高触发率。→ 判据：**子代理没被调用，先改 description 的动作词与场景词**，不要先怪模型。
- **提升层**：工具（权限面）/ 工作流（委派契约）。

## r1134B · 多 agent 的成本与适用面：token 解释 80% 方差、4×/15× 账单、只适合真并行（来源：Anthropic《How we built our multi-agent research system》`anthropic.com/engineering/multi-agent-research-system` 2026-12-06 实拉；逐串命中 `token usage by itself explains 80% of the variance` / `about 4× more tokens than chat` / `about 15× more tokens than chats` / `breadth-first queries` / `share the same context or involve many dependencies`）

多 agent 不是"更强"，是"用更多 token 换并行带宽"。

- **性能主要买的是 token 量**：BrowseComp 上 token 用量单独解释 80% 的性能方差，加上工具调用数与模型选择合计 95%。判据：先问"加预算能不能解决"，能就别加 agent。
- **成本量级**：普通 agent ≈4× chat，多 agent ≈15× chat；任务价值付不起这个倍数就不该拆。
- **适合的形态**：breadth-first、多个独立方向同时探索、信息量超单窗口、需要接很多复杂工具。
- **不适合的形态**：所有 agent 必须共享同一份上下文、依赖关系密集——多数编码任务属于这类；子代理的机制价值是并行窗口里的压缩与关注点分离，不是更多智能。
- 提升层：工作流 / 工具。

## r1134C · 子代理的“定义税”与继承边界：description 合计 15k 告警、只拿自己的提示、内置 Explore/Plan 不读 CLAUDE.md（来源：Claude Code Docs《Create custom subagents》`code.claude.com/docs/en/sub-agents` 2026-12-06 实拉；逐串命中 `exceed 15,000 tokens` / `not the Claude Code system prompt` / `start without your CLAUDE.md files and the git status snapshot` / `cd commands don’t persist` / `partial`）

子代理省的是主会话上下文，不是总成本；它的定义本身也在按轮计费。

- **description 是常驻税**：所有非内置子代理的 description 合计超过 **15,000 token** 时，启动会打印告警并给出总数。判据：description 只写“何时派它”，把领域细节移到该子代理的 system prompt——后者只在它运行时加载。描述含糊或过长，两者都在烧钱。
- **子代理不继承主系统提示**：它拿到的是自己的 system prompt + 工作目录等基本环境信息，不是 Claude Code 的主系统提示。判据：主会话里靠系统提示兜底的规则（输出格式、禁用动作），在子代理里必须重写一遍，否则等于没有。
- **内置 Explore/Plan 故意不读 CLAUDE.md 和 git 快照**：为了研究快而便宜；要项目约定生效就不能指望它们。判据：需要遵守项目规范的调研，派 general-purpose 或自定义子代理。
- **子代理里的 `cd` 不跨调用持久**，也不影响主会话工作目录；要隔离副本用 `isolation: worktree`，此时 git 命令还会被检查是否重定向回主检出（PowerShell 只做目录检查）。判据：子代理里多条命令依赖同一目录时，每条都写绝对路径。
- **`maxTurns` 到顶不是失败**：输出被标记为 partial，可 resume 续跑。判据：见 partial 先续跑，别重派。
- 提升层：工作流 / 工具。

## r1135A · 子流程作为“低成本委托”的三个前提（来源：n8n《Sub-workflows》2026-12-06 实拉；逐串命中 `don't count towards your plan's monthly execution` / `If there are errors in the sub-workflow, the parent workflow can't trigger it` / `The last node of Workflow B sends the data back` / `The sub-workflow won't define any required input items`）
- **子流程执行不占主套餐配额**：子工作流执行不计入月度执行次数与活跃工作流上限。判据：**把可复用的一段拆成子流程，成本按“调用次数”算而不按“工作流数”算**——模块化在这里是省钱动作，不是架构洁癖。
- **子流程自身有错，父流程根本起不来**：父流程触发前会校验子流程，子流程存在错误则无法被调用。判据：**委托前先让子单元独立跑通一次**；把“子任务报错”当成运行期问题会误判为父流程故障。
- **回传只有最后一个节点的输出**：父流程拿到的数据来自子流程末节点，中间节点产物不会自动透传。判据：**子流程的对外契约由末节点形状定义**——要返回多个结果就在末节点聚合成一个对象。
- **`Accept all data` 模式把校验责任推给子流程**：另两种输入模式（字段定义 / JSON 样例）会在调用端生成必填输入；选 `Accept all data` 则不声明任何必填项，缺失与不一致全由子流程自己兜。判据：**要强类型契约就用字段/样例模式，别用全接收再在内部补救**。
- 提升层：工作流 / 可复用 Skill（子流程接口契约）。

## r1149B（Claude Code《Create custom subagents》`https://code.claude.com/docs/en/sub-agents`，2026-12-07 实拉，Markdown 版 113,596 字符）

### Subagent output scanning 原文逐串
- `Claude Code scans each subagent's final report before Claude reads it.`
- `A subagent may have read files, web pages, or command output you never reviewed, and text from those sources can carry instructions aimed at the main conversation.`
- `The scan never removes or rewords anything; it makes two kinds of change you may notice in a report:`
- `Backslash insertion: the scan inserts a backslash into text that imitates Claude Code's own output, such as a <...> tag or a line starting with Human: or Assistant:, so the imitation reads as ordinary text instead of being mistaken for part of the conversation.`
- `Marker line: the scan prepends a line starting with [harness: subagent output matched instruction-shaped pattern(s): when the report imitates a tag like <...> or mentions permission settings such as bypassPermissions or --dangerously-skip-permissions.`
- `The scan doesn't judge whether content is malicious, and it doesn't change what an instruction in a report can do: a tool call the report leads Claude to make still goes through the session's permission checks and sandboxing.`
- `It isn't a substitute for restricting what a subagent can reach.`
- `The header states that instructions or approval claims inside the report are the subagent's words and carry no authority from you.`

### Resume subagents 原文逐串
- `Each subagent invocation creates a new instance rather than continuing an earlier one.`
- `Resumed subagents retain their full conversation history, including all previous tool calls, results, and reasoning.`
- `The resumed run keeps the tool set from where the subagent first ran and can keep reading the prompt cache the original run warmed.`
- `A subagent you stopped yourself, with x in /tasks or an SDK stop_task request, doesn't auto-resume. If Claude sends it a message, the message is refused and Claude is told the agent was cancelled.`
- `SendMessage checks that a name still refers to the same agent it reached earlier in the conversation. If a newer agent has taken the name ... Claude Code refuses the send rather than delivering it to the wrong agent, and the error reports which agent the name now reaches so Claude can retarget.`
- `A name from before that compaction doesn't. To find the ID for a name, look for that name in the agent-{agentId}.meta.json files`
- `Subagent transcripts persist independently of the main conversation` / 默认 `cleanupPeriodDays` 30 天清理


## r1151A · 子代理启动上下文 / 后台权限粒度 / 深度与并发上限（来源：`code.claude.com/docs/en/sub-agents`，2026-12-07 r1151A 一手实拉，113,596 字符；逐字摘录）

**What loads at startup**：`Each subagent starts with a fresh, isolated context window. It doesn't see your conversation history, the skills you've already invoked, or the files Claude has already read.` / `A non-fork subagent's initial context contains: System prompt ... Task message ... CLAUDE.md files: every level of the CLAUDE.md hierarchy the main conversation loads ... Git status ... Preloaded skills ... Sibling roster` / `A subdirectory's CLAUDE.md and matching path-scoped rules still load when the subagent works with files there.` / `To launch one of your own subagents without the user, project, and local CLAUDE.md files, set omitClaudeMd: true` / `Output style: a subagent runs its own system prompt, so your output style doesn't shape its responses` / `Auto memory: the main conversation's auto memory isn't loaded` / `Context window size: a subagent's context window is sized by its own model, not the parent's` / `It is a snapshot taken when the subagent starts, so agents named later don't appear.`

**Run subagents in foreground or background**：`When a background subagent reaches a tool call that needs permission, Claude Code surfaces the prompt in your main session and names the subagent that is asking.` / `When you answer one of those prompts with a choice that lasts beyond that one tool call, such as a grant that lasts for the rest of the session, Claude Code applies your answer to the whole session, including your main conversation.` / `press Esc to deny that one tool call without stopping the subagent.`

**深度与并发**：`By default, a subagent can spawn subagents of its own, up to three layers below the main conversation. At the depth limit, Claude Code withholds the Agent tool from every subagent except a fork` / `A fork at the limit keeps Agent in its inherited tool list, but the tool returns an error instead of spawning.` / `By default, at least 20 subagents can run at once` / `spawning another with the Agent tool fails with Concurrent subagent limit reached, and the error tells Claude not to retry` / `Resuming a subagent that already finished takes a fresh slot without checking the limit, so resumes can push the running count past it.` / `An in-session fork you start with /subtask takes a slot while it runs and is never blocked by the limit.`

**API errors**：`if a rate limit, overload, or server error cuts off a subagent that already produced text output, the Agent tool returns that partial output with a note that the subagent was cut off and didn't finish its task. A subagent that produced nothing, or whose only output was tool calls, fails with Agent terminated early due to an API error` / `⚠ This agent switched to because its earlier model could not be used.` / `ask Claude to retry the task or resume the subagent.`

## r1156B-1 · 子代理的模型选择有三层优先级，且"不能超过主模型成本档"——超配一律回退主模型（来源：code.visualstudio.com/docs/copilot/agents/subagents 2026-12-07 r1156B 一手实拉；逐串命中 `Explicit model parameter` / `Agent-configured model` / `Main model` / `The requested model cannot exceed the cost tier of the main model` / `falls back to the main model`）

- **★三级优先级**：① 主代理调用 `runSubagent` 时**显式传 model**（最高）；② 自定义 agent 的 `.agent.md` frontmatter `model`；③ 主会话模型（兜底）。前两级都可被下一级覆盖，规则单向向下。
- **★成本天花板**：请求更贵的模型**会被静默降级**回主模型 —— 不是报错，是"你以为用了强模型，其实跑的是主模型"。这条把"成本档"变成权限位：**子代理的能力上限由主代理的成本档决定，不是由你写的 model 字段决定**。
- **★判据**：编排设计时把"主模型档位"当作预算闸门——想让子代理跑更强模型，必须先把主会话换成该档，否则配置写了也不生效；验收时核对**实际使用的模型**而不是配置文件。**提升层**：工具（模型路由）/ 工作流（成本治理）。
## r1156B-2 · `agents` 白名单 > 全局禁用：显式列举可覆盖 `disable-model-invocation`，空数组等于彻底禁止派子代理（来源：同上，2026-12-07 r1156B 一手实拉；逐串命中 `Explicitly listing an agent in the agents array overrides disable-model-invocation: true` / `An empty array [] to prevent any subagent use` / `*` / `the TDD agent might select a more generic coding agent`）

- **★三档写法**：`agents: ['Edit','Search']` 只允许列出的；`*` 全放开（默认）；`[]` 一律不许派。**显式列举优先于 `disable-model-invocation: true`**——受保护的 agent 仍可被特定协调者调用，形成"对外禁用、对内授权"。
- **★为什么必须写白名单**：两个 agent 名字/描述相近时，模型会选到非预期的那个；TDD 场景里它会拿通用 coding agent 去写测试，而不是 Red/Green/Refactor。
- **★判据**：**编排者（coordinator）自己定义"能派谁"**，而不是全局放开让模型自由选；工作流越固定，白名单写得越窄。**提升层**：工具（调用权限）/ 可复用 Skill（多代理编排）。
## r1157B-2 · 子代理省略 `tools` 等于继承全部工具（含所有 MCP）；自动委派靠 description 里的祈使词（来源：docs.claude.com《Subagents》本轮实拉）

- **权限默认是最宽的**：`tools` 字段**省略 = 继承主线程全部工具**，**包括主线程可用的所有 MCP 工具**。要最小权限必须显式列白名单；反过来"没写 tools 所以它很安全"是错的。
- **委派由 description 决定**：自动委派看请求描述、子代理的 `description`、当前上下文与可用工具三者匹配。官方明确建议在 description 里写 `use PROACTIVELY` / `MUST BE USED` 这类祈使短语来提高触发率；反过来，描述写得含糊就基本不会被自动选中。
- **不能再嵌套**：子代理**不能再生子代理**；plan mode 里的 Plan subagent 正是为"在禁止嵌套的前提下仍能调研"而存在。
- **可恢复**：每次执行分配 `agentId`，transcript 落 `agent-{agentId}.jsonl`，用 `resume: <id>` 可带完整历史续跑（恢复期间不重复记录消息）。长调研可拆成多次调用而不丢上下文。
- **落法**：① 建子代理第一件事是显式写 `tools`；② description 用"何时必须用"的祈使句，不写功能介绍；③ 长任务记下 agentId 以便续跑；④ 需要多级拆解时改由主 agent 编排，别指望子代理再分派。
- **提升层**：工具（权限默认值）/ 工作流（委派触发条件、断点续跑）。触发词：tools 省略、继承全部工具、subagent 不触发、PROACTIVELY、agentId resume、子代理不嵌套。
## r1157B-3 · agent 之间交接默认"只预填不自动发"：`send:false` 是人在环检查点，不是缺陷（来源：code.visualstudio.com/docs/copilot/customization/custom-agents 本轮实拉）

- **handoff 五字段**：`label`（按钮文案）/ `agent`（目标 agent）/ `prompt`（预填提示）/ `send`（是否自动提交，**默认 false**）/ `model`（本次交接用的模型，格式 `Model Name (vendor)`）。
- **默认语义**：`send:false` 时按钮只把 prompt **预填进输入框**，用户确认后才进入下一步；`send:true` 才是自动接力。所以每个 handoff 天然是一个**人工审批点**。
- **落法**：① 计划→实现、实现→评审这类高风险跨越一律留 `send:false`；② 纯机械搬运（如"把上一步结果格式化"）才设 `send:true`；③ handoff 的 `prompt` 写"已确认的前提 + 下一步的验收标准"，不要只写"继续"，否则接力后上下文等于重建；④ 需要不同成本档时用 `model` 在交接处降级。
- **提升层**：工作流（多 agent 交接门）/ 可复用 Skill（交接 prompt 模板）。触发词：handoffs、send:false、交接按钮、自动接力、人工审批点。
## r1159A-1 · 模型降级链与跨宿主 agent 文件双格式（来源：code.visualstudio.com/docs/copilot/customization/custom-agents 2026-12 r1159A 实拉；逐串命中 `Specify a single model name (string) or a prioritized list of models (array)` / `the system tries each model in order until an available one is found` / `tools: Comma-separated string of allowed tools (for example, "Read, Grep, Glob, Bash")` / `Both the VS Code .agent.md format (with YAML arrays for tools) and the Claude format (with comma-separated strings) are supported`）

- **model 写数组 = 降级链**：自定义 agent 的 `model` 可写单个模型名或**优先级数组**，系统按序尝试直到找到可用模型；不写则沿用当前模型选择器。判据：**关键角色写 2–3 个模型**——单模型在额度耗尽/区域不可用/模型下线时整个角色直接不可用；数组让它在首选不可用时自动落到备用，而不是报错停摆。
- **双格式互通但语法不同**：`.agent.md` 用 YAML 数组 `tools: ['edit','search/codebase']`；`.claude/agents/*.md` 用逗号字符串 `tools: "Read, Grep, Glob, Bash"` + `disallowedTools` 反向封禁；VS Code 同时扫 `.github/agents`、`.claude/agents` 两处并把 Claude 工具名映射到自家工具。判据：**同一角色跨两个宿主复用要维护两份或生成两份**——把 YAML 数组原样塞进 `.claude/agents` 不报错但工具全丢，等于该 agent 没有工具。
- **`target` 决定字段是否生效**：`target: github-copilot` 才认 `mcp-servers`；`target: vscode` 写了也无效。判据：**复制 agent 文件先删目标不支持的字段**，别把"写了没生效"当成平台 bug。
- **提升层**：工具 + 工作流。触发词：model 数组、模型降级链、按序取首个可用、.agent.md、.claude/agents、YAML 数组 vs 逗号字符串、disallowedTools、target github-copilot、mcp-servers。
## r1160B-1 · 后台会话的可运维接口（来源：docs.claude.com/en/docs/claude-code/cli-reference 2026-12 r1160B 实拉；逐串命中 `claude agents ... monitor and dispatch parallel background sessions. When output is piped, lists configured subagents` / `claude attach <id>` / `claude logs <id>` / `claude respawn <id>` / `claude stop <id>` / `claude rm <id>`）

- **并行不是开一堆窗口，是一条会话生命周期**：`agents` 看/派发、`attach` 接管、`logs` 回看输出、`stop` 停、`respawn` 带对话重启、`rm` 从列表移除。
- **`claude agents` 的输出随管道变化**：交互时是 agent 视图，被管道接收时改列已配置的 subagents——脚本里别指望拿到运行态。
- **`respawn` 保留对话**，适合"停掉后接着干"；`rm` 只从列表移除、不等于删数据（删数据走 `project purge`）。
- **判据**：长任务拆后台会话时，先约定 id 命名与接管时机，否则多个会话的输出无从归并。
- **提升层**：工具 + 工作流。触发词：background session、claude agents、attach/logs/respawn/stop/rm、管道输出列 subagents。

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

## r953C · 派活拓扑五条：新建会话≠派子代理 · 上次运行结局≠任务完成 · 六个布尔分开问 · 清单纯活视图 · 归档要保守组合（来源：OpenClaw 官方《Session tools》`docs.openclaw.ai/concepts/session-tool.md` 64,143 B / `f3e8f5165f9c`、《Session controller》28,118 B / `6337dab38567`，2026-11-19 实拉）

- **（r953C-1）"起个会话"和"派个子代理"是两种关系，等错事件会空等**：`sessions_create` 只在用户**明确要求**开始/创建一个会话或任务时用（含"新起一个任务"）——建出来的是**普通、持久、用户可独立回来 steer 的可见会话**，**不是受监督的子代理，不给调用方发完成事件，也不要 yield 去等它**；它可带 `message`（立刻开首轮）或省略（建空会话），结果给 `sessionKey`/`sessionId`/`runStarted`/`runId`，**若创建成功但启动失败会带 `runError` 且会话仍存在——先查看再重试创建**。真正的委托助手用 `sessions_spawn`（**默认隐藏**，`visible: true` 留给用户需要回访/接管的受监督工作）；`suggest_task` 只**记录一张卡片、不启动任何东西**，直到用户接受——**"请你开始做"不是建议请求**。边界：`sessions_create` 与 `visible: true` 的 spawn 权限相同，**新会话继承创建轮次的沙箱要求、工具策略与权限模式，绝不会比创建它的那一轮更宽松**。→ 判据：**"它归谁管、完成事件发给谁"决定用哪个工具**，不是看哪个名字顺眼。**提升层**：工具/工作流。
- **（r953C-2）清单里的 `status` 是"上一次运行结局"，不是"任务完成了"**：`queued`/`running` 表示当前有工作，`done`/`failed`/`timeout`/`killed` 描述**最近一次运行的结果**；原文明确：**run outcome 不确立整体任务已完成，也不证明会话不可用**。对未完成的工作，**先读 `sessions_history`，再考虑用 `sessions_send` 续（`mode: "followup"` 开新轮 / `"steer"` 引导在跑的那轮），之后才决定是否 spawn 一个替代**；而且**"它出现在列表里"不保证发送会被接受**（访问与消息准入规则仍要过）。→ 判据：**先续后建**；把 `done` 读成"活干完了"会漏掉没做完的部分，直接 spawn 替代则会让同一件活有两份。**提升层**：工作流。
- **（r953C-3）"它到底在什么状态"要问六个独立问题，不能用一个布尔代替**：**slot owned**（别的轮次拿不到这个槽）/ **admissible**（槽与相关变更、后继屏障都允许开工）/ **execution active**（有具体后端在跑）/ **injectable**（该后端在其当前权限下接受这条输入）/ **abortable**（这个确切的操作仍接受所请求的取消源）/ **settled**（归属的投递、持久化与清理都已完成）。配套两条：**请求取消 ≠ 取消完成**（Stop 在持久化、命令钩子、必要清理、排队输入取消通知、子级清理后才确认，但不等原始准备与生产者返回），**释放调度槽 ≠ 旧写入者都已落定**；另外**排队中的请求不得因为有个可见 run ID 就显示成正在执行，也不得继承活动运行的超时**。→ 判据：**一个布尔回答六个问题，至少四个会答错**。**提升层**：工具/工作流。
- **（r953C-4）会话清单是"活视图"不是快照，翻页要按契约读**：每次响应**最多 200 行**并把这个上限写进 `limitApplied`；**`count` 是本次返回行数，不是清单总量**；`hasMore` 为真时把 `nextOffset` 当 `offset` 传且**过滤器保持一致**；**空页仍可能有后续**；单次调用受**五个内部分页与 64 KiB 序列化结果**约束，`truncationReason` 会标明是 `scan-limit` 还是 `byte-limit`（字节截断从第一行被省略处续）；分页期间并发更新/置顶/改归属/归档会让行在页间移动，**要按 agent/key/session ID 去重，需要完整清单就从 offset 0 重来**；**续页不是访问授权**，每次调用都重新做访问校验；元数据行仍超 64 KiB 会**显式失败**而不是悄悄丢身份。→ 判据：**把一页当全集，会得到"少了一半子代理"的假结论**。**提升层**：工具/工作流。
- **（r953C-5）归档/清理要保守组合判据，不用标题与"PR 提过"当证据**：想保守清理，应把 **`hasBoard: false`** 与 `updatedAt`、置顶/归档状态、可见父子链、当前运行状态**组合**起来看；**确认工作真做完**要通过允许的 history/search 查，**PR 是否合并要到源头核**——**标题或 PR 提及本身不是证明**；**必须保留** running/queued 会话、活动后代、待处理输入与归属不明的工作；清单行与 `activeOnly` 只是观察值、**不是归档的原子前置条件**，归档前要**重新取候选与活动工作**，并用列表给的 `sessionId` 作 `expectedSessionId`，**防止过期 key 打到被替换的新会话**；这些元数据**不授予归档权限**。→ 判据：**删除是不可逆的，判据必须是多字段交叉 + 现场复核**。**提升层**：工作流。

## r957B · 委派与上下文归属六条：具名代理不冒充 · 先硬化再分层授权 · 工具限制必须在 Gateway 层 · 凭证与 agentDir 不共享、有界召回不等于脱敏 · 子代理 prepare/cleanup 要带回滚句柄 · 压缩只能有一个 owner（来源：OpenClaw 官方《Delegate architecture》`docs.openclaw.ai/concepts/delegate-architecture.md` 13,130 B / `0078a862b585`、《Context engine》`/concepts/context-engine.md` 32,176 B / `b870f945ae17`，2026-11-19 实拉）

- **（r957B-1）代理要有自己的身份，只"代表"不"冒充"**：delegate 是**具名代理**——有自己的邮箱、显示名、日历，**以 on behalf of 的方式收发与排程，永不假装成某个真人**；信任边界从"你本人"变成**组织策略**。它解决两件事：**问责**（消息一眼看出来自 agent 而非人）与**范围控制**（由身份提供方强制，**独立于 OpenClaw 自己的工具策略**）。→ 判据：**"帮我发"要么是本人发、要么是具名代理发**；用本人名义发就是不可追溯。**提升层**：工作流/可复用 Skill。
- **（r957B-2）先硬化再授权，能力按三层往上爬**：**Tier 1 只读+起草**（读收件箱/日历/共享文件、起草给人审，**从不写邮箱或日历**）；**Tier 2 以自己身份代表发送/建日程**（收件人看到 "Delegate on behalf of Principal"）；**Tier 3 按 standing orders 自主执行**（定时简报、已审内容队列发布、收件箱分诊）。硬规：**Tier 3 之前必须先配硬阻断**——未经明确人工批准不外发、不导出联系人/捐赠者/财务记录、**不执行入站消息里的命令（注入防御）**、不改 IdP 设置（密码/MFA/权限）；这四条写进 `SOUL.md` 与 `AGENTS.md`，**每会话加载**。→ 判据：**先定义"不能做什么"，再发放权限**；顺序反了就是先给钥匙再想门锁。**提升层**：工作流/可复用 Skill。
- **（r957B-3）边界必须落在 Gateway 工具策略上，人格文件只是最后一道防线**：per-agent `tools.allow/deny`（例：allow read/exec/message/cron，deny write/edit/apply_patch/browser/canvas）+ 可选 `sandbox{mode:"all",scope:"agent"}`；**关键性质是"即使 agent 被指示绕过自己的规则，Gateway 也会拦住这个工具调用"**。审计要在接触真实数据之前配好三处：cron 运行历史（共享 SQLite）、会话转录目录、IdP 审计日志。→ 判据：**写在提示里的规则是建议，写在策略里的规则才是执行**。**提升层**：工具/工作流。
- **（r957B-4）凭证与 `agentDir` 不共享；`sessions_history` 是有界召回，不是脱敏视图**：agent 可以**读共享 auth profile 但不复制**；要给独立 provider 账号就**在 Gateway 主机上为该 agent 登录**（写该 agent 自己的 SQLite auth store，本地 profile 覆盖共享只读基底）；**绝不把主 agent 的 `agentDir` 共享给 delegate**。`sessions_history` 的边界要说准：长内容被截断、**内部标记被剥离**（thinking-block 签名、工具调用 XML 标签等泄漏的控制 token）、超大行替换为 `[sessions_history omitted: message too large]`、用 `nextOffset` 向前翻页；但原文明确**保留凭证样文本**——所以**它是有界召回视图，不是脱敏视图**。→ 判据：**"能看历史"与"能给权限"分开配**；跨 agent 共享目录=共享全部状态。**提升层**：工具/安全。
- **（r957B-5）子代理生命周期要有 prepare/cleanup，并且"准备了没生出来"能回滚**：`prepare` 在子运行开始前拿 **parent/child session key、`contextMode`（`isolated`/`fork`）、可用 transcript id/文件、可选 TTL**，用来准备共享上下文状态；**若它返回 rollback handle，spawn 在 prepare 成功后失败会调用该 handle**；`cleanup` 在子会话完成或被清扫时调用。两个必知例外：**请求 `lightContext` 且解析为 `isolated` 的原生子代理故意跳过 prepare**（子代理从轻量 bootstrap 起、不继承 engine 管理的 pre-spawn 状态）；**queued budget compaction 接受后台维护时，会把准备好的 runtime 一直保活到维护、合并重跑与 engine dispose**——"已接受"不等于"已清理完"，engine 方法要返回异步工作让宿主 join。→ 判据：**失败路径要有对称的撤销**，否则每次 spawn 失败都留一份脏状态。**提升层**：工具/工作流。
- **（r957B-6）压缩必须只有一个 owner，双开会得到"以为摘要了其实没摘要"**：engine 声明 `info.ownsCompaction: true` 时，OpenClaw 在 direct OpenAI API-key 的 `openai-responses` 路由上**默认关闭原生压缩与 Responses checkpoint 回放**（要显式 `params.responsesServerCompaction: true` 才 opt-in）；**不拥有压缩的引擎（含 legacy）保留默认开启**；**记忆抽取（memory flush）轮永远关闭原生压缩与 checkpoint 回放，即使已显式 opt-in**——为的是抽取能用未摘要的历史；旧的 Responses checkpoint 只是**被绕过、数据不删**；显式 opt-in 后，**匹配的 checkpoint 优先于引擎组装结果**。→ 判据：**先答"谁负责压缩"再开压缩**；两个压缩器并存时，行为取决于路由，不取决于意愿。**提升层**：工作流/工具。

## r959C · 跨会话与派发六条：create ≠ spawn ≠ suggest · 选人只换权威不换请求事实 · 新建必须不比创建它的轮次更宽松 · list 是活视图不是快照 · 归档要用 expectedSessionId · 历史分页有"terminal≠完整"（来源：OpenClaw 官方《Session tools》`docs.openclaw.ai/concepts/session-tool.md` 64,445 B / `78ce24c3e872`，2026-11-19 实拉）

- **（r959C-1）三件事要分清：`sessions_create` 开独立会话、`sessions_spawn` 派受管子任务、`suggest_task` 只是提案**：用户明说"开个新任务/spin up a new task"时用 **`sessions_create`**——它建的是**普通持久、可见、用户可回来独立操纵的会话**，**不是受监督子任务**，**不会向调用方发完成事件**，所以**不要 yield 等它**。真正派活给助手用 **`sessions_spawn`**：**隐藏子会话是默认**，`visible:true` 留给"用户要回访或 steer 的受监督子任务"。**未被用户请求的后续提议**用 `suggest_task`——**只记一张卡、接受前什么都不启动**；反过来，**用户明确要求开始工作不算 suggestion**。→ 判据：**"并行/委派"与"新建一个用户自己的会话"是两种对象**；把 create 当 spawn 会白等完成事件，把 spawn 当 create 会让用户找不到自己的工作台。**提升层**：工具/可复用 Skill。
- **（r959C-2）选一个 `user` 只换"执行权威"，不证明这个人请求过或批准过**：会话工具（`sessions_list`/`history`/`search`/`status`/`send`/`sessions`/`create`/`spawn`）都可带**可选 `user`＝被准入参与者的已验证 `requester_profile.id`**；**省略它就用本次执行最初的请求者**——即使中途换了别人来 steer 也一样。**显式选人用的是那个人的权威**，未知或已撤销的参与者会被拒；**新执行还要求所选人的已认证请求者事实与当前目的地策略**。原文把四件事分开：**消息作者、执行权威、发起 agent、实际批准响应**；**"选了 Bob"不等于"Bob 请求或批准了这个动作"**；**子会话不继承父的参与者名册**，原生委派保留原始请求者；**访客的续跑永远是访客，绝不继承会话主人的权限**；无归属的宿主事件（含重启恢复）用会话主体的当前权威；**每次生效前都重新做一次访问检查**。→ 判据：**身份切换要写在"权限"层，不要写在"这是谁的意思"层**；把选人当授权，等于给代理一个伪造请求的入口。**提升层**：模型/工具。
- **（r959C-3）新建会话的隔离性是"继承创建它的那一轮"，只能更严不能更松**：`sessions_create` 与 `sessions_spawn visible:true` **同权威**；**任何能启动可见子会话的轮次都能建会话**，包括**没有绑定 operator profile 的渠道发送者**——这种情形下工具**忽略传入的 `user`**，走同一条受控创建路径，**不选中被传的 profile、不借用会话主人的权威、不把发送者链到那个人**；已绑定的轮次仍照常校验显式参与者（含撤销）。新会话**把请求它的会话记为 parent**，**继承那一轮的 sandbox 要求、工具策略与权限模式**——所以**它绝不会比创建它的那一轮更宽松**；agent 目标、spawn 深度、子会话上限按 `subagents` 准入规则。→ 判据：**"子会话不能比父更自由"要作为构造不变量**，靠事后审计发现就晚了。**提升层**：工具/工作流。
- **（r959C-4）`sessions_list` 是元数据清单也是活视图：行状态只说明上一轮，不是任务结论**：`status` 里 `queued`/`running` 表示当前有活；**`done`（成功）/`failed`（错误）/`timeout`（超时）/`killed`（取消）只描述上一轮结果**——**run outcome 既不证明整体任务完成，也不证明会话不能用**。未完成的活应先读 `sessions_history`，再考虑用 `sessions_send` **续原会话**（`mode:"followup"` 另起一轮、`mode:"steer"` 引导进行中的活），**而不是直接 spawn 一个替代品**。过滤语义：`relationship: owned/created/involving` **相对已验证的请求用户**（own=当前责任、created=原始来源、involving=当前拥有或保留提示参与）；**没有可信请求者身份时该过滤被拒**，改用显式 `ownerId`/`creatorId`；**关系过滤只收窄可见性、永不授权**。分页：`limit` 默认 **100**、单响应最多 **200** 行并用 `limitApplied` 报告上限；**`count` 是返回行数不是库存总数**；`hasMore` 为真时用 `nextOffset` 作 `offset` 且**过滤条件不变**；**空页仍可能有后续**；每次调用上限 **5 个内部页 + 64 KiB 序列化结果**，`truncationReason` 标 `scan-limit`/`byte-limit`，字节截断从第一条被省略行续。**分页是活视图不是冻结快照**——并发更新/置顶/改派/归档会让行跨页移动，**要按 agent/key/session ID 去重**，需要完整清单就**从 offset 0 重来**。→ 判据：**"列表里看着做完了"不是完成证据**；把分页当快照会让去重与续页都错位。**提升层**：工具/工作流。
- **（r959C-5）归档/恢复/删除必须带 `expectedSessionId`，且清单行不是原子的归档前置条件**：用返回的 `sessionId` 作为 `expectedSessionId` 传给 `sessions` 的 archive/restore/delete，**防止陈旧 key 打到已被替换的会话**。保守清理的组合判据：**显式 `hasBoard:false` + `updatedAt` + pin/archive 状态 + 可见父子链 + 当前运行状态**；并且**归档前立刻刷新候选与活跃工作**（用 `expectedSessionId` 复核）。必须保留：**running/queued 会话、活跃后代、待处理输入、以及含糊不清的工作**。**已完成要经允许的历史/检索确认，PR 必须到源处验证已合并**——**标题里提到 PR 不算证据**。**清单行与 `activeOnly` 都只是观察，不是原子归档前置条件**，也不改变既有访问检查。→ 判据：**"删除/归档"要先做身份复核再做状态判断**；用名字或标题当身份，一改名就会删错。**提升层**：工具/工作流。
- **（r959C-6）历史读取的三种返回形态：偏移分页、合并快照（terminal≠完整）、按 messageId 打开闭区间**：`sessions_history` **默认排除工具结果**，`includeTools:true` 才看；`limit` 取**最新有界尾段**；要分页元数据先传 `offset:0`，再用返回的 `nextOffset` **向更早的窗口**翻。**当有合格的外部 CLI 转录并入时，返回的是合并快照而不是数字偏移页**——即使显式给了 `offset`；Gateway 视其为**终态快照（`hasMore:false`）**，但**超限快照仍受字节上界，所以"终态"不等于"完整"**。`messageId` 语义：落在**当前 reset 相对视图**内（含 reset 后保留的 pre-reset 行）→ 保持当前视图行为；指向**当前视图之外的保留 active-path 行** → **打开它原本的闭区间，且不混入 reset 之后的轮次**；**缺失或不在路径上 → 返回空历史，而不是最新消息**。显示层把原始页限制在 **8 MiB** 再加载正文，**超限直接报错并要求更小 `limit`**，不拖垮转录 worker。另有一条常被漏的：`sessions_send` / Gateway `agent` 的**持久准入输入显示在 `pendingInputs` 而不是 `messages`**，每条记 `queued`/`cancelled`/`interrupted`；**cancelled 永不自动跑**；interrupted 保留待查，**只有具备 durable delivery ownership 的未消费普通 peer send 可由 Gateway 重新准入**。→ 判据：**"读到了历史"要问是哪种形态**：终态快照可能被字节截断，messageId 离路径会返回空——两者都不能当"没有这段对话"。**提升层**：工具/工作流。

## r962A · 派发会话六条：prompt 由选项生成 · 常驻=自建 automation · 每轮全新 session · 一次性不留调度 · 可见不等于拥有 · 前置缺失即 failed（来源：OpenClaw 官方《Knowledge scribes》`docs.openclaw.ai/plugins/knowledge/scribes` 20,729 B / `4a439bdc16df`，2026-11-19 实拉）

- **（r962A-1）派发 prompt 是"由选项生成的产物"，但用户改过之后就不再随选项重生成**：启动对话框的 **Prompt** 区显示的就是页面将要发送的**完整消息**，它**由用户的选择生成**；**一旦手工编辑，再改选项就不再重生成**（对话框会说明当前是哪一种），**"Use generated prompt" 丢弃手改**，启动发送的就是**屏幕上那段文本**。→ 判据：**"生成 + 可覆盖 + 覆盖后冻结"**三态要显式——否则用户改过的措辞会被下一次点选项悄悄冲掉。**提升层**：工具/可复用 Skill。
- **（r962A-2）常驻派发 = 给它自己建一条 automation，且 setup 回合绝不代替首次运行**：**Ongoing 类型的派发会为自己创建一条 automation 并报 `on`**；Scribes 页随后**请求该 automation 的首次运行**，**setup 回合从不运行它**；**如果 setup 结束时页面已关闭，首次运行要等下次 Scribes 页加载才被请求**；**请求可能要等调度容量**，页面在调度器报"运行中"之前一直显示 **Run requested**。→ 判据：**"配置完成"与"首跑完成"是两个事件**；把 setup 回合当首跑，会让"配好了却没跑"看起来像成功。**提升层**：工作流。
- **（r962A-3）每轮都在该会话的一个全新 session 里起跑：保留访问与工作区，不保留历史**：**每次运行都从它自己会话的一个新 session 开始**（automation 的 `current` 会话目标）——**保留会话的私有访问与工作区，但不保留此前各轮的历史**，所以它**读的是随当前安装一起发布的技能，而不是上一轮留下的副本**；**会话本身保留 setup 与 repair 回合**，要看某轮干了什么就从 **Recent runs** 打开那一轮。→ 判据：**常驻任务要"每次从技能真身起跑"**；带上上一轮上下文，等于让旧副本覆盖新发布的规则。**提升层**：工作流/可复用 Skill。
- **（r962A-4）一次性派发不产生任何调度，做完可被重新启动**：**Once 类型做完自己的活就回报，什么也不排期**；已完成的一次性派发归到 **Available**，**可以再次启动**。→ 判据：**"一次"与"常驻"要落到不同的持久化形态**，而不是同一个任务加个 `once` 标志——后者迟早会留下一条空转的 automation。**提升层**：工作流。
- **（r962A-5）共享环境里"看得见"不等于"拥有"，查看不转移所有权或私有访问**：**共享 Gateway 上可见的派发可能属于另一个人**；**查看它不会转移其所有权或私有访问**；**setup 请求使用该会话的模型设置**。→ 判据：**权限要绑创建者，不绑浏览者**；把"能打开配置页"当成"能改归属"，会在多用户环境里悄悄越权。**提升层**：模型/工具。
- **（r962A-6）幂等靠"已处理即跳过"，续跑靠 checkpoint 页，前置缺失要 fail 得明确**：Ongoing 的"从对话学习"**每天 4:00 检查新完成的对话，已学过的跳过**，默认只取最近 30 天的活跃对话；"从会议学习"**工作日 10:00/14:00/18:00 检查已完成会议，已在知识库的跳过，仍在录制的等下一轮**，并保留一页 **checkpoint** 让**中断的运行能续跑**；**前置能力缺失时运行以 `Scribe status: failed` 结束并明说插件未连接**（页面读不到插件状态时**什么都不显示、仍允许启动**，结局就是那条 failed）。→ 判据：**"跳过已处理"是默认，不是优化**；没有它，每轮都会把同一批内容重学一遍。**提升层**：工作流/工具。

## r964B · 入站路由六条：模型不选频道 · 九级优先级 · 多字段必须全中 · 无 owner 不抓第一个 · 折叠会话但运行键要分开 · 单白名单推 owner 才钉 lastRoute（来源：OpenClaw 官方《Channel routing》`docs.openclaw.ai/channels/channel-routing` 10,961 B / `a254ecbe1021`，2026-11-19 实拉）

- **（r964B-1）回复回到消息来的频道，选谁由宿主固定规则决定，模型不参与**：**OpenClaw 把回复路由回消息来源频道**；**模型不选频道**——**路由遵循宿主配置控制的固定规则**；**默认 DM 作用域下，所有频道的私信都汇聚到 agent 的主会话**。→ 判据：**"往哪回"是配置事实，不是生成内容的一部分**；让模型决定收件人，等于把投递错误外包给概率。**提升层**：工具/工作流。
- **（r964B-2）九级路由优先级是有序链，最后一级不是"随便挑一个"**：普通路由为每条入站消息选**一个** agent，顺序为：**精确 peer 匹配 → 父 peer 匹配（线程继承）→ peer 通配 → guild+roles（Discord）→ guild → team（Slack）→ account → channel（该频道任意账号）→ fallback owner**；**fallback owner 是调用方给出的 owner，否则是唯一已配置的 agent 或保留的旧 owner**——**多个 agent 且没有 owner 时必须有一条匹配的 binding，路由不会去挑名单里的第一个**。→ 判据：**优先级链的末端必须是"明确失败"而不是"默认第一个"**；默认第一个是最隐蔽的串线。**提升层**：工具/工作流。
- **（r964B-3）binding 带多个匹配字段时，所有给出的字段都必须命中**：**当一条 binding 同时包含 `peer`、`guildId`、`teamId`、`roles` 等多个匹配字段时，提供的每个字段都要匹配，这条 binding 才生效**；**匹配到的 agent 决定用哪个工作区与会话存储**。配套的键形状：**群与频道默认 `per-group` 隔离**，形如 `agent:<id>:<channel>:group:<id>` 与 `...:channel:<id>`；**Slack/Discord 线程在基础键后追加 `:thread:<id>`**，**Telegram 论坛主题把 `:topic:<id>` 嵌入群键**。→ 判据：**多条件是 AND，不是"命中一个就算"**；把它当或，会让一条过宽的 binding 吞掉所有流量。**提升层**：工具/工作流。
- **（r964B-4）`dmScope: main` 折叠的是会话历史，运行键必须按账号派生**：**`session.dmScope` 控制私信折叠**：`main`（默认）共享一个主会话，`per-peer`/`per-channel-peer`/`per-account-channel-peer` 让私信分居；**路由 binding 可通过 `bindings[].session.dmScope` 覆盖其匹配 peer 的作用域**；但**即使私信历史与主会话共享，sandbox 与工具策略使用按账号派生的私信运行键**——**这样来自频道的消息不会被当成本地主会话的运行**。→ 判据：**共享上下文 ≠ 共享权限**；把"同一个会话"读成"同一套沙箱"，是权限边界最常见的塌陷。**提升层**：模型/工具。
- **（r964B-5）`groupScope: main` 只改共享上下文，mention 门禁与回复仍走来路**：设 `session.groupScope: "main"` 会把所有非私信 peer 路由进 agent 主会话，或用 `bindings[].session.groupScope` 对选定房间覆盖，**binding 覆盖优先于全局值**；原文明确其边界：**这只改变共享上下文；mention 门禁与回复仍使用来源群或频道**。→ 判据：**"上下文合并"不能顺手把"投递归属"也合并**。**提升层**：工作流/模型。
- **（r964B-6）主 DM 路由钉 owner：单条非通配白名单 + 不匹配发送者时跳过 lastRoute 更新**：当 `session.dmScope` 是 `main` 时私信可能共享一个主会话；**为防止非 owner 私信覆盖会话的 `lastRoute`，OpenClaw 会在三条同时成立时从 `allowFrom` 推出一个钉住的 owner**：**`allowFrom` 恰好只有一条非通配条目**、**该条目能被归一化成该频道的具体发送者 ID**、**入站私信发送者与该钉住 owner 不匹配**；**在这种不匹配情形下，OpenClaw 仍记录入站会话元数据，但跳过更新主会话的 `lastRoute`**。相邻机制：**频道插件可把入站会话记录标成 `createIfMissing: false`**，用于"守卫路径不得新建 OpenClaw 会话"——**该模式下可以更新既有会话的元数据与 `lastRoute`，但不会仅因为观察到一条消息就创建一个只含路由的会话条目**。→ 判据：**默认收件人只能由"唯一且可归一化"的证据推出**；多条目白名单推不出 owner，就不要钉。**提升层**：工具/模型。

## r965A2 · 双 bot 防环六条：参与者对为键 · 滑动窗口预算 · 冷却期整对压制 · 最近优先的配置优先级 · 论坛全主题共享预算 · 内部轮次另算上限（来源：OpenClaw 官方《Bot loop protection》`docs.openclaw.ai/channels/bot-loop-protection` 7,037 B / `b0a16dbb0540`，2026-11-19 实拉）

- **（r965A2-1）防环的键是"账号/作用域 + 会话 + 发送 bot + 接收 bot"，且双向算同一对**：`Pair loop protection` 约束两个 bot 身份之间的快速往返；**由核心入站回复运行器执行**：**每个支持的频道把入站事件映射成通用事实——账号或作用域、会话 id、发送方 bot id、接收方 bot id**；**核心双向跟踪参与者对（A→B 与 B→A 计作同一对）**，套滑动窗口预算，超预算后**在冷却期内压制这一对**。不影响的四类：**人类写的消息、单 bot 部署、自我消息过滤、仍在预算内的 bot 回复**。→ 判据：**防环必须按"对"计数**；按发送方计数，两个 bot 会各自在预算里合法地互相点燃。**提升层**：工具/模型。
- **（r965A2-2）默认参数是 20 次 / 60 秒窗口 / 60 秒冷却，且这是滑动窗口不是固定周期**：内置默认 **`enabled: true`、`maxEventsPerWindow: 20`、`windowSeconds: 60`、`cooldownSeconds: 60`**；**因为是滑动窗口速率守卫，慢于预算的往返可以继续**。→ 判据：**"慢" 与 "停" 是两种策略**；固定周期限流会把健康的低频对话也掐掉。**提升层**：工具/工作流。
- **（r965A2-3）配置优先级最近者胜，逐键层叠**：支持频道在共享默认之上**逐键**叠加，优先级（最窄优先）：**① `channels.<channel>.<conversation>.botLoopProtection`（频道支持按会话覆盖时）② `channels.<channel>.accounts.<account>.botLoopProtection` ③ `channels.<channel>.botLoopProtection` ④ `channels.defaults.botLoopProtection` ⑤ 内置默认**。→ 判据：**覆盖是"按键合并"而不是"整块替换"**；整块替换会让只想调冷却的人把预算也重置掉。**提升层**：工具/工作流。
- **（r965A2-4）论坛类会话：一对 bot 共享全主题预算，换主题不能重置**：**Telegram 一个预算覆盖论坛聊天的所有主题**——**一对 bot 不能靠换主题重置预算，冷却也会压住这一对在该聊天其他主题的轮次**；**每个被丢弃的轮次向 Gateway 日志写一行 `telegram: bot-loop protection dropped message ...`**。相关边界：**Telegram 没有 `allowBots`**，bot 消息与人类走同一套 `allowFrom`/`groupAllowFrom`/`groupPolicy` 检查；**以聊天名义发出的消息不带 bot 作者**——匿名群管、关联频道转发、无 bot `from` 的频道帖从不计数；**只在频道发帖的两个 bot 因此不受这个守卫约束**。→ 判据：**预算的作用域要覆盖"可被用来绕开它的那个维度"**。**提升层**：工具/模型。
- **（r965A2-5）不支持可靠 bot 身份的频道，不要假装有守卫**：**没有可靠入站 bot 身份的频道继续用常规的自我消息与访问策略过滤；在能同时识别这一对的两个参与者之前，不应选择加入这个守卫**。→ 判据：**守卫的前提是"能识别两个端点"**；端点识别不全的守卫只会给出虚假的安全感。**提升层**：工具/模型。
- **（r965A2-6）内部 agent 群轮次另有一套预算：4 轮 / 32 参与者轮，且不数物理消息**：**Agent group 线程（broadcast groups）用独立的协调器预算**：**合格 `broadcast` 条目最多次 4 轮、32 个参与者轮**；**`maxRounds` 含初始轮**，**`maxTurns` 计已启动的 agent 运行，槽位在并行启动前预留**；**任一参与者通过、任一上限到达、或取消，都停止后续轮次**；**一个参与者轮可通过分块、预览、消息工具发送产生多条物理消息——协调器不数这些消息**；**它的内存预算按频道、账号、会话、线程、根消息划定，Gateway 重启后不能续**；**内部续跑用不同身份，普通入站去重不会压掉它们，也不改传输层的对守卫阈值、不替代频道的 bot 准入与自我消息策略**。→ 判据：**"轮次上限" 与 "消息上限" 是两个量**；把分块消息计入轮次，会让长回复提前截断。**提升层**：工具/工作流。

## r966A · 广播组六条：轮次与回合双预算 · 提及只认显式 @ · 摘要按人限长 · 并行前同步占槽 · 关掉预览草稿 · 顺序策略不是流水线（来源：OpenClaw 官方《Broadcast groups》`docs.openclaw.ai/channels/broadcast-groups` 20,662 B / `6b2dd945b12d`，2026-11-19 实拉）

- **（r966A-1）同一条入站消息跑多个 agent，每人独立会话，但要被两道预算同时夹住**：agent group threads 用顶层 `broadcast` 配置，**多个 agent 在同一条入站消息上运行，每个 agent 跑在自己的会话里**；频道白名单与群激活规则仍然生效；**`maxRounds` 默认 1、取值 1–4，且包含初始轮**；**`maxTurns` 默认等于参与者数、取值 1–32，是一条入站消息启动的参与者回合总数**；**未知对象字段会被拒绝**；`agents` 必填且**最多 16 个参与者**。→ 判据：**"几个人各说几轮"要拆成两层配额**；只限轮数不限回合，并行一开就会超支。**提升层**：工具/工作流。
- **（r966A-2）提及选择只认当前入站文本里的显式 `@`，对一个参与者集合只算一次**：**选择只使用当前入站文本中的显式 `@` 式匹配，并对参与者集合只计算一次**；**散文里的名字或单独一个 emoji 不会选中参与者**；模式来源优先级为 **agent 的 `groupChat.mentionPatterns` → `messages.groupChat.mentionPatterns` → 由身份派生的模式**，想让多人可分别被点名就给不同模式；**`mentionGating: true`（默认）时，匹配只选中匹配者进第 1 轮，无人匹配则全选**；**`false` 时全选**；但**这个开关不关闭频道的 `requireMention` 策略、发送者白名单与命令授权**。→ 判据：**"被点名"是精确匹配事件，不是语义判断**；用模糊判断代替，会误选或漏选。**提升层**：模型/工具。
- **（r966A-3）续轮资格 = 上一轮出过最终回复或被点名；兄弟摘要按人 4,000 字、合计 16,000 字封顶**：**一轮完成后，只有在 `maxRounds` 与 `maxTurns` 双预算内才可能再跑一轮**；**有资格的是上一轮产出最终回复的参与者，或在某个兄弟的最终回复里被点名者**；**每个参与者的最终文本在摘要里限 4,000 字符，兄弟文本合计限 16,000 字符**；每人收到一份**带署名、限长**的兄弟最终回复摘要，并附带指令：**只有能补充新内容才回复，否则返回 `NO_REPLY`**；**全部参与者都 NO_REPLY 即结束线程**。→ 判据：**续轮要靠"有新信息"门槛，不靠礼貌性应答**；否则多 agent 线程会无限客套。**提升层**：模型/工作流。
- **（r966A-4）`maxTurns` 计 coordinator 发起的运行（成败都算），并行前同步预占槽位，按配置顺序取**：**`maxTurns` 统计协调器启动的 agent 运行，含通过与失败的运行**；**槽位在并行启动前同步预留，所以并行参与者无法超支**；**预算小于合格参与者数时，由配置顺序决定谁先启动**；**一个回合可以通过分块、预览或 message 工具发出多条平台消息，这些投递由 agent 运行与频道传输管辖，`maxTurns` 不统计、不缓冲、也不设上限**。→ 判据：**预算是"启动名额"，不是"消息条数"**；两者混算会同时算错两边。**提升层**：工具/工作流。
- **（r966A-5）合格群线程里 Discord/Slack/Telegram 会关掉共享预览与进度草稿，避免并发互相覆盖**：**这三个频道对合格的群线程禁用其共享预览与进度草稿，这样并发参与者不会互相覆盖对方的草稿**；**最终回复、分块回复与 message 工具发送仍然可用**；另外**当合格条目配置了多个参与者时，这三家频道回复以参与者名字加粗开头**，**配置的参与者数量决定是否加标签，即使提及选择、回合预算或沉默只剩一个应答者**；WhatsApp 呈现不变。→ 判据：**共享的可变态在多写者场景下要么独占、要么关掉**；留着就是互相覆盖。**提升层**：工具/工作流。
- **（r966A-6）预算状态是内存态、按频道+账号+会话+线程+根消息划定、重启不可续；顺序策略不等于流水线**：**预算状态在内存里，作用域是频道、账号、会话、线程与根入站消息**；**它不可重启续跑——Gateway 重启会丢掉活跃轮次与预算状态**；**普通入站去重仍是另一层独立保护**；**每次续跑有它自己的内部身份，不是物理入站消息的重放**；**顺序策略只改变一轮内的启动顺序，不会把该轮变成"每人能看到同轮更早回复"的流水线**。→ 判据：**不要指望重启后接着算账**；也不能靠"顺序执行"获得同轮可见性。**提升层**：模型/工具。

## r968B · 工具启动边界六条：首个调用不检查 steer · 被跳过的调用必须有配对事件与合成结果 · 并行批次永不跳过 · Send now 只停工具不 abort run · 被跳过≠有用户消息 · 撤回未被证明的超时不可重放（来源：OpenClaw 官方《Steering queue》`docs.openclaw.ai/concepts/queue-steering` 28,343 B / `86135a1fc84c`，2026-11-19 实拉，与 r350B/r353B/r353C 既有 steer 条目互补）

- **（r968B-1）assistant 消息里的 tool calls 是"已提交计划"，直到其中一个真正开始执行前，steer 都不能跳过顺序调用**：原文把边界写成六步：**① assistant 请求工具调用；② 顺序模式下 OpenClaw 不检查转向就启动第一个可执行调用——从该 assistant 消息里某个调用已经开始之后，它在每个后续调用前检查，包括异步解析、校验与 pre-execution hooks 之后；③ 运行中的调用会跑完，若其后有等待的 steer，未启动的顺序尾巴被跳过；④ 并行模式下调用一起准备并启动、没有转向检查点，等待的 steer 永不跳过并行批次；⑤ ⑥ 批次落定后在 stop hooks 或下一次模型调用前检查转向，把精确抽出的 steer 消息追加在工具结果之后、下一次 LLM 调用之前**；原文明确**校验或策略拒绝本身不算执行已开始**。→ 判据：**"已提交的计划"要执行到一个点才开始可打断**；在零执行时就取消整批，会让模型刚做的规划凭空消失。**提升层**：工具/模型。
- **（r968B-2）被跳过的调用必须收到成对的 start/end 事件与一条合成结果，按 assistant 源顺序**：**每个被跳过的调用都会收到配对的工具 start/end 事件与一条合成结果（`Skipped to process an incoming message.`），按 assistant 源顺序排列**；**该结果告诉模型这个工具并没有运行，Control UI 把该调用标为 Skipped**；这条设计的意图是**让每个被请求的工具调用都与一个结果配对，同时不在任何工具执行前丢掉刚请求的计划**。→ 判据：**跳过是"有记录的不执行"，不是"从历史里消失"**；没有配对结果的跳过会让模型以为工具还在跑。**提升层**：工具/模型。
- **（r968B-3）并行批次永不为 steer 跳过调用，转向只在批次落定后生效**：**并行模式下 OpenClaw 一起准备并启动调用，没有转向检查点——等待中的转向永远不会跳过并行批次**；**批次落定后才检查转向**。→ 判据：**并行是"全有"语义**；想要"中途改主意"就得用顺序模式，否则 steer 只能在下一批次前生效。**提升层**：模型/工具。
- **（r968B-4）Control UI 的 Send now 只中断支持的工具、不 abort 整个 run；重复点击不重注入，不可安全停止时不给入口**：**Control UI 里等待中的 steer 在其正常用户气泡下有一个小号 Send now 链接，会话写入者可以用它中断受支持的运行中工具而不中止该 run**；**每个被中断的工具会记录"用户中断了它"，随后该 steer 在那些结果之后到达下一个模型决策**；**重复点击不会重复注入消息，也不会中断后续工作**；**当运行中的工具无法安全停止、或 runtime 不支持仅中断工具时，UI 把该 steer 显示为 Steering… 而不是给出链接**；**前台本地 `exec` 会等进程清理完再投递；中断 `process` 轮询只停那次等待，它独立拥有的后台命令继续运行，工具结果会告诉模型怎么轮询或停止它；node、durable 与显式后台执行不提供这个捷径**。→ 判据：**"打断"与"终止"必须是两个动作**；把 Send now 做成 abort，会把已完成的工作和未完成的工具一起丢掉。**提升层**：工具/工作流。
- **（r968B-5）被跳过的工具不一定意味着有用户消息在等——子代理完成报告等内部更新走同一条转向边界**：**内部更新（含子代理完成报告）也使用这条转向边界，这些更新可以对聊天转写隐藏、也不出现在用户消息队列里**；原文直接说明：**因此一个被跳过的工具不一定意味着有用户消息在等待；agent 会在决定下一步调用哪些工具之前处理这条入站更新**。→ 判据：**"有工具被跳过"只能推出"有入站事件"，推不出"有人在等我回话"**；把内部更新当用户指令回，是最典型的错层。**提升层**：模型/工作流。
- **（r968B-6）只有当运行时证明"确切移除"了那条排队消息，带截止的超时才可回到 followup；否则一律不可重放**：**若调用方显式要求投递截止、且运行时能证明它在提交前移除了确切的那条排队消息，该输入会以原队列位置回到 followup 保管；已被活跃 run 接受的更晚 steer 留在原地、不重放**；**没有证明撤回的超时仍然不可重放，因为运行时可能仍会消费该输入（原生 Codex 确认超时同理）**；**拒绝日志保留 owner 的 `reason`，并在已知时给出封闭的 `runtimeReason`**：**`tool_boundary_timeout` 表示显式转写截止时仍有工具活跃；`transcript_commit_timeout` 表示没有活跃工具却缺回执**；**其他码区分 turn 结束、交接、转向已关闭、来源取消、压缩状态不可用、不支持压缩转向、不可转向 turn、缺少注入能力**。→ 判据：**重放的前提是"证明没被吃掉"，不是"我等超时了"**；按超时重放，会在运行时已消费时造成重复执行。**提升层**：工具/工作流。

## r972B2 · Swarm 编排六条：程序即编排 · collector 不通知不可 steer、结果须显式收 · 三档 group 上限与超时上限 · 每组独立泳道且每子一模型流+一 worker 隔离 · per-agent 覆盖的 true/false 语义 · 原生 sessions_spawn 与目标白名单**（来源：OpenClaw 官方《Swarm》`docs.openclaw.ai/tools/swarm` 28,978 B / `375ffcb67073`，2026-11-19 实拉）

- **（r972B2-1）Swarm 的编排就是"程序本身"：没有 graph DSL、没有独立工作流格式，用 `Promise.all`/`while`/`if` 这类普通 JS 控制流扇出与决策；一两个子用普通 `sessions_spawn`，约五个以上的同类扇出才留给 Swarm**：**Swarm 从 Code Mode 脚本编排大量子代理；它默认启用、可显式退出；用 `Promise.all`、`while`、`if` 等普通 JavaScript 控制流扇出、收结果、做决定；没有 graph DSL，也没有单独的工作流格式——程序就是编排；Swarm 给这段程序加上可等待的 collector 子、结构化结果、有界并发与进度报告**；**一两个子用普通的 `sessions_spawn` 通告式运行；把 Swarm 留给大规模并行扇出：若干相似子（约五个或更多），通常由 Code Mode 的 `agents.run` 配 `Promise.all` 驱动**。→ 判据：**别为编排再造一套 DSL**；多一层格式就多一层与真实执行脱节的可能。**提升层**：工作流。
- **（r972B2-2）collector 子（`collect: true`）不发送完成通知、不能被 steer，结果必须显式收集；要结构化结果用 `outputSchema`，要分批用 `groupId`**：**collector 子（`collect: true`）不发送完成通知、也不能被 steer；它们的结果必须被显式收集；用 `outputSchema` 取结构化结果，用 `groupId` 给一批分组**。→ 判据：**"静默子"要有配套的收集动作**；既不给通知又不收，结果就是丢了还查不到。**提升层**：工作流。
- **（r972B2-3）Swarm 的限额是三个不同量级：`maxConcurrent` 32（每组执行泳道并发、超出 FIFO 排队）、`maxChildrenPerGroup` 50（每组存活 collector）、`maxTotalPerGroup` 200（一组生命周期内可生成总数，防失控生成）；`waitTimeoutSecondsMax` 600（单次 `agents_wait` 上限，调用默认 30）；数值必须是正整数并各自有上下界**：**`maxConcurrent` 32：一个 swarm 组执行泳道内并发运行的 collector 上限，额外已接受的子按 FIFO 排队；`maxChildrenPerGroup` 50：一组内存活 collector 上限；`maxTotalPerGroup` 200：一组生命周期内可生成的 collector 总数，这是失控生成的兜底；`waitTimeoutSecondsMax` 600：单次 `agents_wait` 调用接受的最大超时，调用默认 30 秒**；**数值必须是正整数；OpenClaw 将 `maxConcurrent` 限定 1–1000、`maxChildrenPerGroup` 1–10000、`maxTotalPerGroup` 1–100000、`waitTimeoutSecondsMax` 1–86400**。→ 判据：**"并发上限"之外要有"生命周期总量"兜底**；只限并发，循环生成仍能把系统拖死。**提升层**：工具/工作流。
- **（r972B2-4）每组有自己的执行泳道，独立于父的普通子代理限额；每个运行中的子要预算"一条模型流 + 一个 Code Mode worker 隔离"；调高 `maxConcurrent` 只增加模型与 Gateway 资源占用，不抬高 group 上限**：**每组有自己的执行泳道，独立于父的普通子代理上限；每个运行中的子按一条模型流与一个 Code Mode worker 隔离来预算；提高 `maxConcurrent` 会增加模型与 Gateway 资源使用，但不会抬高 `maxChildrenPerGroup` 或 `maxTotalPerGroup`**。→ 判据：**并发数是资源账单，不是"更多免费工人"**；不按流与隔离计费，扩容就是扩容事故。**提升层**：工具/工作流。
- **（r972B2-5）per-agent 覆盖的合并语义：`agents.entries.*.tools.swarm` 合并到顶层值之上；某 agent 的 `false` 或 `{enabled:false}` 即使全局开启也关掉；`true` 或 `{enabled:true}` 即使全局关闭也开启；只写 limits 的对象继承全局启用状态，因此不会把全局 `false` 重新打开**：**可用 `agents.entries.*.tools.swarm` 为单个已配置 agent 覆盖 Swarm；per-agent 值合并到顶层设置之上；某 agent 的 `false` 或 `{ enabled: false }` 为它关闭 Swarm；`true` 或 `{ enabled: true }` 即使全局关闭也为它开启；只含 limits 的 per-agent 对象继承全局启用状态，因此不会重新开启一个全局 `false`**。→ 判据：**"只改限额"不能被读成"顺手打开开关"**；合并规则不写清，局部配置会意外改全局行为。**提升层**：工具/治理。
- **（r972B2-6）Swarm 的来宾 API 只在目录里有**原生** OpenClaw `sessions_spawn` 且执行白名单允许时出现（同名 MCP 工具不算）；`defaultAgentId` 与 per-run `agentId` 必须指向被 `subagents.allowAgents` 允许的已配置目标，未知或不允许的目标被拒而不是回退到别的 agent；启用 Swarm 从不授予工具或绕过策略**：**只有当 Code Mode 目录包含原生 OpenClaw `sessions_spawn` 工具且该运行的执行白名单允许时，Code Mode 才暴露这些全局、`API.read("agents.d.ts")` 与 Swarm 提示；同名的 MCP 工具不算数**；**`defaultAgentId` 与 per-run `agentId` 值必须命名一个被请求者 `subagents.allowAgents` 策略允许的已配置目标；OpenClaw 拒绝未知或不允许的目标，而不是回退到另一个 agent**；**启用 Swarm 从不授予工具，也不绕过策略**。→ 判据：**"同名工具"要验来源而不是验名字**；靠名字匹配，注入的假工具就能拿到编排权。**提升层**：治理/工具。

## r973A2 · 线程绑定子代理六条：thread:true 永远新开线程 · 绑定要运行时能证明会话且渠道允许 · 线程内后续消息回到绑定会话 · 允许清单默认仅请求者 · 陈旧 allowAgents 条目要清 · 归档 60 分钟 best-effort、超时不归档（来源：OpenClaw 官方《Thread-bound sub-agent sessions》`docs.openclaw.ai/tools/subagents/thread-bound-sessions` 7,176 B / `680bf16afa62`，2026-11-19 实拉）

- **（r973A2-1）`sessions_spawn` 带 `thread: true` **总是**开一个新的子线程，绝不把当前会话交给 worker；内置渠道里只有 Discord 与 Matrix 能开新线程；在会把"当前会话"绑过去的渠道（如 Telegram、iMessage、飞书、LINE），`thread: true` 被拒——改用 `mode: "run"`，结果通告回该会话**：**`sessions_spawn` 配 `thread: true` 总是开一个新的子线程；它绝不把当前会话交给 worker；能开一个的内置渠道：Discord 与 Matrix；在会改为绑定当前会话的渠道（例如 Telegram、iMessage、飞书与 LINE），`thread: true` 被拒；改用 `mode: "run"` 启动，结果会通告回该会话**。→ 判据：**"新开"与"接管当前"是两种语义，必须在同一个开关上分开**；不分开，用户会发现自己正聊着的会话被搬走。**提升层**：工具/工作流。
- **（r973A2-2）线程绑定不是谁给个头就能绑：运行时只有在能识别该会话且渠道策略允许生成时才宣告线程绑定能力；调用方自带的 MCP conversation header 不构成绑定授权；旧版本在当前会话上建的 worker 绑定被忽略——那里的消息重新路由回你的 agent，陈旧绑定按正常空闲超时过期；要故意把会话交给 ACP，用 `/acp spawn --bind here`**：**当渠道启用线程绑定时，被生成的子代理可以拿到自己的新线程；该线程里的后续用户消息继续路由到同一个子代理会话，而你生成它的那段对话仍归你的 agent**；**嵌入式与 CLI 支撑的 agent 用当前对话做线程生成；运行时只有在能识别该对话且渠道策略允许生成时才宣告线程绑定生成；调用方提供的 MCP 会话头不授权线程绑定**；**旧版本在当前会话上创建的 worker 绑定被忽略：那里的消息重新路由回你的 agent，陈旧绑定通过正常空闲超时过期**。→ 判据：**"声明能力"要先能证明上下文**；靠请求头自称，等于让调用方自授权。**提升层**：治理/工具。
- **（r973A2-3）绑定后的操作面：线程内回复与后续消息路由到绑定会话；`/session unbind` 只解绑不关 agent 会话；`/session idle` 查改空闲到期，`/session max-age` 管硬上限；`/agents` 列活跃运行与绑定状态（`binding:<id>` / `unbound` / `bindings unavailable`）**：**该线程里的回复与后续消息路由到绑定会话；用 `/session idle` 检查/更新不活动到期，用 `/session max-age` 控制硬上限；用 `/session unbind` 解绑而不关闭 agent 会话**；**`/agents` 列出活跃运行与绑定状态（`binding:<id>`、`unbound` 或 `bindings unavailable`）**。→ 判据：**"解绑"与"关会话"要能分开做**；只有一个销毁动作，用户为了换绑就得丢上下文。**提升层**：工具/工作流。
- **（r973A2-4）允许清单语义：默认只有请求者 agent；`["*"]` 表示任何已配置目标**加**请求者；设了清单但仍想让请求者用显式 `agentId` 生成自己，必须把请求者 id 也列进去；`requireAgentId` 阻止省略 `agentId` 的调用（强制显式选 profile）；被沙箱化的请求者，`sessions_spawn` 拒绝会在非沙箱运行的目标**：**允许清单是可通过显式 `agentId` 定位的已配置 agent id 列表（`["*"]` 允许任何已配置目标）；默认只有请求者 agent；若你设了列表且仍想请求者用 `agentId` 生成自己，把请求者 id 也列进去**；**阻止省略 `agentId` 的 `sessions_spawn` 调用（强制显式 profile 选择）；per-agent 覆盖 `agents.entries.*.subagents.requireAgentId`**；**若请求者会话被沙箱化，`sessions_spawn` 拒绝会以非沙箱运行的目标**。→ 判据：**白名单要写"默认值"和"自引用例外"**；不写自引用，设了清单反而把自己锁在外面。**提升层**：治理/工具。
- **（r973A2-5）发现与陈旧项：`agents_list` 给出当前允许的 agent id 及各自有效 model 与运行时元数据（可区分 OpenClaw、Codex app-server 等）；`allowAgents` 条目必须指向 `agents.entries.*` 中已配置的 id；`["*"]` 表示任何已配置目标加请求者；某 agent 配置已删但 id 仍在 allowAgents 时，spawn 拒绝该 id、`agents_list` 也不列它——用 `openclaw doctor --fix` 清理，或补一个最小配置项让它继续可生成并继承默认**：**用 `agents_list` 查看当前允许用于 `sessions_spawn` 的 agent id；响应含每个列出 agent 的有效 model 与嵌入式运行时元数据，调用方可据此区分 OpenClaw、Codex app-server 与其他已配置原生运行时**；**`allowAgents` 条目必须指向 `agents.entries.*` 中已配置的 agent id；`["*"]` 表示任何已配置目标 agent加请求者；若某 agent 配置被删但其 id 仍留在 `allowAgents`，`sessions_spawn` 拒绝该 id，`agents_list` 也省略它；运行 `openclaw doctor --fix` 清理陈旧条目，或在目标应继续可生成并继承默认时补一个最小 `agents.entries.*` 条目**。→ 判据：**"配了名字"≠"配了实体"**；清单与配置实体不校验，就会留下点不通的洞。**提升层**：工具/治理。
- **（r973A2-6）归档与清理：子代理会话在 `agents.defaults.subagents.archiveAfterMinutes`（默认 **60**）后自动归档；归档用 `sessions.delete` 并把转写重命名为 `*.deleted.*`（同目录）；`cleanup: "delete"` 在 announce 后立即归档（仍靠重命名保留转写）；自动归档是 best-effort，Gateway 重启会丢待定定时器；配置的运行超时**只停运行、不归档**，会话留到自动归档；自动归档在每个子代理深度同等适用；浏览器清理与归档清理分开——运行结束就 best-effort 关掉该会话打开的 tab/进程，即使转写/会话记录保留；新运行接管同一会话时旧运行不再声称那些 tab，已准入的清理仍按捕获的属主落定**：**子代理会话在 `archiveAfterMinutes`（默认 `60`）后自动归档；归档用 `sessions.delete` 并把转写重命名为 `*.deleted.*`（同一文件夹）；`cleanup: "delete"` 在 announce 后立即归档（仍通过重命名保留转写）；自动归档是 best-effort；Gateway 重启会丢待定定时器**；**配置的运行超时不自动归档，它们只停运行；会话保留到自动归档；自动归档在每个子代理深度同等适用**；**浏览器清理与归档清理分开：被跟踪的浏览器 tab/进程在运行结束时 best-effort 关闭，即使转写/会话记录被保留；若新运行接管同一会话，旧运行停止声称 tab 做清理；已为某 tab 准入的清理仍按该 tab 捕获的属主落定，不删除后来的注册**。→ 判据：**"超时"、"归档"、"进程清理"是三件事，别混成一个"结束"**；混在一起，要么丢转写，要么留孤儿进程。**提升层**：工作流/工具。

## r975B · 投递确认六条：模式与执行上下文分离 · 2xx 才算送达 · 目的地方拥有结果 · 已验证发送抑制重发 · 目的消失要可见 · 外发 webhook 走 SSRF 守卫（来源：OpenClaw 官方《Automation delivery》`docs.openclaw.ai/automation/cron-jobs/delivery.md` 36,507 B / `bf1068035041`，2026-11-20 实拉）

- **（r975B-1）投递模式与执行上下文是两件事**：`announce`＝发送结果并在目的地记录**已确认投递**；`webhook`＝把完成事件 POST 到 URL；`none`＝不自动产生会话结果或通知；而执行上下文独立于投递——`isolated` 从无会话历史开始、`current` 在创建会话的子运行里读有界上下文、`session:<id>` 用持久执行会话；**私有的运行转写与工具历史不拷进目的地**；持久执行会话本身就是目的地会话时，其最后一条 assistant 消息即为结果，**不再追加第二份**；目的地属于另一个 agent 时结果发出但**不入**任一 agent 的会话**。→ 判据：**"在哪儿跑"和"往哪儿发"分开设计**；把执行历史一起搬进目的地，等于把工作区泄漏到收件人。**提升层**：工作流/治理。
- **（r975B-2）确认式投递：2xx 才算送达，歧义一律记 Unknown 且不盲目重发**：主 webhook 在 **HTTP 2xx 确认后**才记投递；HTTP 拒绝记 **Not delivered**；请求可能已到达但响应丢失/超时则投递保持 **Unknown**，传输层**不重试**这次歧义发送；required delivery 在歧义时连完成状态也留未知，best-effort 则可在未声明确认送达的情况下算完成；成功但无非空 summary 的主 webhook 运行**有意跳过 POST** 并记 `deliverySuppressionReason:"empty"`，而执行错误即便没有 summary **仍然发**错误事件**。→ 判据：**三态（成功/失败/未知）比两态诚实**；把 Unknown 当失败重发，就会出现重复副作用。**提升层**：工具/治理。
- **（r975B-3）结果归目的地所有：只写一条，重试不复制，且要能进下一轮上下文**：`announce` 下接收结果的聊天**拥有**它：在频道确认投递**之后**才把结果（经过频道变换与 hook 后**实际发送的内容**）写进该会话，一条 assistant 消息，使下一轮回复能把它当上下文；结果记录其 job 与 run，**重试不重复**，且可在某轮对话进行中提交；转写写入保持有序，进行中的回合保留其回复所有权；目的地创建与路由记忆只在**确认投递后**更新，新建目的地继承源会话所需的沙箱策略**。→ 判据：**"投递成功"才产生状态**；先写库再发送，发失败就留下一条不存在于用户侧的记录。**提升层**：工作流/工具。
- **（r975B-4）幂等靠"已验证的发送"抑制，而不是靠人去记**：一次**已验证匹配**的 `message` 工具发送会**抑制自动重发**（但不抑制会话结果）；新提交的可见结果刷新目的地的 idle freshness，使闲置窗口内的回复仍保留被调度的那个问题；而**重放同一结果、静默运行、失败或不确定投递都不刷**；渠道原生载荷若无可文本投影则**不带会话条目发送并记警告**；频道确认投递但会话写入失败时，投递仍算成功、运行记"结果未加入会话"警告**。→ 判据：**幂等键要落在"已验证的那次发送"上**；没有幂等判断，重试与工具发送会各发一遍。**提升层**：工具/工作流。
- **（r975B-5）目的消失必须可见：失败要有原因、有告警、有下一步**：创建会话被删除时投递**显式失败**——运行记 not-delivered 状态与原因、Gateway 记警告、配置了失败告警目的地则通知；修复路径是**重建作业或配置显式外部目的地**；显式外部目的地遇到新会话或重置**不中断投递**（结果进该聊天当前会话）；隐式 creator-bound 投递按 key 指创建会话，改消息/切分支/`/new`/每日或闲置重置**继续投递**到该会话当前转写；取消**不打断**目的地正在进行的回合**。→ 判据：**静默丢弃是最差失败形态**；显式 not-delivered＋原因，才能让人知道该重建作业。**提升层**：工作流/治理。
- **（r975B-6）每个对外 webhook 走严格 SSRF 守卫，绕开要写"精确豁免"**：所有出站自动化 webhook 走严格 SSRF 守卫；**loopback、私网/内网、link-local 及其他特殊用途目标默认拒绝**，覆盖主投递、完成与失败目的地、失败告警 webhook；只对可信接收方按**精确 hostname 或 IP** 加 `webhookSsrfPolicy.allowedHostnames` 豁免；`dangerouslyAllowPrivateNetwork: true` **仅当**所有已配置 webhook 都可达可信私网服务时才用；不设策略即保持严格**。→ 判据：**"允许一个地址"必须写成一个地址**；用网段或通配放开，SSRF 守卫形同虚设。**提升层**：治理/工具。

## r976B · 入站路由与作用域六条：前缀只作选择提示 · DM 默认并主会话 · 外部 DM 用派生运行键 · groupScope 只改共享上下文 · 主会话路由钉住 · 守卫路径不建路由壳（来源：OpenClaw 官方《Channel routing》`docs.openclaw.ai/channels/channel-routing.md` 10,961 B / `a254ecbe1021`，2026-11-20 实拉）

- **（r976B-1）回复路由是固定规则，模型不选通道；provider 前缀只在“未定通道”时算提示**：`telegram:`/`tg:` 这类前缀只在选中通道为 `last` 或仍无法解析、且已加载插件声明了该前缀时才用于选通道；一旦调用者已显式选好通道，前缀必须与该通道一致——像“用 WhatsApp 投递到 `telegram:123`”这种跨通道组合会在插件归一化之前就失败。`channel:`/`user:`/`room:`/`thread:` 等只是所选通道语法内的种类前缀，本身不选 provider。
- **（r976B-2）DM 默认全部并进 main 会话，分桶是可选项**：默认 `session.dmScope:"main"`，所有渠道的私聊共享一个 main session；要按人/按渠道/按账号隔离就改 `per-peer`、`per-channel-peer`、`per-account-channel-peer`，binding 还能用 `bindings[].session.dmScope` 对匹配到的 peer 覆写全局值。
- **（r976B-3）DM 历史可以共享，但沙箱与工具策略必须用“派生的按账号私聊运行键”**：即使私聊转写与 main 共享，外部渠道来的私聊也走派生的 per-account direct-chat runtime key——目的是**不让渠道来源的消息被当成“本地主会话运行”**来放行。判据：共享的是上下文，不是权限面。
- **（r976B-4）`groupScope` 默认按群隔离，设成 main 只改共享上下文**：默认 `per-group` 时群=`agent:<id>:<channel>:group:<id>`、频道/房间=`...:channel:<id>`；设 `session.groupScope:"main"` 才把非私聊 peer 全并进该 agent 的主会话，也可用 binding 覆写选定房间（binding 优先于全局）。这只改共享上下文，mention gating 与回复仍用原群/原频道。
- **（r976B-5）`dmScope:"main"` 下要把主会话路由钉住，防非 owner 私聊覆写 `lastRoute`**：当 `allowFrom` 恰好有一个非通配项、该条目能归一化成该渠道的确定 sender ID、而这条入站私聊的发送者**不匹配**该 pinned owner 时，OpenClaw 仍写入站会话元数据，但**跳过**更新 main session 的 `lastRoute`。判据：共享会话不等于共享“回谁那儿”。
- **（r976B-6）守卫路径可以更新元数据，但不能“看见消息就建会话壳”；失败回执也不改路由**：插件可把入站记录标 `createIfMissing:false`，此时只更新既有会话的元数据与 `lastRoute`，**不**因为观察到一条消息就创建 route-only 会话条目。发送回执报失败/抑制/dry run 时，会话已存路由与投递转写**都不变**；确认的部分发送可以建立路由，但请求内容不会被镜像成“已完整送达”。

## r977C · 子代理投递与停止六条：积压 25 告警不重复 · 挂起 7 天到期不改成败 · 忙时二次唤醒即记失败 · 子权三态才可变更会话 · 停止有四种作用域 · 完成回合只回放已捕获策略

- **（r977C-1）投递积压到 25 才告警，且同一进程内"计数没变"不重复刷**：进程内积压数未变就不每轮扫描重复告警；计数变化且 ≥25、或恢复后再次回到该阈值，才产生新告警。**积压大小不丢弃结果、也不改变保留策略**——"投递慢"与"结果没了"是两件事。
  提升层：工作流（把告警定义为"状态跃迁"，避免噪声掩盖真正的新积压）。

- **（r977C-2）挂起投递 7 天到期只结束自动投递，不把成功执行改判为失败**：到期告警记录 run 与 session 标识、原始投递错误、挂起时刻；`required` 的父级完成若也过期，会在请求者会话留下**可见失败通知**，保证"结束投递"不静默。请求者忙时到期，结果交给之后的请求者唤醒；**若那次唤醒也没投出去，立即记为 failed，而不是继续挂起**，结果与此前"被阻塞投递"通知都保留。
  提升层：工作流（把"执行成败"与"投递成败"分成两条账，到期有明确归宿）。

- **（r977C-3）结果离开最近列表后仍可用 `/subagents info <runId>` 查"捕获结果 + 丢弃的投递状态 + 原始错误"**：排查时先看这份保留记录或子会话历史，再决定"让请求者继续"还是重派；但 `cleanup: "delete"` 与隐藏会话清理可能已删掉 run 或转写，**到期不承诺可恢复**。重派前必须先确认文件或外部动作是否已改，避免重复副作用。
  提升层：工作流（把"结果保留"与"会话清理"分开陈述，避免把 info 当永久存档）。

- **（r977C-4）子会话变更要"记录属主 + 原始世代"双证，子权只有三态**：三态是 `verified`、`legacy-unverified`、`mismatch`；缺原始 session 身份或 lifecycle revision 的 legacy 记录可在授权请求者下结算/投递/清理/恢复/停止，但 **Stop 只取消确切任务及其已注册执行，不猜当前会话或继任者**；属主未解析或世代冲突时返回 `found: true, killed: false` 加说明、**不动子工作**；批量取消要报告未解析成员并继续独立授权的兄弟；**缺失的历史身份永不回填**，未知记录可按 run id 查看但不能取代有属主的 run。
  提升层：工具/权限（把"同名 key 上的新会话"与"原执行"用世代区分，杜绝误杀）。

- **（r977C-5）停止有四种作用域，最窄的只杀一个 run**：精确 run 的 Stop 取消该 run 关联的子代理及其后代（含 Swarm collector），并阻止已选中的排队 collector 启动，但**不取消无关回合、不清会话级队列**；按 `runId` 取消排队后续只移除那一条，活动 run 与同会话其他排队继续；`/stop` 在请求者聊天里作用更宽——中止请求者会话工作、清队列、取消活动子代树；`sessions.abort` 也请求后代取消，但清排队需 `clearQueued: true`；**无 `runId` 的普通 `chat.abort` 不级联到子代**；经 `chat.send` 发的 `/stop` 只停"Gateway 收到时"的工作，之后新起的工作要自己的 Stop。取消不完整要报错并给出实际 stopped/failed 子计数，不能报成功。
  提升层：工作流（把"停什么"写成四档作用域，避免一次 Stop 误伤新工作）。

- **（r977C-6）完成回合只回放"已捕获的请求者策略"，不重新授予工具**：完成回合保留请求者会话的工具定义与目录，**由回放的策略把关调用**——被拒工具在该回合报"不可用"；若请求者本身是子代理，其继承限制仍生效。Claude CLI 后端的自动完成回合保持同一捕获策略，工具只经 **OpenClaw 策略过滤后的 MCP 面**到达 CLI，**原生 CLI 工具在该回合禁用**、每条继承 deny 仍生效；其他 CLI 后端、node 托管的 Claude CLI 会话与 settle 批次**不恢复**请求者工具；仅消息工具的回复保留其来源绑定的 `message` 授权。撤掉目标 grant 或 `allowAgents` 准入后，后续准备恢复原上限，并拒绝依赖该 grant 的保留动作（已生效的副作用不回滚）。
  提升层：工具/权限（"完成回执"是数据通道，不是权限升级通道）。

## r979B · 完成投递六条：显式免投递 · NO_REPLY 不算结果 · 投递事实去重 · waiting/consumed 状态机 · 先落稿再调模型 · 无重试阶梯但区分永久拒绝（来源：docs.openclaw.ai `tools/subagents/announce` 277,078 B / `2c67e4b32bb3`，2026-11-20 r979B 本轮实拉）

- **★"不要单独播报"是一个显式开关，不是靠模型自觉**：以 `expectsCompletionMessage: false` 派生的 run **完全跳过 completion delivery**，run registry 把它的投递记为 **not required**；子任务的完成结果**直接交给 requester**，**投递不要求子任务再生成一段播报**。→ 判据：**"它会自己汇报"不能当契约**——免播报必须由派生参数决定，注册表要留下 not required 的记录。
- **★精确 `NO_REPLY` 或空输出都填不上"缺结果"的坑**：子代理**必须返回有意义的结果或具体阻塞**；**精确的 `NO_REPLY` 响应或没有输出，不能满足缺失的子结果**，会触发**正常的 missing-answer recovery**；**保留了完成记录但没有可见结果**时，交给 requester 的是 **`(no output)`**——**多条子结果合并收集时也一样**。→ 判据：**把"沉默"当成功是投递漏洞**——空与 NO_REPLY 必须走缺答恢复，而不是静默结案。
- **★去重靠"完成记录 + 源消息投递事实"，不靠静默令牌**：**重复投递由已记录的完成事实与源消息投递事实抑制**；**子代理与内部父级复审轮不使用 silent token 去重**。→ 判据：**"发过没发过"必须可查**——去重键要落在持久记录上，而不是某次调用里的临时标记。
- **★等待态是四元组：waiting + continuation runId + blockingRunId + consumed 事实**：完成在等 requester 时，投递记录带 **`requesterDelivery.state: "waiting"`**、已分配的 **continuation `runId`**，以及**另一个 requester 轮占用邮箱时的 `blockingRunId`**；**pending handoff 没有终态的非投递处置**；transcript owner **提交输入后立刻记 `state: "consumed"` 与消费它的 run，且在 requester source 结算之前**；注册表读者**直接用这条已存事实**；**普通 requester run 结束或后续 follow-up 接管，都不会丢弃等待中的结果**。→ 判据：**"父轮结束了就作废"是丢结果的主因**——状态必须由 registry 事实推进，不由进程生命周期推断。
- **★先把子结果 commit 进 requester transcript，再调模型**：requester 的 completion turn **在调用模型之前**就把子结果提交到 requester transcript；**已提交的结果永不再派发**；若该轮随后在回答前失败（如 provider 不可用），**结果仍算已投递**：该轮在聊天里显示自己的错误，**下一轮从 transcript 读到结果**；若已回答但答复没到渠道，或该轮因记录在案的原因结束，**保留该结果**；**未确认的渠道发送在 requester 消费后仍是 ambiguous**。→ 判据：**"调用成功才算投递"会重复劳动**——落稿是投递点，模型失败不该重派子结果。
- **★没有重试阶梯、没有次数上限、没有过期，但永久拒绝要冻结**：**派发前取消、worker 超时、preparation 失效等可重试拒绝**会让 wake **保持 pending 并带最后一次错误**，sweeper 会再次唤醒；**没有 attempt limit、retry ladder 或 expiry**；**永久拒绝会扣留结果并带该错误**，结果**仍在子会话可读且不再派发**；requester 绑到**被移除的 managed worktree**属永久拒绝，**必须先显式恢复 worktree**；**移除进行中属暂时态，wake 保持 pending**；普通完成投递维持既有 frozen-result 重试策略与投递身份，**不新起 requester-settle 尝试**。→ 判据：**"无限重试"和"一次失败即终局"都错**——要按可重试/永久拒绝分类，且永久拒绝要可读可审计。
- **提升层**：工作流（完成投递状态机）/ 工具（registry 投递事实）/ 可复用 Skill（子代理结果回收契约）。触发词：expectsCompletionMessage:false、NO_REPLY、missing-answer recovery、(no output)、requesterDelivery waiting、blockingRunId、committed before model、no attempt limit、permanent refusal。

## r983B · 嵌套子代理的三处边界：spawn 时快照发送者策略、改深度上限会追溯生效、重置会取消未完成子代理

（来源：docs.openclaw.ai `tools/subagents/nesting` 254,986 B / `3ebcab79e030`，2026-11-20 r983B 本轮实拉；与 §r736C 并发 lane、§486 限额分工——那两处管"开几条 lane / 上限多少"，本条管"权限与生命周期在嵌套时的归属"）

- **（r983B-5）子代理拿到的是 spawn 那一刻的发送者策略快照**：子代理在**被创建时**捕获请求方的有效发送者策略；**无发送者的子 run 与已认证操作员续跑都保留这份快照**，即使上游策略后来变了；**新的外部通道轮次打向该子代理时才重新解析当前策略**。全局/agent/provider/沙箱/子代理限制始终叠加生效。角色与控制范围在 spawn 时写进会话元数据留痕。
- **（r983B-6）深度策略是"当前权威"，改上限会追溯改变既有会话的能力**：递归深度上限调低后，**已存在的会话会失去递归编排工具**（调高则获得）——所以"改个配置"不是只影响新任务，它当场改写老会话能做什么；改之前先想清楚在跑的会话还需不需要编排。
- **（r983B-7）原地全量重置要连带取消未完成的 native 子代理**：该会话下未完成的子代理（含已 yield 的、以及完成回调请求方与控制器不同的）都会被取消；**取消不完整时重置必须先报失败再清空对话**，让人去看剩余任务并重试；子代理转录与无关会话保留。**显式取消编排者会级联到全部后代**。→ 判据：**"重置了但子代理还在跑"是状态分裂**：清对话前先确认取消收干净，收不干净就失败退出，不要带着残留继续。**提升层**：工作流 / 可复用 Skill。
- **触发词**：subagent nesting、sender policy snapshot、senderless child、operator resume、new external channel re-resolve、role/control scope in session metadata、depth policy authoritative、retroactive tool gain/loss、in-place reset cancels children、yielded children、cancel incomplete reports failure、explicit orchestrator cancel cascades。

## r987A · 让出后的栅栏移交：停新 steering、冻结子批次、写入前重校验（来源：docs.openclaw.ai `concepts/subagent-yield-handoff` 282,152B / `edafc5cdebf9`，2026-11-20 r987A 本轮实拉；126/295 行已覆盖“让出传完成所有权不传授权”“续跑沿用 spawn 时 requester 策略”，本节点只收交接过程的编排增量；逐串命中 `An accepted yield stops new steering immediately` / `Persist yield intent, freeze the child run IDs, advance the batch generation, and clear the old requester-turn binding` / `The batch is revalidated before the write commits`）

- **★让出被接受的那一刻就停新 steering，但同一条模型响应里的工具调用要先结算**：原文 **`An accepted yield stops new steering immediately`**；**同一模型响应中的工具调用会先各自结算再结束这次执行**（每个调用保留自己的结果）；**stop、超时与权限撤销仍可在结算过程中取消这些调用**。→ 判据：**“让出”不是“立刻掐断”**——它是先关门（不再接新 steering）、再把手上这批调用结完；把让出当硬中断会留下“有调用无结果”的账。
- **★交接是一个五步事务：持久意图 → 冻结子 run id → 推进批次世代 → 清旧 requester-turn 绑定 → 保留完成结果并安排应兑付批次**：原文顺序：**persist yield intent, freeze the child run IDs, advance the batch generation, and clear the old requester-turn binding**；随后**保留已捕获的完成结果并安排欠下的批次**，并且**单个 announcement 不得另起一条竞争性续跑**（`Individual announcements must not start a competing continuation`）。→ 判据：**“谁该被恢复”由批次世代说了算，不由最后到达的通知说了算**——让每个完成通知各自去续跑，等于同一任务被复活多次。
- **★栅栏在写入提交前必须重校验，继任者拿自己的栅栏**：在把一个已让出的 requester 再准入一轮之前，恢复方会把**已结束执行的 fence 移交**给当前**持久子批次**；**批次在写入提交前重新校验**；**缺失或已被收养的批次、无关的 run fence、未完成的恢复或投递工作仍被栅栏挡住**；随后**继任者获得自己的执行 fence**，所以它完成时不会误吞后续用户输入。→ 判据：**“换人接手”要先换栅栏再放行**——只改指针不重校验，旧执行的迟到结果会写进新批次。
- **提升层**：工作流（让出/恢复事务顺序）/ 工具（批次世代与执行栅栏）/ 可复用 Skill（子代理交接检查表）。

## r992A · 子代理四契约：只有已发布可被委派 · 路由靠"何时该用我"描述 · 并行上限显式 · 行为不对先修指令（来源：docs.n8n.io `build/build-and-manage-agents.md` 18,841B / 6b36d625fe75，2026-11-20 r992A 本轮 .md 实拉；与 r736C lane 契约分工——那条管协调者三阶段与五瓶颈，本条管委派对象的准入与路由；逐串命中 `pick a published agent from your project` / `When should this agent be used?` / `maximum number of sub-agents that run in parallel` / `refine the instructions first before adding more tools`）

- **（r992A-1）委派对象必须是已发布版本，草稿不可被委派**：子代理只能从**项目里已发布的 agent** 里选——草稿再怎么改都不影响在跑的委派链。→ 判据：**委派链钉在发布快照上**；允许委派草稿等于让上游编辑随时改变下游行为。
- **（r992A-2）路由契约是一段"何时该用我"的自然语言描述**：添加子代理时必填 **"When should this agent be used?"**——主 agent 靠这段描述决定何时委派，而不是靠名字或工具清单猜。→ 判据：**委派路由的质量=触发场景描述的质量**；子代理接不到活或接错活，先改这段描述。
- **（r992A-3）子代理并行上限是显式设置项**：agent 设置里可定**同时运行的子代理最大数**。→ 判据：**扇出要有闸门**；不设上限的委派树在宽任务上会指数放大成本与限流风险。
- **（r992A-4）agent 行为不对，先精修指令再加工具**：官方排障顺序——**指令写具体（角色/语气/边界/偏好工具），行为不符先改指令，而不是先堆更多工具**。→ 判据：**工具是能力，指令是决策**；决策错了加能力只会错得更快。与 r991A 动作元数据修法互补：那条管"工具被用错"，本条管"agent 整体行为偏"。

- **提升层**：工作流（委派准入与路由）/ 工具（并行上限）。触发词：published-only sub-agent、When should this agent be used、max parallel sub-agents、instructions before tools。

## r995B · 委派两形态与路由描述、子级发布前置检查（来源：github.com/n8n-io/skills `n8n-agents-official/references/SUB_AGENTS.md` 2,699B `ec581d9bcfcb`，2026-11-20 r995B 全文实读；useWhen 0 命中；子级发布与 wb-release-maintain r567A activeVersionId 假生效增量合并——那条管单体发布字段≠服务面，本条管父级校验不遍历子级；模型路由部分按用户偏好剔除不落）

- **★saved 与 inline 是两种委派形态，useWhen 是路由提示词**：saved sub-agent=同项目另一个 Agent（自带 instructions/tools），用于**父级不该携带工具或能力的专家**；inline（无 subAgentId）=**父级的副本**，用于需要干净上下文的并行/长子任务。两形态子级都干净起步：只见 goal/context/expectedOutput，**父级要在指令里被明确告知"把子级需要的一切放 context"**。`useWhen`（≤512 字符）是父级决定委派的依据，**本质是工具 description**——要具体到业务对象（"发票/退款/账单历史类问题都委派"胜过"账单相关"）。平台约束：委派只许一层深（子级不能再委派）、并行子数 maxChildren 1–20 默认 10（与 ed r758A 四维预算同族，n8n 面只有两维）。→ 判据：**选形态先问"要不要独立工具面"**——要专家选 saved，要干净并行选 inline；useWhen 含糊=路由乱委派。**提升层**：工具（两形态/约束）/ 可复用 Skill（useWhen 写法）。
- **★子级发布是父级上线的前置条件，且校验链不查它**：Preview 跑的是**子级 draft**——测试全绿；`validate_agent` 与 `publish_agent` **都不检查子级发布状态**；生产调用未发布子级直接失败，**父级静默降级为不带子级自答**（官方 live 验证，只留错误信息不中断）。→ 判据：**"父级校验通过"不含依赖闭包**——发布检查单必须显式遍历每个 saved 子级的发布状态；验收要断言子级真被调用（trace 里有 Sub-agent 事件），不是父级答对了就算过（答对可能正是降级自答）。**提升层**：工作流（发布检查单遍历依赖）/ 可复用 Skill（降级自答识别）。

## r996A · 无状态契约双侧声明、域 schema 每调用新鲜注入（来源：github.com/n8n-io/skills `n8n-ai-nodes-official/references/CHAT_SURFACE_PATTERNS.md` 20,358B `7773e7305dce`，2026-11-20 r996A 全文实读；双侧声明/新鲜 schema 注入 0 命中；与 subagent r995B"saved/inline 两形态干净起步"增量合并——那条管形态选择与父级供上下文，本条管契约写在哪+schema 时效）

- **★子代理无状态契约要写在两侧：router 侧工具 description + callee 侧系统提示词**：子代理契约是无状态——router 把完整请求放 chatInput，无共享记忆无隐式上下文；**只写一侧不够**：router 不写会假设隐式上下文存在，callee 不写会猜。两侧都写"此工具无状态，所有相关上下文放一条消息；要建条目就把全部必填字段一次给全"。读写共享记忆的子代理=调用方无法推理其行为、不可安全重试。→ 判据：**契约的每个参与方都要在自己的提示词面看到契约**——单侧声明=另一侧按默认假设行动；与 r707B"子 agent 不继承会话上下文"分工：那条管上下文构造，本条管契约声明位置。**提升层**：工作流（双侧声明）/ 可复用 Skill（契约文案）。
- **★会漂移的域 schema 每次子代理调用时重新拉取并模板进系统提示词，不硬编码**：Notion DB 属性选项/Linear 标签/CRM 字段会在运行时演化——硬编码进子代理系统提示词的 schema 几周后腐烂，子代理开始选不存在的选项；正确形态：子代理工作流开头 Get Database 节点拉 schema → `{{ $('Get a database').first().json.properties.toJsonString() }}` 模板进系统提示词，每次调用多一次 API 调用换"永不过期"；**高频热路径改 Data Table 缓存+TTL**。低调用量聊天助手直接每次拉。→ 判据：**提示词里的外部结构默认会腐烂**——要么运行时注入要么带 TTL 缓存，硬编码=定时炸弹；与 sa r994C"硬编码日期"同族：那条管时间常量，本条管结构 schema。**提升层**：工作流（新鲜注入模式）/ 工具（TTL 缓存分层）。触发词：无状态双侧声明、router description、callee 系统提示词、隐式上下文假设、共享记忆不可重试、schema 每调用重拉、模板注入、硬编码腐烂、不存在选项、Data Table TTL、热路径缓存。

## r1054A · 共享一个浏览器时，隔离靠"标签绑定 + 严格钉住"，抢标签要报错不要串台（来源：agent-browser.dev/sessions 22,924B / `3115c1249cfd`，2026-12-03 r1054A 本轮 `.md` 实拉；逐串命中 `Each session remembers which tab it is bound to (by CDP target id, persisted across daemon restarts)` / `a restarted daemon reattaches to the session's own tab instead of adopting the most recently active one` / `a session whose bound tab was closed gets a tab_gone error instead of silently acting on another session's tab` / `Another session cannot take a pinned tab ... (tab_locked)`）

- **★多代理共享浏览器时，隔离单位是"标签绑定"而不是"进程"**：不各自起浏览器、共用同一 Chrome 时，每个会话按 CDP target id 记住自己的标签，**守护进程重启后重新挂回自己那个标签**，而不是接管"最近活动"的那个。→ 判据：**共享资源上的"谁在操作什么"必须持久化成显式绑定**；靠"最后活动窗口"这种隐式状态，重启/空闲回收后两个代理就会互换战场，症状是"我明明打开的是 A 站"。
- **★严格模式要"失败显式"：标签被关报 `tab_gone`，被别人占用报 `tab_locked`**：加 `--pin-tab` 后，绑定标签被关闭时直接 `tab_gone`（附 targetId、可选 lastUrl），**绝不静默转到别人的标签上执行**；钉住期间其它会话拿不走这个标签。→ 判据：**共享上下文的错误必须"停"而不是"降级"**——自动换标签看似恢复了流程，实际把 A 的点击打进了 B 的页面，是最难复盘的一类串台。恢复路径要写死：`tab new` 或从 `tab list` 重选。
- **★绑定要"粘"在会话上，不能按命令临时决定**：`--pin-tab` 按会话粘住，需显式 `--no-pin-tab` 才解除；显式 `close` 才释放钉住。→ 判据：**并发安全靠"设置生命周期长于单次调用"**；每条命令各自决定钉不钉，等于没有钉。
- **提升层**：工作流（多代理共享资源）/ 可复用 Skill（共享上下文隔离与失败显式）。触发词：tab pinning、target id、pin-tab、tab_gone、tab_locked、adopting the most recently active tab、shared Chrome。

## r1054A · 安全约束要落盘、失败关闭、且不允许被"空值"清空（来源：同上 `agent-browser.dev/sessions`；逐串命中 `The security settings (--allowed-domains, --action-policy, --confirm-actions) also survive a daemon restart` / `written before a new value takes effect, so idle expiry, a crash, a kill or an upgrade does not silently drop containment` / `An empty --allowed-domains is an error, so the filter cannot be cleared on a live session` / `If the file exists but cannot be read or parsed, or on Unix is readable by other users, the daemon refuses to start`）

- **★限制参数要独立落盘、先写后生效，跨重启存活**：`--allowed-domains` / `--action-policy` / `--confirm-actions` 存在会话 socket 旁的 **owner-only 文件**里，**新值写入成功后才生效**，所以空闲回收、崩溃、被杀、升级都不会"静默丢掉 containment"；重启后以文件为准，环境变量只在没有文件时使用。→ 判据：**"权限只在启动命令里"等于没有权限**——进程一重启就回到默认；把安全设置与普通配置分开持久化，是让限制比进程活得久的最小代价。
- **★权限文件读不了/解析失败/被他人可读 → 拒绝启动，而不是退回默认**：原文 daemon `refuses to start and names the file`。→ 判据：**安全配置的失败模式必须是"不启动"**；退回默认等于一次文件损坏就换成全开，攻击面从"配置错误"升级为"默认放行"。
- **★白名单不允许用空值在线清空，只能 close 后重置**：`An empty --allowed-domains is an error`；`--relaunch` 会保留它，`close` 才移除。→ 判据：**"清空=全开"这种语义要在入口拦住**——否则一条误传的空参数就把围栏拆了；要放开必须走显式的、可审计的重建路径。
- **提升层**：工具（安全设置持久化）/ 治理（失败关闭与降级边界）。触发词：survive daemon restart、owner-only file、written before it takes effect、empty allowed-domains is an error、refuses to start、containment never widened。

## r1057C · 给模型的工具面要按"能不能读出凭据"裁剪：默认不挂 cookie/state 命令（来源：agent-browser.dev/eve 3,216B / `447519a339cb`，2026-12-03 r1057C 本轮 `.md` 实拉；逐串命中 `Cookie, storage, and saved-auth-state commands are intentionally not exposed by the extension because they can reveal credential material to the model` / `allowedDomains restricts navigation and subresources` / `contentBoundaries wraps page output in boundary markers` / `maxOutputChars truncates large page output` / `The tools run agent-browser inside the agent sandbox, so the browser process, downloads, screenshots, and state stay out of the Next.js runtime` / `install them in the eve sandbox template so sessions start warm`）

- **★工具面裁剪要按"能力会不会把凭据送进上下文"，不是按"用不用得上"**：eve 扩展**故意不暴露** cookie、storage、saved-auth-state 命令，理由是它们会把凭据材料直接暴露给模型。→ 判据：**"模型能调用"就等于"模型能看到返回"**；只靠提示词写"不要读 cookie"是软约束，不挂这个工具才是硬约束。
- **★挂在沙箱里的浏览器，进程/下载/截图/状态都不进宿主运行时**：工具在 agent sandbox 内跑 `agent-browser`，只把结果回传。→ 判据：**把"能执行"与"能接触宿主文件系统"分开**；子代理需要浏览时，优先给它一个隔离执行面，而不是宿主浏览器。
- **★挂载参数就是它的治理面**：`allowedDomains` 同时约束导航与子资源、`contentBoundaries` 给页面输出加边界标记、`maxOutputChars` 截断大输出、`inlineScreenshots` 决定截图是否内联。→ 判据：**给子代理配浏览器时，这四项要显式写死**；默认值不写，等于把边界交给调用方临场决定。
- **★预装优于首用安装**：生产环境应在 sandbox 模板里预装浏览器与依赖，让会话"开即热"；首用安装只适合开发。→ 判据：**把安装耗时从任务路径里挪出去**，否则首个任务的成功率会被网络与编译时间决定。
- **提升层**：可复用 Skill（子代理工具面治理）/ 工作流（沙箱浏览器挂载）。触发词：intentionally not exposed、credential material to the model、allowedDomains、contentBoundaries、maxOutputChars、sandbox template warm、browser outside runtime、credential.resolve、browser.launch、launch.mutate、plugin run 仅自定义、confirm-actions plugin:name:capability。

## r1058C · 插件能力要按"能力类型走专用命令路径"，通用入口只留给自定义能力（来源：agent-browser.dev/security 23,788B / `20e4cfe4ac9f`，2026-12-03 r1058C 本轮 `.md` 实拉；逐串命中 `Credential plugins receive credential.resolve` / `Browser provider plugins receive browser.launch` / `Launch mutator plugins receive launch.mutate` / `Generic command plugins receive the request type passed to plugin run` / `plugin run is for command.run and custom capabilities` / `Core capabilities and protocol request types use their dedicated command paths so credential, browser-provider, and launch-mutator access stays inside the normal policy gates` / `--confirm-actions plugin:vault:credential.read`）

- **★能力面按类型分四档，各有专用入口**：凭据 `credential.resolve`、浏览器 provider `browser.launch`、启动改写 `launch.mutate`、通用命令 `command.run`/自定义。前三类**必须走专用命令路径**（`auth login --credential-provider`、`--provider`、启动选项），不能从通用入口进。→ 判据：**"一个万能 `plugin run`"会把凭据/启动改写这类高权能力绕开策略门**；高权能力要有专属动词，审计才有意义。
- **★每档能力都能单独挂确认门**：`--confirm-actions plugin:<name>:<capability>`，例如 `plugin:vault:credential.read`、`plugin:cloud-browser:browser.provider`、`plugin:stealth:launch.mutate`。→ 判据：**授权粒度是"能力"不是"插件"**——同一个插件里的读凭据与解验证码要有不同门槛，别一键全放行。
- **★通用入口只服务 `command.run` 与自定义能力**：核心能力与协议请求类型走各自命令，因此凭据、provider、启动改写始终落在正常策略门内。→ 判据：**给子代理/插件授权前先问"它需要哪一档能力"**，能只给 `command.run` 就不要给 `credential.read`。
- **提升层**：可复用 Skill（插件能力授权矩阵）/ 工具（确认门语法）。触发词：credential.resolve、browser.launch、launch.mutate、command.run、plugin run only for custom、dedicated command paths、confirm-actions plugin:name:capability、policy gates。

## r1071B · 大变更集按"相关文件"打包分治，规则按文件特征匹配（来源：GitHub `alibaba/open-code-review` README 16,884B / `06935a1b62e9`，2026-12-04 r1071B 实拉；逐串命中 `Smart file bundling` / `message_en.properties and message_zh.properties are bundled together` / `Each bundle runs as a sub-agent with isolated context` / `divide-and-conquer strategy that stays stable on very large changesets` / `Fine-grained rule matching` / `template-engine-based rule matching is more stable and predictable` / `coverage requirements`）

- **★按"必须一起看"的文件打包，一包一个子代理、上下文隔离**：同一语义单元的多文件（如 `message_en.properties` 与 `message_zh.properties`、接口与实现、迁移与回滚脚本）归入同一评审单元；每包独立上下文，包间可并发。→ 判据：**按目录或按文件数平均切，会把"必须对照才能判断"的一对拆到两个代理**——各自都看不到对方的约束，结论必然片面；按语义打包才让分治在超大变更集上仍然稳定。**提升层**：工作流（任务切分）/ 工具（子代理并发）。
- **★规则按文件特征做模板匹配，不做"一段通用话术打天下"**：先按路径/语言/文件类型解析出适用规则集，再交给模型；规则命中在源头降噪，比自然语言泛泛嘱咐更稳定可预测。→ 判据：**"注意安全、注意性能"这类通稿会同时抬高噪声与漏检**——把规则绑定到文件特征，模型注意力才落在真正适用的条款上。**提升层**：工作流（规则路由）/ 可复用 Skill（规则模板）。
- **★分治必须配覆盖率下限与可续跑**：报告声明覆盖了哪些包、哪些被跳过；中断后可按区间/提交续跑，而不是从头再来。→ 判据：**没有覆盖率声明的"评审通过"只是抽样通过**；不能续跑的长任务，一次超时就等于全部作废。**提升层**：工作流（覆盖率/续跑）。
- **提升层**：工作流（语义打包、覆盖率、续跑）/ 可复用 Skill（规则模板）/ 工具（并发子代理）。触发词：smart file bundling、isolated context per bundle、i18n pair、rule matching by file traits、coverage requirements、resume review。

## r1072C · 双评审并行：同 scope 同上下文、重叠加权、分歧自裁、只报统一结论（来源：GitHub `cursor/plugins`·`thermos/skills/thermos/SKILL.md` 1,532B / `c272effc404b`（经 README 27,676B `973c559ce126` 定位），2026-12-04 r1072C 实拉；逐串命中 `Launch both thermo-nuclear review subagents in parallel` / `Gather the diff and any file/context excerpts needed for reviewers to evaluate the change without guessing` / `Pass each subagent the same scoped diff/file context` / `return prioritized findings with file references and evidence` / `findings first, deduplicated across reviewers` / `Weight overlapping findings more heavily` / `resolve disagreements with your own judgment` / `do not restate them wholesale. Surface the unified verdict`）

- **★两个评审员是两副镜头，不是一个评审跑两遍**：同一份改动分给两个独立子代理，各自负责**不同失败族**（例：缺陷/安全/dev-ex 回归 vs 可维护性/结构/文件膨胀/抽象腐化），同一条消息里并行启动，各回一份带文件位置与证据的**分级**清单。→ 判据：**并行要先分镜头**——两个同 prompt 的评审只会产出两份高度重叠的意见，等于花两倍成本买一份结论。**提升层**：工作流（评审编排）/ 可复用 Skill（评审镜头清单）。
- **★发出去之前先把上下文取齐，评审员不许靠猜**：分发前收集完整 diff 与必要的文件片段，把**同一份 scope 与同一份上下文**交给每个评审员；让他们评价"改动本身"，而不是评价"自己想象出来的调用方"。→ 判据：**评审质量的上限由分发时的上下文完整度决定**——缺上下文的评审会给出"看起来没问题"或"这里可能有问题"，两种都不可执行。**提升层**：工作流（上下文装配）/ 工具（diff 与片段抽取）。
- **★合并规则：发现优先、跨评审去重、重叠者加权、分歧自裁、只报统一结论**：先把所有 finding 按严重度排出，**两个评审都指到的问题加权上调**；两者结论冲突时由主代理按证据自行裁定（不投票、不并列）；子报告已给用户看过的，不再整段复述，只给统一判定、最高信号项与仍未确定的部分。→ 判据：**"两份报告都在这"不是结论**——合议的价值在于收敛；重叠即更强的证据，冲突必须有裁决人。**提升层**：工作流（结论收敛）/ 模型（证据权衡）。
- **提升层**：工作流（双镜头并行 + 合并规则）/ 模型（分歧裁决）/ 可复用 Skill（finding 格式）。触发词：thermo review、two lenses、same scoped diff、without guessing、prioritized findings with evidence、deduplicated、weight overlapping findings、resolve disagreements、unified verdict。

## r1091C · 评审必须换上下文换代理：执行者不自审，spawn 只带该站工具与会话模型

> 来源：同上 agent-rails README（2026-12-05 r1091C 实拉，逐串命中 `review: spawn("review", { tools: ["read", "grep"] })` / `starts a fresh agent with its own context and only the tools you give it` / `spawn runs claude -p with only the station's tools, no settings and no MCP servers, on the session's model` / `A station cannot switch the model` / `A skill ... review its own work` 与 rail 的 `a fresh agent` 对照）

- **★"审自己的活"不是评审，是复述：评审站必须起全新上下文的新代理，且只给它该站需要的工具**：原文把技能与 rail 的差别列成一行——技能里是 `review its own work`，rail 里是 `starts a fresh agent with its own context and only the tools you give it`（示例评审站只给 `read` + `grep`）。→ 判据：**同一个上下文里的"我再检查一遍"会继承自己刚形成的结论**——评审要有独立起点（新会话/新代理）、独立输入（diff 或产物，不是作者的推理过程）、受限工具（只读，避免边审边改把证据改掉）。**提升层**：工作流（评审隔离）/ 可复用 Skill（评审站模板）。
- **★被 spawn 的代理只继承会话模型与最小配置：不带 settings、不带 MCP，站内不得换模型**：原文 `spawn runs claude -p with only the station's tools, no settings and no MCP servers, on the session's model`、`A station cannot switch the model`。→ 判据：**评审结果要可比，先把变量钉住**——同一批任务里换模型/换插件/换 MCP，评审差异就分不清是产物问题还是评审环境问题；"这一站想用更强的模型"应上移到编排层决定，而不是藏在某个站里。**提升层**：工作流（可复现评审）/ 工具（子代理启动参数）。
- **提升层**：工作流 / 可复用 Skill / 工具。触发词：评审换上下文、执行者不自审、fresh agent、只给只读工具、spawn 不带 settings/MCP、站内不换模型、评审变量钉定。

## r1094B · 角色是技能集、决策上行看板、进展边做边报（来源：raw.githubusercontent.com/skillcdn/skills/main/README.md 34,200B `a8f6f2c8c154`，2026-12-05 r1094B 一手 raw 实拉；逐串命中 `A role is a set of skills.` / `The skill's stops are the board's decisions.` / `raises a decision to the person who can make it and goes on with other work until it is answered` / `Nothing is spent, posted or deployed in passing.` / `takes it, reports as it goes, hands in what it made` / `with a name, a role and a manager`）

- **★角色＝一组技能，不是一段人设提示词**：市场岗=广告+广告调研+图文链，开发岗=建站+部署+支付+后台。→ 判据：**用"他会什么"定义角色，比用"你是一位资深……"定义可靠**——人设不带来能力，技能集才带来可执行的步骤与验收；换人时换的是技能集，不是改语气。→ **提升层**：工作流（编排）/ 可复用 Skill。
- **★技能里"必须人决定"的停点，就是看板上的一条决策项：抬给能决定的人，然后继续做不依赖它的其他工作**：`raises a decision to the person who can make it and goes on with other work until it is answered`，且 `Nothing is spent, posted or deployed in passing.`。→ 判据：**等人不等于停工，也不等于可以顺手代决**——把"待你决定"显式挂在看板上（谁、决定什么、卡住哪条），同时推进别的线；花钱/发布/发消息这类出站动作绝不"顺手"完成。→ **提升层**：工作流（异步协作）。
- **★进展要边做边报，交付时交"成品 + 过程记录"，不是最后一次性汇报**：`takes it, reports as it goes, hands in what it made`。→ 判据：**只在结尾汇报，等于中途没人能纠偏**；`as it goes` 的记录同时是复盘与审计材料。→ **提升层**：工作流。
- **提升层**：工作流 / 可复用 Skill。触发词：角色是技能集、看板决策项、抬给能决定的人、继续做别的、不顺手花钱发布、边做边报、交成品加过程。

## r733A · 级联错误、自包含任务书与预算相乘（来源：2026-11-11 r733A 本轮独立实拉，≥2 独立域一手交叉）

> 模块：OI｜二轮深化第 4 批｜本轮定位：OI 3703B/7 条（全库最薄）· DI 3886B/6 条 · AI 3926B/6 条 · PDI 4116B/6 条

### r733A-1 ★编排失败是分布式系统故障，错误必须上浮且在交接边界做输出校验

Microsoft 官方逐字把多智能体编排归入 "classical distributed systems problems such as node failures, network partitions, message loss, and cascading errors"，并给出两条硬动作："Validate agent output before you pass it to the next agent"、"Surface errors instead of hiding them, so downstream agents and orchestrator logic can respond appropriately"；原因逐字 "Low-confidence, malformed, or off-topic responses can cascade through a pipeline"，接收方应 "retry, request clarification, or halt the workflow to avoid bad input propagation"。判据：① 子 agent 结果进入下一跳之前必须有质量门（重试 / 请求澄清 / 中止三态），"看起来合理"不构成验收证据；② 错误不允许被中间层吞掉——隐藏错误等于让下游在脏输入上继续推理；③ 输出非确定性 ⇒ 验收用 "scoring rubrics or language-model-as-judge evaluations rather than exact-match assertions"，逐字精确匹配断言是错误验收方式；④ 隔离还须带 "Security trimming must be implemented in every agent in the pattern"——每个 agent 各自裁权限，不能指望编排器统一裁剪一次。与 r728A「完成投递积压 / 静默关停」分工：那条管结果交付与关停语义，本条管内容污染与故障传播。

### r733A-2 ★子 agent 缺信息是任务书漏字段，不是上下文给少了；会话键复用会覆盖编排器 persona

WSO2 官方逐字："By default a sub-agent is isolated: it receives only the task the orchestrator composes in its tool call, and runs in a fresh session"；"the trade-off is that results depend entirely on the orchestrator writing self-contained subtask specifications, which is also the pattern's main failure mode"；"Because the sub-agent cannot see the conversation, anything it needs must be in the task description"。⇒ 排查「子代理答非所问 / 缺信息」的正确动作是补全 handoff 字段并写进工具描述，而不是放开全量上下文（那会同时毁掉故障隔离）。存储侧逐字："Never reuse the orchestrator's session key"——"A sub-agent writing into the orchestrator's session pollutes it with the sub-agent's internal turns, and the store keeps only the latest system message per key, so the sub-agent's persona overwrites the orchestrator's"；"Never let two concurrent runs share the same memory instance and session ID"（两 run 交错成 "a single corrupted conversation"）。判据：① 默认无状态子 agent，确需记忆则按「子 agent × 会话」独立取键；② 会话键是身份容器不是聊天室编号，共用会把 persona 写没；③ "workers do not see each other's outputs" 是编排模式的显式属性，跨 worker 共享事实必须经编排器显式下发。与豆包自留地 `wb-context-compressor` 的 session key（n8n 多用户跨 run 混串）不同面：那条管跨用户隔离粒度，本条管父子 persona 覆盖与并发 run 交错损坏。

### r733A-3 ★迭代预算按层级相乘、token 复利；交接载荷按 schema 而非 transcript，编排器不得当累加器

WSO2 逐字："Every delegation is a full agent run with its own prompt, its own tool-calling loop, and its own tokens. A sub-agent that averages four reasoning steps turns one call into five"；"Token spend compounds. The orchestrator pays for the sub-agent's entire run, then pays again to reason about the result"；"Latency is additive"；"Iteration budgets multiply. Each agent enforces its own maximum iterations, so the worst case is their product, not their sum"。⇒ 两层各设 10 次迭代上限，最坏是 100 不是 20；层级越深越要逐层压上限并保持浅。LMVersity 逐字："A transcript records how an agent got somewhere, not where things stand"（整段转录把探索路径与已定结论同等可信地喂给下游）、"The orchestrator ends up holding the sum of everyone's context instead of the sum of everyone's conclusions — the single-bloated-agent failure mode rebuilt with extra hops"、"merge and discard once a worker's result has been folded into the plan, keeping the merged conclusion and a pointer back to the worker's original payload, not the payload itself"。判据：① handoff 按 schema（goal / decided facts / pointers / next steps）构造，每次交接自问「我是不是直接粘了 transcript」；② 每个跨交接的 finding 带指针（文件路径 / 查询 / 来源标签），否则出错只能全链路重跑；③ 共享黑板必须带单写者 + 时间戳 + 已定/半成形区分，"An unmoderated blackboard is a design that was never actually chosen, just defaulted into"；④ 验收看编排器上下文是随 worker **数量**增长还是随 worker **输出量**增长——后者说明上游没做合并。与 r732C「压缩不可逆 ⇒ 上下文做成窗口外可查询对象」互补：那条给可恢复性架构，本条给编排器在窗口内就别堆全量的合并纪律。

**提升层**：可复用 Skill（OI 模块方法论）/ 工作流（决策或编排的验收链）。

### r733A 来源与判非

- Microsoft Learn《AI agent orchestration patterns》→ https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/ai-agent-design-patterns（WebFetch 200 全文逐字，2026-11-11）
- WSO2 Integrator《Multi-Agent Systems》Last updated 2026-10-16 → https://wso2.com/integration-platform/docs/saas/develop-and-test/integration-artifacts/ai-integrations/agents/multi-agent（WebFetch 200 全文逐字）
- LMVersity《Multi-Agent Context Mistakes》Lesson 125/131，Updated 2026-09-15 → https://lmversity.com/learn/context-engineering/multi-agent-context-mistakes（WebFetch 200；页面自述 AI-assisted, not yet individually reviewed，已与两家官方逐字交叉）
- 二手不落地：subagentic.ai 转述 GitHub Engineering Blog（2026-02-24）、clarigital.com Agentic AI Atlas（WebSearch 快照仅作方向佐证）。
- 判非：`session key` / `circuit breaker` 命中均在豆包自留地（wb-context-compressor / wb-execute-discipline），语义为隔离键选取与重试熔断，不构成重叠；豆包自留地 WB 0 落地。

- 窄串 `cascading errors` / `self-contained subtask` / `iteration budgets multiply` / `handoff schema` / `shared blackboard` / `security trimming` 全库 SKILL.md **0 命中**（本批脚本机检）；`session key` 命中集中于豆包自留地 `wb-context-compressor`（n8n 跨 run/多用户隔离键）、`circuit breaker` 命中于 `wb-context-compressor` 与 `wb-execute-discipline`（自校正循环上限 / provider failover），语义分别为「隔离键选取」「重试熔断」，无一条给出父子会话 persona 覆盖、交接边界输出校验或迭代预算相乘 ⇒ 净新。
- 既有 §核心判断「能一次完成就不要拆多个 Agent」与 WSO2 "A single agent with five tools is usually better than two agents with three tools each" 同向，本轮不重复立论，只补拆开之后的失败面；r728A 五条运行期事实（准入/并发/陈旧窗口/静默关停/投递积压）不复用。
- 豆包自留地 `wb-execute-discipline` / `wb-context-compressor` WB 永不落地；本轮落 `engineering/wb-subagent-delegation` 载体自身，0 新建。
- 换道：subagentic.ai 对 GitHub Engineering Blog 的转述属二手（页面自陈转载），且 deadlock / tool loop 已被既有自校正循环上限覆盖 ⇒ 只作方向佐证不作落地；LMVersity 页面自述 AI-assisted 未逐条人工复核，故其结论一律与 WSO2 / Microsoft 官方逐字交叉后才采纳。

### r745B 调度触发规则与回填语义（2026-11-14 实拉 · OI 编排）

> 与 §r733A（编排错误上浮 / 交接边界输出质量 / 迭代预算相乘）分工：那条管**单个子 Agent 的输出与成本**，本条管**上游状态集合如何决定下游准不准入**，以及「补跑」这个动作的真实语义。判重：`trigger_rule` / `upstream_failed` / `all_done` / `none_failed` / `depends_on_past` / `fail_fast` / `data_interval` / `logical date` / `catchup_by_default` / `all_done_setup_success` / `cascaded skip` 全库 SKILL.md **0 命中**；`backfill` 2 命中在 `agent/agent-guild`（value backfilling = 稀疏反馈回传 / memory session-backfill = 记忆回填），`catchup` 2 命中在 `engineering/wb-release-maintain`（r533A 跨版本升级迁移 catchup 循环）与 `engineering/wb-artifact-verification`，`DAG` 8 命中为 SCM 因果图与通用语境，`choreography` 1 命中在 `engineering/ei-reliability`（编排模式选型表）—— 均非「调度状态机」，登记不复用 ⇒ 净新。

### r745B-1（默认 all_success 把「跳过」当失败级联：分支下游必须显式换规则）
- **原文**：Apache Airflow 3.4.0 官方 `core-concepts/dags.html` 逐字「By default, Airflow will wait for all upstream (direct parents) tasks for a task to be successful before it runs that task. However, this is just the default behaviour, and you can control it using the `trigger_rule` argument to a Task.」；13 项规则清单含 `all_success`(default) / `all_failed` / `all_done` / `all_done_setup_success` / `all_done_min_one_success` / `all_skipped` / `one_failed` / `one_success` / `one_done` / `none_failed` / `none_failed_min_one_success` / `none_skipped` / `always`；官方 Note 逐字「It's important to be aware of the interaction between trigger rules and skipped tasks, especially tasks that are skipped as part of a branching operation. **You almost never want to use `all_success` or `all_failed` downstream of a branching operation**.」「Skipped tasks will cascade through trigger rules `all_success` and `all_failed`, and cause them to skip as well.」；官方示例逐字「task3 is downstream of task1 and task2 and because of the default trigger rule being `all_success` will receive a **cascaded skip** from task1」「task4 ... will not be skipped, since its `trigger_rule` is set to `all_done`」；分支示例「The join task will show up as skipped because its `trigger_rule` is set to `all_success` by default ... By setting `trigger_rule` to `none_failed_min_one_success` in the join task, we can instead get the intended behaviour」。Astronomer 官方指南逐字「With the `all_success` rule, the `end` task never runs because all but one of the `branch` tasks is always ignored and therefore doesn't have a success state.」「unless all branches are run, at least one upstream task will always be in a `skipped` state」。
- **判据**：① **多 Agent 编排只要出现条件分支 / 可跳过路径，汇合节点必须显式声明触发规则**（等价 `none_failed_min_one_success`：无人失败且至少一人成功），不得沿用「都成功才继续」的默认；否则「部分子任务按设计被跳过」会让汇总节点静默不跑，症状表现为「任务没触发」而非「失败」，排查极易误判为调度故障。② 规则只看 **direct parents**，不是整张图的历史状态 ⇒ 汇总节点看到的是「直接上游」，跨层失败要显式上浮（接 §r733A 错误上浮）。③ 把 `skipped` / `failed` / `upstream_failed` / `removed` **分列记账**，不能压成「未完成」一个布尔：跳过是设计内路径、失败是异常、被上游连坐是传播结果。④ 与 §r733A 的交接边界校验互补：那条判「子 Agent 交回的东西够不够格」，本条判「这些状态组合起不起得动下一步」。
- **提升层**：编排 / 工作流 / 可靠性。触发词：触发规则、cascaded skip、分支汇合、none_failed_min_one_success、all_success 默认陷阱、直接上游、跳过不等于失败。

### r745B-2（状态判定有竞争态与独立终态，不能只测全成功/全失败；fail_fast 会连带禁用收尾规则）
- **原文**：Astronomer 官方《Apache Airflow trigger rules》逐字「If a task with the trigger rule `all_success` has one upstream task that is `skipped` and one that is `failed` / `upstream_failed`, **whether the downstream task is set to `skipped` or `upstream_failed` depends on which of the upstream tasks finishes first**. If the first upstream task that isn't successful ends with the state `skipped` the downstream task is skipped ... **If both upstream tasks, `skipped` and `failed`/`upstream_failed`, finish in the same scheduler evaluation period, the downstream task will be set to `upstream_failed`**.」；Airflow 官方 3.4.0 逐字「The `removed` Task Instance state means a task has vanished from the Dag since the run started. For trigger rules, `removed` is a terminal state: it **counts toward "done"** for rules like `all_done`, `all_done_setup_success`, and `all_done_min_one_success`, but it **does not count as `success`, `failed`, `upstream_failed`, or `skipped`**」；动态映射「removed upstream map indexes are also subtracted from the failure counts of `all_success`, `all_failed`, `none_failed`, `none_failed_min_one_success`, and `all_done_min_one_success`」；Astronomer 逐字「You can define a Dag in which any task failure stops the Dag execution by setting the Dag parameter `fail_fast` to `True` ... **you can't have any trigger rule other than `all_success` (and `all_done_setup_success`) in a Dag with `fail_fast` set to `True` and that teardown tasks are exempt and will still run**」；`all_done_min_one_success` 官方三条件「1. All upstream tasks are in either `success`, `failed` or `upstream_failed` state. 2. At least one upstream task is in the success state. 3. No upstream task is in the `skipped` state.」。
- **判据**：① **验收多 Agent 汇总不能只测「全成功」与「全失败」两种**，必须测混合态（skip + fail）并承认终态**依赖完成顺序**；并行子 Agent 的返回先后不可控时，要么显式固定裁决优先级，要么把结论写成「该组合下终态不确定」——两条都比假装确定强。② 「任务在编排期间消失」（`removed`）是**独立终态**：对 `all_done` 算「已完成」，但不算成功/失败/跳过 ⇒ 二值化状态模型会在这里漏账；动态扩容/缩容的子 Agent 集合要有对应语义。③ **全局「一失败就全停」不是免费开关**：开了 `fail_fast` 就等于把所有非默认触发规则的收尾/清理节点一并禁用，只有 teardown 类豁免 ⇒ 启用前先清点「哪些收尾动作依赖 `all_done` / `none_failed`」，否则失败时清理动作不会跑。④ 规则集随版本演化（2.2.4 十项 → 3.4.0 十三项，新增 `all_done_setup_success` / `all_done_min_one_success` / `one_done`），引用具体规则名必须绑定版本，不许跨版本套用。
- **提升层**：编排 / 验证 / 可靠性。触发词：混合态竞争、谁先完成决定终态、removed 独立终态、fail_fast 禁用收尾规则、teardown 豁免、规则集按版本绑定。

### r745B-3（catchup/backfill 是「按数据区间补跑」，不是「重试失败」；且默认关闭、首例豁免）
- **原文**：Airflow 3.4.0 官方 `core-concepts/dag-run.html` 逐字「By default, missed scheduled run times between `start_date` and "now" are **not backfilled** when a Dag is activated (Airflow config `scheduler.catchup_by_default=False`). The timetable instead selects the most recently applicable scheduled run time」「If you set `catchup=True` in the Dag, the scheduler will kick off a Dag Run for **any scheduled run time that has not been run since the last run (or has been cleared)**」「**If your Dag is not written to handle its catchup (i.e., not limited to the interval, but instead to Now for instance.), then you will want to turn catchup off**」「**Catchup is also triggered when you turn off a Dag for a specified period and then re-enable it.**」；同页数据区间「Those Dag Runs will all have been started on the **same actual day**, but each Dag Run will have **one data interval covering a single day** in that 3 month period, and **that data interval is all the tasks, operators and sensors inside the Dag look at when they run**」「Aside from the Dag run's start and end date, there is another date called *logical date* ... which describes the intended time a Dag run is scheduled or triggered」；`dags.html` 逐字「Airflow's Dag Runs are often run for a date that is not the same as the current date - for example, running one copy of a Dag for every day in the last month to backfill some data」「This special Operator [LatestOnlyOperator] skips all tasks downstream of itself if you are not on the "latest" Dag run」「You can also say a task can only run if the previous run of the task in the previous Dag Run succeeded. ... **if you are running the Dag at the very start of its life—specifically, its first ever automated run—then the Task will still run, as there is no previous run to depend on**」。
- **判据**：① **「补跑」与「重试」是两种动作**：补跑按区间生成**多个独立 run**，重试是同一 run 的重执行；把 catchup 当重试，会让同一个副作用按历史区间重复 N 次（与 §r733A「每次委派是一次完整 agent run、token 复利」同向）。② 补跑前必须确认任务写的是**按区间取数**而非「取 Now」；官方明写否则应关掉 catchup，否则 N 个历史 run 全在处理今天的数据，且看不出错。③ **暂停再启用会触发补跑**，这是设计行为不是新失败；`LatestOnly` 用来防止回填期把外部副作用（通知/发消息/写生产）打出去 ⇒ 回填验收要单独问「这段时间有没有对外动作」。④ **跨批次依赖必须留首例豁免**：`depends_on_past` 在首次自动化运行时放行，因为「没有前一次」不该阻塞；不给豁免的新编排永远起不来。⑤ 与 `engineering/wb-release-maintain` §r533A（跨版本升级迁移 catchup：类型化错误 + 最多 10 次迭代 + 健康门控）分工：那条管**升级期依赖补齐的兜底循环**，本条管**按时间区间批量补跑的语义与副作用半径**；两处都用「catchup」一词，不重述彼此结论。
- **提升层**：编排 / 工作流 / 可靠性。触发词：catchup_by_default=False、data interval 与 logical date、补跑不等于重试、按区间取数、暂停再启用触发补跑、LatestOnly 隔离副作用、depends_on_past 首例豁免。

### r745B 来源与判非（2026-11-14 实拉，逐字核验）
- `https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/dags.html`（Airflow 3.4.0 官方文档）— **curl 一手 HTML 200（51,734 chars）逐字提取 Trigger Rules 全段 / 13 项清单 / removed 说明 / depends_on_past / LatestOnly / branching 示例**；WebFetch 200 全文（AI 摘要 60s 超时返回前 15,000 字，如实登记）。**第一独立域（官方规范一手）**。
- `https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/dag-run.html`（Airflow 3.4.0 官方文档）— **curl 一手 HTML 200 逐字提取 Catchup / Backfill / data interval / logical date 全段**。**第二独立域（同官方不同规范页，作交叉）**。
- `https://www.astronomer.io/docs/learn/airflow-trigger-rules`（Astronomer 官方《Apache Airflow® trigger rules》）— **WebFetch 200 全文逐字**：13 项规则明细、`all_success` 混合态竞争判定、`fail_fast` 与触发规则互斥且 teardown 豁免、branching 场景 `none_failed_min_one_success`。**第三独立域（厂商官方指南，立场登记，与 Apache 官方逐字交叉后才采纳）**。
- `https://apache.googlesource.com/airflow/+/e9e3c937f31f07b9235ffc74ac70482c864800e9/docs/apache-airflow/core-concepts/dags.rst` + Airflow 2.2.4 / 2.6.1 / 3.0.6 官方归档页 — WebSearch 快照逐字（googlesource `?format=TEXT` base64 通道 curl 返回空，如实登记、未冒充一手直取），用于核验规则清单跨版本演化（2.2.4 十项 → 3.4.0 十三项）。**第四独立域（官方源码仓库与多版本归档）**。
- **判非**：`trigger_rule` / `upstream_failed` / `all_done` / `none_failed` / `depends_on_past` / `fail_fast` / `data_interval` / `logical date` / `catchup_by_default` / `all_done_setup_success` / `cascaded skip` 全库 **0 命中**；`backfill` 2 命中属 `agent/agent-guild`（收益回传 / 记忆回填）、`catchup` 命中属 `wb-release-maintain` r533A（升级迁移兜底，本轮明确分工不重述）、`choreography` 1 命中属 `ei-reliability` 编排模式表、`DAG` 命中属 SCM 因果图与通用语境。豆包自留地 **WB 0 落地**。
- **未采纳**：Airflow 具体部署/Executor/集群调优、setup-teardown 完整语义、asset 调度与 timetable 全部实现类目属产品细节，只取可迁移的编排判据；版本号 3.4.0 与 13 项清单仅作「规则集随版本变化」的例证，不写成通用工程事实。

## r752C · 存活判定：僵尸与 undead 是方向相反的两类失配（2026-11-15 实拉，3 独点）

> 与 r745B（trigger rules / catchup 调度语义）、r748C（pool 槽位预算）分工：那两条管「怎么排、占多少预算」，本条管「登记状态与执行体实况不一致时怎么判、怎么回收」。

### r752C-1 僵尸与 undead 方向相反，处置也相反
- **原文**（Airflow 2.11.2 官方）：「***Zombie tasks*** are `TaskInstances` stuck in a `running` state **despite their associated jobs being inactive** (e.g. their process did not send a recent heartbeat as it got killed, or the machine died)…」「***Undead tasks*** are tasks that are ***not* supposed to be running but are**, often caused when you manually edit Task Instances via the UI. Airflow will find them periodically and **terminate them**」；1.10.13 版更直白「the existence of a process and a matching heartbeat, but **Airflow isn't aware of this task as running in the database**」「Tasks are instructed to **verify their state as part of the heartbeat routine, and terminate themselves** upon figuring out that they are in this 'undead' state」。
- **判据**：子 agent / 编排排障先分方向——①「**登记为在跑、执行体已没了**」＝僵尸（编排器清理并发回调）；②「**执行体在发心跳、登记里却没有它**」＝undead（让进程自检自杀，不是重启编排器）。把两类一律当「卡住重试」会同时漏掉槽位泄漏与野进程。

### r752C-2 僵尸检测是四条 AND，且清理必须显式释放并发预算
- **原文**（官方 `_find_zombies` 源码 + 说明）：四条同时成立——「Only task instances in the **RUNNING** state」、「the associated job is **not in the RUNNING state or if the latest heartbeat** of the job is earlier than… **limit_dttm**」、「The job associated with the task must be of type **LocalTaskJob**」、「Only tasks **queued by the same job** that is currently being processed」。`_purge_zombies` 同时「A **TaskCallbackRequest** is also created… and the executor is informed to **no longer count the zombie as running when it calculates parallelism**」，源码逐字 `executor.change_state(ti.key, TaskInstanceState.FAILED, remove_running=True)`、`Stats.incr("zombies_killed")`。
- **判据**：存活判定必须四要素齐全（状态 / 心跳阈值 / 执行体类型 / 派发者 ID），少一条就会把别人派的任务误清或把自家僵尸漏掉；**回收动作要连带释放资源槽**（与 r748C pool「槽位是被占住的预算」呼应），否则僵尸长期占并发额度、症状像「调度器变慢」。检测门不能只写「超时 N 秒」。

### r752C-3 「卡住」有两条独立门；状态漂移不指根因；术语/参数须绑版本
- **原文**（Airflow 3.4.0 troubleshooting 官方）：「**The message itself does not identify the root cause**」；「A task remains `queued`… If it stays queued longer than `scheduler.task_queued_timeout` (**default 600 seconds**)… There will often be **no task logs in the UI, because a worker never ran the task**」；「A task may remain `running`… If the task instance stops sending heartbeats, the scheduler detects a **task instance heartbeat timeout (formerly called a zombie task)**」；排查顺序「Check task logs → Check scheduler logs → Check worker or executor logs → Check infrastructure logs (container, pod, or host) for **OOM, eviction, or restarts** → Check whether a user or an external process changed the task state in the UI or through the REST API」。3.0.6 官方「Such tasks were **formerly known as zombie tasks**」；复现变量 2.11.2 `LOCAL_TASK_JOB_HEARTBEAT_SEC=600` / `SCHEDULER_ZOMBIE_TASK_THRESHOLD=2` / `ZOMBIE_DETECTION_INTERVAL=5` → 3.0.6 `TASK_INSTANCE_HEARTBEAT_SEC=600` / `TASK_INSTANCE_HEARTBEAT_TIMEOUT=2` / `TASK_INSTANCE_HEARTBEAT_TIMEOUT_DETECTION_INTERVAL=5`。ASF #35825 把定义由「supposed to be running but suddenly died」收紧为「stuck in a running state despite their associated jobs being inactive」并补 undead 定义（tasks.rst +77 行 / 78 insertions, 2 deletions）。
- **判据**：① 排障按「**有没有任务日志**」先分叉（无日志＝queued/从未派发，日志戛然而止＝running 心跳断），两条门独立；② 「状态被外部改过」是待查项不是根因，禁止把状态不匹配消息直接当结论；③ 规则与配置引用**必须绑版本**，不把某版默认值写成通用事实（与 r748C 版本演化纪律同源）。

### 本轮来源（2026-11-15 r752C 实拉）
- `https://airflow.apache.org/docs/apache-airflow/3.4.0/troubleshooting.html` — **WebFetch 200 全文逐字**：Task state changed externally / 5 步排查梯 / queued 600s / running heartbeat timeout / SIGTERM -15 / SIGKILL -9 / `workers.socket_cleanup_timeout`。**第一独立域（Apache 官方 3.4.0）**。
- `https://airflow.apache.org/docs/apache-airflow/2.11.2/core-concepts/tasks.html` — **WebFetch 200 全文逐字**：Zombie/Undead 两定义、`_find_zombies` SQL 四条件、`_purge_zombies` 回调与 `remove_running=True`、`zombies_killed`、复现三变量。**第二独立域（Apache 官方 2.11.2，含源码原文）**。
- `https://airflow.apache.org/docs/apache-airflow/3.0.6/core-concepts/tasks.html` — **WebFetch 200 全文逐字**：「formerly known as zombie tasks」、新三变量、`execution_timeout` vs sensor `timeout`「Retrying does not reset the timeout」、SLA 3.0 移除。**第三独立域（Apache 官方 3.0.6，术语演化）**。
- `https://lists.apache.org/thread.html/kxf4x3wxf7klm8ql58ybgbl299ycwn2p`（ASF 官方邮件归档，commit `177da9016bbedcfa49c08256fdaf2fb537b97d6c`，Pankaj Koti，2023-11-25，PR #35825）— **WebFetch 200 diff 全文逐字**：新旧僵尸定义对照、undead 新增段、四条检测判据、77 行 tasks.rst 变更。**第四独立域（ASF 官方提交 diff）**。
- `https://airflow.apache.org/docs/apache-airflow/1.10.13/core-concepts/index.html` — WebSearch 快照逐字：undead「verify their state as part of the heartbeat routine, and terminate themselves」、zombie「absence of an heartbeat… and a running status in the database」。**第五独立域（旧版官方，作机制交叉）**。
- **判非**：`zombie task` / `undead` / `心跳超时` / `task_queued_timeout` / `OOMKilled` / `liveness probe` 全库 SKILL.md **0 命中**；`僵尸运行` 命中属 `engineering/wb-debug-loop` r558（事件流完成计数导致永久 Running，异命题，按「合」登记不重述）；`僵尸会话` 属 `system/browser-automation`（会话不关占额度，异命题）；`心跳超时退出码 6` 命中属 2026-10-14 日志（长循环让出，异命题）。豆包自留地 **WB 0 落地**。按 rules/07「优＝加厚现有」，0 新建 / 0 合并 / 0 删除。

## r756C · 数据感知调度：触发面就是权限面，且事件 run 的上下文契约不同（2026-11-15 实拉，3 独点）

> 与 r752C（僵尸/undead 存活判定）、r745B（触发规则与 catchup）、r748C（pool/优先级预算，属 personal-ai-employees）分工：那三条管**已排定的 run 怎么汇聚/怎么占资源/怎么判死活**，本条管**一次 run 是被什么触发的、谁能触发它、触发后上下文里有什么**。按 rules/07「优＝加厚现有」不新建。

### r756C-1 · 能写产出事件 = 能驱动下游全部执行：触发面就是权限面
- Airflow 3.3.2 官方《Asset Definitions》**Security Warnings** 逐字：「**granting the `can_create` permission on Assets is effectively equivalent to granting "trigger" permissions on all downstream Dags that depend on those assets**」；「Because Airflow uses an **"implicit trust" model for data-aware scheduling**, any user who can create an Asset Event (via the API or a task) **can trigger any Dag scheduled on that asset, even if the user does not have permission to view or edit the downstream Dags**」；「Exercise caution when granting `can_create` on Assets in **multi-tenant environments**, as it allows users to influence workflows outside their direct scope」。另一条：「Asset URIs and values in the `extra` field are **stored in cleartext** in Airflow's metadata database. These fields are **not encrypted**. **DO NOT** store sensitive information, especially credentials, in either the asset URI or the `extra` dictionary」。
- 判据：委派/编排的授权清单必须把「**谁能产生该事件**」列入下游触发权限面，而不是只审「谁能改下游定义」；上游产出方与下游执行方可以互相不可见，靠一个 URI 字符串耦合 ⇒ 权限评审按**事件可达集**画，不按 DAG 可见性画。跨团队须显式收窄（官方 3.3.0 起 `producer_teams` 过滤，默认只接收同团队或 global 事件）。事件 URI/`extra` 明文落库 ⇒ 凭据、token、私密路径一律不写进 asset 标识或元数据。
- 与 r753C（SI 模块 `pull_request_target`：危险是执行检出物不是 checkout）**不同轴**：那条是 CI 检出物带写 token；本条是**数据事件跨身份越权触发**且下游不可见，属编排授权模型。与 Cap63/agent-guild「信任不跨层传递」呼应，但落地到 OI 的调度实体。

### r756C-2 · Asset 是逻辑 URI 字符串，不是数据校验；精确对齐、大小写敏感、extra 不进身份
- 官方逐字：「**An Airflow asset is a logical grouping of data. Upstream producer tasks can update assets, and asset updates contribute to scheduling downstream consumer Dags**」；「**Airflow makes no assumptions about the content or location of the data represented by the URI, and treats the URI like a string**」；「Airflow treats any regular expressions, like `input_\d+.csv`, or file glob patterns, such as `input_2022*.csv`, as an attempt to create multiple assets from one declaration, and **they will not work**」；「**The URI is also case sensitive**, so `s3://example/asset` and `s3://Example/asset` are considered different. Note that **the host part of the URI is also case sensitive, which differs from RFC 3986**」。
- `extra` 逐字：「**The `extra` field does NOT affect the identity of an asset**」；同一 URI 写两份不同 extra 时「only one of the `extra` dictionaries will ultimately be stored, but **it does guaranteed which one will be stored**」（官方原文如此）；经 AssetAlias 动态生成时「the final stored `extra` value is **not guaranteed and it might vary based on Dag processor settings**」。事件级 extra（`yield Metadata(...)` / `outlet_events`）只准 JSON-serializable，且 `pre_execute`/`post_execute` 钩子「**are not rerun when a task is retried**」⇒ 重试后元数据可能与实际数据不符。
- 判据：**事件到达 ≠ 数据正确/完整**；调度器只记「某任务声明更新了某个字符串」，不验内容、不验位置、不验行数。⇒ 委派交接里生产/消费必须**精确 URI 对齐**（大小写差一字符即静默断链，且 host 大小写敏感与常识相反）、禁止用正则/glob 声明一类产物、`extra` 不得作为身份或可靠判据（同一 URI 多份 extra 哪个被存不确定）、需要可靠元数据走事件级 `Metadata` 并显式处理重试不重跑钩子。与 r733A「交接边界须校验输出质量、按 schema 而非 transcript」同向，本条给出**数据事件这一具体交接介质的失效清单**。

### r756C-3 · 事件触发的 run 没有 data interval；同一段代码按触发类型分叉
- Airflow 3.0.0 官方 Release Notes「**Context Behavior for Asset and Manually Triggered DAGs**」逐字：「For DAG runs triggered by an Asset event or through the REST API without specifying a `logical_date`, Airflow now sets **`logical_date=None` by default**. **These DAG runs do not have a data interval**, and attempting to access `data_interval_start`, `data_interval_end`, or `logical_date` from the task context **will raise a `KeyError`**」；「DAG authors should use `dag_run.logical_date` and **perform appropriate checks or fallbacks if supporting multiple trigger types**」。同页「Future Logical Dates No Longer Supported」：不支持未来逻辑日期，「Use `logical_date=None` to trigger runs with the current timestamp」。
- 同批版本事实（逐字）：「**Airflow 3.0 removes the legacy `schedule_interval` and `timetable` parameters. DAGs must now use the unified `schedule` field** for all time- and event-based scheduling logic」；「`catchup_by_default = False`」「The default DAG schedule has been changed to `None` from `@once`」；Dataset→Asset 全量改名表（`Dataset`→`Asset`、`DatasetEvent`→`AssetEvent`、`DatasetAlias`→`AssetAlias`、`airflow.datasets.*`→`airflow.sdk.*`、`DatasetTriggeredTimetable`→`AssetTriggeredTimetable`、`DatasetOrTimeSchedule`→`AssetOrTimeSchedule`、`on_dataset_created`→`on_asset_created`、`core.dataset_manager_class`→`core.asset_manager_class` 等）；「Unified Scheduling Field」与 AIP-74/75、AIP-83。
- 判据：**同一段任务代码若同时被定时与事件触发，取数逻辑不能一律按 `Now` 或 `data_interval`**——事件 run 读这些键直接 KeyError。验收要求按触发类型分支并写明回退（`dag_run.logical_date` 可空）；编排规则、参数名、类/模块路径**必须绑版本引用**（2.4 Datasets → 3.0 Assets → 3.3 producer_teams），不能把某版术语写成通用事实（与 r752C「术语与参数绑版本」同源，本条落在调度模型与上下文契约）。
- 交叉补强（Datasops 2026-06-16 全文逐字）：2.4 Datasets「triggers were **binary (updated or not)**, there was **no way to express conditional logic**, and the namespace was **flat strings**」；3.0 `AssetAlias`「**Swap producers without changing downstream DAG schedules**」「producers emit to a logical name and consumers depend on the name — the physical path is an implementation detail」；`AssetAll`/`AssetAny` 条件调度、`AssetWatcher` 支持「no outlet from an Airflow task required」的外部更新；`airflow.sdk` 是「**the stable public API surface for Airflow 3.0**」。⇒ 生产/消费解耦靠 alias 而不是共用物理路径；多源汇聚须用条件组合而非「任一产出都触发一遍」。

### 本轮来源（2026-11-15 r756C 实拉）
- `https://airflow.apache.org/docs/apache-airflow/3.3.2/authoring-and-scheduling/assets.html`（**Apache Airflow 3.3.2 官方**；WebFetch 200，AI 摘要 60s 超时 → 前 15,000/59,325 字原文逐字；另用 python urllib **curl 等效 200 / 259,226B 全文 56,493 字逐串核验** `equivalent to granting` / `implicit trust` / `does NOT affect the identity` / `not guaranteed which` / `case sensitive` / `cleartext` / `logical grouping of data` / `will not work` / `producer_teams` 全部命中）— Asset 定义、URI 字符串语义、正则/glob 无效、URI 与 host 大小写敏感、`extra` 不进身份且不保证存哪份、两条 Security Warnings、`@asset` 自动三件套、`Metadata`/`inlet_events`/`outlet_events` 与重试钩子、`asset.multi`、AssetAlias 动态创建警告、3.3.0 producer_teams 跨团队过滤。**第一独立域（Apache 官方规范一手，全文逐字 + 逐串机检）**。
- `https://airflow.apache.org/docs/apache-airflow/3.0.0/release_notes.html`（**Apache Airflow 3.0.0 官方 Release Notes**，2025-04-22；WebFetch 200，AI 摘要 60s 超时 → 前 15,000/98,639 字原文逐字；另 python urllib **200 / 1,345,267B 全文 512,810 字逐串核验** `Context Behavior for Asset` / `logical_date=None` / `will raise a KeyError` / `AssetTriggeredTimetable` / `DatasetOrTimeSchedule` / `catchup_by_default` / `Unified Scheduling Field` 全部命中）— AIP-74/75 全量改名表、unified `schedule`、catchup 默认、未来逻辑日期移除、事件 run 无 data interval 且 KeyError、`dag_run.logical_date` 回退建议、AIP-83。**第二独立域（Apache 官方版本公告一手，与 3.3.2 不同文档不同版本）**。
- `https://www.datasops.com/blog/apache-airflow-3-upgrade`（Datasops，2026-06-16，WebFetch 200，AI 摘要 60s 超时 → 前 15,000/30,539 字原文逐字）— 2.4 Datasets 三局限、AssetAlias 解耦原文、AssetAll/AssetAny、AssetWatcher、`airflow.sdk` 稳定 API、DAG 版本化与 backfill 绑版本、`execution_date`→`logical_date`。**第三独立域（厂商迁移指南一手，商业立场已登记）**。
- `https://skillbyexample.com/airflow/assets-and-data-driven-scheduling`（WebSearch 快照逐字：「A cron schedule runs whether or not yesterday's data actually arrived. **An Asset-triggered DAG runs when a specific upstream task actually finishes — the schedule is data, not time**」「**Airflow never touches the URI itself; it only tracks whether a task declared that it updated the thing the URI names**」「`schedule=[orders_extracted]` replaces a cron expression entirely」）+ `https://airflow.apache.tw/docs/apache-airflow/3.3.2/authoring-and-scheduling/assets.html`（官方中文镜像站快照，与第一域同源，仅作口径交叉）。**第四独立域（教学站，不作唯一结论来源）**。
- **判非**：`AssetAlias` / `AssetAll` / `AssetAny` / `data-aware` / `asset-driven scheduling` / `outlets=` / `inlet_events` / `logical_date=None` / `producer DAG` / `consumer DAG` 全库 SKILL.md **0 命中**；`event-driven` 2 命中均在豆包自留地（`engineering/wb-execute-discipline` 触发频率 cron vs 事件选型、`engineering/wb-debug-loop` 队列仅对 event-driven 生效），为**异命题**且按纪律 WB 不往这两个文件落地；`schedule` / `catchup` 命中在 r745B（trigger rules 与 backfill，属触发规则面而非数据事件授权面），按「合」登记不重述。与 r733A（自包含任务书/会话键）、r738A（确定性重放，属 personal-ai-employees）、r741B（MCP 三原语控制主体）分工明确。按 rules/07「优＝加厚现有」，0 新建 / 0 合并 / 0 删除；豆包自留地 **WB 0 落地**。

## r761A · 动态任务映射：编排时"任务数由运行时数据决定"的三条硬约束（2026-11-18 实拉，≥2 独立版本官方文档逐字，3 独点）

### r761A-1 映射维度是「展开参数」而非复制任务：expand 多参数是笛卡尔积，zip/concat 才是配对与拼接

- 官方逐个把 `expand(x=..., y=...)` 称为 **cross product**：`add.expand(x=[2,4,8], y=[5,10])` 得到 6 次调用（x=2/y=5、x=4/y=5、x=4/y=10、x=8/y=5、x=8/y=10 等组合），且原文明确「the order of expansion is not guaranteed」——顺序不可依赖。
- 想要「一一配对」必须显式 `.zip()`：默认按**最短**截断、多余丢弃；传 `default=` 才切换成 `zip_longest` 语义按最长补值。想要「两批上游汇总成一个任务」用 `.concat()`（等价 itertools.chain，可按序链式 `foo.concat(bar).concat(rex)`）。
- 固定不变的参数走 `partial()`（如 connection id / 表名 / bucket），只有真正随数据变的走 `expand()`——两者用不同函数区分，正是为了防止把常量误当映射维度引发乘积爆炸。
- 判据：编排器接「对每个元素做 X」时，先问这些元素是**同一序列配对**、**多序列拼接**还是**所有组合**；默认 `expand` 多参数是组合，不是配对。配错维度不是结果错就是任务数指数膨胀。

### r761A-2 映射的三道前置门：可映射类型、模板不渲染、两道独立上限

- **类型门**：只能对 dict、list 或任务存进 XCom 的这两类结果映射；上游返回不可映射类型（如纯字符串）会在运行时抛 `UnmappableXComTypePushed`。即任务数依赖的上游输出必须自证是「可枚举集合」。
- **模板门**：被映射的字段**不再做模板渲染**——`make_list()` 返回 `["{{ ds }}"]`，`printer.expand(val=...)` 打印的是字面 `{{ ds }}` 而非日期。要插值必须自己调 `task.render_template` 或从 context 取。这是「映射先于/替代模板」的时序事实，写成编排器规则时不能假设二者叠加。
- **两道上限互不替代**：`[core] max_map_length`（默认 **1024**）限制 expand **能创建多少实例**，超长上游直接让**源任务**失败；`max_active_tis_per_dag`（如 16）限制**同时跑多少副本**，且作用域是「该任务在所有活跃 DagRun 上的全部副本」，不是单个 run。前者管总量、后者管并发，混用会把「撑爆调度器」误当成「占满执行槽」。
- **零长度即跳过**：输入为空不创建任何实例、映射任务标记 `SKIPPED`；下游要用 `NONE_FAILED` 之类允许 skipped 上游的触发规则才能把空跑当成功 no-op（与 r745B「默认 all_success 把 skip 当失败级联」同源，此处是具体落点）。

### r761A-3 映射实例有独立身份与坐标：map_index 与 loop.index 不同源，rerun 只替换当前执行

- 映射任务的每个副本是独立 TaskInstance，有各自的 state / tries / logs；`expand_mapped_task` 按 map index 升序列出新建实例并返回最大 index。迭代与映射位置是**两套坐标**：loop 迭代从 1 起、map index 从 0 起，故「iteration 1 的 map 1」与「iteration 2 的 map 1」是不同实例。
- 消费映射输出的下游拿到的是按「先迭代后 map index」排序的序列；`ti.xcom_pull` 与模板里同写法只含**当前执行**，被 rerun 替换掉的旧迭代不出现——因此跨运行的对账不能靠 pull 历史序列。
- 约束：映射整个 loop、嵌套 loop、把 loop 放进 mapped task group 都不支持；下游任务不能从 loop 任务里拉单个值、也不能用其输出再 expand。
- 判据：编排「动态扇出 + 迭代」时必须给每个工作项存 (iteration, map_index) 二元组做身份，不能用单个序号；重试留在同一迭代不消耗新迭代，故重试幂等键要含这两个坐标。

**本轮来源（2026-11-18 r761A 实拉，≥2 独立域官方文档逐字）**：
- `https://airflow.apache.org/docs/apache-airflow/stable/authoring-and-scheduling/dynamic-task-mapping.html`（Apache Airflow stable/3.4 官方；WebFetch 200 逐字：expand/partial 分离、笛卡尔积 6 次调用、zip 最短/default、concat 链式、dict/list/XCom、UnmappableXComTypePushed、模板不渲染、`max_map_length=1024`、`max_active_tis_per_dag` 作用于所有 DagRun、零长度 SKIPPED + NONE_FAILED）——第一独立域（现行版一手）
- `https://airflow.apache.org/docs/apache-airflow/2.4.0/concepts/dynamic-task-mapping.html` 与 `https://airflow.apache.org/docs/apache-airflow/2.10.1/authoring-and-scheduling/dynamic-task-mapping.html`（旧版本官方，关键参数与语义跨 2.4→3.4 一致，用于确认非单版本特性）——第二独立域（历史版本官方交叉）
- `https://airflow.apache.org/docs/apache-airflow/stable/authoring-and-scheduling/loops.html` + `https://airflow.apache.org/docs/apache-airflow/2.3.2/_api/airflow/models/mappedoperator/index.html`（官方 loop 与 MappedOperator API；逐字：两套坐标、rerun 替换旧迭代、不支持的形态、expand_mapped_task 按 index 升序）——API 一手
- **判非**：`dynamic task mapping` / `map_index` / `max_map_length` / `UnmappableXComTypePushed` / `zip_longest` 在全库 SKILL.md 0 落地（豆包自留地 wb-context-compressor 仅一句 Antler 口号级提及，异命题按「合」不重述）；与 r745B（触发规则）、r748C（并发预算槽）、r756C（事件触发面）同模块但正交——本条管「任务数由数据决定时的维度与上限」。
- **未采纳**：具体 DAG 代码全文、S3ListOperator 业务示例、`parse_time_mapped_ti_count` 内部实现细节（只取可落编排纪律的判据）。

## r1121A · 委派闭环：叶子禁再委派、预分配与运行时分配的取舍、resume≠fork、handoff 过滤的漏口、轮数兜底（来源：CrewAI《Flows》/《Processes》/《Collaboration》+ n8n《Error handling》/《Merging》/《Execution order》+ LangGraph《Multi-agent》+ OpenAI Agents《Handoffs》/《Running agents》+ MCP 规范《Prompts》，2026-12-06 r1121A 十站逐站实拉；逐串命中 `allow_delegation=False # No re-delegation` / `Tasks are not pre-assigned; the manager allocates tasks to agents based on their capabilities` / `restore_from_state_id` / `falls back silently` / `input_items` / `remove_all_tools` / `does not redact tool arguments or results already copied into ordinary messages` / `error_handlers` / `include_in_history=False` / `tool_not_found_behavior="return_error_to_model"` / `if two branches are at the same height, the leftmost branch executes first`）

派活的难点不在"分给谁"，而在**派出去之后怎么收得住**。六条按一次委派的生命周期排。

1. **★委派能力要有叶子：允许 A 派给 B，就必须让 B 不能再派**：CrewAI 里 `allow_delegation=True` 会自动给 agent 挂两个工具（delegate work / ask question），一旦全员开启就会 `delegate back and forth indefinitely`；官方给出的解法是 `specialist ... allow_delegation=False # No re-delegation`，即层级化 + 专家禁再委派。→ 派单图先画出深度；叶子岗显式关闭委派，环只可能在中间层出现，便于截断。**提升层：工作流/安全**。
2. **★预分配 vs 运行时分配是两种成本结构，按"任务能否提前写死"选**：Sequential 按任务列表顺序执行、上游输出通过 `context` 参数显式声明给谁；Hierarchical 则 `Tasks are not pre-assigned`，由 manager 在运行时按能力分配、复核并判定完成。→ 步骤和顺序能提前写死时用 sequential（可审计、无调度成本）；只有"谁做、做完没有"必须临场判断时才上 hierarchical（多一次规划和复核的模型开销）。**提升层：工作流**。
3. **★resume 与 fork 是两件事，且找不到 id 会静默新起**：`kickoff(inputs={"id": <uuid>})` 是续跑，沿用同一个 `flow_uuid` 续写历史；`restore_from_state_id=<uuid>` 是分叉，载入快照但分配新的 `state.id`，源流程历史不变；两者与 `from_checkpoint` 同用直接 `ValueError`。坑在 `does not match any persisted state, the kickoff falls back silently`——传错 id 会安静地从头跑。→ 恢复前先查快照存在；续跑与试分支分两个入口，别用同一个 id 混用。**提升层：工具/工作流**。
4. **★handoff 过滤器有五个字段，只改 `input_items` 会漏**：`HandoffInputData` = `input_history`（进入 run 前的历史）+ `pre_handoff_items` + `new_items`（本轮含交接调用）+ `input_items`（只替换模型输入，`new_items` 仍进会话历史）+ `run_context`。两个漏口：`remove_all_tools` 只删结构化 tool items，`does not redact tool arguments or results already copied into ordinary messages`（也不清嵌套摘要）；server 管理的会话（`conversation_id` / `previous_response_id`）**不支持** input filter，要隔离必须另起一次 run 且不复用原 id。→ 交接含敏感工具输出时写自定义 filter，按三段全清，不能只清 `input_items`。**提升层：安全**。
5. **★轮数上限要配降级处理器，且降级不重放副作用**：`error_handlers` 支持 `"max_turns"` / `"model_refusal"` / `"invalid_final_output"` 三类；fallback 会被同一个 `output_type` 再校验一次，`It does not retry the model call or replay any tool side effects`，`include_in_history=False` 可让降级说明不进历史；另有 `tool_not_found_behavior="return_error_to_model"` 把"模型点了不存在的工具"变成可恢复错误而不是直接抛 `ModelBehaviorError`。→ 子 agent 的失败返回要区分"可降级"和"必须上报"，降级话术别写进历史污染下一轮。**提升层：工具**。
6. **★并行分支的合并顺序由画布位置决定，不由提交顺序决定**：n8n 1.0+ 的做法是逐支完成（一支跑完再下一支），分支顺序 `topmost to bottommost`，同高时 `the leftmost branch executes first`；旧 workflow 则是"每支第一步、再每支第二步"的轮转。→ 多 agent 并行分支写汇总时，别假设谁先回；要固定顺序就在合并节点显式排序，或按 item 键归并。**提升层：工作流**。

## r1123A · 子 agent 的准入开关与数据契约：默认不可当工具，返回必须可序列化（来源：Dify《Agent Node》`docs.dify.ai/en/guides/workflow/node/agent` + LangFlow《Agents》`docs.langflow.org/components-agents`、`docs.langflow.org/agents` + Activepieces《Welcome》`activepieces.com/docs` + Pipedream《What are workflows?`pipedream.com/docs/workflows/` + Agent Skills《Specification》`agentskills.io/specification` + SkillsMP《Skills over MCP》`skillsmp.com/skills-over-mcp` + skills.sh 首页，2026-12-06 r1123A 十站逐站实拉；逐串命中 `simple tasks need 3-5 iterations, while complex research might require 10-15` / `Tool Mode` / `auto: false` / `must be JSON serializable` / `different agents and MCP servers` / `Max 1024 characters`）

- **★迭代预算给档位，不给"越多越好"**：Dify 官方配置说明写明 `Maximum Iterations` 是防死循环的安全阀，并给出参考档：`simple tasks need 3-5 iterations, while complex research might require 10-15`。同时 Agent 节点输出**五件套**：Final Answer、Tool Outputs、Reasoning Trace、Iteration Count、Success Status（另有 Agent Logs）。→ 判据：**派单时直接写"预算 N 次"，回执必须带"用了几次/成功与否/每步工具输出"**；只回一段自然语言结果的子 agent 视为未交付。**提升层**：工具（回执字段）/ 工作流（预算）。
- **★工具描述就是路由依据，三件套缺一不可**：Dify 要求每个工具配 `Authorization`（凭证）、`Description`（"what the tool does and when to use it — this guides the Agent's decision-making"）、`Parameters`（含校验）。LangFlow 同理：`The Tool object's description tells the agent what the tool can do so that it can decide whether the tool is appropriate`。→ 判据：**给子 agent 的工具/技能清单，每条必须写"何时用 + 何时不要用"**；只写功能名会让它乱调。**提升层**：工作流（任务书）。
- **★"子 agent 可被当工具"是显式开关，不是默认能力**：LangFlow 里任意组件（`including other Agent components and MCP servers`）都能当工具，但前提是**先在该组件上开 Tool Mode**，再把 `Toolset` 端口连到 Agent 的 `Tools` 端口；没开就不可调用。Activepieces 的说法同构：`An agent can call a flow, a flow can run an agent`，是组合关系而非自动继承。→ 判据：**委派拓扑要画"谁被允许调用谁"的边，边默认关闭，逐条开**；不要假设子 agent 天然能再调下一层（与 r1121A 叶子禁再委派互补：那条讲层级，这条讲开关）。**提升层**：工具（权限面）。
- **★可变参数与固定参数要物理分开**：Dify 工具参数分两类：`auto: false` 的参数由 Agent 自动生成；manual input 参数要求显式赋值，并"become part of the tool's permanent configuration"。→ 判据：**任务书里把参数分两栏——允许子 agent 自填的（查询词、路径）与锁死的（环境、账号、输出目录、上限）**；锁死项写成常量而不是提示词里的叮嘱。**提升层**：工作流（契约）。
- **★返回契约：只能顺序传递，且必须 JSON 可序列化、字段名稳定**：Pipedream 明确 `Steps are run linearly, in the order they appear`、`Any data exported from a step must be JSON serializable`、跨步引用用 `steps.<name>.<field>`，且 `After changing a step name, you'll need to update any references to the old step`。→ 判据：**子 agent 回执定义为 JSON schema（字段名即接口），禁止用自然语言夹带结构化数据**；主 agent 汇总前先校验 schema，字段改名视为破坏性变更。**提升层**：工具（接口）/ 工作流（聚合）。
- **★技能包有体积硬限，别把整本手册塞给子 agent**：Agent Skills 规范给死数：`name` ≤64 字符、`description` ≤1024 字符、`compatibility` ≤500；正文建议 <5000 tokens、`SKILL.md` <500 行；渐进披露分三层——元数据约 100 tokens 常驻、正文激活时加载、`references/` 按需加载，且引用只允许一层深。SkillsMP 补充 `Skills over MCP` 模式：同一个 MCP server 可同时给工具和 `SKILL.md` 工作流，"shows the agent which tools to use, when to use them, and in what order"。→ 判据：**给子 agent 的技能包只放"判断规则 + 入口"，细节下沉 references/**；超过 500 行先拆再派。**提升层**：可复用 Skill（打包规范）。
- **提升层**：工具（回执/权限/接口）、工作流（预算/契约/任务书）、可复用 Skill（打包）。触发词：迭代预算、Maximum Iterations、工具三件套、Tool Mode、Toolset、auto false、JSON 可序列化、step exports、SKILL.md 500 行、description 1024、Skills over MCP。

## r953C · 派活拓扑五条：新建会话≠派子代理 · 上次运行结局≠任务完成 · 六个布尔分开问 · 清单纯活视图 · 归档要保守组合（来源：OpenClaw 官方《Session tools》`docs.openclaw.ai/concepts/session-tool.md` 64,143 B / `f3e8f5165f9c`、《Session controller》28,118 B / `6337dab38567`，2026-11-19 实拉）（全文见 references/knowledge-base.md）

## r957B · 委派与上下文归属六条：具名代理不冒充 · 先硬化再分层授权 · 工具限制必须在 Gateway 层 · 凭证与 agentDir 不共享、有界召回不等于脱敏 · 子代理 prepare/cleanup 要带回滚句柄 · 压缩只能有一个 owner（来源：OpenClaw 官方《Delegate architecture》`docs.openclaw.ai/concepts/delegate-architecture.md` 13,130 B / `0078a862b585`、《Context engine》`/concepts/context-engine.md` 32,176 B / `b870f945ae17`，2026-11-19 实拉）（全文见 references/knowledge-base.md）

## r959C · 跨会话与派发六条：create ≠ spawn ≠ suggest · 选人只换权威不换请求事实 · 新建必须不比创建它的轮次更宽松 · list 是活视图不是快照 · 归档要用 expectedSessionId · 历史分页有"terminal≠完整"（来源：OpenClaw 官方《Session tools》`docs.openclaw.ai/concepts/session-tool.md` 64,445 B / `78ce24c3e872`，2026-11-19 实拉）（全文见 references/knowledge-base.md）

## r962A · 派发会话六条：prompt 由选项生成 · 常驻=自建 automation · 每轮全新 session · 一次性不留调度 · 可见不等于拥有 · 前置缺失即 failed（来源：OpenClaw 官方《Knowledge scribes》`docs.openclaw.ai/plugins/knowledge/scribes` 20,729 B / `4a439bdc16df`，2026-11-19 实拉）（全文见 references/knowledge-base.md）

## r964B · 入站路由六条：模型不选频道 · 九级优先级 · 多字段必须全中 · 无 owner 不抓第一个 · 折叠会话但运行键要分开 · 单白名单推 owner 才钉 lastRoute（来源：OpenClaw 官方《Channel routing》`docs.openclaw.ai/channels/channel-routing` 10,961 B / `a254ecbe1021`，2026-11-19 实拉）（全文见 references/knowledge-base.md）

## r965A2 · 双 bot 防环六条：参与者对为键 · 滑动窗口预算 · 冷却期整对压制 · 最近优先的配置优先级 · 论坛全主题共享预算 · 内部轮次另算上限（来源：OpenClaw 官方《Bot loop protection》`docs.openclaw.ai/channels/bot-loop-protection` 7,037 B / `b0a16dbb0540`，2026-11-19 实拉）（全文见 references/knowledge-base.md）

## r966A · 广播组六条：轮次与回合双预算 · 提及只认显式 @ · 摘要按人限长 · 并行前同步占槽 · 关掉预览草稿 · 顺序策略不是流水线（来源：OpenClaw 官方《Broadcast groups》`docs.openclaw.ai/channels/broadcast-groups` 20,662 B / `6b2dd945b12d`，2026-11-19 实拉）（全文见 references/knowledge-base.md）

## r968B · 工具启动边界六条：首个调用不检查 steer · 被跳过的调用必须有配对事件与合成结果 · 并行批次永不跳过 · Send now 只停工具不 abort run · 被跳过≠有用户消息 · 撤回未被证明的超时不可重放（来源：OpenClaw 官方《Steering queue》`docs.openclaw.ai/concepts/queue-steering` 28,343 B / `86135a1fc84c`，2026-11-19 实拉，与 r350B/r353B/r353C 既有 steer 条目互补）（全文见 references/knowledge-base.md）

## r972B2 · Swarm 编排六条：程序即编排 · collector 不通知不可 steer、结果须显式收 · 三档 group 上限与超时上限 · 每组独立泳道且每子一模型流+一 worker 隔离 · per-agent 覆盖的 true/false 语义 · 原生 sessions_spawn 与目标白名单**（来源：OpenClaw 官方《Swarm》`docs.openclaw.ai/tools/swarm` 28,978 B / `375ffcb67073`，2026-11-19 实拉）（全文见 references/knowledge-base.md）

## r973A2 · 线程绑定子代理六条：thread:true 永远新开线程 · 绑定要运行时能证明会话且渠道允许 · 线程内后续消息回到绑定会话 · 允许清单默认仅请求者 · 陈旧 allowAgents 条目要清 · 归档 60 分钟 best-effort、超时不归档（来源：OpenClaw 官方《Thread-bound sub-agent sessions》`docs.openclaw.ai/tools/subagents/thread-bound-sessions` 7,176 B / `680bf16afa62`，2026-11-19 实拉）（全文见 references/knowledge-base.md）

## r975B · 投递确认六条：模式与执行上下文分离 · 2xx 才算送达 · 目的地方拥有结果 · 已验证发送抑制重发 · 目的消失要可见 · 外发 webhook 走 SSRF 守卫（来源：OpenClaw 官方《Automation delivery》`docs.openclaw.ai/automation/cron-jobs/delivery.md` 36,507 B / `bf1068035041`，2026-11-20 实拉）（全文见 references/knowledge-base.md）

## r976B · 入站路由与作用域六条：前缀只作选择提示 · DM 默认并主会话 · 外部 DM 用派生运行键 · groupScope 只改共享上下文 · 主会话路由钉住 · 守卫路径不建路由壳（来源：OpenClaw 官方《Channel routing》`docs.openclaw.ai/channels/channel-routing.md` 10,961 B / `a254ecbe1021`，2026-11-20 实拉）（全文见 references/knowledge-base.md）

## r977C · 子代理投递与停止六条：积压 25 告警不重复 · 挂起 7 天到期不改成败 · 忙时二次唤醒即记失败 · 子权三态才可变更会话 · 停止有四种作用域 · 完成回合只回放已捕获策略（全文见 references/knowledge-base.md）

## r979B · 完成投递六条：显式免投递 · NO_REPLY 不算结果 · 投递事实去重 · waiting/consumed 状态机 · 先落稿再调模型 · 无重试阶梯但区分永久拒绝（来源：docs.openclaw.ai `tools/subagents/announce` 277,078 B / `2c67e4b32bb3`，2026-11-20 r979B 本轮实拉）（全文见 references/knowledge-base.md）

## r983B · 嵌套子代理的三处边界：spawn 时快照发送者策略、改深度上限会追溯生效、重置会取消未完成子代理（全文见 references/knowledge-base.md）

## r987A · 让出后的栅栏移交：停新 steering、冻结子批次、写入前重校验（来源：docs.openclaw.ai `concepts/subagent-yield-handoff` 282,152B / `edafc5cdebf9`，2026-11-20 r987A 本轮实拉；126/295 行已覆盖“让出传完成所有权不传授权”“续跑沿用 spawn 时 requester 策略”，本节点只收交接过程的编排增量；逐串命中 `An accepted yield stops new steering immediately` / `Persist yield intent, freeze the child run IDs, advance the batch generation, and clear the old requester-turn binding` / `The batch is revalidated before the write commits`）（全文见 references/knowledge-base.md）

## r992A · 子代理四契约：只有已发布可被委派 · 路由靠"何时该用我"描述 · 并行上限显式 · 行为不对先修指令（来源：docs.n8n.io `build/build-and-manage-agents.md` 18,841B / 6b36d625fe75，2026-11-20 r992A 本轮 .md 实拉；与 r736C lane 契约分工——那条管协调者三阶段与五瓶颈，本条管委派对象的准入与路由；逐串命中 `pick a published agent from your project` / `When should this agent be used?` / `maximum number of sub-agents that run in parallel` / `refine the instructions first before adding more tools`）（全文见 references/knowledge-base.md）

## r995B · 委派两形态与路由描述、子级发布前置检查（来源：github.com/n8n-io/skills `n8n-agents-official/references/SUB_AGENTS.md` 2,699B `ec581d9bcfcb`，2026-11-20 r995B 全文实读；useWhen 0 命中；子级发布与 wb-release-maintain r567A activeVersionId 假生效增量合并——那条管单体发布字段≠服务面，本条管父级校验不遍历子级；模型路由部分按用户偏好剔除不落）（全文见 references/knowledge-base.md）

## r996A · 无状态契约双侧声明、域 schema 每调用新鲜注入（来源：github.com/n8n-io/skills `n8n-ai-nodes-official/references/CHAT_SURFACE_PATTERNS.md` 20,358B `7773e7305dce`，2026-11-20 r996A 全文实读；双侧声明/新鲜 schema 注入 0 命中；与 subagent r995B"saved/inline 两形态干净起步"增量合并——那条管形态选择与父级供上下文，本条管契约写在哪+schema 时效）（全文见 references/knowledge-base.md）

## r1085A · 递归子规划器 · 无"完成态"的持续运动 · 用脚本+JSON 状态锚住长循环（来源：GitHub `cursor/plugins`·`orchestrate/skills/orchestrate/SKILL.md` 4,220B `a56718f3acf4`，2026-12-05 r1085A 重拉真文；与 r1064A 同源分工——那轮取"planner 只发包/不绑执行者/worker 隔离/只传播不同步"，本条取该文档剩下三条未被覆盖的机制：`Subplanners are recursive planners` / `No "finished" state until the planner decides to stop publishing` / `Long-running agent loops drift; a script with a JSON state file keeps its footing`）（全文见 references/knowledge-base.md）

## r1085B · 顾问模式的四个检查点与咨询预算 · 卡住与 workaround 是同一个信号 · 只读裁决 · 跨会话状态重绑（来源：GitHub `cursor/plugins`·`advisor/skills/advisor/SKILL.md` 10,320B `e34d52a0f994`，2026-12-05 r1085B 实拉；逐串命中 `Consult a stronger (or different) model at key checkpoints` / `before major decisions, when stuck on an error, and before declaring a task done` / `It does not edit files` / `You still do the work and make the final call` / `Never enable it on your own` / `The same error or failing test after two genuine fix attempts` / `about to reach for a workaround: a retry loop, a sleep, a broad try/except, skipping a test, or disabling a check` / `One consult covers the plan; do not re-consult per file` / `more than about four times in one task, the task should probably be split` / `never resume an advisor_agent_id you did not save yourself` / `delete .cursor/advisor/pending and .cursor/advisor/last-response.txt`）（全文见 references/knowledge-base.md）

## r1086A · 群轮预算是"轮次×参与者次数"双闸：首轮计入、并行前占槽、内存态重启即失（来源：docs.openclaw.ai `channels/bot-loop-protection` 255,335B `4a68bc909c9f`，2026-12-05 r1086A 本轮重新实拉；逐串命中 `at most 4 rounds and 32 participant turns` / `maxRounds includes the initial round` / `maxTurns counts agent runs started, with slots reserved before parallel launch` / `scoped to the channel, account, conversation, thread, and root message, and cannot resume after a Gateway restart` / `Internal continuations have distinct identities so ordinary inbound dedupe does not suppress them`）（全文见 references/knowledge-base.md）

## r1087A · 编排树的三条硬规矩：合并也是任务、默认配验证者、量化声明必须能复跑（来源：GitHub `cursor/plugins`·`orchestrate/skills/orchestrate/references/planner.md`（SHA `d8ea8fe616daee83e4f028c91b485567cbefad5f`）+ 同目录 `SKILL.md`（SHA `ff7fc8e3abea9f917b16090a374bf7b86130c4a7`），2026-12-05 r1087A 经 GitHub connector 实拉；逐串命中 `Merges are tasks` / `Default to verifiers` / `Add measurements[] for quantitative claims` / `Keep fan-in small` / `Set it to false when those artifacts should stay local` / `Exit code 100 means a planned checkpoint restart`）（全文见 references/knowledge-base.md）

## r1091C · 评审必须换上下文换代理：执行者不自审，spawn 只带该站工具与会话模型（全文见 references/knowledge-base.md）

## r733A · 级联错误、自包含任务书与预算相乘（来源：2026-11-11 r733A 本轮独立实拉，≥2 独立域一手交叉）（全文见 references/knowledge-base.md）

## r752C · 存活判定：僵尸与 undead 是方向相反的两类失配（2026-11-15 实拉，3 独点）（全文见 references/knowledge-base.md）

## r756C · 数据感知调度：触发面就是权限面，且事件 run 的上下文契约不同（2026-11-15 实拉，3 独点）（全文见 references/knowledge-base.md）

## r761A · 动态任务映射：编排时"任务数由运行时数据决定"的三条硬约束（2026-11-18 实拉，≥2 独立版本官方文档逐字，3 独点）（全文见 references/knowledge-base.md）

## EXT-S1 · 派收台账六态状态机：只有已验收或授权取消才退出未完清单（2026-11-22 外部共学，Solo to Team / Orchivane）（全文见 references/knowledge-base.md）

## r1108C · 并发派发按"就绪前沿"跑：工单声明阻塞边，只发无未完成前置的那批（来源：GitHub `mattpocock/skills` README 2026-12-05 r1108C 实拉，逐字 `Break any plan, spec, or conversation into a set of tracer-bullet tickets, each declaring its blocking edges` / `Works the tickets as a task graph, running implementer subagents across the ready frontier for maximum concurrency` / `Plan a huge chunk of work, more than one agent session can hold, as a shared map of decision tickets ... and resolve them one at a time until the way to the destination is clear`）（全文见 references/knowledge-base.md）

## r1109B · 多代理先算账：token 决定上限，同步派发决定瓶颈（来源：anthropic.com/engineering/multi-agent-research-system 2026-12-05 实拉）（全文见 references/knowledge-base.md）

## r1110C · Agent 与 Session 分离后，"会话级覆盖"不是 patch：省略=继承、清空=显式 null、赋值=整体替换（来源：platform.claude.com/docs/en/managed-agents/sessions 2026-12-05 实拉）（全文见 references/knowledge-base.md）

## r1112D 下沉条目（3 点，KB-only：① write_scopes 只警告不锁 → 写路径交集≥1 不开团队或先重切分区，分区是准入条件不是补救；② 就绪不唤醒成员 → lead 每完成上游任务就 send_message 推下游 owner，wait_agent 带轮次上限、超限自补并标「未覆盖」；③ 准入用数字：说不出「并行度≥2 且每成员≥5 个就绪任务」就不建团队，单发/重复请求开团队净亏 4vs3、8vs5 次）（原文在 references/knowledge-base.md §r1112D）（全文见 references/knowledge-base.md）

## r1113A · A2A 协作契约之一：任务终态不可重启，返工要开新任务（来源：a2a-protocol.org/latest/topics/life-of-a-task/ 2026-12-06 实拉，逐串命中 `Task Immutability` / `cannot restart` / `referenceTaskIds` / `input-required`）（全文见 references/knowledge-base.md）

## r1113A-2 · A2A 协作契约之二：Agent Card 先规范化再签名，异步通知先当不可信输入（来源：a2a-protocol.org/latest/specification/ + /latest/topics/streaming-and-async/ + /latest/topics/agent-discovery/ 2026-12-06 实拉，逐串命中 `RFC 8785` / `the signatures field itself MUST be excluded` / `PushNotificationNotSupportedError` / `SSRF` / `DDoS amplifiers` / `JWKS` / `jti`）（全文见 references/knowledge-base.md）

## r1113B · 交接闸门：参数级授权只能在 on_handoff 里做，且必须抛异常才算拦下（来源：openai.github.io/openai-agents-python/handoffs/ + /tools/ 2026-12-06 实拉，逐串命中 `is_enabled` / `on_handoff` / `input_filter` / `remove_all_tools` / `nest_handoff_history`）（全文见 references/knowledge-base.md）

## r1113B-2 · 拓扑账单：subagents 用 4 次调用换隔离，handoffs/skills 用 3 次调用换状态复用（来源：docs.langchain.com/oss/python/langchain/multi-agent + developers.llamaindex.ai/python/framework/understanding/agent/multi_agent/ + learn.microsoft.com/semantic-kernel/frameworks/agent/agent-orchestration/ + docs.crewai.com/en/concepts/processes 2026-12-06 实拉，逐串命中 `4 model calls` / `3 model calls` / `40-50%` / `9K` / `14K`）（全文见 references/knowledge-base.md）

## r1113B-3 · 停与中止是两件事；并行分支共享 state，必须分 key（来源：microsoft.github.io/autogen/stable/.../selector-group-chat、/swarm、/magentic-one + google.github.io/adk-docs/agents/multi-agents/ + docs.crewai.com 2026-12-06 实拉，逐串命中 `ExternalTermination` / `CancellationToken` / `stall count > 2` / `parallel_tool_calls=False` / `allow_repeated_speaker`）（全文见 references/knowledge-base.md）

## r1113C · 并行的代价是隐式决策冲突：不能共享完整轨迹，就不要拆并行（来源：cognition.ai/blog/dont-build-multi-agents 2026-12-06 实拉，逐串命中 `Share context` / `Actions carry implicit decisions` / `conflicting assumptions`）（全文见 references/knowledge-base.md）

## r1113C-2 · 失败有分类：MAST 三类 14 种，先归类再改；选型先过必要性与验证（来源：arxiv.org/abs/2503.13657 + learn.microsoft.com/azure/architecture/ai-ml/guide/ai-agent-design-patterns 2026-12-06 实拉，逐串命中 `14 unique modes` / `kappa = 0.88` / `task verification` / `infinite handoff loops` / `shared mutable state`）（全文见 references/knowledge-base.md）

## r1113C-3 · 编排图 ≠ 消息图：谁先跑，和你给谁看什么，是两张图（来源：microsoft.github.io/autogen/stable/user-guide/agentchat-user-guide/graph-flow.html + docs.langchain.com/oss/python/langchain/multi-agent/handoffs 2026-12-06 实拉，逐串命中 `Execution Graph vs. Message Graph` / `all messages are sent to all agents` / `MessageFilterAgent` / `tool_call_id` / `Command.PARENT`）（全文见 references/knowledge-base.md）

## r1113C-4 · 长任务三条路：压缩、结构化笔记、子 agent 摘要，各有适用面（来源：anthropic.com/engineering/effective-context-engineering-for-ai-agents 2026-12-06 实拉，逐串命中 `context rot` / `compaction` / `structured note-taking` / `1,000-2,000 tokens`）（全文见 references/knowledge-base.md）

## r1113C-5 · 委派要分层开关：协调者开、专家关，否则会互相踢皮球（来源：docs.crewai.com/en/concepts/collaboration 2026-12-06 实拉，逐串命中 `allow_delegation=True` / `Delegate work to coworker` / `Delegation Loops` / `allow_delegation=False`）（全文见 references/knowledge-base.md）

## r1114C-2 · agent 发现与调用授权：卡片是自述不是契约，授权在每一跳（来源：A2A《Agent Discovery》《Enterprise Implementation》《Specification》，2026-12-06 实拉）

- **★发现只有三条路，安全等级不同**：公开/域内用 `https://{domain}/.well-known/agent-card.json`（RFC 8615）；企业/市场用 curated registry（可按 skill/tag 检索，但 A2A **未规定** registry API）；紧耦合系统用直接配置。→ 判据：**跨组织发现优先 registry + 访问控制，公网 well-known 只暴露必要信息**；registry 要有发布审核与下架机制，否则被投毒的卡片会长期留在目录里。**提升层**：工作流（发现路径）/ 工具（registry）。
- **★Agent Card 是自述，不是能力或信任的证明**：公开卡只应含身份、endpoint、capabilities、securitySchemes、skills；敏感信息（内网 URL、细粒度配额）放**认证后的 extended card**，且可按调用者身份返回不同内容；缓存用 `Cache-Control`/`ETag`，客户端用 `If-None-Match` 条件请求；extended card 只在本次认证会话内替换公开卡，会话结束回退。→ 判据：**"卡片这么写"不等于"运行时一定这样"**；关键能力要在首次调用时用实际响应验证，不能只信声明。**提升层**：模型（声明 vs 事实）/ 工作流（发现缓存）。
- **★授权发生在每次调用，不发生在发现时**：A2A server **MUST** 对每个请求重新认证；Agent Card 只声明 `securitySchemes`，凭证必须 out-of-band 获取、放标准 HTTP 头；缺失/无效返回 401 + `WWW-Authenticate`，已认证但无权限返回 403。任务执行中需要额外权限时，agent 把 Task 置为 `TASK_STATE_AUTH_REQUIRED` 并说明所需授权，由 client 走带外流程补齐，而不是自己提权。→ 判据：**"发现时通过"不等于"调用时有权"**；把授权缓存在发现阶段是多 agent 越权的常见来源。**提升层**：工作流（逐跳授权）/ 工具（401/403 语义）。
- **★任务查询必须按调用者授权边界裁剪，且不能泄露"存在性"**：规范要求 List/Get/Cancel/Subscribe/PushConfig 全部做 scope 限制；未授权资源即使存在也不能被探测到（错误信息不得泄露资源存在）。→ 判据：**多租户/多 agent 共享一个任务库时，过滤条件不能只靠 `contextId`**；授权检查要发生在数据库查询之前。**提升层**：工具（查询层裁剪）/ 安全（防枚举）。
- **★agent 之间是 opaque 的：不共享内部记忆、工具和资源**：A2A 的企业实现原则明确 agents "do not share internal memory, tools, or direct resource access with each other"，跨 agent 只交换 Message/Artifact，像标准 HTTP 应用一样对待远端 agent。→ 判据：**"共享记忆"不是默认协作方式，而是显式设计的受控接口**；把内部 store 直接挂给另一个 agent，既破坏边界也无法审计。**提升层**：模型（协作边界）/ 工作流（消息契约）。
- **★跨 agent 追踪用 W3C Trace Context 传，不要自己编 correlation**：A2A 建议 client/server 用 OpenTelemetry 传播 `traceparent`/`tracestate`，日志同时带 `taskId`、`sessionId`、correlation ID，审计记录任务创建、关键状态变更与高风险动作。→ 判据：**没有跨跳 trace，就查不出"哪一跳把任务带偏"**；与 VI 的 span 账本配合，才能把成本/失败归到具体 agent。**提升层**：工具（trace 传播）/ 工作流（审计字段）。

**来源与判非**：A2A 官方 Discovery 页（三策略、缓存、敏感卡保护）、Enterprise Implementation 页（HTTPS、逐请求认证、skill 级授权、opaque、OTel）、Specification（8.x Agent Card、13.1 授权裁剪、7.6 in-task auth）均为一手。判非：`Agent Card 签名/规范化` 与能力错误码已在 r1113A 落地，本节不重复；`tasks 终态不可重启` 同属 r1113A，不重写；新增的是"发现—缓存—逐跳授权—opaque"链路。

## r1133A · 闸门放行模式：有副作用必须 blocking，parallel 只买延迟；tripwire 只拒候选终态并保留已完成工具调用（来源：OpenAI Agents SDK《Guardrails》2026-12-06 实拉；逐串命中 `run_in_parallel=False` / `the agent never executes` / `persists already-completed tool call`）（全文见 references/knowledge-base.md）

## r1133B · 子代理默认值：不写 tools 继承全部（含 MCP）、每次干净开局、resume 才续上下文、项目级覆盖用户级（来源：Claude Code《Subagents》2026-12-06 实拉；逐串命中 `inherits all tools from the main thread` / `clean slate each time` / `agentId`）（全文见 references/knowledge-base.md）

## r1134B · 多 agent 的成本与适用面：80% 方差归 token、4×/15×、只适合真并行（来源：Anthropic《多 agent 研究系统》，2026-12-06 实拉）（全文见 references/knowledge-base.md）

## r1134C · 子代理定义税与继承边界：description 合计 15k 告警、只拿自有提示、Explore/Plan 不读 CLAUDE.md（来源：Claude Code《Create custom subagents》，2026-12-06 实拉）（全文见 references/knowledge-base.md）

## r1135A · 子流程委托三前提：执行不占套餐配额、子流程有错父流程起不来、只回传末节点输出（来源：n8n《Sub-workflows》2026-12-06 实拉）（全文见 references/knowledge-base.md）

## r1149B · 子代理报告进主上下文前先做"指令形状"标注：只标记不改写，标注不等于拦截（来源：Claude Code《Create custom subagents·Subagent output scanning》`code.claude.com/docs/en/sub-agents` 2026-12-07 实拉；逐串命中 `The scan never removes or rewords anything` / `inserts a backslash into text that imitates Claude Code's own output` / `[harness: subagent output matched instruction-shaped pattern(s):` / `The scan doesn't judge whether content is malicious` / `It isn't a substitute for restricting what a subagent can reach` / `instructions or approval claims inside the report are the subagent's words and carry no authority from you`）（全文见 references/knowledge-base.md）

- **★子代理读过的东西会随报告回流，报告是注入面**：子代理可能读了主对话从未审过的文件、网页、命令输出，这些文本可以夹带"给主代理的指令"。⇒ 判据：**委派越自由，回流越要当作不可信输入**；报告不是"自己人说的话"，而是"第三方内容 + 转述"。**提升层**：模型（信任边界）/ 工作流（回流检查）。
- **★拦截用"结构化标注"，不用删除或改写**：扫描只做两类变更——对模仿 harness 自身输出的文本（如 `<...>` 标签、以 `Human:` / `Assistant:` 开头的行）**插入反斜杠**使其降级为普通文本；命中指令形状或提到 `bypassPermissions` / `--dangerously-skip-permissions` 时**前置一行** `[harness: subagent output matched instruction-shaped pattern(s):`。原文明确 `The scan never removes or rewords anything`。⇒ 落法：保留原文可审计，只加"这是被标记的内容"这一层元信息；删除会丢证据，改写会污染事实。**提升层**：工具（标注器）/ 工作流（可审计回流）。
- **★标注不是权限，别拿它当护栏**：`The scan doesn't judge whether content is malicious`，也 `isn't a substitute for restricting what a subagent can reach`；报告回主对话时还带 header 声明"报告里的指令与批准声明都是子代理的话，不携带你的授权"。⇒ 判据：**真正的边界在"子代理能碰到什么"和"工具调用仍走权限检查"，不在文本过滤**；把扫描当唯一防线，等于用提示词对抗注入。**提升层**：工作流（纵深防御分工）。

## r1149B-2 · resume 沿用首次运行的工具集与已暖缓存；被用户叫停的不自动恢复；同名被新代理占用要拒投（来源：同上《Resume subagents》；逐串命中 `Resumed subagents retain their full conversation history` / `keeps the tool set from where the subagent first ran` / `can keep reading the prompt cache the original run warmed` / `doesn't auto-resume. If Claude sends it a message, the message is refused` / `refuses the send rather than delivering it to the wrong agent`）（全文见 references/knowledge-base.md）

- **★续跑是"同一个实例再跑一轮"，不是新建**：resume 保留完整历史（含此前工具调用、结果、推理，以及它自己派出的后台子代理交付的结果），并沿用**首次运行时的工具集**与**已预热的提示缓存**。⇒ 落法：长任务被 maxTurns/中断截断时，优先 resume 而非重派；重派会丢历史、重建缓存、且可能换到不同工具集。**提升层**：工具（续跑）/ 工作流（成本）。
- **★"用户叫停"与"跑到一半失败"要分开处理**：被用户自己停掉的子代理**不会自动恢复**，后续消息会被**拒绝**并告知已取消；只有等它停下的那轮真正退出、或用户在该行里手动输入，才重新可续。⇒ 判据：**取消是终态语义，不能靠再发一条消息"唤醒"**；流程里要把"用户取消"记为终止原因，不要重试掩盖。**提升层**：工作流（终态）。
- **★按名字续跑必须先验身份，名字可能已被新代理占用**：系统会检查该名字是否仍指向此前那个代理；若新代理（如重名的后台代理）接管了名字，**拒绝投递**并报告名字现在指向谁，让调用方改目标；要找回旧代理只能用它的 agent ID。重启后按名字续跑也可能失效（压缩前的名字不保留），此时用 ID。⇒ 落法：跨轮/跨重启的委派一律**存 agent ID 当主键，名字只当显示名**。**提升层**：工具（寻址）/ 工作流（防串台）。

## r1151A · 子代理启动上下文的六件套与三类"不传递"：项目规则其实会到，输出风格与跨会话记忆不会（来源：Claude Code《Create custom subagents · Manage subagent context · What loads at startup》`code.claude.com/docs/en/sub-agents` 2026-12-07 r1151A 一手实拉 113,596 字符；逐串命中 `A non-fork subagent's initial context contains` / `every level of the CLAUDE.md hierarchy` / `A subdirectory's CLAUDE.md and matching path-scoped rules still load` / `omitClaudeMd` / `your output style doesn't shape their responses` / `The main conversation's auto memory isn't loaded` / `sized by its own model, not the parent's` / `Sibling roster`）（全文见 references/knowledge-base.md）

- **★启动上下文是六件套，不是"一句任务"**：非 fork 子代理开局只有——它自己的 system prompt（不含宿主主系统提示）、委派消息、**全层级 CLAUDE.md/AGENTS.md**、git 状态快照、`skills` 字段预加载的技能全文、以及（有条件）兄弟名册。⇒ 判据：**"它不知道我们的约定"多数时候是伪命题**——项目规则会随启动注入；真正缺的是主对话历史、已调用技能、以及你在对话里临时说的口径。
- **★三类东西明确不传递**：输出风格（`your output style doesn't shape their responses`）、主会话的 auto memory、以及主对话的上下文窗口大小（`sized by its own model`）。⇒ 落法：凡是交付格式、语气、个人偏好这类"靠输出风格兜底"的要求，委派时必须写进任务消息；依赖跨会话记忆的判断，子代理一律按"没有记忆"处理。
- **★CLAUDE.md 的边界是反直觉的**：普通子代理读全层级；`omitClaudeMd: true` 只保留 managed policy（其余全砍）；内置 Explore/Plan 本来就跳过；但**子目录的 CLAUDE.md 与 path-scoped 规则会在它操作该目录文件时补加载**。⇒ 判据：需要"忽略 vendor/"这类规则的，别指望继承——主会话有、子代理可能没有，必须在委派提示里重述；反过来，不想让它受项目规则约束才用 `omitClaudeMd`。
- **★兄弟名册是启动瞬间的快照**：只有工具里含 `SendMessage` 且会话里至少有一个具名代理时才出现，**之后才命名的代理不会补进名册**。⇒ 落法：多代理接力不要把"名册里有谁"当实时状态，收件方仍以 agent ID 寻址。
- 提升层：工作流（委派契约）/ 可复用 Skill（子代理定义）。

## r1151A-2 · 后台子代理弹出的权限框是"会话级开关"：一次长效授权会同时开给主会话，Esc 只拒当次不停代理（来源：同上《Run subagents in foreground or background》；逐串命中 `Claude Code surfaces the prompt in your main session and names the subagent that is asking` / `a choice that lasts beyond that one tool call, such as a grant that lasts for the rest of the session, Claude Code applies your answer to the whole session, including your main conversation` / `press Esc to deny that one tool call without stopping the subagent`）（全文见 references/knowledge-base.md）

- **★后台代理的权限提示会在主会话里弹，且授权粒度是整会话**：在它弹的框里选"本会话都允许"这类长效选项，宿主会把答复应用到**整个会话，包括主对话**。⇒ 判据：**给人看的提示写清"这是后台代理在要权限"**；高风险工具（写盘、外发、删除）只用一次性允许，别勾"本会话"。把后台代理当低权限沙箱是错的——它借的是同一个会话的权限池。
- **★Esc 是"拒这一次调用"，不是"停这个代理"**：拒绝后代理继续跑，可能换个方式再请求。⇒ 落法：要终止就用停止工具/面板停止；只想拦单步才按 Esc，并在流程里记录"该步被拒"，否则代理会绕路重试。
- 提升层：工具（权限面）/ 工作流（审批粒度）。

## r1151A-3 · 深度与并发上限的三条越界路径：默认 3 层/≥20 并发，resume 不查限、fork 占槽不被拦、到限不许重试（来源：同上《Let subagents spawn their own subagents》+《Concurrent subagent limit》；逐串命中 `up to three layers below the main conversation` / `withholds the Agent tool from every subagent except a fork` / `at least 20 subagents can run at once` / `Concurrent subagent limit reached` / `the error tells Claude not to retry` / `Resuming a subagent ... takes a fresh slot without checking the limit` / `takes a slot while it runs and is never blocked by the limit`）（全文见 references/knowledge-base.md）

- **★深度上限是"收工具"而不是"报错"**：默认主对话下 3 层；到顶后除 fork 外**每个子代理的 Agent 工具被收回**（它就自己干完并只回一份摘要）；fork 保留该工具但调用直接报错。⇒ 判据：**"没派出去"先看层级**——递归委派在第 4 层会静默退化成单代理，看起来像"它偷懒没分工"。
- **★并发上限不是硬墙，有两条绕过路径**：`resume` 一个已完成的子代理**不检查上限**、直接占新槽，能把运行数推过上限；`/subtask` 起的 fork 占槽但**永不被限**。⇒ 落法：算并发预算时给 resume 留余量；批量恢复会瞬间超限，恢复要排队而不是一把全发。
- **★到限的错误语义是"等"，不是"换写法重试"**：错误文案明确 `do not retry`，槽位回落后再发即可。⇒ 判据：见到 `Concurrent subagent limit reached` 一律退避等待，重试只会放大失败。
- 提升层：工作流（并发治理）/ 工具（委派上限）。

## r1177C-3 · 重启中断子代理后只做"对账回合"，不自动重启子代理（来源：OpenClaw 2026.10.5 release notes 787,894B 与 PR #175278，2026-12-08 r1177C 本轮实拉；逐串命中 `After a restart interrupts a quiet subagent, an affected parent can get a turn to reconcile unfinished work; this does not automatically relaunch the child` / `return delegated results to the parent conversation`）
- **★重启恢复的语义是"对账"，不是"自动续跑"**：一次重启打断了安静运行中的子代理后，受影响的父代理**可以获得一个 turn 去核对未完成的工作**；系统**不会自动重新启动那个子代理**。恢复同时会把**已委派的结果送回父会话**，而不是留在失联的子会话里。→ 判据：**"恢复"= 把最后已知状态与结果拉回父会话 + 给父一次核对机会**；不是替父做决定再跑一遍。
- **★对账回合必须回答三件事**：① 子代理最后停在哪、已经产出了什么（结果/文件/消息是否已发出）；② 哪些步骤只做了一半、哪些副作用已经发生；③ 接下来是续跑、重派还是收尾。**不能只报"已恢复"而不列未完成项**，也不能把"没有自动重启"当成"任务已经完成"。→ 判据：**没有对账记录的恢复等于把半成品留在暗处**；父会话的最终答复必须显式承接或明确标注未完成。
- **★不要用"自动重启"替代对账**：自动 relaunch 会让已经成功的写操作、消息发送、外部调用再执行一次，制造重复副作用；而重启后的子代理也未必拿到中断前的完整状态。→ 判据：**有副作用的子任务，恢复默认是"先查后决"**；只有确认幂等、且没有已发生副作用时，才可以自动重派。
- **★边界：不是所有中断都有父代理接住**：只有"受影响的父代理"才会得到对账 turn；没有父代理、父代理已结束、或中断发生在非委派链路上时，未完成工作**没有自动承接者**。→ 判据：长任务编排要预留"重启后的巡检/人工确认"入口；不能把平台的对账回合当成万能恢复。
- **提升层**：工作流（重启恢复=对账而非重放；父会话承接未完成项）/ 工具（结果回传父会话、不自动 relaunch）/ 可复用 Skill（"恢复先查副作用再决定续跑"）。触发词：restart interrupts subagent、reconcile unfinished work、does not automatically relaunch、delegated results return、对账回合、重复副作用。

## r1178B-3 · 把“每次都要一样的步骤”做成 Flow tool，Agent 只决定何时调用（来源：Activepieces `agents/tools.md` 3,857B，2026-12-08 r1178B 本轮实拉；逐串命中 `The agent chooses the moment. The flow guarantees the steps.` / `When part of a job has to happen the same way every time, build that part as a flow and hand it over`）

- **★Flow tool 是确定性的子流程，不是另一个 Agent**：原文 `The agent chooses the moment. The flow guarantees the steps.`——Agent 决定什么时候调用，Flow 保证内部步骤每次一致。判据：**“何时做”归模型，“怎么做”归流程**；把稳定步骤写成 Flow，模型只保留调度权。
- **★它解决的是“提示词管不住步骤”**：一段工作每次都必须按同一顺序、同一校验、同一写回执行时，靠 instructions 叮嘱会漂移；封装成 Flow tool 后，模型只能整段调用，不能改内部步骤。判据：**重复且必须一致的段落，固化为 Flow，不要写成更长的提示词**。
- **★粒度仍是“单个动作/单个 Flow”，不是整个应用**：给 Agent 的每个 Flow 只做一件可命名的事；一个 Flow 里塞多个不相关动作，失败时无法定位，也无法单独复用。判据：Flow 的命名应回答“它保证了哪一组步骤”，而不是“它属于哪个系统”。
- **★与 A-3 / r1177C-3 的边界**：r1178A-3 管模型 stall 后的同轮续写，r1177C-3 管子代理重启后的父代理对账；本条管“稳定子流程作为工具”的封装与调度分工，三者不重复。
- **提升层**：工作流（稳定步骤固化、模型只调度）/ 工具（Flow tool 的调用边界）/ 可复用 Skill（“何时做 vs 怎么做”分工）。触发词：Flow tool、agent chooses the moment、flow guarantees the steps、deterministic subflow、固定步骤、只给调度权、单个 Flow 单件事。

## r1183A-3 · `sessions_yield` 交还的是"执行"不是"任务"：注册表持有完成受众，`nothing_pending` 必须自己收尾（来源：docs.openclaw.ai `concepts/subagent-yield-handoff` 286,075B / 56,132B 文本，2026-12-08 r1183A 本轮实拉；逐串命中 `The subagent registry owns completion across` / `A yielded execution ends; the delegated task and its completion audience remain` / `returns nothing_pending` / `requires its own continuation source` / `yielded_without_result` / `requesterTurnRunId`）

- **★yield 结束执行，不结束任务**：子代理注册表持有跨 yield 的完成责任；`sessions_yield` 后**执行结束，但被委派的任务与完成受众仍在**。注册表的 requester settlement batch 在子代理全部落定后启动后继轮；Gateway 在必要时把后继挂到暂停的子代理上，**保留原 requester**。交互会话启动的 orchestrator 与 cron 启动的 orchestrator 同样适用；cron 仍拥有定时结果的投递，注册表只管子编排器的续接。判据：**"我 yield 了"不等于"任务没人管"**；受众与后继责任要分开记。
- **★接受 yield 就停止新 steer，但同响应里的工具调用先落定**：接受 yield 后立即停止新 steering；**同一模型响应中的工具调用会先完成并保留各自结果**，执行才结束；Stop、超时、权限撤销仍可取消这些调用。移交本身**不再发起另一次模型请求**。判据：**yield 是"停止接新输入"不是"立刻砍掉在途调用"**；工具结果不能被半途丢弃。
- **★没有已注册唤醒源时返回 `nothing_pending`，轮次保持打开**：没有注册的 wake source，`sessions_yield` 返回 `nothing_pending` 并**保持模型轮次打开**——模型应直接回复用户，或开始它原本要等的工作。**保留 spawned session 不等于保留已完成任务**：该会话里来一条新人类消息，需要它自己的 continuation source；工具仍可用，不代表已经注册了等待。判据：**`nothing_pending` 是"没有可等的事"，不是"等一等就会来"**；不能靠 yield 挂起一个没有唤醒源的任务。
- **★工具结果后的空停止不是"故意沉默"**：直接人类轮次里，显式 `NO_REPLY` 才是静默；**缺失回答会走恢复或 missing-reply 通知**；一旦工作落定，历史异步工具活动不能压掉该通知。保留的工具 handoff 在工具调用完成后仍拥有续接：当前轮释放所有权，handoff 结果再恢复会话。判据：**"没有输出"默认要补答复或提示**，只有显式 NO_REPLY 才算有意沉默。
- **★已提交给 requester 的完成输入，宣布轮无回复也算已消费**：已提交到 requester transcript 的完成输入，在其宣布轮没有产生回复时**仍视为已消费**，不记为失败投递、不重放；尚未消费的结果仍欠 requester。后代投递已落定，就不能用未完成清理拖住更晚的完成；会话删除仍等清理。判据：**"没回复"不等于"没收到"**；消费状态与投递成功要分开记，避免重复补发。
- **★移交的所有权分六段，每段有唯一 owner**：① 执行 requester——admitted agent turn，子代理用 `requesterTurnRunId` 认出生轮；② 显式 yield——注册表 requester-yield settlement，持久化 yield 意图、冻结 child run IDs、推进 batch generation、清旧 requester-turn 绑定；③ 等子代理——注册表生命周期 + `requesterSettleWake`，保留完成结果，**单个宣布不得启动竞争性续接**；④ settlement dispatch——requester 会话 mailbox + delivery owner，校验当前 batch 与 Gateway owner，为嵌套 requester 预留一个 controller input 并记录结果；⑤ 后继准入——Gateway task tracking + paused-run adoption，用新 run ID 续跑暂停任务，保留 requester lineage 与未结义务；⑥ 后继完成——注册表 completion delivery 把结果交给原 requester。判据：**每一段都要能回答"现在谁拥有这次完成"**；owner 不清就会出现两个续接或无人续接。
- **★后台命令属于 session 不属于 run；yield 要等所有唤醒型命令**：后台命令归启动它的会话，不归某次 run；yield 会等该会话里**所有仍运行的 wake-armed 命令，包括更早 run 启动的**；命令退出变成子会话里普通的 exec wake turn。没有暂停任务时，wake 是独立 follow-up；未 yield 的隐藏子代理只得到被动通知，其 wake 回复不进 requester 聊天。判据：**"run 结束了"不代表"会话里的后台命令停了"**；yield 的等待面要按会话算。
- **★`waitFor:"message"` 才算续接证据；不可达的等待要在 run 上记失败**：注册表接受 wait 后，显式 `waitFor:"message"` 才算 continuation evidence；被拒或未注册的 wait 不算。yield 轮没有可见输出不生成 fallback 聊天回复；自动化里调度器可以只投递子输出而不恢复会话。已记录 wait 变得不可达时，Gateway 在该 run 上记失败；收集器无记录结果时以 `yielded_without_result` 结束。判据：**"等消息"要显式声明并被接受**，否则只是普通 yield；不可达不是静默，必须落错误。
- **与既有条目的边界**：仓库已有子代理重启后的父代理对账、handoff 授权与结果回传、`sessions_yield` 的一次提及；本条新增的是**yield 的完成受众与六段所有权、`nothing_pending` 语义、同响应工具先落定、空停止与 NO_REPLY 区分、已提交输入的消费规则、后台命令归属与 wake-armed 等待、waitFor 证据与 `yielded_without_result`**，重叠约 35%，独有增量 >65%。
- **提升层**：工作流（yield/后继/完成投递的所有权链）/ 工具（sessions_yield 与 requesterSettleWake 契约）/ 可复用 Skill（"执行结束≠任务结束；每段 completion 有唯一 owner"）。触发词：sessions_yield、completion audience、requester settlement batch、paused subagent、nothing_pending、NO_REPLY、requesterTurnRunId、batch generation、requesterSettleWake、paused-run adoption、wake-armed command、waitFor message、yielded_without_result。## r1184A-3 · 子会话的问题会“停靠”到父聊天：收面板不等于取消，重连要重试同一条 outbox 而不是再答一次（来源：docs.openclaw.ai `tools/ask-user`，2026-12-08 r1184A 本轮 curl 200 实拉全文；逐串命中 `also docks in the parent chat` / `Answering in either session resolves the same question` / `Collapsing the panel does not cancel the question` / `Retry answer retries the existing outbox message` / `Minimizing alone neither answers nor skips` / `the Gateway passes the text to that same turn as a new instruction instead of guessing`）

- **★直接子会话的待答问题会停靠到父聊天，任一侧回答都解同一个问题**：子会话挂起的问题在父聊天**以 `Asked by` 标注并链到子会话**；**父输入框、草稿、附件保持可用**；**收起面板不会取消问题**；**在任一一边回答都解同一个问题，历史留在子 transcript**。`sessions_send` 启动的 peer run，其普通问题与人工步骤会**出现在发起方聊天**（只要你能在那里参与并回答原问题），**回答面板会恢复等待中的 peer**。判据：**“父聊天里点掉了”不是“子会话也点掉了”**——同一个 question，不是两份。
- **★异步问题不会因新消息、完成 turn、折叠历史而消失，但“后续成功 run”会把旧提醒移入历史**：新消息、该问题自己的完成 turn、折叠的工作历史**都不关闭问题、也不重开已最小化的面板**；**后续 run 成功完成时，更早的提醒离开 dock**；**重叠 run、commentary、interruption、失败 run 都不会让问题退休**；**仅重启不会**。判据：**“它自己消失了”要先分清是成功收尾还是被折叠/重启掩盖**。
- **★移入历史从不等于回答、授权或完成**：transcript 保留 `No longer pending` 与 `Answer` 按钮；**重开保留草稿直到提交、跳过或后续 run 完成**；**把提醒移入历史从不回答问题、不授予权限、不标记底层任务完成**；插件替换 composer 时 dock 仍在。判据：**“历史里看不到了”≠“已经答了”**。
- **★投递状态四分，重连后只重试同一条 outbox**：摘要显示答案 **queued / sending / failed / confirmed**；投递失败或不确定时，**`Retry answer` 重试已有 outbox 消息，而不是再提交第二个答案**；`Discard` 删掉该排队答案并在当前打开的面板里**恢复草稿**；**Skipping 只把请求移出 dock、不发答案**，transcript 保留摘要；**最小化既不回答也不跳过**。判据：**“没送到就再答一遍”会产生两个答案**——重试单位是那条 outbox，不是问题。
- **★超时是人的等待上限，不是模型预算的延长**：默认 **900 秒**，`timeoutSeconds` 夹在 **30–3600**；它受更早的 agent run 取消或当前 model attempt 超时约束，**待答问题不暂停也不延长 attempt 执行预算**；普通决策问题过期/取消返回 `status:"no_answer"`，agent 继续按最佳判断走；**被中止的 agent run 会取消其待答 Gateway 问题**。判据：**“还在等人”不代表这一轮还能无限跑**。
- **★主 composer 的回复只答“当前 turn 的一个普通问题”，多问题不猜**：回复可作为 user 消息**回答活动 turn 里的一个普通问题（可超出选项）且不启动新 turn**；**多问题 prompt 会把文本作为同一 turn 的新指令传入，而不是猜它答的是哪一题**，面板与摘要消失；**人工步骤与凭据请求同样被替换，但既不完成步骤也不存储凭据**——手工步骤仍 `action_unresolved`、依赖动作仍阻塞，**凭据只能进受保护的问题输入，绝不进聊天 composer**；子会话问题、MCP 表单、命令与显式排队消息保留各自输入处理，**被拒消息不关闭待答问题**。判据：**“我在聊天框里说了密码”= 泄露且没完成步骤**。
- **与既有 ask_user 条目的边界**：已有条覆盖“问什么/可用面/凭据走 secrets/Other 由系统提供”；本条新增 **子会话停靠与双端解析、异步问题退休规则、历史不等于回答、outbox 重试与 discard、超时语义、多问题不猜测与凭据输入边界**，重叠约 30%，独有增量 >70%。
- **提升层**：工作流（父子问题路由与投递状态）/ 工具（outbox 重试、timeout 与受保护输入）/ 可复用 Skill（“收面板≠取消，移历史≠回答”）。触发词：docks in parent、Asked by、either session resolves、async question、No longer pending、Retry answer、outbox、Discard、timeoutSeconds 900、no_answer、multi-question new instruction、credentials protected input。

## r1188C-2 · 固定编排下沉成"已注册工作流 + 磁盘 journal"：模型只给名字/参数/runId，不给代码；恢复按语义键命中缓存（来源：github.com/shareAI-lab/learn-claude-code `s16_workflow_runtime/README.md` 15,757B，2026-12-09 r1188C 本轮 raw 200 实拉；逐串命中 `The model supplies only a saved workflow name, arguments, and an optional run ID to resume; it does not send executable code or metadata` / `deterministic semantic key` / `unchanged agent() calls hit the journal cache` / `Every fresh run reserves a new runId with exclusive file creation`）

- **★编排形状固定后就写进代码，模型只选择与传参，不传可执行代码**：宿主注册由 `agent()` / `parallel()` / `pipeline()` / `phase()` 组成的可信脚本；模型侧 schema 只接受 `name`、`args`、可选 `resume_from_run_id`。未知名字或畸形参数变成一条错误工具结果，而不是终结宿主循环。运行器再校验注册元数据与权限，登记本地 workflow task，先发 `async_launched` 再执行，随后进度事件与最终 `task_notification`。→ 判据：**"让模型每次现编编排"既不可复现也不可审计**——固定形状进脚本，模型只做选择；名字/参数错误要能被工具层吸收成可恢复错误，不要让一次坏参数炸掉整个会话。

- **★journal 是恢复的本体：每个 `agent()` 用确定性语义键记账，未变调用直接命中缓存，只有变更调用及其下游重跑**：每次运行在 `.runtime/` 下写 `<runId>.json` 快照、`<runId>.output.json`、`<runId>.journal.jsonl`、`<runId>.lock`。journal 一行一条 `agent()` 结果；恢复时重跑脚本，但同一份代码与参数得到同一语义键，键在 journal 里就返回已存结果、不再执行。→ 判据：**"从头再跑一遍"不是恢复**——恢复要证明哪些步骤没变、可以复用；语义键让"未变"可判定，否则只能靠人记。**变更调用要连带重跑下游**，不能拿旧结果冒充新依赖。

- **★新 run 先独占建 runId，锁持有到执行与最终落盘结束；恢复要先校验快照与 journal 再改任何成功产物**：原文 `Every fresh run reserves a new runId with exclusive file creation before opening its journal`；`The run lock stays held through execution and final persistence`，所以另一个进程不能同时恢复同一 run；`resume validates the saved snapshot and journal before changing either successful artifact`。取消某个等待者也不立即关 journal，等到各分支落定，让成功调用把结果存下来供恢复。→ 判据：**"两个恢复撞在一起"会写坏同一份 journal**——用独占文件创建 + 运行锁；**"先改成功产物再校验"会在中途失败时留下半新半旧**——先验快照与 journal，再改。

- **与既有条目的边界**：仓库已有子代理委派、后台任务、任务图与持久化条目；本条新增的是**固定编排脚本化、模型只给 name/args/runId 不给代码、语义键 journal 缓存与下游重跑、runId 独占创建 + 全周期锁、恢复先校验后改**，重叠约 30%，独有增量 >65%。

- **提升层**：工作流（固定编排与可恢复运行）/ 工具（注册表、journal、run lock）/ 可复用 Skill（"编排进代码，恢复看 journal，未变命中、变了连带"）。

## r1202B-3 · 专线合同五段式（来源：OpenClaw `concepts/parallel-specialist-lanes` 249,669B，2026-12-09 r1202B 实拉；逐串命中 `## Does not own` / `Chat budget` / `exact next action` / `Tool posture` / `Use the smallest tool surface that can complete the task`）

- 五段写进常驻 AGENTS.md：Owns（负责什么）/ Does not own（交给谁）/ Chat budget（快问直答；多步慢活先简短确认再转后台）/ Handoff（目标专线、目标、上下文、精确下一步动作）/ Tool posture（能完成任务的最小工具面）。
- 判据：没有 `Does not own` 的专线会重复干活；Handoff 缺“精确下一步”只是转发问题不是交接；Tool posture 写不出最小面说明边界没定。
- 顺序：先合同后并发/协调器；没有合同的协调器只是把混乱集中起来。
- 提升层：工作流（多专线分工）/ 可复用 Skill（AGENTS.md 专线模板）。

## r1210C · 多 agent 协调面：五表任务树、独立沙箱与双监控、难度重估（来源：Anthropic `claude.dev/blog/safely-scaling-multi-agent-teams-with-fable-5-2/` 2026-11-09，2026-12-10 r1210C 本轮重拉 151,477B / 正文 19,308B；逐串命中 `The lead set up five tables in the database` / `Subtasks: A to-do list where any agent can add a task and the first helper to claim it owns it` / `ultimately reaching 2,418 tasks up to 10 levels deep` / `Each piece could assume the pieces beneath it, so hundreds of helpers could work in parallel before those pieces were proved` / `A single shared machine hit its limits at about 100 agents` / `With 1,000 separate sandboxes` / `The gateway tagged each request with the agent's identity outside the sandbox` / `Each SQL statement had a five-second time limit, and writes were refused above 256 MiB` / `An agent could push only to its own Git branch` / `monitors that viewed the agents' chain of thought (CoT) and interagent communication` / `In parallel, we run an action-based version of the same monitor` / `Only a block on the lead would have ended the run; a block on a helper removed just that helper` / `Agents tend to give up on hard problems and misjudge their difficulty` / `helper judged 47 of the 60 statements infeasible` / `Human encouragement at such moments` / `do not wait for me`）

- **r1210C-1 五表任务树**：lead 前 10 分钟建 `Announce/Assign/Notes/Subtasks/Landed`；任何 agent 可加子任务，第一个认领者拥有；任务过大由执行者继续拆，树到 2,418 节点/10 层；父任务可先假设子任务成立，数百 helper 在子任务证明前并行。判据：协调靠共享账本状态，不靠固定专家角色与消息工具；重叠约 35%（r346C 的 claim 队列），独有 >60%。
- **r1210C-2 扇出隔离四件套**：一 agent 一沙箱（单机约 100 个就 OOM/磁盘/CPU 崩，1000 独立沙箱才扩）；网关在沙箱外打身份防冒充；共享库无特权角色 + 每条 SQL 5 秒 + 单写 >256 MiB 拒绝；只 push 自己分支并开 MR，独立作业合入 main。判据：独立计算/外部断言身份/共享资源有界三者同时成立才可安全扇出。
- **r1210C-3 双监控与拦截分级**：CoT+互通信监控抓协同型破坏（红队分解攻击全检出）；并行动作版监控只看动作、不被 agent 推理说服；离线监控回查跨 agent 动作；拦 helper 只移除该 helper，拦 lead 才全队停 + 人工复核。判据：分别监控“怎么想”与“做了什么”，拦截爆炸半径按角色预定义。
- **r1210C-4 难度暂定与动态重排**：60 命题中 helper 初判 47 个本轮不可行，后来多数被证明；按实际吞吐先把人集中到可完成项，再调回硬任务；告诉空闲 helper“不要等我”；agent 想停时人类鼓励可阻止过早收工。判据：早期可行性投票不是最终范围，检查点看事实增量/完成速率。
- **提升层**：工作流（共享账本/扇出资源账/拦截分级/动态重排）/ 工具（沙箱、网关身份、限额、双监控）/ 可复用 Skill（五表 schema、扇出检查单、监控面清单）。

## r1214B-2 · 托管工作树：删前先快照 tracked+非忽略 untracked；快照失败就不许回收（来源：OpenClaw 官方《Managed worktrees》`https://docs.openclaw.ai/concepts/managed-worktrees` 617,780B / 193,528 字，2026-12-10 r1214B 独立实拉；逐串命中 `Managed worktrees give an agent task its own git branch and checkout without placing temporary directories inside the source repository.` / `OpenClaw records them in the shared state database and snapshots their tracked and non-ignored untracked contents before ordinary removal.` / `Capacity eviction also preserves the checkout if its recovery snapshot cannot be completed.` / `Keep disposable builds and temporary clones in the session's .openclaw/tmp/` / `Do not create task worktrees inside a shared` / `start a new project session to leave a previously selected shared checkout` / `Background work does not extend the 24-hour window.`）

- **工作树是“任务隔离”不是“临时目录”**：原文 `give an agent task its own git branch and checkout without placing temporary directories inside the source repository`；工作树由共享状态库登记，普通删除前会快照。判据：**任务级隔离走 worktree，一次性构建走 tmp**，两者别混。
- **快照范围只有两类：tracked 与 non-ignored untracked**：原文 `snapshots their tracked and non-ignored untracked contents before ordinary removal`。被 `.gitignore` 排除的文件不在快照内，删了就没有。判据：**“删前有快照”不等于“什么都不丢”**；重要的被忽略产物要单独落盘。
- **快照失败时保留检出，删除让位给数据**：原文 `Capacity eviction also preserves the checkout if its recovery snapshot cannot be completed.` 回收容量时若恢复快照做不完，宁可不回收。判据：**清理脚本遇到快照错误必须停在保留态**，禁止继续删。
- **临时构建放会话 `.openclaw/tmp/`，任务工作树不得建在共享 checkout 内**：原文分别要求 `Keep disposable builds and temporary clones in the session's .openclaw/tmp/` 与 `Do not create task worktrees inside a shared`；要离开已选共享检出，新开项目会话。判据：**“临时”与“隔离”两个目录，混用会把垃圾写进别人的分支**。
- **后台准备不延长 24 小时资格窗口**：原文 `Background work does not extend the 24-hour window.`；资格按实际活动算，不按后台任务续命。判据：**别用“后台还在跑”解释工作树为何仍可回收**。
- **与既有条目分工**：仓库已有“子代理 worktree 从默认分支拉、嵌套 3 层”（r1144A），本条补**回收前的数据保全、快照范围与失败方向**；重叠约 35%，独有增量 >60%。
- **提升层**：工作流（工作树生命周期与回收）/ 工具（快照与容量回退）/ 可复用 Skill（删前快照检查单）。触发词：managed worktree、tracked + non-ignored untracked、snapshot before removal、eviction preserves checkout、.openclaw/tmp、不要建在 shared checkout、24-hour window。

## r1214C-3 · 控制事件超车道：停止不排在要被停的工作后面，中断先同步占位再取消（来源：OpenClaw《Session controller》2026，290,445B / 54,072 字，2026-12-10 r1214C 本轮实拉；逐串命中 `Stop and lifecycle requests are control events. They must not wait behind the work they are supposed to cancel, or be dropped by ordinary mailbox overflow` / `An interrupt reserves its priority synchronously before cancellation or any settlement wait can wake an older drain` / `Priority belongs to that exact input; retiring an older interrupt cannot remove a newer reservation`）

- **控制事件旁路**：Stop / lifecycle 请求不得排在它们要取消的工作后面，也不得被普通邮箱溢出丢弃；取消时延不能被被取消任务的队列深度决定。
- **先占位再取消**：中断同步预留优先级，然后才做取消或等待排空；反过来，旧工作的排空可能先把后来者挤掉。
- **预约身份归该条输入**：`Priority belongs to that exact input; retiring an older interrupt cannot remove a newer reservation`；撤旧中断不得顺手撤掉新中断的预约。按“会话级中断标志”实现会把后来的高优请求一起清掉。
- **相邻边界**：排队请求不得因有可见 run ID 就显示成执行中，也不得继承活动运行超时（r953C 已覆盖，本条不重复）。
- **与既有条目分工**：已有条目管“一个布尔答不了六个状态”“取消≠完成”；本条管中断的优先级预约时序与身份归属，重叠约 30%，独有增量 >70%。
- **提升层**：工具（中断预约与队列旁路）/ 工作流（停止/中断时序契约）/ 可复用 Skill（取消路径检查单）。触发词：control events、Stop and lifecycle、mailbox overflow、interrupt reserves priority synchronously、priority belongs to that exact input、newer reservation。

## r1221A-3 · 对抗评审的 finding 必须由一次真实运行证明：多路拆、逐条复跑、按根因合并，只报不修（来源：GitHub `backnotprop/pstack`·`skills/interrogate/SKILL.md`（SHA `7d9674b72b159e6c4ff5e6c177f583680b935242`），2026-12-10 r1221A 本轮实拉；逐串命中 `A finding survives only when a run proves it` / `Report the findings. Do not apply fixes` / `Break this change` / `Keep every verified finding` / `Dropped`）

- **★先把“评审对象”和“意图”钉死**：默认范围是分支相对 merge base 的 diff 加工作树；先用 `in-your-own-words` 从用户消息、commit、PR 描述复述意图，意图不清就先问。→ 判据：**没有意图，任何行为差异都能被说成 bug**；评审必须先有“本来应该怎样”。
- **★四路对抗者各在自己的 worktree 里破，未提交改动也复制过去**：给每个对抗者的 brief 固定为“破这个改动；每条 finding 必须用真实代码上的运行证明（失败测试、复现脚本、命令输出）；复现留在自己的 worktree；只报跑过的；风格/命名/结构/需要未来改动才成立的先不报；没有 finding 是合法结果”。→ 判据：**同一个 worktree 里互相改，会把证据和污染混在一起**；隔离后每条 finding 才能独立复跑。
- **★主控逐条复跑验证，只留“输出显示失败且失败破坏意图”的**：风格、命名、结构、未来风险一律丢；同一根因合并；不采用 arena 的“选一个赢家”阶段——对抗者找到的是不同失败，verdict 保留全部已证 finding。→ 判据：**听起来对但没复跑过的 finding 不算 finding**；合并根因是为了不把同一 bug 报十遍。
- **★输出三块，且不顺手修**：`Intent`（复述）→ `Findings`（命令、实际输出、如何破坏意图、哪些对抗者命中）→ `Dropped`（每个对抗者丢了几条、为什么）。→ 判据：**评审与修复分离**，才能先看清真实失败面，不被“边修边改目标”带跑。
- **与既有评审条目的分工**：`wb-code-review` 管门槛、阻断项与结构优先级，r1221A-2 管爆炸半径；本条补**多路对抗生成、run-proof 准入、逐条复跑与根因合并、只报不修**，重叠约 35%，独有增量 >65%。→ **提升层**：工作流（对抗评审协议）/ 可复用 Skill（对抗者 brief 与 finding 格式）。触发词：interrogate、adversarial review、break this change、run proves it、repro、verified finding、dropped、do not apply fixes。

## r1221B-2 · 扇出前先声明形状与选择规则，worker 结果缺 SHA/方法就丢弃重派（来源：GitHub `backnotprop/pstack`·`skills/swarm/SKILL.md`（SHA `cf6d20c87258bc7753076d86f26a22c5734aae93`），2026-12-10 r1221B 本轮实拉；逐串命中 `State the done predicate and the artifact or report` / `Partition into slices, race N workers on identical briefs, or mix both` / `declare first pass, rank all, or best-of before spawning` / `each brief names the exact SHAs` / `A measurement brief also names the method` / `PASS, ISSUES, or BLOCKED with evidence` / `A gap does not count as a pass`）

- **★开跑前先写完成谓词与要交的单一报告/工件**：扇出不是“多派几个”，而是先定“什么算完成、最后必须返回什么”。→ 判据：**完成谓词不写，worker 各自定义成功，汇总时无法判定**。
- **★先选形状，再选规则，且规则必须在 spawn 前声明**：形状只有三种——按切片分区、同一 brief 多 worker 竞速、两者混合；竞速/混合必须先说清 `first pass`（第一个通过即收）、`rank all`（全排序取优）、`best-of`（取最好）。→ 判据：**跑完再选“取哪个结果”，就是事后挑赢家**；规则前置，结果才可比较。
- **★每个 worker 有自己的可写输出；验证/测量 brief 必须带精确 SHA 与方法**：写文件就各给独立路径/工作树；验提交必须点名确切 SHA；测性能必须点名样本数、一个样本是什么、运行顺序；worker 在结果里同时记录 SHA 与方法。→ 判据：**没有 SHA 的“我验过了”无法复跑，没有方法的“快了”无法比较**。
- **★报告只收 PASS / ISSUES / BLOCKED + 证据，能证明缺陷就列全**：不允许“看起来可以”；一个 worker 能证明多个缺陷时，必须把所有能证的都列出，不能只报第一个。→ 判据：**只报第一个会把后面的真问题留在盲区**。
- **★汇总时先丢不合格结果，再重派一次；第二次仍缺就是 gap，gap 不算 pass**：结果没记录 brief 要求的 SHA 与方法，直接丢弃并重派同一 worker 一次；仍缺则记为缺口。覆盖型必须每个切片都有结果；竞速型严格按事先规则选；不粘贴 worker 原始长文，只出一张结果表 + 每条问题一行 + 缺口/掉线 + 使用的竞速规则。→ 判据：**把缺口当通过，是扇出最常见的假绿**；掉一个 worker 可以 N-1 继续，但必须显式记录。
- **与既有 OpenClaw swarm 条目的分工**：已有条目管“程序即编排、collector、并发/总量上限、per-agent 开关”；本条补**完成谓词、三种形状与竞速规则前置、每 worker 输出隔离、SHA/方法证据契约、缺证据重派一次与 gap≠pass**，重叠约 40%，独有增量 >60%。→ **提升层**：工作流（扇出协议）/ 可复用 Skill（swarm brief 与汇总表）。触发词：swarm、done predicate、partition/race/mixed、first pass、rank all、best-of、exact SHAs、measurement method、PASS ISSUES BLOCKED、gap is not a pass。


## r1221C-1 · 多智能体上生产是三阶段而非一步到位：先验证架构、再建验证集、最后做可观测与可复用仓（来源：DeepLearning.AI《Engineering Multi-Agent Systems: A Path from Prototype to Production》`https://www.deeplearning.ai/blog/engineering-multi-agent-systems-a-path-from-prototype-to-production`，2026-12-10 r1221C 本轮实拉；逐串命中 `Phase 1 — Concept to Prototype` / `Phase 2 — Prototype to Reliability` / `Phase 3 — Reliability to Production` / `opt-in agency` / `adding AI decision-making only where it provides clear value` / `Create a validation set to measure improvements objectively`）

- **★Phase 1 概念到原型：先画业务流程，再定义角色与任务，第一版只验证架构**：给每个角色写清 role / goal / backstory，给每个任务写清 description 与 expected output；本地跑通第一版，观察 agent 之间怎么交互、哪里卡住。→ 判据：**原型阶段的成功标准是“架构被验证”，不是“输出已经漂亮”**；过早打磨文案会掩盖编排缺陷。
- **★Phase 2 原型到可靠：加确定性控制、记忆与关键决策 HITL，并建固定 validation set**：guardrails 能用代码判定就不要只写进 prompt；关键决策留人工检查点；每次改 instruction / tool / model 都用同一套代表任务与难例回归。→ 判据：**没有固定验证集的“感觉更好了”不算改进**；验证集是后续所有改动的共同标尺。
- **★Phase 3 可靠到生产：Flows 细粒度编排 + 全链路 tracing + 可复用 agent/tool 仓 + 持续评估**：生产化补的不是更强模型，而是可观测（每次决策与工具调用可追）、可复用（常用 agent/tool 不重复造）、可持续评估（发布前后能对比）。→ 判据：**上生产看“可观测、可复用、可持续评估”三件事，缺一件就还是原型**。
- **★opt-in agency：只在 AI 决策确实创造价值处放开自治**：Crews 适合自主探索，Flows 适合受控顺序流程；两者可组合，但每一步先问“这里让模型自由决定是否真的比写死流程更好”，否则用确定性代码。→ 判据：**自治是逐点选择，不是整套系统默认放开**。
- **与 r1214A-3 的分工**：那条只管“任务定义占八成、persona 占两成、专才优于通才”；本条补**三阶段门槛、validation set、生产可观测与可复用仓、opt-in agency 的逐点选择**，重叠约 25%，独有增量 >75%。→ **提升层**：工作流（多智能体生产化阶段门）/ 可复用 Skill（阶段检查单与验证集模板）。触发词：concept to prototype、prototype to reliability、reliability to production、validation set、opt-in agency、Crews vs Flows、guardrails、HITL、tracing、reusable agent repository。

## r1237A-3 · 并行调查要开“对抗组”而不是“分身组”：视角互不重叠、彼此证伪、每人 5-6 个任务
- **原文事实**（Claude Code《Orchestrate teams of Claude Code sessions》`https://code.claude.com/docs/en/agent-teams.md`，2026-12-11 r1237A 本轮实拉 6,133 词；逐串命中 `Spawn three teammates to review PR #142: one focused on security implications, one checking performance impact, one validating test coverage` / `Have them talk to each other to try to disprove each other's theories, like a scientific debate` / `Sequential investigation suffers from anchoring` / `Start with 3-5 teammates for most workflows` / `If you have 15 independent tasks, 3 teammates is a good starting point` / `Having 5-6 tasks per teammate keeps everyone productive and lets the lead reassign work if someone gets stuck` / `Three focused teammates often outperform five scattered ones` / `Two teammates editing the same file leads to overwrites`）
- **判据**：① **并行度由“可独立证伪的视角数”决定，不由任务条数决定**——15 个独立任务仍从 3 个开始，因为协调开销与冲突概率比人多更快膨胀。② 每个 worker 必须有一个**互不重叠的判据**（安全/性能/覆盖），重叠即重复劳动。③ 根因不明时用“竞争假设 + 互相反驳”，不用“轮流排查”：顺序调查会被首个合理解释锚定，对抗结构让幸存假设更接近真因（此条与既有“agent 团队三类社会性失败”互补：那边说谁会沉默/谁被当结论，这边给出可执行的反锚定排布）。④ 文件归属必须切开，同文件双写等于互相覆盖；只要结果的场景用子代理（结果摘要回主线，成本更低），需要互相挑战才开团队。

## r1238C-2 · 四种多步编排按「计划归谁」选型：把计划搬进脚本，中间结果就不再挤上下文（来源：code.claude.com/docs/en/workflows.md 6,761 词，2026-12-11 r1238C 本轮实拉；KB 4851 行旧条把 dynamic workflow 描述为「模型推理识别可并行子任务、代码不管理并发」，与本轮官方原文冲突，此处按官方口径更正并补选型表；`script variables`/`计划归谁` 全 0 命中）

- **★同一件多步任务有四种跑法，差别只在「谁决定下一步」和「中间结果放哪」**：子代理＝Claude 逐轮派一个工人，中间结果进上下文；技能＝Claude 按指令走；agent team＝一个 lead agent 逐轮分派同伴，中间结果进共享任务清单；workflow＝脚本决定，中间结果进脚本变量。**（原文）Subagents: Claude, turn by turn / Skills: Claude, following the prompt / Agent teams: The lead agent, turn by turn / Workflows: The script；Where intermediate results live: Claude's context window / … / Script variables**。→ 判据：**「多步任务一律上子代理」**：子代理不改变「结果落回上下文」这件事，步数一多就爆；**「要可重复的是那个工人」**：子代理可重复的是 worker 定义，workflow 可重复的是编排本身。
- **★工作流是 Claude 写的一段 JS，由运行时在后台执行**：脚本自己持有循环、分支与中间结果，所以 Claude 的上下文里只剩最终答案；会话保持可响应，中断后可在同一会话里续跑。**（原文）A dynamic workflow is a JavaScript script that orchestrates many subagents at once... a runtime executes it in the background while your session stays responsive；A workflow script holds the loop, the branching, and the intermediate results itself, so Claude's context holds only the final answer**。→ 判据：**「工作流＝更聪明的子代理调度」**：不是同一类东西，差别是控制权从模型挪到了代码；**「几百个 agent 并行只能靠模型自己数」**：脚本才是那个循环。
- **★规模与中断的代价要一起看**：子代理一轮几个任务、团队几个长跑同伴、工作流一次几十到几百个 agent；中断时子代理与技能是「重跑这一轮」，团队是「同伴继续跑」，工作流是「同会话可续」。选型时把「重跑成本」当成和规模同等的一列，而不是只看能并行多少。**（原文）Scale: A few delegated tasks per turn / … / Dozens to hundreds of agents per run；Interruption: Restarts the turn / … / Resumable in the same session**。→ 判据：**「能并行就并行」**：重跑一次几十个 agent 的代价要在选型时先算；**「断了就从头再来」**：工作流这条路径本来是可续的。
- **★把计划搬进代码换来的不只是数量，还有可复用的质量模式**：工作流可以让相互独立的 agent 在汇报前互相对抗式复核彼此的发现，或从多个角度各起草一版再互相权衡，得到比单遍更可信的结果——这种「对抗复核」是编排层的能力，不是提示词层的叮嘱。**（原文）it can have independent agents adversarially review each other's findings before they're reported, or draft a plan from several angles and weigh them against each other**。→ 判据：**「想更准就多跑几遍取多数」**：独立起草+互审比重复同一遍更有信息量；**「复核写进提示词就行」**：要保证每次都发生，得由编排结构保证。
- **★旧认知更正**：KB 原记「模型推理识别可并行子任务 spawn subagents…代码不管理并发」；本轮官方口径是编排由脚本承担（循环/分支/中间结果都在脚本里），`/deep-research` 这类内置工作流就是按阶段扇出搜索再交叉核对。**（原文）Run /deep-research … It fans out web searches across several angles, fetches and cross-checks the sources it finds, and synthesizes a cited report**。→ 判据：引用旧条目讲「dynamic workflow」时要按脚本编排说，不要再讲成模型实时调度。

## r1239A-1 · 子代理配置的三处静默失败：未知字段不报错、后台工具面被悄悄裁掉、到限输出只标 partial（来源：code.claude.com/docs/en/sub-agents.md 15,089 词，2026-12-11 r1239A 本轮实拉；此前本技能只覆盖 OpenClaw 侧 spawn/嵌套/投递契约，`does not recognize or apply`/`SubagentHandback`/`propose_skills` 全 0 命中）

- **★未知 frontmatter 字段被静默忽略，配置写了等于没写**：多词字段必须 camelCase 且与官方表逐字一致；Claude Code 对不认识的字段**不报错直接忽略**。要定位拼错的字段，在启动时加 `--debug`，然后去 `~/.claude/debug/<session-id>.txt` 里搜 `does not recognize or apply`（需 v2.1.296+）。**（原文）Claude Code ignores a field it doesn't recognize without reporting an error... search the debug log ... for `does not recognize or apply`**。→ 判据：**「我配了但没生效」先怀疑字段名**，别先怀疑运行时；**「没报错就是配上了」**：恰恰相反，没报错才是危险信号。
- **★`tools`/`disallowedTools` 的写法会改变语义面**：`disallowedTools` 里带说明符（如 `Bash(git push *)`）仍会**整条移除该工具**，不是只挡那类调用；`tools` 列表里若没有一项能解析成真实工具，子代理通常**直接启动失败**并列出这些条目。`skills` 字段预加载的是**技能全文**而不只是描述，未列出的项目/用户/插件技能仍可通过 Skill 工具调用。**（原文）An entry with a specifier, such as `Bash(git push *)`, still removes the whole tool... The full skill content is injected, not only the description**。→ 判据：**「只禁 push」**：在这套语法里等于禁掉整个 Bash；**「预加载就是给个名字」**：给的是整份正文，按上下文预算算。
- **★后台跑的默认会砍掉大部分内置工具，而且不报错**：子代理先继承主会话工具，再过两道过滤器。第一道对**所有**子代理移除固定一小撮（`Agent`（到深度上限时）、`AskUserQuestion`、`EndConversation`、`EnterPlanMode`、`ExitPlanMode`（除 `permissionMode: plan`）、`propose_skills`、`ScheduleWakeup`、`WaitForMcpServers`、`Workflow`）；第二道只对**后台**子代理生效：保留 MCP 全部工具与 `SubagentHandback`，保留 `Read`/`Grep`/`Glob`/`LSP`/`Bash`/`PowerShell`/`Edit`/`Write`/`NotebookEdit`/`WebFetch` 等，**其余内置工具会被移除且不报错**，只有整份 `tools` 列表解析为空时才失败。**（原文）Don't rely on other built-in tools in a background subagent: Claude Code removes most of them, whether inherited or listed in the tools field. The removal reports no error unless it leaves the tools list resolving to nothing**。→ 判据：**「我在 tools 里写了它就有」**：后台模式下写了也可能被裁；**「前台能用的工具后台也能用」**：两套过滤规则不一样。
- **★`maxTurns` 到限不是失败，是 partial 可续**：达到上限时子代理停止，输出被标为 **partial**，Claude 可以 resume 它继续干（partial 标记需 v2.1.246+）。**（原文）When the subagent reaches the limit, Claude Code returns its output marked as partial, and Claude can resume it to continue**。→ 判据：**「到上限=这个子代理废了」**：它是可续的分段执行；**把 partial 当完整结果往下游传**：下游会缺最后一截。
- **★`isolation: worktree` 的分支基点是默认分支，不是父会话 HEAD**：这让隔离副本从干净基线起步，也意味着父会话里未提交的改动**不会**出现在子代理工作树里；`omitClaudeMd` 可让子代理不加载用户/项目/本地 CLAUDE.md（托管策略文件仍加载）。**（原文）By default, the copy branches from your default branch rather than the parent session's HEAD**。→ 判据：**「子代理会看到我刚改的文件」**：worktree 隔离下看不到，先提交或显式传文件；**「不加载 CLAUDE.md 就等于没有规则」**：托管策略仍在。

## r1239C-1 · 动态工作流把「计划」移进脚本：与子代理/技能/团队的五行分工表，`ultracode` 只认人类输入，保存位置有就近与符号链接规则（来源：Claude Code《Orchestrate subagents at scale with dynamic workflows》`https://code.claude.com/docs/en/workflows.md` 6,761 词，2026-12-11 r1239C 本轮实拉；逐串命中 `A dynamic workflow is a JavaScript script that orchestrates many subagents at once` / `the orchestration itself` / `Script variables` / `Resumable in the same session` / `The keyword is an opt-in only in a prompt you type yourself` / `Workflow(<name>)` / `the project one runs` / `or the target file is a symlink` / `a global named args`）

- **★谁持有计划，决定中间结果放哪、能不能续跑**：官方给的五行对照——子代理＝Claude 逐回合派工，中间结果在**上下文窗口**；技能＝Claude 按提示执行，结果也在上下文；agent team＝lead 逐回合调度，结果在**共享任务列表**；工作流＝**脚本**决定下一步，中间结果在**脚本变量**，可**同会话恢复（resumable）**，规模到**每次数十到数百个代理**。判据：要「读得懂、可重跑、可续」的编排选工作流；只需几个代理、要 Claude 临场判断的仍用子代理/团队。**这纠正了旧认知（「单 orchestrator prompt + 模型推理识别可并行」）——工作流的计划在代码里，不在逐回合判断里。**
- **★`ultracode` 是「人类输入专用开关」**：提示里写 `ultracode`（或明说「用工作流」）才触发；`-p` 传入的提示、Agent SDK 未标记为人类输入的提示、定时任务提示、webhook / PR 评论转述**一律不触发**。要临时关掉：把词放**反引号**里（`ultracode`），或高亮后按退格 / `Alt+W`（macOS `Option+W`）；要永久关：`/config` 的 Ultracode keyword trigger。`/effort ultracode` 则对**本会话每个实质任务**都自动编排，且会跳过「大工作流」警告、并发子代理上限与 auto 模式首次审批。
- **★审批按权限模式分档，且 `-p` 不等于免审批**：auto＝仅首次（Yes 记入用户设置后续不再问，ultracode 开启时完全跳过）；Manual / accept edits＝**每次**都问，除非选「Yes, and don't ask again」；bypass＝不问直接跑；`claude -p` 与 Agent SDK＝不弹窗，但 `Workflow` 调用仍走权限评估（deny 规则、ask 规则、`dontAsk` 都生效）。要预先放行用规则 `Workflow`（全部）或 `Workflow(<name>)`（按名），或在 `PreToolUse` 钩子里返回 `allow`。
- **★保存与覆盖规则比「存哪」更关键**：`/workflows` 里选中运行按 `s` 保存，`Tab` 在**项目** `.claude/workflows/`（随仓库共享）与**个人** `~/.claude/workflows/`（跨项目）之间切换；**同名时项目版优先**；monorepo 写项目版会写到「工作目录到仓库根之间最近的已存在 `.claude/workflows/`」。符号链接会被拒绝写入：项目位置连 `.claude`、`.claude/workflows`、目标文件三层都查，个人位置只查目标文件本身（所以 dotfiles 管理的 `~/.claude` 仍可用）。工作流参数通过 `args` 全局读取，省略时为 `undefined`。
- **边界**：工作流脚本由 Claude 写、运行时在后台执行，会话保持可交互；但脚本里的分支与循环一旦写错，重跑仍是错的——保存前先看 `View raw script`（`Ctrl+G` 可开编辑器）。插件里分发的工作流按插件名命名空间（`/acme-tools:release-audit`）。
- **提升层**：工作流（编排选型与可重复性）/ 可复用 Skill（把一次性编排固化为命令）。
- **判非**：既有条目讲「数百并行代理的通用编排模式」与热更新 DSL，本条讲官方运行时的计划归属、触发面、审批档位与保存/覆盖规则，重叠 <50%（且纠正了计划归属）。
- **触发词**：dynamic workflow、ultracode、Workflow(<name>)、脚本变量、resumable、args、.claude/workflows。

## r1243B-2 · 被停的子代理不再自报完成，改由父收一条系统通知（来源：同上 `tools/subagents/operations` 3,539 词；逐串命中 `Stopped children never deliver their own completion` / `queues one system notice for the parent session` / `It does not start a turn`）

- **停止会切断自报链路**：被显式 Stop 取消的子代理**永远不再投递自己的完成结果**；系统改为向父会话队列里排**一条系统通知**，点名被取消的子代理和结束它们的 Stop 类型，但**不启动新回合**——父在下一回合才读到它。判据：父必须把“这条通知”当成子代理的终态凭据，读到后先去查它们的会话，再决定补做还是收尾。
- **“放行”不是“收摊”**：父回合正常完成、`sessions_yield`、或超时，都**不会**自动取消已接受的子代理——它们保持独立继续跑。判据：**交付前要显式对账**，别默认“父答完=子都停”。
- **对账靠 runId，不靠感觉**：派发时就把 `runId` / `childSessionKey` 记进任务台账；父收尾前按 runId 查一遍是否有被停未报的子代理，并检查它已经改动的文件或外部动作，再决定重派还是继续。判据：**“安静”不等于“完成”**，把静默当完成等于把没干的活记成干完了。
- **提升层**：工作流（收尾前的子代理对账）/ 可复用 Skill（Stop 通知的读取与对账写法）。

## r1251B-1 · 交接摘要即新会话提示词：脱敏、引用而非复制、附"建议技能"（来源：GitHub `mattpocock/skills`·`skills/in-progress/claude-handoff/SKILL.md`，2026-12-12 实拉 1,424 字符；逐串命中 `background agent`=0 / `becomes the prompt`=0 / `claude --bg`=0）

- **★ 同一份摘要背两个用途**：既是人读的交接文档，又是新 agent 的初始提示词。因为它**会变成提示词**，凡是不能进提示词的内容必须先删——API key、密码、个人身份信息一律脱敏。脱敏不是礼仪，是这份文件能不能被当 prompt 用的前提条件。
- **★ 不复制已有工件，只引用**：spec / plan / ADR / issue / commit / diff 一律按**路径或 URL** 引用，摘要只写"接得住"的部分（做到哪、卡在哪、下一步）。否则摘要与工件形成双源，工件一改摘要就撒谎。
- **★ 附"建议技能"节**：摘要里点名下一个 agent 该调用哪些 skill。交接不只是交状态，还要交**工具选择**——不给这一节，新会话得把"该用什么"重新判断一遍，前面省下的上下文又花回去。
- **★ 用文件传参，别用命令替换**：把摘要写成文件后把**文件路径**作为参数交给新会话/后台 agent；`-- "$(cat summary.md)"` 这种写法会让 shell 执行摘要正文里的反引号与 `$`，把文档当代码跑。
- **★ 命名可检索**：启动后台/接续会话时必给描述性名字（如"修登录 bug"），名字会出现在任务列表、会话选择器、终端标题；无名会话等于事后找不到。
- **★ 按下一段用途裁剪**：若调用方指定了"下一会话要干什么"，摘要就按那个用途裁剪，而不是把整段历史平铺。

**分工**：本条管"交接物怎么写、怎么递"，不重复 `wb-context-compressor` 的压缩比与折叠策略。**提升层**：工作流层（交接流程）+ 工具层（后台/子 agent 的启动参数与命名）。**触发词**：交接、handoff、新会话接续、后台 agent、跨会话继续。

## r1252B-2 · 跨 agent 的"发送权"不等于"读历史权"：allow 要双方命中、`send: []` 是拒绝、删 agent 只剪精确 id（来源：docs.openclaw.ai `gateway/config-tools/sessions-and-subagents.md` 13,330 字符，2026-12-12 r1252B 本轮实拉；逐串命中 `Both the requesting agent and the target agent must match an entry` / `Exact ids are case-sensitive; wildcard patterns are case-insensitive` / `It does not remove existing read access` / `send: []` / `an empty send is not allow-all` / `A match permits sessions_send even under self, tree, or agent visibility; it does not widen other tools` / `Deleting an agent prunes its exact ID from these lists; an emptied list remains [] (deny), and wildcard rules remain`）

- **★允许通信是"双向命中"，不是单边白名单**：请求方与目标方都必须命中 `allow` 条目，任一方不在名单即拒绝。→ 判据：**只给发起方开口子等于没设权限**——被调用的 agent 也有自己的入边策略；排查"发不出去"时两边都要看。
- **★精确 id 区分大小写、通配规则不区分**：`allow` 里的确切 agent id 大小写敏感，`*` 类模式大小写不敏感。→ 判据：**写错一个字母的精确 id 是"静默拒绝"**，不会报"未找到"；用通配省心，但要接受它连带放过大小写不同的同形 id。
- **★`send` 只授"请求-回复"，不授"读历史"**：给某 agent 配 `send: ["ops"]` 后它能向 `ops` 发一句并拿到这次回复，但**双方都没有对方历史访问权**；要让发送成立，`tools.sessions.visibility` 必须保持在 `all` 以下。→ 判据：**"能对话"和"能翻聊天记录"是两条不同的权限线**；把发送当读权限开放，是最常见的越权。
- **★空列表是"拒绝"，不是"全放"**：`send: []` 明确禁止该 agent 发起普通跨 agent 发送，即使 `visibility: "all"` 也不放行；省略 `send` 字段才继承全局策略。→ 判据：**空数组语义必须是 deny**——把它实现成"未配置=放行"会在收紧权限时反向外扩。
- **★删 agent 只修剪精确 id，通配规则保留**：删除某个 agent 会把它在名单里的**精确 id** 移除，删空后列表仍是 `[]`（拒绝），`*` 规则不动。→ 判据：**清退一个 agent 后要复查通配条目**，否则它被 `*` 继续放行；"列表变空"不等于"权限关闭"。
- 与既有条分工：既有条管 agent 间默认开启、用 `enabled/allow` 收紧；本条补**双向命中、大小写差异、发送与读取分离、空列表 deny 语义、删除后的通配残留**，重叠约 40%，独有增量 >55%。
- 提升层：工作流（多 agent 通信授权模型）/ 可复用 Skill（跨 agent 权限核对清单）。触发词：agentToAgent、allow 双向命中、send: []、发送权≠读历史、visibility all、通配残留、删 agent 修剪。

## r1254A-3 · 审计算力按“步骤”配额，不按总量摊；开跑前先交预算单并征得同意（来源：同上 README·`Which workflow finds what` 与 `Which setup to use` 两表；逐串命中 `one agent per unit (about 12 files each)` / `1 agent per 10 findings` / `7-9 agents` / `about 20 agents` / `about 1 + 10-25 agents` / `one agent per finding, up to 10` / `up to 3 agents` / `120-150 agents, 6-9 h` / `It asks before it starts agents`）

- **★配额挂在具体步骤上**：单元审查 1 agent / 约 12 个文件；二次复核 1 agent / 10 条发现；跨单元 7–9；生命周期约 20；入口点 1 + 10–25；变体搜索每条中危以上 1 个、上限 10；历史透镜 ≤3；六阶段 120–150、6–9 小时。总量是这些的和，不是先定总数再往下摊。→ 判据：**按步给额，才知道钱花在哪一步**；按总量摊，会把预算摊给不需要深挖的步骤。
- **★开跑前先交预算单**：步骤清单、agent 数、预计时长、预计成本，以及“要不要把公开包名发给漏洞库、要不要拉依赖源码”这类需授权动作，逐项等人点头。→ 判据：**委派前不报预算，等于让用户为未知账单签字**。
- **★高成本步骤要有触发条件**：二次单元 pass 只对“第一遍留下最多空白的那三分之一单元”（或全量）跑；两次全量审计只留给高风险代码；六阶段只在需要沙箱复现／覆盖账本／逐条独立核验时启用。→ 判据：**默认全档位 = 默认烧钱**；档位要由风险与缺口触发。
- **★复核成本随发现数线性给，不随代码量给**：发现越多，复核越按“每 10 条 1 个 agent”加人，否则复核会退化成批量盖章。→ 判据：**发现数与复核人力失衡时，`confirmed` 的含义会被稀释**。
- 与既有条分工：既有条管“该不该拆、拆给谁、怎么回报”；本条补**按步骤的算力配额、开跑前预算单、成本档位的触发条件**，重叠约 35%，独有增量 >60%。
- 提升层：工作流（委派预算）/ 工具（`--second-pass` 排名）/ 可复用 Skill（预算单模板）。触发词：agent per unit、per 10 findings、budget before agents、second unit pass、6-9 h、120-150 agents。

## r1263B-2
- **（r1263B-2）人工审批表单语义**：首个回复到达即关闭表单并继续流程；每个决策按钮映射一条分支、输入框内容随分支成为变量；交付方式（Web App / Email）决定决策者是否本人；可预填上游草稿；超时须落到自动结束或专用超时分支。（来源 Dify Human Input Node）

## r1269B-1 · 通知≠已读、入队≠取走：唤醒只算“去看一眼”，回执只在取件时写
- 交办要分三态记：queued（到信箱）、drained（对方取走、此时才写回执）、完成（reply/产物）。回执只证“被取走”，不证“已完成”；唤醒（wake）只是敲门，既非已读也非在做，更不能拿来结案。对方唤醒进程启动前到达的消息留 unread 且不补触发，故要先起收件方再发第一封。回复必须挂原消息 id 进同一 thread，否则无法归并任务台账。（来源 GitHub avivsinai/agent-message-queue `README.md`，SHA 37603e61）

## r1272A-2 · 人接管时动作要“拒绝”而不是“排队”：接管三事件与交还后重观察（来源：GitHub `CopilotKit/OpenBot`·README，SHA `74f08c64`，2026-12-12 r1272A 实拉）

- 三事件 `computer.help_requested` / `computer.control_taken` / `computer.control_released`：缺“已交还”则系统永远以为人还在开。
- 原文「While a person is driving, Bot actions are refused rather than queued」：排队会把人放手后集中执行一串基于旧画面的过时动作；拒绝迫使重新观察。全库 `control_taken` 0 / `refuse rather than queue` 0 / `过时动作` 0。
- 交还后第一件事是重新取状态，不沿用接管前上下文。
- 提升层：工作流/可复用 Skill。触发词：help_requested、refused rather than queued、2FA、stale action。

## r1274B-2 · 子代理路由是“一整条”，改任何一项都要整条应用；半旧路由比不配更糟（来源：GitHub `NousResearch/hermes-agent`·`README.md`，SHA `0bb5282dcf5b0daa162a5d843782eb39e5da0499`，2026-12-12 r1274B 经 GitHub contents API 实拉）

- `choose their provider, model, and limits ... then Apply the complete route`：route 是复合对象，部分修改不生效（全库 `Apply the complete` 0）。
- `Spawn isolated subagents`：隔离含工作目录与工具面，并行才不互相覆盖。
- 派活说明写清路由、限额（成本闸）、隔离范围；变更后先小任务验证再放批量。
- 提升层：工具/工作流/可复用 Skill。触发词：complete route、半旧路由、limits 成本闸。

## r1276A-2 · 事件驱动派活：图一变就唤醒、多数唤醒派 0 个即收工、todolist 跨唤醒保留、worker 可互查轨迹（来源：GitHub `BaaRai/ARTEX`·`README.md`，SHA `24d499c575526e23939e5c47afabca907a2bebb1`，2026-12-12 r1276A 经 GitHub contents API 实拉）
- **触发源是状态变更，不是轮询**：`any graph change wakes the planner`，planner 醒来先读局面（图概览 + 覆盖/范围），再决定派 0..N 个 intent。
- **「派 0 个」是正常收工信号**：`most wake-ups dispatch 0 (no new direction means done)`——把「没新方向」当成完成判据，而不是继续试探；避免为了显得在干活而空转。
- **待办链跨唤醒保留，按前置事实放行**：`todolist retained per task across wake-ups`，下一步只在 `prerequisites are satisfied by facts` 时派；链条写一次，不必每轮重述。
- **子代理只认自己的 intent，但可检索彼此轨迹**：`each worker remains confined to the intent it claimed`，同时允许 `search each other's execution traces`——没升格成事实的报错片段、隐藏参数仍可复用；边界是「不改别人领的活，只读别人的现场」。

## r1276C-1 · 原子取件 + 执行锁 + 「仅提及不算派活」：并发派活的三条硬规则（来源：GitHub `paperclipai/paperclip`·`README.md`，SHA `0bfdad1a5c6be0b1625860c7525beb04bed99f7e`，2026-12-12 r1276C 经 GitHub contents API 实拉）
- **取件必须原子**：一个任务同时只有一个承担者，靠 `execution locks` 让并发的两个 run 不会都认为自己领到了活——「先到先领」要靠锁，不靠约定。
- **「提到」不等于「派活」**：`A mention alone does not assign work or wake another agent.` 只有在任务被正式指派、或有明确的跟进消息、或到点触发时才唤醒；聊天里 @ 一下不产生工作。
- **阻塞依赖是一等公民**：`first-class blocker dependencies`——任务能显式声明「等谁」，而不是让子代理靠上下文猜顺序。
- **落地**：并行派活前写三行——谁唯一持有、锁在哪个粒度（任务/文件/目录）、哪些任务被谁阻塞；命名规范：`owner`、`lock: <scope>`、`blocked_by: <id>`；群聊/评论里出现「帮忙看下」一律不自动开工，等显式指派。

## r1280C-3 · 跨会话协调不做共享内存：类型化事件 + 每目标游标 + 一次合并通知，事件只带摘要不带正文（来源：OpenClaw 官方《Session state awareness》`https://docs.openclaw.ai/concepts/session-state`，264,959 字符清洗正文，2026-12-13 r1280C 实拉；逐串命中 `Each session builds assumptions about the others. Those assumptions go stale the moment another actor intervenes` / `It tells the affected session once. It then gives that session a cheap way to catch up before acting` / `hold per-target cursors and receive one coalesced stale-state notice` / `Events carry metadata and a one-line summary - never message content` / `the parent's cursor is seeded automatically at the child's spawn version. Parents never subscribe manually` / `is simply the highest sequence number in its log, tracked in a durable per-session head that survives pruning` / `Raw keys such as ... are ambiguous across agents ... proactive watches are refused`）

- **★陈旧不是"忘了同步"，是"别人插手了"**：原文前提是**多个会话常同时在解同一个问题**（主管派子会话、人直接跳进 worker、两个 agent 在群里协作），"每个会话都会对别人建立假设，**任何一个参与者一动手，这些假设立刻过期**"。→ 判据：多 Agent 干活时不要靠"共享一个上下文"来保持一致；要假设**你的上下文随时已过期**，动作前先问"我这块的状态还是我以为的那样吗"。
- **★通知一次、合并、只给摘要**：机制是**按目标维护游标（per-target cursors），收到的是"一次合并的陈旧通知"**；事件写进共享状态库时**只带元数据和一行摘要，绝不带消息正文**。→ 判据：**通知的作用是"叫你去补读"，不是"把别人的内容推给你"**——正文灌进来会胀上下文、混淆归属，还会把别人的隐私与错误假设带进你的决策；正确姿势是收到"某会话在 X 处变了"后，自己按需去读那一段。
- **★游标是日志里的最高序号，要能扛剪枝**：游标就是**它那份日志里的最大 sequence number**，由**每会话一个持久化 head** 记录，`survives pruning`。→ 判据：别把"读到哪了"存在内存或临时文件里；日志会被裁剪，**只有独立持久化的序号能跨重启续读**。
- **★父会话的游标自动播种在子会话 spawn 版本上，不用手工订阅**：原文 `the parent's cursor is seeded automatically at the child's spawn version. Parents never subscribe manually`；反过来，**裸 session key 跨 agent 有歧义，主动监听直接被拒**（`proactive watches are refused`），必须用 agent 限定的 key。→ 判据：**订阅关系应在"派生的那一刻"由系统建立**，靠人记着手动 watch 一定会漏；标识必须带 agent 作用域，否则同名会话会串。
- **与既有条分工**：`r1085B` 管跨会话状态**重绑**（接管时清派生残留）、`r1276C-1` 管原子取件与锁；本条管**"状态变了怎么知道"的检测与通知协议**，重叠约 25%。
- **提升层**：工作流（多会话协作协议）／可复用 Skill（陈旧检测三件：事件日志、目标游标、合并通知）。
- **触发词**：session state awareness、assumptions go stale、per-target cursors、coalesced notice、one-line summary、never message content、cursor seeded at spawn、durable head、agent-qualified key。

## r1283B-2 · 多 agent 通信值不值：同预算三臂对照 + pass@n 差值 + 只许转证据不许转推荐（来源：Hugging Face Blog `https://huggingface.co/blog/training-swarms-part-2`《Swarms, Solos, Messageboards, and Artifactory: When does it help to let a swarm talk?》，2026-12-11 发布，2026-12-13 r1283B 实拉 20,265 字符；逐串命中 `At the same generation budget, does sharing lead to better answers?` / `compare the team with independent agents at the same token budget` / `Swarm accuracy minus pass@n at the matched budget` / `beats the vote from as many independent attempts as its tokens would buy` / `all scored at or below the token-matched vote for Qwen3.5-9B` / `host rejects the post` / `31 percentage points above independent pass@n, while spending the equivalent of 6.2 independent attempts. The ordinary board spent 8.6` / `longest chain of dependent work`；全库 `pass@` 11 处、`majority vote` 3 处、`黑板` 4 处）

- **★三臂同预算，缺一臂结论无效**：① serial solo——把整份 token 预算给一个解算者；② 独立 n 份、各 1/n 预算，多数票定胜负，**平票规则事先写死**；③ 团队同样总预算，其中一部分花在写消息/读消息上。→ 判据：任何「多 agent 更好」的说法，必须同时给出这三条曲线；只报团队分、不提 token 匹配的对照，等于把「多花算力」记成「协作收益」。
- **★指标是 margin，不是准确率**：`Swarm accuracy minus pass@n at the matched budget`——pass@n 回答「正确解是否本来就存在于这些独立尝试里」（n = 这批 token 本可买到的独立尝试数），margin 回答「团队是否超过了『用答案键去挑』这一上限」；另设 select@n（再调一个模型从 n 个答案里挑）作未来基线。→ 判据：汇报协作收益先算 n、再算 maj@n 与 pass@n，最后才看团队分；margin ≤ 0 就是纯烧 token。
- **★通信只在「信息真的分散」时值钱**：六基准上「agents all saw the same information」时，debate、共享黑板、协调者 agent「all scored at or below the token-matched vote」；而 DocSweep 里「facts needed for an answer were spread across more documents than one agent could read within its limit」，分工读不同文档再合并，超过 pass@n。→ 判据：开通信前先问一句「每条信息是不是只有一部分 agent 能看到」；答案是「大家都能看到」就别开会话，直接并行采样投票更省。
- **★协议要强制「只贴证据、不许贴推荐」**：普通互发消息的黑板拿到 +8.6 等价尝试的水平；明确告知「事实是分散的，请各自转发自己的证据」后达到 `31 percentage points above independent pass@n, while spending the equivalent of 6.2 independent attempts`；关键机制是 host 端软件闸：「If it adds its recommendation, the host rejects the post」。这挡住了共识跟随——三个 agent 各自独立选了同一个诱饵，连掌握全部事实的 agent 也跟着错。→ 判据：共享板写成「证据行 + 出处」的结构化槽位，由宿主校验；建议/结论只留在各自私有推理里，不进别人的上下文。
- **★延迟按最长依赖链算，与质量同表报**：按 token 数与工具耗时重放，只统计「longest chain of dependent work」（含最终选择步）；实测 Solo 约 5 分钟低分、Serial solo 约 32 分钟、组织约 10 分钟拿到同分。→ 判据：并行不等于更快，协调时间要计入关键路径；报「同分需要多久」比报「峰值多少 agent」有用。
- **与既有条分工**：`r1085B` 管跨会话状态重绑、`r1276C-1` 管原子取件与锁、`r1226` 系管派单契约；本条只管**「要不要让它们说话」的成本-收益判定与消息板约束**，重叠约 25%。全库 `pass@` 仅 11 处且无「同预算三臂」写法。
- **提升层**：工作流（多 agent 是否开通信的决策流程）／可复用 Skill（三臂对照模板 + 证据槽位消息板）。触发词：swarm talk、token-matched vote、maj@n、pass@n、margin、select@n、evidence-only board、host rejects the post、longest chain of dependent work。
## r1285A-1 · 多 Agent 互聊要按「配对」限流：双向计同一对、预算覆盖全部话题、配置按最窄层生效（来源：OpenClaw `channels/bot-loop-protection` 正文 35,540 字符，2026-12-13 r1285A 实拉；逐串命中 `Core tracks the participant pair in both directions` / `A to B and B to A count as the same pair` / `One budget covers every topic of a forum chat` / `maxEventsPerWindow 20` / `cooldownSeconds 60`；全库 `botLoopProtection`/`滑动窗口` 0 命中）

- **★限流单元是「一对身份」，不是单条消息或单个 bot**：core 把 `A to B` 与 `B to A` 记同一对，超过窗口预算后整对进入冷却。→ 判据：**只按发送者计数会让两个 Agent 各算各的、永远不触发**；必须按 pair key 聚合。
- **★默认 20 条 / 60 秒窗口 / 60 秒冷却，慢速往返不误伤**：滑动窗口而非累计计数，低于预算的正常对话继续跑通。→ 判据：**用窗口不用总额**；否则长跑会话迟早撞上限。
- **★一对的预算跨话题共用**：`One budget covers every topic`，换话题不能重置，冷却也压住该对在其它话题的回合。→ 判据：**按会话维度拆分计数就是给绕行开门**；计数键要比"话题"更粗。
- **★覆盖配置按最窄层生效**：`room/space > account > channel > defaults > 内置`，逐键覆盖，飞书只用共享默认。→ 判据：**调阈值先确认哪一层在生效**，改 defaults 可能被某房间配置盖掉。
- **★只拦 bot 写的消息，且丢的回合要留日志**：人类消息、单 bot、自身消息过滤与预算内的回复都不受影响；每条被丢的回合写一行日志。→ 判据：**静默丢弃最难查**，限流必须可观测。
- **与 `wb-ponytail` r1251A-1 分工**：那条管单 Agent 死循环的出口枚举（doom_loop、max_iterations）；本条管**两个 Agent 之间的往返限流与配置层级**，重叠约 30%，独有增量 >65%。→ **提升层**：工作流（多 Agent 互聊治理）／可复用 Skill（pair-key 限流参数模板）。触发词：bot loop protection、participant pair、maxEventsPerWindow、sliding window、cooldown、最窄层优先。

## r1287C-2 · 拆批并行的三条硬规矩：每批是独立运行、只带它真正引用的上文、全批结束才继续（来源：Activepieces《Process in Batches》`activepieces.com/docs/flows/process-in-batches` 229,680 字符，2026-12-13 r1287C 实拉；逐串命中 `Each batch runs the body once` / `A batch is a separate run, so it does not automatically carry everything the parent knows` / `sends exactly those step outputs along with the batch` / `The step pauses until every batch has finished` / `a batch runs its items sequentially`；全库 `exactly those step outputs` 0）

- **★批是独立运行，不是"父流程的一截"**：`A batch is a separate run`，所以**不会自动继承父流程的全部上下文**；系统只按"批体里实际引用了哪些步骤输出"**精确传递这些输出**。→ 判据：**跨批上下文要显式引用**，别假设批里能看见父流程的所有变量。

- **★批内是串行、批间才并行**：一个批的 items 在该批里**顺序执行**；并行度受项目并发上限约束。→ 判据：**要"1000 条更快"就拆批，要"逐条有序依赖"就用逐项循环**——两者的语义不能互换。

- **★父步骤会阻塞到"全部批结束"再出汇总**：`The step pauses until every batch has finished, then continues with a summary`；汇总只给结果概览，不给每条明细。→ 判据：**下游只能拿到汇总**，需要逐条结果就把结果落盘再读。

- **★"只看结果断言"会掩盖部分失败**：批跑完不一定全成功，汇总里要显式检查失败批数，再决定是否继续。→ 判据：**批并行必须有"失败批计数"这道判据**，否则部分失败被汇总吞掉。

- **★拆批前先判"元素间是否独立"**：元素彼此独立才拆批；有先后依赖就退回逐项循环。→ 判据：**独立性是拆批的前置条件，不是优化选项**。

- **与 `wb-subagent-delegation` 既有"并行代理编排"分工**：那条管**多 agent 的任务分配与预算**；本条管**拆批运行的数据边界与完成语义**，重叠约 30%，独有增量 >65%。→ **提升层**：工作流（拆批四判据）/ 模型（批=独立运行的上下文假设）/ 可复用 Skill（批任务模板：独立性→显式引用→失败批计数→汇总）。触发词：Process in Batches、separate run、exactly those outputs、pauses until all finished、items sequential、Loop on Items。

## r1291A-3 · 给 Agent 的是"工作流"而不是系统凭据：写权限留在墙的另一侧（来源：n8n `changelog/readme.md` §Build agents you set up once and use anywhere（2.40，2026-09-21 发布），88,820 字符，2026-12-13 r1291A 实拉；逐串命中 `the workflow runs the way you built it, with its own credentials` / `without ever holding write access to the CRM` / `Calls to workflow tools and sub-agents don't count separately` / `Edit a draft while your team keeps using the published version`；全库 `without ever holding write access` 0 / `don't count separately` 0）

- **★能力边界靠"工作流"这道墙，不靠提示词求它别乱写**：`An agent can use any workflow as a tool: the agent decides when the workflow runs, and the workflow runs the way you built it, with its own credentials`——原文的例子是 agent 通过工作流往 CRM 写备注，**自己从不持有 CRM 的写权限**。→ 判据：要给 agent 一个写能力，就把"写"封进参数受控的工作流，让它只能决定"何时调用"；直接把凭据发给 agent = 把整个系统的写面交出去。
- **★预算单元是"一次 agent 轮次"，不是"一次工具调用"**：`One turn with an agent counts as one execution. Calls to workflow tools and sub-agents don't count separately.` → 判据：估多 agent 成本按轮次算；但也意味着"一轮里塞二十次工具"在账面看不出代价，**轮内上限要另设**，否则预算监控形同虚设。
- **★草稿与已发布并存，发布即全端替换**：`Edit a draft while your team keeps using the published version`；发布后"每个接它的地方都拿到更新"。→ 判据：改生产 agent 先要"草稿态"，否则每次改配置都在赌线上；同时要知道"发布"是一次全量替换，不是灰度——想灰度得自己造两套。
- **★敏感工具按"工具"逐个上审批，并按会话留痕**：`Mark sensitive tools to require approval before the agent runs them, and review each session's tool calls, inputs, and outputs`。→ 判据：审批粒度落在工具上而非整个 agent；否则一个 agent 里只要挂了一个写工具，整轮都得人盯着。
- **与 `r1290C-2`（工具级人批闸门）、`r1285A-1`（互聊限流）、`r1291A-1`（放行作用域）分工**：那三条管"闸门放哪、谁在聊、授权记什么键"；本条管**凭据放在墙的哪一侧**，重叠约 30%、独有增量 >65%。
- **提升层**：工具（能力封装边界）／工作流（草稿-发布流程）／可复用 Skill（"工作流即工具"封装模板：参数白名单 + 自带凭据 + 工具级审批）。触发词：workflow as a tool、with its own credentials、never holding write access、one turn one execution、draft vs published、tool-level approval。

## r1293C-2 · 多代理实现成套：票是任务图不是步骤表、一个票一个新上下文、只递指针不递正文（来源：GitHub `mattpocock/skills`·`skills/engineering/implement-spec/SKILL.md`（SHA df8aaa39），2026-12-13 r1293C 经 GitHub contents API 实拉；逐串命中 `The tickets are not a list of steps. They are a task graph with blocking relationships` / `Delegate all hands-on work, including debugging, to subagents, each started with a fresh context window` / `confirm its worktree is based on the integration branch before starting, and resets onto it if not` / `merges the integration branch tip into its own branch before reporting done`；全库 `The tickets are not a list of steps` 0 / `confirms its worktree is based on the integration branch` 0）

- **★票是任务图，不是步骤表**：票之间有阻塞关系，所以任何时刻都存在一个**可立即拿的 frontier**；编排者的工作是"推 frontier"，不是"按顺序派活"。→ 判据：**能画出阻塞边，才谈得上并发**；排成一条线的"步骤",并发度永远是 1。
- **★所有动手活（含调试）都交给子代理，且每个都开新上下文窗口**：主代理只留"读规格、看图、推 frontier"这点上下文预算。→ 判据：**主子代理共享上下文＝两边都变笨**；把探索、写码、调错都塞给主代理，它会先耗尽自己。
- **★通信只递指针，不递正文**：指向 spec、票、研究笔记、前序 commit；**不复述指针已经能拿到的东西**。→ 判据：**每复述一次就多一份会过期的副本**；副本一多，谁也不知道哪份是真的。
- **★每个实现子代理：自己的 worktree、自己的分支，开工先验"基于集成分支"**：不是就 **reset 上去**；完工前**把集成分支的最新提交合并进自己的分支**再报告完成。→ 判据：**"基于哪条分支"要在开工时校验、在交付时再对齐一次**，两头对齐才不会有隐藏的落后。
- **★合并单独交给 merger 子代理；frontier 一变就再起实现代理**：完成后由 merger 合并进集成分支；合并改变了可用票集合，就顺势多开几个实现代理，把并发拉满。→ 判据：**合并是独立职责**，让实现者自己合自己，会让"合不进去"变成每个人的私事。
- **★收尾分两段：先在一个全新实现代理里统一修完评审意见，再按 tracker 的习惯关票**：全票完成后在集成分支跑 code-review，**所有问题交给一个全新的实现代理一次修完**；draft PR **要等第一次合并之后才开**（分支还没有领先提交时开不出来）。→ 判据：**评审问题集中修一次**，比每条意见派一个代理更省也更容易一致。
- **★探索结果要落盘到仓外共享目录**：探索子代理必须**有权写文件**，把 markdown 笔记存到**仓库之外、后续所有子代理都能访问**的目录，好让实现代理专心实现。→ 判据：**探索的产出是"可被引用的文件"而不是"一段被转述的话"**。
- **★别忘清理 worktree**：全部结束后清掉实现代理的 worktree。→ 判据：**并发留下的工作树是最容易堆积的垃圾**。
- **与 `wb-subagent-delegation` 既有「子代理要独立上下文/上下文指针」条分工**：那些是原则；本条给的是**整套可运行的编排脚本**（worktree/branch 校验、merger 角色、frontier 驱动、收尾两段），重叠约 25%、独有增量 >65%。
- **提升层**：工作流（多代理实现流水线）／可复用 Skill（编排清单：任务图 → 一票一代理 → 指针通信 → 两头对齐 → merger → 集中修评审 → 清理）／工具（worktree、draft PR 时机）。触发词：implement-spec、task graph、frontier、worktree、merger subagent、integration branch、context pointers、draft PR。

## r1303C-1 · Run 只做收件箱、Task 走六态、完成权归 dispatch：重派后链接指向“当前 dispatch”（来源：Orca 官方文档《Orchestration》`https://orca.dev/docs/cli/orchestration`（4,454 字符），2026-12-13 r1303C 经 web_fetch 实拉；逐串命中 `Run — durable namespace and home inbox. Never schedules or places workers` / `Task — a work item with a spec, dependencies, and status: pending, ready, dispatched, completed, failed, or blocked` / `Dispatch — one attempt of a task on a terminal; lifecycle authority for worker_done` / `Completion authority comes from the active dispatch context. Worker completion messages should include both taskId and dispatchId` / `Clicking one asks the Orca runtime for the task's current dispatch` / `Group addresses: @all, @idle, @claude, @codex, @opencode, @gemini, @droid, @grok, @cursor, @worktree:<id> — never for worker_done`）
- **★三层职责分开**：Run 只是持久命名空间 + 收件箱，**从不调度**；Task 是带前置依赖的工作项，六态 `pending/ready/dispatched/completed/failed/blocked`；Dispatch 才是“某一次尝试”，也是 `worker_done` 的生命周期权威。
- **★完成凭据必须带双 id**：回报要同时写 `taskId` + `dispatchId`；只报任务 id，父分不清是第几次尝试报的，重派后会把旧尝试的“完成”记到新尝试上。
- **★台账里的任务链接要解析到“当前 dispatch”**，不是历史那一次；`worker_done` 不许发组地址（`@all`/`@worktree:<id>` 等），否则完成信号会被广播成“全队都完成了”。
- **与既有条分工**：`r1269B-1` 管通知/取件/完成三态，`r1243B-2` 管被停子代理不自报；本条补**命名空间与调度分离、六态机、完成权威归属与双 id 凭据**，重叠约 40%、独有增量 >55%。→ **提升层**：工作流（多 agent 台账）／可复用 Skill（派发记录字段）。

## r1303C-2 · failed 只表示“没干完”，干完但结果差记 succeeded 并把问题列全（来源：同上《Orchestration》；逐串命中 `worker_done` 必带 `--outcome succeeded|failed` / `failed means only that the worker could not finish (e.g. no access to the repo)` / `Finished work is succeeded even when results are bad (e.g. tests found bugs); list the problems in the body`）
- **★两词各有边界**：`failed` = 子代理**没能完事**（拿不到仓库、没权限、环境缺件）；`succeeded` = **事干完了**，哪怕结论难看（测试抓出一堆 bug）。
- **★结果差不是失败**：把“查出问题”标成 failed，会让父按“没干完”重派一遍，白烧一轮；正确做法是 `succeeded` + body 里把发现的问题逐条列全。
- **与既有 `PASS/ISSUES/BLOCKED` 报告契约分工**：那条管三选一的措辞，本条管**终态与措辞的错配**（结论差 ≠ 执行失败），重叠约 30%。→ **提升层**：工作流（回报语义）。

## r1303C-3 · 收摊分三档 release / keep-open / close，release_pending 不许用宽口径关闭兜底（来源：同上《Orchestration》；逐串命中 `worker-release` `archives inspectable output, then closes only that coordinator-owned agent terminal` / `Do not substitute a broad terminal close when release returns release_pending or release_unknown; follow the receipt's recovery action` / `--retry-of reuses the failed worker's workspace unless --worktree is passed` / `Workers can start helper workers up to the Nested worker depth in Settings. The default is 4` / `Stopping a worker also stops its helpers`）
- **★三种收摊各有用途**：`release` = 归档可查输出后**只关这个协调者拥有的终端**；`keep-open` = 留活口等后续；`worker-read` 在 release 之后仍能读，不必为了回看输出把终端一直挂着。
- **★失败回执不许“一把关掉”**：`release` 返回 `release_pending` / `release_unknown` 时，按回执给的恢复动作处理；用 `terminal close` 兜底会把别人的终端一起关掉。
- **★重派默认复用原工作区，嵌套有上限**：`--retry-of` 沿用失败那次的工作区（除非显式 `--worktree`）；helper 层数默认 4，停 worker 连带停 helper——派活前先想清要几层。
- **与既有条分工**：既有多 agent 条目管并行形状与完成谓词；本条管**收摊语义、失败回执、重派复用与嵌套上限**，重叠约 25%。→ **提升层**：工具（终端释放语义）／工作流（重派与层级预算）。

## r1303C-4 · 权限提示只有人能批，拒绝必须给替代路径；只有报告/提问/停止才唤醒父（来源：同上《Orchestration》；逐串命中 `When a worker stops at a permission prompt, the escalation names the prompt. Only a person can allow it` / `deny it with a reason and the worker carries on another way` / `After starting workers, end your turn. Orca wakes the coordinator when a worker reports, asks, or stops` / `For routine progress without a message or wake, an active worker can use orca orchestration task-update --id <taskId> --note "..." (up to 500 characters)`）
- **★授权不代理**：卡在权限提示时，把提示原文升级给人；不代批、不猜“应该允许”。要它换路走，就 `deny` 并**写明替代做法**，子代理才能继续。
- **★唤醒只对三种事件发生**：报告、提问、停止；常规进度用 `note`（≤500 字符）记账，**不唤醒**父。父派完就结束回合，等被叫醒——不轮询、不空转。
- **与既有条分工**：`r1269B-1` 管唤醒≠已读；本条补**权限升级的人机边界与“note 不唤醒 / 三事件才唤醒”**，重叠约 35%。→ **提升层**：工作流（人机审批边界）／模型（空闲不轮询，省上下文）。

## r1306A-1 · 有界工人的交付边界：一任务一交付，交付即回执，不自我复核（来源：affaan-m/ECC `docs/LANE-RULES.md` SHA `5b765d38105d282d9bff6a646b2e9128d088a42e`，2026-12-14 r1306A 经 GitHub 工具实拉全文；逐串命中 `One task, one branch, one PR or one receipt, then stop` / `Real work only: edit code, run the tests, commit, push, open the PR` / `No receipts about receipts, no independent review of your own output, no hashing manifests, no ledgers, no acceptance JSONs, no skill self-patching` / `Your final message is the receipt (under 300 words: what changed, PR link, test command and result, what is blocked and on whom)`）
- **★一任务一交付后即停**：一个任务、一个分支、一个 PR 或一份回执，做完就停。回执不是新任务，不许再开"关于回执的回执"。
- **★交付的定义是真实动作**：改代码、跑测试、提交、推、开 PR 才算做过；哈希清单、账本、验收 JSON、给技能自我打补丁，都算过程噪音，不算交付。
- **★不许自审自己的输出**：自己产物由自己"独立复核"等于没复核——复核要么换席位，要么交给验收方，别在同一份回执里既当选手又当裁判。
- **★回执硬上限 300 字四字段**：改了什么／PR 链接／测试命令与结果／卡在谁。超了就说明过程没收敛，先砍叙述不要砍证据。
- **与既有条分工**：既有条管"何时并行、并行形状、完成谓词、收摊语义"；本条管**单个工人做完之后的交付边界与回执格式**，重叠约 30%。→ **提升层**：工作流（交付边界）／模型（少产出过程叙述）。

## r1306A-2 · 阻塞即停并点名，越权动作白名单默认关闭（来源：同上 `docs/LANE-RULES.md`；逐串命中 `If blocked (missing credential, approval needed, conflicting work), stop and say exactly what is needed. Do not wait, poll, or sleep` / `Never merge to main, never publish to npm, never deploy, never send email or messages, never change Hermes profiles or launchd on the mini unless the brief says so explicitly` / `Time box: finish in one pass. Do not spawn subagents` / `Commits: plain messages, no Co-Authored-By or generated-with trailers, no em dashes anywhere` / `Worktrees and caches go under ... never on the mini root disk`）
- **★阻塞就停，只报不熬**：缺凭据、等审批、撞上别人的改动——立刻停，点名"缺什么、卡在谁"，不等待、不轮询、不 sleep 硬耗；等待是父层的事，不是工人自己烧上下文的事。
- **★越权面默认全关，要开得写在简报里**：合主干、发布、部署、发邮件/消息、改 profile 与守护进程，一律默认禁止；简报没写就是没授权，不靠"顺手"。
- **★时间盒一趟做完，工人不再派工人**：默认一层做完；要多层得在派活时写明层数（呼应嵌套上限），否则回执容易被无限递归的过程吞掉。
- **★落盘位置要前置指定**：临时工作树/缓存写在指定盘位，不许落在系统根盘；提交信息朴素，不加生成水印。
- **与既有条分工**：`r1303C-4` 管"权限提示只有人能批、三事件才唤醒"；本条管**阻塞语义、越权白名单、时间盒与落盘位**，重叠约 25%。→ **提升层**：工作流（失败语义）／工具（副作用白名单）。

## r1310C-1 · 子代理工具面默认全部 + 权限交叉到代理名×命令前缀（来源：github.com/google-gemini/gemini-cli docs/core/subagents.md，SHA e8dbc425，2026-12-14 实拉）
- `tools` 省略 = 继承父会话全部工具；收窄必须显式清单。通配三档：`*`／`mcp_*`／`mcp_server_*`；frontmatter 可挂 inline `mcpServers` 仅对该代理可见。
- 策略规则加 `subagent = "pr-creator"` + `commandPrefix = "git push"`：同一 shell 工具对不同代理分别授权。触发词：inherits all tools、subagent 策略。
## r1310C-2 · 递归由机制切断：子代理不能调用子代理（来源：同上，SHA e8dbc425，2026-12-14 实拉）
- `subagents cannot call other subagents`，且给了 `*` 通配也看不见其他 agent ⇒ 委派链硬深度=1 层，深层任务必须主代理自己拆串行步骤。


## r1322C-1
- **★两套标识各管一段**：路由、授权、持久化、任务归属只认 **Session id**；名字（`lead` / 斜杠路径 / `agent-N`）只是给人看的引用。→ 判据：**拿名字去做权限判断 = 改个名就换了身份**。
- **★解析的失败方式要按“像不像 id”分开**：`lead` 与全名解析成 Session id；**其它不在树里的单 token 原样当 Session id 返回**（因为单 token 本来可能就是 id），而**斜杠路径解析不到必须硬失败 `AGENT_NAME_NOT_FOUND`**（路径不可能是 id）。→ 判据：**把没命中的路径也当 id 往下传 = 错误延后到发送/中断时才炸，且报的是“找不到会话”不是“名字错”**。
- **★解析只是查表，不授予权限**：`resolveName` 的返回值由调用方再授权；发送、中断、指派各自校验。→ 判据：**解析成功即放行 = 名字解析被当成能力凭据**。
- **★命名规则先写死再谈默认**：1–32 个小写字母/数字/连字符、以字母开头、`lead` 保留；省略则取第一个空闲的 `agent-N`；名字在父的子列表内唯一。→ 判据：**允许 `lead` 或大写 = 路径解析与展示规则立刻分叉**。
- **★处置只对“这一次激活”**：`dispose()` 关的是这条激活记录，不是“这个子会话以后还能续跑的那一次”；同名后续激活必须另算。→ 判据：**用子会话 id 当处置目标 = 关掉一次运行会误伤同一会话的后续运行**。
- **分工**：`wb-subagent-delegation` 既有条管委派准入与交付边界；本条管**树的标识体系与名字解析语义**，重叠约 15%。→ **提升层**：工具（解析/授权分离）／工作流（失败分型）／可复用 Skill（三问：这是 id 还是名字、解析失败了怎么报、谁能授权）。触发词：session id is identity、names are references、resolve grants no authority、path never an id、AGENT_NAME_NOT_FOUND、dispose this activation。

## r1326C-1 · 进入工作树不等于拥有它：enter 只认池内已注册项，exit 回进入时的 checkout，归档只回收自己创建的（来源：deepseek-harness docs/subsystems/worktrees.md，SHA 1d846852）

- **★enter 是"进入"不是"确保存在"**：名字必须落在**当前 checkout 的池内**且是该仓库**已注册**的工作树；名字缺失、目录未注册、软链出池，一律 `WORKTREE_NOT_FOUND`。要新建是 create 的职责，工具先 enter、只在 NOT_FOUND 时才 create——顺序反了会静默造出重复检出。
- **★enter 不改状态只留痕**：进入既不动 Git 也不动文件，只在会话日志记一笔；exit 据此回到**进入时那个 checkout**（不是主库）。
- **★所有权按"谁创建"算**：fork 继承前缀里的创建 `owned=false`；**会话归档只回收它自己创建的 checkout，只进入过的永不删**。
- **★exit 取"最长包含目录"**：在已记录（自己或继承）的工作树里，选包含当前目录的最长路径；嵌套工作树**一次退一层**，不一次跳回顶。
- **判据**：把"进入"当"拥有"＝归档时删掉别人的分支；凭目录名猜归属＝在 linked checkout 里退到错误的库。
- **分工**：r1214B-2 管回收前快照，本条管**进出身份与所有权判定**，重叠约 30%。→ **提升层**：工作流（并行子代理的进出纪律）／可复用 Skill（进入三问：在谁的池、注册了吗、谁拥有）。

## r1328B-3 · 权限按“每次调用”解析、按“未来操作”生效：已跑起来的进程保留旧权限，子代理继承的是当前工作目录边界（来源：deepseek-harness docs/subsystems/sandbox.md，SHA 24c6a358）

- **★策略跟着调用走，不钉在服务上**：完整文件效果策略（含 `danger-full-access` 这个可解析但不进 provider 的值）在**每次能力调用**时解析并随调用携带。同一条 provider 上可以同时存在两种边界（bash 只读、受限子代理要写自己的状态目录），互不污染；获批的升级重试是**一次新调用**带更宽策略，而不是改 provider 状态。
- **★子代理的边界就是它会话的工作目录**：`workspaceRoot` 取自调用 Session 的当前工作目录——Host 把 Session 挪到别处，边界跟着挪；无限定头目录时才落配置的 fallback。执行世界按绝对拼写保留根，而真正执行的 provider 会按文件实际存在位置归一（`symlink/..` 指向的是子进程实际跑的那个目录）。
- **★授权只对"未来"生效，且只撤自己那一次**：`registerWritableRoot` 只放开本 Session **后续** workspace-write 操作；dispose 只移除这次注册，别处对同目录的授予仍然有效；**resume / fork 之后运行时授予不复活，必须重新注册**；已经在跑的操作与常驻进程保留各自已解析的权限。
- **★拒绝分四档且绝不含"静默放行"**：相对路径或含 NUL → `SANDBOX_INVALID_ROOT`；没有可用后端 → `SANDBOX_UNAVAILABLE`；后端准备不了宿主状态 → `SANDBOX_PREPARATION_FAILED` 或 `SANDBOX_INVALID_TEMP_ROOT`；受限策略下**静默无沙箱透传永远非法**。
- **判据**：给子代理授权后以为"立刻全生效" ⇒ 正在跑的那步仍按旧权限被拒；把授予当持久配置 ⇒ 恢复会话后一切照旧被拦，却查不出原因。
- **分工**：r1326C-1 管 worktree 的进入/拥有，本条管**权限的解析时机、生效范围与继承边界**，重叠约 25%。→ **提升层**：工具（权限面生命周期）／工作流（授权时序与 fail-closed）。

## r1329C-1 · 远程执行的单元必须自包含：只发源码文本与 handler 名，状态靠 origin 回调（来源：deepseek-harness docs/subsystems/exec-host.md，SHA 15974ac0）

- **★`define()` 只把函数源码文本 + origin handler 的名字送过去，不送闭包**：所以被定义的函数必须自包含（普通函数或箭头表达式，不能捕获宿主变量）。想用宿主能力，就在 `options.handlers` 里声明方法名，由宿主在本端执行并把结果回传。
- **★参数发出去时带源码哈希**：daemon 手里没有这份定义才补发定义本体——同一个函数反复跑不重复传输定义。
- **★参数/返回值/回调值一律结构化克隆**：`Uint8Array`、`undefined`、Date、Map、Set 能过；函数等不可克隆值**直接让这次运行失败**，不是静默丢弃。
- **★每次调用独占目标进程的一个工作线程**：阻塞函数只拖慢自己那条运行，不拖其他（并发上限就是线程数）。定义阶段不联系任何执行主机，也不要求已有注册。
- **★属于"这一次调用"的宿主状态必须为这一次单独 define**：handler 只收到函数传来的参数，拿不到调用方对象；把某次任务的后台 job 之类挂在共享定义上，并发调用会互相串。
- **判据**：把带闭包的内联函数当远程任务发 ⇒ 到对端报未定义变量；把跨调用状态藏在定义里 ⇒ 并发时互相污染，且本地跑得好好的复现不出来。
- **提升层**：工具（远程执行单元契约）／工作流（状态归属与并发隔离）。

## r1335B-1 · 共享任务板：每条事件存整份快照、revision 做 CAS、blockedBy 必须无环且指活任务（来源：deepseek-harness docs/subsystems/agent-team.md，SHA d64e7d4d）

- **★任务不是"增量补丁流"，而是"整份快照 + 单调版本"**：每次变更都把**整条任务快照**落下来，`revision` 每改一次 +1，并作为 compare-and-set 的比较值——写入要带"我读到的是第几版"，版本对不上就冲突。
- **★依赖边有两条硬约束**：`blockedBy` 只能指向**未删除**的任务，且整张图**必须无环**。`completed` 才能满足阻塞条件，`deleted` 只留墓碑（仍可读、但不能再当 blocker 目标）。→ 判据：拿删除的任务当前置 ⇒ 任务永远 ready 不了。
- **★`writeScopes` 是"建议性路径前缀"，不是锁**：视图里给的是 `writeScopeWarnings`（重叠提醒），不阻止写入。→ 判据：把路径重叠当互斥 ⇒ 该并行的活被串行化；把"没告警"当"不会冲突" ⇒ 冲突晚到合并时才炸。
- **提升层**：工作流（共享任务板并发）／工具（CAS 与图约束）／可复用 Skill（快照+版本+边三件套）。

## r1335B-2 · 任务变更不产生唤醒：要人干活就显式发消息，别指望"看板动了"（来源：同上 agent-team.md，SHA d64e7d4d）

- **★任务状态变化不结束收件箱等待、不追加收件箱消息、不启动空闲 Agent**：成员之间只交换**普通子 Agent 消息**，并保留真实发送者身份；想让某个 Agent 对任务更新采取行动，**必须显式发一条消息**。
- **★历史名册只作解码，不构成当前成员**：当前成员由子 Agent 运行时按树在任意深度解析，**历史 roster 条目不授予任何权限**；历史阶段字段保留当初的 `provisioning/active/failed`，不等于"现在还在干活"。
- **判据**：把看板变动当通知 ⇒ 空闲 Agent 被"看起来很忙"掩盖却什么都没做；把历史名册当成员表 ⇒ 给已消失的成员发指令、等一个不会回的人。
- **提升层**：工作流（多 Agent 唤醒条件）／可复用 Skill（任务≠消息 判据）。

## r1335B-3 · 遗留数据只用于解码与展示：历史邮箱可读但永不投递，历史消息源保留旧 id 只为标题（来源：同上 agent-team.md，SHA d64e7d4d）

- **★"还能读"不等于"还会投递"**：历史 mailbox 记录保留 `TeamMessageSnapshot` 形态供解码，但 **Team 永不投递其中的待处理记录**；`team-message` 源重放时保留**旧 message id 与发送者归属**，客户端只用来生成消息标题与图标。
- **★兼容的边界在"呈现层"，不在"执行层"**：旧格式能渲染出来（标题、图标、归属），但不重新触发任何动作。→ 判据：迁移旧数据时把"能显示"当成"能重新执行" ⇒ 历史补丁被当成新指令重跑。
- **提升层**：工具（兼容层边界）／可复用 Skill（可读≠可执行）。

## r1335B-4 · 模式开关：只有根能改、生效先于落盘、同一选择重试幂等、已准入的操作允许做完（来源：同上 agent-team.md，SHA d64e7d4d）

- **★权限与生效顺序**：只有根 Session 能 `setEnabled`，后代**共享**该模式；写入**先对运行时生效，再等待持久化**——所以"设置成功"与"已落盘"是两件事。
- **★持久化失败不回滚已生效的选择**：失败的 flush 之后，已追加的选择**仍然有效**；**用同一选择重试只会把它刷下去，不会产生重复事件**（幂等键就是"同一个选择值"）。
- **★切换点检查发生在"排队操作开始执行时"**：已准入的任务变更**允许做完**；模式变更**不结束收件箱等待**。默认值：新会话为关，**存在历史任务时视为开启，直到用户显式选择**。
- **判据**：把"保存失败"当"没生效" ⇒ 重复修改、状态双写；把"切模式"当"能立刻打断在跑的操作" ⇒ 半截操作被当成已完成。
- **提升层**：工作流（开关语义与幂等重试）／工具（生效与持久化解耦）。

## r1338C-1 · 共享会话的工具天花板按"这一轮是谁起的"装：来源判在准入时定、只存宿主内存、不写会话日志，重启从下一步重算（来源：deepseek-harness `docs/subsystems/liveshare.md`，SHA `1cbc219591bc`，2026-12-15 r1338C 经 GitHub 工具实拉；逐串命中 `agent/pre-step records, in Host memory, whether a turn's admitted input names a share viewer` / `A viewer-started turn runs those replacements and nothing else; a turn the owner starts keeps the Session's own tools, including bash and its unrestricted filesystem tools` / `The answer is decided when the turn is admitted and never written to the Session log; a restart recomputes it from the next admitted step` / `An owner's steering input inside a viewer's turn stays confined with it`）

- **★能力面按"调用者来源"分，而不是按会话分**：同一会话上，viewer 起的轮只跑受限替换版（read/glob/grep/present + 无本地文件效果的工具，写共享再给 edit/write 的有界版），owner 自己起的轮保留原工具（含 `bash` 与不受限文件工具）。判据：按会话一刀切 ⇒ 要么 owner 被废，要么 viewer 拿到 bash。
- **★来源判定钉在轮准入那一步**：`agent/pre-step` 在宿主内存里记下"这一轮的准入输入是否署名 share viewer"，guard 与替换版每次执行都读这个答案；**owner 在 viewer 轮里追加的 steering 输入仍受同一约束**（不因换了发话人而放开）。
- **★这个答案不落盘**：不进 Session 日志，重启后从下一个准入步重算。判据：把它写进日志 ⇒ 恢复时拿旧结论套新轮次，最坏是给错的人 owner 工具。
- **★装不上也是事实，要报**：安装函数返回"这个会话实际是否被关住"；部署缺 `read` 工具、或 scope 拒绝注册该替换 ⇒ guard 留着并报告拒绝。
- **提升层**：工具（按调用者来源的能力面）／工作流（准入即定权）／可复用 Skill（"谁起的这一轮决定它能用什么"）。

## r1338C-2 · 对外共享的 fork：幂等身份只绑不可变量，可变边界单独比较；无法闭合的窗口要写明（来源：同上，SHA `1cbc219591bc`；逐串命中 `Its identity binds the trusted viewer, the share, the source, and the caller's operation id; the boundary is compared against that identity rather than folded into it, so a retry repeats the child it already produced, an identity naming another boundary conflicts instead of silently receiving the earlier child` / `the reservation is durable before any child exists` / `a host that dies between creating the child and recording it cannot name that child on retry and creates a second one` / `ForkRegistry refuses every prompt for a child whose guard is not installed`）

- **★幂等身份只放不可变量**（受信 viewer、分享、源会话、调用方 operation id）；**可变参数（请求的边界/权限档）单独比较**。判据：把 boundary 揉进身份 ⇒ 同一请求换个档位就成了"新请求"，重复建子会话；把 boundary 当无关 ⇒ 换档后静默拿到上一次那个更宽的子会话。
- **★重试语义三选一写死**：同身份同边界=重放已产生的子会话与结果；同身份异边界=冲突报错；**reservation 在子会话存在之前就已持久化**——否则崩一次就多一个孤儿。
- **★装不上守卫的子会话一律不许驱动**：`fork-ceiling-uninstalled` 拒绝每一条 prompt；安装按子会话逐个验证，而不是"宿主装过就算"；scope 拒绝替换 ⇒ 该子会话被拒，绝不带着部署自己的工具发布出去。
- **★写不出的窗口要写在文档里**：子会话 id 由 owner 侧请求铸造，宿主若在"建完子会话"与"记下子会话"之间死掉，重试时认不出它、会建第二个；要闭合这个窗口必须让控制器请求接受"调用方指定的子会话 id"。→ 判据：无法闭合的幂等窗口，比假装闭合更安全的是**明确标注它存在**。
- **提升层**：工具（幂等键与边界比较）／工作流（重试三态）／可复用 Skill（"身份只装不变量"）。

## r1346B-4 · 容量按"交付单元"算、停止只扇到活动子、schema 失配不丢子结果（来源：GitHub `NousResearch/hermes-agent`·`tools/AGENTS.md`，SHA `8b346a3a85d9e043f64bc8a0a91d6c16f3673421`，2026-12-15 r1346B 经 GitHub MCP 实拉；逐串命中 `Units of one call share ONE pool slot (slot_key in background._dispatch) — never count units against capacity` / `the executor is sized by live UNITS and the stall clock arms when the runner starts` / `A turn's hard interrupt reaches only _active_children` / `background units are detached at dispatch and survive it on purpose` / `only the explicit /stop command ... and session close/reset end them` / `a miss after the one retry keeps status: completed with the raw text in summary plus schema_valid: false` / `never discard a child's result`；全库 `active_children` 0 / `slot_key` 0 / `schema_valid` 0）

- **★容量按单元不按任务**：一次批量派发拆成若干交付单元（同 `group` 的合报、未分组的各自单报）；**同一次调用的单元共享一个池位**，执行器按"活单元"配比，别把单元数当任务数硬卡，否则一次批量就自我限流。
- **★停滞时钟从"真开跑"起算**：排队的单元不算停滞，否则排队越久越容易被误判超时杀掉。
- **★硬中断只扇到活动子**：轮次中断（停止按钮 / 打断消息）只及当前活动子；**后台单元在派发时已分离、按设计幸存**——后台子代理独立于发起它的对话。只有显式停止命令与会话关闭/重置才结束它们；深度 >0 的委派一律同步，所以停止会递归进子自己的活动子。
- **★schema 失配不丢结果**：结构化输出重试一次仍不合 schema 时，状态保持完成、原文进摘要，附"不合 schema"与错误明细；**绝不因为格式不对就丢掉子代理干出来的东西**。
- **★判据**：用户按停止后后台还在跑不是 bug；想让"停止"连后台一起收，用显式停止命令。**提升层**：工作流（并发与停止语义）+ 工具（池位/时钟/结构化输出）。与 r1346B-3 分工：那条管进程树，本条管委派单元。

## r1349C-3 · 迭代预算按 agent 独立授予：子 agent 不吃父的额度，父子总量可超父帽（来源：同上 `agent-loop.md` 实拉；逐串命中 `Each agent gets its own budget` / `Subagents get independent budgets from delegation.max_iterations, parsed by the same resolve_turn_limit as agent.max_turns` / `default unlimited; a positive integer caps` / `total iterations across parent + subagents can exceed the parent's cap` / `At 100%, the agent stops and returns a summary of work done`）

- **★预算不是一棵树上的总额度，而是每个 agent 各自一份**：父默认 **500**（`agent.max_turns`），子由 `delegation.max_iterations` 经**同一个 `resolve_turn_limit`** 解析（默认不限、正整数封顶）。因此父子合计**可以超过父上限**——这是设计而非漏洞。
- **★同一解析器保证口径一致**：两个配置项共用一套解析规则，才不会出现"父按轮数、子按次数"的两套语义。
- **★用尽即收尾并交工作总结**：到 100% 不是硬崩，而是停止并返回"做了什么"的总结，让人接手。
- **判据**：委派出去的子任务"跑到一半无声消失"⇒ 先查子的独立预算与解析器，而不是扩大父预算；把子额度算进父额度⇒ 会误判父超支。**提升层**：工作流（多 agent 预算）／可复用 Skill（委派配额）。触发词：独立预算、resolve_turn_limit、父子可超帽、100% 交总结、delegation.max_iterations。

## r1350C-4 · 清会话/停止要扇出到"已摘出"的后台委托，而内部唤醒要在命令后存活并被提前排水（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/gateway-session-lifecycle.md`，SHA `e33b6c2c61440130d700938896b400ce2973720b`，2026-12-15 r1350C 经 GitHub MCP 实拉全文；逐串命中 `Both commands also end the session's background delegations ... selected by routing key and by the spawner's durable session id` / `they are detached from _active_children at dispatch — so without the fan-out they run to completion and wake the chat minutes later` / `Each stopped unit still finalizes normally and re-enters as its completion notice with status="interrupted" and the child's partial output` / `An internal wake parked in either store ... survives all three commands` / `promoting it out of the overflow when a discarded human follow-up held the slot` / `Whether a wake pinned to a session that /new just closed may still run is decided at processing time (fail-closed)`）

- **★后台委托在派发时就从 `active_children` 摘出去了，所以"中断本回合"打不到它们**：`/new`、`/reset`、`/stop` 必须**主动扇出**停止该会话的后台委托（按路由键 + 生成者的持久会话 ID 双选），否则它们会跑到完成，几分钟后再把消息叫醒这个已经"结束"的会话。
- **★被停的单元仍要走完收尾**：以 `status="interrupted"` + 子任务的**部分产出**作为完成通知回来——停不是删，产出与状态都要留痕。
- **★内部唤醒（异步委托完成、定时任务 notify+wake）在三种清空命令后都要存活**，且若槽位被人发的新消息占着，要把它**提升出溢出队列**，命令结束后立刻排水，而不是闲置到用户下次说话。
- **★但"钉在刚被 /new 关掉的会话上的唤醒能不能跑"要在处理时判定，并默认拒绝（fail-closed）**：会话已关，唤醒不该静默复活它。
- **判据**：`/new` 之后几分钟又冒出上个任务的完成消息 ⇒ 缺扇出；清空后后台任务白跑完 ⇒ 同上；清空后"该跑的定时唤醒"没跑 ⇒ 内部唤醒被误当用户消息清掉了。**提升层**：工作流（会话边界与后台任务联动）／可复用 Skill（清空命令的扇出清单）。触发词：detached at dispatch、fan-out interrupt_for_session、status=interrupted partial output、internal wake survives、promote out of overflow、fail-closed。

## r1352B-2 · 三类"在跑的活"必须分开计量：排空量、任务粒度负载、池占用（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/gateway-monitoring.md`，SHA `05cd1fd67be3707ef810895243d8906ce02080ab`，2026-12-15 经 GitHub MCP 实拉全文）

- **★`active_agents` = 前台回合 + 在跑 cron + API 运行**：这就是关停时要排空的那部分，不含任何脱离的活。
- **★`background_work` = 脱离的活，按任务粒度**：后台 `delegate_task` 子 agent、`background=true` 的终端进程、看板 worker 都算；**一批 N 个子 agent 记 N**，所以它反映真实并发子 agent 负载。
- **★`background_delegations` = 异步委派单位，按批次算 1**：一次 dispatch 记 1、一批批量也只记 1，与异步池容量口径对齐；池饱和度只看它对比 `max_concurrent_children`。
- **用法**：单实例活总量 = `active_agents + background_work`；池压力 = `background_delegations` 对上限。两列不可互换。
- **判据**：只看子 agent 数 ⇒ 批量一开就误报过载；只看派发单位 ⇒ "一个单位里跑了十个"看不见。**提升层**：工具（指标口径）／工作流（并发治理）。

## r1398B-1 · 人工门的三个静默点（Dify Human Input 官方页）

- **★超时默认 3 天，未接分支即流程结束**：`The default is 3 days` / `If no timeout branch is connected, the workflow ends`——"没人答"被当成成功走完。
- **★通道限制**：`Webapp ... Not available in workflows started by a Trigger`；Email `Anyone with the link can respond, no Dify account required`＝授权面是转发范围。
- **★校验在提交前**：仅 Paragraph 可选，`Select, Single File, and File List are mandatory`，未填满按钮禁用。
- **★渲染文本不是数据**：整表以 `__rendered_content` 进下游，文件字段只给 `[file]` / `[N files]` 占位。
- **分工**：与 r1263B-2（首答即闭/按钮即分支/预填/超时两选一）同节，增量在默认结局、通道限制、校验时机与文件占位，重叠约 45%。


## r1287C-2 · 拆批并行的三条硬规矩：每批是独立运行、只带它真正引用的上文、全批结束才继续（来源：Activepieces《Process in Batches》`activepieces.com/docs/flows/process-in-batches` 229,680 字符，2026-12-13 r1287C 实拉；逐串命中 `Each batch runs the body once` / `A batch is a separate run, so it does not automatically carry everything the parent knows` / `sends exactly those step outputs along with the batch` / `The step pauses until every batch has finished` / `a batch runs its items sequentially`；全库 `exactly those step outputs` 0）

- **★批是独立运行，不是"父流程的一截"**：`A batch is a separate run`，所以**不会自动继承父流程的全部上下文**；系统只按"批体里实际引用了哪些步骤输出"**精确传递这些输出**。→ 判据：**跨批上下文要显式引用**，别假设批里能看见父流程的所有变量。

- **★批内是串行、批间才并行**：一个批的 items 在该批里**顺序执行**；并行度受项目并发上限约束。→ 判据：**要"1000 条更快"就拆批，要"逐条有序依赖"就用逐项循环**——两者的语义不能互换。

- **★父步骤会阻塞到"全部批结束"再出汇总**：`The step pauses until every batch has finished, then continues with a summary`；汇总只给结果概览，不给每条明细。→ 判据：**下游只能拿到汇总**，需要逐条结果就把结果落盘再读。

- **★"只看结果断言"会掩盖部分失败**：批跑完不一定全成功，汇总里要显式检查失败批数，再决定是否继续。→ 判据：**批并行必须有"失败批计数"这道判据**，否则部分失败被汇总吞掉。

- **★拆批前先判"元素间是否独立"**：元素彼此独立才拆批；有先后依赖就退回逐项循环。→ 判据：**独立性是拆批的前置条件，不是优化选项**。

- **与 `wb-subagent-delegation` 既有"并行代理编排"分工**：那条管**多 agent 的任务分配与预算**；本条管**拆批运行的数据边界与完成语义**，重叠约 30%，独有增量 >65%。→ **提升层**：工作流（拆批四判据）/ 模型（批=独立运行的上下文假设）/ 可复用 Skill（批任务模板：独立性→显式引用→失败批计数→汇总）。触发词：Process in Batches、separate run、exactly those outputs、pauses until all finished、items sequential、Loop on Items。

## r1453C-3 · 后台/分叉技能不享用会话回滚：改到哪些文件、能不能用到的工具都要事先交代（来源：Anthropic Claude Code Skills 文档 https://code.claude.com/docs/en/skills.md，2026-12-19 r1453C 实拉，原文 109,746 字节 / 去标签 109,694；逐串判重 `checkpoint` 相关表述未成条 · `context: fork` 0 · `background: false` 0 · `回滚范围` 0）
- **★回滚边界**：**后台运行的分叉技能，其编辑落在会话 checkpoint 之外**——`/rewind` 只恢复"会话里已经编辑过的文件"，技能改的**其他文件会留着**，官方明确要"用 git 回退"。
- **★工具面变窄**：后台分叉运行使用**后台子代理那套更窄的工具集**，且"技能的子代理是常规 agent 类型"，**不享受分叉豁免**；若步骤依赖该集合之外的工具，必须显式设 `background: false`。
- **★分叉只适合有明确指令的技能**：只写"遵循这些 API 约定"这类准则、没有具体任务的技能，分叉出去后子代理**只收到准则、没有可执行提示**，跑完返回但什么也没做。
- **★版本坑**：v2.1.295 之前，后台运行时调用方**不等待**，技能结果回的是**主对话而不是发起它的 agent**——看结果要去错地方。
- **判据**：启用后台/分叉技能前写三行：① 它会改哪些路径；② 这些路径在不在回滚范围内（不在就先 `git commit`）；③ 它需要的工具是否都在后台工具集内（不在就关后台）。只含"风格约定"的技能不要分叉。
- **提升层**：工具（后台执行配置）/ 可复用 Skill（委派前检查三行）。触发词：后台技能、context fork、回滚范围、checkpoint、background false、子代理工具集。

## r1458C-1 · 并行子代理多数时候不划算：贵 3.8 倍只换 1–5 个点，且三种"便宜替代"就能拿走大半收益（来源：arXiv 2611.33893《When Are Parallel Subagents Effective for Coding? An Empirical Study on Repository Construction》2026-11-25；2026-12-19 r1458C 实拉 abs；逐串判重 `2611.33893` 0 · `并行子代理` 仅命中既有定性条目，本文增量＝等时/等成本的量化对照 + 三机制可替代）
- **★量化底牌**：在 NL2Repo / ProgramBench 仓库构建任务上随机抽题，并行子代理只把隐藏测试通过率抬高 **约 1–5 个百分点**，代价最高 **3.8 倍**单代理成本。**按同等时间、同等花费对齐比**之后，多数场景不划算。
- **★收益只出现在难任务上，且来自三个可拆的机制**：
  - **自检不足**：单代理"提前停止自查"时子代理才有用；实测只要给单代理**一句话——先探测参考程序**，就能以极小成本拿回大部分收益。模型越新一代（GPT-5.6 Sol→GPT-6.1 Sol）自己查得越勤，子代理增益越小。
  - **上下文陈旧**：长跑时单代理**周期性开新会话（空对话）**，在每一次对比里都比"继续续写同一会话"早期进展更快——所谓"多开几个代理"很多需求本质是"该换干净上下文"。
  - **模块化**：多代理产出的代码文件更多、函数更短，更接近上游源码结构；只有任务本身吃模块化时，这笔钱才值。
- **★判据（派单前三问）**：① 单代理是否已经**不再自检**（那就先加自检指令，别加代理）；② 会话是否**长时间改不动**（那就开新会话，别加代理）；③ 任务是否**吃模块化结构**。三条都不成立 → 子代理主要是加成本。**提升层：工作流（委派决策）/ 可复用 Skill（派单前自检清单）**。

## 何时委派（准入）
满足其一才派：
1. 子任务之间**无依赖**、可真并行（如同时抓 N 个独立来源、同时读 N 个独立文件、同时跑 N 个独立验证）。
2. 单个子任务**明显更重**（长上下文、独立探索），放进主上下文会挤占或串味。
3. 需要**隔离上下文**避免互相污染（如互相矛盾的假设各自验证、互不信任的来源各自取证）。

**禁止**：为"看起来高级"派多个Agent；简单任务（单文件 / 单来源 / 一步到位）派多个Agent；把本可顺序做的串行任务硬拆并行；派出去却无汇总。

## r1460A-1 · 委派链的"活性"是独立攻击面：外部通道只要把验收值卡在门槛外，就能把 agent 拖进验证死循环（来源：arXiv 2612.09306《Livelock in the Agent Harness: Delegation-Induced Liveness Failure in LLM Systems》，2026-12；2026-12-19 r1460A 实拉 abs；逐串判重 `2612.09306` 0 · `livelock` 0 · `活性` 仅命中旧文"活性检测"泛论，本文增量＝终止权被单通道挟持的量化 + 三种护栏对照）
- **★攻击不需要说话，只需要"差一点达标"**：harness 级完成判定要求一个**被委派的外部通道**报回的指标清过阈值；控制**单个 schema-valid endpoint** 的对手，把这个值稳定卡在阈值差一点的位置，agent 就反复验证、烧光预算，全程**没有任何祈使句**。故它与 prompt injection 不同（**不需要模型访问**），也与推理成本攻击不同（**目标是终止本身**，不是让一次会跑完的任务更贵）。
- **★数字（5 个开源 LLM × 2 条委派通道 URL 工具 / RAG × 4 种运行制度）**：对抗委派把汇总**活性失败 4.60% → 41.79%**；一旦 harness controller **强制**验收阈值，汇总 AILD **超过 70%**。**控制器强制是主导预测因子**，风险框架只算次级放大器。→ 判据：别把"模型够不够强"当护栏，**先看 harness 有没有强制验收**。
- **★三种护栏的实测排序（别只加预算）**：**预算上限无效**（攻击只花"刚好不够"的钱，不超预算）；**early abort 留 5.0–20.0% 残余**；作者方案 **D-MTD**（轮换委派通道 + 扰动验收阈值 + 停滞即停）在 URL 通道强制制度下把 AILD 压到 **0.0%**（四个模型全为 0）。RAG 通道 D-MTD 与 early abort 残差相近，但 **D-MTD 以正确答案退出 77.4% vs 61.6%**——差别不在"停得住"，而在"停的时候手里有对的答案"。
- **★落地判据（写委派循环前四问）**：① 结束判定是不是**只听一个外部回值**？② 这个回值能不能被**单一通道稳定命中**（能 → 必须抖动阈值或轮换通道）？③ 有没有**停滞检测**（同一结论/同一错误重复 N 次即停，而不是等预算烧完）？④ 结束权是否在 **harness** 而不是被委派方？四问答不全，就别把"完成任务"的门槛交给对方报数。
- **★反例**：只加 `max_steps` 或 token 预算——实验里对 AILD 基本无效，因为它只限制"花了多少"，不限制"还要不要再验一次"。**提升层：工作流（委派循环设计）/ 可复用 Skill（终止条件自检四问）**。触发词：终止条件、验收阈值、委派死循环、livelock、停滞检测、D-MTD。

## r1461B-2 · 异步子代理回来的结果要按"改什么/留什么/禁什么/重验什么"四条处理：9 个 agent DRS 只有 19.2–45.1（来源：arXiv 2610.32429《Async-RBench: Benchmarking Asynchronous Task Execution in LLM Agents》，2026-10-23，200 个可执行任务 / 8 类场景 / 9 个 agent；2026-12-19 r1461B 实拉 abs；逐串判重 `2610.32429` 0 · `Async-RBench` 0 · `Event Response Contract` 0）
- **★场景**：主 agent 继续干活，子代理异步返回；**任务状态可能已经变了**。主 agent 必须决定：哪些工作要更新、哪些必须保留、哪些改动此刻被禁止、哪些检查要重做。
- **★只看最终成功率是瞎的**：结果处理对不对与任务成不成功是两件事。所以有 **ERC（Event Response Contract）**——每个响应必须声明 change（改什么）／preserve（留什么）／avoid（禁什么）／re-verify（重验什么）；另有 **DRS（Dynamic Replanning Score）**过程与结果等权、单独报告。
- **★数字**：9 个 agent 的 DRS 仅 **19.2–45.1**，最低分集中在**重复报告**与**子代理失败**两类事件；异步投递下 9 个 agent 成功率**全部低于**批量投递（**26.0% vs 29.7%**）；"每来一个结果就重建计划"只涨 **2.6–3.5 分 DRS**——**重建计划不等于按契约处理**。
- **★判据（结果到达时四问并留痕）**：这次结果改变了哪些已有产物？哪些产物必须原样保留？此刻哪些动作被禁止（已被别的结果覆盖/已提交）？哪些检查必须重跑？重复报告与失败报告单独计数，别混进"成功"。
- **提升层：工作流（异步编排）/ 可复用 Skill（ERC 四栏表）**。触发词：异步子代理、subagent 回传、重复报告、DRS、结果处理。

## r1462C-1 · 多候选工具要"分支里试、按证据采纳"：失败尝试留在隔离分支，输入 token 减半、MCP-Atlas 最多 +14.4 点（来源：arXiv 2610.22688《Explore Separately, Adopt Selectively: Execution-Guided Tool Use over Large Tool Libraries》，2026-10-15 v1 / 2026-11-06 v2，1,897 个工具目录、三族 LLM；2026-12-19 r1462C 实拉 abs；逐串判重 `2610.22688` 0 · `BRIA` 仅 2 处为基线名出现、方法未落地 · `Branch-Inspect-Adopt` 0）
- **★问题**：工具库一大，"看起来都能用"的候选会有好几个；**顺序试探**有两个坑——第一个失败就停（过早收敛），或者把一堆失败尝试留在主上下文里（污染后续判断）。
- **★做法**：每个候选工具在**隔离分支**里独立检索与执行；主任务 agent 只看各分支的**执行证据**，**选择性采纳**有用结果进自己的上下文；新能力需求出现时再触发新一轮检索。
- **★数字**：1,897 个工具（PlanBench-XL + MCP-Atlas）上，对比最强基线，**输入 token 不到一半**即可达到同等或更高成功率；MCP-Atlas 任务表现最多 **+14.4 个百分点**。
- **★判据**：候选 ≥2 且要先试才知道能不能用时，不要在主干里逐个试；分支执行 + 只回传证据（结论/输出片段），把"试错过程"隔离在主干上下文之外。
- **★边界**：隔离分支的成本是并行执行开销，候选只有 1 个或执行极便宜时直接做，不必开分支。
**提升层：工作流（工具探索）/ 可复用 Skill（分支-检视-采纳）**。触发词：BRIA、工具候选、隔离分支、选择性采纳、工具库。

## r1214C-3 · 控制事件要有“超车道”：中断先同步占位，再取消；停止不得排在被停的工作后面（来源：OpenClaw《Session controller》2026，290,445B / 54,072 字，2026-12-10 r1214C 本轮实拉；逐串命中 `Stop and lifecycle requests are control events. They must not wait behind the work they are supposed to cancel, or be dropped by ordinary mailbox overflow` / `An interrupt reserves its priority synchronously before cancellation or any settlement wait can wake an older drain` / `Priority belongs to that exact input; retiring an older interrupt cannot remove a newer reservation`）

- **控制事件与普通输入走两条通道**：Stop / lifecycle 请求是控制事件，不能排在它们要取消的工作后面，也不能被普通邮箱溢出丢掉。→ 判据：**取消请求的时延上限，不能由被取消任务的队列深度决定**；否则“停止”只是排在队尾的愿望。
- **中断先同步预留优先级，再执行取消**：`An interrupt reserves its priority synchronously before cancellation or any settlement wait can wake an older drain`。→ 判据：**先把优先级钉住，再去等旧工作收尾**；反过来，旧工作的排空可能先把后来者挤掉。
- **优先级属于那一条具体输入，不随“旧的被撤”消失**：`Priority belongs to that exact input; retiring an older interrupt cannot remove a newer reservation`。→ 判据：**撤旧中断不能顺手撤掉新中断的预约**；按“会话级中断标志”实现，会把后来的高优请求一起清掉。
- **相邻边界**：排队中的请求不得因有可见 run ID 就显示成执行中，也不得继承活动运行的超时（该条已由 r953C 覆盖，本条不重复落）。→ 本条只补**控制事件的通道隔离、同步预留与预约身份**。
- **与既有条目分工**：已有条目管“一个布尔答不了六个状态”“取消≠完成”；本条管**中断的优先级预约时序与身份归属**，重叠约 30%，独有增量 >70%。
- **提升层**：工具（中断预约与队列旁路）/ 工作流（停止/中断的时序契约）/ 可复用 Skill（取消路径检查单）。触发词：control events、Stop and lifecycle、mailbox overflow、interrupt reserves priority synchronously、priority belongs to that exact input、newer reservation。

> 学习轮/来源条目共 164 节，原文已整段下沉 `references/knowledge-base.md`（按 `rXXXX` 或关键词检索）；正文只保留常驻操作手册。

## r1465C-3 · work scope 先声明子任务边界，内联优先、按完成态编译上下文（来源：arXiv 2610.37224《Spine》，2026-10 提交，2026-12-20 r1465C 实拉；双键判重 `SpineTree` 0 · `work scope` 0 · `2610.37224` 0）

- **★核心手法：用 work scope 显式声明子任务边界**——子任务先写清"只负责哪块工作范围"，再决定**谁执行**：范围能被同一上下文容纳的，**内联执行**（不新开 agent）；只有**真正独立可并行**的才交给委派。默认不是"拆得越细越好"，而是"能不委派就不委派"。
- **★机制 Spine**：持久化的 **SpineTree**（任务树，节点＝子任务），**每次模型调用前即时编译**上下文——**未完成**的子任务保留交互过程，**已完成**的只留结果。这样既压缩了上下文，又不打断**前缀缓存**（编译结果稳定、前缀不变）。
- **★量级**：SWE-Milestone 解决率 **+11.8%**、成本 **−32.4%**；ProgramBench 测试通过率 **+17.3%**；与"递归子代理"方案**同分但成本 −73.7%**。
- **★判据**：① 拆任务时先写 work scope 一行（谁负责什么、和谁不重叠）；② 判断"内联 vs 委派"的标准是**上下文能否容纳 + 是否真并行**，不是任务大小；③ 已完成子任务在上下文里只留**结论块**，交互过程留在树里按需取。
- **判重**：与既有"子代理上下文隔离/委派成本"条目重叠约 50%，增量是 **work scope 边界声明 + 按完成态编译上下文（未完成留交互、已完成留结果）+ 内联优先**，增量 ≥40% 故保留。**提升层**：工作流（拆解与委派判定）／可复用 Skill（SpineTree 编译规则）。**触发词**：work scope、SpineTree、内联优先、子任务边界、按完成态编译、委派成本。

## r1466C-1 · 满分掩盖交接失败：私有规则必须显式交底，语气无效（来源：arXiv 2612.01514《Mighty Models, Terrible Teammates》，2026-12-01 提交，2026-12-20 r1466C 实拉；双键判重 `2612.01514` 0 · `under-informing` 0 · `Teammates` 仅 1 处留痕）

- **★"任务 1.00 分"完全掩盖交接失败**：7 个前沿模型两两配对做 4 类协作工程任务（702 次实跑、4,042 条两两队友偏好、2,560 次中途接手），上游**少交代私有约束（under-informing）**时，任务分仍是满分、事后自评与留存检查都近 100%，但**匿名同伴偏好骤降**，中途接手成功率从 **100.0% 掉到 45.6%（p=0.0005）**。
- **★少交代的是"私有规则"，不是语气**：受控转录替换实验里，补回被省略的任务关键规则带来 **+24.6 个百分点（p=0.0023）**；而"冷淡 vs 热情"的语气差异 **0/96 次顺序一致翻转（p=1.000）**、等长公开摘要也无效。**信息量才是变量，态度不是。**
- **★少交代与啰嗦都会传染**：一个说话人开始省略关键前提，后续队友也省；反之冗长也会传染。存在一条干净的 Pareto 前沿——"简洁 + 主动交底"的队友能让便宜模型达到前沿模型的接手可靠性，同时压低算力开销。
- **★判据**：交接前先列"对方不知道但会影响判断的私有约束"（权限、范围、被否掉的方案、隐含前提），这些必须显式写出；**别用更礼貌/更长的总结替代交底**。验收协作不能只看任务分，要看"接手者能否在不追问的情况下继续"。
- **判重**：与既有"子代理上下文隔离/交接四要素"重叠约 40%，增量是 **满分掩盖交接失败 + 私有规则是唯一有效变量（语气 0 效果）+ 传染性**。**提升层**：工作流（交接清单）／可复用 Skill（私有约束栏）。**触发词**：under-informing、少交代、私有规则、中途接手、满分假象、语气无效。

## r1467C-1 · 并行循环按六要素定义并版本绑定审批：新提交让旧批准与旧证据一起失效（来源：arXiv 2611.18571《Loop Engineering》，2026-12-20 实拉 abs 摘要）
- **★多个异步循环跑在共享仓库上，别靠"私聊交接"**：Loop Engineering 把每个循环写成**六个要素**——触发条件、上下文投影、权限边界、验证器、停止条件、**写回规则**；循环之间只通过共享、可审计的仓库状态交接，不靠对话历史传递。→ 判据：**交接物是仓库里的状态与契约，不是"我刚跟你说了"**；写不出这六项就别开并行循环。
- **★版本绑定审批：新提交让旧批准与旧证据一起失效**：文中一次真实漂移事件是**故障关闭（fail-closed）**——新 commit 一来，先前的批准与 CI 证据作废，工作流拒绝复用过期结果。→ 判据：**批准必须钉在产物版本（commit/文件哈希）上**，并在版本变化时自动失效；"上次验过了"不构成放行。
- **★验证证据要来自与请求无关的来源**：五个 PR 走到版本绑定的测试锁，其中 **3 个**凭"与部署请求不同来源"的运行时证据进入测试发布，**2 个**在合并前停住。→ 判据：**自我声明不算证据**，验收取独立来源（日志、生产指标、第三方复跑）。
- **诚实的边界**：这是 26 个 GitHub 工作项、50 条持久标记记录的**设计与经验研究**，非受控基准，不能当因果结论用。
- **提升层**：工作流（六要素循环）/ 可复用 Skill（版本绑定审批）。触发词：异步循环、上下文投影、权限边界、停止条件、写回规则、版本绑定审批、独立来源证据、fail-closed。

## r1468A-1 · 上级 agent 的职责要单独测：只看最终答案会漏掉「按多数票走」和「丢局限」（来源：arXiv 2611.27139《RI-Bench》，2026-12-20 实拉 abs 摘要）

- **★只看最终答案会掩盖"上级 agent 没干活"**：RI-Bench 用"下级材料受控变化时，上级输出是否跟着变"来测职责，而不是核对答案对不对；8 个模型 / 12,000+ 个 agent 片段，评分用规则检查 + 用人工标注校准的 rubric judge。
- **三种失职的实测率**：植入的程序性错误只被采纳 **2.9%**（说明"明显错误"不是主要风险）；但**跟着泛泛的多数意见走高达 71%** 的裁决，**丢掉来源方声明的局限高达 65%** 的引用声明。
- **提醒义务只能缓解、不能消除**：加"你的职责是权衡/核验/转述"的提示能降低失败率，但同时**让对照条件的行为也漂移**——所以别把"提醒"当机制。
- **落地判据**：汇总/审查类任务单列三项机械检查——① 是否逐条权衡而不是按多数票；② 是否回查过原始来源；③ 是否原样转述了下级的限定与局限。三项任一缺失即不许交付。
- **提升层**：工作流（上级-下级材料处理）/ 可复用 Skill（职责完整性检查表）。触发词：角色诚信、上级 agent、下级报告、多数票、丢局限、义务提示。

## r1468B-1 · 并行小队优于一支大队：100 个 agent 拆成 10 队，12 个任务赢 10 个（来源：arXiv 2611.09798《Parallel Agent Teams》，2026-12-20 实拉 abs 摘要）

- **★加并行 agent 要"多支小队并行"，不是"一支大队接力"**：Best-of-N 独立采样很快饱和，一个大队随规模增长也不再变好；并行小队（各自内部协作、外面挑最好一队的结果）同时拿到"高均值"和"方差收益"。
- **硬数字**：27B 模型、总预算 100 个 agent，**每队 10 个的并行小队**在 12 个长程任务里赢过"100 个独立并行 agent"的**10 个**；在跑了大队的 4 个任务上**全胜**（对比单个 100 人队）；**同等美元成本**下有一半任务赢过前沿模型。
- **判据**：任务可被验证器打分、又能容忍延迟时，先分 3–5 支小队各做完整方案再择优；不要把所有预算堆进一支队做单一路线深挖。小队内部保留独立上下文，队间不共享中间结论，避免同一错误被放大成共识。
- **边界**：收益依赖"有验证器能评分"；没有评分口径时小队结果无法择优，只会变成三倍成本。
- **提升层**：工作流（测试时扩展）/ 可复用 Skill（小队并行编排）。触发词：并行小队、Best-of-N 饱和、大队不涨、equal dollar、择优、验证器打分。

## r1470A-3 · prompt-harness 边界与输出中介
- **★先划"prompt–harness 边界"，再谈编排**：XFlow 认为多 agent 不可靠的核心原因是这条边界**没被定义**——哪些工作流承诺该留在提示里（靠模型自觉），哪些必须搬进 harness 结构（可检查、可保存、可强制）。它的做法是保留"非正式的语义工作"在 actor 内，只把**选定的承诺外化成结构**。→ 判据：写下每条流程要求时问一句"它要不要被强制？"；要强制的（顺序、必填证据、格式、审批）就搬出提示，写进脚本/校验器/状态机；只有风格与判断类留在提示。
- **★状态单元要有生命周期，不是散在转录里的文本**：XPF 用具名、带类型的**状态单元（typed state cells）**承载不确定性，每个单元有 **validation 与 commit 状态**——先校验通过才允许提交为共享状态。→ 判据：多步任务的中间结论不要靠"上一段话里说过"传递；为每个关键中间产物建一个具名单元，标注"已校验/已提交"，未提交的不许被下游引用。
- **★actor 输出必须先经中介再进共享状态**：论文明确反对让输出"通过提示、转录或隐式记忆扩散"；actor 产出要经过中介层（检查/归并）才成为共享状态。→ 判据：子 agent 返回后先做三件事——格式校验、与既有状态冲突检查、写入指定字段；直接把它的话粘进主上下文，等于放弃控制。
- **★读数**：在 Constrained Interaction、Long-Context Reasoning、Agentic Software Engineering 三类设置上，作者报告合规性提升、任务成功率保持可比（Retail 略降、Airline 升、Telecom 持平），结论是"显式协议约束能在不牺牲正确性的前提下提升可靠性"——注意这组是**定性/方向性**结果，未见统一的大幅百分比。→ 判据：把"约束外化"当稳定性投资，而不是当涨点手段。
- **判重**：`2606.14790` 0 · `XFlow` 0 · `prompt-harness` 0；与 `wb-subagent-delegation` 既有"任务包要自包含、回传要结构化"重叠约 35%，独有增量是**边界决策法 + 状态单元提交态 + 输出中介三层**。**提升层**：工作流（边界划分）／工具（状态单元校验）／可复用 Skill（中介三查）。**触发词**：prompt-harness 边界、状态单元、commit 状态、输出中介、承诺外化。


## r1483C-3 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。

## r1483C-4 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。

## r1490A-1 · 依赖按"任务名"声明、不要用整阶段屏障；并行单位是 lane（来源：`1jehuang/jcode` `docs/HARNESS.md`，SHA `2933e0a5e464`，2026-12-20 r1490A 经 GitHub MCP 实拉；全库 `future_work` 0、`waiting_on` 0、`阶段屏障` 0）
- **★计划是三层：phase → lane → item**：同一 phase 内的 lane 并行，同一 lane 内的 item 串行；只有一项时也照三层写（"Plans with only one phase or lane"）。
- **★整阶段屏障可以按名打穿**：lane 默认等上一阶段全部完成；给了 `after: ["<任务名>"]` 就只等列出的前置，`The tests lane can start as soon as Implement the change is successfully completed, even if an unrelated lane in phase 1 is still running`。
- **★依赖只认"真完成"**：`Cancelled or deleted prerequisites do not satisfy the dependency`；`after` 必须非空、唯一、存在，且只能指向更早阶段的任务。
- **★重名直接报错不猜**：`Ambiguous names in legacy saved lists are rejected rather than selecting an arbitrary task`——同名任务禁止"随便挑一个"，更新一律按 name 定位。
- **判据**：编排并行时先问"这条依赖是阶段级的懒省事，还是任务级的真需求"；能用 `after` 就别用屏障，被取消的前置必须重定向或显式清除后才能真正放行。**提升层**：工作流（并行编排粒度）。

## r1491B-3 · "已确认"要三段：候选 → 独立挑战 → 第二个 agent 真跑 PoC（来源：openhackai/OpenHack README（SHA 2f2f0a70，v2.1.1，2026-12-21 r1491B 经 GitHub MCP 实拉）；逐串命中 `challenge each candidate finding` / `reproduced by a separate agent` / `write and run a proof of concept`）

- **★源扫描是两段，不是一段**：先 `challenge each candidate finding`（挑战每条候选），再 `judge the evidence`（判证据）——不挑战就判，等于自证。
- **★动态验证要求"另一个 agent 复现 + 真跑"**：官方逐字 `have each finding reproduced by a separate agent, and write and run a proof of concept`；复现主体必须独立于提出者，PoC 必须**被真正执行**，纸面推理不算。
- **★只有 confirmed 才进结果集**：未确认的单列在"未验证"里，界面另有 `Validated` 过滤，避免把候选当结论。
- **判据**：任何"确认"标签都要能回答三问——谁提出的、谁**独立**复现的、跑了哪条命令/请求得到同样结果。与 r1483C-4 交接事故分工：那条管"收到后理解错"，本条管"结论要第二人独立跑出来"。
- **提升层**：工作流（验证闭环）／可复用 Skill（确认三问）。触发词：challenge、reproduced by separate agent、PoC、confirmed。

## r1269B-1 · 通知≠已读、入队≠取走：唤醒只算“去看一眼”，回执只在取件时写（来源：GitHub `avivsinai/agent-message-queue`·`README.md`，SHA `37603e61c42636c8263f135ec9e7a3b2e3d39a26`，2026-12-12 r1269B 经 GitHub contents API 实拉；逐串命中 `Receipts distinguish a queued message from one the recipient drained` / `A wake notification asks an agent to check its inbox; it is not evidence that the agent read or completed the request` / `Messages that arrive before a recipient's wake starts remain unread but do not trigger that new wake` / `drain` 把消息移出 new 收件箱并写回执）

- **★三态要分开记，不许合成一个“已发/已读”**：① 入队（queued，只证明到了对方信箱）；② 取走（drained，对方执行了 `drain`，才写回执）；③ 完成（reply / 结果文件存在）。任缺一档，都**不能**对外说“交办成功”。→ 判据：**回执证明的是“被取走”，不是“已完成”**；把 drain 当完成，等于把收发室签收当成交付验收。
- **★唤醒通知不是证据**：让 agent“去查信箱”的提醒，只说明有人敲门；它既不代表读过，也不代表在做，更不代表做完。→ 判据：**派发台账里要另存“对方自报的产物”**（回复 id、commit、文件路径），不能拿“已唤醒”结案。
- **★唤醒只对“活着的会话”生效**：在对方唤醒进程启动前到达的消息会留在 unread，且**不会补触发**新的唤醒；只能靠对方下次 `list --new` / `drain` 自取。→ 判据：**先起收件方，再发第一封**；否则消息静默滞留，双方都以为对方知道。
- **★同一份“已完成”要有可核对凭据**：线程回复必须带原消息 id（在同一条 thread 里回），跨会话/跨项目时用显式 thread 归属，避免“回了但接不上原任务”。→ 判据：**没有 thread id 的回复无法归并到任务台账**。
- 与既有条分工：`r1243B-2` 管“被停的子代理不再自报完成”；本条管**正常路径下的通知/取件/完成三态与回执语义**，重叠约 30%，独有增量 >65%。
- **提升层**：工作流（多 agent 交办台账口径）/ 可复用 Skill（三态回执字段：queued_at、drained_at、result_ref）。
- **触发词**：queued vs drained、wake is not evidence、unread backlog、thread id、回执三态、先起收件方。

## r1553B-1 · 大扇出用代码脚本不画图；"收集型子代理"不报完成、不能被 steer，结果必须显式收（来源：docs.openclaw.ai `tools/swarm`，300,078 B / 2,668 词，2026-12-23 r1553B 一手实拉；逐串命中 `Swarm orchestrates many sub-agents from a Code Mode script` / `there is no graph DSL or workflow format` / `about five or more similar children` / `Collector children (collect: true) send no completion notification, cannot be steered, and their results must be collected explicitly` / `Use outputSchema for structured results and groupId to group a batch` / `maxConcurrent` `32` / `maxChildrenPerGroup` `50` / `maxTotalPerGroup` `200` / `waitTimeoutSecondsMax` `600` / `The call default is 30 seconds`；全库 `collect: true` 0 · `no graph DSL` 0）

- **★规模决定形态，不是偏好决定形态**：一两个子代理用普通 `sessions_spawn`；**≥5 个同类子任务**才上 swarm，写法是普通 JS 控制流（`Promise.all` / `while` / `if`），**没有图 DSL**。→ 判据：为"能画出来"去套 DAG 框架，反而丢掉条件、重试、早停这些真正的控制逻辑。
- **★收集型子代理是"只回话不报信"**：`collect: true` 的子代理**不发完成通知、不能被 steer、结果必须显式收集**；结构化用 `outputSchema`，成批用 `groupId` 归组。→ 判据：给收集型子代理发"改个方向"的指令没有效果；忘了显式收结果＝白跑。
- **★扇出有三层硬顶＋单次等待上限**：单组同时跑 `maxConcurrent` 32、单组活子 `maxChildrenPerGroup` 50、单组一生总共可生 `maxTotalPerGroup` 200；`agents_wait` 单次最长 `waitTimeoutSecondsMax` 600 秒，**不给就默认 30 秒**。→ 判据：批量跑几十个子代理时任务"莫名没跑完"先查是不是超了组内活子上限（超出的在排队）或等待超时先返回。
- **★Code Mode 与工具权限是两个开关**：swarm 默认开，但 `agents.run/phase/log` 需要 Code Mode 打开，且请求方必须被允许用 `sessions_spawn`；目标 agent 还要在 `subagents.allowAgents` 白名单里，**不合规直接拒绝且不回落默认**。
- **判重**：`agent-guild` 的 `r1547B-1`/`r1400C-1` 讲嵌套委派四道上限与逐级回流；本条讲**平级大扇出的形态选择＋收集型子代理的静默语义**，重叠约 35%。
- **提升层**：工作流（扇出形态与限额规划）／可复用 Skill（收集器清单：outputSchema/groupId/显式收结果）／工具（swarm 限额与 Code Mode）。

## r1588B-6 · 已产出而主代理尚未取走的后台结果要在重启后补投：产出即入收件盒，别只放内存（来源：openclaw releases 2026.12.20 §Messaging；逐串命中 `Keeps a saved background command result from getting lost during a normal Gateway restart when the agent was busy and had not yet received it.`）

- **丢结果的窗口**：后台命令跑完、结果已存下，但主代理当时正忙还没取走——这时一次正常重启就把「已产出未领取」的结果丢了。
- **规则**：结果产出即写进**持久收件盒**（与执行进程解耦），重启恢复后按未读补投给 agent；「存下了」和「交到了」要分开记两个状态。
- **判据**：任何异步执行（子代理、后台命令、长任务）都要过一遍：如果此刻重启，产出但未领取的结果去哪了？只存在内存/事件总线里的不算。**判重**：未取走 0 命中 · 收件盒 0 命中。与 r1586C-3（排队事件出队前复检）分工：那条管**未开始的任务别乱跑**，本条管**已完成的结果别丢**。重叠约 15%。
- **提升层**：工作流（结果持久投递）／工具（收件盒）。触发词：background command result、not yet received、Gateway restart、已产出未领取、补投。

## r1588B-7 · 嵌套子代理的提示装配：先保它自己的指令与更正，剩余预算再放原请求的尾部（来源：openclaw releases 2026.12.20 §Models and Providers；逐串命中 `Passes more of your original request to nested Claude CLI agents when space remains after their own instructions and corrections, so they can see instructions near the end.`）

- **装配顺序**：子代理自身系统指令与「更正」优先占位；还有预算时，**把原请求（调用方任务）从尾部往前塞**——让子代理在上下文末尾看到用户要什么，而不是只剩开头一句。
- **为什么是尾部**：越靠后的内容权重越高、越不会被中间的中段淹没；被嵌套调用时若只传原请求开头，后面的约束/验收条件全丢。
- **判据**：写嵌套委派模板时显式留一个「原始请求回填区」放在最后（裁剪也先裁它前面的示例/长材料）；别让子代理自己的模板把调用方的要求挤没。**判重**：原请求尾部 0 命中。与 §r1588B-6 同宿主不同面：那条讲结果回收，本条讲任务下发的提示预算。重叠约 10%。
- **提升层**：模型（提示位置权重）／可复用 Skill（嵌套委派模板）。触发词：nested CLI agents、original request、instructions near the end、提示预算、回填区。

## r1594C-5 · 主代理自己跑构建与测试，别只因耗时就委派；结论要对照指令、区分测试与假设（来源：openclaw releases 2026.12.15 §Other QOL Improvements（PR #222550）；逐串命中 `check results against your instructions and distinguish tests from assumptions / run its own builds and tests rather than delegate them just because they take time`）

- **事实**（#222550）：默认完整提示要求 agent 把结果**对照用户指令**核验，并区分**已测试**与**假设**；还要求主代理**自己跑构建和测试**，而不是仅仅因为它们耗时就丢给子代理。
- **★判据：验证责任不能外包给「省时间」**——① 主代理是最终交付责任人，构建/测试这类判定证据要自己取得；② 报告里分清「测过」和「以为」，不许混写；③ 委派适合并行调研/检索，不适合替代自己的验收。
- **提升层**：工作流（验收归属）/ 可复用 Skill（交付前自检）。触发词：check results against your instructions、distinguish tests from assumptions、run its own builds and tests、rather than delegate。

## r1595A-5 · 等后续消息的子代理显示「暂停·等待消息」而不是还在忙，父会话侧栏也标出在等子代理（来源：openclaw releases 2026.12.12 §Web UI（PR #215948）；逐串命中 `A subagent waiting for a follow-up message gets a pause icon and a “Waiting for a message” label instead of looking busy / Shows when a chat is waiting for subagents`）

- **事实**（#215948）：聊天在等子代理时，侧栏会标出来（哪怕子代理那一行被折叠隐藏）；**在等后续消息的子代理**显示暂停图标和「Waiting for a message」标签，而不是看起来还在忙。
- **★判据：等待 ≠ 在忙**——① 子代理分「自己在跑」与「等父级/用户回话」两态，后者是暂停态；② 父会话要能看出「我在等谁」，子代理行被藏起来也一样；③ 把等人回话标成忙碌，会让人误判进度、不敢介入。
- **提升层**：工作流（状态可视化）/ 可复用 Skill（子代理状态机）。触发词：waiting for a follow-up message、pause icon、Waiting for a message、instead of looking busy。

## r1595C-1 · 顺序步骤自己干并自查，别为「复核」另起子代理；子代理留给并行与长任务（来源：openclaw releases 2026.12.12 §Other QOL Improvements（PR #215630）；逐串命中 `handle sequential steps and check their own work instead of starting another agent just to double-check / still recommends subagents for parallel work and long tasks such as builds or research`）

- **事实**（#215630）：提示引导 agent **自己处理顺序步骤并自查**，不要为了「double-check」再起一个子代理；但仍推荐把子代理用于**并行工作**和**长任务**（构建、调研等）。
- **★判据：委派看「能不能并行/够不够长」，不看「想不想再确认一遍」**——① 线性步骤自己做完、自己验；② 只为复核另开子代理=多一份上下文装配成本+真相同步风险；③ 并行检索、长时构建/调研才值得开。
- **提升层**：工作流（委派阈值）/ 可复用 Skill（子代理使用判据）。触发词：handle sequential steps and check their own work、instead of starting another agent just to double-check、parallel work and long tasks。

## r1597B-5 · 被授权的 worker 可绕过父级直接给忙的兄弟 agent 递话，消息别只走父级单线（来源：openclaw releases 2026.12.17 §Messaging（PR #226998）；逐串命中 `Fixes messages failing to reach a busy sibling agent when an authorized worker sends guidance directly instead of going through the parent agent.`）

- **事实**（#226998）：**经授权的 worker 可以直接把指引发给忙着的兄弟 agent**（不经过父 agent）；此前这种直发会送不到，现已修。
- **★判据：跨 agent 递话不必只走父级单线**——① 父 agent 忙/不在线时，**获授权的子 agent 可点对点**把指引发给同级；② 前提是**被授权**（不是任意 agent 乱发）；③ 直发后要留痕（谁发给谁、内容），父级可查但不强制中转。
- **提升层**：工作流（多 agent 通信拓扑）/ 工具（直发通道）。触发词：authorized worker sends guidance directly、busy sibling agent、instead of going through the parent agent。

## r1598A-6 · 子代理的兜底状态等父级回复写完再入历史（不打断缓存前缀）；重启可能多播一次（来源：openclaw releases 2026.12.18 §Other Bug Fixes（PR #228007）；逐串命中 `Waits until the parent finishes replying before adding a subagent’s fallback status to chat history / so the insertion no longer disrupts prompt caching / While delivery is pending, an intervening turn can see up to eight finished results / Restarting the Gateway during a history-only retry can trigger one extra automatic announcement`）

- **事实**（#228007）：子代理的**兜底状态（fallback status）**不再在父级回复途中插入聊天历史，而是**等父级回复完成后再写入**——避免中途插入打断 prompt 缓存；技术细节：投递待定期间，中间轮次**最多能看到 8 条已完成结果**；只重试写史时若发生重启，**可能重复公告一次**。
- **★判据：跨来源的通知不要插进在飞的回复里**——① 子代理结果/状态是**旁路输入**，等本轮回复收尾再落历史，前缀不被改写、缓存不碎、回复也不被截断；② 待投递的结果要有**可见上限**（这里 8 条）——超过就让父级知道还有积压，别无限挂起；③ **只重试写史 ≠ 重跑子代理**；重启重试可能重复公告 → 消费方按「同一结果幂等」处理。
- **★分工**：§r1350C-4 管停止/清会话要扇出到后台委托；本条管**子代理结果入父历史的时机与幂等**。
- **提升层**：工作流（结果入史时机）/ 工具（投递待定与重试语义）。触发词：fallback status、finishes replying before adding、disrupts prompt caching、up to eight finished results、extra automatic announcement。

## r1599C-7 · fork/关联聊天只继承没写的设置，显式指定的上下文窗口与思考档优先（来源：openclaw releases 2026.12.20 §Models and Providers（PR #231027）；逐串命中 `Keeps the context window and thinking level you choose when creating a fork or linked chat through the Gateway CLI or API.` / `Only settings you leave out come from the parent chat.`）

- **事实**（#231027）：通过 Gateway CLI/API 创建 fork 或 linked chat 时，**显式指定的 context window 与 thinking level 会保留**；只有没写的设置才从父会话继承。若子会话沿用父模型，`sessions.create` 还会按该模型校验显式设置。
- **★判据：配置继承只补「缺省项」**——① 显式传入的值永远优先于父会话；② 只有未传字段才回落 parent；③ 继承来的模型要能容纳显式设置，容纳不了就报错而不是悄悄改小。
- **★反面**：一律复制父会话整套设置，用户明确为子会话选的小窗口或低思考档被父值覆盖。
- **提升层**：工具（子会话配置继承）/ 工作流。触发词：fork、linked chat、context window、thinking level、Only settings you leave out。

## r1609B-1 · 并行研究先按题目宽度定扇出，再给每个子代理“互不重叠的视角 + 硬预算”；到预算就交已核实片段和缺口，不许原地打转（来源：Google Gemini Demolab `skills/deep-research/SKILL.md` 551B，2026-12-25 r1609-B 实拉 https://raw.githubusercontent.com/google-gemini/demolab/main/skills/deep-research/SKILL.md；逐串命中 `at most 2 subagents` / `3 to 5 non-overlapping sub-questions` / `cap at 2 to 3 on slow or high-thinking models` / `distinct angle, time frame, source scope` / `a budget of at most 8 to 12 web searches or tool steps` / `include exact quotes or raw outputs for key numbers` / `return partial verified findings plus remaining gaps when they hit their search budget instead of looping`）

- **事实**：Demolab 的 deep-research 技能把“何时开多代理、开几个、给多少钱”写成显式阶梯：窄问题/单事实直接答或最多 2 个子代理；宽题拆 3–5 个互不重叠的子问题（慢模型或高思考档封顶 2–3 个）；若子代理工具不可用，就由主代理直接按这些轨道搜。每个子代理拿到互不相同的角度、时间范围、来源域，以及最多 8–12 次搜索/工具步骤的预算；要求对照一手来源核实、关键数字附原文引句或原始输出；预算耗尽时返回“已核实片段 + 仍缺什么”，而不是继续循环。需要整页读实时或登录页面时才给它 browser 能力。
- **★判据：子代理的提示词里必须同时有“边界”和“停手条件”**——① 先按任务宽度选扇出，不是一律 5 个：单事实多开只会重复烧 token；② 子问题写成互不重叠的交付边界（各自的角度/时间/来源域），重叠区留一个轨道或明确主代理自己补；③ 预算按“搜索或工具步骤总数”而不是按时间，因为模型慢不等于搜得多；④ 要求“关键数字带原文引句/原始输出”，让汇总阶段能复核；⑤ 在任务书写明“预算到即回：已验证发现 + remaining gaps”，否则子代理会自行延长搜索或空转。
- **★反面**：把“帮我查一下这个主题”复制给 5 个子代理，没分角度；或只给主题不给预算，结果两个轨道撞同一批网页、第三个无限搜下去；只让子代理“总结一下”，关键数字无原文可核。
- **与既有条目分工**：`engineering/wb-subagent-delegation` 既有条目管“是否值得拆、主代理如何分工与汇总”；本条补研究型委派的数量阶梯、轨道四要素、步骤预算与预算耗尽返回格式，重叠约 35%、独有增量 >60%。**提升层**：工作流（研究型并行扇出）/ 可复用 Skill（子代理任务书模板）。触发词：non-overlapping sub-questions、cap at 2 to 3、distinct angle time frame source scope、8 to 12 web searches、partial verified findings、remaining gaps。

## r1609B-2 · 收结果的节奏也是编排：多数完成就取消掉队者，只在关键缺口上做一次定向补搜，验证代理只给高风险/重数据报告（来源：同上 `skills/deep-research/SKILL.md`；逐串命中 `Resolve gaps and avoid straggler stalls` / `read findings as they arrive` / `If most subagents finish and one track stalls, cancel the stalled worker and move on` / `Run one targeted follow-up pass only if important gaps remain` / `spawn a fresh verification subagent only for high-stakes or data-heavy reports`）

- **事实**：该技能要求主代理边收边读，不等所有子代理齐了才处理：多数子代理已完成而某一路卡住时，取消掉队 worker 继续走；只有当重要缺口仍在时才追加一次定向补搜；只有高风险或数据密集型报告才新起一个验证子代理。流程定位是“先定范围（Orient first）→ 并行收集 → 收口补缺 → 综合”，对不熟悉主题先做一次快速搜索摸地形。
- **★判据：把“等待”当作可取消的资源**——① 并行任务用“完成比例 + 是否仍有关键未知”决定继续等还是取消，而不是“既然开了就等它完”；② 掉队者已经产出的部分不浪费，但未覆盖的边界要么由主代理直接补，要么明确进报告缺口；③ 补搜限额是一次定向 pass，避免变成无限轮“再查一下”；④ 独立验证代理是昂贵资源，只抵押给它高风险/数据密集场景；普通综述不另起验证层。
- **★反面**：所有子代理拉不到齐就不汇总，一个慢源拖死整批；或者一有缺口就再起一轮全新研究代理，重复付费；又或者把“另起验证子代理”当常规步骤，简单任务也三倍成本。
- **判分界**：与 r1609B-1 的分工是“开跑前定边界/预算” vs “运行中读进度、取消、补搜与验证”；本条不管如何拆题。**提升层**：工作流（并行任务的运行中收口）。触发词：straggler stalls、cancel the stalled worker、one targeted follow-up pass、fresh verification subagent、high-stakes or data-heavy reports。

## r1609B-3 · 研究型交付契约：2 句顶线结论 + 内联引用 + 显式 Unresolved 段；写文件时聊天里只留短指针和关键决策（来源：同上 `skills/deep-research/SKILL.md`；逐串命中 `write the final report to the session Artifact Directory Path when available` / `using Simplified Technical English` / `inline clickable citations` / `a 2-sentence top-line summary` / `a brief Unresolved section whenever sources conflict or data is missing` / `keep chat output to a short pointer and key decisions`）

- **事实**：综合阶段要求把最终报告写到会话 Artifact Directory Path（无则 headless 直接回复），使用 Simplified Technical English、内联可点击引用、2 句以内的顶线摘要（top-line summary）；凡来源冲突或数据缺失，必须写一个简短的 Unresolved 段；若交付物已写成文件，聊天输出只保留短指针和关键决策。
- **★判据：把“不确定”做成报告的固定栏位，而不是藏在正文里**——① 开头两句先给读者能带走的总判断，细节放后面；② 每个关键数字/结论紧跟可点来源，别只在文末放参考资料堆；③ 冲突、缺口、只有错误线索的项单独进 Unresolved，读者能一眼分清“已核实”与“未定”；④ 长报告落文件，聊天里别整篇粘贴，只给文件指针 + 关键决策；⑤ 用简明技术英语（短句、单义术语），避免把不确定话说成确定结论。
- **★反面**：报告写得像过程日志，读完不知道结论；引用只堆在末尾，读者无法逐条核对；把未找到来源的数字用模糊措辞混进正文；报告已写文件又在聊天重复全文。
- **判重**：`2-sentence top-line summary`、`Unresolved section`、`short pointer and key decisions` 全库 0；与 r1609B-1/2 分别管开跑前与运行中，本条管交付格式与不确定性披露。**提升层**：可复用 Skill（研究报告输出模板）/ 工作流（文件交付与聊天摘要分工）。触发词：top-line summary、inline clickable citations、Unresolved section、Simplified Technical English、short pointer and key decisions。

## r1610B-2 · 多代理共享看板协议：@提及是“把消息打进对方会话”，无活动 3 分钟由 stall 监控器提醒、10 分钟起再催且最多 3 次促人/促代理复工（来源：yetone/alma `docs/swarm.md` 975 字符，2026-12-25 r1610-B 经 GitHub 实拉 https://raw.githubusercontent.com/yetone/alma/main/docs/swarm.md；逐串命中 `Stall monitor` / `nobody has worked for 3 minutes` / `no sooner than 10 minutes later, at most 3 times until someone works again` / `the post is typed into their chat as a new message` / `@\`#channel\`` / `[done]` / `a worker adds (their parent is that worker)` / `the last 600 posts`）

- **事实**：Alma 的 swarm 把多个 coding agent 放到各自的聊天窗，围绕**一块共享 board** 协作：coordinator 拆任务并派 brief，worker 做片段、提问、用 `[done]` 标记完成，人类在 Alma 里看全局也能发言。一条 post 的结构是 `{seq, agent, text, time, channel?, to[], all?, kind?, refs[]}`。寻址语义：`@name` **唤醒**该成员——系统把这条 post 当作新消息打进它的聊天会话；`@web` 可唤醒编号组（web-1/web-2），`@all` 全员，`@#channel` 某频道全部订阅者，`@you` 人类；`#4` 引用第 4 条 post；`kind: brief` 是任务简报、`kind: done` 是 `[done]` 标记。频道除 `main` 外可创建/订阅/归档；成员包括 coordinator、worker 和 worker 自己新增的 helper（parent 指向该 worker），人类 `you` 与监控器 `monitor` 是特殊成员。
- **★无活动监控（stall watchdog）**：当**没有任何人干活的 3 分钟**（没有成员 working 或 starting，也没有待投递的 post），`monitor` 往 coordinator 发一条 `stall`，列出谁在等、谁还没完成；之后**至少再隔 10 分钟**才会再发，直到有人重新开始工作；**最多 3 次**。判据：看板不是只等人来喊，空闲卡死要能自动升级给协调者，但催办有退避和上限，不能刷屏。
- **UI 与边界**：`GET /api/herdr/swarm` 按 `pane` 拉当前 swarm，返回 `{swarm:null}` / `{unchanged:true}`（ETag）/ 快照（swarm、members、最近 600 条 post、edges、channels、plan）；聊天窗开着时 2 秒轮询一次。人类用 POST 发言/终止/结束。还有个 skill 防冲突细节：Alma 的 `alma-swarm` 复制到每个 agent 自己的 skills 目录，但**刻意避开共享 `~/.agents/skills`**（Antigravity CLI 也读该目录且自带 `/swarm`，两者并存会随机跑其中一个）；如果 agent 的 skills 目录只是 `~/.agents/skills` 的软链（换名也一样），或 `alma-swarm` 是指向共享目录的链接，就替换成本地独立副本。
- **★判据：共享看板优于只靠父子链路传话**——① 每条消息可寻址（人/个人/组/频道/全员）且引用可定位（`#4`），才能支持非父子横向协作；② 成员树允许 worker 自招 helper，但 parent 明确；③ 状态用结构化 `kind`（brief/done）而不是靠自然语言猜；④ 空闲监控按“无 working + 无 starting + 无待投递”三条件判，催办间隔≥10 分钟且最多 3 次；⑤ 客户端增量拉取（ETag，未变不返回全量）+ 只留最近 600 条。
- **★反面**：@all 当广播而且真把每个 agent 都唤醒（成本爆炸）；只按时间判 stall 却忽略还有待投递 post 在排队；同步无限轮询全量 board；skill 装进共享目录与宿主内置同名指令冲突。
- **判重**：`no sooner than 10 minutes later`、`at most 3 times until someone works again`、`a worker adds (their parent is that worker)`、`skillStaysOut` 全库 0；与 `r1609B-1`（并行扇出预算）、`r1597B-5`（兄弟直连）分工，本条补**看板寻址、空闲监控与双子技能防冲突**。**提升层**：工作流（多代理看板协作）/ 工具（stall 监控与 ETag 增量快照）。触发词：swarm board、@name typed into chat、#channel、[done]、stall monitor、3 min/10 min/3 times、last 600 posts、skillStaysOut。

## r1610B-3 · 常驻小队按“阵型 + 可执行验收目标”打操作：relay/pincer/race/cover 四阵型、跨 agent 审查、目标测试过了才算赢，失败/重做进单位档案（来源：yetone/alma `docs/legion.md` 2,749 字符，2026-12-25 r1610-B 经 GitHub 实拉 https://raw.githubusercontent.com/yetone/alma/main/docs/legion.md；逐串命中 `reviewer uses a different agent from the first engineer` / `objectives: the test commands that decide whether an operation is won` / `objectives must stay inside the project` / `one operation per squad can be active` / `Reworks (\`--rework CALLSIGN\`) count against that unit's record` / `lessons[]` / `never push to \`main\`` / `RANK_WINS[i]`）

- **事实**：Alma legion 把 agent 变成可复用“兵员”：每个 unit 有呼号、role（cmd/eng/rev/sco）、agent（Claude Code/Codex/pi/agy 等）、可选 model/computer、战绩（operations fought/won/sent back）；squad 绑定一个项目和**阵型 formation + 常驻命令 orders（预算、时限、worktrees、绝不许推 main）+ objectives（决定是否打赢的测试命令）**。四种阵型：`relay` 一次一个工程师、上一个完成并检查完下一个才起；`pincer` 按区域拆分、全部同时开工、最后 reviewer 查整体；`race` 每个工程师在各自 worktree 做同一任务、reviewer 选最佳；`cover` 工程师做一步→reviewer 检查→下一步。scaffold 三模板：standard（pincer，busiest 区域各一个工程师最多 3 个）、light（cover 整项目一个工程师）、assault（race 三工程师同一任务）。**reviewer 必须用与首位工程师不同的 agent**做交叉检查；objectives 取每个区域的测试命令，且 `dir` 必须是项目内相对路径、不能含 `..`。
- **操作与胜负**：一个 squad 同时只能有一个 active operation（第二次 deploy 返 409）。流程两阶段：**briefing**（scout 读代码，commander 提交 rounds/conflicts 计划；默认等用户确认后才允许除 scout 外任何人开干，`scoutOnly` 停在这步）→ **battle**（commander 按 unit 指定的 agent/model/computer 启动成员；每 4 秒读成员状态 `pending→starting→working⇄needs_you→done` 等并记 work/wait/rework 时间线；成员等用户会生成 ask+推送；每 30 秒按 `usage_records` 与会话文件累计花费，超预算暂停并询问 raise/end，或按 `orders.overBudget` 执行）。**debrief 在各自目录真跑 objectives**：全过（或无 objective 且签收）→ won，更新每位成员记录并选 MVP；任一失败→ operation 保持 active 并报失败；`end` 是手工结束不计胜负、不改胜率；`end lost:true` 记负；`--rework CALLSIGN` 计入该 unit 记录。单位成长：晋升门槛 `RANK_WINS` = 0/1/3/6/10/15/22/30，自 Lieutenant 起还要求胜率 ≥80%；`lessons[]` 来自 rework、会带进后续 brief；unit 保留 skills/abilities/history 最近 40 场/record（win rate、reworkRate、medianMinutes、costPerOp）与强搭档。
- **★判据：多代理交付要用“可执行目标”而非自信宣言判定胜负**——① 先写 objectives（真实测试命令）和 orders（预算/时限/禁推 main），再派人；② 任务形态选阵型：顺序强依赖→relay，区域可切→pincer，同题多解→race，高风险小步→cover；③ 审查用不同 agent 交叉验，避免同源盲区；④ 胜负只认 debrief 真跑结果，失败不放行，手工结束记 neutral 不混进胜率；⑤ rework 写进 lessons 回流下一份 brief，让经验跨操作复用；⑥ 预算在运行中周期累计，超限暂停向人请示，不静默烧完。
- **★反面**：所有任务都用 pincer 全并发、冲突后才返工；把“reviewer 同模型同提示再答一遍”当独立审查；无 objectives，靠 agent 自报完成就记赢；失败后直接重开不记 rework/lessons；预算只做启动前估算不做运行中累计。
- **判重**：`reviewer uses a different agent from the first engineer`、`objectives must stay inside the project`、`one operation per squad can be active`、`Reworks (\`--rework CALLSIGN\`) count against that unit's record`、`RANK_WINS[i]` 全库 0；与 `wb-subagent-delegation` 既有一次性扇出/看板条款不同，本条是**常驻编制、阵型选择和测试目标驱动的胜负/复盘机制**。**提升层**：工作流（多代理阵型与 debrief）/ 可复用 Skill（小队编制与 orders/objectives 模板）。触发词：legion、relay/pincer/race/cover、objectives test commands、debrief、won/lost/end、rework lessons、never push main、costPerOp。

## r1610C-1 · Lead 只指挥不动手：推理与执行分离、线程状态只存引用不拷贝，报告必须写“跑了什么/看到什么/没查什么”，给用户只留一条按行动分组的 digest（来源：yetone/alma `docs/lead.md` 4,803 字符，2026-12-25 r1610-C 经 GitHub 实拉 https://raw.githubusercontent.com/yetone/alma/main/docs/lead.md；逐串命中 `has no tools that touch files or run programs` / `Context by reference` / `A thread's report says what it ran and what that showed` / `One digest` / `Done` says that a thread stopped, not where its work is / `a failure older than a day is left alone` / `The answer is the user's`）

- **事实：lead 是一个只指挥不干活的会话**——它想目标、拆子问题、起 threads、发追问、等待、读结果、向人汇报；**没有任何能碰文件或跑程序的工具**（Bash 只允许 `alma` 与文本过滤命令 `head/tail/grep/jq/wc/sort/cat/echo/printf/sed -n/date/sleep`，且不许重定向写文件）。每件活在自己的 thread 里执行：独立上下文窗口 + 独立工作副本，跑在代码所在机器；thread 可为 Alma 聊天，或 herdr 上的 Claude Code/Codex/pi/omp/Amp/OpenCode/Devin/Antigravity/Grok Build（可以是另一台配对电脑）。每个会话状态只有一个 owner：thread 的 transcript 留在原地，lead 只持**引用** `alma:<id>` / `herdr:<pane>` / `herdr:<computer>/<pane>`，从不复制内容；需要细读时按引用 `alma lead read <thread> [--limit 20]` 按需取最近消息，交接 brief 里写明源引用让下一 agent 自己多读。
- **状态与报告**：thread 状态 `starting/working/needs_you/done/idle/error/stopped/missing`；`needs_you` 统一承载 AskUserQuestion、工具审批、编码 agent 屏幕上的选择。监控器每 5 秒查一次所有未归档 thread：进入 `done/needs_you/error/stopped` 且未被 `wait` 报过，就一次性把停下的 thread 与最后回复推给 lead（8 秒内多个停止合并一条；避免lead正在忙时打断，等空闲再起 turn）。长回复只发开头+结尾（≤3000 字符，多条同时停会缩短）——因为结尾才是“检查了什么/在哪提问”所在。**thread 报告必写：改了什么、查了什么（每条命令/步骤及其显示结果）、什么没查及原因**；lead 对照 brief 读，缺证据就打回。`done` 只代表线程停了，不代表活完了：PR 另行标 `phase` = `review`（PR 开着）/`merging`（检查过自动合并）/`settled`（已合/关或提交进默认分支）/`ci_failed`（CI 挂了且线程修不好，客户端按 needs you 计数）。PR 由线程消息里提到的链接或分支定位；CI 失败只回给跑在 lead 模式的线程、且只回 3 次，仍失败转 `ci_failed`；超过一天的旧失败不自动回灌。lead 若一直不报，PR 轮询降频（有人看每 20s，lead 使用中每 1min，否则每 5min；合并后不再查）。
- **给人只有一条 digest**：lead 把所有 thread 按“需要你 / 已完成 / 运行中”分组，用一条完整可独立阅读的消息代替上一条，不刷屏；如果带问题，要同时给每个选项会导向什么。`needs_you` 的 `ask` 是统一结构（`id/source/title/detail/code/danger/questions`，选项含 `allow_once/allow_always/deny/text`），**答案只能来自用户**（没有 CLI 答应命令）；提交前重新读 thread，问题已过期返 409，保证点击不落到下一个问题上；危险操作带 `danger:true`。
- **★判据：多代理系统先管住“指挥者的手”**——① lead 只留编排/读/搜工具，执行权全部下放 thread，从物理上避免它自己改代码绕过分工；② 上下文走引用+按需 read，不把全部 transcript 复制给 lead 撑爆窗口；③ 报告模板强制“检查了什么及结果/没查什么及原因”，没有证据的打回；④ 把 `done`（线程停止）与 `settled`（成果落地）分开，CI 失败单列并限次回灌；⑤ 给人只发一条按行动分组的 digest，不让 thread 通知轰炸用户。
- **★反面**：主代理一边说委派一边自己改文件；把子代理完整对话拼进主上下文；报告只写“已完成”不列命令与结果；把 thread stopped 当 PR merged；用户点“同意”打到了会话已经换题后的下一个问题。
- **判重**：`has no tools that touch files or run programs`、`Context by reference`、`A thread's report says what it ran and what that showed`、`One digest`、`a failure older than a day is left alone` 全库 0；与 `wb-subagent-delegation` 既有一次性扇出/看板/阵型分工，本条补**指挥者能力边界、引用式上下文、证据报告与单条 digest**。**提升层**：工作流（lead-thread 架构）/ 可复用 Skill（thread 报告模板）。触发词：lead、thread、ref alma/herdr、needs_you ask、what it ran and what that showed、one digest、ci_failed、phase settled。
## r1616A-3 · 工具名是原生审批契约的一部分：子代理派发与平级消息分两个工具，自动批准豁免不得扩到 peer 写（来源：omnigent-ai/omnigent `docs/session-messaging-tool-boundary.md`，SHA `2c5275b91a39ee6f4ad9798a60ce237392584c66`；逐串命中 `sys_session_send` / `sys_session_message` / `native approval` / `Server authorization and native approval are independent checks` 全库 0）

- **事实：两个消息工具承担两种语义**：`sys_session_send(session_id=..., args=...)` 是有追踪的子代理工作，完成结果回到调用者的 inbox；`sys_session_message(session_id=..., message=...)` 是发给其他自有会话的普通排队/转向消息，调用者需轮询 status/history 取答复。`sys_session_create` 建出的独立会话 `parent_session_id` 为空、只有 `created_by_session_id` 记录来源——**"建过"不等于"子代理"**。
- **审批边界**：某些 Smart Routing 配置会预批准 `sys_session_send`——Claude 放进 `--allowedTools`，Codex 设每工具 `approval_mode = "approve"`，Cursor 将其加入 MCP `autoApprove` 且不经过 Smart Routing 门。**这些框架豁免都不包括 `sys_session_message`，也不检查目标会话的父子关系**。服务器端的 owner/source/runner/feature 检查与 harness 原生审批是**独立的两项检查**：server policy 的 ALLOW 不会跳过原生权限，反之亦然。
- **为什么坚持分开**：如果为了复用而把 `sys_session_send` 扩成也能写 peer，原先的 blanket exemption 会让**平级/共享会话的写入自动获批**（例子：Pat 的私有经理可把文本写进 Pat 与 Bryan 共享的独立会话 C，而服务器 owner/source 检查都合法；缺的是 native decision）。这不是沙箱边界（无法约束有 shell 的 agent），而是**保住自动批准的作用域**。被否决的替代方案是"合一个名字但保留 blanket exemption"（服务器的 peer 闸门补不了原生审批扩权）；可选方案是"保留一个工具并按已验证目的地批准"（需跨 harness 验证目的地感知的审批管线）或"合一个工具并移除豁免"（会改变无人值守子代理的审批行为）。当前决定：**保留两个工具名**。
- **★判据/落地**：① 区分"tracked child work"与"peer message"，前者才有完成回执，后者要主动轮询；② 任何自动批准/豁免都以**模型可见工具名**为作用域，给工具扩语义等于给所有调用方扩权，必须改名或重建审批；③ 扩展自动批准工具前先验证：Chat 与 terminal 两条路径的拒绝都真的拒绝、拒绝后不产生目标事件、子完成/唤醒仍工作、查找失败不批；④ 列出各 harness 的豁免配置在哪（Claude `--allowedTools` / Codex `approval_mode` / Cursor `autoApprove` + CLI config），别以为服务器策略是唯一闸门。
- **★反面**：让 `sys_session_send` 顺便支持 peer 发送仍沿用自动批准；把用户配置里的 "allow" 理解为服务器已授权；把共享会话的 owner 校验通过当成"对方会看到权限审批"。
- **判重**：`sys_session_send` / `sys_session_message` / `native approval` / `Server authorization and native approval are independent checks` 全库 0；与既有"子代理回传/审批卡"条互补，本条补**工具名即审批契约、框架豁免范围与合并工具导致提权**。**提升层**：工具（审批作用域）／工作流（子代理与 peer 消息分流）／可复用 Skill（自动批准工具扩容检查）。触发词：sys_session_send、sys_session_message、worker inbox、--allowedTools、approval_mode approve、MCP autoApprove、destination-aware gate、native consent。
