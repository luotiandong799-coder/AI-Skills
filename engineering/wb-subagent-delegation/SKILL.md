---
name: wb-subagent-delegation
description: 规范多 Agent 委派准入、主控复杂度分诊（L0-L2）、执行拓扑、六要素任务书、团队档案（Roster）编译核对与群策公告板编队：主控定边界按三层验收并守 3 次运行预算，子代理交结构化证据。适用：并行子任务委派、写任务书、建多 Agent 团队档案、公告板群策与验收重派。不适用：单线快速任务（主代理直接做）、8 岗领域角色路由（转 personal-ai-employees）或静态拆工单（转 to-tickets）。
version: 3.1.0
agent_created: true
module: OI
modules: OI
---
# 子Agent委派纪律（能一次完成就不要拆多个Agent）
## 核心判断
调用多个Agent是手段不是目的。多数任务主Agent直接做更快、更省、更少出错。**只有"真能并行"或"明显提效"才委派**——这与 `personal-ai-os` 的"最短路径"和 AGENTS §0.12 的反过度流程化一致。
## 何时委派（准入） · （全文已下沉 references/knowledge-base.md 同名小节，r1460A-1 正文预算下沉）
## 主Agent职责（四件必须做）
1. **定目标**：一句话说清总目标 + 验收标准；说清"哪些算完成"。
2. **拆 + 分工**：拆成最小独立子任务；每个子Agent的**范围、输入、输出契约、截止产物**写死，且边界**不重叠**。
3. **派发**：用 Agent 工具；prompt **自包含**（含背景、范围、返回格式、明确"不该碰哪些已由他人负责的领域"）。
4. **汇总**：统一**去重、冲突检查、最终整合**成一份交付物，并对受影响结果重新核对。
## 子Agent职责
- 只处理分配到的明确范围，**不重复调查其他子Agent已负责的领域**（派发时显式列出"你不该碰 X/Y"）。
- 返回**结构化结果**，固定字段便于主Agent直接拼接去重：
  - `结论`：直接给答案
  - `关键事实`：事实性内容
  - `证据来源`：出处 / 文件 / 页码 / URL
  - `未覆盖`：哪些没做到
  - `不确定项`：标注假设 / 待验证 / 信息不足
- 失败或超出范围 → **显式回报**，不编造、不静默跳过、不伪装完成。
## 与现有技能分工（全文见 references/knowledge-base.md）

## r1202B-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1458C-1 正文预算下沉）
## 群策公告板编队（合并自 agent/dsh-swarm-orchestration；原插件 dsh-swarm-board@0.17.2）（全文见 references/knowledge-base.md）

## 失败处理
- 子Agent失败 / 超时：主Agent先**重试一次并收紧范围 / 澄清输入**；仍失败则主Agent**自己补做该块**或明确标注"未覆盖 + 原因 + 可继续位置"。
- **严禁**：为"继续执行"掩盖子Agent真实失败；把未完成的块伪装成已完成；把冲突块擅自选边不报。
- 整合后必须对**冲突块与受影响结果重新核对**（尤其多个子Agent结论互相打架时）。
## r1210C · 多 agent 协调面（五表任务树 / 沙箱隔离 / 双监控 / 难度重估）— 全文见 `references/kb/012.md` §r1210C

## r1214B-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1460A-1 正文预算下沉）

## r1214C-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1462C-1 正文预算下沉）
## r1221A-3 · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）

## r1221B-2 · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）

## r1221C-1 · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）
## r1237A-3 · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）
## r1238C-2 · 全文已下沉至 references/knowledge-base.md
## r1239A-1 · 全文已下沉至 references/knowledge-base.md
## r1239C-1 · 动态工作流把「计划」移进脚本：与子代理/技能/团队的五行分工表，`ultracode` 只认人类输入，保存位置有就近与符号链接规则（来源：Claude Code《Orchestrate subagents at scale with dynamic workflows》`https://code.claude.com/docs/en/workflows.md` 6,761 词，2026-12-11 r1239C 本轮实拉；逐串命中 `A dynamic workflow is a JavaScript script that orchestrates many subagents at once` / `the orchestration itself` / `Script variables` / `Resumable in the same session` / `The keyword is an opt-in only in a prompt you type yourself` / `Workflow(<name>)` / `the project one runs` / `or the target file is a symlink` / `a global named args`）
（全文已下沉 references/knowledge-base.md 同名小节，r1470A-3 正文预算下沉）
## r1243B-2 · 被停的子代理不再自报完成，改由父收一条系统通知（全文见 references/knowledge-base.md）

