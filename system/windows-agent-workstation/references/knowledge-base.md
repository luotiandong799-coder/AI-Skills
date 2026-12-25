# windows-agent-workstation · 核查证据库

> 核查日期：2026-12-19（Asia/Shanghai）。所有链接均为当日实拉，未实拉的明确标「未核实」。

## 一、上游仓库全景（ziqingziqing/better-ai-windows）

- 地址：https://github.com/ziqingziqing/better-ai-windows
- 元数据：MIT，主语言 Python，创建于 2026-12-18T20:12:16Z；核查时 9 stars / 0 forks / 0 open issues；topics：agent-skills, ai-agent, claude-code, codex, cursor, everything, scoop, windows。
- 核查 HEAD：`1beeac44c5bc4c7179a859b71492558813792fe3`；此前提交：`4f8150bb`、`d97b5a18`、`ef0c5f63`（共 4 次 commit）。
- Issue #1：https://github.com/ziqingziqing/better-ai-windows/issues/1 （评论 id 7863930448）——提 4 个 bug：Everything.ini 覆盖写、快照文件被后写覆盖、回滚误删用户手工内容、doctor 误报；作者全部采纳并在 `1beeac4` 修复，自述 pytest 23/23 通过。

### 文件清单（大小 / blob sha 前 8 位）

| 文件 | 大小 | sha |
|---|---|---|
| README.md | 5797B | d92e2412 |
| README.en.md | 3669B | — |
| SKILL.md（根） | 5516B | 71a39bcc（与 `skills/better-ai-windows/SKILL.md` 同 sha） |
| bootstrap.ps1 | 3299B | 17449611 |
| scripts/doctor.py | 13129B | b5c86d40 |
| scripts/privacy-gate.py | 7629B | — |
| scripts/modules/01-cli-scoop.ps1 | 4054B | 2f50016b |
| scripts/modules/02-search-everything.ps1 | 10939B | 4094c801 |
| scripts/modules/03-os-unlock.ps1 | 16914B | 815e17fe |
| scripts/modules/04-mac-feel.ps1 | 3124B | 61ba0c25 |
| scripts/modules/05-zone-tree.py | 16586B | 7e043d12 |
| scripts/modules/06-privacy-safe.ps1 | 4265B | cb308ca0 |
| scripts/modules/07-agent-sync.py | 11240B | 3ce56c97 |
| templates/pwsh-utf8-profile.ps1 | — | 4fc05ba6 |
| templates/agent-snippet.md | — | 6a16e0bf |
| tests/ | test_agent_sync.py · test_doctor.py · test_privacy_gate.py · test_repo_integrity.py · test_zone_tree.py | — |
| .github/workflows/ci.yml | 787B | — |
| .claude-plugin/ · CONTRIBUTING.md · LICENSE · .gitignore | — | — |

### CI（.github/workflows/ci.yml）

`windows-latest` → `checkout@v4`（fetch-depth 0）→ `setup-python 3.12` → `pip install pytest` → `pytest tests -v` → `python scripts/privacy-gate.py --repo .` → `powershell -ExecutionPolicy Bypass -File .\bootstrap.ps1 -DoctorOnly`。

## 二、7 个模块实际行为（逐文件读出的要点）

