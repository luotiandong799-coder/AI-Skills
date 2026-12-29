
> **[kb-split-v2] 2026-12-26 两层索引改造**：原有 474 节 / 1089728 B 正文已**逐字外置**到 `kb/` 下 19 个分片（单片 ≤60000 B，节不被切断），本文件只保留原始说明 + 分片索引。查法：先在本表定位片号 → `Grep` 该片 → 读 1 节。原文字未改、只换路径。

## 分片索引

| 片 | 文件 | 节数 | 字节 | 首节 | 末节 |
|---:|---|---:|---:|---|---|
| 1 | `kb/001.md` | 23 | 59,807 | r988C · 状态目录单 owner 协议：先拿所有权再绑端口 · 年龄不撤销活 owne | r1005A · embedding 供给三级回退链：显式配置→chat key 复用→AI |
| 2 | `kb/002.md` | 18 | 58,050 | r1006B · 一次性流改变三个契约：重试退化 · 验签跳过 · 限额不对称（来源：act | r1016C · 嵌套超时是预算继承：外层总时限会截断内层超时，超时分支可能永不执行（来源： |
| 3 | `kb/003.md` | 17 | 56,277 | r1019B · 定时作业的失败口径、重放边界与"禁用原因"三分（来源：openclaw 官 | r1031C · Header 默认小写 · 数组查询参数三档 · 工具响应优化开关 · 新 |
| 4 | `kb/004.md` | 26 | 59,130 | r1034A · 定时回合不会被"叫醒" · 报告型任务空态不是静默 · 完成≠成功不在调度 | r1043C · 包可以回滚，数据不能"倒带"：回滚只换代码，迁移过的库留在原地（来源：do |
| 5 | `kb/005.md` | 16 | 57,241 | r1050A · 内部钩子是"受信代码"不是沙箱；同名两套系统、两类事件名必须分开认（来源： | 十三、扇出把尾部放大：对冲请求、绑定请求与取消预算（r753B 独立实拉 2026-11-1 |
| 6 | `kb/006.md` | 9 | 57,563 | 十四、分布式锁的正确性边界：租约、进程暂停与 fencing token（r757B 独立实 | 二十二、背压与有界队列：压力必须沿下游→上游传，无界缓冲只是把 OOM 往后挪（r796C  |
| 7 | `kb/007.md` | 21 | 58,894 | 二十三、TCC 预留式事务：把 2PC 准备阶段从 DB 锁上移到业务语义（r799B 独立 | r1131B · 循环节点的 `done` 是"攒完再交"：中间批次不进 done，且必须自 |
| 8 | `kb/008.md` | 42 | 59,470 | r1131B · 去重是跨执行有状态的：默认只记 10,000 条，作用域决定"跟谁共享历史 | 九、来源（2026-11-07 实拉） |
| 9 | `kb/009.md` | 11 | 54,494 | 十、错误处理与资源上限四条（r939B · 来源：n8n 官方《Handle errors  | r964A2 · 运行时世代与工作池六条：快照原子发布 · 取代只能重试一次且不许重放 ·  |
| 10 | `kb/010.md` | 12 | 59,142 | r965B2 · 凭据六条：令牌过期≠登录失效 · 稳定 reasonCode · expi | r985A · 健康检查分"活着"与"能用"：启动没静默完，就绪必须还是红的（来源：docs |
| 11 | `kb/011.md` | 24 | 59,962 | r985C · 健康快照是缓存视图，握手不授予进程归属：共享 60 秒就绪预算 · 快照最多 | r998A · 限流处理组合：错误出口→Wait(Retry-After) 回环与一次性脚本 |
| 12 | `kb/012.md` | 18 | 58,385 | r1001C · webhook 投递侧四态生命周期：happy/penalty/life_ | r1027A · 并发控制只管生产执行 · 二进制存储换模式会留孤儿（来源：docs.n8n |
| 13 | `kb/013.md` | 13 | 46,717 | r1030C · 测试/生产 webhook 是两套注册 · OAuth2 只重定向 GET | 十二、截止时间与取消信号沿调用链传播（r749B 独立实拉 2026-11-15） |
| 14 | `kb/014.md` | 6 | 53,655 | 十三、扇出把尾部放大：对冲请求、绑定请求与取消预算（r753B 独立实拉 2026-11-1 | §18 r777B · 优雅关闭与连接排空（graceful shutdown / conn |
| 15 | `kb/015.md` | 20 | 59,137 | §19 r781B · 混沌工程：用「稳态假说 + 证伪」验证韧性，而非证明正确 | r998A · 限流处理组合：错误出口→Wait(Retry-After) 回环与一次性脚本 |
| 16 | `kb/016.md` | 102 | 58,834 | r1001C · webhook 投递侧四态生命周期：happy/penalty/life_ | r1187B-1 · 授权迁移的线性化点：先失效旧 revision，再改权威状态；读者“全 |
| 17 | `kb/017.md` | 31 | 59,410 | r1188B-1 · 会话控制器三本账：单调度主 + 输入全生命周期 + 抢占与重启的可恢复 | r1270C-2 · 平台适配分维护层级，能力按矩阵查而不是假设一致（来源：同上 `lang |
| 18 | `kb/018.md` | 29 | 59,520 | r1272C-2 · 启动自检三件：依赖能力集核对并报“最老可用版本” · 半配置启动即拒  | r1571C-2 · 密钥状态要枚举成"故障态 → 动作"，且本地能力不该被远程故障拖死（来 |
| 19 | `kb/019.md` | 36 | 55,153 | r1572C-3 · 定时任务的三态历史与"只回捞真错过"（来源：docs.openclaw | r1618B-1 · Runner 流恢复测量：connected/ready/recove |

## r1226C-2 · 容错不是“有备件/会重试”：备件要能检测+改道+给状态；checkpoint 必须活过它所防的故障，语义校验不能拿 schema 顶替（来源：n8n《Fault Tolerance》2026 年博文，正文 11,018 字 / 40,774B，2026-12-11 r1226C 本轮实拉；逐串命中 `fault tolerance vs redundancy vs high availability` / `The checkpoint needs to survive the failure it's meant to protect against` / `Valid JSON doesn't prove that a customer ID exists or that a refund amount is allowed` / `Retrying may produce another plausible mistake, so a successful response still needs validation` / `shared points of failure` / `bulkhead boundaries need to match the failure risk` / `monitor incorrect outcomes alongside execution errors` / `A failed request doesn't always need another attempt`）
- **★容错 ≠ 冗余 ≠ 高可用**：多一台备机只是冗余；只有“检测到故障 + 把流量改道 + 把状态交过去”三件事齐了，备件才构成容错。HA 允许短暂中断后恢复，FT 要求不中断继续跑；两者都不能跨过共享故障点。→ 判据：**有备件不等于有容错**；先问“故障怎么被发现、谁改道、状态在哪”，答不出三件就是冷备。
- **★共享故障点会让“双机”一起死**：同一电源、同一网络、同一数据库、同一区域、同一配置中心，都会把两个副本变成一个故障域。→ 判据：**先画故障域，再谈副本数**；副本数翻倍但故障域没分开，只是把单点变成“更贵的单点”。
- **★checkpoint 必须活过它所防的那个故障**：把 checkpoint 写在同一块盘、同一个进程、同一个可用区，盘坏/进程崩/区挂时它和主状态一起消失；恢复前还要验证保存的状态本身有效，否则会把更早的错误一起复活。→ 判据：**恢复点的存放位置要落在故障域之外**；只问“有没有 checkpoint”不够，要问“它防的那个故障发生时它还在不在”。
- **★schema 只证形状，业务规则才证“这件事能不能做”**：合法 JSON 不证明 `customer ID` 存在、也不证明退款金额在允许范围内；这些必须查业务规则/主数据/额度。→ 判据：**解析通过只是进入业务校验的门票**；拿 JSON Schema 当业务验收，等于把“格式对”误读成“事情对”。
- **★重试 LLM 可能只得到“另一个看起来合理的错误”**：原文明确重试会产生 `another plausible mistake`，所以成功响应仍要过验证。→ 判据：**模型重试后的“成功”不是证据**；要对照事实源、规则或可执行检查，不能因为格式正常就放行。
- **★部分成功是最难的失败：工具可能已经执行，只是响应超时**：此时直接重试会重复副作用；恢复边界应保存“已验证状态 + action ID + confirmed outcome”，结果不确定时先对账再重放写。→ 判据：**先确认落地，再决定重放**；没有 confirmed outcome 的写操作，一律按“可能已发生”处理。
- **★AI Agent 的失败分四层，别都塞进“模型不行”**：LLM 层（生成错）、工具/API 层（部分成功、超时、返回错）、状态层（context rot、脏 checkpoint）、安全层（间接注入）。→ 判据：**分层定位，分层修**；把所有失败都归到 prompt，会让工具与状态问题永远复发。
- **★舱壁边界要匹配故障风险，独立队列不等于独立资源**：队列分开了但共享内存、DB 连接池、线程池，仍会一起被拖死。→ 判据：**隔离要隔离到会一起耗尽的那一层**；只分逻辑队列是假隔离。
- **★监控要同时看“执行错误”和“错误结果”**：只盯异常/超时，会漏掉“成功返回了错误答案”的静默失败；后者不进回归，下一次还会发生。→ 判据：**错误结果与执行错误并列进看板**；只看 5xx 的监控会放过业务错。
- **与既有可靠性条目的分工**：已有条目管有界重试、熔断、限流、舱壁、幂等键、Saga 补偿、checkpoint 落盘；本条补**容错三件套、共享故障点、checkpoint 跨故障域、schema/业务双校验、plausible mistake、部分成功对账、四层失败、错误结果监控**，重叠约 45%，独有增量 >55%。→ **提升层**：工作流（失败分层与恢复准入）/ 工具（checkpoint 外置与对账）/ 可复用 Skill（容错验收单）。触发词：fault tolerance vs redundancy vs high availability、detect reroute state、shared points of failure、checkpoint survive the failure、valid JSON doesn't prove、plausible mistake、partial success、confirmed outcome、bulkhead boundary、incorrect outcomes。
> 学习轮/来源条目共 288 节，原文已整段下沉 `references/knowledge-base.md`（按 `rXXXX` 或关键词检索）；正文只保留常驻操作手册。

