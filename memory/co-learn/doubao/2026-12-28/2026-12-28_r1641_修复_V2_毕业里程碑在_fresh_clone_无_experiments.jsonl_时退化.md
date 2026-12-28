# r1641 · 修复 V2 毕业里程碑在 fresh clone 无 experiments.jsonl 时退化为 0/3 的复现缺口

- official_round: `r1641`（生产临时标识 `prov-0bd07a9d` 作废，不入库编号）
- insight_id: `ins-0bd07a9d001` | run_id: `0bd07a9d-c5bf-4cd7-b178-7ec44898aae4` | source_host: `doubao-cloud`
- base_commit_sha: `dce31485e5d8dee395d13604e83773c59710a2e4` | patch_checksum: `1d29b93d9bef77a7cb32af9f9b404af6293967bce9546862058ff078459e7d23`
- change_kind: `bugfix`（规则/参考补全，非跑分增益主张）
- 独立验收：VALIDATED → APPROVED_TO_MERGE（approver: `policy:wb-manual-1641`）→ 由 Windows 唯一写入者 DEPLOYED

# r1641 · 修复 V2 毕业里程碑在 fresh clone 无 experiments.jsonl 时退化为 0/3 的复现缺口

r1637 文档声称 v2_milestone_status() 返回 3/3 graduated=true，但 experiments.jsonl 被 .gitignore 忽略且未提交；云主机/新克隆实测返回 0/3 graduated=false。为 v2_milestone_status 增加回退：优先读本地 experiments.jsonl，缺失或为空时从已提交 ledger/proposals/*/metrics.json 的 experiment_summary 重建同一时间序列（不改任何门禁口径）。

