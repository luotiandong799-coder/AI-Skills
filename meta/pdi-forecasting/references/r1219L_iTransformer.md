# r1219L · r1219L_iTransformer

轮次：r1219L｜模块：meta｜日期：2026-12-10

## 正文节（已加厚 SKILL.md）

## r1219L · iTransformer：不改模块，只把「token」的轴倒过来——变量成 token，序列成特征（PDI · 2026-12-10 实拉，≥2 独立域一手交叉，3 独点；全文见 `references/r1219L_iTransformer.md`）
- **★倒置：从 time token 到 variate token**：ICLR 2024 摘要逐字——旧 Transformer forecaster「each token formed by multiple variates of the same timestamp」，小感受野 + 变量间内生滞后使 token 语义稀疏、attention map 无意义；iTransformer「the time points of individual series are embedded into variate tokens which are utilized by the attention mechanism to capture multivariate correlations; meanwhile, the feed-forward network is applied for each variate token」。→ 判据：注意力建的是「变量之间」的相关，不是「时刻之间」的推移；这是轴的选择，不是新算子。
- **★组件逐 individually 重分工，无位置编码**：官方 PDF 逐字——`h_n^0=Embedding(X_:,n)` → L 层 `TrmBlock` → `Ŷ_:,n=Projection(h_n^L)`，Embedding/Projection 均为 MLP；LayerNorm 作用在单变量序列表示上（减非平稳、消量纲差，避免旧的跨变量融合过平滑）；「the order of sequence is implicitly stored in the neuron permutation of the feed-forward network, the position embedding ... is no longer needed」；encoder-only，预测交给线性层。→ 判据：顺序信息在 FFN 权重里而非位置编码；移植时别照搬 vanilla 的位置嵌入。
- **★为何有效与边界/分工**：线性预测模型崛起质疑重型 Transformer；倒置扩大局部感受野、变 token 聚合全局序列特征，attention 可换高效变体（FlashAttention 等）、训练/推理 token 数可不同（任意变量数）、更好利用任意回看窗；是 PatchTST 的极端情形（patch = 整条序列）。→ 报四件：变量数/回看窗、token 化维度、是否需跨变量相关（通道独立场景 PatchTST 更合适）、是否需重训（与 §r908C Chronos 预训练零样本不同，iTransformer 在新数据集重训）。与 §r904C PatchTST/§r906C N-BEATS 分工明确。
- 来源：ICLR 2024 Virtual《iTransformer: Inverted Transformers Are Effective for Time Series Forecasting》Spotlight 摘要页全文；ICLR proceedings 官方 PDF (paper 2024 file 2ea18fdc…)(公式1-3/组件重分工/位置编码说明)；今日头条《iTransformer: 倒置Transformer》全文（中文引言/结构/蚂蚁部署）；腾讯云开发者《时序必读论文08 iTransformer解读》；CSDN ICLR2024 Spotlight 解读（六大基准/三类结构设计策略）。均 2026-12-10 逐字。

## 判重与来源说明

本报告为 2026-12-10 一手实拉逐字记录，≥2 独立域交叉；所有 URL 与逐字片段已在正文节来源行列出。
