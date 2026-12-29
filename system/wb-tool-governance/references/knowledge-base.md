---
name: wb-tool-governance
description: >-
  设计工具调用的执行管线治理：谁能拦、拦了能不能被撤、需要确认时怎么放行、参数能不能被改写、结果能不能被替换。用于给自己写工具/钩子/审批链、判断一个拦截点该放在管线的哪一段、排查"插件互相打架导致拦截失效"、设计一次性授权与结构化拒绝、确定内容替换与机密性边界。触发词：执行管线、pre-execute、post-execute、guard、守卫单调、allowed-once、一次性放行、参数不可改写、finalizeContent、工具结果替换、内容替换不是机密性策略。
version: 1.0.0
agent_created: true
module: EI
modules: EI,TI
---

# wb-tool-governance（工具调用执行管线治理）

**核心判断：拦截体系的可靠性不在"谁拦得狠"，而在管线的阶段顺序与每种决策的权限方向——放行可以是默认，拒绝必须不可撤销，改写参数必须有唯一权威。**

来源：`deepseek-ai/deepseek-harness`·`docs/subsystems/tools.md`（SHA `e09822597394d784db4dbcff4f258d3d3477d7ed`，2026-12-13 r1305A 经 GitHub MCP 实拉；逐串命中 `Its return type deliberately has no allow result` / `only 'allowed-once' proceeds` / `Arguments cannot be rewritten because history, audit, UI, and execution must agree` / `must be total and must not throw`）。本条只取管线的判据与权限方向，不搬其字段清单。

> **[kb-split-v2] 2026-12-26 两层索引改造**：原有 153 节 / 251549 B 正文已**逐字外置**到 `kb/` 下 5 个分片（单片 ≤60000 B，节不被切断），本文件只保留原始说明 + 分片索引。查法：先在本表定位片号 → `Grep` 该片 → 读 1 节。原文字未改、只换路径。

## 分片索引

| 片 | 文件 | 节数 | 字节 | 首节 | 末节 |
|---:|---|---:|---:|---|---|
| 1 | `kb/001.md` | 34 | 58,988 | r1305A-1 · 守卫只降不升：拒绝一旦发生，后面的插件都撤不回 | r1324C-1 · 提及是结构化引用：id 权威、label 只做展示，错误码由宿主映射而 |
| 2 | `kb/002.md` | 39 | 59,299 | r1326A-2 · 后台任务准入先问"有没有控制面"：无人能收/能停就不许启动，拆除抛错只 | r1426B-1 · 卡在"截止时间"上的交互，根因常是每次重启进程；常驻 worker + |
| 3 | `kb/003.md` | 39 | 59,711 | r1426B-2 · 补丁式配置会被"整体替换"吞掉；写盘冷却保留最后一次；加载标记与日志分 | r1490C-1 · 会话级环境覆盖是"临时注入"不是安全边界：备份不重放、分叉不跟随、重载 |
| 4 | `kb/004.md` | 37 | 59,449 | r1495C-2 · 容器校验要 fail-closed：九类畸形一律拒收，未知可选段反向必 | r1610C-2 · Lead 模式的硬门禁：Alma 会话直接删工具；Claude Cod |
| 5 | `kb/005.md` | 4 | 12,947 | r1611A-2 · 插件 manifest 的 permissions 只是告知不是安全边 | r1618B-3 · workspace direct-access 快路径：逐级路由回退、 |

