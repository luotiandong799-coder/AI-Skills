# r1414B · NMF 非负矩阵分解：只加不减 → 基于部件的可解释表示（KI · 2026-12-18 实拉）

> 模块：KI 知识/语义检索｜载体技能：`research/local-semantic-search`｜轮号 r1414-B

## 独点1 · 「只许相加不许相减」的非负约束产生基于部件的表示，与 SVD/PCA 是两条路

- 目标：给定非负矩阵 V(m×n)，找 W(m×r)≥0、H(r×n)≥0 使 **V≈WH**，r<min(m,n) 即压缩。V 第 j 列 v_j ≈ Σ_k h_kj·w_k，即每列由 W 的 r 个基向量**纯加法**组合、系数为 H 的第 j 列。
- ★与 SVD/PCA 的根本差异：SVD/PCA 的基向量有正有负（可相减），产生"特征脸"式整体特征；NMF 禁止减法 ⇒ W 的列成为**可解释的"部件"**（人脸分解为眼睛/鼻子/嘴巴的基），H 是"每个样本由哪些部件、各占多少"的份额。这是 Lee&Seung 1999 Nature《Learning the parts of objects by non-negative matrix factorization》的核心洞见。判据：把 NMF 说成"带非负约束的 SVD"丢掉了 parts-based 这一层；实测 SVD 基向量约 32% 为负，拿不出部件解释。
- 适用前提：数据本身非负——词频/TF-IDF、像素强度、光谱、音频幅度谱、计数型隐式反馈。均值中心化的实数数据须平移才能用，而平移破坏解释（PCA 才能直接用中心化数据）。判据：见"数据非负 + 想要可解释的加法成分"才选 NMF，见"任意实数 + 主方差方向"选 PCA。
- 主题模型落点：在文档-词 TF-IDF 矩阵上做 NMF，W 的列 = 词上的分布（主题），H = 文档-主题份额，是 LDA 的确定性、更简单替代（无生成故事，量是重构系数不是概率）。

## 独点2 · 两种损失 + 乘法更新：非负性自动保持，MM 算法保证单调不增

- **Frobenius 平方损失** `‖V−WH‖_F²`（高斯噪声/数值数据）：
  `H_kj ← H_kj·(WᵀV)_kj/(WᵀWH)_kj`；`W_ik ← W_ik·(VHᵀ)_ik/(WHHᵀ)_ik`
- **KL/散度损失** `D(V‖WH)=Σ(V_ij log(V_ij/(WH)_ij) − V_ij + (WH)_ij)`（泊松噪声/词频计数，归一化时退化为 KL）：
  `H_kj ← H_kj·[Σ_i W_ik V_ij/(WH)_ij]/Σ_i W_ik`；`W_ik ← W_ik·[Σ_j H_kj V_ij/(WH)_ij]/Σ_j H_kj`
- **β-散度统一族**（Févotte-Idier 2011）：β=2 Euclid、β=1 KL、β=0 Itakura-Saito（音频谱分解常用）。
- **为什么乘法更新合法**：Lee&Seung 2001 NIPS 证明目标在更新下单调不增；本质是 majorize-minimize（MM）——构造辅助 G(W,Wᵗ)≥F(W) 且 G(Wᵗ,Wᵗ)=F(Wᵗ)，最小化 G 得闭式解恰为上式；不是启发式。目标对 (W,H) 非凸但**双凸**（固定 W 时对 H 凸、反之），故只到局部极小、对初始化敏感 ⇒ 多次随机重启或 NNDSVD/SVD 播种（取 top-K 奇异三元组）稳定结果。
- 判据：写 NMF 只给"梯度下降"不算完整——步长构造成乘法形式才自动保非负且无需调参；但要报两个缺陷：收敛慢（一阶）、**零锁死**（元素一旦为 0 乘法无法救回，故初始化须严格正）；工程上有 HALS/投影梯度 ALS/准牛顿等更快变体。实现常给分母加 ε=1e-9~1e-16 稳定数值。

