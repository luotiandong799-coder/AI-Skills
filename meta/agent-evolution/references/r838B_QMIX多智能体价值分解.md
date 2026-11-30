# r838B · QMIX 单调价值分解：集中式训练分布式执行的 IGM 一致性

> AI · 2026-11-30 实拉 · 2 独立域一手全文逐字交叉（arXiv:1803.11485 ar5iv/html 全文 + arXiv:2003.08839 摘要 / SMAC benchmark）
> 判重：全库 SKILL.md + module-memory + co-learn + references 对 `QMIX` / `VDN` / `MADDPG` / `MARL` / `多智能体` 0 机制专节（GAE 节仅一句「MAPPO 多智能体 GAE」列为未采纳异命题）；与 §r832B IQL（单智能体离线）、§r830B 分布式 RL（单智能体学回报分布）、§r834B A3C（单智能体并行）分工——那些是单 agent，本条是多 agent 协作的价值分解。

## 独点1 · 问题与核心洞察：IGM 一致性而非完全分解

论文逐字定位张力：一方面「properly capturing the effects of the agents' actions requires a centralised action-value function $Q_{tot}$ that conditions on the global state and the joint action」；另一方面「such a function is difficult to learn when there are many agents and, even if it can be learned, offers no obvious way to extract decentralised policies」。

三个基线的定位：
- IQL（independent Q-learning）：每个 agent 独立学 $Q_a$，「cannot explicitly represent interactions between the agents and may not converge, as each agent's learning is confounded by the learning and exploration of others」。
- COMA：集中 critic + actor-critic，但「requires on-policy learning, which can be sample-inefficient, and training the fully centralised critic becomes impractical when there are more than a handful of agents」。
- VDN：把 $Q_{tot}$ 写成各 $Q_a$ 的和，「severely limits the complexity of centralised action-value functions that can be represented and ignores any extra state information available during training」。

**QMIX 的核心洞察**（逐字）：「the full factorisation of VDN is not necessary to extract decentralised policies. Instead, we only need to ensure that a global $\argmax$ performed on $Q_{tot}$ yields the same result as a set of individual $\argmax$ operations performed on each $Q_a$」——这就是 IGM（Individual-Global-Max）一致性，公式 (4)：

$$\argmax_{\mathbf{u}}Q_{tot}(\bm{\tau},\mathbf{u})=\begin{pmatrix}\argmax_{u^{1}}Q_{1}(\tau^{1},u^{1})\\ \vdots\\ \argmax_{u^{n}}Q_{n}(\tau^{n},u^{n})\end{pmatrix}$$

一致性带来的两个后果（逐字）：「each agent $a$ can participate in a decentralised execution solely by choosing greedy actions with respect to its $Q_a$」；「taking the $\argmax$ of $Q_{tot}$, required by off-policy learning updates, is trivially tractable」。

## 独点2 · 结构性单调约束的实现：非负权重 + 超网络条件化 + bias 不受限

单调约束（公式 1/5，逐字）：$\frac{\partial Q_{tot}}{\partial Q_{a}}\geq 0,~\forall a\in A$。

实现三件（逐字）：
1. 「the weights (but not the biases) of the mixing network are restricted to be non-negative. This allows the mixing network to approximate any monotonic function arbitrarily closely」。
2. 「The weights of the mixing network are produced by separate hypernetworks. Each hypernetwork takes the state $s$ as input and generates the weights of one layer of the mixing network」；「Each hypernetwork consists of a single linear layer, followed by an absolute activation function, to ensure that the mixing network weights are non-negative」。
3. 「The biases are produced in the same manner but are not restricted to being non-negative. The final bias is produced by a 2 layer hypernetwork with a ReLU non-linearity」。mixing network「a single hidden layer of 32 units, utilising an ELU non-linearity」。

**为什么 state 走超网络而不是直接喂混合网络**（逐字，关键设计判据）：「$Q_{tot}$ is allowed to depend on the extra state information in non-monotonic ways. Thus, it would be overly constraining to pass some function of $s$ through the monotonic network alongside the per-agent values. Instead, the use of hypernetworks makes it possible to condition the weights of the monotonic network on $s$ in an arbitrary way」——state 对 $Q_{tot}$ 的影响允许非单调，所以只能进超网络生成权重，不能直接进被单调约束的混合网络。

