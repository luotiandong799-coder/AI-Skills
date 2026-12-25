---
name: ei-reliability
description: 设计可失败长流程的可靠性机制：Saga 补偿、幂等键、断点续跑、有界重试+抖动、死信队列与错误预算燃烧率告警。适用：多步写操作、跨系统调用、崩溃续跑或防雪崩。不适用：任务开跑前 EDG 规划与 CCS 证书（转 execution-intelligence）或单次 bug 排障（转 wb-debug-loop）。
module: EI
modules: EI,VI
version: 3.91.35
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
## r1216B-2 · 外置密钥是“引用”不是“搬家”（2026-12-10 实拉；全文见 `references/knowledge-base.md` 下沉区，内容零丢失；本行仅留路由）
## r1219C · 错误预算与多窗口燃烧率：告警按「预算烧得多快」，不按「错误率过了哪条线」（EI · 2026-12-10 实拉，≥2 独立域一手交叉，3 独点；全文见 `references/r1219C_错误预算与多窗口燃烧率告警.md`）
- **★燃烧率定义与阈值推导，14.4 不是魔法数**：`burn rate = error rate ÷ (1 − SLO)`；BR=1 恰好在窗口末耗尽预算，14.4 表示 30 天预算约 2 天烧完。阈值来自 `budget share × SLO window ÷ alert window`——`0.02 × 720h ÷ 1h = 14.4`（Google SRE Workbook 第 5 章，sreference 逐字）。→ 判据：换 SLO 周期/窗口必须重算阈值，照抄 14.4 是错的（28 天窗口为 13.44/5.6/0.93）。
- **★长短窗 AND，短窗=长窗 1/12，四性全优**：长窗回答「这次消耗值得叫醒人吗」（显著性），短窗回答「现在还在发生吗」（快速复位）；两窗必须同时越阈。Workbook 起始值：Page 1h+5min @14.4×（2% 月预算）/ 6h+30min @6×（5%），Ticket 3d+6h @1×（10%）。四性=precision/recall/detection time/reset time——单一阈值告警 precision 差或 reset 慢，加 `for:` 会连严重故障一起延迟。→ 判据：告警配置要写明长窗、短窗、燃烧率与预算占比四元组。
- **★分母对齐 SLI，低流量单独处理**：sre.wang 逐字——若 SLO 只看付款完成率，就不能拿所有 HTTP 请求做分母（健康检查的海量成功会稀释付款失败；网关重试会放大计数）；数据延迟/缺口不能把「没观测到」记成零错误。10 req/h 时单次失败即 10% → 合成流量/合并 SLO/加长窗口/设最少事件数。→ 报四件：SLI 好事件与总事件定义、可观测范围、预算换算、阈值随流量的修正。与 §负载丢弃/§重试预算分工：那些控容量，本条控「何时叫人」。
- 来源：SREference《Multiwindow, multi-burn-rate alerting》全文（四性/公式/阈值表/28 天变体）；sre.wang《可靠性度量不是堆指标》多窗口燃烧率段（14.4 推导）；vedgupta《SLOs and error budgets》交互推演（预算消耗/告警时间线）；RousselTM《Alerting on error budget burn rate》PromQL 与低流量。均 2026-12-10 逐字。
> 学习轮/来源条目共 287 节，原文已整段下沉 `references/knowledge-base.md`（按 `rXXXX` 或关键词检索）；正文只保留常驻操作手册。
## r1222C-2 · 自愈的边界：只提案不发布，只修它验过的 · （全文已下沉 references/knowledge-base.md 同名小节，r1505A-2 正文预算下沉）
## r1226C-2 · 容错不是“有备件/会重试”：备件要能检测+改道+给状态；checkpoint 必须活过它所防的故障，语义校验不能拿 schema 顶替（来源：n8n《Fault Tolerance》2026 年博文，正文 11,018 字 / 40,774B，2026-12-11 r1226C 本轮实拉；逐串命中 `fault tolerance vs redundancy vs high availability` / `The checkpoint needs to survive the failure it's meant to protect against` / `Valid JSON doesn't prove that a customer ID exists or that a refund amount is allowed` / `Retrying may produce another plausible mistake, so a successful response still needs validation` / `shared points of failure` / `bulkhead boundaries need to match the failure risk` / `monitor incorrect outcomes alongside execution errors` / `A failed request doesn't always need another attempt`）
- **★容错 ≠ 冗余 ≠ 高可用**：多一台备机只是冗余；只有“检测到故障 + 把流量改道 + 把状态交过去”三件事齐了，备件才构成容错。HA 允许短暂中断后恢复，FT 要求不中断继续跑；两者都不能跨过共享故障点。→ 判据：**有备件不等于有容错**；先问“故障怎么被发现、谁改道、状态在哪”，答不出三件就是冷备。
- **★共享故障点会让“双机”一起死**：同一电源、同一网络、同一数据库、同一区域、同一配置中心，都会把两个副本变成一个故障域。→ 判据：**先画故障域，再谈副本数**；副本数翻倍但故障域没分开，只是把单点变成“更贵的单点”。
- **★checkpoint 必须活过它所防的那个故障**：把 checkpoint 写在同一块盘、同一个进程、同一个可用区，盘坏/进程崩/区挂时它和主状态一起消失；恢复前还要验证保存的状态本身有效，否则会把更早的错误一起复活。→ 判据：**恢复点的存放位置要落在故障域之外**；只问“有没有 checkpoint”不够，要问“它防的那个故障发生时它还在不在”。
- **★schema 只证形状，业务规则才证“这件事能不能做”**：合法 JSON 不证明 `customer ID` 存在、也不证明退款金额在允许范围内；这些必须查业务规则/主数据/额度。→ 判据：**解析通过只是进入业务校验的门票**；拿 JSON Schema 当业务验收，等于把“格式对”误读成“事情对”。
- **★重试 LLM 可能只得到“另一个看起来合理的错误”**：原文明确重试会产生 `another plausible mistake`，所以成功响应仍要过验证。→ 判据：**模型重试后的“成功”不是证据**；要对照事实源、规则或可执行检查，不能因为格式正常就放行。
- **★部分成功是最难的失败：工具可能已经执行，只是响应超时**：此时直接重试会重复副作用；恢复边界应保存“已验证状态 + action ID + confirmed outcome”，结果不确定时先对账再重放写。→ 判据：**先确认落地，再决定重放**；没有 confirmed outcome 的写操作，一律按“可能已发生”处理。
- **★AI Agent 的失败分四层，别都塞进“模型不行”**：LLM 层（生成错）、工具/API 层（部分成功、超时、返回错）、状态层（context rot、脏 checkpoint）、安全层（间接注入）。→ 判据：**分层定位，分层修**；把所有失败都归到 prompt，会让工具与状态问题永远复发。
- **★舱壁边界要匹配故障风险，独立队列不等于独立资源**：队列分开了但共享内存、DB 连接池、线程池，仍会一起被拖死。→ 判据：**隔离要隔离到会一起耗尽的那一层**；只分逻辑队列是假隔离。
- **★监控要同时看“执行错误”和“错误结果”**：只盯异常/超时，会漏掉“成功返回了错误答案”的静默失败；后者不进回归，下一次还会发生。→ 判据：**错误结果与执行错误并列进看板**；只看 5xx 的监控会放过业务错。
- **与既有可靠性条目的分工**：已有条目管有界重试、熔断、限流、舱壁、幂等键、Saga 补偿、checkpoint 落盘；本条补**容错三件套、共享故障点、checkpoint 跨故障域、schema/业务双校验、plausible mistake、部分成功对账、四层失败、错误结果监控**，重叠约 45%，独有增量 >55%。→ **提升层**：工作流（失败分层与恢复准入）/ 工具（checkpoint 外置与对账）/ 可复用 Skill（容错验收单）。触发词：fault tolerance vs redundancy vs high availability、detect reroute state、shared points of failure、checkpoint survive the failure、valid JSON doesn't prove、plausible mistake、partial success、confirmed outcome、bulkhead boundary、incorrect outcomes。
> 学习轮/来源条目共 288 节，原文已整段下沉 `references/knowledge-base.md`（按 `rXXXX` 或关键词检索）；正文只保留常驻操作手册。
## r1229A-1 · 凭据解析失败要按 owner 隔离降级，远程执行者的权限要按“每次派发”授予（来源：OpenClaw 文档 `start/why-openclaw/secrets` 918 字与 `start/why-openclaw/the-trust-boundary` 3,872B，2026-12-11 r1229A 本轮重新实拉；逐串命中 `Retryable resolution failures for mapped, isolatable owners let the Gateway start degraded` / `requests to it fail with a typed error, nothing falls back to a different credential` / `doctor and status name every degraded owner with a redacted reason` / `Gateway ingress-auth failures, unknown ownership, and invalid secret configuration still prevent startup` / `per-dispatch minted credentials, stored hashed at rest with a ten-minute TTL` / `holds no standing model, GitHub, or cloud credential` / `The durable transcript lives only on the Gateway` / `The worker sees a bounded per-turn context window and does not persist a local transcript copy` / `The node installs no packages and runs no lifecycle scripts` / `enforced by node-local config the Gateway's launch request cannot express`）

- **★一个凭据源坏了，只降级依赖它的 owner，不让整机停摆，也绝不允许“换一个凭据顶上”**：可重试的解析失败只让**已被映射、可隔离的 owner** 进入降级态，Gateway 照常启动；对该 owner 的请求返回**类型化错误**，不静默回退到其他凭据；`doctor` 与状态页逐个点名降级 owner，但原因**脱敏**。反之，入口鉴权失败、归属不明的凭据、配置本身非法，仍然**阻止启动**。→ 判据：**“解析失败就全局挂”与“解析失败就悄悄换成备用 key”都是错的**——前者放大爆炸半径，后者让错误的身份静默执行。**提升层**：工具（owner 级隔离与类型化错误）/ 工作流（降级启动 + 脱敏排障）。
- **★远程执行者不持有常备凭据：每次派发现铸、只存哈希、十分钟 TTL，推理经控制面代理，持久 transcript 只留在控制面**：云工作机拿到的是**per-dispatch 铸造的凭据**，静态存储只有哈希，TTL 十分钟；它**不持有常备的 model / GitHub / cloud 凭据**，模型推理由 Gateway 代理。**持久 transcript 只在 Gateway**，worker 只看到**有界的当轮上下文**，**不在本地留 transcript 副本**。配对节点侧同理：**不装包、不跑生命周期脚本**，且可用**节点本地配置**给每个托管会话单独上容器——这份收紧**是 Gateway 的启动请求表达不出来的**。→ 判据：**“worker 里放一份长期 token 方便复用”把爆炸半径从一次派发扩大到整段会话**；**“本地也存一份 transcript 好恢复”把唯一真相变成两份**。**提升层**：工具（派发级凭据与代理推理）/ 工作流（控制面单点持有 transcript）/ 可复用 Skill（远程执行授权面清单）。

## r1231C-1 · 排查别回原平台：嵌套步骤透传 + 标准协议导出 + 升级不重建看板
- **★嵌套子工作流的失败要能在外层监控里一步直达**：把子工作流的逐步骤明细随父运行一起送进团队已在用的监控平台，人不必在两个界面间弹跳找原因。→ 判据：**报错必须自带上游谱系**（哪一层、哪一步、什么入参、什么返回），只给父层一个错误码等于把定位工作又推回给人。
- **★导出走标准协议而不是厂商 SDK**：应用与 agent 的 trace 通过 OpenTelemetry 送到任意标准观测工具，采集端不绑定某一家的私有格式。
- **★版本升级不能逼人重建看板**：升级到新版本观测后端时既有看板继续可用、历史数据继续可读。→ 判据：**采集契约与展示层解耦**，否则一次升级就把积累的告警规则与基线清零。
- **★工具调用要能实时看，而不是事后翻日志**：在运行视图里直接观察 agent 调了哪个工具、传了什么、回了什么，把"哪一步开始偏"从推断变成观察。
- **★子步骤明细至少四列**：步骤名、入参摘要、耗时、状态。缺耗时看不出"慢在哪"，缺入参就无法复现——只透传一个"子流程失败"的父节点，等于把可观测性做成装饰。
- **★观测通道自身也是被保护面**：导出端点要鉴权与限流，不能因为"只是观测"就默认开放；聚合指标与逐节点可观测是两层，别拿前者冒充后者（沿用 Cap37 ④ 的判据）。
- **★落地动作**：接到一个跨层失败，先按谱系定位到具体子步骤，再判断是入参错、工具错还是模型选择错；三层混在一起看，只会得到"整个流程不稳"这种无法修的结论。
- **★反例**：只给父层错误码、或只给一张截图，等于让人重跑一遍才能定位；把"能重跑"当成可观测性是偷懒，必须同时给出可核对的入参与返回。
- **提升层**：工具（观测接入）/ 工作流（跨层定位）。触发词：nested workflow visibility、OpenTelemetry export、Langfuse v4、live agent tool activity、跨层谱系。

## r1234A-2 · 回复路径上的记忆步骤“失败不阻塞回复”：每步有超时/降级，失败只降回忆质量；会话类型先门控再记账

来源：docs.openclaw.ai/concepts/memory-architecture 3,707 字，2026-12-11 r1234A 本轮实拉；逐串命中 `Failures never block replies. Every memory step in the reply path has` / `recall quality; it never eats a turn` / `Session-kind gating. Cron, heartbeat, and sub-agent sessions do not` / `multiple list entries, and recall never starts Git once per message`

- **区分两类失败**：回复路径上的记忆/检索步骤失败 → **降级继续**（少一点回忆质量，绝不吃掉整轮）；写入与固化步骤失败 → 可重试、可丢弃，但不许把错误写进长期记忆。
- **每步都有预算**：召回、注入、冲刷各自带独立超时，超时按“空结果 + 标记”返回，不做同步等待。
- **先门控再记账**：cron、heartbeat、子 Agent 会话不参与记忆候选计数，避免后台轮次污染“哪些对话值得记”的判断。
- **别为每条消息拉一次仓库**：检索固定在会话开始或显式触发时做，逐条消息重跑会把延迟累加到每轮。
- **提升层**：工作流（回复路径降级链）/ 工具（超时与空态标记）。触发词：never block replies、记忆降级、recall 超时、session-kind gating、不做同步等待。

## r1234B-1 · 中断后能否重试看“派发是否真的开始”：只有正面证据才能重放，丢失/不可读响应一律按“可能已执行”处理

来源：docs.openclaw.ai/auth-credential-semantics 6,460 字，2026-12-11 r1234B 本轮实拉；逐串命中 `only with positive evidence that dispatch never began, a documented` / `grants or do not document reuse. A lost or unreadable response, timeout` / `normal bounded transient cooldown (initially 30 seconds, at most five minutes)`

- **三分判定**：①有正面证据未派发（连接失败在发送前、明确的 4xx 拒绝）→ 可安全重试；②已派发但结果未知（超时、连接断在响应前、响应体不可读）→ **按已执行处理**，只能走对账/查询补偿，不能重放；③已派发且成功 → 不再重试。
- **别把“没收到回执”当失败**：多数重复扣款、重复发货都出自这里。缺回执等于状态未知，不等于失败。
- **瞬态冷却有界**：限流类失败用“初始 30 秒、上限 5 分钟”的有界冷却退避，到上限就报给人，不做无限指数退避。
- **提升层**：工作流（重试前先判派发态）/ 可复用 Skill（幂等判据三态）。触发词：dispatch never began、正面证据、state unknown、重放、对账补偿、有界冷却。

## r1234C-2 · 重试要“观察到变化”才有意义：owner 或发布代际未变时只返回可重试错误；代际被替换只重做准入、不重放模型请求与工具