- **01-cli-scoop.ps1**：默认 Scoop 目录 = 非 C 固定盘里剩余空间最大的盘 `\50_APPS\scoop`，否则 `%USERPROFILE%\scoop`；设 User 环境变量 `SCOOP`、`PYTHONUTF8=1`、`BAT_PAGING=never`、`GIT_PAGER=cat`、`PAGER=cat`；装 `main/ripgrep main/fd main/jq main/fzf main/bat main/7zip`；`scoop config aria2-enabled false`；加 `extras` bucket；写 `~/.better-ai-windows/config.json`。安装 Scoop 的方式：`Invoke-RestMethod -Uri 'https://get.scoop.sh' -OutFile $tmpInstaller` 后直接 `& $tmpInstaller`，**无哈希 / 签名校验**。
- **02-search-everything.ps1**：先找是否已有 Everything（进程 / 服务 `Everything (1.5a)`/`Everything` 的 ImagePath / 已知路径），有就复用，否则 `scoop install extras/everything main/everything-cli`；管理员可装 NTFS 服务，非管理员对 `%USERPROFILE%` + 非 C 盘做文件夹索引；Everything.ini 增量 upsert（`run_as_admin=0`、`allow_admin_options=0`、`auto_include_fixed_volumes`、`auto_include_removable_volumes=0` 等）；`-Autostart` 写 HKCU Run 值 `Everything_BetterAIWin`；`-Restore` 删除该值。
- **03-os-unlock.ps1**：改 PS 5.1 与 PS 7 两份 profile（`Documents\WindowsPowerShell` 与 `Documents\PowerShell`），模板设 Console Input/OutputEncoding、`$OutputEncoding`、PYTHONUTF8/BAT_PAGING/GIT_PAGER/PAGER，把 `$env:SCOOP\shims` 前置进 PATH，带 `# BEGIN/END:better-ai-windows` 标记 + 备份 + `-Rollback`；生成 `%USERPROFILE%\.better-ai-windows\run-admin-unlock.ps1`：写 `AppModelUnlock\AllowDevelopmentWithoutDevLicense=1`、`FileSystem\LongPathsEnabled=1`，可选 `-IncludePrivacyHklm` 加 `AllowTelemetry=0`、`DoNotShowFeedbackNotifications=1`、禁用 DiagTrack/dmwappushservice/lfsvc 三服务、禁用 8 个计划任务；增量合并 `admin-snapshot.json` 保留最早基线；支持 `-Restore`。
- **04-mac-feel.ps1**：`scoop install extras/quicklook`；`winget install --id Microsoft.PowerToys --scope user --silent --accept-package-agreements --accept-source-agreements --disable-interactivity`；`-AutostartQuickLook` 写 HKCU Run `QuickLook_BetterAIWin`。
- **05-zone-tree.py**：7 区编号目录 `00_INBOX / 10_AI_ZONES / 20_PROJECTS / 30_MEDIA / 50_APPS / 60_GAMES / 90_ARCHIVE`；`init --mode register-only`（零搬迁）或 `scaffold`（建空目录）；单 C 盘根 `%USERPROFILE%\AIWorkspace`，多盘取首个非 C 盘为 hot、次个为 cold；写 `asset-tree.json`、`ROOT_MAP.md`、`_ZONE.md`；config 存 root_map / manifest_path / hot_root / cold_root；命令 `init/tree/find/cards/audit`；`--install-shim` 写 `zone.cmd`（含 `chcp 65001`）。
- **06-privacy-safe.ps1**：HKCU 8 个键（AdvertisingInfo\Enabled=0；ContentDeliveryManager 三个 Suggest/Subscribed 值=0；Privacy\TailoredExperiencesWithDiagnosticDataEnabled=0；InputPersonalization 两个 Restrict=1、TrainedDataStore\HarvestContacts=0）+ 禁用 SoftLandingDeferralTask；写 `snapshot-HKRestore`；脚本注释红线：不碰防火墙/网卡/代理VPN/剪贴板历史/RDP/GPU外设服务。
- **07-agent-sync.py**：标记块 `<!-- BEGIN:better-ai-windows -->` / `<!-- END:better-ai-windows -->`；自动检测 claude / gemini / codex / dsh（目录或规则文件存在），cursor 需 `--workspace <path>` 且有 `.cursor`；支持 `--custom-file <path>`、`--exclude`；`sync` 写备份 + manifest；`rollback` 默认只剥离标记块（用户后续手写内容保留，文件原本不存在且清空才删），`--hard-restore` 回滚 `.bak`。
- **doctor.py**：只读体检；读注册表 dev_mode / long_paths / ACP；`os_flags` 含 `python_utf8`、`real_python`（排除 `\microsoft\windowsapps\python` stub）；`drives`；`cli_status` 的 `GOLDEN_CLIS` = `scoop, es, rg, fd, jq, fzf, bat, 7z, uv, gh, pwsh, git, zone`（13 项）；`apps` 查 everything / quicklook / powertoys（uninstall 注册表 + Scoop 目录）；`probe_everything_ipc` 调 `es -get-result-count`（2 秒超时，三态 missing / ipc_not_ready / ready）；`agents` 查 `~/.claude` `~/.gemini` `~/.codex` `~/.cursor` `~/.dsh`；`zones` configured；`--save-before/--save-after` 快照；`--report` 生成 9 行前后对比 Markdown。
- **templates/agent-snippet.md**：注入内容含 root_map、CLIs、scoop_dir、OS Guarantees 五点。

### 根 SKILL.md 的 6 步流程（原文口径）

