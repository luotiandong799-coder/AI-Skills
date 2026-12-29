# harness-decision-reuse · 知识库

## r1314C-1 · 决策单与四态拍板（来源：GitHub `paperclipai/paperclip`·`doc/design/DECISION-SHEET.md`，SHA `9203ba9ca1860704cd76b9d22cc364aa2d7e368c`，2026-12-14 r1314C 经 GitHub 工具实拉全文）
- 一行一个决策：编号 / 决策 / 推荐 / 爆炸半径 / 落点 / 状态（PENDING → APPROVED / OVERRIDDEN 带注 / DEFERRED）；批准后贴提交号，让决策能被代码反查。
- 爆炸半径写可核的量（零像素、N 个文件、只改名），不写"影响不大"；DEFERRED 写留给哪个后续动作与何时重开，OVERRIDDEN 写被推翻的原推荐。
- 同类合并先逐对核验：只有字节完全相同才提共享常量（实例：三处对比色里仅一对 `#f8fafc`/`#111827` 全同）；语义不同（主题色、合成背景、解析兜底）保留独立。
- 决策单是 Run 级交付物：把多份审计的开放问题收口到一处拍板，避免"每份文档各提一堆问题、没人定"。
## r1315C-2 · 复用前人审计结论要分三层：已验事实 / 不可映射比例 / 候选草案（来源：GitHub `paperclipai/paperclip`·`doc/design/PRIOR-ART.md`，SHA `695f805e4676751ab77cfaff7ce4e0a59bd6ee0a`，2026-12-14 r1315C 经 GitHub 工具实拉全文；逐串命中 `Its code never merged to master, but its findings are directly reusable` / `only 6 exact-value swaps possible out of ~220 audited drift sites` / `do not force-fit near-misses onto existing tokens` / `candidates for the human scale decision, NOT current master state` / `Master's current values differ — verify in the audit` / `learned the hard way`；全库 `prior art` 0 · `前人审计` 0 · `候选非现状` 0）
- **★先读"没合并的上一轮"**：代码不进主干不等于结论作废——把它的实测发现当本轮规划输入，能省掉重复踩坑；但要标清"分支/未进主干"，避免下游当已发布行为。
- **★把"不可映射比例"当硬输入**：220 处漂移只有 6 处能不改像素地同值替换 → 规划时就预期"要新铸大量对象"，不要硬套近似值（近似映射会改像素）。比例是别人实测出来的，直接当预算。
- **★结论分三层、各带标记**：①已验事实（带 commit 号）②集群/差距清单（可复核）③草拟规则（**候选，不是现状**，且现状值可能不同）。→ 判据：把草案当现状用，等于用别人的提案覆盖自己的现实。
- **★"踩过的坑"单列一行**：例如构建期内联会把字面量烘死 → 可调项必须放非内联块。这类坑只有真踩过的人写得出来，复用时优先继承，别再验一遍。
- **★接手前先问三句**：上一轮做过什么、哪些结论带 commit、哪些只是候选？答不出就说明这份 prior art 还没读懂。
- **分工**：r1314C-1 管决策单四态与拍板；本条管**复用他人结论时的证据分层**。→ **提升层**：工作流（接手前读 prior art）／可复用 Skill（三层标注模板）／模型（区分事实与提案）。触发词：prior art、unmerged findings、not same-value-mappable、candidates not current state、baked literals。

## r1317B-3 · 廉价变更令牌只证"没变"：相等可复用、不等不证明变了、列表不读正文（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/persistence.md`，SHA `73ff865358113648f52848de189b3cad6c7664c2`，2026-12-14 r1317B 经 GitHub 工具实拉全文；逐串命中 `equal revisions may be treated as an unchanged log; unequal revisions promise nothing, and write-ownership churn never changes one` / `session-query keys its cold-read cache on it` / `it plays no part in open, read, or resume` / `Session listing does not use either field to open cold logs: it reads headers plus identity-checked projection-cache hints only, so a cache or Session-format upgrade never turns startup into a body scan`；全库 `change token` 0 · `body scan` 0）

- **★令牌语义是单向的**：相等 → 可以当"没变"并直接复用；不等 → **什么都不承诺**（可能只是重写或租约变动），必须真读。→ 判据：**把"不等"当"变了"会触发无谓的全量重读**，把"不等"当"没事"会复用陈旧结果。
- **★revision 只在"同一后端实例 + 同一 id"内可比**：跨进程、跨机器、跨后端比 revision 是无效比较；缓存键要把实例身份与会话 id 一起纳入。
- **★列表只读头 + 身份校验过的投影缓存提示**：列目录不为打开冷日志正文；否则一次缓存冷掉或格式升级，启动就退化成全量正文扫描。→ 判据：**启动耗时随历史总量线性增长 = 列表在读正文**。
- **★令牌不进主路径**：它只服务派生只读模型的缓存判定，不参与 open / read / resume 的正确性判断；让主路径依赖它，就是在用一个"只证没变"的量做"证明变了"的事。
- **分工**：r773A 管"缓存键要覆盖全部真实输入"（正向完备）；本条管**廉价令牌能证明什么、不能证明什么**（反向不完备），重叠约 30%。→ **提升层**：工具（rev 比较点与缓存键）／工作流（启动不做正文扫描）／可复用 Skill（三问：这个令牌可比吗、不等意味着什么、列表读了几具正文）。触发词：opaque revision、equal may be unchanged、unequal promises nothing、ownership churn、no body scan、not in open/read/resume。

## r1318B-2 · 作用域层读不建层、回收按整层空、等值不等于同一条目（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/scope.md`，SHA `71ffe8a74b29d8784cc1aa5dcde0e9e71768c0e4`，2026-12-14 r1318B 经 GitHub 工具实拉全文；逐串命中 `Reads do not create layers: peek(undefined) means no overlay` / `merge() materializes insertion-ordered global named entries followed by scoped shadows` / `reclaim a scoped layer only when its complete ScopeLayer is empty` / `Registrations use one context for both visibility and Cordis effect ownership` / `AnonymousEntries<V> gives every append a unique identity so equal values remain independent` / `Iteration stays live within one nonempty table generation; draining the table detaches existing iterators from later insertions` / `Both return idempotent exact-entry undos`；全库 `整层为空` 0 · `迭代代际` 0 · `惰性创建` 1 处属命名概念、语境异 · `等值` 3 处属数值相等，语境异）

- **★读不建层，写才建**：查一个未出现过的作用域只返回“没有覆盖层”（`peek` 不创建），只有 `merge()` 才按插入序把全局命名项和分作用域影子项一起物化。→ 判据：**一次查询把层建出来 = 读操作在悄悄改内存形状**。
- **★回收按“整层空”，不按“某张表空”**：一层可能聚了多张命名/匿名表，只有**整层全部为空**才能回收该作用域状态，否则会连带丢掉兄弟表。→ 判据：**看到一张表空了就回收 = 隔壁表的数据跟着没了**。
- **★可见性与生命周期共用一个上下文**：注册既决定“谁能看见”，也决定“谁负责销毁”；撤销要先同步收一个 undo，再发可选通知，并返回**精确的 disposer**（嵌套组合效果要用它，公共 `dispose()` 才是并发调用者共等的静默边界）。→ 判据：**可见性一套、销毁另一套 = 迟早有注册没人收**。
- **★等值不等于同一条目**：匿名条目每次追加都给**唯一身份**，两条内容一模一样也各自独立；撤销是**幂等**且精确到条目。→ 判据：**按值去重匿名条目 = 删掉一条会连带删掉同值的另一条**。
- **★迭代有代际边界**：迭代只在**当前非空表的这一代**内保持实时；表被排空后，既有迭代器与后续插入脱钩（不会看到新来的）。→ 判据：**清空后仍给老迭代器喂新数据 = 读者看到不存在的顺序**。
- **分工**：r1317B-3 管廉价令牌与列表只读头；本条管**作用域层的创建/回收/身份/迭代边界**，重叠约 25%。→ **提升层**：工具（peek 不建层、整层回收判定）／工作流（注册即认领销毁责任）／可复用 Skill（三问：读会不会建层、回收看的是哪一层、等值是不是同一条）。触发词：peek no overlay、whole-layer empty reclaim、one context two roles、anonymous unique identity、generation-bounded iteration、idempotent exact undo。

