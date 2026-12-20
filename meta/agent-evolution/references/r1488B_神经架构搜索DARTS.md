# r1488B · 神经架构搜索 NAS / DARTS：把离散架构搜索松弛成可微的双层优化

> AI 自适应 · 2026-12-20 实拉 · ≥5 独立域一手逐字 · 四态=增（加厚 agent-evolution）

## 独点1 · 三大支柱：连续松弛 + 超网络权重共享 + 双层优化

DARTS（Liu et al. 2019）把 NAS 从"离散域黑盒优化"（RL 需 2000 GPU days）改成连续可微优化。GitHub 技术笔记逐字：`Instead of searching over a discrete set of candidate architectures, we relax the search space to be continuous, so that the architecture can be optimized with respect to its validation set performance by gradient descent`。三支柱（aiknowledge.cn 逐字）：
- **连续松弛**：每条边挂一组候选操作，用 softmax 把架构参数 α 变成概率分布，`m̄_{i,j}=Σ (exp(α_o)/Σ exp(α_o'))·o(x)`，网络输出是各卷积结果的概率加权和；搜索目标变成"找一组 α 使验证集性能最好"的标准可微问题。
- **超网络 supernet**：所有候选架构塞进一个大网络共享权重，一次训练评估所有子网；分共享权重超网络与路径级超网络（DAG 节点是层、边是候选操作、架构参数控制边激活概率）。
- **双层优化**：α 与权重 w 互相依赖，交替——固定 α 训练 w（最小化训练集损失），固定 w 优化 α（最小化验证集损失）；外层变量 α 最小化验证损失、内层变量 w 最小化训练损失。

**判据**：报"用了 DARTS"必须写清 α/w 双层结构、softmax 松弛、搜索空间 cell 的 DAG 定义三件；缺一就不是 DARTS 而是别的 NAS 族。

## 独点2 · 一阶近似把 O(∇²) 降到实用，离散化后再从头训练

PMC 论文（PMC10073187）逐字：目标为最小化验证损失 L_val，其中权重由最小化训练损失 L_train 得到，构成 bilevel optimization `min_α L_val(w*(α),α) s.t. w*(α)=argmin_w L_train(w,α)`。为加速，架构梯度一阶近似：`∇_α L_val(w*(α),α) ≈ ∇_α L_val(w,α) − η·∇_w L_val(w,α)·∇_α L_train(w,α)`（用当前 w 代替最优 w*，`w' = w − η∇_w L_train` 一步前向模型）；链式法则第二项的矩阵-向量积用有限差分离散近似 `≈ [∇_α L_train(w+,α) − ∇_α L_train(w−,α)]/(2δ)`，复杂度从 O(|α||w|) 降到线性。GitHub 笔记：实现上每步同时更新 α 与 w（用上一步的值），最终离散化时每个节点保留来自不同前驱的 top-k 最强操作（强度=softmax 值）。

**效率口径**：CSDN DevPress 逐字 `可微分方法将NAS的搜索成本从数千GPU小时降低到几个GPU天，效率提升超过两个数量级`；DARTS 单卡几天 vs NASNet 数百 GPU 天。**判据**：GPU-days 是论文口径、随硬件/搜索空间变，引用必带基准名与设定，禁读成普适倍数。

## 独点3 · 两个著名毛病 + 权重共享评估谱系

aiknowledge.cn 逐字：DARTS 两毛病——**退化**（某些边收敛到只靠 Identity 或池化，结构过于简单）与**性能 gap**（连续搜索架构与离散重训后性能对不上）。CSDN：`操作坍缩`——某些操作优势被过度放大致最终架构性能不佳；超网络训练与独立子网络训练存在性能差距，搜索架构需从头重训才达最佳。

**改进谱系（分工）**：SNAS 用 Gumbel-Softmax 随机采样替代确定性松弛、把 w 与 α 放同一优化器联合优化（治 α 偏差）；ENAS 用 RNN 控制器 + 权重共享（贡献在评估侧：证明共享能把成本降 1000×，让搜索空间更大/轮数更多）；ProxylessNAS 路径二值化（每条边只留一条激活路径，降内存，可直接在 ImageNet 搜）；P-DARTS 渐进式（搜索 8 cell / 评估 20 cell 的 depth gap 用渐进加宽加深补）；PC-DARTS 通道采样（只用 1/K 通道搜，省 (K−1)/K 内存、batch 放大 K 倍，配 edge normalization 降采样不确定）；DARTS 搜索用 7 节点 cell、评估堆更多 cell（PMC10948806 证实 depth gap 是真问题）。

**判据**：权重共享是"一次训练评估所有子网"的效率来源，也是子网互相干扰、搜索-评估不匹配的根源——效率与精度是一枚硬币两面；报结果必写搜索设定与重训设定是否一致、是否用了权重共享。**与既有分工**：与 §r784A MAML（跨任务学初始化）/ §r1378K OPRO（自然语言提示优化）/ §r1485C CMA-ES（连续黑盒分布搜索）/ §r776A Hyperband（预算分配）不同——本条是**网络结构本身的自动搜索**，α 是架构参数而非超参/提示/初始化。

- 来源：GitHub NLGithubWP/tech-notebook《DARTS: DIFFERENTIABLE ARCHITECTURE SEARCH》论文笔记（ICLR2019 原论文角度/引言逐字、bilevel、top-k 离散化、2000 GPU days）· aiknowledge.cn《3.4 梯度优化搜索》灏天文库（三支柱、连续松弛/超网络/双层优化、SNAS/ENAS/ProxylessNAS 分工、退化与性能 gap）· PMC10073187（bearing fault diagnosis 论文，DARTS cell 七节点结构、连续松弛公式、bilevel 目标、一阶近似+有限差分推导逐字）· PMC10948806（渐进部分连接 NAS，DARTS 搜索 8 cell/评估 20 cell 的 depth gap 逐字）· CSDN DevPress《神经架构搜索 NAS》（可微方法降成本两数量级、权重共享 1000×、操作坍缩、ProxylessNAS 路径二值化）· PMC11202081（Zoph&Le 2016 RL-NAS、DARTS one-shot/bilevel、P-DARTS/PC-DARTS/ADARTS 改进族逐字）。均 2026-12-20 检索逐字。
- 判重五重锁：AI refs 68 篇无 NAS/DARTS 同名（r784A MAML 是元学习、r776A Hyperband 是预算分配、r1412B MAE 是掩码预训练均异命题）；SKILL 正文无独立节；module-memory AI 0；co-learn 0。四态=增，豆包自留地 0 落地。
- 触发词：神经架构搜索、NAS、DARTS、连续松弛、supernet、超网络、双层优化、bilevel、架构参数、softmax 松弛、ENAS、SNAS、ProxylessNAS、P-DARTS、操作坍缩、depth gap、GPU days。
