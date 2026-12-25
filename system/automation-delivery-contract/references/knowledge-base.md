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

## r1397C-4 · 事件投递 spool 与自指抑制（来源：docs.n8n.io Stream logs，1,281,351 B）
- 事件先落本地日志再转发；文件跨重启存续，可重发未投递事件。
- 多 worker 共享卷：绝不共写同一事件日志文件（并发 append 交错损坏）。
- 恢复解析行数封顶（防损坏文件吃内存）。
- 策略拦住解密日志目的地自身凭据时，该事件不往外发（防递归），服务端日志仍记。
- 带 package 的两组审计事件互不相关，订阅按事件名精确枚举。

## r1398C-2 · 队列的项目隔离与 Redis 持久性（Activepieces）

- 排队两因：项目并发额度 / worker 全忙；排队不丢，有位置即开始。
- `AP_PROJECT_RATE_LIMITER_ENABLED=false` 默认：全项目共享 worker；开启后默认每项目 5 并发。→ 默认状态下"吵闹邻居"可饿死其他项目。
- 子流运行计入项目并发，优先级 Normal。
- `Redis ... Required`，`If Redis loses its data, runs that were waiting stay in Queued and never start`——队列寿命＝Redis 持久性。
- 只有 queued / paused 可取消，运行中不能撤。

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

## r1407B-1 · 跨渠道前缀两套语法：provider 前缀与渠道自有目标语法不能混用（2026-12-17 r1407B 实拉 `automation/cron-jobs/delivery.md` 45,742 B）

- **★两套前缀**：provider 前缀（`telegram:123`）只有插件广告过才作选择器；`channel:<id>`/`user:<id>`/`imessage:<handle>`/`sms:<number>` 是渠道自有目标语法，不参与选渠道。显式 `channel` 时 `to` 前缀必须同源，`channel:"whatsapp"` + `to:"telegram:123"` 直接拒绝；推断出的裸 ID/别名不是目的地，且不回退到第一个白名单收件人。
## r1407B-2 · 状态只在"成功 + 必需投递确认"后落盘，否则下轮拿旧 state 重判同一变化（2026-12-17 r1407B 实拉 `automation/cron-jobs/payloads.md` 56,503 B）

- **★状态只在"成功 + 必需投递确认"后落盘**：投递失败或无法确认 → 保留上一份 state，下轮拿旧 `trigger.state` 重判同一变化。脚本应只读、动作放 payload、state 更新幂等；脚本 payload 与条件门共用唯一 state 槽（16 KB）；三套预算分开：条件门 30 s/5 次，脚本默认 300 s/50 次（上限 900 s/200 次），作业 `timeoutSeconds` 在外层。
- **判重**：`provider selector`、`previous state is kept`、`persisted only after a successful run` 全库 0 命中；与 r1404A-1（去重凭证）分工：本条管**寻址语法**与**状态落盘前置条件**。
- **提升层**：工具／工作流／模型（重复触发的幂等推理）。

## r1409A-2 · 表格与折叠块按渠道选形态（2026-12-17 r1409A 实拉 `concepts/markdown-formatting.md` 9,993 B）

- **★表格四模式**：`code`（ASCII 表进代码块，通用兜底）／`bullets`（每行 `label: value`）／`block`（原生表，不支持退 `code`）／`off`（原样透传）。默认：Matrix `block`、Mattermost `off`、Signal/WhatsApp `bullets`、Telegram `block`（无 rich messages 时实为 `code`）、其余 `code`。
- **★判据**：飞书群/微信/SMS 这类不渲染富文本的渠道，三列以上表格用 `bullets` 或 `code`；两列以内用 `label: value` 一行一条。
- **★折叠块不支持就展平**：`<details>` 仅 Control UI 与开启 rich messages 的 Telegram 原生折叠，其他渠道展平成"加粗摘要＋可见正文"，内容不丢——所以别把关键结论塞进折叠块。`||spoiler||` 仅 Signal/Telegram 生效，其余渠道原样露出。
- **提升层**：工具（渠道渲染矩阵）／模型（按渠道改写形态）。

## r1409A-3 · 分块在 IR 上切：样式不跨块、前缀不断句、代码块整块（2026-12-17 r1409A 实拉同上页）

- **★流水线**：Markdown → IR（纯文本＋样式/链接 span）→ 渠道渲染；分块作用在 IR 上，**内联样式永不跨块**（下一块开头重开），列表/引用前缀属 IR 文本故不会断在 `- ` 中间，围栏代码块整块保留并带尾换行。
- **★按渲染后体积计量**：分块上限测最终负载（含转义与链接重写），不是源字符数。
- **判据**：代码块/表格/列表混排的长答案按"整块不可分"规划长度；被切开的代码块会渲染成裸文本。
- **判重**：`chunkMarkdownIR` 在 wb-max-token-saver 已有（token 侧），本条管投递侧边界语义，独有增量=样式重开/前缀不断句/代码块整块/渲染后计量。
- **提升层**：工具／工作流。

## r1409C-2 · 计量口径：未知不等于 0（SPEC · 同上源 `concepts/usage-tracking.md`）

- **★缺分项显示未知，不要从总数拆**：上游只给总量时 in/out 留 `?`；按经验比例劈半是在报表里灌假数据。
- **★只有总数就只报总数**（`1.3k total`），明确"没有分项"，不塞进两格。
- **★部分可用照常显示**：缓存命中数即使 in/out 全缺也照显——"大部分未知"≠"全都不许报"。
- **★成本只在该模式明确支持时估**：计数模式永不折钱；富信息模式才给金额，绝不在计数视图里悄悄乘单价。
- **★口径要分清"这一轮/最后一次/会话累计"**：三者混报，读者会拿单次值当累计值。
- **判据**：报表里出现 `0`，读者就当"确实为零"；未知一律 `?`／留空／显式标注，是避免假精确的最低成本手段。**提升层**：工作流（输出口径纪律）／可复用 Skill（报表三问）。触发词：unknown vs zero、do not infer split、total only、per-turn vs cumulative。
- **判重**：`不推断` 全库 74 次但集中在证据判定语境，`不从总数反推拆分` 的具体口径 0 命中，判为真独有。

## r1409C-3 · 模板渲染：空片丢弃＋完备度守卫（SPEC · 同上源 `concepts/usage-tracking.md` 自定义页脚小节）

