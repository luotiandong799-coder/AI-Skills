import os, io

BASE = r"D:\腾讯AI\skills\engineering\vi-fact-verification"
SKILL = os.path.join(BASE, "SKILL.md")
REFDIR = os.path.join(BASE, "references")

def rd(p):
    with io.open(p, "r", encoding="utf-8", newline="") as f:
        return f.read()

def wr(p, s):
    with io.open(p, "w", encoding="utf-8", newline="") as f:
        f.write(s)

txt = rd(SKILL)

# --- 1. 下沉 r1234C + r1235C 两节全文到 references ---
start = txt.index("## r1234C-3 · 只读核验的授权粒度")
end = txt.index("## r1236A-3 · 事实核查三件套")
down = txt[start:end]

hdr = "# r1234C / r1235C 下沉全文（VI · 2026-12-11）\n\n> 从 SKILL.md 下沉以腾出行数，正文零删减；SKILL 内留单行路由。\n\n"
wr(os.path.join(REFDIR, "r1234C_r1235C_down_授权与就绪粒度.md"), hdr + down)

route = (
"## r1234C / r1235C · 授权粒度与就绪边界（全文下沉 `references/r1234C_r1235C_down_授权与就绪粒度.md`，摘要：仓库级授权不覆盖具名查询·网络来源授权不产生身份权·单次投影有上限；\"就绪\"只证准入与来源不证写权限/凭据/目的地/CI/评审/合并，缓存目标要标注；内容零丢失）\n\n"
)
txt = txt[:start] + route + txt[end:]

# --- 2. 追加 r1244A 新节 ---
newsec = """## r1244A · Kendall τ 等级一致性：先数协同/不协同对，再看结（ties）把分母改成什么（VI · 2026-12-11 实拉，≥2 独立域一手，3 独点；全文见 `references/r1244A_Kendall等级一致性.md`）

来源：cttir.github.io《Kendall's Tau》决策树教程 + formulaquest.net《Rank correlation: Spearman and Kendall》+ socscistatistics.com Kendall 计算器 + StatsDirect《Kendall's Rank Correlation》+ 玻尔科学百科 tau-b 词条 + TrueSight《Kendall Tau:秩相关背后的工程抉择》，2026-12-11 六域 WebSearch 逐字片段交叉（WebFetch 本地回退全程禁用，如实登记，改 WebSearch 多域一手快照）。

- **独点1 · τ 是概率差不是另一个 Pearson**：τ 的直接读法是「随机取一对，协同的概率减不协同的概率」，即 (C−D)/n₀（无结时）；这解释了两件事——同一份数据 τ 系统性小于 Spearman ρ（二者测的不是一回事，不可互换引用），以及 τ 自带效应量不需要另配一个。协同对=sign(Xi−Xj)=sign(Yi−Yj)，反之为不协同，有相等则为结。⇒ 验证报告若拿 ρ 和 τ 当同一相关互换比较，结论无效。
- **独点2 · 结（ties）决定用 τa/τb/τc，不决定要不要换方法**：τa 分母是全对 n₀=n(n−1)/2、把所有结当既非协同也非不协同，结多时被稀释；τb 分母换成 √[(n₀−n₁)(n₀−n₂)]（n₁/n₂ 分别为 X/Y 方向的结对数），只统计「能判方向的对」，是 Likert/等级平局数据的默认；τc（Stuart 1953）为不等列联表设计，矩形边际下可达 ±1（X 连续 0–100、Y 二值 ≥50 的例子中 τc=1 而 τb=0.707）。⇒ 验收写「用了哪个变体 + 为什么」，并注意结多时 τb 的 |τ| 上限本身 <1，是数据分辨率的天花板不是相关性不足。
- **独点3 · 小样本/结多优先 τ，但显著性算法要跟着变**：τ 对小样本与结更稳健、假设只要求至少有序 + 单调 + 对独立，不要求线性或正态； Cohen 适配阈值 0.10/0.30/0.50，示例 18 人读片信心(1–5)对病理分级(G1–G4) τb=0.64、z=3.35、p<.001；两名评委排 5 项 x=12345/y=21435 得 ρ=0.80(p=0.104) 而 τb=0.60(exact p=0.233)，均不足以证一致。⇒ 无结且 n 小走精确零分布，有结走结校正的正态近似；n 大 τ 的 O(n²) 计算劣于 Spearman 的 O(n log n)，无充分理由别默认 τ。判重：Kendall/τb/协同对/结校正 在本技能正文/refs/module-memory/co-learn 全库 0 本体专节（r798B IRR 与 r822A DeLong 的 jackknife 仅异命题词面）。

"""
txt = txt.rstrip("\n") + "\n\n" + newsec

wr(SKILL, txt)

# --- 3. 更新 description：追加精简触发词 + version bump ---
old_desc_frag = "信号检测论d′/判据c/β（辨别力vs倾向·H/FA·成本））"
new_desc_frag = "信号检测论d′/判据c/β（辨别力vs倾向·H/FA·成本）·Kendall τ等级一致性（协同/不协同对·τa/τb/τc结校正·概率差效应量·小样本优先））"
assert old_desc_frag in txt, "desc fragment not found"
txt = txt.replace(old_desc_frag, new_desc_frag, 1)