## r1240C-2 · 后台会话的持久化边界：进程会死、状态不会，附着/窥视不等于重启（来源：Claude Code《Agent view》 https://code.claude.com/docs/en/agent-view ，2026-12-11 r1240C 本轮实拉 22,106 词；逐串命中 `so you can close agent view, close your shell, or start a new interactive session and your dispatched work keeps going` / `Session state persists on disk through auto-updates and supervisor restarts` / `Their processes resume on wake and the supervisor reconnects to them` / `Claude restarts it from its saved conversation` / `Detaching never stops a background session` / `A shell command Claude is running in the foreground: it stops`）
- **★后台会话由独立 supervisor 进程托管，不依赖任何终端**：关掉 agent view、关掉 shell、另开一个交互会话都不影响它们继续跑；状态落盘，能穿过自动更新与 supervisor 重启，机器睡眠也在保留，唤醒后进程恢复、supervisor 重连。
- **★进程死了行还在**：行上出现 `∙` 表示进程已退出，仍可窥视；此时回复或按 `Enter` 会**从已保存的会话重启**，不是新开。→ 判据：**"看到进程退出"不等于"任务没了"**，先看会话状态再决定重派，否则会重复劳动。
- **★睡眠后可能"活着但不响应"**：一个在响应中途被睡眠打断的会话，恢复后可能卡住；打开该会话时 supervisor 会重启其进程并继续。判据：卡住先打开一次触发重启，别急着判定失败。
- **★窥视/附着/离开都不改变运行态**：`Space` 打开窥视面板看最近输出或待答问题，直接回复即送达；回复以 `!` 开头则作为 Bash 命令发给该会话；回复恰好是 `/stop` 会立即停掉会话（工作或等待中皆可）。`←`、`Ctrl+Z`、`/exit`、双击 `Ctrl+C` 都只是离开，**从不停会话**。
- **★会话切换会中断"前台"工作**：把会话移到另一个界面时，正在前台跑的 shell 命令会停（可按 `Ctrl+B` 先转后台），你刚输入还没送出的提示、等 hook 的提示也会停或丢。→ 判据：**长命令先转后台再切会话**。
- 成本提醒：后台行摘要由模型每隔几分钟重写一次以保持新鲜，这会持续计费；会话多时摘要成本不可忽略。
- 提升层：工作流（长任务托管与接续）/ 工具（后台会话状态语义）。触发词：supervisor process、状态落盘、`∙` 进程退出可重启、睡眠后不响应、peek/attach/detach、/stop、前台 shell 会停、行摘要成本。

## r1245C-2 · 定时/自动化运行的“欠账与预算”语义：过期不重放、自删要等投递确认、槽位只填不满（来源：docs.openclaw.ai `automation/cron-jobs/how-it-works` 16,780 字符，r1245C 实拉）
- **★启动期过期作业是“重新排程”，不是“立即重放”**：Gateway 启动时，需要 agent 执行的逾期作业会被**重新排定**，把模型/工具执行挡在启动流程之外；启动补跑的延迟能扛住标签或 payload 校正与再次重启，只有**改日程**才重新做调度决策。→ 判据：**“补跑”的正确副作用是延后，不是堆积**；开机瞬间把所有欠账一起放出去，等于自己 DDoS 自己。
- **★成功的槽与跳过的槽都不回补，跑完后错过的槽才可补**：一次成功或跳过运行期间错过的 cron 槽**不在重启时重放**；只有那次运行**结束之后**错过的槽才进入可补范围；强制运行仍保留其原定 occurrence 待定。→ 判据：**回补边界＝“这次运行覆盖的时间窗”**；把运行期间的槽也算欠账，会让一次慢跑变出一串补跑。
- **★一次性任务自删的前提是“投递被确认”**：`--at` 任务只有在投递被确认（已投递、或明确抑制、或显式 best-effort）后才自动删除；投递失败或状态未知时，任务**保持禁用留待检查**，且**不重放 payload**。→ 判据：**“删任务”与“送到人”必须解耦**；先删再送，失败就永久丢件。
- **★单次运行预算与单模型尝试预算相互独立**：`--timeout-seconds` 优先；否则 isolated/detached agent-turn 由调度器 **60 分钟**看门狗兜底，command 任务 **10 分钟**、script **5 分钟**；这与每模型尝试预算（默认 48 小时）互不重置——**换 fallback 不会重置调度器截止时间**，准备、执行、投递都计入，等会话或执行槽的显式等待会**暂停预算**、准入后继续计时。→ 判据：**两层超时必须分开命名**；“模型还能跑”不等于“这次运行还没超时”。
- **★并发是“默认 8 + 内存条件扩到 16”，且运行中的作业永不被停**：队列每次排空时（有运行结束或有作业到期）只要**可用内存 ≥1 GiB** 就多启一个，上限 16；正在跑的作业不会被停，条件检查不占槽。provider 限流/过载时，当该 provider 上自动化与 hook 会话**超过 8 个**，额外运行会被暂停，默认 8 槽保持可用；**每安静一分钟恢复一个额外槽**，且在下一次排空时生效；重启清空 backoff。→ 判据：**扩缩容的触发点是“队列排空 + 资源余量”**，不是定时轮询；先保底再扩容。
- **★延迟作业退避从 30 秒翻倍到 5 分钟，五次后页面告警；重试替换“未启动 receipt”而不是追加 skipped**：等待不占运行槽、不改上一次运行结论；作业状态记录原因、开始等待时间、尝试次数、下次重试时间；重启保留等待，完成（含条件不成立的检查）/取消/改日程会清除等待。→ 判据：**同一 episode 只留一条 receipt**；用“追加 skipped”表达重试，历史会被噪声淹没。
- **★运行中改配置只影响下一次；执行前的策略变更最多重准入同一 occurrence 两次**：已启动的调度运行按启动时配置跑完；执行前相关策略变更可在**短退避 + 新授权**下重准入同一 occurrence **最多两次**；取消与撤销授权仍结束运行且**不被该重试策略重放**；注册的 bootstrap hook 视为执行已开始，即使随后 bootstrap 被跳过。→ 判据：**“配置快照 + 有限重准入”是可控的折中**；无限重准入会让策略反复把同一作业拉起。
- **★被跳过的运行必须向属主会话写通知（原因 + 下一步）**：跳过与 agent 执行前失败都会往所属会话加一条通知；`session:<key>` 目标作业等会话空闲才启动，等待期间不占槽、不重复条件检查。→ 判据：**静默跳过是最大的隐性故障**；每条跳过都要有人能看见的落点。
- **与既有条分工**：已有条覆盖补跑/一次性任务/并发槽/watchdog 的一般原则与失败重投；本条补**启动期重排而非重放的判据**、**回补时间窗边界**、**自删以投递确认为前提**、**调度预算与模型预算独立且等待暂停计时**、**8→16 的排空式扩容与 provider 额外槽逐分钟恢复**、**重试替换 receipt**、**最多两次重准入**、**跳过必通知**。重叠约 45%，独有增量 >50%。- **★投递必须记成三态：已投递 / 未投递 / 未知**：webhook 只在收到 **HTTP 2xx** 后才记“已投递”，明确拒绝记“未投递”；**请求可能已到达但响应丢失或超时记“未知”，且传输层不重试这种歧义发送**（required 投递会把完成状态也留成未知，best-effort 可以在不声称已投递的情况下成功结束）。→ 判据：**“没回”不等于“没到”**；歧义发送盲目重试会造成重复投递。
- **★空结果要显式记“抑制原因”而不是假装投递成功**：一次成功的主 webhook 运行若摘要为空，则跳过 POST 并记 `deliverySuppressionReason: "empty"`，与 announce 的可选输出约定一致；**执行错误即使没有摘要也照样发 error 事件**。→ 判据：**“没内容可发”和“没发出去”必须分开记账**。
- **★重启打断脚本时发终态通知，不重跑脚本**：Gateway 重启打断运行中的脚本时，默认仍发 finished/error POST，错误文案说明“运行期间网关重启、脚本未重跑”，运行保持失败、**不重放**；关机阶段的这条终态通知只有 **5 秒**投递预算，沿用既有 webhook 目标与外发策略；运营方取消不发该通知，已在进行的 webhook 不重发。→ 判据：**终态通知要有独立且很小的预算**；拿运行预算去发关机通知，等于两个都做不完。
- **★结果只写一条 assistant 消息，重试不重复写入；目的地会话在确认投递后才创建/更新**：announce 模式由收到结果的会话“拥有”该结果，按渠道转换与 hook 之后**实际发送的内容**写入，并记 job 与 run；重试不重复；新建目的地继承源会话的必需沙箱策略；不同 agent 的会话只发送、不进任何会话记录。→ 判据：**“投递确认”是写会话记录的前置条件**；先写再送会留下“看起来发过”的假记录。
→ **提升层**：工作流（调度可靠性）/ 可复用 Skill（定时任务运行规则清单）。

