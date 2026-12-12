# r1281B · Self-Imitation Learning 全文来源（AI · 2026-12-13 实拉）

## 一手来源（4 独立域，逐字）
1. arXiv:1806.05635v1《Self-Imitation Learning》Oh/Guo/Singh/Lee 2018-06-14 https://arxiv.org/pdf/1806.05635.pdf （WebSearch 返回 PDF 全文逐字）
   - `we propose a Self-Imitation Learning (SIL) algorithm which learns to imitate the agent's own past good decisions. In brief, the SIL algorithm stores experiences in a replay buffer, learns to imitate state-action pairs in the replay buffer only when the return in the past episode is greater than the agent's value estimate.`
   - `We provide a theoretical justification of the SIL objective by showing that the SIL objective is derived from the lower bound of the optimal Q-function.`
   - `the SIL algorithm is very simple to implement and can be applied to any actor-critic architecture.`
   - Montezuma 钥匙-门例：`the first and more proximal source of reward is obtained by picking up the key. Obtaining the key is a precondition of the second and more distal source of reward (i.e., opening the door with the key).` 基线 `often picks up the key ... but fails to exploit these experiences often enough to learn how to open the door`；SIL `quickly learns to pick up the key as soon as the agent experiences it, which leads to the next source of reward (door)`。
   - 边界：`this sort of exploitation can also hurt performance in problems where there are proximal distractor rewards and repeated exploitation of such rewards does not help in learning about more distal and higher rewards`。
   - 相关工作分工：`MFEC/NEC episodic control ... slow during test-time ... generalize poorly as the resulting policy is non-parametric`；`Prioritized experience replay ... prioritizing them based on temporal-difference error. Our self-imitation learning also prioritizes experiences based on the full episode rewards.`；`ACER and Reactor use Retrace to evaluate the learner from the behavior policy. Due to importance sampling, this approach may not benefit much from the past experience if the policy in the past is very different from the current policy.`
2. PMLR v80《Self-Imitation Learning》ICML 2018 官方 https://proceedings.mlr.press/v80/oh18b/oh18b.pdf
   - 摘要逐字 `a simple off-policy actor-critic algorithm that learns to reproduce the agent's past good de- cisions ... exploiting past good experiences can indirectly drive deep exploration`；`SIL significantly improves advantage actor-critic (A2C) on several hard exploration Atari games ... competitive to the state-of-the-art count-based exploration methods`；`improves proximal policy optimization (PPO) on MuJoCo tasks`。
3. Radboud《Self-Imitation Learning》RSDS2019 PDF https://www.cs.ru.nl/~arjen/RSDS2019/RU_RSDS_2019_paper_11.pdf
   - 缓冲区 `D = {(s_t, a_t, R_t)}`，`R_t = sum_{k=t}^{inf} gamma^{k-t} r_k` 折扣回报和（整段回报、非单步转移）。
   - 目标函数：`L^sil = E_{s,a,R in D}[ L_policy^sil + beta^sil L_value^sil ]`；`L_policy^sil = -log pi_theta(a|s) (R - V_theta(s))_+`；`L_value^sil = 1/2 || (R - V_theta(s))_+ ||^2`；`where (.)_+ = max(.,0)`。
   - `Due to importance sampling, this approach may not benefit much from the past experience if the policy in the past is very different from the current policy. Although DPG performs experience replay without importance sampling, it is limited to continuous control. Our self-imitation learning objective does not involve importance sampling and is applicable to both discrete and continuous control.`
   - `we use the proposed lower bound Q-learning to exploit good experiences`；与 DQfD/Q-filter/normalized actor-critic 分工=那些用专家示范，SIL `treat the agent's own experiences as demonstrations without using expert demonstrations`。
4. alphaXiv 中文全文 https://www.alphaxiv.org/zh/abs/1806.05635 （WebFetch 200 全文）
   - `当实际回报 R 超过当前价值估计 Vθ(s) 时，策略会被更新，以增加导致这一意想不到的好结果的行动的概率`；`当 R≤Vθ(s) 时，不发生更新，确保智能体只从超出预期的经验中学习`。
   - `SIL 采用优先回放，其中每个经验的采样概率与 (R−Vθ(s))+ 成比例`。
   - `SIL 目标对应于将软 Q 函数更新到最优软 Q 值的下界 ... 解释了为什么 SIL 不需要离策略方法典型的复杂重要性采样校正`。
   - 实证 `在49款Atari游戏中，A2C+SIL将人类标准化得分中位数从96.1%提高到138.7%`；`A2C+SIL+EXP 实现了最快的学习`（与基于计数的探索互补）；MuJoCo `延迟奖励（每20步或在回合结束时才给出奖励）变体中获得了特别显著的提升`。
   - 局限 `在像Venture这样极其稀疏的环境中，随机探索几乎从不产生积极奖励，SIL无法学习，因为它没有好的经验可供利用`；`偶尔出现过早收敛到次优策略的情况，当早期利用过于激进时`。

## 判非与分工
- 与 r1219K RND 分工：RND 造固定随机目标的内在奖励，SIL 不改奖励、只把已成功过的动作再学一遍（利用驱动探索）。
- 与 r1273B Ape-X / r1246B PER 分工：Ape-X 改「谁产数据/初优先级哪来」，PER 按 TD 误差挑经验，SIL 按整段回报超价值估计程度挑、且只做正部下界更新、是叠加在 A2C/PPO 上的 auxiliary loss。
- 与 r898B HER 分工：HER 把失败轨迹重标注成「已达目标」的成功，SIL 只取真实回报已超预期的成功、不重标注。
