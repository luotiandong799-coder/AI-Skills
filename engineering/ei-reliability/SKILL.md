---
name: ei-reliability
description: 执行可靠性工程（Execution Intelligence · Reliability）。当任务涉及长流程、多步骤、可失败/可重试的写操作、跨系统动作、需要崩溃续跑或补偿回滚时调用。提供 Saga 编排、补偿事务、幂等键、断点续跑（持久化步骤状态）、有界重试+抖动、死信队列、超时。与 execution_intelligence.py 互补：本技能管"失败后怎么不丢状态、能续、能回"，EI 管"规划/门禁/证书"。
module: EI
modules: EI,VI
version: 2.1.0
---

# EI · 执行可靠性（Reliability Engineering）

> 本技能是 Personal AI OS 13 模块中 **EI（执行智能）** 的可靠性载体（与 `engineering/execution-intelligence` 互补：后者管 EDG 依赖图 / Guard 风险门禁 / GDR 复用判定 / CCS 证书；本技能管"失败后怎么不丢状态、能续、能回"）。
> 方法论实拉（2026-11-07 实拉）：learn.microsoft.com（Azure Saga）、microservices.io（Saga 模式原文）、adevguide.com（编排/合唱/补偿/幂等）、theaugmenteddev.com（持久化状态/幂等/超时）。

## 一、核心问题：执行不是"跑完就行"

长任务 / 多步骤 / 跨系统动作会失败（网络、崩溃、超时、部分成功）。朴素脚本失败即"未知状态"，下次只能重头来——但重跑会重复副作用（重复扣款、重复建单）。可靠性 = 失败后可续、可补偿、副作用不重。

## 二、Saga：把长事务拆成可补偿的本地步骤

- 一个业务操作拆成 **sequence of local transactions**，每步在自己服务内提交。
- 若某步失败，对已完成的步骤执行 **补偿事务（compensating transaction）** 撤销——但补偿不是回滚：邮件发不出去不能"撤回"，只能退款 / 标记人工。
- **可补偿 / pivot（不归点）/ 可重试** 三类步骤：pivot 之后不再可补偿，之后步骤须幂等可重试。

## 三、两种协调

| 方式 | 机制 | 取舍 |
|---|---|---|
| Orchestration 编排 | 中心协调器发命令、记状态、失败时跑补偿 | 复杂/多步/严格顺序首选；协调器须高可用 + 崩溃可恢复 |
| Choreography 合唱 | 服务间事件自发反应 | 短流程/事件边界清晰；难可视化、易事件环 |

经验法则：≥3–5 步、需严格顺序或显式补偿 → 编排；短流程 → 合唱。持久化协调状态（每步 STARTED/COMPLETED）是"可恢复工作流"与"内存脚本"的分界。

## 四、幂等（Idempotency）—— 不可协商

每步与每次补偿都会被重试（网络失败、协调器重启）。每个命令边界须带 **幂等键**（如 `sagaId:stepName`），首结果持久化，重复到达只返回原结果。消费者确认重复前先确认原结果。保护重试 / 重投 / 协调器故障转移。

## 五、断点续跑（Checkpoint / Resume）

- 持久化当前步、尝试次数、correlationId、补偿状态，崩溃后 worker 能恢复而不猜"发生了什么"。
- 不可逆步骤放最后；向客户端暴露 PENDING_COMPENSATION；耗尽失败进复核队列。

## 六、有界重试 + 抖动 + 死信 + 超时

- 重试须 **有界**（次数上限）+ **抖动**（避免惊群）；指数退避。
- **死信队列（DLQ）**：耗尽重试的工作持久化到可复核队列，暴露"可恢复状态"而非谎称成功。
- **超时**：每步独立超时（扣款快、发货慢），挂起 saga 须有路径重试或补偿 + 告警。

## 七、与本仓 EI 工具集成

- **EDG 步骤 ↔ Saga 步骤**：`execution_intelligence.py compile` 产出的 EDG 每步即一个 Saga step；每步加幂等键（edg_hash + step 名）。
- **补偿入口**：EDG 步若失败，CCS `certify` 已写证书——扩展为同时记录"补偿入口"（补偿命令 + 状态），崩溃后按证书续跑。
- **run 保守执行器**：当前 `run` 默认 dry-run、命令白名单；可靠性层在其上叠加重试/超时/DLQ，高风险 `--apply` 仍须 HITL（接 SI/Guard）。
- **已知缺口（诚实标注）**：当前 `run --apply` 子进程非 UTF-8 输出会触发 UnicodeDecodeError（见 EI 试运行记录），修复前长任务续跑的 evidence 截断风险存在；本技能不掩盖该缺口。

## 八、适用判定

- **用 Saga**：单一业务操作要更新多个"各自拥有数据"的服务，且要一致性又不要分布式锁（下单 / 支付 / 预订 / 开通）。
- **不用**：操作落在单一服务库内 → 本地 ACID 事务即可；若疯狂写 8 步跨 6 服务的 saga → 设计异味，数据本该在一起。

## 九、来源（2026-11-07 实拉）

- learn.microsoft.com/en-us/azure/architecture/reference-architectures/saga/saga（Azure Saga 模式：可补偿 / pivot / 可重试）
- microservices.io/patterns/data/saga.html（Saga 模式原文：编排 vs 合唱、补偿）
- adevguide.com/backend/distributed-systems/saga-pattern（编排 / 合唱 / 补偿 / 幂等、可靠实现）
- theaugmenteddev.com/blog/saga-pattern-distributed-transactions-microservices（持久化状态 / 幂等 / 超时、何时用）

## 十、错误处理与资源上限四条（r939B · 来源：n8n 官方《Handle errors gracefully》`docs.n8n.io/flow-logic/error-handling/` 510,635 B / hash `11b8c4046552`；OWASP《LLM10:2025 Unbounded Consumption》`genai.owasp.org/llmrisk/llm102025-unbounded-consumption/` 375,830 B / hash `2f01a936b797`；2026-11-18 实拉）

- **（r939B-1）错误处理要外挂成独立的"错误工作流"，不要堆在主流程里**：n8n 的做法是每个工作流在 Settings 里指定一个 error workflow，**执行失败时由平台触发它**（必须以 `Error Trigger` 为第一个节点），并且**同一个 handler 可以被多个工作流复用**。→ 判据：**在主流程内写清理逻辑，等于假设"流程失败时它自己还跑得动"**——恰恰是失败最严重时这段代码也跑不完；把失败处理放到框架级钩子上，才不依赖主流程存活。**提升层**：工作流。
- **（r939B-2）错误上下文字段有"结构性缺席"，告警模板必须容忍**：`execution.id` 与 `execution.url` 只有在执行被存库时才存在；更关键的是——**如果报错的是触发器节点本身，主流程根本没有执行**，此时这些字段不存在，信息从 `execution{}` 挪到 `trigger{}`；`execution.retryOf` 只在"这次是失败重试"时出现。→ 判据：**最该报警的场景（入口就挂了、还没拿到 id）恰好是字段最缺的场景**；告警模板要把缺失当正常分支处理，并用 `retryOf` 识别重试链、避免重复告警与重复补偿。**提升层**：工具（告警/可观测设计）。
- **（r939B-3）"故意失败"是受支持的运维动作，错误路径要能主动演练**：n8n 提供 `Stop And Error` 节点，按自定义条件强制让执行失败，从而触发错误工作流。→ 判据：**错误分支不能只靠真实故障来验证**——真实故障不可控、不可复现、往往还带着副作用；用合成失败定期演练 handler（含告警是否发出、补偿是否执行、状态是否落盘）。**提升层**：工作流（故障演练）。
- **（r939B-4）把"无界消耗"当可靠性问题：四类典型形态是变长输入洪泛、按次计费下的"钱包拒绝服务"（Denial of Wallet）、持续超出窗口的输入溢出、高资源查询**：它们共同的特征是**系统"能跑"但会被拖垮或烧钱**，与崩溃式故障不同，监控里常表现为延迟升高和账单上涨而不是报错。→ 判据：**每个执行入口设三类硬上限——输入长度、单次成本（token / 调用次数）、并发速率**；到顶直接拒绝并报可读原因，不要排队硬扛。**提升层**：工具（资源配额）。

