# r905B · 时序事件图：Events & Causal Factors Charting (ECFC) 与 NASA STEP

> 一手来源（2026-12-08 实拉）：① NASA NPR 8621.1 Appendix I-3.1《Events and Causal Factors Diagramming》官方全文（nodis3.gsfc.nasa.gov/displayCA.cfm?Internal_ID=N_PR_8621_0001_&page_name=AppdxI31，WebFetch 200 逐字）。② NASA NPR 8621.1 Appendix I-3.3《Sequentially Timed Events Plotting (STEP)》官方全文（同站点 page_name=AppdxI33，WebFetch 200 逐字）。③ 台湾职业安全健康局《事故成因分析/图 ECFA/ECFC 使用参考图卡》PDF（coapre.org.tw/files/20251215091604126.pdf，WebSearch 全文逐字，WebFetch 直链本地回退禁用如实登记）。④ improvement.company《Event and Causal Factor Charting》英文指南全文（WebSearch 逐字）。⑤ hse-documents.com《Incident Investigation Root Cause Analysis Methods》交叉。均 2026-12-08。

## 一、ECFC：把叙事换成可核验的时序—因果图
- NASA I-3.1 逐字：purpose is to reconstruct the event and develop root cause(s)，「serves to organize thinking in a sequential manner, provide a visualization of the mishap flow, and provide a story line for the narrative description」。
- 方法：block diagram 表因果；第一个 block 是 primary effect；每个 effect 有一个 cause，该 cause 又成为右侧下一 block 的 effect；每个 cause 下方列两个「使其成立」的理由；只知一个理由或不确凿时，把所有可能原因都列为 potential causes。
- 追溯到「某个原因可被纠正以防复发」时即找到 root cause(s)。「does not produce quantitative results unless other quantitative techniques such as fault tree or event trees are integrated」——ECFC 本身定性。
- 写得是否彻底 ∝ 分析者定义的正式要求 + 投入工时；「Care must be taken not to limit analysis to merely addressing the symptoms」，症状有时本身就是原因，但常只是更深层因素的指示。

## 二、ECFC 图卡符号规则（台湾 coapre 图卡逐字）
- 事件方框（特定事件或决策，「决策先于行动，亦是事件」）；条件椭圆（影响事件的环境/状态）；推测事件虚线方框、推测条件虚线椭圆；时序连线实线箭头（事件→事件）、虚线箭头（条件→事件）；主要事件粗实线、次要事件细实线。
- 绘制步骤：定义事故起终点→列主事件链（水平矩形）→上下分层加次要事件链→逐事件分析条件（椭圆+虚线连接）→动态更新。
- 注意：事件从左到右按时间排；描述简洁精确；每个事件/条件「都应基于可靠的证据或合理的假设」；事件=主词(人或物)+动词，条件=描述「状态」。

## 三、NASA STEP：多线性时序事件矩阵
- NASA I-3.3 逐字：STEP 是「a multilinear events sequence-based analytical methodology」，产出「consistent, efficiently produced, nonjudgmental, descriptive, and explanatory work product useful over a system's entire life cycle」。
- 核心：universal event building blocks 组成「sequentially timed events matrices with links showing causal relationships among events」；事件用严格「actor + action」格式（who or what must do what to produce the next event）；「Gaps in the events flows are hypothesized systematically using logic trees (Back STEP or Fault Tree Analysis (FTA))」；causal links 显示过程为何持续到结果。
- 质量控制：poison word lists、event pairing、对矩阵上每个 event 与 link 做 necessary and sufficient logic testing；「STEP worksheets typically are revised 3-5 times before analysis participants agree that the worksheets faithfully describe the system operation」；能识别 conceptual/design/operational/procedural/systemic/code/regulatory 缺陷。

## 四、落地判据（3 独点）
1. **先有时序事实线，再谈因果**：HSE 逐字「Start with a factual timeline」+「Sequence alone does not prove causation」；improvement.company「replace vague narratives with an evidence-based chronology」。写可观察事件并附证据引用；事件发生时间与报告时间分开；时间冲突要显示不确定性，「Do not silently smooth gaps into a convincing story」——与 r767C AAR、r819B 鱼骨（分类穷举）互补：ECFC/STEP 管「时间顺序 + 因果链可视化」，是其他根因法的底座。
2. **事件≠条件≠因果因素**：improvement.company 逐字 event=发生的事（pump stopped），condition=存在的状态（alarm had been disabled），causal factor=影响结果、值得深挖的事件或条件，且「a causal factor is not automatically the final root cause」。图上分开画（方框 vs 椭圆）逼出区别；避免「从最终事件直接跳到偏爱的根因」。
3. **防后见之明 + 可核验**：图要显示「人们当时知道什么」（avoid hindsight bias），带 poison word list 与必要/充分逻辑检验防模糊词（「似乎/大概」）；ECFC 不产频率、STEP 不裁判（nonjudgmental），要量化须另接 FTA/ETA；NASA 教程要求工作表反复修订 3-5 次才定稿——一次画完的因果图不可信。
