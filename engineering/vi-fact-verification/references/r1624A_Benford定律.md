# r1624A · 本福特定律 Benford's Law 首位数字审计（VI · 2026-12-26 实拉）

> 主题：用首位数字分布（及首位两位/求和等扩展检验）筛异常数据；判据、阈值、样本量与失效边界。
> 判重五重锁：全库扫描 `Benford`/`本福德`/`本福特` 0 命中（SKILL.md 与 references/kb 均为 0），与 §r1486A 数值闸门、§r1381D 不确定度传播、§r1567A 构念效度无重叠。四态=增（加厚现有），0 新建。GH 找同类：外部同类见下方一手来源。

## 一手逐字摘录（2026-12-26，5 独立域）

1. U.S. Bureau of Labor Statistics 研究论文 Swanson, Cho & Eltinge (2003) <https://www.bls.gov/osmr/research-papers/2003/pdf/st030020.pdf>（政府统计机构一手，第一域）：
   - "the proportion of 'real world' numbers whose leading digit is d = 1, 2, 3, ..., 9 is approximately log10((d + 1)/d)"
   - "Hill (1995) published a paper with the first rigorous mathematical explanation of why the leading digits in many data sets follow Benford's Law."
   - "Modern applications of Benford's Law began in 1992, when Mark Nigrini examined the distribution of leading digits he found in some sales and expense data for his doctoral thesis."
   - "the scientific community is occasionally rocked by studies that turn out to contain falsified data, and Benford's Law is starting to be used there to detect such falsified data."

2. Hill (1999) "The Difficulty of Faking Data"（Cal Poly 数字共享库 PDF，第二域）<https://digitalcommons.calpoly.edu/cgi/viewcontent.cgi?article=1048&context=rgp_rsr>：
   - "Pr(first significant digit = d) = log10(1 + 1/d), d = 1, 2, ..., 9"
   - "This logarithmic distribution is the only distribution on the significant digits of real numbers that is invariant under changes of scale."
   - "Most people have preconceived notions of randomness that often differ substantially from true randomness."
   - "Identify properties of numerical datasets (of particular types) that are (a) highly likely to occur in true datasets of that type and (b) highly unlikely to occur in fabricated datasets of that type."

3. MetricGate 方法文档（统计软件文档一手，第三域）<https://metricgate.com/docs/benfords-law>（中文版 <https://metricgate.com/docs/zh-tw/benford-law-analysis>）：
   - "MAD benchmarks: below 0.006 is close conformity, 0.006–0.012 acceptable, 0.012–0.015 marginal, above 0.015 non-conforming."
   - "It applies to naturally generated quantities; it does not apply to assigned numbers such as phone numbers, ZIP codes, or uniform random data."
   - "A significant result is a red flag for deeper investigation, not proof of fraud; further substantive analysis is always required."

4. PMC8720889 · Azevedo et al. Benford's law R 方法论文（同行评审，第四域）<https://pmc.ncbi.nlm.nih.gov/articles/PMC8720889/>：
   - Z 统计量公式：`Z = (|P − P0| − 1/(2n)) / sqrt(P0(1−P0)/n)`；"If the values of Z-statistic exceed the critical value 1.96, the null hypothesis ... is rejected at 5% of significance level"
   - 首位两位共 90 格："The number of degrees of freedom is K–1, which means that for the first-two digits, the test is evaluated using 89 degrees of freedom."
   - "there are no objective critical scores for MAD test, Nigrini proposed critical scores for nonconformity, for conformity"

5. Decodethefuture 复算报告（含芝加哥 115,597 笔支付实测，第五域）<https://decodethefuture.org/en/benford-law-fraud-detection/>：
   - 卡方弱点："excess power: with enough records it rejects conformity over deviations too small to matter"（引 Cerqueti & Lupi 2022）
   - MAD 弱点："shows the mirror flaw: even a perfect Benford sample of 100 records has an expected MAD of about 0.0235, deep in 'nonconformity'."
   - 样本量："For a first-digit MAD verdict, plan on at least 1,000 records. For the first-two-digit MAD, about 3,000."
   - "A digit test is a screen run over a population. It tells you where to pull documents, never which invoice is fake."
   - 阈值带来源："Cerqueti and Lupi point out that these bands rest on Nigrini's 'personal experience and experimentation' rather than on a derived critical value."

