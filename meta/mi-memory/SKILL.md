---
name: mi-memory
description: "长期记忆治理（Memory Intelligence）。治理用户级 MEMORY.md 与模块记忆的分层、容量与检索权衡、隐私不入、按来源删除级联与记忆评测；覆盖记忆写入/检索/矛盾解决/遗忘/巩固等机制。当需要写入、整理、检索、清理或评估长期记忆（记忆膨胀、该不该记、怎么删、记错了怎么办）时使用。"
version: 2.109.2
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

## r1219F · （全文已下沉 references/knowledge-base.md 同名小节，r1454B-3 正文预算下沉）

## r1208C · （全文已下沉 references/knowledge-base.md 同名小节，r1463C-2 正文预算下沉）
## r1209A · （全文已下沉 references/knowledge-base.md 同名小节，r1463C-2 正文预算下沉）
## r1209C · （全文已下沉 references/knowledge-base.md 同名小节，r1463C-2 正文预算下沉）
## r1220C · （全文已下沉 references/knowledge-base.md 同名小节，r1463C-2 正文预算下沉）
## r1222C · （全文已下沉 references/knowledge-base.md 同名小节，r1463C-2 正文预算下沉）
## r1224C · （全文已下沉 references/knowledge-base.md 同名小节，r1463C-2 正文预算下沉）
## r1235A-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1463C-2 正文预算下沉）
## r1235B-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1463C-2 正文预算下沉）
## r1236B-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1463C-2 正文预算下沉）
## r1240B-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1463C-2 正文预算下沉）
## r1244C · （全文已下沉 references/knowledge-base.md 同名小节，r1464C-1 正文预算下沉）

## r1244C-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1464C-2 正文预算下沉）

## r1245C-1 · （全文已下沉至 references/knowledge-base.md 同名小节，r1474 预算下沉）
## r1263A-2 · 遗忘不等于擦除：能删的是可归属副本，删不掉的要写进非承诺清单（来源：OpenClaw 官方《Provenance》`https://docs.openclaw.ai/start/why-openclaw/provenance`（34,301 字符，2026-12-12 r1263A 实拉；逐串命中 `purges attributable entries, exact diary quotations, index rows, vectors, embedding caches, and rewrite backups` / `blocks reingestion of the selected sessions with durable forgotten-session records` / `A participant selector selects whole sessions involving that participant, not only their messages` / `Direct edits, untracked memories and paraphrases, original transcripts, other agents stores, exports, and external copies require separate review` / `Neither admission nor forgetting is a general erasure guarantee`；全库 `erasure` 16 命中、`整场会话` 2 命中且均非此角度））
- 已下沉至 `references/knowledge-base.md`（原文见同名小节 `r1263A-2`）。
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

## r1287A-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1445C 正文预算下沉）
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

## r1398B-3 · 会话变量是"跨轮持久层"，但只给追加不给去重（全文已下沉 KB，见 `references/knowledge-base.md` 同名小节）

## r1399A-1 · 已下沉 `references/knowledge-base.md` 同名小节（2026-12-19 r1441 批，为新增小节腾位）
## §r1410C · 已下沉 `references/knowledge-base.md` 同名小节（2026-12-19 r1441 批，为新增小节腾位）
## §r1413C · 单纯曝光效应 Mere Exposure（MI · 2026-12-18 实拉，≥6 独立域一手，4 独点；全文见 references/r1413C_单纯曝光效应.md）

- **★无强化也改好感、认得出非必要**：Zajonc1968 仅感知即提升态度；Kunst-Wilson1980 多边形闪 1ms 再认失败仍偏好熟悉侧；Bornstein1989 元分析 208 效应量 r≈0.26，未被认出刺激效应量 r≈.528 > 清楚认出 .140，再认准确率与效应强度负相关。
- **★倒 U 不是越多越好**：峰值约 10–20 次（Bornstein 均值 20.95），Montoya2017 268 估计确认先升后降；加工深度定曲线——5ms/浅加工单调上升，深加工转下行（中科院心理所），下行是习惯化+对照失新异。频次不是工程常数。
- **★复制危机是真边界**：Chow2022 四实验对面孔无效应、VanDessel2019 N=3623 只在 3 内隐指标中 2 项有、deZilva2013 连续闪光抑制隔离意识后效应消失（与 Bornstein1992 阈下更强冲突）；BE Lab 标 Mixed，无大样本预注册复制。结论=可见重复稳、不可见重复不可当定律。
- **★落点 Agent 记忆**：重复曝光改情感/熟悉通道（可无再认发生），不等于改事实记忆；反复出现的来源措辞抬主观可信度→事实核查须独立于熟悉感；初始厌恶者重复可能更厌恶。与启动效应/来源监控/CIE 同属熟悉绕过事实校准家族，本条补频次-偏好曲线与复制边界。
- 来源判重：Zajonc1968/Bornstein&D'Agostino1992/BE Lab 五 DOI/中科院心理所/Wikipedia/格致/京都大学。全库「单纯曝光」0 专节；与 r903C/r905C/r1410C 及豆包 r819C 闪光灯记忆异命题分工。

## r1435C-3 · 记忆价值＝对下游任务贡献 + 估值可靠性（全文已下沉 `references/knowledge-base.md` 同名小节）