来源：docs.openclaw.ai/agent-runtime-architecture 1,435 字，2026-12-11 r1234C 本轮实拉；逐串命中 `Retries must observe a changed owner or publication gate; unchanged publication state fails with a retryable error instead of blocking the Gateway event loop.` / `If publication supersedes unfinished run preparation, admission prepares again on the current generation once before reporting a retryable error.` / `A reply whose captured dispatch generation was replaced can also discard that initial selection before execution and enter current admission.` / `These retries do not replay model requests or tools.`

- **重试的前置条件**：要么归属换了（owner 变化），要么发布代际换了（新版本已生效）。两者都没变时，重试同一个请求只是原地空转——应立刻返回“可重试错误”而不是挂住等待。
- **绝不为了等变化而阻塞**：等代际是一种轮询，会卡住整条事件循环；把状态作为返回值交出去，让上层决定是否再试。
- **代际被替换后的重做范围**：只重做“准入”（重新读当前 owner 的配置快照），**不重放**已经发出的模型请求与工具调用，避免重复副作用。
- **提升层**：工作流（重试三条件）/ 可复用 Skill（代际与归属判据）。触发词：changed owner、publication gate、generation、retryable error、不重放、准入重做。

## r1235C-1 · 并行命令共享一份资源额度：起更多不会成倍放大，I/O 按会话分桶，取消只回收自己那棵命令树

来源：docs.openclaw.ai `tools/exec.md` 10,538 字，2026-12-11 r1235C 本轮实拉；逐串命中 `A single command can use the unused allowance; starting more commands does not multiply it.` / `The RAM allowance starts from physical memory or the Gateway's cgroup constraint, whichever is smaller.` / `Commands with the same session key share a child ceiling of half that aggregate read/write bandwidth and IOPS budget. Starting more commands in one session does not increase its share.` / `Command cancellation and memory-limit enforcement still target the owned command tree.`

- **并行≠扩容**：前台、PTY、后台、持久命令共用同一份内存额度；单条能用“没人用的那部分”，但多开几条不会把额度翻倍——按并行数估算吞吐会高估。
- **额度取小值再预留**：内存额度从物理内存与 cgroup 约束中取更小的那个，并为宿主机与网关留出比例预留；小主机上退化为“单条命令”的额度口径，不会因为多开而变宽松。
- **I/O 按会话分桶**：同一 session key 的命令共享“总量一半”的读/写带宽与 IOPS 子上限，多开不增加份额；无 session key 的命令另享一个子上限。分桶是防单会话独占，不是均分调度。
- **取消的范围要精确**：取消与内存限制只作用于自己那棵命令树，不连带终止同会话其他命令——清理时要按进程树回收，不能按“整个会话”一刀切。
- **提升层**：工作流（并行度与资源预算的估算口径）/ 工具（取消范围判定）。触发词：shared workload budget、does not multiply、child ceiling、session key、owned command tree。

## r1236B-2 · 重试预算只认“有效租约”：过期/被替换的占用不扣预算；宁可偶发重复也不丢回复

来源：docs.openclaw.ai `concepts/retry` 6,818 词，2026-12-11 r1236B 本轮实拉；逐串命中 `Producer leases last 60 seconds and renew every 20 seconds while the owner is active.` / `An expired or replaced claim does not spend the remaining budget; recovery can acquire a fresh claim before retrying.` / `Without that proof, only an ordinary agent final text (no media, interactive controls, or tool-initiated action) is resent, once per entry, accepting a rare duplicate over a lost reply.` / `If that resend is also interrupted, recovery stops and the uncertainty notice is sent.`

- **租约制**：投递方持 60 秒租约、每 20 秒续一次；持有者死了租约自然过期，别人能接手，不用人工清理锁。
- **预算按“有效租约”计费**：过期或已被替换的 claim 不消耗剩余重试预算——否则一次崩溃就会把预算烧光，恢复时反而无额度可用。
- **重复与丢失的取舍写死**：拿不到渠道对账证据时，只重发“普通纯文本最终回复”（不含媒体、交互控件、工具发起的动作），每条只重发一次，明确接受“极少数重复”换取“不丢回复”。
- **第二次仍中断就停**：发不确定通知，不再循环；不确定不等于可重放。
- **提升层**：工作流（重试预算与租约）/ 工具（恢复判定）。触发词：producer claim、lease、delivery-attempt budget、rare duplicate over a lost reply。

## r1236C-3 · 连接失败七型分诊：限流只等锁、权限只升 scope、指纹不符先验身份——别把“连不上”都当凭据错

来源：docs.openclaw.ai `concepts/session-attachment` 5,728 词，2026-12-11 r1236C 本轮实拉；逐串命中 `rate-limited Too many failed authentication attempts caused a temporary lockout.` / `Do not rotate credentials merely because the Gateway is rate-limited.` / `scope-mismatch The stored device token is valid but lacks the requested operator scope.` / `TLS fingerprint mismatch The presented certificate does not match the configured or explicit pin.` / `Change the pin only after confirming the Gateway identity.`

- **限流（rate-limited）**：是失败次数太多导致的临时锁定——等锁过期再试；**不要因为被限流就轮换凭据**，那会把“等一会儿”变成“改配置引入新故障”。
- **权限缺（scope-mismatch）**：令牌有效但缺所需操作 scope——走审批把 scope 升级，不是重新发凭据。
- **凭据被拒（auth-rejected）**：显式凭据错，或配对令牌被撤销/轮换——先验显式凭据；令牌过期用 rotate 或重新配对。
- **指纹不符（TLS fingerprint mismatch）**：证书与 pin 不匹配——先验网关身份，确认后才改 pin；顺序反了就是把中间人固化进信任。
- **不可达（unreachable）**：查进程与路由（隧道/Tailnet），跟凭据无关。
- **落地口径**：遇到“连不上”，先分型再动作：限流→等；权限→升 scope；凭据→换/rotate；指纹→先验身份；不可达→查链路。
- **提升层**：工作流（故障分诊顺序）/ 工具（凭据处置）。触发词：rate-limited、scope-mismatch、TLS fingerprint、rotate credentials。

## r1237C-2 · 工具 schema 的三条硬规则与根级组合子：不通透就会“整工具静默消失”，且扁平化后服务端必须自己校验组合
- **原文事实**（Claude Code《Connect Claude Code to tools via MCP》`https://code.claude.com/docs/en/mcp.md`，2026-12-11 r1237C 本轮实拉；逐串命中 `Top-level property names must be 1 to 64 characters long and use only ASCII letters and digits, `_`, `.`, and `-`` / `The schema must be valid against the JSON Schema draft 2020-12 meta-schema` / `A schema that declares any other dialect skips this check` / `Claude Code excludes that tool. The server's other tools are unaffected` / `The Claude API doesn't accept those keywords at the schema root` / `Claude Code flattens the schema into a single object and prepends a sentence to the tool's description that tells Claude which parameter groups belong together` / `anyOf and oneOf: properties from every branch are merged, and each branch's required list is described in the tool description` / `Your server receives whichever arguments Claude chose, so keep validating the combination server-side` / `Claude Code leaves an MCP tool out … when its full name is over 128 characters`）
- **判据**：① **属性名**是 1–64 字符、仅 ASCII 字母数字与 `_ . -`；带中文/空格/方括号的键会让整个工具被剔除，而**同一个服务器的其他工具照常可用**——所以“某个工具莫名不见”先看 key 命名，不要怀疑连接。② 声明了非 draft 2020-12 的 `$schema` 会**跳过**元 schema 校验，等于自己关掉护栏；自建服务器时要么不声明、要么声明 2020-12。③ 根级 `anyOf/oneOf/allOf` 会被**扁平化**成单对象、并把“哪些参数属于一组”塞进描述；扁平化后组合约束只剩文字说明，**服务端必须自己校验参数组合**，不能指望模型遵守描述。④ 工具全名（含 `mcp__server__` 前缀）超 128 字符会被静默排除——建工具时把名字当资源预算管。

## r1240C-2 · 后台会话的持久化边界：进程会死、状态不会，附着/窥视不等于重启（来源：Claude Code《Agent view》 https://code.claude.com/docs/en/agent-view ，2026-12-11 r1240C 本轮实拉 22,106 词；逐串命中 `so you can close agent view, close your shell, or start a new interactive session and your dispatched work keeps going` / `Session state persists on disk through auto-updates and supervisor restarts` / `Their processes resume on wake and the supervisor reconnects to them` / `Claude restarts it from its saved conversation` / `Detaching never stops a background session` / `A shell command Claude is running in the foreground: it stops`）

- **★后台会话由独立 supervisor 进程托管，不依赖任何终端**：关掉 agent view、关掉 shell、另开一个交互会话都不影响它们继续跑；状态落盘，能穿过自动更新与 supervisor 重启，机器睡眠也在保留，唤醒后进程恢复、supervisor 重连。
- **★进程死了行还在**：行上出现 `∙` 表示进程已退出，仍可窥视；此时回复或按 `Enter` 会**从已保存的会话重启**，不是新开。→ 判据：**"看到进程退出"不等于"任务没了"**，先看会话状态再决定重派，否则会重复劳动。
- **★睡眠后可能"活着但不响应"**：一个在响应中途被睡眠打断的会话，恢复后可能卡住；打开该会话时 supervisor 会重启其进程并继续。判据：卡住先打开一次触发重启，别急着判定失败。
- **★窥视/附着/离开都不改变运行态**：`Space` 打开窥视面板看最近输出或待答问题，直接回复即送达；回复以 `!` 开头则作为 Bash 命令发给该会话；回复恰好是 `/stop` 会立即停掉会话（工作或等待中皆可）。`←`、`Ctrl+Z`、`/exit`、双击 `Ctrl+C` 都只是离开，**从不停会话**。
- **★会话切换会中断"前台"工作**：把会话移到另一个界面时，正在前台跑的 shell 命令会停（可按 `Ctrl+B` 先转后台），你刚输入还没送出的提示、等 hook 的提示也会停或丢。→ 判据：**长命令先转后台再切会话**。
- 成本提醒：后台行摘要由模型每隔几分钟重写一次以保持新鲜，这会持续计费；会话多时摘要成本不可忽略。
- 提升层：工作流（长任务托管与接续）/ 工具（后台会话状态语义）。触发词：supervisor process、状态落盘、`∙` 进程退出可重启、睡眠后不响应、peek/attach/detach、/stop、前台 shell 会停、行摘要成本。

## r1245C-2 · 定时/自动化运行的“欠账与预算”语义：过期不重放、自删要等投递确认、槽位只填不满（来源：docs.openclaw.ai `automation/cron-jobs/how-it-works` 16,780 字符，r1245C 实拉）

- **★启动期过期作业是“重新排程”，不是“立即重放”**：Gateway 启动时，需要 agent 执行的逾期作业会被**重新排定**，把模型/工具执行挡在启动流程之外；启动补跑的延迟能扛住标签或 payload 校正与再次重启，只有**改日程**才重新做调度决策。→ 判据：**“补跑”的正确副作用是延后，不是堆积**；开机瞬间把所有欠账一起放出去，等于自己 DDoS 自己。
- **★成功的槽与跳过的槽都不回补，跑完后错过的槽才可补**：一次成功或跳过运行期间错过的 cron 槽**不在重启时重放**；只有那次运行**结束之后**错过的槽才进入可补范围；强制运行仍保留其原定 occurrence 待定。→ 判据：**回补边界＝“这次运行覆盖的时间窗”**；把运行期间的槽也算欠账，会让一次慢跑变出一串补跑。
- **★一次性任务自删的前提是“投递被确认”**：`--at` 任务只有在投递被确认（已投递、或明确抑制、或显式 best-effort）后才自动删除；投递失败或状态未知时，任务**保持禁用留待检查**，且**不重放 payload**。→ 判据：**“删任务”与“送到人”必须解耦**；先删再送，失败就永久丢件。
- **★单次运行预算与单模型尝试预算相互独立**：`--timeout-seconds` 优先；否则 isolated/detached agent-turn 由调度器 **60 分钟**看门狗兜底，command 任务 **10 分钟**、script **5 分钟**；这与每模型尝试预算（默认 48 小时）互不重置——**换 fallback 不会重置调度器截止时间**，准备、执行、投递都计入，等会话或执行槽的显式等待会**暂停预算**、准入后继续计时。→ 判据：**两层超时必须分开命名**；“模型还能跑”不等于“这次运行还没超时”。
- **★并发是“默认 8 + 内存条件扩到 16”，且运行中的作业永不被停**：队列每次排空时（有运行结束或有作业到期）只要**可用内存 ≥1 GiB** 就多启一个，上限 16；正在跑的作业不会被停，条件检查不占槽。provider 限流/过载时，当该 provider 上自动化与 hook 会话**超过 8 个**，额外运行会被暂停，默认 8 槽保持可用；**每安静一分钟恢复一个额外槽**，且在下一次排空时生效；重启清空 backoff。→ 判据：**扩缩容的触发点是“队列排空 + 资源余量”**，不是定时轮询；先保底再扩容。
- **★延迟作业退避从 30 秒翻倍到 5 分钟，五次后页面告警；重试替换“未启动 receipt”而不是追加 skipped**：等待不占运行槽、不改上一次运行结论；作业状态记录原因、开始等待时间、尝试次数、下次重试时间；重启保留等待，完成（含条件不成立的检查）/取消/改日程会清除等待。→ 判据：**同一 episode 只留一条 receipt**；用“追加 skipped”表达重试，历史会被噪声淹没。
- **★运行中改配置只影响下一次；执行前的策略变更最多重准入同一 occurrence 两次**：已启动的调度运行按启动时配置跑完；执行前相关策略变更可在**短退避 + 新授权**下重准入同一 occurrence **最多两次**；取消与撤销授权仍结束运行且**不被该重试策略重放**；注册的 bootstrap hook 视为执行已开始，即使随后 bootstrap 被跳过。→ 判据：**“配置快照 + 有限重准入”是可控的折中**；无限重准入会让策略反复把同一作业拉起。
- **★被跳过的运行必须向属主会话写通知（原因 + 下一步）**：跳过与 agent 执行前失败都会往所属会话加一条通知；`session:<key>` 目标作业等会话空闲才启动，等待期间不占槽、不重复条件检查。→ 判据：**静默跳过是最大的隐性故障**；每条跳过都要有人能看见的落点。
- **与既有条分工**：已有条覆盖补跑/一次性任务/并发槽/watchdog 的一般原则与失败重投；本条补**启动期重排而非重放的判据**、**回补时间窗边界**、**自删以投递确认为前提**、**调度预算与模型预算独立且等待暂停计时**、**8→16 的排空式扩容与 provider 额外槽逐分钟恢复**、**重试替换 receipt**、**最多两次重准入**、**跳过必通知**。重叠约 45%，独有增量 >50%。- **★投递必须记成三态：已投递 / 未投递 / 未知**：webhook 只在收到 **HTTP 2xx** 后才记“已投递”，明确拒绝记“未投递”；**请求可能已到达但响应丢失或超时记“未知”，且传输层不重试这种歧义发送**（required 投递会把完成状态也留成未知，best-effort 可以在不声称已投递的情况下成功结束）。→ 判据：**“没回”不等于“没到”**；歧义发送盲目重试会造成重复投递。
- **★空结果要显式记“抑制原因”而不是假装投递成功**：一次成功的主 webhook 运行若摘要为空，则跳过 POST 并记 `deliverySuppressionReason: "empty"`，与 announce 的可选输出约定一致；**执行错误即使没有摘要也照样发 error 事件**。→ 判据：**“没内容可发”和“没发出去”必须分开记账**。
- **★重启打断脚本时发终态通知，不重跑脚本**：Gateway 重启打断运行中的脚本时，默认仍发 finished/error POST，错误文案说明“运行期间网关重启、脚本未重跑”，运行保持失败、**不重放**；关机阶段的这条终态通知只有 **5 秒**投递预算，沿用既有 webhook 目标与外发策略；运营方取消不发该通知，已在进行的 webhook 不重发。→ 判据：**终态通知要有独立且很小的预算**；拿运行预算去发关机通知，等于两个都做不完。
- **★结果只写一条 assistant 消息，重试不重复写入；目的地会话在确认投递后才创建/更新**：announce 模式由收到结果的会话“拥有”该结果，按渠道转换与 hook 之后**实际发送的内容**写入，并记 job 与 run；重试不重复；新建目的地继承源会话的必需沙箱策略；不同 agent 的会话只发送、不进任何会话记录。→ 判据：**“投递确认”是写会话记录的前置条件**；先写再送会留下“看起来发过”的假记录。
→ **提升层**：工作流（调度可靠性）/ 可复用 Skill（定时任务运行规则清单）。

