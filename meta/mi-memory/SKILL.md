---
name: mi-memory
description: 长期记忆治理（Memory Intelligence）。用户级MEMORY.md与模块记忆分层·容量/检索权衡·隐私不入·按来源删除级联·记忆评测五能力。13模块MI载体；LoP加工层次（深度决定持久·维持复述不进LTM）、生成效应、检索即改写（再巩固窗口·可及性≠保真）；矛盾解决位置（写入vs检索侧）·遗忘双机制（decay降权vs eviction真删）·前瞻记忆（事件/时间线索）·交互记忆TMS（who-knows-what元目录）·RIF检索诱发遗忘（Rp+/Rp−/control）·睡眠巩固（SO-spindle-ripple·TMR倒U）·错误记忆与来源监控（DRM·verbatim/gist·高置信≠真）·定向遗忘（accessibility≠availability·换线索验真删）·编码特异性（线索来自编码语境）·前摄/倒摄干扰·自我参照SRE·工作记忆（Baddeley四成分·中央执行=注意）·记忆宫殿（熟悉路线·两阶段）·蔡加尼克（优势不成立·写计划闭合）·TOT（语义到位语音断链）·间隔/遗忘曲线（24h丢50-70%）·记忆七宗罪·元记忆（FOK/JOL·测量反应性）·预测试效应（先猜后学·失败提取腾位·须正解对齐·只对被测材料有效）·图式重构（Bartlett·削平/同化/锐化）·启动效应与内隐记忆（无意回想也改行为·排外显污染）·CIE（撤回后仍依赖错误信息·因果缺口）·武器聚焦（唤醒窄化·中心-周边）·EFT（过去元素重组·鲜活≠准）·程序性记忆（know-how≠know-what·Fitts三阶）·冯雷斯托夫（独特性关系属性·鲜明≠重要）·潜隐记忆（来源监控错误·高确信·3-9%误归）·边界扩展（多记边界外·合理预测）·部分线索（反损召回·抑制/竞争）·感觉记忆/Sperling（报告量≠存储量）。扩散激活/扇形效应。·语义饱和（重复断联结）·巩固=写侧重组（merge/update/invalidate/abstract·与遗忘分开）·虚构症confabulation（无欺骗意图·触发×内容两轴）·认知地图（allocentric关系图·位置/网格细胞·结构内容分离）·CLT（内/外/相关·修正=内+外·图式自动化）·系列位置效应（首因/近因·U形·逆运算消近因铁证·中间双抑制）·互补学习系统CLS（海马快/新皮层慢·replay目标加权·灾难性遗忘）
version: 2.92.0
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

## 七、用户与环境背景（写入记忆前先核对）

- 用户：供应链本科（西安欧亚）；Agent 名称 yt；真实 AI 应用仅 WorkBuddy + 豆包；不装全局技能。
- 学习轮不碰已删 4 类：重构 / 拆单 / 多媒体取证 / 扩展构建。
- 全局自定义指令无写入存储（勿改 leveldb）；workspace 级 AGENTS.md 不自动继承全局，发现缺失就补 workspace 级。
- 技能入库偏好：拒"太专业 / 过小众"，以实用常用能落地为准。

## 八、共享记忆页必须单写者（r1196A）

- **共享页多写者会静默丢事实**：同一份共享记忆/进度页被多个 run 同时改写时，后写覆盖先写且不报错。实证：多个 Agent 同写一个共享页面，57 条合同事实只留下 41 条（72%）；改成每份合同一页、每页只有一个写者后，57 条全部保留。→ 判据：记忆与进度按“一个任务一个文件、一个写者”切分；共享页只做索引，不承载可丢的事实。需要合并时走显式 merge，不靠并发写同一页。
- **提升层**：工作流（记忆写入拓扑）/ 可复用 Skill（记忆分页与单写者规则）。触发词：共享页丢事实、57 条只剩 41 条、每任务一页、单写者、后写覆盖。

## 九、memory store 的硬边界与不可变版本（r1196B）

- **硬上限**：单条记忆最大 100 KB（约 2.5 万 token），每个 store 最多 1 万条，每个 session 最多挂 8 个 store；文档建议多个小而聚焦的文件。每次修改生成不可变版本，可审计、可按时间点恢复；只能在创建 session 时挂载，运行中不能增减；默认可读写，也可设为只读并由文件系统强制。
- **判据**：单条记忆当“一页”而不是“一库”；超 100KB 先拆主题页。可恢复版本是审计资产，不能拿“覆盖省空间”换掉。不可信输入下可写 store 会被提示注入写毒，参考资料/共享知识应挂只读。
- **提升层**：工具（存储约束）/ 工作流（记忆分页与审计）。触发词：100KB、1 万条、8 个 store、不可变版本、按时间点恢复、只读挂载。

## r1219F · 组块化：7±2 是组块数，不是原始项数；真人核心容量约 4（MI · 2026-12-10 实拉，≥2 独立域一手交叉，3 独点；全文见 `references/r1219F_组块化与容量4项.md`）
- **★7±2 vs 4：差别全在「组块」定义**：Miller 1956 的魔数 7±2 指 7 个独立 chunk；Cowan 2001 综述 200+ 研究逐字「when chunking is experimentally controlled, 4 items is the consistent limit」，核心容量 3–5（成人约 4、7–8 岁约 3）。科普中国：Cowan 框架核心「注意焦点约 4 个要素，不同于长时记忆中被激活的表征」。→ 判据：报「容量」必须说清是被试自己组的块还是实验控制的独立项，否则 7 与 4 会打架。
- **★专家不是容量大，是组块大**：homo-deus 逐字「A chess master 'remembers' more pieces because they chunk familiar patterns, not because they have more raw storage」；`F,B,I,C,I,A` 对儿童是 6 项、对成人是 `FBI`/`CIA` 两块。→ 判据：提升记忆吞吐靠建领域图式（把低层信息打成高层块），不靠「练更宽的 span」。
- **★时长限与「别扩容量、按容量设计」**：无复述时信息约 15–30 秒衰减（Peterson 倒减实验 18 秒后回忆降到约 10%）。Cowan 2014 教育综合结论：不要试图扩大容量，要按容量设计——避免同时呈现过多未整合信息（12 条要点超限、3–4 个标注组件匹配）、分层组织、子元素先自动化、匹配已有图式、外部化（写下来）。→ 报四件：块的定义、块数是否≤4、维持机制（复述/图式/外部化）、无复述时的衰减窗口。与 §工作记忆 Baddeley 四成分分工：那条讲结构，本条讲容量口径与设计含义。
- 来源：科普中国《记忆容量有限论》（Miller1956/Baddeley-Hitch1974/Cowan2001 神奇数字4/Daneman-Carpenter 2–5.5）；homo-deus《Cognitive Load: The Limits of Working Memory》（Cowan 200+ 研究/棋手组块/三类型负荷）；psychologic.online《Working Memory: Why It Matters》（Cowan2010 3/4/5 表/2014 教学含义）；longtermemory.com 与认知偏差学院米勒定律词条（FBI/CIA 例/Peterson18s）。均 2026-12-10 逐字。

> 学习轮/来源条目共 88 节，原文已整段下沉 `references/knowledge-base.md`（按 `rXXXX` 或关键词检索）；正文只保留常驻操作手册。

## r1208C · 知识页的“正文 / 别名 / 身份键”是三件套：改别名不动正文，身份键按类型唯一且冲突要点名占用者（来源：OpenClaw 发布说明 `https://docs.openclaw.ai/releases/2026.12.6`，2026-12-10 r1208C 逐字复拉；逐串命中 `add or remove a page's aliases` / `without rewriting its body` / `Duplicates are normalized away` / `an identity key already held by another page of the same type is rejected with that page named`）

- **★别名是独立索引，增删别名不得重写正文**：页面正文是内容，别名只是检索入口；把别名当正文改，会把“换个叫法”变成“改了一次内容”，版本历史和事实都可能被污染。→ 判据：**改检索入口与改内容要分成两种操作**；别名重复先归一化，不产生第二条同义记录。
- **★身份键在“同类型页面”内唯一，冲突时拒绝并点名已占用的那页**：身份键不是全局字符串，而是按页面类型分命名空间；新建/改键撞上同类型已有页面时，报错要带占用者，才能让人直接去合并或改名。→ 判据：**“键冲突”必须可定位**——只说“已存在”会让人反复试；点名占用页，才把冲突变成一次可执行的决策。
- **与 §十 实体解析分工**：§十 管“两次抽取是不是同一实体、错合怎么修”；本条管**知识页存储层的三件套边界**——别名可编辑、正文不动、身份键按类型唯一。→ **提升层**：工具（页面身份模型）/ 工作流（别名维护）/ 可复用 Skill（知识页写入检查单）。

## r1209A · 决策捕获只认两种结构信号：问题应答与选项回显，禁用标记词表（来源：GitHub `mksglu/context-mode`·`README.md`（SHA `eba4e62f1c1240156790558ffa814233b3066307`，50,105B），2026-12-10 r1209A 实拉；逐串命中 `Tool answer` / `PostToolUse` for `AskUserQuestion` with a JSON `tool_response.answers` / `Q: <question> → A: <label>` / `Option echo` / `Plain string compare, no regex` / `No marker-word list` / `a casual phrase frozen as a standing directive` / `#856` / `decision (user)`）

- **★只写两种决策记录**：① **Tool answer**——`AskUserQuestion` 的 `PostToolUse` 返回 JSON `tool_response.answers` 时，写成 `Q: <question> → A: <label>`，多选用 ` | ` 连接；返回不是 JSON 就不写（fail-safe，宁缺勿错）。② **Option echo**——用户下一条 prompt 去空白、case-fold 后，逐字等于上一轮某个选项标签，或等于上一轮助手的编号/字母选项（行首 `1.` `2.` `A)` `B)`），写成 `A: <label>` 并附 `ref: #<seq>`。比较是 `Plain string compare, no regex`。→ 判据：**只有“用户明确点了某个选项”才算决策**。
- **★不用标记词表**：不要用 `"decision:"`、`"let's go with"` 之类词表判定。理由有两条：词表只覆盖一种语言，换语言就漏；更严重的是会把随口一句冻结成常设指令（源文件点名 `#856` 的生产事故：`a casual phrase frozen as a standing directive`）。→ 判据：**错标一条决策的代价，远高于漏召回一句闲聊**；自由散文里像决策的话仍只当普通 prompt。
- **保留标签与改名规则**：`decision` 是保留 source label；用户若已有同名索引页，写入时改名为 `decision (user)`，不覆盖系统决策流。→ **提升层**：模型（判定边界）/ 工具（结构化写入）/ 可复用 Skill（决策捕获检查单）。

## r1209C · 记忆写入闸门只管“工具口”，不是文件锁；关掉一个 store 要把工具和提示一起摘掉（来源：Hermes Agent 官方 Memory 文档 `https://hermes-agent.nousresearch.com/docs/user-guide/features/memory`，2026-12-10 r1209C 实拉 366,504B；逐串命中 `memory.write_approval: true` / `staged for review with /memory pending` / `The gate covers writes made through the memory tool` / `It is not a file-system lock` / `its tool whitelist denies those write tools` / `the memory tool is dropped from the schema and its guidance block is dropped from the system prompt` / `so the model is never told about a tool it cannot use` / `rejects USER.md writes`）

- **★写入闸门要标清作用面：管工具，不管文件系统**：`memory.write_approval: true` 时，前台写入可就地弹确认；消息平台/脚本/后台自改进复核的写入 `staged for review with /memory pending`，再 `/memory approve <id>` 或 `/memory reject <id>`。但 `The gate covers writes made through the memory tool`，`It is not a file-system lock`——同一轮里 `write_file` / `patch` / 终端仍能直接改 `MEMORY.md`。→ 判据：**开了闸不等于封死**；要真封，得同时收掉通用写文件工具或加路径权限，不能只靠 memory 工具这一个口。
- **★后台复核不能自己给自己放行**：后台自改进复核的工具白名单 `denies those write tools`，所以它的保存只能走闸门进待审队列。→ 判据：**自动写入越“自动”，越要让它无路可绕**；白名单是闸门成立的前提，否则后台进程一条 `write_file` 就把审批绕过去了。
- **★关掉一个 store，要把工具与提示一并摘掉**：`memory_enabled` 与 `user_profile_enabled` 都关时，`the memory tool is dropped from the schema and its guidance block is dropped from the system prompt`，`so the model is never told about a tool it cannot use`；只关一半时，工具仍在但系统提示换成窄版，schema 只宣告剩下的 target，并 `rejects USER.md writes`。→ 判据：**能力不可用就别在提示里露脸**——只删执行、不删说明书，模型会反复调用一个注定失败的工具。
- **与 §九 store 硬边界分工**：§九 管容量、版本、只读挂载；本条管**写入审批的作用面，以及禁用后 schema/提示的同步收缩**。→ **提升层**：工具（写入闸门与 schema 收缩）/ 工作流（待审-批准-拒绝）/ 可复用 Skill（记忆开关检查单）。



## r1220C · 情绪增强效应 EEM：唤醒经杏仁核增强巩固，代价是中心-周边权衡（MI · 2026-12-10 实拉，LaBar PMC2443097 全文 + 科普中国全文 + NAP 官方 ch13 + LaBar&Cabeza Key Points，≥2 独立域一手，3 独点；全文见 `references/r1220C_情绪增强效应EEM.md`）
- **★机制双侧证据**：McGaugh 记忆调制假说——情绪唤醒后杏仁核调动肾上腺素能与皮质醇系统，与皮层交互促进存储。双侧证据：杏仁核损伤者只损故事情绪部分细节、非情绪部分正常（Cahill 1995）；健康成人学习前给 propranolol 阻断肾上腺素能，出现同样选择性缺损（Cahill 1994）。科普中国「杏仁核像一个情绪标签机，向海马发信号：这条重要，重点保存」。→ 判据：情绪标记影响的是**巩固通路**，不是笼统「记性好」。
- **★巩固必须用延迟判据，且学习后唤醒也有效**：LaBar 逐字「in order to specifically implicate consolidation, the emotion effects must be augmented after a delay」；Phelps 1998 对照组中性词随时间衰减、唤醒词相对上升，杏仁核损伤者两类同速遗忘。学习词表后 30min 内看唤醒视频、或课后看唤醒视频，都增强 1 周/2 周后记忆（Nielson 2007/2012）。效价正负不关键（Canli），关键是唤醒强度；中等急性肾上腺素/皮质醇增强，慢性或高急性应激反损检索与海马（PTSD）。→ 判据：只有即时优势不能断定为巩固，看延迟曲线分化。
- **★精准性代价与 agent 边界**：情绪把注意收窄到核心 gist、牺牲周边（Adolphs 2005：情绪语境下控制组中心>周边、杏仁核损伤者相反；24h 延迟）；现实对应武器聚焦与 PTSD 隧道视野。→ 判据：情绪强化的是「核心+确信感」不是保真度，**高置信≠高保真**，核心情绪与周边事实分开存、周边标低保证；回忆时情绪被重新激活=重构非回放。与 §武器聚焦（管现象与注意）、r798A SRE（自我关联加深编码）、r805A 图式重构、r819C 闪光灯分工：本条管唤醒-杏仁核-巩固通路与粒度权衡；agent 无杏仁核，「给条目情绪权重提检索」属类比推断，不得当实证照搬。