- **★空值不渲染成空标签**：模板由"片段"组成，渲染后为空的片段直接丢弃，幸存片段用 `sep` 拼接；否则缺字段的渠道会出现 `模型： · 成本：` 这种残骸。
- **★完备度用布尔守卫位显式暴露**：`has_tokens` / `has_split_tokens` / `has_total_only_tokens` 三位组合覆盖"没数／只有总量／有分项"，模板据此选分支，而不是去猜字符。
- **★守卫 + `when` + `|fallback` 三件套**：缺值默认为空，要显示必须显式写条件或兜底——**默认不显示**比默认显示 `0`/`N/A` 安全。
- **★每渠道一份有序片段表 + 一份 `default`**：无专属配置的渠道落到 default，避免每加渠道就漏配。
- **★模板带 schema 版本号**（`openclaw.usageBar.v1`）：片段键与契约路径会演进，带版本才能在改契约时识别旧模板，而不是静默错渲染。
- **判据**：输出里每个分隔符都应能由"确实有两个非空片段"解释；出现孤立分隔符＝空片没丢干净。**提升层**：工作流（多端一致输出）／可复用 Skill（模板契约写法）。触发词：piece、drop empties、sep、has_split_tokens、surface default、schema version。
- **判重**：`has_split_tokens`、`drop empties`、`空片` 全库 0 命中，判为真独有；与 r1409A-3（分块在 IR 上切）分工：那条讲**切块边界**，本条讲**空位如何消失**。
## r1413C-1 · 漏洞"公开还是不公开"看用户是否必须行动，不看严重程度等级（来源：https://docs.openclaw.ai/clawhub/security.md，1,947B，2026-12-18 r1413C 实拉；逐串命中 `are not publicly disclosed by default` / `publicly disclosed when there is evidence of real user impact or when users need to take action` / `Vulnerabilities in user-installed software are publicly disclosed`；全库 `披露` 命中多为法律/合规语境，无此判据）
- **★三分法**：① 托管服务侧漏洞**默认不公开**（修完再说）；② 出现**真实用户影响**（确认被利用、用户数据或密钥暴露、因平台失效让恶意内容到达用户）→ 公开；③ **用户必须行动**（轮换凭据、升级本地软件、改配置）→ 必须公开。用户自行安装的软件类漏洞**默认公开**。
- **★判据一句话**：公开的目的不是"告知真相"，而是"触发用户动作"或"证明已发生损害"；两者都不成立时，公开只增加攻击面。
- **提升层**：工作流（对外通报的取舍规则，可用于向用户/团队汇报事故时的口径决定）。
- 触发词：漏洞披露、事故通报、要不要告知用户、轮换凭据、静默修复。
## r1414A-3 · 启动自检指令要"临时会话隔离执行 + 禁常规回复投递 + 共享工作区只跑一次 + 失败不阻断"（来源：https://docs.openclaw.ai/automation/hooks/bundled-hooks.md，9,033B，2026-12-18 r1414A 实拉；逐串命中 `Each run uses a fresh temporary agent:<id>:boot:<run-id> session, cleaned up after success or failure` / `Normal final-response delivery is disabled` / `Workspaces shared by multiple agents run only once` / `a failed task is logged and does not prevent later tasks` / `Keep boot instructions short and safe to repeat on every restart`；全库 `开机自检` 表述 0）
- **★隔离**：启动指令在**一次性临时会话**里跑，成功后失败后都清理——不污染主会话历史，也不被主会话历史污染。
- **★关掉默认投递**：常规最终回复不发；要通知必须**显式给 channel + target**，否则"说了但没人看见"。
- **★共享工作区只跑一次**：多个 agent 共用一个工作区时，只由被选中的**第一个**执行——避免同一份启动任务被 N 个 agent 各跑一遍。
- **★失败不连坐**：单个任务失败只记日志，后续任务照跑；启动脚本本身要"短且可反复安全执行"（每次重启都会跑，带模型/工具调用就会带来对外副作用）。
- **判据**：任何"每次启动都跑"的自动化都要回答：会话是否隔离、输出投给谁、共享资源会不会重复执行、第 2 个任务会不会被第 1 个失败拖死。
- **提升层**：工作流（启动期自动化的四问）。
## r1417B-1 · 重启后"后台命令丢了"有三种真相，通知只能分档说，且存储行里没有命令正文（来源：https://docs.openclaw.ai/gateway/background-process.md，59,672B，2026-12-18 r1417B 实拉；逐串命中 `The notice runs as the requester who started the command, admitted again against current access` / `The stored row carries no command text or output` / `On macOS, a killed Gateway can leave a command running` / `because the Gateway cannot observe the container`；全库 `存储行` 1 处弱相关）
- **★三档真相，别混成一句"已中断"**：正常停止/重启 → 命令确实被停（说"已停止"）；Linux 崩溃/被杀 → 进程随网关一起没了（也说"已停止"）；**macOS 被杀 → 命令可能还在跑，但结果不会再唤醒会话**（只能谨慎表述）；跑在沙箱容器里的 → 网关**观察不到容器**，同样只能"可能仍在跑"。
- **★通知是"以发起者身份重新准入"的一次新轮**：通知按最初发起该命令的人的身份发起、并按**当前**访问权限重新准入；reset/归档/隐藏子代理/已结束的定时会话**不发**通知，incognito 会话**从不记录**。
- **★存储行不含命令正文与输出**：只有进程句柄与启动时间，靠它去 transcript 里回找；**记不下来这一行时命令照常运行，只是少了重启通知**——所以"没收到通知"不等于"没跑过"。
- **★要活过重启必须显式 `background: true`**：普通后台命令重启后一律算丢。
- **判据**：报"后台任务中断"前先分平台/沙箱；"没收到通知"只能推出"没通知"，推不出"没执行"。
- **与既有条分工**：既有四态条讲投递状态；本条讲**进程侧真相分档与通知的可信边界**，重叠约 20%。
- **提升层**：工作流（重启后状态判定）／工具（后台进程生命周期）。
- 触发词：重启后命令还在吗、疑似丢失、后台进程通知、macOS 残留、沙箱观察不到。

## r1417B-3 · durable 运行有前置条件，不满足就静默降级 —— 只有重启那天才会发现（来源：https://docs.openclaw.ai/gateway/background-process.md，59,672B，2026-12-18 r1417B 实拉；逐串命中 `This requires either Linux, systemd 250 or newer` / `reports Aqua; an SSH-only session does not qualify` / `When it does not hold, the service runs as an ordinary background process with no error, and a restart reports it as` / `a failed or unreadable listing is retried, never treated as a finished or missing job`）
- **★前置条件是硬的**：Linux 需 systemd ≥250 且有可达的 user manager（`XDG_RUNTIME_DIR` 或 `DBUS_SESSION_BUS_ADDRESS`）；macOS 需网关运行在已登录用户的 GUI 会话（`launchctl managername` 报 `Aqua`），**SSH-only 会话不算**。每次启动都重新检查。
- **★不满足时静默降级**：按普通后台进程跑，**不报错**，等到重启才以"lost"的形式暴露——所以"durable 已开"不能靠配置声明，要靠重启验证。
- **★明确不支持 durable 的场景**：sandbox、remote `host=node`、worker、Windows、无 user manager 的系统服务账号、incognito、`pty: true`，以及启用 secret-egress proxy 期间的全部服务；`yieldMs`/超时让出的命令永远是普通后台。
- **★读取失败 ≠ 已完成**：`launchctl list` 失败或读不出来时**重试**，绝不能当成"作业已完成"或"作业不存在"。
- **★durable 只保住根命令**：命令用 `cmd &`/`nohup` 留下的子进程变成普通后台会话，网关重启后不存活；`process kill` 与 `timeoutSeconds` 仍会停整棵树；会话 reset/new/delete/archive 会停掉 durable 服务。
- **判据**：声称"重启不丢"之前，先看平台与 user manager 是否满足；验收方式是重启一次看通知，而不是看配置项。
- **提升层**：工作流（长期任务的前置校验与验收）／工具（进程托管边界）。
- 触发词：durable、重启存活、systemd 250、Aqua、静默降级、launchctl 读取失败。


## r1418A-1 · "跳过"是独立第三态：本地模型没起来不算失败，也不吃退避额度

- **★跳过与失败分开记账**：作业指向的本地 provider（base URL 在 loopback、私网或 `.local`）时，isolated 作业在起 agent turn 前先做轻量 preflight——对 `api: "ollama"` / `"openai-completions"` 只探端点连通、不发模型请求；连不上就把这次 run 记成 `skipped`，留到后续排期重试。
- **★跳过不推进退避、默认也不告警**：`Skipped runs are tracked separately from execution errors. They do not affect retry backoff`；要让失败告警也收到反复跳过，必须显式 `--failure-alert-include-skipped`。
- **★预检结论有 5 分钟共享期**：排期运行共享同一结论；刚把服务拉起来要立刻验证，用 `openclaw automations run <job-id>` 强制跑一次，别干等下一轮排期。
- **★`--wait` 只有一种算成功**：退出码 0 仅当 `completionStatus: "succeeded"`；`failed`、`unknown`、执行错误、被跳过、缺 `runId`、超时全部非零。JSON 里 `status` 是载荷执行结果、`completionStatus` 是整次运行，看的是两个字段。
- **判据**：模型没起来导致没跑，报"跳过"不报"失败"；更不要把它算进"连续失败次数"，否则退避会越拉越长，服务恢复后反而要等更久。
- **提升层**：工作流（调度失败分诊）／可复用 Skill（定时任务失败三分类：跳过／执行错误／投递未确认）。
- 触发词：模型没起来、skipped 算不算失败、预检、退避被拉长、--wait 退出码。

## r1418C-3 · 长驻命令的输出要按"静默窗口 + 字节上限"切批，而不是逐行喂