## r1247B-2 · 长时任务持久化要一张“存/不存”清单：状态与调度要活下来，计时器与打开的 HTTP 调用不必（来源：n8n《Long-running agents beyond prompt engineering》Part 2，2026-12-11 r1247B 实拉；逐串命中 `Agent state, the persistent data the agent requires to continue a session` / `Scheduled tasks, which are stored in SQLite, trigger alarms to wake the agent` / `Connection states for each WebSocket client` / `In-memory variables` / `Running timers` / `Open HTTP calls` / `Callbacks and promise chains` / `registers its own callback URL, and hibernates` / `polling with backoff` / `caps the interval` / `hand it to a dedicated workflow engine` / `Each child has its own state`）
- **★持久化清单分两列，别把“活的进程”当状态**：必须活下来的是 agent state、SQLite 表（含建在其上的抽象）、定时任务（存 SQLite，靠 alarm 唤醒）、每个 WebSocket 客户端的连接状态；不需要活下来的是内存变量、运行中的计时器、打开的 HTTP 调用、回调与 promise 链。→ 判据：**崩溃恢复只承诺前一类**；把“进程还开着”当成状态延续，重启即丢。
- **★长时 agent 不常驻，靠唤醒源醒来**：注册自己的回调 URL 后休眠，回调到达才启动；不支持回调的服务用轮询，按退避递增并**设上限**。→ 判据：**“常驻循环”不是长时任务的必要条件**；每个任务都要能说出它靠什么被唤醒。
- **★多步长流水线交给独立工作流引擎，不塞进 agent 内部排序**：需要独立重试的步骤序列应由工作流引擎负责，agent 只负责判断与内容。→ 判据：**agent 里出现“第几步到第几步”的手工编排，就该外移**；否则重试粒度只能整段重跑。
- **★子代理要有自己的持久面**：每个子代理有自己的状态、调度、生命周期，并把数据存放在父级之下。→ 判据：**父代理重启不能带走子代理的进度**；否则并行分支等于一次性。
- **与既有「自动化欠账/调度预算」条目分工**：r1245C-2 管 cron 的排程、重排、预算与投递三态；本条管**单次长任务的存/不存边界、唤醒源设计、流水线外移与子代理持久面**，重叠约 40%，独有增量 >55%。→ **提升层**：工作流（持久化与唤醒设计）/ 工具（SQLite 状态、回调注册、退避上限）/ 可复用 Skill（长任务恢复检查单）。触发词：durable execution、agent state、scheduled tasks、WebSocket connection state、webhook callback、hibernate、backoff cap、dedicated workflow engine、sub-agent state。

## r1247C-2 · 定时任务改“计划类型”要按继承清理与互斥规则办，一次性触发器还多一道“清理不确定就拒复装”（来源：OpenClaw 官方《Automation schedules》`https://docs.openclaw.ai/automation/cron-jobs/schedules.md`，2026-12-11 r1247C 一手实拉 39,969 字符；逐串命中 `Timestamps without a timezone are treated as UTC` / `--tz is not valid with --every or --on-exit` / `Recurring top-of-hour expressions (minute 0 with a wildcard hour field) are automatically staggered by up to 5 minutes` / `Use --exact to force precise timing, or --stagger 30s for an explicit window` / `Changing an at or on-exit job to an every or cron schedule clears its inherited deleteAfterRun setting` / `An explicit deleteAfterRun value in the same update takes precedence` / `An on-exit job disables itself when its payload is queued to run` / `its exit waits for the previous run to settle before disabling the job and starting the next payload` / `Disabling or changing the watch cancels its pending exit` / `keeps a suspension blocker, and refuses to rearm that watch in the same process` / `disabling and re-enabling the job does not clear uncertain cleanup`）
- **★时区只对“绝对时刻/日历式”计划有效**：`--tz` 与 `--every`、`--on-exit` 互斥；不带时区的 `--at` 按 UTC 解释，cron 不带 `--tz` 用网关主机时区。跨时区排期先判类型，再决定要不要写 tz，别把 `--tz` 硬塞给间隔型任务。
- **★整点递归默认打散 0–5 分钟，精确要显式关**：`minute 0 + 通配小时` 的表达式会被自动错峰至多 5 分钟；要准点用 `--exact`，要自定义窗口用 `--stagger 30s`（仅 cron）。这解释了“为什么我设的整点没准点跑”，也是避免同刻拥挤的默认保护。
- **★改计划类型会清掉“继承来的”一次性语义，显式值优先**：`at`/`on-exit` 改成 `every`/`cron` 时，继承的 `deleteAfterRun` 被清除；同一次更新里显式写的 `deleteAfterRun` 覆盖该清除。迁移前先确认哪些字段是继承、哪些是本轮显式声明。
- **★`on-exit` 是“触发即自停”的一次性观察器，且退出要排队**：payload 入队后该 job 自动 disable，要再观察得重新 enable；新命令若在前一 payload 未结束时退出，会等前次跑完再禁用并启动下一次；禁用或改 watch 会取消 pending exit。
- **★清理无法确认时保留 suspension blocker，并在同进程拒绝复装**：网关报失败、保留阻塞标记、拒绝在同一进程重新 arm 该 watch；排查并停掉残留进程后**重启网关**才恢复——禁用再启用**不会**清掉“不确定的清理”。这条是“假恢复”最常见的坑。
- 分工：与已有 cron/DST/on-exit 条目互补，本点补的是**类型互斥、继承清理优先级、错峰默认值与清理阻塞后的复装条件**；提升层：工作流（排期迁移）/ 工具（cron 参数面）/ 可复用 Skill（排期迁移检查表）。触发词：--tz 互斥、整点错峰、--exact、--stagger、deleteAfterRun 继承、on-exit 自停、suspension blocker、拒复装。

## r1263C-2 · 短事务只圈"记账"，文件安装在锁外：安装后重试只结算一次（来源：OpenClaw 官方《Knowledge local history》`https://docs.openclaw.ai/plugins/knowledge/local-history`（35,378 字符清洗正文，2026-12-12 r1263C 实拉；逐串命中 `validates its files and journals its intent in a short SQLite transaction` / `then installs and syncs the record and retained evidence outside the SQLite write lock` / `The accepted intent remains recoverable throughout` / `Attachments likewise retain committed chunks until their files are durable` / `A retry after file installation settles that request once` / `The queue is an outbox, not a second knowledge store; Markdown stays authoritative`；全库 `锁外` 10、`写锁` 25，但"短事务只记账 + 锁外安装 + 安装后重试只结算一次"无成条））
- **★事务边界**：先在**短 SQLite 事务**里校验文件并**记录意图**，再在**写锁之外**安装与同步记录及证据；已接受的意图全程可恢复。
- **★判据**：持锁只做"记账"，把耗时的文件落盘移出锁外——否则一次大文件写入会把整个库的并发写按秒级排队。反过来，记账必须先于落盘，才能在崩溃后用意图重放而不是猜"到底做没做"。
- **★重试幂等**：安装完成后重试，**该请求只被结算一次**；附件保留已提交分块直到文件持久。判据：幂等点要放在"文件已落盘"之后，靠意图记录去重，而不是靠调用方不要重试。
- **★队列不是第二个库**：队列只是发件箱，**Markdown 仍是权威副本**。判据：别让队列变成可读的第二数据源，否则两份真相会分叉。
- **提升层**：工具（事务边界与幂等点）／工作流（崩溃后按意图重放）。触发词：short transaction journals intent、outside the SQLite write lock、settles that request once、outbox not a store、Markdown authoritative

## r1263C-3 · 批量落盘先验"原子移动"能力，再按容量预算拆组（来源：OpenClaw 官方《Knowledge local history》`https://docs.openclaw.ai/plugins/knowledge/local-history`（35,378 字符清洗正文，2026-12-12 r1263C 实拉；逐串命中 `Bulk creation needs a local vault filesystem that supports an atomic move without replacement` / `The writer checks this before accepting the group` / `A stopped move leaves its staged file available for retry` / `Moving the file consumes it, so a later deletion stays deleted` / `A group may retain up to 16 MiB of non-media original attachments` / `Files with the same SHA-256 digest count once in that group` / `Split a group that exceeds this limit and retry with the same request IDs` / `4,096 pending chunks of up to 64 KiB each (at most 256 MiB)`；全库 `原子移动` 0 命中、`atomic move` 0 命中））
- **★能力前置检查**：批量创建要求文件系统支持**不带替换的原子移动**，写入方在**接收整组之前**就检查；不支持则整组拒收，而不是跑到一半失败。
- **★中断语义**：移动被中断时，暂存文件仍留在原地可重试；**移动即消费**该文件，所以"先暂存后删除"的删除不会被重试复活。
- **★容量三档**：单组最多保留 **16 MiB 非媒体原件**（同 SHA-256 的文件即使多处引用也只计一次）；全库最多 **4,096 个待提交分块、每块 ≤64 KiB（合计 ≤256 MiB）**；超限就**拆组并用同一批 request ID 重试**，全库满则先恢复 Git 并结算 pending 再重试。
- **★判据**：凡是"先攒批再落盘"的机制，都要在入口处验三件事——文件系统原子性、单组字节上限、全局待处理配额；缺一件就会在高峰时以"半批失败 + 无法重试"的形式爆掉。
- **提升层**：工具（原子移动与配额校验）／工作流（拆组重提）。触发词：atomic move without replacement、staged file、16 MiB、SHA-256 counts once、4,096 pending chunks、256 MiB

