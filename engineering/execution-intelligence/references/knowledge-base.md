# execution-intelligence 知识库（原文逐串存档）

## r1149C（Claude Code《Workflows · Resume after a pause》`https://code.claude.com/docs/en/workflows`，2026-12-07 实拉，Markdown 45,578 字符）

- `Resume a paused run from /workflows by selecting it and pressing p.`
- `If agents from the stopped run haven't exited yet, Claude Code refuses the relaunch until they have, so a second copy of those agents can't run alongside them.`
- `Claude Code replays the run in the order agents start, and each agent either returns its saved result or runs again:`
- `Completed: returns its saved result. The first agent whose prompt differs from the previous run, because you edited the script or an earlier agent returned something different, runs again, and so does every agent after it, even ones that completed.`
- `Still running when you stopped: starts over. Stopping the whole run doesn't count any agent as failed.`
- `Failed: runs again, and so does every agent the script starts after it, even ones that completed. Stopping one agent alone, by selecting it in /workflows and pressing x, counts as failing.`
- `If a script starts A, B, C, and D in that order and B is Failed, relaunching returns A from cache and runs B, C, and D again.`
- `If you edit a script that started A, B, C, and D so that it starts A, C, B, and D, the second agent to start is now C ... Relaunching returns A from cache and runs C, B, and D again.`
- `If you background your session or exit Claude Code while a workflow run is in progress, the run doesn't continue on its own.`

## r1276A-3 · 双层预算闸 + 收尾保留区：任务级与单次运行级各自封顶，剩不够就不启动，进入保留区只许写回（来源：GitHub `BaaRai/ARTEX`·`README.md`，SHA `24d499c575526e23939e5c47afabca907a2bebb1`，2026-12-12 r1276A 经 GitHub contents API 实拉）
- **两级封顶**：任务级（planner + 全部 worker）与单次运行级（一个 worker run）各有 token/turn 上限；不是「一个总预算管到底」。
- **启动闸用「剩余 ≥ 估算」**：`a worker is not started when the remaining budget cannot cover it`；估算取已完工 worker 的均值，没有历史时回落默认 `50,000 tokens and 10 turns`。
- **预留收尾区**：reserve = `the larger of 5% and 20,000 tokens, and 2 turns`；进入后 planner 只写总结与终判，`workers may only write back`——保住「有结论」而不是「跑到断气」。
- **超预算直接定终态**：`past the task budget plus the reserve the final goal judgment is skipped`，任务以 timeout 收，不再花一次终判的钱；被恢复的任务若已在 reserve 内 `does not get another worker`。

## r1276C-2 · 唤醒队列合并 + 预算按「已记录消费」结算：硬停会迟到，警告阈值要提前（来源：GitHub `paperclipai/paperclip`·`README.md`，SHA `0bfdad1a5c6be0b1625860c7525beb04bed99f7e`，2026-12-12 r1276C 经 GitHub contents API 实拉）
- **唤醒要合并不是排队**：`wakeup queue with coalescing`——同一目标的多次唤醒压成一次执行，避免「改了 5 个文件触发 5 次跑」。
- **两档预算：警告 + 硬停**：`warning thresholds and hard stops`；硬停才是终态，其他都只是提醒。
- **硬停会迟到**：`Enforcement uses recorded spend; usage reporting and in-flight work can delay a stop`——计费靠已上报的消费，上报有延迟、在途任务还在烧，所以「到线即停」是幻象；把警告阈值设在离硬停还有一次完整运行的距离。
- **落地**：唤醒层加去重键（目标 id + 变更集哈希），同键未消费的唤醒直接合并；预算层设 80% 警告 / 100% 硬停，并在 80% 时就停止开新步骤，因为最后一步的钱已经花出去了。


## r1283A-3 · 人工审批节点要开"双向服务接口"：外部系统能查待办、取表单、提交并恢复执行，Console 路径并行保留（来源：dify.ai《Dify 1.14.1: Workflows Become a Team Asset》12,582 字符 + 《Smoother Approvals, Clearer Visibility》9,441 字符，2026-12-13 r1283A 实拉；逐串命中 `we provide a HITL Service API so external systems can drive these steps directly` / `External tools can query pending tasks, retrieve form data, and submit approval results to resume workflow execution` / `The original approval interface in the Dify Console is still available, and both approaches can be used in parallel` / `Each request also carries the business details needed to make a quick call, such as what is currently on file, what is proposed to change, and why` / `Standalone approval forms verify the recipient's identity before accepting a decision` / `check delivery records anytime, to see whether a request failed to send or is simply waiting on a reply` / `approve/reject/escalate choice instead of a text box`；全库 `HITL Service` 0、`pending tasks` 0）

- **★审批不是"发一条通知"，是一组可被外部驱动的接口**：查询待办、取表单数据、提交结果**并恢复执行**（`query pending tasks, retrieve form data, and submit approval results to resume workflow execution`）。→ 判据：只把消息发到 IM、让人点完再手工回来推进的，不算审批集成；缺"提交后自动恢复"这一环，流程就断在人身上。
- **★两条驱动路径必须并行**：Console 原生入口仍保留（`both approaches can be used in parallel`）。→ 判据：接了外部 API 就删掉原入口，会把"API 挂了没人能批"变成单点故障。
- **★审批请求自带三要素：现状 / 拟改 / 原因**：`what is currently on file, what is proposed to change, and why`。→ 判据：审批卡上缺任一项，审批人必然回头问背景，等于把一次审批拖成一次往返；三要素要由系统从数据里取，不要让人手填。
- **★送达也是审批的一部分：先自测再上线，之后可查投递记录**：`check delivery records anytime, to see whether a request failed to send or is simply waiting on a reply`。→ 判法：上线前给自己发一条测试消息；"没批"要先分清是**没送到**还是**送到了没回**，这两种故障的修法完全不同。
- **★身份核验与结构化选项**：独立表单在接受决定前**核验收件人身份**（`only the intended owner can sign off`），选项用 `approve/reject/escalate` 下拉替代自由文本，附件支持文件上传。→ 判据：自由文本框会让"批了但没批清"成为常态；结构化选项同时让下游能机器判定。
- **与既有条分工**：`execution-intelligence` 已有 r1282C-3 人工确认节点四机制（何时停、给谁看、留下什么、怎么继续）；本条补**接口双向性与送达可观测**，重叠约 45%，独有增量 >50%。
- **提升层**：工作流（人工节点接口契约）／工具（HITL API 三动作）／可复用 Skill（审批卡三要素 + 送达记录）。触发词：HITL Service API、pending tasks、resume workflow、delivery records、approve/reject/escalate、identity verification。

## r1288B-2 · 一次 API 调用的结果要按"节点锚点"取，不能按"最后一个输出"猜（来源：Langflow《Run Flow》`docs.langflow.org/api-flows-run` 19,618 字符 + 《Publish》`docs.langflow.org/concepts-publish` 20,959 字符，2026-12-13 r1288B 实拉；逐串命中 `output_component` / `If you are parsing the response in an application, you most likely need to extract the relevant content from the response, rather than pass the entire response back to the user` / `the flow is executed as a batch with optional LLM token response streaming` / `The snippets do not include` `session_id` `with the request, but the response includes one`；全库 `output_component` 0、`stream=true` 0）

- **★响应是嵌套的"节点数组"，取值路径要先钉锚点**：`POST /api/v1/run/$FLOW_ID` 返回 `outputs[] → 每个节点的 outputs[] → results.message.text`。→ 判据：**多输出节点时不能盲取 `outputs[0]`**；要指定 `output_component` 明确"我要哪个节点的输出"，否则流程一加节点顺序就变。
- **★官方明说"别把整个响应回给用户"**：`you most likely need to extract the relevant content from the response, rather than pass the entire response back to the user`。→ 判据：**响应是程序契约不是展示文本**——整段回吐既灌脏上下文又暴露 `flow_id`/`session_id`/组件 id。
- **★`stream=true` 是"批执行 + 可选 token 流"，不是把作业改成流式**：`the flow is executed as a batch with optional LLM token response streaming`。→ 判据：**要流式只影响首 token 观感，执行仍是整批**；把它当"后台异步作业"会误判超时与失败语义。
- **★会话续接要显式带 `session_id`，响应给的不代表下轮自动用**：`The snippets do not include session_id with the request, but the response includes one`；不带就是新会话。→ 判据：**"上下文断了"先查请求有没有带 session_id**，别去查模型记忆。
- **与 `r1288A-2/A-3` 分工**：那两条管幂等与并发配额；本条管**读结果的锚点、回吐边界、流式语义与会话续接**，重叠 <20%。→ **提升层**：工具（API 调用契约）／工作流（解析与续聊检查单）。触发词：output_component、outputs 嵌套抽取、别整段回吐、stream=true 仍是批执行、session_id 不自动沿用、flow_id 别外泄。


## r1309A-3 · 确定性子过程封成 flow tool（来源：Activepieces《Agent Tools》2026-12-14 实拉）
- 原文：`When part of a job has to happen the same way every time, build that part as a flow and hand it over` / `The agent chooses the moment. The flow guarantees the steps.`
- 分工：择时与选择归模型、步骤一致性归流程；提示词叮嘱步骤不如结构封装。
- 封与不封：顺序固定+不许即兴+需要回滚 → 封；需要判断与取舍 → 留给 agent。
- 与 r764C 动态工作流（多 agent 编排脚本）分工：本条是单步骤包复用成工具。触发词：flow tool、most underused。

