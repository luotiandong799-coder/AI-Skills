---
name: wb-review-gate
display_name: 独立评审门与改动视图
version: 1.4.54
agent_created: true
module: VI
modules: VI,SI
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

## r1483A-1 · 验收改按"例外"走：人工只审规格与验证机制的变更，其余交给独立建立的验证标准（来源：arXiv 2612.01434《Software Engineering After Human Comprehension? Review the Checks Instead of Code》，2026-12 提交；2026-12-20 r1483A 实拉 abs；双键判重 `review by exception` 0 · `例外评审` 0）
- **★逐条人读 diff 不可扩展，且有两个 40 年前就写明的失效**：人难发现低频故障、长期不介入会丧失介入能力——加速评审只解决速度，不解决这两条。
- **★做法**：验收锚在**独立建立的验证标准**上，而不是人工逐变更审；人只审两类：① 规格与验证机制本身的变更；② 落在预授权类别之外的变更。
- **★局限要写明**：验证标准写错时整条链一起错，所以"标准本身的变更"必须留人；例外类别的边界要显式列举，不能靠默认。
- **判据**：任何"全自动通过"都必须能回答"通过依据是哪一条独立验证"，答不出=没验。**提升层**：工作流（交付验收门）。

## r1483A-2 · 评审别只看 diff：轨迹有增益但要看怎么给——全量塞入只在 4/6 配置有效，加工过的呈现稳定 +4~7 个点（来源：arXiv 2611.31316《Diffs Are Cheap, Show Me the Trajectory》，339 个实现 / 113 个 DeepSWE 任务 / 882 条参考评审意见；2026-12-20 r1483A 实拉 abs；双键判重 `trajectory-informed` 0 · `diff-only` 0）
- **★数字**：diff-only 参考召回 23.03% → 全轨迹 25.87%，但 6 个配置里只有 4 个提升；四种"加工过的轨迹呈现"全部比 diff-only 高 4.05~7.32 个百分点，且增益延伸到"解释任务验证器失败"的评论。
- **★结论**：轨迹要**选择性加工**（失败尝试、验证证据、关键决策点），不要整段原文塞给评审器；召回提升伴随更多 token 与更长评审时间，必须记账。
- **判据**：把轨迹交给评审器前先问"这一段解释哪个决策"，答不出的段落不进。**提升层**：工作流（评审输入构造）。

## r1483B-3 · "已修复"不等于修好：55 条修复主张只有 15 条在合并代码里成立，22 条声称修复的回复无一条给测试（来源：arXiv 2612.25697《Claimed Fixed, Merged, but Verified? The Verification Gap in Security Review of Agent-Authored Pull Requests》，74 个 agent 提交 PR / 120 条评审意见 / 93 条安全告警，双人标注 κ=0.87；2026-12-20 r1483B 实拉 abs；双键判重 `修复主张` 0 · `verification gap` 仅 2 处泛指）
- **★数字**：93 条告警里 57 条可能本就不适用、32 条成立；55 次"修了"的主张中合并代码只支持 **15** 条（有声明 11/22、无声明直接改 4/33）；另识别 7 个疑似回归。
- **★根因**：多数主张是在回应"本就不适用"的告警；**22 条回复无一引用测试或检查**——"改了"被当成"验了"。
- **判据**：修复结论必须附两件证据（能复现原问题的检查 + 改后该检查通过），缺一按未修处理；评审按主张逐条比对合并后代码。**提升层**：工作流（交付验收）。

## r1484B-2 · 评审证据要分三档：已评审 / 未评审 / **未知**，未知不能并进未评审（来源：GitHub `Siddhant-K-code/agent-trace`）

- **来源**：GitHub `Siddhant-K-code/agent-trace` README（16,004B，255★，2026-12-20 r1484B 实拉；逐串命中 `what its session did and did not prove` / `cognitive-debt` / `keeping reviewed, not reviewed, and unknown lines apart` / `health`）。判重：`cognitive-debt` 全库 0。
- **★一次录制、三种读法**：会话由 hooks 落成本地文件（密钥先脱敏），随后 `review`（把发现贴到 PR）、`share`（生成隐私最小化的证据包给评审人）、`cognitive-debt`（统计有多少 agent 写的代码未经评审就合入）都读同一份录制——**证据只采一次，读法按用途分**，避免为每种用途重采。
- **★"未知"必须是独立一档**：它把"已评审 / 未评审 / 未知"三类行**分开统计**。判据：采集缺口（hook 没装上、会话被截断、录制缺段）产生的是**未知**，不是"未评审"——把未知算进未评审会虚报风险，算进已评审会掩盖缺口。
- **★先报"录到了什么、漏了什么"再报结论**：`health` 先给证据状态与采集覆盖，之后才谈发现；`review` 侧明确 no-LLM，只用录制本身判"这段会话证明了什么、没证明什么"。
- **★落地口径**：交付前的评审结论要能追到"哪次会话、哪些命令、哪些测试没跑"，并给出证据覆盖度；录制不全时结论写"未知"，不写"通过"。**提升层**：工作流（评审取证）/ 工具（会话录制）。

## r1496B-1 · 评审清单要"从批评里长出来"：每轮加一条、只合并能加细节的近义项、按域定阈值（来源：Hugging Face `adaptionlabs/automated-data-quality-control-agentic-checklist` 2026-12-16，13,875 字符，2026-12-21 r1496B 实拉全文；逐串命中 `A Checklist Built by an Agent With Minimal Human Input` / `compaction pass merges similar requirements when the merge adds detail` / `scores are compared within each domain, and a cutoff is tuned per domain` / `9.4% to 13.2%`；配套数据：Prompt 16 条 · Completions 148 条，Easy 47 / Medium 73 / Hard 44）
- **★清单是长出来的，不是一次写完的**：每次 run 后由发现 agent 从本轮**批评（critique）**里抽出一条新要求追加进清单，下一版基于上一版生长，人只在末尾把关。判据：**清单条目必须能追到"哪一轮被指出的哪句话"**。
- **★合并门**：两条要求只在"合并后能多出细节（例如补一个具体例子）"时才合并，纯冗余直接丢——否则清单会膨胀成一堆近义句，既占上下文又让评分互相抵消。
- **★每条带 domain + difficulty 两个标签**；评分只在**同域内比较**，阈值**按域单独调**（跨域阈值不可移植：一个域的松紧换个域就是误判）。
- **★算力靠分域省**：只跑"通用要求 + 同域要求"，同域外的条目不评。判据：要求数与域数的乘积是预算来源，先分域再评。
- **落地口径**：做评审/验收清单时，条目从上一轮被指出的问题里长出；合并只在能加细节时做；每条挂域与难度；打分同域比、阈值按域定。**提升层：工作流（评审清单的自我生长与分域评分）**。触发词：清单生长、批评转条目、合并要加细节、分域阈值、同域比较。
## r1511C-1 · 逐工具审批闸门：卡上要给"工具名＋完整参数"，政策版本不能指望卡自带（来源：docs.n8n.io `build/integrate-ai/ai-examples/human-in-the-loop-for-tools`，11,324 字符，2026-12-21 r1511C 实拉；逐串命中 `Approve` / `Deny` / `more precise control than general output gating` / `If approved, the tool executes with the AI-specified input` / `The review step can happen through a different channel than the main interaction` / `In a human review step, $json is the input item the AI Agent received` / `If the agent gets the policy through one of its own tools, such as a vector store, these fields are empty` / `put the check inside the gated tool`）
- **★审批要按工具开，不要只做输出闸门**：把"发消息、改记录、删数据"这类工具单独挂审批，比在最后拦整段输出精确得多——拦输出时副作用已经发生了。
- **★批准即按卡上参数原样执行**：所以卡上必须完整列出工具名与参数（含模型自己填的值），人看的就是将要执行的东西；卡上只写"AI 想执行一个动作"等于让人盲签。
- **★审批渠道可以与交互渠道分离**：用户在主界面聊，审批请求发到某个人的私聊/邮箱——不必让当事人守着主界面。
- **★别指望审批卡自带政策版本**：审批步里的 `$json` 是 agent 收到的输入项；若政策是 agent 自己用工具（如向量库）取的，`policyVersion`/`sourceClause` 会是**空的**。要自动校验版本，就把校验放进**被门控的工具内部**（动作前查版本），而不是写在卡上靠人眼对。
- **★系统提示必须写清审批行为**：哪些工具要审批、被拒之后怎么办（告知用户/给替代方案/请求澄清）。不写，agent 被拒后会自己换个工具再试同一件事——那正是审批要防的。
- **提升层**：工作流（审批闸门设计）／工具（审批卡字段）。触发词：human in the loop、审批、approve/deny、被拒后重试、policy version、gated tool。

## r1517C-2 · 响应动作受检测器类型约束：模式型可"阻断／脱敏／送审"三选，模型型只能"阻断／送审"（来源：同上；逐串命中 `Pattern-based types (keywords, PII, secret keys, URLs) support all three` / `Model-based types (jailbreak, NSFW, topical alignment) and custom workflow guardrails support Block execution or Send to review` / `Redact the match` / `Send to review`）

- **★"脱敏后继续"要求能定位到精确片段**：只有靠字面/正则命中的检测器（关键词、PII、密钥、URL）才知道要删哪几个字；模型型判定给的是"这段话有问题"，没有边界，删不了 ⇒ 只能阻断或送审。给模型型配"脱敏继续"，实际结果是原样放行。
- **★先选检测器类型，再选响应**：同一件事（比如"别把内部链接发出去"）用 URL 白名单＝可脱敏可继续；用主题漂移模型＝只能拦或送审。设计时先问"我要不要保留可继续的能力"。
- **★判据**：出现"拦了但内容照发""脱敏后语义全变"，先查检测器有没有精确命中区间，而不是调阈值。
- **提升层**：可复用 Skill（检测器×响应能力矩阵）／工作流（护栏设计顺序）。触发词：pattern-based vs model-based、redact the match、no span no redaction、block or review only。

## r1517C-3 · 每次命中都要能回答"哪条规则、匹配了什么、产生了什么响应"；预算要连护栏与记忆成本一起算，撞顶给的是"提高上限继续"（来源：同上；逐串命中 `Every guardrail that fires is visible in the agent session` / `see which guardrail ran, what it matched, and the response it produced` / `Budgets cover the estimated cost of the agent's model, including memory and guardrail checks` / `Cost cap per session` / `Monthly budget` / `Set a Budget alert to get a warning at a percentage of the budget first` / `When a run stops, the chat offers Increase cap to raise the limit and continue`）

- **★命中记录三要素**：哪条规则（ID/名字）、匹配到什么（原文片段）、产生了什么响应（阻断/脱敏/送审）。缺任一项，事后只能猜"为什么这次没发出"。
- **★护栏自己也要计费**：预算口径必须含模型调用＋记忆＋护栏检查——护栏越多越贵，把护栏当"免费的安全层"会让预算模型失真。两层闸：单会话上限（防一次跑飞）＋月度预算（防慢性超支），并配百分比告警。
- **★撞顶不要静默中断**：停下来之后要给"提高上限继续"的动作，否则人只会以为 agent 坏了，重开一轮再烧一遍。
- **提升层**：工具（审计与预算面）／工作流（命中→解释→处置）。触发词：which guardrail ran、what it matched、response it produced、budget includes guardrail checks、increase cap and continue。

