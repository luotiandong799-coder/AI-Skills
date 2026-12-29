---
name: pdi-forecasting
description: 估计事件/量级并输出可结算校准概率：超预测五步法、费米拆解、Pre-Mortem、组合校准、防泄漏回测与时序变点（ARIMA/GARCH/Prophet/BOCPD/Hawkes）。适用：估概率、做预测或复盘预测准度。不适用：多方案排序决策（转 di-decision-tradeoff）或对照实验样本量（转 wb-experiment-design）。
module: PDI
modules: PDI,TI,DI
version: 1.85.0
---
# PDI · 预测与概率判断（Predictive Intelligence）
> 本技能是 Personal AI OS 13 模块中 **PDI（预测智能）** 的唯一载体。TI 想明白因果、DI 在多方案中选择、PDI 负责"给未来事件配一个可结算的概率并持续校准"。
> 方法论实拉自 2026-11-07 WebSearch（真实可核验）：judgmentcallpodcast.com（Tetlock/IARPA ACE、超预测 Brier≈0.14）、duelduck.com（五步框架、基率先行、单因素调整上限 10–15pp）、predictionmarketsindex.com（超预测者 Brier 0.166 vs 普通 0.259）、soul-atlas.github.io/souls/superforecaster（Tetlock 序列/似然比/参考类/Pre-Mortem）、xueqiu.com（费米化/双视角/贝叶斯更新/Brier 闭环）。

## 一、何时用
- 用户要"评估可能性 / 押个概率 / 会不会发生 / 何时发生 / 量级多大"。
- 需要把"云状问题"（战略、市场、项目风险）拆成可结算的判断。
- 情景推演、风险预判、对某结论标注置信度。
- **不适用**：需要执业资质的高风险结论（医疗/法律/重大投资）→ 只做概率整理，交有资质方；纯事实查询；已确定的历史事实。

## 二、超预测五步法（核心流程）

| 步 | 动作 | 要点 |
|---|---|---|
| 1 精化问题 | 改写成可判定的二元/分档问题 + 明确结算来源与日期 | "会不会涨"→"BTC 于 2026-12-31 收盘价是否 > $X（来源 CoinGecko）"。两个陌生人能否对结果达成一致=前提 |
| 2 参考类基率 | 先找最可辩护的参考类，写下 base rate（外部视角） | 问"这类事历史上发生过多频繁"。忽略基率=最有把握地犯错 |
| 3 内部视角微调 | 当前案特异性只作**小额调整**，锚定基率 | 单因素调整上限 **10–15pp**；大幅偏离必须给明确因果机制（非"感觉"） |
| 4 贝叶斯小步更新 | 新证据按**似然比**小幅更新，记录每次修订 | "若为真/若为假，这条新闻概率各多少"；似然比≈1 的新闻再响也无信息 |
| 5 Brier 记分闭环 | 记录每个概率，结算后算 Brier，诊断过度/不足自信 | Brier=概率与结果(1/0)差的平方均值；0 完美、0.25=永远猜 50%、1 全错。超预测者≈0.14–0.17，普通≈0.26 |

## 三、关键技法

- **费米拆解**：大问题拆成若干可独立估的小量，加权合成；每小量各自给概率+依据。
- **范围敏感性**：概率必须随"时间窗/量级"变化——"6 个月内"须低于"5 年内"；不随范围变=在讲叙事不是建模。
- **预测版 Pre-Mortem（Gary Klein）**：假想该预测以意外方式结算，解释"怎么会这样"，暴露中枢估计忽略的尾部路径。
- **0.1–0.9 校准带**：未训练判断天然过度自信（把薄证据当近乎确定）；公开概率先压在 0.1–0.9，只有在具名因果机制支撑时才越界。
- **多源平均 + 适度极端化**：多个独立估计（自拆解/模型/他人/市场）取平均后，向 0/1 方向适度 extremize，回收分歧掩盖的信号。
- **越更新越准的前提**：快、重复、被记分的反馈；无记录时记忆会抹掉失误只留命中。

## 四、硬护栏（实拉共识）

