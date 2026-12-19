# r1459B · Ellsberg 悖论与模糊厌恶（DI · 2026-12-19 实拉）

## 来源（≥5 独立域一手，2026-12-19）
- 百度百科 / 科普中国《埃尔斯伯格悖论》 https://baike.baidu.com/item/埃尔斯伯格悖论/199533
- ScienceDirect Ch13《Ambiguity and Ambiguity Aversion》（Handbook of Economics of Risk） https://sciencedirect.com/science/article/pii/B9780444536853000131
- ScienceDirect《Testing ambiguity and Machina preferences within a quantum-theoretic framework》 https://sciencedirect.com/science/article/pii/S0304406817301404
- ScienceDirect《Axioms for preferences revealing subjective uncertainty and uncertainty aversion》 https://www.sciencedirect.com/science/article/abs/pii/S030440680300140X
- PMC8667021《Ambiguity aversion: bibliometric analysis and literature review of the last 60 years》 https://pmc.ncbi.nlm.nih.gov/articles/PMC8667021/
- 科普中国《埃尔斯伯格悖论》 https://cloud.kepuchina.cn/newSearch/imgText?id=6969047558127001600

## 独点1 · 悖论打的是 Savage SEUT 的确凿原则
- Savage(1954) 从偏好关系公理推出主观期望效用理论（SEUT），核心争议公理是**确凿原则（sure-thing principle）**：两个行动在某一状态外结果相同，则该状态下的差异不应改变偏好次序。
- **三色瓮**（Ellsberg 1961）：瓮中 90 球，30 红确定，其余 60 为黑/黄但比例未知（0:60 到 60:0）。两组赌局：① 赌红赢$100 vs 赌黑赢$100；② 赌红或黑赢$100 vs 赌黄或黑赢$100。实验稳定观察 `a1 ≻ a2`（偏好赌红）、`a4 ≻ a3`（偏好赌黄或黑）。
- **矛盾**：若有单一主观概率 p，第一对揭示 `p(red) > p(black)`，第二对揭示 `p(red) < p(black)`，矛盾。即不存在单一可加主观概率能解释该偏好。
- **两瓮悖论**：瓮I 红黑比例未知、瓮II 精确 50/50，人普遍偏好已知概率瓮。
- **模糊厌恶（ambiguity aversion）**：对已知概率选项的系统偏好。判据：当选项概率来自「不知道分布」而非「知道分布」时，标注 EU 偏离风险，不要硬套单一后验概率。

## 独点2 · 风险 vs 模糊是两种不确定 + 非 EU 模型族
- **风险（risk）**：概率已知（Knight 1917 的可测不确定）；**模糊（ambiguity）**：概率不可知。Ellsberg 定义：「a quality depending on the amount, type, reliability and 'unanimity' of information, and giving rise to one's degree of 'confidence' in an estimation of relative likelihoods」（1961, p.657）——注意是「所掌握信息的性质」，不是「分布更宽」。
- **非期望效用模型族**（各放松 SEUT 一条）：
  - Choquet 期望效用（Schmeidler 1989）：用非加性容量 capacity 替代可加概率；
  - maxmin 期望效用（Gilboa-Schmeidler 1989）：对先验集合取最小期望；
  - α-maxmin（Ghirardato et al. 1995）、variational preferences（Maccheroni et al. 2006）、smooth ambiguity preferences（Klibanoff et al. 2005）、累积前景理论（Tversky-Kahneman 1992）。
- **判据**：模糊厌恶场景别报单个 EU 数，报先验集合上的期望区间 `[min,max]`，或明确说明采用哪一族模型及其放松的公理。
- 文献计量（PMC8667021）：Ellsberg 1961 被引 9411 次（Google Scholar），是该领域最高被引起点；理论模型（Gilboa-Schmeidler 1989 / Schmeidler 1989 / Klibanoff 2005）为基础，2000 年后大量实验检验。

## 独点3 · 与 DI 既有条目分工 + 边界
- 贝叶斯决策（§r1378B）/ D-S 证据理论（§r1412A）/ minimax regret（§r768C）都给定不确定表征再算；**本条判「该用哪种表征」**：
  - 概率本身可信 → 贝叶斯 EU；
  - 多源证据要合成、概率本身不确定 → D-ST 信任区间；
  - 连概率是否存在都有争议、偏好系统性偏离可加性 → 模糊厌恶模型（maxmin/Choquet）。
- Allais(1953)/Ellsberg(1961) 悖论共同表明 **EU 是规范基准而非描述模型**（KB 有词面注脚，本条是系统建模落地）。
- **边界**：模糊厌恶是描述性发现，不提供规范性「应该怎么选」；Machina 的 50/51 与 reflection 例子对 Choquet EU 的 tail-separability 提出新挑战，非 EU 模型族仍在演进（量子框架建模是其中一条探索路径）。
- **触发词**：Ellsberg、ambiguity aversion、sure-thing principle、maxmin EU、Choquet、模糊厌恶、已知概率偏好、三色瓮、两瓮悖论。

## 判重
五重锁：DI SKILL 正文 0 专节（KB line 120/131 仅 EU 基准词面注脚）、module-memory DI 0、co-learn 0（r700A EVPI 异命题）→ 净新，四态=增（加厚现有 DI 单技能）。豆包自留地 0 落地。