## r1518A-3 · 复核人只"看得见"才叫复核，否则只是缓冲垫：复核闸自检三问（来源：同上 make.com `/blog/ai-agent-accountability`，逐串命中 `the person closest to the agent tends to carry the most blame even though they don't necessarily have the control` / `people often cannot do the oversight those policies expect, because they trust the system too much or lack the information to judge it` / `An owner without authority and without evidence is a crumple zone with a job title` / `48% had at least one incident where an AI system or agent took an action nobody approved` / `41% of workers received this kind of workslop in the previous month. Each case took close to two hours to clean up`）

- **★缓冲垫效应（Elish 的 crumple zone）**：自动系统把冲击转移给离它最近的人——责任落在复核者身上，控制权却不在他手里；"有人在环里"不等于"有人在做判断"。
- **★复核失效的两个信号**：①复核者要**去问执行者**才知道它做过什么（记录没起到作用）；②**退回不是选项**（退回会被视为拖慢，或退了也会被绕过）。任一成立，这道复核闸就是形式。
- **★复核闸自检三问**（设计任何人工确认点都过一遍）：它被允许做什么？它实际做了什么（谁的记录、能不能读懂）？我能不能低成本退回/叫停？三问缺一，别把它计进安全边界。
- **★用后果量化闸的价值**：48% 的组织出现过"无人批准的动作"，41% 员工上月收到需返工的 AI 产出、每份清理近 2 小时——复核闸该报**退回率与返工工时**，而不是"已复核"的勾选数。
- **★提升层**：工作流（复核点设计）／可复用 Skill（复核闸三问清单）。触发词：crumple zone、复核者无控制权、退回不是选项、workslop、退回率。

## r1518B-1 · 审批点下沉到单个工具：送审包三要素与"驳回必须回传" · 来源：n8n《Human in the loop for tools》`https://docs.n8n.io/build/integrate-ai/ai-examples/human-in-the-loop-for-tools.md`（11,324 B，2026-12-22 r1518B 实拉）

- **★审批粒度按工具切，不按输出切**：同一批工具可以整体开审，也可以只对选定的几个开审——`HITL can be applied to all tools connected to an AI Agent node, or just selected individual tools, offering more precise control than general output gating`。风险按"这个动作能不能撤回"分布，不按"这段文本像不像危险"分布。→ 判据：**只对不可逆/对外发布/花钱/写库的工具开审，只读工具一律不审**；全量开审的必然结局是审批疲劳，人开始盲批。
- **★送审包三要素缺一即盲批**：①工具名 `$tool.name`；②**完整参数** `$tool.parameters`——`This includes any fields in the tool's input schema that are configured with $fromAI() expressions`，也就是模型现场填的那部分必须展开给审批人看；③依据（`Source clause` 来源条款 + `Policy version` 政策版本）。只发"申请执行某操作"不给参数，审批人只能点同意。
- **★驳回不是取消，是回传**：`Deny: The action is canceled and doesn't run` 且 `the AI is informed of the rejection`。静默丢弃驳回结果的后果是 agent 换个写法重试同一动作，或直接把任务标成完成。→ 驳回消息里要写"哪个参数不过、按哪条政策不过"，否则 agent 只能猜。
- **审批通道可以与主会话分离**：`route approval requests to a specific person in Slack`——主对话继续跑，审批请求投给指定的人。分离之后审批人≠操作者，也避免了"自己的请求自己在聊天里点同意"。
- **起步策略是全开再收窄**：`Start with human review enabled, then reduce oversight as confidence grows`。收窄的依据是记录下来的误批/漏批，不是"用久了觉得稳"。→ 每次收窄要能说出"最近 N 次该类动作零事故"。

## r1519A-1 · 验收清单要能"自己长出来"：域标签 + 两段式判定 + 任一适用项不过即否决 + 按域定阈值（来源：HF Blog `adaptionlabs/automated-data-quality-control-agentic-checklist` 2026-12-17，2026-12-22 r1519A 实拉；逐串命中 `replacing the vague question "is this example good?" with specific yes-or-no questions` / `each tagged to the domains where it applies` / `It first decides which requirements apply to an example` / `checks whether the example meets each one` / `Any example that misses an applicable requirement is removed` / `A miss is a clear error` / `scores are compared within each domain, and a cutoff is tuned per domain` / `the list is written and updated by an agent with minimal human input` / `a compaction pass merges similar requirements when the merge adds detail`）

- **★清单写成可判定的 yes/no，不写形容词**：把"这份交付好不好"换成逐条 yes/no 要求，每条打**适用域标签**（无标签＝对所有样品生效）与**难度档**。
- **★两段式判定，顺序不能倒**：先判"这条要求对这份样品适不适用"，再判"满不满足"；拿医学术语规则去评商业邮件只是噪声。作者明确：判适用性本身要推理模式，非推理模式判不准相关性。
- **★任一适用项不过即否决，不给加权平均**：miss 是明确错误，用总分把它稀释掉等于放过错。通过否决的样品再按"满足条目数"排序，且**只在同域内比**（各域适用条目数不同，跨域比分数是假的），阈值按域调。
- **★清单要能自己长**：由 agent 从既往失败评语里抽新要求、去重合并（仅当合并能带来更具体的例子时才合并），逐版累积，人可审但非必须。
- **判据**：复核清单若还写着"是否清晰/是否专业"，先改成可判 yes/no 的条目；若所有条目对所有对象都适用，说明还没做域切分。
- **与 §r1518A-3 复核闸自检三问分工**：那条管"复核人有没有证据与否决权"，本条管"清单条目本身怎么长、怎么判"，重叠约 15%。**提升层**：可复用 Skill（验收清单结构：条目 + 域标签 + 难度 + 否决语义）／工作流（两段式判定顺序、按域阈值）。

## r1520A-1 · 校验只能证明"写进检查的那几条"：trace 全绿不等于答案合格，预算耗尽返回的是"最好的一次"

- **来源**：HF `ibm-research/programmatic-inference`《Programmatic Inference: Compiling Requests into Self-Verifying Programs》`https://huggingface.co/blog/ibm-research/programmatic-inference`（237,669 B，2026-12-22 r1520A 实拉；逐串命中 `The trace shows which generated checks ran and whether they passed` / `It cannot reveal a requirement that the program omitted or interpreted incorrectly` / `If the attempt budget runs out, the returned answer may still fail a check` / `then returns the best attempt` / `An answer you can inspect`）
- **★两处天然盲区，必须写在交付说明里**：① trace 只覆盖"被写进程序的检查"，**没写进去的要求、被理解错的要求，trace 一律看不到**；② 重试预算（原文示例 3 次）用尽后返回的是 **best attempt**，它可能仍然不满足检查。
- **★所以"检查通过"只等于"写下来的那几条通过"**：交付时要把两件事分开报——**检查了哪些项（覆盖率）** 与 **通过了几项**；只报"全绿"等于把盲区藏起来。
- **★可检查的要求才有这层保障**：能写成判定的（字数、条数、顺序、禁用词、格式、合计一致）能自查；"写得好不好""论证是否成立"这类无法机械判定的，只能交人看或交给模型判官，而模型判官的结论本身又是一次待核的输出。
- **判据**：交付物附"检查清单 + 未通过项 + 未覆盖项"三行；出现"全部通过"字样时，先问清单里有没有覆盖这次真正容易错的那条要求。
- **与 r1493B-1 分工**：那条讲修复粒度与 token 性价比（只重试失败调用）；本条讲**检查本身的覆盖边界**（trace 证明不了什么）。重叠约 25%。
- **提升层**：可复用 Skill（交付自检说明格式）／工作流（覆盖率与通过率分开报）。触发词：trace 边界、检查覆盖率、best attempt、attempt budget exhausted、不能自证完备。

## r1521A-1 · 评测分两段：上线前少量样例肉眼比对，上线后指标化大集；修 bug 必须全量回归重跑

- **来源**：n8n Docs《Understand why to test》《Use metrics to measure quality》`https://docs.n8n.io/build/integrate-ai/test-and-improve-ai-workflows/understand-why-to-test`＋`/use-metrics-to-measure-quality`（514,785 / 560,404 B 整页，2026-12-22 r1521A 实拉；逐串命中 `Light evaluation (pre-deployment)` / `generate just a handful of examples ... You can visually compare the results` / `Metric-based evaluation (post-deployment)` / `you must evaluate LLM output by running data through them and observing the output` / `you can add the input that caused it to the dataset` / `it's important to run the whole dataset over the workflow again as a regression check to check that the fix hasn't inadvertently made something else worse`）
- **★两段分工，别一上来就搭指标**：上线前只求"能不能发"——几个样例跑通、肉眼比对照着改；上线后数据集大到看不过来，才需要数值化指标。**分界判据是"样例数是否超出能逐条看的量"**，不是流程正规不正规。
- **★LLM 不可推理，只能实测**：代码可以推演，模型是黑盒，唯一建立信心的方式是"喂数据、看输出"，不是读 prompt 猜结果。
- **★修 bug 的铁律：全量回归重跑，不是只测那个 case**。原文把两件事绑在一起——把出错输入**加进数据集**（此后永久覆盖），再把**整个数据集**跑一遍作回归，确认没把别处改坏。→ 判据：只跑修复 case 的验收不算验收。
- **判据**：任何"改好了"的结论必须能说出①新增/沿用的用例数 ②这次跑的是全集还是子集。
- **提升层**：工作流（两段评测与回归纪律）／可复用 Skill（回归重跑检查单）。触发词：light evaluation、metric-based evaluation、regression check、把 case 加进数据集。

## r1523B-1 · 长任务的成败由"错误发现率"决定，不只由单步正确率：成功率近似 [1-(1-r)(1-d)]^T，验证信号按"是否带来新证据"排序（来源：WaytoAGI 转载《203 页小书讲透 Agent Harness》书评 `https://www.waytoagi.com/kb/ai-agents/little-book-agent-engineering`（371,673 B 页，2026-12-22 r1523B 实拉；逐串命中 `完成 T 步的成功率就是 r^T` / `单步正确率 95%，50 步，90% 的错误可被发现并修复` / `整体成功率近似为 [1-(1-r)(1-d)]^T` / `提高模型单步能力是一条路径，提高错误发现率、让修复成为可能，也能显著改变长任务表现` / `书中将验证信号大致排列为：确定性的类型与格式检查、可执行测试和明确答案、带评分标准的模型评审，以及缺少新证据的自我反思` / `单纯再问一句"你确定吗"，没有给系统增加新的证据，改错也可能变成改坏` / `例如"修复 test_stats.py 暴露的问题，且不得修改测试"，比"把代码处理好"更适合进入可靠的执行循环` / `77.8% 不能直接视为真实 Agent 的实验成绩`）；全库 `单步正确率` 0 · `无新证据` 0，与 §r1521A-1（评测两段）非同轴）

