---
name: wb-experiment-design
description: >-
  对照实验与 A/B 测试的可行性设计（样本量、MDE、时长、多变体、提前看的代价）。
  当用户说"做个 A/B 测试""这个改动值不值得测""要跑多久""样本量多少""数据够不够"
  "能不能提前看结果"时使用。核心：先把 MDE 与基线定死，再算样本量与时长；
  样本不够就改设计或明确放弃，不做"跑着看"。不适用：纯统计推导教学、
  非随机对照的因果推断（走对应研究方法技能）。
agent_created: true
version: 1.7.4
module: VI
modules: VI,DI
---

# wb-experiment-design（对照实验设计）

来源：GitHub `coreyhaines31/marketingskills`·`skills/ab-testing/SKILL.md` 13,346B + `references/sample-size-guide.md` 9,183B（★59k，2026-11-08 一手实拉）。只取统计与流程判据，不取营销话术。

## 一、四个必填输入（缺一个就别开跑）

| 输入 | 含义 | 常见错 |
|---|---|---|
| 基线率 | 当前转化率，**用该指标该页面的**，不用全站均值 | 拿站点平均顶替具体页 |
| MDE | 你真正在乎能测到的最小提升 | 凭"想变好"定，不结合成本与历史 |
| α | 通常 0.05（双侧） | 当成"差异是偶然的概率"（它不是） |
| power | 通常 80% | 不写，跑完才发现不足 |

## 二、样本量与时长

- 均衡分配：`时长(天) = 每变体样本 × 变体数 / (日均可随机化流量 × 曝光比例)`
- 不等分配：**逐臂算，取最长的那条**：`该臂样本 / (日流量 × 曝光 × 该臂分配比例)`
- 重复 pageview 不算新参与者；随机化单位要与算样本时用的单位一致。
- **最短时长**：至少 1 完整周（吃工作日/周末差异）；B2B 走 2 个业务周期；电商要跨过发薪日。
- **最长 4–8 周**：新奇效应会衰减、外部因素会插进来、还占着别的实验的机会。

## 三、多变体要加样本，不是加流量

2 变体 ×1；3 变体 ≈×1.5；4 变体 ≈×2；5+ 先减少变体。多做比较会抬高假阳性，需要 Bonferroni 之类校正。

## 四、五类常见错

1. **欠功效**：样本不够测真实效应 → 务实调 MDE、加流量，或**明确不做**。
2. **过度等**：已经显著还想等满样本 → 既然事先承诺了样本量，就守约跑完，别提前停。
3. **基线用错**：用全站均值代替具体页面/具体指标。
4. **先按全量算、再拆细分**：要做分群分析，就按**最小分群**算样本。
5. **同时测太多**：流量被切碎 → 砍到少数几个优先级最高的并发实验。

## 五、样本要求过高时（七条退路，按顺序想）

抬高 MDE（只测 20%+ 的提升）→ 降到 90% 置信（有风险，须记录）→ 减变体 → 合并相似页面 → **把实验上移到漏斗更早、流量更大的环节** → 改用定性证据决策 → 接受更长周期。

## 六、提前看结果的代价

未到样本量就看数据，会让 α 失效；必须提前看（高风险改动、要早停坏变体）时，用**顺序检验**（Optimizely Stats Accelerator / VWO SmartStats / PostHog 贝叶斯），代价是样本需求略增、分析更复杂。

## 七、决策框架（抄下来填）

```
日均可随机化流量 ___ / 曝光比例 ___ / 臂数 ___ / 各臂分配 ___
基线率 ___ / 我在乎的 MDE ___
每变体样本 ___（查表或计算器）
均衡：天数 = 每臂样本 × 臂数 /（日流量 × 曝光）
不等：天数 = max(各臂样本 /（日流量 × 曝光 × 该臂比例）)
向上取整，再套最短/最长时长规则
天数 >60 → 换设计；>30 → 只给高影响实验；<14 → 可行；<7 → 能跑，但仍建议跑满一周
```

## 八、判据

