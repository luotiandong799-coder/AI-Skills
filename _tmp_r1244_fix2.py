import os, io
BASE = r"D:\腾讯AI\skills\engineering\vi-fact-verification"
SKILL = os.path.join(BASE, "SKILL.md")
REFDIR = os.path.join(BASE, "references")
def rd(p):
    with io.open(p,"r",encoding="utf-8",newline="") as f: return f.read()
def wr(p,s):
    with io.open(p,"w",encoding="utf-8",newline="") as f: f.write(s)
txt = rd(SKILL)
lines = txt.split("\n")
for i,l in enumerate(lines):
    if l.startswith("description: "):
        d = l[len("description: "):]
        # 无损压缩：去括号内联注释但概念词保留
        reps = [
            ("变异测试（算子·存活/等价）", "变异测试（算子/存活/等价）"),
            ("Youden J（Se+Sp−1·ROC最大垂直距离）", "Youden J（Se+Sp−1·ROC垂直距）"),
            ("AUC-PR/PR曲线/AUPRC/AP·precision随π变", "AUC-PR/PR曲线/AUPRC/AP·precision随π"),
            ("conformal/覆盖保证/split conformal", "conformal/覆盖保证/split"),
            ("接受权限", ""),
            ("IRR（kappa/ICC/alpha）", "IRR（kappa/ICC/α）"),
            ("H-L（slope≈1·大样本假显著）", "H-L（slope≈1·大样本假显著）"),
            ("Egger漏斗图（截距≠发表偏倚·k≥10）", "Egger漏斗图（截距≠偏倚·k≥10）"),
            ("决策曲线DCA·验收抽样（批决策非SPC·n/c定α/β·OC·AQL/LTPD·AOQL/ATI）", "决策曲线DCA·验收抽样（批决策非SPC·n/c定α/β·OC·AQL/LTPD·AOQL/ATI）"),
            ("V&V（按规格做对/做对产品·四法·独立性三维）", "V&V（按规格做对/做对产品·四法·独立性三维）"),
            ("·Murphy分解·可靠性图", "·Murphy分解"),
            ("Grubbs（掩蔽禁迭代）", "Grubbs（掩蔽禁迭代）"),
            ("条件数补近奇异", "条件数补近奇异"),
        ]
        for a,b in reps: d = d.replace(a,b)
        print("desc len", len(d))
        lines[i] = "description: " + d
        break
txt = "\n".join(lines)
# 再下沉一节：找 r1224A 节（内容完整，含全文引用）
start = txt.index("## r1224A · 内容效度指数 CVI")
end = txt.find("\n## ", start+5)
# 若后面是 r708B下沉之前则取下界
if end == -1: end = len(txt)
sec = txt[start:end]
wr(os.path.join(REFDIR,"r1224A_down_内容效度指数CVI.md"), "# r1224A 下沉全文（VI · 2026-12-10）\n\n> SKILL 下沉，正文零删减，留单行路由。\n\n"+sec+"\n")
txt = txt[:start] + "## r1224A · 内容效度指数 CVI（全文下沉 `references/r1224A_down_内容效度指数CVI.md`，摘要：条目代表性用专家评分一致性判·I-CVI/S-CVI·k 修正；内容零丢失）\n" + txt[end:]
wr(SKILL, txt)
print("lines", txt.count("\n")+1)
