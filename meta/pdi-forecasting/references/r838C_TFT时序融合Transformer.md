# r838C · TFT 时序融合 Transformer：多视界分位预测 + 内置可解释性

> PDI · 2026-11-30 实拉 · 2 独立域一手全文逐字交叉（arXiv:1912.09363 原论文 ar5iv/html/pdf 全文 + arXiv:2405.08293 机场延误应用论文）
> 判重：全库 SKILL.md + module-memory + co-learn + references 对 `Temporal Fusion` / `TFT` / `N-BEATS` / `Informer` / `Autoformer` 0 命中；层次预测 r750C（加总一致）异命题、DeepAR r834C（全局自回归 LSTM 输出分布参数）异命题、GPR r836C（核协方差）异命题。豆包自留地 WB 0 落地。

## 独点1 · 三类输入 + 直接多视界分位输出

论文逐字：多视界预测「contain a complex mix of inputs -- including static (i.e. time-invariant) covariates, known future inputs, and other exogenous time series that are only observed historically -- without any prior information on how they interact with the target」。输入分三类：
- static covariates $\bm{s}_i$（实体级、时间不变，如 item/store ID）；
- observed inputs $\bm{z}_{i,t}$「can only be measured at each step and are unknown beforehand」；
- known inputs $\bm{x}_{i,t}$「can be predetermined (e.g. the day-of-week at time t)」——只有这一类未来时刻已知。

分位预测公式 (1)：$\hat{y}_i(q,t,\tau)=f(q,\tau,y_{i,t-k:t},\bm{z}_{i,t-k:t},\bm{x}_{i,t-k:t+\tau},\bm{s}_i)$——同时输出 $\tau\in\{1..\tau_{max}\}$ 各视界的第 q 分位（如 10/50/90）；已知输入跨整个回看+预测窗，观测/目标输入只到预测起点 t。这是**直接多视界**（direct），不是递归。

分位输出层（公式 23）：$\hat{y}(q,t,\tau)=\bm{W}_q\tilde{\bm{\psi}}(t,\tau)+b_q$，对 temporal fusion decoder 输出做线性变换得各分位；只对未来视界生成。

## 独点2 · 五组件架构：门控让"不需要的深度"可跳过

论文逐字列出五大组件：
1. **Gating Mechanisms**「to skip over any unused components ... providing adaptive depth and network complexity」——GRN（Gated Residual Network）为主构件，`GRN_ω(a,c)=LayerNorm(a+GLU_ω(η1))`，`GLU_ω(γ)=σ(W3γ+b3)⊙(W4γ+b4)`；GLU 让 TFT「control the extent to which the GRN contributes to the original input a – potentially skipping over the layer entirely if necessary」。小/噪声数据可走浅路径。
2. **Variable Selection Networks**「to select relevant input variables at each time step」——instance-wise，对 static/past/future 各用独立 VSN，权重 $\bm{v}_{\chi t}=\mathrm{Softmax}(\mathrm{GRN}_{v_\chi}(\Xi_t,\bm{c}_s))$，加权和 $\tilde{\bm{\xi}}_t=\sum_j v_{\chi t}^{(j)}\tilde{\bm{\xi}}_t^{(j)}$；顺带去掉噪声输入。
3. **Static Covariate Encoders**——四个 GRN 编出不同 context 向量（变量选择 $\bm{c}_s$、局部处理 $\bm{c}_c/\bm{c}_h$、静态富集 $\bm{c}_e$），$\bm{c}_c/\bm{c}_h$ 用来初始化第一个 LSTM 的 cell/hidden state。
4. **Temporal Processing**——LSTM encoder-decoder 做局部处理（同时替代 positional encoding，给时序归纳偏置），长程依赖用**可解释多头注意力**：关键改动是「share values in each head, and employ additive aggregation of all heads at the output」，$\tilde{A}(Q,K)=\frac{1}{H}\sum_h A(QW^Q_{(h)},KW^K_{(h)})$——各头学不同时间模式但共享值集，注意力权重才能聚合成一个可解释矩阵；带 causal mask（只看过去）。
5. **Multi-Horizon Prediction Intervals**——即独点1 的分位输出。

## 独点3 · 可解释性三用途、实证与边界

三个可解释用途（逐字，且强调**跨全数据集聚合**而非单例放大）：① variable importance 聚合 VSN 权重看哪些变量重要（Retail 上静态最大权重是 item/store number，历史输入是 log sales 过去值，未来输入是促销期与国定假日）；② persistent temporal patterns 看固定 lag 的注意力——电力/交通在 24h 间隔有规律峰（日季节），零售略弱周模式；③ regimes/events 用注意力分布距离 `dist(t)>0.3` 标显著区间，2008 金融危机高波动期注意力模式明显偏移。

实证（Table 1 逐字，P50/P90 quantile loss，括号为相对 TFT 增加）：TFT 全部数据集最优，中位数上「7% lower P50 and 9% lower P90 losses on average compared to the next best model」。Electricity P50：TFT 0.055 vs DeepAR 0.075(+36%)/ARIMA 0.154(+180%)；Traffic P50 0.095 vs Seq2Seq 0.105(+11%)/ARIMA 0.223(+135%)；Retail P50 0.354 vs MQRNN 0.379(+7%)/ConvTrans 0.429(+21%)；Volatility P50 0.039 vs 0.042(+7%)。消融：时间关系组件（local processing + self-attention）影响最大（P90 >6% 平均、个别 >20%），static encoders/VSN 次之（>2.6% 平均、最高 7.9%），gating 平均 1.9%（volatility 上 4.1%，小噪声数据门控更有用）。

应用侧佐证（arXiv:2405.08293《Airport Delay Prediction with Temporal Fusion Transformers》全文逐字，WebFetch 200）：三类输入advantages（已知未来机场需求 / 仅历史已知的历史延误 / 静态机场 ID）、多步预测、分位区间给空管更信息、可解释性识别延误关键因素；设定回看 8 步（2 小时）、预测 16 步（4 小时）。

边界：论文未给出有限样本覆盖保证（分位 loss 是校准口径，不是 conformal coverage）；注意力作为解释是聚合视角的洞察，非因果；需要三类输入按时序可得性严格切分——把"仅历史观测"变量误当已知未来用会造成前视泄漏；`τ_max` 个视界同时输出，成本随视界数增长；与 DeepAR（自回归采样路径）、Prophet（分解拟合）、GPR（核后验）、conformal r794C（有限样本覆盖）分工。

**报"用了 TFT"写四件**：① 三类输入是否按可得性切分（已知未来 / 仅历史观测 / 静态）；② 是否直接多视界分位输出及分位集合；③ 可解释性怎么落地（VSN 权重 / 注意力 lag 模式 / regime 距离阈值）；④ 数据规模与是否需要门控跳层（小噪声数据门控收益更大）。
