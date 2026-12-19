# r1457B · Petri 网：并发工作流的库所-变迁建模与性质判定（OI · 2026-12-19 实拉）

> 来源：≥6 独立域一手，均 2026-12-19 实拉。
> 1. 崔加才《形式语言与自动机 · 第10章 Petri 网》https://fla.cuijiacai.com/10-pn （活跃性/可逆性/持续性/公平性/覆盖树 ω/归约）
> 2. algorithm.tamnd《Petri net》https://algorithm.tamnd.com/petri-net （可达/覆盖/有界活跃复杂度表、VAS/计数器机/1-safe PSPACE-complete、偏序归约与 unfoldings）
> 3. Lingenic《Petri Nets》https://lingenic.com/en/Knowledge_Base/Logic/Formal_Logical_Systems/Applications/Computation/Petri_Nets （点火规则、并发/冲突/混淆、P/T 网、BPMN 语义）
> 4. Topos Institute《An Overview of Petri Net Theory》(Oxford seminar slides, Aubel 2026) https://topos-institute.netlify.app/events/oxford-seminar/slides/aubel-2026-02-19-petri.pdf （因果/冲突/并行定义、结构有界性 x·C≤0、结构活跃 y·C≥0）
> 5. Wikiwand《Petri net》https://www.wikiwand.com/en/Petri_net （点火原子性、非确定性、分布式系统并发建模）
> 6. Tex4TUM《Petri Net》https://tex4tum.de/petri-net （布尔/加权/着色网、死锁/活跃/饥饿/公平定义、状态机是特殊 Petri 网）
> 7. 台湾大学 CAV 课程《Petri Nets》http://cc.ee.ntu.edu.tw/~farn/courses/CAV/CAV-NTUEE/petri-net-2.pdf （容量约束、P/T net、inhibitor arc、P/T invariants）

## 独点 1 · 库所-变迁-令牌：真并发不是交错

- **结构**：N=(P,T,F)，P 库所（条件/资源持有）、T 变迁（事件），F⊆(P×T)∪(T×P) 二部流关系；标识 M:P→ℕ 给每个库所的令牌数；弧权 W（无权重默认 1）。preset `•t`、postset `t•`。
- **点火规则**：变迁 t 在 M 使能 ⟺ ∀p∈•t, M(p)≥W(p,t)；点火后 `M'(p)=M(p)−W(p,t)+W(t,p)`，记 `M[t⟩M'`。★点火是**原子的、单一不可中断步骤**。
- **三种行为现象**：并发（无关变迁任意次序或同时）、冲突（两变迁共享输入令牌，点一个废另一个）、混淆（并发×冲突交织）。三者由结构直接显式，不必靠交错序列还原。
- **★对比状态机**：状态机每变迁只有一个输入一个输出库所 → 无并发，是 Petri 网子类；Petri 网可同时在多库所持有令牌 → 直接表达并行与资源共享。

## 独点 2 · 四个性质是四个不同判定，别合成一句"会不会死锁"

| 性质 | 定义 | 复杂度/判定 |
|---|---|---|
| 可达性 Reachability | M 能否从 M₀ 经点火序列到达 | 可判定（Mayr1981/Kosaraju1982）但 **Ackermann-complete**（2021 定论）；1-safe 网 PSPACE-complete |
| 有界性/覆盖性 | 各库所令牌数是否有上界 | EXPSPACE-complete；Karp-Miller 覆盖树构造判定并暴露无界库所（ω 出现即无界） |
| 活跃性 Liveness | 从任一可达标识最终都能点火任意变迁 | 与可达性递归等价（Hack）；free-choice 网 co-NP |
| 无死锁 Deadlock-free | 每个可达标识至少使能一个变迁 | 归约到可达性；1-safe PSPACE-complete |
- **★安全的另一面**：覆盖树只有 0/1 → 1-bounded（safe）；某转移不出现在任何边 → 死转移。
- **★为什么可达性可判定**：P/T 网不能测"库所为零"（zero-test）；加两条零测弧就变图灵完备、停机不可判定。可判定性来自这个能力边界，不是算法技巧。
- **不变量代数判定**：关联矩阵 `C = W(t,p) − W(p,t)`；结构有界 ⟺ ∃x>0 使 `Cᵀx≤0`；存在无限点火序列 ⟺ ∃y>0 使 `Cy≥0`。P/T 不变量可在不遍历状态空间下证明性质。

## 独点 3 · 状态爆炸是真边界，归约只对可交换并发有效

- n 个独立二态部件 → 1 个网 2ⁿ 库所、2ⁿ 标识；可达图常无限，有限时随网规模指数增长。
- **偏序归约 / net unfoldings（McMillan1992 有限完全前缀）**：利用"preset/postset 不相交的变迁独立、任意次序同结果"，避免穷举所有交错——只对真正可交换的并发省状态，有冲突处仍要展开。
- **落地判据**：要证明"资源永不被两方同时占用""某步骤永不被跳过"这类全状态性质才上 Petri 建模+性质判定；只需描述执行顺序用状态机/有向图即可，别为编排上形式化重炮。

## 独点 4 · 与 OI 既有条目的分工与升级形态

- 与 §r1378H 编排器-工人（任务拓扑与委派）、§r1381H Gossip（成员发现/故障检测）、§r1398A 选主（唯一写者资格）、§r1400C 递归派发（深度/逐级上报）、§r1413A 工作窃取（调度队列）正交：那些管怎么分发与调度，本条管**把并发工作流建模后可证明其性质**。
- 与 `personal-ai-employees` 的 DAG 拓扑调度（r795I）、向量时钟因果序（r882B）互补：DAG 管先后次序、向量时钟管"是否因果在前"、Petri 管"并发/冲突/资源"加可达性证明。
- **升级形态**：着色 Petri 网给令牌带数据、时间/随机 Petri 网带时延与概率，可折叠多个相同并发活动；FIFO 网把库所当队列、inhibitor arc 提供零测（表达能力↑但可判定性↓）。

## 落地触发词
Petri 网 / place transition token / 点火 firing / 标识 marking / 可达性 / 有界性 / 活跃性 / 死锁 / 覆盖树 / Karp-Miller / 关联矩阵不变量 / 偏序归约 / unfolding / 着色 Petri 网 / BPMN 语义 / 并发冲突混淆。

**提升层**：工作流（并发工作流的性质证明前置）/ 工具（覆盖树与不变量检查脚本）/ 可复用 Skill（"要不要上 Petri 建模"三问：是否有真并发/是否要证全状态性质/状态爆炸能否归约）。
