# r888B · STPA 系统理论过程分析（事前危害分析）— 一手全文与判非

> 采集 2026-12-04。所属模块 RI（复盘/经验）。3 独点，≥2 独立域一手逐字。与既有 §r734B CAST 事后分析异命题（STPA 事前、CAST 事后）。

## 一手来源逐字

**ICAO 官方 PDF《Safety Risk Management Methodologies (SRM) — STPA》(icao.int/.../2.6-05-SRM-Methodology-STPA.pdf，WebFetch 200 全文逐字)**
- 逐字："STPA is a proactive and holistic hazard analysis and risk management tool. It derives from an accident causality model called System-Theoretic Accident Model and Processes (STAMP)."
- 逐字："Unlike other methods (e.g., Fault/Event Tree Analyses, HAZOP, etc.), STPA attempts to identify hazards and risks across an entire system and not to focus on risks at the task level, which are typically associated with the human operator(s)."
- 逐字："STPA was specifically designed to better address interactions between system components, rather than only component failures. In the STAMP model, safety is seen as an emergent property of work systems, and not as a property of their components." — "components that are deemed safe or reliable in isolation may nevertheless interact in ways that erode safety"。
- **STPA vs CAST 分工逐字**："STPA shouldn't be confused with another STAMP-based tool called CAST... CAST is a reactive incident/accident analysis technique... STPA seeks to identify and analyse the potential causes of negative events before they occur... whereas CAST is more suited to investigate a particular event that already happened."
- Leveson 2011 逐字："accidents are the result of a complex process that results in the system behaviour violating the safety constraints."
- 基础：systems thinking + control theory；系统思维不只看 sharp end 组件失效、超越线性直接因果，关注技术与社会组件交互的涌现属性。

**UL 官方中文《STAMP、STPA和CAST介绍》(m.ul.com/zh-hans/sis/blog/introduction-to-stamp-stpa-and-cast，WebFetch 200 全文逐字)**
- STAMP 2004 由 MIT Nancy Leveson 在《A New Accident Model for Engineering Safer Systems》正式引入；"STAMP 是一种框架，而非方法或工具"，含 STPA（事前）与 CAST（事后）两方法。
- STPA = 识别因不安全控制行为引发危险的方法，四关键步骤；CAST = 识别可能导致事故的控制失当问题（事后）。
- 共同结构：收集输入数据 → 建立控制结构模型 → 分析不安全控制行为/缺陷 → 减轻影响。

**三个皮匠报告《STAMP：定义、系统理论原理、核心方法与应用趋势》(sgpjbg.com.cn/news/7222709.html，WebFetch 200 全文逐字)**
- STAMP 三基本概念=安全约束/分层控制结构/过程模型；发展出 STPA（事前危害分析）与 CAST（事后事故分析）。
- STPA 四步逐字：定义损失和危害 → 构建分层控制结构 → 识别不安全控制行为 → 识别危害致因因素。
- 与传统事故模型区别：传统基于"事件链"假设找根因；STAMP 认为事故根源不是组件失效而是对安全约束的"控制"不足，擅长软件密集型/社会技术系统中因组件交互失调导致的危害。
- 局限四方面：定性难量化（STAMP-fuzzy DEMATEL 等扩展部分弥补）、学习曲线陡、与现有流程整合需培训、跨层级>4-5 层交互网络认知负担大。

**人民日报客户端《化学品船智能液货系统运行过程风险分析》(peopleapp.com/rmharticle/30029065190，WebFetch 200 全文逐字)**
- STPA 构建由控制器/控制对象/传感器/执行器构成的反馈控制回路，关注时序变化与外部扰动下系统输入输出、组件耦合交互，分析不安全控制行为的性能与逻辑表征。
- 两任务=识别导致危险的异常控制 + 确定异常控制发生原因。

## 判据（3 独点）

1. **STPA 事前 vs CAST 事后是同一 STAMP 镜片的两个方向，不可混用**：CAST 从已发生事故逆向重建控制结构找系统性成因（本技能 §r734B 已落）；STPA 在事故发生前界定损失/危害/约束、构建控制结构、找出不安全控制行为与致因场景，把结果灌进需求/设计/运行。复盘选工具先问"手上是一个已发生的损失（→CAST/FTA）还是一个尚在设计的前瞻系统（→STPA）"。
2. **安全是涌现属性，组件各自安全不等于系统安全**：高可靠组件在隔离下安全，仍可能因交互侵蚀安全导致事故 ⇒ STPA 专攻"组件间非预期不安全交互"而非仅组件失效，与 FTA/ETA（布尔组合/序列）、HAZOP（引导词偏差）互补：那两个聚焦任务层/操作员，STPA 覆盖整个系统层。
3. **四步流程 + 控制动作五问 + 定性边界**：四步=定义损失危害→分层控制结构→不安全控制行为→致因场景；对控制动作问"是否发危险指令/漏必要指令/太早太晚顺序错/有用动作停太早或拖太久"。边界=本质定性、难给发生概率；>4-5 层交互网络认知负担大；部件故障仍需可靠性工程处理——STPA 不替代它。

## 来源与判非

- 一手：ICAO 官方 STPA SRM PDF 全文逐字（proactive/holistic/emergent/STPA vs CAST/Leveson 2011/系统思维）· UL 官方中文全文逐字（框架非方法/四步/共同结构）· 三个皮匠报告全文逐字（三概念/四步/与传统区别/四局限）· 人民日报客户端全文逐字（反馈控制回路/两任务）。均 2026-12-04 WebFetch 200 逐字。
- 判重：全库 SKILL.md 精确扫描 `STPA` 0 命中；`STAMP`/`CAST` 命中在 §r734B（事后 CAST）为异命题。RI module-memory 0 命中。豆包自留地 WB 0 落地。
- 判非：不把 STPA 当作定量概率工具（官方明言定性）；不虚构 STPA 能列尽所有未来组合（边界如实登记）；UL/三个皮匠/人民日报为中文一手交叉，ICAO 为英文官方一手，来源族不同不折叠。
