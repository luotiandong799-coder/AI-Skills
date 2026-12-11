import os, io, re
BASE = r"D:\腾讯AI\skills\engineering\vi-fact-verification"
SKILL = os.path.join(BASE, "SKILL.md")
REFDIR = os.path.join(BASE, "references")
def rd(p):
    with io.open(p,"r",encoding="utf-8",newline="") as f: return f.read()
def wr(p,s):
    with io.open(p,"w",encoding="utf-8",newline="") as f: f.write(s)
txt = rd(SKILL)

targets = [
    ("## r1220A · McDonald's ω", "r1220A_down_McDonaldω.md", "r1220A · McDonald's ω 内部一致性信度", "摘要：α 有τ等价隐含前提·载荷不等报ω；内容零丢失"),
    ("## r1222A · TRIPOD+AI", "r1222A_down_TRIPODAI.md", "r1222A · TRIPOD+AI 预测模型报告规范", "摘要：27条·D/E分类·报告规范≠偏倚工具；内容零丢失"),
]
for prefix, refname, title, summary in targets:
    start = txt.find(prefix)
    if start < 0:
        print("skip", prefix); continue
    end = txt.find("\n## ", start+5)
    if end < 0: end = len(txt)
    sec = txt[start:end]
    wr(os.path.join(REFDIR, refname), "# "+title+" 下沉全文（VI）\n\n> SKILL 下沉，正文零删减，留单行路由。\n\n"+sec+"\n")
    txt = txt[:start] + "## "+title+"（全文下沉 `references/"+refname+"`，"+summary+"）\n" + txt[end:]
    print("downed", prefix)

wr(SKILL, txt)
print("lines", txt.count("\n")+1)
