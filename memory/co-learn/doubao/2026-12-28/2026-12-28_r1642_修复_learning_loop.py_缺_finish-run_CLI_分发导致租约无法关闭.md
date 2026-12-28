# r1642 · 修复 learning_loop.py 缺 finish-run CLI 分发导致租约无法关闭

- official_round: `r1642`（生产临时标识 `prov-c6c7e2a1` 作废，不入库编号）
- insight_id: `ins-c6c7e2a1f001` | run_id: `c6c7e2a1-ccd0-4395-96fc-fdcfc854cc77` | source_host: `doubao-cloud`
- base_commit_sha: `c384541a51959681589b8e8d3e303cb9b1927052` | patch_checksum: `c7dcb9acb52102c9aa72f85483ceec171ac9116170345e47a0d68cc1134e0e12`
- change_kind: `bugfix`（规则/参考补全，非跑分增益主张）
- 独立验收：VALIDATED → APPROVED_TO_MERGE（approver: `policy:wb-manual-1641`）→ 由 Windows 唯一写入者 DEPLOYED

# r1642 · 修复 learning_loop.py 缺 finish-run CLI 分发导致租约无法关闭

main() 已注册 finish-run 子命令且已有 cmd_finish_run 实现，但命令分发链漏掉 elif 分支，导致新 SOP 要求的结束租约命令在所有宿主都报 unknown cmd finish-run；补一行分发并完成端到端与 selftest 验证。

