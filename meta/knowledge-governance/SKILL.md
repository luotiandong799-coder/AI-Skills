---
name: knowledge-governance
display_name: "AI智能体记忆与技能治理"
display_name_en: "AI Memory & Skill Governance"
description: "AI 智能体记忆与技能统一治理：解决记忆无限膨胀、身份/事实/偏好混层、技能内容重叠重复三大问题。分层判据（身份层/记忆层/画像层/技能层/外部记忆）+ 五类处置动作（保留/合并/压缩/外置技能/归档）+ 安全护栏，零信息丢失防膨胀。部署为定时任务后全自动巡检执行，无需人工触发。"
description_zh: "AI 智能体记忆与技能统一治理：解决记忆无限膨胀、身份/事实/偏好混层、技能内容重叠重复三大问题。分层判据（身份层/记忆层/画像层/技能层/外部记忆）+ 五类处置动作（保留/合并/压缩/外置技能/归档）+ 安全护栏，零信息丢失防膨胀。部署为定时任务后全自动巡检执行，无需人工触发。"
description_en: "Unified governance for AI agent memory and skills: solves memory bloat, mixed identity/fact/preference layers, and overlapping or duplicated skills. Layered rules (identity/memory/profile/skill/external) + five disposal actions (keep/merge/compress/move-to-skill/archive) + safety guardrails with zero information loss. Runs as a scheduled auto-inspection task; no manual trigger needed."
version: 1.7.4
author: 武汉弈枢科技有限公司
category: 效率工具
metadata:
  tags: [memory, knowledge, governance, skill, ai-agent]
module: MI
modules: MI,KI
---

# AI 智能体记忆与技能治理（Memory & Skill Governance）

记忆与技能是**同一条知识流水线**的两段：超限的记忆该压缩合并外置，技能库该体检去重防漂移。本技能是这套统一治理的方法论总纲——记忆层与技能层用同一套判据宪法、同一条事件驱动流程。

## 部署形态与何时用

本技能是**定时自动巡检的治理守护**：部署为定时任务（如每日固定时刻 cron/调度器）后全自动执行，无需人工触发、无需每次对话手动唤起。

- 记忆逼近容量上限（黄线/红线），怕越涨越多、越久越乱——自动治理消化存量
- 记忆里混进了身份定义、操作手册、过期事件，分不清该留哪——自动分层归位
- 技能库出现同名双副本、内容重叠冗余、引用漂移——自动体检并累积建议清单

> 自动侧到清单与报告为止；删除/不可逆动作永远等人工裁决（见治理哲学）。

## 治理哲学

> **能自动的自动（零信息丢失），删信息才问人；日常静默，红线上报。可逆操作全自动，删除/不可逆永远人工。**

| 层级 | 处置动作 | 自动化边界 |
|:--|:--|:--|
| P0 自动 | MERGE 合并 / COMPRESS 压缩 / TO-SKILL 外置（自动建）/ TO-ARCHIVE 归档（留短指针） | 脚本执行+护栏校验，零人工 |
| P1 只累积 | DELETE-CANDIDATE 删除候选、技能合并/归档候选 | 只进待决清单，等用户裁决 |
| P2 人工 | 技能生命周期变更（合并/归档/改名/删）、共享库新建技能、任何不可逆动作 | 用户确认后执行 |

**红线**：治理绝不因超限自动"删/并技能"——技能是资产；自动只做检测+建议清单累积。删除/不可逆动作永远人工。

## 分层治理模型（判据宪法）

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

## 触发机制（定时调度 + 差异驱动）

部署为**定时任务**（每日固定时刻 cron/调度器），到点自动运行，不依赖对话触发：

| 场景 | 动作 |
|:--|:--|
| 首日（无昨日快照） | 建基线；已 ≥85% 黄线 → 存量治理一次（消化存量） |
| 当日净增 ≥ 阈值（如 300 字符） | LLM 整文件治理 |
| 占用 ≥ 90% 红线 | 无论差异强制治理（慢速积累兜底） |
| 差异小且未触红线 | **静默**（不打扰），快照更新，下次再看 |

治理顺序按占用率降序：⛔ 99%+ 熔断优先 → ≥90% 红线档 → 85-90% 黄线档。

## 五类处置动作（判据）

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

## 写入五问（防新增膨胀——写新记忆前自问）

