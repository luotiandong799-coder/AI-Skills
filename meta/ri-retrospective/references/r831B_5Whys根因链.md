# r831B · 5 Whys 根因链：五问是启发式不是规则，单链会塌缩多因事故（RI · 2026-11-29 实拉，≥2 独立域一手交叉，3 独点）

> 定位：本节管「用一条为什么链从症状钻到可行动根因时，怎样避免塌缩、怎样验收这条链」。与 §5.2「根因分析三法」里 5 Whys 的 2 行提及分工：那里是一句清单，本节给完整纪律、边界与反模式。与 §5.3 Google SRE 无责五问（五问固定为现象/早发现/发生/恢复/再发五个**复盘问题维度**）异命题——那是复盘会的提问议程，本节是**单一因果链**的逐层下钻。与 §r819B 鱼骨图（横向分类穷举可能因）、§r804A Tripod Beta（Trio AND 门四段树）、§r806B MORT（what/why 双侧 1500 元素基准）、§r779C FTA/ETA（布尔路径）、§r814B HAZOP（引导词×参数枚举）分工：5 Whys 是**纵向单链**，其余是横向/树状/双侧，本节给出「何时单链够用、何时必须换工具」的分支计数门。

## 三独点

### 独点1 「五」是启发式不是规则；每条 why 必须是现场可验证事实，停下点须可行动可改变

Art of Lean（Art Smalley，2026-05-30 更新）逐字：「The number five is a guideline, not a rule. Some problems require three whys. Others require seven. The point is not to count questions but to keep asking until you reach a cause that is **actionable and fundamental**」。大野耐一 1978 年书中的经典机器停机链逐字：过载保险丝断 → 轴承润滑不足 → 润滑泵泵油不足 → 泵轴磨损晃动 → **没有滤网、金属屑进入**；停在换保险丝=治症状，问到滤网才是根因与对策。「Each answer must be based on **fact, not assumption** … verified through direct observation, measurement, or data — not through opinion, experience, or plausible-sounding explanations. This is the most violated rule」。「Go to the **genba** for each 'why' … It is not a conference room exercise」。停下双条件：「(a) fundamental enough that addressing it prevents recurrence, and (b) **within your ability to change**」；越过停下点会散到哲学原因（「机器为什么会磨损」）或不可控（「供应商为什么用那材料」）。

- **判据**：① 报「做了 5 Whys」须写出**每条 why 的证据来源**（日志/测量/实物观察），任何「大概」「因为不仔细」= 假设链，判违规；② 停下点必须同时满足「处理它能阻止复发」+「在我的改变范围内」，否则继续问；③ 数字不是 KPI——3 层到位就停、7 层才到位就问 7 次，禁止凑满五条；④ 链尾落在「人疏忽/意识不足/不够认真」是**链未完成**的信号，需重回现场问「为什么系统允许这个疏忽直达停机」。

### 独点2 反事实验证用「所以」倒读；対処（taisho）≠ 対策（taisaku），「解决了」多半死在围堵那一步

Art of Lean 逐字：「Verify the chain with the **reverse 'therefore' test** … read the chain backwards using 'therefore': *there was no strainer, **therefore** metal scrap entered the pump, **therefore** the pump shaft wore, **therefore** the pump under-delivered oil, **therefore** the bearing seized, **therefore** the fuse blew.* If the reversed chain reads as sound cause and effect at every step, the logic holds; if a step does not follow, you have a gap or a leap to repair」。第二重检查：「addressing the root cause should actually make the problem stop and stay stopped, and asking 'why' one more time beyond your stopping point should scatter into factors outside your control」。

日英语义差逐字：「*Taisho* (対処) is the immediate response that contains the symptom so work can continue — replacing the fuse, reworking the bad part, apologizing to the customer. *Taisaku* (対策) is the countermeasure aimed at the verified root cause so the problem does not return. Both are legitimate, and a fast *taisho* is often necessary to protect the customer. But they are not the same act, and **the most common way a 'solved' problem comes back is declaring victory at the *taisho*** — the line is running again, so the matter is treated as closed — without ever completing the *taisaku*」。Mark Graban 拆大野案例逐字：Ohno 用了五步，但其中两步各合并了两个原因，干净拆开后**同一条链是七个 why 不是五个**（LeanBlog 2026-04）。

- **判据**：① 每条 why 链交付前必须倒读一遍「所以」，任一步读不通即回现场补证，不许以「逻辑上大概对」放行；② 行动项分两栏——**围堵（taisho，止血/恢复服务）** 与 **对策（taisaku，针对已验证根因）**，只填了围堵不得标 resolved（接 §r751C「关闭≠修复」、§7.6 三类终态）；③ 换保险丝/换人/加培训若不是根因层的对策，判「停在中间因」；④ 引用 Ohno 案例须注明 Graban 的拆分结论（5→7），不得把「五」当精确数。

### 独点3 分支计数门：单链只在一个机制解释得通时成立，多因事故先横向穷举再逐支下钻