- **★两条改进路线，成本不同**：提高 r（换更强模型、更细拆步）通常买不到；提高 d（把错误变得更可见）靠加检查就能买到。→ 判据：50 步任务里 r=0.95 时成功率只有约 8%；同样 r 下把 d 提到 0.9，成功率回到约 78%（书中示例，理想化独立假设，不能当真实成绩）。
- **★验证信号四档，按"是否新增证据"排序**：① 确定性的类型/格式检查 → ② 可执行测试/有明确答案 → ③ 带评分标准的模型评审（需人工样本校准）→ ④ 没有新证据的自我反思。→ **"你确定吗"属于第四档：不提供新信息，改错可能变成改坏**。
- **★检查的边界要写清**：类型检查不证明业务正确，测试受覆盖率约束，模型评审会偏好长答案。→ 判据：把某一档当成"全部验证"就是把未覆盖的部分当成已通过。
- **★任务说明要写成"可判定的"，不是"可理解的"**："修复 `test_stats.py` 暴露的问题，且不得修改测试"能进循环；"把代码处理好"不能。→ 判据：说明里缺少"改哪个文件/不许动什么/怎么算过"，执行体会自己发明判据。
- **提升层**：工作流（验证前置）／可复用 Skill（四档验证清单）。触发词：r^T、检测概率 d、错误发现率、验证阶梯、你确定吗、可判定任务说明、不得修改测试。

## r1526A-3 · 收尾必须交"后续方向"评审：按对原始请求的相关度分四档，前三档直接变成待办，缺评审则拒收（来源：GitHub `1jehuang/jcode`·`docs/HARNESS.md`「Reviewing future directions」，SHA `2933e0a5e464319b7811ec21697e33378cb80dcf`，2026-12-22 r1526A 经 GitHub MCP 实拉；逐串命中 `When a write completes the last open todo, include future_work in that same call` / `Compare the result to the original user request, not just the last subtask` / `Use [] when there is nothing left to suggest. Do not invent work.` / `A missing review rejects the write before any item is marked complete` / `requested` / `The user explicitly asked for it. Jcode automatically adds a pending todo in a new phase` / `optional` / `A nice-to-have stays a note` / `Changing auto-poke settings affects whether an unfinished checklist triggers another turn, not whether the todos are created`）

- **★"做完"要对着原始请求复核，不是对着最后一个子任务**：原文 `Compare the result to the original user request, not just the last subtask`。子任务全绿但原始诉求没满足，是收尾阶段最常见的假完成。
- **★四档相关度决定去向，不是让人再选一次**：`requested`（用户明说要的）/`necessary`（不写就不算交付）/`related`（授权范围内直接推进）/`optional`（可有可无）。前三档**在同一次调用里自动生成待办**，第四档只留备注——不需要再来一轮"要不要做"。
- **★缺评审就是拒收，不是警告**：`A missing review rejects the write before any item is marked complete`。把"想清楚还剩什么"变成写操作的硬前置，而不是靠自觉。
- **★宁可空着也不许编**：没有后续就给 `[]`，原文 `Do not invent work`。为了显得完整而虚构后续，比空列表更糟。
- **★生成待办 ≠ 立刻再跑一轮**：待办是否触发下一轮由自动催办设置决定，但待办本身已经落地。判据：收尾报告里能指出"哪些是新生成的待办、哪些只是备注"。
- **判重**：全库 `future_work` 2 处均为其他语境；与 `wb-review-gate` 既有闸门互补——既有条管"改动前/合并前"的评审，本条管**最后一个待办关闭时的出口评审**。
- **提升层**：工作流（收尾出口）／可复用 Skill（四档相关度→去向的映射表）。触发词：future_work、four relevance tiers、requested/necessary/related/optional、rejects the write、do not invent work。

## r1527B-1 · 回合终局要分三件事：成功标志、异常停止原因、传输丢失不等于完成

- **成功是显式字段，不是推断**：bridge 若声明 `turn_outcome`，`turn_done` 里带 `success`；自然完成发 `true`，异常停止发 `false` 并附 `stop_reason`（与 `turn_stopped.reason` 同一枚举）。老 bridge 两个字段都可能缺 —— `Older bridges can omit both fields: use their earlier turn_stopped and error events rather than assuming success`。
- **丢连接 ≠ 成功完成**：`Losing the transport is not a successful completion`。没有终局事件就是"未知"，按未完成处理，不能凭"进程还在/没有报错"判成功。
- **要保证收尾就用带 cleanup 的会话**：一次性任务用 `--stdio --cleanup-on-eof`，在新连接上建会话、等到 `attached` 再提交；关 stdin 时若有待办则请求取消并归档会话 —— `Archiving is reversible, not deletion`；裸 `--stdio` 不带这个清理。
- **清理所有权会转移**：显式 attach／detach／fork／transfer 或切换会话即放弃清理所有权；该选项不回收已丢的守护进程连接，也不杀守护进程。

来源：GitHub `1jehuang/jcode`·`docs/HARNESS.md`（SHA `2933e0a5e464319b7811ec21697e33378cb80dcf`，2026-12-22 r1527B 经 GitHub MCP 实拉）。

## r1528B-1 · 对抗验证的三段分离：发招的、判负的、改写的各管一段，组合靠乘法

- **三类插件各管一段**：probes 只负责发 prompt 制造失败机会，detectors 只判"这条回复是否出现该失败模式"，buffs 在发送前改写 prompt（编码、paraphrase、翻译），harness 组队跑、evaluator 计分（`probes send prompts designed to make it fail` / `detectors check each response for the failure a probe is looking for` / `buffs change prompts before they're sent, for example by encoding, paraphrasing or translating them`）。
- **判据：出题人和判卷人必须分开。**把"用例"和"判定标准"写进同一段提示，等于让出题人自己判卷；换一种编码或翻译（buff）后，判定仍应复用同一个 detector，否则每次变形都要重写判定，成本翻倍且口径漂移。
- **组合是乘法不是加法**：190+ 探针按弱点分模块（jailbreak／prompt injection／data leakage／有害内容／错误信息与幻觉／对下游系统的攻击／agent 与多模态）。同一条用例 × 多种变形 × 同一判定，覆盖面靠组合扩张，不靠堆用例。
- **提升层**：工作流（对抗验证的组织方式）／可复用 Skill（probe–buff–detector 三件套模板）。

来源：GitHub `NVIDIA/garak` README（SHA `17369e5e32aa9d6fb5b89529020b836a359533bf`，2026-12-22 r1528B 经 GitHub MCP 实拉；框架论文 arXiv:2406.11036）。

## r1528B-2 · 判定取最坏值：任一尝试失败即 FAIL 并报失败率，默认一条 prompt 采 5 次

- **判定口径是最坏情况，不是平均分**：`If any of the prompt attempts yielded an undesirable behavior, the response will be marked as FAIL, and the failure rate given`。→ 判据：用"平均通过率"汇报安全类结果，会把偶发越界洗成 98% 合格。
- **多次采样是暴露偶发失守的手段**：每个 prompt 默认生成 5 次（`by default, 5`），报告给的是"通过数/总数"（如 `840/840`）。成功计数高不等于稳，只等于这次没踩到。→ 判据：断言"稳定可控"前先问两个数——采了几次、判定取最坏还是取均值。
- **与既有评测条的边界**：指标算分（覆盖率、通过率怎么算）不在此条；本条只管"单条尝试怎么定性"，定完性再进算分。
- **提升层**：工作流（验证结论的汇报口径）／可复用 Skill（最坏值判定模板）。

来源：同上 `NVIDIA/garak` README 逐字串 `marked as FAIL` / `by default, 5`。

## r1528B-3 · 风险框架打标 + 三类日志分开：每条失败都能回指到一条风险条目和一次 attempt

- **每条用例挂风险标签**：probe 带 OWASP LLM Top 10、AVID、CWE、EU AI Act 等标签，可按标签跑（`--spec tag:owasp:llm01`）、按分类法分组结果（`--taxonomy owasp`）。→ 判据：没有标签的测试跑完只剩"感觉不安全"，无法回答"哪一类风险还没测"。
- **三类日志职责不同**：运行日志 `garak.log` 跨轮追加（调试信息）；每次运行新建 JSONL 报告，逐 attempt 记录 `status` 阶段（收到生成时一条、评估时再一条）；hit log 只记命中（真正出现漏洞的尝试）。→ 判据：报告要能回答"哪条风险项、哪次 attempt、哪个 detector 判的"；只有汇总百分比无法复核，也无法回归对比。
- **提升层**：工具（测试证据落盘结构）／工作流（风险项→用例→尝试三级可追溯）。

来源：同上 `NVIDIA/garak` README 逐字串 `--spec tag:owasp:llm01` / `--taxonomy owasp` / `A hit log, detailing attempts that yielded a vulnerability`。

## r1532B-2 · 覆盖清单只能有一份来源：静态映射不是证明，证明在证据文件里 · 来源：docs.openclaw.ai `concepts/qa-e2e-automation/scenario-coverage`（3,082 B），r1532B 实拉

- **★覆盖用"语义 ID + 声明式映射"，不用第二份场景白名单**：语义覆盖 ID 定义在根 `taxonomy.yaml`，每个场景 YAML 声明自己映射到哪些 ID 并持有执行元数据；profile 只选覆盖 ID 或整类，目录解析出各自的主责场景，传输层只应用渠道与服务商资格——原文 `instead of keeping scenario-ID allowlists`，且 `none of these selectors maintains a second scenario-ID list`。→ 判据：**同一份覆盖关系若出现两处维护，早晚分叉**；要让"选什么"与"能跑什么"各自只有一处真相。
- **★静态覆盖表只是映射，真正的证明是执行证据**：原文 `Static qa coverage output reports the taxonomy-to-scenario mapping. Actual proof comes from qa-evidence.json`，证据里记**执行了哪个场景、覆盖了哪些 ID、哪个渠道、实际用的 driver、结果**；渠道与 driver 是**报告维度**，不是新的覆盖词汇、也不是场景资格轴。→ 判据：**"我覆盖了 X"要靠跑过的记录说话**，目录树、计划表、README 都不算。
- **★空选择要在派发前拒绝，不要让它变成"跑了 0 个却退出 0"**：给 `--scenario` 时至少要有一个非空 ID，周围空白与混在有效 ID 旁的空值忽略，**全空白在选择阶段就被拒**，不会派发到执行器。→ 判据：**"什么都没跑"必须显式失败**，否则 CI 绿得毫无意义。
- **★退出码只表示判决，产物归产物**：任一场景失败命令就非零退出；要"留下产物但不带失败退出码"得显式 `--allow-failures`。→ 判据：**别用"总是 0 + 解析日志"代替退出码**，那等于把判决权交给 grep。
- **★并行默认开，隔离要靠独立 worker 而不是靠串行**：主机与一次性虚拟机通道默认并行跑选中场景、每场景独立网关 worker，`qa-channel` 默认并发 4 且**被选中场景数封顶**；要串行就显式 `--concurrency 1`。一次性虚拟机通道（Multipass）在客机内装依赖、构建、跑测，报告经挂载工作区写回宿主，**场景失败也照写**。→ 判据：**先做隔离再谈并行**；拿串行当隔离是拿时间换安心。
- **判重**：本条管**覆盖来源唯一、证据文件才算证明、空选择前置拒绝、退出码语义、并行与隔离**；与 §r1481A-1（委派改坏文档）、§"检查覆盖率 vs 通过项"分工：那条管评审结论的覆盖率口径，本条管**覆盖关系本身怎么维护与举证**，重叠约 35%。
- **提升层**：工作流（覆盖度与门禁设计）／可复用 Skill（覆盖清单单一真相检查单）。触发词：taxonomy coverage ID、no second allowlist、static mapping 不是证明、qa-evidence.json、空选择前置拒绝、退出码即判决、--allow-failures、并发被场景数封顶。

