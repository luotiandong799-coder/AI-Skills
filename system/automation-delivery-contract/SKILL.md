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
## r1393C-1 · 定时任务有三处独立的时区默认，跨时区设置最容易只差一个"没带 --tz"（全文见 references/knowledge-base.md）
## r1393C-2 · 运行状态 `ok` 只代表"agent 回了话"：exec（全文见 references/knowledge-base.md）
## r1396A-4 · hook 的 messages 不是通用发送面：只被少数生产者当回复（全文见 references/knowledge-base.md）
## r1396C-1 · 转发的内容永不当作转发者的命令执行：可执行指令的来源是白名单（全文见 references/knowledge-base.md）
## r1396C-2 · 发送侧重试是分级的：文本重试两次靠同 UUID 防重（全文见 references/knowledge-base.md）
## r1396C-3 · 账号级 `actions` 是整块替换不是合并：想保留的开关必须逐项重写（全文见 references/knowledge-base.md）
## r1397C-4 · 事件投递先落本地 spool 再转发：多 worker 不许共写一个文件（全文见 references/knowledge-base.md）
## r1398C-2 · 队列默认不做项目隔离，且整条队列的寿命挂在 Redis 上（全文见 references/knowledge-base.md）
## r1399C-2 · 评分只能有一个真源：引擎出结论、渲染器只呈现、扩展指标包只能追加（全文见 references/knowledge-base.md）
## r1400B-3 · 定时作业按“谁请求的”授权：请求者在场用现权、无请求者按所有者角色封顶（全文见 references/knowledge-base.md）
## r1402B-1 · 幂等账本要"跨重启可查"，且 `status:ok` 只证接收不证完成（全文见 references/knowledge-base.md）
## r1402B-2 · 会话读取是"连接绑定"的观测：断连即取消、快照带采样时间（全文见 references/knowledge-base.md）
## r1403A-1 · 定时作业的预算是"墙钟总账"：降级不重置、等待暂停、准备与压缩都算工时（全文见 references/knowledge-base.md）
## r1404A-1 · 公告投递的去重凭证：只有"已验证的同内容发送"能顶替终态（全文见 references/knowledge-base.md）
## r1407B-1 · 跨渠道"目标串"不是通用地址：provider（全文见 references/knowledge-base.md）
## r1407B-2 · 状态只在"跑成功 + 必需投递确认"后落盘，否则下一轮拿旧状态重放（全文见 references/knowledge-base.md）
## r1409A-2 · 表格与折叠块要按渠道选形态：四种表格模式，折叠块不支持就展平（全文见 references/knowledge-base.md）
## r1409A-3 · 分块在 IR 上切：样式不跨块、前缀不断句、代码块整块保留（全文见 references/knowledge-base.md）
## r1409C-2 · 计量口径：未知不等于 0，也不许反推（全文见 references/knowledge-base.md）
## r1409C-3 · 模板渲染：空片丢弃 + 完备度守卫（全文见 references/knowledge-base.md）
## r1417B-1 · 重启后"后台命令丢了"有三种真相，通知只能分档说，且存储行里没有命令正文（全文见 references/knowledge-base.md）
## r1418A-1 · "跳过"是独立第三态：本地模型没起来不算失败，也不吃退避额度（全文见 references/knowledge-base.md）
## r1419B-1 · 可续跑的批量作业靠 journal：同 run ID 幂等（全文见 references/knowledge-base.md）
## r1419B-2 · 批量改动走 preview → accept（前 10）（全文见 references/knowledge-base.md）
## r1419C-2 · 写文件前再核一次"提案依据是否还是当前状态"：变了就不写（全文见 references/knowledge-base.md）
## r1420A-1 · 失败告警按"事故"聚合而非按次刷屏，且"必达投递失败"不算执行失败（全文见 references/knowledge-base.md）
## r1420A-2 · 投递对象要"可证实的身份"，缺路由不猜也不跳过执行（同来源 31,033）（全文见 references/knowledge-base.md）
## r1420B-1 · 作业私有便签（scratch）的三条工程约束：有上限、进提示但不进清单（全文见 references/knowledge-base.md）
## r1420B-2 · 无人值守作业要有"结果账本"：五态结果 +（全文见 references/knowledge-base.md）
## r1420C-1 · 重启对账三分类：终态结果直接恢复、投递前的定时作业只重试一次（全文见 references/knowledge-base.md）
## r1420C-2 · 把"重复做的同一件事"升格为定时任务：先查重、用人话确认、跑一次可见测试（全文见 references/knowledge-base.md）
## r1420C-3 · 排期运行的排队纪律：手动运行排在当前轮之后（全文见 references/knowledge-base.md）
## r1422C-3 · 完成投递的路由回退链：先是"发到哪"，再谈"发没发（全文见 references/knowledge-base.md）
## r1425B-3 · 无人值守轮次的交付物就是最终回复：不能是计划或反问（全文见 references/knowledge-base.md）
## r1451B-2 · 异步委托的交付三件套：产物 + 复现包（代码与数据源）+ 复核过的报告（全文见 references/knowledge-base.md）
## r1506C-3 · 扇出等待要按四态分别记：`stillRunning` /（全文见 references/knowledge-base.md）
## r1507A-3 · 等待原语要有"不可配置掉"的释放地板：策略只能提前不能拖延（全文见 references/knowledge-base.md）
## r1507B-3 · 媒体的可压/不可压要分流：动图宁拒不变形，保真要留原字节通道（全文见 references/knowledge-base.md）
## r1507C-2 · 定时任务"不跑/没到"的排查阶梯：先分层定位，再认静默失败的五种形状（全文见 references/knowledge-base.md）
## r1507C-3 · 重启后是"重排"不是"重放"：终态不重跑、已错过的槽不补（全文见 references/knowledge-base.md）
## r1508B-1 · 拿到句柄不等于保住进程：普通 yield 随宿主一起死，只有显式（全文见 references/knowledge-base.md）
## r1508C-1 · 分支执行顺序由画布位置决定：布局即语义，改布局等于改行为（全文见 references/knowledge-base.md）
## r1510A-1 · 富输出的三条通道各管一件事：结构化字段管附件、`[[...]]（全文见 references/knowledge-base.md）
## r1510A-2 · 长消息切块要"先转 IR 再按渲染后尺寸切（全文见 references/knowledge-base.md）
## r1512B-3 · 定时任务"没跑/没送到"按四层签名定位，并把"安静成功"与"投递失败"分开（全文见 references/knowledge-base.md）
## r1542B-2 · 长任务结算：进度不延长时限、静默不等于完成、存不下也要把答案交出来（全文见 references/knowledge-base.md）
## §r1566C-1 · 定时任务能力面创建时冻结，运行取"快照 ∩ 现行策略"的更窄者（全文见 references/knowledge-base.md）
## §r1574C-2 · 追加型输出必须锚在"它所属的那一轮"，回复锚点只认原生消息 ID（全文见 references/knowledge-base.md）
## §r1575C-4 · 取消后的重试必须报"已取消"，重放前先查保留的待处理状态（全文见 references/knowledge-base.md）
## §r1577C-2 · 自动装上的东西缺配置时应当"装好但停用"，且修复只对新装生效（全文见 references/knowledge-base.md）
## r1578C-1 · 部分确认的投递：重发前先对账「哪些已到」，已确认的分片不再重发（全文见 `references/knowledge-base.md` §r1578C-1，本行仅留路由）