## r1312A-3 · 长跑线程 runaway 判定表与"无告警行≠干净"（来源：gstack runaway-stopper/SKILL.md，SHA 18f06df5…，2026-12-14 实拉）
- 阈值：常驻线程 250M own tokens（=总量−子代理）或活跃 3 天→轮转，200M 预警；子代理 50M 停查；空转唤醒 >最近 40 轮 25%；每 PR 审查 >2 轮；crew 线程 PR 未落地不因 token 轮转，500M 仅 check-in 一次。
- 花费拆两笔：`cold_extra_spend`（5 分钟缓存过期冷启动）与 `empty_spend`（空转唤醒），另有每次唤醒定价扫描。
- 无 `RUNAWAY:`/`SWEEP:` 行＝扫描没跑成，不是干净；`RUNAWAY_INPUT:`/`FETCH_FAILED:` 算"没读到"，须重取重跑，不许记 OK。
- `DEFER:` 压过轮转（PR/合并/ship 中不动）；只停自己的子代理；轮转归档权归属主。
- 防复发：每待办只一个 wait（全等用 `return_when: all`，子代理完成自带唤醒）；无事可决直接 `end_turn` 不发进度话；程序只返回下一步要用的行、大输出落文件；自动化每次起新线程跑完自归档。触发词：runaway、own tokens、250M、空转唤醒 25%、cold_extra_spend、DEFER、扫描失败≠干净。
## r1314A-3 · 会话状态双通道与压缩重试世代（KB 镜像）（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/agent-lifecycle.md`，SHA `49572fc9ef4fd14d1ad439a4c457696c3b5098f5`，2026-12-14 r1314A 实拉）
- 可重放事实（消息/工具调用与结果/请求头与上下文）只落 `session/event`；实时状态（队列/状态/拦截/纠偏/错误）走 `agent/*`；要重演就只订前者。
- 成功调用落 `assistant/message`（含空内容与 max-tokens 结束，内嵌计时流），空内容不进派生历史；失败/重试/取消/流错误无对外消息落 `assistant/attempt`；进程结案前硬死则无持久 attempt。
- 准入用已备好的调用能力同步判定：异步阶段被取消，系统与用户消息都不提交。
- 压缩：压力(pre-step)/溢出(request-error)两触发，先剪工具结果再选摘要；仅当剪枝或摘要推进替换世代才重试，否则原错误为权威；重试在 open step 内、不重跑装配与前置。
## r1315B-1 · 会话数据只有一条读路径：投影读、miss 显式、引用计数回收、增量批量发布（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/defensive-patterns/conversation-and-session.md`，SHA `d78d5c89cbb3fb50367f910fb41c4cfb35662bd1`，2026-12-14 r1315B 经 GitHub 工具实拉全文；逐串命中 `Projection is the only read and compute path` / `A cache test whose else branch opens the complete log is the violation` / `the predicate is refCount == 0 && inflight == 0` / `never enumerates which Sessions may be reclaimed from business state` / `never publish immediately and never recompute in full` / `does the engine contain a business condition`；全库 `projection` 0 · `refCount` 0 · `animation-frame` 0）
- **★两个答案会漂移**：客户端在渲染位置读投影值，不自己拉会话日志；属于会话的计算注册成投影单元并发布结果，不在读者触发时临时算。→ 判据：组件自己 fetch、或"读者来了才算"，就是第二条读路径。
- **★缓存未命中是一个显式状态**：返回 `{kind:'cached'}|{kind:'unknown'}`，由调用方决定怎么处理；"没有缓存就读完整日志"的 `else` 分支会让每次 miss 都付全量代价。没有"小会话可以全读"的例外，也没有审批人。
- **★持有与回收只有一个谓词**：`refCount==0 && inflight==0`；靠枚举业务状态判断"哪些会话可回收"必然漏——每新增一个状态就得改一遍枚举。模块级 Session 对象或全局 current id 会把持有者藏起来，回收方无法审计。
- **★高频流式增量算、批量发**：一个 chunk 只算受影响子树的增量，发布走合并策略（如 animation-frame），禁 `immediate` + 每 chunk 全量重建；只有结构与终态变更可以 immediate。
- **★共享引擎不带业务分支**：引擎只认调用方算好的枚举（grouped/standalone/reply），业务判断留在 caller；新增枚举值才是被支持的扩展方式。
- **分工**：r1314A-3 管事件落盘与世代压缩；本条管**读路径、回收谓词与发布节奏**。→ **提升层**：模型（单一路径）／工具（投影单元与发布策略）／工作流（miss/回收判据）／可复用 Skill（三问：谁读、miss 算什么、谁回收）。触发词：Projection、single read path、explicit miss、refCount && inflight、batched publication、no business branch。

## r1316B-3 · 依赖成本在调用点算账：频率对得上事实变化率，超时要真能生效，mock 抹掉什么就得真跑什么（来源：GitHub `paperclipai/paperclip`·`rules/runtime-dependency-boundaries.mdc`，SHA `8f80f69e7448311fed20811fc1e4a52b3c2fca36`，2026-12-14 r1316B 经 GitHub 工具实拉全文；逐串命中 `Reading a small result does not imply a cheap operation` / `Match repeated work to how often its underlying facts can change` / `Account for calls inside loops and repeated requests` / `verify that it can take effect while the operation is running and account for work that continues after the caller stops waiting` / `Check whether mocks remove the behavior being relied upon, such as timing, contention, cancellation, persistence, or external side effects` / `Identify the consequential assumption introduced by the change and choose evidence that could disprove it` / `an exhaustive environment matrix is unnecessary`；全库 `事实变化率` 0 · `读小结果` 0 · `放弃后仍在跑` 0 · `受控故障` 0）
- **★读小结果 ≠ 廉价操作**：先立清这个依赖到底做什么——**是否阻塞共享执行、多久跑一次、成本随什么增长、怎么失败怎么停**；行为没确认就拿实现/文档/实测当证据，不靠印象。
- **★重复频率要对得上事实变化率**：底层事实一天变一次，就别每个请求都去查；**循环里与重复请求里的调用要单独计数**，别被"单次很便宜"骗过去。
- **★依赖慢或挂掉时，无关工作必须仍可响应**：可用性边界按"谁会被它阻塞"划，而不是按谁调用了它。
- **★超时/取消要验证"运行中真能生效"**：设了超时不等于停了活；还要把**调用者放弃后仍在继续的工作**算进账——否则取消只是把等待搬到了后台。
- **★取证只取那个能推翻设计的假设**：先点名这次改动引入了哪个"若为假则设计塌"的假设，再选可能证伪它的证据；**mock 若抹掉了所依赖的行为（时序、竞争、取消、持久化、外部副作用），就换代表性真实依赖，或用保留该行为的受控故障**。
- **★验证受影响契约，不只是返回值**：包含"必须保持可响应的无关工作"；覆盖与改动成比例——**不为每次改动建全环境矩阵**。
- **★反触发**：读已加载的 map、纯值变换不要求依赖失败测试；化妆性编辑不触发本条。
- **分工**：r1314A-3 管事件落盘与重试世代；本条管**调用点的成本核算与反伪证取证**，重叠约 30%。→ **提升层**：工具（调用点成本清单）／工作流（改动前先答"频率/阻塞/失败"三问）／可复用 Skill（一问：哪个假设被推翻了设计就塌）。触发词：call-site cost、fact change rate、loop call count、cancellation takes effect、work after abandon、disproving assumption、controlled fault、proportional coverage。

## r1317A-2 · 运行区间按"你拥有的那段"记账，取消原因是类型化输入（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/core.md`，SHA `c0ec04801e8b2489c0cdda7de2b66b382e0d751e`，2026-12-14 r1317A 经 GitHub 工具实拉全文；逐串命中 `whenIdle() observes the whole agent, so callers may call a receipt-to-idle interval a run only when they explicitly own that interval` / `running ... may span consecutive queued turns; it does not prove a turn is still open` / `followup() returns no handle: its MessageId identifies durable inbox insertion, claim, and discard facts, not a later assistant output or turn ending` / `The first cause wins for that activity` / `a signal grants cooperating listeners no classification authority` / `Queue-write failures still abort the activity and propagate to the caller` / `keepInbox preserves pending work`；全库 `whenIdle` 0 · `取消原因` 0 · `keepInbox` 0 · `首因` 仅 1 处属记忆首因效应、语境异）

- **★记账区间要属于你**：`running` 是驱动器的整段排空区间，可能横跨多个排队回合，**不证明某一回合还开着**；`whenIdle()` 观察的是整个 Agent——只有显式拥有"收据→空闲"这段区间的调用方，才能把它称作一次 run。→ 判据：**拿全局空闲当单次运行结束 = 把别人的尾巴算进自己的时长**。
- **★回执不是句柄**：`followup()` 返回的 `MessageId` 只标识"入箱 / 被领取 / 被丢弃"这三个持久事实，**不标识之后的模型输出或回合结束**；要判完成就去看回合终结事件，不要盯消息 id。→ 判据：**消息 id 到期 ≠ 任务完成**。
- **★取消原因是类型化输入，且首因生效**：`{user | parent | hook | disposed}` 由同进程的强类型对象携带；`AbortSignal.reason` 只是运行期引用，**不授予监听者分类权**；同一活动先到的原因胜出，终态 `turn/end` 记 `aborted` 并带上该原因。→ 判据：**从 signal 反推"谁取消的"= 猜**；不记原因就没有归因依据。
- **★取消可选保留队列，失败必须冒泡**：`keepInbox` 只中止当前回合、保留未开始与排队工作；队列写入本身失败时**活动照样中止并把错误抛给调用方**，不许吞掉当成"取消成功"。→ 判据：**"取消了但还在跑"与"取消时丢了队列"都是记账污染**。
- **分工**：r1316B-3 管调用点依赖成本（频率 / 阻塞 / 放弃后仍在跑的工作）；本条管**运行区间归属与取消语义的记账**，重叠约 25%。→ **提升层**：工作流（run 区间定义与终态记账）／工具（原因枚举与 keepInbox 选项）／可复用 Skill（三问：这段区间归谁、谁取消的、队列保住了吗）。触发词：whenIdle whole agent、owned interval、MessageId is not a handle、first cause wins、signal.reason no authority、keepInbox、queue-write failure propagates。

## r1322B-3
- **★整表替换 ⇒ 条目不需要稳定身份**：每次写都整表覆盖（last-write-wins），所以条目**刻意不带 id、优先级、activeForm**；要改一条就整表重写。→ 判据：**给整表替换的条目发 id = 引入一套没人维护的稳定标识**；反过来，**要稳定身份就别用整表替换**（两者不能兼得）。
- **★三态就是完整生命周期，够用就别加**：`pending / in_progress / completed` 覆盖模型与界面都需要的可移植状态；并行工作允许**同时多个 `in_progress`**。→ 判据：**加 blocked/waiting 等第四态 = 每多一态就多一套谁来迁移的规则**。
- **★清单事件只存整表快照**：log-only、带完整替换列表，回放直接得到最新清单，不靠增量补丁。→ 判据：**增量补丁式清单 = 丢一条事件就永久错位**。
- **★提醒默认关、按步数计时、只推有界摘录**：`reminder.enabled` 默认 false（`dsh-base` 里也是关的）；开启后走 **host-only 投影**而不是客户端投影；触发条件是“清单仍有未完成项**且连续 `intervalSteps` 条 assistant 消息没变**”，推送内容是“维护指引 + **以第一个未完成项为中心的有界摘录**”。→ 判据：**每次模型步都提醒 = 噪声；推整张清单 = 用维护提示挤掉工作上下文**。
- **★重置与解除条件要写死**：后续一次 Todo 写入或提醒成功送达都会**重置计时间隔**；清单变成全部完成或空则**解除**提醒；此外还要求该 Agent 作用域内 `todo_write` 可见。→ 判据：**只在“没变”上计时、不在“写过/提醒过”上重置 = 同一个清单被反复催**。
- **分工**：`meta/knowledge-governance` r955B-3 管窄接口的列表参数覆盖风险；本条管**任务清单的身份模型与提醒契约**，重叠约 15%。→ **提升层**：工具（整表快照 + 三态）／工作流（提醒按步数计时并重置）／可复用 Skill（三问：这张表会不会被整表覆盖、状态够不够迁移、提醒的解除条件是什么）。触发词：whole-list replace、no stable identity、three-state lifecycle、opt-in reminder、host-only projection、bounded excerpt、restart on write。