## r1247B-2 · 长时任务持久化要一张“存/不存”清单：状态与调度要活下来，计时器与打开的 HTTP 调用不必（来源：n8n《Long-running agents beyond prompt engineering》Part 2，2026-12-11 r1247B 实拉；逐串命中 `Agent state, the persistent data the agent requires to continue a session` / `Scheduled tasks, which are stored in SQLite, trigger alarms to wake the agent` / `Connection states for each WebSocket client` / `In-memory variables` / `Running timers` / `Open HTTP calls` / `Callbacks and promise chains` / `registers its own callback URL, and hibernates` / `polling with backoff` / `caps the interval` / `hand it to a dedicated workflow engine` / `Each child has its own state`）

- **★持久化清单分两列，别把“活的进程”当状态**：必须活下来的是 agent state、SQLite 表（含建在其上的抽象）、定时任务（存 SQLite，靠 alarm 唤醒）、每个 WebSocket 客户端的连接状态；不需要活下来的是内存变量、运行中的计时器、打开的 HTTP 调用、回调与 promise 链。→ 判据：**崩溃恢复只承诺前一类**；把“进程还开着”当成状态延续，重启即丢。
- **★长时 agent 不常驻，靠唤醒源醒来**：注册自己的回调 URL 后休眠，回调到达才启动；不支持回调的服务用轮询，按退避递增并**设上限**。→ 判据：**“常驻循环”不是长时任务的必要条件**；每个任务都要能说出它靠什么被唤醒。
- **★多步长流水线交给独立工作流引擎，不塞进 agent 内部排序**：需要独立重试的步骤序列应由工作流引擎负责，agent 只负责判断与内容。→ 判据：**agent 里出现“第几步到第几步”的手工编排，就该外移**；否则重试粒度只能整段重跑。
- **★子代理要有自己的持久面**：每个子代理有自己的状态、调度、生命周期，并把数据存放在父级之下。→ 判据：**父代理重启不能带走子代理的进度**；否则并行分支等于一次性。
- **与既有「自动化欠账/调度预算」条目分工**：r1245C-2 管 cron 的排程、重排、预算与投递三态；本条管**单次长任务的存/不存边界、唤醒源设计、流水线外移与子代理持久面**，重叠约 40%，独有增量 >55%。→ **提升层**：工作流（持久化与唤醒设计）/ 工具（SQLite 状态、回调注册、退避上限）/ 可复用 Skill（长任务恢复检查单）。触发词：durable execution、agent state、scheduled tasks、WebSocket connection state、webhook callback、hibernate、backoff cap、dedicated workflow engine、sub-agent state。

## r1247C-2 · 定时任务改“计划类型”要按继承清理与互斥规则办，一次性触发器还多一道“清理不确定就拒复装”（来源：OpenClaw 官方《Automation schedules》`https://docs.openclaw.ai/automation/cron-jobs/schedules.md`，2026-12-11 r1247C 一手实拉 39,969 字符；逐串命中 `Timestamps without a timezone are treated as UTC` / `--tz is not valid with --every or --on-exit` / `Recurring top-of-hour expressions (minute 0 with a wildcard hour field) are automatically staggered by up to 5 minutes` / `Use --exact to force precise timing, or --stagger 30s for an explicit window` / `Changing an at or on-exit job to an every or cron schedule clears its inherited deleteAfterRun setting` / `An explicit deleteAfterRun value in the same update takes precedence` / `An on-exit job disables itself when its payload is queued to run` / `its exit waits for the previous run to settle before disabling the job and starting the next payload` / `Disabling or changing the watch cancels its pending exit` / `keeps a suspension blocker, and refuses to rearm that watch in the same process` / `disabling and re-enabling the job does not clear uncertain cleanup`）

- **★时区只对“绝对时刻/日历式”计划有效**：`--tz` 与 `--every`、`--on-exit` 互斥；不带时区的 `--at` 按 UTC 解释，cron 不带 `--tz` 用网关主机时区。跨时区排期先判类型，再决定要不要写 tz，别把 `--tz` 硬塞给间隔型任务。
- **★整点递归默认打散 0–5 分钟，精确要显式关**：`minute 0 + 通配小时` 的表达式会被自动错峰至多 5 分钟；要准点用 `--exact`，要自定义窗口用 `--stagger 30s`（仅 cron）。这解释了“为什么我设的整点没准点跑”，也是避免同刻拥挤的默认保护。
- **★改计划类型会清掉“继承来的”一次性语义，显式值优先**：`at`/`on-exit` 改成 `every`/`cron` 时，继承的 `deleteAfterRun` 被清除；同一次更新里显式写的 `deleteAfterRun` 覆盖该清除。迁移前先确认哪些字段是继承、哪些是本轮显式声明。
- **★`on-exit` 是“触发即自停”的一次性观察器，且退出要排队**：payload 入队后该 job 自动 disable，要再观察得重新 enable；新命令若在前一 payload 未结束时退出，会等前次跑完再禁用并启动下一次；禁用或改 watch 会取消 pending exit。
- **★清理无法确认时保留 suspension blocker，并在同进程拒绝复装**：网关报失败、保留阻塞标记、拒绝在同一进程重新 arm 该 watch；排查并停掉残留进程后**重启网关**才恢复——禁用再启用**不会**清掉“不确定的清理”。这条是“假恢复”最常见的坑。
- 分工：与已有 cron/DST/on-exit 条目互补，本点补的是**类型互斥、继承清理优先级、错峰默认值与清理阻塞后的复装条件**；提升层：工作流（排期迁移）/ 工具（cron 参数面）/ 可复用 Skill（排期迁移检查表）。触发词：--tz 互斥、整点错峰、--exact、--stagger、deleteAfterRun 继承、on-exit 自停、suspension blocker、拒复装。

## r1263C-2 · 短事务只圈"记账"，文件安装在锁外：安装后重试只结算一次（来源：OpenClaw 官方《Knowledge local history》`https://docs.openclaw.ai/plugins/knowledge/local-history`（35,378 字符清洗正文，2026-12-12 r1263C 实拉；逐串命中 `validates its files and journals its intent in a short SQLite transaction` / `then installs and syncs the record and retained evidence outside the SQLite write lock` / `The accepted intent remains recoverable throughout` / `Attachments likewise retain committed chunks until their files are durable` / `A retry after file installation settles that request once` / `The queue is an outbox, not a second knowledge store; Markdown stays authoritative`；全库 `锁外` 10、`写锁` 25，但"短事务只记账 + 锁外安装 + 安装后重试只结算一次"无成条））
- **★事务边界**：先在**短 SQLite 事务**里校验文件并**记录意图**，再在**写锁之外**安装与同步记录及证据；已接受的意图全程可恢复。
- **★判据**：持锁只做"记账"，把耗时的文件落盘移出锁外——否则一次大文件写入会把整个库的并发写按秒级排队。反过来，记账必须先于落盘，才能在崩溃后用意图重放而不是猜"到底做没做"。
- **★重试幂等**：安装完成后重试，**该请求只被结算一次**；附件保留已提交分块直到文件持久。判据：幂等点要放在"文件已落盘"之后，靠意图记录去重，而不是靠调用方不要重试。
- **★队列不是第二个库**：队列只是发件箱，**Markdown 仍是权威副本**。判据：别让队列变成可读的第二数据源，否则两份真相会分叉。
- **提升层**：工具（事务边界与幂等点）／工作流（崩溃后按意图重放）。触发词：short transaction journals intent、outside the SQLite write lock、settles that request once、outbox not a store、Markdown authoritative

## r1263C-3 · 批量落盘先验"原子移动"能力，再按容量预算拆组（来源：OpenClaw 官方《Knowledge local history》`https://docs.openclaw.ai/plugins/knowledge/local-history`（35,378 字符清洗正文，2026-12-12 r1263C 实拉；逐串命中 `Bulk creation needs a local vault filesystem that supports an atomic move without replacement` / `The writer checks this before accepting the group` / `A stopped move leaves its staged file available for retry` / `Moving the file consumes it, so a later deletion stays deleted` / `A group may retain up to 16 MiB of non-media original attachments` / `Files with the same SHA-256 digest count once in that group` / `Split a group that exceeds this limit and retry with the same request IDs` / `4,096 pending chunks of up to 64 KiB each (at most 256 MiB)`；全库 `原子移动` 0 命中、`atomic move` 0 命中））
- **★能力前置检查**：批量创建要求文件系统支持**不带替换的原子移动**，写入方在**接收整组之前**就检查；不支持则整组拒收，而不是跑到一半失败。
- **★中断语义**：移动被中断时，暂存文件仍留在原地可重试；**移动即消费**该文件，所以"先暂存后删除"的删除不会被重试复活。
- **★容量三档**：单组最多保留 **16 MiB 非媒体原件**（同 SHA-256 的文件即使多处引用也只计一次）；全库最多 **4,096 个待提交分块、每块 ≤64 KiB（合计 ≤256 MiB）**；超限就**拆组并用同一批 request ID 重试**，全库满则先恢复 Git 并结算 pending 再重试。
- **★判据**：凡是"先攒批再落盘"的机制，都要在入口处验三件事——文件系统原子性、单组字节上限、全局待处理配额；缺一件就会在高峰时以"半批失败 + 无法重试"的形式爆掉。
- **提升层**：工具（原子移动与配额校验）／工作流（拆组重提）。触发词：atomic move without replacement、staged file、16 MiB、SHA-256 counts once、4,096 pending chunks、256 MiB

## r1264A-1 · 批次写入是"整批一个事务"：任何一项越界，整批保存 0 项（来源：OpenClaw 官方《Knowledge ingestion》`https://docs.openclaw.ai/plugins/knowledge/ingestion`（9,928 字符清洗正文，2026-12-12 r1264A 实拉；逐串命中 `publishes 1–25 items (at most 1 MiB) as one journaled mutation` / `A batch with an over-budget page returns state: "rejected" and saves none of its items, claims included` / `Duplicate keys or targets and missing references reject before anything is saved` / `All items are validated together against one authorized snapshot and accepted into one journal entry` / `Files install sequentially, but no partial catalog is ever exposed` / `Item receipts share one state; no per-item success is implied`；全库 `整批 rejected` 0、`保存 0 项` 0、`1 MiB 批次` 0））
- **★整批拒绝**：批次上限 **1–25 项 / ≤1 MiB**；只要有一项页面超预算，返回 `state: "rejected"` 并且**一项都不保存（连 claims 也不存）**——正确做法是把 claims 单独重提或用单条记忆接口，而不是删掉那页再重发整批。
- **★先校验后落盘**：重复 key、重复目标、缺失引用都在"任何保存之前"被拒；全部项对**同一个授权快照**校验，装入**一个 journal entry**。
- **★不暴露半成品**：文件是顺序安装的，但**永不暴露部分目录**；回执共享同一个状态，**不隐含逐项成功**。判据：批接口的成功回执不能按"每项都成了"读，要按"整批一个状态"读。
- **★重试语义**：结果不确定时用**同一个 UUID + 同一 payload** 重试，覆盖全部项。
- **提升层**：工具（批事务边界）／工作流（超预算拆批的正确姿势）。触发词：journaled mutation、state rejected、saves none、no partial catalog、no per-item success

## r1265A-1 · 目录快照"整份发布、超限显式失败"：刷新窗口撤回旧行，变更只在下次刷新到达（来源：OpenClaw 官方《Session Share plugin》`https://docs.openclaw.ai/plugins/session-share`（25,082 字符清洗正文，2026-12-12 r1265A 实拉；逐串命中 `A snapshot is limited to 10,000 sessions and 16 MiB of serialized pages` / `Exceeding either limit fails the refresh explicitly without publishing a partial catalog` / `Previous rows are withdrawn while refreshing and after failure` / `There is no remote share-change subscription: source changes reach the receiver on its next refresh` / `The receiver retains at most 32 node snapshots and runs at most four refreshes concurrently` / `Each source page also bounds raw transcript reads to 8 MiB; a single larger entry returns an explicit error instead of being silently skipped` / `Listings leave cold transcript archives untouched`；全库 `32 node snapshots` 0 命中、`默许部分` 0 命中））
- **★整份或零份**：一次刷新只发布**一个完整快照**；超过 **10,000 会话**或 **16 MiB 序列化页**任一上限 → **显式失败、不发布部分目录**。正确动作是去源端缩小共享组，不是接受一份残缺目录。
- **★刷新即撤回**：刷新进行中与失败之后，**旧行先撤回**；继续展示旧目录会把过期成员当成现状。
- **★并发与退避写死**：接收端最多保留 **32 个节点快照**、同时跑 **4 个刷新**；后台刷新 **30 秒一次、每节点一次、总预算 5 分钟（每次调用 ≤30 秒）**；失败退避从 30 秒升到最多 5 分钟。
- **★没有变更订阅**：源端改动要到**下一次刷新**才抵达接收端；配置变更、观察到断连/重连、服务退役都会让快照与在飞发布**全部失效**。
- **★单条超限报错，不静默跳过**：单条原始报文 >**8 MiB** → **显式错误**；冷归档在列表阶段**不碰**，要读先在源端打开，让历史 owner 恢复归档。
- **提升层**：工作流（快照发布与失败语义）／可复用 Skill（目录刷新核对项）。触发词：10,000 sessions、16 MiB serialized、withdrawn while refreshing、no remote share-change subscription、32 snapshots、8 MiB entry error

## r1267C-2 · 写栅栏用"内容哈希前缀 + revision"双条件：防并发外部编辑，不防伪造（64 位够用）（来源：同页《Knowledge tools》write fence 小节，2026-12-12 r1267C 实拉；逐串命中 `Every write fence (expectedHash) accepts the full hash or a lowercase prefix of at least 16 characters` / `the revision must still match` / `Shorter prefixes are rejected` / `protects against concurrent and external edits to one record selected by ID, not against forged content` / `so 64 bits of the content hash are enough`；全库 `lowercase prefix` 0、`64 bits` 0）
- **★栅栏 = hash 前缀 + revision，两个都要对**：`expectedHash` 接受**完整 hash 或 ≥16 位的小写前缀**（列表行里的短 hash 可直接拿来当栅栏），但 **`revision` 仍必须匹配**；**更短的前缀直接拒绝**。
- **★栅栏防的是"我看到的这版被别人改过"，不是"内容被伪造"**：它只保护**按 ID 选定的那条记录**免受**并发与外部编辑**，**不防伪造内容**——所以**64 位（16 个十六进制字符）就够**，不必上全 hash。→ 判据：**乐观锁的强度按"要防什么"定**，把"防篡改"写进乐观锁是错配。
- **提升层**：工具（写栅栏参数）／工作流（并发写判定）。触发词：expectedHash、lowercase prefix、revision must still match、not against forged content、64 bits