1. 与已有条目同主题？→ 合并更新，不新增
2. 新说法覆盖旧说法？→ 替换旧的，不并存
3. 操作细节/步骤/命令？→ 进技能，不进记忆
4. 临时状态/进行中？→ 不写记忆（用会话/任务清单）
5. 核心偏好/身份定义？→ 画像层；环境事实 → 记忆层

## 外置次序铁律（TO-SKILL 执行前置）

从记忆裁剪细节外置到技能前，必须先核对目标技能内容：

1. **先核对**：查看目标技能（及 references）——该信息是否已包含？
2. **已包含** → 才可裁剪记忆对应细节（记忆留一行指针/结论）
3. **未包含** → **先补技能再裁记忆**：缺失信息完整补进技能，确认收录后才裁剪
4. 外置后留档 diff（改了哪个技能、补了什么、从哪条记忆裁了什么）

**禁止**：裁了记忆、技能里又没有 = 信息真空。宁可技能冗余，不可信息丢失。

## 技能调整关联性铁律（技能治理前置）

**对任何技能做调整（改名/合并/归档/删改/移动路径）前，必须四维排查并同步调整，不留遗漏**——否则引用方照旧引用即失效：

1. **记忆层**：grep 全部记忆文件中的技能名/路径/用法
2. **技能层**：grep 各 SKILL.md frontmatter（related_skills）与正文互引
3. **任务层**：查定时任务/调度挂载的技能参数
4. **文档层**：知识沉淀文档、脚本注释、外部记忆中的引用

改前把"排查范围 + 命中清单 + 同步调整计划"留档；调整动作连所有命中引用一起改完，逐条验证引用方可用。**先排查后动手，宁可慢不可漏。**

## 安全护栏（全部强制）

1. **专名校验**：原条目路径/ID/端口/日期/commit 必在成品稿，缺失补回、补不回转人工（模型丢专名是高频失败）
2. **MERGE 两稿并集**：同组两条合并稿各缺对方独有细节 → 并集去重后再校验
3. **防膨胀护栏**：COMPRESS 稿须 <95% 原文长度；MERGE 稿须 <95% 两原条目之和；TO-ARCHIVE 仅当原条目 ≥200 字符（短条目归档指针开销 ~30 字符无收益）；已含 archive/归档/留档/指针 的条目禁再归档（防叠指针）
4. **归档留短指针**：`〔已归档<date>, 全文见治理留档〕`
5. 备份先行保留 14 天 / 单次降幅 ≤40% / 同文件治理间隔 ≥24h / 全审计留档
6. **达标即停**：降到 <85% 即停，不做超额治理

**膨胀 bug 实证（勿重蹈）**：一条 65 字符的指针条目被 TO-ARCHIVE 叠成 127 字符（+62 反膨胀）——**短条目 + 指针类条目双禁归档**，缺一不可。

## 模型稿长度护栏

- COMPRESS/MERGE 稿须明显缩短（目标 ≤60% 原文），**"压缩"后变大是最隐蔽的失败模式**——护栏拦截后转人工，绝不应用未过校验的输出
- 强规则：单条 ≥250 字且以程序操作为主 → **直接 TO-SKILL，不得 COMPRESS 搪塞**（模型对巨型手册常给"COMPRESS"但稿=原文，护栏正确拦截但治理停摆——应改判外置）

## 技能层健康检测（自动只检测+累积）

| 检测项 | 规则 | 输出 |
|:--|:--|:--|
| 同名双副本 | 全库按 name 去重，md5 比对 | 冲突清单（同内容=冗余副本/异内容=冲突） |
| description 超长/多行 | frontmatter description >150 字符或含换行折叠符 | 建议重写清单 |
| 冗余/重复技能 | 同主题多技能（title/关键词相似） | 候选合并清单（P1 累积） |
| 引用漂移 | related_skills 指向不存在的技能名 | 断链清单 |
| 索引可见性 | platforms 缺当前系统 / name 非法 | 隐藏技能清单 |
| 使用频率 | 近 30 天加载次数 | 低使用清单（只报告不处置） |

**技能资产红线**：自动侧只做检测 + 建议清单累积；合并/归档/改名/删除永远人工确认。用户点"按建议执行" ≠ 授权物理归档——归档在用户眼里等同删除；物理移动前单独列明"哪些技能移到哪"再等确认，默认全保留。

## 待决清单格式（人工裁决用）

