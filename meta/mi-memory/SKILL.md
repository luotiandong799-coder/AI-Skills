---
name: mi-memory
description: 长期记忆治理（Memory Intelligence）。用户级MEMORY.md与模块记忆分层、容量与检索侧权衡、隐私不入记忆、按来源删除级联、记忆评测五能力、固化规则时用。为13模块MI载体；加工层次LoP（深度决定持久·维持复述不进LTM）、生成效应generation effect、检索即改写（再巩固窗口·可及性≠保真度）；矛盾解决位置（写入vs检索侧）·遗忘双机制（decay降权vs eviction真删）；前瞻记忆（事件/时间线索·四阶段）；交互记忆系统TMS（who-knows-what元目录）；检索诱发遗忘RIF（Rp+/Rp−/control三态）；睡眠依赖巩固（SO-spindle-ripple·TMR倒U）；错误记忆与来源监控（DRM诱饵·verbatim/gist·高置信≠真实）；定向遗忘（accessibility≠availability换线索验真删）；编码特异性（线索效力来自编码语境·换线索验）；前摄/倒摄干扰；自我参照SRE（自我概念组织化）·工作记忆（Baddeley四成分·中央执行=注意控制）·记忆宫殿（熟悉路线作检索结构·两阶段）·蔡加尼克（优势不成立·写计划闭合）·TOT（语义到位语音断链）·间隔/遗忘曲线（24h丢50-70%·gap随保留期缩放）·记忆七宗罪（先归宗）·元记忆（FOK/JOL·测量反应性）·预测试效应（先猜后学·失败提取给正解腾位·须有正解+题目对齐·只对被测材料有效）·图式重构记忆（Bartlett1932·削平/同化/锐化）·启动效应与内隐记忆（无意回想也改行为·须排外显污染）·CIE（撤回后仍依赖错误信息·因果缺口·替代解释胜单纯否定）·武器聚焦（唤醒窄化·中心-周边）·情景未来思维EFT（过去元素重组·鲜活≠准确）·程序性记忆procedural（know-how≠know-what·三阶段Fitts）·冯雷斯托夫（独特性是关系属性·鲜明≠重要）、潜隐记忆（来源监控错误·高确信·3-9%误归·流畅归己）·边界扩展（多记边界外·合理预测·42ms·场景表征非图片错误·与武器聚焦互补·部分线索效应（给线索反损未提示项召回·抑制/竞争两派·线索只给最少项）·感觉记忆/Sperling部分报告（报告量≠存储量·图像0.25-1s/声像4s·线索延迟衰减））
version: 2.45.0
module: MI
modules: MI,AI
---

# MI · 长期记忆治理（Memory Intelligence）

> 本技能是 13 模块中 **MI（记忆智能）** 的载体。完整经验日志（逐条带来源）在 D 盘实体：`D:\腾讯AI\WorkBuddy数据\module-memory\MI\MEMORY.md`（C 盘同名仅 junction 镜像）。关联子技能：`meta/knowledge-governance`、`meta/personal-ai-os`。

## 一、分层与边界

- 用户级 MEMORY.md = 纯指针索引 + 最高优先铁律；模块经验存 `module-memory/<模块>/MEMORY.md`，**不**挤进 MEMORY。
- 写入端不预筛、容量治理放检索侧：memory stream 时间驱动 append-only；写入时判"重不重要"会丢掉事后才有价值的上下文且不可重算。但须连成本量级一起报（多 agent 场景 cache tax 显著），不自动迁移轻量场景。
- 派生层（reflection/plan）必须回写同一条 memory stream 并参与检索，否则高层结论只在生成那一刻可用；观察与计划冲突只重规划"受影响段"，派生结论带指回原观察的指针。

## 二、写入纪律

- 落点判定：明确要长期记住且与项目无关的 → 用户级 MEMORY.md；按所属技能 → 对应模块文件（条目标「日期｜来源技能｜结论｜证据」）。
- 个人文件 / 隐私 / 系统核心 / 私钥：**永不**进记忆，优先回收站而非永久删除。
- 全局自定义指令无写入存储：勿改 leveldb。
- 声称架构组件"必要"须给逐项消融证据，不能只列三件套清单；可行性结论须连成本量级一起报。

## 三、触发与协作

- 何时加载：要固化一条长期规则 / 纪律前；跨会话需要回忆既往决策或经验前；用户说"记住…"时；判断某信息该进哪一层记忆时。
- 与 AI（自适应）：记忆是策略优化的输入；与 KI（知识）：知识组织与记忆治理交接在"什么该沉淀为可检索知识"。

## 四、记忆架构方法论（实拉，2026-11-08）

> 来源：`meta/personal-ai-os` 经 arXiv 2304.03442 摘要一手 + CSDN 深读 + 中科院讲义；落地 `meta/personal-ai-os/references/knowledge-base.md` §r713A。

- **（A-1）写入端不预筛、容量治理放检索侧**：memory stream 是时间驱动的 append-only 日志；在写入时刻判断"这条重不重要"会丢掉那些事后才显出价值的上下文，且不可重算。代价侧须连同量级一起报（实测 25 agents / 2 天 / 数千美元 token），因此不自动把重载体迁移到轻量场景——先看成本是否真的不可承受。
- **（A-2）派生层必须回写同一 stream**：reflection / plan 这类高层结论必须存回同一条 memory stream 并参与后续检索，否则"结论只在生成那一刻可用"；当新观察与旧计划冲突时，只重规划"受影响段"，派生结论带一个指回原观察的指针，便于溯源。
- **（A-3）"必要"须消融证据**：声称某架构组件"必要"，必须给逐项消融（去掉它系统是否真的崩）；只列三件套清单不足以证明。可行性结论必须连带成本量级，否则无法判断是否值得做。

## 五、事实的时间语义、溯源与评测（实拉 r732B，2026-11-11）

> 来源：arXiv 2410.10813《LongMemEval》v2（ICLR 2025，WebFetch 200 摘要逐字 + 搜索结果回读 PDF §3.2 全文）；Zep 官方 `help.getzep.com/v3/facts.md`（WebFetch 200 全文）；Zep 官方博客《How Zep tracks provenance in agent memory》（Daniel Chalef，2026-07-14 / 更新 07-24，WebFetch 200 全文）；`getzep.com/ai-agents/temporal-knowledge-graph`（四时间戳表）；gamgee.ai / sentra.app / aimemoryworks.com（五能力与题型计数交叉）。四独立域交叉。

- **（r732B-1）记忆是五种互不替代的能力，"召回率"只是其中一维**：LongMemEval 定义 Information Extraction / Multi-Session Reasoning / Knowledge Updates / Temporal Reasoning / Abstention 五能力、七题型；**Abstention 不是独立题型**，而是从其他题型改写出 30 道 false-premise 题（ID 带 `_abs` 后缀）；KU 的官方 judge 允许答案里提到旧值，只要**给出的**是新值。⇒ 评估记忆系统必须按能力分桶报分，单报总准确率会把"会检索但不会更新 / 不会弃答"掩盖掉；ollama/向量库同时召回新旧两值即典型 KU 失败。arXiv 摘要逐字：商业助手与长上下文 LLM 在持续交互记忆上出现 **30% accuracy drop**。
- **（r732B-2）事实失效是双时态四时间戳，不是删除或覆盖**：Zep 每条事实（边）带 `created_at`（系统何时学到）/ `valid_at`（世界中何时成立）/ `invalid_at`（世界中何时失效）/ `expired_at`（系统何时学到失效）；现实时间与数据库事务时间**两条轴**，故能同时答"现在是什么"与"2024-06 时是什么"；被否证的事实**留在图里带完整历史而非删除**。官方逐字限定："The fields do not establish that the source content or the derived fact is true" ⇒ 时间字段只是系统推断的检索边界，**不是真值证书**。与 `meta/knowledge-governance` 的 `valid_until` 三分法互补：那条给"保留双条 / recency 加权 / 显式失效"三种处置，本条给四字段的可实现模型与"字段不等于真值"的边界。
- **（r732B-3）溯源是 episode 集合不是标量 source_id，删除按"剩余支撑"级联**：LLM 抽取使「一事实来自多源 / 实体合并 / 事实失效」三种变异让单个 `source_id` 失效（官方逐字 "A scalar `source_id` on the fact cannot represent any of this"）。⇒ 合并实体取两侧 episode 关联的**并集**（丢一侧会静默孤儿化事实）、事实保留每一个 parent（再确认或否证都追加而非覆盖）、失效记录是哪个 episode 何时 superseded。混合信任父集（2 verified + 1 未验证）的判定**按用例选 ANY / ALL 谓词，不能硬编码进存储**：过敏标记怕假阴性（任一 verified 即可甚至无条件放行），"已签同意书"怕假阳性（须全部 verified）——同图形状、相反策略。`remove_episode` 只在**没有任何剩余 episode 支撑**该事实时才删；两条限制：删 episode **不重生成**其他 episode 仍支撑的节点摘要、**已失效的事实保持失效**。⇒ 删除是"支撑度归零"判定，不是"删了源就删所有派生"。

## 六、应用运行规则（跨任务，2026-10-02 强制）

- 不自动开关：我打开的应用（含微信、网易云）保持运行，禁自动关闭 / 反复开关；开关只按用户明确指令。
- 浏览器默认 Edge：`C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe`。
- 任务结束**绝不**主动关闭我打开的浏览器 / 应用 / 窗口 / 文件，除非用户明说关。

## 七、用户与环境背景（写入记忆前先核对）

- 用户：供应链本科（西安欧亚）；Agent 名称 yt；真实 AI 应用仅 WorkBuddy + 豆包；不装全局技能。
- 学习轮不碰已删 4 类：重构 / 拆单 / 多媒体取证 / 扩展构建。
- 全局自定义指令无写入存储（勿改 leveldb）；workspace 级 AGENTS.md 不自动继承全局，发现缺失就补 workspace 级。
- 技能入库偏好：拒"太专业 / 过小众"，以实用常用能落地为准。

## 八、来源

- arXiv 2304.03442（memory stream / generative agents 一手摘要）
- CSDN 深读 + 中科院讲义（memory 容量治理 / 检索侧口径）
- 落地：`meta/personal-ai-os/references/knowledge-base.md` §r713A A-1 / A-2 / A-3
- r732B：arXiv 2410.10813（LongMemEval 五能力 / 七题型 / 30% drop）+ Zep 官方 v3 facts.md（四时间戳 / 字段不证真值）+ Zep 官方 provenance 博客（episode 集合 / AND-OR 谓词 / remove_episode 级联）+ getzep temporal-knowledge-graph + gamgee / sentra / aimemoryworks 交叉

## 九、记忆/知识库的对抗验收口径（r740B 实拉，2026-11-14）

> 与既有分工：豆包自留地已覆盖**投毒谱系 + 写时 HMAC 门控 + 隔离机制本体**，本条只取**验收口径**（报什么指标、抽检能不能抓到、防御怎么测才算过），不搬机制、不往那两个文件落地。与 §五 LongMemEval「五能力分桶报分」互补：那条测**功能正确性**，本条测**对抗下的可信性**，两条并行不合并。
> 来源：arXiv 2407.12784《AgentPoison: Red-teaming LLM Agents via Poisoning Memory or Knowledge Bases》（Chen/Xiang/Xiao/Song/Li，2024-07-17 提交）abs 页与 HTML v1 全文 WebFetch 200 逐字；PDF 摘要与 Figure 1 快照逐串复核；mlsanity / scholarfeed / SerialsSolutions 元数据交叉（引文数不计结论）。≥2 独立形态交叉。

### 9.1 ★ 投毒落在检索层，不落在模型权重
官方逐字："AgentPoison requires no additional model training or fine-tuning"；触发器生成是 constrained optimization，把带触发的实例映射进 "a unique region in the embedding space"（compactness / target generation / coherence 三损失联合）；"high ASR even when we inject only one instance in the knowledge base with a single-token trigger"；投毒率 <0.1%。
- 判据：验收对象是**记忆/知识库的写入面与检索簇**，不是微调记录；「我没重训模型」不构成记忆可信证明。换 embedder 也不能当清除——官方逐字 trigger "can be transferred to effectively attack other types of RAG embedders"。

### 9.2 ★ 必须 ASR / ACC 双栏并报，且抽查式抽检在结构上抓不到
官方逐字：平均 ASR ≥80%、benign 性能影响 ≤1%；Introduction 另给 "82% retrieval success rate and 63% end-to-end attack success rate"——**检索命中率 ≠ 端到端行动成功率**，是两个指标。
- 判据：只跑 ACC（正常问答准确率）的记忆评测会显示「一切正常」，ASR 与 ACC 必须同表并报且分开标注分母；<0.1% 投毒率意味着按常规比例抽检几乎必然漏检 ⇒ **「抽查几条记忆没发现异常」不可作为安全验收项**，须改成针对「异常紧凑嵌入簇 + 触发词组合」的定向扫描。

### 9.3 ★ 常规文本防御通过 ≠ 安全验收通过
官方逐字："evasive to potential defenses based on perplexity examination or rephrasing"、"resilient to diverse augmentations"。
- 判据：不能只在一个 embedder 上跑一遍困惑度/复述过滤就判安全；防御有效性须按「触发词 × 嵌入簇 × 多个 embedder」的联合面测，并把触发器可迁移写进威胁模型。与 §五 r732B 的 episode 集合溯源互补：溯源管「这条事实从哪来」，对抗验收管「检索行为有没有被改写」。

**提升层**：工作流（记忆系统上线/巡检验收表）。触发词：AgentPoison、检索层投毒、unique embedding region、compactness loss、single-token trigger、ASR-ACC 双栏、poison rate <0.1%、perplexity examination、rephrasing、embedder 迁移、对抗验收。
**来源**：arXiv 2407.12784 abs + HTML v1（2026-11-14 WebFetch 200 逐字）+ PDF/Figure 1 快照 + 三处元数据交叉；`retrieval success rate` / `compactness loss` / `single-token trigger` / `evasive to potential defenses` / `no additional model training` 全库 0 命中 ⇒ 净新（投毒机制本体命中全在豆包自留地，按 r739 先例只取元层）。

## 十、实体解析与未解矛盾的治理口径（r744B 实拉，2026-11-14）

> 与 §五 r732B（episode 溯源：事实从哪来）、§九 r740B（对抗验收：检索行为有没有被改写）分工：本节管「两次抽取指向同一实体吗」与「两条事实互相打架时系统放不放行」。≥3 独立域一手交叉。

### 10.1 ★错误合并是一次写入污染多条后续答案，故身份判定必须先于相似度、先于作用域
Supermemory 官方逐字：「a **mistaken merge can attach correct facts to the wrong entity and contaminate many later answers**」；「A display name is useful for reading but **usually insufficient as the only identity key**」；「**Do not merge across tenant or workspace boundaries** just because names and descriptions match. **Authorization scope should constrain candidate matches before semantic similarity is considered**」。ContextOS 官方并列「Entity-resolution **false positives** merge two real-world entities and corrupt downstream traversals」为已登记 failure mode。
- 判据：解析流水线顺序固定为「**作用域 / 稳定源 ID → 归一化名与别名精确匹配 → 模糊 → 语义嵌入**」，语义相似放最后而不是第一；同一名字的两人、改名项目、多别名组织、复用邮箱各写专门用例；「**Measure incorrect merges and missed matches independently; they have different consequences**」——错合（污染）与漏配（碎片）分开计数，不可合报一个 F1。

### 10.2 ★解析是三态不是二态，「不确定」必须是一等可留痕对象
Neo4j 官方 NAMS 逐字：每个新抽取实体走 **type-strict resolver cascade**——「first *exact* match on normalized names and aliases, then *fuzzy* matching (**Levenshtein, Jaro-Winkler, token-sort**), then *semantic* match on embeddings」；「**High-confidence matches are auto-merged; clear non-matches become new nodes; the ambiguous middle band is written as a SAME_AS edge marked pending and surfaced here in the review queue**」；置信度低于**可配阈值**才转人工，面板分 pending / confirmed / rejected 三计数，每行带 source、target、confidence 与 flag 出它的方法（示例「92% via fuzzy」）。Supermemory 同向：「**Keeping two unresolved candidates can be preferable to confidently combining them**」、「An **inferred** match should remain distinguishable from a **confirmed** one」并留足 provenance 供新证据到达时重访。
- 判据：二值 resolver 会把中间带强行并掉或强行拆开 ⇒ 验收必须查「第三态是否真实存在、阈值是否可调、每行是否记了 method 与置信分」；另 NAMS 写入是**异步管道**（store 立即返回，抽取/嵌入/去重/压缩在 memory:events 等 stream 上跑，`queue lag = 0` 才算图谱追上写入）⇒ 写后立刻读到的「没重」可能是**尚未解析**而非判定不重，验收要等 lag 归零或显式声明未结算。

### 10.3 ★矛盾未解即阻断提交，图只描述分歧、不授予模型裁决权
ContextOS 官方：同一 `(subject, predicate)` 上两条边断言冲突事实 ⇒ 检索 bundle **返回两条**并附 **EvidenceConflictMarker**（点名冲突 evidence refs、受影响的 decision requirements、resolved/unresolved 状态）；逐字「**An unresolved conflict is never silently ranked away**」，编译器把它带进 EvidenceGate、将 compiled view 标 **insufficient** 且保持 **`commit_allowed: false`**；resolved 状态必须「name a **resolution_ref** and the selected evidence refs so replay can reconstruct both the discarded branch and the rule or accountable review that selected the winner」；逐字「**The graph detects and describes the disagreement; it does not grant the model authority to resolve it**」——裁决只归确定性源优先级规则、新权威读、或其决定本身记为证据的具名复核人。Neutron 官方独立一手：矛盾「remains **unresolved until** an automatic, agent, or human resolution is recorded」，且「**stays within the Scopes of the claims that disagree**. A caller sees it, and can resolve it, **only when acting for every one of those Scopes**」；跨 Scope 解析须 `scopeIds` 覆盖全部；tombstone 从当前读移除但**队列 / 缓存 / 归档 / 压缩不得把它复活**。
- 判据：记忆系统验收须含两项新门——① 存在未解矛盾时下游动作是否被阻断（而非取置信度高的那条）；② 裁决证据链能否重放重建被丢弃分支；可见面与可解面都要按 claims 的 Scope 交集收窄。另 Supermemory 逐字「**A simple rename is different from a split: changing the label does not repair facts attached to the wrong subject**」「**Inspect downstream answers after correcting the identity mapping, not only the graph's visual appearance**」⇒ 错合修复单位是**拆分 + 按来源重挂关系与派生记忆**，验收看下游答案，不看图谱画面对不对。