Framework List（2026-11-24 复核）逐字给出 5 Whys vs Fishbone 的差异：5 Whys「Vertical, linear chain (`Why 1 → Why 2 → … → Root`)」，核心问题「What system gap sits underneath this sequence?」，失败模式「**Tunnel vision — picks one branch and ignores co-causes**」；Fishbone 是「Horizontal, branching skeleton」，失败模式「Brainstorming graveyard」。Alan Card 在 *BMJ Quality & Safety* 2017（26(8)，doi 10.1136/bmjqs-2016-005849）的批评（AHRQ PSNet 摘要）逐字：该技术「oversimplifies multi-causal failures」——「Ask two people to run 5 Whys on the same hospital safety incident or software outage and they often pick **different starting answers at Why #1**, producing two incompatible 'root causes' while leaving the remaining branches untouched」。

**Branch-Count Gate** 逐字：先数「how many independent systems or conditions had to align for the failure to ship」——1 支（单一机制、有遥测或实物证据）直接 5 Whys；2+ 支（多子系统同时缺陷）先 Fishbone 铺开再对每条经证据验证的骨跑 5 Whys。反例：CrowdStrike Channel File 291（2024-07-19）——单行 5 Whys 停在「Content Validator bug 放进坏模板」，真实整改横跨 Testing/Method（本地测试、回滚测试、fuzzing）、Deployment/Process（分阶段 canary 而非全球推送）、Runtime/Machine（内核解释器边界检查）三根骨。安全关键需 AND/OR 门与失效概率时升级 FTA；上线前无失败时改用 premortem（§r824B）。

- **判据**：① 复盘开场先做**分支计数**：1 支用单链，2+ 支禁止只用一条 5 Whys 交差；② 多因事故正确序列=鱼骨横向铺开（§r819B）→ 证据剪枝 → 对 top 1–3 支分别跑 5 Whys → 每条根因配 owner 与检查日期；③ 行动项须过「明天换个新员工照做也能止住复发」的可执行门，禁止「more careful」；④ 单链过程中遇到「A、B、C 三个原因」要**拆成并行的多条链**，不得在同一条链里分叉（那会变成树，回到鱼骨/Tripod Beta）。

## 来源与判非（2026-11-29 实拉）

- `https://artoflean.com/reference/five-why/`（Art Smalley《5-Why Analysis》术语页，Updated May 30 2026，WebFetch 200 全文逐字）— **第一独立域·丰田体系实践者一手**：定义/1978 大野原例五步/「five is a guideline not a rule」/五条有效规则（事实非假设、genba、单链、可行动停下点、对策治根因）/reverse therefore 验证/対処 vs 対策/六个常见错误（含怪人而非怪系统）。
- `https://frameworklist.com/compare/five-whys-vs-fishbone`（King Mark，Last reviewed November 24 2026，WebFetch 200 全文逐字）— **第二独立域·方法比较页逐字**：5 Whys vs Fishbone 对照表（几何/核心问题/因果假设/起源/失败模式/适用场景）、Graban 拆 Ohno 案例 5→7 why、Card 2017 BMJ Qual Saf 批评与 AHRQ PSNet 摘要、Branch-Count Gate、CrowdStrike 291 反例、组合顺序四步。
- WebSearch 快照交叉（不作一手结论）：`https://www.peakboard.com/en/blog/5-whys`（ASQ 溯源 Sakichi Toyoda / Ohno 1988 / 「所以」倒读反查 / 「停在流程而非某人忘了」）· `https://stepsandstops.com/wp-content/uploads/Tool-Brief-Five-Whys.pdf`（五步与三类不适用：多根因复杂问题/需立即行动/缺专业经验）· `https://psnet.ahrq.gov/issue/problem-5-whys`（AHRQ 对 Card 2017 的摘要）。
- **判非**：`5 Whys` 在 `meta/ri-retrospective/SKILL.md` §5.2 为 2 行提及（无机制专节/无反模式/无边界），`agent/prompt-library-40` 有 13 号提示词模板（提示词不是复盘方法）、`references/r819B_鱼骨图.md` 引用石川图原话「原因也可以用五个为什么找到根本原因」（一句提及），均为异命题且不复用；`五个为什么`/`Five Whys`/`nazenaze` 在 module-memory/RI **0 专节**。与 §5.3 Google SRE 无责五问、§r819B 鱼骨图、§r804A Tripod Beta、§r806B MORT、§r779C FTA/ETA、§r814B HAZOP、§r824B premortem 逐条分工。豆包自留地 WB 0 落地。
- **未采纳**：5 Whys 在 A3/TBP/QC circles 中的流程嵌入细节、Sakichi Toyoda 与 Ohno 的归属争议（ASQ 溯 Toyoda、Art of Lean 溯 Ohno，两者并列不裁决）、CrowdStrike 完整 PIR 的事故时间线——本节只取可机检的下钻纪律与分支门。
