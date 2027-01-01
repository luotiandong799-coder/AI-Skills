---
name: wb-outreach
description: 写作一对一对外沟通邮件（非群发）：冷邮件、自荐信、内推引荐、访谈邀约与会面跟进（个性化、低摩擦下一步与地址分层）。适用：给 HR/前辈/招聘方发单人信件。不适用：群发营销投放文案、简历正文改写（转 resume-ai-help）或长报告。
version: 1.4.0
module: KI
modules: KI
agent_created: true
sources:
- GitHub `affaan-m/ECC`·`.agents/skills/investor-outreach/SKILL.md` 2,644B（2026-11-08 r709C 一手 contents API 实拉）
- GitHub `affaan-m/ECC`·`.agents/skills/investor-materials/SKILL.md` 2,724B（同上）
---

# wb-outreach —— 一对一对外沟通写作

写给**一个人**看的信，不是发给一批人的公告。判断标准只有一条：这封换个人名还能发，就等于没写。

## 一、五条核心规则（任一违反就不算完成）

1. **每封都要个性化**：必须能说出"为什么是你"，而不是"贵公司平台很好"。
2. **请求要低摩擦**：一封信只给**一个具体下一步**（15 分钟电话 / 帮我看一眼这份材料 / 转给对的人），不要三门选一。
3. **用证据替代形容词**：不要"学习能力强""对行业充满热情"；给可核对的事实（做过什么、产出在哪、数字多少）。
4. **短**：正文控制在 5–8 句，收信人应在 20 秒内读完并知道要做什么。
5. **不编 CTA**：源材料里没有的钩子、提问、升华，一律不加。

## 二、五段结构（默认骨架）

1. **主题行**：具体、短（≤12 字），写事不写人设。禁"您好""一个请求"这类空标题。
2. **开场第一句 = 为什么是这个人**：引用他的一条公开内容 / 一个项目 / 共同联系人 / 与该岗位或方向的明确匹配点。
3. **自我介绍与证据**：一句说清我是谁 + 一句说清我做过什么（带可核对物：链接、作品、数据）。
4. **请求**：一个动作、一个时间窗、一个可拒绝的礼貌出口（"如果这不合适，指个方向就好"同样是一个明确请求）。
5. **落款**：姓名 + 身份 + 一个可信锚点（学校/前雇主/共同认识的人）。

## 三、个性化素材的四个来源

按可用性排序取一到两个，宁少勿编：

- 对方公开的产出（文章、演讲、项目、帖子、招聘 JD 里的一句具体要求）
- 共同联系人或同一条社群线（"X 建议我联系你"需 X 知情）
- 明确的业务/岗位匹配（JD 里的痛点 ↔ 我做过的事）
- 对方的公开选择（同校、同专业、同城、同一条职业路径）

**素材缺失时**：直接标"这封还没有个性化，需要你补一句为什么是 TA"，不要把草稿伪装成完成品。

## 四、跟进节奏与止损

- **第 0 天**：首次发出。
- **第 4–5 天**：一次短跟进，**必须带一个新信息**（新作品、新进展、补充材料），不要只写"想确认您是否看到"。
- **第 10–12 天**：最后一次，明确收尾（"不再占用您时间；若之后有合适机会我再联系"）。
- **之后不再追**，除非收信人明确表示可以继续。追到第三封之后，边际收益为负。

## 五、引荐请求（warm intro）

替中间人把活干完：

- 说清为什么合适（一句，可被直接复制）
- 附一段**可原文转发**的介绍（**≤100 词**，含"我是谁/我做什么/我想要什么"）
- 明确"如果方便的话"与"不方便也完全没问题"

## 六、会面后的跟进

四件套：① 上次具体聊了什么（一句，证明你听了）② 承诺过要补的东西（现在补上）③ 一个新证据（可选）④ 下一步与时间。

## 七、硬禁（出现即删重写）

- "我想认识一下您" / "希望能得到您的指点"（空请求）
- "久仰大名""贵司平台很好"（无 tie-in 的空赞美）
- "excited to share" / "期待与您交流" 类模板句
- 自贬式乞求（"打扰您了""知道您很忙"开头即示弱）
- 用形容词堆能力，却没有任何可核对物
- 同一封改个名字发给十个人

