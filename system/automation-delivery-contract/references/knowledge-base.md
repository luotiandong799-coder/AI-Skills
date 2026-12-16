

## r1391B-3 · 把报错交给 AI 排障时，外发范围要按"代码/配置/载荷"三分类切，默认不含触发数据

- **来源**：Pipedream 同一页（逐串命中 `Pipedream sends the following information to OpenAI: The error code, message, and stack trace / The step's code / The input added to the step configuration. This does not contain the event data that triggered your workflow, just the static input entered in the step configuration` / `We explicitly do not send the event data that triggered the error, or any other information about your account or workflow`）。
- **★发什么**：错误码+消息+栈、出错的步骤代码、步骤配置里的**静态入参**（URL、字段名之类）。
- **★不发什么**：触发该次运行的**事件数据**、账号与流程的任何其它信息。
- **判据**：让 AI 读日志/报错前先按这三类切——代码与静态配置可以给，真实业务载荷要脱敏或只给结构不给值；"为了让它看懂"而贴整条事件，等于把用户数据外送。
- **提升层**：可复用 Skill（排障素材外发边界）+ 工具（脱敏后的错误上下文）。