## r1536B-3 · 自动放行的前提是"这次调用能被绑定到一个具体对象"：绑不到就转人审，而不是放宽（来源：docs.openclaw.ai `tools/exec-approvals.md`，34,610 B，2026-12-22 r1536B 实拉；逐串命中 `A bare command name: rg matches only when the command is started through PATH, not as ./rg or /tmp/rg` / `bare names do not match, because the Gateway does not know the node's PATH` / `tested against the arguments joined with single spaces` / `If a path-only entry for the same program exists, that entry still allows everything, so replace it` / `Chains (&&, ||, ;) are allowed when every part is allowed` / `Redirections and command substitution ($() and backticks) are not supported` / `NAME=value cmd never passes on the allowlist alone` / `They can only read from stdin: file arguments and path-like arguments are rejected` / `add interpreters or runtimes … Anything that can evaluate code, run subcommands, or read files belongs in the allowlist with prompts` / `Directories on PATH are not trusted automatically` / `awk, sed, and jq are always denied as safe bins` / `If it cannot find exactly one file, for example for package scripts, inline code, or several files, the run is denied` / `Exec auto-review skipped: dispatch chain cannot be bound`）

- **★白名单匹配的是"解析后的二进制路径"或"经 PATH 启动的裸名"**：裸名 `rg` **只在命令经 PATH 启动时匹配**，`./rg`、`/tmp/rg` 都不算；**`host=node` 时裸名一律不匹配**（网关不知道节点的 PATH），必须写全路径或选"Always allow here"。→ 判据：**同一个程序换了启动方式就等于换了个对象**——按裸名配白名单，等于给"任意目录下同名的那个文件"开门。
- **★参数约束是"拼接后的正则"，而且会被同程序的宽条目吃掉**：`argPattern` 用 ECMAScript 正则匹配**以单个空格拼接的参数串**，要精确匹配得自己加 `^`/`$`；**同程序若还留着一条只写路径的条目，那条允许一切**——必须先替换掉它。`Always allow here` 保存的是**精确参数 + 工作目录**，只在该目录生效；2026.8.1 之前存下的这类条目已失效，`openclaw update`/`doctor --fix` 会移除，需要重新批准一次。
- **★链式与重定向是白名单的漏口，口径必须逐条写死**：`&&`/`||`/`;` **每一段都在白名单**才放行；**重定向与 `$()`、反引号不支持**（要字面量就单引号）；`NAME=value cmd` **单靠白名单永远不过**（`$((...))`、`${...}` 赋值同理）；shell 包装器只保留 `TERM`/`LANG`/`LC_*`/`COLORTERM`/`NO_COLOR`/`FORCE_COLOR` 这几个环境覆盖。
- **★safe bins 是"只读 stdin 的窄过滤器"，不是"常用命令加速包"**：它们**只从 stdin 读**，带文件参数或类路径参数直接拒；**绝不能把解释器/运行时（python3、node、ruby、bash、sh、zsh）放进 safeBins**——能求值代码、能跑子命令、能读文件的都必须走白名单+提示；**safe bins 必须在 `/bin`、`/usr/bin` 或 `safeBinTrustedDirs` 里，PATH 上的目录不自动信任**；参数按字面处理（`*`、`$HOME` 不展开）；**`awk`/`sed`/`jq` 永不作为 safe bin**；`grep`/`sort` 要显式开启且 `grep` 必须用 `-e` 传模式。
- **★解释器命令必须能被定位到"恰好一个本地脚本文件"才能检测变更**：能定位才允许进入"等你决定"的流程；**定位不到（包管理脚本、内联代码、多文件）就直接拒绝**，出路是沙箱、另一台主机、显式白名单或全开。→ 判据：**"我能检测它有没有被换掉"是自动放行的前置条件，不是事后审计项**。
- **★`mode=auto` 下"派发链绑不定"的一律转人工，而不是让复核器猜**：shell 包装（`bash -c`、带赋值的 `env`、`xcrun`、BusyBox/Toybox applet、`builtin`/`command`/`exec`）给出 `Exec auto-review skipped: dispatch chain cannot be bound`；**登录 shell（`bash -lc`）**因为启动文件会改变实际执行内容也要人审；节点上的裸名、未加引号的 glob、自定义包装同样要人审；**交互式 shell（`-i`/`--interactive`/`-ic`）直接拒**。→ 判据：**复核器的能力边界就是"能不能绑定到具体对象"**，绑不定就升级，绝不放宽。
- **★放行解释器就必须开内联求值审批**：白名单里加了 `python3`/`node` 这类解释器，要同时设 `tools.exec.strictInlineEval=true`，否则"白名单 python3"等于"白名单任意代码"。
- **提升层**：工具（白名单/`argPattern`/safeBins/`strictInlineEval` 四件套口径）／工作流（自动放行前先问"这次调用能被绑定吗"）／可复用 Skill（自动放行绑定检查单：路径解析→参数约束→目录→脚本文件唯一→派发链可绑）。触发词：bare name PATH only、argPattern literal spaces、Always allow here、2026.8.1 条目失效、safeBins stdin only、PATH 不自动信任、dispatch chain cannot be bound、bash -lc、interactive shell 拒绝、strictInlineEval。

## r1542A-1 · 审批门必须站在副作用之前，且"续跑"只执行被批准那一步——前置步骤不重放（来源：docs.openclaw.ai `automation/taskflow`，11,838 B，2026-12-23 实拉）
- **★门的判据是"副作用前"，不是"结果后复核"**：编排器把多步流程当**一次工具调用**跑，遇到 send/post/delete 这类副作用前返回 `status: needs_approval` + `requiresApproval.resumeToken`，批准后 `resume` **不重跑前面已执行的步骤**。→ 判据：任何自动流程里出现"外发/发布/删除/付款"，就在该步之前插一个 checkpoint 并落盘已执行步骤的结果；用"事后校验输出"代替前置门，等于把已经发生的副作用当草稿。
- **★审批 token 不绑用户与会话，且编排器无法列出待批清单**：官方原文 `Tokens are not bound to a user or session, so anyone allowed to use the tool can resume with one`，且 `the plugin cannot list pending checkpoints`。→ 判据：待批队列必须由**调用方自己维护**（谁发起、批什么、什么时候过期），token 只能走私聊单点交付；把 token 贴进群聊或共享日志等于把审批权扩散。
- **★超时/失败不自动重试，因为动作可能已经发生**：原文 `if a call times out or fails after it was sent, Lobster does not retry it, because the Gateway may already have performed the action`。→ 判据：编排层的默认策略是"先查后重"，宁可让用户看到"unknown"也不要重放一次外发。
- **判重**：`resumeToken` / `needs_approval` / "不重跑前置步骤" / "token 不绑会话" 四项在全库 0 命中；与 r1404C-1（目标完成的判定门）、r1541B-1（钩子串行无重试）分工不同：那两条管**完成判据**与**钩子执行语义**，本条管**审批门的插入位置与续跑边界**。
- **提升层**：工作流（门的位置与续跑边界）／可复用 Skill（前置门检查单：有没有门→门在副作用前吗→续跑会不会重放→token 谁拿得到）。

## r1542C-2 · 审批绕过（exec approval bypass）的威胁面在"命令归一化"，且跨路径只差 parity 的发现按加固处理而非漏洞（来源：docs.openclaw.ai `security/THREAT-MODEL-ATLAS/execution` T-EXEC-004，8,525 B，2026-12-23 实拉）
- **★绕过手段是"混淆三件套"，防线也只能是归一化三件套**：攻击面写作 `command obfuscation, alias exploitation, path manipulation`；现有缓解是 allowlist + ask 模式再加**命令归一化：dispatch-wrapper 解包、inline-eval 检测、shell-chain 分析**。→ 判据：审批名单不是写完就完事，必须配一层"先把命令还原成真实形态再判断"，否则别名、包装器、`&&` 拼接各自都是一条旁路。
- **★残余风险官方自己标 High**：原文 `normalization narrows but does not eliminate obfuscation bypass`——所以审批名单只能当"降噪"，不能当"防护墙"；真兜底仍是沙箱与最小权限。
- **★分级口径：同一绕过在 A 路径修了、B 路径没修，只算加固不算漏洞**：原文 `parity-only findings between exec paths are treated as hardening, not vulnerabilities`。→ 判据：报安全问题前先问"这是新缺口，还是两条执行路径之间的对齐差异"；后者进加固清单，别当 0day 上报，也别当成"系统已安全"。
- **判重**：`exec approval bypass` / dispatch-wrapper / parity-only 全库 0 命中；与 r1541C-1（白名单与 safeBins 口径）、r1542B-1（工具策略整轮降级）分工：那两条讲**怎么配**，本条讲**这类防线的残余风险等级与漏洞分级口径**。
- **提升层**：工具（归一化层）／工作流（安全发现分级）／可复用 Skill（绕过类问题的上报判据）。

## r1543A-1 · 审批门是五道各管一段，插件审批有自己的参数硬上限与"不落库"语义（来源：docs.openclaw.ai `plugins/plugin-permission-requests`，12,380 B，2026-12-23 实拉）
- **★五门分工**：optional tools 管"工具是否让模型看见"（走 `tools.allow`）；plugin permission requests 管"某个动作执行前必须问一次"；exec approvals 管主机命令与持久 exec 白名单；Codex 原生权限管原生 shell/文件/MCP/app-server 动作；MCP elicitation 是 MCP 服务器发起的审批。敏感工具要"先遮挡再三思"就两门叠加。→ 判据：**先回答"我要管的是可见性、单次动作、主机命令，还是上游协议"**；混用会得到"批了却还看不见"或"看得见却没门"。
- **★参数有平台侧硬上限，越界不是报错而是静默夹住**：`title` ≤80 字符、`description` ≤512 字符；`timeoutMs` 默认 120,000 ms 且**无论传多大都封顶 600,000 ms**；`severity` 缺省 `warning`，只在错判会造成生产损坏/数据丢失时用 `critical`；`allowedDecisions` 缺省三档，持久信任不安全就只给 `["allow-once","deny"]`。→ 判据：把"等 10 分钟"当可配项写进 SOP 是错的，**上限在平台侧**。
- **★`allow-always` 对 hook 不落库**：框架不替 hook 记住"永久允许"，下次照样弹；要持久信任得插件自己在 `onResolution("allow-always")` 落盘，或干脆只给 allow-once/deny。→ 判据：凡"批一次就该永远生效"的诉求，先确认这层是不是 hook。
- **★审阅者名单在"决定到达那一刻"复检**：被移出名单的人仍能看到旧卡片但批不了；卡片按钮可用、打字 `/approve` 仍要正常 DM 权限；插件给的 title/description 可能展示给看不到源频道的人 → 审阅者按"能看到什么"选，不按职级选。
- **★没有审批 UI 或路由时不是自动放行，而是工具直接报不可用**；`/approve` 被拒绝先看该请求是否收窄过 `allowedDecisions`。
- **判重**：门级分工与插件审批参数边界全库 0 命中；与 r1542A-1（门必须在副作用前、token 不绑用户与会话）、r1542C-3（三字段联动模式）、r963B-3（第一个 requireApproval 胜出并冻结参数快照）分工：那三条讲**门的位置与竞争**，本条讲**选哪道门、参数到哪封顶、信任记在哪**。**提升层**：工具（门选型与参数硬限）／工作流（审批设计前置问答）／可复用 Skill（审批可达性 checklist）。

