---
name: vi-fact-verification
description: 事实与结果验证（Verification Intelligence）。当任务涉及事实声称、外部来源引用、数据/计算结果核对、代码或文件改动验收、或"判断任务是否真正完成"时调用。落实独立性原则与来源分级，识别未经证实的结论，给出"真/误导/夸大/缺证据/假"评级。注意：EI 的 CCS 验"执行过"，VI 验"对不对"——二者互补不重复。
module: VI
modules: VI,EI
version: 1.10.0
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

## r708B 下沉：证据充分性门 + 数值核验是决定性计算，不是再看一眼（2026-11-08 实拉）

> 与既有「证据链 / 来源分级 / 原子主张分解」分工：那些管**怎么找证据、怎么标来源**；本节管**什么时候有资格下"已验证"结论**，以及**带数字/单位的声称该由谁算**。判重：全库 `证据族/来源族` 0 命中，`FEVER` / `NotEnoughInfo` 词边界 0 命中，"拆原子主张"已由 co-learn 豆包线落地 ⇒ 不重复。

- **三态而非二值**：`Supported / Refuted / NotEnoughInfo(NEI)`。FEVER 一手（ACL N18-1074）：**185,445 条**人工核验声称、标注者 Fleiss κ=0.6841、**前两类必须记录构成判断所必需的句子**；NEI 是**一等输出**，不是"暂时没查到"的占位。
- **证据充分性先于判真**：高模型置信度**不得**直接产出二值结论。判真/判假要同时满足 `p(标签) ≥ τ` **且** `证据充分度 s_evid ≥ τ_E`（所需变量是否都可观测）；缺任一，落 NEI 而非硬判。多份高置信证据互相矛盾 → 触发**歧义条件**，不做多数投票。判据：**"没有反证"不构成 SUPPORTED**。
- **置信度要校准并单独报**：温度缩放校准用留出集；ECE 与分类质量**并列报告**——F1 上升但变得更过度自信，不算更可靠。弃权阈值（`when to abstain`）、top-k 截断、风险-覆盖曲线是同一组可调旋钮。
- **"带正确证据"反而更差是硬证据**：FEVER 原文——给出正确证据时标签准确率 **31.87%**，忽略证据反是 **50.91%**。⇒ **检索到证据不等于会用证据**；验证管线要单独评测"证据选择"这一环（Evidence F1），FEVER Score 要求**标签正确 + 证据集完整**双达成，单看标签分会把"蒙对"当"验对"。
- **数值声称交给确定性代码，不交给模型口算**：LLM 生成的数值最常错在**报告期 / 单位 / 口径 / 公式**（不是算术）。管道固定三步：① Verification Planner 声明 `metric / period / unit / operands / computation` → ② Provenance Verifier 把操作数落到**权威事实**（如 XBRL 字段）并从**候选无关的来源**授权公式 → ③ 用约束求解器（Z3）验候选值，输出 `Verified / Violated / Abstain`：**事实或公式无法唯一确定时必须弃权**，不许脑补。不一致时用 **unsatisfiable core** 直接点名冲突的「事实 / 公式 / 候选值」，便于定向修。判据：验收指标是 **false accept（错误数值被放行）**，不是平均分。
- **跨源冲突先对齐口径再比**：单位、人口/总体、地域、期间、阈值、比较基线各自归一；**不对冲突数字取平均**（`$20` 与 `$18` 不报 `$19`，按主源报并附条件）；发布日期 ≠ 所述期间；`Unsupported ≠ Contradicted`、`Mixed ≠ Unverifiable`、`Misleading` 不要求每个细节都假、`Outdated` 必须有时间依据。
- 判据：**一次验证的产出是「标签 + 证据集 + 充分性判定 + 校准后的置信度」四元组**，缺证据集或充分性判定的"已验证"是虚报。

**来源（2026-11-08 实拉，逐串核验）**：
- `aclanthology.org/N18-1074/`（FEVER, Thorne et al. NAACL 2018）— HTTP 200 / 41,998B，命中 185,445·NotEnoughInfo·31.87·50.91·Fleiss·evidence。
- `arxiv.org/html/2608.10213v1`（VeriFin）— HTTP 200 / 213,480B，命中 Abstain·Verified·Violated·Z3·unsatisfiable core·false accept·Provenance Verifier·reporting period·unit。
- 交叉：`github.com/sandbaseai/awesome-workbuddy/.../evidence-standards.md`（权威/邻近性/独立性分维、冲突不取平均、单位归一）；`github.com/moshiur00/claim-polygraph.../PROJECT_SPECIFICATION_AND_PLAN.md`（数值/时间确定性检查、判定分类学）；`ijsrtjournal.com/article/aeris-chart...`（证据充分性门 + 温度缩放 ECE + 矛盾触发 NEI）；`readever.app/zh/blogs/how-to-triangulate-sources`（对齐定义与时间框架、证据族独立性）。

