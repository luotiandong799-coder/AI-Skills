# r1651 · 本机 MCP 中枢 gemini-local-master-hub：权限合并取交取低档、batch_edit 气囊三件套、反向派单走回执

- official_round: `r1651`（生产临时标识 `prov-glmh-mcp` 作废，不入库编号）
- insight_id: `gemini-local-master-hub-local-mcp-hub-control-plane` | run_id: `glmh-mcp-hub-20261230-01` | source_host: `doubao`
- base_commit_sha: `74c9604fca0436aae2cfcb5fc2e5dcfcfed97a2c` | patch_checksum: `37e9ba20b00f4c1d1587755feed3fcf68d208192b0d5f7b6f10a71dfa0910922`
- change_kind: `doc_only`（规则/参考补全，非跑分增益主张）
- 独立验收：VALIDATED → APPROVED_TO_MERGE（approver: `policy:learning-loop-v2(用户2026-12-28授权低风险自动合并)`）→ 由 Windows 唯一写入者 DEPLOYED

# r1651 · 本机 MCP 中枢 gemini-local-master-hub：权限合并取交取低档、batch_edit 气囊三件套、反向派单走回执

从 npm 包 gemini-local-master-hub@2.11.8 实拉解包核对源码（GitHub 原仓当日 404），把本机 MCP 中枢的控制面机制并入 system/mcp-builder：多来源授权合并只取交/取低档（PROFILE_RANK、mergeSecurityProfile、enabledToolGroups 交集）、缺省全开但写错即关死（normalizeToolGroups fail-closed）、batch_edit 的 expectedSha256/dryRun/rollbackOnFail/verify 与 checkpoint、ask-gemini 反向派单的 150s/170s 上限、waitSec 续等与 7 天回执 TTL，以及 9 组 53 工具暴露面与 Windows 实操坑（README 项标注未核实）。SKILL.md 升版 1.92.5→1.93.0 并追加常驻小节，knowledge-base.md 追加完整条目 §2026-12-30-glmh。