Step 0 `bootstrap.ps1 -DoctorOnly` → Step 1 `doctor.py --save-before` → Step 2 问偏好（模块 / 目标盘 / zone 模式）→ Step 3 `-DryRun` 后执行 01–06 → Step 4 `07-agent-sync.py sync` → Step 5 `doctor.py --save-after --report ...`。硬规则：先只读体检再问一句偏好才改系统；不碰防火墙/网卡/驱动/VPN/RDP/剪贴板历史/GPU；不绕 UAC；不覆盖用户配置；单 C 盘不在 `C:\` 根建目录。

## 三、官方文档证据（Microsoft Learn / 项目官方，2026-12-19 实拉）

| 主题 | 来源 URL | 关键结论 |
|---|---|---|
| Dev Drive | https://learn.microsoft.com/en-us/windows/dev-drive/ | 基于 ReFS；Win11 build 10.0.22621.2338+；推荐 16GB 内存（最低 8GB）；卷 ≥50GB 空闲；所有 SKU；需本地管理员；已有卷不能转换，只能新建/格式化时指定；CLI：`Format D: /DevDrv /Q` 或 `Format-Volume -DriveLetter D -DevDrive`；Defender performance mode 在 Dev Drive 默认开启，官方称「比文件夹排除安全得多」；包缓存环境变量示例 `npm_config_cache / NUGET_PACKAGES / VCPKG_DEFAULT_BINARY_CACHE / PIP_CACHE_DIR / CARGO_HOME / MAVEN_OPTS / GRADLE_USER_HOME`；警告移除杀软过滤器是安全风险 |
| Dev Drive Defender 性能模式 | https://learn.microsoft.com/lb-lu/defender-endpoint/microsoft-defender-endpoint-antivirus-performance-mode （2026-09-16） | 仅 Win11、仅 Dev Drive；实时保护必须开启；创建 Dev Drive 默认授予信任 → 异步性能模式（文件关闭后再扫）；比文件夹排除安全得多；不解决 Defender 自身高 CPU/内存占用 |
| WSL 安装 | https://learn.microsoft.com/en-us/windows/wsl/install | Win10 2004+（build 19041+）或 Win11；管理员 `wsl --install`（启用功能 + 装 Ubuntu，需重启）；`wsl --install -d <Distro>`、`wsl --list --online`、`wsl --set-default-version <1\|2>`、`wsl --set-version`；推荐 Windows Terminal；离线安装用 github.com/microsoft/WSL releases 的 MSI + `dism.exe /online /enable-feature /featurename:VirtualMachinePlatform /all /norestart` |
| WinGet Configuration | https://learn.microsoft.com/en-us/windows/package-manager/configuration/ | YAML 声明期望状态（软件版本/包/工具/依赖/设置），底层 PowerShell DSC，`winget configure`，需 WinGet v1.6.2631+；断言 + 依赖、可无人值守可重复；示例 https://aka.ms/dsc.yaml ；GPO `EnableWindowsPackageManagerConfiguration` 可禁用 |
| 执行策略 | https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_execution_policies | Windows 客户端所有 scope 为 Undefined 时有效策略 = `Restricted`；`Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser` 存到用户 `powershell.config.json`；优先级 Process > CurrentUser > LocalMachine；下载文件带 MOTW 需 `Unblock-File`（`Invoke-RestMethod` 不写 MOTW）；执行策略不是安全边界 |
| Claude Code Windows | https://code.claude.com/docs/en/setup | Windows 10 1809+ / Server 2019+；原生 Windows 推荐装 Git for Windows（可选，供 Bash 工具），找不到可设 `CLAUDE_CODE_GIT_BASH_PATH=C:\Program Files\Git\bin\bash.exe`；`winget install Anthropic.ClaudeCode`；`claude doctor` 只读诊断；**原生 Windows 不支持 sandboxing，WSL 2 支持（WSL 1 不支持）**；`wsl --install` |
| Everything CLI（ES） | https://www.voidtools.com/support/everything/command_line_interface/ | ES 要求 Everything 已安装并运行；`-instance <name>`；`-get-result-count`；`-timeout <ms>`；`-argv` 适配 PowerShell 7.3+；退出码 8 = Everything IPC window not found；`-journal` 等多项标注 Requires Everything 1.5；下载来自 github.com/voidtools/es |
| PowerToys 安装 | https://learn.microsoft.com/en-us/windows/powertoys/install ；https://github.com/microsoft/PowerToys | `winget install --id Microsoft.PowerToys --source winget`；**用户级安装器为默认（user scope）**，`--scope machine` 为全机；支持 `winget configure`（DSC）；`/quiet /silent /passive /layout /log` 参数 |

## 四、次级来源（证据等级低于官方，已在技能里标注）

| 结论 | 来源 | 等级说明 |
|---|---|---|
| Git for Windows 长路径需 `git config --global core.longpaths true`（或 `--system`），并配合系统 `LongPathsEnabled=1` | Microsoft Q&A https://learn.microsoft.com/en-us/answers/questions/3209806/how-to-extend-file-path-characters-maximum-limit-m ；ShardingSphere FAQ；多篇社区文档 | 次级来源；git-scm 官方 git-config 页面本次抓取未翻到 core.longpaths 词条（页面截断），标「社区/微软问答口径」 |
| cmd 旧控制台 UTF-8 需 `chcp 65001`；PS 5.1 还要设 `[Console]::OutputEncoding` 与 `$OutputEncoding`；Windows Terminal 默认 UTF-8；系统级 ACP 改 65001 属 beta 可能破坏旧程序 | rakudo Windows README、社区文档多篇 | 社区来源；未在微软官方页逐字核 |
| `git config --global core.quotepath false` 让中文文件名不转义 | Git 社区通行做法 | 工程实践口径（本次未在官方页逐字核） |
| `wsl --status` 退出码可用于判断 WSL 是否就绪 | 经验做法，脚本里按启发式使用（非 0 只给 WARN） | 未在官方页逐字核；脚本里失败只提示不结案 |

## 五、相关 GitHub 项目（2026-12-19 经 GitHub 工具实拉）

| 仓库 | 元数据 | 自述能力 | 我们的判断 |
|---|---|---|---|
| `xgbtxy/ap`（Agent Primitives） | Rust，16★，2026-11-15 建，最新 v3.1.0 | `ap exec / sieve / orient / compat / atlas / undo / mod / gain / mcp`；示例把 2641 字节日志压到 655 字节（75.2%）；demo 用 cp1252 复现中文输出失败、`ap exec` 通过；宣称 15 项对比任务中位耗时降 15.8%（旧版本） | 自述数字未独立复现，当候选工具；核心思路「包装命令 + 统一输出编码 + 压缩输出省 token」可借鉴 |
| `20000419/fauxnix` | TypeScript，792★，2026-08-16 建 | 确定性 bash→PowerShell 翻译，无需 VM / WSL；MCP server + CLI；处理 UTF-8 / GBK | 让只会写 bash 的 Agent 直跑 Windows；与 WSL2 是二选一取舍（要沙箱选 WSL2） |
| `ChrisTitusTech/winutil` | PowerShell，68,249★ | Windows 工具 / 去臃肿 / tweaks 合集 | 社区脚本，只用来看单项 tweak，不整包照跑 |
| `lubasinkal/dev-setup` | 5★ | 单脚本 Scoop + winget 装 WezTerm / Starship / Neovim | 仅记录，未纳入 |

微软官方主体项目（PowerToys / WSL / winget-cli / Windows Terminal 等）未逐个用 search_repositories 拉 star 数，仅在官方文档里确认功能与安装方式（未核实的 star 数不写）。

## 六、查缺补漏清单（完整版）

| # | 缺口 | 证据等级 | 补法 |
|---|---|---|---|
| 1 | 未设执行策略，Agent 直跑 `.ps1` 被默认 Restricted 拦 | 官方 | `Set-ExecutionPolicy RemoteSigned -Scope CurrentUser` |
| 2 | 未设 `git core.longpaths`（LongPathsEnabled 只是系统开关） | 次级 | `git config --global core.longpaths true` |
| 3 | doctor 13 项里 `uv / gh / pwsh / git` 无模块安装（`zone` 由 05 shim 提供） | 代码级 | winget 补装，包 ID 以 `winget search` 当场核对 |
| 4 | 只覆盖 PowerShell，cmd / Git Bash UTF-8 没管 | 社区 | cmd `chcp 65001` 或 Windows Terminal；不改系统 ACP |
| 5 | 没有 WSL2（Claude Code 官方：原生 Windows 不支持 sandboxing，WSL2 支持） | 官方 | 管理员 `wsl --install` |
| 6 | 没有 Dev Drive（ReFS + Defender performance mode，官方称比文件夹排除安全） | 官方 | Win11 22621.2338+、≥50GB 空闲：`Format-Volume -DriveLetter <盘> -DevDrive`；缓存 env 指过去 |
| 7 | 「通吃七家」仅自动检测 claude/gemini/codex/dsh + Cursor（需 `--workspace`）；Windsurf/Cline/Antigravity 不在自动检测 | 代码级 | `--custom-file <path>` 手传 |
| 8 | doctor 不查执行策略 / git 配置 / WSL / Dev Drive / python stub / profile 标记 | 代码级 | 本技能 `scripts/gapcheck.ps1` 补查（只读） |
| 9 | 无声明式可重复配置（只有幂等 ps1） | 官方 | `winget configure <file.yaml>`（WinGet ≥1.6.2631） |
| 10 | Scoop 包无卸载清单，只有 03/05/06/07 有回滚 | 代码级 | 改动前 `scoop export` 存快照，回退按清单 `scoop uninstall` |
| 11 | 06「隐私」范围很小（3 服务 + 8 计划任务 + HKCU 8 键），不是去臃肿 | 代码级 | 不夸大；真要精简看 winutil 单项 |

## 七、补齐命令速查（用户确认后执行）

```powershell
# 1) 执行策略（用户级，可逆）
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# 2) Git 长路径 + 中文文件名可读
git config --global core.longpaths true
git config --global core.quotepath false

