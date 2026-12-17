# r1408A · YOCO 跨层 KV 共享（ decoder-decoder 架构 ）

> CI 模块 · 2026-12-17 实拉 · 全文参考 · 主技能 `defaults/ci-context` SKILL.md §r1408A

## 独点1 · 只缓存一次不是压缩每份，而是架构层跨层共享

YOCO（You Only Cache Once，Sun/Dong/.../Wei，arXiv:2405.05254，2024-05-08）提出 decoder-decoder 架构：L 层里**前 L/2 层是自解码器（self-decoder）、后 L/2 层是交叉解码器（cross-decoder）**。

- 自解码器用**高效自注意力（如滑动窗口注意力 / gated retention）**编码输入，产出**一份全局 KV 缓存 K̂,V̂**。
- 交叉解码器用**全局交叉注意力（cross-attention）复用这份共享 KV**，注意力对象来自自解码器输出而非自己重算。
- 两部分都用因果掩码（causal masking），**对外整体表现得像 decoder-only Transformer**，天然适配自回归生成。
- 自解码器那部分缓存因用高效注意力、大小被界为常量，序列长时可忽略（"the cache size is bounded to a constant, which can be ignored compared to global caches when the sequence length is large"）。

**判据**：YOCO 动的是"KV 缓存在层间怎么共享"，与已学的 KV 压缩路线正交——KIVI 位宽量化(r775B)改每份 KV 的比特数 / H2O·SnapKV(r767B)改留哪些 token / MQA·GQA(r802C)改存几个 KV 头 / MLA(r816A)压成低秩 latent / vLLM 前缀缓存(r751B)改跨请求复用 / 投机解码(r807A)改每步出几个 token。YOCO 是**架构层"只算一次全局 KV、上层共享"**，这些正交手段可再叠加其上。把它归入任何一条都是 category error。

## 独点2 · prefill 可提前退出而不改变输出 —— 长上下文首字延迟的量级解

计算流的关键性质：**prefill 在进入自解码器之前就可以提前退出（early exit）而不改变最终输出**——因为交叉解码器只消费自解码器产出的全局 KV，prompt 的这份 KV 一旦生成即可缓存，无需为后续 token 重新跑完整 prefill。

原文逐字数字（务必带分母/规模，不作普适倍率）：
- 65B 模型 KV cache 内存**约降 80×**（对比 GQA + 8-bit KV 量化的 decoder-only 基线）。
- 3B 模型：32K token 总推理内存降约 2×，1M token 降 9× 以上。
- prefill 加速：1M 上下文 **71.8×**、32K 输入 **2.87×**；512K 上下文把 Transformer 的 180 秒 prefill 压到 6 秒以内。
- 扩到 1M 上下文达 near-perfect needle retrieval；多针测试可与更大 Transformer 竞争。

**判据**：报"降 80×/快 71.8×"必须挂模型规模(65B/3B)、上下文长度(32K/1M)、基线配置(GQA+8bit)三项，不可当任意规模普适倍率；与 r742B"标称窗口非能力证据"同族。

## 独点3 · gated retention 与适用边界

论文为自解码器提出 **gated retention**——在 retention（RetNet, Sun 2023）上增加**数据控制的门控机制（data-controlled gating）**。整体还含 pre-RMSNorm、SwiGLU、GQA 等标准改进，两部分块布局与 Transformer 类似（注意力与 FFN 交错）。

边界与诚实说明：
- YOCO 是**架构替换**，需要按该架构从头训练（论文 160M–13B scaling 曲线、3B 训到万亿 token 与 StableLM 相当）；不是现成 decoder-only 模型的即插即用推理技巧——**与 prompt 缓存/量化/驱逐这类免训练手段分属不同位**。
- 全局注意力能力保留（"retains global attention capability"），但全局性来自交叉解码器对单一共享 KV 的交叉注意力，不是每层各自的全注意力。
- 论文称可改善分布式长序列训练的系统设计（早退 prefill 让流水更省）。

判重：YOCO / You Only Cache Once / 跨层 KV 共享 在 SKILL 正文、module-memory 13 模块、co-learn 台账**全库 0 命中**；四态 = 增（加厚现有 ci-context，不新建）。CI 模块真空。

## 来源（≥4 独立域，2026-12-17 检索）

1. arXiv:2405.05254 官方 abs + HTML v1 全文 + PDF —— 架构定义 / K̂,V̂ 共享 / early-exit / 全部逐字数字 / gated retention。https://arxiv.org/abs/2405.05254 · https://arxiv.org/html/2405.05254v1/ · https://arxiv.org/pdf/2405.05254
2. Microsoft Research 官方《NeurIPS上新 | 提升、增强大语言模型的效率与能力》—— YOCO 与 MInference 并列的官方中文解读（线性复杂度 prefill / 量级减少 KV 内存）。https://www.microsoft.com/en-us/research/articles/new-arrival-in-research-18
3. 领研网 jobs.linkresearcher.com —— 512K 上下文 Transformer 内存 6.4× / prefill 延迟 30.3× / 吞吐 9.6× 对照数字。https://jobs.linkresearcher.com/theses/d8c028a1-6a07-4f39-987c-6d74884c4df1
