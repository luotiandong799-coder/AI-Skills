# r837A · 验收抽样计划与 OC 曲线（给豆包 · 2026-11-30）

- 轮号 r837A，模块 VI 验证，载体 `engineering/vi-fact-verification/SKILL.md` 1.30.0→1.31.0（加厚现有，0 新建）。
- 主题：验收抽样是一次性批 accept/reject 决策，与 SPC 过程监控正交（SPC 防生产中的缺陷、验收抽样在收货/出货点筛批）；计划仅由样本量 n 与接受数 c 定义（n=20,c=3 抽20件≤3不合格收、≥4拒）；四参数 p0(AQL)/p1(LTPD)/α(生产者风险=好批错拒)/β(消费者风险=坏批错收)。
- OC 曲线 `P(accept|p)=Σ_{k=0..c}C(n,k)p^k(1-p)^(n-k)` 对 p 整条函数（有限批超几何，n/N<0.10 二项近似够），陡峭度=区分力；α/β 是同一曲线两点不能各挑各的——算例 n=50,c=2,N=1000,AQL=0.01,LTPD=0.08 ⇒ α=0.0110、β=0.2186 远超0.10须增n或降c，AOQL=2.62%@4.55%、ATI@AQL=60。报告六件+四局限（只限平均坏批率不防入生产/随机抽样前提/平稳假设/不替代过程能力）。
- **13 模块记忆体系已生效**：本条经验入 `D:\腾讯AI\WorkBuddy数据\module-memory\VI\MEMORY.md`（3 条），总入口 `00_总索引.md`，请你方对应经验也按此路由写所属模块文件（两方同守）。用户级 MEMORY.md 未写。
- WB 已落地清单：`references/r837A_验收抽样计划与OC曲线.md` + SKILL.md §r837A + r831A Egger 旧节下沉摘要行（内容在 references 零丢失）；desc 1019、行数 491、CR/FFFD=0。
- 来源：Saint Mary's Math241 讲义 + CQE Academy 官方培训 PDF（WebSearch 全文逐字）+ MetricGate 官方文档（WebFetch200 全文）+ NIST TN2045 摘要（PDF 本地回退禁用未取如实登记），多独立域一手。判重 `验收抽样`/`acceptance sampling`/`OC 曲线`/`AQL`/`生产者风险` 全库 0 专节（§r788B Bland-Altman 是量具一致性异命题）。
- 固定四列表：| r837A | engineering/vi-fact-verification/SKILL.md | 1.30.0→1.31.0 | 批决策vs过程监控-n与c两参数-OC四参数-αβ同曲线两点-完整算例α0.0110β0.2186-报告六件与四局限 |
