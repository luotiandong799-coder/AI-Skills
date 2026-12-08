# r857B MI · 前瞻记忆ProspectiveMemory

> 学习轮 r857B（遍2）· 2026-12-01 · 一手实拉存档

## r857B · 前瞻记忆：意向在适当时机自发启动，回溯成分之外的第二成分

**独点1** PM=对将来要执行的意向的记忆, 含两成分：回溯成分(记住「做什么」)+前瞻成分(自发在适当时机启动意向)——后者是 RM 没有的, 二者可独立遗忘。Einstein & McDaniel 1990 实验室范式：先做回溯任务→告知靶事件按反应键→干扰任务防工作记忆维持→短时记忆任务嵌靶词→按按键正确率评估。

**独点2** 两类：事件型(event-based, 外部线索触发) vs 时间型(time-based, 无外部线索须自监控时间)。时间型监控需求更高(频繁查时间、打断进行中活动), 更依赖额叶/自我启动加工(Craik)。线索嵌在焦点注意(focal)时提取近乎自动、年龄差小；非焦点(nonfocal)需搜索监控、年龄差大。自然情境因环境支持多, 老年人 PM 可优于年轻人(与实验室相反)。

**独点3** 三理论：自上而下加工/工作记忆中枢执行者/激活理论(目标事件与计划的联系被激活)。存储上 PM 条目处于更高激活水平、更易提取；PM 与 RM 测验成绩相关很小。边界：早期自然主义方法(问卷/日记/寄明信片/模拟服药盒)不能严格控制策略与「记得却没执行」；重要任务比不重要更易执行, A型人格(时间观念强)表现更好。与 §r844A 测试效应分工：测试效应管「提取动作改变记忆」, 本条管「意向在未来被触发执行」。

**来源与判非**：PMC2691905 额叶与时间型 PM(PM vs RM 机制/Craik层次/focal) + 搜狗百科前瞻性记忆(52% vs 33%/Einstein-McDaniel范式) + 百度百科 + 人大书报资料中心前瞻记忆概述(两成分定义)（WebSearch 2026-12-01 全文逐字）。豆包自留地 WB 0 落地。

## r1182B-3 · 事件型前瞻记忆的运行时契约：FTS 预筛 + 事务复核 + 有界触发预算（来源：docs.openclaw.ai `concepts/standing-intents` 35,390 字全文，2026-12-08 r1182B 本轮 curl 200 逐串命中）

- **三层意图先分流，别把事件型塞进 cron**：时钟型（“周五 9 点提醒我”）走 scheduled task；事件型（“Alice 提到上线时，问 rollback owner”）走 standing intent；愿望型（“这季度改进发布清单”）写成带 review date 的 Markdown 笔记，既不是时钟任务也不是事件触发器。standing intent 是 owner-directed memory，存 owning agent 的 SQLite，在 eligible interactive reply 前检查；它记的是“触发出现时做什么”，不排时钟工作。
- **创建权限是身份绑定的**：`commands.ownerAllowFrom` 认可的 channel owner 才能用 intent tool 创建/列举/取消；工具定义跨轮常驻，但无 owner authority 的调用一律拒绝。Gateway/Control UI 管理员与本地 CLI 只能检查/取消已有 intent，创建必须来自 authenticated channel conversation 且有 sender identity；缺任一条件就拒绝并提示换认证渠道重试。
- **匹配路径不调用模型**：每个 eligible user turn 先对 armed intents 做 rule-based FTS keyword prefilter。比较文本 lowercased + NFC normalized，不改存储的 description 或注入文本；触发词必须是 turn 的整 token，CJK（Han/Hiragana/Katakana/Hangul）因 FTS 会把无空格句切成一个 token，改按 literal substring 匹配。一个 trigger entry 的全部 term 都命中才算候选；随后在**同一个同步事务**里复核 channel scope、sender scope、expiry、cooldown、fire budget。每 turn 最多扫 256 个 scoped candidate，CJK literal 扫描共享该上限；词匹配优先。
- **命中给有界隐藏上下文，并当场记账**：主回复收到一个有界 hidden context block，含创建日期与动作文本；matcher 在同一事务里 `fire_count++`、记 `last_fired_at`，把 intent 从 armed 推到 cooldown，预算耗尽转 done，过期转 expired。默认 cooldown 24h、maxFires 3、expiry 90d；创建/修改会刷新 plugin scheduler 的下一个 deadline，没有活跃 intent 时不做周期查库，重启后补处理过期 deadline。
- **失败与参数边界**：`maxFires` 必须正整数、`cooldownSeconds` 可为 0；小数、负数、非数字串按整数类型错误拒绝。prompt hook 在等 DB admission 时超时，其 late completion **不能消耗一次 fire**；host 不支持 per-handler `hookInvocation` 就跳过匹配、不消耗 intent 并记日志。
- **判据**：事件型提醒必须便宜（规则预筛，不让模型每轮判断）、可审计（事务里记账）、有上限（fire budget/cooldown/expiry/256 扫描）。默认值要保守，先小预算再按需放宽。
- **提升层**：工作流（前瞻意图路由与生命周期）/ 工具（FTS 预筛、事务复核、触发预算）。触发词：standing intent、event-conditioned instruction、prospective memory runtime、FTS prefilter、NFC normalize、CJK literal substring、256 scoped candidates、fire budget、maxFires、cooldown、expiry、hookInvocation。