# r829A · 校准斜率与 Hosmer-Lemeshow（VI · 2026-11-29 实拉全文）

## 来源与逐字

### 一、Europe PMC PMC12684155 Table 2 脚注（同行评审全文，WebFetch 逐字）
- “The Brier score quantifies overall predictive performance, with lower values indicating better performance.”
- “The C-statistic measures the ability of the model to distinguish patients with different treatment outcomes, with higher values indicating better discrimination.”
- “The overall calibration indicates whether the model correctly estimates the overall fraction of the study population experiencing unsuccessful treatment, with a value of zero indicating perfect calibration.”
- “When paired with good overall calibration, a calibration slope close to 1 indicates that the model is well calibrated for high- and low-risk individuals.”
- “The Hosmer-Lemeshow statistic provides an additional measure of calibration within different risk levels. We estimated this statistic using 10 bins.”
- 方法段逐字：“We assessed out-of-sample predictive performance via 10-fold cross-validation and compared models in terms of the Brier score, C-statistic, visual inspection of calibration plots, calibration intercept and slope and Hosmer-Lemeshow goodness-of-fit statistic.” “We selected the best-fitting model as the one that minimised overall predictive error (assessed via the Brier score).”
- URL: https://europepmc.org/article/view/PMC12684155/table/T2/version/1

### 二、LWW Critical Care Medicine 35(9):2052-2056（Kramer & Zimmerman 2007，WebSearch 摘要逐字；原文页 WebFetch 404 如实登记，不冒充全文）
- 设计：数据模拟 n=5,000 / 10,000 / 50,000，每种 replicated 1,000 次；每患者死亡概率由 23 个风险变量生成函数产生。
- 结果逐字：“Under conditions of perfect fit, the Hosmer-Lemeshow test was not influenced by the number of patients in the data set. In situations where there was a slight deviation from perfect fit, the Hosmer-Lemeshow test was sensitive to sample size.” 完美拟合外另设观测死亡率与预测相差 0.4%。
- 百分比逐字：“For populations of 5,000 patients, 10% of the Hosmer-Lemeshow tests were significant at p < .05, whereas for 10,000 patients 34% of the Hosmer-Lemeshow tests were significant at p < .05. When the number of patients matched contemporary studies (i.e., 50,000 patients), the Hosmer-Lemeshow test was statistically significant in 100% of the models.”
- 结论逐字：“Caution should be used in interpreting the calibration of predictive models developed using a smaller data set when applied to larger numbers of patients. A significant Hosmer-Lemeshow test does not necessarily mean that a predictive model is not useful or suspect. While decisions concerning a mortality model's suitability should include the Hosmer-Lemeshow test, additional information needs to be taken into consideration. This includes the overall number of patients, the observed and predicted probabilities within each decile, and adjunct measures of model calibration.”
- URL: https://journals.lww.com/idoj/00003246-200709000-00007.fulltext

### 三、爱科学（王晓晓 / 赵一鸣，临床流行病学与循证医学，2018-09-10，WebFetch200 全文逐字）
- “校准曲线或者校准图……其实就是实际发生率和预测发生率的散点图。实质上，校准图曲线是把Hosmer-Lemeshow拟合优度检验的结果可视化了（为方便起见，后面我们简称为H-L检验）。”
- “表中步骤1的1到10是根据每个观察单位的预测概率从小到大排序，分成的十组。”
- “图中增加了一条理想的橙线，橙线代表的是y=x，代表预测和实测发生率完全一样。所以说，蓝线和橙线越接近说明预测和实测发生率越接近，说明模型越好。”
- “H-L拟合优度检验p值0.266>0.05，说明当前模型和理想中的完美模型没有统计学差异，是可以接受的。也就是说如果校正曲线预测发生率和实测发生率越接近y=x，同时H-L拟合优度检验p值>0.05，说明模型越好。”
- URL: https://www.iikx.com/news/statistics/1932.html

### 四、readingtheevidence.net 定义页（WebFetch200 聚合定义，作旁证不冒充一手）
- “it depends on the arbitrary number of bins, has little power in small samples and too much in large ones, and says nothing about the direction or size of any miscalibration. Many methodologists now prefer calibration plots and the calibration slope, which show where and how a model goes wrong.”
- URL: https://readingtheevidence.net/terms/hosmer-lemeshow-test

## 三独点结论（正文见 SKILL.md §r829A）
1. 校准三口径（Brier / overall calibration + slope / H-L）回答不同问题，报“校准良好”须截距+slope+分箱图三者齐。
2. H-L 对样本量极度敏感：大样本微小偏差即可 100% 显著，显著不等于模型作废。
3. 校准曲线与 H-L 同源不可互替：10 分箱掩盖箱内局部失效，H-L 单一卡方丢方向与幅度。

## 判非与去重
`校准斜率`/`calibration slope`/`Hosmer-Lemeshow`/`H-L检验`/`Wald检验`/`calibration intercept` 全库 SKILL.md + module-memory + co-learn 0 机制专节；`calibration` 命中为 ECE/Conformal/Brier(§r824A) 异命题；`拟合优度` 命中多在 SPSS 操作语境。与 §r824A Brier/Murphy 分解、§r788B Bland-Altman 分工不复用。豆包自留地 WB 0 落地。
