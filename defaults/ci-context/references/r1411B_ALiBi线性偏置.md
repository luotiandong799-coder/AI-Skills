# r1411B · ALiBi 线性偏置（CI · 2026-12-18 实拉）

## 判重
- `ALiBi` 在 ci-context/SKILL.md 正文 0；`knowledge-base.md` 唯一命中是 attention sink 节的触发词串 "ALiBi contiguous bias"，非独立方法论节。
- `Train Short, Test Long` / `线性偏置` / `2^(-8i/h)` 全库 0 专节。
- 与 §r859B YaRN（RoPE 插值+温度）分工：那条改的是 RoPE 频率、本条不加位置向量只改分数；与 §r872C LostInTheMiddle（位置偏差现象）分工：那条描述 U 型现象、本条给一种注入位置的机制。净新，四态=增。豆包自留地 0 落地。

## 来源（≥2 独立域一手，2026-12-18）
1. Press/Smith/Lewis《Train Short, Test Long: Attention with Linear Biases Enables Input Length Extrapolation》arXiv:2108.12409（ICLR 2022）摘要页与 Google Scholar 被引页 https://scholar.google.lt/citations?citation_for_view=LeHa8psAAAAJ:zYLM7Y9cAGgC — "ALiBi does not add positional embeddings to word embeddings; instead, it biases query-key attention scores with a penalty proportional to their distance"；1.3B 模型 1024 训练外推 2048、与 2048 训练的 sinusoidal 同 ppl、训练快 11% 省内存 11%；WikiText-103 超强 recency 归纳偏置。
2. yeasy/llm_internals《4.4 ALiBi 与其他相对位置方案》https://github.com/yeasy/llm_internals/blob/main/04_position_encoding/4.4_alibi_others.md — 公式 `score(q_m,k_n)=q_m^T k_n/√d_h − r·(m−n)`；h 为 2 的幂时 r=2^(−8i/h)；8 头乘子 e^(−r(m−n)) 与窗宽 9/18/37/74/147/295/589/1179；T5 对数分桶可学习/NoPE 因果掩码自带位置/分层混合。
3. algorithm.tamnd.com《Attention with linear biases》https://algorithm.tamnd.com/alibi-attention-bias — 偏置不乘 1/√d_k（偏置加在 qKᵀ/√d_k 之后）；伪码 ALIBI-HEAD；斜率几何级数。
4. marovi.ai《ALiBi Positional Bias》https://marovi.ai/index.php?title=ALiBi_Positional_Bias/zh — 静态每头偏置矩阵随距离线性增长；双向任务 B_ij=−m_h|i−j|；BLOOM/MPT/Replit Code 采用；远距 key 被抑制、长程检索更难。
5. AI Understanding《ALiBi 位置偏差》https://aiunderstanding.org/zh-TW/learn/alibi-position-bias — 斜率训练前固定而非学习、每层都加但绝不作用于 value；MPT-7B-StoryWriter 测试生成到 84,000 token；作者发现它可能并未真正利用超出的上下文。
6. 大数据文摘中文解读（微信来源，正文含 WikiText-103 图表）— Early Token Curse（不重叠切段后 10% token 看到 <100 背景，扩到 2000 后降到 5%）；★反例：滑窗式评测下长度变长 ppl 并不显著提升，实际仍只用训练长度背景。

## 逐字要点
- "ALiBi does not add positional embeddings...; it biases query-key attention scores with a penalty that is proportional to their distance"（arXiv:2108.12409）。
- "训练 1.3B 于长度 1024，可外推到 2048，与长度 2048 训练的 sinusoidal 同困惑度，训练快 11%、内存省 11%"。
- "斜率 r=2^(−8i/h)，8 头=1/2..1/256；乘子降到 1% 作有效窗 ln100/r，窗宽依次 9/18/37/74/147/295/589/1179 token，与序列长度无关"（llm_internals）。
- "偏置在 softmax 前加到 qKᵀ/√d_k 上，且偏置本身不乘 1/√d_k"（tamnd）。
- "外推 ≠ 真用满长上下文：滑窗评测下 ALiBi,L=512 与 L=2048 曲线 ppl 不随长度显著下降，作者承认仍只能用到约训练长度的背景"（大数据文摘）。