- **★两种取行模式**：`--stream-mode line` 取每一行；`--stream-mode match` 只取匹配行且**必须**配 `--stream-match <regex>`（在 line 模式下给 regex 是无效参数）。
- **★批的边界由两个闸决定**：`--stream-batch-ms <n>` 是**静默窗口**（这段时间没有新输出就封批），`--stream-max-batch-bytes <n>` 是**单批 UTF-8 字节上限**——两个闸一起防"一次刷几万行把上下文冲爆"。
- **★工作目录三态**：创建时省略 `--stream-cwd` 用默认目录；显式空串或纯空白是**错误**；编辑时 `--stream-cwd ""` 才是"清掉已配置目录"。
- **判据**：长驻进程的输出不是"日志"，而是**事件流**——按行全量喂给模型等于把 token 预算交给对方的日志级别；先设静默窗口再设字节上限，让它按"事一段"而不是"行一行"进来。
- **提升层**：工作流（事件流接入）／工具（批处理参数语义）／可复用 Skill（把日志当事件流的取舍）。
- 触发词：长驻命令、stream-command、静默窗口、批字节上限、line 与 match。

## r1419B-1 · 批量作业 journal 幂等与收尾对账（来源：docs.openclaw.ai `clawhub/plugin-category-refresh` 8,814 B，2026-12-18 r1419B 实拉；逐串命中 `existing journal rows are skipped, never replaced` / `cursor stops before the first incomplete page` / `wait for it to settle before retrying` / `Run one final traversal from the beginning with the same run ID`）
- **★进度真源＝journal**：同 run ID 已存在的行跳过不替换；幂等键＝作业 ID + 行身份。
- **★失败游标保守**：停在首个未完成页之前，即便后续页已成功——宁可重做，不留缺口。
- **★响应丢失先等落定**：可能已在服务端完成，直接重发是重复写入主因。
- **★收尾再全量走一遍**：接住枚举期间的新变更。
- **★限额写死**：20 页 × 10 行/批、≤4 并发。
- **提升层**：工作流 / 工具。触发词：journal 幂等、保守游标、settle before retry、final reconcile pass。

## r1419B-2 · 三段式批量上线与 reviewHash 只绑不可变字段（同来源，8,814 B；逐串命中 `rehearses the first ten through a transaction that rolls back` / `Category state stays unchanged` / `excludes mutable journal status` / `Report cursors and preview cursors belong to different tables`）
- **★preview→accept→apply**：预演只写 journal；accept 标审阅并用前 10 行做事务回滚预演；apply 才落库。
- **★单波 ≤100 行，先 pilot**。
- **★reviewHash 绑 release/source hash/分类/类别，排除 journal 状态**，全程有效。
- **★游标分表不互换；fallback 行不可 accept，失败分类换新 run ID 重试**。
- **提升层**：工作流 / 工具。触发词：三段式上线、事务预演回滚、reviewHash、游标分表。

## r1419C-2 · 写前提案新鲜度与回滚回报（同来源，38,078 B；逐串命中 `preserves the newer file` / `reports whether the write was rolled back`）
- **★落盘前重核目标文件是否仍等于提案依据**（内容与路径都算），变了就作废提案、保留新文件、报错退出。
- **★写后失败须回报：写了哪个文件 / 是否回滚 / 恢复是否确认**。
- **提升层**：工作流 / 工具。触发词：提案新鲜度、不覆盖新改动、回滚回报。

## r1420A-1 · 告警按事故聚合 + 投递失败≠执行失败（来源：docs.openclaw.ai `automation/cron-jobs/delivery` 31,033 B，2026-12-18 r1420A 实拉；逐串命中 `form one incident and alert once` / `do not count as recovery` / `is not an execution failure` / `The hold covers at most three re-runs`）
- **★告警单位是事故**：同因聚合、跨冷却与重启同一事故；异因/换目的地才再告警。
- **★两级节流**：异因冷却 1 小时；同一未解决失败一天最多一次。
- **★恢复只认成功**：skipped 与 unknown 不算恢复。
- **★必达投递失败**：`status: ok` + `completionStatus: failed`，不改退避，单独成事故。
- **★瞬时故障先重跑三次（30s/1min/5min）再告警**；执行超时与脚本失败不豁免。
- **提升层**：工作流 / 工具。触发词：incident、一天一次、unknown 不算恢复、三次重跑。

## r1420A-2 · 投递目的地按可证实身份选（同来源；逐串命中 `It never follows the last group conversation` / `does not skip execution` / `cannot combine with`）
- **★owner 定向不猜**：身份模糊不发、不跟随上个群；与 to/thread/webhook 互斥。
- **★缺路由不跳过执行**，记录不可用目的地，不回落上次会话。
- **★directPolicy 显式化**（默认 allow，可 block）。
- **提升层**：工作流 / 工具。触发词：owner 定向、身份模糊、缺路由。

## r1420B-1 · scratch 存储契约（来源：docs.openclaw.ai `automation/cron-jobs/payloads` 35,379 B，2026-12-18 r1420B 实拉；逐串命中 `capped at 256 KiB` / `Writes are revision-checked` / `discard the pages and start again`）
- **★in-context 但不 in-list**：scratch 进提示不出现在列表/定义/历史 → 禁放密钥。
- **★写带 expectedRevision**，冲突重读对账。
- **★分页读长度恒等式**：`(nextOffset ?? totalChars) - offset`；页坏用更小 maxChars 同 offset 重试；revision 变则全部重读。
- **★scratch 不是调度器**：`tasks:` 与 `HEARTBEAT.md` 不读。
- **提升层**：工具 / 工作流。触发词：scratch 256KiB、expectedRevision、分页长度、revision 重来。

## r1420B-2 · 结果账本五态与持久化（同来源两页；逐串命中 `a different second result is rejected` / `do not overwrite it` / `is still a failure`）
- **★五态**：no_change/progress/done/blocked/needs_attention，除 no_change 都要 1–2000 字摘要，同轮第二个不同结果被拒。
- **★blocked/needs_attention 持续可见**直到 progress/done。
- **★最近有意义结果随作业保存并进下次提示**；静默与失败不覆盖。
- **★空模型输出≠静默，记失败；只失败一次调用后静默结束也算失败**。
- **提升层**：工作流 / 工具。触发词：结果五态、账本持久化、空输出不是静默。

## r1420C-1 · 重启对账三分类（来源：docs.openclaw.ai `automation/cron-jobs/how-it-works` 9,894 B，2026-12-18 r1420C 实拉；逐串命中 `restored without rerunning` / `gets one automatic retry` / `are not replayed` / `not guaranteed exactly once`）
- **★进程空≠运行停**，只认已记录终态。
- **★终态**：直接恢复，不重跑不重投；**未终态**：interrupted + 投递 Unknown，启用未改动的定时 agent-turn 作业只自动重试一次；**可能已投递/脚本/事件型**：不复演。
- **★优雅重启续跑一次（同记录/授权/剩余超时），会话不可用即结束；崩溃才全新重试**；续跑先对账，效果不保证恰好一次。
- **★这些重试不增失败连击**。
- **提升层**：工作流 / 工具。触发词：重启对账、只重试一次、脚本不复演。

## r1420C-2 · 重复工作升格为定时（同来源；逐串命中 `so it does not duplicate one` / `Confirm that sentence, not a cron expression` / `Removes the job and tells you if the test fails`）
- **★先有产出样本再排期**；提议前查重；工具集不全不提议。
- **★用人话句子确认**，不给用户看 cron。
- **★创建→force 跑一次可见测试→失败即删并告知**；创建即启用（禁用会隐身且不解释）。
- **提升层**：工作流 / 可复用Skill。触发词：升格定时、人话确认、测试失败即撤。

## r1420C-3 · 排期排队与生效边界（同来源；逐串命中 `starts after that turn ends` / `holds no run slot or condition check` / `reloads apply to the next run`）
- **★run-now 排在当前轮之后**，轮内等不到。
- **★绑会话作业等空闲，等待不占槽**。
- **★启动时配置管整轮**，reload 只管下一轮。
- **★作业可自删并回完最终消息**；被他人删除或停止则取消。
- **提升层**：工作流 / 工具。触发词：run-now 排轮末、等空闲不占槽、启动配置管整轮。

## r1422B-3 · 交付物的缓存策略按"有没有内容指纹"分档：版本化资源可 immutable 一年、入口 HTML 必须 no-store/no-cache、静态资源不按请求重压缩（来源：docs.openclaw.ai `web/control-ui/asset-delivery.md`，14,532 B，2026-12-18 r1422B 实拉全文；逐串命中 `public, max-age=31536000, immutable` / `private, no-store` / `no-cache` / `static assets are never recompressed per request` / `Vary: Accept-Encoding` / `preloading every route trades one navigation's latency for unnecessary downloads on every other navigation`）

