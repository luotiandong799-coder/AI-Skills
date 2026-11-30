# -*- coding: utf-8 -*-
import re, os

BASE = r"D:\腾讯AI\skills"

def rd(path):
    with open(path, encoding="utf-8") as f:
        return f.read()

def wr(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)

def sub_once(text, old, new, label):
    assert text.count(old) == 1, f"{label}: expect 1 occurrence, got {text.count(old)}"
    return text.replace(old, new, 1)

# ---------------- VI ----------------
p = os.path.join(BASE, "engineering", "vi-fact-verification", "SKILL.md")
t = rd(p)

# description 无损压缩（只删冗余标点/修饰，不删任何独立触发词）
pairs_vi = [
    ("。、变异测试（mutation testing·变异算子·存活/等价变异体·耦合效应）",
     "。变异测试（变异算子·存活/等价变异体·耦合效应）"),
    ("量具GR&R/MSA（EV重复性/AV再现性·GRR=√(EV²+AV²)·%GRR两口径10/30·ndc≥5·均值极差vs ANOVA·10×3×3盲测·第一类研究）",
     "量具GR&R/MSA（EV/AV·GRR=√(EV²+AV²)·%GRR10/30·ndc≥5·极差vs ANOVA·10×3×3盲测）"),
    ("marginal与conditional coverage", "marginal/conditional coverage"),
]
for o, n in pairs_vi:
    t = sub_once(t, o, n, "vi-desc")

NEW_VI = "·漏斗图/Egger检验（截距=小研究效应≠发表偏倚·k≥10·OR换Harbord/Peters·contour-enhanced）"
m = re.search(r"^(description:\s*)(.+)$", t, re.M)
assert m
t = sub_once(t, m.group(0), m.group(1) + m.group(2) + NEW_VI, "vi-add-desc")
dlen = len(re.search(r"^description:\s*(.+)$", t, re.M).group(1))
assert dlen <= 1024, f"VI desc too long: {dlen}"
t = sub_once(t, 'version: "1.27.0"', 'version: "1.28.0"', "vi-version")

# 下沉 §十二 自一致性幻觉检测全文到 references（腾行，内容零丢失）
start = t.index("## 十二、自一致性幻觉检测：")
end = t.index("## 十三、验证结论的「谱」依赖：")
old_sec = t[start:end]
ref_vi = os.path.join(BASE, "engineering", "vi-fact-verification", "references", "r760B_自一致性幻觉检测.md")
assert not os.path.exists(ref_vi), "r760B ref already exists"
wr(ref_vi, "# r760B · 自一致性幻觉检测（正文下沉自 SKILL.md §十二，2026-11-29 r831A 腾行；内容零删减）\n\n" + old_sec)
summary_vi = """## §十二 r760B · 自一致性幻觉检测（全文下沉 `references/r760B_自一致性幻觉检测.md`）

零资源黑盒场景用同源高温采样分歧度给单句幻觉打弱信号（SelfCheckGPT五变体/10–15样本平台期/WikiBio三类标注/传记类边界），只作排序预警不作真假终判；与来源分级/FEVER三态/蜕变测试分工。
"""
t = t[:start] + summary_vi + t[end:]

