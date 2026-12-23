# PI · 知识库（按轮次条目）

> 本文件收录 PI（感知智能）技能的逐轮独点条目，供判重与门禁对账；详细方法见 `SKILL.md` 同名小节。

## r1266A-1
- **（r1266A-1）摄入进度存私有 store 的 state.sqlite**：一源一条小账（channel/thread/meeting/reviewed page），按 agent 分开，不写 vault 页，不占 body 预算、不进 Browse，随 store 备份恢复；Slack/Mail 线程条目在线程最新消息后 90 天丢弃，纯日期过期过完命名那一天（按传入的 IANA 时区，缺省 UTC）；旧 checkpoint 页升级后首次运行导入一次即冻结。（来源 OpenClaw《Knowledge scribes》）

## r1420A-3 · 系统通知的上下文注入规则（来源：docs.openclaw.ai `automation/cron-jobs/delivery` 31,033 B，2026-12-18 r1420A 实拉；逐串命中 `are display rows` / `grants no permission` / `is also not added`）
- **★显示行不重放**；用户紧接回复时以引用数据块给一次，标注来源与时间。
- **★是上下文不是指令**，不授予权限。
- **★负向清单**：已处理/更早/后接其它通知/其它插件/其它会话/脚本 notify 均不注入；脚本通知永不成轮次输入。
- **提升层**：工具 / 工作流。触发词：显示行、引用数据块、通知不授权。

## r1421A-1 · 运行中漂移干预的五类信号与一次性纠正（来源：docs.openclaw.ai `plugins/reference/advisor` 6,710 B，2026-12-18 r1421A 实拉；逐串命中 `steps in while the agent goes off course` / `repeating failing steps, waiting on finished work, working around a blocker it could fix, drifting beyond what you asked, or claiming results the tools do not show` / `steers the active run with one short correction` / `If the run already ended, the correction is dropped` / `There is no second verification pass` / `The fork cannot run tools or send replies`）
- **★五类漂移**：重复失败步骤 / 等已完成的工作 / 绕开能修的阻塞 / 超出要求 / 声称工具没显示的结果。
- **★纠正一次一句、无二次复核、过期即弃**：无工具分叉产出 `NO_CHANGE` 或 `CORRECTION`，纠正标为建议、在执行者下一步前注入；run 已结束则丢弃。
- **★评审等工具结果、单会话串行、失败也重置间隔**；纠正后同任务再评审保持沉默，除非发现不同问题。
- **提升层**：工作流 / 工具。触发词：Advisor、五类漂移、一次一句、NO_CHANGE、CORRECTION。

## r1568C-1 · 感知精度以"系统实际授予"为准：降级要如实报、已发出的不回溯、`isPrecise` 不是跨平台字段（来源：docs.openclaw.ai `nodes/location-command`，520 词，2026-12-24 r1568C 一手实拉；逐串命中 `The operating system makes the final decision. If it grants less than you asked for, the app shows the level you actually have` / `With Precise Location off, shared positions are blurred to a 2 km grid, without altitude, speed, or direction` / `Locations that were already shared are not changed` / `LOCATION_BACKGROUND_UNAVAILABLE: app is backgrounded but only While Using is granted` / `On Linux, source is always unknown, and isPrecise is true only when the accuracy is 100 meters or better` / `desiredAccuracy`）

- **请求 ≠ 授予**：调用方传 `desiredAccuracy: coarse|balanced|precise` 只是**意愿**；**操作系统做最终裁决**，给得少就按实际等级展示与使用。
- **降级的三重削减**：关精确位置后坐标**模糊到 2 km 网格**，并**去掉高度、速度、方向**——不是简单"精度变差"，是**可用维度变少**。
- **不可追溯**：**已经分享出去的位置不会被修改**。事后收紧权限只能约束以后，不能撤回过去——这条决定了"先给精确、再改回粗"没有救场作用。
- **`isPrecise` 是平台定义的阈值**：Linux 上当且仅当精度 **≤100 m** 才为 true，且 `source` 恒为 `unknown`；跨平台比较"精不精确"要看 `accuracyMeters`，不要看布尔位。
- **错误要分层**：`LOCATION_DISABLED`（选择器没开）／`LOCATION_PERMISSION_REQUIRED`（缺权限）／`LOCATION_BACKGROUND_UNAVAILABLE`（后台但只给了 While Using）／`LOCATION_TIMEOUT`（没定到位）／`LOCATION_UNAVAILABLE`（系统故障）。把它们混成"取不到位置"，人会一直重试一个不可能成功的路径。
- **判重**：`2 km` 0、`isPrecise` 0；全库 `blurred` 3 处均指图像/文本模糊；与 PI 既有"真实环境优先"重叠约 25%（那条讲"先看清再动手"，本条讲"看清到什么程度要如实说"）。
- **提升层**：工具（字段判读）／工作流（降级告知）／可复用 Skill（精度是契约不是常量）。触发词：desiredAccuracy、2 km 网格、已分享不回溯、isPrecise 平台差异、LOCATION_BACKGROUND_UNAVAILABLE。
