# r855B VI · 标注一致性Kappa与Alpha

> 学习轮 r855B（遍2）· 2026-12-01 · 一手实拉存档

## r855B · Cohen κ / Krippendorff α：按评分者数与缺失选系数，κ 会被类别不平衡骗

**独点1** 三类选择：Cohen kappa=恰好2评分者、nominal(有序用 weighted kappa)、无缺失；Fleiss kappa=3+评分者、nominal、完整数据；Krippendorff alpha=任意评分者数、任意数据类型(nominal/ordinal/interval/ratio)、原生处理缺失。κ=(p_o−p_e)/(1−p_e)；阈值 Landis-Koch ≥0.61 substantial、alpha ≥0.667 tentative/≥0.80 firm。存疑默认用 alpha(两人 nominal 时退化为 Scott's pi, 无损)。

**独点2** kappa 悖论：类别极不平衡(95%非欺诈)时双方都猜多数类→原始一致 90% 但期望机会 0.905→κ≈−0.05(比随机还差)。必须同时报观测一致率+完整混淆矩阵+各类别一致率+少数类单独一致率；严重不平衡时报 PABAK 或少数类召回更诚实。示例：1000例900一致、95%多数→κ−0.05——90% 的幻灯片与 κ−0.05 的幻灯片描述同一数据集。

**独点3** 不一致拆三类分别修：随机抖动(同人隔周重标 5-10% 算 self-agreement→细则模糊/疲劳)、边界分歧(切分点差→明确开闭区间/最小粒度)、系统性偏移(集中在少数类方向一致→校准会+黄金样本复核)。只看一个总数字会把三类混成「再培训」。连续打分(1-5主观)用 ICC 或 alpha 的 interval, Fleiss 不适用。与 §r842A FDR 分工：FDR 管多重比较, 本条管「人工标签本身可信吗」。

**来源与判非**：MetricGate Cohen vs Fleiss vs Krippendorff(三步选择/阈值/R代码) + StatsTest rater-agreement + 魔搭社区 modelscope.cn/learn/437569(三类不一致/kappa 被不平衡骗) + dataxpower IAA 2026(900/1000算例/BraTS/FDA)（WebSearch 2026-12-01 全文逐字）。豆包自留地 WB 0 落地。