## r1268B-1 · 启动先"修好存储"再开工，关闭先"停新活、等已受理"再收摊（来源：OpenClaw 官方《Logbook plugin》生命周期段 `https://docs.openclaw.ai/plugins/logbook`（12,911 字符 main 正文，2026-12-12 r1268B 实拉；逐串命中 `Startup completes storage recovery and pruning before capture begins` / `Shutdown stops new work and waits for admitted database and model operations before closing storage` / `SQLite opening, queries, transactions, maintenance, and closing run in host-owned workers`；全库 `Startup completes storage recovery` 0、`waits for admitted` 0））
- **★启动顺序：恢复与清理在前，业务在后**：启动时**先完成存储恢复与 pruning，再开始采集**。→ 判据：**先让存储处于已知一致状态**，再往里写新数据；反过来会拿脏库当基线。
- **★关闭顺序：先拒绝新活，再等"已受理"的库与模型操作**：关闭**停止新工作**，然后**等待已受理（admitted）的数据库与模型操作完成**，最后才关闭存储。→ 判据：**"已受理"清单是关闭的边界**，没被受理的可以丢，已受理的必须等。
- **★共享资源由宿主统一调度**：开库、查询、事务、维护、关闭**都跑在宿主自有 worker** 里，组件自己不起线程。→ 判据：**谁能关，谁负责开**；多组件各自管资源，关闭时就没人能保证顺序。
- **提升层**：工作流（生命周期契约）／工具（worker 归属）。触发词：storage recovery before capture、waits for admitted operations、host-owned workers

## r1268B-2 · 删除权受读者约束：读与保留共享"准入"，先读完再删（来源：同页《Logbook plugin》生命周期段，2026-12-12 r1268B 实拉；逐串命中 `Frame reads and pruning share admission, so previews and analysis finish reading their files before retention can remove them`；全库 `finish reading their files before` 0、`share admission` 0）
- **★同一份"准入"管住读与删**：帧读取与 pruning **共享同一个 admission 闸**，因此**预览与分析会先把自己要读的文件读完，retention 才允许删除**。→ 判据：**删除不能只看"过期了"，还要看"有没有人在读"**；把过期判定与删除动作之间插一个读者计数，比事后修断链便宜。
- **★反面**：只按时间轮转清理（cron 到点删），会删掉正在被读的文件——表现为"偶尔读失败"，很难复现。→ 修法：**过期 → 待删队列 → 读者释放后再删**。
- **提升层**：工具（准入闸）／工作流（清理顺序）／可复用 Skill（"清缓存先查读者"检查项）。触发词：share admission、retention can remove them、finish reading

## r1269A-3 · 后台子进程“启动成功”不是存活证明：Windows 作业对象会随父钩子退出带走观察者（来源：GitHub `affaan-m/ECC` · `skills/continuous-learning-v2/SKILL.md`《Observer platform support》段（SHA `e9968d2f9f748b8b15d1908a4017851cb17f1214`，2026-12-12 r1269A 实拉；逐串命中 `requires WSL2, Linux, or macOS` / `On native Windows (Git Bash / MSYS2) it starts and reports success, but the process is killed when the spawning hook exits and its Job Object closes` / `so no analysis ever runs` / `is effectively a no-op` / `writes an explanatory warning to observer-start.log once the observer has failed to survive several times in a row` / `ECC_OBSERVER_NOSURVIVE_WARN_AFTER` 默认 3；全库 `observer-start` 0、`Job Object` 仅命中"杀进程树"场景，非"父进程退出带走子进程"））
- **★Windows 的派生进程归属父作业对象**：钩子/父进程派生的后台观察者继承其 Job Object；**父进程一退出，作业对象关闭，子进程被一起杀掉**——接口返回 success、日志写着已启动，实际一条分析都没跑。POSIX 上 `detached` 才能逃逸，Windows 没有等价语义。
- **★配置项存在 ≠ 功能生效**：`observer.enabled: true` 在原生 Windows 上是**空操作**；判据不能看配置回显，要看"有没有产出"（观察文件是否增长、分析结果是否落盘）。
- **★用连续未存活计数做自证**：每条钩子触发时探测上次观察者是否还活着；**连续 N 次（默认 3）未存活就写一条解释性警告**，而不是继续假装正常。→ 推广：任何"后台常驻"能力都要有存活探测 + 降级说明，缺这两样就别把"已开启"当"在工作"。
- **提升层**：工具（Windows 进程/作业对象模型）／工作流（后台能力上线自检）／可复用 Skill（"后台常驻能力交付前查存活"检查项）。触发词：Job Object closes、no analysis ever runs、observer-start.log、NOSURVIVE_WARN_AFTER、detached 不生效

## r1269B-3 · 需要人动手时用专用退出码 + 原样可粘贴命令；“等人”是一种显式状态，不是静默（来源：GitHub `avivsinai/agent-message-queue`·`README.md`，SHA `37603e61c42636c8263f135ec9e7a3b2e3d39a26`，2026-12-12 r1269B 实拉；逐串命中 `non-interactive or --json ... runs exit 6 until trusted` / `prints one command per agent and exits with code 6 (action required)` / `Paste each complete command into a separate terminal; do not shorten or rebuild it` / `The first launch asks you to trust the launch plan`）

- **★“等人信任/等人粘贴”要编码成状态，不能编码成成功**：首次启动必须先确认 launch plan；在未信任状态下，非交互或 `--json` 的重试运行一律以 **exit 6（action required）** 结束。→ 判据：**退出码 0 只应表示“不用人也能继续”**；把“卡在等人”当 0，自动化就会在一堆空跑后报“已完成”。
- **★给人看的命令必须原样整条给出，并明令禁止缩短或重建**：命令后端打印“一人一条”的完整命令后退出 6，文档要求把整条粘到独立终端，不得简写或重组。→ 判据：**重建命令等于换一套环境变量与路径**；省几个字符，换来一次“为什么跑不起来”的排查。
- **★可重入要带“已信任”判据**：同一个启动动作在信任前反复调用只能继续返回 6（幂等阻塞），信任后才推进。→ 判据：**幂等的“未就绪”** 比“有时成功有时失败”更可诊断；日志里能一眼看出卡在哪一步。
- **★信任前不许偷偷降级**：不能因为无人值守就把交互确认改成默认同意，也不能跳过计划预览直接落地。→ 判据：**自动化的边界是人授权的范围**；“反正没人看着”不是扩大授权的理由。
- 与既有条分工：`r1263C-2` 管准入按客户端可信度分流、`r1268B-1` 管启停次序；本条补**“等人动作”的退出码语义、命令原样交付、信任前幂等阻塞**，重叠 <30%，独有增量 >65%。
- **提升层**：工具（退出码约定与命令交付）/ 工作流（无人值守与人工介入的切换）/ 可复用 Skill（action-required 检查单）。
- **触发词**：exit 6、action required、trust the launch plan、non-interactive、do not rebuild、幂等阻塞。

## r1269C-3 · 并行启动可以"先跑后到"，但路径必须先定死；"还没准备好"要有等待上限和具名可重试错误（来源：docs.openclaw.ai `concepts/managed-worktrees`，621,398 字节，2026-12-12 r1269C 本轮实拉；逐串命中 `OpenClaw can begin the first model turn while the checkout finishes` / `It first prepares the project instructions, workspace skills, and other prompt files from the selected Git commit` / `The initial prompt therefore uses the same paths` / `Sandboxed projections require a fully published worktree before startup` / `Worktree registration waits at most 30 seconds for a shared repository Git operation` / `After one second it logs the wait; if the operation remains busy, creation reports a retryable error naming the repository` / `retain the failing phase when a lease error wraps the original failure`）

- **★首轮可以先跑，前提是路径已冻结**：在 checkout 完成前就从"选定的 Git 提交"备好 project instructions、workspace skills 等 prompt 文件，让首轮模型与 checkout 并行；因为最终工作树目录名已定，**初始 prompt 里的路径和落地路径是同一套**。→ 判据：**只有"最终路径确定 + 内容来源确定"才允许先跑**；否则先跑会把路径写错，后面每一步都在错的根上。
- **★要不要等，按"能力"分，不按"流程"统一**：沙箱投影、远端 worker 放置、没有原生 tool-hook 准入的 harness 上构造工具的插件、构造工具时读工作区文件的插件，都必须等工作树**完全发布**再启动；纯文本生成类的首轮不必等。→ 判据：先问"这一步要不要碰文件系统真身"，碰就得等发布。
- **★等待必须有限额，且报"具名 + 可重试"的错误**：注册最多等共享仓库 Git 操作 **30 秒**（含对象修复），**1 秒**后开始记等待日志；仍然忙就返回 retryable 错误并**点名是哪个仓库**。→ 判据：把不确定性压成三件事——**等多久、等谁、能不能重试**；只报"超时"等于把排查丢回给人。
- **★包装错误不许吞掉失败阶段**：lease 错误包住原始失败时要**保留原始失败所处的阶段**（`retain the failing phase`）。→ 判据：错误链必须能回答"卡在准备、发布、还是首轮启动"；只剩一句 lease failed，等于没报错。
- 与既有条分工：`r1268B-1` 管后台能力启停次序、`r1269B-3` 管"等人动手"的退出码；本条管**并行启动的时序、等待上限与错误归因**，重叠 <30%，独有增量 >65%。
- **提升层**：工作流（并行启动时序与等待预算）／可复用 Skill（"先跑后到"三前提检查）／工具（retryable 错误与阶段保留）。
- **触发词**：begin the first model turn、fully published worktree、30 seconds、retryable error naming the repository、retain the failing phase、先跑后到。

## r1270C-2 · 平台适配分维护层级，能力按矩阵查而不是假设一致（来源：同上 `langbot-app/LangBot`·`README.md` 同轮实拉；逐串命中 `These adapters are maintained by the community and sit outside official testing coverage` / `For per-platform details such as streaming and media support, see Platform Features`；全库 `sits outside official testing coverage` 0）

- **★平台适配分两级维护面**：官方维护的平台适配器受官方回归覆盖；**社区维护的适配器明确"不在官方测试覆盖之内"**（`These adapters are maintained by the community and sit outside official testing coverage`）。→ 判据：**选平台前先分维护层级**；社区适配器出问题等于自己承担回归，排障预算要单独留。
- **★能力按矩阵查，不按"应该都支持"假设**：流式、媒体、群聊等能力**逐平台不同**，要看平台能力表（`For per-platform details such as streaming and media support, see Platform Features`）。→ 判据：**跨平台复用一处实现前，先查该平台在矩阵里是否具备该能力**；"另一个平台能跑"不构成证据。
- **★故障定位先问"谁维护、进没进回归"**：同一功能在官方平台正常、社区平台异常，优先按"无回归覆盖 + 能力缺失"两个方向查，而不是先怀疑代码逻辑。
- 与 §r1251A-3（运行位置拆分）重叠约 30%（都涉及"能力在哪一层"）；独有增量是**维护层级二分、能力矩阵前置核对、排障分流**，>60%。
- **提升层**：工作流（选型与排障的前置核对）/ 可复用 Skill（平台能力矩阵核对表）。触发词：sits outside official testing coverage、community maintained、streaming and media support、platform features matrix。

## r1272C-2 · 启动自检三件：依赖能力集核对并报“最老可用版本” · 半配置启动即拒 · 凭据无效点名且不回落（来源：GitHub `CopilotKit/OpenBot`·`README.md`，SHA `74f08c649b4b2023f010d906c2b8d910c7310316`，2026-12-12 r1272C 实拉；逐串命中 `checks at start that Intelligence has every operation it calls, and names the oldest Intelligence version that does` / `A half-configured provider is refused at start-up rather than at somebody's first attempt to sign in` / `stops startup with a sentence naming the variable, and the key is not tried instead` / `it refuses to start rather than admitting everybody as an administrator`；全库 `lowest version` 0、`half-configured` 0、`半配置` 2）

- **★核对“它需要我会的能力”，而不是只核对“版本号”**：原文启动时 `checks that Intelligence has every operation it calls`，缺哪个就 `names the oldest version that does`。→ 判据：**报错要给可执行的修复信息**（“升到 ≥X 才有这个 operation”），而不是“依赖版本不匹配”；能力集核对比版本号比较更准，也更能跨过“同版本不同部署”。
- **★半配置在启动期就拒，不留到首次使用**：缺 secret、密钥长度不足、issuer 没凭据——`refused at start-up rather than at somebody's first attempt to sign in`。→ 判据：**把故障前移到部署期**；等到用户第一次登录才炸，等于让配置错误伪装成业务故障。
- **★凭据无效就停，不“换一条试试”**：许可证无效/过期时 `stops startup ... and the key is not tried instead`。→ 判据：**回落会让故障隐身**——用备用凭据跑起来，运维永远不知道主凭据已失效；宁可启动失败并点名变量。
- **★安全默认要“拒绝启动”，不是“放开所有人”**：没配身份提供商又没开单用户模式时 `it refuses to start rather than admitting everybody as an administrator`。→ 判据：**默认值的取向就是安全姿态**；“先让大家用起来”的默认会把部署变成人人管理员。
- **与既有条分工**：`ei-reliability` 已有健康检查/就绪探针/降级；本条管**启动期的能力集与配置完整性闸**，重叠约 30%，独有增量 >65%。
- **提升层**：工作流（部署期闸门）／工具（启动自检）／可复用 Skill（报错三要素：缺什么、需要哪个版本、哪个变量）。
- **触发词**：startup self-check、every operation it calls、oldest version、half-configured refused、naming the variable、不回落、refuse to start。

## r1280B-2 · 状态库升级走"临时库 + 一次原子替换"：WAL、忙等上限、关闭时 PASSIVE checkpoint 写进契约（来源：GitHub `mksglu/context-mode`·`README.md`，SHA `85b89dba5c380b5f42eefd56076f24d8028e181a`，2026-12-13 r1280B 经 GitHub contents API 实拉；逐串命中 `A new database gets built under a temp name and moves into place in one atomic step` / `The database runs in WAL mode and runs a PASSIVE checkpoint on close` / `the busy timeout is DB_TIMEOUT_MS (5,000 ms)` / `one context.db per project`）

- **★改 schema / 重建索引不许原地改**：`A new database gets built under a temp name and moves into place in one atomic step`。→ 判据：先在旁边建新库（临时名），灌完数据、校验条数与关键查询都通，再**一次替换**；中途崩了旧库还在，回滚就是把临时库删掉。
- **★WAL 负责并发，checkpoint 挑关闭时做**：`runs in WAL mode and runs a PASSIVE checkpoint on close`。→ 判据：WAL 让读写不互相阻塞，但日志会涨；**PASSIVE checkpoint 不阻塞读者**，放关闭时做最安全；别在高峰强制 truncate，那会把写入方卡住。
- **★忙等必须设上限**：`busy timeout is 5,000 ms`。→ 判据：并发写数据库时给"等锁上限"，超时后返回**可重试错误**（让上层退避重试），而不是无限挂住把整个任务拖死。
- **★一项目一库，不共享一张大表**：`one context.db per project`。→ 判据：按项目分库，删除/迁移/权限边界都跟着项目走；共享库会让"删一个项目"变成"删一片数据"的精细手术。
- **与既有条分工**：`ei-reliability` 已有 Saga/幂等键/断点续跑；本条管**存储层升级的原子性与并发参数**，重叠约 20%。
- **提升层**：工具（原子迁移与库参数）／工作流（升级窗口）。触发词：temp name then atomic move、WAL、PASSIVE checkpoint on close、busy timeout、one db per project。

## r1282C-2 · 重试与降级共用一个 deadline：用掉一半就停准入，窗口与次数按失败类型分三档（来源：docs.openclaw.ai `concepts/retry`，2026-12-13 r1282C 实拉（页面 278,176 字符，正文段取自页内 retry 章节）；逐串命中 `Retry per HTTP request, not per multi-step flow` / `Preserve ordering by retrying only the current step` / `Avoid repeating operations that could create duplicate effects` / `default embedded provider retries stop admitting retries once half the bounded run timeout is spent, including the initial request` / `Each consecutive outage normally allows up to 16 total attempts (15 retries) for rate limits` / `at most two same-model retries within a 15-second recovery window, then advances to fallback` / `Other transient failures allow eight retries within a 90-second retry window` / `Jitter 0.1 (10%)`）

