# 知识库镜像

> **[kb-split-v2] 2026-12-26 两层索引改造**：原有 62 节 / 121365 B 正文已**逐字外置**到 `kb/` 下 3 个分片（单片 ≤60000 B，节不被切断），本文件只保留原始说明 + 分片索引。查法：先在本表定位片号 → `Grep` 该片 → 读 1 节。原文字未改、只换路径。

## 分片索引

| 片 | 文件 | 节数 | 字节 | 首节 | 末节 |
|---:|---|---:|---:|---|---|
| 1 | `kb/001.md` | 30 | 59,178 | r1317B-1 · 日志有三种"不存在"：未落盘、半截尾、未收尾的回合不能混读（来源：Gi | r1349A-4 · 增量压缩的验收指标是「占用率」与「批量压缩触发次数」，不是省了多少 t |
| 2 | `kb/002.md` | 29 | 58,700 | r1350C-1 · 时间不是会话边界：不活动与日历时间永不轮转，只有显式命令切新会话，长历 | r1573A-3 · 续跑权归"拥有会话的运行时"：目录能看≠能续、外部 transcrip |
| 3 | `kb/003.md` | 3 | 3,640 | r1578B-2 · 旧索引项会挡住检索；修索引只收可验证者，验证不了的原样留档 | r1597A-5 · 配置文件缺失别归罪「手动改过」；旧会话过期下一条即新会话（来源：ope |

## r1322A-2 · 只记指针不记大对象：改动摘要活在宿主内存、会话释放即没；声明式交付只声明“文件还在原处”（来源：同上 `docs/subsystems/deliverables.md`，SHA `078c2f9ba90ac6e87d6ad22f77195f977c3cb671`，2026-12-14 r1322A 经 GitHub 工具实拉全文；逐串命中 `the summary that event announced is not in the log but is returned by `workspaceChanges.summary(sessionId, seq)` for the event's sequence until the Session is disposed` / `so a conversation reopened after a Host restart has no changed-files card for its earlier turns` / `A later event for the same turn replaces the earlier one, so a client keeps only the latest` / `Neither event reaches the model` / `True when the line comparison exceeded the plugin's `diffTimeoutMs` and every line is shown as replaced` / `@throws when a snapshot read fails for a live Session` / `A declared filesystem file whose current contents remain at its source path` / `appended once per successful final `present` result`；全库 `log-only` 0 · `会话释放` 0 · `只记指针` 0 · `声明而非复制` 0 · `惰性对比` 0）
- **★事件只存指针，大对象由服务现取**：`workspace/changes` 事件体只有 `{ turn }`，摘要用 `summary(sessionId, seq)` 按事件序号现取；差集用 `diff(sessionId, seq, index, signal)` 按文件下标懒算。→ 判据：**把整份 diff 写进日志 = 日志被展示数据撑爆，回放变慢**。
- **★生命周期跟着会话走，别假设“写进日志就等于永久可查”**：摘要只活到 Session 释放；宿主重启后重开的会话，**早期回合没有改动卡**。→ 判据：**宣称“历史改动随时可查” = 跨重启必打脸**；要留就另行落盘。
- **★同回合后发事件替换先前事件**：客户端只保留最新一条，避免一个回合出现两张互相矛盾的清单。→ 判据：**同回合叠加多份摘要 = 用户看到两份都像真的**。
- **★两个事件都不进模型上下文**：`deliverables/presented` 与 `workspace/changes` 都是 log-only，模型看到的是自己那次 `present` 的返回值，不是审计事件。→ 判据：**把展示事件当模型可见事实 = 上下文被重复计费且可能自相矛盾**。
- **★声明式交付只声明、不复制**：`PresentedFile` 的语义是“该文件当前内容仍在原路径”，每个回合**只对最后一次成功的 `present` 结果**追加一次声明；中间态 present 不进交付档。→ 判据：**把中间稿也记成交付 = 交付清单里混进废弃版本**。
- **★对比失败分两级**：超 `diffTimeoutMs` 降级为 `coarse`（整文件按“全替换”呈现）而不是报错；只有**活会话**的快照读失败才抛异常。→ 判据：**超时直接抛错 = 大文件永远看不了差**；**死会话也抛错 = 打开历史就崩**。
- **分工**：r1318B-1 管作用域例外登记、r1319C-1 管测量快照；本条管**log-only 事件与惰性服务的持久边界**，重叠约 20%。→ **提升层**：工具（事件存指针 + 服务按需算）／工作流（交付清单只认最终一次）／可复用 Skill（三问：日志里存的是指针还是对象、会话没了还算不算数、失败是降级还是抛）。触发词：log-only pointer、summary(sessionId, seq)、disposed session、latest replaces earlier、declared not copied、coarse fallback。