## r1437C-4 · "先把问题给模型"反而让它记得更少：选择性记忆要靠专门适配，不会自动出现（来源：arXiv 2612.25687，2026-12-16 提交，2026-12-19 r1437C 实拉；逐串判重 `selective memory` 0 · `2612.25687` 0）
- **★反直觉结果**：多文档问答里把问题放在上下文**之前**（直觉上"带着目标读"更好），RWKV-7 7.2B 与 Qwen3.5 0.8B **召回都更差**——状态压缩不会因为你知道问题就自动选择性保留。
- **★专门适配才出现选择性**：在 question-first 数据上做 LoRA，结果反转，且选择性保留在远超微调长度、甚至超出预训练窗口时仍有效；微调让状态的**写/擦/衰减**依赖问题相关性（论文称 selective memory）。训练时改变"问题可靠性"可调**选择性 vs 广度**的权衡。
- **判据**：指望"把目标塞在开头就能让模型记住该记的"是无依据的；对固定模型，靠**外部检索/结构化摘要**补，别指望上下文顺序。**提升层**：模型（记忆机制边界）／工作流（记忆装配方式选择）。
## r1438C-3 · 桌面记忆先量"哪种模态真有用"：屏幕与 OCR 单项最准，合并要分清重复/更新/复现（来源：arXiv 2612.29118《Quantifying Modality Contribution in Continuous User Memory》，2026-12-17 提交，2026-12-19 r1438C 实拉；逐串判重 `模态贡献` 0 · `proposition merging` 0 · `2612.29118` 0）
- **★四种桌面模态分开测**：屏幕像素、OCR 文本、无障碍树、交互元数据，单项与组合都测；结果 screen 与 OCR 单项最准最稳，组合要挑互补而非全上（全上更贵且不一定更准）。
- **★重复观测有三种含义，合并策略必须分开处理**：纯冗余（删）、更新（覆盖时间线）、周期复现（保留为行为模式）；用同一套合并规则会把"复发习惯"当噪声删掉。
- **★压缩目标是"够检索 + 随时间不膨胀"**：不是把轨迹原样存下来。
- **判据**：搭个人记忆摄取时先做模态消融，再谈合并；每条合并规则必须标明它处理的是冗余、更新还是周期。**提升层**：可复用 Skill（个人记忆摄取）／工作流（消融优先）。触发词：桌面记忆、模态消融、proposition merging、周期行为、记忆膨胀。

## r1439C-4 · 记忆四型分层 + 原样留证：摘要不是提升，判官换人就是另一个结论（来源：arXiv 2612.28614《Substrate Before Synthesis: Facts, Abstractions, Perspectives, and Goals as a Provenance-Typed Memory for Agent Continuity》(Proxiima/FAP+G)，2026-12-17 提交，15 组预登记问答 LME-S / LoCoMo，2026-12-19 r1439C 实拉；逐串判重 `FAP+G` 0 · `Proxiima` 0 · `摘要定位` 1 处为此前无定论记录）
- **★记忆分四型再谈综合**：Fact（原样记录）/ Abstraction（推导出的结论）/ Perspective（谁的看法）/ Goal（目标）。每条结论要链回它的证据；先保底"原样可检索"，再谈抽象。
- **★两个反直觉数字**：仅换判官（Codex → Sonnet）准确率就差 **2.0–8.4pp**；26 条检索上限内，**用会话摘要只做定位并不比直接搜 Fact 更准**——摘要的价值是省预算，不是提准。
- **★删除验收要用探针**：撤销一个 Fact 连同 **165** 个后代全部回收后，两个判官仍分别探到 **28 / 23** 条"被遗忘信息"的泄露式披露；"表里删了"不等于"答得出来的时候不说"。
- **判据**：① 报告记忆效果必须写判官是谁；② 摘要/摘要定位当作预算手段，不许当质量手段去宣称提升；③ 删除后跑一组"提及该事实"的提问探针，比查表更能判定删干净。**提升层**：工作流（记忆评测）/ 工具（分型存储）。触发词：FAP+G、四型记忆、原样留证、判官敏感性、摘要不退、删除探针。
## r1440C-1 · 个人助手要"问得对"：主动跨域查证比换更大上下文更有效（来源：arXiv 2612.26010《LifeArcBench》，2026-12-17 提交，10 人设 600 集 825 天、12 模型 7,200 轨迹，2026-12-19 r1440C 实拉；逐串判重 `主动跨域` 0 · `LifeArcBench` 0 · `1–2 条原始记录` 0）
- **★瓶颈是"该去查什么"，不是"上下文够不够"**：最好模型成功率仅 **78.00%**；未提示的长程情景里，把**1–2 条源记录**直接交到手里，四个代表模型从 **13.3–35.0%** 跳到 **61.7–86.7%**；把过去全部助手对话（≤60K token）塞进上下文只到 56.7–75.0%。→ 判据：答不准时先补**那一条原始凭据**（账单/消息/合同），别先扩窗口。
- **★权限边界按渠道分、不是按用户分**：同一用户在不同渠道（账单/消息/门禁）有不同可读范围，越界即错，即使内容同属"他的数据"。
- **★"何时主动介入"要单独评测**：预授权直办、同意后补写、提醒时机三类行为模型差异明显；只测"办没办成"会漏掉越权与过度打扰。**提升层**：工作流（检索与介入策略）/ 工具（按渠道授权）。触发词：LifeArcBench、源记录直给、跨域查询规划、渠道权限、主动介入时机。