## r946A · 执行边界五条：超时层叠选取 · 超时须回失败让轮次继续 · 完成靠带身份终态 · 超时不等于对方停止 · 证明落在拥有者边界并记成本（来源：OpenClaw 官方《Codex timeouts and turn settlement》`docs.openclaw.ai/plugins/codex-harness-reference/timeouts.md` 9,785 B / `cc3133972230` +《Writing and adding tests》`docs.openclaw.ai/help/testing/writing-tests.md` 5,977 B / `37056fbd1ad4`，2026-11-18 实拉）

- **（r946A-1）超时是"越具体越优先"的层叠，顶层默认只是兜底，且交付余量不计在预算内**：动态工具调用按顺序取第一个可用预算——**per-call `timeoutMs`** → per-call `timeoutSeconds` **另加 30000ms 的 setup 与 completion** → `image_generate` 用 mediaModels 配置 → 未配则 **120s 图片默认** → `view_image` 用所选图像模型 `timeoutSeconds` 或 **60s** → `message` 固定 **600s 外预算**（覆盖投递与同键对账）→ 动态工具默认 **90s**；普通动态工具封顶 **600000ms**；`agents_wait` 另加 30s；app-server watchdog 在工具预算之外**再加 30000ms 让结果回传 Codex**。→ 判据：**别用一个全局超时管所有工具**——外层超时必须 ≥ 内层预算 + 交付余量，否则内层还在跑外层先杀。**提升层**：工作流。
- **（r946A-2）超时的正确终态是"明确失败 + 上游可继续"，不是把会话挂成 processing**：原文 "On timeout, OpenClaw aborts the tool signal where supported and returns a **failed dynamic-tool response** to Codex so **the turn can continue instead of leaving the session in `processing`**"；同时"these wait budgets **never preserve approval authority** after the requesting run or tool closes"——超时/关闭后不再持有审批权。→ 判据：**超时必须产出可消费的失败结果并释放授权**；静默挂起会让整轮既没结果也没终态。**提升层**：工具。
- **（r946A-3）"看起来完成"不算完成，收尾只认带身份的终态事件**：普通轮次等 `turn/completed` 且必须匹配**精确的 thread 与 turn 身份**，或权威失败/取消；"Silence, completed tool output, and a **completed-looking assistant message do not prove** that the turn has finished"；失败时保留部分输出，但**不把超时或丢客户端升级成成功**；`agents.defaults.timeoutSeconds` 是**每次尝试一个 elapsed 预算**（默认 48h），**进度不重置预算**（长工具执行期间也不重置）。→ 判据：**完成 = 身份匹配的终态事件**；"它不吭声了""输出看着齐了"都是弱信号；预算按墙钟流逝算，别以为有进展就续命。**提升层**：模型（完成判定）。
- **（r946A-4）超时与断连只证明"我不知道"，不证明对方停了；重试要能共享在途请求**：会话目录读超时后，后续 poll 可在**同一连接、同一源与查询**上共享那个 pending 原生请求（"The earlier caller stays failed"）；连接关闭让当前等待者失败、之后可独立重连；原文明确 "**Neither a local timeout nor a lost connection proves that native work stopped**"；连续两次本地源失败才进**有界退避**（5s 起、翻倍、封顶 60s，成功或配置重载清零），退避不取消原生工作也不改单次预算。→ 判据：**把超时写成"结果未知"而不是"没执行"**；写操作尤其要"先查再重试"，避免把还在跑的工作再提交一遍。**提升层**：工具。
- **（r946A-5）"测过了"要落在拥有该行为的边界，并同时报成本**：在**生产拥有者边界**上用固定外部 I/O 夹具 + 独立期望值证明调用方可见的契约；优先聚焦集成测试与独立单元契约，**少 mock 内部决策、少整机启动**；回归必须**在原缺陷上失败**（红的是缺陷不是夹具），并报告不可用的基证；成本闸门——每文件目标 **<5s**，**>30s 必须解释为何没有更便宜层级能证明**，PR 新增测试 **≤400 行免记录**、超出要写 allocation 记录；**注入时钟，不加真实 timer/sleep/polling**；异步 E2E 等**产生的状态**，不等**动作返回**。→ 判据：**验收要能回答三个问题：测的哪个边界、原缺陷会不会真红、花了多少秒**。**提升层**：工作流（验收）。

## r948C · 打断与重放五条：steer 只在工具边界生效 · 跳过的调用必须配对结算 · 并行批次无检查点 · skipped≠用户插话 · 重放要"证明未消费"（来源：OpenClaw 官方《Queue steering》`docs.openclaw.ai/concepts/queue-steering.md` 27,582 B / `b6873072360d`，2026-11-18 实拉）

- **（r948C-1）steering 不打断已在跑的工具，只在"工具边界"生效**：助手消息里的 tool calls 是一条**已提交的计划**；顺序模式下**第一个可执行调用不检查 steering 直接发**，从**第二个**开始每次调用前才检查（并且是在异步解析、校验、pre-execution hooks 之后）；**正在跑的调用一定跑完**；若有 steer 在等，**未启动的顺序尾部整体跳过**。→ 判据：**"打断"的粒度是工具边界，不是消息边界**；承诺"立刻停下"是错的，只能承诺"下一个边界停"。**提升层**：工作流（执行边界）。
- **（r948C-2）被跳过的调用必须补一条"配对结果"，计数要守恒**：每个被跳过的调用都收到**成对的 start/end 事件 + 合成结果**（"Skipped to process an incoming message."），按 assistant 源顺序发，Control UI 标 **Skipped**；设计目标是**每个被请求的工具都有结果**，同时又不丢弃"一个工具都还没执行"的新计划。→ 判据：**调用计数必须守恒**——跳过的也算"已结算"；轨迹里出现"有调用、无结果"就是记账漏了。**提升层**：工具（可观测性）。
- **（r948C-3）并行批次没有 steering 检查点，等待的 steer 永不跳过并行批次**：parallel 模式**一起准备、一起启动、无检查点**；steering 只在**任一批次 settle 之后**、在 stop hooks 或下一次模型调用之前检查，然后把**排空的 steer 消息原样**追加在工具结果之后、下一次 LLM 调用之前。→ 判据：**并行批次是不可中断单元**——要 steer 就得等这一批结束；把"并行"当"随时可插队"会写出错误的取消语义。**提升层**：工作流。
- **（r948C-4）"有 skipped 工具"不等于"用户在插话"**：子代理完成报告等**内部更新**走同一条 steering 边界，且**可以不出现在聊天记录里**、不进用户消息队列；所以 skipped 的正确解释是"有入站更新在等"。→ 判据：**排障时先确认入站源是用户还是内部事件**，别把内部回调误报成用户在打断。**提升层**：工作流（排障）。
- **（r948C-5）重放的门槛是"证明未消费"，不是"等够超时"**：调用方显式要求投递期限、且运行时**证明**已移除确切那条排队消息时，该输入才**回到 followup 的原始队列位置**；**已被活动 run 接受的更年轻 steer 留在原地、不重放**；**超时但没有撤回证明则不可重放**（运行时可能仍会消费）——原生 Codex 的确认超时同理；拒绝日志保留 owner 的 `reason` 与闭合的 `runtimeReason`（如 `tool_boundary_timeout` 表示期限到时工具仍在跑，`transcript_commit_timeout` 表示无活动工具却缺回执）。→ 判据：**"超时就重发"是重复执行的头号来源**；只有拿到"已移除"的证据才允许重放。**提升层**：工具（幂等/重放）。

