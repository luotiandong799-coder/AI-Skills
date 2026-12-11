import os, io
BASE = r"D:\腾讯AI\skills\engineering\vi-fact-verification"
SKILL = os.path.join(BASE, "SKILL.md")
REFDIR = os.path.join(BASE, "references")
def rd(p):
    with io.open(p,"r",encoding="utf-8",newline="") as f: return f.read()
def wr(p,s):
    with io.open(p,"w",encoding="utf-8",newline="") as f: f.write(s)
txt = rd(SKILL)

# 下沉 r1236A 节（最后一节）到 references
start = txt.index("## r1236A-3 · 事实核查三件套")
down = txt[start:].rstrip("\n")
wr(os.path.join(REFDIR,"r1236A_down_事实核查三件套.md"), "# r1236A 下沉全文（VI · 2026-12-11）\n\n> SKILL 下沉，正文零删减，留单行路由。\n\n"+down+"\n")
txt = txt[:start] + "## r1236A · 事实核查三件套（全文下沉 `references/r1236A_down_事实核查三件套.md`，摘要：每条结论直链一手源 + 页面标最后核验时间 + 传闻另建台账；内容零丢失）\n"

# desc 压缩：删掉冗余的括号重复，保留全部概念触发词但精简措辞
lines = txt.split("\n")
for i,l in enumerate(lines):
    if l.startswith("description: "):
        desc = l[len("description: "):]
        # 精简几处冗长表达（无损：概念词全保留，仅去重复的括号注释）
        desc = desc.replace("多重检验校正（FWER/FDR/Bonferroni/BH·family边界）", "多重检验校正（FWER/FDR/Bonferroni/BH·family）")
        desc = desc.replace("AUC-PR/PR曲线/AUPRC/AP·precision随π变·DeLong检验", "AUC-PR/PR曲线/AUPRC/AP·precision随π变·DeLong")
        desc = desc.replace("Bland-Altman（相关非一致·平均差·Δ）", "Bland-Altman（相关非一致·平均差·Δ）")
        desc = desc.replace("生存分析（KM·删失·log-rank·Cox HR·PH检验）·Brier分数（严格适当评分·Murphy分解·可靠性图）", "生存分析（KM·删失·log-rank·Cox HR·PH检验）·Brier（严格适当评分·Murphy分解·可靠性图）")
        desc = desc.replace("NRI/IDI（分类vs连续·非proper·净获益）", "NRI/IDI（分类vs连续·非proper·净获益）")
        # 若仍超，删最末几处详细注释
        if len(desc) > 1024:
            desc = desc.replace("·条件数补近奇异·交互项中心化", "·条件数补近奇异")
            desc = desc.replace("·2/3值·缺陷聚边界", "·2/3值")
            desc = desc.replace("·5降级域/3升级域·非定量系统·SoF表·按设计定起点", "·5降级/3升级域·SoF表·按设计定起点")
        lines[i] = "description: " + desc
        print("new desc len", len(desc))
        break
txt = "\n".join(lines)
wr(SKILL, txt)
print("lines", txt.count("\n")+1)