- **★缓存档位由"URL 是否随内容变"决定**：文件名带构建哈希/版本号的资源 → `public, max-age=31536000, immutable`（一年、不再询问）；**内嵌请求级数据的入口 HTML → `private, no-store`**；普通单页 HTML → `no-cache`；**未版本化的公共资源、自定义根资源与服务脚本 → `no-cache`**。→ 判据：**"这个文件会不会原地变"决定它能不能长缓存**——会原地变的给 immutable，用户就会长期看到旧版，且改完还不生效。
- **★内容协商必须回 `Vary`**：按 `Accept-Encoding` 选表示、回 `Vary: Accept-Encoding` 与选中的 `Content-Encoding`，identity 响应省略该头。→ 判据：压缩版与原文版共用 URL 却不说 `Vary`，中间缓存会把压缩版喂给不支持的客户端。
- **★压缩只在构建期做，不在请求期重压**：静态资源**每个请求都不重压缩**；表示缓存未命中时用低档压缩兜底。→ 判据：**请求期重压缩是把 CPU 换成延迟**，热路径上等着变慢。
- **★预加载按路由切分，不要全量预载**：`preloading every route trades one navigation's latency for unnecessary downloads on every other navigation`——只激活当前路由的预载清单。→ 判据：**"都预载好"等于把一次导航的延迟摊到每次导航**。
- **判重**：全库 `immutable`/`max-age` 多处，但"档位与内容指纹绑定 + `Vary` 义务 + 禁止按请求重压缩 + 按路由预载"这一组合 0 命中；r1419A-2 讲官方源 `503 + no-store`（失效语义），本条讲**交付物自身的缓存分档**，重叠 <25%。**提升层**：工具（响应头三件套）/ 工作流（构建期压缩、按路由预载）/ 可复用 Skill（交付链接命名规则：带哈希才敢长缓存）。
- 触发词：缓存策略、改完不生效、旧版本、Cache-Control、immutable、no-store、Vary、preload。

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

## r1566C-1 · 定时自动化的能力面在"创建时冻结"，运行期取两条上限中更窄的那条（来源：docs.openclaw.ai `plugins/codex-native-plugins` 301,697 B HTML / 21,800 字正文，Scheduled automations 段，2026-12-23 r1566C 一手实拉；逐串命中 `the job records the app IDs and approval limits that were available` / `Scheduled runs use the narrower of those limits and your current policy` / `They never gain new apps or broader limits` / `an action must be allowed without a prompt both when the job was created and when it runs` / `An action that needs approval is declined` / `Access loss: a changed account or runtime, revoked app, narrower policy, or unavailable inventory stops app actions and reports how to restore access` / `toolsAllow: a finite list must match the creator's available tools` / `the create or edit is rejected and names the entry` / `to change a job's app limit, the original owner replaces toolsAllow`）

- **★权限快照 + 当前策略取交集：**定时任务创建时**记录当时可用的 app 集合与审批上限**；每次计划运行都**取"当时快照"与"当前策略"的更窄者**，**永不因为策略放宽而获得新 app 或更宽上限**。→ 判据：**"我后来把权限开大了，定时任务就该跟着变大"是错的**——这正是权限蠕变的入口。快照是天花板，策略只能往下压。
- **★无人值守的门槛是"两次都免审批"：**一个动作必须**在创建时与运行时都不需要提示**才能无人值守执行；**需要审批的动作直接被拒绝**，不是挂起等审批。→ 判据：设计"夜里自己跑"的任务，**必须先证明它全链路无需交互**；跑一半等人点确认＝没跑。
- **★访问丢失要"停手 + 报恢复方式"，不要静默跳过：**账号或运行时变更、app 被撤、策略收紧、清单不可用——任一发生即**停止 app 动作并说明如何恢复**。→ 判据：定时任务失败的正确产物是**可执行的恢复指引**，不是"跳过这一步继续跑"。
- **★工具白名单必须"可携带"，带不过去就拒绝创建：**有限 `toolsAllow` 必须与创建者可用工具**逐项对得上**；某个 app 工具名带不过去时，**创建或编辑被拒绝并点名该条目**（而不是悄悄丢一项）。改限额只能由**原 owner 替换**。→ 判据：**"少一条工具也算成功创建"是隐患**——任务会跑，但能力边界被静默砍掉。
- **提升层**：工作流（无人值守准入、失败即报恢复）／可复用 Skill（"快照 ∩ 当前策略 = 实际能力"）。
- **判重**：全库 `narrower of` 0 · `never gain new apps` 0；与 §r1512B-3（定时任务没跑的定位）分工：那条管**为什么没跑/没送到**，本条管**跑起来能用多大权限**，重叠 <15%。
## §r1574C-2 · 追加型输出必须锚在"它所属的那一轮"，回复锚点只认原生消息 ID（来源：docs.openclaw.ai `releases/2026.11.8`，7,687 词，2026-12-24 r1574C 一手实拉；逐串命中 `anchoring streamed output to its original run interval` / `accepting only native om_ message IDs as reply anchors while keeping topic-root routing intact`；全文见 `references/knowledge-base.md` §r1574C-2，本行仅留路由）
- 要点：① 流式/晚到的评述按**原始 run interval** 落位，不按到达顺序追加，否则老内容会插到之后的新输入后面；② 回复锚点必须是**原生消息 ID**（合成后台任务 ID 会发失败或串房间），且不能破坏话题根路由；③ 判据："这段输出来自哪一轮、该落在哪一段"——答不出就先记归属再渲染。**判词与 r1396C-2 分工**：那条管重试是否幂等，本条管**落位与锚点的归属**，重叠约 20%。**提升层**：工具（锚点校验）／工作流（跨轮消息归属）。触发词：run interval、锚点归属、合成 ID、话题根路由。

## §r1575C-4 · 取消后的重试必须报"已取消"，重放前先查保留的待处理状态（全文见 `references/knowledge-base.md` §r1575C-4，本行仅留路由）

- 要点（来源：docs.openclaw.ai `releases/2026.11.12`，4,413 词，2026-12-24 r1575C 一手实拉；逐串命中 `Fixes retries of a cancelled queued chat message falsely reporting delivery success instead of returning a cancellation error` / `OpenClaw now checks the retained pending-input state before replaying a cached response and requires a new message ID to send again`）：被取消的排队消息重试时**必须返回取消错误，不许报投递成功**；重放缓存响应前先查**保留的待处理输入状态**，且要**新的 message ID** 才能再发。判据：投递成功的前提是"这条消息真的被发出去了"，缓存命中不等于送达；同一 ID 的重放只能算恢复，不能算新发送。**提升层：工作流（投递确认）／可复用 Skill（消息重试判据）**。

## §r1577C-2 · 自动装上的东西缺配置时应当"装好但停用"，且修复只对新装生效（全文见 `references/knowledge-base.md` §r1577C-2，本行仅留路由）

- 要点（来源：docs.openclaw.ai `releases/2026.12.14`，313,330 B / 2,877 词，2026-12-24 r1577C 一手实拉；逐串命中 `Keeps newly auto-installed plugins disabled when required settings are missing so the Gateway can restart` / `This change does not repair existing installations or invalid settings`）：自动安装若默认启用，缺配置会让宿主起不来——**默认态必须是停用，配置齐全后再显式启用**。判据——**① 自动化的默认值是"装上但不生效"**；**② 启用是一个显式动作，且要在配置之后**；**③ 修复不回溯**：新策略只保护新装，存量安装与非法配置仍需人工处理，别以为升级就全修好了。**提升层：工作流（自动化默认态）／工具（安装-配置-启用三段式）**。

## r1578C-1 · 部分确认的投递：重发前先对账「哪些已到」，已确认的分片不再重发

- 要点（来源：docs.openclaw.ai `releases/2026.12.11`（4,483 词，2026-12-24 r1578C 一手实拉）；逐串命中 `Keeps split replies pending if a channel confirms only some parts` / `After a restart or reconnect, OpenClaw can check what arrived without resending confirmed parts` / `Fixes delivered messages reappearing in the Chat queue when older history finishes loading after a live update`）：分片投递的确认是**逐片的**，"部分成功"不是"失败"，也不是"成功"。判据——**① 把已确认分片标成不可再发**：重试只覆盖未确认的那几片，否则重复投递比漏发更难收拾（人看到两遍同一段）；**② 恢复后先对账再补发**：重启/重连时按投递记录核对"哪些已到"，确认过的分片从此不再列入待发；**③ 历史回放不得把已投递的消息塞回队列**——旧历史加载与实时更新交叠时，已发的消息会被误当待发（本条来源里的另一半修复正是这个），所以队列项的键必须是消息身份而不是"出现在历史里"。反例：整条重发、或按"当前队列里有什么"决定补发。**提升层：工作流（分片投递对账）／工具（投递记录键设计）**。触发词：部分确认、分片投递、重复发送、重连补发、队列回灌。