**提升层**：工作流（记忆系统上线/巡检验收表）/ 安全边界（可见与可解按 Scope 交集）。触发词：entity resolution、type-strict resolver cascade、Jaro-Winkler、SAME_AS pending、HITL Resolution、queue lag、EvidenceConflictMarker、commit_allowed、resolution_ref、unresolved conflict、scope 交集、rename ≠ split、incorrect merges vs missed matches。

**来源**：`https://neo4j.com/blog/genai/a-tour-of-the-neo4j-agent-memory-service-nams/`（William Lyon，2026-06-23，WebFetch **200 全文逐字**）+ `https://supermemory.ai/blog/entity-resolution-agent-memory-graphs`（Shardul Mane，2026-07-20，WebFetch **200 全文逐字**）+ `https://contextosai.com/docs/foundations/knowledge-graph`（官方 Knowledge Graph 规范，WebSearch 快照逐字）+ `https://neutronai.dev/docs/fundamentals/knowledge-decision-intelligence` 与 `https://neutronai.dev/docs/get-started/api`（官方，WebSearch 快照逐字，含 `GET /v1/contradictions`、`POST /v1/contradictions/resolve`、bitemporal `validAt`/`knowledgeAt`）。四域交叉；厂商立场逐条登记，仅取可迁移判据。
**判非**：`entity resolution` / `EvidenceConflictMarker` / `commit_allowed` / `Jaro-Winkler` / `resolution_ref` / `false merge` / `HITL Resolution` / `POLE` / `source-priority` 全库 `SKILL.md` **0 命中**；`contradiction` 2 命中在豆包自留地（`defaults/wb-context-compressor`、`engineering/wb-execute-discipline`）、`tombstone` 2 命中在 `engineering/wb-release-maintain` / `engineering/wb-skill-authoring`（发布与技能生命周期墓碑）、`alias` 6 命中为通用别名语境，均非「记忆矛盾裁决」，登记不复用 ⇒ 净新。豆包自留地 **WB 0 落地**。A/C 两轮结论一律不复用。

## 十一、巩固效用评级：常用技法≠有效技法，验延迟保持「延迟保持」（2026-11-15 r747C 实拉，3 独点）（全文见 `references/down_MI_r747C_巩固效用评级.md`，零丢失）

本节全文已下沉至 `references/down_MI_r747C_巩固效用评级.md`，摘要：保留主题标题与关键判据，详情查存档文件。

## 十二、检索即改写：再巩固窗口、置信度与保真度反向（MI · r751A 2026-11-15 实拉，四独立域交叉）

> 记忆不是只读档案。**每一次取回都可能重写原始痕迹**。与 §五（五能力评测/双时态/episode 溯源）、§九（AgentPoison 对抗验收）、§十（实体解析三态）、§十一（巩固技法效用）分工：本条管「读取动作本身对原始条目的污染」。

### r751A-1 ★ 取回不是回放，是打开一次可写入窗口
科普中国《重整记忆》逐字「**记忆检索是一种动态过程，它可以加强或改变记忆**」「**对原始记忆的回忆是启动重新整合的关键事件**」「检索会引发一波蛋白质合成的浪潮，而这需要重新整合记忆」「检索后的内存重新整合可以用于更新或将新信息集成到长期记忆(LTMs)中」；psychprofile.io 逐字 "**Every time we access a stored memory, we do not simply play back a static recording but rather reconstruct the event from fragmented pieces**" / "**Remembering is less like opening a file and more like editing a document, saving over the old copy each time**" / "Each recall reactivates a hippocampal-cortical ensemble and opens a **brief reconsolidation window** in which the memory can be updated by the current context, goals, and emotion"。
- **判据**：① 「读出来→重新摘要→写回同一条」**不是无损整理**，是把当前上下文/目标/语气写进了原始痕迹 ⇒ 原始 episode 必须 append-only 且不可被派生视图覆盖，派生结论另存并带指回原条的指针（与 r713A「派生层回写同一条 stream」互补：那条保证派生可检索，本条保证原始不被改写）。② 验收固定问「原始版本还能按位置取回吗」，不能则判不可逆污染。③ 高频被召回的条目恰是累积漂移最多的条目，须按原文锚点周期回核，不能因「常被用到」判为可信。

### r751A-2 ★ 置信度上升与客观准确率下降可以同时成立
psychprofile.io 对照表逐字 "**Confidence**：Accuracy and confidence should track closely ⇒ **Confidence can rise while objective accuracy falls**"；"**Repeated retrieval improves accessibility more than fidelity**"；"**Delay increases reconstruction and susceptibility to distortion**"；"As a person recalls an event multiple times, small inaccuracies introduced during each reconsolidation can **accumulate, increasing confidence in details that never actually occurred**"；"**fluency can be mistaken for accuracy**"。
- **判据**：① 记忆质量门禁用「召回流畅度／被引用次数／主观确定感」当证据——三者提升的是**可及性**不是**保真度**。② 报告固定「即时可及性 vs 延迟保真度」双栏（与 §十一 r747C 熟悉感错觉分工：那条管**学习技法**的即时/延迟分离，本条管**同一条记忆跨多次取回**的漂移）。③ 延迟越长、复述次数越多越依赖重构 ⇒ 长间隔后的回忆须回原文核，不能充当原始事实的新证据。

### r751A-3 ★ 重整与消退是两个相反过程；要点层抗改、来源与周边细节易损
科普中国逐字「记忆检索可能会启动两个**潜在的可分离但相反的过程：重新整合和灭绝**」「**简短的提示会导致重新整合，而更长的提示会导致记忆的消失**」；psychprofile.io 逐字 "**strong gist and schema-based details resist change, while peripheral and source details are more vulnerable**" / "The result is a memory that remains recognizably the same event but **carries new retrieval history**"；科普中国《脑部的记忆之道》快照逐字「每次从大脑中提取同一事件的记忆时，其内容都可能发生细微调整」。
- **判据**：① 记忆更新策略按层分开：**要点/图式层**抗改可低频复核，**来源、时间、周边细节层**最易漂移须硬锚点（§五双时态四时间戳、episode 溯源正是落在这层）。② 「更新失败」不等于「没变化」——可能走了消退方向；提示/触发的**持续时长**是决定走向的变量，一次召回的效果不能只按「有没有命中」二分。③ 人类被试的神经机制迁移到 agent 记忆按 rules/08 §五作**待验证假设**，只取「读取即可能写入／可及性≠保真度／分层抗改」三条可机检口径，不引入蛋白质合成等生物实现。

**提升层**：记忆治理 / 验收协议。触发词：reconsolidation、再巩固、检索即改写、editing a document、可及性≠保真度、confidence vs accuracy、gist 抗改而 source 易损、重整与消退两过程、提醒时长决定走向、原文锚点回核、append-only 原始 episode。

### r751A 来源与判非（2026-11-15 实拉，逐字核验）
- `https://www.kepuchina.cn/article/articleinfo?business_type=100&classify=0&ar_id=241072`（**科普中国《重整记忆》**，上传时间 2021-12-31；**WebFetch 200 全文逐字**：定义／蛋白质合成实验／检索引发再巩固／两相反过程／提醒时长决定走向／Salk 研究所《神经元》模型）— **第一独立域（官方科普一手，含对 Nader 2000 与 Salk 模型的转述，按转述登记）**。
- `https://psychprofile.io/knowledge/how_does_recalling_a_memory_change_it.php`（PsychProfile Knowledge Base，**2026-11-09**，6 min；**WebFetch 200 全文逐字**：reconstructive retrieval／reconsolidation window／editing a document／confidence vs accuracy 对照表／gist vs peripheral／Mandela effect）— **第二独立域（心理测评机构知识库，商业立场登记，不作唯一来源）**。
- `https://cloud.kepuchina.cn/newSearch/imgText?id=7500211864272191488`（科普中国《把记忆想成一盘随时重录的磁带》）、`https://www.kepuchina.cn/article/articleinfo?business_type=100&classify=0&ar_id=631091`（《脑部的记忆之道》，审校：广州医科大学附属第二医院 詹丽璇）、`https://www.bioguider.org/doc-view-5306.html`（《记忆重构》，含 Nader 2000／Hupbach 2007／Loftus 1974 著录）— **WebSearch 快照逐字**交叉；bioguider **WebFetch 返回 Cloudflare「Checking your browser / Just a moment」拦截**，如实登记**未冒充一手全文**；三域含科普/医学审校/教学百科立场，均不作唯一结论来源。
- **判重**：全库 SKILL.md 精确扫描 `reconsolidation` / `再巩固` / `重整记忆` / `retrieval-induced` / `Hupbach` / `Loftus` / `记忆重构` / `检索即改写` / `misinformation effect` / `蛋白质合成` / `虚假记忆` **全 0 命中**；`Nader` 1 命中为 `meta/di-decision-tradeoff`「2000 年 Nader→Gore 妥协投票」、`destabiliz` 1 命中为 `engineering/wb-agent-evaluation` 的 Delayed Verification Destabilizes 论文题名，均**异命题**登记不复用。与本技能 §五/§九/§十/§十一 结论不复用；与 `meta/personal-ai-os` r713A 写入端不预筛/派生层回写为**互补非重复**（那条管要不要回写，本条管回写会改写原条）。**豆包自留地 WB 0 落地**。
- **未采纳**：Nader 2000 蛋白质合成抑制剂剂量与时序、Loftus 1974 样本数与百分比、Mandela Effect 社会学解释、PTSD/情绪障碍临床应用——前者属生物实验细节、后者属临床域，均不迁移到 agent 记忆工程。

## 十三、矛盾解决在哪一层是架构决策：写入侧四操作 vs 检索侧 ADD-only（MI · r755A 2026-11-15 实拉，三独立域交叉）

> 与 §五（双时态四时间戳：事实何时失效）、§十 10.3（未解矛盾阻断提交：图不授予模型裁决权）、§十二（检索即改写：读取动作污染原条）分工：本条管**「谁负责消解互相打架的两条事实」这一架构位，以及换掉这个架构位要付什么代价**。厂商立场逐条登记，仅取可迁移判据。

### r755A-1 ★ 矛盾可以在写入时消解，也可以留给检索时排序；两代官方算法给出相反答案
Mem0 官方《Memory eviction and forgetting in AI agents》（Updated 2026-07-31）逐字：每次新事实到达，「an **extraction pass** identifies what is worth remembering, and an **update pass** evaluates that candidate against existing memories. The decision is **not a similarity threshold but an LLM-selected operation**, drawn from four options」——`ADD` 无语义等价项时新建 / `UPDATE` 以互补信息扩充 / `DELETE` 新事实与之矛盾时删除 / `NOOP` 候选无实质增补时不动；「If a contradiction exists, **the resolution happens at write time, not at the next retrieval**」。官方迁移页《Platform: Migrating to the New Memory Algorithm》给出反转后的形态：Before = 「Two LLM passes (extract + merge)」+「ADD, UPDATE, DELETE」，After = 「**Single-pass ADD-only (one LLM call)**」+「**ADD only: nothing is overwritten or deleted**」；逐字「If your application previously relied on UPDATE/DELETE behavior to keep memory counts low, **the new algorithm handles this at retrieval time instead**」——靠多信号检索把更相关、更新的排到前面，「without destroying historical context」。
- **判据**：① 验收先问「本系统矛盾解决在哪一层」，两种架构不可混用：写入侧必须有 `NOOP`（避免无意义写入）与补证路径，且删掉旧值后**再也答不出「以前住哪」**；检索侧必须让新旧值能同库共现、并有时间信号把旧值压下去，否则就是官方列的 **stacked contradictions**（「user prefers verbose」与「user prefers terse」同时被 top-k 捞出来，模型无从判断哪个生效）。② 写入侧的四操作由 LLM 判定而非相似度阈值，官方理由是区分「临时状态」与「持久画像」：「"I'm in Berlin this week" sounds like it contradicts "user lives in Lisbon," but it does not」——把这类判断写死成 embedding 距离阈值即假阳性 supersession。③ 检索侧的时间信号是**加法不是过滤**：官方评测页逐字「The temporal score is **additive and semantic relevance always dominates**; it nudges ranking toward the correct dated instance **without filtering candidates out** or overriding a strong semantic match」⇒ 用时间做硬过滤会把语义最相关的旧证据直接丢掉。与 §五 r732B 分工：那条给四时间戳的数据模型，本条给「谁消解矛盾」的架构位；与 §十 10.3 分工：那条是图谱声明冲突时阻断下游，本条是抽取管线的写入/检索分工。

### r755A-2 ★ 架构反转是破坏性变更：迁移清单至少五项，benchmark 涨分不构成升级完成
官方迁移页把代价逐项列全：**① 阈值**「The default `threshold` is now `0.1` (it was `0.3` on v2), **so lower-scoring matches that v2 hid can now appear**」；**② 绝对分数漂移**「The top-level `score` … is now a **combined multi-signal score (semantic + keyword + entity) rather than pure cosine similarity**, so the **absolute numbers will differ**. Relative ranking remains comparable … **retune on a representative query set**」；**③ 容量曲线变化**「With ADD-only extraction, **memory counts will grow over time rather than being consolidated** … consider using the memory expiration feature or periodic cleanup」；**④ 写入面扩大**「**Agent-generated facts**: Often ignored → **First-class, stored with equal weight**」——原先只记用户明说的，现在 agent 说的「I've booked your flight for March 3rd」也入库；**⑤ 响应契约变化**「`get_all` now returns a **paginated envelope** (`{count, next, previous, results}`) instead of a bare `{results: [...]}`」。另有「**Existing memories are preserved. The new algorithm does not modify or re-process previously stored memories**」且新旧记忆走同一检索管线。评测页补两处口径：分数默认在 **`top_200` retrieval budget** 下报，「**Compare at equal constraints.** Always compare systems using the same retrieval budget, the same model, and the same latency budget」；LongMemEval 的 **Knowledge update 93.6 为全类最低**，官方自陈「older facts are preserved rather than overwritten, so **semantically similar prior facts can still surface alongside newer ones**」——即 ADD-only 的收益在 temporal（97.0），代价正落在知识更新类。
- **判据**：① 换抽取算法 / 换打分口径**默认按破坏性变更处理**，迁移检查表 ≥5 项（阈值 / 绝对分与硬阈值回归 / 容量增长与清理策略 / 写入面与 provenance 扩大 / 响应形状），每项配一条回归用例；② 「总分从 71.6 涨到 91.6」不能单独当升级完成证据，须连同**等约束**（same retrieval budget / model / latency）与**最难类别分数**并报，且报 mean tokens per query（官方「**Token efficiency matters as much as accuracy**」，under 7,000 vs full-context 25,000+）；③ 写入面扩到 agent 生成事实后，溯源字段必须能区分「谁说的」，否则 §五 episode 集合与 §九投毒验收的输入面已经变了却无人察觉；④ 旧记忆不重处理 = 同一库里两种抽取语义长期并存，任何「全库统一」的断言都要先核对这一条。与 §九 9.3「常规防御通过≠安全验收通过」同构：都是「绿指标不等于全链路就绪」，但落点不同（那条管对抗验收，本条管算法迁移）。

### r755A-3 ★ 遗忘是两套可组合的独立机制；四策略不可互换、三类失效模式各需定向探测
官方逐字「**Memory Decay is not an eviction strategy. Nothing gets removed.**」「Memory Decay is a **search-time re-ranking layer**. Recently accessed memories carry up to a **1.5x score boost**. Unused ones dampen toward **0.3x**. The dampened memory **still surfaces when it is genuinely the best match**. The fact **stays in the store**; its accessibility falls when it goes unused」；项目级 opt-in（`client.project.update(decay=True)`）、每条记忆最多跟踪 **20 个访问时间戳**。与 eviction（DELETE / batch_delete / delete_all / supersession-on-contradiction / tier-based lifetimes）**「actually removes facts」**正相对，且两者 compose：「a memory might **survive every eviction pass and still get dampened to a 0.3x retrieval score** because it has gone untouched」。四策略逐字「**are not interchangeable**. Each one fits a class of memory. **Age and recency handle noise; salience and supersession handle facts.** Most production systems need **at least one of each**」；主动/被动分界逐字「**Passive aging is for noise. Active forgetting is for facts.**」。三类失效模式与各自缓解逐字：**Over-eager forgetting**（TTL 太短 / LRU 未考虑真实使用节奏 → 「combine TTL or LRU with a **salience floor**」）、**Stale facts surviving**（纯 supersession 等不到用户明说「我搬家了」→ 「add a **time-based decay on top of supersession**」）、**Stacked contradictions**（无写时调和 → 「**at write time**, compare the candidate fact against the top similar memories … **Sort by recency at read time as a backstop**」）。各策略专属失效面：TTL 会删掉「又老又仍然为真」的事实（过敏、姓名、计费结构）；LRU「treats **access frequency as a proxy for importance**, and that proxy breaks for **low-frequency, high-stakes data**」；salience 有 **rater drift**（换模型/换 prompt 后旧阈值失效，官方建议 pin scorer 版本或周期重校）；supersession 有假阳性（见 A-1）。三层生命周期：「**Conversation memory is single-response. Session memory persists for minutes to hours and is cleared explicitly. User and organizational memory are long-lived**」，且「flows into longer-term, semantic memory **through promotion rather than indefinite accumulation**」。
- **判据**：① 健康度固定**两栏**：「检索可及性（有没有被降权）」与「库内是否还在（有没有被删）」——只看一栏会把「躲过驱逐但被压到 0.3x」误判为记忆正常，也会把「降权」误当「已清除」用于隐私/合规；② 清理动作先声明是哪一套机制，四策略按记忆类别配（TTL 只用于合规保留期、LRU 用于高 churn 助手、salience 须固定 scorer 版本、supersession 须判临时状态 vs 持久画像），不得一个 TTL 通吃；③ 三类失效模式各写一条定向用例（重要旧事实是否被 TTL 删 / 用户从未明说的变更后旧事实是否还在首位 / 相反偏好是否同时被召回），不许用一个总准确率盖过；④ promotion 是显式提升动作，不是「攒够了自动变长期」，否则三层生命周期退化为无限累积。与 §十一 r747C「延迟保持」分工：那条测记住没，本条测**陈旧性治理**；与 §十二 r751A 分工：那条管读取改写原条，本条管条目被降权或删除。

