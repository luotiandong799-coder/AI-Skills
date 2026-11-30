# r833A · 竞争风险与 Fine-Gray：把竞争事件当删失会高估绝对风险

> VI · 2026-11-30 实拉 · 一手 WebFetch 200 逐字（Clinical Biostats）+ WebSearch 逐字（ISPOR / PMC / Stata / Zhen Lu）交叉 · 4 独立域

## 来源逐字

**Clinical Biostats《Cause-Specific And Subdistribution Hazards》WebFetch 200 全文逐字**（第一独立域·统计方法站点）：
- "When more than one type of event can end follow-up, the event types compete: experiencing one prevents a person from experiencing another as the first event."
- cause-specific hazard 定义 `λ_k(t|x)=lim_{Δt↓0} P(t≤T<t+Δt, J=k | T≥t, x)/Δt`——"It is the instantaneous rate of cause k at time t, conditional on having had no event of any cause by t."
- CIF `F_k(t|x)=P(T≤t, J=k|x)`；subdistribution hazard `λ*_k(t|x)=f_k(t|x)/(1−F_k(t|x))`——"Its denominator is the probability of not yet having experienced cause k, including people who have already experienced a competing cause."
- 风险集："At time t, the cause-specific hazard uses people who are still free of all event types. A person whose first event was a competing cause has left this risk set. The subdistribution hazard instead ... People with a prior competing event remain represented in that denominator."
- 区间算例：100 人无删失，第 1 年末 20 人 A、10 人 B、70 人 event-free；第 2 年 7/70=10%（cause-specific），subdistribution `0.07/0.80=8.75%`——"The calculations differ because the denominators answer different questions."
- 常 hazard 算例：`λ_A=0.08`、`λ_B=0.12`，`S(t)=exp(−0.20t)`，`F_A(5)=0.08/0.20(1−e^−1)≈0.2528`；对照 `1−e^(−0.08×5)≈0.3297` "is the risk under a model with only A's hazard and no competing event. It is not the observed-world cumulative incidence."
- 系数：`exp(β_r)` 是 cause-specific hazard 的乘性变化、"not necessarily a 33.0% lower cumulative incidence of A"；Fine–Gray `exp(γ_r)` "describes the relative rate of increase in the event's cumulative incidence on the subdistribution scale, with competing-event cases retained in the risk set. It is not a risk ratio at a specified time"
- "Opposite coefficient signs are possible." 两者 "describe distinct estimands; they do not, by themselves, establish a causal effect."
- 常见错误："report a cause-specific hazard ratio and a subdistribution hazard ratio as though both were alternative estimates of the same 'risk ratio,' then select whichever supports the preferred conclusion. They are not interchangeable."
- 报告要求："Reports should name the event type, the hazard being modeled, the comparison, and the relevant risk set."

**ISPOR《An Introduction to Competing Risks》WebSearch 逐字**（第二独立域·专业学会刊物）：
- "A cumulative incidence function (CIF) should be used in the presence of competing risks to avoid overestimation and bias using the Kaplan-Meier method in traditional survival analysis"
- "The Cause-specific hazard function is more appropriate for etiologic research objectives. The Subdistribution hazard function is more appropriate for prognostic research objectives."
- "The use of a Kaplan-Meier survival function in presence of competing events violates the assumption of independent censoring."
- "the CIF, accounting for censored observations in its risk set, avoids overestimation compared to the traditional Kaplan-Meier estimate, and is the preferred method of measuring incidence in the presence of CR."

**PMC5326634《Survival analysis in the presence of competing risks》WebSearch 逐字**（第三独立域·同行评审教程）：
- "the 'status==1' indicates that only status value of 1 is considered as event and other values are considered as censored."
- "The motivation for Fine-Gray model is that the effect of a covariate on cause-specific hazard function may be quite different from that on CIF."
- "The former considers competing risk events as non-informative censoring, whereas the latter takes into account the informative censoring nature of the competing risk events."
- `FGR()` from `riskRegression` "calls another function `crr()` from the `cmprsk` package."