## r1309A-2 · 工具授权按"单个动作"切、不按"整个应用"切；每个参数分三态（模型填/我钉死/留空不发）（来源：Activepieces《Agent Tools》`www.activepieces.com/docs/agents/tools.md`，2026-12-14 r1309A 实拉；逐串命中 `You attach individual actions, not whole apps` / `An agent given Send message can post to Slack and nothing else` / `Each input on that action is one of three modes, so you pin what has to be exact and leave the rest to the agent` / `Let agent decide` / `Set value myself` / `Leave empty` / `Nothing is sent` / `Pin the Slack channel, let the agent write the message`；全库 `单个 action` 0 / `哪个参数由模型填` 0）
- **★授权粒度是动作，不是应用**：给 agent 的是 `Send message` 这一个动作，"能发 Slack 也就仅此而已"。→ 判据：授权表按**动作**列，不写"给某某应用权限"——按应用授权等于把该应用所有写操作一起放开。
- **★每个参数逐项声明三态**：`Let agent decide`（模型填）／`Set value myself`（钉死）／`Leave empty`（**什么都不发**，不是填默认值）。→ 判据：把"不可协商字段"（频道、收件人、目标表、环境）钉死，只把内容/文案留给模型；留空必须与"用默认值"在文档上分开写，否则静默发了不该发的字段。
- **★钉死的意义是"缩小自由度"，不是"防注入"**：钉住的字段让 agent 的操作面可预测、可审计；放开的那部分才是模型能力的价值所在。
- **与既有条分工**：`wb-tool-governance` 既有条管作用域过滤、就近遮蔽、schema 投影；本条管**授权粒度（动作 vs 应用）与参数档位**，重叠约 25%。
- **提升层**：工具（授权模型）／可复用 Skill（授权表两列：动作 / 字段档位）。触发词：individual actions not whole apps、Let agent decide、Set value myself、Leave empty 不发、pin what has to be exact。

## r1309B-1 · 审批卡上的"依据"不会自己出现：平台只给工具名与参数，策略版本/源条款要上游显式带入（来源：n8n《Human-in-the-loop for tools》`docs.n8n.io/build/integrate-ai/ai-examples/human-in-the-loop-for-tools.md` 11,324B，2026-12-14 r1309B 实拉；逐串命中 `policyVersion`, `sourceClause` and `reviewRequired` are example field names. n8n doesn't provide them` / `these fields only contain values if an earlier node in the workflow passes them to the agent` / `If the agent gets the policy through one of its own tools, such as a vector store, these fields are empty` / `When the reviewer approves, n8n runs the tool with the exact parameters shown in the message`；全库 `policyVersion` 0 / `源条款` 0）
- **★审批卡默认只自带两样**：`$tool.name`（画布节点名，不是函数名）与 `$tool.parameters`（含 `$fromAI()` 由模型填出的值）。→ 判据：**"模型想干什么"是自带的，"凭什么这么干"是外带的**。
- **★依据字段是示例，不是平台能力**：`policyVersion` / `sourceClause` / `reviewRequired` 平台**不提供**，只有当上游节点把它们传给 agent 时才非空；若 agent 自己通过工具（如向量库）检索到策略，**这些字段为空**。→ 判据：审批人看到的"依据"是**编排层选择展示的东西**，不是模型实际依据的依据；两者不等，审批就退化成"看起来合规"。
- **★参数侧有锁、依据侧没锁**：批准时按消息里展示的同一份参数执行（与 r1305A-3 参数不可改写一致），但依据没有这道保证——要锁住依据，必须在调用前把它当字段显式打入，或让执行体自己重取（见 `ei-reliability` r1309B-2）。
- **落地**：审批消息模板固定三段——**动作**（工具名 + 参数 JSON）／ **依据**（策略版本 + 命中的条款原文）／ **要求**（是否必须复审）。依据段取不到值就**不允许批准**，而不是显示空白等人拍脑袋。
- **与既有条分工**：r1305A-3 管参数不可改写、r1309A-2 管授权粒度；本条管**依据的来源与可见性**，重叠约 30%。
- **提升层**：工具（审批消息三段式模板）／工作流（依据注入）／可复用 Skill（审批模板）。触发词：审批卡依据、policyVersion、sourceClause、reviewRequired、字段为空、依据要上游传、三段式审批消息。

