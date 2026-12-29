---
name: wb-review-gate
display_name: 独立评审门与改动视图
version: 1.4.54
agent_created: true
module: VI
modules: VI,SI
description: 执行交付前独立评审门与改动视图契约：空工作区无工具评审、超时按阶段点名、无改动不产工件、多文件先出汇总卡。适用：给产出做独立复核、生成差异/patch 报告或查评审超时。不适用：常规代码风格审查（转 wb-code-review）。
---

# 独立评审门与改动视图

## §r1401A-1 · 独立评审门：超时按阶段点名、findings 才算成（2026-12-17 实拉，OpenClaw tools/autoreview 一手）

- **★超时覆盖整段并点名卡住的阶段**：显式超时同时管住"助手捕获 → 准备通过 → 每一轮评审 → 结果投递"，而不是只管单次模型调用；超预算时**报错并说清是哪一段卡住**（绝不挂起等）；不给超时则每轮用默认 deadline、整次调用无期限。判据：看到"评审超时"必须能定位阶段，只有"超时"两字=配置缺失。
- **★评审器在空私有工作区跑，且拿不到宿主工具/技能/上下文**：只有被审对象本身进入它的视野；这样"它没发现问题"才有意义。判据：评审器若能看到会话历史或能调工具，评审结论不可信（与"读不可信内容的模型无工具权限"同源）。
- **★结果契约：findings=完成，mismatch/oversized/incomplete=错误**；一旦出错**绝不换引擎重跑**、**失败后不做模型替换**。配置的评审模型被保留：调用方无权使用则改用它已许可的默认并**记录实际生效模型**；被显式禁用的模型直接拒，不静默降级。
- **★结果上限 8 MiB，低于工具默认收件箱 10 MiB**：超限给显式 `split-review` 诊断（分片评审），**绝不静默截断**；截断后的"没发现问题"是假阴性。
- 来源：`https://docs.openclaw.ai/tools/autoreview.md`（6,835B，200）。判重：`stalled phase` / `split-review` / `No model substitution` 命中 0（split-review 仅 1 处杂项）。

## §r1401A-2 · 改动视图输出契约：没改就别产工件（2026-12-17 实拉，OpenClaw tools/diffs 一手）

- **★`changed=false` 时不产工件**：改前改后内容一致就返回显式 false 并说明"无改动"，不生成空 diff/空图——空工件会被下游当成"已审过"。
- **★两个产物独立成败**：`view` / `file` / `both` 三模式；`both` 时文件渲染失败**仍返回交互视图并附 `fileError`**，不因一半失败整体失败；同理成功的一半要能单独用。
- **★渲染降采样要记账**：静态图按像素预算降采样时记 `fileScale`（实际比例），PDF 记配置 scale；否则读者按 1:1 读图会误判字号与线宽。
- **★多文件补丁先给汇总卡**：总 `+N/-N`、逐文件计数、added/deleted/renamed 徽标、锚点跳转到单文件；`expandUnchanged` 仅在存在可展开上下文时生效（统一补丁常无上下文属正常，不是 bug）。
- **★静态渲染丢掉交互开关**：导出 PNG/PDF 时保留逐文件头计数，但折叠/展开按钮是死控件，必须移除而不是留着骗点击。
- 来源：`https://docs.openclaw.ai/tools/diffs.md`（16,210B，200）。判重：`fileScale` / `fileMaxWidth` / `pixel-budget` 全库 0；`changed=false` 1 处（workbuddy r628，语义不同）。

## §r1403B-2 · 工具失败的"已恢复"是判出来的，不是感觉出来的（来源：https://docs.openclaw.ai/automation/cron-jobs/payloads.md 56,503B 一手，2026-12-17 r1403B 实拉；逐串命中 `recovered once the same tool later succeeds` / `The notice names the called tool, not the Tool Search dispatcher`）

