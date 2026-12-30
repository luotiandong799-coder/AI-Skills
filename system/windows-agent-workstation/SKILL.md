---
name: windows-agent-workstation
display_name: Windows AI Agent 工作站优化
display_name_en: Windows AI Agent Workstation Optimization
description: 为 Windows 10/11 配置 AI Coding Agent 开发工作站并体检补全（Scoop/Everything/UTF-8/长路径/WSL2/Dev Drive/gapcheck 脚本）。适用：环境初始化、乱码修复或配工作站。不适用：日常 GUI/CLI 操控（转 computer-use-windows / powershell-windows-cli）。
version: 1.2.4
agent_created: true
module: OI
modules: OI,SI
---

# Windows AI Agent 工作站优化（软件层）

> 本技能是「把 Windows 配成 Agent 工作站」的**系统环境层**，只做环境体检、安装与配置建议；操控层（跑命令 / GUI / 控件识别）仍走既有技能。上游 `ziqingziqing/better-ai-windows`（MIT）已逐文件核查（2026-12-19，HEAD `1beeac4`），本技能 = 上游用法 + 我们的查缺补漏。

## 一、先判分工（别重复造轮子）

| 需求 | 走谁 |
|---|---|
| 给 Agent 配 Windows 开发环境：CLI、搜索、编码、长路径、沙箱、可回滚 | **本技能** |
| 只是执行 PowerShell / CMD 命令、进程/服务/注册表 | `system/powershell-windows-cli` |
| 桌面点击 / 截图 / 输入 | `system/computer-use-windows` |
| UIA 控件识别 / 多引擎路由 / 原生应用（微信等） | `system/computer-use-windows` |
| 把目录迁到 D 盘（junction） | `system/windows-migrate-to-d-via-junction` |
| 记录本次 Windows 操作教训 | `system/windows-ops-experience` |

## 二、上游核查结论（真伪与边界）

