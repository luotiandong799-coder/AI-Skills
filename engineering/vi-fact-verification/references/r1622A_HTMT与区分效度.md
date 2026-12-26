# r1622A · HTMT 与 Fornell–Larcker 区分效度（VI · 2026-12-26 实拉）

> 主题：潜变量区分效度判别准则 HTMT / HTMT2 与 Fornell–Larcker 准则的失效条件及正确判据。
> 判重五重锁：全库精确扫描 `HTMT`/`Fornell`/`区分效度` 仅 `engineering/vi-fact-verification/references/r1248A_测量不变性.md:16` 判重词面与 `memory/co-learn/workbuddy/2026-12-11/...r1248...` 同句，0 机制专节；与 §r1220A McDonald ω（信度）、§r1244A Kendall（等级一致）、§r798B IRR（评分者间）、§r1248A（跨群测量不变性）、§r1593C（α 下界）、§r1619A（G 理论）异命题。四态=增（加厚现有），0 新建；豆包自留地 `wb-execute-discipline`/`wb-context-compressor` 0 落地。GH 找同类：自用仓 `gh search code "HTMT"` 仅命中上述判重句，0 专节；外部同类见下方一手来源。

## 一手逐字摘录（2026-12-26，5 独立域）

1. Henseler 官方 HTMT 计算器 <https://www.henseler.com/htmt.html>（作者本人站，第一域）：
   - "a frequently applied approach ... is the Fornell-Larcker criterion (Fornell & Larcker, 1981). However, if used in combination with results of varianced-based structural equation modeling such as traditional partial least squares path modeling and generalized structured component analysis, the Fornell-Larcker criterion lacks sensitivity (Rönkkö & Evermann, 2013), and if used in combination with consistent estimates, it lacks specificity (Voorhees, Brady, Calantone & Ramirez, 2016)."
   - "the heterotrait-monotrait ratio of correlations (HTMT). The HTMT is a measure of similarity between latent variables. If the HTMT is clearly smaller than one, discriminant validity can be regarded as established. In many practical situations, a threshold of 0.85 reliably distinguishes between those pairs of latent variables that are discriminant valid and those that are not."
   - "The HTMT tends to be upward biased if the measurement of the latent variables is not tau-equivalent and the correlation between the latent variables approaches 1. In this case, it may be better to rely on a modified coefficient, the HTMT2 (Henseler, 2021; Roemer, Schuberth, and Henseler, 2021). The HTMT2 is a consistent estimator of the correlation between latent variables, and it is usually somewhat smaller than the HTMT. However, it can only be determined if all empirical correlations are positive."
   - "the HTMT is relatively easy to compute; it only requires the correlations of the observed variables as input. No exploratory or confirmatory factor analysis is needed."

2. Roemer, Schuberth & Henseler (2021), *HTMT2—an improved criterion for assessing discriminant validity in structural equation modeling* <https://pdfs.semanticscholar.org/1618/66b5f929d7734ed75fff1850e0a101d95b14.pdf>（PDF 一手，第二域；pypdf 全文提取核对）：
   - "The HTMT2 is designed in analogy to the HTMT but relies on the geometric mean instead of the arithmetic mean."
   - "the HTMT assumes tau-equivalence (Henseler et al., 2015; Rönkkö and Cho, 2020) and thus is likely to be biased in empirical cases, in which this assumption rarely holds (e.g. McNeish, 2018)."
   - "we show that the HTMT2 is a consistent estimator for the inter-construct correlation in the case of congeneric measurement models."
   - "However, the HTMT2 can only be determined if all correlations between involved observable variables are positive."
   - "the proposition was to compare the HTMT to a pre-defined threshold value ... threshold values range from 0.85, which is considered a conservative benchmark ... the 90% bootstrap confidence interval is larger than 1 warranting a type I error rate of 5%."

3. MYPLS 方法文档 <https://getmypls.com/methods/discriminant-validity-and-htmt.html>（软件文档一手，第三域）：
   - "HTMTᵢⱼ = mean |r(heterotrait)| / √( mean |r(monotrait, i)| · mean |r(monotrait, j)| )"
   - "A single-indicator construct has no monotrait correlations; its monotrait average is taken as 1. Bootstrapping gives a confidence interval for HTMT."
   - "Below 0.85, or below 0.90 for conceptually similar constructs"; "The upper bound of the bootstrap confidence interval is below 0.85 (0.90); a one-tailed test is recommended"; "Simulations show that the Fornell-Larcker criterion and cross loadings often fail to detect discriminant validity problems".

4. ChatSRS APA 7 报告模板 <https://chatsrs.com/blog/apa-validity-report>（中文实务一手，第四域）：
   - "HTMT < .85 Henseler et al.(2015) 较为严格的保守标准；HTMT < .90 Gold et al.(2001) 常用宽松标准；HTMT 置信区间不含 1.0 Henseler et al.(2015) Bootstrap 95% CI 判断"
   - "5000 次是目前学界通用标准，部分期刊要求 10000 次。置信区间须报告 95% CI(Bias-Corrected and Accelerated, BCa)，若 CI 上界 < 1.0，区分效度成立。"

5. Henseler, Ringle & Sarstedt (2015), *Journal of the Academy of Marketing Science* 43(1):115–135 <https://doi.org/10.1007/s11747-014-0403-8>（原始论文元数据与摘要，第五域）："By means of a simulation study, we show that these approaches do not reliably detect the lack of discriminant validity in common research situations."

## 落地规则
- 验证「两个潜变量是否实测可区分」时，以 HTMT 点估计 + bootstrap CI 为主判据；Fornell–Larcker/交叉载荷只能作辅证，单报 √AVE>r 不得宣称区分效度成立。
- 载荷异质（congeneric）或构念相关接近 1 时优先 HTMT2；出现负的观测相关则 HTMT2 不可用，退回 HTMT 并声明偏差方向。
- 与信度（§r1593C α/ω）、测量不变性（§r1248A）、G 理论（§r1619A）三节分工，不复用其结论。