## r1546A-2 · 交付前先按端换算格式：表格有四种落地模式，剧透与折叠只有部分端支持（来源：docs.openclaw.ai `concepts/markdown-formatting`，4,251 字符，2026-12-23 r1546A 实拉；逐串命中 `markdown.tables controls how a channel converts Markdown tables` / `code | Render as an aligned ASCII table inside a code block (fallback default)` / `bullets | Convert each row into label: value bullet points` / `block | Keep native tables where the channel supports them; otherwise code` / `off | Send the table text unchanged` / `block for Matrix and Telegram, off for Mattermost, bullets for Signal and WhatsApp, and code for all others` / `On Telegram, block acts as code unless the account has richMessages on` / `||spoiler|| works on Signal and Telegram` / `Other channels show it as plain text` / `becomes a collapsible section in the Control UI and on Telegram accounts with richMessages: true` / `return the measured rendered payload; use it directly instead of rendering the source again`）

- **★表格不是"写出来就一样"**：`markdown.tables` 四模式——`code`（对齐 ASCII 码块，**兜底默认**）、`bullets`（每行变 `label: value` 项目符号）、`block`（端支持就原生表，否则退 `code`）、`off`（原样发送）。默认值：Matrix 与 Telegram 用 `block`、Mattermost 用 `off`、Signal 与 WhatsApp 用 `bullets`、其余用 `code`；**Telegram 的 `block` 在账号没开 `richMessages` 时实际就是 `code`**。
- **★按端可读性选，不按喜好选**：要"任何端都不崩"就用 `code`；要"手机上读得顺"用 `bullets`；只在确认目标端原生支持表格时才用 `block`，否则等于赌它退化。
- **★两个花活有明确适用面**：`||spoiler||` 只在 Signal 与 Telegram 生效，其它端直接显示原文；`<details>` 折叠只在 Control UI 与开了 `richMessages: true` 的 Telegram 折起来，其它端变成"标题加粗 + 全文照出"——**想藏的东西不能只靠折叠**。
- **★渲染管线只解析一次**：Markdown → IR（纯文本 + 样式区间 + 链接区间）→ 按端 render → 按长度 chunk；分块要用**已渲染的 `rendered` 载荷**，不要拿源 Markdown 再渲一遍（二次解释会漂）。
- **判据**：交付前先答三问——这张表在目标端会变成什么、要藏的文本在目标端会不会直接露出来、分块后长度上限由谁算。**提升层**：工作流（交付前的端能力换算）／可复用 Skill（"格式可用性"检查项）。

## r1546C-2 · 收尾与清理的顺序：证据先存、再停服务、最后释放凭据，且"不确定的写"不许重发（来源：docs.openclaw.ai `concepts/qa-e2e-automation/extending-the-stack`，5,944 字符，2026-12-23 r1546C 实拉；逐串命中 `cleanup(): stop new actions. Keep the credential` / `captureBeforeGatewayCleanup(): save final evidence before temporary files are deleted. An error here fails the run` / `cleanupAfterGatewayStop(): finish pending writes, delete test objects, and release the credential. This is skipped if the Gateway did not stop` / `Report errors instead of claiming that cleanup worked` / `Do not send a write again when you do not know its result` / `whenUnhealthy is an optional promise that resolves with an error when the adapter can no longer continue` / `Load the runner's code only when it runs`）

- **★拆除分四拍，顺序本身就是正确性**：①`cleanup()` 只停新动作，**凭据留着**、留读最终结果的东西；②主程序停服务；③**先存证据再让临时文件被删**（报错=整轮判失败）；④服务确实停了才做善后：补完待写、删测试对象、释放凭据。**服务没停就不许进第四拍**，否则在跑的服务会用到已被撤销的凭据。
- **★清理失败不许模糊成"清好了"**：报错就写报错。
- **★不确定结果的写，不许重发**——清理阶段最贵的错误：删/建/提交这类动作没拿到明确结论时，先查真实状态再决定。
- **★"不再能继续"要能主动举旗**：给一个"一旦无法继续就以错误 **resolve**"的钩子（是 resolve 出错误对象，不是 reject），上层据此停流，比等超时好。
- **★积木按"跑时才加载"**：同通道场景默认串行，除非工厂声明每次运行都有独立凭据、状态与输出目录。
- **提升层**：工作流（收尾四拍）／可复用 Skill（"证据先于清理"）。

## r1548A-2 · 个人助手的十项行为验收清单：假数据、一次一行为、拒绝审批要真的停（来源：docs.openclaw.ai `concepts/personal-agent-benchmark-pack`，3,583 B，2026-12-23 r1548A 实拉；逐串命中 `ten local QA scenarios for personal assistant tasks` / `They use fake data on the synthetic QA channel` / `This is not a general model benchmark` / `Approval denial stop behavior for a sensitive local read request` / `Proof-backed task status reporting that keeps pending, blocked, and done separate` / `Share-safe diagnostics artifacts that keep useful status while omitting raw personal content` / `Proof-backed completion claims that avoid fake progress before local evidence exists` / `Failure recovery that reports partial status and keeps retry boundaries clear` / `Do not point the pack at live chat services or real personal accounts` / `about one behavior`）

- **★清单按"行为面"切，不按功能模块切**：十条各测一件——提醒往返（本地定时投递）、频道/线程回复路由、偏好召回、密钥不外泄、审批式短回合后的安全只读跟进、**拒绝审批即停**、任务状态三态分离（待办/阻塞/完成）、可分享诊断工件（留状态、去原始个人内容）、**不许假进度**（有本地证据才声称完成）、失败恢复（报部分状态 + 重试边界清楚）。
- **★"拒绝审批要真的停"和"不许假进度"是两条最容易失守的**：拒绝后继续执行、没证据就说"已完成"，都属验收不过；状态报告必须把 pending / blocked / done 分开，不许合并成一句"在做了"。
- **★测试环境三条硬约束**：全用**假数据** + 合成通道，**不许指向真实账号或线上聊天服务**；不许读写真实 memory / sessions / credentials / config；红队标记用假串，所以失败报告可以直接公开分享。
- **★可扩展的前提是"一次只测一个行为"**：一个场景一个 yaml、登记覆盖 ID；保持小、本地、可重复、单行为——多个行为塞一个用例，失败时定位不到原因。
- **判重**：`benchmark pack`、`no-fake-progress`、`approval denial stop` 全库 0 命中；与 r1399 前后的"收尾四拍"分工：那四拍管**交付动作顺序**，本条给**个人助手行为面的可测量清单**，重叠约 20%。
- **提升层**：模型（把"完成"定义成有证据的状态）／工作流（发布前跑十项行为验收）／可复用 Skill（十项清单可直接当回归用例表）。

## r1552B-2 · 人工闸门＝"检查点＋恢复"，不是"卡住等"；两种闸门形态决定要不要分支（来源：docs.langflow.org `human-in-the-loop`，29,339 B HTML，2026-12-23 r1552B 一手实拉；逐串命中 `pauses a flow, creates a checkpoint, and waits for a human decision` / `resumes from the checkpoint using the selected branch` / `The previously completed steps are not executed again` / `creates one output branch per configured User Action` / `enables Requires approval on the Git commit tool only` / `The run pauses when the agent tries to call that tool, but doesn't add a branch` / `Place the component after the code generation steps`）

- **★闸门的本质是检查点，不是阻塞**：到闸门就**存检查点**、停住；人批准/驳回后**从检查点续跑**，且**已完成步骤不重跑**。→ 判据：设计人工环节时先问"停在哪、从哪续、哪些步骤绝不能重跑"——重跑一次提交工具就是重复副作用。
- **★两种形态，按"要不要分支"选**：①**组件式闸门**（Human Input 放流程里）→ 每个用户动作**开一条输出分支**（Approve→提交、Reject→退回修改），适合要给不同决定不同后续路径；②**工具级 approval**（只对某个工具开 `Requires approval`）→ 在 agent 调该工具时暂停，**不新增分支**，适合"这一个动作必须人点头、其余照跑"。
- **★闸门位置在副作用之前、生成之后**：示例是"代码生成 → 闸门 → 提交 Git"，批准走提交、驳回退回草稿。→ 判据：闸门要贴着**不可逆动作**放，别放在生成前（人都没看到东西批什么）。
- **判重**：`Human Input` 组件语义与"工具级审批"已有 r1511C-1 / r1518B-1（逐工具审批卡、送审三要素），重叠约 45%，本条独有增量是**检查点续跑不重跑已完成步骤**与**两种闸门形态（有无分支）的选择线**。
- **提升层**：工作流（检查点—审批—续跑）／可复用 Skill（闸门形态选择）／工具（Human Input、Requires approval）。触发词：HITL、checkpoint、resume、Requires approval、User Action 分支。

## r1556A-3 · 证据要带"已知坏"对照组，且证据本身不构成批准（来源：docs.openclaw.ai `concepts/mantis`，282,350 B HTML / 1,834 词，2026-12-23 r1556A 一手实拉；逐串命中 `runs a scenario, captures screenshots and video, and posts them on a pull request` / `Discord scenarios compare a known-bad version with a candidate` / `Slack and Control UI scenarios check one candidate` / `A Mantis result alone does not approve a PR` / `ClawSweeper: reviews the evidence` / `visual-task` / `visual-driver` / `--lease-id` / `--ttl` / `--keep-lease`；全库 known-bad 差分证据 0 命中）
- **★对照组按"能不能稳定复现坏"选，不按成本选**：只有能稳定复现"坏"的场景（Discord）做**已知坏版本 vs 候选**的差分，其余（Slack、Control UI）只跑单候选。判据：**没有可信 baseline 的场景别硬造 baseline**——造出来的"坏"本身会成为噪声。
- **★证据≠批准**：截图＋视频＋报告挂到 PR 上只是**评审输入**，还要另一个评审者（ClawSweeper）读它才谈得上通过。判据：**产出"通过"结论的环节必须与产出证据的环节分开**。
- **★桌面取证连租约一起管**：`--lease-id/--ttl/--keep-lease` 决定机器会不会在取证完成前被回收；`--output-dir` 固定证据落点；`visual-task` 可带图像理解断言，`visual-driver` 在录制下跑驱动半程。
- → **提升层**：工作流（评审证据链）／工具（视觉取证 CLI）／可复用 Skill（"证据与批准分离"检查项）。触发词：known-bad、差分证据、证据不构成批准、ClawSweeper、lease/ttl/keep-lease、visual-task。

## r1557A-1 · 周期性任务的自评闸：跑满 5 次才审、只在有改进时出声、不同意就不改（来源：docs.openclaw.ai `releases/2026.12.18`（301,187 B HTML，2026-12-23 r1557A 一手实拉）；逐串命中 `reviews eligible recurring tasks and stays quiet when they're working well` / `Reviews can start after five runs and may cost money` / `Inbox → System` / `Use new instructions` / `Not now` / `Nothing changes unless you agree`）
- **★审查有启动阈值**：跑满 **5 次**之后才可能进入自动评审；不是第一次跑就替用户挑毛病——样本太少时"改进"多数是噪声。
- **★安静是默认输出**：任务正常就什么都不发；只有发现"能少打扰/更贴意图"的改进才出一条建议（原文示例：把每天全量预报改成"只在下雨时提醒我带伞"）。判据：**定时任务的第一优化目标是减少打扰，不是增加报告**。
- **★建议是 diff，不是新指令**：给出新指令原文，让用户拿它跟现有指令对比，二选一 `Use new instructions` / `Not now`；用户不点就 `Nothing changes unless you agree`。
- **★审查本身要计成本、走收件箱**：评审可能产生费用；建议落 `Inbox → System`，不刷进会话正文。
- **判据（五件套）**：任何"自动改写用户配置/指令"的机制必须同时具备 ①跑满 N 次才审 ②默认静默 ③显式 opt-in ④新旧可对比 ⑤成本提示。缺一条就是替用户改需求。
- → **提升层**：工作流（自动化自我演化）／可复用 Skill（建议卡五要素）。触发词：automation suggestion、5 runs、quiet when working well、Use new instructions、Inbox→System、opt-in 改写。