## 八、无 Oracle 时的验证：判据谱系 / 形式约束 / 属性测试闭环（2026-11-09 r731B 实拉，3 独点）

> 来源（≥3 独立域、一手逐字）：`computer.org/csdl/journal/ts/2015/05/06963470/13rRUx0geBw`（Barr et al., IEEE TSE 41(5) 2015《The Oracle Problem in Software Testing: A Survey》，2026-11-09 WebFetch 一手全文）；`earlbarr.com/publications/testoracles.pdf` + `web.eecs.umich.edu/~weimerw/2024-481F/readings/testoracles.pdf`（同论文 PDF 镜像，WebSearch 一手逐字；curl 下载 45s 超时、WebFetch 返回 application/pdf 被丢弃，如实登记不冒充直读）；`hypothesis.readthedocs.io/en/hypothesis-python-4.57.1/quickstart.html` 与 `/en/latest/quickstart.html`（Hypothesis 官方文档两版本，WebFetch 一手全文）。
> 判非：窄串 `oracle problem` / `property-based testing` / `metamorphic relation` / `shrinking` 全库 SKILL.md 0 命中；`metamorphic` / `蜕变` 仅 §6.3 一句（「小改写输入不应改变事实」＝MR 单例），与本轮「判据谱系 / 形式约束 / 属性工程」正交 ⇒ 走「优＝加厚现有」不新建。r708B 的 FEVER 三态 / 证据充分性门 / Z3 数值核验不复用。

### 8.1（r731B-1）★验证前先声明 oracle 来源与「旧版当 oracle」的隐含假设
- **原文**：「We have placed them with **derived test oracles**, because, in practice, metamorphic relations are **usually manually inferred from a white-box inspection of a SUT**」；「Regression testing ... rests on the **implicit assumption that the previous version can serve as an oracle** for existing functionality」；「The biggest challenge in metamorphic testing is **automating the discovery of metamorphic relations**」。
- **判据**：① 验收报告须写明判定基准从哪来（人写期望 / 派生关系 / 参考实现 / 隐式不变量），不能只写「已验证」；② 改版、换模型、换提示规约时旧版输出不能直接当真值——这个隐含假设已失效，须重建基准；③ 蜕变关系靠人工从规格推导，「自动发现关系」是未解难题不是既有能力，禁止把「让验证自己找关系」写进能力承诺。
- **与 §6.3 分工**：那句是 MR 的一个实例（换说法不变事实），本条管**基准来源与假设登记**，是更上一层的验证姿态。
- **提升层**：验证 / 治理。触发词：oracle 来源、derived test oracle、旧版不能当真值、隐含假设、MR 需人工推导、自动发现关系未解。

### 8.2（r731B-2）★蜕变关系是「≥2 次执行 + 输出间约束」，非确定性系统须换关系类型
- **原文**：形式化 `f(x1)o1 f(x2)o2 ... : [expr ∧ k ≥ 2]`；「a constraint on the values of **stimulating the single SUT f at least twice**, observing the responses, and imposing a constraint on how they interrelate」；非数值例 `R_OR: A1=(A2∪A3) ⇒ |A2| ≤ |A1|`（搜索引擎结果集）与 `e^a e^{-a}=1`；「When the SUT is **nondeterministic** ... defining metamorphic relations solely in terms of **output equality is usually insufficient**」→ set intersection / **statistical metamorphic testing**（用统计分析检查关系）。
- **判据**：① MR 必须写成**可执行的两跑对照**（排序不变 / 包含 / 长度不增 / 集合交集 / 统计区间），不是单次输出断言「输出应正确」；② LLM/Agent 输出逐字相等不成立，用 equality 当唯一关系会把正常波动全报成失败；③ 关系不限于数值，非数值的一致性关系同样可机检 ⇒ 无标准答案时优先找「多次执行之间必须成立」的约束。
- **提升层**：验证 / 可复用 Skill。触发词：k≥2、至少两次执行、输出间约束、非数值蜕变关系、非确定性用统计蜕变、equality 不足。