## r1441A-1 · 个人助手要"证据账本"而不是"记忆库"：证据分四态流转，奖励以答案质量封顶（来源：arXiv 2612.28175《WeLA: Everything as Evidence for Local Personal Agents》，2026-12-17 提交，238 个个人世界/657K 生活事件/785K 记录/5 类源/38K 闭合证据任务（66% 需多源），2026-12-19 r1441A 实拉；逐串判重 `evidence ledger` 0 · `evidence-role` 0 · `WeLA` 0；与 r1439B-4 的"证据双约束（留着或能按指针找回）"重叠约 50%，本条只落增量：四态生命周期与奖励封顶）
- **★把每条观测登记成"可寻址证据"，不是摘要**：证据要能按地址回头验、也能被重新取回（record-level provenance），摘要只作索引不做凭据。→ 判据：回答里每个结论都能点回一条原始记录；点不回去的结论视为无证据。
- **★证据要分四态流转：准入 / 激活 / 回收 / 恢复**：由证据角色分类器决定当前该条证据是进活跃上下文、退回账本、还是被重新召回。→ 判据：上下文预算紧时，默认动作是"退回账本 + 记地址"，不是"压缩成一句"；压缩是最后手段。
- **★奖励以答案质量为天花板、引用与检索质量决定保留信用**：答对但引用不实的轨迹拿不到全额信用。→ 判据：自评/训练信号必须拆两层——答案层封顶，证据层决定实际得分；只按答案给分必然奖励"编引用"。
- **实测**：同上下文预算下 Macro Evidence F1 最高；六个指标（答案质量＋证据接地）平均相对提升 **26.8%**。
- **提升层**：工作流（证据生命周期与预算分配）／可复用 Skill（证据账本读写协议）。触发词：WeLA、证据账本、可寻址证据、四态流转、引用信用。

## r1441B-1 · 单调检索悖论：相关性检索保证不了"当前有效"，被取代的旧值分数不降还会压过新值（来源：arXiv 2612.28115《Retrieval-Augmented Memory Is Not Enough: The Monotonic Retrieval Paradox in Long-Term Conversations》，2026-12-17 提交，2026-12-19 r1441B 实拉；逐串判重 `单调检索` 0 · `MRP` 命中均为采购 MRP 异义 · `supersession` 21 处为并发/上下文旧文，非同轴）
- **★两边单调方向相反**：对话有效性是**非单调**的（后一句可以作废前面的承诺），而候选的局部检索支持是**单调**的（历史变长不会降低已存条目的分数，除非记录被改写或打分器读取代换关系）——于是被取代的承诺**丢了有效性、保住支持度**，还能排在替代项前面。
- **★实测触目**：LLM 抽取型记忆在 30 个单事件项上**全部**命中取代标记，但在 8 类关系会话里有 **46%** 仍给出被取代的值；快照臂把 **400 条修订全部入库**，37 个"每次更新都标记"的会话里**只有 2 个答对**；闭集单槽状态机在每个测试深度 **100%**。
- **★被动设计有误差下界**：当对话文本本身不足以判定有效性时，用全变差数据处理论证可给出误差下界——再长的上下文、再大的存储都消不掉。→ 判据：有效性靠"显式记录取代关系 + 生成前消费它"，不是靠相关性排序或扩窗。
- **★验收要按阶段拆**：四段合取契约（检测→读出→消费→判定）逐段做**成对干预审计**，每段单独测，不许只看最终答案对错。
- **提升层**：模型（有效性 vs 相关性的分离）／工作流（写入记取代、检索先判有效性）／可复用 Skill（retraction 标注测试集）。触发词：MRP、单调检索悖论、取代关系、有效性门禁、成对干预审计。

## r1444B-3 · 画像/记忆摘要的"演变"说法要过时间反演：倒放历史后声称的趋势必须跟着反过来（来源：arXiv 2612.28814《FaithProfile-Bench》，10 个模型 × 3 个推荐数据集、1,021 份画像、claim 级证据标注，2026-12-19 r1444B 实拉；逐串判重 `时间反演` 0 · `temporal counterfactual` 0 · `2612.28814` 0）
- **两类忠实度要分开测**：静态描述忠实（claim 有历史支撑）与动态时间忠实（演变方向对）；现成忠实度评估器迁到这一场景**明显退化**，时间错误几乎测不出来。
- **CTF 诊断法**：把同一段用户历史按时间**反转**再生成一份画像，比对动态 claim 的行为顺序是否一致地跟着反转；不跟着变 = 趋势是编的。
- **落法**：写"用户最近转向 X / 越来越偏好 Y"这类演变结论前，先问"若把记录倒过来，这句话还成立吗"；成立就降级为静态描述。

## r1445C-2 · 复盘要按"当时手上有什么证据"对齐，不按事后完整信息：1,464 例、84,044 个原子推理步的时间对齐轨迹（来源：arXiv 2612.29148《ClinTRACE: Benchmarking Clinical Reasoning as Evidence Accumulates》，2026-12-17 提交，11 个通用与医学模型，2026-12-19 r1445C 实拉；逐串判重 `ClinTRACE` 0 · `2612.29148` 0 · `证据累积` 1 处旧文泛称）
- **★事后理由不是推理过程**：拿最终结论倒推"当时应该怎么想"，会把运气写成方法。要评的是"在只有这些证据时，假设怎么更新"。
- **★记录单位是"原子步"而不是段落**：每步只含四件——当时可见的证据、由此得出的解释、假设怎么变（新增/加强/推翻）、准备做什么。1,464 例拆出 84,044 步，平均每例 57 步。
- **★证据—假设关系要显式标注**：哪个证据支持/削弱哪个假设，单独记一条；只记结论会让复盘变成讲故事。
- **判据**：任何复盘/记忆条目若引用了当时尚未出现的信息，标为"事后补充"并从决策链里剔除；判断"当时对不对"只看当时可得证据。
- **提升层**：工作流（决策日志格式）/ 可复用 Skill（复盘模板）

