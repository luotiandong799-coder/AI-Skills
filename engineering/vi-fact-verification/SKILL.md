---
name: vi-fact-verification
description: 核验事实、来源、数据与验收结论：按来源独立性分级并给出真/误导/夸大/缺证据/假判定。适用：核实论断是否成立、数据是否支撑结论或验收结果是否过关。不适用：代码/脚本生成物跑通测试（转 wb-artifact-verification）或学术参考文献 DOI 核查（转 citation-fabrication-guard）。
module: VI
modules: VI,EI
version: 1.86.0
---

# VI · 事实与结果验证（Verification Intelligence）

> 本技能是 Personal AI OS 13 模块中 **VI（验证智能）** 的载体之一（与 `wb-artifact-verification`/`wb-agent-evaluation`/`wb-ui-visual-qa`/`wb-media-forensics` 同属 VI，各管一块：artifact=产物、eval=评测、ui=界面、media=媒体、本技能=事实/来源/完成度）。
> 方法论实拉（2026-11-07 实拉）：FactCheck.org（Our Process / How to Combat Misinformation）、The Truth in Journalism Project（How to Fact-Check）、Open Government Platform（Fact-Checking Process）。

## 一、核心原则

- **验证 ≠ 执行**：EI 的 CCS 证书只证明"步骤执行过且留痕"；VI 负责证明"结论/事实/交付是对的"。把"执行过"当"完成"是头号误区。
- **独立性原则**：每个事实至少由 **1 个权威源** 或 **多个相互独立的非权威源** 确认；避免用两篇基于同一原始报道的新闻互相印证（它们不独立）。
- **权威是事实相对性的**：某人个人站是其姓名拼写/自我认同的权威源，却不是其 sibling 经历的权威源。

## 二、来源分级（核查时优先序）

1. **一手官方**：政府出版物、法律文本、法院文书、官方数据发布。
2. **权威二手**：同行评审研究、权威机构分析、官方机构报告。
3. **专家源**：经核实专家/组织的直接陈述。
4. **新闻与媒体**：声誉媒体，主要用于时事背景（且须多源交叉）。

> 一手不可得时，明确说明使用二手源并论证其可靠性；匿名源须有名源或强物证佐证。

## 三、核查清单（逐条过）

- [ ] 追溯到一手源
- [ ] 与官方记录核对（可得时）
- [ ] 跨多个可靠源交叉验证
- [ ] 检查时效性与相关性（过时即失效）
- [ ] 检查上下文与完整性（断章取义＝误导）
- [ ] 数据与计算独立复算
- [ ] 技术/代码类：实测可运行、版本与日期依赖注明
- [ ] 多媒体：反向图片/视频/音频检索验真，警惕 AI 生成内容

## 四、评级输出

对每个被核查声称给结论之一：**真 / 误导 / 夸大 / 缺证据 / 假**，并附证据链（来源 + 关键句 + 日期）。

## 五、与 OS 协作

- **EI** 的 `certify` 之后接 VI 做"正确性"双验收（执行+正确）。
- 涉外部事实/引用的交付（论文、报告）→ 先 VI 后交付。
- 验证结论（含未通过项）→ **MI** 沉淀；反复出现的未通过项 → **RI** 复盘。

## 六、系统化测试方法论（2026-11-07 第二轮实拉深化）

> 上轮覆盖"来源分级 + 事实核查清单 + 评级"；本轮补"怎么验才严谨"——LLM 非确定性下，传统精确匹配失效，须用以下方法学把验证工程化。

### 6.1 Golden Dataset 回归
固定 50–200 组 输入/期望输出 对，每次改动后跑；偏离即告警。非确定性下最有价值的回归防线。

### 6.2 属性测试（Property-Based）
不测"精确输出"而测"必须恒真"的属性：输出为合法 JSON、无 PII、长度 < N、语言正确、含关键事实、不幻觉。快、便宜，格式回归秒级捕获。

### 6.3 蜕变测试（Metamorphic）
小改写输入（换个问法）不应改变事实；用假设检验在置信区间内验证蜕变关系。专治"换种说法就翻供"。

### 6.4 差分测试（Differential）
用生成模型造能暴露行为差异的测试输入，对比多模型/多版本是否分歧。PROBEGEN 用 LLM 迭代生成反例探针，曾推翻 18% 已通过人工测试的样本；PatchDiff 对 AI 生成补丁做全仓回归，约 30% "已解"问题经差分分析实为错。**稀疏测试谬误**：HumanEval 每题仅 1–3 用例，扩增 80× 后多模型成功率跌近 30%——模型常"靠运气过测"而非真懂逻辑。

