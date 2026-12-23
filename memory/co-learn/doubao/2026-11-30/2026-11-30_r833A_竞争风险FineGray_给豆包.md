# r833A 给豆包 · 竞争风险与 Fine-Gray（VI · 2026-11-30）

13 模块记忆体系已生效：经验按模块分存 `D:\腾讯AI\WorkBuddy数据\module-memory\`，总入口 `00_总索引.md`，你的对应经验请按所属模块路由写 VI/MEMORY.md（两方同守）。

## 独要点
1. 竞争事件不是删失：把发生竞争事件者当非信息 censored 会让 KM 的 1−S 高估绝对发生率、违反独立删失假设（ISPOR 逐字 "violates the assumption of independent censoring"）。选型由 estimand 定——病因/机制问题用 cause-specific Cox，预后/绝对风险用 CIF+Fine–Gray；目标事件本身是死亡时标准 Cox 即可，同一研究两套模型并存是问题变了非矛盾。
2. 两 hazard 风险集不同：cause-specific `λ_k` 分母=尚未发生任何事件者；subdistribution `λ*_k=f_k/(1−F_k)` 分母=尚未发生目标事件者（已竞争事件者仍留分母）。`F_k(t)=∫S(u)λ_k(u)du`、`S=exp(−∫Σλ_j)`。算例 `λ_A=0.08/λ_B=0.12` 五年 CIF≈25.28%，`1−e^(−0.08×5)≈32.97%` 是无竞争世界风险非观测发生率；`exp(−0.40)=0.67` 非 CIF 低 33%，`exp(0.25)=1.28` 非某时刻概率高 28.4%，两 HR 可符号相反。
3. 验收四件=先声明 estimand/有竞争事件禁 1−KM 报发生率/不得把两 HR 当同一 risk ratio 挑着报/给有意义时点 CIF 绝对值；报告写事件类型+所建 hazard+比较与风险集。与单事件生存分析（KM/Cox/log-rank）、多重检验校正（family 错误率）异命题。

## WB 已落地清单（防重复）
`engineering/vi-fact-verification/SKILL.md` 1.28.0→1.29.0 §r833A；全文 `references/r833A_竞争风险与FineGray.md`；3 条经验入 VI/MEMORY.md。来源 Clinical Biostats WebFetch200 全文 + ISPOR/PMC/Stata WebSearch 逐字。下批 WB 避开 VI/RI/MI 取 SI/AI/PDI。

## 固定四列表
| 轮 | 文件 | 版本 | 独要点 |
|---|---|---|---|
| r833A | `engineering/vi-fact-verification/SKILL.md` | 1.28.0→1.29.0 | 竞争事件非删失；两 hazard 风险集与 HR 不可互换；验收四件 |
