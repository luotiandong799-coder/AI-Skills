# -*- coding: utf-8 -*-
import io, os
ROOT = r"D:\腾讯AI\skills"
DATE = "2026-12-12"

LAND_TABLE = """| 轮 | 文件 | 版本 | 独有点 |
|---|---|---|---|
| r1275A | engineering/vi-fact-verification | 1.58.0→1.59.0 | BP/White 同 LM=nR² 架构只在辅助回归变量集不同；原始 BP vs Koenker 学生化（厚尾误拒）；不偏系数但毁推断、未拒≠证明 + 修正链 |
| r1275B | meta/ri-retrospective | 2.44.0→2.45.0 | GRAI 四步闭环含目标质量门(SMART)+洞察密度门；R 四类结果含「新增目标单列」；Insight 2–3 条+优先级+owner/时间/验证标准 |
| r1275C | meta/mi-memory | 2.71.0→2.72.0 | ground-COLD 反转 hot（线索效力=重叠非强度、可回忆词再认失败）；与 LoP/工作记忆/情境口诀分工；线索负载×任务难度调停+绑定向匹配 |
"""

COMMON = """# r1275 · 13 模块实拉第 153 批（A=VI / B=RI / C=MI · 2026-12-12 22:00 触发）

> 轮号依据：co-learn 最新 WB r1273 / 豆包专项 r1274A/B，取全局最大续 r1275。Qoder 已于 2026-11-23 卸载，co-learn/qoder 席位移除，本批仅两写（WB/豆包）。

## 本批主题与判重
- A=VI：Breusch-Pagan / White 异方差检验（全库 0 专节；「异方差」仅 Bland-Altman 比例偏倚词面，与 r901A VIF 共线性异命题）。
- B=RI：GRAI 复盘法（全库 0 专节；命中均 ORID/A3/Kolb 异命题）。
- C=MI：编码特异性原则 Tulving & Thomson 1973（description 已有词面、正文 0 专节 0 refs → 按去重四态「加厚现有」补全专节；与 r893C von Restorff / r1248C TNT 分工）。

## WB 已落地清单
""" + LAND_TABLE + """
## 模块记忆体系已生效（两方同守）
经验按模块分存 `D:\\腾讯AI\\WorkBuddy数据\\module-memory\\<模块码>\\MEMORY.md`，总入口 `00_总索引.md`。本批 VI/RI/MI 各 3 条共 9 条已入 D 盘实体（全角 ｜ 格式 9/9），C 盘仅 junction 镜像无实体新增，用户级 MEMORY.md 纯指针化未写。豆包侧对应经验也按此路由写入所属模块文件，勿写用户级 MEMORY.md。

## 来源（每轮 ≥3 独立域一手，2026-12-12 实拉）
- A：Boston College EC228 Ch.8 Heteroskedasticity PDF（BP 辅助回归 / LM=nR² / White 平方+交叉积 9 regressors χ²(9) / WLS）+ 布里斯托大学 heteroTests vignette（Koenker 学生化 / Park / Harvey） + MetricGate 中文三页（原始 vs 学生化 / 修正链）+ GitCode statsmodels het_breuschpagan robust 默认 + EconometricsTutor 四法定位 + Hans 出版社中文实证（OLS 无偏但 t/F/LM 失效）。
- B：人民日报客户端人民号《从复盘开始》（陈中 70% 向自己学 / 目标不合理结论无说服力 / 规律两三条）+ MBA 智库百科 GRAI（结果四类含新增目标 / 五角度 / 优先级）+ 赛轮集团学发专栏（SMART / 量化差距 / 人流程资源外部四维 / owner 时间验证）+ 乐业上海 GRAI（树状图层层递进）。
- C：Tulving & Thomson 1973 Psych Review 80(5):352-373 doi:10.1037/h0020071 + episteme-self 中文逐字 + 恩特学术 PsychoPy 三阶段范式 + 科普中国两篇（存/取两步 / 音乐线索自传体）+ 百度百科编码特异性与线索依赖遗忘 + 国家学术搜索多维来源记忆四实验（负载×难度 / 绑定向匹配）。

## 判非不落
- VI Shapiro/正态性、Durbin-Watson：全库有词面提及但非本批三模块真空重点，且与既有 Grubbs/VIF 轴邻近，暂不重复落地。
- RI KT 问题分析法：r1271B A3 已作三角色共创骨架中调用点，重叠 >60%，加厚不新建。
- MI 再巩固窗口：r751A 已落地「检索即改写」，本批编码特异性走线索-痕迹重叠异命题，不复用旧结论。

## 下批建议
- 按固定顺序取 SI/AI/PDI（避开本批 VI/RI/MI；KI 论文域排除）；豆包候选仍可续 harness 通用技能线。
"""