## r1319C-1 · 测量快照必带三件：消费版本戳、脱离不可变、带符号增量；锚点复用有前提（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/token-meter.md`，SHA `1aa56a8d2412ee44f1c2cd30123ec0693d54bc7d`，2026-12-14 r1319C 经 GitHub 工具实拉全文；逐串命中 `logRevision` is the number of durable events consumed for every field in the measurement` / `equal to the next unread event seq` / `The snapshot is immutable and does not grow when the underlying replay fold advances` / `Signed repricing of current surface content relative to the baseline anchor` / `preserves growth and shrinkage relative to a matching anchor, repricing both sides under the same route` / `reused only when the latest successful call's canonical request envelope matches requestHeader and its total is no lower than that call's full route-priced anchor`；全库 `logRevision` 0 · `surfaceDelta` 0 · `锚点复用` 0）

- **★没有版本戳的测量不可比**：`logRevision` 记录这次测量消费掉的持久事件数，等于下一条未读事件的 seq；任何“这是哪一刻的数”必须能答出来。→ 判据：**拿两个没版本戳的数字做前后对比 = 自己在比不同时刻**。
- **★快照脱离且不可变**：底层重放折叠继续前进，已发出的快照不跟着长；引用出去的是值，不是活对象。→ 判据：**把活引用当历史快照 = 事后读到的数被别人改过**。
- **★增量必须带符号**：`surfaceDeltaTokens` 正负都保留，增长与收缩两侧在同一路由下重新定价；别只记“涨了多少”。→ 判据：**只记绝对增量 = 压缩省下的部分被算成新增**。
- **★锚点复用三个前提**：最新成功调用的规范请求信封与本次相同、其总量不低于该调用的完整路由定价锚、路由一致；任一不满足就整体重算；后来的成功请求替换更早的锚。→ 判据：**拿旧锚套新信封 = 系统性少算，且越用越偏**。
- **分工**：r1318C-3 管用量字段三段不相交；本条管**测量快照的可比性与锚点复用条件**，重叠约 20%。→ **提升层**：工具（快照带版本戳）／工作流（前后对比先对齐版本）／可复用 Skill（三问：哪一刻、可不可变、锚还能用吗）。触发词：logRevision、detached immutable snapshot、signed surface delta、anchor reuse preconditions。

## r1323A-2 · 能缓存的前提是"完整"，不是"有结果"；不完整观测可用不可存、坏条目快失败、代际变化只重试一次（来源：同上 `docs/subsystems/skills.md`，SHA `867507467471fddd33d0e6d7c266546d18db8a2a`，2026-12-14 r1323A 经 GitHub 工具实拉全文；逐串命中 `complete is true only when every registered provider completed without a concurrent catalog revision` / `Incomplete snapshots are not cached, so the next lookup retries discovery` / `A rejected list() is logged and omitted from an incomplete observation, while an explicit incomplete observation contributes usable candidates without making the result cacheable` / `malformed candidates fail fast as SkillError with SKILL_INVALID_DEFINITION` / `An in-flight discovery retries once when its provider generation changes; a second change returns the latest candidates incomplete and uncached` / `invalidate() clears completed catalogs only while that exact registration remains active`；全库 `SkillProviderObservation` 0 · `collectCacheMaxEntries` 0 · `provider 代际` 0 · `完整观测` 2 处属证据留存、语境异 · `不完整快照` 2 处属执行身份冻结、语境异）

- **★"拿到了结果"不等于"这次可以存"**：`complete` 只在**全部 provider 在稳定 revision 内完成**时为真；不完整快照**一律不缓存**，下一次查询重新发现。→ 判据：**把半份目录缓存下来**＝缺的那部分永远补不齐，而界面看着"一切正常"。
- **★可用与可缓存是两个权限**：显式不完整观测（`{candidates, complete:false}`）的候选**可以立刻被加载使用**，但**结果不可写进缓存**；被拒的 `list()` 记日志并从这次观测里省略，不拖垮其它 provider。→ 判据：**要么全有要么全无**＝一个远端源挂掉就让本地技能全不可用；反过来"能用就说明能缓存"＝把瞬时状态固化成长期结论。
- **★坏条目快失败，好条目不许被静默吞掉**：畸形候选抛 `SKILL_INVALID_DEFINITION` 直接失败；**但不允许"悄悄跳过"**——跳过等于目录里少一项且无人知晓。→ 判据：**catch 掉解析错误继续**＝技能消失了，日志里只有一行无关紧要的 warn。
- **★代际变化只重试一次**：发现进行中遇到 provider 代际变化重试一次；第二次变化返回最新候选但标记 incomplete 且不缓存。→ 判据：**无限重试**＝目录永远刷不出来；**完全不重试**＝拿到上一代的结果还当新数据。
- **★失效能力绑定"某一次注册"**：`invalidate()` 只在该次注册仍活跃时清已完成目录；注册失败或处置时 `signal` 中止。→ 判据：**旧 provider 的失效调用清掉新一代缓存**＝刚热起来的目录被莫名清空。
- **分工**：r1317B-3 管廉价令牌"相等才可复用、不等不承诺"；本条管**发现结果的可缓存准入与不完整态处置**，重叠约 30%。→ **提升层**：工具（缓存写入门 + 失效绑定注册）／工作流（不完整态继续干活但下次重试）／可复用 Skill（三问：这次完整吗、能用和能存是不是同一件事、坏条目是快失败还是被吞）。触发词：complete gating、incomplete not cached、usable vs cacheable、fail fast SKILL_INVALID_DEFINITION、retry once on generation change、invalidate bound to registration。

## r1324A-2 · 失败单元停在前缀：读面降级不整体失败，缓存行留在停止处（来源：docs/subsystems/session-projection.md，SHA 40f8fa71）

- **★一个单元抛错只停它自己**：该单元在这个会话里停在抛错事件**之前**，保留已接受的前缀、不再折后续事件，其它单元照常驱动；同一会话只告警一次。
- **★两种读面处置相反，不能混用**：快照读**不抛**——`meta[key].error=true`，只把**首个客户端可见**失败单元的抛错值放进 `error`（host-only 单元的失败只在 `meta` 里体现，不影响客户端读）；句柄读 `stateOf()` **直接抛**该值。
- **★缓存行留在停止点，重折有明确条件**：checkpoint 把该单元的行保留在停止的 seq（零 I/O 读可以照常服务这段精确前缀）；若从该行 seed 之后再撞同一失败，**丢掉 seed 单元、从初始状态重折**，而不是把坏前缀继续喂下去。
- **★版本号升级判据是"重放等价"，不是 schema 兼容**：只有当新增字段是可选、缺失时保留历史语义，且**旧检查点的后缀重放 ≡ 全量重放**，才允许不升版本号；schema 能接受不等于语义等价，必须先跑等价再决定。
- **分工**：r1323A-2 管"不完整快照不许缓存、下次重试"，本条管**缓存到一半失败了怎么留、读到坏前缀怎么办**；重叠约 30%。→ **提升层**：工具（缓存与读面降级）／工作流（部分失败隔离）。

## r1435A-3 · 经验要存成"带角色、关系、适用边界的锚点"，复用时先反向接地（来源：arXiv 2612.24958《BoRSI: Brain-Oriented Recursive Self-Improvement for Agents》，2026-12-15 提交，2026-12-18 r1435A 实拉摘要全文；逐串判重 `experience anchor` 0 · `经验锚点` 0 · `reverse grounding` 0 · `2612.24958` 0）