## r952A · 可靠性五条：重试单位是单请求 · 只有成功才清零预算 · 服务端时间优先 · 可重试看"瞬时证据"不看状态码 · 重启恢复不是重放（来源：OpenClaw 官方《Retry policy》`docs.openclaw.ai/concepts/retry.md` 18,582 B / `99683ac179a9`、《Health checks》42,420 B / `22bd18e3c7fc`、《Restart recovery》55,215 B / `73acd68c8329`，2026-11-19 实拉）

- **（r952A-1）重试的单位是"单个 HTTP 请求"，不是"多步流程"**：三条硬目标——**per request 重试**、**只重试当前步以保序**、**避免重复会产生副作用的操作**。默认封套：**3 次尝试、10% jitter、最小延迟 400ms（Discord 500ms）、上限 30s（Discord REST 300s）**；Discord 的 WS 重连**是另一套**：**最多 50 次、指数退避 2s→30s、无 jitter**。→ 判据：**"整条流程重跑一遍"是最贵的错**——它把已成功的步骤再执行一次，副作用也重来一遍。**提升层**：工作流。
- **（r952A-2）恢复预算只在"一次完整成功"后清零，工具活动不算数**：有 replay-safe fallback 时，**一花掉一半有界 run timeout（含首个请求）就停止再接纳重试**，把机会留给 fallback；连续限流中断通常**最多 16 次总尝试（15 次重试）**；共享组织 TPM 耗尽且有合格 fallback → **15 秒窗口内最多 2 次同模型重试后切 fallback**；其他瞬时失败 **90 秒窗口内 8 次重试**。退避约 1s 起、指数 + jitter、**限流封顶 60s / 其他瞬时 30s**。**只有"完成的成功模型响应"才重置 retry 计数、退避与中断窗口**——partial stream、失败响应、**纯工具活动都不重置**；外层恢复循环守卫同样只在成功后清零。→ 判据：**"它刚才还在调工具"不是恢复成功的证据**；把进展当成功会提前耗尽预算，真正的故障来时就无退避可用。**提升层**：模型/工作流。
- **（r952A-3）服务端给的"什么时候再来"优先于自己算的退避**：`retry-after`、`retry-after-ms`、错误文本里的 "Please try again in …" / "retry in …"、Google `RetryInfo.retryDelay` 都会被采信；**429 没有显式时间时，用桶的重置时间**（OpenAI `x-ratelimit-reset-*` 的 token/project-token/request 桶，Anthropic `anthropic-ratelimit-*-reset` 的 request/token 桶）；**显式头 / 文本提示 / RetryInfo 又优先于 full-refill 时间**；**可用配额与非 429 响应不引入 quota-reset 等待**。provider 给的下限更长时仍被尊重（受 `retry.provider.maxRetryDelayMs` 约束）。→ 判据：**服务端已经告诉你几点回来，就别拿自己的指数曲线覆盖它**；自算退避只在没有信号时才是默认。**提升层**：工具/工作流。
- **（r952A-4）可重试的判据是"有没有瞬时证据"，不是状态码区间**：**billing 失败、认证错误、provider 明确拒绝不进瞬时重试预算**；**空 error body 不会让永久 HTTP 客户端错误变成可重试**——**无 body 的 400/422 直接暴露、不静默重发**；反过来，**带可识别瞬时证据的 client error 仍走恢复**。**空成功响应**走**单独的 response-repair 重试**，不属于这套预算。→ 判据：**"4xx 一律不重试 / 5xx 一律重试"两条都是错的**；判据是证据，不是分类。**提升层**：模型/工作流。
- **（r952A-5）重启恢复不是重放：靠转录重新决策，并且必须重新校验"谁有权继续"**：优雅停止/重启会记录哪些会话在 working/waiting 后立即中止，下次启动给**被中断的根执行一条普通 system input**，让它**自己 inspect 当前状态再继续**——**不重建、不 replay 旧执行**；已记录的 **yield 等待**在唤醒源存活时保持 parked，源丢了产生**可见失败**。恢复前**重新校验原请求者的认证来源与当前会话访问**：**共享会话的 owner 或别的参与者不能顶替**，来源被撤/不可用则**恢复失败而不是换人**。留下 managed workspace 时恢复输入等 owner 准备完成，setup 脚本要**恢复调用者当前的管理员权限**；标记持久到 resumed turn 被 admit，准备期间再重启仍可恢复。`OPENCLAW_GATEWAY_RESTART_RESUME_SCOPE` 令牌：**只有同 token 的标记才恢复**，换 token → 标记清除、排队输入不执行、计 `scope-changed`（防止"故意停掉的工作"被下次启动再跑一遍）。**崩溃/SIGKILL 写不了标记**，只能靠 boot ledger 的精确起止识别 orphan；**文件、外部动作、工具效果可能已经变了，重跑前必须先查**。→ 判据：**恢复=带转录重新决策 + 重新授权**；把恢复做成 replay，会把"已经生效的副作用"再做一遍。**提升层**：工作流。

## r956B · 可靠性五条：错误归因权在 host、guest 不能伪造 · 失败不证明没发出去 · 取消/超时/超限/输入错各走各的恢复路径 · "功能真的生效了"要有独立可观测字段 · 静态兼容检查是危险提示不是证书（来源：OpenClaw 官方《Code Mode troubleshooting》`docs.openclaw.ai/tools/code-mode/troubleshooting.md` 9,856 B / `5cd3e68f69df`、《Plugin runtime compatibility》`/plugins/runtime-compatibility.md` 4,741 B / `822cc6865b57`，2026-11-19 实拉）

