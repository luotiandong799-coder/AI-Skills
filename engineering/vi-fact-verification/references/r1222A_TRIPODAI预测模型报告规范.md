# r1222A · TRIPOD+AI 预测模型报告规范（VI · 2026-12-10 实拉）

> 定位：本条管「一个回归或机器学习的预测模型研究，报告要覆盖哪些条目才算透明、可复现、可外部评价」，以及「报告规范」与「偏倚风险工具」的分工。与既有 §r899A V&V（符合规格 vs 符合用途）、§r884A 嵌套 CV（选择偏差）、§r895A Bootstrap 乐观偏差、§r824A Brier/校准、§r1199D 异质性分工：那些管某一验证方法或某一步，本条管**整篇研究报告的内容覆盖清单**。判重：全库 `TRIPOD` / `PROBAST` / `QUADAS` / `外部验证` 精确扫描 0 专节（`wb-execute-discipline` 的「外部验证」是「高档推理配可查答案就查」异命题），按 rules/07「增＝加厚现有」。

## 一、TRIPOD+AI 是什么、为何更新

- 官方全称：TRIPOD+AI statement: updated guidance for reporting clinical prediction models that use **regression or machine learning methods**。BMJ 2024;385:e078378，doi:10.1136/bmj-2023-078378，2024-04-16 发表。TRIPOD 原版（Transparent Reporting of a multivariable prediction model for Individual Prognosis Or Diagnosis）2015 聚焦**回归建模**；TRIPOD+AI 扩展到随机森林、深度学习等机器学习建模与 AI 医学影像研究。
- 更新幅度（中华流行病学杂志 2025 解读）：与原 TRIPOD 清单相比**删除/合并 6 条、纳入 19 条新条目**，最终 **27 项主要条目**。新增覆盖：精准界定模型适用背景（3b*/3c*）、严格规范数据准备（7*）、明确结局与预测因子评估细节（8b*/9a*/9c*）、细化分析方法（12a*/12d*）、保障模型公平（14*）、清晰说明模型输出（15*）、伦理与开放科学（17*/18b*/18d*/18e*/18f*）、患者公众参与（19*）、模型性能与实际应用（23b*/27a*/27b*）。
- 制定过程本身即用德尔菲法（全球流行病学家/统计学家/数据科学家/ML 专家/临床医生/放射科/伦理学家/编辑/资助者/政策/患者多轮问卷+面对面会议）——注意与 DI 模块 r809B 德尔菲法分工：那条规定专家共识方法，此处只是 TRIPOD+AI 的制定背景，不重复落地。

## 二、D/E 分类：一条目适用开发、评估、还是两者

- 清单每条标 `D`（仅模型开发）、`E`（仅模型评估）、`D;E`（开发+评估都适用）。例：条目 22 Model specification 仅 `D`（给出公式/代码/对象/API 使第三方能在新个体上预测）；条目 24 Model updating 仅 `E`；条目 9a 初始预测因子选择仅 `D`；条目 12f 模型更新描述仅 `E`；大量条目（1–8、10–20、23、25–27）为 `D;E`。
- 术语变化：用 **development（开发）/ evaluation（评估）** 替代旧版部分「validation」措辞；TRIPOD+AI 明确区分「模型开发」与「模型性能评估」两类研究，并要求同时涉及两者时全面覆盖两面。→ 判据：报告前先声明本研究是 D、E 还是两者，清单按适用栏逐条勾，不能一套条目套所有研究。

## 三、三类性能是三件事，不能只报一个 AUC

- 条目 12e 逐字要求声明所有用于评估性能的**测度与图及其原理**：区分度（discrimination）、校准度（calibration）、临床效用（clinical utility），及相关时比较多个模型。
- 条目 23a 逐字「Report model performance estimates with **confidence intervals**, including for any key subgroups (e.g., sociodemographic). Consider plots to aid presentation」。
- 独立咨询方 serteser 逐字「AUC measures discrimination, not calibration. A model with excellent AUC may have calibration that cannot be used in the clinic. TRIPOD-AI asks for a calibration plot; its absence is the first question a regulator asks」——与 §r824A Brier/Murphy 分解、§r810A Youden、§r835A DCA 分工：那些给单个指标，本条要求**三类性能同报**。
- 条目 12d / 23b：显式要求描述并报告**跨簇（医院/国家）的异质性**（见 TRIPOD-Cluster），与 §r1219D Q/I² 呼应——这里是「必须报告」的报告规范层要求。

## 四、内部验证 vs 外部验证（报告规范如何用）

- 条目 12c（仅 D）逐字要求描述**内部验证方法**（含所有超参调优步骤）；条目 5a / 16 要求分别描述开发与评估数据来源、并识别两者在医疗环境/纳入标准/结局/预测因子上的差异。
- 外部验证的严格定义（serteser 逐字）：「Equating external validation with temporal validation. A different time period in the same center is not true external validation」——真正外部验证要在**不同中心/设备/人群**上做（EU-MDR/FDA 文件期望 standalone 独立验证）。中华流行病学杂志解读：外部验证数据「应与训练数据不同且能代表模型将使用的人群」。
- 华西医院跌倒伤害系统评价实证：15 项研究 31 个模型，PROBAST 总体**全部高偏倚风险**、分析领域最高（缺乐观性校正、未纳全部参与者、缺失数据处理不当、EPV 不足），TRIPOD+AI 依从率中位仅 **56.4%**（31.3%–71.4%）；结论「尚无模型具备直接临床推广条件」。细胞衰老 AI 系统综述（18 研究）：PROBAST+AI 83.33% 高偏倚（数据泄露/缺外部验证），TRIPOD+AI 平均仅 62% "是"、**0% 预注册方案、44.4% 公开代码**。

