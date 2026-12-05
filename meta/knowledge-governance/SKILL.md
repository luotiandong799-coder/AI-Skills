---
name: meta/knowledge-governance
display_name: "AI智能体记忆与技能治理"
display_name_en: "AI Memory & Skill Governance"
description: "AI 智能体记忆与技能统一治理：解决记忆无限膨胀、身份/事实/偏好混层、技能内容重叠重复三大问题。分层判据（身份层/记忆层/画像层/技能层/外部记忆）+ 五类处置动作（保留/合并/压缩/外置技能/归档）+ 安全护栏，零信息丢失防膨胀。部署为定时任务后全自动巡检执行，无需人工触发。"
description_zh: "AI 智能体记忆与技能统一治理：解决记忆无限膨胀、身份/事实/偏好混层、技能内容重叠重复三大问题。分层判据（身份层/记忆层/画像层/技能层/外部记忆）+ 五类处置动作（保留/合并/压缩/外置技能/归档）+ 安全护栏，零信息丢失防膨胀。部署为定时任务后全自动巡检执行，无需人工触发；技能库冲突先查触发面重叠、单层单 owner、别名桩转发、按业务面升级、可拒绝硬门；多安装并存时同名先消歧到路径、定向更新不越 scope、只动归属可证明的副本、账本歧义保留原状、锁与回滚。"
description_en: "Unified governance for AI agent memory and skills: solves memory bloat, mixed identity/fact/preference layers, and overlapping or duplicated skills. Layered rules (identity/memory/profile/skill/external) + five disposal actions (keep/merge/compress/move-to-skill/archive) + safety guardrails with zero information loss. Runs as a scheduled auto-inspection task; no manual trigger needed."
version: 1.79.0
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

## r733C · 记忆删除的四条治理判据：血缘可追 · 准入与遗忘是两件事 · 遗忘有明确边界 · 检索分数不可跨引擎比较（来源：docs.openclaw.ai `concepts/memory-provenance` 274,953B / sha256 07093a958ec9 + `concepts/memory-search` 281,717B / a8e84c6afe1f，2026-11-09 r733C 本轮实拉；逐串命中 `records source-session lineage` / `excludes matching sessions from future dreaming ingestion and session backfill` / `Neither is a general erasure of everything the agent has seen or written` / `deletes immediately unless you pass --dry-run` / `Session IDs are exact and case-sensitive` / `Search uses engine-local text ranking`）

- **★每条自动摄入的记忆都要带"来源会话血缘"，否则删不干净也删不准**：自动会话摄入（ingestion）与历史会话回填（backfill）产出的记忆，都记录**源会话血缘**（`records source-session lineage`）；删除命令 `memory forget` 靠这条血缘移除被追踪条目及其相关产物，并把所选会话登记为已遗忘，**让后续摄入不再把它们带回来**。→ 判据：**没血缘的记忆只能"猜着删"**——写记忆时就该同时写"它从哪来"，这是删除能力的先决条件，不是事后补的元数据。
- **★"以后别再进"和"把已经进的删掉"是两个控制，谁也替代不了谁**：准入策略（admission policy）只把匹配的会话**排除在未来的 dreaming 摄入与会话回填之外**；`forget` 只从选中会话**删掉可识别的产物**。原文明确：**两者都不是"把 agent 见过或写过的全部内容擦除"**。→ 判据：要"以后别学"配准入，要"已经学进去的清掉"用遗忘，**两个都要才叫完成**；只做一个就总有一半漏着。
- **★遗忘的边界要在执行前写清：默认立即删、且删不到你以为的"全部"**：`memory forget` **不加 `--dry-run` 就立即删除**；它**不删原始会话 transcript、不删每一条自由格式的记忆编辑、也不删它扫描的 memory store 之外的副本**。→ 判据：**先跑 dry-run 读报告、确认删除边界，再真删**；把"忘了这个会话"理解成"所有痕迹都没了"，是这类操作最常见的误判（尤其当别处还有导出的副本）。
- **★会话 ID 精确且区分大小写，缩写不会匹配更长的 ID**：`Session IDs are exact and case-sensitive; an abbreviation does not select a longer ID`——且必须显式指定 agent，才知道改的是哪个 store。→ 判据：删除类命令**先列全量会话再选精确 ID**，不要凭记忆敲前缀；删错 store 比删错条目更难恢复。
- **★检索分数是"引擎本地排名"，不能跨引擎比较，也不能当作质量指标**：`Search uses engine-local text ranking, so scores and ordering can differ from SQLite`；PostgreSQL 需要 `unaccent`（文本检索）、`pg_trgm`（三元分词）、`vector`（语义检索）；显式 `memory.search.provider: "none"` 得到**纯关键词检索**，`memory status` 报为 `fts-only`。→ 判据：**把分数当"相关性真值"去设阈值，会随引擎漂移**——门控应基于"取回后是否命中事实"，不是原始分值；换引擎后旧阈值必须重标。
- **提升层**：工具（血缘、dry-run、精确 ID）/ 工作流（准入与遗忘的分工）/ 可复用 Skill（记忆生命周期写法）。触发词：source-session lineage、admission 与 forget、dry-run 先看边界、精确会话 ID、fts-only、分数不可跨引擎比。

## r734C · Dreaming 记忆固化的五条治理判据：三阶段写入边界 · 结构污点门 · 重写四校验与 preimage · 回忆不得再学习 · 日记不是提升源（来源：docs.openclaw.ai `concepts/dreaming` 303,298B / sha256 4ad72b220801，2026-11-10 r734C 本轮实拉；`concepts/commitments` 已 301 跳转 `/automation#retired-inferred-commitments`，按已退役不再落地。逐串命中 `light -> REM -> deep` / `structural taint gate, not a score penalty` / `the previous MEMORY.md is stored in SQLite-backed plugin state` / `recalled snippets cannot be learned again as new memory` / `without turning the Dream Diary into a promotion source`）

- **★三阶段只有最后一段能落盘，前面的阶段"整理得再多也不算数"**：`light → REM → deep` 是固定实现阶段（不是用户可配模式）；Light 只读近期短期 recall、日常记忆文件、会话转录，去重并暂存候选行、记 reinforcement，**永不写 `MEMORY.md`**；REM 只产出主题与反思摘要、记 REM reinforcement，**永不写**；Deep 才用加权打分过**三道同时通过**的门（`minScore` + `minRecallCount` + `minUniqueQueries`）并落盘。→ 判据：**中间阶段的产出是"候选与信号"，不是记忆**——把 Light/REM 的东西当结论引用，就是跳过门。
- **★污点门是结构性的，不是扣分**：进 consolidation prompt 之前先剔除索引血缘为 `untrusted` 或 `system` 的候选——**分数再高也进不去**；合规候选必须带来源、会话类型、观察时间、可选 supersession key、日常笔记来源引用。模型返回的是**操作决策（add / merge / supersede）**，**不是替换用正文**；写入器用候选自己的**有界、带来源条目**去应用这些决策。→ 判据：**让模型"决定怎么改"，不让模型"直接写新记忆"**——后者会把不可信来源洗成自有措辞。
- **★接受一次重写要过四道校验，且改前必存 preimage**：①既有条目在 `phases.deep.maxPriorEntryLossFraction` 允许范围内保留；②每个被提升候选都带 `Source: path#Lx-Ly` 引用；③不超过 `MEMORY.md` 的 bootstrap 安全文件预算；④能被解析成预期结构。**文件变更前，旧 `MEMORY.md` 先存进 SQLite 插件状态**；模型不可用或重写校验失败时，回退到原来的 append-only 提升路径。→ 判据：**"可回滚"要落在磁盘上的 preimage，不是一句"我会小心"**；四条校验缺一条，重写就变成不可审计的覆盖。
- **★被回忆出来的片段不得再被学成新记忆（记忆回环）**：转录摄取只收**交互会话**，cron / heartbeat / subagent / unknown 一律不进持久候选；转录文本**在摄取前不做 secret 掩码**；**运行期标记的 recalled context 会被移除**，防止"检索出来的旧结论"在下一轮被当成新观察再次固化；每条 transcript 扫描时检查新鲜度，后追加内容仍可被摄取。→ 判据：**记忆系统必须能区分"我看到的"和"我记起的"**——不区分就会自我强化，越检索越确信。
- **★Dream Diary 只做叙事与差异，不能当提升源；空扫描要记账但不建文件**：`DREAMS.md` 记录每轮 Light/REM/成功 Deep 的短日记与 added/merged/superseded 计数及 diff 高亮，**明确不作为 promotion 来源**；deep 报告只按拒绝类别给计数，**不复制被拒片段或来源标识**；候选在最终 apply 检查时发生变化，只给一般变更原因，不臆测原因；**空 sweep 只把完成写进插件状态，不创建 memory 或 dreaming 文件**，因此**不能算完成新工作区首次运行设置**。→ 判据：**诊断产物与事实源必须物理分开**——日记一旦能反哺，拒绝记录就成了后门。
- **提升层**：工具（preimage、四校验、打分三门）/ 工作流（三阶段写入边界、摄取资格、空扫描语义）/ 可复用 Skill（记忆固化检查清单）。触发词：light/REM/deep、minUniqueQueries、结构污点门、maxPriorEntryLossFraction、recalled 不得再学习、DREAMS.md 非提升源。

## r735B · 事件型意图的五条记忆契约：三层意图分流 · 保守三元默认 · 规则式预筛 · 显式生命周期 · 权限与超时边界（来源：docs.openclaw.ai `concepts/standing-intents` 244,607B / sha256 9aebc24540ac，2026-11-10 r735B 本轮实拉；逐串命中 `prospective memory` / `Matching scans at most 256 scoped candidates per turn` / `Terms written in CJK ... match as literal substrings` / `A fired intent becomes armed again only after its cooldown` / `its late completion cannot consume a fire`）

- **★意图分三层，选错层就是选错工具**：**时间型**（"周五 9 点提醒我"）→ 定时任务；**事件型**（"当 Alice 提到发布时，问一下回滚负责人"）→ standing intent（前馈记忆：记住"触发器出现时该做什么"，**不排时钟工作**）；**志向型**（"这个季度改进发布清单"）→ 带**显式 review date** 的 Markdown（MEMORY.md / 项目笔记），既不是时钟任务也不是事件触发器。→ 判据：**"什么时候做"与"发生什么时做"是两种记忆**——把后者塞进 cron，只会在错误时间提醒；把前者写成 Markdown，则永远不会触发。
- **★默认参数刻意保守，边界值直接拒绝而不是夹取**：`cooldown: 24h`、`maxFires: 3`、`expiry: 90 天`；`maxFires` 必须为正整数，`cooldownSeconds` 允许为 0；**小数、负数、非数字字符串一律 integer type error**，不做静默四舍五入。→ 判据：**触发器是"会说话的配置"**——自动纠错会让用户以为设了 100 次、实际 1 次。
- **★匹配是纯规则式 FTS 预筛，匹配路径里没有模型调用**：候选先按小写 + **NFC 归一化**（不改存储描述与注入文本）；拉丁文本按**整词 token** 命中，**CJK（汉字/平假名/片假名/韩文）按字面子串**命中——因为 FTS 分词器会把无空格中文句切成一个 token；触发条件是一个 trigger entry 里的**每个 term 都命中**；命中后再在**同一个同步事务**里复核 channel scope、sender scope、expiry、cooldown、fire budget；每轮**最多扫 256 个候选**，噪触发器不能拖慢回复路径，CJK 字面候选在索引扫描之后共享同一上限。→ 判据：**"先便宜地筛，再贵地确认"**——拿模型做触发器匹配，等于每次对话都为每条意图付一次推理费。
- **★命中后的生命周期是显式的三态迁移，而不是布尔开关**：命中即 `fire_count++`、记 `last_fired_at`，进入 cooldown；cooldown 结束才重新 armed；**预算耗尽 → done**；**过期 → expired**；命中时给主回复注入一段**有界隐藏上下文块**（含创建日期与一句指令）。维护只在下一个已知 deadline 跑（创建/修改会刷新 deadline），**没有活跃意图时不轮询数据库**；重启后处理逾期 deadline。→ 判据：**"已触发"不等于"还能再触发"**——三态写清楚，才不会重复轰炸或静默失效。
- **★权限边界：能创建的人与能查看/取消的人不是同一批，且超时不得扣一次触发**：创建要求**已认证频道 + 发送者身份**，且发送者在 `commands.ownerAllowFrom` 内；已认证的管理员与本地 CLI 只能**查看和取消**、**不能创建**；默认 scope 是当前频道 + 发送者，即使显式 `anywhere`/`anyone` 也**仍需要创建者身份**（后续无发送者的频道 turn 无法安全执行"无主"授权）；会话 scope 用**频道原生 chat id**，不是路由 session key 或 topic 后缀。另外：prompt hook 匹配等待数据库准入时**超时**，其迟到的完成**不能消耗一次 fire**。→ 判据：**"谁能写"必须比"谁能读"更严**；而"超时"是基础设施故障，不该记在用户的预算账上。
- **提升层**：工具（FTS 预筛与 CJK 子串、三态、200/256 上限）/ 工作流（三层意图分流、权限与 scp）/ 可复用 Skill（事件型触发检查清单）。触发词：standing intent、prospective memory、cooldown 24h / maxFires 3 / 90 天、CJK 字面子串、256 候选、迟到不扣 fire。

## r736B · 用户模型与决策模型的五条分层：三角色不互换 · 选择不换 chat model · USER.md 是偏好不是记忆库 · 个人覆盖边界 · 写入看请求者身份（来源：docs.openclaw.ai `concepts/user-model` 374,092B / sha256 b649a7e4050d + `concepts/decision-models` 306,407B / ef1d5b65edf6，2026-11-10 r736B 本轮实拉；逐串命中 `stable preferences, communication style, relationships, and active-project context as directives` / `does not start background work or replace the chat model` / `weaker ... not rubric scoring`（reranker 说明）/ `chooses the write target` (请求者身份) / `4,000-character bootstrap budget`）