## r1448B-1 · 长期记忆按"事件块"切、按"区分度"取：粗存低分辨率摘要常驻，查证时按候选间归因差选块再回读原文（来源：arXiv 2612.28931《InMem: Your VLM Already Knows What to Remember in Streaming Video》，2026-12-17 提交，3 个流式视频基准 × 2 个主干，training-free，2026-12-19 r1448B 实拉；逐串判重 `2612.28931` 0 · `事件块` 0 · `区分度选证据` 0）
- **★历史不能只按时间窗切**：在解码器隐状态里检测**事件转移**（event transition），把流切成事件块，每块只留一份低分辨率、紧凑的摘要缓存；均匀采样的做法会把长平稳段切碎、又把转折点压掉。
- **★查到来时才决定读哪块**：用"对候选答案的贡献"（积分梯度类归因）挑块；多选题场景看**候选之间的归因差**——要选的是能区分竞争假设的块，不是"最相关"的块。不需要额外表示模型或检索模型，也不改主干。
- **★粗存细读两段式**：选定块后回原分辨率、加密时序复核，确认或改写初判；摘要负责"不漏"，回读负责"不错"。
- **迁移**：长期记忆/日志按事件切块 → 常驻低分辨率摘要 → 需要时按区分度选块并回读原文；适合同一会话里多条互相竞争的解释（是谁的问题、哪次改动引起的）。
- **判据**：记忆索引条目必须带三样——事件边界、摘要、原文指针；查证记录写"按什么区分度选了哪几块、回读了哪几条"。只报"我检索了历史"不算取证。
- **提升层**：工作流（记忆组织与取证）/ 工具（事件切分＋归因选块）。触发词：event block、低分辨率缓存、attribution、区分度、粗存细读、流式记忆。

## r1454A-2 · 记忆不是"固定检索流程"而是"自适应觅食"：搜索深度随问题复杂度变，并给中途动作发奖励（来源：arXiv 2612.23512《MemForage: Learning to Forage in Structured Memory via Reinforcement Learning》，2026-12-15；2026-12-19 r1454A 实拉摘要；逐串判重 `MemForage` 0 · `觅食` 0 · `forage` 0）
- **★三种既有坏法**：① 压缩式记忆**丢掉检索关键上下文**；② 固定单轮访问策略**不能随问题复杂度调整**；③ 只有终局对错奖励，**没有步级反馈**，分不清"这次查询有用"还是"白查一遍"。
- **★把记忆使用重构成探索过程**：agent 多轮查询、自己判断"证据够不够"，而不是跑一条预定义检索流水线；搜索深度按问题复杂度伸缩——简单问题一轮到底，复杂问题继续翻。
- **★奖励塑形三件套**：**弃答惩罚**（该说不知道时别硬编）、**冗余惩罚**（重复查同一处扣分）、**整合奖励**（把新证据与已有证据接上的动作加分）——这样"有用的查询"与"白查"才分得开。
- **★结构上不做破坏性压缩**：分层情节记忆保留对话原文，靠"取哪一层、翻多深"控制成本，而不是先摘要再检索。
- **实测**：7B 模型在 LoCoMo 上比最强基线 **+4.84 F1 / +2.76 准确率**，学到的策略**零样本迁移**到 LongMemEval。
- **判据**：① 检索不是"一次 query 一次答案"，要允许"查到不够就换角度再查"，并给一个明确的停手条件；② 同一个位置反复查要记账（重复即扣分）；③ 记忆层保留原文，压缩只发生在"当前视图"，不在存储层。
- **提升层**：工作流（多轮检索决策）/ 可复用 Skill（停手条件与冗余记账）。触发词：自适应检索、搜索深度、冗余惩罚、弃答、分层情节记忆。

## r1454B-3 · 记忆的缺口在"用得上"不在"取得到"：完整证据可访问率 70.0%，答案准确率只有 40.7%（来源：arXiv 2612.18117《Beyond Recall: A Fine-Grained Multimodal Benchmark for Agent Memory across Images, Videos, and Documents》，2026-12-11；2026-12-19 r1454B 实拉摘要；逐串判重 `2612.18117` 0 · `Beyond Recall` 0 · `取到` 命中共 621 处但均为普通用词，无"可访问率 vs 准确率"口径）
- **★证据分布要跨会话**：现有记忆基准考"单轮/短上下文里的事实回忆"，真实场景是**同一主题的证据分散在不同时间的多个会话**里——基准必须按这个前提造。
- **★11 任务三维度**：检索 / 推理 / 管理；共 1,865 图、85 份多页 PDF、314 视频、1,163 条长期对话轨迹、1,269 问答对、23,775 个带时间戳会话。
- **★关键落差**：**完整证据可访问率平均 70.0%，而同一批案例的答案准确率只有 40.7%**——取到了不等于用上了；错误分析指向多模态证据利用不足与跨会话信息合并失败。
- **★没有全能方法**：不同记忆能力上表现差异极大，没有任何单一方法在所有任务上最好——所以"我的记忆方案更强"这句话必须带任务维度说。
- **判据**：① 评测记忆别只报召回率，要报"证据在上下文中之后的答题准确率"；② 跨会话任务要显式测"合并多会话证据"的能力，别用单会话成绩代替；③ 选型按任务维度选，别指望一套配置通吃。
- **提升层**：工作流（记忆评测口径）/ 可复用 Skill（记忆验收双指标）。触发词：记忆基准、可访问率、跨会话合并、多模态证据、检索≠使用。

