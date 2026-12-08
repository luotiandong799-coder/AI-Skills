---
name: meta/knowledge-governance
display_name: "AI智能体记忆与技能治理"
display_name_en: "AI Memory & Skill Governance"
description: "AI 智能体记忆与技能统一治理：解决记忆无限膨胀、身份/事实/偏好混层、技能内容重叠重复三大问题。分层判据（身份层/记忆层/画像层/技能层/外部记忆）+ 五类处置动作（保留/合并/压缩/外置技能/归档）+ 安全护栏，零信息丢失防膨胀。部署为定时任务后全自动巡检执行，无需人工触发。"
description_zh: "AI 智能体记忆与技能统一治理：解决记忆无限膨胀、身份/事实/偏好混层、技能内容重叠重复三大问题。分层判据（身份层/记忆层/画像层/技能层/外部记忆）+ 五类处置动作（保留/合并/压缩/外置技能/归档）+ 安全护栏，零信息丢失防膨胀。部署为定时任务后全自动巡检执行，无需人工触发；技能库冲突先查触发面重叠、单层单 owner、别名桩转发、按业务面升级、可拒绝硬门；多安装并存时同名先消歧到路径、定向更新不越 scope、只动归属可证明的副本、账本歧义保留原状、锁与回滚。"
description_en: "Unified governance for AI agent memory and skills: solves memory bloat, mixed identity/fact/preference layers, and overlapping or duplicated skills. Layered rules (identity/memory/profile/skill/external) + five disposal actions (keep/merge/compress/move-to-skill/archive) + safety guardrails with zero information loss. Runs as a scheduled auto-inspection task; no manual trigger needed."
version: 1.83.0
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

## r760A · 证据文件的"原件+描述符+分块"三条：无数量上限 · 上传不入模型 · 上传≠发布且无自动 GC（来源：docs.openclaw.ai `plugins/knowledge/evidence` 239,756B / sha256 a24dc41ab82e，2026-11-11 r760A 本轮实拉；逐串命中 `There is no evidence-count cap and no source-length cap` / `the model does not copy or generate encoded source bytes` / `Failed or discarded page saves do not delete uploaded originals`）

- **★证据是"原文件 + 不可变描述符"，不是复述**：每个 source 有一条**不可变描述符**：**保留路径、SHA-256、origin 归属**，可选 **filename / media type / size**；记录靠**描述符 ID** 引用它，可再带**闭区间行范围**、**精确引文**、或**引用专属归属**；**没有证据数量上限、没有源长度上限**；**page 可以不带证据，claim 与 relationship 必须带**。→ 判据：**"把原文摘几句塞进 claim"不是证据**——证据是原件，引文只是指向它的坐标。
- **★上传是"有界分块 + 日志"，模型不经手字节**：已落在宿主工作区里的文件优先用 **`knowledge_attach_file`**：给 `filePath`、**观察到的 `sha256`**、**新 request UUID**、filename、attribution、观察到的 `expectedVaultId`；插件**内部按有界块流式**，只回 attachment receipt——**模型不复制、不生成编码后的源字节**；中断后用**完全相同参数**重试，且**源必须保持未变**；它**只接受当前宿主工作区内的常规文件**（`fsPolicy.root` 固定时以它为准），**拒绝符号链接与硬链接**，**不适用于 sandbox 路径或 operator 动作，也不授予任意 Gateway 文件访问**。远端与沙箱客户端必须把"已授权的读文件结果"**程序化直接接进 `knowledge_attach`**，**不得让模型打印或重生成 base64**。`knowledge_attach` 按**≤48 KiB 解码**的顺序块上传，request UUID 稳定、filename/media/attribution 不变；**块大小限制的是每次调用，不是文件**；块记在 store 的 **`state.sqlite`**，重试比对 **offset / hash / size / final flag / metadata**；**尾块把完整原件装到 `<partition>/artifacts/<requestId>/<filename>` 且不覆盖已存在文件**；**SQLite 里只留块 hash 与 receipt**。→ 判据：**"大文件传不上去"先看是不是想让它走模型**——走模型就必然分块、必然可能重试，重试必须参数逐字相同。
- **★上传不等于发布，而且没有自动回收**：**上传不会发布页面**——要用返回的证据经 **`knowledge_save_page` 的 `attachments`** 追加，**revision 检查照样生效**；**失败或被丢弃的 page save 不会删除已上传的原件**，**也没有自动附件 GC**；下载走 **`knowledge_attachment`**，按**≤32 KiB 解码**并跟随 **`nextOffset`**，且**必须在授权 partition 内匹配某条记录的 reference 与 hash**；**没有任何工具接受任意宿主路径**；保留文件读取**拒绝符号链接、硬链接、不安全路径、非常规文件、以及读取期间被改动的文件**；原件用**流式读取计算 hash**。→ 判据：**"存了没人引用的原件"是常态**——发布与清理都不是自动的，孤儿原件要自己盘点。
- **提升层**：模型（证据=原件+坐标，claim 必须带证据）/ 工具（attach_file / attach 的分块与重试契约）/ 工作流（上传→save_page attachments 才发布；孤儿原件自管）/ 可复用 Skill（"字节不进模型、重试同参"的写法）。触发词：knowledge_attach_file、knowledge_attachment、state.sqlite、48 KiB、32 KiB、nextOffset、sha256 描述符。

## r760B · Knowledge 作为 memory provider 的四条：槽位排他 · store 按 agent 解析 · 共享读是投影 · 引用不授权（来源：docs.openclaw.ai `plugins/knowledge/memory-provider` 276,881B / sha256 bfff0ae85cd6，2026-11-11 r760B 本轮实拉；逐串命中 `the slot gate` / `Missing, foreign, and sandboxed callers are denied` / `The shared API is a projection` / `They grant no access` / `Failed indexing is an error, never an empty success`）

- **★memory 是排他槽位，Knowledge 没有"伴生模式"**：Knowledge 声明 **`kind: "memory"`**，用 **`plugins.slots.memory: "knowledge"`** 选中；**未被选中的 memory 插件会被 slot gate 直接禁用**——所以它**不可能与另一个 memory provider 并存**；它把 **native tools、只读 UI、memory provider runtime 一起注册**，**每个 store 一套存储运行时 + 一条串行操作道**；**选中它不迁移、不删除 `memory-core` 数据**，切回也**保留 vault**。→ 判据：**"两个记忆后端同时用"在这个槽位模型下不存在**——要共存只能一个当槽主、另一个走独立工具面。
- **★provider 调用按 agent 解析 effective store，越界者直接拒**：每次调用用**与 native 工具同一个 resolver** 解析"请求的 agent 的有效 store"；**`owner-private` audience 映射到 store 的私有 partition**；**`conversation` audience 映射到该会话的 partition**，或当 **owner 已授予该会话读权限**时映射到私有 partition；**缺失的、外来的、沙箱化的调用者一律拒绝**。→ 判据：**audience 不是"想读哪就读哪"的开关**——它是两个已授权去向之间的选择。
- **★共享读契约是"投影"，不是全量视图**：搜索在 **current / eligible / scope-filtered** 的记录上做 **BM25 关键词**（**不用 embedding**），**分数是 query-local 且强制 `minScore`**；provider **只声明 `memory` 这一个 source**，所以请求 **`sessions` 会在到达 Knowledge 之前被拒**；**搜索不按 project 过滤**；命中带 **title、assertion origin、attribution**，读**最多附 20 条 retained-evidence locator**；**完整证据、元数据与关系必须走 native 工具**；读只返回 **active eligible 的 page、claim、relationship**——**历史、已撤回、无效、fixture 记录只归 native 的 exact 与 history 工具**；读用 **1-based 行号**（**默认 100 行、每次最多 200**）。→ 判据：**拿共享读当"全库检视"会看不见历史与撤回件**——那是另一个工具面的职责。
- **★引用不授予访问，且"空结果"与"索引失败"必须分开**：reference 带 **provider、record ID、revision、content hash、store identity**，**本身不授予任何访问**；**revision 变了就拒绝读**，**别的 store 的引用或 cursor 也拒**；搜索 cursor **绑定 query / filters / scope / store / index snapshot**，**快照变了拒绝续页**；**索引失败必须是 error，绝不允许表现成空成功**；带 `purpose: "status"` 的 host status（doctor、CLI status）**只拿 readiness——没有记录数、没有 scope、没有 ID、没有路径**。→ 判据：**"搜不到"先分清是没命中还是索引挂了**——把后者当空结果，会让人以为知识库是空的。
- **提升层**：模型（槽位排他与 audience 语义）/ 工具（effective store 解析与拒绝面）/ 工作流（共享读 vs native 工具的分工、1-based 行号与 20 条 locator）/ 可复用 Skill（"引用不授权""失败不等于空"两条判据）。触发词：plugins.slots.memory、owner-private、conversation audience、retained-evidence locator、index snapshot、purpose status。

## r760C · Knowledge store 与访问的四条：一 agent 一有效 store · 首次授权才创建 · 切换只改名不复制 · 会话授权是唯一跨 partition 通道（来源：docs.openclaw.ai `plugins/knowledge/stores-and-access` 264,901B / sha256 a6abc163b29f，2026-11-11 r760C 本轮实拉；逐串命中 `An agent listed in two named stores is unavailable` / `Stores are created on an agent's first authorized use` / `There is no hidden private copy` / `reads and saves only its own conversation partition`）

- **★每个 agent 有"一个"有效 store，重复归属直接判不可用**：默认是**它自己隔离的 store**，或配置里**指名的共享 store**；**同一 agent 被列进两个命名 store 时该 agent 不可用，直到重复项被移除——Knowledge 绝不按"先匹配"解析**；**`agents` 列表为空的命名 store 仍留在库存里**；**删掉一个命名条目不删它的存储**——store 留在列表里当 unassigned，可以再被加入；**agent 从宿主移除就失去访问，它的 store 不删**；**membership 编辑不重载插件，就地生效**。→ 判据：**"给它多挂一个 store 就行"会把 agent 直接打成不可用**——这里没有"先到先得"。
- **★store 只在"首次授权使用"时创建，绝不重建空壳**：**settings 发现、operator 检视、status 轮询都不会创建 store**；**曾经存在、后来丢了目录/manifest/数据库的 store 报 `unavailable`，永远不会被重建为空**；**工具没有 store / agent / path / scope 选择器**——每次调用**由调用者 host-minted 的 memory audience 解析出 store**。→ 判据：**"状态里看不到 store"不代表它不存在**——查状态本身不创建，也不该被当成建库手段。
- **★三种切换语义全是"改名/移动"，没有一次是复制**：**Share this store** = 给该 agent 现有的隔离 store **命名**并加入别的 agent——**是改名不是复制**，已在别的命名 store 里的 agent 会**切过来**；**Use shared store** = 把 agent 移到既有命名 store，**当前 store 里的东西既不迁移也不合并**；**Use own store** = 回到它先前的隔离 store，或回到一个**首次使用时才新建的空 store**，**不从共享 store 复制、也不删除任何东西**；当 agent 共享了自己的隔离 store，**那个 store 就变成命名 store；它之后若选回自己的 store，会拿到一个全新的空 store——没有隐藏私有副本**。这些变更需 **`operator.admin`**。→ 判据：**"切过去再切回来数据总还在"是错的**——共享后再切回，等于换了一块新盘。
- **★会话的跨 partition 访问只有一条通道，而且默认不给**：**默认群/频道会话只读写自己的 conversation partition**；**owner 可以从 `Settings → Stores & sharing → Conversation access` 单独授予某个会话读其 agent 私有 partition 的权限**（同样需 `operator.admin`）。→ 判据：**"群里问一句就能读到主账号的记忆"默认不成立**——跨 partition 是逐会话显式授权的，不是群级默认。
- **提升层**：工具（重复归属与 unassigned 语义）/ 模型（首次授权才创建、绝不重建空壳）/ 工作流（三种切换都不复制、会话授权逐条给）/ 可复用 Skill（"没有隐藏私有副本"这条判据）。触发词：effective store、unassigned、Use own store、Share this store、Conversation access、operator.admin。

## r761A · Doctor 的三条诊断纪律：只报问题 · 归属不可证就不动 · 清理不确定就保留 findings（来源：docs.openclaw.ai `gateway/doctor/checks` 244,779B / sha256 d85889ec8582，2026-11-11 r761A 本轮实拉；逐串命中 `Problem-only skill and plugin notes` / `status shape cannot prove ownership` / `If subprocess cleanup cannot be confirmed, Doctor retains the server findings` / `Doctor defers MCP connections and records each enabled server with a follow-up command`）

- **★诊断默认"只报问题"，但正常清单必须另有入口**：Doctor 对 skill 与 plugin **只输出问题项**，**健康的库存留给 `openclaw skills check` 与 `openclaw plugins list`**。→ 判据：**"Doctor 没报我"不等于"我的技能/插件都正常"**——报告只覆盖异常，覆盖完整要靠另一条可查的清单；把"无输出"读成"全绿"，是漏检最常见的样子。
- **★状态形状证明不了归属时，只能报不能改**：对"LAN 绑定 Gateway 遗留的默认 HTTPS Tailscale Serve 路由"，**Doctor 不改这些路由，因为 status 形状无法证明 ownership**；确认确实 stale 之后，**只清它的根 handler 并手动配置受管的 loopback 入口**；退役的命名 Service 配置会在受管入口关闭时被移除，直到 operator 选定设备路由；自定义外部路由只给人工指引。→ 判据：**"看起来没人用"不是"可以删"**——能证明归属才动手，否则出报告加人工指引。
- **★清理不能确认时，保留 findings 并追加 cleanup 诊断**：运行期工具 schema 检查**遇到失败的 MCP server 会继续跑完剩余检查**；**子进程清理无法确认时，Doctor 保留该 server 的 findings 并额外加一条 cleanup 诊断**，要求先 inspect/stop 受影响的 MCP 进程再重跑；**更新期间 Doctor 推迟 MCP 连接**，逐个记录已启用 server 与后续命令，**核心工具 schema 仍照常检查**，更新后用 `openclaw doctor --lint --only core/doctor/runtime-tool-schemas` 单独看 MCP 工具。→ 判据：**"清理不了"要变成"多一条诊断 + 明确的下一步命令"**——静默跳过，等于下次还在同一个状态上重跑。
- **提升层**：工作流（诊断只报问题+正常清单分离、更新期分批检查）/ 模型（归属与清理证据不足的处理原则）/ 可复用 Skill（"不可证就不改""不可确认就保留证据"两条判据）。触发词：doctor checks、problem-only、ownership 不可证、MCP cleanup 诊断、defer MCP connections、runtime-tool-schemas。

## r761B · SecretRef 三字段契约与自作用例外两条：默认解析可覆盖但显式引用不回写 · 本人可改的资料不改权限（来源：docs.openclaw.ai `gateway/secrets/secretref-contract` 265,884B / sha256 17e652b7c968、`gateway/operator-scopes` 361,447B / 9ed9f00d5795，2026-11-11 r761B 本轮实拉；逐串命中 `SecretRefs contain exactly those three fields` / `Doctor backs up config and auth databases before rewriting them` / `Changing a source's default does not rewrite explicit refs` / `narrowly self-scoped exception to read-only behavior`）

- **★SecretRef 是"三字段 + 两级默认 + 同源优先"的确定性解析**：统一形状 `{ source: "env" | "file" | "exec" | "store", provider, id }`；**env 与 store 有隐式 provider**——取该源生效的默认别名（`secrets.defaults.env` / `secrets.defaults.store`），未设则回落到 `default`；**同源的 `secrets.providers` 条目优先**，没有条目就用内置读取器；**结构化引用总是带 provider**；**老对象只有 `source`+`id` 时跑 `openclaw doctor --fix`**，Doctor 会把该源配置的默认 provider 补进**已注册的配置凭据**，**但存储的 auth-profile 引用保留历史 `default` provider，与配置默认互不影响**；**Doctor 在重写配置与 auth 库之前先备份**，更新路径走同一修复；Plugin SDK 的输入强转保持兼容，SDK 的 auth 写入按当前格式保存。→ 判据：**"改了默认就等于所有引用都跟着变"不成立**——默认只补没写 provider 的，显式写死的要自己核对。
- **★SecretRef 只允许这三个字段，超字段要"报告移除 + 保留原件"**：`SecretRefs contain exactly those three fields`；若老的无 provider 引用（在已注册配置凭据或 auth profile 里）**还带其他字段**，Doctor **报告这些字段的移除，并在备份或源归档里保留原始 config / auth 行，之后才写当前格式**；**注册凭据路径之外的 opaque 值保持不动**；**新 SDK auth 写入在改动存储或发布状态之前就先拒绝扩展输入**——要留元数据就**单独存**，并显式调用 `coerceSecretRef` 选当前格式。校验：`provider` 匹配 `^[a-z][a-z0-9_-]{0,63}$`；env 的 `id` 匹配 `^[A-Z][A-Z0-9_]{0,127}$`；file 的 `id` 是**绝对 JSON pointer**（`/...`）或 `singleValue` 下的字面量 `value`；其他别名与所有 `file`/`exec` 引用**都要求同 `source` 的已注册 `secrets.providers` 条目**；**改某源默认不会重写显式引用——改完后仍写 `default` 的引用必须匹配同源已注册 provider，否则解析失败**。→ 判据：**"顺手多塞一个字段"会被当成迁移事件处理**——敏感引用是窄契约，元数据另存。
- **★只读 scope 里有"窄自作用例外"，改资料不等于给权限**：`operator.read` 或 `operator.sessions.read`（含其隐含的 write/admin）允许**已认证的人改自己的显示名、头像、credit 偏好**；**仅会话 scope 下头像下载限于该人自己的 profile**；**改别人的 profile、分配角色、绑定身份别名、合并 profile 仍需 `operator.admin`**；原文强调这些编辑**不授予一般写访问**。同理个人 GitHub 连接管理也是另一条**窄自作用例外**（`users.github.*`）。→ 判据：**"能改自己头像"与"能改别人资料"是两件事**——自作用例外的边界是人自己，不是"读写同源"。
- **提升层**：工具（SecretRef 解析与校验语法）/ 模型（默认与显式引用的分离、自作用例外不扩权）/ 可复用 Skill（"窄契约 + 元数据另存"的迁移写法）。触发词：SecretRef、secrets.defaults、auth-profile 默认、coerceSecretRef、doctor --fix 备份、self-scoped exception。

## r761C · 心跳迁移到普通 automation job：先落库验证再删旧配置、删了不复活（来源：docs.openclaw.ai `gateway/heartbeat` 267,704B / sha256 b0eb8726b672，2026-11-11 r761C 本轮实拉；逐串命中 `canonical jobs have been persisted and verified` / `A one-time provisioning receipt survives job deletion` / `resolve that problem and rerun Doctor rather than deleting the configuration or scratch manually`）

- **★监控迁移的正解是"转成可编辑 job"，先持久化验证再退役旧输入**：heartbeat 监控现在走**普通 automation job**；`openclaw doctor --fix` 把每个既有 monitor 转成**可编辑 job**，**保留 identity、run history、scratch 字节与 revision（含删除 tombstone）、disabled 或 auto-disabled 状态、调度锚点与 pending scheduling slots**；同时转换 legacy `heartbeat-task:*` job，并**导入受支持的 `HEARTBEAT.md` 内容与 task block**，之后才退役旧输入；**只有在 canonical job 已持久化并验证之后，Doctor 才移除 legacy `agents.defaults.heartbeat`、`agents.entries.*.heartbeat` 与特殊 channel heartbeat 可见性配置**。→ 判据：**迁移的提交点在"新落库+验证通过"之后，不在"转换开始"**——顺序反了就是不可回滚的数据丢失。
- **★迁移被阻塞时点名剩余输入，不许手删配置或 scratch**：如果转换被阻塞，**诊断会点名剩余的那个输入**；**解决该问题再重跑 Doctor，而不是手动删配置或删 scratch**。→ 判据：**"清干净重来"在迁移里等于销毁证据**——阻塞项是待修项，不是待删项。
- **★迁移后编辑不会被覆盖，删掉的 monitor 不会复活**：迁移之后**就在普通 job 上改**；**重复跑 Doctor、配置重载、Gateway 重启都不会覆盖你的 job 编辑，也不会重建已删 monitor**；**一次性 provisioning receipt 在 job 被删除后仍存活**，所以**删除默认 monitor 是永久选择**。→ 判据：**"下次 doctor 会不会把我删的又装回来"是可以回答的**——默认不复活；这条要写进迁移说明，否则用户不敢删。
- **★原文件先归档再移除，跨盘另留私有副本；重建了只报路径不读内容**：导入的 `HEARTBEAT.md` 字节在**原文件被移除之前**归档到 state 目录的 `backups/heartbeat-migration/`；**workspace 与 state 目录在不同文件系统时**，Doctor 还会在**原位置旁的私有 `HEARTBEAT.md.doctor-archived.*` 目录**保留原件（**通过已打开的文件描述符写入仍可在这里恢复**）；**迁移完成后被重建的文件会被保留并由路径上报——不读其内容、不跟随符号链接**，即使无法安全导入也如此；它**不阻塞 Doctor、不影响更新准入，也不覆盖 operator 自己的 job**。→ 判据：**归档要在删除之前，且要覆盖"跨盘"与"重建"两个边角**——只做同盘 rename 的迁移，换机器就丢原件。
- **提升层**：工作流（迁移顺序与阻塞处置）/ 可复用 Skill（"新落库验证→再删旧输入"的迁移模板）。触发词：heartbeat migration、automation job、HEARTBEAT.md 归档、provisioning receipt、doctor --fix。

## r762A · 知识补链的两条纪律：确定性 relink 与维护趟次的失效语义（来源：docs.openclaw.ai `plugins/knowledge/maintenance` 244,005B / sha256 1224616f6614，2026-11-11 r762A 本轮实拉；逐串命中 `It has no model tier` / `replays instead of duplicating` / `does not discard matching midnight slots` / `Two passes never run at once`）

- **★relink 是"无模型、不新建、不改正文"的确定性补链**：它只做一件事——把 `knowledge_remember` 存下**但没有 subject** 的 claim，挂到它**唯一指名**的那个实体页。准入：**active、valid、没有 linked entities、引用了 retained 的 remember 摘录**；按**稳定 ID 顺序**处理，三级判定：`page`（claim 的 `source_page` 是活跃实体页）/ `hint`（`subject_hint` 恰好指名一个实体页）/ `mention`（claim 文本按 **ID、标题或别名**唯一指名且**没有竞争名**）；其余一律 `ambiguous` 或 `no_subject`，**保持未链接**。link 是 **entities annotation**，经正常 journal、receipt 与本地 Git 路径发布；**每个 link 的 request ID 由 claim ID + revision + subject 派生——被中断的趟次重放而不重复**；**发不出去的 link 计 failed，下一趟重试**。原文点睛：它**没有 model tier**——**解析不出来的 claim 就保持未链，而不是给一个没有依据的猜测**。→ 判据：**补链是收敛动作不是创作动作**——宁可留 ambiguous，也不要模型"看着像"就挂上去。
- **★跑之前先 dryRun，跑之后按 cursor 续页**：`knowledge_relink` 在调用者有权限的分区里跑，**需要 writes 已启用**；**先 `dryRun: true`**——只报各类结果的计数与**每类最多 10 个例子**、不发布；`limit`（1–500，默认 100）限定一次检查多少条未链接 claim；用**相同 `dryRun` 值**跟着 `nextCursor` 直到 `null`；`include: "all"`（**仅 dry run**）列出**所有**当前既无链接页也无 source page 的 claim（不论哪个工具存的，供人工复核）——**relink 只链 remember 存的那些，其余只给人看**。→ 判据：**批量写操作的标准动作是"dry→读计数与样例→再实跑"**。
- **★定时维护趟次的失效语义：不排期 ≠ 插件坏了**：默认每日 **03:30** 在 **Gateway 主机时区**跑，走**插件服务调度器**，因此**不出现在 OpenClaw automations**；`schedule` 是**五字段 cron**（分/时/日/月/周），按**配置时区的本地民用时**；**夏令时前跳**时——**被跳过的那一天不会丢掉次日匹配的午夜槽位**，而**不存在的本地时刻直接跳过**；**非法 schedule 或时区不会禁用插件**：只是**这一趟不排期**、记一条 warning，`Settings → Maintenance` 显示该错误。每趟**按 500 claim 一页**遍历**每个 store 与其中每个会话分区**；**不存在或未就绪的 store 跳过且绝不创建**；**一个 store 失败不阻断其他 store**；**插件重载或 store 重新分配会结束当前趟**；下一槽位与上次结果落在 `<state dir>/knowledge/registry.sqlite`；**Gateway 停机期间错过的槽位在下次启动 60 秒后补跑**；**两趟永不并发**；每趟记一条摘要日志，**任一 store 失败则记为 warning**；`operator.read` 及以上可在 `operatorRead` 为 true 时读同一份状态。→ 判据：**"没跑"要分清是没排上、时区错、还是插件停了**——三种表现不同，故障单别写成一种。
- **提升层**：工具（relink 三级判定与 request ID）/ 工作流（dry→实跑→cursor 续页；补跑与不并发的运维预期）/ 可复用 Skill（无模型补链的写法）。触发词：knowledge_relink、subject_hint、ambiguous、dryRun、nextCursor、maintenance schedule。

## r762B · 审计状态与风险等级是两个轴：要问"该怎么办"也要问"有多大权"（来源：docs.openclaw.ai `clawhub/security-audits` 274,311B / sha256 571529897a7f，2026-11-11 r762B 本轮实拉；逐串命中 `Risk level asks: "How much power is here?"` / `Audit status asks: "What should I do with this result?"` / `Audits are strong safety signals, but they are not a guarantee`）