### 8.3（r731B-3）★属性测试把 oracle 缺口转成「属性 + 生成 + shrinking + 反例固化」闭环
- **原文**：Hypothesis 官方「`@given` ... takes a **strategy**, which describes the type of inputs」、「**By default, Hypothesis generates 100 random inputs**」、「Hypothesis doesn't just find *any* counter-example ... it knows how to **simplify the examples** it finds to produce **small easy to understand ones**」；`Falsifying example: test_decode_inverts_encode(s='')` 与 `s='001'`；`decode(encode(s)) == s` 不变量；`@example("")`「ensure that particular edge cases ... are tested every time」「although Hypothesis will **remember failing examples**, **we don't recommend distributing that database**」；`.filter()` 优于复杂条件、`assume()` 丢弃整例、`@composite` 让生成值相互依赖。
- **判据**：① 验收不能只写单个样例；写属性（round-trip / 幂等 / 不变量 / 不崩溃）+ 生成策略 + 最小反例；② 失败反例须**显式固化**为回归样例（`@example`），不依赖本地失败数据库（官方不建议分发）；③ 生成范围贴合真实域，过滤器别宽到丢弃大多数样本；④ 与 §8.2 衔接：属性是「单跑可判」的谓词，蜕变关系是「跨跑」的约束，两者互补而非替代。
- **提升层**：验证 / 工作流。触发词：property-based testing、@given strategy、100 默认样本、shrinking 最小反例、@example 固化、失败数据库不分发。

### 本轮来源（2026-11-09 r731B 实拉）
- computer.org/csdl/journal/ts/2015/05/06963470/13rRUx0geBw（Barr et al. IEEE TSE 2015，WebFetch 一手全文逐串）
- earlbarr.com/publications/testoracles.pdf · web.eecs.umich.edu/~weimerw/2024-481F/readings/testoracles.pdf（PDF 镜像，WebSearch 一手逐字；直读失败如实登记）
- hypothesis.readthedocs.io/en/hypothesis-python-4.57.1/quickstart.html · /en/latest/quickstart.html（官方文档，WebFetch 一手全文）

## r937C · 四点增量：**生成与评判必须分成两个 agent、主观标准要先拆成可打分维度再加权、评估器用 few-shot 打分样例校准、每轮迭代显式选择"精修还是转向"**（来源：Anthropic Labs《Harness design for long-running application development》2026-03-24，`anthropic.com/research/harness-design-long-running-apps`，2026-11-18 实拉，272,971 B / hash `215ff96c687d`）

- **★自评不可信是结构性的：让同一个 agent 评自己的产出，它会"自信地夸奖"，哪怕人类看来平庸；修法不是提醒它谦虚，而是把生成与评判拆成两个 agent，并把评判方单独调成苛刻**：原文的判断很直接——**"把独立评估器调得更怀疑，比让生成方对自己苛刻要容易得多"**；而且拆开只是起点（评估器本身也是 LLM，天然偏向 LLM 产出），**必须有外部反馈，生成方才有具体东西可迭代**。→ 判据：**"你再严格检查一遍"是无效指令**；**要的是角色分离 + 评估标准 + 外部工具**。**提升层**：模型（评判结构）。
- **★主观质量要拆成可打分维度并显式加权：设计质量 / 原创性 / 工艺 / 功能可用性四维，把权重压在本就平庸的维度上，并明确惩罚"AI slop"特征**：原文对每维给了可判定的问法（是否像一个整体而非零件拼装 / 是否有自定义决策而非模板与库默认 / 排版层级·间距·对比度 / 不看美观能否找到主操作并完成任务）；**权重上刻意压低"工艺/功能"（模型默认就能过），抬高"设计质量/原创性"**，并把"紫渐变+白卡片、未改动的现成组件"列为扣分项。→ 判据：**"好不好"没法一致回答，"是否符合我们的原则"可以**；**维度和权重写下来，评分才可复现**。**提升层**：可复用 Skill（评分表）。
- **★评估器要用带分数拆解的 few-shot 样例校准，否则分数会随迭代漂移**：原文用"详细分数拆解"的样例把评估器判断对齐到自己的偏好，效果是**减少跨轮次的分数漂移**。→ 判据：**没有校准样例的打分，等于每次换了一把尺子**；**先给 3–5 个已打分的样例，再让它评新的**。**提升层**：工作流（评估器校准）。
- **★每轮迭代后必须显式二选一：分数趋势向好 → 在当前方向上精修；方向本身不行 → 整体转向另一套方案**；原文一次生成跑 **5–15 轮**，且明确提醒 **"最好的一版常常不是最后一版"**（实现复杂度会随轮次上升，作者多次更偏爱中间版本）。→ 判据：**迭代不是"一直改到不能再改"**；**保留中间版本、按分数而非轮次选终稿**。**提升层**：工作流（迭代策略）。

