---
name: automation-delivery-contract
display_name: 定时任务投递契约
version: 1.40.34
agent_created: true
module: SI
modules: SI
description: 规范定时/后台任务的投递状态契约（Delivered/Not delivered/Unknown/None 四态），含空结果抑制、Unknown 禁重放与会话归属。适用：排查任务跑了没收到/发重两份，或设计自动报告/告警投递。不适用：低代码平台编排（转 wb-flow-automation）。
---
# 定时任务投递契约
**一句话结论：投递是"有状态的送达"，不是"跑完就算发了"——四态分开报、空结果抑制、Unknown 不重放、结果只落目标会话，四件事缺一件就会出现"重复两份"或"看着跑了其实没送"。**
## r1390B-1（全文已下沉）
- 本节完整内容见 `references/knowledge-base.md` 同名节，正文只留判定句：**投递四态分开报（Delivered=收到确认）、Unknown 不重放、空白目的地不等于关闭投递**。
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
## r1391B-1 · 告警的"去重"只在邮件侧：同一错误同流 24h 一封，而错误监听器收到每一条重复
- **来源**：Pipedream《Handling Errors》（pipedream.com/docs/workflows/building-workflows/errors.md，9,850 B，2026-12-17 r1391B 实拉；逐串命中 `Pipedream only sends at most one email, per error, per workflow, per 24 hour period` / `if it continues to throw that same TypeError, we won't email you about the duplicate errors until the next day` / `If a different workflow throws a TypeError, you will receive an email about that` / `duplicate errors are sent to any workflow listeners` / `any unhandled errors will not raise errors as emails, nor are they forwarded to error listeners`）。
- **★去重口径**：默认系统邮件＝每错误×每流×24h 一封；换一条流或换一种错误码则重新发；自定义 `$error` 监听器**不去重**，每条重复都进事件流。
- **判据**：收到一封告警不等于"只错了一次"——真实次数要么看监听器计数，要么看 REST 错误列表（最近 100 条）；只想被提醒一次就把监听器改成计数聚合，别把邮件的去重当成事实。
- **★测试期静默**：编辑/测试阶段的未处理错误既不发邮件也不进监听器——"上线前怎么测都没报错"不能当作零故障证据。
- **提升层**：工作流（告警口径与聚合）+ 可复用 Skill（故障计数的取数位置）。
## r1391B-2 · 并发即乱序：不设上限就没有到达顺序保证，限单 worker 才排队按序；节流是固定窗口不是间隔
- **来源**：Pipedream《Concurrency and Throttling》（concurrency-and-throttling.md，8,821 B，同轮实拉；逐串命中 `events can be processed in parallel and there is no guarantee that they will execute in the order in which they were received. This can cause race conditions` / `they may both attempt to write data to the same row … one event can overwrite data from another event (and no error will be thrown)` / `limiting workflow concurrency to a single "worker" … unprocessed events will be maintained in a queue and processed by the workflow in order` / `fixed window throttling … invoked no more than once within a fixed 5-second time box. This doesn't mean that executions will occur 5 seconds apart` / `If the number of events emitted to a workflow exceeds the queue size, events will be lost … you'll receive an error email`）。
- **★三件事**：① 并发不设限 ⇒ 无顺序保证，两个事件写同一行会互相覆盖且**不报错**（静默丢数据）；② 限到单 worker ⇒ 事件入队按序处理；③ 节流是**固定窗口**：设"5 秒 1 次"表示 5 秒时间盒内最多 1 次，不是"每次间隔 5 秒"（同一盒子边缘可能连发两次）。
- **★队列有界**：超出队列容量的事件**直接丢失**并触发一条错误——积压不是延迟，是丢。
- **判据**：写同一目标（同一行/同一文件/同一订单）的事件要么限并发到 1，要么在写入侧做幂等键；需要"稳定间隔"时不能用固定窗口节流，得自己加抖动/令牌桶。**提升层**：工作流（并发与节流配置）+ 工具（写入幂等）。
## r1391B-3 · 把报错交给 AI 排障时，外发范围要按"代码/配置/载荷"三分类切，默认不含触发数据
- **来源**：Pipedream 同一页（逐串命中 `Pipedream sends the following information to OpenAI: The error code, message, and stack trace / The step's code / The input added to the step configuration. This does not contain the event data that triggered your workflow, just the static input entered in the step configuration` / `We explicitly do not send the event data that triggered the error, or any other information about your account or workflow`）。
- **★发什么**：错误码+消息+栈、出错的步骤代码、步骤配置里的**静态入参**（URL、字段名之类）。
- **★不发什么**：触发该次运行的**事件数据**、账号与流程的任何其它信息。
- **判据**：让 AI 读日志/报错前先按这三类切——代码与静态配置可以给，真实业务载荷要脱敏或只给结构不给值；"为了让它看懂"而贴整条事件，等于把用户数据外送。
- **提升层**：可复用 Skill（排障素材外发边界）+ 工具（脱敏后的错误上下文）。
## r1392B-1 · 幂等键要用 `trace_id` 而不是执行 `id`：重试与挂起续跑都会换 id
- **来源**：Pipedream《Triggers》（pipedream.com/docs/workflows/building-workflows/triggers.md，51,532 B，2026-12-17 r1392B 实拉；逐串命中 `steps.trigger.context.id should be unique for every execution` / `steps.trigger.context.trace_id will hold the same value for all executions tied to the same original event` / `if you have auto-retry enabled and it retries a workflow three times, the id will change, but the trace_id will remain the same` / `if you call $.flow.suspend() … you'd see two total executions … trace_id will be the same`）。
- **★两个标识语义相反**：`id` 每次执行都新（含重试、挂起后续跑各算一次）；`trace_id` 对"同一个原始事件"的所有执行保持不变。
- **★推论**：去重/幂等/计数只能挂 `trace_id`；用 `id` 做去重等于把每次重试都当成新事件，重试越多写得越多。
- **判据**：开启自动重试后出现"一条事件写了两三行"，先查幂等键是不是 `id`。
- **提升层**：工作流（幂等设计）+ 工具（平台执行标识）。
## r1392B-2 · 默认先回 200 再干活：`200` 只代表已收到，不代表已处理
- **来源**：同上（逐串命中 `By default … you should expect to receive a 200 OK status code with the following payload` / `To customize this response` / `set the immediate property to true` / `tells $.respond() to issue a response back to the client at this point … After the HTTP response has been issued, the remaining code in your workflow runs` / `The HTTP Response action … will always respond immediately` / `The stream must close … within your workflow execution timeout` / `You cannot return a Readable and use the immediate: true property`）。
- **★默认响应体是固定 HTML 页**，不是你的业务结果；302/500 只在流程真的抛错时才出现——所以调用方看到 200 只说明"入站成功"。
- **★三种响应姿势**：`$.respond({status,headers,body})` 流程末尾回真实结果；`immediate:true` 立刻回、后续继续跑（Slack 这类要求即时 200 的入口必用）；HTTP Response Action 永远立即回。
- **★流式不能立即回**：返回 Readable stream 必须 `await $.respond()` 且流须在执行超时内读完；`immediate:true` 与流互斥。
- **判据**：上游"调用成功但下游没结果"时，看是不是默认 200 被当成了完成信号——要么等真实响应，要么另建回调/轮询确认。
- **提升层**：工作流（同步/异步应答契约）。
## r1392B-3 · 入站请求先归一化再做业务判断：header 键全小写、JSON 转对象、multipart 摊成字段
- **来源**：同上（逐串命中 `Pipedream will automatically lowercase header keys for consistency` / `Pipedream converts that JSON to its equivalent JavaScript object` / `Pipedream parses the payload and converts it to a JavaScript object with a property per form field` / `we'll issue a 413 Payload Too Large status when the body exceeds our specified limit`）。
- **★三处归一**：header 键一律小写（`X-Signature` 取不到，须取 `x-signature`）；JSON body 已是对象（无需再 parse）；multipart 的每个表单字段变成一个属性（`event.body.name`），文件走 Large File Support 另传。
- **★体积闸门**：超上限直接 413，**流程根本不启动**——所以"日志里什么都没有"未必是被攻击，可能只是体积被拒。
- **判据**：验签失败但密钥无误，先查签名头名大小写；"请求没进流程"先查 413 与体积。
- **提升层**：工具（入站数据契约）+ 工作流（校验顺序）。
## r1393C-1 · 定时任务有三处独立的时区默认，跨时区设置最容易只差一个"没带 --tz"
- **来源**：OpenClaw《Automation troubleshooting》（docs.openclaw.ai/automation/cron-jobs/troubleshooting.md，11,458 B，2026-12-17 r1393C 实拉；逐串命中 `Cron expressions without --tz use the gateway host timezone` / `at schedules without timezone are treated as UTC` / `Job activeHours has its own timezone (user, local, or an IANA zone), independent of the cron expression's --tz` / `For cron schedules, verify timezone (--tz) vs the host timezone`）。
- **★三处默认各不同**：cron 表达式不写 `--tz` → 用**网关主机时区**；一次性 `at` 不写时区 → 按 **UTC**（不是本地）；`activeHours` 有自己的时区（`user`/`local`/IANA），**与 cron 的 `--tz` 互不覆盖**。
- **判据**：设完"明天 9 点提醒"差 8 小时，先看是不是走 `at` 且没给时区（默认 UTC）；改 `--tz` 也不会改 `activeHours` 的窗口。
- **提升层**：工作流（调度口径）+ 工具（参数默认值）。
## r1393C-2 · 运行状态 `ok` 只代表"agent 回了话"：exec 失败被回复吞掉，要另读 diagnostics
- **来源**：同上（逐串命中 `A run can finish ok after an exec call fails and the agent replies` / `Check diagnostic: in openclaw automations show <jobId> or diagnostics in run history` / `unresolved exec failures produce a warning without exposing command arguments` / `A recovered final answer replaces a stale shell warning, but an unrecovered failure or typed execution denial remains an error` / `This also applies to node_exec, gateway_exec, and sandbox_exec`）。
- **★状态与证据分开**：`ok` 是"这一轮结束且 agent 给出了答复"，不等于里面的命令都成功；exec 类调用（含 `node_exec`/`gateway_exec`/`sandbox_exec`）失败会留一条**不含命令参数**的警告在 diagnostics。
- **★"恢复"会覆盖警告**：后续回答成功解决时，陈旧的 shell 警告被顶掉；未恢复的失败或"类型化执行拒绝"仍算错误——所以只看最后一次警告会漏。
- **判据**：定时任务"跑成功了但结果不对"，别信 status，去读 `automations show` 的 `diagnostic:` 与 run history 的 `diagnostics`。
- **提升层**：工作流（成败判定）+ 工具（诊断读取）。
## r1396A-4 · hook 的 messages 不是通用发送面：只被少数生产者当回复，晚推即丢；旧 metadata 块静默失效
- **来源**：docs.openclaw.ai `automation/hooks/writing-hooks`（7,839 B 正文，2026-12-17 r1396A 实拉；逐串命中 `Returned values do not block, cancel, or rewrite the operation` / `Pushing to event.messages is not a general send-message API` / `Awaits handlers, joins strings with blank lines, and attempts a reply to the originating channel/recipient` / `Handlers run, but messages are not routed as chat replies` / `Ignored as replies, including /stop, automatic reset, message events, bootstrap, patch, and Gateway lifecycle events` / `Append messages before the handler's promise settles; detached work that pushes later can miss the producer's delivery step` / `The pre-July 2026 metadata.clawdbot format is no longer read` / `event declarations and requirements in the old block are ignored`）
- **★返回值不拦截**：handler 返回 void/Promise<void>，返回值与抛错都**不会阻塞、取消或改写**被观测的那个操作——hook 是旁听者不是闸门，要拦必须用审批类接口。
- **★投递面按生产者分裂**：只有 `/new` `/reset` 这类聊天命令处理会等 handler 结束、把 messages 用空行拼接后发回原会话（保留账号与线程）；Gateway 侧的 session create/reset RPC 触发同事件但**不投递**；compact before/after 交给调用方的通知回调；**其余全部忽略**（`/stop`、自动 reset、message 事件、bootstrap、patch、生命周期）。→ 判据：**"我 push 了消息但用户没收到"先查是谁产生的这个事件**。
- **★晚推即丢**：必须在 handler 的 promise settle 之前 push；fire-and-forget 的异步任务晚一步推，就错过生产者的投递步骤。
- **★旧元数据块静默失效**：2026-07 前的 `metadata.clawdbot` 不再被读取，该块里的 `events` 与 `requires` **被忽略且文件不会被重写**——表现是"hook 装着但永不触发"，改法是把它改名成 `metadata.openclaw`。
- **★发现顺序固定**：`handler.ts` → `handler.js` → `index.ts` → `index.js`，取第一个存在的；同名多份不会都加载。
- **提升层**：工作流（事件钩子的投递与触发自检）／可复用 Skill（"必然执行机制"的真实边界）。
- 判重：`agent/agent-guild` 与 `system/rule-gate-authoring` 既有条目管 hook 的信任面、质量门禁与"能脚本查就落门禁"；本条管**hook 自身的执行与投递语义**（不拦截、投递面分裂、晚推丢失、旧块失效、发现顺序），轴在机制边界不在治理策略。
## r1396C-1 · 转发的内容永不当作转发者的命令执行：可执行指令的来源是白名单（来源：docs.openclaw.ai《Feishu message types》`https://docs.openclaw.ai/channels/feishu/messaging`，252,694 字节，2026-12-17 r1396C 实拉；逐串命中 `Only text and rich-text ( post ) messages a user writes, voice messages, and cards sent by bots are read for slash commands and directives` / `Cards a user forwards, shared chats, and merged forwards reach the agent as ordinary content and are never run as the forwarding user's commands` / `Name lookups are limited to the first 50 children in chronological order`）
- **★能被当指令执行的只有四种来源**：本人写的文本、本人写的富文本、语音消息、**机器人发的卡片**；用户转发的卡片、分享的群聊、合并转发，一律按普通内容送进上下文，**绝不按转发者的身份执行**。→ 判据：这是**间接注入的物理隔断**——不靠"提示词里叮嘱别听转发内容"，而是从来源就不进指令通道。
- **★合并转发只有前 50 个孩子能查到发送人名字**：子消息带原始发送者与 UTC 时间戳，但名字解析只覆盖按时间序前 50 个；解析不到就保留发送者 ID。→ 判据：把"名字都补全了"当默认，会在长合并转发里静默退回一串 ID。
- **★语音消息是转写后的文本，不是文件**：配了音频转写就先把语音笔记下载并转写再进回合；飞书载荷里自带转写文本则不再调 ASR；没配转写商，agent 拿到的是 `<media:audio>` 占位 + 已保存附件，不是原始 file_key JSON。表情则相反，只保留可复用的 `file_key`（飞书不支持下载表情资源）。
- **判重**：全库 `转发` 命中仅 agent-guild 的"接收人身份校验挡转发"（管审批表单代签），不同轴；`slash`/`UUID` 0 命中。→ **提升层**：模型（指令来源白名单）／工作流（消息准入）／可复用 Skill（来源准入检查：谁写的→哪种类型→是否机器人）。
## r1396C-2 · 发送侧重试是分级的：文本重试两次靠同 UUID 防重，上传与流式卡片对"不明失败"不重试（来源：同上页 `https://docs.openclaw.ai/channels/feishu/messaging`；逐串命中 `Message creation and replies retry transient network and server failures up to twice, reusing the same UUID to prevent duplicate messages` / `Uploads and streaming-card entity creation do not retry ambiguous failures` / `Only media identified as Ogg Opus from its bytes is sent directly as native audio`）
- **★重试只给幂等动作**：消息创建与回复遇瞬时网络/服务错误最多重试 **2 次**，且**复用同一个 UUID** 以免发重；而**上传**与**流式卡片的实体创建**遇到"结果不明"的失败**不重试**。→ 判据：**"失败就重发"在非幂等面上会造重复卡片/重复附件**；这类失败要人工确认后再补发，别写成自动重试。
- **★语音气泡按字节判定，不按扩展名**：只有字节被识别为 Ogg/Opus 才直接发原生语音气泡；Ogg Vorbis、MP3/WAV/M4A 只在**回复明确要求语音交付**时才用 ffmpeg 转 48kHz Ogg/Opus，普通附件不改；ffmpeg 缺失或转换失败则退回文件附件并记录原因。
- **★封面失败不阻塞视频**：能抽帧且飞书接受图片上传才带预览封面，抽帧失败/超时就按文件发。
- **判重**：与 `wb-flow-automation` r1394B-2（重跑锁版本）同属"重放安全"，本条是**通道级幂等面分级**，重叠 <30%。→ **提升层**：工作流（发送失败处置）／工具（飞书发送面）。触发词：UUID 防重、retry twice、ambiguous failure、Ogg Opus、voice note、cover fallback。

