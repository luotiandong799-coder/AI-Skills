---
name: mi-memory
description: 治理长期记忆（MEMORY.md 与模块记忆）的分层、容量、检索权衡、隐私不入、按来源级联删除与评测。适用：写入/整理/检索/清理长期记忆，处理记错了或记忆膨胀。不适用：跨代理日常收发交接（转 agent-guild）或技能去重（转 knowledge-governance）。
version: 1.16.1
module: MI
modules: MI,AI
---
# MI · 长期记忆治理（Memory Intelligence）

> 本技能是 13 模块中 **MI（记忆智能）** 的载体。完整经验日志（逐条带来源）在 D 盘实体：`ph_98hidu5dgb0w\ph_y9xfhj7u2o45\module-memory\MI\MEMORY.md`（C 盘同名仅 junction 镜像）。关联子技能：`meta/knowledge-governance`、`meta/personal-ai-os`。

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

## 四、分层治理模型与判据宪法（自 knowledge-governance 并入）
> 并入说明：本节逐字移自 meta/knowledge-governance（2026-12-29 G9 方案 A，记忆治理全量归 mi-memory）。
统一治理覆盖六类内容，每层"装什么、上限、怎么治"各不相同：

| 层 | 内容 | 上限 | 治理模式 | 判据核心 |
|:--|:--|:--|:--|:--|
| L0 身份层 | 人格/沟通风格/固化行为约束（跨上下文稳定、无路径无ID） | 10k | LLM 仲裁，建议稿人工确认，双向流动 | 身份/人格 |
| L1 记忆层 | 环境事实骨架、带坐标行为规则、指向权威位置的指针 | 4k | 差异驱动自动+人工清单 | 高频注入层，清重复副本 |
| L1 画像层 | 用户是谁——核心偏好、身份事实、纠正史 | 4k | 同记忆，动作收窄 | 偏好永不外置 |
| L2 技能层 | 可复用工作流（SKILL.md） | 无 | 只收不压，体检人工 | TO-SKILL 落点/共享独有 |
| L3 外部记忆 | 事实/事件/实体的权威存储 | 大容量 | 不压缩，定期审计 | 权威存储，零丢失 |
| — 杂项 | 配置/凭据/游离文件 | — | 不压/归并 | 人工 |

**单向流动铁律**：操作程序（命令/路径/配置/工具用法/踩坑修复步骤）→ 技能层；事实重复品 → 外部记忆删副本；固化行为/人格 → 身份层上移。**画像层（用户核心偏好）永不外置技能**。
## 五、五类处置动作与逐条判定模板（自 knowledge-governance 并入）
> 并入说明：本节逐字移自 meta/knowledge-governance（2026-12-29 G9 方案 A，记忆治理全量归 mi-memory）。
治理引擎逐条判定 + 人工裁决共用同一套判据：

| 动作 | 含义 | 自动化 | 示例 |
|:--|:--|:--|:--|
| **KEEP** | 原样保留 | — | 操作铁律/身份定义/红线/用户核心偏好/行为规范 |
| **MERGE** | 同主题多条（重复对）→ 合并一条 | P0 自动 | 同一事件被记两次 |
| **COMPRESS** | 删冗余叙事保留全部事实 | P0 自动 | 长文自指文档、重复措辞 |
| **TO-SKILL** | 纯程序性细节外置技能，记忆留指针 | P0 自动* | 命令/路径/配置/工具用法/踩坑修复步骤 |
| **TO-ARCHIVE** | 历史事件/过时状态 → 记忆留一行指针 | P0 自动 | 已修复事故的完整经过 |
| **DELETE-CANDIDATE** | 完全过期无价值 | P1 只累积，人工裁决 | 已失效技术状态且无指针价值 |

\* TO-SKILL 例外：目标技能需新建于共享库 → P2 人工确认（私有库可自动建）。

**逐条判定细则（喂模型的判据 prompt 模板）**：