- **仓库真实**：`https://github.com/ziqingziqing/better-ai-windows`，MIT，Python + PowerShell，创建 2026-12-18，核查时 9 stars / 4 commits；README、SKILL、bootstrap、7 个模块、doctor、模板、CI、5 个测试文件逐项实拉，代码与 README 模块表基本一致。
- **Issue #1 实况**：社区提的 4 个 bug（Everything.ini 覆盖写、快照被后写覆盖、回滚误删用户配置、doctor 误报）作者已全部采纳，HEAD `1beeac4` 修复，作者自述 pytest 23/23 通过。
- **安全红线（它自己守住，也要替它守）**：不碰防火墙 / 网卡 / 代理 VPN / RDP / 剪贴板历史 / GPU 外设服务；不绕 UAC（管理员项全部汇总到一个脚本让用户自己跑）；不覆盖用户配置（标记块 + 备份 + rollback）；单 C 盘不在 `C:\` 根建目录。

上游 7 个模块各自做什么、怎么回滚：

| 模块 | 做什么 | 回滚 |
|---|---|---|
| 01 cli-scoop | Scoop 装到非 C 盘 `50_APPS\scoop`（单 C 盘则 `%USERPROFILE%\scoop`）；装 `ripgrep fd jq fzf bat 7zip`；设 `PYTHONUTF8=1`、`BAT_PAGING=never`、`GIT_PAGER=cat` | 无自动回滚（先 `scoop export` 存清单） |
| 02 search-everything | 复用或安装 Everything + `es` CLI；非管理员只索引用户目录；Everything.ini 增量 upsert；`-Autostart` 写 HKCU Run | `-Restore` 删自启项，应用保留 |
| 03 os-unlock | 给 PS 5.1 / 7 两份 profile 注入 UTF-8 + Scoop shims（标记块 + 备份）；生成 `run-admin-unlock.ps1`（长路径、开发者模式；可选遥测/任务计划） | `-Rollback` / 脚本内 `-Restore` |
| 04 mac-feel | QuickLook（空格预览）+ PowerToys（winget user scope，官方默认即 user 安装） | `-Restore` 删自启项 |
| 05 zone-tree | 7 区编号目录（00_INBOX…90_ARCHIVE）+ `zone` CLI；默认 `register-only` 零搬迁；单 C 盘落 `%USERPROFILE%\AIWorkspace` | `audit` 只读；搬迁需显式命令 |
| 06 privacy-safe | 8 个 HKCU 隐私键 + 关 SoftLandingDeferralTask；HKLM 遥测需用户另行选择 | `snapshot-HKRestore` |
| 07 agent-sync | 标记块写入 `~/.claude/CLAUDE.md`、`~/.gemini/GEMINI.md`、`~/.codex/AGENTS.md`、`~/.dsh/AGENTS.md`（Cursor 要 `--workspace`） | `rollback` 只剥标记块；`--hard-restore` 回 `.bak` |

## 三、标准流程（只读先行，六步）

1. **只读体检**：`powershell -ExecutionPolicy Bypass -File .\bootstrap.ps1 -DoctorOnly`（自动找 `baw.exe`：仓库根 → `target\release` → PATH，找不到但有 Rust 就 `cargo build --release`；仍要排除 `WindowsApps\python.exe` 占位 stub）。baw 与 Rust 都缺时先问用户：从 Releases 取 `baw.exe` 放仓库根，或 `winget install --id Rustlang.Rustup`。
2. **存基线**：`baw doctor --save-before`。
3. **问一句偏好再动手**：启用哪些模块（默认 cli/search/os-unlock/mac-feel/zones/agent-sync，privacy 可选）、目标盘、zone 模式（默认 register-only）。
4. **先 `-DryRun` 再执行** 01→06 中用户点名的模块（模块 03 只写用户级 profile 和生成管理员脚本，不改 HKLM）。
5. **同步代理规则**：`baw agent-sync sync`（先 `--dry-run` 看将改哪些文件）；Windsurf / Cline / 其他工具不在自动检测里，按各工具规则文件路径传 `--custom-file <path>`（Cursor 用 `--workspace <path>`）。
6. **验收**：`baw doctor --save-after --report "$env:USERPROFILE\Desktop\Better-AI-Windows-Report.md"`，向用户分开说「已验证生效」与「还在 `run-admin-unlock.ps1` 里等管理员执行」。

## 三·A · 命令归属闸门：`baw` 是当前唯一 CLI 入口，先证存在再执行

> 来源（2026-12-30 实拉 GitHub `ziqingziqing/better-ai-windows` 的 `CHANGELOG.md` v1.1.0，"Rust core — no Python required"）：`scripts/doctor.py`、`scripts/privacy-gate.py`、`scripts/modules/05-zone-tree.py`、`scripts/modules/07-agent-sync.py` 已进 **Removed**（"replaced by Rust code + tests"），四个 Python 脚本并成单个 `baw.exe`（`doctor` / `zone` / `agent-sync` / `privacy-gate`）；`scripts/modules` 现只剩 01/02/03/04/06 五个 ps1。本技能 1.2.3 的 `python scripts/doctor.py --save-before`、`python scripts/modules/07-agent-sync.py sync` 现在照抄必 `FileNotFoundError`——基线 `before.json` 与验收报告一起消失，"已配置"就再也没有凭据。

1. **归属先分**：`[本包]` 只有 `scripts/gapcheck.ps1`；`bootstrap.ps1`、`scripts/modules/*.ps1`、`baw` 全是 `[上游]`，须在 clone 出的仓库根（`git clone https://github.com/ziqingziqing/better-ai-windows.git`）下跑，禁在本技能包目录里跑。
2. **三查不过即停**：`Test-Path <脚本>`、`Get-Command baw`、`baw --version` 任一为空，只报缺什么就停；不许猜路径（把上游那条改成相对当前目录的短路径照样跑），也不许拿别家 doctor 冒当基线。
3. **形态别混**：ps1 模块用 `-DryRun`；`baw zone init --mode register-only --dry-run` 与 `baw agent-sync sync --dry-run` 用 `--dry-run`，把 `-DryRun` 递给 `baw` 会被当未知参数直接退出。
4. **只认状态目录**：`baw` 把 before/after 两份 json 与 `backups` 写进 `--state-dir`（默认 `%USERPROFILE%\.better-ai-windows`）；验收只认 `--report` 生成的 md 加同目录两份 json，自己另存目录不算证据。
5. **退出条件**：没跑出 `--save-before` 不许动 01→06；没生成 `--save-after` 报告不许说"已验收"，只能说"已配置，未验收"，并附 `baw doctor --json` 原文作为唯一凭证。

复核：`python3` 跑 `system/windows-agent-workstation/scripts/cmd_origin_check.py`，参数 `--plan plan.json`（每步声明 origin/ref/run_dir/dry_run_flag），出 `OK` 或 `STOP`。提升层：工具（入口形态随上游版本走，不留死命令）／工作流（证存在→dry-run→执行→留证）。

## 四、查缺补漏（我们核查后补的，上游没做）

> 先跑本技能自带的只读脚本 `powershell -ExecutionPolicy Bypass -File scripts/gapcheck.ps1`（`-Json` 可机读），把下面这些项一次查清。脚本只看不改；执行策略读的是已配置的 User/Machine scope，不会被 `-ExecutionPolicy Bypass` 掩盖。

**P0（不补，新机「跑满」是假象）**

1. **执行策略没设**：Windows 客户端所有 scope 未定义时有效策略是 `Restricted`（微软文档），Agent 直接 `.\xxx.ps1` 会被拦，上游只是每条命令手写 `-ExecutionPolicy Bypass` 绕过。补：`Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`。
2. **Git 长路径没设**：`LongPathsEnabled=1` 只是系统开关，Git for Windows 还要 `git config --global core.longpaths true`，否则长路径仓库照样 `Filename too long`（次级来源：Microsoft Q&A 与社区文档，非 git 官方页逐字核）。顺手 `git config --global core.quotepath false`，让中文文件名不在 `git status` 里变成八进制转义。
3. **doctor 的 13 项「Golden CLI」不闭环**：`GOLDEN_CLIS` 含 `uv / gh / pwsh / git / zone`，但 01 只装 `scoop rg fd jq fzf bat 7z`、02 装 `es`、05 才提供 `zone` shim——`uv / gh / pwsh / git` 没有任何模块负责，新机不可能 13/13。缺的用 winget 补（包 ID 以 `winget search` 当场核对为准）。

**P1（补上才谈得上「媲美 Mac」）**

4. **cmd / Git Bash 的 UTF-8 缺口**：03 只改 PowerShell profile。旧版 cmd 需每次 `chcp 65001`；Windows Terminal 默认 UTF-8。**不要**改系统 ACP=65001（beta，可能破坏旧程序）；`[Console]::OutputEncoding` + `$OutputEncoding` 在 PS 5.1 要单独设（上游模板已做）。
5. **没有 WSL2**：Claude Code 官方文档写明原生 Windows 不支持 sandboxing、WSL 2 支持（WSL 1 不支持）。管理员 PowerShell `wsl --install`（Win10 2004+ / Win11，需重启），`wsl --install -d <发行版>` 选发行版。需要 Agent 沙箱就必须补这一层。
6. **没有 Dev Drive（Win11）**：微软官方称 Dev Drive 基于 ReFS，Defender 默认开 performance mode（异步扫描），比「文件夹排除」安全得多；放源代码仓库 / 包缓存 / 构建输出。前提：Win11 build 22621.2338+、管理员、卷 ≥50GB 空闲、只能新建卷不能把现有分区转换。建好后把包缓存指过去（`PIP_CACHE_DIR` / `npm_config_cache` / `CARGO_HOME` / `NUGET_PACKAGES` 等）；命令 `Format-Volume -DriveLetter <盘> -DevDrive`。
7. **「通吃七家」是宣传口径**：07 自动检测只有 claude / gemini / codex / dsh + Cursor（要 `--workspace`）；Windsurf / Cline 需手传 `--custom-file`，Antigravity 也没在自动检测里。
8. **doctor 不体检的项目**：执行策略、git 关键配置、WSL、Dev Drive、`python` 是否先命中 `WindowsApps` stub、代理规则同步过没过期——全在本技能 `gapcheck.ps1` 里补查。

**P2（可重复与善后）**

9. **没有声明式快照**：上游是一堆幂等 ps1；重装 / 多机复制可用 `winget configure <file.yaml>`（WinGet Configuration，DSC 底层，需 WinGet ≥ 1.6.2631，PowerToys 官方也支持）写期望状态。
10. **无 Scoop 卸载清单**：改动前 `scoop export` 留快照，回退按清单显式 `scoop uninstall`；上游只有 03/05/06/07 有回滚。
11. **别把隐私模块当「去臃肿」**：06 只动 3 个服务 + 8 个计划任务 + HKCU 8 个广告键。要深度精简可看 `ChrisTitusTech/winutil`（社区脚本，逐项人工确认，**不要一键全跑**）。

## 五、相关 GitHub 项目（同题生态，2026-12-19 实拉）

| 仓库 | 是什么 | 怎么用 / 注意 |
|---|---|---|
| `ziqingziqing/better-ai-windows` | 本技能上游，9★，MIT | 先 clone 到临时目录读一遍脚本再跑；01 直接拉 `get.scoop.sh` 执行、无哈希校验（上游常态，合规场景先人工核对） |
| `xgbtxy/ap`（Agent Primitives） | Rust，16★，2026-11-15 建：`ap exec` 包装命令并压缩输出、`ap sieve` 压日志（作者示例 2641→655 字节）、`ap compat/undo/atlas/mod/gain/mcp` | 作者自述数字（如中位耗时 −15.8%）**未独立复现**，当候选工具评估，不写死结论 |
| `20000419/fauxnix` | TS，792★：在 Windows 上把 bash 命令确定性翻译成 PowerShell，不用 WSL；MCP server + CLI | 给只会写 bash 的 Agent 用；与 WSL2 二选一，要沙箱还是走 WSL2 |
| `ChrisTitusTech/winutil` | PowerShell，68,249★：去臃肿 / tweaks 合集 | 社区脚本，只用来看单项 tweak 的做法 |
| 官方件 | PowerToys（winget 默认 user scope）、WSL、Dev Drive、WinGet Configuration、voidtools Everything + `es`（退出码 8 = IPC 未就绪）、Scoop、ripgrep / fd / jq / fzf / bat / 7z / uv / gh | 以微软 Learn / 项目官方文档为准；`uv gh pwsh git` 上游不装，需自补 |

## 六、在本机执行时的注意

- 先跑只读（`gapcheck.ps1`、`baw doctor --save-before`），把缺口讲清楚，**等用户确认要动哪几项**再写系统。
- 需要管理员的部分只生成脚本或给命令，**不代跑 UAC**；改 HKLM 遥测 / 服务 / 计划任务前单独说明影响，公司设备先问 IT。
- 每条结论标证据等级：官方文档（微软 Learn / 项目文档）＞次级来源（社区 / Q&A）＞上游自述（未复现）。没核到的写「未核实」，不补想象。
- 细节证据、文件哈希、Issue 原文、官方链接与补齐命令见 `references/knowledge-base.md`。

## r1551A-2 · 常驻 Agent 进程的健康分诊：内存压力三种原因各修各的，SIGABRT 不是 OOM（来源：docs.openclaw.ai `gateway/troubleshooting/gateway-service-and-process`，12,462 B，2026-12-23 r1551A 一手实拉；逐串命中 `memory pressure: level=critical` / `heap_threshold` / `rss_growth` / `rss_threshold` / `These warnings do not restart the Gateway or save a bundle` / `malloc(): invalid next->prev_inuse (unsorted)` / `status=6/ABRT` means memory corruption in native code. It is not an out-of-memory kill` / `Core files contain process memory, including credentials and messages. Keep them private` / `Processes started by the Gateway also inherit NODE_OPTIONS` / `MALLOC_ARENA_MAX=2`）
- **★先分死法再修**：`memory pressure: level=critical` 的 `reason` 决定动作——`heap_threshold`（JS 堆快满：少并发、缩会话）、`rss_growth`（持续增长：查大导入、超大工具输出、重复重试、排队任务）、`rss_threshold`（整机不够）。**这类告警自己不会重启进程、也不会自动存诊断包**，事后必须手动导一次。
- **★`status=6/ABRT` + `malloc(): invalid next->prev_inuse` 是原生内存损坏，不是 OOM**。OOM 杀进程给的是退出码/信号另一套证据；把 ABRT 当 OOM 去加内存只会重复崩。要查就得**在下次崩之前**把 core dump 打开，崩后用同一份 Node 二进制 `thread apply all bt`。
- **★core 文件是凭据泄漏源**：进程内存含 token 与消息正文，core 必须放私有目录（0700），分享前删私密数据；`kernel.core_pattern` 是**全机生效**，改完要恢复。
- **★堆上限要在启动那一刻给**：`NODE_OPTIONS=--max-old-space-size=...` 必须写在启动命令/服务环境里，**写进应用配置或 `.env` 对前台进程无效**（Node 已启动完）；Gateway 拉起的子进程会继承该变量。Linux glibc 下用 `MALLOC_ARENA_MAX=2` 抑制多 arena 造成的 RSS 抬高。
- **判据**：先看 `reason` 归类 → 再决定"减负载 / 查泄漏 / 加机器" → 复现前先备好 core 与诊断包，别等崩了再补。
- **提升层**：工具（reason 字段、heap profile、core dump）／工作流（告警→归类→复现准备→复现后取证）／可复用 Skill（"崩溃类型先于修法"的分诊表）。

## r1551B-1 · Windows 侧"开机就起"要过三道门：计划任务提权、WSL 保活、端口转发会随 IP 失效（来源：docs.openclaw.ai `platforms/windows`，16,050 B，2026-12-23 r1551B 一手实拉；逐串命中 `Boot start needs elevation` / `It can start before login without a stored password, but then it has no Windows network credentials or access to encrypted files` / `Use dbus-launch true, not /bin/true` / `stops the distro 15-20 seconds after the last client exits` / `Use /ru "$env:USERNAME", not /ru SYSTEM, which cannot see per-user distros` / `sudo loginctl enable-linger "$(whoami)"` / `Run this again if the WSL IP changes after a restart` / `Use listenaddress=127.0.0.1 for local-only access`）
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

## r1556C-3 · Windows 本机装 Agent 是"三选一"，不是一条安装路：本机（全文见 references/knowledge-base.md）
## r1562C-2 · 残留进程回收要 fail-closed：查不动就不起新进程，而（全文见 references/knowledge-base.md）
