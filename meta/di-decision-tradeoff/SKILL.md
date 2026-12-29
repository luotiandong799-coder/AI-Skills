---
name: di-decision-tradeoff
description: 面向 ≥2 个可行方案做结构化权衡：加权矩阵、等值互换（Even Swaps）、Pros&Cons、Pre-Mortem、机会成本、ICE/RICE 与最优停止/37% 法则。适用：帮我选、对比方案、排优先级（不替用户拍需授权的重大决定）。不适用：单论断因果/真伪分析（转 ti-critical-reasoning）或概率预测（转 pdi-forecasting）。
module: DI
modules: DI,TI
version: 1.54.0
---

# DI · 决策权衡分析（Decision Intelligence）

> 本技能是 Personal AI OS 13 模块中 **DI（决策智能）** 的唯一载体。TI 负责"想明白"，DI 负责"在多方案中作合理选择"。
> 方法论实拉自社区技能（2026-11-07 实拉）：`skillmd.ai/skills/decision-matrix-1`、`ruleskill.com/skills/iflytek/decision-matrix`、`hub.decision.ai/skills/nickcrew/decision-maker`、`github.com/alivirgo/Major-AI-Skills`（pros-and-cons-table）。

## 一、何时用
- 存在 ≥2 个可行选项，需要权衡（技术选型 / 架构 / 供应商 / 路线）。
- 需要对一批事项排优先级（功能 / 想法 / 实验）。
- 用户明确说"帮我选 / 对比 / 排优先级 / 该不该做"。
- **不适用**：低风险可逆的日常小事、需要执业资质的结论（医疗/法律/金融重大）、危机即时处置、数据完全不可得。

## 二、框架库（按场景选）

| 框架 | 适用 | 输出 |
|---|---|---|
| **加权决策矩阵（Pugh）** | 多选项 × 多标准 | 加权总分表 + 推荐 |
| **等值互换（Even Swaps）** | 少数方案 × 多目标，要逐步解释“赢在哪” | 逐次交换 + 消去目标/方案（不产生总分） |
| **加权 Pros&Cons** | 快速二元抉择 | 两栏带权重评分 |
| **Pre-Mortem** | 高风险、需风险压力测试 | 失败模式清单 + 缓解 |
| **机会成本框架** | 两个都好、二选一 | 得/失/后悔测试 |
| **ICE** | 多事项快速排序 | Impact×Confidence×Ease |
| **RICE** |  backlog/功能优先级 | Reach×Impact×Confidence÷Effort |
| **Eisenhower** | 任务分诊 | 紧迫×重要 2×2 |
| **单向/双向门（贝索斯）** | 判断可逆性 | Type1 不可逆 / Type2 可逆 |

## 三、标准流程

1. **澄清决策**：一句话陈述决策 + 成功标准 + 截止时间。
2. **枚举选项**：列全所有现实选项，含"什么都不做 / 延后"。2–6 个为宜。
3. **选框架**：二元→Pros&Cons；多标准→加权矩阵；排序→ICE/RICE；风险→Pre-Mortem；分诊→Eisenhower。
4. **定标准（加权矩阵）**：列 3–5 条最关键标准（帕累托，>5 条增噪）；**权重由用户定**（防 AI 偏见）；含"切换成本/锁定风险"。
5. **打分**：每选项每标准 1–10 整数；总分 = Σ(分×权重)。
6. **检验假设**：看最强项、不确定性、不可谈判项、可逆性。
7. **输出**：推荐 + 依据 + 可能推翻结论的新信息。

## 四、硬护栏（实拉共识）

- **权重必须由用户确认**后才能打分（防 AI 操纵权重保其偏好）。
- **绝不编造**缺失的成本/概率/约束/偏好；标"估计/未知"。
- 高利害决策：框架只用于"组织问题与权衡"，**不当专业建议或最终结论**；引导用户核实事实并咨询有资质方。
- 分数非客观真理，是"用户已声明偏好的透明表达"——明确标注。
- 决策边界：DI 不替代 TI 分析，不擅自替用户作需授权的重大决定。

## 五、与 OS 协作

- 输出结构化方案对比 → 交给 **EI** 生成执行计划。
- 多 Agent 协作决策 → 委托 `agent-guild` 做收件箱交接。
- 决策记录 → **MI** 沉淀为"已验证经验"。

## 六、MCDA 形式化（加权 / AHP / TOPSIS + 敏感性）

