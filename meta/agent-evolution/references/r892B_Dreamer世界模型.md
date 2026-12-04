# r892B · Dreamer 世界模型：在学到的隐空间里用解析梯度做长视界控制（AI · 2026-12-04 实拉）

> 全文归档。正文摘要见 `../SKILL.md` r892B 节。两独立域一手逐字：arXiv:1912.01603（摘要 + 全文 HTML）。

## 定义与定位

Hafner/Lillicrap/Ba/Norouzi《Dream to Control: Learning Behaviors by Latent Imagination》(arXiv:1912.01603) 摘要逐字：「We present Dreamer, a reinforcement learning agent that solves long-horizon tasks from images purely by latent imagination. We efficiently learn behaviors by propagating analytic gradients of learned state values back through trajectories imagined in the compact state space of a learned world model.」——核心=**纯靠隐想象**解图像输入的长视界任务，把学到的状态价值的**解析梯度**沿想象轨迹反向传播。

## 独点1 · 世界模型三组件 + 隐空间想象的机制

Dreamer 的隐动力学三组件（原文式 1）：**表征模型** `p(s_t|s_{t−1},a_{t−1},o_t)`（编码观测+动作成马尔可夫连续状态）、**转移模型** `q(s_t|s_{t−1},a_{t−1})`（不看对应观测就预测未来状态，故可在紧凑隐空间并行想象上千条轨迹、内存占用低）、**奖励模型** `q(r_t|s_t)`。原文逐字：转移模型「lets us predict ahead in the compact latent space without having to observe or imagine the corresponding images」。该模型「mimics a non-linear Kalman filter ... latent state space model, or HMM with real-valued states」，但额外以动作为条件并预测奖励，故能想象潜在动作序列的后果而无需真执行。表征学习三选项：像素重构（多数任务最佳）、对比估计（约一半任务）、纯奖励预测（不足以解任务）。

## 独点2 · actor-critic 靠价值梯度穿过动力学，Vλ 平衡偏差方差

行为学习在隐空间训一个 action model `a_τ~q_φ(a_τ|s_τ)`（输出 tanh 变换高斯，可重参数化采样 `a=tanh(μ+σε)` 以便梯度穿过采样）与一个 value model `v_ψ(s_τ)`。价值估计三式（原文式 4/5/6）：`V_R` 只加到视界忽略之后（短视， ablation 用）、`V_N^k` 用学到的价值模型估 k 步之后的奖励、`V_λ=(1−λ)Σ_{n=1}^{H−1}λ^{n−1}V_N^n + λ^{H−1}V_N^H` 是对不同 k 的指数加权平均以平衡偏差方差。目标（原文式 7/8）：action `max_φ E[ΣV_λ(s_τ)]`（经神经动力学解析反向传播）、value `min_ψ E[½‖v_ψ(s_τ)−V_λ(s_τ)‖²]`（target 停梯度）。原文逐字：「The action model uses analytic gradients through the learned dynamics to maximize the value estimates. ... We use reparameterization for continuous actions and latent states and straight-through gradients for discrete actions.」与 DDPG/SAC 分工：那两条只最大化即时 Q、不穿过转移；Dreamer 穿过动力学用价值梯度，且价值模型能估超出想象视界的奖励，故对视界长度更鲁棒。

## 独点3 · 数据效率实证与边界

原文实证：20 个 DeepMind Control Suite 视觉控制任务，Dreamer 在 `5×10^6` 环境步后平均得分 **823**，超过强 model-free 的 D4PG 在 `10^8` 步的 **786**（约 20 倍数据效率）；PlaNet 同预算仅 332。训练时间约 3 小时/10^6 步，对比 PlaNet 在线规划 11 小时、D4PG 24 小时。超参：想象视界 H=15（离散控制 H=10）、γ=0.99、λ=0.95、S=5 随机种子episode。边界：作者明言「agents that purely learn through world models are not yet competitive」在 Atari/DMLab 离散域，Dreamer 只在部分 Atari 子集成功；依赖表征学习质量（像素重构>对比>纯奖励）；模型误差与想象视界仍是约束。落点报四件=世界模型三组件/价值估计式（Vλ/λ/H）/是否穿过动力学解析梯度/数据预算与视界；与 §r836B MuZero（隐动力学上做 MCTS 规划）、§r817B MBPO（短分支 rollout 解耦视界）、§r850A SAC（最大熵 off-policy）分工——那些是规划/离线/熵正则不同路线，Dreamer 专管「隐空间想象+价值梯度穿动力学」。

## 来源与判非

- **一手1** arXiv:1912.01603（abstract 页 WebFetch 200 全文逐字：solves long-horizon tasks purely by latent imagination / propagating analytic gradients / exceeds existing approaches）——**第一独立域·原论文摘要一手**。
- **一手2** arXiv:1912.01603v3 HTML 全文（arxiv.org/html/1912.01603v3，WebFetch 200 全文逐字：§2 Agent components 三操作/§2 latent dynamics 三组件式1/§3 action+value 式2-3/V_R·V_N·V_λ 式4-6/学习objective 式7-8/§4 图6 数据效率 823 vs 786@10^8/§6 超参 H=15 γ=0.99 λ=0.95/附录 A-D 边界）——**同源全文，与第一手同来源族，合并为一独立域**（非第二独立域）。
- **第二独立域** 集智百科《Dreamer》词条（wiki.swarma.org/index.php?title=Dreamer，WebSearch 2026-12-04 全文逐字：「在由世界模型生成的想象轨迹上，价值网络为每个潜在状态估计期望的累计回报，而策略网络则基于当前潜在状态生成相应的动作」「Dreamer 利用这些估计值沿着想象轨迹反向传播梯度，更新策略参数」「通过反向传播，DreamerV1 会利用梯度信息来更新策略网络和价值网络」「PlaNet 每步需大规模模型推演计算开销极高，Dreamer 潜在空间内离线策略学习」）+ rounds-tech 独立解读（kg.rounds-tech.com/entry/ent_paper_dream_control...，WebSearch 逐字：5×10^6 步达 823 超 PlaNet 332/A3C 344@10^8、20 倍步数、RSSM 30 维对角高斯、β=1 裁 3 free nats、γ=0.99 λ=0.95 目标停梯度）——**第二独立域·中文学术百科/独立解读一手**（与 arXiv 原论文不同来源族）。Google Research Blog WebFetch 失败（本地回退禁用）如实登记未取、danijar.com 项目页与 arXiv 同作者族合并不作独立域。
- **判非**：全库 `SKILL.md` / `module-memory` 对 `Dreamer` / `latent imagination` / `隐想象` / `latent dynamics` / `想象轨迹` **0 专节**（`§r836B MuZero` 讲隐动力学上 MCTS、`§r817B MBPO` 讲短分支 rollout、`§r850A SAC` 讲最大熵，均异命题）；`PER` 已在 §r796L 落地故本轮弃用换题。豆包自留地 WB 0 落地。按 rules/07 四态判「增＝加厚现有 `agent-evolution`」，0 新建 / 0 合并 / 0 删除。来源日期 2026-12-04 逐字。