- **★恢复判据＝同一工具后续成功**：一个失败的调用，**只有在同一个工具后来成功执行**时才记为"已恢复"；换个工具成功不算。判据：按"之后有任意成功"就勾掉失败，会把真故障洗白。
- **★不存在的工具从未执行**：调用一个本回合不具备的工具根本不会运行，所以"它失败了"不成立，**下一次真正执行并成功的调用才算恢复**；一次运行**只做了这次调用就静默结束，仍判失败**。
- **★告警点名被调用的工具，不点名分发器**：通知里写的是实际被调的工具，而不是 Tool Search 之类的派发层——按分发器名去查日志会查空。
- **★作者署名结果优先于通用告警**：run 以 `progress` / `done` / `blocked` / `needs_attention` 摘要收尾时，**先前已越过的工具失败不再追加通用 `⚠️ <tool> failed` 提示**；失败仍留在 transcript 与 progress lane 可见。反之 `no_change` 只让投递静默，**不隐藏执行失败**。
- 用法：验收一份自动化产出时，先看"失败是否被同工具成功抵消"，再看署名结果是否覆盖了旧告警，两者都对才算干净；只有"最终答案好看"不足以判过。
- 判重：`recovered once the same tool later succeeds` 全库 0；`record_result` 6/3（r1233C 在"脚本化判据"语境），与此处"恢复记账"语义不同。提升层：**工具**（失败记账口径）＋**工作流**（评审门的通过判据）。触发词：已恢复、同工具成功、不存在工具、Tool Search dispatcher、⚠️ tool failed、no_change 不隐藏失败。

## r1404C-1 · 目标"完成/阻塞"的判定门：授权限制当轮即判，其他阻塞要连续三轮；预算将尽不构成完成理由（来源：docs.openclaw.ai `tools/goal.md`，27,919 B，2026-12-17 r1404C 实拉；逐串命中 `mark a goal complete only when the objective is verified against the full objective with no required work remaining` / `A nearly exhausted budget does not justify marking unfinished work complete` / `If the goal changes while a turn runs ... that turn cannot complete or block it` / `A failed capability check alone leaves authorization for the required action unknown` / `the same condition must recur for at least three consecutive goal turns, with no meaningful progress possible without user input or an external change` / `Resuming starts a fresh count for these blockers` / `passes the ID from get_goal as goal_id with status: "resume" or status: "clear", so it cannot change a replacement goal by mistake` / `Pursuit continues in the current turn, not a second concurrent run` / `An ordinary reply or approval of another task does not authorize restarting or discarding a goal`）

- **★"完成"只能按全量目标逐项核过**：目标里**没有任何必需工作剩**才算 `complete`；**预算快用尽不是完成理由**（不许把没做完的活标完成换新窗口）。
- **★阻塞分两档，判据不同**：**已确认的授权限制**挡住了必需动作且**再无可推进的授权工作** ⇒ **当轮**即可标 `blocked`；**其他阻塞**必须**连续三个目标轮**同一条件复现、且无用户输入或外部变化就无法推进，才可标；`resume` 后计数**清零**重来。普通难度要继续做，不许早退。
- **★"能力检查失败"不等于没授权**：一次失败的 capability check 只说明**权限未知**，不能当"已确认限制"用；待批的审批走正常流程。
- **★改目标会废掉当轮的判定权**：目标在某轮运行中被编辑/替换 ⇒ **该轮不能 complete 也不能 block**，下一轮按当前目标继续。
- **★工具要带 `goal_id`**：`update_goal` 的 `resume`/`clear` 必须带 `get_goal` 拿到的 ID，避免误改一个"替换后的新目标"；`create_goal` 只在你明确要求时建，**替换已完成目标**，有未完成目标时**失败**；恢复在同一轮内继续，**不开第二条并发运行**；普通回复或对别的任务的批准**不构成重启/丢弃目标的授权**，意图不清就**问一句并保持目标不变**。
- **判重**：`3 consecutive turns`、`A failed capability check alone`、`resume keeps the same objective` 均 0 命中；与 r1186A（进度卡暂停不勾完成）分工：那条管**卡片**，本条管**目标状态机的判定门**，重叠约 25%。
- **提升层**：可复用 Skill（完成/阻塞判定清单）／工作流（长任务收尾判定）。触发词：verified against the full objective、three consecutive goal turns、capability check ≠ no authorization、goal_id、create_goal fails if unfinished。