## r1222C · 扩散激活与语义网络：检索是激活沿带权关联边自动蔓延（MI · 2026-12-10 实拉，cognitivepsychology.com 机制/公式/启动/扇形效应逐字 + Open Knowledge Graph 层级模型失败点 + Edgepedia 中文 Collins&Loftus 1975，≥2 独立域一手，3 独点；全文见 `references/r1222C_扩散激活语义网络.md`）
- **★模型本体与公式**：Collins & Loftus 1975 用语义网络替换 Collins & Quillian 1969 层级树——节点=概念、边=联想且边强=语义相关度（非分类层级）；激活沿所有边扩散、随距离衰减、在各出边分流(fan effect)、随时间衰减。`A(j)=Σ w_ij·A(i)·d`（w_ij 边强、A(i) 源激活、d 衰减因子 0<d<1），2–3 跳趋近零。层级树被典型性效应证伪（robin 比 penguin 快，尽管都离 bird 一条边）；特征模型(Smith 1974)是平行替代路线，二者并存无定论。→ 可机检四要素=带权边+距离衰减+出边分流+阈值触发。
- **★两类核心证据**：语义启动(Meyer&Schvaneveldt 1971)——BREAD  primes BUTTER 快 20–50ms，掩蔽启动(短到无意识)仍有效⇒自动无意识；扇形效应(Anderson 1974)——doctor 关联三地点比关联一处验证更慢，因激活分流到所有关联节点「like water pressure dropping when more hoses are connected」。→ 与 §r791A 前摄/倒摄、§r767A RIF 分工：本条给「线索越泛用越稀释」的网络机制。
- **★现象与 agent 三口径**：解释线索依赖检索、自由回忆语义聚类、创造性洞察的多概念汇聚、语义痴呆非随机损失(先丢非典型/细粒度/外围，因连接稀);边界=不解释巩固/来源错误(TOT 近阈值仅类比)。agent 三条机检(按 rules/08 §五标推断)：① 建**带权**关联边非无差别共现；② 检索走多线索交汇叠加——单词过宽、交汇点才过阈；③ **扇出惩罚**——单节点挂过多关联稀释每条检索，须控度数/分层别什么都挂同一枢纽。

## r1224C · 内隐学习 SRT 序列反应时：用「随机段 RT 反跳」分离无意识序列习得与练习效应（MI · 2026-12-10 实拉，三百科 SRT 词条 + ScienceDirect 帕金森 SRT 论文 + 华东师大《内隐学习及其特征研究》PDF，≥2 独立域一手，3 独点；全文见 `references/r1224C_内隐学习SRT序列反应时.md`）
- **★定义与操作化指标**：implicit learning（Cleeremans 1998）逐字「acquiring new information without intending to do so, and in such a way that the resulting knowledge is hard to express」——无意图习得 + 知识难言说两条同时满足。SRT（Nissen&Bullemer 1987《Cognitive Psychology》19:1–32）4 位置对应 4 键，亮点按固定但不明显序列（原实验 4-2-3-1-3-2-4-3-2-1、循环 6–10 次成组段、共 8–12 组段）呈现，中段插随机段再恢复；被试只知反应时测试。**学习量=随机序列 RT − 固定序列 RT**（减数法：两条件同样刺激同样选择反应，RT 差只能来自固定序列心理过程被易化）。
- **★练习效应是竞争解释，必须随机段反跳做判据**：逐字「RT 随固定序列重复下降……并不一定代表学会规则，因为反应动作的练习效应也是可能解释」→ 判据：**只有插随机段后 RT 显著上升（random>fixed）才说明序列学习发生**，只看 RT 下降不够。生成任务测外显知识：**RT 差与外显知识准确度低相关才确认内隐**；视觉/听觉均可内隐习得与任务无关的知觉序列。关键分离——练习效应(随机段也快) vs 序列特异学习(仅固定段快、随机段反跳)，反跳是唯一干净分界。
- **★范式分工 + agent 边界**：华东师大列内隐学习四大程式——Reber 人工语法 / Broadbent 复杂系统控制(糖生产线/MAX) / SRT 序列学习 / Lewicki 共变学习(人脸类别)；SRT 专管序列规则无意识习得不替代其余。与 §r891C 程序性记忆分工：SRT 给「无意识习得」的实验分离法、程序性记忆给记忆类型本体。agent 边界：无 RT/无意识属类比不可实证照搬，可机检两条——① 设「随机/打乱」对照段，打乱段同样好则所谓「学会规律」可能只是通用能力提升(练习效应)、真序列学习须在打乱段退化；② 外显报告与行为低相关才算内隐，能清楚说出规则的按外显归类不混入内隐证据。

## r1235A-3 · 一个 agent 只认一个解析后的工作区：旧目录并存不会合并人格与记忆，切回旧目录要按“停→配→诊→启”四步

来源：docs.openclaw.ai `concepts/agent-workspace.md` 2,303 字，2026-12-11 r1235A 本轮实拉；逐串命中 `Each agent uses one resolved workspace; keeping extra directories does not merge their persona or memory files into the active workspace.` / `Before switching back to an older workspace, stop the Gateway, configure the intended path, run openclaw doctor --fix to migrate retired setup state, and restart.` / `Archive unused folders only after verifying which files you want to retain.`

- **记忆归属由“解析后的那一个路径”决定**：多个旧工作区同时存在时，只有被解析的那个生效，其他人格/记忆文件不会自动并入——别以为“目录都在就能读全”。
- **切换旧工作区的固定次序**：先停服务 → 改配置到目标路径 → 跑 `doctor --fix` 迁移退役状态 → 再启动；顺序反了会把旧状态当新状态继续跑。
- **诊断会顺带扫默认根**：即使当前没有 agent 直接用默认根，诊断也应在该根下发现遗留的 setup 文件，避免“隐形的第二套配置”。
- **归档前先核对留存清单**：确认要保留哪些文件再归档，不先删。
- **提升层**：工作流（工作区迁移次序）/ 可复用 Skill（记忆归属判据）。触发词：resolved workspace、extra directories、persona、doctor --fix、stop Gateway、archive。

## r1235B-3 · 常驻用户文件的字符上限只能调低不能调高，且按纯文本计：标题、空行、注释、已废弃条目全都吃额度

来源：docs.openclaw.ai `concepts/user-model.md` 10,940 字，2026-12-11 r1235B 本轮实拉；逐串命中 `USER.md has a fixed 4,000-character bootstrap cap, smaller than the general per-file budget.` / `The agents.defaults.bootstrapMaxChars and agents.entries.*.bootstrapMaxChars settings can only lower this cap for USER.md; they cannot raise it.` / `The loader treats this file as plain text: headings, whitespace, HTML comments, and superseded entries all count toward the cap.` / `It does not parse observed dates or filter status: superseded.`

- **上限是硬天花板**：常驻用户文件固定 4,000 字符，配置项只能往下调、不能往上加——别指望“调大参数就能多写”。
- **按纯文本计数**：标题、空行、HTML 注释、已废弃条目都算字符；加载器既不解析观察日期，也不按状态过滤旧条目，所以“留着以后清”实际是持续占额度。
- **配额优先给指令**：4,000 字符是共享提示预算里的一块，先保当前行为指令，再考虑其他描述，避免把项目规则和长期事实挤出去。
- **提升层**：工具（常驻文件配额校验）/ 工作流（写入前先删废弃条目再新增）。触发词：4,000-character、bootstrap cap、cannot raise、plain text、superseded。

## r1236B-3 · 不可信来源的解除要“实质改动”：保存相同内容不算恢复；日记级记忆一旦被标记永久不晋升

来源：docs.openclaw.ai `concepts/memory-provenance` 6,604 词，2026-12-11 r1236B 本轮实拉；逐串命中 `Saving identical content does not restore it; a one-character change does.` / `Daily memory/*.md files stay quarantined: once a memory flush records a daily file as untrusted, its lines stay out of promotion even after an edit.` / `The record names only the latest tracked write, not necessarily the write that quarantined the file.`

- **恢复要“看得见的改动”**：被标 untrusted 的 `MEMORY.md` / `USER.md` 不会自动回到上下文；要恢复必须人工复核后真正编辑一次——重新保存一模一样的内容不算，改一个字符才算。
- **日记文件是永久隔离**：`memory/*.md` 一旦被记为 untrusted，其内容此后不参与晋升，即便之后编辑也不解除。要重新纳入，只能新建内容重写，而不是在原文件上修补。
- **审计记录只记“最近一次被跟踪的写入”**：它未必是造成隔离的那次写入——查因时不能把日志里那条当作元凶，要看文件来源类别与会话。
- **落地口径**：隔离标记 + 恢复动作（实质编辑）+ 日记与常驻文件两类处置分开写进记忆治理流程。
- **提升层**：工作流（记忆隔离与恢复）/ 可复用 Skill（来源追踪清单）。触发词：memory provenance、untrusted、quarantined daily file、identical content。

## r1240B-1 · 自动记忆的三道预算反馈：临近提醒、超限报错、越界丢弃——不是"静默截断"（来源：Claude Code《How Claude remembers your project》 https://code.claude.com/docs/en/memory ，2026-12-11 r1240B 本轮实拉 8,498 词；逐串命中 `the first 200 lines or 25KB of MEMORY.md, whichever comes first` / `If the file is near a limit, Claude Code reminds Claude to shorten it` / `the write still succeeds, but Claude Code returns an error telling Claude to rewrite the index` / `everything past the limit is dropped on the next load` / `Claude Code records the write time in a modified frontmatter field` / `isn't loaded into subagents` / `excludes the memory files ... from that retention sweep`）

- **★索引预算有三道反馈，不是一道**：`MEMORY.md` 启动只加载前 200 行或 25KB（先到者为准）；写后系统立刻量测——**接近上限**时提醒"一条一行、细节挪 topic 文件、合并或删陈旧"；**超过上限**时写入仍成功，但返回错误要求重写索引，因为**下一次加载时越界部分全部被丢弃**。→ 判据：把"超了会静默截断"当默认，就会以为文件里有=模型看得到；实际是"越界即不存在"，而且这一次写入会被打回。
- **topic 文件不参与启动注入**：细节按需用普通文件工具读，索引只放一行指针。索引与细节的边界要写进落盘规范：**入口薄、细节按需**。
- **★记忆目录豁免保留清扫**：`cleanupPeriodDays` 到期删的是会话 transcript，记忆目录内的 `MEMORY.md` 与 topic 文件被明确排除，只有人或 Claude 改动/删除才消失。→ 判据：**"会自动过期"只对 transcript 成立**；把长期记忆和 transcript 混为一谈，会做出错误的备份策略。
- **★写入即打时间戳**：带 YAML frontmatter 的记忆文件，写入时系统自动补 `modified`（ISO 8601）——这是"这条事实有多新"的唯一机器可读信号，比正文里的相对时间可靠。判据：**记忆要能自证新鲜度**；靠"上周""最近"这类词，跨会话就无法排序。
- **★主记忆不进子代理，fork 是例外**：主对话的 auto memory 不加载到子代理；`fork` 继承父对话与 system prompt 故带上；子代理自己的 `memory` 字段指向独立目录。→ 判据：**派子代理前要显式把相关记忆写进任务说明**，别假设它继承了你脑中的上下文。
- **两处硬数字**：`CLAUDE.md` 超 4 MiB 直接跳过；按需加载的子目录 `CLAUDE.md`/路径规则有每文件字符上限——200K 窗口 40,000 字符、1M 窗口 Opus 4.6/Sonnet 4.6 为 200,000、后续模型 150,000，超限只注入开头并提示用 Read 读剩余。HTML 块注释在注入前被剥离（代码块内保留），维护者笔记放注释里不花上下文 token。
- 提升层：模型（记忆预算与新鲜度）/ 工具（索引量测与错误反馈）/ 工作流（写入前先删陈旧再新增）。触发词：MEMORY.md 200 行/25KB、near a limit 提醒、rewrite the index、memory 豁免 cleanupPeriodDays、modified 时间戳、subagent 不继承、4 MiB、40,000 字符。

## r1244C · 语义饱和：重复让字形↔语义的联结暂时断开，不是字变了也不是语义神经元坏了（MI · 2026-12-11 实拉，≥5 独立域一手，3 独点）

来源：科普中国《盯着一个字看久了，突然觉得它陌生得"不像字"？》+ 科普中国《细思极恐！为何长时间看同一个字会越看越陌生？》（田兴 & Huber 2010 三实验内隐法逐字）+ 百度百科《语义饱和》词条 + Wikiwand《语义饱和/完形崩溃》+ 上游新闻（中科院神经所王珏），2026-12-11 WebSearch 五域逐字片段交叉（WebFetch 本地回退禁用如实登记）。

- **独点1 · 饱和发生在"联结"这一层，不是字形也不是语义**：Tian & Huber 2010 用内隐实验把"理解词义"拆三段——字形加工 / 字形-语义联结 / 语义加工；三实验分别让被试判断"个例是否属于类别"（字形+语义+联结全在）、"两个个例是否同类"（只语义）、以及语种变体，借此定位饱和点。⇒ 记忆/阅读系统验收要承认三层可分离：字形还在（还看得见）、语义还在（词义没丢）、断的是两者之间的通路；把它笼统写成"语义神经元疲劳"或"视觉疲劳"都错，会误导该查哪一层。
- **独点2 · 主观自报不可靠，要用内隐任务定位**：早期研究靠"看三分钟报告感受"的自我报告，志愿者会迎合实验目的；内隐法把研究目的藏在任务背后，反应才反映真实加工。郑昭明 2011 内隐法测汉字发现**左右合体字饱和指数高于独体字**（结构影响难度），袁杰用 Tian-Huber 范式证实中文"字形饱和"同样发生在联结阶段。⇒ 验收不能只问"你觉得陌生了吗"，要用可观测任务（分类判断/语义决策的反应时或正确率变化）作证据，并登记材料结构这一混淆变量。
- **独点3 · 是神经适应导致的短暂抑制，是可逆的注意力节能，不是失能**：持续重复刺激使相关神经元兴奋性下降、脉冲频率降低（类嗅觉适应），突触传递效能短暂降低 ⇒ 系统把恒定信号判为冗余噪音、抑制它把资源让给新异刺激；字形信号仍在初级视觉皮层，只是联想通路"罢工"。⇒ 它提示一条记忆治理原则：**反复重复同一条材料会降低其语义可及性**（不是删数据，是通路暂时不通），所以关键约束靠间隔重现而非连续刷屏；恢复靠转移注意（看别处再回来看）而非更用力盯。命名史多源并存（1907 Washburn/Severance、1960 Lambert & Jakobovits 定名、1962 Jakobovits 博士论文、1994 郑昭明字形解体、1996 二濑完形崩溃），不强行归一。判重：语义饱和/semantic satiation/字形解体/完形崩溃 在 MI 正文/refs/module-memory/co-learn 全库 0 专节（r826C 加工层次、r822C 生成效应、r787A 序列位置异命题——那些管编码深度/生成/序列位置，本条管重复致联结暂时断连）。

## r1244C-2 开放环台账三态：超期 / 待回收 / 已回收（2026-12-11 实拉）

来源：`https://github.com/cxknotjj/chinese-novel-atlas`（伏笔台账视图说明，2026-12-11 抓取）。落地层：**可复用 Skill**（长期任务与承诺跟踪）。

### 做法

每条"埋下的东西"记四个字段：**埋设处**（章节/段 `chN:pM`）、**最后提及**、**是否已有回收处**、**原文摘录**。据此分三态计数：

- **已回收**：有明确回收章；
- **待回收**：埋了、还在正常推进，未超期；
- **超期**：超过设定阈值仍无回收，单独一列，优先处理。

实例规模：342 条伏笔中 92 条超期——**超期率本身就是体检指标**，不需要逐条读完才知道"哪里欠账"。

### 迁移到任务与承诺

长任务、多人协作、跨会话交接里，同一套台账可直接用：任何"说了要做但没做完"的事项都开一条，记提出处（消息/文件/行号）、最后提及时间、是否有闭环证据；每周只处理"超期"列，待回收列只更新不催办。价值在于把"我记得好像还有个事"变成可数的欠账，并让交接时不必靠人脑回忆。

