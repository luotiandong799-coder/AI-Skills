# RSI v4 离线审计与放行说明（Carbon / 盲审归档）

- **分支**：`feat/rsi-7pt-v4`（基线提交 `234dec6b6`）
- **签字账本**：`_tools/eval/carbon_signoff_v4_offline.json`
- **审计结论**：`REJECT`（`mode: "offline_audit"`，仅作归档与阻断凭证，**不可**作为合入 `main` 或 `ADOPT_V2` 放行依据）

## 一、阻塞项与红线核对

| 编号 | 验收项 | 当前状态 | 阻塞原因 |
|---|---|---|---|
| `d4-2` | 真实模型 `holdout` 定标并锁定 `>=16` 套 `[0.30, 0.60]` | BLOCKED | 缺少可用在线 `responder_model` 端点/额度；`finalize_v4_pipeline.py` 仅产出离线哈希预锁定 |
| `d2-2` | 3 个不同技能 0 人工改字节 `APPLIED`，`graduated == True` | BLOCKED | `v2_milestone_status()` 仍为 `False`，存在 `V2-EXP-B-CAIGOU-1798433849` 与 `V2-EXP-C-DEDUP-R2-1798434302` 两条 `human_revision` 断链 |
| `d3-1` | 16 种子真实 L3 swap 裁决报告 | BLOCKED | 缺少在线双臂评测账本与 `pipeline_errors == 0` 实测凭证 |

## 二、已通过的本地基线

- `py_compile`：8 个相关脚本通过。
- `unittest`（`_tools/eval/test_rsi_7pt_patches.py`）：5/5 通过（含 `load_model_cfg` 回退、Canary 短路、源码守卫、`select3` 早停调用次数与 `verify_carbon_signoff.py` 的 `PASS`/`REJECT` 回归）。
- `verify_suites_v4.py`：`ok: true`，20/20 套 `real_v4_*` 完整；`real_v3_*` 与原 `swap_seeds.json` 未被改动。

## 三、权责与后续执行顺序

1. **执行与对攻隔离**：DSH 红蓝队对攻仅用于盲区挖掘，不得污染 `suites_v4/` 或 `swap_seeds_v4.json`；正式 `swap_runner` 必须锁定同模型。
2. **在线补齐闭环**：配置可用端点与 `RSI_MODELS_JSON` 后，按 `d4-2` → `d2-2` → `d3-1` 生成真实账本与报告。
3. **终审与合入**：程序硬门禁通过 → Carbon 签发 `online_release_audit` `PASS` → NEON 最高档交叉复核一致 → 人工拍板合入 `main`。
