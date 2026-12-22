# r1534B · 测试时训练 TTT：把测试样本/上下文变成一次自监督更新（AI · 2026-12-22 实拉）

> 来源（均 2026-12-22 实拉逐字，≥5 独立域一手）：ICML 2020《Test-Time Training with Self-Supervision for Generalization under Distribution Shifts》`https://icml.cc/virtual/2020/paper/6552` + arXiv:1909.13231 PDF · ICML 2025《Learning to (Learn at Test Time): RNNs with Expressive Hidden States》`https://icml.cc/virtual/2025/poster/43617` + PMLR v267 PDF (sun25h.pdf) · ICML 2026《A Decision-Theoretic View of Test-Time Training: When, How Far, and Which Directions to Adapt》`https://www.icml.cc/virtual/2026/poster/64029` · 网易/硅星人·新智元 2024-07-10 报道（arXiv:2407.04620 解读）。

## 一、第一代 TTT（分布偏移下的单样本适配）
- Sun, Wang, Liu, Miller, Efros, Hardt (ICML 2020)：训练与测试分布不同时，把**单个无标签测试样本 x 变成自监督学习问题**，在预测前用该自监督损失更新模型参数 θ(x)（依赖 x、不依赖未知标签 y）；论文实验用「把输入图像旋转 90° 的整数倍并预测角度」作辅助任务。
- 批量到达可用整批做更新；在线流可保留参数状态（额外假设：后续样本来自相同或缓慢变化的偏移）。凸模型下的充分条件：主任务与辅助任务的**梯度相关**。在图像损坏、视频帧、Recht 等未知偏移基准上显著改善，同时保持原分布性能。

## 二、第二代 TTT-Layers（隐藏状态即模型，长上下文线性复杂度）
- Sun et al. (Stanford/UCSD/UC Berkeley/Meta，ICML 2025 PMLR 267，arXiv:2407.04620 初版 2024-07-05)：自注意力长上下文二次复杂度；既有 RNN 线性但固定大小隐藏状态表达力受限。**关键想法：让隐藏状态本身成为机器学习模型 f(W)，更新规则是自监督损失上的一步梯度下降**——在测试序列上更新隐藏状态等价于在测试时训练模型 f。
- 两个实例：TTT-Linear（隐藏状态是线性模型）、TTT-MLP（两层 MLP）。125M–1.3B 规模对比强 Transformer 与 Mamba：与 Transformer 一样可随上下文 token 增加持续降低困惑度；Mamba 在 16k 后困惑度进入平台期（8k 时三者相近）。TTT-MLP 长上下文潜力更大，但**仍面临 memory I/O 挑战**。

## 三、决策论视角：何时、走多远、改哪个方向
- ICML 2026《A Decision-Theoretic View of Test-Time Training》把核机制下的 TTT 解释为**隐式贝叶斯推断**：prompt 提供证据，应据此更新先验，但只按正确幅度与方向更新。
- 三个结果：① 在格点高斯过程基准上，仅当更新在谱上匹配 prompt 信噪比、且对齐 query 相关特征方向时才降低预测误差；固定更新步数/固定子空间在分布偏移下会失效；② 用 prompt 证据自适应选择更新步数可获 **PAC-Bayes 防过拟合保证**；③ 在线性-高斯修正模型下刻画 Bayes 最优更新子空间，给出选择 Transformer block/head 的评分规则。
- **判据**：报「用了 TTT」必写四件——自监督/辅助目标是什么、更新步数与子空间如何选择、是否真的改了权重、单样本还是流式以及分布偏移假设。首要失稳源是**更新过头过拟合 prompt**与**改错子空间**。

## 四、分工与边界
- 与 `r876C` 测试时计算扩展 TTS（推理时多采样/搜索/投票，不改权重）正交：TTT 改参数/隐藏状态，TTS 只改推理预算；与 `r780A` 贝叶斯优化（expensive black-box 选点）、`r792B` 课程学习（训练期排样本）不同轴。
- 边界：辅助任务与下游任务梯度不相关时 TTT 可能无益甚至有害；在线流式持续更新有漂移与灾难性遗忘风险；TTT-Layers 的 I/O 成本未解决；PAC-Bayes 保证在核/线性-高斯设定下成立，非任意深度网络的普适保证。
- 判重五重锁：全库「测试时训练 / test-time training」0 命中（仅 `r876C` TTS 与 `r1412B` MAE 为异命题）；四态=增，豆包自留地 0 落地。

触发词：test-time training、TTT、TTT-Linear、TTT-MLP、self-supervised auxiliary task、rotation prediction、distribution shift、hidden state as model、PAC-Bayes、update subspace、query-relevant eigen-directions。