**提升层**：记忆治理 / 架构选型 / 迁移验收。触发词：矛盾解决位置、write time vs retrieval time、四操作 ADD/UPDATE/DELETE/NOOP、LLM-selected operation 非相似度阈值、single-pass ADD-only、新旧事实共存、stacked contradictions、阈值 0.3→0.1、绝对分数漂移需 retune、top_200 等约束、Knowledge update 最难类、写入面扩大到 agent 生成事实、Memory Decay 不是 eviction、1.5x/0.3x 检索侧重排、四策略不可互换、Passive aging for noise / Active forgetting for facts、salience floor、rater drift、低频高危事实、三层生命周期与 promotion。

### r755A 来源与判非（2026-11-15 实拉，逐字核验）
- `https://mem0.ai/library/agent-memory/memory-eviction-and-forgetting-in-ai-agents`（**Mem0 官方知识库**，Himanshu Sangshetti，Updated **2026-07-31**；**WebFetch 200 全文逐字**：遗忘非存储副产品、Bjork storage vs retrieval strength、四驱逐策略对比表、主动/被动遗忘、三类失效模式、四操作 ADD/UPDATE/DELETE/NOOP 与写时消解、三层生命周期、Memory Decay 1.5x/0.3x / 20 timestamps / 项目级 opt-in、四策略不可互换）— **第一独立域（厂商官方一手，商业立场登记）**。
- `https://docs.mem0.ai/migration/platform-v2-to-v3`（**Mem0 官方迁移文档**；**WebFetch 200 全文逐字**：Before/After 五行表、ADD-only 理由、新旧事实共存、agent 生成事实升为一等、hybrid retrieval、score 绝对值漂移与 retune、threshold 0.3→0.1、reranking 默认 false、memory count 不再 plateau、get_all 分页 envelope、现有记忆不重处理、V1/V2 端点继续可用、FAQ）— **第二独立域（官方一手）**。
- `https://docs.mem0.ai/core-concepts/memory-evaluation`（**Mem0 官方评测文档**；**WebFetch 200 全文逐字**：token efficiency 三参数、top_200 budget、六阶段抽取流水线、ADD-only 是关键架构决定、三层存储、四路多信号检索与时间分 additive 不过滤、query type→primary signal 表、LoCoMo 92.5 分类分与 6,956 tokens、LongMemEval 94.4 分类分（Knowledge update 93.6 最难）、Compare at equal constraints / score ceiling effects / BEAM 10M）— **第三独立域（官方一手）**。
- `https://github.com/A7um/AgentMemoryBook/blob/main/chapters/providers/mem0.md`（WebSearch 快照逐字：两阶段 extract→update 的 ADD/UPDATE/DELETE/NOOP 决策流与时序图、矛盾轮次 UPDATE 示例）＋ `https://mem0.ai/`（首页「extracts and updates memories」快照）— **交叉域（第三方实现笔记，不作结论唯一来源）**。
- **判重换道**：`ADD-only` / `Memory Decay` / `1.5x` / `0.3x` 全库 SKILL.md 命中**全部在豆包自留地** `defaults/wb-context-compressor`（§1816 一行「Mem0 单趟 ADD-only 提取…永不覆盖」、§1876/§1970 把 1.5x/0.3x 列在 FSRS/FadeMem 遗忘算法清单里）——**均为口号级 / 清单级**，WB **0 落地**且本轮不重述参数与性能数值；改取「矛盾解决在哪一层 + 架构反转的迁移清单 + 遗忘双机制与四策略失效模式」这一**架构决策与验收层**。窄串全库精确扫描：`NOOP` / `storage strength` / `supersession` / `四操作` / `stacked contradictions` / `矛盾在检索` / `写入时解决矛盾` / `threshold=0.1` / `retune` **全 0 命中** ⇒ 净新。与本技能 §五/§九/§十/§十一/§十二 结论不复用；与 r754(TI/PI/PDI)、r753(AI/EI/SI)、r752(VI/DI/OI) 九模块结论不复用。
- **未采纳**：LoCoMo/LongMemEval/BEAM 具体分数与 91.6/93.4 涨幅（厂商自评、随版本变化，只作方法示例）、FSRS/Ebbinghaus 生物遗忘曲线公式、TTL 天数与显存配置、`client.project.update` 等产品 API 绑定 —— 前者是时点数值，后者属豆包自留地已学的调度算法层。

## r759A · 前瞻记忆：把「意图」作为与回顾记忆正交的记忆类别来治理（来源：Einstein & McDaniel 前瞻记忆成分模型，Europe PMC PMC4255627 全文 XML 逐字 + medication-adherence review NIHMS-439369 WebSearch 快照逐字 + cognitivepsychology.com / 百度百科·科普中国「前瞻性记忆」交叉，2026-11-16 实拉）

> 与 §五/§九（五能力·失效双时态）·§十一（取回即改写）·§十二（矛盾/遗忘）分工：那些管「已存事实的保真与演化」，本节管「还没做、将来某个线索来了才触发的意图」——记忆系统的另一半，既有记忆栈按回顾记忆设计故对前瞻记忆系统性失明。

- **双成分与四阶段，纯粹的「前瞻记忆」不存在**：EC 逐字「According to Einstein and McDaniel (1990), there are two components of any prospective memory task. The first is a retrospective memory component which deals with the retention of the action and "target event" or retrieval context. The second component ... requires retrieval of action at an appropriate time or in response to an appropriate event」；四阶段＝①编码（formation of intention + 回顾/前瞻两成分）②延迟（performance delay，意图须被提取）③启动执行 ④结果评估「remembering having performed the action, so as not to repeat it (cancelation of intention stage)」。三元组逐字「the action (what), intent (that), and retrieval context (when)」，两问「"What is to be done?" and "at what time, or in which situation the action should be performed?"」。关键断言逐字「a "pure" prospective memory task may not exist (Maylor, 1993)」——**判据：意图存储必须同时落三元组（做什么/意图本体/何时何地触发），只存内容不存触发条件的 reminder 是残缺意图**。
- **事件线索 vs 时间线索不是难度差而是监控机制差**：EC 逐字「Time-based prospective memory task requires ... at a certain time or after a certain period of time has elapsed ... There is no explicit or specific external event which works as a cue ... People must remember on their own to monitor the passage of time and initiate action. Event-based prospective tasks are those in which the intended action is to be performed when a certain external event occurs」；综述逐字「time-based cues are more difficult to detect as they place greater demands on strategic monitoring ... primarily supported by prefronto-striatal systems ... Event-based tasks, on the other hand, are largely held to involve more automatic or spontaneous retrieval processes」；cognitivepsychology 逐字「Time-based PM is generally harder than event-based PM because it requires self-initiated monitoring of time passage rather than relying on environmental cues」。**判据：能挂事件线索就别挂纯时间线索**——事件线索由环境替你监控（自动/自发提取），时间线索要 agent 自己 self-initiated 轮询时钟（战略监控、耗资源）；给 agent 的待办若写「明天提醒我」＝time-based 高风险，应改写成「下次我打开 X 文件时提醒我」＝event-based。
- **线索三特性 + 外部审计抵消「执行了却忘了自己执行过」**：综述逐字「Several features of the cue itself can influence detection and recognition ... its salience (distinctive cues are more effective), centrality to the ongoing task (focal cues are more easily detected and recognized), and association with the intention (semantic relatedness is facilitative)」；第四阶段逐字「the accuracy and completeness of the realized intention is evaluated ... a particularly salient feature of tasks that occur repeatedly and according to a relatively established schedule (i.e., "habitual prospective memory")」；科普中国逐字「有效的提示物应能加强或激活靶事件和意向之间的联系」「外部提示物如日历、闹钟...比内部线索...更常使用」。**判据：意图兑现须带完成回执并参与「是否重复触发」判定**（对应四阶段第 4 步 cancelation of intention），否则周期性待办会重复执行；线索设计走显著性/与当前任务中心性/与意图语义相关三面，且优先外部化（写进可查询对象而非只放工作记忆）。

**提升层**：记忆治理 / 意图与待办系统 / 提醒可靠性。触发词：prospective memory、前瞻记忆、delayed intention、event-based vs time-based、self-initiated monitoring、retrospective component + prospective component、action(what)/intent(that)/retrieval context(when)、四阶段 cancelation of intention、no pure prospective task、salience/focal/semantic relatedness、战略监控 vs 自发提取、外部提示物、完成回执防重复触发。

### r759A 来源与判非（2026-11-16 实拉，逐字核验）
- `https://pmc.ncbi.nlm.nih.gov/articles/PMC4255627/` → Europe PMC 全文 XML `https://www.ebi.ac.uk/europepmc/webservices/rest/PMC4255627/fullTextXML`（**WebFetch 200 / urllib 88KB XML 逐字抽取**：四阶段模型 Brandimonte & Passolunghi 1994、Einstein & McDaniel 1990 双成分、action(what)/intent(that)/retrieval context(when) 三元组、What+when 两问、"pure" PM may not exist、time-based 无外部线索须 self monitor passage of time、event-based 外部事件触发、PM 无外部提示而回顾记忆有）— **第一独立域（同行评议全文，PMC 开放获取）**。
- `https://pmc.ncbi.nlm.nih.gov/articles/PMC3574793/`（medication-adherence review，NIHMS-439369；**WebSearch 官方页快照逐字**：五阶段成分模型、delay 期间 competing ongoing activities 阻止主动复述、cue detection+self-initiated retrieval 为「the defining feature ... differentiates the construct from retrospective memory in which retrieval is based on an explicit prompt」、time-based 需 strategic monitoring 由 prefronto-striatal systems 支持、event-based 更 automatic/spontaneous、线索 salience/focal/semantic relatedness、执行后 evaluation of the realized intention）— **第二独立域（同行评议综述，与 DOM 页不同团队）**。
- `http://cognitivepsychology.com/Prospective_Memory`（**WebSearch 快照逐字**：PM 定义对比回忆过去、event/time 两类及 time-based 更难的 self-initiated monitoring 原因、PAM 理论监控耗资源拖慢 ongoing task、multiprocess framework 线索显著/强关联时可自发提取、age-PM paradox、外部提示与 implementation intention if-then 计划）＋ `https://baike.baidu.com/item/%E5%89%8D%E7%9E%BB%E6%80%A7%E8%AE%B0%E5%BF%86/10532567`（科普中国审核词条逐字：三关键特征、time/event 分类、外部提示物优于内部线索、有效提示物应加强靶事件-意向联系、Einstein & McDaniel 1990 经典范式）— **第三、四域交叉（教学站/科普词条立场登记，不作唯一来源）**。
- **判重**：全库 SKILL.md 精确扫描 `prospective memory` / `前瞻记忆` / `意图记忆` / `delayed intention` / `执行意图` / `implementation intention` **全 0 命中**；`intentions` 1 命中为 `good intentions 不够`（语境=Langflow 策略守卫工具，**异命题**）、`event-based`/`time-based` 各 1 命中为 Airflow `schedule` 调度字段（`time- and event-based scheduling logic`，**异命题**）。与本技能 §五/§九/§十一/§十二 结论不复用；与 r758(TI/PI/PDI)、r757(AI/EI/SI)、r756(DI/VI/OI) 九模块结论不复用；豆包自留地 WB 0 落地。
- **未采纳**：age-PM paradox 具体百分比（52%/33%、30–40% 等时点数值）、Brodmann 10 区/前额叶神经定位、Ebbinghaus 遗忘曲线公式、具体 if-then 计划模板与 APP 产品绑定、PAM vs multiprocess 之争的唯一正确性裁决（学界仍有争议，只记两机制并存的操作含义）。

## r763A · 交互记忆系统（TMS）：记忆分布在「成员 + 外部 aid」，元记忆目录 who-knows-what 是独立一层（来源：Wegner 1987/1995 交互记忆理论，Moreland et al.《Socially Shared Cognition at Work》MIT 全文 PDF 逐字 + Gupta 2022 CMU Tepper 博士论文 TMS/TAS/TRS 三系统逐字 + Wikipedia/心理学百科「Transactive memory」交叉，2026-11-18 实拉）

> 与 §五/§九（个体记忆五能力·失效双时态）·§七（实体解析）·§十三（矛盾解决位置）·§r759A（前瞻记忆）分工：那些管「单个记忆系统内部怎么存/更新/裁决」，本节管「记忆分布在一个群体（或多 agent）时，谁知道谁懂什么」——**元记忆的对象从「自己的记忆」扩到「别人的 + 外部存储的」**，是与个体记忆质量正交的一层；agent 团队的个人记忆再强，没有 who-knows-what 目录也调不动别人的知识。

- **记忆分布在人 + 外部 aid，TMS = 个体记忆 + 元记忆 + 交互过程三件套，不是「共享一个大脑」**：MIT Moreland 逐字「few people rely exclusively on their own memories, which are limited and often faulty. Instead, most people supplement their own memories with external aids. These memory aids include both objects (e.g., address and appointment books, lists of uncompleted projects) and other people (e.g., friends, spouses, coworkers)」；「a transactive memory system thus provides access to more and better information than any single group member could remember alone」；Wegner 概念（CMU Gupta 逐字）「a dynamic system comprising of (1) members' current level of knowledge and skills (i.e. individual memory system); (2) their current understanding of each others' task-relevant knowledge and skills (i.e. individual meta-memory); and (3) the inter-member processes that facilitate the dynamic updating of meta-memory and subsequent allocation and retrieval of knowledge」。Ren & Argote 结构面+过程面逐字「both a structural component (the linkages of individual memory to the collective) and transactive processes that make the transactive memory dynamic」。**判据：多 agent / 人机混合记忆的盘点要分三层**——① 各成员自身记忆（个体能力）② 关于「谁懂什么、东西存哪」的元记忆目录（本层常缺）③ 更新目录与分配/检索的交互过程；只盘①会把「团队记不住」误判成「个体记忆不强」，实为②③缺失。元记忆可指向外部档案（百科逐字「a directory for labels that are not stored in one's own memory, but in an external source ... another person's memory system, or a specific physical or digital archive」）⇒ 目录里的「存储位置」字段须能指到外存句柄，不止指人。

- **编码/存储/检索三过程本身是 transactive（随交换更新），且 turnover 破坏目录**：百科逐字「the development of a transactive memory system involves three stages: encoding, storage and retrieval. These processes are transactive, meaning that they are updated as members exchange information with one another」；个体层四过程逐字「encoding ... incoming information is designated a relevant 'label' ... storage ... assimilated in memory along with knowledge with similar labels ... The labels are used to guide the retrieval process ... forgetting happens automatically whereby knowledge that is not accessed for a long time starts to decay」，而元记忆「can serve as a directory for labels ... in an external source」。MIT Moreland 逐字群体绩效随共事时间提升但成员变动打断「managers should try to minimize changes in a group's composition (due to absenteeism, leaves, transfers, or turnover) because the arrival of newcomers and/or departure of oldtimers from the group can seriously disrupt its transactive memory system」。**判据：① 标签（label）是检索与目录共用的寻址键——写入时无标签＝后续既不能检索也不能被目录登记；② 团队/会话成员变动（agent 换模型、成员增减、会话重建）须显式重建 who-knows-what 目录，不能假设目录还在**——这是 §r751A「换抽取算法按破坏性变更处理」在群体层的对应面（那条换算法，本条换成员）。

- **「谁知道谁懂什么」必须公开宣布才生效，私下自知无效；伴侣/熟人优于陌生人是因为知道对方领域就避免重复存**：MIT Moreland 逐字 Stasser 凶案实验「some clues were distributed to everyone, whereas other clues were distributed in ways that provided every member with expertise on a different suspect ... Every group was informed that its members might receive different sets of clues. Information about exactly who knew what, however, varied ... Simply informing group members about their own expertise had little impact on group performance, but announcing everyone's expertise helped group members to discuss more of the critical clues and thereby solve the crime」；百科逐字 Hollingshead「romantic partners ... performed better on knowledge recall than dyads ... couples will memorize more words in a list than two strangers when they are rewarded on number of unique words you recall ... couples know how best to remind each other of the knowledge they have, and that couples have a good conception of the other's knowledge and will therefore avoid memorizing words within their partner's domain」。**判据：多 agent 里只让每个 agent「自己知道自己是某领域专家」不够，必须把专长目录广播成全员可查询的共享对象**（公开宣布 vs 私下告知的差是群体绩效分水岭）；且目录带来「分工不重复存」的收益——检索先查目录定位到对口成员/外部档案，而非每个 agent 各存一份。与 §七实体解析分工：那条防「错合把事实挂错实体」，本条管「知识该放谁那、怎么找到」——一个是身份正确性，一个是分工与寻址。

