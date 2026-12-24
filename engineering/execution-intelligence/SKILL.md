---
name: execution-intelligence
description: 执行智能主动调用治理规范（方案 A）。当任务属于多步骤/依赖/批量改动/部署/条件分支/验收类，或需要明确风险边界与执行证明时，按本规范主动调用 _tools/execution_intelligence.py 做 EDG 规划、Guard 判定、GDR 复用与 CCS 验收。不注册 Hook、不接管宿主工具调用、不改模型路由/权限。契约测试、contract testing、Pact、consumer driven contract、消费者驱动契约、provider verification、Pact Broker、can-i-deploy、provider states、contract by example。Property-based testing、property testing、QuickCheck、基于属性测试、generator、shrink、收缩反例、不变式、invariant、耐久三档、节点重放、心跳超时、interrupt 单次语义、outbox 交接
module: EI
modules: EI
version: 1.11.40
---

# execution-intelligence · 执行智能主动调用治理规范（方案 A）
> 采用方案 A：**被动架构下 Agent 主动调用**。不注册 Hook、不接管宿主工具调用链、不改模型路由/权限/现有工作流。
> 依托工具：`D:\腾讯AI\skills\_tools\execution_intelligence.py`（EDG / GDR / CCS，纯标准库，已自测 8/8 + 验收对照通过）。
> 本文件是"何时调、怎么调、安全边界"的治理约定，不是工具本身。

## 一、定位
execution_intelligence.py 不是每次对话必跑的工具，而是**复杂 / 确定性 / 多步骤 / 高风险**任务的规划与验证组件。它只做"已确定动作的保存、校验、复用与记账"，不代宿主跳过模型回调——真正的跳过由宿主按 `plan` 输出执行。

### 本质：执行治理层，不是又一个 AI 助手
EI 不负责替代大模型思考，也不负责生成答案；它帮助 Agent 在执行复杂任务时做到：**先规划、再执行、控制风险、减少重复、最后验收**。
四大模块对应职责：

| 模块 | 作用 | 通俗理解 |
|---|---|---|
| EDG | 执行依赖图编译 | 把复杂任务拆成有先后关系的步骤 |
| Guard | 条件与风险判断 | 判断当前步骤能不能执行 |
| GDR | 执行复用判定 | 判断以前做过的工作能不能复用 |
| CCS | 执行证书 | 检查任务是否真正完成，留下验收依据 |

与 Agent / Skill / Hook 的关系（各司其职，不越位）：

| 技术 | 核心职责 |
|---|---|
| 大模型 | 思考、理解、决策 |
| Agent | 调度工具、执行任务 |
| Skill | 提供专业知识和操作能力 |
| Hook | 在特定执行节点自动触发逻辑 |
| EI | 管理执行计划、约束、复用和验收 |

一句话总结：**EI 不负责告诉 AI 应该想什么，而是负责让 AI 把决定要做的事情，有计划、有约束、可追踪、可验收地完成。**

### 三个必须守住的边界

1. EI 不会让模型本身变得更聪明——它只治理"执行过程"，不改造"思考质量"。
2. EI 不会自动提高所有任务的回答质量——仅对多步骤 / 确定性 / 高风险 / 需验收类任务有收益。
3. EI 若规划逻辑不准确，反而可能增加执行成本——故坚持"先审计、后设计、再实施、最后验证"；GDR 仅在条件全满足时复用，不确定一律交回 LLM 重新判断。

## 二、触发条件（应主动评估并优先调用）
满足任一即启用：

1. 多步骤、存在依赖关系的复杂任务。
2. 多个 Skill / 工具需要协同执行的任务。
3. 涉及文件批量修改、代码部署、配置变更的任务。
4. 存在明确条件分支、执行约束或失败回退要求的任务。
5. 自动化工作流及需要结果验收的重要任务。
6. 需要明确风险边界和执行证明（证书）的任务。

**默认不调用**：普通问答 / 翻译润色改写 / 简单资料查询 / 纯创意讨论 / 调用成本明显高于收益的简单操作。

## 三、执行流程
1. 判断任务是否符合触发条件。
2. 检查 EDG 规划输入（spec）与事实数据（facts）是否完整。
3. 调用工具：`compile` → `plan` →（执行后）`certify` → `stats`。
4. 读取并核对 `plan` 的 Guard / GDR 结果（reuse / already_done / needs_llm / confirm_required / blocked）。
5. 按结果制定执行策略：**reuse/already_done 才可跳过模型重判**；needs_llm 必须交回 LLM；confirm_required 须先取得用户确认；blocked 不得执行。
6. 执行任务，**禁止把规划结果等同实际完成**。
7. 完成后验证真实结果（证据），不得伪造成功。
8. 对适用步骤生成 / 校验 CCS 证书（**无真实 evidence 默认拒发**）。
9. 工具不可用时，回退到 WB 原有执行流程并明确说明。

## 四、调用接口（工具路径固定）
```bash
cd "D:/腾讯AI/skills/_tools"
python execution_intelligence.py schema                                       # 查看 spec/facts 结构约定
python execution_intelligence.py compile <spec.json> <edg.json>               # 结构/权限/参数三重校验 -> EDG
python execution_intelligence.py plan   <edg.json> <facts.json>              # GDR 五态判定
python execution_intelligence.py guard  <edg.json> <facts.json> <step_id>    # 单条 Guard 求值
python execution_intelligence.py certify <edg.json> <facts.json> --ledger <certs.jsonl>   # 签发证书（需证据）
python execution_intelligence.py run    <edg.json> <facts.json> [--apply] [--write-facts out.json]  # 保守执行器，默认 dry-run
python execution_intelligence.py stats  <certs.jsonl>                        # 账本聚合
python execution_intelligence.py selftest                                  # 8 组内置用例
```

返回约定：成功返回 JSON + 退出码 0；编译/文件/参数错误返回 `{"ok":false,...}` + 退出码 2。

## 五、安全边界（硬性）

- 不绕过 WB 原有权限与安全机制；不擅自注册 Hook；不擅自改模型路由。
- 规划工具不得自动执行未授权操作；高风险步（risk=high）未确认绝不执行（见 E6 验证：deploy 高风险步 `--apply` 仍不执行）。
- 缺失事实不得当成已验证事实；facts 中 `evidence` 字段必须来自真实执行，否则证书拒发。
- 工具不可用时回退原有流程并说明。

## 六、试运行记录（2~4 周）

每次调用记录：调用次数与原因、EDG 规划有效性、Guard 判断准确性、GDR 复用效果、CCS 验收情况、额外耗时、误/漏调用与失败。试运行结束后形成评估报告，再决定是否进入 Hook 灰度。

## 七、诚实边界（工具侧，不得宣称已解决）

1. 不代宿主跳过模型回调：`plan` 只输出"该步是否需要模型重新判断"。
2. `tokens_saved_estimate` 为估算口径（默认 1200 输入 + 300 输出/次），非实测。
3. 未实现 RSI（自动改提示/Guard/配置）：缺独立验证集与回滚通道，按规范 P2/P3 暂缓。
4. Guard 表达式仅支持比较与布尔组合，不支持函数调用；未知字段返回 unknown 而非 false。
5. **已知限制（待修复，本轮不重构）**：`run --apply` 执行子进程时，若子进程输出含非 UTF-8 字节（如 GBK 路径），后台读线程会抛 `UnicodeDecodeError`，导致 evidence 截断；默认 dry-run 不受影响。修复需改 `run_steps` 的 subprocess 编码处理，留待后续轮次。

## 八、停用 / 回滚

- 停用：不再在触发任务中调用即可，零副作用（工具不被任何 Hook/自动化引用）。
- 卸载：删除本 SKILL.md 及 `D:\腾讯AI\skills\_tools\execution_intelligence.py` + 其 `_acceptance_ei_*` 验收件；未改动任何既有工具、规则、模型配置或插件权限。

## 九、契约式执行：Guard 的最小完备集与责任归属（2026-11-08 实拉，r715A）

> 方法论实拉：CMU SEI《API Security through Contract-Driven Programming》（2024-03-18，WebFetch 一手全文逐字）+ llm-coding.github.io/Semantic-Anchors·Design By Contract + 中文维基《契约式设计》+ sagecode.org Eiffel 教程，共 4 独立域交叉。与 §三 Guard 判定分工：§三管「五态结果怎么读」，本节管「断言该写哪三类、失败算谁的」。