- **（r956B-1）错误归因权必须在 host 侧，guest 不能给自己的调用定案**：`failurePhase` 只有三值——`input`（输入校验，如被拒的 JavaScript；**不含 worker 启动或等待 worker 接收输入的时间**）、`bridge`（未捕获的被拒嵌套工具调用；**或成功调用后新起的 JS 错误 / 被捕获的工具拒绝——rethrow 原工具错误仍保持 `bridge`，`wait` 之后也是**）、`guest`；**未捕获的嵌套调用若被 host 按输入问题拒（`input_contract` schema 不匹配或工具自身 input 错误）→ `invalid_input`，其余未捕获工具失败 → `internal_error`**；**guest 赋的 `error.code` 永远不改终端码**；**bridge 的失败来源与 code 只来自 host 回复，guest 不能结算自己的 pending 调用、不能伪造 provenance**。→ 判据：**日志里"谁的责任"不能由被审方声明**——归因字段只能由宿主写。**提升层**：工具/工作流。
- **（r956B-2）"执行失败"不等于"操作没发生"：`bridgeDispatchStarted` 为真就要先查目的地再重试**：原文直说"**a failed exec does not by itself prove that a message was not delivered**"；**worker 终止不撤销已经 dispatch 的工具**；进程保留与过期照常生效。另有两条恢复硬规：**新观察者报 "too many suspended code mode runs" 不代表被观察的工作失败**——应 `wait` 续上原 `runId`，或发新 `exec` 带 `awaitResults: true` 轮询原 `sessionId`，**绝不为了取出输出而重启工作负载**；会话存储 key 被拒、容量拒绝也归 `invalid_input`（`TypeError`/`RangeError` + 恢复指引）。→ 判据：**重试前先核"是否已生效"**；失败信号与副作用是两件事。**提升层**：工作流/工具。
- **（r956B-3）取消、超时、超限、输入错要分开，因为恢复动作完全不同**：`aborted` = 调用方取消了 active `exec`/`wait`，**worker 被终止或挂起 run 被丢弃，该 `runId` 不可再恢复**，与 `timeout`（超执行期限）严格区分；`output_limit_exceeded` **只给"无法序列化进有界投影"的结果**，**普通超大但成功的结果是被截断、仍算成功**；JS 语法错误在 **source preparation** 阶段就拒（**任何嵌套 dispatch 之前**），带 1-based 行号列号，**不自动修复、不自动重放**，改源后重新 `exec`；`runtime_unavailable` 含执行器不可用、worker 起不来/异常退出、**堆耗尽**（会报允许量与"分页/少留 guest 数据"的指引），且 **OpenClaw 不自动切换执行器**（`quickjs` 需内置 runtime，显式 deny 仍会拦住）。→ 判据：**把这几类混成一个"失败"必然误重试**——`aborted` 重试等于重跑、`output_limit` 重试等于白跑、语法错重试等于不修。**提升层**：工具/可复用 Skill。
- **（r956B-4）"开关开了"与"功能真的生效"必须各有一个可观测字段**：判断 Code Mode 是否真的接管工具面**只看 `codeModeEngaged`**——**不能从 config 或工具名推断**（shell 工具也叫 `exec`，`"auto"` 是按模型能力生效）；桥接型 harness 报 resolved gate，于是 **`codeModeEngaged: false` + `tools.codeMode.enabled=true` 就是一个可观测的静默 no-op**；**原生工具面 harness（Codex）永远 false**，它的 `codeModeOnly` 是另一套原生特性、此字段不跟踪；**没报值的尝试归一化为 false**。计数语义：`bridgeCalls` 是内桥计数**不是 provider 请求**，**不能与 `meta.toolSummary.calls` 相加**（后者含外层与嵌套终端，会重叠）；`costUsd` 在模型无成本数据时**省略**而不是填 0。→ 判据：**"已配置"不是"已生效"**；每个能力都要有一个"真的用上了"的布尔或指标。**提升层**：工具/工作流。
- **（r956B-5）静态兼容检查是"危险提示"，不是"兼容证书"**：`plugins lint` 在**依赖 materialize 之后、激活之前**做**静态**检查（**不导入、不运行插件**），只跟生产/可选/peer 依赖（排除宿主 `openclaw` peer 与 dev 依赖），每条警告给**包名、版本、源文件、行号、规则**；五类规则——`builtin-patch`（替换/删除内置成员或改受保护原型）、`host-patch`（改进程级函数或 Node 模块导出）、`loader-patch`（替换模块加载器/解析钩子）、`runtime-code-generation`（`eval`/`Function`/VM 编译）、`scan-incomplete`（读/解析/symlink/上限导致覆盖不全）。硬边界：**警告不阻塞安装、不需审批、不改 `security.installPolicy`**——静态检查**无法确定可选分支是否执行、字符串会生成什么代码**；JSON 里 `complete` **只表示覆盖完整，不表示兼容**；**无警告 ≠ 证书**（计算别名、生成字符串、native addons、休眠分支、宿主镜像要求都要**行为验证**）；且**进程级 patch 在 Node/Bun 多 owner 装/卸 wrapper 时会冲突**，编译型宿主里改内置成员**可能直接失败**，运行时模块钩子**拦不住编译期解析的 import**。→ 判据：**扫描结论只能写成"未发现"，不能写成"没问题"**；兼容性一律按每个真实宿主做激活/SDK/传递导入/禁用/重载验证。**提升层**：可复用 Skill/工作流。

## r958A · 常设授权与钩子契约六条：授权必须每会话自动加载 · 授权与排期分家且单源 · 做-验-报三拍加三次上限 · 权限按程序发、不按 agent 发 · hook 只能观察不能改操作、回复只走有投递通道的生产者 · "存在/注册/启用"三段分开关（来源：OpenClaw 官方《Standing orders》`docs.openclaw.ai/automation/standing-orders.md` 9,997 B / `ce5abb5e7f4c`、《Writing hooks》`/automation/hooks/writing-hooks.md` 11,109 B / `0f987b6e3443`，2026-11-19 实拉）