- **没有 MDE 就没有实验**：说不清"要测多大的变化"，样本量与时长的所有计算都是空的。
- **样本不够时的正确动作是改设计或放弃**，不是"先跑着看"——跑着看得到的是噪声，还会被当成结论。
- 任何一个"显著"结论都要能回答：样本量是多少、跑了多久、中途看过几次。

## r1080A · 接手复现的两条纪律：可比性不能静默破坏；工程修复不冒充研究贡献（来源：GitHub lllllllama/rigorpilot-skills·skills/minimal-run-and-audit/SKILL.md 与 references/research-rigor-principles.md，2026-12-04 r1080A 本轮实拉；逐串命中 Do not break comparability silently / Do not disguise engineering fixes as research contributions / candidate idea, novelty hypothesis, possible contribution / SCIENTIFIC_CHANGELOG.md / COMPARABILITY_REPORT.md / verified, partial, and blocked）

- **★任何评估条件变化都要显式解释"为什么不再直接可比"**：数据集、预处理、指标、checkpoint、baseline 任一改动，都要写清结果与原文或 README 的关系，产出 README / 论文 / baseline 三向可比性报告；科学含义变化记进 SCIENTIFIC_CHANGELOG.md，仓库文件改动记进 PATCHES.md；状态区分 verified / partial / blocked。→ 判据：**换了数据或预处理后"分数更高"不是同一实验**；没有可比性报告，数字无法复审，也分不清是改进还是口径变化。**提升层**：工作流 / 可复用 Skill（复现交付三件套）。

- **★工程修复不自动算研究贡献，novelty 在证据前只能写成假设**：兼容补丁、环境修复、bug fix 必须明确标注；文献对比、消融、公平比较证据不足时，只能写 candidate idea / novelty hypothesis / possible contribution，禁止 proved novelty / verified contribution / SOTA claim。→ 判据：**把"跑通了"包装成"提出了"是研究里最常见的虚高**；措辞分级让读者知道哪一层已有证据支持。**提升层**：模型（表述纪律）/ 可复用 Skill（写作闸门）。

触发词：comparability report、scientific changelog、patches.md、verified partial blocked、engineering fix vs research contribution、novelty hypothesis。

## r1129A · 读结果先过三道门：SRM → 稀释 → 方差缩减的适用边界

来源：Statsig《Managing SRM》、Harness FDE《Sample ratio check》、Datadog《Experiment Diagnostics》、Microsoft ExP《Patterns of Trustworthy Experimentation: Post-Experiment Stage》、Wayfair 工程博客《When Assigned Isn't Exposed》、Spotify Confidence《Variance Reduction (CUPED)》、PostHog《CUPED》、arXiv 2401.04062（ShareChat 比值指标方差缩减）、arXiv 1512.04922（Johari/Pekelis/Walsh, always-valid inference），2026-12-06 r1129A 逐站实拉。

