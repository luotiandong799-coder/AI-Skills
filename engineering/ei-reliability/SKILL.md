---
name: ei-reliability
description: 设计可失败长流程的可靠性机制：Saga 补偿、幂等键、断点续跑、有界重试+抖动、死信队列与错误预算燃烧率告警。适用：多步写操作、跨系统调用、崩溃续跑或防雪崩。不适用：任务开跑前 EDG 规划与 CCS 证书（转 execution-intelligence）或单次 bug 排障（转 wb-debug-loop）。
module: EI
modules: EI,VI
version: 3.91.36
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
## r1226C-2 · 容错不是“有备件/会重试”：备件要能检测+改道+给状态（全文见 references/knowledge-base.md）
## r1229A-1 · 凭据解析失败要按 owner 隔离降级，远程执行者的权限要按“每次派发”授（全文见 references/knowledge-base.md）
## r1231C-1 · 排查别回原平台：嵌套步骤透传 + 标准协议导出 + 升级不重建看板（全文见 references/knowledge-base.md）
## r1234A-2 · 回复路径上的记忆步骤“失败不阻塞回复”：每步有超时/降级（全文见 references/knowledge-base.md）
## r1234B-1 · 中断后能否重试看“派发是否真的开始”：只有正面证据才能重放（全文见 references/knowledge-base.md）
## r1234C-2 · 重试要“观察到变化”才有意义：owner 或发布代际未变时只返回可重试错误（全文见 references/knowledge-base.md）
## r1235C-1 · 并行命令共享一份资源额度：起更多不会成倍放大，I/O 按会话分桶（全文见 references/knowledge-base.md）
## r1236B-2 · 重试预算只认“有效租约”：过期/被替换的占用不扣预算（全文见 references/knowledge-base.md）
## r1236C-3 · 连接失败七型分诊：限流只等锁、权限只升 scope（全文见 references/knowledge-base.md）
## r1237C-2 · 工具 schema 的三条硬规则与根级组合子（全文见 references/knowledge-base.md）
## r1240C-2 · 后台会话的持久化边界：进程会死、状态不会，附着/窥视不等于重启（全文见 references/knowledge-base.md）
## r1245C-2 · 定时/自动化运行的“欠账与预算”语义：过期不重放、自删要等投递确认（全文见 references/knowledge-base.md）
## r1247B-2 · 长时任务持久化要一张“存/不存”清单：状态与调度要活下来，计时器与打开的（全文见 references/knowledge-base.md）
## r1247C-2 · 定时任务改“计划类型”要按继承清理与互斥规则办（全文见 references/knowledge-base.md）
## r1263C-2 · 短事务只圈"记账"，文件安装在锁外：安装后重试只结算一次（全文见 references/knowledge-base.md）
## r1263C-3 · 批量落盘先验"原子移动"能力，再按容量预算拆组（全文见 references/knowledge-base.md）
## r1264A-1 · 批次写入是"整批一个事务"：任何一项越界，整批保存 0 项（全文见 references/knowledge-base.md）
## r1265A-1 · 目录快照"整份发布、超限显式失败"：刷新窗口撤回旧行，变更只在下次刷新到达（全文见 references/knowledge-base.md）
## r1267C-2 · 写栅栏用"内容哈希前缀 + revision"双条件：防并发外部编辑（全文见 references/knowledge-base.md）
## r1268B-1 · 启动先"修好存储"再开工，关闭先"停新活、等已受理"再收摊（全文见 references/knowledge-base.md）
## r1268B-2 · 删除权受读者约束：读与保留共享"准入"，先读完再删（全文见 references/knowledge-base.md）
## r1269A-3 · 后台子进程“启动成功”不是存活证明：Windows（全文见 references/knowledge-base.md）
## r1269B-3 · 需要人动手时用专用退出码 + 原样可粘贴命令；“等人”是一种显式状态（全文见 references/knowledge-base.md）
## r1269C-3 · 并行启动可以"先跑后到"，但路径必须先定死（全文见 references/knowledge-base.md）
## r1270C-2 · 平台适配分维护层级，能力按矩阵查而不是假设一致（全文见 references/knowledge-base.md）
## r1272C-2 · 启动自检三件：依赖能力集核对并报“最老可用版本” · 半配置启动即拒（全文见 references/knowledge-base.md）
## r1280B-2 · 状态库升级走"临时库 + 一次原子替换"：WAL、忙等上限、关闭时（全文见 references/knowledge-base.md）
## r1282C-2 · 重试与降级共用一个 deadline：用掉一半就停准入（全文见 references/knowledge-base.md）
## r1286B-1 · 备份一致性（每库各自快照/锚点非数据/空清单非恢复点）（2026-12-13 实拉；全文见 `references/r1286B_备份一致性.md`，内容零丢失；本行仅留路由）
## r1287B-3 · 用 MCP 事件触发自动化：只开一条回调路由，鉴权用订阅级 HMAC（全文见 references/knowledge-base.md）
## r1287C-3 · 排队不是失败：四条"想当然"全错——不能跳过、测试不计额且插队（全文见 references/knowledge-base.md）
## r1288A-2 · 幂等键的三个隐性作用域：归属用户不归属凭据、重试要逐字节一致（全文见 references/knowledge-base.md）
## r1288A-3 · 并发配额只算"生产执行"：手动、子流、错误处理都不占额（全文见 references/knowledge-base.md）
## r1289A-1 · 脱敏的第二道闸是"取回"：不取回 + 取回即审计（全文见 references/knowledge-base.md）
## r1290C-1 · 入口签名验证要"新建默认加严、存量不破坏"，密钥跟工件一起存（全文见 references/knowledge-base.md）
## r1291A-2 · 审计台账只记"谁在何时做了什么、结果码"，不记内容；证据按（全文见 references/knowledge-base.md）
## r1291B-3 · 大响应改走"引用"：队列只传指针、正文落存储、投递完即删（全文见 references/knowledge-base.md）
## r1308C-2 · 证据会过期：改过/重基即失效，失败与中断永远不算通过，没跑的要写明原因（全文见 references/knowledge-base.md）
## r1309A-1 · 重试是两个正交选项，而且必须与"重跑落在哪一版流程"绑定（全文见 references/knowledge-base.md）
## r1309B-2 · 策略时效校验要放进门控的执行体里：审批只证明"审的那一刻"合规（全文见 references/knowledge-base.md）
## r1310A-2 · 评测用例的"通过档位"要挣来：三档策略 + 新用例默认中间档 +（全文见 references/knowledge-base.md）
## r1310B-1 · 交付置信分三级：自动门 / 自用一周的人工门 / 数据门，任何一级不过即（全文见 references/knowledge-base.md）
## r1314B-1 · 升级安全的状态恢复：持久状态必须写"上一版怎么存、这一版怎么接（全文见 references/knowledge-base.md）
## r1315B-2 · 摘要管"变没变"、版本管"要不要重置"：升级来临时靠摘要 carry（全文见 references/knowledge-base.md）
## r1323C-1 · 排期锚点只在"改间隔"时重置；停机只补最新一次；cron（全文见 references/knowledge-base.md）
## §r1378C · 熔断器 Circuit Breaker（EI · 2026-12-16 实拉，≥2 独立域一手，3 独点；全文见 `references/r1378C_熔断器.md`）（3 独点全文见上方 ref，内容零丢失；本行仅留路由）

