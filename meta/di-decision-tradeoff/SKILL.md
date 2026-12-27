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

## r1412A · D-S 证据理论：信任区间 + Dempster 组合 + 冲突陷阱（DI · 2026-12-18 实拉，自动化学报 + Wikibooks + Weisberg 讲义 + Mercier PFIA2022 + MDPI Symmetry + PMC + Taylor&Francis + Number Analytics ≥6 独立域逐字，3 独点；全文见 `references/r1412A_D-S证据理论.md`）

- **★独点1 信任区间而非点概率**：BPA(mass) m:2^Θ→[0,1]、m(∅)=0、Σm(A)=1，m(A) 只承诺给集合整体不分子集；Bel(A)=Σ_{B⊆A}m(B)、Pl(A)=1−Bel(Ā)，`Bel≤P≤Pl` 夹住真概率、区间宽度=不精确度。能表达"既不相信 A 也不相信非 A"的未承诺态——贝叶斯做不到（不能在不给否命题信任时对命题保留信任）。当概率本身不确定/多源冲突时用 DST，各命题有可信概率时仍用 §r1378B 贝叶斯/EU。
- **★独点2 Dempster 组合规则 + 冲突陷阱**：`m(A)=(1/(1−k))Σ_{B∩C=A}m1(B)m2(C)`，`k=Σ_{B∩C=∅}m1m2` 为冲突度；满足交换/结合律可串行或并行组合，对相同证据组合有"聚焦"效应（少元素焦元 mass 增、多元素减）。**k→1 或 Zadeh 悖论（两专家都判 b 极不可能、组合后 m(b)=1）时归一化丢冲突会反直觉**——先查 k 与源可靠性，改用 Yager（冲突并入 Θ）/Murphy 平均/Dubois-Prade/PCR5-6，或 Shafer 折扣 `m_λ(A)=λm(A)(A⊂Θ), m_λ(Θ)=λm(Θ)+1−λ` 把不可靠转成"完全未知"。
- **★独点3 决策判据与边界**：多源组合后输出信任区间 [Bel,Pl] 而非硬点概率；DST 是主观概率的推广非替代（深不确定无 mass 依据时仍无效）；"组合顺序无关"仅对可交换/结合的 CRC/DRC/PCR 成立。分工 vs §r768C minimax regret（无概率换准则）/§r760C 影响图（可视化结构）/§一 RDM：本条管有证据要合成的信任融合算子。
- 来源：自动化学报 aas.net.cn/article/id/18921 + Wikibooks DST(两页) + Weisberg 讲义 jonathanweisberg.org/pdf/NIP-DST.pdf + Mercier PFIA2022 + MDPI 1999-4893/19/7/511 + PMC10212963 + Taylor&Francis 10.1080/19479832.2018.1513957（2026-12-18 逐字）。判重五重锁全库 0 专节，四态=增（加厚现有）。

## r1405B-3 · 卡的"已通过"只是执行者自评；人工移动可绕 claim token，但依赖与排期门不放行（来源：同上批次实拉 `cli/workboard.md`；逐串命中 `Proof statuses in JSON are worker-reported outcomes` / `It is not an independent verification result` / `Operators may move a claimed card without its agent claim token` / `Active dependency and schedule holds still apply` / `JSON output redacts them` / `An invalid --status exits with an error listing the allowed values instead of returning an empty list`）

- **★proof 的 `passed` 不是验收结论**：它只记录 worker 对附着命令/检查的**自我评估**，**不是独立核验结果**；要真结论得另跑验证者（评审/复检），别把卡上的绿勾当证据。
- **★人工越权只越一层**：操作员移动已被 claim 的卡**可以不带该 agent 的 claim token**，但**活跃的依赖 hold 与排期 hold 仍然生效**——绕的是身份，不是门。
- **★claim token 的作用域与脱敏**：token **仅限 agent 工具的变更**使用，JSON 输出**一律脱敏**；人工路径不消耗、不回显 token。
- **★非法过滤值要炸不要空**：--status 给非法值时**报错并列出允许值**，而不是返回空列表——空结果会被读成"没数据"，是典型的假阴性来源。
- **★输出面要分层**：紧凑文本默认**隐藏归档卡**（与 `/workboard list` 一致），JSON 恒含全量（含归档）以兼容既有自动化；要归档进文本得显式加 `--include-archived`。
- **判重**：`self-assessment` 库内 3 处属评分语境，本条独有增量为**卡证明语义 + 人工越权边界 + 非法过滤值不许静默为空**（独有 ≥55%），合并保留。
- **提升层**：可复用 Skill（验收判定清单）／工具（CLI 输出契约）。触发词：worker-reported、not an independent verification、claim token 脱敏、holds still apply、invalid status lists allowed values。

## §r1454B · 贝叶斯说服 Bayesian Persuasion：谁设计信息结构，谁就能影响决策（DI · 2026-12-19 实拉，≥4 独立域一手，3 独点；全文 `references/r1454B_贝叶斯说服.md`）
- **★与既有博弈条目的层级差异——本条是「设计信息结构」而非「给定信息下选行动」**：Sender 预先承诺信号结构 `π(s|ω)`、Receiver 按贝叶斯更新后取不可缔约行动；贝叶斯法则只约束后验的期望（E[posterior]=prior），**不约束后验的分布** → 只要 Receiver 行动对信念**非线性**，Sender 就能从说服获益（即使对方知道你有操纵意图）。判据：汇报/提案/提示词/UI 披露前先问三件事——① 我能否承诺一套信息规则？② 对方是否贝叶斯更新（会不会识破）？③ 对方行动对我的价值函数是否非线性（线性则无说服空间）。
- **★凹化（concavification）是标准解法**：信号空间基数达 `(Δ(Ω))^|Ω|` 且目标常不连续，暴力不可行；KG 两观察把问题化为「在先验处取 Sender 价值函数 v 的**最小凹上包络**」——最优信号把后验送到包络接触点（少数极端点），而非让每个后验都对我有利。边界：信号**有成本**时收益不再只由后验决定，凹化法失效（需 Costly Persuasion 的兼容成本函数）。
- **★与 DI 既有条目分工**：信号博弈(§r1382C)/囚徒困境(§r1381B)/贝叶斯决策(§r1378B) 都是**给定信息结构下**的决策；本条是更高一层「谁来定信息」的信息设计。它是规范决策建模工具，不是操纵授权——对外沟通仍守真实、不误导（SI 边界）。触发词：Bayesian persuasion、information design、concavification、posterior belief、commitment、signal structure、价值函数凹化、不可缔约行动。
- 来源：Kamenica&Gentzkow 2011 AER 原文 PDF（Haverford/Stanford 镜像，DOI 10.1257/aer.101.6.2590）· NBER WP15540 · Kamenica 2019 Ann.Rev.Econ 综述 · Gentzkow&Kamenica Costly Persuasion（AER 2014）· IS Atlas 应用条目。均 2026-12-19。判重五重锁全库 0 专节，四态=增，豆包自留地 0 落地。


## §r1459B · Ellsberg 悖论与模糊厌恶：确凿原则违反 + 非期望效用模型族（DI · 2026-12-19 实拉，≥5 独立域一手，3 独点；全文 `references/r1459B_Ellsberg悖论.md`）

