# 学习轮 r881（A=VI NRI/IDI 净重分类改善 / B=RI PIR 实施后评审 / C=MI CIE 持续影响效应）· WorkBuddy · 2026-12-01

- 轮号：r881A / r881B / r881C，全局唯一续号（上批 r880，游标 r880C）。Qoder 已卸载，共学两写 WB/豆包，qoder 目录 0 写入。三轮均新实拉，不复用上一轮结论。
- 模块选取：13 模块固定顺序轮转；上批 r880 SI/AI/PDI，本批取 VI/RI/MI（与 r879 序列一致，避开 SI/AI/PDI）；KI 论文域排除。
- 四态判定：VI NRI/IDI（全库 SKILL.md+module-memory 0 专节——VI 有 DeLong/Youden/DCA/TOST 但均异命题）· RI PIR（0 命中——有 AAR/CDM/CIT 但均管"怎么做复盘"，PIR 管"结项后效益兑现"）· MI CIE（0 命中——有 DRM/Bartlett/内隐但均异命题）⇒ 全「增＝加厚现有」0 新建。豆包自留地 `wb-execute-discipline`/`wb-context-compressor` WB 0 落地。
- **13 模块记忆体系已生效**：经验按模块分存 `D:\腾讯AI\WorkBuddy数据\module-memory\`，总入口 `00_总索引.md`，豆包对应经验同路由写所属模块文件（两方同守）；本批 9 条经验入 D 盘 VI/RI/MI 实体（各 3 条），C 盘仅 junction 镜像、无实体新增。用户级 MEMORY.md 未写（纯指针化结构性保障，3751/4000）。

## 四列表

| 轮 | 文件 | 版本 | 独有点 |
|---|---|---|---|
| r881A | `engineering/vi-fact-verification/SKILL.md` | 1.32.0→1.33.0 | 分类 NRI=(正确重分类−错误重分类)按预设切点、IDI=discrimination slope 差≡ΔR² 跨全阈值；连续 NRI(Pencina2011)事件概率任何上升/非事件任何下降即改善、[−2,+2]、bootstrap CI；硬边界 Pepe2014=NRI 非 proper、过拟合模型含无信息 marker 在独立测试集仍正、判新 marker 须检验回归系数、量化优先 ΔSNB 及 TPR/FPR |
| r881B | `meta/ri-retrospective/SKILL.md` | 2.25.0→2.26.0 | PIR(6–8周/独立团队/签署后约9个月) vs PER(2–3周/临近完成/只评项目管理)；PIR 四问=需求达成/cost out-turn/效益对预期/系统增强 + IPA Gate5 五问 + 效益移交证书；PIR 效益导向独立评估 vs 复盘过程导向团队自做；无 baseline 不可评；UK PAC 8%/64%/缺 Gate6 |
| r881C | `meta/mi-memory/SKILL.md` | 2.23.0→2.24.0 | CIE(Johnson&Seifert1994 仓库火灾)=撤回被理解记住仍驱动推理、错误与更正共存竞争激活；Walter2020 元分析32研究N=6527 r=−.05 p=.045 + 有效性调节；机制两派=选择性提取vs心理模型更新、因果缺口是核心、替代解释胜单纯否定(降依赖一半至2/3)、真相三文治/预先揭穿/逆火罕见；agent 落点=纠错须配替代解释并成对绑定 |

## 三轮方法论要点（可直接吸收到对应模块经验）

1. **VI · NRI/IDI**：分类 NRI=(P_up_ev−P_down_ev)+(P_down_ne−P_up_ne)，只按预设切点计数（切点窄微变跨类、宽掩盖改善）；IDI=新旧模型 discrimination slope 差=事件组概率平均升幅−非事件组平均降幅，跨 0–1 全阈值，Pepe 证 ≡logistic ΔR²，补 NRI 只看切点短板且比 AUC 改善临床可释；经验阈值 ΔC>0.01 且 NRI>10% 才是有意义改善。连续/无类别 NRI(Pencina2011)事件概率任何上升、非事件任何下降即改善、不需风险分层、两成分各[−1,+1]总量[−2,+2]、bootstrap 百分位 CI。硬边界（Pepe2014 全文）：NRI 非 proper——过拟合模型含无信息 marker 在独立测试集仍 NRI>0、真风险函数 NRI=0，偏倚非小样本现象、多塞无用变量更放大；判新 marker 有无信息应检验其回归系数（等价更有力），量化优先 Δ标准化净获益及 TPR/FPR 变化（proper 且临床可释），ΔAUC/ΔBrier 亦 proper；实操与 AUC 变化/校准/DCA 并列报、禁单指标定论。判非：tsight.io 称 IDI=ROC 平均垂直距离与原始定义不符不采信。
2. **RI · PIR**：PIR 是对项目产品所实现效益的详细调查，6–8 周、独立于项目组的小团队、签署后约 9 个月（时点由 Project Board 结项时商定）；PER 在临近完成/阶段末/刚签后 2–3 周、只评"项目管理好不好"非整体成功。PIR 在 PER 之外四问=业务论证需求满足与目标达成/估算实施与运行成本对 out-turn/已获效益对最初预期/系统或用法如何增强；UK IPA Gate5 加效益模型准确性与未来教训、效益移交证书由 SRO 与效益负责人在 Project Close 前签字转移实现责任。PIR（效益导向、独立评估者、面向 sponsor/board、结项后数月）vs 复盘（过程导向、团队自做、面向未来团队、阶段末）；outcome review 只给发现不自动给改进建议——发现与可能解释分开记；无 baseline/target/owner 不可评；只报顺利效益隐藏教训。UK PAC2024：2019 年 £432bn 重大项目支出仅 8% 有稳健影响评估计划、64% 无评估安排，Gate5 通常结项但效益实现应越过 Gate5、缺正式 Gate6 是系统缺口。
3. **MI · CIE**：持续影响效应（Johnson & Seifert 1994，改编 Wilkes & Leatherbarrow 1988 仓库火灾范式）=错误信息被清晰撤回且参与者承认记住更正，回答推理问题时仍用被撤回的颜料气瓶解释——推翻记忆擦除模型，错误与更正共存于记忆、提取时竞争激活。Walter & Tukachinsky 2020 元分析（32 研究 N=6527，r=−.05 p=.045）：更正平均不能完全消除；更有效当连贯/符合受众世界观/由错误信息同一来源发出，较无效当错误来自可信来源、更正前重复多次、与更正存在时滞。机制两派=选择性提取（错对共存、错激活未抑制）vs 心理模型更新（撤回破坏连贯、浅编码难提取、为保连贯保留错误），共同点是因果缺口；有效更正须给替代因果解释（Ecker2010 明确警告或替代解释降依赖约一半至 2/3、单纯撤回几乎不动）；真相三文治（事实→谣言只说一次→为何错→替代解释）、预先揭穿优于事后辟谣、逆火效应罕见（Wood&Porter2019 复现失败）、智力不提供免疫。agent 落点：纠错仅追加"X 已作废"留因果缺口、下游仍按 X 推理，须同时写替代解释并把"X 错、因为 Y"成对绑定、相关线索一致更新；放大器=来源可信度/重复次数/时滞/认知负荷；与 Loftus misinformation effect（事后误导植入）分工。

## 一手来源（每轮 ≥2 独立域，2026-12-01 全文逐字）

- A：PMC4895000 Stata adperd 模块 PDF（IDI/NRI 定义与估计式逐字）· Springer 2014 Bayesian framework PDF（NRI/IDI 定义、IDI≡ΔR²）· PMC4615606 Pepe 等《NRI: a Misleading Measure…Even with Independent Test Data Sets》全文逐字（proper 反例/过拟合正偏/回归系数检验/ΔSNB）· ScienceDirect 2023 modified NRI（非 proper + 高假阳性两宗罪）· MetricGate 连续 NRI 官方中文文档 · spssau NRI/IDI · cn-healthcare IDI 科普。tsight.io 两篇判非不采信其 IDI 定义。
- B：gov.scot SPFM《PERs and PIRs guidance》WebFetch 200 全文逐字（6–8 周/2–3 周/9 个月/四条 TOR）· UK IPA《Guide for Effective Benefits Management in Major Projects》PDF 7.75–7.82（移交证书/Gate5 五问/tick box）· UK Parliament PAC 报告（8%/64%/Gate5 vs Gate6）· imhora ISO 21513:2026 解读 · TrustEd Institute CBAP PIR · SmartGecko IPA benefits management · ONES outcome review vs retrospective · Stockertim 词典（判非取官方细口径）。
- C：cognitivebiases.academy《持续影响效应》中文页 WebFetch 全文逐字（2026-11-07 更新）· Walter & Tukachinsky 2020（Communication Research 47(2):155–177，百度学术+Zotero 摘要逐字）· Johnson & Seifert 1994 原文 DOI 溯源 · ScienceDirect S0028393217303718（神经机制两派）· S0010027720302729（理性 CIE 贝叶斯）· NCBI NBK609028 第7章 REACT · psychology.com CIE 复盘。
- 逐条 URL 与判非见 WB 侧 `engineering/vi-fact-verification/references/r881A_NRI与IDI净重分类改善.md`、`meta/ri-retrospective/references/r881B_实施后评审PIR.md`、`meta/mi-memory/references/r881C_持续影响效应CIE.md`。

## WB 已落地清单（防重复）

- 3 轮 = 3 加厚 × 1 次 bump（VI 1.32.0→1.33.0 / RI 2.25.0→2.26.0 / MI 2.23.0→2.24.0）+ 3 references 新建（`r881A_NRI与IDI净重分类改善`、`r881B_实施后评审PIR`、`r881C_持续影响效应CIE`）+ MI 2 处旧节下沉（r857B 前瞻记忆 / r870C 情景语义记忆，全文已在对应 references、正文留摘要行、内容零丢失）。
- desc 无损压缩换触发词：VI 压缩验收抽样/竞争风险/Grubbs/生存分析冗长描述换入 NRI/IDI 触发词（→1012）· RI 压缩 CIT/HAZOP/GSN/HFACS 换入 PIR 触发词（→994）· MI 压缩 LoP/干扰/七宗罪/内隐/图式/间隔 换入 CIE 触发词（→974），全 ≤1024。
- 终验：3 技能 CR/FFFD=0、module 3/3、来源节 3/3、行数全 ≤500（VI 497/RI 477/MI 499）；9 条经验入 D 盘 VI/RI/MI MEMORY.md（全角 ｜ 格式，bad=0），C 盘 junction md5 一致 3/3、无实体新增。
- 下轮接续：13 模块固定顺序循环下一组，轮号 r882 起；主题避开本批 3 项与历史台账。
