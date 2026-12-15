# r1357B · SimPO 简单偏好优化（无参考模型奖励）（AI · 2026-12-15 实拉）

> 全文支撑 SKILL.md §r1357B。来源：arXiv:2405.14734 v1 PDF（arxiv.org/pdf/2405.14734v1）+ NeurIPS 2024 proceedings PDF（proceedings.nips.cc，e099c1c9699814af0be873a175361713）+ alphaXiv 中英（alphaxiv.org/zh/abs/2405.14734v1 与 /zh/overview/2405.14734）+ GitHub llm-casefile L2-27（aiwonderland/llm-casefile），多域逐字，均 2026-12-15。

## 一、洞察/根因（独点1）

DPO 隐式奖励是策略与参考模型的对数比 `β log(πθ(y|x)/πref(y|x))`。SimPO 论文逐字指出它**不是生成时用来排序候选的分数**：`In DPO, for any triple (x, y_w, y_l), satisfying the reward ranking r(x,y_w) > r(x,y_l) does not necessarily mean that the likelihood ranking pθ(y_w|x) > pθ(y_l|x) is met. In fact, only roughly 50% of the triples from a held-out set satisfy this condition when trained with DPO (see Figure 4b).`

SimPO 的解法：把奖励换成与生成指标对齐的**长度归一化平均对数概率**（论文 Eq.4）：
`r_SimPO(x,y) = β/|y| · log πθ(y|x) = β/|y| · Σ_{i=1}^{|y|} log πθ(y_i|x,y_<i)`
其中 β 控制奖励差缩放。逐字 `we find that normalizing the reward with response lengths is crucial; removing the length normalization term from the reward formulation results in a bias toward generating longer but lower-quality sequences`。此形式直接消除 reference model → memory/compute 效率提升。

判据：报 SimPO 必说「对齐生成指标」这层动机，不能只说「去掉 ref model」——去掉 ref 是结果，对齐 generation metric 才是设计理由。

## 二、目标：长度归一化 + 目标边距，缺一不可（独点2）

Bradley-Terry 目标加目标奖励边距 γ>0（论文 Eq.5）：
`p(y_w ≻ y_l | x) = σ(r(x,y_w) − r(x,y_l) − γ)`
要求获胜响应奖励至少高出 γ。边距影响泛化（引用分类 margin 文献）；偏好优化里两类=同一输入的赢/输响应。逐字 `generation quality initially improves with an increasing target margin but degrades when the margin becomes too large (§4.3)`。

最终目标（论文 Eq.6）：
`L_SimPO(πθ) = −E_(x,y_w,y_l)~D [ log σ( β/|y_w|·logπθ(y_w|x) − β/|y_l|·logπθ(y_l|x) − γ ) ]`

两件缺一不可：
- 长度归一化：消融去掉后奖励偏向长序列、性能显著下降（alphaXiv 图 3）。
- 目标边距 γ：消融测 0.0/0.8/1.6/2.4，γ=1.6 最佳；过小不能充分区分赢输、过大过度区分牺牲质量（alphaXiv 图 4）。
- β 口径不同：DPO β=0.01 最佳、SimPO β=2.0 最佳（图 5），反映两法缩放需求不同。

与 IPO 的关系：论文逐字 `One of DPO's variants, IPO, also formulates a target reward margin similar to SimPO. However, its full objective is not as effective as SimPO (§4.1).` 即只有 margin 不足以等价 SimPO，长度归一化那一项是关键差异。

## 三、实证与边界（独点3）

NeurIPS 2024 官方 PDF 摘要逐字：跨 Mistral / Llama 3 / Gemma 2 基础与指令微调模型、AlpacaEval 2 / MT-Bench / Arena-Hard 基准；`SimPO outperforms DPO by up to 6.4 points on AlpacaEval 2 and by up to 7.5 points on Arena-Hard`；最佳模型 Gemma-2-9B-it 达 AlpacaEval 2 **72.4%** length-controlled win rate、Arena-Hard **59.1%**、Chatbot Arena <10B 模型真实用户投票第 1。

alphaXiv 补充：人工成对评估 78.6% 偏爱 SimPO vs 19.6% DPO；效率 训练快 **17.8%**（60 vs 73 分钟）、峰值 GPU 内存少 **10.4%**（69 vs 77GB）——来自消除参考模型。GitHub llm-casefile 口径写「训练快 1.4×、显存省 50%」是该案例文件的另一表述，引用时以原论文 17.8%/10.4% 为准并标明口径。

边界：作者明确 SimPO 在数学推理任务仍面临挑战（偏好优化方法通病）；不写成普适常数。

判据：引用带模型规模与基准名（6.4/7.5 分是「最多」、72.4% 是特定模型）。

## 四、分工与来源

vs §r1355B ORPO（SFT 内 monolithic、odds ratio、也无 ref 但走 SFT 单体）/§r808B DPO（需 reference + SFT 两阶段）/§r797C PPO + §r880B TRPO（在线 RL 要 reward model）/§r815B CQL + §r820B Decision Transformer（离线 RL 非偏好对齐）。三者"无 reference"机理不同：SimPO 靠长度归一化平均对数概率、ORPO 靠 SFT 内加 odds 惩罚、DPO 保留 ref。

触发词：SimPO、2405.14734、reference-free、length-normalized reward、average log probability、target reward margin、Bradley-Terry、AlpacaEval 2、IPO。

来源 URL：https://arxiv.org/pdf/2405.14734v1 ；https://proceedings.nips.cc/paper_files/paper/2024/file/e099c1c9699814af0be873a175361713-Paper-Conference.pdf ；https://www.alphaxiv.org/zh/abs/2405.14734v1 ；https://www.alphaxiv.org/zh/overview/2405.14734 ；https://github.com/aiwonderland/llm-casefile/blob/main/notes/L2-27_SimPO.md 。均 2026-12-15 实拉逐字；PDF 直链本地回退禁用如实登记（用 WebSearch 返回 PDF 摘要正文逐字）。