# 3) 缺的 CLI（包 ID 以 winget search 当场核对）
winget search Microsoft.PowerShell
winget search GitHub.cli
winget search astral-sh.uv

# 4) WSL2（管理员 PowerShell，需重启）
wsl --install
wsl --list --online

# 5) Dev Drive（Win11，管理员；仅新建卷，不能转换已有分区）
Get-Volume | Where-Object FileSystemType -eq 'ReFS'
Format-Volume -DriveLetter D -DevDrive

# 6) 包缓存指到 Dev Drive（用户环境变量示例，按实际盘符改）
[Environment]::SetEnvironmentVariable('PIP_CACHE_DIR',  'D:\caches\pip',    'User')
[Environment]::SetEnvironmentVariable('npm_config_cache','D:\caches\npm',    'User')
[Environment]::SetEnvironmentVariable('CARGO_HOME',      'D:\caches\cargo',  'User')
[Environment]::SetEnvironmentVariable('NUGET_PACKAGES',  'D:\caches\nuget',  'User')

# 7) 本技能只读体检
powershell -ExecutionPolicy Bypass -File scripts/gapcheck.ps1
powershell -ExecutionPolicy Bypass -File scripts/gapcheck.ps1 -Json
```

## 八、未核实 / 边界声明

- 上游自述「pytest 23/23 通过」「doctor 前后对比」——**未在本机实际跑上游脚本**，为作者 Issue 评论口径。
- `xgbtxy/ap` 的压缩比、耗时下降百分比均为**作者示例**，未独立复现。
- git `core.longpaths`、`chcp 65001`、`core.quotepath` 为次级 / 社区来源，签发时已注明等级。
- 各 CLI 的 winget 包 ID 未逐一实拉 manifest，技能里要求「以 `winget search` 当场核对为准」。
- 本文档里的微软文档均于 2026-12-19 实拉；页面更新后以最新官方页为准。
## r1551A-2 · 常驻 Agent 进程的健康分诊：内存压力三种原因各修各的，SIGABRT 不是 OOM（来源：docs.openclaw.ai `gateway/troubleshooting/gateway-service-and-process`，12,462 B，2026-12-23 r1551A 一手实拉；逐串命中 `memory pressure: level=critical` / `heap_threshold` / `rss_growth` / `rss_threshold` / `These warnings do not restart the Gateway or save a bundle` / `malloc(): invalid next->prev_inuse (unsorted)` / `status=6/ABRT` means memory corruption in native code. It is not an out-of-memory kill` / `Core files contain process memory, including credentials and messages. Keep them private` / `Processes started by the Gateway also inherit NODE_OPTIONS` / `MALLOC_ARENA_MAX=2`）
- **★先分死法再修**：`memory pressure: level=critical` 的 `reason` 决定动作——`heap_threshold`（JS 堆快满：少并发、缩会话）、`rss_growth`（持续增长：查大导入、超大工具输出、重复重试、排队任务）、`rss_threshold`（整机不够）。**这类告警自己不会重启进程、也不会自动存诊断包**，事后必须手动导一次。
- **★`status=6/ABRT` + `malloc(): invalid next->prev_inuse` 是原生内存损坏，不是 OOM**。OOM 杀进程给的是退出码/信号另一套证据；把 ABRT 当 OOM 去加内存只会重复崩。要查就得**在下次崩之前**把 core dump 打开，崩后用同一份 Node 二进制 `thread apply all bt`。
- **★core 文件是凭据泄漏源**：进程内存含 token 与消息正文，core 必须放私有目录（0700），分享前删私密数据；`kernel.core_pattern` 是**全机生效**，改完要恢复。
- **★堆上限要在启动那一刻给**：`NODE_OPTIONS=--max-old-space-size=...` 必须写在启动命令/服务环境里，**写进应用配置或 `.env` 对前台进程无效**（Node 已启动完）；Gateway 拉起的子进程会继承该变量。Linux glibc 下用 `MALLOC_ARENA_MAX=2` 抑制多 arena 造成的 RSS 抬高。
- **判据**：先看 `reason` 归类 → 再决定"减负载 / 查泄漏 / 加机器" → 复现前先备好 core 与诊断包，别等崩了再补。
- **提升层**：工具（reason 字段、heap profile、core dump）／工作流（告警→归类→复现准备→复现后取证）／可复用 Skill（"崩溃类型先于修法"的分诊表）。