**Stata Gutierrez《Competing-risks regression》Boston 2010 PDF WebSearch 逐字**（第四独立域·软件厂商官方）：
- "a competing-risk event is an event that impedes what a researcher actually 'wants' to see ... In general you cannot treat competing events as censored because 1. The competing events might be dependent, and you usually can't test this 2. You are unwilling to apply your results to a counter-factual world where the competing event doesn't exist"
- "The confusion ... sometimes, it is okay to think of competing events as censorings. But this is merely a computational device ... your interpretation of the results should never do so ... some software, such as that for Kaplan-Meier curves, is not appropriate if you treat competing events as censored."

**Zhen Lu 个人主页《Competing Risk、Cause-Specific Cox 与 Fine-Gray》2026-04-04 WebSearch 逐字**（中文交叉，立场登记）：
- "cause-specific Cox 往往更自然，因为它聚焦于在仍然 event-free 且 alive 的人群中的 hazard"；"Fine-Gray 或 CIF 更合适，因为 competing event 不是被'技术性删失'掉，而是被纳入了实际风险计算"；"当研究结局本身就是死亡时，死亡不再是 competing event，而是目标事件本身"。

诚信：PMC 全文页 WebFetch 返回 HHS vulnerability 页（非原文），Stata PDF WebFetch 因本地回退禁用失败——两处降级为 WebSearch 逐字并如实登记，不冒充全文渲染。

## 三独点

**独点1｜竞争事件不是删失；先定 estimand 再选模型。** 竞争事件=阻止目标事件作为首事件被观察到的事件；把它当非信息删失会让 KM 的 1−S 高估绝对发生率并违反独立删失假设。选型由问题定：病因学/机制问题（治疗是否改变目标事件在 still event-free 人群中的瞬时率）用 cause-specific Cox；预后/绝对风险问题（真实世界到t时实际累计发生多少）用 CIF + Fine–Gray。目标事件本身是死亡时，死亡不是竞争事件，标准 Cox 即可——同一研究内两套模型并存是问题变了，不是前后矛盾。

**独点2｜两个 hazard 的风险集不同，HR 不可互换、符号可相反。** cause-specific 分母=尚未发生任何事件者；subdistribution `λ*=f/(1−F)` 分母=尚未发生目标事件者，已发生竞争事件者仍留在分母。累计量 `F_k(t)=∫_0^t S(u)λ_k(u)du`，`S(u)=exp(−∫Σ_j λ_j)`——竞争事件通过压缩 event-free 人群改变 CIF。算例 25.28% vs 32.97%；`exp(−0.40)=0.67` 是瞬时率低 33% 而非 CIF 低 33%，`exp(0.25)=1.28` 是亚分布尺度速率而非"某时刻概率高 28.4%"。报告固定四件：事件类型/所建 hazard/比较对象与风险集/绝对风险（CIF）数值。

**独点3｜落地验收与边界。** 验收：①先声明 estimand；②有竞争事件时禁用 1−KM 报发生率；③不得把两个 HR 当同一 risk ratio 挑着报；④给有意义时点的 CIF 绝对风险。与 §二十六 生存分析（KM/Cox/log-rank，无竞争事件）异命题、与 r829A 校准/ r831A 漏斗图异命题；r756B 多重检验校正管 family 错误率、本条管风险集与 estimand，不复用。agent 侧把"竞争事件"迁移为"目标结论被先发生的另一结果截断（如任务被取消/样本退出）"，属跨领域类比按 rules/08 §五标推断，不冒充统计实证。

## 判重
全库 SKILL.md + module-memory + co-learn 对 `competing risk`/`Fine-Gray`/`亚分布`/`竞争风险`/`cumulative incidence` 精确扫描 0 专节；VI 已有生存分析节（r819A）只处理右删失单事件，未涉及竞争事件与 CIF，属异命题不复用。豆包自留地 WB 0 落地。
