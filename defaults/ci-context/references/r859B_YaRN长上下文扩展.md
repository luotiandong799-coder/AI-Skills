# r859B CI · YaRN长上下文扩展

> 学习轮 r859B（遍2）· 2026-12-01 · 一手实拉存档

## r859B · YaRN：NTK 分段插值 + 温度缩放，扩窗口同时保住短文本能力

**独点1** YaRN(Yet another RoPE extensioN, ICLR 2024, arXiv:2309.00071)=NTK-by-parts 插值 + 注意力温度缩放。针对 PI 位置插值「统一缩放所有频率→高频信息丢失、局部关系受损」。NTK-by-parts 按波长 λ_d 与比率 r(d)=L/λ_d 分段：r<α(长波长)用 s 线性插值、r>β(短波长)不插值保局部、中间用斜坡 γ(r) 渐进；LLaMA 经验 α=1、β=32。

**独点2** 注意力温度缩放：softmax 前对 logits 除以 t, 等价于把 RoPE 嵌入乘 √(1/t)——因 RoPE 可拆成 2D 旋转矩阵, 缩放可融进预计算嵌入、零额外开销、兼容 FlashAttention2。最优 √(1/t)=0.1·ln(s)+1(s=扩展倍率), 由 LLaMA 7B/13B/33B/65B 拟合、Llama2 亦适用(温度 t 或有普适性)。

**独点3** 动态缩放(Dynamic NTK)：推理时 s=max(1, l'/L) 按当前序列长度自适应, 短序列不插值保原生能力、长序列渐进扩展避免固定 s 下短文本性能折扣与超长断崖；KV 缓存须在施加 RoPE 前缓存(因 s 变时每 token RoPE 都变)。训练：PG19 上 batch64 仅 400 步、用原预训练数据约 0.1% 即达 128k(s=16/32)。与 §r846A 提示缓存分工：那条管 API 层跨请求前缀复用, 本条管位置编码扩窗。

**来源与判非**：arXiv:2309.00071 原论文 PDF(Eq14/15、NTK-by-parts、Dynamic、128k训练) + alphaXiv 2309.00071v2(中文三组件公式/α=1 β=32/400步) + CSDN/leheavengame(PI→NTK-aware→NTK-by-parts→YaRN 演进) + 腾讯新闻(0.1%数据/Code Llama NTK-aware、Qwen7B Dynamic NTK)（WebSearch 2026-12-01 全文逐字）。豆包自留地 WB 0 落地。