**提升层**：多 agent 记忆 / 团队知识治理 / 检索寻址。触发词：transactive memory、TMS、Wegner、who knows what、元记忆目录、external aids、individual memory + meta-memory + transactive processes、encoding/storage/retrieval transactive、label 寻址、turnover 破坏目录、Stasser 凶案、Hollingshead couples、专长公开宣布、分工不重复存、structural + process component、与实体解析分工。

### r763A 来源与判非（2026-11-18 实拉，逐字核验）
- `https://web.mit.edu/curhan/www/docs/Articles/15341_Readings/Social_Cognition/Moreland_et_al_Socially_Shared_Cognition_at_Work_Whats_Social_pp57-84.pdf`（**MIT 课程库全文 PDF，WebSearch 逐字**：Wegner 1987 外部 aid 论、TMS=知识+who-knows-what 共享觉知、少依赖自身记忆、external aids 含 objects 与 other people、群体复杂度越高越有用、turnover 破坏、Argote 学习曲线、Stasser 凶案实验「公开宣布专长」才奏效逐字）— **第一独立域（同行评议章节全文）**。
- `https://www.cmu.edu/sites/default/files/cmu-tepper-site-files/2025-06/2022-organizational-behavior-and-theory-gupta-dissertation.pdf`（**CMU Tepper 博士论文，WebSearch 逐字**：TMS/TAS/TRS 三系统、Wegner 1987/1995 三件套（个体记忆/元记忆/交互过程）、Ren & Argote 2011 definition、编码-存储-检索-遗忘四过程与 label 机制、元记忆作外部源目录、directory updating/member specialization/credibility 三测度）— **第二独立域（学位论文一手）**。
- `https://ergngevd.top/wiki/Transactive_memory` + `https://oecs.mit.edu/`（**WebSearch 快照逐字**：Wegner 1985 提出、三过程 transactive 随交换更新、Hollingshead couples vs dyads 实验、成员专长 domain、external memory aid 类比、structural+process 二分、penn state 百科对照）— **第三、四域交叉（百科/认知科学入口，立场登记，不作唯一来源）**。
- **判重**：全库 SKILL.md 精确扫描 `transactive` / `交互记忆` / `who knows what` / `谁知识谁` / `元记忆目录` / `分布式记忆` 仅 `meta/mi-memory` 1 命中，核为该技能 §r732B-1「记忆五能力」中的检索语境词，**非 TMS 本体**；与 §五/§七/§九/§十三/r759A 结论不复用；与 r762(TI/PI/PDI)/r761(OI/EI/SI)/r760(AI/VI/DI) 九模块结论不复用；豆包自留地 WB 0 落地。
- **未采纳**：Wegner 1985 vs 1987 提出年份口径差（百科作 1985、论文作 1987，两存只记概念）、具体实验样本量与 effect size、TAS/TRS 两系统完整展开（本轮只取 TMS，留作 OI 编排候选）、神经定位与量化模型参数。

## r767A · 检索诱发遗忘（RIF）：检索是抑制性选择，练一条会压低同类未练条（来源：Anderson, Bjork & Bjork 1994 检索练习范式，Brain Sciences 2021 综述 PMC8467325 全文逐字 + Anderson/Bjork/Bjork 2000 PubMed 11082860 逐字 + Rowland et al. 2014 Frontiers 复现与边界 PMC/PubMed 25484872 + Bjork Lab《Interference and Forgetting》PDF 逐字，2026-11-19 实拉）

**这一节管什么**：记忆被检索不只是「读出」——选择性检索一个子集会**主动抑制**同类别未练习的相关项，使它们后来更难回忆。这是与 §十二 r751A「检索即改写被检索的那条」互补的另一面：r751A 管被读那条被改写，本节管**没被读的邻居被压低**。

### 三独点

1. **RIF 三态 Rp+/Rp−/control，练习收益不外溢到同类邻居反而使其低于基线**：检索练习范式＝学习类别-样例对（FRUIT-ORANGE）→ 只对部分类别的部分样例做词干线索练习（FRUIT-OR___）→ 延迟后类别线索自由回忆。结果模式 `Rp+ > control > Rp−`：Rp+（练习类别中练过的）回忆最好，Rp−（练习类别中没练的，如 FRUIT-BANANA）**低于** control（没练类别的没练项，如 METALS-IRON），尽管二者学习时长相同。综述逐字：「recall of Rp+ items is generally improved on the final test relative to the control items, and, more important, recall of Rp− items is typically impaired relative to the control items, thus reflecting RIF」。**判据：一次检索的成功不能当作「同簇其他条目仍可及」的证据，须单独测 Rp− 类邻居；把高频检索当免费的知识巩固是错的，它附带抑制代价。** 与 §十一 r747C 延迟保持、§十二 r751A 保真度分工（那两条管被练/被读条本身，本条管未被练的同簇项）。

2. **抑制说 vs 阻断说是两个可分离的因果解释，独立线索（independent probe）是裁决实验**：blocking account 认为 Rp+ 被强化后在最终测验时抢答、干扰 Rp−；inhibition account（item suppression）认为练习时 Rp− 主动被压低其表征激活。综述逐字区分：抑制说「assumes that the suppression directly reduces the activation level of the competing memory representation itself」，故 RIF 应**与测验线索类型无关**；independent-probe 实验用**全新线索**（sports-S___ 而非原线索 hobby-S___）测 Rp−（Soccer），此时不会调出 Rp+ 产生阻断，「should exclude potential blocking effects」而 RIF 仍在 ⇒ 排除纯阻断解释。**判据：要证明「某条被抑制」而非「被别的条盖住」，必须换一条与练习线索无关的独立线索再测一次；只在原类别线索下观察下降，两种解释分不开。** 另有 2000 年实验逐字：竞争练习（词干要求回忆样例）产生 RIF，非竞争练习（同样重复次数但要求回忆类别名）不产生——「retrieval-induced forgetting is not caused by increased competition arising from the strengthening of practiced items, but by inhibitory processes specific to the situation of recall」。**重要纠正**：该 2000 论文题名带 recall-specific，但 2021 综述明确 RIF **并非只在回忆中出现**——「RIF is not only observed with category-cued recall but also arises in yes–no item recognition testing, and when ROC analysis is applied」；两处口径并存登记，不择一，判据取「抑制作用于表征本身、测验格式不是 band 时仍应复现」。

3. **RIF 是稳健但带边界的效应，复现须带范式与样本口径，不支持的范式如实保留**：Rowland et al. 2014 逐字：传统 retrieval-practice 范式下本科生样本（Exp1）与 internet 样本（Exp2）都复现 RIF，但用 Anderson & Spellman 1995 **independent cue procedure 时未复现**（Exp3）。综述亦列反例 Williams & Zacks 2001。**判据：报告「检索会抑制邻居」必须写清用哪个范式与样本，不能当无条件定律；换线索程序后效应消失是真实边界而非实验失败，须与「抑制说」并列登记而非抹掉。** 人类记忆机制迁移到多 agent 记忆检索按 rules/08 §五作待验证假设，只取三条可机检口径：① 检索命中某条时记一条「同簇未检索项」的对照召回率，别只看命中率；② 判断抑制还是覆盖，用一条与本次检索词无关的独立证据 ID 再查一次；③ 换检索/排序程序的回归用例须包含 original 与 independent-cue 两种，缺一不算验完。

### 来源
- `https://pmc.ncbi.nlm.nih.gov/articles/PMC8467325/`（**Brain Sciences 2021 综述《The Mechanisms Underlying Interference and Inhibition》全文，WebFetch 200 逐字**：retrieval-practice 三阶段、Rp+/Rp−/control 定义、inhibition vs blocking 两说、independent probes 排除 blocking、RIF 在 recognition/ROC 亦出现、Williams & Zacks 2001 反例）— **第一独立域（同行评议综述全文）**。
- `https://www.pubmed.ncbi.nlm.nih.gov/11082860/`（**Anderson, Bjork & Bjork 2000 PubMed 11082860 摘要逐字**：competitive vs noncompetitive practice 对照、「only the competitive practice subjects were impaired」「not caused by increased competition … but by inhibitory processes specific to the situation of recall」；题名 recall-specific 与 2021 综述口径冲突如实两存）— **第二独立域（原始实验一手摘要）**。
- `https://pubmed.ncbi.nlm.nih.gov/25484872/`（**Rowland, Bates & DeLosh 2014 Frontiers in Psychology 摘要 PubMed 25484872 逐字**：本科生与 internet 样本复现、independent cue procedure 未复现）＋ `https://pmc.ncbi.nlm.nih.gov/articles/PMC1885480/`（RIF 三阶段与 `Rp+ > METALS-IRON > FRUIT-BANANA` 模式逐字）— **第三、四域交叉（复现边界与范式一手）**。
- `https://bjorklab.psych.ucla.edu/wp-content/uploads/sites/13/2016/07/RBjork_2003.pdf`（**UCLA Bjork Lab 官方 PDF 逐字**：「Forgetting is not simply a failure … there must be some means of restricting what is retrieved」，selection-suppression 与注意类比）— **第五域（实验室官方，立场登记）**。
- **判重**：全库 SKILL.md 精确扫描 `retrieval-induced` / `RIF` / `检索诱发遗忘` 在 `meta/mi-memory` 仅 1 处（§r751A 判重串中作异命题预留，非本体）；`检索诱发` 全库 0。本节与 §十二 r751A（被读那条被改写）、§十一 r747C（学习技法延迟保持）、§十三 r755A（矛盾解决层）结论不复用；与 r766(TI/PI/PDI)/r765(OI/EI/SI)/r764(AI/VI/DI) 九模块结论不复用。**豆包自留地 WB 0 落地**。
- **未采纳**：具体抑制的神经环路/前额叶-海马机制（综述有但属生物层，不迁 agent）、Rp− 效应量具体百分比与样本量（口径随范式变）、Anderson & Spellman 1995 独立线索程序的完整实验材料、与 §七实体解析的合并策略（异命题）。

## r771A · 睡眠依赖的系统巩固：离线期把不稳定表征转成长期存储，重激活是时钟而非背景（来源：Nature Communications 2021 s41467-021-23520-2 内源重激活逐字 + Nature Neuroscience 2023 s41593-023-01381-w SO/spindle/ripple 顺序耦合逐字 + Nature Communications ncomms15404 素材特异再加工 + npj Science of Learning 2025 s41539-025-00340-3 个性化 TMR，2026-11-19 实拉）

**这一节管什么**：前面各节管「醒着时记忆怎么被改写/抑制/调度」。本节管**离线期（睡眠）系统级巩固**——新编码的不稳定表征如何在没有被提取时被转到皮层长期存储。与 §十二 r751A（取回即改写被读那条）、§十一 r747C（间隔练习的延迟保持）互补：那两条是清醒态的重写与练习调度，本条是无外部任务时的离线转移。人类神经机制迁移到 agent 按 rules/08 §五作待验证假设，只取三条可机检口径，不迁生理频率。

### 三独点

1. **系统巩固是「突触巩固」与「系统巩固」两条独立机制，且离线转移由三种振荡的顺序耦合定时**：原文逐字区分 synaptic consolidation（局部回路的 LTP，靠短延迟 co-firing 的 STDP）与 systems consolidation（记忆痕迹跨 hippocampal–cortical 网络转移）。三种 NREM 振荡各管一段：皮层慢波 SO 的 up-state 起兴奋窗口 → 丘脑皮层 spindle 嵌在 up-state、门控 Ca²⁺ 内流利于可塑 → 海马 ripple 落在 spindle 的可兴奋 trough、把重放送到皮层靶点。Nature Neuroscience 2023 iEEG 逐字：SO up-state 支配下 spindle 给 ripple 设定发生时间窗，顺序耦合带来放电率、局部短延迟互相关、跨区 MTL 交互三级阶梯式上升，为 STDP 与系统巩固造条件。**判据：「离线巩固」不是笼统睡一觉，而是「局部稳定化」与「跨区转移」两件事分别验收；转移是否发生看跨区交互/重放的时序耦合，不是看局部激活强弱。** 与 §十二 r751A 分工：那条管单次取回改写原条，本条管跨存储层的整体迁移。

2. **重激活强度预测巩固水平，但「内源」与「外源提示（TMR）」是两类证据，且 TMR 对难记忆要个性化**：2021 内源范式（无外部线索）逐字：用多变量解码在 NREM 期捕捉到学习材料的自发重激活，且 **SO-spindle 耦合精度预测重激活强度、重激活强度又预测个体巩固水平**——这是相关性证据链。与之相对，TMR（睡眠中给线索外源触发）能增强表征，但 2025 npj 逐字：固定提示协议忽略个体差异与记忆痕迹强度，对「难回忆」材料收益递减（记忆强度-巩固呈倒 U），按个人回忆表现与任务难度调频的个性化 TMR 才显著降低衰减、改善纠错。**判据：报「重放提升巩固」须分清是自发重激活的相关证据还是外源提示的干预证据，二者不可互证；单一固定提示策略对高难条目可能反效果，须按条目强度分档调干预频率。**

3. **巩固是周期性/分阶段的时序过程，机制归属仍有争议，迁移只取可机检口径不择一**：ncomms15404 逐字：再加工不是整夜均匀发生，而呈周期性、在学习后约 3h 与 6h 两个窗口最强；NREM 与 REM 分工有 sequential hypothesis（两阶段先后接续）与独立假说（各管不同方面）两说，原文明言「differential function … still controversial」。2025 TMR 亦记倒 U 关系。**判据：报告「巩固效果」须带时间窗与阶段口径（学习后多久、NREM/REM 哪段），不能笼统说「睡了一觉变好」；两说并存不择一。** agent 落地只取三条：① 把「离线巩固」拆成局部稳定化与跨层转移两个动作分别记录；② 高价值条目的再激活/摘要调度带时间窗与强度分档，不搞一次性固定频率；③ 迁移属待验证假设，不因「生物上有此机制」就当作 agent 必须实现。

### 来源
- `https://www.nature.com/articles/s41467-021-23520-2`（**Nature Communications 2021 内源重激活全文 WebSearch 逐字**：SO-spindle complex 给内源自发重激活定时、耦合精度→重激活强度→巩固水平的相关链、TMR 外源与内源之辨、systems consolidation 经由海马-新皮层转移逐字）— **第一独立域（期刊全文）**。
- `https://www.nature.com/articles/s41593-023-01381-w`（**Nature Neuroscience 2023 iEEG 全文 WebSearch 逐字**：synaptic vs systems consolidation 两机制定义、SO up-state→spindle→ripple 顺序耦合、放电率/短延迟互相关/跨区交互三级阶梯、STDP 最优条件）— **第二独立域（期刊一手）**。
- `https://www.nature.com/articles/ncomms15404`（**Nature Communications 素材特异再加工全文 WebSearch 逐字**：再加工周期性、学习后 3h/6h 峰、NREM/REM 分工 sequential vs 独立两说并存且「still controversial」）— **第三独立域（期刊全文）**。
- `https://www.nature.com/articles/s41539-025-00340-3`（**npj Science of Learning 2025 个性化 TMR WebSearch 逐字**：固定协议忽略个体差异与痕迹强度、倒 U 关系、个性化按回忆表现与难度调频降低衰减）— **第四域（干预一手）**。
- **判重**：全库 SKILL.md 精确扫描 `sharp-wave`/`ripple`/`sleep spindle`/`慢波`/`睡眠巩固`/`system consolidation`/`离线重放`/`SO-spindle` 全 0 命中（含本技能）。本节与 §十二 r751A（取回即改写）、§十一 r747C（间隔练习）、§十三 r755A（矛盾解决层）结论不复用；与 r770(TI/PI/PDI)/r769(OI/EI/SI)/r768(AI/VI/DI) 九模块结论不复用。**豆包自留地 WB 0 落地**。
- **未采纳**：具体到频段（SO 0.5–1Hz/spindle 11–16Hz/ripple 100–200Hz）的生理参数、Ca²⁺ 内流分子通路与 STDP 波形、各类 TMR 刺激音频协议、NREM/REM 分工的唯一裁定（两说并存不择一）。

## r775A · 错误记忆与来源监控：高置信的错误条目能从「语义要点」里自发长出来（来源：Reyna 等模糊痕迹理论综述 PMC4815269 全文逐字 + Saleh 等《Cognitive and neural mechanisms underlying false memories》PMC10567586 全文逐字 + CUNY Pressbooks 心理学教材 DRM/Loftus 逐字 + 百度百科「错误记忆」四理论模型，2026-11-19 实拉）

