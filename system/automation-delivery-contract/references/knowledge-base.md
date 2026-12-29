# 定时任务投递契约

**一句话结论：投递是"有状态的送达"，不是"跑完就算发了"——四态分开报、空结果抑制、Unknown 不重放、结果只落目标会话，四件事缺一件就会出现"重复两份"或"看着跑了其实没送"。**

> **[kb-split-v2] 2026-12-26 两层索引改造**：原有 91 节 / 143151 B 正文已**逐字外置**到 `kb/` 下 3 个分片（单片 ≤60000 B，节不被切断），本文件只保留原始说明 + 分片索引。查法：先在本表定位片号 → `Grep` 该片 → 读 1 节。原文字未改、只换路径。

## 分片索引

| 片 | 文件 | 节数 | 字节 | 首节 | 末节 |
|---:|---|---:|---:|---|---|
| 1 | `kb/001.md` | 39 | 59,299 | r1390B-1 · 投递四态分开报：Delivered 只代表对方收到，空白目的地≠关闭投 | r1419C-2 · 写前提案新鲜度与回滚回报（同来源，38,078 B；逐串命中 `pre |
| 2 | `kb/002.md` | 33 | 59,332 | r1420A-1 · 告警按事故聚合 + 投递失败≠执行失败（来源：docs.opencla | r1587C-2 · 切换投递通道要清掉旧目的地——切到 webhook 先填 URL，切回 |
| 3 | `kb/003.md` | 19 | 24,418 | r1587C-7 · 环境不满足任务要求就报原因，不许换到更宽松的环境里跑（来源：openc | r1611B-3 · 长 webhook 三段式：按分隔段截断不硬切、总览压轴（overvi |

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

## r1451B-2 · 异步委托的交付三件套：产物 + 复现包（代码与数据源）+ 复核过的报告，进出站都要自动检查（来源：arXiv 2612.26727《An Email-Based Marine Data-Science Agent》，2026-12-16 提交，七周试点 18 名用户 / 144 个请求 / 65 个会话，2026-12-19 r1451B 实拉；逐串判重 `2612.26727` 0 · `复现包` 0 · `repro pack` 0 · `复核 agent` 2 处指代码复核角色，非同轴）
- **★入口零安装本身就是设计**：用户只用普通邮件提需求，不用装东西、不用培训——异步、可排队、不占人时间。七周 18 人 144 个请求（65 个会话），答 143 个，中位 **13 分钟**，累计 LLM 成本约 **205 美元**。
- **★每次交付固定三件，缺一件只算"结果"不算"可复核结果"**：①结果文件；②**复现包（repro pack）——代码 + 数据源**；③较大分析后附 PDF 报告，且报告先过**独立复核 agent**。执行在沙箱内。
- **★进出站都要自动检查**：入站请求与出站邮件都过检查，对应数据安全、知识产权、结果正确性三类担忧；这三类不能只靠"人看一眼"。
- **判据**：任何异步/无人值守委托的交付清单写死三件套；复现包必须能让第三方只靠它复跑；报告未经独立复核不得直接出站（复核者与生成者不是同一次会话）。
- **提升层**：工作流（交付契约）/ 可复用 Skill（三件套清单）。触发词：复现包、repro pack、异步委托、复核 agent、进出站检查、沙箱交付。

## §r1566C-1 · 定时任务能力面创建时冻结，运行取"快照 ∩ 现行策略"的更窄者；无人值守须创建时与运行时都免审批（全文见 `references/knowledge-base.md` §r1566C-1，本行仅留路由）
- 要点：**权限快照是天花板、策略只能下压**；**需要审批的动作直接拒绝而非挂起**；**访问丢失要停手并报恢复方式**；**toolsAllow 带不过去就拒绝创建并点名**。提升层：工作流／可复用 Skill。

## r1580C-3 只给“读已安装技能”权限就够跑技能，不必开通用文件访问
- 见 references/knowledge-base.md §r1580C-3（按技能包授权而非按目录；禁用技能在读取层不可用）。
 · 投递目的地只许单一权威主体改写：非 owner 的私信不得改变保存的目标（来源：同上，逐串命中 `Keeps the saved reminder destination when someone other than the single configured Slack owner sends a direct message` / `An incorrect destination also stays saved until the owner sends a new direct message` / `Allowing everyone disables this protection`）

- **★“谁来改路由”比“路由对不对”更要紧**：提醒/报告的保存目的地（哪个 DM、哪个频道）只允许**配置里的那一个 owner** 改写；其他任何人给机器人发私信，**都不能把它改成自己的会话**——否则任何人都能把通知流引到自己手上（信息外泄 + 原接收者静默失联）。
- **★错误目的地也不自动纠正**：目的地一旦错了，仍保持保存，直到 owner 再次发私信为止。→ 判据：宁可继续发错，也不要被第三方“顺手修正”；发现错误应由 owner 显式改。
- **★“允许所有人”是开关，不是默认**：一旦配置成 everyone，这层保护整体失效——所以它必须是一个显式、可审计的策略位，不能隐含在“谁先发消息谁被采纳”的实现里。
- 通用化到 agent 场景：任何“从最近一次交互推断目标”的设计（报告发给谁、审批发给谁、会话绑哪个项目），都要有一个**权威主体**，其余输入只能读不能改。
- **提升层：工作流（投递路由的权威归属）／工具（目的地写入权限）**。触发词：提醒目的地、owner、DM、路由改写、投递目标、策略开关。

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
