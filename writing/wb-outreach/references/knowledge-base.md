# Knowledge Base · 学习轮下沉区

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

来源：GitHub `ethanplusai/sellbird`·`README.md`（SHA `f6ee95b542ee7879f339a68b88ddb9430bad7256`），2026-12-10 r1213A 实拉。

原文关键串：`a pre-send check with no model involved rejects unfilled merge tags, banned phrases, overlong emails, extra links and undeliverable addresses` / `Autopilot still holds back any email that links to a domain that isn't yours or quotes Sellbird's own instructions` / `Every outgoing email waits in the Outbox for your approval until you turn on autopilot yourself` / `Your agent gets its own key with limited reach, never your dashboard token` / `logs every call it makes and has a switch that cuts it off` / `sellbird sending pause`。

口径：发送前五项静态拒绝，不调模型；autopilot 仍扣非自有域名链接与引用自身指令的邮件；默认 Outbox 人工 Approve；agent 只用受限 key 并有日志与 kill switch；发送暂停一键全停。
