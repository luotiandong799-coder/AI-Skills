---
name: computer-use-windows
display_name: Windows桌面操控
version: 1.2.3
agent_created: true
description: 执行 Windows 桌面级输入与视觉操控（移动/点击/拖拽/键盘/切窗/截图/OCR 定位），优先 windows-mcp 且中文走剪贴板+Ctrl+V。适用：像素级或跨应用 GUI 交互、执行确认四步循环、Esc 急停与人工接管、高危动作单独执行。不适用：控件树识别与引擎路由（转 windows-automation）或命令行操作（转 powershell-windows-cli）。
module: PI
modules: PI,OI
---

# Windows 桌面操控（通用"手"层）

> 本技能是 Windows 操控的**输入与视觉交互层**。控件级优先走 `windows-automation`；命令行能做的优先走 `powershell-windows-cli`；引擎选择由 `windows-automation` 路由。**框架纪律由 personal-ai-os / wb-* 承担，本技能不重复。**

## 一、工具选择（优先 windows-mcp 原语）

| 动作 | windows-mcp 工具 |
|---|---|
| 看屏/取 UI 树 | `Snapshot(use_vision, use_ui_tree)` |
| 截图 | `Screenshot` |
| 点击 | `Click`（优先 UI 树元素坐标） |
| 输入 | `Type`（仅 ASCII） |
| 快捷键 | `Shortcut` |
| 中文/复杂文本 | `Clipboard` set → `Ctrl+V` |

- **中文输入不走 `Type`**（SendKeys 不支持非 ASCII）→ 先 `Clipboard` 设值，再 `Ctrl+V`（实证见 win-native-app-automation §1）。
- 坐标换算用 `Snapshot` 返回的 `Screenshot Coordinate Scale`；**优先用 UI 树元素坐标，不目测**。

## 二、窗口管理

- 前置/还原：`SetForegroundWindow` 单独调用常失败，需 `AttachThreadInput` 借前台线程（代码见 win-native-app-automation §2.1）。
- 每次键事件前复核 `GetForegroundWindow() == 目标 hwnd`，不等就重做 Force。
- 最小化窗口：Click 任务栏按钮（坐标从 UI 树读）。

## 三、视觉 / OCR 定位

- 截图 → 读 UI 树/视觉 → 定位目标；无稳定控件时按**颜色/形状/比例区域**识别（如微信发送按钮绿 `#07C160` 判据）。
- 坐标点击仅兜底；能用键盘/控件解决就不点坐标。
- 截图需要语义理解、OCR 提取或多引擎读图 → `engineering/multimodal-intelligence`（读图引擎故障转移链不进本技能）。

## 四、等待与验证

- 等待加载/动画完成再操作，不盲点。
- **验证按需，不每步截图**。必须取证的时机：关键动作前、状态发生变化后、发送消息后、写入/删除后、
  任务结束、出现异常、工具结果不可信。**普通连续操作不强制逐步 `Snapshot`。**
- 关键动作前先 `Ctrl+A` 清空再输入。
- 验证以"实际结果"为准（见 `wb-artifact-verification`），不只看工具返回。

## 五、与识别层衔接（相邻路由）

| 场景 | 走哪 |
|---|---|
| 控件树识别与引擎路由 | `windows-automation` |
| 命令行操作 | `powershell-windows-cli` |
| 读截屏（多引擎视觉理解/OCR 提取/故障转移） | `engineering/multimodal-intelligence` |

- 能拿到 AutomationId/Name → 交给 `windows-automation` 控件级定位。
- 识别失败 → `windows-automation` 降级到 OCR/视觉/坐标。
- 截图需要语义理解、OCR 提取或多引擎读图 → `engineering/multimodal-intelligence`（读图引擎故障转移链不进本技能）。


## 执行确认四步循环（2026-12-29 合并自插件 dsh-computer-use-win@0.7.3）

每步按 观察 → 定位 → 执行 → 确认 推进：先看当前状态，定位目标（UI 树优先），执行最小动作，再确认状态变化确实发生。每步结果四态：`confirmed` / `unconfirmed` / `pending` / `rejected`。

- 交互动作就地声明预期效果（`expectEffect`）或等待条件（`wait_for`，含 url / network_idle / network_status），确认状态变化后才走下一步——不是「点了就完」。
- `unconfirmed` 不推进下一步；`rejected` 停下查因，不原样重试撞运气。
- 与 §四等待与验证同源：验证按需取证、以实际结果为准（见 `wb-artifact-verification`）。