- **★机制**：episodic / long-term / working 三层记忆；长期记忆里 **Abstraction** 把"已诊断的 episode"连成可泛化的 **experience anchor**，锚点**显式带角色、关系、适用边界（applicability boundaries）**；**Reverse Grounding** 把角色绑到当前实体，重建任务特定的行动链；**独立验证**更新"支持还是限制"后续复用的证据。
- **★没写适用边界的经验，复用必越界**：锚点缺边界就只剩"上次这么做成了"，换场景照搬即错；边界是经验条目的一等字段，不是备注。
- **★复用前必须先接地**：把抽象角色替换成当前实体，再重建行动链——不接地直接套用等于拿别人的角色干自己的活。
- **★让独立验证决定这条经验还能不能用**：由独立验证更新证据，不由写入经验的那次任务自评。
- **实测（论文自报，未在本库复现）**：三个标准基准 + 一个长程软件工程基准领先；**held-out DeepSWE 解决 83.93%**，**AppWorld 电脑操作完成 94.64%**。
- **判据**：经验条目四件套 = 做法 / 角色 / 关系 / 适用边界；复用前三问：当前实体是否落在边界内、角色是否已接地、有无独立验证支持。**提升层**：可复用 Skill（经验条目模板）／工作流（复用前接地）。**触发词**：experience anchor、经验锚点、适用边界、反向接地、reverse grounding、独立验证。

## r1435A-4 · 无损要立"出现契约"，而且榜分不能代替存储审计（来源：arXiv 2612.25039《Lossless Is Not a Benchmark Score: An Occurrence Contract and Storage Audit for Agent Memory》，2026-12-15 提交，2026-12-18 r1435A 实拉摘要全文；逐串判重 `occurrence contract` 0 · `出现契约` 0 · `2612.25039` 0）

- **★无损性按"出现（occurrence）"计数，不按文本比对**：插件不拥有 transcript，宿主会 replay / retry / merge / restart，所以要立**出现契约**——① 宿主 transcript 里每个 occurrence 都被存下；② 一次 replay 不产生新条目；③ **有疑问时宁可存一份带标记的副本**（doubt favours a marked copy）；④ 仍有一部分情况保持 open，不假装已证。
- **★复现出的已知漏存很具体**：一条"被改动过的回复"如果既无时间戳也无 message id，就没被存进去。
- **★"无损"≠"无重复"**：真实网关 12 段会话里最终 transcript 每行都有存储匹配，但 **retries / undos / 外部投递常留下可见的第二份副本**。
- **★审计要看出具体行，不是"跑通了"**：v0.30.4 / v0.30.3 的存储审计各报 3 / 2 对行 FAIL，人工复核 5 条全部解释得通；按调用计 938 次调用里 932 条 prompt 各有独立存储匹配。
- **★榜分不能代替审计**：那批 v0.28.0 时代的榜单行**没跑压缩、也没走宿主 ingest 路径**，测的是原文全文 + 向量检索与每会话 1200 字符前缀，不是被测插件本身。
- **判据**：宣称"无损/全量"时，先给-occurrence 定义、再给"重放零新增"的硬条件、再给不确定时的标记副本策略；引用基准分前先核对"跑的是不是同一套东西、有没有走同一条 ingest 路径"。**提升层**：工具（存储审计）／工作流（无损契约）。**触发词**：occurrence contract、出现契约、replay 零新增、标记副本、存储审计、榜分代替审计。

## r1435C-1 · 运行时控制器：从"残余失败"反推放置点，本地策略按下游任务价值逐个装（来源：arXiv 2612.25069《AnchorOpt: Structured Runtime Optimization in Agent Harnesses》，2026-12-15 提交，2026-12-18 r1435C 实拉；逐串判重 `AnchorOpt` 0 · `backward localization` 0 · `2612.25069` 0）

- **★harness 管的是"有后果的运行时决策"**（工具调用、持久状态修改、错误恢复）；这些决策**联合优化很难**——干预放在哪决定能观察到什么、能执行什么；信号与策略必须一起设计；局部修改会沿下游轨迹互相影响。
- **★三步拆解**：① **backward localization** 从**残余失败**反推"有后果的决策点"，同时**运行时边界**限定可观测信号与可行干预；② 优化器**在可用信号下搜本地策略**，**搜索停滞时才扩信号表示**；③ 被接受的控制器**顺序安装**，每装一个重新挖残余，候选与演化中的现任按**下游任务价值**比较。控制器带**显式运行时激活与执行语义**。
- **★与全局提示优化互补**：与 GEPA 组合还能再涨；且在多个宿主模型/环境（BFCL Agent Memory、AppWorld）上都有效，论文另评了优化与部署成本、跨宿主迁移、重复执行可靠性、约束缓解的权衡。
- **判据**：新增运行时干预必须写四栏——决策点、依赖信号、激活/执行语义、裁决指标（下游价值而非"看起来更稳"）；信号不足先扩观测，不是先改提示。**提升层**：工作流／可复用 Skill。**触发词**：AnchorOpt、backward localization、残余失败、运行时边界、控制器安装。

## r1437C-3 · Harness Sensitivity Audit：分数是 harness 的函数，一次只改一个设置并同读四个行为（来源：arXiv 2612.06911《What Are We Actually Measuring? A Harness Sensitivity Audit (HSA) for Agent Benchmarks》，2026-12-04 提交，2026-12-19 r1437C 经 arXiv API 实拉摘要；逐串判重 `Harness Sensitivity Audit` 0 · `2612.06911` 0）

- **原文事实**：agent 被一个 harness 下的一个任务成功率（TSR）评判，而 harness 是模型外面的脚手架。不同部署的 harness 不同，某些选择直接决定"答案是否建立在它观察到的数据上""失败的调用会不会重试"。HSA 是一个可复用协议：**一次只改一个 harness 设置**（七个类别共 19 个变更），在 TSR 之外同时读四个行为——调用哪些工具（route）、取值是否来自它见过的数据（grounding）、失败后是否重查（verification）、缺数据能否补回（recovery）；只有当改动把 TSR 推离"未改 harness 重复运行"的波动范围才算有效应。
- **★量级**（SOP-Bench，五个族 11 个模型）：效应大小**随模型而变**。在真实工具之后列出 **30 个"长得像"的工具**，TSR 最多掉 **9pp**（把顺序打乱插进去时掉 **24pp**），但有一个模型在 **40%** 的运行里调用它们却**不掉分**。agent 在 **94–100%** 的运行里填了它不可能知道的字段。空工具结果会被说成"缺数据"却仍然作答；而**显式报错**让 SOP-Bench 上每个模型都更多重查。一条**短重查规则**挽回了因瞬时空白结果损失的成功率的 **57–70%**（三个模型中两个超出噪声）；加一个**abstain 选项**降低了"结果一直空还硬答"的比例，但要在干净运行上付代价。在另外四个 benchmark 与 τ²-bench 上，效应取决于任务与模型。
- **★判据**：① 报分必须同时报 harness 配置与溢出/重试策略；② 换 harness 等于换量尺，跨 harness 比分数无意义；③ 想证明"某个 harness 改动有用"，必须做单变量改动 + 重复运行基线，而不是整体换一套再比。
- **判重**：`Harness Sensitivity Audit`/`2612.06911` 0 命中；与既有"决策复用"条不同层——那条讲复用既有决定，本条讲**评估结果的可比性前提**。
- **提升层**：工具（敏感性审计协议）／工作流（单变量复现）／可复用 Skill（报分配置清单）。

## r1522A-1 · 状态放哪：表格型状态与键值变量不是一回事，容量上限触发的是"写失败"而不是"自动降级"（来源：docs.n8n.io `build/work-with-data/data-tables.md`，6,622 B，2026-12-22 r1522A 实拉；逐串命中 `Storing markers to prevent duplicate runs or control workflow triggers` / `By default, the total storage used by all data tables in an instance is limited to 200 MiB` / `When your data tables approach 80% of your storage limit, n8n displays a warning` / `Exceeding this limit will disable manual additions to tables and cause workflow execution errors during attempts to insert or update data` / `you can't share a data table on its own` / `It rejects a table from another project, even if you have access to that project` / `Direct programmatic access to data tables from a Code node isn't supported`）

