import os, io
BASE = r"D:\腾讯AI\WorkBuddy数据\module-memory"
D = "2026-12-11"
entries = {
"VI": [
 ("vi-fact-verification（r1244A）","Kendall τ 是直接的概率差效应量——（协同对数−不协同对数）/总对数=P(随机一对协同)−P(不协同)，自带效应量；同数据 τ 系统性小于 Spearman ρ（二者测的不是一回事，不可互换引用）；协同=sign(Xi−Xj)=sign(Yi−Yj)，反之为不协同，有相等为结。","r1244A；cttir.github.io《Kendall's Tau》+ formulaquest.net《Rank correlation》+ socscistatistics.com + StatsDirect + 玻尔百科，2026-12-11 五域 WebSearch 逐字；落 SKILL §r1244A →1.52.0"),
 ("vi-fact-verification（r1244A）","结（ties）决定用 τa/τb/τc 而非换方法：τa 分母全对 n₀=n(n−1)/2（结多被稀释）、τb 分母换成 √[(n₀−n₁)(n₀−n₂)]（只数可判方向的对，Likert 平局默认）、τc（Stuart 1953）矩形边际下可达 ±1（X 连续 0–100/Y 二值≥50 时 τc=1 而 τb=0.707）；结多时 |τb| 上限本身 <1 是数据分辨率天花板不是相关性不足。","同上五域逐字 + TrueSight 中文工程抉择；落 §r1244A 独点2"),
 ("vi-fact-verification（r1244A）","小样本/结多优先 τ（只要求至少有序+单调+对独立，不要求线性正态），但显著性算法跟着变：无结且 n 小走精确零分布、有结走结校正正态近似；Cohen 适配 0.10/0.30/0.50；18 人读片 τb=0.64/z=3.35/p<.001，5 项排序 ρ=0.80(p=.104) vs τb=0.60(exact p=.233) 均不足证一致；n 大 τ 的 O(n²) 劣于 Spearman O(n log n)，无理由别默认 τ。","cttir 18 人算例 + formulaquest 5 项算例 + TrueSight 复杂度逐字；落 §r1244A 独点3；判重全库0本体专节"),
],
"RI": [
 ("meta/ri-retrospective（r1244B）","决策日志把「怎么选」和「选得好不好」拆开：日志只记结果前已发生、不因结局改变的过程事实（看了哪几条信息/略过哪几条/多久定/问了谁/留了什么退路），结果留给事实说话；回看栏必留但只记预期与实际的差，不写「这次选对没有」；只记过程不看结果会把「我努力权衡过」当成「我判断得对」。","r1244B；费马测试中文一手 + Leaders Loop + AVT 白皮书，2026-12-11 四域 WebSearch 逐字；落 SKILL §r1244B →2.42.0"),
 ("meta/ri-retrospective（r1244B）","理由/置信度/备选必须在结果未知时落到纸上（时间戳早于结果），30/90/365 天回填——这是防 resulting（Annie Duke《Thinking in Bets》：用结果给决策打分）与 hindsight（事后改写「我早就知道」）的机械动作，不靠意志：大脑会把预决策逻辑重写成与实际一致。与 r717C 措辞门、r742C 两栏评分互补——那两条管模板措辞与评分分离，本条管时间戳。","AVT 白皮书 Ben-David QJE CFO 80%区间只覆盖约1/3 + LoomJournals pre-commitment 防 hindsight + Leaders Loop resulting 定义；落 §r1244B 独点2"),
 ("meta/ri-retrospective（r1244B）","置信度要可校准（说 70% 时对约 70%；Lichtenstein & Fischhoff 题越难自信越超正确率），复盘要等情绪退潮（刚做完写的多是辩护词，Nisbett & Wilson 1977 人对自身心理过程可读取的有限）；验收三件：置信度留了可回填数值 / 条目写入时间早于结果日期 / 回看在延迟之后，缺一即退化为单向乐观记录。","Leaders Loop calibration + 费马测试延迟复盘 + LoomJournals 30/90/365；落 §r1244B 独点3；判重 decision journal/resulting 全库0专节"),
],
"MI": [
 ("meta/mi-memory（r1244C）","语义饱和发生在「字形↔语义联结」这一层，不是字形也不是语义：Tian & Huber 2010 三实验把理解词义拆字形加工/联结/语义三段，用内隐任务定位饱和点⇒验收要承认三层可分离——字形还在（看得见）、语义还在（词义没丢）、断的是通路；笼统写成「语义神经元疲劳」或「视觉疲劳」会误导该查哪一层。","r1244C；科普中国田兴&Huber 2010 三实验 + 百度百科 + Wikiwand + 上游新闻，2026-12-11 五域 WebSearch 逐字；落 SKILL §r1244C →2.57.0"),
 ("meta/mi-memory（r1244C）","主观自报不可靠要用内隐任务定位：早期「看三分钟报告感受」会迎合实验目的，内隐法把目的藏在任务背后反应才真实；郑昭明 2011 内隐法测汉字发现左右合体字饱和指数高于独体字，袁杰用 Tian-Huber 范式证实中文同样在联结阶段⇒验收不问「你觉得陌生了吗」，用分类判断/语义决策的反应时或正确率变化作证据，并登记材料结构这一混淆变量。","科普中国内隐法段 + 百度百科郑昭明/袁杰逐字；落 §r1244C 独点2"),
 ("meta/mi-memory（r1244C）","语义饱和是神经适应导致的短暂可逆抑制（持续重复使神经元兴奋性下降、恒定信号被判冗余噪音以让位新异刺激），字形信号仍在初级视觉皮层只是联想通路暂时罢工⇒关键约束靠间隔重现而非连续刷屏（重复会降低语义可及性，非删数据），恢复靠转移注意而非更用力盯；命名史 1907 Washburn/1960 Lambert&Jakobovits/1962 Jakobovits/1994 郑昭明字形解体/1996 二濑完形崩溃多源并存不强行归一。","科普中国一神经适应段 + Wikiwand 命名史 + 上游新闻王珏 690ms 逐字；落 §r1244C 独点3；判重全库0专节"),
],
}
for mod, rows in entries.items():
    p = os.path.join(BASE, mod, "MEMORY.md")
    with io.open(p,"r",encoding="utf-8",newline="") as f: t=f.read()
    add = "".join("- ｜%s｜%s｜%s｜%s\n"%(D,src,concl,ev) for src,concl,ev in rows)
    if not t.endswith("\n"): t += "\n"
    t += add
    with io.open(p,"w",encoding="utf-8",newline="") as f: f.write(t)
    print(mod, "added", len(rows), "total lines", t.count("\n")+1)
