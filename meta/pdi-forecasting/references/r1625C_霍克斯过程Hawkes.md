# r1625C-1 · 霍克斯过程 Hawkes Process：把过去事件的激发叠进条件强度，用分支比判稳定与预警（PDI · 2026-12-26 实拉）

> 判重五重锁：全库 `Hawkes` / `霍克斯` / `自激发` / `自激励` 0 命中；GH 自用仓 `gh search code "Hawkes process"` 0 命中；四态＝增（加厚现有 `pdi-forecasting`）；豆包自留地 0 落地。

## 来源（≥5 独立域一手，2026-12-26 实拉）

1. *Coarse-Grained Hawkes Processes*（PMC12191576，定义/多元谱半径/分箱观测）, https://pmc.ncbi.nlm.nih.gov/articles/PMC12191576/
2. *Quantifying the Endogeneity in Online Donations*（PMC8700746，210,907 项目、分支比、指数/幂律核、LM/KS 残差检验）, https://pmc.ncbi.nlm.nih.gov/articles/PMC8700746/
3. *Modeling Terror Attacks with Self-Exciting Point Processes and Forecasting the Number of Terror Events*（PMC10378437，移民/后代、平滑背景、BIC、按月/按日、预测）, https://pmc.ncbi.nlm.nih.gov/articles/PMC10378437/
4. *Assessing the contagiousness of mass shootings with nonparametric Hawkes processes*（PMC8009418，MISD 非参数、super-thinning 模型检验）, https://pmc.ncbi.nlm.nih.gov/articles/PMC8009418/
5. *Exogenous and endogenous factors affecting stock market transactions: A Hawkes process analysis of the Tokyo Stock Exchange during the COVID-19 pandemic*（PMC11023603，时变分支比 EM 算法、27 只股票）, https://pmc.ncbi.nlm.nih.gov/articles/PMC11023603/
6. 交叉快照：Wikipedia *Hawkes process*（Hawkes 1971 命名与基本形式）https://en.wikipedia.org/wiki/Hawkes_process

## 独点 1｜结构：条件强度 = 外生基线 + 历史事件的激发核卷积；分支比是「平均子代数」

- **单变量定义**：`λ(t) = μ(t) + Σ_{tᵢ<t} h(t − tᵢ)`，`μ ≥ 0` 为基线（外生）强度，`h(·) ≥ 0` 且 `h(t)=0 (t<0)` 为激发核；`λ(t)` 是 `[t, t+dt]` 内事件的条件期望发生率，严格由历史决定（自激发）。Hawkes 1971 提出，PMC12191576 用 `ϕ` 表记同一对象。
- **分支比**：`n = ∫₀^∞ h(s)ds`，即一个事件平均触发的后代事件数（PMC8700746/11023603 记 `n` 或 `η`，PMC10378437 记 `η`；PMC12191576 记 `α`）。等价地，过程是 **Poisson 聚类/分支过程**：外生「移民」以强度 `μ` 到达，每个事件按核 `h` 生成后代，后代再生成后代（移民→独立簇）。
- **三区制**：`n<1` 次临界（每个簇总事件数有限、过程有平稳分布）；`n=1` 临界；`n>1` 超临界（簇无界、强度发散）。多元情形：`λᵢ(t)=μᵢ+Σ_j Σ_{t_j<t} hᵢⱼ(t−t_j)`，`hᵢⱼ` 表第 j 个过程对第 i 个的激发；平稳条件为**分支比矩阵谱半径 < 1**（而非各元素分别 <1）。
- **常用核**：指数核 `h(t) = n·β·e^{−βt}`（n 为分支比、β 控衰减快慢，短记忆）；幂律核（长记忆，用正则参数 c 保证 `∫h` 可积），地震/众筹长尾常选它。

## 独点 2｜估计与验收：MLE + 时间重标度残差（LM 自相关 + KS 指数检验）；非参数可用 MISD/super-thinning