- **★独点1 · 悖论打的是 Savage 主观期望效用(SEUT)的确凿原则**：三色瓮（90 球，30 红确定、60 黑/黄比例未知）——多数人选「赌红得$100」胜「赌黑」、却选「赌黑或黄」胜「赌红或黄」；若有单一主观概率 p，第一对蕴含 p(红)>p(黑)、第二对蕴含 p(红)<p(黑)，矛盾⇒不存在单一可加主观概率能解释该偏好。两瓮悖论（瓮I 比例未知 vs 瓮II 精确 50/50）同样显示对「已知概率」的系统偏好＝模糊厌恶。判据：选项概率来自「不知道分布」而非「知道分布」时，标 EU 偏离风险，不要硬套单一后验概率。
- **★独点2 · 风险与模糊是两种不确定**：风险(risk，概率已知，Knight 1917) vs 模糊(ambiguity，概率未知)——「模糊」指「关于相对可能性所掌握信息的性质」（数量/类型/可靠性/一致性，Ellsberg 1961 p.657），不是「分布更宽」。非 EU 模型族各放松一条：Choquet 期望效用(Schmeidler 1989，非加性容量 capacity)、maxmin EU(Gilboa-Schmeidler 1989，先验集合取最小期望)、α-maxmin、variational preferences、平滑模糊偏好(Klibanoff 2005)、累积前景理论(Tversky-Kahneman 1992)。判据：模糊厌恶场景别报单个 EU 数，报先验集合上的期望区间 `[min,max]` 或说明用哪一族模型。
- **★独点3 · 与 DI 既有条目分工 + 边界**：贝叶斯决策(r1378B)/D-S(r1412A)/minimax regret(r768C) 都给定不确定表征再算；本条判「该用哪种表征」：概率本身可信→贝叶斯；多源证据要合成→D-ST；连概率是否存在都争→模糊厌恶模型。Allais/Ellsberg 表明 EU 是规范基准非描述模型（KB 有词面注脚，本条是系统建模落地）。边界：模糊厌恶是描述性发现不提供规范性「应该怎么选」，且 Machina 50/51 与 reflection 例子对 Choquet 的 tail-separability 提出新挑战，非 EU 模型族仍在演进。触发词：Ellsberg、ambiguity aversion、sure-thing principle、maxmin EU、Choquet、模糊厌恶、已知概率偏好。
- 来源：百度百科/科普中国《埃尔斯伯格悖论》 · ScienceDirect Ch13《Ambiguity and Ambiguity Aversion》(Handbook) · ScienceDirect S0304406817301404（量子框架下 Ellsberg/Machina 实验检验） · ScienceDirect S030440680300140X（Choquet 公理） · PMC8667021（60 年文献计量，Ellsberg1961 被引 9411）。均 2026-12-19。判重五重锁：DI SKILL 正文 0 专节、KB 仅 EU 基准词面注脚、module-memory DI 0、co-learn 0（r700A EVPI 异命题）→ 净新，四态=增，豆包自留地 0 落地。


## §r1485A · 承诺升级 Escalation of commitment：负反馈下为何越投越多（DI · 2026-12-20 实拉，Staw1976+心理科学进展+百度百科+abstractopedia ≥4 独立域一手，3 独点；全文 `references/r1485A_承诺升级.md`）

**★独点1 · 不是单纯沉没成本**：Staw 1976 2(责任)×2(结果)实验——只有「高责任+负反馈」格显著追加投资。三解释机制：自我申辩(维护自我认知、减认知失调)、前景理论(损失域风险寻求、想翻盘)、决策困境(模糊结果助长希望)。判据：责任越大、退出越被公开读作失败，升级压力越强。
**★独点2 · 心理账户计算模型**：沉没成本记入心理账户改变参照点；决策权衡「继续」与「退出」时，若更看重退出的沉没损失→沉没成本越高越续投，若更看重未来边际成本→越高越停。背外侧前额叶活动与权重相关。判据：沉没成本是否「相关」取决于引用了哪个参照点，非天然该忽略。
**★独点3 · 制度化解药**：预设退出标准(exit criteria)、交**未参与初始决策的第三方**决定续停、轮换决策权、独立复核。判据：继续投入必须只用未来现金流/机会成本论证，把「已投入」显式排除；与 §r1459B 模糊厌恶分工——那条管概率不可知，本条管已投入绑架未来。
- 来源：Staw 1976《Knee deep in the big muddy》· 李锐/李爱梅/凌文辁《承诺续扩现象及其心理机制》心理科学进展（暨南大学）· 百度百科「承诺升级」· abstractopedia《Escalation of Commitment》。均 2026-12-20。
- 判重五重锁：DI 正文 `承诺升级` 6(泛)、`escalation of commitment` 3(词面)，无独立小节；module-memory DI 0、co-learn 0。四态=增，豆包自留地 0 落地。触发词：承诺升级、承诺续扩、escalation of commitment、sunk cost、自我申辩、退出标准。


## §r1488A · 有限理性与满意化：优化不可执行时，程序理性是唯一可用理性（DI · 2026-12-20 实拉，cognitivepsychology/Gobet&Lane PDF/HealthEconomics.wiki/北大心理科学进展/Wikipedia ≥5 独立域一手；全文 `references/r1488A_有限理性与满意化.md`）

- **★独点1 · 有限理性≠非理性**：Simon(1955/1979) 三约束=问题难度+心智有限计算容量+可用时间；用可行程序而非算最优。程序理性按过程评判（给定信息/资源下合理），实质理性按结果评判（是否客观最优）。报"非理性"前先分是偏离结果还是过程已合理。
- **★独点2 · 满意化=顺序搜索+期望水平阈值**：三步=设 α→选第一个 ≥α 的选项→β 时内无满足则调 γ 继续；阈值随经验升降（好选项易得则升、环境严苛则降）。628 家二手车商 97% 用满意化（中位价起、24 天未售降约 3%）。报满意化必写阈值来源/搜索顺序/调整规则，否则退化成"够好就行"。
- **★独点3 · 两路线互不支配**：Simon 诺贝尔演说——简化世界求最优 vs 现实世界求满意，一般无一方支配。与 §r1378B 贝叶斯决策/§r768C minimax regret 分工：那些给定表征算最优，本条先判算力/信息是否允许算最优；与 §r853B 前景理论（偏好偏离）异命题。
- 来源：cognitivepsychology.com + mystmg.com + Gobet&Lane 学术 PDF + HealthEconomics.wiki + 北大心理科学进展 PDF + Wikipedia，均 2026-12-20。判重五重锁 DI 正文/refs/module-memory/co-learn 无独立节，四态=增，豆包自留地 0 落地。触发词：有限理性、满意化、satisficing、bounded rationality、程序理性、期望水平、满意即止。

## §r1489B · 信息价值 VOI：该不该先买信息再决策（DI · 2026-12-20 实拉，ISPOR Task Force/HTA Course+Bohrium+Imperial 指南+Value in Health TNBC+中国药物经济学指南 ≥5 独立域一手；全文 `references/r1489B_信息价值VOI.md`）
- **★独点1·EVPI 定义与公式**：EVPI=E[max_d NMB(d,θ)]−max_d E[NMB(d,θ)]；只有信息能改变决定、避免机会损失时才有价值，所有真相同一决定则=0。五步算法（逐轮净收益→逐轮最大→方案均值→人均EVPI→乘人群）。
- **★独点2·四阶递进**：EVPI（消全部不确定）→EVPPI（消某参数组，估计问题=var(Y)−E_φ[var(Y|φ)]）→EVSI（具体设计样本量）→ENBS=人群EVSI−研究成本。硬不等式 0≤EVSI≤EVPI，EVPI 是任何研究价值硬上限；ISPOR 选 ENBS 最大设计。
- **★独点3·实例与边界**：TNBC 案例 EVPI≈€693M、EVPPI 最高参数组≈€639M、联合研究 ENBS≈€2.074B 且"分别优化单项≠优化组合"；EVPI 依赖概率模型、假设完美信息可达故可能高估、PSA 不解决模型结构不确定。分工：D-S 管证据合成、贝叶斯决策管选动作、VOI 管要不要先买信息。
- 判重五重锁全库0专节；四态=增。触发词：VOI、EVPI、EVPPI、EVSI、ENBS、净货币效益、概率敏感性分析、研究优先级。

## §r1490A · 信息级联：理性个体为何集体锁错（DI · 2026-12-20 实拉，MIT OCW 14.15 Lecture 23+negotiuminfinitum+UCL CBP16+MBA智库+Wikipedia ≥5 独立域一手；全文 `references/r1490A_信息级联.md`）
- **★独点1·个体理性加总错误**：Banerjee1992/BHW1992——顺序决策+只看前人动作+私有信号不可直接观察；当前人行动累积证据强过自身信号时，贝叶斯理性放弃自己信号跟随（餐厅例前5人巧合选错→第6人理性跟错）。与 §r736B 偏好聚合/§r1378B 单主体期望效用/§r760C 影响图分工：本条管多主体顺序决策中信息经行动传播、私有信息停止流入。
- **★独点2·脆弱性与反向级联**：BHW 推论——级联建立在行为非硬证据上，一点强新信息即可打断/翻转；Anderson 瓮实验 56 轮中 41 轮出现级联；序列型 vs 非序列型羊群模型（弱模仿→高斯、强模仿→市场崩溃）。
- **★独点3·负外部性与判据**：私有信息被行动淹没、观察者无法反推被压制信号→负羊群外部性（组织安全：随同事忽视漏洞）；破级联须匿名同步投票切断行动链或引入独立强信号。判重五重锁全库0专节；四态=增，豆包自留地 0 落地。触发词：信息级联、information cascade、羊群效应、herding、Banerjee、BHW、观察学习、反向级联。

