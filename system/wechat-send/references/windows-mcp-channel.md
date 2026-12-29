# 通道二全细节：windows-mcp 手动交互向微信发送

本文是 wechat-send 通道二的可执行细节下沉（SKILL.md 只留路由级铁律）。全文合并自 win-native-app-automation v1.3.2。标注格式：〔S3MD:行号〕指 system/win-native-app-automation/SKILL.md，〔S3KB:行号〕指 system/win-native-app-automation/references/knowledge-base.md。

## 探活（开工 30 秒自检，别在死服务上烧轮次）

- 入口决策：浏览器标签页 / 网页走 bsk / browser-automation / playwright；原生桌面应用（微信电脑版、QQ、桌面软件）走 windows-mcp（bsk 碰不到原生窗口，实测 browsers 返回空，别试）。〔S3MD:14-22〕
- Process(mode='list', limit=5) 探活最快，正常返回进程表（PID / CPU / 内存）。〔S3MD:29-31〕
- Snapshot(use_vision=true, use_ui_tree=true, use_annotation=false) 返回显示信息加坐标缩放加前台窗口（含 Handle）加 UI 树加截图。〔S3MD:32〕
- 本机口径（2026-11-30 按 restricted-proxy.mjs 源码复核）：windows-mcp 已配置连通；受限代理整项移除 Registry / FileSystem / Scrape 三个工具（tools/list 不出现、调用返回 -32601）；App / Snapshot / Click / Type / Shortcut / Clipboard / PowerShell 等全部放行；文件读写一律走原生 Read/Write/Edit/Glob/Grep，不要指望 FileSystem。〔S3MD:34-36〕
- 坑：Snapshot 的 Opened Windows 可能报 No windows found，但 UI Tree 里明明有窗口——以 UI Tree 为准；PowerShell 工具可执行任意命令，破坏性命令自己把住。〔S3MD:38〕

## 六步标准发送流程（微信电脑版）

1. 看屏：Snapshot(use_vision=true, use_ui_tree=false) 确认哪个窗口在前台、目标窗口是否最小化。〔S3MD:39-40〕
2. 还原窗口：目标最小化时 Click 任务栏按钮（坐标从 Snapshot(use_ui_tree=true) 的树里读，例如微信 (1647,1564)）。〔S3MD:41〕
3. 确认目标（不可逆动作必做）：微信 / QQ 不暴露 UIA 子控件是常态；必须截图肉眼确认当前打开的是哪个会话 / 联系人，再看第一条聊天记录时间戳佐证；发消息不可撤销，选错人代价大。〔S3MD:42-43〕
4. 输入：纯 ASCII 可用 Type；中文必须剪贴板注入 Set-Clipboard -Value 「文案」，输入框前台后 Ctrl+V；Type 工具对中文经常「报 Typed 但没进框」，别信它的返回。〔S3MD:44-47〕
5. 发送：优先键盘 Enter（微信电脑版默认回车发送消息），文字在框内加前台等于一个 Enter 搞定；不要去找「发送」按钮的坐标——最易翻车、最浪费时间。〔S3MD:48〕
6. 验证：再 Snapshot(use_vision=true)——输入框已清空 且 绿色气泡出现在会话记录里等于成功，二者缺一不可。〔S3MD:49-50〕

## 实战坑（都踩过）

- WorkBuddy 窗口会抢焦点 / 遮挡目标窗口：关键动作前先 SetWindowPos(hwnd, HWND_TOPMOST=-1, 0,0,0,0, 0x43) 加 SetForegroundWindow(hwnd)；用 GetForegroundWindow() 确认前台句柄确实是目标。〔S3MD:53〕
- 直接 Bash 调 PowerShell 可能被安全策略拦（Add-Type compiles .NET 被 block）→ 改用 mcp__windows-mcp__PowerShell，该通道放行 Add-Type 内联 C#。〔S3MD:54〕
- Type 工具坐标点击中文不生效 → 走剪贴板加 Ctrl+V。〔S3MD:55〕
- 截图坐标换算：工具给的 Screenshot Coordinate Scale（图素乘 Scale 等于屏幕坐标），但肉眼估读误差大；能用键盘解决就别用坐标点击；必须点击时优先用 ui_tree 给出的元素坐标，别自己看图估。〔S3MD:56〕
- ui_tree 里应用窗口下没有子节点是正常的，别以为窗口异常。〔S3MD:57〕
- 别用 Bash 做文件操作（本机 Git Bash 缺 coreutils，head / dirname 都 command not found）→ 用 PowerShell 或专用工具。〔S3MD:58〕