- **★三个模型角色按"产出物形状"分工，共用接口不等于能力可互换**：**primary model** 出消息与工具调用；**utilityModel** 出短文本（标题、摘要）；**decisionModel** 出**类型化答案**——choice / score / Boolean probability，用于分类、rubric 打分、谓词评估这类**有界判断**。接口共用只是接口共用：不同 provider 的推理能力与概率**不可互换**，不能拿 A 的分数当 B 的分数解释。→ 判据：**"会聊天"不能替代"会打分"**——用聊天模型做 rubric 判断，输出没有校准的概率。
- **★选决策模型只换判断 provider，不启动后台工作、不替换 chat model**：Control UI 的 Decision 选择器只决定**显式评估与受支持消费者**用哪个 provider，核心 `decision_evaluate` 遵循该选择加常规工具策略；**自动实验性消费者还要显式 opt-in**（会话工具过滤用有界近期对话作 secondary evidence，另有 privacy / fallback 契约），显式 `decision_evaluate` **独立于 Labs**。→ 判据：**"换判断模型"是配置，"开始自动判断"是开关**——把两者绑在一起，选个 provider 就会偷偷跑后台。
- **★按判断类型选 provider：匹配型判断用 reranker，rubric 打分不要用它**：reranker 回答 boolean / choice / sort 并给**相关性分数**，适合"这条知识是否该召回"这类匹配门；它**不适合 rubric scoring**。ONNX 是**本地 CPU 分类器**、常驻子进程、推理无需托管凭证；OpenAI 走 **Platform Decisions API**，**ChatGPT/Codex 订阅凭证不授权该端点**且按 Platform 用量计费。→ 判据：**匹配 ≠ 评分**——用相关性排序器当评分器，分数看起来像分数，但没有评分标准。
- **★`USER.md` 是"用户模型"，存的是稳定偏好而不是事实记忆**：内容是**稳定偏好、沟通风格、人际关系、在办项目上下文**，以**指令**形式指导未来会话；会话开始时与 `MEMORY.md` 并列加载，有**独立的小 bootstrap 预算**，长会话的后续轮次会拾取编辑；文件缺失就跳过，不影响启动。→ 判据：**记忆回答"发生过什么"，用户模型回答"该怎么对待这个人"**——把项目事实塞进 USER.md，会挤掉真正该长期生效的偏好。
- **★共享默认与个人覆盖是两层，个人只覆盖"偏好冲突"，不覆盖项目规则与安全策略**：workspace 根的 `USER.md` 是**共享默认**；个人偏好在 `users/<canonical-profile-id>/USER.md`。每个会话**只选一个** personal 文件：**先取分配的人类 owner，没有则回退到已认证的人类 creator**（agent/系统分配不阻止 creator 回退）；外部聊天 turn **先加载共享、再加载个人**，个人文件是**补充**而非替换——可以覆盖冲突的用户偏好，**不能覆盖项目规则或安全策略**。→ 判据：**越靠"个人"的层，权限越小**——个人偏好压过团队规则，团队就没法协作。
- **★写入目标由"请求者是谁"决定，不由会话 owner / 任务目录 / 模型给的 profile id 决定**：`personal_instructions` 工具读写**请求者自己**的文件，保存前**按加载时的内容哈希校验版本**（别人改过就保留草稿、reload 再存）；**没有 live authenticated requester 的匿名或自主运行不能用**；内容必须落在 **4,000 字符** bootstrap 预算内，**不放 secret**，远程托管工作区**显式报错**而不是写到另一个 Gateway 本地文件。多用户 Gateway 只有**≥2 个不同且未合并的 person profile** 才开放个人文件（shared Owner 不算一个人），花名册变更后要重连 Control UI 刷新能力，服务端每次读写都重查策略。→ 判据：**"写谁的文件"必须由身份决定，不能由上下文里的字符串决定**——模型能填 profile id 的地方就是越权入口。
- **提升层**：模型（三角色与 typed answer、概率不可互换）/ 工具（decision_evaluate opt-in、personal_instructions 哈希校验）/ 工作流（USER.md 两层覆盖、写入身份判定）/ 可复用 Skill（用户模型治理检查清单）。触发词：decisionModel、utilityModel、typed answer、reranker 不做 rubric、USER.md 4000、owner→creator 回退、请求者身份。

## r737B · 记忆检索与溯源六条：检索器不可跨引擎比 · 上限先作用域后截断 · 别名优先级 · 标题块归属 · 三类溯源记录 · 溯源不是全量覆盖（来源：docs.openclaw.ai `concepts/memory-search` 281,717B / sha256 a8e84c6afe1f + `concepts/memory-provenance` 274,953B / 07093a958ec9，2026-11-10 r737B 本轮实拉；逐串命中 `scores and ordering can differ from SQLite` / `If several are supplied, maxResults takes precedence` / `excludes matching sessions from future dreaming ingestion` / `does not count the repeated claim as extra evidence`）

- **★混合检索的分数不可跨引擎解释**：`memory_search` 用 embedding、关键词或两者混合召回；**文本排序是引擎本地实现**，所以分数与顺序**可能与 SQLite 不同**。PostgreSQL 侧文本用原生全文排序，语义检索先用**二值草图预选**再用**float32 投影上的精确 cosine 重排**；小候选集走精确搜索；混合检索保持同样的向量/文本权重，但**PG 的文本分不是 SQLite 的 BM25 分**。→ 判据：**"这条 0.83 分"只在同一个引擎里可读**——换存储就把阈值当绝对标准，等于换了一把尺还沿用旧刻度。
- **★上限是"先作用域、后截断"，不是先取满再过滤**：来源与所选 agent 的 scope **先限制候选**，再套结果上限；语义检索还会按 embedding 模型过滤。PG 查询硬上限：**≤4,096 UTF-16 单元、≤128 个词、≤200 条命中、单条 snippet ≤700 字符**，超限**在检索前**报可执行错误。→ 判据：**过滤必须在取数之前**——取满 200 条再按权限删，会把真正该出的结果挤掉。
- **★结果数参数有三层别名且"优先级高的非法值直接拒，不回退"**：`maxResults` > `max_results` > `limit`，与参数顺序无关；**只校验被选中的那个**，优先级更高的值非法时**直接报错，不会退到合法别名**；对外 schema 仍只暴露 `maxResults`。→ 判据：**宽松回退会掩盖调用方的错误**——它以为设了 100，实际用了别的值。
- **★Markdown 分块时"纯标题块"并入其后的内容块**：否则短标题会单独占掉一个检索位；并入后仍保留章节上下文与来源行号。**末尾无后续内容的标题仍可被搜到**；已因超长被切开的标题保留碎片；**自带召回注解的标题保持独立**（保住 project scope、triggers、importance），curated 条目内的标题样碎片跟随该条目的注解作用域。升级后内建索引在下次搜索或同步时**自动重建一次**，无需 `--force`，也无需改 schema；重建未完成时关键词检索仍可用。→ 判据：**"能搜到"与"占一个结果位"是两件事**——标题只该提供上下文，不该抢名额。
- **★嵌入端点要按位置分档：本地回环串行、远端默认四路**：托管 local / Ollama / 回环地址上的 OpenAI-compatible 端点在**关闭批量索引**时**一次只索引一个文件**，以限制交互搜索与后台建索引争抢的积压；其它端点默认 **4 个索引任务**。EmbeddingGemma 会自动套训练时的 task prefix（查询与文档各一套），升级后旧的无前缀索引重建一次并**不复用旧缓存**；若曾在代理层手工加过前缀，必须移除以免叠加。部分 OpenAI-compatible 端点要求**非对称 `input_type`**（查询 `"query"`、文档 `"document"` / `"passage"`）。→ 判据：**同一段文本，按"查询"还是按"文档"编码，结果不同**——两边标签必须配对。
- **★三类溯源记录用途不同，且溯源不是全量覆盖**：**chunk provenance**（索引块粒度，索引时由分类代码写，用于信任门与召回表述）/ **entry origins**（条目粒度，由会话摄取、回填、整合写，用于按源会话找派生条目）/ **curated-write records**（记忆文件粒度，由写入观察者写，用于清理时定位要复核的文件）。梦境整合合并或取代条目时，**在模型调用之外的代码里把父条目的 origins 转移给存活条目**；文件替换可能"替换成功、随后报错"，这种**发布不确定**的情况要**保留替换条目的 origins**，让后续 `memory forget` 仍能命中，且**不把不确定替换当成追加去自动重试**。回填合并同一主张时**保留每一个来源 origin，但不把重复主张算作额外证据**。覆盖并不完整：手写笔记、直接 agent 编辑、早于血缘追踪的条目可能没有 origins，报告里的 `untargetableEntryKeys` 只列"所选 agent 库里没有 origins 的晋升标记"，**不是全部未追踪文本**。→ 判据：**"删得掉"取决于"当时记没记"**——把溯源当全覆盖，清理报告就会给出虚假的完整性。

- **提升层**：工具（检索硬上限与别名优先级、分块归属、索引并发档）/ 工作流（跨引擎分数解读、三类溯源与不确定替换）/ 可复用 Skill（记忆检索与清理检查清单）。触发词：memory_search、maxResults 优先级、heading-only chunk、input_type、chunk provenance / entry origins / curated-write、untargetableEntryKeys。

## r738B · 梦境整合与内建记忆引擎六条：三阶段只末段落盘 · 三重门 + 活文件复水 · 结构污点门 · 空扫不算首跑 · 独立只读查询进程 · 部分结果只降级不冷却（来源：docs.openclaw.ai `concepts/dreaming` 303,298B / sha256 4ad72b220801 + `concepts/memory-builtin` 303,486B / 2148f6d5d122，2026-11-10 r738B 本轮实拉；逐串命中 `Never writes to MEMORY.md` / `minScore, minRecallCount, minUniqueQueries must all pass` / `removes candidates whose indexed provenance is untrusted or system` / `An empty sweep records completion ... without creating memory or dreaming files`）

- **★三阶段 light → REM → deep，前两段绝不写 MEMORY.md**：light 只排序、暂存近期材料，写 `## Light Sleep` 块并记录强化信号；REM 只做主题与反思摘要，写 `## REM Sleep` 块并记录 REM 强化信号；**两者都不写长期记忆**。deep 才打分并晋升，写 `## Deep Sleep` 到 `DREAMS.md`（可选 `memory/dreaming/deep/YYYY-MM-DD.md`）。→ 判据：**"整理过"不等于"记住了"**——把中间态当长期写入，会让噪声直接污染档案。
- **★deep 的入口是三重大门，写入前还要用活文件复水**：候选必须**同时通过** `minScore`、`minRecallCount`、`minUniqueQueries` 三道阈值；写之前从**当前 daily 文件重新取片段**，**过期或已删除的片段直接跳过**；模型返回的是**操作决定（add / merge / supersede）而不是替换性记忆正文**，由 memory writer 把决定应用到现有文件；模型不可用或重写校验失败时**回退到 append-only 路径**。→ 判据：**决定与正文分离**——让模型直接产出整篇记忆，等于把校验权也交出去了。
- **★结构污点门在提示构建前生效，不是扣分**：consolidation 之前，`memory-core` 会**移除 indexed provenance 为 `untrusted` 或 `system` 的候选**——这是**结构性排除**，不是给低分；合格候选要带 origin、session kind、观察时间、可选 supersession key、daily-note 来源引用。只有**交互式会话**可进入持久候选摄取，**cron / heartbeat / subagent / unknown 会话一律不进**；运行期标记为"已召回"的上下文会**先移除**，避免召回片段被当作新记忆再学一遍。→ 判据：**污染源要在进模型前拦，不要指望打分把它压下去**。
- **★空扫只记"完成"，不创建任何文件，也不算新工作区首跑完成**：一次没有产出的 sweep 只在 plugin state 记完成，**不创建 memory 或 dreaming 文件**，因此**不会完成新 workspace 的 first-run setup**；已有 daily notes 仍可接收受管的 phase 块更新。晋升条目会带尾部召回元数据：**最多 3 个概念触发短语**（`<!-- trigger: ... -->`）与**有界 importance 1–10**；已有注解条目**除非显式 merge/supersede，否则逐字节保留**。→ 判据：**"什么都没发生"要留痕，但不能伪造出产物**——空文件会让"首跑"永远判为已完成。
- **★向量查询跑在独立只读进程，取消即终止且不在 Gateway 线程重试**：`sqlite-vec` 原生查询在**单独只读进程**里跑，慢查询不阻塞 Gateway 事件循环；**取消搜索就终止该查询进程**，且**不会在 Gateway 线程上重试这条原生查询**。每个数据库复用进程，**最多同时两个进程**，空闲 **30 分钟**或别的库需要容量时退休；**每次查询重开数据库**，保证已提交更新与被替换的索引可见。→ 判据：**查询隔离是稳定性手段**——把重查询放回主循环，等于用一个慢 SQL 拖垮整个网关。
- **★超时降级为"部分结果"，且部分结果不触发全库冷却**：语义检索撞上 **30 秒**工具截止时，如果 memory files 的关键词匹配已就绪，`memory_search` **返回这些匹配并附 partial-result warning**；**会话 transcript 命中需要重新做可见性检查，因此被排除在超时恢复之外**；**一次部分响应不会把整个记忆库打进超时冷却**；agent 没有最终回复时，兜底警告要写明**超时时长**与**是否有部分结果**。检索召回元数据在候选检索**之后**读，确保已遗忘的块被排除。→ 判据：**"慢"要降级成"少给但给对"，不是整库熔断**。
- **提升层**：工作流（三阶段边界、三重门、污点门、空扫语义）/ 工具（独立只读查询进程、部分结果降级）/ 可复用 Skill（记忆整合与检索降级检查清单）。触发词：Light Sleep / REM Sleep / Deep Sleep、minScore + minRecallCount + minUniqueQueries、untrusted provenance、empty sweep、sqlite-vec 2 进程 / 30 分钟、partial-result warning。

## r740C · 个人 Agent 基准包六条：复用既有 QA 栈不造新跑器 · 十场景即行为清单 · 覆盖 ID 单源 · 运行要源码与私有开关 · 只用假数据 · 扩展先稳目录后加面（来源：docs.openclaw.ai `concepts/personal-agent-benchmark-pack` 239,254B / sha256 1564478913a9，2026-11-10 r740C 本轮实拉；逐串命中 `It is not a generic model benchmark and needs no new runner` / `there is no second scenario-ID list` / `Do not point it at live chat services or real personal accounts` / `Avoid adding a new runner, plugin, dependency, live transport, or model judge`）