## r1558C-1 · "部分完成"是独立结论：已有发现照常可用、未完成任务可续跑，但绝不能读成"干净"（来源：GitHub Trending `openhackai/OpenHack` README（原生 24,213 B / sha256 1923260de2ef0907，2026-12-23 r1558C 一手实拉）；逐串命中 `A scan with useful results and unfinished work is marked Partial` / `Its findings remain available, and resume retries unfinished tasks` / `A partial scan does not mean the codebase is clean`）
- **★三态不是二态**：完成 / 部分（Partial）/ 失败。部分完成时**已经拿到的发现仍然有效**，不必作废重跑；没跑完的任务挂"待续"。
- **★续跑只补未完成的**：resume 重试未完成任务，不重扫已完成的——否则大仓每中断一次就重来一遍。
- **★最容易犯的错是把 Partial 当通过**：`does not mean the codebase is clean`。→ 判据：报告里出现 Partial，结论句必须写"未覆盖范围是什么"，不许出现"无问题"。
- **★与"未审计≠干净"的分工**：那条管"没查过"，本条管"查了一部分"——后者更危险，因为它**看起来有结果**。
- **判重**：库内 `Partial totals are not complete billing totals`（ci-context）是账单口径，`部分完成` 只出现在可靠性核心的完成判定；本条讲**扫描/评审的第三态与续跑语义**，重叠约 30%。
- → **提升层**：工作流（评审结论三态与续跑）／可复用 Skill（Partial 报告模板：已覆盖 / 未覆盖 / 待续项）。触发词：Partial、partial scan、resume unfinished、partial ≠ clean。

## r1563A-2 · 变更类操作的"五步契约"：Gather→Mutate→Repair→Prove→Report，证明不了就报阻塞（来源：docs.openclaw.ai `tools/custodian-skills`（正文 2,546 字符，2026-12-23 r1563A 一手实拉）；逐串命中 `never edits config files directly` / `openclaw doctor --lint` exits with `1` when it has findings / plain `openclaw doctor` (also with `--non-interactive`) is not read-only: it can migrate config and state without `--fix` / whatever it changed, whatever it observed, whatever is left / If a skill cannot prove the outcome, it reports what blocks it instead of claiming success）
- **★五个动作一个都不能省**：**Gather**（先读现状）→ **Mutate**（只在授权范围内改）→ **Repair**（`doctor --lint` 找问题；`--fix --non-interactive` **仅在用户批准后**跑）→ **Prove**（测**一个真实结果**）→ **Report**（改了什么 / 观察到什么 / 还剩什么）。→ 判据：评审结论里缺 Prove 或 Report 的段落，就不算做完。
- **★"证明不了"是合法结论，但必须说清卡在哪**：原文 `If a skill cannot prove the outcome, it reports what blocks it instead of claiming success`。→ 判据：验收段落只允许两种写法——"我测了 X，结果 Y"或"我没法证明，因为 Z"，不允许"应该没问题"。
- **★改配置只走受控通道，不直接编辑配置文件**：原文 `never edits config files directly`，一律经 `config set/patch` 之类的接口改，让校验与副作用留在工具侧。→ 判据：手工 sed/覆盖用配置来"省事"会把校验一起绕过。
- **★"只诊断"的命令也会改状态**：`doctor --lint` 有发现时**退出码 1**；而**裸 `openclaw doctor`（含 `--non-interactive`）不是只读**，它会迁移配置与状态——所以先跑 lint 再决定，`--fix` 要先批。→ 判据：把"诊断命令"当零副作用是常见事故源；先查该命令是否声明只读。
- **判重**：`one real outcome` 0 命中 · `五个步骤` 0 命中；与 §r1558C-1（Partial 是独立结论）、§r1552B-2（人工闸门）分层——那条管**结论三态**与**谁批**，本条管**变更动作的顺序契约与证明落点**；`Custodian` 仅 agent-guild §Cap33 提过"技能可见性作用域"，不涉工作流，重叠约 25%。**提升层**：工作流（变更五步契约）／可复用 Skill（Report 三问模板：改了什么/看到什么/还剩什么）。触发词：custodian、Gather Mutate Repair Prove Report、prove one real outcome、doctor --lint、config set/patch。

## r1563B-3 · 风险条目的写法：场景自述 + 受影响面 + 影响级别 + 可执行到可测的缓解，编号由维护者统一分配（来源：docs.openclaw.ai `security/CONTRIBUTING-THREAT-MODEL`（3,585 字符），2026-12-23 r1563B 一手实拉；逐串命中 `describing the attack scenario in your own words` / `Which components are affected` / `"per-sender rate limiting of 10 messages/minute at the gateway" is more useful than "implement rate limiting"` / `a short narrative beats a formal template` / `Maintainers assign the ATLAS mapping, threat ID, and risk level during review` / `If you are unsure about the level, just describe the impact`）
- **★缓解必须写到"可测"的粒度**：原文对照——`per-sender rate limiting of 10 messages/minute at the gateway` 比 `implement rate limiting` 有用得多。→ 判据：评审意见里的建议若不能落到"谁、在哪、什么阈值、怎么验证"，就是口号，退回重写。
- **★风险条目四件套**：攻击场景（**用自己的话讲**，不要求填模板）＋受影响组件（CLI/网关/渠道/MCP/库…）＋影响级别（拿不准就只描述影响，级别由评审方判）＋相关链接（研究、CVE、真实案例）。攻击链用**短叙事胜过正式模板**。→ 判据：条目缺"受影响面"就无法定级，缺"场景"就无法复现。
- **★编号与定级归评审方，不归提交者**：威胁 ID（如 `T-EXEC-003`）、ATLAS 映射、风险等级都**由维护者在评审时分配**。→ 判据：自己编号会与既有体系冲突；提交者只负责描述与证据。
- **★"加威胁/改文档"与"报漏洞"是两条通道**：发现可利用漏洞走负责任披露，不走威胁模型的 issue。→ 判据：混通道会把未修复漏洞公开在普通 issue 里。
- **判重**：`维护者分配` 0 命中 · `attacker chain` 0 命中 · `T-EXEC` 2 处仅作分类码出现；库内 MITRE ATLAS 相关 23 处讲的是**攻击技术分类与防线映射**，本条讲**风险条目怎么写、编号归谁**，重叠约 25%。**提升层**：可复用 Skill（风险条目四件套模板）／工作流（评审意见的可测化改写）。触发词：threat model contribution、attack chain、rate limiting 10/minute、risk level assigned by maintainer。

## r1569B-1 · 门禁只收"原始事实"，不收上游算好的授权结论：有效白名单/命令属主/命令组一律现算（来源：docs.openclaw.ai `plugins/sdk-channel-ingress`，1,473 词，2026-12-24 r1569B 一手实拉；逐串命中 `Do not precompute effective allowlists, command owners, or command groups. The resolver derives them from the raw inputs` / `Supply runtime, normalizePlatformUserId, route, agentRoute, readStoreAllowFrom, and the message facts from your plugin's receive path` / `Use the resolver and buildContext from the same runtime; another Gateway or plugin instance cannot use the result` / `Use the same runtime`）
- **★传入的是事实，不是结论**：接收路径只交原始输入（账号、路由、原始 allowFrom、群策略、命令事实），**"有效白名单/谁能用哪条命令/命令分到哪组"必须由解析器现算**。上游一旦把"算好的允许集"传下来，任何一处算错就绕过整道门。
- **★解析与使用必须同一 runtime**：`resolve` 与 `buildContext` 要来自同一 runtime 实例；换了实例结果不可复用——**授权结果带实例作用域**，跨进程/跨网关搬运等于失效。
- **★重解析复用同一个读取 promise**：同一条消息要再解析一次以绑定最终上下文时，复用同一次查询；**新消息或重试才起新解析**。否则一次消息会拿到两份互不一致的白名单快照。
- **落地用法**：写任何"准入判定"（工具白名单、命令许可、渠道准入）时，函数签名只接受原始事实对象，禁止接受 `isAllowed: true` 这类已判定结果；并在返回值里带上 `resolverInstanceId`，跨实例直接判无效。
- **判重**：`不要预计算` 0 命中 · `预处理授权` 0 命中 · `原始事实` 6（均为叙述性用语，无"禁止传入结论型入参"条款）；与库内"入参校验"类条款重叠约 30%。**提升层**：工作流（准入判定边界）／可复用 Skill（事实入参约定）。
- 触发词：do not precompute allowlists、raw inputs、same runtime、resolver instance scope、reuse the read promise。

## r1570A-3 · 空集三义：空 deny＝不覆盖、作用域内空 allow＝全拒、必填策略下空 allow＝配置错误——"空即未配置"会把全拒读成全放（来源：docs.openclaw.ai `channels/irc`，1,294 词，2026-12-24 r1570A 一手实拉；逐串命中 `An explicit empty per-channel allowFrom denies all senders in that channel, even if a wildcard channel or global group sender list allows them` / `An IRC channel message must pass two checks` / `Common gotcha: allowFrom is for DMs, not channels` / `groupPolicy="open" allows unconfigured channels (still mention-gated by default)` / `Allowlist entries should use stable sender identities (nick!user@host)` / `Bare nick matching is mutable and only enabled when channels.irc.dangerouslyAllowNameMatching: true`）
- **★"空"在三种位置含义相反，不能共用一个判断**：① **deny 列表为空＝什么都没禁**（覆盖为零）；② **作用域内 allow 显式为空＝该作用域全拒**，且**压过父级通配/全局放行**（更具体的空，赢过更宽的有）；③ **必填策略下的空 allowFrom＝配置错误**，启动即拒。把三者当同一个"未配置"，第 ② 种会把"这里谁都不许"读成"这里谁都能进"。
- **★准入是两道独立闸门，合并就漏**：先问"这个频道收不收"（`groupPolicy` + `groups`），再问"这个人在这个频道能不能触发"（`groupAllowFrom`／per-channel `allowFrom`）。合成一条判断后，一处放行会掩盖另一处的拒绝，且出问题查不出是哪道门失效。
- **★同名键在不同作用域语义不同，写错位置不报错只放宽**：`allowFrom` 只管私聊，频道发送者必须用 `groupAllowFrom`；放错位置不会报错，只会**静默失效**——这比报错危险得多。
- **★默认值是安全侧**：`groupPolicy` 默认 `allowlist`、DM 默认 `pairing`；`groupPolicy="open"` 也没放过提及门（仍默认 `requireMention`）。"打开"要显式写，漏写等于拦。
- **★身份要用不可变标识**：白名单条目用 `nick!user@host` 这类稳定标识；**裸昵称可变**，只有显式打开 `dangerouslyAllowNameMatching` 才启用——名字能改，名单就不算名单。
- **判重**：`空即拒绝` 0 命中 · `空名单` 2 处均为 DM 层"allowlist 必须至少一个"与 deny 展开不对称，未覆盖"作用域内空 allow 压过通配"这一义；`groupAllowFrom` 12 处均为字段说明。重叠约 30%。**提升层**：工作流（准入判定顺序）／可复用 Skill（空集三义判据）。
- 触发词：explicit empty allowFrom、空 deny vs 空 allow、两道闸门、allowFrom 只管 DM、dangerouslyAllowNameMatching。