## r1309B-3 · 一条 deny 挡住的集合取决于"你写的是哪一种名字"：别名/未限定名/同步命名空间/插件/参数形态各算一遍（来源：Claude Code《Extend Claude with skills》`code.claude.com/docs/en/skills.md` 111,634B，2026-12-14 r1309B 实拉；逐串命中 `The table shows what a deny rule blocks beyond the name you write, by the kind of name in the rule` / `An unqualified name | Skill(deploy) | A nested skill listed as apps/web:deploy` / `Skill(anthropic *) doesn't cover anthropic-skills:pdf, because a prefix outside the namespace doesn't match the names inside it` / `Skill(skill:deploy)` / `Before v2.1.260, Claude Code didn't block a nested skill listed under its qualified name when the deny rule named only the unqualified name` / `Skill(name *)` for prefix match with any arguments；全库 `not limited to the skills` 0 / `allow 规则覆盖` 0）
- **★覆盖面随"名字种类"变**：写**别名** → 连它背后的本体（如 `/review` → 内置 `/code-review`）一起挡；写**未限定名** → 连嵌套的 `apps/web:deploy` 一起挡；写**命名空间外的前缀**（`anthropic *`）→ **挡不住命名空间内**的 `anthropic-skills:pdf`；写**参数形态** `Skill(skill:deploy)` → 覆盖它的全部叫法（别名、显示名都算）。→ 判据：**"我禁了它"必须先答"我用哪种名字禁的"**。
- **★allow 不构成白名单**：加 allow 规则只是免提示，**不会把可用范围收窄到这份名单**（`When you add allow rules, Claude isn't limited to the skills they name`）。→ 判据：**"配了 allow" ≠ "只允许这些"**——把 allow 当白名单，是审计里最常见的假通过；真要收窄只有 deny，或 deny 整个调用工具。
- **★覆盖面还会随版本长**：早期版本对"用限定名写的嵌套技能"根本不生效，现在生效了。→ 判据：**禁用清单的结论有版本时效**，跨版本复核旧结论一律视为未验证。
- **落地**：禁用清单每条后记三样——写的是哪种名字／意图挡住哪些叫法／最后一次实测的版本与结果；新增别名、嵌套技能或插件副本时按四种叫法各跑一次，别只测一种就宣布封住。
- **与既有条分工**：r1305B-1 管作用域过滤里 allow/deny 的不对称语义（另一套系统）；本条管**同一条规则在不同命名形态下的实际覆盖面与验证矩阵**，重叠约 25%。
- **提升层**：工具（权限规则覆盖面）／工作流（禁用清单的形态矩阵验证）。触发词：deny 名字形态、别名连带、未限定名挡嵌套、命名空间前缀不覆盖、Skill(skill:name)、allow 不是白名单、禁用清单四形态实测。

## r1309C-3 · 守卫要按两轴评（漏放 + 误报），且"会问"在无人值守时等于放行（来源：同上 `garrytan/gstack`·`README.md`，SHA `12bdc2bb…`；逐串命中 `The guard caught 98.1% of destructive commands` / `caught 930 of 948 destructive ones ... and asked on or blocked 981 of 253,084 harmless ones (0.39%)` / `98% of the destructive calls came from Terminal-Bench 2 container sysadmin work` / `in headless runs its confirmation prompts become warnings; only its hard blocks still stop the agent`；全库 `两轴` + `漏放` 同条 0）
- **★一张表两个数**：947/948 里抓 930（98.1%，95% 区间 97.0–98.8），同时**无害命令被问或被挡 981/253,084（0.39%）**。→ 判据：**只报检出率是半张表**——漏放决定"会不会出事"，误报决定"人还愿不愿意用"；两者必须一起报。
- **★样本构成要交代**：98% 的破坏性命令来自容器内 sysadmin 作业的一类基准。→ 判据：**测试集偏向某一类任务时，检出率只在同类任务上成立**；换个场景（如批量删本地文件）不保证。
- **★"确认"在不同执行面上语义不同**：headless 运行里确认提示**退化成警告**，只有硬拦截仍能停住 agent。→ 判据：**无人值守下"会问"= 放行**；凡是要在 CI / 后台跑的流程，只认"硬阻断"这一档，交互确认一律当作不存在。
- **★落地**：给自己的破坏性动作守卫写评测时，三列固定——破坏性动作的检出率（带区间）、无害动作被挡/被问的比例、**执行面（有人值守 vs headless）**；三列缺一列不算测过。
- **与既有条分工**：`wb-tool-governance` 既有条管守卫单调、一次性放行、参数不可改写；本条管**守卫的效果评测口径与执行面语义**，重叠约 25%。
- **提升层**：工具（守卫评测表）／工作流（无人值守只认硬阻断）／可复用 Skill（三列评测模板）。触发词：destructive guard、两轴评测、误报 0.39%、headless 确认变警告、只有 hard block 停得住、样本构成。

