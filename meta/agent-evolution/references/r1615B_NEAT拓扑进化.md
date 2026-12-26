# r1615B-1 · NEAT 拓扑进化（AI · 2026-12-26 真实来源实拉）

- 载体：`meta/agent-evolution/SKILL.md` v2.42.0
- 模块：AI｜判重五重锁：SKILL.md / module-memory / KB / co-learn / 文件名 0 专节（全库 `NEAT` 整词 0、`Miikkulainen` 0、`历史标记` 0）；四态=增（加厚现有，0 新建）；豆包自留地 0 落地；GH 自用仓 `luotiandong799-coder/AI-Skills` 0 同主题专节。
- 核心判据：拓扑与权重同时进化，靠历史标记同源交叉 + 物种化适应度共享 + 从最小结构增量增长三件套协同

## 三独点（逐字证据）
1. **三机制协同且缺一不可**：Stanley & Miikkulainen, "Evolving Neural Networks through Augmenting Topologies", Evolutionary Computation 10(2), 2002-06, DOI 10.1162/106365602320169811（Crossref/ MIT Press 官方摘要逐字）："We claim that the increased efficiency is due to (1) employing a principled method of crossover of different topologies, (2) protecting structural innovation using speciation, and (3) incrementally growing from minimal structure. We test this claim through a series of ablation studies that demonstrate that each component is necessary to the system as a whole and to each other."；"NEAT is also an important contribution to GAs because it shows how it is possible for evolution to both optimize and complexify solutions simultaneously"。UT Austin 原论文 PDF `https://nn.cs.utexas.edu/downloads/papers/stanley.ec02.pdf` HTTP 200，455,683 字节。
2. **历史标记（innovation number）+ 物种化（speciation）机制**：neat-python 官方文档 `https://neat-python.readthedocs.io/en/latest/neat_overview.html`（Read the Docs, Last updated on May 23, 2026，逐字）："NEAT handles this by keeping track of the origins of the nodes, with an identifying number (new, higher numbers are generated for each additional node). Those derived from a common ancestor (that are homologous) are matched up for crossover, and connections are matched if the nodes they connect have common ancestry."；"How NEAT deals with this is by dividing genomes into species, which have a close genomic distance due to similarity, then having competition most intense within species, not between species (fitness sharing). How is genomic distance measured? It uses a combination of the number of non-homologous nodes and connections with measures of how much homologous nodes and connections have diverged since their common origin. (Non-homologous nodes and connections are termed disjoint or excess, depending on whether the numbers are from the same range or beyond that range.)"
3. **分工与落地判据**：与 §r894B PBT（超参/权重种群，拓扑固定）、§r906B ES（零阶权重扰动，拓扑固定）、§r904B MAP-Elites（质量多样性存档）、§r1601C 自博弈（自动升级对手分布）分工：NEAT 唯一同时改「拓扑 + 权重」，新增结构短期会被适应度惩罚，必须靠物种内竞争保护。报四件=初始拓扑与增量算子、创新编号与同源匹配规则、物种距离阈值与 fitness sharing、消融证据（去掉任一组件是否仍赢）；前提=结构未知、评估廉价、可海量并行。

## 一手证据与 URL（2026-12-26，3 独立域，HTTP 200 实拉）
- https://api.crossref.org/works/10.1162/106365602320169811 （MIT Press / Evolutionary Computation, 2002-06, 官方摘要）
- https://neat-python.readthedocs.io/en/latest/neat_overview.html （Read the Docs 官方实现文档, 2026-05-23）
- https://nn.cs.utexas.edu/downloads/papers/stanley.ec02.pdf （UT Austin 原论文 PDF, 2002）

## 触发词
NEAT、NeuroEvolution of Augmenting Topologies、innovation number、historical marking、homologous crossover、speciation、fitness sharing、disjoint/excess、incremental complexification、拓扑进化。

## 模块记忆落点
- NEAT 三件套（同源交叉/物种化/从最小结构增量增长）经消融实验证明互相必要，可同时优化与复杂化拓扑+权重
- 历史标记编号让异拓扑交叉对齐同源基因；物种内适应度共享保护短期有害的结构突变，距离按非同源(disjoint/excess)+同源偏离度算
- 与 PBT/ES/MAP-Elites/自博弈分工：NEAT 改拓扑+权重；报四件=初始拓扑、创新编号、物种阈值、消融证据
