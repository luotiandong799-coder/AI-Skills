# r907A · 信号检测论 d′ 与判据 c/β（一手全文）｜2026-12-08

## 一手来源 A（第一独立域）
- URL: https://www.polyu.edu.hk/aae/AAEVirtualLab/modules/human-performance/signal-detection.html
- 香港理工大学 AAE Virtual Lab《Spotting the Signal》官方页面，2026-12-08 WebFetch 200 逐字实拉。
- 原文关键句：
  - "How well echoes stand out and how readily the operator says yes are two different things."
  - "Every criterion the operator could choose gives one pair of hit and false-alarm rates; for one d′ they all lie on one curve. Moving the criterion slides along it; better echoes (higher d′) lift the whole curve."
  - "Moving it right cuts false alarms but adds misses; moving it left does the opposite. No line removes both while the curves overlap."
  - "d′ measures how far apart the curves are, in units of their spread ... d′ = z(H) − z(F)."
  - "When real targets are rare, the many clutter returns produce many false alarms even at a small rate."
  - "If a miss is far worse than a false alarm, the best line moves left, accepting more false alarms. The best likelihood ratio is β = (1 − p)/p ÷ (cost of a miss / cost of a false alarm)."
  - 模型与局限："Equal-variance Gaussian signal detection theory: noise ~ N(0, 1), signal plus noise ~ N(d′, 1), one criterion."；"hit rate H = Φ(d′/2 − c); false-alarm rate F = Φ(−d′/2 − c)"；"c = −(z(H) + z(F))/2; β = e^(d′·c); area under the ROC curve = Φ(d′/√2)"；"alarms that are real = pH / (pH + (1 − p)F); expected cost = p(1 − H)·k + (1 − p)F; best β = ((1 − p)/p)/k, cbest = ln β / d′"；"In many real tasks the signal varies more, which tilts the ROC curve; d′ then depends on where it is measured. One fixed criterion: real operators drift."；"A teaching model: not a design method for any radar or screening system."

## 一手来源 B（第二独立域）
- URL: https://mooc1.chaoxing.com/mooc-ans/ztnodedetailcontroller/visitnodedetail?courseId=231263490&knowledgeId=697355211
- 超星慕课《实验心理学》10.1.2 信号检测理论的发展渊源以及在心理学研究中的运用，2026-12-08 WebFetch 200 逐字实拉。
- 原文关键句：
  - "正确地识别了信号，称为击中（H）／将信号当作噪音忽略，称为漏报（M）／正确地识别了噪音，正确拒斥（CR）／将噪音当作信号，虚惊（FA）"；"P(H)+P(M)=1；P(FA)+P(CR)=1"。
  - "受两方面因素影响。一是信号和噪音之间的分辨度，即两个概率分布之间的距离……二是接收者所设定的判断标准"。
  - "无论接收者都可能犯把噪音当作是信号的错误，即总有虚惊的可能"。
  - "分辨力d’可以通过击中概率的Z分数和虚惊概率的Z分数之差来计算"；"判断标准的衡量指标有2种：似然比值β和报告标准C"；"β的含义是判断标准在分别信号分布和噪音分布上截取的纵轴长度之比，即纵轴击中/纵轴虚惊"；"报告标准C的含义是判断标准在信号分布和噪音分布之间所处的位置，它越接近噪音分布，说明判断标准宽松，而越接近信号分布，说明标准严格"。
  - "Murdock（1970）指出似然比值β具有一定的局限性……这个检验指标在逻辑上有自验预言的嫌疑……报告标准C只要求被试对测试刺激的熟悉程度做出评价，因而这个指标能够更好地反应被试在识别新旧刺激的差异时的心理机制"。
  - "用信号检测实验得到的结果表明，在不同指导语的影响下测得的感觉阈限所以不同，不是由于被试的辨别力发生了变化，而是由于改变了判断标准造成的结果"。

## 三条独点（零虚构，均来自上述两域）
1. 四格计数是前置门：单报命中率把「判据宽松」与「辨别力高」混为一谈；d′ 与 c/β 正交，验收须双报。
2. 基础率与漏报/虚警成本一起决定最优判据，不是把阈值一味调严；pH/(pH+(1−p)F) 与期望成本给出可核算口径。
3. 边界：等方差高斯 + 单判据是教学模型；方差不等时 ROC 倾斜、d′ 随测量点变，判据漂移会污染跨时段对比；β 有逻辑自验预言嫌疑时优先报 c/CL。

## 判重与分工
- 全库精确扫描「信号检测理论/辨别力/击中率/虚警率/d prime」在 VI 正文无专节；r879A PR/AP（阈值随流行度变）、r884A 嵌套 CV、r905A PSM、r899A V&V 均不同命题。
- 豆包自留地 `wb-execute-discipline` / `wb-context-compressor` 本轮 0 落地。