1. **★SRM 是体温计，不是病；阈值必须比 0.05 严一个量级**：检测用卡方拟合优度（观测 vs 配置比例），Harness FME 与 Datadog 都取 **p<0.001** 才报——理由是这条检查**每次计算都跑、不是顺序有效的**，用 0.05 会天天假阳性。判据：**评级卡出现 SRM 就等于"分组不再可比"**，lift 与置信区间一律不得用于决策，先定位再决定重跑或剔除该细分。→ **提升层**：工作流（结果可信度门禁）。
2. **★SRM 不只在总分层面，单个率指标的"分母"也会 SRM**：微软 ExP 的例子——A/B 里某个率指标的分母本身被处理显著改变（如参与度上升带来更多首页加载），于是"每会话点击"和"每用户点击"给出方向相反甚至互相矛盾的结论。做法：**给分母单独立一个指标先测它有没有显著移动；然后在"分母未显著移动"的指标里选分母最细的那个**（例子里选 Clicks/Session）。→ 判据：**率指标动了，先问是分子动了还是分母动了**。→ **提升层**：模型（指标构造）/ 工作流。
3. **★触发分析的触发条件必须"反事实"可判，且稀释公式分两种指标**：触发条件要有 **100% 召回 + 高精确**，控制组也要能算出"若在处理组会不会触发"；两条自检——**触发子集本身再做一次 SRM 检查**、**触发补集看起来像 A/A**（顶层指标应持平）。稀释：**计数型指标**（如每用户会话数）≈ 触发率 × 触发组相对提升；**率/比值型不能乘**（无可加性），要用"未触发人群的指标值 + 触发率"作协变量做方差缩减（Deng & Hu）。Wayfair 实例：全量 **4.2M/臂、触发率 34%、加购率 −0.01%（不显著）**；触发组 **1.4M/臂、+0.20% 显著**，34%×0.20%≈0.07% 与全量近零吻合。→ 判据：**"全量没效果"可能只是问错了人群**；但对外报的仍必须是稀释后的整体效应。→ **提升层**：工作流（读数路径）/ 可复用 Skill。
4. **★CUPED 只有一个合法性条件：协变量必须早于曝光、且不被处理影响**：用暴露前数据回归调整，方差降幅上限是 **1−ρ²**；回看窗口是超参（PostHog 默认 **14 天，可设 1–30 天**），窗口越长分析越贵。PostHog 明确 CUPED **不作用于比值与留存指标**（会自动跳过）。→ 判据：**"开了 CUPED"不等于"每个指标都被调整了"**；先确认该指标在支持列表里，再解释置信区间为何变窄。→ **提升层**：工具（平台能力边界）。
5. **★方差降了不等于灵敏度升了：比值指标上朴素 CUPED 可能反向**：ShareChat 13 组已知结论的 A/B（1.6–3.5M 用户/变体）上，纯"实验前指标"作协变量的 CUPED **方差降 72%，但只有 15% 的实验 p 值下降**——因为协变量把 ATE 估计带偏了；改用 **GBDT 预测值**作协变量：方差只降 46%，**77% 的实验 p 值下降**，中位 z 提升 1.19（≈ 少 30% 数据），A/A 上 type-I 4.8%；两者全塞进去只有 31%。→ 判据：**"方差缩减率"是中间量，验收看"同显著性下省了多少样本"与 A/A 的 type-I**；协变量不是越多越好。→ **提升层**：模型（估计量选择）。
6. **提前看有两条合法路线，别混用**：**组序贯（alpha-spending）**要求**事先定好看几次**（如 4 次 interim），按 O'Brien-Fleming 等分配 α；**always-valid p 值（mSPRT）**才允许**任意数据依赖的停止时刻**仍控制 type-I，代价是样本需求略增。→ 判据：**"边跑边看、看到显著就停"若没声明 interim 次数，两条都不算**，得到的是被抬高的假阳性。→ **提升层**：模型（推断框架）。

判非：本章只补"结果可信度三闸 + 估计量边界"，与既有"样本量/时长/多变体/提前看的代价"重叠 <40%（原 §6 只提"用顺序检验"，未区分组序贯与 always-valid 的合法停止条件）。

触发词：SRM、sample ratio mismatch、卡方 0.001、metric SRM、分母移动、triggered analysis、触发率、稀释、dilution、counterfactual trigger、CUPED、pre-exposure covariate、lookback window、1−ρ²、GBDT covariate、always-valid p-value、mSPRT、alpha spending、interim analysis。

## r1207B · 论文只在 README 留有“复现关键窄缺口”时才进场，且 README 优先不许被静默替换

来源：GitHub `lllllllama/rigorpilot-skills`·`skills/paper-context-resolver/SKILL.md`（SHA `f65d98f1b927f48c0db2e2e5369326c1b9943e17`）与 `references/paper-assisted-reproduction.md`（SHA `f838380c47771f665fcaa8e867b25a55566e4b2c`），2026-12-10 r1207B 一手 raw 实拉；逐串命中 `Use only when the README and repository files leave a narrow reproduction-critical gap` / `README-first` / `The gap concerns dataset version, split, preprocessing, evaluation protocol, checkpoint mapping, or runtime assumptions` / `paper link explicitly provided by the README` / `official project page or official paper page` / `arXiv or OpenReview primary paper record` / `Google Scholar only to help locate the primary source` / `do not silently replace README` / `record the conflict` / `preserve the README-first policy` / `clear distinction between direct evidence and inference`

