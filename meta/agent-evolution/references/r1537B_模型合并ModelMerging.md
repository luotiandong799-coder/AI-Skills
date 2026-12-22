# r1537B · 模型合并 Model Merging：无训练成本的能力组合（AI · 2026-12-22 实拉）

> 轮次：r1537-B｜模块：AI｜落地：`meta/agent-evolution` 2.36.0 → 2.37.0
> 判重五重锁：AI SKILL 正文/refs、module-memory/AI/MEMORY.md、co-learn 台账 0 专节（co-learn「模型融合」2 处为 r267B/r382C/r458A/r501B 的异命题词面；「TIES」在 AI refs 为普通英文词）；四态 = 增（加厚现有），豆包自留地 0 落地。

## 一、问题定义与成立前提

多个同源微调检查点 `θ_1..θ_n` 均由同一基座 `θ_base` 得来，模型合并用**权重空间算术**把它们合成一个同尺寸模型，**无需训练数据、无需梯度更新、推理成本与单模型相同**（区别于预测集成需同时跑多份模型，也区别于多任务联合训练需同时访问全部数据）。

- 核心单位是**任务向量（task vector）** `τ_i = θ_i − θ_base`，只捕获微调改变量；在任务向量空间合并通常优于直接平均原始权重，因为把共享基座隔离了出来。
- 理论基础是**线性模式连通性（linear mode connectivity）**：同源微调倾向落在同一低损失盆地内，插值仍留在盆地中（Neyshabur 等 2020；Wortsman 等 2022 平均约 70 个 CLIP 微调检查点提升分布内与分布外精度）。
- 硬前提：架构、分词器、基座血统一致；不同随机初始化或跨家族（Llama 混入 Qwen）不能直接平均，需先做权重/激活排列对齐（Git Re-Basin / Optimal Transport / SAE Matching / MuDSC）。
- 能力边界：**只能重组父模型任务向量里已有的能力，不能凭空创造新能力**；缺失能力仍须微调或蒸馏。

## 二、方法谱系与公式

| 方法 | 核心公式 / 步骤 | 适用与局限 |
|---|---|---|
| **Model Soup**（Wortsman 等 ICML 2022） | `θ=Σα_i θ_i, Σα_i=1`；Uniform Soup 全平均，Greedy Soup 按验证精度排序逐个加入、仅当提升才保留 | 同基座不同超参/种子的兄弟运行；Greedy 保证不差于最佳单模型；无干扰处理，对立更新会抵消。ViT-G 90.94% ImageNet top-1，零额外推理开销 |
| **SLERP**（1985 球线性插值） | `Ω=arccos(w₀·w₁/(‖w₀‖‖w₁‖))`，`SLERP(t)=sin((1−t)Ω)/sinΩ·w₀ + sin(tΩ)/sinΩ·w₁` | 仅两个模型；沿超球面测地线保范数，避免线性插值在 t=0.5 处收缩权重 L2 范数 |
| **Task Arithmetic**（Ilharco 等 ICLR 2023, arXiv:2212.04089） | `θ_merged = θ_base + λ Σ τ_i`；`−τ` 可擦除行为，任务类比可做组合 | 未处理任务向量间干扰；λ 通常 <1 防过冲，是验证集关键超参 |
| **TIES-Merging**（Yadav 等 NeurIPS 2023, arXiv:2306.01708） | ① Trim：每个 τ 只留幅值 top-ρ；② Elect Sign：`γ_i=sgn(Σ_k τ̂_{k,i})` 按共识符号投票；③ Disjoint Merge：只平均与 γ_i 同号的坐标，再加回基座 | 针对两类干扰：小幅冗余噪声与反号抵消；确定性；ρ 阈值需调 |
| **DARE**（Yu 等 ICML 2024, arXiv:2311.03099） | `m~Bernoulli(1−p)`，`τ̃=(m⊙τ)/(1−p)`，`E[τ̃]=τ` 无偏；常与 TIES 组合成 `dare_ties` | 随机丢弃 90%–99% 增量仍近似原效果；随机性带来跨运行方差；应与符号冲突处理合用 |
| **Fisher / RegMean / AdaMerging / AlphaEdit / CAT**（优化型） | Fisher 信息矩阵或激活统计给参数加权，或显式优化合并系数 | 有可用验证/激活数据时更精细，代价更高 |
| **LoRA 合并**（LEGO / Twin Merging / LoraHub） | 组合低秩适配器而非全权重 | 与 §r1489 LoRA 正交：LoRA 是微调表示，本条是适配器的组合方式 |

