---
name: windows-agent-workstation
display_name: Windows AI Agent 工作站优化
display_name_en: Windows AI Agent Workstation Optimization
description: >-
  把 Windows 10/11 配成给 AI Coding Agent（Claude Code / Codex / Gemini CLI / Cursor / DSH 等）当开发工作站的软件层体检、优化与补全。上游主体是已实拉核查的开源仓库 ziqingziqing/better-ai-windows（Scoop 工具链、Everything 搜索、PowerShell 双版本 UTF-8、QuickLook/PowerToys、7 区目录、HKCU 隐私、代理规则同步、doctor 前后对比），本技能补齐它漏掉的执行策略、Git 长路径、cmd UTF-8、WSL2、Dev Drive、winget configure 等缺口，并带一个只读 gapcheck 脚本。触发词：better-ai-windows、Windows AI 工作站、Windows 跑 Claude Code 优化、给 agent 配环境、Everything 搜索、Scoop 开发环境、UTF-8 乱码、LongPaths、Dev Drive、WSL2。
version: 1.2.6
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
| UIA 控件识别 / 多引擎路由 / 原生应用（微信等） | `system/winapp-ui-automation` · `system/windows-automation` · `system/win-native-app-automation` |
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

1. **只读体检**：`powershell -ExecutionPolicy Bypass -File .\bootstrap.ps1 -DoctorOnly`（识别真 Python，排除 `WindowsApps\python.exe` 占位 stub）。缺真 Python 时先问用户再装：`winget install --id Python.Python.3.12 --scope user --accept-package-agreements --accept-source-agreements`。
2. **存基线**：`python scripts/doctor.py --save-before`。
3. **问一句偏好再动手**：启用哪些模块（默认 cli/search/os-unlock/mac-feel/zones/agent-sync，privacy 可选）、目标盘、zone 模式（默认 register-only）。
4. **先 `-DryRun` 再执行** 01→06 中用户点名的模块（模块 03 只写用户级 profile 和生成管理员脚本，不改 HKLM）。
5. **同步代理规则**：`python scripts/modules/07-agent-sync.py sync`；Windsurf / Cline / 其他工具不在自动检测里，按各工具规则文件路径传 `--custom-file <path>`（Cursor 用 `--workspace <path>`）。
6. **验收**：`python scripts/doctor.py --save-after --report "$env:USERPROFILE\Desktop\Better-AI-Windows-Report.md"`，向用户分开说「已验证生效」与「还在 `run-admin-unlock.ps1` 里等管理员执行」。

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

- 先跑只读（`gapcheck.ps1`、`doctor.py --save-before`），把缺口讲清楚，**等用户确认要动哪几项**再写系统。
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
