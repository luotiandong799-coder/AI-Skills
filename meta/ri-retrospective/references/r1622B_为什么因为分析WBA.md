# r1622B · Why-Because Analysis 为什么-因为分析（RI · 2026-12-26 实拉）

> 主题：以反事实必要性与因果充分性逐边校验的因果图事故复盘方法 WBA / WBG。
> 判重五重锁：全库精确扫描 `\bWBA\b`/`Why-Because`/`为什么因为分析`/`因果子集`/`肇因表列` 0 专节（`WBA` 34 命中全为大小写不敏感噪声如 WBA 之外的缩写）；与 §r795E AcciMap（六层系统映射）、§r734B CAST（约束执行）、§r905B ECFC（时序事件图）、§r804A Tripod Beta、§r806B MORT、§r814B HAZOP 正交。四态=增（加厚现有），0 新建；豆包自留地 0 落地。GH 找同类：自用仓 `gh search code "Why-Because"` 0 命中；外部同类 rvs-bi.de / Bielefeld RVS / Deutsche Bahn。

## 一手逐字摘录（2026-12-26，5 独立域）

1. RVS Bielefeld 官方 WBA 主页 <https://rvs-bi.de/research/WBA/>（方法发源地，第一域；WebFetch 200 逐字）：
   - "Why-Because Analysis (WBA) is a rigorous technique for causally analysing the behaviour of complex technical and socio-technical systems. Its primary application is in the analysis of accidents, mainly to transportation systems (air, rail and sea). It is also used in the Ontological Hazard Analysis (OHA) method for safety requirements analysis during system development."
   - "Whether one event or state is a causal factor in the occurrence of another is determined by applying the Counterfactual Test. The Counterfactual Test was proposed by the philosophical logician David Lewis in 1973, who credited David Hume (1770's) and has withstood detailed philosophical criticism since."
   - "During analysis, a Why-Because Graph (WB-Graph or WBG) is built showing the causal connections between all events and states of the behaviour being analysed. The completed WB-Graph is the main output of WBA."
   - "To detect such mistakes, WBA provides a formal proof method ... based on the logic EL, a multi-modal logic based inter alia on Lamport's TLA and Lewis's Causal Logic. ... WBA is the only accident analysis method with such a formal consistency/completeness check."

2. Bielefeld 大学 RVS《Why-Because Analysis (WBA) short history》PDF <http://www.rvs.uni-bielefeld.de/research/WBA/WBA-shortHistory.pdf>（第二域，WebSearch 全文片段逐字）：
   - "An accident investigation attempts to determine the network of events and circumstances which causally resulted in the accident. In most investigations, the causal findings are asserted but the causal reasoning is hidden."
   - "WBA makes explicit the causal reasoning behind a series of events and circumstances leading to an accident, and supplies rigorous, objective tests that the reasoning is correct."
   - "A Why-Because Graph (WBG) ... typically has 60-90 nodes and a similar number of edges. It provides an objective, graphical representation clearly showing root causes, and highlighting opportunities for intervention with countermeasures to avoid a recurrence."

3. Deutsche Bahn AG / Fabian Haage, *Analysis of railway accidents using the Why-Because Analysis* (2014) <https://international-railway-safety-council.com/wp-content/uploads/2017/09/haage-analysis-of-railway-accidents-using-the-why-because-analysis.pdf>（第三域，WebSearch 全文逐字）：
   - "Test 1: effect caused by these factors? Yes -> causal sufficiency"
   - 铁路事故基准："preselection of 11 out of 47 methods ... best fitting to requirements: Why-Because Analysis (WBA)"
   - "evaluations and conclusions ... eliminated discussions about 'who is to blame' / efficient for internal communication / helped to focus on relevant fields of action / doesn't replace experience and expertise"

4. 陈世宗、周毓欣《海難事故肇因關鍵性分析技術之研究》<https://www.maritime.org.tw/upload/202104/海難事故肇因關鍵性分析技術之研究260101.pdf>（第四域，WebSearch 全文逐字）：
   - "在 WBG 中，每個節點 (node) 都代表一個肇因，而具方向性的箭頭連線 (arrowed link) 或邊 (edge) 則代表肇因之間的因果關係，並以「肇因充要測試 (Causal Completeness Test, CCT)」來確認 WBG 中每一個肇因皆符合充分且必要之條件。"
   - "當肇因 A1…Am 均已發生時，則事件 B 必定發生，表示 A1…Am 滿足 B 之肇因充分的條件；但是當其中某一肇因 Ak 不發生，卻會導致事件 B 不發生，則可確認 Ak 亦是 B 之『必要肇因』。"
   - "分析流程 …第一階段『因果分析 (WBA)』→ 第二階段『肇因關鍵性分析 (CFCA)』"；WBA 与贝叶斯网络串接做关键性排序。

5. Why–because analysis 条目 <http://en.wikipadia.org/wiki/Why-because_analysis>（第五域，逐字）：
   - "The counterfactual test (CT) ... 'If the cause had not been, could the effect have happened?'."
   - "The causal sufficiency test (CST) ... 'Will an effect always happen if all attributed causes happen?'."
   - "Only if for all causal relations the CT is positive and for all sets of causes to their effects the CST is positive the WBG is correct: each cause must be necessary (CT), and the totality of causes must be sufficient (CST): nothing is omitted (CST), and nothing is superfluous (CT)."

## 落地规则
- 复盘因果链按「事实陈述 → 单一肇因表列 LoF（附出处）→ 逐节点 CT+CST 充要测试 → WBG」构造；任何边「去掉该因结果仍发生」即判多余剔除，任何节点「所有已列因都发生结果仍不发生」即判遗漏补因。
- 复盘报告须附 WBG 与逐边检验记录，不得只给线性「根因」；对高复杂度事故可用 EL 形式证明或 CCT 验证补客观性。
- 与 AcciMap / CAST / ECFC 分工见上，不复用其结论。