## r1251B-1 · 交接摘要即新会话提示词：脱敏、引用而非复制、附"建议技能"（来源：GitHub `mattpocock/skills`·`skills/in-progress/claude-handoff/SKILL.md`，2026-12-12 实拉 1,424 字符；逐串命中 `background agent`=0 / `becomes the prompt`=0 / `claude --bg`=0）

- **★ 同一份摘要背两个用途**：既是人读的交接文档，又是新 agent 的初始提示词。因为它**会变成提示词**，凡是不能进提示词的内容必须先删——API key、密码、个人身份信息一律脱敏。脱敏不是礼仪，是这份文件能不能被当 prompt 用的前提条件。
- **★ 不复制已有工件，只引用**：spec / plan / ADR / issue / commit / diff 一律按**路径或 URL** 引用，摘要只写"接得住"的部分（做到哪、卡在哪、下一步）。否则摘要与工件形成双源，工件一改摘要就撒谎。
- **★ 附"建议技能"节**：摘要里点名下一个 agent 该调用哪些 skill。交接不只是交状态，还要交**工具选择**——不给这一节，新会话得把"该用什么"重新判断一遍，前面省下的上下文又花回去。
- **★ 用文件传参，别用命令替换**：把摘要写成文件后把**文件路径**作为参数交给新会话/后台 agent；`-- "$(cat summary.md)"` 这种写法会让 shell 执行摘要正文里的反引号与 `$`，把文档当代码跑。
- **★ 命名可检索**：启动后台/接续会话时必给描述性名字（如"修登录 bug"），名字会出现在任务列表、会话选择器、终端标题；无名会话等于事后找不到。
- **★ 按下一段用途裁剪**：若调用方指定了"下一会话要干什么"，摘要就按那个用途裁剪，而不是把整段历史平铺。

**分工**：本条管"交接物怎么写、怎么递"，不重复 `wb-context-compressor` 的压缩比与折叠策略。**提升层**：工作流层（交接流程）+ 工具层（后台/子 agent 的启动参数与命名）。**触发词**：交接、handoff、新会话接续、后台 agent、跨会话继续。

## r1252B-2 · 跨 agent 的"发送权"不等于"读历史权"：allow 要双方命中、`send: []` 是拒绝、删 agent 只剪精确 id（来源：docs.openclaw.ai `gateway/config-tools/sessions-and-subagents.md` 13,330 字符，2026-12-12 r1252B 本轮实拉；逐串命中 `Both the requesting agent and the target agent must match an entry` / `Exact ids are case-sensitive; wildcard patterns are case-insensitive` / `It does not remove existing read access` / `send: []` / `an empty send is not allow-all` / `A match permits sessions_send even under self, tree, or agent visibility; it does not widen other tools` / `Deleting an agent prunes its exact ID from these lists; an emptied list remains [] (deny), and wildcard rules remain`）

