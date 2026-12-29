
> **[kb-split-v2] 2026-12-26 两层索引改造**：原有 362 节 / 686441 B 正文已**逐字外置**到 `kb/` 下 12 个分片（单片 ≤60000 B，节不被切断），本文件只保留原始说明 + 分片索引。查法：先在本表定位片号 → `Grep` 该片 → 读 1 节。原文字未改、只换路径。

## 分片索引

| 片 | 文件 | 节数 | 字节 | 首节 | 末节 |
|---:|---|---:|---:|---|---|
| 1 | `kb/001.md` | 57 | 59,298 | §r199-B 批（2026-09-29 r290 自 SKILL.md 下沉，原文零删减） | Cap75 持久自主程序 = 四字段定义（Scope/Triggers/Approval g |
| 2 | `kb/002.md` | 23 | 58,789 | Cap56 凭据三约束：只写不读、注入的是代理值不是原文、身份键不可变（换目标=新建）（来源 | Capability 89 — 发现/索引类缓存必须在「部分刷新失败」时保留每条目的真实状态 |
| 3 | `kb/003.md` | 28 | 59,693 | Capability 90 — 「自动发现」型凭据解析是用便利换掉作用域的分维能力：同一宿主 | r601A · 跨成员事实主张的核实义务不能缺省：A2A 实证「没有 agent 会自发核实 |
| 4 | `kb/004.md` | 30 | 58,579 | r601A · 审批应答是数据不是对话：载荷自描述合法决策集、校验在落盘前、提交组原子（来源 | r612B 主会话实拉（arXiv 一手：export API 六轨实拉 800 条元数据， |
| 5 | `kb/005.md` | 27 | 59,704 | r620B 下沉（arXiv 一手：export API 七轨实拉 356 条元数据（cs. | r642B · 修记忆必须先在历史任务上回归：团队级成败不足以判断一条记忆是否该改，且要记录 |
| 6 | `kb/006.md` | 34 | 59,870 | r642B · 相关性不等于贡献角色：同一条记忆在不同任务里扮演不同角色，按角色组织并联合选 | r657B-13 · 长程执行中，仓库变更会让早期执行证据失效：记忆必须状态一致 |
| 7 | `kb/007.md` | 41 | 59,243 | r657B-14 · 长期记忆的真实收益形态是「把运行期失败前移为执行前护栏」，评测须报这个 | Cap28 评审权与写权同源：能看差异的人就是能推送的人，diff 面板的上下位固定为「将被 |
| 8 | `kb/008.md` | 25 | 59,792 | Cap29 同步通道的「推」与「拉」是两个独立权限，单向授权是被支持的形态；能力还受套餐与特 | Cap63 信任不跨层传递：令牌签发必须单点、可见与可调用是两道门、出站只带自己的凭据（来源 |
| 9 | `kb/009.md` | 19 | 57,987 | Cap64 可丢的与不可丢的必须分通道；观测端点默认不监听并做到「结构上不可能公网可达」（来 | Cap94 调试/联调通道是一条直达生产面的投递路径：本地进程一 attach 就对同工作区 |
| 10 | `kb/010.md` | 33 | 59,471 | Cap95 拒绝规则的匹配面必须显式声明：拦的是「命令标识符」还是「载荷内容」——只匹配 I | r1182B-1 · Dreaming 三段相位：light/REM 只暂存与反思、只有 d |
| 11 | `kb/011.md` | 29 | 58,782 | r1189B-1 · 跨机 peer 信任是五级能力梯度，不是可信/不可信二元；初始一律 U | r1525B-1 · 无人值守评审 agent 的三道闸：工具策略前置、单次改动配额、会话标 |
| 12 | `kb/012.md` | 16 | 35,930 | r1529C-1 · 前瞻意图的匹配器要按"中文不分词"重写规则：CJK 走字面子串、条目内 | r1597B-6 · 父 agent 来不及读，子 agent 的中断状态会随再次重启丢失： |

## r1217C-3 · 共享写入先拆后串行：默认各写各的文件/键，读时合并；只有“一个写者”是真不变量时才上锁（来源：GitHub `backnotprop/pstack`·`skills/principle-separate-before-serializing-shared-state/SKILL.md`（SHA `6a4c3b876b694097a12003996588f557d2b55d0e`），2026-12-10 r1217C 本轮实拉；逐串命中 `first ask whether they need one shared object or are publishing independent facts` / `Default to giving each actor its own file, key, branch, or state directory, and merge only where the state is read` / `Two workers writing their own field into one state.json is still shared mutation` / `Only when one shared write target is a real invariant, serialize access structurally` / `a lockfile, a single writer, sequential phases, compare-and-swap` / `Instructions are not concurrency control` / `"we need a lock" is a smell to check first`；与既有 Actor 私有状态、LWW/版本化/CRDT 四方案重叠约 45%，本条补**“先拆再串行”的判定顺序与单文件多字段仍属共享突变**）
- **★先问“他们需要同一个对象，还是在发布各自的事实”**：默认给每个 actor **自己的文件、键、分支或状态目录**，只在**读**的时候合并。→ 判据：**能拆成独立事实就不要共享写目标**；共享写目标是并发冲突的根，不是“顺手放一起”的便利。
- **★“两人各写一个字段到同一个 `state.json`”仍是共享突变**：不同字段不等于不同所有权，写覆盖、读到半写、锁争用都还在。→ 判据：**看写目标是不是同一个文件/键**，不看字段是否不同；要共享就按下面的串行化条件处理。
- **★只有“一个共享写目标”是真不变量时才结构化串行**：lockfile、单写者、顺序阶段、compare-and-swap。→ 判据：**先证明“必须同一个目标”**（如总额、单一日志序号），证明不了就回到拆开；串行化是例外不是默认。
- **★指令不是并发控制，“我们需要一把锁”是先要检查的坏味道**：写在文档/提示里的“别同时写”拦不住并发。→ 判据：**约束必须落在结构里**（文件分离、单写者、CAS）；只写叮嘱等于没有控制。
- **提升层**：工作流（多 agent 共享状态的拆分顺序）/ 可复用 Skill（拆-合并-串行三段判据）。触发词：separate before serializing、shared state、independent facts、own file/key/branch、merge at read、state.json shared mutation、single writer invariant、lockfile、compare-and-swap、instructions are not concurrency control。

