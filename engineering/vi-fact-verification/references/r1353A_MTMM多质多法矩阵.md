# r1353A · 多质多法矩阵 MTMM（Multitrait-Multimethod Matrix）

> VI · 2026-12-15 实拉，≥4 独立域一手；Campbell & Fiske 1959 原始框架 + Kenny 官方 SEM 页 + 兰卡斯特心理学词汇表 + 百度/搜狗/360 百科中文交叉。

## 一、定义与矩阵结构

Campbell 与 Fiske 1959 提出：用 **≥2 个理论上不同特质 × ≥2 种不同方法** 全交叉测量，得到的相关矩阵即 MTMM。方法可为 instrument-based（Guttman/Likert/Thurstone）、occasion-based（时点1/2/3）、informant-based（自评/上级/下属）。

矩阵四类相关（Kenny 命名）：

| 区块 | 含义 | 期望 |
|---|---|---|
| 主对角线（monotrait-monomethod） | 同 trait 同 method | **信度估计，不是相关**；填相关必=1.0；应全表最高 |
| 效度对角线（monotrait-heteromethod / homotrait-heteromethod） | 同 trait 不同 method | 应显著高 → 聚合效度 |
| 异质同法（heterotrait-monomethod） | 不同 trait 同 method | 应低；若高于异质异法 → 方法变异 |
| 异质异法（heterotrait-heteromethod） | 不同 trait 不同 method | 应最低，且不超过对应行列效度系数 → 区分效度 |

## 二、Campbell-Fiske 三条眼判规则

1. **收敛效度**：同一特质不同方法测量应聚合（效度对角线显著）。
2. **区分效度**：不同特质不同方法相关不应过高，尤其相对效度对角线。
3. **方法变异**：若异质同法相关 > 异质异法相关，说明方法因素在起作用（同量表光环/共同方法偏差）。

一个优秀测验三特征（百度/科普中国逐字）：① 与其他方法测同一构念的分数一致；② 与理论上不相关的测量不相关；③ 方法极少显示偏差证据。

## 三、判据与边界

- **四角一起看**：只报「同方法测同一东西 r=.8」不构成效度证据；须同时给异质对照与方法变异检查。
- **眼判启发式非定量标准**：Kenny 官方 limitations —— no standard for "good" results、not very precise、不给 trait/method 方差比例。
- **CFA-MTMM 识别门槛**：标准 CFA 令每条测量同时 load 在 trait 与 method 因子（两类因子通常假设独立、trait 间相关、method 间相关）。须 ≥3 trait × 3 method 才识别；载荷全相等、或某两因子无区分效度时不识别。全交叉常做不到 → 可用去掉方法因子的 modified matrix（收敛与区分效度本质不要求方法因子）。
- **成本**：测验次数多、时间长、费用高，实际使用不多（中文百科一致）；应用实例=梅尔职业倦怠。

## 四、与既有节分工

- §r1324A EFA/CFA：单方法多特质的结构效度；MTMM 专管多方法交叉与方法变异。
- §r1220A ω：载荷信度（单一测量内部一致）；MTMM 主对角线信度只是入场。
- §r1320A ICC：评分者一致性；MTMM 的 informant-based 方法可含评分者，但 ICC 不检方法变异。
- §r788B Bland-Altman：两方法一致性（连续量）；MTMM 是构念级相关结构。

## 来源（2026-12-15 实拉）

- 百度百科《多特质-多方法矩阵》 https://baike.baidu.com/item/多特质-多方法矩阵/22117266
- 科普中国《多特质-多方法矩阵》 https://www.kepuchina.cn/article/articleinfo?business_type=100&classify=0&ar_id=256592
- 搜狗百科 https://baike.sogou.com/v167443786.htm ；360 百科 https://baike.so.com/doc/26932401-28296916.html
- Lancaster University Psychology Glossary https://www.lancaster.ac.uk/fas/psych/glossary?p=8491
- David A. Kenny《SEM: MTMM》 https://davidakenny.net/cm/mtmm.htm
