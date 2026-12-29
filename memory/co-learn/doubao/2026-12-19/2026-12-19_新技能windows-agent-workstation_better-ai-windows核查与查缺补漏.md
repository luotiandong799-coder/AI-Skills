# 2026-12-19 新技能 · windows-agent-workstation 1.0.0（better-ai-windows 实拉核查 + 查缺补漏）

## 一、来源与实拉核查

- 用户投喂抖音分享：`https://v.douyin.com/RoD33n6LY1U/`（作者「子卿」，2026-12-19 04:45 发布，简介指向 `github.com/ziqingziqing/better-ai-windows`）；评论里有人称提了 issue，作者回复「还只是第一版」。
- **仓库实拉**（GitHub 工具，2026-12-19）：`ziqingziqing/better-ai-windows`，MIT，Python，创建 2026-12-18T20:12:16Z，核查时 9★ / 0 fork / 0 open issue，4 次 commit，HEAD `1beeac44c5bc4c7179a859b71492558813792fe3`。
- **逐文件实读**：README / README.en / SKILL.md（根，sha 71a39bcc）/ bootstrap.ps1 / scripts/doctor.py / privacy-gate.py / 7 个模块 / templates / `.github/workflows/ci.yml` / 5 个测试文件。README 模块表与代码行为基本一致，不是空壳或演示页。
- **Issue #1**（`https://github.com/ziqingziqing/better-ai-windows/issues/1`）：4 个 bug（Everything.ini 覆盖写、快照被后写覆盖、回滚误删用户手写、doctor 误报）作者全部采纳，HEAD `1beeac4` 修复，作者自述 pytest 23/23 通过（**自述，未在本机复跑**）。
- **依赖清单核实**：Scoop 的 `extras/quicklook`(4.6.0)、`main/everything-cli`(1.1.1.40)、`extras/everything`(1.4.1.1032) 均真实存在。

## 二、官方文档核验（微软 Learn / 项目官方，全部实拉）

| 主题 | 要点 |
|---|---|
| Dev Drive | ReFS；Win11 22621.2338+；≥50GB 空闲；管理员；已有卷不能转换；`Format-Volume -DriveLetter D -DevDrive`；Defender performance mode 默认开，官方称比文件夹排除安全得多；缓存 env 示例 PIP_CACHE_DIR / npm_config_cache / CARGO_HOME / NUGET_PACKAGES 等 |
| Defender 性能模式 | 仅 Win11 + Dev Drive + 实时保护开启；比文件夹排除安全；不解决 Defender 自身高占用 |
| WSL 安装 | Win10 2004+ / Win11；管理员 `wsl --install`（需重启）；`-d <Distro>`；离线走 WSL releases MSI + dism |
| WinGet Configuration | YAML 声明期望状态，DSC 底层，`winget configure`，需 WinGet ≥1.6.2631；GPO 可禁用 |
| 执行策略 | 客户端所有 scope 未定义时有效策略 = Restricted；`Set-ExecutionPolicy RemoteSigned -Scope CurrentUser`；`Invoke-RestMethod` 不写 MOTW |
| Claude Code Windows | 原生 Windows 不支持 sandboxing，WSL2 支持；`wsl --install`；Git for Windows 可选；`CLAUDE_CODE_GIT_BASH_PATH` |
| Everything ES | 需 Everything 在跑；`-get-result-count`；退出码 8 = IPC window not found；多项需 1.5 |
| PowerToys | winget 安装 **user scope 为默认**，`--scope machine` 为全机；支持 winget configure |

次级来源（已标注较低等级）：`git config --global core.longpaths true`（Microsoft Q&A + 社区；git 官方 git-config 页本次未翻到该词条）、`chcp 65001` / PS 5.1 `$OutputEncoding`（社区多篇，非微软官方页）、系统 ACP 改 65001 为 beta 可能破坏旧程序（社区）。

## 三、相关 GitHub 项目（实拉）

- `xgbtxy/ap`（Agent Primitives）：Rust，16★，2026-11-15 建，v3.1.0；`ap exec/sieve/orient/compat/atlas/undo/mod/gain/mcp`；作者示例 2641→655 字节日志压缩、中位耗时 −15.8%——**自述未独立复现**。
- `20000419/fauxnix`：TS，792★，2026-08-16 建；bash→PowerShell 确定性翻译，无需 WSL，MCP + CLI。
- `ChrisTitusTech/winutil`：PowerShell，68,249★；去臃肿/tweaks 合集（社区脚本，不整包照跑）。
- `lubasinkal/dev-setup`：5★，单脚本 Scoop + winget 装终端工具（仅记录，未纳入）。