## r1396C-3 · 账号级 `actions` 是整块替换不是合并：想保留的开关必须逐项重写（来源：同上页 `https://docs.openclaw.ai/channels/feishu/messaging`；逐串命中 `An account-level actions object replaces , rather than merges with, the channel-level object` / `Repeat any action gates you want to preserve` / `32 bot sets, 256 stickers per set, and 1–8 keywords per sticker` / `changing an account to a different bot does not reuse the previous bot's set`）
- **★给一个账号加一项权限，会把其它权限一起抹掉**：`accounts.<id>.actions` 覆盖 channel 级 `actions`，不继承——给 work 账号开表情包，必须同时把 `reactions: false` 之类原样再写一遍，否则静默变成默认值。→ 判据：**配置改完要回读"最终生效集合"，不是看"我改了哪一项"**。
- **★表情检索是本地策展集合，不是飞书商店**：只能发该 bot 曾收到的表情（`file_key` 原样复用），不能上传新表情、不能下载资源、不能搜商店；搜索是**关键词子串匹配**（含中文与 emoji，大小写不敏感），不做语义推断。
- **★上限与共享面**：32 个 bot 集合、每集 256 个表情、每个表情 1–8 个关键词（关键词 ≤64 字符、file_key ≤512 字符、查询 ≤128 字符）；`limit` 默认 5、范围 1–10，结果 JSON 上限 3 KiB，`truncated: true` 表示被截断需收窄查询；同一 bot 的多账号共享同一集合，换 bot 不会复用旧集合。
- **判重**：`credential-scoping` r1395B-3 管项目变量三缺口、`rule-gate-authoring` 管策略单调收紧；本条是**账号级配置的替换语义**，全库 `replaces , rather than merges` 0 命中。→ **提升层**：工具（飞书账号配置）／工作流（配置回读验证）。

## r1397C-4 · 事件投递先落本地 spool 再转发：多 worker 不许共写一个文件，自指的投递故障要静默（来源：docs.n8n.io《Stream logs to external systems》`https://docs.n8n.io/administer/observe-and-log/stream-logs-to-external-systems`，1,281,351 B，2026-12-17 r1397C 实拉；逐串命中 `n8n persists each emitted event to a local log file before forwarding it to streaming destinations. The file survives restarts and lets n8n re-emit events that weren't yet delivered` / `workers backed by a shared persistent volume on NFS or EFS, they must not write to the same event log file. Concurrent appends from multiple processes can interleave or corrupt the file, leading to recovery failures and lost events` / `N8N_EVENTBUS_LOGWRITER_MAXTOTALMESSAGESPERFILE bounds how many lines n8n parses from a single event log file during recovery, so a corrupted file can't exhaust process memory` / `n8n doesn't send this event when a policy blocks decrypting a log streaming destination's own credential, to avoid recursive delivery failures. n8n still records those blocks in the server logs` / `Two sets of audit events mention packages, and they're unrelated`）
- **★"先落盘、再转发"是投递可靠性的底座**：每个事件先写**本地事件日志**，再往外部目的地推；文件**跨重启存续**，没投递成功的事件可**重发**。→ 判据：没有本地 spool 的"直推"在目的地抖动时只能丢事件。
- **★多 worker 共享卷上必须一进程一个文件**：同一事件日志文件被多进程并发 append 会**交错或损坏**，恢复失败、事件丢失。→ 判据：spool 文件名的粒度是"进程/worker"，不是"服务"。
- **★恢复读取要有行数上限**：损坏文件可能极大，解析行数必须封顶（否则一次恢复就能吃光内存）。
- **★自指故障要静默**：当策略拦住了"解密日志目的地自身凭据"时，**这条事件不再往外发**（否则投递失败→再发事件→再失败递归），但**服务端日志仍记**。→ 判据：监控链路自身的故障不能走它监控的那条链路。
- **★命名相似的两组事件要分开订阅**：带 package 字样的审计事件有两套、互不相关；订阅时按**事件名精确枚举**，别按前缀猜。
- **判重**：本节 r1390B-1~4 讲投递四态/空结果抑制/重启打断，r1396C-2 讲发送重试分级；本条讲**spool 与自指抑制**（可靠性底座 + 文件粒度 + 恢复上限），轴在"事件源如何保证不丢"。
- **提升层**：工作流（投递可靠性与故障隔离）／工具（事件总线语义）／可复用 Skill（投递面检查单：有没有 spool、文件粒度、恢复上限、自指抑制）。

## r1398C-2 · 队列默认不做项目隔离，且整条队列的寿命挂在 Redis 上（来源：www.activepieces.com/docs/flows/managing-queues.md，8,731 B，2026-12-17 r1398C 实拉；逐串命中 `Your project is already running as many flows as it's allowed to at once` / `AP_PROJECT_RATE_LIMITER_ENABLED` `false` / `While it's off, every project shares all the workers` / `AP_DEFAULT_CONCURRENT_JOBS_LIMIT` `5` / `Only queued and paused runs can be cancelled` / `Redis` `Required` `If Redis loses its data, runs that were waiting stay in Queued and never start` / `Use a Redis setup that keeps its data on disk` / `runs that another flow starts` `Normal`）
- **★排队只有两个原因**：项目并发额度已满，或 worker 全忙；排队不是丢失，有位置就开始。→ 判据：看到 `Queued` 先分清是**自己的额度**还是**整个安装的 worker**，两者扩容动作不同。
- **★默认是"大锅饭"**：`AP_PROJECT_RATE_LIMITER_ENABLED` 默认 `false`，关着时所有项目共享全部 worker；开了以后每项目默认 5 个并发（可被管理员单项目改）。→ 判据：自托管没开这个开关，**一个大项目就能把别人的运行饿住**；阈值要按"最吵的邻居"定，不是按平均值。
- **★子流运行也计入项目并发额度**，优先级只到 `Normal`——大循环拆子流会把后续运行排到队里（与 `defaults/wb-flow-automation` r1398C-1 的拆流修法要一起算）。
- **★队列的持久性等于 Redis 的持久性**：官方明确 Redis 必须开落盘，否则 Redis 一丢数据，**排队的运行永远停在 Queued 再也不启动**（不是失败、不是重跑，是静默消失）。→ 判据：投递可靠性检查单里要加一条"队列后端是否持久化"，并把 `Queued` 超时当作独立告警项。
- **★只有排队中与暂停中的运行能取消**：已在跑的取消不了。→ 判据：想"撤单"必须在运行启动前做，界面上给的是排队窗口，不是随时刹车。
- **判重**：`r1354B-5` 已有队列三档优先级与轮询 5 分钟；本条补**项目隔离默认关闭**与**Redis 持久性即队列寿命**两个新事实，重叠约 35%。
- **提升层**：工具（队列后端配置）／工作流（并发额度分配与排队告警）／可复用 Skill（投递可靠性检查单加"队列后端持久化 + Queued 超时"）。

## r1399C-2 · 评分只能有一个真源：引擎出结论、渲染器只呈现、扩展指标包只能追加（来源：GitHub `openai/plugins`·`plugins/plugin-eval/references/technical-design.md`，SHA `73495568`，2026-12-17 r1399C 经 GitHub MCP 实拉；逐串命中 `The engine is the source of truth. Other surfaces must not invent their own scoring logic` / `The report output is deliberately thin. It should present the existing result cleanly, not compute new conclusions` / `Extension metric packs are stored under extensions[] and do not overwrite the core summary` / `The core engine stores the result under extensions[] without allowing packs to rewrite the main summary`）
- **★一个结果文档，一个算分的人**：核心引擎产出规范化 `evaluation-result`（`target`/`summary`/`budgets`/`checks[]`/`metrics[]`/`artifacts[]`/`extensions[]`/`improvementBrief`）；**渲染器（JSON/Markdown/HTML）只呈现，不许自己算结论**；路由/向导也不许发明评分。→ 判据：同一份报告在三种格式里数字必须一致；不一致就是有人在渲染层偷偷算了一遍。
- **★扩展只能追加到自己的段，改不动主摘要**：第三方指标包输出 `checks[]`/`metrics[]`/`artifacts[]`，落在 `extensions[]`，**`summary` 只由内置检查算**。→ 判据：允许插件改总分＝谁装得多谁分高；扩展的价值是"补充证据"，不是"改判"。
- **★每条检查/指标字段固定**：check＝`id`/`category`/`severity`/`status`/`message`/`evidence[]`/`remediation[]`/`source`；metric＝`id`/`category`/`value`/`unit`/`band`/`source`。→ 判据：没有 `evidence` 与 `remediation` 的告警等于情绪；没有 `source` 的指标不可追溯。
- **★闭环固定五步**：评估 → 看排序后的检查与预算 → 出改进简报 → 按简报重构 → **重跑并 compare**。→ 判据：改进简报是流程产物，不是聊天总结。
- **判重**：`extensions[]` / `improvementBrief` / `evaluation-result` 全库 0 命中；与 `wb-artifact-verification` 的"产物级验证"不同轴（那条验产物，本条定**结果契约与算分权归属**），重叠约 25%。
- **提升层**：工作流（评估结果契约）／可复用 Skill（多表面共用一份结果的写法）。

## r1400B-3 · 定时作业按“谁请求的”授权：请求者在场用现权、无请求者按所有者角色封顶、所有者不存在就不跑（来源：docs.openclaw.ai `automation/cron-jobs/how-it-works.md`，18,133 B，2026-12-17 r1400B 实拉；逐串命中 `Automations run inside the Gateway process, not inside the model` / `A run-now request is authorized when it is queued` / `If it targets the requesting conversation, it starts after that turn ends, using the job's current scheduled authority` / `Removing or disabling the job before launch still stops it` / `Skipped runs and failures before agent execution add a notice to the owning conversation with the reason and the next step` / `A scheduled job targeting session:<key> waits for that conversation to be idle` / `An automation with a recorded requester uses that person's current Gateway access. With named roles, an older automation without one is capped by its owner's current role. Without named roles, it keeps its existing behavior. An automation whose owner no longer exists does not run` / `A restart before adoption records one interrupted failure; it does not report success or replay the reminder`）
- **★调度跑在 Gateway 进程里、不在模型里**；作业定义、运行态与历史进共享 SQLite，重启不丢日程。
- **★“run-now”在入队时授权、并不当场跑**：目标是当前会话时要等这一回合结束，用**作业当时的调度授权**；启动前被删除/禁用仍然停。
- **★按谁的身份授权**：有记录请求者的作业用**该人当前的权限**；没有请求者的旧作业在有命名角色时按其**所有者当前角色封顶**；所有者已不存在则**不跑**。
- **★跳过与“执行前失败”也要留话**：向所属会话补一条带**原因与下一步**的通知——静默跳过等于假装没排过。
- **★定向 `session:<key>` 的作业等该会话空闲才起**；重启若发生在“未采纳”阶段，只记**一次 interrupted failure**：不报成功、也不重放。
- **判据**：作业“到点却没动”先分是跳过还是提前失败（两者都该有通知）；人已离职或权限被撤的旧作业还在跑 ⇒ 授权归属没按当前身份算。**判重**：`ei-reliability` 已有“配置快照 + 最多重准入两次”，本条管**授权归属与跳过/预失败通知**（用谁的身份、留什么话），重叠 <40%。**提升层**：工作流（定时作业的授权与告警）／可复用 Skill（“作业没动”三问：授权还成立吗、跳过了有没有人知道、重启算成功还是失败）。

## r1402B-1 · 幂等账本要"跨重启可查"，且 `status:ok` 只证接收不证完成、不确定的提交不许自动换 ID（来源：docs.openclaw.ai `gateway/protocol/rpc-session-control.md`，77,445 B，2026-12-17 r1402B 实拉；逐串命中 `Retry the same content with the original key after a lost acknowledgment` / `checks the recorded user message (<key>:user) or durable input receipt through an indexed submission lookup, not a history scan` / `A recorded submission cannot dispatch another turn or append another row, even after the in-memory deduplication cache expires or the Gateway restarts` / `Reusing a recorded key with different content returns INVALID_REQUEST with details.reason: "chat-request-conflict"` / `Other recorded submissions return { runId, status: "ok" } ... This confirms acceptance only. It does not guarantee completion or automatic restart recovery` / `a saved failure returns UNAVAILABLE ... error.details.reason: "chat-input-failed"` / `they must not automatically replace an uncertain submission's ID` / `Retain the original sessionId when replaying a submission; a missing or different current physical session rejects that retry` / `Duplicate protection lasts while the user row or input receipt remains in that session. It ends if the session is deleted or replaced`）
- **★账本落在持久记录上，不落内存在缓存里**：判重查的是 `<key>:user` 这条已记录的用户消息或**耐久 input receipt**，走索引，不做历史扫描；**内存去重缓存过期、网关重启**都不能让同一条提交再派发一轮、再追加一行。
- **★同键异内容就是冲突，不是"以新为准"**：复用已记录的 key 但内容变了 → `INVALID_REQUEST` + `details.reason: "chat-request-conflict"`，不静默覆盖。
- **★返回值要分清"接收 / 在飞 / 已失败"**：重复提交有缓存响应就给缓存；排队中或已有 owner 在跑给 `{runId, status:"in_flight"}`；**已记录但无 owner 且存有终态错误**才给 `UNAVAILABLE` + `chat-input-failed`（这个 reason 只指那一条已失败的提交，不是最新一轮的错）；其余已记录提交给 `status:"ok"`——**只证接收，不证完成，也不代表崩溃后会自动续跑**。
- **★"不确定"时冻结 ID**：ack 丢了就带**原 key** 重试；不得由客户端自动给不确定提交换新 ID，必须用户明确决定再发才可换。
- **★重放锚在原会话**：重放要带原 `sessionId`，物理会话已缺失或被替换即拒；去重保护随该会话的 user row / receipt 存续，会话被删或替换即失效。
- **判据**：接入方说"重试了两次却跑了两轮" ⇒ 账本没落持久记录；说"重试后状态 ok 就算成功" ⇒ 把接收当完成。与库内通用幂等条款（`wb-execute-discipline` KB 有 123 处提及幂等键，重叠约 55%）分工：那条讲键怎么造，本条讲**账本落点、三态返回与 freeze-ID 纪律**，独有增量约 45%。
- **提升层**：工作流（提交-确认分层）/ 工具（错误码语义）。触发词：idempotencyKey、chat-request-conflict、chat-input-failed、status ok ≠ completion、freeze submission ID。