- **★先按"形状"选载体，不要按习惯选**：官方对照表把两者切成两类——表格型状态（统一行列表格、行列表关系、结构化数据、绑定项目）vs 键值变量（跨项目可见、单值可展示、适合短值、能当表达式用）。→ 判据：**要按行查/按列汇总、要留历史行 → 表格；只是一个开关、阈值、密钥式短值 → 变量**。把幂等标记塞进变量、把配置塞进表格，都是过两天必踩的坑。
- **★容量上限的行为是"拒写"，不是"回退"**：默认全实例 200 MiB；到 80% 才给警告；**超限后手动新增被禁用、流程里的插入/更新直接报错**。→ 判据：状态表要有留存策略（按时间/状态归档或清理）与容量监控，别等它变成"每天第一件事是处理插入失败"。
- **★作用域是硬边界，不是建议**：每张表只属于一个项目，不能单独共享；节点**会拒绝另一个项目的表，即使你有那个项目的权限**。→ 判据：跨项目复用状态只能靠"复制+同步"，不能靠"给权限"；设计时就把状态表放在消费它的流程同一个作用域里。
- **★不能从代码节点直连表**：官方明确不支持在 Code 节点里通过内置方法/变量读表值，只能走表节点或 API。→ 判据：别设计"代码里查表"的架构；读写都要显式建模成节点/接口调用，这条路也是审计入口。
- **与 §r1507B-1（隔离优先于密度）分工**：那条管资源故障域，本条管**状态载体的选型与边界**。→ **提升层**：工具（状态载体语义）／工作流（幂等标记、留存与容量策略）／可复用 Skill（选型两问表）。触发词：data tables vs variables、200 MiB、80% 警告、超限写失败、跨项目拒用、Code 节点不能读表。

## r1523B-1 · 自主度是要"买"的：先选能解决问题的最低自主等级，再用 4 个问题证明更高的自主度值得（来源：同上，WaytoAGI 转载《203 页小书讲透 Agent Harness》`https://www.waytoagi.com/kb/ai-agents/little-book-agent-engineering`，2026-12-22 r1523B 实拉；逐串命中 `书中给出的架构顺序是：普通程序、工作流、路由器、Agent、多 Agent` / `灵活性随之增加，可预测性、调试便利和成本控制通常会变差` / `选择能够解决问题的最低自主程度，并为额外的自主性提供收益证据` / `定位过程经常需要临场判断；测试能提供反馈；工作副本可以回滚；修复真实问题通常值得消耗若干轮调用` / `将所有 CSV 每晚转成固定版式 PDF，普通程序就够了` / `将客服邮件分到 5 个队列，路由器可能已经足够` / `Agentless 和 SWE-agent 的讨论也说明，同一个任务可以采用不同架构`；全库 `最低自主` 0 · `架构光谱` 0）

- **★五级台阶从左往右买**：普通程序 → 工作流 → 路由器 → Agent → 多 Agent。每往右一步，换来灵活性，代价是可预测性、可调试性和成本控制。→ 判据：默认从最左端试，只有证明不够才右移；"上 Agent"不是默认选项。
- **★4 个问题决定要不要跨到 Agent**：① 定位/执行过程是否需要临场判断？② 是否有测试等反馈可用？③ 工作副本能否回滚？④ 修的是不是真实问题、值得烧若干轮调用？四项都"是"才成立；每晚把固定 CSV 转成固定版式 PDF ⇒ 普通程序；把客服邮件分到 5 个队列 ⇒ 路由器足够。
- **★为额外自主性要"收益证据"**：同一个任务可以有多种架构（Agentless 把定位、候选补丁、测试组织成固定流程；SWE-agent 让模型逐步探索），优劣要按**任务覆盖率、成本、可调试性**三项比，而不是按"看起来更聪明"。
- **★判据（自检三问）**：右移一级后，我能不能说出它多解决了哪些任务？多花多少调用？出错时能不能复现？三问答不上来就是过度自主。
- **提升层**：工作流（架构选型）／可复用 Skill（4 问 + 三指标选型表）。触发词：最低自主度、架构光谱、路由器 vs Agent、Agentless、SWE-agent、为自主性要收益证据。

## r1529B-2 · 复用的有效期由"输入快照"决定：partial 是独立结论态、resume 绑同一快照、分诊结论按条目跨次继承（来源：GitHub `openhackai/OpenHack`·`README.md`（SHA `f28a45807bf8508aabd9eca37a87c2c4ef5243e6`），2026-12-22 r1529B 经 GitHub MCP 实拉；逐串命中 `A scan with useful results and unfinished work is marked Partial. Its findings remain available, and resume retries unfinished tasks. A partial scan does not mean the codebase is clean` / `Resume requires the same source snapshot; after changing the source, start a new scan` / `Triage carries forward across scans of the same project; older reports remain available in scan history` / `Resumed scans retain their original provider, model, and configuration` / `Ctrl+C saves a checkpoint`）

- **★"部分完成"必须是独立结论态，不能折叠进成功或失败**：有可用结果但有未完成任务时标 `Partial`——已产出的结论照常可用，resume 只补未完成任务，且原文明确"partial 不等于干净"。判据：**把 partial 记成 success，就是把"没查完"读成"没问题"**；把它记成 failure，又会丢掉已经拿到的有效结论。三态是二值判断的替代，不是补充说明。
- **★resume 的前提是输入快照没变；源一变就必须重开一轮**：原文"Resume requires the same source snapshot; after changing the source, start a new scan"。判据：**断点续跑复用的是什么"已结算的判断"，就必须钉住判断所依赖的输入版本**——输入换了还续跑，等于把旧结论贴到新对象上。与既有"saved profile 优先级""缓存键内容寻址"同族，但本条的对象是**整轮任务的部分结果**，不是单次查询。
- **★分诊结论按条目跨次继承，不按报告继承**：同一项目的新一轮扫描继承上次对**单条发现**的处理结论（open/resolved/dismissed、备注），旧报告仍留在历史里可查。判据：**"人工已经判过的东西"才是该复用的单元**——按整份报告复用会连"已修掉的问题"一起继承成待办；按条目复用才能做到"修过的不再报、没修的仍然报"。续跑还要钉住原来的模型与配置，换配置续跑等于混了两种口径。
- **提升层**：工作流（三态结论、快照绑定续跑、结论按条目继承）/ 可复用 Skill（长任务的验收口径）。触发词：Partial、does not mean the codebase is clean、resume same source snapshot、triage carries forward、item-level inheritance、checkpoint on interrupt、resume retains provider model。

## r1523B-3 · 自主度是要"买"的：先选能解决问题的最低自主等级，再用 4 个问题证明更高的自主度值得（来源：同上，WaytoAGI 转载《203 页小书讲透 Agent Harness》`https://www.waytoagi.com/kb/ai-agents/little-book-agent-engineering`，2026-12-22 r1523B 实拉；逐串命中 `书中给出的架构顺序是：普通程序、工作流、路由器、Agent、多 Agent` / `灵活性随之增加，可预测性、调试便利和成本控制通常会变差` / `选择能够解决问题的最低自主程度，并为额外的自主性提供收益证据` / `定位过程经常需要临场判断；测试能提供反馈；工作副本可以回滚；修复真实问题通常值得消耗若干轮调用` / `将所有 CSV 每晚转成固定版式 PDF，普通程序就够了` / `将客服邮件分到 5 个队列，路由器可能已经足够` / `Agentless 和 SWE-agent 的讨论也说明，同一个任务可以采用不同架构`；全库 `最低自主` 0 · `架构光谱` 0）

- **★五级台阶从左往右买**：普通程序 → 工作流 → 路由器 → Agent → 多 Agent。每往右一步，换来灵活性，代价是可预测性、可调试性和成本控制。→ 判据：默认从最左端试，只有证明不够才右移；"上 Agent"不是默认选项。
- **★4 个问题决定要不要跨到 Agent**：① 定位/执行过程是否需要临场判断？② 是否有测试等反馈可用？③ 工作副本能否回滚？④ 修的是不是真实问题、值得烧若干轮调用？四项都"是"才成立；每晚把固定 CSV 转成固定版式 PDF ⇒ 普通程序；把客服邮件分到 5 个队列 ⇒ 路由器足够。
- **★为额外自主性要"收益证据"**：同一个任务可以有多种架构（Agentless 把定位、候选补丁、测试组织成固定流程；SWE-agent 让模型逐步探索），优劣要按**任务覆盖率、成本、可调试性**三项比，而不是按"看起来更聪明"。
- **★判据（自检三问）**：右移一级后，我能不能说出它多解决了哪些任务？多花多少调用？出错时能不能复现？三问答不上来就是过度自主。
- **提升层**：工作流（架构选型）／可复用 Skill（4 问 + 三指标选型表）。触发词：最低自主度、架构光谱、路由器 vs Agent、Agentless、SWE-agent、为自主性要收益证据。