## r1322C-2
- **★“子代理说了什么”只认最后一条非空 assistant 消息**：空内容消息（含只带 usage 的消息）跳过；没有非空消息就退回累计文本流；两者都没有返回 `[]`。→ 判据：**把最后一条消息（哪怕是空的）当输出 = 收工时拿到空交付却以为成功**。
- **★请求了结构化输出不等于有结构化结果**：`outputSchema` 只约束“成功捕获时”的形状；子级失败或没产出合法捕获时，provider 可以以 `stopReason:'error'` 结束。→ 判据：**拿到 structured 缺失就判“provider 违约” = 把合法失败当 bug**。
- **★子级的失败不让结果 Promise 拒绝**：模型/传输失败以 `stopReason:'error'` **resolve** 出来，由消费方映射成 `isError` 工具结果；只有接缝表示不了的基础设施故障才 reject。→ 判据：**子级失败 reject = 调用方靠 catch 判业务失败，错误分类全糊**。
- **★清理失败不覆盖已定稿结果**：结果已捕获时，`dispose()` 单独报失败、生命周期事件报 error，而激活结果与父通知保留原结果。→ 判据：**清理失败就抹掉结果 = 干完了活却报告没干**。
- **★诊断文本有卫生边界**：provider 写的 `diagnostic` 不得含工具入参、文件内容、环境值、凭证、原始协议负载，长度上限 4096 UTF-8 字节，且与 `output` 分开呈现。→ 判据：**把原始请求塞进 diagnostic = 凭证与用户文件随错误一起外泄**。
- **分工**：`wb-execute-discipline` 与 `wb-artifact-verification` 已立“stopReason 双场景”“伪工具调用”等输出护栏；本条管**子代理交付的定稿口径与失败通道**，重叠约 20%。→ **提升层**：工具（结果定稿与错误分型）／工作流（失败不进 catch 分支）／可复用 Skill（四问：哪条消息算输出、结构缺失算不算违约、失败走哪个通道、诊断能写什么）。触发词：last non-empty message、usage-only skipped、schema not guaranteed、resolve not reject、cleanup preserves result、diagnostic hygiene 4096。

## r1323B-2 · 观察面只发数据快照：拿不到取消/释放能力、结果值故意不发、每个监听器各拿一份克隆（来源：同上 `docs/subsystems/workflow.md`，SHA `3ff585b05146ff68928e78bde433450507796673`，2026-12-14 r1323B 经 GitHub 工具实拉全文；逐串命中 `observe-only emits carrying DATA SNAPSHOTS` / `every payload starts with `WorkflowRunInfo` (id + meta), never the live `WorkflowRun`, so a subscriber cannot gain `cancel`/`dispose`` / ``workflow/end` deliberately omits the result value` / `a listener observing outcomes must not receive a mutable alias of the caller's result` / `a throwing subscriber is logged, never propagated, and cannot starve the listeners registered after it` / `every listener receives its own payload clone, so mutating it corrupts neither the engine nor other listeners` / `Fired when WorkflowRun.result resolves` / ``workflow/end` fires exactly once as the result settles`；全库 `payload clone` 0 · `监听器失败` 0 · `只发快照` 0 · `观察者` 78 处均指 UI/遥测旁观者，无“事件载荷不得携带活对象与结果值”的口径）

- **★事件载荷是快照，不是活对象**：每条 `workflow/*` 载荷都以 `WorkflowRunInfo`（id + meta）起头，**从不携带活 `WorkflowRun`**——订阅者因此拿不到 `cancel`/`dispose`，观察面无法反向控制系统。→ 判据：**把 run 句柄塞进事件**＝任何日志/UI 订阅者都顺手能取消别人的运行。
- **★结果值故意不发**：`workflow/end` 给停止原因、错误与计数，**唯独不给 `value`**——观察结果的监听器不许拿到调用方结果的**可变别名**。→ 判据：**事件里带返回对象**＝监听器改一下就把调用方的返回值改了，而且没有任何地方能发现。
- **★每个监听器各拿一份克隆，抛错只记日志**：单个订阅者抛异常被记录、绝不向上传播、也不会饿死后面注册的监听器；每次投递各自一份 payload 克隆，改坏它既不污染引擎也不污染他人。→ 判据：**全量广播同一个引用**＝一个订阅者改了字段，其他订阅者与引擎看到的是同一份已被污染的数据。
- **★`workflow/end` 恰好一次，且以 result 落定为触发点**：结果 settle 才发，取消/错误路径同样发一次；不存在的成员配对就不发这对事件（发出 start 但 provider 从未发布子 run 时 start/end 都不发）。→ 判据：**收到 start 就当子任务已存在**＝统计与展示里多出一条从未跑过的子任务。
- **分工**：r1318C-3 管用量字段三段不相交、r1322C-2 管结果定稿口径；本条管**观察面的事件载荷边界与投递隔离**，重叠约 20%。→ **提升层**：工具（事件发布 API 的形状）／工作流（UI/遥测只读不控）／可复用 Skill（三问：载荷里有活对象吗、带结果值了吗、一个监听器坏了会拖死别人吗）。触发词：observe-only data snapshot、never the live run、omits result value、mutable alias、per-listener clone、contained listener failure、end exactly once。

## r1324A-1 · 变更抑制靠引用相等：apply 返回同引用、view 复用引用、事件级回调只在真变化时发（来源：docs/subsystems/session-projection.md，SHA 40f8fa71）

- **★不关心的事件必须返回同一引用**：纯折叠函数对与自己无关的事件**原样返回上一步的 state 引用**，`Object.is` 相等即下游零工作量；读面只对"被选中的 key"做计算，不带选择才全量折叠。
- **★对象型视图必须复用引用才能抑制发布**：每次状态引用变化只算**一份**缓存的原始 view，只有在 `Object.is` 变化时才通知变更流；对象型 view 若每次新建对象，内部状态微变也会持续发布。view 出场前还要过 `viewSchema` 校验。
- **★事件级回调只在"真有客户端可见变化"时发一次**：一个事件驱动完全部单元后，若至少一个客户端可见单元的原始 view 变了，才回调一次，携带注册序的全部变化；一个都没变就**完全不发**。某个订阅者抛错不影响同批其它订阅者，它们仍收到抛错前的 changes。
- **判据**：把"没变"当成"变了"发出去＝订阅方永远在被无效唤醒；把"变了"当"没变"＝观察面静默丢更新。只有引用相等这一条界线能同时挡住两边。
- **分工**：r1323B-2 管"发出去的载荷是快照且各拿一份克隆"，本条管**何时根本不该发**；重叠约 25%。→ **提升层**：工具（变更检测与订阅面）／工作流（重绘与通知收敛）。

## r1324B-2 · 批量读的错误模型：单条失败留本地、取消才整体失败，观测必须原子（来源：docs/subsystems/session-query.md，SHA 1de45c10）

- **★批量操作失败与取消的处置相反**：一次批量标题读取，对每个**唯一**请求 id 各返回一条有序结果（按首次出现顺序）；单条解析/折叠失败只在它自己的结果里 `rejected` 并带原因，其它 id 照常 fulfilled；而**取消是整体 reject**——取消不是"这条没读到"，是"这次调用作废"。
- **★原子观测：header 与 events 必须来自同一次观测**：任何需要"证明这条数据属于这个会话"的读，header 与内容都要取自同一 corpus 观测，不能各读一次；否则并发切换源时会出现"标题是 A 的、正文是 B 的"。
- **★对外用 Header 而不是可用性标志**：事件窗口读返回 header 本身，让"目标存活"独立于"持久化是否健康"；可用性标志只用于列表记录（live / persisted / formatStatus 三个独立字段）。
- **★跨会话列表与单会话搜索的成功形状不同**：单会话搜索必须回带目标 header（零命中也要），跨会话搜索结果按会话分组、每组带最强命中事件；把两者做成同一个返回形状会逼调用方猜上下文。
- **分工**：r1323B-3 管"展示记录与审计记录处置相反"，本条管**批量读的部分失败与取消语义**；r1324A-2 管单元级失败停在前缀，本条管一次 API 调用的错误模型，重叠约 25%。→ **提升层**：工具（批量 API 错误模型）／工作流（批量任务部分成功继续跑，取消才整体停）。

## r1324C-2 · 跨会话引用的坐标属于原会话，预算超限必须给可核算的省略事实（来源：docs/subsystems/session-reference.md，SHA 1fca7a82）

- **★快照坐标属于被引用会话那一代**：`capturedThroughSeq` 是**原会话**原始日志里的坐标，绝不在容纳它的会话里重新解释；`capturedFormatVersion` 记那一代，缺省即"已发布 v0"。跨代读必须显式带着这个版本，不许假定同代。
- **★截断要给能核算的省略事实**：原始条数 / 保留条数 / 省略条数 / 省略字节 / 是否截断，五项齐全；并给**完整快照的落盘定位或显式"不可用"**——只给截断预览等于让下游以为看全了。
- **★容量取自路由，缺就拒**：预览预算按目标路由的上下文容量算；模型容量或适配器缺失时用 64 KiB 兜底，其它元数据查询失败与取消一律拒绝（**不猜容量**）。
- **★取消晚到也不许发布**：取消后即使存储已经写完，也**阻止上下文发布**——晚到的成功不得补发。
- **分工**：r1324A-2 管缓存到一半失败怎么留、r1324B-2 管批量读错误模型，本条管**引用快照的坐标与预算可解释性**。→ **提升层**：工具（预算与坐标口径）／工作流（引用型 RAG 的省略可核算）。

## r1326A-3 · 完成播报要去重：`settled.awaited` 区分"已被等待者收走"与"还需主动播报"，且 turn 结束不代表名下任务全停（来源：deepseek-harness docs/subsystems/jobs.md，SHA d6c0d63a）

- **★结算事件自带"是否已被收走"**：`settled` 带 `awaited`，为真说明有 `wait` 被这次结算释放、其调用方已把终态当自己的结果拿走——**完成播报必须跳过这条**；只有 `awaited=false` 的才播报。超时或被中断的 wait **不算**已收走。
- **★turn 结束 ≠ 名下任务全停**：`job/settled` **可能晚于 `turn/end`**；SDK 单次运行结果只覆盖**它自己的观察窗口**，要看更晚的结算必须保留 Session 订阅或读持久历史。
- **★缺终态记录就记为不完整**：应用拆除可能先停事件路由或关写者（正常一次性结束、信号关闭、硬进程丢失都算），终态没落盘就是缺失——**即使活注册表报过终止，也不许补一个 finishedAt**。
- **★`producerReported` 不能当资源释放证明**：它只表示生产者用 `done` 交付了终态；forced teardown / rejection 为 false；为真也**不独立证明资源已释放**。
- **判据**：只按状态字段播报 → 同一次结算被报两遍（等待者已拿走 + 播报再来一条）；按 turn 结束宣布"后台全清" → 进程还在跑却已对用户说完成。
- **分工**：r961A-2/r965C2-2 管**钩子 handler 的等待语义**（awaited/异步观察/有界等待），本条管**任务结算的通知去重与观察窗口**，同名不同域，重叠约 10%。→ **提升层**：模型（何时可以宣称完成）／工作流（长任务收尾的播报纪律）。