## r1402B-2 · 会话读取是"连接绑定"的观测：断连即取消、快照带采样时间、授权只准备被请求的那几行（来源：同上页，同轮实拉；逐串命中 `sessions.describe and sessions.get are connection-bound observations` / `Disconnecting cancels further row-preparation retries, including preparation during authorization, after in-flight preparation settles` / `Accepted session mutations retain their existing completion lifetime` / `Session rows include snapshotAt, the Gateway's sampling time in milliseconds since the Unix epoch` / `Clients use it to order read snapshots, including runtime-only changes that do not advance persisted updatedAt; request order breaks equal-time ties` / `This read timestamp does not replace event ordering or session-identity checks` / `authorization for direct session targets prepares only the requested rows` / `A dirty target must pass stored-data validation before authorization; unrelated rows continue validating in the background`）
- **★读是观测不是承诺**：`describe`/`get` 与连接绑定，**断连就取消后续行准备重试**（含授权阶段的准备），已接受**变更**才保留原完成生命周期。→ 判据：把断线前的读请求当仍在跑，会拿到"永远不回来"的结果；正确做法是**重连后重读**。
- **★快照要带采样时间**：`snapshotAt` 是网关采样时刻（epoch ms），缓存行保留原采样时间；用它排序读快照，能纳入"只改运行时、不推进 `updatedAt`"的变化；**同一时刻按请求顺序破平**。它**不替代**事件顺序，也不替代会话身份校验。
- **★授权只准备被点名的那几行**：直接会话目标的授权只准备请求行；**脏行先过存储校验再授权**，无关行在后台继续校验；`sessions.list` 则先按调用方作用域授权、把行有效性与可见性交给会话读取器。
- **判据**：列表与详情口径不一致（列表有、详情拒）⇒ 先查"授权前是否已过脏行校验"，再看是否把后台校验当成了前台结论。与 r1401B-2（编码一次记账、逐页按当前所有者判权，重叠约 30%）分工：那条管**发送前的授权**，本条管**读路径的连接寿命与快照时序**。
- **提升层**：工具（读接口语义）/ 可复用 Skill（快照对账检查单）。

## r1403A-1 · 定时作业的预算是"墙钟总账"：降级不重置、等待暂停、准备与压缩都算工时（来源：docs.openclaw.ai `automation/cron-jobs/how-it-works.md`，18,133 B，2026-12-17 r1403A 实拉；逐串命中 `Per-run runtime budget: --timeout-seconds when set. Otherwise, isolated/detached agent-turn jobs are bounded by the scheduler's own 60-minute watchdog; command jobs default to 10 minutes, and script payloads default to 5 minutes` / `This scheduler deadline is independent of the per-model-attempt budget (agents.defaults.timeoutSeconds, default 48 hours): starting a fallback does not reset it` / `Setup, execution, and delivery count toward this deadline, including stalls that never report runner startup` / `Explicit waits for session or execution lane capacity pause the budget; admission resumes the remaining time` / `Required preflight memory checkpoints and compaction count as active work, not stalled runner setup. They keep the same per-run wall-clock deadline` / `a shorter job timeout still wins`）
- **★两层预算必须分开记**：**调度器墙钟 deadline**（`--timeout-seconds`，缺省时 isolated/detached agent-turn 60 分钟看门狗、命令作业 10 分钟、脚本 5 分钟）与**单次模型尝试预算**（默认 48 小时）独立；**降级到 fallback 不重置墙钟**——否则一次连环降级可以把作业拖到第二天。
- **★计时覆盖全链路**：准备、执行、投递都算进同一个 deadline，**连"runner 从没报启动"的卡住也算**；作业自身更短的超时优先。
- **★"在等"要不要计费要分两类**：显式等待会话或执行槽容量时**暂停预算**，准入后**恢复剩余时间**；而 preflight 记忆检查点与压缩属于**在干活**，不按"准备卡住"处理，仍计入同一墙钟。
- **判据**：日志里出现"模型尝试超时"与"作业超时"两个不同数字时必须能说清各管哪段；若某作业每次失败后从零开始计时到 48h，说明墙钟被降级重置了。与 `system/automation-delivery-contract` 既有投递条款（重叠约 20%）分工：那条管"投没投到"，本条管"时间账怎么记"。
- **提升层**：工作流（超时排障顺序）／可复用 Skill（作业超时预算表）。触发词：60-minute watchdog、independent deadline、fallback resets、pause the budget、setup timeout、preflight compaction counts。

## r1404A-1 · 公告投递的去重凭证：只有"已验证的同内容发送"能顶替终态，重试与重置都不改写归属（来源：docs.openclaw.ai `cli/cron.md`，47,043 B，2026-12-17 r1404A 实拉；逐串命中 `announce sends the final result unless a verified matching send already did so (progress sends with final: false don't count), then adds confirmed delivery to the destination chat's transcript` / `Retries do not duplicate results` / `Resetting an explicitly configured external destination does not stop delivery: the result enters its current session` / `Implicit agent-turn announcements and routeless WebChat results follow the creating conversation through message edits, branch switches, and resets; they fail visibly if it was deleted` / `Command and script announcements retain an already resolved route without a source-generation check` / `A confirmed external send remains delivered, with a warning if the conversation write fails` / `--delivery-target owner` resolves a positively identified owner DM dynamically instead of following the last group conversation`）
- **★"发过了"必须有凭证**：announce 发终态，**除非**已有内容匹配且已验证的发送；中途 progress 的 `final:false` **不算**凭证。判据：把"中途发过一条"当已投递 → 终态就丢了。
- **★去重靠凭证不靠频控**：重试不产生重复结果；确认成功的外部发送即使会话写入失败也仍算已投递，只给告警。
- **★归属跟着"当前会话"走**：显式外部目的地被重置**不阻断**投递，结果进其当前会话；隐式 announce 与无路由 WebChat 结果跟随创建会话穿越消息编辑/分支切换/重置，**会话被删则可见失败**，不静默吞掉。
- **★命令/脚本的路由解析一次沿用到底**：已解析路由不再做 source-generation 校验（无创建会话的旧作业也能投）。
- **★owner 定向是动态解析**：`--delivery-target owner` 只解析"确证过的 owner DM"，不跟最后一个群聊；不能与 `--to`/`--thread-id`/`--webhook` 并用；设显式收件人即覆盖 owner 定向。
- **判重**：`verified matching send` 全库 0 命中；与 r1403C-1（跨会话溯源）、r1402C-3（投递排障三查）分工：本条管**终态去重的凭证与归属演进**，重叠约 25%。
- **提升层**：工作流（投递对账）／可复用 Skill（公告去重检查单）。触发词：verified matching send、final:false 不算、retries do not duplicate、route reset、delivery-target owner。

## r1407B-1 · 跨渠道"目标串"不是通用地址：provider 前缀与目标类型前缀是两套语法（来源：docs.openclaw.ai `automation/cron-jobs/delivery.md`，45,742 B，2026-12-17 r1407B 实拉；逐串命中 `Only prefixes advertised by the loaded plugin are provider selectors` / `If delivery.channel is explicit, the target prefix must name the same provider` / `channel: "whatsapp" with to: "telegram:123" is rejected instead of letting WhatsApp interpret the Telegram ID as a phone number` / `Target-kind and service prefixes (channel:<id>, user:<id>, imessage:<handle>, sms:<number>) stay channel-owned target syntax, not provider selectors` / `An inferred bare channel ID, alias, or target prefix is not a destination` / `this denial does not fall back to the first allowlisted recipient`）
- **★两套前缀**：`telegram:123` 这类**只有插件广告过**才作 provider 选择器；`channel:<id>`、`user:<id>`、`imessage:<handle>`、`sms:<number>` 是**渠道自有目标语法**，不参与选渠道。
- **★显式渠道必须同源 `to`**：`channel:"whatsapp"` + `to:"telegram:123"` 直接拒，不让 WhatsApp 把 Telegram ID 当手机号发出去。→ 判据：**换渠道时 `to` 必须一起改**，"串号"是静默错发的高发点。
- **★推断出来的裸 ID/别名不是目的地**：即使通讯录有同名条目；这种拒绝**不回退到第一个白名单收件人**（别指望兜底）。要发就显式写 `delivery.channel` 或把 `to` 限定到渠道。
- **判重**：`provider selector` 全库 0 命中；r1404A-1 管公告去重凭证、r1403C-1 管跨会话溯源，均未涉前缀归属。重叠 <20%。
- **提升层**：工具（渠道寻址语法）／工作流（多渠道消息的地址校验）。触发词：provider selector、channel:<id>、target prefix、rejected、bare channel ID。

## r1407B-2 · 状态只在"跑成功 + 必需投递确认"后落盘，否则下一轮拿旧状态重放（来源：同上页）

- **★两步都过才持久化**：脚本返回的 `state` 仅在运行成功**且**必需投递确认后被保存；投递失败或无法确认 → **保留上一份 state**，下一轮收到的还是旧的 `trigger.state`。→ 同一个变化会被**再判一次**，可能重复通知或重复动作。
- **★所以脚本要只读、动作放 payload**：把"写文件/发消息"留在 payload 里，脚本只做观察与判断；state 更新必须幂等，否则"投递抖动"会变成"重复执行"。
- **★state 槽位唯一**：脚本 payload 与条件门共用同一个持久槽位，同一作业两者并存会被拒；上限 16 KB。
- **★三套预算别混**：条件门 30 s / 5 次工具调用；脚本 payload 默认 300 s / 50 次调用，上限 900 s / 200 次；作业 `timeoutSeconds` 又是外层。→ 判据：脚本超时先看是哪一层的额度先用完。
- **判重**：`previous state is kept`、`persisted only after a successful run` 全库 0 命中；r1403B 管"结果五态"（`record_result`），本条管**状态持久化的前置条件与重放后果**，重叠 <30%。
- **提升层**：模型（幂等推理）／可复用 Skill（观察-动作分离）。触发词：state persisted、trigger.state、delivery unconfirmed、script payload budget。

## r1409A-2 · 表格与折叠块要按渠道选形态：四种表格模式，折叠块不支持就展平（来源：docs.openclaw.ai `concepts/markdown-formatting.md`，9,993 B，2026-12-17 r1409A 实拉；逐串命中 `markdown.tables controls how a channel converts Markdown tables, per channel and optionally per account` / `code | Render as an aligned ASCII table inside a code block (fallback default)` / `bullets | Convert each row into label: value bullet points` / `block | Keep native tables where the transport supports them; falls back to code otherwise` / `off | Disable table parsing; raw table text passes through unchanged` / `Matrix defaults to block (native tables); Mattermost defaults to off; Signal and WhatsApp default to bullets; Telegram defaults to block (which resolves to code unless the account has richMessages enabled)` / `Other channels, including Telegram accounts without rich messages, flatten each disclosure to **Summary** followed by the visible body so no content is hidden or lost` / `Spoiler markers (||spoiler||) are parsed for Signal ... and Telegram ... Other channels treat ||...|| as plain text`）

- **★表格四模式**：`code`（对齐 ASCII 表塞进代码块，通用兜底）／`bullets`（每行转 `label: value` 子弹）／`block`（保留原生表，传输层不支持则退 `code`）／`off`（不解析，原样透传）。渠道默认不同：Matrix `block`、Mattermost `off`、Signal 与 WhatsApp `bullets`、Telegram `block`（无 richtext 时实为 `code`）、其余一律 `code`。
- **★判据**：往不渲染富文本的渠道（飞书群、微信、SMS、多数 IM）发三列以上参数表，**要么 `bullets`、要么 `code`**；直接贴 Markdown 表会变成一堆竖线混排，可读性比子弹列表更差。两列以内的对照优先 `label: value` 一行一条。
- **★折叠块只在支持处原生**：`<details><summary>` 仅在 Control UI 与开启 rich messages 的 Telegram 原生折叠；**其他渠道一律展平成"加粗摘要 + 可见正文"，内容不丢也不藏**。→ 判据：**别把关键结论塞进折叠块**——在多数渠道它根本折不起来，反而多出一行摘要噪声。
- **★`||spoiler||` 只在 Signal/Telegram 生效**，其他渠道当普通文本原样露出。→ 判据：涉及隐私就别用 spoiler 语法，改用"另发一条/另发文件"。
- **判重**：`tables: bullets` 全库 0 命中；本技能既有条目管投递凭证与寻址，本条管**输出形态选择**，重叠 <15%。
- **提升层**：工具（渠道渲染能力矩阵）／模型（同一内容按承载渠道改写形态）。

## r1409A-3 · 分块在 IR 上切：样式不跨块、前缀不断句、代码块整块保留（来源：同上页）

- **★三段流水线**：Markdown → IR（纯文本 + 样式/链接 span）→ 按渠道渲染。**分块作用在 IR 上**，样式与链接随文本一起切片；**内联样式永不跨块**，渲染器在下一块开头**重新打开**该样式。
- **★列表与引用前缀属于 IR 文本**：所以不会在 `- ` 或 `> ` 中间断开；引用前缀每行都加，计入渠道长度上限但不改 span 偏移；围栏代码块**整块保留并带尾换行**，否则闭合栅栏渲染错。
- **★体积按渲染后计量**：分块上限测的是最终负载（含转义与链接重写），不是源字符数——同一个 4,000 字符上限，链接多的消息实际更短。
- **判据**：长答案里代码块/表格/列表混排时，按"整块不可分"来规划长度；被切开的代码块会渲染成裸文本，比截断更糟。
- **判重**：`chunkMarkdownIR` 在 wb-max-token-saver 已有（管 token 侧），本条管**投递侧的分块边界语义**，重叠约 30%，独有增量在"样式重开 / 前缀不断句 / 代码块整块 / 按渲染后计量"四点。
- **提升层**：工具（分块算法契约）／工作流（长消息排版的预算）。

## r1409C-2 · 计量口径：未知不等于 0，也不许反推

- **★缺分项就显示未知，不要从总数拆**：上游只报总数的场合，输入/输出两栏留 `?`；把总数按经验比例劈成两半，是在往报表里灌假数据。
- **★只有总数就只报总数**：写成 `1.3k total` 一类聚合形式，明确它没有分项，别塞进 in/out 两格。
- **★部分字段可用时，可用字段照常显示**：缓存命中数即使 in/out 全缺也要显示——"大部分未知"不等于"全都不许报"。
- **★成本只在该模式明确支持时估算**：基础计数模式永不折算金额；只有富信息模式（明确会算成本的那种）才给金额，绝不在计数视图里悄悄乘单价。
- **★口径要带"这一轮的"与"累计的"区分**：单轮聚合、最后一次调用、会话累计是三个不同口径，混着报会让读者拿单次值当累计值。
- **判据**：任何报表里出现"0"，读者都会当成"确实是零"；未知一律用 `?`/留空/明确标注，是避免假精确的最低成本手段。**提升层**：工作流（输出口径纪律）／可复用 Skill（报表三问：分项有没有、口径是哪层、未知怎么标）。触发词：unknown vs zero、do not infer split、total only、cost estimation、per-turn vs cumulative。

