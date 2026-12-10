# 知识库（学习轮沉淀）


## r1208B · 标签页故障要分“渲染器崩了、连不上、在后台”三种，别都报成超时（来源：OpenClaw 发布说明 `https://docs.openclaw.ai/releases/2026.12.6`，2026-12-10 r1208B 实拉；逐串命中 `reports that tab as crashed and suggests opening a new one instead of showing a generic timeout` / `healthy tabs in the same browser keep working` / `logs the warning once instead of flooding the logs, and the tab can come back without reconnecting` / `Screenshots of a background tab ... no longer bring that tab to the front`）

- **★渲染器崩溃必须单独报“crashed”，并建议开新标签页；同一浏览器的其他健康标签继续可用**：崩溃页重试多少次都不会自己活过来，把它归进“超时/加载慢”会让人一直重试同一个死页。→ 判据：**“再等等”与“换一个”是两种处置**——崩溃给“开新页”，超时给“加预算/换等待策略”；并且故障范围只到那个标签，不要因为一个页崩了就判定整条浏览器通道不可用。
- **★Chrome 反复拒绝 attach 同一标签时，告警只记一次，标签恢复后不强制重连**：重复 attach 失败会刷爆日志、掩盖真正原因；标签自己回来时应直接继续用。→ 判据：**“连不上”要按标签记状态，不是按会话判死**——一次 attach 失败只说明这一刻这个标签不可接，不能推出整个浏览器会话失效。
- **★后台标签的截图是只读观察，不得把该标签提到前台**：截后台页是为了取证/比对，不是为了切换用户当前工作页；提到前台会改变用户界面状态，还可能触发页面的 visibility/focus 逻辑。→ 判据：**“看一眼”不能有副作用**——读后台状态用截图/DOM 查询，确需交互才显式切前台，且切换前说明。
- **与既有“借不抢”分工**：那条管借用户标签要先确认、用完归还；本条管**不借也能看**的后台只读观察，以及崩溃/attach 失败/超时三类故障的分流。→ **提升层**：工具（标签级故障状态）/ 工作流（后台取证不切页）/ 可复用 Skill（浏览器故障分流单）。
