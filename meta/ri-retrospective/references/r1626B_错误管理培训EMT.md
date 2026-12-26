# r1626B · 错误管理培训 Error Management Training（EMT）· 错误作为学习资源（RI · 2026-12-26 实拉）

> 定位：复盘/演练怎么设计，才能把「犯过的错」变成可迁移的经验，而不是把错误藏起来。
> 相邻分工：§r1581B 无责复盘（事后不追责）、§r1619B 团队反思（团队层公开检视）、§r1624B 扩展性学习（活动系统重构）——本条管**练习与反馈设计**（培训期如何安排错误与反馈）。

## 一、是什么
- Keith & Frese (2008, Journal of Applied Psychology 93(1):59–69) 定义：EMT 是「a training method that involves active exploration as well as explicit encouragement for learners to make errors during training and to learn from them」。
- 两条要素：① **主动探索**（少给步骤，让学习者自己试）；② **错误鼓励/错误管理指导**（明确框定错误是学习的一部分，鼓励犯了再想）。
- 来源：Frese 等 1991 软件技能培训；对照对象是程序化避错培训（详细分步、强调别犯错）与不含错误鼓励的纯探索培训。
- 错误管理指导三句（杨建锋《变革环境中的培训新策略》）：① 让受训者知道错误有积极功能（暴露认知图式不准之处）；② 灌输「犯的错越多，能学到的越多」；③ 提醒反思错误，但**不直接给纠正步骤**。

## 二、效应量（元分析硬数字）
- Keith & Frese (2008) 元分析：24 项研究、N=2,183；总体 Cohen's d=0.44；**训后迁移**大于训练中表现（posttraining transfer d=0.56）；**结构性不同任务的适应性迁移 d=0.80**，高于相似任务的类比迁移；主动探索与错误鼓励均被识别为有效成分；结论：EMT「may be better suited than error-avoidant training methods for promotion of transfer to novel tasks」。
- Keith & Frese (2005, JAP 90(4):677–691)：55 名学生学习软件，三组（避错 / EMT / EMT+元认知模块）；两种 EMT 的迁移都优于避错培训（d=0.75）；中介变量=**情绪控制**与**元认知活动**（来自口头报告）。
- 教学现场也在用：CU Anschutz 医学院 OFE「Theory Corner」把 EMT 列为模拟教学的常用理论之一（引 Keith & Frese 2005）。

## 三、作用机制
- **元认知**：错误迫使「停下来想原因 → 提出对策 → 实施 → 监控效果」；Ivancic & Hesketh 引语「errors prompt learners to stop and think about the causes of the error」。任务给出可读的反馈是前提（「task-generated feedback」：错误必须能被察觉）。
- **情绪控制**：犯错诱发负性情绪、消耗工作记忆；EMT 的积极框定相当于认知重评（reappraisal），比「硬压情绪」省资源（引 Richards & Gross 2000；Muraven & Baumeister 2000）。
- **自我效能**：靠自己解决错误 → 面对错误更冷静。
- 中文综述（杨建锋）补充错误的三积极功能：帮建/修正认知图式、显眼易记降低再犯、促反思质疑旧反应模式。

## 四、边界条件（必须先判能否用）
1. **任务复杂度适中**：太简单没有错可犯、EMT 无优势；太难则探索过载、无所适从（杨建锋）。新手需足够先验知识解读反馈。
2. **需要心理安全感**：担心被嘲讽就不敢试错，也不会把学会的理念带回工作（杨建锋）；与 §r1581B 无责复盘同域。
3. **安全关键/不可逆错误仍须避错**：高风险场景以清单、联锁、双人复核、约束界面为主；EMT 只放在「错误可逆、可观察、低成本」的失败安全区（safe failure envelope）。
4. **训练期表现不是验收指标**：EMT 训练早期错误更多、当场表现可能更差；评估必须看**训后迁移**（尤其结构性不同任务）。
5. **错误反馈须可检测**：没有清晰反馈的探索学不到东西；重复未纠正的坏程序会被练熟。

## 五、复盘/演练落地（固定四栏）
写复盘演练设计或培训方案时，逐项点名：
1. **可检测反馈**：任务是否在错误时给出清晰、可解释的信号（日志/测试/对照结果）。
2. **错误框定**：是否明确「错误是探索的一部分、犯了要弄明白为什么」，而不是只写「认真仔细」。
3. **元认知提示**：是否有固定动作让当事人说出假设、预期、偏差原因与下一步（反思/预测/复盘表）。
4. **迁移测评**：是否用与训练不同的新任务/新情境测试，而非只考原题或当场表现。

用于复盘（RI）时：先判定该失败属于「可逆探索区的错误」（值得设计成学习机会）还是「高风险不可逆错误」（必须改流程/加护栏）；前者去查有没有把错误框定、反馈、反思与迁移测试做实，后者严禁用「多培训、别犯错」结案。

## 六、来源清单（均 2026-12-26 访问）
- Keith, N., & Frese, M. (2008). *Effectiveness of error management training: A meta-analysis.* Journal of Applied Psychology, 93(1), 59–69 — https://doi.org/10.1037/0021-9010.93.1.59 ；全文 PDF http://www.evidence-based-entrepreneurship.com/content/publications/092.pdf
- Keith, N., & Frese, M. (2005). *Self-regulation in error management training: Emotion control and metacognition as mediators of performance effects.* JAP 90(4), 677–691 — https://doi.org/10.1037/0021-9010.90.4.677 ；中文著录 https://academicnewsletter.sufe.edu.cn/info/372355
- 杨建锋《变革环境中的培训新策略：错误管理培训的原理与实施》— https://m.renrendoc.com/free-down/8016115074000026.pdf
- University of Colorado Anschutz Medical Campus, OFE Theory Corner: Error Management Training — https://medschool.cuanschutz.edu/docs/librariesprovider31/ofe/ofd/theory-corner/theory-corner-24-10-error-management-training.pdf
- 徐佳峰、杨刚、徐晓东《重构技术支持的纠错教学：如何从错误中学习》（西北师大 AVER 期刊）— https://aver.nwnu.edu.cn/upload/formalarticle/202602/2026022419-%E9%87%8D%E6%9E%84%E6%8A%80%E6%9C%AF%E6%94%AF%E6%8C%81%E7%9A%84%E7%BA%A0%E9%94%99%E6%95%99%E5%AD%A6%EF%BC%9A%E5%A6%82%E4%BD%95%E4%BB%8E%E9%94%99%E8%AF%AF%E4%B8%AD%E5%AD%A6%E4%B9%A0.pdf
- Visible Learning Metax 汇总条目（列 Keith & Frese 2008 d=0.44 与同类 meta 对照）— https://www.visiblelearningmetax.com/influences/view/productive_failure_(errors)

## 七、判重与落地
- 判重五重锁：全库 `error management training` / `错误管理培训` / `错误管理训练` 0 命中；GH 自用仓 0 命中；豆包自留地 0 落地；与 §r1581B、§r1619B、§r1624B 分工见上。
- 四态：增＝加厚 `meta/ri-retrospective`（2.64.0→2.65.0）；新节 `## r1626B`，全文即本文件。
