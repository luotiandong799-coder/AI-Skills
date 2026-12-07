# r902B · DDPG 确定性策略梯度一手全文

## 来源与诚信（≥2 独立域一手，2026-12-07）
- Stable-Baselines3 官方 DDPG 文档：https://stable-baselines3.readthedocs.io/en/master/modules/ddpg.html （WebFetch 200 全文逐字）
- arXiv:1509.02971《Continuous control with deep reinforcement learning》Lillicrap/Hunt/Pritzel/Heess/Erez/Tassa/Silver/Wierstra，2015-09-09 提交 / 2019-07-05 v6：https://arxiv.org/abs/1509.02971 （WebFetch 200 摘要逐字）
- 未取：OpenAI Spinning Up DDPG 页 WebFetch 本地回退禁用如实登记；其 DPG 论文链接（Silver et al. PMLR v32, https://proceedings.mlr.press/v32/silver14.pdf）经 SB3 References 转录，非本轮一手。

## SB3 逐字
- "Deep Deterministic Policy Gradient (DDPG) combines the trick for DQN with the deterministic policy gradient, to obtain an algorithm for continuous actions."
- "Note: we treat DDPG as a special case of its successor TD3."；"As DDPG can be seen as a special case of its successor TD3, they share the same policies and same implementation."
- 动作空间表：Discrete ❌ / Box ✅ / MultiDiscrete ❌ / MultiBinary ❌ / Dict ❌（Action）；Observation 全 ✅。
- Replay："Collect experiences and store them into a ReplayBuffer."；"Sample the replay buffer and do the updates (gradient descent and update target networks)"；`load_replay_buffer` / `save_replay_buffer` from pickle；`optimize_memory_usage` "Enable a memory efficient variant of the replay buffer at a cost of more complexity."
- tau："the soft update coefficient ("Polyak update", between 0 and 1)"，默认 0.005。
- action_noise："the action noise type (None by default), this can help for hard exploration problem"；"Action noise that will be used for exploration Required for deterministic policy (e.g., TD3). This can also be used in addition to the stochastic policy for SAC."；示例 `NormalActionNoise(mean=np.zeros(n_actions), sigma=0.1*np.ones(n_actions))`、`OrnsteinUhlenbeckActionNoise`；"Gaussian means that the unstructured Gaussian noise is used for exploration, gSDE (generalized State-Dependent Exploration) is used otherwise."
- 完整签名："class stable_baselines3.ddpg.DDPG(policy, env, learning_rate=0.001, buffer_size=1000000, learning_starts=100, batch_size=256, tau=0.005, gamma=0.99, train_freq=1, gradient_steps=1, action_noise=None, replay_buffer_class=None, replay_buffer_kwargs=None, optimize_memory_usage=False, n_steps=1, tensorboard_log=None, policy_kwargs=None, verbose=0, seed=None, device='auto', _init_setup_model=True)"
- "learning_rate for adam optimizer, the same learning rate will be used for all networks (Q-Values, Actor and Value function)"；"buffer_size – size of the replay buffer"；"learning_starts – how many steps of the model to collect transitions for before learning starts"；"batch_size – Minibatch size for each gradient update"；"gamma – the discount factor"；"train_freq – Update the model every train_freq steps ... (5, "step") or (2, "episode")"；"gradient_steps – How many gradient steps to do after each rollout ... Set to -1 means to do as many gradient steps as steps done in the environment during the rollout."；"n_step > 1, uses n-step return (with the NStepReplayBuffer) when updating the Q-value network. Note: it is only used when replay_buffer_class is None, and is not supported for Dict observation spaces yet."
- TD3Policy（DDPG 的 policy_kwargs 指向它）："class stable_baselines3.td3.policies.TD3Policy(observation_space, action_space, lr_schedule, net_arch=None, activation_fn=ReLU, features_extractor_class=FlattenExtractor, features_extractor_kwargs=None, normalize_images=True, optimizer_class=Adam, optimizer_kwargs=None, n_critics=2, share_features_extractor=False)"；"net_arch – The specification of the policy and value networks."；"share_features_extractor – Whether to share or not the features extractor between the actor and the critic (this saves computation time)"；"stable_baselines3.ddpg.MlpPolicy – alias of TD3Policy"。
- References 转录（非一手）：Deterministic Policy Gradient https://proceedings.mlr.press/v32/silver14.pdf；DDPG Paper arXiv:1509.02971；OpenAI Spinning Guide for DDPG。

## arXiv:1509.02971 摘要逐字
- "We adapt the ideas underlying the success of Deep Q-Learning to the continuous action domain. We present an actor-critic, model-free algorithm based on the deterministic policy gradient that can operate over continuous action spaces."
- "Using the same learning algorithm, network architecture and hyper-parameters, our algorithm robustly solves more than 20 simulated physics tasks, including classic problems such as cartpole swing-up, dexterous manipulation, legged locomotion and car driving."
- "Our algorithm is able to find policies whose performance is competitive with those found by a planning algorithm with full access to the dynamics of the domain and its derivatives."
- "We further demonstrate that for many of the tasks the algorithm can learn policies end-to-end: directly from raw pixel inputs."

## 判非与分工
- r825B TD3（SB3 逐字）"TD3 is a direct successor of DDPG and improves it using three major tricks: clipped double Q-Learning, delayed policy update and target policy smoothing"——DDPG 是高估病根所在，TD3 是修复，两者不可混措辞。
- 与 r801C SAC（最大熵/squashed Gaussian）、r797C PPO（on-policy/clip）、r817B MBPO（模型短分支）、r898B HER（离策略回放重标目标）、r863B DQN（离散价值）分工。DDPG 此前在库内仅作配套词，无机制专节，本条补底座。WB 0 新建。
