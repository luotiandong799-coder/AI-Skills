---
name: ri-retrospective
description: 经验复盘与持续改进（Reflection Intelligence）。任务完成/失败后沉淀经验·比较预期与实际·根因分析·总结规则时调用。提供Kolb体验学习循环CE/RO/AC/AE、产出复盘报告。RI 可提议改 Skills/提示词/规则/工作流，未授权不得改系统核心配置·标签体系·跨事故聚合（severity/taxonomy·原文锚点）。关闭≠修复（implemented→verified两阶段/原始trigger验证/三态结论）。复盘会第二道门（准入/角色三分离/发言权/时间盒）；FRAM 功能共振（成功失败同源·涌现·timing/precision两型·耦合放大阻尼·WAD vs WAI）。AAR 事后回顾薄门（四问四步·follow-up才改进）。单/双/三环学习（改动作/改假设/改机制·防御惯例阻断双环·学习≠有效须验收）。NAT/HRO（紧耦合×交互复杂·安全记录≠可靠）。偏差正常化（异常→可接受→新常态·标准渐松·「以前没事」非证据）。 FTA/ETA（演绎vs归纳）。 FMEA/FMECA（RPN伪精度）HFACS（四层主动vs潜伏）蝴蝶结bowtie（屏障三门）·变更分析IS/IS-NOT） HAZOP（引导词×参数=偏差）·鱼骨图（因果图·5M1E/6M·定性非定量须数据验证）·premortem（假设已失败倒推死因·死因配指标）·瑞士奶酪SCM（孔洞对齐汇合·主动vs潜在·STAMP互补）·LOPA（IPL五属性·f=f₀×∏PFD·共因失效）·5Whys（五是启发式·现场事实·倒读验证）·情景意识SA（Endsley三层L1-3·团队SA≠个体合计）·GSN安全论证（goal/strategy/solution·分解至证据·须评审）·CDM（回溯访谈·决策要求表）·CIT（问事件不问习惯·类目饱和）·PIR（结项数月·独立评估·效益兑现·无baseline不可评）·sensemaking（Weick七属性·合理性优于准确性）·STPA事前危害分析（STAMP·与CAST分工·安全涌现·控制动作五问·定性）·群体思维groupthink（八症状·沉默=赞成）·海因里希因果连锁（多米诺五因素M/P/H/D/A·移中间骨牌·过度归因人局限）、24Model事故致因模型（2层×4阶段·文化根源→体系根本→习惯间接→一次性行为+物态直接·换人不如换文化制度·二八定律·反向预防链·三层责任）·多agent失败三分类14模式·成功轨迹也有失败·致命与非致命分列·验证不足要加高层验证·自动归因不可当定论·原始trace不能只留摘要
module: RI
modules: RI,EI
version: 2.32.1
---

# RI · 经验复盘与持续改进（Reflection Intelligence）

> 本技能是 Personal AI OS 13 模块中 **RI（复盘智能）** 的载体之一（与 `wb-debug-loop` 调试复盘、`agent-guild` learnings 互补）。
> 方法论实拉（2026-11-07 实拉）：`github.com/poloplay0114/hard-won-claude-skills`（8 个从真实生产事故提炼的工程复盘技能，MIT）。

## 一、触发

- 任务完成或失败，需把经验变成下次更好的能力。
- 出现"看起来对其实不对"的偏差、误报绿、交接错位。

## 二、核心方法论（每条规则背后有事故）

1. **verification-discipline（证明对，而非看着对）**
   - 独立 oracle：用与生成者无关的渠道验证（如真实 Excel 打开而非库容忍）。
   - 绝不轻信自报结果：工具说自己成功 ≠ 真的成功。
   - 精确对账：数值/状态逐项比对，不留"差不多"。
   - 比较锚点：用已知正确样本作基准。
2. **handoff-protocol（与实现者协作不失控）**
   - 一句话结论：先给结论再给过程。
   -  phantom stall vs 真实失败：区分"卡住"与"已挂"。
   - 双向对账：双方状态互认，不假设。
   - 自曝假绿：曾报绿但实际未完成的，主动标注。
3. **engineering-economy（最小改动）**
   - 最小改动、最短测试、最佳特性。
   - 动手前先看外部世界（依赖/环境/契约）。
   - 先冻结契约（接口/§条款）再改实现。
   - 性能由基线断言守住。
4. **spec-citation（条款即公共 API）**
   - 编辑前 grep 活引用；语义锚点优于行号。

## 三、复盘报告模板

```

## 复盘：<任务>
- 预期 vs 实际：
- 根因（逐层追问到可改）：
- 应保留（做对的）：
- 应停止（踩的坑）：
- 可复用规则（写入 MI 的条例）：
- 改进建议（含是否需调 EI Guard / 提示词 / 工作流）：
- 证据（日志/产物/截图）：
```

## 四、护栏

- RI **可提议**改 Skills/提示词/规则/工作流，但**不得未经授权直接改系统核心配置**（模型路由、权限、Hook、MCP）。
- 改进项须经验证（在独立集测过）才升级为系统规则；未经验证不得自动生效。

## 五、无责复盘方法论（2026-11-07 第二轮实拉深化）

> 上轮 coverage 偏"工程纪律"（verification-discipline/handoff 等）；本轮补"仪式 + 方法 + 闭环"——复盘开成批斗会百次无用，须让人错也不会出大事的系统视角。

### 5.1 无责复盘（Blameless Postmortem）标准骨架
摘要 → 影响范围（量化：用户数/金额/时长）→ 时间线（从真实开始而非发现）→ 检测与响应 → 根因分析 RCA → 促成因素 → 经验教训 → 行动项。语言中性："什么条件允许了事件发生"而非"谁弄坏"。

### 5.2 根因分析三法
- **5 Whys**：连问五层到机制层（"人不仔细"不是根因，"流程允许 100% 直上"才是）。
- **故障树 FTA**：自顶向下拆解故障为与/或组合，定位关键路径。
- **排障树（LLM 适配）**：节点只问是非题，每步先看视图（span 树 / 三本账 / 版本标签）再动手，叶子全是止损动作；口诀"慢看段占比、错看责任层、坏看版本对齐、贵看三本账"，"当天有变更吗"是最高杠杆问题。

### 5.3 无责五问（Google SRE 落到 LLM 应用）
1. 什么坏了（现象+影响面，数字来自三支柱，非形容词）；
2. 为什么没能更早发现（哪信号该亮没亮）；
3. 为什么会发生（根因链到机制层）；
4. 怎么更快恢复（告警到止损实际用时）；
5. 怎么防止再发（行动项带责任人+验收，下次复盘开场先查上次闭环）。

### 5.4 行动项闭环（反模式预警）
- 必须有 **owner + 到期日 + 验证测试**（证明生产不再复现才算闭环）；无 owner=愿望，无日期=永不排期。
- 反模式：开成追责会（下次没人留真时间线）；行动项写"加强意识"（不可验收=不会发生）。
- 时效：事件后 24–72h 启动；MTTA/MTTR 按严重度分别跟踪趋势，而非混算均值。

### 5.5 与本章关系
上轮纪律 + 本节仪式方法 = 完整复盘；复用 §三 模板时按 5.1 骨架填、5.3 五问挖、5.4 闭环。

## 六、与 OS 协作

- 复盘产出 → **MI** 沉淀为"已验证经验"；可复用规则进长期记忆。
- 改进项（经验证）→ **AI** 调优 EI Guard / 提示词 / 工具顺序。
- 反复失败模式 → 回 **TI/DI** 重审方案。

## 七、复盘准入与行动项存活率（2026-11-08 r706C 实拉）（全文见 `references/down_RI_r706C_复盘准入与行动项.md`，零丢失）

本节全文已下沉至 `references/down_RI_r706C_复盘准入与行动项.md`，摘要：保留主题标题与关键判据，详情查存档文件。

## 八、复盘有效性用复发率验收 + 反事实语言门 + 替换测试（2026-11-08 r717C 实拉）

> 与 §七 分工：§7.1 准入触发器、§7.3/7.4 管**单条行动项**的动词与四种死法、§7.6 关闭三态；本节管**组织级有没有真的学到**（验收指标与季度仪式）、**复盘文档怎么写才不污染归因**（语言门 / 局域理性 / 主持中立），以及**无责与问责的可操作分界**。

### 8.1 ★验收指标是复发率，不是文档数或行动项完成率
- zakhassan 逐字："The most direct signal is incident recurrence rate — the fraction of incidents that represent a failure mode you've seen before. A genuine learning culture drives this number down over time."；前提是给事故打 `failure_mode` / `is_recurrence` 标签并按 90d 窗口查询（原文给出 PromQL 分子分母）。
- 配套三个量："action item closure velocity — the ratio of action items completed per quarter to action items opened. If this ratio is below 1.0, your backlog is growing and systemic debt is accumulating faster than you're paying it down"；"items older than 90 days without progress are a signal of organizational prioritization failure, not engineering failure"；心理安全用季度 1–5 脉冲 + 独立发言人数 / 出席人数衡量参与分布。
- 收口："The goal was never to have better postmortem documents."；"If your system design looks the same a year from now despite a year of postmortems, the learning culture is aspirational rather than real."；stackademic 交叉："repeat incident rate ... above 30%, your postmortems are producing documentation, not learning"，且"时间线凭记忆重建、根因停在症状"是典型坏味道。
- ⇒ **「行动项全关了但复发率不降」仍判复盘无效**；与 §7.4 分层：那条管单条存活，本条管组织级成效。落地：复盘台账必须带失效模式标签，季度算复发率 + 闭环速度比 + 90 天存量；写「本轮产出 N 篇复盘」不算成效证据。
- ★**单次复盘与季度学习复盘是两层**：zakhassan "A postmortem is incident-specific ... Individual incidents are noisy ... Treating each incident in isolation also makes it easy to miss patterns — the same class of failure appearing in different subsystems, the same type of action item that never gets implemented"；Learning review 每季度跑，把复盘语料当 "evidence about the state of the sociotechnical system, not just a collection of individual events"，议程五段（事故清单 / 模式分析含 "same root class appearing ≥2x" / 行动项审计含「上季被降优先级的项是否牵涉本季事故」/ 心理安全脉冲 / 前瞻风险）。反事实换框：不问 "what caused this?"，改问 "what would have had to be true for this incident not to happen?"，列**联合充分**的多个条件，按 generalizability 与 cost 挑干预组合 ⇒ "portfolio of interventions that would reduce the probability of this class of incident"。

### 8.2 ★反事实语言门 + 局域理性 + 主持中立（可机检）
- tinycto 逐字："Counterfactual reasoning—speculating about what people 'could have, should have, or failed to do'—is the most pervasive anti-pattern in incident postmortems. It is fueled by hindsight bias: knowing the outcome makes the failure seem obvious in retrospect."；"True blameless postmortems ban counterfactual language."
- 四条硬规则："Ban counterfactual words: Scrub words like 'could have', 'should have', 'failed to', 'carelessly', and 'inadvertently'"；"Reconstruct the local rationality: Map out the exact UI screens, alert notifications, and architectural assumptions present during the action"；改为问 "Given the information, dashboard signals, time pressure, and organizational tools available to the engineer at that exact second, why did their action make complete sense to them at the time?"；行动项要技术护栏（automated schema validation / read-only DB replays / CI-CD gating / IAM scoping）而非 "remind developers to be more careful"。
- **可机检**：tinycto "establish automated linting rules on postmortem markdown templates to flag words like 'should have' or 'human error'" + "Appoint trained postmortem facilitators outside the impacted team"；sph.sh "Hindsight bias in the timeline. Build it strictly from what each responder knew at the time, not from what the reviewers know now"；pmmilestone "Reconstruct the timeline first using logs, chat transcripts and pager data. Only then discuss what to do about it"、"Cap action items at five. A postmortem with 27 actions produces zero completed actions"、"Someone not directly involved in the incident" 主持。
- sph.sh 的复发实例：第一次复盘停在「谁 merge 的 + 测试覆盖率 should have caught it」，同类 bug 两个发布周期后由**另一个人、另一条代码路径**复发；第二次深入到「无幂等保证 / 无 dry-run / 两服务无共享锁」并加幂等键、dry-run、重复写告警，该类才不再出现。⇒ **措辞不是文风问题，是会不会找到真因的因果开关**。

### 8.3 ★替换测试：无责与问责的可操作分界
- sph.sh 逐字："The substitution test is the hinge. It comes from James Reason's work and was popularized in Dekker's Just Culture. Would another competent person, with the same information and the same pressures, likely have made the same choice? If yes, the problem is the situation, not the person, and you stay in blameless analysis. If a reasonable peer clearly would not have, you have moved toward genuine recklessness, and the accountability path applies."；且 "Even then, the system learning still happens; an accountability case does not excuse the organization from fixing the conditions."
- PagerDuty 的诚实修正："perfect blamelessness is unrealistic, because human bias toward attribution does not vanish on command. They prefer 'blame awareness'"，模板**刻意不设「谁造成事故」字段**，响应者只以角色出现（"the on-call engineer" / "an unspecified responder"），名字不作为归责载体。
- 其余可复用动作：pmmilestone "Highlight near misses as well as full incidents. A caught-in-canary bug carries the same lessons at a fraction of the cost"、"Read old reports before writing a new one. Half the time the current incident is a variant of a past one, and the past report has the fix"、"Repeat incidents are review failures, not incident failures"。
- ⇒ 与 §7.5「无责 ≠ 无人负责」互补：那条是原则声明，本条给**判定测试**。落地：复盘模板 + 禁用词 lint + 当事者视角时间线 + 局域理性栏 + 场外主持人；是否转问责由替换测试裁定，不靠主持人直觉。
- 判非：§7.2 三分、§7.3 动词门、§7.4 四死法、§7.6 三类关闭态均不重复；全库 `替换测试` / `局域理性` / `local rationality` / `facilitator` / `repeat incident` / `near miss` 词边界 0 命中；`复发率` 仅 `wb-debug-loop` KB「按症状分诊导致复发率统计不出来」（不同命题）。

## 九、来源（2026-11-07 首拉 / 2026-11-08 r706C、r717C 增补）

- github.com/poloplay0114/hard-won-claude-skills（verification-discipline / handoff-protocol / engineering-economy / spec-citation / cache-discipline / ui-station-delivery，MIT，2026-08）
- 互补：本仓 `engineering/wb-debug-loop`（调试复盘）、`agent/agent-guild`（learnings 台账）

### 本轮深化来源（2026-11-07 实拉，无责复盘）
- blameless.com/blog/incident-retrospective-postmortem-template（无责复盘标准模板）
- itoc360.com（MTTA/MTTR 指标 + blameless 模板骨架）
- aiknowledge.cn/article/75075（排障树 / 无责五问 / LLM 适配）
- renrendaima.com/wap/article/2354.html（无指责 Postmortem / 5 Whys / FTA）
- yisu.com/zixun/1107281.html（运维事后分析结构）

### 2026-11-08 r706C 增补来源（逐字核验，双独立域交叉）

- sre.google/sre-book/postmortem-culture/（Ch.15：postmortem 定义、三个主要目标、客观触发清单、「define postmortem criteria before an incident occurs」、any stakeholder may request、blameless 假定人人善意且按当时信息做了正确的事、「You can't 'fix' people, but you can fix systems and processes」）
- sre.google/workbook/postmortem-culture/（好复盘五特征：Ownership/Prioritization/Measurability/Preventative action/Blamelessness；"A postmortem with no action items is ineffective"；Promptness 一周内传阅、长日志摘要+原文链接；Missing context / Key details omitted 反面案例）
- sre.google/static/pdf/Anatomy_Of_An_Incident.pdf（AI 需 owner 与 deadline、时间线六时点、live document 事中记录、"Events should be analyzed in order to draw conclusions, not simply recounted"、最大范围共享）
- incident.io/blog/why-post-mortem-action-items-die（2026-04-16，WebFetch 全文：四种死法 + 第五种系统性问题、结果动词 vs 过程动词、"Blame is backward-looking. Accountability is forward-looking."、follow-up ritual 常设问题、closing 是 deliberate act、显式降优先级、让闭环可见）
- incident.io/guide/learn-and-improve/incident-reviews（Contributors / Mitigators / Risks and learnings 三分、recency bias 与 soak time、二阶效应、行动项与严重度成比例）
- incident.io/blog/sre-incident-postmortem-best-practices（postmortem=artifact vs incident review=会议、文档应会前存在；blameless 不是无后果；语言对照表；psychological safety）
- incident.io/blog/why-do-post-mortem-action-items-fail-how-to-make-incident-follow-ups-actually-get-done（动词对照表全量、系统性升级五步公式、"we're assigning ownership of the fix, not responsibility for the incident"）
- 判非：§5.4 已有的 owner+到期日+验证测试、§5.2 的 5 Whys/FTA/排障树、§5.1 无责骨架与量化影响均不重复落地；`wb-agent-evaluation` 的评测有效性、`wb-debug-loop` 的调试六道门亦不在此重落。

### 2026-11-08 r717C 增补来源（逐字核验，四独立域交叉）

- zakhassan.com/blog/building-a-learning-culture-from-incidents-beyond-blameless-postmortems（2026-05-07，Staff SRE；incident recurrence rate 定义 + PromQL 90d 查询、closure velocity <1.0、>90 天无进展是优先级失败、季度 Learning Review 五段议程与模板、反事实分析「what would have had to be true」、供应商故障专门节、"The goal was never to have better postmortem documents"；WebFetch 全文逐字）
- tinycto.tv/learn/blameless-postmortem-counterfactual-bias（counterfactual 是最普遍反模式、hindsight bias、禁用词表 could/should have/failed to/carelessly/inadvertently、局域理性重构原问句、latent traps、技术护栏型行动项、markdown 模板 lint、场外 facilitator、Dekker Safety Differently；WebFetch 全文逐字）
- sph.sh/en/posts/blameless-culture-postmortem-thinking（2026-06-21；Dekker Old/New View、Allspaw second story、替换测试 James Reason / Just Culture、PagerDuty blame awareness 与 unspecified responder、无「谁造成事故」字段的模板、时间线 hindsight bias、双收费 bug 两次复盘实例、行动项只改系统；WebFetch 全文逐字）
- pmmilestone.com/encyclopedia/post-incident-review（时间线先用 logs/chat/pager 重建再讨论、行动项上限 5 vs 27、owner+due date 进日常 tracker、near miss 同等价值、场外主持、5 工作日内、"Repeat incidents are review failures"、读旧报告；WebFetch 全文逐字）
- blog.stackademic.com/your-incident-postmortem-process-is-probably-making-your-team-worse-heres-the-data-3092c9005ad2（交叉佐证：repeat incident rate >30% = 产出文档非学习、行业 35–50%、凭记忆重建时间线 / 根因停在症状 / 行动项无人认领四坏味道；WebSearch 结果全文）
- 判非：r706C 的 SRE/incident.io 七源（准入触发器 / 三分 / 动词门 / 四死法 / 三态关闭 / soak time）不重复；本节只补「组织级有效性度量 + 语言门 + 替换测试」三维。豆包自留地 WB 0 落地。

## 十、控制结构视角的复盘：CAST 把「事件链」换成「约束为何没被执行」（2026-11-11 r734B 实拉，五独立域交叉）