## 急停/人工接管安全模型（合并自插件 dsh-computer-use-win@0.7.3）

- 急停随时可用：键鼠接管期间按 `Esc` 立即中止；物理角落急停（光标停靠屏幕左上角 500ms）阻断前台物理键鼠输入，移出自动恢复。
- 登录/验证码不超时：登录、扫码、验证码等待不触发操作超时，期间暂停截图与页面读取；人工完成后经只读核对再恢复写入。
- 密码/OTP 人工盲接管：密码框、验证码框在派发动作前直接拦截转人工，机器不碰。
- 高危硬闸：拒绝 `Ctrl+Alt+Delete` 等系统级危险键与破坏性终端命令；不可逆/破坏性动作必须单独确认（见下节）。

## 高危动作单独执行（合并自插件 dsh-computer-use-win@0.7.3）

- 提交、发送、删除、支付必须单独执行，不许混进批量步骤。
- 执行前等控件就绪（`expect`）；用区域限定（`target.within`）区分不同区域的同名按钮。
- 中断后先看哪些步骤已完成、哪些没做，再继续，不盲目重放。
- 操作经验「说了才学」：只学脱敏后的经验，写入受审批闸；本机无该插件时按「用户说学才把操作细节写进长期记忆」执行。
- 不迁（原生绑定）：`batch`/`expectEffect`/`wait_for` 工具参数协议、takeover 独立进程 Esc 监听、浏览器扩展三档权限、工作流录制/受控回放引擎绑定 dsh-computer-use-win 插件运行时；未装该插件时用 windows-mcp 原语按同一纪律执行；全文见 `references/2026-12-29_并入_dsh-computer-use-win.md`。


## r1129C · 点击"没反应"的六个底层原因：准入、完整性、边框、DPI、绘制、搜索

来源：Microsoft Learn `SetForegroundWindow`、`SendInput`、`GetWindowRect`、`DwmGetWindowAttribute`、`GetDpiForWindow`、`SetThreadDpiAwarenessContext`、High DPI Desktop Application Development、UI Automation 总览、`PrintWindow`、`IUIAutomationElement::FindAll`，2026-12-06 r1129C 逐页实拉。

1. **★`SetForegroundWindow` 是准入制，不是"再调一次就行"**：必须**同时**满足——调用方是桌面应用（非 UWP）、前台进程没调过 `LockSetForegroundWindow`、没有活动菜单；**并且至少满足一条**——前台锁超时（`SPI_GETFOREGROUNDLOCKTIMEOUT`）已过、调用方就是前台进程、调用方由前台进程启动、当前没有前台窗口、调用方收到过最后一次输入事件、前台或调用方正在被调试。不满足时系统**只闪任务栏按钮并返回 0**，不会报错。`AllowSetForegroundWindow` 只能授权**一次**，对方下次收到用户输入或再次被授权即失效。→ 判据：**连续调用同一 API 失败，应改走"授予一次 + 立刻切换"，而不是循环重试**。→ **提升层**：工具。
2. **★`SendInput` 被 UIPI 静默拦截：返回 0，且 `GetLastError` 不说明原因**：应用只能向**同等或更低完整性级别**的进程注入输入。另外它**不重置键盘当前状态**，发之前已按住的键会混进事件流，官方建议先用 `GetAsyncKeyState` 检查并纠正；注入的事件串行插入、不与用户或其他注入交错。→ 判据：**点击/输入"没反应又没报错"，先看目标窗口是否以管理员提权运行**；提权目标只能换 UIA 控件调用或同权限启动。→ **提升层**：工具。
3. **★`GetWindowRect` 自 Vista 起包含看不见的调整边框，而且被 DPI 虚拟化**：要"可见边界"必须用 `DwmGetWindowAttribute` + `DWMWA_EXTENDED_FRAME_BOUNDS`；注意 DWM 边界**不按 DPI 调整**，而 Window Rect 是调整过的——两者不能混用。返回矩形的右下角坐标是**排他**的（该像素在矩形外）。→ 判据：**截图裁剪用 DWM 边界、点击用客户区坐标，混着用就整体偏移几个像素**。→ **提升层**：工具。
4. **★同一组坐标在不同 DPI 感知模式下含义不同**：`GetWindowRect` 的结果取决于**调用进程**的 awareness——`UNAWARE` 进程眼中所有屏都是 96 DPI 并被位图拉伸，`SYSTEM` 用主屏 DPI，只有 `Per-Monitor V2` 才拿到每屏原始像素。`GetDpiForWindow` 的返回值同样随 awareness 变（UNAWARE 恒 96、SYSTEM 返回系统 DPI、PM 返回窗口所在显示器 DPI）；`SetThreadDpiAwarenessContext` 可临时改当前线程并**返回旧上下文供恢复**。→ 判据：**多屏不同缩放时，点击坐标必须按"目标窗口所在屏"的 DPI 换算（physical = logical × dpi / 96），换算基准不是主屏**。→ **提升层**：工具。
5. **★`PrintWindow` 的画面是目标进程画出来的，不响应的窗口拿不到**：它把窗口"打印"到指定 DC，机制是让窗口所属应用处理 `WM_PRINT`（或 `WM_PRINTCLIENT`）——**不实现该消息的窗口只能得到空白/残缺内容**；且这是**同步阻塞调用**，目标卡住会拖住调用线程。→ 判据：**后台截图优先用系统级抓屏，`PrintWindow` 只在确认目标支持 `WM_PRINT` 时用**。（GPU 合成窗口常返回全黑，属经验现象，未在官方页面核实，只作风险提示。）→ **提升层**：工具。

