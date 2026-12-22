# 知识库（Knowledge Base）

## r1520B-2 · 批量生成的同质化随数量恶化：加量前先量"两两相似"，约束越多越像

- **来源**：HF `adaptionlabs`《Invent a Dataset: Measuring Dataset Generation Abilities with Zero Seed Data》`https://huggingface.co/blog/adaptionlabs/invent-a-dataset-measuring-generation-capabilities`（141,740 B，2026-12-22 r1520B 实拉；逐串命中 `A core issue is diversity collapse as the volume of data requested expands` / `It is also hard to preserve the quality of data generations at scale` / `Real-world data requests often impose explicit constraints (length, format, structure, persona), which narrow the space of valid outputs and typically reduce diversity` / `reducing diversity for every external baseline, with drops in quality of up to 22%` / `about 58% above the next best`）
- **★同质化随量恶化是结构性缺陷，不是偶然**：量一放大，模型会反复落回同一批高频句式/模板（原文称 diversity collapse），400 条和 4,000 条往往是同一批东西的排列组合。
- **★约束是多样性的第二把刀**：一旦给了长度、格式、结构、人设这类限定，所有被测管线的多样性都下降，质量最多掉 **22%**——所以"按要求写 200 条"比"随意写 200 条"更容易撞车。
- **★质量与多样性不是必然权衡**：最优解可以同时在前沿上（原文该管线比第二名的多样性高约 58%，质量也更高）。→ 判据：出现"要么好看要么丰富"的说法时，先怀疑是生成策略单一，而不是资源不够。
- **判据（可直接执行）**：批量产出后**先算两两相似度/模板复用率**（抽样 30–50 条即可）再谈加量；相似度超阈值就换生成维度（换视角/换受众/换结构），而不是继续堆数量。
- **提升层**：工作流（批量生成的自检步骤）／可复用 Skill（同质化检查清单）。触发词：diversity collapse、同质化、量增质降、约束压多样性、两两相似度。