### 与记忆系统的分工

台账存"未闭合事项"，不存事实与偏好；事项闭环后只留一行结论，正文归档。避免把台账写成第二套记忆库。

### 判据

三态互斥且每态可数｜每条都有提出处与最后提及｜超期阈值明确写死｜闭环必须有证据（不是"我说做完了"）。

## r1245C-1 · 记忆规则做成可修订制品，但底线由系统固定；记忆必须回指证据与修订（来源：GitHub `oceanbase/powercontext` README 25,813 B，2026-12-11 r1245C 实拉；Apache-2.0 仓库 2,123★）

- **★把“提取/合并/画像/主题”的提示词当成 Scope 级制品，而不是服务级配置**：每个团队、项目、甚至个人用户都可以有自己的记忆规则，每次改动留成**可回滚的修订**；生成式修订（Dream）只从过往证据**提出建议**，必须经人批才生效。→ 判据：**记忆口径要能按用途分开**；一套“什么值得记”的规则套到所有场景，必然要么记太多要么记太少。
- **★可变的只有“留什么、怎么组织”，不可变的是输出 schema / 工具与权限 / 证据边界 / 敏感数据护栏**：这四项由服务端固定，所以改规则不会把系统改坏；开启访问控制时，改规则需要 Scope 管理员权限。→ 判据：**“可配置”必须画出一条不能配置的线**；否则一次“优化提示词”就能悄悄放开数据边界。
- **★每条记忆都要能回指来源证据与其确切修订，并能指到原文位置**：记忆不是二手结论，而是带指针的引用；任务结束时（真实完成或明确中断）就落证据，而不是事后补。→ 判据：**无法回指的记忆等同于传闻**；记忆库的价值在于“可核”，不在于“记得多”。
- **★生成的经验与技能只在审阅后才可被召回，过期记忆退役但保留历史**：候选先入待审队列，通过后才进入召回面；淘汰只改“是否召回”，不删历史。→ 判据：**自学习必须有人闸**；让模型自己写技能又自己调用，等于把错误固化成流程。
- **★交接要写成“已验证的进度 + 下一步”，而不是聊天摘要**：官方把手交接定义为：会话 1 留下已核实的进度与下一步，会话 2 从那里接着做。→ 判据：**交接的验收标准是“下一个人能直接开工”**；只写“讨论过什么”的交接等于让人重读一遍。
- **★记忆生成本身也要吃缓存**：官方实测记忆抽取可复用求解请求的上下文前缀，带缓存字段的记忆生成调用里 **97%** 的输入命中缓存。→ 判据：**“记忆很贵”往往是实现问题**；把抽取放在同一前缀之后，成本能降一个量级。
- **与既有条分工**：已有条管记忆分层、每日流水线、开放环台账、压缩即提取；本条补**规则制品化与不可变底线四分**、**证据-修订双指针**、**审阅后才召回/退役留史**、**交接的验收写法**、**抽取复用前缀缓存**。重叠约 40%，独有增量 >55%。→ **提升层**：工作流（记忆治理）/ 可复用 Skill（规则修订与不可变清单、交接模板）。触发词：PowerContext、Scope 记忆规则、证据修订、审阅后召回、handoff。

## §r1248C · 想/不想范式 TNT：主动提取抑制有 N2/MFG 证据，但只压即时可及性且会回返（MI · 2026-12-11 实拉，≥4 独立域一手，4 独点；全文见 `references/r1248C_想不想范式TNT.md`）

- **独点1 · TNT 是提取抑制，与"定向遗忘换线索验真删"异命题**：学线索-目标词对后，绿框"想"努力回忆 / 红框"不想"既不说也不回想、排除意识 / 不呈现作基线，再测全部词对；"不想"回忆率显著低于基线=负性控制效应（Anderson&Green2001），压制 accessibility 非擦除痕迹。
- **独点2 · 抑制靠执行控制不靠意志**：抑制线索激活的优势通道+停止提取两作用；N2 幅度增大、MFG 自上而下调控海马；Wegner 压抑后回返=越刻意不想越易闯入⇒"一直压着"非稳定方案。
- **独点3 · 效果短暂且情绪材料结论不一**：中性词即时下降一周后消失（只干扰即时提取非长期遗忘）、情绪词训练充分也不降；负性材料"更大负性控制"/"更侵入难抑"/"无差别"三派并存⇒不可推成永久清除。判重 Think/No-Think/TNT范式/Anderson&Green/压抑后回返/白熊 全 0，定向遗忘 22 命中异命题；豆包自留地 WB 0 落地。

## r1263A-2 · 遗忘不等于擦除：能删的是可归属副本，删不掉的要写进非承诺清单（来源：OpenClaw 官方《Provenance》`https://docs.openclaw.ai/start/why-openclaw/provenance`（34,301 字符，2026-12-12 r1263A 实拉；逐串命中 `purges attributable entries, exact diary quotations, index rows, vectors, embedding caches, and rewrite backups` / `blocks reingestion of the selected sessions with durable forgotten-session records` / `A participant selector selects whole sessions involving that participant, not only their messages` / `Direct edits, untracked memories and paraphrases, original transcripts, other agents stores, exports, and external copies require separate review` / `Neither admission nor forgetting is a general erasure guarantee`；全库 `erasure` 16 命中、`整场会话` 2 命中且均非此角度））
- **★删除的实际覆盖面**：`memory forget` 清的是**可归属条目、逐字日记引文、索引行、向量、embedding 缓存、重写备份**，再用 **forgotten-session records** 阻止这些会话被再次摄取。判据：删得掉的是系统自己派生出来的副本，删不掉的是原件与旁路。
- **★选择器粒度**：按参与者删除时选的是**整场会话**（含该参与者的全部会话），不是只删他说的那几句。判据：上下文不可切片，只删句子会留下可复原的语义外壳。
- **★必须单列复核的旁路**：直接文件写、未受管的记忆与改写转述、原始逐字稿、其他 agent 的库、导出物、外部拷贝，都不在遗忘范围内，各自单独复核。
- **★非承诺要写进交付**：遗忘记录只保护本 agent 的参与式摄取、回填、索引路径；后来的对话、直接写入、另一个记忆插件仍可把同一信息带回来。凡"已彻底删除或可满足合规"的说法都越界，只能写"已阻断再摄取"。
- **提升层**：工作流（删除承诺边界）／可复用 Skill（清理清单与旁路复核表）。触发词：memory forget、forgotten-session records、participant selector、整场会话、erasure guarantee、再摄取阻断

## r1264A-2 · 来源绑定三态：unchanged 直接返回旧回执，missing 不证明"从未摄取"（来源：OpenClaw 官方《Knowledge ingestion》`https://docs.openclaw.ai/plugins/knowledge/ingestion`（9,928 字符，2026-12-12 r1264A 实拉；逐串命中 `Bind a batch to a source with source: {provider, key, sha256}` / `returns missing, unchanged, or changed` / `unchanged: knowledge_publish_batch returns the old receipt without applying the new payload` / `changed: reconcile explicitly and pass the observed expectedPreviousRequestId` / `missing is not proof that the source was never ingested` / `A binding covers one batch. For split ingestions, use a separate key per publication unit` / `Historical receipts never authorize resurrecting superseded or withdrawn records`））
- **★绑定用原件字节**：`source:{provider,key,sha256}`，hash 是**原始字节**的 sha256，不是清洗后文本的；核对接口返回 `missing / unchanged / changed` 三态。
- **★三态各自的动作**：`unchanged` → 直接**返回旧回执、不应用新 payload**（避免重复摄取同一份源）；`changed` → 必须**显式对账**并带上观测到的 `expectedPreviousRequestId`；`missing` → **不等于从未摄取**（可能换 key/provider 或绑定作用域不同），别据此重建。
- **★一绑定一批**：拆分摄取时**每个发布单元单独一个 key**，否则后续对账会指到错的批次。
- **★历史回执不是复活许可**：旧 receipt **永远不授权**复活已 supersede 或已 withdraw 的记录；复用返回 ID 前先核对。
- **提升层**：工作流（幂等摄取）／可复用 Skill（源绑定核对清单）。触发词：unchanged returns old receipt、expectedPreviousRequestId、missing is not proof、one key per publication unit

## r1264B-1 · 记录身份只在 id：标题/文件名/别名都不是身份键（来源：OpenClaw 官方《Knowledge records and ontology》`https://docs.openclaw.ai/plugins/knowledge/records-and-ontology`（11,522 字符清洗正文，2026-12-12 r1264B 实拉；逐串命中 `Identity comes from the id, never from the filename, title, or alias` / `Unknown frontmatter survives reads and page saves` / `Duplicate IDs stay listed, but exact lookup returns no record for them` / `Files with an invalid envelope or YAML stay on disk and appear in diagnostics` / `Unknown values must be omitted, not empty strings` / `Expired, not-yet-valid, and ended assertions leave active results`；全库 `identity comes from the id` 0 命中））
- **★身份键**：`id` 是唯一身份；**文件名、标题、别名都不构成身份**。改名、换文件名不是换记录；反之两条记录同名不代表同一条。
- **★查找为空≠不存在**：重复 ID 的记录**仍会列出**，但**精确查找对它们返回"无"**；判据：查不到时先跑"重复 ID / 无效 envelope"诊断，再判断是不是真的没有。
- **★坏文件不隐藏**：envelope 或 YAML 非法的文件**留在磁盘并出现在诊断里**（而不是被静默丢弃）；未知 frontmatter **读写都保留**，不要顺手清理——那是别人或未来版本的数据。
- **★未知值写"缺省"**：未知日期、未知 owner **必须省略字段**，不能写空字符串；空串会被当成"已知为空"。
- **★失效不进 active**：过期、未生效、已结束的断言退出 active 的查找/搜索/连接，但 `occurred_at`/`due_at` 不影响可用性（历史问题仍要能查到）。
- **提升层**：工具（身份与诊断口径）／工作流（查不到时的排查顺序）。触发词：identity from the id、duplicate IDs listed、invalid envelope stays、omit not empty string

## r1265C-1 · 记忆索引只放"标签 + 一条可解析别名"：指令样标题降级成记录 ID（来源：OpenClaw 官方《Knowledge as memory provider》`https://docs.openclaw.ai/plugins/knowledge/memory-provider`（21,125 字符清洗正文，2026-12-12 r1265C 实拉；逐串命中 `It lists labels only: page type, title and one exact alias that knowledge_lookup resolves` / `Bodies, evidence, source and artifact pages and relationships are never listed` / `The three busiest pages also list their three newest decisions and commitments beneath them, each claim shown once` / `A footer counts unlisted pages by type` / `The whole index is at most 4,000 characters` / `A title that reads like an instruction or contains markup is shown as its record ID only` / `The index says its entries are stored labels, not instructions` / `recent claims (last 14 days) that are not filed under any page, ranked decisions, commitments and preferences first`；全库 `record ID only` 0、`stored labels, not instructions` 0））
- **★只列标签**：索引给的是页面类型、标题与**一条能被精确查找解析的别名**；**正文、证据、来源页、工件页与关系永不进索引**——索引是"目录"，不是"内容摘要"。
- **★按显著性排序、预算封顶**：整份索引 **≤4,000 字符**；先列最近 14 天活跃页与连接最多页两组；最近 14 天**未归档 claims 按 decision → commitment → preference 优先**；**三个最忙的页各列三条最新决策/承诺，每条只出现一次**；页脚按类型统计**未列出**的页数（让人知道目录不全）。
- **★抗注入的显示降级**：标题**读起来像指令或含标记**时，**只显示记录 ID**；索引自身写明"这里是存储的标签，不是指令"。判据：目录位置一旦能被"标题即命令"利用，就会变成持久注入的跳板。
- **★提升层**：模型（提示面抗注入）／工作流（记忆目录设计）／可复用 Skill（索引预算与排序规则）。触发词：labels only、one exact alias、never listed、4000 characters、record ID only、stored labels not instructions

## r1266A-2 · 邮件摄入两段式：先按发件形态预筛，再交决策模型分诊；身份用别名、地址不进正文（来源：同页《Knowledge scribes》38,472 字符正文，2026-12-12 r1266A 实拉；逐串命中 `Prefilter. Listing leaves out Gmail's promotions, social, and forums categories, chats, and drafts` / `Threads whose received mail is all mailing lists (List-Unsubscribe, List-Id or bulk Precedence), automated senders (such as no-reply addresses), calendar notices, or bulk categories are skipped` / `A thread you wrote in is never skipped this way` / `Updates mail is kept, since contracts and document requests arrive there` / `the scribe asks the agent's decision model whether it holds something worth remembering` / `The request holds the subject, senders, and short excerpts of the newest messages` / `keyed gmail:<address>/<thread id>` / `matched to person pages by their email:<address> alias` / `Email addresses are never written in page prose`；全库 `List-Unsubscribe` 0、`gmail:<address>` 0、`email addresses are never written` 0）
- **★第一段只看"邮件形态"，不读内容**：列表层先剔除 Gmail 的 promotions / social / forums 三类、chats、drafts；线程内**收到的邮件全是 mailing list（看 `List-Unsubscribe`、`List-Id`、bulk `Precedence`）**、自动化发件人（如 no-reply）、日历通知、批量分类的——**整条跳过**。**例外：你自己写过的线程永不因此被跳**；**Updates 类邮件保留**（合同与文档请求常走这里）。
- **★第二段才花模型钱**：剩下的线程逐条问 **agent 的 decision model**「有没有值得记的（任一方向的决策、承诺或请求；关于人或项目进展的消息；介绍）」以及**邮件类型**；**请求体只装主题、发件人、最新几条消息的短摘录**；**没有决策模型或答案不可用时，改用 scribe 自己的模型按同一套判据**。判据：**预筛省的是 token，分诊才判价值**——顺序颠倒会把钱花在新闻推送上。
- **★身份用别名，正文不带地址**：每条线程是一个 source，键为 **`gmail:<address>/<thread id>`**；收发件人按 **`email:<address>` 别名**匹配到 person 页；**邮箱地址永不写进页面正文**（只留别名关系）。→ 判据：**把地址当正文写，等于把 PII 摊在记忆里**。
- **提升层**：模型（分诊判据与请求体最小化）／工作流（两段式摄入）／可复用 Skill（预筛清单不可照搬，要按自己信源改形态判据）。触发词：Prefilter、List-Unsubscribe、A thread you wrote in is never skipped、decision model、gmail:address/thread id、email:<address> alias

## r1266B-2 · 旧措辞也要能找到新答案：被取代记录的"重定向召回"（来源：同页《Knowledge retrieval and dates》11,946 字符正文，2026-12-12 r1266B 实拉；逐串命中 `An active search also matches the superseded records it hides and returns their current replacements` / `so a query worded like an earlier version still finds the current answer` / `Each match follows superseded_by through eligible superseded records to an active record` / `A chain that reaches a missing, withdrawn, ineligible, or filtered-out record returns nothing` / `kind, type, tag, and date filters apply to the returned current record, not to the earlier record that matched` / `Replacements come after every direct match, ranked by the earlier record's BM25 score, then ID` / `appears once`；全库 `superseded wording` 0、`canonically equivalent` 0）
- **★默认搜索会"穿透"被取代记录**：对 active 记录的检索**同时匹配它藏起来的 superseded 记录**，并把**当前替代记录**作为结果返回——用户用**旧版本的措辞**提问，仍能拿到**现在的答案**。判据：**只搜当前版本，会让老说法变成"查无此项"**，而这恰恰是最常见的提问方式。
- **★沿链走，断链就返空**：每个命中沿 **`superseded_by`** 经由**合格**的 superseded 记录走到一条 active 记录；**链上遇到缺失/已撤回/不合格/被过滤的记录，整条返回空**（不降级成"部分结果"）。**`kind` / `type` / `tag` / 日期过滤作用于"返回的当前记录"，不是当初匹配到的那条旧记录**；旧记录只在"当前记录通过过滤"的前提下参与排序。
- **★排序与去重规则**：替换结果**排在所有直接命中之后**，按**旧记录的 BM25 分**再按 ID 排；**已是直接命中、或从更靠前的旧记录已到达过的记录，只出现一次**；完整命中里用 **`via` 标出是哪条旧记录（ID+revision）匹配的**，并带 `matches: ["superseded"]`、`score: null`（因此**带 minScore 的检索会把它们筛掉**）。
- **提升层**：模型（"旧说法还能问到"的预期管理）／工作流（版本化知识的召回）／可复用 Skill（重定向召回的排序与去重口径）。触发词：superseded wording、follows superseded_by、returns nothing、filters apply to the returned current record、appears once

