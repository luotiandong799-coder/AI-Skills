# r1236A 下沉全文（VI · 2026-12-11）

> SKILL 下沉，正文零删减，留单行路由。

## r1236A-3 · 事实核查三件套：每条结论直链一手源 + 页面标“最后核验时间” + 另设传闻台账

来源：deepseek-plugin.org/news 713 词，2026-12-11 r1236A 本轮实拉；逐串命中 `Every briefing links directly to first-party DeepSeek documentation or GitHub releases, paired with a live rumor verification ledger.` / `Last verified: 2026-12-11 · 04:15 UTC` / `Verify primary source: GitHub Releases`。

- **直链一手源**：每条简报后面直接给一手文档或 Release 链接，不给二手转述；读者能一键回到原始出处。
- **最后核验时间写在页面上**：整页给一个 `Last verified: <日期 时间 UTC>`，读到的人先知道这份内容何时被核过，过期与否自己判断。
- **传闻单独建台账**：事实与传闻分开两条轨道——简报放已验证的事实，台账逐条记录传闻的核验状态；不把“待核”混进“已证”里。
- **落地口径**：对外给结论时，附“核验时间 + 一手链接”；核不到的先入台账标“未核实”，不写成结论。
- **提升层**：工作流（核查与交付的绑定方式）/ 可复用 Skill（台账与时间戳模板）。触发词：rumor verification ledger、last verified、primary source、一手源。

## r1244A · Kendall τ 等级一致性：先数协同/不协同对，再看结（ties）把分母改成什么（VI · 2026-12-11 实拉，≥2 独立域一手，3 独点；全文见 `references/r1244A_Kendall等级一致性.md`）

来源：cttir.github.io《Kendall's Tau》决策树教程 + formulaquest.net《Rank correlation: Spearman and Kendall》+ socscistatistics.com Kendall 计算器 + StatsDirect《Kendall's Rank Correlation》+ 玻尔科学百科 tau-b 词条 + TrueSight《Kendall Tau:秩相关背后的工程抉择》，2026-12-11 六域 WebSearch 逐字片段交叉（WebFetch 本地回退全程禁用，如实登记，改 WebSearch 多域一手快照）。

- **独点1 · τ 是概率差不是另一个 Pearson**：τ 的直接读法是「随机取一对，协同的概率减不协同的概率」，即 (C−D)/n₀（无结时）；这解释了两件事——同一份数据 τ 系统性小于 Spearman ρ（二者测的不是一回事，不可互换引用），以及 τ 自带效应量不需要另配一个。协同对=sign(Xi−Xj)=sign(Yi−Yj)，反之为不协同，有相等则为结。⇒ 验证报告若拿 ρ 和 τ 当同一相关互换比较，结论无效。
- **独点2 · 结（ties）决定用 τa/τb/τc，不决定要不要换方法**：τa 分母是全对 n₀=n(n−1)/2、把所有结当既非协同也非不协同，结多时被稀释；τb 分母换成 √[(n₀−n₁)(n₀−n₂)]（n₁/n₂ 分别为 X/Y 方向的结对数），只统计「能判方向的对」，是 Likert/等级平局数据的默认；τc（Stuart 1953）为不等列联表设计，矩形边际下可达 ±1（X 连续 0–100、Y 二值 ≥50 的例子中 τc=1 而 τb=0.707）。⇒ 验收写「用了哪个变体 + 为什么」，并注意结多时 τb 的 |τ| 上限本身 <1，是数据分辨率的天花板不是相关性不足。
- **独点3 · 小样本/结多优先 τ，但显著性算法要跟着变**：τ 对小样本与结更稳健、假设只要求至少有序 + 单调 + 对独立，不要求线性或正态； Cohen 适配阈值 0.10/0.30/0.50，示例 18 人读片信心(1–5)对病理分级(G1–G4) τb=0.64、z=3.35、p<.001；两名评委排 5 项 x=12345/y=21435 得 ρ=0.80(p=0.104) 而 τb=0.60(exact p=0.233)，均不足以证一致。⇒ 无结且 n 小走精确零分布，有结走结校正的正态近似；n 大 τ 的 O(n²) 计算劣于 Spearman 的 O(n log n)，无充分理由别默认 τ。判重：Kendall/τb/协同对/结校正 在本技能正文/refs/module-memory/co-learn 全库 0 本体专节（r798B IRR 与 r822A DeLong 的 jackknife 仅异命题词面）。
