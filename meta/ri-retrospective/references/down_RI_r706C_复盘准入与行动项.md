# 七、复盘准入与行动项存活率（2026-11-08 r706C 实拉）

> 本节为下沉存档，正文见原技能历史轮次；零删除。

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