## r1534B-1 · 分数低先判是"执行/交付损耗"还是"能力缺口"：同权重下换 harness 能追回 18.8 个点 · 来源：Hugging Face Blog《A Better Harness Can Unlock Smaller Models》（adaptionlabs，2026-12-17 更新，2026-12-22 r1534B 实拉 134,878B；原文 adaptionlabs.ai/blog/a-better-harness-can-unlock-smaller-models）
- **同一个模型，分数由 harness 决定一大半**：Harvey Legal Agent（LAB）140 个留出任务，只换 harness（工具、上下文管理、执行循环、交付校验），Qwen 的 criterion pass rate 从 **67.10% → 85.92%**；再叠加后训练才到 88.03%。→ 判据：看到低分先问"跑完有没有可用文件/有没有卡在畸形工具调用/有没有被大文件读崩"，再问"模型是不是不会"。
- **失分归因先看轨迹**：该项目里大量失分发生在**执行与交付阶段**（跑完没有可用文件、在畸形工具调用上打转、读大文件后丢指令），法律答案质量根本还没被评到。
- **四刀最有效**：限制单次读入体积（bounded file reads）、工具错误返回**可操作**信息、上下文压缩时**保住关键状态**、退出前**校验产物**。这一刀组把"写不存在路径导致的失败"从 120 次降到 0。
- **能追回来的与追不回来的要分开**：harness 追回的是模型本已具备的能力；后训练加的是它本来没有的能力。同 harness 下换更大模型仍可能正确，但要把"能力不足"与"上下文/工具/交付失败"分开判，否则永远在换模型。
- **token 不是解释项**：同一模型下优化后 harness 84.13%（目标 Prime Agent 0.79 个点内）却只用 54% 输入 token（8.06M vs 17.48M）；另一家 harness 只用 6.38M token 但只得 75.40%——"省 token"与"答对"是两个独立轴。
- **顺序**：先把执行损耗压掉，再谈后训练/换模型——可靠 harness 产生的轨迹才是干净证据（全准则通过率 5.67%→9.22% 是在 harness 优化后后训练才拿到的）。
- **判重**：与 §r1263A 系列（harness 指纹/audit）、§r1504B-1（并行道契约）分工——那两条管 harness 的**记录与并发**，本条管**分数归因与四刀优先级**；全库 `criterion pass rate` 0 命中、`67.10%` 0 命中、`bounded file reads` 0 命中。
- **★提升层**：模型（何时该换模型、何时该修 harness 的判据）／工作流（四刀顺序）／可复用 Skill（失分归因三问：跑完了吗·产物可用吗·错误可操作吗）。触发词：harness vs model、execution loss、delivery validation、pass rate、token 不是解释项。

## r1534C-3 · 把"流程约束"与"执行模型"拆成两层：同一条审查流水线，可以换谁来跑，产出格式不换 · 来源：GitHub `alibaba/open-code-review`·`README.md`（SHA `e7ddddc058a250a41e247c257f287ebb55f92071`，2026-12-22 r1534C 经 GitHub MCP 实拉；逐串命中 `Delegation mode` / `Your current coding agent, following OCR's review pipeline and guardrails` / `OCR's CLI and skill together provide the review pipeline and guardrails: file selection, rule resolution, coverage requirements, and structured reporting` / `The host agent performs analysis, positioning, and reporting within that workflow; it does not run OCR's full native pipeline` / `No separate LLM configuration or credentials are needed in OCR` / `A host-agent subscription is not automatically an API credential for native mode` / `It skips OCR provider setup, not the host agent's own authentication, usage limits, or costs`）

- **★两层拆分的具体切法**：**流程层**（文件选择、规则解析、覆盖要求、结构化报告格式）由工具/CLI 提供；**分析层**（读全文件、搜代码库、跨文件取上下文、定位、写结论）由执行模型提供。两种执行主体——工具自带模型（native）或宿主 agent 的模型（delegation）——跑的是**同一条流水线与同一套护栏**。判据：能不能换执行者而不改交付格式，是"流程是否被固化"的试金石；换个人就换一套做法，说明流程还留在人的提示词里。
- **★没有独立凭据时，正确降级是 delegation，不是退回裸提示**：没有自己的模型 key，就用宿主 agent 的模型执行，但**仍由工具提供文件选择/规则解析/覆盖要求/报告结构**。判据：缺 key 时第一反应应该是"换执行者、保流程"，而不是"手写一段提示词让模型自己看着办"——后者把覆盖与格式一起丢了。
- **★"省了一个 key"不等于"省钱"**：delegation 只是跳过工具侧的 provider 配置，**宿主 agent 自己的鉴权、用量上限与成本照旧计入**；而且宿主 agent 的订阅凭证**不是**工具侧 native 模式的 API 凭证，两者不可互换。判据：算成本时按"实际执行者"记账，不要因为"没配 key"就当成零成本。
- **★delegation 是缩水版，要明说缩到哪**：宿主 agent 只跑"分析 + 定位 + 报告"，**不跑工具侧的完整 native 流水线**。判据：对外承诺质量前，先确认自己是哪一档执行者，别把 delegation 的结果当成 native 的能力上限。
- **判重**：§r1534B-1 管"分数低先判执行损耗还是能力缺口"（归因），§r1529B-2 管"复用有效期由输入快照决定"（复用边界）；本条管**约束层与执行层的切分方式、以及缺凭据时的降级路径与成本归属**，重叠约 20%。
- **提升层**：工作流（换模型不换流程的落地方式）／可复用 Skill（"流程层 / 分析层"两栏切分表）。触发词：delegation mode、native mode、pipeline and guardrails、host agent's own authentication、not an API credential、coverage requirements、structured reporting。

## r1552C-1 · 已审定答案库是"快车道"不是缓存：命中即直出，阈值定错会用错答案答对问题（来源：docs.dify.ai `en/cloud/use-dify/monitor/annotation-reply`，176,132 B HTML，2026-12-23 r1552C 一手实拉；逐串命中 `returns your pre-written answers instead of generating new responses` / `System searches existing annotations for semantic matches` / `If a match above the similarity threshold is found, returns the curated response` / `Changing the model regenerates all embeddings` / `Higher values require closer matches` / `Questions that consistently miss your annotations indicate gaps in coverage` / `Match Quality`）

- **★结构是"先检索审定答案，命中就直出，不命中才生成"**：这条快车道专治"关键问答不能飘"（政策、产品参数、客服口径）。命中时不走模型，**幻觉与措辞漂移同时被消掉**，也省一次生成。
- **★成败全在相似度阈值**：阈值高＝只认几乎一样的问法（大量本该命中的落到生成路径）；阈值低＝**拿错的审定答案回答另一个问题**（比让模型生成更糟，因为答案看起来"权威"）。→ 判据：先从中等阈值起，用**命中率**调；把"匹配质量"当独立指标看，不只看命中数。
- **★换 embedding 模型会全量重算向量**：换模型等于重建匹配空间，历史阈值经验全部作废，换完必须重新看命中分布。
- **★维护靠命中统计，不靠感觉**：命中多的扩成模式；**从不命中的删掉**（占位还拖慢匹配）；"总是没命中"的问题＝**覆盖缺口**，优先补；同时盯相似度分数，防误命中。
- **提升层**：工作流（审定答案前置、生成兜底）／可复用 Skill（"答案库是快车道不是缓存"）／工具（阈值、embedding、命中分析）。触发词：annotation、审定答案、相似度阈值、命中率、覆盖缺口、embedding 重算。

