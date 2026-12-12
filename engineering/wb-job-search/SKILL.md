---
name: wb-job-search
description: >-
  个人求职投递的决策与交付纪律：岗位先评分再动笔、要求权重必须标来源、对外材料事实可追溯、投递前验活、只填不代提交、按渠道复盘漏斗。
  适用于岗位评估、简历定制、ATS 版本、cover letter、投递表单、面试准备、offer 比较、求职管道与跟进节奏。
  触发词：求职、投递、岗位评分、值不值得投、简历定制、ATS 简历、cover letter、申请表单、面试准备、offer 比较、求职管道、跟进、被拒复盘、ghost job、job search、career-ops。
version: 1.2.0
module: EI
---

# wb-job-search（求职投递：先筛后写，证据先行，人来提交）

默认用于个人求职，不用于企业招聘系统建设。核心是**少投但投准**：先把不适合的岗位挡掉，再为剩下的岗位做可核对的材料。

## 一、先评分再动笔

- **1–5 分对 CV 做匹配评分，低于 4.0 默认不投**：分数先于任何定制动作；低于阈值时明确说“不建议投”，用户可以覆盖，但覆盖要记录理由，不能静默照做。判据：**先写简历再找理由 = 顺序反了**——先评分，再决定是否投入定制成本。
- **每条要求的重要性都要标来源**：权重来自 JD 原话（`jd_wording`）、JD 结构/排序（`jd_structure`），还是你的估计（`estimate`），逐条标注；**`estimate` 永远不能进最高档**。判据：**“所有要求都一样重要”是没做权重**——把估计当硬要求，会把弱匹配岗位误判成强匹配。
- **评分要可解释**：给出匹配项、缺口、级别策略、薪酬参考、个性化点与面试准备，不只给一个总分。判据：**总分不能替代理由**——说不出“为什么是 4 分”的评分不可复用。

## 二、对外材料先过证据闸

- **只改写，不编造**：定制简历里的数字与事实必须能在 `cv.md` 或文章/项目摘要中找到出处；代码检查发现“两边都没有的数字/事实”时应**阻止生成 PDF**，只有显式跳过校验才放行。判据：**“读起来更漂亮”不能成为新增事实的理由**——改写措辞可以，新增经历/数字不可以。
- **职位名称要能回退**：生成简历里的每个职位名，按公司与任职日期对回 `cv.md` 中的原名；不一致时提示“保留或回退”，默认不静默改头衔。判据：**头衔是最容易被美化、也最容易被背调打穿的一行**——改写可以，但必须让人看见差异。
- **发出前人来读**：所有自动生成的简历、cover letter、申请邮件都只是草稿；系统不代按 Submit、不代发邮件。判据：**草稿的完成度不等于投递的完成度**——提交动作必须由人完成。

## 三、投递前验活与管道复盘

- **有链接的岗位先验活再写材料**：检查 posting 是否仍在招；只有粘贴文本、没有链接时无法验活，要明确说明这一限制。批量扫描时可在 API 结果去重后，只对**新岗位**做一次顺序验活，控制成本。判据：**对着已关闭岗位定制简历 = 纯浪费**——先验活，再动笔。
- **按渠道看推进率，不只看总数**：记录每个 ATS/渠道的投递→面试推进率、拒信模式、重复发布/疑似 ghost job 信号；用真实结果校准下一轮评分，但**不自动改评分**。判据：**“投了很多没回音”要拆成渠道与岗位类型**——没有分渠道数据，就不知道是简历问题还是渠道问题。

## 四、边界

- 不自动提交、不自动发邮件、不绕过招聘平台 ToS；批量投递只用于筛选与草稿，不用于 spam。
- 不把企业招聘系统、面试官评分系统、HR 自动化纳入本技能。
- 评分与建议是决策辅助，不是录用预测；所有对外材料以人核对后的版本为准。

## r1180C-1 · 求职快筛（triage）：只读一页简报、五维加权、薪酬未知就剔除重标，绝不写文件（来源：GitHub `career-ops-hq/career-ops` `modes/triage.md`，SHA `fc86a0eca9170864be06dc74bd5348bafc044ec4`，2026-12-08 r1180C 经 GitHub 连接器实拉；逐串命中 `Writes NO files` / `Read ONLY modes/_brief.md` / `Archetype fit (weight 35%)` / `Comp (weight 25%)` / `Location (weight 25%)` / `CV match estimate (weight 15%)` / `Leave that term out of the sum and rescale the other weights` / `Hard DQs override to ≤2.5` / `TRIAGE_PASS_MIN (3.5)` / `Priority Override List`）

