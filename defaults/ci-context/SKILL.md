---
name: ci-context
description: 上下文工程与预算（Context Intelligence）。当任务涉及长上下文压缩、token 预算与窗口退化、提示缓存（prompt caching）命中率、多 agent 上下文隔离与缓存税、把必须每次成立的约束放进确定性 hook 而非 advisory context、以及"上下文够不够/会不会静默丢规则"的判断时使用。是 13 模块中 CI 的载体。
version: 1.9.0
module: CI
modules: CI
---

# CI · 上下文工程与预算（Context Intelligence）

> 本技能是 13 模块中 **CI（上下文智能）** 的载体。完整经验日志在 D 盘：`D:\腾讯AI\WorkBuddy数据\module-memory\CI\MEMORY.md`。关联子技能（长期默认运行）：`defaults/wb-context-compressor`、`defaults/wb-max-token-saver`、`defaults/wb-ponytail`。

## 一、核心认知

- 有效上下文窗口是任务复杂度的函数，非标称容量：检索类可扛几千 token，排序 / 摘要类 400–1200 即崩；退化静默无报错（实测 ~40% fill 开始跳过旧规则）⇒ 预算须显式告警、按最重操作测窗口。
- 规则上限按条数不按行数：~200 条 ceiling（system prompt 已占 ~50），超出后遵守率约 70% 且与文件长度无关；**必须每次成立的约束放确定性 hook 而非 advisory context file**；规则增退役成对。

## 二、触发与协作

- 何时加载：长上下文任务开工前估预算；调 prompt caching 命中率异常时；要不要把某规则改成 hook 时；多 agent 并发设计缓存策略时。
- 与 EI（执行）：预算约束影响计划拆解粒度；与 OI（编排）：缓存税是 agent 调度成本项。

## 三、窗口退化与规则上限方法论（实拉 r710A，2026-11-08）

> 来源：`dotex.org/epic/meta-programming/context-engineering` 一手 WebFetch；arXiv 2602.11988 经 dotex 回读原文（p=.87 / +20% cost）。

- **（r710A-1）窗口是任务复杂度的函数**：检索类可扛几千 token，排序 / 摘要类 400–1200 即崩；退化**静默无报错**（实测 40% fill 开始跳过旧规则）。⇒ 预算须显式告警，且按"最重操作"测窗口，不能只看平均。
- **（r710A-2）规则上限按条数不按行数**：~200 条 ceiling（system prompt 已占 ~50），超出后遵守率约 70% 且与文件长度无关。⇒ 必须每次成立的约束放**确定性 hook**而非 advisory context file；规则增 / 退役**成对**进行，避免 orphan。
- **（r710A-3）多 agent 隔离自带 cache tax**：14 子代理 700K cache_create / 0 cache_read，TTL 5 分钟、缓存键含 model id。⇒ 并发须贴近 TTL 窗口、顺序管线共享上下文落成文件、换模型即缓存清零。

## 四、提示缓存方法论（实拉 r715B，2026-11-08）

> 来源：OpenAI 官方 `platform.openai.com/docs/guides/prompt-caching`（Cloudflare 拦，3 独立域交叉补足）+ aiwiki 厂商表；intuitionlabs 2026-09 五家定价表；落地 `defaults/wb-max-token-saver/references/knowledge-base.md` §r715B-1/2/3 → 1.102.0。

- **（r715B-1）缓存键 = 渲染后的完整前缀**：不是用户可见提示词。隐藏 system 指令、tools 定义与顺序、`parallel_tool_calls`、`text.format` schema、`reasoning.effort`、`context_management` 压缩都参与匹配，任一变化自断点后失配。⇒ 排查 miss 先查**不可见渲染层**。
- **（r715B-2）最小可缓存长度按模型档位分裂**：GPT-5.6+ 1024 / 更老 2048，隐藏 system 内容不计入门槛，命中按 128-token 增量。⇒ "请求总长够" ≠ "可缓存前缀够"——整体超阈值但稳定前缀不足仍 `cached_tokens=0`；同一应用跨型号升级会静默改变可缓存性，参数族须标型号与日期。
- **（r715B-3）缓存是三档计费不是开关**：写 1.25x / 读 0.1x / 未读未写原价，一写一读 1.35x vs 2x、一写九读 2.15x vs 10x；每请求最多 4 写断点、读回溯最近 50 断点取最长匹配、TTL 30m 从写入或复用起算且刷新不另收费。`cache_write_tokens` 高而 `cached_tokens` 低 = 断点前混入变化内容的可机检信号。

## 五、来源（2026-11-08 实拉）

- dotex.org/epic/meta-programming/context-engineering（窗口退化 / 规则上限）
- arXiv 2602.11988（规则上限 ~200 条 ceiling，回读原文）
- OpenAI 官方 prompt-caching 文档 + aiwiki 厂商对照表（缓存键 / 档位 / 三档计费）
- intuitionlabs 2026-09 五家定价表
- 落地：`defaults/wb-max-token-saver/references/knowledge-base.md` §r715B-1/2/3