## r1559B-3 · 元数据式新鲜度判定有"中段盲区"：缓存失效只能是尽力而为（来源：GitHub `alibaba/open-code-review` README（SHA 522abc9aa30591ede1d286435c8bd7fd5d3b0d74，2026-12-23 r1559B 经 GitHub MCP 实拉全文）；逐串命中 `Cache invalidation is best effort` / `If you edit only the middle of a large journal and preserve its file identity, size, timestamps and sampled ends, the list may show an outdated summary` / `Remove .ocr-list-v1.cache from the repository session directory to rebuild it on the next listing`）
- **★失效判据决定了盲区在哪**：靠"文件身份 + 大小 + 时间戳 + 首尾采样"判断变没变，那么**只改中段、且把大小/时间戳/首尾都保住**的编辑就查不出来——缓存照旧返回旧摘要。
- **★所以缓存失效只能是 best-effort**：写文档时要明说"可能过期"，并给一条**手动重建**路径（删缓存文件/强制刷新），不要承诺"永远最新"。
- **★判据**：凡"用元数据判断内容是否变了"的地方（构建缓存、去重、增量索引、会话列表），要么补内容哈希，要么提供显式失效开关；两者都没有，就在结论里标注"未核实是否最新"。
- **判重**：`wb-artifact-verification` r1558 区讲内容寻址与复现，`harness-decision-reuse` 主节讲决策复用；本条讲**失效判据本身的盲区与 best-effort 语义**，`sampled ends`／`mid-file edit` 全库 0，重叠约 25%。
- → **提升层**：工具（缓存失效设计）／工作流（何时必须强刷）。触发词：best-effort invalidation、metadata freshness、mid-file edit、rebuild cache。

## r1562B-1 · 策略写法决定"整轮降级"：一个写错名字的 deny 就能把原生工具全拿走（来源：docs.openclaw.ai `plugins/codex-harness/restricted-turns`（正文 29,142 字符，2026-12-23 r1562B 一手实拉）；逐串命中 `OpenClaw checks the tool policy when each turn starts` / `If the policy has a rule that Codex can't enforce on its own tools, the turn is restricted` / `Policy changes apply from the next turn` / `A deny with a wildcard, an unknown name, or any name not listed below` / `Codex has no native shell, file tools, Code Mode, MCP servers, native hooks, or subagents` / `OpenClaw supplies the tools your policy allows` / `The workspace AGENTS.md still applies` / `A restriction on the whole conversation keeps the same thread. A temporary one uses a temporary thread` / `the turn fails before the model runs` / `Denying sessions_spawn or subagents doesn't block Codex's own spawn_agent` / `maxSpawnDepth (default 5)` / `Ring zero ... has only the openclaw tool and ignores workspace instructions`）
- **★受限轮是"策略写得引擎认不出"的副作用，不是显式开关**：每轮开始查策略；出现**有限 allow 清单 / 单次运行白名单 / disableTools**，或 **deny 里带通配符、未知名字、不在已知名单里的名字**，该轮就降级。→ 判据：写 deny 必须只用引擎认识的确切工具名；写错一个名字的代价是整轮失去原生能力。
- **★降级后丢掉的是整套原生面**：无原生 shell、文件工具、Code Mode、MCP servers、原生 hooks、子代理；宿主只补上策略允许的工具；`AGENTS.md` 仍然生效。→ 判据：受限轮里"跑不了命令/读不了文件"不是环境坏了，是策略降级；先查策略再看环境。
- **★作用域决定线程**：整会话限制沿用同一 thread；临时限制用**临时 thread**，之后回到正常 thread。策略改动**从下一轮起**生效。→ 判据：临时限制别期待"这一轮立刻干净"，下一轮才生效。
- **★某些 deny 会连带关掉宿主功能，托管配置强制开启则轮子直接失败**：如 deny `plugins` 关掉工具建议/推荐插件，deny `get_goal` 关掉建目标，deny `web_search` 把搜索设为 disabled；若托管配置强制要求这些能力，**轮在模型运行前就失败**。→ 判据：deny 前先查它联动哪些功能，否则不是"少一个工具"而是"整轮跑不动"。
- **★两个常见误判**：deny `sessions_spawn`/`subagents` **不拦** CLI 自带的 `spawn_agent`；deny `computer` 会关掉所有 Computer Use 插件但**不构成受限轮**（shell、看图、浏览器插件照旧）。→ 判据：想禁子代理要禁对那一层；想关电脑操作别以为顺手关掉了整轮。
- **★深度上限只作用于隐藏子代理**：到 `maxSpawnDepth`（默认 5）的隐藏子代理不能再起 CLI 子代理，但保留原生 shell 与文件工具；可见会话无此限制。→ 判据：深层委派失能先看是不是撞了隐藏层深度。
- **判重**：`restricted turn` 仅出现在 §r1562A-1 的一句背景里（"受限轮宿主送副本"），无判定规则；`disableTools` 在 `rule-gate-authoring`/`agent-capability-assembly` 只作开关名提及。**提升层**：工具（策略写法与降级矩阵）／工作流（排障顺序：先看策略档再查环境）。触发词：restricted turns、tools.allow、deny 通配符、native tools 被拿走、maxSpawnDepth、Ring zero。

## r1563A-1 · 预置执行上下文的三条"不传递"：路径不授权后续轮、准备态绑定请求者与模型、凭据不进请求覆盖（来源：docs.openclaw.ai `plugins/sdk-agent-harness/core-ownership`（正文 18,886 字符，2026-12-23 r1563A 一手实拉）；逐串命中 `A prepared path does not grant later turns permission to read it` / `If the model or requester changed, the turn is rejected; retry it` / `If approval settings cannot be read, the tools deny by default` / `Do not copy inherited credentials into tool request overrides or saved thread configuration` / `is a fragment to append to GIT_CONFIG_PARAMETERS, not a replacement` / `Keep unrelated Git parameters` / `An explicit native value, including an empty string, replaces the inherited base before you append`）
- **★"已经准备好"不等于"已授权"**：宿主为某一轮预置的可读路径（`prepareInputAttachments` 返回的 execution-only note），**只对这一轮有效**——原文 `A prepared path does not grant later turns permission to read it`。→ 判据：不要因为上一轮读过就把路径当成已批准；下一轮要么重新过策略，要么显式再请求。
- **★准备态与身份绑定，换人就作废**：预置的搜索策略（`allowed` / `persistentAllowed` / `modelRef` / `requesterFacts`）一旦 **model 或 requester 变了，该轮直接拒并要求重跑**；侧问构造器必须原样转发该策略。→ 判据：把"谁在问、用什么模型"写进预置对象，别让缓存跨身份复用。
- **★读不到策略就默认拒绝**：审批设置读不出来时，工具面按 **deny by default** 构造。→ 判据：权限状态未知时选"关"而不是"开"，与"配置读失败不等于没有限制"同一取向。
- **★凭据与配置参数只做"追加/合并"，不做覆盖**：继承来的凭据**不得复制进工具请求覆盖项或保存的线程配置**；本地 Git 参数是**追加片段而非替换**，无关参数必须保留，显式空串才算清空继承基线。→ 判据：合并式注入 > 覆盖式注入；覆盖会静默丢掉别人的配置。
- **判重**：`prepared path` 0 命中 · `requester changed` 0 命中 · 库内 `fail-closed`/`默认拒绝` 讲的是策略表达式与残留回收（§r1562B-1、§r1562C-2），本条讲**预置态的作用范围与绑定关系**，重叠约 25%。**提升层**：工具（预置对象的作用域与合并语义）／工作流（换模型/换人即失效的授权复核）。触发词：prepared path、execution-only note、requesterFacts、deny by default、append not replace、credential copying。