- **★先读 README 与仓库，读不出具体问题时不要翻论文**：只有二者留下一个“复现关键窄缺口”，且已经形成具体未答问题，才允许查原文。全文摘要、创新点解释、相关工作综述、“最佳设置”猜测都不在范围内。→ 判据：**“帮我总结这篇论文”不是复现请求**；没有具体缺口时查论文，只会把复现从 README 的工程口径拖到论文的叙事口径。
- **★允许查的只有五类窄问题**：数据集版本或切分、预处理/后处理、评估协议、checkpoint 或模型变体映射、关键运行假设。→ 判据：**问题必须能改变“这次跑的是不是同一个实验”**；不改变复现口径的问题一律不查。
- **★源序固定为 README 明示链接 → 官方项目/论文页 → arXiv/OpenReview 一手记录 → Google Scholar 仅用于定位**：Scholer 不是证据源，只是找到一手记录的入口。→ 判据：**引用 Scholar 页面当证据 = 把二手索引当原文**；最终引用必须落到一手记录。
- **★README 与论文冲突时不静默替换 README**：记录冲突、分别说明两边各说什么、最终报告保留 README-first 政策。→ 判据：**“论文写的是 A，所以我改成 A”是未记录的口径政变**；正确产出是“README 说 A、论文说 B、本次按 README 跑并标注差异”。
- **★回答要分清直接证据与推断**：输出只给复现相关答案，附窄化后的源清单；推断部分显式标注，不混进直接引文。→ 判据：**读者要能看出哪句是原文、哪句是我们补的**。
- **提升层**：工作流（复现取证路径）/ 可复用 Skill（论文辅助复现核对单）。

触发词：paper-context-resolver、README-first、narrow reproduction-critical gap、dataset version、evaluation protocol、checkpoint mapping、runtime assumption、primary paper record、Google Scholar only locate、record the conflict、direct evidence vs inference。

## r1221B-1 · 性能数字先过七问：调好、算上限、数错误、交替重跑、看端到端、确认工作真发生（来源：GitHub `backnotprop/pstack`·`skills/benchmark-checklist/SKILL.md`（SHA `88546fa684c003625a13d61b975ced97b8fcb90e`），2026-12-10 r1221B 本轮实拉；逐串命中 `Write the claim you expect to make, in the words you would ship` / `Was it tuned?` / `Did it break limits?` / `Did it error?` / `Does it reproduce?` / `Does it matter?` / `Did it even happen?`）