## r1551B-1 · Windows 侧"开机就起"要过三道门：计划任务提权、WSL 保活、端口转发会随 IP 失效（来源：docs.openclaw.ai `platforms/windows`，16,050 B，2026-12-23 r1551B 一手实拉；逐串命中 `Boot start needs elevation` / `It can start before login without a stored password, but then has no Windows network credentials or access to encrypted files` / `Use dbus-launch true, not /bin/true` / `stops the distro 15-20 seconds after the last client exits` / `Use /ru "$env:USERNAME", not /ru SYSTEM, which cannot see per-user distros` / `sudo loginctl enable-linger "$(whoami)"` / `Run this again if the WSL IP changes after a restart` / `Use listenaddress=127.0.0.1 for local-only access`）
- **★开机启动=三条独立前提**：①计划任务要在**提权终端**下以目标服务用户安装，否则只在你登录后才起；②无密码任务能开机起，但**拿不到 Windows 网络凭据、开不了加密文件**——需要这些就必须改成带密码任务；③重装会保留该任务的账户与设置。
- **★WSL 里的服务要"linger + 活着的进程"**：`loginctl enable-linger` 让用户级 systemd 常驻，但 WSL 2.6.1.0+ 会在**最后一个客户端退出 15–20 秒后关掉发行版**，所以开机项要写成 `wsl.exe -d <发行版> --exec dbus-launch true`（`/bin/true` 无效），且 `/ru` 必须是当前用户——`SYSTEM` 看不见 per-user 发行版。
- **★把 WSL 服务暴露到局域网：转发会过期**：用 `wsl -d <发行版> -- hostname -I` 取当前 IP 再 `netsh interface portproxy add v4tov4`，**重启后 IP 变了必须重加**；只给本机用就 `listenaddress=127.0.0.1`；远端节点要的是可达地址，不能填 `127.0.0.1`。
- **★停与改的入口别混**：停服务用 `schtasks /end /tn "<任务名>"` 或 `Stop-ScheduledTask`；端口或安装位置变了用 `gateway install --force --port <n>`；改启动脚本时**一条命令行、字面量取值**，重定向要整体加引号，报错会按行号指出被拒的那一行。
- **★"拒绝访问/超时"不等于任务不存在**：先修任务计划程序权限再重试；更新若读不到任务会**跳过自动重启**，此时自己去 `status --deep` 后手动起。
- **提升层**：工具（schtasks/portproxy/wsl 命令面）／工作流（开机链路三段验收）／可复用 Skill（"开机起不来先分是提权、保活还是地址"）。

