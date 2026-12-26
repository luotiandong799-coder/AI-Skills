# r1623B-1 · 蚁群优化 ACO 与蚁群系统 ACS（AI · 2026-12-26 实拉）

> 判重五重锁：全库 `蚁群` / `Ant Colony` / `Ant Colony System` 0 命中；GH 自用仓 0 专节（外部同类见 `Jason2Brownlee/CleverAlgorithms`、`k78ma/quartz`、GitHub `Ashleycurry/ai-foundations-handbook`）；四态＝增（加厚现有）；豆包自留地 0 落地。

## 来源（≥2 独立域一手，2026-12-26 检索）

1. Vittorio Maniezzo, Luca Maria Gambardella, Fabio de Luigi, *Ant Colony Optimization* 章节，https://www.cs.unibo.it/bison/publications/ACO.pdf
2. M. Dorigo & L. M. Gambardella, *Ant Colony System: A Cooperative Learning Approach to the Traveling Salesman Problem*, IEEE TEVC 1(1):53–66, 1997（中文综述见科普中国审核 https://baike.baidu.com/item/蚁群系统/20868488）
3. UT Knoxville EECS *Ant Colony Optimization (ACO)* 讲义，https://web.eecs.utk.edu/~bmaclenn/Classes/420-594-F04/handouts/Lecture-13.pdf
4. Univ. of Auckland CompSci 760 *Ant Colony Optimization* 讲义（2017），https://www.cs.auckland.ac.nz/courses/compsci760s2c/lectures/Pat.d/2017.d/760-ant.pdf
5. Ashleycurry/ai-foundations-handbook《集群智能：自组织、分布式与涌现》，https://github.com/Ashleycurry/ai-foundations-handbook/raw/refs/heads/main/notes/006-%E6%B7%B1%E5%BA%A6%E5%AD%A6%E4%B9%A0%E4%B9%8B%E5%A4%96%E7%9A%84%E4%BA%BA%E5%B7%A5%E6%99%BA%E8%83%BD/034-%E9%9B%86%E7%BE%A4%E6%99%BA%E8%83%BD%EF%BC%9A%E8%87%AA%E7%BB%84%E7%BB%87%E3%80%81%E5%88%86%E5%B8%83%E5%BC%8F%E4%B8%8E%E6%B6%8C%E7%8E%B0.md

## 独点 1｜先验启发 + 后验信息素的双信息构造，正/负反馈缺一不可

ACO 是面向组合优化的元启发式范式：并发异步蚂蚁在「部分解」状态图上按信息素 `τ_ij` 与启发式 `η_ij`（TSP 常取 `1/d_ij`）做随机局部决策，逐步构造完整解。转移概率 `p_ij^k = [τ_ij(t)]^α [η_ij]^β / Σ_{l∈J_i^k} [τ_il(t)]^α [η_il]^β`，`α` 控跟随经验、`β` 控贪心先验。正反馈＝信息素累积强化好解分量；负反馈＝信息素蒸发 `τ_ij(t+1) = (1−ρ)τ_ij(t) + Δτ_ij(t)` 防早熟停滞；蒸发即「遗忘」，无蒸发会锁死在首批路径，蒸发过快退化为随机游走。UT Knoxville 讲义给出蚂蚁数经验值 `m = n`（城市数）：过多会迅速强化次优轨迹，过少则在蒸发前形不成协作。daemon actions（如局部搜索）是单只蚂蚁做不到的集中动作，须用优化后的解决定更新哪些信息素。

## 独点 2｜ACS 三项改造：伪随机比例规则 + 仅全局最优更新 + 构造期局部更新

Dorigo & Gambardella (1996/1997) 在 Ant System 上做三处改动：① **伪随机比例状态转移**：`q ≤ q₀`（常取 0.9）时直接取 `argmax_{(ij)∉tabu_k}{τ_ij^α η_ij^β}`（利用），否则按 AS 概率分布抽样（探索），`q₀` 直接调探索/利用比；② **全局更新只作用于迄今全局最优蚂蚁**，其余边仅靠蒸发衰减，拉大最优与最差路径的梯度，收敛显著快于 AS 全群体更新；③ **构造期局部更新**：蚂蚁每走一条边就降低该边信息素 `τ_ij(t) = ρ·τ_ij(t−1) + (1−ρ)·τ₀`（`ρ` 常取 0.9），使已用边吸引力下降、逼迫后续蚂蚁探索未用边，并使 `τ_ij` 有下界 `τ₀`；MMAS 则显式引入信息素上下界 `[τ_min, τ_max]`。ACS 另用 candidate list（每城市 `cl` 个优先候选）控大规模 TSP 转移开销。

## 独点 3｜S_upd 决定变体谱系，落地要报四件

Auckland 讲义把各变体统一为更新解集合 `S_upd` 的选择：AS 用 `S_iter`（本轮全部蚂蚁）；IB-update 用 `argmax_{s∈S_iter} F(s)`（迭代最优）；ACS/MMAS 用 `S_best`（迄今全局最优）。`F` 须满足 `f(s) < f(s′) ⇒ F(s) ≥ F(s′)`。落地报四件＝① 解构造图与启发式 `η`；② `S_upd` 选档与 `α/β/ρ/q₀`；③ 蒸发/下界机制与 daemon 局部搜索；④ 与既有演化方法分工：NEAT(r1615B) 改拓扑+权重、CMA-ES(r1550) 连续分布参数、MAP-Elites(r904B) 质量-多样性档案、自博弈(r1601C) 换对手课程，ACO 专治**离散组合构造问题**且靠环境上的信息素做间接通信（stigmergy）。约束前提：蚂蚁/基本单元数量足够大正反馈才成立，否则退化；元启发式不保证找到最优解。

## 触发词

Ant Colony Optimization、ACO、Ant Colony System、ACS、MMAS、stigmergy、信息素蒸发、伪随机比例规则、pseudo-random-proportional、daemon actions、candidate list。
