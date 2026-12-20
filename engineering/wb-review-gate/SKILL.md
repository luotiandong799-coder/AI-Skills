---
name: wb-review-gate
display_name: 独立评审门与改动视图
version: 1.4.8
agent_created: true
module: WB
modules: WB,SI
description: >-
  交付前的"第二双眼睛"两条口径：独立评审器（空工作区、无宿主工具、超时按阶段点名、失败不换引擎）与改动视图（改前改后一致就不产工件、渲染失败仍返视图并带 fileError、多文件先给汇总卡）。
  当要给别人审一份产出、要生成 patch/差异报告、或出现"评审超时但不知道卡在哪""明明没改却生成了文件"时使用。
  触发词：独立评审、autoreview、评审超时、stalled phase、split-review、diff、changed=false、fileError、fileScale。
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

## r1476C-2 · 让 AI 出多个版本再挑一个时，离散档位评分会撞并列：挑选质量有天花板，池子大小要按"满分出现频率"倒推，加严满分门槛比多生成候选更划算（来源：arXiv 2612.10757《Best-of-N Selection with Discrete Judges: Exact Analysis and Rubric Design》，2026-12 提交；2026-12-20 r1476C 实拉摘要；逐串判重 `2612.10757` 0 · `top-score` 0 · `满分频率` 0）

- **原文的机制结论**：现有分析都假设评委给**连续分**，但真实评委常给**离散档位**（1–5 星、优秀/良好/合格），于是**撞并列**、挑选被削弱。作者推导出：期望挑选质量会**趋近一个由"最高档候选的质量"决定的天花板**，收敛速度由**最高档出现的频率**控制；要接近这个天花板，**候选池大小约与"满分频率"成反比**；只有当**最高档很难达到**时，**增加档位数**才有意义。
- **可操作的强结论**：在受控实验里，**只调整"最高档门槛"、不增加评委调用次数**，挑选质量提升 **0.93 个标准差**；真实 LLM 评委上，**评分严格程度改变挑选质量随候选池扩大的增长曲线**，且**把多次提示的结果合并统计会掩盖单次提示层面的差异**。
- **判据（写多稿/多方案挑一个时）**：① 先估**满分频率**：生成 3–5 个候选，看有几个拿到最高档；全都拿满 → 评分太松，挑选等于没做；② 满分频率高时**加严门槛**（把"优秀"的定义写具体：必须含哪几项证据），比多生成 5 个候选便宜；③ 候选池大小按"1 / 满分频率"量级配：满分率 1/5 就要十几二十个候选才稳定挑出好的，满分率 1/2 时加池子收益有限；④ 档位只有 3 档且最高档很好拿时，**增加档位不如收紧定义**；⑤ 不要跨提示平均"最高档频率"——那会掩盖某一条提示其实一个满分都没有。
- **边界**：结论来自离散评委的解析模型与受控实验，0.93 SD 是特定设置下的调整效果；评委本身判断力不足时，加严门槛只会把并列变成全不合格。
- **提升层**：工作流（选稿/选方案的池子-门槛配比）／工具（评分档位设计）。

## r1477A-1 · 加法评分会把最危险的那个评成第一：先过硬否决门，再谈分数（来源：arXiv 2612.28470《PACE-Bench》+ 2612.21360《PostScore》，2026-12 提交；2026-12-20 r1477A 实拉摘要；判重 `PACE-Bench`/`PostScore`/`三值充分性`/`否决门` 全库 0）