- **绝不编造概率依据**：缺数据/缺基率时明确标"基率未知，仅给区间"，不硬造精确数字。
- **区分「预测」与「决策」**：PDI 只给可结算概率；采不采纳、投多少仓是 DI/EI 的事，PDI 不替用户下注。
- **区分「事实 / 推断 / 猜测」**：基率有来源=事实级；内部视角调整=推断；纯直觉=猜测，必须标注。
- **概率非真理**：是"当前证据下的最佳可校准判断"，随新证据变；Brier 需长期批量评估，不以单次命中/失误论英雄。
- 高利害场景引导用户核实事实、咨询有资质方，不把概率当专业建议。

## 五、与 OS 协作

- 概率结果 → **DI**：把概率喂进决策矩阵/期望值权衡。
- 情景与尾部风险 → **EI**：生成预案与回滚触发条件。
- 预测台账与 Brier → **RI**：复盘时用记分诊断校准度。
- 因果结构（该不该调、调多少）→ 委派 **TI**（`meta/ti-critical-reasoning`）。

## 六、Brier 分解三病灶诊断（BS = 可靠性 − 分辨率 + 不确定性；来源：brierscore.com / inferensys.com，2026-11-07 实拉）

Brier 分数只是一个数，分解才知道**错在哪**，避免修错方向：
| 病灶 | 症状 | 修法 |
|---|---|---|
| **可靠性差**（校准错误） | 说 70% 的事不是约 70% 发生；校准曲线偏离对角线；系统性过/欠自信 | 修概率映射（按桶收缩/拉伸）；从基率出发、有证据才偏离；不混不同类别/周期的校准视图 |
| **分辨率低**（区分度差） | 预测全挤在 0.5 附近——校准好了但没信息量；或大胆但错（sharp 无 resolution） | 只在真有信号的类别下注；建立一致的更新规则让概率随证据移动；监控预测分布别钉死在 0.5 |
| **不确定性高**（题目本身难） | 基率接近 50/50 时 BS 下限高（=0.25） | 不可行动项；跨数据集比较 BS 无意义，用 Brier Skill Score 对基准 |
**周度复盘流水线（brightlearn.ai）**：结构化日志（预测概率/结果0-1/时间戳/问题引用）→ 按桶算三分量 → 可靠性主导→修校准；分辨率主导→改信号；样本小时分解不稳定，勿过度解读。
**诚实边界**：BS 混合了你的行为与数据集难度；miscalibrated 时"更敢押"反而更差——先修可靠性再追分辨率。

## 七、评分规则的选择与「同一个分数不能同时当三把尺」（2026-11-08 r706B 实拉 · 全文下沉 `references/r706B_评分规则选择与校准曲线.md`）

§六 用 Brier 分解诊断病灶，本章管**选哪把尺/这把尺能否证明结论**：严格适当规则才使「报真实信念」最优；BS 同时测 reliability/resolution/uncertainty 三项、单报 BS 不能证明校准改善（须给分解或可靠性图）；log score 对 0/1 极端自信发散而 Brier 有界，高风险题加算。可靠性图分箱自带估计误差、校准器须独立于预测数据。五步落地清单见下沉文件。

## 八、校准指标自身也是一把尺：ECE 的三个结构性缺陷与重校准的连锁代价（2026-11-08）（全文见 references/knowledge-base.md）
## r001 下沉条目（原文已下沉 references/knowledge-base.md §r001）

## 十、预测对象形态决定评分规则：从二元事件到分位／区间／全分布／多变量（2026-11-11）（全文见 references/knowledge-base.md）
## 十一、边际覆盖与条件覆盖不可兼得（2026-11-11 r737C 实拉，≥2 独立域一手交叉）（全文见 references/knowledge-base.md）
## r002 下沉条目（原文已下沉 references/knowledge-base.md §r002）

## 十三、先判「这题能不能结算」：题面规范是评分规则之前的门槛（全文见 references/knowledge-base.md）
## 十四、层次预测的一致性（coherence）与对账：分解预测不会自动加总（全文见 references/knowledge-base.md）
## 十五、多步预测策略与视界台账：误差累积、随机依赖与训练窗口（2026-11-15 r754C）（全文见 references/knowledge-base.md）
## 十六、强调特定结果时的评分规则：加权必须保适当性，否则诱发对冲（r758C · 2026-11-16 实拉；正文下沉 `references/down_PDI_r758C_强调结果加权评分.md`，零丢失）

## 十七、回测验证协议：purge/embargo + CPCV + PBO（全文见 references/knowledge-base.md）
## 十八、事件型预警评测（r766C · 正文下沉 `references/knowledge-base.md` §r766C，零丢失）：异常是区间不是点，point-adjustment 令随机探测器虚高；报事件级检出率/延迟/单位时间误报三栏 + 五分箱与告警负担。