> 与 §七（准入触发器／贡献三分／动词门／四死法／三态关闭）、§八（复发率验收／反事实语言门／替换测试）分工：那两节是**流程与语言层**；本节是**因果模型层**——用什么结构解释事故，决定复盘能问出哪些问题。CAST/STAMP 在 §七「拒绝单一根因」之上给出可操作的结构载体。
- **r734B-1 ★复盘单位是控制结构，不是失效事件；安全是控制问题不是可靠性问题**：ScienceDirect《Learning from non-failure of Onagawa nuclear power station》(2020-12) 逐字 "STAMP consists of three principles: **safety constraints, hierarchical safety control structures, and process models**"；"accidents are viewed as **violations of system safety constraints and inadequate or ineffective control in enforcing safety constraints**"；"**There is no single root cause for accidents, and safety becomes a control problem where the goal of control is to enforce safety constraints**"；MIT Munekata 论文逐字 "STAMP **models safety as a control problem rather than the traditional view of safety as a reliability problem**"、"STAMP asks **why certain safety constraints were not enforced in the system**"、"It is much easier to blame the operators than to look at the confounding factors that may lead to human behaviors"。判据：① 复盘问题从「哪个组件／谁失效」改成「哪条约束、由谁负责执行、为何没执行」；② 停在找到 failure event 就写行动项，等于把症状当原因；③ 与 §7.2「贡献／缓解／风险三分」互补——三分是分类词汇，控制结构是因果骨架，两者要同时用。
- **r734B-2 ★CAST 九步里第 6 步是核心，且必须逐层上溯；它是分析方法不是调查技术**：MIT smadnick《Cyber Safety》(2014-07) 表 2.3 逐字 "Moving up the levels of the hierarchical safety control structure, establish how and why each successive higher level control **allowed or contributed to** the inadequate control at the current level"；引用 Leveson 原文 "**fully understanding the behavior at any level of the sociotechnical safety control structure requires understanding how and why the control at the next higher level allowed or contributed to the inadequate control at the current level**"，并明写 "This step is the core of CAST analysis ... **This is in contrast to Chain of Events Model where the focus is on a failure event and analysis stops once a failure event is identified**"；MIT dspace 118131 逐字给出第 6 步的二选一归因 "either the responsibility for enforcing it **was never assigned** to a component ... or a component ... **did not exercise adequate control**"，以及人的决策须按四类解释（当时可得信息／缺失信息、behavior-shaping mechanisms、value structures、process models 缺陷及其成因）；同篇 "**CAST is not designed to be a linear process**"（MIT smadnick 亦写 "these steps can be carried out in **any order**"）；Munekata 原文 "CAST is an **analysis method, not an investigation technique** ... used to help identify what questions should be asked and what system design recommendations can be implemented"。判据：① 复盘模板须列出控制结构各层的角色／职责／控制动作／反馈通道，缺反馈通道就没法解释「为何上层没发现」；② 行动项若只落在物理层（修那个坏部件），等于跳过了第 6 步；③ 九步可按任意顺序迭代，做成线性 checklist 会丢掉「上层允许」这个主要结论；④ 与 §8.2「反事实语言门」互补：语言门管措辞（防后见之明），第 6 步管归因方向（防停在人）。
- **r734B-3 ★时间维度独立成一步：控制结构随时间向高风险态迁移**：MIT smadnick 表 2.3 第 8 步逐字 "Determine the dynamics and changes in the system and the safety control structure ... and any **weakening of the safety control structure over time**"；"**Most accidents/incidents occur when a system migrates towards a higher risk state over time.** Understanding the dynamics of this migration towards less safe and secure environment will help with implementing appropriate countermeasures"；MIT dspace 122433 逐字 "CAST ... provides the ability to examine the entire sociotechnical system design to identify the weakness in the existing safety control structure and to identify changes that will not simply **eliminate symptoms but potentially all the causal factors, including the systemic ones**"；MIT Soma 矿难论文逐字 "the interactions in the system components and their changing nature during the course of the accident"、且在数据高度不确定／缺失时仍可给出预防建议。判据：① 复盘模板加一问「事故前 6–12 个月，哪些变更／降本／角色调整削弱了这条控制与反馈」，只重建事发当天时间线不算完成第 8 步；② 与 §8.1「复发率按 90d 窗口」互补——那条是组织级结果指标，本条是单次复盘必须重建的结构演化；③ 数据不全不等于不能复盘：约束执行链可从职责与反馈缺口推出（Soma 案例），但须显式标注证据强度，不得把推断写成事实。
**提升层**：工作流（复盘模板与归因结构）+ 可复用 Skill。触发词：CAST、STAMP、safety constraints、hierarchical safety control structure、process model、control loop feedback、chain of events、migration to high-risk state、上层允许、分析而非调查、九步非线性、约束未分配。
**判非（本轮独立机检，登记不落地）**：`CAST`／`STAMP` 经 **grep -w 词边界** 全库 SKILL.md **0 命中**（初始 7／10 命中全为 `broadcast`／`timestamp` 等子串噪声，已剔除）；`safety control structure`／`hierarchical control`／`chain of events`／`migration to a high-risk`／`an analysis method, not an investigation technique` 均 0 命中；`safety constraints` 1 命中位于豆包自留地 `wb-context-compressor`（语义为「给 SKILL.md 加 Safety Constraints 节」的工程约定），与事故因果模型无关，WB 按纪律 **0 落地**该文件；`sre.google` / `incident.io` 七源（r706C）与组织级学习度量四源（r717C）不重复立论，本节只补系统论因果模型这一层。

### 2026-11-11 r734B 增补来源（逐字核验，五独立域交叉）

- `web.mit.edu/smadnick/www/wp/2014-07.pdf`（MIT Sloan《Cyber Safety: A Systems Thinking and Systems Theory Approach》，**WebFetch 返回 application/pdf 二进制被丢弃**；改用 `curl` 200 取回 4,938,180B，Python 从 PDF stream 提取 282,723 字符，逐串命中 `nine step`×2、`hierarchical`×30、`migrat`×10、`Chain of Events`×1、`safety constraints`×12；WebSearch 快照取回表 2.3 九步原文与第 6 步 Leveson 引句）
- `www.sciencedirect.com/science/article/abs/pii/S2590123020300931`（2020-12《Learning from non-failure of Onagawa nuclear power station》；WebFetch 200 全文逐字：STAMP 三原则、violations of safety constraints、no single root cause、CAST 九步、"shift away from assigning blame"）
- `sunnyday.mit.edu/theses/Munekata-thesis.pdf`（MIT 学位论文《Safety in US Air Force Tandem Seat Pilot Training Applying STAMP Processes》；WebSearch 快照逐字："STAMP models safety as a control problem rather than ... reliability problem"、"CAST is ... an analysis method, not an investigation technique"、"control structures are drawn with information flowing to and from the control authority"、CAST 五步；`curl` 该 PDF **000 超时**，如实登记为快照取证）
- `dspace.mit.edu/bitstream/handle/1721.1/118131/1051211763-MIT.pdf`（MIT《Systems Theoretic Accident Analysis of an Offshore Supply Vessel Collision》§2.5；WebSearch 快照逐字九步 + 第 6 步二选一归因 + 人的决策四要素 + "CAST is not designed to be a linear process"）
- `dspace.mit.edu/bitstream/handle/1721.1/122433/1120721284-MIT.pdf` + `dspace.mit.edu/bitstream/handle/1721.1/126555/...`（MIT 铁路／Soma 矿难 CAST 案例；WebSearch 快照："The use of CAST does not lead to identifying single causal factors"、"not simply eliminate symptoms"、数据不确定下仍可给预防建议）· `qmro.qmul.ac.uk/.../Huang_Huayi_PhD_Final_111115.pdf` + `repository.lboro.ac.uk/.../16955600.pdf`（交叉佐证九步清单与 "steps can be carried out in any order"）

## 十一、复盘文化的有效性度量：完成的行动项、事前触发条件、以及会奖励沉默的指标（RI · r738C 2026-11-11 实拉，五独立域交叉）

§八给单篇复盘的语言门与行动项可验收动词，r717C 给复发率验收。本节处理另一层：**这一整套复盘机制本身有没有在起作用**。判断依据不在文档写得多完整，而在组织是否把结论变成改动，以及度量会不会反过来抑制上报。

- **（r738C-1）触发条件必须事前定义，否则"要不要写复盘"变成事后裁量**。Google SRE 官方五类触发：用户可见停机/降级超阈、任何数据丢失、on-call 介入（回滚/切流）、解决时长超阈、监控失效（通常意味着人工发现）；并明确 "It is important to define postmortem criteria before an incident occurs so that everyone knows when a postmortem is necessary."，且 "any stakeholder may request a postmortem for an event"。判据：① 阈值写进规则、事故前生效；② 触发是客观条件匹配，不是负责人判断"这次算不算严重"；③ 存在"任何人可提请"的旁路，否则边界事件会被静默降级（与下面 days-since 计数器同族）。与 §八「行动项可验收动词门」分工：那条管单条行动项怎么写，本条管整场复盘该不该开。
- **（r738C-2）有效性看行动项完成率，不看产出篇数；复发率与完成率是两个不同的量**。官方口径下 "A postmortem with no completed actions is a story."，Ben Treynor Sloss 引句 "To our users, a postmortem without subsequent action is indistinguishable from no postmortem."；行动项须 owner / priority / 真实日期 / 可外部验证的终态、并与功能需求进**同一个 backlog**（"file every action in the same tracker as other engineering work so it competes openly for time"），"improve" / "make better" 一类动词视为未写完。按 30/90 天跟踪关闭率；社区口径给出 85% 目标、并指出低完成率比不写更糟（制造改善幻觉）——该阈值为第三方立场、登记不作硬指标。判据：① 复盘质量报告至少并报"关闭率（30/90 天）"与"重复事件数"两栏；② 复发率是**结果**指标（同一事故是否再来），完成率是**过程**指标（结论是否兑现），只报前者会漏掉"改了但没改对"；③ 与 r717C 复发率验收分工明确，本条不重复立论。
- **（r738C-3）少即是好的计数器会奖励沉默；失效早信号要在文档里查得出来**。"days since last incident" 只有"时间过去且没申报"这一种改善方式，会导致边界事件被改叫"只是告警"、延迟申报、降级严重度、近失不记录；替代指标组：首次信号到申报时长、近失上报数、有书面复盘的事故占比、复盘行动完成率，且"近失上报数上升"应读作信任上升而非安全变差。官方与二手共同列出的失效早信号：行动项永不关闭、只复盘客户可见事件、时间线含糊、无人愿当主持、只有当事组读过、发布严重滞后、重复事件。领导行为侧：不因某人复盘频繁而污名（"A team with many reviews may simply be honest. A team with none may be hiding."）、未评审的复盘等于没写过。判据：① 任何"越低越好"的安全指标先问"它能不能通过不报来变好"；② 复盘篇数不得进个人绩效；③ 每季度抽查近 N 篇看七个信号，比统计总篇数有用。

**判非**：`second story` / 反事实语言门 / 替换测试 / 复发率验收已由 r717C 落地 §八，CAST/STAMP 由 r734B 落地 §十，本轮 **0 复用**，只补组织级有效性度量这一层。窄串 `30 and 90 days` / `same backlog` / `postmortem of postmortems` / `time from first signal` / `unreviewed postmortem` / `days since last` / `Wheel of Misfortune` 全库 0 命中；`85%` 10 命中经查为其他语境的泛数值，不与本轮立论冲突。

### 2026-11-11 r738C 增补来源（五独立域交叉，逐字核验）

- `sre.google/sre-book/postmortem-culture/`（Google SRE 官方第 15 章，**WebFetch fetch failed 如实登记**；由 `landing.google.com/sre/book/chapters/postmortem-culture.html` 官方镜像搜索快照逐字：primary goals / contributing root cause(s) / 五触发器 / "You can't 'fix' people, but you can fix systems and processes"）
- `landing.google.com/sre/workbook/chapters/postmortem-culture/`（Google SRE Workbook 第 10 章，搜索快照逐字：坏复盘失败模式 / 案例三年后同类事件 blast radius 缩小；WebFetch 同样 fetch failed，登记）
- `www.safeguard.sh/resources/blog/blameless-postmortem-template`（2026-10-18 一手 WebFetch 200 全文逐字：八字段模板含 What went well / Where we got lucky / Review questions / "A postmortem with no completed actions is a story." / "Report the completion rate to leadership."）
- `centerconsulting.com/code-library/concepts/blameless-postmortem`（2026-06-08 校验，一手 WebFetch 200 全文逐字：first story / second story / 航空医疗起源；仅用于判非，未落地）
- `www.safeguard.sh/resources/blog/why-a-days-since-last-incident-counter-backfires`（独立一手快照逐字：计数器反向激励 / 替代指标组）+ `www.safeguard.sh/resources/blog/reinforce-blameless-postmortem-culture-leaders-guide`（早信号 / 不污名化 / 未评审等于没写）+ `busfactor.tech/blog/blameless-postmortem-template`（Treynor Sloss 引句 / same backlog / verifiable end state / 30-90 天关闭率）+ `dev.to/senthil_kr/blameless-postmortems-a-leaders-guide-to-learning-from-incidents-10c0`（七个失效信号）+ `techblueprints.in/devops/monitoring/incident-management/postmortems`（85% / 30% 阈值，社区立场登记）

## 十二、把"决策质量"与"结果质量"分成两栏：结果偏差、决策时间线与无事故样本（RI · r742C 2026-11-14 实拉，四独立域交叉）

§八 r717C 立了反事实**语言门**（禁 could/should have、局域理性、替换测试），§十一 r738C 立了**组织级有效性度量**（完成率/复发率/计数器反激励）。本节处理一个更靠前的判据：**复盘在评价一个决策时，评价对象到底是不是那个决策**。若用结果给决策打分，前两节的机制再完备，结论仍会被运气改写。

### r742C-1 ★结果偏差是独立偏差，不是后见之明的另一种说法
Identec Solutions《Incident Analysis: Understanding Biases and Improving Investigations》（2026-07-20）逐字："**Outcome bias occurs when people judge a decision primarily by its result rather than by the information and reasoning available at the time.** This bias is especially problematic because **good decisions do not always produce good outcomes, and poor decisions do not always produce bad outcomes**. Randomness, uncertainty, and external factors can influence results."；两支海上维护队同样信息、同样风险评估流程，一队平安一队设备伤人，"Because investigators focus on the negative outcome, they may conclude that the second team's decision was flawed. However… the decision-making process itself may have been entirely reasonable."；官方结论逐字："**A robust incident analysis evaluates the quality of decisions independently of their outcomes.**"。Thinking Bugs 引 Baron & Hershey（1988, *JPSP*, "Outcome Bias in Decision Evaluation"）逐字："showed that **identical decisions were rated differently once people learned good versus bad outcomes**. Participants still cared about process information when it was available, but **outcome knowledge systematically shifted evaluations** — evidence that results leak into judgments of decision quality even when they should be held constant."；同一页明确分工："Hindsight makes the past feel more predictable. **Outcome bias uses the known result to grade whether the decision was competent.**"。
- 判据：① 复盘报告模板强制两栏——「决策质量（按决策时可得信息、备选方案、风险定级、假设披露评）」与「结果质量（实际影响、含运气）」，**结果不得自动回写前一栏**；② 用"结果翻转测试"自检：若同一决策换成好结果，我的评语会不会变？会变即结果偏差在起作用；③ 两本账（Thinking Bugs 逐字 "Two ledgers: **quality of choice, and new information from the result**"）——结果只作为"关于世界的新信息"入第二本账，用于更新规则，不用于评级；④ 高风险决策在结果到达**之前**写下理由与概率，否则事后无法重建过程（与 `ti-critical-reasoning` 的 belief audit 交接）。与 §八 r717C 分工：那条管**措辞 lint**（could/should have），本条管**评分对象分离**；与 §十一 r738C 分工：那条管整套机制有没有效，本条管单次决策怎么被评。

### r742C-2 ★三种偏差各需不同纠正动作，合谋会造出一条误导叙事
Identec 逐字把三种偏差并列：**Hindsight bias**（"view an event as having been more predictable after it has occurred"，纠正 "investigators should **reconstruct events chronologically and evaluate decisions using only information available before the incident occurred**"）、**Outcome bias**（纠正＝"evaluates the quality of decisions independently of their outcomes"）、**Fundamental attribution error**（"overemphasise personal characteristics or individual mistakes while **underestimating situational and organisational influences**"，纠正清单：Excessive workload / Inadequate staffing / Poorly designed procedures / Equipment limitations / Production pressures / Organizational norms）。同页逐字给出三者合流后的产物："Together, these biases create a **misleading narrative**: The hazard was obvious. The decision was poor. The individual caused the problem."；后果逐字"**retraining an employee may have little impact if the real issue involves procedural complexity, inadequate staffing, or flawed equipment design**"。Cybermaniacs 独立交叉逐字："Hindsight bias harms incident learning **in two ways**. First, it encourages blame… Second, it creates **shallow corrective action**."。
- 判据：① 复盘模板按三列分别记录「事前可知性」「结果是否影响评级」「是否只归到个人」，任一列为空即调查不完整；② 行动项若只有"再培训 / 提醒更小心 / 纪律处理"，触发 §7.3 动词门之外的**归因门**：回到工作量、编制、流程设计、设备、生产压力、组织规范六项找系统因；③ 时间线严格按"当时每人所知"重建（§八已有此纪律），本条补的是：**它只解决 hindsight，解决不了 outcome bias 与归因错误**，三者不可互相顶替。与 §十 r734B CAST 分工：CAST 分析控制结构为何没执行，本条约束调查者自身的认知偏差。

### r742C-3 ★技术时间线回答不了"系统为何有能力这样做"；没出事的样本也要复盘
Cybermaniacs（2026-10-26）逐字："A technical timeline answers questions such as: When did the agent begin the activity? Which identity or credential did it use? What tools did it call?… **They may not explain why the system was capable of doing it. That requires a decision timeline**: Why was the use case approved? Which assumptions supported the decision? Who believed the access was necessary? Why was a safeguard reduced? What compensating controls were expected? **Who accepted the remaining risk?** What evidence was available at the time? … When did the practical use move beyond the original approval?"；"A **bare approval** tells investigators that someone clicked a button. A **concise rationale** shows what they believed they were approving."；NIST AI RMF 逐字："calls for organizations to document system objectives, application scope, expected benefits and costs, human oversight, knowledge limits, and risks or impacts across the lifecycle"。决策环境重建清单逐字十一项：information available at the time / information that was missing / uncertainty understood / assumptions that appeared reasonable / competing priorities / time and commercial pressure / role and authority / previous experience / advice received from other teams / confidence in technical controls / perceived consequences of delaying the work。
- **无事故样本**：同页逐字"Organizations need to **assess decision quality separately from outcome quality**. A good decision should be evaluated according to whether the person: used appropriate information; surfaced important assumptions; considered affected people; followed applicable decision rights; sought relevant expertise; identified material uncertainty; applied proportionate controls; documented the rationale; **defined conditions for reassessment**."；"Agentic systems can strengthen this pattern because **many unsafe decisions will initially produce useful results**. Broad access may make the agent more effective. Reduced review may increase throughput… **The absence of immediate harm becomes evidence that the decision was good. This is how weak decisions gain legitimacy.**"。Thinking Bugs 独立交叉："**unexamined wins teach luck as skill**"、"reviews that **hide the final score until the process is graded**"、"In postmortems, **label luck explicitly** before you change the playbook"。
- 判据：① 复盘准入不得只挂负面结果（§7.1 触发条件之外补一条"成功但绕过了控制"的抽样复盘），否则"没出事"会持续给弱决策发通行证；② 每个具名批准留**理由**而非 boolean，`why are you doing this` 类问题作 cognitive forcing function（同页逐字 "interrupts automatic action long enough… to articulate the objective, assumptions, boundaries, and expected consequence"）；③ 决策记录须含"什么变化会触发重新评估"，否则批准时成立的假设在用途漂移后无人复核；④ 评"某次没出事的绕行是否可接受"时**先隐藏结果**评过程，再揭结果。与 §7.1 分工：那条管"要不要开复盘"（事前阈值），本条管"复盘调查哪条时间线、哪些样本该进池"。

### r742C 来源与判非（逐字核验，2026-11-14）
- `www.identecsolutions.com/news/incident-analysis-understanding-biases-and-improving-investigations`（2026-07-20, Mark Buzinkay，WebFetch 200 全文逐字：三偏差定义/两维护队案例/A robust incident analysis evaluates…/误导叙事三句/最佳实践七项）— 一手全文
- `cybermaniacs.com/cm-blog/the-incident-started-before-the-ai-agent-took-action`（2026-10-26，WebFetch 200 全文逐字：决策时间线 12 问 / bare approval vs concise rationale / NIST AI RMF / hindsight 两危害 / outcome bias 与 weak decisions gain legitimacy / 决策质量九项清单 / cognitive forcing function / 决策环境十一项）— 独立域一手全文
- `thinkingbugs.com/outcome-bias`（WebFetch 200 全文逐字：Baron & Hershey 1988 *JPSP* 同一决策不同评分 / hindsight 与 outcome 分工 / 两本账 / hide the final score / label luck / unexamined wins teach luck as skill）— 独立域交叉（含 doi 10.1037/0022-3514.54.4.569 原始出处）
- `biascodex.com/hindsight-bias`（WebSearch 快照逐字：decision journals / 区分 'signals we missed' 与 'noise that became signal only in retrospect' / Fischhoff 1975 与 Roese & Vohs 2012 文献）＋ `sciencewalk.blog/what-is-the-i-knew-it-all-along-phenomenon`（WebSearch 快照，decision journal 与 consider-the-opposite）— 两独立域背景交叉，立场登记
- **判非**：`outcome bias` / `fundamental attribution` / `Baron and Hershey` / `Hershey` / `decision timeline` / `decision rationale` / `bare approval` / `decision quality` / `two ledgers` / `reassessment` / `cognitive forcing` / `lucky win` / `label luck` 全库 SKILL.md **0 命中**；`hindsight bias` 2 命中＝本技能 §八 r717C 的**反事实语言门**（tinycto 引句）与 `meta/ti-critical-reasoning` 的 belief audit（记录预测是复盘输入），均为**语言/前置记录层**，本轮取的是**评价对象分离与决策时间线层**，明确分工不重述；`near miss` 1 命中＝r717C「near misses 同等价值」，本轮不重复该结论，只在"无事故样本"下另立"绕过控制但成功"这一不同命题。co-learn 台账 `outcome bias` / `decision timeline` **0 命中**，`hindsight bias` 6 命中经查均属 r717C 语言门语境。豆包自留地 WB 0 落地。
- **未采纳**：Baron & Hershey 实验的具体效应量与样本数（二手转述，不冒充原始论文直读）、HRM 绩效制度设计（超出 RI 复盘技能边界）、NIST AI RMF 完整框架（只取"记录目标与理由"这一条）。A/B 两轮结论一律不复用。

## 十三、让跨事故模式可见：severity 与 taxonomy 分工、起步标签 schema、标注自带证据等级（RI · r746C 2026-11-14 实拉，四独立域交叉）

> §8 用复发率验收单次复盘有没有产生学习，§11 管计数器会不会奖励沉默，§12 管决策与结果分栏。本轮补的是**复盘产物如何变成可检索、可聚合、可核验的组织资产**——单个复盘讲一个故事，五十份打了标签的复盘才说明该往哪投。

### r746C-1 ★ severity 管响应，taxonomy 管学习；只按严重度排序看到的是紧急度不是失效生物学
Incident Index《Incident Taxonomy and Tags: Reporting Without Gaming Metrics》逐字："Severity ... answers '**how urgent and how bad right now?**' A taxonomy answers '**what kind of failure was this, where did it live, and what do we want to learn across quarters?**'"；"Teams that only sort by severity see trends in **urgency, not in failure biology**."；"**Keep severity for response policy**: paging, comms cadence, post-mortem requirement. **Keep taxonomy for learning**: which services repeat, which dependency classes burn time, where detection lagged." 同一事故可 "SEV2 for response while tags capture 'database failover' and 'vendor API throttle' as facts for analytics"。季度汇总逐字 "top three failure modes, detection gaps, customer-affected hours, and remediation backlog health"，图表须 "sourced from the same canonical tags"。
- **判据**：复盘模板把两轴拆开——severity 只驱动响应动作与是否必须复盘；taxonomy（子系统/触发因 vs 贡献因素/失败模式/检测来源/客户可见与否/地域租户范围）驱动跨季度检索与投资。两者不可互相替代，更不可用 severity 当学习分类。与 §12 r742C-3「决策时间线」分工：那条重建单次决策的理由链，本条建立**跨事故可比的事实字段**。