## r1322B-1 · 状态选择只有一个落盘窗口：下一次被接受的回合内 pre-step；取消不改日志，通知只在跨状态时发（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/plan.md`，SHA `7d3256ed398e49ef7437c6345347185443f9bd2f`，2026-12-14 r1322B 经 GitHub 工具实拉全文；逐串命中 `Because every session event is turn-enclosed, a user selection remains pending until the next accepted in-turn pre-step appends it before request derivation` / `A selection never forces continuation` / `a no-op when the target equals the logged-or-already-pending state` / `The only append point while an agent is running is a prepended `agent/pre-step` listener` / `Prompt admission happens before a turn and cannot append `plan/mode`` / `only when the last logged request header described the other state` / `An append failure cannot block the turn, and the selection remains pending` / `remains process-local and is lost if the process exits` / `an opposite pending selection was cleared; the logged state already matches` / `resume, fork, and compaction recover both from the log`；全库 `plan/mode` 0 · `回合内 pre-step` 0 · `选择落盘窗口` 0 · `进程内状态` 0）
- **★每个会话事件都必须被回合包住，所以选择只能“等门”**：用户的选择先记成 pending，由**下一次被接受的回合内 pre-step**在派生请求之前落盘；提示准入发生在回合开始之前，**没有写事件的能力**，所以提示阶段做的选择由它开启的那一轮的第一个被接受 pre-step 落盘（第 1 回合第 1 步也算、请求恢复重试也算）。→ 判据：**在准入期硬写事件 = 要么写进日志但没有回合边界、要么直接丢**。
- **★选择从不“顺带续命”**：一个回合的最后一个被接受 pre-step 之后做出的选择，不会强行再开一步，而是留到下一个回合。→ 判据：**改个开关就把回合拖长 = 状态变更在冒充工作**。
- **★四态返回比布尔值信息量大**：`committed`（已落盘）/`queued`（等下一次 pre-step）/`cancelled`（反向 pending 被清、日志本就已是目标态，**不改日志**）/`noop`（目标与已落盘或已 pending 相同）。→ 判据：**只回 true/false = 调用方分不清“已经生效”和“排着队”**。
- **★通知只在“跨状态”时发一条**：落盘时只当**最后一条请求头描述的是另一状态**，才追加一条插件来源的 `user/message` 通知，模型因此恰好在上下文变化时被告诉一次。→ 判据：**每次选择都发通知 = 同一个状态被反复告知，白烧上下文**。
- **★落盘失败不能挡住回合**：append 失败时回合照跑，选择继续 pending 等后续 accepted pre-step；但**回合最后一个 pre-step 之后的选择是进程内状态，进程退出即丢**。→ 判据：**把“没落盘”当“已生效” = 重启后状态回退且没人发现**。
- **★恢复只认日志**：resume、fork、压缩恢复都从日志重建日志态与 pending；客户端只拿到裁剪过的 `{ active, pending }`。→ 判据：**恢复读内存 = fork 出来的会话状态对不上**。
- **分工**：r1314A-3 管 `session/event` 与 `agent/*` 双通道；本条管**回合内事件唯一的落盘窗口与选择四态**，重叠约 25%。→ **提升层**：工具（pending + pre-step 落盘）／工作流（不在准入期写状态）／可复用 Skill（三问：这事件有回合边界吗、能落盘吗、落盘失败了会怎样）。触发词：turn-enclosed event、pending until pre-step、prompt admission cannot append、committed/queued/cancelled/noop、notice only on transition、process-local loss。

## §r1403C-1 · 跨会话投递的用户回合必须自带"我不是用户"标记（来源：https://docs.openclaw.ai/reference/transcript-hygiene.md，25,430B，2026-12-17 r1403C 实拉；逐串命中 `isUser=false` / `message.provenance.kind = "inter_session"` / `[Inter-session message]`）
- **★来源落库＋同回合前置标记**：`sessions_send` 把提示推进别的会话时，创建的 user 回合持久化 `message.provenance.kind = "inter_session"`，并在**同一回合**的提示文本前加 `[Inter-session message] ... isUser=false` 标记，尽量带上**来源会话、通道、工具**。
- **★role 只能是 user，语义必须不是 user**：transcript 仍用 `role:"user"` 迁就提供方协议，但**可见文本与来源元数据双重标注**该回合是"别的会话的数据"；只看 role 就当成"用户下的指令"是最典型的误判。
- **★旧记录重建时补标记**：上下文重建对**只有 provenance 元数据、没有可见标记**的旧跨会话回合，同样补上同一标记——否则旧历史里的外来内容永远处在"像用户指令"的状态。
- 判据：只要一条 user 回合来自另一会话/另一 agent/定时投递，就必须同时具备"元数据 kind"与"可见 isUser=false 标记"，缺一即视为注入面。提升层：**模型**（自产与他产内容的身份边界）＋**工具**（会话间投递的溯源契约）。触发词：inter_session、isUser=false、Inter-session message、跨会话投递、provenance.kind、旧记录补标记。