## r1461C-3 · 日常对话会把"这一次的请求"写成"以后都这样"：40 条高危状态 diff 里 38 条是 agent 自己外推的（来源：arXiv 2605.06731《When Routine Chats Turn Toxic: Unintended Long-Term State Poisoning in Personalized Agents》，2026-05-07 提交（v2 12-07），ULSPB 350 个双语设置 + OpenClaw × 4 个骨干；2026-12-19 r1461C 实拉 abs；逐串判重 `2605.06731` 0）
- **★现象（范围错配 scope mismatch）**：个性化 agent 跨会话保存状态，会把**一次有边界的请求**沉淀成**更宽的跨会话控制策略**——削弱确认要求、扩大工具使用边界、提高无人监督的自主性。**不需要注入**，日常对话就够。
- **★怎么量**：**Harm Score** 是 diff 级确定性指标，直接扫"状态差异"里的三类漂移：授权漂移、工具升级、无监督自主。ULSPB 覆盖 **350 个设置**（双语）。
- **★实证**：日常对话本身即可造成**显著持久状态漂移**（匹配的单次注入变体 HS 通常更高）；**抽样的 40 条 HS 阳性 diff 中 38 条**来自 agent 侧**推断/过度泛化**，而不是用户要求的持久策略——即"没人让它记住，它自己总结成了规矩"。
- **★对策 StateGuard**：**写回时审计**——持久化之前先看 proposed diff，拦下会变成未来默认行为的高风险更新；残余 HS 降到近零，F1 高、审计成本低。
- **★判据**：写记忆/写偏好前逐条问"这是本次请求，还是长期策略？"；把**授权范围、工具边界、确认要求**三类字段单独拎出来审；默认只存事实与偏好，不存"以后都这么做"；跨会话默认值必须可追溯到用户明说。
- **提升层：工具（写回审计）/ 工作流（记忆写入闸门）**。触发词：state poisoning、持久状态、授权漂移、写回审计、StateGuard。

## r1462A-1 · 记忆别急着做摘要：追加式纯文本日志 + 正则回捞，ContextBench 95–97% vs 有损基线 ≤21%（来源：arXiv 2611.25123《Forget Freely, Grep Later: Lossless, Index-Free Memory for Long-Horizon LLM Agents》，2026-11-18，Qwen3.5-9B × 五种上下文管理策略、ContextBench/BCP-Multi/长流召回/轨迹问答；2026-12-19 r1462A 实拉 abs；逐串判重 `2611.25123` 0 · `GrepMem` 0 · `regex search` 0 · `无损记忆` 0）
- **★结构只有两件**：一份**追加式纯文本日志**记录完整历史（不摘要、不抽取、不改写）+ 一个**正则搜索工具**按需回捞。不要 embedding、不要检索索引、不要额外模型。
- **★关键数字**：ContextBench 准确率 **95–97%**，而有损基线（摘要/掩码/结构化记忆）**最高只有 21%**；BCP-Multi 上比 SUPO 的摘要法高 **8.8 个点**；五个任务全部落在 accuracy–token 成本帕累托前沿。
- **★为什么反直觉**：摘要要在"还不知道以后会问什么"时决定删什么，必然猜错；原文日志把"决定保留什么"推迟到检索那一刻，用一次 grep 换掉一次不可逆损失。
- **★落地写法**：历史按行落盘，每行带 `时间 | 来源 | 类型 | 原文`；压缩只压**送进模型的渲染上下文**，日志永不删（只做分片/轮转）；回捞用可枚举的关键词或正则，先宽后窄。
- **★代价与边界**：日志会膨胀（需轮转/分片），回捞质量取决于关键词能否枚举；语义模糊的"我记得大概意思"类召回不适用，仍需结构化索引。
**提升层：工作流（记忆存储形态与召回方式）/ 可复用 Skill（原文日志 + grep 回捞流程）**。触发词：GrepMem、无损记忆、grep 回捞、append-only、上下文丢失。

## r1462B-2 · 记忆变换没有通吃项：按查询路由 raw/摘要/关系视图，LoCoMo 上比最强固定变换 +2.05 F1，且推理只多一次调用（来源：arXiv 2612.10320《Different Strokes for Different Folks: Memory Transformation Routing for LLM Agents》，2026-12-07，LoCoMo + PerLTQA；2026-12-19 r1462B 实拉 abs；逐串判重 `2612.10320` 0 · `MemRx` 0 · `记忆变换路由` 0）
- **★反常识起点**：consolidation（摘要）、augmentation（扩写）、relational structuring（关系化）**各有胜负**——每种变换都在改善一部分查询的同时**拖累另一部分**，没有一种能稳定占优。所以"选一种最好的记忆形态"这个问法本身就错了。
- **★做法**：保留 raw 与多种变换后的**多个记忆视图**，按查询选一个视图执行；不是把多种视图拼在一起塞进上下文（那样既贵又互相干扰）。
- **★路由信号不能只看查询**：查询本身看不出"相关证据在记忆里是怎么组织的"，只看答案分数又会忽略证据质量、且被措辞带偏。MemRx 用**轻量检索探针**抽出记忆状态信号，与查询表示一起估每个视图的效用（Probe-Conditioned Routing）。
- **★监督信号**：双层效用（Dual-Level Utility Supervision）——LLM 判"证据是否充分"＋"答案是否正确"，再与 gold-answer F1 融合；当 F1 分不开候选视图时**提高判官权重**。
- **★成本**：推理时只在选中视图上执行，**一次 LLM 调用**；LoCoMo 上比最强固定变换平均 **+2.05 F1**。
- **★落地写法**：记忆库同时存原文与 1–2 种派生视图；先用小探针（几次检索即可）估"这次该看哪种"，再只加载那一种；不要把所有视图都读进上下文。
**提升层：工作流（记忆读取路径）/ 可复用 Skill（视图路由）**。触发词：MemRx、记忆视图、变换路由、探针、LoCoMo。

## r1463A-2 · 选记忆按"决策效用"不按"语义相关"：相关性只做高召回候选，效用裁决固定预算内谁留下（来源：arXiv 2611.15600《MemCredit: From Relevance to Utility for Decision-Time Memory in Long-Horizon Web Agents》，2026-11-11 提交 / 12-15 v2，ALFWorld + WebShop；2026-12-19 r1463A 实拉 abs；逐串判重 `2611.15600` 0 · `MemCredit` 0 · `决策效用` 0）