- **★重试粒度是"每个请求"，不是"整个多步流程"**：只重跑当前这一步，才能保住顺序（`Preserve ordering by retrying only the current step`），也才不会把有副作用的操作重复执行。
- **★重试预算与降级共享同一个 deadline，按时间对半切**：有 replay-safe fallback 时，一旦 bounded run timeout 用掉**一半**（含首次请求）就**停止准入重试**，把余量留给降级；否则会一路重试到 deadline，fallback 根本没时间跑。→ 判据：**"一直重试"和"及时降级"是同一笔预算的两个用途**，必须显式切分。
- **★三档窗口按失败类型给**：① 连续 outage（限流）最多 16 次尝试（15 次重试）；② 同模型重试在 15 秒恢复窗内最多 2 次，然后转 fallback；③ 其它瞬时失败 8 次重试 / 90 秒窗口。窗口计的是**失败请求时间 + backoff 之和**，所以持续故障会快速到达降级。
- **★抖动 10%，延迟上限按通道分**（通道 400ms 起 / 30s 封顶；某些 REST 500ms 起 / 300s 封顶）；WebSocket 重连是另一套（最多 50 次、2s→30s 指数、**不加抖动**）。→ 判据：**不同通道的重连策略不能套同一个模板**。
- **与既有条分工**：库里"重试预算"267 处（含 r524A 的"公式可算 + 档位可枚举 + 终态可断言"）、"replay-safe"21 处（r1211 系已落"502 禁重放创建类"）；本条补**重试与降级按 1/2 deadline 切分 + 三档窗口数值 + 按请求而非按流程**，重叠约 45%。
- **提升层**：工作流（重试/降级预算分配）/ 工具（窗口与 jitter 参数）。触发词：half the bounded run timeout、16 attempts、15 秒窗内 2 次、90 秒 8 次、per-request retry、jitter 10%。

## r1286B-1 · 备份一致性（每库各自快照/锚点非数据/空清单非恢复点）（2026-12-13 实拉；全文见 `references/r1286B_备份一致性.md`，内容零丢失；本行仅留路由）
## r1287B-3 · 用 MCP 事件触发自动化：只开一条回调路由，鉴权用订阅级 HMAC，密钥不进指令（来源：OpenClaw《MCP events》`docs.openclaw.ai/automation/mcp-events` 262,961 字符，2026-12-13 r1287B 实拉；逐串命中 `Events do not introduce another scheduler` / `must have no credentials, path, query, or fragment` / `Route only /plugins/mcp-events/callback/` / `Public DNS validation is a prerequisite, not proof of reachability` / `MCP Events supplies its own per-subscription HMAC authentication` / `Do not place MCP bearer tokens or webhook signing secrets in the automation's instructions`；全库 `per-subscription HMAC` 0）

- **★事件触发不新增调度器**：远端 MCP 服务按 OpenAI webhook profile 过滤变更并推**签名 webhook**，OpenClaw 持久接收后跑该自动化既有的指令、工具策略、投递与历史——`Events do not introduce another scheduler`，也**不需要 MCP App 界面开着**。→ 判据：**事件源只换"何时醒"，不另建一套定时体系**。

- **★回调地址的形态是硬约束**：`callbackOrigin` 必须**无凭据、无 path、无 query、无 fragment**；只把 `/plugins/mcp-events/callback/` 这一条路由经反代放进网关，**Control UI、网关 WebSocket 与其它管理路径都不能暴露**。→ 判据：**回调面越小越好**，"顺手多开几个路径"等于把管理面挂公网。

- **★DNS 能解析不等于能收到**：`Public DNS validation is a prerequisite, not proof of reachability`——**订阅时的回调验证**才给出可达性证据。→ 判据：**以"验证通过"为放行依据**，不要拿 ping 或解析结果当证明。

- **★鉴权归插件，密钥不许进指令**：`MCP Events supplies its own per-subscription HMAC authentication`，凭证走既有 MCP 凭证配置/登录流程；原文明确 `Do not place MCP bearer tokens or webhook signing secrets in the automation's instructions`。→ 判据：**密钥只在凭证层**，写进提示词等于把密钥抄进历史与日志。

- **★协议面只承诺已验证的子集**：profile 固定为 MCP 协议 `2026-07-28` + `server/discover`、`events/list`、`events/subscribe`、`events/unsubscribe`（Streamable HTTP）；**轮询、推流、草案里的 gap/terminated 通知都不在范围内**。→ 判据：**按"明列能力"接线**，别按草案里的未来特性设计。

- **与 `wb-max-token-saver` 的 MCP 工具裁剪、`r1211` 系自动化投递分工**：那些条管**工具暴露面与投递语义**；本条管**事件回调的入口形态、鉴权位置与可达性证明**，重叠约 20%，独有增量 >75%。→ **提升层**：工具（回调路由与 profile）/ 安全边界（HMAC 与密钥位置）/ 工作流（事件源接入四步）。触发词：mcp-events、callbackOrigin、/plugins/mcp-events/callback/、HMAC、DNS prerequisite、no scheduler。

## r1287C-3 · 排队不是失败：四条"想当然"全错——不能跳过、测试不计额且插队、五分钟延迟多半是轮询、排队时间不计预算（来源：Activepieces《Managing Queues》`activepieces.com/docs/flows/managing-queues` 213,042 字符，2026-12-13 r1287C 实拉；逐串命中 `It stays in line until it runs or you cancel it` / `Test runs from the builder don't count, and they go first` / `checks for new data on a timer, every 5 minutes by default` / `The clock starts when the run starts` / `Only queued and paused runs can be cancelled`；全库 `stays in line until it runs` 0）

- **★排队中的运行不能"跳过"，只能等或取消**：`It stays in line until it runs or you cancel it`；可取消的状态只有 `Queued` 与 `Paused`。→ 判据：**"直接重跑一遍"不会更快**，只会多排一个；要减队列就取消旧的。

- **★测试运行不占配额，而且优先**：`Test runs from the builder don't count, and they go first`。→ 判据：**调试用测试跑不会挤掉生产排队**，但也别拿测试跑当压力测试。

- **★"晚了几分钟才启动"多半不是队列问题**：`The trigger probably checks for new data on a timer, every 5 minutes by default. That's not the queue.`→ 判据：**先分清"轮询周期"与"排队等待"**，否则会去优化错的地方。

- **★排队时间不计入运行预算**：`The clock starts when the run starts`——排队等多久都不吃运行时限。→ 判据：**超时判据要从"开始运行"起算**，别把队列时间算进 SLA。

- **★等待的两个来源要分开查**：① 项目并发上限（在跑的太多）；② worker 全忙（自建时由运维定 worker 数）。→ 判据：**先看是"配额"还是"机器"**，前者调计划，后者加 worker。

- **与 `r1286B-2`（安全重启排空）、`r1287B-3`（事件回调）分工**：那两条管**重启时的排空与事件入口**；本条管**排队状态语义与预算起算点**，重叠约 20%，独有增量 >75%。→ **提升层**：工作流（排队排障四问）/ 工具（状态与并发上限）/ 可复用 Skill（延迟归因顺序：轮询→配额→worker）。触发词：Queued、cannot skip、test runs first、5-minute timer、clock starts when run starts、concurrency limit、workers busy。

## r1288A-2 · 幂等键的三个隐性作用域：归属用户不归属凭据、重试要逐字节一致、只覆盖创建类 POST（来源：n8n《Idempotency》`docs.n8n.io/connect/n8n-api/idempotency.md` 4,603 字符，2026-12-13 r1288A 实拉；逐串命中 `n8n keeps the first successful response for 12 hours` / `Keys belong to the user, not to one API key` / `including the order of the JSON fields and any spaces` / `returns 422 and doesn't run the POST` / `A POST that returns a file isn't covered` / `n8n ignores the header for GET, PUT, PATCH, and DELETE`；全库 `Keys belong to the user` 0）

- **★窗口是 12 小时，过期同键会真跑**：`n8n keeps the first successful response for 12 hours from when you send the key`；超窗后同键 `runs the POST again and can create a duplicate`。→ 判据：**重试预算必须写进 TTL**——"稍后重试"跨过窗口就不再幂等，只能改为查对象状态。
- **★键的归属是用户，不是 API key**：`Keys belong to the user, not to one API key`——同用户的多个 API key 共享已存响应；换用户用同一个键是另一请求。→ 判据：**轮换凭据不破幂等，换账号重放会真执行**；把"幂等"当成"全局唯一"是误读。
- **★重试必须逐字节一致，连字段顺序和空格都算**：`including the order of the JSON fields and any spaces`。→ 判据：**重放要用原始请求体**，不能"重新序列化一遍再发"——键相同但字节不同就是新请求。
- **★同键不同请求返回 422 且不执行**：`returns 422 and doesn't run the POST`。→ 判据：**422 是"键冲突"信号**，按参数错误去修只会越改越乱；换个新键才能发。
- **★覆盖面只有创建/启动类 POST**：`GET/PUT/PATCH/DELETE` 一律忽略该头；**返回文件的 POST 不覆盖**（重试会再跑一次）。→ 判据：**下载/导出类接口不能靠幂等键防重复**，要自己在服务端做去重或计数。
- **与 Stripe 24h／`r1002A` 系分工**：那些条管"要不要幂等、键怎么生成、并发同键 409"；本条管**键的作用域边界与重试的一致性条件**，重叠约 50%，独有增量 >45%。→ **提升层**：工具（幂等契约细节）／工作流（重试预算与请求体保真）。触发词：Idempotency-Key、12 hours、keys belong to the user、field order and spaces、422 不执行、file POST not covered、GET 忽略。

## r1288A-3 · 并发配额只算"生产执行"：手动、子流、错误处理都不占额，重启还会把队列拣回来（来源：n8n《Understand concurrency》`docs.n8n.io/deploy/use-n8n-cloud/understand-concurrency.md` 3,960 字符，2026-12-13 r1288A 实拉；逐串命中 `Concurrency control applies only to production executions` / `It doesn't apply to ... manual executions, sub-workflow executions, or error executions` / `On instance startup, n8n resumes queued executions up to the concurrency limit and re-enqueues the rest` / `You can't retry queued executions` / `Test evaluations don't count towards production concurrency limits`；全库 `re-enqueues the rest` 0）

- **★占额范围只有生产执行**：`Concurrency control applies only to production executions: those started from a webhook or trigger node`——**手动执行、子工作流执行、错误执行都不占配额**。→ 判据：**并发打满时先找"谁在触发"**；手动补跑不会加剧排队，但**子工作流会把总量放大却不吃自己的额**，看总量要看父流程。
- **★排队不可重试，取消即出队**：`You can't retry queued executions`，取消或删除同时把它移出队列。→ 判据：与 `r1287C-3` 同向——重跑只会多排一个。
- **★重启会把队列拣回来**：`On instance startup, n8n resumes queued executions up to the concurrency limit and re-enqueues the rest`。→ 判据：**重启后"凭空多出来的运行"是恢复不是重复**，排障时别把它记成重放；也意味着停机不丢队列。
- **★评测用例并行度是另一套配额**：`Test evaluations don't count towards production concurrency limits`，单次测试内并行用例数按计划为 1 / 3 / 5（Community 与 Cloud Pro 串行），可在 Run Test 弹窗按次调整。→ 判据：**别把评测并行度当生产并发去调**，两者互不占额。
- **★超限按 FIFO 排**：`processed in FIFO order`。→ 判据：**等多久取决于前面排了多少**，不是优先级；要快就减前面的量，不是加急。
- **与 `r1287C-3` 分工**：那条（Activepieces）管**排队状态语义与预算起算点**；本条管**谁占配额、重启怎么恢复、评测并行度归哪套**，重叠约 45%，独有增量 >50%。→ **提升层**：工作流（并发排障归属表）／工具（配额口径）。触发词：production executions only、manual sub-workflow error executions、re-enqueues the rest、cannot retry queued、test evaluations separate limit、1 3 5、FIFO。

## r1289A-1 · 脱敏的第二道闸是"取回"：不取回 + 取回即审计（来源：docs.n8n.io `changelog/readme.md` §Execution data redaction（2.16，2026-04-07），85,388 字符，2026-12-13 r1289A 实拉；逐串命中 `isn't fetched from the database until a user with the reveal permission explicitly requests it` / `Every reveal is logged as an audit event` / `Manual executions can be left fully visible` / `reveal access is granted via project or instance settings`；全库 `reveal permission` 0）

- **★脱敏的强度不在"显示层"，在"是否取回"**：原文在脱敏开启后写的是敏感数据**不会从数据库里取出来**，除非有 reveal 权限的人显式请求。→ 判据：**只在界面打码的"脱敏"挡不住导出、日志、下游子流程**；要判断一个方案真不真，问一句"没有 reveal 权限的人能不能从库里读到明文"，读得到就只是化妆。
- **★reveal 是独立权限位，挂在项目或实例层，不在工作流层**：脱敏开关在 workflow settings 里，**谁能解封由 project / instance settings 授予特定用户**。→ 判据：**"开关"和"钥匙"分开登记**——工作流只能决定遮不遮，决定谁能看的是人员配置，审计时两处都要查。
- **★每次取回都落一条审计事件**：`Every reveal is logged as an audit event`。→ 判据：静态脱敏解决"存着的东西会不会被看见"，**取回日志才回答"谁在什么时候看了什么"**；合规要求后者的场景，不能拿前者顶。
- **★生产遮、手动开是官方支持的混合姿态**：`Manual executions can be left fully visible`。→ 判据：**排障效率与合规不是二选一**，按执行来源分流（生产遮死、手动留可见），比全局一刀切更可持续——一刀切的结果通常是有人为了调试把整个开关关掉。
- **与 `r1026C` 分工**：那条管**两开关（生产/手动）、只遮 I/O 不改元数据、实例可强制**；本条管**取回闸、reveal 权限位、取回审计**，重叠约 45%、独有增量 >50%。→ **提升层**：工作流（合规可见性分级）/ 工具（权限位与审计事件）。触发词：reveal permission、isn't fetched from the database、Every reveal is logged、手动执行保持可见、脱敏不等于不取回、谁能解封。

## r1290C-1 · 入口签名验证要"新建默认加严、存量不破坏"，密钥跟工件一起存（来源：docs.n8n.io `changelog/readme.md` §Verified webhooks across fourteen trigger nodes（n8n 2.21，2026-05-12 发布），88,820 字符，2026-12-13 r1290C 重拉；逐串命中 `forged or tampered` / `replay protection` / `signing secrets are generated` / `constant-time comparison`；全库 `forged or tampered` 0 / `replay protection` 0 / `signing secrets are generated` 0）

- **★验签的位置在"执行开始之前"**：十四个触发器对收到的 webhook 验签，`forged or tampered requests are rejected with a 401 before they ever start an execution`。→ 判据：**验签属于入口防护而不是流程节点**——放进流程里意味着伪造请求照样占用一次执行和一份日志。
- **★算法细节决定它是不是真防护**：用各家自己的签名机制（多为 HMAC 头），配合 `constant-time comparison` 与（服务支持时）`replay protection`。→ 判据：**普通字符串比较会被时序侧信道打穿**；没有重放保护的验签挡得住伪造、挡不住录播。
- **★密钥在"建 webhook 时自动生成并注册"，且随工件存储**：`Signing secrets are generated and registered automatically when n8n creates the webhook and stored with the workflow`。→ 判据：**"让人去后台抄一个 secret 再填回来"这一步就是失效率最高的地方**；能自动注册的就别留手工位。
- **★加严只对新建生效，存量照跑**：`Existing webhooks without a stored secret keep working, so nothing breaks on upgrade; new webhooks simply come out more secure by default`。→ 判据：**安全默认值上线要按"新建加严 + 存量兼容 + 单列迁移"三步走**，一次性强制会把所有在线流程同时打断。
- **★十个节点不是一次做完，是分批发版**：Linear（2.18 可选签名）、Netlify（2.20）、这批十四节点（2.21）、AWS SNS / Box / Teams（2.22）。→ 判据：**硬化是批次推进的**，把"已支持验签"当成全平台属性，是最常见的过度承诺。
- **与既有条分工**：`ei-reliability` 既有条管**webhook 注册生命周期与重试/幂等**；本条管**入口验签的时机、算法细节、密钥来源与灰度策略**，重叠约 30%、独有增量 >65%。→ **提升层**：工作流（入口防护顺序）／工具（验签实现要点）／可复用 Skill（新增回调入口检查单：验签前置、常数时间比较、重放窗口、密钥自动注册）。触发词：verified webhooks、401 before execution、constant-time comparison、replay protection、signing secret 自动注册、新建加严存量兼容。

