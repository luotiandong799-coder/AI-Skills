# r1414A · RetNet 保留网络（Retention）：并行训练 / 循环推理 / 分块长序列三范式同源

> 模块：CI 上下文｜载体技能：`defaults/ci-context`｜实拉日期：2026-12-18｜轮号 r1414-A

## 一、它解决什么：打破"不可能三角"

Transformer 的训练并行性好，但推理每步复杂度 O(N)、KV cache 随序列线性涨内存，长上下文部署昂贵；线性注意力/循环网络推理便宜却难并行训练、性能逊色。RetNet（Sun/Dong/Huang/Ma/Xia/Xue/Wang/Wei，arXiv:2307.08621，2023-07-17，微软亚研院+清华）用**多尺度保留（multi-scale retention）替代标准自注意力**，同时拿到：训练并行、O(1) 推理、媲美 Transformer 的性能。官方数字：7B 参数 / 8k 序列，解码速度是带 KV cache 的 Transformer **8.4×**、内存省 **70%**；训练相对 Transformer+FlashAttention 省内存 25–50%、快约 7×；模型规模 >2B 后 PPL 优于 Transformer；推理成本与序列长度无关、延迟对 batch 不敏感。

判据：报这些倍率必须挂"模型规模 + 序列长度 + 基线配置（是否带 KV cache / FlashAttention）"三项，否则是把实验点当普适结论（同 r742B 标称窗口非能力证据、r1411B ALiBi"外推≠用满长上下文"）。

## 二、独点1 · 指数衰减代替 softmax，复数空间承载位置，可导出三种等价范式

核心改动：把注意力分数里的 softmax 换成**与距离相关的指数衰减项** `D_nm = γ^(n−m) · 1[m≥n]`（因果），并把位置信息放进复数空间（xPos 相对位置嵌入路线），从而使同一映射既能写成并行式也能写成循环式。

- **并行式（训练用）**：`Retention(X) = (Q Kᵀ ⊙ D) V`，D 融合因果掩码与指数衰减，形状与自注意力 `(QKᵀ/√d) V` 类似，能吃满 GPU 并行。
- **循环式（推理用）**：`S_n = γ S_{n−1} + K_nᵀ V_n`，`Retention(X_n) = Q_n S_n`（† 为共轭转置）。每步只更新固定大小状态 S，**O(1) 时间与内存、无需 KV cache**——这是 8.4×/省 70% 的来源。
- **分块循环式（长序列用）**：切块长 B，块内用并行式、块间用循环式传状态：
  `R_i = K_[i]ᵀ (V_[i] ⊙ ζ) + γ^B R_{i−1}`，`ζ_ij = γ^(B−i−1)`；
  `Retention(X_[i]) = (Q_[i]K_[i]ᵀ ⊙ D)V_[i] + (Q_[i]R_{i−1}) ⊙ ξ`，`ξ_ij = γ^(i+1)`。
  块内并行保速度、块间循环省显存，长序列线性复杂度 O(N)。

★三范式**数学等价、性能一致**，只是同一 retention 的三种算法形态，按"训练/推理/长序列"切换，不是三个不同模块。判据：把 retention 说成"另一种 attention 技巧"是 category error——它动的是序列建模机制本身，需要从头训练（见独点3）。

## 三、独点2 · 多尺度 γ + GroupNorm 才是工程可用关键

- 每层用 `h = d_model/d` 个 retention 头，各头不同的 γ 尺度：`γ = 1 − 2^(−5−arange(0,h)) ∈ R^h`，层间共享、固定不学。不同 γ = 不同的衰减时间常数 = 每头一个"记忆时间窗"，多尺度叠加提升表达力。
- 加 **swish 门**补非线性（retention 本体是线性的）。
- **GroupNorm 对每个头单独归一化**（沿用 SubLN）：多尺度 γ 导致各头方差统计不同，统一归一化会破坏数值精度；利用 GroupNorm 的尺度不变性抬升 retention 层的数值精度。
- 块结构：L 个相同块堆叠，残差连接 + Pre-LayerNorm，每块 = MSR + FFN，与 Transformer 布局一致、上手成本低。