```
你是 AI 智能体的记忆治理专家。给定若干条记忆条目（每条已编号），逐条给出处置建议。
动作判据：
- KEEP = 操作铁律/身份定义/红线/用户核心偏好/行为规范——原样保留，不得压缩删除
- MERGE = 同主题多条（同一事件/主题被记两次的重复条目对）→ 合并一条，两条差异细节全部保留
- COMPRESS = 删冗余叙事，保留全部专名/命令/端口/路径/数字/日期/结论
- TO-SKILL = 纯程序性细节（命令/路径/配置/工具用法）→ 外置技能，记忆留一句指针
- TO-ARCHIVE = 历史事件/过时状态 → 留一行指针
- DELETE-CANDIDATE = 完全过期无价值（红线动作，仅建议不执行）
规则：
1. 先通读全部条目找重复对/同主题组再逐条判定——两条记同一事件的必须 MERGE 成一条，不只 COMPRESS 其中一条
2. 含"铁律""规范""义务""红线""禁止"字样的行为规则条目 → KEEP
3. 压缩/合并必须保留全部专名/ID/路径/端口/群ID/日期/结论
4. 拿不准倾向 KEEP（宁保守不错杀）
只输出 JSON 数组：{"id","action","reason","merged_with","output_text"}。无任何额外内容。
```
## 六、定时触发机制：定时调度 + 差异驱动（自 knowledge-governance 并入）
> 并入说明：本节逐字移自 meta/knowledge-governance（2026-12-29 G9 方案 A，记忆治理全量归 mi-memory）。
部署为**定时任务**（每日固定时刻 cron/调度器），到点自动运行，不依赖对话触发：

| 场景 | 动作 |
|:--|:--|
| 首日（无昨日快照） | 建基线；已 ≥85% 黄线 → 存量治理一次（消化存量） |
| 当日净增 ≥ 阈值（如 300 字符） | LLM 整文件治理 |
| 占用 ≥ 90% 红线 | 无论差异强制治理（慢速积累兜底） |
| 差异小且未触红线 | **静默**（不打扰），快照更新，下次再看 |

治理顺序按占用率降序：⛔ 99%+ 熔断优先 → ≥90% 红线档 → 85-90% 黄线档。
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
## 十、写入五问：防新增膨胀（自 knowledge-governance 并入）
> 并入说明：本节逐字移自 meta/knowledge-governance（2026-12-29 G9 方案 A，记忆治理全量归 mi-memory）。
写新记忆前自问：
1. 与已有条目同主题？→ 合并更新，不新增
2. 新说法覆盖旧说法？→ 替换旧的，不并存
3. 操作细节/步骤/命令？→ 进技能，不进记忆
4. 临时状态/进行中？→ 不写记忆（用会话/任务清单）
5. 核心偏好/身份定义？→ 画像层；环境事实 → 记忆层
## 十一、外置次序铁律：TO-SKILL 执行前置（自 knowledge-governance 并入）
> 并入说明：本节逐字移自 meta/knowledge-governance（2026-12-29 G9 方案 A，记忆治理全量归 mi-memory）。
从记忆裁剪细节外置到技能前，必须先核对目标技能内容：

1. **先核对**：查看目标技能（及 references）——该信息是否已包含？
2. **已包含** → 才可裁剪记忆对应细节（记忆留一行指针/结论）
3. **未包含** → **先补技能再裁记忆**：缺失信息完整补进技能，确认收录后才裁剪
4. 外置后留档 diff（改了哪个技能、补了什么、从哪条记忆裁了什么）

**禁止**：裁了记忆、技能里又没有 = 信息真空。宁可技能冗余，不可信息丢失。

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
## r1264A-2 · 来源绑定三态：unchanged 直接返回旧回执，missing 不证明"从未摄取"（来源：OpenClaw 官方《Knowledge ingestion》`https://docs.openclaw.ai/plugins/knowledge/ingestion`（9,928 字符，2026-12-12 r1264A 实拉；逐串命中 `Bind a batch to a source with source: {provider, key, sha256}` / `returns missing, unchanged, or changed` / `unchanged: knowledge_publish_batch returns the old receipt without applying the new payload` / `changed: reconcile explicitly and pass the observed expectedPreviousRequestId` / `missing is not proof that the source was never ingested` / `A binding covers one batch. For split ingestions, use a separate key per publication unit` / `Historical receipts never authorize resurrecting superseded or withdrawn records`））（全文已下沉 `references/knowledge-base.md` 同名小节，r1497A 正文预算下沉）
## r1265C-1 · 记忆索引只放"标签 + 一条可解析别名"：指令样标题降级成记录 ID（全文见 references/knowledge-base.md）
## r1266A-2 · 邮件摄入两段式：先按发件形态预筛，再交决策模型分诊；身份用别名（全文见 references/knowledge-base.md）
## r1266B-2 · 旧措辞也要能找到新答案：被取代记录的"重定向召回（全文见 references/knowledge-base.md）
## r1266B-3 · 文本匹配的真实边界：NFC/NFD 等价可互中，拉丁变音折基字母（全文见 references/knowledge-base.md）
## r1266C-2 · 主体页只做"当前解释"：State 原地改写、不写 Timeline（全文见 references/knowledge-base.md）
## r1267A-1 · 自动召回只注入"owner 批准过的摘要"：关键词检索永不算信任来源（全文见 references/knowledge-base.md）
## r1267B-3 · 引用必须回原句校验：标点空白可差，匹配不上就当没有（全文见 references/knowledge-base.md）
## r1269A-1 · 学习采样挂在“必然执行”的钩子上，别挂在“概率触发”的技能上（全文见 references/knowledge-base.md）
## r1269A-2 · 学习条目先落“带置信度的原子条目”，够门槛才自动应用、跨项目才升全局（全文见 references/knowledge-base.md）
## r1271C-1 · 心境一致记忆：效价方向决定提取哪类内容，与"情绪增强强度"正交（全文见 references/knowledge-base.md）
## r1275C-1 · 编码特异性原则：线索效力来自编码—提取重叠，不是语义强度（全文见 references/knowledge-base.md）
## r1279C-1 · 恐惧条件化与消退：消退是新学 CS-noUS 抑制，不是擦除（全文见 references/knowledge-base.md）
## r1283B-1 · 记忆召回按「真实工作轨迹」评测：出题禁词面重合、只认前 8 命中、先量召回缺口（全文见 `references/knowledge-base.md` 同名节，r1481C 下沉）