6. **★桌面级 UIA 搜索不能用 `Descendants`，也不能搜祖先**：`FindAll` 的 scope 相对调用元素；**在桌面根上枚举顶层窗口必须用 `TreeScope_Children`**——用 `Descendants` 会遍历整棵子树（数千项）并可能栈溢出；`TreeScope_Ancestors` **不是合法 scope**，想从控件往上找窗口只能自己逐级 `TreeWalker`。另外：**若客户端要在自己的 UI 里找元素，所有 UIA 调用必须放到另一个线程**，否则会自我阻塞。→ 判据：**"枚举窗口"与"在窗口内找控件"是两种 scope，写错一个就是卡死或栈溢出**。→ **提升层**：工具。

判非：原技能只有"SetForegroundWindow 常失败→AttachThreadInput"一句与 Snapshot/Click 原语，没有准入条件、UIPI 静默失败、DWM 边界、DPI 换算基准、PrintWindow 的绘制机制与 UIA 搜索 scope，重叠 <20%。

触发词：SetForegroundWindow 返回 0、前台锁超时、AllowSetForegroundWindow、闪任务栏、UIPI、完整性级别、SendInput 返回 0、GetAsyncKeyState、DWMWA_EXTENDED_FRAME_BOUNDS、GetWindowRect 不可见边框、DPI 虚拟化、GetDpiForWindow、SetThreadDpiAwarenessContext、Per-Monitor V2、PrintWindow、WM_PRINT、TreeScope_Children、TreeScope_Descendants、FindAll 栈溢出、UIA 独立线程。

## r1181C-1 · 状态表示先 AX 文本、截图只作兜底：省 token 且可做文本 diff（来源：WaytoAGI《Codex Computer-Use Harness 架构解析》2026-12-06 实拉，原文为 macOS 分析，机制学习不照搬 API）

- **原文事实**：Computer-Use 两条状态路线——`Accessibility Snapshot`（读无障碍树，对节点执行 Action）与 `Screenshot`（截图，对坐标执行 Action）。原文判断：`AX Snapshot 是文本，经过格式化处理后，消耗的 Token 基本都要比 Screenshot 少的多`；`文本的 Diff 成本要远低于图像`，UI 布局变动很小时文本 diff 也小，`长程任务下可能会带来比较可观的 token 节省`；但 `部分页面内容无法被 Accessibility 记录（比如说基于 Canvas 的应用），这个时候 Screenshot 是唯一解`。Codex 的选择是 `第一选择的就是 Accessibility Snapshot，只有在特殊场景或卡壳后，才会使用 Screenshot 方案`。
- **判据**：① 默认先取 UI 树/无障碍树，把界面变成**有节点编号的文本**；只有树里没有目标（Canvas、自绘、图像按钮、树明显不完整）才退截图。② 长任务里优先文本 diff 前后状态，别每一步都传整张图；截图是"像素证据"，不是默认状态通道。③ 卡住时允许一次截图兜底，但要把"为什么树不够"记下来，别把兜底变成常规。
- **Windows 落地**：用 UIA 树（`AutomationElement`/`TreeWalker`）作第一状态源；截图仅用于 Canvas/自绘控件/视觉校验。不要照搬 macOS 的 AX API 名称。
- 提升层：工具（状态采集）/ 工作流（长任务上下文成本）。触发词：AX Snapshot、Accessibility Tree、Screenshot fallback、文本 diff、Canvas、token 节省、先树后图。