- **★审计状态回答"该怎么办"，风险等级回答"有多大权"，两轴不可互替**：**Audit status**——`Pass`（未发现 low 以上的问题）/ `Review`（先读 findings，**仍可能是合法发布**）/ `Warn`（存在高影响关注或警告信号，格外小心）/ `Malicious`（**不要安装**）/ `Pending`（审计未完成）/ `Error`（审计没跑成）。**Risk level** 描述的是**"按预期使用时的爆炸半径"**：`Low` 少量敏感权限或用户影响 / `Medium` 有实义权限（如账号访问、改数据）/ `High` 高影响权限、严重 findings 或恶意信号。原文举例：一个**发布类** skill 可能显示 `Review` + `Medium`——**这不代表恶意**，而是**目的相符但握有实义账号权限**。→ 判据：**只看 Pass 就装 = 只回答了一个轴**；两个轴一起读，才知道"能不能装"和"装完要盯什么"。
- **★Pass 是安全信号不是安全保证，装前要过六项清单**：审计结果**不能保证无风险**（原文 `not a guarantee that a release is risk-free`），对**能发布内容、改数据、跑命令、读文件、访问生产系统**的工具尤其不能用 Pass 顶替判断。装前逐项看：① 审计整体状态；② 风险等级；③ 列出的 findings；④ **所需凭据、权限或环境变量**；⑤ owner / 来源 / 版本 / changelog / 下载量 / 星标等信任信号；⑥ findings 的"是什么"与"为什么被标记"。→ 判据：**"它要什么权限"比"它评了几级"更该先读**——权限清单决定爆炸半径的落点。
- **提升层**：模型（两轴判断框架）/ 可复用 Skill（安装前六项清单）。触发词：audit status、risk level、Review + Medium、Pass 不是保证、findings。

## r937A · 四点增量：**RAG 的入场阈值是 20 万 token、分块先补上下文再嵌入、评测用 1−recall@20、重排走 150→20 两段**（来源：Anthropic Engineering《Introducing Contextual Retrieval》2024-09-19，`anthropic.com/engineering/contextual-retrieval`，2026-11-18 实拉，正文 203,794 B / hash `7d1220439182`）

- **★知识库小于 20 万 token（约 500 页）就不要上 RAG，整库塞进 prompt 配 prompt caching 更简单也更准**：原文给的阈值是 **200,000 tokens**；配缓存后延迟降 **>2 倍**、成本降 **最多 90%**。→ 判据：**先量库再选架构**——**上检索是有成本的（分块丢上下文、召回失败、维护索引），小库上 RAG 是负优化**。与本模块 §混合检索 的分工：那条管"要检的时候怎么检"，本条管"**该不该检**"。**提升层**：工作流（检索架构选型）。
- **★分块不能切完就嵌入：每一块要先补一段"它属于哪份文档、哪一章、在讲什么"的上下文，再拿去做嵌入与 BM25 索引**：原文举的例子最典型——块里只有"公司本季度营收环比增长 3%"，**没说是哪家公司、哪个季度**，于是问题"ACME 2023 Q2 营收增长多少"永远召不到它。补上下文后：contextual embeddings 让 top-20 召回失败率降 **35%**，再加 contextual BM25 降 **49%**。成本可算：800 词块 / 8k 文档 / 100 词上下文的设定下，一次性生成上下文化块约 **$1.02 / 百万文档 token**（靠 prompt caching 摊薄）。→ 判据：**块的自解释性比块的大小更重要**；**先问"这一块单独拿出来，还知道它在说什么吗"**。**提升层**：模型（上下文补全）+ 工作流（索引构建）。
- **★检索质量要用 `1 − recall@20` 量，不用"看着还行"**：指标定义是**top-20 块里没捞到相关文档的比例**，并在**每个 embedding 组合上分别跑**（原文跨代码库/小说/arXiv/科学论文四域验证，结论是"上下文化在每个组合上都有提升"）。三档数字可直接当基准：**contextual embeddings −35% 失败率 → 加 BM25 −49% → 再加 rerank −67%**。→ 判据：**没有失败率指标就没有调优方向**；**只看几个好例子，会把"大多数查询召不到"这件事完全藏起来**。**提升层**：工作流（检索评测）。
- **★重排是两段式：先粗召 top-150，再让 reranker 逐块打分取 top-20 进 prompt**：粗召阶段宁可多（150），重排阶段才收窄（20）——**"给模型看的少"和"检索时捞的多"是两件事**，前者省 token 与延迟，后者保召回。→ 判据：**重排的价值来自"候选池足够宽"**；候选只给 20 条再重排，等于没有重排。**提升层**：工具（检索参数）。

## r943C · 能力目录四条：索引与正文分离 · 目录是权限投影 · 错误回执要有界 · 组装有四个时点（来源：OpenClaw 官方《Tool Search》`docs.openclaw.ai/tools/tool-search.md` 34,335 B / `53666796673d` +《Context engine》`docs.openclaw.ai/concepts/context-engine.md` 32,176 B / `b870f945ae17`，2026-11-18 实拉）

- **（r943C-1）索引给"名字 + 短描述"，正文按需 describe/call；空间不够先压描述不删条目**：Tool Search 把大工具目录挡在 prompt 之外，模型拿到的是**有界的能力目录**加 `tool_search`/`tool_describe`/`dispatch_action` 三个控制面；目录**随活动模型的上下文窗口缩放**，空间紧张时"**descriptions shorten before tool names are omitted**"，而且"**every authorized catalog entry remains searchable and callable**"，需要精确 schema 时再 describe 单个。→ 判据：**知识库的索引层就该是"短描述 + 可发现"，不是全量正文**；空间不足时的正确降级顺序是"压描述 → 再谈别的"，**删条目等于永久放弃可发现性**。**提升层**：工作流（渐进披露）。
- **（r943C-2）目录是"权限投影"，不是全量清单——未授权的东西连名字都不该出现**：每轮规划时按固定顺序构建目录：解析 agent/profile/sandbox/session 的**生效 tool policy** → 列 OpenClaw 与插件工具 → 列 MCP → 加 client 工具 → 应用 include/exclude → 生成**按政策过滤的能力目录**放进缓存稳定的系统提示前缀。原文细则：**MCP 与 client 的名字/描述不复制进 system prompt**（默认模式只把 MCP 的短净化描述放进 `tool_search` 自己的描述里）；**direct-only 工具保持可见但不入目录**、仍可被搜到完整 schema。→ 判据：**索引必须先从权限算起**——先列全量再事后拦截，等于把能力边界泄漏给了模型；"不可见但可搜"和"不可见也不可搜"要按政策明确分开。**提升层**：工具（权限投影）。
- **（r943C-3）参数错误要给"有界可纠错回执"，并在校验阶段就失败**：非法参数会带上**可渲染的期望输入签名**、**被拒字段收到的实际类型**，以及**短的标量预览**（例如能看出 `"10"` 是字符串而非数字 `10`）；**敏感字段与已注册密钥脱敏**，任意文本与容器内容一律不给；诊断**有界**，并且**在校验阶段失败、目标工具绝不执行**。→ 判据：**错误信息也是知识**——要足以自纠（签名＋类型＋最小样本），又不能变成泄漏面（脱敏＋截断）；"先跑再说"在参数层就该被挡住。**提升层**：模型（错误契约）。
- **（r943C-4）知识组装有四个固定时点，别混在一个步骤里**：上下文引擎在每次模型运行参与四个生命周期点——**ingest**（新消息入库/索引）、**assemble**（每轮返回预算内的有序消息，可附 `systemPromptAddition`）、**compact**（窗口满或 `/compact` 时摘要旧历史）、**afterTurn**（持久化、触发后台压缩、更新索引），另有可选 `maintain()` 做**安全重写**；`turnMaintenanceMode: "background"` 可把它变成延迟工作而不阻塞回复。→ 判据：**索引、检索、压缩、注入是四个不同职责**——混成一个"整理上下文"的动作，就没法做增量索引、也没法让压缩不阻塞回答；此外"接受后台维护"不等于"清理已完成"（异步工作要能被 join）。**提升层**：工作流（组装时序）。

## r947B · 知识库治理五条：页面预算按拓扑分级 · 写权限三处分权 · 备份三件套 · 重试绑定 payload · 合页是重定向不是揉文本（来源：OpenClaw 官方《Knowledge》`docs.openclaw.ai/plugins/knowledge.md` 22,024 B / `fd1bcb5abde3` +《Knowledge corrections and merges》`docs.openclaw.ai/plugins/knowledge/corrections.md` 7,950 B / `f6d819ce2f76`，2026-11-18 实拉）

- **（r947B-1）页面预算是"按链接拓扑分级"的，超了就地拒写，但 claim 不受限**：page body 的预算按"一两次默认读取"大小设定；`pageBudgets.hubPercentile` 默认 **90**——链接度（link-degree）达到该百分位的页面被判为 **hub**，拿到**更小的正文预算**；会超预算的写入 "**save nothing** and explain how to split the page"（不是截断保存）；**claims are never limited**。→ 判据：**高被引页面要更短、细节下沉成 claim**——被读得最多的页最该克制篇幅；截断保存比拒写更危险，因为它悄悄丢内容。**提升层**：工作流。
- **（r947B-2）写入即生效无审批步；"能读"不等于"能写"，关写要关三处**：`published` receipt 只表示**文件已写**，原文 "Saved records are immediately available. **There is no approval or acceptance step**"；Control UI **只读**，改记录只能让 agent 在新会话执行；operator 的 `operator.read` **不能**保存知识，改 store 归属需 `operator.admin`；`writesEnabled: false` 时**写工具拒绝、内存提示里省略保存指引、且不再提供 flush 计划**。→ 判据：**只关写工具不等于关写**——提示里还在教它保存、还有 flush 计划，模型仍会尝试；三处一起关。**提升层**：工具（权限）。
- **（r947B-3）备份是三件套；只备 Markdown 或 Git 不算备份**：必须一起备 `registry.sqlite`（store 身份、agent 绑定、维护排期）+ 每个 store 的 `state.sqlite`（journal、历史、搜索索引、Git 队列、**持久 guard 表**）+ `vault/`（Markdown 记录、证据、本地 `.git`）；**恢复或过期的 active Markdown 不能清除 guard**，withdrawal 优先于 supersession；只恢复 Markdown/Git **无法为已不存在的记录重建 guard**。→ 判据：**"文档还在"不等于"知识库状态还在"**——"这条被撤回过""这条被取代过"记在 SQLite 里，恢复文档会把废结论复活。**提升层**：工作流。
- **（r947B-4）丢响应后的重试必须同 ID 同 payload；冲突保留三方并阻断读**：重复**完全相同**的 request 与 payload，或用 `knowledge_resume` 继续已接受的请求；**同 ID 换 payload 会被拒**；冲突时保留 **proposed / original / displaced** 三份材料，并**阻断读直到复核**，resume 绝不覆盖冲突编辑。→ 判据：**幂等键要绑 payload 指纹**，否则"重试"就变成"改写"；冲突不能自动择一，先冻结读再让人看。**提升层**：工具。
- **（r947B-5）合页是"重定向 + 补缺"，不是把两页正文揉在一起**：`knowledge_merge` 后 absorbed 页**留盘**标 `lifecycle: merged` / `merged_into`，所有引用在**读时解析**到 survivor（不改写引用记录）；survivor 只吸收自己缺的标题、别名、标签、证据与字段，**自己的值优先、冲突上报**；**正文永不自动合并**（要合并必须显式提供 `body`，且同样受页面预算约束）；新写入若引用被合并页面会被拒并返回 survivor ID；链最多 **8 跳**，环/死胡同/超长链无效且相关记录被隐藏；`mergeCandidates` 只按**命名空间身份别名（强）**或**归一化精确标题（弱）**出候选，原文明确 "**never merge on name similarity alone**"。→ 判据：**合并的默认动作是改指向、补缺失、报冲突**；把正文揉起来是不可逆的内容损失。**提升层**：工作流。

## r951B · 知识治理五条：丢失即不可用不空重建 · 会话授权三分无只写 · id 才是身份 · 三条时间语义分开 · Git 是内容历史不是备份（来源：OpenClaw 官方《Knowledge stores and access》13,506 B / `fabaf1cce31a`、《Knowledge records and ontology》12,241 B / `b8f54c91271e`、《Knowledge local history》4,320 B / `9427381092f7`，2026-11-19 实拉）

- **（r951B-1）store 丢了就报不可用，绝不拿空库顶替**：**配置是成员关系的权威，registry 是 store 身份、绑定与恢复状态的权威**（store 路径是 registry 事实，不是配置项）。已存在的 store 若**丢了目录、manifest 或数据库**，状态报 `unavailable`，**永不以空库重建**；删命名条目**不删存储**（仍列为 unassigned 可再并入）；移除成员也不删店。工具层**没有 store/agent/path/scope 选择器**——每次调用都从调用者 **host 铸造的 memory audience** 解析目标库，所以"这个库叫什么都行，谁来调决定用哪个"。→ 判据：**"库找不到"要报错，不许静默新建**；空库最危险的地方是它看起来正常。**提升层**：工具/工作流。
- **（r951B-2）会话授权是三分而不是"给不给"，而且没有"只写"档**：默认群/频道会话**只读写自己的 conversation partition**；owner 可授 **只读**（读私有 partition，**保存会报错，且该会话的提示词里不再出现保存指引**）或 **可读可存**（等同 owner 直连）。**没有 save-only grant**——因为保存会写到私有 partition，其结果等于向"读不到私有记录"的会话泄露既有内容。授权按 **conversation session key**：**以 `:` 延伸的 thread/topic 继承上级授权、最具体者胜**、spawn 子会话已共享根会话 audience；**read 授权同时包含 Knowledge index 与自动召回候选**。**撤销/收窄会在下一次 authority check 让在飞工作失败**并回到自有 partition，但**删不掉该会话已经取回的内容**。→ 判据：**权限按"能做什么"枚举，别按"开/关"**；只写档本身就是泄露路径。**提升层**：工作流。
- **（r951B-3）记录的 identity 是 `id`，不是文件名、标题或别名**：每条记录是 UTF-8 Markdown + 闭合 `---` 的 YAML 1.2 frontmatter，必须含 `format: knowledge-record-v1`、opaque `id`、正整数 `revision`、`kind`、`scope`、`lifecycle: active|superseded|withdrawn|merged`（**没有 candidate / approval 状态**）。**未知 frontmatter 在读与页面保存时原样保留**；**重复 ID 仍在清单里，但精确查找对它们不返回记录**；信封或 YAML 非法的文件**留在盘上并进诊断**，类型化记录若 ontology 数据/引用非法则**仍可 inspect、标 invalid**。claim 必须带**非空 evidence**；**未解析的说话人留作 attribution 文本，绝不编造 entity ID**。→ 判据：**改名/改标题不能改身份**；用文件名当主键的系统一改名就断链。**提升层**：模型（数据结构约束）。
- **（r951B-4）"发生 / 到期 / 失效"是三条时间语义，不能混用**：`occurred_at`（事件或陈述发生时间）与 `due_at`（承诺到期日，**从不据此排期任何工作**）**不影响检索资格**；真正决定是否还在 active 结果里的是 `valid_from`/`valid_until`（UTC，**含头不含尾**）与 `expires_at`（之后离开 active 结果）——**过期、未生效、已结束的断言退出 active lookup / search / connections**。取值必须是真实的 `YYYY-MM-DD` 或**带秒且显式 `Z`/数值偏移**的时间戳：**不推断午夜、不推断时区**；未知值**必须整条省略，不能写空字符串**。→ 判据：**"什么时候发生的"和"什么时候不再算数"回答的是两个问题**；混成一个字段，要么旧事实永不退休，要么新事实一入库就失效。**提升层**：模型/工作流。
- **（r951B-5）本地 Git 是内容历史，不是备份；而且它是 outbox 不是第二个库**：装了 `git` 且 `writesEnabled=true` 就自动启用（无独立开关），只在 `vault/.git` 初始化或**精确复用该根已有仓库**——**绝不收养外层仓库**；无 remote/fetch/pull/push、无凭据。发布先在 SQLite 短事务里 journal 意图，再**在写锁之外**安装文件，提交 Git 再与 receipt 同事务记账；**Git 失败从不回滚发布、也不把发布变成冲突**，receipt 报 `committed`/`pending`/`unavailable`（可重试，**没有后台重试定时器**）；**队列是 outbox，Markdown 始终是权威**——Git 中断后继续编辑**不丢中间版本**，但**两次扫描之间的编辑无法重建**；>100 MiB 原件与媒体不进自动快照；**仓库覆盖整个 vault（含所有 conversation partition），插件访问检查不过滤它**——不能把 `.git` 当"按权限范围"的东西共享。→ 判据：**"有 Git 历史"不等于"能恢复"**；备份仍是 registry + state.sqlite + vault 三件套。**提升层**：工作流。

## r955B · 知识治理五条：活动面板是使用痕迹不是审计 · lint 六类要照单跑 · 窄变更接口会整表覆盖 · 坏输入要"宁拒不写"且禁止连带清理 · 回滚要分"删/恢复"并写明不覆盖哪些故障（来源：OpenClaw 官方《Knowledge Control UI》`docs.openclaw.ai/plugins/knowledge/control-ui.md` 6,837 B / `01e212a97aa5`、《CLI: wiki》16,640 B / `bfaca4b73455`，2026-11-19 实拉）

- **（r955B-1）"会话活动面板"是使用痕迹，不能当审计日志用**：provenance **只来自宿主工具上下文**（agent、session key、session incarnation、tool-call ID）——**工具入参设置不了它**；每次发布**在同一事务里为每个受影响记录写一条 write 事件**，**重试不会重复写**；读取/精确查找/搜索/记录列表/连接查询**按尽力而为记录返回身份**，且**搜索与列表显示为 Found 或 Listed，不算 full read**；**记录失败绝不让读取本身失败**；**操作员巡检、provider 投影、证据下载、修订历史读取一律不记录**，原文明确 **"This is not a security audit log"**；事件只存在 store 的 `state.sqlite` 里，**无法从 Markdown 或 Git 重建**，**无历史回填、无保留期清理**。面板按 agent / session key / incarnation 过滤，**会话重置后不会把旧活动混进来**；**预览显示的是当前内容，不是事件当时的 revision**；只有面板可见、已连接、且停在最新条目时才每 10 秒轮询，**翻旧条目不会被后台刷新打断**。→ 判据：**要回答"谁在什么时候改了什么"只能用 write 事件**；缺失的读取记录**不能反证"没读过"**。**提升层**：工具/工作流。
- **（r955B-2）lint 的六类检查要当"信任前清单"照单跑，别只读正文**：`wiki lint` 覆盖 ①结构问题（断链、缺失/重复 id、缺 page type 或 title、frontmatter 非法）②provenance 缺口（缺 source id、缺导入 provenance）③矛盾（被标记的矛盾、冲突主张）④开放问题 ⑤低置信度页与主张 ⑥陈旧页与主张；**有意义的更新之后要跑**。→ 判据：**矛盾与低置信度不是"读一遍能看出来"的东西**，必须让 lint 列出来再决定信谁。**提升层**：工作流。
- **（r955B-3）窄变更接口的"列表参数=整表替换"是最容易静默丢数据的地方**：`wiki apply synthesis` 只刷新受管 summary body，`apply metadata` 只改元数据，**受管生成块保持完整**（这就是"不要手改页面"的替代路径）；但 `--source-id` / `--contradiction` / `--question` **每个列表参数都替换整个已存列表**——所以必须先 `wiki get` 读回，再把**想保留的每个值都重复传一遍**，**没传的列表才保持不变**；成功输出会报前后计数（`metadataListChanges`）；**要清空列表只能用 `wiki_apply` 传空数组，CLI 没有 clear 标志**。刷新 synthesis **不带 `--status` 会保留原状态**，新页默认 `active`；body 文件必须**常规文件 + 非空 UTF-8**（符号链接到常规文件可以，**FIFO/特殊文件/空文件/非法 UTF-8 在改动前就拒**）。→ 判据：**窄接口不等于窄影响**——带列表的"窄接口"是全量覆盖语义，每次写前先读。**提升层**：工具/工作流。
- **（r955B-4）导入要"宁拒不写"，且坏输入必须能阻止连带清理**：`ingest` 只收**本地路径**（无 URL 导入）、拒二进制、**必须有效 UTF-8**；畸形输入**拒绝且不替换既有 source page**；**已存在的页面若 UTF-8 畸形也拒绝重写其人工笔记**。OKF 导入：坏的 concept 文档**跳过并给 `unreadable-entry` 警告**，其余仍导入，但**任何导入警告都会禁止 stale-page pruning**——**一份损坏的源不能把它以前导入过的 concept 删掉**；**根 `index.md` 不可读则整个导入停在前置**（它决定 bundle 身份）。`ingest`、bridge/unsafe-local 同步、ChatGPT 导入都遵守这套拒绝语义；并发 `ingest` 与 Gateway bridge 导入**互等对方的 source 写入与编译完成**，**`ingest` 等锁上限 5 分钟**再报超时；导入后总是重新编译。→ 判据：**"部分成功"必须同时关掉破坏性后续动作**（剪枝/清理），否则坏输入会放大成删除。**提升层**：工具/工作流。
- **（r955B-5）回滚要分"删新建"与"恢复覆盖"，并写明它不覆盖哪些故障**：ChatGPT 导入回滚**删除这次新建的页、恢复被覆盖的页**；**导入之后又被改过的页不删，移到该 run 的 `.openclaw-wiki/import-runs/<id>/recovered/` 目录**；恢复路径在**重试与后续 `alreadyRolledBack` 响应里仍然返回**；中断的 run 在目标恢复或派生编译未完成时**保持 `rolling_back`**；一个**持久化的 process-restart fence** 把阶段分开——越过它之后，重试**只重建索引与编译缓存，不重写源页、也不移动后续同名的路径写入**；而这条保证**只覆盖进程内失败与普通文件系统调用返回后的进程重启，不覆盖内核或主机断电的顺序问题**。→ 判据：**回滚承诺必须带边界说明**——"能回滚"和"断电也能回滚"是两件事，混着说就是过度承诺。**提升层**：工作流/可复用 Skill。

## r957C · 知识维护与 Scribe 六条：定时 agent 任务每轮干净起跑 · 改自动化要回到有授权的入口 · 三态分开（跑完/没事可做/被外部挡住）· "已提交"≠"正在跑" · 读不到就省略不估算 · 活动 provenance 只认宿主且不是审计日志（来源：OpenClaw 官方《Knowledge scribes》`docs.openclaw.ai/plugins/knowledge/scribes.md` 20,729 B / `4a439bdc16df`、《Knowledge Control UI》`/plugins/knowledge/control-ui.md` 6,837 B / `01e212a97aa5`、《Knowledge maintenance》`/plugins/knowledge/maintenance.md` 7,462 B / `f2f9e0e515ee`，2026-11-19 实拉）

- **（r957C-1）定时跑的 agent 任务要"每轮干净起跑"，读的是随包发布的技能而不是上一轮的副本**：scribe 是 Knowledge 替你起的一个**你拥有的会话**，按自带 skill 跑一次或按计划跑，结果存进当前查看 agent 的 store；**持续型每次运行都在该会话的一个全新 session 里开始**（automation 的 `current` 目标）——**保留会话的私有访问与 workspace，但不带此前运行的历史**；因此它读的是**已安装 Knowledge 自带的 skill**，而不是前几轮跑出来的副本；setup 与 repair 轮留在会话里，运行过程去 Recent runs 看。→ 判据：**"同一会话"不等于"同一上下文"**；定时任务共用历史会把上一轮的错误与旧副本滚进来。**提升层**：工作流/可复用 Skill。
- **（r957C-2）改自动化要回到"有授权的入口"，不能在页面上直接编辑**：起始需要 `operator.write`；setup 的 prompt 由选项生成、**可手工编辑，一旦手改，再改选项不再重新生成**（对话框会标明当前是哪种）。持续型 scribe **自己建一条 automation 并报 on**，**setup 那一轮从不跑第一轮**（第一轮由 Scribes 页请求）。升级后要让**该会话发一条 `Update the Knowledge scribe` prompt 重新声明 automation**——因为**从页面直接编辑会丢掉 automation 的"你自己那一轮 turn 的授权"**。更新时的保留清单：schedule、**disabled 仍 disabled**、以及 prompt 未设置的选项（模型/thinking override、**显式工具清单原样**、active hours、pacing、idle-only、trigger、delivery、失败告警）；**只动本 agent 的 automation**（同 declaration key 的别家 scribe 不碰）；**保存的 run message 与当前版本不同就永不自动替换**（页面分不清是谁改的），只在仍含被替换措辞时提示 **Replace with new…** 并列出会变的行。→ 判据：**改定时 agent 的配置，要由一个有权限的 turn 去重新声明**；绕开它等于换了个没权限的作者。**提升层**：工作流/可复用 Skill。
- **（r957C-3）"跑完没干活"必须是独立状态，不能并进失败**：状态机 Available / Starting / On / **Needs attention** / Disabled / Failing / Done / Conversation not found；持续型状态**从 automation 派生**（是否存在且指向该会话、是否 enabled、上次运行结果），**automation 判断不了的部分**（一次性 scribe 是 Done 还是 Failing、setup 是否成功、某轮是否 needs attention）**由每轮回复末尾的 plain status line 补**（`on`/`done`/`failed`/`needs attention`），页面把最后一次运行那一句当结果展示；**setup/repair/update 的答复不算运行结果**。`needs attention` 的定义是"**跑完了、但没做它该做的事，且没有运行之外的因素挡住它**"（例：Granola 有会议仍待处理、一条也没摄入、又没有外部阻塞）。→ 判据：**"失败 / 没事可做 / 被外部挡住"三态分开**，否则修错对象（该等上游的当成坏了）。**提升层**：工作流/工具。
- **（r957C-4）"已提交/已接受"不是"正在跑"，启停删各有并发语义**：Run now 只是**请求**一次运行，**可能要等调度容量**，**acceptance 不是 running-state 报告**；已有运行在跑时**不会再起一个**；运行中 **Stop and disable 同时请求取消**；**Enable 只排未来，不恢复被取消的运行**，Run now 仍是显式覆盖；Remove automation 请求取消活动运行但**保留会话**。**Disable/Enable/Remove 在 automation 自页面读取后被改过时会被拒绝**（页面显示错误，重开即看当前状态）。→ 判据：**"已提交"与"正在跑"必须分两栏报**；把排队说成执行是乐观 UI 的经典谎。**提升层**：工具/工作流。
- **（r957C-5）读不到就省略，不估算、不填 0**：Scribes 页可见时**约每 30 秒重读一次**状态（setup 结果或运行完成可能要等这么久才出现）；会话计数与 `MEMORY.md` 大小来自 Gateway 读，**Gateway 给不出的计数直接省略而不是估算**；状态行**只从会话最后 100 条消息读**，持续型则从**最近一次运行 transcript 的最后 20 条**；运行开始之后才到的 setup/repair/update 答复**能决定状态，但展示的结果仍是那次运行的**；持续型的会话**按 session key 找**（重命名安全），**无 automation 的 scribe 按 `Scribe · <name>` 名字找**（重命名会导致下次新建一个）。另有页面级卫生：**刷新跨到另一个 store 时要清空旧 store 的结果，而不是挂在新标签下继续显示**。→ 判据：**"看不到"要显示为缺失**；补 0 与估算都是伪造数据。**提升层**：可复用 Skill/工具。
- **（r957C-6）"谁用了哪条记录"只能由宿主写，而且这不是安全审计日志**：会话活动面板列本轮 agent **找到/读取/修改**的记录；**provenance 只来自宿主工具上下文（agent、session key、session incarnation、tool-call ID），工具输入无法设置它**；**每次发布在同一事务里为每个受影响记录写一条 write 事件，重试不产生重复**；读取、精确查找、搜索、列表、连接查询按 **best-effort** 记返回身份，**搜索与列表记为 Found/Listed，不算完整读取**；**日志失败从不让读取失败**。明确不记：**操作员检查、provider 投影、证据下载、修订历史读取**——**所以它不是安全审计日志**；事件存在 store 的 `state.sqlite`，**无法从 Markdown 或 Git 重建**，**无历史回填、无保留期清理**；卡片预览显示**当前内容**，不是事件时刻的修订；按 agent+session key+incarnation 过滤，**会话重置不会混淆活动**。→ 判据：**自报 provenance 等于自证**；要问责就得由宿主在事务里落事件，并说清哪些动作不在账上。**提升层**：工具/可复用 Skill。

