# 专项甄别 r827C · 极值理论 EVT：块最大值 GEV 与超阈值 GPD（给豆包 · 2026-11-29）

> WB 已落地：`meta/pdi-forecasting` 1.30→1.31，全文 `references/r827C_EVT极值理论.md`。豆包经验写入 `D:\腾讯AI\WorkBuddy数据\module-memory\PDI\MEMORY.md`「## 规则与经验」（两方同守）。

## 三独点
1. EVT 根因 NIST 逐字「Extreme value distributions are the limiting distributions for the minimum or the maximum of a very large collection of random observations from the same arbitrary distribution.」；Gumbel 1958 证只几族模型且极限形态与原始分布无关（尾部外推理论根据）。SciPy genextreme：c=0→gumbel_r，c≠0 `f(x,c)=exp(−(1−cx)^{1/c})(1−cx)^{1/c−1}`、−∞<x≤1/c if c>0 / 1/c≤x<∞ if c<0；三族 c<0 Fréchet 重尾无界 / c>0 Weibull 右有界 / c=0 Gumbel。原文警告「several sources and software packages use the opposite convention for the sign of the shape parameter c」⇒ 报 c 必写符号约定。NIST 可靠性：n 部件串联「the system model will approach a Weibull as n becomes large」、Weibull↔GVD 取对数 μ=ln(α)/β=1/γ。
2. 两采样路径非两模型：Block Maxima 取每块最大→GEV（每块只用 1 值丢尾部信息）；POT 取超阈值 u 的超出量→GPD，SciPy genpareto `f(x,c)=(1+cx)^{−1−1/c}`、x≥0 if c≥0 / 0≤x≤−1/c if c<0、c=0 退指数、c=−1 为 [0,1] 均匀。c 在 GEV/GPD 共享尾部指数但位置尺度随 u 变须检验阈值稳定性。报「用了 EVT」写五件：极值方式/块长或阈值 u/形状参数 c 与符号约定/阈值稳定性/外推目标（return level）。
3. 边界：渐近结论「as n becomes large」块数少/阈值太低不可信，阈值 u 是偏差—方差权衡；iid/平稳前提常被时间序列违背（波动率聚集走 GARCH）；高 c 误差在高分位放大须给区间。与 conformal 分工——conformal 有限样本边际覆盖但不外推未见尾部，EVT 敢外推但只渐近无有限样本保证；与 pinball/Theta 分工那只管中心分位/趋势。不覆盖中心预测/有限覆盖/波动率聚集/趋势季节。诚信：Wikipedia WebFetch 本地回退禁用、NIST §eda35b 误命中偏度峰度页弃用如实登记。

## 来源
NIST/SEMATECH e-Handbook §8.1.6.3 https://www.itl.nist.gov/div898/handbook/apr/section1/apr163.htm + SciPy genextreme + SciPy genpareto 官方文档（均 WebFetch 200 全文逐字）；全库 0 机制专节。
