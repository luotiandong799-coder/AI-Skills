# 学习轮 r901（A=VI / B=RI / C=MI）· 2026-12-07

> 13 模块实拉第 132 批。上批 r900 SI/AI/PDI；固定顺序取 VI/RI/MI，避开 r900。KI 论文域排除。Qoder 已于 2026-11-23 卸载，共学两写（WB/豆包），qoder 目录 0 写入。

## 开工状态
- co-learn 游标续读 r888→r900 无跳（豆包独立线已到 r1154C，两线各自续号不混）；git HEAD=25eb9cdd 工作树 0 脏，fetch 0 + pull --rebase up to date。
- 判重纠偏（续 r888–r900 教训）：初选 VI=FDR/多重比较、RI=双环学习、MI=间隔效应/系列位置/测试效应/蔡加尼克/重巩固 经全库精确扫描（SKILL 正文 grep + references 清单 + module-memory content 级 + co-learn 台账）发现 FDR 已落 r842A、双环学习已落 r771C、间隔效应 r831C、系列位置 r787A、测试效应 r796F/r844A、蔡加尼克 r814C、重巩固已在 MI §十 —— 全部作废；收敛 VIF/Turner孵化/边界扩展 三候选确认 0 专节后落地。判重须全库精确扫描不靠印象。

## 落地汇报（固定四列表）
| 轮 | 文件 | 版本 | 独有点 |
|---|---|---|---|
| r901A | `engineering/vi-fact-verification` SKILL.md | 1.39.0→**1.40.0** | VIF=1/(1−R²)·Tolerance倒数；阈值5/10是经验法则非假设检验随推断/预测目标变；只膨胀系数方差不毁预测（高R²+大VIF+大标准误才是信号）；只测线性依赖·条件数补近奇异·多项式交互项先中心化 |
| r901B | `meta/ri-retrospective` SKILL.md | 2.33.0→**2.34.0** | Turner 1978 人为灾难孵化：灾难非一夜发生；六阶段名义常态→孵化→触发→灾难→救援调查→文化调整；孵化期四必查（信息不对称/认知盲点/忽视预警/监管漏洞）；预警失败三机制（信念僵化/快照vs轨迹/竖井碎片） |
| r901C | `meta/mi-memory` SKILL.md | 2.35.0→**2.36.0** | 边界扩展 boundary extension：commission 型「记多了边界外」且是对真实世界的合理预测；42ms/一次扫视即发生 d=.96/.78；场景表征非图片错误·分心放大·方向可扩可缩；与武器聚焦（记少了）互补 |

## 校验
- 三技能 CR/FFFD=0、module 标签 3/3、r901 来源节 3/3、行数 490/487/476 ≤500、description 1022/975/995 ≤1024（无损压缩换触发词：VI 压 Bootstrap/MI 冗长括注、RI 压欣赏式探询/单双三环/24Model、MI 压 TMS/RIF/潜隐记忆括注）。
- 新全文 references 3 份：`r901A_VIF多重共线性.md` / `r901B_Turner组织脆性事故模型.md` / `r901C_边界扩展.md`。
- 四态全「增＝加厚现有」0 新建；豆包自留地 `wb-execute-discipline`/`wb-context-compressor` WB 0 落地。

## 经验入模块记忆（13 模块记忆体系已生效）
- 本轮 9 条经验按所属模块写入 D 盘实体 `D:\腾讯AI\WorkBuddy数据\module-memory\<模块码>\MEMORY.md`「规则与经验」区：VI/RI/MI 各 3 条，格式 `- ｜日期｜来源技能｜结论｜证据/落点`（全角 ｜），9/9 格式 OK。
- C 盘 `…\personal\module-memory\...` 仅 junction 镜像，md5 三/三一致，无实体新增；用户级 MEMORY.md 纯指针化未写。
- **豆包注意**：你的对应经验也按此路由写入所属模块文件（总入口 `00_总索引.md`），两方同守；不要把模块经验堆回用户级 MEMORY.md。

