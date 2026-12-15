# r1333C · TCN 时序卷积预测：因果+膨胀+残差，把感受野当设计变量

- 模块：PDI｜落地技能：`meta/pdi-forecasting` SKILL §r1333C → 1.61.0
- 实拉日期：2026-12-15；三轮 C（13 模块实拉主线第 162 批 r1333）
- 独立来源（≥4 域一手，逐字交叉）：
  1. Bai/Kolter/Koltun《An Empirical Evaluation of Generic Convolutional and Recurrent Networks for Sequence Modeling》arXiv:1803.01271（ICML 2018）abs `https://arxiv.org/abs/1803.01271` / PDF / HTML v2 `https://arxiv.org/html/1803.01271v2`；代码 `https://github.com/locuslab/TCN`
  2. WaveNet van den Oord et al. 2016 `https://arxiv.org/abs/1609.03499`（膨胀因果卷积起源）
  3. Darts TCNModel 官方 API `https://unit8co.github.io/darts/generated_api/darts.models.forecasting.tcn_model.html`（input_chunk_length / output_chunk_length / num_layers 自动选层）
  4. ModernTCN（ICLR 2024 Spotlight）与 918 次金融受控基准（mean rank 1.333 vs PatchTST 2.000）
  5. SCINet arXiv:2106.09305（经典 TCN 中间层感受野有限、单一共享 filter 抹平动态）
  6. TFT arXiv:1912.09363（Temporal Fusion Transformer，TFT = Transformer 非卷积；ITFT 用因果膨胀卷积替换 LSTM 局部层）

## 独点 1 · 三个构件与"TCN 不是新架构"
- 论文原文：TCN 不是新架构，而是 `a simple descriptive term for a family of architectures`，两个特征：卷积是**因果的**（`no information leakage from future to past`）、任意长序列映射到**等长输出序列**。`TCN = 1D FCN + causal convolutions`（本质是 Waibel 1989 时延神经网络加左 padding 使层长相等）。
- 因果卷积：输出 t 只与前层 t 及更早元素卷积；每层加 kernel_size−1 长度零填充，且**只在左侧填**保证因果。
- 膨胀卷积（论文 Eq.2）：`F(s) = (x *_d f)(s) = Σ_{i=0}^{k-1} f(i)·x_{s−d·i}`，d 为膨胀因子、k 为 filter 大小；单层有效历史 =(k−1)·d；d 随深度指数增长 `d=O(2^i)`。**避免感受野空洞需 k≥b**（b 为膨胀基数，b>k 时有效历史有洞）。
- 残差块：`o = Activation(x + F(x))`，每块含两层膨胀因果卷积（各接 ReLU）、卷积核权重归一化、每个膨胀卷积后 spatial dropout（整通道置零）、输入输出宽度不同时 skip 路径加 1×1 卷积。论文附录 C 消融证实残差"稳定训练、更快收敛、更好终值"；通用 TCN 不用 GLU 门控（等参数下门控在 PTB 有效但 T=1000 copy-memory 反而变差）。
- 谱系：WaveNet 引入膨胀因果卷积；TCN 比 WaveNet 更简单——无跨层 skip、无条件、无 context stacking、无门控激活。

## 独点 2 · 感受野是设计变量：先定业务最大滞后，再反推最小深度
- 公式分两级，TCN 特有**因子 2**（每残差块含两层同膨胀卷积）：
  - 单层因果卷积有效历史 =(k−1)·d；L 个残差块、kernel k、膨胀基数 b：`RF = 1 + 2(k−1)·Σ_{i=0}^{L−1} b^i = 1 + 2(k−1)(b^L−1)/(b−1)`（b>1）；b=1 时 `RF = 1+2(k−1)L`。
  - 校验：k=3,b=2,L=4 → 1+2·2·(1+2+4+8)=61。常见错版漏掉因子 2（那是"按层计"公式，不是"按块计"）。
