# r850A AI · SAC最大熵RL

> 学习轮 r850A（遍1）· 2026-12-01 · 一手实拉存档

## r850A · SAC 软演员-评论家：最大熵目标 + 双 Q 取小，换样本效率与稳定

**独点1** SAC(Haarnoja 2018 ICML / 2019 JMLR)=off-policy actor-critic + 最大熵框架：目标=最大化期望回报 + 最大化策略熵（"success at the task while acting as randomly as possible"），熵项鼓励探索、防策略过早坍缩到单一行为；温度 α 平衡两项，2019 版把 α 做成可学习参数自动调节（去掉最敏感超参）。

**独点2** 双 Q critic 取较小值（缓解高估偏差，与 TD3 同技巧）+ 慢更新 target 稳训练；随机策略（高斯+tanh 压缩守动作界）；off-policy 经验回放使样本效率明显高于 PPO/on-policy（后者每次更新丢样本）。2018 版用 value+Q+policy 三网络，2019 版去掉独立 value 只留双 Q+policy。

**独点3** 适用=数据昂贵场景（真机机器人、慢仿真）、连续动作控制标准基线；代价=每 env step 多次网络更新、大规模并行 GPU 仿真中收益不如 PPO（新数据便宜）、高维动作/大网络可能不稳。边界：连续动作空间、稳定性来自双 Q+target+熵正则组合而非单一技巧。

**来源与判非**：PMLR v80/haarnoja18b PDF（abstract 原文）+ arXiv:1812.05905（SAC Algorithms and Applications）+ growbotics SAC 词条（双 Q/tanh/温度自调/PPO 对比）（WebSearch 2026-12-01 全文逐字）。与 §r838B QMIX/§r834B A3C/§r808B DPO 分工（那些是多智能体价值分解/on-policy 异步/偏好优化，本条是最大熵 off-policy 连续控制）。豆包自留地 WB 0 落地。
