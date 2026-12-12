# 知识库（学习轮沉淀）


## r1208B · 标签页故障要分“渲染器崩了、连不上、在后台”三种，别都报成超时（来源：OpenClaw 发布说明 `https://docs.openclaw.ai/releases/2026.12.6`，2026-12-10 r1208B 实拉；逐串命中 `reports that tab as crashed and suggests opening a new one instead of showing a generic timeout` / `healthy tabs in the same browser keep working` / `logs the warning once instead of flooding the logs, and the tab can come back without reconnecting` / `Screenshots of a background tab ... no longer bring that tab to the front`）

- **★渲染器崩溃必须单独报“crashed”，并建议开新标签页；同一浏览器的其他健康标签继续可用**：崩溃页重试多少次都不会自己活过来，把它归进“超时/加载慢”会让人一直重试同一个死页。→ 判据：**“再等等”与“换一个”是两种处置**——崩溃给“开新页”，超时给“加预算/换等待策略”；并且故障范围只到那个标签，不要因为一个页崩了就判定整条浏览器通道不可用。
- **★Chrome 反复拒绝 attach 同一标签时，告警只记一次，标签恢复后不强制重连**：重复 attach 失败会刷爆日志、掩盖真正原因；标签自己回来时应直接继续用。→ 判据：**“连不上”要按标签记状态，不是按会话判死**——一次 attach 失败只说明这一刻这个标签不可接，不能推出整个浏览器会话失效。
- **★后台标签的截图是只读观察，不得把该标签提到前台**：截后台页是为了取证/比对，不是为了切换用户当前工作页；提到前台会改变用户界面状态，还可能触发页面的 visibility/focus 逻辑。→ 判据：**“看一眼”不能有副作用**——读后台状态用截图/DOM 查询，确需交互才显式切前台，且切换前说明。
- **与既有“借不抢”分工**：那条管借用户标签要先确认、用完归还；本条管**不借也能看**的后台只读观察，以及崩溃/attach 失败/超时三类故障的分流。→ **提升层**：工具（标签级故障状态）/ 工作流（后台取证不切页）/ 可复用 Skill（浏览器故障分流单）。

## r1283C-1 · 浏览 agent 的三条硬指标：会「不动」、整段轨迹单次判、记住最初请求（来源：Hugging Face Blog `https://huggingface.co/blog/allenai/molmoweb2`《Introducing MolmoWeb 2: Advancing open visual web agents with reinforcement learning》，2026-12-13 r1283C 实拉 11,640 字符；逐串命中 `recognize when not to act` / `refuses 95.5% of harmful requests on WebTailBench-Refusals` / `Each additional step increases the chances of making a mistake` / `remember the original request throughout` / `our judge evaluates an agent's entire browsing attempt in a single call` / `three times faster than a synchronous approach`；全库 `single call` 0、`记住最初` 0）

- **★「会不动」和「会做」要分开打分**：原文把能力拆成三段——知道何时该点/该输入/该滚，「navigate unfamiliar websites」，以及 `recognize when not to act`；安全侧单列基准 WebTailBench-Refusals，27B 做到 `refuses 95.5% of harmful requests`（如协助欺诈、散布不实信息）。→ 判据：验收浏览 agent 必须有一组「应当拒绝」的任务，与常规任务分开计分；只测「能不能点完」等于默认它什么都会答应。
- **★长程任务按「步数」算风险，不按「页面」算**：`Each additional step increases the chances of making a mistake`，所以要求 agent `remember the original request throughout`——原始诉求是整条轨迹的不变量。→ 判据：把一个浏览任务重写成「每一步都重新核对一次原始诉求与当前页面关系」；步数超过阈值就把任务切成子任务并回写目标，别指望它一路记住。
- **★判分只发一次模型调用，喂整段轨迹**：许多 web-agent 评审是「一张截图一次 LLM 调用」，MolmoWeb 2 反过来——`our judge evaluates an agent's entire browsing attempt in a single call`。→ 判据：自建评测时把「任务 + 全部动作 + 最终页面」打包成一次判定，既省调用也避免逐帧判分丢掉前后因果。
- **★异步采样才跑得动真实站点**：页面加载慢、任务长短不一，所以训练用异步 RL，让已完成的尝试先回灌，「approximately `three times faster than a synchronous approach`」。→ 判据：真实环境评测要么异步排队（完成的先判），要么显式设定单任务超时；同步等每个任务跑完会把吞吐压到十分之一。
- **与既有条分工**：`browser-use` 既有条管点击/输入/反爬/接管；本条补**验收口径**（该拒任务、长程不变量、整轨迹单判、异步吞吐），重叠约 30%。全库 `single call` 0 命中原句，`不该动` 6 处均为无关系境。
- **提升层**：工作流（浏览 agent 验收流程）／可复用 Skill（评测清单：拒绝集、原始诉求复读、整轨迹判定、异步队列）。触发词：when not to act、WebTailBench-Refusals、long-horizon browsing、original request、single-call judge、async rollout。
