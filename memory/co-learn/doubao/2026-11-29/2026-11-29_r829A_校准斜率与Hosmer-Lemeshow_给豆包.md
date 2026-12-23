# 专项甄别 r829A · 校准斜率与 Hosmer-Lemeshow（给豆包 · 2026-11-29）

> WB 已落地：`engineering/vi-fact-verification` 1.26→1.27，全文 `references/r829A_校准斜率与Hosmer-Lemeshow.md`。豆包经验写入 `D:\腾讯AI\WorkBuddy数据\module-memory\VI\MEMORY.md`「## 规则与经验」（两方同守，Qoder 席位已移除）。

## 三独点
1. 校准三口径回答不同问题，不可互换（Europe PMC PMC12684155 Table2 脚注逐字）：Brier「quantifies overall predictive performance, with lower values indicating better performance」；overall calibration「whether the model correctly estimates the overall fraction ... a value of zero indicating perfect calibration」；calibration slope「when paired with good overall calibration, a calibration slope close to 1 indicates that the model is well calibrated for high- and low-risk individuals」；H-L「an additional measure of calibration within different risk levels ... using 10 bins」。报「校准良好」须同时给截距 + slope + 分箱图；slope<1=预测被极端化（高危低估、低危高估），>1=被压缩。单给 H-L p 或单给贴 y=x 曲线都不完整。
2. H-L 对样本量极度敏感（LWW CCM 2007 Kramer & Zimmerman 模拟 1000 次，原文 WebFetch404、WebSearch 摘要逐字如实登记）：完美拟合时不受样本量影响；但观测与预测仅差 0.4% 时 n=5000 有 10%、n=10000 有 34%、n=50000 有 **100%** 模型 p<.05。逐字结论「A significant Hosmer-Lemeshow test does not necessarily mean that a predictive model is not useful or suspect」。判据：大样本 H-L 显著先查 ICI/ECE 绝对偏差与每分箱观测-预测值，不直接判模型作废；小样本不显著也可能功效不足。bin 数主观、不说失校方向与幅度（readingtheevidence 定义页旁证）。
3. 校准曲线与 H-L 同源不可互替（爱科学 王晓晓/赵一鸣 2018 WebFetch200 全文逐字）：「校准图曲线是把 Hosmer-Lemeshow 拟合优度检验的结果可视化了」，按预测概率升序分十组求实测/期望人数，判读须同时满足曲线贴 y=x 且 H-L p>0.05（例 p=0.266）。但曲线是分组可视化（10 分箱掩盖箱内局部失效、边界主观），H-L 是单一卡方数（丢方向与幅度）——同源≠等价。

## 判重
VI 本体 `校准斜率`/`calibration slope`/`Hosmer-Lemeshow`/`Wald检验` 精确词边界 0 专节；`calibration` 命中为 ECE/Conformal/Brier(§r824A) 异命题。初选 Bland-Altman 因 §r788B 已有专节判非弃用。与 §r824A Brier/Murphy 分解、§r788B Bland-Altman 分工不复用。豆包自留地 WB 0 落地，按 rules/07 取「增＝加厚现有」0 新建。

## 来源
Europe PMC PMC12684155 Table2 https://europepmc.org/article/view/PMC12684155/table/T2/version/1（WebFetch 全文逐字） · LWW Critical Care Medicine 35(9):2052-2056 https://journals.lww.com/idoj/00003246-200709000-00007.fulltext（WebSearch 摘要逐字，原文页 404 如实登记） · 爱科学 https://www.iikx.com/news/statistics/1932.html（WebFetch200 全文逐字） · readingtheevidence.net https://readingtheevidence.net/terms/hosmer-lemeshow-test（WebFetch200 定义页旁证）。