## r1409C-3 · 模板渲染：空片丢弃 + 完备度守卫

- **★空值不渲染成空标签**：模板按"片段（piece）"组织，每片渲染后若为空就丢弃，幸存片段再用分隔符拼接。这样缺模型的渠道不会出现 `模型： ·成本：` 这种残骸。
- **★完备度用布尔守卫位显式暴露**，而不是让模板去猜：`has_tokens`（有没有总量）、`has_split_tokens`（有没有 in/out 分项）、`has_total_only_tokens`（只有总量）。三守卫组合出全部数据状态，模板据此选分支。
- **★守卫位 + `when` 条件 + `|fallback` 后缀**三者配合：缺值默认是空，模板要显示就必须显式写条件或兜底，**默认不显示**比默认显示 `0`/`N/A` 更安全。
- **★每渠道一份有序片段表 + 一份 `default` 兜底**：无专属配置的渠道落到 default，避免每加一个渠道就漏配。
- **★模板带 schema 版本号**（如 `openclaw.usageBar.v1`）：片段键名与契约路径会演进，带版本才能在改契约时识别旧模板而不是静默错渲染。
- **判据**：渲染结果里出现的每个分隔符都应由"确实有两个非空片段"解释；出现孤立分隔符 = 空片没有被丢弃。**提升层**：工作流（多端一致输出）／可复用 Skill（模板契约写法）。触发词：piece、drop empties、sep、has_split_tokens、surface fallback、schema version。
## r1417B-1 · 重启后"后台命令丢了"有三种真相，通知只能分档说，且存储行里没有命令正文（来源：https://docs.openclaw.ai/gateway/background-process.md，59,672B，2026-12-18 r1417B 实拉；逐串命中 `The notice runs as the requester who started the command, admitted again against current access` / `The stored row carries no command text or output` / `On macOS, a killed Gateway can leave a command running` / `because the Gateway cannot observe the container`；全库 `存储行` 1 处弱相关）
- **★三档真相，别混成一句"已中断"**：正常停止/重启 → 命令确实被停（说"已停止"）；Linux 崩溃/被杀 → 进程随网关一起没了（也说"已停止"）；**macOS 被杀 → 命令可能还在跑，但结果不会再唤醒会话**（只能谨慎表述）；跑在沙箱容器里的 → 网关**观察不到容器**，同样只能"可能仍在跑"。
- **★通知是"以发起者身份重新准入"的一次新轮**：通知按最初发起该命令的人的身份发起、并按**当前**访问权限重新准入；reset/归档/隐藏子代理/已结束的定时会话**不发**通知，incognito 会话**从不记录**。
- **★存储行不含命令正文与输出**：只有进程句柄与启动时间，靠它去 transcript 里回找；**记不下来这一行时命令照常运行，只是少了重启通知**——所以"没收到通知"不等于"没跑过"。
- **★要活过重启必须显式 `background: true`**：普通后台命令重启后一律算丢。
- **判据**：报"后台任务中断"前先分平台/沙箱；"没收到通知"只能推出"没通知"，推不出"没执行"。
- **与既有条分工**：既有四态条讲投递状态；本条讲**进程侧真相分档与通知的可信边界**，重叠约 20%。
- **提升层**：工作流（重启后状态判定）／工具（后台进程生命周期）。
- 触发词：重启后命令还在吗、疑似丢失、后台进程通知、macOS 残留、沙箱观察不到。

## r1418A-1 · "跳过"是独立第三态：本地模型没起来不算失败，也不吃退避额度

- **★跳过与失败分开记账**：作业指向的本地 provider（base URL 在 loopback、私网或 `.local`）时，isolated 作业在起 agent turn 前先做轻量 preflight——对 `api: "ollama"` / `"openai-completions"` 只探端点连通、不发模型请求；连不上就把这次 run 记成 `skipped`，留到后续排期重试。
- **★跳过不推进退避、默认也不告警**：`Skipped runs are tracked separately from execution errors. They do not affect retry backoff`；要让失败告警也收到反复跳过，必须显式 `--failure-alert-include-skipped`。
- **★预检结论有 5 分钟共享期**：排期运行共享同一结论；刚把服务拉起来要立刻验证，用 `openclaw automations run <job-id>` 强制跑一次，别干等下一轮排期。
- **★`--wait` 只有一种算成功**：退出码 0 仅当 `completionStatus: "succeeded"`；`failed`、`unknown`、执行错误、被跳过、缺 `runId`、超时全部非零。JSON 里 `status` 是载荷执行结果、`completionStatus` 是整次运行，看的是两个字段。
- **判据**：模型没起来导致没跑，报"跳过"不报"失败"；更不要把它算进"连续失败次数"，否则退避会越拉越长，服务恢复后反而要等更久。
- **提升层**：工作流（调度失败分诊）／可复用 Skill（定时任务失败三分类：跳过／执行错误／投递未确认）。
- 触发词：模型没起来、skipped 算不算失败、预检、退避被拉长、--wait 退出码。

## r1419B-1 · 可续跑的批量作业靠 journal：同 run ID 幂等、失败游标停在首个坏页前、收尾必须从头再对账一遍（来源：docs.openclaw.ai `clawhub/plugin-category-refresh` 8,814 B，2026-12-18 r1419B 实拉；逐串命中 `Use the same run ID: existing journal rows are skipped, never replaced` / `that cursor stops before the first incomplete page, even if later pages completed` / `A request that lost its response might still finish on the server; wait for it to settle before retrying` / `Run one final traversal from the beginning with the same run ID to reconcile changes during enumeration` / `Each preview handles at most twenty pages of ten package rows, with at most four simultaneous actions`）

- **★进度真相在 journal，不在游标**：每处理一行写一条 journal 记录；重跑时**同 run ID 已存在的行直接跳过、绝不替换**。→ 判据：**幂等键是"作业 ID + 行身份"，不是"跑到第几页"**——只有游标没有 journal，重跑必然重复写入。
- **★失败游标取保守端：停在首个未完成页之前，哪怕后面的页已经成功**。→ 判据：**宁可重做已完成的部分，也不留一个缺口**；"跳过坏页继续"在多页批量里等于给自己埋一个永远查不到的空洞。
- **★响应丢失 ≠ 失败**：请求可能已在服务端跑完，**先等它落定再重试**。→ 判据：把"没收到响应"与"没执行"分开；直接重发是最常见的重复写入来源。
- **★收尾要再全量走一遍对账**：从头、同 run ID 再遍历一次，把枚举期间新产生的变更接住。→ 判据：**一次性遍历永远不是完整的**——分页期间数据会变，最后一趟是补账，不是重复劳动。
- **★并发与页大小同时设上限**：每批最多 20 页 × 10 行、最多 4 个并发动作。→ 判据：限额写在作业定义里，不靠操作者自觉。
- **判重**：`resumeCursor`、`对账一遍` 全库 0 命中；与 `wb-flow-automation` 的"断点续跑"（流程级）分工：本条管**批量数据作业的 journal / 游标 / 重试语义**，重叠约 30%。
- **提升层**：工作流（可续跑批量作业）/ 工具（journal 表与幂等键）。触发词：run ID 幂等、journal rows skipped、失败游标保守、响应丢失先等落定、收尾再全量对账、每批并发上限。

## r1419B-2 · 批量改动走 preview → accept（前 10 行事务预演后回滚）→ apply 三段，审阅哈希只绑不可变字段（同来源，SHA 同上；逐串命中 `Choose at most 100 rows for a wave, starting with a small pilot` / `Accept marks reviewed rows accepted and rehearses the first ten through a transaction that rolls back` / `Category state stays unchanged` / `The hash binds the release, source hash, classification, and category assignment` / `It intentionally excludes mutable journal status` / `Report cursors and preview cursors belong to different tables` / `Fallback rows cannot be accepted`）

- **★三段式：预演不改可见状态 → 审阅 → 分波执行**。preview 只写 journal，不改用户看到的东西；accept 把行标为已审（accepted）并**拿前 10 行真跑一次事务然后回滚**；apply 才落库。→ 判据：**"预演成功但状态没变"才是对的**，预演就改数据等于没有预演。
- **★分波，先小规模 pilot**：单波 ≤100 行，第一波从极小批量起，跑通再放大。→ 判据：批量改动的风险与单批规模成正比，而收益不随规模线性增长。
- **★审阅哈希只绑不可变字段**：`reviewHash` 绑定 release、source hash、分类结果、类别归属，**故意排除可变的 journal 状态**——所以同一哈希在 preview→accepted→applied 全程有效。→ 判据：**哈希要跨状态可用，就不能把状态本身写进去**；否则每推进一态就要重新审阅一次。
- **★游标分表，不许互换**：report 游标与 preview 游标属于不同表。→ 判据：同一作业的多种"位置"要显式命名，混用会跳行或重读。
- **★不可接受的条目单独处理**：兜底（fallback）行不允许被 accept；分类失败要**换新 run ID 重试**，不在旧 run 里硬塞。→ 判据：**审阅通道只接受"有证据的分类"**，兜底值走重试而不是走审批。
- **提升层**：工作流（分批上线的三段式）/ 工具（审阅哈希设计）。触发词：preview/accept/apply、前 10 行事务回滚、单波 100 行、reviewHash 只绑不可变、游标分表、fallback 不可 accept。

## r1419C-2 · 写文件前再核一次"提案依据是否还是当前状态"：变了就不写、保留新文件并报错（同来源 `cli/doctor/running` 38,078 B，SHA 同上；逐串命中 `it checks that the selected root config file still matches the source of that proposal` / `If its contents or selected path changed before the write, Doctor preserves the newer file` / `leaves the pending config fixes unwritten, and exits with an error` / `names the file that was written, and reports whether the write was rolled back`）

- **★写前一致性校验（提案新鲜度）**：在真正落盘前，重新确认目标文件仍等于当初生成提案时读到的那一份——**内容变了、连路径被换了都算失效**。失效时：**保留更新后的文件、把待写的修复留在未写状态、以错误退出**，要求人重跑以审阅新提案。
- **★不覆盖别人的新改动优先于"把这次任务做完"**：并发编辑下，正确行为是**作废自己的提案**，而不是把旧提案盖上去。
- **★写后失败必须回报三件事**：写到了哪个文件、有没有回滚、恢复是否已确认。→ 判据：**"保存成功但后续处理失败"是最难排查的一半状态**，只报"失败"等于把烂摊子留给下一个人。
- **判重**：与 `wb-execute-discipline` KB 的"写前再核对 session revision"（r875B，会话写入）内核同源，本条是**文件写入 + 提案作废 + 回滚回报**的应用面，重叠约 45%，独有增量在"不覆盖、作废并报错"与"回滚与否必须明说"。
- **提升层**：工作流（写前校验）/ 工具（提案新鲜度）。触发词：写前再核、提案失效就不写、不覆盖新文件、回滚要明说。

## r1420A-1 · 失败告警按"事故"聚合而非按次刷屏，且"必达投递失败"不算执行失败（来源：docs.openclaw.ai `automation/cron-jobs/delivery` 31,033 B，2026-12-18 r1420A 实拉；逐串命中 `A job with a failure route is alerted from its first failure, with a 1-hour cooldown between different failures` / `the same unresolved failure repeats at most once a day` / `Repeated failures with the same cause form one incident and alert once, across cooldowns and restarts` / `Skipped runs and unknown delivery outcomes do not count as recovery` / `A successful run clears the incident silently` / `A required delivery failure is not an execution failure` / `A model run that finishes with a reply saying the task is blocked is a successful run` / `The hold covers at most three re-runs`）

- **★告警单位是"事故"（incident），不是"失败次数"**：同因重复失败聚成一个事故、只告警一次，**跨冷却与重启都算同一个**；异因或换目的地才可再告警。→ 判据：**"又失败了再发一条"是噪声源**，重复告警会让人把告警全部静音。
- **★两级节流**：不同失败之间冷却 1 小时；**同一个未解决失败一天最多一次**。→ 判据：紧急度靠"事故"分层，不靠刷频次。
- **★恢复只认成功**：**跳过与"投递结果未知"都不算恢复**；成功才静默清事故。→ 判据：**unknown 是未知，不是好结果**；用它清事故等于把问题藏起来。
- **★执行成功 ≠ 投递成功，两者分开记**：必达投递失败时，运行仍记 `status: ok`，而整轮 `completionStatus: failed`；**它不改退避计数、形成自己的事故、只用成功清除**。→ 判据：报"任务成功"要看是哪一个成功；把投递失败算成执行失败会让重试策略跑偏。
- **★"说任务被阻塞"是成功运行**：模型回一句"被阻塞"属于正常完成（`NO_REPLY` 可抑制），**provider 故障与执行超时才计失败**。→ 判据：别让"诚实地报告做不了"被当成系统错误。
- **★瞬时故障先自己重跑，告警等一下**：provider 网络错误/超时/过载/限流/5xx 先按 30 秒、1 分钟、5 分钟重跑（或赶上下次排程），**最多三次**；期间告警与修复都等；全失败再按完整次数告警。作业自身的执行超时、脚本失败、命令超时**不在这个豁免里**。
- **判重**：`completionStatus` 虽有 r870B 条目（两套状态并存），但"必达投递失败记为整轮 failed 且不进退避"与事故聚合未覆盖，重叠约 40%。`incident` 在库中仅见权限吊销与回归套件语境。
- **提升层**：工作流（告警聚合）/ 工具（事故与状态字段）。触发词：incident 聚合、一天最多一次、unknown 不算恢复、必达投递失败、阻塞回复算成功、三次快速重跑。

## r1420A-2 · 投递对象要"可证实的身份"，缺路由不猜也不跳过执行（同来源 31,033 B，SHA 同上；逐串命中 `It never follows the last group conversation` / `guesses when owner identity is ambiguous` / `A missing owner route does not skip execution` / `records the unavailable destination without falling back to the last conversation` / `Owner targeting cannot combine with` / `blocks direct/DM delivery for the job`）

- **★owner 定向只在"能确证是谁"时才发**：绝不跟随上一个群会话、绝不在 owner 身份模糊时猜；显式设了 owner 定向后，**再设 `--to` / thread / webhook 是非法组合**。
- **★缺路由不跳过执行**：owner 路由缺失时任务照跑，**记录"该目的地不可用"，不回落到上次会话**。→ 判据：**"没找到人就当没发生"会毁掉任务本身的完成度**；执行与投递是两件事。
- **★反向开关要显式**：`directPolicy: block` 用于禁止私聊投递（默认放行）。→ 判据：**默认值写在契约里**，不要靠"没人会私聊我"。
- **判重**：与 r1390B 投递四态（状态语义）互补，本条管**目的地选择与身份确定性**，`owner 投递` 全库 0 命中，重叠约 25%。
- **提升层**：工作流 / 工具。触发词：owner 定向、不跟随上个群、身份模糊不猜、缺路由不跳过、directPolicy block。