## r1580C-3 只给“读已安装技能”权限就够跑技能，不必开通用文件访问
- 要点（来源：https://docs.openclaw.ai/releases/2026.12.19（130,102 B / 12,087 词）；逐串命中 `without general file access` / `Disabled skills stay unavailable`）：定时任务只要被显式授予“读已安装技能”，就能用技能指令与随附 `references`，**不需要通用文件系统权限**；被禁用的技能在这种授权下也不可用；命令行每成功读一次计一次用量。→ 判据：**给技能权限时按“技能包”授权，不按目录授权**——后者等于把工作区全开；禁用状态必须在读取层生效，不能只从列表里隐藏。**提升层**：工具（权限粒度）／工作流（按包授权）。触发词：read installed skills、without general file access、disabled skills、usage 计数。

 · 投递目的地只许单一权威主体改写：非 owner 的私信不得改变保存的目标（来源：同上，逐串命中 `Keeps the saved reminder destination when someone other than the single configured Slack owner sends a direct message` / `An incorrect destination also stays saved until the owner sends a new direct message` / `Allowing everyone disables this protection`）

- **★“谁来改路由”比“路由对不对”更要紧**：提醒/报告的保存目的地（哪个 DM、哪个频道）只允许**配置里的那一个 owner** 改写；其他任何人给机器人发私信，**都不能把它改成自己的会话**——否则任何人都能把通知流引到自己手上（信息外泄 + 原接收者静默失联）。
- **★错误目的地也不自动纠正**：目的地一旦错了，仍保持保存，直到 owner 再次发私信为止。→ 判据：宁可继续发错，也不要被第三方“顺手修正”；发现错误应由 owner 显式改。
- **★“允许所有人”是开关，不是默认**：一旦配置成 everyone，这层保护整体失效——所以它必须是一个显式、可审计的策略位，不能隐含在“谁先发消息谁被采纳”的实现里。
- 通用化到 agent 场景：任何“从最近一次交互推断目标”的设计（报告发给谁、审批发给谁、会话绑哪个项目），都要有一个**权威主体**，其余输入只能读不能改。
- **提升层：工作流（投递路由的权威归属）／工具（目的地写入权限）**。触发词：提醒目的地、owner、DM、路由改写、投递目标、策略开关。


## r1582A-4 · 能力降级要写成矩阵：哪类消息能降、牺牲什么、哪类必须失败（来源：docs.openclaw.ai/releases/2026.12.17.md（同上）；逐串命中 `Routes Slack DMs with a custom name or icon to the app conversation so replies reach the agent instead of Slackbot` / `If Slack denies permission to open that conversation, unqueued text or block messages outside threads can still go directly to the recipient without the custom name or icon` / `The fallback keeps the sending account but does not guarantee delivery to the app conversation` / `Queued messages, thread replies and file uploads require the conversation` / `Other lookup errors stop the send` / [#208127]）

- **★“降级处理”不是一句话，是一张三列表**：**消息类型**（未入队文本／块消息／入队消息／线程回复／文件上传）× **前提**（能否打开目标会话）× **代价**（丢身份定制／不保证落点／直接失败）。原文的降级只对“**未入队、且不在线程内的文本或块消息**”开放，且明确**丢掉自定义名与图标**、**不保证落到 app 会话**。
- **★代价必须可见**：丢自定义名/图标要在日志或回执里写明，否则读的人以为仍是 bot 身份发的——**降级悄悄发生＝身份被冒名**。
- **★有结构依赖的子类型不得降级**：入队消息、线程回复、文件上传**依赖“会话存在”这一结构**，缺了就失败而不是降级。→ 判据：**降级只对无结构依赖的消息开放**；把“能发出去”当唯一目标，会发出一份结构残缺的消息。
- **★区分“权限被拒”与“查找错误”**：权限被拒 → 可降级（换投递路径）；查找错误（lookup 失败）→ **直接停发**，因为问题在“发现会话”这一环，降级只会把消息投给错的人。
- **提升层**：工作流（降级矩阵）／可复用 Skill（投递降级判定）。触发词：降级矩阵、Slack DM、自定义图标、兜底路径、会话不存在、结构依赖。

## r1584B-4 · 通知发送前要回源复核：已答、已取消、已替换、已过期的，一律不发

（来源：docs.openclaw.ai/releases/2026.12.13（Messaging 段，已答/已取消/已替换/已过期的告警不再发条）；逐串命中 `Stops browser and linked chat alerts`／`answered, canceled, replaced or expired before the Gateway sent the alert`）

- **实证**：问题与消息审批的提醒，在 **Gateway 真正发出之前**若已被回答、取消、替换或过期，仍然会弹出来；修法是发送前复核目标状态，已终态的不发。
- **★判据**：**通知的价值是“还需要你处理”**，一旦待处理项已终结，通知就是负价值（打断、误导、消耗信任）。因此**告警的生成与投递必须解耦，并在投递前回源复核**。
- **★四种失效态**：已答（不需要了）／已取消（不存在了）／已替换（有新版本，旧的别发）／已过期（时限过了）。四者都要在发送前查，不是只在生成时查。
- **★落地**：①通知带**指向源的引用**（不是内容快照）；②投递前用引用回查状态，非待处理则丢弃并记“已失效未发”；③丢弃要留痕，否则排障时看不到“为什么没提醒”。
- **★反面**：生成即发（排队期间状态已变）；或为了“不打扰”干脆不发（漏掉真正待办的）。
- **★与 r1583B/C 分工**：那两条管凭据绑域与维护补偿；本条管**通知的时效性校验**。
- **提升层**：工具（投递前复核）／工作流（生成与投递分离）／可复用 Skill（四失效态清单）。触发词：alert、notification、approval、过期、重复提醒。
## r1585B-4 · 投递回执不得开新会话：回执是状态更新，不是新消息源

（来源：docs.openclaw.ai/releases/2026.12.14.md（38,366 B / 3,227 词，2026-12-24 r1585B 实拉），Messaging 段；逐串命中 `SMS delivery receipts incorrectly showing the recipient’s phone number as a new message thread`）

- **实证**：短信投递回执被当成新入站消息，拿对方号码开了一条新会话——回执污染了会话列表。
- **★判据：回执/系统事件是“对已有投递的状态更新”，必须按原会话键归并**，键取不到时宁可丢弃并记一行，也不新开线程。
- **★入站要分三类**：人发的内容（可开会话）、系统状态（只更新原对象）、未知来源（隔离区，不进展台）。
- **★判据问法**：这条进来会不会让用户看到“多了一个对话”？会，就先证明它是人发的。
- **★验收**：投递回执、失败通知、已读标记三种事件各打一遍，会话总数不得增加。
- **提升层**：工作流（入站分类与归并）／工具（会话键解析）。触发词：投递回执、系统消息、新会话、会话键、入站三分、状态更新。


## r1586B-2 · 暂停/恢复必须重算时间语义：静默期不得算成“迟到”（来源：openclaw releases 2026.12.14 §Automations and Scheduling（PR #224110）；逐串命中 `Fixes one-time reminders going undelivered because quiet hours counted as lateness when you resumed them and cleared their active hours` / `counted as lateness when you resumed them`）

- 恢复一个被暂停的一次性提醒时，如果把"暂停的那段时间"算进迟到判定，任务会当场被判过期而**永不投递**——用户看到的是"我恢复了但没响"。
- 规则：迟到 = 应触发时刻 vs **恢复时刻**的差，且只在"恢复后仍在投递窗口内"才判；暂停期从计时里剔除（平移 anchor 或记 `pause_span`）。
- "清除活跃窗口"是**收敛判定**的动作，不是"标记已过期"的动作，两者不能复用同一个字段。
- 判据：暂停 3 小时再恢复，一次性提醒仍应在恢复后 1 个 tick 内投递；日志不得出现 missed/late 后静默丢弃。
- **提升层**：工作流（恢复语义）／工具（定时器状态机）。触发词：quiet hours、one-time reminder、resume、lateness、pause_span。