## 六、上下文工程四条：合适高度 · 工具集膨胀判据 · 即时检索与渐进披露 · 长任务三技术选型（来源：Anthropic《Effective context engineering for AI agents》2025-09-29，`anthropic.com/engineering/effective-context-engineering-for-ai-agents`，2026-11-18 实拉，205,427 B / hash `67411f1d1f92`）

- **（r939A-1）提示要写在"合适的高度"上：既不把复杂易碎的 if-else 逻辑硬编码进提示，也不给过于笼统、暗中假设了共享上下文的高层指导**：前者换来的是脆弱性与维护成本（每加一个分支都要改提示），后者给不出可执行的信号；原文把两者称为需要避开的两个失败极端，理想区是**"具体到足以有效引导行为，又灵活到能留下强启发式"**。→ 判据：**写完提示自问"这条是在描述判断标准，还是在模拟 if-else"**；能用判据表达的不要写成分支。**提升层**：模型（提示架构）。
- **（r939A-2）工具集膨胀是上下文工程最常见的失败模式，判据是"人能不能说清该用哪个"**：功能覆盖过宽、工具之间决策点模糊，会让 agent 在"选工具"上耗掉注意力；原文给的硬判据是——**"如果人类工程师都无法确定某场景该用哪个工具，就不能指望 agent 做得更好"**。配套纪律：**few-shot 不堆一长串边角案例，而是给一组少量、多样、典型的规范示例**（"示例是值一千个词的那张图"）。→ 判据：**工具数量不是能力，是决策成本**；每加一个工具先问它是否制造了新的歧义。**提升层**：工具（工具面设计）。
- **（r939A-3）"即时检索"取代"预先塞满"：上下文里只留轻量标识符（文件路径 / 查询 / 链接），真要用时再靠工具加载**：Claude Code 就是写定向查询、存结果、用 `head`/`tail` 分析大库，**从不把整个数据对象装进上下文**；更关键的是**引用本身的元数据就是信号**——同名文件在 `tests/` 还是 `src/core_logic/` 含义不同，目录层级、命名约定、时间戳都在告诉 agent"这份信息该怎么用"。由此得到**渐进式披露**：文件大小暗示复杂度、命名暗示用途、时间戳代理相关性，agent 一层层拼出理解，只把必要部分留在工作记忆里。混合策略是正解：稳定前缀（如 `CLAUDE.md`）直接入上下文换速度，`glob`/`grep` 留给运行时探索。代价是**运行时探索比预取慢**，且没有好的工具与启发式会白烧上下文。→ 判据：**优先"给地址"而不是"给内容"**。**提升层**：工作流（检索策略）。
- **（r939A-4）长任务三种上下文技术要按任务形状选，不是叠着用**：①**压缩（compaction）**——把接近窗口上限的对话摘要后重开新窗口，保留**架构决策、未解 bug、实现细节**，丢掉冗余工具输出，并带上**最近访问的 5 个文件**；调优顺序是**先把召回拉满（确保不漏关键细节），再迭代精度（删多余）**，最轻的压缩手段是**清理工具调用结果**（历史深处的原始返回没人再需要）。②**结构化笔记**——把进度写进窗口外的文件（`NOTES.md`、待办清单），重置后读回自己的笔记继续，适合有清晰里程碑的迭代开发。③**子 agent 架构**——每个子 agent 可能烧掉几万 token 探索，**只回 1000–2000 token 的浓缩摘要**，主 agent 只留高层计划。→ 判据：**要来回多轮选压缩，有里程碑选笔记，要并行探索选子 agent**。**提升层**：可复用 Skill（长任务上下文选型）。

## r942C · 工作集四条：历史只租不搬 · 等价按表示判 · 分页逐页释放 · 提交与发布分离（来源：OpenClaw 官方《Session transcript working sets》`docs.openclaw.ai/reference/session-management-compaction/resident-history.md`，2026-11-18 实拉，14,311 B / hash `a0966d392c91`）

