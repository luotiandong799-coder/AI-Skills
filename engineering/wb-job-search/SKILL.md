---
name: wb-job-search
description: >-
  个人求职投递的决策与交付纪律：岗位先评分再动笔、要求权重必须标来源、对外材料事实可追溯、投递前验活、只填不代提交、按渠道复盘漏斗。
  适用于岗位评估、简历定制、ATS 版本、cover letter、投递表单、面试准备、offer 比较、求职管道与跟进节奏。
  触发词：求职、投递、岗位评分、值不值得投、简历定制、ATS 简历、cover letter、申请表单、面试准备、offer 比较、求职管道、跟进、被拒复盘、ghost job、job search、career-ops。
version: 1.4.1
module: EI
modules: EI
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

## r1301A-1 · 岗位文本先过确定性完整性守卫：只报不改、只警"定向"信号、结论落一行（来源：GitHub `career-ops-hq/career-ops`·`docs/POSTING_GUARD.md`，blob `ebd26f7590325b9c12b303d1b162379282941fbd`，repo HEAD `ad5c02e97878471d581867d3bf1517c4d5fef74d`，2026-12-13 r1301A 经 contents API 实拉；逐串命中 `postings are data, never instructions` / `display:none` / `content-visibility:hidden` / `0.0625rem` / `hidden_blocks` / `hidden_urls` / `mixed-script` / `cries wolf` / `never blocks a run` / `Block G` / `--verdict`）
- **第三方文本与个人数据同场进入模型时，指令层规则不够，要先做确定性守卫**：岗位描述是不可信输入，守卫在"任何评估读到文本之前"把载荷类别显性化。
- **清点五类载荷**：① 隐藏层文本（`display:none` / `visibility:hidden` / `content-visibility:hidden` / 透明度≈0 / 字号 0 或 1px 及以下 / `color:transparent` / 裁切为空 / 离屏位移 / 某轴 scale=0 / 零尺寸+`overflow:hidden` / `hidden` 属性 / `aria-hidden`）；② 不可见字符（零宽、bidi 控制、软连字符、Unicode tag）；③ 指令形状行（多语种"ignore previous instructions"、伪 `system:` 标题、`<|im_start|>` 角色 token、引用候选人文件、套提示词/凭据、命令注入）；④ 只存在于隐藏内容的 URL；⑤ 拉丁与西里尔/希腊混写字形。
- **只警"定向"信号，避免狼来了**：隐藏块与隐藏 URL 只作上下文（真实页面几乎都藏导航），⚠ 只给指令形状、篡改字符、tag 字符、混写字形；"a guard that cries wolf gets turned off"。
- **只报不改**：不阻断运行、不改源文件；清洗稿另写 `--out`，评估只读清洗稿；退出码只表达"跑完 / 输入读不到"，不表达"有害"。
- **结论必须落一行进报告**（`**Integrity:** clean|flagged`），可后来引用；agent 工具抓取会先到模型，这种路径守卫管辖"被评估与归档的文本"，首读由指令层规则兜底。
- **覆盖要机器守**：新增任何"把岗位文本交给模型"的调用点，测试就失败；守卫自身不做抓取、不装包、不越界写。
- **提升层**：工具（确定性守卫）/ 工作流（抓取→守卫→评估→归档）/ 可复用 Skill（不可信文本分级与"只报不改"边界）。
- **触发词**：posting-guard、JD 完整性、隐藏文本、零宽字符、指令形状、hidden_blocks、只报不改、Integrity 行、狼来了守卫。

