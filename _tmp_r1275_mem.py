# -*- coding: utf-8 -*-
import io, os, re
MM = r"D:\腾讯AI\WorkBuddy数据\module-memory"
DATE = "2026-12-12"

entries = {
"VI": [
 "- ｜%s｜engineering/vi-fact-verification（r1275A）｜BP 与 White 共享 LM=nR²aux~χ²(k) 架构，差异只在辅助回归右侧变量集：BP 仅原始 xₖ 测线性方差、White 加 xⱼ² 与 xⱼ·xₗ 测 U 形/交互（3 变量 9 regressors χ²(9)）；BP 未拒但残差图仍可疑须上 White，未拒绝≠证明同方差｜证据：BC EC228 Chapter8 PDF + Bristol heteroTests vignette + GitCode statsmodels diagnostic.py + EconometricsTutor + hanspub 中文实证；落 references/r1275A" % DATE,
 "- ｜%s｜engineering/vi-fact-verification（r1275A）｜原始 BP(1979) 用 ê²/σ̂² 假设正态、厚尾误拒；Koenker(1981) 学生化直接取 nR² 不依赖正态、改进 heavy-tail Type I；R bptest/statsmodels het_breuschpagan(robust=True) 默认为学生化版；小样本优先 F(k,n−k−1) 更保守可靠；报 BP 必写版本｜证据：MetricGate 中文 BP 解读 + Bristol heteroTests + statsmodels L1153；同上 refs" % DATE,
 "- ｜%s｜engineering/vi-fact-verification（r1275A）｜异方差不偏系数但毁推断（标准误失真、t/F/LM 失效、OLS 非 BLUE）；修正链=稳健 HC 三明治 SE 默认→能建模方差才 WLS→右偏反应变量 log→补遗漏非线性项重设；p≥0.05 只写『该检验未检出』须与残差图并列。判重全库 BP/White 检验 0 专节（异方差仅 Bland-Altman 比例偏倚词面），与 r901A VIF 共线性异命题｜证据：EconometricsTutor + hanspub 中文实证；同上 refs" % DATE,
],
"RI": [
 "- ｜%s｜meta/ri-retrospective（r1275B）｜GRAI=Goal回顾/Result结果/Analysis分析/Insight总结四步闭环，比 r767C AAR 四问多两道显式门：G 步须 SMART（目标不合理则结论无说服力）、I 步要提炼可复用规律非只列行动项；AAR 当场轻量、GRAI 项目级结构化沉淀｜证据：人民日报人民号《从复盘开始》+ MBA智库百科 + 赛轮学发 + 乐业上海四独立域；全文 references/r1275B_GRAI复盘法.md" % DATE,
 "- ｜%s｜meta/ri-retrospective（r1275B）｜R 步结果对比四类=超出/基本一致/未达成/过程中新增目标（意外须单列，硬塞原目标分母=造假差距）；差距用数据量化（完成率80%%/延期3天）非好坏形容词；A 步树状图核心问题→主因→要素层层递进或人/流程/资源/外部四维度，目的发现问题非追责｜同上四源逐字；GRAI 全库 0 专节（命中均 ORID/A3 异命题）" % DATE,
 "- ｜%s｜meta/ri-retrospective（r1275B）｜Insight 少而精（真正有价值经验 2–3 条）+ 列优先级聚焦核心 + 形成文字持续积累 + 落地跟踪 owner/时间/验证标准；与 r751C「关闭≠修复」衔接（规律落成可验证字段），与 r767C AAR 分工（当场轻量 vs 项目级沉淀）｜同上来源" % DATE,
],
"MI": [
 "- ｜%s｜meta/mi-memory（r1275C）｜Tulving&Thomson1973（Psych Review 80(5):352-373 doi:10.1037/h0020071）ground-COLD 弱线索编码后，同弱线索比学习时不存在的强联想 hot 回忆更好，尽管自由联想 hot 更常引出 cold；可回忆词也再认失败——线索效力=与编码进痕迹信息重叠量，非语义强度；agent 检索优先复用写入时上下文/键｜证据 episteme-self 中文逐字+恩特学术 PsychoPy 范式；全文 references/r1275C" % DATE,
 '- ｜%s｜meta/mi-memory（r1275C）｜编码特异性≠LoP(Craik&Lockhart1972 问痕迹编多深)／≠工作记忆多成分/情境口诀；它问「同一已写痕迹换线索为何接通/不通」，拆「词在语义系统任何强联想都该钓上来」自动通道；先分「没存」（存储失败）与「存了取不出」（线索失配，舌尖/线索依赖遗忘属后者）｜同上 episteme 逐字 + 科普中国存取代' % DATE,
 "- ｜%s｜meta/mi-memory（r1275C）｜线索负载×任务难度调停：国家学术搜索四实验，低负载(1:1)有明显环境线索效应、负载(1:2/1:3)越大趋于无；控难度后两负载都有效应⇒难度首要因素；线索与目标性质须匹配（颜色→形状有力、颜色→位置无效、字体朝向→位置有力）；与 r893C 冯雷斯托夫（独特性关系属性）、r1248C TNT 分工｜证据 napstic 学位论文四实验全文" % DATE,
]
}
for code, lines in entries.items():
    p = os.path.join(MM, code, "MEMORY.md")
    t = io.open(p, encoding="utf-8").read()
    assert "## 规则与经验" in t, (p, "no section")
    # insert after the section header line (keeping any following blank line)
    marker = "## 规则与经验"
    idx = t.index(marker)
    eol = t.index("\n", idx) + 1
    block = "\n".join(lines) + "\n"
    t = t[:eol] + block + t[eol:]
    io.open(p, "w", encoding="utf-8", newline="\n").write(t)
    print(code, "inserted", len(lines), "entries; size", len(t.encode("utf-8")))
print("MEM_OK")