## r1586C-2 · 告警的“已送达”不能等历史落盘：通道确认慢防重复、保存卡住仍标 delivered（来源：openclaw releases 2026.12.11 §Automations and Scheduling（PR #213064）；逐串命中 `Prevents duplicate in-app alerts when a channel takes too long to confirm a cron failure notification` / `keeps confirmed alerts marked delivered if saving chat history stalls`）

- 两个反向风险要同时挡住：通道确认慢 → 重试导致**重复告警**；会话历史保存卡住 → 已确认告警被回滚成"未送达"再发一遍。
- 规则：告警以 `alert_id + 通道` 做幂等键，确认即置 delivered；历史落盘是**旁路**，失败不回滚 delivered 状态。
- 判据：人为让历史写入卡 30s，同一 cron 失败只应产生一条告警；人为让通道确认延迟 60s，也不得出现第二条。
- 与四态投递契约（Delivered/Not delivered/Unknown）分工：那条管状态定义，本条管"delivered 的写入时机与幂等键"，重叠约 50%。
- **提升层**：工作流（告警去重）／工具（幂等键）。触发词：duplicate alerts、confirm、delivered、history stalls。

## r1587C-2 · 切换投递通道要清掉旧目的地——切到 webhook 先填 URL，切回聊天要重选收件人（来源：openclaw releases 2026.12.19 §Automations and Scheduling；逐串命中 `Clears the old destination when you switch an automation to or from webhook delivery` / `Enter a webhook URL before saving` / `When you switch back to chat, choose a recipient`）

- **自动化在聊天与 webhook 投递之间切换时，旧 destination 要被清掉**：否则“通道换了、旧地址还留着”，报告会投到没人看甚至不该去的地方。
- **规则**：投递通道与目的地是成对字段——切到 webhook 必须先填 webhook URL 才让保存；切回 chat 必须选一个收件人。
- **判据**：切换后读回配置，旧字段为空；未填新目的地时保存被拒。
- **提升层**：工作流（投递配置）／可复用 Skill（切换检查）。触发词：webhook delivery、old destination、switch back to chat、recipient、投递通道切换。

## r1587C-7 · 环境不满足任务要求就报原因，不许换到更宽松的环境里跑（来源：openclaw releases 2026.12.19 §Automations and Scheduling；逐串命中 `Stops the Agents API from running scheduled commands in its own environment when the job requires the Gateway` / `If the Agents API can’t enforce a job’s tool limits, the error now tells you to choose an authorized alternative that can keep those limits`）

- **需要 Gateway 的定时任务，Agents API 不得在自己的环境里就地跑**：要么交给兼容的备份执行，要么报“为什么跑不了”。
- **守不住限制就别跑**：执行者无法强制该任务的工具限制时，报错要求选一个能守住限制的授权替代，不许悄悄降级执行。
- **判据**：构造“requires Gateway + 无 Gateway”用例，断言不执行且错误写明原因；工具限制无法强制的用例同样报错而非照跑。
- **提升层**：工作流（降级拒执行）／可复用 Skill（环境前提检查）。触发词：requires the Gateway、Agents API、tool limits、authorized alternative、拒绝降级。

## r1590C-2 · 迟到超过 3 小时的定时结果：入历史但不播报到聊天，Run now 例外照发（来源：openclaw releases 2026.12.8 §Automations and Scheduling；逐串命中 `Fixes automatic main-session cron reminders still announcing stale results to chat when a Gateway restart delays them past the existing three-hour delivery limit.` / `Results still save in conversation history with the late-delivery reason, and Run now continues to deliver immediately.`）

- **事实**（#217047）：Gateway 重启把自动主会话 cron 提醒延迟到超过既有的 3 小时投递上限时，过去仍会把过期结果播报到聊天；现在不再播报，但结果仍以「late-delivery」为原因保存在会话历史里。手动 Run now 仍立即投递。
- **★判据：超龄结果「存档不播报」**——迟到标 late-delivery 进历史，聊天窗口保持安静；用户主动 Run now 是新鲜的，照发。
- **提升层**：工作流（迟到结果处置）／工具（delivery 状态）。触发词：three-hour delivery limit、stale results、late-delivery reason、Run now。

## r1591A-5 · 静默完成的子任务别误发「无法投递」；真未投递的提醒就说「已存入下一轮」，别要求用户回复（来源：openclaw releases 2026.12.8 §Other Bug Fixes；逐串命中 `Fixes silent child completions triggering a false "could not be delivered" warning in the parent chat, and updates genuine undelivered follow-up notices to explain that status was saved for the next turn instead of asking for an unnecessary reply.`）

- **事实**（#216138）：静默（silent）子任务完成会在父会话里触发一条假的「could not be delivered」警告；修后不再误报。真的未投递的 follow-up 通知也改写为「状态已保存，下一轮处理」，不再要求用户回复。
- **★判据：投递提示只能由「真的没投出去」触发**；静默完成=成功不打扰。未投递通知要说明「已存档、下轮续」，不要向用户要一个没用的回复。
- **提升层**：工作流（投递回执语义）／可复用 Skill（通知文案）。触发词：silent child completion、could not be delivered、saved for the next turn。

## r1591C-6 · 定时触发器的条件检查要以「已批准的工具」跑：创建它的对话回合结束，不收回这份工具权限（来源：openclaw releases 2026.12.20 §Automations and Scheduling；逐串命中 `Fixes scheduled triggers that could no longer check their conditions with approved tools after the chat turn that created them ended.`）

- **事实**（#230844）：建触发器的那个对话回合结束后，定时触发器就没法再用当时已批准的工具去检查它的条件；修后能按批准的工具检查。
- **★判据：定时任务的权限跟着「这份批准」走，不跟着「那个回合的生命周期」走**——回合结束了就收回工具，触发器下次醒来只会看到「条件检查不了」。创建时把批准的工具与触发器一起持久化。
- **提升层**：工作流（触发器权限持久化）／工具（条件检查）。触发词：scheduled triggers、check their conditions、approved tools、chat turn ended。

## r1592A-4 · 以确认的成功为准：原始回复被确认成功即清掉旧的「未发送/重发」，哪怕离线重试失败过；确认失败才恢复重发入口（来源：openclaw releases 2026.12.15 §Native Apps（PR #219270 / #219160）；逐串命中 `clears “Reply not sent” and “Send again” when it confirms your original reply succeeded / even if an offline retry failed / confirms the reply failed`）

- **事实**（#219270 / #219160）：Wear OS 在确认原始回复已成功时，清掉「Reply not sent」与「Send again」——即使离线那次重试失败过；反过来，重连后刷新原聊天确认回复确实失败，才恢复「Send again」。
- **★判据：投递状态以服务端确认的单次结果为准，不被本地重试状态覆盖**——离线重试失败只说明「那一次重试失败」，不代表原始消息没送到；确认成功就清失败横幅，确认失败才给「重发」按钮，两者都是防止用户重发造成重复消息。
- **提升层**：工作流（投递状态机）。触发词：Reply not sent、Send again、confirms your original reply succeeded、offline retry failed、confirms the reply failed。

## r1592C-1 · 排队输入是否被取消要看回执（inputRunIds）；查不到回执不等于可以安全重试（来源：openclaw releases 2026.12.12 §Plugins and Integrations（PR #217394）；逐串命中 `Pass `inputRunIds` to `getSessionMessages` to check receipts / A missing receipt doesn’t mean it’s safe to retry`）

- **事实**（#217394）：插件可用 `inputRunIds` 向 `getSessionMessages` 查排队输入是否在进入对话前就已取消；官方明说：**缺回执不代表可以安全重试**。
- **★判据：取消/送达这类状态必须查回执，回执缺失 ≠ 未发生**——拿「查不到取消回执」当「它没排队」去重发，可能撞上已实际进入会话的那条，造成重复。
- **提升层**：工作流（投递状态判定）。触发词：inputRunIds、getSessionMessages、check receipts、missing receipt、safe to retry。

## r1593A-4 · 停止不丢未发送的跟进与引用；重试只释放选中的那一条（来源：openclaw releases 2026.12.15 §Web UI（PR #220094 / #222599）；逐串命中 `Choosing Stop from the slash menu while a reply streams now keeps your unsent follow-up and any quoted reply / Stop now keeps unsent follow-ups paused while chat settings or history load, and Retry releases only the message you choose`）