## r1264A-1 · 批次写入是"整批一个事务"：任何一项越界，整批保存 0 项（来源：OpenClaw 官方《Knowledge ingestion》`https://docs.openclaw.ai/plugins/knowledge/ingestion`（9,928 字符清洗正文，2026-12-12 r1264A 实拉；逐串命中 `publishes 1–25 items (at most 1 MiB) as one journaled mutation` / `A batch with an over-budget page returns state: "rejected" and saves none of its items, claims included` / `Duplicate keys or targets and missing references reject before anything is saved` / `All items are validated together against one authorized snapshot and accepted into one journal entry` / `Files install sequentially, but no partial catalog is ever exposed` / `Item receipts share one state; no per-item success is implied`；全库 `整批 rejected` 0、`保存 0 项` 0、`1 MiB 批次` 0））
- **★整批拒绝**：批次上限 **1–25 项 / ≤1 MiB**；只要有一项页面超预算，返回 `state: "rejected"` 并且**一项都不保存（连 claims 也不存）**——正确做法是把 claims 单独重提或用单条记忆接口，而不是删掉那页再重发整批。
- **★先校验后落盘**：重复 key、重复目标、缺失引用都在"任何保存之前"被拒；全部项对**同一个授权快照**校验，装入**一个 journal entry**。
- **★不暴露半成品**：文件是顺序安装的，但**永不暴露部分目录**；回执共享同一个状态，**不隐含逐项成功**。判据：批接口的成功回执不能按"每项都成了"读，要按"整批一个状态"读。
- **★重试语义**：结果不确定时用**同一个 UUID + 同一 payload** 重试，覆盖全部项。
- **提升层**：工具（批事务边界）／工作流（超预算拆批的正确姿势）。触发词：journaled mutation、state rejected、saves none、no partial catalog、no per-item success

## r1265A-1 · 目录快照"整份发布、超限显式失败"：刷新窗口撤回旧行，变更只在下次刷新到达（来源：OpenClaw 官方《Session Share plugin》`https://docs.openclaw.ai/plugins/session-share`（25,082 字符清洗正文，2026-12-12 r1265A 实拉；逐串命中 `A snapshot is limited to 10,000 sessions and 16 MiB of serialized pages` / `Exceeding either limit fails the refresh explicitly without publishing a partial catalog` / `Previous rows are withdrawn while refreshing and after failure` / `There is no remote share-change subscription: source changes reach the receiver on its next refresh` / `The receiver retains at most 32 node snapshots and runs at most four refreshes concurrently` / `Each source page also bounds raw transcript reads to 8 MiB; a single larger entry returns an explicit error instead of being silently skipped` / `Listings leave cold transcript archives untouched`；全库 `32 node snapshots` 0 命中、`默许部分` 0 命中））
- **★整份或零份**：一次刷新只发布**一个完整快照**；超过 **10,000 会话**或 **16 MiB 序列化页**任一上限 → **显式失败、不发布部分目录**。正确动作是去源端缩小共享组，不是接受一份残缺目录。
- **★刷新即撤回**：刷新进行中与失败之后，**旧行先撤回**；继续展示旧目录会把过期成员当成现状。
- **★并发与退避写死**：接收端最多保留 **32 个节点快照**、同时跑 **4 个刷新**；后台刷新 **30 秒一次、每节点一次、总预算 5 分钟（每次调用 ≤30 秒）**；失败退避从 30 秒升到最多 5 分钟。
- **★没有变更订阅**：源端改动要到**下一次刷新**才抵达接收端；配置变更、观察到断连/重连、服务退役都会让快照与在飞发布**全部失效**。
- **★单条超限报错，不静默跳过**：单条原始报文 >**8 MiB** → **显式错误**；冷归档在列表阶段**不碰**，要读先在源端打开，让历史 owner 恢复归档。
- **提升层**：工作流（快照发布与失败语义）／可复用 Skill（目录刷新核对项）。触发词：10,000 sessions、16 MiB serialized、withdrawn while refreshing、no remote share-change subscription、32 snapshots、8 MiB entry error

## r1267C-2 · 写栅栏用"内容哈希前缀 + revision"双条件：防并发外部编辑，不防伪造（64 位够用）（来源：同页《Knowledge tools》write fence 小节，2026-12-12 r1267C 实拉；逐串命中 `Every write fence (expectedHash) accepts the full hash or a lowercase prefix of at least 16 characters` / `the revision must still match` / `Shorter prefixes are rejected` / `protects against concurrent and external edits to one record selected by ID, not against forged content` / `so 64 bits of the content hash are enough`；全库 `lowercase prefix` 0、`64 bits` 0）
- **★栅栏 = hash 前缀 + revision，两个都要对**：`expectedHash` 接受**完整 hash 或 ≥16 位的小写前缀**（列表行里的短 hash 可直接拿来当栅栏），但 **`revision` 仍必须匹配**；**更短的前缀直接拒绝**。
- **★栅栏防的是"我看到的这版被别人改过"，不是"内容被伪造"**：它只保护**按 ID 选定的那条记录**免受**并发与外部编辑**，**不防伪造内容**——所以**64 位（16 个十六进制字符）就够**，不必上全 hash。→ 判据：**乐观锁的强度按"要防什么"定**，把"防篡改"写进乐观锁是错配。
- **提升层**：工具（写栅栏参数）／工作流（并发写判定）。触发词：expectedHash、lowercase prefix、revision must still match、not against forged content、64 bits

## r1268B-1 · 启动先"修好存储"再开工，关闭先"停新活、等已受理"再收摊（来源：OpenClaw 官方《Logbook plugin》生命周期段 `https://docs.openclaw.ai/plugins/logbook`（12,911 字符 main 正文，2026-12-12 r1268B 实拉；逐串命中 `Startup completes storage recovery and pruning before capture begins` / `Shutdown stops new work and waits for admitted database and model operations before closing storage` / `SQLite opening, queries, transactions, maintenance, and closing run in host-owned workers`；全库 `Startup completes storage recovery` 0、`waits for admitted` 0））
- **★启动顺序：恢复与清理在前，业务在后**：启动时**先完成存储恢复与 pruning，再开始采集**。→ 判据：**先让存储处于已知一致状态**，再往里写新数据；反过来会拿脏库当基线。
- **★关闭顺序：先拒绝新活，再等"已受理"的库与模型操作**：关闭**停止新工作**，然后**等待已受理（admitted）的数据库与模型操作完成**，最后才关闭存储。→ 判据：**"已受理"清单是关闭的边界**，没被受理的可以丢，已受理的必须等。
- **★共享资源由宿主统一调度**：开库、查询、事务、维护、关闭**都跑在宿主自有 worker** 里，组件自己不起线程。→ 判据：**谁能关，谁负责开**；多组件各自管资源，关闭时就没人能保证顺序。
- **提升层**：工作流（生命周期契约）／工具（worker 归属）。触发词：storage recovery before capture、waits for admitted operations、host-owned workers

## r1268B-2 · 删除权受读者约束：读与保留共享"准入"，先读完再删（来源：同页《Logbook plugin》生命周期段，2026-12-12 r1268B 实拉；逐串命中 `Frame reads and pruning share admission, so previews and analysis finish reading their files before retention can remove them`；全库 `finish reading their files before` 0、`share admission` 0）
- **★同一份"准入"管住读与删**：帧读取与 pruning **共享同一个 admission 闸**，因此**预览与分析会先把自己要读的文件读完，retention 才允许删除**。→ 判据：**删除不能只看"过期了"，还要看"有没有人在读"**；把过期判定与删除动作之间插一个读者计数，比事后修断链便宜。
- **★反面**：只按时间轮转清理（cron 到点删），会删掉正在被读的文件——表现为"偶尔读失败"，很难复现。→ 修法：**过期 → 待删队列 → 读者释放后再删**。
- **提升层**：工具（准入闸）／工作流（清理顺序）／可复用 Skill（"清缓存先查读者"检查项）。触发词：share admission、retention can remove them、finish reading

## r1269A-3 · 后台子进程“启动成功”不是存活证明：Windows 作业对象会随父钩子退出带走观察者（来源：GitHub `affaan-m/ECC` · `skills/continuous-learning-v2/SKILL.md`《Observer platform support》段（SHA `e9968d2f9f748b8b15d1908a4017851cb17f1214`，2026-12-12 r1269A 实拉；逐串命中 `requires WSL2, Linux, or macOS` / `On native Windows (Git Bash / MSYS2) it starts and reports success, but the process is killed when the spawning hook exits and its Job Object closes` / `so no analysis ever runs` / `is effectively a no-op` / `writes an explanatory warning to observer-start.log once the observer has failed to survive several times in a row` / `ECC_OBSERVER_NOSURVIVE_WARN_AFTER` 默认 3；全库 `observer-start` 0、`Job Object` 仅命中"杀进程树"场景，非"父进程退出带走子进程"））
- **★Windows 的派生进程归属父作业对象**：钩子/父进程派生的后台观察者继承其 Job Object；**父进程一退出，作业对象关闭，子进程被一起杀掉**——接口返回 success、日志写着已启动，实际一条分析都没跑。POSIX 上 `detached` 才能逃逸，Windows 没有等价语义。
- **★配置项存在 ≠ 功能生效**：`observer.enabled: true` 在原生 Windows 上是**空操作**；判据不能看配置回显，要看"有没有产出"（观察文件是否增长、分析结果是否落盘）。
- **★用连续未存活计数做自证**：每条钩子触发时探测上次观察者是否还活着；**连续 N 次（默认 3）未存活就写一条解释性警告**，而不是继续假装正常。→ 推广：任何"后台常驻"能力都要有存活探测 + 降级说明，缺这两样就别把"已开启"当"在工作"。
- **提升层**：工具（Windows 进程/作业对象模型）／工作流（后台能力上线自检）／可复用 Skill（"后台常驻能力交付前查存活"检查项）。触发词：Job Object closes、no analysis ever runs、observer-start.log、NOSURVIVE_WARN_AFTER、detached 不生效