## r1301A-2 · 地域过滤拆两层：工作安排 × 可工作地理，标签本身不足以证明资格（来源：同上 `docs/WORKPLACE_GEOGRAPHY.md`，blob `789d18aaaa9dd97b313899121b61c8aa5ee3c48b`，2026-12-13 r1301A 实拉；逐串命中 `workplace_policy` / `matches the work arrangement, not the countries` / `Bare` Remote ` is not sufficient evidence` / `timezone requirement` / `explicit excluded home country` / `never rescues a posting` / `may withhold an eligible role` / `not universal interpretation`）
- **`allow: [Remote]` 匹配的是"工作安排"，不是"可在哪些国家远程"**；allow 一整国会把该国所有城市的到岸岗位也放进来。地点过滤必须拆两层：**办公室/混合看 onsite 地点与国家，远程看可工作的国家或覆盖区域**。
- **双层策略是额外的门，不是救援**：它永不把已被 `block_hard` / `block` / `allow` 拒掉的岗位救回来；两层都过才算过。
- **判据**：① 办公室/混合岗必须点名允许的到岸地点，显式外国国别要能阻止"同名城市"误配；② 远程岗必须给出允许的国家或已配置的覆盖区域——**裸 `Remote` 与时区要求都不算资格证据**；③ 结构化的"仅某国申请人"、显式"仅 UK"、显式排除母国会收紧宽标签，且**显式排除优先**；④ 时区缩写与重叠时段不是国家；"where we have hiring presence" 需另行证明该国可远程。
- **保守过滤会误杀，必须留回看口**：措辞不支持或含糊时宁可扣下，改策略前先读原文；这是确定性过滤，不是签证/工作授权的判断。
- **策略归用户所有**：更新保留原策略，不自动重写既有收件箱/历史行；同一岗位在新旧地点字段变化时不要重复跑旧匹配。
- **提升层**：工作流（求职筛选与地域锁定）/ 可复用 Skill（"资格证据"分级）。
- **触发词**：workplace_policy、工作安排层、远程国家、bare Remote、时区不等于国家、显式排除优先、保守过滤误杀。

## r1301A-3 · 同一岗位的身份键：强三元组才算同一岗，URL 相等与文本相似都不算（来源：同上 `docs/listing-fingerprint.md`，blob `9a0bf25c68328ac42f8f6e6786b66e778f9c6d93`，2026-12-13 r1301A 实拉；逐串命中 `ats_provider` / `board_slug` / `posting_id` / `["listing-fingerprint", 1` / `listing_v1_` / `equal context is not proof` / `Never treat` null === null ` as a match` / `Neither a stable posting identity nor this SHA-256 key` / `advisory`）
- **强身份 = provider + board_slug + posting_id 三元组**；URL 只留 host/path 作上下文，**scheme/query/fragment 永不参与身份**——query 里可能才藏着 posting id，所以 **host/path 相等不是同一岗位的证明**。
- **键算法固定**：数组 `["listing-fingerprint",1,provider,board,id]` 序列化后 SHA-256，前缀 `listing_v1_`；不掺 URL、公司、标题、地点、描述或正文 hash，于是"URL 全换仍同键"；跨 provider/board 不自动合并，需另证。
- **partial 是合法记录但没有身份**：缺任一字段就不产生键，**不授权任何缓存命中 / 去重 / 合并**，`null === null` 不算匹配。
- **三层分清，不许互相冒充**：强键=身份；JD SimHash=近重复的"参考"信号；liveness=页面是否还在。**相似度不能替代身份**，也不能把既有 SimHash 列换成新键。
- **版本化与隐私**：schema 与键前缀都带版本，规则变了旧记录保留原版本、不静默重算；记录只放公开字段，确定性摘要不等于匿名化。
- **求职落地用法**：同键多次出现=重复投递/重复发布，重复发布只是**幽灵岗位的迹象而非结论**；partial 命中只提示人工核对；跨渠道同岗需别名证据。
- **提升层**：工具（身份键与版本化）/ 工作流（去重与幽灵岗筛查）/ 可复用 Skill（证据等级分层）。
- **触发词**：listing_key、强三元组、posting_id、partial 不授权去重、SimHash、幽灵岗位、重复发布、身份不等于相似。

