# r1629 学习留痕：Windows 11「Windows AI 组件主机（WSAIFabricSvc）」与「开机内存少一半」—— 视频 3 个待核点 + 本机实测 + 直接落地

- 时间：2026-12-26（Asia/Shanghai），轮次 **r1629**（用户投喂抖音视频 · 单主题 · 老规矩 + 「弄完直接电脑上做」）
- 题源：抖音「阿飞数码」《电脑刚开机内存就少了一半？关闭这个设置，立竿见影！》 https://v.douyin.com/yBQ5Gs0u46A/ → video id `7721693495097838889` · 54.961 s · 720×1280 · 抖音号 liangfei2024 · 发布 2026-12-21 · 3,334 赞
- 实拉：`extract_video`（完整 URL + iesdouyin 分享 URL 各试 1 次，均回「content provider 设置限制」）→ 改走：分享页 HTML 取 playwm 直链 → ffmpeg 1fps 抽 55 帧（逐帧读屏）+ MediaKit `asr-subtitles`（duration 54.354 s，36 段字幕）
- 批前基线：本地 `ph_rqut99xcm62h\skills` HEAD = `a93538f7c`（与 `origin/main` 同步，工作区干净），全局最大豆包轮号 r1628 → 本轮续 **r1629**
- 归属：SI 模块（`system/windows-ops-experience` 所在模块）

## 一、实拉证据（2026-12-26，抽帧 + ASR，非网页）

| 项 | 值 | 核实方式 |
|---|---|---|
| 视频 id / 时长 / 尺寸 | `7721693495097838889` · 54.961 s · 720×1280 | 分享页 + ffprobe |
| 作者 / 标题 | 阿飞数码（抖音号 liangfei2024）/《电脑刚开机内存就少了一半？关闭这个设置，立竿见影！》 | 分享页 desc / nickname |
| ASR 口播要点 | 「win11 从开始菜单到搜索小组件全是套壳软件生成的」「找到 windows ai 主机服务」「必须你的电脑有 AI 加速芯片才可以使用」「普通人开的只会拖累你的内存」「直接点击停止」「切换到恢复，把三个选项改成无操作，天数设为四个九」「先点应用，然后点确定」「最后重启你的电脑」 | MediaKit ASR 36 段 |
| 抽帧 A ~6–11 s | 浏览器页：Microsoft Learn《WebView2 应用的性能最佳做法》——「WebView2 使用 Edge 的多进程体系结构，因此每个控件都会启动多个浏览器引擎进程，从而增加内存和启动开销」；字幕「全是套壳软件生成的」 | 1 fps 帧 |
| 抽帧 B ~20–23 s | 服务管理台：服务列表按「启动类型」列查看，定位「Windows AI 组件主机」 | 1 fps 帧 |
| 抽帧 C ~30–32 s | 属性窗口（放大核对）：服务名称 **WSAIFabricSvc** / 显示名称 **Windows AI 组件主机** / 描述「为应用和其他 Windows 服务提供 AI 组件服务」/ 可执行路径 `C:\WINDOWS\system32\svchost.exe -k WSAIFabricSvcGroup -p` / 启动类型「自动」/ 服务状态「正在运行」 | 1 fps 帧（裁切放大） |
| 抽帧 D ~41–48 s | 「恢复」页：第一次失败 / 第二次失败 / 后续失败 = **无操作**；「在此时间之后重置失败计数」= **9999 天** → 应用 → 确定 → 重启 | 1 fps 帧 |

视频完整步骤（视频原话顺序）：开始菜单搜「服务」→ 打开「服务」→ 找到「Windows AI 组件主机」→ 双击 → 点「停止」→ 切「恢复」→ 三个失败选项全设「无操作」→ 重置失败计数填 9999 天 → 应用 → 确定 → 重启电脑。

**ASR 实体错误一条（照经验核对）**：ASR 把显示名读成「windows ai 主机服务」，屏上实际是「**Windows AI 组件主机**」（服务名 `WSAIFabricSvc`）。

## 二、外部核实（2026-12-26 检索）