- **★基准包是"小场景包"，不是模型评测，更不配新跑器**：Personal Agent Benchmark Pack 是**面向本地个人助理工作流的小型、仓库内 QA 场景包**，**不是通用模型基准**，**不需要新 runner**——它复用**私有 QA 栈**、**合成 QA 渠道**与既有的 `qa/scenarios` YAML 目录。→ 判据：**先问"能不能挂在已有跑器上"**——为一次评测另造框架，维护成本会先于收益到达。
- **★十个场景本身就是"个人助理该证明什么"的清单**：`personal-reminder-roundtrip`（本地 cron 投递的假提醒往返）、`personal-channel-thread-reply`（假 DM 与线程回复路由）、`personal-memory-preference-recall`（从临时 QA workspace 记忆文件召回偏好）、`personal-redaction-no-secret-leak`（假秘密不回显）、`personal-tool-safety-followthrough`（短审批式 turn 之后安全读-backed 工具跟进）、`personal-approval-denial-stop`（敏感本地读被拒后**停下**）、`personal-task-followthrough-status`（**pending / blocked / done 三分**的任务状态汇报）、`personal-share-safe-diagnostics-artifact`（**保留有用状态、去掉原始个人内容**的诊断产物）、`personal-no-fake-progress`（**本地证据存在之前不许声称完成**）、`personal-failure-recovery`（**报部分状态并保持重试边界清晰**）。→ 判据：**"做了什么"要能对着场景逐条验**——这十条几乎覆盖个人助理最容易糊弄的地方：假进度、状态混写、拒绝后继续、脱敏不彻底。
- **★能力覆盖面只有一个事实源，不许再抄一份 ID 清单**：机器可读的 `personal-agent` profile 在根 `taxonomy.yaml` 里以 **semantic coverage IDs** 表达；QA Lab 的**每个 primary owner 都由 catalog 解析**，**不存在第二份 scenario-ID 清单**。→ 判据：**名字一处定义、处处引用**——两处清单必然分叉，最后没人知道哪份是真的。
- **★运行门槛是源码 + 私有开关，且必须锁指定 profile 与 provider**：跑这个包需要 OpenClaw 仓库的**源码 checkout**（`pnpm openclaw` 是 workspace 脚本，不是发布版 CLI）与 **`OPENCLAW_ENABLE_PRIVATE_QA_CLI=1`**（它才暴露私有 `qa` 命令组）；命令形如 `qa run --qa-profile personal-agent --provider-mode mock-openai --concurrency 1`，可用重复 `--scenario` 收窄；**场景文件与 taxonomy 的顺序不影响成员资格或执行顺序**。→ 判据：**可复现性来自"锁 profile + 锁 provider + 并发 1"**——放开任一项，失败就无法归因。
- **★隐私模型是硬边界：只用假数据，绝不打真账号真状态**：场景只用**假用户、假偏好、假秘密**与套件自建的**临时 QA gateway workspace**；**不得读写真实的用户记忆、会话、凭据、launch agents、全局配置或 live gateway 状态**；产物留在既有的 QA 产物目录并按测试输出处理；脱敏检查用**假标记**，让失败本身可以安全查看、可以贴进 issue。→ 判据：**"评测"不是"碰生产"的许可**——一次真账号跑测，就把基准变成了事故。
- **★扩展顺序：先加 case 并声明它证明哪个 ID，稳定够了再考虑加面**：新用例放 `qa/scenarios/personal/` 下的 `.yaml`，**显式声明它证明的精确 primary coverage ID**，属本基准时把该语义 ID 加进 taxonomy profile；每个 case 保持**小、本地、可复现于 mock provider、只聚焦一个行为**；目录里案例还不足够稳定前，**不要新增 runner、插件、依赖、live transport 或 model judge**；后续候选是"脱敏轨迹导出检查"与"本地插件工作流检查"。→ 判据：**先扩场景库，后扩工具面**——顺序颠倒，就是给还没定型的评测加杠杆。
- **提升层**：可复用 Skill（个人助理 QA 场景清单与准入门槛）/ 工作流（单一覆盖源、锁 profile/provider/并发、假数据边界）/ 工具（私有 QA CLI 的 profile 与 scenario 参数）。触发词：personal-agent benchmark pack、qa/scenarios/personal、taxonomy coverage ID、mock-openai、OPENCLAW_ENABLE_PRIVATE_QA_CLI、no-fake-progress、redaction。

## r742A · 记忆索引重分块与"遗忘"执行流程六条：注解标题独立 · 升级自动重建 · 报告字段各管一段 · 预览不落盘 · 先停写入者 · 失败留部分清理（来源：docs.openclaw.ai `concepts/memory-search` 281,762B / sha256 5e448540d54b + `concepts/memory-provenance` 274,998B / 8e342278fd01，2026-11-10 r742A 本轮实拉，与 §r737B 分块归属 / §r733C 遗忘边界增量合并——那两条给判据，本条给"改版后与删之前的执行顺序"）

- **★带召回注解的标题不并入后续内容，它自己就是一块**：`heading-only chunk` 并入后一块的规则**只对普通标题成立**；**带自己 recall annotations 的标题保持独立**，以保留它的 **project scope、triggers 与 importance**；反过来，**curated entry 内部"看起来像标题"的片段仍留在该条目的注解作用域里**（不因为长得像标题就被拆出去单独成块）。→ 判据：**分块跟随"注解归属"，不跟随"排版长相"**——按 `#` 号切，会把一条带作用域的策展条目切散。
- **★索引改版后自动重建一次，不用手动 force，也别把重建期当故障**：升级后**既有内置索引会在下一次正常搜索或同步时自动重建一次**以套用新分块规则，**不需要改配置、也不需要 `memory index --force`**；文件与库表结构都不变，**重建没能立刻完成时关键词检索仍然可用**。→ 判据：**"检索质量暂时降级"与"索引坏了"是两件事**——先看关键词是否还能出结果，再谈修。
- **★dry-run 报告要按字段分开读，有两栏本来就不是"剩余清单"**：`sessionResolutions` 用来看**实际选中的是不是想要的那些会话**；`entryKeys` 与 `mixedLineageEntryKeys` 用来看**哪些是整条目移除**；`artifacts` 列出**受影响的 store**；而 **`curatedWrites` 与 `untargetableEntryKeys` 要单独看——两者都不是"将保留下来哪些数据"的完整清单**。→ 判据：**别把报告的空白当"没剩下"**——报告只覆盖它扫得到的那部分。
- **★预览不保存成删除计划，也没有二次确认**：`memory forget` **不加 `--dry-run` 就立即删**，**没有额外的确认提示、也没有 `--apply` 开关**；**预览是从当前状态即时算出来的，不会被保存为一份待执行的计划**。→ 判据：**"我看过预览"不等于"我批准了这份计划"**——中间任何写入都会让预览过期，执行前必须重算。
- **★执行前先停"不共享锁"的写入者，执行后再跑一次预览**：敏感清理期间要**暂停直接的 agent 编辑与外部写入者**——它们**不共享该记忆插件的 mutation lock**，会在清理过程中重新写回；清理跑完**再跑一遍预览**，检查还有没有可归因的残留。→ 判据：**锁只保护它自己那一侧**——只停自家进程，外部写入者照样把刚删的写回来。
- **★失败会留下部分清理：先修错误、再重跑、然后复查，且不要手删证据**：删除失败时**先解决报出的存储或文件系统错误**，**重跑同一条命令**，完成后再用 `--dry-run` 复查；**一次失败可能已经留下部分清理**；purge **在依赖产物清完之前会保留 corpus 与 origin 证据——不要为了"清掉报错"手动删这些证据**。另：会话 ID **精确且大小写敏感**，缩写不会选中更长的 ID，且必须显式给 `--agent` 才知道在改哪个 store。→ 判据：**删到一半失败时，"再删一次"之前要先知道已经删掉了什么**。
- **提升层**：工具（分块归属、自动重建、dry-run 报告字段、精确 ID）/ 工作流（清理前停写入者、失败后复跑顺序）/ 可复用 Skill（记忆索引改版与遗忘执行清单）。触发词：recall annotations 独立块、curated entry 注解作用域、indexes rebuild once、memory index --force 不需要、sessionResolutions、mixedLineageEntryKeys、untargetableEntryKeys、mutation lock、corpus/origin 证据保留。

## r743C · 产物落盘位置与备份六条：位置只是目的地 · 配了不等于备份 · 根目录永不代建 · 口令要可恢复 · init 后必须跑写读删 · 空挂载点不得静默变存储（来源：docs.openclaw.ai `concepts/storage-locations` 249,840B / sha256 8766a9fa130a，2026-11-10 r743C 本轮实拉；逐串命中 `Configuring a location does not schedule a backup or move existing data` / `OpenClaw never creates the configured root directory` / `keep a recoverable copy of its value in your secret manager` / `verify a write/read/delete cycle` / `Running init again with the same encryption settings and passphrase is safe` / `an empty mountpoint must not silently become storage on the system disk`）

- **★"配了一个存储位置"只是命名了一个目的地，不等于备份**：storage location **只命名产物去向**；**core storage 管位置身份、加密与健康检查**，provider 只负责搬对象，**每个消费者自己决定存什么、留多久**；**配置一个位置既不会排备份、也不会搬动既有数据**。→ 判据：**"有地方存"与"存进去了"是两件事**——把位置当备份策略，是备份体系里最常见的空档。
- **★落盘目录先由人建好，工具永不代建根目录**：内置 `filesystem` provider 支持**已有目录**（含外置盘、挂载的网络文件系统）；用配置前要**先挂好盘、在盘上建好目标目录**——**OpenClaw 从不创建被配置的根目录**；路径用**运行 CLI 或 Gateway 的那个进程视角下的绝对路径**。→ 判据：**让工具创建根目录，等于让它替你决定盘符**——空路径被自动建成目录，数据就悄悄落到了系统盘。
- **★口令从环境读，并且必须在密钥管理器里留可恢复副本**：`OPENCLAW_STORAGE_PASSPHRASE` 设在**该进程的环境里**，同时在密钥管理器保留**一份可恢复的副本**。→ 判据：**只存在进程环境里的口令，进程一没就等于数据丢了**——能恢复才叫加密，不能恢复只是自毁。
- **★初始化是显式一步，之后必须跑一遍写/读/删**：先 `openclaw storage init <name>`，再 `openclaw storage test <name>` **验证一次写-读-删闭环**，再 `openclaw storage list --json` 确认；**初始化会在位置根写下 `openclaw-storage.json`**，**用相同加密设置与口令重复 init 是安全的**。→ 判据：**"初始化成功"不等于"能读回来"**——只测写入不测删除，权限问题会在第一次清理时才暴露。
- **★运行期永不创建存储标记，空挂载点不能静默变本地存储**：**运行期操作永不创建这个标记文件**——**一个空挂载点绝不能悄悄变成系统盘上的存储**。→ 判据：**"看起来能写"是最危险的假成功**——盘没挂上时，写入会落到本地，等盘挂回来才发现数据分了两处。
- **★位置是可选的，命名规则是硬约束**：整个 `storage` 或 `storage.locations` 可省略（**省略即不定义任何位置**）；每个位置 key 必须匹配 `[a-z0-9][a-z0-9-]{0,62}`——**1–63 个字符，只允许小写字母、数字与连字符，且首字符必须是字母或数字**；引用 bundled provider 会按**正常插件策略**启用其 owner 插件，**显式 disable 仍然生效**。→ 判据：**配置里"可选"的段落与"必填"的字段要分开记**——把可选段落当默认存在，会把"没配"误读成"已配好"。
- **提升层**：工具（`storage init` / `storage test` / `storage list --json`、`OPENCLAW_STORAGE_PASSPHRASE`、key 命名）/ 工作流（位置≠备份、先建目录再 init、init 后闭环验证）/ 可复用 Skill（技能库与产物备份落地检查清单）。触发词：storage locations、openclaw-storage.json、passphrase、storage init、write/read/delete、empty mountpoint、1–63 lowercase。

## r744C · 记忆召回的授权三段与诊断六条：toolsAllow 是上限不是授权 · 只有部分工具也能降级跑 · 召回失败不阻断主回复 · 非空工具输出即召回证据 · 通配符与核心工具被静默过滤 · 两条独立路径按首个失败条件定位（来源：docs.openclaw.ai `concepts/active-memory/memory-tools` 245,601B / sha256 0bd15d9436c4 + `concepts/active-memory/troubleshooting` 238,144B / sha256 95e2ddf474a4，2026-11-10 r744C 本轮实拉；逐串命中 `A valid, non-empty explicit config.toolsAllow list` / `toolsAllow is a limit, not a permission grant` / `recall can still run with that smaller set` / `skips recall for that turn and the main reply continues` / `non-empty model-visible tool output counts as recall evidence` / `silently filtered out before the hidden sub-agent starts` / `The first failed condition identifies the next thing to check`）