- **★跑之前先把“准备对外说的那句话”写下来**：例如“60k 行数据集上 p50 快 30%”；七问全部用来检验这句话。先读测量脚本，标清它计时什么、计数什么、忽略什么；再看 `uptime` 负载与核数，机器忙就查谁在跑，停不掉就交替跑两侧让噪声均摊并在报告里说明。→ 判据：**没有可推翻的句子，跑完只会围着数字编解释**。
- **★两侧都要按生产实际调好，否则比的是配置不是实现**：release 构建、生产 flags/env、批处理与事务设置、连接池、冷热缓存、同版本同数据；某一侧跑默认值，而 limiter 恰好是设置（每行一次 commit、debug 构建、缺索引），这侧就是未调优，调完再比；调不了就不许选赢家。→ 判据：**拿“今天代码原样”缩小结论，不能替代把选项调好**，因为用户采用的是一个选项，不是今天的默认值。
- **★先做上限算术，再信数字**：字节/秒对磁盘与网络带宽、ops/秒×单次成本对核数、省下的时间对原环节耗时；删掉只占 10% 的环节，整段最多快约 11%。超过物理上限的结果测的是缓存、空操作或 bug，不是这项工作。→ 判据：**不算上限就无法判断“快”是否可能**。
- **★错误与“工作真发生”必须单独计数**：统计失败与非成功响应，校验输出正确而不只是存在；拒绝通常很快、超时与重试很慢。再确认计时段内请求到达服务端、行真的写入、字节真的读取、结果真的被使用；生成器没人迭代、promise 没人 await、JIT 可丢弃的结果、超时，都会给出“没发生的工作”的数字。→ 判据：**不数错误、不确认工作发生，速度提升可能只是“少干了/没干成”**。
- **★每侧至少 5 次且交替 A/B/A/B，报中位数与范围**：让预热、懒初始化、缓存与漂移不偏向任何一侧；差距小于运行间波动就是“无可测差异”，接近时用 rank-sum 或 harness 自带统计。再在旁边测用户真正等待的端到端路径（真实数据量、真实并发），把微基准结果写成整段占比。→ 判据：**微基准快 2 倍，若只占请求 1%，端到端最多快 1%**。
- **★结论四选一，并把 limiter 与缺口一起写**：faster / slower / no measurable difference / inconclusive；数字带单位、运行次数、范围、limiter；说不出 limiter、某侧未调优、无法核对错误或“工作真发生”时，必须判 inconclusive 并点名缺口。PR 正文只留一个主数字，运行明细放链接工件。→ 判据：**“显著更快”但说不出被什么限制，等于没测**。
- **与 `wb-agent-evaluation` r1218C-3 的分工**：那条管“跑前预注册判定线/噪声底、数字三件套与替代解释”，本条补**两侧调优、上限算术、错误计数、工作发生确认、交替 5 次重跑与端到端占比**，重叠约 55%，独有增量 >45%。→ **提升层**：工作流（性能基准验收）/ 可复用 Skill（七问检查单）。触发词：benchmark checklist、why not double、was it tuned、break limits、did it error、did it even happen、alternating runs、median and range、end-to-end share、inconclusive。
## r1300C · 最小可信目标阶梯 / 最小侵入改法 / 证据包八件 / 状态词与重放禁令（4 点，正文在 references/knowledge-base.md）
## r1301B-4 · 报数字先报不确定度：先写测量模型，再谈 ± 是什么意思（来源：GitHub `K-Dense-AI/scientific-agent-skills`·`skills/uncertainty-and-units/SKILL.md`，21,676B、v1.3（last-reviewed 2026-10-01），2026-12-13 r1301B 经 contents API 实拉；逐串命中 `Write the measurement model explicitly` / `including corrections whose estimated value is zero` / `Give every input four things` / `A certificate's expanded uncertainty divides by its stated k` / `rectangular limits divide by sqrt(3)` / `Identify correlations before combining` / `read the budget from c_i * u(x_i)` / `Check the linearization` / `Round the uncertainty first, then the value to the same decimal place` / `State what the ± is` / `A dimensionally consistent result can still be impossible` / `absolute_sigma=True`；全库 `GUM` 4（零散）/ `覆盖因子` 2 / `absolute_sigma` 0）

- **先写测量模型再算**：把每个被测量怎么由输入算出写成一行公式，连同估计值为 0 的修正项一起写；漏写的修正项等于把它的不确定度漏出预算。
- **每个输入四件套**：估计值、标准不确定度、这个不确定度来自什么分布、自由度。B 类量要按来源换算：证书的扩展不确定度除以其声明的 k，矩形限除 √3，三角除 √6，正态除 1。
- **合成前先查相关性**：共享校准、同一仪器修正、同一次拟合都会让输入相关；用"标称值 + 标准差"重建变量会把它变成独立变量（`x - x` 本应得 0，重建后得 ±0.14），任何经过一对浮点的序列化同理。
- **读预算看灵敏度系数**：贡献是 `c_i * u(x_i)`，不是原始 u；预算表按百分比列出，谁占大头一目了然。
- **线性化要检查**：`y = x²`、`x = 1.0 ± 0.5` 时 GUM 给 95% 区间 `[-0.96, 2.96]`（平方量为负），蒙特卡洛给 `[0, 3.32]`；不确定度大到这种程度就该换方法，库不会替你报警。
- **先舍不确定度，再把值舍到同一位**；`±` 后面必须说清是标准不确定度还是扩展不确定度、k 是多少、覆盖概率多少、用什么方法。
- **量纲对不等于物理可能**：报之前用量级、特征尺度或无量纲数做合理性检查，并确认所依赖的假设仍在该区间成立。
- **拟合的坑**：`curve_fit` 默认按约化卡方重标协方差，`sigma` 装的是真实标准不确定度时必须 `absolute_sigma=True`（同一组合成直线拟合，两者给出的参数不确定度差 31%）。
- 提升层：模型（结论的可信度表述）/ 可复用 Skill（论文与报告里数字的验收项）。