- **r715A-1 契约三问＝执行规格的最小完备集**：每步（每次调用）须同时答 ① **expect** 前置条件（运行前必须为真）② **guarantee** 后置条件（运行后必须为真）③ **maintain** 不变式（无论怎么变换都不许变）——SEI 逐字 `What does the contract expect? / What does the contract guarantee? / What does the contract maintain?`（Hoare triple 三问）。且**每条断言只有一个责任方**：前置违反＝调用方（client）的 bug，后置或不变式违反＝实现方（supplier）的 bug；SEI 原文 `A caller or consumer that uses an API function whose preconditions are not met is not entitled to the postconditions`。⇒ 落地到本技能：EDG 每步 Guard 不只写「能不能跑」，要写明三类断言；CCS 拒发证书时按责任方分类（输入不合规 / 输出没达标 / 状态被破坏），而非一律「未完成」。**不双方重复防御性检查**（Semantic Anchors 逐字 `No defensive double-checking on both sides`）：内部可信接缝由调用方保证前置即可，供应商不必再校验被自己前置排除的状态。
- **r715A-2 契约继承三不可违 + 边界张力**：复用/替换既有步骤（子类型、新实现、换工具）时，SEI 逐字 `Preconditions cannot be strengthened` / `Postconditions cannot be weakened` / `Invariants cannot be weakened`——实现不得收窄可接受输入、不得放大输出范围、不得改变不变式（`pop()` 不许新增「栈至少 5 个元素」的前置；`size` 永不为负）。这是 Liskov 替换原则的契约级表述。安全反例：OWASP 2023 API 头号风险 **BOLA** 即「实现未履行前置条件」（请求须携带对**该特定对象**有效的授权 token）⇒ 安全缺陷可归约为契约违约。与 **Postel 定律**按边界分工：DbC 对**可信内部模块缝**严格、违约 fail hard；Postel 对**不可信外部输入**宽松；混用会把无效状态放进内部。⇒ 判据：换实现先验这三条，别只看「接口签名没变」。
- **r715A-3 机检天花板：不是每条契约都能自动生成断言**：OpenAPI 能表达前置（输入域、security scheme）与后置（返回码 + schema），**无法表达不变式**——SEI 逐字 `there is, however, no way to document outside of a text description what an endpoint may or may not change in terms of state`（REST 的 GET 幂等只能写文字）。RESTler / Dredd 从 OpenAPI 自动生成测试用例、JML 编译器把 Javadoc 转成运行时断言，前提都是契约**机器可读**。⇒ 验收设计必须把「能自动生成的断言」与「只能人工复核的文字约定」分开列；文档里写了一句「幂等」不等于已验收，CCS 对后者只能标「需人工」，不得据文字描述签 PASS。

**提升层**：工作流（执行规格与验收判定）+ 可复用 Skill。触发词：契约三问、expect/guarantee/maintain、责任归属、前置不可加强、后置不可削弱、不变式、BOLA、Postel 边界、OpenAPI 不表达不变式、fail hard、断言自动生成。

**判非（本轮独立实拉 5 域，登记不落地）**：progressive delivery 线（`sre.google/workbook/canarying-releases/` / `alerting-on-slos/` 的 canary 受控实验、error budget、multi-window multi-burn-rate、time confounding；Argo Rollouts `AnalysisTemplate` 自动 abort；`DrHazemAli/enterprise-system-design` change class CH0–CH4 + gate invariants I1–I10；techsensedev GKE SRE pipeline；kubo.hexabase 5% 流量×20% 错误率→整体 1%）已逐域取证，但 `engineering/wb-release-maintain` 现存 canary 概念 4 处，且该线属发布运维而非 EI 契约语义 ⇒ 按 rules/07 去重铁律判非换道，留候选池，不冒充本轮独点。

## 十、来源（2026-11-08 r715A 实拉）

- `resources.sei.cmu.edu/blog/api-security-through-contract-driven-programming/`（CMU SEI，2024-03-18，WebFetch 一手全文逐字：Hoare 三问、三不可违、BOLA、OpenAPI 不表达不变式、RESTler/Dredd/JML）
- `llm-coding.github.io/Semantic-Anchors/anchor/design-by-contract`（DbC 语义锚：责任归属、契约继承与 LSP、Postel 边界张力、No defensive double-checking）
- `hackcn.de/zh-cn/契约式设计`（中文维基：契约三问、供应商不校验前置、fail hard、发布版可移除断言）
- `sagecode.org/roadmap/pgp/eiffel/`（Eiffel require/ensure/invariant 语法与继承规则）

## 十一、写操作的三态结果、对账先于重试、不可撤销边界（2026-11-11 r734C 实拉，五独立域交叉）

> 与 §九（契约三问／责任归属／LSP／机检天花板）分工：§九是**静态契约断言**（expect / guarantee / maintain）；本节是**失败语义与恢复协议**——调用返回后到底发生了什么、谁有权决定重试、补偿的边界在哪。EDG 每步 Guard 与 CCS 证书据此扩展，不改动 `_tools/execution_intelligence.py` 现有接口。

- **r734C-1 ★写结果必须三态，超时是「未知」不是「失败」；未知态禁止让模型重新生成调用**：vdf.ai《Transaction-Safe AI Agents》(2026-08-17) 逐字 "Separate three write outcomes: **confirmed success** ... **confirmed rejection** ... **unknown outcome**: the caller cannot establish whether the target committed"；"Connection reset, timeout, worker crash, and lost acknowledgement usually belong in the third category. The orchestrator should **preserve the same operation identity** and query or retry according to the tool contract. **It must not ask the model to regenerate the call: regeneration can change parameters and turn one ambiguous operation into a new one**"；reazromen.com 逐字 "**A timeout is an ambiguity boundary** — After a timeout, the caller does not know whether the remote operation happened"；hyperacademia 逐字 "Unknown is **not a temporary synonym for failure**"。判据：① EDG 步骤状态除成功／失败外须有 `OUTCOME_UNKNOWN`／`RECONCILING`／`MANUAL_REVIEW` 三分支，CCS 不得据超时签 FAIL 并触发重发；② 未知态下保持同一 operation identity 去查或按契约重放，**禁止模型自行重写参数重试**——那会把一个歧义操作变成第二个业务意图；③ 与 §九「前置违反归调用方」互补：三态说的是「结果不可判定」，不是「断言被违反」，两者不能混为一条 Guard。

- **r734C-2 ★重试权在对账者不在执行器；「查无此对象」是弱证据**：developers.dev《Ambiguous Timeouts in Consequential API Calls》逐字 "**Notice what is missing: there is no retry loop in the executor. Retrying is a decision made by the reconciler, with knowledge of the target's contract, not a reflex of the sender**"；"**A lookup that finds nothing is weak evidence.** Several explanations coexist: the request never arrived, it arrived and is still executing, it committed but the read path lags behind, or it was rejected"；转 `FAILED_TERMINAL` 须三条同时成立（目标有 read-after-write 语义或已过文档化传播上限；操作已过 deadline 且能 cancel／fence 迟到请求；同键重放不可用或返回文档化的「无副作用」确定错误），否则 "keep the state UNKNOWN and keep the reconciliation task alive, or escalate. **An unresolved operation sitting visibly in a queue with an owner is a healthier outcome than a guess**"；同篇给出四类目标能力表（A 幂等键 + 留存窗口内可重放／B 按自有引用查询／C 目标侧 If-Match 条件变更／D 全无 → "**Do not auto-retry**"）；并明写 "If you also run saga-style multi-step workflows, **the UNKNOWN state becomes an explicit branch in the saga, handled before any compensation is issued**"。判据：① EDG 每步 Guard 标注该目标属于 A/B/C/D 哪一类，未标注按最弱档 D 处理；② 补偿必须在未知态收敛之后，先补偿未确认的操作是独立事故源；③ reazromen 逐字 "Retries are for transient failures, **not uncertainty**"（亦见 GitHub jpcaparas 分布式韧性表）——重试资格由结果可判定性决定，不由错误码或重试次数决定。

- **r734C-3 ★契约要写 effect class 与 point of no return；补偿不是回滚，验收断言业务后果**：vdf.ai 契约字段表逐字 `Effect class | Read, reversible, compensable, or irreversible`、`Success receipt | Stable target ID, version, timestamp, and effect`、`Status lookup | How an ambiguous outcome is reconciled`、`Compensation | Action, required inputs, approval, and deadline`、`Point of no return | Stage after which automatic reversal is unsafe`；"**A sent message cannot be unsent**; its compensation may be a correction or human follow-up"；FAQ 逐字 "Compensation is **a new, domain-specific action** ... It **does not erase history, may not restore the exact original state, and can itself fail**"；"Put irreversible legal, physical, or financial actions **last**, behind deterministic checks and required human approval"；验收逐字 "**Assert business outcomes—one case, one message, one reservation—not merely successful HTTP responses**"；幂等键按业务意图生成而非载荷——"**Do not derive the key solely from the payload.** Two legitimate orders may have identical parameters"、"**Retention must exceed the maximum replay window.** A key that expires after an hour cannot protect yesterday's restored workflow"（reazromen 逐字 "**The idempotency window is part of the contract**"）。判据：① CCS 证书除「调用成功」外须记 success receipt 与 effect class，HTTP 200 不构成业务完成证明；② 不可逆动作排在流程最后并前置确定性检查 + 人工审批；③ 故障注入点须覆盖 dispatch 后／目标 commit 后／receipt 入库前／补偿中途，并测「同键不同参数」「留存过期后重放」；④ 与 `engineering/ei-reliability` 的 Saga 骨架分工：那边管「失败后不丢状态、能续能回」，本节管「结果三态、对账资格、补偿不是撤销」。

