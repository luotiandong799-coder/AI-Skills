# r1490B · Hedge / 加权多数（MWU）：在线专家建议的次线性遗憾机制

> AI · 2026-12-20 实拉。来源：USC Haipeng Luo《CSCI699 Lecture 2: Hedge》(PDF) / Columbia IEOR6614《Prediction with Expert Advice: MW》(PDF) / algorithm.tamnd《Expert problem》/ Microsoft Research《No-Regret and Incentive-Compatible Online Learning》(arXiv 2002.08837)。均 2026-12-20 逐字。

## 问题设定
- Expert problem（Freund & Schapire 1997；推广 Littlestone & Warmuth 1994）：每轮 t 从 N 个专家中选概率分布 p_t 决策、事后观察全部专家的损失向量 ℓ_t∈[0,1]^N；regret R_T=Σ⟨p_t,ℓ_t⟩−min_p Σ⟨p,ℓ⟩（对照事后最优专家）。这是"full information"反馈，与 bandit 只观测被选臂损失（partial feedback）正交。
- 与 AI 既有条目分工：§r717A 探索利用门/§r887B 多臂老虎机（DI）管部分反馈下最小 regret；§r780A 贝叶斯优化管昂贵评估选点；§r776A Hyperband 管固定预算分配；本条管**每轮能看到所有专家损失时如何把权重压到表现好者且给出可证明 regret 上界**。

## 三独点
1. **softmax 替 max = Hedge**：FTL（follow the leader）把全部权重压到当前最优专家，对抗设定下失败；把 max 换 softmax 即得 Hedge：p_t(i)∝exp(−η L_{t−1}(i))，L_t=L_{t−1}+ℓ_t。USC 定理：R_T ≤ ln N/η + η Σ_t Σ_i p_t(i)ℓ_t²(i) ≤ ln N/η + η T，取 η=√(ln N/T) 得 O(√(T ln N))。势函数 Φ_t=(1/η)ln Σ_i exp(−η L_t(i)) 给中间界(1)。
2. **MWU 与加权多数两条线**：Columbia randomized weighted majority——专家 i 每犯错权重乘 (1−ε)，E[M] ≤ (1+ε)m_i + O(log₂N)/ε；deterministic Hedge 权重 w_i^{t+1}=w_i^t e^{−εℓ_i^t}、Σ_t L^t ≤ Σ_t ℓ_i^t + εT + ln N/ε，推论 T≥4lnN/ε² 时平均 regret ≤ ε。Microsoft 明确区分：Hedge 用 w←w·exp(−ηℓ)、MWU 用 w←w·(1−ηℓ)，两者都达 O(√(T ln K))；exp-concave 损失（如二次）Hedge 可到 O(ln K)（Kivinen & Warmuth）；partial information 下换 EXP3 得 O(√(TK ln K))。
3. **FTL 族与几何依赖**：algorithm.tamnd 对照谱系——halving（有完美专家时 ≤⌊log₂n⌋ 次错）、weighted majority（β=1/2 时 ≤2.41(m*+log₂n) 错）、Hedge（期望 regret ≤ln n/η+ηT/8，最优 η 下 √(T ln n/2)）、FTL（最坏线性 regret）、Follow-the-Perturbed-Leader（Kalai & Vempala 2005 加噪声得 O(√(nT)) 或 O(√(T ln n))）、simplex 上在线梯度下降 O(√T) 但因子 √n 替代 √ln n。本篇即 online convex optimization 在 simplex 上线性损失的特例。不知 horizon 时用 doubling trick 或 η_t 随 t 递减。

## 落地与边界
- 报"用了 Hedge/MWU"写四件：学习率 η（或 ε）与设定方式 / full vs partial feedback（后者换 EXP3）/ 对照基线（事后最优专家 vs 静态分布）/ regret 界与 horizon 已知否。
- 边界：损失需有界；对抗 vs 随机设定不同（oblivious 提前定全序列、adaptive 看历史再选）；未知 T 需 doubling trick；无跨专家相关信息共享。
- 判重五重锁：AI 正文/refs（70 篇）/module-memory/co-learn 无 Hedge/MWU/expert advice 独立节（r717A 是 bandit 部分反馈异命题）；四态=增，豆包自留地 0 落地。
