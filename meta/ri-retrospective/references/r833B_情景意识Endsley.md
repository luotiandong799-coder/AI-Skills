# r833B · Endsley 情景意识（SA）：决策质量之前还有一层"看见—理解—预见"

> RI · 2026-11-30 实拉 · 一手 WebFetch 200 逐字（日本医疗安全学会）+ WebSearch 逐字（NAP / Springer / CDC NIOSH）交叉 · 4 独立域

## 来源逐字

**日本医疗安全学会（JPSCS）「状況認識」2024.04.11 WebFetch 200 全文逐字**（第一独立域·专业学会术语库）：
- 定義「自らが置かれた環境等を把握した上での，現状と今後起こり得る状況等の認知」
- 解説「状況認識，意思決定(Decision)，行動(Performance of Action)の 3 段階からなる意思決定過程である NDM (Naturalistic Decision Making) モデルの最初の段階で，知覚，理解，予測のレベルに分けられる」
- 「1995 年，Endsley M は，パイロットの状況認識能力の向上に向けて，NDM モデルを提唱した」；「2000 年には，状況認識をレベル 1 の知覚(perception)，レベル 2 の理解(comprehension)，レベル 3 の予測(projection)とする詳細なモデルを提案した」
- 「状況認識の過程にはメンタルモデル(mental model) やアクティブな目標(active goal)が影響を及ぼし，状況認識の誤りが不適切な意思決定の原因となる」
- 参考文献两条：Endsley MR. Toward a Theory of Situation Awareness in Dynamic Systems, The Journal of the Human Factors and Ergonomics Society (1995) 37:32-64, doi:10.1518/001872095779049543；Endsley MR. Theoretical Underpinnings of Situation Awareness. A Critical Review. In Endsley MR & Garland DJ (eds.). Situation Awareness Analysis and Measurement. New Jersey; Lawrence Erlbaum Associates, Inc, (2000) p.3-32, doi:10.1201/b12461。

**NAP《Human-AI Teaming: State-of-the-Art and Research Needs》2022 Chapter 4 WebSearch 逐字**（第二独立域·美国国家科学院）：
- "Situation awareness (SA) is defined as 'the perception of the elements in the environment within a volume of time and space [level 1 SA], the comprehension of their meaning [level 2 SA], and the projection of their status in the near future [level 3 SA]' (Endsley, 1988, p. 97)."
- "in a recent meta-analysis, Endsley (2021a) found 47 studies in a variety of domains in which SA was shown to be predictive of performance"
- "Team SA is defined as 'the degree to which every team member has the SA required for his or her responsibilities' (Endsley, 1995b, p. 39). This means that it is not sufficient for some members of the team to have information if the team member who needs it does not know it."
- "shared SA is 'the degree to which team members possess the same SA on shared SA requirements' (Endsley and Jones, 2001, p. 48)."
- "Systematic methods for determining the specific SA requirements at each level of SA (perception, comprehension, and projection) for any given operational role have been established and used extensively in many domains."

**Springer《Situation awareness in Sweden's emergency medical services: a goal-directed task analysis》Discover Health Systems (2023) 2:44 WebSearch 逐字**（第三独立域·同行评审）：
- "According to Mica Endsley, there are three distinct levels of SA: (1) perception of elements in the current situation; (2) comprehension of the current situation; and (3) projection of future status."
- "All three levels contribute to the individual's or group's understanding of the situation and inform their decisions and actions. Inaccurate or ill-informed SA is likely to result in a wrong decision."

**CDC NIOSH《INTEGRATING TECHNOLOGY: LEARNING FROM MINE WORKER PERCEPTIONS OF PROXIMITY DETECTION SYSTEMS》PDF WebSearch 逐字**（第四独立域·政府职业安全研究）：
- "Endsley discussed three levels to SA: perception, comprehension, and projection."；Perception=感知环境线索形成图景；Comprehension="combines and interprets the external stimuli to inform a universal understanding of the situation and determine the relevance of the information to individual goals, experience, and knowledge"；Projection="predicts future actions within aspects of a situation"。
- "industrial operators often do not have difficulty performing routine job tasks with new technology; however, they become overburdened by understanding a new, unexplored situation if something goes wrong and they cannot accurately assess risks"
- "If SA is disrupted, it becomes more difficult for individuals to predict their future state of control, make appropriate decisions, and mitigate hazards"

诚信：NAP 页 WebFetch 本地回退禁用失败，降级为 WebSearch 逐字并如实登记，不冒充全文渲染。Endsley 原始 1995/2000 文献仅取两处二手机构给出的题录与定义，未宣称直接读到原文全文。

## 三独点

**独点1｜SA 是决策之前的独立一层，不是信息量的别名。** Endsley 1988 定义三段——时间空间内元素知觉（L1）/意义理解（L2）/近未来状态预测（L3）。NDM 链是 SA→Decision→Action，SA 是第一段。复盘只问"做了什么决定、结果如何"会漏掉上游：SA 错本身就能产出错决策，哪怕决策过程在当时信息下合理。且 SA 受 mental model 与 active goal 塑造——同一批数据在不同目标/心智模型下形成不同 SA，所以"信息都在场"≠"SA 到位"。与 §r742C 决策/结果质量分栏互补：那节分决策与结果，本节补决策之前的 SA 层。

**独点2｜团队 SA 不是个体 SA 求和。** team SA="每个成员具备其职责所需的 SA"——"某些人有信息但需要的那个人不知道"仍判团队 SA 不足；shared SA 是"成员在共享 SA 需求上持有相同 SA"。复盘模板必须按角色分别列三级 SA 需求与断点，而不是笼统写"团队不了解情况"；Endsley 的 SA requirements 方法本身就是逐角色、逐层级（perception/comprehension/projection）确定的。NAP 把这套搬进 human-AI teaming：人还需对 AI 的当前/预测性能、状态、系统已知信息具备 SA，否则监督失效。

**独点3｜三层归因 + 新技术打断的边界。** L1 没看到/误看（线索缺失、显示不可得）、L2 看到但理解错（与目标/经验错位）、L3 理解对但没预见（未推演近未来）。NIOSH 矿业实证给出重要边界：新技术下例行任务不费力，**异常一出现**操作者因无法准确评估风险而过载——所以 SA 复盘要专查异常分支，不能只看出事前的例行表现。验收固定：事故/失误复盘给「L1/L2/L3 各自成立与否 + 证据锚点 + 按角色 SA 需求表」，缺层判不完整。与 §r826B 瑞士奶酪（屏障孔洞汇合）、§r779C FTA/ETA（致祸路径组合）、HFACS（分类学）分工：SA 管决策前认知层，不替代屏障/因果结构分析。agent 跨域迁移（把"上下文装配"当 L1、任务状态理解当 L2、多步推演当 L3）按 rules/08 §五标推断。

## 判重
全库 SKILL.md + module-memory + co-learn 对 `情景意识`/`situation awareness`/`Endsley`/`projection` 精确扫描 0 专节；RI 已有决策/结果质量分栏（r742C）、SCM/HFACS 等均异命题。豆包自留地 WB 0 落地。