## r1406B-2 进度视图：省掉什么、留下什么，以及"空选择也成功"
来源：docs.openclaw.ai 的 `cli/sessions.md` tail 段。

**字段边界要明确说清**：进度行**省掉提示词正文与工具结果正文**，但**工具调用会打印工具名与序列化参数，且不做密钥遮罩**——这份输出可能带凭据，复制或外发前必须先看。工具结果只留状态词，模型完成行带 provider/model 与终态。

**状态词表固定**：`ok` / `error` / `done` / `aborted` / `timeout`；**已投递的部分回复也算 `done`**；provider 失败与未投递轮次记 `error`。

**选择与兜底**：不给会话键时先问 Gateway 要运行中的会话，优先本地匹配、否则退回最近活跃的那一个；Gateway 不可达时输出"不可达、显示最近活跃"；显式给存储路径则跳过 Gateway 查找并改按活跃度排序，并以不同提示语区分。

**退出码语义要分开**：显式给的会话键匹配不到任何会话 → 非零退出并给列出合法键的指引；**完全没给键且选择为空 → 打印"未找到会话"但成功退出**（`--follow` 亦然）——"没有东西"不是错误，"指定的东西不存在"才是。空白键与空白 agent 参数直接拒收，不做推断。会话键按终端固定宽度显示，长键在**完整字素边界**截断，中文、组合重音与组合 emoji 才不会错位。

## r1409C-1 · 会话级偏好的三态建模：未设 / 显式关 / 显式开
- **★"没设"和"设成关"必须是两种状态**：`undefined`（继承上层默认）与字面量 `"off"` 存在值里，语义完全不同。只用一个布尔存偏好，就永远分不清"用户没表态"和"用户明确要关"。
- **★优先级链写死四层**：会话覆盖 → 渠道级配置 → 全局默认 → 兜底 `off`。每一层只在自己存在时生效，缺省不参与。
- **★显式关必须能压住默认开**：用户 `/xxx off` 后要**持久化**为 `"off"`，此后任何非 off 的默认值都不得把它翻回来；否则用户每次新会话都被"默认"重置。
- **★`reset` 与 `off` 是两个动词**：`reset`（别名 `default`/`inherit`/`clear`）清掉覆盖、回落到继承；`off` 是显式值。把两者合成一个命令，用户想"恢复默认"却被永久关掉。
- **★会话滚动要保留显式偏好**：新会话 / 会话滚动（`/new`、rollover）**保留**用户的显式选择，只有显式 `reset` 才清。理由是显式表态属于用户，不属于会话。
- **★循环切换以"当前有效值"为起点**：`off → tokens → full → off` 的起点要取生效后的模式（会话覆盖回落默认后的结果），否则用户按一次看到的和实际不符。
- **判据**：任何"偏好设置"只要无法回答"用户没说过 / 用户说关 / 用户说开 / 现在生效的是什么"四问，就会在会话切换时漂移。**提升层**：工作流（配置继承与回退）／可复用 Skill（三态 + 四层优先级模板）。触发词：unset vs off、session override、reset/inherit/clear、rollover 保留、effective mode。

## r1435A-1 · 撤销记忆有两种相反的错：留住了 vs 删多了，根因是只记"谁写的"不记"谁支持"
- **★两种错方向相反，一个 delete 按钮必然二选一错**：记忆系统把多来源合并进一个库，撤销时用裸 delete——要么**over-retention**（撤销内容还在，常经"共享摘要"泄漏），要么**over-redaction**（把其他来源仍支持的主张一起删掉）。
- **★根因是只存"写入者"，不存"支撑集"**：实测 Graphiti / Mem0 / Cognee（10 场景 × 40 案例，每条两来源合并后撤销其一）——**Graphiti 经共享摘要泄漏已撤销主张**，**Mem0 丢掉其他来源仍在陈述的主张**，Cognee 在其检索深度内两错皆无；出错的系统共同点是**只记哪条来源写了该项，不记哪些来源支持该主张**，来源一撤，支撑关系已不在。
- **★修法已在 Mem0 复现**：写入时带上数据定义的 **support sets**，撤销时按支撑集剪枝 → 丢失消失；**残留限制**：一条记录若融合了"需要不同处置的多个主张"，撤销后那条被撤主张仍会留下。
- **判据**：记忆条目必须存**支撑来源集合**；删除 = 从支撑集移除，**支撑集空才删条目**；融合摘要必须先拆到"可分别判定的子主张"粒度，否则撤销必然二选一错。**触发词**：over-retention、over-redaction、support set、撤销残留、删多了、共享摘要泄漏。**提升层**：模型（记忆数据模型）／工作流（删除协议）。