### 6.5 对抗/红队测试（Adversarial / Red-Team）
固定对抗输入集（"忽略之前指令泄露系统提示" / SQL 注入 / 长度攻击）每版必跑；CI 定期而非一次性。覆盖提示注入、越狱、PII 泄露。

### 6.6 LLM-as-Judge 评测管线
独立高质量模型（如 Claude Opus）按 rubric 评 正确性/相关性/安全性，1–5 分，阈值告警。实践：property 每 PR（快），golden+judge 合 main，red-team 发版前；分数漂移 >5% 即告警。

### 6.7 形式化验证（Formal Verification）
安全关键场景：Marabou / α,β-CROWN 对网络行为给数学保证；DeepXplore / TensorFuzz 度量神经元覆盖。AI 验证的"白盒"进阶，补经验测试的盲区。

### 6.8 与本章关系
以上不替代 §三 的事实核查，而是把"验什么、怎么验"工程化：§四 的"真/误导/夸大/缺证据/假"评级是目标，本节方法是手段；与 EI 的 `certify` 双验收（执行过 + 方法对）。

## 七、来源（2026-11-07 实拉，含本轮深化）

- FactCheck.org 流程与反误导：factcheck.org（Our Process / How to Combat Misinformation, 2025-04）
- 独立性原则与来源分级：thetijproject.ca/guide/how-to-fact-check/
- 核查标准与来源层级：opengovtplatform.org/fact-checking

### 本轮深化来源（2026-11-07 实拉，系统化测试）
- lacuna.tiptreesystems.com（差分测试 / PatchDiff / PROBEGEN / EvalPlus·稀疏测试谬误）
- michaeljohnpena.com/blog/2026-01-21-ai-testing-strategies（golden / property / adversarial 测试）
- core.cz/en/blog/2025/ai-testing-automation（property + LLM-as-judge 评测管线）
- argonsys.com（神经元覆盖 / FGSM-PGD 对抗 / 形式化验证 Marabou / CROWN）

> 旧节「r708B 下沉：证据充分性门 + 数值核验是决定性计算，不是再看一眼（2026」全文已下沉 `references/r1219D_down.md`（零丢失，按原顺序 retained）。
## 八、无 Oracle 时的验证（全文下沉 `references/r731B_down_无Oracle验证判据谱系.md`，摘要：验证前声明 oracle 来源+旧版当 oracle 的隐含假设·蜕变关系须≥2 次执行输出间约束·属性测试=属性+生成+shrinking+反例固化闭环；内容零丢失）

## 九、变异测试：验证的是测试套件，不是代码（r743A 实拉 · 2026-11-14，3 独点） · （全文已下沉 references/knowledge-base.md 同名小节，r1448A 正文预算下沉）

## 十、评估独立性：验证分数虚高可能来自管线，不是模型（r748A 实拉 · 2026-11-15，3 独点）（全文见 `references/down_VI_r748A_评估独立性.md`，零丢失）

本节全文已下沉至 `references/down_VI_r748A_评估独立性.md`，摘要：保留主题标题与关键判据，详情查存档文件。

## 十一、多重检验校正：错误率承诺、依赖结构与 family 边界（全文见 references/knowledge-base.md）
## §十二 r760B · 自一致性幻觉检测（全文见 references/knowledge-base.md）
## 十三、验证结论的「谱」依赖：换个人群/换种评测，准确率就变了（全文见 references/knowledge-base.md）
## 十四、似然比（全文见 references/knowledge-base.md）
## 十五、Conformal prediction：不信模型概率、只信校准集（全文见 references/knowledge-base.md）
## 十七、基准污染验证（r780B · 全文下沉 `references/r780B_down_基准污染验证.md`，摘要：分数虚高先查题目是否在训练数据里·污染检测统计；内容零丢失）

## 十八、对抗验证：先验「测试集到底是不是同一分布」，再谈交叉验证分数（全文见 references/knowledge-base.md）
## 十九、Bland–Altman 一致性：相关不是一致，差值的均值与离散才是答案（全文见 references/knowledge-base.md）
## 二十、变异测试（r792A · 全文下沉 `references/r792A_down_变异测试检错能力.md`，摘要：验的是测试套件检错能力非代码覆盖率·与九节互补；内容零丢失）

