# smart-message-autoreply 细则下沉 · 知识库

## r1236B-1 · 自回声判据：按“归一化文本 + 最近 10 条用户消息”比对，命中即视为回声，不按消息 ID 判

来源：docs.openclaw.ai `concepts/session-state` 5,770 词，2026-12-11 r1236B 本轮实拉；逐串命中 `Upstream self-echo detection compares normalized user text.` / `An external prompt matching one of the session's 10 most recent OpenClaw-side user messages is treated as self-echo.`

- **判据是文本不是 ID**：外部提示（别的会话/上游带来的提示）若与本届会话最近 10 条“我方用户消息”之一在归一化文本上相同，直接判为自回声，不再跑回复。
- **窗口是 10 条，不是全部**：只比对最近 10 条，既够挡住常见的自我循环，又不会把久远的相似问题误判成回声。
- **归一化先做**：比对前去空白/大小写/标点差异，否则加个句号就能绕过。
- **落地口径**：去重键 = 归一化文本 + 固定窗口（10）；命中→静默丢弃并记一条 dropped 日志，便于事后核对。
- **提升层**：工作流（回声判定）/ 工具（去重键选择）。触发词：self-echo、normalized user text、10 most recent、自回声。
