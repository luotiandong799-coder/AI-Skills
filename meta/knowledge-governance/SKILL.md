---
name: knowledge-governance
display_name: AI智能体记忆与技能治理
display_name_en: AI Memory & Skill Governance
description: 统一治理记忆与技能库的膨胀、混层与重复：六层判据、保留/合并/压缩/外置/归档五动作与安全护栏。适用：周期体检记忆超限、清理技能重叠与漂移（删除合并需授权）。不适用：单篇文档改写（转 doc-for-agents）或引用安全审计（转 skills-security-check）。
description_zh: AI 智能体记忆与技能统一治理：解决记忆无限膨胀、身份/事实/偏好混层、技能内容重叠重复三大问题。分层判据（身份层/记忆层/画像层/技能层/外部记忆）+ 五类处置动作（保留/合并/压缩/外置技能/归档）+ 安全护栏，零信息丢失防膨胀。部署为定时任务后全自动巡检执行，无需人工触发；技能库冲突先查触发面重叠、单层单 owner、别名桩转发、按业务面升级、可拒绝硬门；多安装并存时同名先消歧到路径、定向更新不越 scope、只动归属可证明的副本、账本歧义保留原状、锁与回滚。
description_en: 'Unified governance for AI agent memory and skills: solves memory bloat, mixed identity/fact/preference layers, and overlapping or duplicated skills. Layered rules (identity/memory/profile/skill/external) + five disposal actions (keep/merge/compress/move-to-skill/archive) + safety guardrails with zero information loss. Runs as a scheduled auto-inspection task; no manual trigger needed.'
version: 1.22.13
author: 武汉弈枢科技有限公司
category: 效率工具
metadata:
  tags:
  - memory
  - knowledge
  - governance
  - skill
  - ai-agent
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

## r1204B-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1454B-2 正文预算下沉）

## r1204B-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1454B-2 正文预算下沉）

## r1204B-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1454B-2 正文预算下沉）

## r1203A-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1454B-2 正文预算下沉）

## r1203B-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1454B-2 正文预算下沉）

## r1209B · （全文已下沉 references/knowledge-base.md 同名小节，r1458B-1 正文预算下沉）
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

## 技能调整关联性铁律（技能治理前置）（全文见 references/knowledge-base.md）
## 安全护栏（全部强制）（全文见 references/knowledge-base.md）
## 模型稿长度护栏（全文见 references/knowledge-base.md）
## 技能层健康检测（自动只检测+累积）（全文见 references/knowledge-base.md）
## 待决清单格式（人工裁决用）（全文见 references/knowledge-base.md）
## 治理执行七步动作链（单文件）（全文见 references/knowledge-base.md）
## 执行纪律（全文见 references/knowledge-base.md）
## 学习轮沉淀区（本段）（全文见 references/knowledge-base.md）
## r1214A-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1462C-3 正文预算下沉）
## r1214C-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1464A-3 正文预算下沉）

## r1230C-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1464B-2 正文预算下沉）

## r1232A-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1464B-2 正文预算下沉）

## r1232B-2 · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）

## r1233B-3 · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）

## r1234A-1 · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）

## r1235B-1 · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）

## r1235B-2 · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）

## r1249C-2 · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）
## r1251B-3 · （全文已下沉 `references/knowledge-base.md` 同名小节，内容零丢失）

## r1253C-1 · 知识分三层加载：有什么 / 本项目怎么用 / 这项技术本身怎么运作（全文已下沉 KB，见 `references/knowledge-base.md` 同名小节）
## r1254C-2 · 告警基线只认“文件 + 错误码 + 消息”不认行号；只在新告警上失败（全文见 references/knowledge-base.md）
## r1256C-3 · （全文已下沉至 references/knowledge-base.md 同名小节，r1472 预算下沉）

## r1257A-2 · （全文已下沉至 references/knowledge-base.md 同名小节，r1472 预算下沉）

## r1257B-3 · （全文已下沉至 references/knowledge-base.md 同名小节，r1472 预算下沉）