**提升层**：工作流（执行台账与恢复协议）+ 可复用 Skill。触发词：OUTCOME_UNKNOWN、ambiguity boundary、confirmed rejection、reconcile before retry、no retry loop in the executor、weak evidence、四类目标能力、If-Match、effect class、irreversible、point of no return、success receipt、sent message cannot be unsent、assert business outcomes、idempotency window、retention exceed replay window。

**判非（本轮独立机检，登记不落地）**：`ambiguity boundary`／`weak evidence`／`Assert business outcomes`／`no retry loop`／`durable operation`／`effect class`／`retention window`／`point of no return`／`cannot be unsent`／`Diebold-Mariano` 全库 SKILL.md **0 命中**；`OUTCOME_UNKNOWN` 2 命中与 `unknown outcome` 1 命中位于豆包自留地 `engineering/wb-execute-discipline`（r726A 语义为「恢复续跑时哪些动作需先检查」）与 `system/browser-skill`／`bsk-drive-logged-in-browser`（`borrow_outcome_unknown` 为浏览器标签借用结果枚举），**均无三态契约／对账资格／effect class／补偿边界**；`reconcil` 6 命中、`idempotency key` 2 命中、`retry budget` 1 命中同样集中在豆包自留地，语义为幂等键造法、重试预算、checkpoint 续跑与定时任务 owner 回收 ⇒ 按去重铁律取「优＝加厚现有」，本轮落 `engineering/execution-intelligence` 且 **WB 0 落地** `wb-execute-discipline` / `wb-context-compressor`；`engineering/ei-reliability` 既有 Saga／补偿／幂等／超时骨架不重立论，本节只补失败语义层。

### 2026-11-11 r734C 增补来源（逐字核验，五独立域交叉）

- `vdf.ai/blog/transaction-safe-ai-agents-idempotency-compensation`（VDF AI，2026-08-17，WebFetch 200 全文逐字：三态定义、durable operation ID 作用域与留存、契约字段表七行、PLANNED→COMMITTED + OUTCOME_UNKNOWN/RECONCILING/MANUAL_REVIEW 状态机、"A sent message cannot be unsent"、"Assert business outcomes"、补偿非回滚 FAQ、故障注入清单；页面含产品导流，立场如实登记，结论一律与 developers.dev / reazromen 交叉后采纳）
- `www.developers.dev/tech-talk/ambiguous-timeouts-in-consequential-api-calls-a-reconcile-before-retry-design-for-tech-leads.html`（WebFetch 200 全文逐字："no retry loop in the executor"、四类目标能力表 A–D、not found 弱证据与三条 FAILED_TERMINAL 前置、UNKNOWN 作为 saga 显式分支先于补偿、"An unresolved operation sitting visibly in a queue with an owner is a healthier outcome than a guess"）
- `learn.reazromen.com/posts/open-systems-145-timeouts-retries-backoff-and-idempotency.html`（2026-10-07，WebFetch 200 全文逐字："A timeout is an ambiguity boundary"、"Retry only errors that can plausibly recover"、"retry budgets limit amplification"、"Deadlines should be end-to-end"、"**The idempotency window is part of the contract**"、"Retries are safe only when failure ambiguity, deadlines, and operation identity are designed together"）
- `hyperacademia.org/hm/.../effect-reconciliation-compensation-contracts`（WebSearch 快照逐字：intent_id / attempt_id / effect_id / compensation_id 四身份、"Unknown is not a temporary synonym for failure"、While unknown「fence new effects、stop automatic semantic replanning」、Stripe 24h key pruning 为产品特定语义非通用定义）
- `github.com/jpcaparas/skills/blob/main/skills/engineering/maintainable-code/references/distributed-systems.md`（WebSearch 快照逐字："**Retries are for transient failures, not uncertainty**"、"Email sent -> cannot unsend"、幂等键留存须超过 retry + provider uncertainty window、超时分层）· `RFC 9110` / `AWS Builders' Library: Making retries safe with idempotent APIs` / `Microsoft compensating-transaction pattern` 为 vdf.ai 所列一手参考链，本轮未逐篇直读，仅登记不冒充

## 十二、租约正确性：锁到期不等于旧持有者停手，fencing token 把安全落到资源侧（2026-11-19 r773B 实拉）

> 来源（≥2 独立域一手）：`martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html`（Kleppmann 原文，2016-02-08，WebFetch 200 全文逐字）；`primitives.pub/distributed-systems/monographs/fencing-tokens`（独立一手专著，含 resource-server 校验伪码）；`unseel.com/cs/fencing-tokens.html`（独立一手，token 33/34 时序与 ZooKeeper/etcd/Chubby 实例）；`hivebook.wiki/wiki/redis-distributed-locks-redlock-pitfalls-gc-pauses-clock-skew-fencing`（Redlock 反面与 fencing 判据）。> 分工：§十一管「结果三态 / 谁有权重试 / 补偿不是撤销」——那是**调用结果语义**；本节管「同一时刻谁有权写、旧持有者醒来后资源凭什么拒绝」——那是**互斥与资源侧准入**。§r749B deadline 管时间预算，本节管 lease 到期后的僵尸写，三者正交。

- **r773B-1 ★租约到期解决可用性、不解决旧持有者：GC 暂停/网络延迟让两个客户端「同时持锁」**：Kleppmann 逐字「if the GC pause lasts longer than the lease expiry period, and the client doesn't realise that it has expired, **it may go ahead and make some unsafe change**」「**You cannot fix this problem by inserting a check on the lock expiry just before writing back to storage** ... GC can pause a running thread at *any point*, including the point that is maximally inconvenient for you (**between the last check and the write operation**)」；网络面逐字「in a famous incident at GitHub, packets were delayed in the network for approximately **90 seconds**」⇒ 判据：① 别把「写前再查一次锁是否过期」当护栏——检查与写入之间永远有可暂停的缝隙；② 进程暂停来源不止 GC（缺页、EBS 同步网络请求、CPU 争抢、SIGSTOP），语言无 GC 不等于免疫；③ 锁只减少重复劳动（efficiency，重复无害）与锁保护不变量（correctness，重复即损坏状态）是两种用途，Kleppmann 逐字「you need to be very clear about which one of the two you are dealing with」——只有后者需要 fencing，前者单节点锁 + 明确记录「锁只是近似」即可。落到 EI：EDG 每步 Guard 须标注该步的互斥是 efficiency 还是 correctness，后者不得仅凭「有锁/有 lease」签 CCS。
- **r773B-2 ★fencing token 是单调递增数 + 资源侧记住「已见最大值」并拒绝回退的写**：Kleppmann 逐字「a fencing token is simply a number that increases (e.g. incremented by the lock service) every time a client acquires the lock」「Client 1 ... token of 33 ... lease expires. Client 2 ... token of 34 ... sends its write ... including the token of 34. Later, client 1 ... sends its write ... including its token value 33. However, **the storage server remembers that it has already processed a write with a higher token number (34), and so it rejects the request with token 33**」「this requires **the storage server to take an active role in checking tokens**, and rejecting any writes on which the token has gone backwards」「provided that the lock service generates **strictly monotonically increasing tokens**, this makes the lock safe」。primitives.pub 伪码逐字「if request.fencing_token <= highest_token: return REJECT('stale fencing token')」「**The highest_token value must be stored durably**... If the resource server crashes and restarts with highest_token reset to zero, it would accept previously-rejected stale tokens」；unseel 指出 token 必须**跨重启持久且严格递增**——随机 UUID / 墙钟时间戳（受 skew 与 NTP 跳变）/ 锁服务重启即归零的计数器都破坏不变量。⇒ 落到 EI：① CCS 对 correctness 互斥步，除 outcome/effect class 外须记「本次 fencing token」与「资源已见最高 token」，token 回退即拒发证书；② 资源侧校验与写入须在**同一原子边界**（unseel 逐字「The comparison and the protected write must share one atomic boundary」），「先验 token 再过一会写」留新竞态；③ token 单调性源于共识日志（ZooKeeper zxid / znode version、etcd mod_revision、Chubby sequencer）而非本地时钟——对应 §r738A「随机数/时钟/LLM 进 Activity」的同源纪律。
- **r773B-3 ★fencing 的边界：资源不配合就 fence 不了；kleppmann 判 Redlock「两头不靠」**：unseel 逐字「If the resource is a dumb blob store with no conditional-write primitive, **you can't fence it directly** — you must front it with something that can (a transactional layer, or object-storage conditional/If-Match writes)」；hivebook 逐字「Redis by itself does not generate fencing tokens ... you would need a monotonic counter, e.g. INCR, that survives failover — which Redlock's multi-master design does not cleanly provide」「Distinguish efficiency vs correctness locks up front」。Kleppmann 结论逐字「the Redlock algorithm is a poor choice because it is **'neither fish nor fowl'**: unnecessarily heavyweight ... for efficiency-optimization locks, but **not sufficiently safe for situations in which correctness depends on the lock**」「if you need locks for correctness, please don't use Redlock. Instead, please use a proper consensus system such as ZooKeeper ... **And please enforce use of fencing tokens on all resource accesses under the lock**」；Redlock 只在工作于 synchronous 系统模型（有界网络延迟 + 有界进程暂停 + 有界时钟误差）时正确，而「most of the time」对 correctness 不够。⇒ 落到 EI：① 若被保护资源无条件写原语（无 If-Match / 无 CAS），该步不得声明「已互斥」——要么前置事务层/条件写，要么按最弱档处理（同 §r734C-2 A/B/C/D 分类）；② 与 §r734C「UNKNOWN 先于补偿」的衔接：fencing 防的是**旧持有者醒来后的僵尸写**，UNKNOWN 管的是**本次调用结果不可判定**；fence 不能撤销旧持有者在资源见到新 token 之前已完成的写（unseel「Know where the guarantee ends」），那部分仍走 §r734C 对账/补偿。
- **归属与判非**：`fencing` / `fencing token` / `单调递增` / `stale holder` 在 EI 本体 0 命中（机检仅 `fence` 2 处为 r734C 来源 URL 内 "fence new effects" 与租约表述，非 token 机制本体）；全库 `fencing token` 本体 0。与 §r749B deadline / §r734C 三态 / §r738A 确定性重放异命题、按「合」登记不并存新层。豆包自留地 `wb-execute-discipline` / `wb-context-compressor` WB 0 落地。加厚现有 1 技能，0 新建 / 0 合并 / 0 删除。