## r1269B-3 · 需要人动手时用专用退出码 + 原样可粘贴命令；“等人”是一种显式状态，不是静默（来源：GitHub `avivsinai/agent-message-queue`·`README.md`，SHA `37603e61c42636c8263f135ec9e7a3b2e3d39a26`，2026-12-12 r1269B 实拉；逐串命中 `non-interactive or --json ... runs exit 6 until trusted` / `prints one command per agent and exits with code 6 (action required)` / `Paste each complete command into a separate terminal; do not shorten or rebuild it` / `The first launch asks you to trust the launch plan`）
- **★“等人信任/等人粘贴”要编码成状态，不能编码成成功**：首次启动必须先确认 launch plan；在未信任状态下，非交互或 `--json` 的重试运行一律以 **exit 6（action required）** 结束。→ 判据：**退出码 0 只应表示“不用人也能继续”**；把“卡在等人”当 0，自动化就会在一堆空跑后报“已完成”。
- **★给人看的命令必须原样整条给出，并明令禁止缩短或重建**：命令后端打印“一人一条”的完整命令后退出 6，文档要求把整条粘到独立终端，不得简写或重组。→ 判据：**重建命令等于换一套环境变量与路径**；省几个字符，换来一次“为什么跑不起来”的排查。
- **★可重入要带“已信任”判据**：同一个启动动作在信任前反复调用只能继续返回 6（幂等阻塞），信任后才推进。→ 判据：**幂等的“未就绪”** 比“有时成功有时失败”更可诊断；日志里能一眼看出卡在哪一步。
- **★信任前不许偷偷降级**：不能因为无人值守就把交互确认改成默认同意，也不能跳过计划预览直接落地。→ 判据：**自动化的边界是人授权的范围**；“反正没人看着”不是扩大授权的理由。
- 与既有条分工：`r1263C-2` 管准入按客户端可信度分流、`r1268B-1` 管启停次序；本条补**“等人动作”的退出码语义、命令原样交付、信任前幂等阻塞**，重叠 <30%，独有增量 >65%。
- **提升层**：工具（退出码约定与命令交付）/ 工作流（无人值守与人工介入的切换）/ 可复用 Skill（action-required 检查单）。
- **触发词**：exit 6、action required、trust the launch plan、non-interactive、do not rebuild、幂等阻塞。

## r1269C-3 · 并行启动可以"先跑后到"，但路径必须先定死；"还没准备好"要有等待上限和具名可重试错误（来源：docs.openclaw.ai `concepts/managed-worktrees`，621,398 字节，2026-12-12 r1269C 本轮实拉；逐串命中 `OpenClaw can begin the first model turn while the checkout finishes` / `It first prepares the project instructions, workspace skills, and other prompt files from the selected Git commit` / `The initial prompt therefore uses the same paths` / `Sandboxed projections require a fully published worktree before startup` / `Worktree registration waits at most 30 seconds for a shared repository Git operation` / `After one second it logs the wait; if the operation remains busy, creation reports a retryable error naming the repository` / `retain the failing phase when a lease error wraps the original failure`）
- **★首轮可以先跑，前提是路径已冻结**：在 checkout 完成前就从"选定的 Git 提交"备好 project instructions、workspace skills 等 prompt 文件，让首轮模型与 checkout 并行；因为最终工作树目录名已定，**初始 prompt 里的路径和落地路径是同一套**。→ 判据：**只有"最终路径确定 + 内容来源确定"才允许先跑**；否则先跑会把路径写错，后面每一步都在错的根上。
- **★要不要等，按"能力"分，不按"流程"统一**：沙箱投影、远端 worker 放置、没有原生 tool-hook 准入的 harness 上构造工具的插件、构造工具时读工作区文件的插件，都必须等工作树**完全发布**再启动；纯文本生成类的首轮不必等。→ 判据：先问"这一步要不要碰文件系统真身"，碰就得等发布。
- **★等待必须有限额，且报"具名 + 可重试"的错误**：注册最多等共享仓库 Git 操作 **30 秒**（含对象修复），**1 秒**后开始记等待日志；仍然忙就返回 retryable 错误并**点名是哪个仓库**。→ 判据：把不确定性压成三件事——**等多久、等谁、能不能重试**；只报"超时"等于把排查丢回给人。
- **★包装错误不许吞掉失败阶段**：lease 错误包住原始失败时要**保留原始失败所处的阶段**（`retain the failing phase`）。→ 判据：错误链必须能回答"卡在准备、发布、还是首轮启动"；只剩一句 lease failed，等于没报错。
- 与既有条分工：`r1268B-1` 管后台能力启停次序、`r1269B-3` 管"等人动手"的退出码；本条管**并行启动的时序、等待上限与错误归因**，重叠 <30%，独有增量 >65%。
- **提升层**：工作流（并行启动时序与等待预算）／可复用 Skill（"先跑后到"三前提检查）／工具（retryable 错误与阶段保留）。
- **触发词**：begin the first model turn、fully published worktree、30 seconds、retryable error naming the repository、retain the failing phase、先跑后到。

## r1272C-2 · 启动自检三件：依赖能力集核对并报“最老可用版本” · 半配置启动即拒 · 凭据无效点名且不回落（来源：GitHub `CopilotKit/OpenBot`·`README.md`，SHA `74f08c649b4b2023f010d906c2b8d910c7310316`，2026-12-12 r1272C 实拉；逐串命中 `checks at start that Intelligence has every operation it calls, and names the oldest Intelligence version that does` / `A half-configured provider is refused at start-up rather than at somebody's first attempt to sign in` / `stops startup with a sentence naming the variable, and the key is not tried instead` / `it refuses to start rather than admitting everybody as an administrator`；全库 `lowest version` 0、`half-configured` 0、`半配置` 2）
- **★核对“它需要我会的能力”，而不是只核对“版本号”**：原文启动时 `checks that Intelligence has every operation it calls`，缺哪个就 `names the oldest version that does`。→ 判据：**报错要给可执行的修复信息**（“升到 ≥X 才有这个 operation”），而不是“依赖版本不匹配”；能力集核对比版本号比较更准，也更能跨过“同版本不同部署”。
- **★半配置在启动期就拒，不留到首次使用**：缺 secret、密钥长度不足、issuer 没凭据——`refused at start-up rather than at somebody's first attempt to sign in`。→ 判据：**把故障前移到部署期**；等到用户第一次登录才炸，等于让配置错误伪装成业务故障。
- **★凭据无效就停，不“换一条试试”**：许可证无效/过期时 `stops startup ... and the key is not tried instead`。→ 判据：**回落会让故障隐身**——用备用凭据跑起来，运维永远不知道主凭据已失效；宁可启动失败并点名变量。
- **★安全默认要“拒绝启动”，不是“放开所有人”**：没配身份提供商又没开单用户模式时 `it refuses to start rather than admitting everybody as an administrator`。→ 判据：**默认值的取向就是安全姿态**；“先让大家用起来”的默认会把部署变成人人管理员。
- **与既有条分工**：`ei-reliability` 已有健康检查/就绪探针/降级；本条管**启动期的能力集与配置完整性闸**，重叠约 30%，独有增量 >65%。
- **提升层**：工作流（部署期闸门）／工具（启动自检）／可复用 Skill（报错三要素：缺什么、需要哪个版本、哪个变量）。
- **触发词**：startup self-check、every operation it calls、oldest version、half-configured refused、naming the variable、不回落、refuse to start。

## r1291A-2 · 审计台账只记"谁在何时做了什么、结果码"，不记内容；证据按 executionId 取（来源：OpenClaw `cli/audit` 正文 50,116 字符，2026-12-13 r1291A 实拉；逐串命中 `never stores content` / `installation-local keyed pseudonyms` / `do not backfill earlier activity` / `never silently selects the first or latest execution`；全库 `never stores content` 0 / `do not backfill` 0 / `never silently selects` 0）
- **★台账与聊天记录是两套东西**：ledger 记 identity、ordering、provenance、action、status 与归一化的 outcome code，`but never stores content`；消息标识只以 `installation-local keyed pseudonyms` 出现。→ 判据：既要"可审计"又要"不泄露"，就把台账做成**元数据面**——正文留在会话里，台账只留可关联的键。谁把正文抄进审计库，谁就多造了一份撤不回的隐私副本。
- **★默认开"行为"、默认关"身份与内容"**：run/tool activity 默认记录；`executionIdentity` 与 message 记录默认关，要显式打开，且打开前 `logging.audit.enabled` 必须仍为开。→ 判据：**默认值就是隐私姿态**——强身份追踪应当是一次主动选择，而不是装上就自带的副作用。
- **★改审计设置即时生效、但不回填**：`Changes affect subsequent events and do not backfill earlier activity`；历史按 30 天保留。→ 判据：追查旧事件前先确认"那段时间到底开没开"，别把"没记录"读成"没发生"。
- **★runId 是关联键，executionId 才是证据键**：每个被准入的外层回合拿到不透明的 `executionId`，`contextId` 指向其不可变证据记录；`runId` 只是"可能被共享"的会话/路由/恢复关联。→ 判据：要证明"这一次究竟发生了什么"就用 executionId；拿 runId 去查，同一会话里的多次尝试会混成一团。
- **★多匹配必须返回 ambiguous，不许替你挑"第一个/最近一个"**：`OpenClaw never silently selects the first or latest execution`，最多列 50 个候选要求显式选择。→ 判据：审计查询里"自动取最新"是最危险的便利——它把"我确认过"偷换成"系统猜的"；宁可多一次点击。
- **★隔离运行的证据默认被删掉**：`openclaw agent exec` 默认删除临时状态目录，审计材料随之有意丢弃；要留证据就带 `--state-dir`。→ 判据：一次性任务的"事后能追责"必须在启动参数里决定，跑完再想留已经没了。
- **与 `si-safety` `r1289A-1`（脱敏与 reveal 审计）分工**：那条管"看内容"的闸与取回留痕；本条管**"不记内容也能追责"的台账设计**，重叠约 30%、独有增量 >60%。
- **提升层**：工作流（审计台账设计）／工具（executionId/contextId 取证据、state-dir 保留）／可复用 Skill（台账字段清单：身份·顺序·来源·动作·状态·结果码，无正文）。触发词：metadata-only ledger、keyed pseudonyms、executionIdentity、no backfill、ambiguous candidates、state-dir、executionId vs runId。