> 加权决策矩阵的严谨版：把"拍分"升级为可审计的多准则决策分析（MCDA）。2026-11-07 实拉。
**① 加权和与归一化**
- 综合值 `V(a)=Σ wᵢ·sᵢ(a)`，权重归一 `Σwᵢ=1, wᵢ≥0`。
- 效益型归一 `s=(x−min)/(max−min)`；成本型反向 `s=(max−x)/(max−min)`——方向反了结论必错。

**② AHP 定权重（防"拍脑袋定权"）**
- 成对比较矩阵 A：`aᵢⱼ=1/aⱼᵢ, aᵢᵢ=1`；取主特征向量为权重。
- **一致性比率 CR** 必须算：常规阈值 CR<0.1；选项多、矩阵大时可放宽（实拉案例用到 0.2）。CR 超标=判断自相矛盾，须重填。

**③ 聚合方式（按需）**
- 加权和（补偿型，最常用）/ TOPSIS（正负理想解距离，`Pᵢ=Sᵢ⁻/(Sᵢ⁺+Sᵢ⁻)`，越近 1 越优）/ 超排序 outranking（PROMETHEE/VIKOR 概念：允许"不可补偿"）。
- 超排序可用一致性指数 `C(a,b)=Σ_{i:sᵢ(a)≥sᵢ(b)} wᵢ` 表达"a 在多大权重上不劣于 b"。

**④ 敏感性分析（必做，否则结论不稳）**
- **OAT（一次一因素）**：目标权重 0%→100%，其余等比缩放保和=1，观察排名反转点 → 画 tornado 图看哪条标准最撼动结论。
- **阈值分析**：找出使 top 选项发生 rank reversal 的权重临界值（安全边界）。
- **全局敏感性**：蒙特卡洛/狄利克雷 bootstrap 抽样上千组权重向量，算**排名稳定性** `RS(a)=P(a 排第一)`；高 RS=稳健，低 RS=靠权重假设撑着。
- **情景分析**：预设若干权重方案（"成本优先" vs "质量优先"），看结论是否随立场翻转。
- **判读铁律**：MCDA 排名是**条件性**的——依赖标准/权重/归一化/聚合规则/不确定性假设。输出须分开"稳健 top"与"边缘候选"，并声明在什么权重变化下结论会变。

## r1219B · Cynefin 五域：先判「这是哪类因果」，再决定用最佳实践还是做实验（DI · 2026-12-10 实拉，≥2 独立域一手交叉，3 独点；全文见 `references/r1219B_Cynefin框架.md`）
- **★五域 × 五套做法，先分域再选法**：Snowden 1999 提出（Kurtz & Snowden 2003 / Snowden & Boone 2007 HBR）。WUR Tool 21 逐字：Obvious「Sense–Categorise–Respond」用 best practice；Complicated「Sense–Analyze–Respond」需专家分析用 good practice；Complex「Probe–Sense–Respond」因果只能事后回看、用 emergent practice；Chaotic「Act–Sense–Respond」先行动恢复秩序、发现 novel practice；Disorder 是不知属哪域、人们退回舒适区。→ 判据：把 Complex 当 Obvious 硬套最佳实践必败——复杂域没有可复制的最优解。
- **★简单与混乱之间是悬崖**：WUR 逐字「the boundary between obvious and chaotic is seen as a catastrophic one: complacency leads to failure」。Obvious 域的自满会顺时针滑入 Chaotic。→ 判据：越是「一直很顺」的流程越要留异议反馈口，否则顺境本身就是风险源。
- **★同一问题分域处理 + 复杂域靠安全失败实验**：「Usually, parts of the problem belong to different domains: which parts belong where?」（WUR）；复杂域要 probe——「experimentally test out a range of interventions to see which ones work or fail」再放大。→ 报四件：问题各落在哪域、该域对应哪套动作、是否允许失败的探针、是否有 ORDER 让混乱回到复杂。与 §决策矩阵/§情景分析分工：那些在既定域内权衡，本条决定「用不用权衡框架」。
- 来源：WUR e-depot《Tool 21: Cynefin Framework》全文（五域定义/悬崖/分步指南/著录 Kurtz2003 & SnowdenBoone2007 HBR）；MBA 智库百科《Cynefin框架》简繁双页（五场景/深蓝比喻/自满转化）；清华大学出版社《共创的大背景》PDF（四决策场景+失序域）；百度百科《Cynefin框架》。均 2026-12-10 逐字。

> 学习轮/来源条目共 47 节，原文已整段下沉 `references/knowledge-base.md`（按 `rXXXX` 或关键词检索）；正文只保留常驻操作手册。