- **事实**：回复流式输出时从斜杠菜单点 Stop，**未发送的跟进与引用回复都保留**（#220094）；聊天设置或历史加载期间点 Stop，未发送的跟进**保持暂停**，而 Retry **只放行你选中的那一条**（#222599）。
- **★判据：停止 = 暂停队列，不是清空队列；恢复要逐条授权**——① Stop 只中止当前生成，已写好的下一条跟进与引用不能当垃圾清掉；② 加载态下的 Stop 让队列保持暂停而不是被吞；③ 重试按条放行，别一按 Retry 把整队一起发出去。
- **提升层**：工作流（队列暂停与恢复）/ 可复用 Skill（停止语义）。触发词：Stop keeps unsent follow-ups、quoted reply、paused while loading、Retry releases only chosen、逐条重试。

## r1593C-2 · 反复重启对每个投递前中断的合格 run 最多补一次；补跑再断：一次性结束、重复等下一槽（来源：openclaw releases 2026.12.15 §Automations and Scheduling（PR #217118）；逐串命中 `Repeated Gateway restarts trigger at most one replacement for each eligible scheduled agent run interrupted before delivery / If another restart interrupts the replacement, a one-time job ends and a recurring job waits for its next regular slot / A replacement cannot undo actions the interrupted run already took`）

- **事实**（#217118）：反复的 Gateway 重启，对每个「**投递前被中断**的合格计划 agent run」**最多触发一次替代 run**；可能已启动的插件命令跳过；**替代 run 不能撤销被中断 run 已做过的动作**；若替代 run 又被一次重启打断，**一次性任务就此结束，重复任务等下一个正常槽**（与普通错误重试分开）。
- **★判据：自动补偿要有次数上限，第二次失败就回到常规节奏**——① 每个中断最多补一次，别让重启循环放大成无限重跑；② 明确写出替代不保证回滚已发生的副作用；③ 第二次中断：one-shot 结束、recurring 等正常排期，而不是继续追加重试。
- **提升层**：工作流（重启补偿上限）/ 可复用 Skill（重试预算）。触发词：Repeated Gateway restarts、at most one replacement、interrupted before delivery、replacement cannot undo、waits for its next regular slot。

## r1593C-3 · CLI 未收到任何输入前失败：未读 webhook 通知留给下一次合格 run；可能已被他人看到的跳过（来源：openclaw releases 2026.12.15 §Automations and Scheduling（PR #218615 / #222280）；逐串命中 `Recurring automations keep unread webhook notices for the next eligible run if the CLI fails to start or refuses input before receiving any of it / OpenClaw skips notices a plugin or another recipient may already have seen`）

- **事实**（#218615 / #222280）：重复自动化在 **CLI 启动失败、或在收到任何输入之前就拒绝输入**时，把**未读的 webhook 通知保留**给下一次合格的 run；但**可能已被某个插件或另一个收件人看到的通知会跳过**。
- **★判据：能重投的前提是「确认还没被消费」**——① CLI 根本没收到输入＝未消费，可以留给下一轮；② 一旦可能已被插件/他人看见，就不重投（宁可漏也不重复打扰）；③ 把「没启动」与「收到一半拒绝」区分开，后者不算未消费。
- **提升层**：工作流（通知投递语义）/ 可复用 Skill（at-most-once 优先）。触发词：unread webhook notices、fails to start or refuses input before receiving any of it、skips notices、may already have seen。

## r1594A-1 · 计划内更新重启给在飞工作最多 60 秒收尾，完成清理不阻塞重启（来源：openclaw releases 2026.12.15 §Updates and Maintenance（PR #222403）；逐串命中 `give active work up to 60 seconds to finish / Completed cleanup no longer blocks the restart / restart record`）

- **事实**（#222403）：新排的更新重启给活动工作最多 60 秒收尾，然后才中断并进入恢复；已完成的清理不再阻塞重启。成功的更新可从「记录的重启时刻」算到「新 Gateway 就绪」报告停机时长。首次从旧版 Gateway 升级没有这条重启记录；手动重启仍按原策略。
- **★判据：停机窗口要有「宽限 + 记账」**——① 给在飞任务明确收尾时限（60 秒），到期才强断并走恢复，别一到点就杀；② 已完成的清理别再把重启卡住（收尾状态不应反向阻塞生命周期）；③ 停机时长从记录的起点算到真正就绪，不拿估算糊弄；老版本缺记录是正常情况，不要伪造。
- **提升层**：工作流（更新重启的宽限与停机记账）。触发词：60 seconds to finish before interrupting、Completed cleanup no longer blocks the restart、restart record、downtime。

## r1594C-3 · 拒绝并提替代方案 = 新提案，必须重新确认；批准要说 Yes 或可识别批准词（来源：openclaw releases 2026.12.15 §Security and Privacy（PR #214798）；逐串命中 `If you decline and suggest a replacement, the new proposal needs its own confirmation / choose Yes or use a recognized approval phrase`）

- **事实**（#214798）：Ask OpenClaw 会先展示待执行的变更，并要求选 **Yes** 或使用**可识别的批准短语**；如果你拒绝并建议一个替代方案，这个**新提案需要它自己的确认**。
- **★判据：确认只对「被展示的那条提案」生效**——① 确认必须是可识别的明确同意（Yes/批准短语），不是沉默或模糊回复；② 拒绝时顺口提的改动是**新提案**，不能沿用原确认自动执行；③ 改过的方案=没批过的方案。
- **提升层**：安全边界（审批语义）/ 工作流（提案—确认闭环）。触发词：pending change、recognized approval phrase、decline and suggest a replacement、needs its own confirmation。

## r1595A-1 · 保存成功≠已开始生效：报告「已保存但没能开始应用」，别让人等到超时（来源：openclaw releases 2026.12.12 §Updates and Maintenance（PR #219874）；逐串命中 `saved a configuration change but couldn’t start applying it / instead of leaving you waiting for a timeout`）

- **事实**（#219874）：配置改动**保存成功但没能开始应用**时，Gateway 会立刻报告这一状态，而不是让人干等到超时；新保存的 agent 可能要等之后的 reload 才会出现。
- **★判据：保存、应用、生效是三段**——① 落盘成功只算「已保存」，不等于「已生效」；② 应用没起步就当场明说「已保存，未应用」，并交代何时/如何再生效（如等下次 reload）；③ 沉默等待+超时会把「已保存」误当成「没保存」，诱发重复提交。
- **提升层**：工作流（写入—生效回执）/ 可复用 Skill（状态回执三分）。触发词：saved a configuration change、couldn’t start applying it、waiting for a timeout、later reload。

## r1595B-4 · 身份被移除/重分配后，其保存的任务不再继承别人权限；永久失权停排、临时查询失败仍可重试（来源：openclaw releases 2026.12.12 §Automations and Scheduling（PR #216361 / #219154）；逐串命中 `if their linked identity is removed or reassigned. The jobs no longer inherit someone else’s permissions / stop scheduling attempts when the requester permanently loses access / Temporary lookup failures can still retry`）

- **事实**（#216361）：某人保存的渠道任务在其关联身份被**移除或重分配**后不再开始新 run，不再继承别人的权限（已开始的不受影响）。同节 #219154：周期性命令自动化在请求者**永久失去访问**后停止调度尝试，错误留在 run 历史；**临时查询失败仍可重试**。
- **★判据：任务权限跟人走，不跟任务走**——① 身份没了/换人了，由其保存的任务不能继续用旧权限、也不能继承新主人的权限；② 区分永久失权（停排、错误入历史）与临时查不到（可重试）；③ 已经开跑的不回溯打断。
- **提升层**：工作流（持久任务权限）/ 安全边界（身份生命周期）。触发词：linked identity is removed or reassigned、no longer inherit someone else’s permissions、permanently loses access、Temporary lookup failures。

## r1596B-1 · 超时/取消清理后一分钟还没停且效果未知：警告并跳过重试，下次调度可能重叠，重跑前先查改动（来源：openclaw releases 2026.12.18 §Automations and Scheduling（PR #226926）；逐串命中 `still hasn’t stopped a minute after timeout or cancellation cleanup and its effects are unknown / warns you and skips the retry / The next scheduled run can overlap unfinished work`）

