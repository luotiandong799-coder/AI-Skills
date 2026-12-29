---
name: agent-evolution
version: 2.48.1
description: 把高价值任务沉淀为 Skill、经验与规则并调度持续进化循环（含任务向量/TIES/DARE/Model Soup 模型合并、CEM 交叉熵优化）。适用：复杂任务收尾总结、可复用流程转 Skill 或设计自治进化机制（把高价值复盘沉淀为技能归本技能，复盘分析本身归 ri-retrospective，不重叠）。不适用：单次故障根因复盘（转 ri-retrospective）或记忆压缩（转 mi-memory）。
license: MIT
metadata:
  layer: meta
  role: 协调器/路由器（不重实现，全部委派给已有技能）
  reuse:
  - meta/personal-ai-os
  - engineering/distill-cat
  - engineering/wb-skill-authoring
  - skills/knowledge-governance
  - engineering/wb-spec-driven
  - engineering/wb-execute-discipline
  - engineering/wb-debug-loop
  - system/skills-security-check
  - agent/agent-guild
module: AI
modules: AI
---

# 智能体能力进化引擎（agent-evolution）

本 Skill 是 **Hermes Agent 式长期进化的常驻协调层**。它不重实现任何能力，而是定义一条「任务后自动进化循环」，并把八大能力逐一路由到已有 Skill。目标：让 WorkBuddy 每完成一次高价值任务，就自动变强一点，同时**保持 Skill 库精简**。

> 最高约束（来自用户原则，优先生效）：**少而精、禁止重复、优先复用、持续进化、结果导向**。本 Skill 自身不存放方法论正文，只做编排与触发。

## 一、八大能力 → 已有技能路由表（优先）（全文见 references/knowledge-base.md）
## 二、持续进化主循环（统一生命周期）（全文见 references/knowledge-base.md）
## 三、任务后自动复盘清单（每次高价值任务）（全文见 references/knowledge-base.md）
## 四、自动沉淀判定（何时生成/更新）（全文见 references/knowledge-base.md）
## 五、工作流记忆写入规范（避免重复询问）（全文见 references/knowledge-base.md）
## 六、前置安全检查（执行前）（全文见 references/knowledge-base.md）
## 七、后置安全检查（执行后）（全文见 references/knowledge-base.md）
## 八、Skill 生命周期治理（保持精简）（全文见 references/knowledge-base.md）
## 九、多入口适配（统一收口）（全文见 references/knowledge-base.md）
## 十、执行原则（常驻，不可被覆盖）（全文见 references/knowledge-base.md）
## 十一、Hooks 五类型 +（全文见 references/knowledge-base.md）
## 十一、策展与执行器是一对耦合件（全文见 references/knowledge-base.md）
## 十二、反思式自我改进：Reflexion（全文见 references/knowledge-base.md）
## 十三、提示进化优化：GEPA /（全文见 references/knowledge-base.md）
## 十四、分层自改进与成熟度阶梯（全文见 references/knowledge-base.md）
## 十五、自适应的「何时改」与「改完怎么算好」：漂移门 + 对照验收（r706A · 全文下沉 `references/r706A_漂移门与对照验收.md`）

## 十六、探索-利用门（r717A · 正文下沉 `references/knowledge-base.md` §r717A，全文 `references/r717A_探索利用门.md`，零丢失）：regret 最小化 ≠ 估计方差最小化，探索预算须随不确定性衰减；延迟奖励/非平稳/相关臂三条件破朴素 bandit。

## 十七、自适应任务执行体的四条边界（全文见 references/knowledge-base.md）
## r945B · 进化五条：三阶段只有深睡（全文见 references/knowledge-base.md）
## 十五、自适应的「何时改」与「改完怎么算好（全文见 references/knowledge-base.md）
## 十六、探索-利用门：regret（全文见 references/knowledge-base.md）
## 十七、序贯检验与随时有效推断（2026）（全文见 references/knowledge-base.md）
## 二十三、安全探索：策略优化时「学的过程」本身要被约束，不只最终策略（r760A 独立实拉 2026-11-17，≥3 独立域一手交叉，3 独点；正文下沉 `references/down_AI_r760A_安全探索.md`，零丢失）


