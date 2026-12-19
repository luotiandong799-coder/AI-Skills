# r1461B · MInference：预填充阶段的三种动态稀疏注意力模式与内核感知搜索

> 轮次：r1461-B（第183批）· 模块：CI 上下文 · 落地技能：`defaults/ci-context`
> 实拉日期：2026-12-19 · 来源见文末（≥5 独立域一手）

## 一、问题定位：瓶颈在预填充的自注意力

- 注意力二次复杂度：单台 A100 上 LLaMA-3-8B 处理 300K token 提示要 6 分钟、1M token 要 30 分钟才出第一个 token（TTFT）。**自注意力计算占预填充延迟 90% 以上**，是长上下文主瓶颈。
- 已有效 Sparse 方法（Longformer/BigBird 等固定稀疏）的问题：注意力分布随输入显著变化（动态性），固定 mask 用于长上下文 LLM 要么掉精度要么要昂贵训练/微调。MInference 的前提：**动态稀疏模式若能在线低成本预测，就能只算最重要的注意力权重**。

## 二、三种普适空间模式（对所有输入成立）

MInference 分析长上下文注意力矩阵，识别出三种空间聚合模式：

1. **A-shape**：注意力集中在开头（sink/首 token）与对角线附近，形成 A 字形。
2. **Vertical-Slash**：某些列（vertical，特定 key 位置对所有 query 重要）+ 某些斜线（slash，相对位置固定）上的注意力集中。
3. **Block-Sparse**：按块聚类的稀疏——只有少数 query-key 块重要。

## 三、两阶段方法：离线选模式 + 在线逼近索引 + 专用内核

- **阶段1 内核感知模式搜索（kernel-aware search，离线）**：为每个注意力头选定最优稀疏模式（A-shape / Vertical-Slash / Block-Sparse）。选模式时要考虑具体 GPU 内核的执行效率，不只是稀疏率。
- **阶段2 在线动态逼近索引（推理时）**：不预计算完整注意力矩阵，用很小一部分输入估计稀疏位置——
  - Vertical-Slash 头：只用最后 `last_q` 个 query 与全部 key 算部分注意力，估计全局 vertical 线与 slash 线的重要索引。
  - Block-Sparse 头：对 query 与 key 按 64 一块做 mean pooling，利用 pooling 与 MatMul 可交换的性质算块级注意力权重，定出最重要的块，得到块级稀疏 mask（mean pooling 可交换是关键，否则估算贵）。
- **阶段3 三个专用 GPU 内核**：基于动态稀疏编译器 PIT、Triton 与 FlashAttention，为三种模式各写一个高效内核执行动态稀疏注意力。

## 四、效果与边界（报数带分母）

- 减少注意力计算 **95% FLOPs**；在单 A100 上对 1M 上下文把预填充从 30 分钟压到 3 分钟（**最高 10×**），保持或略升准确率；无需改预训练设置或微调，可直接用于现有 LLM。
- 覆盖模型 LLaMA-3-8B-1M、GLM-4-9B-1M、Yi-9B-200K、Phi-3-128K、Qwen2-128K；基准 InfiniteBench（平均 214K）、RULER、PG-19、Needle In A Haystack。KV 检索等复杂任务上基线准确率 <1.2% 时 MInference 保住动态 KV 对检索能力；大海捞针在百万级窗口完全准确。
- **★边界**：MInference **只加速预填充（prefill）**，不加速解码（decode）——与 H2O/SnapKV（只解码稀疏）互补而非替代；与 NSA（原生可训练、预填充+解码分层稀疏）路线不同（MInference 免训练、离线选模式、在线逼近索引）。免训练是它的核心卖点，代价是模式选择依赖离线搜索且以内核高效性为准。

## 五、迁移判据

- 长上下文质量下降先分清是**预填充**（首 token 慢、TTFT 高）还是**解码**（每步慢、KV 带宽）问题，再选工具：预填充类用 MInference 族，解码类用 KIVI/H2O/SnapKV 族，跨请求复用用前缀缓存族——不可混用口径。
- "稀疏注意力"要写清是哪一阶段、是否免训练、稀疏模式是固定还是随输入动态生成、内核是否为此优化——只写"用了稀疏注意力"不构成方案说明。
- 报加速比带模型、上下文长度、硬件、基线、阶段五件（10× 是 A100 上 1M 上下文的 30→3 分钟，不是任意场景普适倍率）。

## 六、判重与来源

- 判重：CI SKILL 正文 MInference 0，`r1382A NSA` / `r1408A YOCO` refs 仅"MInference 只预填充"词面提及，`knowledge-base.md` 仅"未采纳其内核细节"登记 ⇒ 无独立小节，净新，四态=增。
- 来源：
  - arXiv:2407.02490 原论文 HTML/PDF（MInference 1.0，微软+萨里大学）— 三种模式定义、kernel-aware 搜索、在线逼近索引（last_q/64-block mean pooling）、三内核 PIT/Triton/FlashAttention、95% FLOPs、A100 30→3 分钟 10×、基准与模型清单。
  - 网易《单卡A100实现百万token推理》— 中文一手转述（图/三种模式/算法1-3/10×）。
  - 腾讯云开发者《MInference:通过动态稀疏Attention加速长文本推理》— 原论文主页 hqjiang.com/minference.html、github.com/microsoft/MInference、vertical-slash 用 PIT+Triton 内核、block-sparse 均值池可交换性。
  - 大数跨境《单卡A100...》— InfiniteBench KV 检索 <1.2% 基线对比、有效窗口扩至 32K、大海捞针百万级完全准确。
  - Hugging Face `iofu728` 帖（2024-07-05）— 官方项目页/代码/论文号交叉。