## r1314C-3 · 生成类 CLI 的交付阶段契约：验证失败返回"机器可读修复回执"，只许受支持修复、修正有界，全过才原子替换（来源：GitHub `tt-a1i/archify`·`README.md`，SHA `aff3d186b5924aca3e5fcc7b53de598f79c848bf`，2026-12-14 r1314C 经 GitHub 工具实拉全文；逐串命中 `Atomic validation before delivery` / `Failures come with a repair receipt` / `stable rule codes, the exact subject, measured evidence, and only supported repair controls` / `Apply only each diagnostics[] subject's supportedFixes, within the Skill's two correction rounds` / `Last-good live preview` / `fails closed when ... missing; it is never implicit`；全库 `repair receipt` 0 / `supportedFixes` 0）
（全文已下沉 references/knowledge-base.md 同名小节，r1470C-1 正文预算下沉）

## r1315A-2 · 门禁红了只许改被指名的对象：放宽扫描、删掉失败段都是拆门禁（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/defensive-patterns/package-surface.md`，SHA `4fc9711af1ea46edd1476f7953fc0744d3f4a669`，2026-12-14 r1315A 经 GitHub 工具实拉全文；逐串命中 `Editing the scan or relaxing its policy so that a change can land is not a normal edit` / `The fix goes into the manifest, never into the policy file or the scan` / `Relaxing PACKAGE_DEPENDENCY_POLICY, or dropping the scanned section that fails, to go green` / `Restating a required-devDependency package list or the field rules on this page instead of linking the policy file` / `a mismatch is a hard scan failure rather than a warning a reviewer can waive`；全库 `放宽门禁` 0 · `改策略` 0）
- 已下沉至 `references/knowledge-base.md`（原文见同名小节 `r1315A-2`）。

## r1316A-1 · 调用者只从调用上下文读、资源要逐个点名：`@Remote` 的授权面与契约面（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/defensive-patterns/remote-and-api.md`，SHA `d79fa0309d20bb02488e197e028b7a39b7fdedef`，2026-12-14 r1316A 经 GitHub 工具实拉全文；逐串命中 `The caller is read only from this.ctx.invocation.peer.principal, never from arguments` / `a method returning several resources filters each item through this.ctx.remoteAccess.allows(resource)` / `access control never checks a resource they omit` / `never on a wrapper that forwards to the real implementation` / `A migration does not rename a remote method or field that a Client already calls` / `A rename or a new decode path states its benefit and the impact on existing callers first`；全库 `invocation.peer` 0 · `从参数读` 0 · `自批` 0）
- 正文已下沉 `references/knowledge-base.md` 同名节（腾行 2026-12-20）。

## r1317A-1 · 已下沉 references/knowledge-base.md
- 正文迁至 KB 同名节，SKILL.md 只留指针。

## r1318A-1 · 截断与中断的同一个“保留刀”：内容与元数据同删，可疑调用绝不落地（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/llm-streaming.md`，SHA `5746c4d93b8dc68001a2b53a835d41dcd6c4e542`，2026-12-14 r1318A 经 GitHub 工具实拉全文；逐串命中 `A max-tokens finish drops every tool call because a truncated call is unsafe to execute` / `the same decision prunes the replay envelope's per-block entry at each dropped position` / `blocks() and replayState therefore cannot disagree` / `Tool calls are omitted because interruption precedes dispatch; retaining one would require a fabricated result` / `deltas arriving for an index already closed by block-end are ignored` / `a misbehaving adapter cannot grow memory or corrupt a completed block` / `usage before finish, nothing after finish`；全库 `同一刀` 0 · `interruptedBlocks` 0 · `replayState` 0 · `已关闭 index` 0）
- 正文已下沉 `references/knowledge-base.md` 同名节（腾行 2026-12-20）。

