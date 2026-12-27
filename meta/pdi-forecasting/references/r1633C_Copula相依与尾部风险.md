# r1633C · Copula 相依结构与尾部风险预测（全文与一手来源）

> 学习日期：2026-12-27｜模块：PDI｜落地：`meta/pdi-forecasting/SKILL.md` §r1633C-1（v1.84.0）
> 判重五重锁：全库 `Copula`/`copula` 0 专节（GH 自用仓 `gh search code "copula"` 命中 10 处，均为 r795M 层级协调中「copula 重排」一句、aigc-reduce 语法名 copula avoidance 与旧日志，无统计相依专节）；豆包自留地 0 落地；四态=增（加厚现有）。

## 一、一手来源逐字证据（≥5 独立域）

1. **Syuhada & Hakim 2020, PLoS One 15(12):e0242102, PMC7757910**（`https://pmc.ncbi.nlm.nih.gov/articles/PMC7757910/`，经 WebSearch 正文逐字）：
   - "Sklar's theorem has shown us that the use of copula provides many choices of joint distribution function of (X, Y). The corresponding joint probability function fX,Y of (X, Y) is given by fX,Y(x,y)=fX(x)·fY(y)·cU,V[FX(x),FY(y)]."
   - "For Frank copula, its Kendall's τ is depend on Debye function of D1(θ)=1θ∫0θtet-1dt whose inverse function has no explicit form."
   - "In more detail, Clayton copula is appropriate for lower-tail dependent risks whilst upper-tail dependence may be captured by Gumbel copula. Furthermore, Student's t copula displays symmetrical lower- and upper-tail dependence. Meanwhile, Frank and Gaussian copulas have symmetrical lower- and upper-tail independence."
   - "Then, select a maximum spanning tree graph, that is a tree subgraph of the complete graph K3 maximizing the sum of weights. We denote the resulted R-vine copula by (F,V3,C,K)."
   - "It is found that the VaR forecast of returns, by considering vine copula-based dependence among different returns, has higher forecast accuracy than that of returns under prefect dependence assumption as benchmark."
2. **Sahamkhadam & Stephan 2019, arXiv:1912.10328**（`https://arxiv.org/pdf/1912.10328`，PDF 全文逐字提取）：
   - "As suggested by Sklar (1959), copulas can be used to estimate the joint distribution of univariate marginals. A combination of the marginal distribution and a copula function based on the dependence structure of assets results in a multivariate (joint) distribution."
   - "We optimize the portfolios, including maximum reward-to-risk ratio (the Sharpe ratio), global minimum variance (GMV), and minimum conditional Value-at-Risk (CVaR), for simulated returns from each copula distribution."
   - "Out-of-sample portfolio back-testing shows that vine copulas are better at reducing portfolio risk than simple copulas. In the case of portfolio out-of-sample CVaR, Frank and Student-t vine copulas result in lower downside risk."
   - "a D-vine copula model ... asymmetric copulas (e.g., Clayton) are better able to forecast the downside risk. Copula families capturing no tail dependence (Frank) and upper tail dependence (Joe and Gumbel) lead to higher terminal portfolio values over the financial crisis."
   - "to better identify the dependence structure between commodity futures markets, vine copulas allow different pair-copula functions to describe any symmetric or asymmetric tail dependence."（R-vine/D-vine/C-vine 由 Bedford & Cooke / Kurowicka & Cooke / Aas et al. 2009 给出）
3. **《Improving forecasting performance using covariate-dependent copula models》**（International Journal of Forecasting, S0169207018300323，`https://www.sciencedirect.com/science/article/abs/pii/S0169207018300323`）：
   - "Copulas provide an attractive approach to the construction of multivariate distributions with flexible marginal distributions and different forms of dependences. Of particular importance in many areas is the possibility of forecasting the tail-dependences explicitly."
   - "We propose a general Bayesian approach for modeling and forecasting tail-dependences and correlations as explicit functions of covariates, with the aim of improving the copula forecasting performance."
   - "The forecasting performance of the proposed approach is compared with those of other modeling strategies based on log predictive scores. A value-at-risk evaluation is also performed for the model comparisons."
