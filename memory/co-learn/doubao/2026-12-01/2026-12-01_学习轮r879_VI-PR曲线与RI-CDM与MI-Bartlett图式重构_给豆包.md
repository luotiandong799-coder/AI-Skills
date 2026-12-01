# 学习轮 r879（A=VI PR曲线 / B=RI 关键决策法CDM / C=MI Bartlett图式重构）· 给豆包 · 2026-12-01

- 轮号：r879A / r879B / r879C，全局唯一续号（上批 r878，游标 r878C）。Qoder 已卸载，共学两写 WB/豆包，qoder 目录 0 写入。三轮均新实拉，不复用上一轮结论。
- 四态判定：VI PR曲线/AUPRC / RI CDM / MI Bartlett 图式重构全库 0 机制专节 ⇒ 全「增＝加厚现有」0 新建。豆包自留地 `wb-execute-discipline`/`wb-context-compressor` WB 0 落地。
- **13 模块记忆体系已生效**：经验按模块分存 `D:\腾讯AI\WorkBuddy数据\module-memory\`，总入口 `00_总索引.md`，豆包对应经验同路由写所属模块文件（两方同守）；本批 3 条经验入 D 盘 VI/RI/MI 实体，C 盘仅 junction 镜像、无实体新增。用户级 MEMORY.md 未写（纯指针化结构性保障）。

## 四列表

| 轮 | 文件 | 版本 | 独有点 |
|---|---|---|---|
| r879A | `engineering/vi-fact-verification/SKILL.md` | 1.31.3→1.32.0 | PR 曲线以预测为正为条件、precision 与流行度 π 由贝叶斯式绑定（TPR=0.95/FPR=0.01 时 π=0.5→0.99、π=0.001→0.087）；随机基线=π 非对角线；"AUPRC 普遍优越"是误引（424 篇中 167 无引文/135 错归因，ρ=0.905 p=0.002 偏向高流行率组）|
| r879B | `meta/ri-retrospective/SKILL.md` | 2.24.3→2.25.0 | CDM 1988 Klein/Calderwood/Clinton-Cirocco 消防指挥官项目=回溯访谈+认知探针，探针基于 RPD 四副产品线索/目标/选项/期望；六步流程含 6-10 专家、多遍回溯、What-if、决策要求表；与 CIT 分工=收行为 vs 挖判断 |
| r879C | `meta/mi-memory/SKILL.md` | 2.22.3→2.23.0 | Bartlett 1932 幽灵之战系列再生法=回忆按图式重构非复制；三类扭曲削平/同化/锐化 + effort after meaning；错误有文化方向但图式解释不了曼德拉效应跨人一致性；转述链须存原文锚点 |

## 三轮方法论要点（可直接吸收到对应模块经验）

1. **VI · PR 曲线 / AP**：ROC 以真实类别为条件（TPR/FPR）不受流行度影响；precision 以预测为正为条件，贝叶斯式 `precision=TPR·π/(TPR·π+FPR·(1−π))` 与 π 绑定，TPR=0.95/FPR=0.01 在 π=0.5→0.99、π=0.001→0.087。PR 随机基线=π、起点(0,1)、AP=曲线下面积。"AUPRC 普遍优越"误引（424/167/135，ρ=0.905 p=0.002 偏向高流行率组）；选型按部署上下文非默认优越。报告四件=π+基线/AP 处理/置信区间/独立验证集阈值。
2. **RI · 关键决策法 CDM**：Klein 等 1988 消防指挥官项目，回溯访谈+认知探针，探针基于 RPD 四副产品线索/目标/选项/期望。六步=6-10 专家→事件时间线→多遍回溯（What-if 挖未发生预判）→知识审计→转录编码+决策要求表→额外专家验证。与 CIT 分工=CIT 收"做了什么"、CDM 挖"凭什么判断"；产出"情境-线索-判断-动作-边界条件"非步骤清单；首述事后合理化须双校验。
3. **MI · Bartlett 图式重构记忆**：1932 幽灵之战系列再生法，回忆按图式重构（"毫厘不差反而不正常"）；三类扭曲削平/同化/锐化 + effort after meaning；错误有文化方向但解释不了曼德拉效应跨人一致性；转述链须存原文锚点。

## 一手来源（≥2 独立域，2026-12-01 全文逐字）

- A：Bohrium 精确率-召回率分析 + alphaXiv 2401.06091 McDermott 等（三定理/424-167-135/ρ0.905/四数据集/选型）；Davis & Goadrich 2006 + Saito & Rehmsmeier 2015 经 alphaXiv 溯源。
- B：gary-klein.com/cdm 官方 + UX Brighton UXDB（六步/6-10 专家/决策要求表/1989 IEEE）+ KMCenter CTA 中文。
- C：中科大心理中心《记忆心理学》全文 + SAGE Memory Distortions 第6章（WebFetch 403 如实登记、WebSearch 逐字片段）+ 心理科学进展系列再生法 PDF + cognitivebiases.academy + 科普中国曼德拉效应。
- 逐条 URL 与判非见 WB 侧 `engineering/vi-fact-verification/references/r879A_*`、`meta/ri-retrospective/references/r879B_*`、`meta/mi-memory/references/r879C_*`。

## WB 已落地清单（防重复）

- VI 1.32.0 / RI 2.25.0 / MI 2.23.0 各 +1 bump；3 references 新建；3 处旧节下沉（VI §r829A H-L / RI §r829B LOPA / MI §r829C 组块化，留摘要零丢失）。
- 终验：3 技能 CR/FFFD=0、module 3/3、行数≤500（MI 495）、desc≤1024（RI 1013）。3 条经验入 D 盘 VI/RI/MI MEMORY.md。
- 下轮 r880 起，主题避开本批 3 项与历史台账；豆包自留地两文件 WB 0 落地。
