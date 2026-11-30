# r832B · IQL 隐式 Q 学习（Implicit Q-Learning）全文

> 来源：arXiv:2110.06169 abs + GitHub Ajax IQL 算法文档（均 WebFetch 200 全文逐字，2026-11-30 实拉）。落地：SKILL.md §四十二（1.33.0→1.34.0）。

## 论文一手（arXiv:2110.06169）
Title: *Offline Reinforcement Learning with Implicit Q-Learning*；Authors: Ilya Kostrikov, Ashvin Nair, Sergey Levine；Submitted 12 Oct 2021；ICLR 2022 Poster；Subjects cs.LG。
Abstract 逐字："Offline reinforcement learning requires reconciling two conflicting aims: learning a policy that improves over the behavior policy that collected the dataset, while at the same time minimizing the deviation from the behavior policy so as to avoid errors due to distributional shift."
"We propose an offline RL method that never needs to evaluate actions outside of the dataset, but still enables the learned policy to improve substantially over the best behavior in the data through generalization."
机制逐字："instead of evaluating unseen actions from the latest policy, we can approximate the policy improvement step implicitly by treating the state value function as a random variable, with randomness determined by the action (while still integrating over the dynamics to avoid excessive optimism), and then taking a state conditional upper expectile of this random variable to estimate the value of the best actions in that state."
"This leverages the generalization capacity of the function approximator to estimate the value of the best available action at a given state without ever directly querying a Q-function with this unseen action."
"Our algorithm alternates between fitting this upper expectile value function and backing it up into a Q-function. Then, we extract the policy via advantage-weighted behavioral cloning. We dub our method implicit Q-learning (IQL)."
"IQL demonstrates the state-of-the-art performance on D4RL, a standard benchmark for offline reinforcement learning. We also demonstrate that IQL achieves strong performance fine-tuning using online interaction after offline initialization."
ICLR 2022 接收意见（CSDN 引）："This paper proposes a new paradigm — called in-sample Q learning — to tackle offline reinforcement learning. Based on the novel idea of using expectile regression, the proposed algorithm enjoys stable performance by focusing on in-sample actions and avoiding querying the values of unseen actions."

## 实现一手（Ajax docs/algorithms/iql.md）
逐字机制："IQL learns from a fixed dataset without ever asking its critic about actions the data does not contain, which offline RL's critics overrate. A state value V(s) is fitted as an upper expectile of the critic over the dataset's own actions, which approximates the best of them without a max. The critic then regresses on `r + γ V(s')`, and the actor copies the dataset's actions, each weighted by how much better than V it was (advantage-weighted regression)."；defaults 与 update order 来自作者 JAX 代码 `ikostrikov/implicit_q_learning@09d7002`。
能力表：Discrete actions **no**；Continuous actions yes（Gaussian on `tanh` mean，samples clipped `[−1,1]` 再映射环境界）；Memory `memory=` no；Environments gymnax/Brax/MuJoCo Playground；Image observations no；Offline training yes（`train_offline`），Online fine-tuning yes（`train(initial_state=...)` 后用同一更新）。
How it works 更新顺序（逐字）：
1. **Value**：V(s) regresses on `q = min_i Q_target_i(s, a)` at the batch's own actions, by expectile loss `|expectile − 1(q < V)| (q − V)²`.
2. **Actor**：maximises `E[w log π(a|s)]` with `w = min(exp(temperature (q − V(s))), 100)`；Gaussian on `tanh` mean，one learned log-std per action dimension clipped to `[−5, 2]`；online 采样裁 `[−1,1]`、replay 保留裁剪、评估用 mean。
3. **Critics**：Two Q critics regress on `reward_scale · r + γ (1 − terminated) V(s')`，平方误差求和。
4. **Targets**：Polyak averaging at rate `tau`。
超参默认（逐字）：`expectile=0.7`（"0.5: the mean; towards 1: the best action in the data"；AntMaze 0.9）、`temperature=3.0`（`min(exp(temperature(q−V)),100)`；AntMaze 10）、`actor/critic/value_learning_rate=3e-4`、`actor_learning_rate_decay="cosine"`（微调要常量须设 None）、`gamma=0.99`、`tau=0.005`、`buffer_size=1_000_000`、`batch_size=256`、`learning_starts=0`、`reward_scale=1.0`、`max_grad_norm=None`、`normalize_observations/rewards=False`。Presets：`IQL.preset("AntMaze", env_id)` 取 `expectile=0.9`/`temperature=10`；AntMaze reward 减 1，locomotion 用 `reward_scale=1000/(max_return−min_return)`。
诚信限定："The update follows the reference's equations and order; **no conformance check runs it against the reference's code**."；"The repository records no learning curves for IQL yet."

## 交叉
alphaxiv.org/zh/abs/2110.06169 中文摘要（expectile 非对称损失/上分位映射/离线到在线微调）；embodiedterms.com「只用数据集里已有动作估值、从不查询没见过动作」；CSDN 详解引 ICLR 2022 Poster 接收意见。均为转述，只取与一手一致处。

## 判非
与 §r815B CQL（保守正则压 OOD Q 下界）、§r817B MBPO（模型基短 rollout）、§r820B Decision Transformer（回报条件序列建模）、§r823B RND（内在奖励好奇心）异命题；IQL 不修 reward hacking、不做离散动作、无记忆、不支持图像观测。未取 PDF 正文逐字如实登记。全库 0 机制专节；豆包自留地 WB 0 落地，按「增＝加厚现有」0 新建。