## r1420B-1 · 作业私有便签（scratch）的三条工程约束：有上限、进提示但不进清单、写入必须带 revision（来源：docs.openclaw.ai `automation/cron-jobs/payloads` 35,379 B，2026-12-18 r1420B 实拉；逐串命中 `capped at 256 KiB` / `omitted from job lists, job definitions, and run history` / `It becomes model prompt context even though it is omitted from job-list and history responses` / `Writes are revision-checked` / `retry the same offset and revision with a smaller` / `If the revision changes, discard the pages and start again` / `Scratch is context, not a scheduler`）

- **★"不在清单里"不等于"模型看不到"**：scratch 会注入运行上下文、却不进作业列表/定义/历史——所以**绝不能放密钥或令牌**（官方原文直接警告）。→ 判据：**脱敏看的是"进不进提示"，不是"显不显示在界面"**。
- **★写入是 revision 校验的**：带 `expectedRevision` 写，冲突就重读对账，不盲目覆盖。→ 判据：并发写入（人 + 定时任务）时，后写者必须先看版本。
- **★分页读有长度恒等式，页坏了要用更小的 maxChars 同 offset 重试，revision 变了整批作废**：每页长度必须等于 `(nextOffset ?? totalChars) - offset`（UTF-16 单位）；页不可解析/截断/长度不符 → 同 offset 同 revision 减小 maxChars 重试；**revision 一变就丢弃已读页从头再来**。→ 判据：分页读不能"凑着拼"，长度对不上就是数据不可信。
- **★scratch 是上下文不是调度器**：`tasks:` 块与 `HEARTBEAT.md` 不会被读；别把待办写进便签指望它驱动执行。
- **判重**：`scratch_get` 全库 0 命中；与既有"作业 scratch 空则跳过"条目（监控策略）分工：那条讲跳过判据，本条讲**存储契约与读取协议**，重叠约 30%。
- **提升层**：工具（状态存储契约）/ 工作流。触发词：scratch 256KiB、不放密钥、expectedRevision、分页长度恒等式、revision 变了重来。

## r1420B-2 · 无人值守作业要有"结果账本"：五态结果 + 最近有意义结果随作业保存并进下次提示（同来源 35,379 B + `managing-jobs` 24,522 B，SHA 同上；逐串命中 `Every outcome except \`no_change\` needs a 1–2000 character summary` / `It records the result without sending a notification` / `a different second result is rejected` / `stay visible in Automations until a later \`progress\` or \`done\`` / `included in the next prompt, even when the reply is silent` / `quiet checks and failures do not overwrite it` / `a run that only failed a call and then ended silently is still a failure` / `An empty model final is not silence and records a failed run`）

- **★结果五态**：`no_change` / `progress` / `done` / `blocked` / `needs_attention`；**除 `no_change` 外必须写 1–2000 字摘要**；只记账不发通知（通知走投递通道）；**同一次运行里第二个不同的结果会被拒**。→ 判据：**"跑完了"与"有变化"必须分开表达**，否则每次运行都像有产出。
- **★未解决态要自己浮着**：`blocked` / `needs_attention` 会一直显示，直到后续 `progress` / `done` 覆盖。→ 判据：让人看见"卡住"，别靠人回忆上次哪条没做完。
- **★最近一次有意义结果随作业持久化，并注入下一次提示**——即使当次回复是静默；**静默检查与失败不会覆盖它**。→ 判据：**无人值守任务的连续性靠这份账本，不靠上下文长度**。
- **★三种"看起来没事"其实是失败**：只失败一次工具调用然后静默结束 = 失败；模型最终输出为空 ≠ 静默（记失败）；只有显式 `NO_REPLY` 才是静默。
- **判重**：`needs_attention` 在 `wb-review-gate` 已覆盖"署名结果优先于通用告警"，本条独有增量是**结果持久化 + 注入下次提示 + 空输出≠静默**，重叠约 40%。
- **提升层**：工作流（无人值守账本）/ 工具（结果字段）。触发词：五态结果、blocked 持续可见、最近有意义结果、空输出不是静默。

## r1420C-1 · 重启对账三分类：终态结果直接恢复、投递前的定时作业只重试一次、可能已投递/脚本/事件型一律不复演（来源：docs.openclaw.ai `automation/cron-jobs/how-it-works` 9,894 B，2026-12-18 r1420C 实拉；逐串命中 `An empty client process is not evidence that a Gateway run has stopped` / `a recorded terminal result is restored without rerunning the payload or delivery` / `the run becomes interrupted with delivery` / `gets one automatic retry (one-shots too)` / `resumes its recorded session once, with the same run record, authority, and remaining timeout` / `Abrupt crashes get a fresh retry` / `tool effects are not guaranteed exactly once` / `are not replayed` / `Neither increases the failure streak`）

- **★"进程没了"不是"运行停了"**：客户端进程空掉不能证明服务端运行已终止——判断只能看已记录的终态。→ 判据：**拿本地进程当运行状态，是重启后重复执行的根因**。
- **★三分类处理**：① **已记录终态** → 直接恢复结果，**不重跑 payload 也不重投**；② **未记录终态** → 标 interrupted、投递记 `Unknown`；其中"启用 + 未改动 + 时间调度的 agent-turn 作业且尚未投递"**只自动重试一次（一次性作业同样适用）**；③ **可能已投递 / command、script 载荷 / 事件或进程退出型调度** → **一律不复演**，先查历史与收件人再人工决定。
- **★优雅重启的断连运行：原样续跑一次**——同一 run 记录、同一授权、剩余超时；**会话不可用就结束，而不是从头再开**。**崩溃（非优雅）才走全新重试**。
- **★续跑时要先对账再动手，且明说"工具效果不保证恰好一次"**。→ 判据：**幂等要在业务侧补**，别指望调度层给 exactly-once。
- **★这些重试不增加失败连击数**：重启恢复的续跑与"定时作业投递前中断"的自动重试都不算失败一次。→ 判据：重启不该把作业推向自动禁用。
- **判重**：`恢复不重跑` 在 `wb-debug-loop` KB 有过相近表述（调试上下文），本条独有增量是**三分类边界、只重试一次、脚本与事件型不复演、不增连击**，重叠约 40%。
- **提升层**：工作流（重启恢复协议）/ 工具（run 记录的终态字段）。触发词：重启对账、终态直接恢复、只重试一次、脚本不复演、不保证恰好一次。

## r1420C-2 · 把"重复做的同一件事"升格为定时任务：先查重、用人话确认、跑一次可见测试，失败即撤（同来源 9,894 B，SHA 同上；逐串命中 `Most automations should start as work the agent already did` / `so it does not duplicate one` / `It offers promotion only when` / `The confirmation restates the schedule and task in plain words` / `Confirm that sentence, not a cron expression` / `Runs it once with `run` in `force` mode as a visible test in that conversation` / `Removes the job and tells you if the test fails` / `The job is created` / `never fire or explain itself`）

- **★来源是"已经做过的工作"，不是"用户提到要做的事"**：同一件事被要求若干次后再提议定时化——**先有产出样本，再谈排期**。→ 判据：**没跑过的流程不值得排期**，排出来的只是每天准点的失败。
- **★提议前先查重**：先在自动化列表里查有没有同类作业，避免造重复。且只在工具集包含"列表/新增/运行/删除"四项时才提议（否则提议了也执行不了）。
- **★确认用"人话句子"，不用 cron 表达式**："每周工作日 07:00（Europe/Vienna），我把隔夜更新汇总后发到这里"——用户确认这句话，而不是确认 `0 7 * * 1-5`。→ 判据：**让用户确认他能判断的东西**。
- **★三步落地**：创建（投递回原会话）→ 用 `force` 跑一次作为**可见测试** → 测试失败就**删掉作业并告知**。
- **★创建即启用**：禁用的作业会从默认列表里消失、既不触发也不解释自己。→ 判据：**别把"待确认"做成一个看不见的作业**。
- **判重**：`turned into a schedule`、`restates the schedule` 全库 0 命中；`standing orders`（r1420A 语境）讲"常驻授权四要素"，本条讲**从历史行为上升为调度的确认流程**，重叠约 20%。
- **提升层**：工作流 / 可复用Skill。触发词：升格为定时、先查重、人话确认、force 测试、失败即撤、创建即启用。

## r1420C-3 · 排期运行的排队纪律：手动运行排在当前轮之后、绑会话的作业等会话空闲且不占槽、启动时的配置管整轮（同来源 9,894 B，SHA 同上；逐串命中 `A run-now request that targets the requesting conversation starts after that turn ends` / `waits for that conversation to be idle before it starts` / `While waiting it holds no run slot or condition check` / `A started run finishes under the configuration it started with` / `reloads apply to the next run` / `A running automation can remove itself and still finish its final reply`）

- **★"现在就跑"不是插队**：针对当前会话的 run-now **在当前轮结束之后**才开始。→ 判据：**在轮内等它返回必然等不到**；要么等轮末，要么改由调度器产出。
- **★绑会话的作业等空闲，但等待不占槽**：目标 `session:<key>` 的作业要等该会话空闲才启动，**等待期间不占运行槽、也不做条件检查**。→ 判据：等待不计成本，但也不能指望它"顺便帮我检查一下"。
- **★一轮运行只认启动时的配置**：中途 reload 只对下一轮生效。→ 判据：**改配置别指望救正在跑的那一轮**。
- **★作业可以在运行中删掉自己，并仍把最终回复发完**；但被**别的轮次**删除或点了停止就会取消。→ 判据：自我清理是允许的，别人中途掐断才是取消。
- **判重**：`run-now 等`、`重排而非立即` 均 0 命中；与 r975A2-2（重启后槽位补跑取舍）分工：那条管错过槽位，本条管**运行排队与配置生效边界**，重叠约 30%。
- **提升层**：工作流 / 工具。触发词：run-now 排轮末、等会话空闲不占槽、启动配置管整轮、自删仍能回完。

## r1422C-3 · 完成投递的路由回退链：先是"发到哪"，再谈"发没发"（来源：docs.openclaw.ai `help/faq/skills-and-automation`，14,492 B，2026-12-18 r1422C 实拉全文；逐串命中 `Completion-mode subagent delivery prefers a bound thread or conversation route when one exists` / `the result falls back to queued session delivery instead of posting immediately` / `Lowercase, wrapped forms, and trailing tokens remain visible` / `passed to the parent as`）

- **★子代理完成投递按三层路由回退**：① 有绑定的 thread/会话路由就用它；② 完成来源只带渠道时，回退到**发起方会话存下的路由**（`lastChannel`/`lastTo`/`lastAccountId`）；③ 既无绑定路由也无可用存储路由 → 直投可能失败，结果 `falls back to queued session delivery` 而不是当场发。→ 判据：**"没收到"先查路由解析到了哪一层**，再查发送；失效/过期目标同样强制走队列或最终失败。
- **★"不可投递"只认整段大写 `NO_REPLY`**：隔离任务的最终文本 trim 后**整段是 `NO_REPLY`（全大写）**才被判为不可投递，且连队列兜底投递一起抑制；`Lowercase, wrapped forms, and trailing tokens remain visible`。→ 判据：抑制投递的判定要"整段精确匹配"，任何包裹、小写、带尾词都当正文发出去——宁可多发一条，不可静默吞掉。
- **★必需完成的子任务，空输出也是交付物**：`NO_REPLY` 或空输出会以 `(no output)` 上抛父级，让父级可见地处理或重试；已记录的完成事实与来源投递事实会**抑制重复投递**；满足义务的是**最终结果**，不是过期进度。→ 判据：空不等于无；"完成"与"已送达"是两条账。
- **★执行完成 ≠ 投递完成**：完成通知没送到时，用 `/subagents list` → `info` → `log` 顺着查，别重跑任务；网关日志才是投递失败的真凭据。
- **判重**：`lastChannel`、`queued session delivery`、`(no output)` 全库 0 命中；与 r1422B/A 既有 `NO_REPLY` 条（"只有显式 NO_REPLY 才算成功/抑制"）重叠约 35%，本条增量是**大小写与整段匹配口径** + **三层路由回退链** + **队列兜底语义**。
- **提升层**：工作流（投递排障顺序：路由→口径→证据）／可复用 Skill（状态机两账分离）。触发词：完成没收到、路由回退、queued session delivery、(no output)、NO_REPLY 大写、执行完成不等于投递。
## r1425B-3 · 无人值守轮次的交付物就是最终回复：不能是计划或反问，`no_change` 也不等于 `done`

- **★隔离的定时/hook 轮次是无人值守的，最终回复必须是交付物本身**：不是计划、不是反问。→ 判据：在无人值守场景写"我可以继续…？"等于交付为空；要问的问题必须在**建 job 时**问清。
- **★报告型 job 每轮都要出报告，哪怕什么都没变**；只有**有意静默**的检查才返 `NO_REPLY`，并可记 `{"action":"record_result","outcome":"no_change"}`。
- **★例行维护无内容可读时记 `no_change` 而不是 `done`**：`done` 会让它掉进 Control UI 的 **Unread**，被当成"有事要你看"。→ 判据：状态词选错=制造假待办。
- **★机器可判的条件不要烧模型轮次**：能用条件触发或脚本判的，就别开 agent-turn；受信任的定时 job 里**job 自己写的指令优先**（它要问题或计划就按它来），且 agent 可以删掉已不需要的 job。
- **与既有条分工**：A 轮 r1425A-2 讲 scratch 与"抑制投递"，本条讲**交付物形态与状态命名**，重叠约 30%。**提升层**：工作流（定时任务交付契约）/ 可复用 Skill（job 文案模板）。
- 触发词：无人值守契约、最终回复即交付物、不许反问、report 每轮都出、no_change≠done、Unread、条件触发别开模型轮。

## r1451B-2 · 异步委托的交付三件套：产物 + 复现包（代码与数据源）+ 复核过的报告，进出站都要自动检查（来源：arXiv 2612.26727《An Email-Based Marine Data-Science Agent》，2026-12-16 提交，七周试点 18 名用户 / 144 个请求 / 65 个会话，2026-12-19 r1451B 实拉；逐串判重 `2612.26727` 0 · `复现包` 0 · `repro pack` 0 · `复核 agent` 2 处指代码复核角色，非同轴）
- **★入口零安装本身就是设计**：用户只用普通邮件提需求，不用装东西、不用培训——异步、可排队、不占人时间。七周 18 人 144 个请求（65 个会话），答 143 个，中位 **13 分钟**，累计 LLM 成本约 **205 美元**。
- **★每次交付固定三件，缺一件只算"结果"不算"可复核结果"**：①结果文件；②**复现包（repro pack）——代码 + 数据源**；③较大分析后附 PDF 报告，且报告先过**独立复核 agent**。执行在沙箱内。
- **★进出站都要自动检查**：入站请求与出站邮件都过检查，对应数据安全、知识产权、结果正确性三类担忧；这三类不能只靠"人看一眼"。
- **判据**：任何异步/无人值守委托的交付清单写死三件套；复现包必须能让第三方只靠它复跑；报告未经独立复核不得直接出站（复核者与生成者不是同一次会话）。
- **提升层**：工作流（交付契约）/ 可复用 Skill（三件套清单）。触发词：复现包、repro pack、异步委托、复核 agent、进出站检查、沙箱交付。
## r1506C-3 · 扇出等待要按四态分别记：`stillRunning` / `timedOut` 不是失败，`notDispatched` 不是重跑对象（来源：activepieces.com/docs/flows/process-in-batches，8,839 字符，2026-12-21 r1506C 实拉；逐串命中 `Batches run as separate runs, in parallel` / `The step waits for all of them, then continues with a summary` / `Activepieces looks at what the body's steps actually reference and sends exactly those step outputs along with the batch` / `a step inside the batch cannot reference a step belonging to an enclosing loop's current iteration` / `notDispatched` / `batches still running when the wait timed out` / `rejected` / `always 0 for a batch step` / `barrierId`）