## r1563C-2 · 后台补全的隔离规格与"保存的文本≠模型看到的历史"（来源：docs.openclaw.ai `plugins/codex-harness/runtime-behavior`（5,906 字符），2026-12-23 r1563C 一手实拉；逐串命中 `session titles and memory summaries run in a private temporary Codex home, with a read-only sandbox and no tools, apps, or MCP servers` / `Your hooks don't run; administrator-managed hooks do` / `A custom appServer.command must be an executable or a Node script. Inline shell commands fail with an isolation error` / `Show full output, copy, and download use the saved text, up to 2,000,000 characters for each field. Results over the limit are marked unavailable` / `The saved text isn't always what the model saw, because Codex can shorten its history later` / `Calls from a Code Mode script appear once, with the script in their Execution details. A failed script keeps its own row`）
- **★后台小任务要单独开"空房间"跑**：会话标题与记忆摘要这类附属补全，跑在**私有临时 home + 只读沙箱 + 无工具/应用/MCP** 里；**用户自定义 hooks 不执行，管理员 hooks 执行**。→ 判据：附属生成任务一旦共享主环境，就会继承工具权限与用户钩子副作用。
- **★入口只收可执行文件或脚本，不收内联 shell**：自定义 `appServer.command` 必须是可执行文件或 Node 脚本，**内联 shell 命令直接报隔离错误**。→ 判据：把"配置里塞一行 shell"当便捷，等于把隔离边界打穿。
- **★保存的文本不等于模型看到的历史**：`The saved text isn't always what the model saw, because Codex can shorten its history later`。→ 判据：复盘"模型为什么这么答"时，别拿保存的完整输出当输入证据；上下文可能已被缩短。
- **★导出有硬上限且超限即不可用**：单字段保存上限 **2,000,000 字符**，超过标记 unavailable（不是截断）。→ 判据：大输出要么分片落盘，要么先摘要；超限时别期待"能看到前面一部分"。
- **★脚本调用的记录粒度**：Code Mode 脚本发出的调用**只出现一次**并把脚本放在 Execution details 里；**失败的脚本单独占一行**。→ 判据：审调用链时先看脚本行，避免把一次脚本执行误读成 N 次独立调用。
- **判重**：`background text completion` 0 · `read-only sandbox` 0 · `Show full output` 0；`not secret-masked`（不脱敏）已由 §r730B 与 §r1562A-2 覆盖，本条不重复只引用；与 §r1563A-1（预置态不传递）分层。**提升层**：工具（附属任务隔离与导出上限）／工作流（复盘取证的正确读法）。触发词：temporary Codex home、user hooks don't run、appServer.command inline shell、2,000,000 chars、saved text ≠ model input。

## r1567A-2 · "这次动作到底算不算结算"要靠执行事实上报，不能看展示文本推断（来源：docs.openclaw.ai `plugins/sdk-agent-harness/sessions-and-results` 285,410 B HTML / 1,720 词，2026-12-23 r1567A 一手实拉；逐串命中 `must call AgentHarnessAttemptParams.observeToolTerminal when each tool finishes, before the attempt result is finalized` / `without these reports OpenClaw can miss a failed change` / `Set executionStarted: false when validation, approval, or another guard stopped the call` / `If dispatch may have happened, report true` / `Do not infer failure from display text` / `An unresolved mutating failure clears only after the matching action succeeds`）

- **★"工具跑完了"必须在定稿之前逐个上报**：每个工具结束时上报终态（协议 call id + 标准工具名 + **经准备/钩子改写后真正到达工具的参数** + 原始结果或抛出的错误）。类型上这是可选字段，**但不报就会漏掉失败的变更**。→ 判据：**结果汇总表里的"成功/失败"必须来自上报事实，不来自工具自己打印的那句话**。
- **★"没开始"与"开始了但结果未知"是两种事实，不能合并**：被校验、审批或其他守卫拦下的，报 `executionStarted: false`；**只要派发有可能发生，就必须报 true**。→ 判据：把"被拦下"记成"失败"会误导重试策略，把"可能已派发"记成"没开始"会造成重复副作用。
- **★不要从展示文本推断失败**：展示层文本只为人看；失败要由结构化字段（`outcome: "failure"` + 运行时给的失败字段）表达。→ 判据：**日志里"报错了"不等于动作失败，"看起来成功"也不等于成功**。
- **★未解决的变更失败会一直挂着，直到"对应动作真的成功"才清除**：不是重试一次就洗白，也不是超时自动清。→ 判据：收尾前先确认**挂账的变更失败有没有被同一动作的成功抵消**；没抵消就得在结论里写明"仍处于未解决状态"。
- **提升层**：工具（终态上报契约）／工作流（收尾前核挂账）。
- **判重**：全库 `observeToolTerminal` 0 · `lastToolError` 0；与 §r1563C-2（保存文本≠模型输入）分工：那条管**历史被缩短**，本条管**动作是否真的发生/失败**，重叠 <15%。

## r1435A-3 · 经验要存成"带角色、关系、适用边界的锚点"，复用时先反向接地
- **★没写适用边界的经验，复用必越界**：经验锚点（experience anchor）必须显式带**角色、关系、适用边界**三样，缺了边界就只剩"上次这么做成了"，换场景照搬即错。
- **★复用时先做一次"反向接地"**：把抽象角色替换成**当前实体**，再重建任务特定的行动链；不接地就直接套用，等于拿别人的角色干自己的活。
- **★谁能决定这条经验还能不能用：独立验证**：由独立验证更新"支持/限制后续复用"的证据，而不是由写入经验的那次任务自评。
- **实测（论文自报）**：三层记忆（episodic / long-term / working）+ Abstraction + Reverse Grounding，在三个标准基准与一个长程软件工程基准上领先；**held-out DeepSWE 解决 83.93%**，**AppWorld 电脑操作任务完成 94.64%**（arXiv 2612.24958，2026-12-15；数字为论文自述，未经本库复现）。
- **判据**：经验条目四件套 = 做法 / 角色 / 关系 / 适用边界；复用前三问：当前实体是否落在边界内、角色是否已接地、有无独立验证支持。**提升层**：可复用 Skill（经验条目模板）／工作流（复用前接地）。**触发词**：experience anchor、经验锚点、适用边界、反向接地、reverse grounding、独立验证。

## r1435C-1 · 运行时控制器：从"残余失败"反推放置点，本地策略按下游任务价值逐个装
- **★先定位、再放策略**：从**残余失败**反推哪些决策真的关键（backward localization），同时用**运行时边界**限定"能看到什么信号、能改什么"——不问"哪条提示能更聪明"，问"在这个点上，可用信号能否支撑一次干预"。
- **★信号不够就扩信号表示，而不是硬调提示**：优化器先在**现有信号**下搜本地策略，**搜索停滞时才扩信号表示**（如加新观测点），再继续搜。
- **★控制器要逐个装入并按下游价值裁决**：被接受的控制器**顺序安装**，每装一个就**重新挖残余**，候选与"演化后的现任"按下游任务价值比较——不是一次性换掉整套提示。
- **★与全局提示优化互补**：本地运行时优化与全局提示优化（GEPA）叠加还能再涨——两者不是替代关系。
- **判据**：给 agent 加"运行时检查/重试/回退"时，必须写清三件事——它挂在哪个决策点、依赖哪些可用信号、按什么下游指标裁决是否保留；缺任一项就是在赌。**提升层**：工作流（运行时控制）／可复用 Skill（控制器模板）。**触发词**：AnchorOpt、backward localization、残余失败、运行时边界、控制器安装、GEPA。

## r1437C-3 · 分数是 harness 的函数：一次只改一个设置、同时读四个行为，才知 TSR 在量什么（来源：arXiv 2612.06911 HSA，2026-12-04 提交，2026-12-19 r1437C 实拉；逐串判重 `Harness Sensitivity Audit` 0 · `2612.06911` 0）
- **★协议**：一次只改一个 harness 设置（19 个变更、七类），读 TSR 的同时读四个行为——调用哪些工具（route）、取值是否来自它看过的数据（grounding）、失败是否重查（verification）、缺数据能否补回（recovery）；只有**超过未改 harness 重复运行的波动**才算效应。
- **★量级**（SOP-Bench，5 族 11 模型）：真工具之后列 30 个"长得像"的工具，TSR 最多掉 **9pp**（打乱插入时 **24pp**），但有一个模型在 **40%** 运行里调用它们却不掉分；agent 在 **94–100%** 运行里填了自己不可能知道的字段；空结果被说成"缺数据"却照样作答，**显式报错**反而让所有模型更多重查；一条短重查规则挽回瞬时空结果损失的 **57–70%**（三个模型中两个超出噪声），abstain 选项减少自信错答但有干净运行成本。
- **判据**：报分必须带 harness 配置；换 harness 就是换量尺，跨 harness 比分数无意义。**提升层**：工具（敏感性审计协议）／工作流（复现与对比）。