## r1291A-2 · 审计台账只记"谁在何时做了什么、结果码"，不记内容；证据按 executionId 取（来源：OpenClaw `cli/audit` 正文 50,116 字符，2026-12-13 r1291A 实拉；逐串命中 `never stores content` / `installation-local keyed pseudonyms` / `do not backfill earlier activity` / `never silently selects the first or latest execution`；全库 `never stores content` 0 / `do not backfill` 0 / `never silently selects` 0）

- **★台账与聊天记录是两套东西**：ledger 记 identity、ordering、provenance、action、status 与归一化的 outcome code，`but never stores content`；消息标识只以 `installation-local keyed pseudonyms` 出现。→ 判据：既要"可审计"又要"不泄露"，就把台账做成**元数据面**——正文留在会话里，台账只留可关联的键。谁把正文抄进审计库，谁就多造了一份撤不回的隐私副本。
- **★默认开"行为"、默认关"身份与内容"**：run/tool activity 默认记录；`executionIdentity` 与 message 记录默认关，要显式打开，且打开前 `logging.audit.enabled` 必须仍为开。→ 判据：**默认值就是隐私姿态**——强身份追踪应当是一次主动选择，而不是装上就自带的副作用。
- **★改审计设置即时生效、但不回填**：`Changes affect subsequent events and do not backfill earlier activity`；历史按 30 天保留。→ 判据：追查旧事件前先确认"那段时间到底开没开"，别把"没记录"读成"没发生"。
- **★runId 是关联键，executionId 才是证据键**：每个被准入的外层回合拿到不透明的 `executionId`，`contextId` 指向其不可变证据记录；`runId` 只是"可能被共享"的会话/路由/恢复关联。→ 判据：要证明"这一次究竟发生了什么"就用 executionId；拿 runId 去查，同一会话里的多次尝试会混成一团。
- **★多匹配必须返回 ambiguous，不许替你挑"第一个/最近一个"**：`OpenClaw never silently selects the first or latest execution`，最多列 50 个候选要求显式选择。→ 判据：审计查询里"自动取最新"是最危险的便利——它把"我确认过"偷换成"系统猜的"；宁可多一次点击。
- **★隔离运行的证据默认被删掉**：`openclaw agent exec` 默认删除临时状态目录，审计材料随之有意丢弃；要留证据就带 `--state-dir`。→ 判据：一次性任务的"事后能追责"必须在启动参数里决定，跑完再想留已经没了。
- **与 `si-safety` `r1289A-1`（脱敏与 reveal 审计）分工**：那条管"看内容"的闸与取回留痕；本条管**"不记内容也能追责"的台账设计**，重叠约 30%、独有增量 >60%。
- **提升层**：工作流（审计台账设计）／工具（executionId/contextId 取证据、state-dir 保留）／可复用 Skill（台账字段清单：身份·顺序·来源·动作·状态·结果码，无正文）。触发词：metadata-only ledger、keyed pseudonyms、executionIdentity、no backfill、ambiguous candidates、state-dir、executionId vs runId。

## r1291B-3 · 大响应改走"引用"：队列只传指针、正文落存储、投递完即删（来源：n8n `changelog/readme.md` §Return webhook responses of any size from your workers（2.34，2026-08-04 发布），88,820 字符，2026-12-13 r1291B 重拉；逐串命中 `Redis holds the whole response while that message is in flight` / `carries only a reference` / `Redis memory stays flat` / `ships turned off`；全库 `carries only a reference` 0 / `Redis memory stays flat` 0）

- **★消息总线不该扛正文**：队列模式里 worker 跑执行、客户端仍连着主实例，响应必须经队列回流，所以 `Redis holds the whole response while that message is in flight, which is why n8n caps it at 64 MiB by default`。→ 判据：**任何"把大对象塞进队列"的设计迟早撞上限**；上限不是调大就好——调大只是把"被拒"换成"内存被打爆"。
- **★超限转引用，投递完就删**：`The queue message then carries only a reference, the main instance streams the body from storage to the client, and n8n deletes the stored copy once it delivers the response, so nothing accumulates. Redis memory stays flat no matter how large the response gets.` → 判据：大载荷的正确姿势是**指针 + 一次性流式读取 + 投递后清理**；只做"传引用"不做"投递后删"，存储会慢慢变成垃圾场。
- **★引用方案有前置条件，缺一条就是空转**：需要"真会存数据的二进制模式"（`any mode except default`）与**所有实例都能读的存储**（推荐 s3/azure，能分块流式）。→ 判据：上"指针化"前先验三件事：存得住、都读得到、删得掉。
- **★跨版本能力有升级顺序，开关默认关**：`Only a main instance running n8n 2.34.0 or later can read an offloaded body, so the variable ships turned off: upgrade your main and webhook instances first, then enable it on your workers.` → 判据：**"读的一方先升级"是跨版本协议的铁律**；先开写方＝生产一堆没人能读的对象。
- **与 `ei-reliability` 既有 relay 条（保活/幂等/重试）分工**：那些条管"消息会不会丢、会不会重"；本条管**载荷大小与传递形态**，重叠约 20%、独有增量 >70%。
- **提升层**：工具（引用式传参、二进制存储模式）／工作流（升级顺序与开关灰度）／可复用 Skill（大载荷三问：存得住 / 都读得到 / 删得掉）。触发词：response relay、64 MiB、carries only a reference、Redis memory stays flat、binary data offload、upgrade main first。

## r1308C-2 · 证据会过期：改过/重基即失效，失败与中断永远不算通过，没跑的要写明原因（来源：同上 `AGENTS.md`；逐串命中 `Evidence expires` / `After edits or a rebase, rerun affected checks and invalidate evidence whose inputs or required coverage changed` / `Failed or interrupted attempts are never passes` / `If anything cannot be run, explicitly report what was not run and why` / `CI covers the final revision`）
- **★证据绑定输入**：改代码、改配置、rebase 之后，凡输入或所需覆盖面变了的证据一律作废重跑；“上次绿过”不转移。
- **★失败与中断不算通过**：超时、被半途杀掉、跳过的用例，只能记“未验证”，不能记 pass。
- **★以最终修订为准**：本地选跑通过 ≠ CI 通过；交付口径锚定最终修订的 CI，跑不了的写明“没跑什么、为什么”。
- **判据**：**“我本地跑过了”是最常见的假证据**——先问“跑的是哪一版、覆盖到哪一层”。
- **与既有条分工**：既有条管轮次预算与门禁状态；本条管**证据的有效期与作废规则**。重叠约 30%。→ **提升层**：工作流（证据台账）／可复用 Skill（证据四字段：范围/修订/环境/结果链接）。

## r1309A-1 · 重试是两个正交选项，而且必须与"重跑落在哪一版流程"绑定（来源：Activepieces《Debugging Runs》`www.activepieces.com/docs/flows/debugging-runs.md`，2026-12-14 r1309A 实拉；逐串命中 `The same run continues from the step that failed` / `The steps before it keep their output and do not run again` / `It runs on the flow version that the run started on, so a change to the flow does not apply` / `A new run starts on the latest published version of the flow, with the same trigger data` / `Every step runs again` / `The cause was outside the flow` / `You fixed the flow itself`）

- **★续跑固定"run 启动时的版本"**：从失败步续跑时前序输出保留、前序不重跑，但**流程改动不生效**（`a change to the flow does not apply`）。→ 判据：只有**外部原因**（凭据过期、服务宕、数据已修）才用续跑。
- **★流程本身修好了，必须"发布 + 从最新版本全量重跑"**：`A new run starts on the latest published version ... Every step runs again`。→ 判据：在旧版本上续跑新逻辑，等于用旧代码验证新假设。
- **★两个选项互斥、别混搭**：续跑 vs 重跑、旧版 vs 最新版是两组独立旋钮；混用会出现"跑绿的是旧版、上线的是新版"——证据与交付物错位。
- **与既有条分工**：`ei-reliability` r1003A 管扇出重试的爆炸半径、r240A 管三重重试层级；本条管**重跑落在哪一版、谁有资格续跑**，重叠约 30%。
- **提升层**：工作流（重试决策与版本绑定）／可复用 Skill（重试前两问：是外部原因吗 / 这一版就是要上线的版吗）。触发词：From failed step、On latest version、runs on the flow version that the run started on、change to the flow does not apply、Every step runs again。

## r1309B-2 · 策略时效校验要放进门控的执行体里：审批只证明"审的那一刻"合规（来源：同上 n8n《Human-in-the-loop for tools》页，2026-12-14 r1309B 实拉；逐串命中 `To check the policy version automatically when the tool runs, put the check inside the gated tool` / `use a Call n8n Workflow Tool whose sub-workflow checks the version before it performs the action` / `the reviewer should check that the parameters are consistent with the current policy version` / `If the policy has changed or a required review condition isn't met, the reviewer should deny the request` / `When an AI agent acts on its interpretation of a rule or document`）

- **★人工审批是"有时间差的时点判定"**：审批人看到的策略版本是提交时的那份；审批与执行之间策略可能已变，卡上不会自己刷新。→ 判据：**审批 = 一次快照判定，不是持续保证**；把"已批准"当成"当前仍然合规"是结构性误读。
- **★自动校验的正确位置是被门控的执行体内部**：`put the check inside the gated tool`——用"调子流程当工具"，子流程在做动作前先查版本，不通过就不做。→ 判据：**凡是"审完再执行"的结构，执行侧都必须再判一次自己的前提**；与幂等、重试同属"执行前自检"，不能靠上游记忆传递。
- **★把时效核对写成"审批人请自行比对"=把控制点外包给人**：官方就是这么写的（审批人应核对参数与当前策略版本一致，变了就拒）。→ 判据：**能机器判的前提不要变成人肉检查项**；人只能判"要不要做"，不能判"现在还合不合规"。
- **★这是模型"按自己对规则的理解行动"时的默认风险面**：`When an AI agent acts on its interpretation of a rule or document` ——解释发生在过去、执行发生在现在，中间那段只能靠执行侧兜。
- **与既有条分工**：r1309A-1 管重跑落在哪一版流程；`wb-tool-governance` r1309B-1 管依据怎么上卡；`si-safety` 的 TOCTOU 条管文件系统竞态。本条管**审批与执行双时点的校验归属**，重叠约 30%。
- **提升层**：工作流（审批 + 执行双时点校验）／工具（门控执行体自带前提校验）／可复用 Skill（"审完再执行"结构的检查项）。触发词：put the check inside the gated tool、策略版本校验、审批时点、快照判定、审完再执行要自检、把时效外包给人。

## r1310A-2 · 评测用例的"通过档位"要挣来：三档策略 + 新用例默认中间档 + 晋升靠夜间数据（来源：GitHub `google-gemini/gemini-cli`·`docs/behavioral-evals.md`，SHA `823be20bf9372dce9ecb28aaf4739de6b701b409`，2026-12-14 r1310A 实拉；逐串命中 `Policy must be one of ALWAYS_PASSES, USUALLY_PASSES, or USUALLY_FAILS` / `New evals must not use ALWAYS_PASSES policy initially (they should be promoted after nightly data proves stability)` / `Warnings ... will not cause the CLI process to exit with status 1`）

- **★通过率不是标签，是状态**：`ALWAYS_PASSES` / `USUALLY_PASSES` / `USUALLY_FAILS` 三档并存；新用例一律从中间档起，只有夜间多模型跑出稳定数据才允许晋升到 always。
- **★"新规则先告警不拦门"**：新用例策略违规记为 warning（`⚠`，不阻断 CI、退出码仍 0），结构性错误才 error 阻断。→ 判据：**新增约束要先观察一轮再变硬**，否则一条新规矩就能把整条流水线卡死。
- **★`USUALLY_FAILS` 是合法档位，不是坏用例**：用于"已知不达标/待实现"的能力，让失败可见而不必删用例或改成 skip。
- **与既有条分工**：`wb-agent-evaluation` r1310A-1 管断言什么；本条管**用例档位如何核准、晋升与告警分级**，重叠约 25%。
- **判据**：说不出"这条用例凭什么算总是过"的，就还没到 always。→ **提升层**：工作流（评测治理）／可复用 Skill（档位晋升记录）。触发词：ALWAYS_PASSES、USUALLY_PASSES、promote after nightly、warning 不拦 CI。

## r1310B-1 · 交付置信分三级：自动门 / 自用一周的人工门 / 数据门，任何一级不过即 no-go（来源：GitHub `google-gemini/gemini-cli`·`docs/release-confidence.md`，SHA `7b6bd06249049075c3ddc7f0a7026f9c77ec8431`，2026-12-14 r1310B 经 GitHub MCP 实拉；逐串命中 `Level 1: Automated gates (must pass)` / `the preview release must be used by maintainers for at least one week before being promoted to stable` / `If any of these CUJs fail, the release is a no-go until a patch is applied to the preview channel`）

- **★置信是三级台阶，不是一次验收**：自动门（CI 全绿 + E2E 跨平台 + 发布后 smoke）→ 人工门（维护者自用 preview **满一周** + CUJ 清单逐项过）→ 数据门（错误尖峰与评测曲线无明显回退）。任一级红即 no-go。
- **★"自己先用一周"是硬门槛**：日活式使用才能抓到 UX 断点；靠测试用例想覆盖"每天用起来顺不顺"是做不到的。
- **★失败要回补丁到 preview，不是直接改 stable**：`a patch is applied to the preview channel`——修正走同一条晋升链，跳过等级就是绕过证据。
- **与既有条分工**：`wb-artifact-verification` 管单件交付物验证；本条管**多级晋升链与时间门槛**，重叠约 30%。→ **提升层**：工作流（交付门禁）／可复用 Skill（三级清单）。触发词：Level 1 gates、dogfood one week、CUJ checklist、no-go。