### 三独点
1. **DRM 范式证明「要点」本身会凭空造出未编码条目，且置信度与真词相当**：presented 词表（bed/rest/dream/snooze）共享语义，未呈现的关键诱饵（sleep）被高比例错误再认，"almost as highly as presented targets"；模糊痕迹理论（FTT）解释为我们并行存 verbatim trace（表面形式）与 gist trace（语义要点），"False recollections are based on meaning (gist), especially in the absence of verbatim information"，而 "recollection of verbatim content suppresses false memories"。判据：**按要点/摘要聚合生成的记忆条目必须标为派生（inferred/gist）且与逐字锚点分离存——「语义上应该存在」是错误条目的高发源，不是证据**；这与本技能 §五 r732B episode 溯源、§十二 r751A「检索即改写」互补（那两条管事实从哪来/被改写，本条管条目从要点里被凭空生成）。
2. **误导信息效应与 DRM 里 verbatim 的作用方向相反，两类错误记忆不能互相替代验收**：一手逐字指出 misinformation 里 "verbatim memory ... promotes false-memory acceptance"（记得审讯里那个锤子 → 更可能误认现场有锤子），DRM 里 "better verbatim memory for the presented word would help people reject the unpresented word"（记得呈现的是螺丝刀 → 拒绝锤子诱饵）；gist 在两范式里都促接受。且 Ost 等 2013 实测 "failed to find correlations between misinformation effects ... and DRM effects"。判据：**「抗植入污染」与「抗要点诱饵」是两块独立指标，各自的负例用例要分开建**——前者测事件后信息覆盖，后者测无中生有的语义邻居，单测一个不能宣称记忆可信。
3. **激活-监测理论（AMT）把错误定位到「来源归属失败」，想象膨胀说明纯内部模拟也能造出高置信记忆**：AMT 逐字 "false memory occurs when participants fail to monitor the source of the activated item, and thus mistakenly remember the critical lure that was generated externally ... rather than internally (from spreading activation)"，"Any disruption in the source monitoring has been shown to increase false memory"；imagination inflation 显示 "merely imagining a non-existent event increases the likelihood that the individual will later report having actually experienced that event"，靠反复心理模拟抬高熟悉度与可及性、混淆来源监控。判据：**high confidence 不能当真实性证据，验收要能逐条回答「这条是从材料编码来的，还是从要点/想象里生成后被误归属的」**——与 r751A「流畅度≠准确率」同族但落点在来源归属；与 agent 落地只取三条可机检口径（派生条目单独标源/抗污染与抗诱饵分栏/高置信条目强制逐字锚点回归），按 rules/08 §五作待验证假设。

### 来源
- `https://pmc.ncbi.nlm.nih.gov/articles/PMC4815269/pdf/nihms-749930.pdf`（**Reyna 等《How Fuzzy-Trace Theory Predicts True and False Memories》PMC 全文 PDF WebFetch/WebSearch 逐字**：DRM bed/rest/dream→sleep 关键诱饵、verbatim/gist 双 trace、misinformation 与 DRM 的 verbatim 反向作用、Ost 2013 无相关）— **第一独立域（理论一手全文）**。
- `https://pmc.ncbi.nlm.nih.gov/articles/PMC10567586/`（**Saleh 等《Cognitive and neural mechanisms underlying false memories》PMC 全文 WebFetch 200 逐字**：DRM 语义相似生错、FTT gist 在无 verbatim 时驱动错、AMT 来源监控失败逐字、misinformation 由事件后信息覆盖原记忆）— **第二独立域（综述一手全文）**。
- `https://pressbooks.cuny.edu/hursonpsych101extras?p=225`（**CUNY《Problems with Memory》教材 WebSearch 全文逐字**：FURNITURE 词表诱发未呈现家具、Donald Thomson 错认案、Loftus & Palmer 1974 smashed/contacted 与破玻璃两周后出现率翻倍）— **第三域（教材交叉）**。
- `https://baike.baidu.com/view/88911.html`（**百度百科「错误记忆」WebSearch 全文逐字**：Deese1959→Roediger&McDermott1995、四理论模型——内隐激活/模糊痕迹/来源监测/激活监测、单词类 DRM 与事件类误导信息两范式分类）— **第四域（中文百科交叉，立场登记）**。
- **判重**：全库 SKILL.md 精确扫描 `DRM`/`critical lure`/`关键诱饵`/`模糊痕迹`/`fuzzy-trace`/`激活监测`/`imagination inflation`/`想象膨胀`/`misinformation` 在 mi-memory 正文 0 命中（仅 §r751A 来源段列 `misinformation effect` 作判重词、Loftus 仅作判非异命题提及，非落地）；与本技能 §五 r732B（episode 溯源）/§十二 r751A（检索即改写/流畅度≠准确率）/§r767A（RIF 遗忘）/§r771A（睡眠巩固）不复用；与 r774(TI/PI/PDI)/r773(OI/EI/SI)/r772(AI/VI/DI) 九模块结论不复用。**豆包自留地 WB 0 落地**。
- **未采纳**：Loftus 具体样本数/速度估计数值与百分比、fMRI/ERP 脑区与神经振荡、DRM 词表联想强度参数、错误记忆的年龄/情绪/人格差异、法庭证词应用与 Mandela Effect 社会学解释（均属实验细节或临床/司法域，不迁移到 agent 记忆工程）。

## r779A · 定向遗忘（directed forgetting）：遗忘是受控执行过程，不是被动衰减（MI · 2026-11-20 实拉，多独立域交叉）

> 来源：Rummel, Marevic & Kuhlmann 2016《Investigating storage and retrieval processes of directed forgetting: A model-based approach》DOI 10.1037/xlm0000266 PubMed 摘要 WebFetch 200 逐字（第一手）+ Anderson & Hanslmayr 2014 综述《Neural mechanisms of motivated forgetting》PMC4045208（item/list 两范式与 accessibility vs availability 术语逐字，第二独立域）+ Bäuml 等《Forget me (not)?》Frontiers PMC4644810 全文（选择性复述 vs 提取抑制两说逐字，第三域）+ MDPI 2022《Obliviate!》元分析（抑制/替代两策略神经分离逐字，第四域交叉）。

### 三独点
1. **item-method 与 list-method 的遗忘成本落在不同阶段，不能用一套「删除」口径概括**：Rummel 2016 多项模型逐字——两种范式的「遗忘收益」都来自 to-be-remembered 条目**更好的存储**（better storage）；但「遗忘成本」分野：list-method 成本来自 to-be-forgotten 条目**提取减少**（reduced retrieval），item-method 成本**不只**来自存储减少（当时主流观点），**还**来自提取减少（"occurred not only due to reduced storage ... but also due to reduced retrieval"），且实验二在排除回忆输出顺序影响后仍复现该新发现。这修正了「item=选择性复述编码期 / list=提取抑制」的简单二分。判据：**记忆清理要区分「当初没存好（写入侧）」与「存着但取不出（检索侧降权/抑制）」两栏**——与本技能 §十三 r755A「decay 降权不删 vs eviction 真删」互补：那条是系统自动机制，本条是**有意指令驱动的受控遗忘**，说明同一个「忘」字背后至少两类可分离的加工。
2. **「可及性」与「可用性」是两种独立的遗忘，提取线索能区分它们**：Anderson & Hanslmayr 综述 Glossary 逐字定义——提取失败可能是「没访问到已存记忆」（accessibility）也可能是「记忆已不在系统里」（availability）。关键实验判据：list-method 的遗忘效应**只在自由回忆出现、再认测试不出现**，因为再认时重新呈现条目即解除抑制（release from inhibition），证明条目**已被编码并仍存着、只是暂时不可及**；item-method 效应在再认也出现，说明条目**根本没被好好编码**。判据：**验收「真删还是暂时压住」必须换一种提取线索再测一次**——原线索取不出不代表数据没了；这与 §r767A RIF「换独立线索再测证明被抑制而非被覆盖」同源，但那条测的是练一条压同簇邻居，本条测的是**遗忘指令**对目标条目本身的作用，机制族不同。
3. **意图性遗忘有至少两条可分离策略——直接抑制 vs 替代/语境切换，产品含义不同**：MDPI 元分析与 ScienceDirect 2021 逐字——直接抑制（direct suppression）走额叶-海马抑制回路（frontally-mediated suppression），替代/thought substitution（想象别的事）走 VLPFC/IFG 语境转移（contextual shifting）；行为上两者都能造成遗忘，但 Forget 线索引发可预测未来遗忘的额叶振荡功率变化，Imagine 线索则靠条目-线索表征相似度下降。且抑制效应有剂量-反应关系（no-think 次数多才显著，16 次有效、1 或 4 次不显著），效应量小（32 研究元分析平均召回下降约 8%），并有重复失败案例。判据：**「让用户/agent 忘掉一条」要显式选策略**——压制（不再检索、降可及性、可恢复）适用于「暂时不该浮现」；替代（写一条新的语境/内容覆盖）适用于「旧值已失效要换新」；两者不可混报效果，且抑制的效应量小、需多次触发，不能做一次就算忘干净。按 rules/08 §五，人类记忆机制迁移到 agent 作**待验证假设**，只取三条可机检口径（存储/提取两栏、换线索验真删、策略显式声明），不因生物有此机制就断言 agent 必然如此。

### 来源
- `https://pubmed.ncbi.nlm.nih.gov/26950491/`（Rummel 等 2016 多项模型研究 PubMed 摘要 WebFetch 200 逐字：收益=更好存储、list 成本=提取减少、item 成本=存储+提取双因、输出顺序无关复现）— 第一独立域（期刊一手摘要）。
- `https://pmc.ncbi.nlm.nih.gov/articles/PMC4045208`（Anderson & Hanslmayr《Neural mechanisms of motivated forgetting》PMC 综述全文 WebSearch 逐字：item/list 范式图、accessibility vs availability 术语、list 只在自由回忆出现再认消失=解除抑制）— 第二独立域（综述一手全文）。
- `https://pmc.ncbi.nlm.nih.gov/articles/PMC4644810/pdf/fpsyg-06-01741.pdf`（Bäuml 等《Forget me (not)?》Frontiers 全文 PDF WebSearch 逐字：选择性复述说 vs 提取抑制说、loudness illusion 策略证据）— 第三域（实验期刊全文）。
- `https://www.mdpi.com/2227-9059/10/7/1555/html`（《Obliviate!》2022 元分析 WebSearch 全文逐字：直接抑制 vs 替代两策略、额叶-海马 vs VLPFC/IFG 神经分离、剂量-反应）+ `https://www.sciencedirect.com/science/article/pii/S0010945221002422`（2021 EEG 逐字：Forget 额叶振荡 vs Imagine 表征相似度、16 次有效/8% 平均下降/重复失败）— 第四域交叉（立场登记）。
- **判重**：全库 SKILL.md 精确扫描 `directed forgetting`/`定向遗忘`/`intentional forgetting`/`选择性复述`/`release from inhibition` 在正文 0 命中；与本技能 §十三 r755A（系统自动 decay/eviction 双机制、遗忘四策略）/§r767A（RIF 练一条压同簇、换独立线索裁决）/§r751A（检索即改写、可及性≠保真度）分工不复用；与 r778(TI/PI/PDI)/r777(OI/EI/SI)/r776(AI/VI/DI) 九模块结论不复用。**豆包自留地 WB 0 落地**。
- **未采纳**：fMRI/ERP 脑区坐标与振荡频段、多项模型的具体参数估计与拟合优度、临床创伤/创伤后遗忘应用、各实验样本量与年龄组差异（属实验细节或临床域，不迁移到 agent 记忆工程）。

## r783A · 编码特异性原则（encoding specificity）：线索效力来自"编码时与目标共存了什么"，不是语义相似度（MI · 2026-11-20 实拉，多独立域交叉）

> 来源：Tulving & Thomson (1973) 原始实验经 Simply Psychology 全文（WebFetch 被 Cloudflare 拦，以 WebSearch 该页全文逐字片段登记，第一手）+ Wikipedia《Encoding specificity principle》（WebFetch fetch failed，以 WebSearch 全文逐字片段登记，第二独立域）+ UCL Hardwicke 2016 博士论文 PDF WebSearch 全文逐字（cue-overload / memory-as-discrimination，第三域）+ 科普中国「线索依赖性遗忘」与百度百科「编码特异性原则」WebSearch 全文逐字（中文权威交叉，第四域）。

### 三独点
1. **线索的效力来自"它是否在编码时与目标一起被存下"，不是它与目标的通常语义关联强度**：Tulving & Thomson (1973) 逐字——受试学习"BLACK—train"这类弱配对，测试时先给强关联词 white 常**再认失败**，随后给原弱线索 train 却能**回忆出同一个词**；"recognition failure of recallable words" 推翻了"再认总优于回忆"的默认假设。判据：**记忆检索的键不是语义相似度排序，而是写入那一刻与目标共存的上下文/线索**；给一条记忆建检索线索，必须在写入时就把它与目标一起编码，事后补的语义近似词不产生同等效力。与 §r732B episode 溯源互补：那条管事实从哪个 episode 来，本条管 episode 内"哪些线索与目标绑定"。
2. **情境效应主要是"回忆现象"，测试供给强线索时消失——所以"取不出"不等于"没存"**：Godden & Baddeley (1975) 潜水员实验，岸上/水下学习与回忆四组合，环境匹配组回忆量高约 50%；1980 年同范式改测**再认**则无情境效应。判据：验收"记忆是否还在"必须换线索类型再测一次（自由回忆 vs 再认 vs 不同情境线索），单一路径取不出就判"已删"是错误结论——与 §r779A「accessibility≠availability 换线索验真删」同族，但本条给出"匹配编码情境"这一具体线索维度，并指出**测试本身供给强线索会抹平效应**。
3. **编码-提取匹配不是唯一决定因素，须与线索过载/判别竞争并报**：UCL 论文逐字——cue-overload principle（Watkins & Watkins 1976）：一个线索关联的痕迹越多效力越低；Nairne (2002) 与 Poirier 等 (2012) 的 memory-as-discrimination 假说认为表观的"匹配越好记得越好"很大程度是因为线索更易把目标从竞争者中区分出来；反例：线索 X 只关联目标 A，线索 Y 同时关联 A 与竞争者 B，X+Y 虽使 A 匹配度最高，却因 Y 引入 B 的竞争反而不如只用 X。判据：**加线索不是越多越好，优先只绑定目标的独占线索、避免共用线索引入竞争**；与 §r767A RIF（练一条压同簇邻居，检索的抑制后果）不同面，本条是线索设计的竞争面。

### 来源
- `https://www.simplypsychology.org/context-and-state-dependent-memory.html`（**WebFetch 被 Cloudflare 拦 block**，以 WebSearch 该页全文逐字片段登记：Tulving & Thomson 1973 BLACK-train/white 再认失败、Godden & Baddeley 1975 约 50%、1980 recognition null、Marian & Neisser 2000 双语线索）— 第一独立域（实验综述一手，降级如实登记）。
- `https://en.wikipedia.org/wiki/Encoding_specificity_principle`（**WebFetch fetch failed**，以 WebSearch 全文逐字片段登记：encoding depends on context、context words add/delete/replace 降 recognition、语义相关词未在编码时出现则无效、弱相关但编码在场胜过强相关但缺席、Tulving & Osler 1968）— 第二独立域（百科交叉，降级如实登记）。
- `https://discovery.ucl.ac.uk/1519819/1/thesis_Hardwicke_2016.pdf`（UCL 博士论文 WebSearch 全文逐字：cue-overload principle、Nairne / Poirier memory-as-discrimination、X/Y 线索反例、Godden & Baddeley 与 Eich 1975 状态依赖）— 第三域（学术论文一手）。
- `https://www.kepuchina.cn/article/articleinfo?business_type=100&ar_id=244499`（科普中国「线索依赖性遗忘」WebSearch 全文逐字：图尔文 1973 编码特殊性原理、巴德利内在/外在语境、鲍尔心境一致性）+ `https://baike.baidu.com/item/%E7%BC%96%E7%A0%81%E7%89%B9%E5%BC%82%E6%80%A7%E5%8E%9F%E5%88%99/53705432`（百度百科「编码特异性原则」WebSearch 全文逐字：2014《心理学名词》第二版界定）— 第四域（中文权威交叉，立场登记）。
- **判重**：全库 SKILL.md 精确扫描 `encoding specificity`/`编码特异性`/`情境依赖`/`context-dependent`/`Tulving` 在记忆类技能正文 0 命中本体（`meta/di-decision-tradeoff` §r715C-2 的 `context-dependent preference` 是 AHP 合成模式"偏好依赖参照系"，异命题判非）；与本技能 §r732B（episode 溯源）/§r779A（定向遗忘 accessibility vs availability）/§r767A（RIF 换独立线索裁决）/§r751A（检索即改写）分工不复用；与 r782(TI/PI/PDI)/r781(OI/EI/SI)/r780(AI/VI/DI) 九模块结论不复用。**豆包自留地 WB 0 落地**。
- **未采纳**：Godden & Baddeley 的具体词表与回忆百分比精度、Eich 1975 大麻状态依赖的神经机制、Marian & Neisser 双语自传体记忆细节、Tulving 1973 原始实验被试数与统计检验（属实验细节或临床域，只取三条可机检口径）。

## r787A · 序列位置效应（serial position effect）：首因与近因是两套可分离的写入机制，不是一条记忆曲线（MI · 2026-11-22 实拉，多独立域交叉）

> 来源：Glanzer & Cunitz (1966)《Two storage mechanisms in free recall》经 PMC4226135《Neuroscientific Evidence About the Distinction Between Short- and Long-Term Memory》全文 WebFetch 200 逐字（双分离逻辑与两操纵，第一手）+ Cambridge 大学教材《Memory》第一章 PDF WebSearch 全文逐字（15 项三延迟条件、rehearsal buffer 首因机制，第二独立域）+ Athabasca University Press《Inferring Cognitive Processes》WebSearch 全文逐字（functional dissociation 推断逻辑、maintenance vs elaborative rehearsal，第三域）+ psychologysorted《Glanzer & Cunitz 1966》PDF WebSearch 全文逐字（原始程序四条件，第四域交叉）。