- **（r958A-1）授权要写进"每会话必加载"的文件，写在子目录里的规矩等于没写**：standing orders 每程序四段必备——**Scope（被授权做什么）/ Triggers（何时执行：排期、事件或条件）/ Approval gates（哪些动作需人工签核）/ Escalation rules（何时停下来问）**；推荐直接写进 `AGENTS.md`（**每会话自动注入**），规模大才另起 `standing-orders.md` 再从 `AGENTS.md` 引用——因为 bootstrap **只自动注入 `AGENTS.md`/`SOUL.md`/`IDENTITY.md`/`USER.md`/`BOOTSTRAP.md`/`MEMORY.md`，不注入子目录里的任意文件**。CI/脚本入口用 `openclaw agent exec` 会跳过 bootstrap 文件创建，但**已有 `AGENTS.md` 仍默认注入**（连同其中的 standing orders），要彻底不注入须设 `agents.defaults.contextInjection: "never"`。→ 判据：**"已经写下来了"不等于"它已经在上下文里"**；授权类文本按加载机制选址，不按美观选址。**提升层**：工作流/可复用 Skill。
- **（r958A-2）授权与排期分家，且步骤只能有一份**：standing orders 定 **what**（被授权），automations 定 **when**（何时发生）；automation 的 message **只引用 standing order，不复制它的步骤**——`Execute daily inbox triage per standing orders`——改流程时只改一处。原文的反面判据很硬：**"standing orders without triggers become suggestions"**（没有触发器的常设授权只是一句建议）。→ 判据：**权限与节律解耦、内容单一事实源**；两处各写一份步骤，迟早只改一处。**提升层**：工作流。
- **（r958A-3）做-验-报三拍，"说了要做"不算执行，"做完了"不算完成**：每个任务跑 **Execute（真做，不是应声）→ Verify（文件在不在、消息到没到、数据解析对不对）→ Report（做了什么、验了什么）**；原文明写："I'll do that" is not execution、"Done" without verification is not acceptable——**Prove it**；失败**调整后重试一次**，再失败**带诊断上报，绝不静默失败**；**最多 3 次然后升级**（never retry indefinitely）。这条防的正是 agent 最常见的失败模式：**接了话却没干活**。→ 判据：**完成的定义里必须含可验证证据**；只报"已完成"不报"验了什么"就是没完成。**提升层**：工作流/可复用 Skill。
- **（r958A-4）权限按"程序"发，不按 agent 发；日志周审是授权是否真的在跑的验收**：多域 agent 把 standing orders 拆成若干 **Program**，每个程序**各有触发节奏、各有审批闸、边界互不重叠**，共用一份跨程序的 escalation 规则。最佳实践：**从窄权限起步随信任扩张**、高风险动作显式审批闸、必写 **What NOT to do**（"**boundaries matter as much as permissions**"）、**每周看 agent 日志确认 standing orders 真被遵守**、把它当 living document 更新。要避免：第一天就给"你看着办"的全权、跳过 escalation、以为 agent 会记住口头交代、一个程序混多个域、只写规矩不配 automation。→ 判据：**"这个 agent 有多大权限"是伪问题，"这个程序有多大权限"才是真问题**。**提升层**：工作流。
- **（r958A-5）hook 只能观察，不能改操作；`event.messages` 不是通用发送 API**：handler 返回 `void | Promise<void>`，**返回值不阻断、不取消、不改写正在进行的操作**；`context` 是**观察快照不是可写状态 API**（字段随生产者而变、**`cfg` 并非每个事件都有**、patch 事件给的是**克隆快照**），**唯一显式可变例外是 `agent:bootstrap` 的 `context.bootstrapFiles`**。`event.messages` 的投递边界要背下来：只有 **`/new`、`/reset` 的 chat command 处理**会等 handler、用空行 join 并回原频道/原线程（保留账号与 thread 上下文）；**Gateway 的 session reset/create RPC 触发的同类事件，handler 会跑但消息不当回复路由**；`session:compact:before/after` 转交调用方的 compaction 通知回调（**投递归回调**）；**其余核心事件全部忽略**（含 `/stop`、自动 reset、message 事件、bootstrap、patch、Gateway 生命周期）。**必须在 handler 的 promise settle 之前 append**，脱离的异步后推会错过生产者的投递步骤。要控制正常 agent 回复或发取消，走**typed plugin hook**。→ 判据：**"hook 里写了一句回复"只在特定生产者那里真的会发出去**；副作用要挂到确实有投递的那条通道。**提升层**：工具/可复用 Skill。
- **（r958A-6）"文件存在 / 已注册 / 已启用"是三段，各有各的开关**：`metadata.openclaw.events` **至少一条才注册 handler**；`export` 默认 `default`，`hookKey` 默认 hook 名（**发现冲突仍按 hook 名判**）；`requires.bins` 要求**全部**可执行文件在 PATH、`requires.anyBins` **至少一个**、`requires.env` 每个变量非空（或由 per-hook `env` 提供）、`requires.config` 每个点路径为真；**`always` 只绕过二进制/环境/配置三类门槛，不绕过 OS 与启用策略**。启用要用 `hooks.internal.entries.<key>.enabled`，**不是 `HOOK.md` 顶层的 `enabled`**；旧 `metadata.clawdbot` 已不再读取，需手工改名合并（**工具不会自动改写**，旧块里的事件声明与 requirements 直接被忽略）；`install` 元数据**只是信息，不装依赖、也不让 Git spec 被 CLI 接受**。→ 判据：**排查"钩子没生效"按 存在→注册→启用 三段查，别一上来重写 handler**。**提升层**：工具/工作流。

## r961A · 事件订阅六条：家族键与精确键会双触发 · 三种等待语义 · 事件不是审计 · 未知键只警告 · stop 不是终局闸门 · 上下文按事件而异（来源：OpenClaw 官方《Hook event types and context》`docs.openclaw.ai/automation/hooks/event-types` 10,758 B / `cac73ab2db18`，2026-11-19 实拉）

- **（r961A-1）家族键与精确键是包含关系，同时订阅就会调两次；`session:compact` 既不是家族也不是通配**：可以订阅**精确键**，也可以订阅**裸家族**（`command`、`session`、`agent`、`gateway`、`message`）——**家族订阅会收到该家族下的全部动作**。原文明确警告：**不要为同一个新命令把同一个 handler 同时挂到 `command` 和 `command:new`，除非你就是要它被调两次**。另外 `session:compact` **既不是家族也不是通配**，必须分别订阅 `session:compact:before` 与 `session:compact:after` 两个精确键。→ 判据：**订阅前先做一次前缀检查**——"我这条键是不是别人的父集"；重复触发不会报错，只会让你的钩子悄悄跑两遍、代价翻倍。**提升层**：工具/可复用 Skill。
- **（r961A-2）钩子分三种等待语义：awaited、异步观察、有界等待——不能用同一套超时策略**：**awaited**（生产者等 handler 结束）包括 `command:new`/`command:reset`/`command:stop`、`session:compact:before`/`after`、`agent:bootstrap`；**异步观察**（不等）包括 `message:received`/`transcribed`/`preprocessed`/`sent`、`session:patch`、`session:auto-reset`；**有界等待**只有 `gateway:shutdown` 与 `gateway:pre-restart`——**初始等待有上界好让独立拆除先走，但超时不会取消 handler**；而**关共享状态之前，Gateway 会 join 真正的完成**，所以**一个永不 settle 的 handler 足以让进程内关闭卡住**。→ 判据：**"有界等待"只是给拆除让路，不是给 handler 兜底**；给 awaited 键写 fire-and-forget 的 handler，等于在关键路径上埋一个不确定延迟。**提升层**：工具/工作流。
- **（r961A-3）事件是观测点，不是完整审计，也不是拦消息的闸门**：**被抑制或判重的入站分发、以及没有 session key 的路径不会产出 message 事件**；**快速原生命令路径会跳过预处理事件**；`preprocessed` **只表示"这一阶段走过了"，不代表每个附件或链接都解析成功**；compaction 在发出 before 之后**可能被跳过或失败**，**重试还会再发一次 before**。→ 判据：**别拿事件流当"每条消息都记到"的证据**，也别指望在事件里拦住入站；要覆盖完整链路必须另有落盘审计点。**提升层**：工作流/可复用 Skill。
- **（r961A-4）未声明的键仍会被注册，只是加载器警告；自定义键没有生产者就永不触发**：像 `command:nwe` 这种**未知订阅依然会被登记**，**加载器会警告、`hooks info` 也会报出来**，但**core 不会发这个键**。**自定义键只有在自定义代码显式 emit 时才触发**——**在元数据里声明它，并不会创建一个触发器**。→ 判据：做**"声明了却没有生产者"的反向自检**（列出所有自定义键，逐个确认有 emit 点）；否则钩子长期空转，还让人以为功能在跑。**提升层**：工具/可复用 Skill。
- **（r961A-5）`command:stop` 不是自然终局闸门：它只覆盖"已授权的停止处理"**：它观察的是已授权的频道用户 Stop（**含 fast 与裸 stop 词**）、`chat.abort`/`sessions.abort` 客户端请求、Talk 语音取消与 `/acp cancel`；**不会**因 interrupt、restart、watchdog、operator 撤销、或 supersession 而触发，**也不是 agent 自然收尾的闸门**——那个契约要用 `before_agent_finalize`。另有一处细节：**`command:stop` 的钩子回复不会被投递**。→ 判据：**"停止"这件事有多个来源，选错一个就会漏掉大半场景**；要"结束前做事"就挂 finalize，不要挂 stop。**提升层**：工具。
- **（r961A-6）上下文按事件各自定义，字段与时机都不能跨事件假设**：`command:new`/`command:reset` 给 `agentId`、`sessionEntry`、`previousSessionEntry`、`commandSource`、`senderId`、`workspaceDir`、`storePath`，chat 命令路径还带 `cfg`；Gateway 调用方**不带 `senderId`**；Gateway reset 的 `commandSource` 是 `gateway:sessions.reset`，agent reset 是 `gateway:agent`，会话创建可能是 `webchat`。**`sessionFile` 可能只是 transcript 标识而不是可读磁盘路径**（别假设是 JSONL 文件）；chat 与 Gateway 路径**在 reset 的不同时刻发事件**，所以 `previousSessionEntry` **不是通用的"重置前"或"重置成功"回执**。`command:stop` 只带可选的 `sessionEntry`/`sessionId`/`commandSource`/`senderId`。→ 判据：**先读该事件的上下文清单再写 handler**；拿 A 事件的字段去 B 事件里用，拿到的是 `undefined` 而不是报错。**提升层**：工具/可复用 Skill。