## 八、质量门（交付前逐条过）

- 这封换个人名还能发吗？能 → 重写开场。
- 收信人 20 秒内能读出"要我做什么"吗？
- 请求是一个动作还是三个？
- 有没有一处可核对的证据？
- 有没有一句是从源材料里没有的、我硬加的 CTA？

## 九、与相邻技能的分工

- `resume-ai-help`：简历正文本身（本技能只管"发给谁、说什么"）。
- `wb-doc-writing`：长文档、报告、方案的写作与评审。
- `humanizer-zh`：成稿去 AI 味；本技能在**起草阶段**就避免模板句。
- `doubao-multiplatform-rewrite` 等平台技能：一对多分发与平台改写；本技能是**一对一**。
- `meta/shendeng-psychology`：收信人「心」的洞察上游（E 系列公式：对方怕什么/要什么）；本技能管信件骨架与请求结构，心理洞察归它，互补不重叠。

## 十、先找对人：只读对方自己的公开页面，按角色取，最多两人（r1206C-1）

来源：GitHub `ethanplusai/sellbird`·`README.md`（SHA `f6ee95b542ee7879f339a68b88ddb9430bad7256`，2026-12-10 r1206C 实拉）；逐串命中 `Finds the owner or manager named on the company's own pages, two people per company at most` / `Learn why they'd buy` / `Reads each company's own website for the buying signals you confirmed`

- **来源只认对方自己的公开页**：公司 about/team/careers/新闻页、公开的招聘 JD、公开演讲或文章；不从第三方数据库买人、不猜私人邮箱、不爬需要登录的页面。
- **按角色取，不按“人多”取**：优先 owner / manager / 该岗位的直属负责人；一家最多两人，避免同一公司多头打扰。
- **先确认“为什么是他们”再写**：用页面上的具体信号（在招这个岗、刚做这个项目、公开说过这个痛点）做 tie-in；找不到信号就标“缺个性化素材”，不硬写。
- → 判据：**收信人必须是“公开页上能被点名的人”**；只能给出公司名、给不出具体人，就还没到写邮件这一步。
- **提升层**：工作流（公开页→角色→最多两人）/ 工具（站点读取与角色识别）/ 可复用 Skill（收信人发现单）。

## 十一、地址先分级再发：verified / risky / guess / invalid，只对可投递的发（r1206C-2）

来源：同上；逐串命中 `Every address is marked verified, risky, guess or invalid, and only deliverable ones are ever sent to` / `Without one, found addresses are guesses and are never sent`

- **四档不是布尔**：`verified`（可投递）、`risky`（有风险，需人工确认）、`guess`（按公司域名规则猜的）、`invalid`（无效）。只有 `verified` 进发送队列；`risky` 先人工复核，`guess/invalid` 一律不发。
- **没有校验器就不发**：找得到的地址默认是 guess；没有邮箱验证工具时，guess 永远停在草稿区，不靠“看起来像”发出去。
- **失败可回退，但不降级**：校验服务不可用时，状态标“未校验”，不偷偷按 verified 处理；宁可少发一封，不制造退信和垃圾投诉。
- → 判据：**发送前每个地址都有明确档位与校验时间**；只有“真能到”的地址才配个性化正文。
- **提升层**：工具（邮箱验证器与档位字段）/ 工作流（校验后再写/发）/ 可复用 Skill（发送前地址核对单）。

## 十二、回复要分流：自动回复不算兴趣、退订立即执行、拿不准的交给人（r1206C-3）

来源：同上；逐串命中 `Reads every reply, drafts an answer, sets auto-replies aside, honours opt-outs at once, and hands you anything it shouldn't answer alone`