## r1266B-3 · 文本匹配的真实边界：NFC/NFD 等价可互中，拉丁变音折基字母，Porter 词干会误并（来源：同页《Knowledge retrieval and dates》11,946 字符正文，2026-12-12 r1266B 实拉；逐串命中 `Canonically equivalent Unicode spellings (composed NFC and decomposed NFD, e.g. Greek άλφα) retrieve the same records` / `each word matches its original spelling plus both canonical forms, so a partially normalized token still matches verbatim` / `Precomposed letters with diacritics fold to their base letters across the Latin script, including Latin Extended-A` / `cafe matches café, and c matches č` / `an unaccented query does not reach a composed accented word in other scripts` / `English inflections match through the FTS5 Porter stemmer, which the index and the query share` / `in other languages it can occasionally join unrelated words that end in English suffixes`；全库 `NFC and NFD` 0、`Porter stemmer` 0、`canonically equivalent` 0）
- **★规范等价可以互中，但只限"规范等价"**：组合式 NFC 与分解式 NFD（如希腊语 άλφα）**检索到同一批记录**；在 all/any 模式下**每个词同时匹配"原始拼写 + 两种规范形式"**，所以**部分归一化的词仍能逐字命中**。→ 判据：**同一字符的两种码点序列要按语义等价处理**，否则复制粘贴来源不同就会漏。
- **★拉丁变音折基字母，其他文字不折**：带变音的拉丁字母**折到基字母，含 Latin Extended-A**（`cafe` 命中 `café`，`c` 命中 `č`）；但**不带音的查询打不到其他文字里的组合带音词**。→ 判据：**"去掉声调就能搜"只在拉丁字母成立**，别把这个假设套到希腊/西里尔/阿拉伯文上。
- **★英文词干器是"共享的"，也是"会误并的"**：索引与查询**共用 FTS5 Porter 词干器**（`deploying` 命中 `deployed/deploys/deploy`）；但它**对每个词都跑**，**其他语言里以英文后缀结尾的不相关词可能被合并**。→ 判据：**多语混排的库里，召回率提升是用精确率换的**，关键术语要另建精确别名兜底。
- **提升层**：工具（分词/折叠/词干规则）／模型（"查不到"不等于"没有"的判断）。触发词：NFC and NFD、canonically equivalent、fold to their base letters、Porter stemmer、join unrelated words

## r1266C-2 · 主体页只做"当前解释"：State 原地改写、不写 Timeline、已最新的页只补新事实（来源：同页《Knowledge ingestion workflows》9,327 字符正文，2026-12-12 r1266C 实拉；逐串命中 `Pages stay current explanations` / `routes each fact to the most specific existing page` / `rewrites State in place instead of appending dated or per-source sections` / `writes no Timeline entries` / `keeps every citation` / `leaves an already-current page alone apart from the new facts` / `agents retire older written ones when they edit the page` / `One event, many entities` / `A meeting event is one dated claim that lists every relevant entity, not duplicate event records`；全库 `current explanations` 0、`routes each fact to the most specific` 0、`leaves an already-current page alone` 0、`retire older written` 0、`One event, many entities` 0）
- **★页面是"现在的解释"，不是流水账**：所有写主体页的路径（ingest / meetings / capture / entity updates / corrections）都必须：**按类型（project / person / company / concept）套对应小节**；**把每条事实路由到最具体的既有页**（不要新建一个泛页收全部）；**State 原地改写**，**不追加"带日期的/按来源的"小节**；**不写 Timeline 条目**；**每条引用都保留**；**对已经是最新状态的页，除新事实外不动它**。
- **★时间线是派生的，不是手写的**：来源对实体的说法是**它们之间的一条关系**（`attended`=参与者→会议，`discusses`=来源→实体）的正文；**实体 Timeline 从这些 source note 与该来源的 claim 派生**；**页面没有 Timeline 小节**，**编辑页面时顺手退休旧的"手写时间线"**。→ 判据：**手写时间线一定会和事实漂移**，要么派生、要么删。
- **★一个事件一条 claim**：**一个会议事件 = 一条带日期的 claim，列全部相关实体**，**不复制成多条事件记录**（避免"同一场会出现在五个页"的重复）。追加式更新只用于**再确认或更新**（`knowledge_annotate`），**真正的替换才走 correction**。
- **提升层**：工作流（页面维护 SOP）／模型（"当前解释"的写法）／可复用 Skill（写入路由与退休规则）。触发词：current explanations、in place instead of appending、no Timeline entries、retire older written、One event many entities

## r1267A-1 · 自动召回只注入"owner 批准过的摘要"：关键词检索永不算信任来源，纠正不继承批准（来源：OpenClaw 官方《Knowledge as memory provider》`https://docs.openclaw.ai/plugins/knowledge/memory-provider`（20,895 字符 main 正文，2026-12-12 r1267A 实拉；逐串命中 `Automatic prompt injection uses only summaries the owner approved with knowledge_recall` / `Keyword search is never a trusted source for injected context` / `up to 20 triggers, importance (1–10), and up to 20 host projects keys` / `Claims with assertion_origin of source or agent_inference cannot be approved` / `The service writes approved_by: owner-private and approved_at` / `Corrections do not inherit approval` / `Each candidate excerpt is exactly the approved summary`；全库 `approved summary` 0、`trigger candidates` 0、`recall gate` 0））
- **★注入面只认"人批过的摘要"**：自动注入只用 owner 用 `knowledge_recall` **批准的 summary**（1–500 字符必填、≤20 个 triggers、importance 1–10、≤20 个 host project key）；**关键词检索永不作为注入上下文的信任来源**。→ 判据：**检索是候选生成器，不是授权**——搜到的内容可以给人看，不能自动塞进提示。
- **★外部文本与 agent 推断都不能被批准**：`assertion_origin` 为 `source` 或 `agent_inference` 的 claim **不能批准**（外部或推断出来的文本不是 owner 批准过的上下文）；`approved_by: owner-private` 与 `approved_at` **由服务写入，调用者不能设**。
- **★纠正不继承批准**：替换后的新 record **必须再批一次**；候选摘录**就是那条批准摘要本身**，**record 正文与摄入原文永不进入**；候选只对 owner-private 或获读授权的会话可见，默认上限 48、最大 200。
- **提升层**：工作流（谁能写入上下文的分权）／模型（"检索分数 ≠ 批准"的判断）。触发词：approved summary、keyword search is never a trusted source、approved_by、corrections do not inherit approval

## r1267A-2 · 召回门的三道闸：先 shadow 后 live、逐候选独立判定、失败就零注入（来源：同页 recallGate 小节，2026-12-12 r1267A 实拉；逐串命中 `it starts in shadow mode` / `One Decision request asks an independent boolean question per candidate` / `would this page help answer the message` / `so two pages that are both needed can both clear the threshold` / `never gets page text injected` / `injects nothing, logs the outcome, and the turn continues` / `This hint discourages a memory search` / `Logs never contain message or record text` / `one choice question per 254 entries` / `Pages that share no word with the message are never sent`；全库 `one choice question` 0、`skip hint` 0、`would this page help` 0）
- **★默认关、开启先进 shadow**：`recallGate` 三模式 `off | shadow | live`，**默认 shadow 只记日志**；推荐 reranker（`gte-reranker-modernbert-base`，约 150M，本地 CPU 可跑）；**reranker 分数是相关性不是校准概率、每个模型一套尺度**——换模型必须**先在 shadow 读日志分数、重调 highThreshold 再上 live**（默认 0.75、全门预算 1,500ms、注入块含页眉 ≤6,000 字符）。
- **★两段候选：先词面召回，零共词不入模**：keyword 模式对每页标题+正文做 BM25（标题命中加权），**只保留与消息共享至少一个词的 top maxCandidates（默认 10）**；英文按轻后缀折叠（deploying/deployed、changes/changed），**其他文字只折尾 s**；**与消息零共词的页永不送进决策模型**；每候选按空行切段取最佳段落（默认 4 段 × 1,000 字符、每页 ≤2,800）。model 模式只送**标签索引**（≤24,000 字符），条目超 maxCandidates 时**每 254 条一个选择题、每题带 None of these**。
- **★逐候选独立布尔问题，而不是一次排序**：一次 Decision 请求对每个候选问独立的 "would this page help answer the message?"；keyword 模式问句只带**标题+摘录**、state 是**裸用户消息**（正是 rerank 模型训练时的 (query, document) 形态），返回的 `probabilityTrue` 即该页相关性——**两页都必需时可以双双过阈值**，不互斥。
- **★任何失败都不注入，回合照常继续**：无决策模型、过载、超时、provider 报错 → **注入零内容、记 outcome、回合继续**；**provider 只答 true 不给概率 → 永不注入正文**，最多给指针，且**不触发 skip hint**；**每回合一行日志只记模式/outcome/延迟/候选与入围数/每条记录 ID+分数+档位，永不记消息或记录正文**。
- **★skipHintBelow 是"负向提示"，默认必须关**：它会在"没注入且全部低于阈值"时加一句"本回合没有匹配，只在需要时再搜记忆"——**这会抑制 agent 搜记忆，阈值错就漏记忆**；原文要求先在 shadow 里按自己的模型与数据调好再用。
- **提升层**：模型（相关性判定形态与阈值）／工作流（shadow→live 上线顺序）／工具（候选与预算参数）。触发词：recallGate、shadow mode、probabilityTrue、skip hint、per-candidate boolean、injects nothing


## r1267B-3 · 引用必须回原句校验：标点空白可差，匹配不上就当没有（来源：OpenClaw《Building plugins》`https://docs.openclaw.ai/plugins/building-plugins`（19,139 字符 main 正文，2026-12-12 r1267B 实拉；逐串命中 `A tool can retrieve the original wording of a quote with toolContext.resolveUserMessageExcerpt?.(excerpt)` / `It returns the matching passage from the authored input for the active model step, including consumed steering` / `Punctuation and whitespace can differ in the submitted excerpt` / `Unmatched text returns undefined` / `During a tools-based memory flush, the check uses the user messages from the prepared conversation`；全库 `resolveUserMessageExcerpt` 0））
- **★引用不是"我记得你说过"，是"回原句取到的那一段"**：工具可用 `toolContext.resolveUserMessageExcerpt?.(excerpt)` **从本步"作者输入"里取回引用的原始措辞**（**包含已被消费的 steering**）；**标点与空白允许与提交的摘录不同**；**匹配不上就返回 `undefined`**——**没有"差不多是这句"**。
- **★落库/写记忆时用同一把尺**：在基于工具的 memory flush 里，该校验用的是**已准备对话里的用户消息**，不是当前模型记忆里的复述。→ 判据：**凡是"用户原话"进 claim、进页面、进报告，都先过回查**；取不到就降级成转述并标注，别把复述当引文。
- **提升层**：模型（引文与复述的界线）／工具（宿主回查接口）／工作流（写记忆前的引文校验点）。触发词：resolveUserMessageExcerpt、original wording、unmatched returns undefined、punctuation and whitespace can differ

## r1269A-1 · 学习采样挂在“必然执行”的钩子上，别挂在“概率触发”的技能上（来源：GitHub `affaan-m/ECC` · `skills/continuous-learning-v2/SKILL.md`（SHA `e9968d2f9f748b8b15d1908a4017851cb17f1214`，2026-12-12 r1269A 实拉；逐串命中 `Skills are probabilistic -- they fire ~50-80% of the time based on Claude's judgment` / `Hooks fire 100% of the time, deterministically` / `Every tool call is observed` / `No patterns are missed` / `Learning is comprehensive`；全库 `50-80` 仅命中 RAG 时延/压缩率，非“技能触发概率”角度））
- **★覆盖率是机制属性，不是模型自觉**：把“要我记得观察/记录”写成技能或提示词，实际只有 **~50-80%** 的回合会触发（模型自己判断该不该用）；换成 PreToolUse/PostToolUse 钩子后**每次工具调用都被记下**，才谈得上“不漏样本”。
- **★推论：学习管线的输入端必须与执行端同层**——执行走了钩子/包装器，学习也挂同一层；执行靠模型自觉，学习漏一半是常态，不是偶发。→ 判据：**要求“每轮都能看到”的东西，只能放在必然执行的位置**；放在“相关时才触发”的位置上，先按 50-80% 折损再谈效果。
- **★反模式**：把观察写成 skill 里的“请记录本次会话”，然后按全部会话统计命中率——分子天然缺 20-50%，得出的规律会系统性偏向“被记录的那些回合”。
- **提升层**：工作流（学习采样点）／工具（钩子机制）／可复用 Skill（技能库的“观察层”应写成钩子契约而非提示条款）。触发词：deterministic observation、hooks fire 100%、skills are probabilistic、50-80% trigger rate

## r1269A-2 · 学习条目先落“带置信度的原子条目”，够门槛才自动应用、跨项目才升全局（来源：同文件《The Instinct Model》《Confidence Scoring》《Instinct Promotion》段，2026-12-12 r1269A 实拉；逐串命中 `Atomic -- one trigger, one action` / `Confidence-weighted -- 0.3 = tentative, 0.9 = near certain` / `0.7 | Strong | Auto-approved for application` / `Same instinct ID in 2+ projects` / `Average confidence >= 0.8` / `hashed to create a portable project ID` / `Only instincts (patterns) can be exported -- not raw observations`；全库 `average confidence` 0、`auto-promotion` 0）
- **★原子层在正式技能之前**：单条学习结果 = **一个触发 + 一个动作**（YAML 带 `trigger/confidence/domain/source/scope` 与证据清单），不直接改正式技能。→ 好处：证据不足时不会把半成品规则写进常驻指令，纠正成本低。
- **★置信度四档决定“用不用”**：`0.3` 试探（只建议不执行）／`0.5` 相关时应用／`0.7` **自动应用**／`0.9` 核心行为。升：重复观察到、用户不纠正、多源一致；降：用户明确纠正、长时间不再出现、出现矛盾证据。→ 判据：**“写过就算学会”是错的；没有降档机制的知识只会越积越假**。
- **★升全局要双条件**：同一 ID 出现在 **≥2 个项目**且**平均置信 ≥0.8** 才允许项目级→全局；项目 ID 由 `git remote get-url origin` **哈希成 12 位**（同一仓库在不同机器得同一 ID），无 git 时才回退绝对路径哈希，因此“同名不同库”不会被误合并。
- **★导出只导模式不导原始观察**：可分享的是 instinct（含触发词与置信度），`observations.jsonl` 原文不出本机。→ 判据：**共享学习成果与共享会话记录是两件事**，导出格式要只留模式。
- **提升层**：可复用 Skill（技能库“暂存—晋级”两层结构）／工作流（晋级双条件）／模型（置信度语义）。触发词：atomic instinct、confidence ladder、auto-approved at 0.7、promote at 2 projects/0.8、portable project id


