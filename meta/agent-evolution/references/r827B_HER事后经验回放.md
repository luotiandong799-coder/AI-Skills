# r827B · HER 事后经验回放（AI · 2026-11-29 一手实拉全文）

> 主题：Hindsight Experience Replay。落地：SKILL.md §四十（1.31.0→1.32.0）。
> 判重：全库 SKILL.md + module-memory + co-learn 对 `Hindsight Experience Replay`/`事后经验回放`/`重标记` 0 机制专节（Hindsight 命中均为异命题英文惯用句；`重标记` 0）；按 rules/07 四态判「增＝加厚现有」0 新建。

## 一手来源（≥2 独立域，均 WebFetch 200 全文逐字）

1. arXiv:1707.01495《Hindsight Experience Replay》Andrychowicz et al. v3（2018-02-23）
   https://arxiv.org/abs/1707.01495 — 2026-11-29 取，abs 全文逐字。
2. OpenAI 官方博客《Hindsight Experience Replay》（2017-07-05）
   https://openai.com/index/hindsight-experience-replay/ — 2026-11-29 取，全文逐字（与 arXiv 同摘要，独立域发布）。
3. Stable Baselines3 2.10.0a0 官方 HER 文档
   https://stable-baselines3.readthedocs.io/en/master/modules/her.html — 2026-11-29 取，全文逐字。

**诚信登记**：arXiv HTML 实验页 `https://arxiv.org/html/1707.01495v3` 仅返回 PDF 壳（"See pages 1-last of HER-2018.pdf"），未取到正文逐字，机制细节改以 SB3 官方文档坐实，不冒充全文。

## 定义与根因（逐字）

- arXiv 摘要："Dealing with sparse rewards is one of the biggest challenges in Reinforcement Learning (RL). We present a novel technique called Hindsight Experience Replay which allows sample-efficient learning from rewards which are sparse and binary and therefore avoid the need for complicated reward engineering. It can be combined with an arbitrary off-policy RL algorithm and may be seen as a form of implicit curriculum."
- 实验："we run experiments on three different tasks: pushing, sliding, and pick-and-place, in each case using only binary rewards indicating whether or not the task is completed."；"our policies trained on a physics simulation can be deployed on a physical robot"。

## 独点1：失败轨迹被重标为「另一个目标下的成功」——换目标而非换动作

- SB3 逐字："HER uses the fact that even if a desired goal was not achieved, other goal may have been achieved during a rollout. It creates 'virtual' transitions by relabeling transitions (changing the desired goal) from past episodes."
- 机制：真实轨迹 `(s,g_desired,a,r,s',g_achieved)` 中 r=0（未达 desired），但 `g_achieved` 本身是一个已达成目标；把 desired 替换为该 achieved 后同一转移变成 r=1 的「成功」样本 → 稀疏二元奖励下也有正样本可学。动作、状态、转移动力学一个没变，只改「当时想达成什么」。
- 前提：goal-conditioned（universal）策略，观测字典三键 `observation`/`achieved_goal`/`desired_goal`，`compute_reward()` 须向量化可重算；SB3 v1.1.0 起 HER 不再是独立算法而是 `HerReplayBuffer` 类，配 `MultiInputPolicy` 传给 off-policy 算法（DQN/SAC/TD3/DDPG/TQC）。「HER must be loaded with the env」——采样时要调 `env.compute_reward()`，只存 policy 无法重标。
- 与 §r823B RND / §三十 PBRS 分工：那两条造/加内在奖励，HER 不改奖励函数、只重写目标标签。

## 独点2：目标采样策略 future / final / episode 与 n_sampled_goal 是旋钮

- SB3 原文："goal_selection_strategy (GoalSelectionStrategy | str) – Strategy for sampling goals for replay. One of ['episode', 'final', 'future']"；`n_sampled_goal` = "Number of virtual transitions to create per real transition, by sampling new goals."
- 三策略语义：final=取该 episode 末 achieved goal；episode=从本 episode 所有 achieved goal 随机采；future=从该步之后同一 episode 的 achieved goal 采（更接近「当时若想达成后来那个状态」）。arXiv 原文提四种最终/future/episode/random 策略，SB3 实现列为三（无 random）。
- SB3 特例：「Compared to other implementations, the `future` goal sampling strategy is inclusive: the current transition can be used when re-sampling.」——复现时不可假定「future 严格晚于当前步」。
- 报「用了 HER」写四件：off-policy 基算法 / 采样策略（future|final|episode）/ n_sampled_goal / 目标重算用的 `compute_reward()` 是否可用。

## 独点3：隐式课程 + 样本效率，边界是 off-policy 与目标可重标

- arXiv 原文 "may be seen as a form of implicit curriculum"：从已达成目标里由易到难自然铺开，不需人工设计课程（与 §三十一 课程学习的 scoring/pacing 显式旋钮正交）。
- "It can be combined with an arbitrary off-policy RL algorithm" ⇒ 硬前提是 off-policy（可复用旧轨迹重标）；on-policy 每步样本用完即弃，无 replay 可重标。
- 消融："Our ablation studies show that Hindsight Experience Replay is a crucial ingredient which makes training possible in these challenging environments." ⇒ 二元稀疏奖励下不是锦上添花是必需件。
- 边界：目标必须可参数化且可事后判定达成（dict goal + compute_reward）；无目标概念的任务不适用；重标不修 reward hacking（§r823B 分工）、不修离线分布偏移（§r815B CQL 分工）、不保证 sim-to-real（原文只证三个操作任务可迁实体机器人）。

## 判非与落地

- 全库 0 机制专节；豆包自留地 WB 0 落地；按「增＝加厚现有」0 新建。
- 不覆盖：显式课程学习（§三十一）、内在奖励（§r823B RND / §三十 PBRS）、离线 RL（§r815B CQL）、奖励塑形定理（§三十）。