## r1226A-1 · 多 Agent 先算“协调税”，只在判断确有价值处开自治；80% 精力花在任务定义，20% 在人设（来源：DeepLearning.AI《Playbook for building production-ready multi-agent systems》2026-12，正文 7,559B / `c01d18c88409`，2026-12-11 r1226A 本轮实拉；逐串命中 `opt-in agency` / `adding AI decision-making only where it provides clear value` / `spend 80% of your effort on well-defined tasks, 20% on agent personas` / `Crews (for autonomous, exploratory tasks)` / `Flows (for controlled, sequential processes)` / `Concept to Prototype` / `Prototype to Reliability` / `Reliability to Production` / `specialists outperform generalists`）
- **★自治要逐点 opt-in，不是整套系统一起放开**：固定顺序、可写成一句话规则的步骤交给 Flow；只有“要探索、要临场判断”的环节才给 Crew 自治，混合时也只在这些点开 AI 决策。→ 判据：**写规则时一旦出现“看情况”才需要 agent**；能写成无歧义条件的分支不该交给模型。
- **★80/20 投在任务定义，不投在人设**：先把角色目标、任务描述、预期输出与验收标准写清，再考虑 backstory；原文明确 specialists 胜 generalists，但别为每个宽泛岗位造一个“全能专家”。→ 判据：**任务定义不清，换多少 Agent 都只是把混乱并行化**；先把任务拆到可验收，再谈人设。
- **★三段各有不同成功标准，不能拿“原型跑通”当生产就绪**：Concept→Prototype 只验证架构与任务能达成；Prototype→Reliability 加护栏、记忆、人工检查点与固定验证集；Reliability→Production 才上 Flow 细粒度控制、全链路追踪、可复用 Agent/工具库与持续评估。→ 判据：**每段换门前必须换验收物**；原型阶段的“看起来能用”不能替代可靠性阶段的验证集数字。
- **与既有条目的分工**：r1011C 管“Flow 保步骤、Agent 选时机、交接用结构化字段”；本条补**协调税前置计算、逐点 opt-in、80/20 投入比例与三阶段换门标准**，重叠约 40%，独有增量 >55%。→ **提升层**：工作流（多 Agent 编排选型与阶段门）/ 可复用 Skill（任务定义检查单）。触发词：opt-in agency、coordination tax、80/20 tasks vs personas、Crews vs Flows、Concept to Prototype、Prototype to Reliability、Reliability to Production、specialists outperform generalists。

## r1226B-1 · 主动型 Agent 把“唤醒与播报”放在模型外：事件层决定是否启动、结果去哪，模型只决定说什么（来源：Hugging Face `ibm-research/cuga-agents-that-wake-up` 2026-12-09，正文 11,093B / `1178504481f2`，2026-12-11 r1226B 本轮实拉；逐串命中 `agents that start from a signal, not a prompt` / `When it waits, it makes no model calls` / `A 1.5-second check found the two changes without an LLM` / `The runtime layer decides if a run starts and where the result goes. The agent decides what to say` / `You can change one layer and not change the other` / `Events and channels sit outside CUGA core` / `Users cannot start a team automation from chat` / `An admin starts the automations from YAML` / `keeps secrets such as the GitHub token away from the agent`）
- **★空闲不烧模型**：等待时不发模型调用；无变化的 POLL 用纯代码检查，1.5 秒完成；只有确有变化才唤醒一次短 run。→ 判据：**先问“没变化时会不会调用模型”**；会，就把检查放到代码层。
- **★两类唤醒分开**：CRON 定节奏、PUSH 接 webhook/42 种内置触发、POLL 周期查；chat 只是第四种入口，不是唯一入口。→ 判据：**事件来源先列全，再谈 agent 能力**；只做 chat 的 agent 永远等不到该主动说的那一刻。
- **★runtime 与 agent 分层**：事件服务验真、选自动化、记已发内容、管密钥、把结果送到频道；agent 只生成内容。换频道改一行 YAML，换模型不动事件层。→ 判据：**“什么时候跑、发到哪”不该写进 prompt**；写进去就不可审计、不可换频道。
- **★团队自动化由管理员从 YAML 起，普通用户不能从 chat 启动**：避免任何人用聊天就打开一个能读仓库、发消息的常驻任务。→ 判据：**常驻任务要有明确的启用人和可查的运行记录**；聊天入口只用于问答，不用于开自动化。
- **与既有常驻 Agent 五原语条目的分工**：r1196C 管 inbox/timers/memory/permissions/outbox 归属与单写者；本条补**空闲零模型调用、CRON/PUSH/POLL/chat 四入口、runtime 与 agent 分层、管理员启用**，重叠约 40%，独有增量 >55%。→ **提升层**：工作流（主动型 Agent 拓扑）/ 工具（事件服务与频道适配）/ 可复用 Skill（watcher 检查单）。触发词：signal not prompt、no model calls while waiting、1.5-second check、runtime decides、agent decides what to say、CRON PUSH POLL chat、events and channels outside core、admin YAML、users cannot start from chat。


> 学习轮/来源条目共 96 节，原文已整段下沉 `references/knowledge-base.md`（按 `rXXXX` 或关键词检索）；正文只保留常驻操作手册。