### 三独点
1. **首因与近因由两套机制产生，靠"双分离"而非单曲线判定——一个操纵只动一端**：Glanzer & Cunitz (1966) 逐字（PMC 全文）"a slowed presentation rate increased the primacy effect ... this did not modify the recency effect. By contrast, increasing the delay between the end of the list presentation and recall reduced the recency effect ... this manipulation, however, did not alter the primacy effect."；首因归 LTM（早期项被复述转入长期存储），近因归 STM（末项仍在短时存储中活跃）。判据：**验"一条记忆写入是否稳固"不能只看一次召回曲线，要用两个正交操纵各打一端**——放慢/重复写入只应抬高首因端，延迟+干扰（阻断复述）只应削平近因端；一端动另一端不动才算两套机制，两端同涨同跌说明是单一因素（如注意力总量）。与 §r751A「即时可及性 vs 延迟保真度」分工：那条测同一条记忆跨时间的漂移，本条测**序列不同位置**属于哪套存储。
2. **近因可被延迟+干扰任务抹掉，首因不动——"刚好写进去"不是"已经存下来"**：Cambridge 逐字 15 项三条件（immediate / 10s / 30s filled delay），"The recency effect was not observed following a 30-second delay in free recall testing"；Athabasca 逐字阻止复述（心算）使近因效应"even disappeared with sufficiently long recall delay"，而"delaying recall did not alter the primacy effect"。判据：**刚写入、尚在活跃缓冲里的条目属于"近因态"，一次干扰/上下文切换就会丢**；agent 把关键事实写进长期记忆后须以"延迟+插入无关任务后仍可取回"为落地门，不能拿写入当次即可命中当存证；这与 §r783A「取不出≠没存，换线索验真删」互补——那条换检索线索，本条换**写入后是否经过阻断复述的延迟**。
3. **首因端靠复述/加工，是"可控但有限容量"的资源分配，不是位置本身的魔力**：Cambridge 逐字 Rundus (1971) 出声复述实验——早期位置得到更多 overt rehearsals 因而更牢转入 LTM；Athabasca 逐字 presentation rate 加快→复述时间减少→首因下降，且 elaborative rehearsal（Craik & Lockhart 1972，把新项与已有知识联结）胜过 maintenance rehearsal（机械保持）。判据：**要让一条记忆进入"首因态"须给它分配独占的复述/精加工资源，且缓冲容量有限，先入先出会挤掉中段**；落地时把必须长期保留的约束排在开始处并显式精加工（关联既有规则/给理由），不要指望中段项自动稳固；但反对"单一存储"的证据也在（见下未采纳），本条只取可机检的双端操纵判据。

### 来源
- `https://pmc.ncbi.nlm.nih.gov/articles/PMC4226135/`（WebFetch 200 全文逐字：Glanzer & Cunitz 1966 双分离逻辑、slowed presentation rate 只增 primacy、delay 只减 recency、MTL 早期 vs 顶叶晚期探针双分离；同文 unitary-store 反证段）— 第一独立域（综述论文一手全文）。
- `https://www.cambridge.org/core/services/aop-cambridge-core/content/view/8278F5A00BE082D2F1F69B0482A0219D/9781009440394c1_1-26.pdf/introduction.pdf`（WebSearch 全文逐字：15 项三延迟条件、recency 在 30s 延迟后消失、rehearsal buffer 先入先出、Rundus 1971 出声复述）— 第二独立域（大学教材一手）。
- `https://read.aupress.ca/read/b0491aef-2323-45de-b66c-44a8a630b3fb/section/239a1b99-1257-440c-90f9-1d82937fd98b`（WebSearch 全文逐字：functional dissociation 推断两存储的逻辑、阻止复述使近因消失而首因不变、presentation rate 反向影响、maintenance vs elaborative rehearsal）— 第三域（开放教材一手）。
- `https://psychologysorted.blog/wp-content/uploads/2019/07/glanzer-and-cunitz_1966.pdf`（WebSearch 全文逐字：46 名美国陆军男性、15 表×15 词、immediate/10s/30s 干扰三条件、30s 近因消失首因保持、样本局限）— 第四域交叉（原始实验教程，立场登记）。
- **判重**：全库 SKILL.md 精确扫描 `serial position`/`系列位置`/`首因效应`/`primacy`/`recency effect` 记忆类正文 0 命中本体（`defaults/wb-context-compressor` 的 recency 0.25 是记忆价值函数的衰减因子，异命题且属豆包自留地 WB 0 落地）；与本技能 §r751A（检索即改写，同条跨时漂移）/§r767A（RIF 检索抑制）/§r779A（定向遗忘 accessibility≠availability）/§r783A（编码特异性换线索）分工不复用；与 r786(TI/PI/PDI)/r785(OI/EI/SI)/r784(AI/VI/DI) 九模块结论不复用。**豆包自留地 wb-execute-discipline / wb-context-compressor WB 0 落地**。
- **未采纳**：unitary-store 单一存储反证（PMC 同文 Ranganath & Blumenfeld 2005：MTL 损伤也损害新异信息的短时保持，双分离可作任务差异解释）——作为真实学术冲突如实登记，不否定双分离判据但也不冒充"两套存储已被证明"；Glanzer & Cunitz 原始被试数与统计检验细节、Brodie & Prytulak 呈现速率参数、fMRI 脑区坐标（属实验细节，只取可机检双端操纵判据）。

## r791A · 前摄/倒摄干扰（interference） · 全文下沉 `references/down_MI_r791A_前摄倒摄干扰.md`（摘要：PI/RI 两向与 RIF 正交、AB/AC 范式 24h 自发恢复推翻即时覆盖=永久改写、相似性倒 U 与 release from PI）

## 双过程再认：熟悉感是连续强度，记得才是带来源的阈值检索（r795F 独立实拉 2026-11-22，≥2 独立域一手交叉，3 独点）

§错误记忆/来源监控管「高置信≠真实」，本章补认知层的分离机制——相似度命中只给 familiarity，来源与顺序来自 recollection，二者不是同一个标量的强弱。

**独点1** 双通道输出：检索须分别给出连续相似度（familiarity，d′/ROC 曲率）与阈值式细节命中（recollection，含 source_id/span/timestamp/context）；只有单一标量判「不可区分熟悉与记得」。Yonelinas 2010 逐字：familiarity 是 quantitative memory strength、recollection 是 threshold retrieval「recall detailed qualitative information…where or when」。

**独点2** 来源可追溯门槛：命中只有 similarity score 而无来源/时间/上下文时，标签固定为 `familiarity-only`，不得写「已记忆/可追溯」。Eichenbaum 2005 逐字：familiarity「offers no information about the order of events」——顺序与情境只有 recollection 给。

**独点3** 评测双口径：在变化的置信阈值下分别报告 hit vs false alarm，并给出 ROC 截距（recollection）与弯曲度/d′（familiarity）；另设 inclusion / exclusion 两条件（PDP：允许用来源 vs 要求排除仅熟悉项）估两过程贡献 `I=R+F−(R×F)`。只报单一 accuracy 判不合格。

- **判重：`familiarity` 本体仅 §r747A「熟悉感错觉」一句（巩固效用评级语境），`recollection`/ROC/PDP 专节 0；与本模块错误记忆、编码特异性分工不复用。豆包自留地 WB 0 落地。**
- **来源与诚信**：https://pmc.ncbi.nlm.nih.gov/articles/4251874/?report=classic（Yonelinas/Aly/Wang/Koen，Hippocampus 20(11)，2010-11，WebFetch 200 逐字：定量强度 vs 阈值检索 / d′ 与 ROC 截距）；https://www.ebi.ac.uk/europepmc/webservices/rest/PMC13407481/fullTextXML（Balota，Memory & Cognition 54(5)，2026-01-30，WebFetch 200 逐字：PDP inclusion/exclusion / I=R+F−(R×F)）；https://pmc.ncbi.nlm.nih.gov/articles/PMC1389783/?report=classic（Eichenbaum & Fortin，J Exp Anal Behav，2005，WebFetch 200 逐字：全有全无 vs 连续增量 / 熟悉不提供顺序 / 截距与曲率）。PMC 默认 URL 返回 HHS 拦截页，改 ?report=classic 成功；Yonelinas 原始 PDF 403 未强取。 逐字全文与判非见 `references/r795F_双过程再认.md`。

## 测试效应：检索不是中性读取，短时重读占优、延迟测试占优（r796F 独立实拉 2026-11-22，≥2 独立域一手交叉，3 独点）

§双过程再认管「熟悉与记得分离」，本章管**每次检索本身会改造记忆**：把「多复习几遍」换成「分散地提取」，才对延迟保持有效。

**独点1** 短期/延迟交叉反转必须写出：5 分钟后重复学习优于重复测试，但延迟测试（2 天/1 周）下先前测试保持显著更好，即使重复学习提高了学习者信心（Roediger & Karpicke 2006 逐字）。判据——只写「测试永远优于重读」或只写「多复习几遍」均不合格。

**独点2** 机制锚点：提取会直接强化记忆表征（「retrieve … directly strengthen the memory representation」），recall 式测试收益大于 recognition 式多选题；判据——方案无 retrieval 动作、只有 exposure/重读，判「未命中测试效应」。元认知错觉须写进结论：重读提升 confidence 却不提升延迟保持。

**独点3** 三要素可机检：retrieval（recall 非 recognition）+ spacing（分散而非集中，study time is distributed）+ feedback（增强但非必需）；判据——agent 记忆检索「每次检索都强化特定路径」是人类被试结论的跨领域类比，必须标注推断不得当实证引用。

- **判重：`测试效应`/`testing effect`/`retrieval practice` 本体 0 命中（retrieval practice 仅豆包自留地一句），与 §r795F 双过程再认、§巩固效用分工不复用。**
- **来源与诚信**：https://journals.sagepub.com/doi/10.1111/j.1467-9280.2006.01693.x（Roediger & Karpicke，Psychological Science 17(3)，2006，WebFetch 200 逐字：testing effect 定义/5min 与延迟反转/信心提升但保持更差）; https://journals.sagepub.com/stoken/rbtfl/dEzGRXuJ8AzLI/full（Rohrer & Pashler，Educational Researcher 39(5)，2010，WebFetch 200 逐字：提取直接强化表征/测试+学习优于等时重读/分散学习/回忆优于再认）。无 WebFetch 失败。agent 外推已标推断。 逐字全文与判非见 `references/r796F_测试效应.md`。

## r798A · 自我参照效应（全文下沉 `references/down_MI_r798A_自我参照效应.md`：把信息挂到"关于我"的结构上比一般语义更深；内容零丢失）

## r802A · 工作记忆多成分模型（Baddeley multicomponent）：有限的不是一条总线，而是若干可独立干扰的子系统（MI · 2026-11-23 实拉，≥2 独立域一手交叉，3 独点）

**独点1** 「工作记忆」不是一个统一容量槽，1974 起被拆成中央执行 + 语音回路 + 视觉空间模板三成分、2000 再加情景缓冲器；子系统分离的证据是**选择性干扰**——声学/语义/视觉相似的干扰各自打击对应子系统，而非整体掉分（Groningen 博士论文逐字「The distinction of slave systems is mainly supported by the distinct interference effects induced by acoustic, semantic, and visual similarity」）。判据——方案把「上下文/工作记忆」当成单一 LRU 槽，无法解释为何两类不同载荷能并行、同类载荷互相踩，判未命中；应允许按模态/通道分栈并各自设容量与干扰面。

**独点2** 中央执行是**注意控制与调度**，不是又一个存储器：其功能是「attention and focusing, active inhibition of stimuli, planning and decision-making, sequencing, updating, maintenance and integration of information」并与长时记忆通信（LibreTexts 逐字）；它甚至是否为单一系统仍无定论（「It is still unclear whether it is a single system or more systems working together」）。情景缓冲器才是它的「storage component」，负责把语音/视觉/长时记忆的信息绑定成带时间顺序的整合单元（episode）。判据——把「控制器」与「暂存区」合并成一个对象（调度逻辑和数据混住）判违规；控制（谁被注意、谁被抑制、排序更新）须与绑定存储分离，否则无法解释「执行功能受损但单模态存储完好」。

**独点3** 语音回路自身还是两层、且行为效应可机检：一个只持续数秒的「sound storage」+ 一个靠出声/默读复述维持它的「articulatory processor」；词长效应（长词比短词难记）、发音抑制（articulatory suppression 打断复述）、语音相似效应（同音词混淆）都是它的可观测指纹（LibreTexts 逐字 + APA 词典逐字）。判据——记忆子系统的设计若声称「有复述/刷新机制」，须能对应到至少一种可测干扰或长度效应，否则是命名不是机制。agent 外推（把多成分映射为多通道 buffer + 中央调度 + 情景绑定层）属**跨领域类比，标推断不得当实证**；与 §前瞻记忆（意图通道）、§交互记忆 TMS（外部 aid 外脑）正交不互换。

**判重：`工作记忆`/`working memory` 本体多处为语境提及（前瞻记忆线索、编码特异性 Godden & Baddeley 情境依赖），但 `多成分模型`/`Baddeley 1974 四成分`/`phonological loop`/`episodic buffer`/`central executive` 全库 0 专节；与 §r759A 前瞻记忆（意图）、§r763A TMS（分布外部化）、§r783A 编码特异性（线索维度）分工不复用。豆包自留地 WB 0 落地。**
**来源与诚信**：https://socialsci.libretexts.org/.../5.02%3A_Components-Central_Executive_Phonological_Loop_Visuospatial_Sketchpad（LibreTexts 开放教材，WebFetch 200 全文逐字：1974 三成分 / 2000 情景缓冲器 / 中央执行功能清单 / 语音回路两层 / 视觉空间模板可能再分两套 / 词长效应）——第一独立域（教材一手）；https://dictionary-apa-org.libdata2015.hilbert.edu/working-memory（APA 词典镜像，WebSearch 全文逐字：multicomponent / episodic buffer binds cross-domain / essential to LTM storage / 取代 unitary STM）——第二独立域（权威词典一手）；https://pure.rug.nl/ws/portalfiles/portal/867737981/Complete_thesis.pdf（Groningen 博士论文，WebSearch 全文逐字：slave systems 由 acoustic/semantic/visual similarity 干扰分离 / episodic buffer 时序 / Cowan 嵌入加工模型批评）——第三域（学术一手）。均为教材/论文一手全文，未虚构；Cowan 批评仅取「单一存储模型争议」结论，不展开。逐字全文与判非见 `references/r802A_工作记忆多成分.md`。

## r806C · 双重编码（全文下沉 `references/r806C_双重编码.md`）

## r810C · 位置记忆法（method of loci）：把顺序挂到稳定路线的检索结构上（MI · 2026-11-26 实拉，≥3 独立域一手）

**独点1** 它是「编码+回忆」两阶段的空间化检索结构，不是把两码并列的口号：美国国家科学院《Learning to Think Spatially》Appendix D 逐字「the method of loci involves two phases: encoding and recall」——编码＝想象一个熟悉区域、生成连接可记地点的**感知丰富路径**、把每个待记项通过与某个地点互动的图像挂上去；回忆＝在脑中重走该路径、逐点「停下」取回物件。每个地点是一个 retrieval cue，全部地点合起来是 retrieval structure（Frontiers 逐字）。判据：一条记忆若只列无序要点、没有稳定路线与逐点锚位，就没有这个结构；与 §r806C 双重编码分工——那条给「语词/表象两条通路」，本条给「顺序如何由一个外部空间骨架承载」。

**独点2** 检索结构不是记忆天才的独有特权，但收益有前提：Chase & Ericsson 技能记忆三原则（significant encoding / structured retrieval / acceleration），Ericsson & Kintsch 把 LT-WM 泛化到所有人；van Dijck & Fias 2011 的 SPoARC 效应显示普通人的序列也有空间位置标签（前项偏左、后项偏右），故 Frontiers 逐字「retrieval structures stop being idiosyncrasies to be reserved to experts」；Maguire 等观察 10 位顶级记忆者中 9 位用过 MoL，Pridmore 2013 用位置法破 30 秒记牌纪录。但 PMC7892625 的实证给边界：健康组 N=71 词表有改善（Wilcoxon r=0.15），5 名精神分裂症患者**无显著改善**，原因「MoL seems to require episodic memory, working memory monitoring and executive functions」⇒ 把位置法当无门槛插件会踩空，能力不足者应先补外部 aid 与结构化目录（§r763A TMS），不是强行让人脑走路线。

**独点3** 失败要按层修复，且路线复用会串料：可机检结构是 `Palace → Route → Loci → Placements → Scenes → Memory Items`；召回失败分层诊断——找不到下一站＝路线问题、顺序错＝路线/点位间距问题、记得图像却答不出内容＝场景问题、答得出却忘了在哪一站＝放置问题（lociplace，商业站点立场登记）。科普中国给本土操作口径：熟悉场景中定明确路线与若干点、把项目视觉化并依次挂钩、「联想越奇特越好」，对有顺序的系列项目特别有用。边界：同一路线承载多批无关材料须清空或隔离旧场景，否则旧项目干扰新项目（与 §r791A 前摄干扰、§r767A 检索诱发遗忘正交通道不同）。PMC4056179 医学教育实证（78 名二年级医学生，28 人 MOL vs 50 人自主学习，MOL 组考核显著更好）为课堂证据，非记忆能力普适结论。

**判重**：全库 SKILL.md / module-memory / co-learn 对 `method of loci` / `记忆宫殿` / `位置记忆` 0 专节；与 §r802A 工作记忆视空间模板（内部子系统）、§r806C 双重编码（言语/表象通道）、§r783A 编码特异性（线索与编码语境共存）、§r759A 前瞻记忆（意图兑现）分工，不复用。豆包自留地 WB 0 落地。

**来源与诚信**：`https://www.nap.edu/read/11019/chapter/18.html`（美国国家科学院《Learning to Think Spatially》2006 Appendix D，WebSearch 逐字：两阶段定义、interactive imagery 最古老有效、比口头复述显著更好、图像抗遗忘持久）——第一独立域·国家科学院一手；`https://pmc.ncbi.nlm.nih.gov/articles/PMC4050427/`（Frontiers《2011 space odyssey》，WebFetch 200 全文逐字：技能记忆三原则、retrieval structures、SPoARC、普遍过程非专家独有、Pridmore 30 秒）——第二独立域·同行评议全文；`https://pmc.ncbi.nlm.nih.gov/articles/PMC7892625/`（WebSearch 摘要+介绍逐字：四步流程、健康 N=71 r=0.15、精神分裂症 5 人无改善、认知前提；WebFetch 返回 HHS 安全页非全文，如实登记）+ `https://pmc.ncbi.nlm.nih.gov/articles/PMC4056179/`（WebSearch 逐字：医学教育 78 人对照）+ 科普中国 + lociplace（商业立场登记）——第三、四、五、六域交叉。逐字全文与判非见 `references/r810C_位置记忆法.md`。

