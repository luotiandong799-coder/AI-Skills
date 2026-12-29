## r1533B-2 · 工具失败按"它可能改了什么"分流：只读的再观察、可能变更且结果未知的先对账、没发出去的不算不确定 · 来源：同上 `agent/docs/guides/budgets-and-audit.md`（SHA `be0138b6647edb81a2a9189d27b53bbc5ff74834`）

- **★分流依据是副作用面，不是错误类型**：原文 `Tool failures are handled by what the tool could have changed`。截屏、无障碍读取、缩放、图像分析、等待、只读终端/浏览器/文件操作都算**只读**；执行命令的 `task_command` **不算只读**。
- **★只读失败 → 重新观察，不当作已变更**：失败后让模型再观察一次，只有修正次数超过 `tool_retries` 才判该步失败。
- **★"可能变更"是保守档，未知一律按可变处理**：`Unknown tools and commands are treated as mutating`；一旦结果未知或服务报告可能有副作用，该步以 `uncertain_call_id` 结束，**先对账目标现场再继续**，不许直接重试。
- **★没发出去的调用永不算不确定**：`Calls rejected before they are sent are never marked uncertain`——被参数校验或策略拦下的调用可以放心重试。
- **★重试预算与失败码要分开记账**：`tool_retries`（默认 3）只数**同一工具的连续修正**；用尽后用**最后一次读工具的失败码**报错（如 `service_transport_error`），若修正的是参数这类问题则报 `tool_retries_exhausted`。
- **★被暂停/重启打断的只读调用，结果从历史里补**：`Read-only calls interrupted by a pause or restart are answered in the saved history so the step can resume`——重放只读调用是安全的，重放写调用不是。
- **判据**：一次点击/一次提交返回超时，先问"它有没有可能已经生效"；答"可能"就只能去现场查，不能重发。
- **提升层**：工作流（GUI/远端操作的失败处置）／工具（不确定态与对账字段）／可复用 Skill（副作用分级清单）。触发词：uncertain_call_id、只读 vs 可变、tool_retries、对账、rejected before sent。

## 10. 2026-09-25 实战：读消息+回复全流程打通（微信 4.1 / D:\Weixin）
- `wechat_send.py`（skillhub）可用但需两处改造：`WECHAT_PATH` → `D:\Weixin\Weixin.exe`（正斜杠亦可）；发送必须 **Ctrl+Enter**（脚本内置 Enter 在本机只换行）。
- pywinauto 键盘 API：必须 `from pywinauto.keyboard import send_keys`，`win.send_keys` 不存在；Ctrl+Enter 写作 `send_keys('^~')`。
- 同名「微信」窗口可能 ≥2 个（登录小窗+主窗）：`app.windows()` 里取**矩形面积最大**者，别直接 `app.window(title_re=...)`（会报 2 matches）。
- 登录页判据：窗口宽 <600 → 点 `(W/2, H*0.76)` 即「进入微信」按钮。
- **整流程必须单次进程调用完成**（沙箱跨调用回收窗口，见 §6）：launch→登录→找人→读→发一气呵成。
- 截图前必须 `SetWindowPos(hwnd, TOPMOST)`（ctypes 即可），否则 WorkBuddy 窗口压在微信上，截到的是遮挡图。
- 发送三重校验沿用 §2.2：清框→粘贴→读回=原文→`^~`→设哨兵再读回=sentinel（输入框空）→截图看绿色气泡。
- 现成驱动脚本：`ph_7rfwr4fg7tu6\tools\wechat-auto\wx_reply.py`（改 `TEXT`/联系人即可复用）。
- 语音消息读不了音频；界面有「转文字」按钮可点转文字。
- **用完不关微信**（用户 2026-09-25 指定，与 VPN 规则相反）。

### 10.1 纯 windows-mcp 通道（2026-09-25 二次实测，读+发全程无需 Bash python）

