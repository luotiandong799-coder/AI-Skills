# r1455C · Markov 区制转换模型（Hamilton Regime Switching）：把"一个固定参数"改成"隐状态驱动的多套参数"

> PDI · 2026-12-19 实拉 · ≥4 独立域一手逐字交叉 · 四态=增（加厚现有 `meta/pdi-forecasting`），0 新建
> 判重五重锁：SKILL 正文 / refs / module-memory/PDI / co-learn 台账 / 00_总目录 —— `马尔可夫区制` `Markov.?Switch` `MSM` `区制转换` 全 0 专节（有 CUSUM 变点 r1452 前后、HMM 无、GARCH r1412 前后均异命题：CUSUM 是一次性变点检测、MSM 是可逆的循环区制；GARCH 是连续波动率演化、MSM 是离散隐状态跳变）。

## 独点 1 · 隐离散状态 + 转移矩阵 + 期望持续期：参数随区制而变，区制按一阶马尔可夫链演化

- Hamilton (1989, Econometrica 57(2), 357–384) 把线性状态空间的**连续隐状态替换为有限个区制**；条件于区制 S_t∈{1,…,K} 时数据是普通线性-高斯模型，边缘上则捕捉单区制模型做不到的突变（衰退、汇率制度、高/低波动期）。
- 规范式（javiermeseguer wiki 逐字）：`y_t − μ_{S_t} = Σ_{k=1}^r φ_k (y_{t−k} − μ_{S_{t−k}}) + ε_t, ε_t~N(0,σ²)`；`μ_{S_t}=μ_0+μ_1 S_t`，S_t∈{0,1}。转移矩阵 `P=[p_ij]`, `p_ij=Pr(S_t=j|S_{t−1}=i)`, `Σ_j p_ij=1`。
- **期望持续期 = 1/(1−p_jj)**：p_jj 是区制 j 的留存概率。javiermeseguer MS-AR 页的合成例 P=[[0.95,0.05],[0.10,0.90]] ⇒ 两个区制期望持续 20 与 10 个月；halo 的波动率例 P=[[0.97,0.03],[0.07,0.93]] ⇒ 低波动~33 天、高波动~14 天。
- **可按区制切换的块**：条件均值（Hamilton 1989 原始）、新息方差（McConnell & Perez-Quiros 2000 AER 90(5) 1464–1476 的"大缓和"波动区制）、AR 系数、或任意独立子集。切换方差 vs 切换均值决定区制排序口径（financetoolkit 官方文档：不切方差时按均值从低到高排，切方差时按波动从低到高排）。
- **判据**：报"用了区制模型"必须写清 ① 切的是均值/方差/AR 哪一块 ② 区制数 K ③ 转移矩阵四个概率或期望持续期。只说"捕捉了牛熊"不够。

## 独点 2 · Hamilton 滤波给实时概率，Kim 平滑给事后概率：二者不可混用，平滑概率回测是自欺

- **滤波（forward）**：Hamilton (1989) 前向递推给 `Pr(S_t | F_t)`（只用到 t 时刻信息）与对数似然（把隐状态积分掉）。halo 的 MS-GARCH 手写实现逐字：`pred = P.T @ filt[:,t-1]`（一步预测）→ `joint = pred * eta[:,t]`（乘条件密度）→ `filt[:,t] = joint/joint.sum()`（贝叶斯归一化）。
- **平滑（backward）**：Kim (1994, J. Econometrics 60, 1–22) 后向扫给 `Pr(S_t | F_T)`（用全样本）；halo 实现 `trans = (P * filt[:,t][:,None]) / denom[None,:]` → `smooth[:,t] = trans @ smooth[:,t+1]` 再归一化。
- **★回测致命坑（halo 2400 天真值已知模拟逐字）**：用**滤波概率**做无前视择时（高波动概率高就降仓）Sharpe 从买入持有 −0.154 转正到 **0.195**、最大回撤 −61.3%→−23.8%；用**平滑概率**择时 Sharpe 虚高到 **0.412**——"漂亮曲线是作弊"，因为平滑概率偷看了未来。判据：任何 regime-switching 回测必须声明用的是滤波（可交易）还是平滑（仅描述）；决策点只能用滤波概率。
- **估计**：MLE via EM（Hamilton 1990, J. Econometrics 45, 39–70）+ quasi-Newton；statsmodels `MarkovAutoregression` 用多随机起点 `search_reps` 缓解**多局部最优**问题（javiermeseguer MS-AR 页逐字 "well-known multiple-local-optima problem"）。频率派给点估计+标准误，与 MTS 的 Gibbs 全后验不同。
- **判据**：报参数必须写滤波/平滑口径、初始化随机起点数、log-likelihood 收敛值；halo EM 26 次收敛 7402.28→7703.61、估出 σ 0.0069/0.0225（真值 0.007/0.022）、Viterbi 解码准确率 97.1%、滤波硬判 94.3% 是可复现参照。