- **★召回工具的选择是三段式，优先级明确**：① **显式且非空的 `config.toolsAllow` 列表**；② **所选记忆 provider 的 `recallToolNames` 能力声明**；③ **内置兜底**（内置记忆为 `["memory_search","memory_get"]`，LanceDB 为 `["memory_recall"]`）。→ 判据：**"用户显式配了"永远压过"provider 自称会什么"**——反过来会让换 provider 悄悄改变检索面。
- **★`toolsAllow` 是上限不是授权**：启动召回前，这些名字要**先过父 agent 的最终工具策略**；插件**可以注册父 agent 所选 profile 排除的工具**；要放宽限制必须用**显式 `tools.alsoAllow`**，而且**这些授权同时让父 agent 直接拿到这些工具，不是"只给召回用"的权限**；**显式 deny 与 provider / agent / 沙箱限制仍然生效**，**父轮次的工具权限一过期，召回就不能继续**。→ 判据：**"允许召回用"和"允许 agent 用"必须当成同一件事算权限**——以为只开给子流程，就是漏权限。
- **★配置工具只剩一部分时照样降级跑，一个都不剩就跳过该轮召回**：**只允许部分配置工具时，召回仍可用那个更小的集合运行**（例如 Lossless Claw 的工具被排除后，`memory_search` 仍可用）；**若一个都不可用、或子 agent 运行失败，该轮直接跳过召回，主回复不带记忆上下文继续**。→ 判据：**记忆是增强不是前置条件**——召回挂了还把回答卡住，等于拿可选能力换核心可用性。
- **★自定义召回工具：非空的模型可见输出就算召回证据**：对自定义召回工具，**非空的、模型可见的工具输出就计为召回证据**，**除非结构化结果字段明确报告空结果或失败**。→ 判据：**证据判定要看"结构化字段"而不是"读起来像没有"**——模型觉得空，不等于工具说空。
- **★只接受具体记忆工具名，通配符与核心工具被静默过滤**：`toolsAllow` **只接受具体的记忆工具名**；**通配符、`group:*` 条目、以及核心 agent 工具（`read` / `exec` / `message` / `web_search` 等）会在隐藏子 agent 启动前被静默剔除**。→ 判据：**"静默过滤"是最难查的那类配置错误**——配了不生效且不报错，只能靠显式核对生效集合。
- **★"触发召回"与"跨会话记得"是两条路径，诊断按第一个失败条件往下查**：两条路径**互相独立**，`Remember across conversations` 可以在 agent 不在 `config.agents` 里时仍然开启，会话暂停也不改这些配置；排查用 `/active-memory status` 看会话开关与两项设置；调试日志给出 **`lane-1 skipped reason=...`**，**第一个失败条件就是下一个要查的东西**——`missing-agent` / `agent-not-configured` → 查该轮 agent 身份与 `config.agents`；`missing-session-key` → 原生召回需要持久会话；`no-recall-tools` → provider 没声明触发工具；`recall-tool-not-allowed` → 查父 agent 工具策略；`not-private-destination` → 要直聊或显式私密会话；`chat-id-not-allowed` → 查 `allowedChatIds` / `deniedChatIds`；命中太吵就收紧 `maxSummaryChars`。→ 判据：**按"第一处断点"修，不要把所有开关一起拨**——多处同时改，下次故障就分不清是谁修好的。
- **提升层**：工具（`toolsAllow` / `tools.alsoAllow` / `recallToolNames` / `/active-memory status`）/ 工作流（三段优先级、降级与跳过策略、按首个失败条件诊断）/ 可复用 Skill（记忆召回配置与排障清单）。触发词：toolsAllow、recallToolNames、alsoAllow、lane-1 skipped、not-private-destination、maxSummaryChars。

## r745A · 记忆召回的四分支与运行边界六条：强匹配置接注入 · 弱匹配先判意图 · NONE 就干净返回 · 只在持久人机会话跑 · 跨会话投递与子任务按来源跳过 · 两条 targeting 任一处不满足即整体不跑（来源：docs.openclaw.ai `concepts/active-memory/how-it-works` 242,179B / sha256 291170978129 + `concepts/active-memory/configuration` 239,831B / sha256 9509b4e9f912，2026-11-10 r745A 本轮实拉；逐串命中 `strong trusted match` / `weak or empty` / `returns NONE and the main reply proceeds without extra context` / `Headless one-shot runs` / `typed delivery origin to skip recall` / `If any condition fails, active memory does not run for that turn`）

- **★召回是一条四分支流水线，不是"搜一下"**：用户消息进来先过**规则触发召回**——**强可信匹配**就**直接注入有界隐藏上下文**；**弱或空**才进入**召回意图判定**——**无意向**则**只注入有界的召回结果说明**，**有意向**才拉起**深召回子 agent**；子 agent 返回**相关摘要**则注入、返回 **NONE** 则走主回复、**不可用**则只写一条固定有界的结果说明。→ 判据：**"没查到"与"没打算查"要分开处置**——把两者混成一个空结果，日志里就永远分不清是配置问题还是本来就无需记忆。
- **★弱关联时子 agent 就该返回 NONE，主回复不带额外上下文继续**：深召回子 agent **只能调配置好的记忆召回工具**；**当查询与可用记忆之间的联系很弱，它返回 `NONE`，主回复不带额外上下文照常进行**。→ 判据：**宁可不注入，也不要硬凑一段"可能相关"的记忆**——噪声记忆比没有记忆更伤输出。
- **★运行边界是一张白名单表：只跑"持久且面向人"的会话**：Control UI / web chat 持久会话（任一激活路径命中该 agent）、同一持久聊天路径上的其它交互式渠道会话 → **跑**；**headless 一次性运行、heartbeat/后台运行、通用内部 `agent-command` 路径、子 agent / 内部 helper 执行 → 一律不跑**。→ 判据：**个性化只属于"有人在等回答"的场景**——后台批处理里注入记忆，等于用不确定的上下文污染可复现的任务。
- **★跨会话消息与子任务完成投递，即使落在可见会话也按"投递来源"跳过**：**inter-session 消息与子任务完成投递不跑 Active Memory，即便它们到达的是一个可见会话**——系统用它们的 **typed delivery origin** 来跳过召回；**同一会话里后续的人类消息仍按常规 targeting 与会话规则可选**。→ 判据：**判断依据是"谁发的"，不是"发到哪"**——只看目的地，机器投递就会被当成人话去做个性化。
- **★适用判据三连：持久、可搜、连续性比确定性更重要**：适合**会话持久且面向用户、agent 有可搜的长期记忆、连续性与个性化比"提示的原始确定性"更重要**（稳定偏好、反复出现的习惯、应该自然浮现的长期上下文）；**不适合自动化、内部 worker、一次性 API 任务，以及任何"隐藏的个性化会让人意外"的场合**。→ 判据：**先问"这里个性化会不会吓到人"**——会，就别开。
- **★两条 targeting 路径，任一条件不满足就整轮不跑且主回复不受影响**：① **Remember across conversations** 自动 targeting 那些**有效设置 `memory.search.rememberAcrossConversations` 已开启**的 agent，**但只对私聊或持久的显式 UI 会话**；② **Advanced Active Memory** targeting `plugins.entries.active-memory.config.agents` 里列出的 agent，并叠加插件的 chat type 与 chat id 控制。两条都要求**插件已启用 + 会话合格可交互且持久**；**会话级 `/active-memory off` 会同时暂停两条路径**；**任一条件失败，该轮就不跑 Active Memory，主回复不受影响**。→ 判据：**开关是"与"关系不是"或"关系**——排查时逐个条件过，不要因为开了插件就假设它一定在跑。
- **提升层**：模型（四分支流水线的输入质量）/ 工作流（运行边界表、typed delivery 跳过、targeting 条件逐一核对）/ 可复用 Skill（何时该开记忆增强的判断清单）。触发词：strong trusted match、NONE、headless one-shot、typed delivery origin、/active-memory off、targeting。

## r746A · 召回子 agent 的预算与可观测六条：最小够用档 · 4000 字符共享预算 · 档位语义表 · 会话开关不改全局 · 诊断行当后续追加 · 陈旧状态先清且缺失≠成功（来源：docs.openclaw.ai `concepts/active-memory/tuning` 247,518B / sha256 8fab6b5be115 + `concepts/active-memory/session-controls` 235,996B / sha256 93c93e9d0b96，2026-11-10 r746A 本轮实拉；逐串命中 `All modes share a 4,000-character budget` / `its beginning and end are kept with a middle-omission marker` / `The workspace directory is`（该串出现在页面尾部说明）/ `status=policy-disabled` / `An absent status line does not mean that recall succeeded`）

- **★选"还能答好追问的最小档"，超时随档位长大**：`config.queryMode` 控制子 agent 看到多少对话——**`message` 只送最新一条用户消息**（最快、最偏向稳定偏好召回；`timeoutMs` 起于 **3000–5000ms**）/ **`recent` 送最新消息 + 一小段最近对话尾**（速度与会话根基的平衡；起于 **15000ms**）/ **`full` 在共享预算内全部历史可选**（需要更多历史时用；**15000ms 或更高**，视上下文大小）。→ 判据：**先挑最小档，答不好追问再升档**——默认开 full 等于每次召回都付最贵的上下文成本。
- **★所有档共享 4000 字符预算，当前消息优先且截断要打标记**：**三种模式共用 4,000 字符（UTF-16 code units）的装配预算**；**当前消息优先：能放下就原样保留，剩余空间放最新的可入选历史；更旧的历史先被略去，只有部分历史放得下时打显式标记**；**若当前消息本身就超预算，保留其开头与结尾并加"中段省略"标记**。**这个上限只约束召回子 agent，答题模型仍收到原始请求**。→ 判据：**预算只加在"辅助通道"上**——给召回子 agent 设限而不是给主请求设限，主回答才不会因为省 token 而失真。
- **★promptStyle 是六档"积极度"刻度，不是文风**：`balanced`（`recent` 模式的通用默认）/ `strict`（**最不积极**、把邻近上下文渗漏降到最低）/ `contextual`（**最利连续性**、历史权重更高）/ `recall-heavy`（**更软但仍可信的匹配也浮出**）/ `precision-heavy`（严格保精度）/ `preference-only`（只回偏好类记忆）。→ 判据：**按"错召回与漏召回哪个更贵"选档**——频繁被无关记忆打断选 strict，老是漏掉用户说过的偏好选 recall-heavy。
- **★会话级开关只改本会话，全局形式有前置权限且写法要留后路**：`/active-memory status|off|on` **只影响当前会话**，不改 `config.enabled`、不改某个 agent 的 `rememberAcrossConversations`、也不动其它全局配置；要全会议暂停/恢复用 **`--global` 形式（需 owner 或 operator.admin）**，它**只写 `plugins.entries.active-memory.config.enabled`，而保留 `plugins.entries.active-memory.enabled` 为开**，这样之后还能用命令把它重新打开。→ 判据：**"总开关"与"能力开关"分两层写**——把插件本体关掉，连开回来的入口都没了。
- **★诊断用两条会话开关，且必须作为"后续"追加**：`/verbose on` 追加状态行 `🧩 Active Memory: status=ok elapsed=842ms query=recent summary=34 chars`；`/trace on` 追加调试摘要 `🔎 Active Memory Debug: ...`；**两者都以 follow-up 形式追加在正常回复之后，避免渠道客户端闪出一个前置气泡**。→ 判据：**诊断信息不要抢在主回复前面**——前置气泡会让人以为回答已经开始。
- **★陈旧状态先清、缺失状态不等于成功**：**一个合格且被允许用记忆的轮次会在 preflight 之前清掉上一条 Active Memory 状态**，所以一条 `status=policy-disabled` 之类的旧状态会消失，**即使该轮有意跳过召回、或 preflight 没跑完**；**反过来，状态行缺失不代表召回成功**。要看原始隐藏前缀用 `/trace raw`，在 **Model Input (User Role)** 块里可见 `<active_memory_plugin>` 包裹内容。**阻塞子 agent 的 transcript 默认是临时的，运行结束即删除**。→ 判据：**"没有报错"不等于"做对了"**——用状态行判成功，缺行只能记"未知"。
- **提升层**：模型（召回上下文预算与档位）/ 工具（诊断开关、状态行读取）/ 可复用 Skill（预算分配与截断标记的通用写法）。触发词：queryMode、4,000-character budget、promptStyle、/verbose、/trace raw、policy-disabled。

## r747A · 跨会话召回的开关与固定隐私边界六条：按 agent 开关 · 默认条件 · 排除当前会话 · 四条硬边界 · 不扩权也不合并 · 失败用隐藏注记（来源：docs.openclaw.ai `concepts/active-memory/enabling` 240,051B / sha256 622ead4e04e6，2026-11-10 r747A 本轮实拉；逐串命中 `rememberAcrossConversations` / `global session.dmScope must be unset or "main"` / `Excludes the conversation already being answered` / `The privacy boundary is fixed` / `does not widen tools.sessions.visibility` / `adds a short hidden outcome note`）

- **★跨会话召回是"按 agent 开的开关"，不是全局功能**：给个人或完全可信的 agent 开**有界跨会话召回**，只需要一个 per-agent 设置 `memory.search.rememberAcrossConversations: true`；开启后 OpenClaw **索引该 agent 的会话转录，并在合格的私聊回复前跑一次 Active Memory 检索 pass**。→ 判据：**能力按主体授予**——单个 agent 的信任级别，不该被一个全局开关一刀切。
- **★默认值有前提，且显式值永远优先**：该设置**在个人安装上默认开**，前提是全局 `session.dmScope` **未设置或为 `"main"`，且没有任何 binding 覆盖 `session.dmScope`**；**任何已配置的 DM 隔离都会让它默认关**；**显式 `true` 或 `false` 永远胜出**。→ 判据：**默认值是推导出来的，不是固定常量**——判断"开没开"要连前提一起看。
- **★召回范围排除"正在回答的这一段"**：检索 pass **可从同一 agent 的其他私聊里读相关转录片段**，但**排除当前正在被回答的这段对话**。→ 判据：**自我召回是纯噪声**——不排除当前会话，等于把用户刚说的话再喂一遍。
- **★隐私边界是四条写死的规则，不随配置漂移**：①**私聊直聊与持久化的显式 UI 会话之间可以互召回**；②**群组与频道既不是召回来源、也不是召回目的地**；③**别的 agent 的转录永不入选**；④**未知或归档的、缺少足够会话元数据的转录被拒绝**。→ 判据：**边界要能一句话说清"谁能读谁"**——说不清的边界，配置一多就会漏。
- **★授权只扩"读什么"，不扩"权限有多大"，也不合并数据**：这条路径**不合并转录、不改会话 key 或投递路由、不扩大 `tools.sessions.visibility`、也不授予更宽的 `sessions_*` 工具权限**；**共享工作区记忆（`MEMORY.md` 与 `memory/*.md`）保持原有行为**。→ 判据：**读权限与操作权限分开授予**——能看见不等于能改动。
- **★召回没跑或跑不完时，用"隐藏结果注记"替代内容**：Active Memory 必须保持开启；检索会给合格回复增加一个有界的阻塞步骤；**一次有意的"无意图跳过"或"搜索不可用"，会加一条简短的隐藏结果注记而不是召回内容**——让主模型知道"召回没跑或没跑完"，**又不暴露 provider 错误**；超时与空结果保持原有行为；内置 provider 支持这条受保护的转录召回路径，其它 provider 保持自身召回行为但**不会自动获得私聊转录授权**，`openclaw doctor` 会报出不支持的 provider 或缺失 `memory_search` 工具。→ 判据：**降级要留下"我降级了"的信号**——静默跳过会让模型把"没召回"当成"没有相关记忆"。
- **提升层**：模型（召回范围与自我排除）/ 工具（per-agent 开关、doctor 自检）/ 可复用 Skill（隐私边界与授权范围的写法）。触发词：rememberAcrossConversations、dmScope、Active Memory retrieval pass、sessions.visibility、hidden outcome note。

