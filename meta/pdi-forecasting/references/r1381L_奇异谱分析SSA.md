# r1381L · 奇异谱分析 Singular Spectrum Analysis（PDI 模块 · 2026-12-16）

## §r1381L · 奇异谱分析 SSA（PDI · 2026-12-16 实拉，≥2 独立域一手，3 独点；全文见 `references/r1381L_奇异谱分析SSA.md`）

- **独点1 · ** ★无参数模型方法：把长度 N 序列嵌入为 L×K 轨迹矩阵（K=N-L+1，Hankel），SVD 得特征三元组 → 分组（趋势/振荡/噪声）→ 对角平均（Hankelization）重构；不假设平稳/线性/先验趋势形状，让数据自己揭示结构（窗口 L≈N/2 或主周期整数倍）。
- **独点2 · ** ★预测用线性递归：垂直系数 R²=Σu_Li²（左奇异向量末元素平方和），R²<1 时递归公式稳定；R²→1 分母趋零不稳，改用向量预测（逐步扩矩阵+投影到信号子空间）。成对的近等奇异值+近似正弦特征向量=单一周期分量。
- **独点3 · ** 适用=趋势+振荡+噪声混合、无可靠参数模型、短中期预测；不适合长程/突发结构断裂/极短序列。实证：SSA 分解降噪后配 NARNN/SVM 优于单一模型与 ARIMA（股价），SSA 优于 EMD（上证指数）；与 LSTNet（§r1378L）分工——那条管卷积+循环+AR，本条管 SVD 分解重构的无参数路线。

> 来源：metricgate.com SSA Forecasting + SSA Advanced（递归 R²/向量预测/四阶段） · Nature Research Intelligence SSA topic（无参数/非线性非平稳） · Zenodo SSA-NARNN 股价预测 PDF · MBA智库 奇异谱分析。判重：全库 0 命中，四态=增。