## 独点3 · 可识别性与稀疏性：NMF 解不唯一，稀疏约束才把它钉住

- **不唯一性**：任意可逆 A 使 (WA, A⁻¹H)≥0 时给出等价分解；即使精确 X=WH 也不唯一（与 SVD 的正交唯一性对照）。⇒ 无额外约束时"主题是什么"没有唯一答案。
- **稀疏 NMF** 对 W 或 H 加 ℓ1 惩罚固定解、增强可解释性（文本主题希望每词主要属一个主题 → W 列稀疏）；可识别性另有 separability 假设（Donoho-Stodden 2003 / Arora-Ge-Kannan-Moitra 2012：W 含正定对角子矩阵 ⇒ 每个 H 行作为 X 的行出现，解唯一）——这是理论保证，非默认成立。
- **与 pLSA/LDA 的谱系**：pLSA（Hofmann 1999）是概率版 LSI，其任一（局部）极大似然解都是 KL 散度 NMF 的一个解（Gaussier-Gaussier 2005）；LDA 在 pLSA 上加 Dirichlet 先验。⇒ LSA(SVD) → pLSA → LDA 与 NMF(KL) 是"全局线性代数 vs 概率生成"两支，NMF 无生成故事、不能给文档先验，但优化确定性、可解释加法性更强。与 r1385B（LSA=SVD 解一词多义无解 / LDA 三层贝叶斯 Dirichlet）分工不复用。判据：报"NMF 是 LDA 替代"须同时说清"无概率语义 + 解不唯一 + 靠稀疏/NNDSVD 稳定"三个边界。

## 来源（≥2 独立域一手，均 2026-12-18 检索）
- Lee&Seung《Learning the parts of objects by non-negative matrix factorization》Nature 401(1999) DOI:10.1038/44565 与《Algorithms for non-negative matrix factorization》NIPS 2001 —— 原始论文（TU Dortmund 课件 dm.cs.tu-dortmund.de/mlbits/matrix-factorization-non-negative 逐条给出两式更新与 pLSA=NMF(KL) 谱系；MetricGate metricgate.com/docs/zh-tw/nmf-multiplicative-lee-seung 复述）。
- Columbia 大学 COMS 4772《Non-negative matrix factorization》讲义 cs.columbia.edu/~djhsu/coms4772-f16/lectures/nmf.md.handout.pdf —— MM 分解 f=f₊−f₋、乘法更新通式、NP-hard（Vavasis 2007）、separability 可识别性（一手讲义）。
- 百度智能云 cloud.baidu.com/article/5660366《非负矩阵分解：原理/实现与应用全解析》 —— 欧氏/KL 两损失公式、乘法更新、SVD 初始化、局部最优（独立中文技术域）。
- Alex_McAvoy 数学笔记 alex-mcavoy.github.io/mathematics/matrix-theory/ff0d1a1.html —— V≈WH 分解、两损失、乘法更新推导（独立个人技术域）。
- 周舒畅《第13章 NMF 与非负约束分解》zsc.github.io/opt_vision_tutorial/html/chapter13.html —— β-散度统一族、泊松噪声假设、HALS/Rank-1、零锁死（独立中文教程域）。
- R 包 NMF 官方 nmf.r-forge.r-project.org（euclidean/KL/brunet 更新、eps 稳定化、每 10 次推离零）——一手实现文档。
- GitHub CJX0712/nmf-forge（SVD 基向量 32.4% 为负实测、MM 单调性、KKT 投影梯度最优性测度）——独立实现域。

## 判重
`NMF`/`非负矩阵分解`/`Non-negative Matrix Factorization`/`乘法更新` 在 KI SKILL 正文+refs、KI module-memory、co-learn 全库 0 命中（`DSH` 提及 NMF 属其他语境词面、非主题模型专节）。与 r1385B（LSA=SVD / LDA=Dirichlet 生成主题）明确分工：NMF 非负加法、parts-based、确定性、解不唯一。四态=增（加厚 local-semantic-search）。豆包自留地 0 落地。