### r746C-2 ★ 起步 schema 5–8 字段 + 四个反模式 + 季度把一条模式转成带 owner 的路线项
Safeguard《How should you tag past incidents so patterns become visible?》（Safeguard Security Team，Last reviewed 2026-10-19；转述 Google SRE Book 第 15 章「复盘完成评审后加入组织历史事故库」与 SRE Workbook「mature postmortem cultures often add **machine-readable tags** and other metadata for downstream analytics」）逐字："**One incident tells you a story. Fifty tagged incidents tell you where to invest.**" 起步八字段：detection source（自有监控/客户/合作方/研究者/审计）／cause class（访问控制/依赖/配置/构建发布/流程缺口/第三方）／affected area／severity／time to detect（分桶）／time to contain／action types（prevent/detect/mitigate）／status。设置六步：选单一可检索仓库→字段做**下拉**（"Free text produces twenty spellings of the same cause"）→回填过去一年→**标签进复盘关闭检查单**（"no postmortem is closed without them"）→每季度按 tag 计数看 top cause class 与最慢 detection source→"Turn one pattern into a roadmap item, with an owner"。四个反模式逐字：**Too many tags**（"Five to eight fields is plenty"）／**Tags as blame**（"Never tag a person. Tag the system and the control"）／**Counting incidents as a score**（"More incidents recorded can mean a healthier reporting culture, not a worse system"）／**One cause per incident**（"Allow multiple cause classes. Google's guidance speaks of contributing causes in the plural"）。近失也要打标，但用单独 severity/type 值以便与完整事故对比。Incident Index 独立补治理："**Assign owners for the taxonomy itself. When services are renamed, migrate tags or map old values explicitly**"、"Prefer **stable enums over clever synonyms**"、若领导只奖"更少事故"就会 "misclassify severity or avoid filing"。
- **判据**：① 标签字典是**受控枚举且有人负责**，服务改名必须迁移旧值或显式映射，否则跨期对比静默断裂；② 标签是复盘关闭门（缺标签不算关）而非事后补录；③ 季度聚合必须落到一个带 owner 的路线项，只出图表不算闭环；④ 禁用"事故数"当绩效（与 §11 r738C-3「奖励沉默的计数器」同向，本条给出**标签层的抗博弈设计**：tag 系统与控制、不 tag 人、允许多因）；⑤ 近失单独取值，别与完整事故混在同一桶。

### r746C-3 ★ 标注本身要带证据等级：已知 vs 潜在 + 原文锚点
AI Incident Database 官方 GMF taxonomy（Goals, Methods, Failures；maintainer Nikiforos Pittaras / contributor Sean McGregor，SafeAI 2023 workshop paper）逐字：它是 "a **failure cause analysis taxonomy** for AI systems in the real world, interrelating the goals of the system deployment, the system's methods, and likely technical causal factors"；设计动机之一是公开事故报告 "which may **lack details and technical information**"／"noisy, low-information documents"。结构为**三个互相关联本体**（AI System Goals／AI Methods and Technologies／AI failure causes），每条标注强制配三件："**Confidence modifiers (known and potential)**, corresponding to the degree of certainty of the annotator"／"**Text samples** from the incident report relevant to the assigned label, which **ground each the classification to supporting text data**"／"**Free comments**, where the annotator may provide their rationale, evidence, sources"。检索相似事故时会带出历史标注、示例文本片段与标注者理由，以弥补报告细节缺失。
- **判据**：任何标签都必须能回答"这是观察到的还是推断的"以及"报告里哪句话支撑它"。**没有原文锚点的标签不得进入跨事故统计**——否则聚合出来的是标注者的猜测分布，不是失效模式分布。三本体结构提示标签维应覆盖「目标／方法／失效因」而非只标后果。与 §10 r734B-3「数据不全须标证据强度、不得把推断写成事实」同构，本条把它落到**标签粒度并给出可机检字段**（confidence modifier + text sample）。与 §8 r717C「复发率按 failure_mode/is_recurrence 打标」分工：那条定义验收指标，本条定义**标签数据的可信度与可核验性**。

### r746C 来源与判非（逐字核验，2026-11-14）
- `safeguard.sh/resources/blog/tag-past-incidents-so-you-can-search-and-spot-patterns`（Safeguard Security Team，Last reviewed 2026-10-19；WebFetch 200 全文逐字；其引 Google SRE Book《Postmortem Culture》与 SRE Workbook《Postmortem Culture》属**二手转述**，如实登记，未冒充 Google 一手）— **第一独立域（厂商实践一手，含官方二手转录）**
- `incidentdatabase.ai/taxonomies/gmf`（Responsible AI Collaborative / AIID 官方 taxonomy 页；WebFetch 200 全文逐字；外链 SafeAI 2023 workshop paper CEUR Vol-3381/17.pdf）— **第二独立域（学术/官方分类法一手）**
- `incidentindex.com/guides/incident-taxonomy-tags-reporting`（Incident Index；WebFetch 200 全文逐字：severity vs taxonomy、useful dimensions、anti-patterns、rollups、governance）— **第三独立域（产品方指南，立场登记）**
- `hireunderstudy.ai/blog/incident-postmortem-knowledge-capture`（WebSearch 快照逐字：postmortem graveyard、tag everything、决策树提取进 runbook、双向链接、runbook 更新内建进复盘流程）＋ `incidentdatabase.ai/es/taxonomies/csetv0`（CSETv0 字段与分布快照）— **第四独立域交叉（产品博客/镜像，不作结论唯一来源）**
- **判重**：`machine-readable tags` / `detection source` / `cause class` / `tag as blame` / `five to eight` / `back fill` / `quarterly` / `confidence modifiers` / `GMF` 全库 SKILL.md **0 命中**；`taxonomy` 4 命中逐条核归属均**异命题**——`engineering/wb-agent-evaluation`（Microsoft KDD 2019 SRM 分类法）、`engineering/wb-subagent-delegation`（LLM 只能在固定 taxonomy 内选类别）、`defaults/wb-ponytail`（MCP 五层 taxonomy 触发词）、`engineering/wb-execute-discipline`（同族触发词）；`dropdown` 2 命中在 `wb-artifact-verification` / `wb-release-maintain`（界面控件与发布清单，非标签字典）⇒ 净新。A/B 两轮结论不复用；豆包自留地 WB **0 落地**。
- **未采纳**：CSETv0 具体伤害等级分布数字、GMF 各标签的 incident 计数、Incident Index 的 RCA 模板与产品导流、hireunderstudy 的自动打标产品能力——前者是时点统计，后者是工具绑定。

## 十四、关闭 ≠ 修复：行动项有效性验证的两阶段、原始 trigger 与三态结论（RI · r751C 2026-11-15 实拉，四独立域交叉）

> 与 §7.4「三态关闭（已完成／显式降优先级／升级）」分工：那条管**动作状态**是否合法关闭，本条管**关闭之前有没有证明措施挡住了原失效**；与 §八 r717C「复发率是结果指标」、§十一 r738C「完成率是过程指标」分工：那两条定验收指标，本条定**单次行动项的关闭准入**。

### r751C-1 ★ 「关闭」是工作量声明，「已验证」是结果声明，两者必须是两条独立字段
qatronic《Postmortem Action Item Verification: Closed ≠ Fixed》逐字 "**a closed ticket is a claim about effort, and a verified fix is a claim about outcome**"；"All of this machinery answers one question well: **was the work done?** None of it, by itself, answers a different and more important question: **does the fix actually stop the specific failure that caused the incident from happening again?**"；四句对照表逐字 "The ticket is closed." ⇒ "**A change was made, reviewed, and deployed that is plausibly related to the action item's description**"，而 "It's been in production for months with no recurrence." 只确认 "**The exact triggering conditions have not recurred yet, or have recurred but did not reach the same severity by coincidence**"。devopsaitoolkit 逐字 "**'The ticket is closed' and 'the failure can no longer happen' are two entirely different claims**" / "**A remediation is a hypothesis** — 'this change will prevent the failure' — and a hypothesis that is never tested is just **an assumption wearing a completed checkbox**"。
- **判据**：① 行动项生命周期固定 **implemented → verified** 两段，禁止一步到 closed；关闭条件是「复现原始失效 → 观察到措施确实改变结果」，而非「代码合并／上线数月无复发／QA 签字／加了条测试」——后者各自只证明别的事。② 复盘模板增两栏：**工作量状态**（已实施/未实施）与**有效性状态**（已验证/未验证/不可验证带残留风险），任一空即不完整。③ 「无复发」是弱证据：可能是触发条件未再出现，也可能是复发了但没到同一严重度被巧合掩盖；观察窗须含足够多的**相关机会**（见 C-3）。

### r751C-2 ★ 验证必须打原始 trigger 而非症状；四类措施各有不同验证法，验证者≠实施者
devopsaitoolkit 逐字 "**Symptom cleared != trigger neutralized. Test the trigger.**" / "**Verification must exercise the ORIGINAL trigger**: reproduce the failure condition (fault injection / game day / staging replay) … **for alerts** -> deliberately create the condition; confirm it fires / **for runbooks** -> have someone unfamiliar execute it end to end / **for retries/failover** -> inject the fault; watch it actually recover"；"**assign verification to someone other than the implementer**, and require evidence … before the action item is allowed to close"；"**'Should' language** … with no test, game day, or observation cited to turn 'should' into 'does'" 是可机检的未验证信号。qatronic 分类表逐字：告警须 "**replayed against the original incident's metric time series** … at the right time, with enough lead time to matter"（阈值按当前基线校准会失效）；断路器须 "**exercised under the original failure's concurrency and latency profile, across every call site** that implements the same underlying retry or request pattern"；输入校验须重放 "**the exact payload (or a faithful equivalent, with sensitive data removed)**" 且验证相邻合法输入不被破坏。
- **判据**：① 症状消失 ≠ 触发中和；验收动作固定为「注入/重放**当时**的失效条件，看措施是否激活并挡住影响」，不是「看现在一切正常」。② 措施类型决定验证法（告警回放时序／断路器跨所有同构调用点注入原始并发延迟／校验重放原始 payload＋相邻合法输入／runbook 由不熟悉者端到端跑），不可用单一「加个测试」通吃。③ 验证者与实施者分离，证据（game-day 记录／测试结果／告警触发截图）须随关闭附档；「should prevent…」措辞命中即判未验证。④ 无法安全复现时**显式登记残留风险**，不得藏在绿勾后面。

### r751C-3 ★ 三态结论 + 事前成功条件 + 无机会窗口判 inconclusive
ones.com 逐字 "Keep three outcomes separate: **implemented** means the change was put into practice; **effective** means the evidence meets the agreed condition; **inconclusive** means the evidence is too limited or mixed for a fair decision."；"Define the **measure, target, counting method, baseline, and review window before work begins**"；"**A review window with no releases cannot tell you whether a release-handoff change worked**"；"**A convenient metric can improve while the postmortem problem remains**"（如交付变快不证明要求的评审发生了）；"**Record meaningful changes in team size, scope, workload, or tools that may affect interpretation**"；反模式逐字 "**Starting observation before agreeing on criteria** … makes it easier to **shift the success standard after results appear**" 与 "**Forcing a binary decision**"。
- **判据**：① 成功条件（度量／目标／计数法／基线／观察窗）必须**在实施前**写明，看结果后再改阈值即无效；证据须直接对应原失效而非「附近但无关」的指标改善。② 结论固定三态，**inconclusive 是一等合法终态**：证据不足或观察窗内没有相关机会时延期或改措施，不默认关闭；上下文变化（人员／范围／工作量／工具）须记录并说明对归因的影响。③ 关闭记录含「成功条件＋基线＋观察窗＋所审证据＋复发检查＋结论＋理由＋剩余工作 owner/复审点」，交给未参与该措施的人也能复述（与 §十三 r746C-3 标签原文锚点同构，但落到**结论粒度**）。④ 与 §7.2 过程动词门分工：那条管行动项写成「可完成的任务」，本条管「完成后按什么条件判它有效」。
**提升层**：复盘 / 验收协议。触发词：closed ≠ fixed、implemented → verified 两阶段、工作量声明 vs 结果声明、复现原始 trigger、symptom cleared != trigger neutralized、should 措辞门、验证者≠实施者、game day / fault injection / staging replay、implemented/effective/inconclusive 三态、事前成功条件、无机会窗口判 inconclusive、残留风险显式登记。

### r751C 来源与判非（逐字核验，2026-11-15）
- `https://qatronic.com/blog/postmortem-action-item-verification-closed-fixed`（QAtronic《Postmortem Action Item Verification: Why Closing the Ticket Is Not the Same as Fixing the Failure》，**2026-10-15**；**WebFetch 200，AI 摘要 60s 超时取前 15,000／64,446 字原文逐字**，如实登记：工作量 vs 结果两问、四句对照表、四类措施分类表、"a closed ticket is a claim about effort, and a verified fix is a claim about outcome"、独立复核与残留风险；其引 Google SRE Workbook／PagerDuty／Atlassian 均为**二手转述**，如实登记未冒充一手）— **第一独立域（厂商测试服务博客，商业立场登记）**。
- `https://devopsaitoolkit.com/blog/postmortem-remediation-without-verification`（DevOps AI Toolkit，James Joyner IV，2026-07-09，Last reviewed Jul 2026；**WebFetch 200 全文逐字**：两个不同声明／假设穿复选框／8 症状／7 根因／Diagnostic Workflow 代码块／IdP 变慢 game day 反例／7 条 Prevention Best Practices／Quick Reference）— **第二独立域（教学/工具站一手，商业立场登记）**。
- `https://ones.com/blog/best-practices-for-verifying-and-closing-corrective-actions-from-software-project-postmortems/`（ONES，**2026-10-31**，11 min；**WebFetch 200 全文逐字**：三态／事前成功条件五要素／实施与有效分离／无发布的观察窗／证据匹配原失败／6 反模式／验证质量 5 信号）与 `https://ones.com/blog/how-to-verify-whether-corrective-actions-from-a-project-postmortem-were-effective/`（同站姊妹篇，**WebSearch 快照逐字**：完成测试交给非 owner 复述／复发案例须重开决策／不可事后调阈值）— **第三独立域（产品方指南，立场登记）**。
- `https://risksight.com.au/blog/workplace-incident-management`（RiskSight；**WebSearch 快照逐字**：「An action is closed when the task is complete. **An investigation is closed when the risk has demonstrably changed**」／verification of effectiveness／控制层级）＋ `https://www.kepuchina.cn/...`（本轮 A 域，不作 C 结论来源）— **第四独立域交叉（行业安全实践，不作唯一结论来源）**。
- **判重**：全库 SKILL.md 精确扫描 `effectiveness verification` / `verification of effectiveness` / `reproduce the original` / `inconclusive` / `closed ticket` / `game day` / `fault injection` / `实施与有效` / `验证有效性` **全 0 命中**；`remediation` 3 命中逐条核归属——`meta/ri-retrospective` §十三 r746C「remediation backlog health」（跨季度聚合字段，异命题）、`engineering/wb-execute-discipline` 与 `engineering/wb-release-maintain`（**豆包自留地**，异命题）、`writing/wb-doc-writing`；`success condition` 1 命中为 `wb-artifact-verification` 定义完成口径、`复现` 27 命中为调试/验证通用词、`残留风险` 1 命中为发布门禁，均异命题登记不复用。`reproduction` 1 命中属实验可复现性。与本技能 §7.4／§八／§十一／§十二／§十三 结论不复用；豆包自留地 WB **0 落地**。
- **未采纳**：PagerDuty 15/30 天、Atlassian 4–8 周 SLO 等具体时限数字（各站二手转述且随组织变化）、QAtronic 的托管测试服务导流、ONES 产品字段配置、IdP 案例的 2 秒超时与线程池数值、游戏日排期与故障注入平台选型——属产品绑定与运维实现细节。

## 十五、复盘会是独立于文档的第二道门：准入、角色分离与发言权、时间盒议程（RI · r755C 2026-11-15 实拉，四独立域交叉）

> 与 §7.1 / §十一 r738C-1（**文档**准入触发器事前定义）、§八 r717C（**文档**反事实措辞 lint）、§十三（跨事故标签）、§十四（行动项有效性验证）分工：本条管**那一次同步会议本身**——要不要开、谁主持谁记录、谁有发言权、这一小时怎么分配。厂商与教学站立场逐条登记；两来源对「是否设专门行动项时段」结论相反，按 rules/08 §二保留冲突、不强行统一。

### r755C-1 ★ 文档写完不自动等于要开会；会议准入须单独定义且保留提请旁路
DevOps AI Toolkit《Running a Postmortem Review Meeting: Agenda and Facilitation》（James Joyner IV，**2026-07-13**）逐字「**Not every incident earns a synchronous review. A small, well-understood SEV-3 with an obvious fix can be handled in the doc and a quick async review. Reserve the meeting for incidents that were severe, surprising, or crossed team boundaries — the ones where people genuinely disagree about what happened or what to do. Meeting for every trivial incident trains people to tune out.**」；并逐字「**The document is the artifact; the review meeting is the learning.**」。incident.io 官方《A guide to post-mortem meetings》（**2023-10-11**）给自家做法：「we run a debrief meeting … **for every major or critical incident** … We also **occasionally run them for lower-severity incidents too, at the discretion of the incident lead or by request from anyone involved**」。incident.io guide《Incident reviews》补时点：「**often within a few days, and ideally while the incident is still fresh enough in people's minds**」；同站博客逐字「**Don't wait too long to have the debrief. It's better to have a scrappier post-mortem and to hold the debrief sooner than it is to polish the doc for ages and have forgotten what happened by the time you run it**」。
- **判据**：① 复盘制度要**两道独立门**——文档门（§7.1 事前触发清单）与会议门（严重度 / 意外度 / 跨团队边界 / 是否存在真实分歧）；「已产出复盘文档」不构成开会理由，反之「不写长文档」也不构成跳过会议的理由（scrappier doc + sooner debrief 是官方明确许可的形态）。② 会议门须留**任何干系人可提请**旁路（与 §7.1 同源），否则「要不要开」变成事后裁量、边界事故被静默降级。③ 每起小事都开会是**失效模式不是勤快**：官方明说会训练参与者把会议当噪声屏蔽；报「复盘覆盖率 100%」不得当作健康指标（与 §十一 r738C-3「越低越好的计数器奖励沉默」同向，本条给会议层的抗博弈口径）。④ 与 §十四 r751C 分工：那条管单次行动项关闭准入，本条管会议这一仪式本身的准入。

### r755C-2 ★ 主持 / 记录 / 事故负责人三者分离；参会规模是发言权变量不是信息量变量
incident.io 博客 ground rules 逐字「**Take notes**: … **Pro tip: the person running the meeting should not be the person taking notes. Their focus should be as a facilitator.**」；DevOps AI Toolkit 逐字「**Pick a neutral facilitator. Not the person who led the incident. They're too close; they'll re-litigate their own decisions. The facilitator runs the process; they don't need the answers.**」；incident.io guide 给三类候选并各自代价（文档作者「has the most context」/ 事故 lead「ability to replay what happened as they saw it」/ 完全中立的主持人池「It's important to ensure they have **time to prepare**」），统一要求「**comfortable walking through the incident, guiding the conversation, and helping to avoid the conversation getting stuck or too deep**」。**来源冲突如实登记**：guide 把事故 lead 列为合格候选，DevOps AI Toolkit 明确排除；incident.io 自家做法按严重度分档消解——「**For less severe incidents, it's common for the lead to write the postmortem and run the debrief. For bigger incidents, someone else, like a tech lead, will run the debrief. This frees up other key players to contribute to the conversation.**」⇒ 不强行统一，按「低严重度可兼任、大事故必须换人」采用。规模侧逐字「**The larger the "audience," the harder it is for participants to speak openly.** Reviewing what went wrong is challenging enough without feeling like you're **presenting to half the engineering team**」「**Recording the session and sharing is a great way to allow outside "read-only" participation**」「**Don't invite too many people … If it's valuable for people to "sit in," record it instead**」「if you invite all senior leaders, the environment will feel more like '**all the leaders are watching you explain yourself**'」。现场四个引导动作逐字：**Protect the quiet responder**（「The person who made the change under scrutiny will **go quiet or defensive**. Draw them out gently — **they hold the most context**」）、**Manage the loud room**（「Senior voices and executives can steamroll a retro … 'Let's hear from the on-call before we go to solutions'」）、**Redirect blame in real time**（「if Sam had just checked the dashboard」→「So the dashboard existed but **wasn't part of the on-call's normal flow — why not?**」）、**Timebox the rabbit holes**（「park it … keep moving」，incident.io 同向「we'll create a **follow-up** for someone to keep the session focused on learning」）。
- **判据**：① 会议检查表至少查**三分离**（主持 ≠ 记录 ≠ 事故负责人），大事故由中立者主持并把关键当事人释放为**发言者**；② 「只读旁听」走**录播 + 分享**，不靠扩邀请名单；参会人数上限按「能否坦率发言」定而非按「谁该知情」定；③ 沉默当事人**须被专门引出**——掌握最多上下文的人恰是最可能不说话的人，缺这一动作即会议取证不完整；④ 现场 blame 重定向是**口语动作**，与 §八 r717C 文档措辞 lint 同一原则的两个执行面，不可互相顶替；⑤ 离题讨论转 follow-up 而不是当场判完，且须具名。与 §十三 r746C「标签不 tag 人」分工：那条管跨事故数据结构，本条管会场发言权。

