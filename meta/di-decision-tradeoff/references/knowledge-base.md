# di-decision-tradeoff 细则下沉（SKILL.md 正文预算内留索引行，原文在本文件）

> **[kb-split-v2] 2026-12-26 两层索引改造**：原有 70 节 / 220230 B 正文已**逐字外置**到 `kb/` 下 4 个分片（单片 ≤60000 B，节不被切断），本文件只保留原始说明 + 分片索引。查法：先在本表定位片号 → `Grep` 该片 → 读 1 节。原文字未改、只换路径。

## 分片索引

| 片 | 文件 | 节数 | 字节 | 首节 | 末节 |
|---:|---|---:|---:|---|---|
| 1 | `kb/001.md` | 13 | 52,745 | §r001 · 十五、信息价值的四把尺与「必要 ≠ 充分」门槛阶梯（r748B 实拉 · 2 | 十四、决策质量 DQ：打分之前的六要素准入与最弱环（r744C 实拉，2026-11-14） |
| 2 | `kb/002.md` | 9 | 54,139 | 十五、信息价值的四把尺与「必要 ≠ 充分」门槛阶梯（r748B 实拉 · 2026-11-1 | 二十三、参考类预测：用同类历史结果的分布，替掉「我们这个项目不一样」的自估（r780C 独立 |
| 3 | `kb/003.md` | 22 | 57,001 | 二十四、博弈论决策：当结果取决于他人怎么回应，单人加权矩阵就是框架错配（r784C 独立实拉 | r953B · 决策边界五条：问人只给真正属于用户的决定 · 人点了按钮≠办成了 · 不许发 |
| 4 | `kb/004.md` | 27 | 63,621 | r1082C · 选型先认任务不认品牌，先看已装再推荐，边界写"什么时候不用"（来源：Git |  r1621A-1 · 因果决策理论 CDT vs 证据决策理论 EDT：纽科姆问题中「功效」与「吉兆」分离 |

## r1621A-1 · 因果决策理论 CDT vs 证据决策理论 EDT：纽科姆问题中「功效」与「吉兆」分离（正文见 `kb/004.md`；零丢失，保留路由不掉链）

## r1623A-1 · 谱风险度量 Spectral Risk Measures：递减风险谱给尾部各分位加权与相干性代价（正文见 `references/r1623A_谱风险度量.md`；零丢失，保留路由不掉链）

## r1625A-1 · 等值互换 Even Swaps（正文见 `references/r1625A_等值互换.md`；零丢失，保留路由不掉链）

## r1627A-1 · 价值导向思维 Value-Focused Thinking（正文见 `references/r1627A_价值导向思维VFT.md`；零丢失，保留路由不掉链）

## r1633A-1 · 动态适应性政策路径 DAPP（正文见 `references/r1633A_动态适应性政策路径DAPP.md`；零丢失，保留路由不掉链）

## r1635A-1 · 决策场理论 DFT（正文见 `references/r1635A_决策场理论DFT.md`；零丢失，保留路由不掉链）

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
