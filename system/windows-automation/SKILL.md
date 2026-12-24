---
name: windows-automation
display_name: Windows 自动化路由与控件识别
version: 1.1.0
agent_created: true
module: OI
modules: OI,PI
description: 按稳定度路由 Windows 自动化引擎（windows-mcp→UIA/pywinauto→OCR→坐标），并提供 UIA/FlaUI/COM 控件定位与自适应重识别（已合并原 winapp-ui-automation）。适用：选引擎、定位桌面控件或处理 DPI/主题变化。不适用：纯 CLI（转 powershell-windows-cli）或像素输入（转 computer-use-windows）。
---

# Windows 自动化路由与控件识别（windows-automation）

统一承担 Windows 桌面操控的引擎决策层（用哪个、何时降级）与 UIA 控件识别层（如何按稳定属性定位），合并自 `windows-automation` 与 `winapp-ui-automation`（含原 `windows-ui-adaptive`）。

## 一、引擎优先级与降级流程（2026-11-08 实测口径）

| 顺序 | 引擎 | 适用 | 不可靠/降级判据 |
|---|---|---|---|
| 1 | **windows-mcp** | 沙箱内默认桌面 GUI 通道（截图/UI 树/点击/输入/窗口/剪贴板） | 不可用或元素缺失 |
| 2 | **UIA/UIA3/FlaUI · pywinauto** | 暴露无障碍树的 Win32/WPF/.NET 程序 | 元素为 0 / 连不上 / AutomationId 缺失 |
| 3 | **OCR / 视觉定位** | 自绘/Qt 类（如微信 4.x 暴露 0 元素） | 置信度低 / 多次偏移 |
| 4 | **坐标兜底** | 以上全失败且布局固定 | 最后一手，须实时取坐标 |

- **确定性失败**（元素空/报错/不支持）→ 直接降级 N+1，不重试同引擎。
- **瞬时失败**（动画未完/焦点被抢）→ 退避一次后重试同引擎；单工具失败 2 次必换路（连续 3 次失败按铁律 5 停下重新诊断）。
- **分工边界**：鼠标/键盘/截图/OCR 实操 → `system/computer-use-windows`；微信/QQ 等原生应用配方 → `system/win-native-app-automation`；文件/进程/服务/网络 → `system/powershell-windows-cli`；高风险操作 → 先过 `meta/personal-ai-os` 三级权限。

## 二、控件级识别与交互（合并自 `winapp-ui-automation`）

| 手段 | 适用 | 入口 |
|---|---|---|
| **FlaUI**（UIA3/UIA2） | .NET/C# 最强，支持全套 Pattern | `FlaUI.UIA3` NuGet |
| **pywinauto** | Python 侧，跨 UIA/Win32 后端 | `pywinauto.Application(backend="uia")` |
| **UIAutomation COM** | 纯 PowerShell，免第三方 | `New-Object -ComObject UIAutomationClient.CUIAutomation` |
| **inspect.exe / Accessibility Insights** | 人工探查控件树、取 AutomationId | Windows SDK |

- **定位属性优先级**：`AutomationId` → `Name + ControlType` → `RuntimeId / ClassName` → UI 树返回坐标（禁目测固定坐标）。
- **常用 Pattern**：`InvokePattern` / `ValuePattern` / `TextPattern` / `ExpandCollapsePattern` / `SelectionItemPattern` / `TogglePattern`；交互前先读回元素属性/状态确认目标正确。

## 三、环境自适应重识别（合并自 `windows-ui-adaptive`）

| 环境变化 | 风险 | 应对 |
|---|---|---|
| DPI / 缩放 | 像素坐标漂移 | 用 UI 树坐标 / 相对比例，禁硬编码像素 |
| 主题（浅/深） | 颜色判据失效 | 分浅深阈值，或改用非颜色特征 |
| 语言（中/英） | 文本定位失败 | 用 `ClassName` / `AutomationId` / 控件结构 |
| 窗口大小/位置 | 绝对坐标错 | 基于窗口 rect 实时计算目标区 |
| 版本升级 | 控件树结构变 | 退回视觉/OCR 重新探查 |
| 动态界面 | 目标暂不存在 | 等待+轮询确认出现再定位 |