NEW_SEC_VI = """
## §r831A · 漏斗图不对称 / Egger 回归检验：截距显著是「小研究效应」，不是发表偏倚的判决书（VI · 2026-11-29 实拉，Cochrane Ch13 + BMJ 2011 d4002 两独立域一手，3 独点；全文见 `references/r831A_Egger漏斗图不对称.md`）

**独点1 不对称至少五类来源，检验把它们压成一个截距，不能反推是哪一类**：Cochrane Handbook v6.5 Ch13 §13.3.4.3 Table 13.3.b 逐字五来源=非报告偏倚/方法学缺陷致小研究效应虚高/真实异质性/人为（OR 与 SE 天然相关）/偶然；§13.3.4.5 逐字「funnel plot asymmetry should not be considered to be diagnostic for the presence of non-reporting bias」。判据：报「不对称⇒发表偏倚」是不可识别的因果归因，判违规；须报截距数值+五来源逐项排除+保留不确定性。BCG 反例：漏斗明显不对称根因追到纬度带来的真实异质性而非学术不端。

**独点2 Egger 三门槛**：① k<10 不得检验（2020 年 300 篇 SR 样本仅 28% 满足）；② SE 全相似不得检验；③ 连续 MD 可 Egger，OR/SMD 因 logOR 与 SE 数学关联须换 Harbord/Peters（τ²>0.1 仅 Rücker arcsine 合理），报截距/CI/方向不只报 p，与漏斗目视+contour 联读；检验阴性≠排除偏倚（低功效）。

**独点3 contour-enhanced 定位缺失区决定解释**：缺失落在非显著区⇒非报告偏倚可信；落在高显著/有利区⇒更可能是其他原因。静脉镁心梗案例——小研究提示获益、ISIS-4（58050 例）否定，Harbord/Peters p<0.001/0.002，随机效应因 I²=68% 让小研究主导而「看似有益」，真因是方法学缺陷或标准治疗变化（MAGIC 同样阴性）。与 TI 域 r813A **MR-Egger（诊断工具变量方向性多效）异命题，不互引**。

**来源与判非**：`https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-13`（WebFetch 200 全文逐字，五来源/≥10/SE 雷同/OR-SMD 不建议原始 Egger/固定 vs 随机）· `https://www.bmj.com/content/343/bmj.d4002`（Sterne 2011 BMJ 343:d4002 WebFetch 200 全文逐字，Box1/Box2/contour/τ²/静脉镁）。`funnel plot`/`漏斗图`/`发表偏倚` 全库 0 命中；Egger 15 命中全在 TI 域 MR-Egger 异命题。逐字全文与判非见 `references/r831A_Egger漏斗图不对称.md`。
"""
t = t.rstrip("\n") + "\n\n" + NEW_SEC_VI.lstrip("\n")
wr(p, t)
print("VI desc", dlen, "lines", t.count("\n") + 1)

# ---------------- RI ----------------
p = os.path.join(BASE, "meta", "ri-retrospective", "SKILL.md")
t = rd(p)
pairs_ri = [
    ("跨事故聚合（severity/taxonomy 分工·受控枚举·原文锚点）",
     "跨事故聚合（severity/taxonomy·受控枚举·原文锚点）"),
    (" HFACS人为因素分类（四层主动vs潜伏·组织/监督/前提/不安全行为·19类·归因停操作员=把症状当因）",
     "HFACS人为因素分类（四层主动vs潜伏·19类·归因停操作员=把症状当因）"),
    ("NAT/HRO（交互复杂×紧耦合·安全记录≠高可靠·降耦合）",
     "NAT/HRO（紧耦合×交互复杂·安全记录≠高可靠）"),
    ("premortem（假设已失败倒推死因·独立写轮流念·死因配指标·三不适用）",
     "premortem（假设已失败倒推死因·独立写轮流念·死因配指标）"),
]
for o, n in pairs_ri:
    t = sub_once(t, o, n, "ri-desc")

NEW_RI = "·5Whys（五是启发式·现场事实·所以倒读·対処≠対策·分支计数门1vs2+）"
m = re.search(r"^(description:\s*)(.+)$", t, re.M)
assert m
t = sub_once(t, m.group(0), m.group(1) + m.group(2) + NEW_RI, "ri-add-desc")
dlen = len(re.search(r"^description:\s*(.+)$", t, re.M).group(1))
assert dlen <= 1024, f"RI desc too long: {dlen}"
t = sub_once(t, 'version: "2.20.0"', 'version: "2.21.0"', "ri-version")

# 下沉 §r804A Tripod Beta
start = t.index("## r804A · Tripod Beta 事故树：")
end = t.index("## r806B · MORT（管理监督与风险树）：")
old_sec = t[start:end]
ref_ri = os.path.join(BASE, "meta", "ri-retrospective", "references", "r804A_TripodBeta事故树.md")
assert not os.path.exists(ref_ri), "r804A ref already exists"
wr(ref_ri, "# r804A · Tripod Beta 事故树（正文下沉自 SKILL.md，2026-11-29 r831B 腾行；内容零删减）\n\n" + old_sec)
summary_ri = """## r804A · Tripod Beta 事故树（全文下沉 `references/r804A_TripodBeta事故树.md`）

Trio 三要素（事件/对象/变更代理）AND 门串成树，从最后正常事件倒推；先查屏障存在/可用/有效/被正确使用再追人因（三层因果：直接→前提→潜在）；培训不是万能措施。与蝴蝶结/HFACS/CAST/FTA 分工。
"""
t = t[:start] + summary_ri + t[end:]