## r961C · 规则化维护六条：零模型 · 资格与三级匹配 · request ID 派生幂等 · 先 dryRun · 排期与时区跳变 · 运行边界与停机补跑（来源：OpenClaw 官方《Knowledge maintenance》`docs.openclaw.ai/plugins/knowledge/maintenance` 7,462 B / `f2f9e0e515ee`，2026-11-19 实拉）

- **（r961C-1）能规则化的维护绝不上模型：无法解析就留"未链接"，不给不受支持的猜测**：这一趟只做一件事——**relink**：把 `knowledge_remember` 存下时没有 subject 的 claim 链到**它唯一命名的那一个实体页**。原文明确三条否定：**从不调用模型、从不创建页面或 store、从不改 claim 文本/证据/生命周期**；它借用的是某个 relink 实现里**免费的 `page` 与 `mention` 两档，没有模型档**——**解析不出来的 claim 保持未链接，而不是拿到一个不受支持的猜测**。→ 判据：**后台维护要"零推理"**；给常设任务加上模型，成本、延迟与不可复现性会一起进来。**提升层**：工作流/可复用 Skill。
- **（r961C-2）资格四条件 + 稳定 ID 序 + 三级匹配，匹配不到就明确标 `ambiguous`/`no_subject`**：合格 claim 必须**同时**：**active、valid、没有已链接实体、且引用了保留的 `knowledge_remember` 摘录**；处理顺序是**稳定 ID 序**（可复现）。匹配分三档：**`linked`（tier `page`）**——claim 的 `source_page` 本身就是一个活跃实体页；**`linked`（tier `hint`）**——`subject_hint` **恰好命名一个**实体页；**`linked`（tier `mention`）**——claim 文本按 ID、标题或别名**恰好命名一个**实体页且**没有竞争名**；其余一律 `ambiguous` 或 `no_subject`，**保持未链接**。→ 判据：**批量关联的判据要写成"恰好一个"，不是"最像的那个"**；"最像"会让维护任务悄悄制造错误链接。**提升层**：工作流。
- **（r961C-3）幂等键从"内容"派生：claim ID + revision + subject，中断重放不重复**：每条链接的 **request ID 由 claim ID、revision 与 subject 派生**，所以**中断后重放是重放而不是复制**；**无法发布的链接记 `failed`，下一趟重试**。链接本身是一个 `entities` 批注，走**常规 journal、receipt 与本地 Git 路径**发布。→ 判据：**幂等键要含版本号**；只用 claim ID，改过一次内容后重试就会被判成同一条而跳过新版本。**提升层**：工具/工作流。
- **（r961C-4）批量修复先 `dryRun`，再按同一 dryRun 值追 `nextCursor` 到 `null`**：`knowledge_relink` 在调用者授权分区内运行，**需要写入已启用**；`dryRun: true` **只报计数与每类最多 10 个样例、不发布**——原文要求**先跑它**；`limit` **1–500，默认 100**，约束单次检查多少条未链接 claim；续跑要**用同一个 `dryRun` 值跟 `nextCursor` 直到它为 `null`**；`include: "all"`（仅 dry run）**列出所有既无链接页也无 source page 的当前 claim，不管它是哪个工具存的**——但 **relink 只链 remembered claims，其余是留给人/agent 复核的**。→ 判据：**"预览—分批—收尾"三步要成套**；只给 dryRun 不给 cursor，等于逼用户一次跑全量。**提升层**：工具/可复用 Skill。
- **（r961C-5）排期用主机时区的本地民用时间，跳变与非法配置都有明确行为**：这一趟**默认开，每天 Gateway 主机时区 03:30**；它走**插件服务调度器**，所以**不出现在 automations 列表**；`schedule` 是**五字段 cron**（分/时/日/月/周）。规则细节：**春季前跳那天被跳过的午夜槽，不会丢弃次日匹配的槽**；**配置的时刻在前跳中不存在时就被跳过**；**非法 schedule 或时区不会禁用插件**——只是**不排期 + 记一条警告 + Settings → Maintenance 显示该错误**。→ 判据：**时区跳变要当成常态而不是异常**；写成"每天 03:30 一定执行"，一年会至少错一次。**提升层**：工具/工作流。
- **（r961C-6）运行边界：按 store/分区逐页、坏 store 不阻断其它、绝不同时跑两趟、停机错过会补跑**：每趟**遍历每个 store 及其每个会话分区，一页 500 条 claim**；**尚不存在或未就绪的 store 被跳过且绝不创建**；**一个 store 失败不阻断其它 store**；**插件重载或 store 重新分配会结束当前这趟**。**下一槽位与上次结果持久化在 `<state>/knowledge/registry.sqlite`**；**若某槽位在 Gateway 停机期间过去，下一趟在启动后 60 秒补跑**；**两趟绝不并发**。状态面：Settings → Maintenance 显示排期、下次、上次与每 store 计数；**有 `operator.read` 及以上、且 `operatorRead` 为真**的运维者可读同一份数据；每趟**只记一行汇总，任一 store 失败就升级为警告**。另有一条清晰分工：**维护只跑 relink、从不启动 agent 回合**；解析不了的 claim 交给单独的 agent 复核流程（默认每周日 03:45 或按需每晚 03:45，排在 03:30 之后），**会话分区不参与复核**。→ 判据：**常设任务的失败要"局部化 + 可补跑 + 不并发"**；一条坏数据让整趟停摆，是维护任务最常见的退化方式。**提升层**：工作流/可复用 Skill。

## r962C · 事件钩子六条：三档"可用"分开 · 重载先备后换 · 本地/远程与 agent 作用域 · 同事件串行不同事件不串 · 无超时无队列无 exactly-once · 钩子是可信代码非沙箱（来源：OpenClaw 官方《Hooks》`docs.openclaw.ai/automation/hooks` 12,613 B / `245f4ddb0db8`，2026-11-19 实拉）