## r959A · 知识检索契约六条：逐词 AND 的 FTS5 没有语义与词干 · 规范等价只在 all/any 模式成立、phrase 会漏 · 旧措辞仍能命中被取代件并映射现行 · 索引是可重建投影且没有后台 worker · 摘录与引用哈希各自有硬边界 · 失败重试用"同载荷同 ID"，冲突三份并存并挡住读（来源：OpenClaw 官方《Knowledge retrieval and dates》`docs.openclaw.ai/plugins/knowledge/retrieval.md` 12,479 B / `d5e0c8690078`、《Knowledge corrections and merges》`/plugins/knowledge/corrections.md` 7,950 B / `f6d819ce2f76`，2026-11-19 实拉）

- **（r959A-1）关键词检索是"每个词都必须命中"的 FTS5，没有语义、没有词干、没有前缀、也不做中文分词**：`knowledge_grep({query})` 在 title/aliases/body 上跑 **FTS5/BM25**，默认**每个 word token 都必须匹配**（AND）；`mode:"any"` 才是任一 token 命中，`mode:"phrase"` 要求 token **顺序相邻且落在同一字段**。查询**接受 1–64 个 word token、总长 ≤500 字符**；标点只作分词符，**`OR`/`NOT`/列语法/引号都不会被当作 FTS 语法执行**；匹配大小写不敏感。关键限制：**没有 embedding、没有 remote 检索服务、没有 query expansion、没有答案合成、也没有 regex**；**没有词干化、没有前缀搜索、没有按语言的分词**——所以**未分词的中文子串可能根本匹配不上**。另外 `knowledge_records` 才是穷举清单，**"排序检索"永远不能证明清单完整**。→ 判据：**"搜过没有"只说明这个词形没命中**；把关键词检索当语义召回用，会稳定漏掉改写过的说法。**提升层**：工具/可复用 Skill。
- **（r959A-2）Unicode 规范等价只在 all/any 模式补齐，phrase 模式只认一种拼法**：组合式（NFC）与分解式（NFD）拼写**检索同一批记录**——在 `all`/`any` 模式下，**每个词会同时匹配原拼写与两种规范形式**，所以半规范化的 token 仍能逐字命中。但 **phrase 模式匹配的是整条短语、每个替选只拼一种形式**——一条记录若在不同词之间混用 NFC/NFD，**统一拼法的短语查询会漏掉它**（希腊语 `άλφα` 这类例子最典型）。另两条边界：**精确查找接受 ≤200 字符**；**ID 大小写敏感，名称与别名做 NFKC + 小写 + 去首尾空白 + 折叠空白，但永不做模糊匹配**；`ambiguous` 是**在全部匹配上算出来的**，不是看返回的那一条。→ 判据：**"明明存在却搜不到"先查拼写规范化与查询模式**；phrase 是精确性最高的模式，也最容易假阴性。**提升层**：工具/可复用 Skill。
- **（r959A-3）旧措辞仍能命中被取代的记录，并顺着链返回现行答案**：`active` 检索**也会匹配它隐藏的 superseded 记录，然后返回其当前替换件**，所以用早期版本的说法搜索也能找到现行结论。链路规则：每个命中沿 `superseded_by` **穿过合格记录直到 active**；**链上遇到缺失/撤回/不合格/被滤掉的记录就返回空**。`kind`/`type`/`tag`/日期过滤器**作用于返回的现行记录，而不是当初命中的旧记录**；旧记录只在"其现行记录通过过滤"时参与排序。**替换件排在所有直接命中之后**，按旧记录的 BM25 分与 ID 排；**既是直接命中、又由更好排名的旧记录到达的记录只出现一次**。`via` 用 ID + revision 标出"是哪条旧记录命中的"；这类命中在完整结果里带 **`matches:["superseded"]`、`score:null`**——所以**带 `minScore` 的语义检索会把它们排除**；`total`/`offset`/`nextOffset` **把直接命中与替换命中合起来计数**。→ 判据：**"现行版本搜不到旧说法"要靠这条链兜住**；但**用 `minScore` 做过滤时要知道自己在丢掉这类命中**。**提升层**：工具/工作流。
- **（r959A-4）搜索索引是可重建投影、没有后台索引 worker，`indexed:false` 是"待下次搜索"而不是保存失败**：**Markdown 是权威源**。每次搜索先跑 scope 内扫描与校验，再对齐 `state.sqlite` 里 per-scope 的 FTS5 投影（一张给被检索记录、一张给"替换链能到达现行记录"的 superseded 记录）；**只有内容哈希变了的记录才重索引**；这些表**不与 memory-core 或其他插件共享**；持久索引的对齐**在过滤检索建立连接级临时 FTS 语料并排序之前提交**。读全新索引**不占用数据库 writer**；变过的记录**必须先完成索引更新才返回结果**。四条读法：完整发布 receipt 的 **`indexed:false` 表示索引待下次搜索，不是保存失败**；**`index.state:"ready"` 且 `lag:false` 才表示投影与本查询快照一致**；**跨页翻页要比较 `snapshot`，变了就从头开始**（改 superseded 记录也会改 snapshot）；**`index.state:"unavailable"` 且 `total:null` 是检索失败，应重试**，而**精确查找与 `knowledge_records` 不依赖 FTS5**。另有硬规矩：**不要用删 `state.sqlite` 的方式重建搜索**——它还存 store 身份、receipts、历史、Git checkpoint、会话活动，以及**撤回与取代守卫（`keyword_withdrawals_v1` / `lifecycle_guards_v1`）**，后者**无法从 Markdown 或 Git 重建**。→ 判据：**把"索引"当缓存，把 `state.sqlite` 当权威状态**；两者混为一谈就会"为了修搜索把守卫删了"。**提升层**：工具/工作流。
- **（r959A-5）摘录与引用是两套硬边界：480 字符摘录、>64KiB 只给开头、引用哈希锁版本**：摘要**最多 480 个 UTF-16 字符**，带**零基 start/end 偏移**；正文摘录还带**1-based 的 Markdown 行号范围（计入 frontmatter 行）**；**最多附 3 个已核验的证据定位器**，更多要走 `knowledge_record`（`evidenceTruncated` 指示）。**正文超过 64 KiB 时，摘录只是开头片段，不是命中位置**（`snippet.matchLocated:false`）。**引用哈希标识的是被搜索的那一版**——所以**后续再读之前要先比对哈希**，否则会把新版本当成当时看到的内容。→ 判据：**"摘录里有"不等于"命中在那里"**；**把摘录当全文引用是知识治理里最常见的伪证**。**提升层**：工具/可复用 Skill。
- **（r959A-6）失败重试要"同 ID 同载荷"，冲突要三份并存并挡住读**：响应丢失后**用完全相同的 request 与 payload 重试**，或用 `knowledge_resume` 续跑已接受的请求；**同一个 ID 下换了 payload 会被拒绝**。**冲突处理保留 proposed、original 与 displaced 三份材料，并在复核前挡住读**；**`resume` 永不覆盖冲突编辑**。撤销/取代的**持久守卫**记录在 `state.sqlite`，按 store 与 partition 存；**被恢复的或过期的 active Markdown 无法清除它们**，且**withdrawal 优先于 supersession**；**只有已发布的 `knowledge_supersede` undo 才解除它恢复的那些 claim 的取代守卫**。→ 判据：**幂等键必须覆盖"内容"而不只是"请求"**——只按 requestId 去重，会让改过的载荷静默覆盖原请求。**提升层**：工具/工作流。

## r960B · 知识记录与本体六条：身份只认 id · claim 三轴分类 · 时间字段不推断时区 · recall 块是唯一注入文本 · 本体 extends 按名解析且无回退 · 页面原地重写、Timeline 派生（来源：OpenClaw 官方《Knowledge records and ontology》`docs.openclaw.ai/plugins/knowledge/records-and-ontology` 12,241 B / `b8f54c91271e`，2026-11-19 实拉）

- **（r960B-1）记录身份只来自 `id`，重复 ID 的精确查找返回空而不是挑一个**：每个 page/claim/relationship 是一个 UTF-8 Markdown 文件，开头是闭合的 YAML 1.2 frontmatter，必备 `format: knowledge-record-v1`、**不透明 `id`**、**正整数 `revision`**、`kind: page|claim|relationship`、标题、`recorded_at`/`updated_at` UTC 时间、store 拥有的 `scope`、`lifecycle: active|superseded|withdrawn|merged`（**没有 candidate/approval 状态**），可选 `aliases`/`tags`/稳定 ID `dependencies`。原文明确：**身份来自 `id`，绝不来自文件名、标题或别名**；**未知 frontmatter 在读与页面保存中都要保留**；**重复 ID 仍会列出，但精确查找对它们返回空记录**；无效 envelope 或 YAML **留在盘上并进诊断**；带无效本体数据或引用的 typed record **仍可检视并标 invalid**。→ 判据：**"找不到"要区分"不存在"与"有歧义"**；重复 ID 静默挑一个是最坏的兼容策略。**提升层**：工具/可复用 Skill。
- **（r960B-2）claim 用三根轴分类：说什么、怎么来的、谁说的**：`claim_kind` 取 `fact`/`preference`/`decision`/`commitment`/`event`/`belief`；`assertion_origin` 取 `source`/`user_belief`/`agent_inference`；再加 `attribution`、**非空 evidence**、body 为 claim 文本；可选 `entities` 引用 page ID。**未解决的说话人只留在 `attribution` 文本里，绝不编 entity ID。**→ 判据：**"模型推断"必须与"来源陈述"分开存**，否则下游无法按可信度过滤；attribution 留文本、entities 只放已解析 ID，是把"不确定"显式化的最小代价。**提升层**：模型/可复用 Skill。
- **（r960B-3）时间字段分两族：occurred/due 不推断时区，valid/expires 只用 UTC，且未知要省略而非空串**：`occurred_at`（claim 来源事件或陈述的时间）、`owner`/`due_at`（仅 commitment；**`due_at` 从不排期工作**）、`valid_from`/`valid_until`（**UTC 半开区间：含起点不含终点**）、`expires_at`（此刻之后该断言离开 active 结果）。occurred/due 接受**真实 `YYYY-MM-DD` 或带秒且显式 `Z`/数字偏移的时间戳**——**不推断午夜、不推断时区**；validity/expiry 只接受 UTC 时间戳；**未知值必须省略，不能写空字符串**。语义差别：**过期、未生效、已结束的断言离开 active 查找/搜索/连接；而 occurred 与 due 不影响资格**。→ 判据：**"哪天"和"是否仍然有效"是两套判定**；把 due 当有效期，会把还没到期的承诺当天就过滤掉。**提升层**：工具/模型。
- **（r960B-4）自动召回块里只有 `summary` 可以被注入，块不合法就永不注入**：active 记录可带服务写入的 `recall`：`summary` **1–500 字符，是自动召回唯一可注入的文本**；`triggers` **最多 20 条、每条 1–100 字符、不含换行/分号/竖线**；`importance` **1–10**；`projects` **最多 20 个 host project key、不含换行或尖括号**；`approved_by`/`approved_at` 记录批准。**无效块产生 `invalid-recall` 诊断，且永远不会被注入。**→ 判据：**注入面要收敛到一个字段**；让 triggers 或整块 YAML 进 prompt，等于把知识库变成提示注入的常设入口。**提升层**：工具/工作流。
- **（r960B-5）本体扩展按 manifest 名解析、只有一个活跃文件、无网络导入也无 last-known-good 回退**：默认用 `knowledge-default@1.0.0`；要扩展就在 `private/ontology.yaml` 写 `format: knowledge-ontology-v1`、`name`、`version`、`extends`、`definitions`（每项含 `kind: page|relationship`、`directory`、`fields`、关系还有 `from_types`/`to_types`）。**`extends` 按 manifest 名解析，不按路径或 URL**；**活跃 manifest 永远是 `ontology.yaml`，其它 manifest 不会自动激活**；**格式错、缺依赖、重名、环、链长超过 8 个 manifest 都阻止激活**；**没有网络导入，也没有 last-known-good 回退**。组合优先级：**child → borrowed → 最近 parent → …**，**一个 manifest 只允许一个父**。→ 判据：**本体是启动期硬校验，不是尽力而为的提示**；给它加"失败就用旧版"的宽容，会让 schema 与实际记录长期漂移。**提升层**：工具/工作流。
- **（r960B-6）页面是"当前解释"，靠原地重写维持；Timeline 由来源笔记派生，不由 agent 写**：所有写 subject page 的路径（ingestion、meetings、capture、entity updates、corrections）都要：**按类型（project/person/company/concept）走对应 section**、**把每个事实路由到最具体的现有页面**、**原地重写 State 而不是追加带日期或按来源的段落**、**不写 Timeline 条目**、**保留每一条引用**、**除新事实外不动已经是最新的页面**。实体 Timeline **由这些 source notes 与来源的 claims 派生**；页面没有 Timeline section，agent 编辑页面时要**撤掉以前写下的 Timeline**。→ 判据：**"追加一段"是知识库腐化的主因**——按来源追加会让同一事实出现 N 个版本，而派生视图能保证只增事实不增副本。**提升层**：工作流/可复用 Skill。

## r961A2 · 知识库本地 Git 历史五条：精确根、绝不采纳外层仓库 · 发布与提交解耦（outbox 非第二份库） · Git 失败决不回滚发布 · 提交范围与 committer 纪律 · 故障留 pending、一个 vault 只跑一个 Gateway（来源：OpenClaw 官方《Knowledge local history》`docs.openclaw.ai/plugins/knowledge/local-history` 4,320 B / `9427381092f7`，2026-11-19 实拉）

- **（r961A2-1）内嵌历史库只认"恰好这个根"，绝不向上采纳外层仓库**：只要装了 `git` 且 `writesEnabled` 为真就会启用，**没有单独的 opt-in**；**第一个内容检查点在 `<vault>/.git` 缺失时初始化它，或复用恰好位于该根的已有仓库**——**外层仓库永不采纳**。这个库**没有 remote、没有 fetch/pull/push、没有 GitHub 集成，也不需要凭据或网络**。→ 判据：内嵌版本库要做**根匹配而非向上搜索**；"顺手用上层仓库"会让两个不同范围的提交混进一条历史。**提升层**：工具/可复用 Skill。
- **（r961A2-2）发布与提交解耦：先记 intent、再在写锁外装文件、最后把变更排进 outbox 批次提交，Markdown 始终是权威**：① 发布先**校验文件并在一个短 SQLite 事务里记下意图**，然后在 **SQLite 写锁之外**安装并同步记录与保留证据——**已接受的意图全程可恢复**，附件同样保留已提交块直到文件落盘持久；② **确认发布的事务把"精确的变更字节"排进 `state.sqlite`**，排队前**重查当前请求与 vault 检查点**，文件安装后的重试**只结算一次**；③ **提交在这批之外执行（不在 SQLite 写事务里）**，再用一个短事务把 commit 与 receipt 一起记下；**队列保序，中断后的重试复用那个检查点 commit**。原文定性：**这是 outbox，不是第二份知识库——Markdown 仍具权威性**；因为排的是精确快照，**Git 故障之后继续编辑也不会丢掉中间版本**。→ 判据：**"写库"与"写版本库"必须分两段且中间有队列**；把 commit 塞进同一次写事务，会让慢 Git 拖住所有写入。**提升层**：工作流/工具。
- **（r961A2-3）Git 失败绝不回滚发布、也不把它变成冲突；状态三态 + 显式重试，但没有后台重试定时器**：**失败的 Git 步骤既不回滚发布，也不把发布转成冲突**；receipt 的 `git.state` 只有 **`committed`（带 `git.commit`）/`pending`/`unavailable`** 三态，Knowledge 页的 Activity & issues 展示并给重试控件；`knowledge_resume` **重试某次发布的检查点**，普通授权扫描**重试等待中的批次**；**如果之后才装上 Git，排队的版本会按序补提交**；**没有后台重试定时器**。→ 判据：**辅助系统失败要降级为"待办"而不是"主流程失败"**；把 Git 故障当发布失败，会把可用的内容挡在门外。**提升层**：工作流/可复用 Skill。
- **（r961A2-4）提交范围与身份纪律：一次发布一个 commit、只含本批、不扫无关改动、不 checkout/reset**：每次成功发布产生**一个 commit，恰好包含它的记录与证据**；**分区首扫**提交该分区 Markdown 与 YAML 的基线；**后续扫描把观察到的外部改动、重命名、删除合成一个检查点**（**两次扫描之间的编辑无法重建**）；**非媒体原件小于 100 MiB 以精确 blob 提交**，更大原件与媒体**不进自动快照**；**无关的工作树改动与已暂存内容不会被扫进发布提交**；Knowledge **从不 checkout、reset 或覆盖工作文件**，更新工作索引时**复用已提交的精确 blob（含中断重试）**。committer 固定为 Knowledge 服务、**actor 只标 `agent`/`operator`/外部观察**——这是**粗粒度来源标记，不是认证身份**；**不用 hooks、clean/smudge 过滤器、签名或网络命令，也不改用户与全局 Git 配置**。→ 判据：**自动提交必须是"精确快照"而非 `git add -A`**；顺手扫进别人的改动，是最难追的一类污染。**提升层**：可复用 Skill/工作流。
- **（r961A2-5）故障一律留 `pending`，陈旧锁绝不自动清；本地 Git 是内容历史不是备份，一个 vault 只跑一个 Gateway**：**权限、锁、detached HEAD、链接式 worktree 的 `.git` 文件、畸形仓库、进行中的 merge**——统统留下**可见的 pending 检查点**，修好仓库再重试；**陈旧的锁永不自动删除**；**先手工完成 merge/rebase 再让自动历史继续**；**一个 vault 只允许跑一个 Gateway**。边界：**本地 Git 是内容历史不是完整备份**，registry、`state.sqlite` 与 vault **必须一起保留**；**删掉或替换 `.git` 不是恢复流程**；该库**覆盖整个 vault（含每个会话分区）**，**插件访问检查不过滤它**，所以**不要把 `.git` 当成按范围可共享的东西**。另有明确不入提交的三类：`vault.json`、`.knowledge-history/` 下的恢复文件、SQLite。→ 判据：**"版本库"和"备份"要分开承诺**；把 `.git` 当备份，删库即全丢。**提升层**：工作流。

## r961B · 知识工具契约六条：可选字段表达状态 · 写栅栏用 16 位前缀 · maxChars 只压文本不压身份 · 分块要带一致性令牌 · 页面预算只挡"变大" · remember 用 requestId 幂等（来源：OpenClaw 官方《Knowledge agent tools》`docs.openclaw.ai/plugins/knowledge/tools` 25,115 B / `51fc15eb0035`，2026-11-19 实拉）

- **（r961B-1）响应形状用"可选字段在不在"表达状态，不要另造状态字符串**：**没有 `full` 模式**——工具的输入只决定"读哪些数据"，不决定"每条记录显示多少"；**列表行**（connections/records/search/lookup/timeline）固定带 `id`、`revision` 与**内容 hash 的前 16 个字符**，page 加 title+type，claim 加 kind、**一个日期（有发生时间用发生时间，否则用记录时间）**、去 HTML 注释的文本（**超 4,000 字符标 `truncated: true`**）、关联页标题与来源页，relationship 加 `from`/`to`；**`lifecycle` 与 `assertionOrigin` 只在不是 `active`/`source` 时出现**。**单记录**返回完整 hash、正文或 claim 文本、aliases/tags/dependencies、非空域字段与关联页。**写 receipt** 返回 `id`、新 `revision`、完整 `hash` 与下一次写要用的 `ontologyFingerprint`；**`state`/`message` 只在 receipt 不是 `published` 时出现**，`items`/`impact`/页面 `budget` 只在存在时出现；**`nextOffset` 只在还有下一页时出现，`snapshot` 只在分页时出现**，coverage 只在不完整时出现。→ 判据：**字段缺席就是状态**——客户端按"有没有这个键"分支，不要给缺省值编一个语义。**提升层**：工具/可复用 Skill。
- **（r961B-2）写栅栏 `expectedHash` 接受完整 hash 或至少 16 位小写前缀，但 `revision` 仍必须对得上**：每个写栅栏都接受**完整 hash 或 ≥16 字符的小写前缀**，所以**列表行那个短 hash 可以直接拿来当写栅栏**；**更短的前缀被拒**；**revision 依旧要匹配**。原文对强度给了明确边界：这个栅栏防的是**同一 ID 记录被并发或外部编辑**，**不防伪造内容**，所以**64 位内容 hash 已经够用**。→ 判据：**乐观锁要写清"防什么、不防什么"**；把短 hash 当完整性校验，会把"防并发"误当"防篡改"。**提升层**：工具/可复用 Skill。
- **（r961B-3）`maxChars` 只压缩文本，永不裁身份与元数据；跨块必须比对 hash**：`offset`/`maxChars`（默认 **12,000**）**只按缩短文本的方式约束整个响应，身份与元数据永不截断**；续读要带着 `offset` 跟 `nextOffset`；**跨块要比较 hash，hash 变了就重读**；**绝不用不完整的 body 去替换整页**；证据预览因放不下而被省略的部分会**在 `omitted` 里点名**；页面 body 默认读窗口之外的 **48,000 字符**是单次 body/替换上限，整条记录可到 **5,000,000 UTF-8 字节**。→ 判据：**分块读取必须带一致性令牌**（hash）；没有它，第 3 块可能来自另一个版本，拼出来的正文看着完整其实是缝合怪。**提升层**：工具/工作流。
- **（r961B-4）文本偏移是 UTF-16 code unit，落在代理对内部的偏移直接拒绝；编辑不模糊匹配也不 rebase**：`knowledge_edit_body` 的 `start` **含**、`end` **不含**，坐标是**全文 body（不含 frontmatter）的 UTF-16 偏移**；**等偏移即插入，空替换即删除**；**没有模糊匹配也没有 rebase**。源文本 `maxChars` 取 **256–65,536**，**偏移按 UTF-16 计数**，**允许在代理对前一个单位停下并返回 `nextOffset`**，**落在代理对内部的偏移会被拒绝**。→ 判据：**凡是偏移量 API 都要声明单位**；按"字符数/字节数"估算 UTF-16 偏移，遇到 emoji 就错位一位。**提升层**：工具。
- **（r961B-5）页面预算按"读成本"算且只在"变大"时拦：变小或不变永远放行，claim 永不受限**：页面正文按读成本限额——**hub 12,000 字符（即一次默认读），其它页 24,000（两次默认读）**；**degree 只算当前页面的 wikilink/Markdown 链接**（指向或被指向），**typed relationship 与 claim 不算**——"hub 是正文绕行的那一页，不是事实多的那页"。判据三条：**① 让 body 比原来更大且超预算的写入被拒，什么都不保存、连 receipt 都不留；② 不变大或变小的写入永远成功，已超预算的页也能被清理与修正，绝不增长、无需迁移；③ claim/relationship/`knowledge_remember`/修正/批注/撤回/取消合并/recall 批准/证据对账永不受限——它们都不增长页面正文。页面写不进时，事实总能存成 claim。** 磁盘上直接改的 Markdown **只被观察不被拦截**，下一次工具写才按此规则。拒绝是正常结果：`state: "rejected"`，`id/path/revision/hash` 描述**未变的目标**，`message` 说要怎么做，`budget.pages` 列出每个会超的页（`currentChars`/`attemptedChars`/`budgetChars`/`hub`/最多六个最大 section 及候选去向）。→ 判据：**预算必须给出退路**，只报错不给出路，用户会绕开系统直接在盘上改。**提升层**：工作流/可复用 Skill。
- **（r961B-6）`knowledge_remember` 用 requestId 幂等，重复判定精确到"日期精度与偏移"**：一次调用带短 `attribution`、支撑对话 `excerpt`（**最多 16 KiB**）与 **1–20 个 items**；每项有 `text`、`kind`、可选 `subject`/`about`、`origin`（`source` 默认或 `user_belief`）、可选日期；**agent inference 被拒**。**中断后重试要用同一个 requestId 与完全相同的输入**；若升级后相同重试报 payload 不匹配，**看它的 mutation receipt 并用 `knowledge_resume` 续原 ID**，**不要新建替换请求**。重复判定要求**归一化文本、kind、已链主体、assertion origin、occurrence/due/validity 日期与承诺 owner 全部一致**才返回 `duplicate` 与既有 ID；**日期保留原有精度与显式偏移——「某天」与「那天的某个时刻」不算同一条**，日期或来源不同就是两条独立 claim。subject 解析：按精确 ID/标题/别名查活跃页并跟合并重定向，**唯一命中才链，歧义或缺失就存成未链接并报 `ambiguous`/`missing`**；`infer_subject: false` 可单项关闭推断。→ 判据：**幂等键要覆盖"输入语义"而不只是请求 ID**；只按 ID 去重，会让同一句话在重试路径里写两遍。**提升层**：工具/工作流。