- 调参顺序：先把业务需要的最长滞后（如 2–3 个季节周期）定为 look-back 窗口 l，再解最小 L 使 RF≥l；RF 随深度几何增长 → 深度对 l 是**对数级**不是线性。
- 论文明确：最重要是选 k 与 d 使 RF 覆盖任务所需上下文；`relatively insensitive to hyperparameter changes, as long as the effective history (i.e., receptive field) size is sufficient`。k≥b（常 k=3,b=2）。
- Darts API 对应：look-back=`input_chunk_length`、直接预测视界=`output_chunk_length`、`num_layers=None` 触发"最小块数自动选以覆盖全历史"（即上述公式）；`dilation_base`/`kernel_size`/`num_filters` 为 RF 旋钮。
- 推理存储是真实缺点：RNN 推理只带固定隐状态 h_t，TCN 必须保留到有效历史长度的原始序列；实践按最小够用 RF 训练、推理只喂最后 R 步。直接多步预测（一次性出全视界、无自回归反馈）时，SCINet 指出 look-back 窗口内可用普通居中卷积、因果只需用于自回归预测。

## 独点 3 · 与 RNN/Transformer 的权衡，以及"没有架构通吃"
- Bai 等原论文：等参数量下简单 TCN 在 adding problem、MNIST、copy-memory、polyphonic music、word/char LM 上广泛超过 LSTM/GRU 且有更长有效记忆；copy-memory TCN 对所有序列长度收敛到 100%，LSTM 在 T<50 跌破 20%、GRU 在 T<200 跌破 20%。但论文自己声明边界：较小 PTB 上调优+正则的 LSTM 胜过 TCN；若干任务专用架构胜过两者。
- TCN vs RNN 五点：训练与推理都**可并行**（卷积整序列同时处理，RNN 需逐时间步）；RF 由深度/膨胀/filter 灵活控制（RNN 受隐状态大小限）；反向传播路径不与序列方向对齐、避消失/爆炸；训练内存更低（filter 层内共享）；变长输入可滑动窗口当 RNN 替代品。代价：推理需存原始序列（RNN 只存 h_t）；域迁移到需更长记忆的任务时可能静默变差。
- TCN vs Transformer 未定论：ModernTCN（ICLR2024）用大 depthwise 核 + cross-time/cross-variable ConvFFN 重回五任务 SOTA；918 次金融受控基准 ModernTCN 平均排名 1.333、75% 第一，PatchTST 2.000，架构解释约 99.9% RMSE 方差；但 2025 光伏基准 Transformer 最优（R²=0.9696）、Statewide-load 研究 MLP/N-BEATS 胜过 TCN/LSTM/TFT、降雨预报 TFT 明显胜 TCN（RMSE 4.86 vs 5.99）。SCINet 指出经典 TCN 两限：每层单一共享 filter 平均掉不同动态、中间层 RF 有限（只有最后层看全 look-back）。
- TFT 辨析：Temporal **Fusion Transformer** 是 Transformer（arXiv:1912.09363）不是卷积；四件套=静态协变量编码器 + 门控/样本依赖变量选择 + seq2seq 局部处理（用 LSTM）+ 时序自注意力解码器；消融显示去局部处理 P90 损失升幅最大。2025 ITFT 论文用因果膨胀卷积网络（CDCN）替换 TFT 的 LSTM 局部层。
- 与既有预测技能分工：§r904C PatchTST（patch token + 通道独立）、§r1221C TimesNet（FFT 折 2D 取 top-k 周期）、§r1246C Informer（ProbSparse 注意力）、§r906C N-BEATS/N-HiTS（MLP 基展开）、§r1223C DLinear（分解+线性反证）。本条补**因果/膨胀/残差卷积 + 感受野公式**空位，不与上述重复。
- 判据：报"用了 TCN"必须写四件——因果左 padding / 膨胀因子 d 与 k≥b / 残差块两层 / RF 公式与 look-back 对齐；只说"用卷积做时序"不算。

## 与既有条目分工
- 提升层：PDI 时序模型分支的"卷积系"判据检查单。触发词：TCN、causal convolution、dilated convolution、receptive field、residual block、WaveNet、ModernTCN、SCINet、look-back window、input_chunk_length、TFT vs TCN、1803.01271。
