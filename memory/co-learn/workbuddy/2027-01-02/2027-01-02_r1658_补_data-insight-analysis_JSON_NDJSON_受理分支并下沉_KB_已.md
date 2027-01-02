# r1658 · 补 data-insight-analysis JSON/NDJSON 受理分支并下沉 KB 已有全文的 r1520A-3 解 24KB 预算门禁

- official_round: `r1658`（生产临时标识 `prov-d05bdb42` 作废，不入库编号）
- insight_id: `prov-d05bdb42-dia-json-intake-final` | run_id: `d05bdb42-4406-42e6-ad6a-b6ebb53aa25e` | source_host: `workbuddy`
- base_commit_sha: `28191af703ca1d416bb0ee383485d60884b293f3` | patch_checksum: `7210ad313959d177ac1a9634cc8d0e22f279b5ece3cf6fcd14e3b40c1f847cab`
- change_kind: `behavior_rule`（含行为规则改动）
- 独立验收：VALIDATED → APPROVED_TO_MERGE（approver: `policy:wb-auto-daily-20261228`）→ 由 Windows 唯一写入者 DEPLOYED

# r1658 · 补 data-insight-analysis JSON/NDJSON 受理分支并下沉 KB 已有全文的 r1520A-3 解 24KB 预算门禁

阶段 0.1/1.1/数据源细则/参考文档补 JSON/NDJSON 受理与 scripts/json_profile.py 规范化（五类表格形态 + 非表格 exit 2 拒收）；把 KB 中已有全文的 r1520A-3 正文改为指针（零信息损失、零逐行重复），SKILL.md 1.2.7→1.2.8 且字节 22630 ≤ 24000；附 6 项离线断言含预算、拒收契约与下沉完整性。

