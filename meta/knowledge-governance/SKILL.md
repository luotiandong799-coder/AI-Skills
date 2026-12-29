---
name: knowledge-governance
display_name: AI智能体技能库治理
display_name_en: AI Agent Skill Governance
description: 治理技能库的膨胀、混层与重复：保留/合并/压缩/外置/归档五动作与安全护栏，膨胀治理与合并/删除动作归本技能（发布门与 pin 边界转 skill-hardline-and-curator）。适用：清理技能重叠与漂移、周期体检技能库膨胀（删除合并需授权）。不适用：记忆治理全量归 mi-memory（转）、发布门与 pin 边界（转 skill-hardline-and-curator）、单篇文档改写（转 doc-for-agents）或引用安全审计（转 skills-security-check）。
description_zh: 处理 AI 智能体技能内容的重复与臃肿。技能库冲突先查触发面重叠、单层单 owner、别名桩转发、按业务面升级。五类处置动作（保留/合并/压缩/外置/归档）+ 分层判据 + 安全护栏，零信息丢失。部署为定时任务后全自动巡检执行。多安装并存时同名先消歧到路径、定向更新不越 scope、只动归属可证明的副本、账本歧义保留原状。
description_en: 'Governance for AI agent skill libraries: solves overlapping or duplicated skills and content bloat. Layered rules (identity/skill/external) + five disposal actions (keep/merge/compress/move-to-skill/archive) + zero-information-loss guardrails. Runs as a scheduled auto-inspection task with no manual trigger; same-name ambiguity resolves to path first; updates never cross scope, only provably-owned copies are touched.'
version: 1.22.14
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
# AI 智能体技能库治理（Skill Governance）
本技能只治技能库：体检去重防漂移，收口膨胀治理与合并/删除动作（保留/合并/压缩/外置/归档五动作，删除合并需授权）。记忆治理全量归 mi-memory（转）。发布门与 pin 边界归 skill-hardline-and-curator。

## 部署形态与何时用
本技能是**定时自动巡检的治理守护**：部署为定时任务（如每日固定时刻 cron/调度器）后全自动执行，无需人工触发、无需每次对话手动唤起。

- 技能库出现同名双副本、内容重叠冗余、引用漂移——自动体检并累积建议清单
- 记忆治理（分层/容量/写入/删除/评测）→ 全量转 mi-memory，本技能不做
- 发布门与 pin 边界归 skill-hardline-and-curator；膨胀治理与合并/删除动作收口本技能（二选一界限）

> 自动侧到清单与报告为止；删除/不可逆动作永远等人工裁决（见治理哲学）。

## 治理哲学
> **能自动的自动（零信息丢失），删技能才问人；日常静默，红线上报。可逆操作全自动，删除/不可逆永远人工。**

| 层级 | 处置动作 | 自动化边界 |
|:--|:--|:--|
| P0 自动 | 技能体检 / 漂移检测 / 冗余标记 | 脚本执行+护栏校验，零人工 |
| P1 只累积 | 技能合并/归档候选 | 只进待决清单，等用户裁决 |
| P2 人工 | 技能生命周期变更（合并/归档/改名/删）、共享库新建技能、任何不可逆动作 | 用户确认后执行 |

**红线**：治理绝不因超限自动"删/并技能"——技能是资产；自动只做检测+建议清单累积。删除/不可逆动作永远人工。

## 五类处置动作（技能侧词汇表）
治理引擎逐条判定 + 人工裁决共用同一套动作词汇：

| 动作 | 含义 | 示例 |
|:--|:--|:--|
| **KEEP** | 原样保留 | 服务工作流的活跃技能、被 pin 技能 |
| **MERGE** | 同功能位技能合并为一个 | 同功能位并列两个技能 |
| **COMPRESS** | 删冗余叙事保留全部事实 | 技能正文膨胀超预算 |
| **TO-SKILL** | 程序性细节外置进 references/ 与 scripts/ | 长资料、确定性逻辑 |
| **TO-ARCHIVE** | 停用/过时技能归档留指针 | 被取代的旧技能 |
| **DELETE-CANDIDATE** | 完全过期无价值 | 已失效技术状态且无指针价值 |

记忆条目侧的逐条判定细则与提示词模板已全量移交 mi-memory（转）。

## r1204B-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1454B-2 正文预算下沉）

## r1204B-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1454B-2 正文预算下沉）

## r1204B-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1454B-2 正文预算下沉）

## r1203A-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1454B-2 正文预算下沉）

## r1203B-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1454B-2 正文预算下沉）

## r1209B · （全文已下沉 references/knowledge-base.md 同名小节，r1458B-1 正文预算下沉）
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