## 十九、专家概率引出：分位数法与结构化启发协议（全文见 references/knowledge-base.md）
## 二十、预测组合的场景依赖：组合之谜有一半是「没先判场景」（全文见 references/knowledge-base.md）
## 二十一、校准诊断不能被聚合评分替代：PIT 只是入口，条件校准才是硬门（全文见 references/knowledge-base.md）
## 二十二、MCMC 收敛诊断：R-hat/ESS 是预测生产链的前置门禁（全文见 references/knowledge-base.md）
## 二十三、多变量概率评分：ES 测整体、VS 测相关，两者互补不可只报一个（全文见 references/knowledge-base.md）
## 二十四、pinball 评分与分位数交叉：单点分位不等于全分布，尾部外推不可信（全文见 references/knowledge-base.md）
## 二十五、Split conformal 的构造与有限样本可认证上限（全文见 references/knowledge-base.md）
## 二十六、层级预测协调：分别预测各层会加总不一致，协调是投影不是归一化（全文见 references/knowledge-base.md）
## 二十七、校准诊断：可靠度图读方向、ECE/MCE 与 held-out 分箱稳健性（全文见 references/knowledge-base.md）
## 二十九、ETS 指数平滑状态空间：把点预测升级为可自动选模+给区间的统一框架（全文见 references/knowledge-base.md）
## 三十、CUSUM 累积和变点预警（全文见 references/knowledge-base.md）
## 三十一、Prophet 分解预测（全文见 references/knowledge-base.md）
## 三十二、GARCH 波动率预测：条件方差自己随时间变，先修均值方程再谈聚集（PDI · r815C 2026-11-27 实拉，2 独立域一手交叉，3 独点；全文见 `references/r815C_GARCH波动率预测.md`）（正文已下沉 `references/down_PDI_r815C_正文下沉.md`，内容零丢失；摘要：r815C 2026-11-27 实拉，2 独立域一手交叉，3 独点；全文见 `references/r815C_GAR）
## 三十三、CausalImpact 反事实预测：没有随机实验时，把「干预未发生」的响应拟出来再结算（全文见 references/knowledge-base.md）
## 三十四、ARIMA / Box-Jenkins：用自相关结构建模，与 ETS 互补而非包含（全文见 references/knowledge-base.md）
## 三十五、MIDAS 混频抽样回归：高低频不等频时别先压到低频（全文见 references/knowledge-base.md）
## 三十六、Theta 方法（全文见 references/knowledge-base.md）
## 三十七、EVT 极值理论：块最大值 GEV 与超阈值 GPD 两条采样路径（全文见 references/knowledge-base.md）
## 三十八、Holt-Winters 季节指数平滑（全文见 references/knowledge-base.md）
## 三十九、协整与 VECM：I(1) 序列长期均衡由 Π=αβ′ 承载，Johansen 定秩（全文见 references/knowledge-base.md）
## 四十、DeepAR 概率预测：多条相关序列共用一个全局模型直接输出分布参数（全文见 references/knowledge-base.md）
## 四十一、高斯过程回归预测（GPR）：核按结构分解，结算要分清函数后验与观测后验（全文见 references/knowledge-base.md）
## 四十二、TFT 时序融合 Transformer：多视界分位预测 + 内置可解释性（全文见 references/knowledge-base.md）
## r939C · 预警工程四条：结构化 finding · severity 与 category 正交 · detect/repair 分离 · 修复后定向复检（来源：OpenClaw 官方《Structured health check contract》`docs.openclaw.ai/cli/doctor/health-contract`，2026-11-18 实拉，237,642 B / hash `aafe2be28bc3`；同站 `automation/cron-jobs/troubleshooting` 253,694 B / `01b595589fbe` 为旁证，无新增独立点）（全文下沉 `meta/pdi-forecasting/references/r908C_down_capacity.md`，零丢失）
## r945C · 容量预测五条：额度按"面/键/并发"建模 · 错误形状决定可预测性（全文见 references/knowledge-base.md）
## r1117B · 多 agent 预测聚合（几何均值赔率 + extremizing，α 由独立性定）（全文见 references/knowledge-base.md 对应 §r1117B）
## r898C · Mann-Kendall + Theil-Sen 稳健趋势检验（全文见 references/knowledge-base.md）
## r902C · （全文已下沉 references/knowledge-base.md 同名小节，r1452 正文预算下沉）
## r904C · PatchTST 分块时序 Transformer：把单点变 patch（全文见 references/knowledge-base.md）
## r906C · N-BEATS / N-HiTS 神经基展开预测：纯 MLP 双残差堆叠（全文见 references/knowledge-base.md）
## r908C · Chronos 时序基础模型：把数值量化成 token（全文见 references/knowledge-base.md）
## r1219L · iTransformer：不改模块，只把「token」的轴倒过来——变量成 token，序列成特征（正文下沉 `references/r1219L_iTransformer.md`，零丢失）
## r1221C · TimesNet：把 1D 序列按多个周期折成 2D 张量，让视觉 2D（全文见 references/knowledge-base.md）
## r1223C · DLinear：用分解+两层线性反证「Transformer（全文见 references/knowledge-base.md）
## r1242C · （全文已下沉 references/knowledge-base.md 同名小节，r1452 正文预算下沉）
## r1246C · Informer / ProbSparse Attention：不是「所有（全文见 references/knowledge-base.md）
## r1250C · VAR 向量自回归：无约束对称系统，定阶-稳定-因果-脉冲四关（正文下沉 `references/r1250C_VAR向量自回归.md`，零丢失）