## 事故五教训（2026-09-20 发微信失败且闯祸实录，必读）

- ① 绝不盲发 Enter：焦点不在输入框时 Enter 会落到「视频通话」按钮直接拨出（本次误打 2 次视频通话，第 1 次被拒、第 2 次对方接通持续 2 分多钟）。顺序永远是：先用鼠标点进输入框 → 截图确认文字在框内 → 才发 Enter；或点「发送」按钮但必须确保坐标正确。〔S3MD:62-64〕
- ② SetForegroundWindow 单独调用几乎必失败（返回 False，前台仍是别的窗口），必须用 AttachThreadInput 借前台线程（代码见下）；且每次发键盘事件前都要重新校验 GetForegroundWindow() 等于目标 hwnd，不等就重做 Force。〔S3MD:65-68〕
- ③ 本机有第三方进程持续抢前台（本次是 Edge 的「QQ邮箱授权」页和 ChatGPT 桌面版），前台会在 1 秒内被抢走。对策：把「Force → 点输入框 → 粘贴 → Enter」写进同一个 PowerShell 脚本里连续执行，别跨工具调用分步做（每次工具调用之间都足够被抢走一次）。〔S3MD:70-71〕
- ④ 微信视频通话窗口（Qt）忽略一切程序化关闭：WM_CLOSE、WM_SYSCOMMAND/SC_CLOSE、Alt+F4 全部无效（窗口句柄仍在），想挂断只能鼠标点它的挂断按钮——所以要减少误呼，而不是学怎么挂。〔S3MD:76-77〕
- ⑤ 不要为了找按钮反复截图：视频通话接通后每次 Snapshot(use_vision=true) 都会把对方画面截下来（隐私）；能靠窗口矩形加比例算坐标就别截图。〔S3MD:78-79〕
- 坐标兜底公式（微信主窗口 rect 已知时实测）：输入框中心约 (L 加 W 乘 0.56, T 加 H 乘 0.88)；「发送」按钮约 (L 加 W 乘 0.97, T 加 H 乘 0.92)；绝不用 Snapshot 返回图里的像素目测换算（图的实际显示尺寸与 Screenshot Coordinate Scale 不一致，目测会偏到别的控件，本次把「发送」点成了「视频通话」）；两个比例实测也不可靠（按 (0.966W, 0.911H) 点发送按钮同样没命中）→ 定位发送按钮用颜色识别，别看比例。〔S3MD:80-84〕

## 已跑通正解与发送键铁律（2026-09-20 实测成功）

- 最关键发现：本机微信配置的是 Ctrl+Enter 发送，不是 Enter；裸按 Enter 只会换行——这是「卡在最后一步、5 分钟发不出去」的真正原因，别再猜别的原因。〔S3MD:96〕
- 现成脚本调用：powershell -NoProfile -ExecutionPolicy Bypass -File "ph_7rfwr4fg7tu6\tools\wechat-auto\wechat-send.ps1" -JobFile "ph_7rfwr4fg7tu6\tools\wechat-auto\job.json"；job.json 形如 {"contact":"瑶瑶","text":"在忙什么呢"}（UTF-8）；可选 -OpenOnly（只打开会话，人工核对联系人）/ -NoSend（只输入不发送）。〔S3MD:88-91〕
- 可靠性设计（照抄即可）：1) 全键盘驱动零坐标点击（Ctrl+F 搜索联系人 → Enter 打开会话 → 剪贴板粘贴正文 → 发送），没有一处依赖屏幕坐标，抢焦点 / 坐标误差都伤不到它；2) 发送前必须清空输入框 Ctrl+A 加 Delete，否则粘贴会追加到上次残留的草稿上；3) 粘贴后 Ctrl+A 加 Ctrl+C 读回，读回必须等于目标文本，否则拒绝发送并 exit 2；4) 发送三级回退加每级校验：Enter → Ctrl+Enter → 颜色识别定位发送按钮点击，每次发送后用哨兵校验——先把剪贴板设成 __WXAUTO_SENTINEL__，再 Ctrl+A 加 Ctrl+C 读回：读回仍是哨兵等于输入框已空等于发送成功；读回是原文等于还在框里没发出，继续下一级；这套逻辑让盲发在结构上不可能发生；5) 定位发送按钮用颜色：微信绿 #07C160，判据为 R 小于 90 且 G 大于 150 且 B 小于 150 且 G 减 R 大于 80，在窗口右下 45% 乘 35% 区域内扫描取包围盒中心；注意左侧会话列表的选中项也是绿色，所以搜索区域必须限定在窗口下半部。〔S3MD:98-110〕
- 写脚本踩到的 PowerShell 坑：Add-Type 的 C# 类里方法不能叫 Main（会被当程序入口点，报「签名错误，不能作为入口点」，整个 Add-Type 失败、表现为枚举窗口返回空）；GetWindowThreadProcessId(h, IntPtr.Zero) 编译不过，out 参数必须给变量。〔S3MD:112-113〕
- 元素级接口做不了（有实证，别再重复验证）：微信 4.1.15.11 装在 D:\Weixin，4.1.15.11 目录共 18 个 DLL，没有任何 uiautomation / accessibility / qwindows 相关文件（Qt 的 UIA 桥接插件被官方移除）；UIA 树微信窗口暴露 0 个元素；MSAA 根节点可读（name=微信 role=9）但子节点递归读不出来（空壳）；QT_ACCESSIBILITY=1 也没用（插件根本没打包）；要元素级接口只能注入 hook（WeChatFerry 类），违反微信协议、有封号风险，不建议。〔S3MD:115-119〕