## r1438A-2 · "温室沙箱"里的能力是虚高：换一个单变量偏移的环境就掉一半（来源：arXiv 2612.28863《TwinEnv-Bench》，2026-12-17 提交，2026-12-19 r1438A 实拉；逐串判重 `TwinEnv` 0 · `环境错配` 0 · `greenhouse` 1 处为无关语境）
- **★结构性错配**：训练与评测都在宽容默认值的同构容器里，模型没学过"先探宿主再动手"；把同一批任务放进**单变量偏移的孪生环境**（显式报错的 exposed 型、静默但可发现的 latent 型），能力立刻显形。
- **量级**：93 任务 × 9 前沿模型、5,022 条配对轨迹——基线 99.0% 掉到端到端 **48.3%**、三跑稳定 **33.6%**，零反向跃迁；失败样本里 **57%** 即便探测到也没把宿主约束翻成边界安全代码。
- **★pre-flight 提示是脆弱 workaround**：一句"先检查环境"的系统提示最多 +29.5pp，但带 **+62%~+149%** blanket token 开销、把强模型在 exposed 偏移上打掉 **11.7pp**、被外部 scaffold 抑制探测时直接失效，饱和后仍留 **72.8%** 天花板（93 题里 47 题 <80%）。
- **判据**：任何"在 X 上 99%"的数字先问环境是否同构、默认值是否宽容；跨环境比较必须报偏移类型（exposed/latent）与探测是否被抑制。**提升层**：工作流（评测环境设计）／可复用 Skill（环境适配检查单）。触发词：greenhouse、环境错配、latent shift、pre-flight 提示、探测抑制。

## r1438C-1 · 别审"策略代码"，审"每一个决策"：策略-机制分离让在线自演化可无人值守（来源：arXiv 2612.28558《Let It Go: Reliable Online Evolution of System Policies with Humans Out of the Loop》，2026-12-17 提交，2026-12-19 r1438C 实拉；逐串判重 `policy-mechanism` 0 · `ELSA` 0 · `决策校验` 8 处均为泛称审批语义，非同轴）
- **★把不可验证的对象换掉**：LLM 生成的策略代码不可靠，但若机制固定、"策略只能通过返回的决策影响系统"，正确性就从"审代码"降维成"逐条决策对固定规则校验"。
- **★checker 要证明充分且必要**：单个机制的决策检查器在 Lean 4 里证明完备性，才有资格无人值守；只测样例不算。
- **★隔离 + 默认回退是硬约束**：策略代码跑在为其定制的 WebAssembly 沙箱；任何拒绝或崩溃立刻回退默认策略，不用"人来看一眼"兜底。
- **★演化离开关键路径**：在采样流量上演化、用 LLM 生成状态迁移后在线切换，关键路径始终只跑已验证 checker。
- **量级**：CacheLib 与 Megatron-LM 上下文并行两处，固定负载缓存未命中最多 **−15.8%**、命中率 **+3.78pp**；多周漂移下 **+1.03–1.76pp**；attention 加速 **1.20–1.92×**。
- **判据**：想"没人看也能自动改"时，先问三件事——机制是否固定、决策能否逐条判定、拒绝是否有默认策略兜底；缺一项就只能留人在环。**提升层**：工作流（可靠自演化）／工具（沙箱＋checker）。触发词：策略-机制分离、决策校验、Lean 4、Wasm 沙箱、默认回退。

## r1447B-2 · harness 自演化要留"版本×轨迹×分数"的历史图谱；结论只下到证据支持的最细层级（来源：arXiv 2612.29210《TriLoupe: A Self-Evolving Multimodal Reasoning Agent for Hierarchical Taxonomic Identification and Discovery》，2026-12-17 提交，BIOSCAN-Nova 基准，2026-12-19 r1447B 实拉；逐串判重 `2612.29210` 0 · `演化图谱` 0 · `演进图谱` 0）
- **★升级过程本身要可回溯**：把每个 harness 版本连同它的推理轨迹与得分记进"演化历史图谱"，再在图谱上做分析→演化→评测的循环，改的是工具与技能而不是碰运气换提示。
- **★结论粒度受证据约束**：逐级检索参考证据，只在证据支持的最细层级作答；证据只到"科"就不给"种"，缺哪一级就说明缺什么证据再去取。
- **★与"固定证据"方法的差别**：先定好参考集再比对，遇到近缘未描述物种就判不了；允许按需追加证据（图像/DNA/文本三模态任一可用）才能继续细分。
- **判据**：技能/harness 每次升级记三列（版本、轨迹、分数），回滚按分数而非按记忆；输出的结论后面标"支撑到第几级"。
- **提升层**：工作流（harness 演化与回滚）/ 可复用 Skill（演化图谱三列 + 结论粒度标注）。触发词：演化图谱、harness 自演化、证据充分度、结论粒度、逐级取证。

## r1452A-2 · 经验≠证据：沉淀下来的"教训"要先过跨案例结果资格化，只有 Active 记忆能指导下一次推理
- **★案例内反思不等于可复用权威**：能从案例里总结出一条经验、且以后检索得到，都不构成它对**下一个**案例有指导权。做法是把两件事拆开——**案例级经验形成**（复盘本案例，产出候选记忆）与**跨病例复用资格化**（候选记忆要过结果对照才准入库）。
- **★资格化用"有/无该记忆"的结果对照，且对照样本必须与来源案例不相交**：在患者不相交的合格案例上，分别带该记忆与不带该记忆跑诊断，达标者才进 **Active** 库；不达标就留在候选池，不许靠"看起来合理"转正。
- **★推理期只管问诊，不管结论**：只有**适用**的 Active 记忆可以指导问诊路径，最终判断仍须锚定**当前案例**的观察——记忆用于"该问什么"，不能用于"直接给答案"。
- **量级**：MedDialogRubrics 诊断准确率 **61.87%**，比"原始经验全量塞入"高 **5.80 pp**；Source 案例 250→1,000 时准确率 **52.3%→57.2%**，说明合格经验会累积增益。
- **判据**：任何"自动积累的经验/教训"入库，必须报三件——对照方式（有/无）、对照样本与来源案例是否不相交、入库后是"适用时提示"还是"直接结论"；缺任一项只能算候选，不能算记忆。
- **提升层**：工作流（记忆治理）/ 可复用 Skill（入库资格三问）。触发词：EviMem、经验不是证据、跨案例资格化、Active 记忆、患者不相交对照、记忆转正。

## r1567A-2 · "算不算结算"靠执行事实上报：没开始≠失败，也不许从展示文本推断（来源：docs.openclaw.ai `plugins/sdk-agent-harness/sessions-and-results`，2026-12-23 r1567A 实拉；逐串命中 `observeToolTerminal` / `executionStarted: false` / `Do not infer failure from display text` / `An unresolved mutating failure clears only after the matching action succeeds`）
- **★每个工具结束即上报终态**（call id + 标准工具名 + 真正到达工具的参数 + 原始结果/错误）；不报会漏掉失败变更，汇总结论必须取自上报事实而非工具自述文本。
- **★`executionStarted: false` 只给"被校验/审批/守卫拦下"**；**派发可能发生过就必须报 true**——把"被拦"记成失败会误导重试，把"可能已派发"记成没开始会重复副作用。
- **★变更失败挂账直到同一动作成功才清除**，不因重试或超时洗白；收尾前先核挂账。
- **提升层**：工具（终态上报）／工作流（收尾核账）。触发词：observeToolTerminal、executionStarted、do not infer failure、unresolved mutating failure。