## 二十六、异质性处理效应与因果森林（r772A 独立实拉 2026-11-19，≥2 独立域一手交叉，3 独点；正文下沉 `references/r772A_异质性处理效应与因果森林.md`）：§19 CUPED 估准整体 ATE、§21 SUTVA 管随机化独立，均只给平均效应；本章管「同一处理对不同人效果可能相反、ATE 把异质性平均掉」——ULE+unconfoundedness 下用因果森林估 CATE τ(x)。**独点1** honest splitting（构树/估计集分离）+ 分裂准则最大化处理效应异质性（非最小化 MSE），Wager&Athey JASA2018 证 pointwise consistent + 渐近正态 + 可构造置信区间，无关协变量多时强于最近邻匹配。**独点2** 变体分工：Causal Forest（直接平均诚实树 CATE）/ GRF（梯度分裂+importance weights 进局部矩条件，推广出 unconfoundedness）/ DML（DR efficient score 回归低维 CATE）/ DR-learner（高维 CATE 带 oracle 误差上界）/ mcf（多处理、CATE 的 MSE 找分裂），选型先对「统计推断/内部一致/新数据仅凭协变量预测」三性质表。**独点3** τ(x) 是条件平均非 ITE、依赖 unconfoundedness、pointwise 尾部方差大；输出 CATE+置信区间作差异化决策输入层，接 §十五 VOI 判「该 subgroup 再收集信息值不值」、§二十深不确定准则处理区间跨 0。判重：causal forest/因果森林/CATE/DML/GRF 全库本体 0；与 §19/§21/§25 分工不并存，豆包自留地 WB 0 落地。**三独立域逐字来源 + 判非全段见下沉文件。**

## 二十七、Hyperband：固定预算下的多保真资源分配（r776A 独立实拉 2026-11-19，≥2 独立域一手交叉，3 独点；正文下沉 `references/r776A_Hyperband多保真资源分配.md`）：§16 bandit 管「在线自适应怎么分试验预算以最小 regret」，本章管「一次性超参搜索怎么把有限训练预算在候选间重分配」，同用 bandit 语言但目标与部署形态不同。**独点1** 把 HPO 写成 pure-exploration non-stochastic infinite-armed bandit，预算（迭代/样本/特征）分配给随机采样配置，靠 adaptive resource allocation + early-stopping 加速随机搜索（JMLR 2018 报 order-of-magnitude speedup）。**独点2** Successive Halving 的两难是候选数 K 与单候选预算 B/n 不能同时最大：K 大 budget 小会早停误杀慢热候选、K 小会把资源浪费在差配置；envelope 宽度与终损间距决定何时可区分，故首轮预算不是越小越好。**独点3** Hyperband 用 bracket 网格枚举多组 (K,b) 把两难交给预算自动扫（s_max=⌊log_η R⌋, B=(s_max+1)R, K=⌈Bη^s/(R(s+1))⌉, b=Rη^{-s}；s=s_max 最激进、s=0 即随机搜索），用户只给最短检查时间与最长 deadline；但 bracket 相互独立、下个 bracket 仍随机采样浪费前序信息，BOHB 用 TPE 补。判重：Hyperband/successive halving 本体 0（§19 判非句自我登记除外）；豆包自留地 WB 0 落地。**三独立域逐字来源 + 判非全段见下沉文件。**

