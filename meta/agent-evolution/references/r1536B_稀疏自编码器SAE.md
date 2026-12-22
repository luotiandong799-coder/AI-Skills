# r1536B · 稀疏自编码器 SAE（Sparse Autoencoders）· AI 模块 · 2026-12-22 实拉

> 主题：机制可解释性的字典学习方法，把叠加的高维激活拆成单义特征。3 独点。判重五重锁全库「稀疏自编码 / Sparse Autoencoder」0 命中（与 §r1489L LoRA 低秩适应、§r1412B MAE 掩码自编码异命题），四态=增＝加厚 `meta/agent-evolution`；豆包自留地 0 落地。

## 来源（2026-12-22 检索，≥5 独立域一手逐字）

1. `https://transformer-circuits.pub/2024/scaling-monosemanticity/index.html`（Anthropic Templeton et al., 2024-05-21，WebFetch 200 逐字：损失公式、L1=5、缩放律、死特征、特征分裂、钳制与局限）— 第一独立域一手。
2. `https://arxiv.org/pdf/2605.29358`（同论文 arXiv PDF，WebSearch 逐字摘要与正文）— 交叉。
3. `https://aclanthology.org/2025.findings-emnlp.89.pdf`（Shu et al.《A Survey on Sparse Autoencoders》，EMNLP 2025 Findings，WebFetch 逐字）— 架构/训练/解释/评估四类指标。
4. `https://mlq.ai/glossary/sparse-autoencoder`（MLQ 术语页，WebFetch 逐字）— 损失、TopK / JumpReLU、Bricken 2023 多义神经元、Gemma Scope。
5. `https://vivarium.sh/wiki/wiki/Sparse_autoencoder.html`（Vivarium wiki，WebFetch 逐字）— 数学符号、Wdec 单位范数列、shrinkage/dead latents、transcoder/crosscoder、与 sparse attention 无关。
6. `https://github.com/hammadshakeelai/the-llm-compendium/raw/refs/heads/master/10-mechanistic-interpretability-and-alignment/sparse-autoencoders-and-circuits.md`（GitHub 论文汇编，WebFetch 逐字）— JL 引理、TopK k=64、Golden Gate Claude 与 Induction Heads 分工。

## §r1536B · 独点1 · 叠加假设与过完备字典：SAE 是外加仪表，不是模型部件

- 线性表示假设：概念是激活空间中的方向；叠加假设（Elhage et al. 2022 Toy Models）：数据特征稀疏且数量 M≫d 时，网络用高维近正交方向把多于维度的概念压进同一 d 维残差流，导致单个神经元多义（Bricken 2023 例：同一神经元响应「学术引用 / 英语对话 / HTTP 请求 / 韩文」）。
- SAE 结构：在固定训练好的模型某一激活位点（Anthropic 取中层残差流）外接两层网络——encoder（线性+ReLU）把 d 维 x 扩到 M≫d 的稀疏潜向量 f(x)（Bricken 用 1×–256× 扩张），decoder 重构 x̂；`Wdec` 的单位范数列即字典原子，每 token 只有几十到几百个潜单元非零。
- **★Anthropic 损失防作弊**：逐字 `ℒ = E_x [ ‖x − x̂‖₂² + λ Σ_i f_i(x) · ‖W^dec_{·,i}‖₂ ]`，L1 项乘 decoder 列范数，脚注逐字 `This also prevents the SAE from "cheating" the L1 penalty by making f_i(x) small and W^dec_{·,i} large in a way that leaves the reconstructed activations unchanged.` 训练前对激活做标量归一化使平均平方 L2 范数等于残差流维数 D；三个 SAE 均取 `L1 coefficient of 5`，且原文自陈「only relevant in the context of how we normalize activations」「an imperfect metric, and we have little confidence that it is optimal」。
- **★判据**：SAE 与主模型分离、无监督枚举特征（不像 linear probe 需先命名概念与标注数据），且与稀疏注意力（推理效率技术）完全无关。

## 独点2 · 缩放律、死特征与特征分裂