NEW_SEC_RI = """
## §r831B · 5 Whys 根因链：五是启发式不是规则，单链会塌缩多因事故（RI · 2026-11-29 实拉，Art of Lean + Framework List/Card 2017 两独立域一手，3 独点；全文见 `references/r831B_5Whys根因链.md`）

**独点1 「五」是启发式、每条 why 须现场事实、停下点须可行动可改变**：Art of Lean 逐字「The number five is a guideline, not a rule」（3 层到位就停、7 层才到位就问 7 次）；「Each answer must be based on **fact, not assumption** … This is the most violated rule」；每个 why 回 genba 直接观察/测量取证；停下双条件=处理它能阻止复发+在我的改变范围内。链尾落「人不仔细/意识不足」=链未完成，须追问「为什么系统允许它直达停机」。Graban 拆大野停机案例：五步中两步各合并两因，干净拆开是**七个 why**。

**独点2 「所以」倒读验证 + 対処(taisho)≠対策(taisaku)**：倒读检查「没有滤网⇒金属屑进泵⇒轴磨损⇒泵油不足⇒轴承抱死⇒保险丝断」，每步读不通即回现场补证。围堵（止血/恢复服务）与针对已验证根因的对策分两栏，只填围堵不得标 resolved——「the most common way a 'solved' problem comes back is declaring victory at the **taisho**」；接 §r751C 关闭≠修复、§7.6 三类终态。

**独点3 分支计数门：1 支直接单链，2+ 支先横向穷举再逐支下钻**：Card 2017 BMJ Qual Saf 批评（AHRQ PSNet 摘要）逐字「oversimplifies multi-causal failures」——两人同事故常在 Why#1 选不同起点、产出不相容根因。5 Whys 失败模式=Tunnel vision（picks one branch and ignores co-causes）。正确序列=鱼骨横向铺开（§r819B）→证据剪枝→对 top 1–3 支分别跑 5 Whys→每根因配 owner 与检查日期；安全关键需 AND/OR 门升级 FTA（§r779C），上线前改用 premortem（§r824B）。行动项须过「明天换个新员工照做也能止住复发」门。与 §5.2 一句提及、§5.3 Google SRE 无责五问（复盘议程异命题）分工。

**来源与判非**：`https://artoflean.com/reference/five-why/`（Art Smalley，Updated 2026-05-30，WebFetch 200 全文逐字）· `https://frameworklist.com/compare/five-whys-vs-fishbone`（2026-11-24 复核，WebFetch 200 全文逐字，Graban/Card 2017/BRANCH-COUNT GATE/CrowdStrike 291）· WebSearch 快照交叉 peakboard/stepsandstops/AHRQ PSNet。`5 Whys` 在 §5.2 为 2 行提及、prompt-library-40 为提示词模板、r819B 引石川图一句，均异命题不复用；豆包自留地 0 落地。逐字全文与判非见 `references/r831B_5Whys根因链.md`。
"""
t = t.rstrip("\n") + "\n\n" + NEW_SEC_RI.lstrip("\n")
wr(p, t)
print("RI desc", dlen, "lines", t.count("\n") + 1)

# ---------------- MI ----------------
p = os.path.join(BASE, "meta", "mi-memory", "SKILL.md")
t = rd(p)
pairs_mi = [
    ("加工层次LoP（Craik-Lockhart1972·持久性=深度函数·三级加工·Tulving1975双指标·维持复述不进LTM·TAP反转）",
     "加工层次LoP（Craik-Lockhart1972·持久性=深度函数·Tulving1975双指标·维持复述不进LTM·TAP反转）"),
    ("蔡加尼克Zeigarnik（2025元分析59项：优势不成立 recall0.99/dz0.15·Ovsiankina恢复67%·Rosenzweig反转·写计划闭合）",
     "蔡加尼克Zeigarnik（2025元分析59项·优势不成立·Ovsiankina恢复67%·Rosenzweig反转·写计划闭合）"),
    ("闪光灯flashbulb（Brown-Kulik1977·六类接收情境·鲜明≠准确·wrong-time-slice）",
     "闪光灯flashbulb（Brown-Kulik1977·鲜明≠准确·wrong-time-slice）"),
    ("TOT（语义到位语音断链·首字母音节高猜测·三理论无定论·专名62%）",
     "TOT（语义到位语音断链·首字母音节高猜测·专名62%）"),
]
for o, n in pairs_mi:
    t = sub_once(t, o, n, "mi-desc")

