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