- **★等待汇总要分四态，不能只报"成功/失败"**：`succeeded / failed / canceled` 之外还有 `notDispatched`（根本没派出去，通常是并发或配额）、`stillRunning`（等待超时时仍在跑）、`timedOut`（等的是截止时间不是最后一批）；`rejected` 在批量步里恒为 0，只是共享结构里的字段。→ 判据：**超时≠失败、没派出去≠跑了失败**；三者的修法完全不同（加并发 / 延期收结果 / 缩小批），混成一个红叉就只能瞎重跑。
- **★每批是独立 run，上下文只带"被引用到的"上游输出**：系统按 body 里实际引用挑输出随批发送。→ 判据：批内拿不到的东西，先看有没有真的被引用；**"我记得上游有"不算引用**。
- **★外层循环的当前迭代值不能穿进批**：该值作用域属于这一轮迭代，穿不过去；要就把它抬到批之上或先复制成独立步骤。→ 判据：批里出现"某个值总是空"，先查它是不是外层循环的当轮变量。
- **★定位一次扇出只认 `barrierId`**：报障时给出它，管理员才查得到这次 fan-out；批大小还要看实际值（可能比你请求的更大）。→ 判据：日志里存 `barrierId`，别只存业务 id。
- **与 `wb-flow-automation` §r1393A-1（批大小四个天花板）分工**：那条管**批开多大**，本条管**批跑完怎么读结果**，重叠约 20%、独有增量 >75%。→ **提升层**：工作流（结果四态记账）／工具（并发与等待参数）。触发词：process in batches、notDispatched、stillRunning、timedOut、rejected always 0、barrierId、referenced outputs、iteration scope。

## r1507A-3 · 等待原语要有"不可配置掉"的释放地板：策略只能提前不能拖延，每个信号一枚不可猜令牌（来源：activepieces.com/docs/install/architecture/waitpoints.md，9,865 字符，2026-12-21 r1507A 实拉；逐串命中 `Release is an unconditional floor rule: a sealed barrier releases once no signal is still PENDING` / `No configuration can produce a hang` / `policy only ever releases sooner` / `Random and unguessable, so possession of one link never lets you forge another` / `The signals array is present only when total <= 100` / `signalsTruncated` / `AP_MAX_BARRIER_SIGNALS` / `deadLetteredAt` / `the deadline sweep then skips the row, and the run stays paused`）

- **★释放条件是地板规则，不是策略**：密封屏障只要"没有信号还在 PENDING"就释放；`requiredSuccesses`（2-of-3 审批）、`releaseOnFirstFailure`（一票否决）这类策略**只能让它更早释放**，任何配置都造不出挂死。→ 判据：设计汇合/等待先写一条"无论怎么配都会走"的保底出口，再谈加速策略；顺序反了就是把系统交给配置。
- **★一个信号一枚随机不可猜令牌**：信号的 `id` 既是主键也是 resume-link token，"拿到一条链接也推不出另一条"。→ 判据：扇出的每条回执链接都要独立随机签发，**不要用序号或父 id 推导**——可推导即等于可伪造。
- **★摘要要截断，计数不能丢**：`total ≤ 100` 才附 `signals` 明细，超过只传计数并置 `signalsTruncated`；单次等待上限 `AP_MAX_BARRIER_SIGNALS` 默认 10 000。→ 判据：汇总结构分"计数层必在、明细层可截"，别让宽扇出把回执撑爆。
- **★超时不是删除，是死信**：`deadLetteredAt` 置位后，到期扫描直接跳过该行、运行停在暂停态。→ 判据：排查"卡住的等待"先看有没有死信标记，别只看时间——"到期没动"和"到期被跳过"是两种状态。
- **与 §r1506C-3（四态怎么读）分工**：那条管"跑完怎么记账"，本条管**等待原语的设计不变量与令牌粒度**，重叠约 30%、独有增量 >60%。→ **提升层**：工作流（汇合点设计）／工具（waitpoint/barrier 语义）。触发词：floor rule、no configuration can produce a hang、releaseOnFirstFailure、requiredSuccesses、resume-link token、unguessable、signalsTruncated、deadLetteredAt。

## r1507B-3 · 媒体的可压/不可压要分流：动图宁拒不变形，保真要留原字节通道，类型嗅探有明确优先级（来源：docs.openclaw.ai `nodes/images`，7,314 字符，2026-12-21 r1507B 实拉；逐串命中 `Opaque images are recompressed to JPEG (starting at 2048px on the long side); images with transparency stay PNG` / `JPEG/PNG/WebP sources already within budget are sent unchanged` / `GIFs and animated WebP keep their original bytes; oversize animations are rejected, not flattened` / `--force-document` / `MIME detection prefers sniffed magic bytes, then the file extension, then response headers` / `a generic sniffed container (application/octet-stream, zip) never overrides a more specific extension mapping` / `Video: pass-through up to 16MB` / `Documents: anything else, up to 100MB` / `--dry-run`）

- **★压缩前先分类，不能一把梭**：不透明图才重压 JPEG（长边从 2048px 起压），带透明度的留 PNG，预算内的原样发；**动图（GIF/动画 WebP）保留原字节，超限直接拒，不压平**。→ 判据：**"压平"是内容损坏不是优化**；把动画压成单帧等于换了个东西发出去，宁可报错让用户改小。
- **★要有保真通道**：`--force-document` 用文档形态发送以保住原始图像字节、避开渠道二次压缩。→ 判据：图里有细小文字/线条/配色要求时走保真通道，别指望"看着差不多"。
- **★类型嗅探有优先级，通用容器不许覆盖具体扩展名**：magic bytes > 扩展名 > 响应头；`application/octet-stream`、`zip` 这类通用判定**不得**盖掉更具体的映射（XLSX 不能被当成 ZIP）。→ 判据：文件"被当成别的类型"先查嗅探顺序；拿通用容器结果去覆盖具体扩展名，是批量误判的常见根因。
- **★按类型分别设上限，别用一个总数**：视频直通 16MB、文档 100MB、音轨转 Opus/OGG（48kHz 单声道 64kbps，20 分钟封顶）——不同类别的容忍度差一个量级。→ 判据：限流/限体积要按媒体类别给，一个全局上限要么误伤文档要么放过大视频。
- **★发送前先 dry-run 看解析后的载荷**：`--dry-run` 打印解析结果不真发。→ 判据：调试"发出去的图和我想的不一样"先用 dry-run 看最终形态（格式、尺寸、文件名），比反复真发便宜。
- **与 `automation-delivery-contract` §r1506C-3（扇出四态）分工**：那条管"投递结果怎么读"，本条管**载荷在投递前被怎么改造**，重叠约 20%、独有增量 >70%。→ **提升层**：工具（媒体投递参数）／工作流（发图前的分类与保真判断）。触发词：rejected not flattened、transparency stay PNG、force-document、magic bytes > extension > headers、octet-stream never overrides、16MB / 100MB、dry-run。

## r1507C-2 · 定时任务"不跑/没到"的排查阶梯：先分层定位，再认静默失败的五种形状（来源：docs.openclaw.ai `automation/cron-jobs/troubleshooting`，8,581 字符，2026-12-21 r1507C 实拉；逐串命中 `openclaw automations runs --limit 20` / `Deleting or rescheduling a job before its queued run starts skips the old run silently` / `` `cron: queue drain delayed` `` / `a permanent failure, such as refused operator authority, can disable an automation after one run without recording an auto-disable reason` / `may have paused because its creating conversation was removed, archived, or lost its worktree` / `For \`cron\` schedules, verify timezone (\`--tz\`) vs the host timezone` / `` `reason: not-due` `` / `Operator cancellations and restart interruptions show in history but do not count as failures` / `Empty delivery targets are rejected before normalization` / `` `schedule.kind: "at"` cannot have a \`trigger\` ``）

- **★排查顺序固定为"宿主活着→调度开着→任务没被静默禁掉→队列没被堵住→时区/是否到点"**：`status → gateway status → automations status → automations list → automations runs --limit 20 → automations show → logs --follow → doctor`。→ 判据：**"没动静"是所有故障的共同表现**，所以必须分层走；跳层直接改任务会把真正的病灶（宿主/调度开关）留在原地。
- **★静默失败有五种形状，历史里都有痕迹**：①任务在其排队运行开始前被删除或重排 → 旧运行**静默跳过**；②队列排空受阻（`cron: queue drain delayed`，常见于存储写失败）→ 请求仍排队，须先修存储错误；③永久失败（如拒绝操作者权限）可在跑一次后**无原因地禁用**任务；④创建它的会话被删除/归档/工作树丢失 → 任务被暂停，历史里记着那个会话；⑤投递目标为空在归一时就被整单拒绝。→ 判据：**先读历史找"为什么跳过/为什么禁用"，不要靠重跑碰运气**。
- **★"一次性 + 条件"是互斥的**：一次性 `schedule.kind: "at"` 不能带 `trigger`；要条件就用周期型。被拒的请求不会创建任务，改字段再重试，别以为"提交了就有"。→ 判据：**失败在创建期，不在运行期**——看不到任务就是没建上。
- **★取消与重启中断不算失败，但会改任务状态**：操作者取消与重启中断在历史里可见、不计失败；启用且未改的时间型 agent-turn 任务在投递前被中断会**自动重试一次（含一次性）**，其他被中断的一次性任务**保持禁用**，要人工确认历史再继续。→ 判据：**"它自己停了"先看是被中断还是被禁用**，两者恢复动作不同。
- **★时区与"是否到点"是两个独立错因**：`--tz` 与宿主时区不一致是最常见的"按点没跑"；`reason: not-due` 表示你用手动运行带了 `--due` 语义而任务还没到点。→ 判据：对不上时间先比时区，再看 not-due，不要先怀疑调度器坏了。
- **与 §r1507C-3（重启后补齐/重放边界）分工**：本条是**运行前的定位阶梯**，C-3 是**运行被打断后的状态语义**，同源不同面，重叠约 20%。→ **提升层**：工作流（定时任务排障顺序）／可复用 Skill（排障命令阶梯模板）。触发词：不触发、没收到、命令阶梯、automations runs、queue drain delayed、auto-disable、creating conversation、--tz、not-due、one-shot stays disabled。

## r1507C-3 · 重启后是"重排"不是"重放"：终态不重跑、已错过的槽不补、副作用不保证恰好一次（来源：docs.openclaw.ai `automation/cron-jobs/how-it-works`，9,770 字符，2026-12-21 r1507C 实拉；逐串命中 `overdue jobs that need agent execution are rescheduled instead of replayed immediately` / `Cron slots that pass during a successful or skipped scheduled run are not replayed at restart` / `A recorded terminal result is restored without rerunning the payload or delivery` / `gets one automatic retry (one-shots too)` / `resumes its recorded session once, with the same run record, authority, and remaining timeout` / `tool effects are not guaranteed exactly once` / `Possible prior delivery, command/script payloads, and event or process-exit schedules are not replayed` / `Queued manual or event requests whose payload was lost record a skipped outcome` / `retries after 30 seconds, doubling up to five minutes` / `An empty client process is not evidence that a Gateway run has stopped`）

- **★启动时"重排"而不是"立刻补跑"**：过期的、需要 agent 执行的任务被重新排期，启动过程不等命令/脚本的补跑；补跑结果只进运行历史。→ 判据：**重启后别去历史里找"立刻又跑了一遍"**，它按新排期走。
- **★已错过的槽有明确边界，不是全都补**：在一次成功或被跳过的计划运行**期间**错过的 cron 槽不在重启时补；**那次运行结束之后**错过的槽才可补；要彻底不补就设 `skipMissedJobs`。→ 判据：**"少跑了一次"先看漏槽发生在运行中还是运行后**，这决定它是设计如此还是故障。
- **★终态不重跑，中断变 Unknown**：已记录终态的结果在重启后**恢复而不重跑载荷与投递**；否则该次运行变 interrupted，投递记 **Unknown**（不是失败）。→ 判据：**"可能已经发过了"就按 Unknown 处理**，别直接重发，先查历史与接收方。
- **★自动重试只给一类任务，恢复是"同一个 run record"**：启用且未改的时间型 agent-turn 任务在投递前被打断 → 自动重试一次（含一次性）；detached 运行被优雅重启打断 → 按记录的会话**恢复一次**，沿用同一 run record、同一权限、剩余超时；压缩把工作搬到新 transcript 就在新处恢复；记录会话不可用则直接结束，不从头再来。→ 判据：**恢复要沿用原授权与剩余预算**，重开一个新运行等于把权限与超时重置。
- **★崩溃后的重试不保证恰好一次**：突发崩溃给新重试，并要求 agent 先与前序工作对账；**工具副作用不保证 exactly-once**，可能已发生的投递、命令/脚本载荷、事件或进程退出型调度**一律不重放**。→ 判据：**有副作用的步骤自己写幂等键**，别指望调度器去重。
- **★退避与"活性"判断**：执行前被延后的时间任务保留原 occurrence，**30 秒后重试、逐次翻倍到 5 分钟上限**，状态记原因与下次重试，5 次后页面告警，且这份等待跨重启存活；另外——**空的客户端进程不代表 Gateway 里的运行已停止**（运行状态看 job state 与历史）。→ 判据：**别用"进程在不在"判断任务活没活**。
- **与 `ei-reliability` 既有"启动期重排而非重放/回补时间窗边界"分工**：那条给的是原则，本条补**具体阈值（30s→5min、5 次告警）**、**同 run record 恢复**、**崩溃不等幂**、**不重放清单**，重叠约 45%、独有增量 >55%。→ **提升层**：工作流（重启/崩溃后的恢复判断）／工具（退避参数与 skipMissedJobs）。触发词：rescheduled not replayed、skipMissedJobs、terminal result restored、delivery Unknown、remaining timeout、not guaranteed exactly once、30 seconds doubling to five minutes、empty client process。

## r1508B-1 · 拿到句柄不等于保住进程：普通 yield 随宿主一起死，只有显式 durable 才活过重启（来源：docs.openclaw.ai `gateway/background-process.md`，41,063 字符，2026-12-21 r1508B 实拉；逐串命中 `Returning a session ID does not stop the timeout` / `yieldMs runs inherit tools.exec.timeoutSeconds as their kill deadline` / `A smaller timeoutSeconds returns the handle earlier and keeps that deadline` / `Ordinary background processes, including every yielded command, end with the Gateway, and their handles are not restored` / `One session can run at most 16 services and the Gateway at most 64` / `OpenClaw never stops an older process to make room` / `These leftover processes do not count toward the service limit` / `Their later output is discarded, so redirect it to a file to keep it` / `process remove hides the record immediately, so use kill then poll`；全库 `yieldMs` 0 · `awaitResults` 0）