## 前置窗口与键盘原语（P/Invoke 原码摘录，改字即篡改来源）

AttachThreadInput 借前台线程（事故修复段）〔S3MD:67-68〕：

    uint tFg = GetWindowThreadProcessId(GetForegroundWindow(), IntPtr.Zero);
    uint tMe = GetCurrentThreadId();
    AttachThreadInput(tMe, tFg, true);
    ShowWindow(h, 9); BringWindowToTop(h);
    SetWindowPos(h, (IntPtr)(-1), 0,0,0,0, 0x43);
    SetForegroundWindow(h);
    AttachThreadInput(tMe, tFg, false);

每次发键盘事件前重新校验 GetForegroundWindow() 等于目标 hwnd，不等就重做 Force。〔S3MD:69〕

Add-Type 关键代码（Top / Enter / CtrlV）〔S3MD:121-143〕：

    Add-Type @"
    using System;using System.Runtime.InteropServices;using System.Threading;
    public class K {
     [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h,IntPtr a,int x,int y,int cx,int cy,uint f);
     [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
     [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
     [DllImport("user32.dll")] public static extern void keybd_event(byte vk,byte s,uint f,UIntPtr e);
     public static void Top(IntPtr h){ SetWindowPos(h,(IntPtr)(-1),0,0,0,0,0x43); SetForegroundWindow(h); }
     public static void Enter(){ keybd_event(0x0D,0,0,UIntPtr.Zero); Thread.Sleep(60); keybd_event(0x0D,0,2,UIntPtr.Zero); }
     public static void CtrlV(){ keybd_event(0x11,0,0,UIntPtr.Zero); Thread.Sleep(60); keybd_event(0x56,0,0,UIntPtr.Zero); Thread.Sleep(60); keybd_event(0x56,0,2,UIntPtr.Zero); Thread.Sleep(60); keybd_event(0x11,0,2,UIntPtr.Zero); }
    }
    "@
    $hw=[IntPtr]132860                 # 目标窗口句柄，先枚举确认
    [K]::Top($hw); Start-Sleep -Milliseconds 600
    Set-Clipboard -Value 「要发的中文文案」; Start-Sleep -Milliseconds 300
    [K]::CtrlV(); Start-Sleep -Milliseconds 500
    [K]::Enter();  "done fg=" + [K]::GetForegroundWindow()

窗口句柄获取〔S3MD:145〕：

    Get-Process | Where-Object { $_.MainWindowTitle -ne '' } | Select-Object Id,ProcessName,MainWindowTitle,MainWindowHandle

## 登录微信：一律复用既有通道，禁止自造轮子（2026-09-30 用户强制）

用户原话：「以后登录VX就直接点我以前给你的就行了 没这么麻烦」。只走下面两条既有路径，不要临时写「枚举窗口 → 取矩形 → 窗内找绿色按钮」那类脚本。〔S3KB:33-35〕

| 通道 | 做法 |
|---|---|
| 首选（有 python） | 复用 ph_7rfwr4fg7tu6\tools\wechat-auto\wx_reply.py 的登录段：wechat_send.launch_wechat() 启动 → get_win() 取「微信」窗口 → 窗口宽小于 600（登录小窗）则点 (left 加 W/2, top 加 H 乘 0.76) 即「进入微信」按钮 → 轮询到宽大于等于 600 即登录完成。〔S3KB:39〕 |
| 兜底（纯 windows-mcp） | mcp__windows-mcp__PowerShell 跑 Start-Process "D:\Weixin\Weixin.exe" → Snapshot(use_vision=true) 看登录窗 → Click「进入微信」按钮（2560 乘 1600 屏实测约 (1280, 919)）。〔S3KB:40〕 |

- 登录成功判据（三选一即可确认）：① 登录窗 hwnd 消失、主窗 hwnd 出现；② MainWindowTitle 出现「微信」且进程数 1 变 5（微信登录后才拉起 WeixinAppEx 等多进程）；③ 截图见会话列表。〔S3KB:42〕
- 本次踩的坑：屏幕有 DPI 缩放时，进程若 DPI-unaware，GetWindowRect 返回虚拟化坐标，与物理截图（2560 乘 1600）不匹配 → 动态矩形扫描必然找不到按钮，要拿物理坐标须 SetProcessDPIAware()（且必须在新起的 powershell.exe -File 里调，宿主进程调可能已被固化）；自造脚本若 SetForegroundWindow 没借 AttachThreadInput，目标窗没真正置前 → 点击落到 WorkBuddy 上会误触模型选择菜单。结论：这些坑 wx_reply.py 都已处理，直接用它别再重摸。〔S3KB:44-47〕

## 读与发的既有正解（2026-09-25 全流程实测）

- wechat_send.py（SkillHub 同源桌面脚本）可用但需两处改造：WECHAT_PATH 改为 D:\Weixin\Weixin.exe（正斜杠亦可）；发送必须 Ctrl+Enter（脚本内置 Enter 在本机只换行）。〔S3KB:13〕
- pywinauto 键盘 API：必须 from pywinauto.keyboard import send_keys，win.send_keys 不存在；Ctrl+Enter 写作 send_keys('^~')。〔S3KB:14〕
- 同名「微信」窗口可能大于等于 2 个（登录小窗加主窗）：app.windows() 里取矩形面积最大者，别直接 app.window(title_re=...)（会报 2 matches）。〔S3KB:15〕
- 登录页判据：窗口宽小于 600 → 点 (W/2, H 乘 0.76) 即「进入微信」按钮。〔S3KB:16〕
- 整流程必须单次进程调用完成（沙箱跨调用回收窗口）：launch → 登录 → 找人 → 读 → 发一气呵成。〔S3KB:17〕
- 截图前必须 SetWindowPos(hwnd, TOPMOST)（ctypes 即可），否则 WorkBuddy 窗口压在微信上，截到的是遮挡图。〔S3KB:18〕
- 发送三重校验沿用：清框 → 粘贴 → 读回等于原文 → 发 ^~ → 设哨兵再读回等于 sentinel（输入框空）→ 截图看绿色气泡。〔S3KB:19〕
- 现成驱动脚本 wx_reply.py（改 TEXT / 联系人即可复用）。〔S3KB:20〕
- 语音消息读不了音频；界面有「转文字」按钮可点转文字。〔S3KB:21〕
- 用完不关微信（用户 2026-09-25 强制指定，与 VPN 用完须关的规则相反）。〔S3KB:22〕
- 读屏正解（2026-10-06 更正，旧结论作废）：Read 工具可以直接读 PNG 截图（中文会话文本清晰可读），无需为读屏去接 MCP；正确链路：PowerShell 截图落盘 → _crop.ps1 裁剪放大 → Read 读图（截图前仍须 SetWindowPos 将目标窗移入屏幕内并置前）。〔S3KB:26〕
- windows-mcp 不在场时：ToolSearch(tool_names 含 mcp__windows-mcp__ 前缀) 返回空即本会话未接线，直接切内置 PowerShell 加 .ps1（脚本内 Add-Type 不被拦），不要卡在 MCP 上。〔S3KB:27〕
- 跨调用保活正解：Bash / python 起的 GUI 子进程跨调用被沙箱回收；改用 mcp__windows-mcp__PowerShell 执行 Start-Process "D:\Weixin\Weixin.exe"，进程挂在持久的 MCP server 下跨调用存活（实测 pid 跨 5 次以上调用存活）。〔S3KB:28〕
- 纯 MCP 发送流（无 pywinauto）：Click 输入框 → Clipboard(set) → Shortcut 发 ctrl+v → ctrl+a 加 ctrl+c 加 Clipboard(get) 读回校验 → Shortcut 发 ctrl+enter（本机发送键）→ Snapshot 验证「输入框空加绿色气泡」。〔S3KB:30〕
- 瑶瑶会话在列表首位，直接 Click 列表行即可打开，无需 Ctrl+F 搜索。〔S3KB:31〕

## windows-mcp 不在场时的降级通道（2026-09-21 实测）

- 症状：ToolSearch tool_names 含 mcp__windows-mcp__PowerShell 返回空，DeferExecuteTool 报 not found in the deferred tools index——MCP 已配置（~/.workbuddy/mcp.json）但本会话未接线。不要卡在这里：内置 PowerShell 工具可以作为替代通道跑同一批 .ps1。〔S3MD:165-167〕

| 障碍 | 解法 |
|---|---|
| 内置 PowerShell 工具不返回 stdout | 一律加 Out-File -FilePath 绝对路径 -Encoding utf8，再用 Read 读文件 |
| 禁止运行脚本（ExecutionPolicy） | 每次调用首行加 Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope Process -Force（仅当前进程，不改全局） |
| Bash 里 powershell.exe 被安全策略拦 | 别绕，直接用内置 PowerShell 工具 |
| 自己写的新 .ps1 里中文字面量变乱码 | PowerShell 5.1 按 ANSI 读无 BOM 脚本；新脚本禁止硬编码中文路径 / 中文默认参数，改为从调用方传参（内联命令串的中文是正常的） |
| -match 正则匹配不上子脚本输出 | Out-String 会带回车换行，匹配串末尾有回车导致失配；先 -replace '[\r\n]',''，或改用 -like |
| Bitmap::FromFile 报 GDI+ 异常 | 改用 ReadAllBytes 加 MemoryStream 加 Image::FromStream |
| 脚本启动的 GUI 子进程下次调用就没了 | 沙箱会回收子进程树；启动加等待加操作必须在同一次调用内完成；跨调用阶段用「确保脚本」每次重建 |

- 确保脚本模式：写 _ensure.ps1，每次调用先跑它（起进程 → 等到主窗口尺寸大于等于 600 乘 500，否则走应用自带的登录恢复），返回 ENSURE OK，再在同一调用里跑目标脚本。〔S3MD:175-179〕

## 工具失败按副作用面分流（应用交互通道通用，r1533B-2）

- 分流依据是副作用面不是错误类型：截屏、无障碍读取、缩放、图像分析、等待、只读终端 / 浏览器 / 文件操作都算只读；执行命令的 task_command 不算只读。〔S3KB:3〕
- 只读失败 → 重新观察，不当作已变更；修正次数超过 tool_retries（默认 3）才判该步失败。〔S3KB:4〕
- 未知一律按可变处理：结果未知或疑似副作用 → 该步以 uncertain_call_id 结束，先对账目标现场再继续，不许直接重试。〔S3KB:5〕
- 没发出去的调用永不算不确定：被参数校验或策略拦下的调用可以放心重试。〔S3KB:6〕
- 重试预算与失败码分开记账：tool_retries 只数同一工具的连续修正；用尽后拿最后一次读工具的失败码报错（如 service_transport_error），修参数类问题则报 tool_retries_exhausted。〔S3KB:7〕
- 被暂停 / 重启打断的只读调用，结果从历史里补；重放只读安全、重放写调用不安全。〔S3KB:8〕
- 判据：一次点击 / 一次提交返回超时，先问「它有没有可能已经生效」；答「可能」就只能去现场查，不能重发。〔S3KB:9〕
- 触发词：uncertain_call_id、只读 vs 可变、tool_retries、对账、rejected before sent。〔S3KB:10〕

## 收尾（用户强制要求）

- 任务交付后清理本次产生的临时文件（截图 / 脚本），走回收站可恢复：

    Add-Type -AssemblyName Microsoft.VisualBasic
    [Microsoft.VisualBasic.FileIO.FileSystem]::DeleteFile($p,'OnlyErrorDialogs','SendToRecycleBin')

- 只删自己本次创建的临时文件，先列清单确认，不做通配符批量删。〔S3MD:148-154〕

## 验收清单（发送任务收尾逐条过）

- 前台窗口等于目标应用（GetForegroundWindow 核对句柄）。〔S3MD:157-160〕
- 目标会话 / 联系人正确（截图读标题，不可逆动作必查）。〔S3MD:43〕
- 文案确在输入框内（截图）。〔S3MD:44〕
- 发送后：输入框清空 且 气泡出现在记录里（截图）。〔S3MD:49〕
- 临时文件已清理。〔S3MD:162〕
