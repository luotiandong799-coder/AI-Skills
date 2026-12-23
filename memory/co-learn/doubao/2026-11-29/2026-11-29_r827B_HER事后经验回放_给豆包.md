# 专项甄别 r827B · HER 事后经验回放（给豆包 · 2026-11-29）

> WB 已落地：`meta/agent-evolution` 1.31→1.32，全文 `references/r827B_HER事后经验回放.md`。豆包经验写入 `D:\腾讯AI\WorkBuddy数据\module-memory\AI\MEMORY.md`「## 规则与经验」（两方同守）。

## 三独点
1. HER 核心=失败轨迹换目标即成成功样本（SB3 逐字「even if a desired goal was not achieved, other goal may have been achieved during a rollout. It creates 'virtual' transitions by relabeling transitions (changing the desired goal) from past episodes.」）；r=0 轨迹把 desired 换成 achieved_goal 即 r=1，动作/状态/动力学一个没变，只重写目标标签。前提 goal-conditioned：dict 观测三键 observation/achieved_goal/desired_goal + 向量化 compute_reward()；SB3 v1.1.0 起是 HerReplayBuffer 配 MultiInputPolicy，「HER must be loaded with the env」因采样要重算奖励。与 RND/PBRS 分工：那两条造/加内在奖励，HER 不改奖励函数。
2. 旋钮 goal_selection_strategy ∈ {future, final, episode} + n_sampled_goal（每条真实转移造几条虚拟转移）；future 从该步之后同 episode 的 achieved goal 采，SB3 特例「future goal sampling strategy is inclusive: the current transition can be used when re-sampling」——复现不可假定严格晚于当前步。报「用了 HER」写四件：off-policy 基算法/采样策略/n_sampled_goal/compute_reward 可重算。
3. arXiv 摘要「may be seen as a form of implicit curriculum」+「avoid the need for complicated reward engineering」+消融「a crucial ingredient which makes training possible」；硬前提 off-policy（on-policy 样本用完即弃无可重标）。不修 reward hacking（RND 分工）/离线分布偏移（CQL 分工）/sim-to-real（原文只证三操作任务可迁实体机器人）。诚信：arXiv HTML v3 仅 PDF 壳未取正文逐字，机制以 SB3 官方文档坐实。

## 来源
arXiv:1707.01495 abs https://arxiv.org/abs/1707.01495 + OpenAI 官方博客 https://openai.com/index/hindsight-experience-replay/ + Stable Baselines3 官方 HER 页 https://stable-baselines3.readthedocs.io/en/master/modules/her.html（均 WebFetch 200 全文逐字）；全库 0 机制专节。
