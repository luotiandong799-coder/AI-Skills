# r1623C-1 · 动态模式分解 DMD 与精确 DMD（PDI · 2026-12-26 实拉）

> 判重五重锁：全库 `动态模式分解` / `Dynamic Mode Decomposition` / `Exact DMD` 0 命中；GH 自用仓 0 专节（外部同类见 `xinychen/transdim`、`lebedov/scikit-cuda`、`zziz/pwc`）；四态＝增（加厚现有）；豆包自留地 0 落地。

## 来源（≥2 独立域一手，2026-12-26 检索）

1. Jonathan H. Tu, Clarence W. Rowley, Dirk M. Luchtenburg, Steven L. Brunton, J. Nathan Kutz, *On Dynamic Mode Decomposition: Theory and Applications*, J. Comput. Dyn. 1(2):391–421 (2014), arXiv:1312.0041（2013-11-29），https://arxiv.org/abs/1312.0041
2. *Dynamic mode decomposition*（Exact DMD 算法、正确性定理、复杂度与陷阱），https://algorithm.tamnd.com/dynamic-mode-decomposition
3. Menglin Kong, Vincent Zhihao Zheng, Xudong Wang, Lijun Sun, *Dynamic Modes as Time Representation for Spatiotemporal Forecasting*, arXiv:2506.01212（2025），https://www.arxiv.org/pdf/2506.01212
4. Zhanhong Cheng, Martin Trépanier, Lijun Sun, *Real-time forecasting of metro origin-destination matrices with high-order weighted dynamic mode decomposition*, arXiv:2101.00466，https://www.arxiv.org/pdf/2101.00466
5. Hannah Lu & Daniel M. Tartakovsky, *Prediction Accuracy of Dynamic Mode Decomposition*, DOI 10.1137/19M1259948（UCSD PDF），http://maeresearch.ucsd.edu/tartakovsky/Papers/lu-2020-prediction.pdf
6. *A parallel and streaming Dynamic Mode Decomposition algorithm with finite precision error analysis for large data*, J. Comput. Phys., https://www.sciencedirect.com/science/article/pii/S0021999118308088

## 独点 1｜Koopman 线性化 + 精确 DMD 四步：不形成高维 A 即拿谱

Schmid & Sesterhenn (2008/2010) 对等间隔快照 `x_0,…,x_M` 拟合 `x_{k+1} ≈ A x_k`；Rowley et al. (2009) 将其接到 Koopman 算子 `K g(u) = g(N(u))`——非线性流映射 `N` 在可观测量空间上作用**线性**，故 DMD 是无穷维 Koopman 算子的有限维谱近似。Tu et al. (2014) 把 DMD 重定义为「联系两数据矩阵的最小 Frobenius 范数最小二乘算子 `A = X′X⁺` 的特征分解」，推广到非序列数据并建立与 ERA、气候科学 LIM 的等价关系。精确 DMD 四步：① 对 `X=(x_0,…,x_{M−1})` 做截断 SVD `X ≈ U_r Σ_r V_rᵀ`；② 压缩矩阵 `Ã = U_rᵀ X′ V_r Σ_r⁻¹`（`r×r`）；③ 特征分解 `Ã W = W Λ`，非零特征值即 `A` 的主特征值；④ 精确 DMD 模态 `Φ = X′ V_r Σ_r⁻¹ W`（Schmid 投影版用 `U_r W`，线性不变子空间下二者一致）。复杂度对 `q≫M`（快照维数远大于样本数）关于 `q` 线性；每个特征值给振荡频率 `arg(λ)/Δt` 与增长/衰减率 `ln|λ|/Δt`，每个模态给空间形态。

## 独点 2｜四大陷阱：秩、快照数、噪声、均值模态

- **秩选择**：`r` 过高拟合噪声生伪特征值，过低合并模态；看奇异值谱（Cheng 等广州地铁 159 站 OD 矩阵前若干奇异值解释大部分方差）。
- **快照不足**：若 `x_M` 不在先前快照张成空间内，Tu 定理 2 不适用，无噪声也会错特征值。
- **测量噪声是有变量误差（errors-in-variables）**：噪声同时进入 `X` 与 `X′`，普通最小二乘有偏，**主要偏在衰减率**；经典 DMD 假设 `X` 无噪、`X′` 有噪，故有 TDMD（total least-squares）、forward–backward DMD、noise-corrected DMD、SPDMD（稀疏主模态）与流形/压缩 DMD。DMD 本身**非后向稳定**，有限精度误差依赖快照矩阵条件数 `κ₂(X)`（如 `O(ε_m κ₂(X))`）。
- **均值与未激发模态**：常值分量表现为 `λ=1` 模态，不想要须先去均值（会改变问题定义）；只找数据激发到的模态，初始状态未激发的特征值找不到。

## 独点 3｜外推是另一回事，预测落地要换变体与验收口径

Lu & Tartakovsky (DOI 10.1137/19M1259948) 明确指出：DMD 在插值/重构上高效无迭代，作为**外推预测工具**的实证远少于插值；多个测试中 DMD 效率优于 POD，但部分实验 POD 更准，故「快速略低精度」选 DMD、「精度优先」考虑 POD，且非线性占优时**可观测量函数选择**决定 Koopman 近似质量。预测场景的实用变体：Hankel 嵌入扩有效空间维（应对 `N≪T`）＋ TDMD 无偏谱分解＋ SPDMD 选主模态生成余弦-正弦时间协变量（arXiv:2506.01212，城市交通/高速/气候长时预测）；HW-DMD 用高阶向量自回归＋遗忘因子＋在线日更处理广州地铁 159 站实时 OD 预测（arXiv:2101.00466）。报四件＝① 快照排列与 Hankel/去均值；② 秩 `r` 与奇异值截点；③ 噪声变体（Exact/TDMD/SPDMD/Streaming）；④ 滚动原点外推误差与 POD/ARIMA 基线对照；与 `r1621C-1` Lomb–Scargle（单序列非均匀采样周期检测与虚警）分工：本条管多变量时空快照的线性演化谱与外推，与 `r902C` 小波、`r900C` ARFIMA 正交。

## 触发词

Dynamic Mode Decomposition、DMD、Exact DMD、Koopman operator、mode amplitude、TDMD、SPDMD、Hankel DMD、eigensystem realization algorithm、linear inverse modeling。