## r1283C-3 · 设计阶段改成「一次出 3–5 个候选、人只判断」：判断成本远低于创作成本，决策上下文必须进代码库（来源：Dify Blog《Software Engineering: Divide and Converge》`https://dify.ai/blog/software-engineering-divide-and-converge`，2026-12-13 r1283C 实拉 21,912 字符；逐串命中 `three to five or more candidate solutions simultaneously` / `human role shifts from "creating from scratch" to "judging and selecting from candidates."` / `the cost of judgment is far lower than the cost of creation` / `trapped in mockup files -- they become part of the codebase` / `Context must not be lost; losing it creates an information gap` / `Designing a pipeline and working on a pipeline are two entirely different things`；全库 `创作成本` 0、`候选再选` 0）

- **★一个决策点，一次给 3–5 个候选，人只做判断**：原文把 LLM 的作用说成改变决策的成本结构——「for a single problem, have the LLM generate `three to five or more candidate solutions simultaneously`」，随即 `human role shifts from "creating from scratch" to "judging and selecting from candidates."`，因为 `the cost of judgment is far lower than the cost of creation`。→ 判据：凡是「要做一个选择」的任务（选方案/选文案/选版式），先把候选一次性铺开再让人挑，别让人从零想一个；铺候选的边际成本几乎为零，而让人创作的成本很高。
- **★决策产物要落进「会被继续使用的地方」，不能停在草稿**：选中之后组件级原型可直接并入整体原型甚至直通前端工程，于是 `trapped in mockup files -- they become part of the codebase` 的问题消失。→ 判据：设计结论的归宿不是评审文档，而是下游真正消费它的产物（代码、模板、配置）；如果结论只能停在一次性文档里，等于没决策。
- **★被选与未被选的依据都是下游输入，丢了就是信息缺口**：过程里产生的全部上下文——为什么 B 优于 A、哪些交互模式被否、哪些视觉判断背后有产品逻辑——都要留；原文 `Context must not be lost; losing it creates an information gap.`。→ 判据：每个候选都记「选/不选 + 一句理由」并随产物一起交付；只留最终稿会让下游反复重推同一层判断。
- **★自动化程度越高，要审的越是「流水线本身」**：原文点明 `Designing a pipeline and working on a pipeline are two entirely different things.`——DevOps 解决的是「工程师看不见生产环境」，AI 时代的新问题是「整条流水线高度自动化后，怎么保证流水线设计正确」。→ 判据：当产出已经由 agent 批量生成，人的评审重心从「逐件检查产物」移到「检查分工、节点边界、反馈环是否设对」；仍在逐件抠产物，说明审错了层。
- **与既有条分工**：`r1219B` Cynefin 管「这是哪类因果、该用最佳实践还是做实验」，`improve-codebase-architecture` 里的 ADR 条管「被否决候选怎么存档」；本条管**设计阶段的工作模式与判断成本结构**（多候选铺开、判断代替创作、上下文随产物走、审流水线而非审产物），重叠约 30%。全库 `创作成本`/`候选再选` 0 命中。
- **提升层**：工作流（设计决策流程：多候选 → 判断 → 上下文随产物）／可复用 Skill（候选清单模板：候选/理由/否决原因/归宿）。触发词：three to five candidates、judging vs creating、cost of judgment、design decisions in codebase、context must not be lost、design the pipeline。

## §r1378B · 贝叶斯决策与期望效用 Bayesian Decision Theory（DI · 2026-12-16 实拉，≥2 独立域一手，3 独点；全文见 `references/r1378B_贝叶斯决策与期望效用.md`）

- **独点1 · ** 决策=后验信念×效用/损失函数→最大化期望效用（最小化期望损失）。损失函数把价值判断显式化可审视（假阴性损失 10 vs 假阳性 1），而非注入模糊主观性；MED 例：后验患病 27% 时『治疗』EU=P(患病)×U(治病人)+P(未患)×U(治健康人)，与不治疗比大小即最优——最优指在已知信息与既定价值下最好的赌注，不保证结果。
- **独点2 · ** 三类统计推断只是决策空间不同：点估计 D=Θ、集估计 D=Θ 的子集族、假设检验 D={接受,拒绝}；平方损失 L(a,θ)=(a−θ)² 的后验期望损失最小者=后验均值；检验损失 ℓ01=II 类错、ℓ10=I 类错。
- **独点3 · ** ★信息是可量化商品（VoI）：后验信念更新能改变最优行动时信息才有价值；效用函数唯一性只到正线性变换 aU+b(a>0)；比较决策规则用贝叶斯风险 r(π,δ)=∫∫L(θ,δ(x))f(x|θ)dxπ(θ)dθ，逐 x 最小化后验期望损失即得最小风险规则。