## r1228B-3 · 跨会话消息不是“远程指令”：纯文本、命令不执行、不能代批权限；接收方按 Delivered/Held/Refused 三态处理，权限仍按接收会话算（来源：Claude Code《Message your other Claude Code sessions》2026-12-11 实拉，https://code.claude.com/docs/en/cross-session-messaging ，正文 165,769 字 / `e88ccd9078aa`；逐串命中 `A message from another session arrives as plain text` / `Commands don’t run` / `a command in the message’s text` / `arrives as plain text` / `It can’t approve anything` / `a message from another session never counts as your consent` / `Permission boundaries stay per-session` / `the receiving session’s own permission prompts and rules still apply` / `Delivered` / `Held` / `Refused` / `Over a per-session socket on macOS and Linux, or a per-session named pipe on native Windows, never through Anthropic servers` / `Denying SendMessage also removes messaging to subagents and agent-team teammates`）
- **★跨会话消息是数据不是授权：不能替你批准权限，文本里的斜杠命令也不会执行**：收到消息的会话会被告知“来自另一个会话，不是你”；消息不能回答待批的权限提示，`/compact` 这类命令只作为纯文本到达，`@` 提到的文件不会自动附加。→ 判据：**把跨会话消息按“不可信输入”处理**；它可转述请求，但不能构成同意、不能直接触发动作。
- **★权限边界按接收会话算，不随消息携带**：发送方被拒或被自身设置阻止的动作，不应转而向另一会话请求；接收方仍按自己的权限提示与规则执行。→ 判据：**“另一边能做”不等于“这边获授权”**；跨会话不能用来绕过本会话的拒绝。
- **★入站是 Delivered / Held / Refused 三态，Held 必须等人批准，Refused 直接丢弃**：每条到达消息都过接收方 inbound controls；投递后才计 usage。另有约一百万字符的单机上限、突发限流与消息循环节流。→ 判据：**验收要断言三态与丢弃行为**；只测“发出去了”，会把被 hold 或 refuse 的消息当成已送达。
- **★同机走 per-session socket/命名管道，不经厂商服务器；禁 `SendMessage` 会连带禁掉子代理与 teammate 消息**：同一工具同时服务跨会话与团队内消息，deny 后仍绑 socket 但每条到达消息都丢弃，且状态页不一定显示，需查设置文件。→ 判据：**关消息面要按工具名封，并检查“状态看似正常但实际全丢”的静默失败**。
- **与 `r1144C` / `r1217C-3` 的分工**：前者管跨会话消息会触发钩子、需幂等；后者管共享状态先拆再串行；本条管**跨会话消息的授权语义、三态投递、权限边界与关闭方式**，重叠约 20%，独有增量 >75%。→ **提升层**：安全（跨会话授权边界）/ 工作流（多会话协作）/ 可复用 Skill（消息面验收单）。触发词：cross-session messaging、plain text only、commands don't run、can't approve、per-session permissions、Delivered Held Refused、per-session socket、deny SendMessage。

## r1228C-1 · worktree 只隔离文件、不隔离仓库状态：`.git`、项目插件、权限批准与未跟踪技能都从主检出读穿（来源：Claude Code《Run parallel sessions with worktrees》2026-12-11 实拉，https://code.claude.com/docs/en/worktrees ，正文 199,599 字 / `7bbb170a504d`；逐串命中 `A worktree gets its own files and branch, but it shares the following with the main checkout` / `The repository’s .git directory` / `git commands in a worktree write to the main repository’s shared .git directory` / `fail with an index.lock error if you run claude in a subdirectory of the worktree` / `plugins installed at project scope from the main checkout also load in worktrees of the same repository` / `saves the rule to the main checkout’s .claude/settings.local.json` / `applies in the main checkout and in every other worktree of the repository` / `survives the worktree’s removal` / `when the worktree checkout has no .claude/skills directory at its root` / `Claude Code loads the main checkout’s project skills` / `The same read-through covers .claude/agents and .claude/commands`）
- **★worktree 是“文件与分支隔离”，不是“仓库副本隔离”**：它有自己的文件和分支，但 git 命令写的是主仓库的共享 `.git` 目录；在 worktree 子目录里启动 `claude`，默认会因 `index.lock` 失败。→ 判据：**要在 worktree 里跑 git，就从 worktree 根启动**；把 worktree 当“另一个 clone”会撞共享索引锁。
- **★在 worktree 里点“以后不再问”会把权限写回主检出，并作用于所有 worktree，且删除 worktree 后仍保留**：项目级插件也从主检出加载。→ 判据：**不要把 worktree 当权限隔离边界**；一次放宽是全仓所有 worktree 一起放宽，验收要查主检出的 `.claude/settings.local.json`。
- **★worktree 没有自己的 `.claude/skills` 时会读穿主检出的技能、agents 与 commands**：有自己目录时只加载自己那份。→ 判据：**“worktree 里没这个技能”先看是不是读穿到了主检出**；反过来，主检出里未跟踪的技能可能悄悄进入隔离会话。
- **与 `r1144A` 的分工**：那条管子代理 worktree 从默认分支拉、不是父 HEAD；本条管**共享 `.git`/插件/权限/技能读穿四类状态**，重叠约 20%，独有增量 >75%。→ **提升层**：工具（worktree 隔离语义）/ 工作流（并行会话治理）/ 可复用 Skill（worktree 边界检查单）。触发词：worktree shares .git、index.lock、project plugins、permission approvals、survives worktree removal、read-through skills。

