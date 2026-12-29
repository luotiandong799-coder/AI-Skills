# 知识库（Knowledge Base）

## r1520B-2 · 批量生成的同质化随数量恶化：加量前先量"两两相似"，约束越多越像

- **来源**：HF `adaptionlabs`《Invent a Dataset: Measuring Dataset Generation Abilities with Zero Seed Data》`https://huggingface.co/blog/adaptionlabs/invent-a-dataset-measuring-generation-capabilities`（141,740 B，2026-12-22 r1520B 实拉；逐串命中 `A core issue is diversity collapse as the volume of data requested expands` / `It is also hard to preserve the quality of data generations at scale` / `Real-world data requests often impose explicit constraints (length, format, structure, persona), which narrow the space of valid outputs and typically reduce diversity` / `reducing diversity for every external baseline, with drops in quality of up to 22%` / `about 58% above the next best`）
- **★同质化随量恶化是结构性缺陷，不是偶然**：量一放大，模型会反复落回同一批高频句式/模板（原文称 diversity collapse），400 条和 4,000 条往往是同一批东西的排列组合。
- **★约束是多样性的第二把刀**：一旦给了长度、格式、结构、人设这类限定，所有被测管线的多样性都下降，质量最多掉 **22%**——所以"按要求写 200 条"比"随意写 200 条"更容易撞车。
- **★质量与多样性不是必然权衡**：最优解可以同时在前沿上（原文该管线比第二名的多样性高约 58%，质量也更高）。→ 判据：出现"要么好看要么丰富"的说法时，先怀疑是生成策略单一，而不是资源不够。
- **判据（可直接执行）**：批量产出后**先算两两相似度/模板复用率**（抽样 30–50 条即可）再谈加量；相似度超阈值就换生成维度（换视角/换受众/换结构），而不是继续堆数量。
- **提升层**：工作流（批量生成的自检步骤）／可复用 Skill（同质化检查清单）。触发词：diversity collapse、同质化、量增质降、约束压多样性、两两相似度。

## r1615C-1 · 检测器结果只是风格线索不是作者证明：读评测先看固定误报预算与独立保留集（来源：GitHub `context-dot-dev/slopsans` `README.md` SHA `738317c4b7a5265371a5dbe8401da43ee50cc122` + `DESIGN.md` SHA `dd69983c2b68d7399b537b96d5465730720307cd`，2026-12-26 r1615-C 经 GitHub MCP 实拉）