- **★快筛只读一页"简报"，不读全量 CV/画像**：全量评估要读 `cv.md` + 共享上下文 + 画像 + 评估模板，成本数万 token；快筛只读 `_brief.md`（目标岗位原型、薪酬底线、地点规则、硬性 disqualifier、软红旗、优先公司名单），读一次后逐岗打分。判据：**"先筛一遍"不该先把全部上下文装进来**——快筛的输入就该是一页可复用的筛选规则。
- **★五维加权 + 两个"不做估计"的硬规则**：默认权重 `archetype 35% / comp 25% / location 25% / CV match 15%`，软红旗每项 −0.5，硬性 DQ 直接压到 ≤2.5。**薪酬没写 = 未知，不是 3 分**：把 comp 这一项从加权和里剔除，其余权重按比例重标到总和 1，不从 title/公司/地点猜薪酬。判据：**"未知"不能用一个中间值冒充**——用 3 分填未知会把"没信息"洗成"中等匹配"。
- **★三档半 + 优先名单覆盖分数**：`≥3.5` PASS 进入全量评估；`3.0–3.5` MARGINAL 只给一行结论，用户覆盖才做全量；`<3.0` FAIL 直接拒；岗位打不开 `SKIP 0/5`。公司在优先名单时**无视分数直接 PASS**，但只作为明确覆盖，不假装是评分结果。输出是一行机器可解析的 `TRIAGE: 状态 | 公司 | 岗位 | X.X/5 | 理由 ≤25 词`，**不写报告、不写追踪表、不生成 cover letter/STAR**。判据：**快筛的产物是"决定要不要花全量成本"，不是半成品材料**。
- **与 B 轮条目的边界**：B-1 已写"先评分再动笔、权重标来源、低于 4.0 不投"；本条新增的是**快筛只读一页简报、五维具体权重、薪酬未知剔除重标、3.5/3.0 双阈值、优先名单覆盖**，重叠约 35%，独有增量 >65%。
- **提升层**：工作流（先快筛后全量）/ 工具（机器可解析的一行输出）/ 可复用 Skill（"未知不填中间值"的加权规则）。触发词：triage、快筛、_brief、archetype fit 35%、comp 25%、location 25%、rescale、Hard DQ ≤2.5、TRIAGE_PASS_MIN 3.5、MARGINAL、Priority Override。

## r1180C-2 · 跟进节奏按状态分档：7/3/1 天、cold 封顶 2 次、只记录"已发"不记录草稿（来源：同上 `modes/followup.md`，SHA `a531ffab7c16fe1f574adf55a086b848bc453256`，2026-12-08 r1180C 实拉；逐串命中 `Applied | 7 days after application` / `Responded | 1 day` / `Assessment | 1 day` / `Interview | 1 day after (thank-you)` / `2 (then mark cold)` / `NEVER use "just checking in"` / `Only record follow-ups the user confirms they actually sent` / `Pins take precedence over the computed schedule` / `the chase target is the agency contact`）

- **★跟进间隔随状态变，不按"统一第 7 天"**：`Applied` 首次 7 天、之后每 7 天、最多 2 次后转 cold；`Responded` 首次 1 天、之后每 3 天；`Assessment` 首次 1 天、之后每 3 天；`Interview` 面试后 1 天发感谢信、之后每 3 天；`Responded/Assessment/Interview` 不设上限。判据：**"对方已回复"和"还没回复"是两种节奏**——对已回复的公司用 7 天档，会把热线索拖冷。
- **★四档紧急度 + cold 不是"再发一封"**：`URGENT` 24 小时内回（公司已回复，或对方回复过的线程里有人可写）；`OVERDUE` 已过跟进日；`waiting` 在轨；`COLD` 已发 2 次无回音，建议关单/换联系人/降优先级，**不再自动生成第三封**。判据：**跟进要有"停止规则"**——没有上限的跟进是把求职做成骚扰。
- **★草稿与事实分开：只记录用户确认已发的，pins 覆盖计算日期，默认找代理联系人**：跟进记录只在用户说"已发"后追加；草稿不算已发。`pins`（`- next #42 2026-07-10 (set ...)`）对该申请覆盖自动计算的下次日期，直到在该日或之后记录一次跟进；同一申请最新 pin 生效。通过猎头/中介投递时，追的是**代理 recruiter**，不是端雇主；端雇主未知时，开场用代理的岗位标题与 recruiter 名字，并自然询问端雇主名称。判据：**"系统算出的下次日期"不是事实，"用户确认已发"才是**；**追错对象比不追更糟**。
- **与 B 轮条目的边界**：B-2 已写"只填不提交、草稿不等于投递"；本条新增的是**按状态分档的 7/3/1 节奏、cold 封顶、四档紧急度、pins 覆盖、代理联系人优先**，重叠约 25%，独有增量 >75%。
- **提升层**：工作流（状态驱动的跟进节奏）/ 工具（pins 与已发记录）/ 可复用 Skill（"草稿≠已发""跟进要有停止规则"）。触发词：followup、跟进节奏、7/3/1、cold、just checking in、touching base、pins、next #42、agency contact、thank-you。