- **自动回复先放一边**：OOO、收件确认、自动客服回复不等于“有意向”；不追、不计入回复率，等真人信号。
- **退订即止损**：明确说“不要再联系/请移除”的，立刻加入抑制名单，不再发任何跟进；不解释、不劝说、不换号再试。
- **拿不准就交人**：涉及价格、合同、隐私、投诉、情绪冲突，或需要承诺具体时间/资源的，AI 只起草不发送，标“需本人确认”。
- **真人意向才进下一步**：有兴趣/要材料/提了具体问题 → 按 §四 的节奏回；纯异议 → 先回应问题，不重复 pitch。
- → 判据：**自动回复、退订、真人意向是三种状态，不是“都回了”**；分错类会让跟进打到不该打的人。
- **提升层**：工作流（回复四分类与抑制名单）/ 工具（自动回复识别与退订标记）/ 可复用 Skill（收件箱分流单）。

## 十三、发送前硬闸不调模型：五项静态拒绝 + autopilot 双扣 + 受限 agent key（r1213A-3）

来源：GitHub `ethanplusai/sellbird`·`README.md`（SHA `f6ee95b542ee7879f339a68b88ddb9430bad7256`），2026-12-10 r1213A 实拉；逐串命中 `a pre-send check with no model involved rejects unfilled merge tags, banned phrases, overlong emails, extra links and undeliverable addresses` / `Autopilot still holds back any email that links to a domain that isn't yours or quotes Sellbird's own instructions` / `Every outgoing email waits in the Outbox for your approval until you turn on autopilot yourself` / `Your agent gets its own key with limited reach, never your dashboard token` / `logs every call it makes and has a switch that cuts it off` / `sellbird sending pause` stops everything at once

- **★发送前校验不能交给模型**：pre-send check 不调用模型，直接静态拒绝五类：未填 merge tag、禁用短语、邮件过长、额外链接、不可投递地址。→ 判据：**能用规则判的，绝不消耗一次生成**；模型审自己的稿会放过“看起来合理”的错误。
- **★autopilot 也有两条硬扣**：即使开了自动发送，链接到非自己域名、或引用 Sellbird 自身指令文本的邮件仍被扣下。→ 判据：**自动化的例外清单要写死**；否则提示注入或模板串台会把外发变成开放通道。
- **★默认全部进 Outbox，人工点 Approve 才发**：autopilot 必须用户本人显式开启；`sellbird sending pause` 一键全停。→ 判据：**默认拒绝、显式放行**；批量外发的默认状态不是“发”，是“等”。
- **★Agent 只拿受限 key，不拿 dashboard token**：每次调用留日志、有 kill switch；审批/发送/购买/恢复只能人点。→ 判据：**权限按动作分面**——能读能起草，不等于能批准能花钱。
- **与十/十一/十二节分工**：那三节管找谁、地址分级、回复分流；本条管**发送动作本身的三道锁（静态预检、autopilot 例外、人工 Outbox）与凭据面**。→ **提升层**：工作流（预检→审批→发送）/ 工具（Outbox、暂停、受限 key）/ 可复用 Skill（外发前硬校验单）。触发词：pre-send check、no model involved、merge tag、banned phrases、Outbox、Approve、autopilot 双扣、受限 agent key、kill switch、sending pause。

## 邮件 CLI 发送护栏与抗模糊检索（合并自 gmail 插件可复用方法）

- **无人值守硬禁外发（`AGY_UNATTENDED` 契约）**：后台/定时/无人值守模式下严禁直接调 `send`/`reply`/`forward`，一律降级为**创建草稿（`create-draft`）**交人工审阅发送；删除已交用户的草稿前必须先查已发送邮件（防处于 Undo Send 窗口误删真邮件），优先更新原草稿而非删旧建新。
- **格式显式匹配**：正文含标题/列表/链接必须传 Markdown 渲染参数（如 `--md`）；含**表格**必须改用带内联 CSS 样式的 HTML（裸 Markdown 管道表在邮件客户端渲染无边框无内距）。
- **记忆模糊时的锚定检索法**：用户提供「实体/地点 + 不确定的记忆日期/时间」查历史邮件时，主查询串**只锚定高确定性不变量实体词**（不把可能记错的日期塞进主 query 防 0 命中），批量拉前 5 条纯文本正文核对，不调 `--json` 倾倒原始 Base64 载荷。
