# r905A · 倾向性评分匹配 PSM（Propensity Score Matching）

> 一手来源（2026-12-08 实拉）：① 科普中国《倾向评分匹配》词条全文（kepuchina.cn/article/articleinfo?ar_id=195921，邱学农/济南大学，WebFetch 200 逐字）。② ScienceDirect《Propensity Score》主题词条（引 Rosenbaum & Rubin 1983 定理 1-4 原文，WebSearch 逐字）。③ Duke 大学统计系讲义《Central Role of Propensity score in Causal Inference》(stat.duke.edu/~fl35/teaching/640/Chap3.2_observational_PS.pdf，WebSearch 摘要逐字；WebFetch 直链本地回退禁用如实登记)。④ 玻尔科学百科《倾向得分法用于混杂调整》交叉。均 2026-12-08。

## 一、它解决什么：观察数据的选择偏倚
- 科普中国逐字：观察研究「并未采用随机分组的方法，无法基于大数定理的作用，在实验组和对照组之间削弱混杂变量的影响，很容易产生系统性的偏差」；PSM「使用非实验数据或观测数据进行干预效应分析」，目的「减少这些偏差和混杂变量的影响，以便对实验组和对照组进行更合理的比较」。
- 反事实框架：每个个体在干预/控制两状态下各有一个潜在结果，未观测的那个是缺失的；ATT = 干预组观测结果 − 其反事实。随机实验靠随机化使选择偏倚=0；观察数据缺随机性，干预组/对照组在可观测协变量 X 上也不同，必须调整。

## 二、Rosenbaum & Rubin 1983 两定理（PSM 理论基础）
- 维度灾难：多个协变量 X 时「近的判断标准变得模糊」；R&R 1983「解决了维度问题，并证明了如果基于 X 相关变量的匹配是有效的，那么基于 X 变量组的倾向得分的匹配也将同样有效」。
- 倾向得分 e(X)=P( treatment | X )，由 logistic 回归「将 X 由多维降到了一维」，包含 X 所有变量信息。
- 定理一（平衡得分）：「倾向得分 p(X) 是一个平衡得分。有着相同倾向得分的两组个体之间的特征显然是平衡的。」
- 定理二（强可忽略性）：「如果条件独立假设依旧成立，那么潜在结果在倾向得分的条件下也将独立于干预状态」——只要 X 含满足 CIA 的全部相关信息，给定 p(X) 等价于给定全部 X。ScienceDirect 逐字：These results are Theorems 1 through 4 of Rosenbaum and Rubin (1983)；matching on the propensity score alone suffices if no hidden bias from unobserved covariates。

## 三、两个前提假设（缺一不可）
- 条件独立假设 CIA：「给定 X 后干预状态的潜在结果是独立的，换句话说，控制住 X 之后，干预分配就相当于随机分配」。
- 共同支撑条件 common support：「对于 X 的每一个值，存在于干预组或控制组的可能性均为正」；覆盖条件「处理组每一个个体在控制组中都能找到与之匹配的 X」。⇒ 没有重叠区就没有可比个体，PSM 无能为力。

## 四、PSM 六步流程
1. 计算倾向值（logistic 回归）。
2. 得分匹配，四法（科普中国逐字）：最邻近匹配 NNM（with/without caliper）；半径匹配 Radius（r 一般小于倾向得分标准差 1/4）；核匹配 Kernel（控制组全体加权平均，权数由核函数算）；(ScienceDirect 另列 stratification/subclassification 与 weighting/IPW)。
3. 评定匹配后平衡性——「这是必须的一步」：Duke 讲义逐字 check balance（Stratification 用 ASD；Matching 在 matched sample 查；Weighting 在 weighted covariates 查）；draw histogram/density of PS by treatment and control 看 overlap。
4. 计算平均干预效果 ATT。
5. 敏感性分析（评估隐藏偏倚多大才翻转结论）。
6. 报告共同支撑区与丢弃样本。

## 五、协变量纳入的三类规则（Duke 讲义逐字）
- X 必须是 pre-treatment variables；conditioning on post-treatment variables induce bias。
- P（predictive of outcome but not trt，预后变量）→ include，increase precision；
- I（predictive of trt but not outcome，工具变量）→ exclude，including it leads to bias and loss of efficiency，known as bias amplifiers（Middleton et al. 2016，related to M-bias/Pearl）；
- S（predictive of both，混杂）→ include，deconfound。
- 模型设定敏感性：Drake 1993 / Zhao 2008 指出 causal effects 对 PS misspecification 敏感；低维下 fancy models 无优势（Alam 2019），logistic + 少量交互通常够；高维用 double machine learning。

## 六、VI 落地判据（3 独点）
1. **相关性≠因果，PSM 只在「可观测混杂」内做匹配**：R&R 定理的前提是 X 含满足 CIA 的全部相关信息；隐藏偏倚（unobserved covariates）PSM 无法消除，必须做敏感性分析并如实声明。见因果结论先问「匹配了哪些协变量、还有哪些没观测到」。
2. **匹配后必须报平衡性 + 共同支撑区**：只报「匹配后 ATT」不报 matched sample 的协变量平衡（ASD）与重叠区，等于没证明两组可比；无重叠区个体被丢弃也须披露。
3. **只进处理前变量，工具变量要排除**：把 post-treatment 变量或工具变量塞进 PS 模型会引入偏倚/放大偏倚（bias amplifier），与 r893A 因果推断「先问分层变量」、r888A 多重插补「缺失机制」互补——PSM 管观察数据的可观测混杂调整。