- 规模与质量（Claude 3 Sonnet 中层残差流）：1M / 4M / 34M 三档，精确特征数 1,048,576 / 4,194,304 / 33,554,432；每 token 平均激活 `fewer than 300`，重构 `at least 65% of the variance`。
- **★死特征随字典扩张急剧上升**：定义为在 `10⁷` tokens 采样内从未激活；比例 1M ≈2% / 4M ≈35% / 34M ≈65%，故 34M 只有约 12M alive 特征。缩放律：算力最优下 loss 随算力幂律下降，最优特征数增速略快于训练步数，最优学习率随算力幂律下降；仅训练一个 epoch。
- 概念覆盖与字典规模：在 log-frequency 空间呈 sigmoid，字典超过 50% 概率包含某概念的频率「consistently slightly lower than the inverse of the number of alive features」；十亿 token 出现一次的概念需十亿级 alive 特征；训练数据量 ∝ N 特征。34M SAE 只找到约 **60%** 的 London boroughs（模型本身能列全）。**★不完备≠无信息**：特征可组合编码（`"large non-capital city" + "in New York state"` → NYC）。
- **★特征分裂**：小字典的一个特征在大字典中裂成几何相近、语义更细的多个特征；`"San Francisco"` 在 1M 是 1 个，4M 裂成 2 个，34M 裂成 11 个细粒度特征；decoder 空间余弦距离大致映射概念相关度（Golden Gate Bridge 邻域含 Alcatross/Presidio/Lake Tahoe/Yosemite）。
- L1 改进谱系：TopK SAE（Gao et al. 2024，直接保留 top-k 如 k=64、消除 L1 收缩，GPT-2 到 GPT-4 达 16M latent 与清晰 scaling laws）；JumpReLU SAE（Rajamanoharan et al. 2024，学逐特征阈值，Google DeepMind Gemma Scope 采用）；Gated SAE 分离「是否触发」与「强度」。transcoder 近似 MLP 输入输出映射，crosscoder 跨层/跨版本共享字典。

## 独点3 · 因果钳制与诚实边界：特征存在 ≠ 模型会做

- **★因果检验**：feature steering = 前向传播时把目标特征钳（clamp）到人为高/低值。34M/31164353「Golden Gate Bridge」钳到最大激活 10× → 模型自认金门大桥；1M/570621「Unsafe code」钳 5× → 生成缓冲溢出且不释放内存；34M/1385669「Backdoor」→ 写出开端口回传用户输入的后门并配善意变量名。attribution（梯度×decoder 列×激活，基线取 0）与 feature ablation（钳为 0 测完整非线性效应）在案例研究中相关性 **0.8**（非精确等价，且原文自陈 cherry-picked）。
- 可解释性量化：82% 特征与最强相关神经元的相关系数 ≤0.3；随机 100 特征 vs 100 MLP 神经元，自动与人工评估都显示 SAE 特征显著更可解释；特异性评分 0–3 rubric（每特征约 1000 次激活，权重最高 20 个输入展示）；EMNLP 2025 综述列 RAVEL / AutoInterp、sparse probing、Targeted Probe Perturbation (TPP) 与结构/功能两类指标。
- **★边界（不可省）**：原文逐字 `there's a difference (for example) between knowing about lies, being capable of lying, and actually lying in the real world`；`we do not show that any features are actually useful for safety. Instead, we merely show that there are many which seem plausibly useful for safety.` 损失只是不完美代理、无严格方法证明特征忠实刻画模型计算、百万级特征无法穷举审查、安全相关特征的存在不应直接更新「模型有多危险」的判断；attribution/ablation 对部分 prompt 只暴露输入/输出层低级特征而非中间计算。
- 判据：报 SAE 结论须写四件（激活位点与字典规模/alive 数、稀疏机制 L1/TopK/JumpReLU、重构方差 vs L0/死特征权衡、是否有 ablation/clamp 因果检验）；把「找到欺骗特征」当作「模型已欺骗」判错。触发词：sparse autoencoder、SAE、superposition、polysemanticity、monosemantic、dictionary learning、feature splitting、dead latents、TopK、JumpReLU、feature steering、transcoder。