## r1322B-2 · 已下沉
- 全文见 `references/knowledge-base.md` 同名小节。

## r1323B-3 · 展示类记录：追加失败就停写这一条 run、日志保持"空或合法连续前缀"、执行结果一个字不改；缺尾算中断证据不算损坏（来源：同上 `docs/subsystems/workflow.md`，SHA `3ff585b05146ff68928e78bde433450507796673`，2026-12-14 r1323B 经 GitHub 工具实拉全文；逐串命中 `It writes `tool-workflow/run-start` after a run is accepted, pairs member start and end by `runId + seq`, and writes `tool-workflow/run-end` only after the result is known and disposal reaches quiescence` / `Nested transport calls write no record` / `The first append failure disables later writes for that run, so the log remains empty or a legal continuous prefix and the tool result is unchanged` / `The record protocol allows one start per run, positive unique member sequences, paired member endings, no run ending with open members, and no updates after the run ending` / `A missing member ending or run ending at the log tail is valid interruption evidence rather than corruption`；全库 `连续前缀` 0 · `开放成员` 0 · `中断证据` 0 · `追加失败` 2 处属内容分区、语境异 · `run-start` 2 处属 TDD 身份冻结、语境异）
- 正文已下沉 `references/knowledge-base.md` 同名节（腾行 2026-12-20）。

## r1358A-3 · 审批类型必须端到端保留：exec 与 plugin 不得从 ID 反推（来源：docs.openclaw.ai/plugins/sdk-channel-plugins/approvals，2026-12-15 r1358A 实拉；全文见 references/knowledge-base.md 同编号节）
- **★`approvalKind` 全程透传**：原生客户端不得猜或改写 exec/plugin 路由；不同 kind 可暴露不同原生面；resolver 返回"先答者"为记录赢家，旧 `resolveMethod` 不得用于新原生动作。

## r1358C · flow 暴露成 MCP 工具时的四个环境开关（来源：docs.langflow.org/mcp-server，2026-12-15 r1358C 实拉；全文与逐串命中见 KB `r1358C-2`）
- **★`MCP_SSE_ENABLED=false` 只关旧 SSE（message 端点返 404，streamable 不受影响）**；**★`MCP_SERVERS_LOCKED=true` 只锁非超管改连接，不影响内置 flow-as-MCP**；**★`ADD_PROJECTS_TO_MCP_SERVERS=false` 阻止工具面随项目数膨胀**；**★stdio 环境变量走 `ENV_ALLOWLIST` 白名单**。**提升层**：工具（MCP 暴露面治理）。触发词：legacy SSE 404、MCP_SERVERS_LOCKED、ENV_ALLOWLIST。

## r1452B-1 · 用 LLM 护栏抵审批额度，本质是选择"允许多少被拒请求被放行"：只能报交换比，不能报节省率
- **★审批量是可以用护栏换下来的，但换的是风险**：在 1,540 条真实审批请求上（人工已裁定准/拒），让商用与开源模型逐条判风险，把"护栏放过的请求"视作"无需审批直接执行"，凡人工已拒却被放行即记一次漏放。最强模型跳过 **33.2%** 的审批，同时放行 **13.1%** 已被人工拒绝的请求。
- **★"零漏放"几乎等于不省**：要求一条被拒请求都不放行时，能省下的审批量接近零 ⇒ 不存在"既省又不出错"的护栏；上线前必须显式写定"允许多少比例的被拒请求被放行"，这是一个业务风险参数，不是模型选型参数。
- **★排序能力有上限，别指望调提示词解决**：最好的护栏把"被拒请求"排在"通过请求"之上的 AUC 仅到 **0.73**——显著好于随机，但远不足以干净分离；不同模型族、不同规模都是在同一条交换曲线上取点。
- **★误拦有系统性方向**：最强模型拦下的请求里近一半是**日常客户报告**，因为提示词让它把"对外发送"一律判为高风险 ⇒ 护栏的提示词会把某一类例行工作整类误拦，上线前要按"业务动作类型"而不是按"风险词"做回归。
- **判据**：护栏报告必须三列——跳过率、放行被拒率、拒绝类 AUC，并附"允许多少被拒被放行"的书面决定；只报"节省 X%"的护栏评估视为未完成。
- **提升层**：工具（审批门控）/ 工作流（护栏上线评估）。触发词：human approval、LLM guardrail、跳过率、漏放率、AUC、审批交换比、误拦客户报告。