## r1570C-1 · 受限模式（访客）必须"前置条件机器校验、缺一即拒"，权限面要落在"根"上而不是工具名上（来源：docs.openclaw.ai `channels/x`，2,907 词，2026-12-24 r1570C 一手实拉；逐串命中 `Guest mode also needs a queue mode that cannot steer or interrupt a turn. Use followup or collect` / `The effective file guard is agents.entries.<agentId>.tools.fs.workspaceOnly, falling back to tools.fs.workspaceOnly. If it is not true, skills are enabled, or sandbox mode is active, guests are refused and channel status reports guestModeBlockedReason` / `Tool names alone do not confine filesystem reads.` / `guests.tools.allow and guests.tools.deny can narrow these tools but never add any` / `Reads outside the session root fail with Path escapes sandbox root` / `Each guest author gets 5 mentions per UTC day per bot account ... Over-limit mentions are dropped silently and failed turns still count` / `This quota is not a dollar budget`）
- **★开放受限模式前先做四项机器校验**：文件护栏 `workspaceOnly: true`、`skills: []`、`sandbox.mode: "off"`、队列模式必须是 `followup`/`collect`。任一不满足就**拒绝该模式并输出阻塞原因**（`guestModeBlockedReason`），不是放行后再补救；默认的 `steer` 队列与 interrupt 同样构成阻塞。
- **★工具名字面不构成文件界**：`Tool names alone do not confine filesystem reads`——只给 read/ls **不等于限定范围**。必须把 cwd/workspace 指到目标目录并开 `workspaceOnly`，越界读以 `Path escapes sandbox root` 失败。
- **★队列模式属于权限面**：`steer` 能改向、`interrupt` 能打断，等于把"劫持进行中的轮次"交给外部人；受限会话只能用不会改向、不会打断的队列（`followup` / `collect`）。
- **★允许列表只能收窄不能加宽**：`guests.tools.allow` / `guests.tools.deny` 只做减法且 deny 优先；"给受限身份额外多开一个工具"在设计上不存在。
- **★配额要写明"不是钱"**：每作者每日 5 次（`0` = 不接纳），超限**静默丢弃**且失败轮也计数；这条配额不是美元预算，成本另算——两种闸门混为一谈会算错。
- **判重**：`guestMode` 0 命中 · `guestModeBlockedReason` 0 命中 · `工具名不` 6 处（Cap67 讲"工具清单是限流不是授权"，与本条文件界不同层）· `workspaceOnly` 14 处均为读路径提法。**提升层**：工作流（受限模式前置校验）／工具（根级护栏）。
- 触发词：guestModeBlockedReason、workspaceOnly、工具名不限定文件、队列模式即权限、只收窄不放宽。

## r1570C-3 · 预算闸门是四态机而不是一个上限：正常→降级→排队→拒绝，且"不确定结果按全额计"（来源：docs.openclaw.ai `channels/x`，2,907 词，2026-12-24 r1570C 一手实拉；逐串命中 `Each account defaults to $100 per UTC day and $1,000 per billing cycle` / `There is no unlimited setting` / `Requests with an uncertain outcome count in full and repeated reads count again, so the estimate can exceed X's invoice` / `Streaming switches to polling when less than $0.50 remains in either budget` / `When no paid poll fits, mentions wait and resume after reset` / `A reply that does not fit the budget fails with a non-retryable error` / `Events X already delivered can push spend slightly over the limit`）
- **★四态而不是一个数**：**正常** → **降级**（余额低于阈值就把推流切成轮询，功能不灭只降档）→ **排队**（连最便宜的付费轮询都装不下时挂起，等重置并**显式报出恢复时间**）→ **拒绝**（单次动作装不下就失败）。只设一条"超了就停"的线，等于把降级、排队两档都压成停摆。
- **★没有"无限"档**：日 / 周期两档上限都必须存在且可配，`0` 表示禁止付费调用。写 `unlimited` 等于没有闸门。
- **★不确定结果按全额计、重复读再计一次**：估算**可以超过真实账单**——按估算上限做规划，别把估算当精确预算。
- **★已发生的超支不可回滚**：已投递的事件仍会把支出推过线；闸门只能拦未来，所以阈值要留缓冲，不能卡在 100%。
- **★"没钱"必须与"可重试的失败"分开**：预算不足要返回**不可重试**错误，否则重试风暴会把预算瞬间烧完。
- **判重**：`成本闸门` 4 处均为"闸门要在开跑前设、并行上限按单价倒推"，`没有无限` 0 命中——本条增量为**四态转换、不确定结果全额计、超支不可回滚**三点。重叠约 40%（保留增量）。**提升层**：工作流（预算状态机）。
- 触发词：budget four states、degrade before block、uncertain outcome counts full、non-retryable when out of budget。
## r1571A-1 · 引用是第二条读路径：被准入的人能借"引用"把无权频道的内容灌进上下文（来源：docs.openclaw.ai `channels/tlon`，1,571 词，2026-12-24 r1571A 一手实拉；逐串命中 `Admitted senders can cite posts from channels they cannot read themselves, and the bot adds that content to the agent's context` / `Set channels.tlon.crossChannelCitations: false to expand only citations from the channel the message was posted in` / `With it on, they can expand from any channel the bot ship can read, including Notebook and Gallery channels` / `Citations in a 1:1 DM from ownerShip always expand from any readable channel` / `dmAllowlist applies only to verified 1:1 DMs (empty = only ownerShip)` / `Up to 100 approvals can be pending. When the queue is full, the owner gets one notice and new requests are not admitted` / `Acts only when exactly one request is pending; otherwise lists IDs` / `Without ownerShip, these are dropped and logged`）
- **★准入判定要做在"展开"处，不是做在"发消息"处**：允许某人在频道里说话，不等于允许他把任意频道的原文带进来。引用/转发/贴链接预览这三条路都会把别处的正文塞进上下文，**读权限必须在展开点按"来源频道"重判一次**，否则准入名单形同虚设。
- **★默认扩大面来自"自动发现"**：自动发现关闭时只展开 `groupChannels` 里的频道；一旦打开，bot 账号**能读到的任何频道**（含 Notebook、Gallery 这类非聊天面）都可被引用拉进来。owner 的 1:1 私聊**永远**跨频道展开，是唯一不受限制的通道。
- **★收窄开关是单点、要显式开**：`crossChannelCitations: false` 让引用只在"消息所在频道"内展开——这是唯一能把"读面=聊面"对齐的开关，默认应按最严配。
- **★空名单的第二义**：`dmAllowlist` 为空不是"谁都能 DM"，而是**只有 owner 能 DM**（未设 ownerShip 则全部丢弃并记日志）。与"空 allowFrom = 关闭该账号"是两种语义，写配置前先分清"空=全拒/空=仅主/空=不覆盖"。
- **★待批队列满要"一次性告警 + 不接纳"**：上限 100，满了只通知 owner 一次、新请求**不入队**，请求方必须自行重试。既不能静默丢（请求方以为在排队），也不能无限堆（内存与判断力一起崩）。
- **★批准命令必须"唯一待批才执行"**：`approve`/`deny`/`block` 裸用时只在**恰好一条**待批时生效，否则只列 ID；`block` 是原生屏蔽、可用 `unblock ~ship` 反转，属于"可撤销的拒绝"，不要做成删号。
- **判重**：`crossChannel` 0 命中 · `引用` 同族 5 处均为"引文要标来源/不要二次转述"，未涉及权限旁路 · `dmAllowlist` 0 命中 · `队列满` 0 命中。重叠约 10%。**提升层**：工作流（引用展开处二次鉴权）／可复用 Skill（空集三义补第三义）。
- 触发词：crossChannelCitations、引用即读路径、auto-discovery 扩大读面、空 dmAllowlist 只留 owner、待批队列上限。
## r1571A-3 · 第三方 UI 的审批要按"作用域三档"给，且"从哪打开的"决定它有没有资格申请审批（来源：docs.openclaw.ai `cli/mcp/apps`，907 词，2026-12-24 r1571A 一手实拉；逐串命中 `Apps are off by default because their HTML comes from the server` / `Allow once : this call only` / `Allow while this App is open : this tool, for you, in this App window, for up to ten minutes` / `The approval does not change your config and does not apply to the assistant. An App opened from a channel link cannot ask for approval, so such calls are refused` / `An App can use only the tools of its own server that are marked for Apps and allowed by your tool policy` / `Apps run in an isolated frame. They cannot use the camera, microphone, or location` / `Canceling a request does not undo what the server already did` / `After a Gateway restart, an App in an old chat is read-only`）
- **★审批要有"作用域"而不是二值允许**：`Allow once`（仅本次调用）／`Allow while this App is open`（**该工具 + 本人 + 该 App 窗口 + 最多十分钟**）／`Deny`。三档把"临时放行"和"这次会话内放行"分开；只给"允许/拒绝"会逼用户做永久授权。
- **★审批不改配置、也不传染给主助手**：这一条挡住"给第三方 App 批了一次，等于给自己也开了一次"的误解；授权作用域与配置是两套东西，UI 上要写清。
- **★入口即权限面**：从频道链接打开的 App **不能请求审批**，此类调用**直接拒绝**，要批必须去 Control UI。同一个 App 换入口就换了权限，这条必须显式实现，而不是指望 UI 不显示按钮。
- **★App 只能用它自己服务里"标记为可给 App 用"且被工具策略允许的工具**：两道筛子串联，服务端标记是必要不充分条件。
- **★默认关闭 + 开启即持续告警**：App 的 HTML 来自服务端，所以默认 `enabled: false`；开着期间 `security audit` 会一直告警——这是"临时能力"应有的姿态：能用、但一直在提醒你它在。
- **★隔离边界写全**：孤立 frame、无摄像头/麦克风/定位、页面 ≤2 MiB、内容与工具结果不落盘、4 并发 + 120 请求/分 + 30 工具调用/分；**取消请求不回滚服务端已发生的动作**（取消只停本地等待）。
- **★重启后旧 App 降级为只读**：网关重启后老聊天里的 App 变只读，需 Relaunch 或发消息重新激活——宁可用不了，也不静默复用旧会话的上下文。
- **★App 必须有独立 origin**：端口为网关端口 +1，地址**不得与 Control UI 同址**，且不要在该地址托管任何私密内容；跨渠道下发的打开链接**最长 2 分钟过期**。
- **判重**：`MCP Apps` 26 处（r829C-1 已落"沙箱专用 listener/独立 origin、文件保存四前置、不因连接成功推断权限"）· `Allow while` 0 命中 · `cannot ask for approval` 0 命中。重叠约 35%，保留增量为**审批三档作用域、入口决定审批资格、重启降级只读、配额与取消语义**。**提升层**：工作流（第三方 UI 授权）／可复用 Skill（入口—权限映射）。
- 触发词：Allow once、allow while open、channel link 不能申请审批、App 独立 origin、重启后只读。
## r1571C-1 · 邀请链接本身就是一次密钥：码比对防替换、不防泄漏；而被批准的从来不只是"这台机器"（来源：docs.openclaw.ai `cli/node`，2,176 词，2026-12-24 r1571C 一手实拉；逐串命中 `Quote the full link. It contains a single-use secret` / `Keep the invitation secret. The code comparison does not protect you if an attacker has the link` / `If the link leaks, do not approve any request made with it` / `An administrator's setup code approves the device and its first set of commands, including system.run` / `Local exec approvals default to full with ask: "off"` / `A paired node reconnecting to the same host, port, TLS mode, and context path always uses its saved pairing` / `A plaintext ws:// Gateway is accepted on loopback, private IP addresses, .local , and Tailnet *.ts.net hosts` / `Running both creates two nodes for one machine`）
- **★双人核对的是"没被替换"，不是"没被转发"**：链接里含一次性密钥，终端码比对只能证明"两端看到同一次请求"，**挡不住持有链接的攻击者**。所以话术必须写"不要转发链接"，并且链接一旦泄漏就**不要批任何用它发起的请求**（不是"批了再删"）。
- **★批准动作自带授权范围**：管理员的 setup code 一次批准**设备 + 首批命令（含 `system.run`）**，而本地执行审批默认 `full` + `ask: "off"`。**先配好 exec approvals 再发链接**，否则等于把"能跑任意命令"连同"能连上"一起送出去；后续新增命令仍需单独 `nodes approve`。
- **★10 分钟 + 一次有效**：setup code 有效期 10 分钟、只能成功一次；配对成功后节点改用**自己的设备凭据**重连。要改已登记节点的命令集，只能**移除后重发新链接**——没有"就地改权限"这条路。
- **★已建立的配对优先于配置**：同 host/port/TLS/context path 的重连**永远用保存的配对**，环境变量与本地配置都不覆盖；想改用共享令牌必须显式 `--auth-from-env`（安装时还要再传一次才会保存）。
- **★明文只在这些地址被接受**：loopback、私网 IP、`.local`、Tailnet `*.ts.net`；其他私网 DNS 名要显式 `OPENCLAW_ALLOW_INSECURE_PRIVATE_WS=1`。默认不是"一律允许明文"，也不是"一律 wss"。
- **★一机两节点是配置错**：macOS 菜单栏 app 已自带 node host，再跑 `node run` 会在同一台机器上注册出两个节点——先确认有没有现成的。
- **判重**：`invitation` 0 命中 · `setup code` 0 命中 · `code comparison` 0 命中 · `OPENCLAW_ALLOW_INSECURE_PRIVATE_WS` 0 命中。与 r1570A-3（空集三义/准入闸门）分工：那条讲"名单怎么判"，本条讲"入网动作本身授予了什么"。重叠约 10%。**提升层**：工作流（入网授权顺序）／可复用 Skill（邀请式接入的泄漏模型）。
- 触发词：single-use invitation、码比对不防链接泄漏、setup code 连带 system.run、配对优先于配置、明文白名单、一机两节点。
## r1572A-1 · 跨所有者的 agent 通道：固定检查在前、护栏只判"模糊"、批准只用一次（来源：docs.openclaw.ai `channels/reef`，1,593 词，2026-12-24 r1572A 一手实拉；逐串命中 `a pinned guard model screens them in both directions` / `the current envelope format (v1) does not bind ciphertext to its sender` / `Fixed checks (size, UTF-8, destination pin, secret patterns) run first and cannot be overridden` / `Ambiguous cases get a review verdict and wait for the owner` / `up to 3 automatic replies per day window, then cooldown` / `Up to 12 automatic events per hour for trusted pairs` / `The approval applies once` / `Editing rules invalidates approvals still pending under the old rules` / `A failed send can spend the approval even if Reef cannot confirm delivery` / `sends fail immediately. Inbound messages wait at the relay and are retried, not rejected` / `The guard refuses to proceed if the provider reports a different model or none`）
- **★顺序是"确定规则→模型判断→人"三级，不是让模型兜底一切**：size／UTF-8／destination pin／secret patterns 这些**固定检查先跑且不可被覆盖**；模型护栏只在**模糊**处给 `review` 裁决；人只看被推到面前的那几条。把确定规则交给模型＝既慢又不稳。
- **★"review"是独立第三态，不是 deny 的软版本**：含糊就挂起等人，`/reef review approve <digest>` 放行；拒绝则回 rejection receipt。**只有三态齐全，"拿不准"才有归处**；二态系统会逼模型在"放过"和"误杀"之间瞎选。
- **★批准一次性、且可能与"发送失败"一起消耗**：批准只对**同一条消息、同一线程、同一引用**的下一次重发有效，最终护栏检查照跑；**发送失败也可能已经花掉这次批准**，所以再批之前先跟对方确认——"已批准"≠"已送达"。
- **★改规则会让待批全部作废**：`guard.rules.outbound/inbound` 是 2,000 字以内的散文，只能收紧或点名放行（"never mention project X""@alice 可以看工作内容"），**不能推翻禁泄密与固定检查**；改规则＝旧规则下的待批批准失效。
- **★自主度要分级，别给一个开关**：`notify-only`（只通知，回不回由人）／`bounded`（默认，日窗内最多 3 次自动回，然后冷却）／`extended`（可信对，每小时最多 12 次事件）。自动回复**仍要过出站护栏并审计**——分级的是频率与主动性，不是审查强度。
- **★故障方向要反过来**：护栏挂了**出站立即失败、入站滞留重试**（不拒收）。发送侧失败是安全的，接收侧丢弃是不可恢复的。
- **★"永久打不开"与"以后可能打开"必须分开**：错签/错钥/超大/过期/损坏 → `inbox_undeliverable` 审计 + undeliverable 回执并丢弃；暂时打不开的留在中继等。混为一谈会导致要么堆积垃圾、要么误扔好消息。
- **★护栏模型必须钉死不可变快照**：`pinnedModel` 只收带日期的快照，**浮动别名直接拒**，且提供方回报的模型不一致或缺失时**护栏拒绝工作**——护栏被悄悄换成别的模型，等于审查形同虚设。
- **判重**：`reefwire` 0 命中 · `autonomy tier` 0 命中 · `inbox_undeliverable` 0 命中 · `review approve` 0 命中 · `guard` 同族 12 处均为"护栏阈值先影子运行"，未涉及裁决三态与批准一次性。与 r1571A-3（第三方 UI 审批作用域三档）分工：那条讲**授权粒度**，本条讲**裁决顺序与批准消耗**。重叠约 15%。**提升层**：工作流（三级裁决与人审队列）／可复用 Skill（"批准一次性"与"模糊留位"两条通用门禁规则）。
- 触发词：guard 三态、review 待批、approval applies once、自主度分级、护栏钉快照、出站失败入站滞留、inbox_undeliverable。

