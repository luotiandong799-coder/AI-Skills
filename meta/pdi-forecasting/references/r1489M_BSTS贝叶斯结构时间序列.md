# r1489M · BSTS 贝叶斯结构时间序列（PDI · 2026-12-20 实拉）

> 判重五重锁：SKILL 节标题 + refs 目录（61 篇无同名，有 r817C CausalImpact 反事实预测但 BSTS 为其底层模型、非同一主题）+ module-memory/PDI（mm=0）+ co-learn 全库 0 专节；四态=增（加厚现有 pdi-forecasting）。与 r817C CausalImpact（应用层方法）分工：本条讲 BSTS 状态空间分解与 spike-and-slab 变量选择，是 CausalImpact 的引擎。

## 一、状态空间分解
- BSTS 把时间序列表示为若干潜在结构成分之和，每个成分按状态空间模型演化；贝叶斯框架加 spike-and-slab 先验做自动变量选择、对控制成分平滑度的方差参数放先验（bayesianstatistics.com/Bayesian_Structural_Time_Series）。
- 观测方程 `y_t = Z_t α_t + ε_t, ε_t~N(0,H_t)`；状态方程 `α_{t+1} = T_t α_t + R_t η_t, η_t~N(0,Q_t)`。常见成分：
  - **局部水平趋势** `μ_{t+1}=μ_t+δ_t+ω1t, δ_{t+1}=δ_t+ω2t`（局部线性趋势）；
  - **季节** `γ_{t+1} = −Σ_{j=1}^{s-1} γ_{t-j} + ω3t`（周/月周期，七日期望和为零）；
  - **回归** `β_t x_t`（静态或时变系数）（bayesianstatistics.com；topazape.dev/posts/causal-impact-bsts/）。
- 结构序列（Cloudera Fast Forward Labs 报告）把时序拆成趋势+季节+影响效应；状态空间路线涵盖 ARIMA 与卡尔曼滤波，R 包 bsts（Scott & Varian 2014）与 TensorFlow Probability sts 支持该形式（structural-time-series.fastforwardlabs.com）。

## 二、CausalImpact 反事实与 spike-and-slab
- 核心：对干预前序列拟合 BSTS，预测"若无干预"的反事实路径；`impact_t = y_t(observed) − y_t(counterfactual)`，累积效应是 post 期求和。关键在反事实有**完整后验预测分布**，故因果效应带可信区间而非点估计（bayesianstatistics.com；metricgate.com/docs/zh-tw/synthetic-control-state-space）。
- **spike-and-slab 先验**：每个系数先验是零点质量（spike=排除）与弥散分布（slab=纳入）的混合，后验纳入概率给出变量相关性度量；从众多候选对照序列中自动选出有效预测因子（bayesianstatistics.com；topazape）。
- Google 原始论文（Brodersen et al. 2015, research.google.com/pubs/archive/41854.pdf）：广告活动 6 周、95/190 DMA 随机处理；模型=局部水平成分（逆 Gamma 先验 s/ν=0.1σ_y、ν=32）+静态回归（spike-and-slab，期望模型大小 M=3、期望解释方差 R²=0.8、50 prior df），10,000 MCMC 样本；结果：+88,400 次点击（+22%，95% 可信区间 [13%,30%]），活动结束后约 1 周收敛。
- **vs 合成控制 SCM**：SCM 系数约束 w_j≥0 且 Σw_j=1（凸组合，受试需在 donor 凸包内），点估计无选择不确定性；BSTS 系数符号/和无约束、由局部水平 μ_t 吸收水平差异，可外推但强依赖模型结构与先验，选择不确定性由后验表达（topazape）。
- **vs DiD**：DiD 需平行对照组；BSTS 用干预前序列+同期未受影响的协变量即可构造反事实，适用于无法实验但观测序列丰富的场景（bayesianstatistics.com）。

## 三、假设、诊断与边界
- **关键假设**：对照序列不受干预影响（否则效应被吸收进基线而偏倚）；predictors 与目标关系在干预前后平稳（topazape；inferensys.com）。
- **诊断**：后验预测检查——一步预测误差在 pre 期无自相关；累积绝对误差在干预前稳定（pre-trend 说明拟合差）；换不同 predictor 组合做稳健性检查（inferensys.com）。
- **软件**：R 包 bsts + Google CausalImpact 包，默认出 95% 可信区间、绝对/相对效应、后验尾区概率（贝叶斯版 p 值）（metricgate；inferensys）。
- **边界**：外推到 pre 期观测范围之外时预测强依赖模型结构与先验；需足够长的干预前序列（示例中 182 天 pre / 61 天 post）（topazape）。
- **与 PDI 既有条目分工**：r817C CausalImpact 是"用 BSTS 做因果影响估计的应用方法"，本条是底层状态空间模型；与 r1455C Hamilton 区制转换（隐离散状态.Markov）、r1461C EKF/UKF（非线性状态估计）分工——BSTS 走线性高斯状态空间+贝叶斯变量选择。

## 来源（≥5 独立域一手逐字，均 2026-12-20 检索）
1. Google Research 原论文 https://research.google.com/pubs/archive/41854.pdf
2. BayesianStatistics BSTS 页 https://bayesianstatistics.com/Bayesian_Structural_Time_Series
3. MetricGate 状态空间合成对照 https://metricgate.com/docs/zh-tw/synthetic-control-state-space
4. topazape CausalImpact 实战（vs DiD/SCM 对比）https://topazape.dev/posts/causal-impact-bsts/
5. Inferensys Causal Impact 词条（诊断与局限）https://inferensys.com/glossary/dynamic-retail-hyper-personalization/a-b-testing-infrastructure-for-ai/causal-impact
6. Cloudera Fast Forward Labs 结构时序报告 https://structural-time-series.fastforwardlabs.com/
