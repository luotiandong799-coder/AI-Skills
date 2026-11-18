---
name: ei-reliability
description: 执行可靠性工程（Execution Intelligence · Reliability）。当任务涉及长流程、多步骤、可失败/可重试的写操作、跨系统动作、需要崩溃续跑或补偿回滚时调用。提供 Saga 编排、补偿事务、幂等键、断点续跑（持久化步骤状态）、有界重试+抖动、死信队列、超时。与 execution_intelligence.py 互补：本技能管"失败后怎么不丢状态、能续、能回"，EI 管"规划/门禁/证书"。
module: EI
modules: EI,VI
version: 1.3.0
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