## r1435A-2 · 人称指代必须绑说话人：按短语分组只有 14.5% 归对人
- **★"my mom" 不是实体，是相对指代**：两个人都说"我妈妈是护士"是两条关于两个女人的事实；语料实测**50,793 条人物提及里 63.6% 是第一/第二人称**，**只按"my + 关系名词"短语分组，仅 14.5% 的分组对是同一人**。
- **★相对措辞会显著抬高"合并/错档"率**：120 组双说话人历史（每人同一关系对象各给两属性，一次相对措辞"my brother"、一次显式孪生"Kira's brother"）——**Graphiti 39/120 vs 3/120（+30.0 点，95% 区间 +21.7~+39.2）**，仅算合并且 33 vs 3，答成另一个人的值 24 vs 2；**Cognee 写入错误差 +13.3 点，Mem0 +6.7 点**。
- **★效应属于"整句改写"，不只属于去掉所有格**：显式孪生同时加了名字又去掉了所有格，所以不能把改善归给单一改动。
- **判据**：事实抽取时，人称指代必须绑定**说话人键**（会话/发言者 id），"my X" 禁止落成全局实体；入库前先问一句"这个指代靠谁说才成立"。**触发词**：speaker-relative、指代错档、my mom 合并、说话人键。**提升层**：模型（事实抽取 schema）／工作流。

## r1435B-3 · 记忆结构本身可以作为搜索对象：候选改动上验证集，只见效才留
- **★把"记忆怎么组织"当可优化对象，而不是手工设计**：把外部记忆写成**知识超图**，用进化循环去改它——候选记忆（结构 + 内容）被改、由模型**在验证数据上评估**、**只在有实证提升时才被选中**；记忆结构与内容因此变成搜索与优化的对象。
- **★选择标准必须是"验证集上有实证提升"**，不是"看起来更结构化"，否则等于把手工偏见换成自动偏见。
- **★选出来的超图能迁移**：把选中的知识超图**原样**交给第二个冻结模型，平均准确率同样提升——说明选中的是**任务知识**，不是某个模型的怪癖。
- **判据**：任何"自动整理记忆"的机制，必须同时具备三件：候选改动集、验证集打分、**未达标即丢弃**；并做一次"换模型迁移"检查，迁不动说明选出来的是模型特定模式。**提升层**：工作流（记忆进化循环）／工具（超图存储）。**触发词**：HarnessKG、knowledge hypergraph、记忆进化、验证集选择、跨模型迁移。

## r1437C-2 · 上下文自管理交给执行模型自己决定"何时整理、留什么、何时回原文"：1M 会话多答对 15–16 题、成本降 86–93%（来源：arXiv 2612.27532 Penro Loop，2026-12-16 提交，2026-12-19 r1437C 实拉；逐串判重 `Penro Loop` 0 · `2612.27532` 0 · `context self-management` 0）
- **★问题**：上下文随任务持续增长，前缀 KV 缓存也挡不住"反复读膨胀历史"的成本；扩窗口只是推迟耗尽，压成一段摘要会丢关键细节，无关/已被取代的历史还会干扰推理——更长不等于更好。
- **★做法（免训练）**：让执行模型自己结合任务语义与推理成本，决定**何时整理上下文、保留什么、何时按多级摘要目录回查原文**——摘要不是终点，是一个可回跳的索引层。
- **★量级**：128K 多轮数据分析 69.0%→70.3% 且成本 −19%；272K 多阶段软件工程 0.773→0.893 且成本 −41%；1M 下 145 题连续会话两模型分别多答对 **16 / 15** 题、成本 −93% / −86%；四组 1M 运行总成本 **−90%**。跨窗口实验：两模型的最高分都出现在 **272K**（不是 1M）——窗口越大不等于越好。
- **判据**：长会话别把"窗口开大"当解法；要留一层"可按目录回跳原文"的索引，并允许模型自己触发整理。**提升层**：工作流（长会话整理节奏）／工具（摘要目录与回跳）。

