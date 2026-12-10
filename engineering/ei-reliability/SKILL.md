---
name: ei-reliability
description: 执行可靠性工程（Execution Intelligence · Reliability）。当任务涉及长流程、多步骤、可失败/可重试的写操作、跨系统动作、需要崩溃续跑或补偿回滚时调用。提供 Saga 编排、补偿事务、幂等键、断点续跑（持久化步骤状态）、有界重试+抖动、死信队列、超时。与 execution_intelligence.py 互补：本技能管"失败后怎么不丢状态、能续、能回"，EI 管"规划/门禁/证书"。；错误预算与多窗口多燃烧率告警（燃烧率=错误率÷(1−SLO)·BR=1 恰好耗尽·阈值=budget share×窗口÷告警窗·2%×720h÷1h=14.4·长短窗 AND 且短窗=长窗1/12·Page 14.4×/6× Ticket 1×·分母须对齐 SLI·四性 precision/recall/detection/reset）
module: EI
modules: EI,VI
version: 3.50.0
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

## r1216B-2 · 外置密钥是“引用”不是“搬家”：只在凭据字段解析、vault 默认全局、三处最小权限（来源：blog.n8n.io《The key in the screenshot: one pasted credential, one very long week》2026-12-09，39,240B / 11,377 字，2026-12-10 r1216B 本轮实拉；逐串命中 `The key was sitting in the HTTP Request node's header, in plain text, so it went into the export` / `One key was copied into four workflows` / `Secrets resolve only in credential fields, not in other node fields, and values must be plain text` / `a vault is global by default, so credentials across the instance can reference it` / `only credentials in that project can reference its secrets` / `The identity n8n uses to read your vault should only see the secrets it needs` / `Per-vault scoping needs the IAM User option, because vaults set to Auto Detect share one identity` / `Custom project roles separate two permissions. Secrets vaults controls who can manage vaults, and Secrets controls who can use secrets` / `The moment a key is shared between workflows, projects, or people, someone has to decide where it lives and who can use it`）

- **泄露点在“值住在哪”，不在“谁不小心”**：key 被直接敲进 HTTP Request 节点 header，导出工作流就把明文 key 一起导出；同一 key 复制进四条工作流，轮换要逐条翻；还是 admin 权限 key；任何能打开工作流的人都能读到。→ 判据：先问“这个值现在住在哪、谁能打开它”，再谈员工意识。
- **第一层：vault + 凭据字段里的引用**：值放外部 vault（AWS Secrets Manager / Azure Key Vault / Google Secret Manager / HashiCorp Vault），凭据 value 字段写 `{{ $secrets.finance.invoices_api_key }}`；导出件里只剩凭据名，不含 key。原文明确 `Secrets resolve only in credential fields, not in other node fields, and values must be plain text`——引用放在 node header/body 不解析，这正好逼你把值搬进 credential。→ 判据：导出件应只出现 credential 名称；出现 `$secrets` 之外的明文即失败。
- **第二层：vault 默认是全局的，必须显式收窄到项目**：默认任何项目的凭据都能引用该 vault 的 secret；Share→Scope=Project 后，只有该项目里的凭据能引用（v2.11.0+）。项目角色要显式打开 external secrets（v2.13.0+）：project editor 可用，project admin 才可建改删 vault。→ 判据：“放进 vault”只解决“值不在工作流里”，没解决“谁能用”；默认全局是第二个洞。
- **第三层：最小权限要同时落在三处**：① 供应商侧 key 只给最小 scope（如只读 invoices）；② n8n 读 vault 的身份只能看见它需要的 secrets（AWS 要按 vault 收窄就得用 IAM User，Auto Detect 会让多个 vault 共用同一身份）；③ 人这边用自定义项目角色把 `Secrets vaults`（管 vault）与 `Secrets`（用 secret，靠 List 勾选）拆开——多数 editor 只给后者，不给前者。→ 判据：只做一层最小权限，泄露后仍能横向扩散。
- **迁移顺序不能反**：先按最小 scope 建 secret → 加 vault → 凭据填引用 → 可选项目 scope → 从工作流里删掉旧值 → 再轮换旧 key。先把旧 key 轮换掉、旧值还留在工作流里，等于换了锁没拆旧门。→ 判据：“删旧值”必须发生在“轮换旧 key”之前。
- **何时才值得上**：自己一个人、少量工作流、key 没人共享，内置凭据够用；一旦 key 被多条工作流、多个项目或多人共享，就必须决定它住哪、谁能用。第一步先把最敏感的 key 搬进 vault，再收项目 scope，再收紧角色。→ 判据：共享是触发器，不是规模；等泄露后再搬，成本是“一周清理”。
- **与既有凭据条目的分工**：已有条目管“API key 不进 traces/export”“凭据只写不读”“代理值/身份键不可变”；本条补外置 vault 的引用只解析于凭据字段、vault 默认全局与项目 scope、三处最小权限（key/身份/人）、删旧值先于轮换、共享即迁移阈值。重叠约 45%，独有增量 >55%。
- **提升层**：工具（vault 与项目 scope）/ 工作流（迁移顺序与轮换）/ 可复用 Skill（密钥共享检查单）。触发词：external secrets、$secrets、credential field only、vault global by default、project-scoped vault、IAM User vs Auto Detect、Secrets vaults vs Secrets、delete old value before rotate。

