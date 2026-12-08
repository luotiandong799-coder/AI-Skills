# r906C · N-BEATS / N-HiTS 神经基展开预测全文与判据（PDI · 2026-12-08 实拉）

> 一手来源：Edgepedia 中英双词条《N-BEATS》全文 WebFetch 200 逐字（11 条原始文献著录）+ Nixtla neuralforecast 官方 NHITS 模型文档全文 + GitHub ml-is-all-you-need N-HiTS 论文笔记 + CSDN 论文阅读 + Google Scholar 著录，均 2026-12-08。≥2 独立域一手交叉，零虚构。

## 一、N-BEATS（Oreshkin et al. 2019 arXiv:1905.10437，ICLR 2020）

- 全称 Neural Basis Expansion Analysis for Interpretable Time Series Forecasting。"a deep neural architecture for univariate time series point forecasting, built from deeply stacked fully-connected blocks with backward and forward residual connections, using no recurrence, convolution, or attention."（Edgepedia 逐字）
- **双残差堆叠（doubly residual stacking）**：每块对回看窗口（最近 L 个观测，通常为 H 的倍数）过一小簇 ReLU 全连接层，**不直接输出预测**，而是输出两组系数向量：一组投影到基函数产生**回推 backcast**（输入重构），另一组基于相同内部特征产生**预测 forecast**贡献。回推从输入中减去、留下残差给下一块解释；最终预测是各块预测贡献之和。"stacked very deep, relying on residual paths to keep gradients usable, the way ResNet does for image recognition."
- **两种配置**：N-BEATS-G（generic）不用任何时序专用组件，在异构数据集上表现强劲——论文核心主张"残差块等深度学习基本构件本身就足以解决广泛的预测问题"；N-BEATS-I（interpretable）限制各栈为固定基函数——先跑低阶多项式的趋势栈、再跑谐波（三角函数）季节性栈，趋势栈先跑并传递残差 → 输出自然分解为趋势成分+季节性成分，与 STL 同类分解但由架构自然产生。可解释局限："explains how the forecast is composed, not why"——不把趋势归因于驱动因素，两栈划分取决于第一栈多项式阶数上限，移动上限会改变同一序列的分解。两配置准确率差距通常很小 → 可解释性几乎免费。
- **结果**：M3/M4/TOURISM 上两配置达当时 SOTA，相对统计基准 +11%、相对 M4 冠军（手工神经网络+统计混合）+3%；M4 含 100,000 条序列。Monash 基准 N-BEATS 在 M4 Daily 把 MASE 从 1.141（FFNN）改善到 1.125。
- **单变量局限**：不接收协变量，输入只是序列窗口——"这是一个设计决策，也是当已知未来输入可用时应当采用 TFT 等架构的主要原因"。长时程上通用配置每块预测基每步一个系数（千步预测=每块数千输出系数），参数与计算随时程增长，容量被用于拟合高频抖动，而长时程只需平滑低频形状。

## 二、N-HiTS（Challu, Olivares, Oreshkin et al. 2023 AAAI 37(6)）

- 全称 Neural Hierarchical Interpolation for Time Series。"an MLP architecture with multi-rate processing for long-horizon forecasting, 50x faster than Informer."（Nixtla 官方文档逐字）保留 N-BEATS 双残差栈，用信号处理两思想解决长时程低效：
  1. **多速率输入采样（multi-rate data sampling）**：每块用 MaxPool 对不同子采样输入，跨栈 kernel 递增，过滤高频、聚焦低频趋势。
  2. **分层插值（hierarchical interpolation）**：每块在低时间分辨率预测，再插值重建完整时程；跨栈表达比递增，用更少平滑插值捕捉更细细节。
- **结果**："On the long-horizon forecasting task NHITS improved accuracy by 25% on AAAI's best paper award the Informer, while being 50x faster."（Edgepedia 另记为平均 +20% / 50×，口径略异如实登记）；消融中原始 N-BEATS 在长时程多变量基准始终更差，尤其 N-BEATS-I——作者称其多项式趋势与正弦季节基是"对长时程预测有害的归纳偏置"。
- **Nixtla 官方默认参数**：`stack_types=["identity","identity","identity"]`、`n_blocks=[1,1,1]`、`mlp_units=3*[[512,512]]`、`n_pool_kernel_size=[2,2,1]`、`n_freq_downsample=[4,2,1]`、`pooling_mode="MaxPool1d"`、`interpolation_mode="linear"`；loss 默认 MAE。
- **NBEATSx**：N-BEATS 加外生变量扩展，电价预测研究相对原始 N-BEATS +近 20%、相对成熟统计/ML 方法 +至多 5%，保留趋势/季节/外生分解的可解释配置。

## 三、判据、分工与来源

- **报四件**：① 哪种配置（generic / interpretable 固定基 / N-HiTS 多速率+插值 / NBEATSx 带外生）；② 是否分趋势栈+季节栈及其多项式阶数/谐波设定；③ 长时程是否用多速率采样+分层插值及 kernel/downsample 参数；④ 单变量无协变量是否满足（有已知未来输入须换 TFT r838C）。
- **不防**：不给有限样本覆盖（conformal §r794C）；不做变点（§r808C/§r851A）、趋势显著性（§r898C Mann-Kendall）、临界慢化（§r889C）判定；长时程 N-BEATS-I 固定正弦/多项式基反而有害；单变量架构无法用外生冲击解释（那属 NBEATSx 或 TFT）。
- **分工**：与 §r838C TFT（三类输入+门控+分位+可解释性）、§r902C 小波（显式时频分解+多分支重构）、§r904C PatchTST（patch token+通道独立）、§r834C DeepAR（全局自回归 LSTM）、§r820C ARIMA/§r803C ETS/§r830C HW（统计模型）异命题——N-BEATS 家族是纯 MLP + 双残差堆叠 + 基函数展开，既不用注意力也不用循环。DLinear/NLinear（Zeng et al. 2022）一层线性层在长时程优于多数 Transformer，是对 N-BEATS 教训"简单线性/MLP 难超越"的重申。
- **判重**：全库对 N-BEATS/N-HiTS 仅 r838C TFT 与 r902C 小波的判非词面命中（0 专节），module-memory 仅 r902C 配套词；豆包自留地 WB 0 落地 → 「增＝加厚现有」。
