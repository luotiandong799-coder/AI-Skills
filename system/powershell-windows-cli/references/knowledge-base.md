# PowerShell / Windows CLI 知识库

本文件是 `system/powershell-windows-cli/SKILL.md` 的知识库镜像，记录已核验的判据与来源。

## r1407B-3 · Windows 上 `--command` 走 `cmd.exe` 语法：从 Linux 迁来的作业会 `spawn sh ENOENT`（2026-12-17 r1407B 实拉 `automation/cron-jobs/payloads.md` 56,503 B）

- **★命令串解释器由平台决定**：Linux/macOS 存 `["sh","-lc",cmd]`，Windows 存 `["cmd.exe","/d","/s","/c",cmd]` → Windows 作业要写 cmd 语法（`%VAR%` 不是 `$env:VAR`）；要跑 PowerShell 得显式 `powershell -NoProfile -Command "..."`。
- **★旧作业不自动迁移**：Windows 网关上存 `sh -lc` 会 `spawn sh ENOENT`（解释器不存在，不是命令写错），需 `edit <job-id> --command <shell>` 重存。
- **★免 shell 解析用 argv**：`--command-argv '["node","scripts/report.mjs"]'` 按数组原样传参。
- **★`--command-env` 编辑整体替换**：只给要改的变量 = 其余全删；CLI 在 stderr 只报被丢弃的键名（从不回显值），存储读不出时该警告是 best effort。
- **判重**：`spawn sh ENOENT`、`command-env replaces` 全库 0 命中；与本技能既有 PowerShell 原语条目（退出码、参数传递、重定向、编码）重叠 <20%。
- **提升层**：工具（跨平台命令契约）／工作流（迁移作业排查顺序）。
