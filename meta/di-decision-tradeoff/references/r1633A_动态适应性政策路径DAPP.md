# r1633A · 动态适应性政策路径 DAPP（全文与一手来源）

> 学习日期：2026-12-27｜模块：DI｜落地：`meta/di-decision-tradeoff/SKILL.md` §r1633A-1（v1.53.0）
> 判重五重锁：全库 `DAPP`/`Dynamic Adaptive Policy Pathways`/`自适应政策路径`/`Adaptation Tipping Point` 0 专节；GH 自用仓 `luotiandong799-coder/AI-Skills` `gh search code "Dynamic Adaptive Policy Pathways"` 0 命中；豆包自留地 0 落地；四态=增（加厚现有）。

## 一、一手来源逐字证据（≥5 独立域）

1. **Haasnoot, Warren & Kwakkel 2019, Chapter 4《Dynamic Adaptive Policy Pathways (DAPP)》**（Springer, Decision Making under Deep Uncertainty, pp.71–92, DOI 10.1007/978-3-030-05252-2_4；乌得勒支大学开放库 PDF `https://research-portal.uu.nl/ws/portalfiles/portal/237168501/978-3-030-05252-2_4.pdf`）：
   - "DAPP is a DMDU approach that explicitly includes decision making over time. The essence is proactive and dynamic planning in response to how the future actually unfolds."
   - "DAPP explores alternative sequences of decisions (adaptation pathways) for multiple futures and illuminates the path dependency of alternative strategies. It opens the decision space and helps to overcome policy paralysis due to deep uncertainty."
   - "Policy actions have an uncertain design life and might fail sooner or later to continue achieving objectives as the operating conditions change (i.e. they reach an adaptation tipping point (ATP)). Similarly, opportunity tipping points may occur."
   - "DAPP supports the design of a dynamic adaptive strategy that includes initial actions, long-term options, and adaptation signals to identify when to implement the long-term options or revisit decisions."
   - "ATP, and therefore also DAPP, address the need to be less scenario-dependent by refocusing the policy analysis process away from an assessment of what may happen when and towards identifying the general conditions under which a policy will fail (referred to as 'adaptation tipping point conditions' (Kwadijk et al. 2010)). Scenarios are then used to assess when this may happen."
   - "DAPP integrates two partially overlapping and complementary adaptive planning approaches—Dynamic Adaptive Planning (Walker et al. 2001, Chap. 3) and adaptation pathways (Haasnoot et al. 2012). Also central to the approach is the concept of Adaptation Tipping Points (Kwadijk et al. 2010)."
   - "Multiple pathways are typically visualized in a metro map or decision tree, with time or changing conditions on one of the axes."
2. **Haasnoot, Kwakkel, Walker & ter Maat 2013, Global Environmental Change 23(2):485–498**（农业信息所著录摘要 `https://agri.nais.net.cn/literature/agrinstl/J20130718040788.html`）：
   - "According to this paradigm, a planner should create a strategic vision of the future, commit to short-term actions, and establish a framework to guide future actions. A plan that embodies these ideas allows for its dynamic adaptation over time to meet changing circumstances."
   - "We base our approach on two complementary approaches for designing adaptive plans: 'Adaptive Policymaking' and 'Adaptation Pathways'. Adaptive Policymaking is a theoretical approach describing a planning process with different types of actions (e.g. 'mitigating actions' and 'hedging actions') and signposts to monitor to see if adaptation is needed. In contrast, Adaptation Pathways provides an analytical approach for exploring and sequencing a set of possible actions based on alternative external developments over time."
