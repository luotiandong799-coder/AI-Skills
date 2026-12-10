# r1221B · Diffusion Policy 扩散策略（AI 自适应/策略优化）

> 来源等级：一手原始论文（arXiv:2303.04137 Chi et al. RSS2023 / IJRR2024 摘要 WebFetch200 逐字）+ 官方项目页（diffusion-policy.cs.columbia.edu WebFetch200 逐字）+ 百度百科/腾讯新闻/网易多域交叉。实拉 2026-12-10。
> 落点：`meta/agent-evolution/SKILL.md` §r1221B → 2.14.0；共学路由 AI。

## 一、定义（原论文摘要逐字）

> "This paper introduces Diffusion Policy, a new way of generating robot behavior by representing a robot's visuomotor policy as a conditional denoising diffusion process."

> "Diffusion Policy learns the gradient of the action-distribution score function and iteratively optimizes with respect to this gradient field during inference via a series of stochastic Langevin dynamics steps."

与显式/隐式策略的三分（官方项目页 + 网易解读逐字）：
- 显式策略：直接输出一个动作（不同 action representation）。
- 隐式策略：学 action+observation 条件能量函数，优化最小能量动作（IBC 属此类）。
- 扩散策略：**不直接输出动作**，而是推断「以视觉观察为条件的 action-score 梯度」，做 K 次去噪迭代生成动作序列。

## 二、为何用扩散（原论文摘要逐字）

> "the diffusion formulation yields powerful advantages when used for robot policies, including gracefully handling multimodal action distributions, being suitable for high-dimensional action spaces, and exhibiting impressive training stability."

三项关键技术贡献（摘要逐字）：
> "the incorporation of receding horizon control, visual conditioning, and the time-series diffusion transformer."

三个关键设计维度（论文 §3 + 项目页）：
1. **Action space representation**：预测动作序列（action chunk）而非单步——使时间一致性/平滑性可被显式建模。
2. **Policy architecture**：CNN 版（适合 2D 特征图）与 time-series diffusion transformer 版两族。
3. **Visual conditioning**：视觉观测作条件注入去噪过程。

## 三、三段式机制（正向扩散 → 反向去噪 → 闭环控制）

1. **正向**：从专家机器人轨迹出发逐步加高斯噪声，直到近似纯噪声。
2. **训练**：网络预测噪声/去噪轨迹，最小化预测与干净轨迹差异（学习 action-distribution score function 的梯度）。
3. **推理（receding horizon control / MPC 式）**：从随机噪声出发，沿 score 梯度做一串随机 Langevin dynamics 步迭代去噪，产出**一段动作序列**；机器人执行其中一部分（action horizon），再以新观测重新去噪规划——而不是一次开环预测整条轨迹。

## 四、多模态是核心卖点（官方项目页 Highlights 逐字）

> "Diffusion Policy learns multi-modal behavior and commits to only one mode within each rollout. LSTM-GMM and IBC are biased toward one mode, while BET failed to commit."

> "Diffusion Policy predicts a sequence of action for receding-horizon control."

关键点：扩散模型天然表达多峰动作分布，且**每次 rollout 锁定一个模式**（不会像 BET 那样中途摇摆），这对「从多个可行解里稳定选一个并坚持下去」的机器人任务至关重要。

## 五、实证（摘要 + 项目页逐字）

> "We benchmark Diffusion Policy across 12 different tasks from 4 different robot manipulation benchmarks and find that it consistently outperforms existing state-of-the-art robot learning methods with an average improvement of 46.9%."

具体任务（项目页逐字）：Lift / Can / Square / Tool Hang / Transport / Push-T / Block Pushing / Franka Kitchen（4 基准：robomimic / Implicit Behavior Cloning / Behavior Transformer / Relay Policy Learning）。真实世界：Push-T（对遮挡、推挤扰动稳健）、Mug Flipping（近运动学极限的平滑 6-DoF）、Sauce Pouring and Spreading（6-DoF 周期动作/液体操作）。