### r755C-3 ★ 会前准备决定会议是不是用来重建时间线；60 分钟按分歧密度分配，亮点刻意放末尾
DevOps AI Toolkit 逐字 prep 四条「**Assemble the timeline in advance.** Pull the incident channel, deploy log, and alerts into a chronological narrative **before the meeting. The review examines the timeline; it doesn't reconstruct it live.**」「**Circulate the draft 24 hours ahead.** Participants read the timeline and draft analysis *before* walking in. **The meeting is for discussion, not reading aloud.**」「**Invite the right people, not everyone** … Not a spectator gallery」「**Pick a neutral facilitator**」。定时议程逐分钟：`00:00 (2m)` 引导者定无责/学习框架 · `00:02 (8m)` 作者讲摘要与影响「**Clarifying questions only**」· `00:10 (15m)` 走时间线「Fill gaps, correct times, note surprises」· `00:25 (15m)` 根因/贡献因素 · `00:40 (10m)` 打磨行动项「owner, type, due date each」· `00:50 (5m)`「**What went well + where we got lucky**」· `00:55 (5m)`「Confirm owners, next steps, **who finalizes the doc**」。两条设计注记逐字：「**"what went well" comes near the end on purpose — by then the room has processed the failures and is ready to be honest about what saved them, rather than rushing past it**」「**the largest blocks are timeline and root cause, because that's where disagreement lives and where the learning happens**」。incident.io guide 独立交叉：「**The timeline should be updated with new information, comments and corrections as you go**」、走时间线时向**具体人发问**（「Sara – **how did you know that would work?**」→「We had an incident the week before ...」）、且「**there's no "root cause" section here, which is very intentional**」（与 §7.2 三分、§十 CAST 同源）；同页反向约束「**in reality a great incident review can bounce around between sections … We encourage leaning into the flow of the conversation rather than dogmatically following this structure**」。Common mistakes 逐字含「**No prep, so the hour is spent rebuilding the timeline**」「**Skipping the finalize step. Decide in the room who updates the doc and by when, or it stays a draft forever**」「**Ending with no named owners**」。incident.io 七步框架（WebSearch 快照）交叉：「**Step 2: Map it out** … Stick strictly to facts」「**Step 3: Focus on real-world impact**」「**Step 5: Extract actionable lessons** … the "**so what?**" test」「**Step 7: Finish strong … Celebrate what went well**」；nextretro 快照给 45–60 分钟、时间线会前 15 分钟异步写、detection/decision/recovery 三列。
- **判据**：① 没提前 24h 发 draft、没预装时间线 ⇒ 会议降级为集体回忆，判**不合格**（与 §八 r717C「时间线严格按当时每人所知重建」互补：那条定内容口径，本条定它必须在会前就存在）；② 时间按**分歧密度**分配（时间线 15m + 贡献因素 15m = 半小时 / 60 分钟），「where we got lucky」放末尾而非开场暖场——顺序是设计，不是礼节；③ 议程是引导工具不是硬脚本，允许回跳但要有人负责 timebox（与 incident.io 的「leaning into the flow」一致）；④ 结尾必须**点名谁定稿、何时定稿**，否则文档永远停在草稿（与 §7.4 三态关闭、§十四验证分工：那两条管行动项状态与有效性，本条管会议产出物的归属）；⑤ 走时间线时向具名人发问「你当时怎么知道这样做有效」，把局域理性挖出来，而不是只念一遍自动生成的事件表。
- **来源冲突登记**：incident.io guide 主张「**Let improvements surface naturally** … rather than setting aside time specifically for 'action items'」，DevOps AI Toolkit 的 60 分钟议程给了专门 10 分钟打磨行动项。两者立场不同，按 rules/08 §二**不强行统一**：只取可机检共识（owner / due date / 谁定稿必须在场确认），时段分配不作为定律。两站均强调 recency bias / soak time（本技能 §131 已落 r706C），**本轮不复用该结论**。
**提升层**：复盘仪式 / 会议设计 / 组织学习。触发词：会议是第二道门、Not every incident earns a synchronous review、severity/surprising/跨团队/真实分歧、任何干系人可提请、文档是 artifact 会议是 learning、主持≠记录≠事故负责人、neutral facilitator、re-litigate their own decisions、read-only participation 走录播、观众越大越不敢说、protect the quiet responder、redirect blame in real time、timebox rabbit holes、timeline 会前组装、draft 24 hours ahead、60 分钟定时议程、what went well 放末尾、who finalizes the doc、议程可回跳但要 timebox。

### r755C 来源与判非（2026-11-15 实拉，逐字核验）
- `https://devopsaitoolkit.com/blog/running-a-postmortem-review-meeting-agenda-and-facilitation`（DevOps AI Toolkit，James Joyner IV，**2026-07-13**，9 min；**WebFetch 200 全文逐字**：会议准入、prep 四条、60 分钟逐分钟议程、两条设计注记、六个 facilitation moves、Common mistakes 五条、文档 artifact vs 会议 learning）— **第一独立域（教学/工具站一手，商业立场登记）**。
- `https://www.incident.io/blog/a-guide-to-post-mortem-meetings`（incident.io 官方，**2023-10-11**，9 min；**WebFetch 200 全文逐字**：definition、blameless accountability note、三条 ground rules 含主持人不做记录、right people / agenda / 端到端 review / contributing factors / lessons / align on follow-ups、recency bias 与避免当场 commit、自家 debrief 频率与按严重度换主持人、Google Meet 录播、不过度纠正、行动项与严重度成比例、四条 responder tips、尽早开 debrief）— **第二独立域（厂商官方一手）**。
- `https://incident.io/guide/learn-and-improve/incident-reviews`（incident.io 官方指南；**WebFetch 200 全文逐字**：会后数日内趁新鲜、参会限于直接相关者、larger audience 抑制坦率、read-only participation 走录播、三类主持人候选与代价、facilitator 避免卡住或过深、summary level-set、走时间线向具名人发问并边走边更新、无 root cause 环节是刻意的、contributors/mitigators/risks 三分、行动项自然浮现与二阶效应、soak time）— **第三独立域（厂商官方指南，与博客同厂商不同文档，按独立信源计并登记同源）**。
- `https://www.incident.io/blog/a-seven-step-framework-for-running-incident-debriefs`（七步框架：ditch blame / map timeline 严格事实 / user-first impact / evaluate response / "so what?" test / owners+due dates 但 sleep on it / finish strong）+ `https://www.nextretro.io/blog/what-is-a-blameless-retrospective`（45–60 分钟、时间线会前 15 分钟异步写、detection/decision/recovery 三列、Prime Directive、语言纠正表）— **WebSearch 快照逐字，第四、五独立域交叉（教学/社区立场，不作结论唯一来源）**。
- **判重**：全库 SKILL.md 精确扫描 `24 hours ahead` / `circulate the draft` / `neutral facilitator` / `timed agenda` / `what went well` / `rabbit hole` / `quiet responder` / `read-only participation` / `会议引导` / `时间盒议程` **全 0 命中**；`soak time` 1 命中在本技能 §131（r706C 行动项沉淀时间，**异命题**，本轮明确不复用）；`root cause` / `contributing factors` 命中在 §7.2 / §十 CAST（三分与九步，按「合」登记不重述）。与本技能 §十三（标签体系）、§十四（关闭≠修复）、§八（反事实措辞）、§十一（完成率与计数器）分工明确、结论不复用；与 r755A(MI) / r755B(CI) 信源域与结论不复用；与 r754/r753/r752 九模块结论不复用。**豆包自留地 WB 0 落地**。
- **未采纳**：60 分钟各段分钟数当通用定律（来源自陈是可粘贴到邀请的样例，且明确允许回跳）、Google Meet / 具体录播工具、SEV-3 等厂商分级编号、「sleep on it overnight」等具体时限、nextretro 的 sprint retro 与匿名卡片流程（团队复盘而非事故复盘）。

## r759C · FRAM 功能共振：复盘对象从「失效事件」换成「日常绩效可变性的耦合」（来源：Hollnagel《FRAM Handbook》2012，functionalresonance.com 官方四步全文 + MDPI Safety 2022《FRAM in an overtaking situation》全文 + ScienceDirect 系统综述/ScienceDirect 医疗 FRAM 交叉，2026-11-16 实拉）

> 与 §十三（标签体系）·§十四（关闭≠修复）·§八（反事实措辞）·§十一（完成率与计数器）·既有 r734B STAMP/CAST 分工：那些管「事故后怎么验收、怎么防偏差、控制结构如何失效」，本节管「为什么成功与失败同源、日常正常工作的可变性怎样耦合放大成事故」——**复盘本体论换视角**，不是根因分析的另一种画法。
- **成功与失败同源，是同一枚硬币的两面**：functionalresonance 官方逐字「the recognition, strongly supported by resilience engineering, that failures and successes have the same source, and that they metaphorically speaking are two sides of the same coin」；三阶段演进逐字「In the classical view, humans were seen as error prone or as fallible machines ... find the "human error" that either was the primary (or even "root") cause」→「1990s ... performance shaping factors ... could "force" people to fail」→「failures and successes have the same source」。FRAM 定义逐字「provides a way to describe outcomes using the idea of resonance arising from the variability of everyday performance」。**判据：复盘不能只分析出事的当天**——要分析日常正常工作（work-as-done）里那些也支持成功的调整； opponent 与既有 r706C「贡献/缓解/风险三分」呼应但不同：那是在一次事故内分因素，本条是本体论层「成功路径与失败路径共用同一套功能」，故 FRAM 强调 Safety-II（MDPI 摘要逐字 "the assumption [human error is main cause] is too simplistic ... potential side effects and adaptations in the socio-technical system"）。
- **六方面六角 + 四原则 + 四步的可执行骨架**：functionalresonance 官方四步逐字「① Identify and describe essential system functions, and characterise each function using the six basic characteristics (aspects) ... ② Check the completeness / consistency of the model ③ Characterise the potential variability of the functions ... as well as the possible actual variability ... in one or more instances ④ Define the functional resonance based on dependencies / couplings among functions ... ⑤ Identify ways to monitor the development of resonance either to dampen variability that may lead to unwanted outcomes or to amplify variability that may lead to wanted outcomes」（首步内含建模块、检查，合称通行四步：建模→变异性→耦合聚合→监控管理）。六方面逐字「input, output, control, resource, precondition, and time」，六角图「represented graphically by hexagons / snowflake」。MDPI Safety 2022 逐字四原则「equivalence of success and failures, approximate adjustments, emergence, and functional resonance」、两表现型「timing（too early/on time/too late/not at all）与 precision（precise/acceptable/imprecise）」、foreground vs background functions（前者分析中可大变的焦点功能，后者稳定作系统边界）。**判据：复盘记录若只写「谁没做什么」＝停在第一代错误观；FRAM 要求逐功能列六方面、标变异性表现型、再画耦合**。
- **聚合是放大/阻尼/维持三态，目标是管理可变性到可接受边界而非消灭它**：ScienceDirect 系统综述逐字「FRAM gets its name from the propagation of variability through a system which can result in ... functional resonance – or the point at which an expected level of 'noise' oscillates and becomes a 'signal' representing a non-specific accident cause」，第四步「identify solutions to maintain work operations within an acceptable boundary of safety and performance ... propose new ways of monitoring and/or dampening unwanted performance variability」。MDPI 逐字「upstream-downstream couplings ... an increase in variability (amplifying effect), a decrease in variability (damping effect) and to maintain variability (no effect)」「the last and fourth step ... manage or dampen variability to a level where no unwanted outcomes arise, **rather than eliminating variability since this is inevitable for things going well**」。Praetorius 论文逐字「it is neither possible nor meaningful to completely eliminate any type of variability」、用 11 个 CPC（Common Performance Conditions）按「stable or variable but adequate / inadequate / unpredictable」判变异性。**判据：FRAM 的改进项写「监测+阻尼」而非「消除差异」；把「规范化、统一做法」当万能解在这里是反模式**（与 §十一 复盘有效性看行动项完成率分工：那是验收，这是改什么）。
**提升层**：复盘方法论 / 系统事故模型 / 弹性工程。触发词：FRAM、functional resonance、Hollnagel、resilience engineering、Safety-I vs Safety-II、work-as-done vs work-as-imagined、failures and successes same source、four principles（equivalence/approximate adjustments/emergence/resonance）、six aspects（input/output/precondition/resource/control/time）、hexagon snowflake、four steps、variability phenotypes（timing/precision）、amplifying/damping/no-effect couplings、monitor and dampen not eliminate、CPC、foreground/background functions、与 STAMP 分工。

### r759C 来源与判非（2026-11-16 实拉，逐字核验）
- `https://functionalresonance.com/introduction-to-fram/`（**FRAM 官方网站，Hollnagel 方法授权页，WebFetch 200 全文逐字**：人类角色三阶段演进、failures and successes have the same source/two sides of same coin、FRAM 定义 resonance arising from variability of everyday performance、四步全文、六方面）— **第一独立域（方法官方一手）**。
- `https://www.mdpi.com/2313-576X/8/1/3/htm`（**MDPI《Safety》2022, 8(1), 3，Grabbe et al.，DOI 10.3390/safety8010003，WebFetch 200 全文逐字**：四原则、四步、六方面六角、foreground/background functions、两表现型 timing/precision 各水平、上游下游耦合 amplifying/damping/no effect、manage/dampen variability rather than eliminate、FRAM 用于功能分配、overtaking 场景）— **第二独立域（同行评议全文，`safety8010003`）**。
- `https://www.sciencedirect.com/science/article/abs/pii/S0925753518319672`（系统综述 1990–2018，WebFetch 快照逐字：四方法 HFACS/AcciMap/STAMP-CAST/FRAM 使用计数、`functional resonance` 定义 noise→signal、第四步 acceptable boundary、monitor/dampen unwanted variability）＋ `https://www.sciencedirect.com/science/article/abs/pii/S0925753522003332`（医疗 FRAM 实践反思，WebFetch 快照逐字：Resilience Engineering 四基石 monitor/respond/anticipate/learn、Safety-II、WAD、六方面、四步、model vs instantiation、Fragile 特性）＋ `https://functionalresonance.com/wp-content/uploads/2024/08/Praetorius-Lund-Lutzhoft-2011.pdf`（逐字：snowflake 六角、11 CPC 三档判据、Herald of Free Enterprise 案例、neither possible nor meaningful to eliminate variability）— **第三、四、五域交叉（系统综述/实践论文/案例，立场逐条登记，不作唯一来源）**。
- **判重**：全库 SKILL.md 精确扫描 `functional resonance` / `功能共振` / `Hollnagel` / `resonance` / `工作即想象` **全 0 命中**；`FRAM` 1 命中为 `FRAMEWORKS` 子串误抓、`可变性`/`variability` 命中逐条核为异命题——grill-me §74《Noise》的 `unwanted variability in judgments`（判断噪声）、wb-context-compressor §1766 LLM 可变性、ei-reliability §156 hedged requests 的 latency variability、agent-evolution §356 CUPED 的 metric variability、pdi-forecasting §159 分数差抽样波动，**全异命题**。与本技能 §十三/§十四/§八/§十一 及既有 r734B STAMP/CAST 分工明确、结论不复用（STAMP 管约束与控制结构，FRAM 管可变性耦合，二者互补不互相顶替）；与 r758(TI/PI/PDI)、r757(AI/EI/SI)、r756(DI/VI/OI) 九模块结论不复用；豆包自留地 WB 0 落地。
- **未采纳**：Herald of Free Enterprise / 超车 / 医疗具体案例结论（作方法示例不作普适规则）、11 CPC 完整清单当固定模板（按场景裁剪）、FMV 工具与可视化软件绑定、FRAM 与 AcciMap/STAMP 的优劣排序（学界无定论，只记适用面差异）、具体数值化半定量评分方案。HRO 高可靠性组织正念五原则（预期三类+反应两类·collective mindfulness·reluctance to simplify vs 线性事故模型·sensitivity to operations 工作漂移·deference to expertise 分级动态切换·resilience 四能力与检测缺口）。

## r763C · 高可靠性组织（HRO）正念五原则：复盘之外，还要有「事前/事中」的组织姿态（来源：Weick & Sutcliffe《Managing the Unexpected》2001/2007/2015，ScienceDirect《Scoping review of HRO implementation》S0925753523001200 全文逐字 + FTA TRACS 16-01 官方报告 PDF 逐字 + ScienceDirect《Assessing the HRO》S0925753520304793 + NZ 政府 Iroquois 审查报告交叉，2026-11-18 实拉）

> 与 §7.1（事前触发门槛）·§八（反事实/结果偏差）·§十一（完成率与计数器）·§十四（关闭≠修复）·§十五（复盘会）·r734B STAMP/CAST·r759C FRAM 分工：那些全是「**事故后**怎么分析/验收/防偏差」，r734B 管控制结构、r759C 管日常可变性耦合，本节管「**事故前与事故中**，组织靠什么持续避免灾难」——复盘是闭环的一半，HRO 是另一半（预测 + 反应两类姿态），不互相顶替。
- **五原则分「预期三类」与「反应两类」，由 collective mindfulness 支撑，且 HRO 按「失败必然发生」设计**：ScienceDirect scoping 逐字「The five behaviours that enhance organisational reliability are organised into two categories. Those that enable organisations to anticipate unexpected problems (i.e., preoccupation with failure, reluctance to simplify, and sensitivity to operations) and those related to capacity to react and manage unexpected problems when they arise (i.e., deference to expertise and commitment to resilience)」；「the application of these five principles together creates a culture of collective mindfulness, an organisational state precipitated by HRO behaviours where individuals share common goals to achieve reliability ... everyone focuses on the developments in the environment while attending work ... ultimately, minimises complacency」。FTA 官方逐字「An HRO is one that can repeatedly (thousands of times) operate high-risk processes without a catastrophic event despite significant hazards, time constraints, and complex technologies ... for an HRO, one major accident is too many; there is no acceptable number of catastrophic failures」；「HROs are designed around an assumption that failures will occur. In order to prevent a catastrophic failure, a system cannot be designed entirely around avoiding errors. Rather, the system must be designed around the assumption that sooner or later, errors will occur, and the system must be capable of coping with these errors and continuing to perform safely despite their occurrence」。**判据：可靠性姿态须分两栏审查——「预期」三原则看有没有把弱信号当问题查，「反应」两原则看出错时能否在最低层 contain 并把决策权交给最懂的人；只做事后复盘、没有事前姿态＝闭环缺一半**；设计前提写「失败会发生」而非「零失误」，与 §7.1「事前定义触发条件」同向但那管「何时复盘」，本条管「平时怎么运转」。
- **reluctance to simplify 直指线性事故模型；sensitivity to operations 抓 work-as-designed 与 work-as-performed 的漂移**：scoping 逐字「Linear accident theories have been criticised for simplification when applied to modern complex safety events, leading to a poor exploration of broad and deep causal factors (Leveson, 2004) ... linear models, such as Heinrich's Domino theory, can lead to a focus on human error or physical component failures as root causes, limiting the options of causality at the expense of more understated factors」；「Simplification '...obscures unwanted, unanticipated, unexplainable details and in doing so, increases the likelihood of unreliable performances'」；sensitivity 逐字「'...is about the work itself, about seeing what we are actually doing regardless of intentions, designs, plans' ... Unexpected events can eventuate during normal operations, and several weak indicators may precede events ... Equipping staff with the competence and motivation to detect these weak signals enables appropriate responses before minor problems escalate」。FTA 逐字「gathering the information necessary to understand how operations are actually functioning in practice, regardless of how they are supposed to be functioning on paper」。**判据：① 复盘若停在「人误/某部件失效」的单因线性叙事，正是 HRO 要纠的 simplification——须把组织与系统交互因素纳入因果面（与 r734B CAST「逐层上溯」同向，CAST 是事后分析法，本条是平时的认知纪律）；② 回路健康要看「实际怎么做」而非「设计怎么写」，漂移是弱信号，须有常态化渠道让一线把偏差说出来**（与 §八反事实措辞门分工：那条禁事后甩锅措辞，本条要求事前就看见 work-as-done）。
- **deference to expertise 是「平时层级、异常时下移、事后复位」的动态切换，不是一味扁平；resilience 须有检测与反弹的可验机制**：scoping 逐字「Most organisations operate a typical hierarchical structure which is appropriate for normal operating conditions. During an emergency or unexpected event, the most appropriate person for the situation will be delegated with the decision-making authority, regardless of rank or experience」；批评方逐字「'...bottom-up decentralized [decision making] can lead to major accidents in complex socio-technical systems' (Marais et al., 2004)」，而 HRO 的反驳是「under normal conditions, HROs employ a hierarchical structure with clear roles and responsibilities founded upon accountability of roles, redundancy in the event of failure, and procedural compliance ... HROs can deconstruct this hierarchy when the need arises (deference to expertise) and reform it efficiently upon return to normal operations (commitment to resilience)」；「Expertise means not only the person deferred but also the individual deferring」。**判据：权力下移要带触发条件与复位条件——只在异常态、交给当时最懂的人、事后回到常态层级；把「永远扁平/人人可改」当 HRO 是误读**（与 §十五「主持/记录/事故负责人分离」分工：那是会场角色，本条是运行态决策权）。resilience 面 scoping 逐字 Hollnagel 四能力「anticipate, respond to, learn from, and monitor unexpected events ... anticipation of the potential, responses to address the actual, learning to address the factual and monitoring to address the critical」，并如实登记缺口「methods to enhance an organisation's ability to 'detect' and 'bounce back' were not observed in the articles reviewed」⇒ **判据：「我们有韧性」不算证据，须给出可观测的检测信号与恢复时限，否则只是口号**（与 §十四「关闭≠修复、验证须打原始 trigger」同构：那条验单条修复，本条验组织反应能力）。
**提升层**：可靠性治理 / 事故预防姿态 / 复盘闭环的前半环。触发词：HRO、high reliability organization、Weick & Sutcliffe、collective mindfulness、preoccupation with failure、chronic unease、reluctance to simplify、linear accident theory、Heinrich domino、sensitivity to operations、weak signals、work-as-designed vs work-as-performed、deference to expertise、hierarchy deconstruct/reform、commitment to resilience、Hollnagel four constituents、anticipate vs react、one major accident is too many、Mindfulness Organizing Scale、与 STAMP/FRAM 分工。

