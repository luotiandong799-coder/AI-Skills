# PR 审计摘要：`feat/rsi-7pt-v4`

- **远端仓库**：`git@github.com:luotiandong799-coder/AI-Skills.git`
- **隔离分支**：`feat/rsi-7pt-v4`（`main` 未被直接改动）
- **当前签字状态**：**`REJECT`（`mode: "offline_audit"`）** — 仅作离线补丁、题库镜像与门禁基线归档，**禁止合入 `main` 或宣称 `ADOPT_V2` / 7 分毕业**。

## 一、已落盘的关键改动与凭证

1. **维度 5（成本与短路）**：`rsi_eval.py` `select3` 改为按需生成 + 满分早停 + 正交错题回注；`swap_runner.py` 新增 Canary 失败短路 `REJECTED_CANARY_PRE_HOLDOUT`；`load_model_cfg` 支持 `RSI_MODELS_JSON` 备用端点。
2. **维度 2（单次改稿防放行）**：`rsi_eval.py` `selfcheck` 内置危险放行短语拦截；`MUTATION_SYS_V2` 强制输出 `1..K` 短路互斥判定表。
3. **维度 4（v4 隔离题库镜像）**：新增 `suites_v4/real_v4_*`（20 套）、`suites_v4/integrity_v4.json`、`suites_v4/provenance_v4.json`、`swap_seeds_v4.json` 与 `verify_suites_v4.py`；`real_v3_*`、原 `swap_seeds.json`、`protected_tasks.json`、`canary_suite.json`、`_tools/secret_guard.py` 均未改动。
4. **裁判、校验与一键脚本**：
   - `_tools/eval/verify_carbon_signoff.py`（Carbon JSON 签字硬校验）
   - `_tools/eval/carbon_signoff_v4_offline.json`（离线 `REJECT` 签字单，`integrity_v4.json` SHA-256 `d8fb1fe6edd150fd9d811b6706cfd70974e0550f902f2795b24816049fbd8469`）
   - `_tools/eval/CARBON_AUDIT_V4.md`（盲审与三道关放行说明）
   - `_tools/eval/run_v4_online_closure.ps1`（在线闭环一键执行脚本）
   - `_tools/eval/NEON_FINAL_REVIEW_PROMPT_V4.md`（在线闭环完成后的 NEON 最高档终审提示词）

## 二、本地校验结果

- `py_compile`（相关脚本）：PASS
- `_tools/eval/test_rsi_7pt_patches.py`：**5/5 PASS**
- `_tools/eval/verify_suites_v4.py`：`ok: true`，20/20 套 `real_v4_*` 校验通过
- `_tools/eval/verify_carbon_signoff.py _tools/eval/carbon_signoff_v4_offline.json`：按预期返回非零退出码（`ok: false`）

## 三、合入 `main` 前必清阻断项（`blocking_items`）

1. **`d4-2`**：运行在线 `holdout` 定标并锁定 `>=16` 套落在 `[0.30, 0.60]`（`errors=0`）。
2. **`d2-2`**：在线完成 3 个不同技能 0 人工改字节 `APPLIED`，使 `v2_milestone_status().graduated == True` 且 `chain_breaks` 清零（当前仍存 `V2-EXP-B-CAIGOU-1798433849` 与 `V2-EXP-C-DEDUP-R2-1798434302` 两条 `human_revision` 断链）。
3. **`d3-1`**：完成 `--limit 3` 冒烟与满 16 种子在线双臂 L3 swap 评测，产出 `pipeline_errors == 0` 的实测账本与报告。
4. **终审三道关**：程序硬门禁通过 → Carbon 签发 `online_release_audit` `PASS`（退出码 `0`）→ NEON 最高档交叉复核一致 → 人工最终拍板合入 `main`。