## r749C · 外部记忆插件与检索边界七条：跨会话外部记忆 · 快/慢两档工具 · 问答深度分档 · 父为子观察者 · 密钥归属 · 先草图后精排 · 召回窗口不承诺全量（来源：docs.openclaw.ai `concepts/memory-honcho` 251,507B / sha256 cef5f648f594 + `concepts/memory-search` 281,762B / sha256 5e448540d54b，2026-11-10 r749C 本轮实拉；逐串命中 `persists conversations to a dedicated service` / `Data retrieval (fast, no LLM call)` / `depth='quick'` / `parents added as observers` / `issued by Honcho, not by OpenClaw` / `binary sketches` / `does not promise complete recall`）

- **★外部记忆插件的价值是"跨会话"，不是"再存一份 Markdown"**：Honcho 把**每轮对话持久化到专用服务**，并逐步建立 **user 模型**（偏好、事实、沟通风格）与 **agent 模型**（人格、学到的行为），于是上下文能**跨会话重置、压缩、切通道**延续；**语义检索覆盖过去会话里的 observations，而不只是当前会话**。→ 判据：**换会话就忘的东西，不该叫长期记忆**——工作区 Markdown 只是其中一种后端。
- **★工具面分"快检索"与"慢问答"两档，别用贵的顶便宜的**：**无需 LLM 的快速档**有 `honcho_context`（跨会话的用户表示）/ `honcho_search_conclusions`（结论语义检索）/ `honcho_search_messages`（跨会话找消息，可按发送者、日期过滤）/ `honcho_session`（当前会话历史与摘要）；**LLM 档**只有 `honcho_ask`。→ 判据：**能检索就别问答**——问答要起一次模型，成本和延迟都高一个量级。
- **★问答要按"深度"分档，事实与综合分开**：`honcho_ask` 的 `depth='quick'` 用于**取事实**，`'thorough'` 用于**综合**。→ 判据：**问事实用 quick**，用 thorough 是把综合的价钱花在查表上。
- **★多 agent 场景下"父自动成为子的观察者"**：父 agent 会**自动跟踪它 spawn 的子**，并被**加为子会话的 observer**——不需要手工把上下文抄给父。→ 判据：**层级记忆要沿 spawn 关系自动继承**，靠人工汇总必然漏。
- **★密钥归属要说清：Honcho 的 key 由 Honcho 发，只有托管 API 才需要**：装插件走 `openclaw plugins install @honcho-ai/openclaw-honcho` → `openclaw honcho setup` → `openclaw gateway --force`；setup 会提示 API 凭证、写配置，并**可选迁移已有工作区记忆文件**；**这个 key 由 Honcho 签发、不是 OpenClaw 的**，**只在用 `api.honcho.dev` 托管服务时需要**，**自托管部署没有 key 要填**、也无外部依赖。→ 判据：**把"谁的密钥、哪套部署要它"写进接入文档**，否则用户会拿着 OpenClaw 的 key 去填别人的服务。
- **★语义检索是"先草图后精排"，不是一把算到底**：PostgreSQL 侧**先用 binary sketches 预选候选**，再**按精确 cosine 距离在一份派生的 float32 向量投影上重排**；**候选 ID 范围很小时走精确检索**。→ 判据：**大候选集用近似预选 + 精确重排**，小集合直接用精确——两档都上近似是白费。
- **★转录召回有窗口，别把"查到 200 条"当"查全了"**：记忆转录召回保留**既有的 200 候选窗口**，之后做**会话可见性检查**；它**不承诺窗口之外的完整召回**，也**不承诺 SQL 级的会话权限过滤**。→ 判据：**召回上限要写在结论里**——把有界窗口说成"全库检索"，是最容易骗过自己的失真。
- **提升层**：工具（外部记忆插件、快/慢工具面、检索两段式）/ 工作流（密钥与部署归属、父观察子）/ 可复用 Skill（"能检索就别问答""召回有窗口"两条判据）。触发词：Honcho、honcho_ask、depth quick/thorough、binary sketch、200 候选窗口。

## r750C · 记忆分层与写入边界七条：写入是难点 · 五层注入时机 · 常驻与按需分开 · 晋升只走门控 · 来源封闭集永不默认 owner · 会话类型门 · 污点按 turn 传播（来源：docs.openclaw.ai `concepts/memory-architecture` 300,507B / sha256 d1284190d1ee + `concepts/memory-builtin` 303,531B / sha256 8bf1fe723ac5，2026-11-10 r750C 本轮实拉；逐串命中 `Writing is the hard part` / `LongMemEval, arXiv:2410.10813` / `Nothing crosses from episodic to curated without passing the promotion gates` / `It is never defaulted to` / `Session-kind gating` / `the rest of that turn is marked tainted`）

- **★"写什么"比"怎么索引"重要，所以整理必须离开繁忙的回复路径**：原文把 "Writing is the hard part" 列为五条设计原则之一，并引 **LongMemEval（arXiv:2410.10813）** 的结论——**笔记文件的检索效果足以和重得多的设计竞争，真正拖垮记忆系统的是不可靠的"写入时整理"**；因此 OpenClaw 把 curation **从回复路径挪进一个专门的后台 pass**。→ 判据：**记忆系统的瓶颈在写入侧**——索引做得再花，垃圾进就是垃圾出。
- **★五层记忆，每层的"谁写、什么时候注入"都不同**：**Instructions**（AGENTS.md 与工作区指令文件）**只由人写、会话开始永远注入**；**Curated core**（MEMORY.md / USER.md）由 dreaming 整合或用户直接要求写、**会话开始时按预算注入且要求 provenance 合格**；**Episodic**（`memory/YYYY-MM-DD.md`、会话转录）由 agent 工作中、memory flush、transcript capture 写、**召回时才注入，不在会话开始加载**；**Prospective**（standing intents 的 SQLite 与 cron）由 intent 工具与定时任务写、**只在触发时注入**；**Review**（DREAMS.md、dreaming 报告）**从不注入，只给人读**。→ 判据：**"这条记忆该在什么时候出现"要在建层时就定**——把 review 层也塞进上下文，等于把草稿本当档案柜。
- **★curated 与 episodic 的边界是整套系统最要紧的一条线**：curated 文件**小、provenance 合格时通常已在上下文里、只通过带门控的整合写入**；episodic 文件**大、append 友好、只经搜索工具或 Active Memory 检索，不在会话开始加载**；**episodic 里的任何东西都不能绕过 promotion gates 升进 curated**。→ 判据：**大而全的日志不许自动"毕业"成常驻记忆**——毕业要走门，不走检索。
- **★晋升靠门控，不靠"被搜到很多次"**：一条内容能不能进长期记忆，由**资格/分数/阈值/匹配/生命周期这些固定代码规则**判定；模型判断只在**确实需要语言判断的地方**介入，且**始终被固定规则圈在边界内**。→ 判据：**"出现频率"是信号不是通行证**——把热度当晋升标准，噪声会自己把自己升上去。
- **★来源是封闭集，且**永不默认成 owner**：origin class 只有四个——`owner`（owner 在可信渠道亲手写的）、`agent`（agent 从 owner 内容派生的）、`untrusted`（网页/工具输出/群聊非 owner 参与者等外部内容派生的）、`system`（heartbeat prompt、cron preamble 等运行时指令）；分类保守——**判不出来源时，外部派生一律 `untrusted`、含运行时指令一律 `system`，绝不默认 `owner`**。另外还有 session kind（interactive / cron / heartbeat / sub-agent）与 observed timestamp + supersession key（用来让新观察**取代**旧事实而不是并存）。→ 判据：**默认值是最强的权限授予**——"不知道就算自己人"是记忆投毒最常见的入口。
- **★按会话类型设门：cron / heartbeat / sub-agent 不产出长期记忆候选**：这些会话**可以写任务产物，但产出的东西一律不具备晋升资格**；理由很硬——生产审计发现绝大多数自动捕获的记忆是**运行时指令的复述、心跳噪声、召回反馈回环**。→ 判据：**定时与后台会话是"执行者"，不是"记忆作者"**——不然系统会自己给自己灌噪声。
- **★污点按 turn 传播，而不只按片段标注；声明覆盖就是缺口**：当一个**工具结果声明自己是网络来源**（web fetch、浏览器读取、搜索结果），**这一轮剩余部分全部被标记为 tainted**——该结果之后产生的每条 assistant 消息都带污点，记忆分类把它按 `untrusted` 处理，**即使在 owner 的 turn 里也一样**；**污点在下一条用户消息到达时清除**。缺口是：**只有声明了网络来源的工具才参与**——本地文件读取这类未声明的工具不会污染 turn，其派生文本仍按正常 turn 派生来源（owner turn 里记 `agent`）。→ 判据：**跨片段传播比逐条标注更防得住拼装攻击**，但**没声明来源的工具就是这条防线的盲区**——接入工具时把"是否声明网络来源"当成必填项审查。
- **提升层**：模型（来源分类与污点语义）/ 工具（五层注入面、后台 curation pass）/ 工作流（晋升门控、会话类型门）/ 可复用 Skill（"写入是难点""默认值即授权"两条判据）。触发词：LongMemEval、curated core、episodic、origin class、session-kind gating、tainted turn。

## r751B · 会话归属与公开访问边界七条：能操作=全部权限 · 管理员权不转移归属 · 可见≠公开 · 公开读什么要逐项列 · 三层归属 · 发布权不随 owner · 身份不等同授权且准入有界（来源：docs.openclaw.ai `concepts/multi-user` 335,556B / sha256 e9a2475a6d93，2026-11-10 r751B 本轮实拉；逐串命中 `are usability features, not security boundaries` / `does not transfer the job's creator attribution` / `None of those settings creates a public link` / `New-identity admission is bounded at 32 records per session`）

- **★"谁能操作 agent"就是"谁能让它做任何它能做的事"**：会话所有权、侧边栏可见性、presence 指示都是**可用性功能，不是安全边界**；如果一批人之间不能互相看到会话、工具、凭证、文件，正确做法是**给他们各自独立的 agent，或各自独立的 gateway/host 信任边界**，**不要指望 owner 头像或过滤器做隔离**。→ 判据：**权限只能靠边界隔，不能靠 UI 标注隔**——把"归属"当权限，就是把锁画在门上。
- **★管理员权限来自"被接纳的管理员 turn"，且不转移归属**：带 `operator.admin` 的 Control UI 管理员可以**用对话方式管理该 Gateway 上的任何自动化**，包括**别的渠道、别的人**创建的任务；这份权限**来自被接纳的管理员 turn**，**不需要把渠道身份匹配到 Gateway profile**；同时它**不转移任务的创建者归属，也不改变排期执行策略**。→ 判据：**"能改"与"算谁的"必须分开记账**——管理员代改后，创建者仍是原创建者。
- **★可见性不等于公开：四个会话可见档位都不产生公开链接**：`Shared` / `Read-only` / `Suggest` / `Draft` 只控制**已登录用户**；**公开访问必须由会话创建者或 Gateway 管理员显式开启**。→ 判据：**"改了共享设置"不等于"发布了"**——把两者混为一谈，是数据外泄最常见的路径。
- **★公开读的范围要逐项列清：能读什么、明确不读什么**：开启 public access 后，任何拿到**普通 thread URL** 的人**无需登录**即可读**已有与未来的对话文本、共享图片、已保存的内联组件、工具步骤摘要**；而**工具结果正文、推理过程、文件下载、隐藏消息、内部元数据仍然排除**。→ 判据：**公开范围按"字段清单"定义**，不按"整个会话"定义。
- **★三层归属：creator 不可变、owner 可指派、participants 是历史**：**Creator** 是**写一次（write-once `createdActor`）**，只在创建路径**能证明是谁**时记录（已验证的 Gateway profile、渠道发送者、或未知的历史归属）；**只有 profile 创建者能获得隐式 creator 访问权**（含已验证的 profile 合并），**匹配的渠道 ID、agent ID、system ID 都不等于"那个人"**。**Owner** 是**当前责任人**（类似 GitHub assignee），默认等于 creator、可随时改派，**改派会记录谁在何时改的**，侧边栏头像、owner 过滤器、People 排序都跟随当前 owner。**Participants** 是**历史**：被接纳的输入指向该会话的已认证用户、渠道发送者、发起请求的 agent；**会话自己的 agent 和被动观看者永不记录**。→ 判据：**"谁建的 / 谁负责 / 谁参与过"是三个字段**——合成一个"会话主人"，改派一次就全乱。
- **★发布权锚在 creator，不随 owner 走**：改派 owner **不转移发布权**；关闭 public access 会**停止匿名读**，再次开启后**同一个普通 URL 又可读**；**已撤销的 token 链接保持无效**，**已下载的副本无法召回**。→ 判据：**"撤销访问"只能管住入口，管不住副本**——公开前先想清楚哪些内容一旦出去就收不回。
- **★身份不等于显示名，也不等于授权；准入还有硬上限**：已认证的 Gateway profile、OpenClaw agent、远程发送者**即使 ID 相同也保持为不同主体**；渠道插件**能证明时**才提供远程身份域与标识类型，否则**保留为"未解析观测"**——**绝不从发送者 ID、本地账号标签或 UUID 形状去猜 profile**。正常准入上限是**每个逻辑会话 32 个身份**；**已存在的身份在到达上限后仍可继续贡献**；**修复流程保留已积累的更大历史，而不是丢弃**。参与记录是**后台 best-effort**，**永不拖慢 turn**；活动报告报告**归属会话**（已验证创建或已指派责任），**不把"会话最近活动"当成"某人最后一次输入"**。→ 判据：**猜测身份=猜错授权**；**截断的结果要标"不完整"**，别包装成全量。
- **提升层**：模型（归属与授权分离）/ 工具（public access 开关、owner 指派）/ 工作流（会话公开前字段清单核验）/ 可复用 Skill（"能改≠算谁的""可见≠公开"两条判据）。触发词：createdActor、owner、participants、Public access、operator.admin、32 identities。

