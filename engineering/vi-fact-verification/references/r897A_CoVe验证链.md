# r897A | VI | CoVe 验证链：把长答拆成验证问题独立回答再改

> 独立实拉 2026-12-05，≥2 独立域一手交叉（arXiv:2309.11495 abs + ar5iv HTML 全文）。module: VI。

## 四步定义（abstract 逐字）
"we develop the Chain-of-Verification (CoVe) method whereby the model first (i) drafts an initial response; then (ii) plans verification questions to fact-check its draft; (iii) answers those questions independently so the answers are not biased by other responses; and (iv) generates its final verified response."
步骤 1/2/4 各单 prompt；步骤 3 有 joint / 2-Step / factored / factor+revise 四变体。

## 三独点
1. **短问题比长回答更准是前提**：Wikidata 列表题 few-shot baseline 仅 ~17% 实体正确，把每个实体单独做成验证问句时 ~70% 正确；"individual verification questions are typically answered with higher accuracy than the original accuracy of the facts in the original longform generation"。验证问题非模板、模型自由措辞。

2. **隔离上下文是效果来源**：joint（plan+execute 同一 prompt）验证答案会条件于原答→复读幻觉（"models that attend to existing hallucinations in the context from their own generations tend to repeat the hallucinations"）；2-Step 把执行单独 prompt、上下文只含问题不含原答；factored 每题独立 prompt、消除答案间干扰且可并行批处理。结果：Wikidata precision 0.17→0.36(two-step)/0.32(factored)、负例 2.95→0.68；Wiki-Category 0.12→0.22(factored)；MultiSpanQA F1 0.39→0.48；传记 FactScore 55.9→63.7(factored)。结论 "verifying questions should not attend to the original baseline response"。

3. **显式交叉核对 + 开放式问句**：factor+revise 加 cross-check prompt 逐条判 CONSISTENT / INCONSISTENT / PARTIALLY CONSISTENT，只拼接一致事实，FactScore 63.7→71.4。Table4：开放式问句优于 yes/no（"the model tends to agree with facts in a yes/no question format whether they are right or wrong"），LLM 生成问句优于规则模板（general 0.22 vs rule-based 0.13 factored）。边界 §6：不消除幻觉、只覆盖直接事实错误（不含推理/观点）、计算成本增加、改善上限受模型自身能力；极稀有事实检索式 PerplexityAI 仍优（Figure2）。

## 来源与判非
- https://arxiv.org/abs/2309.11495 — abs 全文逐字 WebFetch 200（2026-12-05）：标题/作者/机构/摘要/提交历史 v1 2023-09-20。
- https://ar5iv.labs.arxiv.org/html/2309.11495 — HTML 全文逐字 WebFetch 200（2026-12-05）：§1-§6/Table1-4/§8 prompt 模板/§9 ChatGPT 截图说明。
- 判重：全库 SKILL.md/MEMORY.md 精确扫描 `CoVe`/`chain-of-verification`/`Dhuliawala`/`2309.11495`/`验证链` 本体 0 专节（.research/orchivane 研究目录命中非技能本体）；与 §r760B SelfCheckGPT（多温度采样一致性打分）异命题分工；豆包自留地 WB 0 落地。
