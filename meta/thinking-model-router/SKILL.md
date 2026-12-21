---
name: thinking-model-router
display_name: 思维模型路由与组合（28 模型 · NONE 优先 · 证伪验收）
display_name_en: Thinking Model Router & Combination
description: >-
  当不确定该用哪个思考框架、候选模型太多、计划/方案需要多视角压力测试，或担心“堆框架表演”时调用：先把问题刻画为 domain + problem_type + 约束，按机制而非习惯路由——默认 NONE 或 1 个主模型（最多 3 个，每个必须回答不同的具名问题）；给出 5 维满意化评分门（问题匹配 30%/输入 20%/时间 15%/干系人 15%/胜任 20%，匹配≥4 且加权≥3.5 才用）、领域速查表、组合协议（预声明顺序/冲突裁决规则、只综合一次）、28 张模型卡（first-principles、pre-mortem、scientific-method、reversibility、probabilistic、steel-manning、systems、theory-of-constraints、TRIZ、JTBD、OODA、Cynefin、red-team、via-negativa、five-whys-plus、Kepner-Tregoe 等）以及统一的“证伪/停止 + 防过度套用”验收。含证据分级（S/M/P/V/A/C/X）与争议框架提示。只管思考模型调度，不涉及 LLM 路由/网关/多模型切换。
version: 1.0.0
agent_created: true
module: TI
modules: TI,DI,RI,EI
---

# 思维模型路由与组合（Thinking Model Router）

> **来源与证据声明（2026-12-21 实拉）**：内化自 GitHub `tjboudreaux/cc-thinking-skills`（MIT，HEAD `7b8fece`，1821★，28 个 Agent Skills）。该仓 `analysis/AUDIT.md` 自审结论：全局有效性 `provisional` / `no_automatic_elevation`；`elevate / AUTO-RETAIN = 0 / 0`；28 个 skill 全部只允许手动调用；`portfolio-v1` 为 0 次模型调用、未运行（quarantine all 28）；历史最好方向 `scientific-method` +4.0pp（skill 0.925 vs placebo 0.885，n=426，McNemar p≈0.00048），**低于 +5pp 效用门槛**；因此**不主张“提高准确率/已被验证有效”，只主张“结构化流程、补漏与防表演”**。另吸收 `product-on-purpose/thinking-framework-skills` 的证据分级/争议框架口径与 `mattnowdev/thinking-partner` 的状态诊断思路（对比见 `references/knowledge-base.md`）。模型卡为中文机制消化，不是原文搬运。

## 一、何时用 / 不用

**用**：① 不确定哪个思考框架合适，容易凭习惯抓一个；② 2 个以上候选看起来都行，需要选一个主模型（或明确 NONE）；③ 高风险、多域问题，一个模型有明显盲区，需要 2–3 个互补模型；④ 自检一段分析是否在“堆框架表演”。

**不用**：① 已经明显命中单一模型（“瓶颈在哪”→ 直接用 TOC 卡），别为路由而路由；② 例行实现/工具操作，没有分析性未知（直接做，NONE）；③ 已进入既定计划，只差下一步动作；④ 纯事实检索、算术、读文档（走检索/计算/阅读，不套框架）；⑤ 用户明确指定了某个模型——直接执行该模型。

## 二、五条总原则

1. **NONE 优先**：默认 0 或 1 个主模型；每次调用思维模型都是一笔认知成本，不是“越全越专业”。
2. **按机制匹配**：看“它回答哪个问题”是否正是当前缺口，不看名字顺口、不看最近读过。
3. **最多 3 个，且一个问题一个模型**：多出来的模型必须回答不同的具名问题（`unique_question`）；同义/近邻模型不叠加。
4. **先写停/证伪条件**：说不出“什么观察会让我放弃这个框架/这个结论”就不该启动。
5. **产出工件，不产散文感想**：每个模型必须留下表、清单、数字、决策或可执行动作；否则视为没跑。

## 三、路由流程（按顺序，前两步能停就停）