### r763C 来源与判非（2026-11-18 实拉，逐字核验）
- `https://www.sciencedirect.com/science/article/pii/S0925753523001200`（**ScienceDirect《Scoping review of peer-reviewed empirical studies on implementing high reliability organisation theory》全文，WebFetch 200 逐字**：五行为两类、collective mindfulness 段、chronic unease=Reason 1997、reluctance to simplify 与 Leveson 2004 线性理论批判、sensitivity 弱信号与 work-as-done 引语、commitment to resilience 与 Hollnagel 四 constituents、deference to expertise 常态层级/异常下移/复位与 Marais 2004 批评、Mindfulness Organizing Scale 与实证应用缺口）— **第一独立域（同行评议综述全文）**。
- `https://www.transit.dot.gov/sites/fta.dot.gov/files/docs/regulations-and-guidance/safety/64011/building-toward-strong-safety-culture-tracs-16-01-final-report.pdf`（**美国联邦交通局 TRACS 16-01 官方报告，WebSearch 全文快照逐字**：HRO 定义「repeatedly thousands of times without catastrophic event」、one major accident is too many、五原则逐条、HRO 按失败必然发生设计、Weisbord 六因素）— **第二独立域（政府官方一手报告，PDF WebFetch 拒读按快照登记）**。
- `https://www.sciencedirect.com/science/article/abs/pii/S0925753520304793`（**《Assessing the HRO》WebSearch 逐字**：五实践逐条、pre-occupation/report weak signals、reluctance/sensitivity/commitment/deference 逐字、Mindfulness Audit 83 问 9 组、被误用为 checklist、三版书 6991 Google Scholar 引用）＋ `https://www.superscheme.govt.nz/...ANZAC-Day-Iroquois...PDF`（NZ 政府审查报告逐字：五原则、mindfulness 定义、Haddon Cave 七洞见含 hindsight bias 警告）— **第三、四域交叉（同行评议 + 政府审查，立场登记）**。
- **判重**：全库 SKILL.md 精确扫描 `preoccupation with failure` / `reluctance to simplify` / `deference to expertise` / `集体正念` / `collective mindfulness` / `高可靠性组织` **全 0 命中**；初筛 `高可靠`/`HRO` 的 20+ 命中经逐条核为 `reliability`（工程可靠性、`ei-reliability` 技能名、STAMP「safety as control not reliability」）等**异命题**，无一本体命中；与 §7.1/§八/§十一/§十四/§十五 及 r734B STAMP/CAST、r759C FRAM 结论不复用；与 r762(TI/PI/PDI)/r761(OI/EI/SI)/r760(AI/VI/DI) 九模块结论不复用；豆包自留地 WB 0 落地。
- **未采纳**：五原则具体问卷题项（83 问/MOS 9 问）当可直接套用模板、Heinrich/Leveson 完整理论对比、HRO vs Resilient Engineering 学派的优劣裁决（学界无定论，只记适用面）、航空/核电/医疗具体行业案例结论、Marais 2004 争端的唯一正确性裁定（只记「常态层级+异常下移」的操作含义）。

## r767C · AAR 事后回顾薄门（四问四步 · 引导者只问不判 · 正式/非正式双轨）

> 本节正文（三独点 + 四域一手来源 + 判重）已下沉 `references/r767C_AAR.md`，结论仍有效：每次行动都过的 15 分钟薄门、follow-up 才产生改进、主持人只问开放题不作评判、正式/非正式双轨并存；与 §十五事故深挖门分工不复用。

## EXT-S1 · 成绩记录必附「仍未证明」栏：改进落地≠效果验证（2026-11-22 外部共学，正文见 references/EXT-S1_仍未证明栏.md）
三独点速览：①每条改进记录四块结构末栏固定写「仍未解决的限制」，「方法已写进技能」≠「效果已验证」，缺口声明进行文结构而非收尾总声明；②证据四级分档（亲手运行/队内不可复核/推断/未验），承诺「方法可照做」不承诺「战绩可审计」，对他方状态断言须本回合实读否则标 unverified；③修正覆盖三分类：已更新／未变更（给理由）／不可核，不许沉默略过。
来源：GitHub `dabingfy-dot/solo-to-team-skills`（MIT，commit fedfd4e 2026-11-17，1091 stars）`skills/ops-case-notes` 正文直读+Orchivane Close the turn 节；全文 references/EXT-S1_仍未证明栏.md。2026-11-22 外部项目共学（EXT-S1），判重=全库「仍未证明」0 命中，判「增」。

## 事故复盘 AcciMap：六层因果映射，别把系统性因素压成一条线性根因链（r795E 独立实拉 2026-11-22，≥2 独立域一手交叉，3 独点）

§FRAM/§STAMP/§HFACS 各管一种系统视角，本章补**跨层因果映射**：把事件从工作台一路挂到监管与政府层，防止「根因=操作员」式收口。

**独点1** 六层完备性：图中须显式出现 ≥6 层且每层 ≥1 因子；只有 staff/work 两层有节点判「未完成系统映射」。Wong 2025 逐字：AcciMap「generically formatted into six levels」，Step 4 用 ActorMap 找每层有安全责任的人与组织，Step 8 才按因果连箭头。

**独点2** 非线性闭环：箭头须同时含「高层决策→低层实践」与「低层信息→高层反馈」两类跨层边；全图单一无分叉路径即线性根因链。Goode 2016 逐字：高层决策 reflected in lower-level practices，低层信息 informs higher-level decisions；并点名 root cause seduction 这一陷阱。

**独点3** 方法选择而非排序：跨层因果与政策杠杆用 AcciMap、控制结构与约束失效用 STAMP/CAST、预定义失效分类与航空语境用 HFACS；报告须写选择理由，出现「A 优于 B」判违规（学界无定论）。六层命名在不同来源间不一致，按原文登记，不自造统一译名。

- **判重**：`AcciMap` 本体仅在 §r759C / §r790A「未采纳」中作为「不做方法优劣排序」的相邻短语出现，无独立专节；按 rules/07 判「增」。该两处未采纳项声明的是「学界无定论、不做优劣排序」，与本轮 AcciMap 六层映射专节不冲突，按「改了就删」不删有效声明。豆包自留地 WB 0 落地。
- **来源与诚信**：https://pmc.ncbi.nlm.nih.gov/articles/PMC11905254/?report=classic（Wong & Pawlicki，J Appl Clin Med Phys，2025，WebFetch 200 逐字：六层 / ActorMap Step 4 / Step 8 / root cause seduction）；https://pmc.ncbi.nlm.nih.gov/articles/PMC5179528/?report=classic（Goode 等，Front Psychol，2016，WebFetch 200 逐字：government→regulators→company→management→staff→work / 上下双向 / 图重建因）；https://sciencedirect.com/science/article/pii/S0950423019306552（Xing 等，J Loss Prev Process Ind，2020-03，WebFetch 逐字：六层枚举 / HFACS 受限于分类与航空域 / STAMP 控制结构）。Rasmussen 1997 与 Svedung & Rasmussen 2002 原文未获取；未在任何抓取来源找到「succession of layers」字面短语，未编造。 逐字全文与判非见 `references/r795E_AcciMap.md`。

## r796E · 公正文化 Just Culture（全文下沉 references/r796E_公正文化.md）

> 三独点（替换测试 substitution test 判 blameless/negligible-reckless-willful 四分类/报告激励链与「报告量下降=问责边界失败」）与 BMJ Reason2000 + GAIN Roadmap 两独立域一手逐字已下沉 `references/r796E_公正文化.md`，结论仍有效：只喊 blameless 会放过故意违规、只罚人会压掉报告量，须同时奖励报告并划清行为界线；与本轮 LOPA（保护层信用判定）分工不复用。

## r800A · 变更分析（全文下沉 references/r800A_变更分析.md）

> 三独点（曾正常→现失效才适用·拿基线比差异 / IS-IS-NOT 矩阵把「问题不存在处」当等值证据 / 临时与渐进漂移最易漏·替换件须规格相同）与四独立域一手逐字已下沉 `references/r800A_变更分析.md`，结论仍有效：找因先锁定差异集合；与本轮鱼骨图（分类穷举可能因）分工不复用。

## r804A · Tripod Beta 事故树（全文下沉 `references/r804A_TripodBeta事故树.md`）

Trio 三要素（事件/对象/变更代理）AND 门串成树，从最后正常事件倒推；先查屏障存在/可用/有效/被正确使用再追人因（三层因果：直接→前提→潜在）；培训不是万能措施。与蝴蝶结/HFACS/CAST/FTA 分工。

## r806B · MORT（全文下沉 `references/r806B_MORT.md`）

## r810B · 偏差正常化 normalization of deviance（全文下沉 references/r810B_偏差正常化.md）

> 三独点（Vaughan 定义=社会过程阈值漂移·长潜伏期预警被重释／Feynman Appendix F 认证标准逐次放松+NASA 允许损伤量上调／反制=保留异常为异常+报告安全感+写边界值，非加大惩罚）与 NASA 官方调查 + Vaughan + 玻尔百科 + MBA智库五独立域一手逐字已下沉 `references/r810B_偏差正常化.md`，结论仍有效：听到「一直这么干以前都没事」即漂移证据；可接受偏差清单是会腐败的活文档；与 HRO/NAT/Just Culture 分工不复用。

## r814B · HAZOP（危险与可操作性研究）：用「引导词 × 参数」系统枚举偏离设计意图的场景（RI · 2026-11-27 实拉，≥3 独立域一手）

**独点 1｜核心机制是「引导词 + 参数 = 偏差」，不是自由头脑风暴。** 先精确写下每个节点（node，通常是连接主要设备的管段/逻辑段）的**设计意图**（流量、温度、压力、液位、成分等过程条件），再把一组固定引导词套到相关参数上。IEC 61882 标准引导词：No/NOT（完全否定）、LESS（定量减少）、MORE（定量增加）、AS WELL AS（定性增加/伴随）、PART OF（只实现部分）、REVERSE（与设计相反）、OTHER THAN（完全替代）、EARLY/LATE（相对时间）、BEFORE/AFTER（相对顺序，后四者用于批量/序列操作）。组合无意义即弃用（温度不能「part of」）；引导词的作用是「stimulate imaginative thinking, to focus the study and elicit ideas and discussion」，不是机械勾选。每个可信偏差记录：原因 → 后果 → 现有防护是否充分 → 残余风险不可接受则派发行动。IEC 61882:2016 第二版（2016-03-10 发布，124 页，TC 56 Dependability），源于 ICI 1964 苯酚厂 Method Study、1968 Olefines V 试运行、1977 CIA 首次成文。

**独点 2｜四阶段流程 + 团队构成 + 输出边界。** IAEA 归纳四阶段：definition（定范围、指派专家）→ preparation（收集数据、约定引导词）→ examination（逐偏差逐节点检查）→ documentation and follow-up（**必须验证有流程确保建议被完成**）。团队跨学科，设 leader（facilitator）+ recorder，IAEA 引 IEC 61882 理想 4 人、最多 7 人。输出是**纯定性**——worksheet 记原因/后果/防护/建议并跟踪到完成，本身不产生定量风险数。美国 OSHA PSM（29 CFR 1910.119）把 HAZOP 列为可接受的 PHA 方法之一（与 What-If/Checklist/FMEA/FTA 并列），要求团队具备工程与过程操作专长、至少一名有该工艺经验者与方法论熟手，发现与建议须及时处置记录，**至少每 5 年更新再验证**。

**独点 3｜局限、变体与与相邻方法的分工——形式化结构会制造「彻底感」但不保证穷尽。** 已知弱点：① 依赖启发式而非算法，形式结构给从业者「已彻底」的感觉却不保证所有重要偏差/始发事件/场景都识别到，复杂度越高遗漏越大；② 同一危险场景常经多个偏差浮现（重复）、相邻节点受同一次扰动影响，拖慢进度；③ 纯定性不给量化风险；④ 过度堆引导词与复合偏差反降低效能；⑤ 成功高度依赖团队知识与经验，已有事故归因于无经验团队漏检；PHA 团队认知偏差可致场景漏掉、风险误估、建议遗漏。精简变体有实证收益：Bridges & Marshall 发现 what-if 远快于 2-引导词 HAZOP、后者远快于 7–8 引导词版；某非例行作业从标准 HAZOP 的数十小时降到 2–4 小时，多级 HAZOP 把填表 20h 降到 6–8h。**Delta HAZOP**（基于 CCPS 再验证）聚焦上次研究以来的微妙/渐进变化，是再验证技术而非 IEC 定义的 HAZOP；重复 2–3 轮后中高风险发现数显著下降。分工：**FMEA** 适合离散子系统/部件的量化式优先级排序，**HAZOP** 是定性、场景中心、覆盖操作偏差与人机交互；**HAZID** 是更早的概念/前端阶段粗粒度识别，HAZOP 在详细工程、有 P&ID 时用。

**判据（RI 落地）**：复盘/风险审查若只做「列出可能出错的地方」，等于没有引导词的结构化枚举；反过来，把 HAZOP 当量化概率工具或认为「做过一次就穷尽」也是误用。落地动作：① 先给每个对象写一句可验证的设计意图；② 用引导词×参数逐格生成偏差，空组合显式标注弃用理由；③ 每个保留偏差走完整四栏（原因/后果/防护/行动）；④ 行动项进入跟踪并定期再验证（长周期对象 5 年锚点），把「渐进漂移」单列而非重复全套节点。与 §r804A Tripod Beta（沿事件—屏障—人因—组织重建已发生事故）、§r806B MORT（管理系统完整性基准）、§r806C 蝴蝶结（屏障路径）分工：HAZOP 用于**事前/设计期系统枚举偏差**，其余用于事后或屏障评价。

**判重**：全库 SKILL.md / module-memory / co-learn 对 `HAZOP` / `危险与可操作性` 0 专节；「引导词」仅一句在 wb-execute-discipline references 提及，非机制。豆包自留地 WB 0 落地。

**来源与诚信**：`https://www.edgepedia.org/hazard-and-operability-study`（WebFetch 200 全文逐字：IEC 61882:2016 版本/页数/TC56、ICI 1964 起源、引导词表、四阶段、团队 4–7 人、OSHA PSM 29 CFR 1910.119 与五年再验证、局限与精简变体、HAZOP vs FMEA/HAZID、Delta HAZOP）——第一独立域·结构化知识库；`https://www.wikiwand.com/zh-sg/articles/危害與可操作性分析`（WebSearch 全文逐字：BS IEC 61882:2002 引导词表含 EARLY/LATE/BEFORE/AFTER、参数示例「96% 硫酸 20°C 2.3kg/s」、中型化工厂约 1200 设备管路需约 40 次会议）——第二独立域·百科镜像；`https://www.safehoo.com/Item/5610574.aspx`（WebSearch 全文逐字：ICI 1974、关键词+工艺参数=偏差、四步划分单元/定义关键词/分析原因后果/制定对策、步骤可交替进行）——第三独立域·安全管理站；`https://www.safvr.com/glossary/hazop`（WebSearch 全文逐字：引导词表、节点、COMAH/OSHA 适用场景）——第四独立域·术语库；`https://sgsystemsglobal.com/glossary/hazop`（WebSearch 全文逐字：节点选择→设计意图→引导词→原因后果→防护→带 owner 与 due date 的行动、输出可审计登记簿）——第五独立域·行业 glossary。诚信：Wikiwand 为镜像非原站，按来源族折叠为一条独立证据；起源年份 1964（ICI 起步）与 1974（安全管理网口径）并列如实登记，不强行统一。逐字全文与判非见 `references/r814B_HAZOP.md`。

## r819B · 鱼骨图 / 石川图（cause-and-effect diagram）：先用分类穷举「可能因」，再谈哪一个是真因（RI · 2026-11-28 实拉，≥3 独立域一手）

**独点 1｜鱼骨图是「分类穷举 + 归并」的定性工具，不是根因判定器。** ASQ 官方逐字「a quality tool that helps users identify the many possible causes for a problem by sorting ideas into useful categories… especially useful in structuring brainstorming sessions」；它是「Seven basic quality tools」之一、以 creator Kaoru Ishikawa 命名。结构固定：先就问题陈述达成一致，画一条向右的水平箭头作鱼脊，箭头末端（鱼头）写问题并加框，各主因类别是从中央箭头长出的分支（鱼刺），再用「Why does this happen?」逐层问出子原因，层级分支表示因果关系——**层的含义是「因果分支」，不是「重要性排序」**。foodmate 明确它是「分析问题根本原因的**定性方法**，强调透过现象看本质，核心逻辑基于因果树规律」。⇒ 复盘里鱼骨图的产出是「一张分类完整的候选因清单」，把它当「已找到根因」是越权：ASQ 在复杂问题上明说它只是「one of several tools… alongside others like a responsibility matrix or an action-planning matrix」。

**独点 2｜分类框架是启发式的记忆支架，可以按问题改；鱼头方向区分「找原因」与「找对策」。** ISHIKAWA 引入的 6M 是通用标签：Materials（parts/ingredients/supplies）、Machinery（设备/搬运设备/软件）、Methods（程序/技术/流程/法规）、Measurement（关键指标/量具/数据采集点）、Manpower（人/培训/技能/胜任力）、Mother Nature（环境与外部性），另可加第七个 M = Money（运营费用与资本投入）；ASQ 特别写「he also encouraged creativity in naming these categories to communicate more clearly」——**分类是可改的脚手架，不是物理定律**。中文资料给出 5M1E（人机料法环测）与 8M（加 Mission/Management/Maintenance）、营销 4P/8P、服务 4S 等变体。鱼头方向携带语义：原因型（鱼头在右）问「为什么发生问题」、对策型（鱼头在左）问「如何改善问题」、整理问题型只做结构化梳理（非因果）——**同一张图混用两种方向会让读图者误解箭头含义**。⇒ 复盘模板写清本次用哪套分类、鱼头朝哪边；跨团队比较图之前先对齐分类口径，否则「分类不同」会被误读成「结论不同」。

**独点 3｜鱼骨图的已知弱点必须显式处理：主观、非定量、同一因可归多类。** foodmate 直列两条局限——「主观性：依赖团队经验，易受头脑风暴影响；非定量：需结合数据分析工具（如帕累托、AHP）等验证关键因素」；ASQ 的实例里 calibration 同时出现在 Methods（分析方法的一个因素）与 Measurement（实验室误差的一个原因）、iron tools 同时出现在 Methods（取样）与 Manpower（维护人员），并明写「some ideas appear in multiple places」。方法上用 20/80 聚焦、关键原因一般不超过 7 个、逐条检查描述语法简明；后续用 check sheet 收集数据验证（ASQ 例：用核查表查实验室错误频率是否有规律）。⇒ 鱼骨图后必须接一步「验证门」：候选因逐条标「有数据 / 仅经验」，仅经验者不得进改进项；同一因被列多处时合并到最有解释力的一类并保留交叉引用，避免重复计数当成两个独立证据。与 §r800A 变更分析（有基线时只在差异里找因）、§r804A Tripod Beta（沿事件—屏障—人因—组织重建）、§r814B HAZOP（引导词×参数枚举偏离）分工：鱼骨图在**无明确基线时把可能因铺全**，其余各有特定锚点。

**判据（RI 落地）**：复盘画鱼骨图时验三件事——① 产出是否为「分类完整的候选因清单」而非直接宣布的根因；② 分类框架与鱼头方向是否写明、同一因归多类是否合并；③ 候选因是否有数据验证门（仅经验者不得进改进项）。三条缺一，「画过鱼骨图」不构成根因分析完成。

**判重**：全库 SKILL.md / module-memory / co-learn 对 `鱼骨图` / `石川图` / `Ishikawa` / `特性要因图` 0 专节（RI 正文有「5 Whys」「因果模型层」等异命题；wb-debug-loop / wb-subagent-delegation / ti-critical-reasoning / 采购skill 的命中均为「图/因果」语境子串，非本工具）；豆包自留地 `wb-execute-discipline` / `wb-context-compressor` WB 0 落地。

**来源与诚信**：`https://asq.org/quality-resources/fishbone`（ASQ 美国质量学会官方质量工具页，WebFetch 200 全文逐字：定义/七大工具/Ishikawa 6M 全类与 Money 第七 M/八步绘制程序/分类可创新命名/同一因多处/复杂问题需配责任矩阵/check sheet 验证/example 两则）——第一独立域·权威机构官方一手；`https://qms.foodmate.net/news/show.php?itemid=173007`（食品伙伴网质量服务中心《鱼骨图分析法 5M1E》，WebFetch 200 全文逐字：石川磐 1950s 起源/1953 川崎重工/TQM 与六西格玛/定性方法与因果树规律/原因型-对策型-整理问题型三型/5M1E 六类含义/制作五步/20-80 与关键原因≤7/主观性+非定量局限）——第二独立域·质量资讯一手；`https://www.wikiwand.com/zh-hans/articles/石川图` 与 `https://bafybeiemxf...ipfs.4everland.io/wiki/Fishbone_chart.html`（WebSearch 快照逐字：1956 石川馨《品质管理入门》/鱼头大类中类小类层级/5M1E/8M/4P/4S/5Why 配合）——第三、四独立域百科交叉，Wikiwand WebFetch 本地回退禁用（`CODEBUDDY_WEBFETCH_DISABLE_LOCAL_FALLBACK=1`）如实登记。诚信：起源年份 1953/1956/1960s/1968 多说并存、人物「石川馨/Kaoru Ishikawa」与 foodmate「石川磐」异写，均按来源并列不强行统一；鱼骨图与思维导图类比按来源族折叠。逐字全文与判非见 `references/r819B_鱼骨图.md`。