## r1287A-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1445C 正文预算下沉）
## r1292B-1 · 已下沉（全文见 references/knowledge-base.md）
## r1302A-1 · 三档检索的成本口径：索引大小比不是端到端节省（全文见 references/knowledge-base.md）
## r1302A-2 · 隐私标记只作用在自动捕获链：存储/搜索/云同步前剥离（全文见 references/knowledge-base.md）
## r1302A-3 · 会话启动注入默认只取“当前 harness”（全文见 references/knowledge-base.md）
## r1302A-4 · 记录阈值：只记“重新发现会很痛”的观察，按“三个月后找回要多久”判（全文见 references/knowledge-base.md）
## r1307B-2 · 记忆注入的形态：只上屏"渲染后的可读文本"，给证据加框注，10k（全文见 references/knowledge-base.md）
## r1311B-3 · 记忆条目要带三件元数据：生效时间、遗忘时间（全文见 references/knowledge-base.md）
## r1320C-1 · 记忆巩固是写侧过程：只 append 不 consolidate（全文见 references/knowledge-base.md）
## r1324C-1 · 虚构症 confabulation：无欺骗意图的假记忆，与说谎、DRM（全文见 references/knowledge-base.md）
## r1327C-1 · 认知地图 cognitive map：allocentric（全文见 references/knowledge-base.md）
## r1336C-1..4 · 译文展示层/落盘顺序/付费准入/上限快照（全文下沉 `references/r1336C_翻译与缓存幂等四则.md`，摘要：译文只在展示层不进事件流·结果先落盘再返回·付费准入看清单成员非名字·上限由服务下发快照；内容零丢失）

## r1353C-1 · 认知负荷理论 CLT：三类负荷叠加有上限，相关负荷在修正框架里不再单列（全文见 references/knowledge-base.md）
## r1356C-1 · 系列位置效应：首尾好、中间差，逆运算消近因是双重记忆的铁证（全文见 references/knowledge-base.md）
## r1360C-1 · 互补学习系统 CLS：海马快、新皮层慢，replay（全文见 references/knowledge-base.md）
## §r1378F · 提取诱发遗忘 RIF（全文见 references/knowledge-base.md）
## §r1381F · 变化盲视 Change Blindness（全文见 references/knowledge-base.md）
## r1387A-1 · 共享知识层与私有知识层分工：共享件无版本、不随对象迁移（全文见 references/knowledge-base.md）
## r1387A-2 · 知识被选中靠"名称+描述"路由、检索是字面匹配：描述写覆盖范围（全文见 references/knowledge-base.md）
## r1395C-3 · 已下沉 references/knowledge-base.md（全文见 references/knowledge-base.md）
## r1398B-3 · 会话变量是"跨轮持久层"，但只给追加不给去重（全文已下沉 KB，见 `references/knowledge-base.md` 同名小节）

## r1399A-1 · 已下沉 `references/knowledge-base.md` 同名小节（2026-12-19 r1441 批，为新增小节腾位）
## §r1410C · 已下沉 `references/knowledge-base.md` 同名小节（2026-12-19 r1441 批，为新增小节腾位）
## §r1413C · 单纯曝光效应 Mere Exposure（全文见 references/knowledge-base.md）
## r1435C-3 · 记忆价值＝对下游任务贡献 + 估值可靠性（全文已下沉 `references/knowledge-base.md` 同名小节）