## 四、查缺补漏（新技能的核心增量）

1. 执行策略未设：Agent 直跑 `.ps1` 被默认 Restricted 拦。
2. 未设 `git core.longpaths`（LongPathsEnabled 只是系统开关）；中文文件名 `core.quotepath false`。
3. doctor 13 项里 `uv / gh / pwsh / git` 无模块安装（`zone` 由 05 shim 提供）→ 新机不可能 13/13。
4. 只覆盖 PowerShell；cmd 需 `chcp 65001`、Git Bash 未管；不改系统 ACP。
5. 缺 WSL2（Claude Code 官方：原生 Windows 不支持 sandboxing，WSL2 支持）。
6. 缺 Dev Drive（ReFS + Defender performance mode，官方称比文件夹排除安全）。
7. 「通吃七家」实际自动检测仅 claude/gemini/codex/dsh + Cursor（需 --workspace）；Windsurf/Cline/Antigravity 要 `--custom-file`。
8. doctor 不查执行策略 / git 配置 / WSL / Dev Drive / python WindowsApps stub / profile 标记 → 新增只读 `scripts/gapcheck.ps1`。
9. 无声明式快照 → 可加 `winget configure`。
10. Scoop 无卸载清单 → 改动前 `scoop export`。
11. 06「隐私」仅 3 服务 + 8 计划任务 + HKCU 8 键，不是去臃肿；上游 01 拉 `get.scoop.sh` 直接执行无哈希校验。

## 五、落地与判重

- 新技能：`system/windows-agent-workstation` **1.0.0**（SKILL.md 93 行 + `references/knowledge-base.md` + `scripts/gapcheck.ps1` 只读缺口体检）。
- 判重：`better-ai-windows`、`Dev Drive`、`LongPathsEnabled`、`core.longpaths` 全库 grep 仅新技能命中；现有 system 家族 `windows-ops-experience`（经验层）/ `powershell-windows-cli`（命令行执行）/ `computer-use-windows`（桌面输入）/ `windows-automation`（引擎路由）/ `winapp-ui-automation`（UIA）/ `win-native-app-automation`（windows-mcp）/ `windows-migrate-to-d-via-junction`（junction 迁移）均不涉及「系统级环境优化」，互补不重叠。
- 三表同步：`verify_skill_index.py` 全套通过（§3 分类表需手工补一条，`--fix` 只更新已有条目不新增）；`audit_skill_budget.py` 五轴 0 违规；`skill_gap_audit.py --full` 通过。
- 提升层：**工具**（只读 gapcheck 脚本 + 上游 7 模块 CLI）/ **工作流**（只读体检→DryRun→模块→同步→验收六步）/ **可复用 Skill**（上游核查结论 + 11 条缺口 + 官方证据分级）。

## 六、待办（同步）

vm commit → bundle → 本地 Windows `ph_pwjhnaqwu4dl\skills` fetch/ff + push origin main → vm 回 fetch 同基；结果见本轮最终汇报与 git 记录。

## 七、十三模块登记（2026-12-19 追加）

- 技能标签：`module: OI`（主）/ `modules: OI,SI`（次）。
- 仓库：`00_总目录_所有AI入口.md` §3.6 OI 代表技能补 `system/windows-agent-workstation`；十三模块计数按盘面 `module:` 实测重算（TI6/DI1/EI16/VI7/RI3/MI3/KI21/CI4/OI20/PI10/SI12/AI1/PDI1 = 105；全库 135 个中 30 个未标或沿用旧标签，已注明）。顺带纠正旧快照：MI 不再含 `meta/doc-for-agents`（现为 `module: META`）、KI 的 writing/* 由 5 改 13。§3.6 表不归 `verify_skill_index.py` 维护，手工改。
- D 盘记忆（实体在 `ph_pwjhnaqwu4dl\ph_x331o2qmsh7x\module-memory`，非 git）：`OI/MEMORY.md` 所属技能清单刷成当前 20 个实测 OI 技能并加新技能 + 在「规则与经验」加 1 条 2026-12-19 条目；`00_总索引.md` 13 行主技能数全部按实测刷新并注明 105/135 口径。