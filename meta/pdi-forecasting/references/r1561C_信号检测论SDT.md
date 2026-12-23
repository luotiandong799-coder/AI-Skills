# r1561C · 信号检测论 SDT：把敏感度与反应偏误分开，给预警判准定标

> 轮次：r1561-C｜模块：PDI 预测｜日期：2026-12-23｜落地：`meta/pdi-forecasting/SKILL.md` §r1561C
> 来源（≥5 独立域一手逐字）：
> 1. MetricGate《訊號偵測理論》`https://metricgate.com/docs/zh-tw/signal-detection-theory` 与《訊號偵測 d' 與判斷準則 c》`https://metricgate.com/docs/zh-tw/sdt-d-prime-criterion-yes-no`
> 2. Locke & Robinson《Affective Bias Through the Lens of Signal Detection Theory》Computational Psychiatry 5(1):4–20, 2021 `https://pmc.ncbi.nlm.nih.gov/articles/PMC7611246/pdf/cpsy-5-1-58.pdf`
> 3. ScienceDirect《Response Bias in Recognition Memory》`https://www.sciencedirect.com/science/article/abs/pii/S0079742107480021`
> 4. 百度百科《信号检测论》`https://baike.baidu.com/item/%E4%BF%A1%E5%8F%B7%E6%A3%80%E6%B5%8B%E8%AE%BA/11003451` 与科普中国《虚报》
> 5. GitHub 同类：`gh search code "signal detection theory"` 命中 `forestdb/forestdb.org:models/signal-detection.md`、`neuropsychology/psycho.R:R/dprime.R`、`CaoCharles/llm-research-obsidian`；自用仓库 r1561 零命中。

## 独点1 · 敏感度 d' 与判准 c 正交分解

- 标准 SDT 假设信号(SN)与噪声(N)证据值来自**等方差高斯分布**，观察者在证据轴设判准，产生击中 H / 漏报 M / 误报 F / 正确拒斥 CR 四格（MetricGate 逐字）。
- 公式：`d′=z(H)−z(F)`（敏感度：0 机遇、≈1 中等、≥2 强，与偏误无关）；`c=−½[z(H)+z(F)]`（c<0 宽松、c>0 保守、0 中性）；`ln β = c·d′`（`β=exp(d′·c)`，β>1 保守）；相对判准 `c′=c/d′` 可在 d′ 不同条件间比较。
- ★核心判据（MetricGate 重点）：`若高命中率是以大量误报为代价换来的，则单凭高命中率并不代表表现良好`；正确率把「能不能分辨」与「有多愿意说是」混为一谈。H=1 或 F=0 时 z 分数发散，须**对数线性校正**（四格计数各 +0.5 后再算比率）。等方差高斯假设存疑则改用无参数 `A′`（0.5–1）与 `B″`（−1–1）；单一 yes/no 数据点无法检验方差齐性，需信心评级 ROC。

## 独点2 · 理想观察者判据与 ROC：阈值由先验和代价定

- Locke & Robinson 逐字：`For a given perceptual sensitivity, there is only one location of the decision criterion that is optimal to maximise rewards. This theoretical benchmark is often referred to as the ideal observer`；最优 `c_opt` 由**先验概率**与**奖惩结构**共同决定—— stim A 更可能时 `c_opt` 右移（需更强 B 证据才报 B），正确猜 B 奖励 4 vs A 奖励 2 时判准同样移动（Computational Psychiatry 图 1C–D）。
- ROC 以 F 为横轴、H 为纵轴；同一 d′ 上 β 改变只是沿曲线移动，曲率反映 d′，对角线为 d′=0，AUC 汇总全部判准下的辨别力（百度百科「等感受性曲线」）。→ 判据：**预警阈值不能只按命中率定，须先写清先验与漏报/误报代价比，再对照 ROC 选判准**。
- ★最易误判处（ScienceDirect《Response Bias in Recognition Memory》）：`Distribution Shifts Masquerading as Criterion Shifts`——命中与误报同向变化被解读为判准移动，但同样可能是信号或噪声分布本身漂移而判准未动；单看四格无法区分，须配分布/评级数据。

## 独点3 · 与事件级预警/概率评分分工及报告四件

- vs §r766C 事件级预警评估（事件检出率/检测延迟/单位时间误报率）：那条管**持续异常区间**的评分口径，本条管**单点二元判定**的敏感度/判准分离与阈值定标；vs §r790C pinball / §r706B Brier：那些评概率分布与校准，本条评检测系统的信噪辨别与响应偏误；vs §r808C CUSUM / §r1538A SPC：那些产生连续统计量，SDT 给统计量设判准并检验其辨别力。
- **报告四件**：① H/F/M/CR 四格与是否对数线性校正；② `d′` 与 `c`（或 A′/B″）及样本量；③ 先验与漏报/误报代价、是否与理想观察者判据对照；④ 判准是否跨时段稳定（排除分布偏移伪装成偏误移动）。
- 边界：等方差高斯、单一判准、试验独立；H 或 F 达 0/1 必须校正；小样本 z 分数不稳定。判重五重锁 PDI 正文/refs/module-memory/co-learn 中「信号检测论 / Signal Detection Theory / d′ 判准」0 专节（ROC 仅作他处词面），四态=增，豆包自留地 0 落地。触发词：signal detection theory、SDT、d-prime、criterion c、beta、A'、B''、ROC、AUC、ideal observer、log-linear correction、response bias、distribution shift masquerading as criterion shift。