- **（r962C-1）"可用"要拆成三档：满足要求 / 配置启用 / 已加载，CLI 只证明前两档**：**Requirements satisfied**（该 hook 的 OS、二进制、环境、配置要求在检查主机上通过）/ **Enabled by config**（per-hook 或来源策略允许，**工作区 hook 需显式 opt-in**，bundled 与 managed 在大范围发现开启时不需要那个 per-hook 开关）/ **Loaded**（运行中的 Gateway 选中它、import 了 handler、注册了事件，还需要总开关与配置的名字选择都允许）。**CLI 的 `ready`、`eligible`、`loadable` 只描述前两项加非空事件列表**——**不证明 Gateway 导入过 handler、不证明全局选择包含它、不证明它的事件触发过**。**验证要落到真实副作用或 hook 专属日志**：跑 `command-logger` 后到 `<state>/logs/commands.log` 里找那条带 `"action":"new"`/`"reset"`、时间与 `sessionKey` 的 JSON 行——**这证明 handler 跑过，而 `openclaw hooks check` 单独不证明**。→ 判据：**"装上了"和"跑了"之间隔着三层**；把 CLI 的 ready 当运行证明，是自动化排障里最常见的假阳性。**提升层**：工具/工作流。
- **（r962C-2）热重载是"先全部备好再一起替换"，失败就保留旧的一组，且不回放 startup**：**配置重载会先把选中的 handler 准备好，再一起替换**；**某个选中 handler 加载失败时，旧 handler 继续生效**；**已经在跑的事件用它原来的 handler 跑完，后续事件用新选择**；**重载不会回放 `gateway:startup`**。→ 判据：**热更新的安全边界是"旧配置仍在服务"**；逐个替换会在中途出现"一半旧一半新"的混合状态。**提升层**：工作流/工具。
- **（r962C-3）作用域三条：查清单可回退、改配置只改本地、`--agent` 只选工作区不是隔离注册表**：`hooks list`/`info`/`check` 请求的是**所选 Gateway 的清单**；**隐式本地 Gateway 在不可用或缺少 report 方法时可以回退到本地发现**；**配置了远程 Gateway 或显式 `OPENCLAW_GATEWAY_URL` 时不回退到本机的 hooks**。`hooks enable`/`disable` **永远检查并修改本地配置，不通过 RPC 改远程 Gateway**——要在目标主机上跑。`--agent
` **选的是要检查的工作区，不是隔离的 hook registry**；保存的 `hooks.internal.entries.
` **是全局的**；Gateway **只从它选中的工作区把目录 hooks 加载进进程级 registry**，**不会因为你检查过某个 agent 就加载所有 agent 的 `hooks/` 目录**；**要只对某个 agent 生效，handler 必须自己过滤事件的 agent 或 session**。→ 判据：**"检查范围"和"生效范围"是两件事**；把 `--agent` 当开关，会让一次检查意外改变全局行为。**提升层**：工具/可复用 Skill。
- **（r962C-4）同一事件内串行（家族先、精确后、组内按注册），不同事件之间不串行**：**同一事件的 handler 顺序执行：family listeners 先，exact listeners 后，组内按注册顺序**；dispatcher **await 每个 handler、捕获并记录抛出的错误、然后继续后面的 handler**；**目录 hooks 没有 priority 选项**。同时明确：**这不串行化不同事件**——**消息通知、补丁通知与自动 reset 可以与其它事件和 agent 处理重叠**。→ 判据：**"顺序"只在单个事件内成立**；跨事件假设有序，会在并发下得到间歇性错序。**提升层**：工作流。
- **（r962C-5）没有任何保证：无通用超时、无取消信号、无持久队列、无自动重试、无 exactly-once**：原文逐条否定：**没有通用 handler 超时、没有取消信号、没有持久事件队列、没有自动重试、没有 exactly-once 保证**；**重启或进程退出会丢在飞的工作**。要求：**副作用短且有界**——属于该 handler 的活要 await、**网络调用设超时、限制数据量、把操作设计成可重复**，让重试不产生重复效果；**别用 `void doHeavyWork(event)` 当通用解法**——那段工作**逃出了 handler 的等待与错误边界，可能活得比它的 session 或进程更久**；**需要持久 job 生命周期就用自有它生命周期的 automation 或 service**；**长命 timer、watcher、socket、client 属于有显式 shutdown 生命周期的 plugin service，不属于请求/事件 handler**。→ 判据：**"事件"是通知，不是任务队列**；把后台活塞进 handler，等于用一次进程重启丢掉它。**提升层**：工作流/可复用 Skill。
- **（r962C-6）内部钩子是可信代码、不是沙箱：它拿 Gateway 的文件系统/网络/环境权限**：**Internal hooks 是 trusted code，不被沙箱隔离**——**它们以 Gateway 进程的文件系统、网络与环境访问权限运行**；**启用前要审代码，尤其来自工作区或下载包的代码**。数据面纪律：**尽早过滤无关事件**；**不要记录消息正文、整份配置对象或凭据**——消息与会话数据可能是私密的；**只保留副作用所需的最小数据、保护输出文件、设置保留期**；**尝试完不打算留这些记录就关掉该 hook**。→ 判据：**"装个钩子"等于给一段代码 Gateway 级权限**；按装插件而不是按写配置来审。**提升层**：模型/工具。

## r963C · 钩子执行契约六条：六种 kind 六套语义 · 观察并发且忽略返回值 · 同步钩子忽略 Promise · 超时参数只界 await · 分档失败策略 · 配置优先级三级覆盖（来源：OpenClaw 官方《Hook reference》`docs.openclaw.ai/plugins/hooks/reference` 25,807 B / `aaed8d536830`，2026-11-19 实拉）

- **（r963C-1）六种 kind 是六套执行语义，不是六种命名**：**Modify** 顺序执行、结果按各钩子契约合并，**返回改写通常不改变传给后续 handler 的事件**；**Claim** 顺序执行、**第一个 `{ handled: true }` 胜出并跳过其余**；**Gate** 顺序执行、**block 终止后续**；**Observe** **并发执行、返回值被忽略**，emitter 可 await 完成也可 fire-and-forget；**Sync modify/gate** 同步、按优先级、**每个 handler 看到最新的消息，Promise 被忽略并记警告**；**Evaluate** 技能评估器并发跑、产出各自归因的结果。→ 判据：**先确定 kind 再写逻辑**；把 Observe 当 Gate 用，等于写了一段永远不会生效的检查。**提升层**：工具/可复用 Skill。
- **（r963C-2）优先级不串行化观察副作用；fire-and-forget 不是持久队列**：**优先级不会串行化 observation 的副作用**；**fire-and-forget 事件可以与后续事件重叠**；**回调不是持久事件队列**；**要贡献修改就显式返回，不要依赖就地改**。→ 判据：**"我按顺序注册了"只保证调用顺序，不保证副作用顺序**。**提升层**：工作流。
- **（r963C-3）触发资格由宿主在调用前执行，且"缺省即不限"**：**`eligibleTriggers` 只用于 `before_agent_reply`**，把宿主派发限制在 `cron`、`heartbeat`、`user` 中的一个或多个——**注册成 `["heartbeat","cron"]` 的钩子对用户轮不生效，包括恢复的用户轮**；**`eligibleDispatchKinds` 只用于 `reply_dispatch`**，限 `agent`/`acp`/两者；**省略、空、畸形或部分未知的列表保持"不限"**，**缺失或未知的 dispatch 上下文同样保持合格**；其它 kind 不接受这些选项。→ 判据：**过滤条件写错方向，会静默地让钩子在不该跑的轮次跑或不跑**。**提升层**：工具/工作流。
- **（r963C-4）超时只界"一次异步 await"，不取消 handler 也不打断同步 JS**：**`timeoutMs` 是 per-handler 的异步 await 预算**；**到期按该钩子的失败策略处理，但它不取消 handler、也不取消它的副作用**；**超时的 handler promise 会继续跑，因为钩子回调拿不到超时归属的取消信号**；`before_tool_call` 可能拿到工具调用的 `ctx.abortSignal`，**但钩子超时到期并不会 abort 它**；**钩子派发可以在插件工作仍在进行时释放它的 Gateway 准入**；**超时也无法中断同步 JavaScript**。→ 判据：**"超时了"不等于"停了"**；需要真取消就必须自己有生命周期。**提升层**：工作流/可复用 Skill。
- **（r963C-5）失败策略按钩子分四档，别假设"出错就拦"**：**`before_agent_run`、`before_tool_call`、`before_install` 默认 15 s，抛错或超时 → 阻断 run / 工具调用 / 安装**；**`before_model_request` 默认 10 s → 让模型请求失败，原始负载不发送**；**`before_channel_ingress` 默认 15 s → 拒绝持久入库且不记录策略异常内容**；**`before_agent_finalize`、`before_prompt_build`、`message_sending`、`reply_payload_sending`、`resolve_exec_env` 默认 15 s → 记录并跳过失败 handler，保留其它成功结果**；**`agent_end`、`before_compaction`、`after_compaction`、`skill_changed` 默认 30 s → 记录并继续**；**`channel_pairing_requested` 2 s、`gateway_stop` 5 s → 记录并继续**；**其它异步钩子（含 claim）默认无 runner 超时**；**`tool_result_persist`、`before_message_write` 没有异步超时，同步错误记日志、失败结果被忽略**。判据：**安全要求必须落在"出错即阻断"的 gate 上**；指望一个"记录并跳过"的观察/投递钩子在失败时拒绝操作，是错位的期待。**提升层**：工具/模型。
- **（r963C-6）预算配置三级覆盖：per-hook > 全局 timeoutMs > 插件自报**：运维可不改插件代码设预算——**`hooks.timeouts.<hook>` 覆盖 `hooks.timeoutMs`，后者覆盖插件里 `api.on(..., { timeoutMs })` 的值**；**两个运维字段只接受正整数、上限 600000 ms**；**已知慢的钩子用 per-hook 覆盖，别让一个插件在所有钩子上都拿到更长预算**。另有两条身份规则：**`matcher` 是非空的标准工具 id 列表，省略才匹配全部工具**，**空列表、通配、空白与 provider 专属别名都无效**；**`registrationId` 是一个插件内单次注册的稳定身份**（技能评估器拿它当 `evaluatorId`，否则用插件 id）。→ 判据：**预算要按钩子给，不要按插件给**；一个慢钩子换来全局放宽，是所有钩子一起变慢。**提升层**：工具/工作流。

