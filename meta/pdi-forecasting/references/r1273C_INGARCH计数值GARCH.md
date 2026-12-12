# r1273C · INGARCH 整数值 GARCH：计数时间序列的条件均值自回归（PDI · 2026-12-12 实拉，3 独立域一手交叉，3 独点）

> 主题判重：全库 SKILL.md + references + module-memory + co-learn 对 `INGARCH`/`Integer-valued GARCH`/`整数值 GARCH` 无专节（r1250 判重登记「INGARCH 计数时间序列仍 0 专节，可作后续候选」）；与 §r815C GARCH（连续波动率/方差建模）、§r799C Croston（间歇需求）、§r834C DeepAR（计数但用自回归 LSTM 非强度递归）、§r900C ARFIMA（长记忆）异命题。豆包自留地 WB 0 落地，按「增＝加厚现有」0 新建。

## 一手来源（3 独立域，均 2026-12-12 实拉）
- Ferland, Latour, Oraichi《Integer-Valued GARCH Process》Journal of Time Series Analysis 2006, 27(6):923-942, DOI 10.1111/j.1467-9892.2006.00496.x——EconPapers/IDEAS RePEc 官方著录+摘要逐字（第一独立域·原论文一手）。
- 中研院统计所 Preprint《Theory and inference for a class of nonlinear models with application to time series of counts》SS-14-145t——WebSearch 摘要逐字（Poisson INGARCH 定义/二阶矩平稳/MLE 一致性渐近正态/指数族推广/两数据集应用）。第二独立域·学术机构一手。
- alphaXiv《Bayesian estimation for novel geometric INGARCH model》(2410.01283) 与《广义泊松差分自回归过程》(2002.04470) 中文/葡文镜像——WebSearch 逐字（INGARCH 公式 1.1/平稳条件/无条件均值/过离散公式/NB-INGARCH 与 GP-INGARCH 变体/GPD 网络攻击应用）。第三独立域·学术镜像一手。
- PDF 直链本地回退禁用（CODEBUDDY_WEBFETCH_DISABLE_LOCAL_FALLBACK=1）如实登记，中研院 PDF 与 alphaXiv PDF 正文 WebFetch 未取到，用 WebSearch 逐字摘要交叉。

## 独点1 · INGARCH 定义：把 GARCH 的方差递归搬到计数强度 λ_t（条件均值）
- 原论文（Ferland et al. 2006 RePEc 摘要逐字）：「An integer-valued analogue of the classical generalized autoregressive conditional heteroskedastic (GARCH) (p,q) model with **Poisson deviates** is proposed and a condition for the existence of such a process is given. For the case p=1, q=1, it is explicitly shown that an integer-valued GARCH process is a standard autoregressive moving average (1,1) process. The problem of maximum likelihood estimation of parameters is treated.」
- 模型公式（alphaXiv 逐字）：`X_t | F_{t−1} : Poisson(λ_t)`，`λ_t = α_0 + Σ_{i=1}^p α_i X_{t−i} + Σ_{j=1}^q β_j λ_{t−j}`，α₀>0，α_i≥0，β_j≥0；`λ_t = E[X_t | F_{t−1}]`（Poisson INGARCH = PINGARCH）。**q=0 称 INARCH(p) / INGARCH(p,0)**。
- 与经典 GARCH 的对照（alphaXiv 逐字）：经典 GARCH `X_t=σ_t ε_t, σ_t²=α₀+Σα_i X_{t−i}²+Σβ_j σ_{t−j}²`，σ_t²=Var[X_t|F_{t−1}]——经典 GARCH 递归的是**方差**（连续值平方），INGARCH 递归的是**条件均值强度 λ_t**（非负整数计数的 Poisson 参数），故名「因与经典 GARCH 相似而由 Ferland et al. 2006 提出」（原文逐字）。
- INGARCH(1,1) 等价标准 ARMA(1,1)（原论文摘要逐字）——这是它可解析的独特结构，区别于一般计数模型。
- 判据：**计数值（非负整数、Poisson 型）用强度递归；连续值的波动率聚集用 §r815C GARCH**；两者都叫 GARCH 但递归对象不同（方差 vs 条件均值），不可混用。