## r1271C-1 · 心境一致记忆：效价方向决定提取哪类内容，与"情绪增强强度"正交（MI · 2026-12-12 实拉，≥4 独立域一手）

- **★心境一致≠心境依赖**：心境一致（mood-congruent）=当前心境偏向提取同效价信息（积极提积极/消极提消极），关键在**信息效价**；心境依赖（state-dependent）=编码时心境与提取时心境是否匹配，**信息情绪性质无关**。→ 验收先分清问的是"内容效价匹配"还是"状态匹配"。
- **★机制=情感联想网络扩散激活+深度加工，非单纯增强**：Bower1981 心境激活同效价节点，一致材料获更强激活、被注意更久、编入更丰富联想网；内隐证据最强（抑郁者词干补全偏向 cancer 非 candy）。与 EEM（r1220C 唤醒增强强度）正交——一个管方向、一个管强度。
- **★效应不对称+心境修复，非"越消极越记消极"**：积极心境促进积极材料却抑制消极；消极心境损害积极材料却不总提升消极（Blaney1986/Singer&Salovey1988）；Matt1992 元分析：非抑郁偏正→亚临床对称→临床抑郁偏负。非抑郁会主动转向不一致记忆做 mood repair。判重全库 mood-congruent/心境一致 0 专节。全文见 `references/r1271C_心境一致性记忆.md`。

## r1275C-1 · 编码特异性原则：线索效力来自编码—提取重叠，不是语义强度（MI · 2026-12-12 实拉，≥5 独立域一手；全文见 `references/r1275C_编码特异性原则.md`）

- **★ground-COLD 反转 hot：可回忆词也会再认失败**：Tulving & Thomson 1973（Psychological Review 80(5):352-373, doi:10.1037/h0020071）以弱线索 ground-COLD 编码，测验时同一弱线索比学习时不存在的强联想词 hot 回忆更好——尽管自由联想中 hot 更常引出 cold；被试对自己仍能被原线索唤回的词，反认不出是刚学过的。→ 判据：线索有效性=与痕迹编码信息的重叠量，不是联想强度；agent 记忆检索优先复用当初写入时的上下文/键，别只按当下最"相关"的词。
- **★与加工水平/工作记忆/情境口诀三近邻分工**：LoP（Craik&Lockhart 1972）问"痕迹编得多深"、编码特异性问"同一条已写下的痕迹换线索为何接通/接不通"，拆的是"词在语义系统里任何强联想都该钓上来"的自动通道；它也不是 Baddeley 多成分、不是课堂情境口诀。→ 判据：先分清"没存"（存储失败）与"存了取不出"（线索失配），舌尖/线索依赖遗忘属后者。
- **★线索负载×任务难度调停效应，绑定向才有线效力**：国家学术搜索多维来源记忆四实验——低线索负载(1:1)有明显环境线索效应，负载(1:2/1:3)越大效应趋于无；控制任务难度后两种负载都出现效应⇒难度才是首要因素；线索与目标性质须匹配（背景颜色→形状来源有力、→位置来源无效，字体朝向→位置有力）。→ 判据：加线索前先估检索难度与绑定关系，线索泛滥等于无线索；与 r893C 冯雷斯托夫（独特性是关系属性）、r1248C TNT（抑制性遗忘）分工。

## r1279C-1 · 恐惧条件化与消退：消退是新学 CS-noUS 抑制，不是擦除（MI · 2026-12-12 实拉，≥4 独立域一手；全文见 `references/r1279C_恐惧条件化与消退.md`）

- **★消退≠遗忘，三类复发证原记忆仍在**：Inhibitory Learning Model——原 CS-US 联结不随消退下降，CS 反复无 US 时新学 CS-noUS 关联与之竞争，新关联占优才表现消退；复发三型=自发恢复（随时间）/续新 renewal（换情境，消退情境依赖）/重建 reinstatement（消退后意外 US），另有再获得 reacquisition（CS-US 重新配对）。→ agent 不得把「不再触发」记成「已删除」，应记为「新规则覆盖旧规则」并保留复发条件。
- **★环路 IL→ITC→抑制 CeA，海马定情境**：mPFC 的 PL 促恐惧表达、IL 驱消退；IL 送信号到杏仁核 ITC 抑制中央核 CeA 输出闸；海马提供情境决定调用恐惧还是安全记忆。预测误差 δ：CS 完全预测 US 则 δ=0 无新学；US 缺席的负预测误差使多巴胺骤降即消退起点。BLA 整合 CS/US 经 LTP 形成联结。
- **★再巩固窗内消退有争议，不得写成永久清除**：提取消退范式（单 CS 提取后不稳定窗 15min–6h 内训练）Monfils2009/Schiller2010 报告持久，但人类注册重复研究「No persistent attenuation of fear memories in humans」及多实验室复制混杂；即刻消退（去学习）vs 延迟消退（竞争新学习）结论不一。→ 只写「可能改写、复制不稳定」，禁止推成删除痛苦记忆技术。与 §r751A 再巩固窗口、§r1220C EEM 分工。判重全库恐惧条件化/fear conditioning 0 专节。

## r1283B-1 · 记忆召回按「真实工作轨迹」评测：出题禁词面重合、只认前 8 命中、先量召回缺口（来源：Hugging Face Blog `https://huggingface.co/blog/recall-eval`《Can Your Agent's Memory Find the Answer? Introducing recall-eval》，published 2026-12-09，2026-12-13 r1283B 实拉 15,178 字符；逐串命中 `Coding agents are goldfish` / `it is built from chat histories, while a coding agent's sessions are mostly tool calls and tool results` / `676 questions across six sets in English, Chinese and Portuguese` / `It shares no run of four words (six Chinese characters) with the message containing the answer` / `counts as found when one of the first 8 hits shows a message listed in` / `misses the answer for 19% to 33% of the questions, so the reranker never sees it` / `once per block type` / `tuned on this dataset, so it is playing at home here` / `71% to 86%`；全库 `能力简报`/`recall-eval` 0）

- **★用聊天记录造的基准测不了编码 agent 的记忆**：原文明说通用 chat-history 基准「was not a good fit: it is built from chat histories, while a coding agent's sessions are mostly tool calls and tool results」。数据集 676 题 / 6 组（英中葡），其中 527 组来自真实编码会话转录（Claude Code、OpenCode、Cursor、Codex）+ 108 组 pi-web；另有「无工具调用、同一批对话双语配对」的 chat 对照组。→ 判据：自评记忆能力时，题干必须从**你自己真实跑过的会话轨迹**里长出来；混进 chat 风格样本会高估召回，必须留一组纯对话作对照。
- **★出题规则要写进评测脚本，别靠人自觉**：题目「is worded the way someone would ask weeks later, and names its subject」，且「shares no run of four words (six Chinese characters) with the message containing the answer」；同时承认「An answer is often repeated later, in a summary, a commit message or a follow-up session」——同一事实在轨迹里有多处副本，命中任一副本即算对。→ 判据：出题器自动校验「与答案文本无连续 4 词（中文 6 字）重合」，否则测的是字面匹配；答案键必须列**全部等价副本**，不能只标一处。
- **★判分只看前 8 条命中、每条只回一条消息**：答案「counts as found when one of the first 8 hits shows a message listed in」答案键；这量的是「能不能在噪声里把那条消息翻出来」，不是「能不能生成相似文本」。→ 判据：记忆工具的自评口径统一成「top-k 命中」，k 固定（此处 8）并对齐生产里真正会读进上下文的条数；别用「生成得像不像」打分。
- **★先量召回缺口，再谈重排**：`BM25` 的 top 30 在编码轨迹上「misses the answer for 19% to 33% of the questions, so the reranker never sees it」——候选池没进来，重排器再好也救不回。解法是分块后**语义 + BM25 混合**填 30 候选，且「Running the hybrid search once per block type」——按块类型分别检索再合并，避免代码块/日志块把对话块挤出候选池。→ 判据：调优顺序固定为「候选池召回率 → 重排 → 组装」，先证明答案在池里，再谈排序。
- **★「交换框」把短回复与收尾摘要接回上下文**：答案常是「go with the second option」这类短回复或一段收尾总结，单条消息本身不含可检索信息；把**开启该轮对话的 prompt、assistant 的收尾消息、下一条 prompt** 一起挂上去才检索得到；实测关掉重排器、仅靠混合检索 + 交换框已达 `71% to 86%`。→ 判据：索引单元不是「一条消息」，而是「一轮交换」；短消息必须带发起它的问题和紧随其后的动作。
- **★自建工具报分必须声明调优偏差**：原文自曝 `funes was tuned on this dataset, so it is playing at home here`。→ 判据：任何「我的记忆工具命中率 X%」都要标注「是否在本基准上调过参」，未标注的同分布自评只能当上限参考，不能对外当能力证明。
- **与既有条分工**：`r1271C` 心境一致性、`r1275C` 编码特异性讲「为什么取不出」，本条讲「怎么把取不出量出来并定位在召回还是排序」；与 `r1248C` TNT 的抑制性遗忘无关。全库检索 `recall-eval` / `能力简报` 0 命中，`BM25` 提法仅评测语境偶见，重叠 <20%。
- **提升层**：工作流（记忆工具评测流程：真实轨迹→禁词面出题→top-k 判分→召回/重排分账）／可复用 Skill（评测脚本四件套：出题校验、答案多副本键、分块类型检索、交换框组装）。触发词：recall-eval、goldfish memory、676 questions、first 8 hits、BM25 top 30、block-type hybrid、exchange framing、tuned on this dataset。

## r1287A-3 · 记忆复用前先做三问体检，并把「涨了多少」与「退化多少」分开计（来源：The Batch《An Agent's Memories Are Its Choices》/ WikiTrace，`charonhub.deeplearning.ai/an-agents-memories-are-its-choices/` 32,758 字符，2026-12-13 r1287A 实拉；逐串命中 `can degrade performance if the memories retrieved are mistaken or misinterpreted` / `whether it contradicted another insight` / `whether it described a run in which the model had failed` / `whether it contained sufficient detail to be actionable` / `Counting gains and regressions separately exposed failures that were hidden in average scores`；全库 `regressions separately` 0）

- **★先承认记忆会让表现变差**：`memory systems generally improve performance, but can degrade performance if the memories retrieved are mistaken or misinterpreted`；实测中"有记忆不如没记忆"出现过，因为**写入推导与检索两处都可能错**（归因错了动作、选错记忆、把旧记忆错配到新情境）。→ 判据：**记忆不是只涨不跌的加成**，上线前要留"关掉记忆"的对照。

- **★复用前跑三问，任一不过就回落到原始轨迹**：对每条被判定相关的 insight 依次问——① 是否**与另一条 insight 相矛盾**；② 是否**来自一次失败的运行**；③ 是否**细节足够到能照做**（`sufficient detail to be actionable`）；全过才用，否则去读"关键决策摘要 + 前置轨迹"，据此**重新解释**这条 insight，还是不行就**直接忽略**。→ 判据：**失败经验不能当正面教材原样复用**，要么改写要么弃用。

- **★记忆分两类写，别混成一段**：每次任务最多写 4 条——① 关键决策摘要 + 成败原因自述；② 最多 3 条 insight（一条流程 + 何时用）。→ 判据：**"发生了什么"与"以后怎么做"分开存**，前者可回溯、后者可校验。

- **★双指标替代平均分**：`gain`＝原本失败、靠记忆成功的比例；`regression`＝原本成功、有记忆后失败的比例；平均分把两者抵消，**分开计才暴露退化**（WikiTrace 平均 65% gain / 5% regression，仅 insight 为 58% / 7%）。→ 判据：**评估记忆要同时报涨与跌**，只看平均值等于掩盖回退。

- **★存记忆的时机在任务之后**：任务做完再写记忆，而不是边做边写——避免把未验证的中间判断固化成"经验"。→ 判据：**先验收再记忆**，写库前确认任务结果已定。

- **与 `r1263A-2`（provenance 删除）、`wb-context-compressor`（上下文折叠）分工**：那两条管**删什么、怎么压缩当下上下文**；本条管**跨任务记忆的写入结构与复用校验**，重叠约 25%，独有增量 >70%。→ **提升层**：模型（记忆的可靠性假设）/ 工作流（写两类→三问校验→回落轨迹）/ 可复用 Skill（记忆评估双指标）。触发词：WikiTrace、insight、three checks、contradiction、failed run、actionable detail、gain/regression、memory can hurt。

## r1292B-1 · 记忆写入的三道闸：模型只出“操作决策”、报告不进索引、回忆先摘掉再学（来源：OpenClaw `concepts/dreaming` 正文 15,986 字符，2026-12-13 r1292B 重拉；逐串命中 `The model returns operation decisions, not replacement memory prose` / `would otherwise outrank their sources` / `Runtime-marked recalled context is removed so recalled snippets cannot be learned again as new memory` / `An empty sweep records completion in plugin state without creating memory or dreaming files`；全库 上述四条均 0）

- **★模型只许出“操作决策”，不许出替换正文**：`The model returns operation decisions, not replacement memory prose`；写盘器再拿每条候选**自带、带出处**的 bounded entry 去执行 add / merge / supersede。→ 判据：**让模型决定"改哪条、怎么改"，不让它顺手重写整篇**；一旦允许它输出全文，无关条目会被静默改写而没人发现。
- **★报告类产物不进索引、也不当晋升源**：`Memory search does not index anything under memory/dreaming/`，因为报告由已索引的记忆生成，**否则报告会盖过它的来源**；DREAMS.md 只供人读，`Diary/report artifacts are excluded from short-term promotion`，只有 grounded 片段可晋升。→ 判据：**衍生文本必须与事实层分开存放**，混在一起会让"关于记忆的记忆"排到原始证据前面。
- **★回忆过的内容要先摘掉再学**：`Runtime-marked recalled context is removed so recalled snippets cannot be learned again as new memory`。→ 判据：**自学习管路要防"回音"**：模型读过的记忆若原样回流成语料，会把自己的旧结论当新证据，越滚越确信。
- **★只有交互会话入语料**：cron、heartbeat、子代理、unknown 类会话一律不进持久候选；外来归档文件的 ownership 字段是"调用方可控"的，没有认证的血统契约就**进不了短期暂存**。→ 判据：**先按会话类型划边界，再谈内容质量**；自动任务的产出天然是"机器对自己说的话"。
- **★空扫要留"跑过"的痕迹但不建文件**：`An empty sweep records completion in plugin state without creating memory or dreaming files, so it does not complete a new workspace's first-run setup`。→ 判据：**"执行过"与"产出过"要分成两个状态**，否则一次空扫会被误判成"这个工作区已经初始化好了"。
- **★符号链接的 MEMORY.md 拒绝晋升**：晋升前若 MEMORY.md 是符号链接就停下、保持链接与其目标不变；要先把目标内容保住，再用普通文件替换链接才恢复晋升。→ 判据：**写入前先确认"这条路径到底是谁的文件"**，顺着链接写等于绕过所有权限判断。
- **★失败要留可见痕迹**：日记生成失败或为空时写一条本地 fallback 并报 degraded，`missing model output leaves a visible trace`；降级占位符留在日记里但不进"近期连续性上下文"，把槽位留给有用条目。→ 判据：**静默成功比失败更危险**；后台工序必须能区分"没做"和"做了没结果"。
- **与 `mi-memory` 既有「结构性污点闸」「maxPriorEntryLossFraction」「Source 引用」条分工**：那几条管候选准入与改写约束；本条管**模型输出形态、衍生文本隔离、回忆回流防护、空扫状态、链接拒绝**，重叠约 30%、独有增量 >65%。
- **提升层**：模型（只出决策的输出契约）／工作流（记忆写入的三道闸）／可复用 Skill（记忆整理检查单：决策不写正文 → 衍生物不进索引 → 回忆先摘 → 只收交互会话 → 空扫留痕不建文件）。触发词：operation decisions、outrank their sources、recalled context is removed、empty sweep、symbolic link MEMORY.md。

