# DEPRECATED — `suites_v5` / `real_v5_*` 正式废止说明（2026-12-31）

- **状态**：**已废止（`DEPRECATED`），严禁用于 D4-2 定标、D2-2 毕业或 D3-1 正式 Swap 评测。**
- **废止原因**：本目录由 `build_real_v5_suites.py` 以参数取模公式合成生成（并发槽位/状态码/句柄数取模映射 `decision/lane/mode`），虽然通过了表层反泄漏与 `scenario_id` 互斥检查，但**题目与 20 个真实技能的 `SKILL.md` / `references/` 规则之间不存在真实因果关系**，属于不可用于能力评测的合成占位题。
- **当前唯一主线题库**：`_tools/eval/suites_v4b/`（`swap_seeds_v4b.json` + `verify_suites_v4b.py --require-independent-review`），当前仍处于 `blocked_independent_review` 阻断态，待修复独立审查指出的缺陷并完成 `480/480` 独立签核后方可解锁。
- **历史快照保留**：`_tools/eval/suites_v4/` 保留为只读审计快照，不覆盖、不删除；`_tools/eval/suites/real_v3_*` 与原 `_tools/eval/swap_seeds.json` 保持冻结不动。