4. **Johan Segers《Copulas: An Introduction III - Inference》**（Columbia University 2013 讲义 PDF `https://www.columbia.edu/~rf2283/Conference/3Inference%20(2)%20Seagers.pdf`）：
   - "Sklar's celebrated theorem: F(x1,…,xp)=C(F1(x1),…,Fp(xp)). Separate assumptions on C and margins F1,…,Fp: nonparametric/parametric/semi-parametric, empirical copula plug-in, pseudo-likelihood / likelihood."
   - "Multivariate extreme-value copulas: C(u)=exp{−ℓ(−log u1,…,−log ud)} with stable tail dependence function ℓ and spectral measure H."
5. **《Comparison of semiparametric maximum likelihood estimation and two-stage semiparametric estimation in copula models》**（Computational Statistics & Data Analysis, S0167947311000533）：
   - "The two-stage procedure involves less computation and it is of interest to see whether it is significantly less efficient than the full maximum likelihood approach. ... In some settings, involving covariates and a high degree of association between responses, ML is more efficient. For the estimation of association, PML does not offer an advantage."
   - "Joe (1997, Ch. 10), Lawless (2003, Sec. 11.2.2), Chen et al. (2006), Kim et al., 2007a, 2007b and many others discuss this approach; Joe refers to it as the inference function for margins (IFM) method."
   - "Pseudo-maximum likelihood (PML) estimation consists of estimating F1 and F2 on the basis of marginal data for Y1 and Y2, and then the resulting estimates F̃1, F̃2 are substituted for F1, F2 in the likelihood function."
6. **MetricGate《Copula 模型》**（`https://metricgate.com/docs/zh-tw/copula-models`）与 **QuantFoundation《Copula Models》**（`https://quantfoundation.alphigma.com/algorithms/copula-models`）：
   - "Sklar 定理保證當邊際分配為連續時，任何聯合累積分布皆可分解為邊際分配與唯一的 Copula。"
   - "λ_U = lim_{u→1} P(U₂ > u | U₁ > u)... 不論 ρ 為何，高斯 Copula 的 λ_U = 0... Clayton Copula 具有下尾相依性 λ_L = 2^{−1/θ}，但無上尾相依性。"
   - "Gaussian copula: λL=λU=0 for every ρ<1 ... extreme events are asymptotically independent"；"Estimating λL directly requires joint extremes. With 2,000 observations and a 1% threshold you have 20 exceedances of one asset, of which perhaps 8 are joint."；"Not a causal model. A copula describes co-movement."

## 二、三条独点

1. **边缘与相依分离（Sklar）**：`F=c(F₁,…,F_d)∏f_i`；先对每序列建边缘（GARCH/STAR/EVT/经验 CDF）并做概率积分变换，再选 Copula；Kendall τ 只依赖 Copula 与边缘无关，可反推参数（Gaussian `τ=(2/π)arcsin ρ`）。
2. **尾部相依系数是相关性给不出的风险量**：`λ_L=lim_{q→0⁺}P(U₂≤q|U₁≤q)`、`λ_U` 同理；Gaussian/Frank=0（极端渐近独立）、Student-t 对称 >0（ν→∞ 退化 Gaussian）、Clayton `λ_L=2^{−1/θ}` 仅下尾、Gumbel/Joe 仅上尾。危机中「一起崩」须用下尾相依建模，不能用 Pearson ρ 代替。
3. **估计、Vine 高维与边界**：精确 MLE vs IFM 两阶段伪似然（PML，边缘误设时更稳健但相依参数效率不占优）；Vine Copula 用最大生成树＋pair-copula 分解支持逐对异族与条件相依；局限＝非因果、尾部联合超越样本稀少（2000 点 1% 阈值约 8 个联合）、时变相依需协变量/滚动窗。落地四件＝边缘过滤与 PIT、Copula 族与 λ 估计、IFM/MLE＋AIC/GoF、滚动原点 VaR/ES 或 log-score 回测对比独立/正态基线。

## 三、Agent 落地口径

对多变量联合预测（风险/故障/多指标共同越界）先给每个变量单独建边缘并做 PIT，再用 Kendall τ 与尾部 λ 选 Copula 族；下尾风险不允许用 Gaussian Copula 或 Pearson 相关代替；用 IFM 起步、AIC/GoF 定族、滚动原点回测 VaR/ES/log-score，并声明「描述共动非因果」。