## r1451A-3 · LLM 生成量表作答不能当观测数据：item 级 CFA 会给出载荷>1 的非法解，能用的只有"子量表均分 + 方向/显著性"（来源：arXiv 2612.27941《Using LLM-Generated Scale Responses in Structural Equation Modeling: A Tutorial From Generation to Psychometric Checks》，2026-12-17 提交，韩国儿童青少年面板 2018 学术投入 16 题量表 N=2,590，仅用真实作答评估生成质量，2026-12-19 r1451A 实拉；逐串判重 `2612.27941` 0 · `Heywood` 0 · `载荷>1` 0 · `WLSMV` 0）
- **★生成机制本身决定结构**：用同量表其余题生成某一题时，**96–97%** 的生成值等于其余三项的舍入均值 → 该题标准化载荷**超过 1**（Heywood 非法解）。这不是模型差，是"逐题线性推"的必然产物。
- **★两层结论不同，不能混用**：16 题整卷生成时，生成总分与真实总分相关 **.69**，看着不低；但 item 级 CFA 出现**因子相关膨胀**、序数 WLSMV 估计**非法解**、连续 MLR 拟合**差**。换成子量表均分作观测变量，路径方向与显著性可与真实数据一致，**但系数与解释方差偏大**。
- **★可用边界**：生成数据只可在"子量表均分 + 方向/显著性"层面做敏感性分析、缺失插补合理性演示；**不得**用于 item 级信效度、因子结构、区分效度、测量不变性任何结论。
- **判据**：任何含 LLM 生成作答的数据集，报告必须写明①生成层级（item／整卷／子量表）②生成条件（用了哪些题、什么提示）③item 级 CFA 是否出现非法解；缺任一项即视为不可引用。看到"载荷>1"或"因子相关逼近 1"，第一反应是数据被推出来的，不是模型拟合问题。
- **提升层**：工作流（数据合规检查）/ 可复用 Skill（生成数据三层检查）。触发词：LLM 生成问卷、SEM、Heywood、载荷>1、WLSMV、量表信效度。

## r1520B-3 · 比较两条生成/处理管线，看下游结果而不是产物自身评分：54% 头对头胜率才是证据

- **来源**：同上（逐串命中 `then had all the resulting models answer the same questions and ranked their answers head-to-head` / `The model trained on Invent API's data won outright on 54% of those questions` / `more than double an untrained model and six times better than the dataset generated by the nearest baseline` / `Diversity and quality scores only matter if they translate into a better model`）
- **★产物评分是代理指标，下游表现才是结论**：两边数据集各自的"质量分/多样性分"都能做得好看，原文的做法是**各取 2 万条训练一版，再用同一批问题头对头比**——胜率 **54%** 才算赢。
- **★"看着更好"与"用起来更好"会分叉**：原文明确写 "only matter if they translate"。→ 判据：A/B 两条管线的验收指标必须有一个是**下游任务的实测**（同一批题、同一评测口径），全部指标都停留在产物层面时，结论只能写"看起来更好"。
- **★对照要同量同口径**：两边各 2 万条、同一批问题、同一排序方式；样本量不同或题库不同，胜率没有意义。
- **判据**：写结论时区分三档——① 产物指标（相似度/长度/格式通过率）② 代理指标（人工抽检评分）③ 下游实测（同题头对头）。只有第③档可以写成"更好"，前两档写成"看起来符合预期"。
- **提升层**：工作流（验收指标分层）／可复用 Skill（对比实验报告模板）。触发词：下游验证、代理指标、头对头胜率、同量同口径。