## §r1491A · VaR / CVaR / ES：风险度量与尾部严重度（DI · 2026-12-21 实拉，长桥+GaiaEx 简繁+Trading Metrics 引 Hull2017+Quant Decoded+InsiderFinance ≥6 独立域一手；全文 `references/r1491A_VaR与CVaR风险度量.md`）
- **★独点1·阈值 vs 尾部深度**：VaR=给定置信 α 与持有期的损失分位，每个 VaR 必带三件（持有期+置信+损失额）；ES/CVaR=突破 VaR 后的条件平均损失 `ES_α=E[X|X≥VaR_α]`，同置信下 ES≥VaR。CVaR/VaR 比揭示尾部厚度：≈1.28 正态 / 1.5–2.0 Student-t / >2 厚尾。与 §r1459B（风险已知 vs 模糊未知）/§r1378B（给定表征选动作）/§r1398C（按 edge 定投入比例）分工：本条管风险度量指标本身。
- **★独点2·三估算法**：历史模拟（排序取尾部均值，无分布假设但样本缺尾部则低估）/参数法（正态 `ES_α=σφ(z_α)/(1−α)−μ`，快但依赖分布假设、真实尾部更厚则低估）/蒙特卡洛（非线性组合适用，贵且模型风险高）。正态倍数 95% VaR 1.645σ/ES 2.063σ、99% 2.326σ/2.665σ。
- **★独点3·一致性与监管**：ES 满足次可加（合并组合 ES≤各部分之和，反映分散化），VaR 一般不满足→惩罚分散化；"VaR 套利"卖深度虚值期权收权利金藏尾部催生 Basel III FRTB 改 97.5% ES。VaR 四缺陷=非可加/模型风险/顺周期/无视流动性；VaR 易回测（二元突破计数）、ES 难验证（99% 一年样本尾部观测稀少）。判据：日常限额用 VaR+ES 补充、组合优化/监管/压力测试/期权用 ES，报风险必给 VaR+ES+同一持有期/置信/情景+payoff 形状。判重五重锁全库0专节（agent-evolution 仅"异命题留给后续"词面），四态=增，豆包自留地 0 落地。触发词：VaR、CVaR、Expected Shortfall、在险价值、条件风险价值、尾部风险、次可加、FRTB、VaR 套利。

## r1518C-1 · 两个精确数字可能回答两个完全不同的问题：指标口径必须标 population／窗口／计数者 · 来源：Dify《Trust is a feature: how Dify is governing a growing plugin ecosystem》`https://dify.ai/blog/trust-is-a-feature-how-dify-is-governing-a-growing-plugin-ecosystem`（129,909 字符，2026-12-22 r1518C 实拉）

- **★同量级的两个数不等于同一个事实**：一次快照同时给出 263 与 99，前者是"市场快照里打了标签的条目"，后者是"评审人员确认在活跃维护的基线"——`Two precise numbers can still answer two entirely different questions`，把其一当另一的证明是"整洁、方便、且错"（`Treating one as proof of the other would be neat, convenient, and wrong`）。
- **★安装量≠使用量≠可靠性≠价值**：`Installation records show distribution, while invocations show observed use during a defined window; neither alone measures reliability, business value, or maintenance health`。四个问题四套证据，任何单指标都答不了全部。→ 判据：**看到一个漂亮数字先问三件事——population 是谁、时间窗多长、谁在数**；三问答不全就只当"数量"，不当"质量"。
- **★先定义"我们在数什么"再谈治理**：`Good governance starts with an unglamorous question: what, exactly, are we counting?`。跳过定义直接上仪表盘，等于用不同分母的比率互相比较。
- **落到自己的用法**：技能库/工具库体检时，"文件数""被引用次数""最近修改"分别是分发、使用、维护三条线；**不许用"条目多"证明"库健康"**，也不许用"最近改过"证明"在用"。→ 提升层：工作流（指标口径定义）/ 可复用 Skill（三问检查单）。

## r1522B-1 · 三档选择只看一个判据：路径由"流程设计者"还是"运行时模型"决定；混合形态是默认答案（来源：dify.ai/blog/ai-agent-or-workflow-how-to-choose-the-right-approach，119,818 B，2026-12-22 r1522B 实拉；逐串命中 `The distinction is not whether an application uses AI` / `the workflow builder or the model at runtime` / `The route varies by request and cannot be fully specified ahead of time` / `Make exceptions and failure paths explicit` / `The workflow sets boundaries; an agent becomes a part of the workflow and handles a specific variable step` / `Keep the agent's role narrow and observable` / `include unclear requests, conflicting information, unavailable tools, and out-of-scope tasks` / `Have the agent recommend or draft first, then expand its permissions as results prove reliable`）

- **★判据不是"用不用 AI"，而是"谁决定下一步"**：三档——① 一次性任务 → 普通对话就够（别上工程）；② 步骤与规则已知且可复用 → 工作流（把分支和**异常路径显式画出来**）；③ 高复发 + 需要判断 + **结果可评估** → agent（路径无法事先完全指定）。→ 判据：问一句"这条路径能不能在白板上写全？"能 → 工作流；不能且值得反复跑 → agent；都不沾 → 别做。
- **★默认形态是混合，不是二选一**：主流做法是**工作流搭骨架、在一个"真正需要判断"的节点里放 agent**，前后由工作流负责校验、复核、路由。→ 判据：把 agent 的作用域压到"一个可变步骤"，并保持可观察（输出、用了哪些工具、失败原因）；整条链都交给模型＝放弃可解释与可维护。
- **★上线前先对齐四件事（缺一件就别开工）**：① 什么叫"好结果"（验收口径）；② 边界与鉴权：谁能用、怎么认证、每个用户能碰哪些工具与数据、哪些动作必须审批；③ 怎么测结果、错误与升级路径；④ 上线后谁维护应用与知识库。→ 判据：这四条写不进一页纸，说明需求还没成形。
- **★小测集必须含四类坏输入**：模糊请求、互相冲突的信息、工具不可用、超出范围的任务。记录失败与成功同样重要，指标取"任务完成率／解决时长／升级是否正确／需要多少人工返工"。→ 判据：只测 happy path 的测集等于没测。
- **★权限按"证明可靠"逐步放开**：先只让它**建议或起草**，结果稳定后再给写权限与自动执行。→ 判据：新 agent 的第一版一律"只读+建议"，把"能动手"当成一次需要证据的升级。
- **与 `agent-event-wiring` r1522A-1（子流程契约）分工**：那条管流程之间的接口，本条管**该不该用流程/agent、以及两者的边界画在哪**。→ **提升层**：模型（选型判据）／工作流（混合形态与上线四对齐）／可复用 Skill（测集四类坏输入清单）。触发词：agent or workflow、谁决定路径、agent node、四对齐、四类坏输入、先建议后放权。

## r1528C-3 · "先出廉价草稿再定稿"到底省不省：先算被丢弃的条数，再决定

- **单条从不省钱，数学是硬的**：草稿按低分辨率计价，但"草稿 + 定稿"永远 ≥ 直接出成片（作者时点 15 秒：2,040 vs 2,024 CU；4 秒：544 vs 456 CU）。→ 判据：**只出一条时开草稿是纯亏**，别把"草稿便宜"当成结论。
- **省的只是被丢弃的那些条**：五条 15 秒草稿 + 一条定稿 ≈ 3,500 CU，五条直接 1080p ≈ 10,100 CU。→ 判据：先估"预计要丢几条"，丢得少就走直出。
- **草稿是可定稿的同一 take，不是预览图**：定稿不重跑、直接升分辨率；**重跑同一 payload 是新 take，通用放大是软拷贝**（`Re-running the payload at 1080p performs it again differently, and a generic upscaler returns a softer copy`）。→ 判据：想要"就这一条"，只有定稿通道；放大不算交付。
- **草稿有寿命（7 天）**：过期只能重生，且重生是新 take。→ 判据：批准即定稿，别排到下周。
- **验收定稿的证据是"与原草稿逐帧一致"**：一致才证明是定稿而不是重新生成。→ 判据：交付前再扫一遍并留比对记录。
- 同类决策结构可复用：任何"便宜档试错 → 贵档定稿"的供给（云资源预留、打印打样、外包试拍）都套这三步——算单价差、算丢弃率、算窗口期。