## r1328C-1 · 写入的提交点只有一处：先持久化、再改内存、最后发变更；被拒与未知两种结局分开处理（来源：deepseek-harness docs/subsystems/storage.md，SHA 5a4ba61d）

- **★一次写有三个阶段，顺序不可换**：每条写先排进**该域唯一的一条写链**，到达后端持久化后**才**改内存，**最后**才发 `domain/changed`。三者顺序颠倒，就会出现"事件说改了、盘上没改"或"读到新值、重启又回旧值"。
- **★被拒≠未知，处置完全不同**：后端明确拒绝的写**不发布任何域变更**（读侧保持旧值）；写入被拒但结果未知（I/O 在原子替换之后失败）时，**必须停下来关闭后端与域、重开后再看落盘状态**，不能就地重试；后端报 `unknown-state` 时整域隔离，读与写都拒到 `close()` 释放为止。
- **★事件是通知不是事务参与者**：提交点在发出事件之前就已经过，所以监听器同步抛错只能被记录告警、不能反过来把这次已持久化的写判失败；`put` 只带新快照不带旧值，需要 diff 的消费者自己留旧快照。
- **★批量语义要逐条说清**：`delete` 删不存在的键返回 false，不写盘也不发事件（"什么都没做"必须可区分）；`deleteMany` 把存在的键作为**一个后端批次、占一个链槽**，每删一条发一个事件，被拒则全部原地不动、一个事件也不发。
- **★返回的是存储对象本身**：读出来的是存储里的对象引用而不是副本，改它不会落盘——要改只能 `put`/`update` 换掉。`update(fn)` 在它的链槽位做原子读改写，键不存在直接 `missing-key`。
- **判据**：先改内存再落盘 ⇒ 崩溃后内存与盘不一致且无从发现；把"事件已发"当"已经持久化" ⇒ 下游按事件做的派生全部幽灵化。
- **分工**：r1326A-3 的结算播报讲"任务终态只报一次"，本条讲**一次持久化写的提交点与三种结局**，重叠约 20%。→ **提升层**：工作流（写序与提交点）／可复用 Skill（被拒/未知/隔离三态处置）。

## r1329A-2 · 路径式编辑对"存储侧现值"解析：并发写者不动同一路径就不互覆盖（来源：deepseek-harness docs/subsystems/settings.md，SHA 78968880）

- **★`mutate` 的 ops 解析基准是存储里当前那份 section，不是调用方上次读到的快照**：即"把第 3 个数组元素改成 x"是在写的那一刻按库里现状定位，而不是按客户端手里的旧副本定位。两个客户端各改不同路径时可以并存。
- **★ops 按提交顺序应用，后面的 op 看得到前面的结果**：一批编辑是串行语义，不是并行合并。
- **★`unset` 一个数组索引 = 删除该元素**（后续元素前移），不是置空/置 null——想"留空位"不能用 unset。
- **★能按路径改就不要整份读-改-写**：整份回写会把并发期间别人改的其他字段一起带回旧值，属于典型的丢更新。
- **判据**：只在"确实要重置整段"时用 replace；日常编辑用路径 op，并把"重新定位"交给存储侧。
- **提升层**：工作流（并发安全的增量写）。

## r1329B-1 · 人类命令走直执行通道：不进模型回合，记账成对，没进 handler 就零留痕（来源：deepseek-harness docs/subsystems/commands.md，SHA bc64f1a7）

- **★命令由注册表直接执行 handler，不创建模型消息**：斜杠命令是"人给 UI 的指令"，不是喂给模型的一轮输入；把它当提示发出去等于白烧一轮上下文，还让模型有机会改语义。
- **★记账成对且不在回合里**：`command/run` 在调用 handler 之前追加，`command/done` 在结算之后追加（抛错/中止也结算为 error）；两条都是纯日志追加，没有回合包裹。
- **★没进 handler 就不留痕**：语法不合、命令名未注册这两种准入失败**不写任何日志**——它们从未执行过，写进去会让"执行过但没做"混进记录。
- **★两条追加失败处置相反**：`run` 追加失败要让执行**响亮失败**（不许静默继续跑）；`done` 追加失败若发生在 handler 已失败路径上则**被包含**，好让 handler 自己的错误仍是上报的那个失败——记账不许盖掉真错误。
- **判据**：日志里"有 run 没 done"= 进程崩在 handler 里；"有 done 没 run"不可能出现，出现即追加顺序被改坏。
- **提升层**：工作流（命令/提示边界与留痕完整性）／工具（失败优先级）。

## r1330A-2 · 切换预设的时序：意图事件先落、只写变化旋钮、重选零追加、鉴权先于解析（来源：同上 permission-presets.md，SHA 446bad35）

- **★一次切换先追加 log-only 的 `permission/preset`，再写旋钮**：该事件是 durable 的用户意图、只进日志不进模型 transcript（模型可见的后果由两个旋钮事件各自的消费者负责）；意图事件必须排在旋钮事件之前。两个预设共享同一套旋钮值时，只有这条意图事件能解释"用户选的是哪个包"。
- **★只写"有效值真的变了"的旋钮**：切换时先算当前有效值，再对每个旋钮单独 setter，值没变就不写；重选当前有效预设则零追加、零写入——幂等靠"先解析有效预设再比对"，不靠调用方自觉。
- **★写入口先判权再解析**：`permissionPresets/set` 声明 session 资源交网关裁决，访问控制发生在解析预设和写旋钮之前；未知预设名、非本进程 live 的会话都报 `gateway/bad-request`，两条路径都不写。持久化-only 会话被拒，是因为没有 live log 可以追加。
- **判据**：先写旋钮后补意图 ⇒ 中途崩溃后无法解释这组旋钮值是怎么来的；把"再点一次同一个预设"也记一条 ⇒ 日志被无意义事件淹没，回放还要额外去重。
- **提升层**：工作流（变更时序与幂等）／工具（写入口的鉴权位置）。

## r1330B-1 · 请求与规格分离：resolve() 在包边界补默认并封顶，执行器只吃已解析 spec（来源：deepseek-harness docs/subsystems/shell.md，SHA fadedd0c）

- **★对外接口收"半成品请求"，跨包边界前先解析**：`ShellExecRequest` 的 `workdir`、`timeoutMs`、`stdoutMaxBytes` 都可缺省，由 `ctx.shell.resolve(request)` 按实现配置补齐并夹上限，得到字段全必填的 `ShellExecSpec`；执行器只接受 spec，绝不自己再猜默认。这条是"包边界上显式优于隐式"的落地。
- **★默认权属于实现，不属于调用方**：到期策略缺省 `kill`（`onExpiry:'none'` 表示不武装 deadline，由调用方自己限定等待）、stdout 捕获预算缺省走执行器默认、stderr 保持执行器自己的上限——调用方只表达意图，不表达实现细节。
- **★同一接口按信任级分面暴露**：`stdin`、`env`、`stdoutMaxBytes` 只对可信进程内插件开放，模型面向的 bash 工具根本不暴露这些参数（模型要 stdin 就用 heredoc/管道，要更多输出就自己重定向）。不是"能力缺失"，是刻意不给。
- **判据**：让执行器自己补默认 ⇒ 两处默认漂移（工具层显示 60s、执行器实际 120s）；把 `env`/`stdin` 暴露给模型 ⇒ 可伪造受管变量、往 hook 的 stdin 注入任意载荷。
- **提升层**：工具（接口边界与信任分层）／工作流（默认值归属）。

## r1330C-1 · 发后即忘运行时的边界：不排队不重试不去重，重复投递可重复建会话，幂等责任在规则（来源：deepseek-harness docs/subsystems/webhook.md，SHA 8bc71ab1）

- **★`dispatch()` 只做三件事**：快照当前匹配的规则、各规则独立排程、在任一回调结算之前返回；单规则的抛出或拒绝被逐条隔离，不互相污染。
- **★运行时明确不拥有队列、重试、去重、执行状态、崩溃重放与完成结果**：delivery id 只记录 provider 给的标识，既不存也不拿来去重；重复投递可以建出重复会话。**幂等要么在 provider 侧做、要么在规则里做，不能指望运行时**。
- **★唯一的活动操作表是私有的 teardown 记账**，随进程消失。"这次到底处理完没有"在外部不可见，需要可观测就得自己落状态。
- **★注册卸载顺序有讲究**：先移除规则再 abort 并 drain 其活动调用——卸载中的代码不会收到新投递；规则里的异步工作必须观察 signal，否则 drain 等不到。
- **判据**：把发后即忘入口当可靠消息队列 ⇒ 丢一次永久丢；去运行时里找"已处理"表 ⇒ 它故意不存在。
- **提升层**：工作流（入口契约与幂等归属）／工具（回调生命周期）。

## r1331A-1 · 采集流的尾截语义与 spill 分流：内存只留尾段，全文归档可选且超限整份作废（来源：deepseek-harness docs/subsystems/subprocess.md，SHA eeae0dec）

- **★内存缓冲只保留流的尾部**：`CollectedOutput` 的 `text` 永远是 TAIL，溢出丢的是头部；`truncated` 必须显式告诉调用方"你手上的不是全文"，`spillPath` 只在完整流真的可恢复时才给——三件套缺一件就会把残段当全文用。
- **★spill 自身有总上限，超限就整份作废**：归档文件也有 `maxBytes`，一个超过上限的流会丢弃它那份"本来就不完整"的 spill。规矩是：宁可没有归档，也不留一个自称完整、其实只写了一半的文件。
- **★spill 是可选项，按消费方选形状**：诊断尾（语言服务器的 stderr）只开 collect 不开 spill，内存留尾、不落任何文件；批处理（bash 工具那种）才开 spill 换全量可恢复。同一个采集器两种形态，不搞"一律落盘"。
- **与 r1330B 的增量关系**：那里讲"怎么读"（消费式游标与非消费偏移），这条讲"截断时存什么、存不存、存坏了怎么办"——读取语义与归档语义分开。
- **判据**：只给 truncated 不给 spillPath ⇒ 调用方无法补全；给一份超限 spill ⇒ 事后按它复盘会得出错误结论。
- **提升层**：工具（截断与归档契约）／工作流（按消费方选采集形态）。

## r1331C-2 · 交付是 best-effort：游标标"已交出"不标"已送达"，接收方按三元组去重（来源：同上 session-telemetry.md，SHA 4b99fc8f）

- **★游标语义是"已交出"，不是"已送达"**：崩溃与重载窗口会丢记录，新对象重放与 SDK 重试会重复；因此接收方必须以 `(session.id, session.format_version, event.seq)` 三元组去重。**投递保证与去重责任分属两端**。
- **★起点语义分四类**：新 fork 从子自有后缀起（含继承标记与 fork 收尾），恢复会话从已存前缀之后起，同一对象再次被采用从上次游标续，只有显式 `includeHistory` 才带完整前缀。判据：假设"每次都从头全量重发" ⇒ 每个新 fork 把父历史重报一遍，账单爆炸。
- **★进程内流不进持久账本**：`agent/assistant-stream` 这类逐帧数据不进入持久 feed，只有规范会话事件进——实时观感与可回放账本分属两层，混层会让重放出现半截帧。
- **判据**：拿"发出去了"当"收到了" ⇒ 审计缺口出现在被重载吃掉的那段；把帧当事件 ⇒ 恢复时拼出无主消息。
- **提升层**：工作流（交付与恢复语义）／工具（去重键与历史开关）。