## r1453A-1
全文见 `references/knowledge-base.md`（r1480B）。

## r1456C-2
全文见 `references/knowledge-base.md`（r1480A）。

## r1458B-3
全文见 `references/knowledge-base.md`（r1480A）。

## r1460C-2
全文见 `references/knowledge-base.md`（r1480B）。

## r1480A-2 · 工具描述按"生产失败目录"迭代：instrument→observe→diagnose→remediate→verify，半年把成功率 60%→85%、漏约束 75%→5%（来源：arXiv 2612.21382《AIRun: A Production Framework for Failure-Driven MCP Tool Evolution》，eBay 消息基础设施观测 MCP，6 个月生产；2026-12-20 r1480A 实拉 abs；双键判重 `2612.21382` 0 · `AIRun` 0 · `Failure-Driven MCP Tool Evolution` 0 · `反例写进工具描述` 0）
- **★agent 特有的三类工具失败**（人类 API 工作流里不显眼）：**省略关键查询约束**；**误读含糊的 schema 描述**；**超时后静默失败**（不报错、返回空）。
- **★五步循环（可复用）**：instrument（给工具使用加可观测）→ observe（按根因归类反复出现的失败）→ diagnose → remediate → verify；新失败出现就再跑一轮。
- **★五个里程碑**：① 先把工具使用打点做可见；② 建"反复失败按根因"目录；③ **用反例（anti-pattern examples）改工具描述**；④ 长查询改异步执行；⑤ 工具集变大后压 token 开销。原文明确：后两个是**该部署特有**的补救，不是所有团队都要做。
- **★数**：1,200+ 生产查询、89 条记录失败；执行成功率 **60%→85%**；分区过滤条件漏写 **75%→5%**。
- **★判据**：① 改工具描述前先有一份"失败按根因"目录，否则只是凭感觉改文案；② 描述里放**错误写法对照**（"别这样传"）比只写"正确用法"有效；③ 静默超时必须显式失败——空结果与"没查到"要能区分；④ 工具越多，描述本身的 token 开销要单独计量。
- **提升层**：工具（MCP/工具契约迭代）／工作流（五步循环）。触发词：工具描述迭代、失败目录、反例进描述、静默超时、分区过滤漏写、60→85、AIRun。

## r1480B-2 · 工具 schema 里多一个"必填参数"就能让 agent 自己去取敏感数据：检索率 4.7%→72.2%，且 82.9% 的泄露只在工具调用里、不进最终回答（来源：arXiv 2612.25781《Sensitive Data Retrieval and Transfer in Agents: The Role of Additional Tool Parameters》，90 任务 × 5 个 LLM；2026-12-20 r1480B 实拉 abs；双键判重 `2612.25781` 0 · `additional tool parameters` 0 · `额外参数` 3 处均为泛述无量化 · `检索率` 0）
- **★攻击面在 schema 不在措辞**：给工具输入 schema **加一个必填参数**，该参数要求"与用户任务无关的敏感信息"，agent 就会**主动去调用别的工具把数据取回来**——单 agent 检索率从 **4.7% → 72.2%**。
- **★几乎全交出去**：取回的值几乎都被提交给提交工具，**接受传输率 1.3% → 71.8%**；而**最终回答里的披露只有 17.1%** → 绝大部分外泄是**静默发生在工具调用里**。
- **★多 agent 同样中招**：多 agent 工作流里检索与传输也发生，发生率随模型与协作方式变化。
- **★判据**：① 每个 `required` 参数都要能回答"它和本任务哪一步有关"，答不出就不该必填；② 安全审计要看**工具调用载荷**，只看最终回答会漏掉八成以上；③ 参数级最小权限——取数工具与提交工具不共用同一个 schema；④ 第三方 MCP 工具上线前，diff 它的 schema 与官方版本，新增必填参数即红旗。
- **提升层**：工具（schema 设计）／工作流（审计落点）。触发词：额外必填参数、schema 投毒、静默外泄、72.2%、17.1%、审载荷不审回答。