## r1228C-2 · worktree 清理只认 git 可见的工作：被 gitignore 的 `.env` 不算“有工作”，干净退出会被自动删除；`-p` 无退出提示还留锁（来源：同上 `7bbb170a504d`；逐串命中 `Claude checks for work: changed or untracked files, uncommitted work inside checked-out submodules, and new commits` / `Your gitignored files` / `don’t count, so you can lose them at exit` / `Copy out files you need before exiting` / `for an unnamed session, Claude removes the worktree and its branch automatically` / `A named session prompts you first` / `Non-interactive runs with -p have no exit prompt` / `Claude Code leaves the lock it took on each one at creation in place` / `The sweep never releases a lock you set yourself`）
- **★清理安全检查只统计 git 能看见的改动**：changed/untracked、子模块内未提交、新 commit 才算“有工作”；`.env` 这类被 ignore 的运行时文件不计入，退出时可能直接丢。→ 判据：**退出前先把 gitignored 的密钥/本地配置拷出去**；系统说“clean”不等于没有你要留下的东西。
- **★命名与否决定是否给你反悔机会**：无名会话在 clean 时自动删 worktree 与分支；命名会话会先询问，便于保留。→ 判据：**要保留现场就给 worktree 命名**；临时无名只适合确定不回收的探索。
- **★`-p` 非交互没有退出提示，也不清理 worktree，创建时加的锁会留到后续 stale-lock sweep**：要手动 `git worktree remove`，被锁先 `git worktree unlock`；你自己用 `git worktree lock` 加的锁，sweep 永不动。→ 判据：**批处理跑完要单独收尾**；不能假设“进程退出=工作树已清”。
- **与既有“清理被拒绝不 `--force`”条的分工**：那条管“有未跟踪文件被拒时给三选一”；本条管**被 ignore 的文件根本不触发拒绝、反而最容易被静默删除**，以及命名/`-p` 的清理差异。→ **提升层**：工作流（worktree 退出与回收）/ 安全（本地密钥防丢）/ 可复用 Skill（退出前检查单）。触发词：gitignored files don’t count、.env lost at exit、clean worktree auto-remove、named session prompts、-p no exit prompt、worktree lock、stale-lock sweep。

## r1312B-1 · 后台空闲不是"间隔调大"：先选触发源再选机制，扫描搬进调度器仍是轮询（来源：GitHub `paperclipai/paperclip`·`rules/sleep-aware-background-work.mdc`，SHA `07316a53dd43ef344cba7a82c91044d3034bd16a`，2026-12-14 r1312B 经 GitHub MCP 实拉；逐串命中 `Choose the trigger before the mechanism` / `An idle subsystem must not repeatedly query the database or contact another service merely to discover that it is still idle` / `Putting the same scan behind the scheduler is still polling` / `A larger interval or .unref() does not establish idle behavior` / `An unconditional nextRunAt = now + interval is not a deadline unless a real obligation requires it`；全库 `setInterval` 0 · `sleep blocker` 0）
- **★先问"没变化时到底有没有义务"，再选机制**：本地状态变化或操作完成 → 直接调用/事件/promise/完成回调；数据库写入产生工作 → 由支持的写入方给事务感知通知；例行任务、过期、重试 → 把**真实的下一截止时间**登记到共享调度器；交付/清理/认领/写入尚未落定 → 恢复动作**绑在那一件具体义务**上；要扛住重启 → 启动/恢复时从既有权威数据源**重建**。→ 判据：**这张表填不满，就说明你其实只想"定期看看"**，那不是义务，是不安。
- **★把同一个扫描搬到调度器里，仍然是轮询**：`setInterval`、递归 `timeout`、sleep 循环、心跳回调扫空队列，换个外壳都不改变本质；`.unref()` 或把间隔从 1 分钟改成 10 分钟**都不建立空闲行为**。→ 判据：**"更便宜的轮询"不是解法**——判据是"没有义务时是否完全不再查"，不是"查得少了"。
- **★无条件的 `nextRunAt = now + interval` 不是截止时间**：截止时间必须由真实义务推导；没有待办、没有未落定写入、没有未来义务，就**不该有排定的扫描**。→ 判据：**定时器的存在本身要能回答"它在等哪件事"**，答不出就该删。
- **★"配置了"和"有历史完成记录"都不该让空闲 worker 继续扫**：这是最常见的假活跃来源——空配置照样查、跑完的历史行还留着触发下一次。→ 判据：安静状态的三种用例（无配置 / 已配置但空闲 / 保留完成历史）都要各测一遍，只测"空闲"漏掉两个。
- **★混合职责要拆开**：事件到了就交付；**只在失败后或义务仍在时**才排重试。把"交付"和"重试"写在同一个循环里，等于给正常的空转加了一条永不停的路径。
- **分工**：r1226B-1 管**唤醒源的种类**（CRON/PUSH/POLL 三分类、空闲不烧模型）；本条管**每一种义务该配哪种机制、以及"看起来安静"不算安静**，重叠约 40%，独有增量 >55%。
- **提升层**：工作流（后台义务路由表）／工具（共享调度器与截止时间语义）／可复用 Skill（安静三用例）。触发词：trigger before mechanism、空转不查库、调度器里仍是轮询、.unref() 无效、nextRunAt 不是 deadline、安静三用例、混合职责拆开。