- **★总分高和"最危险"可以同时成立**：六个模型三族两代同场，DeepSeek-V4.1-Flash 原始处方分 **89.22**、GPT-5.5 **88.56** 拿最高，但这两个恰恰在**高危场景附了未授权的运动计划**；加上二值安全与合规门（硬安全违例、或缺失必需的单轮动作 ⇒ 直接归零）后，第一名换成 GPT-6.2-sol **87.85**。→ 判据：**多模块加总的分，会被"某一项致命、其余项漂亮"抬到榜首**；只看总分等于把最危险的那个选出来。
- **★否决门要靠逐字引用，否则误杀**：要求判定时**逐字引用原文**，100 个合规对照上误拦降到 **0.0%**。→ 判据：让评委自由判断"是否违规"必然误杀合规稿；让它引用原句，误杀才可查可纠。
- **★"填满了"不等于"分析到位"**：PostScore 在十年事故记录上发现，学习内容会在各字段间迁移，**字段被填只说明有字输入**，任何以"字段是否齐"为代理的指标量的是写作习惯而不是分析质量。→ 判据：验收清单里凡是"有没有写"的项，都不能当质量项用。
- **★可复用的评分结构：维度独立调用 + 三值充分性**：13 维锚定量表分四个支柱（事实/分析/清晰/迁移），**每一维一次独立评委调用**，用**三值充分性门（充分/不足/缺失）**而不是 1–5 分；跨三个评委族 composite 皮尔逊 **r ≥ 0.85**，13 维中 **7 维**达良好一致性，且抗顺序与长度偏置。→ 判据：同一次调用里打十几个分，维度间会互相污染（晕轮效应）；拆成独立调用 + 三值比连续分更稳。
- **操作顺序（写进评审门）**：① 先列 3–5 条一票否决硬项（安全 / 合规 / 必需动作缺失），二值化，命中直接归零、不进总分；② 其余维度逐维独立调用，每维给锚点描述 + 三值充分性；③ 只有过了否决门的分才拿来排序比较，**归零项要在报告里单列，不能用总分盖过**。
- **边界**：否决项必须能被逐字引用定位，否则误杀；维度多时先查维度间相关性，同一个错误被两维重复扣分会把总分压成噪声。
- **提升层**：工作流（评审门的两段式：否决 → 计分）／工具（评分卡结构）／可复用 Skill（评分卡模板）。

## r1477A-2 · 多个评委说"一致"，要分两层看：排序可比、刻度不可比（来源：arXiv 2612.20152《Beyond the AI-Written Paper: Lessons for Responsible Research from an AI-Only Conference Track》，2026-12 提交；2026-12-20 r1477A 实拉摘要；判重 `CNSM 2026`/`agreed on the order`/`刻度不可比` 全库 0）

- **★原话结论：`agreed on the order but not on the scale`**：21 篇投稿、63 条评审，三个 LLM 评审用**同一份 rubric**，结果**名次能对上、分数对不上**。→ 判据：跨评委报"一致"必须分开报**排序一致性**与**分数一致性**；只报一个相关系数会把"排序一致、刻度各异"误读成"评委可靠"。
- **★聚合只做秩，不做均值**：既然刻度不可比，多评委聚合就用**名次/秩**（中位名次、Borda、成对多数），不要平均绝对分——平均绝对分把"手松的评委"变成权重更大的那个。
- **★规则违例只能"任一命中即升级"，不能投票**：63 条评审里，**规则违例只被其中一个评审抓到**。→ 判据：违例类判定用"**or**"不用"多数"，投票必然漏；同理，任一评委标红就直接进人工，不进平均。
- **★静默管线错误不会自己报警**：这次是**人工审计**才发现的。→ 判据：自动化评审链必须留一个**不由评委自己负责**的人工抽查位；"所有评委都说没问题"不构成管线正确的证据。
- **边界**：21 篇样本小，是方向性结论；但"排序一致≠刻度一致"这点与统计上"相关不等于一致"同源，可放心用。
- **提升层**：工作流（多评委聚合口径）／可复用 Skill（评审报告模板：排序一致性、分数一致性、违例命中分列）。

## r1478A-3 · 别把"写了计划"当规划发生：测行为对下游结果的敏感度，不测文本里有没有计划（来源：arXiv 2612.24075《Measurable planning signals rarely govern action in chain-of-thought language agents》，2026-12 提交；2026-12-20 r1478A 实拉摘要；判重 `planning below one-tenth`/`recent-outcome learning`/`规划信号` 全库 0）

