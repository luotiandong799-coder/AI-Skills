---
name: wb-review-gate
display_name: 独立评审门与改动视图
version: 1.0.0
agent_created: true
module: WB
modules: WB,SI
description: >-
  交付前的"第二双眼睛"两条口径：独立评审器（空工作区、无宿主工具、超时按阶段点名、失败不换引擎）与改动视图（改前改后一致就不产工件、渲染失败仍返视图并带 fileError、多文件先给汇总卡）。
  当要给别人审一份产出、要生成 patch/差异报告、或出现"评审超时但不知道卡在哪""明明没改却生成了文件"时使用。
  触发词：独立评审、autoreview、评审超时、stalled phase、split-review、diff、changed=false、fileError、fileScale。
---

# 独立评审门与改动视图

## §r1401A-1 · 独立评审门：超时按阶段点名、findings 才算成（2026-12-17 实拉，OpenClaw tools/autoreview 一手）

- **★超时覆盖整段并点名卡住的阶段**：显式超时同时管住"助手捕获 → 准备通过 → 每一轮评审 → 结果投递"，而不是只管单次模型调用；超预算时**报错并说清是哪一段卡住**（绝不挂起等）；不给超时则每轮用默认 deadline、整次调用无期限。判据：看到"评审超时"必须能定位阶段，只有"超时"两字=配置缺失。
- **★评审器在空私有工作区跑，且拿不到宿主工具/技能/上下文**：只有被审对象本身进入它的视野；这样"它没发现问题"才有意义。判据：评审器若能看到会话历史或能调工具，评审结论不可信（与"读不可信内容的模型无工具权限"同源）。
- **★结果契约：findings=完成，mismatch/oversized/incomplete=错误**；一旦出错**绝不换引擎重跑**、**失败后不做模型替换**。配置的评审模型被保留：调用方无权使用则改用它已许可的默认并**记录实际生效模型**；被显式禁用的模型直接拒，不静默降级。
- **★结果上限 8 MiB，低于工具默认收件箱 10 MiB**：超限给显式 `split-review` 诊断（分片评审），**绝不静默截断**；截断后的"没发现问题"是假阴性。
- 来源：`https://docs.openclaw.ai/tools/autoreview.md`（6,835B，200）。判重：`stalled phase` / `split-review` / `No model substitution` 命中 0（split-review 仅 1 处杂项）。

## §r1401A-2 · 改动视图输出契约：没改就别产工件（2026-12-17 实拉，OpenClaw tools/diffs 一手）

- **★`changed=false` 时不产工件**：改前改后内容一致就返回显式 false 并说明"无改动"，不生成空 diff/空图——空工件会被下游当成"已审过"。
- **★两个产物独立成败**：`view` / `file` / `both` 三模式；`both` 时文件渲染失败**仍返回交互视图并附 `fileError`**，不因一半失败整体失败；同理成功的一半要能单独用。
- **★渲染降采样要记账**：静态图按像素预算降采样时记 `fileScale`（实际比例），PDF 记配置 scale；否则读者按 1:1 读图会误判字号与线宽。
- **★多文件补丁先给汇总卡**：总 `+N/-N`、逐文件计数、added/deleted/renamed 徽标、锚点跳转到单文件；`expandUnchanged` 仅在存在可展开上下文时生效（统一补丁常无上下文属正常，不是 bug）。
- **★静态渲染丢掉交互开关**：导出 PNG/PDF 时保留逐文件头计数，但折叠/展开按钮是死控件，必须移除而不是留着骗点击。
- 来源：`https://docs.openclaw.ai/tools/diffs.md`（16,210B，200）。判重：`fileScale` / `fileMaxWidth` / `pixel-budget` 全库 0；`changed=false` 1 处（workbuddy r628，语义不同）。