## r964A2 · 运行时世代与工作池六条：快照原子发布 · 取代只能重试一次且不许重放 · 执行中钉住世代 · 池上限与过载错误 · 结果/结算/释放是三件事 · 读者池封顶两工（来源：OpenClaw 官方《Agent runtime architecture》`docs.openclaw.ai/agent-runtime-architecture` 12,188 B / `dcb7289036c4`，2026-11-19 实拉）

- **（r964A2-1）模型运行时"世代"是原子快照，旧世代不与新世代的部分共存**：Gateway 启动与 config/plugin/auth 发布时，**为每个已配置 agent 构建一代预备模型运行时**；每代把**发现的 auth 模板、模型注册表、投影后的模型目录作为一个原子快照拥有**；agent 运行从该快照**fork 出可变的 auth 与注册表存储**；**浏览、status、cron、doctor、TUI、PDF 与图像路径读已发布目录，不再重复做文件系统发现**；**失败或过期的世代永远不会与更新的部分世代同时被服务——生命周期所有者必须先发布一份完整替换**。→ 判据：**"发布了"必须等于"整套都可用"**；半套新配置比旧配置更危险。**提升层**：工作流/工具。
- **（r964A2-2）被取代的准备只重试一次，且绝不重放模型请求或工具**：运行时选择**在请求方 agent 的 scope 内解析，然后才变成 owner key**；**租约准入把这份预备选择带下去，并读确切 owner 的快照**；**重试必须观察到 owner 或发布闸门发生变化——发布状态未变就以可重试错误失败，而不是阻塞 Gateway 事件循环**；**若发布取代了尚未完成的运行准备，准入会在当前世代上再准备一次，然后才报可重试错误**；**一个已经捕获 dispatch 世代的回复，若该世代被替换，也可以在执行前丢弃最初的选择、进入当前准入**；**这些重试不重放模型请求或工具**。→ 判据：**"重试"要重的是准备，不是已发生的副作用**。**提升层**：工作流/可复用 Skill。
- **（r964A2-3）一旦开始执行，嵌套工作钉在被准入的世代上**：**execution 开始之后，嵌套工作保持钉在它被准入的那个世代**；**此时更换 plugin owner 会把不同世代的回调与资源混在一起**。配套数字：**auth 触发的发布允许最多两次新世代重试来应对取代，耗尽仍是带类型的可重试错误，之后的请求可以通过正常目录恢复取回配置 owner**；**其它生命周期失败保留原有的单次新世代重试**。→ 判据：**执行期不许换地基**；中途换世代是"混合状态"，不是"热更新"。**提升层**：工作流。
- **（r964A2-4）工作池准入双上限，超限报 `overloaded` 而不是排队到天荒地老**：**准入包含已排队、准备中与运行中的任务**；**每个池默认 128 个待处理任务与 256 MiB 生产方上报的保留输入**，**compute 池还共享这两项待处理上限**；**生产方直接给已知输入大小，不做额外序列化**；**这限制的是"上报的输入保留量"，不是 worker 堆的总占用**；**超出的工作以 `WorkerTaskError.code = "overloaded"` 失败**。→ 判据：**限额要写清"限的是什么"**；把输入保留量当内存总量，会误判容量。**提升层**：工具/工作流。
- **（r964A2-5）结果、执行结算、资源释放是三个独立事实，不能用一个"完成"表示**：包**把任务结果、执行结算与资源释放作为分开的事实保留**——**一个被保留的任务可以已经返回结果，而它的 owner 仍持有 worker 与输入额度**；**原生操作、数据库资源与清理回执让这个区分成为必需，通用任务队列替代不了这些 owner**。取消的细节：**取消会保留执行许可与输入预留，直到 worker 停止且异步输入准备落定**；**若初始停止成功，结果拒绝跟随其执行回执而不等准备完成**；**停止失败可能更早拒绝，同时保留原生托管与待处理回执以便重试**；**成功的池关闭会 join 剩余的准备与输入清理，优雅轮换可以在被取消的准备落定前结束**。→ 判据：**"返回了结果"不等于"资源已经还回去"**；把两者合并记账，会在取消/关闭时泄漏。**提升层**：工作流/可复用 Skill。
- **（r964A2-6）读者池封顶两个 worker，但"阻塞在数据库"的那类按 CPU 放宽**：**读者池即使主机核多也封顶两个 worker**——**多余读隔离只会复制已加载代码与缓存，帮不了队列本来就短的工作负载**；**compute 池保留四 worker 上限，writer 与 singleton 保持串行**；**池按需创建 worker 并使用既有空闲退休**；**物理会话磁盘记账用读者上限，让独立存储可并发扫描而不用为每个存储起 worker**；**共享状态读者保留至少两个槽位，使一次被持有的结算读不会阻塞一次新的目录读**；**前台转录历史与搜索也用两 worker 读者上限**，**例外是 PostgreSQL agent 存储上的历史：每核两个 worker、超过一核时所以最多四个，因为那些 worker 大部分时间阻塞在数据库桥回复上**。另有观测：**本地 `node:diagnostics_channel` 的 `openclaw.worker.task` 订阅者可观察队列、准备、执行墙钟、消息传输时间与待处理任务/输入计数**——**这些事件不含任务输入**，**执行墙钟含 worker 启动与宿主等待**；**模型上下文转录读有 3 分钟本地 worker 截止时间以容纳慢硬件冷启动，调用方取消仍会停止读取**；**本地 worker 截止时间会停止模型回退，且不会把 provider 凭据标记为不健康**；**上下文读失败报 "Context preparation timed out locally"**。→ 判据：**并发度要按"阻塞在哪"定，不按 CPU 核数定**；按核数无脑放大读者，只会复制缓存。**提升层**：工具/工作流。
