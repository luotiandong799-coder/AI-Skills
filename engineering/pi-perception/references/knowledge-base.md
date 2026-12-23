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

## r1569B-2 · 标识可信度分四级：verified / asserted / unverified / mutable——分级不是授权，"名字"从来不是身份证据（来源：docs.openclaw.ai `plugins/sdk-channel-ingress`，同上页，2026-12-24 r1569B 一手实拉；逐串命中 `IdentifierAuthentication grades how far you can trust an identifier for channel authorization. It is not a grant` / `verified: A trusted transport or session bound this exact identifier to this sender` / `asserted: A trusted boundary vouched for the sender, but not for this exact identifier` / `unverified: The identifier is exact and stable, but ownership was not proved` / `Names are not identity evidence` / `Participation does not grant access` / `Neither unknown nor unsupported means allowed`）
- **★四级阶梯要分清**：`verified`＝可信传输/会话把这个**具体标识**绑到了这个发送者；`asserted`＝可信边界为**发送者**担保，但**没为这个标识**担保；`unverified`＝标识本身精确稳定但**没证明归属**；`mutable`＝可被改。拿 `asserted` 当 `verified` 用，等于把"某人在这条链上"升级成"这个 ID 就是某人"。
- **★分级不是授予**：等级只回答"这个标识有多可信"，**能不能放行要另外判**；`meetsIdentifierAuthentication(actual, minimum)` 才是比较姿势，别自己写 `>=`。
- **★三条不许当证据**：显示名（`Names are not identity evidence`）、参与过（`Participation does not grant access`）、审计里的 `unknown`/`unsupported`（`Neither unknown nor unsupported means allowed`——两者都不是"允许"）。
- **落地用法**：凡是靠"昵称/群成员/曾出现过"认人的流程，一律先取一个 `verified` 级标识（会话绑定的账号 ID）；拿不到就降级处理（要二次确认），不要在文案层"看起来是同一个人"就放行。
- **判重**：`verified/asserted` 0 命中 · `不可用不等于拒绝` 0 命中 · `身份证据` 3 处均为"谁能读身份证据"的权限语境；与既有"错误码五分流"（§r1568C-1 同族）重叠约 35%，增量在**四级可信度阶梯 + 分级≠授权 + 三类伪证据**。**提升层**：工具（等级比较 API）／可复用 Skill（认人先认证）。
- 触发词：IdentifierAuthentication、verified vs asserted、names are not identity evidence、participation ≠ access、unknown 不等于 allowed。

## r1570A-4 · 策略时效分两档：单次 turn 保留捕获时策略，长生命周期会话在重连/重启时按当前策略复检并终止（来源：docs.openclaw.ai `plugins/voice-call/tts-and-inbound-calls` 891 词 ＋ 同站 `plugins/voice-call/realtime-and-streaming`，2026-12-24 r1570A 一手实拉；逐串命中 `When the Gateway restarts, it checks active inbound calls against the current policy again and hangs up those it no longer admits` / `inboundPolicy: "allowlist" is a low-assurance caller-ID screen` / `Webhook verification authenticates provider delivery and payload integrity, but it does not prove PSTN/VoIP caller-number ownership` / `The other party on a call is always a guest` / `Treat allowFrom as caller-ID filtering, not strong caller identity`）
- **★策略变更的追溯范围，看"会话有多长"**：一次性 turn **保留捕获时的策略**（库内 r968A-6 已立：改白名单不抑制已准入 turn 的回复）；而**长生命周期会话（通话/长连接）在网关重启时按当前策略复检，不再准入者立即挂断**。同一条"策略变了"，对短 turn 不追溯、对长会话追溯——因为它还活着，能被执行到。
- **★传输层验签 ≠ 身份归属**：webhook 签名只证明"投递方是 provider、载荷没被改"，**不证明 PSTN/VoIP 主叫号码归谁**；`allowFrom` 是**来电显示筛选**，属低保障等级，不能当强身份。
- **★低保障身份不得升权**：远程对端**一律按 guest 处理**，owner-only 工具即使用配置写了 `owner`、或号码在 owner 名单里，也仍然不可用——身份来源的等级封住了权限上限，配置改不动它。
- **★落地用法**：设计"策略收紧"时先问两句——这条策略影响的是"即将发生的请求"还是"已经在跑的会话"？后者必须在重连/重启/配置热载时**主动复检并终止**，否则收紧只是心理安慰。
- **判重**：`已准入` 38 处中 r968A-6 讲"新规则不追溯已准入 turn"，与本条"长会话重启复检"构成**互补分档**而非重复；`caller-ID`／`号码归属`／`来电显示` 全库 0 · `低保障` 3 处均为无关语境。重叠约 35%。**提升层**：工作流（策略时效分档）／可复用 Skill（低保障身份的使用边界）。
- 触发词：policy re-check on restart、caller-ID 不是身份、long-lived session 追溯、remote party always guest。