## r1530A-2 · 判定层要独立于聊天层：三类答案各有形状、量规随请求走、同批问题互相看不见 · 来源：concepts/decision-models，r1530 实拉

- **★判定是一个角色，不是提示词里的一句"请判断"**：主模型管对话与工具、utility 模型管短文本（标题/摘要）、判定模型管分类/量规打分/谓词判定。三者分开的价值：判定可以复用、可以批量、可以被测量，而塞进对话回合里的判断既不可复算也不可回归。判据：**同一判定每周要做 3 次以上，就该从提示词抬成一次显式调用**。
- **★三类答案必须定形状，别用自然语言回**：`choice` 返回标签 + 同标签的 `probabilities`；`score` 返回有序量规描述数组对应的分数 + **与索引对齐的** probabilities；`boolean` 返回 `probabilityTrue`（0–1）。判据：**没有概率就没有阈值可调**——只回"是/否"的判定器，改判定线只能靠改提示词，无法量化。
- **★量规随请求走，锚点必须可观察**：每题自带 `instructions` + `criteria`，没有"先注册量规"这一步。写量规的硬要求是**用可观察的锚点**（"一个流程被阻塞" / "大面积故障"），不是"低/中/高"。判据：**不可观察的锚点必然导致评分漂移**，而且漂移无法归因到量规本身。
- **★同批问题互相隔离：有依赖关系就分两次调用**：同一批里每个问题都只看同一份 `state`，看不到别的题的答案。判据：**把"先分类再定级"塞进一批，等于让定级在不知道分类结果的情况下猜**；串行依赖必须串行。
- **★证据要显式投喂，工具不吃环境对话**：判定调用只看到你显式传入的 state 与问题，不读环境会话与文件。判据：**"它应该知道我前面说过什么"是最常见的误判**——先收集证据再判定，不要指望它自己去翻。
- **★provider 选择绑定在调用方，输入无法覆盖**：由可信的调用方绑定决定用哪个模型，请求内容改不了这个身份与选择；同时**不配就没有，也不会自动回落到聊天模型**。判据：**"没有判定模型就悄悄用聊天模型顶上"是安全与成本双重事故**——判定线会在无人察觉时漂移，用量也会串账。
- **★接口一致不等于可互换，benchmark 收录更不等于兼容**：共享同一接口的判定模型推理能力与概率**不可互换**，跨 provider 迁移阈值等于重新发明阈值；文档里点名的例子是某模型"长文本被静默截断"，因此被排除在注册表外。判据：**选型第一问是"它会不会静默截断我喂的证据"**，第二问才是分数好不好看；被 benchmark 收录只证明它会做题，不证明它有原生类型化判定接口。
- **★排序模型不做量规打分**：reranker 适合 boolean / choice / sort 这类相关性判定（召回闸门），不适合"按量规打 0–1 分"。判据：**用排序模型做评分，分数会退化成"和某条锚点文本的相似度"**。
- **提升层**：模型（判定角色的分工与概率语义）/ 工具（类型化判定接口）/ 可复用 Skill（量规写法与选型检查单）。触发词：decision model、choice/score/boolean、probabilityTrue、index-aligned probabilities、observable score anchors、rubric travels with request、batch isolation、no automatic fallback、benchmark inclusion is not evidence、reranker not for rubric。

## r1534A · 默认效应与选择架构：预选选项如何改变选择分布（DI · 2026-12-22 实拉，Columbia 元分析 PDF + behavioraleconomicslab + cognitivebiases.academy + enterscholar + 中科院心理所 PDF ≥5 独立域一手；全文 `references/r1534A_默认效应与选择架构.md`）
- **★独点1·上位概念与登记≠实际行为**：Samuelson & Zeckhauser (1988) 现状偏见是上位概念；Johnson & Goldstein (2003 Science 302:1338–1339) 器官捐献 opt-out 有效同意 86–100% vs opt-in 4–28%、在线实验 42%→82%，但**实际捐献率仅差约 16%（16 vs 14 人/百万）**，因家属仍要同意（Arshad/Sharif 2019 对 35 OECD 国亦未见遗体捐献明确增长）；Madrian & Shea (2001 QJE) 401(k) 自动加入参与率高约 50pp。判据：报默认效果分栏记「登记/名义采纳」与「实际行为」。
- **★独点2·三机制与两驱动、异质性**：Dinner 等 (2011) 三机制=努力/惰性、隐含背书、参照点/禀赋；Jachimowicz 等 (2019) 58 研究 pooled n=73,675 元分析 d=0.68（95% CI 0.53–0.83），但若干无显著、两项为负；两驱动=endorsement（默认传达设计者推荐）与 endowment（默认即现状），消费域强、环保域弱，亲自我默认比亲社会接受度高。判据：强既有偏好或不信任设置者会削弱效应，不能把默认当免费提采纳率。
- **★独点3·合伦理设计四件与分工**：默认选「反思后会认可」的选项、opt-out 成本近零且免费、透明说明谁设及为何、对自动续费/数据共享等「设而忘」设复核日程（nudge 非 sludge）；与 §r883B 双曲贴现/§r799A 心理账户/§r853B 前景理论/§r1488A 有限理性分工——本条管预选本身如何改变选择分布。判重五重锁全库 0 专节，四态=增，豆包自留地 0 落地。触发词：default effect、choice architecture、opt-in/opt-out、status quo bias、endorsement、endowment、automatic enrollment、nudge vs sludge。

## r1537A · 最优停止与秘书问题：何时该停止搜索（DI · 2026-12-22 实拉，UCSB CS130A + algorithm.tamnd + Project Euclid Bruss2003 + UCLA Ferguson + Cambridge JAP + Wikiwand + MathDetours + Abstractopedia ≥8 独立域一手；全文 `references/r1537A_最优停止与秘书问题.md`）
- **★独点1·1/e 截断与两类失败**：n 位随机顺序、只见相对排名、不可召回、目标为选中唯一最佳时，最优规则是「先观察 r−1 位立基准，再录用首位超过全部已见者」，Karlin & Robbins 证明其余策略被此截断类支配；`P(r)=(r−1)/n·Σ_{i=r}^n 1/(i−1)≈(r/n)ln(n/r)`，令导数为 0 得 `r/n→1/e≈0.3679`、成功率亦为 1/e（n=100→r*=37,p=0.37104；n=1000→368,p=0.36820）。失败两型＝最佳落在观察区（≈1/e）与行动区先录用次优；顶部平坦故 37% 是稳健经验值。
- **★独点2·Bruss 胜算算法与信息结构**：独立 Bernoulli 指示 `p_k` 已知时，赔率 `r_k=p_k/(1−p_k)` 从尾向前累加至首次 ≥1 得阈值 s，此后首个成功即停；最优胜率 `V=(Π_{j=s}^n q_j)(Σ_{k=s}^n r_k)>1/e`（Bruss 2003 最佳一致下界，秘书问题 `p_i=1/i` 是其特例，未知 n 的 Bruss 1984 亦保 1/e）。全信息（见 i.i.d. 绝对分数）改用 Gilbert–Mosteller 递减阈值 `b_m`，渐近胜率 ≈0.5802（n=2 见分数 3/4 vs 仅排序 1/2）。对抗顺序无恒定概率保证。
- **★独点3·前提与分工**：先确认四前提（n 可建模/随机顺序/不可召回/目标为唯一最佳）与信息集再选规则；真实市场 n 未知、可召回、多轮复试时应只借「先校准后行动」结构，阈值须事先写死。与 §r1488A 有限理性（搜索算力上限）、§r768C minimax regret（给定 payoff 选动作）、§r1490A 信息级联（多主体行动传播）分工——本条管单主体顺序搜索的停止时刻。判重五重锁全库 0 专节，四态=增，豆包自留地 0 落地。触发词：optimal stopping、secretary problem、37% rule、1/e rule、odds algorithm、Bruss、sum-the-odds、Gilbert-Mosteller、full-information best choice、last-success problem。