## r1314B-1 · 升级安全的状态恢复：持久状态必须写"上一版怎么存、这一版怎么接"，不认识的标识一律永久具名拒绝且保留现场（来源：GitHub `paperclipai/paperclip`·`rules/upgrade-safe-run-state.mdc`，SHA `63a0886de753888aead669459486a6fd1022f5fd`，2026-12-14 r1314B 经 GitHub 工具实拉全文；逐串命中 `State the previous-release story` / `carries forward, it is migrated, or it is refused` / `Refuse permanently and by name` / `Never report it as a generic retryable code` / `A retry cannot change saved identity` / `Keep saved state on refusal` / `Fix the class` / `Test the cutover` / `deploy or restart lands mid-run` / `Apply remote confinement in tests`；全库 `upgrade-safe` 1 处非此义、`permanent, named` 0）
- **★先说上一版的故事**：任何改动"已持久化的运行/会话状态、启动配置、包身份"的改动，都要在评审里写清上一版存的东西怎么办——**带着走、迁移、还是拒绝**；三选一是必答项，不是"应该没问题"。
- **★不认识就永久具名拒绝**：未知或不再接受的标识要映射到永久、具名的错误码且恢复流程不重试；绝不共用 `*_interrupted` 这类可重试码——重试改不了已存身份，只会重复拒绝，而"换个替代"会毁掉现场。
- **★拒绝时保留现场**：永久拒绝要原样留下会话、检查点、工作区，并带着那个具名理由交棒。
- **★修"类"不修"码"**：优先加一条准入/恢复规则来给不兼容状态分类，而不是往错误码列表里再添特例。
- **★切版测两件事**：①按上一版形状存、用新代码恢复的回归；②运行可能在切版时在飞（准备中/挂载中/持租约或监听）时补一条"部署或重启落在运行中途"的用例。
- **★远程约束必须在测试里真施加**：远程沙箱路径要有施加 provider 工作区约束的测试；纯本地跑通不证明远程路径。
- **分工**：`r1314A-3` 管事件分层与压缩重试；本条管**跨版本切版的状态契约**，重叠约 20%。→ **提升层**：工作流（升级兼容流程）／可复用 Skill（切版三问 + 具名拒绝）。触发词：previous-release story、permanent named code、carry forward/migrate/refuse、fix the class、mid-run cutover、remote confinement。
## r1315B-2 · 摘要管"变没变"、版本管"要不要重置"：升级来临时靠摘要 carry，版本只给故意重置（来源：GitHub `paperclipai/paperclip`·`rules/acpx-profile-identity.mdc`，SHA `09537c359b1bdd4d4b24bb127b64faa4e519ae69`，2026-12-14 r1315B 经 GitHub 工具实拉全文；逐串命中 `Saved sessions for that provider start fresh` / `Saved sessions carry forward for every provider when the new ACPX loads the old records` / `Older image packs are not reused` / `Ordinary Runner source changes, refactors and comments change none of these` / `Bump a version only to reset every saved session for that provider on purpose` / `Keep earlier versions decodable` / `check:acpx-profiles runs in the build and refuses a stale digest`；全库 `commandDigest` 0 · `contractDigest` 0 · `carried release` 0）
- **★三样东西各管一段**：上游发行变了 → 发行摘要（`commandDigest`）变，该 provider 的旧会话从头开始；共享层升了 → 层版本 + 契约摘要，旧记录能载入就带着走；契约/schema 变了 → 契约摘要变，旧镜像包不复用。
- **★普通重构、注释、源码整理不该动任何摘要**：它们也动摘要，等于每次重构都让用户已存会话作废——摘要只绑定"被逐字复制的那部分发行内容"，同一发行在哪构建都得同一摘要。
- **★版本号只用于"故意重置"**：新 provider 从 1 开始；升版本必须写明它重置了哪些已存会话、为什么（精确准入检测不出来的语义变化），并记进 PR 与版本表。→ 判据：**"顺手升个版本"是最贵的习惯**，它把可续跑变成不可续跑，且无从追溯。
- **★旧版本要一直可解码**（1..当前），只有启动与恢复准入才要求精确当前 profile + 摘要——这样拒绝能说清原因（如 `provider_state_incompatible`），而不是解码失败。
- **★跨版本续跑要有证据**：把能载入的旧发行列进 carried 清单、保留会话身份里的版本值、并写一条"新版本载入旧发行写出的记录"的 resume 测试；载入不了的发行不进清单，其会话明确拒绝。
- **★摘要由生成器出、构建里跑检查**：拒绝过期摘要（stale digest 直接失败）；手改摘要等于伪造身份。引入新约定要写进被摘要读取的 schema 再生成。
- **分工**：r1314B-1 管"上一版状态怎么办"的三选一（带着走/迁移/拒绝）；本条管**用什么标识变化、什么时候才允许升版本**。→ **提升层**：工具（摘要生成与过期检查）／工作流（升级/重置决策）／可复用 Skill（身份三问：什么变了、影响到谁、要不要重置）。触发词：commandDigest、contractDigest、version only for deliberate reset、carried releases、resume test、stale digest。

## r1323C-1 · 排期锚点只在"改间隔"时重置；停机只补最新一次；cron 的日字段"或/与"由 `*` 决定，永不转 RRULE（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/schedule.md`，SHA `24fd59567e5a85877738702809bec90745846043`，2026-12-14 r1323C 经 GitHub 工具实拉全文；逐串命中 `A new interval starts from acceptance time; a changed interval establishes a new anchor at edit acceptance. An unchanged interval or a name/prompt edit keeps the old anchor` / `Downtime coalesces missed intervals instead of replaying each occurrence` / `Latest-only catch-up preserves that committed floor, delivers the latest due occurrence once, and commits the first future occurrence` / `Exhaustion leaves the task stored as `ended`` / `Later missing local occurrences are skipped without consuming `COUNT`; overlaps choose the earlier instant` / `when both day fields are restricted, day-of-month **or** day-of-week may match; when either field starts with `*`, including a stepped star, both matched sets must match` / `Cron records are never converted into RRULE` / `A rule with no representable future occurrence is refused when armed` / `A one-shot delay may be shorter than a minute; the per-task delivery floor still applies after its first delivery`；全库 `补齐补发` 0 · `next(after)` 0；`RRULE` 21 处均非排期锚点语义，r995C 管时区入口分叉与 replace 语义，无本条口径）

- **★锚点只在"改间隔"时才会换**：新 `every` 从**接受时刻**起算；改间隔在**编辑被接受时**立新锚；**未改间隔**（只改标题或提示词）**保留旧锚**，等价编辑还保留 IANA 别名与钉住的 UTC 目标（含毫秒）。→ 判据：**每次保存都重算锚**＝用户改个名字，提醒时间就悄悄漂了。
- **★停机不逐次补发，只补最新一次**：latest-only catch-up 保留已提交的"下限"，**只投递最新一次到期**，再提交**第一个未来** occurrence；耗尽后任务存为 `ended`。→ 判据：**离线一周回来收 7 条重复提醒**＝把"补历史"当"补服务"。
- **★本地日历三条边界写死**：缺失的墙钟时间（夏令时跳变）**跳过且不消耗 `COUNT`**；重叠取**较早**那个瞬间；固定间隔保持"经过时长"语义；一次性延迟可短于一分钟，但**首次投递之后**仍受每次投递下限约束。
- **★cron 的日字段是"或"还是"与"取决于 `*`**：两个日字段都受限 → DOM **或** DOW 匹配即可；任一以 `*` 开头（**含步进星**）→ **两套都要匹配**；Vixie 语义不许在规范化时被抹平。cron 记录**永不转成 RRULE**，已存表达式与时区在读取、改描述、改目标、重启后一直权威；**没有未来可表示 occurrence 的规则在"武装"时就被拒绝**。→ 判据：**把 `0 9 1 * 1` 按"与"算**＝每月只在恰为周一的那一天触发一次。
- **分工**：r995C 管时区双入口与 `replace` 三态；本条管**锚点/停机补齐/日历边界与 cron 日匹配**，重叠约 25%。→ **提升层**：工具（锚点与 catch-up 判定、cron 拒绝时机）／工作流（改任务别顺手重算锚）／可复用 Skill（三问：锚从哪来、停机怎么补、日历边界谁跳谁取早）。触发词：anchor on interval change only、latest-only catch-up、committed floor、missing wall time skipped、overlap earlier instant、Vixie day OR/AND、cron never RRULE、refuse when armed。

## §r1378C · 熔断器 Circuit Breaker（EI · 2026-12-16 实拉，≥2 独立域一手，3 独点；全文见 `references/r1378C_熔断器.md`）（3 独点全文见上方 ref，内容零丢失；本行仅留路由）

## §r1381C · 蓝绿部署 Blue-Green Deployment（2026-12-16 实拉，≥2 一手，3 独点；全文见 `references/r1381C_蓝绿部署.md`）

## §r1384C · 流量镜像 / 影子流量：零用户风险预验证（EI · 2026-12-16 实拉，≥2 独立域一手，3 独点；全文见 `references/r1384C_流量镜像.md`）（本行仅留路由，内容零丢失）
## §r1397B-1 · 批量派发的四个天花板与重跑半径（2026-12-17 实拉，Activepieces 一手；全文见 `references/r1397B-1_批量派发.md`）（本行仅留路由，内容零丢失）
## §r1401A-3 · 模型日间波动：方差下限、污染第一因、事故窗口恢复（2026-12-17 实拉，Anthropic 复盘 + Scale AI 一手，3 独点；全文见 `references/r1401A-3_模型日间波动.md`）（本行仅留路由，内容零丢失）
## §r1413B · 负载卸载 Load Shedding（EI · 2026-12-18 实拉，≥5 独立域一手，4 独点；全文见 `references/r1413B_负载卸载.md`）（本行仅留路由，内容零丢失）
## §r1457C · 公平队列调度：WFQ/GPS 虚拟完成时刻 vs DRR 赤字轮询（EI · 2026-12-19 实拉，≥6 独立域一手，4 独点；全文见 `references/r1457C_公平队列调度WFQ与DRR.md`）
- **★GPS 是理想参考、WFQ/PGPS 是逐包近似**：GPS 流体模型按权重连续共享、完美公平但要求无限小包不可实现；WFQ 并行模拟参考 GPS 给每包算虚拟完成时刻 `virFinish=virStart+size/R_i`（R_i=w_i/Σw·R），选最小者发送，保证每包相对 GPS 至多晚一个最大包发送时间、leaky-bucket 流有端到端延迟界。★WF²Q 加虚拟开始时刻修 WFQ"可超前 GPS"的不公平，代价是维护参考服务器 O(N)。
- **★DRR 用赤字计数器压到 O(1)、代价是短期粗粒度**：每队列量子 Qi+赤字 DCi，轮询 `DCi+=Qi`，只要 DCi≥队头包长就发并减，队空 DCi=0。长期最小速率 `Qi/ΣQ·R`；按**字节**公平不受包长差异影响（WRR 按包个数，包长可变时拿不到配置比例带宽）。若 Qi≥最大包 M 则每轮至少发一包→每包 O(1)；延迟随"流数×量子"增长比 WFQ 差、空队清零不攒信用、须 PQ+DRR 补时延敏感业务短板。
- **★选型：紧延迟界上 WFQ/WF²Q(O(log n))，线速简单上 DRR/FQ-CoDel(O(1))**：FQ-CoDel(RFC8290)=hash 流队列上 DRR+新流优先+每队列 CoDel，是 Linux 默认队列规则；SIGCOMM2003 下界=复杂度低于 O(log N) 必有 ∝N 的 GPS 相对延迟，"简单"与"紧延迟界"不可兼得。
- **分工**：§r841A 限流定单客户端合同速率、§r1413B 负载卸载定过载丢谁、本条定多流之间怎么分带宽，三者正交；r769B 舱壁切资源池后按本条规则分份额；与 OI 竞争消费者/加权分流/工作窃取异命题（那些是分发拓扑，本条是队列调度算法）。
- 来源：Wikipedia WFQ/DRR + 华为拥塞管理 + Emory CS + 波士顿大学 + algorithm.tamnd + SIGCOMM2003。EI 本体 0 专节，四态=增。

## r1489C · 死信队列 DLQ：毒消息隔离、诊断与重放（EI · 2026-12-20 实拉，AWS SQS/Azure+Redisson+Vetora+AWSLabs+MichaelSam ≥5 独立域一手；全文 `references/r1489C_死信队列DLQ.md`）（本行仅留路由，内容零丢失）
## r1505A-2 · 状态库升级四不：不降级、不自作主张重放、迁移单一所有者带回执、恢复不在原地（来源：docs.openclaw.ai `/start/why-openclaw/versioned-state-guarded-upgrades`（2,534 字符，2026-12-21 r1505A 实拉）；逐串命中 `Schema carry a two-place version contract; a build refuses to open a database newer than itself`（原文 `Schemas carry a two-place version contract; a build refuses to open a database newer than itself`） / `openclaw update refuses targets whose declared schema support is older than your on-disk databases` / `openclaw doctor --fix is the single owner of file-to-SQLite migrations and records a receipt for each one` / `Whole-archive verification does not bind ordinary file payloads to content hashes; restore never happens in place` / `Restart recovery sends one ordinary resume input per running root session after graceful shutdown; crashes deliberately resume nothing, and a crash-loop breaker keeps the control plane reachable while suppressing channel autostart` / `missing or inconsistent registry data is an error, never a fallback to latest`）（全文见 references/knowledge-base.md §r1505A-2，本行仅留路由）

## r1571C-2 · 密钥状态要枚举成"故障态 → 动作"，且本地能力不该被远程故障拖死（全文见 `references/knowledge-base.md` §r1571C-2，本行仅留路径）
## r1572C-3 · 定时任务的三态历史与"只回捞真错过"（来源：docs.openclaw.ai `releases/2026.8.1/automations-and-scheduling`，4,525 词，2026-12-24 r1572C 一手实拉）→ 全文见 `references/knowledge-base.md` §r1572C-3。要点：运行历史分**跑了没/送达没/完成没**三态；catch-up **只回捞无终态**的（真错过的时间点、排队项、改期提醒、中断的一次性任务），有持久终态不重放、退役任务不复活；时区三规则（永不发生→跳过、重复→取第一次、显式 offset 重启后仍守）；循环/一次性/手动/补跑/退出任务/脚本**共用一个容量池**，强制运行不把循环任务拽离自然日程；连接工具权限＝创建时快照＋每次运行按当前策略复核。**提升层**：工作流（调度与补跑）／可复用 Skill（无终态才回捞）。触发词：三态历史、catch-up 准入、DST 三规则、容量共池、权限快照复核。
## r1573C-3 · 策略变更与在飞工作冲突要"明确拒绝"，不要挂住（全文见 `references/knowledge-base.md` §r1573C-3，本行仅留路径）
## §r1574C-4 · 停机"失败"多半是宽限算错：按剩余清理预算结算，进程身份按 PID+归属核对（来源：docs.openclaw.ai `releases/2026.11.8`，7,687 词，2026-12-24 r1574C 一手实拉；逐串命中 `letting shutdown settlement use the remaining process cleanup budget` / `subagents take longer than one second to stop` / `a sidecar takes longer than five seconds to stop but finishes cleanly during final shutdown` / `refusing to scrub live workers owned by another process` / `a stale PID is reused during scrubbing`；全文见 `references/knowledge-base.md` §r1574C-4，本行仅留路由）
- 要点：① 子进程/边车停止慢不等于重启失败，**结算要看剩余清理预算**，超过某个写死的秒数就判失败是错判源；② "最终干净退出"应算恢复成功，别把慢当死；③ 清理按身份核对——**PID 会被复用**，必须同时确认归属（owner/启动指纹），否则会清掉别人的活 worker，反过来又要能容忍"目标已退出"；④ 判据："这是超时还是没结算"。**提升层**：工作流（停机结算判据）／工具（进程身份核对）。触发词：清理预算、宽限期、sidecar 慢停、PID 复用、不杀他人 worker。

## r1579A-2 · 在线备份报错先分"文件在变"与"库已坏"：抖动等安静再试，上限三次
（全文见 `references/knowledge-base.md` §r1579A-2，本行仅留路由）