- **★CoT 的实际作用主要是"放大近期结果学习"，不是规划**：4 个开源模型、3 个谱系，在漂移的两步决策任务上（CoT 开/关），对**动作序列**拟合动态 HMM：CoT 打破动作重复，主要靠**放大最近一次结果的权重**；**规划占总影响不到 1/10**（原文 `leaving planning below one-tenth of total influence`）。→ 判据：模型"变聪明了"多半是**更听最近一次反馈**，不是更会规划；所以喂给它的反馈质量比让它"多想几步"更值钱。
- **★规划从没主导过任何一种行为模式**：原文 `Planning never leads any behavioural mode`，且在策略冲突试次上**规划只翻转不到 5% 的决策**。→ 判据：在"两种策略打起来"的场景里，别指望它按计划裁决；要靠外部规则/判据强制，而不是靠提示它"请规划"。
- **★内部信号强 ≠ 行为受控**：175 层探针显示 CoT 确实抑制了习惯痕迹、在隐层建立了与历史无关的规划信号，但**信号强度与行为控制不跨架构对应**。→ 判据：不能用"内部/自评指标好看了"当验收证据；同一个指标在不同模型/不同版本上不等价。
- **★可执行的自检：反馈敏感度测试**：想验证"它是不是在按计划走"，就**改一次下游结果**，看下一步动作是否随之改变。只改得动"最近的反馈"，改不动"整体策略"——说明在跑近期结果学习，不在跑计划。→ 用法：① 设计任务时先想清"哪一步的结果会回喂给它"；② 回喂点要选在**决策分叉之后**，否则等于喂噪声；③ 反复重试同一动作时，先怀疑反馈信号，不要加更多"计划"文字。
- **边界**：结论来自两步漂移任务与开源权重模型，长程任务上规划的占比会变；但"用行为敏感度而不是文本判断是否规划"这条判据跨任务成立。
- **提升层**：模型行为认知（CoT 真实作用）／工作流（验收方式：反馈敏感度测试）。

## r1478B-2 · 别让模型自评信心：怀疑要从外部注入，且只注入到有证据的位置（来源：arXiv 2611.31228《Language Models Steer on Injected Uncertainty Tokens, but Fail to Self-Monitor In Situ》，2026-11 提交；2026-12-20 r1478B 实拉摘要；判重 `in-situ monitoring`/`uncertainty token` 全库 0）

- **★"说出信心"不等于"察觉到错"**：4 个开源模型（Qwen2.5-7B / Llama-3.1-8B / Mistral-7B / Phi-4 14.7B），15,200 次数学尝试、隔离 2,017 个推理错误、27,568 条反事实续写：**模型自己报的逐步信心区分不出对错步**，同位置 AUROC 仅 **0.500–0.561（接近随机）**；第一个错误步上的置信仍在 **95.1%–99.9%**，跌幅 ≥10 分的错误在 Llama 上 **<9%**、其余三个模型 **<1.6%**。→ 判据：让模型"逐步报信心"当错误探测器，等于掷硬币；凡是"我很有把握"这类自述，都不能作为验收证据。
- **★从外部注入怀疑，它很会改**：在错误步注入一个低信心标记（10% vs 格式对齐的 95%），下游纠错率在四个模型上一致上升 **+3.7 ~ +22.5 分**（均 p ≤ 0.0022），配合"主动重想"指令最高到 **38.5%**。→ 判据：瓶颈不在修复能力，在**发现错误**。所以工程上要投资"外部发现器"（脚本断言、对账、逐字核对），而不是加一句"请仔细检查"。
- **★怀疑注错位置会砍掉正确推理**：对**本来正确**的步注入怀疑，解答率最多掉 **22.8 分**。→ 判据：外部怀疑必须**指向具体证据**（这行数字对不上、这份引用查不到），不能笼统地说"这里可能有问题"；笼统怀疑的净收益可能为负。
- **★可复用组合（写进复核门）**：① 外部检查器先定位"哪一步可疑"（给出证据，不给形容词）；② 只在该步注入一次强怀疑并要求重想；③ 对未被标记的步**不许顺手改**；④ 改完只复核被标步及其下游，不做全篇重写。
- **边界**：实验是数学推理与开源权重模型，闭源大模型的监测能力可能更强，但"自述信心不可当探测器"这条在 4 个模型上一致成立；注入法成本低但会引入"过度纠正"，需配"改后必须仍满足原判据"的回检。
- **提升层**：工具（外部发现器优先）／工作流（定点注入怀疑 + 限定重写范围）／可复用 Skill（复核门动作序列）。