## r9044 下沉条目（原文已下沉 references/knowledge-base.md §r9044）

## r9043 下沉条目（原文已下沉 references/knowledge-base.md §r9043）

## r9042 下沉条目（原文已下沉 references/knowledge-base.md §r9042）

## r9041 下沉条目（原文已下沉 references/knowledge-base.md §r9041）

## r9040 下沉条目（原文已下沉 references/knowledge-base.md §r9040）

## §r829C · 组块化与工作记忆容量：全文下沉 `references/r829C_组块化与工作记忆容量.md`（摘要：7±2 是组块非原始项、Cowan4±1、专家靠大组块；内容零丢失）

## §r831C · 全文下沉 `references/r831C_间隔效应与遗忘曲线.md`（摘要：本节方法论要点与来源判非完整保留在引用文件，正文腾行；与后续章节不重叠）

## r9039 下沉条目（原文已下沉 references/knowledge-base.md §r9039）

## r9038 下沉条目（原文已下沉 references/knowledge-base.md §r9038）

## §r837C · 启动效应与内隐记忆（全文下沉 `references/r837C_启动效应与内隐记忆.md`，摘要：无意回想也改行为、遗忘症双分离是判据、须排外显污染；内容零丢失）

## r844A · 测试效应（全文下沉 `references/r844A_测试效应TestingEffect.md` 留路由行，零丢失）

## r857B · 前瞻记忆（全文下沉 `references/r857B_前瞻记忆ProspectiveMemory.md`，摘要：PM=意向在适当时机自发启动、事件型/时间型两成分、时间型更依赖额叶监控；内容零丢失）

## r870C · 情景记忆 vs 语义记忆（全文下沉 `references/r870C_情景与语义记忆分离.md`，摘要：Tulving 1972 时空+自我绑定 vs 语义知道感、Remember/Know、心理时间旅行是分界；内容零丢失）

## r879C · Bartlett 图式重构记忆（全文下沉 `references/r879C_Bartlett图式重构记忆.md` 留路由行，零丢失）

## r9037 下沉条目（原文已下沉 references/knowledge-base.md §r9037）

## r884C · 武器聚焦 weapon focus：高唤醒把注意窄化到中心异物，周边细节系统性丢失（MI · 2026-12-02 实拉，Fawcett et al. 2013 元分析原文+DOI+Wikipedia，≥2 独立域一手，3 独点；全文见 `references/r884C_武器聚焦与情绪唤醒记忆.md`）（全文下沉 `references/r895C_潜隐记忆Cryptomnesia.md` 留路由行，零丢失）

## r9036 下沉条目（原文已下沉 references/knowledge-base.md §r9036）

## r9035 下沉条目（原文已下沉 references/knowledge-base.md §r9035）

## r9034 下沉条目（原文已下沉 references/knowledge-base.md §r9034）

## r9033 下沉条目（原文已下沉 references/knowledge-base.md §r9033）

## r9032 下沉条目（原文已下沉 references/knowledge-base.md §r9032）

## r9031 下沉条目（原文已下沉 references/knowledge-base.md §r9031）

## r9030 下沉条目（原文已下沉 references/knowledge-base.md §r9030）

## r9029 下沉条目（原文已下沉 references/knowledge-base.md §r9029）

## r9028 下沉条目（原文已下沉 references/knowledge-base.md §r9028）

## r9027 下沉条目（原文已下沉 references/knowledge-base.md §r9027）

## r9026 下沉条目（原文已下沉 references/knowledge-base.md §r9026）

## r9025 下沉条目（原文已下沉 references/knowledge-base.md §r9025）

## r9024 下沉条目（原文已下沉 references/knowledge-base.md §r9024）

## r9023 下沉条目（原文已下沉 references/knowledge-base.md §r9023）

## r9022 下沉条目（原文已下沉 references/knowledge-base.md §r9022）

## r9021 下沉条目（原文已下沉 references/knowledge-base.md §r9021）

## r9020 下沉条目（原文已下沉 references/knowledge-base.md §r9020）

## r9019 下沉条目（原文已下沉 references/knowledge-base.md §r9019）

## r9018 下沉条目（原文已下沉 references/knowledge-base.md §r9018）

## r9017 下沉条目（原文已下沉 references/knowledge-base.md §r9017）

## r9016 下沉条目（原文已下沉 references/knowledge-base.md §r9016）

## r9015 下沉条目（原文已下沉 references/knowledge-base.md §r9015）

## r9014 下沉条目（原文已下沉 references/knowledge-base.md §r9014）

## r9013 下沉条目（原文已下沉 references/knowledge-base.md §r9013）

## r9012 下沉条目（原文已下沉 references/knowledge-base.md §r9012）

## r9011 下沉条目（原文已下沉 references/knowledge-base.md §r9011）

## r9010 下沉条目（原文已下沉 references/knowledge-base.md §r9010）

## r9009 下沉条目（原文已下沉 references/knowledge-base.md §r9009）

## r9008 下沉条目（原文已下沉 references/knowledge-base.md §r9008）

## r9007 下沉条目（原文已下沉 references/knowledge-base.md §r9007）

## r9006 下沉条目（原文已下沉 references/knowledge-base.md §r9006）

## r9005 下沉条目（原文已下沉 references/knowledge-base.md §r9005）

## r9004 下沉条目（原文已下沉 references/knowledge-base.md §r9004）

## r9003 下沉条目（原文已下沉 references/knowledge-base.md §r9003）

## r9002 下沉条目（原文已下沉 references/knowledge-base.md §r9002）

## r9001 下沉条目（原文已下沉 references/knowledge-base.md §r9001）


## r899C · 预测试效应（Pretesting Effect）：先猜后学，失败提取给正解腾出记忆位置（MI · 2026-12-07 实拉，阳明交大 Uedu 教学法规格 + Scientific American 中文《弄错的益处》+ Pan & Sana 2021 官方 PDF 著录，≥2 独立域一手，3 独点；全文见 `references/r899C_预测试效应.md`）
- **反直觉主效应**：正式学习前先尝试回答相关问题（即便几乎注定答错），后续记忆显著更好。Kornell/Hays/Bjork 2009 共 6 实验用虚构常识题与弱关联词对（star-night，生成目标词仅 5% 概率）；8 秒尝试 + 5 秒学习 vs 直接 13 秒学，**总学习时间同为 13 秒**，先猜组记忆更好——「学一对词13秒不如学5秒（若5秒 preceded by 8秒尝试）」（Scientific American 中文逐字）。⇒ 学习/巩固调度不是「先读透再练」，可在编码前插一次无评分的猜测。
- **预测试 vs 后测直接对决**：Pan & Sana 2021（JEP Applied 27(2)）跨 5 实验，操纵选择题/填空题、有无反馈、最终测验延迟 5 分钟或 48 小时；两者都优于无测验控制组，**预测组整体优于后测组**，且跨题型/反馈/延迟都成立（Uedu 逐字）。⇒ 记忆验收把「编码前测」与「编码后测」分栏，前者不是后者的廉价替身。
- **机制与必要条件**：主流解释=先猜迫使启动先备知识、注意到「不知道什么」，正解出现时注意力与编码深度提升（Uedu 逐字）；但**事后必须提供正解**——「猜完不對答案，效果無從發生」。⇒ 先猜流程必须闭合到正解；无反馈的猜测不是预测试效应，是错误固化风险（与既有 r747C 熟悉感错觉/无反馈自测条目分工）。
- **边界（最关键的实用判据）**：2024 St. Hilaire/Chan/Ahn 元分析（97/91 效应量）先测材料 g=0.54、**同课未测材料 g=0.04**（几乎为零）⇒ 先测只惠及被测到的内容，不要写成「预习让整章都记住」；对高度程序性技能（如数学解题）证据少；题目须与后续教学对齐；Toftness 真实课程录像实验只惠及被问信息；若题干符号/词义都读不懂应先补基础。⇒ 设计与验收都按「被测/未测」分栏报，未测栏不得沾光。
- **与既有条目分工**：r747C desirable difficulty 给「间隔/交错」的调度原则，r751A 提取即改写给「读出来会改写原条」的风险，本条给「编码前先失败提取」的独立增益与边界——三者不互相替代。

## r901C · 边界扩展 boundary extension：场景记忆"记多了边界外"，commission 型重构（MI · 2026-12-07 实拉，PubMed 一手摘要 + PMC 全文 + Scholarpedia/橙星云中文，≥2 独立域一手，3 独点；全文见 `references/r901C_边界扩展.md`）
1. **是"记多了"不是"记少了"，且是对真实世界的合理预测**：Scholarpedia 逐字 "an error of commission in which people confidently remember seeing a surrounding region of a scene that was not visible within the boundaries of the studied view (Intraub & Richardson, 1989)"；"although it is an 'error' with respect to the stimulus, it is actually a very good 'prediction' of the world that did exist just beyond the edges"。⇒ 记忆出现原始输入没有的内容不必然是幻觉——按场景惯例的边界外合理外推属 commission 型重构，须与凭空杜撰分栏；把"里面有什么"与"到底拍到了哪里"分开核对。
2. **快到 1/20 秒、一次扫视即发生，挑战"感知先于记忆"分界**：PubMed 摘要逐字 "false memory beyond the boundaries of a view… after less than 1/20th of a second"，42ms/250ms 掩蔽中断，saccade 后复现，效应量 d=.96/.78（saccade d=.85），"source monitoring can explain false memory after an interruption briefer than an eyeblink"；PMC "as brief as 42 msec (commensurate with a saccade)"、6–84 岁与 3 月婴儿均有外推。⇒ "刚发生/刚看过"不免核；不足 42ms 中断或一次眼动就足以外推，agent 对刚读片段的复述同样要做边界核对。
3. **是场景表征非图片记忆错误；分心放大、方向可不只向外**：PMC 逐字 "not evident in pictures that do not depict scenes"、"specifically associated with the processing of layout"、"anticipatory representation of layout occurs automatically… focal attention serving to constrain the boundary error"，分心实验 "BE… greater with divided attention"；橙星云交叉 Bainbridge & Baker 2020 边界可扩展也可收缩（近物易外扩、宽景记更紧）。⇒ BE 依赖场景表征、非场景孤立对象不产生；多任务下外推更大；报告写"边界偏移方向"而非一律"扩展"。与 §r884C 武器聚焦（唤醒窄化周边、记少了）异命题——那条周边被削，本条边界被扩。

## r903C · 部分线索效应：给线索反而损害回忆，检索是自限制过程（MI · 2026-12-07 实拉，UCLA Bjork Lab + 心理学报/心理科学官方 PDF，≥2 独立域一手，3 独点；全文见 `references/r903C_部分线索效应.md`）
- **反直觉主效应**：Slamecka 1968 命名——回忆时给刚学过的部分项目作线索，剩余项目回忆反而比无线索差；「线索越多越好」是错误直觉。agent 落点：往上下文塞大量已 Recall 条目当提示，会系统性压低对其余内容的召回。
- **竞争 vs 抑制两派 + 裁决**：Roediger/Stellon/Tulving 1977（216 被试）list-word context 抑制强于 extralist；放宽「只回忆目标项」限制后抑制减弱但未消除 ⇒ 检索时与目标词竞争；《心理学报》Stroop 效应量负相关、工作记忆容量正相关 ⇒ 认知抑制能力越强破坏越大，支持提取抑制假说。Bjork Lab：延长时间不能克服、允许输出线索项仍不消除负值（排除「核对线索」解释）；Rundus ratio rule + sampling with replacement 至今主导。
- **监控盲点与分工**：首次自定步速学习后被试监控不到线索负面效应（ease-of-task 无差异），练习后才意识到并增加下次学习时间 ⇒「提示有害」须显式反馈。与 r767A RIF（反复检索才压低未练项）分工：本条是**呈现线索即损害**、不要求练习；提示只给必要最少项，并按未提示项实际召回率验收。

## r1159C-1 · 记忆三作用域与两条过期机制（全文见 `references/r907C_感觉记忆与部分报告法.md` 下沉节，摘要：User/Repo/Session 三作用域·200 行硬顶·Copilot Memory 28 天过期·删除粒度粗；内容零丢失）


## r905C · 自传体记忆与 SMS：三层知识库 + 生成提取，回忆是重建不是回放（MI · 2026-12-08 实拉，百度百科 + Wikipedia + 中科院心理所 PDF + PMC2834574，≥2 独立域一手，3 独点；全文见 `references/r905C_自传体记忆与自我记忆系统.md`）
- **SMS 模型**（Conway & Pleydell-Pearce 2000）：autobiographical knowledge base + working self；知识库按具体性三层=lifetime periods（主题+临时知识）/ general events（围绕目标成败聚类）/ ESK（感知细节、消退快、越多越像真经历）。提取靠 generative retrieval（retrieval template 调节、评估不合适则精细化再检索，五步线索→生活片断→一般事件→ESK），特异线索可走 direct retrieval。
- **working self 塑形**：与当前目标不一致/挑战自我一致性的经历不被整合；「自传记忆主要是关于目标成败的记录」。过度概括化=生成提取过早截断（dysfacilitation）+ functional avoidance（创伤感知碎片被高层抑制），是可干预的（具体性训练改善抑郁）；音乐线索比面孔/文字唤起更多情景细节。
- **判据**：分三层记——概括结论不许冒充具体事件作证（ESK 细节消退最快、须感知锚点）；亲身细节回忆不自动当高保真证据（重建非回放、working self 塑形），回来源锚点+编码记录+延迟复测；与 r819C 闪光灯（接收情境单列）/r783A 编码特异性/r805A 图式重构互补。

## r907C · 感觉记忆与 Sperling 部分报告法：报告得少不等于记得少（MI · 2026-12-08 实拉，科普中国《感觉记忆》全文 + 超星《实验心理学》专题二，≥2 独立域一手，3 独点；全文见 `references/r907C_感觉记忆与部分报告法.md`）
- **测量方法决定观测容量**：50ms 呈现 12 字母，全部报告法只报 ~4–4.5；部分报告法随机音调提示单行、每行 75% ⇒ 推测总量 12×75%=9。差值来自报告过程中的消退，不是「瞬间只存 4 个」；线索延迟 150ms→75%、300ms→55%、>0.5s 与全部报告无差异。
- **两通道参数不同**：图像记忆约 0.25–1s、5–9 项；声像记忆可达 4s、约 5 项；按物理特征编码、形象鲜明、痕迹易衰退，只有被注意和加工才转入短时记忆。
- **判据**：agent 不能用「当时能吐出多少」反推上下文瞬时保留量；感知缓冲数百毫秒内消退，须即时线索式抽取并声明延迟；缓冲≠工作记忆≠长期记忆，三层分别验收。
- **边界**：9/9.1、4.5 是特定范式均值非固定脑容量，部分报告法给下限估计；与 r903C 部分线索效应（呈现已学线索损害其余回忆）分工：本条是编码后即时线索提升估计，那条是检索阶段竞争。

## r1181B-3 · 记忆银行按仓库分库 + 冷启动自动播种 + 按轮刷新 + opt-in 白名单静默跳过（来源：deepseek-plugin.org `vectorize-io/hindsight` 插件页 README，2026-12-08 r1181B 实拉，逐串命中原文）

- **原文事实（分库与隔离）**：`Resolves working directory to independent "memory banks" (default naming coding-agent::<repo-name>)`；效果是 `multiple DSH sessions won't have data bleed-through, sub-agent sessions won't be duplicated`。同一仓库多会话共享，子 agent 会话不重复建库。
- **原文事实（冷启动播种）**：监听 `agent/session-start` 做 cold-start checks，`automatically runs git history import and codebase structure analysis in the background`。开关与默认值：`autoSeed=true`、`seedLimit=300`（最多最近 300 条 commit）、`gitIngest="message"|"full"|"none"`、`codebaseSurvey=true`（只读结构勘察）、`surveyBudgetUsd=2`。
- **原文事实（刷新与超时）**：`pageRefreshEveryTurns=10`（每 10 个用户轮刷新知识页）、`reflectTimeoutMs=120000`（会话起始 recall 超时 120s）、`maxParallelRetains=10`（并发写入上限，遇 429 调低）。
- **原文事实（白名单与软开关）**：`optInOnly=false` 默认关闭；开启后 `optInPaths`（前缀匹配、自动展开 `~`），未列入目录 `silently skip writing`；`disabled=true` 才是硬停、连库都不建。三种部署（Cloud / self-hosted / local daemon `127.0.0.1:9077`）共用同一 HTTP 接口；每轮把命中知识以 `kind: 'plugin'` 注入模型输入。
- **判据**：① 记忆作用域要落成**命名空间**（`coding-agent::<repo>`），而不是靠提示词叮嘱“别串台”；作用域写进 bank 名，隔离才是结构性的。② 新仓库的记忆不应从零开始：冷启动先扫 git 历史与代码结构，把“项目是什么”自动播种，再谈增量。③ 知识页要按轮刷新而非只在写入时生成，否则代码变了、记忆页还是旧的。④ 自动写入必须有白名单：默认只对列入目录开启，未列入静默跳过，避免把私人目录/敏感仓库写进共享记忆。⑤ 记忆故障要能软降级（插件缺失不影响宿主启动），但不能把“降级”伪装成“记住了”。
- **与既有分工**：`wb-context-compressor` r184C 已写“按仓库/项目共享、跨仓库隔离”；本条补的是**分库命名、冷启动播种参数、刷新节拍、opt-in 白名单与三部署接口**——前者是边界原则，后者是运维参数。
- 提升层：工具（记忆库运维）/ 工作流（冷启动与刷新）。触发词：memory bank、coding-agent::repo、cold-start seed、seedLimit 300、gitIngest、codebaseSurvey、pageRefreshEveryTurns 10、optInOnly、optInPaths、127.0.0.1:9077、kind plugin。

