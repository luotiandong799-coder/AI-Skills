---
name: remote-desktop-access
display_name: 远程接入与跨端控制选型
version: 1.1.1
agent_created: true
description: 对 CrossDesk/RustDesk/ToDesk/向日葵等远程桌面做角色端不对称、链路、临时密码与数据主权选型决策。适用：远程控制/协助/无人值守/自托管中继选型。不适用：纯 SSH 命令行运维（转 remote-exec-world）或纯局域网文件共享。
module: OI
modules: OI
---

# 远程接入与跨端控制选型

> 只做**选型与边界判定**，不实现远程协议。2026-12-12 以 CrossDesk（kunkundi/crossdesk，GPL-3.0-only）为一手样本实拉 README 校准，矩阵与判据对同类软件（RustDesk / ToDesk / 向日葵）通用。

## 一、铁律：角色能力按"端"分开记，不按"软件"记

同一个软件在不同端上角色完全不同，别用一个"支持跨平台"概括：

| 端 | 控制（看+操作别人） | 被控（别人连我） |
|---|---|---|
| Windows / macOS / Linux 桌面 | ✅ | ✅ |
| 浏览器 Web Client | ✅ | ❌ 免安装，但不被控 |
| 终端 CLI | ✅（默认只读） | ❌ |
| MCP（给 AI Agent 用） | ✅ | ❌ |
| iOS / Android | ✅ | ❌ 手机平板不能当主机 |
| HarmonyOS PC | ✅ | ✅（开发中） |

- **判据**："手机上装个 App 就能被远程帮忙" → 错，手机只能当控制端；只有桌面端（+ 无人值守服务）能当被控。
- **判据**："浏览器打开就能用" → 只对"我是控制方"成立；被控端必须常驻运行且已登录/已连上信令。
- **提升层**：工具（能力矩阵按端与角色拆开，不按品牌打包）。

## 二、Web / CLI / MCP 是桌面端的严格子集，"能用"≠"等价"

以 CrossDesk 一手声明为样本，子集缺口集中在四类：**连接方式、媒体、文件、输入**。

- 浏览器端：只能按**设备 ID** 连接，IP 直连要桌面端或原生移动端；编码能力取决于浏览器是否支持主机选定的编码（H.265/AV1，回退 H.264）。
- CLI：不支持 IP 直连、音频、文件传输、剪贴板同步；启用"仅可信设备"的主机直接连不上；连接默认**只读静默**，要按键才开输入。
- MCP：`development` 阶段，最多 8 路并发设备会话；窗口/无障碍类动作依赖远端平台与权限，部分工具要主机同步升级。
- **判据**："网页版能连上，所以功能都在" → 先列缺口再承诺；**"网页端失败＝服务坏了"** → 常是该端不支持，而非故障。
- **判据**：跨版本场景（主机新、控制端旧）先查兼容矩阵：可信设备限制会让旧客户端、CLI、MCP 全部连不上。
- **提升层**：工作流（承诺功能前先声明端与版本）。

## 三、连接模式是互斥开关，不是叠加功能

- "仅 ID 连接" / "仅 IP 直连" 保存即生效：**会断开现有同类会话并停止监听（或停止信令）**，不是"两种都留着"。
- 无人值守场景才需要"登录前可连"（Windows 服务 + 开机自启）；普通临时协助别开这条。
- **判据**："改个网络设置不影响正在跑的会话" → 会断；改模式前先确认没人在用。

## 四、临时授权要收口：临时密码 > 报固定密码

- 正规做法：主机生成**临时密码 + 有效期 + 连接次数上限**，发邀请给对方；到期或撤销只挡新连接，**已在跑的会话不掉**。
- 更强的收口是**可信设备**：除密码外还要求配对公钥，知道 ID+密码也连不上；信任**单向**，互控要双向各自添加。
- **判据**："把固定密码发过去让他连一下" → 换临时密码；**"删掉信任就断线了"** → 只有启用限制时移除信任才断该设备会话。
- **提升层**：工作流（一次授权＝一次密码，授权可过期可撤销）。

## 五、数据主权看链路，不看是否开源

画面与输入都走**信令 + 中继**：用官方公共服务＝流量过第三方；要自主可控必须**自建信令与 TURN**（两端都指向同一自建服务，且服务端版本要先于客户端升级）。

- **判据**："开源就等于数据不出门" → 开源只给可审计性；不出门取决于中继是否自建。
- **判据**：自建后"客户端先升级再升服务端" → 顺序反了，先升服务端。

## 六、Agent 远程操作的权限边界：能力给 Agent，凭据留人

CrossDesk MCP 的范式值得直接照搬：**锁屏可以，解锁要求密码在本地被控机输入**；连接前要人在本地面板选设备、并授予只读/控制级别。

- 分级授权：观看 / 控制 / 文件 / 剪贴板 / 音频分开给，不一键全开。
- **判据**：一个动作若**泄露一次就无法回滚**（解锁、支付、改密码、删库）→ 必须人来做，Agent 只做可逆动作。
- **判据**："Agent 能截图就说明权限够了" → 看得到 ≠ 有输入权；MCP 的 read-only 与控制是两档。
- **提升层**：模型/工作流（不可逆动作的属人原则）。

## 七、选型核查四键（一手，30 秒）

| 键 | 查哪 | 2026-12-12 CrossDesk 实测 |
|---|---|---|
| 许可证 | `LICENSE` / README 末节 | **GPL-3.0-only**（转述常误写成 LGPL-3.0；GPL 对闭源二次分发有传染性） |
| 活跃度 | stars / 最近 push / open issues | 13,535 star · push 2026-12-11 · 289 open issues（活跃但问题面不小） |
| 端与角色 | README 平台表 | 桌面=控制+被控；Web/CLI/MCP/手机=仅控制 |
| 可自托管 | 是否有 server 仓库与部署文档 | 有 `crossdesk-server` + `crossdesk-web-client`，支持自建信令/TURN |