```markdown
## 技能治理待决清单（<日期>）
### 建议合并（人工裁决）
- [ ] `<技能A>` + `<技能B>` 高度重复 → 建议并成 `<总纲>`，旧技能归档
### 建议归档（人工裁决）
- [ ] `<技能C>` 30 天零加载 + 内容已被 X 覆盖 → 归档候选
### 断链修复（待执行确认）
- [ ] `<技能D>` related_skills 指向不存在的 `<E>` → 改为 `<F>`
```

## 治理执行七步动作链（单文件）

```
① 备份        → 带时间戳备份
② 读档切分    → 读记忆/画像文件，按节切条目（每条带行号/序号）
③ 打包喂入    → 整文件单次喂 LLM（全局视野，跨条目重复对天然可见，不切片）
④ 模型分类    → LLM 按判据 prompt 输出处置 JSON 数组
⑤ 校验合成    → 逐条动作核验（确定性脚本，不信任模型输出）：
   KEEP → 不动；MERGE → 组内两稿并集+专名集合校验；COMPRESS → 专名校验+长度护栏；
   TO-SKILL → 外置次序铁律先核对技能；TO-ARCHIVE → 仅 ≥200 字符非指针类；DELETE → 不应用进清单
⑥ 安全应用    → 同组 MERGE 只应用一条；单次降幅 ≤40% 上限内执行
⑦ 复测留档    → 复测占用率 <85% 即停；留档 diff
```

**校验失败条目 = 跳过 + 进待决人工清单，绝不应用未过校验的输出。**

## 执行纪律

- 自动侧产出 = 清单 + 报告，零文件变更
- 记忆写入只走标准记忆工具/存储接口，脚本禁直改记忆文件（防漂移）
- 任何文件变更：先备份 → 改 → 验证（可读 + 语法）→ 留档
- 补丁门控：每次打补丁后跑一次验证；验证不过就回滚，不"没证据就继续前进"


## 记忆巩固与去重（工程技法 · 2026-11-07 实拉）

> 前文是治理宪法（判据/边界）；本节补"具体怎么巩固与去重"的工程技法，直接支撑 MERGE / COMPRESS / DELETE-CANDIDATE 三个动作的落地。

**① 分层晋升门（promotion gates）**
多级存储 + 显式晋升门：工作记忆（上下文窗）→〔token 阈值/重要性评分/时间〕→ 情节缓冲（会话内，向量索引）→〔巩固：抽取 + 去重〕→ 语义库（跨会话，图+向量）→〔衰减评分〕→ 归档（冷存，仅检索）。晋升触发三选：token 占比（超 X% 压缩）、时间（会话末巩固）、重要性评分（LLM 给 1–10 分）。

**② 滚动摘要之害（必须防）**
最省事的"每 N 轮总结并替换"对长程最危险：每轮压缩丢低频细节，数十轮后**摘要漂移**累积到失真。缓解三招：原始情节留冷存（非有损归档）、用**抽取**而非纯摘要（结构化事实比散文难失真）、限制压缩深度（可压单会话，**禁止对已压缩摘要再压缩**）。

**③ 抽取式巩固（替代纯摘要）**
给 LLM 一个 schema 抽取：已述事实（fact, confidence, timestamp）/ 偏好（category, value, strength）/ 实体（name, type, attrs）/ 关系（subject, predicate, object, validity_start）。写入结构化存储（SQL/图/KV），使单条事实可独立更新/删除/查询，检索路可不经 LLM。

**④ 冲突解决三选（按数据模型选）**
① 静默覆盖（最省事、最易丢史）；② 保留双条按时间排序、检索按 recency 加权（纯向量库常见）；③ 显式 `valid_until` 失效旧事实（**时序查询最准**，需图模型）——"用户现在住哪"与"2025 前住哪"都能答对。

**⑤ 语义去重阈值（实测可复用）**
新事实 vs 已存：`sim>0.92` → 合并 + 置信度 +0.05（不新增副本）；`0.7–0.92` 且同类型 → **LLM 判是否冲突**；判为冲突 → 旧标 `superseded` + 新事实取更高版本号。低置信（<0.3，多次负反馈/被新事实否证）→ 优先淘汰。

**⑥ 层次摘要 + 反思**
层级压缩：原始情节 → 会话摘要 → 主题簇 → 实体画像 → 核心信念（MemoryBank/RAPTOR 路数），检索从高层起、需要时下钻。反思（Generative Agents）：累计重要性分过阈值（如 150）触发，喂最近 N 条 + 问"3 个最显著问题"→ 产出高一层洞见并回指引用记录。