| 来源 | 关键事实 |
|---|---|
| Microsoft Q&A 5955428（2026-07-24）https://learn.microsoft.com/en-us/answers/questions/5955428/windows-11-25h2-wsaifabricsvc-launches-8-workloads | Windows 11 25H2：WSAIFabricSvc 拉起 8 个 WorkloadsSessionHost，合计约 4.5–5.2 GB；停服务并结束进程后释放 5.19 GB |
| pcglance（2026-10-02）https://pcglance.com/workloadssessionhost-high-memory/ | 重启后进程会回来；把服务设为 Manual 才能保持不启动 |
| pctweaker（2026-11-06）https://pctweaker.app/fixes/turn-off-windows-11-ai-features/ | 设 Manual 阻止随 Windows 启动、按需仍可启动；Disabled 有报告称任务栏/托盘图标缺失，Manual 更安全 |
| MSI 官方 FAQ（2026-08-21）https://www.msi.cn/faq/faq-12385 | 官方做法是「启动类型=禁用」+ 点停止；只适用于支持 Windows AI 功能的 MSI 笔记本 |
| Microsoft Learn WebView2 性能页 https://learn.microsoft.com/zh-cn/microsoft-edge/webview2/concepts/performance | 原文：WebView2 每个控件启动多个浏览器引擎进程，增加内存和启动开销（没有「Win11 因此少一半内存」之说） |
| 36氪 2026-12-11 https://36kr.com/p/4107612277048836 | Windows 11 搜索已由 WebView2 迁到 WinUI 3（KB5132057），官方称内存约降 15~20%——「全是套壳」已过时 |
| GitHub zoicware/RemoveWindowsAI | 公开脚本有 WSAIFabricSvc 的备份 / 删除 / 恢复分支（先 reg export 再 sc delete） |

## 三、本机实测（用户电脑 D花开彼岸，2026-12-26 23:31–23:36）

- 系统：Windows 11 家庭版 Insider Preview 中文版 · 10.0.26320 · 内存 16GB（2×8GB Samsung 5600，可见 16,124 MB）
- `WSAIFabricSvc`：存在 · State=Running · StartMode=Auto · PID 5596 · svchost 工作集 **1.8 MB**（私有 1.8 MB）
- `WorkloadsSessionHost` 进程：**0 个**
- 依赖它的服务：**0 个**（`sc enumdepend` entriesread=0）
- 改前内存：已用 11,107 MB / 16,124 MB（**69%**），可用 5,017 MB
- 占用前排：WorkBuddy-app ×4 ≈ 1.52 GB（676/551/173/121 MB）· Doubao 多进程 ≈ 0.98 GB · Memory Compression 506 MB · MsMpEng 422 MB · explorer 135 MB
- 结论：这台机器上「服务吃一半内存」**不成立**；停掉它只回收 ~1.8 MB。

## 四、三个独点（r1629）

### r1629-1 真正让 WSAIFabricSvc「开机不再自启」的是「启动类型=手动/禁用」，不是「恢复→无操作」

- 服务身份：`WSAIFabricSvc` = Windows AI Fabric Service / 显示名「Windows AI 组件主机」；描述「为应用和其他 Windows 服务提供 AI 组件服务」；路径 `C:\WINDOWS\system32\svchost.exe -k WSAIFabricSvcGroup -p`；负责 Recall / Click to Do / Live Captions 等 AI 功能的组件服务。
- 真实高危场景：Win11 25H2 上 WSAIFabricSvc 拉起 8 个 WorkloadsSessionHost 占 ~4.5–5.2 GB（MS Q&A 5955428）；停服务立刻释放，但**重启会回来**——把服务设「手动（Manual）」才不随开机启动（pcglance）；Manual 比 Disabled 稳（pctweaker：Disabled 有任务栏/托盘图标消失的报告；MSI FAQ 给的是禁用）。
- ★ 纠错视频：视频只做「停止 + 恢复→无操作 + 重置失败计数 9999 天」，**没改启动类型（仍自动）**。「恢复」动作只在服务失败时触发，管不了下次开机自启——照视频做完重启，服务还会回来。
- 判定线：要持久生效必须动「启动类型」；停服务只是当场释放。
- 提升层：工作流　来源：video `7721693495097838889` 30–48 s 抽帧 + MS Q&A 5955428 + pcglance + pctweaker + msi.cn FAQ

### r1629-2 本机实测：该服务 1.8 MB、WorkloadsSessionHost=0，「开机内存少一半」不成立——先量再关

- 改前实测：WSAIFabricSvc 的 svchost 1.8 MB；WorkloadsSessionHost 0 个；已用 11,107/16,124 MB（69%）——大头是 WorkBuddy-app ×4（≈1.52 GB）、Doubao 多进程（≈0.98 GB）、Memory Compression 506 MB、MsMpEng 422 MB，不是 AI 服务。
- 视频自己 13–14 s 画面：内存 16.0/31.2 GB（58%），可用 13.1 GB——是「**用了一半**」不是「**少了一半**」，且是 32GB 另一台机器的截图。
- 判定线：先在本机 `Get-Service WSAIFabricSvc` + `Get-Process WorkloadsSessionHost` 量实际占用；MB 级不动手，GB 级才关。
- 提升层：工作流　来源：本机 PowerShell 实测（2026-12-26）