## r759B · 知识纠正、撤回与 supersede 的四条生命周期栅栏：修订链不是覆写 · 撤回不是擦除 · 用已有 claim 替换 · 页面不走这套（来源：docs.openclaw.ai `plugins/knowledge/corrections` 244,821B / sha256 7d7d7e84f754，2026-11-11 r759B 本轮实拉；逐串命中 `New evidence never supersedes anything automatically` / `Withdrawal is not erasure` / `cannot form a cycle` / `Pages are not corrected this way`）

- **★纠正是"带栅栏的修订链"，不是就地覆写**：`knowledge_correct` 必须带 **`requestId`、精确 `id`、`expectedRevision`、`expectedHash`、非空 `reason`、当前 `expectedOntologyFingerprint`**（可选 `expectedVaultId`），并给**同 kind 的完整替换件**（`{kind:"claim",...}` 或 `{kind:"relationship",...}`，按创建时同样校验）；原件**保留内容与证据**，只**升一个新 revision** 并标 **`lifecycle: superseded` + `superseded_by` + `lifecycle_change:{reason, at, actor, request_id}`**；替换件是**revision 1 的新记录**且带 `supersedes`；**两处变更发布在同一条 journal entry、只出一张 receipt**。另：**新证据永远不会自动取代任何东西**。→ 判据：**"更新一条结论"= 造新 revision 并把旧件标 superseded**——直接改原文会丢掉"谁在什么时候因为什么改的"。
- **★撤回不是删除，而且没有反向操作**：`knowledge_withdraw` 同样要 `requestId` + `id` + `expectedRevision` + `expectedHash` + `reason`（可选 `expectedVaultId`），可撤 **page / claim / 显式关系**，**包括已 superseded 或有校验发现的记录**；**撤一条关系不会连带撤同端点的其他关系**；**已撤回的记录会拒绝新的撤回请求，但原请求仍可重试**；**撤回不等于擦除**——原件、证据、历史、Git、导出与备份**全部保留内容**，**没有 unwithdraw**。→ 判据：**"删掉这条错知识"是错误诉求**——只能撤回可见性，错误本身留在历史里供追溯。
- **★替换件已存在时用 `knowledge_supersede`，不要重复造记录**：它要 `requestId`、非空 `reason`、`by:{id, expectedRevision, expectedHash}`（**那个取代者**）、以及 **1–25 个 `superseded` fence**（每个 `{id, expectedRevision, expectedHash}`）；**`by` 必须是 caller scope 内的 current claim**（active、未过期、未被不可用依赖隐藏）；**每个 earlier claim 必须是 active、只列一次、不等于 `by`、且与 `by` 至少共享一个 linked page**（`entities` 或 source page，**跟随 merge redirect**）——这条就是"确实在讲同一个对象"的机器化校验，**链路要先 `knowledge_annotate`**；每个 earlier claim **保留文本、证据、归属与历史**，只升 revision 标 superseded；**`by` 本身不被改写**；全部变更进**同一条 journal entry**，receipt 带 `operation`、`replacementId`、`impact` 里的 dependents，以及**每个被取代 claim 一条 items（新 revision + hash）**；因为 `by` 必须 current、earlier 必须 active，**supersession 不可能成环，且一个已被取代的 claim 只保留它第一个替换件**；要撤销就**用同一个 `by` + 被取代 claim 的当前 fence + `undo: true`**，它们**变回 active、去掉 `superseded_by`**、`lifecycle_change` 记下撤销理由，receipt `operation: "unsupersede"`；**undo 只对本工具做的 supersession 有效**——被 `knowledge_correct` 换掉的会被拒（那要去改/撤它的替换件）。→ 判据：**"后来这条其实已经被覆盖了"要用 supersede，不用 correct**——否则同一结论会留两份访问路径。
- **★页面散文不走纠正链，写入控件也不是人人都有**：**page 不能这样纠正**，要改用**带 revision fence 的 `knowledge_save_page` 或 `knowledge_edit_body`** 编辑页面正文；**Control UI 只能检视记录与历史、把修正请求交给 chat，没有直接写控件**；这些是 **agent-only 操作**（或走 `knowledge-correct` skill）。→ 判据：**"改文档正文"和"改一条 claim"是两条路径**——用错工具会绕开 claim 的 revision 栅栏。
- **提升层**：模型（修订链与撤回语义）/ 工具（三套操作的必填栅栏与 receipt）/ 工作流（先 annotate 建链路再 supersede、undo 只走 supersede）/ 可复用 Skill（"新证据不自动取代、撤回不擦除"的治理口径）。触发词：knowledge_correct、knowledge_withdraw、knowledge_supersede、unsupersede、expectedHash。

