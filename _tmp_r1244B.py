import os, io
BASE = r"D:\腾讯AI\skills\meta\ri-retrospective"
SKILL = os.path.join(BASE,"SKILL.md")
REFDIR = os.path.join(BASE,"references")
def rd(p):
    with io.open(p,"r",encoding="utf-8",newline="") as f: return f.read()
def wr(p,s):
    with io.open(p,"w",encoding="utf-8",newline="") as f: f.write(s)
txt = rd(SKILL)

newsec = """## r1244B · 决策日志：把「怎么选」和「选得好不好」拆开，判断在结果出来前写下（RI · 2026-12-11 实拉，≥4 独立域一手，3 独点）

来源：AVT Business School《The Decision Journal》白皮书（2026-06，PDF 一手）+ Leaders Loop《Decision journals & calibration: judge the choice, not the result》+ 费马测试《用决策日志观察自己怎么选，而不是给选择打分》+ LoomJournals《Printable Decision Journal》，2026-12-11 WebSearch 四域逐字片段交叉（WebFetch 本地回退禁用如实登记）。

- **独点1 · 日志记过程不记分数**：一次选择拆两半——「当时怎么权衡（看了哪几条信息、略过哪几条、多久定、问了谁、留了什么退路）」是结果前已发生、不因结局改变的可核对事实；「结果好不好」留给事实说话。⇒ 日志字段固定为情境/决策/备选与为何否决/预期结果/置信度/当时情绪，不写「这次选对没有」；只记过程不看结果会把「我努力权衡过」当成「我判断得对」，回看栏必须留但只记预期与实际的差在哪。
- **独点2 · 结果出来前写理由，是防结果偏差与后见之明的机械动作，不是靠意志**：Annie Duke 的 resulting（用结果给决策打分）与 hindsight（事后改写「我早就知道」）都无法靠回忆纠正——大脑会把预决策逻辑重写成与实际一致。⇒ 判断理由、置信度、备选必须在结果未知时落到纸上，30/90/365 天再回填结果；与 §八 r717C 措辞门、§十二 r742C 两栏评分互补——那两条管模板措辞与评分分离，本条管**时间戳**：理由条目的写入时间早于结果，才可被事后核对。
- **独点3 · 置信度要可校准，且复盘要等情绪退潮**：写 0–100% 置信度并定期回填结果，看的是「说 70% 时对约 70% 吗」（Lichtenstein & Fischhoff：题越难，自信越超出正确率；Tetlock 预测锦标赛/CEO 过度自信 Ben-David Graham Harvey QJE——80% 区间实际只覆盖约三分之一）；刚做完决定写「复盘」多是辩护词（Nisbett & Wilson 1977 人对自己心理过程能读取的有限），隔 30 天才分得清当时依据与后来结果。⇒ 验收看三件事：置信度是否留了可回填的数值、条目写入时间是否早于结果日期、回看是否在延迟之后；缺一即退化为单向乐观记录。判重：decision journal/决策日志/resulting/calibration 在 RI 正文/refs/module-memory/co-learn 全库 0 专节（r742C 结果偏差、r824B premortem 异命题——那条管事前验尸、本条管决策时留痕）。

"""
txt = txt.rstrip("\n") + "\n\n" + newsec

# desc 无损压缩换触发词
lines = txt.split("\n")
for i,l in enumerate(lines):
    if l.startswith("description: "):
        d = l[len("description: "):]
        # 无损精简若干冗长括号注释
        d = d.replace("经验复盘与持续改进（Reflection Intelligence）", "经验复盘与持续改进（Reflection Intelligence）")
        d = d.replace("提供Kolb体验学习循环CE/RO/AC/AE、产出复盘报告", "提供Kolb循环CE/RO/AC/AE、复盘报告")
        d = d.replace("·标签体系·跨事故聚合（severity/taxonomy·原文锚点）", "·标签体系·跨事故聚合（severity/taxonomy·锚点）")
        add = "·决策日志（过程vs结果·结果前写理由防结果偏差/后见·置信度校准·30/90/365回填）"
        d = d.rstrip()
        if d.endswith("）"): d = d + add
        else: d = d + add
        print("desc len", len(d))
        if len(d) > 1024:
            d = d.replace("（过程vs结果·结果前写理由防结果偏差/后见·置信度校准·30/90/365回填）", "（过程vs结果·事前写理由·置信度校准·延迟回填）")
            print("desc len after trim", len(d))
        lines[i] = "description: " + d
        break