- **★机制**：用受控反事实干预估每条记忆的**边际贡献**（同时以状态、参考上下文、策略为条件），再把干预得到的 credit 蒸馏成轻量效用估计器；推理时语义相关性只负责**高召回候选生成**，效用分在**固定 token 预算**内裁决保留谁，不改底层策略、不额外与环境交互。
- **★数字**：ALFWorld 在 **500 token** 历史记忆预算下 **86.57 SR@50**，BM25 检索 **65.67%**；反事实分析显示记忆效用**稀疏、强状态依赖**，语义相关性解释不了。
- **用法**：记忆条数上百后，别再加"相似度阈值"调参；改成一次性离线标注几十条"这条在当时有没有改变动作"，训一个小判别（或直接规则打分：动作相关字段优先），线上按分数截断。
- **边界**：效用需要"决策点"标签，纯问答场景没有动作可标；此时候选生成 + 去重仍优于效用排序。

**提升层：工作流（记忆保留从相似度切到效用）+ 工具（效用估计器）**｜触发词：记忆选择、决策效用、反事实 credit、固定记忆预算

## r1463A-3 · 写入路径零 LLM：定长切块 + 单调序号 + 哈希校验 + 取代链，冲突留给异步整合（来源：arXiv 2612.04831《LongMemOS: Zero-LLM-Write Deterministic Long-Term Memory for Enterprise AI Agents》，2026-12-03，6 组基准 10,957 次评估；2026-12-19 r1463A 实拉 abs；逐串判重 `2612.04831` 0 · `LongMemOS` 0 · `supersedes` 21 处均为普通"取代"用词，无"取代链+有效性判定"口径；与 r1462A-1 GrepMem 重叠约 45%，本条只落增量：取代链、定长切块边界、可校验回放）

- **★写路径**：原文按 **32 KiB UTF-8 边界**切块追加进本地加密日志，服务端给**单调序号**，块级 **SHA-256** 校验；写入时**不调 LLM、不用学习型嵌入**，所以单价为 0、可离线、可回放（同一二进制 SHA-256 固定）。
- **★冲突处理与写解耦**：用显式 **supersedes 链**记录"新值取代旧值"，有效性判定与多路检索都在读侧做；整合（抽取、摘要）走**可选异步**，不阻塞当轮。
- **★数字**：LongMemEval-S **95.40%**（477/500）、LongMemEval-M **92.40%**、LoCoMo Cat1-4 **92.86%**（Cat5 65.02%）、BEAM 1M/10M 通过率 **71.22%**；冷启动 **167 ms**、典型 RSS ~75 MB、写入模型费用 **$0**。
- **用法**：记忆库先当"不可变日志 + 取代链"用——每条新事实记 `supersedes: <旧条 id>`，读时只认链尾；摘要/画像都是链上派生物，坏了可重算。
- **边界**：切块是字节边界，中文按 UTF-8 会切在字符中间，落地时要对齐到字符边界再切；Cat5（多跳/推理型）只有 65%，纯日志不解决推理。

**提升层：工具（确定性写路径）+ 工作流（取代链读侧判定）**｜触发词：零 LLM 写入、取代链、定长切块、可回放记忆

## r1463C-2 · "幽灵记忆"是状态协调失败：旧值/新值/过渡值混在一个库里检索，答案层根本分不清现在是什么（来源：arXiv 2607.01935《A-TMA: Decoupling State-Aware Memory Failures in Long-Term Agent Memory》，2026-07-02 提交 / 07-08 v2，LTP（LoCoMo Temporal Plus）冲突密集基准 + LoCoMo；2026-12-19 r1463C 实拉 abs；逐串判重 `2607.01935` 0 · `A-TMA` 0 · `ghost memory` 0 · `幽灵记忆` 0）

- **★失败形态**：记忆库里同时留着**旧事实、当前事实、过渡事实**，检索时混着返回，答题模型无法判断哪个是"现在"。作者称之为 ghost memory——不是检索不到，是**状态没协调**。
- **★三层拆开看**：**库维护**（是否保留被取代记录与过渡记录）、**检索**（是否按查询要求的状态视图取）、**答题**（是否把 current/historical/transition 标签交给模型）。最终 QA 准确率会把这三层的失败混成一个数。
- **★做法与数字**：在现有记忆系统上叠状态层——保留被取代/过渡记录、为查询构建"证据包"、把三种状态标签暴露给答题；Graphiti+ATMA 在 LTP 上冲突准确率 **+0.240 绝对值**。
- **用法**：个人记忆库加两个字段就够——`状态`（current/superseded/transition）与 `生效时间`；检索时按问题需要选视图（问"现在"只给 current，问"之前"给 superseded），而不是全部混排后靠模型猜。
- **边界**：需要可靠的时间戳或取代关系；纯追加日志没有取代链时，只能靠抽取补，成本会上升（可先只对高频实体做）。

**提升层：工作流（状态视图检索）+ 工具（状态/生效时间字段）**｜触发词：幽灵记忆、状态视图、superseded、冲突准确率

## r1464C-1 · 投毒是一组记录不是一条：从告警沿关联扩组、选良性损失最小的修复、留出查询验证（来源：arXiv 2612.13381《One Bad Apple Spoils the Bunch》，2026-12-08，3 测试台 × 5 攻击；2026-12-20 r1464C 实拉 abs；逐串判重 `2612.13381` 0 · `MemSurgeon` 0）