## r1332A-2 · 一条会话只允许一个进行中的 send，但输出有两个读者：消费游标与终态视口（来源：同上 terminal.md，SHA 12eab2f3）

- **★每 PTY 会话同时只接受一个 active send**：operation 同时提供 consuming 的 `readOutput()`（后台任务增量消费，每次只拿上次之后新产出的）和一次性的 `done`→`TerminalSendResult.viewport`（结算时仍留在操作里的有界增量）。两条路读同一份产出，但语义不同：一条是流，一条是终态快照。
- **★scrollback 是第三条读取路径**：`read()` 按 newest-relative offset + 行数翻页，有界且独立于 send 操作；`truncated` 明确区分"输出是从操作里丢了"还是"从 scrollback 里丢了"——丢在哪一层要能说清。
- **★`motd` 与 `truncated` 都是"有界"的显式表达**：`terminal_open` 返回的 `motd` 是初始有界输出，不是全量回放；`cancel()` 请求 `SIGINT`，操作结算后返回 false——已结算的操作不再有取消语义。
- **判据**：后台任务与前台共用同一个游标 ⇒ 谁先读谁把数据吃掉；不给 scrollback 分页 ⇒ 长输出只能靠放大单次结果硬撑，迟早撞上限；结算后再 cancel ⇒ 产生"取消一个已完成任务"的模糊态。
- **提升层**：工具（输出读取契约）／工作流（前台等待与后台任务复用同一操作）。

## r1332B-1 · 二进制附件只进内容寻址存储，消息与日志里只留不变引用（来源：deepseek-harness docs/subsystems/attachment.md，SHA 36fdf24e）

- **★发布时序是唯一的保证**：producer 先把字节交给附件服务，service **只有在对象持久化之后**才发布不可变的 content-addressed 引用；session event 与模型可见的附件块只带引用与元数据，**永不带** browser object URL、宿主临时路径、provider URL 或 base64 payload。
- **★提升发生在消息创建之前**：`admitPromptContent()` 在接受 Host prompt 的当场就把 base64 图片换成持久引用，所以 wire 调用方无法引用一个它没上传过的附件；host 一旦接收用户消息，其图片必须在用户事件 append **之前**落到 `<DSH_HOME>/attachments/v1`，结构化模型输出的图片同规则（persist-before-event）。
- **★暂存与持久是两段**：未发送的浏览器草稿可以只在内存、原生客户端可以暂存在操作系统临时目录；浏览器通用文件必须先持久化，才拿得到 staged prompt receipt——receipt 不是"收到了字节"，是"字节已经落地"。
- **判据**：把 data URL 直接塞进消息或日志 ⇒ 重放与审计都拖着全量字节、同一张图每次重传都是一份新账；先写事件后落盘 ⇒ 崩溃即留下指向空气的引用。
- **提升层**：工具（引用式附件契约）／工作流（先持久化后记账）。

## r1332C-1 · 定时提问的"未答"是第三种结果：pending 不是空答案、不是拒绝、不是确认（来源：deepseek-harness docs/subsystems/user-questions.md，SHA bcef2624）

- **★`{ pending: true, callId }` 是一种独立结局**：定时提问只在有界的前台窗口内等，窗口内答了就返回答案批次，否则返回 pending——**pending 只表示"这个问题仍可回答"**，它不是空答案、不是拒绝、不是确认，更不是权限；把它当"用户默认同意"是最危险的误读。
- **★计时权在 Host，前端只申请 claim**：`TimedQuestionWait` 自己持有原 deadline，只在没有 claim 时跑计时；Client 先 `attachWait` 拿到剩余时长，再用自己的钟倒数，焦点/编辑/接管时间都留在本地。最后一个 claim 撤销后，Host 恢复原 deadline；没人 claim 而到期，只 abort 前台 waterfall 的私有 signal 并返 pending，**不取消整个 Turn**。
- **★关闭面板等于不发任何东西**：关 UI 不产生答案、不产生拒绝；continued 的问题没有 deadline，保持可答直到回复被准入。
- **判据**：把 pending 归入"未完成即失败" ⇒ 用户晚点回答就被当成拒绝；由前端钟自己判超时 ⇒ 与 Host deadline 双源，交接浏览器后时钟不同步。
- **提升层**：工作流（有界等待与不打断主任务）／工具（待答状态语义）。

## r1333A-2 · 写/改守卫是"两个意图 + 版本令牌"而不是布尔开关；移动是两个效果（来源：同上 filesystem.md，SHA 4cc00537）

- **★写意图只有两态**：`createIfAbsent`（已存在即拒 `FS_NOT_OBSERVED`，**包括探后并发出现的**——发布本身必须 no-replace）与 `replaceIfVersion`（缺失或版本不符都报 `FS_STALE_VERSION`）；"不加守卫"用**省略**表达，不是第三种枚举值，避免把无条件写伪装成一个可选项。
- **★改是 provider 级原子动作，不是 read+write 拼装**：带守卫时**先验版本再字面匹配**（stale 报版本错而不是"没匹配上"），匹配、行尾归一、stale 检查、原子替换全在一个 mutation 临界区内；缺失目标两条路径都报 `FS_STALE_VERSION`。
- **★patch/delete/move 共用同一套守卫与失败码**：patch 在锁内对 LF 归一文本匹配，不匹配报 `FS_PATCH_MISMATCH`（带 hunk 行号与 `stage: context/oldLines`）；delete 与 move 的源缺失一律 `FS_STALE_VERSION`（**即使调用方没给守卫**）；move 同目标报 `FS_SAME_TARGET`，并保留源行尾与 mode。
- **★move 是"发布目的地 + 删源"两个效果，可以只成一半**：目的地已发布而删源失败时，结果是 `sourceDeleted: false` 加 `sourceFailure`；取消只在 destination staging 前检查，一旦进入 commit 就两个效果都做完再汇报。
- **判据**：把 `createIfAbsent` 实现成 stat-then-write ⇒ 并发同建可被静默覆盖；把 move 当原子 ⇒ 半成功后没有状态可汇报，调用方只能猜。
- **提升层**：工具（文件写语义）／可复用 Skill（受守卫的批量改文件）。

## r1333B-2 · 行动前事件是观察面不是拦截面：只有指针输入会等监听者（来源：同上 computer-use.md，SHA 6a4b3ebc）

- **★`cua/operation-prepare` 只在 helper 做完所有"能直接拒绝"的检查、即将动手时发一次**：提交时没有监听者就不发；helper 已拒绝的请求从不发。
- **★只有带指针输入的操作会等所有监听者结算**（或等 helper 自己的等待上限）；按键、鼠标释放等其他操作一律不等——想靠"事件里做审批"卡住一次点击，必须知道它只对指针有效。
- **★监听者拒绝只记日志、不阻止操作**；`typeText` 与 `paste` 的文本会送到每个监听者，可能含机密——这条事件通道默认是"广播 + 可读敏感输入"，不能当默认脱敏的审计日志。
- **★另一条 `cua/operation-submit` 才是审计位**：在提交给 native client、且按应用同意准入之后发一次，带 `finished` Promise（成功/失败/取消都会结算，成功的 activate/show 会回报窗口），适合做结果追踪，**不要拿它当拦截点**。
- **判据**：把 prepare 当"可拦截的审批钩子" ⇒ 键盘与释放类操作根本不等人；把文本型事件当默认可打的日志 ⇒ 密码进日志。
- **提升层**：工具（事件闸门语义）／工作流（桌面操作审计）。

## r1334B-1 · 目标有两个正交状态：durable 相位管"怎么了"，本地 activation 管"能不能再跑一轮"（来源：deepseek-harness docs/subsystems/goal.md，SHA a52ec08f）

- **★`GoalPhase`（active/paused/blocked/complete）是持久事实，activation 是进程本地事实**：前者回答"目标出了什么事"，后者回答"续跑消费者现在能不能开下一轮"；activation **永不落盘**，只经 `goal/activation-changed` 推给界面。
- **★`disarm` 只撤续跑权，不改相位也不递增 revision**：卸载驱动前先 disarm，之后由人显式 `resume` 落新的激活边——"我要卸驱动"不该用 `pause` 表达，否则目标永久停在 paused 而你以为它还能续。
- **★续跑轮次归属进事件**：每轮被接纳的用户消息写 `GoalMessageSource{goalId, revision, round}`（正整数），**只有这些被接纳的 `user/message` 推进 `roundsStarted`**；inbox 变更不影响目标状态。
- **判据**：把 activation 落盘 ⇒ 重启后自动续跑、绕过人的确认；把"卸驱动"写成 pause ⇒ 恢复要靠人手改相位，而不是靠一次 resume。
- **提升层**：工作流（长任务续跑权）／工具（状态分层）。

## r1398A-3 · 会话 ID 是调用方自填的主键：可猜即串档、历史无自动过期

- **来源**：Langflow《Session ID》（33,876 B，2026-12-17 r1398A 实拉）。逐串：`Custom session IDs can be set as part of the payload in API calls, or as advanced settings in individual components` / `the stored messages from this flow are stored in langflow.db with their respective session_id values` / `Messages can be retrieved by session_id from the Langflow API at GET /v1/monitor/messages` / `This differentiation between users per session is helpful in managing client/server connections`。
- **★判据**：用户可控 session_id 当上下文主键 = 把历史交给猜得中 ID 的人；服务端派生不可猜 ID 或按调用方身份隔离，并给历史设过期。
- **★与 r1398A-1 分工**：`off` 档仍放行 `input_value`/`session_id`，会话隔离不能算在"限制 API 字段"里。
- **提升层**：工作流（多租户上下文隔离）／工具（会话 API 契约）。

## 十三、消费者驱动契约测试 Pact（r785B｜2026-11-20 实拉）

> 与 §九「契约三问 expect/guarantee/maintain」、§十一「结果三态与对账」正交：那两节把契约定成规格，本节补「契约怎么变成可执行断言并在部署前机检」。来源：docs.pact.io 官方 Introduction + Pact Broker 页双一手 WebFetch 200 全文逐字。

