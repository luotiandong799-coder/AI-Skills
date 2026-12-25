# remote-desktop-access · 知识库镜像

> 本文件为 SKILL.md 中 `## rXXXX` 小节的镜像，供 `skill_gap_audit --kb-diff` 校验；SKILL.md 为准。

## r1346C-5 · 后台服务与桌面应用的生命周期要故意分离：别用"挂回父进程"或"扩大树杀"来修（来源：GitHub `NousResearch/hermes-agent`·`gateway/AGENTS.md`，SHA `e131239b9e9a8f43242c2375aa095f4b4b9f37b5`，2026-12-15 r1346C 经 GitHub MCP 实拉全文；逐串命中 `hermes serve (control plane, desktop-spawned child) dies with the app — by design` / `The messaging gateway (gateway run) SURVIVES the app: the serve backend's endpoints spawn it detached (start_new_session / DETACHED_PROCESS), so before-quit's SIGTERM never reaches it` / `The known breach is the Windows shim-unlock teardown (taskkill /T /F on venv-shim holders), which exists to let updates proceed` / `Do NOT "fix" gateway-dies-with-app by re-parenting the gateway under the backend, and do NOT "fix" update locks by widening the tree-kill`；全库 `start_new_session` 5（零散用法，无"生命周期故意分离"判据））

- **★"随 app 死"与"故意活着"要分开设计**：控制平面（由桌面应用拉起）随应用退出而退出；**消息网关这类长驻服务要 detached 启动**（新会话/独立进程组），应用退出时的 SIGTERM 就打不到它，机器人继续在线。
- **★不要用"挂回父进程"修"服务不该死"**：把长驻服务重新挂到会被杀的后端下面，等于把可用性交给窗口生命周期；也不要为了"让更新能过"就扩大树杀范围——那会连正在干活的子进程一起清掉。
- **★已知破口写成"有意的例外 + 替代修法"**：Windows 更新时解锁被占用的 venv（`taskkill /T /F`）是有意为之（让更新能进行），正确修法是"暂停更新/延后重启"，不是把树杀范围再放大。
- **★判据**：远程/后台场景"关掉窗口机器人就掉线" ⇒ 查启动方式（是否 detached），不查网络；"更新总失败" ⇒ 查锁持有者，不用更狠的杀。**提升层**：工具（进程生命周期）+ 工作流（长驻服务部署）。与 r1346B-3 分工：那条管一次终止的顺序，本条管**谁该被终止**。

## r1615C-3 · 手机/跨端操控 CLI 的凭据生命周期：0600 原子写、状态不吐 token、logout 不碰外部 auth 文件（来源：GitHub `qybaihe/skyphone` `SECURITY.md` SHA `9bb3c548526d6b2d96262ca731c1d270e153d5a2`，2026-12-26 r1615-C 经 GitHub MCP 实拉全文）

- **★凭据落盘与权限**：`skyphone login`（或 `--import-codex`）得到的 OAuth 凭据存 `~/.skyphone/auth.json`；Unix/macOS 原子写文件权限 `0600`、目录 `0700`；用 `--auth-file <path>` 或 `SKYPHONE_AUTH_FILE` 改路径时须给同等权限。
- **★状态脱敏、退出限域**：`skyphone login --status` 只显示 plan、expiry、凭据文件路径，**never prints raw access or refresh tokens**；`skyphone logout` 只删 `~/.skyphone/` 内受管凭据，**拒绝删除外部 `--auth-file` 路径**（如与 Codex 共用的 `~/.codex/auth.json`）；报 bug 时脱敏 token/cookie/email/屏幕，绝不贴 `auth.json` 或原始 token。
- **★默认只回环、推设备前校验**：浏览器 OAuth 回调 `localhost:1455`，可选本地 HTTP API `skyphone serve` 默认 `127.0.0.1:8787`；不要把无认证 API 暴露到不可信网络；首次使用下载 `scrcpy-server` v5.1 先做 SHA-256 校验，再推到设备。
- **★工具自己不做确认闸时的运营边界**：该工具**故意不加** confirmation prompts、app allowlists、rate limits——`if ADB (or WDA) can mirror a screen, the model can operate it`；只用于自有或获授权设备/账号，并保持 `Ctrl+C` / `skyphone stop --all` 随手可达。
- **判重**：`skyphone` / `auth-file` / `scrcpy-server` / `refuses to delete` / `never prints raw` 全库 0；与 `system/credential-scoping` 的泛凭据收窄重叠约 20%，独有增量是**logout 拒绝误删外部共享 auth 路径、`--status` 不吐原始 token、loopback 默认端口与推设备前 SHA-256、无确认工具的操作边界**。**提升层**：工具（凭据文件与状态脱敏）／工作流（手机控制安全操作）／可复用 Skill（CLI 凭据生命周期检查）。触发词：skyphone、auth-file、0600/0700、login --status、logout external auth、loopback 1455/8787、scrcpy-server SHA-256、stop --all。
