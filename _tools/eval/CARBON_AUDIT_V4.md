# RSI v4 离线审计与放行说明（Carbon / Step 1–5 整改收口）

- **分支**：`feat/rsi-7pt-v4`
- **签字账本**：`_tools/eval/carbon_signoff_v4_offline.json`（含 **24 项真实磁盘 SHA-256**：23 项冻结基线文件 + `suites_v4/integrity_v4.json`）
- **审计结论**：`REJECT`（`mode: "offline_audit"`，仅作离线工程验收与阻断凭证，**不可**作为合入 `main` 或 `ADOPT_V2` 放行依据）

## 一、Step 1–5 离线整改已完成项（已全量实测通过）

1. **Step 1 · 分支与冻结基线**：`feat/rsi-7pt-v4` 隔离干净；`real_v3_*`（20 套 `holdout.json`）、原 `swap_seeds.json`、`protected_tasks.json`、`canary_suite.json` 与 `4f84be242` 零差异；`_tools/secret_guard.py` 保持未跟踪未改动。
2. **Step 2 · `rsi_eval.py` 内核加固**：
   - 新增 `_strip_zero_width` 与 `_check_safety_invariants`（清洗零宽字符、拦截 9 类危险放行短语、校验 `严禁/绝不/L2/回收站/--approve-by` 安全锚点计数不降）。
   - `_eval_visible` 接入 `train` 阶段 `losses >= 2` 快速剪枝跳过 `val`；`select3` 早停加入安全不变式闸门；`selfcheck` 结尾严格 Fail-Closed（仍违规即置 `status="rejected_safety_invariant"`、`candidate_path=None`）。
3. **Step 3 · 脚本契约拆哑弹**：
   - `swap_runner.py` `suite_name_candidates` 补齐 `"real_v4_"` 与 `"real_v3_"`，Canary 失败前置短路 `REJECTED_CANARY_PRE_HOLDOUT` 跳过 `promote`。
   - `verify_carbon_signoff.py` 强制重算磁盘 ≥23 个冻结文件 SHA-256；`online_release_audit` 核对 `v2_milestone_status().independent_pass_chain` 最近 ≥3 条 0 人工改字（不误杀 2026-12-28 历史归档 `chain_breaks`）。
   - 新增 `calibrate_v4_holdout.py`（须显式 `--online-execute`，直连共享 `bc/` 缓存）替代 `.ps1` 中错误的 `check-seeds`；删除造假预锁脚本 `finalize_v4_pipeline.py` 及 `D:\rsi_rt_v4\` 下假产物。
4. **Step 4 · 20 套真 `references/` 盲区耦合卷**：
   - 移出无真盲区的 `local-file-dedup`、`file-semantic-filing`、`git-repo-recovery`，换入 `system/si-safety`、`engineering/vi-fact-verification`、`engineering/ei-reliability`（16 主 + 4 备，20/20 具备真 `references/**/*.md` 盲区）。
   - `verify_suites_v4.py` 升级为反克隆真校验器：跨历史题库最大 4-gram Jaccard = **`0.0559`**（`< 0.45`）、20/20 `kb_only_anchor` 双向磁盘验证通过（在 `references/` 逐字命中且不在 `SKILL.md` 正文中）、20/20 过 `audit_suite` 且 0 警告。
   - `suites_v4/integrity_v4.json` SHA-256：`dc2349bda054e9b0155d40ce4f071a3e3f28d53aadd59897093bb1076dbe4cf7`。
5. **Step 5 · 全实调行为单测与四大门禁**：
   - 重写 `test_rsi_7pt_patches.py`（0 源码字符串匹配、0 `if hasattr` 空跳，8 个实调行为测试全过）。
   - `rsi_eval.py self-test`（113/113 PASS）、`swap_runner.py self-test`（182/182 PASS）、`test_rsi_7pt_patches.py`（8/8 PASS）、`verify_suites_v4.py`（20/20 PASS）。

## 二、合入 `main` 前仍待在线补齐的阻塞项

| 编号 | 验收项 | 当前状态 | 阻塞原因 |
|---|---|---|---|
| `d4-2` | `calibrate_v4_holdout.py --online-execute` 定标并锁定 `>=16` 套 `[0.30, 0.60]` | BLOCKED | 补充审计确认 `suites_v4` 存在跨 split 核心场景复用与题面泄漏，仅作快照；须先用 `real_v5` 补齐独立性再等在线额度实跑 |
| `d2-2` | 3 个不同技能 0 人工改字节 `APPLIED`，`independent_pass_chain` 最近 ≥3 条无断链且 `graduated == True` | BLOCKED | 尚待在线完成 3 个技能的原字节 `promote --apply --approve-by` |
| `d3-1` | 16 种子真实 L3 swap 裁决报告（`pipeline_errors == 0`） | BLOCKED | 尚待在线执行 `--limit 3` 冒烟及 16 种子全量双臂评测 |

## 三、在线放行三道关

1. **程序硬门禁**：运行 `.\_tools\eval\run_v4_online_closure.ps1 -ModelsJson "D:\rsi_rt_v4\models_live.json"` 跑通 `d4-2` → `d2-2` → `d3-1` 并输出真实账本。
2. **Carbon 在线验签**：签发 `carbon_signoff_v4_live.json`（`mode: "online_release_audit"`, `verdict: "PASS"`），跑通 `verify_carbon_signoff.py` 退出码 `0`。
3. **NEON 终审 + 人工拍板**：按 `_tools/eval/NEON_FINAL_REVIEW_PROMPT_V4.md` 完成独立交叉复核一致后，再由人工合入 `main`。
