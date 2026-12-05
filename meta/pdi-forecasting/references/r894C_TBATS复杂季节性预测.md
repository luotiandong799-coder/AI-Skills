# r894C · TBATS 复杂季节性预测：三角傅里叶把长周期/非整数季节压成少量谐波（PDI · 2026-12-05 实拉，≥2 独立域一手交叉）

> 全文归档。3 独点见 `../SKILL.md` r894C 节。一手：MetricGate TBATS 文档 WebFetch 200 全文 + Chen Xing《Why TBATS?》WebFetch 200 全文；交叉 docs.rs scirs2-series 0.4.3 TBATS 模块、巴黎萨克雷大学纽约出租车报告。

## 独点1 · 定义与动机：ETS/ARIMA 处理不了的复杂季节性
TBATS = **T**rigonometric seasonality + **B**ox-Cox transformation + **A**RMA errors + **T**rend + **S**easonal components，De Livera/Hyndman/Snyder (2011) JASA 106(496):1513-1527 的状态空间指数平滑模型。MetricGate 逐字：「TBATS 可处理 Holt-Winters 与 SARIMA 无法处理的多重季节性（例如每周 + 每年）与非整数周期。」适用三场景=①多重季节（每小时 24 日+168 周，每日 7 周+365.25 年，半小时 48+336）；②非整数周期（闰年 365.25）；③长周期与双/嵌套季节（单一 SARIMA 季滞后不切实际）。Chen Xing 逐字：ETS/ARIMA「CANNOT handle」的根因「Too Many seasonal components lead to over-parameterization」。BATS 把季节分量当 ETS 同款、每季节需 `m_i` 个 seed states，长周期 intractable——「Therefore BATS DOES NOT solve the complex seasonality problem!」；TBATS 与第一字母 T 的差别就是用傅里叶级数表示季节。与 §r892C STL（分解工具非预测区间、只加法、不自动日历效应）、§r830C Holt-Winters（单季）、§r820C ARIMA（单整季）分工。

## 独点2 · 三角傅里叶谐波：参数量从 O(m) 降到 O(k), k≪m，且能建非整数频率
Chen Xing 原文：`s_t^{(i)}=Σ_{j=1}^{k_i} s_{j,t}^{(i)}`，`s_{j,t}^{(i)}=s_{j,t−1}^{(i)}cos λ_j^{(i)}+s_{j,t−1}^{*(i)}sin λ_j^{(i)}+γ_1^{(i)}d_t`，`λ_j^{(i)}=2πj/m_i`；谐波数 `k_i=m_i/2`（m 偶）或 `(m_i−1)/2`（m 奇）为上限。关键逐字：「It is anticipated that most seasonal components will require fewer harmonics, thus reducing the number of parameters to be estimated.」「KEY Advantage: Use harmonics to reduce number of parameters… solve over-parameterization. Based on trigonometric functions, it can be used to model non-integer seasonal frequencies.」实证 seed states：BATS(52) 用 52 个，TBATS `{<52.19,5>}` 只用 `2×5=10` 个。其余三字母：Box-Cox `y_t^{(ω)}=(y_t^ω−1)/ω (ω≠0); ln y_t (ω=0)` 稳定随水平增大的方差（需正值数据，含零/负设 `use.box.cox=FALSE`）；ARMA(p,q) 误差 `d_t=Σφ_i d_{t−i}+Σθ_i ε_{t−i}+ε_t` 抓残余短期自相关；阻尼 `φ∈(0,1]` 衰减长期趋势。AIC 自动选 Box-Cox λ / ARMA 阶 / 阻尼 / 谐波数 / 是否有趋势（auto ARMA 定 p,q），无需手调。识别公式 TBATS(ω,φ,p,q,{m₁,k₁},…,{m_T,k_T})。

## 独点3 · 边界与报告四件
MetricGate 限制逐字：多谐波长序列计算昂贵（数年份小时数据配适很慢）；**不能纳入外生回归变量**（改用 SARIMAX/Prophet）；假设季节结构稳定、突发体制转变未直接建模；Box-Cox 需正值；Ljung-Box 显著说明模型仍漏结构。步骤=画图识别候选周期→建 `msts` 给 `seasonal.periods`→`tbats()` AIC 自动选→`forecast(fit,h)` 附逆变换回原尺度的区间→保留集评估→残差 Ljung-Box。解读：λ≈0 需对数稳定化、λ≈1 原尺度即可；φ≈1 轻阻尼、小值强平；谐波多=季节尖、精简便=平滑；非零 ARMA=趋势季节之外仍有短期自相关。Chen Xing 实证 weeksale 8 步测试 MAPE 58.92 vs BATS 同上（TBATS Theil's U 1.05 vs BATS 1.20），不同数据不可套「谁更好」。报四件=季节周期列表+谐波数/Box-Cox λ/ARMA 阶与阻尼/逆变换区间与 Ljung-Box。

## 来源与判非
- 一手1：MetricGate `https://metricgate.com/docs/zh-tw/tbats-trigonometric-seasonal` WebFetch 200 全文逐字（五字母定义/何时用 24·168·365.25·48·336/数学形式/六步程序/R 代码/结果解读/五限制/替代方法）。
- 一手2：Chen Xing `https://chenxing.space/blog/why-tbats` WebFetch 200 全文逐字（complex seasonality 两例/BATS vs TBATS 公式/seed states 52→10/谐波上限/AIC 选模型/R 实测 MAPE）。
- 交叉（二手如实标注）：docs.rs `scirs2-series/0.4.3/scirs2_series/tbats` 模块（状态方程与 De Livera 2011 著录）、巴黎萨克雷大学 NY Taxis 报告（Box-Cox/BATS/TBATS 公式与双季节实证）。
- 判重：全库 SKILL.md/module-memory 对 `TBATS`/`三角季节`/`傅里叶谐波季节` 0 专节（ETS reference 仅一句「For complex multi-seasonality」提及、Prophet/STL 均异命题）；豆包自留地 0 落地 ⇒ 增＝加厚现有 0 新建。