> 来源：玻尔科学百科 scipedia.bohrium.com/.../bayesian_decision_theory（2026-12-16） · Warwick APT3 Statistical Decision Theory PDF（2026-12-16） · Oxford stats.ox.ac.uk/~reinert/chapter1007.pdf（2026-12-16）。判重：标题/定位/refs/module-memory/co-learn 五重锁真空，四态=增（加厚现有）。

## §r1381B · 囚徒困境 Prisoner's Dilemma（DI · 2026-12-16 实拉，≥2 独立域一手，3 独点；全文见 `references/r1381B_囚徒困境.md`）

- **独点1 · ** 结构：T>R>P>S 且 2R>T+S，双方「背叛」是严格占优策略 → 唯一纳什均衡（都背叛），却非帕累托最优（都合作更优）；★证明非零和博弈里纳什均衡与集体最优可冲突。
- **独点2 · ** ★有限重复 vs 无限重复结论反转：固定局数用逆向归纳（末局必背叛→倒推每局背叛），无限重复里合作可作均衡（触发策略/惩罚威胁），Nash 本人指出迭代版理性行为可不同于单次。
- **独点3 · ** 决策启示：识别「个体理性致集体非理性」结构（价格战/军备竞赛/公地悲剧）；与合作机制设计（重复博弈、声誉、可惩罚）配套。与贝叶斯决策（§r1378B）分工——那条管单主体期望效用，本条管多主体策略互动与均衡选择。

> 来源：ETH Zürich《Game Theory》讲义 disco.ethz.ch/courses/hs22/distsys/lnotes/chapter25.pdf（定义25.2-25.5 形式化） · Wikipedia Prisoner's dilemma（Flood & Dresher 1950 RAND、Tucker 命名） · 科普中国囚徒困境。判重：全库 1 命中在日志非技能落地，四态=增。

## §r1382C · 信号博弈 Spence 信号传递（DI · 2026-12-16 实拉，≥2 独立域一手，3 独点；全文见 `references/r1382C_信号博弈.md`）

- **独点1 · ** ★不完全信息动态博弈 = 海萨尼转换(自然按先验赋类型) + 贝叶斯信念 μ(e)=Pr(θ_H|e) + 成本差可信；Spence 劳动力市场靠单交叉条件 c_eθ<0（高能力教育边际成本更低）使低能力模仿不合算，完全竞争下工资 w(e)=期望生产力全由信念决定。
- **独点2 · ** 三类均衡分离/混同/半分离；★多重均衡是模型固有特征非失败，须声明均衡精细化准则(Cho&Kreps 1987 直觉准则)才给唯一预测；Riley1975 证社会最优分离均衡唯一对工资实验稳健；与随机占优(r803A)「互不占优是合法输出」同构。
- **独点3 · ** 分工：委托代理(r828B)管隐藏行动/信息的合同设计，信号博弈管私人信息方主动自证；机制设计(r890B)靠激励相容让说真话最优，此处激励相容落在成本差上；“教育不提升生产力”是隔离假设，现实不能把教育收益全归信号。

> 来源：Spence1973 QJE + 诺贝尔奖官方 PDF(2001) + Kellogg/Northwestern 讲义 + Hörner New Palgrave。判重：全库 0 命中，四态=增。

## §r1398C · 凯利公式 Kelly Criterion（DI · 2026-12-17 实拉，≥2 独立域一手，3 独点；全文见 `references/r1398C_凯利公式.md`）

- **独点1 · ** ★Kelly(1956)=最大化每笔财富对数期望→最大化长期几何增长率；二值式 f*=p−q/b（edge÷赔率），无 edge(b<q/p)则不赌；固定比例下注永不押全部（「全押者持续下去必然破产」Kelly 原文）；超过 Kelly 增波动降增长，**双倍 Kelly=零增长、>2×=长期负增长**（即使每笔正 EV）。
- **独点2 · ** ★分数凯利是实务默认（1/4–1/2）：Thorp 连续近似——c×Kelly 保留 c(2−c) 增长、曾经腰斩概率 (1/2)^(2/c−1)；c=1 保留100%增长但1/2腰斩、c=0.5 保留75%仅1/8、c=2 零增长；减仓四因=概率估计误差（3 个百分点可致超押8×）/回撤心理/有限时间/交易摩擦。组合 n 个独立注波动 √n×，四注同时满 Kelly 须减半。
- **独点3 · ** 判据：把「下注比例」换成资源投入比例，按 edge÷赔率定投入，无 edge 不投；★超押比欠押危险得多，宁可 fractional 留估计误差安全边际；与 §r853B 前景理论分工（那条描述人怎么扭曲概率、本条给理性分配公式）、§r887B 多臂分工（那条学 edge、本条 edge 已知后定投入）、§r866C 沉没成本分工（只按前瞻 edge、过去不进公式）；★自报置信度不是误差度量（同 §r1384A），须真实输出校准后再进公式。
- 来源：Kelly1956 原文 + Wikipedia + Wikiwand 中英 + Wizard of Odds 两页 + Trader Maths + Expected Value(Thorp 近似) + thortradecopier（2026-12-17 逐字）。判重五重锁全库 0，四态=增。