- **（r942C-1）活跃会话只保留"当前上下文 + 有界导航事实"，历史是租来的不是搬进来的**：原文判据——"**Acquiring older history for an operation must not install complete history into the live manager**"；任意历史查询的结果是 **operation-owned**，"**never become a second manager cache**"。→ 判据：**读历史要像"借书"——用完即还，不得在会话里再建一份全量副本**；这正好解释了为什么"多查一次历史"会让窗口反而更满：真正的成本不在查询，在查询结果被当缓存留下。**提升层**：工作流（长任务上下文）。
- **（r942C-2）快照必须自带版本与完整性，缓存复用按"表示等价"判而不是按 ID 判**：一个不可变快照要带 target binding、db incarnation、transcript version、leaf/append cursor、admission fence、local revision，并**记录 byte/event 计数与 completeness**；原文特别提醒"**entry-ID equality alone does not establish equivalence after projection, redaction, or rewrite**"——raw 视图与 model 视图只有在**表示一致**时才能共享同一份 payload。→ 判据：**"同一条记录的 ID 没变"不等于"内容还能复用"**；脱敏、投影、改写之后，缓存必须重新判定。**提升层**：模型（缓存安全）。
- **（r942C-3）分页读要逐页释放，续页绑定分支与版本，不跟随最新活跃分支**：原文要求"**Release each page before acquiring the next rather than accumulating the entire transcript**"，且"**Do not hold a SQLite transaction across provider, plugin, or other asynchronous work**"；续页的 continuation **绑定 target/branch/version/next position**，版本一变后一页就要拒绝；只有 `complete: true` 才算选择结束。另外两条容易踩的语义：**缺上下文或 owner 被撤，绝不能返回"空成功读"**；结果必须区分 completed / exact-entry absence / version conflict / owner loss / cancellation / oversized-event refusal。→ 判据：**边读边攒 = 把有界变成无界**；把"没读到"当"没有"是最危险的假绿。**提升层**：工具（读取契约）。
- **（r942C-4）提交与发布分离：先发布有界替换再通知观察者，失败的写不重放**：committed append / suffix replacement / navigation / rewrite **必须先发布有界替换，再通知观察者**；写失败保留旧快照；**提交成功但发布失败走既有 committed-write 错误路径，永不重放**；"**an uncertain or completed write must be reconciled through its receipt, never retried as a fresh mutation**"。→ 判据：**"写完"与"别人看到写完"是两件事**，中间失败要按 receipt 对账，而不是再写一遍——这正是"重试导致重复写"的根因。**提升层**：工作流（写路径可靠性）。

## r946B · 上下文注入五条：双预算与 USER.md 硬顶 · 续轮跳过的前提 · cwd 与工作区可分离但需脱沙箱 · 技能白名单四态 · 额度归属宁缺勿猜（来源：OpenClaw 官方《Configuration — agent workspace and bootstrap》`docs.openclaw.ai/gateway/config-agents/workspace-and-bootstrap.md` 12,899 B / `5aeb04f2acd9` +《Usage tracking》`docs.openclaw.ai/concepts/usage-tracking.md` 31,390 B / `e7958e1a3cff`，2026-11-18 实拉）

- **（r946B-1）注入预算要分"单文件"与"总量"两层，且用户画像文件有不可上调的硬顶**：`bootstrapMaxChars` 是**每文件**上限，默认 20000；`bootstrapTotalMaxChars` 是**所有引导文件合计**上限，默认 60000；例外是 `USER.md` **固定 4000 字符上限**——这个设置"can only **lower** it for `USER.md`, **never raise**"。→ 判据：**单文件上限与总量上限必须各设一道**（只设总量会让某个文件吃光预算）；**用户画像必须比工程引导文件更短且不可放宽**，否则"档案"会挤掉真正干活的规则。**提升层**：工作流。
- **（r946B-2）"跳过重复注入"必须有前提：上一轮成功且已投递过**：`contextInjection` 默认 `always`；`continuation-skip` 只在"**eligible continuation turns after a successful turn that delivered workspace context**"跳过 bootstrap 重注入；**失败、中止、轻量、cron、heartbeat 轮都不记录完成**，不可读文件**下一轮重试**；**待完成的全量 bootstrap 与压缩后重试仍走正常上下文解析**。→ 判据：**省 token 的判据是"确认到过"，不是"看起来像连续"**；把失败轮当成"已完成"会让规则悄悄缺一整段。**提升层**：工作流（token 与正确性的折中）。
- **（r946B-3）"代码在哪跑"与"身份/记忆在哪住"可以分离，但分离要以放开沙箱为代价**：`agents.defaults.cwd` 让工具跑在已有仓库，而 `AGENTS.md`/`SOUL.md` 与记忆仍留在受管工作区；解析优先级 **session-spawned cwd > `agents.entries.*.cwd` > `agents.defaults.cwd` > 工作区**；相对路径相对 Gateway 进程工作目录解析；**"A distinct working directory requires an unsandboxed run; sandboxed runs reject it"**；两目录不同时系统提示要写明各自角色，**交付物留在工作目录**。→ 判据：**cwd 分离是取舍不是免费项**——要隔离代码库就得放弃该轮沙箱；两个目录角色不明时，产物会写错地方。**提升层**：工具。
- **（r946B-4）技能白名单是四态语义："继承 / 替换 / 清空 / 不限制"，不是叠加**：省略 `agents.defaults.skills` = 默认不限制；省略 `entries.*.skills` = **继承默认**；非空 `entries.*.skills` = **该 agent 的最终集合，不与默认合并**；`[]` = **没有技能**（显式清空）。→ 判据：**把"子集"当"叠加"会让权限越配越大**；配置评审时逐条问"这条是继承、替换还是清空"。**提升层**：工具（权限面）。
- **（r946B-5）额度显示宁可标"未知"，也不能借用别的账户的数字**：`usage.authProfileId` 只是**测量归属**、不是新账户选择；额度事实绑到**本会话选中的 auth profile**，"**never to the first response for a provider**"；自动选账户、无归属测量、账户测量冲突时显示 **`Quota account unknown` 而不是猜**；模型选择器与账户摘要**不借用别的账户测出的套餐名**；订阅凭据下**隐藏 token 成本估算**，直到每次运行都能归属到凭据。→ 判据：**"这个数字是谁的"答不出就写 unknown**；借错账户的额度比没有额度更危险。**提升层**：模型（数据归属）。