## r1554A · 鲁棒优化与预算不确定性：分布未知时给坏运气设一个 Γ（DI · 2026-12-23 实拉，Bertsimas&Sim OR2004 MIT PDF + MetricGate + Bohrium + CIRRELT + Goerigk&Khosravi 2024 + Lehigh + RSOME ≥7 独立域一手；全文 `references/r1554A_鲁棒优化与预算不确定性.md`）
- **★独点1·不确定集替代分布，Γ 是乐观到悲观的连续旋钮**：min–max `min_x max_{u∈U} f(x,u)` 不要求概率分布；Soyster (1973) 盒集让全部系数同时最坏⇒过度保守 `āᵀx+Σd_i|x_i|≤b`；Bertsimas & Sim (2003/2004) 加预算 `Γ_i∈[0,|J_i|]` 限制同时总缩放偏差 `‖z‖∞≤1, ‖z‖₁≤Γ_i`（`Γ=0` 名义、`Γ=n` Soyster，经验起点 `√n`）。独立对称有界扰动下逐行违反概率 `≤exp(−Γ_i²/(2n))`，确定性保证为最多 `⌊Γ_i⌋` 个系数偏离时必可行；注意这是逐行界非联合概率。
- **★独点2·内层对手是连续背包，LP 强对偶压成确定性 LP**：鲁棒对应 `∑ā_ij x_j + Γ_i z_i + ∑p_ij ≤ b_i` 且 `z_i+p_ij ≥ d_ij|x_j|`（`x≥0` 时纯线性，自由变量加 `y_j≥±x_j`），新增 `m+m·n` 辅助变量仍保持 LP 类，可扩整数规划；**鲁棒性的代价** = 名义最优 − 鲁棒最优，画 Γ–代价曲线找拐点（Bertsimas&Sim 背包例 1.54% 名义目标换 0.57% 违反概率界）；激活的对偶变量指明最坏情形绑定项。
- **★独点3·适用边界与四件判据**：区间独立假设不覆盖共同原因联动（须椭球/多面体或对潜在因子加保护）、非对称需拆 `d⁺/d⁻`、不确定目标需 epigraph、Γ 非整数只有插值无理论界、组合变体可 NP-hard（Goerigk&Khosravi 2024）；与 §r768C 最小最大遗憾、§r772C 敏感性分析、§r1491A VaR/CVaR 正交。报鲁棒方案写四件（区间依据、Γ 取值与是否逐约束、对偶重构与求解器、代价曲线与概率界前提）。判重五重锁「鲁棒优化/随机规划」0 专节，四态=增，豆包自留地 0 落地。触发词：robust optimization、budget of uncertainty、Bertsimas-Sim、robust counterpart、Γ、Soyster、price of robustness、LP duality、uncertainty set。

## r1561A · 后悔理论 Regret Theory：预期后悔与反馈不对称如何改写选择（DI · 2026-12-23 实拉，ScienceDirect Ch.3/JET2023/JBE2021/彩票交换实验 + Wikiwand ≥5 独立域一手；全文 `references/r1561A_后悔理论.md`）
- **★独点1·状态内反事实效用与反馈不对称**：Bell(1982)/Loomes&Sugden(1982) `U(x;y)=v(x)+ψ[v(x)−v(y)]`，ψ 为预期后悔—欣喜项且损失侧更陡；后悔只在「未选方案结果被揭示」时生效（Bell 1983），故「稳获 $40 vs 猜硬币」若硬币不抛可避后悔、必抛则无从避；彩票交换实验通过密封原票/公告新票号操纵反馈不对称系统改变交换率，愿付「regret premium」放弃直接收益；公开成交价的第一价格拍卖触发失败者遗憾抬高报价。
- **★独点2·非传递性与双曲正弦唯一性**：偏好结构违反传统传递性但满足弱化传递性（SSA 公理化 Fishburn/Sugden/Diecidue）；独立彩票按效用差加权时**唯有双曲正弦 sinh 遗憾函数保传递性**，保留 FSD 合理性、对数效用风险厌恶并解释 Allais 悖论。判据：后悔理论是解释性非传递族，不可塞进要求全序的加权矩阵；成环按 §r736B 报环路径。
- **★独点3·分工与反馈结构判据**：与 §r768C minimax regret（无概率保守准则）异命题；与 §r853B 前景理论分工（PT 管参照点与概率权重，本条管同状态下未选结果进入效用，假设概率无扭曲）；与 salience theory 为包含链 `原始后悔 ⊂ 显著性 ⊂ 广义后悔`（JBE 2021）。预期后悔常被高估（差 1 分钟错过列车预期高于差 5 分钟，实际无差异，因低估责任外化）。决策记录单列「未选方案在同一状态下的结果是否可见」与「事后向谁交代」两栏。判重五重锁全库 0 专节，四态=增，豆包自留地 0 落地。触发词：regret theory、anticipated regret、regret premium、feedback asymmetry、SSA、双曲正弦、非传递性、Bordalo salience。

## r1563A · 夏普利值与合作博弈分配：公平份额怎么算、以及它何时仍不稳定（DI · 2026-12-23 实拉，control.education + Wikipedia + IIT-CNR Codenotti Lecture 6 + Dauphine Airiau Lecture 8 + napstic 学位论文摘要 ≥5 独立域一手；全文 `references/r1563A_夏普利值与合作博弈分配.md`）
- **★独点1·四公理唯一性与边际贡献平均**：Shapley (1951) 对可转移效用博弈 `(N,v)` 定义 `φ_i(v)=Σ_{S⊆N\{i}} |S|!(n−|S|−1)!/n! [v(S∪{i})−v(S)] = (1/n!)Σ_{π∈Π} Δ_i(π)`，权重即「均匀随机排列中 S 恰好先于 i」的概率；效率 `Σ_i φ_i=v(N)`、对称（等贡献等分）、哑参与人（零贡献得零）、可加性 `φ(v+w)=φ(v)+φ(w)` 四公理唯一确定该解。Hart–Mas-Colell 势函数给递归算法 `P(N,v)=(1/N)[v(N)+Σ_i P(N\{i},v)]`、`φ_i=Δ^iP`；Young 以「对称+边际贡献」、Myerson 以「平衡贡献」分别唯一刻画。判据：分摊共同成本/收益/贡献前先写特征函数 `v(S)` 与 TU 假设，不能用独立成本占比或平均分摊替代。
- **★独点2·公平≠稳定，凸博弈才保证在核内**：三镇共建供水例（单独 100/60/50，两两 130/120/90，联盟 150）按六种加入顺序平均得 `(76.7,41.7,31.7)`，在核内（118.3≤130、108.3≤120、73.3≤90）；平均分摊 `(50,50,50)` 令镇 3 付 50＝单独成本，合作无收益。加权投票 50/49/1、门槛 51 的 Shapley–Shubik 权力指数为 `(4/6,1/6,1/6)`，49 票并不比 1 票更有权力；该例核为单点 `(1,0,0)`，Shapley 落核外。⇒ 超可加博弈下 Shapley 是 imputation（个体理性），**凸博弈**（边际贡献随联盟增大）才在核内。判据：报分配方案必须同时核检（成本版 `∀S: Σ_{i∈S}φ_i ≤ c(S)` / 收益版 `≥ v(S)`），落核外则联盟可能解体。
- **★独点3·组合爆炸、连续延拓与分工**：精确计算需枚举 `2^n` 联盟或 `n!` 排列，大 n 用随机排列采样估计边际贡献；Aumann–Shapley (1974) 对角公式把值延拓到非原子博弈 `(Sv)(ds)=∫₀¹[v(tI+ds)−v(tI)]dt`；SHAP 把特征当玩家、预测当 `v(S)`，工程上用于共享基础设施成本、节能/排放归因与多智能体奖励分配。与 §r1381B 囚徒困境（非合作均衡）、§r813B ICER/QALY（成本—健康产出效率前沿）分工——本条管「可结盟且效用可转移时总量怎么公平分」。报分配写四件（特征函数与 TU 假设、四公理与精确/采样算法、核检与凸性、分的是份额还是权力）。判重五重锁「夏普利值/Shapley value/合作博弈分配/Shapley-Shubik」SKILL 正文 0 专节，四态＝增，豆包自留地 0 落地。触发词：Shapley value、cooperative game、characteristic function、marginal contribution、efficiency/symmetry/dummy/additivity、core、convex game、Shapley-Shubik power index、Hart-Mas-Colell potential、Aumann-Shapley、cost sharing。