## r1552A-2 · 远端写 agent 引导文件必须先挂"前置栅栏"：三选一、互斥、冲突是结构化错误且重试前必须重读（来源：docs.openclaw.ai `gateway/protocol/rpc-talk-config-and-agents.md`，32,727 B，2026-12-23 r1552A 一手实拉；逐串命中 `Without a precondition, set overwrites the file` / `The file still does not exist. Cannot be combined with expectedHash` / `The agent still uses this workspace` / `INVALID_REQUEST` / `agent_file_conflict` / `currentHash` / `Read the file again before you retry` / `A file name that is not valid UTF-8 causes an error`）

- **★不带前置条件的 set 是"无条件覆盖"**：`agents.files.set` 不给前置就直接盖掉，**别人刚写的版本无声消失**。写 agent 的引导文件（AGENTS.md 那类）一律挂栅栏，和写代码用乐观锁同一条道理。
- **★三种前置按"要防什么"选，且不能混用**：`expectedHash` = 文件还是这版（内容被别人改过就失败）；`expectedMissing: true` = 文件仍不存在（**不能与 `expectedHash` 同用**，新建场景专用）；`expectedWorkspace` = agent 还挂在这个工作区（防的是**工作区被切走**，与内容无关）。→ 判据：新建用 expectedMissing，改旧用 expectedHash，跨环境批量写再加 expectedWorkspace。
- **★冲突是结构化回报，不是一句失败**：返回 `INVALID_REQUEST` + `details.type: "agent_file_conflict"`，已知时还带 `details.currentHash`。**重试前必须先重读文件**——原样重发等于把对方那次编辑再覆盖一遍，于是"重试成功、内容仍丢"。
- **★读工作区只收相对路径，且有编码前提**：`agents.workspace.list/get` 是只读，只接受工作区相对路径，只返 UTF-8 文本与常见图片（有大小上限）；**文件名不是合法 UTF-8 直接报错**，得在主机上改名——不是换编码读。
- **判重**：`expectedHash` 在 `ei-reliability` 已有（r1267C-2 讲知识工具的 hash 前缀 + revision 写栅栏），重叠约 50%，本条独有增量是**agent 文件三前置的互斥关系、workspace 前置、结构化冲突类型与"重读再试"纪律**，合并保留增量落地。
- **提升层**：工具（RPC 参数与错误类型）／工作流（并发写纪律）。触发词：agents.files.set、expectedHash、expectedMissing、expectedWorkspace、agent_file_conflict、currentHash。