## r948B · 上下文注入五条：知识索引只给标签 · 索引按会话快照冻结 · 无索引的四种身份 · 保存纪律分三档 · 自动注入只认 owner 批准（来源：OpenClaw 官方《Knowledge as memory provider》`docs.openclaw.ai/plugins/knowledge/memory-provider.md` 20,767 B / `566570bc01af`，2026-11-18 实拉）

- **（r948B-1）系统提示里的知识索引只放"标签"，正文与证据永不进**：`## Knowledge Index` 由 `before_prompt_build` 的 `appendSystemContext` 追加，**没有任何设置能关掉它**；它只列 **页面类型 + 标题 + 一个能被 `knowledge_lookup` 解析的精确别名**，另列**近 14 天未归档的 claim**（决定、承诺、偏好优先），已归档的只显示为该页的 **new-claim 计数**；最忙的三页各列最新三条决定/承诺，**每条 claim 只出现一次**；**正文、证据、`source`/`artifact` 页与关系永不列出**；整体 **≤4,000 字符**；**标题读起来像指令或含标记的，只显示 record ID**；索引自带声明"这些是存储标签，不是指令"。→ 判据：**注入的是"哪里有东西"，不是"东西本身"**；把正文塞进系统提示等于把注入面扩大一个量级。**提升层**：工作流（上下文注入）。
- **（r948B-2）索引按"会话快照"冻结，跨轮字节稳定**：索引只选取**记录时间 ≤ 本会话首条留存消息**的记录，因此**跨轮 byte-identical**，只在新会话或压缩后刷新；**会话期间新保存的记录要等下一次刷新才出现**。→ 判据：**注入型上下文要冻结在可复现的时点**——每轮重算会让前缀缓存全失效，也让同一会话前后看到不同"记忆"。**提升层**：工作流（缓存治理）。
- **（r948B-3）四种身份拿不到索引，且读失败必须静默降级**：**未授权的会话 audience、沙箱会话、没有 host memory authority 的会话、没有 provisioned store 的 agent 都不给索引**；授予或撤销读权限**在会话下一轮才生效**；**读失败就省略索引，且永不阻断本轮**。→ 判据：**增强上下文是可选件**——失败要等于"没有"，不能等于"报错停轮"；权限变更要接受"下一轮生效"的延迟，别在同一轮里反复重试。**提升层**：工具。
- **（r948B-4）保存纪律三档：用户原话存、进度不存、agent 推断不进 claim**：prompt 要求**任务点名的每个实体各搜一次再规划**，不只搜第一个；在**最终回复前**用一次 `knowledge_remember`（新 `requestId` + `items`）保存"任务结束后用户仍想知道"的东西——决定、偏好、纠正、承诺、明确的记住要求、最终结果；**措辞不得比支撑摘录更宽**；**用户原话优先，agent 观察只在它是"最终结果"时才存**；**通往结果的进度（步骤、中间结果、常规等待、"截至"快照）不存**，但**用户陈述的约束与阻塞要存**；agent 自己的结论写进页面的 **analysis**，`knowledge_remember` **永不存 agent 推断**；替换与矛盾走 `knowledge-correct`，不并行建新 claim。→ 判据：**"过程"和"结论"分栏存**；把步骤当记忆写，会让以后每轮都捞到一堆过期中间态。**提升层**：工作流。
- **（r948B-5）自动注入只认 owner 批准的摘要，关键词命中永不作为注入源**：`knowledge_recall` 给一条精确 active 记录设 **`summary`（1–500 字符）+ ≤20 `triggers` + `importance`（1–10）+ ≤20 `projects`**；要求写已开启且是 **owner-private audience**（或带 read-and-save 授权的会话），**operator、浏览器、其他会话 audience 不能批准**；**`assertion_origin` 为 `source` 或 `agent_inference` 的 claim 不能批准**（外部或推断文本不算 owner-approved 上下文）；`approved_by: owner-private` 与 `approved_at` **由服务写，调用方不能设**；**纠正不继承批准，替换件必须重新批**；**关键词搜索永远不是注入上下文的可信来源**。→ 判据：**"能搜到"与"能注入"是两种信任级**——检索命中是证据，注入是授权。**提升层**：工具（信任分级）。

## r952B · 上下文治理五条：压缩双锚 · 超时看进展不看总时长 · 先落盘再压且质量门重试封顶 · 关自动≠不压缩 · mailbox 深度与 lane 占用是两个数（来源：OpenClaw 官方《Configuration — heartbeat, compaction, streaming》`docs.openclaw.ai/gateway/config-agents/heartbeat-compaction-and-streaming.md` 16,139 B / `e57fe945c16b`、《Command queue》31,344 B / `c7283da46802`，2026-11-19 实拉）