## 二十八、贝叶斯优化：评估很贵时，用代理模型决定「下一个试哪个配置」（r780A 独立实拉 2026-11-20，≥3 独立域一手交叉，3 独点；正文下沉 `references/r780A_贝叶斯优化与采集函数.md`）：§27 Hyperband 管「固定预算怎么在随机候选间重分配训练资源」，本章管「每次评估都很贵、无法求导时，用历史观测建概率代理并主动选下一个评估点」——一个改资源分配、一个改选点方式，可叠加不合并。**独点1** BO=概率代理+采集函数两段式，适用「黑盒/昂贵/有噪/无梯度」；GP 后验给 μ（均值）与 σ（不确定性），采集函数把两者合成选点准则，目的是「不陷进第一个局部最优」；GP 精确推断 O(n³) 且观测数通常只在数十到数百，n 上千即失去便宜前提。**独点2** EI/PI/UCB 三种采集函数是同一权衡的不同旋钮：EI 无额外参数、PI 由 ξ 从利用推向探索、UCB 由 κ 增大探索；三者流行的真原因是可微、易算、能用 L-BFGS-B 直接最大化；LCB 是把「纯探索的 σ」repurpose 成 μ−κσ。报告「用了 BO」须写代理/采集函数/旋钮值/当前最优定义四件。**独点3** 解析采集函数只对顺序单点有效，并行批/异步下 intractable，须换 Monte Carlo 采集（reparameterization + Cholesky 下三角 L + 随机优化器 Adam），异步把 pending points 当 fixed 处理；三类扩展 multi-fidelity（便宜近似加速）/batch（并行机会）/高维（降维或结构核）各有存在理由。判重：BO 本体全库 0 专节（豆包自留地 DSPy MIPROv2 一句 WB 0 落地；§16 bandit 最小 regret 异命题）⇒「优＝加厚现有」。**三独立域逐字来源 + 判非全段见下沉文件。**

## 二十九、元学习 / MAML：学的是「几步就能适配新任务」的初始化，不是单任务最优权重（r784A 独立实拉 2026-11-20，≥2 独立域一手交叉，3 独点；正文下沉 `references/r784A_元学习MAML.md`）：§24 持续学习管「别忘旧任务」、§27/§28 管「搜索怎么分配/选点」，本章管「跨任务学一个对梯度敏感、少量样本即可适配的初始化」。**独点1** 双层优化=内循环 `θ'=θ−α∇L_T(D_tr)` 支持集适配 + 外循环 `min_θ ΣL_T(θ',D_te)` 穿过内循环反传，目标是把 θ 放在梯度下降特别有效的区域；须声明任务分布/内外学习率/内步数三件。**独点2** 二阶导是代价核心；FOMAML 丢二阶近乎不掉性能、Reptile 不穿优化只把初始化朝适配后参数推、Meta-SGD 连逐参学习率一起学——同一目标的不同「过不过二阶/学不学逐参」旋钮。**独点3** 与迁移学习（为单一源任务优化）不同、需任务共享结构前提；任务太杂/分布太窄 meta-overfit，简单微调基线可追平 ⇒ 启用前先验任务共享性。判重：MAML/元学习/learn-to-learn 本体全库 0（artifact-verification 命中 RATED 在线 bandit 重排，异命题）。**两独立域逐字来源 + 判非全段见下沉文件**（WebFetch 200 全文：aiwiki + wikiprompt；arxiv 1707.02937 ID 抓错弃用如实登记）。

