# r1627B · FunSearch：LLM 配对系统评估器的程序空间进化搜索（AI · 2026-12-26 实拉）

> 判重五重锁：全库 `FunSearch` 0 专节（仅 r1117C 多 agent 进化文提及 AlphaEvolve 词面，无本节机制）；`program search with LLM`/`程序搜索进化` 0 专节；GH 自用仓 0 命中；四态＝增（加厚现有）。
> 相邻分工：§r1625B-1 CEM（分布重拟合的连续/组合优化，无 LLM）、§r1623B-1 ACO/ACS（信息素构造优化）、§r1621B-1 CFR（博弈遗憾最小化）、§r1615B-1 NEAT（拓扑进化）。本条专管「**搜索对象是程序/函数本身，由 LLM 做变异算子、外部评估器打分**」。

## 一、定义与出处

FunSearch（**Fun**ction **Search**）由 Romera-Paredes 等发表于 *Nature* 625(7995): 468–475（2024；在线 2023-12-14；DOI 10.1038/s41586-023-06924-6），Google DeepMind。一句话：**把预训练 LLM 与一个系统化的自动评估器配对，在「函数空间/程序空间」上运行进化搜索**——不是让 LLM 直接说出答案（如一堆向量），而是让它写「如何生成答案」的程序，再由评估器实测打分。原文强调这与多数计算机搜索方法的分界：**search in function space, not solution space**。

## 二、算法循环与关键组件

1. **问题骨架 + 种子程序**：人先给出问题描述（评估程序）与一段初始/骨架代码；LLM 只需补全/改写关键函数，而不是从零写整个程序。
2. **程序数据库（programs database）**：保存已通过评估的程序及其得分；每次迭代从库中抽取若干高分/多样程序作为提示材料，交给 LLM 生成新程序。
3. **LLM 变异（best-shot prompting）**：沿用原文术语，用少量优质程序做 few-shot 提示生成候选程序；LLM 温度/采样提供多样性。
4. **系统评估器（evaluator）**：对候选程序自动运行、打分；错误或得分低的程序被丢弃，高分者入池。原文将此视为对 LLM confabulation（幻觉）的硬约束——**只认能跑通且实测更好的程序**。
5. **岛屿模型（island-based evolution）**：维护多个独立子种群（岛屿），周期性在岛间迁移或重置；目的是维持程序多样性、避免早熟收敛到局部最优。
6. **异步并行**：采样与评估高度并行，按预算异步扩展，降低成本、扩大搜索规模。

## 三、成绩与证据（原文报告）

- **cap set 问题（极值组合学）**：发现大帽集的新构造，在有限维与渐近情形均超出已知最好结果；原文表述：shows it is possible to make discoveries for established open problems using LLMs。
- **online bin packing（在线装箱）**：找到新的启发式，改进广泛使用的基线；相比神经网络/强化学习类方法，发现的程序更易检查、部署、复用。
- **附录另报**：corners problem 与 Shannon capacity of cycle graphs 的发现（正文只作为延伸，主文详述前两题）。
- **模型与代价**：FunSearch 基于 Codey（PaLM 2 家族）；目标问题需数百万次 LLM 采样、数天训练（ReEvo 等后续论文的复述）。搜索的是可读代码，因此声称更可解释、可让领域专家介入反馈循环。

## 四、边界与反证（必须一起读）

- **「可解释」被质疑**：Herrmann & Pallez（arXiv:2510.27353，2025-10）对 FunSearch 的在线装箱启发式做逐行分析，指出生成的启发式对领域专家仍基本不透明；他们推出更简单、更高效、更可推广的双参数启发式，并认为原题实例本身相对简单，提醒对「LLM 产生科学发现」需严格验证与语境化。→ 不要把「程序可读」当「洞见已提取」。
- **进化搜索本身是否必要**：arXiv:2407.10873 的大规模基准（4 种 LLM-EPS 方法×4 问题×9 个 LLM×5 次运行）结论：纯 LLM 即便给到 100,000 次查询也打不过只用 500 次查询的极简 (1+1)-EPS 基线；复杂种群方法并非总优于简单基线，且不存在全问题通吃的方法（EoH 在 TSP 强、FunSearch 在 feasible set 与 Weibull 装箱强、(1+1)-EPS 多数有竞争力）。
- **任务适配前提**：必须有**便宜、确定、可自动运行的评估器**；若评估昂贵、噪声大或可被刷分（reward hacking），进化会放大评估器缺陷。
- **与独立 LLM 的关系**：FunSearch 的价值不在模型本身，而在「生成—评估—选择」闭环；把 LLM 当单一答案源（一次性问答案）不是 FunSearch，也没有其纠错能力。

## 五、agent 落地四件（验收）

1. **可评估的目标与骨架**：给出可自动运行、反馈快、难以被投机刷分的评分函数；附初始种子程序或函数骨架（人定义接口与约束）。
2. **程序库与选择规则**：记录程序库条目（程序、得分、来源代次）、抽样规则（高分＋多样）、岛屿数与迁移/重置策略，以及 LLM 提示所引用的样例（best-shot few-shot 的来源）。
3. **评估与预算**：写清评估次数/LLM 查询预算、并行度、失败程序处理；报出最好程序的复现命令与结果对比基线（不能只报「模型说它更好」）。
4. **解释与反证检查**：对发现的程序给出人类可读的机制说明与消融/简化尝试（对应 Herrmann & Pallez 的质疑）；若说不清为什么有效，只报「实测提升」并标边界；若只在原分布有效，注明泛化未验。

缺自动评估器/只让 LLM 一次性给答案/把程序可读当成科学洞见，判不通过。

## 六、来源清单（2026-12-26 拉取）

- Romera-Paredes, B., Barekatain, M., Novikov, A., Balog, M., Kumar, M. P., Dupont, E., Ruiz, F. J. R., Ellenberg, J. S., Wang, P., Fawzi, O., Kohli, P., & Fawzi, A. (2024). Mathematical discoveries from program search with large language models. *Nature* 625(7995): 468–475 — https://www.nature.com/articles/s41586-023-06924-6 ；PDF https://www.nature.com/articles/s41586-023-06924-6.pdf ；DOI https://doi.org/10.1038/s41586-023-06924-6
- 北京邮电大学图书馆《热点文献推荐(88)》文献一（FunSearch 摘要与卷期页码）— https://libportal.bupt.edu.cn/a/zuixinggao/2024/0409/4564.html
- 贵州大学计算机学院 2024-04-12 论文报告（FunSearch 摘要中文复述）— https://acmis.gzu.edu.cn/2024/0412/c9111a215463/page.htm
- 智东西报道（FunSearch 组件与岛屿/多样性描述）— http://news.nestia.com/detail/-/12512504
- Herrmann, J., & Pallez, G. (2025). An In-depth Study of LLM Contributions to the Bin Packing Problem — https://www.arxiv.org/pdf/2510.27353
- Zhang 等 (2024) 演化搜索在 LLM 自动启发式设计中的必要性基准（alphaXiv 中文概览）— https://alphaxiv.org/overview/2407.10873v1