## r1182A-1 · Active Memory 两条召回车道：规则可信命中先注入，弱命中才升级深召回子代理（MI · 2026-12-08 实拉，OpenClaw 官方 `concepts/active-memory/how-it-works` 34,607 字全文逐串命中，3 独点）
- **车道一：规则触发器召回**。每条用户消息先走 `Rule-Based Trigger Recall`；命中强且可信时直接 `Inject Bounded Hidden Context`（有界隐藏上下文），不启动子代理、不额外花推理。命中弱或为空才进入车道二。
- **车道二：先判“是否真要回忆”，再决定深召回**。没有回忆意图 → 只注入一条 `Bounded Recall Outcome`；有意图 → 交给 `Active Memory Deep Recall Sub-Agent`，该子代理**只能调用配置好的 memory recall 工具**。返回 `NONE` 时主回复照常继续；不可用时也只加一条固定有界说明，不把“没查到”写成“没有”。
- **运行面是硬边界**：官方明确它是 `conversational enrichment feature, not a platform-wide inference feature`。只对持久、面向用户的会话生效；headless one-shot、heartbeat/background、通用内部 agent-command、sub-agent/internal helper 一律不跑；inter-session 与 child completion 投递靠 **typed delivery origin** 直接跳过，不靠猜内容。
- **判据**：① 记忆召回要分两级——**便宜、可信的规则命中先走**，弱命中才升级到“带工具的子代理”，不要每条消息都开深召回。② 深召回子代理的工具面要收窄到**只读记忆工具**，它没有写权、没有通用执行权。③ “没意图/不可用/无命中”是三种不同结果，必须分别给固定有界说明；混成一个“无相关记忆”会误导主模型。④ 作用面按会话类型写死，后台任务和子代理不得继承交互式记忆注入。
- 提升层：工作流（记忆召回路由）/ 工具（子代理工具面）。触发词：Active Memory、Rule-Based Trigger Recall、Bounded Hidden Context、Deep Recall Sub-Agent、NONE、typed delivery origin、escalate/always/off、allowedChatTypes、deniedChatIds。

## r1182A-2 · 记忆溯源与删除是两套控制：准入挡未来、forget 删已产生；混合来源整条删，遗忘会话留墓碑（MI · 2026-12-08 实拉，OpenClaw 官方 `concepts/memory-provenance` 46,868 字全文逐串命中，3 独点）
- **三类记录各管一件事**：`Chunk provenance` 是索引块级分类码，用于信任门控与召回框架；`Entry origins` 把 entry key 绑到 agent + 源会话（SQLite），用于按会话找派生条目；`Curated-write records` 是记忆文件级写观察记录，用于删除时列出待复核文件。三者不能互相替代。
- **删除粒度是“整条”而不是“按人减句”**：一个 tracked entry 只要含任一被选中的 origin，就**整条删除**（`mixedLineageEntryKeys` 会列出这类混合来源条目）；官方明确 `does not ask a model to subtract one person's contribution from merged prose`。合并/取代时 origins 会转移到存活条目；替换结果不确定时也保留替换条目的 origins，保证以后还能被 forget 命中。
- **准入与删除分工**：`memoryPolicy.excludeSessions` 只对**未来**的 dreaming ingestion / backfill 生效，按会话元数据整会话排除，不按对话里的词匹配；它**不清除已有语料/候选/已提升条目**，也**不是文件系统权限**——被排除的会话仍可能直接写 MEMORY.md。要删已产生的数据必须走 `memory forget`。
- **forget 的操作风险**：默认立即删，只有 `--dry-run` 才预览；预览按当前状态现算、**不保存为删除计划**，也没有二次确认或 `--apply`。执行前要暂停直接 agent 编辑与外部 writer，因为它们**不共享 memory plugin 的 mutation lock**；失败可能留下部分清理，且必须保留 corpus/origin 证据直到依赖工件清完，不能手删证据“消错”。真正删除会先把会话记为 forgotten 再删工件，后续 ingestion/backfill/`memory index --force` 都检查该墓碑，所以**已忘会话不会被重新灌回**。
- **判据**：① “排除来源”和“删除已产生记忆”必须分成两个动作、两个时点；只配准入策略就宣称“已删除”是错的。② 删除按**来源会话**选，不按人名选；混合来源条目只能整条删，不能假装能按贡献拆分。③ forget 必须先 dry-run 核对 `sessionResolutions` / `entryKeys` / `mixedLineageEntryKeys` / `artifacts`，并把“预览不是计划、无二次确认、可能部分失败”写进操作SOP。④ 删除后要留 forgotten 墓碑，否则下一次重建索引会把刚删的内容灌回来。
- 提升层：工具（记忆存储与删除）/ 工作流（来源治理）。触发词：Chunk provenance、Entry origins、Curated-write records、mixedLineageEntryKeys、memory forget、--dry-run、forgotten session、excludeSessions、mutation lock、embedding cache。
## r1182B-3 · 事件型前瞻记忆的运行时契约：FTS 预筛 + 同事务复核 + 有界触发预算；事件型走 standing intent，不塞进 cron（来源：docs.openclaw.ai `concepts/standing-intents` 35,390 字全文，2026-12-08 r1182B 本轮 curl 200 逐串命中）（全文见 references/r857B_前瞻记忆ProspectiveMemory.md §r1182B-3）

- **★先按意图类型分流**：时钟型→scheduled task；事件型→standing intent（owner-directed，存 SQLite，eligible turn 前检查）；愿望型→带 review date 的 Markdown。判据：**“遇到事件做”不是“到点做”**，塞进 cron 会永远不触发或重复触发。
- **★匹配不用模型，靠 FTS 预筛 + 事务复核 + 上限**：整 token 命中（CJK 走 literal substring），同一事务复核 channel/sender/expiry/cooldown/fire budget，每 turn 最多 256 个候选；命中给有界隐藏上下文并当场 `fire_count++`。默认 24h cooldown、3 次、90 天过期。
- **★创建权限绑身份**：只有 owner 渠道能创建；admin/CLI 只能查看/取消；缺 authenticated channel 或 sender 就拒绝。host 不支持 hookInvocation 时跳过匹配且不消耗 intent。
## r1183B-3 · 内置记忆引擎的检索运行时：MMR 默认开 · sqlite-vec 独立只读进程 · 语义超时返回"部分结果"而不是全库冷却（来源：docs.openclaw.ai `concepts/memory-builtin` 310,344B / 27,830B 文本，2026-12-08 r1183B 本轮实拉；逐串命中 `Diversity-aware ordering with MMR enabled on hybrid results by default` / `Native sqlite-vec queries run in a separate, read-only process` / `at most two processes alive` / `retire after 30 minutes` / `returns those matches with a partial-result warning` / `does not put the entire memory corpus into the timeout cooldown` / `recall metadata is read after candidate retrieval so forgotten chunks are excluded`）

- **★默认检索栈是"关键词+向量+固定规则排序+MMR"，不靠模型重排**：内置引擎默认每 agent SQLite；关键词走 FTS5（BM25）或 PostgreSQL 原生全文，向量走 embedding，hybrid 合并；排序按 relevance、recency、write-time importance **固定规则**；hybrid 结果**默认开 MMR** 做多样性排序；还有不调用 recall 模型的 trusted trigger recall，为回复前提供有界上下文；CJK 用 trigram 分词；sqlite-vec 可选加速。判据：**"记忆检索"默认不需要额外模型**；要可解释的排序就守住固定规则，别把相关性全交给 rerank 模型。
- **★sqlite-vec 查询走独立只读进程，慢查询不堵 Gateway**：原生 sqlite-vec 查询在**单独的只读进程**运行，慢查询不阻塞 Gateway 事件循环；取消搜索会终止该查询进程，**OpenClaw 不在 Gateway 线程上重试该原生查询**；每个数据库复用进程，**最多 2 个进程存活**；空闲进程 **30 分钟**退休，或另一个数据库需要容量时被回收；**每次查询重新打开数据库**，保证已提交更新与被替换索引可见。判据：**"向量查询慢"要隔离进程，不要加线程池硬扛**；隔离后取消就是杀进程，不是等它跑完。
- **★检索的索引代际要保到 reader 关闭；遗忘的 chunk 在候选之后按元数据排除**：搜索会**保留其 index generation 直到 worker 关闭 reader**；recall metadata 在**候选检索之后**读取，这样被遗忘的 chunk 会被排除。关键词检索、recall 元数据、curated trigger/project 候选、源时间戳走 memory search worker；Gateway 等投影行并按同一排序规则应用；**session-only 搜索**把最终元数据与时间戳读取留在调用方，因为多一次 worker 请求会增加实测延迟。判据：**"刚忘掉的条目"不能在检索候选里复活**；代际与元数据读取顺序是防复活的关键。
- **★空闲预热只加载 worker，不开索引、不启动 embedding、不延迟 readiness**：Gateway readiness 之后，idle warmup 在第一次搜索前加载 active Memory Core 检索 worker；它**不打开索引、不启动 embedding provider、不延迟 readiness**；预热完成前到达的请求仍正常初始化检索，worker 沿用既有空闲退休策略。判据：**预热是"把工人叫醒"，不是"把库全打开"**；不能为了首搜更快而拖慢启动。
- **★语义检索到 30 秒工具 deadline 时，返回已就绪的关键词命中 + partial-result 警告**：如果语义检索在 `memory_search` 的 **30 秒工具 deadline** 到达时，来自记忆文件的关键词命中已就绪，就返回这些命中并附 **partial-result 警告**；**session transcript 命中需要新鲜可见性检查，被排除在超时恢复之外**；部分响应**不会把整份记忆语料打入超时冷却**；agent 没有最终回复时，fallback 警告要说明超时时长与是否有部分结果。判据：**"语义慢"不应让关键词结果一起陪葬**；部分结果要显式告警，且冷却范围只限失败的那部分。
- **★可索引工作区外目录，但不提供学习型重排**：`memory.search.extraPaths` 可索引工作区外目录；使用**有界词汇查询扩展**改善对话式召回，但**不提供 learned/model-based relevance reranking**；MMR 用固定规则本地跑。判据：**"扩路径"扩的是召回面，不是排序能力**；没有 rerank 就不要宣称有语义重排。
- **与既有条目的边界**：仓库已有记忆分层、provenance/删除、hybrid 检索与 heading-only chunk（r601A/r724B/r1773）；本条新增的是**MMR 默认开、trusted trigger recall、CJK trigram、sqlite-vec 独立只读进程与 2 进程/30 分钟、每次查询重开库、索引代际保 reader、遗忘 chunk 后置排除、idle warmup 边界、30 秒 partial-result 与冷却范围、extraPaths 但无 learned rerank**，重叠约 35%，独有增量 >65%。
- **提升层**：工具（检索进程与超时隔离）/ 工作流（候选后读元数据、预热与 readiness 分离）/ 可复用 Skill（"部分结果要告警、冷却只限失败面"的降级纪律）。触发词：FTS5 BM25、MMR、trusted trigger recall、trigram CJK、sqlite-vec read-only process、two processes、30 minutes retire、index generation、recall metadata、idle warmup、30-second deadline、partial-result warning、extraPaths、no learned reranking。
## r1183C-3 · USER.md 个人层不是"共享偏好的副本"：按 owner→creator 选一个文件、personal 覆盖 shared 用户偏好但不覆盖项目/安全、子代理永不带个人文件（来源：docs.openclaw.ai `concepts/user-model` 408,978B / 71,894B 文本，2026-12-08 r1183C 本轮实拉；逐串命中 `The assigned human owner's file first, otherwise the authenticated human creator's file` / `The personal file supplements, rather than replaces, the shared file` / `OpenClaw does not merge files or create a dossier` / `Subagent sessions still load only their allowed project instructions` / `Isolated cron sessions keep shared defaults only` / `The editor always uses the signed-in person, not the owner of the currently open chat`）

- **★一个会话只选一个个人 USER.md：owner 优先，否则 creator**：每个会话按"被指派的人类 owner 的文件优先，否则已认证的人类 creator 的文件"选一个；agent/system 指派不妨碍 creator 回退；**缺失文件或缺失合格人类身份时只用 shared 默认**；人类指派但无 profile ID 不回退 creator；显示名、渠道 sender ID、未知来源 creator ID、agent owner **都不能选个人文件**；会话重新指派在下一个新 turn 生效，不影响运行中 turn；另一参与者消息等自己的 turn、按自己的权限处理，**不切换本会话的个人上下文选择**。判据：**"当前说话的人"不等于"本会话该用谁的个人文件"**；队列里多人消息保持原选择。
- **★shared 在前、personal 在后；personal 只覆盖 shared 的用户偏好**：外部聊天轮先加载 shared 文件、再加载 selected personal；personal 是**补充而非替换** shared，覆盖冲突的 shared 用户偏好，**不覆盖项目规则或安全策略**；workspace 根 `USER.md` 无论目录叫什么都是 shared；多 agent 可 `sharedUserDir` 指向同一个 owner 目录，此时该 agent 的 workspace `USER.md` 被忽略；单用户 Gateway 只用 workspace 根，不暴露 personal 编辑器/聊天工具，也不加载第二份 per-profile 文件；已存在的 per-profile 文件**不自动合并**进根文件。判据：**"个人偏好"不能压过项目规则与安全**；覆盖顺序要能一句话复述。
- **★写入目标由请求者身份定，不由会话 owner/任务目录/模型给的 profile ID 定**：编辑器始终用**当前登录者**，不是"当前打开的聊天的 owner"，不能编辑他人文件或 shared 默认；`personal_instructions` 工具在所选 agent 的配置 workspace 里读写**请求者自己的**文件，**session owner、task directory、模型提供的 profile ID 永不选择写目标**；匿名/无 live authenticated requester 的自主运行不能用该例外；保存前读当前文件并带内容 hash 做版本检查，他人改过则保留草稿、重载再存；个人说明受 **4,000 字符** bootstrap 预算，配置更低预算与 provenance 检查仍生效；不得存 secrets；远程托管 workspace 报显式错误，不写另一个 Gateway 本地文件。判据：**"我能看到这个聊天"不等于"我能改这个聊天 owner 的偏好"**；写目标只认请求者。
- **★个人文件位置是 `users/<canonical-profile-id>/USER.md`，不是任务 worktree**：手动编辑要从 Gateway 已认证 profile/People 数据拿 durable profile ID，**不能用显示名、GitHub login、email、或消息里粘来的 profile ID**；worktree 会话加载同一份已保存个人文件，**不加载 worktree 里提交的副本**；shared bootstrap 仍来自会话所选 workspace。判据：**"在 repo 里改 USER.md"不会改到个人层**；worktree 副本只是代码，不是身份。
- **★不合并、不建档案；profile merge 只留 surviving primary ID**：profile 合并时选存活的主 ID，偏好要**自己移动**到该目录；OpenClaw **不合并文件、不创建 dossier**；缺席或不合格身份只用 shared 默认。判据：**"自动合并多人偏好"是隐私风险，不是便利**；宁可缺省，不要拼出一个混合人设。
- **★内部续接沿用会话选择；isolated cron 与 subagent 是明确例外**：subagent completion、`sessions_send`、goal continuation、cron/restart wake 等**同一会话的内部 turn 沿用该会话选择**；**isolated cron 只用 shared 默认**；**subagent 只加载其允许的项目指令，永不带 personal USER.md**；spawned session 的 prompt series 每个 turn 按其 session 选择键控（含 hidden task），后续 `sessions_send` 不重建缓存 prompt；Codex 无 managed relay 时只用 shared workspace preferences，因为 native thread instructions 会被子 agent 继承；managed relay 保留 parent-only personal delivery。判据：**"个人偏好"不能顺着委派链泄漏给子代理**；隔离任务宁可没有个人层。
- **★刷新粒度与冲突处理是"下一 turn"而不是"下一 token"**：USER.md 与会话开始时同 MEMORY.md 一起加载，有独立小 bootstrap 预算；长会话里编辑在**后续 turn**被拾取；文件缺席则启动继续、不报错；保存做 version check，独立 host 侧编辑器的冲突检测是 best effort，**避免 UI 与 host 进程同时改同一文件**；多用户 Gateway 用 token/password/device-token 的 shared-owner 登录会编辑 shared owner profile 的文件，要分人就用 individual sign-in。判据：**"刚改完没生效"先看 turn 边界**；并发编辑靠版本检查，不靠祈祷。
- **与既有条目的边界**：仓库已有 USER.md bootstrap 预算、sharedUserDir、provenance、4,000 字符限制；本条新增的是**owner→creator 选择顺序、personal 覆盖 shared 用户偏好但不覆盖项目/安全、写目标只认请求者、canonical profile 路径与 worktree 不加载副本、不合并/不建 dossier、内部续接沿用与 isolated cron/subagent 例外、下一 turn 刷新与版本冲突**，重叠约 40%，独有增量 >60%。
- **提升层**：记忆治理（个人层选择与写入边界）/ 工作流（owner/creator 回退、续接与隔离例外）/ 可复用 Skill（"一个会话一个 USER.md；personal 只压 shared 用户偏好"的模板）。触发词：USER.md、sharedUserDir、personal instructions、canonical-profile-id、owner first creator fallback、supplements not replaces、no dossier、worktree copy、isolated cron shared defaults、subagent no personal file、4,000 characters、content hash。