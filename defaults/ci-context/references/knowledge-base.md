# ci-context 细则下沉（SKILL.md 正文预算内留索引行，原文在本文件）

> **[kb-split-v2] 2026-12-26 两层索引改造**：原有 106 节 / 357323 B 正文已**逐字外置**到 `kb/` 下 7 个分片（单片 ≤60000 B，节不被切断），本文件只保留原始说明 + 分片索引。查法：先在本表定位片号 → `Grep` 该片 → 读 1 节。原文字未改、只换路径。

## 分片索引

| 片 | 文件 | 节数 | 字节 | 首节 | 末节 |
|---:|---|---:|---:|---|---|
| 1 | `kb/001.md` | 11 | 56,959 | §r001 · 十、前缀缓存是块级链式哈希 + 有序驱逐 + 隔离维度（CI · r751B | 九、上下文工程是「每次请求重新装配的 payload」：分层定位、逐级留痕、检索评估先于答案 |
| 2 | `kb/002.md` | 6 | 54,525 | 十、前缀缓存是块级链式哈希 + 有序驱逐 + 隔离维度（CI · r751B 2026-11 | r771B · RoPE 外推家族：位置插值与频率分配决定「训短用长」能否成立（来源：Zho |
| 3 | `kb/003.md` | 14 | 59,083 | r775B · KV 缓存低比特量化（KIVI）：key 逐通道、value 逐 token | r859B · YaRN：NTK 分段插值 + 温度缩放，扩窗口同时保住短文本能力 |
| 4 | `kb/004.md` | 18 | 54,469 | r872C · Lost in the Middle：窗口够长≠用得好，关键信息放两端、别埋 | r1140A · 裁剪发生在装配层：滑动窗口只改模型可见视图，最近 N 轮与之后 item  |
| 5 | `kb/005.md` | 24 | 59,132 | r1183C-2 · 会话裁剪的分层合同：Anthropic 走服务端清旧工具结果，其他路由 | r1527A-2 · 用量报表的会计口径：provider 端点直读不估算、超时即 part |
| 6 | `kb/006.md` | 23 | 57,346 | r1527B-2 · 上下文上限是"压缩预算"不是发送上限：有效值取 min(模型窗, 会话 | r1548C-3 · doctor 是"会改东西"的自检：先只读 lint，再谈修复；它的迁 |
| 7 | `kb/007.md` | 10 | 16,119 | r1548C-2 · 重启后"续跑"是一次盲续：只发一条"查现状再继续"的消息，不重放步骤， | r1594B-3 · 嵌套 AGENTS.md 字符数单列；/context 标出确认的 o |

## §r1408A · YOCO 跨层 KV 共享：只缓存一次是架构替换不是压缩每份（来源：arXiv:2405.05254 官方 abs+HTML v1+PDF 全文 + Microsoft Research 官方中文解读 + 领研网，2026-12-17 r1408A 实拉；全文 `references/r1408A_YOCO跨层KV共享.md`）
- **独点1 · 架构层共享 vs 压缩层改每份**：YOCO(decoder-decoder)前 L/2 层自解码器用高效自注意力(滑窗/gated retention)编码出**一份全局 KV K̂,V̂**，后 L/2 层交叉解码器用**全局交叉注意力复用这份共享 KV**；两部分皆因果掩码，对外表现如 decoder-only。自解码器缓存因高效注意力被界为常量可忽略。判据：YOCO 动的是"KV 在层间怎么共享"，与 KIVI 位宽/H2O-SnapKV token 去留/MQA-GQA 头数/MLA 低秩 latent/vLLM 前缀跨请求复用/投机解码每步出几 token **正交可叠加**，归入任何一条都是 category error。
- **独点2 · prefill 可早退且保全局注意力**：计算流允许 prefill 在进入自解码器前 early exit 而不改最终输出（交叉解码器只消费全局 KV，prompt 这份 KV 生成后无需重跑完整 prefill）。逐字数字必带分母：65B KV cache 约降 **80×**（基线 GQA+8bit KV）、3B 在 32K 总推理内存降 2×/1M 降 9×、prefill 1M **71.8×** / 32K 2.87×（512K 从 180s→<6s）、1M near-perfect needle。报倍率挂模型规模+上下文长度+基线配置三项，与 r742B 标称窗口非能力证据同族。
- **独点3 · gated retention 是需从头训练的架构位**：自解码器用 gated retention(retention+数据控制门控)，含 pre-RMSNorm/SwiGLU/GQA；160M–13B scaling 曲线与 3B 万亿 token 训至与 StableLM 相当 ⇒ **架构替换需按 YOCO 从头训练，非现成 decoder-only 的免训练推理技巧**，与 prompt 缓存/量化/驱逐分属不同位。判重：YOCO/跨层 KV 共享全库 0 命中，四态=增。

## §r1411B · ALiBi 线性偏置：不写位置向量，直接给注意力分数加距离惩罚（CI · 2026-12-18 实拉；全文 `references/r1411B_ALiBi线性偏置.md`）
- **独点1 · 位置信息加在"分数"上而非"词向量"上，且偏置不参与训练**：ALiBi（Press/Smith/Lewis《Train Short, Test Long》ICLR 2022, arXiv:2108.12409）完全不加位置嵌入，只在 softmax 前的 q·k 分数上减一个与距离成正比的固定惩罚 `score(q_m,k_n)=q_m^T k_n/√d_h − r·(m−n)`（因果，n≤m）；★偏置**不乘 1/√d_h**、是一组预设斜率不学习。判据：与 RoPE（r859B，把位置写进每层 q/k 的旋转矩阵）是两条路——ALiBi 在注意力消耗位置的地方直接注入，RoPE 改的是向量本身；双向任务偏置改为 −r·|i−j|。
- **独点2 · 斜率按几何级数分档 = 每头一个指数衰减软窗，窗宽与序列长度无关**：头数 h 为 2 的幂时斜率 `r=2^(−8i/h)`（i=1..h），8 头为 1/2,1/4,…,1/256；把线性惩罚换成 softmax 乘子 `e^(−r·(m−n))`，取乘子降到 1% 为有效窗，窗宽≈ln100/r，8 头依次 9/18/37/74/147/295/589/1179 token，相邻头差一倍。★正因为窗宽与序列长度无关、距离从未见过的长度上惩罚仍良定义，困惑度才不随长度崩溃——这是"训练短、测试长"外推的机制；1.3B 模型在 1024 训练可外推到 2048、与 2048 训练的 sinusoidal 同困惑度，且训练快 11%/省内存 11%（BLOOM/MPT/Replit Code 采用）。判据：外推性来自"只依赖相对距离 + 无学习参数"，不是靠扩展位置表或插值。
- **独点3 · 外推是"困惑度不崩"不是"真能用满长上下文"，且远距检索是它的死穴**：论文自己的反例——滑窗式评测下长度变长 ppl 并不显著提升，一旦推理超过训练长度，实际仍只能用约训练长度的背景（Early Token Curse 只被缓解不被消除）；★线性惩罚是对近处的强归纳偏置，远处 key 被压到万分之一以下，长程检索（从开头取一个 key）反而更难，主流最终停在 RoPE+缩放（YaRN r859B）。与 T5 bias（对数分桶可学习标量、慢）、NoPE（因果掩码自带位置）、分层混合（局部层带位置/全局层少带）分工。判据：报"ALiBi 支持长上下文"须区分"ppl 不外爆"与"真的能检索远距"，二者不等价。

- 来源：Press/Smith/Lewis《Train Short, Test Long》arXiv:2108.12409 摘要与被引页（Google Scholar，1.3B/1024→2048/11% 快与省/ICLR 2022）· yeasy/llm_internals《4.4 ALiBi 与其他相对位置方案》（公式/2^(−8i/h)/8 头窗宽 9–1179/T5-NoPE-分层混合对照）· algorithm.tamnd.com《Attention with linear biases》（偏置不乘 1/√d_k/伪码/几何级数斜率）· marovi.ai《ALiBi Positional Bias》（双向对称偏置/BLOOM/MPT/Replit 采用/长程检索被抑制）· AI Understanding《ALiBi 位置偏差》（MPT-7B-StoryWriter 84k token/远距压制）· 大数据文摘中文解读（WikiText-103 曲线/Early Token Curse/滑窗反例）。均 2026-12-18 检索。
- 判重：`ALiBi` 在 CI 正文 0（`knowledge-base.md` 命中是 attention sink 节的 "ALiBi contiguous bias" 词面、非独立方法论）；`线性偏置`/`Train Short Test Long` 全库 0 专节；与 §r859B YaRN（RoPE 插值路线）、§r872C LostInTheMiddle（位置偏差现象）分工不复用 ⇒ 净新，四态=增。豆包自留地 0 落地。

## §r1414A · RetNet 保留网络：指数衰减替代 softmax，一机制三范式（CI · 2026-12-18 实拉；全文 `references/r1414A_RetNet保留网络.md`）
- **独点1 · 三范式同源等价，按场景切而非三个模块**：RetNet（arXiv:2307.08621，微软亚研院+清华）用多尺度保留（retention）替代自注意力——把 softmax 换成距离指数衰减 `D_nm=γ^(n−m)·1[m≥n]`，位置进复数空间（xPos）。并行式 `Retention(X)=(QKᵀ⊙D)V` 吃满 GPU 训练；循环式 `S_n=γS_{n−1}+K_nᵀV_n`、`Retention(X_n)=Q_nS_n` 每步更新固定状态、**O(1) 推理且无 KV cache**；分块循环式块内并行、块间传状态、长序列 O(N)。三者数学等价、性能一致，只是算法形态。判据：7B/8k 解码 8.4×、内存省 70% 必须挂"模型规模+序列长度+基线配置"三栏，把 retention 说成 attention 小技巧是 category error。
- **独点2 · 多尺度 γ + 逐头 GroupNorm 是工程可用关键**：h=d_model/d 个头各配固定 γ（γ=1−2^(−5−arange(0,h))），不同 γ = 不同记忆时间窗；加 swish 门补非线性（retention 本体线性）；★每头单独 GroupNorm（SubLN）因多尺度致方差不同，统一归一化破坏精度，借其尺度不变性抬数值精度。判据：只说"衰减替 softmax"不提多尺度与逐头归一化 = 数值不稳残缺方案。
- **独点3 · 架构位而非免训练技巧，与 KV 优化族正交**：须从头按该架构训练（160M–13B scaling、3B 万亿 token 训至 StableLM 相当），非现成 decoder-only 的推理插拔；与 prompt 缓存/KIVI 量化/H2O-SnapKV 驱逐/MQA-GQA/MLA/投机解码/PD 分离正交（后者都作用在 softmax attention+KV cache 链路上，RetNet 取消该链路）。与 YOCO 的 gated retention 同名同族但位不同（YOCO 仍 decoder-decoder 复用 KV，RetNet 全替换、推理无 KV cache），不可混一条。判重：RetNet/retention/多尺度保留全库 0 专节，四态=增。
- 来源：arXiv:2307.08621 原论文 PDF（三范式公式/γ/分块 ζ·ξ/8.4×/70%）· 微软研究院官方 microsoft.com/en-us/research/articles/retnet（不可能三角/多尺度/GroupNorm）· 澎湃新闻+领研网+网易+CSDN 论文精读（循环 Sn=γS_{n−1}+Kn†Vn/并行 (QK⊤⊙D)V/块内块间）。均 2026-12-18 检索。

## r1446A-1 · 长文档重排分两层：文档内先"列表式"选证据块，文档间再拿证据互比；请求数降 97.4%（来源：arXiv 2612.29110《J2List: Two-Level Listwise Scoring with JEV for Long-Document Reranking》，2026-12-17 提交，TREC DL19/DL23，2026-12-19 r1446A 实拉；逐串判重 `listwise` 8 处均旧文泛称、`document reranking` 0 · `2612.29110` 0）
- **★别逐块独立打分**：内层把同一文档的块**联合**列表式打分，按期望相关（ER）挑出原始证据块；外层仍用同一决策模型比较文档，但**比较依据是各自选出的证据，内层分数不外传**——块级噪声不会污染文档级判断。
- **数**：DL19/DL23 nDCG@10 = 0.759 / 0.481；相比逐块独立打分，请求数 **−97.4%**、输入 token **−57.3%**，效果不降反升。消融显示**外层列表式比较**贡献大于内层选择；证据选择用期望相关（ER）优于"取最可能档位（MLG）"。
- **判据**：现有 RAG 若"每个块打一个分再加总"，改成"文档内联合选证据 → 文档间比证据"；只有单文档、块数很少时才保留逐块打分。
- **提升层**：工具（重排器结构）/ 工作流（RAG 检索链）。触发词：two-level rerank、listwise、evidence selection、ER、MLG。

## §r1454A · 信息瓶颈 Information Bottleneck：压缩输入与保留目标信息的理论标尺（CI · 2026-12-19 实拉，≥4 独立域一手，3 独点；全文 `references/r1454A_信息瓶颈.md`）
- **★IB 是「好表示」的定义，不是某个压缩算法**：对 `(X,Y)` 求 `P(T|X)` 使 Markov 链 `Y↔X↔T`，最小化 `L_β=I(X;T)−β·I(T;Y)`；β→0 偏压缩、β→∞ 保预测。它是最小充分统计量（MSS）的信息论松弛——允许随机化映射 + α-近似充分；可视为率失真推广（失真由 X,Y 联合统计决定而非手工设定）。判据：问「压缩有没有丢该留的」= 问「T 对下游任务 Y 是否仍充分」，不是「字面是否更短」。
- **★最优信号的三条自洽方程 + 信息曲线**：`p(t|x)∝p(t)·exp(−β·D_KL[p(y|x)‖p(y|t)])` 等三式由 Blahut-Arimoto 迭代收敛求解；信息平面 `(I(X;T),I(T;Y))` 上严格凹的信息曲线分隔可达/不可达区，每点斜率 β⁻¹。高斯 IB 有解析解：T 是到 CCA 基的噪声线性投影，β 决定投影秩且维数**不连续跳变**。
- **★「压缩驱动泛化」是未证断言，别当因果用**：原主张（Shwartz-Ziv&Tishby 2017）信息平面两条阶段（拟合→压缩）；Goldfeld&Polyanskiy 综述三层反驳——① 确定性网络 MI 空洞（双 Lipschitz 激活下 `I(X;T_ℓ)=∞`，离散时是与参数无关的常数）；② 分箱代理 `H(Q_m[T_ℓ])` 强依赖任意分辨率 m；③ Saxe 反例（ReLU 无压缩相、泛化好却无压缩、过拟合却压缩）。噪声网络下「压缩」被还原为**潜表示聚类**。判据：报「压缩提升泛化」必须附同预算对照 + 可测 MI 估计法，否则是立场非证据。
- **与既有 CI 条目分工**：LLMLingua(§r763B) 是提示侧硬删、KIVI/H2O-SnapKV 是 KV 侧量化剪枝、gisting(§r779B) 是软 token 学习表征——IB 是统一理论目标，前几者是实现手段；PagedAttention/FlashAttention 管 KV 存储计算不管留哪些信息。触发词：information bottleneck、IB 曲线、信息平面、VIB、concavity、DPI、Blahut-Arimoto、高斯 IB、压缩泛化之争。
- 来源：Tishby/Pereira/Bialek 1999 原论文（physics/0004057）· Goldfeld&Polyanskiy 2020 tutorial（arXiv:2004.14941）· Alemi Deep VIB（vib.pdf）· Shwartz-Ziv&Tishby 2017（1703.00810）· 科普中国/百度百科/Edgepedia/Wikipedia。均 2026-12-19。判重五重锁全库 0 专节，四态=增，豆包自留地 0 落地。

## §r1461B · MInference：预填充阶段的三种动态稀疏注意力与内核感知搜索（CI · 2026-12-19 实拉；全文 `references/r1461B_MInference动态稀疏预填充.md`）
- **独点1 · 瓶颈定位在预填充而非解码**：注意力二次复杂度使单 A100 上 LLaMA-3-8B 处理 1M token 提示要 30 分钟才出首 token，自注意力占预填充延迟 90% 以上。固定稀疏（Longformer/BigBird）因注意力分布随输入变化而失效或需昂贵训练。判据：长上下文慢先分清是预填充（TTFT 高）还是解码（每步慢），再选工具——MInference 族管预填充、KIVI/H2O/SnapKV 族管解码、前缀缓存族管跨请求复用，不可混口径。
- **独点2 · 三种模式 + 两阶段逼近 + 专用内核**：识别三种普适空间模式 A-shape（首 token+对角线）、Vertical-Slash（竖线+斜线）、Block-Sparse（块聚类）；① 内核感知搜索离线为每个头选模式（以内核执行效率为准，不只稀疏率）；② 推理时低成本在线逼近索引——Vertical-Slash 用最后 last_q 个 query 与全部 key 估竖/斜线重要索引，Block-Sparse 对 q/k 按 64 块 mean pooling 利用其与 MatMul 可交换算块级权重；③ 三个专用 GPU 内核基于 PIT/Triton/FlashAttention 执行。减 95% 注意力 FLOPs、A100 上 1M 上下文 30→3 分钟（最高 10×）、免训练可直接用于现有 LLM。
- **★边界与报数**：只加速预填充不加速解码（与 H2O/SnapKV 互补）；与 NSA（原生可训练、预填充+解码分层稀疏）路线不同。报倍率带模型/上下文长/硬件/基线/阶段五件。判重：CI 正文 0、refs 仅"MInference 只预填充"词面提及，净新四态=增。
- 来源：arXiv:2407.02490 原论文 HTML/PDF（微软+萨里大学）+ 网易 + 腾讯云开发者 + 大数跨境 + HuggingFace iofu728，均 2026-12-19。触发词：MInference、动态稀疏、A-shape、Vertical-Slash、Block-Sparse、kernel-aware、prefill 加速、TTFT。

## §r1485B · 上下文腐烂 Context rot：窗口大小 ≠ 有效召回（CI · 2026-12-20 实拉，Chroma2025+Anthropic2025-09-29+百度百科+Ultralytics ≥4 独立域一手，3 独点；全文 `references/r1485B_上下文腐烂.md`）
**★独点1 · 全模型退化**：Chroma 2025 报告测 18 个模型(GPT-4.1/Claude Opus 4/Gemini 2.5 Pro/Qwen3)，随输入变长准确率全下降，连「重复词里找一个不同词」这种人不会错的任务也退化(约 500-750 词开始生成输入中没有的词)。NoLiMa(降低问答字面重合) 32K 下 13 模型中 11 个跌破短上下文一半，GPT-4o 99.3%→69.7%。判据：标称窗口不是等质量注意力。
**★独点2 · 干扰项与结构**：一个「像答案但不对」的段落就降准确率，四个更低；★连贯文本比打乱句子更伤(自然结构把注意力从关键句拉走)；LongMemEval 上所有模型用聚焦 ~300 token 远胜含同答案的全量 ~113K 历史。失败方式不同：Claude 倾向弃答、GPT 倾向自信地用干扰项答。判据：清理陈旧工具输出、去干扰比加窗口有效。
**★独点3 · 四种混淆 + 修法是减法**：overflow(超窗报错，可见)/lost-in-the-middle(位置 U 形，答案在中段最差)/context rot(长度本身渐变，不报错)/context poisoning(错误事实进上下文被反复用)。★修法=retrieve wide send narrow + rerank + 清陈旧输出 + 关键约束放提示两端；Anthropic 测上下文编辑在 100 轮评测降 84% token。与 §r1461B MInference 分工——那条加速预填充，本条管**送什么进窗口**。
- 来源：Chroma 2025-07《Context Rot: How Increasing Input Tokens Impacts LLM Performance》(18 模型) · Anthropic Applied AI 2025-09-29 工程指南(注意力预算/有限资源/84% token) · 百度百科「上下文腐烂」 · Ultralytics  Glossary(NoLiMa/RULER/LongMemEval)。均 2026-12-20。
- 判重五重锁：全库 `context rot` 54(泛)、`上下文腐化` 2，ci-context 正文无此节(已有 r1461B MInference 异命题)；module-memory CI/co-learn 0 专节。四态=增，豆包自留地 0 落地。触发词：上下文腐烂、context rot、lost in the middle、注意力预算、NoLiMa、干扰项、retrieve wide send narrow。

## §r1489H · FlashAttention：IO 感知精确注意力，不掉点的提速（CI · 2026-12-20 实拉，arXiv2205.14135+alphaXiv+GitHub 论文笔记+llm_wiki+cuflash+AI-fundamentals ≥5 独立域一手；全文 `references/r1489H_FlashAttention.md`）
- **★独点1·问题即 IO 瓶颈**：标准 attention 把 S/P 两个 O(N²) 矩阵写回 HBM（N=4096/FP32 各64MB合计128MB），GPU 反复往返 HBM 是 memory-bound；FA 主张按内存流量设计，保持精确、非低秩近似、仍 O(N²d) FLOPs。
- **★独点2·四支柱**：Tiling（Q/K/V 切块进 SRAM，S/P 从不回 HBM）+Online Softmax（维护 m/l/O，correction=exp(m−m_new) 重新缩放旧输出再合并新 tile）+重计算（反向不存 P 从 Q/K/V/O/L 重算，+33% FLOPs 换 IO）+Kernel Fusion（单 kernel）。
- **★独点3·收益边界**：BERT-large +15% wall-clock、GPT-2 3×、LRA 2.4×；N=4096 显存 130MB→1MB（−95%）；<256 token 收益极小、2K–16K 显著、16K+ 必需。FA1/2/3 谱系（并行/异步FP8）；与 RingAttention 同源于 online softmax。
- 判重五重锁全库0专节；四态=增。触发词：FlashAttention、IO-aware、tiling、online softmax、HBM、SRAM、kernel fusion、logsumexp。

## r1579C-2 · 压缩不能递归删证据：未引用的用户原话、引文空白、进行中的工具进度都要留（全文见 `references/knowledge-base.md` §r1579C-2，本行仅留路由）
- 要点（来源：docs.openclaw.ai `releases/2026.12.9`，12,255 词，2026-12-24 r1579C 一手实拉；逐串命中 `dropping earlier uncited user quotes or stripping significant whitespace from quoted text` / `preserves tool progress across mid-turn compaction`）：压缩会反复发生，第二次压缩会把第一次留下的细节再筛一遍——**递归删证据**。判据——**① 用户原话即使当前没被引用也是证据**，压缩后要留（或留可回溯指针），“没引用”不等于“不重要”；**② 引文里的空白/缩进是语义**（代码、表格、层级），去空白等于改内容；**③ 压缩发生在回合中途时，必须保留工具进度**（哪些已跑完、哪些待续），否则恢复后重跑或漏跑；**④ 压缩后自检三问**：原话还在吗？缩进还在吗？刚才那步算完成了吗？反例：为了压到预算，把用户三小时前那句约束删了。**提升层：模型（多轮压缩的证据守恒）／输出校验（压缩后自检清单）**。触发词：二次压缩、未引用原话、空白语义、工具进度、递归删证据。

## r1580C-4 短词会被长词挤掉：混合查询的召回与回退排序
- 见 references/knowledge-base.md §r1580C-4（短词独立召回；无整句匹配时多短词命中可高于单稀有词）。
- **r1594B-3** 嵌套 AGENTS.md 字符数单列；/context 标出确认的 override、未证实与 overridden（来源：openclaw releases 2026.12.15 §Models and Providers（PR #222417 / #219476）；逐串命中 `nested `AGENTS.md` files supplied by bootstrap hooks / list their character counts separately from the root file / leaves uncertain character counts unverified / marks the skipped file as `overridden``）→ 全文见 `references/knowledge-base.md` §r1594B-3；本行仅留路由。
