# r1654 · 新增 wb-preflight-gate：高成本操作双闸（闸一数学天花板预检+闸二最小真跑冒烟）并接线 wb-agent-evaluation

- official_round: `r1654`（生产临时标识 `prov-24494a56` 作废，不入库编号）
- insight_id: `ins-17a4fc798a6c` | run_id: `24494a56-6c21-43d6-b46c-6c7755c2d31f` | source_host: `workbuddy`
- base_commit_sha: `0a11e58a847ecc15b6ec6d76add22511d442d3da` | patch_checksum: `743f6e719d4d221bda8392ee0f511885ef075ced90b71ba80e0a93ecb786955a`
- change_kind: `behavior_rule`（含行为规则改动）
- 独立验收：VALIDATED → APPROVED_TO_MERGE（approver: `user`）→ 由 Windows 唯一写入者 DEPLOYED

# r1654 · 新增 wb-preflight-gate：高成本操作双闸（闸一数学天花板预检+闸二最小真跑冒烟）并接线 wb-agent-evaluation

把 RSI v4b 在线闭环两条实测教训 skill 化：①数学天花板预检——把验收数字对真实数据算理论上界，不可达即停不烧额度（v4b 定标 20 套仅 4 套入窗，holdout=14 双侧精确 McNemar p<0.05 需单向错位 d>=6，池子上限 13<目标 16）；②最小真跑冒烟——4 种子双臂冒烟先验全链跑通/管线零错/算子可赢/成本可承再放大（smoke4 实测 p=1.0 平 4 局且存在真实晋升案例 credential-scoping）。新建 engineering/wb-preflight-gate（module VI/OI），同轮在 wb-agent-evaluation 接线一句路由。

