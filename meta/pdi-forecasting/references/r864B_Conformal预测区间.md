# r864B PDI · Conformal预测区间

> 学习轮 r864B（遍2）· 2026-12-01 · 一手实拉存档

## r864B · Conformal Prediction：给任意预测器套上分布无关的有限样本覆盖区间

**独点1** Conformal prediction(Vovk-Gammerman)=给任意预测器套上分布无关、有限样本覆盖率保证的区间。Split conformal：留校准集 n 个不参拟合, 算不一致性分数 s_i=|y_i−ŷ_i|, 取第 k 小 d=R_(k), k=⌈(n+1)(1−α)⌉, 区间[ŷ−d, ŷ+d]；n+1 而非 n 是有限样本保证的关键(非四舍五入)。若校准与新知识可交换(exchangeable), ≥1−α 的新结果落入区间。

**独点2** 保证是边际/平均覆盖：等宽区间在小值覆盖 99.1%、大值 66.1%、均值 83.3%(目标80%)——须按组查覆盖, 别只看总体。Nixtla 实现：每个(series, horizon)单元存一个 q(带宽随 horizon 变宽)、calibrate_cv 返回新 fitted 对象、k=ceil((1−α)(n+1))(n=24, α=0.1→k=23 取第23小)。

**独点3** 时序破坏可交换性：序列切分(sequential split, 训练集在前校准集在后, t_c≫H)替代随机切分保时序结构；滚动窗口在线更新不一致性分数求 long-run coverage。分布漂移下静态 conformal 覆盖塌陷(54.5%)→近52周重校准 79.8%→adaptive conformal inference(每次命中/miss 后调 α)82.5%。AdaptiveConformalPredictor(α目标失覆盖、γ适应率)用于漂移/regime shift；SplitConformalPredictor 用于平稳。边界：只在 holdout 评估覆盖(别用校准集)、持续低覆盖=漂移信号、典型名义覆盖±5%。与 §r851A PELT 分工：PELT 离线定位变点, conformal 给任意预测套覆盖区间。

**来源与判非**：Monash wp20-2024/arXiv:2410.13115(在线多步conformal+顺序切分+滚动框架) + Nixtla conformalforecast split docs(k=ceil公式/n=24算例/按horizon) + Ka Ming Fung博客(平均覆盖假象/时序54.5→79.8→82.5/代码) + temporalcv API docs(Split vs Adaptive/常见错误)（WebSearch 2026-12-01 全文逐字）。豆包自留地 WB 0 落地。
