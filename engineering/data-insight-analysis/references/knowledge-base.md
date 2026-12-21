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