## r1273C · INGARCH 整数值 GARCH：计数序列的条件均值自回归（全文见 references/knowledge-base.md）
## r1277C · Autoformer 自相关序列分解（正文下沉 `references/r1277C_Autoformer自相关序列分解.md`，零丢失）：分解从预处理变内部块、序列级自相关 Roll 聚合代替点积注意力、六基准 38% 相对提升。

## r1281C · TiDE（正文下沉 `references/r1281C_TiDE时间序列密集编码器.md`，零丢失）：通道独立纯 MLP 编解码、协变量高速公路直连、全局线性残差把 DLinear 收为特例。

## r1321C · TS2Vec（自监督表示层，正文已下沉 `references/r1321C_TS2Vec层次上下文对比表示.md`）：正样本=同一时间戳的 Contextual Consistency，层次 maxpool 出逐点/子窗/实例三粒度表示，下游分类/预测/异常检测；arXiv 纠偏 2106.10466。

## r1325C · Crossformer（正文下沉 `references/r1325C_Crossformer跨维度依赖.md`，零丢失）：DSW 把每维度邻近点切 segment 嵌 2D 数组、TSA 两阶段 router 把 O(D²) 降到实用规模、HED 分层融合；触发词 Crossformer/DSW/TSA/router/HED/跨维度依赖/ICLR2023。
## r1351C · TCN 时序卷积预测（正文下沉 `references/r1351C_TCN时序卷积预测.md`，零丢失）：因果卷积(无未来泄漏)+膨胀卷积(感受野指数增长)+残差块，感受野可算须按回看窗反推。

## r1355C · DCRNN 扩散卷积时空图预测（正文下沉 `references/r1355C_DCRNN扩散卷积时空图预测.md`，零丢失）：有向图双向随机游走扩散嵌 GRU 成 DCGRU；scheduled sampling 治曝光偏差；METR-LA/PEMS-BAY 比当时 SOTA 提升 12–15%。

## r1357C · FEDformer 与 §r1378L · LSTNet（全文均已下沉 references/knowledge-base.md 同名小节，r1451B 正文预算下沉，零丢失）

## §r1412C · 分位数回归预测：pinball损失直接估条件分位+交叉修复+conformal校准（PDI · 2026-12-18 实拉，apxml + XGBoost官方文档 + MetricGate + Kaming Fung + Inferensys + Kronos ≥6 独立域逐字，3 独点；全文见 `references/r1412C_分位数回归预测.md`）（3 独点全文见上方 ref，内容零丢失；本行仅留路由）

## r1451B-3 · 不确定性分层：边缘化前保留 epistemic/aleatoric 结构（正文下沉 `references/down_PDI_r1451B-3_不确定性分层.md`，零丢失；摘要：不新增度量只保结构、模型无关、给区间须分两层报并注明只给总区间=放弃分层、决策建议指到层）

## r1452C-2 · 标定集被"见过"就把区间注水：同一批题既训练又标定，90% 名义覆盖率实际掉到 59.1%（正文下沉 `references/down_PDI_r1452C-2_标定泄漏.md`，零丢失，r1488 腾位）

