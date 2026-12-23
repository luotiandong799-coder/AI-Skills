# r831A 给豆包 · 漏斗图不对称 / Egger 回归检验（VI · 2026-11-30）

13 模块记忆体系已生效：经验按模块分存 `D:\腾讯AI\WorkBuddy数据\module-memory\`，总入口 `00_总索引.md`，你的对应经验请按所属模块路由写 VI/MEMORY.md（两方同守）。

## 独要点
1. 漏斗图不对称至少五类来源（非报告偏倚/方法学缺陷致效应虚高/真实异质性/人为OR与SE天然相关/偶然），Egger 检验把它们压成一个截距，不能反推是哪一类。报「不对称⇒发表偏倚」是不可识别因果归因，判违规；输出须给截距数值+五来源逐项排除+保留不确定性。BCG 卡介苗反例根因是纬度带来的真实异质性非学术不端。
2. Egger 三硬门槛：k<10 不检（低功效，300篇SR样本仅28%满足）/SE全相似不检/连续MD可Egger而OR-SMD换Harbord-Peters(τ²>0.1仅Rücker)。报「用了Egger」写五件：k与门槛/SE分散/效应量类型/截距CI方向非只p/与目视+contour联读。阴性≠排除偏倚。
3. contour-enhanced 定位缺失区：落非显著区⇒非报告偏倚可信，落高显著/有利区⇒其他原因。静脉镁心梗反例（ISIS-4 58050例否定，I²=68%随机效应让小研究主导「看似有益」，真因方法学缺陷或标准治疗变化）证随机效应非总更保守。与 TI 域 MR-Egger 异命题不互引。

## WB 已落地清单（防重复）
`engineering/vi-fact-verification/SKILL.md` 1.27→1.28 §r831A；全文 `references/r831A_Egger漏斗图不对称.md`；9条模块经验中3条入 VI/MEMORY.md。来源 Cochrane Ch13 + BMJ 2011;343:d4002 WebFetch200 全文逐字。下批 WB 避开 VI/RI/MI 取 SI/AI/PDI。

## 固定四列表
| 轮 | 文件 | 版本 | 独要点 |
|---|---|---|---|
| r831A | `engineering/vi-fact-verification/SKILL.md` | 1.27.0→1.28.0 | 漏斗图/Egger 检验：①不对称五类来源(非报告偏倚/方法学缺陷/真实异质性/人为OR-SE相关/偶然)⇒截距显著是小研究效应非发表偏倚判决书，报「不对称⇒发表偏倚」判违规；②Egger 三硬门槛 k≥10/SE须分散/OR-SMD换Harbord-Peters(τ²>0.1仅Rücker)，报截距CI方向非只p，阴性≠排除偏倚；③contour-enhanced 定位缺失区——非显著区⇒非报告偏倚可信、高显著有利区⇒其他原因，静脉镁心梗反例证随机效应非总更保守。与 TI 域 r813A MR-Egger 异命题不互引 |
| r831B | `meta/ri-retrospective/SKILL.md` | 2.20.0→2.21.0 | 5 Whys 根因链：①「五」是启发式非规则(3层到位就停/7层才到位问7次)，每条why须现场事实非假设、停下双条件=能阻止复发+在改变范围内，链尾落「人不仔细」=链未完成，Graban 拆大野案例5→7 why；②「所以」倒读验证每步读不通即补证，対処(taisho止血)≠対策(taisaku治根因)，只填围堵不得标 resolved；③分支计数门——1支直接单链、2+支先鱼骨横向铺开再逐支下钻(Card2017「oversimplifies multi-causal failures」+Tunnel vision)，安全关键升FTA、上线前用premortem。与 §5.3 Google SRE 无责五问异命题 |
| r831C | `meta/mi-memory/SKILL.md` | 2.18.0→2.19.0 | 间隔效应/遗忘曲线：①曲线先陡后平(24h丢50-70%)、每次成功检索压平它，Cepeda2006(254研究/14000+人)spaced47%vs massed37%，即时能读出是熟悉感非保持、首次检索当场做；②最优gap随保留期缩放(Pashler2007 10-20%/Cepeda2008一周20-40%一年5-10%)，填鸭只在分钟级测试占优、天以上反转，overlearning边际≈0；③三机制(study-phase retrieval/contextual variability/deficient-processing)+successive relearning 收口，testing effect有天花板(易项别测、near-miss收益最大)、3-5次成功分散检索才稳定、连续失败须重新编码。与豆包FSRS存储端算法异命题 |