## r1180C-3 · ATS 可解析性是"两段检查"：payload 先折叠、HTML 再打分；97/A 也可能藏着 payload 缺陷（来源：同上 `modes/ats.md`，SHA `68b8936f55c2ecbdf13d91f273451d4ae507551c`，2026-12-08 r1180C 实拉；逐串命中 `two stages` / `ats-payload.mjs` / `verify-ats.mjs` / `competencies[] is folded into skills[]` / `97/A with zero issues` / `The score cannot tell you whether the payload stage was needed` / `advisory` / `Never apply a lint finding yourself` / `15 | Real, selectable text` / `20 | Standard section headings` / `20 | Single-column`）

- **★ATS 检查分两段，因为解析错误发生在两个地方**：`payload` 阶段在 HTML 生成前跑 `ats-payload.mjs`——把 `competencies[]` 折进 `skills[]` 的一个逗号分隔类别；`HTML` 阶段在生成后跑 `verify-ats.mjs`——给 0–100 分与 A–F 等级。判据：**模板管 DOM，不管 payload**——等模板看到 `competencies` 时，破坏解析的决定已经做完了，换模板救不回来。
- **★分数看不见 payload 缺陷：97/A 不等于"不用做 payload 阶段"**：`competencies` 以纯视觉间距的 tag spans 渲染，文本层没有分隔字符，解析时相邻项会粘成一个 token；且它挂在 `Core Competencies` 这个解析器不认的标题下，可能整块被丢。**同一份 CV 折叠前后都可能拿 97/A 零问题**，因为两段看的东西不同。判据：**"结构分高"只证明 HTML 结构好，不证明内容在 payload 里放对了位置**。
- **★八项结构分是确定的，关键词覆盖只做参考**：总分 100 = 可选文本 ≥300 字（15）+ 标准章节标题（20）+ 邮箱在正文（15）+ 单列无布局表/多列（20）+ 无图片内文字（10）+ 标准可嵌入字体（10）+ 声明 UTF-8（5）+ 无隐藏文字/堆词（5）；A≥90/B≥80/C≥70/D≥60，否则 F。`--keywords/--role` 只报覆盖，不改结构分，避免"没给岗位就误判失败"。判据：**结构分与关键词覆盖要分开报**——把覆盖混进总分，会让"岗位没写清"变成"简历不合格"。
- **★三个 lint 只报告、绝不自动改**：`employer-in-role`（雇主名混进职位名，咨询/代理场景常见）、`parenthetical-in-company`（公司名带括号部门，匹配不到雇主）、`multiple-date-ranges`（同一雇主两段任职被解析成一段）。每个都需要人决定"这段归哪段经历/这个细节放哪"，脚本或 agent 静默改写就是编造。检查器是**只读、确定、advisory**，不阻断生成；发现要作为"问题"转给人。判据：**"能看出错"不等于"有权改"**——结构修复可以自动，语义归属必须人定。
- **与 B 轮条目的边界**：B-2 已写"事实可追溯、标题可回退、不代提交"；本条新增的是**payload/HTML 两段、competencies 折叠、97/A 分数盲区、八项权重、关键词覆盖分离、三 lint 不自动改**，重叠约 20%，独有增量 >80%。
- **提升层**：工具（确定性 ATS 检查器与两段流水）/ 工作流（先 payload 后 HTML 再打分）/ 可复用 Skill（"高分不等于对""能看见不等于有权改"）。触发词：ATS、verify-ats、ats-payload、Core Competencies、competencies、97/A、structural score、keyword coverage、employer-in-role、parenthetical-in-company、multiple-date-ranges。



## r1278B-3 · 评分体系要能被真实结果校准，但校准只出建议、永不改分（来源：GitHub `career-ops-hq/career-ops`·`README.md`，SHA `b33d54125b761d65898414d56982683a6c1c983d`，2026-12-12 r1278B 经 GitHub contents API 实拉；逐串命中 `Check whether your evaluation scores predict your real outcomes. Advisory: never changes scoring`（`calibrate`）/ `Review this session and keep what you taught it as rules (writes only the ones you accept)`（`retro`））
- **先问分数是否预测结果，再谈调分**：把历史评估分与实际结果（进面 / 被拒 / 无回应）摆在一起看相关性，只回答「这套评分准不准」，不改任何一条权重。
- **校准与调参必须分离**：同一份系统里既算分又改分，等于自己给自己判卷；改权重必须是另一次显式动作，且要留下「因为哪批结果改的」的记录。
- **规则只写用户接受的那几条**：复盘产出的规则默认只进草稿，只有人明确接受才落盘；否则一次情绪化的复盘会永久污染后续所有评分。
- **给投递决策的含义**：分数低但结果好 → 说明漏看了某项优势，记成待补维度；分数高却连拒 → 说明权重或门槛偏乐观，先降信心再考虑改权重。判据：**没有结果样本时，校准只能报「样本不足」，不许给调参建议**。
- **提升层**：工作流（评分自校准与人审边界）/ 可复用 Skill（分数-结果对照表）。
- **触发词**：calibrate、评分校准、分数预测结果、never changes scoring、只写接受的规则、retro。
