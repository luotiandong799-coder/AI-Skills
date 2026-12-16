# 2026-12-12 学习：CrossDesk 远程接入（角色不对称 / 模式互斥 / 凭据属人）

- 起因：用户转来一段 CrossDesk 介绍图文（含"1.2 万+ Star、LGPL-3.0、浏览器直连、MCP 打通 AI"等说法），说要"学有用的"。
- 结论口径：转述只当线索，硬事实全部回一手仓库实拉。
- 一手核验（2026-12-12，GitHub 连接器实拉）：
  - 仓库 `kunkundi/crossdesk`，C++，默认分支 `dev`，最近 push `2026-12-11`，**star 13,535**、fork 1,477、**open issues 289**。
  - 许可证 **GPL-3.0-only**（README 末节与 LICENSE 一致）——转述称 LGPL-3.0 **错误**。
  - README（en, `refs/heads/dev`, SHA `e0f3a7bd`）平台表：桌面=控制+被控；Web/CLI/MCP/iOS/Android=**仅控制**；HarmonyOS PC 控制+被控（开发中）。
  - MCP 段原文：最多 8 路并发会话，支持"system locking, and unlocking with a password entered locally"。
  - 自托管：`crossdesk-server` + `crossdesk-web-client` 两个仓库，文档 `docs/SELF_HOSTING_EN.md`。

## 本批 5 个独点（判重基准：全仓 grep `远程桌面|CrossDesk|RustDesk|ToDesk|向日葵`，仅 `engineering/wb-execute-discipline/references/knowledge-base.md` 命中"临时桌面/附加环境"语义，与本节无关；`system/` 家族无远程接入技能）

1. **角色能力按"端"记，不按"软件"记。** 同一软件上"能不能被控"取决于端，不取决于品牌：桌面=控制+被控，Web/CLI/MCP/手机=仅控制。→ 判据："手机装个 App 就能被远程帮忙"错。**提升层**：工具。
2. **Web/CLI/MCP 是桌面端的严格子集，缺口集中在连接方式/媒体/文件/输入四类。** 浏览器只能按 ID 连（IP 直连需桌面端或原生移动端）；CLI 无 IP 直连、音频、文件传输、剪贴板，且连不上开"仅可信设备"的主机，默认只读静默。→ 判据：承诺功能前先声明端与版本；网页端失败常是"该端不支持"而非故障。**提升层**：工作流。
3. **连接模式是互斥开关，保存即断。** "仅 ID"/"仅 IP"切换会断开现有同类会话并停止监听或信令；到期/撤销临时密码只挡新连接，不断已开会话。→ 判据："改设置不影响在跑的会话"错。**提升层**：工作流。
4. **临时授权要收口：临时密码（有效期+次数上限）+ 可信设备（配对公钥，密码之外的第二因子，单向信任）。** → 判据："把固定密码发过去"应换成一次性临时密码；知道 ID+密码也不等于能进开限制的主机。**提升层**：工作流。
5. **Agent 远程操作照搬"能力给 Agent、凭据留人"：可锁屏，解锁密码必须在被控机本地输入；观看/控制分级授权。** → 通用判据：泄露一次就无法回滚的动作（解锁、支付、改密码）一律人做。**提升层**：模型/工作流。

补记一条纪律（非独点，已在 `engineering/vi-fact-verification` 与 wb-execute-discipline 覆盖，此处只作案例）：许可证与 Star 这类硬事实，转述必然滞后或走样（本批 LGPL→GPL 就是实例），一律回仓库原文。

## 落地

- 新增技能 `system/remote-desktop-access/SKILL.md` v1.0.0：端×角色矩阵、子集缺口、模式互斥、临时授权收口、自托管链路、Agent 权限边界、选型核查四键、四个典型场景结论。
- 索引三表由 `_tools/verify_skill_index.py --fix` 同步。
- 未改动 wb-execute-discipline / si-safety：其"可逆性/能不能撤销"条目已覆盖原则，本批只补"远程接入场景下的具体形态"，避免重复记账。