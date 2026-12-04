# r888A · 多重插补（Multiple Imputation）与 Rubin 合并规则 — 一手全文与判非

> 采集 2026-12-04。所属模块 VI（事实与结果验证）。3 独点，≥2 独立域一手逐字。

## 一手来源逐字

**mice-py 官方文档《Rubin's Rules》(readthedocs.io/theory/rubins_rules.html，WebFetch 200 全文逐字)**
- 三步合并公式：对标量参数 m 个完整数据集的估计 θ̂ᵢ 与方差 Uᵢ — 合并点估计 θ̄=(1/m)Σθ̂ᵢ；插补内方差 Ū=(1/m)ΣUᵢ；插补间方差 B=(1/(m−1))Σ(θ̂ᵢ−θ̄)²；**总方差 T=Ū+(1+1/m)B**；标准误 √T。
- 自由度：λ=(1+1/m)B/T，ν_old=(m−1)/λ²；Barnard & Rubin (1999) 用完整数据自由度 ν_com 调整 ν_obs=ν_com+1/(ν_com+3)·ν_com·(1−λ)，ν=ν_old·ν_obs/(ν_old+ν_obs)；区间 θ̄±t_(ν,0.975)√T。
- 缺失信息比例三量：r=(1+1/m)B/Ū（relative increase in variance）、λ=(1+1/m)B/T（proportion of total variance due to missingness）、γ=(r+2/(ν+3))/(r+1)（fraction of missing information, fmi）。**m=1 时无法合并**——B 无法估计，退化为完整数据自由度。
- 逐字："mice-py 0.1 reported λ under the name FMI; since 0.2 fmi is γ"。

**MetricGate 中文文档《調查資料的多重插補》(metricgate.com/docs/zh-tw/multiple-imputation-survey，WebFetch 200 全文逐字)**
- 插补阶段随机回归产生 m 个完整数据集：Ŷ_miss=β̂₀+β̂₁X+ε，ε~N(0,σ̂²)，从残差分布抽样扰动。
- 合并规则同上，λ 与相对效率 RE=1/(1+λ/m)；λ<0.10 影响轻微。
- m 的选择：传统 m=5 已足够；较新研究建议 m ≥ 不完整案例百分比（30% 项目遗漏需 m=30 或更多以稳定方差估计）。
- **协调性 congentiality 逐字**："插補模型的豐富度必須至少與分析模型相當。若分析模型包含交互作用項，插補模型也必須將其納入；否則插補數值將會出現系統性不一致。"
- 步骤五件：查看遗漏模式评估 MAR 合理性 → 建插补模型（含结果变量/预测变量/可预测遗漏的辅助变量）→ 不同随机种子产生 m 集 → 同一统计分析各集 → Rubin 合并 + 报 λ 与 RE。

**MetricGate 博客《Common Mistakes in Multiple Imputation》(WebFetch 200 全文逐字)**
- 逐字："Excluding the outcome biases everything. The imputation model must be at least as rich as the analysis model. Include the outcome, all covariates, and auxiliary variables."
- MCAR/MAR/MNAR 三机制：MCAR 遗漏与任何变量无关、完整案例分析无偏（例外非常态）；MAR 遗漏只依赖观测变量、纳入这些变量后 MI 有效；**MNAR 遗漏依赖未观测值本身、标准 MI 有偏，须敏感性分析**。
- Little's MCAR 检验：不显著与 MCAR 一致但不证明；显著确认非 MCAR 但**不能区分 MAR 与 MNAR——该区分从根本上无法仅凭观测数据检验**。
- 逐字："Should I average imputed datasets and analyze them once? No. Averaging imputed values discards the between-imputation variance that captures uncertainty due to missingness, producing standard errors that are too small."
- m：Rubin 1987 的 m=3–5 已过时；现代至少 m=20 稳定 SE，FMI>30% 用 m=50+。

**百度百科《多重填补法》(WebFetch 200 全文逐字)**
- Rubin 1978 提出；贝叶斯框架 MCMC 取后验分布，PMM（预测均值匹配）选最接近填补值的原始观测；适用 MAR；m 随缺失率升高增加；三阶段=填补模型构建/多次插补/结果整合（Rubin 合并法则算回归系数与标准误）。

## 判据（3 独点）

1. **单一插补"填了就算"是假确定**：点估计看着对，但把猜测当已测数据 → SE 偏小。MI 的正确性来自"多次随机插补 + 分集分析 + Rubin 合并"，**总方差 T=Ū+(1+1/m)B 必须显式加入插补间方差 B**；删掉 B 等于把缺失信息的不确定性抹掉。验收看是否报了 θ̄/T/λ/fmi，只报一个"填补后回归结果"判不合格。
2. **MAR/MNAR 不可由数据自证，须事前假设 + 事后敏感性分析**：Little 检验只能否证 MCAR，MAR vs MNAR 根本无法从观测数据判定。结论依赖"遗漏只依赖观测变量"这一不可检验假设 ⇒ 报告必须声明缺失机制假设，并对 MNAR 做敏感性分析（否则结论强度须下调）；把 MI 输出当"数据完整了"是误用。
3. **协调性 + 辅助变量决定 MI 是否真的无偏**：插补模型须至少与分析模型一样丰富（含结果变量、所有协变量、交互/非线性项、预测遗漏的辅助变量）；排除结果变量会把估计压向零、attenuate 目标关联；辅助变量能改善插补质量且不引入偏倚，真正的风险是漏掉驱动遗漏的变量。m 不是"填 5 次"的仪式——FMI>30% 要 50+，否则 B 估计不稳。

## 来源与判非

- 一手：mice-py《Rubin's Rules》官方文档全文逐字（公式/自由度/三量/m=1 退化）· MetricGate 中文多重插补文档全文逐字（扰动回归/RE/m=30/协调性）· MetricGate 博客常见错误全文逐字（三机制/Little 检验/不可平均/m=20-50）· 百度百科多重填补法全文逐字（Rubin1978/MCMC/PMM/三阶段）。均 2026-12-04 WebFetch 200 逐字。
- 判重：全库 SKILL.md 精确扫描 `multiple imputation`/`多重插补`/`MNAR`/`missing data` — 本体 0 命中（VI §r796D TOST、§r788B Bland-Altman 均为异命题）；VI module-memory 0 命中。豆包自留地 WB 0 落地。
- 判非：不把"缺失<5% 直接删"当通用规则（MetricGate 明确 MCAR 是例外非常态）；不虚构 MNAR 的检验方法（官方明言观测数据无法区分 MAR/MNAR）；algorithm.tamnd 的算法伪码页作二手登记、不冒充一手论文原文。
