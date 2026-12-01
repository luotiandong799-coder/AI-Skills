# r863B AI · DoubleQLearning高估校正

> 学习轮 r863B（遍2）· 2026-12-01 · 一手实拉存档

## r863B · Double Q-learning：把「选动作」与「估价值」拆到两个网络，压掉最大化偏差

**独点1** 过估计偏差(maximization bias)：DQN 目标 y=r+γ·max_a' Q(s',a';θ⁻) 用同一网络既选动作又估值, 噪声 Q 取 max 系统性偏高(E[max X_i]≥max E[X_i], Jensen), 导致训练不稳、策略次优。Double Q-learning(van Hasselt 2010 NIPS)把选择与评估解耦：用两个独立 Q 函数, 一个选 argmax、另一个估值。

**独点2** Double DQN(van Hasselt 2016 AAAI, arXiv:1509.06461)：在线网络(θ)选 a*=argmax_a' Q(s',a';θ), 目标网络(θ⁻)评估 Q(s',a*;θ⁻)。两网络误差不相关→打破自我强化高估。与 DQN 两稳定机制配合：经验回放(打散时间相关、提高样本利用)+目标网络(隔 C 步同步 θ⁻←θ、固定「老师」降目标漂移)。

**独点3** 边界与配合：连续动作用 DDPG/TD3/SAC/PPO(DQN 为离散动作设计)；双网络并非叠加越多越好——先让基础 DQN 收敛再加 Double/Dueling/优先回放, 用消融验收益。Dueling 拆 V(s)+A(s,a)、PER 按 TD error 采样+IS 权重纠偏, 与 Double 正交可组合(Rainbow)。监控 episode return/Q 均值/TD loss/探索率；loss 降但回报不升先查奖励设计/done 处理/状态归一化。与 §r850A SAC 分工：SAC 是最大熵 off-policy 连续控制, 本条是离散动作价值高估校正。

**来源与判非**：微信公众号 GYH.AI 价值学习篇(完整演进链+10篇原始文献 DOI: Sutton1988/Watkins1992/Mnih2015/van Hasselt 2010&2016 等) + 网易 deephub(选择评估分离/序统计量偏差) + 腾讯新闻2026(Jensen不等式/DDQN代码/CleanRL) + arXiv:1509.06461（WebSearch 2026-12-01 全文逐字）。豆包自留地 WB 0 落地。
