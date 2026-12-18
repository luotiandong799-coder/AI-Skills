# PowerShell / Windows CLI 知识库

本文件是 `system/powershell-windows-cli/SKILL.md` 的知识库镜像，记录已核验的判据与来源。

## r1407B-3 · Windows 上 `--command` 走 `cmd.exe` 语法：从 Linux 迁来的作业会 `spawn sh ENOENT`（2026-12-17 r1407B 实拉 `automation/cron-jobs/payloads.md` 56,503 B）

- **★命令串解释器由平台决定**：Linux/macOS 存 `["sh","-lc",cmd]`，Windows 存 `["cmd.exe","/d","/s","/c",cmd]` → Windows 作业要写 cmd 语法（`%VAR%` 不是 `$env:VAR`）；要跑 PowerShell 得显式 `powershell -NoProfile -Command "..."`。
- **★旧作业不自动迁移**：Windows 网关上存 `sh -lc` 会 `spawn sh ENOENT`（解释器不存在，不是命令写错），需 `edit <job-id> --command <shell>` 重存。
- **★免 shell 解析用 argv**：`--command-argv '["node","scripts/report.mjs"]'` 按数组原样传参。
- **★`--command-env` 编辑整体替换**：只给要改的变量 = 其余全删；CLI 在 stderr 只报被丢弃的键名（从不回显值），存储读不出时该警告是 best effort。
- **判重**：`spawn sh ENOENT`、`command-env replaces` 全库 0 命中；与本技能既有 PowerShell 原语条目（退出码、参数传递、重定向、编码）重叠 <20%。
- **提升层**：工具（跨平台命令契约）／工作流（迁移作业排查顺序）。
## r1417C-1 · 执行策略挡住 npm 的 .ps1 shim 时，不动策略、改调同目录的 .cmd（来源：https://docs.openclaw.ai/platforms/windows.md，34,257B，2026-12-18 r1417C 实拉；逐串命中 `resolves a bare openclaw command to npm's openclaw.ps1 shim` / `Leave the execution policy unchanged` / `The install also includes openclaw.cmd in that same directory`；全库 `openclaw.ps1` 0）
- **★故障形态**：执行策略为 Restricted 的 Windows PowerShell 会把裸命令 `openclaw` 解析到 npm 的 `openclaw.ps1` shim，在真正启动前就被拦。
- **★正解是换入口，不是改策略**：原文明写"保持执行策略不变"，同一 npm 前缀目录里另有 `openclaw.cmd`，直接调它即可。
- **★可复用两行定位法**：先用 `(Get-Command openclaw.ps1).Source` 拿到 shim 的真实路径，再 `Join-Path (Split-Path $shim) "openclaw.cmd"` 调兄弟文件——这样不必知道 npm 前缀落在哪。
- **★别把 `%USERPROFILE%\.openclaw\bin\openclaw.cmd` 当成同一个东西**：那是桌面应用启动器，npm 全局 shim 在 npm 前缀目录下。
- **判据**：报"命令被策略拦截/无法加载脚本"时，先判断是解析到了 `.ps1`；能用 `.cmd` 解决就不要动执行策略（改策略会影响全机）。
- **与既有条分工**：既有条讲 PowerShell 参数与编码；本条讲**入口解析被策略拦截时的最小改法**，重叠约 15%。
- **提升层**：工具（Windows 命令入口选择）。
- 触发词：无法加载脚本、执行策略、Restricted、openclaw.ps1、openclaw.cmd、npm 全局 shim。

## r1417C-2 · 计划任务三类故障要分开查：被禁用、启动即退、以及"成功退出码≠健康"（来源：https://docs.openclaw.ai/platforms/windows.md，34,257B，2026-12-18 r1417C 实拉；逐串命中 `A disabled task cannot start automatically after login or reboot until it is re-enabled` / `a foreign or unverifiable task is left unchanged with an explanation` / `record the child exit code, signal, and the last 8,192 characters of stderr` / `A successful task result alone does not prove the Gateway is healthy` / `Do not rely on it to restart a Gateway that launches successfully and then exits with an error, such as an occupied port`；全库 `RestartOnFailure` 0）
- **★第一类：注册了但 DISABLED**。`status` 与 doctor 会指出状态并给恢复命令；**被禁用的任务在重新启用前不会随登录/重启自启**。恢复前会校验启动器与任务所有权，**外来或无法校验的任务保持原样并给出说明**——不要"修好"一个不属于自己的任务。
- **★第二类：启动成功但随即退出**。看 `gateway/task-supervisor` 日志：子进程退出码、信号、**最后 8,192 字符 stderr**（含网关日志尚未启动前的失败）；**子进程 stdout 被丢弃**，别去 stdout 找原因。干净停止退出码是 0，失败是非零。
- **★别指望 RestartOnFailure 兜底**：它处理的是"启动条件/启动动作失败"，**管不了"启动成功后又因端口占用等原因报错退出"**——这类必须先修日志里的原因再手动起。
- **★成功退出码只是"任务跑过"，不是"服务健康"**：要另做健康检查（状态查询/端口/日志）。
- **判据**：服务没起来时按"禁用→启动即退→健康"三问逐层查，不要一上来就重建任务。
- **与既有条分工**：B-1/B-3 讲进程与 durable 生命周期；本条讲**Windows 计划任务这一层的分诊**，重叠约 15%。
- **提升层**：工具（Windows 服务托管）／工作流（分诊顺序）。
- 触发词：计划任务不启动、Scheduled Task disabled、启动即退出、task-supervisor、退出码 0 但服务不在。