## r1258B-2 · 发布镜像按字节对账，大小相同也要比摘要（来源：mirroredrelease·`QidarSarhan/mirroredrelease` `README.md`（SHA `d59bd6c9a9f8c675b41e9a4e765e1a1fca268c2a`，2026-12-12 r1258B 经 GitHub MCP 实拉）；逐串命中 `compares staged release directories or a staged directory and a supplied manifest by path, size, SHA-256 digest and POSIX permission bits` / `The match stage should report IDENTICAL (exit 0)` / `CONTENT_MISMATCH at widget.txt (exit 3)` / `The two drift-stage copies have the same size and different digests` / `The release owner chooses the reference copy`）（全文已下沉 `references/knowledge-base.md` 同名小节，r1497A 正文预算下沉）
## r1258C-3 · 给 agent 读的长产物分五级：卡片→概览地图→时间线→单件→原始（全文见 references/knowledge-base.md）
## r1259A-1 · 库存类数字必须逐项标口径：标签数 ≠ 活跃数，安装 ≠ 调用（全文见 references/knowledge-base.md）
## r1260B-2 · 执行计数口径按触发器类型分裂，且有五类不计入（全文已下沉 KB，见 `references/knowledge-base.md` 同名小节）
## r1260C-1 · 同步技能以“源”为原子单位：不可单移、不可就地改、停同步不可逆（全文已下沉 KB，见 `references/knowledge-base.md` 同名小节）
## r1261A-3 · 引用重写只覆盖显式引用；凭据解析是严格三级而非打分（全文见 references/knowledge-base.md）
## r1261B-1 · 一次发布=一个只含本次内容的提交，检查点确认前不释放原件字节（全文见 references/knowledge-base.md）
## r1261B-3 · 确定性维护与 agent 复核分两条轨：前者永不调模型，后者按预算跑（全文已下沉 KB，见 `references/knowledge-base.md` 同名小节）
## r1262A-1 · 时间线查询按"意图"路由，而不是一个日期范围打天下（全文已下沉 KB，见 `references/knowledge-base.md` 同名小节）
## r1262A-2 · 日期过滤先于排名；只在正文里写的日期不进结构化表（全文已下沉 KB，见 `references/knowledge-base.md` 同名小节）
## r1262A-3 · （全文已下沉至 references/knowledge-base.md 同名小节，r1473 预算下沉）
## r1262B-1 · 摄取写入要拆掉五个"看起来很顺"的假设：回读、先查、不发明身份（全文见 references/knowledge-base.md）
## r1262B-2 · 批量写入是一个事务：整批验完才落、超预算整批拒、同 UUID 重放复用回执（全文见 references/knowledge-base.md）
## r1262B-3 · 源绑定三态 + 核验断言的"省略≠null"：missing 不是没摄取（全文见 references/knowledge-base.md）
## r1262C-1 · 图构建期先校验、再跑：所有组件在开跑前被 build 一遍（全文见 references/knowledge-base.md）
## r1262C-2 · 可复用子流程的"谁能调"是显式白名单，不是默认公共（全文见 references/knowledge-base.md）
## r1262C-3 · "节省工时"若是人填的估算，就只能算自报口径：ROI 表里必须与实测分列（全文见 references/knowledge-base.md）
## r1278C-1 · 链式结论的置信度取「最弱一跳」，名称歧义只列候选不猜（全文见 references/knowledge-base.md）
## r1288C-1 · 分块的"模式锁死、参数永生"：不可逆决策必须在建库前定（全文见 references/knowledge-base.md）
## r1288C-2 · overlap 是"前块末 N 即下块首 N"的复制，不能当结构边界用 · （全文已下沉 references/knowledge-base.md 同名小节）
## r1293C-3 · 术语要就地收紧：冲突立刻点破、含糊词收成一个规范词、与代码矛盾要摆出来（全文见 references/knowledge-base.md）
## r1303B-2 · 技能目录四层优先级 + 同名歧义“列候选不猜” + 项目技能不自动信任（全文见 references/knowledge-base.md）
## r1308C-3 · 规则库先读头部再按需读正文：只在“做该域设计决策／头部不足以判断／评审引用（全文见 references/knowledge-base.md）
## r1316C-3 · 知识地图扩条目的门槛：只给"用户真能做的新事"，小改动不动图、不贴实现细节（全文见 references/knowledge-base.md）
## r1358C · Agent 知识库两条源的分工：文件 vs 表格（全文见 references/knowledge-base.md）
## r1395C-1 · 换检索模型成本不对称、三档深度与两个反向旋钮（全文已下沉 KB，见 `references/knowledge-base.md` 同名小节）

## r1454B-2 · 规则库要"规则级进化"：每条规则当个体估效用（全文见 references/knowledge-base.md）
## r1458B-1 · 资产库要有"退休"动作：写/改/退三权分离，池子压到 1/5（全文见 references/knowledge-base.md）
## r1462C-3 · 别单独调 RAG 三件套：解析器×切块×嵌入交互显著、没有通吃家族（全文见 references/knowledge-base.md）
## r1464A-3 · RAG 组件不可独立排名：切块依赖检索器、融合随域改向、重排唯一稳赚（全文见 references/knowledge-base.md）
## r1464B-2 · 召回涨而解决率掉：上下文打包要按任务成功率 A/B，紧预算下别按文件硬去重（全文见 references/knowledge-base.md）
## r1465A-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1533A 正文预算下沉）

