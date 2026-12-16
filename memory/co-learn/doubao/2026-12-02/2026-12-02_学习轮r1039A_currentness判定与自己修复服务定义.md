# r1039A · currentness 四道确认 · 服务定义可修边界 · 负载≠失败 · 候选前置兼容

- 时间：2026-12-02，基线 HEAD `ee14c11`；十站 **10/10**（agentskills 首次 `502`、重试恢复 `37d123c13c4d` 247,207B；dify `b3378f2ecd3d`、n8n `8e5626c29188` 495,853B、langflow `3c62b479245d`、activepieces `82d867b2887d`、pipedream `045e82fc599b`、skills.sh `f8ba970335a4` 923,257B、openclaw `a1573da3e8d8`、modelscope `b9bf4774ac0f` 4,683B、waytoagi `1a48990bb34a`）
- 深挖：`how-updates-run.md` `2a9c71015c8a` 152,717B，本轮首读 **10–90 行**（Channel 语义 / Validation and activation 前半），前批未读段

## 落地（4 个真独点）

1. **"版本相同"≠"已是最新"：currentness 比源与运行 release，工件六项验证** → `wb-release-maintain` **1.57.0 → 1.58.0**。提升层：工作流 / 工具。
   - 四道确认：版本+渠道/安装方式未变；Git 比 selected source vs running release（非 HEAD）；工件缺失/未验证即非 current；current 仍跑 plugin convergence，全无变化才 `skipped/already-current`；六项=build commit/两个 build stamp/runtime entry/Control UI assets/version/build identity。
2. **修服务定义的可修边界：可写权限可修，所有权/符号链接/不安全挂载不修** → `wb-release-maintain` **1.59.0**。提升层：工具 / 工作流。
   - group/other-writable unit 与 legacy backup，限 service account 拥有、regular file、安全目录；先备份再 owner-only 重生成；拒绝时保留原始原因。
3. **负载只让更新变慢，不该变失败；重试带原幂等键且先证明进程健康** → `ei-reliability` **2.91.0 → 2.92.0**。提升层：工具 / 工作流。
   - 有界 readiness 预算内 pending；四条硬失败（身份/损坏/marker 回复/预算耗尽）。
4. **候选先验运行要求，不兼容就跳过选更老兼容 commit；rebase 后重验** → `wb-execute-discipline` **4.015.0 → 4.016.0**。提升层：工作流 / 工具。
   - dry-run 只报本地可得 manifest、不 fetch 缺失对象、不预测 rebase/fallback。

## 校验与清理
- `verify_skill_index.py --fix`：通过
- 删除本轮 `Ar_*.html`、`A_upd*`