## r1412A · D-S 证据理论：信任区间 + Dempster 组合 + 冲突陷阱（全文见 references/knowledge-base.md）
## r1405B-3 · 卡的"已通过"只是执行者自评；人工移动可绕 claim token（全文见 references/knowledge-base.md）
## §r1454B · 贝叶斯说服 Bayesian Persuasion：谁设计信息结构（全文见 references/knowledge-base.md）
## §r1459B · Ellsberg 悖论与模糊厌恶：确凿原则违反 + 非期望效用模型族（全文见 references/knowledge-base.md）
## §r1485A · 承诺升级 Escalation of commitment（全文见 references/knowledge-base.md）
## §r1488A · 有限理性与满意化：优化不可执行时，程序理性是唯一可用理性（全文见 references/knowledge-base.md）
## §r1489B · 信息价值 VOI：该不该先买信息再决策（全文见 references/knowledge-base.md）
## §r1490A · 信息级联：理性个体为何集体锁错（全文见 references/knowledge-base.md）
## §r1491A · VaR / CVaR / ES：风险度量与尾部严重度（全文见 references/knowledge-base.md）
## r1518C-1 · 两个精确数字可能回答两个完全不同的问题：指标口径必须标（全文见 references/knowledge-base.md）
## r1522B-1 · 三档选择只看一个判据：路径由"流程设计者"还是"运行时模型"决定（全文见 references/knowledge-base.md）
## r1528C-3 · "先出廉价草稿再定稿"到底省不省：先算被丢弃的条数，再决定（全文见 references/knowledge-base.md）
## r1530A-2 · 判定层要独立于聊天层：三类答案各有形状、量规随请求走、同批问题互相看不见（全文见 references/knowledge-base.md）
## r1534A · 默认效应与选择架构：预选选项如何改变选择分布（全文见 references/knowledge-base.md）
## r1537A · 最优停止与秘书问题：何时该停止搜索（全文见 references/knowledge-base.md）
## r1554A · 鲁棒优化与预算不确定性：分布未知时给坏运气设一个 Γ（全文见 references/knowledge-base.md）
## r1561A · 后悔理论 Regret Theory：预期后悔与反馈不对称如何改写选择（全文见 references/knowledge-base.md）
## r1563A · 夏普利值与合作博弈分配：公平份额怎么算、以及它何时仍不稳定（全文见 references/knowledge-base.md）
## r1565A · 显示性偏好与 Afriat 定理：观测选择能否被某个效用最大化解释（全文见 references/knowledge-base.md）
## r1578B · 纳什议价解：四个公理唯一确定 bargaining 解：帕累托效率、对称（全文见 references/knowledge-base.md）
## r1591C · 结果偏见 Outcome bias：评价决策质量必须固定在决策当时可得信息（全文见 references/knowledge-base.md）
## r1612A-2 · 技术选型证据分级与规模迁移门：先对 scale 再信 claim，T5（全文见 references/knowledge-base.md）
## r1612C-2 · 改造半径与每步开销分级：`blast_radius` 五档（全文见 references/knowledge-base.md）
## r1614B-3 · 带钱的决定要“判定词+来源数字+未知占位+停手线”，建议不得与判定相矛盾（全文见 references/knowledge-base.md）
## r1615A-1 · 信息缺口决策 IGDT：概率连分布族都立不住时，用无界不确定视界 α（全文见 references/knowledge-base.md）
## r1621A-1 · 因果决策理论 CDT vs 证据决策理论 EDT（全文见 references/knowledge-base.md）
## r1623A-1 · 谱风险度量 Spectral Risk Measures（全文见 references/knowledge-base.md）
## r1625A-1 · 等值互换 Even Swaps：交换后果消去目标与方案，逐步可审计（全文见 references/knowledge-base.md）
## r1627A-1 · 价值导向思维 Value-Focused Thinking（全文见 references/knowledge-base.md）
## r1633A-1 · 动态适应性政策路径 DAPP：不赌「最可能未来」，先定失效条件（全文见 references/knowledge-base.md）
## r1635A-1 · 决策场理论 DFT：偏好是随时间累积的随机状态，阈值决定选择与时延（全文见 references/knowledge-base.md）