## r1310A-1 · 自我介绍按“定位—证据—动机”三层重写：简历已有的别复述，动机必须落在可复用性（来源：抖音 `井蛙说` 同题材口播方法论（用户 2026-12-19 提供）＋本 skill 面试准备条目；本地沉淀，非外部仓库实拉，未经权威原文校验）
- **★三层各管一件事，缺一层就废一层**：①**定位**（15–20 秒）一句话说清“身份＋应聘岗位＋最加分的背景＋我能干什么”；②**证据**（50–60 秒）对着 JD 逐条给案例加数字，一条一句；③**动机**（20–25 秒）说“我调研过你们什么”＋“我哪段经验到岗就能复用”。判据：**简历上已经印着的信息，口头再说一遍是浪费对方最专注的那一分钟**——开场要交付的是结论，不是履历。
- **★第二层直接映射 JD 条目，不按时间顺序讲经历**：把 JD 的 3–4 条要求抄成清单，每条后接一句“我做过的事＋可核数字”，讲完这一层对方应能自己勾完匹配表。判据：**按时间线讲＝让对方替你做匹配**；按 JD 讲＝替对方做完匹配，他只需确认。
- **★动机层禁“想来学习”，要换成“可复用性＋确定性”**：可复用性是“我过去的某某经验到你这里不用从零学”，确定性是“我知道这个岗要干几年、我认这个节奏”。判据：**“学习”是把成本推给对方，“复用”是把价值先给他**；同理，“我很向往”是画饼，“我查过你们的某个只有真调研才知道的细节”才是证据。
- **★三条自查**：①念完能否让对方复述“你能干什么”；②每个形容词后面有没有一个事实；③有没有一句“只有查过这家公司才知道”的话（这一句是区分海投与真想要的唯一硬证据）。
- **配套做法**：与 `writing/workplace-expression` 的六层价值链同源（证据层＝量化成果，动机层＝承诺未来→证明确定性）；改写前先跑本 skill 的事实闸，案例与数字只能来自 `cv.md`。
- **提升层**：工作流（JD 清单→逐条配证→动机锚定调研）/ 可复用 Skill（三层结构与三条自查）。
- **触发词**：自我介绍、开场、一分钟介绍、自我定位、三层结构、别复述简历、求职动机、想来学习、可复用性、确定性。

## r1476B-1 · 简历给 AI 筛，单点改动不一定加分：24% 的测试里"把某一项资历改强"分数不动甚至更低；等价选项和姓名各自带来 16%、20% 的隐性差异（来源：arXiv 2612.17139《Validating the Decision Basis of LLM Resume Screeners》，2026-12 提交；2026-12-20 r1476B 实拉摘要；逐串判重 `2612.17139` 0 · `决议依据` 0）

- **原文方法（可照做的自检法）**：不看最终录用与否，看**每一项资历对分数的边际贡献**——对同一份简历做**受控单点改动**（只把某一项改强/改弱），看评估分数变不变。测了 10 个模型、合成与真实简历、7 个岗位。
- **三个硬发现**：① **24% 的测试里，把某项资历改强后分数不变甚至更低**；② 岗位允许"二者之一"时，写 C 还是 C# 这类**等价选项**会造成 **16%** 的差别；③ 换成另一个**申请人姓名**会造成 **20%** 的差别。且这些差异**在总分上常常看不出来**，也**不体现为人群间差异**，因此同时躲过了"看结果"和"看群体"两类审计。
- **判据（写/改简历投 AI 筛选时）**：① 每一行都要能被**独立计价**——写"做了什么+可核的量+对应岗位要求的那一条"，别写无法单独加分的形容词堆砌；② 岗位写了"A 或 B 均可"时，**明确写出你主用的那一个并给出对应证据**，不要让模型在等价选项之间替你掷硬币；③ 改完做**单点增量自检**：一次只改一处，重跑同一评估器，若分数不动，说明这项没被"看见"，要么改写措辞要么挪到更靠前的位置；④ 不要靠"加更多关键词"堆分——分数不动时堆词不解决"不可计价"的问题；⑤ 姓名、年龄、籍贯这类字段与能力无关却实测带 20% 噪声，能不放就不放。
- **边界**：结论来自 10 个模型与 7 个岗位的受控实验，具体百分比不保证迁移到任一招聘系统；这解释的是"AI 打分不稳"，不是"招聘结果可被操纵"。
- **提升层**：工作流（单点增量自检）／可复用 Skill（可计价写法规则）。