txt = txt.replace("version: 1.51.0", "version: 1.52.0", 1)
wr(SKILL, txt)
print("VI SKILL lines:", txt.count("\n")+1)
print("desc chars:", len([l for l in txt.split("\n") if l.startswith("description:")][0]))

# --- 4. 写新 reference 全文 ---
ref = """# r1244A · Kendall τ 等级一致性 全文（VI · 2026-12-11 实拉）

## 一手来源与逐字证据
- cttir.github.io《Kendall's Tau》(tutorials/decision-tree/associations/kendall-tau.html)：`Kendall's tau ... based on the difference between concordant and discordant pairs`；`preferred over Spearman's ρ in small samples (say n <20) and when many ties are present`；`tau-b corrects for ties and is recommended when the data contain repeated values`；`tau values are systematically smaller than Spearman's rho on the same data`；Cohen 阈值 `small 0.10, medium 0.30, large 0.50`；算例 `τb=0.64, z=3.35, p<.001`。
- formulaquest.net《Rank correlation: Spearman and Kendall》：`rs = Pearson(rank(x), rank(y))`；`τb = (C−D)/√((n0−n1)(n0−n2)), n0=n(n−1)/2`；`n1, n2 pairs tied in x and pairs tied in y (both 0 without ties)`；`Kendall's τ-b uses the exact null distribution when there are no ties and n is small, otherwise a tie-corrected normal approximation`；`τ is usually smaller in size than ρ for the same data; do not compare one with the other`；算例 `Two judges rank five entries x=1,2,3,4,5 y=2,1,4,3,5 · Spearman rs=0.80(p=0.104) · Kendall 10 pairs C=8 D=2 τb=0.60 exact p=0.233`；`Forgetting that a monotone association is still not causation`。
- socscistatistics.com《Kendall's Tau Correlation Calculator》：`Prefer Kendall's Tau when: Sample size is small / There are many tied ranks / Interpretation in terms of probability is preferred`；`Tau-a = (C-D)/[n(n-1)/2]`；`Tau-b = (C-D)/√[(n0-n1)(n0-n2)]`。
- StatsDirect《Kendall's Rank Correlation》：`Spearman's rank correlation is satisfactory for testing a null hypothesis of independence ... but it is difficult to interpret when the null hypothesis is rejected. Kendall's rank correlation improves upon this by reflecting the strength of the dependence`；`In the presence of ties τb is used ... When there are no ties τb = τ`；`gamma = (nc−nd)/(nc+nd)`（对结高度抵抗）；`Tests ... exact form when no tied data ... approximate form through normalised statistic`（n≤1000 精确，>1000 Edgeworth）。
- 玻尔科学百科 Kendall's tau-b：`分母变成了在第一个变量上没有平级的对数与在第二个变量上没有平级的对数的几何平均值`；`即使数据尽可能地一致，τb 系数也无法达到完美的 1 或 −1 ... τb 的最大值将小于 1`（结是数据分辨率天花板）。Tau-c：`对于非方形的列联表 ... X 连续 0–100、Y 二值 ≥50 时 τc=1 而 τb=0.707`。
- TrueSight《Kendall Tau:秩相关背后的工程抉择》：`τa=(C−D)/(n(n−1)/2)` 对平局敏感；`τb 修正不协和对数量`；`τc 对协和对和不协和对都修正，最保守`；复杂度 `Kendall O(n²) / Spearman O(n log n)`；`当所有数据都相等时 τ 的值为 0`。

> WebFetch 直取 cttir / wikipedia 均因 `CODEBUDDY_WEBFETCH_DISABLE_LOCAL_FALLBACK=1` 被拦，按规约如实登记；内容取自 WebSearch 六域逐字片段，未虚构。

## 三条落地判据
1. τ = P(协同)−P(不协同)，自带效应量；同数据 τ 系统性小于 ρ，二者不可互换引用。
2. 结决定变体：τa 全对分母（结多稀释）/ τb √[(n₀−n₁)(n₀−n₂)]（Likert 默认）/ τc 矩形边际可达 ±1；结多时 |τb| 上限 <1 是分辨率天花板。
3. 小样本/结多优先 τ；无结 n 小用精确零分布、有结用结校正正态近似；n 大 O(n²) 劣于 Spearman，无理由别默认 τ。

## 判重
Kendall/τb/协同对/结校正 在本技能正文、references、VI module-memory、co-learn 台账全库 0 本体专节；r822A DeLong 的 jackknife 方差、r798B IRR 的 kappa/ICC 均异命题词面。

触发词：Kendall tau、tau-b、tau-c、concordant、discordant、tied ranks、结校正、等级一致性、rank correlation。
"""
wr(os.path.join(REFDIR, "r1244A_Kendall等级一致性.md"), ref)
print("VI done")