## r1565A · 显示性偏好与 Afriat 定理：观测选择能否被某个效用最大化解释，可判定但不可唯一复原效用（DI · 2026-12-23 实拉，3 独立域一手；全文 `references/r1565A_显示性偏好与.md`）
- 独点1：Afriat 定理（1967）：有限观测数据集可由连续递增效用函数最大化生成 ⟺ 无含严格关系的显示性偏好环（GARP），把「理性」化为可检验的无环条件
- 独点2：WARP/SARP/GARP 层层放松：直接显示偏好、间接显示偏好到广义无环，检验的是选择一致性而非心理动机
- 独点3：可理性化 ≠ 唯一identification：同一数据可对应无穷多个效用表示；因此只证「不矛盾」，不能拿拟合效用反推真实偏好或做福利比较
- 来源标注（2026-12-23）：https://www.sciencedirect.com/science/article/pii/S0304406824000764?utm；https://www.sciencedirect.com/science/chapter/handbook/pii/S1574072207000546；http://tandfonline.com/doi/full/10.1080/07350015.2017.1319372 ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。

## r1578B · 纳什议价解：四个公理唯一确定 bargaining 解：帕累托效率、对称、仿射不变、无关方案独立（DI · 2026-12-23 实拉，3 独立域一手；全文 `references/r1578B_纳什议价解.md`）
- 独点1：Nash (1950) 在两人可转移效用议价问题上，以帕累托效率、对称性、效用仿射不变性、无关方案独立性（IIA）四公理唯一导出最大化 (u1−d1)(u2−d2) 的解
- 独点2：IIA 是最强也最争议的一条：新增一个不会被选中的备选项不得改变结果；举 unavoidably 与「非相关替代」对比可检验其合理性
- 独点3：落地：分歧点 d 决定剩余怎么分，改变 d 或效用标度会改结果；对称解不等于平均主义，且只在合作剩余可兑现、威胁点可信时成立
- 来源标注（2026-12-23）：http://www.springer.com/economics/economic+theory/journal/355；http://www.hindawi.com/journals/gt/；https://encyclopediaofmath.org/index.php?direction=prev&oldid=45209 ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。

## r1591C · 结果偏见 Outcome bias：评价决策质量必须固定在决策当时可得信息，结果好坏不能反推过程对错（DI · 2026-12-23 实拉，4 独立域一手；全文 `references/r1591C_结果偏见.md`）
- 独点1：Baron & Hershey (1988)：同一决策文本仅改结局描述，被试对决策质量的评分显著随结果变好而升高；结果知识污染了对过程的事后评价
- 独点2：与后见之明偏差分工：结果偏见改的是「好不好」的评价，后见之明改的是「当时可不可能知道」的概率记忆；两者常共现但机制不同
- 独点3：落地：决策日志须在结果出来前写下备选、依据、概率与触发条件；复盘分两栏评「决策时质量」与「结果实现」，仅以结果奖惩会系统性诱导过度保守或赌运气
- 来源标注（2026-12-23）：https://cognitivebiases.academy/zh/outcome-bias；https://doi.org/10.1037/0022-3514.54.4.569；https://doi.org/10.5334/irsp.751；https://www.peopleapp.com/rmharticle/30018127186 ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。

## r1612A-2 · 技术选型证据分级与规模迁移门：先对 scale 再信 claim，T5 只当假设（来源：GitHub `Sudhendra/pretrain-index` `AGENTS.md`，8,667 B，SHA `6a25bffdf50316fe9d33f56f941d77417f959ce8`，2026-12-25 r1612-A 实拉）

- **规模先对齐**：`tiny-speedrun`（<500M）与 `large`/`frontier`（10B+）的经验不能互推；每条候选先读 `scaling_verdict` 与 `observations[].scale`，再决定是否迁移。
- **证据分级 T1–T5**：T1 复现消融 / T2 单次消融（有 baseline 与条件）> T3 生产采用（无公开隔离消融）> T4 工程报告（无受控数字）> T5 未验证假说；T5 只能当待测假设，不得当结论引用。
- **选前查栈与多样性**：`check-stack` 查 proposed stack 的 `requires` / `conflicts_with` / `knobs`；推荐可用 `exclude_ids` 跳过已试项、`diverse_categories` 先按主类各取一个；`observation_outcomes` 只报非零观测，计数省略 0、无观测则字段缺失；失败与负结果照记；先跑 100 步小试（如 logit norm bound、router entropy、grad norm ratio）再投大成本。
- **判重**：`scaling_verdict` / `evidence_tier` / `T1_replicated_ablation` / `check-stack` / `exclude_ids` / `diverse_categories` 全库 0 命中；`证据分级` 24 处为通用提法，不含 T1–T5 判据与规模不可互推。**提升层**：可复用 Skill（选型证据表）／工作流（选前查栈与负结果回流）。触发词：evidence tier、scaling verdict、check-stack、exclude_ids、diverse_categories、100-step smoke test。

## r1612C-2 · 改造半径与每步开销分级：`blast_radius` 五档、`step_overhead` 四档（含 5%/20% 线）、`scaling_verdict` 五值分开读（来源：GitHub `Sudhendra/pretrain-index` `taxonomy.yaml` v0.7.1，SHA `106728965937a39219181eea9b3582309bfcf128`，2026-12-25 r1612-C 经 GitHub MCP 实拉；逐串命中 `config-only` / `local-module` / `optimizer-loop` / `distributed-kernel` / `data-pipeline` / `high-unless-fused` / `small-scale-only` / `regime-dependent` / `untested-at-scale`；与 r1612A-2 追加字段口径互补）

- **改造半径五档**：`config-only`（只改超参或调度开关，无架构/内核重写）→ `local-module`（局部换一层或损失，约 10–100 LOC）→ `optimizer-loop`（动优化器状态、step 循环、梯度同步或精度缩放）→ `distributed-kernel`（要写 CUDA/Triton/CUTLASS 或改并行/集合通信）→ `data-pipeline`（要重分词/重过滤/重打包/重建 loader）。选型前先定"最大可接受半径"，预算只到 `config-only`/`local-module` 的候选不得拿 `distributed-kernel` 方案凑数。
- **每步开销四档（阈值写死）**：`zero`（调度/LR/初始化/配置改动，不增每步计算或内核启动）→ `low`（标准 PyTorch 下 step time 开销 **<5%**）→ `moderate`（通常 **5–20%**，除非融合或编译）→ `high-unless-fused`（eager PyTorch 在中小 shape 上 **>20%**）。这是"未融合时"的档位，写方案时注明目标形态（eager/融合/编译），不要把 `high-unless-fused` 当固有成本。
- **规模结论五值分开写**：`scales-up`（增益随规模保持/增强）／`small-scale-only`（小规模赢、大规模洗掉）／`large-scale-only`（小规模无感、大规模关键）／`regime-dependent`（强烈依赖过训练比、batch、精度或硬件拓扑）／`untested-at-scale`（只有小规模验证）。逐条注明所在 `scale_regimes`（tiny-speedrun <500M / small-mid 500M–10B / large 10B–100B / frontier 100B+）。
- **连边与症状先查**：`requires` / `synergizes_with` / `conflicts_with` / `evolved_from`（反向 `required_by` / `evolved_into`）说明前置、协同、互斥与历史血缘；配合 `symptoms`（loss-spike、logit-explosion、grad-norm-explosion、moe-router-collapse、fp8-fp4-underflow-nan、slow-convergence、late-stage-plateau、hp-transfer-failure、low-mfu、oom-activation-memory、long-context-degradation、val-downstream-mismatch）按要解的病症筛候选；`optimization_axes` 分样本效率/算力效率/系统吞吐/稳定性/下游推理耦合五轴，先写主优化轴再比。
- **判重**：`blast_radius` / `step_overhead` 各 1 处仅见于 r1612A-2 的字段名罗列；`high-unless-fused` / `optimizer-loop` / `distributed-kernel` / `small-scale-only` / `regime-dependent` / `untested-at-scale` 全库 0；与 A2 重叠 <35%，本条增量是**五档边界、5%/20% 数值线、五值规模结论与连边/症状字典**。**提升层**：可复用 Skill（技术选型成本评级表）／工作流（先定半径与开销上限再选型）。触发词：blast_radius、step_overhead、high-unless-fused、scaling_verdict、small-scale-only、regime-dependent、symptoms、optimization_axes。