**⑦ 压缩可逆窗口 + 保护锚点**
原始情节保留可逆窗口（如 30 天）后再真压；**身份关键锚点（高 valence）、近期仍整合的记忆、有 pending 回调的记忆不压**。压缩错误可能灾难，留窗口=留退路。

**⑧ 混合检索（去噪提召回）**
并行三路：dense 向量（语义近）/ sparse BM25（精确名、日期、ID）/ 图遍历（跨实体关系）；RRF 或 LLM reranker 融合。防"十条近重复把检索预算挤爆"。

**⑨ 漂移检测**
巩固多轮后可能出现系统性错信；检测靠与 ground-truth 对照或定期人工审记忆状态——**没有记分的记忆系统会悄悄错下去**。

## 学习轮沉淀区（本段）
（r319 起的连续学习轮章节共 5 章已下沉 references/knowledge-base.md §≤200迁移，正文留此指针）
## r709B 下沉条目（1 点，KB-only：本地规则只写增量＝不得豁免项目级+无缺失不建副本+不按目录配额建空文件+边界不由目录名证明+相对链接按各自目录解析）（原文在 references/knowledge-base.md）
## r711B 下沉条目（1 点，KB-only：术语债务＝一词多义按角色拆+冲突先问不静默重定义+场景探边界+代码≠业务意图+needs confirmation+产物边界与 ADR 只链接）（原文在 references/knowledge-base.md）
## r711C 下沉条目（1 点，KB-only：知识收尾六面矩阵+发布状态七档+权限四档+知识归属表+生成记忆只读+先减后加+最小规则文件五要素）（原文在 references/knowledge-base.md）
## r712A 下沉条目（1 点，KB-only：记忆变更取证链＝记忆文件→diff→会话消息反向查；变更证据在 operations 条目不在文本提及；只读取证边界）（原文在 references/knowledge-base.md）
## 推荐类内容的两条硬纪律：目录实时拉取 + 反硬推（来源：`anthropics/skills`·`skills/academy-guide/SKILL.md` 7,755B，2026-11-08 实拉）

- **不内嵌静态清单**：被推荐的内容持续发布，任何写死在技能里的列表都会过期 ⇒ 每会话**拉一次**实时目录（该技能用 `catalog.json`），只从当次拉到的条目里选。
- **新鲜度按字段判，不按感觉判**：当前日期早于条目的 `staleAfter` 才可信；**没有 `staleAfter` 字段时，`generatedAt` 超过约 30 天即视为过期**。拉不到 / 返回不是 JSON / 已过期 ⇒ **视为"没有目录"**，此时**不得凭记忆报具体条目**，只能给稳定的入口页。
- **反硬推：hedge 就是匹配失败的信号**。如果一句话要写成"虽然这偏 X，但可能对 Y 有帮助"或"这没完全覆盖，但……"，说明匹配不成立，**别说**；沉默优于噪音——"一次错推烧掉的信任，大于十次对推建立的信任"。
- **上限 2 条，通常 1 条**：即使对方问"你们全部材料有哪些"，也只给精选 1–2 条 + 指向可检索的资源库，不做清单倾倒。
- **匹配看意图不看主题**："X 是怎么工作的 / 怎么开始用 X" 是强匹配；"帮我把这份文档整理一下"即使主题相关也是**任务中**，不该推教程。
- 判据：推荐是**答案的补充**，永远不是答案的替代——先直接回答问题，再（可选）加一条。
- 与 §知识库时效治理 分工：那条管"库内条目什么时候该复核"，本条管"**对外推荐时凭什么敢说这条现在还有效**"。
- 反模式：凭记忆报课程/文档名；用一句 caveat 硬推；把"全部材料"理解成"全部列出"。
- **提升层**：工作流（推荐纪律）+ 可复用 Skill（防腐化）。
- 触发词：目录实时拉取、staleAfter、generatedAt 30 天、视为没有目录、hedge 是匹配失败、沉默优于噪音、最多 2 条


## r736C · 分层记忆的物理边界：驱逐不删、挂载面与常驻元信息（2026-11-11 独立实拉 · MI）

