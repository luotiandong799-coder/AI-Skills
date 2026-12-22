# 知识库（Knowledge Base）

## r1516B-3 · 指针移动只认桌面绝对坐标：窗口相对坐标一律拒绝，不做"猜偏移"的自动换算（来源：docs.openclaw.ai `releases/2026.12.3`，2026-12-22 r1516B 实拉；逐串命中 `Rejects window-relative pointer moves on Windows and Linux instead of moving to the wrong place. To move the pointer, use coordinates from a desktop screenshot. Window clicks and Mac behavior are unchanged`）

- **★坐标必须先回答"属于哪个坐标系"**：屏幕绝对 / 窗口相对 / 元素相对。窗口相对坐标在 Windows/Linux 上会**落到错的地方**（标题栏、不可见边框、DPI 虚拟化、多屏偏移叠加），官方选择直接**拒绝**而不是换算。
- **★规则：移动类动作只接受屏幕绝对坐标**——来源必须是**桌面截图**读出的点（或 UI 树给出的屏幕坐标）；窗口相对坐标报错。窗口内**点击**可以带窗口上下文（本来就是传给该窗口的），**移动指针不可以**——两者不是同一个语义。
- **★为什么禁止自动换算**：窗口位置在"截图 → 计算 → 执行"之间可能已变（被移动、最大化、切屏、DPI 变化），换算出的点会打到别的窗口上。**误点比报错贵得多**：报错可重试，误点可能已经提交/删除。
- **★判据**：坐标入参强制带 `frame: screen|window|element` 字段；移动动作遇到 `window` 直接拒绝并提示"改用桌面截图的绝对坐标"；缺 `frame` 字段同样拒绝，不许默认成 screen。
- **提升层**：工具（坐标系显式化 + 拒绝策略）。触发词：窗口相对坐标、window-relative、指针移动、桌面截图取点、坐标系字段、误点、不做自动换算。
