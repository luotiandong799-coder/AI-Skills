# r1635C · 函数型时间序列预测 FTS：把每条曲线当一个观测，几何加权分解＋得分外推（PDI · 2026-12-27 实拉）

> 判重五重锁：全库 `函数型时间序列`/`Functional Time Series` 0 专节；GH 自用仓 0 专节；四态=增（加厚现有）；豆包自留地 0 落地。

## 一手来源（≥5 独立域，实拉日期 2026-12-27）
1. Hyndman & Shang (2009)《Forecasting functional time series》, *Journal of the Korean Statistical Society* 38(3):199–221, DOI 10.1016/j.jkss.2009.06.002，作者站原版 PDF：`https://robjhyndman.com/talks/JKSS.pdf`；出版页：`https://talks.robjhyndman.com/publications/forecasting-functional-time-series-2/`
2. Shang & Kearney (2022)《Dynamic functional time-series forecasts of foreign exchange implied volatility surfaces》, *International Journal of Forecasting* 38(3):1025–1049，QUB 机构库同行评审版 PDF：`https://pureadmin.qub.ac.uk/ws/files/244607182/Unblinded_manuscript.pdf`
3. Zamani, Haghbin, Hashemi & Hyndman (2022)《Seasonal functional autoregressive models》, *J. Time Series Analysis* 43(2):197–218：`https://otext.robjhyndman.com/publications/sfar/index.html`；EMIS 著录：`https://www.emis.de/MATH-item?1493.62541`
4. zbMATH 著录与评论索引：`http://www.zbmath.org/1293.62267`

## 独点1 · 观测单位从「标量点」升级为「整条曲线」，几何加权抗结构变化
- 典型数据：按年龄分列的年度死亡率/生育率、逐日隐含波动率曲面、小时行人计数——每期 `t` 是一条平滑函数 `f_t(x)`，预测目标是未来整条曲线而非单点。
- Hyndman–Ullah (2007) 基线与 Hyndman–Shang (2009) 扩展：把 `Y_t(x)` 平滑成 `f̂_t(x)`，用**几何递减权重**估计均值 `μ̂(x)=Σ_{t=1}^n w_t f̂_t(x)`，原文 `w_t = κ(1−κ)^{n−t}`（`0<κ<1`），`introduce geometrically decreasing weights in the principal component decomposition to allow more recent data to affect the results more than data in the distant past`——面对 200 余年人口数据时，18/19 世纪曲线不再主导主成分方向；稳健版可改用平滑曲线 `L1` 中位数。
- 分解 `f_t(x)=μ(x)+Σ_{k=1}^K β_{t,k} φ_k(x)+ε_t(x)`，对每个主成分得分 `β_{t,k}` 单独拟合一元时间序列（ARIMA/指数平滑）外推 `h` 步，再乘回基函数重构未来曲线；预测区间由两种非参数 bootstrap 法基于 `L=1000` 次重复构造（原文 §5.6 与 `ξ̂_{t,h,k}=β̂_{t,k}−β̂_{t|t−h,k}` 残差重抽样）。

## 独点2 · FPC vs FPLSR、静态 vs 动态主成分
- 原文结论：`FPLSR extracts uncorrelated latent component scores by maximizing the covariance between the functional predictor and the response`（面向预测而非方差分解）；`the weighted FPLSR requires lower computational cost than the weighted FPC without sacrificing forecast accuracy`，且加权版按 MSE 优于未加权版；约束与其他先验信息容易并入建模。
- 动态 FPCA（Hörmann et al. 2015 / Rice & Shang 2017）从**长期协方差函数** `C(t,s)=Σ_{ℓ=−∞}^{∞} γ_ℓ(t,s)` 提取主成分，先过 Horváth et al. (2014) 平稳性检验（`T_stationary`）；Shang & Kearney (2022) 在 EUR-USD/EUR-GBP/EUR-JPY 隐含波动率曲面上用 Hansen et al. (2011) Model Confidence Set 比较，发现 `dynamic functional principal component analysis generally improves out-of-sample forecast accuracy`，动态单变量 FTS 提升最大，并跑通风格化交易策略验证经济价值。
- 成分数 `K` 选择：CPV 最小达阈值（Shang & Kearney 取 `P1=0.99`，并以 `1{λ̂_k>0}` 排除零特征值），或固定小 `K`（如 4）；季节性用季节函数自回归 SFAR（Zamani et al. 2022，给出平稳条件、预测与 portmanteau 检验）。

## 独点3 · 边界与落地四件
- 边界＝需要先把不等长/离散观测插值平滑成同域函数，平滑与 `K` 选择影响结果；得分外推本质是「低维得分上的一元时序预测」，主成分不稳或结构突变时仍需几何加权/动态 FPCA；外推整条曲线时须检查非负/单调等物理约束（原文强调可加约束）。与 r1633C Copula（相依与尾部）、r1627C ESN（高维储层）分工：FTS 管**每条观测本身就是函数、需整曲线预测与区间**的场景。
- 落地四件：① 把每期观测整理成同域平滑曲线并声明平滑/插值方法；② 选静态或动态 FPCA（先跑平稳性检验）与加权衰减 `κ`，或用 FPLSR，报 `K`/CPV；③ 对得分拟合一元时序并报整曲线 MSE + 名义/经验覆盖率（bootstrap L、滚动原点）；④ 对照 naive/随机游走/AR(1)/ combine 基线，声明非负或单调约束是否满足。