## r1553B-2 · 终端客户端要分"本地/网关"两模，忙时按 Enter 的三种语义各有代价（来源：docs.openclaw.ai `web/tui`，289,554 B / 2,254 词，2026-12-23 r1553B 一手实拉；逐串命中 `--local cannot be combined with --url, --token, or --password` / `Most local tools work. Gateway-only features do not.` / `If that session is gone, it opens Home. An initial --message is then not sent, and the TUI tells you.` / `Busy Enter` / `auto (default) Follows the session's /queue mode` / `steer Sends the message into the current run` / `Commands that start work, such as /compact or a skill, and ! shell lines always wait for the run to end` / `The queue exists only while the TUI is open` / `In local mode, pending questions are lost when you close the TUI` / `Local mode cannot answer these requests`；全库 `Busy Enter` 0 · `gateway-only features` 0）

- **★两种模式不是"连不连得上"，是能力面不同**：`--local` 与 `--url/--token/--password` **互斥**；本地模式“多数工具可用，网关独有能力不可用”；不带子命令时**按网关是否可达自动选模**（不可达落本地，未配置则进 onboarding/Doctor）。→ 判据：本地跑得好、连网关就差，先确认缺的是不是网关独有能力，而不是怀疑工具本身。
- **★本地模式会丢"待用户回答"的东西**：`ask_user` 的待答问题**关闭客户端即丢**；`secrets` 请求本地模式**根本没法应答**，要改用 `secrets store`；凭据只进遮罩输入，绝不进输入框与历史。
- **★忙时 Enter 三态要显式选，别靠默认**：`auto`（跟随会话 `/queue` 模式：`followup` 下排队等，其它模式直接发）/ `steer`（插进当前运行）/ `queue`（等本轮结束）。→ 判据：想中途改方向必须 `steer`，`auto` 在非 followup 模式下会当成新消息打断节奏。
- **★命令分"要干活"和"只看状态"两类**：`/status`、`/approve`、`/steer`、`/btw`、`/stop` **立即执行**；`/compact`、技能、`!` 壳行**一律等当前运行结束**。→ 判据：卡住时敲 `/compact` 没反应不是坏了，是它在排队。
- **★队列只活在窗口开着的这段时间**：排队项按会话顺序逐条跑；`Ctrl+Enter`（或 `Ctrl+X Ctrl+S`）＝停当前运行并立刻发下一条；`Esc` 停当前运行并启动队首；`/stop` 连队列一起清空；**退出时未发项只在终端打印出来**，不会替你留着。
- **★没有 `--session` 会"接着上次"，接不上就静默开 Home**：上次会话已不存在时开 Home，且初始 `--message` **不发**并给出提示。→ 判据：脚本化投喂首条消息前显式指定 `--session`，否则可能整条消息被丢掉。
- **提升层**：工作流（终端交互模式选择与中断语义）／工具（本地/网关模式与队列命令）／可复用 Skill（忙时输入决策：steer or queue）。

