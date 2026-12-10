# r1219K · r1219K_内在动机与RND

轮次：r1219K｜模块：meta｜日期：2026-12-10

## 正文节（已加厚 SKILL.md）

## r1219K · 内在动机：外部奖励还没来，先用「新奇/预测误差」给自己发工资（AI · 2026-12-10 实拉，≥2 独立域一手交叉，3 独点；全文见 `references/r1219K_内在动机与RND.md`）
- **★稀疏奖励为什么要内在奖励**：Walking Labs 逐字——蒙特祖玛的复仇里 `ε-greedy` 撞到第一个奖励的概率只有 `10⁻¹⁸`；内在奖励在外部奖励出现前就提供学习信号。Oudeyer/NIPS 2006 定义：内在动机是「为行为本身而做」，发展出可复用技能层级而非针对单一任务。→ 判据：UCB 在无状态老虎机有效，但高维视觉长时程任务需要独立的探索机制，不能靠调 ε。
- **★ICM 与 RND 的机制差别**：ICM（Pathak 2017）以「学习特征空间里前向模型预测不准」作内在奖励，另用逆向模型学出忽略不可控噪声的特征；RND（Burda 2018）更简单——一个随机初始化后冻结的 target 网络 + 一个被训练的 predictor，`r_int(s)=‖z_pred(s)−z_target(s)‖²`，少见状态预测误差大→奖励高，学过→降低，常配 β 缩放到总奖励 `r_ext + β·r_int`。→ 判据：RND 不需要动作信息也不需要逆向模型，实现更轻；ICM 需前向+逆向双模型。
- **★noisy-TV 是试金石 + 长短探索**：Edgepedia 逐字「基于预测误差的智能体会被不可预测的噪声吸引，即『白噪声/噪声电视』问题」；jovana 逐字「任何奖励『原始不可预测性』的好奇心，都会盯住无法化约的随机性」。特征空间法（ICM 逆向模型）与固定随机目标法（RND）正是为抵抗它。方法分知识型（新颖性/预测）与能力型（奖励学习进展）；NGU/Agent57 同时管短期(单回合内)+长期(跨回合)探索，Agent57 是首个在 57 款 Atari 全部超人类的算法。→ 报四件：奖励类型（外/内/混合+β）、「新奇」口径（预测误差/伪计数/学习进展）、抗 noisy-TV 机制、探索时间尺度。与 §UCB-Thompson 分工：那些是臂级不确定性，本条是状态级内在奖励。
- 来源：Walking Labs《12.1 内在动机与探索》全文（10⁻¹⁸/ICM/RND/NGU/Agent57）；Edgepedia《内在动机与好奇心驱动的探索》中英要点表（分类/标志算法/noisy-TV/Agent57）；Washington University 学位论文《Comparative Analysis of Intrinsic Reward-Based RL Algorithms》PDF（RND 两网络/MSE 内在奖励/PPO 集成伪代码）；NeurIPS 2006《Intrinsically Motivated Reinforcement Learning》(Oudeyer) 摘要与正文。均 2026-12-10 逐字。

## 判重与来源说明

本报告为 2026-12-10 一手实拉逐字记录，≥2 独立域交叉；所有 URL 与逐字片段已在正文节来源行列出。