### 本轮来源（2026-11-19 r773B 实拉）
- `https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html`（Kleppmann 一手原文，2016-02-08，WebFetch 200 全文逐字：efficiency vs correctness、GC pause 破租约、"between the last check and the write"、fencing token 33/34、ZooKeeper zxid、Redlock 同步假设与"neither fish nor fowl"结论）
- `https://primitives.pub/distributed-systems/monographs/fencing-tokens`（独立一手专著，WebFetch：resource-server 校验伪码、highest_token 必须持久化、token 检查与保护写同一原子边界）
- `https://unseel.com/cs/fencing-tokens.html`（独立一手，WebFetch：token 不可为随机 UUID/墙钟、ZooKeeper zxid / etcd mod_revision / Chubby sequencer、资源不配合则 fence 不了、保证的终点）
- `https://hivebook.wiki/wiki/redis-distributed-locks-redlock-pitfalls-gc-pauses-clock-skew-fencing`（独立一手，WebSearch 全文：Redis 不自生成 fencing token、SET NX PX 与 Lua 释放、效率锁 vs 正确性锁判别）

## 十三、消费者驱动契约测试 Pact（r785B｜2026-11-20 实拉） · （全文已下沉 references/knowledge-base.md 同名小节，r1506B 正文预算下沉）
## 十四、基于属性测试 PBT：随机生成 + 收缩反例验不变式（r789B｜2026-11-22 实拉）

> 与 §九「契约三问 expect/guarantee/maintain」、§十三 Pact（契约样例验接口）正交：那些管「具体请求/响应对」，本节管「用不变式覆盖未枚举的输入空间」。来源：lib.rs quickcheck2 crate + QuickCheck Haskell 官方手册 + Hackage Arbitrary 文档，三一手 WebFetch/WebSearch 逐字。

- **★PBT 断言的是「高层不变式」不是举例：property 是返回 Bool 的函数，随机跑 100 组输入都要为真，失败即产反例**：官方手册逐字「At its simplest, a property is a function which returns a Bool. prop_reverseDoesNotChangeLength xs = length (reverse xs) == length xs. A property declares a high-level invariant of a program. The QuickCheck test runner will evaluate the function with 100 random inputs and check that the result is always True」；lib.rs 逐字「All QuickCheck needs is a property function—it will then randomly generate inputs to that function and call the property for each set of inputs. If the property fails (whether by a runtime error like index out-of-bounds or by not satisfying your property), the inputs are 'shrunk' to find a smaller counter-example」。⇒ 验收纪律：§九 expect/guarantee 若只举三五个样例覆盖不到未列举输入；把不变式（幂等 f(f x)==f x、长度不变、往返恒等 reverse(reverse xs)==xs）写成 prop_ 函数随机压测，作为 CCS 的「未枚举面」证据；PBT 与 Pact 互补不替代——Pact 锁接口契约，PBT 锁输入空间上的性质。

- **★shrink 才是 PBT 核心价值：把费解的随机大反例自动收敛到最小可调试反例**：lib.rs 逐字实例——不收缩时「TEST FAILED. Arguments: ([-17, 13, -12, 17, -8, -10, 15, -19, -19, -9, 11, -5, 1, 19, -16, 6])」pretty mysterious，收缩后「Arguments: ([0])」much easier to debug；「Shrinking is a crucial part of QuickCheck that simplifies counter-examples for your properties automatically」；「The shrinking strategies for lists and numbers use a binary search to cover the input space quickly」。Hackage Arbitrary 类逐字「shrink :: a -> [a] — Produces a (possibly) empty list of all the possible immediate shrinks of the given value. The default implementation returns the empty list, so will not try to shrink the value ... Most implementations of shrink should try at least three things: shrink a term to any of its immediate subterms; recursively apply shrink to all immediate subterms; type-specific shrinkings such as replacing a constructor by a simpler constructor」。⇒ 门禁：失败反例必须是收缩后的最小可复现输入，原始随机大对象不得直接判失败就收工；自定义递归类型要实现 Arbitrary 的 arbitrary（生成）与 shrink（收缩）两方法，否则「配了 PBT」却拿不到可调试反例。

- **★生成器质量决定能否发现 bug；前置条件用 ==> 且极稀有前提会 Gave up（假绿），加轮数有界适合发布前压测**：Hackage 逐字「good generators are often the difference between finding bugs and not finding them. You can use sample, label and classify to check the quality of your test data ... especially if your type is recursive」；手册逐字「If it's very unlikely for arbitrary inputs to match the precondition, QuickCheck can give up early. prop_overlySpecific x y = x == 0 ==> x * y == 0 → *** Gave up! Passed only 31 tests」。⇒ 三条：① 自定义类型先检视生成器分布（sample/label/classify），递归类型专门设计，不用默认 arbitrary 糊弄；② 用 ==> 限制定义域若命中率过低会 Gave up，须把前提编进生成器（如 NonEmpty 列表）而非靠过滤；③ 加轮数用 tests() 或 QUICKCHECK_TESTS，lib.rs 逐字「This will cause quickcheck to run for a much longer time. Unlike the loop approach this will take a bounded amount of time, which makes it more suitable for something like a release cycle」——发布前用有界加轮压测，不拿无限循环当测试。

- **判非/去重**：`Property-based testing` / `QuickCheck` / `generator` / `shrink` / `基于属性测试` 全库 SKILL.md 正文 0 专节；`不变式/invariant` 命中为 §九契约「OpenAPI 无法表达不变式须分列」（异命题——那条说不变式要单列，本节给不变式怎么机检），r734C「补偿不是回滚、验业务后果」为验收哲学非随机测试。`fuzzing` 为 lib.rs 关键词标签，PBT 有明确性质断言区别于无目标 fuzz，不混写。**豆包自留地 `wb-execute-discipline` / `wb-context-compressor` WB 0 落地**。按 rules/07「优＝加厚现有」，0 新建 / 0 合并 / 0 删除。