- **判据**：许可证、Star、是否支持某功能 —— 一律回仓库读原文，**不看视频/图文转述**；转述给的是"当时的印象"，仓库给的是此刻的事实。

## 八、典型场景直接给结论

1. **帮亲友修电脑（我在外地）**：让对方装被控端 → 生成临时密码（限时限额）→ 我用浏览器连；不索要固定密码，不用完就撤销。
2. **手机/平板看家里电脑**：手机端只能当控制端；家里那台必须常驻被控端并保持在线。
3. **让 AI Agent 代操作远端**：优先只读观察起步，需要输入时再提权；解锁/登录这类凭据动作留给人。
4. **企业/敏感数据**：自建信令 + TURN，开可信设备限制，接受"旧端与 CLI 会被挡在门外"的代价。

## r1346C-5 · 后台服务与桌面应用的生命周期要故意分离：别用"挂回父进程"或"扩大树杀"来修（来源：GitHub `NousResearch/hermes-agent`·`gateway/AGENTS.md`，SHA `e131239b9e9a8f43242c2375aa095f4b4b9f37b5`，2026-12-15 r1346C 经 GitHub MCP 实拉全文；逐串命中 `hermes serve (control plane, desktop-spawned child) dies with the app — by design` / `The messaging gateway (gateway run) SURVIVES the app: the serve backend's endpoints spawn it detached (start_new_session / DETACHED_PROCESS), so before-quit's SIGTERM never reaches it` / `The known breach is the Windows shim-unlock teardown (taskkill /T /F on venv-shim holders), which exists to let updates proceed` / `Do NOT "fix" gateway-dies-with-app by re-parenting the gateway under the backend, and do NOT "fix" update locks by widening the tree-kill`；全库 `start_new_session` 5（零散用法，无"生命周期故意分离"判据））

- **★"随 app 死"与"故意活着"要分开设计**：控制平面（由桌面应用拉起）随应用退出而退出；**消息网关这类长驻服务要 detached 启动**（新会话/独立进程组），应用退出时的 SIGTERM 就打不到它，机器人继续在线。
- **★不要用"挂回父进程"修"服务不该死"**：把长驻服务重新挂到会被杀的后端下面，等于把可用性交给窗口生命周期；也不要为了"让更新能过"就扩大树杀范围——那会连正在干活的子进程一起清掉。
- **★已知破口写成"有意的例外 + 替代修法"**：Windows 更新时解锁被占用的 venv（`taskkill /T /F`）是有意为之（让更新能进行），正确修法是"暂停更新/延后重启"，不是把树杀范围再放大。
- **★判据**：远程/后台场景"关掉窗口机器人就掉线" ⇒ 查启动方式（是否 detached），不查网络；"更新总失败" ⇒ 查锁持有者，不用更狠的杀。**提升层**：工具（进程生命周期）+ 工作流（长驻服务部署）。与 r1346B-3 分工：那条管一次终止的顺序，本条管**谁该被终止**。

## r1615C-3 · 手机/跨端操控 CLI 的凭据生命周期：0600 原子写、状态不吐 token、logout 不碰外部 auth 文件

- **来源**：GitHub `qybaihe/skyphone` `SECURITY.md`（SHA `9bb3c548526d6b2d96262ca731c1d270e153d5a2`），2026-12-26 r1615-C 经 GitHub MCP 实拉全文。
- **★凭据落盘与权限**：`skyphone login`（或 `--import-codex`）得到的 OAuth 凭据存 `~/.skyphone/auth.json`；Unix/macOS 原子写文件权限 `0600`、目录 `0700`；用 `--auth-file <path>` 或 `SKYPHONE_AUTH_FILE` 改路径时须给同等权限。
- **★状态脱敏、退出限域**：`skyphone login --status` 只显示 plan、expiry、凭据文件路径，**never prints raw access or refresh tokens**；`skyphone logout` 只删 `~/.skyphone/` 内受管凭据，**拒绝删除外部 `--auth-file` 路径**（如与 Codex 共用的 `~/.codex/auth.json`）；报 bug 时脱敏 token/cookie/email/屏幕，绝不贴 `auth.json` 或原始 token。
- **★默认只回环、推设备前校验**：浏览器 OAuth 回调 `localhost:1455`，可选本地 HTTP API `skyphone serve` 默认 `127.0.0.1:8787`；不要把无认证 API 暴露到不可信网络；首次使用下载 `scrcpy-server` v5.1 先做 SHA-256 校验，再推到设备。
- **★工具自己不做确认闸时的运营边界**：该工具**故意不加** confirmation prompts、app allowlists、rate limits——`if ADB (or WDA) can mirror a screen, the model can operate it`；只用于自有或获授权设备/账号，并保持 `Ctrl+C` / `skyphone stop --all` 随手可达。
- **判据**：接管手机/远端设备的 CLI，先查五件事——凭据文件 0600/目录 0700、`--status` 是否吐原始 token、`logout` 是否会误删外部共享 auth 文件、回调/HTTP API 是否只绑 loopback、推设备的二进制是否先校验哈希；工具缺内置确认时，靠限定设备/账号授权与可达的急停开关兜底。**提升层**：工具（凭据文件与状态脱敏）／工作流（手机控制安全操作）／可复用 Skill（CLI 凭据生命周期检查）。触发词：skyphone、auth-file、0600/0700、login --status、logout external auth、loopback 1455/8787、scrcpy-server SHA-256、stop --all。
