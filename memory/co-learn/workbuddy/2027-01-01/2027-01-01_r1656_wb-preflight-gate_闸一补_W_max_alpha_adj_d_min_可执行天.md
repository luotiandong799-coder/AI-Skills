# r1656 · wb-preflight-gate 闸一补 W_max / alpha_adj / d_min 可执行天花板判据

- official_round: `r1656`（生产临时标识 `prov-122f7022` 作废，不入库编号）
- insight_id: `prov-122f7022-ceiling-alpha-adj` | run_id: `122f7022-7aae-4585-8889-1c40e44c4bfc` | source_host: `workbuddy`
- base_commit_sha: `6335210b3139939fd0f52df69ebe422d62a8f376` | patch_checksum: `91d933aaa0cc9dd944f7baba4abba3da6f3afec8a963e809858a20204ded177f`
- change_kind: `behavior_rule`（含行为规则改动）
- 独立验收：VALIDATED → APPROVED_TO_MERGE（approver: `policy:wb-auto-daily-20261228`）→ 由 Windows 唯一写入者 DEPLOYED

# r1656 · wb-preflight-gate 闸一补 W_max / alpha_adj / d_min 可执行天花板判据

闸一数学天花板预检从单比较示例升级为可执行公式：alpha_adj=alpha/num_comparisons、d_min=min{k:exact_paired_p_value(k,0)<alpha_adj}、W_max=n-baseline_pass，且必须同时满足 W_max>=d_min 与 W_max>=净增目标才放行；统计口径复核统一指向官方 rsi_eval 单源，版本 1.0.0→1.0.1。