## 三十、基于势函数的奖励塑形：加中间奖励而不改变最优策略（r788A 独立实拉 2026-11-22，≥2 独立域一手交叉，3 独点；正文下沉 `references/r788A_基于势函数的奖励塑形.md`）：§23 安全探索管「学的过程受约束」、§28/§29 管「评估很贵/跨任务怎么学」，本章管「稀疏奖励下加中间奖励，怎样保证不改原本最优策略」。**独点1** Ng/Harada/Russell 1999 定理：势函数 Φ 有界但任意，塑形项 F(s,s′)=γΦ(s′)−Φ(s) 使 V~*=V*−Φ、Q~*=Q*−Φ 故最优策略不变；沿轨迹折扣求和望远镜抵消只剩 −Φ(s0)+γTΦ(sT)、终态势能为 0 时退化成只与起点有关的常数，策略序不变；非此形式的附加项会改最优策略（抓取奖励被反复抓取—松开刷分、悬停不拉抽屉）。**独点2** 定理不给「首选 Φ」：取 Φ=V* 时贪心即时塑形奖励即最优但 V* 未知；距离势 Φ=−d(s,goal)、γ=1 ⇒ F=d(s)−d(s′)；Wiewiora 2003 证 PBRS 等价于 Q 值初始化（Q-learning/Sarsa），Dynamic PBRS（Devlin & Kudenko 2012）势函数随 MDP 时间步变仍收敛，BSRS 是 MDP 步固定但训练步变——两个「动态」含义不同须分清。**独点3** PBRS 只保策略不变不保学得更快更稳，写不出势函数（「这段对话进展如何」）时不适用；线性变换 r′=pr+q(p>0) 也保策略不变但 indefinite horizon 下 q 大正/负诱发放弃或循环；与 §16 bandit 目标函数分裂、§23 安全规格独立分工，判重全库本体 0，豆包自留地 WB 0 落地。**两独立域逐字来源 + 判非全段见下沉文件**（WebFetch 200 全文：arXiv2501.00989 + Walking Labs 中文教程；growbotics/AAAI/ICAPS 交叉快照）。

## 三十一、课程学习：同一批数据按什么顺序喂，也是自适应旋钮（r792B 独立实拉 2026-11-22，≥2 独立域一手交叉，3 独点；正文下沉 `references/r792B_课程学习.md`）：§27/§28/§29/§30 管预算/选点/跨任务初始化/奖励塑形，本章管「单任务内数据顺序」。**独点1** 一门课程 = scoring function（人工先验/教师置信度/自身 loss 三路定难度）+ pacing function（难样本进池速度）；自步学习用当前 loss 自构课程免教师，但阈值升太慢会锁死难样本成反馈环（JMLR 逐字过拟合/不稳定 + TheoremPath 反馈环）。**独点2** 全局难度（最优假设处的 loss）vs 局部难度（当前假设处的 loss）解开「课程 vs 难例挖掘」矛盾：课程按外在全局难度排、同时不在对当前假设太易的样本上浪费时间；收敛率随全局难度单调降、随固定全局下的局部难度单调升；hard mining/boosting 降梯度方差、课程找好 basin，解不同问题非互斥。**独点3** 收益比直觉少（Wu/Dyer/Neyshabur 数千次训练：标准图像基准上随机增长池追平易到难，只在预算受限/标签有噪时明显获益）；窄课程烤进 shortcut；RL 晋升规则须多迭代平均+换关后等待+低失败率与长 episode 双条件，单迭代规则被噪声带跑。与 continual/active/transfer learning 分工：那些改任务或标签，课程只重排单一固定任务数据。判重：课程学习/self-paced/scoring/pacing 全库本体 0，豆包自留地 WB 0 落地。**三独立域逐字来源 + 判非全段见下沉文件。**

















## 下沉批次 r9007–r9023（共 17 条：r9023、r9022、r9021、r9020、r9019、r9018、r9017、r9016、r9015、r9014、r9013、r9012、r9011、r9010、r9009、r9008、r9007，原文已下沉 references/knowledge-base.md 同名节，零丢失）
## 下沉批次（r9001，共 1 节，KB-only）（全文见 references/knowledge-base.md）
## r1117C · 多 agent 进化：档案库 + 双模型分工 + 可验证适应度 + 变异多样性（全文下沉 `references/r1117C_多agent进化全文.md`，零丢失）
## r1150C · 意图分三档（全文见 references/knowledge-base.md）
## r898B · HER 事后经验回放（全文见 references/knowledge-base.md）
## r900B · IRL 逆强化学习：从演示反推奖励，奖励不唯一是本质困难（正文下沉 `references/r900B_IRL逆强化学习.md`，零丢失）
## r902B · DDPG 确定性策略梯度（全文见 references/knowledge-base.md）
## r904B · MAP-Elites（全文见 references/knowledge-base.md）
## r906B · 进化策略 ES（全文见 references/knowledge-base.md）
## r908B · MCTS / UCT（全文见 references/knowledge-base.md）
## r1219K · 内在动机（全文见 references/knowledge-base.md）
## r1221B · Diffusion（全文见 references/knowledge-base.md）
## r1223B · AWAC（全文见 references/knowledge-base.md）
## r1242B · NoisyNet（全文见 references/knowledge-base.md）
## r1244C-3 · 跨宿主技能分发：按"适配后字节"判漂移，写前全目标预检（2026-12-11 实拉；全文见 `references/r1244C3_跨宿主技能分发.md`，零丢失）


