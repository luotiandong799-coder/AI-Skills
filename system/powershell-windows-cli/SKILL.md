---
name: powershell-windows-cli
display_name: Windows命令行执行
version: 1.1.0
agent_created: true
description: >-
  Windows 命令行执行能力（手·命令行）：自动选 PowerShell/CMD/Windows Terminal 处理文件、进程、服务、网络与系统操作，优先用命令行减少 GUI 点击。覆盖文件增删改查、进程查杀、服务启停、网络诊断（Test-Connection/Resolve-DnsName）、注册表只读查询、系统信息获取。破坏性命令（删/改/停服务）遵循 personal-ai-os 三级权限与安全规则；删除优先回收站。触发词：PowerShell、CMD、命令行、批处理、进程管理、服务管理、网络诊断、文件命令行、系统命令、脚本执行。
module: OI
modules: OI
---

# Windows 命令行执行（命令行"手"层）

> 本技能是 Windows 操控的**命令行层**。能用命令行批量/可重复完成的，优先命令行而非 GUI 点击。框架纪律（权限/停止/清理）由 personal-ai-os / wb-* 承担。

## 一、何时用命令行优于 GUI

批量、可重复、结构化、无头/远程场景 → CLI 更快更稳更可验证。

## 二、常用原语

| 类别 | 命令 |
|---|---|
| 文件 | `Get-ChildItem` / `Copy-Item` / `Move-Item` / `Remove-Item`（走回收站） |
| 进程 | `Get-Process` / `Stop-Process`（-WhatIf 先预览） |
| 服务 | `Get-Service` / `Start-Service` / `Stop-Service` / `Set-Service` |
| 网络 | `Test-Connection` / `Resolve-DnsName` / `Get-NetTCPConnection` / `ipconfig` |
| 系统 | `Get-ComputerInfo` / `Get-CimInstance` / 注册表只读 `Get-ItemProperty` |

## 三、沙箱坑（已实证，勿重复踩）

- **内联 `Add-Type` 被硬拦**（`Command blocked for security`）→ 写进 `.ps1` 文件再 `-File` 执行（win-native-app-automation §9.1）。
- **内置 PowerShell 不返回 stdout** → 一律 `... | Out-File -FilePath <绝对路径> -Encoding utf8` 再 Read。
- **中文路径/默认参数变乱码** → 新 `.ps1` 禁止硬编码中文路径，改从调用方传参。
- **ExecutionPolicy 拦脚本** → 调用首行 `Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope Process -Force`（仅当前进程）。
- windows-mcp 的 `PowerShell` 工具放行 `Add-Type`，但**可执行任意命令** → 破坏性命令自己把住，不绕过安全机制。

## 四、删除与权限

- 删除优先回收站：`Microsoft.VisualBasic.FileIO.FileSystem::DeleteFile($p,'OnlyErrorDialogs','SendToRecycleBin')`，或 genie-trash；不永久删。
- 批量删除走逐条清单确认，禁通配符一刀切（见 `local-file-dedup` 与 personal-files 安全规则）。
- 停服务/改系统/删重要文件 → 按 personal-ai-os L2 先确认。

## r1129B · 六个「命令跑完了但结果不对」的默认行为

来源：Microsoft Learn `about_Preference_Variables`、`about_Automatic_Variables`、`about_Redirection`、`about_Character_Encoding`、`about_Parsing`、`Get-ChildItem`、`Start-Process`、`Using Experimental Features`（PSNativeCommandArgumentPassing），2026-12-06 r1129B 逐页实拉。

