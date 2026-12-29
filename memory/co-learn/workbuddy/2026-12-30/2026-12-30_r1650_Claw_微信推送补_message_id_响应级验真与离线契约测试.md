# r1650 · Claw 微信推送补 message_id 响应级验真与离线契约测试

- official_round: `r1650`（生产临时标识 `prov-61f68390` 作废，不入库编号）
- insight_id: `prov-61f68390-wx-msgid` | run_id: `61f68390-397e-4fc6-9837-1872f2d1b145` | source_host: `workbuddy`
- base_commit_sha: `218dcdcc62868082240f8160a30d7f9a45085e95` | patch_checksum: `237b9549a7843d631df91e709947aeb4fc6f224a349516ce2d54bb7785b34c32`
- change_kind: `behavior_rule`（含行为规则改动）
- 独立验收：VALIDATED → APPROVED_TO_MERGE（approver: `policy:wb-auto-daily-20261228`）→ 由 Windows 唯一写入者 DEPLOYED

# r1650 · Claw 微信推送补 message_id 响应级验真与离线契约测试

给 wechat-send 的 send_wx.py 补 sendmessage 响应非空 message_id 硬校验，缺 message_id 即使 ret/errcode=0 也抛 SendError 并 exit 2；正文同步写明成功判据与 7 项离线契约自测，版本 1.0.0→1.0.1。

