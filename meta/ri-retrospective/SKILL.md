---
name: ri-retrospective
description: 经验复盘与持续改进（Reflection Intelligence）。当任务完成或失败后需要沉淀经验、比较预期与实际、做根因分析、总结可复用规则时调用。提供 verification-discipline / handoff-protocol / engineering-economy 等方法论、无责复盘仪式、复盘准入触发器、行动项可验收动词门与三类关闭态，产出复盘报告。RI 可提议修改 Skills/提示词/规则/工作流，但未经授权不得直接改系统核心配置。
module: RI
modules: RI,EI
version: "1.6.0"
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

## 十、复盘提问的四道语言闸门（r940A · 来源：PagerDuty Postmortem Docs《The Blameless Postmortem》`postmortems.pagerduty.com/culture/blameless/`，2026-11-18 实拉，26,922 B / hash `c0c23ebd1dc8`）

- **（r940A-1）疑问词门：问 what / how，不问 who / why**：原文给的原话级建议是"Ask 'what' questions（你当时以为在发生什么？你下一步做了什么？）"、"用 how 问题让人描述**允许事件发生的条件**"，并明确"**避免 why**，因为它迫使人为自己的行为辩护，从而把归因推回个人"。→ 修正本技能 §5.3 的问法：**"为什么没能更早发现"是典型的 why 问句**，会把责任压回当事人；改写成 **"当时有哪些信号已经存在？哪些信号本可以更早亮？"**。判据：**换一个疑问词，就换了归因方向**——这是零成本、可机检的语言级干预。**提升层**：模型（提问设计）。
- **（r940A-2）确认偏差要配"结构性反方"，且反方不能由队内一人扮演**：原文的反制是 appoint someone to play devil's advocate **或邀请外团队来提任何问题**，理由是**队内已经"习以为常"的假设只有外人问得出**；同时原文提醒 devils advocate 容易引入对抗情绪。→ 判据：**"我们都同意"不是证据，是共同盲区**；复盘要么请一个无利害关系的外部提问者，要么把"反方"角色显式轮换并规定只提问题不下结论。**提升层**：工作流（复盘流程）。
- **（r940A-3）把主语从"你"抽象成"一个响应者"（inspecific responder）**：原文的落地句式是"**Anyone could have made the same mistake**"——问"一个响应者在那个界面、那条告警、那个时间压力下会怎么做"，而不是"你为什么这么做"。→ 与 §8.3 替换测试的分工：**替换测试是判定"该不该问责"的分析工具，本条是访谈时的措辞装置**——同一事实，换成不特指的主语后，其他人也敢补充"我当时也看到过同样信号"。判据：**具体到人只会得到辩解，抽象到角色才能得到系统因素**。**提升层**：模型（措辞装置）。
- **（r940A-4）出现防御时用 contrasting 先修关系再继续**：原文给的两段式是——先说什么**无意**（"我无意暗示你能力不行"），再说什么**有意**（"我想问的是哪些情境因素会让任何响应者这样做"），并重申复盘的共同目的（理解系统因素、协作找动作）。→ 判据：**防御不是态度问题，是安全感被威胁**；此时继续追问事实只会加固防御，必须先恢复 mutual purpose / mutual respect 再回到分析。**提升层**：工作流（会议主持）。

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