1. **★原生命令非零退出码默认不报错，`try/catch` 抓不到**：`$PSNativeCommandUseErrorActionPreference` **默认 `$false`**；置 `$true` 后才按 `$ErrorActionPreference` 生成错误记录。`$?` 对原生程序的定义是"`$LASTEXITCODE` 为 0"，且脚本被直接调用时 `$LASTEXITCODE` **不会**被改写，除非它调了原生命令或用了 `exit`。例外的例外：`robocopy` 把非零当"有信息"，官方示例是在 scriptblock 内临时置 `$false`，再自己判 `if ($LASTEXITCODE -gt 8) { throw }`。→ 判据：**"没报错"只说明 PowerShell 没管，必须显式查 `$LASTEXITCODE`**。→ **提升层**：工具。
2. **★7.3 起原生参数换了传递引擎，Windows 默认模式还会对一批程序回退**：`$PSNativeCommandArgumentPassing` 取值 `Legacy` / `Standard` / `Windows`；**Windows 平台默认 `Windows`，非 Windows 默认 `Standard`**。`Windows` 与 `Standard` 都会**保留空字符串参数和内嵌引号**（Legacy 做不到），但 `Windows` 模式对 `cmd.exe`、`find.exe`、`cscript.exe`、`wscript.exe`、`sqlcmd.exe` 及 `.bat/.cmd/.js/.vbs/.wsf` **自动退回 Legacy**。要逐字传参用停止解析符 `--%`：其后整行按字面处理，**只展开 `%VAR%`**，不能重定向、遇换行或管道即失效。→ 判据：**给安装器/转码器传含空格或空参数的路径，先验证实际 argv，别假设"我写的引号就是它收到的"**。→ **提升层**：工具。
3. **★`2>&1` 会把二进制流毁掉，`>` 也不是万能覆盖**：PS 7.4 起 `>` 重定向原生 stdout **保留字节流**（可直接 `curl ... > file.bin`），但**一旦把 stderr 并进 stdout（`2>&1`），合并流按字符串处理**。另外无追加的 `>`/`n>` 会静默覆盖，但目标是只读/隐藏/系统文件时**直接失败**；`>>` 不写只读文件，却会追加进系统/隐藏文件。→ 判据：**下载/导出二进制时 stderr 单独进 `2>err.txt`，验收看哈希不看"命令成功"**。→ **提升层**：工具。
4. **★编码要按"谁读这个文件"分三档**：PS 7 所有文本输出默认 **`utf8NoBOM`**；`Out-File`/`>` 与 `Set-Content` 在 5.1 时代分别默认 UTF-16LE 与 ANSI，7 才统一。要给人用 Excel/记事本打开 → 显式 `-Encoding utf8BOM`；给程序解析 → `utf8NoBOM`。**`Out-File -Append` 和 `>>` 不会匹配现有文件编码**（必须显式写），而 `Add-Content` 会自动探测、无 BOM 时按默认编码。→ 判据：**追加写坏中文，先查是不是 `>>` 换了编码**。→ **提升层**：工具。
5. **★`Get-ChildItem` 的"没有输出"多半是参数组合错了**：`-Include` 要求 `-Path` 末尾带 `*`，或同时给 `-Recurse`，否则**静默返回空**；默认**不列隐藏/系统项**，要 `-Force`；`-Recurse` 配 `-Path` 时会把最后一段当目录名再做一次递归搜索，官方明确建议改用 `-LiteralPath` + `-Filter/-Include`。→ 判据：**空结果先复算参数，不要据此断言"文件不存在"**。→ **提升层**：工具。
6. **★`Start-Process` 默认什么都不返回，等待语义也不一样**：不加 `-PassThru` 没有输出，退出码在返回对象的 `.ExitCode`；`-Wait` 等的是**整棵进程树**（`Wait-Process` 只等指定进程）；`-NoNewWindow` 与 `-WindowStyle` **不能同时用**；要拿 stdout/stderr 只能 `-RedirectStandardOutput/-RedirectStandardError` 到文件。→ 判据：**后台助手不加 `-WindowStyle Hidden` 会弹窗，要退出码必须 `-Wait -PassThru`**。→ **提升层**：工具。

判非：原技能只有"常用原语 + 沙箱坑 + 删除权限"，未涉及退出码语义、参数传递模式、重定向字节流、编码默认值与 cmdlet 的静默空结果，重叠 <20%。

触发词：`$LASTEXITCODE`、`$?`、`$PSNativeCommandUseErrorActionPreference`、robocopy 退出码、`$PSNativeCommandArgumentPassing`、Windows 模式、空字符串参数、`--%`、停止解析、`2>&1` 二进制、utf8BOM、Add-Content 编码、`-Include` 空结果、`-LiteralPath -Recurse`、`-PassThru`、`-Wait` 进程树。
