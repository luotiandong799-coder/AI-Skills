# -*- coding: utf-8 -*-
import re, os, io

ROOT = r"D:\腾讯AI\skills"
MM = r"D:\腾讯AI\WorkBuddy数据\module-memory"
AUDIT = r"D:\腾讯AI\每日学习日志\WorkBuddy_审计\2026-12-12"

def rd(p):
    with io.open(p, encoding="utf-8") as f:
        return f.read()

def wr(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with io.open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)

def bump(path, old, new):
    t = rd(path)
    assert "version: " + old in t, (path, "version anchor missing")
    return t.replace("version: " + old, "version: " + new, 1)

# ---------- A: VI (1.58.0 -> 1.59.0) ----------
vi = os.path.join(ROOT, "engineering\\vi-fact-verification\\SKILL.md")
t = bump(vi, "1.58.0", "1.59.0")

# sink r901A body (4 lines) into one routing line, full text already in references
start = t.index("## r901A · 多重共线性与 VIF")
end = t.index("## r903A · 边界值分析", start)
sink = ("## r901A · 多重共线性与 VIF（全文下沉 `references/r901A_VIF多重共线性.md`，"
        "摘要：阈值是经验法则随推断/预测目标变·VIF 只膨胀系数方差不毁预测·"
        "只测线性依赖需条件数补近奇异且结构性共线性先中心化；内容零丢失）\n\n")
t = t[:start] + sink + t[end:]

vi_sec = """
## §r1275A · Breusch-Pagan / White 异方差检验：LM=nR² 同架构、差异只在辅助回归变量集（VI · 2026-12-12 实拉，≥5 独立域一手，3 独点；全文见 `references/r1275A_BP与White异方差检验.md`）

- **独点1 · BP 与 White 共享 LM 架构，只在辅助回归右侧变量集不同 → BP 不拒绝不等于无异方差**：两者都把 OLS 残差平方 ê² 对一组变量做辅助回归、统计量 LM=n·R²ₐᵤₓ~χ²(k)；BP 只用原始解释变量 x₁..xₖ（测"方差是 x 的线性函数"），White 追加 xⱼ² 与 xⱼ·xₗ 交叉积（BC 讲义 3 变量例 9 个 regressors、χ²(9)）捕捉 U 形与交互。→ 判据：残差图仍可疑但 BP 没拒，上 White 而非宣布同方差；检测链=残差图→BP→White→Goldfeld-Quandt（按分组方差跳变）。
- **独点2 · 原始 BP(1979) vs Koenker(1981) 学生化，默认应报学生化**：原始版用 ê²/σ̂²、假设正态误差，厚尾时即便无异方差也会误拒；Koenker 直接对 ê² 做辅助回归取 nR²、不依赖正态、改进 heavy-tail 下 Type I 控制——R `lmtest::bptest()`、statsmodels `het_breuschpagan(robust=True)` 均为默认。→ 判据：报 BP 必写版本，厚尾/非正态用学生化；小样本优先 F 版本（F(k,n−k−1)，比 LM 保守可靠）。
- **独点3 · 异方差不偏系数但毁推断，未拒绝≠证明同方差**：系数仍无偏一致、R² 不变，但标准误失真使 t/F/LM 失效、OLS 不再 BLUE；修正顺序=稳健(HC 三明治)SE 默认→能建模方差才 WLS→右偏反应变量做 log→补遗漏非线性项重设模型。→ 判据：p≥0.05 只能写"该检验未检出"，须与残差图并列；判重全库 Breusch-Pagan/White 检验 0 专节（"异方差"仅 Bland-Altman 比例偏倚词面），与 r901A VIF（共线性）异命题。
"""
t = t.rstrip("\n") + "\n" + vi_sec
wr(vi, t)

