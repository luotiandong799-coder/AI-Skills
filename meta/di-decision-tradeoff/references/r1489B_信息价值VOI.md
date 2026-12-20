# r1489B · 信息价值 VOI / EVPI（DI · 2026-12-20 实拉）

> 判重五重锁：SKILL 节标题 + refs 目录（29 篇无同名）+ module-memory/DI + co-learn 全库 0 专节；四态=增（加厚现有 di-decision-tradeoff）。与 r1412A D-S 证据、r1378B 贝叶斯决策正交：本条专管"该不该先收集更多信息再决策"的量化。

## 一、核心问题与 EVPI 定义
- VOI（Value of Information）分析量化"减少决策不确定性"的预期价值：比较"用更好信息决策的期望收益"与"用当前证据决策的期望收益"，并以净货币效益 NMB 计（htacourse.com/glossary/value-of-information，引 ISPOR VOI Task Force：Fenwick et al. 2020 Report 1 / Rothery et al. 2020 Report 2）。
- **EVPI（完全信息期望值）** = E[max_d NMB(d,θ)] − max_d E[NMB(d,θ)]，即"完美信息下平均最优回报"减"当前信息下最优选项的平均回报"。θ 是不确定的一切。只有当信息可能改变你的决定、避免机会损失时它才有价值；所有可能真相都导致同一决定则 EVPI=0（bohrium.com/sciencepedia/feynman/keyword/value_of_information）。
- 计算五步（中文药物经济学指南 2020/2022 版整理）：①每轮蒙特卡洛算每个干预净收益 ②取每轮最大净收益 ③算每个方案平均预期净收益 ④人均 EVPI = 平均最大净收益 − 最大平均净收益 ⑤乘人群规模得人群 EVPI。HAL 例：A 在 7000/10000 次最优，另 3000 次 B 平均好 £2000/人 → EVPI=600£/人；乘 5000 患者=£3M（未折现）（htacourse）。

## 二、EVPI → EVPPI → EVSI → ENBS 四阶
- **EVPPI（部分完全信息期望值）**：消除某一个/组参数不确定性的价值，用来定位"研究该优先收集哪个参数"。估计问题（平方误差损失）下 EVPPI_φ = var(Y) − E_φ[var_{Y|φ}(Y)]（spiral.imperial.ac.uk 指南，Jackson et al.）。
- **EVSI（样本信息期望值）**：某个具体设计/样本量的研究价值——它减少但不清零不确定性。硬不等式：**0 ≤ EVSI ≤ EVPI**，EVPI 是任何研究价值的硬上限，成本高于 EVPI 的研究绝无价值（bohrium；htacourse）。样本问题 EVSI_Z = E_Z E_{θ|Z}[NB_{a(Z)}(θ)] − max_a E_θ[NB_a(θ)]，a(Z) 是看到研究数据 Z 后做的决策（Imperial 指南）。
- **ENBS（抽样期望净效益）** = 人群 EVSI − 研究成本。ISPOR 建议选 ENBS 最大的设计；ENBS<0 则不该做该研究，直接用当前最优干预（htacourse；中文指南）。
- **估计问题视角**：决策论下"动作"是点估计 Ŷ，平方损失 L(Ŷ,Y)=(Ŷ−Y)² 的最优决策是后验均值 E(Y)，期望损失即方差 var(Y)；EVPI 就是 var(Y)（Imperial 指南）。绝对误差损失下最优是中位数。

## 三、实例与边界
- Google/Value in Health TNBC 案例（value of information analysis，Markov 模型 20 年，€80k/QALY）：EVPI≈6.93 亿欧元；EVPPI 最高的是标志物检出比例/PPV/治疗反应率≈6.39 亿，其次健康效用 4800 万、成本 4000 万、转移概率 3000 万；四项附属研究 ENBS 峰值 6.00/4.40/5.97/4.46 亿欧元，**分别优化单项研究 ≠ 优化整体组合**（联合共享基础设施时最优样本量 3000、总 ENBS≈20.74 亿）。
- **边界**：EVPI 依赖概率模型准确性，模型偏差则估计失真；EVPI 假设完美信息可达（现实不可），可能高估；计算复杂，需大量建模与蒙特卡洛；PSA 只处理参数不确定性，不解决模型结构不确定性（中文指南小结）。
- **与敏感性分析分工**：DSA 单因素旋风图看哪个变量影响最大；PSA 多参数联合抽样（5000–10000 次）出成本效果散点图/CEAC；VOI 在 PSA 之上回答"下一步该不该研究、研究什么、多大样本"（中文指南）。
- **与 r1412A D-S / r1378B 贝叶斯决策分工**：D-S 管"冲突证据如何合成"、贝叶斯决策管"给定信念下选哪个动作"、VOI 管"要不要先买信息再选动作"。

## 来源（≥4 独立域一手逐字，均 2026-12-20 检索）
1. HTA Course VOI glossary（ISPOR Task Force 引）https://htacourse.com/glossary/value-of-information
2. Bohrium 信息价值分析（EVPI 公式与 0≤EVSI≤EVPI）https://www.bohrium.com/sciencepedia/feynman/keyword/value_of_information
3. Imperial College 指南（EVSI/ENBS/EVPPI 公式）https://spiral.imperial.ac.uk/server/api/core/bitstreams/cdbe4805-b876-4530-8dd1-7acd7c354194/content
4. Value in Health TNBC VOI 案例（微信公号译介，含 EVPI/EVPPI/ENBS 数值）
5. 中国药物经济学评价指南 2020/2022（PSA+VOI 四步，微信公号整理）