6. 补充复算页 "Conformity Is a Choice"（第六域）<https://artwaste.land/strata/conformity-is-a-choice>：
   - 引 Nigrini 2012 第 7 章："Drake and Nigrini (2000) offer some guidelines based on personal [experience]"；同组数据 19,509 条 US 城市人口：卡方 17.4 拒、MAD 0.003119 判 close —— "One dataset, every defensible verdict"
   - 精确推导："A perfectly Benford dataset of fewer than 246 records is expected to be declared nonconforming, and no first-digit dataset under 1,533 records can expect to earn close conformity however Benford it is."

## 三条独有要点

1. **定律本身与适用前提**：`P(d)=log10(1+1/d)`（d=1..9 → 30.1%、17.6%、12.5%、9.7%、7.9%、6.7%、5.8%、5.1%、4.6%）；首位两位 `P(dd)=log10(1+1/dd)`（10 为 4.14%，99 为 0.44%）。它来自「尺度不变 + 多分布混合」（Hill 1995）：数据须自然生成、跨 2–3 个数量级、无上下限截断；**指派编号（电话/邮编/身份证）、受限量表分、统一定价（9.99）、审批限额附近的数据不适用**，硬测会系统性误报。
2. **判据体系要三件并用，单看一个会判错**：① 卡方拟合优度（首位数 df=8，首位两位 df=89，5% 临界 15.51 / 112.02）——大 n 下有「超额功效」，微小偏差也显著；② MAD 平均绝对偏差（首位 9 格、首位两位 90 格；首选阈值：首位 <0.006 接近、0.006–0.012 可接受、0.012–0.015 临界、>0.015 不符合；首位两位 0.0000–0.0012 / 0.0012–0.0018 / 0.0018–0.0022 / >0.0022）——**阈值来自经验不是推导**，且小样本下完美 Benford 也判「不符合」（完美样本 n<246 即预期被判不符合；n<1,533 难达 close）；③ 逐位 Z 检验（`(|p−p0|−1/(2n))/sqrt(p0(1−p0)/n)`，1.96 界）定位是哪个数字异常。n<1000 不宜用首位 MAD 阈值（首位两位建议 ≥3,000；卡方每格期望 ≥5 常需 ≥100 条）。另可用首位两位与「求和检验」（排序累加再取首位）专抓凑整/截尾与虚增整数。
3. **定位是「筛查线索」，不是结论**：显著偏离只说明「值得去查」，不等于造假——可能来自数据导出错误、四舍五入、真实阈值效应（如审批上限 5000 附近堆积）。正确落地是「先确认适用前提 → 报 n、卡方、MAD、逐位 Z 四件 → 用峰值数字反查具体金额/行 → 在已知激励位置做窗口检验（限上/限下、重复金额、供应商分组）→ 交人工实质核查」。只看总 MAD 会漏掉局部造假（实测：首位 MAD 0.0089 判「可接受」，首位两位 Z 在 47 上尖峰），只看卡方会把正常大表判成异常。

## 验收口径

报四件：① 适用前提核对（数量级跨度/是否指派或受限/样本量 n）；② 三统计量（卡方 + MAD + 逐位 Z）与所用阈值档、原文引 n；③ 异常数字反查到的具体记录/区间；④ 是否做实质核验及结论边界（偏离≠造假）。缺 ① 或把筛查判成造假一律不通过。

## 来源

- 2026-12-26 检索：BLS st030020.pdf；Hill 1999 Cal Poly PDF；MetricGate Benford's Law 文档；PMC8720889；decodethefuture.org 复算报告；artwaste.land Conformity Is a Choice；补充：科技日报《一个有趣又实用的统计方法:Benford定律》<https://digitalpaper.stdaily.com/http_www.kjrb.com/kjwzb/html/2020-07/17/content_448822.htm>（样本不足/限额造成峰值的边界说明）。