## r1465C-1 · 工具输出默认入证据前先过准入闸：证据劫持与独立检查器（全文见 references/knowledge-base.md）
## r1466C-3 · 弃答要说清缺陷类型：诊断式弃答与检索后问题校验（全文见 references/knowledge-base.md）
## r1467B-3 · 知识库按更新成本选分块：固定 57–68%、递归 38–56%、内容定义（全文见 references/knowledge-base.md）
## r1468C-2 · 技能库维护要成对看：说明文件与脚本 78% 共变是功能耦合（全文见 references/knowledge-base.md）
## r1469B-2 · 引用核验第三步：实体归属（全文见 references/knowledge-base.md）
## r1471A-2 · 溯源标签不强制≈无效：强制有效但有确定成本（全文见 references/knowledge-base.md）
## r1472C-1 · 防护开关只管开启之后：存量按库类型分流、一类永不扫描、扫描器不可用须显式选方向（全文已下沉 references/knowledge-base.md 同名小节）

## r1473A-1 · （全文已下沉至 references/knowledge-base.md 同名小节，r1475A）

## r1475A-2 · （全文已下沉 references/knowledge-base.md 同名小节）

## r1489G · BM25 概率检索：零训练的词项打分基线（KI · 2026-12-20 实拉，MetricGate×2+Wikiwand+智能范式+INFINI Labs+PMC ≥5 独立域一手；全文 `references/r1489G_BM25概率检索.md`）（本行仅留路由，内容零丢失）
## r1488B-1 · （全文已下沉 references/knowledge-base.md 同名小节）
## r1488B-2 · （全文已下沉 references/knowledge-base.md 同名小节）
## r1497B-2 · （全文已下沉 references/knowledge-base.md 同名小节）
## r1498A-3 · （全文已下沉 references/knowledge-base.md 同名小节）
## r1498C-1 · 技能"加工成资产"没增益，增益在选择与治理：三条带数字的负结果（全文见 references/knowledge-base.md）
## r1499B-1 · 跨生态的计数不可相加：只在平台内算百分位，并把"覆盖度"与分数同显（来源：GitHub `LinklyAI/best-skills` `README.md`，SHA `e24f41e45c9bd4c1ad5565e265e9c69180add058`，2026-12-21 r1499B 经 GitHub MCP 实拉；逐串命中 `every skills registry only sees its own ecosystem` / `Never adds apples to oranges — cross-platform numbers are shown side by side, ranked by within-platform percentile composite` / `Cov tells you how many registries a score rests on (A = all three, C = one)` / `every CSV keeps per-platform original counts so anyone can verify or re-rank`） · （全文已下沉 references/knowledge-base.md 同名小节，r1554A 正文预算下沉）
## r1502A-1 · 能力面按五档路由：rule→skill→MCP→CLI→直调 API（全文见 references/knowledge-base.md）
## r1502A-2 · 技能四类货架：只有 curated 进仓可发布（全文见 references/knowledge-base.md）
## r1502A-3 · Curator 只自动托管后台自改进分支创建的技能：前台 `/learn` 与手写技能不动，零使用有宽限，cron 引用等同 pin（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/user-guide/features/curator.md`，SHA `c3af30393f9998ebff6868e57143c0f6b5d9d4c0`，2026-12-21 r1502A 实拉全文；逐串命中 `created_by: "agent"` / `created_by: learn` / `background_review` / `Never-used skills (use_count == 0) get a grace floor` / `Zero uses is absence of evidence, not proof the skill is disposable` / `skills referenced by any cron job (including paused/disabled jobs) are skipped entirely — treated like pin`；全库 `created_by: learn` 0 命中） · （全文已下沉 references/knowledge-base.md 同名小节，r1554A 正文预算下沉）

## r1502A-4 · 技能变更账本：记录失败不拦改动，回滚安全捕获失败必须拦住；按变更存 before/after 哈希并支持单条回滚（来源：同上 curator.md；逐串命中 `append-only JSONL ledger` / `actor` / `evidence` / `before/after — per-file {path, sha256}` / `content-addressed (deduped by hash)` / `restores exactly the files that mutation touched` / `fails closed: if the safety capture can't be written, nothing is changed` / `The ledger is telemetry, never a gate` / `newest entry always survives` / `older than an hour`；全库 `telemetry, never a gate` 0 命中） · （全文已下沉 references/knowledge-base.md 同名小节，r1554A 正文预算下沉）

## r1503A-3 · 自学习复盘按"迭代数＋空闲"节流：一次只改一处、先看后改（全文见 references/knowledge-base.md）
## r1510C-2 · 技能正文只写"模型猜不到的"：具体度按脆弱度校准、给默认不给菜单、渐进披露要写清"何时读哪个文件"（全文见 `references/r1510C-2_技能正文写法.md` 与 KB 同名小节）

## r1533A-4 · 候选晋升门：配对试验过关才切 active，失败只留 negative（全文见 references/knowledge-base.md）