## §r1381C · 蓝绿部署 Blue-Green Deployment（2026-12-16 实拉，≥2 一手，3 独点；全文见 `references/r1381C_蓝绿部署.md`）

## §r1384C · 流量镜像 / 影子流量：零用户风险预验证（EI · 2026-12-16 实拉，≥2 独立域一手，3 独点；全文见 `references/r1384C_流量镜像.md`）（本行仅留路由，内容零丢失）
## §r1397B-1 · 批量派发的四个天花板与重跑半径（2026-12-17 实拉，Activepieces 一手；全文见 `references/r1397B-1_批量派发.md`）（本行仅留路由，内容零丢失）
## §r1401A-3 · 模型日间波动：方差下限、污染第一因、事故窗口恢复（2026-12-17 实拉，Anthropic 复盘 + Scale AI 一手，3 独点；全文见 `references/r1401A-3_模型日间波动.md`）（本行仅留路由，内容零丢失）
## §r1413B · 负载卸载 Load Shedding（EI · 2026-12-18 实拉，≥5 独立域一手，4 独点；全文见 `references/r1413B_负载卸载.md`）（本行仅留路由，内容零丢失）
## §r1457C · 公平队列调度：WFQ/GPS 虚拟完成时刻 vs DRR 赤字轮询（全文见 references/knowledge-base.md）
## r1489C · 死信队列 DLQ：毒消息隔离、诊断与重放（EI · 2026-12-20 实拉，AWS SQS/Azure+Redisson+Vetora+AWSLabs+MichaelSam ≥5 独立域一手；全文 `references/r1489C_死信队列DLQ.md`）（本行仅留路由，内容零丢失）
## r1505A-2 · 状态库升级四不：不降级、不自作主张重放、迁移单一所有者带回执、恢复不在原地（来源：docs.openclaw.ai `/start/why-openclaw/versioned-state-guarded-upgrades`（2,534 字符，2026-12-21 r1505A 实拉）；逐串命中 `Schema carry a two-place version contract; a build refuses to open a database newer than itself`（原文 `Schemas carry a two-place version contract; a build refuses to open a database newer than itself`） / `openclaw update refuses targets whose declared schema support is older than your on-disk databases` / `openclaw doctor --fix is the single owner of file-to-SQLite migrations and records a receipt for each one` / `Whole-archive verification does not bind ordinary file payloads to content hashes; restore never happens in place` / `Restart recovery sends one ordinary resume input per running root session after graceful shutdown; crashes deliberately resume nothing, and a crash-loop breaker keeps the control plane reachable while suppressing channel autostart` / `missing or inconsistent registry data is an error, never a fallback to latest`）（全文见 references/knowledge-base.md §r1505A-2，本行仅留路由）