NEW_MI = "·间隔效应/遗忘曲线（24h丢50-70%·gap随保留期缩放·successive relearning）"
m = re.search(r"^(description:\s*)(.+)$", t, re.M)
assert m
t = sub_once(t, m.group(0), m.group(1) + m.group(2) + NEW_MI, "mi-add-desc")
dlen = len(re.search(r"^description:\s*(.+)$", t, re.M).group(1))
assert dlen <= 1024, f"MI desc too long: {dlen}"
t = sub_once(t, 'version: "2.18.0"', 'version: "2.19.0"', "mi-version")

NEW_SEC_MI = """
## §r831C · 间隔效应与遗忘曲线：间隔是干预的一部分，不是「多复习几遍」（MI · 2026-11-29 实拉，LearnCoachAssist + NeuroEdge Formula 交叉，3 独点；全文见 `references/r831C_间隔效应与遗忘曲线.md`）

**独点1 曲线先陡后平、每次成功检索压平它**：Ebbinghaus 曲线逐字「roughly 50 to 70% lost within 24 hours without review, and then flattens out; **each successful spaced retrieval flattens the curve**」；Cepeda 2006（254 研究/14000+ 人）spaced 47% vs massed 37% recall。判据：即时能读出来是熟悉感不是保持；第一次检索应在读后当场做（巩固编码），此后才进入间隔；总学习量相同下分布才有间隔效应，不得拿「多花时间」冒充。

**独点2 最优 gap 随保留期缩放，填鸭只在分钟级测试占优**：Pashler 2007 逐字 gap≈保留期的 10–20%（1 月测试→3–7 天首复，1 年→数周）；Cepeda 2008 交叉（一周 20–40%、一年 5–10%，口径差异按 rules/08 §二保留不确定性，只取缩放方向）。「cramming can genuinely beat spacing on a test given within minutes to hours … the advantage reverses at any meaningful delay of days or more」——验收点若只有分钟级，是测错时间尺度；「overlearning … adds almost nothing to long-term retention」，同样时间应挪到更晚的分散场次。

**独点3 三机制 + successive relearning 收口**：study-phase retrieval（每次间隔复现触发对上次的额外提取）/contextual variability（不同语境编码→多检索线索）/deficient-processing（立即重复被当冗余浅加工）；「the strongest schedule combines the two powerhouses: spaced repetition interleaved with retrieval, continued until reliable correct recall on multiple successive occasions = **successive relearning**」。testing effect 有天花板（易项别再测，near-miss 努力提取收益最大），多数条目需 **3–5 次成功分散检索**才自动，连续失败项要**重新编码**而非硬刷。与 §r747C（Dunlosky 评级/Cepeda 317 研究口径）、§r796F（动作维度：检索 vs 重读）、§r751A（单次取回改写）、豆包自留地 FSRS/Ebbinghaus 存储端衰减异命题分工，三处均引用不重述。

**来源与判非**：`https://learncoachassist.com/topics/active_recall_vs_rereading/textbook/spacing-forgetting-and-scheduling`（WebFetch 200 全文逐字，页面自陈 AI 编写未经专家审校，按二手教材登记并交叉）· `https://neuroedgeformula.com/?p=4494/`（WebSearch 快照逐字，Murre&Dros 2015 复现/Cepeda 2008 缩放）· structural-learning 快照旁证。`遗忘曲线`/`Ebbinghaus`/`间隔效应`/`Cepeda` 在 MI SKILL.md + module-memory/MI 0 专节；全库命中主要在豆包自留地 `wb-context-compressor` 的存储端算法（异命题，WB 0 落地）。逐字全文与判非见 `references/r831C_间隔效应与遗忘曲线.md`。
"""
t = t.rstrip("\n") + "\n\n" + NEW_SEC_MI.lstrip("\n")
wr(p, t)
print("MI desc", dlen, "lines", t.count("\n") + 1)

print("ALL OK")