## 独点2 · 平稳条件、无条件均值与过离散：条件等离散但边际可过离散
- 平稳条件（alphaXiv 逐字）：「Ferland et al. (2006) showed that if `Σ_{i=1}^p α_i + Σ_{j=1}^q β_j < 1` is satisfied, the INGARCH process exists and is strictly stationary, with finite first and second-order moments.」无条件均值逐字 `μ = α₀ / (1 − Σα_i − Σβ_j)`（式 1.2）。判据：**先检查系数和 <1 再谈建模**，分母即平稳裕度。
- 过离散结论（alphaXiv 逐字）：「Even though X_t conditioned on F_{t−1} follows the equidispersed Poisson distribution with mean λ_t, it can model overdispersed counts: `μ_t = E[X_t] = E[λ_t]`, `Var[X_t] = μ_t + Var[λ_t] > μ_t`.」——**条件等离散、边际过离散**：λ_t 自身的随机波动给边际方差加了 Var[λ_t] 项。这是计数数据常见过离散的来源，无需换负二项也能捕捉一部分。
- MLE 理论（中研院 preprint 摘要逐字）：Ferland/Latour/Oraichi 2006「showed second moment stationarity through a sequence of approximating processes」；Fokianos, Rahbek, Tjøstheim 2009「established the consistency and asymptotic normality of the MLE by introducing a perturbed model」；但「these results rely heavily on the Poisson assumption and the GARCH-like dynamics of λ_t」。
- 变体（alphaXiv 逐字）：Zhu 2011 负二项 INGARCH `X_t|F_{t−1}: NB(n,p_t)`，`(1−p_t)/p_t = λ_t`，条件均值 `nλ_t`、条件方差 `nλ_t(1+λ_t)`；Zhu 2012 广义 Poisson INGARCH（GP，参数 κ）；以及 geometric INGARCH。中研院 preprint 把条件分布推广到**一参数指数族** `p(y|η)=exp{ηy − A(η)} h(y)`，用迭代随机函数（IRF, Diaconis-Freedman/Wu-Shao）证平稳与混合性、并给 MLE 渐近正态。
- 判据：**系数和 <1 是存在与平稳的门槛；Var=μ+Var[λ] 解释了为何 Poisson 条件分布仍能出过离散**；超出 Poisson 假设须显式换 NB/GP/geometric 变体并重新验理论。

## 独点3 · 应用域与建模边界：计数序列的"均值递归"，与波动率 GARCH 分工
- 真实应用（中研院 preprint 摘要逐字）：两数据集——「the number of transactions per minute of Ericsson stock」与「the return times of extreme events of Goldman Sachs Group (GS) stock」；alphaXiv GPD-INGARCH 中文逐字给出网络威胁分析应用——「网络攻击数据（表示为事件数量的每日变化）通常表现出『突发性』行为——低活动期之后是突然的、高强度的爆发」「GARCH 动态捕捉了『波动性聚类』现象，即高风险时期倾向于持续存在」，在 Hackmageddon 数据集上平均频率与波动性都有显著持续性。
- 建模判据：① 数据是**非负整数计数**（交易笔数/事件次数/攻击数）→ INGARCH 候选；② 看**过离散程度**决定 Poisson vs NB/GP/geometric 条件分布；③ 验系数和 <1；④ 若计数出现负值（如「相较前一日的每日变化」）需用差分型（Skellam/GPD）变体而非标准 Poisson INGARCH。
- 分工：与 §r815C GARCH（连续资产收益的方差聚集）分工=递归对象不同；与 §r834C DeepAR（计数但用全局自回归 LSTM 直接学分布）分工=INGARCH 是可解释的参数化强度递归、DeepAR 是神经概率预测；与 §r799C Croston（间歇性稀疏需求）分工=Croston 管需求间隔/批量，INGARCH 管持续计数的自相关；与 §r900C ARFIMA（实数长记忆）分工。
- 边界（中研院摘要逐字）：既有平稳/推断结果「rely heavily on the Poisson assumption and the GARCH-like dynamics of λ_t」；Zhu 的 NB/ZIP 工作「only established conditions under which the processes are moment stationary, which is not sufficient to study such inference properties as the asymptotic behavior of the MLE」——**换分布后矩平稳 ≠ 推断有效**，需另验 MLE 渐近性质。

**不防什么/边界**：标准 Poisson INGARCH 不支持负值计数（须差分变体）；系数和 ≥1 时无平稳解；换 NB/GP 分布后不能直接沿用 Poisson 的 MLE 渐近结论；不替代连续值 GARCH 的方差建模，也不替代 Croston 的间歇需求场景。
