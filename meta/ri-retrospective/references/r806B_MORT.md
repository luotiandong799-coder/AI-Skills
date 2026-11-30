# r806B · MORT（管理监督与风险树）全文下沉（RI · 2026-11-25 实拉）

## r806B · MORT（管理监督与风险树）：把「发生了什么」与「为什么允许它发生」分两侧查（RI · 2026-11-25 实拉，≥3 独立域一手交叉）

### 三独点
- **what / why 双侧检查表，不是又一条单因链**：DOE 核能手册 Appendix G 逐字把 MORT 定义为「a checklist of what happened (less-than-adequate specific barriers and controls) and why it happened (less-than-adequate management)」，四步固定：①把问题列为顶事件 ②在 what 侧识别哪些屏障/控制出了问题 ③**对每个屏障问题**在 why 侧找允许该问题的管理要素 ④逐条描述不足并汇总 findings。判据：复盘只停在 what 侧（「屏障失效／操作员误操作」）只完成一半，必须对每个屏障问题追到 why 侧管理要素（政策/计划/程序/资源/监督）。
- **MORT 是理想管理程序的 1500+ 元素基准树，比 FTA 更泛化**：DOE/EG&G《MORT User's Manual》Rev.3（Knox & Eicher，1992，DOE/SSDC-76-45/4-Rev.3）逐字「MORT is a comprehensive analytical procedure that provides a disciplined method for determining the causes and contributing factors of major accidents. Alternatively, it serves as a tool to **evaluate the quality of an existing system**. While similar in many respects to fault tree analysis, **MORT is more generalized and presents over 1,500 specific elements of an ideal 'universal' management program**」。分析树七步＝定顶事件→熟悉系统→构树→验树→评树→权衡→给管理层建议；构树只用「necessary and sufficient」的致因事件、按系统复杂度尽量简。与 §r779C FTA/ETA（布尔割集与条件概率路径）、§r804A Tripod Beta（Trio AND 门+三层因果）、§r791C 蝴蝶结（屏障路径图）分工：MORT 多出的是**管理系统完整性基准 + what/why 双侧**，可用于评价尚未出事的现有系统。
- **findings 按元素打勾计频，判「哪个管理要素最普遍不足」**：同一 DOE 手册 Appendix G 给出 MORT-Based Root Cause Analysis Form：每条 finding 在左栏、对应 MORT 元素下打勾（**一条 finding 可命中多元素**），汇总各元素勾数，逐字「The relative number of checks under each MORT element (the sum of all the findings) is a measure of **how widespread the element inadequacy is**. The results guide the specific and generic corrective actions」。判据：单条 finding 只定位个案，跨 finding 的元素频次才暴露系统性缺陷；某元素被打勾 1 次与 12 次的处置层级不同（个案修复 vs 体系整改）。

### 来源与诚信
- `https://www.osti.gov/biblio/10143501` + `http://osti.gov/biblio/7041102`（美国能源部 OSTI 官方 MORT User's Manual Rev.3 元数据与摘要，WebFetch/WebSearch：1,500+ 元素、evaluate quality of existing system、more generalized than FTA、1992-02-01）
- `https://www.osti.gov/servlets/purl/5292729`（DOE《Standardization Guide for Construction and Use of MORT-Type Analytic Trees》，**WebFetch 失败取 WebSearch 全文逐字**，如实登记非全文渲染：分析树源于 1960s 航天 FTA、DOE 全机构采用、7 分析步骤、necessary and sufficient 构树原则、positive/success 与 negative/fault 树两用）
- `https://nuclearpowerradiation.tpub.com/nst1004/Appendix-G-Management-Oversight-And-Risk-Tree-Mort-Analysis-64.htm`（DOE 核能与辐射手册 Appendix G，WebFetch 200 全文逐字：Mini-MORT 四步、barrier 定义、ORPS cause codes、打勾频次解释）
- **判非**：全库 SKILL.md / module-memory 对 `MORT` / `Management Oversight and Risk Tree` 0 专节；`meta/ri-retrospective` §r800A 只在结尾一句提 MORT 两大核心=change analysis+barrier analysis（未立论，按「合」登记不复述）；FTA/ETA/HFACS/AcciMap/Tripod Beta/蝴蝶结均为异命题。豆包自留地 WB 0 落地。