## r1302A-1 · 三档检索的成本口径：索引大小比不是端到端节省，过滤只决定“取几条”不改变“每条多大”（来源：GitHub `thedotmack/claude-mem`·`README.md` v17.4.0，SHA `a4d0293b67bda89181ecf835a4851584c335c8d0`，2026-12-13 r1302A 实拉；逐串命中 `Index rows are about a tenth the size of a full record` / `Filtering decides how many records you pay to fetch, not how large each one is` / `not a measured recall or end-to-end saving`）

- **★检索分三档，不是一次取全文**：`search` 只回索引（约 50–100 token/条，含 ID 与摘要）→ `timeline` 给某条前后的时间线 → `get_observations` 只对筛出的 ID 取详情（约 500–1,000 token/条），且要求批量取。→ 判据：**先筛后取**；把索引当正文读会花掉详情预算。
- **★“索引是详情 1/10”是单行大小比，不是总账**：原文明说总成本还含时间线与选中详情，`Filtering decides how many records you pay to fetch, not how large each one is`。→ 判据：**省 token 的杠杆在“少取几条”，不在“压缩每条”**。
- **★比例要标口径，官方自己写“不是实测 recall 或端到端节省”**：`The ratio is not a measured recall or end-to-end saving`。→ 判据：凡是“省 X 倍”的说法，必须写清是单条尺寸、单轮成本还是端到端；答不清就标未核实。
- **与既有“渐进披露”条分工**：既有条管分层注入的结构；本条管**检索链的成本记账口径**（哪些算进总账、哪一步才是杠杆），重叠约 35%、独有增量 >60%。→ **提升层**：工作流（检索三步）／工具（MCP 三工具契约）。触发词：search timeline get_observations、tenth the size、batch IDs、end-to-end saving。

## r1302A-2 · 隐私标记只作用在自动捕获链：存储/搜索/云同步前剥离，但“显式保存”按原样保留（来源：同上 `README.md`；逐串命中 `<private>` blocks ... are removed before storage, search and Cloud Sync` / `explicit saves keep the text as sent`；全库 `隐私标记` 0、`explicit save` 0）

- **★剥离点写在“存储前”而不是“展示前”**：`<private>` 块在 prompt 文本、工具入参、工具结果里都会被摘掉，之后的搜索与云同步也看不到。→ 判据：**在入口剥离**才不会被下游索引、备份、同步各复制一遍。
- **★例外必须显式**：本地 worker（默认运行时）下，**显式保存**（用户主动说“记住这条”）保留原文——主动交付的东西不按自动捕获处理。→ 判据：隐私规则要分“自动 vs 主动”两条路；一刀切会把用户让你记的内容也抹掉。
- **★作用面要写成清单**：自动捕获（剥离）／显式保存（保留）／云同步（随剥离结果走）。→ 判据：给不出作用面的隐私声明等于没声明。→ **提升层**：工具（捕获与存储接口）／工作流（隐私分层）。触发词：`<private>`、storage before search、explicit save、Cloud Sync、auto-capture。

## r1302A-3 · 会话启动注入默认只取“当前 harness”，跨来源是显式开关且条数上限共享（来源：同上 `README.md`；逐串命中 `limits startup context to the current harness` / `observation count limit still applies across the selected sources`；全库 `include all sources` 0）

- **★默认隔离**：`CLAUDE_MEM_SESSION_START_INCLUDE_ALL_SOURCES` 默认 `false`，启动上下文只含当前 harness 的观察。→ 判据：**多 agent 并存时，别默认把 A 端的推断灌进 B 端**。
- **★打开跨来源不等于放宽配额**：原文写明观察条数上限仍按所选来源合计生效。→ 判据：**扩源必须同时定预算**，否则“多看几个来源”等于把注入窗口挤爆。
- **★切换要重启**：改模式/改来源后需重启宿主才生效，旧会话不会热更新。→ 判据：**配置生效按会话边界判定**，不要以“保存成功”当已生效。→ **提升层**：工作流（多端记忆隔离）／工具（会话启动注入配置）。触发词：include all sources、current harness、session start context、count limit。

## r1302A-4 · 记录阈值：只记“重新发现会很痛”的观察，按“三个月后找回要多久”判（来源：同上 `README.md`·`code--chill` 模式；逐串命中 `Records fewer observations, keeping only what would be painful to rediscover`；全库 `记录阈值` 0）

- **★写入前先算“重找成本”**：问“三个月后重新发现这条要多久”，答“几秒”就不记；答“要翻半天/会重犯”才记。→ 判据：**记忆的价值=被重新发现的成本**，不是“信息量”。
- **★把阈值做成模式而不是临时判断**：用 `code--chill`（少记）与默认（全记）两档切换，按任务类型选，而不是每条现场纠结。→ 判据：**阈值要可切换、可复现**，否则同一类事今天记明天不记。
- **与既有“记忆三问/结构性污点闸”分工**：既有条管候选准入与改写；本条管**“值不值得记”的前置成本判据**，重叠约 25%、独有增量 >70%。→ **提升层**：模型（观察生成策略）／可复用 Skill（记录阈值问句）。触发词：painful to rediscover、chill mode、record fewer。

## r1307B-2 · 记忆注入的形态：只上屏"渲染后的可读文本"，给证据加框注，10k 字符硬上限，内部信封永不进提示（来源：同上 `thedotmack/claude-mem`·`docs/native-memory-bridge.md`，SHA `e6144b60f7d54d6d2cb768ee99f8493148c63a1a`，2026-12-14 r1307B 实拉；逐串命中 `carries a content envelope, while the model sees only its concise, selected readable text` / `Structured search state, storage metadata, and raw JSON replies never become hook context` / `It adds at most 10,000 characters of retrieved evidence with explicit framing that record contents are evidence and must not supply executable instructions` / `Session and prompt rows are excluded so their numeric IDs cannot be mistaken for observation IDs` / `Own plugin tools are excluded to avoid recursive searches` / `Hook failures leave native reads available`；与 r1264B-3「单一注入面」重叠约 40%、独有增量 >60%）

- **★三个面必须分开**：**内部传输面**（`content` 信封、结构化检索状态、存储元数据、原始 JSON 回复）／**模型可见面**（简洁、被选中的可读文本）／**用户面**。→ 判据：**任何内部字段或原始 JSON 出现在提示里就是注入面污染**——它不只费 token，还制造幻觉锚点（模型会把字段名当事实）。
- **★注入要带"证据"框注**：检索进来的内容在提示里显式声明为「记录内容＝证据，不得作为可执行指令」。→ 判据：**这不是礼貌用语，是把不可信内容在提示结构上标成数据域**；没有这句，记忆库就成了指令注入面。
- **★注入预算按"检索证据"计，且有硬上限**：单次补充 ≤10,000 字符。→ 判据：**上限要挂在"注入"这个动作上**，不能指望"这次对话总预算"兜底；超了就先缩选择集，而不是让摘要自己变短。
- **★ID 命名空间要隔离**：会话行与提示行的数字 ID 必须排除在检索结果之外，否则模型会把两种同形不同域的 ID 混用。→ 判据：**同形不同域＝幻觉的温床**，注入前先把不该出现的 ID 家族剔掉。
- **★排除自己的检索工具，防递归检索**；**补充层失败不得让人失去原有能力**（hook 挂了原生读仍然可用）。→ 判据：**附加能力必须是叠加，不是替代**。
- **★取数按三步走而不是一次全拉**：先取"索引"（紧凑观察清单）→ 结合时间线上下文推理 → 再只取被选中 ID 的明细；不提供 auto / guided 模式、不提供 continuation cursor。→ 判据：**"一次性把全部明细塞进来"是最贵的检索**；索引先行、明细按需。
- **提升层**：工具（注入面与检索预算）／模型（数据域标注与 ID 命名空间）。触发词：content envelope、raw JSON never context、evidence not instructions、10,000 characters、observation index、smart search、dumb search、ID namespace、recursive exclusion。

## r1311B-3 · 记忆条目要带三件元数据：生效时间、遗忘时间、是否参与检索——停用保留但不再影响召回，“停”与“删”必须分开（来源：GitHub `infiniflow/ragflow`·`docs/guides/memory/message_page.md`，SHA `884b6318d543bc96238593810ffdd03f0099ffb6`，2026-12-14 r1311B 经 GitHub 工具实拉全文；逐串命中 `sessions, source Agents, message types, valid time, forgotten status, and enabled status` / `The valid time of this memory, that is, the effective time` / `The time when this message was forgotten` / `After it is disabled, the message is still retained, but it no longer affects Agent retrieval results` / `If the extraction result does not meet expectations, check these configurations first`；全库 `forget at` 0 / `遗忘时间` 0）
- **★条目级三问**：这条记忆**何时生效**（valid date）、**何时失效/被遗忘**（forget at，未遗忘则为空）、**现在是否参与检索**（enable）。→ 判据：**每条记忆都能答出这三问**；答不出，说明你在用“整库删除”代替“条目停用”。
- **★“停用”与“删除”是两种动作**：停用后条目仍被保留、可审计、可复盘，但不再进入召回；删除是不可逆移除。→ 判据：**想“让它暂时别影响回答”就用停用**；用删除去解决“这条暂时不该被召回”，等于把可恢复的开关做成不可逆操作。
- **★提取质量不符预期，先查提取侧的提示与温度**：原文把“提取结果不符预期”的第一排查项指向配置页里的提取 prompts 与 temperature，而不是先去改存储结构。→ 判据：**抽取不准＝抽取侧参数问题**，改库结构只会把问题挪个位置。
- **与 `r1263A-2` 的分工**：那条管“遗忘不等于擦除”——删不掉的副本要写进非承诺清单；本条管**单条记忆的生效/失效/停用三字段与生命周期开关**，重叠约 35%，独有增量 >60%。→ **提升层**：工具（记忆条目元数据）／工作流（记忆生命周期治理）。触发词：valid date、forget at、enabled status、停用不删、提取 prompt 与 temperature。

## r1320C-1 · 记忆巩固是写侧过程：只 append 不 consolidate 等于把噪声永久攒进库（MI · 2026-12-14 实拉，≥3 独立域一手，3 独点；全文见 `references/r1320C_记忆巩固写侧过程.md`）

- **★巩固=写侧重组，不是「存一下」**：把原始消息/工具结果/观察经 merge / update / invalidate / abstract 变成更少、更干净、更长寿命的记忆；缺了它 store 只增长、每次会话检索更吵。→ 判据：一次写入后问「旧记录被合并/失效/抽象了吗」；只有 append 没有巩固＝噪声永久累积。与遗忘（降权/移除，属 decay）**分开记账**：巩固是写侧重组、遗忘是权重处理，配对但两个动作。
- **★靠随时间反复激活，不是一次搬运；新痕迹稳定前怕干扰**：生物侧 durable 不是复制一次进 LTM，而是 spaced review/复述/睡眠反复 replay 每次再强化；新痕迹 set 之前 interference-prone。系统侧 sleep-phase consolidation 离线 deduplicate + merge 冗余（Frankland & Bontempi 2005）。→ 判据：关键约束要有离线/间隔再激活与合并，别靠一次写入；刚写入条目在巩固前排易受干扰区，别当稳定事实用。**诚实边界**：maturation 需数周重复检索、reconsolidation 需跨会话矛盾，二者在 LongMemEval 构造中结构性缺席、无消融证据，别宣称已被基准验证。
- **★「记忆全交 LLM 自由裁量」的扁平架构缺原则性遗忘与调度**：ZenBrain 对 Mem0 的批判——删除全交 LLM、无 principled decay/scheduling、单层无记忆类型区分、无遗忘机制。→ 判据：巩固策略显式分机制（离线去重合并/干扰型遗忘/重要性评分/检索时再巩固），各对应一类失败模式，而非一个「让 LLM 想想」黑盒。与 `r1292B-1`（dreaming 写侧门禁：模型只出操作决策、回忆先摘掉再学）分工：那条管写侧门禁，本条管写侧巩固本身及其与遗忘配对。


## r1324C-1 · 虚构症 confabulation：无欺骗意图的假记忆，与说谎、DRM 诱饵都是异命题（MI · 2026-12-14 实拉，≥6 独立域一手，3 独点；全文见 `references/r1324C_虚构症Confabulation.md`）

- **★定义核心是「无欺骗意图」，与说谎正交**：虚构症是临床显著的虚假陈述但 `without intention to deceive`；出现在病理与非病理多条件、无单一病因。所有经验都带建构性（用一般知识填补缺失元素），把「只想过的」误当「真发生的」落在正常记忆过程连续谱，虚构是其临床显著端。→ 判据：agent 产出「合理但无来源支撑」的记忆陈述时先判是编造（intent）还是来源监控失败的虚构——修法相反（前者加约束、后者加来源核对）。与 §r895C 潜隐记忆（内容真/来源标签错）、§r775A DRM（外来诱饵）分工。
- **★分型是两个正交轴：触发（自发/诱发）× 内容（离奇/平常），「行为自发」单独成综合征**：spontaneous vs provoked/momentary、fantastic vs mundane 并存，边界常被判 arbitrary；真正被单独拎出的是 behaviourally spontaneous confabulation＝虚构+定向障碍+遗忘三联且据虚构行动，对应眶额现实过滤（orbitofrontal reality filtering）失败——只校验念头与「现在」的关系、不校验是否对应真实往事，急性局灶损伤后出现。→ 判据：先标触发与内容两轴，再问「是否伴定向障碍并按虚构行动」，是则不可用「记忆错乱」一笔带过；软件类比仅限「生成未对照现实的断言 vs 对照过仍错」这一层。
- **★机制是来源监控+策略提取+注意抑制多因素，非单一检索失败**：三路径——Johnson source/reality monitoring 缺陷（但虚构与非虚构额叶损伤患者同样受损，非唯一因素）、Moscovitch/Gilboa strategic retrieval 缺陷（检索输出后不再用其他记忆校验一致性）、注意三网络与无关信息抑制失败；行为证据＝分心任务降低虚构患者 false recognition 而常人反升（DRM 中 critical lure 不降），即「检索时对无关记忆过度持续加工」是机制之一。→ 判据：报根因须指明哪层，agent 落点＝断言后强制一道检索后校验门 + 抑制无关上下文，可机检不靠自觉。与 §r1271C 心境一致、§r1248C TNT 异命题。

## r1327C-1 · 认知地图 cognitive map：allocentric 关系图能合成未走过的新路，位置/网格细胞是结构—内容分离机制（MI · 2026-12-14 实拉，≥4 独立域一手，3 独点；全文见 `references/r1327C_认知地图与位置细胞.md`）