## r760A · 证据文件的"原件+描述符+分块"三条：无数量上限 · 上传不入模型 · 上传≠发布且无自动 GC（来源：docs.openclaw.ai `plugins/knowledge/evidence` 239,756B / sha256 a24dc41ab82e，2026-11-11 r760A 本轮实拉；逐串命中 `There is no evidence-count cap and no source-length cap` / `the model does not copy or generate encoded source bytes` / `Failed or discarded page saves do not delete uploaded originals`）（全文见 references/knowledge-base.md）
## r760B · Knowledge 作为 memory provider 的四条：槽位排他 · store 按 agent 解析 · 共享读是投影 · 引用不授权（来源：docs.openclaw.ai `plugins/knowledge/memory-provider` 276,881B / sha256 bfff0ae85cd6，2026-11-11 r760B 本轮实拉；逐串命中 `the slot gate` / `Missing, foreign, and sandboxed callers are denied` / `The shared API is a projection` / `They grant no access` / `Failed indexing is an error, never an empty success`）（全文见 references/knowledge-base.md）
## r760C · Knowledge store 与访问的四条：一 agent 一有效 store · 首次授权才创建 · 切换只改名不复制 · 会话授权是唯一跨 partition 通道（来源：docs.openclaw.ai `plugins/knowledge/stores-and-access` 264,901B / sha256 a6abc163b29f，2026-11-11 r760C 本轮实拉；逐串命中 `An agent listed in two named stores is unavailable` / `Stores are created on an agent's first authorized use` / `There is no hidden private copy` / `reads and saves only its own conversation partition`）（全文见 references/knowledge-base.md）
## r761A · Doctor 的三条诊断纪律：只报问题 · 归属不可证就不动 · 清理不确定就保留 findings（来源：docs.openclaw.ai `gateway/doctor/checks` 244,779B / sha256 d85889ec8582，2026-11-11 r761A 本轮实拉；逐串命中 `Problem-only skill and plugin notes` / `status shape cannot prove ownership` / `If subprocess cleanup cannot be confirmed, Doctor retains the server findings` / `Doctor defers MCP connections and records each enabled server with a follow-up command`）（全文见 references/knowledge-base.md）
## r761B · SecretRef 三字段契约与自作用例外两条：默认解析可覆盖但显式引用不回写 · 本人可改的资料不改权限（来源：docs.openclaw.ai `gateway/secrets/secretref-contract` 265,884B / sha256 17e652b7c968、`gateway/operator-scopes` 361,447B / 9ed9f00d5795，2026-11-11 r761B 本轮实拉；逐串命中 `SecretRefs contain exactly those three fields` / `Doctor backs up config and auth databases before rewriting them` / `Changing a source's default does not rewrite explicit refs` / `narrowly self-scoped exception to read-only behavior`）（全文见 references/knowledge-base.md）
## r761C · 心跳迁移到普通 automation job：先落库验证再删旧配置、删了不复活（来源：docs.openclaw.ai `gateway/heartbeat` 267,704B / sha256 b0eb8726b672，2026-11-11 r761C 本轮实拉；逐串命中 `canonical jobs have been persisted and verified` / `A one-time provisioning receipt survives job deletion` / `resolve that problem and rerun Doctor rather than deleting the configuration or scratch manually`）（全文见 references/knowledge-base.md）
## r762A · 知识补链的两条纪律：确定性 relink 与维护趟次的失效语义（来源：docs.openclaw.ai `plugins/knowledge/maintenance` 244,005B / sha256 1224616f6614，2026-11-11 r762A 本轮实拉；逐串命中 `It has no model tier` / `replays instead of duplicating` / `does not discard matching midnight slots` / `Two passes never run at once`）（全文见 references/knowledge-base.md）
## r762B · 审计状态与风险等级是两个轴：要问"该怎么办"也要问"有多大权"（来源：docs.openclaw.ai `clawhub/security-audits` 274,311B / sha256 571529897a7f，2026-11-11 r762B 本轮实拉；逐串命中 `Risk level asks: "How much power is here?"` / `Audit status asks: "What should I do with this result?"` / `Audits are strong safety signals, but they are not a guarantee`）（全文见 references/knowledge-base.md）
## r937A · 四点增量：**RAG 的入场阈值是 20 万 token、分块先补上下文再嵌入、评测用 1−recall@20、重排走 150→20 两段**（来源：Anthropic Engineering《Introducing Contextual Retrieval》2024-09-19，`anthropic.com/engineering/contextual-retrieval`，2026-11-18 实拉，正文 203,794 B / hash `7d1220439182`）（全文见 references/knowledge-base.md）
## r943C · 能力目录四条：索引与正文分离 · 目录是权限投影 · 错误回执要有界 · 组装有四个时点（来源：OpenClaw 官方《Tool Search》`docs.openclaw.ai/tools/tool-search.md` 34,335 B / `53666796673d` +《Context engine》`docs.openclaw.ai/concepts/context-engine.md` 32,176 B / `b870f945ae17`，2026-11-18 实拉）（全文见 references/knowledge-base.md）
## r947B · 知识库治理五条：页面预算按拓扑分级 · 写权限三处分权 · 备份三件套 · 重试绑定 payload · 合页是重定向不是揉文本（来源：OpenClaw 官方《Knowledge》`docs.openclaw.ai/plugins/knowledge.md` 22,024 B / `fd1bcb5abde3` +《Knowledge corrections and merges》`docs.openclaw.ai/plugins/knowledge/corrections.md` 7,950 B / `f6d819ce2f76`，2026-11-18 实拉）（全文见 references/knowledge-base.md）
## r951B · 知识治理五条：丢失即不可用不空重建 · 会话授权三分无只写 · id 才是身份 · 三条时间语义分开 · Git 是内容历史不是备份（来源：OpenClaw 官方《Knowledge stores and access》13,506 B / `fabaf1cce31a`、《Knowledge records and ontology》12,241 B / `b8f54c91271e`、《Knowledge local history》4,320 B / `9427381092f7`，2026-11-19 实拉）（全文见 references/knowledge-base.md）
## r955B · 知识治理五条：活动面板是使用痕迹不是审计 · lint 六类要照单跑 · 窄变更接口会整表覆盖 · 坏输入要"宁拒不写"且禁止连带清理 · 回滚要分"删/恢复"并写明不覆盖哪些故障（来源：OpenClaw 官方《Knowledge Control UI》`docs.openclaw.ai/plugins/knowledge/control-ui.md` 6,837 B / `01e212a97aa5`、《CLI: wiki》16,640 B / `bfaca4b73455`，2026-11-19 实拉）（全文见 references/knowledge-base.md）
## r957C · 知识维护与 Scribe 六条：定时 agent 任务每轮干净起跑 · 改自动化要回到有授权的入口 · 三态分开（跑完/没事可做/被外部挡住）· "已提交"≠"正在跑" · 读不到就省略不估算 · 活动 provenance 只认宿主且不是审计日志（来源：OpenClaw 官方《Knowledge scribes》`docs.openclaw.ai/plugins/knowledge/scribes.md` 20,729 B / `4a439bdc16df`、《Knowledge Control UI》`/plugins/knowledge/control-ui.md` 6,837 B / `01e212a97aa5`、《Knowledge maintenance》`/plugins/knowledge/maintenance.md` 7,462 B / `f2f9e0e515ee`，2026-11-19 实拉）（全文见 references/knowledge-base.md）
## r959A · 知识检索契约六条：逐词 AND 的 FTS5 没有语义与词干 · 规范等价只在 all/any 模式成立、phrase 会漏 · 旧措辞仍能命中被取代件并映射现行 · 索引是可重建投影且没有后台 worker · 摘录与引用哈希各自有硬边界 · 失败重试用"同载荷同 ID"，冲突三份并存并挡住读（来源：OpenClaw 官方《Knowledge retrieval and dates》`docs.openclaw.ai/plugins/knowledge/retrieval.md` 12,479 B / `d5e0c8690078`、《Knowledge corrections and merges》`/plugins/knowledge/corrections.md` 7,950 B / `f6d819ce2f76`，2026-11-19 实拉）（全文见 references/knowledge-base.md）
## r960B · 知识记录与本体六条：身份只认 id · claim 三轴分类 · 时间字段不推断时区 · recall 块是唯一注入文本 · 本体 extends 按名解析且无回退 · 页面原地重写、Timeline 派生（来源：OpenClaw 官方《Knowledge records and ontology》`docs.openclaw.ai/plugins/knowledge/records-and-ontology` 12,241 B / `b8f54c91271e`，2026-11-19 实拉）（全文见 references/knowledge-base.md）
## r961A2 · 知识库本地 Git 历史五条：精确根、绝不采纳外层仓库 · 发布与提交解耦（outbox 非第二份库） · Git 失败决不回滚发布 · 提交范围与 committer 纪律 · 故障留 pending、一个 vault 只跑一个 Gateway（来源：OpenClaw 官方《Knowledge local history》`docs.openclaw.ai/plugins/knowledge/local-history` 4,320 B / `9427381092f7`，2026-11-19 实拉）（全文见 references/knowledge-base.md）
## r961B · 知识工具契约六条：可选字段表达状态 · 写栅栏用 16 位前缀 · maxChars 只压文本不压身份 · 分块要带一致性令牌 · 页面预算只挡"变大" · remember 用 requestId 幂等（来源：OpenClaw 官方《Knowledge agent tools》`docs.openclaw.ai/plugins/knowledge/tools` 25,115 B / `51fc15eb0035`，2026-11-19 实拉）（全文见 references/knowledge-base.md）
## r962B · 检索契约六条：能力边界要写死 · 精确 lookup 不模糊 · 旧版跟随替换 · 引用 hash 随时间 · 索引协调与快照 · 投影可重建而 state 不可删（来源：OpenClaw 官方《Knowledge retrieval and dates》`docs.openclaw.ai/plugins/knowledge/retrieval` 12,479 B / `d5e0c8690078`，2026-11-19 实拉）（全文见 references/knowledge-base.md）
## r969B2 · 技能库治理六条：Custodian 只对一个 agent 可见 · 五段操作契约 · lint 退出码 1 是发现有异 · 安装信任态分三档 · 清单以选中 Gateway 为准 · 默认目标目录按三级回退解析（来源：OpenClaw 官方《Custodian skills》5,298 B / `4890c4bcb5d1` +《Skills CLI》26,130 B / `064d77399ebb`，2026-11-19 实拉）（全文见 references/knowledge-base.md）
## r970A2 · Agent Skills 规范六条：名字五项硬约束 · description 1–1024 · 四个可选字段 · 三类可选目录 · 渐进披露三段预算 · 引用一层深与 `skills-ref` 校验（来源：agentskills.io 官方《Specification》249,776 B / `48af82c1b3fa`，2026-11-19 实拉）（全文见 references/knowledge-base.md）
## r971A · 技能目录治理六条：七级优先级阶梯 · 分组发现到 6 层 · worktree 归属 · 沙箱副本对账 · 节点技能前缀化 · 状态目录裁剪（来源：OpenClaw 官方《Skills》`docs.openclaw.ai/tools/skills` 52,958 B / `caf214da97d9`，2026-11-19 实拉）（全文见 references/knowledge-base.md）
## r973C2 · 节点配对六条：设备配对与能力批准两层 · 待批能力请求不因时间过期 · 待批≠有权、批准还要 operator scope · 连接与排队轮次都要复核配对身份与代 · 重配不复活旧排队轮 · bootstrap token 与设备凭据分离（来源：OpenClaw 官方《Node pairing》`docs.openclaw.ai/gateway/pairing` 27,140 B / `c6850c674e4b`，2026-11-19 实拉）（全文见 references/knowledge-base.md）
## r974C · 技能装载治理六条：七层优先级按名取胜 · 覆盖冲突要分级告警 · 个人库按身份与修订选择 · allowlist 匹配 frontmatter 名 · 节点技能随连接生死 · 沙箱副本按源内容对账（来源：OpenClaw 官方《Skills》`docs.openclaw.ai/tools/skills` 52,958 B / `caf214da97d9`，2026-11-20 实拉）（全文见 references/knowledge-base.md）
## r978B · 证据原件六条：不可变描述符 · 只回流式的登记 · 工作区普通文件限定 · 上传不等于发布 · 身份是描述符哈希 · 原件与引用分离备份（来源：docs.openclaw.ai `plugins/knowledge/evidence` 242,849 B / `3c3595e90fe7`，2026-11-20 r978B 本轮实拉）（全文见 references/knowledge-base.md）
## r979A · 会话发布边界六条：只读目录 · 组名精确且人员按规范身份 · 五类会话永不发布 · 撤权追及在途读取 · 专用非主身份失败即闭 · 边缘令牌不等于授权（来源：docs.openclaw.ai `plugins/session-share` 282,665 B / `471ba90a3bf9`，2026-11-20 r979A 本轮实拉）（全文见 references/knowledge-base.md）
## r980C · 会话检索的可见性与配额六条（来源：docs.openclaw.ai `concepts/session-search` 250,566B / 0457b6f3de03，2026-11-20 r980C 本轮实拉；与 §r959A/r962B 检索契约互补，本节管"查历史会话"的边界）（全文见 references/knowledge-base.md）
## r981C · 纠正 / 撤回 / 取代的生命周期六条（来源：docs.openclaw.ai `plugins/knowledge/corrections` 248,120B / sha256 bf70733dd83a，2026-11-20 r981C 本轮实拉；逐串命中 `Both changes publish in one journal entry with one receipt` / `Withdrawal is not erasure` / `There is no unwithdraw` / `Undo applies only to supersessions this tool made` / `include superseded records, never withdrawn ones`）（全文见 references/knowledge-base.md）
## r982C · 知识复盘自动化的会话边界与合并默认值（全文见 references/knowledge-base.md）
## r984B · 知识图的每条边都要说自己"是抄来的还是猜的"（来源：GitHub `safishamsi/graphify` 仓库 `skills/graphify/skill.md` 43,126B / `0a3c5561e75e`，2026-11-20 r984B 本轮实拉；逐串命中 `every edge is tagged EXTRACTED, INFERRED, or AMBIGUOUS` / `You know what was found vs invented` / `EXTRACTED: relationship explicit in source (import, call, citation, "see §3.2")` / `INFERRED: reasonable inference (shared data structure, implied dependency)` / `--mode deep` 只增加 INFERRED 边；与 §r961B/r962B 的字段与引用契约分工——那边管读写契约，本条管"边的可信类型"）（全文见 references/knowledge-base.md）
## r990A · 知识库评测三件套：金问题钉期望块 · 坏例按两类根因分叉 · 三档检索深度实测选默认（来源：docs.dify.ai `en/cloud/use-dify/knowledge-base/test-and-tune` 162,073B / e0a77c2901a6 + `.../retrieval-settings` 160,686B / a4c952f6e6ea，2026-11-20 r990A 本轮实拉；逐串命中 `Keep golden question` / `choose whether all of them or any one of them has to return` / `Stale` / `Paused` / `Make bad case` / `Retrieval miss` / `Low score` / `Promote` / `pick the one that returns the right chunks most consistently`）（全文见 references/knowledge-base.md）
## r990B · 索引质量复核 · 多模态三向检索 · 知识库运维四告警（来源：docs.dify.ai `knowledge-base/review-indexed-documents` 160,532B / a7015133d0ef、`knowledge-base/multimodal-retrieval` 161,906B / 3acac0db3885、`knowledge-base/maintain-knowledge-base` 160,400B / d98a03301407，2026-11-20 r990B 本轮实拉；逐串命中 `The reasoning model adds sub-sections by meaning` / `Chunks are capped at 1,200 characters` / `one chunk per row by design` / `only an image's caption or alt text is kept` / `Image finds text ... Deep and Research: yes. Fast: no` / `more than 7 days ago` / `retrieval keeps serving it until the update goes through`）（全文见 references/knowledge-base.md）
## r990C · 建库节奏与同步频率是索引成本的两个杠杆（来源：docs.dify.ai `knowledge-base/create-knowledge-base` 172,868B / be273db0ed24，2026-11-20 r990C 本轮实拉；逐串命中 `Start with a small, representative set of documents` / `costs fewer tokens while the knowledge base is small` / `custom interval (1 hour to 30 days)` / `A sync that finds changes re-indexes them, which costs tokens` / `Files can be up to 15 MB each`）（全文见 references/knowledge-base.md）
## r990C · 建库节奏与同步频率是索引成本杠杆（来源：docs.dify.ai `knowledge-base/create-knowledge-base` 172,868B / be273db0ed24，2026-11-20 r990C 本轮实拉；逐串命中 `Start with a small, representative set of documents` / `costs fewer tokens while the knowledge base is small` / `a custom interval (1 hour to 30 days)` / `A sync that finds changes re-indexes them, which costs tokens` / `up to 15 MB`）（全文见 references/knowledge-base.md）
## r1013A · 元数据是"schema 级操作"：内置字段不可改、类型不可迁、改名与删字段全局连坐（来源：Dify `knowledge/metadata` 11,799B `dc41b087e917`，2026-11-27 实拉；`built-in metadata` / `last_update_date` / `Apply to All Documents` 全库 0 命中，与既有「元数据过滤」条目分工——那条讲怎么用过滤，本条讲改 schema 的爆炸半径）（全文见 references/knowledge-base.md）
## r1015A · 知识库能力的隐式前置：缺 pgvector 或 embedding 时整块入口消失，不报错（来源：Activepieces 官方《Agent Knowledge》`activepieces.com/docs/agents/knowledge.md` 2,913B / `78f4d9aeb94c`，2026-12-01 实拉）（全文见 references/knowledge-base.md）
## r1016B · 导入的三种失败语义：满则静默截断 · 解析失败整批拒绝 · 模板导入先删后建（来源：Activepieces 官方《Import and export》`activepieces.com/docs/tables/import-export.md` 3,058B / `0aa7f13a3b4b`，2026-12-01 r1016B 实拉；逐串命中 `the remaining rows are dropped without an error, so check the record count afterwards` / `If a CSV can't be parsed, the import fails rather than importing part of it` / `deletes all of its fields and records, then rebuilds it from the file. There's no undo` / `A row whose cells match no column is imported as an empty record`）（全文见 references/knowledge-base.md）
## r1018A · 检索的双重字符预算与固定查询前置（来源：dify 官方 `build/new-agent/build.md` 22,145B `6abc8dbd5e4b`，2026-12-01 r1018A 一手实拉，逐串命中 `cut to 2,000 characters` / `cut to 12,000 characters` / `Custom query` / `Agent decide`）（全文见 references/knowledge-base.md）
## r1018B · 分块的分隔符吃掉正文、全文档父块的双上限（来源：dify 官方 `knowledge/create-knowledge/chunking-and-cleaning-text.md` 6,028B `aa8dcf6fe988` + `knowledge-pipeline/knowledge-pipeline-orchestration.md` 30,751B `386e41de122c`，2026-12-01 r1018B 两个页面分别实拉，逐串命中 `Delimiters are removed during chunking` / `CBACD` / `only the first 10,000 tokens` / `cannot be edited once created`）（全文见 references/knowledge-base.md）
## r1018C · 子块当检索钩子、编辑的非对称传播、文档三态（来源：dify 官方 `knowledge/manage-knowledge/maintain-knowledge-documents.md` 7,100B `8dec694f93c5`，2026-12-01 r1018C 一手实拉，逐串命中 `editing a child chunk does not update its parent` / `choose to regenerate its child chunks` / `Disabled chunks cannot be edited` / `Archive a document`）（全文见 references/knowledge-base.md）
## r1019A · 多库检索的三个前置条件（来源：dify 官方 `knowledge/integrate-knowledge-within-application.md` 13,202B `68cefee5058d`，2026-12-01 r1019A 一手实拉，逐串命中 `only common metadata fields are shown` / `embedding models ... are inconsistent` / `automatically adjusts the number of chunks`）（全文见 references/knowledge-base.md）
## r1019C · 检索测试页的两个陷阱：调参不落盘、测试与生产共用一条记录流（来源：dify 官方 `knowledge/test-retrieval.md` 1,257B `eab95147e030`，2026-12-01 r1019C 一手实拉，逐串命中 `Retrieval settings adjusted here are temporary and only apply to the current test session` / `Test retrievals and regular retrievals share the same API endpoint`）（全文见 references/knowledge-base.md）
## r1021A · 分块级图片的三个上限与一条"URL 可删"结论（来源：dify 官方 `self-host/use-dify/knowledge/knowledge-pipeline/knowledge-pipeline-orchestration.md` 30,751B `386e41de122c`，2026-12-02 r1021A 一手实拉，逐串命中 `Each chunk supports up to 10 image attachments` / `you can safely remove these URLs` / `marked with a **Vision** icon`）（全文见 references/knowledge-base.md）
## r1023C · 技能导入的供应链三态与作用域迁移的可达性校验（来源：n8n Docs《Skills》38,179B / `21df7f3fc8ee`，2026-12-02 r1023C 本轮实拉；逐串命中 `n8n sorts them into the Warning, Passed, and Blocked tabs` / `n8n checks the skills again when you import them` / `n8n refuses the move`）（全文见 references/knowledge-base.md）
## r1063C · 记忆写入是"就地改 bullet"，不是追加日志：只两条 section、只写纯条目（来源：同上 `continual-learning/README.md`；逐串命中 `Reading existing AGENTS.md first and updating matching bullets in place` / `Processing only new or changed transcript files` / `Writing plain bullet points only (no evidence/confidence metadata)` / `The memory updater writes only: ## Learned User Preferences / ## Learned Workspace Facts` / `Each item is a plain bullet point`）（全文见 references/knowledge-base.md）
## r1064C · 能力扩充由"覆盖率落差"驱动：refine 反复跑、每次增量且非破坏（来源：同上 `CLI-Anything/README.md`；逐串命中 `The refine command performs gap analysis between the software's full capabilities and current CLI coverage, then implements new commands, tests, and documentation for the identified gaps` / `You can run it multiple times to steadily expand coverage — each run is incremental and non-destructive` / `Broad refinement — agent analyzes gaps across all capabilities` / `Focused refinement — target a specific functionality area`）（全文见 references/knowledge-base.md）
## r1070C · 记忆库要有硬上限与水位线：12 条封顶、按 mtime 增量、零变更也推进索引（来源：GitHub `cursor/plugins`·`continual-learning/agents/agents-memory-updater.md` 1,811B / `93dfb244f173`，2026-12-04 r1070C 一手 raw 实拉；逐串命中 `keep each learned section to at most 12 bullets` / `deduplicate semantically similar bullets` / `Inspect only transcript files ... that are new or have newer mtimes than the index` / `If the merge produces no AGENTS.md changes, leave AGENTS.md unchanged but still refresh the index` / `remove entries for files that no longer exist` / `If no meaningful updates exist, respond exactly: No high-signal memory updates.` / `Exclude secrets, private data, one-off instructions, and transient details`）（全文见 references/knowledge-base.md）
## r1071C · 引用解析键与展示名必须分离（来源：GitHub `obsidianmd/obsidian-skills`·`plugins/obsidian/skills/obsidian-markdown/SKILL.md` 6,120B / `f1c4ff5257d3`，2026-12-04 r1071C 实拉；逐串命中 `Links resolve by file name, not by the aliases property.` / `A bare [[Alias]] stays unresolved; write [[Note|Alias]] to show an alias.` / `Obsidian tracks renames automatically`）（全文见 references/knowledge-base.md）
## r1088C · 技能库冲突在触发面不在内容：单层单 owner · 转发桩 · 按面升级 · 可拒绝硬门（来源：GitHub `bishalu/agent-skill-stack`·`README.md` 15,722B `d660a049aaa2`，2026-12-05 r1088C 本轮 raw 实拉；逐串命中 `exactly one workflow owns each phase` / `a plain "review this PR" can wake three reviewers at once, each starting its own loop over the same diff` / `The fix is routing metadata` / `a code-review stub that forwards to ce-code-review` / `Payments sits on the list of surfaces that trigger escalation` / `refuses a run whose prompt lacks the CE block` / `until you write the commit you reviewed yourself into ~/agent-sandbox/runs/<id>/host-reviewed`；全库「触发词重叠 / 转发桩 / host-reviewed」0 命中；与 §weak routing metadata 分工——那条管单技能元数据质量，本条管多库并存时的触发面治理）（全文见 references/knowledge-base.md）
## r1089B · 多安装并存时，更新器只动"归它管且可证明未改"的那一份（来源：GitHub `M1chlCZ/skill-updater`·`README.md` 10,179B / `17629634bc1c`，2026-12-05 r1089B 本轮 raw 实拉；逐串命中 `If a name matches multiple installations, the text command lists the paths` / `Rerun it with --path /path/from/the/list to pick one` / `A targeted text update stops if the checkout is shared or incoming changes touch files outside the selected skill` / `Targeted updates also stop when the selected folder or checkout overlaps a separate installation outside its scope` / `Local edits stay in place` / `Skillup leaves the ambiguous shared install alone` / `It skips pins, separate agent copies, symlinked canonical targets, Git trees it can't reconstruct, and trees with symlinks or submodules` / `It keeps the old folder until it saves the lockfile. If saving fails, skillup restores the old folder` / `an existing ~/.skillup.lock directory blocks another apply`）（全文见 references/knowledge-base.md）
## r1104B · 知识条目要记"被采用/被证伪/无人用"，证伪是健康信号；不会出错的结论=没人检验过（来源：raw.githubusercontent.com/benxgao/flow-trail/main/README.md 14,082B `7170e4a38d1b`，2026-12-05 r1104B 一手 raw 实拉；逐串命中 `applied` / `falsified` / `no row at all` / `falsified ... is not a defect report; it is the moment a claim stopped being able to waste an afternoon` / `A finding that cannot go wrong is a finding nobody checked` / `usage.md`）（全文见 references/knowledge-base.md）
## r1107A · 知识型技能固定五件套，产物要"结构而非摘要"（来源：raw.githubusercontent.com/virgiliojr94/book-to-skill/master/README.md 19,536B `fd01c22f74b5`，2026-12-05 r1107A 一手 raw 实拉；逐串命中 `Structure, not a summary` / `frameworks, decision rules, anti-patterns, and per-chapter files` / 产物表 `SKILL.md`=Core mental models + chapter index、`glossary.md`、`patterns.md`、`cheatsheet.md`）（全文见 references/knowledge-base.md）
## r736C · 分层记忆的物理边界：驱逐不删、挂载面与常驻元信息（2026-11-11 独立实拉 · MI）（全文见 references/knowledge-base.md）
## r845A · RRF 倒数排名融合：只融合排名不融合分数，混合检索的默认合流（全文见 references/knowledge-base.md）
## r858B · Cross-encoder 重排：先便宜召回、后精排，精度换延迟（全文见 references/knowledge-base.md）
## r871C · GraphRAG：向量 RAG 答不了的"全局意义"，靠实体图+社区摘要 map-reduce（全文见 references/knowledge-base.md）
## r1108A · 知识库建不好先改"构建指令"：reflect→改指令→重建→评分，72%→100%（来源：Anthropic《The components of agent memory》2026-11-06 + 同文 PDF 全文逐字 `The contract terms were the most important part of the wiki, but the instructions didn’t say that` / `a loop in which Claude reflected on its failures, proposed a change to the instructions, and rebuilt the wiki` / `100% of the criteria could be met, up from 72%`，r1108A 落地）（全文见 references/knowledge-base.md）