> 与既有分层的**分工声明**：`defaults/wb-context-compressor` 已从二手汇编写过 MemGPT/Letta 三层存储与分页调用机制（**豆包自留地，WB 本轮 0 落地**）；本轮只从 Letta 官方一手文档取**治理侧的四条判据**，落在本技能（MI 载体）。与 `meta/mi-memory` r732B（五能力评测 / 双时态 / episode 溯源）分区：那边管事实的生命周期与是否被正确召回，本节管「移出上下文」这个动作到底改了什么、以及谁有资格写常驻层。

### r736C-1 ★驱逐 ≠ 删除：可见性与可检索性是两个独立验收点

- Letta Docs《Introduction to Stateful Agents》逐字：「In Letta, all state, includes memories, user messages, reasoning, tool calls, are all **persisted in a database, so they are never lost, even once evicted from the context window**.」「The Letta API stores all messages, so **even after a compaction / eviction, an agent's old messages are still retrievable via the API (for developers) and retrieval tools (for agents)**.」
- 判据：① 治理动作里凡写「移出 / 压缩 / 归档 / 驱逐」，必须**显式声明是否同时删持久层**；默认分离——从 prompt 移除不级联删除库；② 验收分两点分别取证：`当前上下文是否还包含`（注入侧）与 `历史能否检索回来`（检索侧），只验前者会把「看不见」误判成「已清理」或把「已清理」误判成「还在」；③ 与 agent-guild Cap34「注入侧截断 ≠ 磁盘不完整、截断是迁移信号」同向，本条补上**运行时语义**：上下文是有界缓存，库才是状态真身；④ 与 §五「零信息丢失防膨胀」一致——压缩的对象是**每轮要付的 token**，不是历史本身。

### r736C-2 ★常驻是挂载关系，共享块是一个跨 agent 的单一写面

- Letta Docs 逐字：「Memory blocks can be **attached and detached** from agents - memory blocks that are attached to an agent are **in-context (pinned to the system prompt)**. Memory blocks can be attached to **multiple agents at once ("shared blocks")**.」Letta ADE 博客逐字（2025-01-15）：「Core memory works through "Blocks" - which each represent a **persisted, editable section of the in-context memory**… your agent can update them using `core_memory_append` and `core_memory_replace` tools.」
- 判据：① 分层判据不能只按「重不重要」切，要按「**每轮必须可见 vs 按需检索**」切——重要但低频的材料应放在可检索层，不是挤占常驻；② 共享块必须维护**挂载清单与写者**：一个 agent 改块，所有挂它的 agent 下一轮同时变化，把共享块当私有块改会造成静默跨 agent 污染；③ 与 agent-guild「共享记忆乐观锁 / 先读 content_sha256 再带条件提交」互补：那条防并发写覆盖，本条防**挂错了对象**；④ 落到本机 13 模块体系：用户级 `MEMORY.md` 是每轮常驻块，模块 `MEMORY.md` 是按需检索层，C 盘 junction 是共享挂载面——三者写入权限与生效半径不同，不能一把 Edit 全改。

### r736C-3 ★常驻预算要显式分配，且「外部有什么」这类元信息必须常驻

- Letta ADE 博客逐字：「For each of these components, you can control **how much of the context window they are allocated** (such as by setting **character limits to sections of memory or tool responses).」；「Letta handles this intelligently, using **recursive summarization and message pruning** to automatically limit the context size.」；「Letta allows you to artificially import **context window limits lower than the model's actual context window limit**… giving an agent too much to think about at once can actually make it less effective」；外部记忆侧：「We make sure your agent always knows what's available by **keeping memory statistics right in the context window**. This way, it knows when it should dig into these memory banks for more information.」
- MemGPT 原论文（arXiv 2310.08560v2, 2023-10-12 / 2024-02-12）摘要逐字：「we propose **virtual context management**, a technique drawing inspiration from **hierarchical memory systems in traditional operating systems** that provide the appearance of large memory resources through **data movement between fast and slow memory**… and utilizes **interrupts to manage control flow**」。
- 判据：① 常驻层要给出**配额表**（系统提示 / 工具定义 / 核心记忆各占多少字符），用户级 4000 字符上限正是一种配额，不是「记得少」而是「每轮付得起」；② 压缩时**必须保留外部层的目录/统计元信息**，只留摘要不留「外面还有多少、怎么查」＝ agent 根本不会去翻，等价于把资料删了；③ 主动把可用窗口设得**小于**模型上限是有意的设计（降低无关信息稀释），不是能力浪费——与 `defaults/ci-context` r732C「n² 注意力梯度非悬崖」互补，那条讲长上下文的代价曲线，本节讲预算分配动作；④ 溢出治理顺序：先按配额裁常驻 → 递归摘要/消息剪枝 → 历史转可检索层，**不删库**。与 §五处置动作（保留/合并/压缩/外置技能/归档）串成一条链。