# ---------- B: RI (2.44.0 -> 2.45.0) ----------
ri = os.path.join(ROOT, "meta\\ri-retrospective\\SKILL.md")
t = bump(ri, "2.44.0", "2.45.0")
ri_sec = """
## §r1275B · GRAI 复盘法：四步闭环 + 目标质量门 + 洞察提炼密度门（RI · 2026-12-12 实拉，≥4 独立域一手，3 独点；全文见 `references/r1275B_GRAI复盘法.md`）

- **独点1 · GRAI = Goal(回顾)/Result(结果)/Analysis(分析)/Insight(总结) 四步闭环，与 AAR 分工**：GRAI 比 r767C AAR 四问多两道显式门——G 步要求目标符合 SMART（目标不合理则结论无说服力），I 步要求提炼可复用规律而非只列行动项；AAR 是当场轻量四问、GRAI 是项目/活动级结构化沉淀。→ 判据：目标说不清先补目标再复盘，别对着错目标归因。
- **独点2 · R 步结果对比分四类，"过程中新增目标"须单列**：结果超出/基本一致/未达成/活动中新增目标（意外情况）；结果用数据量化差距（如"完成率 80%、延期 3 天"）而非好坏形容词；A 步可用树状图（核心问题→主因→要素层层递进）或人/流程/资源/外部四维度拆解，目的是发现问题非追责。→ 判据：把新增目标硬塞进原目标分母＝制造假差距。
- **独点3 · Insight 不是越多越好，须列优先级并闭环到责任人/时间/验证标准**：一次复盘真正有价值的经验 2–3 条即可，改进计划过细过多会失焦；须形成文字持续积累，落地跟踪明确 owner/执行时间/验证标准。→ 判据：与 r751C「关闭≠修复」衔接——I 步提炼的规律要能落成可验证字段；判重全库 GRAI/KT 复盘 0 专节（命中均 ORID/A3 异命题）。
"""
t = t.rstrip("\n") + "\n" + ri_sec
wr(ri, t)

# ---------- C: MI (2.71.0 -> 2.72.0) ----------
mi = os.path.join(ROOT, "meta\\mi-memory\\SKILL.md")
t = bump(mi, "2.71.0", "2.72.0")
mi_sec = """
## r1275C-1 · 编码特异性原则：线索效力来自编码—提取重叠，不是语义强度（MI · 2026-12-12 实拉，≥5 独立域一手；全文见 `references/r1275C_编码特异性原则.md`）

- **★ground-COLD 反转 hot：可回忆词也会再认失败**：Tulving & Thomson 1973（Psychological Review 80(5):352-373, doi:10.1037/h0020071）以弱线索 ground-COLD 编码，测验时同一弱线索比学习时不存在的强联想词 hot 回忆更好——尽管自由联想中 hot 更常引出 cold；被试对自己仍能被原线索唤回的词，反认不出是刚学过的。→ 判据：线索有效性=与痕迹编码信息的重叠量，不是联想强度；agent 记忆检索优先复用当初写入时的上下文/键，别只按当下最"相关"的词。
- **★与加工水平/工作记忆/情境口诀三近邻分工**：LoP（Craik&Lockhart 1972）问"痕迹编得多深"、编码特异性问"同一条已写下的痕迹换线索为何接通/接不通"，拆的是"词在语义系统里任何强联想都该钓上来"的自动通道；它也不是 Baddeley 多成分、不是课堂情境口诀。→ 判据：先分清"没存"（存储失败）与"存了取不出"（线索失配），舌尖/线索依赖遗忘属后者。
- **★线索负载×任务难度调停效应，绑定向才有线效力**：国家学术搜索多维来源记忆四实验——低线索负载(1:1)有明显环境线索效应，负载(1:2/1:3)越大效应趋于无；控制任务难度后两种负载都出现效应⇒难度才是首要因素；线索与目标性质须匹配（背景颜色→形状来源有力、→位置来源无效，字体朝向→位置有力）。→ 判据：加线索前先估检索难度与绑定关系，线索泛滥等于无线索；与 r893C 冯雷斯托夫（独特性是关系属性）、r1248C TNT（抑制性遗忘）分工。
"""
t = t.rstrip("\n") + "\n" + mi_sec
wr(mi, t)