- 要点（来源：docs.openclaw.ai `releases/2026.12.18`，46,131 词，2026-12-24 r1579A 一手实拉；逐串命中 `retry when it settles` / `tries up to three times when logs change` / `hot rollback journal`）：热备失败时，"文件在变"和"库坏了"处理方式相反。判据——**① 先分类**：快照后被改动 → 重试；读不了/结构错 → 停服务修复，重试无意义；**② 重试有上限**（正常在线捕获最多三次），到上限仍被活动打断就**等它安静再试**，不是继续加压；**③ 有些副本在准备阶段遇日志变化仍然中止**（保留 database artifacts、处理 hot rollback journal 的），这是设计使然，别加无限重试；**④ 报告要写清"这次是抖过去了"还是"真坏了"**。反例：备份报错就当库损坏去修，或无限重试写满磁盘。**提升层：工作流（失败分类与退避）／工具（热备重试策略）**。触发词：在线备份失败、日志在变、重试三次、等安静、热回滚日志。
- **r1586A-4** 被替换/已停止的 worker：旧请求要立即"已失效"，不许挂到超时（来源：openclaw releases 2026.12.14 §Models and Providers（PR #224283）；逐串命中 `Fixes requests to stopped model catalog workers timing out instead of failing promptly after the Gateway replaces the catalog on Node.js` / `failing promptly after the Gateway replaces the catalog`）→ 全文见 references/knowledge-base.md §r1586A-4；本行仅留路由。
- **r1587B-6** 工作中追加 follow-up：工具跑完只补缺失的回复，已完成动作不重做（来源：openclaw releases 2026.12.11 §Messaging；逐串命中 `Fixes a missing answer when you send a follow-up while an agent is working. Once the tools finish, OpenClaw can ask for the missing reply without repeating completed actions`）→ 全文见 references/knowledge-base.md §r1587B-6；本行仅留路由。
- **r1587C-5** 长会话摘要慢不要记成定时任务卡死——耗时归因要分开算（来源：openclaw releases 2026.12.19 §Automations and Scheduling；逐串命中 `Stops scheduled jobs from being marked as stalled just because OpenClaw took a long time to summarize a conversation that grew too large for the model`）→ 全文见 references/knowledge-base.md §r1587C-5；本行仅留路由。
- **r1589A-1** 重启恢复时在飞的工具要等结果，不立刻判缺失（来源：openclaw releases 2026.12.20 §Models and Providers；逐串命中 `Lets Codex tasks resume after a Gateway restart when a tool was still running` / `Finalizing the turn can take until the tool finishes or the existing deadline expires`）→ 全文见 `references/knowledge-base.md` §r1589A-1；本行仅留路由。
- **r1589B-1** 备份模型可从已完成结果续跑，但结果未知的动作不交接（来源：openclaw releases 2026.12.19 §Models and Providers；逐串命中 `Lets a configured backup model continue from recorded results when the first model stops responding after finishing its work` / `OpenClaw won’t hand off an action whose outcome is unknown` / `chat asks you to check what already finished before continuing`）→ 全文见 `references/knowledge-base.md` §r1589B-1；本行仅留路由。
- **r1589C-2** 一次性本地 agent 超时：保留已完成答案，但退出码必须非零并提示先查已完成（来源：openclaw releases 2026.12.19 §Security and Privacy+Other Bug Fixes；逐串命中 `Keeps the finished answer when a one-time local agent run times out waiting for commands.` / `The command line still reports the timeout and warns that results are missing.` / `Check what completed before rerunning commands.`）→ 全文见 `references/knowledge-base.md` §r1589C-2；本行仅留路由。
- **r1590A-2** 网络切换后「就绪」的 socket 要主动探活：15 秒无消息即重连（来源：openclaw releases 2026.12.8 §Native Apps；逐串命中 `Fixes Android Gateway connections appearing ready while silently dropping traffic after a network change.` / `reconnects if no message arrives within the normal 15-second timeout.`）→ 全文见 `references/knowledge-base.md` §r1590A-2；本行仅留路由。
- **r1590C-4** 取消或超时后迟到的 DNS 完成不得再发起 HTTP 或写缓存（来源：openclaw releases 2026.12.8 §Browser and Computer Use；逐串命中 `Fixes SearXNG web searches hanging past caller cancellation or `tools.web.search.timeoutSeconds` during slow endpoint DNS resolution, preventing late DNS completions from starting HTTP requests or writing cache entries.`）→ 全文见 `references/knowledge-base.md` §r1590C-4；本行仅留路由。
- **r1591A-3** 一次性运行正常退出：先等同作用域的台命令跑完（原 deadlines 内）再清理，不碰独立服务与被收养会话（来源：openclaw releases 2026.12.8 §Other Bug Fixes；逐串命中 `Fixes one-shot `openclaw agent --local` runs terminating in-flight background `exec` commands on normal exit, waiting for same-scope commands to finish within their existing deadlines before cleanup while leaving independent services and adopted sessions untouched.`）→ 全文见 `references/knowledge-base.md` §r1591A-3；本行仅留路由。
- **r1591B-3** 重启恢复要宽进严告：会话库忙时也多恢复一些，确实恢复不了（缺重启历史）就明确显示「中断」提示（来源：openclaw releases 2026.12.11 §Updates and Maintenance；逐串命中 `Helps more active chats resume after a Gateway restart when the session database is busy. Chats that cannot resume because restart history is missing now show an interruption notice.`）→ 全文见 `references/knowledge-base.md` §r1591B-3；本行仅留路由。
- **r1591B-5** 修完旧会话别抢着重开数据库：句柄重开太早会让整次更新回滚，要等修复落定（来源：openclaw releases 2026.12.11 §Updates and Maintenance；逐串命中 `Fixes updates rolling back when Doctor tried to reopen the agent database too soon after repairing older sessions.`）→ 全文见 `references/knowledge-base.md` §r1591B-5；本行仅留路由。
- **r1592B-5** 服务端要的等待比剩余重试预算还长就别硬重试：提前停手，改走 fallback（来源：openclaw releases 2026.12.12 §Memory（PR #222204）；逐串命中 `asks for a longer wait than the time left for retries / Search can try its fallback instead`）→ 全文见 `references/knowledge-base.md` §r1592B-5；本行仅留路由。
- **r1592C-3** 任务恢复后 run ID 会变：按原始 task ID + 精确会话身份找最新 run，且只许查自己有读权的留存 run（来源：openclaw releases 2026.12.12 §Plugins and Integrations（PR #217207）；逐串命中 `even if the run ID changes / requires the original task ID and exact session identity / retained runs in sessions they own and can read`）→ 全文见 `references/knowledge-base.md` §r1592C-3；本行仅留路由。
- **r1593A-5** 明确被拒的查询停止自动重试，除非服务端显式要求再试（来源：openclaw releases 2026.12.15 §Web UI（PR #215066）；逐串命中 `stops retrying invalid or denied chat lookups unless the Gateway asks it to try again`）→ 全文见 `references/knowledge-base.md` §r1593A-5；本行仅留路由。
- **r1593B-3** 召回超时降级：跳过多余历史拷贝，报告被跳过的查找或缺失的 pinned index（来源：openclaw releases 2026.12.15 §Memory（PR #221895）；逐串命中 `When Knowledge recall runs out of time, OpenClaw skips unnecessary chat history copies and reports skipped lookups or a missing pinned index instead of another timeout`）→ 全文见 `references/knowledge-base.md` §r1593B-3；本行仅留路由。
- **r1593C-4** IMAP watcher 对超 1 MiB 邮件告警并跳过，原件留邮箱不自动重试，让后续邮件先进来（来源：openclaw releases 2026.12.15 §Automations and Scheduling（PR #223830）；逐串命中 `The IMAP watcher warns and skips messages reported over 1 MiB so later mail can arrive, leaving the originals in your mailbox without automatically retrying them`）→ 全文见 `references/knowledge-base.md` §r1593C-4；本行仅留路由。
- **r1594A-2** 配置改动保存后不影响活动设置也要确认成功，不能拖到 CLI 超时（来源：openclaw releases 2026.12.15 §Updates and Maintenance（PR #223967 / #219287）；逐串命中 `confirms saved configuration edits that leave active settings unchanged / instead of letting the CLI time out`）→ 全文见 `references/knowledge-base.md` §r1594A-2；本行仅留路由。
- **r1594B-1** 可选严格循环检测抓「乱序重复行」，重复恢复可从已保存工具结果再试一次（来源：openclaw releases 2026.12.15 §Models and Providers（PR #217857 / #217861）；逐串命中 `catches repeated lines even when their order changes / try once more from saved tool results / repetitionGuard / repetitionRecovery`）→ 全文见 `references/knowledge-base.md` §r1594B-1；本行仅留路由。
- **r1595A-2** 非法 agent ID 直接报错，不许静默回落 main（否则会删错它的 transcript）（来源：openclaw releases 2026.12.12 §Updates and Maintenance（PR #221761）；逐串命中 `Rejects invalid agent IDs such as --- / instead of silently selecting main and risking deletion of its transcripts`）→ 全文见 `references/knowledge-base.md` §r1595A-2；本行仅留路由。
- **r1595C-3** 服务器要求等待超过重试上限：直接报错，别提前重试（来源：openclaw releases 2026.12.12 §Other Bug Fixes（PR #221972）；逐串命中 `retrying too soon when a server asks OpenClaw to wait longer than the retry limit allows / The request returns an error instead`）→ 全文见 `references/knowledge-base.md` §r1595C-3；本行仅留路由。
- **r1596A-4** 重试防重靠回执 ID：同输入复用同一请求 ID；回执可能丢就在首次调用先带 ID（来源：openclaw releases 2026.12.18 §Memory（PR #223149）；逐串命中 `To retry without creating a duplicate, reuse the ID from the receipt with identical input. If the receipt might be lost, supply an ID on the first call and reuse it`）→ 全文见 `references/knowledge-base.md` §r1596A-4；本行仅留路由。
- **r1596B-5** 失败计数按「原因」重置：换个措辞的同一拒绝不重置计数、也不触发额外告警（来源：openclaw releases 2026.12.18 §Automations and Scheduling（PR #223197）；逐串命中 `displayed failure count restarts when the cause changes / New wording for the same refusal does not reset the count or trigger an extra alert`）→ 全文见 `references/knowledge-base.md` §r1596B-5；本行仅留路由。
- **r1597A-6** 模型请求前被临时阻塞才自动重试：3 次、间隔 2 分钟（来源：openclaw releases 2026.12.18 §Web UI（PR #228039）；逐串命中 `Retries an Activity recap up to three times at two-minute intervals if busy plugin storage blocks it before the model request. You don’t need to send another message.`）→ 全文见 `references/knowledge-base.md` §r1597A-6；本行仅留路由。
- **r1599A-5** 可选记忆与知识查找合计等待封顶 1 秒/回合（含重试），超时就无上下文作答（来源：openclaw releases 2026.12.12 §Memory（PR #219440）；逐串命中 `Limits the combined wait for optional project memory and Knowledge to one second per chat turn, including retries.` / `If a lookup takes longer, the model may answer without that context.`）→ 全文见 `references/knowledge-base.md` §r1599A-5；本行仅留路由。
- **r1599B-4** 秒断重连要退避；连接稳定后才恢复「立即重试」（来源：openclaw releases 2026.12.12 §Native Apps（PR #193285）；逐串命中 `Android spaces out reconnect attempts when the Gateway repeatedly connects and drops within seconds.` / `After a stable connection, it still retries immediately.`）→ 全文见 `references/knowledge-base.md` §r1599B-4；本行仅留路由。
- **r1600A-5** 多库联合检索一损俱损：任一库检索失败就不返回部分结果并终止本次运行（来源：Dify docs 2026-12-25 实拉 https://docs.dify.ai/en/cloud/use-dify/nodes/knowledge-retrieval-v2.md；逐串命中 `If retrieval fails for any selected knowledge base, the node returns no partial results and the current run stops`）→ 全文见 `references/knowledge-base.md` §r1600A-5；本行仅留路由。
- **r1600C-3** 停用外援是可逆的停新闸：新调用与在飞节点失败但已发出的任务可继续跑，重启用不必重新发布（来源：Dify docs 2026-12-25 r1600-C 实拉 https://docs.dify.ai/en/cloud/use-dify/build/new-agent/external-agents.md；逐串命中 `Until you enable it again, its nodes fail in published apps and in runs already under way` / `Tasks already sent can keep running` / `Once you enable it again, its nodes work as before, with no need to republish`）→ 全文见 `references/knowledge-base.md` §r1600C-3；本行仅留路由。
- **r1600C-5** 知识库请求到限流后 agent「带空结果继续」而不是失败：这是静默降级为无检索作答（来源：Dify docs 2026-12-25 r1600-C 实拉 https://docs.dify.ai/en/cloud/use-dify/build/new-agent/build.md；逐串命中 `Each search counts toward it, and once it's reached, the agent carries on without the results instead of failing`）→ 全文见 `references/knowledge-base.md` §r1600C-5；本行仅留路由。
- **r1602C-5** 校正 Code 节点输出上限：现行官方表为 String 400,000 字符、数字 ±9,223,372,036,854,775,807、小数 20 位、`object` 内嵌套对象 3 层（数组不计）、三类数组各 500 项；旧 r1025B 的 5 层/30/30/1,000 已过时并同步改正；沙箱阻止文件系统访问与系统命令，仅预装包可 import（集外运行时失败）（来源：Dify docs 2026-12-25 r1602-C 实拉 https://docs.dify.ai/en/cloud/use-dify/nodes/code.md；逐串命中 `3 levels (arrays don't count)` / `500` / `blocks file system access and system commands` / `Imports outside that set will fail at execution time`）→ 全文见 `references/knowledge-base.md` §r1602C-5；本行仅留路由。
## r1616B-2 · 长流程日志契约：`needs_input` 要证据、无人值守禁问、进度绑 `graph_revision`（全文见 `references/knowledge-base.md` §r1616B-2，本行仅留路由）
## r1617B-1 · 异步写入先落服务端意图与回执：pending≠失败、取消轮询≠取消写入；首 accept 冻结元数据，恢复只走只读 resume，终止回执无墓碑不 TTL（来源：BuilderIO/agent-native `docs/provider-write-queue.md`，SHA `d390a7faae4f40e4e166a3a3b33573b61317b81b`）
- **★持久意图与幂等身份**：共享队列持久化 caller-scoped intent + receipt，重试沿用同一幂等身份；`enqueueProviderWrite` 的 `metadata` 仅收非秘密、服务器自有数据，随首个接受意图保存并传给执行/对账 handler，重复 enqueue 即使重试上下文变了也保留原 metadata，且 metadata 不进输入幂等；省略传 `undefined`、显式 JSON `null` 仍是 `null`；handler 校验其形状并单独检查当前授权，绝不持久化 provider token 或已解析凭据。结构化幂等比 JSON 对象时忽略属性插入顺序、保留数组顺序。
- **★轮询与恢复边界**：`waitForProviderWriteResult` 用显式 `_providerWrite` 标记识别排队结果（普通 action 结果自带 `progress` 不受影响）；marked 写入开始轮询后，resume 回调可返回 `{progress, result?}`，只有带 result 的 completed receipt 才解析成原 action 结果；永久 access/contract 拒绝仍抛原错。pending progress 可继续给调用方看但不发共享失败通知；一旦 pending error 结束该 waiter，不后台轮询、不自动重放；显式恢复需把先前 progress 经 `_providerWrite` 传入并给只读且有授权的 resume 回调。只有已验证 completed receipt 才刷新已挂载 `useActionMutation` owner 注册的 query；owner 卸载、QueryClient 替换或 session-scope 变更即丢弃注册；owner 销毁/刷新页面后按常规加载 query，未观察到回执的远端完成客户端不知道。
- **★回执保留与完成通知**：终态回执身份、已接受输入与结果当前永久保留，不自动过期/修剪；pending/不确定意图也不自动剪。想加 TTL/压缩必须先有持久 tombstone 同时保住 caller-scoped 去重与显式结果过期语义——删幂等身份会让旧重试重发写，只删结果会让已完成重试读不到。完成效果保留持久通知义务直到 user-scoped action-change marker 保存；bounded worker 重试 marker 投递时不调用 provider handler、不占 provider 容量；发布 `${appId}:provider-write-completed`（source `provider-write-worker`），回执暴露 `notification: "pending"|"published"`；marker 失败保留完成结果、报 typed notification error 并保持 scope 排期，重试可重复 refresh 事件但绝不重放已完成 mutation。
- **判重与提升层**：`enqueueProviderWrite` / `waitForProviderWriteResult` / `_providerWrite` / `provider-write-completed` / `registerProviderWriteAuthorizer` 全库 0；与 r1596A-4（回执 ID 重试）互补（那条是模型工具层，本条是应用写入队列协议）。**提升层**：工具（写入队列/回执）／工作流（恢复不重放）／可复用 Skill（pending 与失败分流）。触发词：provider write queue、enqueueProviderWrite、waitForProviderWriteResult、_providerWrite、completed receipt、terminal receipts、notification pending、provider-write-completed、action-change marker。