## r1521A-2 · 指标必须是数字且只在评测时算：选型按"缺哪一维"配，并发跑测试先看上游限流

- **来源**：n8n Docs《Use metrics to measure quality》`https://docs.n8n.io/build/integrate-ai/test-and-improve-ai-workflows/use-metrics-to-measure-quality`（560,404 B，2026-12-22 r1521A 实拉；逐串命中 `Metrics are dimensions used to score the output of your workflow` / `In n8n, metrics are always numbers` / `Whether the answer's meaning is consistent with a supplied reference answer. Uses a scale of 1 to 5` / `Whether the response answers the given query` / `measured character-by-character (edit distance). Returns a score between 0 and 1` / `Whether the answer is an exact match ... Returns 1 when matching and 0 otherwise` / `Whether the execution used tools or not` / `whether the documents retrieved are relevant to the question` / `Calculating metrics can add latency and cost, so you may only want to do it when running an evaluation` / `Higher concurrency speeds up evaluation runs but increases the chance of hitting upstream LLM rate limits`）
- **★指标=数字维度**：一个指标只回答一维，不要把"质量"塞进一个总分。可用的六类：语义一致（1–5，对参考答）、是否回答了问题（1–5）、字符级编辑距离（0–1）、精确匹配（0/1）、有没有用工具（0–1）、检索到的文档是否相关（0–1）。
- **★参考答决定能用哪类指标**：编辑距离/精确匹配要有 ground truth；情感、毒性一类判据不需要参考答。→ 判据：先问"有没有标准答案"，没有就别选距离类指标。
- **★算指标本身有延迟与成本，生产路径要跳过**：把指标计算放在"是否在评测"的条件分支之后——评测跑才打分，线上跑不打分。
- **★并发跑测试会被上游限流反制**：提高并发缩短评测时长，但更容易撞上游 LLM 限流；看到限流报错先降并发，而不是加机器。
- **判据**：一份评测报告必须写清"用了哪几个维度、参考答从哪来、这台机器并发多少"；只报单一总分的报告无法定位退化维度。
- **提升层**：工作流（指标选型与成本开关）／可复用 Skill（评测报告字段模板）。触发词：metric-based evaluation、编辑距离、exact match、tool usage、check if evaluating、并发与限流。

## r1523A-2 · 10 倍产出要的是"10 倍已验证的产出"：把瓶颈从生产移到验证，并为三种约束各设一个可观测信号（来源：WaytoAGI 知识库《把目标放大 10 倍之后：验证、发布与叫停》`https://www.waytoagi.com/kb/ai-agents/agent-goal-scale-verification`（405,349 B 原始页，2026-12-22 r1523A 实拉；逐串命中 `更值得追求的是 10 倍经过验证的产出` / `瓶颈从生产移到了验证` / `用回退率衡量验证质量，用从拿到证据到作出决定的时间衡量决策效率，用未达门槛的实验按时终止的比例衡量能否真正止损` / `没有规格可对照，模型只能猜` / `造出一份粗制滥造的产出，已经可以比两年前便宜约千倍` / `拿一个估算除以 30，三个月变成三天` / `记录智能体试过但没做成的任务，包括提示词、上下文和没通过的检查` / `很多团队已经真实地做到了 2 倍，但误以为自己到了 10 倍`）；全库 `回退率` 1（异义）、`按时终止` 0，与 §r1451B-2（交付三件套）非同轴）

