# §r1378D · Lin 一致性相关系数 CCC（2026-12-16 实拉）

## 来源（≥2 独立域一手）

- Statistics Canada《Estimating agreement coefficients from sample survey data》PDF（2012，2026-12-16）
- NCSS PASS Chapter 812 Lin's Concordance Correlation Coefficient PDF（2026-12-16）
- Springer BMC《Using multiple agreement methods for continuous repeated measures data》PDF（2020，2026-12-16）

## 方法论独点

### 独点1

CCC ρc=2σ12/(σ1²+σ2²+(μ1−μ2)²) 同时评准确度（偏离过原点 45° 一致线）与精密度（偏离拟合线），Pearson ρ 只测相关不测一致——两台秤之一恒显示两倍体重仍 r=1；CCC=ρ×准确因子 χa，ρc=0 iff ρ=0，且 −|ρ|≤CCC≤|ρ|≤1。

### 独点2

★CCC≤|ρ| 是诊断钥匙：ρ 低=精密度差（点散），ρc/ρ 比小=系统偏倚（位置漂移 v 或尺度漂移 ω）；两者合看才知道该改精度还是改准确度。连续测量有自然尺度才用 CCC，无自然尺度（可任意重标为均值0方差1）时谈边缘矩之差无意义；二分类一致性用 kappa（r855B）。

### 独点3

重复测量用 CCC 纵向扩展（King/Carrasco/Jover：混合效应+交互项）；CCC 基于线性混合模型，模型假设不成立则据它算的一致性指标同样不可信；样本量≥10 即可计算。与 §r788B Bland-Altman 分工——BA 给差值±LoA 图示，CCC 给单一 0–1 系数。

## 判重与落点

- 五重判重（标题/定位/refs/module-memory/co-learn）锁真空；四态=增（加厚现有）。
- StatCanada+NCSS PASS+Springer BMC 逐字；落 SKILL §r1378D → 1.66.1