## r1479B-2 · 判"这条规则管不管这个动作"要先穷举规则：只有全部规则都被判不适用，才允许记"无规则约束"；带规则适用性模型的回答准确率 86.4%/87.3%，直接读原文只有 69.2%/72.5%（来源：arXiv 2612.14628《Which Rules Govern Which Actions: Specification Modeling of Agent Skills》，20 个真实 skill 包 + 静态代码分析/LLM/人工复核三合一，2026-12-20 r1479B 实拉摘要；逐串判重 `2612.14628` 0 · `rule applicability` 0 · `ungoverned` 0）
- **★核心判据**：合规审查不是"读一遍规则看像不像"，而是先建**规则-动作适用性模型**：这条规则管哪些动作、在什么条件下管。**"没规则管"是一个要证明的结论**——必须每条声明规则都被判不适用才能记；否则就是漏审。
- 量化：两个回答模型在人工复核过的模型上 macro 准确率 **86.4% / 87.3%**，同一模型直接读原文只有 **69.2% / 72.5%**——差 16–18 个点，全在"规则沾不沾这个动作"这一步。
- 证据要落到源码：判"适用/不适用"必须带出处（原文条款 + 脚本里的具体行），否则复核无从下手。案例研究里，识别出的规则与补充条款还能支撑对脚本做 TLA+ 建模并查出违反路径。
- **做法（审自己的产出/审别人的 skill 都能用）**：①先列规则清单（编号），再列动作清单；②对每个动作逐条判"适用/不适用"，每格写一句依据；③**只有整列表都是"不适用"**才能写"无约束"；④判完回头看有没有动作一格都没填——那是漏审，不是自由。
- 全文 `references/r1479B-2_规则适用性穷举审查.md`
- **提升层**：工作流（合规审查流程）/ 可复用 Skill（审查清单）

## r1479C-1 · 验证要另开一条"独立推导"通道：自己算出的答案与模型输出做等价判定，判不了就弃权（来源：arXiv 2611.33078《FOL-Proof: Verifying LLM Text-to-Logic Translations via Deterministic Semantics》，2026-12 提交，2026-12-20 r1479C 实拉 abs 摘要）

- **★别用第二个模型审第一个模型，要自己算一遍**：FOL-Proof 先用确定性语义分析（English Resource Grammar + Minimal Recursion Semantics）独立生成一批候选解读，再用 SMT 求解器逐条判定"模型给出的公式是否与某个候选逻辑等价"——等价则放行，不等价则拒绝，并可选地回喂模型修复。**验证答案由验证方自己推导，不是再让模型复述一遍**。
- **★三态而非两态，且保守方向写明**：搜索不完整、构造不支持、判定不结论，一律**弃权（abstention）而不是误拒（false rejection）**。→ 判据：审查闸的输出要允许"未能验证"，并且这个状态不能被当成"通过"，也不能被当成"不通过"。
- **结果口径**：ProofWriter / RuleTaker / PrOntoQA 与新增对抗集 LongFaithCheck 上取得**近完美的选择性准确率**，而直接 LLM judge 与 round-trip 基线**明显更差**（摘要未给具体数字，只核到定性表述）。
- **★round-trip 不算独立验证**：把输出翻回去再比对，用的是同一类模型误差，属同源复核。
- **判重**：`2611.33078` / `FOL-Proof` / `semantic firewall` 全库 0；与 `r1471C-2`（评委降级为顾问）重叠约 45%，独有增量是**独立推导候选集 + 求解器等价判定 + 不可判定弃权**。
- **提升层**：工作流（三态审查闸）/ 可复用 Skill（独立推导核对清单）。触发词：独立推导、等价判定、语义防火墙、不可判定弃权、round-trip 不算验证。

## r1481A-1 · 委派长文档会被"静默改坏"：前沿模型跑完长流程平均改坏 25% 内容，加工具能力也救不了（来源：arXiv 2604.15597《LLMs Corrupt Your Documents When You Delegate》，DELEGATE-52 覆盖 52 个专业领域、19 个 LLM；2026-12-20 r1481A 实拉 abs；双键判重 `2604.15597` 0 · `DELEGATE-52` 0）

- **★结论**：把一份文档交给模型连续改（coding、晶体学、乐谱等 52 个领域），到流程结束前沿模型（Gemini 3.1 Pro、Claude 4.6 Opus、GPT 5.4）**平均改坏 25% 的内容**，其余模型更差。
- **★工具不是解药**：加 agentic 工具（文件操作/编辑器）**并不提升**该基准成绩——"会用工具"不等于"不乱改"。
- **★越长的越糟**：文档体积变大、交互轮次变长、上下文中混入干扰文件，劣化都加剧。
- **★错误形态**：不是大面积崩，而是**稀疏但严重、且静默**——单点看每处都像小改，累积到结束才暴露。
- **★判据**（交付前必做）：① 保留原稿副本，交付时做**逐段比对**而不是抽查；② 长流程设多点快照，定位第一次劣化发生在哪一步；③ 别把无关文件一起塞进上下文（干扰文件会放大劣化）；④ 验收看"未要求改动的地方是否一字未动"，与"要求的地方是否改对"同等重要。
- **提升层**：工作流（委派交付门）／可复用 Skill（篡改扫描清单）。
