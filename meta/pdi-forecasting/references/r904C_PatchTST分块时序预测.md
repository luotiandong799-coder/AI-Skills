# r904C · PatchTST 分块时序 Transformer

> PDI · 2026-12-08 实拉。≥2 独立域一手：arXiv:2211.14730《A Time Series is Worth 64 Words: Long-term Forecasting with Transformers》(Nie, Nguyen, Sinthong, Kalagnanam; Princeton + IBM Research; ICLR 2023) 摘要与 PDF 全文 WebFetch 200 逐字 + GitHub 官方实现 yuqinie98/PatchTST README（经 tianjiu233 镜像 WebFetch 逐字）+ HuggingFace Transformers PatchTST 文档 WebFetch 200 逐字 + Google Scholar 著录（被引 7799）交叉。

## 一、两个关键设计（摘要逐字）
- "It is based on two key components: (i) segmentation of time series into subseries-level patches which are served as input tokens to Transformer; (ii) channel-independence where each channel contains a single univariate time series that shares the same embedding and Transformer weights across all the series."
- ① **Patching**：把时间序列切成子序列级 patch，作为 Transformer 的输入 token。动机逐字："a single time step does not have semantic meaning like a word in a sentence, thus extracting local semantic information is essential in analyzing their connections."
- ② **Channel-independence**：每个通道是单变量序列，所有序列共享同一 embedding 与 Transformer 权重。

## 二、Patching 的三重收益（摘要逐字）
- "local semantic information is retained in the embedding; computation and memory usage of the attention maps are quadratically reduced given the same look-back window; and the model can attend longer history."
- 即：保留局部语义；同样回看窗下注意力计算与内存**二次方**下降；能看更长历史。论文 Table 1 案例（Traffic 数据集，预测 96）：带 patch 用 L=96 → 40s，不带 patch 用 L=336 → 100s（40×）；不同 L 与 token 数 N 下 MSE 从 0.518→0.447→0.397→0.367（channel-independent）→0.349（self-supervised）。

## 三、为什么它成立：对"线性模型打败 Transformer"的回应
- 引言逐字：Informer/Autoformer/FEDformer 是当时最好变体，"it is shown in the recent paper (Zeng et al., 2022) that a very simple linear model can outperform all of the previous models on a variety of common benchmarks and it challenges the usefulness of Transformer for time series forecasting."
- PatchTST 是对此的回应——用 patch + channel-independence 让 Transformer 真正优于线性模型。官方 README：PatchTST/64 相比最佳 Transformer 基线 "overall 21.0% reduction on MSE and 16.7% reduction on MAE"，PatchTST/42 为 20.2%/16.4%，且优于 DLinear 等非 Transformer 模型。

## 四、自监督预训练与迁移（摘要逐字）
- "We also apply our model to self-supervised pre-training tasks and attain excellent fine-tuning performance, which outperforms supervised training on large datasets. Transferring of masked pre-trained representation on one dataset to others also produces SOTA forecasting accuracy."
- 官方实现分 supervised 与 self-supervised 两个目录；预训练 `--mask_ratio 0.4`，微调可 linear probing 或全网络 fine-tune。HuggingFace 提供 PatchTSTForPrediction / PatchTSTForClassification / PatchTSTForPretraining / PatchTSTForRegression 四类头。

## 五、工程参数（HuggingFace PatchTSTConfig 逐字）
- `num_input_channels` 默认 1；`context_length` 默认 32；`patch_length` 默认 1；`patch_stride` 默认 1；`num_hidden_layers` 默认 3；`d_model` 默认 128；`num_attention_heads` 默认 4。
- 分布输出头 `distribution_output` ∈ {student_t, normal, negative_binomial}（当 loss="nll"）；`loss` ∈ {mse, nll}——即支持点预测与参数化概率预测两种口径。
- 官方示例常用 `patch_length=12, stride=12, context_length=512`（patch 长=步长→不重叠分块）。
- `past_observed_mask`：1=已观测、0=缺失（被替零的 NaN）——缺失值显式建模。

## 六、报"用了 PatchTST"四件事
① patch_length 与 stride（决定 token 数与是否重叠）；② 是否 channel-independent 及跨通道共享权重；③ 监督 / 自监督预训练 + 是否迁移；④ loss 口径（mse 点预测 vs nll 分布头）与缺失掩码。

## 七、边界与判非
- 边界：patch 把单点变局部语义是**归纳偏置**，非万能——对极短序列（context_length 不足切 patch）收益有限；分布头给参数化分布但**不给 conformal 有限样本覆盖保证**（§r794C）；channel-independence 放弃显式跨通道依赖建模（与 §r838C TFT 的 VSN/注意力显式看变量重要性分工）。
- 与 §r838C TFT 分工：TFT 三类输入（static/observed/known）+ 门控 GRN + 分位输出 + 可解释注意力；PatchTST 靠 patch + channel-independence 的简单结构，无 known-input 区分与可解释权重。
- 与 §r902C 小波多分辨率：小波是显式时频分解 + 多分支 + 逆变换重构；PatchTST 是学习式分块 token + 单一 Transformer 编码器。
- 与 §r820C ARIMA / §r803C ETS / §r830C Holt-Winters（统计模型）、§r834C DeepAR（全局自回归 LSTM）、§r836C GPR（核）异命题。
- 全库 0 专节（判重扫描 PatchTST 命中文件 0）；豆包自留地 WB 0 落地。