## r1309A-1 · 重试是两个正交选项，而且必须与"重跑落在哪一版流程"绑定（来源：Activepieces《Debugging Runs》`www.activepieces.com/docs/flows/debugging-runs.md`，2026-12-14 r1309A 实拉；逐串命中 `The same run continues from the step that failed` / `The steps before it keep their output and do not run again` / `It runs on the flow version that the run started on, so a change to the flow does not apply` / `A new run starts on the latest published version of the flow, with the same trigger data` / `Every step runs again` / `The cause was outside the flow` / `You fixed the flow itself`）
- **★续跑固定"run 启动时的版本"**：从失败步续跑时前序输出保留、前序不重跑，但**流程改动不生效**（`a change to the flow does not apply`）。→ 判据：只有**外部原因**（凭据过期、服务宕、数据已修）才用续跑。
- **★流程本身修好了，必须"发布 + 从最新版本全量重跑"**：`A new run starts on the latest published version ... Every step runs again`。→ 判据：在旧版本上续跑新逻辑，等于用旧代码验证新假设。
- **★两个选项互斥、别混搭**：续跑 vs 重跑、旧版 vs 最新版是两组独立旋钮；混用会出现"跑绿的是旧版、上线的是新版"——证据与交付物错位。
- **与既有条分工**：`ei-reliability` r1003A 管扇出重试的爆炸半径、r240A 管三重重试层级；本条管**重跑落在哪一版、谁有资格续跑**，重叠约 30%。
- **提升层**：工作流（重试决策与版本绑定）／可复用 Skill（重试前两问：是外部原因吗 / 这一版就是要上线的版吗）。触发词：From failed step、On latest version、runs on the flow version that the run started on、change to the flow does not apply、Every step runs again。

## r1309B-2 · 策略时效校验要放进门控的执行体里：审批只证明"审的那一刻"合规（来源：同上 n8n《Human-in-the-loop for tools》页，2026-12-14 r1309B 实拉；逐串命中 `To check the policy version automatically when the tool runs, put the check inside the gated tool` / `use a Call n8n Workflow Tool whose sub-workflow checks the version before it performs the action` / `the reviewer should check that the parameters are consistent with the current policy version` / `If the policy has changed or a required review condition isn't met, the reviewer should deny the request` / `When an AI agent acts on its interpretation of a rule or document`）
- **★人工审批是"有时间差的时点判定"**：审批人看到的策略版本是提交时的那份；审批与执行之间策略可能已变，卡上不会自己刷新。→ 判据：**审批 = 一次快照判定，不是持续保证**；把"已批准"当成"当前仍然合规"是结构性误读。
- **★自动校验的正确位置是被门控的执行体内部**：`put the check inside the gated tool`——用"调子流程当工具"，子流程在做动作前先查版本，不通过就不做。→ 判据：**凡是"审完再执行"的结构，执行侧都必须再判一次自己的前提**；与幂等、重试同属"执行前自检"，不能靠上游记忆传递。
- **★把时效核对写成"审批人请自行比对"=把控制点外包给人**：官方就是这么写的（审批人应核对参数与当前策略版本一致，变了就拒）。→ 判据：**能机器判的前提不要变成人肉检查项**；人只能判"要不要做"，不能判"现在还合不合规"。
- **★这是模型"按自己对规则的理解行动"时的默认风险面**：`When an AI agent acts on its interpretation of a rule or document` ——解释发生在过去、执行发生在现在，中间那段只能靠执行侧兜。
- **与既有条分工**：r1309A-1 管重跑落在哪一版流程；`wb-tool-governance` r1309B-1 管依据怎么上卡；`si-safety` 的 TOCTOU 条管文件系统竞态。本条管**审批与执行双时点的校验归属**，重叠约 30%。
- **提升层**：工作流（审批 + 执行双时点校验）／工具（门控执行体自带前提校验）／可复用 Skill（"审完再执行"结构的检查项）。触发词：put the check inside the gated tool、策略版本校验、审批时点、快照判定、审完再执行要自检、把时效外包给人。

## r1310A-2 · 评测用例的"通过档位"要挣来：三档策略 + 新用例默认中间档 + 晋升靠夜间数据（来源：GitHub `google-gemini/gemini-cli`·`docs/behavioral-evals.md`，SHA `823be20bf9372dce9ecb28aaf4739de6b701b409`，2026-12-14 r1310A 实拉；逐串命中 `Policy must be one of ALWAYS_PASSES, USUALLY_PASSES, or USUALLY_FAILS` / `New evals must not use ALWAYS_PASSES policy initially (they should be promoted after nightly data proves stability)` / `Warnings ... will not cause the CLI process to exit with status 1`）
- **★通过率不是标签，是状态**：`ALWAYS_PASSES` / `USUALLY_PASSES` / `USUALLY_FAILS` 三档并存；新用例一律从中间档起，只有夜间多模型跑出稳定数据才允许晋升到 always。
- **★"新规则先告警不拦门"**：新用例策略违规记为 warning（`⚠`，不阻断 CI、退出码仍 0），结构性错误才 error 阻断。→ 判据：**新增约束要先观察一轮再变硬**，否则一条新规矩就能把整条流水线卡死。
- **★`USUALLY_FAILS` 是合法档位，不是坏用例**：用于"已知不达标/待实现"的能力，让失败可见而不必删用例或改成 skip。
- **与既有条分工**：`wb-agent-evaluation` r1310A-1 管断言什么；本条管**用例档位如何核准、晋升与告警分级**，重叠约 25%。
- **判据**：说不出"这条用例凭什么算总是过"的，就还没到 always。→ **提升层**：工作流（评测治理）／可复用 Skill（档位晋升记录）。触发词：ALWAYS_PASSES、USUALLY_PASSES、promote after nightly、warning 不拦 CI。

## r1310B-1 · 交付置信分三级：自动门 / 自用一周的人工门 / 数据门，任何一级不过即 no-go（来源：GitHub `google-gemini/gemini-cli`·`docs/release-confidence.md`，SHA `7b6bd06249049075c3ddc7f0a7026f9c77ec8431`，2026-12-14 r1310B 经 GitHub MCP 实拉；逐串命中 `Level 1: Automated gates (must pass)` / `the preview release must be used by maintainers for at least one week before being promoted to stable` / `If any of these CUJs fail, the release is a no-go until a patch is applied to the preview channel`）
- **★置信是三级台阶，不是一次验收**：自动门（CI 全绿 + E2E 跨平台 + 发布后 smoke）→ 人工门（维护者自用 preview **满一周** + CUJ 清单逐项过）→ 数据门（错误尖峰与评测曲线无明显回退）。任一级红即 no-go。
- **★"自己先用一周"是硬门槛**：日活式使用才能抓到 UX 断点；靠测试用例想覆盖"每天用起来顺不顺"是做不到的。
- **★失败要回补丁到 preview，不是直接改 stable**：`a patch is applied to the preview channel`——修正走同一条晋升链，跳过等级就是绕过证据。
- **与既有条分工**：`wb-artifact-verification` 管单件交付物验证；本条管**多级晋升链与时间门槛**，重叠约 30%。→ **提升层**：工作流（交付门禁）／可复用 Skill（三级清单）。触发词：Level 1 gates、dogfood one week、CUJ checklist、no-go。

## r1314B-1 · 升级安全的状态恢复：持久状态必须写"上一版怎么存、这一版怎么接"，不认识的标识一律永久具名拒绝且保留现场（来源：GitHub `paperclipai/paperclip`·`rules/upgrade-safe-run-state.mdc`，SHA `63a0886de753888aead669459486a6fd1022f5fd`，2026-12-14 r1314B 经 GitHub 工具实拉全文；逐串命中 `State the previous-release story` / `carries forward, it is migrated, or it is refused` / `Refuse permanently and by name` / `Never report it as a generic retryable code` / `A retry cannot change saved identity` / `Keep saved state on refusal` / `Fix the class` / `Test the cutover` / `deploy or restart lands mid-run` / `Apply remote confinement in tests`；全库 `upgrade-safe` 1 处非此义、`permanent, named` 0）
- **★先说上一版的故事**：任何改动"已持久化的运行/会话状态、启动配置、包身份"的改动，都要在评审里写清上一版存的东西怎么办——**带着走、迁移、还是拒绝**；三选一是必答项，不是"应该没问题"。
- **★不认识就永久具名拒绝**：未知或不再接受的标识要映射到永久、具名的错误码且恢复流程不重试；绝不共用 `*_interrupted` 这类可重试码——重试改不了已存身份，只会重复拒绝，而"换个替代"会毁掉现场。
- **★拒绝时保留现场**：永久拒绝要原样留下会话、检查点、工作区，并带着那个具名理由交棒。
- **★修"类"不修"码"**：优先加一条准入/恢复规则来给不兼容状态分类，而不是往错误码列表里再添特例。
- **★切版测两件事**：①按上一版形状存、用新代码恢复的回归；②运行可能在切版时在飞（准备中/挂载中/持租约或监听）时补一条"部署或重启落在运行中途"的用例。
- **★远程约束必须在测试里真施加**：远程沙箱路径要有施加 provider 工作区约束的测试；纯本地跑通不证明远程路径。
- **分工**：`r1314A-3` 管事件分层与压缩重试；本条管**跨版本切版的状态契约**，重叠约 20%。→ **提升层**：工作流（升级兼容流程）／可复用 Skill（切版三问 + 具名拒绝）。触发词：previous-release story、permanent named code、carry forward/migrate/refuse、fix the class、mid-run cutover、remote confinement。