## r1437C-4 · "先把问题给模型"反而让它记得更少：选择性记忆要靠专门适配，不会自动出现（全文见 references/knowledge-base.md）
## r1438C-3 · 桌面记忆先量"哪种模态真有用"：屏幕与 OCR 单项最准（全文见 references/knowledge-base.md）
## r1439C-4 · 记忆四型分层 + 原样留证：摘要不是提升，判官换人就是另一个结论（全文见 references/knowledge-base.md）
## r1440C-1 · 个人助手要"问得对"：主动跨域查证比换更大上下文更有效（全文见 references/knowledge-base.md）
## r1441A-1 · 个人助手要"证据账本"而不是"记忆库"：证据分四态流转，奖励以答案质量封顶（全文见 references/knowledge-base.md）
## r1441B-1 · 单调检索悖论：相关性检索保证不了"当前有效（全文见 references/knowledge-base.md）
## r1444B-3 · 画像/记忆摘要的"演变"说法要过时间反演：倒放历史后声称的趋势必须跟着反过（全文见 references/knowledge-base.md）
## r1445C-2 · 复盘要按"当时手上有什么证据"对齐，不按事后完整信息：1,464 例（全文见 references/knowledge-base.md）
## r1448B-1 · 长期记忆按"事件块"切、按"区分度"取：粗存低分辨率摘要常驻（全文见 references/knowledge-base.md）
## r1454A-2 · 记忆不是"固定检索流程"而是"自适应觅食"：搜索深度随问题复杂度变（全文见 references/knowledge-base.md）
## r1454B-3 · 记忆的缺口在"用得上"不在"取得到"：完整证据可访问率 70.0%（全文见 references/knowledge-base.md）
## r1461C-3 · 日常对话会把"这一次的请求"写成"以后都这样"：40 条高危状态（全文见 references/knowledge-base.md）
## r1462A-1 · 记忆别急着做摘要：追加式纯文本日志 + 正则回捞（全文见 references/knowledge-base.md）
## r1462B-2 · 记忆变换没有通吃项：按查询路由 raw/摘要/关系视图，LoCoMo（全文见 references/knowledge-base.md）
## r1463A-2 · 选记忆按"决策效用"不按"语义相关"：相关性只做高召回候选，效用裁决固定预算内谁留下 · （全文已下沉 references/knowledge-base.md 同名小节，r1505A-3 正文预算下沉）

## r1463A-3 · 写入路径零 LLM：定长切块 + 单调序号 + 哈希校验 + 取代链（全文见 references/knowledge-base.md）
## r1463C-2 · "幽灵记忆"是状态协调失败：旧值/新值/过渡值混在一个库里检索（全文见 references/knowledge-base.md）
## r1464C-1 · 投毒是一组记录不是一条：从告警沿关联扩组、选良性损失最小的修复（全文见 references/knowledge-base.md）
## r1464C-2 · 溯源只贴标签拦不住：必须运行时强制，代价是每条外部事实一次确认；只标不拦会污染合并 · （全文已下沉 references/knowledge-base.md 同名小节，r1504C-3 正文预算下沉）

## r1465C-2 · 记忆条目写成可证伪的预期而非动作日志：utility 驱动检索与淘汰（全文见 references/knowledge-base.md）
## r1471A-1 · 记忆回声：同源重复检索制造虚假多数，FPA 三招压回（全文见 references/knowledge-base.md）
## r1474C-1 · 长程任务流上"记忆"基本不成立：外部记忆只省探索、不保成功率（全文见 references/knowledge-base.md）
## r1476C-1 · 跨会话的记忆要分两层：一层记"发生了什么"（证据）（全文见 references/knowledge-base.md）
## r1481C-2 · 检索管"找到一条"，agent 管"拼出多条"：让 agent（全文见 references/knowledge-base.md）
## r1483B-4 · 自演化记忆在三处漏收益：评估噪声吞掉一半增益、共享组件改动带来非目标回归（全文见 references/knowledge-base.md）
## §r1485B · 生成效应 Generation effect：自己产出的记得更好（全文见 references/knowledge-base.md）
## r1486A-1 · 删除按推导路径最小命中集（正文见 `kb/010.md`；零丢失，保留路由不掉链）

## r1487A-1 · 记忆控制三态：别存/删掉/暂扣（正文见 `kb/010.md`；零丢失，保留路由不掉链）