- **估计**：似然函数可写，标准做法 MLE；带协变量/时变参数时用 EM 展开潜分支结构。
- **时间重标度（Ogata 1988）**：对拟合的 `λ̂(t)` 算 `ξᵢ = ∫_{t₀}^{tᵢ} λ̂(t)dt`；若模型正确，`{ξᵢ}` 是单位速率 Poisson 过程 → 相邻残差 `θᵢ = ξᵢ − ξᵢ₋₁` 独立同分布于 `Exp(1)`。两条检验：**LM 检验**（1–20 阶自相关，H0 无序列相关）+ **KS 检验**（H0 为标准指数分布），两条都过才算「强度拟合住了」。
- **实证规模与幅度**（众筹 210,907 项目，2015-10→2020-06，取每日 >100 笔的 508,812 个窗口）：三种 Hawkes（指数核/幂律核/更新 Hawkes）在 1%、5%、10% 水平下 LM 与 KS 通过率均 >91%，5% 水平双过 >90%；幂律核通过率最高、平均 BIC 最低。估得分支比波动在 **0.7–0.9**，即约 **70–90%** 的捐赠是内生激发；**窄窗口会低估 n**——把首日改为“前 24 小时”对齐窗口后 n 更高（约 90%）。
- **非参数路线**：不知道衰减形状时用 MISD（Marsan–Lengliné）EM 型迭代估每个事件由前事件触发的概率 `pᵢⱼ` 与背景概率，再用直方图/阶梯函数估 `h(·)`；检验用 **super-thinning**：按 `b/λ̂`（`b = inf λ̂`）保留事件做 thinning，再以强度 `b − λ̂`（`b = sup λ̂`）叠加模拟点做 superposition；模型正确当且仅当残差过程为齐次 Poisson，比单纯 thinning/superposition 功效更高、波动更低。

## 独点 3｜预测与预警落点：均值 `μT/(1−n)`、时变分支比 EM、聚合粒度陷阱

- **平稳期计数期望**：总事件强度均值为 `μ/(1−n)`，长度 T 的窗口期望计数 `≈ μT/(1−n)`，内生占比 `= n`、外生占比 `= 1−n`。`n` 越接近 1，同样冲击带来的总事件越多、方差越大；`n≥1` 时不能用平稳均值外推。
- **时变参数**：沿用 Wehrli & Sornette (2022) 的带分支结构 EM（`πᵢⱼ` = 事件 i 由 j 触发的概率、`πᵢᵢ` = 外生概率，`Σ_{j<i}πᵢⱼ + πᵢᵢ = 1`）可估 `μ(t)`、`η(t)`；东京证交所 2020-03 的 27 只股票、上千个点过程实证：大盘股对外部新闻响应强、交易间激发关系弱；政策公告引发交易频率显著跳升。
- **计数预测**：恐怖袭击例（576 个月；美 2,896、土 4,326、菲 6,916 起）用 KDE 平滑背景 + 自激发项；含自激发项模型 BIC 低于无自激发（`p=1` 即退化为非齐次 Poisson）基线；用「模拟 + 随机森林」预测下一年计数优于只用强度积分。**聚合粒度会改参数含义**：按日模型美国衰减期 `1/0.021≈48 天`，按月模型 `1/0.371≈2.7 个月`；p 稳定但衰减期变长，且日模型与月模型的 BIC **不可直接横比**（数据形成不同）。
- **预警口径**：监测 `n(t)` 的抬升（内生占比上升=系统进入高自激发/不稳定态），比只看事件计数更早；同一结论必须标明窗口长度，窄窗低估 n；若估计出 `n→1` 应切换到「近临界」预警（预测区间急剧变宽），不要报点预测。落地报四件：① 采样窗口与聚合单位（含同时间戳的多事件处理，可用事件次序标记/奖励项）；② 核族与正则（指数 `n,β` / 幂律 `α,c` / 非参数）；③ `n` 或 `n(t)` 估计 + 置信区间 + LM/KS（或 super-thinning）验收结果；④ 外生占比 `1−n`、区制判定与预测口径（均值或模拟分位）。与现有 PDI 技能分工：CUSUM/BOCPD 只看强度/分布突变、GARCH 管波动聚集、Poisson 回归管外生协变量，Hawkes 专管「事件自我激发」的聚集与内生占比。

## 触发词

Hawkes process、霍克斯过程、自激点过程、self-exciting point process、条件强度、conditional intensity、激发核、excitation kernel、分支比、branching ratio、次临界、subcritical、移民与后代、immigrants/offspring、时间重标度、time-rescaling、LM/KS 检验、super-thinning、MISD、ETAS、内生性、endogeneity、计数预测。