## §r1457C · 公平队列调度：WFQ/GPS 虚拟完成时刻 vs DRR 赤字轮询（EI · 2026-12-19 实拉，≥6 独立域一手，4 独点；全文见 `references/r1457C_公平队列调度WFQ与DRR.md`）
- **★GPS 是理想参考、WFQ/PGPS 是逐包近似**：GPS 流体模型按权重连续共享、完美公平但要求无限小包不可实现；WFQ 并行模拟参考 GPS 给每包算虚拟完成时刻 `virFinish=virStart+size/R_i`（R_i=w_i/Σw·R），选最小者发送，保证每包相对 GPS 至多晚一个最大包发送时间、leaky-bucket 流有端到端延迟界。★WF²Q 加虚拟开始时刻修 WFQ"可超前 GPS"的不公平，代价是维护参考服务器 O(N)。
- **★DRR 用赤字计数器压到 O(1)、代价是短期粗粒度**：每队列量子 Qi+赤字 DCi，轮询 `DCi+=Qi`，只要 DCi≥队头包长就发并减，队空 DCi=0。长期最小速率 `Qi/ΣQ·R`；按**字节**公平不受包长差异影响（WRR 按包个数，包长可变时拿不到配置比例带宽）。若 Qi≥最大包 M 则每轮至少发一包→每包 O(1)；延迟随"流数×量子"增长比 WFQ 差、空队清零不攒信用、须 PQ+DRR 补时延敏感业务短板。
- **★选型：紧延迟界上 WFQ/WF²Q(O(log n))，线速简单上 DRR/FQ-CoDel(O(1))**：FQ-CoDel(RFC8290)=hash 流队列上 DRR+新流优先+每队列 CoDel，是 Linux 默认队列规则；SIGCOMM2003 下界=复杂度低于 O(log N) 必有 ∝N 的 GPS 相对延迟，"简单"与"紧延迟界"不可兼得。
- **分工**：§r841A 限流定单客户端合同速率、§r1413B 负载卸载定过载丢谁、本条定多流之间怎么分带宽，三者正交；r769B 舱壁切资源池后按本条规则分份额；与 OI 竞争消费者/加权分流/工作窃取异命题（那些是分发拓扑，本条是队列调度算法）。
- 来源：Wikipedia WFQ/DRR + 华为拥塞管理 + Emory CS + 波士顿大学 + algorithm.tamnd + SIGCOMM2003。EI 本体 0 专节，四态=增。

## r1579A-2 · 在线备份报错先分"文件在变"与"库已坏"：抖动等安静再试，上限三次
（全文见 `references/knowledge-base.md` §r1579A-2，本行仅留路由）

- 要点（来源：docs.openclaw.ai `releases/2026.12.18`，46,131 词，2026-12-24 r1579A 一手实拉；逐串命中 `retry when it settles` / `tries up to three times when logs change` / `hot rollback journal`）：热备失败时，"文件在变"和"库坏了"处理方式相反。判据——**① 先分类**：快照后被改动 → 重试；读不了/结构错 → 停服务修复，重试无意义；**② 重试有上限**（正常在线捕获最多三次），到上限仍被活动打断就**等它安静再试**，不是继续加压；**③ 有些副本在准备阶段遇日志变化仍然中止**（保留 database artifacts、处理 hot rollback journal 的），这是设计使然，别加无限重试；**④ 报告要写清"这次是抖过去了"还是"真坏了"**。反例：备份报错就当库损坏去修，或无限重试写满磁盘。**提升层：工作流（失败分类与退避）／工具（热备重试策略）**。触发词：在线备份失败、日志在变、重试三次、等安静、热回滚日志。
- **r1589C-2** 一次性本地 agent 超时：保留已完成答案，但退出码必须非零并提示先查已完成（来源：openclaw releases 2026.12.19 §Security and Privacy+Other Bug Fixes；逐串命中 `Keeps the finished answer when a one-time local agent run times out waiting for commands.` / `The command line still reports the timeout and warns that results are missing.` / `Check what completed before rerunning commands.`）→ 全文见 `references/knowledge-base.md` §r1589C-2；本行仅留路由。
- **r1590A-2** 网络切换后「就绪」的 socket 要主动探活：15 秒无消息即重连（来源：openclaw releases 2026.12.8 §Native Apps；逐串命中 `Fixes Android Gateway connections appearing ready while silently dropping traffic after a network change.` / `reconnects if no message arrives within the normal 15-second timeout.`）→ 全文见 `references/knowledge-base.md` §r1590A-2；本行仅留路由。
- **r1590C-4** 取消或超时后迟到的 DNS 完成不得再发起 HTTP 或写缓存（来源：openclaw releases 2026.12.8 §Browser and Computer Use；逐串命中 `Fixes SearXNG web searches hanging past caller cancellation or `tools.web.search.timeoutSeconds` during slow endpoint DNS resolution, preventing late DNS completions from starting HTTP requests or writing cache entries.`）→ 全文见 `references/knowledge-base.md` §r1590C-4；本行仅留路由。
- **r1591A-3** 一次性运行正常退出：先等同作用域的台命令跑完（原 deadlines 内）再清理，不碰独立服务与被收养会话（来源：openclaw releases 2026.12.8 §Other Bug Fixes；逐串命中 `Fixes one-shot `openclaw agent --local` runs terminating in-flight background `exec` commands on normal exit, waiting for same-scope commands to finish within their existing deadlines before cleanup while leaving independent services and adopted sessions untouched.`）→ 全文见 `references/knowledge-base.md` §r1591A-3；本行仅留路由。
- **r1591B-3** 重启恢复要宽进严告：会话库忙时也多恢复一些，确实恢复不了（缺重启历史）就明确显示「中断」提示（来源：openclaw releases 2026.12.11 §Updates and Maintenance；逐串命中 `Helps more active chats resume after a Gateway restart when the session database is busy. Chats that cannot resume because restart history is missing now show an interruption notice.`）→ 全文见 `references/knowledge-base.md` §r1591B-3；本行仅留路由。
- **r1591B-5** 修完旧会话别抢着重开数据库：句柄重开太早会让整次更新回滚，要等修复落定（来源：openclaw releases 2026.12.11 §Updates and Maintenance；逐串命中 `Fixes updates rolling back when Doctor tried to reopen the agent database too soon after repairing older sessions.`）→ 全文见 `references/knowledge-base.md` §r1591B-5；本行仅留路由。
- **r1592B-5** 服务端要的等待比剩余重试预算还长就别硬重试：提前停手，改走 fallback（来源：openclaw releases 2026.12.12 §Memory（PR #222204）；逐串命中 `asks for a longer wait than the time left for retries / Search can try its fallback instead`）→ 全文见 `references/knowledge-base.md` §r1592B-5；本行仅留路由。
- **r1592C-3** 任务恢复后 run ID 会变：按原始 task ID + 精确会话身份找最新 run，且只许查自己有读权的留存 run（来源：openclaw releases 2026.12.12 §Plugins and Integrations（PR #217207）；逐串命中 `even if the run ID changes / requires the original task ID and exact session identity / retained runs in sessions they own and can read`）→ 全文见 `references/knowledge-base.md` §r1592C-3；本行仅留路由。
- **r1593A-5** 明确被拒的查询停止自动重试，除非服务端显式要求再试（来源：openclaw releases 2026.12.15 §Web UI（PR #215066）；逐串命中 `stops retrying invalid or denied chat lookups unless the Gateway asks it to try again`）→ 全文见 `references/knowledge-base.md` §r1593A-5；本行仅留路由。
- **r1593B-3** 召回超时降级：跳过多余历史拷贝，报告被跳过的查找或缺失的 pinned index（来源：openclaw releases 2026.12.15 §Memory（PR #221895）；逐串命中 `When Knowledge recall runs out of time, OpenClaw skips unnecessary chat history copies and reports skipped lookups or a missing pinned index instead of another timeout`）→ 全文见 `references/knowledge-base.md` §r1593B-3；本行仅留路由。
- **r1593C-4** IMAP watcher 对超 1 MiB 邮件告警并跳过，原件留邮箱不自动重试，让后续邮件先进来（来源：openclaw releases 2026.12.15 §Automations and Scheduling（PR #223830）；逐串命中 `The IMAP watcher warns and skips messages reported over 1 MiB so later mail can arrive, leaving the originals in your mailbox without automatically retrying them`）→ 全文见 `references/knowledge-base.md` §r1593C-4；本行仅留路由。
- **r1594A-2** 配置改动保存后不影响活动设置也要确认成功，不能拖到 CLI 超时（来源：openclaw releases 2026.12.15 §Updates and Maintenance（PR #223967 / #219287）；逐串命中 `confirms saved configuration edits that leave active settings unchanged / instead of letting the CLI time out`）→ 全文见 `references/knowledge-base.md` §r1594A-2；本行仅留路由。
- **r1594B-1** 可选严格循环检测抓「乱序重复行」，重复恢复可从已保存工具结果再试一次（来源：openclaw releases 2026.12.15 §Models and Providers（PR #217857 / #217861）；逐串命中 `catches repeated lines even when their order changes / try once more from saved tool results / repetitionGuard / repetitionRecovery`）→ 全文见 `references/knowledge-base.md` §r1594B-1；本行仅留路由。
- **r1595A-2** 非法 agent ID 直接报错，不许静默回落 main（否则会删错它的 transcript）（来源：openclaw releases 2026.12.12 §Updates and Maintenance（PR #221761）；逐串命中 `Rejects invalid agent IDs such as --- / instead of silently selecting main and risking deletion of its transcripts`）→ 全文见 `references/knowledge-base.md` §r1595A-2；本行仅留路由。
- **r1595C-3** 服务器要求等待超过重试上限：直接报错，别提前重试（来源：openclaw releases 2026.12.12 §Other Bug Fixes（PR #221972）；逐串命中 `retrying too soon when a server asks OpenClaw to wait longer than the retry limit allows / The request returns an error instead`）→ 全文见 `references/knowledge-base.md` §r1595C-3；本行仅留路由。
- **r1596A-4** 重试防重靠回执 ID：同输入复用同一请求 ID；回执可能丢就在首次调用先带 ID（来源：openclaw releases 2026.12.18 §Memory（PR #223149）；逐串命中 `To retry without creating a duplicate, reuse the ID from the receipt with identical input. If the receipt might be lost, supply an ID on the first call and reuse it`）→ 全文见 `references/knowledge-base.md` §r1596A-4；本行仅留路由。
- **r1596B-5** 失败计数按「原因」重置：换个措辞的同一拒绝不重置计数、也不触发额外告警（来源：openclaw releases 2026.12.18 §Automations and Scheduling（PR #223197）；逐串命中 `displayed failure count restarts when the cause changes / New wording for the same refusal does not reset the count or trigger an extra alert`）→ 全文见 `references/knowledge-base.md` §r1596B-5；本行仅留路由。
- **r1597A-6** 模型请求前被临时阻塞才自动重试：3 次、间隔 2 分钟（来源：openclaw releases 2026.12.18 §Web UI（PR #228039）；逐串命中 `Retries an Activity recap up to three times at two-minute intervals if busy plugin storage blocks it before the model request. You don’t need to send another message.`）→ 全文见 `references/knowledge-base.md` §r1597A-6；本行仅留路由。
- **r1599A-5** 可选记忆与知识查找合计等待封顶 1 秒/回合（含重试），超时就无上下文作答（来源：openclaw releases 2026.12.12 §Memory（PR #219440）；逐串命中 `Limits the combined wait for optional project memory and Knowledge to one second per chat turn, including retries.` / `If a lookup takes longer, the model may answer without that context.`）→ 全文见 `references/knowledge-base.md` §r1599A-5；本行仅留路由。
- **r1599B-4** 秒断重连要退避；连接稳定后才恢复「立即重试」（来源：openclaw releases 2026.12.12 §Native Apps（PR #193285）；逐串命中 `Android spaces out reconnect attempts when the Gateway repeatedly connects and drops within seconds.` / `After a stable connection, it still retries immediately.`）→ 全文见 `references/knowledge-base.md` §r1599B-4；本行仅留路由。
- **r1600A-5** 多库联合检索一损俱损：任一库检索失败就不返回部分结果并终止本次运行（来源：Dify docs 2026-12-25 实拉 https://docs.dify.ai/en/cloud/use-dify/nodes/knowledge-retrieval-v2.md；逐串命中 `If retrieval fails for any selected knowledge base, the node returns no partial results and the current run stops`）→ 全文见 `references/knowledge-base.md` §r1600A-5；本行仅留路由。
- **r1600C-3** 停用外援是可逆的停新闸：新调用与在飞节点失败但已发出的任务可继续跑，重启用不必重新发布（来源：Dify docs 2026-12-25 r1600-C 实拉 https://docs.dify.ai/en/cloud/use-dify/build/new-agent/external-agents.md；逐串命中 `Until you enable it again, its nodes fail in published apps and in runs already under way` / `Tasks already sent can keep running` / `Once you enable it again, its nodes work as before, with no need to republish`）→ 全文见 `references/knowledge-base.md` §r1600C-3；本行仅留路由。
- **r1600C-5** 知识库请求到限流后 agent「带空结果继续」而不是失败：这是静默降级为无检索作答（来源：Dify docs 2026-12-25 r1600-C 实拉 https://docs.dify.ai/en/cloud/use-dify/build/new-agent/build.md；逐串命中 `Each search counts toward it, and once it's reached, the agent carries on without the results instead of failing`）→ 全文见 `references/knowledge-base.md` §r1600C-5；本行仅留路由。
- **r1602C-5** 校正 Code 节点输出上限：现行官方表为 String 400,000 字符、数字 ±9,223,372,036,854,775,807、小数 20 位、`object` 内嵌套对象 3 层（数组不计）、三类数组各 500 项；旧 r1025B 的 5 层/30/30/1,000 已过时并同步改正；沙箱阻止文件系统访问与系统命令，仅预装包可 import（集外运行时失败）（来源：Dify docs 2026-12-25 r1602-C 实拉 https://docs.dify.ai/en/cloud/use-dify/nodes/code.md；逐串命中 `3 levels (arrays don't count)` / `500` / `blocks file system access and system commands` / `Imports outside that set will fail at execution time`）→ 全文见 `references/knowledge-base.md` §r1602C-5；本行仅留路由。