## r1312B-2 · 唤醒由"成功对账"消费，不由"收到通知"消费；事务内先登记意图，savepoint 不是外层提交（来源：同上 `rules/sleep-aware-background-work.mdc`，SHA `07316a53…`，2026-12-14 r1312B 实拉；逐串命中 `A wake is consumed by successful reconciliation, not notification receipt or a skipped run` / `Await intent registration before the relevant write in its transaction` / `A nested savepoint release is not an outer commit` / `one empty query or elapsed timeout cannot prove an uncertain write will not commit later` / `Existing rows remain durable truth; notifications are hints to inspect them` / `Do not add a table per timer`；全库 `对账` 22 均为财务/口径语义，无"唤醒消费条件"用法）
- **★唤醒的消费条件是"对账成功"，不是"通知收到了"也不是"这轮跑过了"**：扫一轮、跳过、收到通知都不算消费；只有把变更真正对平才算。→ 判据：**扫描期进来的变更、drain 开始后的第一次写入、失败后重试又落进 drain 的工作，都必须保留并被后续处理**——"我扫过了"是最常见的丢单方式。
- **★暂停期间不许用被动 `hasPending` 探针重新引入周期 SQL**：暂停就该真的停，恢复后仍要处理被保留下来的工作。→ 判据：**"暂停"要看有没有查询在跑**，不是看标志位。
- **★意图登记要在写之前、且在同一个事务里**：先 `await` 登记意图，再做相关写入；**嵌套 savepoint 的释放不等于外层提交**。→ 判据：**"我写了"和"别人能看见"是两件事**，中间隔着提交。
- **★不确定的写入要保持不确定**：一次空查询、一段超时，都**不能证明**一个结果未知的写不会稍后提交；在事务协议给出结算之前，状态必须停在"不确定"。→ 判据：**把超时当失败，会写出"已经不存在的行其实刚被插入"这类双写**。
- **★权威数据是行，通知只是提示**：既有行才是真相，通知是"去看一眼"的提示；不要为每个定时器建一张表，也不要把恢复记账穿到调用方去。→ 判据：**通知丢了只该导致"晚一点发现"，不该导致"永远不知道"**。
- **★生产者要算全**：进程内通知覆盖不到其他副本、独立 SQL 写入方、没有入口的外部事件——删掉它们唯一的恢复路径前，必须先有替代契约。→ 判据：**"我这边收到了"只证明我这边的生产者**。
- **分工**：`ei-reliability` 既有条管失败重试与幂等边界；本条管**唤醒的消费语义与事务可见性**，重叠约 30%。
- **提升层**：工具（事务内意图登记）／工作流（对账消费与暂停语义）／可复用 Skill（不确定写入三问）。触发词：wake 由对账消费、skipped run 不算消费、hasPending 探针、intent 先于写、savepoint 非提交、不确定写入、通知只是提示、生产者算全。

## r1312B-3 · 三种"安静"是三个不同断言：worker 静默 / 数据库断开 / 主机真的睡了；进程内调度器叫不醒停机的机器（来源：同上 `rules/sleep-aware-background-work.mdc`，SHA `07316a53…`，2026-12-14 r1312B 实拉；逐串命中 `Worker quiet, DB disconnect, and actual host suspension are separate claims` / `The in-process scheduler cannot wake stopped compute` / `nextWakeAt() covers registered tasks; it is not proof that Cloud has persisted an alarm` / `why an event or deadline is insufficient, the active scope, cadence/backoff, stop condition, and sleep impact` / `Preserve unsupported obligations as blockers` / `Do not change a business deadline merely because it was inspected`；全库 `闹钟` 0 · `静默断言` 0）
- **★别把三件事说成一件**：worker 不再干活、数据库连接释放、主机真的挂起，是**三个独立断言**；单元测试只能证明第一个。→ 判据：**"省了钱/能睡"这类结论必须有部署级证据**，单测、内部截止时间、日志安静都不算。
- **★进程内调度器叫不醒已停机的机器**：`nextWakeAt()` 只覆盖"已注册的任务"，**不证明云侧真的落了闹钟**，也不证明所有工作都被登记进去了。→ 判据：**"我排了"和"它会在那个点醒来"是两件事**；放宽睡眠阻塞前，必须核对真实的持久唤醒与准入契约。
- **★不支持的义务要保留成阻塞，不许为了"看起来安静"丢掉**：业务截止时间**不能因为被检查过一次就被改掉**，未完成的工作也不能为了宣布安静而丢弃。→ 判据：**安静必须是"确实没事"，不能是"我把它藏起来了"**。
- **★轮询例外要带五件证据**：为什么事件或截止时间不够、活动范围、节奏/退避、停止条件、对睡眠的影响；外部源对账在未配置/停用时必须停（"配置过"本身不是豁免）；必需的周期对账仍走共享调度器，不能借例外新开一个独立维护定时器。→ 判据：**没有这五项的"这里必须轮询"就是没论证**。
- **★别机械地见定时器就判死刑**：调度器内部的定时器、活跃请求的超时、内存空缓冲检查，要按**真实的 SQL/网络/CPU/连接影响**评估，而不是看有没有 `setInterval`。→ 判据：**判据是副作用，不是语法**；反过来，长期"以防万一"的恢复扫描也不能借这条留下。
- **分工**：r1226B-1 把唤醒放在模型外；`wb-context-compressor` 管上下文压缩的触发与预算；本条管**"安静/睡眠/省钱"三个断言的证据边界**，重叠约 25%。
- **提升层**：工作流（睡眠与唤醒的验收口径）／工具（持久唤醒契约）／可复用 Skill（轮询例外五问）。触发词：worker quiet ≠ DB disconnect ≠ host suspended、进程内调度器、nextWakeAt 不是闹钟、义务保留成阻塞、例外五要素、按副作用不按语法。