## 独点3 · SMAC 实证、消融与边界

论文提出 SMAC（StarCraft Multi-Agent Challenge）作为 benchmark（arXiv:2003.08839 摘要逐字：「we propose the StarCraft Multi-Agent Challenge (SMAC) as a new benchmark for deep multi-agent reinforcement learning ... significantly outperforms existing multi-agent reinforcement learning methods」）。

主结果逐字：「QMIX is noticeably the strongest performer on all of the maps, in particular on the maps with hetergenous agent types. The largest performance gap can be seen in the 3s_5z and 1c_3s_5z maps, where VDN is unable to reach the performance of the simple heuristic」；IQL「fails to learn a policy that consistently defeats the enemy ... highly unstable due to the non-stationarity」。

two-step game（Table 6）：IQL/VDN/VDN-S/QMIX-Lin 最终测试奖励 7，QMIX 与 QMIX-NS 得 8——VDN 学到次优（第一步选 A 拿 7），QMIX 靠更强表征恢复最优（8）。heuristic 六图测试胜率：3m 76 / 5m 60 / 8m 95 / 2s_3z 82 / 3s_5z 45 / 1c_3s_5z 70。

消融三形态（逐字）：QMIX-NS=去超网络（权重取其绝对值保单调）；QMIX-Lin=去混合网络 hidden layer（VDN + state 加权和）；VDN-S=VDN 加 state-dependent term。结论逐字：「non-linear value function factorisation is not always required on a map with homogeneous agent types ... on a map with heterogeneous agent types a combination of both central state information and non-linear value function factorisation is required」；「performance of VDN-S compared to QMIX-Lin shows the necessity of allowing a non-linear mixing in order to fully leverage central state information」。

边界（逐字，必须声明）：
- 「we focus on cooperative settings」——全合作 Dec-POMDP、共享奖励，不直接覆盖竞争/混合动机。
- 「the constraint in (5) prevents QMIX from representing value functions that do not factorise in such a manner. Intuitively, any value function for which an agent's best action depends on the actions of the other agents *at the same time step* will not factorise appropriately, and hence cannot be represented perfectly by QMIX」——同时刻最优动作互相依赖的博弈 QMIX 表示不了。
- Dec-POMDP 局限（附录 A.1）：局部观测无法区分真状态时，agent 的 $Q_a$ 排序可能与 $Q_{tot}$ 不一致，单调约束就无法正确表示。
- QMIX 能比 VDN 更准地近似这类函数，但不是完美表示。

**报"用了 QMIX"写四件**：① IGM 单调约束是否成立（非负权重 + 绝对值激活）；② state 是否只走超网络生成权重（不直接进混合网络）；③ 是合作任务还是竞争/混合（后者不适用）；④ 同一步动作是否互相依赖（依赖则 QMIX 不能完美分解，换 QPLEX/权重分解类）。
与 VDN（线性可加）、COMA（on-policy 集中 critic）、IQL（单 agent 独立）、MAPPO（多 agent PPO，本轮未采纳异命题）分工。豆包自留地 `wb-execute-discipline` / `wb-context-compressor` WB 0 落地，按「增＝加厚现有」0 新建。

## 来源与诚信

- arXiv:1803.11485《QMIX: Monotonic Value Function Factorisation for Deep Multi-Agent Reinforcement Learning》ar5iv/html v2 全文（WebFetch 200 全文逐字，2026-11-30）— 公式 (1)(4)(5)、hypernetworks、mixing network、SMAC 结果、消融、局限。
- arXiv:1803.11485v1 PDF（WebSearch 全文逐字）— 摘要与 IQL/COMA/VDN 定位。
- arXiv:2003.08839 / abs（WebSearch 逐字）— SMAC benchmark 命名与对比结论；注：题名与 1803.11485 相同系期刊版本，不重复计独立发现。
- 未直取：SMAC 官方 GitHub benchmark 页未单独 WebFetch，实验数字一律以论文表格逐字为准，不外推到其它实现。