- **★返回句柄 ≠ 解除超时**：`yieldMs` 到期只是把调用变成 `status: "running"` + `sessionId`，那条命令仍继承 `tools.exec.timeoutSeconds` 作为**杀灭截止**；`timeoutSeconds` 填小只是"更早拿到句柄、截止照旧"，填大才延长，`0` 才取消。→ 判据：**"我看到它还在跑"不是"它不会被杀"**；长任务要活，靠的是 durable 而不是句柄。
- **★"后台"分两档，只有一档能活过重启**：普通 yield 的命令与所有非 durable 后台进程**随 Gateway 一起结束、句柄不恢复**；只有 `background: true` 在 Linux/macOS 上是 durable（systemd user unit / launchd 瞬态任务），能跨重启。→ 判据：无人在旁边等、且可能超过两分钟的任务一律显式 durable；拿 yield 当"后台服务"是最常见的误判。
- **★配额到顶就失败，绝不清旧腾位**：一个会话最多 16 个 background 服务、Gateway 最多 64；满了新的 `background: true` 直接失败，**从不为了腾位置杀掉旧进程**。→ 判据：长跑服务要自己管生命周期（`process list` 看、`process kill` 收），别指望系统帮你回收。
- **★命令"自己留下"的进程不计配额、但会被静默收割**：`cmd &`、`nohup`、`setsid`、`disown` 或自 fork 的守护进程会各成一个后台会话，**不计入服务上限**，但在会话重置/删除/归档、子代理结束、Gateway 停止时被清掉，**后续输出直接丢弃**。→ 判据：要留证据必须重定向到文件；"它 fork 出去了"不代表它活着。
- **★Stop 管请求、不管服务；`process remove` 不是核实手段**：Stop 会取消该请求内的命令并等清理，但 `background: true` 服务照跑；`remove` 只是立刻隐藏记录，核实存活要用 `kill` 后 `poll`/`log`；无法确认已停的进程会继续被追踪并如实报告。→ 判据：**"列表里没了" ≠ "进程没了"**。
- **与 §r1507A-3（等待释放地板）、§r1507C-3（重启重排不重放）分工**：那两条管等待原语与定时任务重启语义，本条管**进程句柄与宿主生命周期的绑定**。→ **提升层**：工作流（长任务托管）/ 工具（exec 超时与 durable 语义）。触发词：yieldMs、awaitResults、session id does not stop timeout、durable process、16/64 配额、never stops an older process、leftover processes、output discarded、process remove。

## r1508C-1 · 分支执行顺序由画布位置决定：布局即语义，改布局等于改行为（来源：docs.n8n.io `build/flow-logic/understand-execution-order.md`，2,155 字符，2026-12-21 r1508C 实拉；逐串命中 `n8n executes the first node of each branch, then the second node of each branch, and so on` / `executes each branch in turn, completing one branch before starting another` / `n8n orders the branches based on their position on the canvas` / `from topmost to bottommost. If two branches are at the same height, the leftmost branch executes first` / `You can change the execution order in your workflow settings`；全库 `execution order` 0 · `画布位置` 0）

- **★两套执行模型按"创建时间"分叉，不是按配置**：n8n 1.0 之前创建的工作流是**按层交错**（先跑每条分支的第一个节点，再跑第二条）；1.0 起创建的是**逐分支串行**（一条分支跑完再跑下一条）。→ 判据：同一个画布在两条工作流里可能跑出不同顺序，接手别人的流程时先确认它是哪个版本建的，别照画面推断。
- **★顺序的判据是画布坐标，不是连线也不-是数据依赖**：`based on their position on the canvas`，从上到下；同高则**最左的先跑**。→ 判据：**拖一下节点就是改行为**——两个分支都写同一个资源（同一行表格、同一个文件、同一个 API 计数）时，先后由布局决定；想固定顺序就把节点摆到确定位置或显式做串行依赖。
- **★顺序可显式改，别靠摆位碰运气**：工作流设置里能改执行顺序。→ 判据：有竞态疑虑的流程，把顺序改成显式配置并写进交付说明，而不是"我记得当时摆在上边"。
- **接手/交付时的自检**：①这条流程是 1.0 前还是后建的？②两条分支会写同一个东西吗？③顺序是摆位决定的还是设置里定死的？三问任一答不上，就别声称"顺序无关"。
- **与 §r1508B-1（句柄不保活）分工**：那条管进程活多久，本条管**同一次执行内哪条分支先动**。→ **提升层**：工作流（分支顺序与竞态规避）/ 可复用 Skill（接手流程的三问自检）。触发词：execution order、canvas position、branch order、complete one branch before starting another、topmost to bottommost、leftmost first。

## r1510A-1 · 富输出的三条通道各管一件事：结构化字段管附件、`[[...]]` 管呈现提示、`[embed]` 只管 Web 渲染（来源：docs.openclaw.ai `reference/rich-output-protocol`，7,215 字符，2026-12-21 r1510A 实拉；逐串命中 `Structured `mediaUrl` / `mediaUrls` fields for attachment delivery` / `Structured media fields and `[[...]]` tags are delivery metadata. `[embed ...]` is the separate web-only rich-render path; it is not a media alias` / `Tools, plugins, browser output, message actions, and streaming block payloads must use structured attachment fields, not text commands` / `put `MEDIA:` and the file reference on their own line` / `These remain ordinary text and do not attach media`）

- **★三通道分工**：结构化 `mediaUrl`/`mediaUrls`＝附件交付；`[[audio_as_voice]]`、`[[reply_to_current]]`/`[[reply_to:<id>]]`＝呈现与回复元数据；`[embed ref|url=... /]`＝仅 Control UI 的富渲染。**`[embed]` 不是媒体别名**，`[view ...]` 自 2026.4.11 起对**新输出无效**；只有 URL 型 embed 能渲染，块级内联 HTML 写法不渲染，Web UI 会把 shortcode 从可见文本里剥掉再内联渲染。
- **★`MEDIA:` 行的三条硬规则**：必须**独占一行**（整行可加粗/斜体/包反引号，仍算合法）；**行首前面还有文字就退化为普通文本**（`Here is your image: MEDIA:/path` 不挂附件）；路径/URL 里带标点用**双引号**包住（`MEDIA:"https://…?token=ends,"`），标点仍属于引用。
- **★远程附件只收公开 https**：`http:`、loopback、link-local、私网、内部主机名一律拒绝；本地附件收绝对路径、工作区相对路径、`~/`，但仍过读取策略与媒体类型检查；跨执行主机的文件必须先以托管附件形式送达。**`text` 返回里塞附件不是通道**：工具/插件/流式块必须走结构化字段（`{ "text": "...", "mediaUrl": "/workspace/image.png" }`、`message(action=send)` 用 `media`/`attachments[]`）。
- 判据：交付媒体先问"这是附件、是提示、还是 Web 卡片"，再选通道；**绝不用一句 Markdown 图片语法冒充附件**（普通 `![alt](url)` 默认仍是文本，只有渠道出站适配器显式 opt-in 才转媒体）。WebChat 允许从**已提交的 commentary** 里挂媒体，但那是兼容路径、绑定具体已提交消息与当前 run，不扩大文件读取权限。
- **提升层**：工具（交付通道选择）／工作流（附件失败排查顺序：先看是不是独占行→再看是否公开 https→再看策略）。触发词：富输出、rich output、mediaUrl、MEDIA 行、embed、reply_to、audio_as_voice、附件交付失败。

## r1510A-2 · 长消息切块要"先转 IR 再按渲染后尺寸切"：按源字符切会在渠道转义后爆上限、把格式切断（来源：docs.openclaw.ai `concepts/markdown-formatting`，9,993 字符，2026-12-21 r1510A 实拉；逐串命中 `OpenClaw converts outbound Markdown into a shared intermediate representation (IR) before rendering channel-specific output` / `Offsets are UTF-16 code units so Signal style ranges align with its API directly` / `The rendered-size chunker measures each candidate after channel escaping and link rewriting, and returns the accepted source slice together with its rendered payload` / `style and link spans are sliced with the text` / `Prefixes are added while rendering, so they count toward each channel's message limit without changing IR span offsets` / `Fenced code contents keep their literal lines rather than receiving quote markers`）

- **★三段流水线**：Markdown → IR（纯文本＋样式跨度＋链接跨度）→ 按渠道 marker 表渲染。IR 的偏移单位是 **UTF-16 code unit**（Signal 的 style range 直接用）；表格只有在渠道 opt-in table mode 时才解析。
- **★切块量的是"渲染后"而不是"源文本"**：候选块先做渠道转义与链接重写，再按渲染尺寸判断，返回的是"被接受的源切片 + 它渲染出的 payload"。这样一条长消息在 Slack `<url|label>`、Telegram HTML 之后仍然合规；切块时**样式与链接跨度随文本一起切片**，不会在跨度中间断开。
- **★引用块前缀在渲染期加**：`>` + 空格逐行加，**计入渠道上限但不改 IR 偏移**；续到后续块的行也要加；**围栏代码块内的行不加引用符**，保留字面行。判据：算长度必须在加完前缀之后算，否则每块都超一点。
- **★别自己拼 HTML 当渠道通用格式**：原始内联 HTML 词素按原字节保留、属性值里的 Markdown 标记不解析，HTML 块解析默认关闭（容器里的 Markdown 仍生效）。输出端要的是"IR → 渠道 native markup"，不是"一份 HTML 打天下"。
- **提升层**：工具（跨渠道排版）／可复用 Skill（长文分段模板）。触发词：Markdown IR、切块、chunk、UTF-16 偏移、rendered-size、引用前缀、渠道渲染、消息超限。
## r1512B-3 · 定时任务"没跑/没送到"按四层签名定位，并把"安静成功"与"投递失败"分开（来源：docs.openclaw.ai `gateway/troubleshooting/channel-delivery-and-tools.md`，8,552 字符，2026-12-21 r1512B 实拉；逐串命中 `scheduler disabled; jobs will not run` / `successful quiet result is also distinct from a delivery failure` / `no longer skips execution` / `NODE_BACKGROUND_UNAVAILABLE` / `allowlist miss`）
- **★第一层先看调度器本身开没开**：`scheduler disabled; jobs will not run automatically` = 调度器被关，任务列表再正常也不会跑；`migration is incomplete; run ... --fix` = 迁移没走完；`timer tick failed` 要连运行时/存储错误一起看——这三种都不是"任务配置错了"。
- **★第二层看"被策略挡住"**：`activeHours` 窗口、`idleOnly`、`skipIfScratchEmpty` 都会让任务看着该跑却没跑；**空 scratch 指显式只含空行/注释/标题/围栏/空清单项的清单，scratch 缺失并不跳过**——"配置了跳过却没跳"多半是 scratch 根本不存在。
- **★第三层看投递路由，"安静的成功"不是失败**：任务成功但按 `directPolicy: "block"` 之类主动不出声，与"投递失败"是两件事，报障时要分别记；反过来，**缺少 owner 私聊不再等于跳过执行**——现在会照常执行并记下"该路由不可达"，所以"没收到"可能是"跑了但没路可走"。
- **★第四层看节点/工具的四类签名**：`NODE_BACKGROUND_UNAVAILABLE` = 节点 App 必须在前台；`*_PERMISSION_REQUIRED` = 缺系统权限；`SYSTEM_RUN_DENIED: approval required` = 等人工审批；`SYSTEM_RUN_DENIED: allowlist miss` = 命令不在白名单。四类修法完全不同，别一律当"网络问题"。
- **★"桌面还在关闭中"不等于"桌面可用"**：`Computer close still pending` 表示上一轮的执行器还没确认关闭，下一条消息可能要等本轮结算完才能跑，但这不代表桌面已经能接新的操作——它的提供方还持有这次关闭。
- **提升层**：工作流（四层定位顺序）／工具（错误签名对照）。触发词：定时没跑、没收到、scheduler disabled、delivery unknown、quiet、allowlist miss、NODE_BACKGROUND。

## r1542B-2 · 长任务结算：进度不延长时限、静默不等于完成、存不下也要把答案交出来（来源：docs.openclaw.ai `plugins/codex-harness/timeouts`，4,816 B，2026-12-23 实拉）
- **★进度不续命、静默不算结束**：单轮默认 48 小时（`0` 为无限），"有进展"**不延长**上限，无限轮只在完成/失败/Stop 时结束；`/btw` 侧问 10 分钟、控制请求 60 秒；工具超时只给执行体一个错误、轮次继续。→ 判据：长任务按"步骤预算"排，别指望"一直在动就不会被砍"；判完成只看交付物，别把"没报错"当结束。
- **★存不下也要先给答案，否则按超时算**：结束若 2 分钟内没存完但最终答案完整 ⇒ 仍算交付成功；**答案不完整才记超时**。Stop 无法确认已停时先查原状态、再重做有副作用的工具（与 r1542A-1 同一纪律落在结算层）；重试默认一次，且仅限本地 stdio 且什么都没发出、什么都没改。
- **判重与提升层**：`progress doesn't extend`、"静默≠完成"、"答案完整即成功" 全库 0 命中；与 r1540A-1（重试可重试性分界）分工：那条管**要不要重试**，本条管**超时与结算怎么算成功**。→ 工作流（时限与结算判据）／可复用 Skill（交付判据：答案完整 > 落盘完整）。

## §r1566C-1 · 定时任务能力面创建时冻结，运行取"快照 ∩ 现行策略"的更窄者；无人值守须创建时与运行时都免审批（全文见 `references/knowledge-base.md` §r1566C-1，本行仅留路由）
- 要点：**权限快照是天花板、策略只能下压**；**需要审批的动作直接拒绝而非挂起**；**访问丢失要停手并报恢复方式**；**toolsAllow 带不过去就拒绝创建并点名**。提升层：工作流／可复用 Skill。
## §r1574C-2 · 追加型输出必须锚在"它所属的那一轮"，回复锚点只认原生消息 ID（来源：docs.openclaw.ai `releases/2026.11.8`，7,687 词，2026-12-24 r1574C 一手实拉；逐串命中 `anchoring streamed output to its original run interval` / `accepting only native om_ message IDs as reply anchors while keeping topic-root routing intact`；全文见 `references/knowledge-base.md` §r1574C-2，本行仅留路由）
- 要点：① 流式/晚到的评述按**原始 run interval** 落位，不按到达顺序追加，否则老内容会插到之后的新输入后面；② 回复锚点必须是**原生消息 ID**（合成后台任务 ID 会发失败或串房间），且不能破坏话题根路由；③ 判据："这段输出来自哪一轮、该落在哪一段"——答不出就先记归属再渲染。**判词与 r1396C-2 分工**：那条管重试是否幂等，本条管**落位与锚点的归属**，重叠约 20%。**提升层**：工具（锚点校验）／工作流（跨轮消息归属）。触发词：run interval、锚点归属、合成 ID、话题根路由。

## §r1575C-4 · 取消后的重试必须报"已取消"，重放前先查保留的待处理状态（全文见 `references/knowledge-base.md` §r1575C-4，本行仅留路由）

