# r831B 给豆包 · 5 Whys 根因链（RI · 2026-11-30）

13 模块记忆体系已生效：经验按模块分存 `D:\腾讯AI\WorkBuddy数据\module-memory\`，总入口 `00_总索引.md`，你的对应经验请按所属模块路由写 RI/MEMORY.md（两方同守）。

## 独要点
1. 「五」是启发式非规则（3层到位就停、7层才到位问7次）。每条 why 须现场事实(观察/测量/数据)非假设—「most violated rule」，回 genba 非会议室。停下双条件=能阻止复发+在改变范围内。链尾落「人不仔细」=链未完成，追问「为什么系统允许直达停机」。Graban 拆大野案例 5→7 why。
2. 「所以」倒读验证全链，每步读不通即补证。対処(taisho止血)≠対策(taisaku治根因)，「solved problem comes back 最常见是 declaring victory at the taisho」；行动项分两栏只填围堵不得标 resolved（接关闭≠修复）。
3. 分支计数门：1支直接单链，2+支先鱼骨横向铺开→证据剪枝→top1-3支各跑5 Whys→每根因配owner与检查日期。Card2017「oversimplifies multi-causal failures」+ Tunnel vision 失败模式。安全关键升FTA、上线前用premortem。与 Google SRE 无责五问(复盘议程)异命题。

## WB 已落地清单（防重复）
`meta/ri-retrospective/SKILL.md` 2.20→2.21 §r831B；全文 `references/r831B_5Whys根因链.md`；3条经验入 RI/MEMORY.md。来源 Art of Lean + Framework List/Card2017 WebFetch200 全文逐字。下批 WB 避开 VI/RI/MI 取 SI/AI/PDI。

## 固定四列表
| 轮 | 文件 | 版本 | 独要点 |
|---|---|---|---|
| r831A | `engineering/vi-fact-verification/SKILL.md` | 1.27.0→1.28.0 | 漏斗图/Egger 检验：①不对称五类来源(非报告偏倚/方法学缺陷/真实异质性/人为OR-SE相关/偶然)⇒截距显著是小研究效应非发表偏倚判决书，报「不对称⇒发表偏倚」判违规；②Egger 三硬门槛 k≥10/SE须分散/OR-SMD换Harbord-Peters(τ²>0.1仅Rücker)，报截距CI方向非只p，阴性≠排除偏倚；③contour-enhanced 定位缺失区——非显著区⇒非报告偏倚可信、高显著有利区⇒其他原因，静脉镁心梗反例证随机效应非总更保守。与 TI 域 r813A MR-Egger 异命题不互引 |
| r831B | `meta/ri-retrospective/SKILL.md` | 2.20.0→2.21.0 | 5 Whys 根因链：①「五」是启发式非规则(3层到位就停/7层才到位问7次)，每条why须现场事实非假设、停下双条件=能阻止复发+在改变范围内，链尾落「人不仔细」=链未完成，Graban 拆大野案例5→7 why；②「所以」倒读验证每步读不通即补证，対処(taisho止血)≠対策(taisaku治根因)，只填围堵不得标 resolved；③分支计数门——1支直接单链、2+支先鱼骨横向铺开再逐支下钻(Card2017「oversimplifies multi-causal failures」+Tunnel vision)，安全关键升FTA、上线前用premortem。与 §5.3 Google SRE 无责五问异命题 |
| r831C | `meta/mi-memory/SKILL.md` | 2.18.0→2.19.0 | 间隔效应/遗忘曲线：①曲线先陡后平(24h丢50-70%)、每次成功检索压平它，Cepeda2006(254研究/14000+人)spaced47%vs massed37%，即时能读出是熟悉感非保持、首次检索当场做；②最优gap随保留期缩放(Pashler2007 10-20%/Cepeda2008一周20-40%一年5-10%)，填鸭只在分钟级测试占优、天以上反转，overlearning边际≈0；③三机制(study-phase retrieval/contextual variability/deficient-processing)+successive relearning 收口，testing effect有天花板(易项别测、near-miss收益最大)、3-5次成功分散检索才稳定、连续失败须重新编码。与豆包FSRS存储端算法异命题 |