1. **短路**：只有一个模型明显按机制命中 → 直接返回它（`outcome: one`）；没有任何模型明显改善工作 → 返回 `NONE`，直接推理。两者都停。
2. **刻画**：记 `domain`（coding / architecture / product / strategy / personal / risk / innovation / argument …）、`problem_type`（diagnose / decide / understand / create / evaluate / predict / optimize / risk）、`constraints`（时间、信息、赌注、可逆性、复杂度）。
3. **按问题类型取候选**（下表；约束冲突时覆盖默认）。
4. **评分门（仅当剩余 ≥2 候选或高风险）**：每项 1–5 分（1=明显不匹配，3=能凑合但有缺口，5=直接命中），权重：**问题匹配 30% · 输入可得 20% · 执行时间 15% · 干系人可用 15% · 正确使用能力 20%**。入选须 **问题匹配 ≥4 且加权总分 ≥3.5**，否则回 `NONE`。总分差 ≤0.25 时选“输入更少、执行更短”的；仍平 → `NONE`（除非它们回答不同互补问题）。
5. **多模型例外**：只有主模型留下明确盲点、且第二个模型有独立角色时才加；**上限 3 个**；优先串行（前一个的输出是后一个的输入），其次并行；每个必须写 `id / role / unique_question`。
6. **预声明退出**：写清放弃信号——强行套用、关键因素被忽略、约 15 分钟得不到新洞见 → 重路由一次或退回 NONE，**不许硬套**。
7. **输出**：按 §五的 schema 交路由结果；如果直接执行了模型，则附上该模型卡要求的工件与验收行。

### 问题类型默认候选（按机制，不按习惯）

| 问题类型 | 首选 → 备选 |
|---|---|
| Diagnose 诊断（故障/根因） | `five-whys-plus` → `scientific-method` → `kepner-tregoe`（需要 IS/IS-NOT 矩阵时）→ `systems`（反复出现时） |
| Decide 决策（多方案） | `reversibility` → `opportunity-cost` → `probabilistic` → `bounded-rationality`（选项多、搜索贵） |
| Understand 理解（结构/认知） | `systems` → `map-territory`（文档与现实的差）→ `cynefin`（连方法域都拿不准） |
| Create 创造/破局 | `first-principles` → `triz`（技术矛盾）→ `effectuation`（资源/手段驱动）→ `via-negativa`（先减后加） |
| Evaluate 评估论证 | `steel-manning` → `socratic`（假设/定义不清） |
| Predict 预测 | `probabilistic` |
| Optimize 优化/提效 | `theory-of-constraints` → `ooda`（时间压力）→ `bounded-rationality`（该停就停） |
| Risk 风险/失败 | `pre-mortem` → `red-team`（已授权安全评审）→ `margin-of-safety`（缓冲） |
| Product 做什么 | `jobs-to-be-done` |
| Competence / 耐久 | `circle-of-competence`、`lindy-effect` |
| 受控推演 | `thought-experiment` |
| 多视角 | 先跑一个主模型；确有盲区才进入 `model-combination` |

**领域速查（domain → 优先）**：bug/根因 → five-whys-plus · scientific-method · systems；架构/选型 → reversibility · systems · lindy-effect · opportunity-cost；功能/路线 → JTBD · opportunity-cost · TOC；战略/竞争 → cynefin · systems · red-team · second-order；个人/职业 → opportunity-cost · reversibility · circle-of-competence · pre-mortem；论证/信念 → steel-manning · probabilistic · socratic · first-principles；安全/灾难 → pre-mortem · red-team · margin-of-safety · via-negativa；创新/矛盾/简化 → first-principles · triz · effectuation · via-negativa。

## 四、组合协议（主模型有盲点时才用）

1. **写未知与缺口**：一句话写决策问题；再写主模型留下的具体盲点（如“失败模式没看”“被放弃的替代方案没算”）。单模型已覆盖就停。
2. **选 2–3 个不同角色的模型**：逐个写 `id / role / unique_question`；只会换个说法问同一件事的模型删掉。优先串行管线（收窄 → 压力测试 → 决定），独立并发检查才用并行。
3. **先锁关系与冲突裁决规则**：pattern 四选一——`sequential` / `parallel` / `nested` / `adversarial`；预声明冲突时谁赢（如：**毁灭性风险 > 证据强度 > 可逆性 > 决策者主权**）。世界观互斥的模型只能串行或对抗，禁止搅成一锅。
4. **各跑各的角色**：每个模型只答自己的 `unique_question`，各记 1 条关键洞见 + 只有它揭示的东西；没有新洞见的模型不再跑。
5. **只综合一次**：写 convergence / divergence / resolution（按预声明规则裁决）/ 单一建议 / 残余不确定 / `stop_reason`。综合完成或继续加模型只会重复确认时停。