- 要点（来源：docs.openclaw.ai `releases/2026.11.12`，4,413 词，2026-12-24 r1575C 一手实拉；逐串命中 `Fixes retries of a cancelled queued chat message falsely reporting delivery success instead of returning a cancellation error` / `OpenClaw now checks the retained pending-input state before replaying a cached response and requires a new message ID to send again`）：被取消的排队消息重试时**必须返回取消错误，不许报投递成功**；重放缓存响应前先查**保留的待处理输入状态**，且要**新的 message ID** 才能再发。判据：投递成功的前提是"这条消息真的被发出去了"，缓存命中不等于送达；同一 ID 的重放只能算恢复，不能算新发送。**提升层：工作流（投递确认）／可复用 Skill（消息重试判据）**。
## §r1577C-2 · 自动装上的东西缺配置时应当"装好但停用"，且修复只对新装生效（全文见 `references/knowledge-base.md` §r1577C-2，本行仅留路由）

- 要点（来源：docs.openclaw.ai `releases/2026.12.14`，313,330 B / 2,877 词，2026-12-24 r1577C 一手实拉；逐串命中 `Keeps newly auto-installed plugins disabled when required settings are missing so the Gateway can restart` / `This change does not repair existing installations or invalid settings`）：自动安装若默认启用，缺配置会让宿主起不来——**默认态必须是停用，配置齐全后再显式启用**。判据——**① 自动化的默认值是"装上但不生效"**；**② 启用是一个显式动作，且要在配置之后**；**③ 修复不回溯**：新策略只保护新装，存量安装与非法配置仍需人工处理，别以为升级就全修好了。**提升层：工作流（自动化默认态）／工具（安装-配置-启用三段式）**。

## r1578C-1 · 部分确认的投递：重发前先对账「哪些已到」，已确认的分片不再重发（全文见 `references/knowledge-base.md` §r1578C-1，本行仅留路由）

## r1580C-3 只给“读已安装技能”权限就够跑技能，不必开通用文件访问

- 见 references/knowledge-base.md §r1580C-3（按技能包授权而非按目录；禁用技能在读取层不可用）。
 · 投递目的地只许单一权威主体改写：非 owner 的私信不得改变保存的目标（来源：同上，逐串命中 `Keeps the saved reminder destination when someone other than the single configured Slack owner sends a direct message` / `An incorrect destination also stays saved until the owner sends a new direct message` / `Allowing everyone disables this protection`）

- **★“谁来改路由”比“路由对不对”更要紧**：提醒/报告的保存目的地（哪个 DM、哪个频道）只允许**配置里的那一个 owner** 改写；其他任何人给机器人发私信，**都不能把它改成自己的会话**——否则任何人都能把通知流引到自己手上（信息外泄 + 原接收者静默失联）。
- **★错误目的地也不自动纠正**：目的地一旦错了，仍保持保存，直到 owner 再次发私信为止。→ 判据：宁可继续发错，也不要被第三方“顺手修正”；发现错误应由 owner 显式改。
- **★“允许所有人”是开关，不是默认**：一旦配置成 everyone，这层保护整体失效——所以它必须是一个显式、可审计的策略位，不能隐含在“谁先发消息谁被采纳”的实现里。
- 通用化到 agent 场景：任何“从最近一次交互推断目标”的设计（报告发给谁、审批发给谁、会话绑哪个项目），都要有一个**权威主体**，其余输入只能读不能改。
- **提升层：工作流（投递路由的权威归属）／工具（目的地写入权限）**。触发词：提醒目的地、owner、DM、路由改写、投递目标、策略开关。
## r1582A-4 · 能力降级要写成矩阵：哪类消息能降、牺牲什么、哪类必须失败（来源：docs.openclaw.ai/releases/2026.12.17.md（同上）；逐串命中 `Routes Slack DMs with a custom name or icon to the app conversation so replies reach the agent instead of Slackbot` / `If Slack denies permission to open that conversation, unqueued text or block messages outside threads can still go directly to the recipient without the custom name or icon` / `The fallback keeps the sending account but does not guarantee delivery to the app conversation` / `Queued messages, thread replies and file uploads require the conversation` / `Other lookup errors stop the send` / [#208127]；全文见 `references/knowledge-base.md` §r1582A-4，本行仅留路由）
## r1584B-4 · 通知发送前要回源复核：已答、已取消、已替换、已过期的，一律不发（来源：docs.openclaw.ai/releases/2026.12.13（Messaging 段，已答/已取消/已替换/已过期的告警不再发条）；逐串命中 `Stops browser and linked chat alerts`／`answered, canceled, replaced or expired before the Gateway sent the alert`；全文见 references/knowledge-base.md §r1584B-4，本行仅留路由）
## r1585B-4 · 投递回执不得开新会话：回执是状态更新，不是新消息源（来源：docs.openclaw.ai/releases/2026.12.14.md（38,366 B / 3,227 词，2026-12-24 r1585B 实拉），Messaging 段；逐串命中 `SMS delivery receipts incorrectly showing the recipient’s phone number as a new message thread`；全文见 references/knowledge-base.md §r1585B-4，本行仅留路由）
- **r1586B-2** 暂停/恢复必须重算时间语义：静默期不得算成“迟到”（来源：openclaw releases 2026.12.14 §Automations and Scheduling（PR #224110）；逐串命中 `Fixes one-time reminders going undelivered because quiet hours counted as lateness when you resumed them and cleared their active hours` / `counted as lateness when you resumed them`）→ 全文见 references/knowledge-base.md §r1586B-2；本行仅留路由。
- **r1586C-2** 告警的“已送达”不能等历史落盘：通道确认慢防重复、保存卡住仍标 delivered（来源：openclaw releases 2026.12.11 §Automations and Scheduling（PR #213064）；逐串命中 `Prevents duplicate in-app alerts when a channel takes too long to confirm a cron failure notification` / `keeps confirmed alerts marked delivered if saving chat history stalls`）→ 全文见 references/knowledge-base.md §r1586C-2；本行仅留路由。
- **r1587C-2** 切换投递通道要清掉旧目的地——切到 webhook 先填 URL，切回聊天要重选收件人（来源：openclaw releases 2026.12.19 §Automations and Scheduling；逐串命中 `Clears the old destination when you switch an automation to or from webhook delivery` / `Enter a webhook URL before saving` / `When you switch back to chat, choose a recipient`）→ 全文见 references/knowledge-base.md §r1587C-2；本行仅留路由。
- **r1587C-7** 环境不满足任务要求就报原因，不许换到更宽松的环境里跑（来源：openclaw releases 2026.12.19 §Automations and Scheduling；逐串命中 `Stops the Agents API from running scheduled commands in its own environment when the job requires the Gateway` / `If the Agents API can’t enforce a job’s tool limits, the error now tells you to choose an authorized alternative that can keep those limits`）→ 全文见 references/knowledge-base.md §r1587C-7；本行仅留路由。
- **r1590C-2** 迟到超过 3 小时的定时结果：入历史但不播报到聊天，Run now 例外照发（来源：openclaw releases 2026.12.8 §Automations and Scheduling；逐串命中 `Fixes automatic main-session cron reminders still announcing stale results to chat when a Gateway restart delays them past the existing three-hour delivery limit.` / `Results still save in conversation history with the late-delivery reason, and Run now continues to deliver immediately.`）→ 全文见 `references/knowledge-base.md` §r1590C-2；本行仅留路由。
- **r1591A-5** 静默完成的子任务别误发「无法投递」；真未投递的提醒就说「已存入下一轮」，别要求用户回复（来源：openclaw releases 2026.12.8 §Other Bug Fixes；逐串命中 `Fixes silent child completions triggering a false "could not be delivered" warning in the parent chat, and updates genuine undelivered follow-up notices to explain that status was saved for the next turn instead of asking for an unnecessary reply.`）→ 全文见 `references/knowledge-base.md` §r1591A-5；本行仅留路由。
- **r1591C-6** 定时触发器的条件检查要以「已批准的工具」跑：创建它的对话回合结束，不收回这份工具权限（来源：openclaw releases 2026.12.20 §Automations and Scheduling；逐串命中 `Fixes scheduled triggers that could no longer check their conditions with approved tools after the chat turn that created them ended.`）→ 全文见 `references/knowledge-base.md` §r1591C-6；本行仅留路由。
- **r1592A-4** 以确认的成功为准：原始回复被确认成功即清掉旧的「未发送/重发」，哪怕离线重试失败过；确认失败才恢复重发入口（来源：openclaw releases 2026.12.15 §Native Apps（PR #219270 / #219160）；逐串命中 `clears “Reply not sent” and “Send again” when it confirms your original reply succeeded / even if an offline retry failed / confirms the reply failed`）→ 全文见 `references/knowledge-base.md` §r1592A-4；本行仅留路由。
- **r1592C-1** 排队输入是否被取消要看回执（inputRunIds）；查不到回执不等于可以安全重试（来源：openclaw releases 2026.12.12 §Plugins and Integrations（PR #217394）；逐串命中 `Pass `inputRunIds` to `getSessionMessages` to check receipts / A missing receipt doesn’t mean it’s safe to retry`）→ 全文见 `references/knowledge-base.md` §r1592C-1；本行仅留路由。
- **r1593A-4** 停止不丢未发送的跟进与引用；重试只释放选中的那一条（来源：openclaw releases 2026.12.15 §Web UI（PR #220094 / #222599）；逐串命中 `Choosing Stop from the slash menu while a reply streams now keeps your unsent follow-up and any quoted reply / Stop now keeps unsent follow-ups paused while chat settings or history load, and Retry releases only the message you choose`）→ 全文见 `references/knowledge-base.md` §r1593A-4；本行仅留路由。
- **r1593C-2** 反复重启对每个投递前中断的合格 run 最多补一次；补跑再断：一次性结束、重复等下一槽（来源：openclaw releases 2026.12.15 §Automations and Scheduling（PR #217118）；逐串命中 `Repeated Gateway restarts trigger at most one replacement for each eligible scheduled agent run interrupted before delivery / If another restart interrupts the replacement, a one-time job ends and a recurring job waits for its next regular slot / A replacement cannot undo actions the interrupted run already took`）→ 全文见 `references/knowledge-base.md` §r1593C-2；本行仅留路由。
- **r1593C-3** CLI 未收到任何输入前失败：未读 webhook 通知留给下一次合格 run；可能已被他人看到的跳过（来源：openclaw releases 2026.12.15 §Automations and Scheduling（PR #218615 / #222280）；逐串命中 `Recurring automations keep unread webhook notices for the next eligible run if the CLI fails to start or refuses input before receiving any of it / OpenClaw skips notices a plugin or another recipient may already have seen`）→ 全文见 `references/knowledge-base.md` §r1593C-3；本行仅留路由。
- **r1594A-1** 计划内更新重启给在飞工作最多 60 秒收尾，完成清理不阻塞重启（来源：openclaw releases 2026.12.15 §Updates and Maintenance（PR #222403）；逐串命中 `give active work up to 60 seconds to finish / Completed cleanup no longer blocks the restart / restart record`）→ 全文见 `references/knowledge-base.md` §r1594A-1；本行仅留路由。
- **r1594C-3** 拒绝并提替代方案 = 新提案，必须重新确认；批准要说 Yes 或可识别批准词（来源：openclaw releases 2026.12.15 §Security and Privacy（PR #214798）；逐串命中 `If you decline and suggest a replacement, the new proposal needs its own confirmation / choose Yes or use a recognized approval phrase`）→ 全文见 `references/knowledge-base.md` §r1594C-3；本行仅留路由。
- **r1595A-1** 保存成功≠已开始生效：报告「已保存但没能开始应用」，别让人等到超时（来源：openclaw releases 2026.12.12 §Updates and Maintenance（PR #219874）；逐串命中 `saved a configuration change but couldn’t start applying it / instead of leaving you waiting for a timeout`）→ 全文见 `references/knowledge-base.md` §r1595A-1；本行仅留路由。
- **r1595B-4** 身份被移除/重分配后，其保存的任务不再继承别人权限；永久失权停排、临时查询失败仍可重试（来源：openclaw releases 2026.12.12 §Automations and Scheduling（PR #216361 / #219154）；逐串命中 `if their linked identity is removed or reassigned. The jobs no longer inherit someone else’s permissions / stop scheduling attempts when the requester permanently loses access / Temporary lookup failures can still retry`）→ 全文见 `references/knowledge-base.md` §r1595B-4；本行仅留路由。
- **r1596B-1** 超时/取消清理后一分钟还没停且效果未知：警告并跳过重试，下次调度可能重叠，重跑前先查改动（来源：openclaw releases 2026.12.18 §Automations and Scheduling（PR #226926）；逐串命中 `still hasn’t stopped a minute after timeout or cancellation cleanup and its effects are unknown / warns you and skips the retry / The next scheduled run can overlap unfinished work`）→ 全文见 `references/knowledge-base.md` §r1596B-1；本行仅留路由。
- **r1596B-2** 中断恢复前核对任务定义：内容被改过（哪怕又改回）不续跑旧工作；仅改名仍允许恢复（来源：openclaw releases 2026.12.18 §Automations and Scheduling（PR #228717）；逐串命中 `resuming outdated work after you change what it does, even if you undo the edit / Renaming alone still allows recovery`）→ 全文见 `references/knowledge-base.md` §r1596B-2；本行仅留路由。
- **r1597B-3** 收消息失败后队列只再保序 1.5 秒：不重试失败那条，到点没排上的会丢（来源：openclaw releases 2026.12.17 §Messaging（PR #227974）；逐串命中 `Keeps processing queued Signal messages in order for up to 1.5 seconds after a receive failure in container mode. OpenClaw doesn’t retry the failed message, and messages still waiting at the deadline can be lost.`）→ 全文见 `references/knowledge-base.md` §r1597B-3；本行仅留路由。
- **r1598C-5** 通知的替换版本超目标队列上限时保留原通知；wake 与 passive 通知各限 20 条，腾出空间再重试替换（来源：openclaw releases 2026.12.16 §Other Bug Fixes（PR #226602）；逐串命中 `Keeps the original session notice when its replacement would exceed the destination queue’s limit / Wake events and passive notices each have a separate limit of 20`）→ 全文见 `references/knowledge-base.md` §r1598C-5；本行仅留路由。
- **r1599C-3** 重开被压缩的持久任务要配回原截止时间；读得到历史却匹配不到就停，绝不借用别的任务的 deadline（来源：openclaw releases 2026.12.12 §Models and Providers（PR #218793）；逐串命中 `Restores the original deadline alongside time reminders when you reopen a compacted Persistent task using OpenAI Responses directly.` / `If OpenClaw can read the history but cannot match the deadline, it stops rather than using another task’s deadline.`）→ 全文见 `references/knowledge-base.md` §r1599C-3；本行仅留路由。
- **r1611B-3** 长 webhook 三段式：按分隔段截断（split 后累计到 limit，不硬切）、总览压轴（overview_position:last）、dry-run 抹掉 URL 查询串与 Slack/Discord 令牌路径（来源：Thysrael/Horizon docs/configuration.md，2026-12-25 r1611-B 经 GitHub MCP 实拉；逐串命中 `summary?limit=3000&split=---` / `overview_position` / `redact token-bearing Discord and Slack webhook paths`）→ 全文见 references/knowledge-base.md §r1611B-3；本行仅留路由。