- **来源与诚信**：① `https://lib.rs/crates/quickcheck2` — quickcheck2 crate 一手 WebFetch 200 全文逐字（property function / 随机输入 / shrink 定义 / 16 元素大反例→[0] / 二分收缩 / tests() 与 QUICKCHECK_TESTS 有界时间 / Arbitrary 生成 struct）——**第一独立域·一手库文档**；② QuickCheck Haskell 官方手册（`so.parthpatel.net/haskell/doc/1156/quickcheck`）WebSearch 全文逐字（prop_ 命名 / 100 随机输入 / ==> 前置与 Gave up / maxSize 限输入规模 / quickCheckAll）——**第二独立域·官方手册**；③ `https://hackage.haskell.org/package/hspec-wai-0.9.1/docs/Test-Hspec-Wai-QuickCheck.html` — Hackage Arbitrary 类文档 WebSearch 全文逐字（arbitrary :: Gen a / shrink :: a -> [a] / 默认空 shrink 不收缩 / 三类 shrink 策略 / good generators 决定发现 bug / recursive 类型）——**第三独立域·一手 API 文档**。100 次为 QuickCheck 默认口径非普适常量，注册时写明。

## r1114A · 多 agent 长任务先解决"断了怎么办"：耐久三档、节点级重放、三层超时与中断单次语义（来源：Temporal《Understanding Temporal》《Workflow Execution》《Detecting Activity failures》+ LangGraph《Durable execution》《Interrupts》+ Microsoft Agent Framework 概览，2026-12-06 实拉）

- **★`exit/async/sync` 不是性能开关，是崩溃丢失窗口**：LangGraph 逐字——`"exit"` 只在正常结束/报错/人工中断时落盘，"you cannot recover from system failures (like process crashes) that occur mid-execution"；`"async"` 在下一步执行时异步写，"small risk that LangGraph does not write checkpoints if the process crashes during execution"；`"sync"` 在下一步开始前写完，"high durability at the cost of some performance overhead"。→ 判据：**跨小时、跨天、含人工审批的协作必须 `sync`**；`exit` 只配"整段可重跑且无外部副作用"的演示。**提升层**：工具（durability 参数）/ 工作流（按任务时长选档）。
- **★恢复不是从断点那一行继续，是从节点起点重放**：LangGraph 原文 "the code does NOT resume from the same line of code where execution stopped... replay all steps from the starting point until it reaches the point where it was stopped"；节点内多个副作用必须各自包成 task，随机数/时间等非确定性必须封装，写操作要带幂等键。Temporal 同构：Workflow Definition "must be deterministic because Temporal reruns it to rebuild state after a failure. Anything that talks to the outside world belongs in an Activity"。→ 判据：**一个节点只做一件事；"先写库再发通知"必须拆成两个可独立重放的步骤**，否则恢复时会把已完成的副作用再做一遍。**提升层**：工作流（节点粒度）/ 可复用 Skill（重放安全清单）。
- **★超时要分三种，混成一个就会误判"死了"或"卡了"**：Temporal 的 Schedule-To-Start 默认 **∞ 且不可重试**，用于"所有 Worker 都挂时还等多久"，必须配改路由预案；Start-To-Close 用于检测单个 Worker 崩溃；Heartbeat 是两次心跳的最大间隔，超时即 Activity Task 失败并按 Retry Policy 重试，用于识别"进程还在但活没动"。→ 判据：**长任务不发心跳，就无法区分"还在跑"和"已经死"**；重试策略应配置在平台侧，不要散落在每个调用点。**提升层**：工具（超时三件套）/ 工作流（长任务心跳）。
- **★人工审批的中断一个节点只能问一次；循环重问会把历史重放成 N 倍**：LangGraph 要求 interrupt 必须配 checkpointer 与 `thread_id`，恢复用 `Command(resume=...)`；官方明确 "Avoid `while True` + `interrupt()` loops inside a single node... the first resume replays 1 iteration, the second replays 2"；也禁止条件性跳过 interrupt（"changes the order... causing index mismatch"）。正确写法：把待问问题放进 state，节点内只调一次 interrupt，校验失败用条件边回到该节点。→ 判据：**审批节点 = 一次提问 + 状态携带问题 + 条件边回环**，不是 while 循环。**提升层**：工作流（HITL 模板）。
- **★"改状态"和"通知下一棒"必须原子：先写 outbox，再投递**：Transactional Outbox 把业务表更新与待发消息放进**同一个本地事务**，再由独立 relay 投递；relay 崩溃后重发会导致重复投递，消费端必须按 message id 幂等去重。→ 判据：**多 agent 的交接消息不能"更新完状态再另发一条"**；两步之间崩溃就是丢棒，反过来重试就是重复执行。**提升层**：工作流（交接协议）/ 工具（outbox 表）。

**来源与判非**：Temporal 三页（Understanding / Workflow Execution / Detecting Activity failures）与 microservices.io Outbox 均为一手文档；LangGraph Durable execution / Interrupts 为一手文档；Microsoft Agent Framework 概览确认 workflows 提供 checkpointing 与 human-in-the-loop request/response。判非：`Saga`/`补偿不是回滚`/`point of no return` 已在 §十一 r734C 落地，本节不重复；`幂等` 已多节覆盖，本节只写"重放导致的重复"这一新触发面。
## r1118B · 多 agent 扇出的并发闸门：显式上限、三维配额、背压卡生产者、熔断半开（来源：AWS Step Functions《Map workflow state》《What is Step Functions》、Anthropic《Rate limits》、AWS Architecture Blog《Exponential Backoff and Jitter》、Azure Durable Functions《Performance and scale》、Azure Architecture Center《Circuit Breaker》《Queue-Based Load Leveling》《Retry pattern》、Temporal《Task Queues》，2026-12-06 r1118B 实拉）

- **★扇出并发是显式配置，不是"能起多少起多少"**：Step Functions Map 的 Inline 模式最多 40 个并发迭代、输入上限 256 KiB、执行历史 25,000 条，且迭代历史计入父工作流；Distributed 模式可到 10,000 个并行子工作流，每个子执行有独立历史。→ 判据：**先算父账本容量（事件数/载荷）再定 fan-out 宽度**；超过 40 路或父历史将爆，就改分布式子执行或分层扇出，否则父工作流先挂。**提升层**：工作流（拓扑）/ 工具（容量核算）。
- **★执行语义先定，再谈重试**：Step Functions Standard 是 exactly-once、可跑一年；Express 是 at-least-once、上限 5 分钟。→ 判据：**选 at-least-once 通道就必须给每个子 agent 幂等键**（同一任务重复跑结果一致）；要"绝不重复副作用"只能走 exactly-once 通道并接受更低吞吐。**提升层**：工作流（语义选择）。
- **★限流是三维 token bucket，且有一类 429 不可重试**：Anthropic 按 RPM / ITPM / OTPM 三个维度限流，采用 token bucket 连续补充；`cache_read_input_tokens` **不计入 ITPM**（缓存命中等于提高有效吞吐）；普通 429 带 `retry-after`，但"月度花费上限"触发的 429 **没有 retry-after**，SDK 自动重试也会一直失败，需靠 `error.details.error_code`（如 `enforced_spend_limit_reached`）区分。→ 判据：**多 agent 共用一个 key 时，先按三维配额分配预算；遇 429 先看 retry-after 与 error_code，配额耗尽型立即停派并把任务排队到重置，而不是让每个 agent 各自重试**。**提升层**：工具（配额判定）/ 工作流（预算分配）。
- **★同时启动会被"ramp limit"打回，重试风暴成本是平方级**：Anthropic 明示用量骤增也会触发 429；AWS 的 OCC 模拟显示无退避时 N 个客户端争用，总工作量随 N² 增长、完成时间随争用线性增长，全抖动（full jitter）把重试峰值摊平。→ 判据：**N 个子 agent 同时开跑要加启动抖动；重试必须带 jitter 且设全局重试预算**，否则一次限流会被放大成自我 DDoS。**提升层**：模型/工具（退避策略）/ 工作流（启动编排）。
- **★背压要卡在生产者，autoscaling 不等于限流**：Queue-Based Load Leveling 逐字——"Autoscaling without bounding consumers' aggregate downstream rate only moves the overload to downstream dependencies"；平均生产速率超过消费速率时队列只增不减、延迟持续上升，应在生产者侧削峰或丢工作；坏消息进死信队列防堵队；多数队列是 at-least-once，消费端必须幂等。→ 判据：**并发上限按下游容量设，不按 agent 数量设**；队列深度是背压信号，不是"再多开几个 agent"的信号。**提升层**：工作流（背压点）/ 工具（死信与水位）。
- **★熔断是整队共享的状态机，半开只放探针**：Circuit Breaker 三态 Closed（计近期失败，超阈值转 Open）→ Open（立即失败，起计时器）→ Half-Open（只放少量请求试探；成功回 Closed 并清零，失败回 Open 并重启计时）。官方强调半开是为了"防止恢复中的服务被突然的请求洪水再次打垮"，且 Retry 要能识别熔断异常、不要继续重试。→ 判据：**某个模型/工具连续失败时，熔断要挂在整个团队共享的依赖上**，而不是每个 agent 各自重试；半开探针数量单独设上限。**提升层**：工具（共享熔断器）/ 工作流。
- **★协调者只做决策，副作用与重活放执行者；fan-in 是单点**：Azure Durable 明确 orchestrator 会重放，禁止 CPU 密集、I/O、阻塞与多线程，这些必须放 activity（无状态、可水平扩）；fan-out 可并行，**fan-in 在单个 orchestrator 实例上跑**，量大时要拆 sub-orchestration；每 worker 的并发上限只限本地、不限总吞吐，某些情况下降低单 worker 并发反而因触发扩容而提高总吞吐。→ 判据：**主 agent 里不要跑长工具调用**；汇总步是瓶颈就分片汇总再二次归并。**提升层**：工作流（职责切分）。

