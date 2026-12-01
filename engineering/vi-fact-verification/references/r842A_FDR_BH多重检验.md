# r842A VI · FDR_BH多重检验

> 学习轮 r842A（遍1）· 2026-12-01 · 一手实拉存档

## r842A · FDR / BH 校正：控"发现里多少是假的"，不是"有没有假阳性"

**独点1** FDR=E[V/R]（错误拒绝数/总拒绝数期望，0/0 定义为 0），与 FWER（至少一个假阳性概率）之别：FWER 管"有没有"，FDR 管"发现里有多少是假的"；全部原假设为真时 FDR=FWER，真零假设少于总数时控 FWER 必然控 FDR、反之不然——FDR 功效更高、保守度低。

**独点2** BH 程序(Benjamini-Hochberg 1995)：m 个 p 值升序 p(1)≤…≤p(m)，从大到小找最大 k 使 p(k)≤(α·k)/m，拒绝前 k 个；动态阈值随排名递增（排名越靠后及格线越宽）。BY(Benjamini-Yekutieli)加校正因子 c(m)=Σ1/i≈ln m+0.5772，阈值 p(k)≤α·k/(m·c(m))，适用任意相关但更保守。

**独点3** 算例 m=6、α=.05：BH 拒绝 p=.010/.015/.005/.014（阈值 .0417/.0333），Bonferroni(.05/6=.00833)只拒绝一个——功效差一个量级。边界：FDR 只保证"平均 FDP≤α"，单次 FDP 可能 100%（complete null 时 FDP 只能 0 或 100%）；正向依赖下 BH 保守；统计显著≠实质重要。

**来源与判非**：ScienceDirect《Benjamini-Hochberg Method》+ ScienceDirect《False Discovery Rate》（SPM 教材 FDP/FDR 定义与阈值表）+ 百度百科 FDR（BH/BY 公式）（WebSearch 2026-12-01 全文逐字）。与 §r786A E-value（未测混杂敏感性）分工：本条管多重比较。豆包自留地 WB 0 落地。
