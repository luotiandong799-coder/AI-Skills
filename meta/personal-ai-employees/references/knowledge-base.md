# personal-ai-employees 细则下沉（SKILL.md 正文预算内留索引行，原文在本文件）

## r1219H · 竞争消费者：多 worker 挂同一队列，吞吐上去了但顺序与幂等要自己兜（OI · 2026-12-10 实拉，≥2 独立域一手交叉，3 独点；全文见 `references/r1219H_竞争消费者模式.md`）
- **★模式与硬前提**：N 个独立消费者从同一队列取消息，每条只交给一个可用消费者 → 横向扩展、容错、吸收突发（ediverse 逐字「throughput ×3」）。但 jandaris 逐字「works only when messages are independent or partitioned, processing is idempotent and scaling respects the slowest downstream dependency」；严格全局顺序时「competing consumers are usually the wrong optimization」。→ 判据：上多 worker 前先证明消息可独立/可分区且 handler 幂等，否则并行只会放大重复业务结果。
- **★接收模式决定交付语义**：Microsoft Service Bus 逐字——`Receive and delete` 是 at-most-once（消费者收到后崩溃会丢消息）；`Peek lock` 是 at-least-once（锁超时/abandon 后重投给同一或另一竞争消费者，崩溃未 complete 会重启重投），重复需额外去重。→ 判据：选模式=选「允许丢」还是「允许重」；后者必须配幂等键（接 §幂等消费）。
- **★保序与扩缩**：需要顺序时用 session/message group，session id 作分区键且限制组内并行；扩缩按队列年龄与吞吐而非仅消息数，并 cap 实例数保护下游 API/库。生产检查单=jandaris 六条（handler 幂等/只在需顺序处分区/并发上限=下游容量/测队列年龄与锁丢失/故障重试重放路径/业务标识跨系统可查）。→ 报四件：消息边界与独立性、交付语义、保序粒度、并发上限依据。与 §r743B Outbox/§CQRS 分工：那些管写与发同事务、读写分离，本条管同一队列上的多消费者并行。
- 来源：Microsoft Learn《競爭消費者模式》（使用时机/不适用/Well-Architected 三支柱）；Microsoft Learn《Service Bus queues, topics, and subscriptions》英文全文（FIFO 给竞争消费者/load-leveling/pull-based/receive-delete vs peek-lock 语义）；jandaris《Competing Consumers: Scale Integration Workers Safely》（六条生产检查单/扩缩按队列年龄/cap）；ediverse《Competing Consumers》词条（EIP 著录 Hohpe & Woolf 2003/noisy ordering caveat）。均 2026-12-10 逐字。

## r1346C-2 · 身份只在入口解析一次：一个事件一个答案，接收者与投递者分开算（来源：同上 `gateway/AGENTS.md`，SHA `e131239b9e9a8f43242c2375aa095f4b4b9f37b5`；逐串命中 `One identity per inbound event, canonicalized FIRST` / `answers "which bot received it / who may admit it / where does it run" ONCE per event and pins a frozen RoutingIdentity on the source` / `Never derive a second answer next to the identity; extend the object` / `an unresolved identity ... is dropped with one WARNING ... never keyed into agent:main` / `_intake_adapter_for(source) is the bot that RECEIVED the event` / `_delivery_adapter_for(source) is the bot that ANSWERS` / `Never read self.adapters[platform] for a source; never add a third resolver`；全库 `RoutingIdentity` 0 / `_delivery_adapter_for` 0）

- **★一个入站事件、一次身份解析、一个冻结对象**：入口处一次回答三个问题——**哪个 bot 收到、谁能准入、在哪跑**——把结果钉在来源上（对下游不可见）。所有派生键（会话键、授权归属、运行档、投递档）**只准读这个对象**；需要新信息就扩展它，**绝不在旁边再算第二份答案**。
- **★解析不出来就丢弃并留一条告警**：身份未解析时**不要**"先键进默认 agent 再说"——那会把别人的会话并进你的主档；宁可丢弃一次并记 WARNING，也不要猜。
- **★"谁收到"与"谁回答"是两个适配器**：接收适配器管准入（忽略的频道、转发前置、重投仍活的事件）且**判不出来就 fail-closed 到 None**；投递适配器管回哪条通道（收到者优先，否则唯一持有该档的 bot）。**绝不按"平台"直接取全局适配器**，也绝不加第三个解析器。
- **★身份要跨进程活下来**：会话恢复/心跳恢复/插件注入/后台事件这类"从持久态复活"的路径，必须按来源记录**重新钉身份**再投递；没有可钉身份就**不投**（绝不用默认 bot 兜底）。
- **★判据**：多 bot/多档环境下"消息回错人""会话串档"，先查有没有第二次身份派生；写测试时把身份矩阵（谁收到/谁准入/谁投递）当不变量断言。**提升层**：工作流（多 bot 路由）+ 工具（身份对象）。与 r1346A-2 分工：那条管注入落点，本条管"这条消息属于谁"。