**来源与判非**：以上均本轮一手实拉（AWS/Anthropic/Azure/Temporal 官方文档与官方博客）。判非：`指数退避` 与 `幂等` 已在 r734C/§十一 出现，本节只采"三维配额 + 不可重试 429 + 平方级重试成本 + 生产者侧背压"这些新触发面；Temporal 任务队列的"poll 时才取、有闲才取"与本节"背压卡生产者"同源，不单列。OpenAI rate-limits 页本轮只返回导航壳、Google Cloud Tasks 页返回 site not supported，二者**未采任何数字**。

## r1149C · 批量工作流的重放成本有硬边界：第一个"输入变了"的代理之后全部重跑，即使它已完成（来源：Claude Code《Workflows · Resume after a pause》`code.claude.com/docs/en/workflows` 2026-12-07 实拉；逐串命中 `the first agent whose prompt differs from the previous run ... runs again, and so does every agent after it, even ones that completed` / `Stopping one agent alone ... counts as failing` / `returns its saved result` / `If agents from the stopped run haven't exited yet, Claude Code refuses the relaunch`）（全文见 references/knowledge-base.md）

- **★重放按启动顺序逐位比对，命中点即"断点"，其后一律重跑**：completed 的代理返回存档结果；**第一个 prompt 与前次不同的代理重跑，并且它之后的每一个都重跑**（哪怕它们上次已完成）。脚本顺序被改（A,B,C,D → A,C,B,D）时，第二个位置起全部重跑。⇒ 判据：**重放成本 = 第一个变更点之后的整段**，不是"只补失败那一步"；所以把**不稳定的探索**放在前面、把**贵的确定性步骤**放在后面，改脚本时不要调换位置。**提升层**：工作流（成本结构）/ 工具（重放语义）。
- **★失败与"单停一个"都按失败处理，会连带重跑下游**：一个代理 Failed，则它和它之后的所有代理重跑（前面的走缓存）；在面板里单独停掉一个代理也算 failed；整轮停止则"正在跑的"下次从头跑、且不计为失败。⇒ 落法：`fan-out` 里不要把昂贵步骤排在易失败步骤之后；长跑前先确认前置步骤稳定。**提升层**：工作流（失败传播）。
- **★重放前必须确认上一轮代理已真正退出**：若停止的运行里还有代理进程没退出，重启会被**拒绝**，避免两份同名代理并行。⇒ 判据：**"我点了停止"不等于"它停了"**——重启前查残留进程，否则会得到"重启失败"而不是"重复执行"。**提升层**：工具（生命周期）。

## r1276A-3 · 双层预算闸 + 收尾保留区：任务级与单次运行级各自封顶，剩不够就不启动，进入保留区只许写回（来源：GitHub `BaaRai/ARTEX`·`README.md`，SHA `24d499c575526e23939e5c47afabca907a2bebb1`，2026-12-12 r1276A 经 GitHub contents API 实拉；逐串命中 `cap a whole task (planner and workers)` / `cap one worker run` / `a worker is not started when the remaining budget cannot cover it` / `the larger of 5% and 20,000 tokens, and 2 turns` / `workers may only write back` / `past the task budget plus the reserve the final goal judgment is skipped` / `the per-worker cost estimate starts again from the defaults (50,000 tokens and 10 turns)` / `does not get another worker`）
- **两级封顶**：任务级（planner + 全部 worker）与单次运行级（一个 worker run）各有 token/turn 上限；不是「一个总预算管到底」。
- **启动闸用「剩余 ≥ 估算」**：`a worker is not started when the remaining budget cannot cover it`；估算取已完工 worker 的均值，没有历史时回落默认 `50,000 tokens and 10 turns`。
- **预留收尾区**：reserve = `the larger of 5% and 20,000 tokens, and 2 turns`；进入后 planner 只写总结与终判，`workers may only write back`——保住「有结论」而不是「跑到断气」。
- **超预算直接定终态**：`past the task budget plus the reserve the final goal judgment is skipped`，任务以 timeout 收，不再花一次终判的钱；被恢复的任务若已在 reserve 内 `does not get another worker`。
- **落地**：脚本/多步任务开工前写三行——总预算、单步预算、收尾保留；每步启动前比对剩余；到保留区切「只写回」模式；进程重启后账本可恢复，但单步估算回默认值，别拿旧均值当准。
- **提升层**：工作流（成本治理）/ 工具（预算闸）/ 可复用 Skill（三行预算书）。
- **触发词**：task budget、intent budget、wrap-up reserve、剩余不足不启动、只许写回、超预算跳过终判。


## r1276C-2 · 唤醒队列合并 + 预算按「已记录消费」结算：硬停会迟到，警告阈值要提前（来源：GitHub `paperclipai/paperclip`·`README.md`，SHA `0bfdad1a5c6be0b1625860c7525beb04bed99f7e`，2026-12-12 r1276C 经 GitHub contents API 实拉；逐串命中 `DB-backed wakeup queue with coalescing, budget checks, workspace resolution, secret injection, skill loading, and adapter invocation` / `Scoped budget policies with warning thresholds and hard stops` / `Enforcement uses recorded spend; usage reporting and in-flight work can delay a stop`）
- **唤醒要合并不是排队**：`wakeup queue with coalescing`——同一目标的多次唤醒压成一次执行，避免「改了 5 个文件触发 5 次跑」。
- **两档预算：警告 + 硬停**：`warning thresholds and hard stops`；硬停才是终态，其他都只是提醒。
- **硬停会迟到**：`Enforcement uses recorded spend; usage reporting and in-flight work can delay a stop`——计费靠已上报的消费，上报有延迟、在途任务还在烧，所以「到线即停」是幻象；把警告阈值设在离硬停还有一次完整运行的距离。
- **落地**：唤醒层加去重键（目标 id + 变更集哈希），同键未消费的唤醒直接合并；预算层设 80% 警告 / 100% 硬停，并在 80% 时就停止开新步骤，因为最后一步的钱已经花出去了。
- **提升层**：工作流（唤醒与预算）／可复用 Skill（去重键 + 两档阈值）。
- **触发词**：coalescing、wakeup queue、warning threshold、hard stop、recorded spend、in-flight 延迟。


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
- **★（r1398A）会话 ID 是调用方随便填的主键，不是只读凭证**：`Custom session IDs can be set as part of the payload in API calls` / `The my_custom_session_value value is used in components ... the stored messages from this flow are stored in langflow.db with their respective session_id values` / `Messages can be retrieved by session_id from the Langflow API at GET /v1/monitor/messages` / `This differentiation between users per session is helpful in managing client/server connections`。→ 判据：**把用户可控的 session_id 当上下文主键，等于把历史交给猜得中 ID 的人**——要服务端派生不可猜 ID（或按调用方身份隔离）并给历史设过期，别指望"没人会猜"。
- **★（r1398A）关参数关不住会话串档**：`off` 策略下 `input_value` 与 `session_id` 仍可传（见 gateway-hardening `r1398A-1`）。→ 判据：会话隔离要单独做，不能算在"限制 API 可改字段"里。
- **与 `r1288A-2/A-3` 分工**：那两条管幂等与并发配额；本条管**读结果的锚点、回吐边界、流式语义与会话续接**，重叠 <20%。→ **提升层**：工具（API 调用契约）／工作流（解析与续聊检查单）。触发词：output_component、outputs 嵌套抽取、别整段回吐、stream=true 仍是批执行、session_id 不自动沿用、flow_id 别外泄。


## r1309A-3 · 把"每次都必须一模一样"的子过程封成确定性 flow，再当工具交给 agent：择时归模型、保步骤归流程（来源：同上《Agent Tools》；逐串命中 `The most underused one. When part of a job has to happen the same way every time, build that part as a flow and hand it over` / `The agent chooses the moment. The flow guarantees the steps.` / `Flow tool ... One of your own flows, handed over as a tool` / `It raises the invoice, drafts the document, updates the record`）