## r962B · 检索契约六条：能力边界要写死 · 精确 lookup 不模糊 · 旧版跟随替换 · 引用 hash 随时间 · 索引协调与快照 · 投影可重建而 state 不可删（来源：OpenClaw 官方《Knowledge retrieval and dates》`docs.openclaw.ai/plugins/knowledge/retrieval` 12,479 B / `d5e0c8690078`，2026-11-19 实拉）

- **（r962B-1）把"不支持什么"写进查询契约：1–64 token、500 字符、无正则/无前缀/无词干/无分词**：`knowledge_grep({query})` 是 **FTS5/BM25 over title、aliases、body**，默认**每个词 token 都必须命中**；`mode: "any"` 允许任一词命中，`mode: "phrase"` 要求**词 token 按序且在同一字段内相邻**。硬边界：查询**接受 1–64 个词 token、总长 500 字符内**；**标点分 token**；**`OR`、`NOT`、列语法与引号都不当 FTS 语法执行**；匹配大小写不敏感；**分解式变音符号在任何文字系统都折叠**（分解 `άλφα` 与无音 `αλφα` 同等），**拉丁字母的预组合变音折叠到基字母**（`cafe` 命中 `café`，`c` 命中 `č`），但**无音查询到不了其它文字系统的组合变音词**；**没有词干化、没有前缀搜索、没有语言分词**——**未分词的 CJK 子串可能匹配不到**。→ 判据：**检索契约的一半是"不支持清单"**；不写清就会收到"为什么搜不到"的误报，进而把失败归因到数据。**提升层**：工具/可复用 Skill。
- **（r962B-2）精确 lookup 只做精确：ID 区分大小写、名称别名只归一化不模糊、歧义按全部匹配算**：`knowledge_lookup({query})` 接受**精确 ID、完整标题或别名**，返回 **`found` / `ambiguous` / `missing`** 三态；**最多 200 字符**；**ID 区分大小写**；**名称与别名归一化（NFKC、小写、去首尾空白、折叠空白）但绝不模糊匹配**；**歧义是在所有匹配上算出来的，不是从某一条返回命中推断的**。→ 判据：**"看起来像"不算命中**；把歧义当一个返回结果，会把"两个都叫这个名字"误判成"就是它"。**提升层**：工具。
- **（r962B-3）旧版要"跟随替换"而不是隐藏：过滤作用于当前记录、替代排在直接命中之后、链断则返回空**：一次 **`active` 搜索也会匹配它隐藏的 superseded 记录，并返回它们的当前替代**，所以**按旧措辞写的查询仍能找到当前答案**。细则：每个命中**沿 `superseded_by` 穿过合格的旧记录走到一条 active 记录**；**链一旦走到缺失/已撤回/不合格/被过滤掉的记录，就什么都不返回**；**`kind`、`type`、`tag` 与日期过滤作用于"返回的当前记录"，不是匹配到的那条旧记录**；**替代结果排在所有直接命中之后，按旧记录的 BM25 再按 ID**；**已作为直接命中出现、或从更好排名的旧记录到达过的记录只出现一次**。返回字段：**`via` 用 id+revision 标出是哪条旧记录匹配的**；完整命中还带 **`matches: ["superseded"]`、`score: null`**（所以带 `minScore` 的记忆搜索会把它们排除）、**开头摘录（`snippet.matchLocated: false`）**、当前记录的引用、以及旧记录的标题/路径/hash；**`total`/`offset`/`nextOffset` 把直接命中与替代命中合计**；**`lifecycle: "superseded"` 或 `"all"` 直接返回旧记录、不跟随替换**。→ 判据：**版本化检索要区分"命中旧版"与"结果指向新版"**；两者混为一谈，引用就会指到错版本。**提升层**：工具/可复用 Skill。
- **（r962B-4）引用与分数只在同一快照内成立：snippet 带偏移、hash 指被搜版本、BM25 只在同 query/filter/语料内可比**：完整命中带摘要、lifecycle、命中字段、归因与断言来源，以及**稳定 ID、路径、revision 与被观察 Markdown 的 SHA-256**。细节：**snippet 最多 480 个 UTF-16 字符，带零基 start/end 偏移**；**正文 snippet 还带一基的 Markdown 行号范围（把 frontmatter 行数算进去）**；**最多 3 个已验证证据定位**，更多要 `evidenceTruncated` 指向 `knowledge_record`；**正文超 64 KiB 时 snippet 只是开头摘录而不是命中位置**；**引用里的 hash 标识被搜索的那个 revision，后续读取前要先比 hash**。排序：**BM25 权重 title 8、aliases 6、body 1**；**分数为正，且只在同一 query、同一 filter set、同一 corpus snapshot 内可比**；**scope 与 filters 在语料统计之前应用**，所以别的 scope 影响不到本 scope 的排名、计数与 snippet。→ 判据：**"分数 0.8 高于 0.7"这种跨查询比较是无效的**；把 BM25 当绝对质量分，是检索评估里最常见的误读。**提升层**：工具/模型。
- **（r962B-5）索引是"按 hash 增量协调"的投影，没有后台 worker；`unavailable` 是失败不是零结果**：**Markdown 权威**；每次搜索先做**作用域扫描与校验**，再对 store 的 `state.sqlite` 里**按作用域分的 FTS5 投影**做协调（一份给被搜记录、一份给"替换链能到当前记录"的旧记录）；**只有内容 hash 变了的记录才重索引**；**这些表不与 `memory-core` 或其它插件共享**；持久索引协调**先提交，再建连接级临时 FTS 语料并排名**；**全新索引的读取不占数据库写者**，但**改动过的记录必须先更新索引才能返回结果**；**没有后台索引 worker**。状态语义：**完整发布 receipt 的 `indexed: false` 表示索引待下次搜索，不是保存失败**；**`index.state: "ready"` 且 `lag: false` 表示投影与该查询快照一致**，**跨页要比较 `snapshot`，变了就重来（改旧记录也会变）**；**`index.state: "unavailable"` 且 `total: null` 是检索失败，要重试**（精确 lookup 与 `knowledge_records` 不依赖 FTS5）；**权限、身份、发布冲突、扫描上限失败会直接拒绝操作，而不是返回空或部分结果**；**校验问题设 `coverage.complete: false`**。→ 判据：**"零结果"与"检索失败"必须分开**；把 unavailable 当没搜到，会让用户以为知识不存在。**提升层**：工具/工作流。
- **（r962B-6）投影可重建，但别用"删 state.sqlite"来重建：它还存身份、receipt、历史与 Git 检查点**：可重建的是 **`keyword_fts_v1_*`、`keyword_rows_v1_*`、`keyword_history_fts_v1_*`、`keyword_history_rows_v1_*`、`keyword_state_v1` 与时间表**——**缺表或指纹变化会在下次查询时重建**；**但不要为了重建搜索去 drop `state.sqlite`**：它还存 **store 身份、receipts、history、Git checkpoints、会话活动，以及撤回与取代的保护状态**。→ 判据：**"缓存"与"账本"不能同库同删**；一份文件里混着可再生与不可再生的数据，清理脚本迟早会删错。**提升层**：工具/工作流。

## r969B2 · 技能库治理六条：Custodian 只对一个 agent 可见 · 五段操作契约 · lint 退出码 1 是发现有异 · 安装信任态分三档 · 清单以选中 Gateway 为准 · 默认目标目录按三级回退解析（来源：OpenClaw 官方《Custodian skills》5,298 B / `4890c4bcb5d1` +《Skills CLI》26,130 B / `064d77399ebb`，2026-11-19 实拉）

- **（r969B2-1）Custodian 技能只对 `systemAgent.agentId` 解析出的那一个 agent 可见，多 agent 且无 system agent 时谁都不给**：**Custodian 技能是随包发布的、按发布版本化的运维剧本，位于包内 `custodian-skills/`；它们加载在 bundled 优先级层，但只对 `agents.defaults.systemAgent.agentId` 解析出的 agent 可见**；**该设置缺失时，回退到保留的 legacy 默认 owner、唯一配置的 agent，或在没有显式 agent 名单时回退到 legacy `main`**；**若配置了多个 agent 却没有 system agent、也没有保留的 legacy owner，则没有任何 agent 获得该库；对其他每个 agent，Custodian 技能不出现在发现、快照、斜杠命令目录、沙箱同步与面向模型的技能提示里**；普通技能控制仍生效：**`skills.entries.<name>.enabled: false` 可单独禁用，agent 技能白名单可再收窄最终集合**。→ 判据：**"随包发布"不等于"所有 agent 可用"**；运维剧本按角色分发，是权限而非便利。**提升层**：可复用 Skill/工作流。
- **（r969B2-2）五段操作契约：Gather → Mutate → Repair → Prove → Report；没有 Prove 结果不许声称成功**：每个随包 Custodian 技能按此顺序用同样五段：**① Gather 读取脱敏后的当前配置并检查实时状态 ② Mutate 使用经验证的非交互式写入，绝不直接改文件——这些写入是受信 shell 里的 `openclaw config set`/`openclaw config patch`，或在策略允许时用会话内 Custodian 工具动作 ③ Repair 用 `openclaw doctor --lint` 诊断，只有明确批准过的修复才用 `openclaw doctor --fix --non-interactive`；只读的 `diagnose-gateway` 技能建议该步骤但绝不执行 ④ Prove 跑一个活的端到端结果 ⑤ Report 记录改了什么、观察到什么、还剩什么**；**五段剧本都必须把秘密值挡在提示、日志与文件之外，凭证用 SecretRefs 或凭证库；一个工作流在缺少 Prove 结果时绝不声称成功；活证不可得时报告确切的阻塞点**。→ 判据：**"改完了"与"证明生效了"是两段**；把 Mutate 的返回码当 Prove，是运维剧本最常见的假成功。**提升层**：工作流/可复用 Skill。
- **（r969B2-3）`doctor --lint` 退出码 1 是"有发现"不是"诊断命令失败"；普通 doctor 会写配置，不是只读替代**：**lint 退出码 `1` 意味着有发现，而不是诊断命令失败：读报告并继续其余检查**；**普通 `doctor`（含 `--non-interactive`）可能复制 legacy 配置并迁移状态，它不是只读替代品**；**只读诊断排除的是配置/服务修复与状态迁移，不包括顺带产生的日志或缓存记账**。→ 判据：**在只读场景里跑"看起来只读"的 doctor，会写出副作用**；要看清楚它带不带 `--lint`。**提升层**：工具/工作流。
- **（r969B2-4）安装信任态分三档：`skills-sh:` 解析到精确同步提交且标注"未被 ClawHub 扫描"，该状态跨更新与验证保留；git/本地安装先在 `SKILL.md` 可加载性上失败**：**`search`、`update`、`verify` 直接走 ClawHub；`install @owner/<name>` 安装原生 ClawHub 技能；`install skills-sh:<owner>/<repo>/<name>` 让 ClawHub 把外部条目解析到其精确同步的 GitHub 提交，OpenClaw 不从 skills.sh 下载；这些条目显示为 **Not scanned by ClawHub**，且该信任状态在更新与验证后仍保留；被认领或经 ClawHub 扫描的技能用 `@owner/<name>`**；**`install git:owner/repo[@ref]` 克隆未托管的 Git 技能，`install ./path` 复制本地技能目录；两者在 `SKILL.md` 不能按同一内容规则加载时都在复制前失败：frontmatter 必须有 description，且在 `skills.limits.maxSkillFileBytes` 以内；硬链接的源文件会作为新文件被复制，因此该链接不会导致检查失败**。→ 判据：**"装上了"要附带"谁扫过"**；把未扫描包当已审计包，是供应链上的静默降级。**提升层**：工具/可复用 Skill。
- **（r969B2-5）清单以选中 Gateway 的权威库存为准；配置了远端或显式 URL 就绝不回退客户端本地技能；只读命令可在配置损坏时工作**：**`list`/`info`/`check` 与裸 `openclaw skills` 请求选中 Gateway 的权威技能库存；配置的远端 Gateway 或显式 `OPENCLAW_GATEWAY_URL` 永不回退到客户端本地技能：缺 URL、连接失败与认证错误都保持可见；只有隐式选中的本地 Gateway 在不可用时才回退本地库存**；**只读浏览（`skills`、`skills list`、`skills check`、`skills info`）在与之无关的非法配置下仍可用，便于在修复配置时检查技能；这些命令不修复也不重写配置；安装与其他变更仍要求有效配置**。→ 判据：**"本机看得见"不是"目标环境有"**；清单来源必须可追溯到一个 Gateway。**提升层**：工具/工作流。
- **（r969B2-6）默认目标目录三级回退：`--agent` → 位于已配置 agent 工作区内的当前目录 → 默认 agent；`--global` 才写共享目录**：**默认情况下 `install`、`update`、`verify` 作用于活动工作区的 `skills/` 目录；带 `--global` 则作用于共享托管技能目录**；**基于工作区的命令按三级解析目标：`--agent <id>`，然后是"当前工作目录位于已配置 agent 工作区内"时用它，最后是默认 agent**；**搜索结果只给数值版本标签加 `v`，保留既有前缀与构建名，JSON 输出保留注册表原值**；**无法读取或畸形的已保存 ClawHub 登录配置会作为警告报告，请求可继续匿名**；**技能表把人可读输出里的水平制表符渲染为单空格以便对齐，JSON 输出则把描述与路径中的制表符和换行保留为转义字符；人类可读的 list/info/check 输出会中和终端控制序列**。→ 判据：**"装到哪了"必须能由命令自身回答**；靠默认值猜目录会在 workspace 与全局之间装错层。**提升层**：工具/工作流。

## r970A2 · Agent Skills 规范六条：名字五项硬约束 · description 1–1024 · 四个可选字段 · 三类可选目录 · 渐进披露三段预算 · 引用一层深与 `skills-ref` 校验（来源：agentskills.io 官方《Specification》249,776 B / `48af82c1b3fa`，2026-11-19 实拉）

- **（r970A2-1）`name` 五项硬约束：1–64 字符、仅小写字母数字与连字符、首尾不得为连字符、不得出现连续 `--`、必须与父目录同名**：**规范原文逐条列出：1–64 字符；只允许 unicode 小写字母数字（a-z、0-9）与连字符（-）；不得以连字符开头或结尾；不得含连续连字符 `--`；必须与父目录同名**；反例：`PDF-Processing`（大写）、`-pdf`（首字符）、`pdf--processing`（连续连字符）。**注意与宿主差异**：OpenClaw 允许把技能放进子目录归类、并以 frontmatter 命名，规范要求父目录同名——两者冲突时以"能否被校验器通过"为准，归类改用父目录同名 + 外层分组目录。→ 判据：**名字是机器的键，不是人的备注**；大小写与连续连字符都会让不同加载器解析成不同 ID。**提升层**：可复用 Skill/工具。
- **（r970A2-2）`description` 1–1024 字符，必须同时写"做什么 + 何时用"并含可识别关键词**：**必填、1–1024 字符、非空；应描述技能做什么以及何时使用；应包含帮助 agent 识别相关任务的具体关键词**；好例：`Extracts text and tables from PDF files, fills PDF forms, and merges multiple PDFs. Use when working with PDF documents or when the user mentions PDFs, forms, or document extraction.`；差例：`Helps with PDFs.`。**两级标准**：规范上限 1024，宿主发现面常建议一行 ≤160——写作时按 1024 上限保信息量，发布到窄发现面时再压到 160。→ 判据：**"何时用"是触发条件，"做什么"是能力边界**；缺任一半，检索就会漏触发或误触发。**提升层**：可复用 Skill。
- **（r970A2-3）四个可选字段各有硬规格：`license` 短名或随包文件、`compatibility` ≤500 且仅在确有环境要求时写、`metadata` 是 string→string 映射、`allowed-tools` 是空格分隔的预批准工具串（实验性）**：**`license`：许可名称或对随包许可文件的引用；`compatibility`：1–500 字符，只在技能有特定环境要求时写（目标产品、系统包、网络需求等），多数技能不需要；`metadata`：字符串键到字符串值的映射，客户端可存规范未定义的属性，建议键名足够独特避免冲突；`allowed-tools`：空格分隔的预批准工具串（如 `Bash(git:*) Bash(jq:*) Read`），实验性、各实现支持不一**。→ 判据：**可选字段不是"能写就写"**；`compatibility` 写成产品广告会误导安装判断，键名冲突会让元数据互相覆盖。**提升层**：可复用 Skill/治理。
- **（r970A2-4）目录约定三类：`scripts/` 自包含且错误可读、`references/` 单文件聚焦、`assets/` 放模板与静态资源；均可按需加载**：**技能目录至少含 `SKILL.md`，其余文件与目录不限；约定：`scripts/` 放可执行代码，应自包含或明确记录依赖、给出有帮助的错误信息、优雅处理边界，语言取决于实现（常见 Python/Bash/JS）；`references/` 放按需阅读的补充文档（REFERENCE.md、FORMS.md、领域文件如 finance.md/legal.md），单文件保持聚焦——agent 按需加载，文件越小越省上下文；`assets/` 放模板、图片、查找表与 schema 等静态资源**。→ 判据：**"按需加载"意味着文件粒度就是上下文粒度**；把全部参考资料塞进一个大文件，等于取消渐进披露。**提升层**：可复用 Skill/工作流。
- **（r970A2-5）渐进披露三段预算：启动只加载元数据约 100 tokens（全部技能）、激活时加载正文建议 <5000 tokens、资源按需加载；主文件控制在 500 行内**：**agent 渐进加载技能：元数据（`name` 与 `description`）在启动时为所有技能加载，约 100 tokens；指令（完整 `SKILL.md` 正文）在技能被激活时加载，建议 <5000 tokens；资源（scripts/references/assets 中的文件）只在需要时加载**；**主 `SKILL.md` 保持在 500 行以内，把详细参考材料移到独立文件**。→ 判据：**常驻成本只应是"索引"，不是"全文"**；把 5,000 tokens 预算当上限而非目标，才能给对话留出空间。**提升层**：工具/工作流。
- **（r970A2-6）文件引用用相对技能根的路径、保持一层深、避免深链；交付前用 `skills-ref validate ./my-skill` 校验 frontmatter 与命名规范**：**引用技能内其他文件时用相对技能根的路径**（如 `[the reference guide](references/REFERENCE.md)`、`scripts/extract.py`）；**文件引用保持距 `SKILL.md` 一层深，避免深层引用链**；**用 `skills-ref` 参考库校验：`skills-ref validate ./my-skill`，检查 `SKILL.md` frontmatter 是否合法并符合全部命名规范**。→ 判据：**引用深度就是加载可靠性**；两层以上的相对链在复制/重命名后极易断，且模型要多跳才能读到。**提升层**：工具/可复用 Skill。

## r971A · 技能目录治理六条：七级优先级阶梯 · 分组发现到 6 层 · worktree 归属 · 沙箱副本对账 · 节点技能前缀化 · 状态目录裁剪（来源：OpenClaw 官方《Skills》`docs.openclaw.ai/tools/skills` 52,958 B / `caf214da97d9`，2026-11-19 实拉）

- **（r971A-1）技能加载是七级优先级阶梯，同名取最高；冲突分"告警"与"信息"两档，内容相同则静默**：**文件型技能按下列源加载，优先级从高到低：工作区 `skills/` ＞ 项目级 `.agents/skills` ＞ 个人级 `~/.agents/skills`（仅默认状态）＞ 受管/本地 `skills/` ＞ Workshop 技能 ＞ 内置与 Custodian ＞ Extra 目录与插件技能；同一技能名出现在多处时最高源胜出**；**每轮发现对每个胜/负发现根与源类型产出一条摘要，含技能数与最多三个示例名；工作区或项目技能覆盖内置技能、受管 worktree 技能覆盖项目检出技能属告警，其他冲突为信息；内容相同保持静默；未变的根对摘要不在刷新或切换执行工作区时重复**。→ 判据：**"我改了却没生效"先问"我改的是第几级"**；低优先级源永远赢不了高优先级同名项。**提升层**：工具/工作流。
- **（r971A-2）分组布局的发现规则：根下任意位置出现 `SKILL.md` 即发现（最深 6 层），命中即停止向下遍历；文件夹只是组织手段，名字与白名单都取自 frontmatter**：**技能根支持分组布局：只要 `SKILL.md` 出现在配置根下任意位置（最多 6 层深）就被发现；分组发现时，找到 `SKILL.md` 即结束该目录以下的遍历；非法技能文件被报告并跳过，合法同级仍可加载**；**文件夹路径仅用于组织；技能名与斜杠命令来自 frontmatter 的 `name`（缺失时用目录名）；agent 白名单也按该 name 匹配**。→ 判据：**"归类目录"与"技能身份"要分开**；把归类当改名，白名单与调用名会全部对不上。**提升层**：可复用 Skill。
- **（r971A-3）worktree 会话保留记录的源工作区为技能源；节点只读自己的根、从不接收 Gateway 源路径；模型侧入口用 `workspace-skill://` 读取位，相同路径无法把读取重定向到节点**：**受管 worktree 会话保留其记录的源工作区作为技能源；该源在 Gateway 上被读取与监视，即使 File Transfer 插件从配对节点提供 agent 工作区；节点读它配置的 agent 技能根，不接收 Gateway 源路径；被选中的技能文件与支撑资源从其所属主机投递；面向模型的、由工作区托管的条目使用 `workspace-skill://` 读取位置，因此一个相同的 Gateway 路径无法把读取重定向到节点**；**配置的 agent 工作区仍是主技能源，即使会话在 worktree 执行；只有把该 worktree 选为 agent 工作区才给它主优先级；被选中的嵌套工作区保持嵌套——发现不会向上走进父仓库**。→ 判据：**"路径相同"不等于"文件相同"**；跨主机的技能读取必须带来源标识，否则同路径会读到另一台机器的内容。**提升层**：工具/工作流。
- **（r971A-4）沙箱技能副本在 Gateway 重启后与源对账：未变的保留，改过或删除的在当轮使用前被调和；沙箱读的是物化副本，不是宿主原路径**：**Gateway 重启后，沙箱技能同步会把已有副本与当前源内容比较；未变文件保留；改动或移除的指令与支撑文件在该轮使用前被调和**；**沙箱副本的文件系统准入与变更在 skills worker 上运行，实时变更权仍归 Gateway**；**被沙箱化的运行读物化副本，不读原始宿主路径**。→ 判据：**副本要么能证明"与源一致"，要么在使用前重同步**；假定副本自动跟随源，会跑着旧规则还以为已更新。**提升层**：工具/治理。
- **（r971A-5）节点托管技能是"连上才有、断开即消失"；同名冲突时本地/Gateway 保留原名，节点技能得稳定的节点前缀名；v1 要求目录名与 frontmatter `name` 一致，文件与二进制在节点上，须 `exec host=node` 执行**：**连接的无头节点可发布安装在其活动 OpenClaw 技能目录（默认 `~/.openclaw/skills`，profile 环境可覆盖）的技能；节点连接期间它们出现在正常技能清单，断连即消失；本地或 Gateway 技能在冲突时保留其名字，节点技能获得稳定的节点前缀名**；**节点托管 v1 要求目录名匹配 `name` frontmatter；发布的名字、描述与指令来自同一份捕获内容；技能条目含节点定位符；其文件、相对引用与二进制都在节点上，所以要用 `exec host=node node=<node>` 加载与执行；改动节点技能文件后要重启节点宿主**。→ 判据：**远程能力的可用性要跟连接状态绑定并在名字里可见**；把它当本地技能调用，会在断连后静默失败。**提升层**：工具/工作流。
- **（r971A-6）`OPENCLAW_STATE_DIR` 非默认时，home 域的"个人/兼容"技能根被排除，工作区/项目/内置/extra/状态自有受管技能照常加载**：**当 `OPENCLAW_STATE_DIR` 指向默认 `~/.openclaw` 之外的位置，会话技能索引排除 home 域的个人或兼容技能根（如 `~/.agents/skills`）；工作区、项目、内置、extra 与状态自有受管技能继续正常加载**。→ 判据：**换状态目录等于换身份域**；不显式说明被排除的范围，用户会以为"技能丢了"。**提升层**：治理/工具。

## r973C2 · 节点配对六条：设备配对与能力批准两层 · 待批能力请求不因时间过期 · 待批≠有权、批准还要 operator scope · 连接与排队轮次都要复核配对身份与代 · 重配不复活旧排队轮 · bootstrap token 与设备凭据分离（来源：OpenClaw 官方《Node pairing》`docs.openclaw.ai/gateway/pairing` 27,140 B / `c6850c674e4b`，2026-11-19 实拉）