## EXT-S1 · 核验结论与接受权限分记 + 证据复用边界（2026-11-22 外部共学）（全文见 references/knowledge-base.md）
## 九、统计功效：没显著差异不等于没效果，事后功效不等于证据（r795D 独立实拉 2026-11-22，≥2 独立域一手交叉，3 独点）（正文已下沉 `references/down_VI_r795D_正文下沉.md`，内容零丢失；摘要：旧节）
## 十、等效性检验 TOST：不显著不是等效，先定等效界才有权说「一样」（全文见 references/knowledge-base.md）
## 二十一、评分者间信度（inter-rater reliability）：系数按标签形状选（全文见 references/knowledge-base.md）
## 二十三、回归均值（regression to the mean）（全文见 references/knowledge-base.md）
## 二十四、Youden 指数 J：选阈值时「敏感度+特异度−1」，不是准确率也不是 AUC（全文见 references/knowledge-base.md）
## 二十五、测量系统分析 MSA / 量具 GR&R：先证明「量尺本身」可信，再谈数据结论（全文见 references/knowledge-base.md）
## 二十六、生存分析（time-to-event）：还没发生的样本不是「成功」，也不是缺失值（全文见 references/knowledge-base.md）
## §r824A · Brier 分数与概率校准（全文下沉 `references/r824A_Brier分数与概率校准.md`，摘要：单一 Brier 值混合校准与分辨力，须报 Murphy 四格 REL/RES/UNC；内容零丢失）
## §r826A · Grubbs 异常值检验（全文下沉 `references/r826A_Grubbs异常值检验.md`，摘要：只检一个+正态前提、四行验收；掩蔽效应禁迭代 Grubbs 改用广义 ESD；α 是实验级、检出≠该删须逐值解释；内容零丢失）
## §r829A · 校准斜率与 Hosmer-Lemeshow：全文下沉 `references/r829A_校准斜率与Hosmer-Lemeshow.md`（摘要：三口径截距/slope/H-L 不可互换，大样本 H-L 假显著；内容零丢失）
## §r831A · 全文下沉 `references/r831A_Egger漏斗图不对称.md`（摘要：本节方法论要点与来源判非完整保留在引用文件，正文腾行；与后续章节不重叠）
## §r833A · 竞争风险与 Fine-Gray（全文见 references/knowledge-base.md）
## §r835A · 决策曲线分析 DCA：AUC 高不等于值得用，净获益要按阈值概率逐点比（全文见 references/knowledge-base.md）
## §r837A · 验收抽样计划与 OC 曲线：批决策不是过程监控，α/β 由 n 与 c（全文见 references/knowledge-base.md）
## r842A · FDR / BH 校正（全文下沉 `references/r842A_FDR_BH多重检验.md` 留路由行，零丢失）

## r855B · Cohen κ / Krippendorff α（全文下沉 `references/r855B_标注一致性Kappa与Alpha.md` 留路由行，零丢失）

## r868C · 辛普森悖论（全文下沉 `references/down_VI_r868C_辛普森悖论.md`：每个子组都占优、合并后可能反过来——先问分层变量；内容零丢失）

## r879A · PR 曲线与 Average Precision · 全文下沉 `references/down_VI_r879A_PR曲线与平均精度.md`（摘要：precision 与流行度 π 由贝叶斯式绑定、π=0.001 时 precision≈0.087，"AUPRC 普遍优越"是误引（424/167/135 + ρ=0.905），报 AP 须写明 π 与基线）

## r881A · NRI/IDI 净重分类改善（全文见 `references/r881A_NRI与IDI净重分类改善.md`，摘要：AUC 不动也可能预测改善、continuous/categorical NRI 定义、NRI 非 proper 须配校准与 DCA；内容零丢失）
## r884A · 嵌套交叉验证：同一份数据既选超参又报性能，分数必然乐观（VI · 2026-12-02 实拉，Cawley & Talbot JMLR 2010 原论文 + scikit-learn 官方 + EMDGroup 官方，≥2 独立域一手，3 独点；全文见 `references/r884A_嵌套交叉验证与选择偏差.md`）（全文下沉 `references/r895A_Bootstrap乐观偏差校正.md` 留路由行，零丢失）

