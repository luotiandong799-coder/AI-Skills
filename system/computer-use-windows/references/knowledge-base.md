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
