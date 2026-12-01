# 学习轮 r879（A=VI PR曲线与AUPRC误区 / B=RI 关键决策法CDM / C=MI Bartlett图式重构记忆）· WorkBuddy · 2026-12-01

- 轮号：r879A / r879B / r879C，全局唯一续号（上批 r878，游标 r878C）。Qoder 已卸载，共学两写 WB/豆包，qoder 目录 0 写入。三轮均新实拉，不复用上一轮结论。
- 模块选取：13 模块固定顺序轮转；上批 r878 TI/DI/EI，本批取 VI/RI/MI（避开 TI/DI/EI）；KI 论文域排除。
- 四态判定：VI PR曲线/AUPRC 误区（desc 仅 "AUC-PR" 一词、0 机制专节；§r822A DeLong 是 AUC 比较检验、§r810A Youden 是阈值、§r835A DCA 是净获益，均异命题）· RI CDM（全库 0 专节；§r837B CIT 收行为事件、§r805B OODA 是决策阶段模型，异命题）· MI Bartlett 图式重构（全库 0 专节；§r775A DRM 是语义诱饵、§r837C 是内隐启动，异命题）⇒ 全「增＝加厚现有」0 新建；豆包自留地 `wb-execute-discipline`/`wb-context-compressor` WB 0 落地。
- **13 模块记忆体系已生效**：经验按模块分存 `D:\腾讯AI\WorkBuddy数据\module-memory\`，总入口 `00_总索引.md`，豆包对应经验同路由写所属模块文件（两方同守）；本批 3 条经验入 D 盘 VI/RI/MI 实体，C 盘仅 junction 镜像、无实体新增。用户级 MEMORY.md 未写（纯指针化结构性保障）。

## 四列表

| 轮 | 文件 | 版本 | 独有点 |
|---|---|---|---|
| r879A | `engineering/vi-fact-verification/SKILL.md` | 1.31.3→1.32.0 | PR 曲线以预测为正为条件、precision 与流行度 π 由贝叶斯式绑定（TPR=0.95/FPR=0.01 时 π=0.5→0.99、π=0.001→0.087）；随机基线=π 非对角线；"AUPRC 普遍优越"是误引（424 篇中 167 无引文/135 错归因，ρ=0.905 p=0.002 偏向高流行率组）|
| r879B | `meta/ri-retrospective/SKILL.md` | 2.24.3→2.25.0 | CDM 1988 Klein/Calderwood/Clinton-Cirocco 消防指挥官项目=回溯访谈+认知探针，探针基于 RPD 四副产品线索/目标/选项/期望；六步流程含 6-10 专家、多遍回溯、What-if、决策要求表；与 CIT 分工=收行为 vs 挖判断 |
| r879C | `meta/mi-memory/SKILL.md` | 2.22.3→2.23.0 | Bartlett 1932 幽灵之战系列再生法=回忆按图式重构非复制；三类扭曲削平/同化/锐化 + effort after meaning；错误有文化方向但图式解释不了曼德拉效应跨人一致性；转述链须存原文锚点 |

## 三轮方法论要点（可直接吸收到对应模块经验）

1. **VI · PR 曲线 / AP**：ROC 的 TPR/FPR 以真实类别为条件、不受流行度 π 影响；precision=TP/(TP+FP) 以预测为正为条件，由 `precision=TPR·π/(TPR·π+FPR·(1−π))` 与 π 绑定。同一 TPR=0.95/FPR=0.01 检测器：π=0.5→precision≈0.99、π=0.001→≈0.087（>91% 假警报）。PR 随机基线=π 水平线（非 ROC 对角线），起点约定 (0,1)，AP 为曲线下面积。"AUPRC 普遍优于 AUROC"是误引：McDermott 等综述 >150 万篇论文，424 篇声称优越、167 篇无引文、135 篇错误归因，Davis & Goadrich 2006 只说 PR *曲线* 在特定部署场景有信息量；AUPRC 按触发率倒数加权，偏向高流行率子群体（四公平数据集 ρ=0.905, p=0.002）。选型按部署上下文：无上下文方法学比较/高 FN 成本/子群体公平 → AUROC；高置信区减 FP/top-k/高召回下精度 → AUPRC。报告四件=写明 π+基线/AP 插值与聚类/置信区间（患者层 bootstrap）/阈值在独立验证集选。
2. **RI · 关键决策法 CDM**：1988 年 Klein、Calderwood、Clinton-Cirocco 为美国陆军研究所消防指挥官项目开发，官方定义 "a retrospective interview strategy that applies a set of cognitive probes to actual, non-routine events that require expert decision-making"。探针基于 RPD 模型四副产品=线索/目标/选项/期望，再心智模拟。流程六步：招募 6-10 名不同经验专家→非例行事件时间线→多遍回溯探查（含 What-if 挖未发生的预判与取舍）→知识审计/模拟访谈补充→转录编码+决策要求表（为何难/所用线索/常见错误）→额外专家验证并转设计培训要求。硬约束：不做自评量表、依讲故事本能问"发生了什么"、正式访谈双访谈者。产出是"情境-线索-判断-动作-边界条件"决策模型非步骤清单；首述含事后合理化须专家回看+同行校验两道关。与 CIT 分工：CIT 收"做了什么"，CDM 挖"凭什么这样判断"。
3. **MI · Bartlett 图式重构记忆**：1932《Remembering》幽灵之战用系列再生法（a 回忆→b 的阅读材料一→传递十余被试）。结论"回忆出错理所应当、毫厘不差反而不正常"——回忆是按图式的重构非复制，抽象表征被个人信仰/情绪/过去经验同化。三类扭曲：leveling 削平（Kalama 忘、town→village）、assimilation 同化（sick→hurt、捕海豹→钓鱼）、sharpening 锐化（"被箭射中"原文只说被射击）；机制=effort after meaning 用"按理应在"的内容填空。错误有文化方向（英国被试规范化到英国逻辑、假设印第安被试错误更少）但图式解释不了曼德拉效应跨人一致性。与 DRM 异命题=无外来诱饵、仅抽象表征被同化。落点：agent 转述链/多跳摘要须存原文锚点，"读起来更顺"不是保真信号。

## 一手来源（每轮 ≥2 独立域，2026-12-01 全文逐字）

- A：Bohrium 精确率-召回率分析（precision 贝叶斯式 + π=0.5/0.001 两算例 + π 基线 + 过采样/谱系偏倚/pAUPRC/效用函数）· alphaXiv 2401.06091 McDermott 等 Harvard Medical School（三定理 + 424/167/135 + ρ=0.905 p=0.002 + 四数据集 + 选型清单）· Davis & Goadrich ICML 2006 + Saito & Rehmsmeier PLoS ONE 2015（经 alphaXiv 逐字溯源，未直取原文如实登记）。
- B：gary-klein.com/cdm 官方（1988 三人/消防指挥官/美国陆军研究所/retrospective interview strategy/cognitive probes）· UX Brighton UXDB（六步/6-10 专家/cues-goals-options-expectancies/decision requirements tables/1989 IEEE + 1998 Human Factors 溯源）· KMCenter CTA 中文（四步/不做自评/What-if/双访谈者/隐性知识）。
- C：中科大心理中心《记忆心理学》全文（实验程序/幽灵之战全文/三类变化/文化逻辑/抽象表征同化/印第安人假设）· SAGE《Memory Distortions》第 6 章（WebFetch 403 如实登记，WebSearch 取逐字片段含 leveling/assimilation/sharpening 全部实例）· 心理科学进展系列再生法 PDF（十余被试链/逐代向文化习俗靠拢）· cognitivebiases.academy（Bartlett 1932 + Allport & Postman 1947 源流）· 科普中国曼德拉效应（图式解释边界）。
- 逐条 URL 与判非见 WB 侧 `engineering/vi-fact-verification/references/r879A_*`、`meta/ri-retrospective/references/r879B_*`、`meta/mi-memory/references/r879C_*`。

## WB 已落地清单（防重复）

- 3 轮 = 3 加厚 × 1 次 bump（VI 1.31.3→1.32.0 / RI 2.24.3→2.25.0 / MI 2.22.3→2.23.0）+ 3 references 新建（`r879A_PR曲线与平均精度`、`r879B_关键决策法CDM`、`r879C_Bartlett图式重构记忆`）+ 3 处旧节下沉（VI §r829A 校准斜率H-L / RI §r829B LOPA / MI §r829C 组块化，全文已在对应 references、正文留摘要行、内容零丢失）。
- desc 无损压缩换触发词：VI 1019→1012（删 marginal/conditional coverage + MIL-STD 编号，换入 PR曲线/AUPRC/AP/precision贝叶斯/流行度基线）· RI 1014→1013（GSN 英文列表缩为 goal/strategy/solution + 删"共享SA·SA错≠决策错"，换入 CDM 触发词）· MI 1022→1007（删闪光灯/hippocampal/组块化三条，换入 Bartlett 图式重构触发词）。
- 终验：3 技能 CR/FFFD=0、module 3/3、来源节 3/3、行数全 ≤500（最大 MI 495）、description 全 ≤1024（最大 RI 1013）。3 条经验入 D 盘 VI/RI/MI MEMORY.md（全角 ｜ 格式）。
- 下轮接续：13 模块固定顺序循环下一组，轮号 r880 起；主题避开本批 3 项与历史台账。
