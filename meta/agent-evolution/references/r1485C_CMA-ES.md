# r1485C_CMA-ES

## §r1485C · CMA-ES：按排名自适应的连续黑盒优化（AI · 2026-12-20 实拉，Hansen2016tutorial+INRIA PPSN2024+Omnipedia+HumpDay ≥4 独立域一手，3 独点；全文 `references/r1485C_CMA-ES.md`）

**★独点1 · 只靠排名、仿射不变**：每代从 N(m, σ²C) 采样 λ 后代，按适应度**排名**(不用具体值)更新均值 m、全局步长 σ 与协方差 C；C=B D² Bᵀ 特征分解采样 x=m+σ·B·D·z。★只用排名⇒对搜索空间仿射变换(旋转/缩放)不变，能自动学习各向异性(病态/非可分/旋转敏感)。判据：连续超参黑盒优化先试 CMA-ES 而非网格搜索。
**★独点2 · 两条进化路径 + rank-1/rank-μ**：共轭路径 pσ 喂 CSA(连续步同向则拉长 σ、反向则缩短，达近最优线性收敛)；非各向异性路径 pc 喂 C 的 rank-1 更新(成功步方向外积)；rank-μ 混入选中步经验协方差。μ_eff=1/Σwᵢ² 是有效样本量(默认权重下 5 个父≈3.17 个等权样本)。默认 λ=4+⌊3ln n⌋、μ=⌊λ/2⌋、wᵢ∝ln((λ+1)/2)−ln i。
**★独点3 · 边界**：O(n²)/代 C 更新 + O(n³) 特征分解⇒n 到约 100 尚可，更高维用 sep-CMA-ES/VD-CMA；需若干代 λ≈4n 次评估(最少 max(20,4n))，评估 <1ms 时开销不划算。与既有 bandit/PBT 分工——那些调超参调度/种群，本条是**单个连续黑盒目标的自适配分布搜索**。判据：报结果带维度/预算/变体(IPOP/BIPOP 重启)。
- 来源：Hansen 2016《The CMA Evolution Strategy: A Tutorial》arXiv:1604.00772 + Hansen & Ostermeier 2001 · INRIA HAL PPSN2024 CMA Tutorial(CSA/步长控制) · Omnipedia CMA-ES(μ_eff 推导) · HumpDay(DEAP/cmaes 参数与适用边界)。均 2026-12-20。
- 判重五重锁：全库 `CMA-ES` 3、`协方差矩阵自适应` 0，agent-evolution 正文无专节(已有 PBT r894B/bandit r717A)；module-memory AI/co-learn 0。四态=增，豆包自留地 0 落地。触发词：CMA-ES、协方差矩阵自适应、Hansen、进化路径、CSA、rank-1、μ_eff、仿射不变、黑盒优化。
