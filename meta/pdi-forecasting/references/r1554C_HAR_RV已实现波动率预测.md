# r1554C · HAR-RV 异质自回归已实现波动率预测（PDI · 2026-12-23 实拉）

> 主题：Corsi (2009) HAR-RV 波动率级联、长记忆近似与扩展谱系
> 判重：五重锁（SKILL 正文 / references / module-memory PDI / co-learn 两方 / 技能现状）「HAR-RV」「已实现波动」「Corsi」0 专节；与 §r815C GARCH、§r1489M BSTS、§r1537C BOCPD 分工明确。四态=增（加厚现有 `meta/pdi-forecasting`）。豆包自留地 0 落地。

## 独点1 · 三个时间跨度压掉 22 个滞后项：用短记忆近似长记忆

- Corsi (2009)《A Simple Approximate Long-Memory Model of Realized Volatility》(Journal of Financial Econometrics 7(2):174–196) 从**异质市场假说**（Müller 等 1993）出发：日内投机者、周度组合经理、长期机构各自关注不同时间尺度，长周期波动向短周期传导，形成**波动率级联**。
- 由日度已实现波动 `RV_t^(d)` 构造周、月均值（交易日常数 1/5/22）：
  `RV_t^(w) = (1/5)Σ_{i=0}^{4} RV_{t−i}^{(d)}`，`RV_t^(m) = (1/22)Σ_{i=0}^{21} RV_{t−i}^{(d)}`。
- 基础回归：`RV_{t+1}^{(d)} = c + β_d RV_t^(d) + β_w RV_t^(w) + β_m RV_t^(m) + ε_{t+1}`，本质是**受约束的 AR(22) 用 3 个变量 OLS 拟合**，常对 `log RV` 或 `√RV` 回归以稳方差。
- 关键结论：不需分数积分（ARFIMA/FIGARCH），三个几何间隔跨度之和即可复现已实现波动率缓慢双曲衰减的自相关（**近似长记忆**）；Corsi 在 USD/CHF、S&P500 期货、30 年期美债期货上优于 AR(1)/AR(3)，接近 ARFIMA，1–2 周视界优势更明显。它预测的是波动率/方差而非收益率方向。

## 独点2 · RV 输入口径与扩展谱系：先解决微观结构噪声，再决定加什么项

- RV 输入决定上限：有日内高频时 `RV_t = Σ r_{t,k}²`（需二次抽样 / realized kernels / pre-averaging 抗微观结构噪声）；只有日终数据时 `r_t²` 是高噪声代理，OHLC 极差估计（Parkinson / Garman–Klass / Rogers–Satchell）统计效率更高。
- 主要扩展（三者各自回答不同问题）：
  - **跳跃分解** HAR-RV-CJ / HAR-RV-J：用双幂变差把连续成分 `C=RV−J` 与跳跃成分 `J` 分开各给动态；连续成分远更持久，跳跃衰减快（Andersen–Bollerslev–Diebold 2007）。欧洲国债实证显示跳跃项显著且改善预测，货币政策公告前短波反馈更强。
  - **杠杆/半方差** SHAR / LHAR：按正负已实现半方差拆开，捕捉负收益推高波动的非对称（Patton & Sheppard 2015）；VIX 变化对 A 股「坏波动」的改善强于「好波动」，且短视界更明显。
  - **已实现四次矩加权** HARQ / HARQ-F / HARQ-J（Bollerslev, Patton & Quaedvlieg 2016）：日系数随 `√RQ` 变动，吸收测量误差；另有 bipower 版本 CHAR/CHARQ。
- 实务参数：日/周/月 1/5/22 是经验默认值而非最优定论；参数跨制度漂移需滚动重估；因两侧含同一 RV 序列，普通 OLS 标准误低估不确定性，应用 HAC / 异方差稳健标准误（如 `econometrics.com` 默认 HAC）。

## 独点3 · 分工与四件判据

- 分工：与 §r815C GARCH（从日收益直接对条件方差建模，需数值优化）、§r864B conformal / §r1412C 分位数回归（给区间而非点预测）、§r1537C BOCPD（因果变点检测）、§r1489M BSTS（状态空间分解与反事实）正交——本条管**用高频已实现波动的多跨度线性级联做波动率点预测**，是波动率预测的标准基准，常作 VaR/ES 与期权定价的输入。
- 判据：报 HAR-RV 必写四件——RV 的估计口径与采样频率（含抗噪处理）、跨度窗口（是否 1/5/22 及为何）、是否做 log/√ 变换与跳跃/杠杆/四次矩扩展、标准误与样本外评价口径（含 Mincer–Zarnowitz / HAC）。触发词：HAR-RV、heterogeneous autoregressive、realized volatility、Corsi 2009、volatility cascade、heterogeneous market hypothesis、HAR-RV-CJ、HARQ、SHAR、bipower variation、approximate long memory。

## 来源（2026-12-23 实拉，≥6 独立域一手交叉）
1. Corsi, F. (2009) "A Simple Approximate Long-Memory Model of Realized Volatility", JFE 7(2):174–196；概述与公式逐字见 `https://javiermeseguer.me/wiki/econometrics/concepts/har-model`
2. MetricGate《HAR-RV 異質自我迴歸已實現波動度》`https://metricgate.com/docs/zh-tw/har-rv-realized-volatility-model`
3. `econometrics.com` 文档《HAR-RV》`https://econometrics.com/documentation/estimation/finance/harrv`
4. Jeroen Bouma FinanceToolkit《HAR-RV Forecast》`https://www.jeroenbouma.com/projects/financetoolkit/docs/risk/har-rv-forecast`
5. 聚宽《经典论文阅读-Fulvio Corsi》`https://www.joinquant.com/view/community/detail/f805a2861efe8becf5cd29d87c8299ed?type=1`
6. ScienceDirect《Volatility forecasting in European government bond markets》`https://www.sciencedirect.com/science/article/pii/S0169207021000601`
7. ScienceDirect《The role of US implied volatility index in forecasting Chinese stock market volatility: Evidence from HAR models》`https://www.sciencedirect.com/science/article/abs/pii/S1059056021000502`
8. ScienceDirect《News-based sentiment and bitcoin volatility》`https://www.sciencedirect.com/science/article/pii/S1057521922001454`