## r1405B-2 · 三类"起不来"要分开记账：拒绝不扣重试预算，claim 后失败要清 claim，会话归档要指名恢复（来源：同上批次实拉 `cli/workboard.md`；逐串命中 `the card stays ready and unclaimed, with its retry budget unchanged and no worker-log entry for the refusal` / `it clears the claim and saves the reason in the card comments` / `dispatch refuses before claiming the card, leaves its retry budget unchanged, and records recovery guidance in the card worker log and dispatch result` / `does not include the refusal reason`）

- **★策略拒绝（claim 前）**：workspace 或 target-worker 策略拒绝 ⇒ 卡**保持 ready、未 claim、重试预算不变、不写 worker 日志**；原因只在本次输出的文本或 JSON `startFailures` 里，UI 只显示失败数与第一条原因；后续趟次在排序与容量允许时可再试。
- **★claim 后启动失败**：清掉 claim，把原因**写进卡评论**，**不另加 worker-log 条目**——避免把"启动失败"混进 worker 执行日志。
- **★固定 worker 会话被归档**：dispatch **在 claim 之前**就拒绝，重试预算不变，在 worker 日志与派发结果里写恢复指引与**精确的 worker key**；**不自动改会话**，人要么删该 key 让下次起新 worker，要么恢复会话。
- **★通用诊断不含原因**：未归档且有指派的卡在 `ready` 停超一小时会出 `stranded_ready`，它**不携带拒绝原因**——要原因得回看那一趟的 `startFailures`，别拿通用状态当根因。
- **判重**：`startFailures`、`stranded_ready` 0 命中；与 ei-reliability 的失败三态区分：本条讲**同一派发器的三种失败位点与记账归属**（独有 ≥50%），合并保留。
- **提升层**：工作流（失败归因）／工具（dispatch 输出字段）。触发词：before claim、retry budget unchanged、no worker log entry、card comments、worker key、stranded_ready。

## r1420B-3 · 让系统"自己提改进"的四道闸：每日一次、满 5 次跑才审、隐藏分叉只读、定义一改就作废（来源：docs.openclaw.ai `automation/cron-jobs/managing-jobs` 24,522 B，2026-12-18 r1420B 实拉；逐串命中 `Once a day per agent` / `at most once per agent every 24 hours` / `has at least five runs since its last review` / `The review is a hidden fork of the run that just finished` / `read-only tools plus \`exec\` when the automation's tools allow it, never more than the automation could use` / `It can't send messages or change the automation` / `Any change to the automation's definition, including pausing it, drops a pending offer` / `The review itself isn't repeated until the definition changes again`）

- **★频率闸**：每个 agent **每天最多一次**（失败也算一次），**频繁任务不能把审阅成本乘起来**。→ 判据：自我改进必须先有预算上限，否则越勤快的任务越烧钱。
- **★样本闸**：只审"启用中、every/cron、自上次审阅以来 ≥5 次运行、当前版本未被审过、且没有待处理提议"的任务。→ 判据：**样本不足就下改进结论 = 拿一次偶然当规律**。
- **★权限闸（隐藏分叉）**：审阅是刚那次运行的隐藏分叉，只看该次 transcript + 定义 + 近期摘要；用 agent 默认模型；权限**不超过该自动化本身**（只读工具 + 在允许时加 exec）；**不能发消息、不能改配置、不出现在聊天里**。→ 判据：**"评估者"的权限必须 ≤ 被评估者**，否则评审本身成了新风险面。
- **★失效闸**：**任何定义改动（含暂停）都丢弃待处理提议**，且审阅不重复直到定义再次变化。→ 判据：提议绑定版本；改了定义还留着旧建议等于让人按旧地图开车。
- **★产出三选一**：改成脚本（仅当网关真能接受该脚本：工具允许 exec、无条件触发器与父绑定、不因空 scratch 跳过、triggers 未关、允许宿主执行、超时合规）/ 整段替换指令 / 不提。→ 判据：**提议给"可执行的那一种"，不给"理论上更好"的那一种**。
- **判重**：`自动化审阅`、`每日审阅` 全库 0 命中；`wb-max-token-saver` r1233C-1 讲的是"能否固化成脚本的判据"，本条讲**审阅机制的准入、权限与失效条件**，重叠约 35%。
- **提升层**：工作流（自优化回路）/ 可复用Skill。触发词：每日一次审阅、5 次运行门槛、隐藏分叉只读、定义一改作废、三选一产出。