判据：只写"用衰减替代 softmax"不讲多尺度 γ 与逐头 GroupNorm，等于给了个数值不稳、表达力受限的残缺方案。

## 四、独点3 · 它是"架构位"而非"免训练推理技巧"，与 KV 优化族正交

- RetNet 要**从头按该架构训练**（官方 160M–13B scaling 曲线、3B 万亿 token 训至与 StableLM 相当），不是现成 decoder-only 模型上插一下就能用的推理加速。归类为架构替换，与 prompt 缓存（r710B）、KV 量化（KIVI 2bit）、token 驱逐（H2O/SnapKV）、头共享（MQA/GQA）、低秩 KV（MLA）、投机解码、PD 分离**正交且不可互换**——后者都在"已有的 softmax attention + KV cache"上做文章，RetNet 直接取消了这条链路。
- YOCO（§r1408 前后 CI 已落地）的 gated retention 是"共享 KV + 自解码器"架构里的一层，与 RetNet 的 retention 机制同名同族但**位不同**：YOCO 仍保留 decoder-decoder 的交叉注意力复用 KV；RetNet 是全架构替换、推理时根本没有 KV cache。两者不可混为一条。
- 与 Mamba/SSM（CI 已落地）分工：Mamba 是状态空间模型、靠选择性扫描（S6）与输入依赖的动态转移；RetNet 的 γ 是固定衰减、靠多尺度 + 门控，二者都是"线性推理 + 并行训练"路线但机制不同，不能互相引用为同一方法。

判据：遇到"降低长上下文推理成本"需求，先分清是"在现有 attention 上优化 KV"（量化/驱逐/共享/缓存）还是"换序列建模架构"（RetNet/Mamba）——两者成本结构、改动范围、是否重训完全不同。

## 五、来源（≥2 独立域一手，均 2026-12-18 检索）
- Sun et al.《Retentive Network: A Successor to Transformer for Large Language Models》arXiv:2307.08621 原文 PDF arxiv.org/pdf/2307.08621（并行/循环/分块三式(5)(6)(7)、γ=1−2^(−5−arange)、swish 门、GroupNorm、8.4×/70%/25–50%/7×、2B 拐点）——一手。
- 微软研究院官方中文发布 microsoft.com/en-us/research/articles/retnet?lang=zh-cn（不可能三角、三种表示、复数空间位置、多尺度衰减、GroupNorm 数值精度）——一手机构。
- 澎湃新闻 rss_newsDetail_23888359 / 领研网 theses/e4f0965a（逐式推导：从循环(1)→并行(4)、xPos、γ 简化为标量、†共轭转置、MSR 每头分配 γ）——独立中文技术解读。
- 网易 I9UBS5V70511DSSR / 腾讯云 cloud.tencent.com.cn/developer/article/2308978（ROI 对比、O(1) 推理无需 KV cache 技巧、7B/8k/8.4×/70%、团队：MSRA+清华、共同一作孙宇涛/董力、通讯韦福如）——独立新闻域。
- CSDN AtomGit 论文精读 gitcode.csdn.net/69b356af54b52172bc60d512（三范式数学等价、Sn=γSn−1+Kn†Vn、D 融合因果掩码+衰减、块内并行块间循环 O(N)）——独立社区域。
- Google Scholar 引文页（发表 2023/7/17、被引 1000+、aka.ms/retnet 代码）——交叉核验。

## 六、判重
`RetNet`/`Retention 网络`/`多尺度保留`/`gated retention` 在 CI SKILL 正文+refs、CI module-memory、co-learn 全库 0 命中（YOCO 节仅词面 "gated retention" 提及其为自解码器的一层、非独立方法论）；与 §r1411B ALiBi（分数侧线性偏置，属 attention 内位置注入）、§r859B YaRN（RoPE 外推插值）、§r1408 CI 前缀缓存/KV 优化族分工不复用 ⇒ 净新，四态=增（加厚 ci-context）。豆包自留地（wb-execute-discipline / wb-context-compressor）0 落地。
