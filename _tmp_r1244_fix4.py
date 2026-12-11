import os, io, re
BASE = r"D:\腾讯AI\skills\engineering\vi-fact-verification"
SKILL = os.path.join(BASE, "SKILL.md")
REFDIR = os.path.join(BASE, "references")
def rd(p):
    with io.open(p,"r",encoding="utf-8",newline="") as f: return f.read()
def wr(p,s):
    with io.open(p,"w",encoding="utf-8",newline="") as f: f.write(s)
txt = rd(SKILL)
# 修路由指向已存在的原全文文件
txt = txt.replace("references/r1220A_down_McDonaldω.md", "references/r1220A_McDonald_omega信度.md")
txt = txt.replace("references/r1222A_down_TRIPODAI.md", "references/r1222A_TRIPODAI预测模型报告规范.md")
for f in ["r1220A_down_McDonaldω.md","r1222A_down_TRIPODAI.md"]:
    p=os.path.join(REFDIR,f)
    if os.path.exists(p): os.remove(p); print("rm",f)

# 再下沉 r881A NRI/IDI 与 r907A SDT 两节（全文已在 references）
fixes = [
    ("## r881A · NRI / IDI", "r881A_NRI与IDI净重分类改善.md", "r881A · NRI / IDI 净重分类改善", "摘要：AUC没动也可能预测变好·先问指标是否proper；内容零丢失"),
    ("## r907A · 信号检测论 d′", "r907A_信号检测论dprime与判据.md", "r907A · 信号检测论 d′ 与判据 c/β", "摘要：辨别力vs反应倾向·H/FA·成本定最优判据；内容零丢失"),
]
for prefix, refname, title, summary in fixes:
    # 注意有两个 r907A 节（一个已下沉路由、一个正文），取正文那个（含「命中率会被反应倾向污染」）
    positions = [m.start() for m in re.finditer(re.escape(prefix), txt)]
    if not positions: print("skip",prefix); continue
    start = positions[-1]  # 正文节在后面
    end = txt.find("\n## ", start+5)
    if end<0: end=len(txt)
    sec = txt[start:end]
    # 只在 section 比路由长时下沉
    if len(sec) < 200: print("already route", prefix); continue
    old = os.path.join(REFDIR, refname)
    if not os.path.exists(old):
        wr(old, "# "+title+" 全文（VI）\n\n"+sec+"\n")
    txt = txt[:start] + "## "+title+"（全文下沉 `references/"+refname+"`，"+summary+"）\n" + txt[end:]
    print("downed", prefix)
wr(SKILL, txt)
print("lines", txt.count("\n")+1)