## r1580C-3 只给“读已安装技能”权限就够跑技能，不必开通用文件访问（全文见 references/knowledge-base.md）
## r1582A-4 · 能力降级要写成矩阵：哪类消息能降、牺牲什么、哪类必须失败（来源：docs.openclaw.ai/releases/2026.12.17.md（同上）；逐串命中 `Routes Slack DMs with a custom name or icon to the app conversation so replies reach the agent instead of Slackbot` / `If Slack denies permission to open that conversation, unqueued text or block messages outside threads can still go directly to the recipient without the custom name or icon` / `The fallback keeps the sending account but does not guarantee delivery to the app conversation` / `Queued messages, thread replies and file uploads require the conversation` / `Other lookup errors stop the send` / [#208127]；全文见 `references/knowledge-base.md` §r1582A-4，本行仅留路由）
## r1584B-4 · 通知发送前要回源复核：已答、已取消、已替换、已过期的，一律不发（来源：docs.openclaw.ai/releases/2026.12.13（Messaging 段，已答/已取消/已替换/已过期的告警不再发条）；逐串命中 `Stops browser and linked chat alerts`／`answered, canceled, replaced or expired before the Gateway sent the alert`；全文见 references/knowledge-base.md §r1584B-4，本行仅留路由）
## r1585B-4 · 投递回执不得开新会话：回执是状态更新，不是新消息源（全文见 references/knowledge-base.md）