## §r1378H · 编排器-工人模式 Orchestrator-Workers（OI · 2026-12-16 实拉，≥2 独立域一手，3 独点；全文见 `references/r1378H_编排器工人模式.md`）
- **独点1 · ** orchestrator 拆任务→并行委派 worker→收到全部回报才综合；worker 只给 web_search/web_fetch（读不可信网页=可控爆炸半径），orchestrator 自身不给工具只读报告——能力最小化即安全边界。★orchestrator 看不到 worker 的 system prompt，create_agent 只收名字+任务串，两者对 worker 行为的描述须人工保持一致（服务端不强制）。
- **独点2 · ** predefined_agents 列表在 orchestrator 创建/更新时快照，改 worker 定义须同步重建 orchestrator；inline_agents/workflows 默认开，须显式 disabled 才让所有委派走指定 worker。orchestration mode 不是 API 参数——由 effort 值 + 对话中途 system message（提醒/退出）+ 工具描述里的持续同意组成，顶层 system 不变故缓存前缀完整。
- **独点3 · ** 选型：需事后跟进或指定专家用 subagent（委派仅一层深、单会话≤25 子线程含空闲，顾问/工作流线程另计）；多部分并行/长任务/审计/迁移/深研用 dynamic workflow（程序化传上下文与结果、主会话腾出与用户沟通、运行结束即归档）。MAX_CONCURRENT 与 MAX_TOTAL_SUBTASKS 分开设，让它规划大量待办而不一次全启。

> 来源：Anthropic《多智能体编排》platform.claude.com/docs/zh-CN/managed-agents/multi-agent（2026-12-16） · Anthropic Cookbook《Orchestrator pattern: big models for planning, small models for execution》（2026-12-16） · Anthropic《构建编排模式》platform.claude.com/.../mid-conversation-effort-example（2026-12-16）。判重：标题/定位/refs/module-memory/co-learn 五重锁真空，四态=增（加厚现有）。

## §r1381H · Gossip 协议与 SWIM 故障检测（OI · 2026-12-16 实拉，≥2 独立域一手，3 独点；全文见 `references/r1381H_Gossip协议.md`）
- **独点1 · ** ★去中心化成员/状态传播：每轮每节点随机联系 k（常1-3）个对等节点，带宽 O(k) 与 N 无关，无单点故障；O(log N) 轮收敛（ epidemic 模型：阶段1感染倍增、阶段2未感染按 e 衰减）。代价=最终一致性而非立即一致。
- **独点2 · ** 两种模式分工：Anti-entropy（反熵，周期比对摘要如 Merkle 树做修复、保证收敛，适合漏更新修复）vs Rumor-mongering（谣言传播，新消息热列表快速扩散+自然冷却，适合实时状态广播）。SWIM 故障检测用 indirect ping（A 探 B 失败请 C/D 代探）消除局部网络抖动误判——★超时不能证明节点死亡（丢包/过载/分区/暂停可同因）。
- **独点3 · ** 与编排器-工人（§r1378H）分工——那条管任务拓扑与委派，本条管节点成员发现/故障检测/状态最终一致。应用于 Cassandra/Consul/Dynamo；UDP 优先（免握手开销）。

> 来源：Cornell CS《Epidemic Protocols/Gossip is Good》讲义（Demers Xerox PARC 1987、抗熵数学推导） · bytedepth.cn Gossip与SWIM 深度解析 · Tencent Cloud Gossip协议详解（六度分隔/fan-out） · tinycto.tv Scuttlebutt 反熵收敛。判重：全库 0 命中，四态=增。

## §r1384B · 服务网格 Service Mesh：治理与业务解耦（OI · 2026-12-16 实拉，≥2 独立域一手，3 独点；全文见 `references/r1384B_服务网格.md`）
- **★治理能力与业务代码解耦：sidecar 拦截=横切关注点外置**：Envoy 以 sidecar 与业务同 Pod 调解所有入/出站流量，治理（发现/负载均衡/熔断/重试/故障注入/百分比分流/mTLS/遥测）全在代理层、业务零改动；控制面 Istiod 把高级路由编译成 Envoy 配置运行时下发，数据面只执行。判据：跨 Agent/工具的通用治理下沉统一代理/中间件层，不每个技能各自实现（与 §r1219H 竞争消费者、§r1378H 编排器-工人分工：那些管拓扑与队列并发，本条管横切治理解耦）。边界：sidecar 注入失败则全部治理静默失效，须把"是否被代理接管"列入体检项。
- **★流量治理即编排：分流/金丝雀/故障注入是同一套路由规则**：VirtualService 的 route[].weight 表达加权分流、DestinationRule subsets 定版本，同一套路由 API 还能做超时/重试/熔断/故障注入来测服务间故障恢复兼容性。判据：把发布/降级/混沌统一建模为可声明可下发的路由规则而非散落代码 if（与 EI 熔断 r1378C/蓝绿 r1381C 分工：那些是单执行体可靠性，本条是跨服务治理规则统一编排下发）。
- **★mTLS 零信任把身份绑到工作负载而非网络位置**：自动 mTLS + PeerAuthentication(STRICT) + AuthorizationPolicy 让"谁能访问谁"基于 ServiceAccount 身份而非易变 L3/L4 IP。判据：多 Agent/工具协作用工作负载身份授权、不靠 IP/网段。与 SI 的 OAuth PKCE(r1378)分工：那条管用户授权码流、本条管服务间最小权限与身份绑定。
- 来源：Istio 官方架构(v1.17/v1.5) + 流量管理官方 + java-stackview mTLS零信任 + kubernetes-handbook。判重五重锁 SKILL 正文 0，四态=增。