## §r822B · Kolb 体验学习循环（全文下沉 `references/r822B_Kolb体验学习循环.md`，摘要：复盘须走完整 CE/RO/AC/AE 四阶段；内容零丢失）

## §r824B · Premortem 事前验尸：把无责复盘推到事故之前（RI · 2026-11-28 实拉，HBR 原文 + fourweekmba + 牛企实操，全文见 `references/r824B_premortem事前验尸.md`）

§7.1/r738C 管事后复盘触发、r767C AAR 管每次行动薄门，本章管**事前**：项目未启动就假设它已经失败，让异议者合法发声。与 HAZOP（引导词枚举操作偏差）/red team 分工不同。
**独点1 prospective hindsight 是机制**：HBR（Gary Klein, 2007-09）逐字「By making it safe for dissenters who are knowledgeable about the undertaking and worried about its weaknesses to speak up, you can improve a project's chances of success」；其引 Mitchell/Russo/Pennington 1989 实验「prospective hindsight ... increases the ability to correctly identify reasons for future outcomes by 30%」——来源观点归属原研究，非本地实测。关键动作是把「可能出什么问题」换成「已经失败了，死因是什么」，唱衰从「反对人」变成「完成任务」。
**独点2 流程与产出是「死因→指标→责任人→触发后动作」**：HBR 流程=独立写死因（尤其平时不敢说的）→每人轮流念一条至穷尽→项目经理汇总强化方案；fourweekmba 四步 fix the outcome / explain backwards / make dissent safe / feed the plan；牛企本地版加 10 条死因门槛（第 6 条后才有真东西）、分「可防/可扛」两类、每条死因倒推可数字化的早期信号与触发后动作（「提前写好动作，等于替未来的自己做了决定」）。AI 只能列通用风险，本地风险须在场者补。
**独点3 三不适用且不替代事后复盘**：陌生领域（死因靠想象不如调研）、团队已过度悲观（会被吓死）、已拍板只想找认同（死因全是借口）三种禁用；HBR「a premortem may be the best way to circumvent any need for a painful postmortem」是「可能免去」不是「替代」；fourweekmba 对比表明确 premortem/postmortem/scenario/risk register/red team 五者问句与时机不同。
**来源与判非**：HBR 原文 WebFetch 摘要段 + WebSearch 快照逐字、fourweekmba WebFetch 触发 Cloudflare 检查页取快照、牛企 2026-10-13 WebFetch200 全文；全库 `premortem`/`事前验尸`/`prospective hindsight`/`推进式` WB 侧 0 命中（co-learn 豆包记录与 daily log 不算落地）。

## §r826B · 瑞士奶酪模型 SCM：事故是孔洞对齐的汇合，不是最后一层操作员的错（RI · 2026-11-29 实拉，Oxford JPEPSY 2023 综述全文 + Edgepedia 引 15 篇一手 + 百度百科，全文见 `references/r826B_瑞士奶酪模型.md`）

§HFACS 管四层标签分类学（本章是其母模型），§r791C Tripod Beta 仅在 IEC 62740 引言融合提及 SCM，本章专管 SCM 本体的源流、对齐机制与批评边界。
**独点1 理论归 Reason 1990、命名归 Rob Lee**：Edgepedia 逐字 James Reason 1990《Human Error》提出理论，但「Swiss cheese 之名由澳大利亚安全先驱 Rob Lee 首创，他描述里森理论的屏障孔洞会张开闭合移动；里森采用类比因简单明了」（引 RAF Air Clues 46）；百度百科独立佐证 1990 提出、IMO 采纳为海事人为因素调查指导原则、安全文化五要素被 ICAO 采纳；Reason 2000 BMJ 把医学常驻病原体+工程纵深防御+奶酪三隐喻整合。报模型时三者不可混成一句「Reason 发明奶酪比喻」。
**独点2 汇合条件 + 两类孔洞缺一不成事故**：Oxford JPEPSY 48(12):995 逐字 "accidents ... occur when multiple defenses or safeguards in a system fail"、"each slice represents a barrier, and each hole ... weakness or failure"、"a system requires a confluence of latent and active failures"、"Neither latent nor active failure creates an error alone"，圆孔=主动失效（与负面结果最贴近的不安全行为）、矩形孔=潜在失效（设计缺陷/系统中的 inevitable pathogen）；传统五层（屏障不足/不安全行为/心理前兆/直线管理缺陷/易错决策）「need not be rigidly adhered to but should provide a starting point」。复盘产出逐层写「本有屏障/孔洞属主动还是潜在/何时埋下/是否汇合」，只填最后一层不安全行为=停在症状。
**独点3 硬边界：图形简单化、不自带定量、与 STAMP 互补**：Edgepedia 批评节逐字「图形上的简单化无助于理解因果、组织、局部和个人因素之间的联系」、模型本身「不支持识别或测量孔洞的定量分析评估」；与海因里希多米诺同归线性失效事件链，与 STAMP/AcciMap/FRAM 系统论方法对照——海岸警卫队航空事故案 SCM 委员会漏系统性共因、STAMP 找出未发现的控制改进，737 MAX MCAS 分析则把 SCM（映射潜在失效对齐）与 STAMP（分析控制结构）并列互补。HFACS/AcciMap/24Model 是其后继细化；人因模型 not laboratory tested、先回溯验证再前瞻使用。不产出定量风险数、不替代 STAMP/FRAM 因果与控制结构分析。
**来源与判非**：Oxford academic.oup.com/jpepsy/article/48/12/995/7254625 WebFetch200 摘要+正文逐字 + edgepedia.org/zh/swiss-cheese-model WebFetch200 全文（引 15 篇一手含 Safety Science 2020 批评史、RAF Air Clues、FAA 2026）+ baike.baidu.com/view/4758020.htm WebFetch200 全文（≥2 独立一手域）；MBA 智库/aiknowledge WebSearch 快照交叉未冒充全文。全库 `瑞士奶酪`/`Swiss cheese`/`Rob Lee` 0 独立专节（HFACS 是后继分类学、r791C/r767C 仅融合提及），豆包自留地 WB 0 落地 ⇒「增＝加厚现有」0 新建。不替代：定量风险评价/系统控制结构分析/HAZOP 操作偏差穷举。

## §r829B · LOPA 保护层分析：全文下沉 `references/r829B_LOPA保护层分析.md`（摘要：IPL 五属性+f=f₀×∏PFD 场景级半定量；内容零丢失）

## §r831B · 全文下沉 `references/r831B_5Whys根因链.md`（摘要：本节方法论要点与来源判非完整保留在引用文件，正文腾行；与后续章节不重叠）

## §r833B · 情景意识 SA（全文下沉 `references/r833B_情景意识Endsley.md`）

摘要：SA 是决策前独立一层（L1 知觉/L2 理解/L3 预测），受 mental model 与 active goal 塑造；团队 SA≠个体求和，shared SA 是共享需求上一致；复盘按角色分列三级 SA 断点。

## §r835B · 安全论证 GSN：把「我们确信它安全」拆成可追溯的 claim→证据链（RI · 2026-11-30 实拉，SCSC 官方 + 约克大学 AAIP 两独立域）

**独点1 GSN 是论证表示法不是分析方法，核心是 goal 经 strategy 分解为 sub-goal 直到 solution 直接落证据**：SCSC 逐字「a graphical argumentation notation ... explicitly represents the individual elements of any safety argument (requirements, claims, evidence and context) and ... the relationships that exist between these elements」；「show how goals (claims about the system) are successively broken down into sub-goals until a point is reached where claims can be supported by direct reference to available evidence (solutions)」。六元素齐：goal/claim、strategy、solution/evidence、context、assumption、justification；硬约束「If we have a general strategy which is based on a number of assumptions then we will also have an obligation to demonstrate that these assumptions can validly be made」，且「Strategies often need some justification for their use」；criteria「give measures and procedures for assessing goal satisfaction」。判据：复盘要论证「改完安全了」不能只写结论，须给顶层 claim + 分解 strategy + 每层 sub-goal + 直接证据 + context/assumption/justification 显式。

**独点2 safety case 的证据让利益相关方接受，"safe enough" 须先定义可容忍残余风险**：约克大学 AAIP 逐字「A safety assurance case provides a structured approach to this, that explicitly lays out the safety claims and evidence in a clear manner through an explicit argument」；顶层 claim 示例「the system will maintain safe behaviour under all operational design domain conditions according to a tolerable level of residual risk」。六类待证 claim=ODD 定义充分/ hazard 已识别且导出安全需求/ assurance target 与可接受安全一致/未知关键场景概率经韧性与现场监控降低/设计内在可达目标且技术局限已知/已知触发条件下仍能保持安全目标。「Such arguments could be presented using notations such as GSN to improve understanding of the structure and provide traceability between evidence and claims」。但「standards and best practice ... are still in development. Additional confidence arguments will ... be required ... to explain how the evidence presented actively supports the claims」——GSN 画出结构不等于证据足够。

**独点3 GSN v2→v3 与模块化边界，和 RI 现有因果法分工**：SCSC v2→v3 逐字「use of GSN alone does not create a good argument – needs process including review and challenge」；Element Identifier 由可选改必填；「inferential/evidential links are indivisible when multiple SupportedBy relationships used」。模块化扩展 Away Goal（在本模块提出但由另一模块支持）+ Module 标识，用于跨模块复用论证。GSN 已在 Eurofighter/Hawk/英国 MoD/伦敦地铁 Jubilee 线等安全论证采用，价值在「improves the comprehension ... amongst all of the key project stakeholders」。分工：GSN 管「为何相信结论」的论证组织，不替代 FTA/ETA（致祸路径）、HAZOP（偏差枚举）、FMEA（失效模式）、MORT（管理完整性）等生成证据的分析；与 §r833B SA（决策前认知层）正交。验收四件=顶层 claim 与可接受风险定义/strategy 分解与 assumptions-justifications/每层到 solution 的 evidence 与可追溯性/独立 confidence argument 说明证据如何支持 claim。

**来源与判非**：`https://scsc.uk/documents/acwg/tpk/Safety_Case_Development_Current_Pr.pdf` + `https://scsc.uk/documents/acwg/tpk/A%20Systematic%20Approach%20to%20Safety%20Case%20Management%202004.pdf` + `https://scsc.uk/file/gc-main/GSNv2-to-v3_changes-1092.pdf`（SCSC 官方三份，WebSearch 逐字：goal/strategy/solution/context/assumption/justification/constraint/choice/criteria 定义、分解链、v3 变更）· `https://york.ac.uk/assuring-autonomy/news/blog/safety-highly-automated-driving-case-for-safety/`（约克大学 AAIP 2020-06-15，WebFetch 200 全文逐字：safety assurance case/ODD claim/六类证据/GSN traceability/标准仍在发展需 confidence argument）。`scsc.uk/r141B:1` 标准页需登录（如实登记），改由上述公开 PDF 取一手。`GSN`/`Goal Structuring Notation`/`安全论证`/`safety case` 全库 0 专节。逐字全文与判非见 `references/r835B_GSN安全论证.md`。

## §r837B · 关键事件技术 CIT：问具体事件不问习惯，类目饱和才停收（RI · 2026-11-30 实拉，辅仁大学论文 PDF + Qualitati 中文指南 + 百度百科 + 超星慕课多独立域一手，3 独点；全文见 `references/r837B_关键事件技术CIT.md`）

**独点1 问「发生了什么/做了什么/结果如何」，不问「通常怎么做」；事件须可观察且后果明确**：Qualitati 逐字「人们很难准确描述自己"通常"怎么做，却能把一个具体事件讲得很详细」；Flanagan 1954（Psychological Bulletin）原始定义=「一套程序，用于收集对既定目标具有关键意义的人类行为的直接观察」，源于二战美陆军航空队识别区分有效与无效表现的行为。**事件**=「任何足够完整、能让人对行为者作出推断的可观察活动」，当「其目的对观察者清楚、后果足够明确、对其影响几乎没有疑问时，它就是关键的」。五步=确定目标→制定计划与标准→收集数据→分析→报告；收集阶段「每次只请受访者讲一个事件，并持续追问，直到获得情境、行动和结果三要素」，回忆范围常限定过去 6–12 个月减少失真。判据：复盘访谈若停留在「你觉得哪里做得不好」是问观点，须换成「回想过去六个月某一次明显帮助/阻碍达成目标的具体经历」。

**独点2 规模按事件与类别衡量，新事件不再带来新类别即停（穷尽性），25% 门槛防个例成类**：Qualitati 逐字「研究规模按事件与类别衡量，当新事件不再带来新类别时即可停止（穷尽性）」；Butterfield 等 2009 ECIT「从第六次到第二十次访谈都没有出现新类别」；类别成立门槛「一个类别至少要有 25% 的受访者支持才能单独成立」，报告每类给定义/示例事件/事件数量/参与率。分析三步=选参照框架→提取事件并归入归纳类别→定具体程度（「类别要足够宽以便使用，又要足够窄以相互区分」）。判据：复盘归类不能凭单条生动事件立类，须报参与率与逐次新增类别数说明何时饱和。

**独点3 九项可信度检验+ECIT 愿望清单项，局限是过度采样极端事件**：Butterfield/Borgen/Maglio/Amundson 2009 ECIT 保留五步，增「愿望清单项（什么本来会有帮助）」与九项可信度检验=①录音②访谈忠实度专家抽检③第二人独立提取约 25% 记录④穷尽性逐次记新增类别⑤参与率对照 25%⑥独立归类 25% 事件匹配率通常≥80%⑦受访者交叉核对⑧≥2 领域专家审最终类别⑨理论一致性对照文献。局限逐字=回忆偏差（戏剧性事件记忆更深且重构细节）/极端事件偏斜（CIT 过度呈现难忘事件，「当日常实践很重要时，应结合日记研究或观察」）/自我呈现（促进事件美化自己、阻碍事件贬低他人）/类别主观性（两位分析者可能把同一事件归成不同类）。分工：§r767C AAR 是事后回顾四问四步（引导者只问不判）、§r795E AcciMap 六层因果映射、§r819B 鱼骨图分类穷举——CIT 管「从当事人身上采集可计数的具体成功/阻碍事件并归类」，是证据采集层不替代因果分析。验收五件=目标一句话/纳入标准(谁报告·什么算事件·时间窗)/情境-行动-结果三要素齐/饱和曲线与参与率/九项可信度检验哪几项做了。
**来源与判非**：`https://www.management.fju.edu.tw/_chinese/down.php?hFFile=tw_books_caty01331013045.pdf`（辅仁大学管理学刊论文 PDF，WebSearch 全文逐字：Flanagan 五步逐条/两基本原则/源于美空军飞行心理计划/应用领域）· `https://qualitati.com/blog/zh/critical-incident-technique-qualitative-research-2026`（Qualitati 2026-10-27 中文一手指南，WebFetch 200 全文逐字：CIT 定义/事件临界判据/五步细节/访谈提纲/穷尽性/25%门槛/ECIT 九项检验/四局限/停止规则）· `https://baike.baidu.com/item/关键事件技术/3651204`（百度百科，WebSearch 逐字：Flanagan & Baras 1954/三个重点=观察·书面记录·关键事实/STAR 法）· `https://mooc1.chaoxing.com/...`（超星慕课，WebSearch 逐字：STAR 四要素与识别记录三步骤）。DOI 10.1037/h0061470（Flanagan 原文）未直取全文，按二手转述登记。`关键事件技术`/`critical incident technique`/`Flanagan` 全库 SKILL.md 0 专节。逐字全文与判非见 `references/r837B_关键事件技术CIT.md`。

## r843A · 公正文化（全文下沉 `references/r843A_公正文化JustCulture.md` 留路由行，零丢失）

## r856B · 险兆报告（全文下沉 `references/r856B_险兆报告.md` 留路由行，零丢失）

## r869C · 偏差正常化：没出事被当成安全证据，标准就在一次次侥幸中被重定义

**独点1** Normalization of deviance(Diane Vaughan 1996《The Challenger Launch Decision》)：明确不安全的做法在没有立刻酿成灾难时逐渐被当作正常——"长潜伏期 + 被误读/忽略/完全错过的早期信号"。挑战者号 O 型圈侵蚀在 24 次成功飞行中被从异常重定义为可接受容差；哥伦比亚事故调查委员会原样借用它描述泡沫撞击的正常化。成因非个体邪恶, 是普通人在生产压力下遵循日常惯例 + 结构性保密(structural secrecy)让任一行动者看不到漂移全貌。
**独点2** 机制=反向运行的错误学习循环：每次偏差未致灾→被读作"偏差安全"→"没有事故"被当成"存在安全"(与自动化偏见中的遗漏失败同一推理错误)。CCPS 三要素：偏差是人做的、反复发生、且不立即产生坏结果。三特征(IAEC)：渐进(没人周二决定把 Cpk 从 1.33 降到 1.10)、被成功强化(跳过校准十次没出事→怀疑校准多余, 但后果滞后到保修期)、社会性(主管沉默=组织背书, 新人把偏差当"这里的做法")。文化标记："我们一直这么做""标准不现实""终检会抓到"。
**独点3** 与近邻区分：normal accidents(Perrow)=紧耦合+交互复杂系统的结构属性、未必靠学习；practical drift(Snook)=实际做法与书面程序缓慢脱钩, 常是偏差正常化的载体；latent conditions(Reason)=偏差正常化是潜在条件无声积累的主要方式。对策=基线复核(对照控制计划而非口头传统)、关键偏差强制 8D、校准到期即锁定、审计"不符合处置"趋势(use as-is 占比、8D 门槛是否悄悄抬高)。与 §r810B(偏差正常化全句)分工：那条仅一行留痕, 本条给机制/三特征/近邻判据/反制。豆包自留地 WB 0 落地。
**来源与判非**：Wikipedia Normalization of deviance(Vaughan 定义/挑战者/Lion Air/沉默文化) + systemicfailure.org(反向学习循环/结构性保密/与 Perrow Snook Reason 区分) + Oulu 大学 Carillion 崩溃论文 PDF(Vaughan 1996/三要件/跨行业案例) + IAEC 质量管理(三特征/文化标记/反制)（WebSearch 2026-12-01 全文逐字）。

## r879B · 关键决策法 CDM：问"发生了什么"而非"你怎么做的"，逼出专家默会判断（RI · 2026-12-01 实拉，Gary Klein 官方 CDM 页 + UX Brighton UXDB + KMCenter CTA 中文 + Klein 1989 IEEE 溯源，3 独点；全文见 `references/r879B_关键决策法CDM.md`）（全文下沉 `references/r895B_24Model事故致因模型.md` 留路由行，零丢失）

## r881B · 实施后评审 PIR：结项后数月才回答"投资兑现了吗"，与经验教训复盘是两道门（RI · 2026-12-01 实拉，苏格兰 SPFM 官方 + UK IPA 效益管理指南 + UK Parliament PAC + ISO 21513 解读，≥2 独立域一手，3 独点；全文见 `references/r881B_实施后评审PIR.md`）

与 §r767C AAR（紧贴行动的四问四步）、§r879B CDM（挖专家默会判断）、§r837B CIT（收具体行为事件）分工：本章专管**项目结项后、由独立于交付的评估者、对照业务论证核对效益是否兑现**。

**独点1** 官方定义与时机（苏格兰 SPFM 逐字）：PIR 是"对项目产品所实现效益的详细调查"，一般历时 **6–8 周**，由**独立于项目组**的小团队在**签署后约 9 个月**进行（实际时点由项目委员会在结项时商定）。与 PER（Project Evaluation Review）明确区分：PER 在项目临近完成 / 阶段末 / 刚签后做，**2–3 周**，目的是评估**项目管理得好不好**而非项目整体是否成功，产短报告。PIR 首要目标=调查业务论证（business case）目的是否达成并识别经验教训。

**独点2** PIR 标准问项：在 PER 的 review 项目管理/经验教训/quick wins 之外追加四条——业务论证中的需求是否满足、项目是否达成目标；估算实施与运行成本对照 out-turn 实际；已获效益对照最初预期；系统或其用法如何增强以产生更多节约或效益（gov.scot 逐字）。UK IPA Gate 5 "Review performance" 的 PIR 五问：业务论证是否在成果/运营绩效/当下与未来效益上兑现、效益管理过程多有效、与项目规模是否相称、效益模型与假设多准确、有无对未来项目有用的教训。正式**效益移交证书**（Benefits Handover Certificates）在 Project Close 前由 SRO 与效益负责人签字，把实现责任从项目组转给业务运营。

**独点3** 与 lessons-learned 的分界与失效面（ISO 21513 / TrustEd / ONES / PAC）：PIR 回答"项目值不值得做、做得好不好"（效益导向、结项后数月、独立评估者、面向 sponsor/board），复盘回答"团队下次改什么"（过程导向、阶段末/结项、团队自做、面向未来团队）；outcome review 只给发现、不自动给改进建议——把**发现**与**可能的解释**分开记录，不要把解释当已验证结论。每个效益需事前有 baseline/target/日期/owner，无 baseline 的评审只能给意见；只汇报顺利的效益会隐藏教训。UK PAC 2024：2019 年 4320 亿英镑重大项目支出仅 8% 有稳健影响评估计划、64% 完全没有评估安排；Gate 5 通常就结项，但效益实现应越过 Gate 5，缺正式 Gate 6 机制是系统性缺口。落入 agent：成果交付 ≠ 效益兑现，闭环要另设"数月后独立回看 + 对照立项承诺 + 保留 baseline"的门。来源判非：Stockertim"PIR = benefits realisation review"是通用词典口径，与苏格兰 SPFM 的 PIR（含成本/需求/系统增强）粒度不同，取官方细口径。