## r1476C-2 · 让 AI 出多个版本再挑一个时，离散档位评分会撞并列：挑选质量有天花板（全文见 references/knowledge-base.md）
## r1477A-1 · 加法评分会把最危险的那个评成第一：先过硬否决门，再谈分数（全文见 references/knowledge-base.md）
## r1477A-2 · 多个评委说"一致"，要分两层看：排序可比、刻度不可比（全文见 references/knowledge-base.md）
## r1478A-3 · 别把"写了计划"当规划发生：测行为对下游结果的敏感度，不测文本里有没有计划（全文见 references/knowledge-base.md）
## r1478B-2 · 别让模型自评信心：怀疑要从外部注入，且只注入到有证据的位置（全文见 references/knowledge-base.md）
## r1479B-2 · 判"这条规则管不管这个动作"要先穷举规则：只有全部规则都被判不适用（全文见 references/knowledge-base.md）
## r1479C-1 · 验证要另开一条"独立推导"通道：自己算出的答案与模型输出做等价判定（全文见 references/knowledge-base.md）
## r1481A-1 · 委派长文档会被"静默改坏"：前沿模型跑完长流程平均改坏 25% 内容（全文见 references/knowledge-base.md）
## r1483A-1 · 验收改按"例外"走：人工只审规格与验证机制的变更（全文见 references/knowledge-base.md）
## r1483A-2 · 评审别只看 diff：轨迹有增益但要看怎么给——全量塞入只在 4/6（全文见 references/knowledge-base.md）
## r1483B-3 · "已修复"不等于修好：55 条修复主张只有 15 条在合并代码里成立（全文见 references/knowledge-base.md）
## r1484B-2 · 评审证据要分三档：已评审 / 未评审 / **未知**，未知不能并进未评审（全文见 references/knowledge-base.md）
## r1496B-1 · 评审清单要"从批评里长出来"：每轮加一条、只合并能加细节的近义项（全文见 references/knowledge-base.md）
## r1511C-1 · 逐工具审批闸门：卡上要给"工具名＋完整参数"，政策版本不能指望卡自带（全文见 references/knowledge-base.md）
## r1517C-2 · 响应动作受检测器类型约束：模式型可"阻断／脱敏／送审"三选（全文见 references/knowledge-base.md）
## r1517C-3 · 每次命中都要能回答"哪条规则、匹配了什么、产生了什么响应（全文见 references/knowledge-base.md）
## r1518A-3 · 复核人只"看得见"才叫复核，否则只是缓冲垫：复核闸自检三问（全文见 references/knowledge-base.md）
## r1518B-1 · 审批点下沉到单个工具：送审包三要素与"驳回必须回传（全文见 references/knowledge-base.md）
## r1519A-1 · 验收清单要能"自己长出来"：域标签 + 两段式判定 +（全文见 references/knowledge-base.md）
## r1520A-1 · 校验只能证明"写进检查的那几条"：trace 全绿不等于答案合格（全文见 references/knowledge-base.md）
## r1521A-1 · 评测分两段：上线前少量样例肉眼比对，上线后指标化大集；修 bug（全文见 references/knowledge-base.md）
## r1523B-1 · 长任务的成败由"错误发现率"决定，不只由单步正确率：成功率近似（全文见 references/knowledge-base.md）
## r1526A-3 · 收尾必须交"后续方向"评审：按对原始请求的相关度分四档（全文见 references/knowledge-base.md）
## r1527B-1 · 回合终局要分三件事：成功标志、异常停止原因、传输丢失不等于完成（全文见 references/knowledge-base.md）
## r1528B-1 · 对抗验证的三段分离：发招的、判负的、改写的各管一段，组合靠乘法（全文见 references/knowledge-base.md）
## r1528B-2 · 判定取最坏值：任一尝试失败即 FAIL 并报失败率，默认一条（全文见 references/knowledge-base.md）
## r1528B-3 · 风险框架打标 + 三类日志分开：每条失败都能回指到一条风险条目和一次（全文见 references/knowledge-base.md）
## r1532B-2 · 覆盖清单只能有一份（全文见 references/knowledge-base.md）
## r1536B-3 · 自动放行的前提是"这次调用能被绑定到一个具体对象"：绑不到就转人审（全文见 references/knowledge-base.md）
## r1542A-1 · 审批门必须站在副作用之前，且"续跑"只执行被批准那一步——前置步骤不重放（全文见 references/knowledge-base.md）
## r1542C-2 · 审批绕过（exec approval bypass）的威胁面在"命令归一化（全文见 references/knowledge-base.md）
## r1543A-1 · 审批门是五道各管一段，插件审批有自己的参数硬上限与"不落库"语义（全文见 references/knowledge-base.md）
## r1546A-2 · 交付前先按端换算格式：表格有四种落地模式，剧透与折叠只有部分端支持（全文见 references/knowledge-base.md）
## r1546C-2 · 收尾与清理的顺序：证据先存、再停服务、最后释放凭据（全文见 references/knowledge-base.md）
## r1548A-2 · 个人助手的十项行为验收清单：假数据、一次一行为、拒绝审批要真的停（全文见 references/knowledge-base.md）
## r1552B-2 · 人工闸门＝"检查点＋恢复"，不是"卡住等"；两种闸门形态决定要不要分支（全文见 references/knowledge-base.md）
## r1556A-3 · 证据要带"已知坏"对照组，且证据本身不构成批准（全文见 references/knowledge-base.md）
## r1557A-1 · 周期性任务的自评闸：跑满 5 次才审、只在有改进时出声、不同意就不改（全文见 references/knowledge-base.md）
## r1558C-1 · "部分完成"是独立结论：已有发现照常可用、未完成任务可续跑（全文见 references/knowledge-base.md）
## r1563A-2 · 变更类操作的"五步契约"：Gather→Mutate→Repair→Pro（全文见 references/knowledge-base.md）
## r1563B-3 · 风险条目的写法：场景自述 + 受影响面 + 影响级别 +（全文见 references/knowledge-base.md）
## r1569B-1 · 门禁只收"原始事实"，不收上游算好的授权结论（全文见 references/knowledge-base.md）
## r1570A-3 · 空集三义：空 deny＝不覆盖、作用域内空 allow＝全拒（全文见 references/knowledge-base.md）
## r1570C-1 · 受限模式（访客）必须"前置条件机器校验、缺一即拒（全文见 references/knowledge-base.md）
## r1570C-3 · 预算闸门是四态机而不是一个上限：正常→降级→排队→拒绝（全文见 references/knowledge-base.md）
## r1571A-1 · 引用是第二条读路径：被准入的人能借"引用"把无权频道的内容灌进上下文（全文见 references/knowledge-base.md）
## r1571A-3 · 第三方 UI 的审批要按"作用域三档"给，且"从哪打开的"决定它有没有资格（全文见 references/knowledge-base.md）
## r1571C-1 · 邀请链接本身就是一次密钥：码比对防替换、不防泄漏（全文见 references/knowledge-base.md）
## r1572A-1 · 跨所有者的 agent 通道：固定检查在前、护栏只判"模糊"、批准只用一次（全文见 references/knowledge-base.md）
## r1573C-2 · allowlist 批准不等于通配授权：递归求值的赋值、旧式算术参数（全文见 references/knowledge-base.md）
## r1578B-3 · 校验强度跟着读的深度走：按需查只验读到的部分，交付/恢复才验全档（全文见 references/knowledge-base.md）
## r1579B-3 · 批量校验是“整批拒绝”语义时，必须能定位到被标记的那一条再重交（全文见 references/knowledge-base.md）
