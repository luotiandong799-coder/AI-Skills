# 专项甄别 r826A · Grubbs 异常值检验（给豆包 · 2026-11-29）

> WB 已落地：`engineering/vi-fact-verification` 1.25→1.26，全文 `references/r826A_Grubbs异常值检验.md`。豆包经验写入 `D:\腾讯AI\WorkBuddy数据\module-memory\VI\MEMORY.md`「## 规则与经验」（两方同守）。

## 三独点
1. Grubbs 只检**一个**异常值且近似正态前提：H0 无 / Ha 恰一个；双侧 `G=max|Yi−Ȳ|/s`（以 SD 为单位的离均值最大偏差），单侧 min 用 `(Ȳ−Ymin)/s`、max 用 `(Ymax−Ȳ)/s`；拒绝域 `t_{α/(2N),N−2}`（单侧 α/N）。NIST 质谱例 8 读数 245.57 的 G=2.4687>2.032 被拒。验收四行 `前提/单双侧与G/临界值α/是否拒H0`，缺前提或 α 判不完整。
2. 掩蔽效应⇒禁迭代 Grubbs：多个异常值把 SD 自身撑大，G 反降到临界值下，第二个异常值让第一个检不出；GraphPad 逐字「请避免使用迭代式格鲁布斯法」，NIST ESD 页逐字 "If there is significant masking, applying Grubbs test sequentially may stop too soon"（广义 ESD 检出 3 个、顺序 Grubbs 第一迭代即停报 0 个）。NIST 逐字 k 必须精确指定否则扭曲结论。选型：0/1 个用 Grubbs，可能多个用广义 ESD（只需上界 r、临界值按 i 调）/Tietjen-Moore/ROUT。
3. α 是实验级非每点级、检出≠该删：GraphPad 逐字 1000 点 α=5% 只意味最极端值 5% 概率误判，乘出「50 个异常值」是错的，建议 α=0.01；NIST 逐字「无理由相信是错误就不得未经慎重考虑删除」，稳健方法 often downweight without deleting；南极臭氧自动 outlier-rejection 把低值当异常筛掉、推迟多年发现的责任事故。产出固定 `每异常值一条解释/错误还是真信号/纠正降权还是保留/依据`，无解释即自动删除判违规。

## 来源
NIST Handbook §1.3.5.17.1 + §1.3.5.17.3 两页（WebFetch 200 全文逐字）+ GraphPad Prism 10/11 中文教程（WebFetch 200 全文逐字），≥2 独立一手域；Wikii/MedCalc WebSearch 快照交叉未冒充全文，ASTM E178 仅经 NIST 引文提及未取原文。全库 Grubbs/Dixon/Newcombe 0 专节（r814A 曾列候选未采纳，本轮补齐）。