- **（r952B-1）压缩要设两个锚：保留多少"最近原文"和保留几轮**：`keepRecentTokens` 是**保留最近转录尾部逐字原文的切点预算**（默认 20000，本配置示例 50000）、`recentTurnsPreserve` 保留最近轮数（默认 3）、`maxSummaryChars` 是**持久摘要上限**（默认 16000，允许 1000–200000，按 agent 可覆盖）；摘要之后追加的那条**确定性记录自带 ≤6000 字符预算，不占摘要上限**。→ 判据：**只调"摘要压多短"而不设原文锚点，压掉的正好是当前任务还在用的细节**；两个锚要一起设。**提升层**：工作流/模型。
- **（r952B-2）压缩超时是"无进展窗口"，不是总时长**：`timeoutSeconds`（默认 180）算的是**多久没有进展**——**每次请求开始、每个流式输出 token（文本/推理/工具调用增量，keepalive 不算）都会刷新窗口**，所以"慢但一直在出字"能跑完，**完全静默的才在窗口后被中止**；整次压缩**最多 10 个窗口（默认 30 分钟）后停**，即使仍在流。插件拥有的压缩**默认只给一个窗口**，除非引擎在 `info.acceptedHostParams` 里显式声明 `"onProgress"` 并通过回调报进度，才享同样的 10 窗口上限。→ 判据：**拿总时长当压缩超时，会把正常的长摘要砍在半截**；该杀的是静默，不是慢。**提升层**：工具/工作流。
- **（r952B-3）压缩前先落盘，压缩后过质量门，重试只给一次**：`memoryFlush` 在压缩前把记忆落地（`softThresholdTokens` 默认 6000、`forceFlushTranscriptBytes` 默认 2mb 触发强制 flush）；`mode: "safeguard"` 开启**摘要质量审计 + 最近轮保留**；`qualityGuard { enabled: true, maxRetries: 1 }` —— **质量门只重试一次**；`identifierPolicy: "strict"` 保标识符；`postCompactionSections: ["Session Startup", "Red Lines"]` 在压缩后**重放关键段落**。→ 判据：**压缩是"唯一副本的最后一次机会"，落盘必须发生在压缩之前**；质量门重试不封顶会陷入"越改越偏"的循环。**提升层**：工作流。
- **（r952B-4）`enabled:false` 关的只是"阈值触发的自动压缩"，不是"所有压缩"**：关掉后，**preflight 路径、溢出恢复路径、手动 `/compact` 仍然可用**；而且超过 `maxActiveTranscriptBytes`（默认 20mb）时 preflight 会先动手。→ 判据：**"我关了自动压缩"≠"它不会被压缩"**；开关必须写清它管哪条路径，否则用户会在溢出时被无声截断。**提升层**：工具/工作流。
- **（r952B-5）"队列深度"与"能不能马上跑"是两个计数**：lane-aware FIFO 每条 lane 有并发上限（未配置 lane 默认 1，`main` = `max(8, CPU 并行 × 4)`，普通子代理队列每个 spawning session 8，Swarm collector 每组 32）；**优先级只给有界领先**——前台最多超普通 15 秒、超后台 30 秒，**过了就不能一直插队**，**运行中的轮次永不被抢占**；CLI/embedded/Codex 都进同一个 **session controller mailbox**，选择器**在全局容量与后端准备之前**先给物理会话一个 turn。因此**一个会话可以 `queueDepth=0` 却仍在等**——**mailbox 深度和全局 lane 占用是两套计数**（`queueAhead` 记的是入队时积压，不是准入顺序预测）。→ 判据：**"前面没人"不代表"下一个就是我"**；排障要看 lane 容量、holder 身份与 mailbox 两个面。**提升层**：工具/工作流。

## r955A · 工具面压缩五条：压缩不一定更便宜 · 有界索引要有序降级 · 降级不许悄悄换面 · 跨 cell 靠显式保存 · 采样预览不是契约（来源：OpenClaw 官方《Code Mode》`docs.openclaw.ai/tools/code-mode.md` 14,851 B / `2a90aee40e74`、《Code Mode quickstart》`/tools/code-mode/quickstart.md` 14,140 B / `54a9821f4879`、《Tool Search》`/tools/tool-search.md` 34,335 B / `53666796673d`，2026-11-19 实拉）