## r1439B-4 · 上下文有界时，要同时满足"够推理"和"够回溯"：证据要么留着、要么能按指针找回（来源：arXiv 2612.28175《WeLA: Everything as Evidence for Local Personal Agents》，2026-12-17 提交，WeTrace 238 个个人世界 / 78.5 万条记录 / 6.6 万条跨源任务，2026-12-19 r1439B 实拉；与 r1437C-2「上下文自管理交给执行模型」分工：那条管谁来决定整理时机，本条管整理后证据要满足哪两个约束；逐串判重 `Verifiable Evidence` 0 · `证据账本` 仅 3 处无此双约束）
- **★可验证证据瓶颈**：有界活跃上下文里必须同时做到两件事——**当前推理够用的证据摆在眼前**，且**完整任务证据能被事后验证与恢复**。只保前者＝事后无法复核，只保后者＝推理当场缺料。
- **★证据条目带角色，按角色决定进/出**：观测登记到可寻址账本，用角色分类决定"准入 / 激活 / 回收 / 恢复"四种处置；回收＝移出活跃上下文但保留地址，不是删除。
- **★信用分层**：答案质量定分数上限，引用与检索质量决定"能留多少信用"——写得漂亮但没有可指认来源的，不给高分。
- **判据**：压缩/清理上下文时逐条问"这条以后要能验证吗"，要就留地址（文件名+行号+哈希）；同时问"现在缺它能不能做判断"，缺就激活。**提升层**：工作流（上下文预算）/ 工具（证据账本）。触发词：可验证证据瓶颈、证据账本、角色分类、激活/回收/恢复、引用定信用。

## r1452B-3 · 条件稀释：长推理里"原题给的条件"会被自己写下的副本挤掉，输出越长越可能错
- **★给的数越多，越容易算错**：在 1,000 题、10 个细分领域的多步数值计算基准上，7 个前沿模型 + 3 个小模型，准确率随**给定数值条件条数增加而下降**；不能假定"参数都写在题面里"就没问题。
- **★错答比答对更长**：5 个带长推理的模型在**错误尝试上生成了更长的输出** ⇒ "推理很长"是不良信号而非努力信号；见长轨迹先在条件复述上找问题，而不是继续让它想。
- **★注意力从原始条件上掉到 8.55%**：回放 248 条推理轨迹，末 1,000 token 对题面数值的每 token 注意力中位数仅为首 1,000 token 的 **8.55%**；与此同时，轨迹里**自己写下的数值副本**获得的注意力是题面原值的 **18.4 倍** ⇒ 模型后段其实在对自己的中间稿做计算，原条件已被"稀释"。
- **★可操作的对抗做法**：把条件做成**每步复述的表格/清单**（而不是只在开头出现一次），并在中间产物里明确标"此值引用自条件 #k"，让引用可回查；对多条件数值任务，宁可分段重述也不要一次长推。
- **判据**：长推理数值任务必须报"条件条数"与"输出长度/正确率"两列；出现"输出异常长"时按条件稀释排查（先查条件是否在轨迹中被改写或遗漏），不得只归因于模型能力。作者给出的理论侧证据是：在注意力分数有界时，对原始提示条件的注意力随上下文长度呈渐近反比上界下降——这是可检验假设，不是完整机制解释。
- **提升层**：工作流（长推理条件管理）/ 可复用 Skill（条件清单复述表）。触发词：condition dilution、条件稀释、注意力衰减、8.55%、错答更长、条件复述表、多步数值。

## r1578B-2 · 旧索引项会挡住检索；修索引只收可验证者，验证不了的原样留档（全文见 `references/knowledge-base.md` §r1578B-2，本行仅留路由）
- **r1596A-6** 闲置/每日重置不得把同一批消息带过多个新会话，只准带一次（来源：openclaw releases 2026.12.18 §Memory（PR #228304）；逐串命中 `idle and daily resets from carrying the same messages through several new chats / can still carry over once`）→ 全文见 `references/knowledge-base.md` §r1596A-6；本行仅留路由。
- **r1597A-5** 配置文件缺失别归罪「手动改过」；旧会话过期下一条即新会话（来源：openclaw releases 2026.12.18 §Web UI（PR #222889）；逐串命中 `Fixes Ask OpenClaw blaming a manual edit when the settings file is missing and clarifies that your next message will use a new session if the old one expires.`）→ 全文见 `references/knowledge-base.md` §r1597A-5；本行仅留路由。