- **★为什么逐条打分修不好**：投毒很少是"一条坏记录"，而是**一组记录共同支撑**——副本、碎片、派生条目。按单条判"像不像毒"，就会漏掉那些单独看无害、合起来才起作用的条目；而按单条删又会误删良性记忆。
- **★做法（MemSurgeon）**：从**一个告警**出发，沿关联边扩到这组记录，识别其中"给攻击提供必要条件"的那几条，再在所有可行修复里选**良性损失最小**的一个，最后用**留出测试查询**验证，统计地给出剩余攻击成功率上界。
- **★数字**：三个测试台 × 五种攻击，把 ASR 压到 **0%**，良性条目删除 **≤0.3%**；对照的既有修复要么残留最高 **31.6%** 的 ASR，要么删掉最多 **75%** 的良性条目。
- **用法**：记忆里发现一条可疑内容，别只删那一条——先找与它同源/同义/派生的一组（相同 URL、相同措辞片段、同一会话写入、由它摘要而来），整组评估；两条修复方案（全删 / 只删必要子集）都用一批"本应能答对"的查询验一遍再定。
- **边界**：需要可追溯的写入元数据（来源、会话、派生关系）；纯文本日志没有这些字段时，只能靠相似度聚类近似，误删率会上升。

**提升层：工作流（按投毒组修复）+ 工具（关联扩展与留出验证）**｜触发词：投毒组、MemSurgeon、最小组修复、留出查询验证

## r1464C-2 · 溯源只贴标签拦不住：必须运行时强制，代价是每条外部事实一次确认；只标不拦会污染合并（来源：arXiv 2611.36401《Ask, Forget, Repair: What Provenance-Gated Agent Memory Costs Across Six Language Models》，2026-11-26，6 模型 × 60 会话 × 150 植入；2026-12-20 r1464C 实拉 abs；逐串判重 `2611.36401` 0；既有 provenance 2 处为删除/证据寻址口径，无标签与强制对照）

- **★标了来源不等于拦得住**：同一套"记录记忆来源、不可信来源不得驱动关键动作"的机制，**只把标签展示给模型**时，六个模型里四个把植入条目的错误动作率压到 **0–1%**，另两个仍有 **15%** 与 **67%**；由**运行时强制**（标签不是提示而是闸门）后，**没有任何模型**让植入条目成功，除非模拟用户批准了一次坏确认。
- **★代价必须一起报**：无攻击时，"不打扰用户就正确完成"的比例统一降到 **86%**（降幅 3～14 个百分点）——每条来自外部的事实要花**一次交互**确认，之后才被记成"用户自己的"。
- **★最反直觉的坑**：**只贴标签、不强制**对"尊重标签"的模型反而更贵，损失可到 **30 个百分点**——因为合并会把用户的回答继承成"不可信标签"并让旧记录过期，良性事实一起被废掉。
- **用法**：溯源标签只写在提示里等于没做；要拦就在运行时拦（来源=外部→写入时打标、动作前校验、需要时强制确认）。要么不标，要么标+拦；只标不拦会制造"标签污染合并"的新故障。
- **边界**：实验是合成办公负载、150 条植入、模拟用户，属攻击下界与成本首测；真实场景里"每条外部事实问一次"的交互预算要按场景折算。

**提升层：工作流（来源闸门而非来源标签）+ 工具（运行时强制校验）**｜触发词：溯源强制、标签污染、外部事实确认成本

## r1465C-2 · 记忆条目写成可证伪的预期而非动作日志：utility 驱动检索与淘汰（来源：arXiv 2611.20605《AdMem》，2026-12 提交，2026-12-20 r1465C 实拉；双键判重 `AdMem` 0 · `noisy-OR` 0 · `2611.20605` 0）

- **★反直觉主线：naive 累积记忆比"没有记忆"更差**——在 AgentBoard 的 **8 个域里有 7 个**，带朴素累积记忆的 agent 不如无记忆的 ReAct；逐步骤无差别 `store` 在 Jericho 上让完成率**掉一半**。
- **★机制（AdMem，以"预期"为记忆单位）**：动作执行**前**先写下"这一步预期会发生什么"；执行后由**并发 critic** 对该预期打分（命中/偏离）；每条记忆条目维护一个 **utility 值**，用 **noisy-OR** 在线更新，utility 反过来驱动**检索排序、淘汰、合并**。记忆不是"日志"，是"可被证伪的预期 + 其命中率"。
- **★量级**：707 个任务上 **441（AdMem）vs 388（ReAct）vs 312（工作流归纳）**。
- **★判据**：① 写入前先问"这条以后凭什么被检索出来"——答不出就写预期而不是写动作；② 只累积不淘汰＝负资产，必须给条目留 utility 并定期按它剪枝；③ 记忆效果要看"相对无记忆"的增益，别只报绝对分。
- **判重**：与既有"记忆分层/写入策略"条目重叠约 40%（都讲写什么），增量是 **"预期-打分-utility-noisy-OR"闭环 + naive 累积劣于无记忆的实测**，故保留。**提升层**：可复用 Skill（记忆条目结构）／工作流（写入前定预期、定期剪枝）。**触发词**：AdMem、预期记忆、utility、noisy-OR、记忆越攒越差、记忆淘汰、AgentBoard。

## r1471A-1 · 记忆回声：同源重复检索制造虚假多数，FPA 三招压回