- **（r955A-1）工具面压缩有两种形态，且"压缩不一定更便宜"**：①**代码即编排**（Code Mode）——模型只看见 `exec`、`wait` 和少数"结构化结果过不了 JSON-only guest bridge"的 direct-only 工具，其余全部藏在 guest 程序里做 async 全局函数，靠 `catalog.search(...)` 找句柄；②**结构化检索**（Tool Search）——模型看见一个有界目录 + `tool_search` / `tool_describe` / `dispatch_action`。原文明确：**"Compaction is not always cheaper"**——小目录会多付 schema 开销，额外的发现轮次也可能抵消首轮省下的 payload。→ 判据：**小目录、模型写不好短程序 → 直接暴露**；大目录、需要搜索/组合/多工具编排 → 才压缩；把"上压缩"当默认优化是反的。**提升层**：模型/工作流。
- **（r955A-2）压缩后的索引必须是"有界且降级有序"，不是随机截断**：Code Mode 的 quick index 只给**最终可调用名 + 紧凑入参提示 +（可信工具声明了的话）紧凑输出提示**，省略描述、完整 schema、MCP 条目与溢出条目；入参提示会**保留整数与数值下界**（如 `offset?: number /* integer, >= 1 */`）；**预算溢出时只留必填参数，每一层对象以 `...` 结尾**，必填类型还要进一步缩写；**核心文件与 shell 工具签名永远排在最前**，其次才是声明了输出的工具——所以目录增长不会把核心工具的参数名挤没。Tool Search 的目录也一样：**按上下文窗口缩放，空间紧张时先缩短描述、再省掉工具名**，但**每个授权条目仍然可搜索、可调用**。另外索引挂在**稳定的 prompt 前缀**上，**目录变化不改写 `exec` 的 schema**。→ 判据：**压缩要有优先级顺序**（核心签名 > 必填参数 > 可选参数 > 描述），并保住"任何条目仍可达"。**提升层**：工具/工作流。
- **（r955A-3）降级不许悄悄改变模型可见的工具面**：Code Mode 打开但选中的执行器不可用，**run 直接失败，不静默回退到"全量直接暴露工具"**。`wait` 只在外层 Code Mode 结果给出 `status: "waiting"` 时才用它的**顶层 `runId`** 恢复；一个已完成的 cell 返回的后台 shell 操作带的是**它自己的 `sessionId`**，那**不是 Code Mode run id**，要用启用的进程控制工具另开一个 `exec` 去 poll。→ 判据：**两个 ID 不在同一层，混用会 poll 错对象**；**降级等于换策略，必须显式失败让人看见**。**提升层**：工具。
- **（r955A-4）跨 cell 无状态：变量不继承，状态靠显式存/取**：每个 `exec` 起**全新 JavaScript 上下文**，变量与函数**不跨 cell**（`wait` 恢复的是**同一个** cell）；跨轮/跨重启要用 `await store(key, value)` 与 `await load(key)` 存小 JSON。输出超预算时自动存成 `{truncated: true, reference: {id, bytes, count, shape, preview, previewTruncated}}`，下一次用 `results.load(id)` 取回。→ 判据：**"上一格算过的变量还在"是错觉**；要复用就先落成显式句柄。**提升层**：工具/工作流。
- **（r955A-5）采样预览看起来像 schema，但它不是契约**：`preview` 带的 `shape` 只是**采样观察**（最多 128 个节点、5 层、取首/中/末项，会标出异质值），**不是 schema，也不构成校验保证**；quick-index 行尾 `-> ?` 表示**输出形状未知**，此时首个 `exec` 必须**把最后那个 async 调用原样返回，或先保存成有界预览**，**不得在同一程序里把未知值喂给猜测字段的逻辑**——先看原始值/预览，再另起一个 `exec` 做依赖式组合。反过来，**已声明输出的工具可以在同一格内直接 select/call/transform**，不要为"看一眼"多花一个 `exec`。→ 判据：**声明输出 vs 采样预览 vs 形状未知**，是三档不同的可信度。**提升层**：模型/工具。

## r958B · 会话检索与提示装配六条：精确词找原文、语义找记忆（匹配规则两边不同）· 索引与消息同事务、只有 active branch 可搜 · 冷存档一归档即排除，打开才恢复 · 搜索超时≠没有匹配 · "可见性全开"是默认，摘录还带凭证 · 提示装配三层 + 缓存边界保字节（来源：OpenClaw 官方《Session search》`docs.openclaw.ai/concepts/session-search.md` 8,201 B / `998b09b72e10`、《System prompt》`/concepts/system-prompt.md` 32,524 B / `e259950d3d44`，2026-11-19 实拉）