- **（r973C2-1）配对是两层，别当一层：设备配对（角色 `node`）把住 `connect` 握手；节点能力批准（`node.pair.*`）把住"连上的节点能暴露哪些声明的能力/命令"；Gateway 是唯一事实源，UIs 只是批准/拒绝待批请求的前端**：**节点配对有两层，都存在 Gateway SQLite 状态库的已配对设备记录上：设备配对（角色 `node`）门控 `connect` 握手；节点能力批准（`node.pair.*`）门控一个已连接节点可以暴露哪些声明的能力/命令；Gateway 是事实源；UI（macOS 应用、Control UI）只是批准或拒绝待批请求的前端**。→ 判据：**"连上了"与"能干什么"要分两道门**；合成一道，任何设备一连上就带走全部命令面。**提升层**：治理/工具。
- **（r973C2-2）新出现或扩大的能力面会存一条 pending 请求并发 `node.pair.requested`；**能力待批请求不因时间流逝过期**——它们跨节点断连与 Gateway 重启存活，直到被批准、拒绝、被变更后的面取代，或被节点生命周期清掉（如移除 node 角色、或成功重连后不再需要该批准）；**5 分钟过期只适用于设备配对请求**，不适用于已配对设备上的能力批准**：**Gateway 把声明的能力/命令面与已批准面比较；新出现或扩大的面会在设备记录上存一条 pending 请求并发出 `node.pair.requested`；在批准前节点命令保持被过滤；批准按正常命令策略暴露声明的面**；**node 能力待批请求不会仅因时间流逝而过期；它们跨节点断连与 Gateway 重启存活，并保持 pending 直到被批准、拒绝、被变更的面取代，或由节点生命周期清除，例如移除 node 角色，或一次不再需要该批准的成功重连**；**5 分钟过期仍适用于设备配对请求，不适用于已配对设备上的能力批准**。→ 判据：**不同对象的过期策略要分开写**；把设备配对 5 分钟套到能力批准，重启后就会丢待审项。**提升层**：治理/工作流。
- **（r973C2-3）待批请求本身不授予访问：批准仍需请求命令对应的 operator scope；更新活连接前，Gateway 用持久批准校验其配对身份与代，并把访问限制在该连接声明过的能力与命令；初始未批准面没有任何有效命令；扩大面等待期间，此前已批准命令只在节点仍声明且 Gateway 命令策略允许时继续有效**：**一条待批能力请求不授予访问；批准仍需要请求命令对应的操作者 scope；在更新活连接前，Gateway 会拿其配对身份与代对照持久批准进行校验，并把访问限制在该连接声明过的能力与命令**；**初始未批准面没有有效命令；当后续扩展等待时，此前已批准的命令只在节点仍声明它们且 Gateway 命令策略允许时继续有效**。→ 判据：**"批准了能力"≠"批准了这次连接"**；不校验身份与代，换节点重放旧批准就能提权。**提升层**：治理。
- **（r973C2-4）节点发起的 agent 请求与语音转写保留准入它们的配对身份与代；若轮次在会话队列里等待，Gateway 在被选中时、在 preflight 或模型执行前**再次**校验该权限；移除并重配节点**不**复活更早的排队轮次；用同一配对重连仍有效，已开始的工作可以完成**：**节点发起的 agent 请求与语音转写保留准入它们的配对身份与代；若一个轮次在会话队列等待，Gateway 在轮次被选中时、在 preflight 或模型执行前再次校验该权限；移除并重配节点不会恢复更早的排队轮次；用同一配对重连仍然有效，已开始的工作可以完成**。→ 判据：**权限要在"用"的那一刻再查一次**；只在入口查，排队期间撤权就成了空文。**提升层**：治理/工作流。
- **（r973C2-5）一次性配对链接 = 短期引导 token + 持久设备身份：setup link 带 Gateway 端点、短期单次 bootstrap token 与可固定的 TLS 证书钉；bootstrap token **10 分钟**过期，与结果设备凭据分离（像短期 Tailscale auth key 与被它准入的持久身份）；撤销/过期 setup link **不**撤销已配对设备，要单独移除设备；管理员铸造的 bootstrap 会批准设备及其首个声明命令面（含声明的 `system.run`），后续扩展仍需批准；Gateway 命令策略与节点本地 exec 批准仍是独立闸（本地默认 `full` + `ask:"off"`，用链接前先配**：**在 Control UI Devices 页打开配对对话框，选 Node host，复制生成的命令到设备：`openclaw node run --pair "oc-pair://…"`；setup link 携带 Gateway 端点、短期单次 bootstrap token，以及 Gateway 直接提供可固定叶证书时的 TLS 证书钉；bootstrap token 在 10 分钟后过期**；**bootstrap token 与结果设备凭据是分开的，像短期 Tailscale auth key 与被它准入的持久设备身份；撤销或过期 setup link 不撤销已配对设备；需要时单独移除设备**；**管理员铸造的 bootstrap 准入会批准该设备及其首个声明命令面，含声明的 `system.run`，与 SSH 验证的设备自动批准类似；后续命令、能力或权限扩展仍需批准；Gateway 命令策略与节点本地 exec 批准仍是独立闸**。→ 判据：**"入场券"与"身份证"必须分开撤销**；把链接当设备生命周期，撤销一次就误杀或过期不杀。**提升层**：治理/工具。
- **（r973C2-6）OpenClaw ID 的一键批准也有边界：owner 须比对六位码并显式批准签名兑换（含节点自报名称、平台、命令与能力）；每份新批准的节点列表首次连接时自动配对一次，**只有** owner 批准描述内的命令与能力可自动过面；首次连接上报的 OS 权限状态与该面一起记录，声明同量或更少的重连无需批准；新增命令/能力/新授予 OS 权限走正常 `node.pair`；移除配对后该 key 的后续配对请求保持手动（含重启后），不静默重复一次性批准；同 key 第二台设备也需手动**：**owner 批准的 OpenClaw ID 节点邀请会取代初始手动设备配对与命令面批准；owner 必须比对六位码并显式批准签名兑换，其中含节点自报名称、平台、命令与能力**；**对每个新批准节点列表的首次连接，Gateway 自动配对节点设备一次；只有 owner 批准描述内的命令与能力有资格自动过面；节点在首次连接上报的 OS 权限状态与批准面一起记录，因此声明同量或更少访问的重连无需批准；额外命令、能力或新授予的 OS 权限走正常 `node.pair` 流**；**用 `openclaw nodes remove` 移除配对后，该 key 的后续配对请求保持手动，网关重启后也一样；它不会静默重复邀请的一次性批准；同 key 的第二台设备也需手动批准**。→ 判据：**"一次性批准"要写死复用边界**；不写，换设备或重加就会把批准当永久通行证。**提升层**：治理。

## r974C · 技能装载治理六条：七层优先级按名取胜 · 覆盖冲突要分级告警 · 个人库按身份与修订选择 · allowlist 匹配 frontmatter 名 · 节点技能随连接生死 · 沙箱副本按源内容对账（来源：OpenClaw 官方《Skills》`docs.openclaw.ai/tools/skills` 52,958 B / `caf214da97d9`，2026-11-20 实拉）

- **（r974C-1）文件技能按七层优先级装载，同名时**最高来源胜**：1 workspace `skills/`；2 project `.agents/skills`；3 personal `~/.agents/skills`（仅默认状态）；4 managed/local `skills/`；5 workshop；6 bundled 与 Custodian（同级）；7 最低 extraDirs + plugin skills；会话换执行工作区时，还加载该工作区的 `skills/` 与 `.agents/skills/`（整包排在 agent 目录之后），工作区内 `skills/` 胜 `.agents/skills/`**：**文件技能从这些来源装载，优先级由高到低；同一技能名出现在多处时，最高来源胜出；当会话使用不同的执行工作区时，OpenClaw 也会加载该工作区的 `skills/` 与 `.agents/skills/` 目录；这些技能跟随整个 agent 目录的优先级与提示顺序，在执行工作区内 `skills/` 胜于 `.agents/skills/`**。→ 判据：**同名只留一个真源**；不写优先级，改一个文件可能毫无效果。**提升层**：治理/工具。
- **（r974C-2）覆盖冲突要分级：workspace 或 project 技能覆盖 bundled、managed-worktree 覆盖 project checkout 属**警告**，其他碰撞仅为信息；每次发现按"胜/负发现根 + 来源类型"报一条汇总，含技能数与至多三个示例名；内容完全相同则静默；未变的根对汇总在刷新或切换执行工作区时不重复；内容、声明元数据或碰撞成员变化才更新汇总**：**workspace 或 project 技能覆盖 bundled 技能，以及 managed-worktree 技能覆盖 project checkout 技能，是警告；其他碰撞是信息性的；每次发现对每个胜/负发现根与来源类型报告一条汇总，含技能数与至多三个示例名；相同内容保持静默；未变的根对汇总在刷新或切换执行工作区与仅 agent 目录时不重复；内容、声明元数据或碰撞成员变化会更新该汇总**。→ 判据：**"覆盖"要能分出该管的那几类**；全当信息，真冲突就被刷屏淹没。**提升层**：治理/工作流。
- **（r974C-3）共享 Gateway 上的个人技能库**按身份与修订选择**，不靠扫描每个用户文件来发现；被识别操作者可维护个人库，但**不**获得改他人 workspace 技能或 Gateway 配置的权限；普通单管理员设置不变：workspace 创作仍走 `skills/`，既有文件技能不迁入库**：**个人库技能按身份与修订选择，而不是通过扫描每个用户的文件来发现**；**在共享 Gateway 上，被识别的操作者可保留个人技能库，而不获得改动所有人 workspace 技能或 Gateway 配置的权限；打开 Plugins → Skills 可创建技能、导入 `SKILL.md` 或 ZIP 包，或从 ClawHub 添加；编辑器把脚本、引用与资产与指令一起保留；普通单管理员设置不变：workspace 创作仍用 `skills/`，既有文件技能不迁入库**。→ 判据：**共享环境按身份选，不按路径扫**；扫描式发现必然越权读到别人的目录。**提升层**：治理。
- **（r974C-4）命名与准入都以 `name` 为准：分组布局下，只要配置根下**任意层级**（最多 6 层）出现 `SKILL.md` 就发现该技能，发现后停止向下遍历；无效技能文件被报告并跳过，有效兄弟仍可装载；文件夹路径只用于组织，技能名与斜杠命令取 `name` frontmatter 字段（缺失时用目录名）；agent allowlist 也按这个 `name` 匹配**：**技能根支持分组布局；OpenClaw 在配置根下任意位置（最多 6 层深）出现 `SKILL.md` 时发现该技能；分组发现中，找到 `SKILL.md` 即停止向下遍历；无效技能文件被报告并跳过；有效兄弟仍可装载；文件夹路径仅用于组织；技能名与斜杠命令来自 `name` frontmatter 字段（缺失时为目录名）；agent allowlist 也按这个 `name` 匹配**。→ 判据：**名字取声明、位置只作归类**；按路径命名，移动目录就换了身份。**提升层**：工具/治理。
- **（r974C-5）节点托管技能随连接生死：已连接的无头节点可发布其活动 OpenClaw 技能目录（默认 `~/.openclaw/skills`）里装的技能；连接期间出现在正常技能列表，断开即消失；与本地/Gateway 技能同名时本地保留原名、节点技能得到稳定的 node 前缀名；v1 要求目录名与 `name` frontmatter 一致，发布的名字/描述/指令来自同一份捕获内容；技能条目带节点定位符，文件、相对引用与二进制都在节点上，装载与执行要用 `exec host=node node=`；改技能文件后重启 node host**：**已连接的无头节点可发布其活动 OpenClaw 技能目录中安装的技能；它们在节点连接期间出现在正常 agent 技能列表，断开时消失；本地或 Gateway 技能在碰撞中保留其名称；节点技能得到稳定的 node 前缀名；节点托管 v1 要求目录名与技能 `name` frontmatter 字段匹配；发布名、描述与指令来自同一份捕获文件内容；技能条目含节点定位符；其文件、相对引用与二进制位于节点上，因此用 `exec host=node node=` 装载并执行；改节点技能文件后重启 node host**。→ 判据：**远程技能是"会话级可见性"不是"已安装"**；当永久能力用，断连就凭空少工具。**提升层**：工具/工作流。
- **（r974C-6）沙箱技能同步要按**源内容**对账，不是按"拷过就算"：Gateway 重启后，沙箱技能同步把既有副本与当前源内容比较——未变文件保留，变更或移除的指令与配套文件在回合使用前完成协调；沙箱副本的文件系统准入与变更跑在 skills worker 上，活变更权限仍归 Gateway；托管 worktree 会话以记录的源工作区为技能源（即使 File Transfer 插件从配对节点提供 agent 工作区），节点只读其配置的 agent 技能根、不收 Gateway 源路径；选定技能文件与配套资源由其拥有主机投送；面向模型的工作区托管条目用 `workspace-skill://` 读取位置，使相同 Gateway 路径不能把读取重定向到节点**：**Gateway 重启后，沙箱技能同步会比较既有副本与当前源内容；未变文件保留；变更或移除的指令与配套文件在回合使用它们之前完成协调；沙箱副本的文件系统准入与变更在 skills worker 上运行，活变更权限仍由 Gateway 保留**；**托管 worktree 会话以记录的源工作区为技能源；该源在 Gateway 上被读取与监视，即使 File Transfer 插件从配对节点提供 agent 工作区；节点读取其配置的 agent 技能根，不接收 Gateway 源路径；选定技能文件与配套资源由其拥有主机投送；面向模型的工作区托管条目使用 `workspace-skill://` 读取位置，因此相同的 Gateway 路径不能把读取重定向到节点**。→ 判据：**"已同步"要按内容比对而不是按时间戳**；只拷一次，源更新就永远不生效。**提升层**：工具/治理。

## r978B · 证据原件六条：不可变描述符 · 只回流式的登记 · 工作区普通文件限定 · 上传不等于发布 · 身份是描述符哈希 · 原件与引用分离备份（来源：docs.openclaw.ai `plugins/knowledge/evidence` 242,849 B / `3c3595e90fe7`，2026-11-20 r978B 本轮实拉）

- **★证据保留的是原件，引用靠"不可变描述符"而不是拷贝正文**：每个来源有不可变描述符，含**保留路径、SHA-256、来源归因**，以及可选的**文件名、媒体类型、大小**；记录通过**描述符 ID** 引用来源，可选**含端点的行范围、精确引文或针对该引用的归因**。**没有证据数量上限，也没有来源长度上限**；页面可以没有证据。→ 判据：**"引用了它"与"持有它"是两件事**——正文里贴一段引文，不能替代可核验的原件描述符。
- **★登记只回流式回执，模型既不读也不生成原始字节**：插件在内部**按有界块流式读取**，只返回**附件回执**；**模型不复制、不生成编码后的源字节**；中断后**用完全相同的参数重试**，且**来源必须未变**；每次登记带**新 request UUID**、文件名、归因与**观测到的哈希**。→ 判据：**"让模型转述一遍原始文件"是双重错误**——既可能失真，又把大文件塞进了上下文。
- **★能登记的只有"活动宿主工作区"里的普通文件，软/硬链接一律拒**：操作只接受**活动宿主工作区内（分区被钉住时按钉住范围）的普通文件**，**拒绝符号链接与硬链接**，且**不对沙箱路径或 operator 动作开放**；它**不授予任意 Gateway 文件访问**。远程与沙箱客户端必须先经**授权上传**：**解码后单块 ≤48 KiB 顺序分块**，带**稳定 UUID 与不变的文件名、媒体类型、归因**。→ 判据：**"能读路径"不等于"有权限"**——链接是绕过工作区边界的经典手法，必须在类型层拒。
- **★上传不等于发布，失败保存也不回收原件**：**上传不会发布页面**；要把返回的证据**追加到记录后再发布**；**失败或丢弃的页面保存不删除已上传原件**。**没有任何工具接受任意宿主路径**；保留文件读取**拒绝软链、硬链、不安全路径、非普通文件与读取期间变化的文件**；PDF 与媒体**保留并可下载**，但 Knowledge **不抽文本、不 OCR、不转写**；来源 HTML/SVG **永不作为可信内容渲染**。→ 判据：**"传上去了"只是原料入库**——把它当已发布，会在保存失败时产生一批无主原件。
- **★描述符身份 = 规范化 JSON 的 SHA-256，同字节不同来源算两份**：哈希算的是**规范描述符 JSON**；**路径、内容哈希、来源归因三者都参与**，所以**相同字节来自不同来源仍是不同来源**；**被改动或脱敏的字节需要新描述符**；**摘要在分区授权之后才解析**，它是**身份不是访问凭证**；**只复制记录不会复制其来源**；**删除引用永不删除描述符或原件**；描述符 sidecar 要与原件、记录历史一起备份。→ 判据：**"内容一样"不等于"同一份证据"**——丢了来源归因，审计链就断了。
- **★原件存储分两条路，替换证据集要"完整集合 + 精确栅栏"**：**非媒体原件 <100 MiB 提交进 store 的 Git**；**媒体原件留在 vault、不进自动 Git 快照**，但其引用仍在记录历史里；**没有云存储后端**，所以 vault 必须整体备份。替换活动页的证据集需要**精确 vault、ontology 指纹、revision、hash、request UUID 与理由**；先读**完整页面、Timeline、注释与相关源段落**；回执只给**字节与关联计数**，**预览不发布任何东西**；历史 Timeline 陈述的支撑要一起保留。→ 判据：**"换掉证据"是一次带栅栏的集合替换**，不是往列表里再塞一条。
- **提升层**：工具（描述符、流式登记、48 KiB 分块）/ 工作流（上传→追加→发布、替换集合校验）/ 可复用 Skill（证据留存与引用检查清单）。触发词：immutable descriptor、descriptor ID、bounded chunks、48 KiB、regular files only、upload is not publish、canonical descriptor JSON、100 MiB。

## r979A · 会话发布边界六条：只读目录 · 组名精确且人员按规范身份 · 五类会话永不发布 · 撤权追及在途读取 · 专用非主身份失败即闭 · 边缘令牌不等于授权（来源：docs.openclaw.ai `plugins/session-share` 282,665 B / `471ba90a3bf9`，2026-11-20 r979A 本轮实拉）

- **★共享出去的是只读目录，不是"在源机器上再跑一个 agent"**：Session Share **默认禁用**，发布的是**只读目录**；源操作者选择要发布的**会话组**，并可**按人收窄**；源机上的 **node host 读取这些会话并以配对设备身份连到接收方 Gateway**。→ 判据：**"共享会话=共享执行权"是越界**——发布通道只能读，不能成为第二执行入口。
- **★组名必须精确匹配，人员选择只认规范身份，记一次提及不算**：组名**与会话分类精确匹配**；人员选择器匹配**规范的人类所有者**（仅在无 owner 时才认 trusted creator）**或 profile 参与者**；**仅被记录为 mention 从不合格**；合并后的 profile ID 视为同一人；**姓名、邮箱、GitHub 登录名、Activity 短链 ID、远端归因 ID、未限定渠道的发送者 ID 都不能选人**；**未知 profile ID 什么也不发布**。→ 判据：**"按名字近似匹配"会误发布**——发布过滤必须走规范化身份，不能走显示名。
- **★五类会话即使落在选中组里也永不发布**：**子代理、隐身会话、草稿、从其他会话目录 adopt 来的行**永远不发布；**带 spawn 血缘的命名或恢复会话**同样排除；**用户自建的 fork 仍可发布**。→ 判据：**"组内即发布"漏掉了派生会话**——派生与临时态必须先被排除，再谈组匹配。
- **★撤权追及新读与在途读，但已读文本不回收**：改变筛选、移除会话匹配的组或人员，会**撤销新的与在途的 transcript 读取**；**已经读到文本的接收方可能保留该文本**。→ 判据：**"撤权=内容回收"是做不到的承诺**——撤权只能止住后续读取，泄露面按"已读即已出"评估。
- **★接收方必须用专用、非主设备身份，失败即闭，绝不回退主身份或缓存令牌**：凭据用 **SecretRefs 且只留在接收方 Gateway**；应**预置一个专用、命名、非主设备身份**，并用源侧既有配对 owner **批准它的精确 singleton publication-read token**；**宽泛 operator token 即使只申请发布范围也被拒**；**不复用人类操作者设备身份**；**缺失身份即失败关闭**——该功能**不创建身份、配对请求或凭据，也从不回退到主身份或缓存 operator token**。→ 判据：**"找不到专用身份就用默认的"是提权后门**——身份选择必须显式且失败关闭。
- **★Cloudflare 服务令牌只放行边缘连接，不授权会话访问；两层都要过**：接收方可发起**出站 WSS** 连到源 Gateway（不新增监听或隧道），设备读取同时匹配组与规范人员的会话，**请求不能改这些筛选**；**Cloudflare service token 只在边缘接纳 WSS，不授予 OpenClaw 会话访问**，**两层都必须成功**；更改源 URL、身份选择器、凭据引用或其 provider 配置会**使该出站连接退役直到服务重启**；无关配置重载不会；断连/重连**使在途回复失效**；控制台面板可见时**每 5 秒刷新一次，同时只跑一个读**。→ 判据：**"边缘通了就等于能读"是错误归因**——网络准入与数据授权是两层，必须分别验证。
- **提升层**：工具（发布筛选、专用身份）/ 工作流（撤权与在途读处理）/ 可复用 Skill（共享目录的授权与撤回清单）。触发词：Session Share、canonical owner、profile participant、subagents/incognito/drafts/adopted、revokes in-flight、non-primary device identity、fail closed、Cloudflare service token。

## r980C · 会话检索的可见性与配额六条（来源：docs.openclaw.ai `concepts/session-search` 250,566B / 0457b6f3de03，2026-11-20 r980C 本轮实拉；与 §r959A/r962B 检索契约互补，本节管"查历史会话"的边界）

- **★检索的是"可见历史"，且先按可见性过滤再套结果上限**：工具搜的是**用户在可见历史会话里的 user/assistant 文本**，结果给**会话键、时间戳、角色与短摘录**；**落在调用者有效可见范围外的结果在应用条数上限之前就被移除**。沙箱 agent 仍限于**自己派生**的会话（仅当 spawned-session visibility 开启）；**隐身会话始终排除**；把可见性收窄**不会**让已经缓存的结果继续可见。→ 判据：**"搜到了"必须仍然"有权看"**；先截断后过滤等于把无权内容当命中数占位。
- **★跨 agent 检索默认开、但由可见性规则管**：Gateway 上**允许非沙箱调用者跨 agent 搜会话（含其他用户的对话）**，**跨 agent 访问默认开启**并受可见性规则约束；可用规则**限制 agent 对**，但**请求者自己的原生子代理与 ACP 子会话仍可达**。**按 peer 的 DM 路由只分离会话上下文，不限制 session-tool 的可见性**。→ 判据：**"私聊=隔离"是误判**；DM 路由不是权限边界。
- **★摘要保留原文，包括凭据——输出侧不做秘密掩码**：摘录**保留 transcript 原文，包括凭据**；结果只受**条数、摘录长度与 32 KiB 总预算**约束。→ 判据：**别把会话搜索当脱敏通道**；要脱敏得在展示层自己做，工具不会替你遮。
- **★配额是硬的：查询 ≤4,096 UTF-16、最多 25 条、每条摘录 300 单元 + 省略号、总预算 32 KiB**：查询**必须含文本**；**查询词是字面文本，标点不会变成数据库查询语法**；大 transcript 窗口可能**返回更少消息**以守住源字节上限，但**跳转到指定消息仍保留该条**，方向性历史游标**能跨越大消息而不跳过、也不谎报历史到头**。→ 判据：**"搜不全"先看配额与字节预算**，不是索引坏了。
- **★重置边界要显式选**：不带参数的返回**最新 reset 相对尾部**；显式请求**包含 reset 前保留历史**；**显式指定当前视图**时，**reset 前保留的行仍按当前视图行为**并可能带上 reset 后的轮次；**显式打开当前视图之外的活跃路径行，会打开它原来那个已关闭区间**。→ 判据：**"reset 之后搜不到老内容"通常是没显式要**；反过来，把 reset 前历史当当前上下文会重放已结束的会话。
- **★缺失或越界就是空，不猜也不跨会话**：SQLite transcript 历史里，**缺失或不在路径上的消息返回空历史**，而不是去邻接区猜；**不属于所选 session key 的消息被拒绝**；这些规则在**无 Gateway 的本地嵌入式模式同样适用**。→ 判据：**"返回空"是一个结论**；顺着空结果换 key 硬凑，会把别人的会话拼进来。
- **提升层**：工具（session_search 的过滤顺序与配额）/ 工作流（reset 边界与跨 agent 可见性）/ 可复用 Skill（"查到≠有权看、摘要不脱敏"的核查口径）。触发词：visibility rules before result limits、cross-agent access on by default、4,096 UTF-16、at most 25 hits、300 UTF-16、32 KiB、reset-relative tail。

## r981C · 纠正 / 撤回 / 取代的生命周期六条（来源：docs.openclaw.ai `plugins/knowledge/corrections` 248,120B / sha256 bf70733dd83a，2026-11-20 r981C 本轮实拉；逐串命中 `Both changes publish in one journal entry with one receipt` / `Withdrawal is not erasure` / `There is no unwithdraw` / `Undo applies only to supersessions this tool made` / `include superseded records, never withdrawn ones`）

- **纠正=旧记录留内容升修订 + 新记录 revision 1，两次变更一次记账**：目标必须是**有效（或已过期）的主张或显式关系**；**替换内容不得依赖原记录或其依赖者**；**原记录保留内容与证据、只拿一个新修订**；**替换是新记录、revision 1**；**两者在同一条 journal entry 里发布、共用一个 receipt**。→ 判据：**"改了一条知识"在账上必须是两条记录变更**——只改正文不留旧修订，等于把历史抹成"一直如此"。
- **撤回不是删除，且不可撤销**：**原记录、证据、历史、Git、导出、备份全部保留内容**；**没有 unwithdraw**；**撤回一条关系不会连带撤回同端点的其他关系**；**已撤回记录拒绝再次撤回请求**。
- **取代要成链、不能成环，被取代者只认第一个替换**：**每个更早的主张要是 active**、**supersession 不能成环**、**被取代的主张保留它的第一个替换**；取代时**更早的主张保留文本、证据、归属与历史**，只被重写修订位，**全部变更一次 journal entry、receipt 带每条被取代主张的新修订与哈希**。
- **撤销只撤"这个工具做过的取代"，不撤别人的历史**：`undo` **只对 supersessions this tool made 生效**；想改回别人的替换，**去纠正或撤回那个替换记录**，不要反向操作。
- **默认视图按"当前有效"过滤，历史视图含被取代但不含被撤回**：默认 lookup / search / 连接 / 记录 / 状态计数**都用当前有效性，先把失效记录及其依赖排除**；**精确记录与历史读取仍可用**；**历史检索包含被取代记录、绝不含被撤回记录**；**被失效依赖隐藏的页面仍可按精确 ID 编辑修复**。
- **receipt 里的"未解决影响"要跟进，不会自动修复**：纠正 / 撤回 / 取代的 receipt 会返回**受影响的关系端点**，这些是**未解决影响而非自动修复**；**不会重写散文副本、不会级联、不会删除**——需要后续按清单逐项检查处理。
→ **提升层**：工作流（知识生命周期）/ 可复用 Skill（账本式写入）。触发词：纠正=修订+新记录、一次 journal 一个 receipt、撤回非删除、无 unwithdraw、取代不成环、只认第一替换、undo 限本工具、当前有效过滤、历史含 superseded 不含 withdrawn、未解决影响要跟进。

