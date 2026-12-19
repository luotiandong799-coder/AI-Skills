# r1459A · Bootstrap BCa 置信区间（VI · 2026-12-19 实拉）

## 来源（≥5 独立域一手，2026-12-19）
- MetricGate《BCa 信賴區間(Efron, boot::boot.ci)》 https://metricgate.com/docs/zh-tw/bca-bias-corrected-accelerated
- HealthEconomics.wiki《Bootstrapping》（Efron & Tibshirani 三法推导与退化条件） https://healtheconomics.wiki/concept/bootstrapping
- Master Statistics《Bootstrap confidence intervals》（四法对比 / studentized 二阶精确 / BCa 标准推荐） https://master-statistics.com/bootstrap/bootstrap-confidence-intervals
- Algorithm.tamnd《BCa bootstrap interval》（算法伪码与 0<c<B 约束） https://algorithm.tamnd.com/bca-bootstrap-interval
- GitHub yuanmomoya/ml-llm-math《Bootstrap 方法》（z0/a 直觉 / B 选择 / 分层 / wild / 测试集只评一次） https://github.com/yuanmomoya/ml-llm-math/blob/master/第4章 概率与统计/4-12 Bootstrap方法.md

## 独点1 · BCa 的两个从数据估的校正
Bootstrap 置信区间有四种主流构造法，BCa（bias-corrected and accelerated，Efron 1987）在百分位法之上加两个校正量：

- **偏差校正 z0**：`z0 = Φ⁻¹( #{θ*b < θ̂} / B )`，其中 Φ⁻¹ 是标准正态分位数函数。若 bootstrap 复制中低于原估计 θ̂ 的比例偏离 1/2，说明 bootstrap 分布相对 θ̂ 有中位偏移，z0 捕捉这个偏移。
- **加速 a**：`a = Σ_i d_i³ / (6 (Σ_i d_i²)^{3/2})`，其中 `d_i = θ̂_(·) − θ̂_(i)` 是 jackknife 留一法影响值（θ̂_(i) 为去掉第 i 个观测后的估计，θ̂_(·) 为其均值）。a 捕捉影响函数的偏度，反映标准误随真实参数值变化的速率（即统计量对参数的非线性敏感度）。
- **调整后的端点水平**：`α₁ = Φ( z0 + (z0 + z_(α/2)) / (1 − a·(z0 + z_(α/2))) )`，`α₂ = Φ( z0 + (z0 + z_(1−α/2)) / (1 − a·(z0 + z_(1−α/2))) )`，BCa 区间 = `[Ĝ⁻¹(α₁), Ĝ⁻¹(α₂)]`（Ĝ 为 bootstrap 复制的经验分布函数）。
- **退化条件**：当 `z0 = 0 且 a = 0` 时，α₁=α/2、α₂=1−α/2，BCa 退化为普通百分位区间。口诀「z0 管偏斜、a 管弯曲」。

## 独点2 · 四法分工与选型
| 方法 | 构造 | 纠偏 | 纠偏斜 | 代价 / 精度 |
|---|---|---|---|---|
| percentile | 直接取 Ĝ⁻¹(α/2)、Ĝ⁻¹(1−α/2) | 否 | 否 | 最简，一阶 |
| basic（reverse percentile） | `[2θ̂−θ*_(1−α/2), 2θ̂−θ*_(α/2)]` | 位置偏 | 否 | 简单，反射构造 |
| studentized（bootstrap-t） | `t*b=(θ*b−θ̂)/SE*b`，端点 `[θ̂−t*_(1−α/2)·SÊ, θ̂−t*_(α/2)·SÊ]` | 是 | 是 | 二阶精确，但需嵌套 bootstrap B×B 或解析 SE 公式，最贵 |
| BCa | 上述 z0+a 调整分位 | 是 | 是 | 一般用途标准推荐，二阶精确，只需一层 bootstrap + jackknife |

- 样本量：估 SE 用 B≥500；做 95% CI 用 B≥1000（越大越稳，时间换精度）。
- 端点本身带 Monte Carlo 误差，B 太小会抖动 ⇒ 固定随机种子或保存抽样索引保可复现。
- Master Statistics 明列 BCa 为 "the standard recommendation for general use"；studentized 最精确但计算代价最高。

## 独点3 · 边界与审计
- **z0 失效**：要求 `0 < c < B`（c=#{θ*b<θ̂}）。若所有 bootstrap 值都大于或小于 θ̂，z0 公式无定义，BCa 不可用。
- **抽样结构**：类别不均衡用分层 bootstrap（按层内抽样保比例）；分群数据（如用户级聚合）用分群 bootstrap（按群重抽，避免拆散相关样本）；异方差线性回归用 wild bootstrap（残差乘随机因子再生成新响应，保持异方差结构）。
- **评估边界**：评估模型泛化用训练集 bootstrap + OOB 或在训练集内部做；测试集只评一次，不对测试集做训练式重抽。
- **落地用途**：对准确率/AUC/F1/损失做 CI，避免「差 0.3% 就宣称 SOTA」；对特征重要性或回归系数做 bootstrap 看排序稳定性；小样本/分离时模型可能在某些自助样本上失败（奇异矩阵、完美分离），需正则化或截断重试。
- **与 §r895A 分工**：r895A 用 bootstrap 把 apparent 性能校正到真实（Harrell/.632/.632+，校正估计）；本条用 bootstrap 构造区间量化不确定性（区间估计）。同一重抽样工具两种用途，不可互相替代。

## 判重
VI SKILL 正文 0 专节；refs 仅 r895A Bootstrap 乐观偏差（校正估计，异命题）；module-memory VI 仅 r895A；co-learn 0 → 净新，四态=增（加厚现有）。豆包自留地 0 落地。
