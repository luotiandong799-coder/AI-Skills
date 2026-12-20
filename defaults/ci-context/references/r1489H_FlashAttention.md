# r1489H · FlashAttention IO 感知精确注意力（CI · 2026-12-20 实拉）

> 判重五重锁：SKILL 节标题 + refs 目录（21 篇无同名）+ module-memory/CI + co-learn 全库 0 专节；四态=增（加厚现有 ci-context）。与 r1385A Longformer/BigBird（改注意力模式近似）、r1385A 分工条目所述"FlashAttention 是 IO-aware 精确实现不改计算方式不掉点"一脉——本条是该分工条目所指的独立主题落地。

## 一、问题与主张
- 标准自注意力算 `S=QK^T/√d` [N,N]、`P=softmax(S)` [N,N]、`O=PV`，S 与 P 都是 O(N²) 并写回 HBM；N=4096/FP32 时 S/P 各 64MB、合计 128MB，N=16384 时各 1GB。GPU 反复在 HBM 写 S、读回 softmax、写 P、读回乘 V，每次往返付全额 HBM 延迟（~500 cycles），是 memory-bandwidth-bound 而 FLOPs 并不大（github.com/TracyHe/AI-fundamentals/.../01_flash_attention.md；GHGmc2/llm_wiki）。
- **核心主张**：若按 GPU 内存流量而非仅算术运算设计实现，注意力可在保持精确的同时大幅提速。FlashAttention（Dao et al. 2022, arXiv:2205.14135, NeurIPS 2022）是 **IO-aware 的精确注意力**：用 tiling 减少 HBM↔SRAM 读写，IO 复杂度对一系列 SRAM 大小最优；保留稠密注意力结果、非低秩近似、仍 O(N²d) FLOPs，额外内存线性增长（arxiv.org/abs/2205.14135；alphaxiv.org/abs/2205.14135）。

## 二、四技术支柱
1. **Tiling 分块**：Q/K/V 切成装入片上 SRAM 的小块（如 64×64），对每个 Q tile 逐 K/V tile 在 SRAM 内完成 S→softmax→O 累积，S/P 从不写回 HBM（GitHub 论文笔记 raw 原文 Figure 1）。
2. **Online Softmax 在线归一化**：标准数值稳定 softmax 需两遍（先找 max 再 exp 求和），无法与分块兼容。FlashAttention 每行维护 `m`(运行最大)、`l`(运行分母)、`O`(输出累积)；新 tile 来时 `m_new=max(m,m_tile)`、`correction=exp(m−m_new)`、`l_new=correction·l + rowsum(P_tile)`、`O_new=correction·O + P_tile·V_tile`。关键不是 CUDA trick 而是**对旧输出重新缩放后再合并新 tile**（同上；cuflash 中文算法详解）。
3. **重计算 Recomputation**：反向传播不存 O(N²) 的 P，而从 Q/K/V/O/logsumexp L 实时重算；约多 33% FLOPs 但 HBM IO 大减，整体仍加速（cuflash；GHGmc2）。
4. **Kernel Fusion**：把矩阵乘、softmax、mask/dropout、后续矩阵乘融合成一个 CUDA kernel，消除反复 HBM 往返与 kernel launch 开销（alphaxiv；GHGmc2）。

## 三、实测收益与版本/边界
- 原论文：BERT-large（seq 512）端到端 wall-clock 比 MLPerf 1.1 纪录 +15%；GPT-2（seq 1K）3×；Long Range Arena（1K–4K）2.4×；GPT-2 困惑度 −0.7、长文档分类 +6.4 点；首次让 Transformer 在 Path-X（16K, 61.4%）与 Path-256（64K, 63.1%）超过随机（arxiv 摘要）。
- 显存实测（N=4096,d=64）：标准 attention 峰值 130MB vs FlashAttention 1MB，约 95% 节省；纯 Python 实现数值误差 max_diff<1e-6（与两遍 softmax 等价），但 Python 版反而更慢（341ms vs 0.1ms @ N=2048）——加速来自 CUDA/Triton kernel 的 SRAM 管理与 warp 优化（TracyHe 实测）。
- **版本谱系**：FA1（2022）tiling+online softmax→O(N) memory；FA2（2023）沿序列长与 batch 维更好并行、2× 更快；FA3（2024）Hopper 上异步执行、FP8、producer-consumer warp 特化（GHGmc2）。
- **序列长度适用**：<256 token 收益极小（开销可能超过收益）；256–2K 中等；2K–16K 显著（2–3×）；16K+ 关键（无它 O(N²) 显存使训练不可行）（GHGmc2）。
- **与 RingAttention 同源**：都靠 online softmax；FlashAttention 在单 GPU 上分块，RingAttention 跨设备分块（接 CI 既有 RingAttention 条）。
- **集成**：PyTorch `scaled_dot_product_attention` 在可用时走 FlashAttention；多数训练框架默认启用；torch.compile 形状兼容时自动选 backend（GHGmc2）。

## 来源（≥5 独立域一手逐字，均 2026-12-20 检索）
1. arXiv 原论文 https://arxiv.org/abs/2205.14135
2. alphaXiv 中文逐段解读 https://www.alphaxiv.org/abs/2205.14135
3. GitHub 论文笔记（原论文 Figure/公式逐字）https://github.com/Timing04/Awesome-LLM-Tech-Reports-Notes/raw/refs/heads/main/papers/architecture/flashattention.md
4. GHGmc2 llm_wiki（版本谱系与实测数据）https://github.com/GHGmc2/llm_wiki/blob/main/wiki/flashattention.md
5. cuflash 中文算法详解 https://github.com/holtwood-systems/cuflash/raw/refs/heads/master/docs/algorithm.md
6. AI-fundamentals NPU 实测 https://github.com/TracyHe/AI-fundamentals/raw/refs/heads/main/02_npu_programming/09_flash_attention/01_flash_attention.md