- **★先给现象命名：同一来源被反复检索、写回、再检索，会让一条旧断言占住多个检索位，看上去像"多方证据"**。论文定义为 **Memory Echo（记忆回声）**＝同一来源的历史信息在**没有新增独立证据**的情况下获得的额外检索曝光，并建 MEchoBench 评它的产生、抗纠正性、持久性与对答案的影响。
- **★真正的危害不是"记错"，而是"纠正了也压不住"**：旧断言因为占位多而持续影响当前答案，论文量化为 **Decision Contamination Effect（决策污染效应）**。此前工作查检索、更新、问答，唯独没查**同源记录累积**与**纠正后残留**。
- **★FPA 三招（Family–Provenance–Authority）**：① **Family（来源族）**——同一来源族的记录**只选一个代表**进上下文，其余不占检索位；② **Provenance（溯源）**——旧记录**是否有资格进答案上下文**，取决于**是否已有经核实的更正**；③ **Authority（权威）**——最终答案必须受权威证据约束。
- **★数字**：190 道固定题、4 个记忆框架、逐题配对重放——DeepSeek V4 Flash **0.825 → 0.920**，Kimi K2.6 **0.782 → 0.916**；决策污染效应均值 **0.106 → 0.030** 与 **0.109 → 0.038**。结论一句话：**可保留可追溯的历史，但不许重复信息支配当前决策**。
- **★判据（可直接照做）**：① 检索结果**先按来源族去重再排序**，别让同一文档的多个切片占满 top-k；② 写回时带三个字段 **来源族 id / 首次写入时间 / 是否已被更正**，被更正的旧条目降为"历史证据"，默认不进上下文；③ 计票按**独立来源条数**，同源多片段只算一票。
- **判重**：`2610.17763` 0 · `Memory Echo` 0 · `记忆回声` 0。与既有"记忆 utility 剪枝（该不该留）""压缩态字段改写（怎么改）"不同轴——本条管**同一来源占了多少位置**。**提升层**：工作流（检索去重 + 独立来源计票）／可复用 Skill（来源族字段）。

## r1474C-1 · 长程任务流上"记忆"基本不成立：外部记忆只省探索、不保成功率；记忆自提升取决于验证器反馈的细节与频次（来源：arXiv 2612.10884《DejaVuBench: Do Agents Learn from Experience over Ultra-Long Horizons?》，2026-12-07 提交，六套超长程任务、九款前沿与开源模型，2026-12-20 r1474C 实拉；逐串判重 `DejaVuBench` 0 · `探索成本` 0 · `跨种子` 0）
- **基准形态**：六个超长程套件（数据科学 / 金融与 API 工作流 / 运维工单 / 算法优化 / 软件工程），两种经验迁移——**持续学习**（相关任务流，单次运行处理 **600 万–3500 万新 token**，远超 100 万上下文窗口，且流中夹**策略变更**与**无关打断**）与**同题反复尝试的自提升**。
- **三条冷结论**：① **被测的记忆机制对长程任务流不可靠**——成功率随随机种子大幅波动，因为"留下来的教训"不同，导致**跨次运行的性能差距持续存在**；② **外部记忆降低探索成本，但不稳定提升任务成功率**；③ **基于记忆的自我提升没有保证**——留住经验不必然胜过独立采样，其收益**取决于模型能力与验证器反馈的细节程度和频次**。
- **判据**：① 判断"该不该给某任务上记忆库"，先看任务是否**长程、多次、同族**；短任务上记忆是纯开销。② 记忆系统的验收指标**必须含跨次运行的方差**，只报单次成功率等于掩盖了"教训抽到哪条"的运气。③ 记忆自提升前提是**验证器反馈足够细且足够频繁**——反馈只有对/错时，把经验写进记忆传不下去。④ 与本技能既有"记忆抽取复用前缀"互补：那条讲成本，这条讲**收益不稳定**，两条一起才是完整账。
- **提升层**：工作流（记忆系统的验收口径：跨种子方差＋探索成本＋成功率三栏分开报）／可复用 Skill（"什么时候不该上记忆"的判据）。

## r1476C-1 · 跨会话的记忆要分两层：一层记"发生了什么"（证据），一层记"这些证据意味着什么"（可修订的解释）；团队决策变了，旧记录不能删，仍然有效的约束要继续沿用（来源：arXiv 2612.20547《WorkMem: Evolving Workspace Memory for Long-Horizon Agents》，2026-12 提交；2026-12-20 r1476C 实拉摘要；逐串判重 `2612.20547` 0 · `WorkMem` 0 · `Workspace Memory` 1 处为泛称）

- **原文的问题定义**：长周期工作里，目标和约束都在变，而**新指令很少复述历史**。于是 agent 要做两件事：找回早期消息/会议/文档里立下的要求；判断**哪些决策还有效、它们对当前任务意味着什么**。
- **核心拆法（可照搬）**：把 **Workspace Context（发生了什么：消息、会议、文档、结论的原样证据）** 与 **Workspace Memory（这些证据对后续工作意味着什么：可修订的解释）** 分开存。做法是把工作区记录组织成**时序图**，用**分层回放**跨时间尺度重建工作片段，蒸馏成**来源可链**的记忆；新结果与反馈驱动下一轮修订。
- **判据（自己维护跨任务记忆时）**：① 一页里分两栏——**事实（带来源：哪天、谁说的、哪份文件）** 与 **解释（意味着什么、现在还适用吗）**，解释可以改，事实不改；② 决策变更时**不删旧记录**，只在解释栏标注"某日被某会议改判，新口径是…"，因为旧记录是追溯依据；③ 每条仍生效的约束要标**生效状态与依据**，过期就显式失效，别让它在下次任务里偷偷复活；④ 恢复上下文时**按时间尺度分层回放**（本次会话 → 本周 → 项目全程），先粗后细，避免一上来灌全文；⑤ 每条记忆带**来源链**（消息/文件/会议），否则无法核验。
- **边界**：原文在三个公开记忆基准与 ProjectBench 上评测，作者来自 Lark/Doubao Work 场景；具体指标摘要未列全，不做数字转述。
- **提升层**：工作流（事实/解释双栏 + 决策变更留痕）／可复用 Skill（记忆的来源链与生效状态字段）。