## r1455C · Markov 区制转换（正文下沉 `references/r1455C_Markov区制转换预测.md`，r1491 正文预算下沉，零丢失；摘要：隐离散状态切均值/方差/AR、期望持续期1/(1−p_jj)、Hamilton 滤波可交易 vs Kim 平滑偷看未来、标签可交换与零下转移概率不可识别）



## §r1485C · 即时预测 Nowcasting：用高频早发数据估当下（PDI · 2026-12-20 实拉，≥4 独立域一手；全文 `references/r1485C_即时预测.md`）（本行仅留路由，内容零丢失）

## §r1488C · 格兰杰因果检验：增额预测能力非哲学因果（PDI · 2026-12-20 实拉，≥5 独立域一手；全文 `references/r1488C_格兰杰因果检验.md`）（本行仅留路由，内容零丢失）

## §r1489M · BSTS 贝叶斯结构时间序列：状态空间分解+反事实（PDI · 2026-12-20 实拉，Google原论文+BayesianStatistics+MetricGate+topazape+Inferensys+FfLabs ≥5 独立域一手；全文 `references/r1489M_BSTS贝叶斯结构时间序列.md`）（本行仅留路由，内容零丢失）

## §r1490C · HP 滤波 + §r1491C · 经验模态分解 EMD / Hilbert-Huang（PDI · 2026-12-20/21 实拉；全文分别 `references/r1490C_HP滤波趋势周期分解.md`、`references/r1491C_经验模态分解EMD.md`，本行仅留路由，内容零丢失）
## §r1534C · GAMLSS 分布回归预测 + §r1536C · 贝叶斯模型平均 BMA（PDI · 2026-12-22 实拉；全文分别 `references/r1534C_GAMLSS分布回归预测.md`、`references/r1536C_贝叶斯模型平均BMA.md` 与 `references/knowledge-base.md` 同名小节，r1536/r1537 正文预算下沉，零丢失）
## §r1537C · 贝叶斯在线变点检测 BOCPD：用运行长度后验做因果预警（PDI · 2026-12-22 实拉，≥8 独立域一手；全文 `references/r1537C_贝叶斯在线变点检测BOCPD.md` 与 `references/knowledge-base.md` 同名小节，r1554 正文预算下沉，零丢失）

## §r1554C · HAR-RV 异质自回归已实现波动率：三个跨度近似长记忆（全文见 references/knowledge-base.md）
## §r1561C · 正文已下沉（全文见 `references/r1561C_信号检测论SDT.md` 与 `references/knowledge-base.md` §r1561C；零丢失，保留路由不掉链）
## r1563C · 正文已下沉（全文见 `references/r1563C_滚动原点评估与时间交叉验证.md` 与 `references/knowledge-base.md` §r1563C；零丢失，保留路由不掉链）
## r1576A · 正文已下沉（全文见 `references/r1576A_LOESS.md` 与 `references/knowledge-base.md` §r1576A；零丢失，保留路由不掉链）
## r1589B · 正文已下沉（全文见 `references/r1589B_隐马尔可夫模型.md` 与 `references/knowledge-base.md` §r1589B；零丢失，保留路由不掉链）
## r1602C · 正文已下沉（全文见 `references/kb/002.md` 与 `references/knowledge-base.md` §r1602C；零丢失，保留路由不掉链）
## r1621C-1 · 正文已下沉（全文见 `references/kb/002.md` 与 `references/knowledge-base.md` §r1621C-1；零丢失，保留路由不掉链）

## r1623C-1 · 正文已下沉（全文见 `references/kb/002.md` 与 `references/r1623C_动态模式分解DMD.md`；零丢失，保留路由不掉链）

## r1625C-1 · 正文已下沉（全文见 `references/kb/002.md` 与 `references/r1625C_霍克斯过程Hawkes.md`；零丢失，保留路由不掉链）

## r1627C-1 · 正文已下沉（全文见 `references/r1627C_回声状态网络ESN.md` 与 `references/knowledge-base.md` §r1627C-1；零丢失，保留路由不掉链）

## r1633C-1 · Copula 相依结构与尾部风险预测：边缘与相依分离（全文见 references/knowledge-base.md）
## r1635C-1 · 函数型时间序列预测 FTS：把整条曲线当一个观测，几何加权分解＋得分外推（全文见 references/knowledge-base.md）