- **★允许通信是"双向命中"，不是单边白名单**：请求方与目标方都必须命中 `allow` 条目，任一方不在名单即拒绝。→ 判据：**只给发起方开口子等于没设权限**——被调用的 agent 也有自己的入边策略；排查"发不出去"时两边都要看。
- **★精确 id 区分大小写、通配规则不区分**：`allow` 里的确切 agent id 大小写敏感，`*` 类模式大小写不敏感。→ 判据：**写错一个字母的精确 id 是"静默拒绝"**，不会报"未找到"；用通配省心，但要接受它连带放过大小写不同的同形 id。
- **★`send` 只授"请求-回复"，不授"读历史"**：给某 agent 配 `send: ["ops"]` 后它能向 `ops` 发一句并拿到这次回复，但**双方都没有对方历史访问权**；要让发送成立，`tools.sessions.visibility` 必须保持在 `all` 以下。→ 判据：**"能对话"和"能翻聊天记录"是两条不同的权限线**；把发送当读权限开放，是最常见的越权。
- **★空列表是"拒绝"，不是"全放"**：`send: []` 明确禁止该 agent 发起普通跨 agent 发送，即使 `visibility: "all"` 也不放行；省略 `send` 字段才继承全局策略。→ 判据：**空数组语义必须是 deny**——把它实现成"未配置=放行"会在收紧权限时反向外扩。
- **★删 agent 只修剪精确 id，通配规则保留**：删除某个 agent 会把它在名单里的**精确 id** 移除，删空后列表仍是 `[]`（拒绝），`*` 规则不动。→ 判据：**清退一个 agent 后要复查通配条目**，否则它被 `*` 继续放行；"列表变空"不等于"权限关闭"。
- 与既有条分工：既有条管 agent 间默认开启、用 `enabled/allow` 收紧；本条补**双向命中、大小写差异、发送与读取分离、空列表 deny 语义、删除后的通配残留**，重叠约 40%，独有增量 >55%。
- 提升层：工作流（多 agent 通信授权模型）/ 可复用 Skill（跨 agent 权限核对清单）。触发词：agentToAgent、allow 双向命中、send: []、发送权≠读历史、visibility all、通配残留、删 agent 修剪。

## r1254A-3 · 审计算力按“步骤”配额，不按总量摊；开跑前先交预算单并征得同意（全文见 references/knowledge-base.md）

## r1263B-2 · 人工审批节点：首个回复即放行、按钮即分支、超时要有专用分支（来源：Dify 官方《The Human Input Node》`https://dify.ai/blog/the-human-input-node-bringing-human-judgment-into-automated-workflows`（10,777 字符，2026-12-12 r1263B 实拉；逐串命中 `the form closes as soon as the first response comes in, and the workflow picks back up` / `Each button maps to a branch` / `Web App` 与 `Email` 两种交付方式 / `Input fields can be pre-filled` / `You can set a wait duration so the workflow ends automatically if time runs out` / `configure a dedicated timeout branch`；全库 `首个回复` 1 命中、`超时分支` 14 命中但无"首答即闭"与"按钮即分支"两条））
（正文已下沉至 `references/knowledge-base.md`）