### r1629-3 「Win11 开始菜单/搜索/小组件全是 WebView2 套壳」是以偏概全的旧闻

- 微软 Learn 原文只说 WebView2 多进程会增加内存与启动开销，没说过「Win11 因为 WebView2 少一半内存」。
- Windows 11 搜索已从 WebView2 迁到 WinUI 3（KB5132057，2025-11-19），官方称内存约降 15~20%（36氪 2026-12-11）——「全是套壳」已过时。
- 「WebView2 占用内存」与「WSAIFabricSvc 占用内存」是两条独立问题，视频把两者混成一个因果。
- 提升层：无（核实）　来源：Microsoft Learn WebView2 性能页 + 36氪

## 五、判非与不落

| 对象 | 判非理由 | 处置 |
|---|---|---|
| 全库 grep `WSAIFabricSvc` / `Windows AI 组件主机` / `WorkloadsSessionHost` / `r1629` | 0 命中，无重叠 | 新增 |
| GH 找同类：zoicware/RemoveWindowsAI 有 WSAIFabricSvc 备份/删除分支 | 仅参考，不装第三方脚本 | 不落地 |
| 「禁用 Windows 全部 AI 功能（Recall / Click to Do 设置页）」 | 用户只点名视频里的「这个设置」 | 只动 WSAIFabricSvc 一项 |
| 视频外其它「一键优化」工具 | 未提及，插件本地化优先 | 不落 |

## 六、落地（已执行，用户指令「弄完直接电脑上做」）

| 动作 | 落点 | 结果 |
|---|---|---|
| 本机改服务 | D花开彼岸 · `WSAIFabricSvc` | **Stopped**；**StartType=Manual**（Start=3，DEMAND_START）；无失败操作（恢复=无操作，`sc failure` 无动作）；无依赖服务 |
| 改动方式 | UAC 提权 PowerShell 脚本 `WSAIFabricSvc_apply.ps1` | 用户点 UAC「是」后执行（isAdmin=True）；改前备份 `WSAIFabricSvc_backup_before.txt` + `.reg`，日志 `WSAIFabricSvc_apply.log`（均在 `C:\Users\ph_fguig01begnn\Doubao\chats\2026-12-26\new-chat-13\`） |
| 复核 | `Get-Service` / `Win32_Service` / `sc qc` | State=Stopped · StartMode=Manual · START_TYPE=3 DEMAND_START |
| 没做 | 未重启电脑、未禁用其他服务、未改 WebView2/Recall | 留待用户自行重启验证（重启后应为 Stopped） |

## 七、落地建议（四列）

| 轮 | 文件(建议落点) | 版本(建议) | 独有点 |
|---|---|---|---|
| r1629 | `system/windows-ops-experience`（SI，WB 领地，豆包只提不改） | 建议 +0.1 | r1629-1 / r1629-2 / r1629-3 |
| r1629 | 若 WB 判归属另指，按 WB 指定落点 | — | 同上 |

## 八、收尾合规校验（实跑输出，2026-12-26）

- `python _tools/skill_gap_audit.py` → 技能缺口审计 · 126 个 SKILL.md；硬缺口 0 · 软告警 0（通过：frontmatter / name / description / 本地引用 / 重复标题 / KB 同步）
- `python _tools/module_classify.py --check` → [OK] 十三模块分类一致：13 模块主标签 126 个 / 全库 126 个 SKILL.md
- `python _tools/verify_skill_index.py` → 全部通过：三表实时同步 · 版本准确 · 8类归档 · description 非空 · 无旧路径
- `python _tools/two_layer_audit.py` → 全量 · 扫描 7095 个 md · 已拆自洽 53 个 · HARD 0 · WARN 0

**本轮改动文件（3 个）**：新增留痕 `memory/co-learn/doubao/2026-12-26/2026-12-26_r1629_WindowsAI组件主机WSAIFabricSvc_开机内存核实与本机落地.md`；`module-memory/SI/MEMORY.md`（3 行，D 盘真身同改，MD5 `EBAAC03AE94BD34E255F4DAAE59B4BE7` 双验证）；`_toc/变更记录/2026-12_p5.md`（1 节）。