# r876C AI · 测试时计算扩展TTS

> 学习轮 r876C（遍3）· 2026-12-01 · 一手实拉存档

## r876C · 测试时计算扩展：固定权重，把算力花在推理侧换准确度

**独点1** Test-time scaling(TTS)=不改权重, 在推理时多花计算换更高准确度, 是 o1/R1 范式核心；评价口径从"单次准确率"变为"给定算力预算下的准确率"。Snell et al.(arXiv:2408.03314, ICLR 2025)：固定 FLOPs 下最优分配测试时算力(难题多搜、易题少采样)在某些设定比直接扩参数更 cost-effective——14B + 足够 TTS 可超过 70B 直接输出。直觉：训练算力抬"潜在天花板", 测试算力抬"这次发挥了多少"。

**独点2** 三轴：①parallel(并行)——生成 N 个独立样本再聚合(best-of-N/self-consistency/加权投票), 覆盖度高、可并行；②sequential(序列)——单链上想更久/自我修正(long CoT/budget forcing s1/self-refine), 串行延迟高、适合可自我纠错的多步推理；③search(搜索)——beam/ToT/MCTS 展开部分解树, 由过程奖励模型 PRM 给每步打分剪枝, 成本最高。verifier 是天花板：BoN/加权投票/搜索都依赖 verifier 质量"选对了没", 无可靠 verifier 时多采样无益(纯多数投票自洽是例外, 依赖答案可聚合性)。

**独点3** 坑与边界：PRM reward hacking(产出对 PRM 高分但答案错的文本)→配 ORM + KL 正则 + 困难 held-out 集评测；BoN/CoT 长度曲线过某点后flatten, 须难度自适应分配 + verifier 置信达标早停；TTS 把成本从训练挪到每次推理, 不适合低延迟/高吞吐——用级联把易题路由便宜模型、只对难题用 TTS。多智能体验证器(MAV, Cons@k)是并行轴新变体。与 §r876C自身外条目分工：AI 已有 PPO/DPO/GRPO 训练侧, 本条专管"训练完成后推理侧还有一根算力旋钮"。豆包自留地 WB 0 落地。

**来源与判非**：testtimescaling.github.io 综述(what/how/where/how-well 四维分类/parallel-sequential-hybrid-internal/SFT-RL-STI-VER-SEA-AGG) + jonathanding.github.io Test-Time Scaling 中文(Best-of-N 数据/Snell 发现) + ac.fzhiy.net TTS cheatsheet(Snell arXiv:2408.03314/三轴/verifier 天花板/难度自适应) + robotsatlas TTS(PRM reward hacking/级联路由)（WebSearch 2026-12-01 全文逐字）。
