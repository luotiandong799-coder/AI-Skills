---
name: automation-delivery-contract
display_name: 定时任务投递契约
version: 1.0.0
agent_created: true
module: SI
description: >-
  定时/后台任务的"结果有没有送到"契约：投递状态分 Delivered/Not delivered/Unknown/No delivery requested 四态，
  空白目的地不等于关闭投递，Unknown 绝不盲重放；成功但正文为空要抑制投递并记原因，报错即使无正文也要发；
  重启打断脚本仍要发终结通知且不重跑；结果只写进目标会话、跨 agent 目标不落两边。
  当定时任务"跑了但没收到""收到两份""不知道到底送没送到"或要设计自动报告/告警的投递规则时使用。
  触发词：Not delivered、delivery unknown、投递状态、空结果抑制、deliverySuppressionReason、empty、重启中断、finished/error POST、目标会话归属。
---

# 定时任务投递契约

**一句话结论：投递是"有状态的送达"，不是"跑完就算发了"——四态分开报、空结果抑制、Unknown 不重放、结果只落目标会话，四件事缺一件就会出现"重复两份"或"看着跑了其实没送"。**

## r1390B-1 · 投递四态分开报：Delivered 只代表对方收到，空白目的地≠关闭投递，Unknown 禁止重放

- **来源**：OpenClaw《Automation delivery》（docs.openclaw.ai/automation/cron-jobs/delivery，45,348 B，2026-12-17 r1390B 实拉；命中 `Delivered means OpenClaw received confirmation, not that you read the message` / `Not delivered can mean the automation intentionally stayed silent or the send failed` / `Unknown means OpenClaw can't tell whether the message arrived` / `A blank destination doesn't turn delivery off` / `Running the job again can repeat the work or send a second report`）。
- **★四态语义**：`Delivered` = 收到确认（不等于人已读）；`Not delivered` = 主动静默或发送失败（先看抑制原因/错误再决定重试）；`Unknown` = 无法判断是否到达（先看目标端，不要重跑）；`No delivery requested` = 本次运行没有记录投递请求（期望收到消息就先查任务配置）。
- **★空白目的地**：不填不会关闭投递——会回落到默认目的地、原始会话或上次用过的通道；"以为没配就不发"是最常见的误判。
- **★Unknown 不盲重放**：可能已经送达，重跑会重复执行工作或发第二份报告；延迟成功时最新状态可更新，而历史条目仍显示旧错误。
- **判据**：报"没收到"先分四态再动作：`Not delivered` 查原因、`Unknown` 查目标端、`No delivery requested` 查配置；只有明确失败且未到达才重跑。**提升层**：工作流（定时任务的送达判断）。

## r1390B-2 · 成功但正文为空 ⇒ 抑制投递并记原因；报错即使无正文也要发；标签不算正文

- **来源**：同上（命中 `A successful primary webhook run with no nonblank summary intentionally skips the POST and records deliverySuppressionReason: "empty"` / `Execution errors still send the error event even without a summary` / `the label alone never counts as the delivered report`）。
- **★空结果抑制是契约不是 bug**：成功的运行没有非空摘要时，主动跳过投递并记录抑制原因 `empty`，与"可选输出"的语义对齐——不往通道里灌空消息。
- **★错误无条件发**：执行错误即使没有摘要也发错误事件；抑制只针对"成功但空"。
- **★标签不能顶正文**：开启结果标签时，只在有正文的结果上方加一行 `[任务名]`；无正文结果仍按空处理——"加了个标题"不等于交付了一份报告。
- **判据**：收到空消息 ⇒ 查是否该抑制却没抑制；没收到但任务显示成功 ⇒ 查正文是否为空被抑制；标签行存在但没内容 ⇒ 仍算未交付。**提升层**：工作流（空值/错误的发送策略）。

## r1390B-3 · 重启打断脚本仍要发终结通知且不重跑；投递预算与"取消"边界

- **来源**：同上（命中 `When a Gateway restart interrupts a running script before webhook delivery, OpenClaw sends the usual finished / error POST by default` / `Its error says that the Gateway restarted during the run and the script was not rerun` / `This terminal notice has a five-second delivery budget during shutdown` / `Operator cancellation does not send this notice` / `a webhook already in progress is not resent`）。
- **★中断要有终结消息**：重启打断正在跑的脚本，默认仍发 `finished`/`error` POST，并在错误里写明"运行期间网关重启、脚本未重跑、该次仍为失败"——沉默中断比失败更糟（会让人以为还在跑）。
- **★终结通知有预算**：关闭期只有 5 秒投递预算，且用既定目的地与出站策略；硬杀或接收方不可用仍可能发不出——这是已知边界，不承诺必达。
- **★取消与重发边界**：操作者主动取消不发这条通知；已进行中的 webhook 不重发；重启恢复不重试该通知。
- **判据**：运行记录停在"运行中"⇒ 查是否中断且通知失败；收到"重启"错误 ⇒ 不要去重跑脚本，按失败处理并检查产出。**提升层**：工作流（中断语义与终态通知）。

## r1390B-4 · 结果只写进目标会话；跨 agent 目标两边都不落；目的地创建只在确认送达之后

- **来源**：同上（命中 `Delivery to a different chat or topic writes the result only in the destination, not in the creating chat` / `If the destination chat belongs to a different agent, the result is sent but not added to either agent's conversation` / `Destination creation and remembered-route updates happen only after confirmed delivery`）。
- **★写入归属单一**：投递到创建会话 → 写创建会话；投递到别的会话/话题 → 只写目标，不写创建会话；没有外部路由（如 WebChat 创建）→ 创建会话收到结果。
- **★跨 agent 不落两边**：目标会话属于另一个 agent 时，消息发出去但两个 agent 的会话都不追加——避免把别人的上下文污染成自己的。
- **★目的地只在送达后固化**：目标会话创建与"记住的路由"仅在确认送达后才写；新建目的地继承源会话的沙箱策略。
- **判据**：出现"结果进了错误的会话"或"两边都能看到"⇒ 查写入归属规则；出现"路由莫名其妙变了"⇒ 查是否在未确认送达时就固化了目的地。**提升层**：工作流（会话写入归属）/ 工具（路由固化时机）。