## r1539C-2 · 定时巡检从"心跳"迁到"任务"时真正会坏的四件事，以及 scratch 不是日程表（来源：docs.openclaw.ai `gateway/heartbeat.md` `.md` 端点 6,638 B，2026-12-22 r1539C 实拉；逐串命中 `Periodic check-ins are ordinary automation jobs` / `This upgrade changes the database, so an older Gateway cannot use it afterward` / `an update can be sent more than once, and a job without a delivery target still runs` / `if a heartbeat used a model outside the agent's modelPolicy.allow, Doctor removes the override and names the job` / `OpenClaw does not read this file` / `backups/heartbeat-migration/` / `Fix it and rerun Doctor. Do not delete it by hand` / `It skips a run when its notes are empty` / `The model reads it on every run` / `Add --expected-revision <n> to refuse the write if the scratch changed` / `Do not put secrets in scratch` / `Scratch does not schedule work` / `A check that returns NO_REPLY sends nothing` / `record_result`）

- **★迁移不是换配置项，是换存储形态**：旧"心跳"设置会被 Doctor 转成**普通定时任务**（可改/可停/可删）；**这是改数据库的升级，旧版网关此后读不了**。判据：**升级前留一份可验证的备份**，回滚是"把备份恢复到独立 state 目录"，不是原地降级。
- **迁移后必须核的四件事**：① **同一条更新可能被重复投递**；② **没有投递目标的任务照样会跑**（跑给你看不见）；③ **模型覆盖若不在 `modelPolicy.allow` 里会被移除并点名**；④ **旧的心跳提示文件不再被读取**，已备份到 `backups/heartbeat-migration/`。判据：**迁移完先看这四条，再谈"行为没变"**。
- **转换失败要"修好再跑"，不许手删**：Doctor 会点名那个没转成功的设置或 `tasks:` 块，`--lint` 报 `heartbeat-file-migration-blocked`；**别手工删掉障碍项**（删了等于丢任务）。
- **★scratch 是"每次运行都读的私有小抄"，不是日程表**：它不排程（要周期就单独建任务）；`--set`/`--file` 是**整段替换**；加 `--expected-revision <n>` 才能在并发下拒绝覆盖；**agent 能改自己任务的 scratch**，所以**常驻指令要写进 prompt（`--message`）而不是 scratch**，否则会被它自己覆盖；**别放密钥——模型每次都会看到**。
- **静默成功是合法结果**：巡检没事时回 `NO_REPLY` 就什么都不发；要留痕用 `record_result`（记结果不发消息）。判据：**"没消息"不等于"没跑"**，要查任务历史而不是等通知。
- **手动唤醒有前提**：无目标地请求"下一次心跳"会**加入本会话的下一个计划任务**，**会话没有任务时直接失败**。判据：**先确认会话里真有任务再唤醒**。
- **提升层**：工作流（定时巡检的迁移与静默契约）。

## r1540B-2 · Webhook 幂等只在"跑完后 5 分钟内 + 未重启"有效，唤醒动作不在保护范围（来源：docs.openclaw.ai `gateway/config-hooks.md`（23,371 B），2026-12-23 r1540B 实拉；逐串命中 `Results are remembered for 5 minutes after the run ends. A Gateway restart clears them, so a retry after that can start a second run` / `A retry returns the first result only if the token, path, message, and routing are the same` / `Keys can be up to 256 characters` / `Items after the first 200 are dropped with a log warning` / `Wake actions have no such protection and are sent again` / `Runs with the same session key happen one at a time, even in isolated mode. With a fixed defaultSessionKey, a long run can cause later requests to time out with 503` / `A run that fails after it was accepted still returns HTTP 200` / `allowUnsafeExternalContent ... sends the content without marking it as external`；全库 `5 minutes after the run ends` 0 · `wake not protected` 0）

- **★幂等有效期是"跑完后 5 分钟"，重启即清零**：同键重放需 token、路径、消息、路由全同才返回首次结果；**网关重启后同键会再跑一次**。→ 判据：外部系统"超时后重试"不能只靠入口幂等，窗口之外必须自带业务去重键。
- **★扇出有硬上限，且只护 agent 不护唤醒**：`forEach` 单次最多 **200** 条，超出直接丢弃只记警告；重放同批时"已受理的 agent 运行"不重启，但 **wake 动作会重发**。→ 判据：批量事件先拆批；用 wake 做通知时不要假设去重。
- **★同一会话键串行**：同 `sessionKey` 的运行一次只跑一个；固定 `defaultSessionKey` 时长任务会让后续请求等成 **503**。→ 判据：高频入口用隔离会话或按事件生成键，别共用一个固定键。
- **★"受理后失败"仍是 HTTP 200**：结果看 `completion.status`（`ok/error/skipped`），投递看 `delivered`/`deliverySuppressedReason`；`allowUnsafeExternalContent: true` 等于放弃"外部内容标记"，别为省事打开。
- **判重**：与 `ei-reliability` §幂等键作用域、`wb-flow-automation` §n8n Idempotency 分工：那些管键怎么生成与请求体一致性，本条管**记忆窗口、重启失效、扇出上限与唤醒不幂等**，重叠约 35%。
- **提升层**：工具（入口契约）／工作流（重放兜底设计）。触发词：5 minutes after the run ends、restart clears idempotency、forEach 200、wake not protected、same session key 503、accepted still 200。