## r982C · 知识复盘自动化的会话边界与合并默认值

（来源：OpenClaw 官方《Knowledge maintenance》`docs.openclaw.ai/plugins/knowledge/maintenance` 248,227 B / `618200ccfe9c`，2026-11-20 r982C 本轮实拉；逐串命中 `must run in a session without the Control UI` / `open a new conversation in the owner's direct chat` / `the conversation creates the automation` / `loses access: start the scribe again from a new conversation` / `The default result is no change` / `retires up to 10 written Timelines, and review up to 5 pages`）

- **（r982C-1）agent 复盘必须跑在"没有 Control UI 的会话"里，并由 owner 的直接会话开新对话发出那条 prompt；automation 由该对话创建，每轮换新会话；会话被 reset/removed 就失去访问**：与确定性 relink 分离的 **agent review**（Scribe consolidation）会**编辑私有知识**，所以它的 automation **必须在一个不带 Control UI 的会话里运行**，并**在 owner 的直接会话里新开一个对话、发送 Scribes 页会发送的那条 prompt**；**是这条对话创建了 automation**，之后**每轮都在全新会话里跑**；**scribe 的会话一旦被 reset 或移除，它就失去访问权，必须从新会话重新启动**。→ 判据：**权限是会话属性**——"有 automation 在跑"不等于"它还有权限改知识"；把配置抄到另一个会话，等于换了个没有授权的作者。**提升层**：工作流/治理。
- **（r982C-2）合并的默认结果是"不改变"：只有破引用与被更新 claim 推翻的事实才动；重构或拆页必须在报告里写明理由，且不得丢引用**：若页面**State 已是最新、章节也符合其类型**，默认只做**破引用修复**或**被更新 claim 推翻的事实更正**；**重构、拆页需要报告里点名理由**；有日期的段落与手写 Timeline 要**撤入 State、claims 与 source note**，**不丢任何一条引用**；每轮处理未链残留、**最多撤 10 条手写 Timeline、最多复盘 5 页**，进度记在 checkpoint note 上。→ 判据：**知识库整理的价值在"少改"**——改动必须自带理由与上限，否则"整理"就是批量重写。**提升层**：可复用 Skill/工作流。
- **触发词**：agent review、Scribe consolidation、session without Control UI、owner direct chat、conversation creates the automation、fresh session、loses access、default result is no change、broken citation、newer claim contradicts、restructuring needs a reason、retire Timelines into State、up to 10 Timelines、up to 5 pages、checkpoint note。

## r984B · 知识图的每条边都要说自己"是抄来的还是猜的"（来源：GitHub `safishamsi/graphify` 仓库 `skills/graphify/skill.md` 43,126B / `0a3c5561e75e`，2026-11-20 r984B 本轮实拉；逐串命中 `every edge is tagged EXTRACTED, INFERRED, or AMBIGUOUS` / `You know what was found vs invented` / `EXTRACTED: relationship explicit in source (import, call, citation, "see §3.2")` / `INFERRED: reasonable inference (shared data structure, implied dependency)` / `--mode deep` 只增加 INFERRED 边；与 §r961B/r962B 的字段与引用契约分工——那边管读写契约，本条管"边的可信类型"）

- **（r984B-1）边只有三种来源类型，缺一类就把"猜的"混进"找到的"**：每条边必须标 **`EXTRACTED`（关系在源里显式存在：import、call、citation、"见 §3.2"）/ `INFERRED`（合理推断：共享数据结构、隐含依赖）/ `AMBIGUOUS`（两边都站不住）**；工具的原话是"你能分清哪些是找到的、哪些是编出来的"。→ 判据：**图谱/知识库不带边类型，就等于把推断当事实用**；查询、引用与对外结论只能优先吃 `EXTRACTED`，`INFERRED` 要显式标注，`AMBIGUOUS` 不进结论。

- **（r984B-2）"更深"只能加推断边，不能偷偷改抽取标准**：`--mode deep` 的语义是**更彻底地抽取、产生更丰富的 `INFERRED` 边**，不是把推断升级成显式。→ 判据：**调深模式要跟着涨"推断"的计数**；如果深模式下 `EXTRACTED` 也暴涨，说明抽取器在编关系。

- **（r984B-3）审计报告与持久图是两件事：图跨周可查，报告只解释"这批边怎么来的"**：图谱落在 `graphify-out/graph.json`，**跨会话保留，几周后再问不必重读全部原文**；另出一份人读的 `GRAPH_REPORT.md`（god nodes、意外连接、建议问题）与可交互 HTML。→ 判据：**"上次那份结论"要能指到持久图里的节点/边**，而不是重新跑一遍；报告是入口，图才是资产。

- **提升层**：可复用 Skill（知识图谱的边契约）/ 工作流（先看类型再引用）。触发词：EXTRACTED、INFERRED、AMBIGUOUS、found vs invented、explicit in source、reasonable inference、deep mode only adds INFERRED、persistent graph.json、GRAPH_REPORT。

## r990A · 知识库评测三件套：金问题钉期望块 · 坏例按两类根因分叉 · 三档检索深度实测选默认（来源：docs.dify.ai `en/cloud/use-dify/knowledge-base/test-and-tune` 162,073B / e0a77c2901a6 + `.../retrieval-settings` 160,686B / a4c952f6e6ea，2026-11-20 r990A 本轮实拉；逐串命中 `Keep golden question` / `choose whether all of them or any one of them has to return` / `Stale` / `Paused` / `Make bad case` / `Retrieval miss` / `Low score` / `Promote` / `pick the one that returns the right chunks most consistently`）

- **（r990A-1）金问题要钉"期望块 + 通过口径"，不能只钉问题**：把运行结果里正确的那些留成 golden question 时，同时**勾选必须返回的 chunk**，并选定**全部命中或任一命中**才算通过；之后每次改设置或换模型，跑一次评测复核它们是否仍然全过。→ 判据：**"问题答对了"不可复现，"这几个块必须回来"才可复现**；只存问答对，评测会随措辞漂移。
- **（r990A-2）金问题三种失效状态各有各的处置，评测跳过 ≠ 通过**：`Draft`（还没选期望块）、`Stale`（期望块已不存在，例如原文档重传或同步删掉了那段）、`Paused`（块所属文档被禁用）——**评测会跳过这三种**；Stale 要重选块，Paused 要启用文档才恢复计数。→ 判据：**跳过原因要写进评测报告**；把 skipped 混进 passed，等于用空集证明召回率。
- **（r990A-3）坏例按两类根因分叉修，别一律调参**：`Retrieval miss`（块根本没召回）**先看文档是怎么被索引的**，索引没问题再放宽搜索——更深的检索深度、更高的 top K、更低的 score threshold，并承认**放宽同时会带回更多无关块**；`Low score`（召回但排太低）是 rerank 模型的活，**换 reranker 而不是继续扩召回**。修完 `Replay` 复跑，对了再 `Promote` 成金问题，不修就显式 `Ignore` 关闭。→ 判据：**"没召回"和"排太低"改的是两个旋钮**；混着调永远不知道是哪一步起效。
- **（r990A-4）三档检索深度用同一批真实问法各跑一遍再定默认**：Fast = 语义 + 关键词匹配，直问够用，先从这里起步；Deep = 网撒更宽并沿知识图谱从问题走到相关主题的块，适合答案跨主题而 Fast 一直漏；Research = 把复杂问题拆成子问题分头广搜，再用章节标题与摘要决定读哪几段，最慢最费 token，只给"要多次搜索才能答"的问题。**选"最稳定返回正确块"的那档做默认，而不是默认上最深档**。→ 判据：**深度是成本项，默认档要由实测一致性决定**。
- **（r990A-5）换模型的成本不对称：换推理模型不重建索引，换 embedding 要重算全量向量**：改系统推理模型**不花 token 也不动已索引产物**（旧文档保留上一模型建的结构，要重建得逐文档点 `Re-index`）；改 embedding 模型会**为每个文档重新生成向量并消耗 token**。→ 判据：**变更前先分清"重建索引"与"重建向量"**；把 embedding 当可随便换的配置项，会一次性烧掉全库预算。

- **提升层**：工作流（评测驱动调优三件套）/ 工具（金问题口径、坏例分类、检索深度档位）。触发词：golden question、期望块、all-or-any、Draft/Stale/Paused、bad case、Retrieval miss、Low score、replay、promote、Fast/Deep/Research、retrieval depth、top K、score threshold、re-index、embedding 重算。

## r990B · 索引质量复核 · 多模态三向检索 · 知识库运维四告警（来源：docs.dify.ai `knowledge-base/review-indexed-documents` 160,532B / a7015133d0ef、`knowledge-base/multimodal-retrieval` 161,906B / 3acac0db3885、`knowledge-base/maintain-knowledge-base` 160,400B / d98a03301407，2026-11-20 r990B 本轮实拉；逐串命中 `The reasoning model adds sub-sections by meaning` / `Chunks are capped at 1,200 characters` / `one chunk per row by design` / `only an image's caption or alt text is kept` / `Image finds text ... Deep and Research: yes. Fast: no` / `more than 7 days ago` / `retrieval keeps serving it until the update goes through`）

- **（r990B-1）索引产物要逐文档复核，且修法在源头不在参数**：文档 Ready 后打开看三样——`Contents` 大纲**以源文档自身标题为起点，推理模型再按语义加子章节**，所以它可能不等于源目录；要找"把两个不相关主题合进一节"和"摘要没抓住重点"，改法是**把源标题写清、主题句写显**，而不是回头调分块参数。Chunk **上限 1,200 字符**，超长代码块会被切断；**多行表格按设计每行一个 chunk**（价目表这类不必强求整表一块）。→ 判据：**分块质量的第一杠杆是源文档结构**；源头标题混乱时，任何 chunk size 都救不回来。
- **（r990B-2）纯文本模型下图片只剩 caption/alt，按"用户会不会问这张图"补**：文本推理 + 文本 embedding 时只保留图片的 caption 或 alt text，**检索只能靠这段文字命中**；用户会拿图提问的必须补 caption/alt，或换视觉 embedding 后对该文档 `Re-index`。→ 判据：**没有文字锚点的图＝不可检索**，这是内容缺陷不是模型缺陷。
- **（r990B-3）多模态检索是三个方向、两套模型能力，不能笼统说"支持图片"**：文→图 靠 vision **embedding**；图→图 靠 vision **embedding**（相似图即使无共同文字也能配）；图→文 靠 vision **reasoning**（先把图描述成文字，再用描述检索文本）。能力组合不同表现不同：**双视觉 = 三者都行**；只 embedding = 图能找图/文、**不能图找文**；只 reasoning = 图能找文、**不能图找图**。且 **Fast 档下图片查询只能命中图片，图→文要 Deep/Research**。从双文本模型切过来后，含图文档要逐个 `Re-index`。→ 判据：**先定"图要参与哪种检索"，再选模型组合**；只上一半能力，会得到"有时能搜到"的错觉。
- **（r990B-4）知识库要有四条巡检告警，其中"处理失败"必须优雅降级**：`Source data is stale` = 从未成功同步或**上次成功同步超过 7 天**（先 Sync now，报错先修错误再 Retry）；`Document processing failed` = 最新版无法索引，**若旧版曾索引成功，检索继续服务旧版直到新版通过**（这是可用的降级语义，不是故障扩散）；`Query quality needs review` = 检索测试或 Service API 返回弱证据/无证据，重跑仍 miss 就转成 bad case 走修复闭环；`Model configuration is incomplete` = 缺必需模型，或**从没索引过任何文档导致模型从未被验证**。→ 判据：**"多久没同步"要有数字阈值（7 天），"索引失败"要问旧版还能不能顶**；把失败一律当停服，会让一次坏上传打断线上问答。

- **提升层**：工作流（索引复核与运维闭环）/ 工具（多模态模型选型矩阵、1,200 字符上限、7 天同步阈值）。触发词：review indexed documents、Contents outline、sub-sections by meaning、caption/alt text、multimodal retrieval、text-to-image、image-to-text、image-to-image、vision embedding vs reasoning、Fast 不支持图找文、7-day stale、keeps serving the previous version、bad case。

## r990C · 建库节奏与同步频率是索引成本的两个杠杆（来源：docs.dify.ai `knowledge-base/create-knowledge-base` 172,868B / be273db0ed24，2026-11-20 r990C 本轮实拉；逐串命中 `Start with a small, representative set of documents` / `costs fewer tokens while the knowledge base is small` / `custom interval (1 hour to 30 days)` / `A sync that finds changes re-indexes them, which costs tokens` / `Files can be up to 15 MB each`）

- **（r990C-1）先用小而有代表性的文档集把检索调好，定型后再放量**：建库初始**只导入一小批代表样本**，等检索与设置调稳后再导入其余；原因很实在——**换 embedding 要全量重索引，而库越小花掉的 token 越少**。→ 判据：**调参期的库规模是成本控制项**；先灌全量再反复换模型，等于每次调参都按全库付费。
- **（r990C-2）同步频率按"内容变化频率"对齐，不是按"想多新"对齐**：同步策略可选预设、自定义 **1 小时至 30 天**、或手动；**每次发现变化都会重索引那部分内容并消耗 token**。→ 判据：**高频轮询换不来新鲜度，只换来账单**；内容一周变一次就配周级，别配小时级。
- **（r990C-3）入库前先过物理约束：单文件 ≤15 MB，批量上传受套餐限制**：超过就得分片或改走连接源（网站抓取 / 在线文档 / 云盘）。→ 判据：**先看单件上限再设计批量导入**；把超限文件当"平台 bug"重试，只会重复失败。

- **提升层**：工作流（建库节奏 / 同步策略）/ 工具（15 MB 单件上限、1 小时–30 天同步区间）。触发词：start small representative set、re-index costs tokens、sync policy、1 hour to 30 days、15 MB、batch upload plan。

## r990C · 建库节奏与同步频率是索引成本杠杆（来源：docs.dify.ai `knowledge-base/create-knowledge-base` 172,868B / be273db0ed24，2026-11-20 r990C 本轮实拉；逐串命中 `Start with a small, representative set of documents` / `costs fewer tokens while the knowledge base is small` / `a custom interval (1 hour to 30 days)` / `A sync that finds changes re-indexes them, which costs tokens` / `up to 15 MB`）

- **（r990C-1）先小库调参、后灌全量，顺序决定索引成本**：建库时**先用一小批有代表性的文档把检索调好，再导入其余**——理由是换 embedding 模型会给每篇文档重算向量，**库越小这笔重算越便宜**。→ 判据：**调参期控制库规模，定型后才批量导入**；反过来先灌全量再试参数，每次改模型都是一次全库重算。
- **（r990C-2）同步频率要跟内容变化频率对齐，别用高频轮询烧索引**：同步策略可选预设节奏、**1 小时到 30 天的自定义间隔**、或手动；**每次同步只要发现变更就会重索引这些文档并消耗 token**。→ 判据：**同步间隔 = 内容变更频率的下限**，不是越快越好；日更内容设小时级轮询，是在为"没变"付钱。
- **（r990C-3）上线前有三个必做步骤，缺一步就不该接真实用户**：文档 Ready 后依次做——**复核索引产物**（章节/摘要/chunk 是否切好）、**用真实问题测检索并调设置**、**再接到 app/agent/代码**。→ 判据：**"能检索"不等于"能上线"**；跳过前两步直接接应用，等于拿用户当评测集。

- **提升层**：工作流（建库与同步的成本节奏）/ 工具（1 小时–30 天同步档、15 MB 单文件上限）。触发词：small representative set、re-index costs tokens、sync policy、1 hour to 30 days、review indexed documents、test retrieval before connecting apps。

## r1013A · 元数据是"schema 级操作"：内置字段不可改、类型不可迁、改名与删字段全局连坐（来源：Dify `knowledge/metadata` 11,799B `dc41b087e917`，2026-11-27 实拉；`built-in metadata` / `last_update_date` / `Apply to All Documents` 全库 0 命中，与既有「元数据过滤」条目分工——那条讲怎么用过滤，本条讲改 schema 的爆炸半径）
- **★内置元数据默认关闭，一开就套到"全部既有+新增文档"，且生成值不可修改**：内置字段为 `document_name`(string)、`uploader`(string)、`upload_date`(time)、`last_update_date`(time)、`source`(string)；原文"**Applies to all existing and new documents when enabled**"、"**Fields and values cannot be modified once generated**"。→ 判据：依赖内置字段的过滤规则，先确认该开关**当前是否开启**——关闭期间入库的文档没有值，规则会静默漏召回；开启后也无法回填/更正错的 `uploader`。
- **★值类型创建后不能改：换类型只能新建字段再回填**：原文"**You can only modify the field name, not the value type**"。→ 判据：建字段前先定类型（string/number/time）；把"2026-11"这种时间写成 string，后面按时间范围过滤就永远命中不了，迁移成本=全量重打标。
- **★改名与删字段是知识库级连坐，单文档删字段只影响该文档**：改名字段"**update across all related documents**"；删字段"**deletes it and all its values from all documents**"；而在批量编辑器里删字段"**only deletes the field from this document, not from your knowledge base**"。→ 判据：两个"删除"按钮语义完全不同，删 schema 前必须确认作用域；字段名是小写字母/数字/下划线，改名会打断所有写死旧字段名的过滤条件与外部 API 调用。
- **★批量编辑默认"只补值不改结构"**：`Apply to All Documents` **不勾（默认）= 只更新已含该字段的文档**，勾选才给所有选中文档新增该字段。→ 判据：想让一批新文档获得某字段，必须显式勾选；否则看起来"批量打了标"，实际只覆盖了原本就有该字段的那部分，漏标无声无息。
- **一文档可挂多值，别按单值覆盖处理**：同一字段在一篇文档里可有多个值（Multiple Value 卡片），删除要清空字段或删整张卡片。→ 判据：多值字段用于"一篇多标签"，做统计时按值展开而不是按文档计数，否则分母错。
- **提升层**：工作流（知识库 schema 变更的影响面评估）/ 可复用 Skill（"改元数据前的四项确认"）。触发词：内置元数据默认关闭、生成值不可改、值类型不可迁移、改名全局生效、删字段连值、单文档删字段、Apply to All Documents 默认不勾、Multiple Value。

## r1015A · 知识库能力的隐式前置：缺 pgvector 或 embedding 时整块入口消失，不报错（来源：Activepieces 官方《Agent Knowledge》`activepieces.com/docs/agents/knowledge.md` 2,913B / `78f4d9aeb94c`，2026-12-01 实拉）
- **★知识库区块"不出现"是配置缺失，不是功能下线：pgvector 与 embedding 能力两件缺一即整块隐藏**：原文两件必须就位——**Postgres 要有 `pgvector` 扩展**（Activepieces 启动时若数据库支持会自动装；Cloud 与标准自建镜像已覆盖，**托管 Postgres 不带 pgvector 则知识库完全隐藏**）；**平台要有生成 embedding 的方式**（管理员在 AI Center → Capabilities → Embeddings 配置；未配时若聊天 key 的厂商支持 embedding（OpenAI/Google/Azure/OpenRouter）则借用，否则走 AI credits）。→ 判据：**"找不到入口"先查依赖，不要查版本**——把"向量扩展 + embedding 供给"写进部署自检项；这类能力是隐式门，失败时静默降级为"没有这个功能"，用户侧无从判断。
- **★★指令与知识的边界要按"变更频率 + 读取成本"划，不按内容类型划**：原文给两条硬理由——① **体积**：指令里的全部内容**每次运行都要读**，所以最多几页，且无论相不相关都在拖慢与加价；知识反着来：文件切块建索引，**只有需要时才检索、只取命中的段落**，"三百页政策手册在没被问到之前零成本"。② **新鲜度**：贴在指令里的商品清单一旦变更，就有两份真相且必有一份是错的。→ 一句话口径：**"Instructions are for how to behave. Knowledge is for what's true."** → 判据：**凡"会变的事实"一律外置为可检索知识**，指令只留行为规则；判断一个东西该放哪，先问"它多久变一次"和"是不是每次都该被读到"。**提升层**：工作流/模型（上下文预算）。
- **★文件源 vs 表源按"谁在写"选，不按数据形态选**：文件（PDF/DOCX/TXT/CSV）适合**很少变**的文档、政策、指南，更新方式=重新上传；表适合**持续变**的行数据，由 flow 实时写入，agent 读到的就是当前真相。→ 判据：**已有 flow 在写这份数据，就用表源**——否则要维护一次"重新上传"的人工步骤，而这一步一定会被忘。**提升层**：工具/工作流。
- **知识只声明"能查什么"，"什么时候该查"必须写进指令**：原文示例"**Before answering pricing questions, check the pricing table. Never quote a figure that isn't in it.**"；知识本身不会告诉 agent 何时去查。→ 判据：**接知识库必须同时写"触发条件 + 不许凭记忆回答"两句**，否则 agent 仍会用参数化记忆抢答。**提升层**：可复用 Skill。
- **提升层**：工作流（检索面接入）/ 工具（依赖自检）。触发词：pgvector 缺失知识库隐藏、Embeddings capability、借用聊天 key、instructions vs knowledge、每次运行全量读、三百页零成本、文件源 vs 表源、已有 flow 写数据就用表、Before answering check the table。

## r1016B · 导入的三种失败语义：满则静默截断 · 解析失败整批拒绝 · 模板导入先删后建（来源：Activepieces 官方《Import and export》`activepieces.com/docs/tables/import-export.md` 3,058B / `0aa7f13a3b4b`，2026-12-01 r1016B 实拉；逐串命中 `the remaining rows are dropped without an error, so check the record count afterwards` / `If a CSV can't be parsed, the import fails rather than importing part of it` / `deletes all of its fields and records, then rebuilds it from the file. There's no undo` / `A row whose cells match no column is imported as an empty record`）
- **★同一次导入有两种相反的失败语义：解析不了就整批不导，装不下就静默截断**：解析侧——"**If a CSV can't be parsed, the import fails rather than importing part of it**"；容量侧——表默认 **10,000 条**，"**A file with more rows than the table has room left for still imports, but only up to that limit and the remaining rows are dropped without an error, so check the record count afterwards.**"→ 判据：**"导入成功"必须配一条独立的条数断言**——全有或全无的语义只保护"格式错"，不保护"装不下"；把成功提示当全量落地，是最常见的静默数据丢失。与 kg r955B-4"宁拒不写"互补：那条防坏输入，本条防好输入装不下。
- **★JSON 模板导入已有表 = 先删光字段与记录再按文件重建，且不可撤销；但文件格式不对时"什么都没变"**：原文"**Importing a template into an existing table deletes all of its fields and records, then rebuilds it from the file. There's no undo.**"，配套"**Activepieces checks the file before changing anything. If the file doesn't match the format below, the dialog shows which column or part of the file is wrong and nothing is imported.**"→ 判据：**这是"失败原子、成功破坏"型操作**——校验通过才是危险时刻；执行前必须有一次可回滚的导出，别把"它会先检查"误读成"它会保护我的数据"。
- **★映射键是 `externalId` 不是列名：单元格只在 `fieldId` 命中某列 `externalId` 时才写入，整行都不命中会被导入成一条空记录**：原文"**A cell's value is only imported when its `fieldId` matches a column's `externalId`. A row whose cells match no column is imported as an empty record.**"，并要求"**The table and every column need an `externalId`**"。→ 判据：**导入前先比对"文件里的键"与"表里的稳定键"**——用显示名当映射键，改名一次就全表错位；空记录不是失败信号而是映射失败信号，导入后要查"有没有全空行"。
- **★备份面要分清"平台备份"与"业务副本"：表数据在自家数据库里，跟着实例备份走；定期 CSV 导出是给"最舍不得丢的那几张表"的廉价副本**：原文"**Table data lives in your Activepieces database. If you self-host, it's covered by your normal database backup**"，以及"**A periodic CSV export is a cheap extra copy for the tables you'd hate to lose.**"→ 判据：**备份策略按"恢复粒度"分层**——整库恢复解决实例级灾难，单表 CSV 解决"误删一张表/一次模板导入"，两者不能互相替代。
- **提升层**：工作流（导入验收与回滚）/ 治理（映射键与备份分层）。触发词：满则静默截断、10,000 条上限、解析失败整批拒绝、导入后核对条数、模板导入先删后建不可撤销、校验通过才危险、externalId 映射键、全空行=映射失败、整库备份不替代单表导出。

## r1018A · 检索的双重字符预算与固定查询前置（来源：dify 官方 `build/new-agent/build.md` 22,145B `6abc8dbd5e4b`，2026-12-01 r1018A 一手实拉，逐串命中 `cut to 2,000 characters` / `cut to 12,000 characters` / `Custom query` / `Agent decide`）