## r1244B+1 · PER（全文见 references/knowledge-base.md）
## r1250B · Dyna-Q /（全文见 references/knowledge-base.md）
## r1268C-1 两级递归自改进（全文见 references/knowledge-base.md）
## r1273B · Ape-X（全文见 references/knowledge-base.md）
## r1277B · R2D2（全文见 references/knowledge-base.md）
## r1281B · SIL 自我模仿学习（全文见 references/knowledge-base.md）
## r1321B · EfficientZero（正文下沉 `references/r1321B_EfficientZero样本高效模型规划.md`，零丢失）：MuZero 之上三点(自监督时序一致 SimSiam/端到端 value prefix/模型修正 off-policy 价值)把视觉 RL 样本效率压到 1/500；100k/400k 与 200M 帧口径不可横比。

## r1325B · Rainbow（全文见 references/knowledge-base.md）
## r1347C-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1455 正文预算下沉）
## r1351B · MADDPG（正文下沉 `references/r1351B_MADDPG多智能体确定性策略梯度.md`，零丢失）：CTDE 训练看全局 critic、执行只看本地 actor，非平稳性动机 + 联合动作 critic 只对自身 a_i 求梯度。

## r1355B · ORPO 比值比偏好优化（全文见 `references/r1355B_ORPO比值比偏好优化.md`；正文 r1455 下沉，KB 同名小节保留全文）
## r1357B · SimPO 无参考偏好优化（全文见 `references/r1357B_SimPO无参考偏好优化.md`；正文 r1455 下沉，KB 同名小节保留全文）
## §r1378K · OPRO 大语言模型作为优化器（AI · 2026-12-16 实拉，≥2 独立域一手，3 独点；全文见 `references/r1378K_OPRO大语言模型优化器.md`）（3 独点全文见上方 ref，内容零丢失；本行仅留路由）
## §r1412B · MAE 掩码自编码器：高掩码率+非对称编解码+只算被遮像素（AI · 2026-12-18 实拉，arXiv:2111.06377 + HF ViTMAE 官方文档 + DOCSAID/Mentra + CVPR2022 ≥4 独立域逐字，3 独点；全文见 `references/r1412B_MAE掩码自编码.md`）（3 独点全文见上方 ref，内容零丢失；本行仅留路由）

## r1455B · KTO 前景理论对齐（正文下沉 `references/r1455B_KTO前景理论对齐.md`，r1491 正文预算下沉，零丢失；摘要：HALO 家族无普适最优损失、KTO 用单条二元好坏信号+损失厌恶最大化生成效用、成对标注成本 5–10 倍、KL 项仍在、低噪声偏好 DPO 更优）


## r1455A · 自进化技能要过七道硬门（全文见 references/knowledge-base.md）
## r1455C · PDO 对决（全文见 references/knowledge-base.md）
## §r1485C · CMA-ES：按排名自适应的连续黑盒优化（AI · 2026-12-20 实拉，Hansen2016tutorial+INRIA PPSN2024+Omnipedia+HumpDay ≥4 独立域一手，3 独点；全文 `references/r1485C_CMA-ES.md`）（本行仅留路由，内容零丢失）

## §r1488B · 神经架构搜索（全文见 references/knowledge-base.md）
## §r1489L · LoRA：冻结主干、只训低秩旁路（AI · 2026-12-20 实拉，Hu2021/Papers+DecodeAI+TheoremPath+EngineersOfAI+PraveenTN ≥5 独立域一手；全文 `references/r1489L_LoRA低秩适应.md`）（本行仅留路由，内容零丢失）

