# r1381G · Ring Attention 环形注意力（CI 模块 · 2026-12-16）

## §r1381G · Ring Attention 环形注意力（CI · 2026-12-16 实拉，≥2 独立域一手，3 独点；全文见 `references/r1381G_RingAttention.md`）

- **独点1 · ** ★块计算不变性 → 把长序列沿设备维拆分：每设备持一块 query，块间成环传递 KV 块，KV 通信与块注意力计算完全重叠；上下文长度随设备数线性扩展，无需近似注意力亦无额外通信/计算开销（Liu/Zaharia/Abbeel arXiv 2310.01889）。
- **独点2 · ** 实证：TPUv4-512 上 512× 于基线、可达 >1 亿 token；LLaMA-13B 微调到 512K 在 line retrieval 长上下文仍高准确率，优于 GPT3.5-turbo-16K/Claude-2-100K 于扩展长度。
- **独点3 · ** ★与已有上下文技术分工：PagedAttention(r796H) 管显存分页、MQA/GQA(r802C) 管 KV 头共享、前缀缓存(r846A) 管复用；Ring Attention 管跨设备序列并行扩上下文，是正交维度。局限：需底层优化（Triton/Pallas）才能最优性能；块计算比块传输慢才无重叠开销。

> 来源：arXiv:2310.01889 Ring Attention with Blockwise Transformers（v1/v3/v4 abs+HTML 一手） · arxiv.org/abs/2310.1889 交叉引用。判重：全库 0 命中，四态=增。