## r943A · 执行前核验四条：绑定要在启动前再查 · 白名单的单位是参数结构 · 校验器不得成预言机 · containment 看最严那层（来源：OpenClaw 官方《Exec approvals — advanced》`docs.openclaw.ai/tools/exec-approvals-advanced.md` 28,230 B / `3745c66e1320` +《apply_patch tool》`docs.openclaw.ai/tools/apply-patch.md` 4,785 B / `d57de7c8f067`，2026-11-18 实拉）

- **（r943A-1）批准的"那个文件"不等于要跑的"这个文件"——绑定必须二次核验**：原文流程是**评审时绑定每个已解析命令段的可执行文件，启动前再核验一次**；受保护的可执行只认**解析后的真实路径身份**，**可写的可执行还要比对内容哈希**；节点侧的身份检查覆盖从本地策略评估到派发的全过程。→ 判据：**审批与执行之间存在时间窗，窗口内换文件＝绕过审批**；凡"批准对象是路径"的地方，执行前都要用真实路径＋内容指纹复核，绑定失败一律拒绝而不是放行。**提升层**：工具（执行安全）。
- **（r943A-2）安全白名单的单位是"参数结构"，不是"命令名"**：`safeBins` 只收 **stdin-only** 的流过滤器（默认 `cut`/`uniq`/`head`/`tail`/`tr`/`wc`），并且**拒绝位置参数与路径样 token**、执行时把 argv 当**字面量**（不 glob、不展开 `$VARS`）；必须从**可信目录**解析（默认仅 `/bin`、`/usr/bin`，`PATH` 条目**永不自动信任**，Homebrew/usr/local 等要显式加入）。原文明确禁止把**解释器/运行时**（`python3`/`node`/`ruby`/`bash`/`sh`/`zsh`）放进 safeBins，`awk`/`sed`/`jq` 因语义无法证明"仅 stdin"而**永远拒绝**。→ 判据：**"这条命令看起来无害"不算理由**，能读文件、能执行子命令、能加载代码的一律走显式白名单＋人工审批。**提升层**：工具（权限设计）。
- **（r943A-3）校验器不能变成"文件存在性预言机"**：原文的设计取舍值得抄——argv 校验"**depends only on the argument structure (no host filesystem existence checks)**"，理由正是"**prevents file-existence oracle behavior from allow/deny differences**"。→ 判据：**同一个非法请求，若目标存在与不存在给出不同结果，校验器本身就成了探测工具**；安全校验应保持"只看结构、不碰环境、零副作用"。这条同样适用于我们自查脚本与接口鉴权：**先校验格式，再谈存在性，别把两者混在一个返回里**。**提升层**：模型（安全推理）。
- **（r943A-4）containment 四层各管一段，改一层不等于收敛；核验要看最严那层**：①`tools.exec.applyPatch.workspaceOnly`（host 默认 **false**，即默认允许工作区外路径）；②`tools.fs.workspaceOnly`（**独立生效**，清掉一个另一个仍在）；③**会话权限模式**（显式覆盖前两者：`full` 取消、`guarded`/`workspace` 收敛、`read-only` 直接不暴露该工具）；④**required roots 与沙箱边界**（**任何模式都压得住，连 `full` 也抬不掉**）。原文点睛："**Setting `tools.exec.mode: "full"` does not lift the `apply_patch` workspace boundary**"。→ 判据：**"我以为已经限制住了"要回答的是"四层里最严那层是什么"**；只想改一层就当收敛完成，是典型的假绿。**提升层**：工作流（边界核验）。

## r948A · 事实核验五条：证据是原件的不可变描述符 · 引用回原文而非复制 · 上传与引用分两步 · 证据迁移先预览 · 读取预算下身份不裁（来源：OpenClaw 官方《Knowledge evidence files》`docs.openclaw.ai/plugins/knowledge/evidence.md` 5,956 B / `fea409f27429` +《Knowledge tools》`docs.openclaw.ai/plugins/knowledge/tools.md` 25,115 B / `51fc15eb0035`，2026-11-18 实拉）