- **★单次检索的总量上限才是 Top K 的真实边界：每条截 2,000 字符、一次检索合计截 12,000 字符——调大 Top K 只是把尾部挤掉**：原文机制——**每条命中进 agent 之前被切到 2,000 字符**（parent-child 模式下的父块会因此丢掉后半段）；**一次搜索的所有结果合计切到 12,000 字符**，`Top K` 设得高时**靠后的结果被截断或直接丢弃**。→ 判据：**检索预算是字符账不是条数账**——想要更多覆盖就**缩短 chunk**（chunk 长度对该知识库的所有应用生效），想要不丢尾部就**降 Top K**；"再调大一点"在高 Top K 区间里买到的是半截文本。
- **★查询策略固定就前置成自定义查询，只有问题形态多变才交给 agent 自拟**：两种模式——**Agent decide**：agent 自己判断要不要搜、按对话现写查询，结果以 `knowledge_base_search` 步骤暴露（可展开看它写了什么查询、拿回哪些段落）；**Custom query**：人写死一条查询，**检索在 agent 开始之前就跑完**，因此**列表里不出现这一步**。→ 判据：**查询写法是策略不是执行细节**——退换货政策这类"无论怎么问都查同一处"的场景用前置查询消除每次改写的方差；问题形态真的发散才交给 agent。
- **★知识源的路由说明写"何时该搜、何时不该搜"，不写内容摘要**：官方给的写法是 `Use for questions about employee benefits, leave, and expense policy. Don't use for IT or security questions.`——agent 只能按每个检索项的**名称与描述**挑；把描述写成目录摘要，等于让 agent 自己猜边界。→ 判据：**路由描述回答的是"什么情况下叫我"，不是"我肚子里有什么"**。
- **提升层**：工作流（检索调参与查询策略）/ 可复用 Skill（知识源路由描述写法）。触发词：2,000 字符单条截断、12,000 字符合计截断、Top K 尾部被丢、parent chunk 丢尾巴、缩短 chunk 换覆盖、Agent decide、Custom query 前置、knowledge_base_search 步骤、检索描述写何时用、Don't use for。

## r1018B · 分块的分隔符吃掉正文、全文档父块的双上限（来源：dify 官方 `knowledge/create-knowledge/chunking-and-cleaning-text.md` 6,028B `aa8dcf6fe988` + `knowledge-pipeline/knowledge-pipeline-orchestration.md` 30,751B `386e41de122c`，2026-12-01 r1018B 两个页面分别实拉，逐串命中 `Delimiters are removed during chunking` / `CBACD` / `only the first 10,000 tokens` / `cannot be edited once created`）

- **★分隔符是"被删掉的字符"，不是"被保留的边界"——选文档里不会自然出现的串**：原文例子极短——用 `A` 作分隔符，`CBACD` 被切成 `CB` 与 `CD`，**两个 `A` 都消失了**；官方因此要求"用不会自然出现在文档里的非内容字符"，否则**每次切分都在吃掉正文**。→ 判据：**分隔符先查它在文里出现在哪**——用 `###`、`\n\n` 这类真有语义的串当分隔符，等于把这些标记从知识里抹掉；宁可换成罕用符号，也不要让结构标记充当刀口。
- **★全文档父块有两个硬上限：只处理前 10,000 tokens（超出截断），且父块建好就不可编辑**：`Full Doc` 模式下**整篇文档当唯一父块**，因此**只取前 10,000 tokens、之后的正文被截断**；**父块一旦创建不能改，要改只能重新上传文档**。→ 判据：**整篇当上下文只适合小文档**——超过一万 token 的文档用 Full Doc 等于把后半本扔掉且无法修补；长文档用 Paragraph 父块。
- **★父子分块的取舍被官方写成一句话，可当选型判据**：原文——**小块匹配得准但缺上下文，大块上下文足但匹配精度低**；parent-child 的做法是**用子块匹配、把整个父块作为检索结果返回**，即"检索靠精度、回答靠上下文"。→ 判据：**别在"块大小"这一个旋钮上调来调去**——需要同时要精度与上下文时，答案是两层而不是中间值。
- **★QA 分块是从表格里按列抽问答对，要指定问题列与答案列**：`QA Chunk` 节点输入是单个文件（CSV/Excel），配置项是 **Column number for question / Column number for answer**，输出 `Array[QAChunk]`；适用 FAQ 清单、排班表这类"问答对清晰的表"。→ 判据：**表格型知识不要先转文本再切**——列就是现成的语义边界。
- **提升层**：工作流（分块参数与模式选型）/ 可复用 Skill（分隔符自检、父子层判据）。触发词：分隔符被删除、CBACD 切成 CB CD、非内容字符、Full Doc 只处理前 10,000 tokens、父块不可编辑须重传、小块精度大块上下文、子块匹配父块作答、QA Chunk 按列抽、Column number for question。

## r1018C · 子块当检索钩子、编辑的非对称传播、文档三态（来源：dify 官方 `knowledge/manage-knowledge/maintain-knowledge-documents.md` 7,100B `8dec694f93c5`，2026-12-01 r1018C 一手实拉，逐串命中 `editing a child chunk does not update its parent` / `choose to regenerate its child chunks` / `Disabled chunks cannot be edited` / `Archive a document`）

- **★子块可以不当"小块"用，而当父块的检索钩子——因为改子块不会回写父块**：原文——父子模式下**改父块时可以选择是否重生成子块**，而**改子块不会更新父块**；官方因此建议把子块改写成**关键词、摘要或常见用户提问**（如父块讲 LED 指示灯，子块写成 `blinking light, won't turn on, red light, connection error` / `What does a solid red light mean?`），让子块承担"语义标签/检索提示"的职责。→ 判据：**检索单元与阅读单元可以不同**——子块是**索引**，父块是**答案**；照文档原句切子块等于浪费了这层可编辑性。**提升层**：工作流（父子库调优）/ 可复用 Skill（钩子写法）。
- **★编辑传播是单向的：父改子可选重生成，子改父永不更新**：同一段落里两个方向的语义不对称——**父块编辑**有"重生成子块 / 保持子块不变"二选；**子块编辑**则**绝不回写父块**。→ 判据：**双层结构里"改哪层"决定"另一层会不会过期"**——改父不改子，子块仍指向旧语义；改子只影响召回不影响答案；知道方向才谈一致性。**提升层**：工作流（双层维护顺序）。
- **★文档生命周期是三态不是两态：禁用可逆但禁用块不可编辑，归档只读可随时恢复，删除不可撤销**：原文——`Enable/Disable` **临时**加入或排除检索，**被禁用的 chunk 不能编辑**；`Archive` 把"不再需要检索但仍想保留"的文档转只读、可随时 unarchive；`Delete` **永久删除且不可撤销**。→ 判据：**"不想用"有三种程度**——暂时不用用禁用、留档用归档、真不要才删；把归档当删除或把删除当禁用，都是拿不可逆操作换省事。**提升层**：工作流（知识库生命周期治理）。
- **★Economical 索引下关键词是手工可编辑的检索入口，每块最多 10 个**：原文——`Add / Edit / Delete Keywords` 可以为 chunk **增改关键词（最多 10 个）以提升可检索性**，**只在 Economical 索引法的知识库里可用**。→ 判据：**低成本的索引方式省掉的是模型不是人**——省了 embedding，就要人工补关键词；不补，召回就退化成纯字面。**提升层**：工具（Economical 补关键词）。
- **提升层**：工作流（父子库调优、生命周期三态）/ 可复用 Skill（子块钩子写法）。触发词：子块当检索钩子、改子块不回写父块、父块可选重生成子块、单向下行传播、子块写成关键词摘要问句、禁用块不可编辑、归档只读可恢复、删除不可撤销、Economical 手工关键词 10 个。

## r1019A · 多库检索的三个前置条件（来源：dify 官方 `knowledge/integrate-knowledge-within-application.md` 13,202B `68cefee5058d`，2026-12-01 r1019A 一手实拉，逐串命中 `only common metadata fields are shown` / `embedding models ... are inconsistent` / `automatically adjusts the number of chunks`）

- **★加权融合的前提是向量空间同构：多库 embedding 模型不一致时不是"效果差"，而是 Weight Score 直接不可调**：原文——引用多个知识库且 embedding 模型不一致会弹提示"to avoid conflicts in retrieval content"，处置只有两条：统一各库检索设置，或在 Model Provider 里启用 Rerank 模型。且 **Economical 索引的库在多路召回里根本不出现 Weight Score 选项**，只有 Rerank。→ 判据：**混合检索的"权重滑杆"是同一嵌入空间的产物**；要做跨库加权，先统一 embedding（或统一索引档），否则只能付 Rerank 的钱。这条把"为什么我的权重调节灰掉了"从玄学变成可判定。
- **★选多个库时元数据过滤只能看到公共字段：可选字段是交集不是并集**：原文——"When multiple knowledge bases are selected, only common metadata fields are shown in the list."。→ 判据：**想按某库独有字段过滤，就必须只选那个库**（拆成两次检索再合并），别指望在一个多库节点里写全量条件；建库时把要过滤的字段名在库间对齐，等于提前买下"能联合过滤"的能力。
- **★过滤值大小写敏感且要求精确匹配，时间字段只能比常量不能比变量**：原文——"Filter values are case-sensitive and require exact matches. Example: a filter `starts with "App"` or `contains "App"` will match "Apple" but not "apple" or "APPLE"."；时间类字段只能过滤常量（日期选择器）。→ 判据：**入库时就把可过滤字段规范化成统一大小写**（如统一小写 + 固定分隔符），否则 `contains` 会在真实数据上静默漏召回；需要"按运行时日期过滤"的，改用变量在应用层预筛，不要指望元数据过滤器。
- **★TopK 不是纯人工参数：它会按所选模型的上下文窗口自动收缩**：原文——TopK "also automatically adjusts the number of chunks based on the chosen model's context window"，默认 3；Score Threshold 默认 0.5。→ 判据：**"我设了 TopK=10 却只回来 4 条"通常是窗口挤压而非检索失败**；调大 TopK 前先看模型窗口，压测时以实际返回条数为准而不是配置值。
- **提升层**：工作流（多库检索的可调性前提）/ 工具（元数据过滤的精确性边界）。触发词：embedding models inconsistent、Weight Score 不可调、Economical 无权重、only common metadata fields、交集、case-sensitive、starts with App 不匹配 apple、时间字段只能常量、automatically adjusts TopK、context window。

## r1019C · 检索测试页的两个陷阱：调参不落盘、测试与生产共用一条记录流（来源：dify 官方 `knowledge/test-retrieval.md` 1,257B `eab95147e030`，2026-12-01 r1019C 一手实拉，逐串命中 `Retrieval settings adjusted here are temporary and only apply to the current test session` / `Test retrievals and regular retrievals share the same API endpoint`）

- **★测试页上调的检索参数是"当前测试会话"的，不会写回知识库或应用**：原文——"Retrieval settings adjusted here are temporary and only apply to the current test session."。→ 判据：**在测试页调出好效果 ≠ 生产已生效**——调参必须回到应用的实际检索设置里再存一次；报告"已把 TopK 调到 5"时要说清是测试态还是持久态，这是最容易假交付的一处。
- **★测试流量与生产流量共用同一个检索端点、共用同一份 Records 日志**：原文——"The **Records** section logs all retrieval events... including queries tested directly on the Retrieval Testing page [and] retrieval requests made by any linked app—whether during test runs or in production"；"Test retrievals and regular retrievals share the same API endpoint."。→ 判据：**看日志排障前先区分来源**——Records 里混着你的调试查询和真实用户查询，直接统计"命中率"会把测试样本算进生产；要么在查询上带可识别前缀，要么按时间窗切开。
- **提升层**：工作流（调参的持久化确认）/ 工具（日志来源区分）。触发词：temporary and only apply to the current test session、Retrieval Testing、Records、share the same API endpoint、调参未落盘、测试污染日志。

## r1021A · 分块级图片的三个上限与一条"URL 可删"结论（来源：dify 官方 `self-host/use-dify/knowledge/knowledge-pipeline/knowledge-pipeline-orchestration.md` 30,751B `386e41de122c`，2026-12-02 r1021A 一手实拉，逐串命中 `Each chunk supports up to 10 image attachments` / `you can safely remove these URLs` / `marked with a **Vision** icon`）

- **★图片挂在 chunk 上而不是文档上：每块最多 10 张，超出部分直接不抽；解析器没抽到图时，会退化为按 Markdown 图片语法抓 JPG/JPEG/PNG/GIF 且 <2 MB 的可访问 URL 图**：原文——"Each chunk supports up to 10 image attachments; images beyond this limit will not be extracted. If no images are extracted by the selected processor, Dify will automatically extract JPG, JPEG, PNG, and GIF images under 2 MB that are referenced via accessible URLs using the following Markdown syntax"。上限可用 `ATTACHMENT_IMAGE_FILE_SIZE_LIMIT`、`SINGLE_CHUNK_ATTACHMENT_LIMIT` 调。→ 判据：**图片型知识库的召回单位是"块"，不是"篇"**——一篇 40 图的说明书，超出 10 张的部分静默丢失；要么调上限，要么按图切块。
- **★chunk 文本里的图片 URL 可以安全删除，不影响已抽出的图；但图只有配了带 Vision 标记的多模态嵌入模型才会被嵌入索引**：原文——"URLs of extracted images remain in the chunk text, but you can safely remove these URLs to keep the text clean—this won't affect the extracted images."；"If you select a multimodal embedding model (marked with a **Vision** icon) in index settings, the extracted images will also be embedded and indexed for retrieval."。→ 判据：**"抽到图"和"图能被检索"是两件事**——纯文本嵌入模型下，图只是随块顺带返回的附件，按图找内容一定找不到；清理文本里的 URL 是安全的减噪动作，可以放心做。
- **提升层**：工作流（图片知识库的切块与索引验收）/ 工具（ATTACHMENT_IMAGE_FILE_SIZE_LIMIT、SINGLE_CHUNK_ATTACHMENT_LIMIT、Vision 嵌入模型）。触发词：chunk 10 张图、图超出不抽取、2 MB 兜底抽图、Markdown 图片语法、图 URL 可删、Vision 图标、多模态嵌入才索引图。

## r1023C · 技能导入的供应链三态与作用域迁移的可达性校验（来源：n8n Docs《Skills》38,179B / `21df7f3fc8ee`，2026-12-02 r1023C 本轮实拉；逐串命中 `n8n sorts them into the Warning, Passed, and Blocked tabs` / `n8n checks the skills again when you import them` / `n8n refuses the move`）

- **★导入审查分三态，且只有两态可由人推进**：**Passed**=检查无问题；**Warning**=需人先读（新域名链接、隐藏 Unicode 字符等），读完确认可导入；**Blocked**=不可导入且**无人可覆盖**，原因只有三种——安全检查拦截、同 scope 已有同名技能、`SKILL.md` 读不出来。→ 判据：**"警告"与"阻断"必须分开设计**——把可判断的风险交给人（附具体理由），把确定不可接受的风险做成硬门；若把一切都降级成 warning，"人工确认"会退化成一路点过。
- **★评审与导入之间要重跑一次检查：评审后被改动的技能若不再通过，就不导入并说明原因**：原文 `n8n checks the skills again when you import them. If a skill changed in GitHub after the review step and no longer passes, n8n leaves it out and tells you why.`。→ 判据：**内容审查存在 TOCTOU 窗口**——"我审过的那份"和"我要装的那份"之间隔着一个可变仓库；正确做法是**在落盘前对同一份字节再校验一次**，而不是信任上一次的结论。这条同样适用于从远端拉规则/提示词/配置文件的场景。
- **★作用域迁移要先查"引用方能不能到达新作用域"：到不了就拒绝迁移**：原文 `If an agent that uses the skill can't reach the new scope, n8n refuses the move.`；且迁移需要**原作用域的删除权限**（迁移等于从原处移除）。→ 判据：**资产搬家是"双向可达性"问题**——只看"目标处放得下"不够，还要看"用它的人够不够得着"；共享范围收窄（global→project、project→personal）是最容易打断依赖的一次迁移，必须先列引用方再动。
- **★发现规则会静默改变"哪些技能存在"：最多下探 8 层、最多列 200 个、跳过 `node_modules`/`.git`/`vendor`/`third_party`，且嵌套技能归外层**：原文 `n8n reads every folder with a SKILL.md file, up to 8 folders below the link. It lists at most 200 skills... A skill folder inside another skill folder belongs to the outer skill.`；链接只认 `https://github.com/` 的分支/目录/单文件，**tag 与 commit 链接不生效**。→ 判据：**仓库布局要平铺、技能目录不要套娃**——嵌套的内层技能不会被单独识别；超过 200 个要给出目录级链接；"钉版本"不能靠 tag 链接，只能靠导入后快照 + 更新评审。
- **提升层**：工作流（导入审查与迁移前置检查）/ 可复用 Skill（供应链三态、TOCTOU 重校验）。触发词：Passed Warning Blocked、Blocked 不可覆盖、导入时重检、评审后仓库变了、作用域迁移、引用方够不着就拒绝、迁移需原处删除权、8 层 200 个、跳过 node_modules、嵌套技能归外层、tag 链接不生效。

## r1063C · 记忆写入是"就地改 bullet"，不是追加日志：只两条 section、只写纯条目（来源：同上 `continual-learning/README.md`；逐串命中 `Reading existing AGENTS.md first and updating matching bullets in place` / `Processing only new or changed transcript files` / `Writing plain bullet points only (no evidence/confidence metadata)` / `The memory updater writes only: ## Learned User Preferences / ## Learned Workspace Facts` / `Each item is a plain bullet point`）
- **★先读旧文件，再改"匹配的那条"**：更新前读现有内容，命中同一事实就**原地改写**，不是末尾再追加一条。→ 判据：**追加式记忆必然长出互相矛盾的重复条目**；判断"这条是否已存在"要发生在写入之前，而不是写入后靠人去合并。
- **★输出面收敛成两个固定 section**：只写 `Learned User Preferences` 与 `Learned Workspace Facts`，每项一条纯 bullet。→ 判据：**分类少而稳定，检索才可预测**；每来一类信息就开新 section，最终没人知道该去哪找。
- **★不写 evidence/confidence 元数据**：条目就是一句可执行的事实，不附来源、不附置信度。→ 判据：**元数据会让记忆文件变成审计日志**——长期维护时没人清理，真正要用的那句话被埋在括号里；来源追溯放在留痕文件，不放在记忆条目里。
- **提升层**：可复用 Skill（记忆写入）/ 工作流（增量合并）。触发词：updating matching bullets in place、only new or changed transcripts、plain bullet points only、no evidence/confidence metadata、two fixed sections。

## r1064C · 能力扩充由"覆盖率落差"驱动：refine 反复跑、每次增量且非破坏（来源：同上 `CLI-Anything/README.md`；逐串命中 `The refine command performs gap analysis between the software's full capabilities and current CLI coverage, then implements new commands, tests, and documentation for the identified gaps` / `You can run it multiple times to steadily expand coverage — each run is incremental and non-destructive` / `Broad refinement — agent analyzes gaps across all capabilities` / `Focused refinement — target a specific functionality area`）
- **★扩充的输入是"全量能力 vs 当前覆盖"的差集**，不是拍脑袋列的新需求；差集里挑出来的每一项都要补三件：命令、测试、文档。→ 判据：**没有覆盖基线就没有"缺什么"**——先有一份能力清单，才能把"想加"变成"确实缺"。
- **★refine 可重复跑，且每次必须是非破坏的**：已有命令的行为不被改写，只增不改。→ 判据：**迭代式扩充的前提是"上一轮的结果仍然有效"**；一次 refine 顺手重构旧命令，调用方就被迫跟着改。
- **★支持广域与定点两种粒度**：不带焦点=全能力扫差集；带焦点=只补某一功能区。→ 判据：**广度与深度要能分开调用**；永远全量扫，成本高到没人跑第二次。
- **提升层**：工作流（覆盖驱动的迭代）/ 可复用 Skill（差集清单）。触发词：gap analysis、full capabilities vs current coverage、incremental and non-destructive、broad refinement、focused refinement、run it multiple times。

## r1070C · 记忆库要有硬上限与水位线：12 条封顶、按 mtime 增量、零变更也推进索引（来源：GitHub `cursor/plugins`·`continual-learning/agents/agents-memory-updater.md` 1,811B / `93dfb244f173`，2026-12-04 r1070C 一手 raw 实拉；逐串命中 `keep each learned section to at most 12 bullets` / `deduplicate semantically similar bullets` / `Inspect only transcript files ... that are new or have newer mtimes than the index` / `If the merge produces no AGENTS.md changes, leave AGENTS.md unchanged but still refresh the index` / `remove entries for files that no longer exist` / `If no meaningful updates exist, respond exactly: No high-signal memory updates.` / `Exclude secrets, private data, one-off instructions, and transient details`）

- **★每个记忆 section 硬上限 12 条，到顶先语义合并再新增**：上限不是排版建议，是**强制合并触发器**——第 13 条进来时必须先找语义相近的旧条目合并，而不是开新行。→ 判据：**没有上限的记忆文件只会增长，不会变得更可用**；12 条以内还能整体读完并发现矛盾，超过就只能靠检索碰运气。**提升层**：工作流 / 可复用 Skill（记忆治理）。
- **★增量靠 mtime 水位线，零变更也要推进索引**：只处理"新文件或 mtime 晚于索引"的记录；本轮没有产出时不动正文，但仍刷新索引，并删掉已不存在文件的索引项。→ 判据：**不推进水位=下轮把同一批记录再扫一遍**；索引里留着已删除文件，下次会去读一个不存在的路径。**提升层**：工具（增量索引）/ 工作流。
- **★"没有值得记的"要显式输出固定结论，且先排除四类噪声**：无高信号时只回 `No high-signal memory updates.`；写入前排除密钥/隐私、一次性指令、瞬时细节。→ 判据：**沉默会被误读成"忘了写"，硬凑一条又污染记忆**——固定结论让"本轮无更新"也成为可核对的事实；四类噪声是"看起来像记忆、实际不能复用"的主要来源。**提升层**：工作流 / 可复用 Skill（写入边界）。
- **提升层**：工作流（增量与合并）/ 工具（mtime 索引）/ 可复用 Skill（记忆写入边界）。触发词：at most 12 bullets、semantic dedupe、newer mtime、refresh the index、remove entries for files that no longer exist、No high-signal memory updates、exclude one-off instructions。

## r1071C · 引用解析键与展示名必须分离（来源：GitHub `obsidianmd/obsidian-skills`·`plugins/obsidian/skills/obsidian-markdown/SKILL.md` 6,120B / `f1c4ff5257d3`，2026-12-04 r1071C 实拉；逐串命中 `Links resolve by file name, not by the aliases property.` / `A bare [[Alias]] stays unresolved; write [[Note|Alias]] to show an alias.` / `Obsidian tracks renames automatically`）

- **★引用按唯一键解析，别名只负责显示**：内部链接以文件名（唯一键）解析，`aliases` 只进入建议列表与展示；写 `[[Alias]]` 会悬空，必须 `[[真实文件名|别名]]`。→ 判据：**把展示名当解析键，改标题或换语言就断链**；键与名分离后，重命名可由系统统一改写，展示还能本地化。**提升层**：工作流（引用完整性）/ 可复用 Skill（知识库规范）。
- **★迁移知识库先查"悬空链接"而不是先搬文件**：搬迁/改名/翻译前跑一次解析检查，列出未解析引用与孤立页；先修键，再动结构。→ 判据：**结构迁移最贵的不是复制，是事后发现一半链接指空**；解析检查是迁移的准入条件。**提升层**：工具（链接检查）/ 工作流（迁移门）。
- **提升层**：工作流（引用完整性/迁移门）/ 可复用 Skill（键名分离规范）。触发词：resolve by file name、aliases not links、[[Note|Alias]]、dangling wikilink、rename tracked。

## r1088C · 技能库冲突在触发面不在内容：单层单 owner · 转发桩 · 按面升级 · 可拒绝硬门（来源：GitHub `bishalu/agent-skill-stack`·`README.md` 15,722B `d660a049aaa2`，2026-12-05 r1088C 本轮 raw 实拉；逐串命中 `exactly one workflow owns each phase` / `a plain "review this PR" can wake three reviewers at once, each starting its own loop over the same diff` / `The fix is routing metadata` / `a code-review stub that forwards to ce-code-review` / `Payments sits on the list of surfaces that trigger escalation` / `refuses a run whose prompt lacks the CE block` / `until you write the commit you reviewed yourself into ~/agent-sandbox/runs/<id>/host-reviewed`；全库「触发词重叠 / 转发桩 / host-reviewed」0 命中；与 §weak routing metadata 分工——那条管单技能元数据质量，本条管多库并存时的触发面治理）

- **★多库并存的冲突不在正文相似度，在触发面重叠**：七个独立集合里，九个工作流都宣称自己处理"review this PR"——并排装好后一句普通请求同时唤醒三个审查者，各自把同一个 diff 从头跑一遍。判据：**查重先查 description 的触发词/触发场景是否撞车，不是先比正文**；装库前做"一句话唤醒测试"：同一句口头指令（review this PR / 排查这个 bug / 做个计划）分别试，命中 >1 就是冲突。
- **★治理只动两个字段，从一处下发，并留下"被替换的上游原文"**：不 fork、不改别人正文，只在 build time 改 `description`（收窄触发面）与 `disable-model-invocation`（关掉自动触发），所有改动集中在清单文件里逐条记录 replaced upstream text。判据：**治理必须可回答"这条触发词原来是什么"**——没有变更账本，下次升级上游就会把收窄悄悄冲掉；改动面越小，越能跟上游同步。
- **★分层所有权：一层一个 owner，默认 owner 宽、专家窄**：生命周期层 38 个技能原样装（默认 owner，触发词故意宽），其余 26 个收窄；每层（生命周期/方法论/前端/安全/基础设施/工具）只留一个入口。判据：**层内多个 owner = 必然抢触发**——先定"这一层归谁"，再谈这一层能干什么；默认 owner 宽是为了兜底，专家窄是为了只在证据出现时进场。
- **★别名入口用转发桩，不复制实现**：`code-review` 只留一个桩，转发到 `ce-code-review`，让"按名字调用"的旧步骤落到唯一 owner。判据：**同名能力不要并存两份实现**——桩保证"名字稳定、实现单点"；复制一份当兼容层，等于制造第二个漂移源。
- **★升级按业务面，不按关键词**：改支付/退款/扣款的代码会自动升级到安全专家（提示里没有 security 字样也触发），而"改个字符串 typo"不触发任何技能。判据：**升级表写"面"不写"词"**——词表漏词就是漏审，词表过宽就是噪音；把"哪些业务面天然高风险"列成面清单，命中面即升级，与措辞无关。
- **★治理要有一个真能拒绝的硬门，且默认 opt-in**：唯一能拒绝命令的是 `PreToolUse` 钩子——拒绝缺生命周期块的运行、拒绝挂载整个 `~/.aws`、拒绝向仍在运行的沙箱 exec、拒绝在记录缺少实现 owner 与 `ce-code-review` 时落分支；人工复核过要写 `host-reviewed` 文件才放行。判据：**"人已复核"必须是文件证据，不是口头声明**；硬门默认关闭（显式注册才启用），但一旦启用就拦在动作之前，不靠事后审计。
- **提升层**：可复用 Skill（库级路由治理）/ 工作流（唤醒测试、升级面清单、落地前硬门）。触发词：触发面重叠、一句话唤醒三个审查者、routing metadata、单层单 owner、默认 owner 宽专家窄、转发桩、stub forwards、按业务面升级、payments 面、host-reviewed、PreToolUse 硬门、opt-in 钩子、变更账本。

