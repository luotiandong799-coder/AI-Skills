# 知识库归档（knowledge-base）

## r1482B-1 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。

## r1482B-2 · 见 SKILL.md 同名节（正文未下沉，归档指针）

- 正文保留在 `SKILL.md` 同名小节；此处登记节号保持归档索引完整，腾行时整段下沉至此。

## r1520A-3 · 失败归因先按"维度组合"聚合再下钻：单个 harness 的异常只在 model×harness×结束状态 的单元格里显形

- **来源**：HF `harness-hub`《Introducing Oppi: A Pi plugin optimized for the harness leaderboard》`https://huggingface.co/blog/harness-hub/introducing-oppi-a-pi-plugin-optimized-for-the-har`（188,625 B，2026-12-22 r1520A 实拉；逐串命中 `we have analysed the agent trajectories of the leaderboard (about 2.4 TB today)` / `over 150,000 trajectories` / `SELECT model, count(*) AS n, count(*) FILTER (WHERE exception = 'NonZeroAgentExitCodeError') AS nonzero_exit` / `On Flint, 208 of 594 attempts end with a non-zero exit, against at most 28 of 1,188 on the other models` / `raises Pi's resolve rate ... from 50.4% to 53.6% (+3.2 points)`）
- **★先聚合到单元格，再读单条**：15 万条轨迹不逐条看——按 `model × harness × 结束状态(exception/outcome)` 聚合，一眼看出哪个组合的分布离群：Flint 上 **594 次里有 208 次非零退出**，其他模型 **1,188 次里最多 28 次**。离群单元格才是下钻入口。
- **★"某模型差"常是"某 harness 配错"**：原文举出的实例是 harness 给纯文本模型发图片、开关默认关掉了历史思考轮——**能力差异其实是接线错误**。→ 判据：先按 harness 分组看同一模型的名次是否翻转；翻转即查配置，不要先归因模型。
- **★harness 层改动要能被量化**：一个约 400 行的插件把通过率从 **50.4% 抬到 53.6%（+3.2pp）**，够不够值由"是否跨模型均值稳定"决定，不是单模型跑一次。
- **判据**：失败排查的报表至少含"按 harness 分组的结束状态分布"一栏；只有总成功率、看不清分组分布的报表不足以做归因。
- **提升层**：工作流（失败归因的聚合维度）／工具（分组聚合查询模板）。触发词：轨迹聚合、非零退出分布、harness 级配置错误、离群单元格、分组归因。

## r1532A-2 · 成本报表三条硬口径：两套账不许合并、缺失分三态、时间口径必须声明 · 来源：docs.openclaw.ai `concepts/usage-tracking`（27,126 B），r1532A 实拉

- **★服务商报的用量与本地的估算，是两套账，永不合并**：原文 `It never estimates provider billing`，且 `Provider-reported totals are not combined with local session estimates`；订阅凭据给的是**套餐配额窗口**（`X% left`），管理凭据给的是**组织账单**（今日/7 日/30 日花费、top 模型、成本分类），两者优先级不同——管理凭据**优先**于套餐配额。→ 判据：**报表里必须标清这一行数字的账本来源**；把本地 token 估算和账单数字加起来，是最典型的一类"看起来精确的错数"。
- **★缺失要分三态，不能都写成 0**：`—` 表示**还没有汇总**，`Unpriced` 表示**没有可用价格**，而**记录下来的 0 成本仍然显示为 0**。→ 判据：**"零花费"与"算不出花费"是两件事**；把未知折叠成 0，会让月度合计看起来比实际低。
- **★部分完成的总数必须自我声明"不完整"**：页面先给已提交的总数、后台继续更新；单次报告最多等 **15 s**，超时后标记为 partial，原文 `Partial totals are not complete billing totals`。→ 判据：**报表要给"完整性状态"字段**，而不是让读者从数字大小猜；范围太大就收窄重算，而不是硬凑一个总数。
- **★归属维度要写清"按谁归"**：`Started by` 按**会话创建者**分组，不是按本回合参与者、也不是按服务商账号；没有记录创建者的会话显示成 `Unattributed`；混合服务商会话里的 `modelProvider`/`model` 只是**代表值**，真正的归因要看 per-provider 明细。→ 判据：**"谁花的钱"这类结论必须先说按什么维度归**，否则同一份数据能得出两种责任划分。
- **★时间范围默认 UTC，要按本地日就必须给 IANA 时区**：`usage.cost` 与 `sessions.usage` 默认按 UTC 解释日期范围；`mode: "specific"` 时可给合法 `timeZone`（如 `Europe/Vienna`）以跟随本地日历日与夏令时，且**时区优先于遗留的 `utcOffset`**；没有时区时，固定偏移必须落在 `UTC-12:00`～`UTC+14:00`，非法直接 `INVALID_REQUEST`。→ 判据：**"本月花了多少"必须先钉时区**；跨时区团队报同一个数会差一天。
- **★被删/被冷存的会话仍在总数里，但可能不在明细分位里**：删除的会话保留在总览与成本总计中、退出会话表与渠道分组；明细 p95 不含已删/冷存会话的回合，但平均/最小/最大仍含它们——一个范围里只有这类回合时会**报 0**。→ 判据：**总数和分位数出自不同分母**，别拿 p95=0 当"没有流量"。
- **判重**：本条管**计量账本的口径纪律（两账不合并／缺失三态／完整性自述／归属维度／时区）**；与 §阶段 0 口径确认（业务口径）分工：那条管指标定义，本条管**数据来源与完整性的诚实性**，重叠约 25%。
- **提升层**：工作流（成本与用量报表）／可复用 Skill（口径声明四问：哪本账、缺的是什么、完整吗、按谁归）。触发词：两套账不合并、never estimates billing、Unpriced vs 0、partial totals、Started by 归因、IANA timeZone 优先、p95 报 0。
## r1575B-3 · 局部不可读不许让整体消失：坏项并列报告，可验证项照常给出（来源：docs.openclaw.ai `releases/2026.11.13`，14,006 词，2026-12-24 r1575B 一手实拉；逐串命中 `hiding the entire recovery-set list when one capture directory, capture root, or parent folder is unreadable` / `Unreadable entries are now reported beside the recovery sets that can still be verified`）
- **★部分失败的报告形态**：一个目录/父目录不可读就让**整份恢复集列表消失**，用户看到的是"没有备份"，实际是"有一条读不了"；正确形态是**坏项单列、可验证项照常给出**。
- **★判据**：报告必须区分"已核验 / 不可读 / 不存在"三态，"列表为空"与"列表读不出来"在文案上必须分开，否则会把可恢复误判成无备份。
- **★与 §r1532A-2 分工**：那条管数值口径（缺失三态、partial 自声明），本条管**集合级部分失败**（一条坏项不得吞掉整个列表），重叠约 45%。**提升层**：工作流（部分失败报告）／输出校验（三态文案）。触发词：一条不可读、整表消失、坏项并列、空与读不出。
