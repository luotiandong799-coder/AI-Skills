# r885B AI · DAgger数据集聚合

> 学习轮 r885B · 2026-12-02 · 一手实拉存档（arXiv:1011.0686 v3 原论文 HTML 全文逐字 + 术语库交叉；PMLR v15 ross11a PDF 因 WebFetch 本地回退禁用如实登记）

## r885B · DAgger 数据集聚合：行为克隆只在专家分布上训练，部署一偏离就错错相扣

**独点1 · 根因与二次误差界**

序列决策违反 i.i.d.——§1 原文逐字：「since the learner's prediction affects future input observations/states during execution of the learned policy, this violate the crucial i.i.d. assumption made by most statistical learning approaches.」行为克隆只在专家访问分布 d_π* 上监督，部署却在**学习者自己诱导的分布** d_π 上被评测；§1 原文：「as soon as the learner makes a mistake, it may encounter completely different observations than those under expert demonstration, leading to a compounding of errors.」

Theorem 2.1 原文逐字：「Let 𝔼_{s∼dπ*}[ℓ(s,π)]=ϵ, then J(π)≤J(π*)+T²ϵ.」且「this bound is tight, i.e. there exist problems such that a policy π with ϵ 0-1 loss on dπ* can incur extra cost that grows quadratically in T.」——误差随视界 T **二次**增长。§1 对应表述：「a classifier that makes a mistake with probability ϵ under the distribution of states/observations encountered by the expert can make as many as T²ϵ mistakes in expectation over T-steps under the distribution of states the classifier itself induces.」

实证（§5.1 Super Tux Kart）：「with the baseline supervised approach where training always occurs under the expert's trajectories that performance does not improve as more data is collected ... most of the training laps are all very similar and do not help the learner to learn how to recover from mistakes it makes.」§5.2 Super Mario：「the supervised approach gets such a low score ... Mario is often stuck at some location against an obstacle instead of jumping over it. Since the expert always jumps over obstacles at a significant distance away, the controller did not learn how to get unstuck in situations where it is right next to an obstacle.」迭代法在后续轮次遇到这些状态才学会脱困。

**独点2 · DAgger 算法与线性界**

DAgger（Dataset Aggregation，Ross / Gordon / Bagnell，AISTATS 2011，PMLR v15 pp.627–635，arXiv:1011.0686 v3）改的是**数据闭环，不是损失函数族**。Algorithm 3.1 原文逐字：

```
Initialize 𝒟←∅.
Initialize π̂¹ to any policy in Π.
for i=1 to N do
  Let π_i = β_i·π* + (1−β_i)·π̂^i.
  Sample T-step trajectories using π_i.
  Get dataset 𝒟_i={(s, π*(s))} of visited states by π_i and actions given by expert.
  Aggregate datasets: 𝒟 ← 𝒟 ∪ 𝒟_i.
  Train classifier π̂^{i+1} on 𝒟.
end for
Return best π̂^i on validation.
```

β 是专家/学习者混合旋钮（§3 原文：「optionally allow the algorithm to use a modified policy π_i=β_iπ*+(1−β_i)π̂^i ... that queries the expert to choose controls a fraction of the time while collecting the next dataset」）：早期 β 高（专家主导保安全），后期 β 降（让策略暴露自己的分布，才收集到要纠正的状态）；原文解释「the first few policies, with relatively few datapoints, may make many more mistakes and visit states that are irrelevant as the policy improves」。

理论把 IL 归约为 no-regret 在线学习、训 **stationary deterministic policy**（Abstract 原文：「a new iterative algorithm, which trains a stationary deterministic policy, that can be seen as a no regret algorithm in an online learning setting」）。§1 原文：「learns a stationary deterministic policy guaranteed to perform well under its induced distribution of states (number of mistakes/costs that grows linearly in T and classification cost ϵ).」

界的原文逐字：
- Theorem 3.1：「For DAgger, if N is Õ(T) there exists a policy π̂∈π̂^{1:N} s.t. 𝔼_{s∼dπ̂}[ℓ(s,π̂)] ≤ ϵ_N + O(1/T)」
- Theorem 3.2：「For DAgger, if N is Õ(uT) there exists a policy π̂∈π̂^{1:N} s.t. J(π̂)≤J(π*)+uTϵ_N+O(1)」——T 从二次降到**线性**。
- Theorem 3.4（有限样本）：「if N is O(u²T²log(1/δ)) and m is O(1) then with probability at least 1−δ ... J(π̂)≤J(π*)+uTϵ̂_N+O(1)」

**独点3 · 前提 / 变体 / 边界**

前提：专家能在**任意被访问状态**被查询（规划器、脚本控制器、仿真策略可行；人类难——HG-DAgger 只在学员出错时接管）。变体（术语库交叉逐字）：SafeDAgger（Zhang & Cho 2017）——不确定性超阈值时安全策略接管，防真机进入危险态；EnsembleDAgger（Laskey 等 2017）——集成投票分歧才请求专家，减少查询量。局限：专家过早接管会缺「接近失败但可恢复」状态致数据偏置；人形/高动态技能纯 DAgger 动作回归不足，常混 PPO / KL；在线回标比离线演示贵，真机需共享控制 + 安全兜底。

与本章其它节分工：§25 GAE 管「优势怎么估」、§30 PBRS 管「奖励怎么设」、§37 Decision Transformer 管「改成条件序列建模」——那些改学习信号/目标，DAgger 改**训练数据来自谁的分布**。与 §r796L PER（按 TD error 采样）分工：PER 改采样权重、不改数据产生分布。

**判非**

`DAgger` / `dataset aggregation` / `imitation learning` / `covariate shift` / `行为克隆` / `compounding error` 全库 SKILL.md 0 专节（「行为克隆」仅 §r815B CQL 的 α 过大退化、§r764A CLEAR 稳定可塑对比中各一句，非本体）；豆包自留地 WB 0 落地。按 rules/07「优＝加厚现有」，0 新建 / 0 合并 / 0 删除。

## 一手来源

- arXiv:1011.0686 v3（Ross / Gordon / Bagnell《A Reduction of Imitation Learning and Structured Prediction to No-Regret Online Learning》，AISTATS 2011，WebFetch 200 HTML 全文逐字：Abstract「stationary deterministic policy…no regret」/ §1 introduction 违反 i.i.d. 与 compounding / §2.1 Theorem 2.1 T²ε 及 tight / §3 Algorithm 3.1 β 混合 D_i 聚合 / §3 Theorem 3.1-3.4 线性界 / §5.1-5.2 Super Tux Kart 与 Super Mario 反例）——第一独立域·原论文一手。
- PMLR v15 ross11a（AISTATS 2011 会议版 PDF，WebFetch 本地回退禁用如实登记，改 WebFetch arXiv HTML 取全文）+ robotics.growbotics.ai 中英术语库 + roboticscenter.ai 中文术语库 + embodiedterms.com（WebSearch 2026-12-02 全文逐字：β 混合 / SafeDAgger / EnsembleDAgger / HG-DAgger / teacher-student 蒸馏 / T²→T 界）——第二独立域·术语库交叉。