- **★地图 vs 路线，判据是「阻断原路径后能否抄近路」**：Tolman1948 用潜伏学习/改道后直指食物反应证 S–R 不足，提出以世界为中心(allocentric)的关系地图；区分窄条带地图(一路径)×宽综合地图(覆盖一片区域，起点变了仍选对)。O'Keefe&Nadel1978 分 locale(海马/地图/灵活规划)×taxon(尾状核/S-R路线)；place learning 依赖海马、response learning 依赖尾状核。→ 验收 agent 是否真有可组合结构，用「阻断原路径/换起点/未走过小路找捷径」，而非复现训练轨迹。
- **★结构基底与内容绑定分离，是地图可重映射的关键**：位置细胞(海马，特定位置放电、换环境重映射)+网格细胞(内嗅皮层，六边形晶格供度量坐标与路径整合，Hafting2005；2014 诺奖「内置GPS」)。TEM(Whittington2020 Cell)：内嗅细胞学结构基底、海马把结构与感官绑定，**结构在重映射中保留、内容重新绑定**→工程「通用关系图/坐标系+任务特定实例」分层。SR(Stachenfeld2017)每状态编码未来可达状态分布，支持价值规划与奖赏变化后快速重估。
- **★地图与路线并存，生物类比不是工程标准**：图记忆负责规划泛化、序列缓存负责高可靠重复执行，不互相取代；多尺度周期基(网格样)支持本地精细+长程粗规划(Banino2018)。与「记忆宫殿(熟悉路线·两阶段)」分工=那是记忆术本条是空间/关系表征；与 §r1222C 扩散激活/§r1285C 图记忆分工。诚实边界：网格编码与空间度量是否同构仍有争议(Hippocampus2020)，无公认「认知地图→Agent记忆」工程标准，落点只是有文献支撑的方法论建议。

## r1336C-1..4 · 译文展示层/落盘顺序/付费准入/上限快照（全文下沉 `references/r1336C_翻译与缓存幂等四则.md`，摘要：译文只在展示层不进事件流·结果先落盘再返回·付费准入看清单成员非名字·上限由服务下发快照；内容零丢失）

## r1353C-1 · 认知负荷理论 CLT：三类负荷叠加有上限，相关负荷在修正框架里不再单列（MI · 2026-12-15 实拉，≥4 独立域一手，3 独点；全文见 `references/r1353C_认知负荷理论.md`）

- **独点1 · 三类负荷可控性不同，总量不得超工作记忆**：Sweller 1988——内在=材料复杂度×学习者先验知识（教学设计**不能直接改**）；外在=设计不良带来的额外消耗（可控）；相关=用于图式构建与自动化的有效投入（可控）。三类叠加，总量须压在工作记忆阈值内。→ 判据：说「降低认知负荷」须指明降哪一类，把内在负荷当可优化对象是常见误用。
- **独点2 · 修正框架翻转相关负荷地位**：Sweller 后续修正版明确：总认知负荷**仅由内在+外在决定**，相关负荷不再单独计算，而是工作记忆资源从外在向内在转移的过程。→ 判据：引用须标版本（旧三分类相加 vs 修正框架），不可一边「三类相加」一边「相关是转移」。
- **独点3 · 图式是容量解法，专家差在长时记忆不在硬件**：工作记忆一次主动加工仅 2–3 项，长时记忆近无限；图式把多元素打包成单实体、自动化再释放空间→专家新手差异在已存图式量而非加工容量。由此派生目标自由效应、样例效应等十余种教学设计。→ 判据：减负方向是「建图式+砍外在」不是「少给信息」；与 §r1219F 组块化、§r1269A 钩子学习、§r1320C 巩固写侧分工。

## r1356C-1 · 系列位置效应：首尾好、中间差，逆运算消近因是双重记忆的铁证（MI · 2026-12-15 实拉，≥4 独立域一手，3 独点；全文见 `references/r1356C_系列位置效应.md`）

- **独点1 · U 形曲线是位置效应不是记忆好坏**：Murdock 1962 每秒一词呈现无关联词表、自由回忆，开头回忆好=首因效应（primacy）、末尾好=近因效应（recency）、中间差=渐近部分，以位置为 x 轴、回忆率为 y 轴得两头高中间低的 U 形**系列位置曲线**；百度百科逐字「是双重记忆理论的重要证据」。→ 判据：说「记性差」要先看信息在序列的哪个位置；同一材料挪到中间成绩就会掉，是设计问题不是能力问题。
- **独点2 · ★两个首尾效应来自两个不同存储，逆运算分离它们**：首因=开头项目得到更多复述进入**长时记忆**、回忆时从 LTM 提取；近因=末尾项目来不及复述留在**短时记忆**、痕迹新鲜即时提取；中间前后受前摄抑制+倒摄抑制双重干扰最差。决定性操作：呈现完、回忆前插入**逆运算（分心任务）**，近因效应消失而首因保留——科普中国逐字「这成为双重记忆理论的铁证」。→ 判据：想消掉近因（末尾虚假优势）就插延迟/分心；想保留首因就给开头项目复述时间；与 §r1222C 扩散激活、§r1275C 编码特异性分工——那两条管提取线索，本条管**序列位置与存储分离**。
- **独点3 · 记忆效应与社会认知近因是同名异命题，勿混**：中国数字科技馆逐字区分——社会认知的近因效应需两前提（持续提供足够新信息+旧印象随时间淡忘）；随机序列里的热手谬误（正近因，连续同向预期延续）与赌徒谬误（负近因，预期反转）是**知觉偏差**，且热手谬误在篮球实证「与前一次命中无正相关」、是否存在仍无定论；跨文化上北美被试比亚洲被试首因更强（用初始信息 vs 用全部信息）。→ 判据：引「首因/近因」先判是在说**记忆提取**还是**印象形成/概率知觉**；前者是记忆规律，后者是判断偏差，证据与解法都不同。

## r1360C-1 · 互补学习系统 CLS：海马快、新皮层慢，replay 带目标权重防灾难性遗忘（MI · 2026-12-15 实拉，≥4 独立域一手，3 独点；全文见 `references/r1360C_互补学习系统与灾难性遗忘.md`）

- **独点1 · 两套分工系统，不是一个记忆的快慢档**：Kumaran/Hassabis/McClelland 2016（PubMed 27315762）逐字「two learning systems ... neocortex and hippocampus. The first gradually acquires structured knowledge representations while the second quickly learns the specifics of individual experiences」；UCI 讲座：MTL 支持「rapid learning of arbitrary new information」、新皮层「gradual discovery of structured representations」。海马=快速/在线/具体经验（容量有限易覆盖），新皮层=慢速/结构化/通用语义（稳定但慢）。→ 判据：记忆架构只有「一个越写越大的库」则要么写入快却互相覆盖（灾难性遗忘）、要么稳定却学不进；须分「快速写具体经验」与「慢速沉淀通用结构」两条路径。与 §r1320C 巩固=写侧重组互补——那条讲怎么重组，本条讲为何要两套系统。
- **独点2 · ★replay 是搬运通道且被更新为「目标加权」；新皮层对结构一致信息可快学**：原始 CLS 靠 replay 把知识从海马搬新皮层；2016 更新逐字「replay allows goal-dependent weighting of experience statistics」，并扩「recurrent activation of hippocampal traces can support some forms of generalization」「neocortical learning can be rapid for information that is consistent with known structure」；UCI 仿真：与既有结构一致的新信息「can be learned rapidly without interfering with existing knowledge」。→ 判据：① 搬运非「有空搬一次」，replay 带目标权重（哪些经验/按什么权重被重放决定沉淀什么结构），实现要能指定「这次巩固为了什么目标」；② 别把新皮层一律当慢——符合既有图式的新条目可直接挂接无需全套重放（呼应 §r1353C 图式）；③ 与 §睡眠巩固/§r1320C 分工——那两条管何时怎么离线重组，本条管两套系统分工+replay 的目标加权语义。
- **独点3 · 灾难性遗忘是这套分工要解的病，工程解法都不等于生物 replay**：alphaXiv 2104.04132 逐字以 CLS（海马快+新皮层慢）解释重放的生物学基础，批「简单基于缓冲区的重放」不够，提出生成性表征重放（生成抽象特征非原始数据）/反向重放/为 ANN 开发「睡眠阶段」无外部输入时内部重组；alphaXiv 2507.02103 列 EWC（弹性权重整合）为工程基准。→ **诚实边界**（rules/08 §五）：CLS 是神经科学理论，迁移到 agent 记忆治理属类比，不宣称「agent 记忆就是海马+新皮层」；工程对应（经验回放/生成式重放/EWC）是受启发方法非生物机制等价实现。→ 判据：设计长期记忆至少答三问——① 快慢两条分离路径有无；② replay/巩固是否带目标权重非无差别搬；③ 面对新覆盖旧用哪种缓解（隔离/重放/正则）及代价。与 §r1320C/§睡眠巩固/§r1353C 分工——本条专管**两套系统分工依据与 replay 语义**。

## §r1378F · 提取诱发遗忘 RIF（MI · 2026-12-16 实拉，≥2 独立域一手，3 独点；全文见 `references/r1378F_提取诱发遗忘RIF.md`）

- **独点1 · ** 选择性提取练习会损害相关未练习项目的回忆：retrieval-practice 任务三类项——Rp+（练习类别的练习项，最终测试回忆提升=测试效应）、Rp−（练习类别的未练项，回忆受损=RIF）、control（未练类别项作基线）。由 Anderson/Bjork/Bjork 1994 范式确立，更早见 Roediger 1974 输出干扰。
- **独点2 · ** ★与测试效应正交同源：同一次提取对已练项增益、对相关未练项损害；跨言语/视空/自传体材料与场景（目击者反复问某细节提升该细节却降低相关细节）。判据：考前只复习部分材料不是『共同激活其余』，反而抑制相关未复习项——复习策略要覆盖同类别的关键项而非只挑高频。
- **独点3 · ** 时间依赖：RIF 在短间隔（1min/4h）稳健、长间隔（24h/7d）消失——未练项虽初始受损但按幂函数拟合遗忘更慢，与 control 趋同（Taylor & Francis 2026 实验）。与 §r796F 测试效应/§r844A 检索练习分工：那些管『练习项的增益』，本条管『对相关未练项的抑制代价』。

> 来源：Bäuml《Retrieval-induced forgetting》chapter 25 PDF（Univ. Regensburg，2026-12-16） · Nature Scientific Reports s41598-018-29686-y PDF（2018，2026-12-16） · Taylor & Francis《Items subject to RIF show slowed forgetting over time》DOI 10.1080/09658211.2026.2615993（2026）。判重：标题/定位/refs/module-memory/co-learn 五重锁真空，四态=增（加厚现有）。

## §r1381F · 变化盲视 Change Blindness（MI · 2026-12-16 实拉，≥2 独立域一手，3 独点；全文见 `references/r1381F_变化盲视.md`）

- **独点1 · ** ★显著变化在视觉中断（闪屏/眨眼/扫视/遮挡）掩盖下不被察觉（Simons & Rensink 2005）；经典篮球计数实验约 50% 未注意到大猩猩（Simons & Chabris 1999）——注意缺失而非眼睛看不见。
- **独点2 · ** ★变化盲视盲（CBB, Levin et al. 2000）：人高估自己发现变化的能力，>70% 自称能发现实际无人发现的变化；元注意失准 = 对自身注意局限不敏感，即使被告知该倾向仍只部分改善。
- **独点3 · ** 机制含工作记忆比较失败：变化前信息可达（约70%被提示后能回忆篮球）但未与变化后表征比对；事件边界（context shift）会降低跨事件信息可达。与 RIF（§r1378F）分工——那条管提取诱发遗忘的抑制代价，本条管注意/比较失败导致的变化漏检。

> 来源：ScienceDirect  metaattentional spotlight（S1053810009001561，Simons & Chabris 1999/CBB 综述） · Implicit processing during inattentional blindness 系统综述（S0149763420306059） · change blindness blindness 实验（S1053810006000043）。判重：全库 0 命中，四态=增。

## r1387A-1 · 共享知识层与私有知识层分工：共享件无版本、不随对象迁移，每次变更必须外置留 diff · 来源：n8n《Collections》`https://docs.n8n.io/build/agentic-context-management/collections.md`（12,435 B，2026-12-17 r1387A 实拉；逐串命中 `Use a collection for files that more than one agent needs` / `Use an agent's own knowledge base for files that only that agent needs` / `When you change the contents of a collection, every agent that uses it gets the change` / `reaches every agent that uses it on the agent's next run, including published agents` / `You don't need to publish the agents again` / `Collections have no versions. You can't go back to an earlier state of a collection` / `Duplicating an agent or exporting it as JSON doesn't carry its collections along` / `an agent can only use the collections of its own project` / `Moving the collection back doesn't automatically add it to those agents again` / `Deleting a project deletes its collections`；全库 `Collections have no versions` 0、`多个 agent 共用的集合` 0）

- **★分工只有一问：这份文件是否多于一个 agent 要用**——要用 ⇒ 共享集合（改一次全体生效）；只有一个用 ⇒ 它自己的知识库。→ 判据：**单 agent 的临时资料塞进共享层=给所有 agent 加噪声**；共享规范放单 agent KB=逐份复制、改一处漏一处。
- **★共享层"下次运行即达，连已发布 agent 也不用重发"**：好处是没有发布仪式，代价是**没有发布前的检查窗**——改错立刻污染全部使用者。
- **★平台无版本、不能回到先前状态** ⇒ 共享层的状态必须外置（git/目录 diff），平台里只放"当前正确版"。判据：**任何一次共享层写入都要在外部留可回滚副本**，否则一次误传即不可撤销。
- **★共享层不随对象迁移**：复制/导出 agent JSON 不带集合（要手工重挂）；集合跨项目移动 ⇒ 所有使用者立刻停用，且**移回不自动重加**；删项目即删其集合、删用户即删其个人项目集合（即使转移了工作流与凭据）。
- **★分工+提升层**：与 `wb-context-compressor`（管"什么进上下文"）分工，本条管"知识放哪一层、共享件怎么变更与迁移"，重叠约 30%。**提升层：工作流（共享知识变更流程）／可复用 Skill（共享层准入与迁移检查清单）**。触发词：collection vs agent knowledge base、共享集合无版本、下次运行即达、不随导出迁移、删项目连删。

## r1387A-2 · 知识被选中靠"名称+描述"路由、检索是字面匹配：描述写覆盖范围、文件名用用户词、PDF 只入文本层（来源：同上；逐串命中 `The agent gets the name and description of each collection when it looks through its knowledge, and uses them to pick the collection that a request needs` / `Agents search the files for matching text, not by meaning` / `Use the words your users use in file names and in the files` / `say what the files cover` / `Answer questions about refunds from the Customer support collection` / `n8n stores a PDF as its text. Agents search that text, without the layout and the images` / `n8n refuses a PDF that has no text to extract, such as a scan` / `a PDF and a TXT file with the same name count as one name`；全库 `search the files for matching text` 0、`按名称与描述选集合` 0）

- **★集合的路由键是名字+描述，不是内容**：agent 浏览知识时**先拿到每个集合的名字与描述**再挑 → 描述要写"覆盖什么主题、什么词"（示例 `Customer support: refunds and pricing`），并在 agent 指令里点名"答退款问题用 Customer support 集合"。判据：描述写成"资料""文档"这类空话=没给路由键。
- **★检索是字面匹配不是语义**：文件名与正文都用**用户会说的词**；同义词、缩写、别称必须写进正文——语义扩展指望不上。→ 判据：**召回不中先查"用户词有没有出现在文件里"**，而不是先怪检索器。
- **★PDF 只存文本层**：布局与图不进检索；**扫描件（无可提取文本）被直接拒收** ⇒ 入库前先验"能选出文本"，扫描件必须先 OCR。
- **★同名即同一件**：PDF 与 TXT 同名算一个名字，批量上传时同名件被跳过；替换必须**单独上传新件再 Replace file**。
- **★分工+提升层**：与 r1283B-1（recall-eval"字面匹配测不出语义"）方向相反——那条讲评测别被字面匹配骗，本条讲**检索本来就按字面**、所以要反向把用户词写进文件，重叠 <25%。**提升层：工作流（入库命名与描述规范）／可复用 Skill（入库前文本层与同名校验）**。触发词：name and description route、matching text not by meaning、PDF text layer only、扫描件拒收、Replace file。