- **★"产出速度"要换成"敢上线的数量"**：问"周五你真敢上线并愿意为它负责的有几个"，这个数字才是实际交付速度。→ 判据：只报完成数不报可上线数，等于把验证成本藏到后面。
- **★三约束各配一个信号，别用感觉管**：验证质量看**回退率**；决策效率看**从拿到证据到作出决定的时间**；止损能力看**未达门槛的实验按时终止的比例**。→ 判据：三个信号里缺一个，就会在"做得快"和"敢发布"之间自欺。
- **★没有规格就没有产出**：抱怨"AI 只会产出垃圾"多半来自没定义什么叫好。→ 判据：先写验收标准，再谈产能；规格缺失时模型的唯一策略是猜。
- **★估算除法要用成实验，不是承诺**：把工期估算除以 30（三个月→三天），把那个日期当实验；列出**实际约束 / 沿袭下来的约束 / 缺失的验证**三类，只对第一类认账。→ 判据：多数"来不及"其实是沿袭约束，多数真正的缺口是验证条件。
- **★建一份"做不到清单"**：记录执行体试过但没成的任务，含当时的提示词、上下文和没过的那条检查。→ 判据：判断能力上限要靠这份清单与它的变化，而不是靠猜；模型换代后按同一清单重跑，能区分"真做不到"与"任务没说清"。
- **★2 倍与 10 倍是两种问题**：2 倍是速度（流程不变、更快），10 倍是范围（要换问题、换验证机制）。→ 判据：以为自己在 10 倍、其实只是 2 倍时，不会去建 10 倍所需的验证设施，最后把低质量归咎于模型。
- **提升层**：工作流（目标放大与验证前置）／可复用 Skill（三信号看板 + 做不到清单模板）。触发词：10 倍产出、已验证产出、回退率、证据到决定时间、按时终止率、除以 30、做不到清单、2 倍 vs 10 倍。

## r1538B-1 · 用量统计的四个口径陷阱：本地估算≠账单、partial 不是全量、UTC 默认日界、被删的回合仍算钱（来源：docs.openclaw.ai `concepts/usage-tracking.md`（25,914 B，2026-12-22 r1538B 实拉）；逐串命中 `It never estimates provider billing` / `Provider usage is cached for 60 seconds` / `A report that takes longer than 15 seconds is marked partial, and its totals are incomplete` / `usage.cost returns an unavailable error when no summary is ready in time` / `**Unpriced** means the usage has no known price; a recorded zero cost still shows as zero` / `read date ranges in UTC by default. To use local calendar days, set mode: "specific"` / `Aborted, rewound, or abandoned turns | Counted | Not counted once removed from the transcript` / `Deleted sessions | Stay in overview totals ... but leave the session table` / `p95 latency ... from the newest 10,000 timed turns` / `a range with only those can report 0` / `The modelProvider and model on a sessions.usage row name only one of the models used`）

- **两个账本不能混**：provider 侧的配额/余额/花费只读其用量端点、**从不由本地估算**；本地 token 数与成本估算来自会话日志，是另一条线。→ 判据：对账时先问"这个数字是 provider 报的还是我算的"，混着看必然对不上。
- **partial 是缺数的标记，不是缩小后的真值**：报告超过 15 秒仍未备好就标 partial、合计不完整；无摘要时直接返回不可用错误。→ 看板上见到 partial 只能当"≥此数"，不能进结论。
- **日界默认 UTC**：要按本地自然日统计必须显式指定，否则跨零点的班次会算到前一天。
- **"已删/已中止"在不同存储上算法不同**：SQLite 把中止、回滚、放弃的回合**计入**，PostgreSQL 一旦从转录移除就**不计**；被删除的会话在 SQLite 上仍留在总览总计里、但离开会话表。→ 同一个月两套环境对比会差一截，先换口径再对比。
- **p95 有样本窗与排除项**：只取最新 1 万条计时回合，排除已删除与冷存会话——区间里只剩这类会话时会报 0，看起来像"延迟归零"。
- **未知价与零价要分开显示**：无价标 `Unpriced`，记录为 0 就显示 0，没摘要显示 `—`；把三种都当 0 会把"没算"算成"免费"。