## r1181C-2 · 不抢控制权：焦点/鼠标/键盘/剪贴板四资源分治，优先进程内响应而非全局注入（来源：同上，2026-12-08 r1181C 实拉）

- **原文事实（问题）**：`Agent 总是和人抢鼠标`会让 Computer-Use 无法落地；控制权主要体现在 `鼠标，键盘，剪贴板和焦点`四个方面。
- **原文事实（分治）**：焦点——先暂停屏幕合成（`WindowServerSPI.disableUpdate()`），向目标 App 发合成的 `NSEventSubtypeApplicationActivated`，再恢复合成（`reenableUpdate()`），让后台 App 以为自己被激活但不真的切前台；鼠标——优先找控件的 `AXPress`/`AXPick` Action 在 App 内响应，不行才按目标窗口坐标合成事件并用 `CGEventPostToPid(pid, event)` 直接投给目标进程，不走全局 `CGEventPost`，最后画一个假光标；键盘——优先 `AXUIElementSetAttributeValue` 写值，其次 `CGEventKeyboardSetUnicodeString` + `CGEventPostToPid`，最后才借系统剪贴板 `⌘V`；剪贴板——写入前备份原内容，目标 App 消费后恢复，降低对人类的影响。
- **判据**：① 能用**控件级 Action**（UIA Invoke/Value/Select Pattern）解决，就不要发全局鼠标键盘事件；全局事件是抢控制权的根因。② 必须注入时，事件要**定向到目标进程/窗口**，不要动系统全局指针与前台焦点。③ 焦点、鼠标、键盘、剪贴板是四个独立资源，各自要有"进入前备份、退出后恢复"的边界；只处理焦点不恢复剪贴板，仍会污染用户。④ 让用户看见"Agent 在操作"可以用非侵入式指示（如假光标/状态条），但指示不能变成真实抢占。
- **Windows 落地**：优先 UIA Pattern；需要注入时用面向目标窗口的消息/输入路径，避免移动真实鼠标；剪贴板先读原值再恢复。原文 macOS API 只作分工参考，不直接套用。
- 提升层：工具（输入执行）/ 工作流（人机共用一台机的协作纪律）。触发词：抢鼠标、控制权、焦点、AXPress、CGEventPostToPid、假光标、剪贴板恢复、UIA Pattern、进程内响应。

## r1181C-3 · Harness 三段分层：模型只写最小动作，薄网关做校验与审批，重平台逻辑沉到服务层（来源：同上，2026-12-08 r1181C 实拉）

- **原文事实（链路）**：模型结合用户需求、App 状态与 Computer-Use Skill Prompt，直接给一段 JS；代码跑在 `node_repl`，通过 `nodeRepl.rpc("sky", {type:"execute", method:"click", args:[...]})` 转发给**另一个 Node 服务进程**；该服务进程是 `很薄的网关层`，负责 `RPC 的转发`、`入参出参校验`、`权限审批`；再交给 `SkyComputerUseService` 这个后台 Swift 程序，后者承担 `很重的逻辑处理`：AXTree/Screenshot 处理、坐标 or 元素定位、Action 指令转发，最后附着到目标 App 执行。
- **判据**：① 模型侧接口要薄：只表达"点哪个节点/做什么动作"，不要把坐标换算、树解析、权限判断写进提示词。② 模型与平台之间必须有**独立网关**做 schema 校验与权限审批；校验失败在网关拒绝，不要等平台层执行到一半才报错。③ 平台重逻辑（树/图/坐标/分发）沉到服务层，模型只拿结构化结果；这样换模型不换实现，换平台只换服务层。④ 每一段只做一件事：REPL 负责执行模型产出的脚本，网关负责准入，平台服务负责落地。
- 提升层：工作流（Agent 工具架构）/ 工具（动作分发）。触发词：node_repl、薄网关、入参出参校验、权限审批、平台服务层、AXTree 处理、坐标定位、Action 转发、三段分层。