- **读屏正解（2026-10-06 更正，旧结论已作废）**：`Read` 工具**可以直接读 PNG 截图**（中文会话文本清晰可读），无需 windows-mcp。此前"Read 读 PNG 被模型侧过滤 / 只能靠 `mcp__windows-mcp__Snapshot`"的结论**在本环境已不成立**，别再为读屏去接 MCP。正确链路：**PowerShell 截图落盘 → `_crop.ps1` 裁剪放大 → `Read` 读图**（截图前仍须 `SetWindowPos` 将目标窗移入屏幕内并置前，否则抓到遮挡图）。
- **windows-mcp 不在场时**：`ToolSearch(tool_names=["mcp__windows-mcp__..."])` 返回空即本会话未接线，直接切内置 PowerShell + `.ps1`（脚本内 `Add-Type` 不被拦），不要卡在 MCP 上。
- **跨调用保活正解**：Bash/python 起的 GUI 子进程跨调用被沙箱回收（§6）；**改用 `mcp__windows-mcp__PowerShell` 执行 `Start-Process "D:\Weixin\Weixin.exe"`**，进程挂在持久的 MCP server 下，跨调用存活（实测 pid 跨 5+ 次调用存活）。
- 登录：启动后 Snapshot 看到一键登录窗（头像+"进入微信"按钮）→ 直接 Click 按钮坐标（2560×1600 屏实测 (1278,919)；图像坐标 × 1.4815 = 屏幕坐标）。
- 纯 MCP 发送流（无 pywinauto）：Click 输入框 → `Clipboard(set)` → `Shortcut("ctrl+v")` → `ctrl+a`+`ctrl+c`+`Clipboard(get)` 读回校验 → `Shortcut("ctrl+enter")`（本机发送键）→ Snapshot 验证「输入框空+绿色气泡」。
- 瑶瑶会话在列表首位，直接 Click 列表行即可打开，无需 Ctrl+F 搜索。

### 10.2 登录微信：一律复用既有通道，禁止自造轮子（2026-09-30 用户强制）

**用户原话：「以后登录VX就直接点我以前给你的就行了 没这么麻烦」。** 登录微信只走下面两条既有路径，**不要**临时写"枚举窗口→取矩形→窗内找绿色按钮"那类脚本。

| 通道 | 做法 |
|---|---|
| **首选（有 python）** | 复用 `ph_7rfwr4fg7tu6\tools\wechat-auto\wx_reply.py` 的登录段：`wechat_send.launch_wechat()` 启动 → `get_win()` 取「微信」窗口 → **窗口宽 <600（登录小窗）则点 `(left+W/2, top+H*0.76)` =「进入微信」按钮** → 轮询到宽 ≥600 即登录完成 |
| **兜底（纯 windows-mcp）** | `mcp__windows-mcp__PowerShell` 跑 `Start-Process "D:\Weixin\Weixin.exe"` → `Snapshot(use_vision=true)` 看登录窗 → `Click`「进入微信」按钮（2560×1600 屏实测约 **(1280, 919)**） |

**登录成功的判据（三选一即可确认）**：① 登录窗 hwnd 消失、主窗 hwnd 出现；② `MainWindowTitle` 出现「微信」且进程数 **1 → 5**（微信登录后才拉起 WeixinAppEx 等多进程）；③ 截图见会话列表。

**本次踩的坑（别再犯）**：
- 屏幕有 DPI 缩放时，进程若 DPI-unaware，`GetWindowRect` 返回**虚拟化坐标**，与物理截图（2560×1600）不匹配 → 动态矩形扫描必然找不到按钮。要拿物理坐标须 `SetProcessDPIAware()`（且必须在**新起的 powershell.exe -File** 里调，宿主进程调可能已被固化）。
- 自造脚本若 `SetForegroundWindow` 没借 `AttachThreadInput`，目标窗没真正置前 → 点击落到 WorkBuddy 上，会误触模型选择菜单。
- 结论：**这些坑 wx_reply.py 都已处理，直接用它，别再重摸。**

## 11. DPI 坐标虚拟化：拿到的坐标不一定是屏幕像素（r740A 实拉，2026-11-14）
> 与 `engineering/pi-perception` r732A 那条的**分工**：那条管**图像内容**被服务端降采样后的坐标锚（模型看到的是缩放+padding 后的图）；本条管 **OS 窗口坐标**被 DPI 虚拟化（应用拿到的是逻辑坐标）。两条要一起过，不能互相替代。
> 来源：Microsoft Learn《High DPI Reference》(learn.microsoft.com/en-US/windows/win32/hidpi/high-dpi-reference)、《PhysicalToLogicalPoint function (winuser.h)》、《DPI_AWARENESS_CONTEXT handle (windef.h)》三页 WebFetch 200 一手全文逐字；中文版《高 DPI 参考》与《PhysicalToLogicalPoint 函式》逐串复核；CSDN 问答 2026-08-02（Per-Monitor v2 实操，社区立场仅登记不作结论来源）。≥2 独立域交叉。

