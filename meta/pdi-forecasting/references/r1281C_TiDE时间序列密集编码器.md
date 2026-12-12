# r1281C · TiDE 时间序列密集编码器 全文来源（PDI · 2026-12-13 实拉）

## 一手来源（4 独立域，逐字）
1. arXiv:2304.08424v5《Long-term Forecasting with TiDE: Time-series Dense Encoder》Das/Kong/Leach/Mathur/Sen/Yu（Google Research / Google Cloud / UCSD）https://arxiv.org/pdf/2304.08424v5 （WebSearch 返回 PDF 全文逐字）
   - 摘要 `we propose a Multi-layer Perceptron (MLP) based encoder-decoder model, Time-series Dense Encoder (TiDE) ... enjoys the simplicity and speed of linear models while also being able to handle covariates and non-linear dependencies`；`we prove that the simplest linear analogue of our model can achieve near optimal error rate for linear dynamical systems (LDS) under some assumptions`；`5-10x faster than the best Transformer based model`。
   - `Our Multi-Layer Perceptron(MLP)-based model is embarrassingly simple without any self-attention, recurrent or convolutional mechanism. Therefore, it enjoys a linear computational scaling in terms of the context and horizon lengths unlike many Transformer-based solutions.`
   - `TiDE encodes the past of a time-series along with covariates using dense MLPs and then decodes time-series along with future covariates, again using dense MLPs.`
   - 贡献 `>10% lower Mean Squared Error on the largest dataset`；`5x faster in terms of inference and more than 10x faster in training when compared to the best Transformer based model`。
2. alphaXiv 中文全文 v5 https://www.alphaxiv.org/zh/overview/2304.08424v5 （WebFetch 200 全文）
   - `TiDE采用通道独立的方法，在训练期间独立处理每个时间序列，同时在整个数据集中共享权重`。
   - 残差块 `包含一个带有一个隐藏层的MLP,使用ReLU激活函数,包括一个用于稳定梯度流的线性跳跃连接,应用dropout进行正则化,并使用层归一化`。
   - 特征投影 `xt → xt~ = ResidualBlock(xt)` `将维度从 r 降至 r~（由 temporalWidth 超参数控制），使得 (L+H) 个时间步的拼接在计算上变得可管理`。
   - 密集编码器 `通过拼接过去的某个时间序列 y1:L、投影的动态协变量 x~1:L+H 和静态属性 a 来创建综合嵌入。这个展平的向量通过多个残差块,为第 i 个时间序列生成编码 e(i)`。
   - 密集解码器 `输出一个大小为 H×p 的向量，该向量重塑为矩阵 D(i)∈R^{p×H}`；时间解码器 `对于每个未来的时间步 t，解码向量 d_t(i) 与相应的投影未来协变量 x~L+t(i) 进行拼接 ... 产生最终的预测 y^L+t(i)。这种"高速公路"连接确保协变量对预测的直接影响`。
   - 全局线性残差 `将回溯窗口 y1:L 直接映射到预测范围长度并将其添加到最终预测中。这种设计确保纯线性模型（类似于 DLinear）仍然是 TiDE 的特例，允许模型在复杂的非线性提供无益处时默认采用更简单的线性映射`。
   - 实证 `在交通数据集上的性能，在 720 步预测范围下，其均方误差比 PatchTST 低 10.6%`；`当上下文长度 L≥1440 时，PatchTST 会遇到 GPU 内存限制，而 TiDE 的序列长度线性扩展`；`使用所有可用协变量，TiDE 在 WRMSSE 指标上比 DeepAR 高出多达 20%`。
3. alphaXiv 摘要页 https://www.alphaxiv.org/abs/2304.08424
   - 摘要中文逐字同 v5；`2024年4月4日`。
4. Google Scholar 引用页 https://scholar.google.co.jp/citations?citation_for_view=zKBqZcEAAAAJ:eQOLeE2rZwMC&hl=zh-CN
   - `发表日期 2023/4/17 期刊 arXiv preprint arXiv:2304.08424`；引用数千级（时点数据，仅作影响力旁证非方法证据）。

## 判非与分工
- 与 r1223C DLinear 分工：DLinear=分解+两层线性（纯线性基线），TiDE=MLP 编解码+协变量+非线性，且全局线性残差把 DLinear 收为特例（非线性无益时自动退化）；与 r1242C TimeMixer（多尺度双向混合+各尺度独立预测器求和）、r1277C Autoformer（自相关序列级连接+内部渐进分解）、r1221C TimesNet（周期折 2D）分工=TiDE 走「无注意力+协变量高速公路直连」路线。
- 边界=论文基准口径；已被更大上下文/更多协变量模型持续迭代，5-10x 是相对当时最佳 Transformer 的推理/训练速度，不写成普适常数。