- **（r948A-1）证据是"原件 + 不可变描述符"，ID 由路径、内容哈希、来源归属共同决定**：每条来源保留**原始文件**，描述符含 retained path、**SHA-256**、origin attribution、可选 filename/media type/size；记录用 **descriptor ID** 引用，可加**行区间**（inclusive）、**精确引文**、**引用专属 attribution**；**无证据条数上限、无来源长度上限**；**页面可以没有证据，claim 与 relationship 必须有**；因为路径与来源归属都参与 ID，**相同字节来自不同来源仍是两个来源**；字节被改动或脱敏必须**新描述符**。→ 判据：**"同一份文件"要按来源判，不按字节判**；共享同一份原文不等于共享同一条证据。**提升层**：工作流（核验）。
- **（r948A-2）引用是定位器不是副本；摘要不构成访问权**：引用解析发生在**分区授权之后**，descriptor 的摘要是**身份**不是访问凭据——"复制一条记录并不复制它的来源"；`knowledge_evidence_read({id, path, sha256})` 读留存原文段落，可带 `startLine`/`endLine`，返回段落与行区间；分页延续用 `nextCursor`，且**续读必须带同一 id / path / hash**。→ 判据：**"我能引它"与"我能读它"要分开验**；核验结论必须能落回到可复读的原文段落。**提升层**：工具。
- **（r948A-3）上传与引用是两步，中间失败会留孤儿原件**：`knowledge_attach_file` 要 **filePath + 观察到的 sha256 + 新 request UUID + filename + attribution + 观察到的 expectedVaultId**，只接受宿主工作区内**常规文件**（pinned 时限 `fsPolicy.root`），**拒绝符号链接/硬链接**、沙箱路径与 operator 动作，也不授予任意 Gateway 文件访问；`knowledge_attach` 按 **≤48 KiB 解码**顺序分块，分块 journal 进 `state.sqlite`，重试比对 **offset / hash / size / final flag / metadata**——**分块大小限的是一次调用不是文件**；最终块安装完整原件且**不覆盖已有文件**；**上传不发布页面**，要再用 `knowledge_save_page` 的 `attachments` 追加（revision 检查仍生效）；**失败或丢弃的页面保存不删已上传原件，也没有自动附件 GC**。→ 判据：**"已落库"≠"已引用"**；孤儿原件要靠显式盘点，不能指望系统回收。**提升层**：工具。
- **（r948A-4）证据集迁移是"换表示"，不是"清证据"**：`knowledge_reconcile_evidence` 需要精确 **vault / ontology fingerprint / revision / hash / request UUID / reason**；先读整页 + Timeline + annotations + 相关原文段落；先 `dryRun: true` 选 `compact` 或 `expanded`（只改表示形态时省略 `evidence`），**预览不发布任何东西**，看字节与关联计数；要替换 active 页的支持集，必须给出**审阅过的完整 evidence 集合**，**历史 Timeline 语句与当前 State 都要保住**，annotation 证据自动跟随；原文明确 **"不要因为正文不再提到某来源就删它"**；应用时 `dryRun:false` + 同一套当前前置条件，正文、无关元数据、源文件、描述符、其他记录、旧修订**全部保留**；claim/relationship 的支持关系走 corrections / annotate，**不走这个工具**；**没有自动批量迁移、引文裁剪或来源删除**。→ 判据：**证据迁移的默认是"换形态、留全集"**；裁剪与删除永远显式且不可批量。**提升层**：工作流。
- **（r948A-5）读取有响应预算，但身份字段永不裁、省略必须可枚举**：列表行只给 **id + revision + 哈希前 16 位**，而这已够用作写栅栏——`expectedHash` 接受完整哈希或**≥16 位小写前缀**，更短直接拒；`knowledge_record` 的 `maxChars` 默认 **12,000** 只压缩正文，**身份与元数据永不裁**；`includeEvidence` 给定位器+短摘录共 **4,000 字符**，`evidenceOffset` 每响应 **20 条**；**跨块要比较 hash，记录变了就重头读**，**绝不用不完整正文替换整页**；为塞进预算而略掉的证据在 **`omitted`** 里点名。→ 判据：**分页读的完整性靠 hash 校验，不靠"读到末尾"**；"省略了什么"必须能列出来，否则等于悄悄改内容。**提升层**：工具。