## r1571C-2 · 密钥状态要枚举成"故障态 → 动作"，且本地能力不该被远程故障拖死（全文见 `references/knowledge-base.md` §r1571C-2，本行仅留路径）
## r1572C-3 · 定时任务的三态历史与"只回捞真错过"（来源：docs.openclaw.ai `releases/2026.8.1/automations-and-scheduling`，4,525 词，2026-12-24 r1572C 一手实拉）→ 全文见 `references/knowledge-base.md` §r1572C-3。要点：运行历史分**跑了没/送达没/完成没**三态；catch-up **只回捞无终态**的（真错过的时间点、排队项、改期提醒、中断的一次性任务），有持久终态不重放、退役任务不复活；时区三规则（永不发生→跳过、重复→取第一次、显式 offset 重启后仍守）；循环/一次性/手动/补跑/退出任务/脚本**共用一个容量池**，强制运行不把循环任务拽离自然日程；连接工具权限＝创建时快照＋每次运行按当前策略复核。**提升层**：工作流（调度与补跑）／可复用 Skill（无终态才回捞）。触发词：三态历史、catch-up 准入、DST 三规则、容量共池、权限快照复核。
## r1573C-3 · 策略变更与在飞工作冲突要"明确拒绝"，不要挂住（全文见 `references/knowledge-base.md` §r1573C-3，本行仅留路径）
## §r1574C-4 · 停机"失败"多半是宽限算错：按剩余清理预算结算，进程身份按（全文见 references/knowledge-base.md）
## r1579A-2 · 在线备份报错先分"文件在变"与"库已坏"：抖动等安静再试，上限三次（全文见 references/knowledge-base.md）
## r1616B-2 · 长流程日志契约：`needs_input` 要证据、无人值守禁问、进度绑 `graph_revision`（全文见 `references/knowledge-base.md` §r1616B-2，本行仅留路由）
## r1617B-1 · 异步写入先落服务端意图与回执：pending≠失败、取消轮询≠取消写入（全文见 references/knowledge-base.md）
## r1618B-1 · Runner 恢复测量：connected≠ready≠recovered（全文见 references/knowledge-base.md）