**提升层**：可复用 Skill（记忆治理）/ 工作流（压缩与归档验收）。触发词：驱逐不删、evicted from the context window、compaction 后仍可检索、attached/detached、pinned to system prompt、shared blocks、core_memory_append/replace、character limits、recursive summarization、message pruning、memory statistics 常驻、外部层目录元信息、virtual context management、快慢内存数据搬移、interrupt 控制流、常驻配额表。

### r736C 来源与判非（独立实拉，2026-11-11）

- Letta Docs《Introduction to Stateful Agents》一手 WebFetch 200 逐字 → https://docs.letta.com/v1-sdk/concepts/stateful-agents
- Letta 官方博客《Introducing the Agent Development Environment》2025-01-15 一手 WebFetch 200 全文逐字 → https://www.letta.com/blog/introducing-the-agent-development-environment
- arXiv 2310.08560v2《MemGPT: Towards LLMs as Operating Systems》摘要页一手 WebFetch 200 逐字 → https://arxiv.org/abs/2310.08560
- quidproquo.cc《Letta/MemGPT 完整介紹》2026-08-22 中文交叉（「archival memory 不會因 context overflow 自動填入、memory blocks 與 archival memory 也不是自動同步的同一套資料」）→ http://quidproquo.cc/posts/ai/ai-memory/2026-08-22-letta-memgpt-agent-memory （二手，非方法论源）
- ai.miraheze.org《Letta》三层与 white-box memory 说明 → https://ai.miraheze.org/wiki/Letta?diff=31571&oldid=prev （社区 wiki，仅作交叉）
- 判重：`virtual context` / `recursive summarization` / `message pruning` / `character limit` 全库 SKILL.md **0 命中**；`core memory` / `archival memory` / `memory block` / `context overflow` 命中**全部在豆包自留地 `defaults/wb-context-compressor`**（二手汇编的物理分层与分页机制），WB 依纪律 0 落地；本轮从官方一手取的是治理判据（驱逐语义 / 挂载面 / 配额与元信息），与二手汇编不并存两套口径。⇒ 净新，取「优＝加厚现有」不新建。
- 未采纳：Letta v1 版本演进（heartbeats / send_message 移除，社区 wiki 口径未一手核验）、Atlan 四 tier、MemoryOS 分段、FSRS/Ebbinghaus 衰减公式（已在豆包自留地）。r732B 五能力/双时态/溯源、r713A 写入端不预筛、r732C 注意力预算结论一律不复用。


## r845A · RRF 倒数排名融合：只融合排名不融合分数，混合检索的默认合流

**独点1** RRF(d)=Σ_{r∈R} 1/(k+rank_r(d))，k=60（原论文 pilot 固定、验证期未改），rank 从 1 起、缺席列表贡献 0；只用排名不用分数 → 无需跨检索器分数归一化（BM25 正实数 vs cosine 0-1 不可直接相加），且分布随 query/corpus 漂移时归一化本身脆弱。
**独点2** Cormack/Clarke/Büttcher 2009 SIGIR：4 个 TREC 实验 MAP 全胜 Condorcet Fuse、CombMNZ（除一例），平均超最佳单体 4-5%；sign test 胜 Condorcet 7/7(p≈0.008)、胜 CombMNZ 6/7(p≈0.04)；LETOR3 583,850 query-doc 对、7 个 trained rankers，RRF 作 meta-ranker 全胜。k 越小首位越主导、越大越奖励多列表共识。
**独点3** 工程落地：Elasticsearch/OpenSearch/Azure AI Search/MongoDB Vector Search 内置为混合检索默认融合步；边界——丢相关性量级（OpenSearch 六个 BEIR 数据集 RRF 平均 NDCG@10 比 score-based 融合低 3.86%），绝对质量差有信号时需 score-aware 融合或 learned reranker 后置。
**来源与判非**：edgechat.ai RRF + memx.app glossary（k=60/公式/局限）+ blog.serghei.pl（2009 三组实验细节）（WebSearch 2026-12-01 全文逐字）。与 §r769C 向量嵌入弱点/RAG 投毒互补（本条管"两路检索结果怎么合"）。豆包自留地 WB 0 落地。