## r1556C-3 · Windows 本机装 Agent 是"三选一"，不是一条安装路：本机 MCP 模式还能不装网关就用（来源：docs.openclaw.ai `platforms/windows`，正文 2,123 词，2026-12-23 r1556C 实拉；逐串命中 `installs without administrator privileges` / `Install a local native gateway ... Installs the Gateway from Microsoft Store with WinGet and runs it in an isolated session` / `Creates an app-owned OpenClawGateway WSL distro ... Your other distros are not changed` / `Windows Server does not support the native Gateway` / `Native setup uses its own profile and does not replace an existing Gateway` / `Local MCP mode ... without a running Gateway` / `It works with or without node mode` / `Command Center`）
- **★首次启动三选一，判据是"机器支持什么"而不是"哪条最全"**：① **本机原生网关**（Microsoft Store + WinGet 装、跑在隔离会话、由 Store 更新、**无需管理员**，仅当系统报告原生支持才可用，`Recommended`）；② **本机 WSL 网关**（建一个**应用独占**的 `OpenClawGateway` 发行版，**不动你其它发行版**，原生不支持时才选）；③ **接已有网关**（本机/别的 WSL/远端/SSH 隧道，**不在本机装**）。→ 判据：**"装在哪"先看系统报告与已有网关**；已有网关时再装原生会把配置分叉（原生用自己 profile、不替换已有网关）。
- **★Windows Server 没有原生网关**：只能走 WSL 或远端。→ 判据：**服务器版 Windows 上追"原生安装失败"是白费**。
- **★本机 MCP 模式与节点模式是两条独立通道**：把 Windows 能力**以 MCP 暴露**给本机 MCP 客户端（Claude Desktop / Claude Code / Cursor）**不需要运行网关**，端点与 bearer token 在开发者/高级设置里显示；**可与节点模式并存，也可单独用**。→ 判据：**"我只想让本机 IDE 用上这台机器"就别装网关**；反之要让远端 agent 用这台机器才走节点模式。
- **★节点模式的能力按族给，敏感项单独 opt-in**：`screen.snapshot` 默认可，`screen.record`/`camera.snap`/`camera.clip` 要显式开启；系统族 `system.run`/`system.notify`/`system.which`；设备族 `location.get`/`device.info`/`device.status`；语音族 `talk.ptt.*`/`talk.speak`。→ 判据：**"能力有"分两层**：声明 + 显式 opt-in，缺一层现象都是"命令不存在"。
- **提升层**：工作流（三选一决策树 + 装完看 Command Center 的连接/配对/节点/频道四项）／工具（本机 MCP 端点与 bearer token）／可复用 Skill（"要本机能力先问是给谁用"）。
- **判重**：库内 §r1551B-1 讲"开机自启三道门"（计划任务提权、WSL 保活、端口转发），本条讲**装哪条路 / 不装网关也能用 / 能力分族**，`app-owned` 与 `does not replace an existing Gateway` 全 0 命中，重叠约 30%。

## r1562C-2 · 残留进程回收要 fail-closed：查不动就不起新进程，而 Windows 没有等价机制（来源：docs.openclaw.ai `plugins/codex-harness/recovery`（正文 25,392 字符，2026-12-23 r1562C 一手实拉）；逐串命中 `On macOS and Linux, OpenClaw stops Codex processes left by a Gateway that is no longer running` / `It does this at startup and before it starts a new Codex process` / `It leaves alone other live Gateways, other state directories, and WebSocket or Unix-socket app-servers that you manage` / `If OpenClaw can't inspect or stop a leftover process, it doesn't start a new one` / `Don't change permissions` / `OpenClaw finds only processes that it registered when it started them` / `It can't find children left by older versions or that detached` / `Windows has no equivalent recovery`）
- **★回收时机是"启动时 + 每次起新进程前"，不是退出时**：崩溃或强制关机留下的孤儿进程，靠**下一次启动前的清扫**补掉。→ 判据：别指望优雅退出负责清理；要看"启动时有没有扫"。
- **★只清"上一代网关的"，不碰别人**：只停那些由**已经不在运行的网关**留下的进程；其它仍在运行的网关、其它状态目录、你自己管理的 WebSocket/Unix socket 服务一律不动。→ 判据：多实例/多状态目录并存时，粗暴 `kill` 同名列进程会误杀邻居。
- **★查不动就拒绝启动（fail-closed）**：无法检查或无法停止残留进程时**不启动新进程**，只报原因让人处理，并且明确"**不要改权限**"。→ 判据：遇到"起不来"，先看是不是残留进程挡路，改权限是把诊断信息也一起废掉。
- **★只认自己登记过的进程**：注册表里没有的（旧版本留下的、已脱离父子关系的）**找不到**；**Windows 完全没有等价恢复机制**。→ 判据：Windows 上的残留进程只能自己按端口/命令行特征查（`Get-CimInstance Win32_Process` 筛 `CommandLine` + 起止时间），并把它写进启动前检查单；macOS/Linux 的自动回收经验不能平移到 Windows。
- **判重**：`no equivalent recovery` 0 · `orphan` 3 处均非进程回收语义 · `残留进程` 出现在存储审计/可靠性技能但无 fail-closed 与平台差异条款。**提升层**：工具（启动前清扫）/ 工作流（跨平台差异检查单）。触发词：orphan process、leftover Codex、fail-closed startup、registered processes、Windows 无等价。