## 五、TRIPOD+AI 与 PROBAST+AI 的分工（关键边界）

- serteser 逐字「TRIPOD-AI = reporting standard. For the author. Did I write my study completely and transparently? PROBAST-AI = risk-of-bias tool. For the assessor. Can I trust the result of this study?」——两者关系**单向**：完整按 TRIPOD+AI 报告使 PROBAST+AI 评估成为可能；报告不全则评估者大量条目标 "no information" 实为低可信。**好报告是低偏倚的前提但不充分**：设计差但诚实报告的研究仍可高偏倚。
- PROBAST 2019 由国际团队开发，四领域（参与者/预测因子/结局/分析）20 信号问题；PROBAST+AI 2025 发布，开发侧 16 条质量评估、评估侧 18 条偏倚风险，首纳公平与伦理维度。QUADAS-AI 是**诊断准确性研究**工具，与 TRIPOD+AI（预测模型）适用对象不同，不混用。

## 六、常见缺口清单（评审/监管最常看）

数据泄露（按图像/切片而非患者切分，性能虚高 15–25%，PROBAST+AI 直接判高风险）；只报单一指标（AUC 无校准图）；缺外部验证；未报亚组性能（EU AI Act 第 10 条高风险系统 2026-08 起要求代表性与偏差管理，亚组性能即证据）；跳过乐观性校正（小样本未 bootstrap/内部校正是 PROBAST+AI 分析域经典断点）。把 TRIPOD+AI 当「写作格式规范」是常见误解——它定义**内容覆盖**不定义格式：缺校准或样本量计算，排版再美也被审稿打回。

## 七、落地判据（agent 报告验收四件）

① 研究类型声明 D / E / 两者 + 按适用栏逐条勾 27 项；② 三类性能（区分度/校准/临床效用）同报且带 95%CI 与关键亚组；③ 内部验证方法 + 外部验证是否真跨中心/设备/人群（时间验证不算）；④ 透明度硬项：方案注册、分析代码共享、缺失数据处理、样本量论证、公平性（跨人口学群体表现）。任何一条缺项 → 报告不完整，不作「模型已验证」结论。

## 八、来源（2026-12-10 实拉，逐字核验，≥2 独立域）

- **BMJ 官方**：`https://www.bmj.com/content/385/bmj-2023-078378`（TRIPOD+AI statement 主页面元数据：BMJ 2024;385:e078378, doi:10.1136/bmj-2023-078378, published 16 April 2024）；官方清单 PDF `https://pmc.ncbi.nlm.nih.gov/articles/instance/11661385/bin/media-1.pdf`（WebFetch 命中 D/E 分类、条目 16/17/18a-f/19/20a-c/21/22/23a-b/24/25/26/27a-c 全文逐字）；`https://bmjmedicine.bmj.com/content/bmjmed/5/1/e001950/DC2/embed/inline-supplementary-material-2.pdf`（条目 1–14 全文逐字：3b/3c/7/8a-c/9a-c/10/11/12a-g/13/14）。
- **中华流行病学杂志 2025 中文解读**：`http://chinaepi.icdc.cn/zhlxbx/article/html/20250820`（及英文版 `.../zhlxbxen/article/html/20250820`）——删并 6 条/纳 19 条/27 项、新增条目范围、制定德尔菲过程、内外验证报告要求逐字。
- **独立第三方（PROBAST+AI 分工与外部验证边界）**：`https://serteser.com.tr/en/blog/tripod-ai-probast-ai-yapay-zeka-tani-modeli-raporlama`（TRIPOD-AI vs PROBAST-AI 分工逐字、时间验证非外部验证、数据泄露 15–25%、AUC≠校准、EU AI Act 第 10 条、EU-MDR/FDA 文件定位）；`https://www.ebiotrade.com/newsf/2026-9/20260905212943218.htm`（细胞衰老 AI 系统综述：PROBAST+AI 83.33% 高风险、TRIPOD+AI 62%、0% 预注册、44.4% 代码公开）；华西医院跌倒伤害预测模型系统评价 `https://www.cd120.com/comprehensive/97744.html`（31 模型全高偏倚、依从率 56.4%、分析域四断点）；`https://www.coretina.com/article/zgxzyxzz/2024/5/598`（QUADAS-AI/STARD-AI 对象差异）；ima 百科 PROBAST+AI 2025 条目数（开发 16/评估 18）。
- **判非**：`ai-input-enhancement/SKILL.md:139`「外部信号验证」、`wb-execute-discipline`「高档推理配外部验证」、`wb-skill-authoring r649B`「技能入库外部验证」均指「用外部信号/测试复核 agent 输出」，与本研究报告规范异命题；DI r809B 德尔菲法、TI r797A 阴性对照各自独立不复用。