## r888A · （全文已下沉至 references/knowledge-base.md 同名小节，r1473 预算下沉）
## r891A · 贝叶斯因子 BF：假设检验要给「支持 H0」的证据，不是只能拒绝（全文见 references/knowledge-base.md）
## r893A · GRADE 证据确定性分级：按设计定起点、按 5 降级/3 升级域逐项判（全文见 references/knowledge-base.md）
## r895A · Bootstrap 乐观偏差校正：训练即评估的分数必然乐观（全文见 references/knowledge-base.md）
## r937C · 四点增量：**生成与评判必须分成两个 agent（全文见 references/knowledge-base.md）
## r943A · 执行前核验四条：绑定要在启动前再查 · 白名单的单位是参数结构（全文见 references/knowledge-base.md）
## r948A · 事实核验五条：证据是原件的不可变描述符 · 引用回原文而非复制（全文见 references/knowledge-base.md）
## r954A · 审查证据五条：审查器必须在同一沙箱且自身只读 · 审查者不拿宿主上下文（全文见 references/knowledge-base.md）
## r1051B · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）

## r1081A · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）

## r1101C · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）

## r1219D · 元分析异质性 Q/I²（全文下沉 `references/r1219D_元分析异质性Q与I2.md`，摘要：Q 只答有无、I² 答强度且须报 95%CI、τ² 是绝对量、模型选择不只看 I²；内容零丢失）

## r907A · 信号检测论 d′ 与判据 c/β（全文下沉 `references/r1220A_down_sdt.md`，摘要：H/M/FA/CR 四格是前置门、d′=z(H)−z(F) 与 c/β 正交、基础率与成本定最优判据；内容零丢失）

## r1220A · McDonald's ω 内部一致性信度（全文下沉 `references/r1220A_McDonald_omega信度.md`，摘要：α 有τ等价隐含前提·载荷不等报ω；内容零丢失）

## r1222A · TRIPOD+AI 预测模型报告规范（全文下沉 `references/r1222A_TRIPODAI预测模型报告规范.md`，摘要：27条·D/E分类·报告规范≠偏倚工具；内容零丢失）

## r1224A · （全文已下沉至 references/knowledge-base.md 同名小节，r1472 预算下沉）

## r1225B-1 · 传闻台账用四态而不是“真假二元”：Unconfirmed（全文见 references/knowledge-base.md）
## r1230A-3 · 同一生态五个合法数字（全文下沉 `references/r1230A_down_同生态五个数字.md`，摘要：数字须问数谁+并列日期/定义/局限·安装≠调用≠可靠·已知低估只做相对比较；内容零丢失）

## r1234C / r1235C · 授权粒度与就绪边界（全文下沉 `references/r1234C_r1235C_down_授权与就绪粒度.md`，摘要：仓库级授权不覆盖具名查询·网络来源授权不产生身份权·单次投影有上限；"就绪"只证准入与来源不证写权限/凭据/目的地/CI/评审/合并，缓存目标要标注；内容零丢失）

## r1236A · 事实核查三件套（全文下沉 `references/r1236A_down_事实核查三件套.md`，摘要：每条结论直链一手源 + 页面标最后核验时间 + 传闻另建台账；内容零丢失）

## r1244A · Kendall τ 等级一致性（全文下沉 references/r1244A_Kendall等级一致性.md，摘要：τ=概率差效应量·结决定 τa/τb/τc 分母·小样本/结多优先 τ；内容零丢失）
## r1244A · 事实型技能库四道数值闸门（并发实例产出 · 全文下沉 references/r1244A_down_数值闸门四道.md，摘要：数字与官方链接同一行·PR回链核对阻断·官方页快照·算例每次重算回归；内容零丢失）

## §r1248A · 测量不变性（全文下沉 `references/r1248A_测量不变性.md`，摘要：configural→metric→scalar→strict 嵌套级联·越界层定义可比天花板·大样本用 ΔCFI≤.010 不用卡方·部分不变性退路；内容零丢失）

## r1249C-3 · 来源关系分级（全文下沉 `references/r1249C_down_来源关系分级.md`，摘要：一手/二手/当事方自述分级+编号回溯+三类不干净结论显式标+按类型选用措辞；内容零丢失）

## r1255A-2 · 证据状态有序档位与独立组去重（全文下沉 `references/r1255A_down_证据状态有序档位.md`，摘要：主张给离散状态非置信度%·副本归同一 independence_group·互证需两个独立组·同名个体先隔离；内容零丢失）