### 11.1 ★ 逻辑坐标与物理坐标是两套空间，进程感知档决定拿到哪一套
官方逐字："The window seen on the screen corresponds to the physical coordinates. The application continues to work in logical space. Therefore, the application's view of the window is different from that which appears on the screen." `DPI_AWARENESS` 与 `PROCESS_DPI_AWARENESS` 的官方定义就是 "Represents DPI coordinate virtualization modes"——**它是坐标虚拟化模式，不是缩放百分比设置**。
- 判据：截图/OCR 是物理像素，DPI-unaware 进程的 `GetWindowRect`/UIA 矩形是逻辑坐标，二者不在同一空间；验收第一步是**声明本进程 awareness 档**，再谈对齐，不要一上来乘缩放系数。与 §10.2 末节已有踩坑（`SetProcessDPIAware()` 须在新起进程里调）互补：那条解决「怎么让进程 aware」，本条解释「aware 之后仍有哪些坐标不成立」。

### 11.2 ★ 五档上下文生命周期不同，且 Win8.1 后旧换算 API 已不再转换
官方逐字：`SYSTEM_AWARE` "will query for the DPI once and use that value for the lifetime of the process"（改 DPI 不刷新）；`PER_MONITOR_AWARE` "checks for the DPI when it is created and adjusts the scale factor whenever the DPI changes"；`PER_MONITOR_AWARE_V2`（Win10 1703+）才给整棵窗口树 DPI 变更通知、非客户区/菜单/对话框/comctl32/theming 自动按监视器缩放；`UNAWARE_GDISCALED`（1809+）改善 GDI 文本质量但不改变坐标虚拟化。
另：官方逐字 "In Windows 8.1 ... PhysicalToLogicalPoint and LogicalToPhysicalPoint no longer transform points. The system returns all points to an application in its own coordinate space." 必须换 `PhysicalToLogicalPointForPerMonitorDPI` / `LogicalToPhysicalPointForPerMonitorDPI`（官方定义 "regardless of the DPI awareness of the caller"）。
- 判据：跨屏拖动或用户改缩放后，**进程启动时缓存的 system DPI 与所有缓存坐标全部失效**；取目标屏/目标窗当前值用 `GetDpiForWindow` / `GetDpiForMonitor`，监听 `WM_DPICHANGED`，不要用 `GetDpiForSystem` 一把尺量全桌面。截图位图还须 `SetResolution(dpiX,dpiY)`，否则默认 96 DPI 会拉伸（CSDN 实操登记）。

### 11.3 ★ 换算锚是 hWnd，且有一组硬失败态
官方逐字："the new coordinates are in the world coordinates whose origin is (0, 0) on the desktop"、"The coordinates passed to the API have to be on the hWnd"；子窗口"only the area of overlap between the parent and the child window is converted"；"PhysicalToLogicalPoint will fail on a window that has either 0 width or height"，某些版本（含 Win7）在 `ShowWindow(SH_HIDE)` 后仍失败。
- 判据：隐藏/最小化/零尺寸窗口的坐标**不可直接换算**；先确认非零尺寸与可见，转换后还要确认点落在该 hWnd 上。GUI 自动化报坐标时固定写三件事：物理/逻辑、目标 hWnd、取样时的 awareness 档。

**提升层**：可复用 Skill（GUI 坐标验收）/ 工作流（截图-UIA 对齐前置检查）。触发词：DPI 坐标虚拟化、逻辑坐标、物理坐标、PER_MONITOR_AWARE_V2、ForPerMonitorDPI、no longer transform points、WM_DPICHANGED、GetDpiForWindow。
**来源**：Microsoft Learn 三页官方一手 WebFetch 200 逐字（2026-11-14 实拉）+ 中文版逐串复核 + CSDN 2026-08-02 实操（登记）；`coordinate virtualization` / `no longer transform points` / `PER_MONITOR_AWARE_V2` / `ForPerMonitorDPI` 全库 0 命中 ⇒ 净新。WB 不往豆包自留地两文件落地。
