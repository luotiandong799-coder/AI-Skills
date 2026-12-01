# r881A · NRI / IDI 净重分类改善（VI · 2026-12-01 实拉）

## 定义与公式（一手逐字）
- 分类 NRI（Pencina et al. 2008）= 正确重分类比例 − 错误重分类比例 = `(P_up_ev−P_down_ev)+(P_down_ne−P_up_ne)`；P_up_ev=有事件者被上调的比例，P_down_ev=有事件者被下调（错误），P_down_ne=无事件者被下调（正确），P_up_ne=无事件者被上调（错误）。分量可分别报 NRI_ev 与 NRI_ne。
- IDI（integrated discrimination improvement，Pencina 2008）定义 `(IS_new−IS_old)−(IP_new−IP_old)`（IS=对全部 cut-off 的敏感度积分、IP=1−特异度积分）；估计式 `绝对IDI=(P̄_new,events−P̄_old,events)−(P̄_new,nonevent−P̄_old,nonevent)`，重排后即新旧模型 discrimination slope 之差。Pepe 等证明 IDI 等价 logistic 回归 R² 变化。相对 IDI=判别斜率增量/旧模型斜率。
- 经验阈值（Folsom 2013 经 ScienceDirect 词条）：ΔC-statistic > 0.01 且 NRI > 10% 视为有临床意义的改善。
- 连续 / 无类别 NRI（Pencina, D'Agostino & Steyerberg 2011, Stat Med 30(1):11-21, PMID 21204120）：每个体的概率变化只要方向正确即计入，无需预设风险分层；两成分各 [−1,+1]、总量 [−2,+2]；nricens::nribin 实现、bootstrap 百分位 CI。

## 三独点
1. 分类 NRI 只看预设切点——切点窄则微小概率波动跨类、宽则掩盖真实改善；IDI 补"跨所有阈值整体改善"，AUC 虽也跨阈值但临床不可解释，IDI 展示"被正确重新判别的比例"。
2. 连续 NRI 的动机正是分类 NRI 对分层敏感；在风险分层不存在/有争议时用；应与 AUC 变化、校准、DCA 并列报。
3. 硬边界（Pepe 2014 全文）：NRI 非 proper——过拟合模型含无信息 marker 在独立测试集仍 NRI>0，真风险函数 NRI=0："the NRI statistic tends to be positive even in this setting points to a fundamental problem"；偏倚非小样本现象、多塞无用变量放大；重新校准可大幅降低膨胀但实践难保证。判断新 marker 有无信息应检验其回归系数（等价更有力）；量化改善优先 ΔSNB(t) 及其 TPR/FPR 成分（proper 且临床可释），ΔAUC/ΔBrier 亦 proper。

## 来源与判非
- PMC4895000《Stata Modules for Calculating Novel Predictive Performance Indices for Logistic Models》PDF（IDI/NRI 定义与估计式逐字）。
- Springer《A Bayesian framework for estimating the incremental value of a diagnostic test in the absence of a gold standard》PDF（NRI=增加被正确重分类患者比例、IDI=0–1 全阈值连续版、IDI≡ΔR² 逐字）。
- PMC4615606 Pepe 等《The Net Reclassification Index (NRI): a Misleading Measure of Prediction Improvement Even with Independent Test Data Sets》全文逐字（proper 反例/过拟合正偏/回归系数检验/ΔSNB 推荐）。
- ScienceDirect 2023《A modified net reclassification improvement statistic》（非 proper + 高假阳性两宗罪、L1 距离修正、2019–2021 被引 >800 次）。
- MetricGate 连续 NRI 官方中文文档（范围 −2~+2、bootstrap、与类别 NRI 及 DeLong 互补、并列回报）。
- spssau NRI/IDI 帮助页（公式与 Pencina 2011 文献溯源）。
- cn-healthcare《两个预测模型比较，再教你一招 IDI》（NRI 只考虑切点、IDI 补整体改善）。
- 判非：tsight.io 把 IDI 描述为"ROC 曲线平均垂直距离"与 Pencina/PMC4895000 原始定义（discrimination slope 差）不符，不采信；仅取其对 NRI 依赖校准、不平衡数据集敏感的提醒。

## 与既有节分工
§r822A DeLong 比两条 ROC 的 AUC 差、§r810A Youden 选阈值、§r835A DCA 净获益、§r796D TOST 等效性——本章专管"按重分类比例/概率位移计改善"的指标及非 proper 陷阱。
