# r1279A 逐字全文与判非｜折半信度与 Spearman-Brown 校正（VI · 2026-12-12 实拉）

## 定位
本条管「只有一次施测、无法重测时如何估计内部一致性，以及半份相关为什么必须做长度校正」。与 §r1220A McDonald ω（直接对题目负荷建模、需 tau 等价或 congeneric）、§r1244A Kendall τ（等级一致性效应量）、§r1224A CVI（专家评条目代表性）分工不同；全库精确扫描 `折半信度`/`分半信度`/`Spearman-Brown`/`KR20`/`Kuder-Richardson` 0 专节。

## 一手来源（≥4 独立域，逐字）
1. 科普中国《斯皮尔曼-布朗公式》 https://www.kepuchina.cn/article/articleinfo?business_type=100&ar_id=219852
2. MetricGate 折半信度（繁中） https://metricgate.com/docs/zh-tw/split-half-reliability 与英文版 https://metricgate.com/docs/split-half-reliability
3. 阿摩线上测验《信度估计方法与适用情境》 http://yamol.tw/subject-1-26500.htm
4. 新东方考研《心理测量知识点:信度(二)》 https://kaoyan.xdf.cn/201604/10456866.html
5. 百度百科《分半信度》 https://baike.baidu.com/item/分半信度 ；搜狗百科同名条 https://baike.sogou.com/v10541878.htm
6. 网易《心理测量学·公式汇总》 https://www.163.com/dy/article/LBJRC8EG0518DBFU.html

## 独点1 · 半份相关不是全测验信度，必须长度校正；两半不等值换 Guttman
- 逐字（阿摩）：「兩半相關尚不是全份測驗的信度,需用斯布公式校正。只有一份測驗、只施測一次時,折半法是可行方法。」
- Spearman-Brown：r_SB = 2·r_h / (1 + r_h)，r_h=两半分数的 Pearson 相关；通式 r_n = n·r / [1+(n−1)r]，n=新长度/原长度，隐含新增题与原題同品质（科普中国/新东方/阿摩一致）。20 题信度 .50 加 40 题（n=3）→ 3×.5/[1+2×.5]=.75。
- 假设两半真分数方差相等（平行两半）。方差不等时改用 Guttman λ4：r_G = 2(1 − (s₁²+s₂²)/s_t²)；MetricGate 逐字「A gap greater than 0.03 between Spearman-Brown and Guttman signals meaningfully unequal half variances」→ 差距 >0.03 采用 Guttman。
- 分割法：奇偶分割对称分配难度/疲劳/练习效应优于前后对半（后者疲劳集中后半、后段题较难时系统性偏低）；随机分割平均无偏但单次分割可能不具代表性。奇偶与前后对半结果差 >0.05 提示题目顺序效应、题目不可交换（MetricGate）。

## 独点2 · Cronbach α 是所有折半值的平均，速度测验折半优于 α
- 逐字（MetricGate）：「Cronbach's alpha is algebraically the mean of all possible split-half reliabilities corrected by Spearman-Brown.」单一折半估计可高于或低于 α，取决于怎么切；α 对所有分割取平均更稳定，但需 tau 等价（题目因素负荷量相等）。
- 逐字（MetricGate）：「On speeded tests, unanswered items inflate covariance among late items, causing alpha to be misleadingly high. An odd-even split-half estimate avoids this because both halves contain similar proportions of late items.」限时留白而非答错→后段题协方差膨胀→α 虚高；奇偶折半两半含相近比例后段题故不受影响。
- 判据：只有一次施测且不想依赖 tau 等价值用折半；速度测验/怀疑顺序效应时优先奇偶折半并与 α 交叉核对；报折半信度必须报分割方式、r_h 与校正后 r_SB。

## 独点3 · KR20/KR21 的适用与边界，折半信度最大短板是"分成对等两半"
- KR20 = K/(K−1)·[1 − Σp_i q_i / S²_X]，适用二分计分（对/错），α 在二分计分时与 KR20 相等；KR21 额外假设所有题难度相同，难度差异明显时通常低于 KR20（阿摩/网易/新东方）。
- 优势（百度百科）：只需一次施测、避开重测的练习效应与构念波动低估、时间因素不影响故信度往往较高。劣势：把量表分成真正对等的两半最难。
- 判别：题总相关低/异质题不应合并报单一内部一致性；KR-21 难度相同假设 ≠ α 等值测量条件，不能因「题目不同」就断言所有公式都低估。
- 边界：折半只估内部一致性，不证明单维或效度；与 §r1220A ω（载荷建模）、§r1244A Kendall（评分者/等级一致）分工不复用。

## 判非与降级
- 未采纳各源的具体算例数值（0.82/0.85/0.92 等）作为固定阈值；判据取公式、假设、分割法与交叉核对规则。
- KR20/KR21 仅作二分计分补充说明，不与折半主体混为同一方法。