## 三、实证反例与选型判据（关键诚实边界）

- **Intel《Altair-Nidhogg》(arXiv:2611.27550, 2026-11-19)** 在 156 个同源模型上的受控复核（10 条事前预测：1 成立、1 部分、7 失败、1 无法测）：四专家平均保留 52% [38,64] 增益且通用 +1.7；全向量相加仅 42% [3,63] 且通用 −9.0；TIES 保留 64% [50,76] 通用 +1.5；**联合微调保留 120% [104,162] 完胜一切合并**；DARE 未修复全向量和（−0.4）；仅换一个专家的随机种子，平均结果摆动达 8 点、全向量和达 23 点。结论：合并是省钱手段，不是优于联合训练的精度手段。
- **Amazon Science《Are we Merging the Right Models?》**：Qwen 3.5 0.8B/2B/4B × 5 域 × 5 法（Simple Avg / Task Arithmetic / TIES / DARE+TIES / Greedy Soup），最优专家训练时长**取决于合并方法**——简单平均在欠训练专家处达峰、TA/Greedy Soup 居中、稀疏化法（TIES/DARE+TIES）在过拟合专家处达峰（更高多样性受益于干预解决）；用 bias-variance-covariance 分解解释。
- **判据（报合并必写四件）**：① 同源性（同基座/架构/分词器）；② 任务向量与具体算子（soup/TA/TIES/DARE/SLERP + λ、density、weight 粒度）；③ 验证集门（至少覆盖父模型全部能力与未测能力，禁止未评估上线）；④ 与正确基线对比（联合微调 vs 预测集成，明确目标是省推理成本还是提精度）。
- **与 AI 既有条目分工**：§r1489 LoRA 管单任务低秩适配的表示，§r764A EWC 管顺序学习中的灾难性遗忘，§r1488B DARTS 管搜网络结构，§r1491B 投机解码管单请求推理加速；本条管**已存在多个同源适配模型时如何零训练组合**。升级形态：演化合并（evolutionary merging）搜索合并配方。

## 四、来源（2026-12-22 逐字实拉，≥5 独立域）

| # | 来源 | URL |
|---|---|---|
| 1 | NVIDIA 开发者博客《LLM 模型合并入门指南》（mergekit / Soup / SLERP / TA / TIES / DARE） | https://developer.nvidia.cn/blog?p=11782 |
| 2 | arXiv:2503.08998《从特定任务模型到统一系统：模型合并方法综述》中文解读（五大类分类法） | https://www.alphaxiv.org/zh/abs/2503.08998 |
| 3 | axioml.org《Model Merging》（线性模式连通性、五法对照表、mergekit） | https://axioml.org/wiki/model-merging |
| 4 | ai-infrastructure.net《Model merging》（mergekit YAML、density/weight 旋钮、选型表） | https://ai-infrastructure.net/model-merging |
| 5 | arXiv:2611.27550《Altair-Nidhogg》Intel 2026-11-19（156 模型受控检验） | https://arxiv.org/pdf/2611.27550 |
| 6 | Amazon Science PDF《Are we Merging the Right Models?》 | https://cdn.amazon.science/d6/17/93d851fc43809ae4070d9b2c9d65/scipub-approval152129-47433771-are-we-merging-the-right-models-impact-of-expert-training-duration-on-model-merging-for-llms.pdf |
| 7 | GitHub `vfcarida/Small-Language-Models-SLMs-/docs/21_Model_Merging_TIES_DARE_SLERP.md`（公式与参考实现） | https://github.com/vfcarida/Small-Language-Models-SLMs-/raw/refs/heads/main/docs/21_Model_Merging_TIES_DARE_SLERP.md |
| 8 | ozercemkelahmet.com《Model merging》（历史脉络与公式表） | https://www.ozercemkelahmet.com/tools/model-merging |