## §r1490B · Hedge /（全文见 references/knowledge-base.md）
## §r1491B · 投机解码 Speculative Decoding：草稿-验证-拒绝采样，访存墙下无损加速（AI · 2026-12-21 实拉，≥6 独立域一手；全文 `references/r1491B_投机解码.md`）（本行仅留路由，内容零丢失）

## §r1491A · 机器生成的语义包出厂（全文见 references/knowledge-base.md）
## r1492C-3 · 经验库按"域"分区且只读更早条目（来源：`harness2/docs/EXPERIMENTS.md` SHA `bd52e150`，2026-12-21 r1492C 实拉；全文 `references/r1492C-3_经验库分域与只读更早.md`）（本行仅留路由，内容零丢失）

## §r1534B · 测试时训练 TTT：把测试样本/上下文变成一次自监督更新（AI · 2026-12-22 实拉，ICML 2020/2025/2026 + arXiv:1909.13231 + PMLR v267 + 网易/硅星人 ≥5 独立域一手；全文 `references/r1534B_测试时训练TTT.md` 与 `references/knowledge-base.md` 同名小节，r1536 正文预算下沉，零丢失）
## §r1536B · 稀疏自编码器 SAE：用字典学习把叠加的多义激活拆成单义特征（AI · 2026-12-22 实拉，Anthropic Scaling Monosemanticity + arXiv:2605.29358 + EMNLP 2025 Findings SAE Survey + MLQ + Vivarium + GitHub 汇编 ≥5 独立域一手；全文 `references/r1536B_稀疏自编码器SAE.md` 与 `references/knowledge-base.md` 同名小节，r1537 正文预算下沉，零丢失）
## §r1537B · 模型合并 Model Merging：零训练成本的同源能力组合（AI · 2026-12-22 实拉，≥8 独立域一手；全文 `references/r1537B_模型合并ModelMerging.md` 与 `references/knowledge-base.md` 同名小节，r1554 正文预算下沉，零丢失）

## §r1554B · 知识蒸馏（全文见 references/knowledge-base.md）
## §r1561B · 正文已下沉（全文见 `references/r1561B_机器遗忘.md` 与 `references/knowledge-base.md` §r1561B；零丢失，保留路由不掉链）
## r1563B · 正文已下沉（全文见 `references/r1563B_镜像下降与在线凸优化.md` 与 `references/knowledge-base.md` §r1563B；零丢失，保留路由不掉链）
## r1575A · 正文已下沉（全文见 `references/r1575A_模拟退火.md` 与 `references/knowledge-base.md` §r1575A；零丢失，保留路由不掉链）

## r1588B · 正文已下沉（全文见 `references/r1588B_领域适应.md` 与 `references/knowledge-base.md` §r1588B；零丢失，保留路由不掉链）

## r1601C · 正文已下沉（全文见 `references/kb/004.md` 与 `references/knowledge-base.md` §r1601C；零丢失，保留路由不掉链）
## r1621B-1 · 正文已下沉（全文见 `references/kb/004.md` 与 `references/knowledge-base.md` §r1621B-1；零丢失，保留路由不掉链）
## r1623B-1 · 正文已下沉（全文见 `references/kb/004.md` 与 `references/r1623B_蚁群系统与ACS.md`；零丢失，保留路由不掉链）

## r1625B-1 · 正文已下沉（全文见 `references/kb/004.md` 与 `references/r1625B_交叉熵方法CEM.md`；零丢失，保留路由不掉链）

## r1627B-1 · 正文已下沉（全文见 `references/r1627B_FunSearch程序进化搜索.md` 与 `references/knowledge-base.md` §r1627B-1；零丢失，保留路由不掉链）

## r1633B-1 · 新颖性搜索（全文见 references/knowledge-base.md）
## r1635B-1 · 差分进化 DE（全文见 references/knowledge-base.md）