- **★Pact 把契约从文字约定变成「契约样例」：consumer 测试时生成、只覆盖实际用到的通信，未用行为可自由改**：官方逐字「Pact is a code-first tool for testing HTTP and message integrations using `contract tests`. Contract tests assert that inter-application messages conform to a shared understanding that is documented in a contract」；「**Contract testing** is a technique for testing an integration point by checking each application in isolation to ensure the messages it sends or receives conform to a shared understanding that is documented in a "contract"」；「a common way of implementing contract tests (and the way Pact does it) is to check that all the calls to your test doubles return the same results as a call to the real application would」。CDC 段逐字「Pact is a code-first *consumer-driven* contract testing tool ... The contract is generated during the execution of the automated consumer tests. A major advantage of this pattern is that **only parts of the communication that are actually used by the consumer(s) get tested**. This in turn means that any provider behaviour not used by current consumers is free to change without breaking tests」；与静态 schema 之别「Unlike a schema or specification (eg. OAS), which is a static artefact that describes all possible states of a resource, a Pact contract is enforced by executing a collection of test cases, each of which describes a single concrete request/response pair - Pact is, in effect, **"contract by example"**」。⇒ 落地：§九 expect/guarantee 断言若只写文字，CCS 不得签 PASS；把它落成 consumer 侧的 Pact 测试（每次 concrete 请求/响应对即一条样例），provider 未使用字段的变更不再破坏消费者测试。与 §九 r715A「OpenAPI 无法表达不变式、须分列可自动生成断言与仅人工文字约定」直接衔接：Pact 覆盖前者，文字约定仍留人工复核。

- **★provider 自证 ≠ 集成契约：只验自己 OpenAPI 不证消费者调用正确，可「spec 完美却 break 全部消费者」**：官方 provider contract testing 段逐字「a technique for ensuring a provider's actual behaviour conforms to its documented contract (for example, an OpenAPI document). This type of contract testing helps avoid integration failures by ensuring the provider code and documentation are in sync with each other. **On its own, however, it does not provide any test based assurance that the consumers are calling the provider in the correct manner, or that the provider can meet all its consumers' expectations, and hence, it is not as effective in preventing integration bugs**」。独立二手交叉（stackpractices.com 逐字）「OpenAPI validation only checks the provider's implementation against its own spec. It catches spec drift but knows nothing about consumers. ... An endpoint can be spec-perfect and still break every consumer that expected a field the spec deprecated quietly.」⇒ 门禁两栏分开：provider-spec 一致性（静态、只防漂移）与 consumer-provider 集成契约（CDC，防真实 break）；验收必须**两边都在 CI 跑**，consumer 写的契约若无人 replay「is just a wish list」。与 §r734C「查无此对象是弱证据」同族：单边证据不作放行依据。