## r1219C · 错误预算与多窗口燃烧率：告警按「预算烧得多快」，不按「错误率过了哪条线」（EI · 2026-12-10 实拉，≥2 独立域一手交叉，3 独点；全文见 `references/r1219C_错误预算与多窗口燃烧率告警.md`）
- **★燃烧率定义与阈值推导，14.4 不是魔法数**：`burn rate = error rate ÷ (1 − SLO)`；BR=1 恰好在窗口末耗尽预算，14.4 表示 30 天预算约 2 天烧完。阈值来自 `budget share × SLO window ÷ alert window`——`0.02 × 720h ÷ 1h = 14.4`（Google SRE Workbook 第 5 章，sreference 逐字）。→ 判据：换 SLO 周期/窗口必须重算阈值，照抄 14.4 是错的（28 天窗口为 13.44/5.6/0.93）。
- **★长短窗 AND，短窗=长窗 1/12，四性全优**：长窗回答「这次消耗值得叫醒人吗」（显著性），短窗回答「现在还在发生吗」（快速复位）；两窗必须同时越阈。Workbook 起始值：Page 1h+5min @14.4×（2% 月预算）/ 6h+30min @6×（5%），Ticket 3d+6h @1×（10%）。四性=precision/recall/detection time/reset time——单一阈值告警 precision 差或 reset 慢，加 `for:` 会连严重故障一起延迟。→ 判据：告警配置要写明长窗、短窗、燃烧率与预算占比四元组。
- **★分母对齐 SLI，低流量单独处理**：sre.wang 逐字——若 SLO 只看付款完成率，就不能拿所有 HTTP 请求做分母（健康检查的海量成功会稀释付款失败；网关重试会放大计数）；数据延迟/缺口不能把「没观测到」记成零错误。10 req/h 时单次失败即 10% → 合成流量/合并 SLO/加长窗口/设最少事件数。→ 报四件：SLI 好事件与总事件定义、可观测范围、预算换算、阈值随流量的修正。与 §负载丢弃/§重试预算分工：那些控容量，本条控「何时叫人」。
- 来源：SREference《Multiwindow, multi-burn-rate alerting》全文（四性/公式/阈值表/28 天变体）；sre.wang《可靠性度量不是堆指标》多窗口燃烧率段（14.4 推导）；vedgupta《SLOs and error budgets》交互推演（预算消耗/告警时间线）；RousselTM《Alerting on error budget burn rate》PromQL 与低流量。均 2026-12-10 逐字。

> 学习轮/来源条目共 287 节，原文已整段下沉 `references/knowledge-base.md`（按 `rXXXX` 或关键词检索）；正文只保留常驻操作手册。

## r1222C-2 · 自愈的边界：只提案不发布，只修它验过的（来源：n8n《Introducing Self-healing workflows》`https://blog.n8n.io/introducing-self-healing-workflows/`，2026-12-01，2026-12-10 r1222C 实拉；逐串命中 `when a covered workflow fails in production` / `Nothing is published until someone reviews it and says yes` / `A change that makes an error go away isn't the same as one that makes the workflow do the right thing` / `doesn't create or change credentials or data tables` / `a check that couldn't use real credentials isn't proof`）

- **★只对“已发布工作流的生产失败”启动调查**：手动测试运行与 evaluations 不触发；调查读错误与执行数据，推断可能原因、起草改动、在能验的地方先验，最后把“失败什么/查到什么/想改什么/验了什么”放进复核收件箱。→ 判据：**测试环境的失败不该自动改生产**；触发面按“已发布 + 生产执行 + 失败”三重限定。
- **★自愈只提案，发布权留在人**：复核后可 Apply and publish、打开编辑器继续改（保存到最新版但不发布）、或丢弃；多个 workflow 同一项目可合并复核。→ 判据：**“谁改的、改了什么、是否真修好”三问必须在复核页答清**；自动发布再好的补丁也会破坏责任链。
- **★“错误消失”不等于“做对了”**：官方明确 `A change that makes an error go away isn't the same as one that makes the workflow do the right thing`；复核要显示哪些验证做了、哪些没做。→ 判据：**只验证不报错、不验证业务结果，就是把静默错误洗白**。
- **★能力边界写死，越界就停**：不创建/修改凭据与数据表；需要新凭据时提示并停下；无法用真实凭据的检查不算生产验证；只修同一项目内，开 “Include sub-workflows” 才能提子工作流，跨项目不修。→ 判据：**自愈系统的权限边界要比修复能力窄**；越界修复比不修更危险。
- **★复核结果分三态，失败也要给“排除了什么”**：Fix ready（有 diff 可审）/ Needs attention（缺凭据或需人决策）/ Could not fix（说明试过什么、排除了什么）。→ 判据：**修不了也要留下排除路径**，否则下一班人仍从零开始。
- **与既有自愈条目的分工**：`wb-context-compressor` 有自愈编排/恢复预算/验证器；本条补**生产事故自愈的触发面、提案-复核-发布三段权限、凭据与项目边界、三态复核**，重叠约 55%，独有增量 >45%。→ **提升层**：工作流（事故自愈权限链）/ 工具（复核 diff 与验证披露）/ 可复用 Skill（自愈上线检查单）。触发词：self-healing workflows、failed production execution only、review before publish、diff review、fix ready / needs attention / could not fix、no credential changes、project boundary。
