# r1382A · NSA 原生稀疏注意力（Native Sparse Attention）

## 出处
- 论文：Native Sparse Attention: Hardware-Aligned and Natively Trainable Sparse Attention, arXiv:2502.11089，2025-02-18。DeepSeek + 北京大学 + 华盛顿大学；梁文锋为作者之一并亲自提交。获 ACL 2025 最佳论文奖。
- 一手：arXiv abs/HTML；腾讯云开发者社区《硬件对齐+原生训练！DeepSeek NSA 打造高效稀疏 Attention》逐字公式；百度百科 NSA 词条（日期/奖项/三分支）；腾讯网 2025-02-18 报道（Triton kernel 细节）。
- 实拉日期：2026-12-16。判重：NSA / Native Sparse Attention / 原生稀疏注意力 / DeepSeek NSA 全库 0 命中，四态=增（加厚 defaults/ci-context）。

## 独点1 · 三条并行分支 = 全局压缩 + 局部精选 + 近端窗口，门控混合
NSA 用更紧凑的键值 \tilde K_t, \tilde V_t 替代原始 k_{:t}, v_{:t}，按三种映射策略 c∈{cmp, slc, win} 组合：
  o*_t = Σ_{c∈C} g_c^t · Attn(q_t, \tilde K_c^t, \tilde V_c^t)
  g_c^t ∈ [0,1] 由输入特征经 MLP + sigmoid 得到；N_t = Σ_c size[\tilde K_c^t]，靠 N_t ≪ t 保证稀疏率。
- 压缩分支（cmp）：把连续 token 块聚合为块级表示 \tilde K^{cmp}_t = {φ(k_{id+1:id+l}) | 1≤i≤⌊(t−l)/d⌋}，l 为块长、d 为相邻块步长、φ 为带块内位置编码的可学习 MLP；通常 d<l 减少信息碎片化，捕获粗粒度全局语义。
- 选择分支（slc）：只用压缩键值会丢细粒度信息，故块级选择保留 top 重要块——按空间连续块处理（GPU 对连续块访问吞吐高、张量核利用好），重要性分数复用压缩分支注意力计算的中间分数推导，避免额外大开销。
- 滑动窗口分支（win）：处理近期局部上下文。
★分工：与 H2O/SnapKV(r767B) 的「解码期 KV 去留」、KIVI(r775B) 的「KV 位宽」、FlashAttention(r787B) 的「IO 精确注意力」、前缀缓存(r846A) 的「复用」是正交维度；NSA 管「原生可训练的分层稀疏结构」。

## 独点2 · 硬件对齐 = Triton + GQA 组中心加载，消除理论-实测落差
64k 解码时 softmax 注意力延迟占总延迟 70–80%，长上下文瓶颈是硬约束。NSA 基于 Triton 写专用 kernel，采用 Group-Centric Data Loading：把同一 GQA 组的所有 query head 同时载入 SRAM 处理，最大化 Tensor Core 利用率，并通过循环调度消除冗余 KV 传输。这是「硬件对齐」而非纯算法稀疏——直接回应了既有方法的两类失效：
- 推理效率假象：H2O 只在解码稀疏（预填充仍重）、MInference 只关注预填充，至少一阶段与全注意力同成本；Quest 在 GQA 模型虽减计算量但 KV 访存仍高。
- 可训练稀疏误区：聚类法（ClusterKV）动态聚类开销大、离散操作（MagicPIG 的 SimHash）使计算图不连续阻断梯度、HashAttention 非连续访存吃不到 FlashAttention 红利。

## 独点3 · 实证与边界：加速须带阶段/分母，稀疏率非免费
- 64k 序列：解码最高 11.6×，训练前向最高 9.0×、反向 6.0×（论文/腾讯云/百度百科口径一致）。通用基准、长文本任务达到或超过全注意力基线；长上下文建模能力更强。
- 报加速必须带阶段（prefill/decode/forward/backward）与序列长度口径：64k 的 11.6× 不可当「任意长度普适倍率」；对比对象是 Full Attention 且同硬件。
- 边界：训练期原生稀疏是 NSA 与「仅推理稀疏」methods 的分水岭，去掉端到端可训练性则性能回退；同日发布的 MoBA（月之暗面，杨植麟署名）是另一条块稀疏路线（1M token 快 6.5×），二者不可混为同一机制。

> 来源：arXiv:2502.11089（一手） · cloud.tencent.com/developer/article/2498320 逐字公式（2026-12-16） · 百度百科 Native Sparse Attention（2026-12-16） · 腾讯网 20250218A08NR100（2026-12-16）。判重：全库 0 命中，四态=增。