## r954A · 审查证据五条：审查器必须在同一沙箱且自身只读 · 审查者不拿宿主上下文 · findings 即完成且不许换引擎 · 补丁要写成可判定前置条件 · 本地检查≠线上健康（来源：OpenClaw 官方《Auto Review》`docs.openclaw.ai/tools/autoreview.md` 5,954 B / `65b745f8159f`、《apply_patch tool》4,785 B / `d57de7c8f067`、《Inspect and diagnose plugins》11,107 B / `3fb180e7262b`，2026-11-19 实拉）

- **（r954A-1）审查器必须跑在"被审对象的同一沙箱"里，而且它自身必须只读**：`autoreview` 由 helper 在**调用会话的沙箱内**捕获并复核仓库改动，评审器经**受限的 `openclaw agent exec`** 运行，完整输出回传给同一 helper 做校验。资格审查很硬：**仓库本地的同名 `autoreview` skill 不合格**（必须是当前官方包，装在 `~/.agents/skills` 或受管安装/技能库，且自定义 state 目录下 `~/.agents/skills` 不被发现）；**SSH 沙箱的文件上传不算只读挂载**；**用 mounts/tmpfs 覆盖该包也视为不可用**；**原包不能通过 guest 工作区或挂载可写，可写的 original 或 copy 别名都取消资格**（安装器符号链接可接受，前提是目标在宿主或只读）。→ 判据：**审查结论的可信度来自"审查器自己没被改"，不是来自它自称在审**。**提升层**：工具/工作流。
- **（r954A-2）审查者拿不到宿主上下文，这是设计不是缺陷**：评审器得到**空私有工作区、无宿主工具、无选中 skills、无注入的 workspace 上下文**，provider 凭证留在宿主；**沙箱输出无法提供宿主配置、凭证、可执行路径或运行时授权**；也不允许用宿主 Git 操作替代沙箱里 staged/unstaged/untracked 的真实状态。→ 判据：**审查者的信息面越小，结论越可复用**；把宿主环境递给它，等于让被审对象替自己作证。**提升层**：工作流。
- **（r954A-3）"有 findings"是完成，任何执行异常都不许换引擎、不许静默截断**：**findings 就是一个已完成的审查**；`failed / interrupted / oversized / mismatched / incomplete` **一律是 error，且绝不触发另一个引擎**；报告与状态超过 **8 MiB** 显式失败并给"拆分审查"诊断，**findings 与保留的 provider/pass 报告绝不被静默截断**；超时是**每 pass** 的限制，整体受发起轮次的生命周期与 Stop/权限撤销约束。→ 判据：**"换个模型再审一遍"不是补证，是把第一次审查作废**；要么拿到有效报告，要么如实报 error。**提升层**：模型/工作流。
- **（r954A-4）补丁要写成"可判定的前置条件"，别只写内容差异**：`*** Add File:` 与非自身的 `*** Move to:` **要求目标路径不存在**——要替换就**在同一次补丁里先 delete 再加/移**；`*** Move to:` 必须紧跟在它的 `*** Update File:` 头行之后；`*** End of File` 标记该 hunk **跑到文件末尾**（仅 EOF 追加时用）；工作区内**更新可以跟随目录别名**，但**新增与移动到新文件拒绝别名父目录**，删除末级符号链接只删链接本身，经别名 move 到同一文件按原地更新处理。→ 判据：**"改错文件"多数不是内容写错，是存在性/路径前提没写成条件**。**提升层**：工具/工作流。
- **（r954A-5）"本地检查通过"不等于"线上健康"，三种诊断的证据强度不同**：`plugins inspect` 默认**不 import 运行时**，只报元数据快照（`enabled/disabled/error` 是快照标签，不是"模块已加载"）；加 `--runtime` 才加载模块，且结果标 `inspectionScope: "cli"`——**只代表这个 CLI 进程的加载**，**不代表 Gateway**；Gateway 状态要另查 `plugins.list` RPC（JSON 里另存 `gatewayRuntime`，不可用为 `null`）。`plugins doctor` 加载模块但**不激活、也不查询运行中的 Gateway**，通过后仍须 `openclaw health` 看运行时隔离与回退。→ 判据：**配置检查 / 本地模块加载 / 线上运行时是三层证据，任何一层都不能替另一层背书**；报告"已通过"时必须写明是哪一层通过。**提升层**：工具/工作流。