- **★职责切分**：模型负责"什么时候做、做哪个"，流程负责"步骤一步不差"。→ 判据：不要用提示词反复叮嘱"每次都按这三步走"，把这三步做成 flow 当工具给出去；提示词约束步骤=靠自觉，流程封装=靠结构。
- **★该封与不该封的分界线**：顺序固定 + 中间不许即兴 + 出错要能回滚 → 封成 flow tool；需要判断、挑数据、权衡取舍 → 留给 agent 现场决定。
- **★"最被低估的工具类型"**：官方原话 `The most underused one`。→ 判据：盘点工具面时先问"哪些活其实每次流程相同"，通常能一次性砍掉一大段提示词步骤描述。
- **与 `wb-context-compressor` Dynamic Workflows 条（r764C 脚本外置编排）分工**：那条管多 agent 的编排脚本外置；本条管**单个确定性步骤包复用成工具**，重叠约 35%，独有增量（择时/保步骤职责切分 + 封与不封分界线）>55%。
- **提升层**：工作流（混合编排：模型择时 + 流程保步骤）／可复用 Skill（"该不该封成 flow tool"三问）。触发词：flow tool、agent chooses the moment、flow guarantees the steps、most underused、把确定性步骤做成工具。

## r1312A-3 · 长跑线程的 runaway 判定表与"没有告警行≠干净"（来源：GitHub `garrytan/gstack`·`runaway-stopper/SKILL.md`，SHA `18f06df52b612af5d62bc35b4efe85459f733079`，2026-12-14 r1312A 经 GitHub MCP 实拉；逐串命中 `rotates past 250M own tokens (total minus subagents) or 3 days active` / `warn at 200M` / `A subagent past 50M: stop and look` / `Empty wakes past 25% of the last 40 turns` / `No RUNAWAY: or SWEEP: line means the scan failed, never that the crew is clean` / `DEFER: holds a rotation` / `never rotated mid-PR on a token count` / `past 500M own tokens it checks in with its Captain once` / `cold_extra_spend and empty_spend are the shares of spend that cold starts (after the 5-minute cache lapsed) and empty wakes cost`；全库 `empty wake` 0 · `own tokens` 0 · `250M` 25 均为大文件/配额，非同概念）

- **★阈值表按角色分档，own tokens = 总量 − 子代理**：常驻线程（每个事件都唤醒、看门、自动化常驻）**250M own tokens 或活跃 3 天**轮转，200M 预警；子代理**50M** 就停并查"为什么这么贵"（是不是被复用跑多轮、是不是全深度审查）；空转唤醒**超过最近 40 轮的 25%**；同一个 PR 的审查轮次 **>2** 停；crew 线程在 PR 合并/关闭前**不因 token 数轮转**，500M 只做一次 check-in 由人决定。→ 判据：**先扣子代理再算自己**，否则"总量大"会被归错到主线程；而"PR 没落地就换人"会把上下文丢在交接缝里。
- **★花费要拆成冷启动与空转两笔**：`cold_extra_spend`＝5 分钟缓存过期后冷启动多花的钱，`empty_spend`＝空转唤醒花的钱，另有"每次唤醒定价"的扫描模式。→ 判据：**只看总量看不出钱花在哪**；这两笔是两种可修的浪费——冷启动修成"合并唤醒/延长会话"，空转修成"少发无事可决的唤醒"。
- **★"没有输出行"是失败信号，不是干净信号**：没出现 `RUNAWAY:`/`SWEEP:` 行意味着**扫描根本没跑成**；`RUNAWAY_INPUT:`/`FETCH_FAILED:` 的线程算"这次没读到"，必须重取重跑，**不许记成 OK**。→ 判据：**把"无告警"当"无问题"，是所有定时扫描的通病**；扫描器要能把"我没跑到"与"我跑到了且干净"分开报。
- **★`DEFER:` 压过轮转，越权也压过轮转**：PR 处理中、合并中、`/ship` 运行中一律`DEFER:` 不动，等结束再扫；只能停**自己的**子代理，别人的线程先给它发一条"停 X"的消息；只有 Captain 能在自己 crew 内轮转与归档。→ 判据：**扫描器的权限面必须和它想动的对象对齐**，否则它自己就成了风险源。
- **★防复发四条写进每一次 brief**：① 每个待办只登记**一个** wait，要全都等就 `return_when: all`，子代理完成自带唤醒，**别再加等待或轮询**；② 无事可决的唤醒**直接 end_turn**，不回复"收到/进行中"这类进度话（只发 READY、要决策、阻塞、终报）；③ 程序只返回"下一步要用的那几行"，大输出写文件、按需读片段；④ 自动化**每次跑起一个新线程、跑完自归档**，不靠唤醒常驻线程省钱。→ 判据：**空转是设计出来的**——多一个 wait、多一句"我在做"，就是一次可避免的唤醒。
- **分工**：`wb-context-compressor` 管"一次压缩没压下去就别再试"（同回合空转）与压缩合同；`wb-max-token-saver` 管缓存前缀与输出预算；本条管**跨线程的长期成本边界与扫描可靠性**，重叠约 25%。
- **提升层**：工作流（长跑角色成本治理）／工具（扫描器的失败语义）／可复用 Skill（brief 四问）。触发词：runaway、own tokens、250M/200M/50M、3 天活跃、空转唤醒 25%、`end_turn`、cold_extra_spend、`DEFER:`、扫描失败≠干净。