## r1614B-3 · 带钱的决定要“判定词+来源数字+未知占位+停手线”，建议不得与判定相矛盾（全文见 `references/knowledge-base.md` §r1614B-3；提升层：工作流／可复用 Skill）
- 要点：结论首词固定为 `SHIP` / `HOLD` / `ROLL BACK` / `FIX FIRST`；每个数字只能来自用户消息、本次脚本实跑输出或本地文件，查不到就删掉，不凭“典型值”算。做方案先列 Known / Missing，只能写 Known，缺的留 `[方括号槽位]`，写“请核实”的编造数字仍算编造。小样本（每组 <25 买家）一律 HOLD；不在单日数据上改价；前后对比弱，先问同期广告/素材/国家/季节是否也变；检验样本按真正决定去留的指标与进入该指标的人头算；建议必须与判定一致（HOLD 就不劝你改）。

## r1615A-1 · 信息缺口决策 IGDT：概率连分布族都立不住时，用无界不确定视界 α 报「抗失败能力」与「意外成功门槛」（DI · 2026-12-26 实拉，4 独立域一手；全文 `references/r1615A_信息缺口决策.md`）
- 独点1：Harp & Vesselinov（LANL, arXiv:1110.6460, 2011-10-28）严格区分「严重缺信息」与「概率未知可估」：无法定出事件频率时不能作概率刻画；以名义估计为锚设无界不确定性模型，鲁棒函数 `α̂(q)=max{α: 所需性能目标被满足}`、机会函数 `β̂(q)=min{α: 达成期望性能目标的可能性的存在}`。先定性能门槛再最大化 α̂，而非最大化期望效用。
- 独点2：Troffaes & Gosling（arXiv:1112.1868, 2011-12-08）三法对照（贝叶斯 / info-gap / 不精确概率）：「every info-gap solution is maximal with respect to a suitably chosen imprecise probability model」，故 info-gap 解可部分或全部由不精确概率的极大性集合推得；与 r768C minimax regret（有界收益矩阵对抗）、r1554A Bertsimas 鲁棒优化（预算 Γ 有界不确定集 min–max）、r1459B Ellsberg 模糊厌恶（质疑单一可加概率）分工。
- 独点3：McShane 等（Methods in Ecology and Evolution 4(4), DOI 10.1111/2041-210x.12046, 2013-04-16）列四项实务质疑：对初始名义估计敏感、分析局部化、误差模型参数化任意、似然度概念 ad hoc；「not turn to it as a default approach」。落地须同时报 α̂ 与 β̂（可协同或对抗）并声明名义值来源与 α 视界误差模型。
- 来源标注（2026-12-26）：https://ar5iv.labs.arxiv.org/html/1110.6460 ；https://ar5iv.labs.arxiv.org/html/1112.1868 ；https://api.crossref.org/works/10.1111/2041-210x.12046 ；https://api.crossref.org/works/10.1007/978-3-030-05252-2_5 ｜ 判重五重锁 0 专节（r768C 明确留白 Info-Gap 数学）、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。

## r1621A-1 · 因果决策理论 CDT vs 证据决策理论 EDT：纽科姆问题中「功效」与「吉兆」分离（DI · 2026-12-26 实拉，3 独立域一手；全文 `references/r1621A_因果与证据决策理论.md`）
- 独点1：Nozick 1969 纽科姆问题中，给定预测「两盒」总比「一盒」多 $1,000 → 支配原则选两盒；用条件概率 `P(预测|行动)` 算期望效用却选一盒。本质「an inferior act's correlation with a good state that it does not causally promote」；医学版里病症与疾病由共同原因相关而互不为因果。预测完全准确也不改支配关系，efficacy 压过 auspiciousness。
- 独点2：Stalnaker / Gibbard–Harper 分野：CDT 用虚拟条件句概率 `EU(A)=∑i P(A>Si)U(A&Si)`（`A>Si`＝若做 A 则 Si 成立），预测先于行动故 `P(A>Si)=P(Si)`，与支配原则一致；EDT 用条件概率 `P(Si|A)`。Gibbard–Harper 将 V（news-value/auspiciousness）与 U（efficacy）分开；Skyrms K-expectation、Lewis 依赖假设给出等价替代。边界：抛硬币类选项虚拟条件句概率可能不归一。
- 独点3：Eells「搔痒辩护」以内省信念/欲望作共同原因 screen off 行动与预测（`P(E|C&S)=P(E|C)`）使 EDT 也推出两盒，但要求主体知道生成机制；Horwich/Sobel 反驳「结论对不等于理由对」。CDT 区分「事前培养一盒倾向可能理性」与「处境已定后两盒仍理性」（条件理性），留有 Egan 决策不稳定性与 Ahmed 确定性反驳等开放问题。落地：行动与好状态仅相关非因果 promote 时按 `do(A)`/虚拟条件句算效用，决策日志拆「事前准备」与「处境给定后行动」两栏。
- 来源标注（2026-12-26）：https://plato.sydney.edu.au/archives/spr2026/entries/decision-causal ；https://seop.illc.uva.nl/entries/decision-causal/ ；https://philsci-archive.pitt.edu/9880/4/newcomb_in_ckps.pdf ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。

## r1623A-1 · 谱风险度量 Spectral Risk Measures：用递减风险谱给尾部各分位加权，相干性的代价是失去风险脆弱性（DI · 2026-12-26 实拉，4 独立域一手；全文 `references/r1623A_谱风险度量.md`）
- 独点1：Acerbi（arXiv:cond-mat/0107190，2001-07-10；JBF 26(7) 2002）定义可接受风险谱 `φ∈L¹([0,1])` 须 `φ≥0`、在 P&L 分位 `p` 上递减、`∫₀¹φ=1`，度量 `M_φ(X)=−∫₀¹F_X←(p)φ(p)dp` 即相干（单调/次可加/正齐次/平移不变）；离散版三条件同构，递减性正是次可加性来源。
- 独点2：`ES(α)` 只是平尾特例 `φ(p)=(1/α)1{0≤p≤α}`；VaR 把权重压在单一分位既非可积递减谱又不满足次可加（Artzner 1999 双债 95% VaR 0+0=0 vs 组合 35%）。谱度量额外具备律不变性与共单调可加性；失真度量相干 ⟺ 失真函数凹，此时生成的度量是谱度量（Gzyl & Mayoral）。
- 独点3：相干性的代价——SRM 与 Gollier–Pratt 风险脆弱性互斥，根源同为次可加性：加入背景风险后 SRM 决策者反而持续增加风险资产配置（JBF S0378426618300268）。⇒ 监管资本口径与个体风险偏好口径不可共用同一个 φ；落地报四件=分位约定与 φ 三条件校验、φ 具体形式、相干性与脆弱性边界、经验分位估计与用途声明。与 r1554A Γ 鲁棒优化/r1615A IGDT/r1459B Ellsberg 分工。
- 来源标注（2026-12-26）：https://arxiv.org/html/cond-mat/0107190 ；https://aefin.es/wp-content/uploads/2019/02/A15-1_982002.pdf ；https://sciencedirect.com/science/article/pii/S0378426618300268 ；https://en.wikipedia.org/wiki/Coherent_risk_measure ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。