**来源与判非**：gov.scot Scottish Public Finance Manual《Major investment projects: PERs and PIRs guidance》（WebFetch 200 全文逐字，2026-11-05 更新，2–3 周 / 6–8 周 / 9 个月 / 四条 TOR）· UK IPA《Guide for Effective Benefits Management in Major Projects》PDF（7.75–7.82 逐字，移交证书/Gate 5/PIR 五问/"tick box exercise"）· UK Parliament PAC《Delivering value from government investment in major projects》（8%/64%/Gate 5 vs Gate 6 逐字）· imhora ISO 21513:2026 解读（evaluation vs lessons 对照表/四步/时点）· TrustEd Institute CBAP PIR（3–6 个月/效益导向）· SmartGecko IPA benefits management（benefit/disbenefit/owner/SRO）· ONES outcome review vs retrospective（发现与建议分离）。豆包自留地 WB 0 落地。

## r884B · 意义建构 sensemaking · 全文下沉 `references/down_RI_r884B_意义建构sensemaking.md`（摘要：Weick 七属性（身份/追溯/施为/社会/持续/提取线索/合理性优于准确）、写下的因果链是"讲得通"故事非当时实录、复盘三栏设防）

## r888B · STPA 系统理论过程分析：事前找"组件都正常却仍不安全"的交互危害（RI · 2026-12-04 实拉，≥2 独立域一手，3 独点；全文见 `references/r888B_STPA系统理论过程分析.md`）

**独点1 · STPA 事前 vs CAST 事后是同一 STAMP 镜片的两个方向，选工具先问"损失发生了吗"**：ICAO 官方逐字 — "STPA is a proactive and holistic hazard analysis... derives from STAMP"；"CAST is a reactive incident/accident analysis technique... STPA seeks to identify... potential causes of negative events before they occur... CAST is more suited to investigate a particular event that already happened." 本技能 §r734B CAST 是事后逆向重建控制结构找系统性成因；STPA 在事前界定损失/危害/约束、构建控制结构、找不安全控制行为与致因场景，把结果灌进需求/设计/运行。复盘/审查先分流：已发生损失→CAST/FTA；尚在设计的前瞻系统→STPA。

**独点2 · 安全是涌现属性，组件各自安全≠系统安全**：ICAO 逐字 — "safety is seen as an emergent property of work systems, and not as a property of their components"；"components that are deemed safe or reliable in isolation may nevertheless interact in ways that erode safety"。STPA 专攻**组件间非预期不安全交互**而非仅组件失效，与 FTA/ETA（布尔组合/序列）、HAZOP（引导词偏差）互补：后两者聚焦任务层/操作员，STPA 覆盖整个系统层。Leveson 2011 逐字："accidents are the result of a complex process that results in the system behaviour violating the safety constraints"。

**独点3 · 四步流程 + 控制动作五问 + 定性边界**：四步（UL 官方/三个皮匠逐字）=定义损失和危害→构建分层控制结构→识别不安全控制行为→识别危害致因因素；STAMP 三概念=安全约束/分层控制结构/过程模型。对控制动作五问（Leveson & Thomas 手册）：是否发危险指令/漏必要指令/太早太晚顺序错/有用动作停太早或拖太久。边界=本质定性难给发生概率；跨层级>4-5 层交互网络认知负担大；部件故障仍需可靠性工程处理——STPA 不替代它、也不列尽未来每种组合。

**来源与判非**：ICAO 官方 STPA SRM PDF 全文逐字（proactive/holistic/emergent/STPA vs CAST/Leveson 2011）· UL 官方中文全文逐字（框架非方法/四步/共同结构）· 三个皮匠报告全文逐字（三概念/四步/与传统区别/四局限）· 人民日报客户端全文逐字（反馈控制回路/两任务）。均 2026-12-04 WebFetch 200 逐字。`STPA` 全库 SKILL.md 0 命中；§r734B CAST 为异命题；豆包自留地 WB 0 落地；中文三源与 ICAO 英文一手来源族不同不折叠。

## r891B · 群体思维 groupthink：复盘要问「异议为何没上台面」，不是只问「谁做错了」（RI · 2026-12-04 实拉，≥2 独立域一手，3 独点；全文见 `references/r891B_群体思维.md`）

**独点1 · Janis 定义与八症状三簇：群里"没人反对"是失效信号而非共识证据**：Simply Psychology 逐字引 Janis(1972,p.9) — "the mode of thinking that persons engage in when concurrence-seeking becomes so dominant in a cohesive ingroup that it tends to override realistic appraisal of alternative courses of action"；"a deterioration of mental efficiency, reality testing, and moral judgment that results from in-group pressures"。八症状分三簇：高估群体权力/道德（无懈可击错觉、对群体道德深信）、封闭（集体合理化、对外部刻板成见）、趋同压力（自我审查、一致错觉、直接施压、自封卫道士 mindguards）。⇒ 复盘检查表增加一问"这次决策里，有没有议题因为挑战群体/领导的核心假设而根本没上桌"；与 §r771C 防御惯例分工：那条管个人自我保护阻断双环学习，本条管群体共识压力让"现实检验"整体降级。

**独点2 · 六前提 + 沉默=赞成的错觉 + 群体转移：把"一致通过"当作独立证据是误读**：科普中国逐字 — "群体对于从众的压力使群体对不寻常的、少数人的或不受欢迎的观点得不出客观的评价"；"长时间处于集体沉默状态，没有人发表见解，而后人们又会一致通过。通常是组织内那些拥有权威，说话自信，喜欢发表意见的主要成员的想法更容易被接受，但其实大多数人并不赞成这一提议"；"如果某个人保持沉默，大家往往认为他表示赞成...缺席者就被看作是赞成者"。CKO 列三诱发因素（高凝聚力/排斥孤立不同意见/命令式领导）与六后果（讨论局限少数方案、多数方案的负面影响得不到深入研究、听不到专家意见、只收集易得信息、迷信既定决策不考虑替代）。群体转移 groupshift / 群体极化使决定更极端（谨慎→更保守、多数→更冒险），三解释=责任扩散/文化价值/信息分配。⇒ 复盘里"全员同意""没有异议"不得写成决策质量证据，须追问沉默者、看是否限定方案集、看专家与局外意见是否真被纳入；与 §r755C「沉默当事人须被专门引出」分工：那条给会议实操，本条给为何沉默会变成假共识的机理。

**独点3 · 对策是结构性反声通道，且证据是 mixed 不是定论**：八条预防（CKO/百度百科/科普中国交叉）— 指定故意唱反调者 devil's advocate、鼓励每人做评论家、领导者不在开头表态、设独立讨论团队并细分小组、与局外人交流、邀请外部专家、征集匿名意见、"在最终决定前作一暂停，给成员的最后一个机会来确定并说出自己的保留意见"。但 Simply Psychology 自陈 mixed evidence — "Independent tests like the Challenger disaster analysis found several symptoms, but not the cohesiveness Janis's model predicted"，且高凝聚力与症状的关系"later research has questioned how reliable this link actually is"。⇒ 验收看"有没有结构性反对意见通道且被执行的证据"，不看"主持人说欢迎大家提意见"；同时如实声明群体思维是 heuristic 框架而非已证因果律，不得把"我们没开反思会"直接定为事故原因。

**来源与判非**：Simply Psychology《Groupthink》WebSearch 全文逐字（Janis 1972 定义两句/八症状三簇/antecedents/Bay of Pigs/Challenger 反证/devil's advocate+delayed leader input+outside consultation）——该域 WebFetch 遇 Cloudflare 拦截（onrocket.site 跳转），如实登记未冒充 200；科普中国《群体思维》WebFetch 200 全文逐字（定义/Janis1972-1977-1982/集体沉默与权威错觉/沉默=赞成/群体极化与 groupshift/三中介变量研究不一致）；CKO 学习型组织网《团队迷思》WebFetch 200 全文逐字（三诱发/六后果/八预防/八症状含自命卫道士）；百度百科《小集团意识》WebSearch 逐字（八症状/匿名反对/第二次机会）。≥2 独立域均 2026-12-04 逐字。`群体思维`/`groupthink`/`小集团意识` 全库 SKILL.md 本体 0 专节；与 §r771C 双环/防御惯例、§r755C 复盘会、§r742C 决策时间线分工不复用；豆包自留地 WB 0 落地。

## r893B · 海因里希因果连锁（多米诺）：事故是五块骨牌依次倒下，抽掉中间一块即断链（RI · 2026-12-05 实拉，≥2 独立域一手，3 独点）

与 §r856B 险兆报告（1:29:300 频度金字塔）、§r826B 瑞士奶酪（多层孔洞对齐）、§r804A Tripod Beta（事件-对象-变更代理三要素）分工：本章管**最早的事故因果链模型本身及其被现代因果论取代的边界**。

**独点1 · 五因素按 M→P→H→D→A 顺序依次触发**：百度百科逐字「事故是由遗传及社会环境、人的缺点、人的不安全行为或物的不安全状态、事故、伤害五个因素依次作用的结果」——M 遗传及社会环境、P 人的缺点、H 不安全行为/物的不安全状态、D 事故、A 伤害；ILO 官方（Occupational safety and health）逐字 "He proposed a 'five-factor accident sequence' in which each factor would actuate the next step in the manner of toppling dominoes lined up in a row"，并记 Heinrich 1931 归因 88% 不安全行为 / 10% 不安全状态 / 2% acts of God。

**独点2 · 控制点是抽掉中间骨牌 H（不安全行为/不安全状态），但该模型已被多因论取代**：百度百科逐字「企业安全工作的中心就是防止人的不安全行为，消除机械的或物质的不安全状态，中断事故连锁的进程而避免事故的发生」；ILO 逐字 "the key domino to be removed from the sequence being number (unsafe act together with mechanical and physical hazard)"，并明确 "This domino theory was replaced by the Theory of Multiple Causation"——单次事故由行为类（态度/知识/技能/身心）与环境类（防护缺失/设备劣化/不安全程序）多因素组合致因，「rarely, if ever, is an accident the result of a single cause or act」。

**独点3 · 局限必须写进报告，不可拿 1931 年的单链当现代根因结论**：百度百科评价逐字「对事故致因连锁关系描述过于简单化、绝对化，也过多地考虑了人的因素」；超星慕课与建设工程教育网均记 Bird/Adams 把连锁论改造为以"管理失误"为起点的现代因果连锁（管理失误→个人原因/工作条件→不安全行为/状态→事故→伤亡）。⇒ 复盘落点：把"不安全行为"当作**待解释的近因**而非根因终点，继续向上追管理/环境/系统层；把线性单链当完整根因、或拿 88/10/2 比例当当代统计，均判违规。

**来源与判非**：ILO 官方《Occupational safety and health》PDF（WebFetch 本地回退禁用如实登记，WebSearch 逐字快照：domino theory/88-10-2/five-factor/key domino/multiple causation 两类/Iceberg 理论）· 百度百科《海因里希因果连锁论》WebFetch 200 全文逐字（五骨牌 M/P/H/D/A/移中间骨牌/评价局限）· 超星慕课 2.3.2 事故因果连锁理论（1931《工业事故预防》原文顺序）· 建设工程教育网（现代因果连锁 Bird/Adams）四域交叉，均 2026-12-05 逐字。`海因里希因果连锁`/`多米诺骨牌理论`/`Heinrich` 全库 SKILL.md 本体 0 专节（险兆报告 r856B 仅用 1:29:300 频度比，异命题）；豆包自留地 WB 0 落地。

## r895B · 24Model 事故致因模型：把「管理缺欠」拆成组织/个人两层四阶段，反向即预防链（RI · 2026-12-05 实拉，≥2 独立域一手，3 独点；全文见 `references/r895B_24Model事故致因模型.md`）

与 §r893B 海因里希（线性骨牌）、§r795E AcciMap（六层映射）、§r826B 瑞士奶酪（多层孔洞）分工：本章专管**双层四阶段行为控制缺欠定位与反向预防链**。
**独点1 · 2层×4阶段**：安全文化（根源）→管理体系（根本）→习惯性行为（间接）→一次性行为+物态（直接）→事故；组织层=前两、个人层=后两，四阶段=指导/运行/习惯/一次性（超星逐字）。
**独点2 · 原因具体化+行为演化**：间接=安全知识/意识/习惯不足，根本=管理体系缺欠，根源=安全文化欠缺；「一次性行为来自习惯性行为...运行行为为安全文化指导行为所导向」；应急部「换人不如换文化/制度」，二八定律组织主宰80%。
**独点3 · 反向预防链+责任划分**：致因链反向=预防链；责任=直接（最近动作/物态）/间接（知识意识习惯缺乏者）/主要（管理团队）；「每个原因可用实际方法解决」是相对 Reason 模型最大特点。
**来源与判非**：航安在线 + 超星慕课全文逐字 WebFetch200；应急管理部 docx 本地回退禁用如实登记、百度百科交叉；`24Model` 仅 §r826B 未采纳一句被提及，判「增」不删有效声明。

## 七、复盘准入与行动项存活率（2026-11-08 r706C 实拉）

> 与 §五 分工：§五 给「无责仪式 + 根因三法 + 五问」；本节给**开不开复盘、复盘中写什么才算数、行动项为什么大批死掉**。§5.4 已定「owner + 到期日 + 验证测试」，本节不重复这三项，只补它没覆盖的准入、动词、存放位置与关闭态。

### 7.1 ★触发条件必须在事故之前定义

- Google SRE 逐字："It is important to define postmortem criteria before an incident occurs so that everyone knows when a postmortem is necessary. In addition to these objective triggers, any stakeholder may request a postmortem for an event."
- 客观触发器清单（照搬其结构，个人场景映射）：用户可见降级超阈值 · 任何数据丢失 · 需人工介入回滚/改道 · 解决时长超阈值 · 监控失效（意味着靠人发现）。
- 判据：**「要不要复盘」不应该由当事人事后凭感觉决定**——事后判断会被「这次好像不严重」「已经修好了」系统性稀释；事先写死阈值 + 允许任何干系人提名，才不会漏掉最有价值的失败。
- 另有一层：**复盘文档与复盘会议是两个东西**——postmortem 是 artifact，incident review 是同步会议；文档应在会议开始前就存在，不是在会上现写（incident.io 指南）。

### 7.2 贡献因素 / 缓解因素 / 风险三分，拒绝单一根因

- incident.io 逐字：Contributors "not as 'root causes' but as a set of conditions that allowed the incident to happen, or made it as bad as it was"；并单列 **Mitigators**（哪些控制奏效、减小了影响，值得强化与共享）与 **Risks and learnings**（如「只有一人懂该系统」的 key person risk）。
- 判据：**只找「那个根因」会漏掉两半信息**——让事故变严重的条件（contributors）和让事故没更糟的条件（mitigators）。后者是「应保留」的证据来源，不写就等于下次可能把它删掉。
- 与 §5.2 的 5 Whys/FTA 不冲突：那两法用于向机制层下钻；本条管**下钻前先把面铺开**，避免一开始就锁死在一条因果链上。

### 7.3 ★行动项动词门：过程动词不算行动项

- incident.io 逐字："'Review', 'explore', 'investigate' describe activity, not change. They are easy to start and impossible to finish in any meaningful sense. Prefer verbs that create a visible result: add, remove, change, update, test, deploy."；"If an action starts with 'review', it's worth asking what decision that review leads to - and making that the actual action."
- 对照表（写进复盘模板的硬门）：

| 过程动词（禁作最终行动项） | 结果动词（可验收） |
|---|---|
| Review / Explore / Investigate / Discuss / Consider / Evaluate | Add / Remove / Change / Update / Test / Deploy |

- 判据：**「复查监控」永远没有完成态**；把它改写成「这条 review 要导向什么决定」，把决定本身写成行动项。接 §5.4「加强意识不可验收」，本条给可机检的动词白名单。

### 7.4 行动项的四种死法 + 第五种（系统性）

incident.io 逐字归纳（"How actions die"）：

1. **Nobody owns it** —— "the team should improve monitoring" 是共同意向不是行动；名字才是意向与承诺的分界。
2. **It lives in the wrong place** —— 只写在复盘文档或临时表格里，不进日常真正打开的工具（tracker），等于借来的时间。
3. **It's a direction, not a task** —— "Improve alerting" 是罗盘方向不是目的地，没有「yes, done」的那一刻。
4. **Nobody checks** —— 没有人在既有的站会/交接里问一句「还有未闭环的复盘行动吗」。
5. **系统性问题是 leadership problem** —— 「理清组件归属」「改激励结构」不该伪装成工程任务塞进 sprint；正解是具名缺口 + 量化后果 + 具体方案 + 给对层级的人 + 期限（例："Component X has no clear owner, which meant it took 40 minutes to find someone…Can we assign ownership to Team Y by end of month?"）。

**反近因偏差（soak time）**：incident.io 指南逐字 "with the influence of recency bias … there's a temptation to prioritize tasks that may not be worth the effort"，故建议给负责团队一段沉淀时间再决定是否承诺，并「we'd encourage you to avoid committing to actions until the owning team has had time to … weigh up the relative importance」；行动项应与事故严重度成比例，讨论时还要看二阶效应（新行动可能引入新风险）。⇒ **复盘会上当场拍出的长清单不是成果，是偏差产物**。

### 7.5 ★无责 ≠ 无人负责：blame 向后，accountability 向前

- incident.io 逐字："Blame is backward-looking. Accountability is forward-looking."；"we're assigning ownership of the fix, not responsibility for the incident"。
- 与 §五 张力互补：§5.1 要求语言中性「什么条件允许了事件」，本条补上**为什么仍需具名 owner**——两者不矛盾，因为归属的是「未来的修复」而非「过去的过错」。缺这句，团队会误把无责读成「行动项不用写名字」，正好触发 7.4 第 1 种死法。
- 复盘会上主动把这句话说出来，能显著降低认领阻力。

### 7.6 关闭是显式动作（三类终态）

- incident.io 逐字："closing a post-mortem should be a deliberate act. Either the actions are done, or they've been explicitly deprioritised with a reason… 'We decided not to do this because the risk is low and the effort is high' is a completely valid outcome. What tends to go wrong is the action quietly rotting in a backlog until it gets archived and forgotten."
- 三类合法终态：**已完成（有验证）** / **显式降优先级（写明理由）** / **升级为系统性问题（交对应层级）**；第四类「静默腐烂到归档」是唯一非法态。
- 节律：不新开会，在已有仪式里加一句常设问题 "any open incident actions?"（两分钟），加两星期一次轻提醒；长期挂起的同类行动是信号——要么真不重要（显式关），要么有结构性阻塞（上报）。
- **闭环要可见**：下次复盘时点名「上次那条告警真的拦住了一次故障」，让「行动项 → 被预防的事故」这条因果被看见，否则没人愿意认领下一条。

### 7.7 写作质量与时效（SRE workbook 好复盘五特征）

- **Promptness**：事故结束后一周内写完并传阅；原文 "The longer you wait, the more they will fill the gap with the products of their imagination"。
- **可量化 + 数据驱动**：影响给出数字（用户数/时长/命中率），结论所依据的原始数据要能从文档点开；长日志/聊天记录做摘要、原文留链接。
- **面向超出直接团队的读者**：Background / Glossary 不能空，术语先解释（接 §三 模板，补其缺项）。
- **行动项五要素**：owner + tracking number + priority + verifiable end state + 按主题分组并区分 **Prevent / Mitigate**（本条只作为 SRE 原文归档，不与 §5.4 的三要素重复主张）。
- **深度**：不止查故障邻近区域，跨团队看影响与系统缺陷。

## 十、复盘提问的四道语言闸门（r940A · 来源：PagerDuty Postmortem Docs《The Blameless Postmortem》`postmortems.pagerduty.com/culture/blameless/`，2026-11-18 实拉，26,922 B / hash `c0c23ebd1dc8`）

- **（r940A-1）疑问词门：问 what / how，不问 who / why**：原文给的原话级建议是"Ask 'what' questions（你当时以为在发生什么？你下一步做了什么？）"、"用 how 问题让人描述**允许事件发生的条件**"，并明确"**避免 why**，因为它迫使人为自己的行为辩护，从而把归因推回个人"。→ 修正本技能 §5.3 的问法：**"为什么没能更早发现"是典型的 why 问句**，会把责任压回当事人；改写成 **"当时有哪些信号已经存在？哪些信号本可以更早亮？"**。判据：**换一个疑问词，就换了归因方向**——这是零成本、可机检的语言级干预。**提升层**：模型（提问设计）。
- **（r940A-2）确认偏差要配"结构性反方"，且反方不能由队内一人扮演**：原文的反制是 appoint someone to play devil's advocate **或邀请外团队来提任何问题**，理由是**队内已经"习以为常"的假设只有外人问得出**；同时原文提醒 devils advocate 容易引入对抗情绪。→ 判据：**"我们都同意"不是证据，是共同盲区**；复盘要么请一个无利害关系的外部提问者，要么把"反方"角色显式轮换并规定只提问题不下结论。**提升层**：工作流（复盘流程）。
- **（r940A-3）把主语从"你"抽象成"一个响应者"（inspecific responder）**：原文的落地句式是"**Anyone could have made the same mistake**"——问"一个响应者在那个界面、那条告警、那个时间压力下会怎么做"，而不是"你为什么这么做"。→ 与 §8.3 替换测试的分工：**替换测试是判定"该不该问责"的分析工具，本条是访谈时的措辞装置**——同一事实，换成不特指的主语后，其他人也敢补充"我当时也看到过同样信号"。判据：**具体到人只会得到辩解，抽象到角色才能得到系统因素**。**提升层**：模型（措辞装置）。
- **（r940A-4）出现防御时用 contrasting 先修关系再继续**：原文给的两段式是——先说什么**无意**（"我无意暗示你能力不行"），再说什么**有意**（"我想问的是哪些情境因素会让任何响应者这样做"），并重申复盘的共同目的（理解系统因素、协作找动作）。→ 判据：**防御不是态度问题，是安全感被威胁**；此时继续追问事实只会加固防御，必须先恢复 mutual purpose / mutual respect 再回到分析。**提升层**：工作流（会议主持）。

