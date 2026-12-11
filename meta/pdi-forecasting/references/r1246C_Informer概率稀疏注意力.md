# r1246C · Informer / ProbSparse Attention（全文 · 2026-12-11 实拉 · r1246C）

> 来源（≥2 独立域一手）：① AAAI 2021 官方 PDF `cdn.aaai.org/ojs/17325/...pdf` 摘要与引言逐字（WebFetch）；② 北京航空航天大学官方新闻 `tecet.buaa.edu.cn/info/1128/1117.htm`（AAAI 最佳论文、技术解读逐字）；③ 百度百科 Informer 词条（发展/三大创新逐字）；④ HyperAI `openbayes.net` 中文摘要；⑤ 智源社区 BAAI《AAAI 2021最佳论文Informer解读》。均 2026-12-11 实拉。

## 一、AAAI 官方摘要（逐字）

> Many real-world applications require the prediction of long sequence time-series, such as electricity consumption planning. Long sequence time-series forecasting (LSTF) demands a high prediction capacity of the model, which is the ability to capture precise long-range dependency coupling between output and input efficiently. Recent studies have shown the potential of Transformer to increase the prediction capacity. However, there are several severe issues with Transformer that prevent it from being directly applicable to LSTF, including quadratic time complexity, high memory usage, and inherent limitation of the encoder-decoder architecture. To address these issues, we design an efficient transformer-based model for LSTF, named Informer, with three distinctive characteristics: (i) a ProbSparse self-attention mechanism, which achieves O(L log L) in time complexity and memory usage, and has comparable performance on sequences' dependency alignment. (ii) the self-attention distilling highlights dominating attention by halving cascading layer input, and efficiently handles extreme long input sequences. (iii) the generative style decoder, while conceptually simple, predicts the long time-series sequences at one forward operation rather than a step-by-step way, which drastically improves the inference speed of long-sequence predictions. Extensive experiments on four large-scale datasets demonstrate that Informer significantly outperforms existing methods and provides a new solution to the LSTF problem.

- 作者：Haoyi Zhou, Shanghang Zhang, Jieqi Peng, Shuai Zhang, Jianxin Li, Hui Xiong, Wancai Zhang（北航 / UC Berkeley / Rutgers）。AAAI 2021，最佳论文奖。
- 引言实证：LSTM 从短期 12 点（0.5 天）到长期 480 点（20 天）预测变压器站温度，超过 48 点后 MSE 升到不可接受、推理速度骤降、模型开始失败 —— 现有短期方法（≤48 点）撑不住 LSTF。

## 二、三大创新（百度百科 + 北航官方逐字）

1. **ProbSparse 自注意力**：传统自注意力对所有输入算权重，复杂度随长度平方增长；ProbSparse 通过概率稀疏性把时间与内存降到 `O(L log L)`，以**非启发式**方式对自注意力做**长尾显著性分析**，摘取长序列中重要的前后相关性对。
2. **自注意力蒸馏**：把级联层输入减半以突出主导注意力特征，减小网络规模、提升处理极长输入的能力、可堆更深。
3. **生成式解码器**：与逐步（step-by-step）解码不同，一次性预测整段长时间序列，大幅提高长序列预测推理速度。

北航官方逐字：「突破了传统自注意力的计算复杂度限制，提出一种全新的从概率角度进行自注意力矩阵稀疏化的模型 ProbSparse Attention……可以依采样方案将计算复杂度降低至对数线性复杂度……通过生成式解码来实现长序列单次前向输出」。

## 三、边界与分工

- 论文口径：`O(L log L)` 是时间+内存复杂度；`comparable performance on sequences' dependency alignment` 是「依赖对齐相当」，不是「精度全面第一」；`four large-scale datasets` 上显著优于既有方法是论文设定下结论。
- 历史定位：2020 提出、AAAI 2021 发表并获最佳论文；开源 github.com/zhouhaoyi/Informer2020。
- 非终局：后续 PatchTST（§r904C，patch+通道独立自监督迁移）、DLinear（§r1223C，分解+两层线性在多数数据集反超 Transformer 系）说明 LSTF 最优解仍在演化；Informer 是「效率-能力平衡」的一个历史解。
- 与同期其他 PDI 条目分工：Chronos（§r908C）改预训练零样本范式、iTransformer（§r1219L）把变量当 token 倒转 token 轴、TimeMixer（§r1242C）多尺度混合、TimesNet（§r1221C）FFT 找周期折 2D —— 本条改**注意力矩阵的稀疏计算 + 蒸馏 + 生成式解码三件套**，不并存。