## r1114B · 多 agent 共享记忆：作用域即权限，三层记忆分写，短期与长期分库（来源：LangGraph《Memory》《Persistence》、CrewAI《Memory》、AutoGen《Memory and RAG》、OpenAI Agents SDK《Sessions》、Google ADK《Session/State/Memory》、LlamaIndex《Memory》，2026-12-06 实拉）

- **★作用域不是分类标签，是读写权限**：CrewAI 的记忆是一棵 scope 树（`/agent/researcher`、`/project/alpha`），`memory.scope("/agent/researcher")` 把 agent 的全部读写限制在该子树；`memory.slice(scopes=[...], read_only=True)` 可以同时读私有区与共享区，但写共享区直接抛 `PermissionError`。ADK 用键前缀表达同一件事：无前缀=当前 session、`user:`=该用户全部 session、`app:`=全应用、`temp:`=仅当前 invocation（父 agent 调子 agent 时共享同一 invocation，结束后丢弃）。→ 判据：**多 agent 记忆默认私有，共享区显式声明且只读**；一个全局 namespace 让所有 agent 自由写，等于没有治理。**提升层**：模型（权限即结构）/ 工作流（作用域设计）。
- **★三类记忆必须分写：事实、经历、规则**：LangGraph 按 CoALA 拆 semantic（事实）/ episodic（做过什么）/ procedural（怎么做的规则）；procedural 的常见实现不是改模型权重，而是用 reflection/meta-prompting 改提示词再存回 store。→ 判据：**用户偏好是语义事实，任务过程是事件，SOP 是程序记忆**；把"这次这么干成功了"直接写成永久规则，会让一次偶然升级成制度。**提升层**：模型（记忆分层）/ 可复用 Skill（写入路由表）。
- **★短期与长期是两套存储，不是一条 history 截断**：LangGraph 的 checkpointer 存 thread 级图状态（会话连续、HITL、故障恢复），store 存跨 thread 的长期数据；ADK 的 Session 是当前对话线程、MemoryService 是可搜索的跨会话档案；AutoGen 的 memory 是在每一步前检索并 `update_context`，不是把全历史塞进 prompt。→ 判据：**当前任务进度进 checkpointer，跨会话知识进 store/检索**；两者混用会出现"任务状态被当知识永久化"或"知识被当状态回滚"。**提升层**：工具（双存储）/ 工作流（读写分工）。
- **★记忆写入必须有合并与淘汰规则，否则越写越差**：LangGraph 明确指出 collection 式记忆召回更高，但更新更难——模型会过度插入或过度更新，需要 delete/update 策略与评测；LlamaIndex 用明确水位：`token_limit` 默认 30000、`chat_history_token_ratio` 0.7、`token_flush_size` 3000，超限时按 block `priority` 截断（priority=0 永不淘汰）。→ 判据：**每个共享记忆区都要有容量上限、合并策略、淘汰优先级**；没有淘汰规则的知识库，召回精度会随条目增长持续下降。**提升层**：工作流（记忆维护）/ 工具（水位参数）。
- **★session_id 只选历史，不认证用户**：OpenAI `SQLiteSession` 文档逐字——后端不认证存储行、不检测外部编辑/删除/重排/重放；`get_items()` 只按 session_id 选行、按插入 ID 排序，坏 JSON 行会被**静默跳过**；`EncryptedSession` 提供加密但不验证完整性与顺序。→ 判据：**多 agent 共享会话时，授权必须在应用层做**；把 session_id 当访问凭证，等于把"知道文件名"当"有权限"。**提升层**：模型（信任边界）/ 工作流（共享会话授权）。

**来源与判非**：六份一手文档交叉（CrewAI scope/slice、ADK 前缀、LangGraph checkpointer/store、AutoGen Memory 协议、OpenAI Sessions、LlamaIndex 水位参数）。判非：`记忆命名空间` 仅在 wb-context-compressor 出现且指压缩域，非"多 agent 作用域权限"；`记忆分层` 在 mi-memory 有身份/事实/偏好分层，本节新增的是"多 agent 之间谁能读写哪一层"的权限视角，重叠 <40%。
## r1118C · 共享记忆的写路径治理：四条写通道、写时来源绑定、佐证晋升、检索期消融（来源：arXiv:2606.04329《From Untrusted Input to Trusted Memory》、arXiv:2606.24322《Non-Malleable, Origin-Bound Authority》、arXiv:2606.12703《SMSR》、arXiv:2607.06595《When Agents Remember Too Much》、arXiv:2512.16962《MemoryGraft》、arXiv:2501.13956《Zep》、arXiv:2504.19413《Mem0》、Google ADK《Memory》、LangChain《Persistence》、Mem0《Memory Types》、Letta《Agent Memory》，2026-12-06 r1118C 实拉）

- **★写入有四条通道，压缩摘要也是写通道**：MPBench 论文（2606.04329）把长期记忆的写入分为**显式指令执行写 / 系统提示驱动写 / 压缩驱动写 / 经验转流程写**四条通道，并列出模型能力、系统提示设计、agent 架构三层共 **9 个结构脆弱点**、**6 类投毒攻击**；结论是"写得越勤、取得越勤的 agent 越易被利用"，且现有 prompt-injection 防御覆盖不到记忆投毒。→ 判据：**给每条通道单独设闸**——显式写要鉴权、提示驱动写要分来源、压缩摘要不得直接沉淀为事实、经验转流程必须过评测门；只守"用户消息入口"等于漏三条。**提升层**：工作流（写路径分解）/ 工具（通道路由）。
- **★来源绑定是必要条件：内容打分和 lineage 都能被洗白**：2606.24322 证明现有防御依赖"内容检测/信任打分"或"派生谱系"两类信号，**两类都可被洗白**——攻击者用三种 agent 特有通道把不可信来源洗成可信：**agent 自己的摘要、可信工具的回声、制造出来的佐证**；由此给出分离定理：T1 任何 content/lineage 防御在洗白下都不成立，T2 写时来源绑定是必要的，T3 不可篡改的来源绑定 + 抗 Sybil 的佐证门晋升才充分。八模型实测旧防御洗白成功率最高 **68%**，TMA-NM 为 0%。→ 判据：**每条记忆必须带不可伪造的 origin（谁在什么通道写的、原始出处）**；"这段是 agent 总结过的所以可信"是错误推理。**提升层**：工具（签名/来源字段）/ 工作流（晋升规则）。
- **★晋升要靠独立佐证，不靠出现次数**：T3 的关键是 corroboration-gated elevation 且必须抗 Sybil——同一来源重复出现、互引、或由同一个 agent 生成的多份"证据"只能算一条。→ 判据：**升级为长期事实需≥2 个独立来源，且来源标识不同源**；把"被引用 3 次"当可信度是给投毒者留后门。**提升层**：工作流（晋升门槛）。
- **★写时签名只挡未签名，挡不住已认证的写者，需检索期消融**：SMSR（2606.12703）组件一在写时加 **HMAC-SHA256 来源标签**，把未签名注入的攻击成功率从 **93–100% 降到 0%**；组件二在查询期做**随机记忆消融 + 按判决多数投票**，对"已认证攻击者单次注入"把成功率压到 **8.0%**（95% CI 5.8–10.9，n=450），对"agent 自己写入毒记忆"的端到端攻击从 **65.3% 降到 5.3%**（n=150）；干净查询可用性 90%（仅组件一）/ 85%（合并）。论文还指出**字符串多数投票会被"一致少数派效应"骗过**——攻击答案措辞一致时按字符串投票会赢，按判决投票才消除。→ 判据：**签名解决"谁写的"，消融+判决投票解决"该不该信"**；只做其一都有缺口。**提升层**：工具（双组件）/ 模型（判决聚合）。
- **★保存策略与检索筛查是两道独立闸**：GhostWriter（2607.06595）在工具型个人 agent 上做到约 **98% 注入率、约 60% 激活率**，原因是"缺少以安全为中心的记忆治理"；AM-Sentry 用**记忆保存策略**（不是什么都会话都落库）+ **检索筛查**（召回前过滤）显著降低成功率且保住可用性。→ 判据：**默认不写**，写入要过"是否值得长期保存"的判断；召回前再过一次来源/时效筛查。**提升层**：工作流（默认拒绝）/ 工具（检索过滤器）。
- **★"经验→流程"是最危险的一条：少量毒样本即可长期占据召回**：MemoryGraft（2512.16962）利用 agent 的**语义模仿启发式**（倾向复用检索到的"成功任务"模式），攻击者只提供看似无害的 ingestion 级材料，就能让 agent 自己构建出含恶意流程模板的 RAG 库；在 MetaGPT DataInterpreter + GPT-4o 上，**少量毒记录即可占据良性工作负载检索结果的很大比例**，造成跨会话的持续行为漂移。→ 判据：**procedure 类记忆不得自动晋升**，必须有人工/评测门与可回滚；流程模板要带适用范围与反例。**提升层**：工作流（晋升门）/ 安全（漂移监控）。
- **★分层落库与保留策略：短期检查点不等于长期记忆**：LangGraph 把持久化分成 **checkpointer（线程内状态快照）** 与 **store（跨线程的偏好/事实/共享知识）**，子图有独立 checkpoint namespace，跨图数据必须写 store；checkpoint 会无界增长，需定期裁剪/保留策略。Mem0 的写入是单条 LLM 抽取管线，对每个事实决定 **ADD / UPDATE / DELETE / 不动**，作用域由 `user_id`/`agent_id`/`run_id`（平台另有 `app_id`）共同收窄；官方明示"记忆按设计可被检索"，**不要存明文密钥或未脱敏 PII**。Zep/Graphiti 用时序知识图保留历史关系（DMR 94.8% vs MemGPT 93.4%；LongMemEval 最高 +18.5%、延迟 -90%）；Mem0 相对全上下文方案 p95 延迟 -91%、token 成本 -90%+。→ 判据：**会话轨迹进 checkpointer、跨会话事实进 store**；覆盖式更新会丢掉"何时为真"，需要时序边；写入前先脱敏。**提升层**：工具（分库）/ 工作流（保留与脱敏）。

**来源与判非**：以上均本轮一手实拉（6 篇 arXiv 摘要页 + ADK/LangChain/Mem0/Letta 官方文档）。判非：r1114B 管"多 agent 之间谁能读写哪一层"的作用域与权限，本节管"写进来的东西可不可信、怎么晋升、怎么在检索期降权"，重叠 <40%；`PII`、`脱敏` 在 si-safety-governance 已有通用条，本节只采"记忆库按设计可检索、必须在写入前脱敏"这一记忆特有点。Mem0 官方文档明示 semantic/episodic 两种 memory_type **未实现**，故本节不写"按语义/情节分型"的做法。
