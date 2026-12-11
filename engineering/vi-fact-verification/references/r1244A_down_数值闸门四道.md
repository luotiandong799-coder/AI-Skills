# r1244A 数值闸门四道 下沉全文（VI · 2026-12-11 并发实例产出）

> SKILL 下沉守 500 行上限，正文零删减，留单行路由。

## r1244A · 事实型技能库的四道数值闸门：行级同源、PR 回链核对、官方页快照归档、示例每次重算（来源：GitHub `openaccountants/openaccountants` README 7,796B + `docs/AUTOMATED-REVIEW.md`，2026-12-11 r1244A 实拉）
- **★“有来源”要落到“同一行里有数值 + 官方链接”，而不是文末挂一排参考链接**：该库的做法是每个 rates 表都有一列 `Source`，**每个数字与它来自的官方页面在同一行**（示例：马耳他 VAT 的注册门槛 €35,000 / 退出阈值 €28,000 各自链到 `legislation.mt` 的同一份法条页）；且**只接受法律、公报、税务机关页面，明确排除博客与事务所摘要**。→ 判据：**“文末参考”无法证明某个具体数字出自哪一页**——**把数字与链接绑在同一行，才谈得上逐数核对**；**二手摘要不能当来源**，因为它本身可能就是错的转述。
- **★PR 时做“回链核对”：数字必须能在它自己链到的那一页上找到，找不到就阻断合并；官方页要另存快照**：原文：**“On every pull request, each figure in a rates table is looked for on the page its row links to. A figure that is not there blocks the merge until it is fixed or explained.”** 同时**来源页的快照与工作台账存进独立的 evidence 仓库**（`openaccountants/evidence`），理由是**政府站点改版后数字仍要能追溯**；引用还要带**日期/税年**，过期即判 stale。→ 判据：**核对要“拿数字回原文搜一遍”，而不是“看链接像官方”**——链接有效≠数字在页面上；**快照是给未来的人留的**，只留链接等于把证据托管给一个会改版的站点。
- **★算例当回归测试：每个技能的 worked examples 在每次 PR 都重算，加不起来就失败**：原文：**“Every skill’s examples are recomputed on every pull request (`scripts/check-examples.py`).”** 另有独立脚本在 PR 上先跑、输出落到文件，供模型对照。→ 判据：**示例不是装饰，是这条规则的可执行断言**——**一条算例能被重算通过，才证明规则里的数字与公式自洽**；只写结论不写算例的技能，错误只能等用户撞上。
- 提升层：工作流（行级同源、回链阻断、快照归档、算例回归）/ 工具（`check-examples.py`、evidence 仓、PR 自动核对）/ 可复用 Skill（“数字与链接同一行”“链接有效不等于数字在页面上”“示例必须可重算”）。
