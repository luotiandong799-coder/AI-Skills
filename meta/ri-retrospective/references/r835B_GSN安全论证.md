# r835B · GSN 安全论证一手来源（RI · 2026-11-30）

## 来源1 SCSC 官方（Safety Case Development / Systematic Approach / GSNv2→v3）WebSearch 逐字
- 「A goal (or set of goals) can be solved by a strategy, which breaks a goal into a number of sub-goals. The satisfactory solution of the sub-goals then entails the solution of the original goals.」
- 「If we have a general strategy which is based on a number of assumptions then we will also have an obligation to demonstrate that these assumptions can validly be made.」
- 「Strategies often need some justification for their use.」
- 「a constraint is used to restrict the way in which goals can be solved ... No single point of failure shall lead to a hazard」
- 「choices (meta-strategies) record the situation where there are alternative strategies ... Criteria are used to decide whether or not a goal has been satisfactorily solved」
- 「some goals may be solved directly by what we term solutions ... individual pieces of analysis, evidence, results of audit reports, or references to design material」
- 「explicitly represents the individual elements of any safety argument (requirements, claims, evidence and context) and ... the relationships that exist between these elements」
- 「goals ... successively broken down into sub-goals until a point is reached where claims can be supported by direct reference to available evidence (solutions)」
- 应用：Eurofighter/Hawk avionics、UK MoD site safety、Dorset Coast Railway re-signalling、Submarine propulsion、London Underground Jubilee Line、Rolls-Royce Trent
- 关键收益「improves the comprehension of the safety argument amongst all of the key project stakeholders」
- v2→v3：「use of GSN alone does not create a good argument – needs process including review and challenge」；Element Identifier 可选→必填；「inferential/evidential links are indivisible when multiple SupportedBy relationships used」
- 模块化：Away Goal = 目标在本模块提出但由另一模块支持；Module 用 UML package 符号；Module Identifier 唯一

## 来源2 约克大学 AAIP blog（2020-06-15）WebFetch 200 全文逐字
- 「A safety assurance case provides a structured approach to this, that explicitly lays out the safety claims and evidence in a clear manner through an explicit argument.」
- claim：「the system will maintain safe behaviour under all operational design domain conditions according to a tolerable level of residual risk」
- 六类 claim：ODD 定义充分；hazards 已识别导出安全需求；assurance targets 与 acceptably safe 一致；未知关键场景/触发条件概率经 resilience + validation + continuous monitoring 降低；safe-by-design 且技术局限已知；已知触发条件下仍能维持安全目标
- 「Such arguments could be presented using notations such as GSN to improve understanding of the structure and provide traceability between evidence and claims.」
- 「standards and best practice for demonstrating the safety of automated driving are still in development. Additional confidence arguments will, therefore, be required to achieve trust in the assurance case and in particular to explain how the evidence presented actively supports the claims made in the assurance case.」

## 判非与登记
`scsc.uk/r141B:1` 标准页 WebFetch 返登录页，如实登记，改用三份公开 SCSC PDF + 约克大学 blog 两独立域。`GSN`/`Goal Structuring Notation`/`安全论证`/`safety case`/`目标分解` 全库 SKILL.md 0 专节；与 §r779C FTA/ETA、§r814B HAZOP、§r806B MORT、§r833B SA 分工不复用。豆包自留地 WB 0 落地。