## r1051B · 证据按"人真的投入了什么"加权，而不是按是否被编辑收录（来源：github.com/mvanhorn/last30days-skill README 36,604B / `c169817a7a9a`，2026-12-03 r1051B 本轮实拉真文；逐串命中 `A Reddit thread with 1,500 upvotes is a stronger signal than a blog post nobody read` / `A TikTok with 3.6M views tells you more about what's culturally relevant than a press release` / `Polymarket odds backed by $66K in volume are harder to argue with than a pundit's guess` / `The synthesis ranks by what real people actually engaged with. Social relevancy, not SEO relevancy.`）
- **★权重来自"注意力与真金白银"，不是来自是否被索引**：**1500 赞的帖子 > 没人读的博客；360 万播放 > 新闻稿；6.6 万美元成交量的赔率 > 评论员猜测**。→ 判据：**给证据排序时先问"有多少人为此付出了注意力/钱"**；SEO 排名、是否被大站转载、措辞是否权威，都是弱信号。对"某话题现在到底怎样"这类问题，**互动量是可量化的置信度代理**。
- **★不同来源回答不同问题，不能互相替代**：社交源给"无滤镜观点+票数"，视频给"长内容里可引的原话"，预测市场给"概率"，代码托管给"提交速度/发布记录"。→ 判据：**多源不是为了凑数投票，而是各补一个维度**；用博客替代论坛会丢掉反对意见，用新闻稿替代播放量会丢掉真实接受度。
- **提升层**：工作流（证据加权与来源分工）/ 可复用 Skill（"参与度即权重、来源各管一维"）。触发词：upvotes 权重、views vs press release、Polymarket volume、social relevancy not SEO、engagement signal。

## r1051B · "秘密信号"只在反常或未发布时才成立：专利与招聘页是弱证据，不是预言（来源：同上 last30days README；逐串命中 `A filing becomes a Patent Secret Signal only when it is out of character for the company or describes something it has not shipped or announced` / `roles that hint at something unannounced become Jobs Page Secret Signals`）
- **★弱信号的成立条件要写死**：专利**只有在"对公司反常"或"描述尚未发布/宣布的东西"时**才算信号；招聘岗**只有"暗示未宣布之事"时**才算。→ 判据：**默认把专利/招聘当噪音**，只有满足反常性或"未发布"两个条件之一才升级为证据；否则一家公司每月几十件专利会把所有结论都"预测"一遍。
- **★弱证据只能做"值得一查"的线索，不能直接下结论**：它们的价值是**给假设排序**，不是证明假设。→ 判据：报告里把这类信号单列并标"推测"，与已发生事实分开；要升级为结论，必须再找到发布记录、采购/合作公告等直接证据。
- **提升层**：工作流（弱信号门槛）/ 可复用 Skill（"反常或未发布才算信号"）。触发词：Patent Secret Signal、out of character、not shipped or announced、Jobs Page Secret Signal、弱证据只做线索。

## r1081A · 来源状态账：八个失败态都不等于"没有"，计数也不等于结果（来源：GitHub `mvanhorn/last30days-skill`·`skills/last30days/SKILL.md` v4.9.0（SHA `2b8f766f201ca240f87cf7601aee405863ad66a1`），2026-12-04 r1081A 一手实拉；逐串命中 `no-results` means clean completion with zero matches / `partial`, `rate-limited`, `auth-failed`, `unreachable`, `timeout`, `schema-drift`, `skipped-unconfigured`, and `error` do not establish that a source was quiet / Never say "nothing on X/Reddit/YouTube" for those states / The footer has counts, not outcomes）

- **★否定结论只允许建立在 `no-results` 上**：只有"干净跑完且零命中"才能说这个源没有内容；`partial / rate-limited / auth-failed / unreachable / timeout / schema-drift / skipped-unconfigured / error` 八种状态全都属于"没覆盖到"，不能支撑"没有"。→ 判据：**"没搜到"与"没搜成"是两种证据**——把限流、鉴权失败、超时写成"该平台无讨论"，是把缺口洗成了结论。**提升层**：模型（否定结论的成立条件）/ 工作流（来源状态台账）。
- **★来源计数是产量，不是结果**：footer 里的条目数只说明返回了多少条，不说明每个源成功还是失败；必须逐源读 `Partial Coverage` 与 `source_status`，不能用"10 源 200 条"掩盖其中 8 源被限流或鉴权失败。→ 判据：**总数好看时最容易漏掉覆盖缺口**；报告里按源列"成功/零命中/失败态"三列，失败态单独标"未覆盖"，不折算成零。**提升层**：工具（状态字段）/ 可复用 Skill（报告覆盖度模板）。

