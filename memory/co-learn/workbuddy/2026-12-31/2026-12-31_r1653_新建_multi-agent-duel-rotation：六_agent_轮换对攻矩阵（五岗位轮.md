# r1653 · 新建 multi-agent-duel-rotation：六 agent 轮换对攻矩阵（五岗位轮换 + 攻击题判别轴 + 双侧精确 McNemar 天花板判据）

- official_round: `r1653`（生产临时标识 `prov-a4c6397a` 作废，不入库编号）
- insight_id: `multi-agent-duel-rotation-20261231` | run_id: `a4c6397a-c9e2-48a8-a7c2-ca623ee3d038` | source_host: `workbuddy`
- base_commit_sha: `712470f3a352546a595821e9757a8c0096782801` | patch_checksum: `3b1b83ef8dca3737de7f62385e8b6aa991e36e25e5cd6a761976e6716d820025`
- change_kind: `doc_only`（规则/参考补全，非跑分增益主张）
- 独立验收：VALIDATED → APPROVED_TO_MERGE（approver: `policy:learning-loop-v2(用户2026-12-28授权低风险自动合并)`）→ 由 Windows 唯一写入者 DEPLOYED

# r1653 · 新建 multi-agent-duel-rotation：六 agent 轮换对攻矩阵（五岗位轮换 + 攻击题判别轴 + 双侧精确 McNemar 天花板判据）

把 2026-12-31 六 agent RSI 对攻实测中可复用的方法沉淀为本地技能 agent/multi-agent-duel-rotation v1.0.0（agent/ 类，module RI，modules RI/OI/VI）。正文提炼三结论：① 轮换矩阵：N 个 agent 在造题、基线、改稿、候选作答、交叉复核五岗位各做一遍并交叉复核，造题每题引 SKILL.md 行号、一次 4 题、a1/a3/a5 造 b1 且 a2/a4/a6 造 b2；② 攻击题判别轴：基线 holdout 成绩不少于 0.857（如 12/14）时，双侧精确 McNemar p<0.05 要求单向错位数 d>=6，基线只剩 1-2 道错题时提升不可证，攻击题成为唯一判别轴（合格分压到约 5-8/14），判不了就明说判不了；③ 终审纪律：只跑门禁配置 test_method，配威尔逊 95% 区间与 lost=0，p<0.05 且 lost=0 才算胜，四类产出全部交叉复核完才进终审。同步自动索引与十三模块计数（119→120，RI 主标签相应 +1）。附带对草稿的唯一修改：删除 description 行尾误粘的重复 version 字样以通过 YAML 解析，正文与其他 frontmatter 字段未改。