## r1489F · DRM 语义诱捕：未呈现的关键诱饵被高置信"记住"（MI · 2026-12-20 实拉，Nature+PMC4472385+PMC4168836+PMC4049284+PMC8677658+PubMed ≥5 独立域一手；全文 `references/r1489F_DRM虚假记忆.md`）（本行仅留路由，内容零丢失）
## r1488A-3 · 记忆检索最终分是三因子相乘：相关度 × 时衰 ×（全文见 references/knowledge-base.md）
## r1488B-3 · 记录尽量"读得动"：身份只认 id，未知字段原样留存（全文见 references/knowledge-base.md）
## r1493C-2 · 记忆瓶颈在写入：叙事与原子并存、追加而非覆盖（正文已下沉 `references/r1560C_down_r1493C_2.md`，零丢失）
## r1496A-1 · （全文已下沉 references/knowledge-base.md 同名小节）

## r1497B-3 · （全文已下沉 references/knowledge-base.md 同名小节）
## r1502A-5（正文已下沉 `references/r1538C_down_r1502A_5_r1503B_3.md`，零丢失）
## r1503B-3（正文已下沉 `references/r1538C_down_r1502A_5_r1503B_3.md`，零丢失）
## r1504C-3 · 记忆条目把"何时相关"与"多重要"挂成行尾注释：缺注解保持中立，中文按任意位置命中且单字忽略（来源：docs.openclaw.ai `/concepts/memory-architecture`（15,631 字符，2026-12-21 r1504C 实拉）；逐串命中 `Writers store both signals as trailing comments on the same MEMORY.md or USER.md entry line` / `<!-- trigger: gateway setup, network safety --> <!-- importance: 9 -->` / `When either annotation is absent, the index keeps its column NULL, so older entries remain neutral and never become trigger candidates until a writer adds metadata` / `A trigger word matches a whole word of the message; a word containing CJK (Han, Hiragana, Katakana, or Hangul) matches anywhere in the message` / `One-character words are ignored` / `score at or above 0.65` / `at most three per turn`）（**正文已下沉** `r1535C_down_r1504C_3.md`，零丢失）
## r1505A-3 · 记忆块带"来源类"且存储于正文之外：召回文本不能自抬信任等级，同一轮内被网络结果污染后全部降级（来源：docs.openclaw.ai `/start/why-openclaw/provenance`（4,779 字符，2026-12-21 r1505A 实拉）；逐串命中 `Each indexed chunk carries an origin class (owner, agent, untrusted, system) stored outside the prose` / `Recalled text therefore cannot promote its own trust level, and classification never defaults to owner` / `Taint follows content within a turn, too. After a network-sourced tool result, every later assistant message in that turn is marked tainted and classifies untrusted for memory, whoever was speaking` / `groups and channels are neither source nor destination`）（**正文已下沉** `r1535C_down_r1505A_3.md`，零丢失）
## r1511A-3 · 见 `references/r1511A-3_全文.md` 与 KB 同名小节（r1511A 落地·正文预算下沉）

## r1535C · 加工分离程序 PDP（全文见 `references/r1535C_加工分离程序PDP.md`，零丢失）

## 正文下沉 r1538C（见 `references/knowledge-base.md` §r1538C，零丢失）
## 正文下沉 r1548B-1（见 `references/knowledge-base.md` §r1548B-1，零丢失）
## 正文下沉 r1550C-1（见 `references/knowledge-base.md` §r1550C-1，零丢失）
## 正文下沉 r1560C（见 `references/knowledge-base.md）（全文见 references/knowledge-base.md）
## 正文下沉 r1562C（见 `references/knowledge-base.md` §r1562C，零丢失）

## 正文下沉 r1569A（见 `references/r1569A_位置记忆术.md` 与 `references/kb/009.md`，零丢失）

## 正文下沉 r1582B（见 `references/r1582B_情节未来思考.md` 与 `references/kb/010.md`，零丢失）

## r1595C · 语义启动（MI · 2026-12-23 实拉；正文已下沉 `references/r1595C_语义启动.md`，零丢失，本行仅留路由）

## 正文下沉 r1619C（见 `references/r1619C_既视感.md` 与 `references/kb/010.md`，零丢失）

## r1622C · 谷歌效应 Google effect（正文见 `kb/010.md`；零丢失，保留路由不掉链）

## r1624C · 协作抑制 Collaborative Inhibition（正文见 `kb/010.md`；零丢失，保留路由不掉链）

## r1626C · 过度矫正效应 Hypercorrection（正文见 `kb/010.md`；零丢失，保留路由不掉链）

## r1632C · 靶向记忆再激活 TMR（正文见 `kb/010.md`；零丢失，保留路由不掉链）

## r1634C · 语义聚类与主观组织：回忆顺序不是随机输出，组织度与查全同源（全文见 references/knowledge-base.md）
## r1643C · 事件切割理论 EST：边界是工作记忆重置点，切分位置决定记什么、忘什么（全文见 references/knowledge-base.md）