## §r1398A · 领导者选举与脑裂防护（OI · 2026-12-17 实拉，≥2 独立域一手，3 独点；全文见 `references/r1398A_领导者选举与脑裂.md`）
- **独点1 · ** ★选主正确性是三件套不是一招：多数派投票（任意两多数派必重叠→同 term 至多一主）+ 单调递增 epoch（旧主重现时过时编号暴露其已失权）+ 共享资源 fencing token（拒绝旧 epoch 命令写入）。Bully(Garcia-Molina1982) 按最高 ID 自宣，网络分区时每子集各选一主、高 ID 不稳致选举震荡——是教学工具非生产选择。
- **独点2 · ** Raft 选主：超时→term+1→candidate→投自己+并行 RequestVote；同 term 获**全集群多数票**才胜出；★随机化超时(150–300ms)是防 split vote 核心（论文曾试 rank 排名因可用性边角案例放弃）；voter 响应前持久化 term/vote、查日志新鲜度，candidate 只统计当前 term 不同票——「投票计数器本身不是 Raft」。
- **独点3 · ** 判据：单实例任务（定时/migration/全局清理）用选主+租约授权，旧主复活后靠 fencing 写不进共享资源；★超时不能证明节点死亡（分区/过载/暂停同因，与 §r1381H 同源）；与 §r1378H 分工——那条管任务拓扑、本条管「谁有资格做唯一写者」，与 §r1384B 分工——那条管治理下发、本条管权威单点选主。
- 来源：Raft 官方 raft.github.io + Raft 论文 PDF(§5) + UIUC CS425 讲义(Bully/2T/4T) + 玻尔百科(脑裂/epoch/fencing/租约) + ScaleWiki +百度百科霸道算法 + Wikiwand Raft 中英（2026-12-17 逐字）。判重五重锁全库 0 专节，四态=增。

## §r1413A · 工作窃取调度 Work Stealing（OI · 2026-12-18 实拉，≥5 独立域一手，4 独点；全文见 references/r1413A_工作窃取调度.md）
- **★LIFO 本地 + FIFO 偷取**：每 worker 自有 deque，spawn 把 continuation 压底部、自己跑子任务（busy-leaves）；owner 底部 pop 无锁，thief 随机选受害者从顶部 steal。Cilk-5 THE 协议：owner 乐观 pop、仅近空冲突才加锁，同步成本转到 thief 关键路径。方向相反且都必要：本地 LIFO 保缓存局部性，偷取 FIFO 一次搬最多工作。
- **★可证明界 E[Tp]=T1/P+O(T∞)**：偷取期望 O(P·T∞)、空间 S1·P；work law + span law 给下界，随机化补非贪心损失到期望最优常数因子。判用条件=并行松弛 T1/(P·T∞)≫1，此时偷取罕见、加速比近 P；粒度 <1μs 开销超有效工作、>10ms 负载迟钝，用 sequential cutoff。
- **★deque 谱系与边界**：ABP 无锁固定数组可溢出→Chase-Lev 可增长；THE owner 常路径少量内存操作；child stealing 易做库但丢串行序与空间界；steal half / locality-aware 各解一类偏斜。无中心队列、调度在线分布式，两次偷取间按程序串行序。
- 来源判重：Cilk-5 官方论文 + algorithm.tamnd + MIT2025 + LNCS8806 Lace + Edgepedia + chipfoundry 术语页，全库「工作窃取」0 专节。与 r1398A 选主/r1378H 编排器工人/r1400C 递归派发分工。

## r1440B-1 · 多 agent 的收益要在"受控对比"里证：新骨干上单 agent 常打平还更便宜（来源：arXiv 2612.28759《What Do Additional Agents Buy?》，2026-12-17 提交，4 类任务 × 4 骨干（Sonnet 4.6/5、Gemini 3.8 Flash、Qwen3-235B），2026-12-19 r1440B 实拉；逐串判重 `受控对比` 命中 3 处旧条目但均为"评测方法论"，`单 agent 先优化` 0 · `up to three times cheaper` 0）
- **★默认先优化单 agent，除非有受控对比证明多 agent 更值**：在最新骨干（Sonnet 5 / Gemini 3.8 Flash）上，**单 agent 打平或超过所有多 agent 系统**，且最多便宜 **3 倍**、中位延迟低 **3 倍**；优化器同时搜两种结构时，通常返回单 agent。
- **★同等 test-time compute 下，多 agent 没有额外红利**：把预算对齐后"同一工作流放进一个上下文"不输任何多 agent 结构；SWE-bench Lite / WideSearch / ADRS / SkyDiscover 上单 agent 也打平或超过已发表的人类设计多 agent（含自称 SOTA 的系统）。
- **★多 agent 只在"弱骨干"上真赢**：仅 Sonnet 4.6 与 Qwen3-235B 这类较旧/较弱模型上，多 agent 靠"新鲜子上下文"抵消长轨迹里的早停与精度平台期才占优。→ 判据：**收益来自"换新上下文"而不是"多角色"**；要拆子上下文，先试一次上下文重置/清空，再决定是否真上多 agent。
- **判据**：报多 agent 方案必须附"同预算单 agent 基线"；说不出多出来那部分买到了什么（更便宜/更准/更低延迟），就不加 agent。**提升层**：工作流（架构选择）/ 模型（骨干相关结论）。触发词：SAS vs MAS、受控对比、换新上下文、3 倍便宜、先单后多。

