# r851A PDI · PELT变点检测

> 学习轮 r851A（遍1）· 2026-12-01 · 一手实拉存档

## r851A · PELT 变点检测：剪枝换期望线性时间，代价是惩罚选择

**独点1** PELT(Pruned Exact Linear Time, Killick/Fearnhead/Eckley 2012 JASA 107(500):1590-1598)解带惩罚最优分割 min_c[Σ C(y_{τi+1}:τi+1)+βm]，C 默认正态负对数似然(均值/方差成本)、β 每段惩罚；剪枝掉"未来永不可能最优"的候选点，平均复杂度 O(n)（非最坏）、给出全局精确最优（vs binary segmentation 近似）。

**独点2** 惩罚选择=β=2log n 对应 BIC(每段 1 参数；变点加 2 参数故有资料用 log n)、β=2 对应 AIC；ArcGIS 灵敏度 1=BIC、0.5=AIC(斜率变化用更保守公式)；β 过低大量误报、过高漏检真变点，需 penalty sensitivity analysis(β 减半期望变点数约翻倍)。sktime PELT 默认 penalty=None 在 predict 时按数据算 BIC、min_segment_length/step_size 可调。

**独点3** 报告四件=成本模型+β(+min segment length)/变点数与位置/各段均值与标准差/惩罚敏感性；Nile 年流量 n=100、BIC β=4.61、min seg=2 检出 28 变点、段均值 660-1240。边界=假设突变(渐变需 trend filtering)、每段参数模型可能误设、O(n) 是期望非最坏。与 §r808C CUSUM 分工：CUSUM 在线监控累计偏差、PELT 离线全段最优分割(事后定位)。

**来源与判非**：sktime.net/models/pelt（参数+Killick 2012 引文）+ metricgate.com PELT docs（目标函数/剪枝/报告四件）+ stats.stackexchange 617396（β=2log n BIC 推导）（WebSearch 2026-12-01 全文逐字）。豆包自留地 WB 0 落地。