3. **《Lessons from a decade of adaptive pathways studies for climate adaptation》**（Global Environmental Change, S0959378024001110, BOX 与 §3.3.2）：
   - "The key questions that underpin DAPP are: Under what conditions does the existing situation or actions in the plan no longer meet objectives and reach an adaptation threshold (also referred to as adaptation tipping point) that requires further adaptation? What are alternative follow-up actions and pathways? How do changing conditions (e.g. climate, population, values) and shaping actions influence the solution space? What are pivotal decisions, including decisions with large path-dependency? How can options be kept open?"
   - "Based on this analysis, near-term action and long-term options are identified as part of an adaptive plan. The plan is complemented with indicators to monitor and derive signals about progress and changing conditions that may require new actions. DAPP enables initial decisions to be made that do not lock in investment, thus leaving flexibility to change path and avoiding maladaptation."
   - "Metro map: shows options, lock-ins and potential transfers to other options and pathways, similar to a metro/subway route map."（另列 decision tree、bar-plot、timeline、solution space 五种可视化）
   - "Ways forward include accounting for interacting pathways and transformative adaptation."
4. **《Strategic adaptation pathway planning to manage sea-level rise and changing coastal flood risk》**（Journal of Environmental Management / ScienceDirect S1462901118303678，RDM+DAPP 组合）：
   - "An adaptation tipping point is reached when a policy no longer achieves the decision-makers objectives, signifying that a new option needs to be implemented (Kwadijk et al., 2010). The year at which the adaptation tipping point is projected to occur is called the 'use-by year' (Haasnoot et al., 2015)."
   - "Scenario discovery can provide multi-dimensional descriptions of adaptation tipping points which may inform the development of technical signpost indicators."
   - "Transient scenarios uncovered limitations of seemingly robust adaptation policies, where historical path dependencies may constrain the rate of adaptation and the extent to which future coastal flood impacts can be successfully managed."
   - "However, the nuances and subjectivity of lived values means that ongoing engagement with residents is essential as part of a combined RDM and DAPP approach."
5. **《A transdisciplinary modeling framework for the participatory design of dynamic adaptive policy pathways》**（Renewable and Sustainable Energy Reviews / ScienceDirect S0301421520301075）：
   - "The methodology achieves dynamic robustness by using (i) the concept of 'sell-by' date, which is the date after which a policy starts to perform poorly and an alternative policy is implemented, and (ii) a monitoring system which allows the end-user to monitor real-world critical contextual evolutions that trigger the initiation of the policy adaptation process."
   - "The presented toolbox updates the policy adaptation map showing only the available options from the last timeframe a policy is implemented and forward. This means that opportunities and dead-ends are explicitly visualized in a stakeholder-friendly fashion."
6. **Global Tipping Points Report 2023 §3.3.3.3**（`https://report-2023.global-tipping-points.org?p=2328/`）：
   - "Dynamic Adaptation Policy Pathways (DAPP) (Haasnoot et al., 2013; Schlumberger et al., 2022) support adaptive actions before crossing a tipping point. EWS can support such adaptive governance with timely information about the status of the tipping system as it moves towards the tipping point."

## 二、三条独点

1. **反转问法：从「最可能未来」到「政策失效条件」**。ATP 是当前行动不再达成目标的边界条件，情景退为「估计何时抵达」的工具；同时存在机会转折点。这使其不依赖单组情景、能破「等确定性再行动」的决策瘫痪。
2. **路径地图＝跨时间可切换的行动序列，显式暴露路径依赖与死胡同**。近期承诺＋长期期权＋路标（signpost）与监测阈值构成自适应计划；与 RDM 组合时 scenario discovery 给 ATP 多维条件、瞬态情景给 use-by 年，技术与社会价值都可作路标。
3. **边界与落地四件**。局限：模型与利益相关者依赖、社会价值主观、交互路径与转型式适应仍未充分解决。落地四件＝① 目标与不可接受阈值；② 行动清单＋多情景下 ATP 条件与 use-by 年；③ 路径图（含锁死/死胡同）＋近期动作/长期期权；④ 路标指标、阈值与复查节奏。与 r1615A IGDT / r1554A Γ 鲁棒 / r768C minimax regret 分工：那些给一次性稳健选择，DAPP 管跨时间可切换的行动序列。

## 三、Agent 落地口径

把长期任务写成「近期动作＋失效阈值＋切换路径」而非一次性最优计划：先写清什么条件下当前做法失效（ATP），再列备选动作与触发路标；每次复盘只读路标、不改目标，触发即切路径或整体重估；禁止把「最可能情景」当成唯一未来。