## r944B · 复盘证据留存五条：事件流不是状态快照 · 压缩损失有配额 · 调用与结果成对不可劈 · "没改"要显式声明 · 截断的输出不算摘要（来源：OpenClaw 官方《Session state on disk》`docs.openclaw.ai/reference/session-management-compaction/store.md` 5,821 B / `cce6e290d088` +《Compaction》`docs.openclaw.ai/concepts/compaction.md` 42,384 B / `260742ba2280`，2026-11-18 实拉）

- **（r944B-1）复盘要读 append-only 事件流，不要读可变的"当前状态"**：持久化分两层——①**session rows**：`sessionKey -> SessionEntry` 的 key/value 映射，装当前 session id、最后活动、开关、token 计数，**可变**；②**transcript events**：**append-only、树结构**（每条有 `id` + `parentId`），存对话、工具调用与压缩摘要，**用于重建后续轮次的模型上下文**。压缩摘要与 token 测量**直接留在转录里，不另存 checkpoint 或快照副本**。→ 判据：**状态会被覆盖，事件不会**——要复盘"当时到底发生了什么"，只能读事件流；而"不另存副本"是有意的取舍：**单一真源，避免两份历史互相打脸**。**提升层**：工作流（证据存储）。
- **（r944B-2）压缩的损失是有配额的，用户说的话优先于工具输出**：内置压缩一次请求摘要旧历史；每次请求输入上限 **160,000 字符（约 40k token）**（摘要模型窗口更小则更低），装不下时按固定顺序填：**最新消息逐字，占一半预算** → **较早的用户消息（承载 ask / decision / correction），占四分之一，每条裁到 2,000 字符、尽量均匀铺开** → **最旧消息，占十分之一** → **其余消息均匀抽样，每条裁到 6,000 字符**。每个缺口都**标注"漏掉了多少条"**，并明确要求摘要器**不许猜被漏内容、必须保留上一版摘要的事实**。→ 判据：**"留什么"是可以设计的**——用户的指令与修正比工具噪音值钱；复盘时看到摘要没写某段，不等于没发生，**缺口计数就是可追溯性的把手**。**提升层**：工作流（上下文预算）。
- **（r944B-3）"调用 + 结果"是一个证据单位，切分点不许劈开**：压缩选切点时，**assistant 的 tool call 与对应 `toolResult` 成对保留**；切点落在工具块内部就把边界移开，保证配对完整、当前未摘要的尾部也完整。普通长工具结果按 **2,000 字符投影**（**保留首尾**，让终端退出码这类结论活下来）；历史超上限时，较旧的工具结果降到 **500 字符**投影。→ 判据：**只有调用没有结果的记录，既不能证明做成了、也不能证明没做成**；归档与复盘都要按"一对"存，别只留摘要里那句"跑过了"。**提升层**：工具（证据原子性）。
- **（r944B-4）"没改"必须由工具结果显式声明，不能从错误推断**：压缩与分支摘要**只在对应工具结果明确报告 `changed: false` 时**才省略该文件的修改元数据；同一路径更早的修改仍照记；**结果缺失、或错误但没有该显式结论，一律保守处理**——原文："**an error alone does not prove that no file changed**"。→ 判据：**"没有证据表明改了" ≠ "没改"**，只有显式的否定证据才配用来消掉风险项；把报错当"无事发生"是最常见的假阴性。**提升层**：模型（证据推断）。
- **（r944B-5）被截断的摘要不算摘要，宁可保留原文**：内置摘要会**拒绝被模型输出 token 上限截断的响应，即使里面已经有摘要文本**；`mode: "default"` 下自动压缩对无效输出**重试一次**，手动压缩**直接报失败、不重试**；若无有效摘要，**原始历史留在上下文里、不写压缩条目**；分支导航同样拒绝截断摘要且不改当前分支。→ 判据：**"看起来像摘要"不是交付标准**——完整性检查（是否被截断／是否有可见正文）必须前置；产出不合格就回退到未压缩状态，而不是带病替换。**提升层**：模型（输出校验）。

## r949B · 复盘证据五条：账本无内容≠可公开 · 采集开关须事发前开 · 执行≠关联 · 四态字段与 unknown≠allowed · 动作发生≠授权成立（来源：OpenClaw 官方《Audit records》`docs.openclaw.ai/cli/audit.md` 21,411 B / `8f7ce1635ae3`，2026-11-18 实拉）

- **（r949B-1）审计账本只存元数据，但"不含内容"不等于"可公开"**：账本记录 **identity、ordering、provenance、action、status 与归一化 outcome codes**，**永不存内容**，消息标识只以**装机本地密钥化假名**出现；但它**与对话转录分离**，导出仍属**敏感运维元数据**——agent/session/run id、时间、渠道、结果、稳定 HMAC 引用**可以互相串联**，必须用与其他运维记录同级的访问控制与保留策略。→ 判据：**复盘材料的敏感度按"可关联性"判，不按"有没有正文"判**。**提升层**：工作流（证据治理）。
- **（r949B-2）采集开关决定"能不能复盘"，而且只能事前开、不回填**：run 与 tool 活动记录**默认开**，**execution identity 在新装与升级后默认关**（须显式 `logging.audit.executionIdentity true`，且依赖 `logging.audit.enabled`），**message 记录也单独默认关**（设 `direct`/`all`）；这些开关**无需重启**，但**只影响后续事件、不回填历史**，已有记录保留 **30 天**；`openclaw agent exec` **默认删掉临时 state 目录**——它的审计证据随隔离运行一起被丢弃，要留必须显式 `--state-dir`。→ 判据：**"事后想查"必须在"事前已开"**；复盘设计的第一问是"当时有没有采"。**提升层**：工作流。
- **（r949B-3）"同一次执行"与"同一关联"是两回事，多匹配绝不静默取一**：每个被准入的外层轮次有独立的 **`executionId`**，**`contextId`** 标识其不可变证据记录，而 **`runId` 只是可能被共享的会话/路由/恢复关联**；`--run --explain` 用来发现留存的执行，单命中直接解析，**多命中返回 `ambiguous`、最多列 50 个候选并要求显式选择**——原文明确 **"绝不静默选第一个或最新的执行"**。→ 判据：**按 runId 归因会把他人的执行证据算进本次复盘**；每条结论必须绑 executionId。**提升层**：工作流（证据归因）。
- **（r949B-4）每个字段都有四态，禁止从会话键/设备/显示名/共享凭据推断"是谁"**：字段取值为 **`present` / `absent` / `unknown` / `unsupported`**；CLI **不从 session key、device id、display name 或共享凭据推断用户**；直连本地运行显示 **`local-cli` ingress、invoker absent、coverage `unattributed`**，其准入回执是 **`not-applicable`**（因为没有证明做过身份感知策略/授权评估）；渠道入口的 **`unknown` 表示"受支持集成未能提供有效证据"，永不表示 allowed**，**`unsupported` 只留给"有名字但没有权威入口集成"的路径**；插件提供的发送者或结构化复制出来的解析结果**都不能把这两态升级**。→ 判据：**复盘里的"不知道"必须保持不知道**；把 unknown 折叠成 allowed/denied 是最常见的伪结论。**提升层**：工具。
- **（r949B-5）`enforced` 要不可变绑定精确匹配；"动作发生"与"授权成立"分两栏**：`enforced` 要求审批的**不可变 owner-local 绑定**与所选 **context + execution + run 精确一致**；缺失/畸形/不匹配分别报 `operator_approval_execution_link_missing` / `_malformed` / `_mismatch`，coverage 记 **unknown**、且不给 grant 引用；检查器**绝不从 runId、会话元数据、时间戳或留存执行数量重建绑定**。投递回执分层：`message_queued`（队列接管）→ `message_platform_started`（渠道适配器开始发送）→ `message_delivered`（拿到可见投递标识），失败分 `_queue` / `_platform_send` / `unknown` 阶段，另有 `message_suppressed_*`（钩子或归一化器有意不产出）；**传输进度不算授权**，成功也**不会把先前的 gate 升级成"已授权"**。→ 判据：**"发出去了"≠"被允许发"**；复盘结论里动作、授权、证据覆盖各占一栏。**提升层**：工作流。

## r953A · 回滚复盘五条：三处版本一致 · 降级不回退迁移 · 恢复点按"代"成套 · 备份须 WAL-aware · 恢复终点是验证通过（来源：OpenClaw 官方《Rollback and recovery》`docs.openclaw.ai/install/updating/rollback-and-recovery.md` 32,185 B / `245eeffaf725`、《Gateway and service recovery》`docs.openclaw.ai/cli/doctor/recovery.md` 18,523 B / `3a36f238106d`，2026-11-19 实拉）

- **（r953A-1）复盘升级事故，先证明"我改的是我以为的那个东西"：三处版本必须分别核**：`openclaw --version` **只报 CLI 版本**；`openclaw status --json` 里要把 `update.root` 与 `gatewayService.layout.packageRootReal` 对比，`entrypointReal` 是服务真正跑的二进制，`installationDrift` 解释不一致；运行时还要单独核 `node -p "process.execPath + ' ' + process.version"`——**服务可能选了跟你 shell 不同的 Node**。→ 判据：**包路径、入口、运行时是三件事**，只对版本号会漏掉"CLI 升了、服务还指着旧安装"这类事故。**提升层**：工作流。
- **（r953A-2）降级只换代码，不回退状态——迁移是单向的**：降包**不会**撤销 config 或数据库迁移；state 一旦迁到旧版不支持的格式，**受支持的恢复只有"用匹配版本的已验证升级前备份还原"**；`OPENCLAW_ALLOW_OLDER_BINARY_DESTRUCTIVE_ACTIONS=1` 只用于有意的 CLI 恢复动作，**不逆转迁移、不绕过兼容检查**，服务启动也会忽略它；**不要改 schema 标记、不要重建已退役表来骗过校验**。→ 判据：复盘里必须把**代码回滚**和**数据回滚**分成两件事写，否则"我回滚了怎么还坏"会反复出现。**提升层**：模型/工作流。
- **（r953A-3）一个恢复点是"一代"成套的，跨代混搭是最隐蔽的损坏源**：完整恢复点必须同时覆盖 **①匹配的包版本/源码修订与构建运行时 ②`openclaw.json`（含 `meta.lastTouchedVersion`）③`state/openclaw.sqlite` 与每个 agent 的 `openclaw-agent.sqlite`（含配到默认布局之外的库）④该安装需要的 workspace、凭证与保留原件**，而且**必须来自同一备份代**；**不许**把"升级前的 config / 共享库"和"升级后的 per-agent 库"拼在一起（反向也不行）；`auth-profiles.json.sqlite-import.*.bak` 之类是**迁移输入或恢复产物，不是活的凭证库**——只还原这些 JSON 而没有配套的 per-agent 库，凭证状态并没有回来。→ 判据：**每一件都"看起来对"不代表它们属于同一天**；混代还原会把两代的不变量拼成第三种状态。**提升层**：工作流。
- **（r953A-4）备份要 WAL-aware，还原要离线，单文件拷贝是备份幻觉**：用 `openclaw backup create --verify` 产出**已验证、感知 WAL**的归档；**绝不只拷主 `.sqlite`**——已提交的数据可能还在 `-wal` 里；还原时用**已验证的合并库、离线**进行，**不要**把它与另一代的 `-wal` / `-shm` 混用。→ 判据：**"文件在"和"数据在"是两回事**；复盘时若只核对了文件大小/存在性，等于没验备份。**提升层**：工具/工作流。
- **（r953A-5）恢复的终点是"验证通过"，不是"起来了"**：恢复期间先在 Gateway 环境设 `OPENCLAW_NO_AUTO_UPDATE=1`，**防止 auto-updater 立刻把新版又装回来**；恢复后按顺序核 `openclaw --version` → `openclaw health` → `openclaw gateway status --deep --json` → `openclaw doctor --lint --json` → `openclaw update cleanup --dry-run`，**全过才算恢复完成**。原文明确：**"进程在跑"或"端口有人监听"不等于就绪**（running process or owned listener alone does not mean ready）；readiness 预算耗尽时服务保持运行但**必须告警"未验证就绪"**，而**无法确认所有权的还原要记为"恢复待定"，不能声称已安全重启**。→ 判据：**把"能连上"当"修好了"是复盘里最常见的假阳性**；恢复状态只有"已验证"和"未验证"两档。**提升层**：工作流。

## 十一、多 agent 复盘：先分失败类别，再判致命性，最后才谈归因（来源：MAST《Why Do Multi-Agent LLM Systems Fail?》`arxiv.org/abs/2503.13657` + HTML v3 附录 A + TRAIL《Trace Reasoning and Agentic Issue Localization》`arxiv.org/abs/2505.08638` +《Which Agent Causes Task Failures and When?》`arxiv.org/abs/2505.00212` + Agent-as-a-Judge `arxiv.org/abs/2410.10934` + PagerDuty《Postmortem Process》`response.pagerduty.com/after/post_mortem_process/`、《The Blameless Postmortem》`postmortems.pagerduty.com/culture/blameless/` + Atlassian《Incident postmortem》`atlassian.com/incident-management/postmortem`，2026-12-06 r1122C 十站逐站实拉）

- **★别用"模型不行"概括多 agent 失败：先归到 3 类 14 模式**：MAST 由 150 条 trace、专家标注、`kappa = 0.88` 得出 14 个失败模式，聚成三类——**系统设计（FC1）**：违任务规格 11.8%、违角色 1.5%、步骤重复 15.7%、丢对话历史 2.8%、不知终止条件 12.4%；**agent 间失配（FC2）**：对话重置 2.2%、该问不问 6.8%、任务脱轨 7.4%、隐瞒信息 0.85%、忽略他人输入 1.9%、推理-行动不一致 13.2%；**任务验证（FC3）**：过早终止 6.2%、未验证/不完整 8.2%、错误验证 9.1%。原文还明确「a well-designed MAS can result in performance gain when using the same underlying model」。→ 判据：**复盘第一条先打标签（FC1/FC2/FC3 + FM 编号），标签打不出就别谈根因**；同一模型下设计可改，所以"换更强模型"不能作为首选项。**提升层**：工作流（复盘分类骨架）。
- **★成功轨迹也不是零失败：致命项与非致命项要分列**：MAST 附录 J 三条发现——「Successful runs are not failure-free」；「Certain failures, such as 1.5 Unaware of Termination Conditions and 2.4 Information Withholding, appear almost exclusively in failed runs, suggesting they are critical bugs」；而「3.2 No or Incomplete Verification and 3.3 Incorrect Verification appear frequently even in successful runs」。→ 判据：**复盘抽样必须含成功样本**；把 FM 分两栏——"出现即大概率失败"（1.5 / 2.4 类）优先堵，"出现但不致命"（3.2 / 3.3 类）按系统性弱点排期。只看失败样本会高估验证类问题、漏掉成功里的隐患。**提升层**：工作流（抽样与分级）。
- **★"验证过"要问是哪一层：低层检查通过不等于任务成立**：MAST 举 ChatDev 例子——生成的国际象棋程序「passes superficial checks (e.g., code compilation) but contains runtime bugs because it fails to validate against actual game rules」；干预实验里加一层 **high-level task objective verification**，ProgramDev 成功率 **+15.6%**。→ 判据：**复盘验证环节要画层级：语法/编译 → 单测 → 业务规则 → 目标达成**，并指出这次卡在哪层；只有低层检查就写"未验证目标层"。**提升层**：工作流（验证分层）。
- **★自动归因只能当线索：agent 级 53.5%、step 级 14.2%**：Who&When 用 127 个 MAS 的失败日志做基准，最佳方法「53.5% accuracy in identifying failure-responsible agents but only 14.2% in pinpointing failure steps」，且「some methods performing below random」，连 o1 / DeepSeek R1 也「fail to achieve practical usability」。→ 判据：**自动归因结论一律标"候选"，必须人工复核到具体步**；报告写"责任 agent / 决定性错误步"时附置信度与复核人，不能把模型判断当事实。**提升层**：工具（归因）/ 工作流（复核门）。
- **★trace 本身难读：最好模型只有 11%，所以原始记录不能只留摘要**：TRAIL 建了 148 条人工标注 trace，覆盖单/多 agent、软件工程与开放检索，结论是最佳 Gemini-2.5-pro 在 trace 调试上「scoring a mere 11%」，并指出难点在于「interplay of external tool outputs and language model reasoning … more challenging than traditional software debugging」。→ 判据：**复盘留证要保留工具输入/输出成对、模型推理原文、时间戳**；只留摘要会让后来者无法定位（与 r944B「调用与结果成对不可劈」同向，此处补"多 agent 交织导致可读性更差"的量化依据）。**提升层**：工具（证据留存）。
- **★复盘有时限、行动项要收敛**：PagerDuty 规定 SEV-1 在 **3 个日历日**内、SEV-2 在 **5 个工作日**内安排复盘会；timeline 是首要内容，每个时间点要挂指标或数据链接；会前约 **24 小时**发review；行动项「Be careful with creating too many tickets. Generally we only want to create things that are P0/P1's」；会议 **15-30 分钟**，只做事实对齐与行动确认。→ 判据：**多 agent 事故复盘同样定时限、定 owner、只开 P0/P1 行动项**；行动项超过一屏就说明没排序。**提升层**：工作流（复盘节奏）。
- **★无指责要落到"blame-aware"的四个偏差对策**：PagerDuty 引 Dekker 的旧/新错误观，并给四组对策——基本归因误差→聚焦情境而非个人特质；确认偏差→指定反方/跨团队提问；后见偏差→**从事件前向后果顺推**，不要从结果倒推；负面偏差→同时记录处理得好的部分。提问用 what/how，避免 why（why 会逼人自证）。→ 判据：**复盘纪要检查四件事：时间线是否顺推、是否有反方、是否只写负面、问题是否全用 why**。**提升层**：工作流（会议语言）。
- **提升层**：工作流（分类/抽样/验证分层/时限/提问）/ 工具（归因复核、trace 留存）。触发词：MAST、FC1/FC2/FC3、14 模式、成功轨迹也有失败、致命与非致命、验证分层、high-level verification、Who&When、53.5%、14.2%、TRAIL、11%、blame-aware、后见偏差、从事件前顺推。

## r891B · 群体思维 groupthink：复盘要问「异议为何没上台面」，不是只问「谁做错了」（RI · 2026-12-04 实拉，≥2 独立域一手，3 独点；全文见 `references/r891B_群体思维.md`）（全文见 references/knowledge-base.md）
## r893B · 海因里希因果连锁（多米诺）：事故是五块骨牌依次倒下，抽掉中间一块即断链（RI · 2026-12-05 实拉，≥2 独立域一手，3 独点）（全文见 references/knowledge-base.md）
## r895B · 24Model 事故致因模型：把「管理缺欠」拆成组织/个人两层四阶段，反向即预防链（RI · 2026-12-05 实拉，≥2 独立域一手，3 独点；全文见 `references/r895B_24Model事故致因模型.md`）（全文见 references/knowledge-base.md）
## 七、复盘准入与行动项存活率（2026-11-08 r706C 实拉）（全文见 references/knowledge-base.md）
## 十、复盘提问的四道语言闸门（r940A · 来源：PagerDuty Postmortem Docs《The Blameless Postmortem》`postmortems.pagerduty.com/culture/blameless/`，2026-11-18 实拉，26,922 B / hash `c0c23ebd1dc8`）（全文见 references/knowledge-base.md）
## r944B · 复盘证据留存五条：事件流不是状态快照 · 压缩损失有配额 · 调用与结果成对不可劈 · "没改"要显式声明 · 截断的输出不算摘要（来源：OpenClaw 官方《Session state on disk》`docs.openclaw.ai/reference/session-management-compaction/store.md` 5,821 B / `cce6e290d088` +《Compaction》`docs.openclaw.ai/concepts/compaction.md` 42,384 B / `260742ba2280`，2026-11-18 实拉）（全文见 references/knowledge-base.md）
## r949B · 复盘证据五条：账本无内容≠可公开 · 采集开关须事发前开 · 执行≠关联 · 四态字段与 unknown≠allowed · 动作发生≠授权成立（来源：OpenClaw 官方《Audit records》`docs.openclaw.ai/cli/audit.md` 21,411 B / `8f7ce1635ae3`，2026-11-18 实拉）（全文见 references/knowledge-base.md）
## r953A · 回滚复盘五条：三处版本一致 · 降级不回退迁移 · 恢复点按"代"成套 · 备份须 WAL-aware · 恢复终点是验证通过（来源：OpenClaw 官方《Rollback and recovery》`docs.openclaw.ai/install/updating/rollback-and-recovery.md` 32,185 B / `245eeffaf725`、《Gateway and service recovery》`docs.openclaw.ai/cli/doctor/recovery.md` 18,523 B / `3a36f238106d`，2026-11-19 实拉）（全文见 references/knowledge-base.md）