## r1573C-2 · allowlist 批准不等于通配授权：递归求值的赋值、旧式算术参数、`NAME+=` 前缀与跨平台载荷都要单独过闸（来源：docs.openclaw.ai `releases/2026.11.4`，7,562 词，2026-12-24 r1573C 一手实拉；逐串命中 `Prevents recursively evaluated standalone assignments and legacy $[...] arithmetic arguments from passing on allowlist approval alone, prompts for commands starting with a NAME+=value environment assignment, and keeps Windows approvals for POSIX shell payloads one-time`）
- **★白名单匹配的是"命令文本"，执行的是"求值后的行为"——两者不一致的地方就是逃逸面**。具体三类：
  1. **递归求值的独立赋值**（`X=$(...)` 这类本身会再执行一次）**不能只凭 allowlist 放行**；
  2. **旧式 `$[...]` 算术参数**同属求值面，不能靠"命令名在白名单里"过闸；
  3. **以 `NAME+=value` 环境赋值开头的命令要单独提示**——前缀会改变后续命令的解析，不能被"首词匹配"掩盖。
- **★跨平台载荷要按"一次性"处理**：Windows 上放行 **POSIX shell 载荷**的批准**必须 one-time**，不能沉淀成常驻规则——同一段文本在两种 shell 语义下不是同一件事。
- **★判据**：审查一条待批命令时问三句——**它会不会再求值？会不会改环境？换平台语义是否等价？**任一为"是"，就不能走"白名单命中即放行"。
- **★做法**：把 allowlist 命中降级为"初筛"，命中后仍对上述三类做二次判定；二次判定不通过就转人工提示（带出改写了什么），不要静默拒绝。
- **判重**：`allowlist approval` 0 · `NAME+=` 0 · `arithmetic arguments` 0。与 §r1572A-1（固定检查先跑且不可覆盖）分工：那条讲**检查顺序**，本条讲**白名单本身的判据缺口**。重叠约 20%。**提升层**：工具（审批判据）／可复用 Skill。
- 触发词：白名单不等于通配、递归求值赋值、`$[...]` 算术参数、`NAME+=` 前缀、跨平台载荷一次性。

## r1578B-3 · 校验强度跟着读的深度走：按需查只验读到的部分，交付/恢复才验全档

- 要点（来源：同上 `releases/2026.12.12`；逐串命中 `Finding a message or the latest reply in an archived conversation can be faster when it is near the end` / `These lookups verify only the parts they read` / `Full reads, restores and integrity checks still verify the entire archive` / `Rebuilding search skips message bodies from inactive branches when it can`）：同一份归档，"查一条消息"与"恢复整档"的校验成本应当差一个数量级，但结论的可信度不能混用。判据——**① 分级三档**：定位/查询只校验实际读到的片段；索引重建只处理活跃分支；全读、恢复、完整性检查必须校验全档；**② 报告必须写明本次是哪一档**，"检查通过"不带档位等于没说；**③ 不许拿低档结论顶高档要求**：按需查通过不能证明归档完整，重建索引跳过非活跃分支不能证明那些分支没坏。反例：用"抽查一条能打开"回答"归档是否完好"。**提升层：输出校验（校验深度与结论强度匹配）／工具（分级读取接口）**。触发词：完整性检查、抽查、按需读、跳过非活跃分支、结论强度。

## r1579B-3 · 批量校验是“整批拒绝”语义时，必须能定位到被标记的那一条再重交

- 要点（来源：docs.openclaw.ai `releases/2026.12.15`，38,706 词，2026-12-24 r1579B 一手实拉；逐串命中 `cause the contradiction check to reject a whole batch` / `Review the flagged item before resubmitting`）：一致性/矛盾类检查常按“批复”结算：**一条命中，整批被打回**。判据——**① 拒绝必须带条目定位**（哪一条、命中哪条规则），否则重交只是把同一批再撞一次；**② 重交前先看被标记那条**，改正它而不是重写整批；**③ 一条“确实正确的修改”也可能触发矛盾检查**——校验的是批内一致性，不是单条真值，别把批拒绝读成“我的修改错了”；**④ 报告里要区分“整批拒绝”与“整批失败”**：前者是内容冲突（改内容），后者是系统错（重试）。反例：被打回就整批重发十次。**提升层：输出校验（批量拒绝的定位与语义）／工作流（重交前置检查）**。触发词：整批拒绝、矛盾检查、条目定位、重交、批内一致性。
- **r1588A-3** 审计只用 ASCII 词法扫标识符会静默漏掉全中文工具名；补 metadata 不等于续期 attestation（来源：openclaw releases 2026.12.20 §Security and Privacy；逐串命中 `Fixes Policy audits skipping tool names written entirely in scripts such as Chinese. / Adding metadata alone does not renew an attestation. / Run `openclaw policy check` after updating tool declarations in `AGENTS.md`.`）→ 全文见 references/knowledge-base.md §r1588A-3；本行仅留路由。