- **（r958B-1）找原话与找记忆是两套检索，连匹配规则都不是一套**：`sessions_search` 检 **user/assistant 原文**、给 `sessionKey`+时间戳+角色+短摘录；要精确词句用它，要**持久记忆与语义召回**用 `memory_search`（session-memory corpus 是二者的语义补充）。三条匹配规则要分清：**agent 侧 `sessions_search` 是精确整词**；**Control UI 消息搜索**是"前面词全匹配 + **最后一个词按前缀**"（`session communi` 能命中 **session communication**）；**标题搜索把标点与连续空白当分词符**（`per session communi` 命中 **Per-session communication controls**），而**标识符搜索保持字面匹配**。→ 判据：**"搜不到"先问是哪种检索、哪种匹配**——用语义工具找原话、用整词工具找近似写法，都会得到假阴性。**提升层**：工具/可复用 Skill。
- **（r958B-2）索引与消息同事务写，只有 active branch 可搜，"indexing: true"只是完整性未确认**：新 user/assistant 消息**在持久化它们的同一事务里入索引**，所以索引**从不落后于活跃会话**；**工具结果、推理块、图片不入索引**；**只有转录的 active branch 可搜**。删除会话**在同一事务里删索引条目**；索引建立前的历史（如 `openclaw doctor` 导入的会话）与 **active branch 被 rewind 的会话**由**后台 reconciliation 在下次搜索时启动重建**。返回 `indexing: true` 的含义是**无法确认搜索完整性**，而**不一定在索引中**——命中仍可用，但可能不全，稍后重试。→ 判据：**"我搜过了没有"要先确认索引覆盖**；把 `indexing:true` 读成"正在建索引"会误判为"还没有这条"。**提升层**：工具/工作流。
- **（r958B-3）冷存档一归档即排除，只有"打开会话恢复历史"才重新可搜**：会话**一旦归档（archival 提交）就立刻从搜索里排除**；维护会**在有界写事务里分批删掉它们的旧全文行**，中断可在后续趟次续跑；**待清理期间也绝不暴露已归档命中**。历史变"冷"后**搜索不会自动恢复**——要等**该会话被打开、历史被恢复**才重新可搜。→ 判据：**"归档"是取回门槛，不是隐藏开关**；把"搜不到"当数据丢了，是没看归档状态。**提升层**：工作流/工具。
- **（r958B-4）搜索超时不等于"没有匹配会话"，边界值要当成契约**：单次转录搜索允许 **90 秒**（给派发与授权留出余量，reader 预算 60 秒，含 worker 准入）；**超时时应带 `sessionKey` 收窄到单会话或换更具体的词重试，不能得出"不存在"的结论**。查询必须含文本且 **≤4,096 UTF-16 code units**；一次最多 **25 条命中**；截断每条摘录到 **300 code units** 加省略号，整体 **32 KiB 结果预算**；**查询词按字面文本处理，标点不会变成数据库查询语法**。→ 判据：**给检索工具的失败语义写清楚**：超时=没查完、空结果=查过没有，两者不能合并。**提升层**：工具/可复用 Skill。
- **（r958B-5）"会话可见性全开"是默认，摘录还保留凭证——这是检索不是脱敏导出**：默认 `tools.sessions.visibility: "all"` 允许**非沙箱调用方跨 agent 检索、包括其他人的会话**；跨 agent 由 `tools.agentToAgent` 管（`enabled:false` 阻断，或用 `allow` 限配对，requester 自己的原生子代理与 ACP 子会话在 `tree`/`all` 下仍可达）；**per-peer DM 路由只分隔对话上下文，不限制 session-tool 可见性**。三条边界：**超出调用方有效可见范围的结果在应用 limit 之前就被剔除**；**沙箱 agent 只能看自己 spawn 的会话**（且 spawn 可见性开启时）；**incognito 会话始终排除**。而且**摘录保留转录原文、包括凭证**——所以它是**有界召回，不是脱敏视图**；搜索**不在请求间保留授权快照**，每次重新做可见性检查。→ 判据：**把会话检索当"跨用户数据通道"来配权限**，别把它当只读便利。**提升层**：工具/安全。
- **（r958B-6）提示装配分三层、provider 只能动三处；缓存边界靠"哪段稳定"来切，不靠"哪段重要"**：装配是 **纯渲染器 `buildAgentSystemPrompt`（不直读全局配置）→ `buildConfiguredAgentSystemPrompt`（叠 owner 显示、TTS、模型别名、记忆引用模式、委派模式等配置开关）→ 运行时适配器（收集工具、沙箱、频道能力、上下文文件、provider 贡献）**，好处是**导出的/调试用的 prompt 与真实运行同源**。provider 插件**只能替换三个命名核心段**（`interaction_style` / `tool_call_style` / `execution_bias`），或注入**缓存边界之上的稳定前缀**、**边界之下的动态后缀**；`before_prompt_build` 仍支持但**只用于兼容或真正全局的改动**。缓存边界按稳定性切：**Project Context、workspace 指令、固定执行与 provider 策略、通用 Runtime Context 指令在边界上**；**Tooling、Skills、Memory Recall、Model Aliases、工具级运行时指引、Care、Documentation、Sandbox** 与频道/单轮指引在边界下——所以**刷新工具目录或改授权后，缓存中的 workspace 前缀仍逐字节不变**；日期/时区/exec/子代理/媒体事实则走**Runtime Context 载体**，以保住对话历史前缀。子代理用 `promptMode: minimal`（省 Memory Recall/Model Aliases/身份/输出指令/Messaging 等，**但保留 Tooling、Care、Skills、Workspace、Sandbox、Runtime**），`none` 只留基础身份行。→ 判据：**想让"改了配置不破缓存"，就把易变内容全部放到边界之下或走每轮载体**；把稳定与易变混在一段，改一次就要重建整段前缀。**提升层**：工具/工作流。

## r962B2 · 上下文注入五条：base 只用线程稳定事实 · 人格父承子不承 · 引用按冷恢复重发 · 操作者策略优先 · 超限拒绝不截断（来源：OpenClaw 官方《Codex workspace bootstrap files》`docs.openclaw.ai/plugins/codex-harness-reference/workspace-bootstrap-files` 10,552 B / `cf98b991da77`，2026-11-19 实拉）