## r1516B-3 · 指针移动只认桌面绝对坐标：窗口相对坐标一律拒绝，不做"猜偏移"的自动换算（来源：docs.openclaw.ai `releases/2026.12.3`，2026-12-22 r1516B 实拉；逐串命中 `Rejects window-relative pointer moves on Windows and Linux instead of moving to the wrong place. To move the pointer, use coordinates from a desktop screenshot. Window clicks and Mac behavior are unchanged`）

- **★坐标必须先回答"属于哪个坐标系"**：屏幕绝对 / 窗口相对 / 元素相对。窗口相对坐标在 Windows/Linux 上会**落到错的地方**（标题栏、不可见边框、DPI 虚拟化、多屏偏移叠加），官方选择直接**拒绝**而不是换算。
- **★规则：移动类动作只接受屏幕绝对坐标**——来源必须是**桌面截图**读出的点（或 UI 树给出的屏幕坐标）；窗口相对坐标报错。窗口内**点击**可以带窗口上下文（本来就是传给该窗口的），**移动指针不可以**——两者不是同一个语义。
- **★为什么禁止自动换算**：窗口位置在"截图 → 计算 → 执行"之间可能已变（被移动、最大化、切屏、DPI 变化），换算出的点会打到别的窗口上。**误点比报错贵得多**：报错可重试，误点可能已经提交/删除。
- **★判据**：坐标入参强制带 `frame: screen|window|element` 字段；移动动作遇到 `window` 直接拒绝并提示"改用桌面截图的绝对坐标"；缺 `frame` 字段同样拒绝，不许默认成 screen。
- **提升层**：工具（坐标系显式化 + 拒绝策略）。触发词：窗口相对坐标、window-relative、指针移动、桌面截图取点、坐标系字段、误点、不做自动换算。

## r1615C-2 · 桌面操控 Agent 的默认拒绝边界（macOS 本地参考实现）：不可逆词必确认、权限被拒留降级路径、推理只回环

- **来源**：GitHub `PycKamil/skyfall` `SECURITY.md`（SHA `453d3061f7df37d3e425dcfa79310940f76fe41c`），2026-12-26 r1615-C 经 GitHub MCP 实拉；方法可迁移到 Windows/其他桌面操控。
- **★确认闸由动作词触发而非模型置信度**：任务或元素标签出现 `delete`/`submit`/`empty trash` 等不可逆词即 `needs_confirmation`，级联只报告、`never auto-acts, whatever the confidence`；必须用户物理点击确认，只有用户在设置里主动选 "Never ask" 才关闭所有确认（默认关，每次选择都解释）。
- **★本地边界**：推理进程内走 `liblitert-lm.dylib`，热路径无 server/HTTP client/subprocess；除模型下载与更新检查外无网络；任何推理 endpoint 只许 loopback 或进程内，non-loopback 直接拒；屏幕帧/提示/转写/动作日志不出机器，应用自身不出现在自己的截图里（`.sharingType .none`）。
- **★权限降级矩阵可诊断**：Accessibility 拒→`--tree-file` fixtures 仍可用、live tree 不可用；Screen Recording 拒→vision 无 grounding，但 tree 路径仍可用；Microphone 拒→键入请求仍可用。不要因一项权限被拒就断言“整个 Agent 不可用”。
- **★模型与更新完整性**：下载物对 `config/models.lock`（onboarding）或 `config/runtime.lock`（release）的 SHA-256 校验，不匹配删文件并报告；bundle 需 Developer ID + hardened runtime + notarized，`spctl --assess` + `stapler validate` 验 DMG 与 ticket；更新只接受同 Developer ID team、同 bundle id，且新版本起不来要恢复旧版。
- **判据**：GUI Agent 提权前先测三条——不可逆动作是否不依赖置信度硬拦、权限缺失是否有降级路径与明确提示、联网端点是否只回环。**提升层**：工作流（不可逆动作确认闸）／工具（权限降级矩阵）／可复用 Skill（local-only 安全边界清单）。触发词：needs_confirmation、irreversible words、physical click、Never ask、loopback inference、permission degradation、models.lock、stapler validate、rollback on failed launch。
