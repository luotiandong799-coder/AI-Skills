# r1356A · AIC / BIC / AICc 信息准则

> VI · 2026-12-15 实拉，≥3 独立域一手；UQpy 官方文档（公式+拟合+惩罚+最小化）+ Stata 官方《IC note》（不可比陷阱 streg vs stcox + AICc/CAIC）+ PMC 两张公式表（PMC9041887 时序定阶 / PMC7577049 相对拟合指数）交叉。Burnham & Anderson 2002 原始出处。

## 一、定义与三个公式

模型选择 = 给一组候选模型+数据，选一个既解释数据又好（模型证据高）的模型；同等解释力下选最简单（Ockam razor）。三个准则都含**拟合项 + 复杂度惩罚项**，最小者胜出（UQpy 逐字 `The best model is the one that minimizes the criterion`）。

| 准则 | 公式 | 惩罚项 |
|---|---|---|
| AIC | `AIC = 2k − 2ln(L̂)` | 2k |
| BIC | `BIC = ln(n)·k − 2ln(L̂)` | k·ln(n) |
| AICc | `AICc = AIC + 2k(k+1)/(n−k−1)` | AIC 的小样本修正 |
| CAIC | `CAIC = −2lnL + k(ln N + 1) = BIC − k` | 一致版（Bozdogan 1987） |

k=刻画模型的参数数、L̂=似然函数最大值、n=数据点数。`−2ln(L̂)` 是拟合项（越大越差），惩罚项随复杂度上升。所有准则都是在**候选集合内**选最小的那个。

来源逐字（UQpy 文档）：`Given models of same explanatory power, the simplest model should be chosen (Ockam razor)`；`The best model is the one that minimizes the criterion. All three formulas have a model fit term ... and a penalty term that increases as the number of model parameters (model complexity) increases.` 参考：`Burnham, K. P.; Anderson, D. R. (2002), Model Selection and Multimodel Inference: A Practical Information-Theoretic Approach (2nd ed.), Springer-Verlag, ISBN 0-387-95364-7`。

## 二、★不可比陷阱（最关键的落点）

Stata《IC note - Calculating and interpreting information criteria》逐字警示：跨不同 estimation command 比较 BIC/CAIC/AICc 时要当心——

- 若不同命令对「observations / independence」定义一致，退回同命令情形，可比；
- 若「the events used over which the likelihood function is calculated」不同，「the information criteria may not be comparable at all」；
- 原文例：`streg` 用实际生存时间（actual survival times）为事件，`stcox` 用风险池内的失败、以失败发生时刻为条件（failures within risk pools, conditional on the times at which failures occurred）——二者不可比；
- 解决：用 `n()` 选项显式指定要用的 N；同一 Likelihood 定义才可比。
- 判定：先问「这两个模型的似然是否建立在同一个事件集/观测定义上」，不同则数字不可比。

## 三、小样本偏差与目标差异

- AIC 小样本有偏：Stata 逐字 "when sample size is small, AIC is biased, and Burnham and Anderson (2002) suggest to use AICc"；AICc=AIC+2k(k+1)/(N−k−1)，n→∞ 时惩罚项消失、AICc→AIC。
- BIC 惩罚 k·ln(N) 随 N 增长比 AIC 的 2k 更重 → 更偏简洁模型；AIC 目标偏预测/KL 最优、BIC 目标偏真模型识别，换成哪个准则=换选择目标，不可事后挑最小当结论。
- 四者（AIC/BIC/CAIC/AICc）都是「拟合 + 复杂度」的合并度量：拟合由 −2lnL 负向度量（越大越差），复杂度由 2k 或 k·lnN 正向度量。

## 四、判据与分工

- 只给候选集合内相对排序，不给绝对拟合优度、不回答「模型够不够好」；绝对问题交 §r899A V&V（规格/产品两层）、拟合优度/校准交 §r829A 校准斜率/H-L、§r824A Brier。
- 与 §r884A 嵌套 CV（同一数据既选超参又报性能）、§r891A 贝叶斯因子（支持 H0 的证据）分工——那些答不同的问题。
- 触发词：AIC BIC AICc CAIC、information criteria、model selection、Burnham Anderson、not comparable、streg stcox、拟合+惩罚、最小者优、Ockam razor。

## 来源（2026-12-15 实拉，≥3 独立域一手，逐字）

- UQpy v4.2.0 官方文档《Model selection using information criteria》 https://uqpyproject.readthedocs.io/en/latest/auto_examples/inference/info_model_selection/ （WebFetch 200 全文逐字：AIC/BIC/AICc 公式、k/L̂/n 定义、最小者优、Ockam razor、Burnham & Anderson 2002 完整引用）——第一独立域·软件官方文档。
- Stata 官方手册《IC note - Calculating and interpreting information criteria》 https://www.stata.com/manuals/ricnote.pdf （WebSearch 逐字摘要：AIC/BIC/AICc/CAIC 定义、小样本 AIC 有偏、跨 estimation command 不可比 + streg/stcox 例、n() 选项、Akaike1974/Schwarz1978/Burnham2002/Bozdogan1987 文献）——第二独立域·统计软件官方手册。
- PMC 表格 T0001（J Appl Stat 2020, PMC9041887） https://pmc.ncbi.nlm.nih.gov/articles/PMC9041887/table/T0001/ 与 PMC 表格 T2（Front Psychol 2020, PMC7577049） https://pmc.ncbi.nlm.nih.gov/articles/PMC7577049/table/T2/ （WebSearch 逐字：AIC=−2logL+2k、BIC=−2logL+k·log(n)、AICc=AIC+2P(P+1)/(N−P−1)、aBIC、CAIC=BIC−P、k/n/LL 定义）——第三独立域·同行评议论文表格。

诚信：Stata PDF 直链 WebFetch 返回二进制被拒，改用 WebSearch 逐字摘要如实登记，未虚构 PDF 正文；Burnham & Anderson 2002 由 UQpy 官方引用页给出，未直接读原书。