## r1625A-1 · 等值互换 Even Swaps：交换后果消去目标与方案，逐步可审计（DI · 2026-12-26 实拉，4 独立域一手；全文 `references/r1625A_等值互换.md`）
- 独点1：Hammond–Keeney–Raiffa 1998：even swap＝某方案在目标 j 让一步、在目标 k 按等价量补回，得到“偏好等价”的改写方案；两个消去器＝支配（某方案全不差且至少一好）与无关（各方案同值）；实用支配（只一项略好、其余全差）可直接淘汰；循环到只剩一个方案，不需数学计算，是富兰克林对照法的推广，且可先做容易的交换、避开最难的。
- 独点2：原版不先定权重，每次交换即一条可审计的价值判断；MetricGate 式 `Δv_ref=−r·Δv_j` / `V_a=Σ_j r_j·v_aj` 只是可加性成立时的加权近似，直接套权重会退化成加权矩阵并丢掉可审计性；与 AHP/TOPSIS/ELECTRE 先定权再打分分工——even swaps 靠消除缩小表，专治“需要解释为什么赢”的小表（采购/选址/招聘/供应商短名单）。
- 独点3：行为边界＝路径依赖（交换顺序不同结果可不同、偏差沿路径累积）+ 测量尺效应（全用成本计价→pricing path 偏向低成本；解药是避免用差异大的维度当公共尺，并用另一参考路径复算）；前提＝偏好可补偿、判断自洽、小表、线性尺（难表达边际递减）；硬约束不能进交换列；群体中防策略性表达。落地四件＝后果表、逐次交换日志、支配/无关消除理由、换锚定目标或换顺序的敏感性复核。
- 来源标注（2026-12-26）：https://cmapspublic3.ihmc.us/rid=1M8N9SH8Y-10JZWNX-19VX/Even%20Swaps.pdf ；https://doi.org/10.1007/978-3-642-57311-8_1 ；https://sa2015.iiasa.ac.at/wp-content/uploads/2015/09/Howard-Raiffa-Session_Hamalainen.pdf ；https://metricgate.com/docs/even-swaps-tradeoff-analysis/ ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。

## r1627A-1 · 价值导向思维 Value-Focused Thinking：先定「想要什么」再由目标造方案，WITI 把手段目标与根本目标分开（DI · 2026-12-26 实拉，≥5 独立域一手；全文 `references/r1627A_价值导向思维VFT.md`）
- 独点1：Keeney (1992, Harvard University Press) 反「以方案为中心」——方案先上桌，目标被方案反向限定；VFT 先列价值→目标→再由目标生成备选。目标须写成「决策情境＋对象＋偏好方向」三要素；根本目标＝本情境下为其本身被看重的终点，手段目标＝因有助达成别目标才重要（同一目标跨情境可换类）。
- 独点2：操作＝列初始目标（愿望清单/问题与不足/方案反推/后果）→ **WITI 检验**（问「这为什么重要」：答案指向另一条目标即手段目标，答「它本身就是我们要的」即到顶）→ 建 means-ends objective network（向上问 why、向下问 how）→ 逐条根本目标单独问「只满足它能造出什么方案」；VFT 只产 objectives→alternatives 表、不评分选优（评分交给 even swaps / 加权矩阵 / AHP 等）。
- 独点3：证据边界——目标清单天然不全（「完整性挑战」可追回，有重复研究支持）、目标提示能扩展方案数量但存相反结果、means-ends 区分仅规范性无单独实证、「决策更优」无强证据、agent 直接执行仅 1 项研究提示谨慎；故只承诺「目标更全、标准先于方案、来源可追溯」，不承诺决策更优。落地四件＝三要素目标清单＋完整性挑战、WITI 判定与目标网络、目标→方案表（标注来源、声明不评分）、缺口与边界声明。
- 来源标注（2026-12-26）：https://aisel.aisnet.org/cgi/viewcontent.cgi?article=1816&context=amcis2006 ；https://aisel.aisnet.org/cgi/viewcontent.cgi?article=1009&context=sighci2004 ；https://thinking-framework-skills.productonpurpose.com/library/objectives-first-alternative-generation ；https://bizomat.ai/reados/publications/outcome-first-projects-by-the-numbers/ends-means-and-the-value-at-stake ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。

## r1633A-1 · 动态适应性政策路径 DAPP：不赌「最可能未来」，先定失效条件、监控路标与可切换路径（DI · 2026-12-27 实拉，≥5 独立域一手；全文 `references/r1633A_动态适应性政策路径DAPP.md`）
- 独点1：Haasnoot–Kwakkel–Walker–ter Maat（Global Environmental Change 23(2):485–498, 2013；Springer 2019 章 4 DOI 10.1007/978-3-030-05252-2_4）整合两条互补传统——Dynamic Adaptive Planning（Walker 2001，行动类型＋路标 signposts）与 Adaptation Pathways（Haasnoot 2012，跨情景排序可行行动）。核心反转为「先问政策在哪些条件下失效」，而非「预测何时失效」：Adaptation Tipping Point（ATP，Kwadijk 2010）＝当前行动不再达成目标的边界条件，情景只用来估计其到达时间（use-by / sell-by date）；机会转折点可同时出现。
- 独点2：路径地图（metro map / decision tree）显式画行动序列、切换点、路径依赖与死胡同（Haasnoot 等十年综述 S0959378024001110 BOX）；自适应计划＝近期承诺＋长期备选＋监测指标（signpost），指标触发即换路径或整体重估。与 RDM（Lempert 2003）组合时（S1462901118303678），scenario discovery 给 ATP 多维条件描述、瞬态情景定 use-by 年，技术/社会价值都可做路标；Montrone 等 S0301421520301075 用实时交互地图只显示「上一实施期之后的可用选项」，把锁定可视化。
- 独点3：边界与落地四件＝① 目标与「不可接受」阈值（决定 ATP 而非最可能情景）；② 行动清单＋每个行动在多情景下的 ATP 条件与 use-by 年；③ 可切换路径图（含锁死与死胡同）＋近期动作/长期期权；④ 路标指标、阈值与复查节奏。局限＝高度依赖模型与利益相关者偏好、社会价值主观、跨路径相互作用与转型式适应仍是开放问题；与 r1615A IGDT/r1554A Γ 鲁棒/r768C minimax regret 分工：那些给「一次性稳健选择」，DAPP 管「跨时间可切换的行动序列」。
- 来源标注（2026-12-27）：https://research-portal.uu.nl/ws/portalfiles/portal/237168501/978-3-030-05252-2_4.pdf ；https://www.sciencedirect.com/science/article/pii/S0959378024001110 ；https://www.sciencedirect.com/science/article/pii/S1462901118303678 ；https://www.sciencedirect.com/science/article/abs/pii/S0301421520301075 ；https://agri.nais.net.cn/literature/agrinstl/J20130718040788.html ；https://report-2023.global-tipping-points.org?p=2328/ ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。

## r1635A-1 · 决策场理论 DFT：偏好是随时间累积的随机状态，阈值决定选择与时延（DI · 2026-12-27 实拉，≥4 独立域一手；全文 `references/r1635A_决策场理论DFT.md`）
- 独点1：Busemeyer & Townsend（Psychological Review 100(3):432–459, 1993；Roe 等 2001 MDFT 原文 eq.2）把偏好建成动态随机状态 `P(t+1)=SP(t)+V(t+1)`，动态由初始偏好 `P(0)` 与反馈矩阵 `S` 决定，效价 `V(t)` 的注意权重随时刻波动；属描述性过程模型而非规范效用排序，统一解释随机占优/传递性/独立性违背、序列位置效应、速度—准确性权衡、时间压力下偏好转向等 9 类现象。
- 独点2：两种停止规则分开「截止时间」与「证据门槛」：外部控制＝到指定时刻选当时偏好最高者；内部控制＝首个越过阈值 `θ` 者胜出，选择概率与决策时长由首次通过时间分布给出。原文 `θ` 低则快而易铸成大错、高则审议更充分（`θ` 0.20–8.0 内概率与时间单调升）；Diederich 1997 多属性版在长截止期纳入次要属性后可反转先前的偏好方向。
- 独点3：MDFT 用同一机制解释相似性/吸引/折中三效应（折中由新增**竞争性**而非被支配选项抬升，加权加性效用与 Thurstone 皆为其特例）。落地四件＝列主观评价矩阵与 `P(0)` 现状偏差、逐轮注意力权重与效价累积轨迹、明确外部截止或内部阈值 `θ` 并同报「选谁/多久收敛」、汇报诱饵与排序敏感性；与 r1378B 期望效用、r1537A 最优停止分工（那些给规范解，本条给审议过程）。
- 来源标注（2026-12-27）：https://jbusemey.pages.iu.edu/Roe_Psy_Rev.pdf ；https://jbusemey.pages.iu.edu/ComputationalMOdels.pdf ；https://jbusemey.pages.iu.edu/B&T_1992.pdf ；https://cir.nii.ac.jp/crid/1363951794293973760?lang=en ；https://www.wikiwand.com/zh/dictionary/%E5%86%B3%E7%AD%96%E5%9C%BA%E7%90%86%E8%AE%BA ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。