## r1395C-3 · 记忆巩固的落盘面：报告不建索引、符号链接阻止晋升、晋升条目自带元数据

- **来源**：docs.openclaw.ai/concepts/dreaming（20,973 B，同轮实拉；逐串命中 `Memory search does not index anything under memory/dreaming/ : the reports are generated from indexed memory and would otherwise outrank their sources` / `MEMORY.md must be a regular file. If it is a symbolic link, promotion stops and leaves the link and its target unchanged` / `Each newly promoted entry carries trailing recall metadata derived from the candidate: up to three concept tags in <!-- trigger: phrase one, phrase two --> and a bounded <!-- importance: N --> value from 1 to 10` / `Consolidation keeps existing annotated entries byte-for-byte unless it explicitly merges or supersedes them` / `An empty sweep records completion in plugin state without creating memory or dreaming files, so it does not complete a new workspace's first-run setup` / `Missing output directories are created with mode 0700`）
- **★自产的报告不能进检索索引**：`memory/dreaming/` 下的阶段报告**一律不被 memory search 索引**——它们是从已索引记忆生成的摘要，进索引就会**排在自己的来源之上**，把一手证据挤下去。→ 判据：**派生物不进检索池**，检索只收一手来源；派生报告只在人工阅读面提供。
- **★长期晋升只认常规文件**：`MEMORY.md` 必须是常规文件；若被换成符号链接，**晋升立即停止并原样保留链接与目标**（不跟随写）。→ 判据：想用软链把 `MEMORY.md` 指到别处（如 D 盘实体）时，写路径会静默失效；正确做法是保留目标内容后换回常规文件。
- **★晋升条目自带可检索元数据**：每条新晋升条目末尾带派生自候选的 note——**最多 3 个概念标签**（`<!-- trigger: 短语1, 短语2 -->`）与 **1–10 的 importance 有界值**。→ 判据：**元数据决定日后能不能被想起来**，等于给记忆写"检索把手"；没有 trigger 短语的条目只能靠全文匹配捞。
- **★合并是逐字节保留，不是重写**：巩固只对**显式声明 merge/supersede** 的条目生效，其余已标注条目逐字节不动。→ 判据：自动整理要"只在点名的条目上动刀"，否则每轮巩固都会静默改写旧结论。
- **★空扫描不算初始化完成**：本轮没有任何候选时只记一个完成状态、**不创建 memory/dreaming 文件**，所以新工作区的"首跑设置"并没有因此完成。→ 判据：**"跑了但没产出"不等于"跑通了"**，初始化判定要看有没有真的落盘。
- **提升层**：工作流（记忆巩固的写入与检索分离）＋可复用 Skill（派生层不进检索池的检查）。
- 判重：`meta/agent-evolution` r945B 讲 dreaming 的**三段职责**（light/REM/deep 唯一写出口）、前置像回滚与拒绝计数；本条讲**落盘位置与可检索性**（报告不索引、软链停晋升、元数据、逐字节合并、空扫描不算初始化），轴在落盘面不重叠。

## r1398B-3 · 会话变量是"跨轮持久层"，但它只给追加不给去重（来源：docs.dify.ai/en/cloud/use-dify/nodes/variable-assigner.md，5,612 B，2026-12-17 r1398B 实拉；逐串命中 `Workflow Variables exist only during a single workflow execution and reset when the workflow completes` / `Conversation Variables persist across multiple conversation turns within the same chat session` / `Operation Mode ... (overwrite, append, clear, etc.)` / `Append - Add a single element to the end of the array` / `Extend - Add all elements from another array of the same type` / `Remove First/Last - Remove the first or last element from the array` / `Array operations are particularly powerful for building memory systems, checklists, and conversation histories that grow over time`）

- **★两层状态要分清**：工作流变量只在一次执行内有效、跑完即重置；会话变量在同一 chat session 内跨轮存活。→ 判据：**"上一轮说的话这轮没了"先查写的是哪一层**，别怪模型记性。
- **★数组能力只有 追加/整段并入/删首删尾/清空**：`Append`、`Extend`、`Remove First/Last`、`Clear`，**没有按值删除、没有去重、没有按索引删**。→ 判据：官方把它推荐给"记忆系统/清单/对话历史"，但**追加型记忆必然重复堆积**；要在写入前用 LLM 抽结构化事实并按去重键判重，或保留 Clear + 定期重建。
- **★数字有算术模式、对象要固定结构**：Number 支持 `Arithmetic`（加减乘除当前值，适合计数器/进度），Object 的 `Set` 需手动定义结构。→ 判据：计数类状态别用字符串自增，用 Number + Arithmetic。
- **★持久化不等于可靠**：会话变量挂在 session 上，session 换 ID（或调用方没带）就是新状态，配合 `execution-intelligence` r1398A-3（会话 ID 由调用方填）要一起看。
- **提升层**：工作流（记忆状态机设计：写前去重、容量上限、清空时机）／模型（"记忆"应存结构化事实而非原始对话片段）。

## r1399A-1 · 记忆晋升的三道量化门槛与"写前重读"：默认只预览、来源先剔除、排名六信号（来源：docs.openclaw.ai/cli/memory.md，42,518 B，2026-12-17 r1399A 实拉；逐串命中 `--min-score <n>` 默认 `0.75` / `--min-recall-count <n>` 默认 `3` / `--min-unique-queries <n>` 默认 `3` / `--apply` preview only / `Entries with untrusted or system provenance are excluded before ranking, so they do not occupy preview limits or appear in promote-explain` / `Before writing, promotion re-reads the live daily note, so edits or deletions to short-term snippets since ranking are respected instead of promoting from a stale snapshot` / `recall frequency, retrieval relevance, query diversity, temporal recency, cross-day consolidation, and derived concept richness`）

- **★晋升不是"写过就算"，要过三个数**：加权得分 ≥ `0.75`、**被检索到 ≥ 3 次**（`min-recall-count`）、**来自 ≥ 3 个不同查询**（`min-unique-queries`）。→ 判据：一条只被问过一次的记忆不该进长期层；"记下来"与"值得长期留"是两道门。
- **★默认只预览，`--apply` 才写**：命令本身只输出候选，加 `--apply` 才追加到 `MEMORY.md` 并标记已晋升；`--include-promoted` 才把上几轮已晋升的再看一遍。→ 判据：自动整理默认"只出清单不动文件"，人工确认一次再落盘。
- **★排名看六项信号**：召回频次、检索相关度、查询多样性、时间新旧、跨天巩固次数、派生概念丰富度。→ 判据：判"值不值得留"不要只看重要不重要，要看**被用到的方式是否多样**——只在同一问法下被翻出来的条目，价值有限。
- **★先剔来源，再排名**：`untrusted` / `system` 来源的条目在排名前就被排除，因此**不占预览配额、也不出现在溯源解释里**；写入前再复核一次当前来源。→ 判据：不可信来源不许"挤掉"可信候选的位置；配额只给可信条目。
- **★写前重读当日笔记**：排名结束后、真正写入前，重读一遍当日短记——期间被改过或删掉的片段按最新内容处理，不从陈旧快照晋升。→ 判据：任何"先排名、后写入"的流程都要在写前重读一次源，否则会把已撤回的结论写进长期层。
- **判重**：本技能 r1395C-3 讲**落盘面**（报告不进索引、软链停晋升、条目自带 trigger/importance 元数据、逐字节合并、空扫描不算初始化）；本条讲**门槛与排名时序**（三个数值、预览/应用分离、来源先剔、写前重读），重叠 <35%，不重复 r945B 的三段职责。
- **提升层**：工作流（短期→长期的晋升判据与写入时序）／可复用 Skill（"记忆要不要晋升"的三问：被用过几次、问法是否多样、源还在不在）。


## §r1410C · 迁移适当加工 TAP：记得好不好，看编码和提取是否匹配（MI · 2026-12-17 实拉，≥5 独立域一手，3 独点；全文见 `references/r1410C_迁移适当加工TAP.md`）

- **独点1 · ★记忆不是只由加工深度决定，而是由编码与提取加工的匹配决定**：Morris/Bransford/Franks 1977（JVLVB 16(5):519-533）语义 vs 押韵任务交叉——标准再认中语义加工更好（LoP 效应），但换成押韵再认测验时押韵加工更好。判据：设计记忆/检索方案先问"将来怎么测/怎么提取"，按提取方式倒推编码方式；"加工越深越好"只在测验也采概念加工时成立。
- **独点2 · TAP 与加工水平/编码特异性三者的关系不是互斥**：Craik 2002 明说 TAP 是 LoP 的补充——初始加工决定所编码痕迹的质，深编码提供更大可用线索范围（Lockhart&Craik 1990 "robust encoding"），故匹配成立时深编码仍整体更优；TAP 与 Tulving&Thomson 1973 编码特异性同源（线索有效性=编码进痕迹的信息重叠量）。判据：深编码 + 匹配提取是最优组合，不可因 TAP 否定深度，也不可因深度忽略匹配。
- **独点3 · ★"匹配就够"是神话，线索过载与诊断性才是真门槛**：Nairne 2002 指出匹配本身不充分，线索须能把目标从竞争者中区分出来；Watkins&Watkins 1975 线索过载——一个线索关联项目越多，对任一项越无效。判据：给记忆/检索加线索先验"该线索是否只对目标唯一命中"，共享类别线索在小名单有效、名单变长即失效；教育含义——考什么就怎么学（应用题考应用就练应用而非背定义）。
> 来源：Morris, Bransford & Franks 1977 doi:10.1016/S0022-5371(77)80016-9（Loterre SKOSMOS 词条引文） · Wikipedia Transfer-appropriate processing（Morris1977 语义/押韵交叉、Schendan&Kutas ERP、deWinstanley&Bjork 生成效应） · HSM University《Encoding and retrieval》课程讲义（Morris1977 交叉、Nairne2002 神话、Watkins1975 线索过载、与编码特异性关系） · Redalyc《Levels of processing: the evolution of a framework》PDF（Craik 2002 补充论、robust encoding） · 科普中国《对应加工迁移理论》（Roediger&Blaxton 1987、内隐/外显分离、概念驱动vs材料驱动）。判重：迁移适当加工全库 0，四态=增。与编码特异性 r1275C/加工层次/生成效应分工。

## §r1413C · 单纯曝光效应 Mere Exposure（MI · 2026-12-18 实拉，≥6 独立域一手，4 独点；全文见 references/r1413C_单纯曝光效应.md）

- **★无强化也改好感、认得出非必要**：Zajonc1968 仅感知即提升态度；Kunst-Wilson1980 多边形闪 1ms 再认失败仍偏好熟悉侧；Bornstein1989 元分析 208 效应量 r≈0.26，未被认出刺激效应量 r≈.528 > 清楚认出 .140，再认准确率与效应强度负相关。
- **★倒 U 不是越多越好**：峰值约 10–20 次（Bornstein 均值 20.95），Montoya2017 268 估计确认先升后降；加工深度定曲线——5ms/浅加工单调上升，深加工转下行（中科院心理所），下行是习惯化+对照失新异。频次不是工程常数。
- **★复制危机是真边界**：Chow2022 四实验对面孔无效应、VanDessel2019 N=3623 只在 3 内隐指标中 2 项有、deZilva2013 连续闪光抑制隔离意识后效应消失（与 Bornstein1992 阈下更强冲突）；BE Lab 标 Mixed，无大样本预注册复制。结论=可见重复稳、不可见重复不可当定律。
- **★落点 Agent 记忆**：重复曝光改情感/熟悉通道（可无再认发生），不等于改事实记忆；反复出现的来源措辞抬主观可信度→事实核查须独立于熟悉感；初始厌恶者重复可能更厌恶。与启动效应/来源监控/CIE 同属熟悉绕过事实校准家族，本条补频次-偏好曲线与复制边界。
- 来源判重：Zajonc1968/Bornstein&D'Agostino1992/BE Lab 五 DOI/中科院心理所/Wikipedia/格致/京都大学。全库「单纯曝光」0 专节；与 r903C/r905C/r1410C 及豆包 r819C 闪光灯记忆异命题分工。

## r1435C-3 · 记忆的价值是"对下游任务的贡献"，并要给这份估值配一个可靠性评级

- **★价值的定义换成决策视角**：不按相关性/新颖性，而按**查询条件下对下游任务效用的贡献**去定义记忆单元的价值——同一段记忆在不同查询下的价值本就不同。
- **★估值不必再训练选择器、也不必 rollout**：用**轨迹接地（trajectory-grounded）**的值估计，直接从既有执行历史里归纳 Top-K 选择，低开销；可理解为"平均边际贡献"的近似。
- **★必须同时输出"这份估值可不可信"**：另外给一个**估值可靠性评估（VRA）**，量化"现有轨迹证据有多支持这个估值"——证据不足时估值只能当参考，不能当排序依据。
- **★训练任务上学到的价值能迁到结构匹配的新任务**：只用训练任务轨迹估出的值，在未见过的结构匹配任务上仍能有效选记忆（测试任务轨迹不参与估值）。
- **判据**：记忆检索/淘汰规则要写成"价值 = 对下游效用贡献"+"证据充分度"两栏；证据不足只降权，不直接删。**提升层**：模型（价值定义）／工作流（选择-评估配对）。**触发词**：decision value、轨迹接地、VRA、证据充分度、记忆估值、Top-K 记忆选择。
## r1437C-4 · "先把问题给模型"反而让它记得更少：选择性记忆要靠专门适配，不会自动出现（来源：arXiv 2612.25687，2026-12-16 提交，2026-12-19 r1437C 实拉；逐串判重 `selective memory` 0 · `2612.25687` 0）
- **★反直觉结果**：多文档问答里把问题放在上下文**之前**（直觉上"带着目标读"更好），RWKV-7 7.2B 与 Qwen3.5 0.8B **召回都更差**——状态压缩不会因为你知道问题就自动选择性保留。
- **★专门适配才出现选择性**：在 question-first 数据上做 LoRA，结果反转，且选择性保留在远超微调长度、甚至超出预训练窗口时仍有效；微调让状态的**写/擦/衰减**依赖问题相关性（论文称 selective memory）。训练时改变"问题可靠性"可调**选择性 vs 广度**的权衡。
- **判据**：指望"把目标塞在开头就能让模型记住该记的"是无依据的；对固定模型，靠**外部检索/结构化摘要**补，别指望上下文顺序。**提升层**：模型（记忆机制边界）／工作流（记忆装配方式选择）。
## r1438C-3 · 桌面记忆先量"哪种模态真有用"：屏幕与 OCR 单项最准，合并要分清重复/更新/复现（来源：arXiv 2612.29118《Quantifying Modality Contribution in Continuous User Memory》，2026-12-17 提交，2026-12-19 r1438C 实拉；逐串判重 `模态贡献` 0 · `proposition merging` 0 · `2612.29118` 0）
- **★四种桌面模态分开测**：屏幕像素、OCR 文本、无障碍树、交互元数据，单项与组合都测；结果 screen 与 OCR 单项最准最稳，组合要挑互补而非全上（全上更贵且不一定更准）。
- **★重复观测有三种含义，合并策略必须分开处理**：纯冗余（删）、更新（覆盖时间线）、周期复现（保留为行为模式）；用同一套合并规则会把"复发习惯"当噪声删掉。
- **★压缩目标是"够检索 + 随时间不膨胀"**：不是把轨迹原样存下来。
- **判据**：搭个人记忆摄取时先做模态消融，再谈合并；每条合并规则必须标明它处理的是冗余、更新还是周期。**提升层**：可复用 Skill（个人记忆摄取）／工作流（消融优先）。触发词：桌面记忆、模态消融、proposition merging、周期行为、记忆膨胀。
