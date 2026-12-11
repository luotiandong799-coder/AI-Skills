# smart-message-autoreply 细则下沉 · 知识库

## r1236B-1 · 自回声判据：按“归一化文本 + 最近 10 条用户消息”比对，命中即视为回声，不按消息 ID 判

来源：docs.openclaw.ai `concepts/session-state` 5,770 词，2026-12-11 r1236B 本轮实拉；逐串命中 `Upstream self-echo detection compares normalized user text.` / `An external prompt matching one of the session's 10 most recent OpenClaw-side user messages is treated as self-echo.`

- **判据是文本不是 ID**：外部提示（别的会话/上游带来的提示）若与本届会话最近 10 条“我方用户消息”之一在归一化文本上相同，直接判为自回声，不再跑回复。
- **窗口是 10 条，不是全部**：只比对最近 10 条，既够挡住常见的自我循环，又不会把久远的相似问题误判成回声。
- **归一化先做**：比对前去空白/大小写/标点差异，否则加个句号就能绕过。
- **落地口径**：去重键 = 归一化文本 + 固定窗口（10）；命中→静默丢弃并记一条 dropped 日志，便于事后核对。
- **提升层**：工作流（回声判定）/ 工具（去重键选择）。触发词：self-echo、normalized user text、10 most recent、自回声。

## r1252B-1 · 入站消息的去重键要含路由、防抖只治"人打字"：路由四元组 + 20 分钟/5000 条上限 + 控制命令旁路（来源：docs.openclaw.ai `concepts/messages.md` 24,345 字符，2026-12-12 r1252B 本轮实拉；逐串命中 `an in-memory cache keyed by agent scope, channel route (channel + peer + account + thread), and message id` / `The cache entry expires after 20 minutes or once 5000 entries are tracked, whichever comes first` / `Debouncing is scoped per channel + conversation and uses the most recent message for reply threading/IDs` / `Debounce applies to text-only messages; media/attachments flush immediately` / `Control commands (stop/abort/status, etc.) bypass debouncing so they dispatch immediately` / `messages of at least 4000 characters allow up to 1500ms for continuations` / `It is a quiet-window heuristic, not a guarantee`）

- **★去重键不是"文本哈希"，是"作用域+路由+消息 id"三元组**：`agent scope` + `channel route`（channel + peer + account + thread）+ `message id` 一起做键，重连重投才不会再触发一次。→ 判据：**只按正文去重会误杀**——同一句话发给两个群、或同一个人在两个账号下说同样的话，是两次合法请求；只按 msg id 去重又会漏掉跨渠道重投（同一内容不同 id）。**键必须覆盖"谁在哪个会话里说的哪条"**。
- **★缓存必须有上限和时长，二者取先到**：条目 `20 minutes` 或 `5000 entries` 任一先到即失效。→ 判据：**只设 TTL 不设上限，突发流量会把内存顶穿**；只设上限不设 TTL，长窗口内同一 id 被重复使用会误判为已处理。两者同时存在才叫"有界去重"。
- **★防抖只对"人打字"的文本生效，且以最后一条为回复线索**：作用域 = `channel + conversation`；重复投递/批量合并时用**最新一条**的线程与 ID 回复；**媒体与附件立即 flush 不进窗口**。→ 判据：**把图片/文件也塞进防抖窗，会让"先图后文"的合理连发被拆成两轮**；用最早一条作线索，回复会挂到已经过时的那条消息上。
- **★控制命令绕过防抖，长粘贴单独给续传窗**：`stop/abort/status` 这类命令立即派发；≥`4000 characters` 的长文本允许 `1500ms` 续传，且**短消息与长消息共享同一批、不要求相邻消息 id**；即使关掉普通批量，长粘贴装配仍生效。→ 判据：**把停止命令排队等静默窗，等于让"停"慢半拍**；长粘贴的续传是独立规则，不能靠"调大普通窗口"实现。
- **★防抖是启发式，要在文档和交互里写明"不保证"**：原文明确它是 `quiet-window heuristic, not a guarantee that every part of a long message will arrive in one turn`。→ 判据：**把它当强一致承诺，就会在"半句话触发回复"时误判为 bug**；正确做法是给续传/重发留人工兜底。
- 与既有条分工：既有去重键 = 归一化文本 + 固定窗口；本条补**键要含路由与消息 id、TTL 与容量双上限、防抖的文本/媒体/命令三类分流、长粘贴续传窗、以及"启发式不保证"的口径**，重叠约 30%，独有增量 >65%。
- 提升层：工具（去重缓存与防抖窗口参数）/ 工作流（入站消息分流规则）。触发词：去重键、路由四元组、20 分钟、5000 条、防抖窗口、静默窗、控制命令旁路、长粘贴续传、heuristic not guarantee。
