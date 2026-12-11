# r1242B · NoisyNet 参数空间噪声探索（AI · 2026-12-11 实拉全文与判非）

> 主技能 `meta/agent-evolution/SKILL.md` §r1242B。一手：arXiv 官方摘要 + HTML v3 全文 + 作者 UCL PDF + alphaXiv；开源实现交叉。

## 一手来源逐字

**arXiv:1706.10295（ICLR 2018, Fortunato et al.）摘要**
- 「We introduce NoisyNet, a deep reinforcement learning agent with parametric noise added to its weights, and show that the induced stochasticity of the agent's policy can be used to aid efficient exploration. The parameters of the noise are learned with gradient descent along with the remaining network weights. NoisyNet is straightforward to implement and adds little computational overhead. We find that replacing the conventional exploration heuristics for A3C, DQN and dueling agents (entropy reward and ε-greedy respectively) with NoisyNet yields substantially higher scores for a wide range of Atari games, in some cases advancing the agent from sub to super-human performance.」

**HTML v3 全文（WebFetch 200 逐字）**
- 参数化：`We introduce NoisyNet, a deep reinforcement learning agent with parametric noise added to its weights`；`θ=μ+Σ⊙ε`，ε 零均值固定统计、⊙ 逐元素。
- 噪声线性层（式9）：`y = (μw + σw⊙εw)x + μb + σb⊙εb`；μw/μb/σw/σb 可学习，εw/εb 随机变量。
- 关键洞察：`The key insight is that a single change to the weight vector can induce a consistent, and potentially very complex, state-dependent change in policy over multiple time steps – unlike dithering approaches where decorrelated (and, in the case of ε-greedy, state-independent) noise is added to the policy at every step.`
- 学习噪声能量：`The variance of the perturbation is a parameter that can be considered as the energy of the injected noise. These variance parameters are learned using gradients from the reinforcement learning loss function, along side the other parameters of the agent.`
- 梯度：式12 `∇L̄(ζ)=∇E[L(θ)]=E[∇_(μ,Σ) L(μ+Σ⊙ε)]`；式13 单样本近似 `≈∇_(μ,Σ) L(μ+Σ⊙ξ)`。
- 自动调噪：`the amount of noise injected in the network is tuned automatically by the RL algorithm. This alleviates the need for any hyper parameter tuning (required with standard entropy bonus and ε-greedy types of exploration).`
- 独立高斯：(a) 每权重/偏置独立抽单位高斯，每噪声线性层 pq+q 个变量。
- 因式高斯（式10/11）：`εw_(i,j)=f(ε_i) f(ε_j)`、`εb_j=f(ε_j)`、`f(x)=sgn(x)√|x|`；p+q 个变量；「The main reason to use factorised Gaussian noise is to reduce the compute time of random number generation ... especially prohibitive in the case of single-thread agents such as DQN and Duelling. For this reason we use factorised noise for DQN and Duelling and independent noise for the distributed A3C.」
- 初始化：非因式 `μ~U[-√(3/p),+√(3/p)]`、`σ_ij=0.017`；因式 `μ~U[-1/√p,+1/√p]`、`σ=σ0/√p`、`σ0=0.5`。
- 替换细节：DQN/Dueling 「ε-greedy is no longer used, but instead the policy greedily optimises the (randomised) action-value function」+「parameters ... re-sampled before every action」；A3C「the entropy bonus of the policy loss is removed」+「noise ... consistent for the whole roll-out」即 `∀i, ε_i=ε`。
- 区分同期工作（重要判非）：「Plappert et al. (2017) presented a similar technique where constant Gaussian noise is added to the parameters ... Our method thus differs by the ability of the network to adapt the noise injection with time and it is not restricted to Gaussian noise distributions.」→ `σ=softplus(μ_σ)` 是 Plappert 的写法，不是本文。

**Gatsby UCL 作者 PDF（独立域，同论文正文全文）**：式12/13 编号差异（PDF 用 17）、57 Atari、human-normalized score `100×(Score_agent−Score_random)/(Score_human−Score_random)`、取每游戏三 seed 最大值再平均、「median human normalised score is improved in all agents ... adding at least 20 percentage points」。

**alphaXiv 中英全文（独立域解读）**：逐字「一次采样的网络，多次决策」；「这是一种参数随机化方案，并不保证深度探索，也不用于估计贝叶斯后验」；「论文没有报告将参数噪声固定以检验学习噪声尺度是否有额外价值，也没有与同期的参数噪声研究进行直接比较」；「改变的代价函数可能既有助于优化，也有助于探索」。表1 DQN 83→123(+48%)/Dueling 132→172(+30%)/A3C 80→94(+18%)。

**开源实现交叉**：AI-Practices/noisy.py 逐字 `y=(μ^w+σ^w⊙ε^w)x+(μ^b+σ^b⊙ε^b)`、`ε_ij=f(ε_i)·f(ε_j), f(x)=sign(x)√|x|`、参数量 O(pq)→O(p+q)。

## 三独点与边界

1. 探索从动作层搬到权重层：一次采样管多步、状态相关。
2. 噪声能量（σ）由 RL 梯度自调，免 ε/熵退火手调；σ 非 softplus 参数化（那是 Plappert 2017）。
3. 因式分解省随机数（DQN/Dueling 因式、A3C 独立）；替换 ε-greedy/熵奖励；增益边界（不保证深度探索、非贝叶斯后验、未固定噪声对照、Dueling 均值反降）。

## 判非与分工

与 §r801C SAC（熵）、§r825B TD3（目标策略平滑）、§r906B ES（零阶传标量）、§r1219K RND（新奇奖励）分工；豆包自留地 0 落地。