## 独点 3 · 标签可交换 + 单区制零下不可识别：参数估计有两个必须先设的约束

- **标签交换（label switching）**：区制标签可互换，必须加排序或符号约束（如 `μ1<μ2` 或"state 1 = high variance"）才能钉住唯一参数化——javiermeseguer wiki 逐字 "exactly as in the Mixture Model"。financetoolkit 默认按波动/均值排序就是内置约束。
- **★零下不可识别**：单区制原假设下转移概率不可识别（"nuisance parameters present only under the alternative", Davies 1977 / Hansen 1992），LR 统计量**不服从标准 χ² 分布**——不能拿普通似然比检验判断"有没有区制"。判据：报"显著存在两个区制"必须说明用了什么校正（如 Davies 上界）或Bootstrap LR，不能直接报 p 值。
- **与相邻方法的分工**：vs CUSUM（r1452 前后，一次性变点、累积偏差报警、IRL 无状态概念）——MSM 是**可反复进出的循环区制**；vs GARCH（连续波动率演化、α+β<1 聚集）——MSM 是**离散隐状态跳变**；vs 粒子滤波 SMC（通用状态空间数值滤波）——MSM 有解析滤波递推。预测用途：MSM 更适合"当前处于哪个状态"的概率判断与状态条件预测，不是纯点预测器。
- **判据**：报区制结论必须同时给 ① 标签约束 ② 是否检验了区制数（及用什么检验）③ 滤波/平滑口径。三者缺一，结论不可核验。

## 来源（≥4 独立域一手，2026-12-19 实拉）

1. `https://javiermeseguer.me/wiki/econometrics/concepts/markov-switching-model`（Markov-Switching Model 概念页，全文逐字：定义/离散隐状态/转移矩阵/期望持续期/状态空间 grounding/模型分类/标签交换/零下不可识别/规范式/Hamilton filter/Kim filter）— 第一独立域·一手百科。
2. `https://javiermeseguer.me/projects/msar/markov_switching_python`（MS-AR(p) 波动区制 Python/statsmodels 实战，全文逐字：McConnell-Perez-Quiros 方差区制、Hamilton filter 1989、Kim smoother 1994、EM+quasi-Newton、search_reps 多局部最优、合成 2 区制 AR(2) 真值恢复）— 同域第二页·实现一手。
3. `https://blog.halo26812.eu.org/blog/markov-switching-volatility-hamilton`（Hamilton 波动率 EM 择时，全文逐字：2400 天真值模拟、Baum-Welch EM 26 次、log-lik 7402.28→7703.61、σ 估值、Viterbi 97.1%、滤波硬判 94.3%、滤波 Sharpe 0.195 vs 平滑 0.412 的作弊警告、附完整 numpy 代码）— 第二独立域·一手实现+实证。
4. `https://blog.halo26812.eu.org/blog/markov-switching-garch`（Markov-Switching GARCH，全文逐字：Hamilton 滤波/平滑 numpy 递推、区制条件方差 `hcond[i,t]=ω_i+α(r_{t−1}−μ)²+βhcond[i,t−1]`、合成 4000 天两区制 P=[[0.97,0.03],[0.07,0.93]]）— 同第二域·MS-GARCH 变体一手。
5. `https://www.jeroenbouma.com/projects/financetoolkit/docs/econometrics/markov-regime-switching`（financetoolkit 官方文档，逐字：MS-AR 公式、Expected Duration=1/(1−p_jj)、Hamilton filter MLE、区制按波动/均值排序、smoothed probability、get_markov_regime_switching 参数 switches_variance/ar_order/regimes）— 第三独立域·框架官方一手。
6. `https://file.scirp.org/pdf/JMF20120100012_78592564.pdf`（SCIRP《Forecasting Volatility of Gold Price Using Markov Regime Switching and Trading Strategy》，逐字：MRS-GARCH 两区制条件方差正性约束 α0>0/α1≥0/β1≥0、转移矩阵 P 结构、Klaassen k-step-ahead 递归预测）— 第四独立域·同行评议论文 PDF 一手。

## 触发词

Markov switching、regime switching、Hamilton 1989、MS-AR、MSM、区制转换、隐状态、转移矩阵、期望持续期 1/(1−p_jj)、Hamilton filter、Kim smoother、滤波概率 vs 平滑概率、多局部最优、label switching、nuisance parameters under alternative、McConnell Perez-Quiros、MS-GARCH、Viterbi 解码。