**删模型检验**：删掉某个模型后，如果建议、支撑证据、置信度、残余风险、缓解措施**五者全不变** → 删掉它并重新综合。**冲突且无预声明裁决规则 → 不许取平均，只能选主模型或停。**

## 五、输出 schema（路由结果）

```text
outcome: NONE | one | multi
routes:
  - id: <模型 id 或 NONE>
    role: <它干的活>
    unique_question: <只有它能回答的问题>
  - id: <第二/第三个模型，仅 multi>
    role: <互补角色>
    unique_question: <不同的未决问题>
domain: <domain>
problem_type: <type>
constraints: <time / info / stakes / reversibility>
rationale: <一句话说机制为何匹配>
blind_spots: <主模型仍盲的点，若无可写 none>
exit: <何时放弃或重路由>
```

默认填法：`outcome: NONE` + 一个 `id: NONE`；或 `outcome: one` + 一个 route。只有每个模型都有独立角色和不同问题时才用 `multi`。

## 六、28 张模型卡速查（详细骨架见 `references/thinking-model-cards.md`）

| 模型 id | 它问的问题（机制一句话） | 典型触发 |
|---|---|---|
| `bounded-rationality` | 先定“够好”门槛，遇第一个达标就停，不移动球门 | 选项多、搜索贵、该收手 |
| `circle-of-competence` | 这个断言是有据/部分有据/无据？错误代价多大？ | 要写数字/结论但没查过 |
| `cynefin` | 这是哪类问题域？该用 runbook 还是安全试探？ | 方法选择本身不确定 |
| `effectuation` | 从手头手段和可承受损失出发，下一步换什么承诺？ | 新业务、资源少、不确定 |
| `first-principles` | 哪些约束是真物理/法规，哪些只是惯例？ | 行业默认做法挡路 |
| `five-whys-plus` | 有哪些独立致因路径，哪些经得起反事实检验？ | 已定位故障要追根因 |
| `jobs-to-be-done` | 谁在什么情境雇它完成什么进展？ | 做什么功能/产品定位 |
| `kepner-tregoe` | IS/IS-NOT 的区别是什么？或 MUST/WANT 怎么分？ | 故障边界清楚 / 多标准选型 |
| `lindy-effect` | 它活了多久，剩下的预期寿命呢？新方案有不可替代优势吗？ | 技术/实践选型 |
| `map-territory` | 我看的是地图还是领土？地图哪句、领土怎么验？ | 文档/指标/注释与实现冲突 |
| `margin-of-safety` | 估计要留多少缓冲，失败阈值在哪？ | 容量/预算/安全余量 |
| `model-combination` | 主模型缺哪块，2–3 个模型各答什么不同问题？ | 多域、高风险、单模型有盲区 |
| `model-router` | 该用哪个模型，还是 NONE？ | 不确定用哪个框架 |
| `ooda` | 下一个可逆动作是什么，能换来什么信息？ | 动态对抗、时间压力 |
| `opportunity-cost` | 选了它，被放弃的最好替代值多少？ | 有互斥选项 |
| `pre-mortem` | 假定计划已失败，过去时倒推出哪些风险与检查点？ | 发布/承诺前 |
| `probabilistic` | 我的信念是几成？基准率和似然比是多少？ | 预测、判断、更新信念 |
| `red-team` | 已授权范围内，攻击者能走通哪条完整路径？ | 安全评审（授权明确） |
| `reversibility` | 撤销成本多大？错了能恢复吗？不做会永久失去什么？ | 决策分级、快慢决 |
| `scientific-method` | 候选假设各被什么观察证伪？最便宜的区分检查是哪个？ | 故障排查、假设竞争 |
| `second-order` | 然后呢？再然后呢？谁会反应、何时、是否反噬？ | 政策、激励、长期后果 |
| `socratic` | 最卡住的一个问题是什么？哪些能自己查？ | 需求/定义/假设缺失 |
| `steel-manning` | 对方最强版本的论证是什么？什么会推翻它？ | 分歧、评审、信念更新 |
| `systems` | 存量流量、回路、延迟和结构是什么？ | 反复出问题、越治越糟 |
| `theory-of-constraints` | 唯一约束在哪？先 Exploit 还是 Elevate？ | 吞吐/瓶颈/排队 |
| `thought-experiment` | 只动一个变量，机制会推到哪里先崩？ | 低成本受控推演 |
| `triz` | 哪个参数在两种状态各要一个好处？能否分离？ | 技术矛盾、既要又要 |
| `via-negativa` | 先能减掉/停掉什么，才轮到添加？ | 复杂化、堆功能、有害冗余 |