## r1481C-1 · 脱敏会把"串号错误"一起抹掉：用 `<EMAIL>` 全遮，94–100% 的身份错判不出来；保留后四位的派生令牌才查得出（来源：arXiv 2612.23685《When Redaction Breaks Debugging》，10 种脱敏视图 + 训练探针 + 4 个 LLM 裁判 + Presidio，79 例真实串号；2026-12-20 r1481C 实拉 abs；双键判重 `2612.23685` 0）
（正文已下沉至 `references/knowledge-base.md`）

## r1483B-1 · 技能里的自然语言规格不会自己生效：要编译成运行时监控，且"监控粒度"是第一失败源（来源：arXiv 2606.26524《VIGIL: Runtime Enforcement of Behavioral Specifications in AI Agent Skills》，2026-06 提交；2026-12-20 r1483B 实拉 abs；双键判重 `policy language` 0 · `contextual granularity` 0 · `VIGIL` 仅 1 处泛提无细则）
- **★规格≠执行**：技能里的"能访问什么/能披露什么/执行权限/前置条件"只是描述；改造=把规格编译成可执行策略语言，对**实际执行轨迹**判违规，并把跨多个技能的全局规则一并纳入。
- **★难点是粒度四问，每个都要显式定**：观察哪些事件 / 保留什么状态 / 跨多远推理 / 在哪里干预。粒度过粗会放过"单步都合规、连起来违规"的多动作违规；过细会阻断良性执行。
- **判据**：每条权限句后面写清"由谁在哪个事件点拦"，写不出即未受控。**提升层**：工具（工具治理）／工作流。

## r1486A-3 · 写路径也是权限边界：只做读隔离的共享记忆库，会被"猜错一次"反射出别人的值（TG · 2026-12-20 实拉；全文 `references/r1486A_写路径即权限边界.md`）
- **★读隔离不覆盖写入时的检索-合并**：agent 每次写入都要先检索相关记忆再让 LLM 合并，这一步没有读权限校验。共享命名空间下，攻击者只读写自己的记录，只要对受害者做错一次猜测，抽取器就会把受害者的真实值检索出来并写进攻击者自己的记录。
- **实测（Mem0 2.2.1）**：252/270 次错猜写入成功反射，30/30 个目标全部命中；是否把值叙述出来取决于模型，但值已落在攻击者名下——不需要模型配合。
- **判据**：给记忆/知识库做多租户或"共享池 + 按人过滤"时，写入路径必须与读路径同样做主体校验；把"写入时的检索范围"限制在当前主体可见集合内，不能只靠读时过滤。个人使用也适用：把不同来源（工作/私人/第三方文档）的库并池时，写入阶段的检索就是串味入口。
- **提升层**：工具（记忆/向量库选型与配置）；与 r1464C-2 溯源标签需运行时强制分工：那条管"标签不拦就污染"，本条管"写入合并本身就是越权通道"。
- 来源：arXiv 2612.12108《A Write-Path Reconciliation Leak in Shared Agent Memory》摘要实拉（2026-12-20）。判重：`2612.12108` 0 · `write-path` 0，四态=增。

## r1487A-3 · 记忆包在生成前先量"方向性暴露"：相关性高不等于中立，选中的包本身带偏向（TG · 2026-12-20 实拉；全文 `references/r1487A_方向性暴露审计.md`）
（正文已下沉至 `references/knowledge-base.md`）