txt = "\n".join(lines)
txt = txt.replace("version: 2.41.0","version: 2.42.0",1)
wr(SKILL,txt)
print("lines", txt.count("\n")+1)

ref = """# r1244B · 决策日志 全文（RI · 2026-12-11 实拉）

## 一手来源与逐字证据
- AVT Business School《The Decision Journal》白皮书（JUNE 2026，PDF 一手）：`record four things: what you decided, why you decided it, what you expected to happen, and how confident you were. You review your entries quarterly.`；`the single most effective way to improve judgment is to keep score. Without a written record, our memories rewrite the past to flatter us.`；Ben-David, Graham, Harvey (QJE) 40 季度 2001–2011 追踪 CFO 对 S&P500 的 80% 置信区间 `only about a third of the time` 命中；`when people assign 90% confidence to a prediction, they are right roughly 50–70% of the time`；`people who are told the outcome of an event believe they would have predicted it, even when they didn't ... hindsight bias`。
- Leaders Loop《Decision journals & calibration》：`A decision journal is a short note written before you know the outcome: what you decided, what you expected, how confident you were, and why.`；`resulting (grading a decision by its result) and hindsight bias`；Annie Duke《Thinking in Bets》(2018) 把决策质量等同结果质量称 resulting；`good decisions do not always produce bad outcomes ... luck sits between the choice and the result`；Shane Parrish/Farnam Street 模板含 situation/decision/range of outcomes/confidence/身体与心理状态；`You are well calibrated if, across all the times you said you were 70% sure, the thing happened about 70% of the time.`；Lichtenstein & Fischhoff：题越难自信越超正确率；Hubbard 90% 区间训练。
- 费马测试（中文一手）：`先把「怎么选」和「选得好不好」拆开 ... 日志只负责前半，后半要等事实说话`；日志字段取舍方式/决策速度/风险姿态/求助习惯；`不要写「这次选对没有」`；`当晚写下的总结，多半只是情绪的延续 ... 隔上三个月 ... 当时写下的预期，和后来发生的事，两者之间的差，才是值得看的东西`；`Nisbett & Wilson, 1977`。
- LoomJournals《Printable Decision Journal》：`Write down your reasoning BEFORE you know the outcome. This pre-commitment prevents hindsight bias`；`Rate your confidence level (0–100%) ... Tracking calibration over time reveals whether you are overconfident, underconfident, or well-calibrated`；`Revisit decisions after 30, 90, and 365 days`；Jeff Bezos one-way/two-way door 与 reversibility/stakes 1–10 分开评；`The most common mistake ... Never going back to fill in the outcome`。

> WebFetch 直取被 `CODEBUDDY_WEBFETCH_DISABLE_LOCAL_FALLBACK=1` 拦截，按规约登记；内容取自 WebSearch 四域逐字片段，未虚构。

## 三条落地判据
1. 日志记过程（信息/备选/速度/求助/退路）不记分数；回看栏只记预期与实际的差。
2. 理由/置信度/备选必须在结果未知时写入（时间戳早于结果），30/90/365 天回填——机械防 resulting + hindsight。
3. 置信度要可校准（说 70% 对约 70%）；延迟复盘（刚做完多辩护词）；三验收：数值可回填 / 写入早于结果 / 回看在延迟后。

## 判重
decision journal/决策日志/resulting/calibration 全库 0 专节；r742C 结果偏差（模板两栏评分）、r824B premortem（事前验尸）异命题。

触发词：decision journal、决策日志、resulting、calibration、置信度校准、预决策留痕。
"""
wr(os.path.join(REFDIR,"r1244B_决策日志.md"), ref)
print("RI done")