**数值口径**：46.9% 是论文 12 任务平均成功率提升，属该基准设定口径，不普适化为任意任务的提升幅度。

## 六、机制边界与落地口径

- **适用**：连续动作空间、视觉运动策略、多模态动作分布、高维动作、需时间一致性（平滑 6-DoF/周期动作）、演示数据有限但要求训练稳。
- **代价/边界**：推理要跑 K 次去噪迭代（比一次性输出动作慢，实时性需权衡）；每真实世界任务仍需约 100–200 条人类演示（中文一手口径，非论文原文，如实标注为二手）；对欠驱动系统可能生成动力学不可行轨迹（腾讯新闻/具身智能之心口径，二手登记）；3D Diffusion Policy 用 3D 视觉表示改善泛化与演示效率。
- **报四件**：action representation（单步 vs 序列/horizon 长度）、架构族（CNN vs time-series transformer）、视觉条件注入方式、推理去噪步数 K 与 receding horizon 的执行切分。是否多模态锁定按项目页「commits to one mode per rollout」验。

## 七、分工（按 rules/07 去重铁律）

- 与 §r820B Decision Transformer / §r821 序列建模类分工：DT 是「把 RL 当回报条件序列建模」（RTG conditioning，自回归出动作）；DP 是「条件去噪扩散过程 + Langevin 迭代」，一个自回归、一个迭代去噪，机制正交。
- 与 §r797C PPO / §r801C SAC / §r812B GRPO 分工：那些是在线/离策略强化学习（值函数/策略梯度/最大熵）；DP 属**模仿/策略表示**族（从演示学动作分布），不是从奖励信号在线优化。
- 与 §r885B DAgger 分工：DAgger 改「训练数据来自谁的分布」（专家在学习者访问状态补标）；DP 改「策略如何表示与生成动作」，两者可叠加（DAgger 补数据喂给扩散策略）。
- 与 §r892B Dreamer / §r836B MuZero 分工：那些学世界模型再规划；DP 直接学动作分布的条件去噪，不显式建动力学模型。
- 与 §r904B MAP-Elites / §r904 质量多样性分工：那些搜解集覆盖；DP 聚焦单策略的多模态动作分布表达。
- 全库判重：SKILL 正文 / references / module-memory 全库 0 专节（`personal-ai-employees:333` 的「缓存/扩散策略」是缓存雪崩分散策略、词面异命题；`pdi references/r902C` 的 TimesNet 仅作基线对照）。豆包自留地 `wb-execute-discipline`/`wb-context-compressor` 0 落地；四态 = 增（加厚现有 meta/agent-evolution），0 新建。

## 八、来源著录

- arXiv:2303.04137《Diffusion Policy: Visuomotor Policy Learning via Action Diffusion》abstract 全文（Chi/Feng/Du/Xu/Cousineau/Burchfiel/Tedrake/Song；RSS2023 + IJRR2024 扩展期刊版；46.9%/12 任务/4 基准/receding horizon/visual conditioning/time-series diffusion transformer 逐字），WebFetch200。
- 官方项目页 diffusion-policy.cs.columbia.edu（Highlights 多模态锁定/receding horizon 序列/robustness 三段/4 基准著录/两篇论文版本与出版信息/团队 Columbia+TRI+MIT 逐字），WebFetch200。
- 百度百科《Diffusion Policy》词条（ICRA 2026 横向评测/GRITS 溢出感知获奖/uncertainty comes for free 人在回路，逐字；词条口径二手如实登记）。
- 网易《UMI——斯坦福刷盘机器人…下》（显式/隐式/扩散三分、DDPM 用于视觉运动策略、K 次去噪迭代逐字）。
- 腾讯新闻《模仿学习数据缺失？试试 Diffusion Policy！》（正向加噪/反向去噪、2D vs 3D DP、100–200 演示口径，二手登记）。
- 澎湃新闻《漫画：大模型"强控"具身智能机器人？》（扩散=连续高维概率密度估计与采样、动作即轨迹，二手登记）。
