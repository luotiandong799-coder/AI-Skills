# 知识库（Knowledge Base）

## r1516B-3 · 指针移动只认桌面绝对坐标：窗口相对坐标一律拒绝，不做"猜偏移"的自动换算（来源：docs.openclaw.ai `releases/2026.12.3`，2026-12-22 r1516B 实拉；逐串命中 `Rejects window-relative pointer moves on Windows and Linux instead of moving to the wrong place. To move the pointer, use coordinates from a desktop screenshot. Window clicks and Mac behavior are unchanged`）

- **★坐标必须先回答"属于哪个坐标系"**：屏幕绝对 / 窗口相对 / 元素相对。窗口相对坐标在 Windows/Linux 上会**落到错的地方**（标题栏、不可见边框、DPI 虚拟化、多屏偏移叠加），官方选择直接**拒绝**而不是换算。
- **★规则：移动类动作只接受屏幕绝对坐标**——来源必须是**桌面截图**读出的点（或 UI 树给出的屏幕坐标）；窗口相对坐标报错。窗口内**点击**可以带窗口上下文（本来就是传给该窗口的），**移动指针不可以**——两者不是同一个语义。
- **★为什么禁止自动换算**：窗口位置在"截图 → 计算 → 执行"之间可能已变（被移动、最大化、切屏、DPI 变化），换算出的点会打到别的窗口上。**误点比报错贵得多**：报错可重试，误点可能已经提交/删除。
- **★判据**：坐标入参强制带 `frame: screen|window|element` 字段；移动动作遇到 `window` 直接拒绝并提示"改用桌面截图的绝对坐标"；缺 `frame` 字段同样拒绝，不许默认成 screen。
- **提升层**：工具（坐标系显式化 + 拒绝策略）。触发词：窗口相对坐标、window-relative、指针移动、桌面截图取点、坐标系字段、误点、不做自动换算。

## r1615C-2 · 桌面操控 Agent 的默认拒绝边界（macOS 本地参考实现）：不可逆词必确认、权限被拒留降级路径、推理只回环（来源：GitHub `PycKamil/skyfall` `SECURITY.md` SHA `453d3061f7df37d3e425dcfa79310940f76fe41c`，2026-12-26 r1615-C 经 GitHub MCP 实拉）

- **★安全是边界不是服务**：`Skyfall's security story is a boundary, not a service: one Mac, one model, and no network use except model downloads and update checks.` 模型经 `liblitert-lm.dylib` 在进程内推理（Apple Neural Engine 解码、GPU 视觉编码）；`There is no server, no HTTP client and no subprocess on the hot path`；唯一联网是 onboarding 下载模型文件与更新检查。任何可能连接推理 endpoint 的组件都钉在 loopback 或进程内，`a non-loopback endpoint is rejected`；屏幕帧、提示、转写、动作日志留在本机，应用不出现在自己的截图里（两块面板 `.sharingType .none`）。
- **★确认闸按不可逆词触发，不看置信度**：任务或元素标签里的不可逆词（`delete`, `submit`, `empty trash`, …）置 `needs_confirmation`；级联只报告并 `never auto-acts, whatever the confidence`；执行前要求用户**物理点击**，除非用户在设置中选过 "Never ask"。后者关闭**全部**确认，默认关闭，且每次选择都解释。→ 设计上把“不可逆动词表”与模型判断分离，置信度再高也不能自动越过。
- **★权限被拒 = 只停掉依赖它的那条路径**：Accessibility 拒 → `--tree-file` fixtures 仍工作，live AX tree 不工作；Screen Recording 拒 → vision 无 grounding，但 tree 路径仍工作；Microphone 拒 → 键入请求仍工作。排障时先报“哪条路径可用、哪条不可用”，不要笼统说工具坏了。
- **★完整性与更新链**：每个下载物对 `config/models.lock`（onboarding）或 `config/runtime.lock`（release builds）固定的 SHA-256 校验，不匹配就删除文件并报告；应用包 Developer ID 签名 + hardened runtime + notarized，`spctl --assess` + `stapler validate` 验 bundle 与 ticket；更新仅在**同一 Developer ID team 且同一 bundle id** 时安装，新版本无法启动则恢复旧版。
- **判重**：`needs_confirmation` / `irreversible words` / `physical click` / `skyfall` / `Hardened runtime` / `same Developer ID` 全库 0；`Never ask` 2 处均非本条；与 r1516B-3（坐标拒绝）同宿主但重叠约 10%，与 r1181C-3（薄网关审批）分工：那条讲架构分层，本条讲**默认拒绝的确认/权限/本地边界**。**提升层**：工作流（不可逆动作确认闸）／工具（权限降级矩阵）／可复用 Skill（local-only 安全边界清单）。触发词：needs_confirmation、irreversible words、physical click、Never ask、loopback inference、permission degradation、models.lock、stapler validate、rollback on failed launch。

（以下 r1181C-1/2/3 三条由 computer-use-windows 正文下沉至此，2026-12-29）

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