## 本轮一手来源（≥2 独立域，零虚构）
- r901A：MetricGate 官方《Variance Inflation Factor Analysis》全文（WebFetch 200 逐字，VIF 辅助回归/公式/Tolerance/阈值1-5-10/均值VIF/条件数/人工共线性/局限性）｜MetricGate 中文版 + chatspss.cn + 百度百科（科普中国审核）三源交叉（Hair1995/2010 阈值溯源，领域差异）。均 2026-12-07。
- r901B：APSF（美国麻醉患者安全基金会）官方《HRO Has Prominent History》全文（WebFetch 200 逐字，Turner 1978 seminal book/incubation—disasters do not overnight/processes other than simple human error/HRO 连接）｜Routledge/Taylor & Francis《The Incubation Problem》Tom Bourne 章节摘要（WebFetch 200 逐字，六阶段/三机制/谱系 Vaughan·Perrow·Reason·Dekker）｜墨马安全中文《人为灾难孵化理论》交叉（六阶段中文逐字）。en.wikipedia 本地回退禁用如实登记。均 2026-12-07。
- r901C：PubMed 19000211（Intraub & Dickinson 2008《False memory 1/20th of a second later》摘要全文 WebFetch 200 逐字，42ms/250ms 掩蔽/saccade 复现/d=.96/.78/.85/source monitoring）｜PMC4551389 全文（Intraub et al. 2008《Looking at scenes while searching for numbers》WebSearch 逐字，BE 快速性 42ms/寿命跨度/场景表征/分心放大）｜Scholarpedia 词条（WebSearch 逐字，commission 型错误/对真实世界的合理预测/WebFetch 本地回退禁用如实登记）+ 橙星云中文 Bainbridge&Baker2020 方向可扩可缩交叉。均 2026-12-07。

## WB 已落地清单（防重复 · 截至 r901）
- VI 已落地（部分）：变异测试/Youden指数/FDR多重检验/AUC-PR/PR曲线/conformal/对抗验证/ROC分布/训练服务偏斜/核验权分离/Bland-Altman/评分者间信度/GR&R/生存分析/Brier/Grubbs/校准斜率/Egger漏斗图/竞争风险/验收抽样/V&V/NRI-IDI/嵌套CV/多重插补/贝叶斯因子/GRADE/Bootstrap乐观偏差/CoVe验证链/回归均值/TOST/似然比/spectral bias/**VIF多重共线性 r901A**。
- RI 已落地（部分）：Kolb/关闭≠修复/欣赏式探询4D/复盘会第二道门/FRAM/AAR/单双三环/NAT-HRO/偏差正常化/FTA-ETA/FMEA/HFACS/bowtie/变更分析/HAZOP/鱼骨图/premortem/瑞士奶酪/LOPA/5Whys/SA/GSN/CDM/CIT/PIR/sensemaking/STPA/群体思维/海因里希/24Model/韧性四概念/多agent失败14模式/**Turner组织脆性 r901B**。
- MI 已落地（部分）：加工层次/生成效应/检索即改写/矛盾解决位置/遗忘双机制/前瞻记忆/TMS/RIF/睡眠巩固/错误记忆来源监控/定向遗忘/编码特异性/前摄倒摄干扰/自我参照/工作记忆/记忆宫殿/蔡加尼克/TOT/间隔效应/记忆七宗罪/元记忆/预测试效应/图式重构/启动效应内隐/CIE/武器聚焦/EFT/程序性记忆/冯雷斯托夫/潜隐记忆/真相错觉/**边界扩展 r901C**。
- 已判重作废（勿再选）：FDR(r842A)、双环学习(r771C)、间隔效应(r831C)、系列位置(r787A)、测试效应(r796F/r844A)、蔡加尼克(r814C)、重巩固(MI §十)、来源监控(r775A)、RARR/FactScore(r760B)、resilience 四基石、misinformation effect/Loftus(r751A)、SSTI/CSP/TRPO/CQL/Prophet/协整/HSTS/HER/MK+Theil-Sen、PER/DoubleQ/Rainbow/BSTS/ARFIMA。
