# r827C · 极值理论 EVT：块最大值 GEV 与超阈值 GPD（PDI · 2026-11-29 一手实拉全文）

> 主题：extreme value theory / generalized extreme value / generalized Pareto / peaks-over-threshold。落地：SKILL.md §三十七（1.30.0→1.31.0）。
> 判重：全库 SKILL.md + module-memory + co-learn 对 `极值理论`/`广义极值`/`EVT`/`卡尔曼` 0 机制专节（EVT/GEV/POT 字母命中均在异命题慌境/词片段）；按 rules/07 四态判「增＝加厚现有」0 新建。

## 一手来源（≥2 独立域，均 WebFetch 200 全文逐字）

1. NIST/SEMATECH e-Handbook of Statistical Methods §8.1.6.3《Extreme value distributions》
   https://www.itl.nist.gov/div898/handbook/apr/section1/apr163.htm — 2026-11-29 取，全文逐字。
2. SciPy v1.18.0 官方文档 `scipy.stats.genextreme`
   https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.genextreme.html — 2026-11-29 取，全文逐字。
3. SciPy v1.18.0 官方文档 `scipy.stats.genpareto`
   https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.genpareto.html — 2026-11-29 取，全文逐字。

**诚信登记**：Wikipedia《Generalized extreme value distribution》WebFetch 本地回退禁用（CODEBUDDY_WEBFETCH_DISABLE_LOCAL_FALLBACK=1）、NIST §eda35b 误命中偏度峰度页（非极值页）→ 均弃用，不冒充全文。

## 定义与根因（逐字）

- NIST："Extreme value distributions are the limiting distributions for the minimum or the maximum of a very large collection of random observations from the same arbitrary distribution."；"Gumbel (1958) showed that for any well-behaved initial distribution (i.e., F(x) is continuous and has an inverse), only a few models are needed, depending on whether you are interested in the maximum or the minimum, and also if the observations are bounded above or below."
- 关键：极值分布的极限形态**与原始分布无关**（只取决于最大/最小与是否有界）——这是 EVT 能对未知母体做尾部外推的理论根据；与 §r790C pinball「单点分位好≠全分布好」、§r794C conformal 有限样本覆盖互补。
- Type I（Gumbel，无界）：PDF `f(x)=1/β exp((x−μ)/β) exp[−exp((x−μ)/β)]`，CDF `F(x)=1−exp[−exp((x−μ)/β)]`，−∞<x<∞，β>0。

## 独点1：三种极限族由形状参数决定，尾部形态分重尾/轻尾/有界

- SciPy `genextreme` 逐字："For c=0, genextreme is equal to gumbel_r"；"For c≠0, the probability density function … f(x,c)=exp(−(1−cx)^{1/c})(1−cx)^{1/c−1}, where −∞<x≤1/c if c>0 and 1/c≤x<∞ if c<0."
- 三族：c=0 → Gumbel（无界双尾指数衰减）；c<0 等价 Fréchet（重尾、右无界，极端大值概率不可忽略）；c>0 等价 Weibull（右端有界 1/c，极端值有物理上限）。SciPy 明言 "Note that several sources and software packages use the opposite convention for the sign of the shape parameter c." ⇒ 报形状参数必须写「哪套符号约定」，否则重尾/有界读反。
- NIST 从可靠性侧印证：系统 n 个同部件串联、首个失效即系统失效 ⇒ 失效时间是 n 个随机部件时间的最小值，"Extreme value theory says that, independent of the choice of component model, the system model will approach a Weibull as n becomes large."；若观测值有下界（失效时间）极限是 Weibull、无界是 Gumbel Type I。
- Weibull ↔ Gumbel 转换逐字："If t1,…,tn are a sample of random times of fail from a Weibull distribution, then ln(t1),…,ln(tn) are random observations from the extreme value distribution."；Weibull shape γ / characteristic life α → EVD 的 `μ=ln(α), β=1/γ`。⇒ 用 EVD 软件分析 Weibull 数据要先取对数，正如用正态程序分析 lognormal。

## 独点2：块最大值（GEV）与超阈值（GPD/POT）是两条采样路径，不是两个模型

- 块最大值（Block Maxima）：把序列切成等长块（如每年）取每块最大值，极限分布 = GEV（SciPy `genextreme`，三族由 c 定）。损失：每块只用 1 个值、丢掉其余尾部信息。
- 超阈值（Peaks Over Threshold, POT）：只取超过高阈值 u 的超出量 `x−u`，按极值定理其条件分布趋近广义帕累托 GPD。SciPy `genpareto` 逐字 PDF：`f(x,c)=(1+cx)^{−1−1/c}`，defined "for x≥0 if c≥0, and for 0≤x≤−1/c if c<0"；"For c=0, genpareto reduces to the exponential distribution"；"For c=−1, genpareto is uniform on [0, 1]"。
- 形状参数 c 在 GEV 与 GPD 间**共享**（同一尾部指数），但位置/尺度随 u 变（阈值稳定性是模型诊断项）；c≥0 时 GPD 支撑无界→重尾、c<0 时有上界 −1/c。
- 报「用了 EVT」写五件：取极值方式（block maxima / POT）+ 块长或阈值 u + 形状参数 c 与符号约定 + 是否检验阈值稳定性 + 尾部外推的目标（return level / 分位）。
- 两条路径与 §r790C 分位评分、§r825C Theta 分工：那些建条件均值/分位路径，EVT 只建**尾部分布**，不替代中心预测。

## 独点3：尾部外推的硬边界——EVT 不给因果、不保有限样本、不自动给校准

- 理论极限是渐近结论：NIST 原文 "as n becomes large" / "approach a Weibull" ⇒ 样本块数少或阈值太低时尾部拟合不可信；阈值 u 的选择是偏差—方差权衡（高 u 更少样本更合渐近、低 u 更多样本但偏离渐近）。
- EVT 的「独立同分布/平稳」前提常被时间序列违背；气候/金融尾部有聚集（§r815C GARCH 波动率聚集是另一条路径），直接对相依序列取块最大会低估尾部相关。
- 外推不确定性远大于内插：形状参数 c 的微小误差在高分位（如 100 年一遇）被放大；应给 c 的区间与 return level 区间，不给单点「100 年一遇=X」。
- 与 §r794C split conformal 分工：conformal 给有限样本边际覆盖保证但不外推到未见尾部；EVT 敢外推但只渐近、无有限样本保证。两者不是替代关系。
- 与 §r823C MIDAS / §r825C Theta 分工：那两条建中心趋势预测，EVT 只管极值尾部，不能当整体分布模型用。

## 判非与落地

- Wikipedia WebFetch 本地回退禁用、NIST §eda35b 误命中偏度峰度页均如实登记；全库 0 专节；豆包自留地 WB 0 落地；按「增＝加厚现有」0 新建。
- 不覆盖：中心分位预测（§r790C）、有限样本覆盖（§r794C）、波动率聚集（§r815C）、趋势/季节预测（§r825C/§r803C）。