## r1269B-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1553B 正文预算下沉）
## r1272A-2 · 人接管时动作要“拒绝”而不是“排队”：接管三事件与交还后重观察（全文见 references/knowledge-base.md）
## r1274B-2 · 子代理路由是“一整条”，改任何一项都要整条应用；半旧路由比不配更糟（全文见 references/knowledge-base.md）
## r1276A-2 · 事件驱动派活：图一变就唤醒、多数唤醒派 0 个即收工、todolist（全文见 references/knowledge-base.md）
## r1276C-1 · 原子取件 + 执行锁 + 「仅提及不算派活」：并发派活的三条硬规则（全文见 references/knowledge-base.md）
## r1280C-3 · 跨会话协调不做共享内存：类型化事件 + 每目标游标 + 一次合并通知（全文见 references/knowledge-base.md）
## r1283B-2 · 多 agent 通信值不值：同预算三臂对照 + pass@n 差值 +（全文见 references/knowledge-base.md）
## r1285A-1 · 多 Agent 互聊要按「配对」限流：双向计同一对、预算覆盖全部话题（全文见 references/knowledge-base.md）
## r1287C-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1452 正文预算下沉）
## r1291A-3 · 给 Agent 的是"工作流"而不是系统凭据：写权限留在墙的另一侧（全文见 references/knowledge-base.md）
## r1293C-2 · 已下沉（全文见 references/knowledge-base.md）
## r1303C-1 · Run 只做收件箱、Task 走六态、完成权归 dispatch（全文见 references/knowledge-base.md）
## r1303C-2 · failed 只表示“没干完”，干完但结果差记 succeeded（全文见 references/knowledge-base.md）
## r1303C-3 · 收摊分三档 release / keep-open / close（全文见 references/knowledge-base.md）
## r1303C-4 · 权限提示只有人能批，拒绝必须给替代路径；只有报告/提问/停止才唤醒父（全文见 references/knowledge-base.md）
## r1306A-1 · 有界工人的交付边界：一任务一交付，交付即回执，不自我复核（全文见 references/knowledge-base.md）
## r1306A-2 · 阻塞即停并点名，越权动作白名单默认关闭（全文见 references/knowledge-base.md）
## r1310C-1 · 子代理的工具面默认是"全部"，不是"没有"：省略即继承、通配三档（全文见 references/knowledge-base.md）
## r1310C-2 · 递归在机制层切断：子代理调不了子代理，给了全量通配也看不见彼此（全文见 references/knowledge-base.md）
## r1322C-1 · 身份与名字分家：id 管路由/授权/持久化，名字只是模型可见引用（全文见 references/knowledge-base.md）
## r1326C-1 · 进入工作树不等于拥有它：enter 只认池内已注册项，exit（全文见 references/knowledge-base.md）
## r1328B-3 · 权限按“每次调用”解析、按“未来操作”生效：已跑起来的进程保留旧权限（全文见 references/knowledge-base.md）
## r1329C-1 · 远程执行的单元必须自包含：只发源码文本与 handler 名，状态靠（全文见 references/knowledge-base.md）
## r1335B-1 · 共享任务板：每条事件存整份快照、revision 做 CAS（全文见 references/knowledge-base.md）
## r1335B-2 · 任务变更不产生唤醒：要人干活就显式发消息，别指望"看板动了（全文见 references/knowledge-base.md）
## r1335B-3 · 遗留数据只用于解码与展示：历史邮箱可读但永不投递，历史消息源保留旧 id（全文见 references/knowledge-base.md）
## r1335B-4 · 模式开关：只有根能改、生效先于落盘、同一选择重试幂等、已准入的操作允许做完（全文见 references/knowledge-base.md）
## r1338C-1 · 共享会话的工具天花板按"这一轮是谁起的"装：来源判在准入时定（全文见 references/knowledge-base.md）
## r1338C-2 · 对外共享的 fork：幂等身份只绑不可变量，可变边界单独比较（全文见 references/knowledge-base.md）
## r1346B-4 · 容量按"交付单元"算、停止只扇到活动子、schema 失配不丢子结果（全文见 references/knowledge-base.md）
## r1349C-3 · 迭代预算按 agent 独立授予：子 agent 不吃父的额度（全文见 references/knowledge-base.md）
## r1350C-4 · 清会话/停止要扇出到"已摘出"的后台委托，而内部唤醒要在命令后存活并被提前（全文见 references/knowledge-base.md）
## r1352B-2 · 三类"在跑的活"必须分开计量：排空量、任务粒度负载、池占用（全文见 references/knowledge-base.md）
## r1452C-1 · 断点续跑最隐蔽的错不是丢结果，是"结果贴错请求（全文见 references/knowledge-base.md）
## r1453C-3 · 后台/分叉技能不享用会话回滚：改到哪些文件、能不能用到的工具都要事先交代（全文见 references/knowledge-base.md）
## r1458C-1 · 并行子代理多数时候不划算：贵 3.8 倍只换 1–5 个点（全文见 references/knowledge-base.md）
## r1460A-1 · 委派链的"活性"是独立攻击面：外部通道只要把验收值卡在门槛外，就能把（全文见 references/knowledge-base.md）
## r1461B-2 · 异步子代理回来的结果要按"改什么/留什么/禁什么/重验什么"四条处理：9（全文见 references/knowledge-base.md）
## r1462C-1 · 多候选工具要"分支里试、按证据采纳"：失败尝试留在隔离分支，输入（全文见 references/knowledge-base.md）
## r1465C-3 · work scope 先声明子任务边界，内联优先、按完成态编译上下文（全文见 references/knowledge-base.md）
## r1466C-1 · 满分掩盖交接失败：私有规则必须显式交底，语气无效（全文见 references/knowledge-base.md）
## r1467C-1 · 并行循环按六要素定义并版本绑定审批：新提交让旧批准与旧证据一起失效（全文见 references/knowledge-base.md）
## r1468A-1 · 上级 agent 的职责要单独测：只看最终答案会漏掉「按多数票走」和「丢局（全文见 references/knowledge-base.md）
## r1468B-1 · 并行小队优于一支大队：100 个 agent 拆成 10 队，12（全文见 references/knowledge-base.md）
## r1470A-3 · prompt-harness 边界与输出中介（全文见 references/knowledge-base.md §r1470A-3，本行仅留路由）