- **★检测机制先分清“划线”与“评分”**：字体用 OpenType contextual alternates（GSUB `calt`）给英文陈词加下划线，编译器展开人工模板、从配对语料挖短语并对标注词对拟合小 Naive Bayes，COLR 画红线，无需脚本；默认篇章分由 stylistic set 3（GPOS `ss03`）用字宽差算——编辑器预处理最多 160 词，要求 ≥45 词，较短文本仍可有下划线。原文：`A flag is a style cue, never proof of authorship.` `The score can disagree with the underlines.` / `Neither a score nor an underline establishes authorship.`
- **★固定误报预算的评测协议**：参考分 = 1 − 人类来源概率；在 1% 人类误报预算下，评估器对**每个模型在同一批人类样本上分别设 cutoff，排除平局，每行（包括 pooled 行）重新校准**。结果：过滤后的 HAPE 保留集 485 对中 Slop Sans 抓到 443 篇机器续写，EcoGPT 164；六开发源 1,850 对为 62.8% 对 61.0%，差 1.8pp、配对 95% 区间 −11.1 到 +8.4（跨 0，不能说更优）。这些 cutoff 量的是固定误报预算下的排序能力，**不是**编辑器的固定 cutoff。
- **★固定 cutoff 必须单列，不能与预算 cutoff 混报**：编辑器在六开发源误标 47/1850 篇人类；在保留集固定 cutoff 抓 423/485、误标 3 篇人类。开发对比包含最初六个源，因为选择时就看过这些分数；独立比较用 490 个预留 HAPE 组中各取一条续写（在 GPT-4o、GPT-4o mini、Llama 3 70B 间轮换）。原文：`It does not guarantee a fixed false alarm rate on future writing.`
- **★数据卫生与评测分层**：五对因规范化科学文本在训练或校准数据中重复而被双向剔除（DESIGN 记为匹配至少 14 个连续规范化词）；历史计数 `score.json` 用 `ss01` cutoff 与 EcoGPT 0.5，不能当本轮 1% 预算数字；短语规则评测的 432 条合成句里有一组参与规则开发，只能算回归覆盖——全匹配 165/215（原 131）、部分 12、漏 38、对照 2/217；独立 100 目标集全匹配 55、重叠 63、误报 2，未过 75% 门；被用于挑选的集合此后只算开发集，不能再说成盲测。
- **★拿来做论文/审核结论时的四问**：① 报的是固定误报预算还是单一固定阈值？② 每模型是否在同一人类样本上各自定 cutoff、排除平局、逐行校准？③ 有没有未参与模型/特征选择的保留集，且是否剔除训练/校准重叠？④ 置信区间是否跨 0、独立比较是否只换了新文档而仍属熟悉语料？任一缺失，只能写“风格提示/待人工复核”，不得写“检测为 AI”或给出“AI 占比”。**判重**：`Slop Sans` / `固定误报率` / `human false-positive` / `underlines` 全库 0；`cliché` 2 处、`1% human` 1 处均为其他语境；与 `writing/humanizer-zh` r1256B-1（去 AI 味五道确定性闸门、真人语料定标）主题邻接但重叠约 20%，本条独有增量是**检测评测协议、固定阈值/预算阈值分报、作者身份红线**。**提升层**：模型（检测阈值与误报评估）／工作流（检测报告复核）／可复用 Skill（检测结论引用口径）。触发词：固定误报率、1% human false-positive、fixed cutoff、paired interval、style cue not authorship、Slop Sans、AIGC 检测评估。

## r1615C-1 · 检测器结果只是风格线索不是作者证明：读评测先看固定误报预算与独立保留集
- **来源**：GitHub `context-dot-dev/slopsans` `README.md`（SHA `738317c4b7a5265371a5dbe8401da43ee50cc122`）与 `DESIGN.md`（SHA `dd69983c2b68d7399b537b96d5465730720307cd`），2026-12-26 r1615-C 经 GitHub MCP 实拉全文。
- **★作者身份红线**：`A flag is a style cue, never proof of authorship.` / `Neither a score nor an underline establishes authorship.` 下划线与篇章分可以互相打架（预处理器只测前 160 词、要求 ≥45 词；较短文本仍会划线）；不得把任何检测分数写成“AI 生成比例”或“代写证据”。
- **★读评测看四个口径**：① 固定人类误报预算（如 1%）下，**每个模型在同一批人类样本上各自定 cutoff、排除平局、每行（含 pooled 行）重新校准**；② 开发/选择集与独立保留集分开报——1% 预算下保留集 443/485 对 164，但六开发源只差 1.8pp、配对 95% 区间 −11.1 到 +8.4（跨 0 不能说更优）；③ 编辑器固定 cutoff 与预算 cutoff 分开——固定 cutoff 在保留集抓 423/485 并误标 3 篇人类，在六开发源误标 47/1850；④ 剔除训练/校准重叠（删除 ≥14 个连续规范化词重合的 5 对），选择时看过分数的源只能称开发对比；`It does not guarantee a fixed false alarm rate on future writing.`
- **★短语规则评测只算回归覆盖**：432 条合成英文句，其中一组用于开发短语规则；全匹配 165/215、部分 12、漏 38、对照误报 2/217；独立 100 目标集全匹配 55、2 误报，未过 75% 门。
- **判据**：论文或审核里引用 AI 文本检测结果时，先问“误报预算多少、阈值是每模型在同一人类样本上定的吗、有没有未参与选择的保留集、报的是固定阈值还是预算阈值”；四条缺一就只写“风格提示”，不写“检测为 AI”。**提升层**：模型（检测阈值与误报评估）／工作流（检测报告复核）／可复用 Skill（检测结论引用口径）。触发词：固定误报率、1% human false-positive、fixed cutoff、paired interval、style cue not authorship、Slop Sans、AIGC 检测评估。