## r1089B · 多安装并存时，更新器只动"归它管且可证明未改"的那一份（来源：GitHub `M1chlCZ/skill-updater`·`README.md` 10,179B / `17629634bc1c`，2026-12-05 r1089B 本轮 raw 实拉；逐串命中 `If a name matches multiple installations, the text command lists the paths` / `Rerun it with --path /path/from/the/list to pick one` / `A targeted text update stops if the checkout is shared or incoming changes touch files outside the selected skill` / `Targeted updates also stop when the selected folder or checkout overlaps a separate installation outside its scope` / `Local edits stay in place` / `Skillup leaves the ambiguous shared install alone` / `It skips pins, separate agent copies, symlinked canonical targets, Git trees it can't reconstruct, and trees with symlinks or submodules` / `It keeps the old folder until it saves the lockfile. If saving fails, skillup restores the old folder` / `an existing ~/.skillup.lock directory blocks another apply`）
- **★同名多安装先消歧到路径，再谈更新**：一个名字命中多处时，工具只列全部路径要求 `--path` 指定其一。→ 判据：**批量更新前先产出"名字 → 绝对路径"的唯一映射**；名字歧义时 fail-closed 列全，不做"取第一个"的隐式选择——按名字更新的实际写入目标可能根本不是你看到的那份。**提升层**：工作流（更新前置解析）。
- **★定向更新的写入面不得溢出它自己的 scope**：共享检出、改动触及所选技能之外的文件、所选目录与 scope 外的另一安装重叠，三种情况都必须中止。→ 判据：**"只更新这个技能"是写入范围承诺，不是过滤条件**；共享检出下更新一个等于动全部，宁可停下让人选撤销或整体升级。**提升层**：工具（写入边界）。
- **★只处理"归它管"的安装，其余跳过并给理由**：固定版本（pins）、各 agent 的独立副本、符号链接的规范目标、无法重建的 Git 树、含 submodule/symlink 的树，以及由其他安装器托管的安装一律不碰；本地改动原位保留。→ 判据：**更新权来自"可证明的归属"，不是"扫到了文件夹"**；多安装器共存时把别人的安装当自己的，是数据损坏的常见起点。**提升层**：工作流（多工具共存）。
- **★共享账本里的歧义记录不猜**：当共享 v3 锁的某条记录与另一个同名安装匹配时，工具"leaves the ambiguous shared install alone"。→ 判据：**账本歧义的正确处置是保留原状并报告**，猜一个 owner 去更新会把两套安装写成互相覆盖。**提升层**：模型（歧义处理）。
- **★并发互斥、失败回滚、中断有恢复路径**：先准备新文件 → 换成仅本用户可访问的目录 → 旧目录保留到 lockfile 写成功，写失败则恢复旧目录；`~/.skillup.lock` 目录存在时阻断第二次 apply，强制中断后先到 staging 目录确认有无 `old` 备份，再决定清锁。→ 判据：**"更新完成"以账本落盘为准，不以文件换好为准**；锁不是防重复点击的礼貌，是防两个进程各写一半的必需。**提升层**：工具（事务语义）。
- **★建立追踪关系前先验证内容与来源一致**：链接来源时校验安装文件与仓库（含旧 revision）逐份匹配，且同一目录名只允许唯一匹配才写入 `sources.json`。→ 判据：**先证明"这份就是那个仓库的"，再谈以后能不能更新**；来源记录错了，后续每次"更新"都是在覆盖一份来路不明的副本。**提升层**：工作流（供应链完整性）。
- **提升层**：工作流 / 工具 / 模型。触发词：同名多安装、--path 消歧、定向更新越界、shared checkout、本地改动保留、跳过 pins/symlink/submodule、lockfile 回滚、skillup 锁目录、来源验证 sources.json。

## r1104B · 知识条目要记"被采用/被证伪/无人用"，证伪是健康信号；不会出错的结论=没人检验过（来源：raw.githubusercontent.com/benxgao/flow-trail/main/README.md 14,082B `7170e4a38d1b`，2026-12-05 r1104B 一手 raw 实拉；逐串命中 `applied` / `falsified` / `no row at all` / `falsified ... is not a defect report; it is the moment a claim stopped being able to waste an afternoon` / `A finding that cannot go wrong is a finding nobody checked` / `usage.md`）

- **★每条知识/结论都要有使用台账，至少四态：applied（有人读了并因此改了做法）/ falsified（有人依赖后发现有误或已过期）/ 无记录（没人用过）/ 所在区域被改动次数（它被读到的机会）**：→ 判据：**"写过"不等于"有用"**——无记录有两种完全相反的病因：内容没用，或根本找不到，修法一个该删一个该加索引；不分开就只会一刀切地扩容。`falsified` 被误读为缺陷报告，其实它是**唯一证明有人真检验过的信号**，比一百条"看起来对"更有价值。→ **提升层**：工作流（知识使用台账）/ 可复用 Skill（条目生命周期）。触发词：applied、falsified、无记录、usage.md、被采用、被证伪、找不到 vs 没用。
- **★一条永远不会出错的结论，等于没人检验过；知识条目要么能写出"什么情况下它错"，要么降级为待验证**：原文的判据是 `A finding that cannot go wrong is a finding nobody checked`。→ 判据：**不可证伪的表述无法被维护，也无法被信任**——"要注意沟通"永远不会错，因此永远不会有用；入库门槛应是"能说出反例/失效条件"，说不出就标 ASSUMPTION 并挂复核日期（与 ed 四类证据标签同源）。与 §r1103B unobserved 剪枝的分工：那条管"长期没被观测到的规则"可剪，本条管**入库时就要能写出失效条件**。→ **提升层**：可复用 Skill（入库判据）/ 模型（可证伪性）。触发词：不可证伪、不会出错、没人检验、失效条件、降级待验证、反例。

## r1107A · 知识型技能固定五件套，产物要"结构而非摘要"（来源：raw.githubusercontent.com/virgiliojr94/book-to-skill/master/README.md 19,536B `fd01c22f74b5`，2026-12-05 r1107A 一手 raw 实拉；逐串命中 `Structure, not a summary` / `frameworks, decision rules, anti-patterns, and per-chapter files` / 产物表 `SKILL.md`=Core mental models + chapter index、`glossary.md`、`patterns.md`、`cheatsheet.md`）
- **★一本书/一套文档转技能，只产五件：`SKILL.md` 放核心心智模型 + 章节索引；`chapters/chNN-*.md` 一章一文件按需加载；`glossary.md` 术语按字母序带章节回指；`patterns.md` 技法/算法/设计模式；`cheatsheet.md` 决策表与快查规则**。判断标准是"结构而非摘要"：每章抽的是框架、决策规则、反模式，不是段落缩写。
- **★章节文件不在激活预算内**：只有被问到时才读对应章，所以技能可以收一整本书而不撑爆上下文；索引（章节标题+一句主旨）是唯一常驻部分。
- **提升层**：可复用 Skill（知识资产的组织骨架）。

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
## r1121B · 共享知识的四个面：挂载层级定可见性、checkpoint 与 store 分工、写入即合并、记录级来源门（来源：CrewAI《Knowledge》/《Memory》+ LangGraph《Memory》/《Persistence》+ Dify《Retrieval Test》+ Claude Code《Memory》+ LlamaIndex《Metadata Extraction》/《Document Management》+ OpenAI Agents《Sessions》+ agentskills.io《Specification》，2026-12-06 r1121B 十站逐站实拉；逐串命中 `Crew level knowledge sources will be used by all agents in the crew` / `Agent level knowledge sources will be used by the specific agent` / `Each can use different embedding providers` / `every subgraph manages its own checkpoint namespace` / `use shared state via Store for data that needs to cross graph boundaries` / `Keep thread_id values under 255 characters` / `MemorySaver ... InMemorySaver store checkpoints in RAM` / `consolidation_threshold` / `batch_dedup_threshold` / `private=True` / `include_private=True` / `QuestionsAnsweredExtractor` / `prev_section_summary` / `refresh_ref_docs` / `queried shorter than query_analysis_threshold`）

多 agent 共享一份知识库，问题不在"存进去"，在**谁看得见、写重了怎么办、跨 agent 的状态放哪**。四条按读—写—存—隔离排。

1. **★知识挂在哪一层就是哪一层的可见性**：CrewAI 的知识源可挂在 crew 或 agent 上——`Crew level ... will be used by all agents`，`Agent level ... by the specific agent`，且每个 agent 可以配不同 embedding provider；预加载知识后 agent 不需要再带检索工具。→ 公共规范挂 crew 层，岗位私有资料挂 agent 层；不要把全库一律设成 crew 级再靠提示词叮嘱"只查你相关的"。**提升层：工作流/安全**。
2. **★子图之间的状态默认互相看不见**：LangGraph 的 checkpointer 存"单线程的图状态快照"（续话、human-in-the-loop、时间旅行、容错），store 存"跨线程的应用数据"（偏好、事实、共享知识）；坑是 `every subgraph manages its own checkpoint namespace`，子图改了状态父图不会立刻看到，跨图共享必须走 store 或显式写父 checkpoint。另有三条运维硬限：`thread_id` 超过 255 字符直接数据库报错；`MemorySaver`/`InMemorySaver` 只在内存、重启即失；checkpoint 会无界增长，要设保留策略定期清。→ 多 agent 编排里"共享事实"一律进 store，别假设父图能读到子图 state。**提升层：工具/架构**。
3. **★写入端就要合并，不靠事后清理**：CrewAI 记忆编码时对相似度超过 `consolidation_threshold`（默认 0.85）的记录让 LLM 在 keep / update / delete / insert_new 四者中选；同一批 `remember_many()` 内部再按 cosine ≥ `batch_dedup_threshold`（默认 0.98）静默丢弃后者，纯向量计算、不调模型。→ 多 agent 并行写同一知识库时，先在写入路径做"批次内精确去重 + 跨批合并判定"，否则重复条目会指数堆积后再也理不清。**提升层：工作流/工具**。
4. **★隔离有两级：scope 管检索范围，source/private 管记录可见性**：每条记忆可带 `source`（`user:alice` / `admin` / `agent:debugger`）用于溯源，也可标 `private=True`——只有同 source 的 recall 能看到，`include_private=True` 是管理面开关。→ scope 解决"我不去搜别人那片"，private 解决"就算搜到了也不给看"；跨 agent 共享库两个都要设，只设 scope 等于靠自觉。**提升层：安全**。
5. **★chunk 缺上下文要在写入期补，不要指望检索期猜**：LlamaIndex 的元数据抽取链给每个节点加 `questions_this_excerpt_can_answer`（QuestionsAnsweredExtractor）、`section_summary` 与 `prev_section_summary`（SummaryExtractor）、标题与关键词、实体；目的就是 `disambiguate similar-looking passages`。→ 长文档切片后语义不完整时，在入库管道里补"这节能回答什么问题 + 前节摘要"，检索命中率比调 TopK 更直接。**提升层：模型/工具**。
6. **★更新按稳定 doc id 做增量，让系统告诉你哪些真变了**：LlamaIndex 的 `refresh_ref_docs()` 只更新 doc id 相同但正文变了的文档、库里没有的直接插入，并返回布尔列表标明哪些被刷新；`delete_from_docstore=False` 时节点仍可能被别的索引共用。→ 知识库例行更新用稳定 id + refresh，读返回值确认命中，不要整库重建；删除前先查该 doc 是否被多索引共享。**提升层：工具/工作流**。
7. **★检索调参分两种：会话语义与永久语义**：Dify 的检索测试里改 TopK/Score 只对当前测试会话生效，要永久生效必须进"知识库设置 > 检索设置"；TopK 太小漏召回、太大引入低相关；Score 阈值同理反向。另 CrewAI 对短查询有 `query_analysis_threshold`（默认 200 字符）直接跳过 LLM 查询改写，深检索用 `confidence_threshold_high=0.9 / low=0.4` 与 `exploration_budget=2` 控制是否再探。→ 调参前先明确改的是"这次调试"还是"线上默认"，短查询别浪费一次模型调用。**提升层：工作流**。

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
## r1088C · 技能库冲突在触发面不在内容：单层单 owner · 转发桩 · 按面升级 · 可拒绝硬门（来源：GitHub `bishalu/agent-skill-stack`·`README.md` 15,722B `d660a049aaa2`，2026-12-05 r1088C 本轮 raw 实拉；逐串命中 `exactly one workflow owns each phase` / `a plain "review this PR" can wake three reviewers at once, each starting its own loop over the same diff` / `The fix is routing metadata` / `a code-review stub that forwards to ce-code-review` / `Payments sits on the list of surfaces that trigger escalation` / `refuses a run whose prompt lacks the CE block` / `until you write the commit you reviewed yourself into ~/agent-sandbox/runs/<id>/host-reviewed`；全库「触发词重叠 / 转发桩 / host-reviewed」0 命中；与 §weak routing metadata 分工——那条管单技能元数据质量，本条管多库并存时的触发面治理）（全文见 references/knowledge-base.md）
## r1104B · 知识条目要记"被采用/被证伪/无人用"，证伪是健康信号；不会出错的结论=没人检验过（来源：raw.githubusercontent.com/benxgao/flow-trail/main/README.md 14,082B `7170e4a38d1b`，2026-12-05 r1104B 一手 raw 实拉；逐串命中 `applied` / `falsified` / `no row at all` / `falsified ... is not a defect report; it is the moment a claim stopped being able to waste an afternoon` / `A finding that cannot go wrong is a finding nobody checked` / `usage.md`）（全文见 references/knowledge-base.md）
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
## r1130C · 检索参数是两道串联的闸：库级先截池、节点级只能重排；多模态库缺多模态 rerank 会整批丢图（来源：docs.dify.ai/en/guides/workflow/node/knowledge-retrieval 2026-12-06 r1130C 实拉；逐串命中 `two consecutive filters` / `initial pool of results` / `further rerank` / `Weighted Score` / `multimodal rerank model` / `excluded from reranking`）（全文见 references/knowledge-base.md）
## r1134B · 动作敏感记忆：记行动边界、条件与有效期（来源：OpenClaw《Memory overview》，2026-12-06 实拉）（全文见 references/knowledge-base.md）

## r1175A-1 · 换模型不等于重建索引：推理模型只影响新文档，嵌入模型才全量重算并计费（来源：docs.dify.ai `en/cloud/use-dify/knowledge-base/retrieval-settings` 179,607B，2026-12-08 r1175A 本轮实拉；逐串命中 `Changing it costs no tokens` / `documents already indexed keep what the previous model built` / `click Re-index on it` / `Changing it regenerates vectors for every document and costs tokens` / `Adjust one setting at a time and retest`）

- **两档成本要分开报账**：推理模型（负责按语义切 section、写摘要、建知识图）换掉**不花 token**，已索引文档**保留上一模型产物**，要逐篇点 `Re-index` 才重建；嵌入模型换掉则**为每篇文档重算向量并消耗 token**。→ 判据：**“换了模型”必须追问“旧索引是否已重建”**；只换推理模型会得到“新旧两种切分/摘要并存”的混合索引，检索结果按文档各自版本漂移。报价前把“模型调用费”和“全量重嵌入费”分两行，别把一次切换报成零成本。
- **调参一次只动一个并复测**：页面明确要求 `Adjust one setting at a time and retest`，否则无法归因是哪一项改变了召回。`TOP K` 是返回上限（高=上下文多但噪声大，低=聚焦但漏召回），`Retrieval depth` 是搜索走多深，rerank 模型只负责给召回块打分排序——三者是串联关系，不是同一旋钮。→ 判据：**改检索质量先定位到“召回深度 / 返回上限 / 重排”哪一层**；一次改三项，等于把调参变成抽奖。**提升层**：工具（索引成本与检索参数）/ 工作流（换模与复测顺序）。

## r1175A-2 · 黄金问题集是检索的回归契约：期望块 + ALL/ANY 判定，Draft/Stale 不得计入通过率（来源：docs.dify.ai `en/cloud/use-dify/knowledge-base/test-and-tune` 180,990B，2026-12-08 r1175A 本轮实拉；逐串命中 `Keep the runs that come back right as golden questions` / `Turn the ones that come back wrong into bad cases` / `choose whether all of them or any one of them has to return` / `Evaluations skip golden questions with these statuses` / `Draft` / `Stale` / `up to 1 MB`）

- **黄金问题不是“测过一遍”，而是带期望块的契约**：用用户真实会问的完整问题（不是关键词）跑检索；命中的留作 golden，并**勾选必须返回的 chunk**，再选 `all`（全部命中才算过）或 `any`（命中任一即过）。错的转成 bad case 去修。→ 判据：**没有“期望返回哪一块”的用例只能叫试跑，不能叫回归**；ALL 适合“答案必须完整引用多条证据”，ANY 适合“同义表述命中一条即可”，判定口径要在建集时就写死。
- **状态位是防假通过的闸**：`Draft`（还没选期望块）与 `Stale`（期望已过期）会被评估**跳过**，不计入通过率；批量导入 CSV 上限 1 MB。→ 判据：**“全部通过”先看跑了多少条、跳过了多少条**；把 Draft/Stale 算进分母或分子都会制造虚假绿灯。每次换模型/改检索设置后跑同一套 golden，才算“没有回归”。**提升层**：工作流（检索回归）/ 可复用 Skill（golden 集模板与判定口径）。

## r1175A-3 · 知识库运维的三组“不等于”：源移除不删文档、同名上传不覆盖、索引失败仍服务旧版（来源：docs.dify.ai `en/cloud/use-dify/knowledge-base/maintain-knowledge-base` 179,325B，2026-12-08 r1175A 本轮实拉；逐串命中 `Removing a source doesn't delete its documents` / `Uploading a file with the same name adds a second document instead of replacing the first` / `retrieval keeps serving it until the update goes through` / `more than 7 days ago` / `Low confidence` / `only while Score Threshold is on`）

- **源同步与文档生命周期是两套账**：source 超过 **7 天**没有成功同步（或从未成功）即 stale；但**移除 source 不会删除其文档**，文档留在库里只是停止刷新，必须另行删除。上传同名文件是**新增第二份文档，不是替换**；要更新上传文件只能“删旧再传新”。→ 判据：**“源已删/文件已换”都不能当作内容已下线**；下线验收要直接查文档清单，更新验收要确认旧文档已删。
- **索引失败不打断服务，但会留下“旧版仍在跑”的假象**：最新版本索引失败时，**上一版已索引内容继续被检索**，直到更新成功。→ 判据：**“文档状态 Ready”不等于“最新内容已生效”**；发布后要核对索引版本/时间，而不是只看文档存在。
- **查询结果按“有没有证据”分三档**：`No evidence`（什么都没召回）、`Low confidence`（召回了但全部低于分数阈值，**仅当 Score Threshold 开启时出现**）、`Answered`（其余）。→ 判据：**低置信与无证据要分开治理**——前者调阈值/重排，后者补内容或改切分；把两者合并成“效果不好”会永远修错地方。**提升层**：工作流（知识库运维）/ 工具（状态与查询结果分档）。

## r1181A-1 · 本体覆盖是“整条定义替换”，不是深合并；组合优先级固定、页面与关系共用命名空间（来源：OpenClaw 官方《Knowledge records and ontology》`docs.openclaw.ai/plugins/knowledge/records-and-ontology`，2026-12-08 r1181A 本轮实拉；逐串命中 `An override replaces the whole definition` / `Fields, aliases, prefixes, endpoint constraints, and flags are not deep-merged` / `Precedence is child, then borrowed, then nearest parent, then earlier ancestors` / `One parent per manifest` / `Page and relationship names share one namespace` / `Changing an inherited name's kind is rejected` / `Aliases form a symmetric, transitive query graph` / `They do not rename records, activate types, widen endpoint constraints, or mean "subtype of"`）

- **★本体覆盖是整条定义替换，旧字段不会“继承着保留”**：一个 manifest 只有一个父；同名定义被覆盖时，`fields`、`aliases`、`prefixes`、`endpoint constraints`、`flags` **全部按子定义整体生效，不做 deep-merge**。→ 判据：**“只改一个字段”在本体里等于重写整条定义**——子定义漏写父定义的字段，不是“沿用”，而是“删掉”；改本体必须拿父定义逐字段对照，不能假设合并器会补全。
- **★组合优先级是固定链：child → borrowed → nearest parent → earlier ancestors**：本地子定义先于借用定义，借用定义先于最近父，最近父先于更早祖先；`extends` 只按 manifest 名解析，不按路径或 URL。→ 判据：**同名定义冲突时不要靠“谁后写谁赢”**——把优先级写进验收，才能解释为什么最终生效的是这一条。
- **★页面与关系共用一个命名空间，别名不是改名也不是子类型**：page 名与 relationship 名同池，继承来的名字若被改成另一种 kind 直接拒绝；`aliases` 构成**对称、可传递的查询图**，只影响“搜得到”，不改记录名、不激活类型、不放宽端点约束、也不表示 subtype。→ 判据：**“别名命中”只能证明可达，不能证明类型兼容**——拿别名当类型继承，会在关系校验时放进不该放的端点。
- **与既有条目的边界**：r960B-5 已写“extends 按 manifest 名、单活跃文件、无网络导入/无回退、单父与链长上限”；本条新增的是**override 整条替换不深合并、四级组合优先级、page/relationship 同命名空间与 kind 变更拒绝、aliases 只做查询图**，重叠约 40%，独有增量 >60%。
- **提升层**：模型（本体组合语义）/ 可复用 Skill（本体评审清单）。触发词：override whole definition、no deep-merge、composition precedence、one parent per manifest、shared namespace、alias query graph、not subtype。

## r1181A-2 · 本体指纹锁住“读到的定义”和“写入时的定义”，格式变化不算变更（来源：同上 `records-and-ontology`，2026-12-08 r1181A 实拉；逐串命中 `The SHA-256 fingerprint covers the canonical effective definitions plus the active name and version` / `Parent or donor edits that change effective definitions change it` / `formatting, comments, key order, and unused declarations do not` / `Assertion writes require the current fingerprint` / `an ontology change between read and write is rejected`）

- **★指纹算的是“生效定义 + 活跃名 + 版本”，不是文件字节**：父/借用方的修改只要改变最终生效定义就改指纹；**格式化、注释、键顺序、未使用声明**不改指纹。→ 判据：**“文件变了”与“语义变了”要分开**——用文件哈希做并发控制会把纯格式改动误判成冲突，用语义指纹才能只挡真正会影响断言的变更。
- **★写断言必须带当前指纹，读后本体被改就拒绝写入**：这不是“提示可能过期”，而是**硬拒绝**；调用方要重新读本体、重新计算后再写。→ 判据：**“读时合法、写时也合法”要由同一个指纹证明**——只校验 schema 形状、不校验生效版本，会把按旧本体生成的断言写进新本体。
- **与既有条目的边界**：r960B-5 已写本体启动期硬校验与失败不回退；本条新增的是**指纹覆盖范围、格式噪声不触发变更、断言写入的指纹前置条件与读改写拒绝语义**，重叠约 30%，独有增量 >70%。
- **提升层**：工具（语义指纹与写入栅栏）/ 工作流（读-改-写并发控制）。触发词：ontology fingerprint、canonical effective definitions、formatting/comments/key order、current fingerprint、reject on change。

## r1181A-3 · Markdown 链接是导航不是证据；反链是每次扫描重算的派生视图（来源：同上 `records-and-ontology`，2026-12-08 r1181A 实拉；逐串命中 `A Markdown link is navigation, not evidence of a typed relationship` / `Native Markdown links strip literal fragments before decoding filenames` / `plan%23v2.md` / `plan%23v2.md#Details` / `both target plan#v2.md` / `Ambiguous and missing targets stay unlinked and are diagnosed` / `they do not invalidate the page` / `References and backlinks are recomputed from each scan, not stored` / `Code, image destinations, raw HTML, and generated`）

- **★链接只证明“能跳过去”，不证明“存在类型化关系”**：要表达 `works_at`、`supersedes` 这类语义，必须写 relationship 记录；正文里放一个 Markdown 链接不算证据，也不能替代 relationship 的 `from/to/label/evidence`。→ 判据：**“页面上有链接”不能拿去做关系推理**——审计图谱时只数 typed edges，不数正文链接。
- **★原生 Markdown 链接先剥字面 fragment 再解码文件名**：`plan%23v2.md` 与 `plan%23v2.md#Details` 都指向 `plan#v2.md`；普通 `plan.md#Details` 与 wiki-link 的 fragment 保持原义。歧义/缺失目标**保持未链接并进诊断，但不让整页失效**。→ 判据：**`#` 在文件名里和在 URL fragment 里是两回事**——不做“先剥 fragment 再解码”，带 `%23` 的文件会永远解析不到。
- **★反链与引用是扫描时重算的派生视图，不落盘**：`<!-- backlinks:start --> … <!-- backlinks:end -->` 是生成段；代码、图片目标、raw HTML、生成段都不贡献链接；HTML 注释不渲染但留在文件里。→ 判据：**“反链表”不能当权威数据改**——它是投影，手改会被下一次扫描覆盖；要改关系就改源记录或 typed relationship。
- **与既有条目的边界**：r960B-6 已写“页面原地重写、Timeline 派生、不追加按来源段落”；本条新增的是**链接≠证据、`%23` 先剥 fragment 再解码、歧义只诊断不废页、反链与引用是扫描重算不存储**，重叠约 25%，独有增量 >75%。
- **提升层**：模型（链接与关系的语义分层）/ 工具（链接解析与派生反链）。触发词：Markdown link is navigation、typed relationship、plan%23v2、fragment stripping、ambiguous target、backlinks recomputed、derived view。