## r1081A · 一手证据优先：本人发言是一等证据，互动关系在零赞时也成立（来源：同上 SKILL.md；逐串命中 `First-Party Posts are First-Class Evidence` / weigh the subject's own `from:{handle}` posts as primary signal / `interaction:→@handle` denotes the subject's reply/mention and is a relationship signal even at near-zero engagement / Do not substitute third-party coverage for the subject's available voice / if identity is uncertain, say so）

- **★研究人或组织，先取本人/官方在窗口内的原话**：第三方报道只能补充，不能替代当事人可获得的发言；要说"本人安静"，必须拿出"已检查且窗口内无帖"的证据，否则列出未检查的源。→ 判据：**用别人的转述代替本人声音，等于把二手解读当一手事实**。**提升层**：工作流（取证顺序）/ 模型（证据层级）。
- **★互动是关系信号，不按热度过滤**：`interaction:→@handle`（本人的回复或提及）即使接近零赞也说明真实关系；排序可以按投入度，但关系边要单列，不能因为互动量低就丢掉。反过来，任何一条无法确认是同一人的内容都不得采用，宁可标"身份未核实"。→ 判据：**热度决定"多少人看见"，互动决定"谁和谁有关系"**——两者混在一张榜里会同时误判影响力与关系。**提升层**：工作流（关系边单列）/ 可复用 Skill（人物研究取证表）。

触发词：source_status、no-results、partial coverage、rate-limited、auth-failed、schema-drift、skipped-unconfigured、计数不是结果、否定结论、first-party、from:handle、interaction:、关系信号、身份未核实。

## r1101C · 引用核验先用零成本逐字闸门拦三类假引用；判断题默认驳回、外部知识不可采信、足额支持要四要素齐（来源：raw.githubusercontent.com/tonydzi/verbatim-citation-gate/master/README.md 19,596B `aa45a958431d`，2026-12-05 r1101C 一手 raw 实拉；逐串命中 `fabricated` / `a frankenquote — every word is real, but the sentence was stitched together` / `misattributed — a real quote lifted from a different document` / `A judge model ... waves all three through` / `the match is contiguous, not bag-of-words` / `Default-refute` / `Outside knowledge is inadmissible` / `Full-strength support` / `If the judge's output does not parse it fails closed` / `A found verdict only means the words exist in the document. It does not mean the claim is true.`）

- **★引用先过确定性逐字闸门（零 token、零依赖），只把"真存在但够不够"的少数送模型**：归一化折叠大小写、弯引号、破折号与空白（数字与 `%` 保留），用**连续子串**而非词袋匹配。三类必须分开判：`fabricated`（原文没有）、`frankenquote`（每个词都真但句子是拼的）、`misattributed`（真引用来自另一份文档）——后两类正是 LLM 判断题最容易放过的，因为它们"读起来很支持"。→ 判据：**先问"这句话在不在"，再问"它撑不撑得住"**——把可确定性判定的事交给正则，模型只处理真正需要判断的残余；`found` 只证明词在文中，不证明论断为真，这两层结论不能合并。与 §r948A 引用回原文分工：那条管证据指向不可变原件，本条管**指向之后先做逐字校验**。→ **提升层**：工具（闸门）/ 工作流（分级核验）。触发词：逐字闸门、frankenquote、张冠李戴、连续匹配非词袋、found 不等于真。
- **★判断题三条硬规则：默认驳回（起始判"不支持"，引用自己挣到 supports，平局算不支持）／外部知识不可采信（世界上真 ≠ 本文撑得住）／足额支持要人群、方向、量级、确定性四项一致，否则最高只给 `partial`**（子群→全体、相关→因果、"可能"→"确实"三者都只能降级）；判断题输出解析不了就 **fail closed**，绝不算支持。→ 判据：**模糊判断要预设"不支持"才有鉴别力**——默认通过等于橡皮图章；四要素是把"感觉够"拆成可逐项反驳的清单；fail-closed 是因为"解析失败"最容易被当成"没意见"。→ **提升层**：模型（判断纪律）/ 可复用 Skill（核验提示词）。触发词：default-refute、默认驳回、外部知识不可采信、足额支持、四要素、partial 封顶、fail closed。