- **事实**（#226926）：自动化在超时或取消清理后**再过一分钟仍未停止**、且**影响未知**时，OpenClaw **警告用户并跳过重试**；下一次计划运行可能与未完成的工作**重叠**——再次运行前先检查已有改动。
- **★判据：停不下来就别自动重来**——① 清理超时且效果未知=状态不明，自动重试可能叠加副作用；② 明确告知「下次调度可能重叠」而不是假装干净收场；③ 重跑前先查现场（文件/外部状态）再决定。
- **提升层**：工作流（失败恢复边界）/ 输出校验（未知状态显式化）。触发词：hasn’t stopped a minute after timeout、effects are unknown、skips the retry、next scheduled run can overlap、Check for changes before running again。

## r1596B-2 · 中断恢复前核对任务定义：内容被改过（哪怕又改回）不续跑旧工作；仅改名仍允许恢复（来源：openclaw releases 2026.12.18 §Automations and Scheduling（PR #228717）；逐串命中 `resuming outdated work after you change what it does, even if you undo the edit / Renaming alone still allows recovery`）

- **事实**（#228717）：被 Gateway 重启打断的自动化，在**任务定义被修改后**不再恢复旧工作——**即使把修改撤销回原样**也一样；历史里该次运行记为失败。**仅重命名**仍允许恢复。
- **★判据：续跑要对得上版本**——① 恢复前比对「中断时的定义」与「当前定义」，变了就不续（防拿旧步骤跑新任务）；② 撤销不算回到原点，因为期间可能已经按新定义跑过；③ 只改名字不影响执行语义，可以放行。
- **提升层**：工作流（中断恢复版本校验）/ 可复用 Skill（任务续跑）。触发词：resuming outdated work、change what it does、even if you undo the edit、Renaming alone still allows recovery。

## r1597B-3 · 收消息失败后队列只再保序 1.5 秒：不重试失败那条，到点没排上的会丢（来源：openclaw releases 2026.12.17 §Messaging（PR #227974）；逐串命中 `Keeps processing queued Signal messages in order for up to 1.5 seconds after a receive failure in container mode. OpenClaw doesn’t retry the failed message, and messages still waiting at the deadline can be lost.`）

- **事实**（#227974）：容器模式下 Signal 收消息失败后，队列**只继续保序处理最多 1.5 秒**；**失败的那条不重试**；**到截止时间仍在等待的消息可能丢失**。
- **★判据：失败后续处理有截止线**——① 一条失败**不阻塞也不重试它**，后面已到的按序处理；② 续处理窗口有限（本例 1.5 秒），**超时未排上的记为丢失并明确列出**，不假装都收到了；③ 需要不丢：关键消息单独落盘/确认，不依赖队列兜底。
- **提升层**：工作流（队列失败语义）/ 可复用 Skill（投递契约）。触发词：up to 1.5 seconds after a receive failure、doesn’t retry the failed message、waiting at the deadline can be lost。

## r1598C-5 · 通知的替换版本超目标队列上限时保留原通知；wake 与 passive 通知各限 20 条，腾出空间再重试替换（来源：openclaw releases 2026.12.16 §Other Bug Fixes（PR #226602）；逐串命中 `Keeps the original session notice when its replacement would exceed the destination queue’s limit / Wake events and passive notices each have a separate limit of 20`）

- **事实**（#226602）：当一条会话通知的**替换版本**会超过**目标队列上限**时，**保留原通知**、不被替换顶掉；wake events（唤醒事件）与 passive notices（被动通知）**各有 20 条的上限**；空间腾出后可重试替换。
- **★判据：「升级替换」不能把已有的那条弄丢**——① 新版本更大放不进去时，**保留旧的**比「旧的删了新的也进不去」好；② 替换尝试失败要**可重试**（等空间可用），不是一次失败就丢弃；③ 不同类通知（唤醒事件/被动通知）各算各的配额，别互相挤占。
- **★自查**：有界队列的「更新已有条目」路径，先算新尺寸是否放得下；放不下就保留原条目并记待重试。
- **提升层**：工具（有界队列替换语义）/ 工作流（通知投递）。触发词：session notice、replacement、destination queue’s limit、wake events、passive notices、retry once space is available。

## r1599C-3 · 重开被压缩的持久任务要配回原截止时间；读得到历史却匹配不到就停，绝不借用别的任务的 deadline（来源：openclaw releases 2026.12.12 §Models and Providers（PR #218793）；逐串命中 `Restores the original deadline alongside time reminders when you reopen a compacted Persistent task using OpenAI Responses directly.` / `If OpenClaw can read the history but cannot match the deadline, it stops rather than using another task’s deadline.`）

- **事实**（#218793）：重开被压缩的 Persistent task（OpenAI Responses 直连）时，原始 deadline 要和时间提醒一起恢复；若**能读到历史却匹配不到 deadline**，系统会停下，而不是拿别的任务的 deadline 顶上。
- **★判据：恢复任务必须把「截止时间」与任务身份一起绑定还原**——① 从被压缩历史里按任务 ID/原始记录匹配原 deadline；② 只读到文本却匹配不到对应 deadline → **停并说明**，绝不借用同会话其他任务的 deadline；③ 时间提醒与原 deadline 成对恢复。
- **★反面**：摘要后只恢复任务文本，截止时间随便抓最近一个或套默认值，把别的任务期限用到当前任务上。
- **提升层**：工作流（任务恢复）/ 工具（身份绑定）。触发词：original deadline、compacted Persistent task、cannot match the deadline、another task’s deadline。

## r1611B-3 · 长 webhook 三段式：按分隔段截断不硬切、总览压轴（overview_position:last）、dry-run 抹掉查询串与令牌路径
- **来源**：Thysrael/Horizon `docs/configuration.md`，41,276 B，SHA `c8c6f4f16660dfdc9075e516508d9e238d8bf944`，2026-12-25 r1611-B 经 GitHub MCP `get_file_contents` 实拉；逐串命中 `summary?limit=3000&split=---` / `overview_position` / `redact token-bearing Discord and Slack webhook paths` 全库 0。
- **★按分隔段截断**：webhook 模板的值支持 `#{key?limit=N&split=DELIM}`，例如 `#{summary?limit=3000&split=---}`：按 `DELIM` 把长文本切段，逐段累计到 N 个字符为止（在分隔边界停，而不是按第 N 个字符硬切）。用于聊天平台有单条上限、日报又很长时，避免半截 Markdown、断裂代码围栏或切掉链接。**注意**：N 是字符预算，分段本身也会占预算；若没有可命中的分隔符，仍要假定可能超限而回退到分片发送。
- **★总览压轴**：`delivery: "summary_and_items"` 发一条总览 + 每条中选内容一条消息；每条消息里的 `#{summary}` 只放该条 Markdown。`overview_position: "first"`（默认）先发总览；`"last"` 先发条目（按反向顺序发）再把总览留作聊天里最新一条——适合客户端滚到最底部、希望用户最后看到全局摘要的场景。对比默认的 `delivery: "summary"` 只发一整条大消息。
- **★dry-run 脱敏**：`uv run horizon-webhook --dry-run` 不发送只预览渲染内容；预览时会**移除 URL 查询串**，并对承载令牌的 Discord / Slack webhook 路径打码。选项还可 `--lang`、`--delivery` 覆盖、`-d/--data-dir`、`-c/--config`、`-l/--log-level`。判据：任何 webhook 预览输出里出现 `?token=`、`?key=` 或 Discord/Slack 的 `/api/webhooks/<id>/<token>` 全路径，都是预览泄密。部署前先跑 dry-run 并肉眼/程序确认无查询串无令牌路径；不要把带 token 的完整 URL 贴进日志或聊天。
- **判据 / 反面**：长文按固定字符数 `summary[:3000]` 硬切导致 Markdown 断裂；总览先发而用户只看到底部条目；dry-run 把完整 webhook URL 打到 CI 日志。**判重**：上述三串全库 0；与 `r1390B` 系列的四态/空结果抑制/中断通知分工，本条补**长消息分段渲染与预览脱敏**。**提升层**：工具（模板截断/预览脱敏）/ 工作流（分段与总览顺序）。触发词：webhook、summary_and_items、overview_position、split 截断、limit、dry-run、redact query string、Discord/Slack token path。