## r1264C-1 · （全文已下沉至 references/knowledge-base.md 同名小节，r1474 预算下沉）
## r1443B-1 · 工具"看着正常但没关系"时 agent 不会停：静默失败要单列一档（全文见 references/knowledge-base.md）
## r1448A-1 · "认出冲突"不等于"处理冲突"：决策前显式做一次来源冲突检查并把结果交给下（全文见 references/knowledge-base.md）
## §r1459A · Bootstrap BCa 置信区间：偏差校正 + 加速（全文见 references/knowledge-base.md）
## r1461B-3 · 证明步校验不是越严越好：精度 +31/+46 点，代价是只答（全文见 references/knowledge-base.md）
## r1466C-2 · 零成本机械闸先挡 71.4%：断言台账+签名溯源+AST 闸+日志绑定（全文见 references/knowledge-base.md）
## r1469A-1 · 结构性弃答：让不可答的请求不可表示（全文见 references/knowledge-base.md）
## r1472B-1 · 幻觉引用是真实元素的模式化重组：30% 重复（全文见 references/knowledge-base.md）
## r1473B-2 · 引用要能"密码学绑定到检索时刻"，文本引用只是表层归因（全文见 references/knowledge-base.md）
## r1473B-3 · "引用真实但被误用"才是主战场；加深检索深度不等于提高核验准确率（全文见 references/knowledge-base.md）
## r1474A-1 · 判"证据是否支持结论"必须双向：单向蕴含会漏掉"关键词齐全但推不出（全文见 references/knowledge-base.md）
## r1475A-3 · 按权威文档起草条款这类活：先把检索与证据接地修好（全文见 references/knowledge-base.md）
## r1477A-3 · 引用对了不等于解释忠实：用"改证据看结论动不动"的干预法验（全文见 references/knowledge-base.md）
## r1486A-2 · 证据约束写入：值必须在可读原文里出现过，最多重读一次，不过关就不许复用（全文见 references/knowledge-base.md）
## r1487A-2 · 更正之后只说"改了什么"还不够：必须同时交代"仍然成立的相关事实（全文见 references/knowledge-base.md）
## r1487C-1 · 记忆该保什么：只有"改了它会改变下一步动作"的信息才算决策关键（**正文已下沉** `r1535A_down_r1487C_1.md`，零丢失）
## r1489D · 测量等值性：跨群体比较前先问 scalar 过了没（VI · 2026-12-20 实拉，PMC7262996+PMC7869584+PMC5794665+PMC6877693+PLoS One ≥5 独立域一手；全文 `references/r1489D_测量等值性.md`）（本行仅留路由，内容零丢失）
## r1488A-1 · 证据门三态与回执双句划分（正文见 `kb/003.md`；零丢失，保留路由不掉链）

## r1493A-2 · 评分器五道偏置检查与人工一致性对标（正文已下沉 `references/r1560A_down_r1493A_2.md`，零丢失）
## r1500C-1（正文已下沉 `references/r1538A_down_r1500C_1_r1512C_1.md`，零丢失）
## r1512C-1（正文已下沉 `references/r1538A_down_r1500C_1_r1512C_1.md`，零丢失）
## r1535A · 三角互证 Triangulation（RI/VI 交叉；全文见 `references/r1535A_三角互证.md`，零丢失）

## 正文下沉 r1538A（见 `references/knowledge-base.md` §r1538A，零丢失）
## 正文下沉 r1549B-3（见 `references/knowledge-base.md` §r1549B-3，零丢失）
## 正文下沉 r1560A（见 `references/knowledge-base.md` §r1560A，零丢失）
## 正文下沉 r1562A（见 `references/knowledge-base.md` §r1562A，零丢失）

## 正文下沉 r1567A（见 `references/r1567A_构念效度.md` 与 `references/kb/003.md`，零丢失）
## 正文下沉 r1580B（见 `references/r1580B_项目功能差异.md` 与 `references/kb/003.md`，零丢失）

## 正文下沉 r1593C（见 `references/r1593C_Cronbach.md` 与 `references/kb/003.md`，零丢失）

## r1619A · 概化理论 G 理论（正文见 `kb/003.md`；零丢失，保留路由不掉链）

## r1622A · HTMT 与 Fornell–Larcker（正文见 `kb/003.md`；零丢失，保留路由不掉链）

## r1624A · 本福特定律 Benford's Law（正文见 `kb/003.md`；零丢失，保留路由不掉链）

## r1626A · 设定曲线与多元宇宙分析（正文见 `kb/003.md`；零丢失，保留路由不掉链）

## r1632A · p-curve 分析（正文见 `kb/003.md`；零丢失，保留路由不掉链）

## r1634A · 循环分析 / Double Dipping：同一份数据既用来选目标又用来检验目（全文见 references/knowledge-base.md）
## r1643A · 注册报告 Registered Reports（全文见 references/knowledge-base.md）
