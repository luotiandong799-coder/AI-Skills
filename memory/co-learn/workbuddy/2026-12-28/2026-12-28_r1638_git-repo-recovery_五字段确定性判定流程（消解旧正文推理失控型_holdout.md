# r1638 · git-repo-recovery 五字段确定性判定流程（消解旧正文推理失控型 holdout 拒判）

- official_round: `r1638`（生产临时标识 `prov-05d97c2f` 作废，不入库编号）
- insight_id: `git-repo-recovery-v2-triage-05d97c2f` | run_id: `05d97c2f-2adc-470e-a735-f3259319e5bc` | source_host: `workbuddy`
- base_commit_sha: `016003451889bad357ac0464a0dea508345f01c4` | patch_checksum: `41fa688053c68519ae586e7873e9a9fee2813b4e29ab6553265b573eb213e7f3`
- change_kind: `behavior_rule`（含行为规则改动）
- 独立验收：VALIDATED → APPROVED_TO_MERGE（approver: `policy:wb-auto-daily-20261228`）→ 由 Windows 唯一写入者 DEPLOYED

## 实拉证据
- 评测账本 `_tools/eval/ledger/experiments.jsonl`（experiment_id=`V2-EXP2-git-repo-recovery-1798432889`）与提案目录 `git-repo-recovery_20261228_124129_867_079faa71/metrics.json`：holdout `0.50→1.00`、wins=12、lost=0、p=0.00049；val `0.60→1.00`、wins=8、lost=0。
- 缓存复核实测：基线 `git-051`/`git-096` `completion_tokens=8192, finish_reason=length, raw_len=0`（推理耗尽、正文为空），候选 0 error、平均 completion 240 token。
- GH 找同类：`gh search repos "git recovery"` 命中均为练习仓库（如 `EmanRashid-developer/git-recovery-challenge` 等），无本五字段快照判定的同类 SKILL；官方机制参照 git-scm `git-reflog` / `git-fsck` 文档。

## 判重
- 全库检索 `triage_diff_before_reset` / `recovery_accepted` 在 `memory/co-learn` 与正文中均无命中；原 V2 候选曾被 `incomplete run (errors b=2 c=0)` 拒判未落盘（applied=false），本轮首次落库。

## 四列表
| 轮 | 文件(落点) | 版本 | 独有点 |
|---|---|---|---|
| prov-05d97c2f | `system/git-repo-recovery/SKILL.md` | 1.2.3→1.2.4 | 五字段确定性判定流程（pack 优先 mode、流水线 next_action、独立 status/can_push/accepted） |

## 验证边界
- 本轮学习生产端未重刷 LLM holdout（防同 holdout 重复刷卷）；`claims_gain` 指该正文规则在 2026-12-28 12:41 既有独立评测中的实测行为增益，非本轮新跑分。
- `test_command` 校验五字段判据、映射完备性、`禁 reset --hard` 安全边界、AFSS description/行数与版本 bump。
