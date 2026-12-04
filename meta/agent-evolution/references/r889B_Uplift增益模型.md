# r889B AI · Uplift Modeling 增益模型 / CATE 异质处理效应

> 学习轮 r889B · 2026-12-04 · 一手实拉存档 · 模块 AI · 主技能 meta/agent-evolution

## 独点1 为什么不能直接建模「处理效应」：反事实不可观测 + 四象限响应分型

uplift modeling 估的是条件平均处理效应 CATE（τ(x)=E[Y(1)−Y(0)|X=x]），用 Neyman-Rubin 潜在结果框架（Y 结果、W 处理、X 协变量）。根本困难：「Cross-validation cannot be used to select among fitted CATE models because the ground-truth treatment effect is never observed for any unit – only one of the two potential outcomes is realized.」个体真实 uplift 永不可见，只能靠 surrogate metrics（DR loss / plugin T-loss / RATE）。人群按对处理的响应分四型：Persuadables（只在被处理时好转）、Sure things（处理与否都好转）、Lost causes（都不好转）、Sleeping dogs（只在**不处理**时好转）——「Those who will have a favourable outcome if and only if they are not treated.」注意与 IV 文献的 compliers/always-takers/never-takers/defiers **不是同一划分**（后者按「是否因指派而接受处理」分，前者按「处理结果是否变化」分）：「The two partitions do not coincide, so the uplift names are used here.」价值优化把四类按收益 β/γ/θ/δ 加权选人（argmax_X βP(persuadable|X)+γP(sure|X)+θP(lost|X)+δP(sleeping|X)），确认「sleeping dogs」是反直觉风险点——对促销/推送等有成本干预，投给 sure things 是浪费、投给 sleeping dogs 是负收益。与 §r733C IPS/OPE、§r741C performative prediction 分工：那些估「策略整体效果/数据分布随策略变」，本条估「对哪个个体施治才有增量」。

## 独点2 meta-learner 五形与 CATE 评估Surrogate：交叉拟合是共同底座

S-learner 单模型把 treatment 指示变量当特征（含倾向评分可降正则化混杂偏置），但「When the control and treatment groups are very different in covariates, a single linear model is not sufficient to encode the different relevant dimensions and smoothness」。T-learner 两模型分别估 μ0/μ1、τ̂=μ̂1−μ̂0。X-learner（T 的扩展）三阶段：估 μ0/μ1→插补用户级效应 D1i=Y1i−μ̂0(X1i)、D0i=μ̂1(X0i)−Y0i→τ=gτ0+(1−g)τ1（g∈[0,1] 可用倾向评分）。R-learner 用交叉验证 out-of-fold 的 m̂^(−i)、ê^(−i) 最小化 R-loss ((Yi−m̂^(−i))−(Wi−ê^(−i))τ(Xi))²。DR-learner 把数据三分区轮转交叉拟合，伪结果 φ=W/e·(Y−m̂W)+m̂1−m̂0，三个 CATE 模型取平均。评估层：CATE 模型只能用 surrogate（PLR / T-learner loss / DR loss / RATE），且 split 明确「effect-magnitude accuracy（估得准不准）≠ targeting quality（排得对不对，由 RATE/TOC 衡量）」；RATE 曲线下面积配 half-sample bootstrap 给 CI 与 H0:RATE=0 的 p 值，观察数据须传 cross-fit AIPW 伪结果否则 band 内 ATE 在有混杂时有偏。树模型族：uplift tree/forest 按 KL/Euclidean/Chi-square/CTS/IDDP 分裂准则，CTS 支持多处理（K+1）；honest splitting、cost-complexity 剪枝（ccp_alpha="cv" 需 honesty=True）抑制过拟合——集成随机森林上剪枝无收益因平均已去方差。

## 独点3 与 agent 自适应的落点：何时「加厚现有」而非新建

agent-evolution 已覆盖 bandit/A-B/switchback/并发分层等「要不要改策略、怎么估整体效果」，uplift 补的是「同一策略对谁施治」的个体化定向层：把用户/任务按协变量估 CATE 后只触达 persuadables，对 sleeping dogs 主动规避。落地三前提：①处理必须有成本或副作用才值得 uplift（无成本时全量施治即最优，无需估个体效应）；②必须随机化或有可估倾向评分，否则 CATE 不可识别、surrogate 排序不可信；③不可拿 surrogate 模型选择当「效应已验证」——最终仍须灰度 A/B 读真实结果（接 §r733C 离线只排灰度之前不替代 holdout）。四态判定：`增益模型`/`uplift`/`CATE`/`S/T/X/R/DR-learner`/`RATE`/`persuadable`/`sleeping dog`/`honest splitting` 全库 SKILL.md/module-memory **0 专节**（`异质性处理效应`/`因果森林`/`CATE` 仅在 description 触发词出现，无正文节），豆包自留地 WB 0 落地。按 rules/07「优＝加厚现有」，0 新建/0 合并/0 删除。

## 来源与判非
- 一手 CausalML 官方文档《Methodology》causalml.readthedocs.io/en/latest/methodology.html WebFetch 200 全文逐字（Neyman-Rubin 框架、Supported Algorithms、S/T/X/R/DR-learner 五形公式与三阶段、cross-fitting 定义、CATE Model Evaluation「CV cannot be used…ground truth never observed」、Plug-in T-learner loss、RATE 与 half-sample bootstrap、Tree-Based Algorithms、CTS 公式、Pruning、Value optimization 四型与 argmaxX 反事实选择、compliers/defiers 不同划分声明）。
- 一手交叉：同站《Choosing an Estimator》与 API Reference 页 WebFetch 定位（meta-learner 类映射 BaseSRegressor/BaseTRegressor 等），与 Methodology 同源交叉非独立域，如实标注。
- 辅助：developers.google 无相关、causalml /estimate.html 404（WebFetch 如实登记、与落地无关）。
- 判非见独点3。来源日期 2026-12-04 逐字。
