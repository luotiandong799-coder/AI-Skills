## 九、统计功效：没显著差异不等于没效果，事后功效不等于证据（r795D 独立实拉 2026-11-22，≥2 独立域一手交叉，3 独点）

§八验「证据是否足够支持结论」，本章补一个高频误判：只报 `p` 不报效应量与区间，把样本不足造成的「没检出」写成「不存在」。

**独点1** 三元组完整性：任何验证报告须同时出现功效、效应量、置信区间并给出 α；只有 `p<0.05/0.01` 而无 CI 判不合格。Giner-Sorolla 2024 逐字：四参数 α / population effect size / sample size / power 绑在一个设计上；「Once the study is analyzed, confidence intervals replace calculated power in describing results」。

**独点2** 非显著措辞禁令：`p>α` 时正文禁止写「无效应/等效/证明无效」，只允许「未检出/证据不足」；要声称等效须给等效性界值并证明 CI 完全落在界内。Greenland 2016 逐字：除点估计恰好等于零外，「it is a mistake to conclude from P > 0.05 that a study found 'no association'」。

**独点3** 事后功效禁令：效应量来自同一样本又用于回算该样本 power → 无效证据（Giner-Sorolla：no new information is gained）。只允许先验设计功效，或输入固定/外部效应量的 sensitivity analysis，其输出是 MDE（最小可检测效应）：「inputs the desired power and likely usable sample size, returns the minimum population effect size detectable at this power」。

- **判重：`统计功效` 全库仅 agent-evolution 一句实验层交集流量不足；`power analysis` 0，本体 0 专节；与 §八 oracle/mutation、§九 Bland-Altman 分工不复用。豆包自留地 WB 0 落地。**
- **来源与诚信**：https://pmc.ncbi.nlm.nih.gov/articles/PMC11193916/?report=classic（Giner-Sorolla 等，Personality and Social Psychology Review，2024，WebFetch 200 逐字：四参数 / MDE sensitivity / 事后功效循环 / CI 替代 power）；https://pmc.ncbi.nlm.nih.gov/articles/PMC4877414/?report=classic（Greenland/Senn/Rothman 等，Eur J Epidemiol，2016-05-21，WebFetch 200 逐字：power 的 pre-study 定义 / type-II / P>0.05 误读禁令 / 必看 CI）；https://pmc.ncbi.nlm.nih.gov/articles/PMC1771282/（Br J Ophthalmol 社论，WebFetch 逐字：1−β 定义与样本量/α/MDE/方差 关系）。EBI Europe PMC fullTextXML HTTP 500；PDF 仅返回下载页；改用 ?report=classic 成功。 逐字全文与判非见 `references/r795D_统计功效.md`。