# ---------- references full text ----------
refs = {
"engineering\\vi-fact-verification\\references\\r1275A_BP与White异方差检验.md": """# r1275A · Breusch-Pagan / White 异方差检验（VI · 2026-12-12 实拉）

## 来源（≥5 独立域一手，2026-12-12）
- Boston College 经济系 EC228 Chapter 8: Heteroskedasticity（fmwww.bc.edu/ec-c/F2003/228/EC228.f2002.nn08.pdf 与 f2012 版）：辅助回归 e_i²=d₀+d₁x₁+…+d_kx_k+v；`LM = n×R²`，H0 下 ~χ²_k；BP 可由 ANOVA F 或 LM 做；`bpagan`/`whitetst`（Baum/Cox/Wiggins STB v10 2000）；White = BP 加平方与交叉积（3 变量例 mpg²/weight²/length²/mpg×weight/mpg×length/weight×length 共 9 regressors，χ²(9)）；拒绝后用 robust SE；WLS 当 Var(u|x)=σ²h(x) 已知；robust 标准误 = White/Huber-White 三明治。
- 布里斯托大学 heteroTests vignette（stats.bris.ac.uk/R/web/packages/heteroTests/vignettes/statistical_theory_and_implementation.html）：LM=½σ̂⁻²êᵀX(XᵀX)⁻¹Xᵀê 等价 ê² 对 X 回归的 nR²；Koenker(1981) 学生化用 ê² 样本方差替代 normality-only 的 2σ̂⁴，同 χ²_k 参照但 heavy-tail 下 Type I 更稳；Park: log(ê²)=α+βlog x（t 比）；Harvey: ESS/(π²/2)~χ²_q。
- MetricGate 中文《如何解讀 Breusch-Pagan 檢定輸出結果》/《BP vs White 比較》/《什麼是異質變異性》：BP=nR²aux~χ²(k)；原始版(1979)除 σ̂²、假设正态、厚尾误拒；学生化(Koenker 1981)不除、多数软件默认（R bptest）；p<0.05 拒 H0、p≥0.05 只是未检出，须配残差对配适值图；修正顺序 稳健SE→WLS→变换反应变量→重设模型。
- GitCode《Statsmodels 回归诊断与设定检验实战指南》：het_breuschpagan 定义 diagnostic.py L1153，robust=True 默认 Koenker 学生化取 nobs*rsquared、robust=False 原始取 ess/2；返回 (lm, lm_pvalue, fvalue, f_pvalue)，F 版本中小样本更保守可靠；het_white L1233 用 np.triu_indices 生成 xi·xj，interaction_terms 默认 True；_check_het_test 要求 exog_het 至少两列含常数。
- EconometricsTutor《Breusch-Pagan Test Step by Step》：检测先残差散点图（wedge）再正式检验；三理由=报告清晰/效率判定(BLUE 则无需 WLS)/方差函数本身是研究对象的实质兴趣；四法定位 残差图→BP（默认）→White（BP 未拒仍可疑）→Goldfeld-Quandt（分组方差跳变）。
- 中文实证论文（pdf.hanspub.org/ass20170800000_56050135.pdf）：异方差下 OLS 仍无偏一致、R² 与调整 R² 不变，但 t/F/LM 失效；F=(R²/k)/[(1−R²)/(n−k−1)]~F(k,n−k−1)。

## 独点
1. BP/White 同 LM=nR² 架构、差异只在辅助回归右侧变量集；BP 不拒≠同方差，残差图可疑时上 White。
2. 原始 BP(1979) vs Koenker(1981) 学生化：厚尾误拒 vs 不依赖正态；默认报学生化，小样本优先 F 版。
3. 异方差不偏系数但毁推断、未拒≠证明；修正链稳健SE→WLS→log→重设模型。
""",
"meta\\ri-retrospective\\references\\r1275B_GRAI复盘法.md": """# r1275B · GRAI 复盘法（RI · 2026-12-12 实拉）

## 来源（≥4 独立域一手，2026-12-12）
- 人民日报客户端·人民号《如何提升工作效能——从复盘开始》（peopleapp.com/rmharticle/30017033627）：引陈中《复盘》三种学习途径、向自己学占 70%；GRAI 四步 Goal 目标回顾/Result 结果陈述/Analysis 过程分析/Insight 归类总结；"目标本身要是不合理，复盘得出的结论也很难有说服力"；"规律并不是总结得越多越好，真正有价值的经验如果有两三个就很不错了"。
- MBA 智库百科《GRAI复盘法》（wiki.mbalib.com/wiki/GRAI复盘）：四步逐一拆解；评估效果四类（超出/基本一致/未达成/过程中新增目标属意外情况）；分析原因常见五角度（流程/运营/规则/图文呈现/流量）；"评估效果是为了更好地发现问题……并非追究责任"；总结经验确定改进计划、什么继续沿用/去掉，"改进计划不宜罗列过多、过细，需要列出优先级"，最终形成文字持续积累。
- 赛轮集团学发专栏《GRAI复盘法 & 鱼骨图因果分析法》（微信公众号 mp.weixin.qq.com/s/6f1fa26…）：G 目标符合 SMART、R 量化差距"目标完成率80%，延期3天"、A 从人/流程/资源/外部四维度拆、I 提炼可复用方法+责任人/执行时间/验证标准+落地跟踪；原理="行动后回顾"+"经验学习循环"。
- 乐业上海《职场小技巧：GRAI复盘法》（微信公众号 mp.weixin.qq.com/s?__biz=MzI5MTE0ODg0OA==）：结果好坏/满意度都用数据表达；原因用树状图层层递进（核心问题→主要原因→要素/次要原因）保持逻辑且不遗漏；规律两三条即可。

## 独点
1. GRAI 四步闭环，比 AAR 多目标质量门（SMART）与洞察密度门（规律而非只列行动项）。
2. R 步四类结果含"过程中新增目标"须单列，差距用数据量化；A 步树状图或四维度拆解、非追责。
3. Insight 少而精（2–3 条）+ 优先级 + owner/时间/验证标准闭环，与 r751C 关闭≠修复衔接。
""",
"meta\\mi-memory\\references\\r1275C_编码特异性原则.md": """# r1275C · 编码特异性原则（MI · 2026-12-12 实拉）

## 来源（≥5 独立域一手，2026-12-12）
- Tulving & Thomson 1973, "Encoding Specificity and Retrieval Processes in Episodic Memory", Psychological Review 80(5):352-373, doi:10.1037/h0020071（耶鲁/莫纳什）：弱线索与目标（ground-COLD）编码后，同一弱线索比学习时不存在的强自由联想线索（hot）回忆更好；可回忆词的再认失败；线索有效性取决于与编码进痕迹的信息重叠；非 Craik&Lockhart 1972 加工水平、非 Craik&Tulving 1975、非 Baddeley&Hitch 1974、非 Miller 1956。中文逐字页 episteme-self.vercel.app/psychology/experiments/tulving-thomson-1973。
- 恩特学术《编码特异性范式》（enterscholar.com）：PsychoPy 三阶段复现——学习弱线索-目标→强线索自由联想生成→线索回忆（相同弱 vs 强缺席）；对未回忆项目做再认测再认失败效应；"编码时在场的弱线索比更强但缺席的线索更能促进提取"。
- 科普中国《背过了≠能想起来？聊聊记忆的"存"和"取"》（kepuchina.cn/article/articleinfo?ar_id=754904）：编码/存储/提取三步；图尔文&汤姆森 1973 编码特异性原则"怎么学的就怎么想"；舌尖现象=提取失败非存储失败；主动回忆优于重读。
- 百度百科《编码特异性原则》/《线索依赖性遗忘》：2014《心理学名词》第二版界定；线索与编码方式匹配才有效提取；解释线索依赖遗忘与心境依存；巴德利内外语境、鲍尔心境一致。
- 国家学术搜索《多维来源记忆中来源信息提取的环境线索效应研究》（napstic.cn degree/0620081102875349）：三线索负载(1:1/1:2/1:3)×三有效性(一致/不一致/无关)四实验——低负载有明显环境线索效应、负载越大趋于无；线索与目标性质匹配才有效（颜色→形状有力、颜色→位置无效、字体朝向→位置有力）；控制难度后两负载都有效应⇒任务难度为首要因素。
- 科普中国《一首歌，为什么能把人拉回过去？》（ar_id=754677）：音乐作提取线索、与自传体记忆绑定；同一首歌唤不同往事因编码情境不同。

## 独点
1. ground-COLD 反转 hot：线索效力=编码—提取重叠而非语义强度；可回忆词也再认失败。
2. 与 LoP/工作记忆/情境口诀分工；先分"没存"与"存了取不出"（舌尖/线索依赖遗忘属后者）。
3. 线索负载×任务难度调停、须与目标绑定且性质匹配；线索泛滥等于无线索。
"""
}
for p, c in refs.items():
    wr(os.path.join(ROOT, p), c)

print("LANDED_OK: 3 skills bumped + 3 refs written; VI r901A sunk")