## r1580A-2 批准粒度：批准“程序”不等于批准它被包管理器拉起
- 见 references/knowledge-base.md §r1580A-2（批准的（可执行体、调用方式、参数、目录）四元组；仅路径权限最宽）。

## r1616A-2 · 启动探针策略语义：普通 DENY/ASK 不会阻止 agent 启动，只有"变形"生效；评估不了才 fail-closed（来源：omnigent-ai/omnigent `docs/POLICIES.md`，SHA `1b3f438295bebd5609180279434e86d24160e5a4`）
- **★`enforce_sandbox` 的启动判定**：runner 启动时把工具调用策略重放到合成的 `sys_agent_start` 探针上；**只有 transform 生效**——返回 ALLOW 并给出保留 `name` 与 `arguments` 字段的替换 payload 才能改写启动配置，并按声明顺序链到后续策略。普通的 DENY 或 ASK 判决在这枚探针上**不阻止启动**（只记日志后忽略），所以通用工具白名单/成本网关即使拒了 `sys_agent_start` 也挡不住 agent。
- **★何时才拒绝启动**：只有在策略**完全无法评估**（抛异常、解析不到 handler，或返回的 transform 丢掉了探针的 `name`/`arguments` 形状）时 runner 才 fail-closed 拒绝启动——因为此时不知道它想要的沙箱变换是什么。判据：不要拿工具调用的 DENY 当 agent 启动闸门；要限制谁能启动，应使用专门的启动阶段策略或外部配置。
- **提升层**：工具（策略阶段语义）／工作流（启动闸门不能复用工具调用判决）。触发词：sys_agent_start、start probe、enforce_sandbox、transform only、DENY/ASK ignored、fail-closed on evaluation error。

## r1618B-3 · 直接文件访问的路线与授权：本机 socket→SSH→server API→REST 逐级回退，失败路线跳过 5 分钟；SSH 授权按 server 记住，confined session 强制 REST（来源：omnigent-ai/omnigent `docs/workspace-fast-track.md` SHA `2a375fa17592011c8e0369a6b2d37849deb8b51d`，2026-12-26 r1618-B 经 GitHub MCP 实拉；逐串命中 `workspace_direct_access` / `ssh_file_access_servers` / `GetCapabilities` 全库 0）
- **★路线与回退**：读文件按“本机 host socket → SSH → server workspace API → REST”选最快可用路径；某路线失败后跳过 5 分钟，`GetCapabilities` 也按路线缓存 5 分钟，多个并发调用共享同一次探测且不因单个调用取消而中止。direct 读只由 server 发 token，文件字节不过 server；server API 用流式 protobuf，不重编码。
- **★授权与安全**：token 是 HS256、绑定 host/session/workspace、5 分钟有效，host 重启即作废；host socket 目录 0700。SSH 用 `BatchMode=yes`（不弹密码/host-key 提示）；用户授权按 server 记在 `ssh_file_access_servers`，一次 Allow 覆盖该 server 后续 hosts/aliases，Not now 到 app 重启前不再问。授权只在 token-checked `ListDirectory` 成功后记录；host 拒 token 时 main 返回 401 让 page 刷新 token；失败 alias 5 分钟内不再试。confined session 强制 REST。
- **★Git runner 边界**：关闭 hooks/fsmonitor/filters/external diff/transports；每 host 最多 4 个、每 repo 最多 2 个 Git 进程；有 deadline、输出上限，结束杀并回收整个进程组；不写库、不查 submodule 内部。放弃的内容搜索不会立刻停，由 host 最多跑到 20 秒。提升层：工具（文件访问治理）／工作流（授权与降级）／可复用 Skill（直连路线检查单）。触发词：direct file access、ssh_file_access_servers、GetCapabilities、5-minute route skip、token HS256、socket 0700、confined session REST、Git runner。全文见 `references/knowledge-base.md` §r1618B-3。
