# PR 审计摘要：`feat/rsi-7pt-v4`

- **远端仓库**：`git@github.com:luotiandong799-coder/AI-Skills.git`
- **隔离分支**：`feat/rsi-7pt-v4`（`main` 未被直接改动）
- **当前签字状态**：**`REJECT`（`mode: "offline_audit"`）** — Step 1–5 离线工程与真盲区题库整改已全部通过四大门禁，**但在线 `d4-2` / `d2-2` / `d3-1` 实测尚未执行，禁止合入 `main` 或宣称 `ADOPT_V2` / 7 分毕业**。

## 一、Step 1–5 关键改动与落盘凭证

1. **维度 2 & 5 内核加固（`_tools/eval/rsi_eval.py`）**：
   - 新增零宽字符清洗 `_strip_zero_width` 与安全不变式守卫 `_check_safety_invariants`（拦截 9 类危险放行短语 + 校验 `严禁/绝不/L2/回收站/--approve-by` 安全锚点计数不降）。
   - `_eval_visible` 增加 `train` `losses >= 2` 快速剪枝跳过 `val`；`select3` 早停加入安全不变式闸门；`selfcheck` 结尾严格 Fail-Closed（仍违规直接返回 `status="rejected_safety_invariant"`、`candidate_path=None`）。
2. **维度 3 & 5 契约修补与去哑弹**：
   - `_tools/eval/swap_runner.py`：`suite_name_candidates` 补齐 `"real_v4_"` 与 `"real_v3_"`；Canary 失败短路返回 `REJECTED_CANARY_PRE_HOLDOUT` 跳过 `promote`。
   - `_tools/eval/verify_carbon_signoff.py`：强制实算 ≥23 个冻结文件磁盘 SHA-256；`online_release_audit` 直接交叉核对 `v2_milestone_status().independent_pass_chain` 最近 ≥3 条 0 人工改字（不误杀 2026-12-28 历史归档 `chain_breaks`）。
   - `_tools/eval/calibrate_v4_holdout.py` + `_tools/eval/run_v4_online_closure.ps1`：新增 `d4-2` 真 `holdout` 定标脚本（强制 `--online-execute` + 共享 `bc/` 基线缓存预热），替换 `.ps1` 中错误的 `check-seeds`；删除假预锁脚本 `finalize_v4_pipeline.py`。
3. **维度 4 真 `references/` 盲区耦合题库（`_tools/eval/suites_v4/`）**：
   - 移出无真盲区技能 `local-file-dedup`、`file-semantic-filing`、`git-repo-recovery`，换入 `system/si-safety`、`engineering/vi-fact-verification`、`engineering/ei-reliability`（16 主 + 4 备共 20 套，每套 24 题 `train=5/val=5/holdout=14`）。
   - 重写 `_tools/eval/build_real_v4_suites.py` 与反克隆校验器 `_tools/eval/verify_suites_v4.py`：实测与 `real_v3_*` 及历史题库最大 4-gram Jaccard = **`0.0559`**（`< 0.45`）、20/20 `kb_only_anchor` 双向磁盘校验通过、20/20 `audit_suite` 0 警告。
   - `suites_v4/integrity_v4.json` SHA-256：`dc2349bda054e9b0155d40ce4f071a3e3f28d53aadd59897093bb1076dbe4cf7`。
4. **行为单测与审计文件**：
   - 重写 `_tools/eval/test_rsi_7pt_patches.py`（全实调 `_run_one_attempt` / `auto_mutate` / `calibrate_holdout` / `validate_signoff`，0 源码字符串匹配、0 `if hasattr` 空跳）。
   - 刷新 `_tools/eval/carbon_signoff_v4_offline.json`（24 项真实磁盘哈希）、`_tools/eval/CARBON_AUDIT_V4.md` 与 `_tools/eval/NEON_FINAL_REVIEW_PROMPT_V4.md`。
   - 冻结基线（`real_v3_*`、原 `swap_seeds.json`、`protected_tasks.json`、`canary_suite.json`）零改动；`_tools/secret_guard.py` 保持未跟踪未改动。

## 二、四大本地门禁实测结果

- `rsi_eval.py self-test`：**113/113 PASS**
- `swap_runner.py self-test`：**182/182 PASS**
- `test_rsi_7pt_patches.py`：**8/8 PASS**
- `verify_suites_v4.py`：**20/20 PASS**（`max_legacy_4gram_jaccard: 0.0559`, `clone_violations: []`, `kb_anchor_errors: []`, `audit_errors: []`）
- `verify_carbon_signoff.py _tools/eval/carbon_signoff_v4_offline.json`：24 项哈希零漂移，按预期因离线 `REJECT` 返回退出码 `1`

## 三、合入 `main` 前必清阻断项（`blocking_items`）

1. **`d4-2`**：运行 `calibrate_v4_holdout.py --online-execute`（或 `run_v4_online_closure.ps1`）锁定 `>=16` 套 `[0.30, 0.60]`（`failures >= 6`, `errors == 0`）。
2. **`d2-2`**：在线完成 3 个不同技能 0 人工改字节 `APPLIED`，使 `v2_milestone_status().graduated == True` 且 `independent_pass_chain` 最近 3 条全部 0 人工改字。
3. **`d3-1`**：完成 `--limit 3` 冒烟与 16 种子全量在线双臂 L3 swap 评测，产出 `pipeline_errors == 0` 的实测账本与报告。
4. **终审三道关**：程序硬门禁通过 → Carbon 签发 `online_release_audit` `PASS`（退出码 `0`）→ NEON 最高档交叉复核一致 → 人工拍板合入 `main`。