- **（r962B2-1）base 指令只用"线程稳定事实"渲染；每轮变化的事实留在各自载体，改 base 只在下次冷恢复生效**：普通线程用 `thread/start.baseInstructions` 替换模型提示，正文**只从线程稳定事实渲染**——**turn、channel、workspace 与 skill 这类事实继续走它们原有的载体**。变更传播有明确分档：**改过的 base 在已有线程的"下一次冷恢复"才到位**；**受限线程走轮换（rotate）**；**incognito 线程像任何通用策略变更一样直接拒绝**；**子问题 fork 携带父级当前 base**，所以和一个"在冷恢复时改了 base"的父级仍能对上。→ 判据：**注入层要分成"稳定骨架"与"每轮变量"**；把每轮变量写进 base，会让每次变化都要重建整个提示。**提升层**：工作流/模型。
- **（r962B2-2）人格、技能清单、记忆指引都是"父级专有层"，原生子 agent 不自动继承**：在受管 stdio app-server 上，**`SOUL.md`、`IDENTITY.md`、`USER.md` 被加到"仅父级"的模型请求指令里**；**私有中继保留原生 base/catalog 指令与历史不变，所以新送达的人格与用户画像上下文不会被原生 Codex 子 agent 自动继承**；**紧凑的已加载技能清单走同一个父级本地层**；**记忆插件的提示构建器拿到完整可用工具集（含延迟加载的插件工具），其指引同样走父级本地层**，与 `MEMORY.md` 的文件路由相互独立。另有两条路由：**heartbeat 轮通过协作模式拿通用主动性指引，监控 cron 的草稿追加到 heartbeat 提示而不是作为工作区上下文注入**；**该工作区有记忆工具时不把 `MEMORY.md` 内容粘进原生 Codex 的轮输入**，只加一条小的"工作区记忆指针"，让模型在需要持久记忆时用 `memory_search`/`memory_get`；**工具被禁用、记忆搜索不可用、或活动工作区与 agent 记忆工作区不一致时，才回落到有界的轮输入引用路径**；`BOOTSTRAP.md` 存在时走同一引用路径。→ 判据：**"谁能看到什么"要按层声明**；指望子 agent 继承父级人格，等于让分身带着没声明的偏好干活。**提升层**：工作流/模型。
- **（r962B2-3）bootstrap 引用只在"首轮/冷恢复/压缩后/内容变"重发，warm 轮省略，被丢弃则下轮补**：这些引用在**新原生线程的第一轮、冷恢复（含 Gateway 重启）之后、原生压缩之后，或其渲染内容变化时**引入；**一旦完整引用块已提交，后续 warm 轮就省略未变化的引用**；**如果提示装配把该块丢弃或截断，后面的轮次会再次引入它**；**跟踪是进程内的，引用内容仍是原生历史里的普通用户输入**。→ 判据：**重复注入与漏注入都是成本**；按"事件"而不是"每轮"注入，才能既不刷 token 也不丢上下文。**提升层**：工作流/工具。
- **（r962B2-4）操作者策略留在 base，本系统策略下移到 developer instructions 开头；空 systemPrompt 是撤回而不是回退**：当 Codex 配置设了 `model_instructions_file` 或 `instructions`（例如 `~/.codex/config.toml` 配 `appServer.homeScope: "user"`），**那份操作者策略继续作 base，本系统把自己的策略放在 developer instructions 的开头**。**`systemPrompt` 替换（包括空串）也替换 base instructions**，因为替换在默认引擎上换掉整个提示；此时**本系统发送空 base、且不把策略挪进 developer instructions，所以替换是唯一由它提供的策略**。**已有线程保留 ID 与历史**：变更后的 base 走冷恢复路径——**先结算并卸载该线程，再用 `thread/resume` 原地替换它保存的 base**。注意两个反直觉点：**单靠 `thread/resume` 上发 `developerInstructions` 并不会刷新 stock Codex 的模型可见策略**；**显式 `systemPrompt: ""` 是撤回，不是回落到更早的指令**。→ 判据：**"谁拥有提示"要写清优先级**；把空值当"用默认"，会让一次有意的清空变成一次静默的旧策略复活。**提升层**：模型/工具。
- **（r962B2-5）有界而不截断：prepared context 超 256 KiB 直接拒绝，超限就减预算而不是让它悄悄裁**：中继**对超大的 prepared context 直接拒绝而不是截断（上限 256 KiB）**；**模型请求体与 WebSocket 帧上限 32 MiB**——**超限时应减少 bootstrap/skills 预算或附件上下文**。请求路径也有区分：**不需要父级本地指令的请求保持原生 JSON 字节（含已有的 HTTP zstd 压缩）**；**需要父级本地指令的请求才注入有界指令**；**中继在转发前校验每个原生请求与当前父级注册**。→ 判据：**截断会把"上下文不全"伪装成"模型没理解"**；显式拒绝至少让失败停在能被看见的地方。**提升层**：工具/工作流。
