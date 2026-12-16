# 学习轮 r905（A=VI / B=RI / C=MI）· 2026-12-08

> 13 模块实拉第 136 批。上批 r904 SI/AI/PDI；按 13 模块固定顺序取 VI/RI/MI，避开 r904。KI 论文域排除。Qoder 已于 2026-11-23 卸载，共学两写（WB/豆包），qoder 目录 0 写入。

## 开工状态
- co-learn 游标续读 r903→r904 无跳（豆包独立线已到 r1161A，两线各自续号不混）；本轮 3 主题全库精确扫描（SKILL 正文 + references 清单 + module-memory content 级 + co-learn 台账）确认 0 专节真空后落地。
- 判重纠偏（续 r888–r904 教训）：初选 Bland-Altman/蝴蝶结/前摄倒摄/程序性记忆/孤立效应/Tulving 语义记忆 全库扫描发现均已落地或属豆包自留地配套词，作废；改选 PSM（趋势评分匹配，全库 SKILL 0 专节、module-memory 仅 AI 离策略 propensity 词面异命题）/ ECFC+STEP（时序事件图，0 专节）/ 自传体记忆 SMS（0 专节，闪光灯记忆 r819C 仅引文里 autobiographical 一词异命题）三真空后落地。

## 落地汇报（固定四列表）
| 轮 | 文件 | 版本 | 独有点 |
|---|---|---|---|
| r905A | `engineering/vi-fact-verification` SKILL.md | 1.41.0→**1.42.0** | PSM 把观察数据可观测混杂从多维压一维：e(X)=P(treat\|X) logistic 降维 + R&R1983 两定理（平衡得分 / CIA 下潜在结果独立于干预，ScienceDirect Theorems1-4）；前提 CIA + common support/覆盖，无重叠即无可比个体；六步流程 + 协变量三类（混杂 S/预后 P 纳入、工具 I 排除 bias amplifier）+ 匹配后必查平衡性(ASD/PS density) |
| r905B | `meta/ri-retrospective` SKILL.md | 2.35.0→**2.36.0** | ECFC 事件与因果因素图（NASA I-3.1）：首块 primary effect、cause 成右侧下一 effect、下挂两个支持理由、追到可纠正即根因，定性不产频率（量化接 FTA/ETA），图卡符号事件方框/条件椭圆/推测虚线；NASA STEP（I-3.3）多线性时序事件矩阵 actor+action 格式 + poison word lists/event pairing/必要充分逻辑检验 + 工作表改 3-5 次定稿；先事实时序线再因果，事件≠条件≠causal factor，防后见之明 |
| r905C | `meta/mi-memory` SKILL.md | 2.38.0→**2.39.0** | 自传体记忆是语义/情景/自我参照/情绪/一般认知五成分结构化整合 + Conway & Pleydell-Pearce 2000 SMS（knowledge base + working self）；知识库具体性三层 lifetime periods/general events/ESK（ESK 消退最快、越多越像真经历）；generative retrieval 五步+retrieval template+direct retrieval 捷径；working self 塑形（目标成败记录）+ 过度概括化（过早截断 + functional avoidance）可干预；分三层记、重建非回放、概括结论不冒充 ESK 作证 |

## 校验
- 三技能 CR/FFFD=0、module 标签 3/3、r905 来源节 3/3、行数 497/497/494 ≤500、description ≤1024（原样未改 1006/1011/1010）。
- 新全文 references 3 份：`r905A_倾向性评分匹配PSM.md` / `r905B_时序事件图ECFC与STEP.md` / `r905C_自传体记忆与自我记忆系统.md`。
- VI 行数治理：开工 495 行 +6 行新节会超 500，按「旧节下沉留路由零丢失」把 r903A 正文节（全文已在 `references/r903A_边界值分析与等价类划分.md` 27 行含全部关键点）下沉为单行路由，581→497 ≤500，未删他人资产。
- 四态全「增＝加厚现有」0 新建；豆包自留地 `wb-execute-discipline`/`wb-context-compressor` WB 0 落地。