## r1483C-3 · 委派接口差异不稳健：可见性/摘要vs结构化/合并重读跨任务集没有一致效应（全文见 references/knowledge-base.md）
## r1483C-4 · 交接事故多发生在"收到之后怎么理解"：同名 agent 会自问自答（全文见 references/knowledge-base.md）
## r1490A-1 · 依赖按"任务名"声明、不要用整阶段屏障；并行单位是 lane（全文见 references/knowledge-base.md）
## r1491B-3 · "已确认"要三段：候选 → 独立挑战 → 第二个 agent 真跑 PoC（全文见 references/knowledge-base.md）
## r1553B-1 · 大扇出用代码脚本不画图；"收集型子代理"不报完成、不能被 steer（全文见 references/knowledge-base.md）
## r1616A-3 · 工具名是原生审批契约的一部分：子代理派发与平级消息分两个工具（全文见 references/knowledge-base.md）
## 编排型主会话（L2）：持久化 Main Agent 托管并行 Task 队列，子任务继承项目（全文见 references/knowledge-base.md）

## 主控分诊、拓扑与六要素任务书（合并自 agent/dsh-lead-dispatch v1.0.0）

- **R0 复杂度分诊**：L0 单点无歧义可回滚 → 主控直做不派；L1 模块内 ≤5 文件且待定 ≤2 → 至多两问后自做或单子代理；L2 跨模块/契约改动 → `L2-Clear` 写完备计划进拓扑，`L2-Governed` 先一次问清待决前沿（仓库事实与 GitHub 先例主控自查，绝不一轮一问）。
- **R1 拓扑三选一**：`Lead-Core`（紧耦合主控自持）· `Hybrid`（主控先冻结接缝再派正交下游）· `Fan-out`（≥3 个文件不相交正交子任务并行派发）。
- **R5 六要素任务书与 R6 预算**：必含 `Goal / Boundary / Constraints / Limits / Acceptance Criteria / Required Evidence`（上限写精确数字如「至多 3 次运行」，模板见 `templates/task-brief-r5.md`）；派完立即结束回合等通知唤醒（禁轮询/sleep）；主控按「读 diff → 核标准 → 跑验证」三层终审，同一任务书**至多 3 次运行**（首派 1 + 重派 ≤2），仍不过按 R8 任务级回退。完整 27 条反模式见 `references/dsh-lead-dispatch/dispatcher-rules-reference.md`。

## 持久化团队档案编译与事后核对（合并自 agent/dsh-agent-roster v1.0.1）

- 需长期复用多 Agent 团队人设、模型路由、工具边界与机器可执行验收门（`verify` 必带 `command` + `expectExit`）时，按 v2 空间格式（`shared-roles/<name>/AGENT.md` + `rosters/<id>/roster.yaml` → 编译 `dist/<id>-<version>.json`）落盘；事后核对**只读运行时真实存下的值**（读不到记「无法核对」禁冒充一致），细则与模板见 `references/dsh-agent-roster/guide-full.md` 及 `templates/`。

## 六模型异源互斥路由（RSI 协同与日常编队）

- **唯一主控与岗位分工**：`gemini-neon` High 唯一总控；`deepseek-v4-pro-0813` 首席架构/主提案 A（纯文本，禁视觉）；`deepseek-v4.1-flash-1214` 主执行者（不做协调者）；`glm-5.4` 独立红队审计/异源提案 B；`kimi-k3.2-flash`（日常）/ `kimi-k3.1-pro`（L2 破局）前沿调研；`qwen4-max` 多模态视觉/提案 C（取消“工作流工程师”虚职，429 耗尽期停用）；本地评估器独立终裁。
- **两条硬锁**：① **Proposer↔Auditor 异源互斥**（DeepSeek 出案必交非 DeepSeek 审，`glm-5.4` 任 Proposer 时审计换 `V4-Pro` 或 `Kimi`）；② **最小子集扇出**（日常只派 1–3 模型禁 6 级串行；全员能力排座转 `multi-agent-duel-rotation`）。全表与场景路由见 `references/rsi-six-model-heterogeneous-routing.md`，标准 Roster v2 模板见 `templates/rsi-six-model-roster-v2/`。