## 七、模型卡五段骨架（内化新模型时照此写）

每个模型卡固定五段，缺一不完整：**When to Use / When NOT to Use / Procedure（编号步骤，最后一步是 stop condition）/ Output（结构化模板）/ Verification（Falsify-stop + Over-application guard）**。

**入库门槛**（吸收自 thinking-framework-skills）：① 有独立、耐用的认知动作，不与册内重复（重复的合并进已有卡的“变体”）；② 带诚实证据等级；③ 产出具体工件而非散文；④ 写明何时不用；⑤ 证据弱/有争议的框架标为**争议框架**：caveat-first、默认仅显式请求时启用，并给替代路线。

**证据分级**（引用时写等级，别把“有名”当“有效”）：`S` 强（重复实验/元分析）· `M` 中（真实证据但窄/相关/现场）· `P` 实践者（广泛使用、可辩护、缺对照证据）· `V` 厂商/品牌方法 · `A` 轶事 · `C` 概念（合理但未证）· `X` 证据不利/矛盾。拆分等级取保守那一半；**人类实验结论不能直接宣称对 AI agent 有效**。

**不洗数据**：不引用脱离原文的数字神话——例如 pre-mortem 流传的“提升 30%”查无实据（常误归 Klein 2007），且相关研究测的是 confidence 不是 calibration；SWOT、ACH、Five Whys、Eisenhower/MoSCoW/Pareto、Cynefin 排序、Reflective Equilibrium、QCA 在证据分级库中列为争议框架（`five-whys-plus` 是本册对 Five Whys 加了“分支/反事实”补丁的版本，但仍是 `P` 级方向）。

## 八、防表演验收（每次路由/使用的最后一步）

- **Falsify / stop**：路由靠习惯或熟悉度而非机制匹配 → 丢弃重评或回 NONE；多模型没有不同 `unique_question` → 合并到最佳主模型；没有可证伪下一步/没有停条件 → 停；整套分析改变不了建议、证据、置信、残余风险、缓解中的任何一项 → 本次调用作废。
- **删模型检验**：见 §四；通不过就删。
- **Over-application guard**：明显命中不路由；永不超 3 个；不引用不在册的模型名；不为“全面”加层；纯事实/计算不走本技能。
- **落地检查（按模型类型）**：风险必须带 owner + 检查点；概率必须带基准率 + 区间；主张必须带来源或“未核实”；措施必须能改变计划。

## 九、与既有技能的分工（避免重复造层）

| 场景 | 用谁 |
|---|---|
| 选框架 / 组合框架 / 防堆框架 | **本技能**（路由与调度层） |
| 因果推断、论证图式、偏差审计、接种/反驳 | `meta/ti-critical-reasoning`（深潜展开） |
| 期望效用、凯利、VaR/CVaR、贝叶斯决策 | `meta/di-decision-tradeoff`（本册 reversibility/probabilistic/opportunity-cost 只给操作骨架） |
| 预测校准、Brier、参考类基率 | `meta/pdi-forecasting` |
| 复盘、AAR、根因回顾 | `meta/ri-retrospective` |
| 对抗质询、红队式提问 | `agent/grill-me`（本册 `red-team` 仅限授权安全评审） |
| 输入指令审计（缺正文/矛盾/空占位） | `engineering/wb-instruction-prior` |

> 模型卡详细步骤、输出模板与证据说明：`references/thinking-model-cards.md`；来源核验、审计数字、GitHub 同类对比与取舍：`references/knowledge-base.md`。