## r1314A-3 · 会话状态双通道：可重放事实写 `session/event`、实时协调只走 `agent/*`；失败尝试单独记 `assistant/attempt`；压缩重试以"替换世代前进"为准（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/agent-lifecycle.md`，SHA `49572fc9ef4fd14d1ad439a4c457696c3b5098f5`，2026-12-14 r1314A 经 GitHub 工具实拉全文；逐串命中 `keeps durable replay facts on session/event and live control/status on agent/*` / `SDK users that need replayable transcript data should consume session/event` / `records its stream as assistant/attempt` / `Empty content stays out of derived history` / `a hard process loss before settlement leaves no durable attempt stream` / `retries only when pruning or summarization advances the surface replacement generation` / `without repeating assembly, pre-step, or user admission` / `synchronous admission using the prepared call capability`；全库 `session/event` 0 / `assistant/attempt` 0 / `replacement generation` 0）
- **★两条通道各管一件事**：可重放的事实（消息、工具调用与结果、请求头/上下文）只落 `session/event`；实时协调（队列、状态、提示拦截、纠偏、错误）走 `agent/*`。要"事后能重演"的消费者只订阅前者；把两者混成一个订阅流，重放时会把瞬时状态当成事实。
- **★"成功"的判定线在 provider 调用**：一次成功调用落 `assistant/message`（含无内容与 max-tokens 结束），并内嵌当次紧凑计时流；空内容不进派生历史；失败/重试/取消/流错误结案而没有对外消息的，落 `assistant/attempt`。→ 判据：**"调过但没出话"必须留痕，否则成本与重试统计会凭空少一截**。
- **★进程硬死会吃掉证据**：实时流分片是瞬时的；进程在结案前硬死，就没有可持久化的 attempt 流。→ 判据：**崩溃后"查不到这次尝试"是预期结果，不是"没发生过"**。
- **★准入用"已备好的调用能力"做同步判定**：异步阶段（准备调用、渲染装配）中途取消，则系统消息与用户消息都不提交——半提交会让下一次请求看到没发生过的上下文。
- **★压缩恢复只在"真的前进"时重试**：压力（pre-step）与上下文溢出（request-error）两类触发先剪工具结果再选摘要；只有剪枝或摘要推进了替换世代才重试，否则保留原始错误为权威；重试在同一 open step 内做，不重跑装配、pre-step 与用户准入。→ 判据：**"重试一次还是溢出"说明世代没动，该停手而不是再试**。
- **★决策只有一个权威**：`agent/pre-step` 返回的裁决是终局；包装 `next()` 的监听者若不打算替换，就必须原样传下游消息与 `startsRequestSeries`。
- **分工**：`wb-context-compressor` 管"压缩一次没压下去别再试"的同回合空转；本条管**事件分层与重试世代判据**，重叠约 25%。→ **提升层**：工作流（事件分层与重试闸）／可复用 Skill（双通道订阅问句）。触发词：session/event vs agent/*、assistant/attempt、durable transcript、replacement generation、open step、prepared call admission。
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

## r1322B-3 · 整表替换的清单不需要条目身份：三态即完整生命周期；提醒是 opt-in 的有界摘录，写或送达即重置（来源：同上 `docs/subsystems/todo.md`，SHA `34c6247791866247051bede38e67967d689d475b`，2026-12-14 r1322B 经 GitHub 工具实拉全文；逐串命中 `No id, priority, or \`activeForm\` — the list is replaced wholesale on every write (last-write-wins), so entries need no stable identity` / `The three statuses describe the complete portable lifecycle needed by model and UI consumers` / `in_progress marks a task being worked now; parallel work may mark several` / `The event is log-only and carries the complete replacement list` / `disabled by default` / `registers a host-only \`todoReminder\` Session projection rather than reading the client-facing \`todos\` projection` / `remains unchanged for \`reminder.intervalSteps\` later assistant messages` / `a bounded excerpt of the current list centered on the first unfinished item` / `A later Todo write or delivered reminder restarts the interval; completed or empty lists disarm it` / `Agent-scoped \`todo_write\` visibility is required`；全库 `todo_write` 1（插件清单表格、语境异） · `整表替换` 4（wiki apply / 指令分层，语境异） · `disarm` 0 · `有界摘录` 0 · `条目身份` 0）

- **★整表替换 ⇒ 条目不需要稳定身份**：每次写都整表覆盖（last-write-wins），所以条目**刻意不带 id、优先级、activeForm**；要改一条就整表重写。→ 判据：**给整表替换的条目发 id = 引入一套没人维护的稳定标识**；反过来，**要稳定身份就别用整表替换**（两者不能兼得）。
- **★三态就是完整生命周期，够用就别加**：`pending / in_progress / completed` 覆盖模型与界面都需要的可移植状态；并行工作允许**同时多个 `in_progress`**。→ 判据：**加 blocked/waiting 等第四态 = 每多一态就多一套谁来迁移的规则**。
- **★清单事件只存整表快照**：log-only、带完整替换列表，回放直接得到最新清单，不靠增量补丁。→ 判据：**增量补丁式清单 = 丢一条事件就永久错位**。
- **★提醒默认关、按步数计时、只推有界摘录**：`reminder.enabled` 默认 false（`dsh-base` 里也是关的）；开启后走 **host-only 投影**而不是客户端投影；触发条件是“清单仍有未完成项**且连续 `intervalSteps` 条 assistant 消息没变**”，推送内容是“维护指引 + **以第一个未完成项为中心的有界摘录**”。→ 判据：**每次模型步都提醒 = 噪声；推整张清单 = 用维护提示挤掉工作上下文**。
- **★重置与解除条件要写死**：后续一次 Todo 写入或提醒成功送达都会**重置计时间隔**；清单变成全部完成或空则**解除**提醒；此外还要求该 Agent 作用域内 `todo_write` 可见。→ 判据：**只在“没变”上计时、不在“写过/提醒过”上重置 = 同一个清单被反复催**。
- **分工**：`meta/knowledge-governance` r955B-3 管窄接口的列表参数覆盖风险；本条管**任务清单的身份模型与提醒契约**，重叠约 15%。→ **提升层**：工具（整表快照 + 三态）／工作流（提醒按步数计时并重置）／可复用 Skill（三问：这张表会不会被整表覆盖、状态够不够迁移、提醒的解除条件是什么）。触发词：whole-list replace、no stable identity、three-state lifecycle、opt-in reminder、host-only projection、bounded excerpt、restart on write。

## r1322C-2 · 交付结果用“最后一条非空消息”定稿：空消息与只带用量的消息不算；失败走 stopReason 不走 reject；清理失败不改写结果（来源：同上 `docs/subsystems/subagent.md`，SHA `01c5ca4a504fadf673dd3dddf9c90330d22b5552`，2026-12-14 r1322C 经 GitHub 工具实拉全文；逐串命中 `The child's final assistant output is the content of its last non-empty assistant message` / `Empty-content messages, including usage-only messages, are skipped` / `or \`[]\` when the child produced neither` / `Requesting a schema does not guarantee presence` / `does NOT reject on a child-level failure — a model/transport failure resolves with \`stopReason: 'error'\`` / `so the consumer maps it to an \`isError\` tool result` / `Rejects on an infrastructure fault the seam cannot represent as a stop reason` / `A cleanup failure does not replace a captured execution result` / `free of tool inputs, file contents, environment values, credentials, and raw protocol payloads, and limit it to 4096 UTF-8 bytes`；全库 `最后一条非空` 0 · `只带用量` 0 · `基础设施故障` 0 · `不改写结果` 0）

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
## r1585A-3 · 子进程结束看退出码不看流关闭；诊断只留“有界且脱敏”的尾巴（来源：docs.openclaw.ai/releases/2026.12.11（56,392 B / 4,700 词，2026-12-24 r1585A 实拉），Other Bug Fixes 段；逐串命中 `shutdown hang on Bun when a worker’s error output splits a UTF-8 character across writes` / `could keep waiting even after the worker had exited` / `keeps up to 2 KiB of redacted diagnostics`；全文见 references/knowledge-base.md §r1585A-3，本行仅留路由）
- **r1586B-3** 启动期依赖未就绪 ≠ 能力失败：可重试，且不许报“所有模型都失败”（来源：openclaw releases 2026.12.14 §Plugins and Integrations（PR #223352 / #223198）；逐串命中 `Fixes chats losing access to plugins as they start` / `chats and scheduled jobs can retry instead of reporting that every model failed before reaching a provider`）→ 全文见 references/knowledge-base.md §r1586B-3；本行仅留路由。
- **r1588B-1** 群发附件部分被拒：逐件回报「哪些到了、哪些失败」，被拒只重试一次，连接一断就停不赌重复（来源：openclaw releases 2026.12.20 §Messaging；逐串命中 `Keeps sending the other files when Telegram rejects an attachment, even when OpenClaw has to split a photo album. / OpenClaw retries rejected files once and reports persistent failures. / If the connection drops, it stops rather than risk sending duplicates. / The message tool tells the agent which files arrived and which failed.`）→ 全文见 references/knowledge-base.md §r1588B-1；本行仅留路由。
- **r1588C-6** 新一次尝试在模型作答前就失败时，不得把上一次的回复当作本次结果；hook 改写/抑制也不触发二次投递（来源：openclaw releases 2026.12.20 §Plugins and Integrations；逐串命中 `Stops plugins from reporting an earlier reply as the result of a new attempt that failed before the model answered. / Hooks can also edit or suppress the reply without triggering another delivery attempt.`）→ 全文见 references/knowledge-base.md §r1588C-6；本行仅留路由。
- **r1589A-5** 选中的目录被新版替换：重试一次，无替代就报取消（来源：openclaw releases 2026.12.20 §Models and Providers；逐串命中 `Retries native model selection once when a newer catalog replaces the one in use` / `Reports cancellation instead of a generic error if no current replacement is available`）→ 全文见 `references/knowledge-base.md` §r1589A-5；本行仅留路由。
- **r1589B-3** 回退成功后点名重试要真重跑；不点名可复用回退结果（2 分钟）（来源：openclaw releases 2026.12.19 §Models and Providers；逐串命中 `Lets you retry a video model by name immediately after a backup model succeeds, instead of returning the backup video again` / `Repeating the request without naming a model can still reuse the backup video for two minutes`）→ 全文见 `references/knowledge-base.md` §r1589B-3；本行仅留路由。
- **r1589C-1** 结构化结果已保存后别再索要收尾消息：附加请求失败不得把成功改判失败（来源：openclaw releases 2026.12.19 §Security and Privacy+Other Bug Fixes；逐串命中 `Stops Swarm collectors from asking for a closing message after saving a valid structured result` / `A failed request for that extra message could make a successful collection look like a failure.` / `If that follow-up fails, the collector reports a failure with the saved result attached.`）→ 全文见 `references/knowledge-base.md` §r1589C-1；本行仅留路由。
- **r1590A-5** 停止排队中的任务要在推理开始前取消（sessions.abort）（来源：openclaw releases 2026.12.8 §Native Apps；逐串命中 `Fixes tapping Stop on a queued Swarm worker in Android chat leaving the worker queued to run once a model slot opens.` / `Active queued rows with a single advertised run ID now cancel through `sessions.abort` before starting inference.`）→ 全文见 `references/knowledge-base.md` §r1590A-5；本行仅留路由。
- **r1590B-2** 已完成的可见答复不能被后续注入的 NO_REPLY 吞掉（来源：openclaw releases 2026.12.8 §Models and Providers；逐串命中 `Fixes Claude CLI runs dropping an already-completed visible answer when an injected mid-turn note ends with `NO_REPLY`, preserving completed answers for chat and helper delivery.`）→ 全文见 `references/knowledge-base.md` §r1590B-2；本行仅留路由。
- **r1591A-4** 重连后的「忙」状态要按会话身份校验：同键会话已被删后重建，旧队列不得把新会话判成忙（来源：openclaw releases 2026.12.8 §Other Bug Fixes；逐串命中 `Fixes the TUI reporting "agent is busy" after reconnecting when another client deleted and recreated the selected chat under the same key while a follow-up was queued, allowing fresh prompts to send immediately.`）→ 全文见 `references/knowledge-base.md` §r1591A-4；本行仅留路由。