## r1542A-3 · 什么时候值得单开一个 agent：三条门槛 + 四条装配项；装别人的模板只装"设置"不装"历史"（来源：docs.openclaw.ai `concepts/agents-and-templates`，6,246 B，2026-12-23 实拉）
- **★单开 agent 的三条门槛**（官方原文三条，缺一条就用现有 agent）：① **同一份活反复要、每次都得重新讲一遍背景**；② 它有自己的指令/工具/日程，而别的工作不需要这些；③ **希望它在这件事上学到的东西不要污染主 agent 的记忆**。→ 判据：**"一次性任务不配拥有自己的 agent"**（原文 `A one-off task does not need its own agent. Ask the agent you already have.`）；第三槛是分水岭——为了隔离记忆而分家才有长期收益，只为了"看起来专业"分家只会多一份要维护的指令文件。
- **★一份工作由四样东西定义，缺一件就不是"上岗"而是"临时客串"**：Instructions（`AGENTS.md` 说做什么、产出什么、不许碰什么、什么时候先问）／Skills（工作区 `skills/` 里只有它能看见的步骤）／Plugins 与 MCP（工具，可被 tool policy 限权）／Automations（排期）。→ 判据：开工前四格都填上；只写 Instructions 不给排期与工具面，等于每次都要人肉叫醒。
- **★模板带的是"设置"不是"历史"**：Template 可以带指令、工作区文件、技能、插件、MCP、自动化，**不带记忆、会话、凭据**；需要密钥的设置写环境变量引用。装别人的模板 = 建一个普通 agent，**不会跟随模板后续更新**，同一个模板装两次会建出两个 agent。→ 判据：装前先看它的 skills/plugins/MCP/automations 清单与 `SOUL.md`，有 flag 要显式确认；命令行先 `--dry-run --json` 预览再装；发布侧 agent 自己不能发布（`The agent cannot publish for you`），人对人负责。
- **判重**：`agents-and-templates` 路径全库 0 命中；"单开 agent 三门槛""模板不带记忆/不跟随更新"均 0 命中。与 r1219 系列（泳道契约、并发上限、allowAgents）分工：那批讲**分家之后怎么协作**，本条讲**该不该分家**。
- **提升层**：工作流（编制决策）／可复用 Skill（新员工上岗四格检查单）。

## r1550B-3 · 存储类报错后先判"是不是已经写进去了"，再决定重试：dead-letter 不重放、endpoint 被替换要重发（来源：docs.openclaw.ai `gateway/troubleshooting/agent-replies-and-control-ui`，11,603 B，2026-12-23 r1550B 一手实拉；逐串命中 `Session entry committed` / `saved a session entry, but the turn may not have finished` / `Session delivery: entry <id> was dead-lettered and moved to failed` / `will not be retried` / `Session delivery endpoint was replaced` / `The target session was reset, replaced, or archived` / `OpenClaw does not rerun the failed run for you` / `Do not run full database compaction while agents are working` / `/new` and `/compact` do not repair the history / `This message alone does not prove disk exhaustion`）
- **★三种"看起来失败"要分开处理**：`Session entry committed`＝会话记录已存但该轮可能没跑完 → **先看工具/命令结果再重试**；`dead-lettered and moved to failed`＝已落死信队列**不会再投**，重发前先确认对方是否已处理了一半；`endpoint was replaced`＝目标会话被重置/替换/归档 → **需要就重发**，不是失败。
- **★存储报错按文案分流**：`database is locked`→退避重试；`database or disk is full`→先腾空间；`readonly database`→查权限与挂载；`disk I/O error`→**单凭这句不能断定磁盘满**，先查健康度。`SQLITE_FULL` 且 `retryable=false` 时先核"是否其实已经保存"，别盲重试。
- **★两条禁令**：agents 在跑时**不做全库压缩**；历史读不出来时 `/new`、`/compact` **都修不好**，得走 `doctor --fix` 或从备份恢复。
- **提升层**：工作流（失败后重试纪律）／工具（诊断分流）。触发词：Session entry committed、dead-letter 不重放、endpoint replaced、SQLITE_FULL、别边跑边压缩。