- **★Broker 的四件事与 can-i-deploy 门：没 Broker 就得自己写，CCS 放行以验证结果为准不以契约文件存在为准**：官方 Broker 页逐字「Contract testing is an alternative approach to traditional integration testing that gives you tests that are quicker to execute, and that are more maintainable at scale ... the important information ... is now spread out across many different builds. The Pact Broker is a tool that brings all this information back together again, and allows you to deploy with safety」；无 Broker 须自己写「ensure that your contract tests have passed successfully *before* deploying a consumer or provider application (**can-i-deploy**)」「ensure that the provider verification takes place every time a pact changes (**webhooks**)」「ensure backwards compatibility ... (**branches**/**tags**)」「allow contracts to change without breaking provider builds (**pending pacts**)」。流程逐字：consumer mock 写「requests and the expected responses to a JSON "pact" file - this is the consumer contract」，发布时「specifying the *consumer application version* in the URL, not the pact version. The broker will take care of versioning the pact behind the scenes when its content changes」；webhook 在内容变时触发 provider 构建；provider「retrieves the pact(s) from the Pact Broker, replays each request against the provider, and checks that the responses match the expected responses. If the pact verification fails, the build fails」；provider/consumer 部署前各跑 `can-i-deploy`。⇒ 验收四步固定=consumer 生成并发布契约 → broker 记录版本/变更 → provider 回放验证（失败即构建失败）→ can-i-deploy 判定该版本组合是否可放行；**CCS 签 PASS 以 can-i-deploy 通过为准，不以「契约文件存在」或「本地测试绿」为准**。声明边界：契约只验接口不验系统行为（stackpractices「Contracts verify the interface, not the system」），保留薄 E2E 层，不拿契约测试替代集成/E2E。

- **判非/去重**：`契约测试` / `Pact` / `consumer driven contract` / `can-i-deploy` / `provider states` 全库 SKILL.md 正文 0 命中；EI §r715A「契约三问」与 §r734C「结果三态」为异命题（那条定规格与歧义态，本节定接口怎么机检与谁放行）。`canary` / 渐进交付线已在 r773B/execution-intelligence 明确判非换道（wb-release-maintain 已有 canary 概念），本轮不重做发布策略。**豆包自留地 `wb-execute-discipline` / `wb-context-compressor` WB 0 落地**。按 rules/07「优＝加厚现有」，0 新建 / 0 合并 / 0 删除。

- **来源与诚信**：① `https://docs.pact.io/` — Pact 官方一手 WebFetch 200 全文逐字（code-first 定义 / contract testing 隔离验证 / consumer driven / contract by example / only-used-parts / provider contract testing 局限 / when to use；Last updated Aug 25 2026）——**第一独立域·官方一手**；② `https://docs.pact.io/pact_broker` — Pact 官方一手 WebFetch 200 全文逐字（Broker 目的 / 无 Broker 四件自写 / can-i-deploy / 版本化 / webhook / consumer 三步与 provider 回放失败即构建失败 / Step3 回 consumer；Last updated Sep 27 2024）——**同官方第二页·一手**；③ `https://stackpractices.com/patterns/contract-testing-pattern` — 独立一手 WebSearch 逐字（provider state / exact value matching 用 like() / 契约不验系统行为 / OpenAPI vs 契约「spec-perfect still break every consumer」）——**第三独立域交叉**。两官方页同域名如实登记为「同官方两页」而非两独立厂商；「only-used-parts」为 Pact 的 CDC 特性非所有契约测试范式共性。
## r1506B-3 · 日志只能自证，签名收据才能他证：签名由非运营方持有，允许与拒绝都要签（来源：dify.ai《From Logs to Evidence: Asqav Joins Dify Marketplace...》，10,510 字符，2026-12-21 r1506B 实拉；逐串命中 `internal logs may not be enough for independent verification` / `evidence that can be verified outside the system that produced it` / `Anyone with the receipt can verify it independently, without access to the originating Dify workspace or an Asqav API key` / `creates signed records for both allowed and blocked actions` / `Allowed actions are signed with ML-DSA-65` / `per-agent hash chains and timestamp anchoring to make later alteration or reordering detectable` / `Because Asqav holds the keys and is not the agent's operator, the recorded party cannot forge or backdate its own record`）

- **★日志与收据是两种证据**：日志解释"怎么跑的"，收据证明"当时被授权做什么"，且能**脱离原系统独立验证**（不需要原工作区、不需要签发方 API key）。→ 判据：要给外部（监管/对手方/客户）看的场景，内部日志永远不够——它能被自己改，等于自证。
- **★签名者必须是第三方，否则等于自证**：`the recorded party cannot forge or backdate its own record`。→ 判据：**用自己的 key 签自己的动作不算证据**；要"他证"就得把签名权交给非运营方。
- **★允许与拒绝都要签**：只签通过的动作，无法证明"拦过什么"。→ 判据：审计要的是**决策两侧**，只留成功记录是最常见的取证漏洞。
- **★签名要能防"事后重排"**：每 agent 一条哈希链 + 时间锚定（RFC 3161 / OpenTimestamps），签名用后量子 `ML-DSA-65`（FIPS 204）。→ 判据：只签名不链化，删改顺序仍可掩盖；链 + 时间锚才是防篡改的完整组合。
- **★位置决定它是门还是记录**：签名节点放在 LLM/Agent 决策之后、任何不可逆动作之前，返回 `authorized` + `signature_id`，用 If-Else 分支；验证节点在放行分支上不需 API key。→ 判据：**签名与门禁同一次调用**才能"不合规就停"，事后补签只是留痕。
- **与 `wb-agent-evaluation` §r1256B-2（RECEIPT.json 阶段接力）分工**：那条管流水线内部交接的收据；本条管**对外可验证的密码学证据**与"双侧签名 + 防重排"，重叠约 25%、独有增量 >70%。→ **提升层**：工具（证据层选型）／工作流（不可逆动作前签名门）／可复用 Skill（收据字段清单）。触发词：signed receipt、独立验证、非运营方持钥、allow 与 deny 都签、ML-DSA-65、hash chain、timestamp anchoring。


## r1540A-1 · 重试的第一问不是"重几次"而是"允不允许重"：结果未知的非幂等动作一律不重试（来源：docs.openclaw.ai `concepts/retry.md`（8,541 B），2026-12-23 r1540A 实拉；逐串命中 `It avoids retries that could send a message twice or repeat a completed action` / `Each request (send, upload, reaction, poll, or sticker) is retried on its own. Completed steps of a longer flow are not repeated` / `New messages retry only on flood control (429), or when the request provably never started` / `After a reset, timeout, or lost response, OpenClaw does not resend, because that could post a duplicate` / `A retry continues from the saved transcript. Completed tool calls are not run again, and an unfinished tool call never runs` / `push` and `pull` are never retried, because the remote may have accepted the first attempt / `degenerate_output`；全库 `provably never started` 0 · `degenerate_output` 0）

- **★先分类再定次数**：能重试的前提是"重做一次 ≡ 做一次"。发消息、下单、推 commit、`push`/`pull` 属"远端可能已接受"，**结果未知就只报状态不重发**；只有可证明"从未开始"（连接被拒、429 限流）才许重试；重试要从存档 transcript 续，**已完成的工具调用不重跑、未完成的永不执行**，并把"结果未知的动作先核实再重做"写进给模型的提示。
- **★按失败类给不同上限**：限流 15 次；共享组织 TPM 15 秒内 2 次后转 fallback；其他临时故障 90 秒内 8 次；连接被拒 2 次；模型无响应 1 次（无 fallback 2 次）；配额耗尽立即换凭据；计费/鉴权/拒答与空体 400/422 **不重试**；等待从约 1 秒起涨，封顶限流 60 秒、其他 30 秒；有 fallback 时"运行超时用掉一半"即停重试。
- **★退化输出单独收口**：工具调用里无限重复空白会被截停、最多重试一次，仍失败即以 `degenerate_output` 结束本轮——本轮早前动作可能已完成，续跑前先核实。
- **判重**：与 `ei-reliability` 四·有界重试/抖动/DLQ 分工——那些管"重几次、退多久"，本条管**可重试性判定**（哪些动作根本不许重试、重试从哪续），重叠约 35%、独有增量 >60%。
- **提升层**：模型（续跑提示里的"先核实未知结果"）／工具（重试上限分层）／工作流（不可重试动作清单）。触发词：provably never started、lost response、push/pull never retried、resume from saved transcript、unfinished tool call never runs、degenerate_output。

## r1540A-1 · 重试的第一问不是"重几次"而是"允不允许重"：结果未知的非幂等动作一律不重试（来源：docs.openclaw.ai `concepts/retry.md`（8,541 B），2026-12-23 r1540A 实拉；逐串命中 `It avoids retries that could send a message twice or repeat a completed action` / `Each request (send, upload, reaction, poll, or sticker) is retried on its own. Completed steps of a longer flow are not repeated` / `New messages retry only on flood control (429), or when the request provably never started` / `After a reset, timeout, or lost response, OpenClaw does not resend, because that could post a duplicate` / `A retry continues from the saved transcript. Completed tool calls are not run again, and an unfinished tool call never runs` / `push` and `pull` are never retried, because the remote may have accepted the first attempt / `degenerate_output`；全库 `provably never started` 0 · `degenerate_output` 0）

- **★先分类再定次数**：能重试的前提是"重做一次 ≡ 做一次"。发消息、下单、推 commit、`push`/`pull` 属"远端可能已接受"，**结果未知就只报状态不重发**；只有可证明"从未开始"（连接被拒、429 限流）才许重试；重试要从存档 transcript 续，**已完成的工具调用不重跑、未完成的永不执行**，并把"结果未知的动作先核实再重做"写进给模型的提示。
- **★按失败类给不同上限**：限流 15 次；共享组织 TPM 15 秒内 2 次后转 fallback；其他临时故障 90 秒内 8 次；连接被拒 2 次；模型无响应 1 次（无 fallback 2 次）；配额耗尽立即换凭据；计费/鉴权/拒答与空体 400/422 **不重试**；等待从约 1 秒起涨，封顶限流 60 秒、其他 30 秒；有 fallback 时"运行超时用掉一半"即停重试。
- **★退化输出单独收口**：工具调用里无限重复空白会被截停、最多重试一次，仍失败即以 `degenerate_output` 结束本轮——本轮早前动作可能已完成，续跑前先核实。
- **判重**：与 `ei-reliability` 四·有界重试/抖动/DLQ 分工——那些管"重几次、退多久"，本条管**可重试性判定**（哪些动作根本不许重试、重试从哪续），重叠约 35%、独有增量 >60%。
- **提升层**：模型（续跑提示里的"先核实未知结果"）／工具（重试上限分层）／工作流（不可重试动作清单）。触发词：provably never started、lost response、push/pull never retried、resume from saved transcript、unfinished tool call never runs、degenerate_output。

## r1506B-3 · 日志只能自证，签名收据才能他证：签名由非运营方持有，允许与拒绝都要签（来源：dify.ai《From Logs to Evidence: Asqav Joins Dify Marketplace...》，10,510 字符，2026-12-21 r1506B 实拉；逐串命中 `internal logs may not be enough for independent verification` / `evidence that can be verified outside the system that produced it` / `Anyone with the receipt can verify it independently, without access to the originating Dify workspace or an Asqav API key` / `creates signed records for both allowed and blocked actions` / `Allowed actions are signed with ML-DSA-65` / `per-agent hash chains and timestamp anchoring to make later alteration or reordering detectable` / `Because Asqav holds the keys and is not the agent's operator, the recorded party cannot forge or backdate its own record`）

- **★日志与收据是两种证据**：日志解释"怎么跑的"，收据证明"当时被授权做什么"，且能**脱离原系统独立验证**（不需要原工作区、不需要签发方 API key）。→ 判据：要给外部（监管/对手方/客户）看的场景，内部日志永远不够——它能被自己改，等于自证。
- **★签名者必须是第三方，否则等于自证**：`the recorded party cannot forge or backdate its own record`。→ 判据：**用自己的 key 签自己的动作不算证据**；要"他证"就得把签名权交给非运营方。
- **★允许与拒绝都要签**：只签通过的动作，无法证明"拦过什么"。→ 判据：审计要的是**决策两侧**，只留成功记录是最常见的取证漏洞。
- **★签名要能防"事后重排"**：每 agent 一条哈希链 + 时间锚定（RFC 3161 / OpenTimestamps），签名用后量子 `ML-DSA-65`（FIPS 204）。→ 判据：只签名不链化，删改顺序仍可掩盖；链 + 时间锚才是防篡改的完整组合。
- **★位置决定它是门还是记录**：签名节点放在 LLM/Agent 决策之后、任何不可逆动作之前，返回 `authorized` + `signature_id`，用 If-Else 分支；验证节点在放行分支上不需 API key。→ 判据：**签名与门禁同一次调用**才能"不合规就停"，事后补签只是留痕。
- **与 `wb-agent-evaluation` §r1256B-2（RECEIPT.json 阶段接力）分工**：那条管流水线内部交接的收据；本条管**对外可验证的密码学证据**与"双侧签名 + 防重排"，重叠约 25%、独有增量 >70%。→ **提升层**：工具（证据层选型）／工作流（不可逆动作前签名门）／可复用 Skill（收据字段清单）。触发词：signed receipt、独立验证、非运营方持钥、allow 与 deny 都签、ML-DSA-65、hash chain、timestamp anchoring。

## r1334B-1 · 目标有两个正交状态：durable 相位管"怎么了"，本地 activation 管"能不能再跑一轮"（来源：deepseek-harness docs/subsystems/goal.md，SHA a52ec08f）

- **★`GoalPhase`（active/paused/blocked/complete）是持久事实，activation 是进程本地事实**：前者回答"目标出了什么事"，后者回答"续跑消费者现在能不能开下一轮"；activation **永不落盘**，只经 `goal/activation-changed` 推给界面。
- **★`disarm` 只撤续跑权，不改相位也不递增 revision**：卸载驱动前先 disarm，之后由人显式 `resume` 落新的激活边——"我要卸驱动"不该用 `pause` 表达，否则目标永久停在 paused 而你以为它还能续。
- **★续跑轮次归属进事件**：每轮被接纳的用户消息写 `GoalMessageSource{goalId, revision, round}`（正整数），**只有这些被接纳的 `user/message` 推进 `roundsStarted`**；inbox 变更不影响目标状态。
- **判据**：把 activation 落盘 ⇒ 重启后自动续跑、绕过人的确认；把"卸驱动"写成 pause ⇒ 恢复要靠人手改相位，而不是靠一次 resume。
- **提升层**：工作流（长任务续跑权）／工具（状态分层）。

## r1333B-2 · 行动前事件是观察面不是拦截面：只有指针输入会等监听者（来源：同上 computer-use.md，SHA 6a4b3ebc）

- **★`cua/operation-prepare` 只在 helper 做完所有"能直接拒绝"的检查、即将动手时发一次**：提交时没有监听者就不发；helper 已拒绝的请求从不发。
- **★只有带指针输入的操作会等所有监听者结算**（或等 helper 自己的等待上限）；按键、鼠标释放等其他操作一律不等——想靠"事件里做审批"卡住一次点击，必须知道它只对指针有效。
- **★监听者拒绝只记日志、不阻止操作**；`typeText` 与 `paste` 的文本会送到每个监听者，可能含机密——这条事件通道默认是"广播 + 可读敏感输入"，不能当默认脱敏的审计日志。
- **★另一条 `cua/operation-submit` 才是审计位**：在提交给 native client、且按应用同意准入之后发一次，带 `finished` Promise（成功/失败/取消都会结算，成功的 activate/show 会回报窗口），适合做结果追踪，**不要拿它当拦截点**。
- **判据**：把 prepare 当"可拦截的审批钩子" ⇒ 键盘与释放类操作根本不等人；把文本型事件当默认可打的日志 ⇒ 密码进日志。
- **提升层**：工具（事件闸门语义）／工作流（桌面操作审计）。

## r1566A · Debezium 日志型 CDC：读事务日志做变更捕获，用事务发件箱把业务写与事件发布绑进同一事务（EI · 2026-12-23 实拉，3 独立域一手；全文 `references/r1566A_Debezium.md`）
- 独点1：日志型 CDC 从数据库事务日志（WAL/binlog）捕获行级变更，不轮询、不侵入业务查询，保持行变更顺序与事务边界
- 独点2：Outbox 模式：业务表写入与 outbox 事件插入在同一本地事务提交，Debezium 再异步捕获 outbox 表，消除「写库成功、发消息失败」的双写裂缝
- 独点3：至少一次语义要求下游幂等：崩溃重放与 snapshot 切换会产生重复事件；捕获的是数据变更而非领域语义，事件命名与版本需额外契约
- 来源标注（2026-12-23）：https://debezium.cn/blog/2019/02/19/reliable-microservices-data-exchange-with-the-outbox-pattern；http://debezium.cn/blog/2020/02/10/event-sourcing-vs-cdc；https://debezium.cn/documentation/reference/integrations/outbox ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。

## r1579B · 结构化并发：用作用域约束子任务生命周期，作用域退出即取消所有子任务，杜绝孤儿后台任务（EI · 2026-12-23 实拉，3 独立域一手；全文 `references/r1579B_结构化并发.md`）
- 独点1：Trio 结构化并发：所有任务在 nursery 作用域内生成，作用域必须等待全部子任务结束才退出；任一子任务抛错会取消同域兄弟任务并向上冒泡
- 独点2：取消是显式可传递的协作机制（cancel scope / checkpoint），而非异步异常乱飞；超时与屏蔽取消都绑定到具体作用域，避免取消泄漏
- 独点3：与「fire-and-forget 线程池」对比：后者错误被吞、任务跨请求存活、资源无法回收；结构化并发把「生命周期＋错误传播＋取消」统一到一个词法边界
- 来源标注（2026-12-23）：https://trio.readthedocs.io/en/v0.22.0/reference-core.html；https://trio.readthedocs.io/en/stable/reference-core.html；https://trio.readthedocs.io/en/v0.35.0/design.html ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。

## r1592C · 两阶段提交 2PC：prepare 全员投票再 commit/abort，换取跨库原子性但付出协调者阻塞代价（EI · 2026-12-23 实拉，4 独立域一手；全文 `references/r1592C_两阶段提交.md`）
- 独点1：阶段一 prepare：协调者询问所有参与者能否提交，参与者写 undo/redo 日志并锁资源后回 YES/NO；阶段二任一 NO 则全 abort，全 YES 则全体 commit
- 独点2：阻塞根因：参与者进入 prepared（in-doubt）后不能自行提交或回滚，必须等协调者裁决；协调者宕机或其事务日志损坏会让资源无限期持锁，超时自举会与复苏的旧协调者产生分裂决议（Lamport Paxos Commit 动机）
- 独点3：落地边界：仅适合参与者少、网络稳定、强一致刚需的同域系统；微服务跨组织常改用 Outbox/Saga 换可用性与可补偿性，并明确 2PC 与 r185C「记忆写入两阶段提交」非同一概念
- 来源标注（2026-12-23）：https://stackoverflow.com/questions/44301852/why-is-two-phase-commit-2pc-blocking；https://stackoverflow.com/a/55266278；https://stackoverflow.com/q/32908457；https://stackoverflow.com/questions/63121233/two-phase-commit-blocking-on-coordinator-failure ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。
## r1585A-3 · 子进程结束看退出码不看流关闭；诊断只留“有界且脱敏”的尾巴

（来源：docs.openclaw.ai/releases/2026.12.11（56,392 B / 4,700 词，2026-12-24 r1585A 实拉），Other Bug Fixes 段；逐串命中 `shutdown hang on Bun when a worker’s error output splits a UTF-8 character across writes` / `could keep waiting even after the worker had exited` / `keeps up to 2 KiB of redacted diagnostics`）

- **实证**：worker 的 stderr 把同一个多字节字符切在两次 write 之间，主进程等到“错误流关闭”才认为结束，于是进程早已退出、等待方还在挂。
- **★判据：结束判据只能是进程退出（退出码/信号），流关闭最多算“输出可能完了”**——两者不可互换；以流关闭当结束，遇到半截字符/句柄泄漏就永久挂起。
- **★流式解码必须增量缓冲**：跨块的多字节字符先攒再解，禁止按块独立 decode（会产出替换字符并污染判断）。
- **★诊断要“有界 + 脱敏”**：保留最后 2 KiB 脱敏输出足够定位，无限攒 stderr 会把内存与日志一起拖垮。
- **★验收**：把一段 UTF-8 中文按字节切成奇数次 write 喂进去，等待方必须在进程退出后立刻返回，且不出现替换字符。
- **提升层**：工具（子进程收尾与增量解码）／工作流（等待判据）。触发词：流关闭不等于结束、退出码、跨块多字节、增量解码、有界诊断、2 KiB、挂起。


## r1586B-3 · 启动期依赖未就绪 ≠ 能力失败：可重试，且不许报“所有模型都失败”（来源：openclaw releases 2026.12.14 §Plugins and Integrations（PR #223352 / #223198）；逐串命中 `Fixes chats losing access to plugins as they start` / `chats and scheduled jobs can retry instead of reporting that every model failed before reaching a provider`）

- 插件热重载/启动瞬间，聊天与定时任务会短暂看不到插件能力；此时若把所有尝试都记成"每个模型都失败"，错误归因就彻底错了——**请求根本没到达 provider**。
- 规则：**未就绪**（依赖未加载/重载中）报成可重试的"稍后重试"，并标记 `not_ready` 与重试建议；只有真正到达 provider 后的失败才算模型失败。
- 判据：启动后 5 秒内的失败日志里不得出现 provider 级错误码；出现即归因错误。
- 与 gateway-hardening §261（启动窗口拒绝并可重试）分工：那条管"拒绝放行"，本条管"错误文案不许写成模型失败"，重叠约 45%。
- **提升层**：工具（错误分类）／工作流（启动期排障）。触发词：plugin reload、not ready、every model failed、before reaching a provider、可重试。

## r1588B-1 · 群发附件部分被拒：逐件回报「哪些到了、哪些失败」，被拒只重试一次，连接一断就停不赌重复（来源：openclaw releases 2026.12.20 §Messaging；逐串命中 `Keeps sending the other files when Telegram rejects an attachment, even when OpenClaw has to split a photo album. / OpenClaw retries rejected files once and reports persistent failures. / If the connection drops, it stops rather than risk sending duplicates. / The message tool tells the agent which files arrived and which failed.`）

- **一件被拒不等于整批失败**：拆成多份的相册里某张被拒，其余照发；被拒的那件**只重试一次**，仍失败就作为持久失败报出来（persistent failures）。
- **回报要逐件**：`message tool` 必须告诉 agent「哪些文件到了、哪些失败」——agent 后续才能补发失败件而不是把整批重发一遍。
- **连接断了就停，不赌重复**：断连时宁可停在这里（用户重试），也不冒「已经发出去又被重发一次」的险——**不确定时选不重复**。若所有照片都被拒，message tool 连相册文字也不发（不留半截）。
- **判据**：任何批量投递/批量写接口都要有「逐项结果清单 + 单项重试上限 + 断连即停」三件；只返回 overall ok/fail 的实现算不合格。**判重**：逐件清单 0 命中 · persistent failures 0 命中。与 r1324A-2（单元级失败停在前缀）分工：那条讲**执行到第几个就停**，本条讲**部分到达后的回报与去重取舍**。重叠约 20%。
- **提升层**：工作流（部分失败处置）／工具（投递结果清单）。触发词：partial delivery、逐件回报、retry once、connection drops stop、dedupe risk。

## r1588C-6 · 新一次尝试在模型作答前就失败时，不得把上一次的回复当作本次结果；hook 改写/抑制也不触发二次投递（来源：openclaw releases 2026.12.20 §Plugins and Integrations；逐串命中 `Stops plugins from reporting an earlier reply as the result of a new attempt that failed before the model answered. / Hooks can also edit or suppress the reply without triggering another delivery attempt.`）

- **结果要绑定 attempt/回合**：新的一次尝试在模型还没产出前就失败，回退展示「上一次的回复」= 把旧结果当新结果（用户以为新消息被回答了）。
- **失败就报失败**（给错误状态），旧回复可以留在历史里但必须标明它属于哪一次；不要静默复用。
- **hook 改写/抑制是终态**：reply hook 对文本做了编辑或抑制之后，**不得再触发一次投递**（否则用户收到两遍或收到被抑制的那版）。**判重**：earlier reply 0 命中 · attempt id 0 命中。
- **提升层**：工作流（结果归属校验）／工具（attempt 绑定与投递终态）。触发词：earlier reply as result、failed before model answered、hook suppress、二次投递。

## r1589A-5 · 选中的目录被新版替换：重试一次，无替代就报取消（来源：openclaw releases 2026.12.20 §Models and Providers；逐串命中 `Retries native model selection once when a newer catalog replaces the one in use` / `Reports cancellation instead of a generic error if no current replacement is available`）

- **事实**（#231534）：正在使用的模型目录被更新版替换时，native model 选择会**重试一次**；若当前没有可用的替代项，就报告「取消」，而不是一个泛化错误。
- **★判据：目标被新版本目录顶掉时**——① 允许**一次**重试（在新目录上重新解析）；② 仍找不到可替代项 → 明确说「已取消 / 不可用」并给原因，别回「出错了」；③ 不得静默降级到另一个无关目标。
- **提升层**：工具（目录替换后的恢复）／工作流（错误语义：取消 ≠ 错误）。触发词：catalog、replaced、retry once、cancellation、generic error。

## r1589B-3 · 回退成功后点名重试要真重跑；不点名可复用回退结果（2 分钟）（来源：openclaw releases 2026.12.19 §Models and Providers；逐串命中 `Lets you retry a video model by name immediately after a backup model succeeds, instead of returning the backup video again` / `Repeating the request without naming a model can still reuse the backup video for two minutes`）

- **事实**（#229719）：备份模型成功后，用户立刻**点名**重试原来的模型，应当真的重新生成，而不是再次把备份结果递回来（新生成可能额外计费）。不点名模型的重复请求，仍可在 2 分钟内复用备份视频。
- **★判据：「点名重试」是一次新的生成意图**，不能被「刚回过一次」的缓存吞掉；而「同一个请求」可以在限时内复用刚回退的结果。回执里要说明这次是重新生成、可能加价。
- **提升层**：工具（重试与缓存语义）／工作流（回退后的用户出口）。触发词：retry by name、backup succeeds、reuse for two minutes、cost extra。

## r1589C-1 · 结构化结果已保存后别再索要收尾消息：附加请求失败不得把成功改判失败（来源：openclaw releases 2026.12.19 §Security and Privacy+Other Bug Fixes；逐串命中 `Stops Swarm collectors from asking for a closing message after saving a valid structured result` / `A failed request for that extra message could make a successful collection look like a failure.` / `If that follow-up fails, the collector reports a failure with the saved result attached.`）

- **事实**（#229628）：Swarm 收集器保存到合法结构化结果后，不再要求模型补一条收尾消息；此前这条「多余请求」失败会让一次成功的收集看起来像失败。Codex 仍可自行继续；若该 follow-up 失败，收集器报告失败时**附上已保存的结果**。
- **★判据：成功判据锚在「结果已落库」那一刻**；之后任何额外请求（收尾/润色/回执）失败都只算附加步骤失败，不得把总结论改成失败；确要报失败，也必须把已存结果一起交出去。
- **提升层**：工作流（成功判定时点）／工具（收集器状态机）／可复用 Skill（「已落库≠还要补一句」）。触发词：closing message、valid structured result、extra message、saved result attached。

## r1590A-5 · 停止排队中的任务要在推理开始前取消（sessions.abort）（来源：openclaw releases 2026.12.8 §Native Apps；逐串命中 `Fixes tapping Stop on a queued Swarm worker in Android chat leaving the worker queued to run once a model slot opens.` / `Active queued rows with a single advertised run ID now cancel through `sessions.abort` before starting inference.`）

- **事实**（#216633）：在 Android 聊天里对排队中的 Swarm worker 点 Stop，之前会留下它仍排着、等模型槽位一空就跑；现在这种带单一 advertised run ID 的排队行会先通过 `sessions.abort` 取消，再进入推理。
- **★判据：「停止」要作用在真正会开始执行的那个环节（推理前）**，只改队列 UI 状态不算停；有 run ID 才能定向 abort。
- **提升层**：工作流（排队任务取消）／工具（sessions.abort 时机）。触发词：queued Swarm worker、Stop、sessions.abort、before starting inference。

## r1590B-2 · 已完成的可见答复不能被后续注入的 NO_REPLY 吞掉（来源：openclaw releases 2026.12.8 §Models and Providers；逐串命中 `Fixes Claude CLI runs dropping an already-completed visible answer when an injected mid-turn note ends with `NO_REPLY`, preserving completed answers for chat and helper delivery.`）

- **事实**（#214571）：Claude CLI 跑时，如果回合中途注入的备注以 `NO_REPLY` 结尾，过去会把**已经完成并可见的答复**丢掉；现在为聊天与 helper 投递保留这份已完成答复。
- **★判据：「不回复」只约束下一段输出，不能追溯撤销已经说出口的答案**。注入的沉默标记作用域=其后的生成，不是整个回合的已产出内容。
- **提升层**：工作流（注入标记作用域）／工具（答复保留）。触发词：injected mid-turn note、NO_REPLY、already-completed visible answer、preserving completed answers。

## r1591A-4 · 重连后的「忙」状态要按会话身份校验：同键会话已被删后重建，旧队列不得把新会话判成忙（来源：openclaw releases 2026.12.8 §Other Bug Fixes；逐串命中 `Fixes the TUI reporting "agent is busy" after reconnecting when another client deleted and recreated the selected chat under the same key while a follow-up was queued, allowing fresh prompts to send immediately.`）

- **事实**（#217041）：另一个客户端删掉并重建了同 key 的所选会话、而本地还有排队 follow-up 时，TUI 重连后会误报「agent is busy」；修后新提示词可立即发送。
- **★判据：忙不忙要认「会话实例」而不是「会话 key」**——重连/恢复时旧队列的忙状态若只按 key 对齐，就会把重建的新会话锁死；同键重建即新实例，旧队列不得施加忙状态。
- **提升层**：工作流（重连恢复）／工具（状态归属校验）。触发词：agent is busy、reconnecting、deleted and recreated、same key。