## r1617B-1 · 异步写入先落服务端意图与回执：pending≠失败、取消轮询≠取消写入；首 accept 冻结元数据，恢复只走只读 resume，终止回执无墓碑不 TTL（来源：BuilderIO/agent-native `docs/provider-write-queue.md`，SHA `d390a7faae4f40e4e166a3a3b33573b61317b81b`）
- **★持久意图与幂等身份**：共享队列持久化 caller-scoped intent + receipt，重试沿用同一幂等身份；`enqueueProviderWrite` 的 `metadata` 仅收非秘密、服务器自有数据，随首个接受意图保存并传给执行/对账 handler，重复 enqueue 即使重试上下文变了也保留原 metadata，且 metadata 不进输入幂等；省略传 `undefined`、显式 JSON `null` 仍是 `null`；handler 校验其形状并单独检查当前授权，绝不持久化 provider token 或已解析凭据。结构化幂等比 JSON 对象时忽略属性插入顺序、保留数组顺序。
- **★轮询与恢复边界**：`waitForProviderWriteResult` 用显式 `_providerWrite` 标记识别排队结果（普通 action 结果自带 `progress` 不受影响）；marked 写入开始轮询后，resume 回调可返回 `{progress, result?}`，只有带 result 的 completed receipt 才解析成原 action 结果；永久 access/contract 拒绝仍抛原错。pending progress 可继续给调用方看但不发共享失败通知；一旦 pending error 结束该 waiter，不后台轮询、不自动重放；显式恢复需把先前 progress 经 `_providerWrite` 传入并给只读且有授权的 resume 回调。只有已验证 completed receipt 才刷新已挂载 `useActionMutation` owner 注册的 query；owner 卸载、QueryClient 替换或 session-scope 变更即丢弃注册；owner 销毁/刷新页面后按常规加载 query，未观察到回执的远端完成客户端不知道。
- **★回执保留与完成通知**：终态回执身份、已接受输入与结果当前永久保留，不自动过期/修剪；pending/不确定意图也不自动剪。想加 TTL/压缩必须先有持久 tombstone 同时保住 caller-scoped 去重与显式结果过期语义——删幂等身份会让旧重试重发写，只删结果会让已完成重试读不到。完成效果保留持久通知义务直到 user-scoped action-change marker 保存；bounded worker 重试 marker 投递时不调用 provider handler、不占 provider 容量；发布 `${appId}:provider-write-completed`（source `provider-write-worker`），回执暴露 `notification: "pending"|"published"`；marker 失败保留完成结果、报 typed notification error 并保持 scope 排期，重试可重复 refresh 事件但绝不重放已完成 mutation。
- **判重与提升层**：`enqueueProviderWrite` / `waitForProviderWriteResult` / `_providerWrite` / `provider-write-completed` / `registerProviderWriteAuthorizer` 全库 0；与 r1596A-4（回执 ID 重试）互补（那条是模型工具层，本条是应用写入队列协议）。**提升层**：工具（写入队列/回执）／工作流（恢复不重放）／可复用 Skill（pending 与失败分流）。触发词：provider write queue、enqueueProviderWrite、waitForProviderWriteResult、_providerWrite、completed receipt、terminal receipts、notification pending、provider-write-completed、action-change marker。
- **r1586A-4 / r1587B-6 / r1587C-5 / r1589A-1 / r1589B-1** 旧 worker 失效、follow-up 补齐、长会话摘要归因、重启等待与备份续跑（历史路由合并）→ 全文见 `references/knowledge-base.md`。

## r1618B-1 · Runner 恢复测量：connected≠ready≠recovered；按 outage_id 精确链键，缺行不是成功，recovered 与 give-up 并存记 conflict（来源：omnigent-ai/omnigent `docs/runner-recovery-measurement.md` SHA `4c6187cd7faa1b6676a630e57615b9ad3f7441cf`，2026-12-26 r1618-B 经 GitHub MCP 实拉；逐串命中 `runner_stream_transport_lost` / `runner_stream_recovered` / `runner_stream_recovery.v1` 全库 0）
- **★事件语义**：`runner_stream_connected` 只是 HTTP stream 被接受（非 readiness）；`runner_stream_ready` 是首次消费到 `session.heartbeat`（初始 ready 不算恢复）；`runner_stream_transport_lost` 开一次 outage（带 `outage_id/runner_id/stream_ready/intentional_stop/grace_s`）；`runner_stream_recovered` 每个 outage 最多一行，仅重试消费到首个 heartbeat 后写（`recovery_evidence='stream_heartbeat'/outage_s/recovery_attempt`）；`runner_stream_disconnected` 是 give-up。
- **★测量规则**：join 键固定 `workspace_id+source+session_id+runner_id+outage_id`，不能用 turn/hostname/app_version 或最近时间；缺事件不算成功，recovery 与 give-up 同时出现记 conflict；outcome 分 `recovered_stream` / `terminal_no_recovery` / `unresolved_observed_loss` / conflict。lower bound 只计 clean recovered，upper 含 conflict/unresolved；`outage_s` 是 transport 恢复延迟不是 turn 延迟。`host_frame_handler_failed` 按 `frame_kind` 分组，host-wide 可无 session/turn，用 `request_id/frame_kind/host_id/error_type/elapsed_ms`。提升层：工具（恢复率口径）／工作流（故障测量）／可复用 Skill（事件链对账）。触发词：runner_stream_transport_lost、runner_stream_recovered、recovery_evidence、outage_id、terminal_no_recovery、unresolved_observed_loss。全文见 `references/knowledge-base.md` §r1618B-1。