## r858B · Cross-encoder 重排：先便宜召回、后精排，精度换延迟

**独点1** 两阶段检索：Stage1 用 bi-encoder/BM25 从百万-千万候选召回 Top-50~200(便宜, 1-20ms)；Stage2 用 cross-encoder 对(query, doc)联合编码逐对打分精排(贵, 100-500ms)取 Top-3~10 喂 LLM。bi-encoder 分别编码、可预计算、O(1) 查、recall 好；cross-encoder 拼成一个输入全注意力交互、O(n) 每对、precision 高但不能预计算。对 100万 doc 直接跑 cross-encoder=不可能。
**独点2** 量化收益(BEIR)：纯 BM25 NDCG@10≈0.43、纯 Dense≈0.47、Hybrid≈0.53、Hybrid+Rerank≈0.60-0.62(涨 5-10 点)。Top-K in/Top-N out：输入量应为最终 N 的 5-10 倍(太少找不到最优、太多延迟飙升)。模型：BGE-reranker-v2-m3(568M/多语/Apache2.0)、Cohere Rerank 3/3.5(API)、Voyage rerank-2；训练用(query, pos, neg)三元组对比学习。
**独点3** 何时跳过：语料<10k、延迟预算<200ms(P95<1s)、首阶段已高精度、所有候选都能塞进 prompt。优化：批量、缓存热查询、早停(首位置信极高则跳过余下)。ColBERT 晚交互(MaxSim)是折中。边界：cross-encoder 上下文 512 vs Cohere~4096；自托管数据不出域但需 GPU；API 数据外发。与 §r845A RRF 分工：RRF 管「两路结果怎么合」, 本条管「合流后怎么精排」。
**来源与判非**：lakehouse-wiki rerank(BEIR四档NDCG/两阶段延迟表) + app-lab.ai RAG cross-encoder(BGE-v2-m3/Cohere规格/完整pipeline代码) + skillmd reranking(topK-in-topN-out/Cohere-v3.5代码/跳过条件) + GitHub system-design-course reranking(ColBERT晚交互)（WebSearch 2026-12-01 全文逐字）。豆包自留地 WB 0 落地。

## r871C · GraphRAG：向量 RAG 答不了的"全局意义"，靠实体图+社区摘要 map-reduce

**独点1** 问题：向量 RAG 只返回与 query 语义相近的若干块, 无法对"整个语料讲了什么主题"这类 global sensemaking 提问。GraphRAG(Microsoft Research, arXiv:2404.16130, 2024)先用 LLM 从文本抽实体与关系建知识图谱, 再用 Leiden/Louvain 层次社区检测分组, 每个社区由 LLM 自下而上生成摘要(高层递归纳入低层), 最后对社区摘要 map-reduce 答全局问题——map 步各摘要独立并行出部分答案, reduce 步合成最终答案。
**独点2** 图式要素(Document/Chunk/Entity/Community 节点 + PART_OF/HAS_ENTITY/RELATES_TO/IN_COMMUNITY/PARENT_COMMUNITY 边)。两种检索：Global Community Summary Retriever 默认不做向量检索、直接取某层全部社区摘要分批喂 LLM(适合"总结整个数据集")；Local Retriever 先对实体 embedding 向量搜、再沿图遍历到相关实体/块/社区。DRIFT=社区搜索→生成后续局部问题→重排合并。用 GPT-4 评测时 GraphRAG 在全局 sensemaking 上显著强于 vector RAG(自建 LLM-as-judge 无 ground truth)。
**独点3** 代价与边界：预处理链条长(实体关系抽取→社区检测→社区摘要), LLM 摘要成本须权衡哪些步骤交给 LLM；固定版本知识库才划算, 高频变动语料的图重建昂贵。与 §r845A RRF(两路检索融合)、§r858B cross-encoder(合流后精排)分工：那两条优化"找得准", GraphRAG 解决"跨全库综合"这一向量 RAG 做不到的问题。与混合检索正交, 可叠加。豆包自留地 WB 0 落地。
**来源与判非**：arXiv:2404.16130 GraphRAG 原论文 PDF(From Local to Global/社区摘要/map-reduce/LLM-as-judge) + graphrag.com Global Community Summary Retriever(默认全取摘要/Leiden/DRIFT) + graphrag.com lexical graph(节点边类型) + graphrag.homes(五阶段流水线) + ima.qq.com GraphRAG 生态中文（WebSearch 2026-12-01 全文逐字）。