## r1552B-3 · 员工记忆默认"只记本会话"，跨会话回忆与元数据都得显式打开（来源：docs.langflow.org `memory-base`，33,777 B HTML，2026-12-23 r1552B 一手实拉；逐串命中 `per-flow vector store that automatically ingests conversation messages after each flow run` / `Only memory bases attached to the current flow are listed` / `If empty, no results are returned` / `Default: 5` / `only chunks from the current session_id are returned` / `Disable to search across all sessions ingested into this memory base` / `each row includes a _score field`）

- **★写入是自动的、检索是受限的**：每条流程跑完**自动**把对话消息写进该流程专属的向量库（per-flow，不是全局大库）；检索时**默认只返回当前 `session_id` 的片段**——跨会话回忆要把"按会话过滤"**主动关掉**。→ 判据：抱怨"它记不住上周的事"多半不是没存，是默认挡在会话边界内；反过来，关掉过滤就等于让旧会话内容进当前上下文，隐私与串味风险自己担。
- **★元数据默认带、可关**：每行带 `session_id` / `sender` / `timestamp` 等，要判断"谁在什么时候说的"必须留着它；关掉只剩正文，事后无法归因。
- **★空查询不返回任何东西**：检索必须给查询串，别指望"给我最近的记忆"这种空参返回默认列表。
- **★库是流程私有的**：只列**挂到当前流程**的记忆库；默认 `top_k = 5`；带查询时每行附相似度 `_score`，可用于阈值裁剪。
- **提升层**：工具（记忆库参数与默认值）／工作流（写入自动、读取按会话收口）／可复用 Skill（"默认隔离、显式放开"的记忆边界）。触发词：memory base、per-flow、filter by session、session_id、top_k、_score。

## r1557A-2 · 换记忆后端是单向迁移：先过前置检查、中断要补跑、回切旧引擎不撤销已导入事实（来源：docs.openclaw.ai `releases/2026.12.18`（301,187 B HTML，2026-12-23 r1557A 一手实拉） 同页 `Memory` 段；逐串命中 `The switch stops if a restart is required or an agent with search enabled uses extra paths, exclusions, conversation search or unsupported note filenames` / `Original files stay in place` / `Restoring Memory Core does not undo imported facts` / `run Learn from Memory under Knowledge → Scribes for each unfinished agent` / `With search off, even dated notes excluded from indexing may be imported` / `Start again rechecks the source and skips memories already copied`）
- **★前置检查是硬闸不是警告**：有"待重启"未完成，或有启用搜索的 agent 用了额外路径/排除项/会话搜索/不支持的笔记文件名 → 切换**直接停住**，不进入半迁移态。
- **★原文件留原地 ≠ 可回退**：切换只换读取引擎、源文件不动，但**已导入的事实不会因切回旧引擎而撤销**（`does not undo imported facts`）。判据：换记忆后端按"数据迁移"立项，先备份状态，再谈切换。
- **★中断只补跑，不重来**：中断后若新引擎仍处于选中态，对**每个未完成的 agent** 各跑一次 Learn from Memory；重跑幂等——重查源、跳过已复制项；源记忆消失时报"有变更"，不当读错误。
- **★导入的语义边界要提前说清**：搜索关闭时，连被排除索引的带日期笔记也会被导入；相对时间（"today"）按笔记自身日期解释；日期待修正时保持 pending，且**旧导入不自动修**。
- → **提升层**：工作流（迁移前置检查／补跑／回滚边界）。触发词：Memory Core、Knowledge、Learn from Memory、restoring does not undo、pending import。

## r1557B-2 · 删除记忆要停在"结构边界"，删完还要重建索引（来源：docs.openclaw.ai `releases/2026.12.17`（68,535 B，2026-12-23 r1557B 一手实拉）；逐串命中 `deletion also stops at Markdown separators, top-level list items and memory markers` / `stop the local Gateway before previewing a deletion` / `Rebuild a memory index` / `Rebuilding restores search for text still in the file, not deleted notes, and may incur provider charges`）
- **★删除按结构边界收刀，不按字数**：忘记某段会话时，删除停在 Markdown 分隔符、顶层列表项、记忆标记处；空行分隔的下一段常被误删，所以预览前先停本地 Gateway。
- **★删完索引会残，必须重建才恢复检索**：`openclaw memory index --agent <id> --force`；重建只恢复**文件里还在**的文本，已删笔记不会回来，且可能产生 provider 费用。
- **判据**：删记忆是"改文件 + 重建索引"两件事；只删不建 → 检索静默变少，用户会当成记忆丢了。
- → **提升层**：工作流（删除边界与索引一致性）。触发词：forget session、Markdown separator、memory marker、memory index --force、重建索引计费。