# co-learn/workbuddy main record
wr_wb = os.path.join(ROOT, "memory\\co-learn\\workbuddy", DATE + "_学习轮r1275_VI-BP与White异方差与RI-GRAI与MI-编码特异性.md")
# co-learn/doubao record
wr_db = os.path.join(ROOT, "memory\\co-learn\\doubao", DATE + "_学习轮r1275_VI-BP与White与RI-GRAI与MI-编码特异性_给豆包.md")

for p in (wr_wb, wr_db):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    io.open(p, "w", encoding="utf-8", newline="\n").write(COMMON)
    print("co-learn written:", p)

# audit records (outside repo)
AUDIT = os.path.join(r"D:\腾讯AI\每日学习日志\WorkBuddy_审计", DATE)
os.makedirs(AUDIT, exist_ok=True)
audits = {
 "2026-12-12_学习轮r1275A_BP与White异方差检验.md": ("r1275A", "VI", "Breusch-Pagan / White 异方差检验", "engineering/vi-fact-verification", "1.58.0→1.59.0",
   "BP/White 同 LM 架构只在辅助回归变量集不同；原始 BP vs Koenker 学生化厚尾误拒；不偏系数但毁推断、未拒≠证明同方差",
   "BC EC228 Ch.8 PDF + Bristol heteroTests vignette + MetricGate 中文 + GitCode statsmodels + EconometricsTutor + hanspub"),
 "2026-12-12_学习轮r1275B_GRAI复盘法.md": ("r1275B", "RI", "GRAI 复盘法", "meta/ri-retrospective", "2.44.0→2.45.0",
   "GRAI 四步闭环含目标质量门(SMART)+洞察密度门；R 四类结果含新增目标单列；Insight 2–3 条+优先级+owner/时间/验证标准",
   "人民日报人民号 + MBA 智库百科 + 赛轮学发专栏 + 乐业上海"),
 "2026-12-12_学习轮r1275C_编码特异性原则.md": ("r1275C", "MI", "编码特异性原则", "meta/mi-memory", "2.71.0→2.72.0",
   "ground-COLD 反转 hot（线索效力=重叠非强度、可回忆词再认失败）；与 LoP/工作记忆/情境口诀分工；线索负载×任务难度调停+绑定向匹配",
   "Tulving&Thomson1973 + episteme-self + 恩特学术范式 + 科普中国两篇 + 百度百科 + 国家学术搜索四实验"),
}
for fn, (rnd, mod, topic, skill, ver, uniq, src) in audits.items():
    body = """# %s · %s（%s）

- 轮次：%s
- 模块：%s
- 主题：%s
- 落地技能：%s
- 版本：%s
- 独有点：%s
- 来源：%s
- 判重：全库标题级 0 专节（详见 co-learn r1275 记录）
- 模块记忆：%s/MEMORY.md 已追加 3 条（全角 ｜ 格式）
- 全文：见对应技能 references/r1275%s_*.md
""" % (rnd, topic, DATE, rnd, mod, topic, skill, ver, uniq, src, mod, rnd[-1])
    p = os.path.join(AUDIT, fn)
    io.open(p, "w", encoding="utf-8", newline="\n").write(body)
    print("audit written:", p)
print("COLEARN_AUDIT_OK")