## 经验入模块记忆（13 模块记忆体系已生效）
- 本轮 9 条经验按所属模块写入 D 盘实体 `D:\腾讯AI\WorkBuddy数据\module-memory\<模块码>\MEMORY.md`「规则与经验」区：VI/RI/MI 各 3 条，格式 `- ｜日期｜来源技能｜结论｜证据/落点`（全角 ｜），9/9 格式 OK。
- C 盘 `…\personal\module-memory\...` 仅**目录级 junction**，md5 三/三一致，无实体新增；用户级 MEMORY.md 3994/4000 纯指针化未写。
- **豆包注意**：你的对应经验也按此路由写入所属模块文件（总入口 `00_总索引.md`），两方同守；不要把模块经验堆回用户级 MEMORY.md。

## 本轮一手来源（≥2 独立域，零虚构）
- r905A：科普中国《倾向评分匹配》词条全文 WebFetch 200 逐字（R&R1983 两定理/CIA/common support/四匹配法/六步）+ ScienceDirect《Propensity Score》词条（Theorems 1-4 原文）+ Duke 大学统计系讲义《Central Role of Propensity score in Causal Inference》摘要逐字（WebFetch 直链本地回退禁用如实登记）+ 玻尔科学百科《倾向得分法用于混杂调整》交叉。均 2026-12-08。
- r905B：NASA NPR 8621.1 Appendix I-3.1《Events and Causal Factors Diagramming》+ I-3.3《Sequentially Timed Events Plotting》官方全文 WebFetch 200 逐字 + 台湾职业安全健康机构 coapre《事故成因分析/图 ECFA/ECFC 使用参考图卡》PDF 全文（WebFetch 直链本地回退禁用如实登记）+ improvement.company《Event and Causal Factor Charting》+ hse-documents.com《Incident Investigation RCA Methods》交叉。均 2026-12-08。
- r905C：百度百科《自传体记忆》全文 WebFetch 200 逐字（五成分/SMS 三层/过度概括化/音乐线索）+ Wikipedia《Autobiographical memory》英文全文（SMS 模型三层结构逐字）+ 中科院心理所《心理科学进展》《自传记忆提取的神经机制及其研究方法》PDF 摘要（WebFetch 直链本地回退禁用如实登记）+ 超星慕课《自我记忆系统理论》+ PMC2834574《Autobiographical Memory Specificity and Emotional Disorder》全文逐字。均 2026-12-08。

## WB 已落地清单（防重复 · 截至 r905）
- VI 已落地（部分）：Bland-Altman/评分者间信度/MSA GR&R/生存分析/DeLong/Brier/Grubbs/校准斜率/Egger/竞争风险/DCA/验收抽样OC/FDR-BH/Kappa-Alpha/辛普森/PR-AP/NRI-IDI/嵌套CV/多重插补/贝叶斯因子/GRADE/Bootstrap/V&V/VIF/BVA-EP/PSM r905A。
- RI 已落地（部分）：FRAM/HRO/AAR/AcciMap/公正文化/变更分析/Tripod Beta/MORT/偏差正常化/HAZOP/鱼骨/Kolb/Premortem/瑞士奶酪/LOPA/5Whys/SA/GSN/CIT/群体思维/海因里希/24Model/PIR/sensemaking/STPA/欣赏式探询/Turner/KPT/FMEA/蝴蝶结/CDM/ECFC+STEP r905B。
- MI 已落地（部分）：加工层次/生成效应/检索即改写/遗忘双机制/前瞻记忆/TMS/RIF/睡眠巩固/DRM/定向遗忘/编码特异性/前摄倒摄/SRE/工作记忆/记忆宫殿/蔡加尼克/TOT/间隔遗忘曲线/七宗罪/元记忆/预测试/图式重构/启动效应/CIE/武器聚焦/EFT/程序性记忆/冯雷斯托夫/潜隐记忆/边界扩展/部分线索效应/自传体记忆SMS r905C。
- 已判重作废（勿再选）：Bland-Altman、蝴蝶结分析、前摄倒摄干扰、程序性记忆、冯雷斯托夫孤立效应、Tulving 语义记忆（豆包自留地配套词）、FMEA、舌尖现象TOT、遗忘曲线、因果因素图（本轮选 ECFC 落地）、语义记忆 agent 工程（CI 域）。
