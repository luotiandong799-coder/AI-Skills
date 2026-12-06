---
name: computer-use-windows
display_name: Windows桌面操控
version: 1.1.0
agent_created: true
description: >-
  Windows 桌面级操控（手）：鼠标移动/点击/拖拽、键盘输入、窗口切换与前置、截图、视觉与 OCR 定位、等待与桌面级交互。优先用 windows-mcp 的 Snapshot/Screenshot/Click/Type/Shortcut/Clipboard；中文输入走剪贴板+Ctrl+V（SendKeys 不支持非 ASCII）；坐标点击仅作兜底，能用控件/键盘解决就不点坐标。需要像素级或跨应用桌面交互时结合截图+视觉/OCR。触发词：computer use、桌面操控、鼠标点击、键盘输入、截图、视觉定位、OCR定位、窗口切换、屏幕交互、GUI点击、桌面自动化。
module: PI
modules: PI,OI
---

# Windows 桌面操控（通用"手"层）

> 本技能是 Windows 操控的**输入与视觉交互层**。控件级优先走 `winapp-ui-automation`；命令行能做的优先走 `powershell-windows-cli`；引擎选择由 `windows-automation` 路由。**框架纪律由 personal-ai-os / wb-* 承担，本技能不重复。**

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

## 四、等待与验证

- 等待加载/动画完成再操作，不盲点。
- **验证按需，不每步截图**。必须取证的时机：关键动作前、状态发生变化后、发送消息后、写入/删除后、
  任务结束、出现异常、工具结果不可信。**普通连续操作不强制逐步 `Snapshot`。**
- 关键动作前先 `Ctrl+A` 清空再输入。
- 验证以"实际结果"为准（见 `wb-artifact-verification`），不只看工具返回。

## 五、与识别层衔接

- 能拿到 AutomationId/Name → 交给 `winapp-ui-automation` 控件级定位。
- 识别失败 → `windows-automation` 降级到 OCR/视觉/坐标。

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