## r1442B-1 · 多 agent 讨论先把"谁手里有什么"广播出来：共享事实会被回声放大，加人只会更差（来源：arXiv 2612.24280《More Agents, More Echo: Why LLM Multi-Agent Systems Overlook What Only One Agent Knows》，2026-12-16 提交，2026-12-19 r1442B 实拉；逐串判重 `hidden-profile` 0 · `back-channel` 0 · `指纹广播` 0 · `echo` 61 处均为旧文泛称）
- **★失败有名字：隐藏轮廓陷阱（hidden-profile trap）**。正确事实分散在各 agent 手里、而大家共享的事实指向别处时，系统跟共享事实走；**加 agent 不是加信息，是给共享事实再加一遍权重**。
- **★根因是"回声"，且是系统自己制造的**：agent 把消息花在"接收方已经知道的事"上，每加一个 agent 就把每条共享事实再复述一次，共享事实的权重随规模线性增长——信源之间的相关性由系统结构产生，不是数据本身的偏差。
- **★补救不需要训练，只需要一条回信道**：各 agent **广播自己持有事实的 8 字节指纹**，只转发"某个接收方没有"的事实，每个事实在决策里只出现一次；可插入任何协议（文本或潜空间），也适用于 orchestrator-worker。
- **数字**：Gemma 30.0%→**93.8%**（超十个基线），Qwen3.6-Plus 20.7%→**96.6%** 且 token 更少；17 个 Gemma agent 时仍 >91%，默认协议已跌到 **10.2%**。
- **判据**：多 agent 汇总前先建"持仓清单"（谁有什么），只传缺的；要论证"加 agent 更强"之前先排除回声——否则规模只是在放大重复。**提升层**：工作流（多 agent 汇总协议）／可复用 Skill（持仓清单＋指纹转发）。触发词：hidden profile、echo、back-channel、shared facts。

## r1473C-2 · 记忆策略要拆成六个可枚举旋钮，而不是一段自由提示（来源：arXiv 2612.29028 MemDirector，2026-12-17）
- **问题**：长期记忆系统靠"场景专用提示词 + 手工配置工作流"取得好成绩，但记忆特性或任务要求一变，就得重新做策略工程——**自由指令换不来可迁移的策略**。
- **结构化旋钮（六项）**：把"技能"定义成同时指定 **写作偏好 / 冲突策略 / 主题策略 / 检索模式 / 融合策略 / 回答策略** 的结构化对象；每一项**下发到执行管线的对应阶段**，实现 **finite and verifiable control**，不依赖自由文本。
- **共享底座**：信息表示为 **Faceted Memory Units**（分面记忆单元），相关或**冲突**单元通过**持久的主/次主题链接**组织——冲突不是靠"覆盖"解决，而是留下两条并带关系边。
- **路由器怎么学**：最优技能没有直接标注 → 先用**效用排序的教师示范**初始化路由器，再用端到端问答效用 + 格式合规作奖励做 GRPO 优化。
- **判据**：① 记忆系统出问题先定位是**哪个旋钮**错了（写偏好？冲突策略？检索模式？），而不是重写整段提示；② 冲突信息必须**双份保留 + 关系边**，单值覆盖会丢掉"曾经有过另一种说法"；③ 换场景只换旋钮组合，不重做管线。提升层：工作流（策略分层）/ 可复用 Skill（记忆技能对象）。

## §r1489I · 一致性哈希：节点增删只搬 K/N 键（OI · 2026-12-20 实拉，HSM讲义+pproenca+TASTEDEV+Vetora+Wikipedia+Archon ≥5 独立域一手；全文 `references/r1489I_一致性哈希.md`）
- **★独点1·问题与不变量**：hash(key)%N 在 N→N+1 时搬 (N−1)/N 键（N=100 搬99%）→缓存全冷风暴；一致性哈希（Karger1997 STOC）键与节点都上环、顺时针找首个节点，增删只搬 K/N（理论最小：新节点必须拿到 1/(N+1) 的键）。
- **★独点2·虚拟节点**：每物理节点 100–256 vnode 使份额是多个小弧之和而均匀化（Dynamo=150、Cassandra=256）；生产甜点 100–500 vnode 负载 std 3–5%。实证 10万键 10→11节点：mod 搬90.9%、1vnode 搬12.2%但最忙2.25×、100vnode 搬8.2%最忙1.20×。
- **★独点3·替代谱系**：Rendezvous/HRW（无需环、易加权）、Jump CH（零内存但只能末尾追加删）、Maglev（负载均衡器、重建贵）、Bounded-load（封顶(1+ε)均值）。固定分片数/无状态直接 modulo 更简单。落地：ketama/DynamoDB/Cassandra/Akamai/Nginx/Chord/Discord。与 r1381H Gossip 互补（Gossip 管谁在、本条管键归谁）。
- 判重五重锁全库0专节；四态=增。触发词：一致性哈希、consistent hashing、虚拟节点、hash ring、Karger、HRW、Jump hash、ketama、最小重映射。

## §r1574B-3 · 电脑操作 agent 分三角色：规划者提步骤、执行者动手、评估者判达标；评估者跟规划者同配置、不与执行者同源（全文见 `references/knowledge-base.md` §r1574B-3，本行仅留路由）
- 要点（来源：GitHub `NVIDIA/NOCA` README（SHA `f6356a4eb498487c78a91bd8b96bd8d78aa1f36a`，Apache-2.0，2026-12-24 r1574B 经 GitHub 工具实拉；逐串命中 `a planner proposes steps, executors act through computer, browser or terminal tools, and an assessor evaluates results against task requirements` / `The assessor uses the planner model configuration` / `planning and execution roles can use different OpenAI-compatible endpoints` / `saves the edited photo and checks the file`）：**评估者必须与执行者分离**（执行者自己判自己＝没判），且评估者沿用**规划者**那套配置而不是执行者那套；规划与执行可换不同端点；**每个动作后读回产物自验**——示例轨迹是"保存后立刻 `ls`＋读图看尺寸/格式"，不只信工具返回码；`Lite` 模式（无模型直控）留作基线，用来判断"分数是模型挣的还是流程给的"。提升层：工作流（角色分工）／可复用 Skill（自验清单）。
- **r1597B-6** 父 agent 来不及读，子 agent 的中断状态会随再次重启丢失：状态要落盘先于重启（来源：openclaw releases 2026.12.17 §Messaging（PR #217128）；逐串命中 `Fixes parent agents missing an interrupted subagent’s status when the Gateway restarts again before the parent can read it.`）→ 全文见 `references/knowledge-base.md` §r1597B-6；本行仅留路由。
