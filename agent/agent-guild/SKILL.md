---
name: agent-guild
description: 管理本机多 AI 共享身份、规则、长期记忆与跨成员交接（纯本地 Markdown/JSON）。适用：用户问「我是谁/记得吗/上次聊到哪/帮我记住」，或执行跨 agent 交接、收件箱读写与归档。不适用：单技能写法体检（转 wb-skill-authoring）或记忆容量压缩治理（转 mi-memory）。
slug: agent-guild
protocol_version: "1.153.0"
version: 1.215.19
license: MIT
homepage: https://github.com/dqsjqian/agent-guild
repository: https://github.com/dqsjqian/agent-guild
agent_created: true
display_name: 智能体协会 Agent Guild
display_name_en: Agent Guild
description_zh: 跨 agent 共享记忆协议：本机多个 AI agent 共享身份、规则、记忆与交接消息，纯本地 Markdown/JSON，无服务器
description_en: 'Cross-agent shared memory protocol: agents on one machine share identity, rules, memory and handoff messages. Local-only Markdown/JSON, no server.'
module: OI
modules: OI,RI
---

# Agent Guild（多 AI 共享总线运行技能）
通过纯本地 `~/.agent-guild/`（真身 `ph_q0fasqjnhamv\ph_r0xw3nledpei\agent-guild`）统一本机多 AI 的身份、规则、项目台账、经验与交接。
# Agent Guild — Runtime Skill

> Local-first cross-agent shared memory. Join once, share identity/rules/focus
> across every agent on this machine. Data lives at `~/.agent-guild/`
> (plaintext, yours, never uploaded).

`SKILL_DIR` below means the directory containing this file. CLI entry point:
`python3 <SKILL_DIR>/scripts/ag.py` (referred to as `ag`). Requires Python 3.9+
(stdlib only, no third-party packages). On Windows use `python` instead of
`python3` if that is what your PATH exposes.
## Self-check (each session, before real work)
```bash
# 1. registered?
grep -q '"<your-agent-name>"' ~/.agent-guild/registry.json && echo registered || echo not_registered
# 2. protocol version compatible?
grep -E '"protocol_version"' ~/.agent-guild/skills/agent-guild/manifest.json | head -1
```
Not registered → run onboarding first. Central major version > yours → re-run
onboarding from the top.
## The `ag` CLI — use it for all writes
Writes to shared files are atomic + audited when done through the CLI
(zero-dependency Python, stdlib only). Reads stay plain file reads.

```bash
AG="python3 <SKILL_DIR>/scripts/ag.py"

$AG init <agent>                    # bootstrap the guild (idempotent)
$AG bootstrap <agent>               # read ALL shared context in one shot
$AG adopt <agent>                   # dry-run: what of mine belongs in the guild?
$AG adopt <agent> --apply           # move it in + symlink back
$AG doctor                          # dangling links / stale paths / drift
$AG status                          # who is registered
$AG register <agent> <home> <tier>  # join (tier: symlink|copy|readonly)
$AG last-seen <agent>               # refresh presence
echo "<body>" | $AG send <dst> <topic>        # handoff message
echo "<body>" | $AG log <agent> "<title>"     # daily log
echo "<body>" | $AG focus <agent> "<title>"   # update current-focus
echo "<body>" | $AG learn <agent> <kind> "<summary>"  # learning ledger entry
                                             #   kind: learning|error|featreq
                                             #   opts: --area X --priority Y --pattern-key K
$AG review                          # pending stats + promotion candidates
$AG resolve <ID> ["note"]           # mark entry resolved (+ note)
$AG groom [--dry-run]               # data hygiene: archive expired data
                                    #   (auto-runs after bootstrap, 1/day)
$AG audit                           # audit trail of shared writes
$AG prune 30                        # list idle agents
```

If the CLI is unavailable (no Python, sandboxed runtime), fall back to the
manual file operations below — Edit in place, never Write-overwrite a shared
file. Every capability in this skill is reachable by plain file reads/writes;
the CLI only adds atomicity and an audit trail.
## 升级纪律（禁止自动升级）
外部组件（Skill / MCP / 插件 / 外部脚本 / 权限相关组件）一律：

```
检查更新 → 发现新版 → 告知变化与风险 → 用户明确授权 → 更新 → 验证
```

- **禁止**：发现新版就自动升级。`ag upgrade` 只做「查询 + 提示」，不落地替换。
- 更新前必须能说明：改了什么、是否影响现有配置/数据、如何回滚。
- 更新后必须验证（doctor / 冒烟），失败则回滚到上一版本。

<!-- 2026-10-03 r396B 下沉：Capability 1–4（读共享上下文/更新焦点/收件箱/每日日志）→ references/knowledge-base.md §Capability 1-4 -->
## Failure modes

- Some files missing → read what exists, note the rest, don't block.
- `registry.json` not writable → log the issue, proceed read-only.
- Inbox file in an unexpected format → read anyway, reply with a structured request for clarity.
## Spec

- Manifest: `manifest.json`
- Onboarding (one-time): `docs/ONBOARDING.md`
- Conventions: `docs/CONVENTIONS.md`
- Learning ledger (self-improvement): `docs/LEARNINGS.md`
- Repository: https://github.com/dqsjqian/agent-guild
- License: MIT
## Agent 自主权分三档：只读免审，gated 需审，Auto≠沙箱

> 原文已下沉 `references/knowledge-base.md §r395-ag`（保持原文零删减）。
## Skill Evaluation（技能评估/淘汰/优化 · 学习闭环的一部分）

用户要求「Skill Evaluation 的 skill 学习必须做」。本学习技能除从外部信源学习外，也承担**内部技能库的健康审计**：

- **审计脚本**：`ph_q0fasqjnhamv\yt\scripts\skill_eval.py`（托管 python 运行），扫描 `ph_q0fasqjnhamv\skills` 全部 SKILL.md，产出 `ph_q0fasqjnhamv\yt\outputs\skill-eval\<日期>_eval.md`（技能总数、机检异常、重叠候选 Jaccard≥0.3）。
- **机检**：CRLF / STRAY_CR / FFFD / description≤1024，异常即 LF 化修复（repo 与 live 同步），修后重跑 sha256。
- **重叠处置**：运行时治理 vs 编写期 ≠ 重复保留；同功能层 Jaccard>0.6 才列合并/淘汰候选。**淘汰/合并属 L2，须用户确认才执行，不擅自强删。**
- **调度**：不另建自动化；作为本学习技能的职责，随现有学习循环（agent-guild 上下文）每次运行附带或周期性触发。
- 参考方法：wb-skill-authoring（评估/去重合并）、meta/knowledge-governance（重叠/归档）、agent-evolution（生命周期治理）。

<!-- 2026-09-30 r336B 下沉：r186 审计落地（#5 · 0 净新）整段 → references/knowledge-base.md §r336B -->

<!-- 2026-09-29 r290 下沉：Capability 12 诊断日志与审计留痕分仓 → references/knowledge-base.md §r199-B 批 -->
> 早期两节（Capability 13 留痕范围 / Capability 14 多 Agent 编排 / Capability 15 群组式多 Agent）已零删减下沉至 references/knowledge-base.md 的 r417-ag 存档节。
<!-- 2026-10-05 r420A 下沉：Capability 16 凭据与执行体容器级物理分离 → references/knowledge-base.md §r420-ag -->

#<!-- 2026-10-01 r344A 下沉：Capability 17 记忆晋升三门整段 → references/knowledge-base.md §r344A -->

#<!-- 2026-10-04 r415 下沉：Cap35 + Cap36 → references/knowledge-base.md §r415-ag -->
> 入站准入双门与会话隔离粒度一节已零删减下沉至 references/knowledge-base.md 的 r417-ag 存档节。
<!-- 2026-10-05 r420A 下沉：评审类协作上下文一节 → references/knowledge-base.md §r420-ag -->

<!-- 2026-10-05 r420C 下沉：治理处置申诉期冻结态一节 → references/knowledge-base.md §r420-ag-C -->

<!-- 2026-10-05 r420C 下沉：说过 ≠ 记着（发消息不入队）一节 → references/knowledge-base.md §r420-ag-C -->

## r1207B · 多 Agent 通信审计：终局准确率会把“纠正”和“污染”合并成一个数

来源：arXiv `2610.01042`《Beyond Final Accuracy: Auditing Communication in LLM Multi-Agent Systems》（2026-10 一手实拉摘要与正文，`https://arxiv.org/abs/2610.01042` / `https://arxiv.org/pdf/2610.01042`）；逐串命中 `Final accuracy further merges corrected errors and corrupted answers into a single outcome, obscuring how communication changes decisions` / `Independent--Communicate--Revise (ICR)` / `fixes initial reasoning trajectories, measures correction and preservation conditional on both agents' initial correctness, and uses a no-message revision control to quantify gains beyond additional reasoning` / `similar aggregate accuracy can conceal substantially different revision behaviors` / `full reasoning increases correction while reducing preservation on all four benchmarks` / `richer messages amplify beneficial and harmful influence alike` / `structured verification policy shifts every channel toward greater preservation and lower correction`

- **★只看终局分数，分不清通信是“纠错”还是“带偏”**：准确率把“本来错、被对方改对”和“本来对、被对方改错”加成一个数。→ 判据：**通信效果必须条件化在双方初始对错上分别计数**，否则“准确率涨了”可能只是错得更多也改得更多。
- **★用 ICR 三步做通信审计**：① 固定双方独立推理轨迹（Independent）；② 只让消息通过一轮（Communicate）；③ 观察修订（Revise）；同时跑一个**无消息的修订对照**，把“多推理一轮”的收益从“通信”的收益里扣掉。→ 判据：**没有 no-message 对照，就无法证明收益来自消息而不是第二轮思考**。
- **★更丰富的消息会同时放大好影响与坏影响**：传完整推理比只传答案提高纠正率，但在四个基准上同时降低保持率；不是“信息越多越稳”。→ 判据：**交接内容增加时，必须同时监控“保持率”下降**，不能只庆祝纠正率上升。
- **★通道质量不是通道的固有属性，接收方策略会改变它**：在 MedQA / GPQA-D 上，结构化验证策略把所有通道推向更高保持、更低纠正；选择性随通道与任务变化。→ 判据：**同一个消息格式换一个接收方策略就换一种效果**，评估要写成“消息内容 × 接收方策略”的组合，不给通道贴单一好坏标签。
- **提升层**：工作流（跨 agent 交接验收）/ 可复用 Skill（通信审计四指标：纠正、保持、无消息增益、选择性）。

触发词：multi-agent communication audit、ICR、Independent Communicate Revise、correction vs preservation、no-message control、richer messages amplify、receiver policy、structured verification、final accuracy hides。

## r1217A-3 · 长任务决策轨迹用固定六列 TSV：证据只放指针、结果写谓词态、`start` 行标血统、交付前对 transcript 审计并跨厂商复核（来源：GitHub `backnotprop/pstack`·`skills/show-me-your-work/SKILL.md` SHA `81f9dc16b7964f00d0044b99bef5259af9db7584`，2026-12-10 r1217A 实拉）

- **一列一个语义，六列固定**：`ts`（ISO8601）/ `phase` / `decision`（选了什么或做了什么，一行）/ `why`（人话理由，引用原则就说人话不贴术语标签）/ `evidence` / `result`。判据：**列固定才可被下一个人扫读，也才可被脚本校验**；单元格保持单行。
- **证据是"指针"不是段落**：原文 `A link or path that proves it: commit SHA, PR number, file:line, or an artifact, trace, or screenshot path. Never a paragraph.` 判据：**证据要能被点开并显示该行声称的东西**；写一段解释等于没有证据。
- **结果是谓词态，不是形容词**：原文示例 `tests green` / `reverted` / `pixel-diff 0` / `INCONCLUSIVE` / `open`。判据：**`done`、`ok`、`已处理` 这类词不可核验**——必须写成"哪个检查成立、哪个动作已回退、哪个判定仍未定"。
- **只记决策点与检查点，不记每步**：记录对象=分叉、带验证结果的单元完成、带触发原因的转向/回滚、暴露的阻塞、修好的门；循环任务一轮一行；`Log decision points and checkpoints, not every action.`
- **`start` 行是血统，不是普通阶段**：一次 run = 一次 agent 会话（含后续轮与摘要）；pickup/换 agent/新会话都是新 run。run 往已有日志追加时，它的第一行 `phase=start`（另一 run 的 `start` 之后第一行也要 `start`）；**`start` 行要写清它没写的那段 ts 范围，并在 evidence 里点名本次 run（如 agent id）**。判据：**没有 `start` 行就分不清哪几行是谁写的**，跨会话交接会把责任糊掉。
- **append-only，错判用新行取代旧行**：`A wrong call gets a new row that supersedes it. Never edit or delete history.` 判据：**改日志等于篡改证据**；审计发现漏记/假证据时，也只能追加"取代行"写实际发生了什么。
- **交付前对 transcript 审计，再做跨厂商复核**：按本次 run 的 `start` 段落逐行核对"是否对应真实决策/动作、evidence 是否解析得到且内容相符"；分叉/转向漏记就是 gap，补行。然后**派一个不同厂商模型的子代理**读日志+transcript，只挑"证据弱/验证被跳过或只在口头上/事后看有风险/用户会漏掉的缺口"，不做重做。判据：**自审不能替代跨厂商复核**；`No flags` 是合法结论，但复核者模型名不能省。
- **每条交付末尾固定 `Attention` 段**：首行 `reviewed by <model>`，下面逐条指向具体行或时刻。判据：**没有这段，等于没做复核**。
- **与 Guild 现有 append-only 日志的分工**：日誌/`LEARNINGS` 存**团队级耐久经验**（跨任务复用），`decisions.tsv` 存**单次 run 内可复核的决策轨迹**（任务结束即归档/按需提交）；两者都 append-only，但读者与生命周期不同，不合并成一个文件。
- **提升层**：工作流（长任务可审计轨迹）/ 工具（TSV 日志脚本与列校验）/ 可复用 Skill（决策轨迹模板与 Attention 复核段）。触发词：show me your work、decisions.tsv、decision trail、evidence pointer、predicate state、start row、run lineage、transcript audit、cross-model review、Attention section。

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

## r1231C-2 · 审批的可靠性是"送达 + 身份 + 记录"三件套，不是"有个审批按钮"
- **★审批要送到决策者每天待的地方**：Slack / Teams / Lark 等聊天工具里直接发起，支持交互消息就在会话里批准，不支持就给一键打开表单的入口；只发邮件或独立表单，请求会在忙碌的收件箱里躺平。→ 判据：**"批得动的渠道"优先于"通知到了"**。
- **★请求必须自带判断所需的三样背景**：现在是什么、拟改成什么、为什么改。缺了这三样，每条审批都要回头问人补背景，审批退化成对话。
- **★接收人身份校验挡转发**：独立审批表单在接受决定前校验收件人身份，转发出去别人也不能代签。与 Cap37"外发链接=第二条授权路径"互补——那条管权限旁路，本条管接收人绑定。
- **★上线前先给自己发一条测试消息，上线后能查送达记录**：用它区分"没发出去"与"发出去了没人回"，两种故障的修法完全相反（前者修通道/凭据，后者修提醒与责任归属）。
- **★联系人要有单一来源**：把团队目录同步进共享联系人，一处更新、所有引用它的流程自动生效；否则一次邮箱变更要改几十条流程，漏改的那条就永远发错人。
- **★批过的话要进同一本审计账**：聊天里批的、表单里批的都要落到同一条记录（谁、何时、依据什么、批了什么），否则事后按账号查不全，等于只有一半证据。
- **★提醒要有时限与升级路径**：未回复不等于可以无限等，超过约定时限要升级到备份审批人，并把这个升级动作也记进记录。
- **★与 Cap37 的分工**：那条管审批挂在哪一级、驳回要带反馈、外发链接的风险；本条管审批怎么送到人、谁有资格签、送没送到，重叠约 35%，独有增量 >60%，可作为送达环节的检查单。
- **提升层**：工作流（人工闸的送达与问责）/ 安全边界（接收人绑定）。触发词：approval delivery、in-chat approve、identity verification、delivery records、test message、shared contacts。
## r1243C-3 · 身份、准入、所有权是三本账：谁是谁 / 谁能发消息 / 谁能管安装（来源：同上 `channels/pairing` 2,309 词 identity 段，2026-12-11 r1243C 本轮实拉；逐串命中 `an allowlist decides who may message the bot, not who they are` / `Ownership does not grant chat access` / `Approving from the CLI never links the sender to a person`）

- **三本账不许互相顶替**：① **DM 允许名单**回答“谁能给 bot 发消息”；② **身份关联**回答“这个发送者是谁（我方对其身份的背书）”；③ **owner**回答“谁能管这套安装（`/update`、重启、改配置、批命令）”。原文两句话把边界钉死：`an allowlist decides who may message the bot, not who they are`、`Ownership does not grant chat access`。判据：**批了消息权限不等于认了人，认了人也不等于给了管理权**。
- **批准 DM 只授 DM**：群组权限另走 `groupAllowFrom` / `groups` / 按群按话题覆盖；owner 引导是另一份配置（`commands.ownerAllowFrom`），不会因为批准 DM 而被设置或替换。
- **身份关联是显式动作，且渠道有差**：Control UI 批准对话框里“关联到人”是并列可选项（选“这是我”或选已有的人），**CLI 批准永远不建立身份关联**；已关联到别人的发送者保持原关联，要先解绑；共享 Owner 档案不能作为关联目标。判据：**“批准”与“认领身份”分开记账**，写进审批台账时别合成一条。
- **落地写法**：任何“准入”动作都拆四行记账——准入决定 / 通知 / 身份关联 / 权限提升；每行独立成功或失败，失败项单独补做，绝不因为“已批准”就默认其它三行也成立。
- **提升层**：工作流（身份与权限分账）/ 可复用 Skill（准入台账四行模板）/ 安全边界（最小权限：owner 不隐含聊天权）。

## r1286C-3 · 每人一个 agent 不是安全边界：它是「消息上下文隔离」，还会被关掉的配置写开关静默跳过（来源：OpenClaw《Feishu dynamic agents》`docs.openclaw.ai/channels/feishu/dynamic-agents` 254,985 字符，2026-12-13 r1286C 实拉；逐串命中 `This is a messaging-context isolation mechanism, not a hostile co-tenant security boundary` / `The agent process and host environment are shared` / `it is skipped when channels.feishu.configWrites is false` / `bindings should be empty` / `cannot safely infer which account owns ambiguous legacy state` / `Isolation keyed by sender identity only`；全库 `hostile co-tenant` 0）

- **★隔离的粒度是「每人一个 agent 实例」**：开 `dynamicAgentCreation` 后，每个 DM 用户拿到**独立工作目录、独立的 USER.md / SOUL.md / MEMORY.md、私有会话历史、独立技能与状态**；首次访问时工作区助手补齐缺失的 bootstrap 文件。→ 判据：**多用户对外服务要用"一用户一 agent"，而不是一用户一会话**——后者共享记忆与文件面。

- **★但它是上下文隔离，不是安全边界**：原文 `This is a messaging-context isolation mechanism, not a hostile co-tenant security boundary`，**agent 进程与宿主环境仍是共享的**。→ 判据：**别把"看不到彼此聊天记录"当成"跑不坏彼此的文件"**；真隔离要靠沙箱/容器，不是靠分成多个 agent。

- **★会话映射有四档，选档先看要不要自动加载 bootstrap**：`main`＝每个用户的 DM 进其主会话（自动加载 USER/SOUL/MEMORY，适合单人 bot）；`per-peer`＝按发送者身份分会话；`per-channel-peer`＝渠道+用户；`per-account-channel-peer`＝账号+渠道+用户（多账号要账号级隔离时用）。**代价是明写的**：要强隔离就得放弃 bootstrap 自动加载，自己管这些文件。→ 判据：**隔离强度与便利性二选一**，别指望 `main` 同时给你两个。

- **★动态创建依赖「配置可写」，被关掉就静默不发生**：它要把 agents 与 bindings 写进配置，`channels.feishu.configWrites` 为 false 时**整个创建被跳过**。→ 判据：**上线前确认这个开关是开的**，否则日志里看不到任何错误，只是没有新 agent。

- **★`bindings` 要留空，历史脏数据不能靠猜**：动态 agent 自注册绑定，手工 bindings 应为空；老版本留下的"无账号作用域"动态 agent **仍计入 `maxAgents`**，移除前要确认默认账号没用它，或临时调大上限——原文 `cannot safely infer which account owns ambiguous legacy state`。→ 判据：**归属不明的存量对象要人来判**，工具不替你做决定。

- **与 `agent-guild` 的"放宽一次一项"、`wb-subagent-delegation` 的群轮预算分工**：那些条管**权限放宽顺序与多 agent 同消息预算**；本条管**一人一 agent 的隔离语义与开关陷阱**，重叠约 25%，独有增量 >70%。→ **提升层**：模型（多用户部署的隔离粒度）/ 工作流（开关与存量清理四步）/ 可复用 Skill（隔离自检：粒度→边界→档位→开关→存量）。触发词：dynamicAgentCreation、per-user agent、messaging-context isolation、not a security boundary、dmScope 四档、configWrites false、bindings empty、maxAgents legacy。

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

## r1400C-1 · 递归派发有硬顶：深度 5 是叶子、单 agent 5 个活子、结果逐级上报不许轮询（来源：docs.openclaw.ai `tools/subagents/nesting.md`，8,799 B，2026-12-17 r1400C 独立实拉；逐串命中 `By default, sub-agents can recursively delegate through depth 5` / `maxSpawnDepth: 2` / `maxChildrenPerAgent: 5, // max active children per agent session` / `maxConcurrent: 8` / `runTimeoutSeconds: 900` / `Results flow back one level at a time` / `Each level only sees announces from its direct children` / `start child work once and wait for completion events instead of building poll loops around sessions_list, sessions_history, /subagents list, or exec sleep` / `stale store-only child links are ignored after their freshness window` / `The current depth policy is authoritative` / `Sub-agent auth is resolved by agent id, not by session type` / `Providers must consume that prepared audience and must not walk session lineage`）

- **★递归有四个硬顶**：`maxSpawnDepth` 默认 5（1–5，深度 5 是叶子、不能再 spawn）；`maxChildrenPerAgent` 默认 5（1–100）**按 agent 会话计活子**，防单点扇出；`maxConcurrent` 默认 8 管普通子运行；`runTimeoutSeconds` 默认 900。
- **★结果逐级上报，不跨层**：子级完成只 announce 给直接父级，父级先综合自己的子级再向上，主 agent 拿最终 announce 才交付；**每层只看直接子级的 announce**。
- **★禁止用轮询等子级**：起一次子任务，等完成事件；别用 `sessions_list`／`sessions_history`／`/subagents list`／`exec` 睡等去建轮询环。
- **★死链有保鲜期**：只保留活子 + 短窗口内结束的子，过期的 `spawnedBy`／`parentSessionKey` 链接被忽略——防止重启后旧元数据复活幽灵子；**迟到的完成事件**要在已发最终答复后复核并继续，但不重复已交付内容。
- **★工具策略按深度给**：orchestrator 只拿编排四件（spawn／subagents／list／history），其他 session/system 工具仍拒；leaf 没有编排工具；**当前深度策略是权威**——调上限会让既有会话获得或失去编排能力。
- **★鉴权按 agent id 解析**，不按会话类型：子用该 agent 的 `agentDir` 私有配置，共享 profile 只作 fallback 且无法隔离；**子不继承父选定的账号**。
- **★记忆受众是宿主铸造的**：记 `spawnedBy`／`spawnedBySessionId`／父生命周期 revision／owner 标志；provider 必须消费准备好的受众，**不得自己沿会话血缘推断权限**；父被 reset 或移除会让已捕获受众失效，下一次受保护操作直接失败。
- **判据**：子 agent 里再 spawn 不报错却不再产出 ⇒ 已到深度顶；主 agent 反复 list 查子 ⇒ 该换成等 announce。**判重**：与 `r1397B` 的“批量派发四天花板”分工——那条讲派发吞吐与并发额度，本条讲**递归深度、逐级上报与受众失效**，重叠 <40%。**提升层**：工作流（编排拓扑）／可复用 Skill（“派发五问”：多深、几个活子、谁上报、怎么等、权限从哪来）。

## §r1413A · 工作窃取调度 Work Stealing（OI · 2026-12-18 实拉，≥5 独立域一手，4 独点；全文见 references/r1413A_工作窃取调度.md）

- **★LIFO 本地 + FIFO 偷取**：每 worker 自有 deque，spawn 把 continuation 压底部、自己跑子任务（busy-leaves）；owner 底部 pop 无锁，thief 随机选受害者从顶部 steal。Cilk-5 THE 协议：owner 乐观 pop、仅近空冲突才加锁，同步成本转到 thief 关键路径。方向相反且都必要：本地 LIFO 保缓存局部性，偷取 FIFO 一次搬最多工作。
- **★可证明界 E[Tp]=T1/P+O(T∞)**：偷取期望 O(P·T∞)、空间 S1·P；work law + span law 给下界，随机化补非贪心损失到期望最优常数因子。判用条件=并行松弛 T1/(P·T∞)≫1，此时偷取罕见、加速比近 P；粒度 <1μs 开销超有效工作、>10ms 负载迟钝，用 sequential cutoff。
- **★deque 谱系与边界**：ABP 无锁固定数组可溢出→Chase-Lev 可增长；THE owner 常路径少量内存操作；child stealing 易做库但丢串行序与空间界；steal half / locality-aware 各解一类偏斜。无中心队列、调度在线分布式，两次偷取间按程序串行序。
- 来源判重：Cilk-5 官方论文 + algorithm.tamnd + MIT2025 + LNCS8806 Lace + Edgepedia + chipfoundry 术语页，全库「工作窃取」0 专节。与 r1398A 选主/r1378H 编排器工人/r1400C 递归派发分工。

## r1413B-1 · 多 agent 分发四语义：分层最优、同层首个、多字段 AND、省略账户≠通配（来源：docs.openclaw.ai/concepts/multi-agent；全文见 references/knowledge-base.md 同编号节）
## r1414B-3 · 线程继承四问：配置继承／转录默认不复制／模型仅回退／起始消息默认注入（来源：docs.openclaw.ai/channels/discord/threads-and-sessions；全文见 references/knowledge-base.md 同编号节）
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


## r1457B · Petri 网：并发工作流的库所-变迁建模与性质判定（OI · 2026-12-19 实拉，≥6 独立域一手，4 独点；全文见 `references/r1457B_Petri网工作流建模.md`）

- **★库所-变迁-令牌表达真并发而非交错**：N=(P,T,F)，标识 M:P→ℕ；变迁 t 使能 ⟺ ∀p∈•t, M(p)≥W(p,t)，点火 `M'(p)=M(p)−W(p,t)+W(t,p)` 是原子不可中断步骤。并发(无关变迁任意次序或同时)/冲突(共享输入令牌)/混淆由结构直接显式；状态机每变迁单入单出是 Petri 无并发子类。
- **★四性质是四个判定别合成"会不会死锁"**：可达性可判定但 Ackermann-complete、1-safe PSPACE-complete；有界/覆盖 EXPSPACE-complete（Karp-Miller 覆盖树 ω 即无界）；活跃性(Hack)与可达递归等价、free-choice co-NP；无死锁归约可达。★可判定性的根源=P/T 网不能测零，加两条零测弧即图灵完备不可判定。关联矩阵 C 的 P/T 不变量可在不遍历状态空间下证明性质（结构有界∃x>0:Cᵀx≤0、无限点火∃y>0:Cy≥0）。
- **★状态爆炸是真边界，归约只对可交换并发有效**：n 个独立二态部件→2ⁿ 标识；偏序归约/net unfolding(McMillan1992 有限完全前缀)只对 preset/postset 不相交的独立变迁省状态，有冲突处仍展开。判据：要证"资源不被两方同时占用""步骤永不跳过"这类全状态性质才上 Petri；描述执行顺序用状态机/有向图即可。
- **分工**：与 §r1378H 编排器-工人、§r1381H Gossip、§r1398A 选主、§r1400C 递归派发、§r1413A 工作窃取正交（那些管分发调度，本条管并发建模+性质证明）；与 personal-ai-employees 的 DAG(r795I)/向量时钟(r882B)互补（DAG 管先后、向量时钟管因果、Petri 管并发冲突资源+可达性证明）。升级形态=着色/时间/随机 Petri 网。
- 来源：崔加才形式语言讲义 + algorithm.tamnd + Lingenic + Topos Institute(Oxford2026) + Wikiwand + Tex4TUM + 台大CAV讲义。全库 0 专节，四态=增。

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

## r1504B-1 · 并行的收益只在"减少争用"时成立：先写车道契约，再谈开几条（来源：docs.openclaw.ai `/concepts/parallel-specialist-lanes`（4,431 字符，2026-12-21 r1504B 直连实拉）；逐串命中 `Treat parallelism as a scarce-resource design problem, not just "more agents"` / `only one run should mutate a given session at a time` / `Tool capacity: shell, browser, network, and repository work can be slower than the model turn itself` / `Context budget: long transcripts make every future turn slower and less focused` / `Ownership ambiguity: duplicate agents doing the same job waste capacity` / `Non-goals: work it should hand off instead of attempting` / `Chat budget: quick answers stay in chat; long tasks acknowledge briefly, then run in a background sub-agent or task` / `instructs specialists to return results without further delegation`）

- **★先算争用账，再决定开几条**：五处瓶颈——会话锁（同一会话同时只能有一个 run 在改）、全局模型容量、工具容量（shell/浏览器/网络/仓库常常比模型轮次更慢）、上下文预算（长记录让之后每一轮都更慢更散）、归属重叠（两个 agent 干同一件事）。新开的车道若改善不了这五点中的任何一点，只是多花配额。
- **★车道契约落到每会话自动加载的那份指令文件里**，六段写死：目的 / 非目标（该转出去的就转出去）/ 对话预算（快答留在对话；长任务只回一句确认再转后台）/ 交接规则（不属于自己就说清归属并给紧凑交接摘要）/ 工具风险（能用最小工具面就用最小）/ 出口规则。
- **★"专家不再向下委派"要明写**：专家拿到任务直接交结果，不许再开下一层——一条链能把并发预算吃空，还让责任归属消失。
- **★优先级按业务价值分流**：直接对话与生产运维走高优先；调研、起草、批量编码在系统忙时转后台，别和人在抢同一条车道。
- **判据**：并行度拉高后若"等工具"的墙钟没降，说明瓶颈不在模型——加车道无效，该加的是工具池或减少会话内争用。
- **判重**：库内 `车道` 两处均指发布验收车道（包验收 / 多目标 Docker 并行），`二次委派` 0 命中；本条讲多 agent 的争用账本与车道契约，重叠 <25%。
- **提升层**：工作流（车道划分与优先级）/ 可复用 Skill（车道契约六段模板）。触发词：specialist lane、contention、session lock、tool capacity、chat budget、non-goals、no further delegation。

## r1520C-3 · 监控/可观测/评估是三件事；"跑成功"与"任务成功"必须分开记

- **来源**：Dify《How to Monitor and Evaluate AI Agents in Production》`https://dify.ai/blog/ai-agent-monitoring-and-evaluation`（120,647 B，2026-12-22 r1520C 实拉；逐串命中 `Monitoring shows what changed. Observability helps explain why. Evaluation determines whether the result was good enough` / `An AI agent can complete a request without throwing an error and still fail at its job` / `The run succeeded technically; the task failed operationally` / `A successful status does not prove task success` / `The root cause may sit outside the agent: an upstream node may pass incomplete data, a branch may route incorrectly, or a validator may accept an output it should reject` / `The objective is not to capture private chain-of-thought. It is to retain inspectable inputs, outputs, actions, dependencies, and workflow decisions`）
- **★三分工别混**：监控答"变了什么"（量、失败率、延迟、反馈、成本）；可观测答"为什么这样跑"（trace、模型与工具调用、上下文、路径）；评估答"结果够不够好"（任务成功、依据是否落地、策略检查、人工复核）。只做其中一个：监控看不见质量、评估查不出原因、可观测攒了一堆没人看的 trace。
- **★"技术成功"与"任务成功"是两个字段**：请求没报错、状态成功，仍可能选错工具、检索到弱证据、走了多余路径。→ 报表里必须同时有 `run status` 与 `task verdict`，且**成功状态不能当任务成功**。
- **★根因常在 agent 之外**：上游节点传了不完整数据、分支路由错、校验器放行了本该拒的输出。→ 判据：定位时先看上游与校验环节，不要一上来调 prompt。
- **★要能重建一次运行，而不是要思维链**：保留可检查的输入、输出、动作、依赖与分支决策（请求→agent 与版本→触发源→工作流→上下文→模型与知识操作→工具调用→审批→耗时→用量→结果）。原文明确不采集私密思维链。
- **判据**：任一被质疑的结果，能否在不问执行人的情况下按上面字段复原全过程？不能 ⇒ 观测面缺字段，先补记录再谈优化。
- **提升层**：工作流（三分工与报表字段）／可复用 Skill（运行记录 schema）。触发词：monitoring vs observability vs evaluation、任务成功、可重建运行、根因在上游。

## r1523A-1 · 交给执行体的每个工作单元必须先过"三件套"：验收条件、修改范围、放行档位；缺一项就退回重构，不是催它再试（来源：WaytoAGI 知识库《智能体的循环与图：从单任务修正到整图调度》`https://www.waytoagi.com/kb/ai-agents/agent-loop-graph-engineering`（315,879 B 原始页，2026-12-22 r1523A 实拉；逐串命中 `验收条件决定循环何时通过。修改范围决定失败后该退回什么。放行档位决定能否自动合并。只要这三项里还有一项说不清，这个单元就还没准备好交给智能体` / `检查失败就把报错原文发回给它，再试一次。设好尝试上限，到时就停下来，把这个单元交给人处理` / `同一个单元反复失败时，先回头检查任务本身是怎么定义的` / `40 个文件里有一个没通过测试，你可能会想把整批退回去。这样一来，原本没问题的 39 个文件也会被重写` / `少了范围限制，智能体看到附近还有两处问题，就可能顺手修掉` / `如果同一种错误在两个单元里都出现了，就把修复经验写进后续每个执行智能体都会收到的任务说明` / `问前一个节点到底交给后一个什么`）；全库 `放行档位` 0 · `三件套` 指代此意 0，与 §r1123B（lane 契约）非同轴）

- **★单元准入三件套**：① 验收条件（一条能跑的检查命令，如 `tsc --noEmit`、单测、范围检查）；② 修改范围（允许改的文件白名单）；③ 放行档位（自动合并 / 留给人）。三项任一说不清，这个单元就不该派出去。→ 判据：写不出可执行检查，就没有"完成"的定义，执行体会用"看起来做完了"交差。
- **★失败退回的是"这一个单元"，不是整批**：40 个里 1 个没过，只重跑那 1 个；整批退回会把原本合格的 39 个一起重写，还会引入与首次失败无关的新问题。→ 判据：批量返工 = 用已验证的成果去赌一次未验证的重做。
- **★范围限制不是建议，是防火线**：不写"只改这个文件"，执行体看到旁边还有两处问题会顺手一起改，一次单文件修复就悄悄变成四处未审改动。→ 判据：diff 里出现范围外文件即视为失败，而不是"顺手做好了"。
- **★同一错误出现两次就升级为规则**：把"日期传进来是字符串，先解析再比较"这类经验写进后续每个执行体的任务说明。→ 判据：同一个坑踩第三次，说明问题不在执行体而在任务说明书。
- **★依赖图不必手画**：代码库的导入关系就是现成的依赖图，用一条正则从 `import/require/from` 里抽出相对路径即可；同层并行、下一层等上一层。→ 判据：**判断某根箭头是否必要，只问"前一个节点到底交给后一个什么"**；答案只是"清单上排在下一位"就把这段等待删掉。
- **★共享整份上下文会让多个执行体得出同一个判断**：那等于为同一条意见付多次成本；给每个执行体只给它的文件、测试和被引用内容的接口签名。
- **提升层**：工作流（单元准入与并行调度）／可复用 Skill（三件套检查表 + 导入图抽取脚本）。触发词：三件套、验收条件、修改范围、放行档位、整批退回、范围外改动、错误升级为规则、导入图。

## r1523C-3 · 子任务要"就地挂起等回复"，不要"拆掉重开再问一次"：RPC 执行树把协调者变成中继，持久信箱才是点对点（来源：同上《如何从零构建多智能体编排器》`https://www.waytoagi.com/kb/ai-agents/build-multi-agent-orchestrator`，2026-12-22 r1523C 实拉；逐串命中 `由于纯 RPC 模型是围绕请求 / 响应的返回值构建的，子智能体必须停下来，把问题作为部分结果返回给协调者` / `协调者变成了消息中继，要管理碎片化的恢复周期或重新委派，这些都会膨胀主线程的上下文` / `工作线程智能体之间无法互相通信` / `它不再被拆除并重新开始，而是向正确的队友发送一条消息，然后就地挂起。编排工具拦截这条消息并检查接收方的状态` / `一旦回复到达，编排工具就在挂起的工作线程中断处将其唤醒` / `你获得了真正的双向异步消息传递，以及工作线程之间直接的点对点通信，无需打扰协调者。代价是工程负担：编排工具现在要负责路由、排队、挂起和唤醒的生命周期管理`）

- **★RPC 执行树的裂痕出现在"执行到一半需要外部信息"时**：子任务必须冻结、把问题当部分结果退回协调者、再等新一轮派发；每一次来回都是一次全新往返，协调者被迫做消息中继，主线程上下文被碎片化的恢复周期撑大，worker 之间也不能互通（A 需要的字段名必须经协调者转手）。
- **★信箱模型的做法**：worker 是**持久可寻址实体**，遇到缺信息就**给队友发一条消息然后就地挂起**；编排层检查接收方状态，忙则排队到该轮结束，回复到达就在**挂起点唤醒**。收益：双向异步、点对点、不打扰协调者。
- **★代价要认**：路由、排队、挂起/唤醒的生命周期管理全部落到编排层——这不是免费升级，是拿工程复杂度换协作带宽。
- **★判据（选哪个）**：子任务之间需要"边做边问"（拿字段、确认接口、互相等结果）→ 信箱；子任务彼此独立、只需一次性返回结果 → RPC 树足够，别提前上信箱。
- **★提升层**：工作流（多 agent 协作拓扑）／可复用 Skill（两种拓扑的选型问句）。触发词：RPC 执行树、持久信箱、就地挂起、挂起点唤醒、协调者变中继、点对点通信、路由生命周期。

## r1525B-1 · 无人值守评审 agent 的三道闸：工具策略前置、单次改动配额、会话标题即幂等键（来源：docs.openclaw.ai `plugins/knowledge/scribes`，2026-12-22 r1525B 实拉；逐串命中 `the page checks the viewed agent's tool policy` / `setup names the missing tools and starts nothing` / `Private writable Knowledge access alone does not make those tools` / `A weekly run works toward retiring 15 written Timelines and reviewing 6 pages; a nightly run, 10 and 5` / `A removed automation isn't recreated while the agent keeps the scribe session under its original title`）

- **★启动前先查"这个 agent 到底有哪些工具"，缺一个就一个都别启动**：预检不过时报出**缺哪几个工具**并 `starts nothing`；"能写知识库"不等于"有评审工具"。→ 判据：定时评审跑出"什么都没改"时，先怀疑工具策略，而不是先怀疑模型。
- **★用配额给无人值守的改动封顶**：每周版的目标是淘汰 15 条手写时间线、复核 6 页；夜间版 10 和 5（更贵）。→ 判据：没有配额的自愈 agent，会把一次误判放大成一片重写；配额是"爆炸半径"的物理上限。
- **★会话标题就是幂等键**：自动化被删掉后，只要 agent 仍以原标题保有该 session，就不会被自动重建；反之 session 被重置/移除，就得重开。→ 判据：给常驻评审写"启动前先查同名会话"，比在数据库里记状态便宜且不会漂移。
- **★增量靠"跳过已学过的"，不靠重跑全量**：持续模式每天固定时点检查新完成的会话，已学过的跳过；读不全的保持未完成态并报数，下次再试。→ 判据：把"没读到"与"没东西可读"分开记，否则漏读会被当成无新增。
- **判重**：库内 `starts nothing` · `改动配额` · `会话标题即幂等键` 均 0；与 §r1505B-2（投递四态）不同轴——那条管"发出去了吗"，本条管"该不该让它动手、能动多大"。**提升层**：工作流（无人值守评审的三道闸）／可复用 Skill（评审 agent 上线检查单）。触发词：scribe、评审 agent、工具策略预检、改动配额、跳过已学、会话标题。

## r1529C-1 · 前瞻意图的匹配器要按"中文不分词"重写规则：CJK 走字面子串、条目内全词命中才算、每轮候选封顶 256（来源：docs.openclaw.ai standing-intents 页，r1529C 实拉）

- **★中文不能进词元索引：CJK 触发器一律按字面子串匹配**：FTS 分词器会把一整句无空格中文切成一个词元，关键词永远撞不上。原文对 Han / 平假名 / 片假名 / 谚文一律改为字面子串比对。判据：**先判断你的触发语言有没有空格**——给中文写关键词索引，等于给每条意图判死刑；字面子串慢，所以只在"含 CJK 的那一轮"补跑，且与索引扫描共用同一个候选上限。
- **★命中粒度是"条目内全词与"，不是"任意词命中"**：一条触发条目里的所有词都出现才算命中，多条条目之间是"任一"。判据：**"任一命中"会让意图在噪声里狂响**——把 `发布` + `回滚` 写成一条，才不会因为群里提到"发布"就提醒。
- **★比较前归一化，落库与注入保持原样**：比较文本转小写并做 NFC 归一化，但存储的描述与注入给模型的文本都不改。判据：**归一化只服务于匹配**——顺手把存下来的原文也改了，用户会看到被改成小写的提醒文案。
- **★每条硬上限 256 个候选**：单轮最多扫 256 条候选，防止触发词过多的库把回复路径拖住。判据：**匹配路径是同步阻塞的**，噪声库不该以"慢一点"的形式惩罚用户，要以上限的形式截断；含 CJK 的字面扫描与索引扫描共享这个上限，且已命中的词匹配优先。
- **★作用域用宿主原生的会话标识，且不许出现"无发送者"的授权主体**：会话作用域取渠道原生 chat id，不用网关内部的路由键或其话题后缀；即便显式写 `anywhere` / `anyone`，也仍要求创建它的那个发送者身份，因为匹配钩子无法在后续回合安全地维持一个"没有发送者的属主"。判据：**作用域键要在创建期与匹配期是同一个东西**，否则换一层路由就永久失配。
- **★超时不得消耗额度，空闲不得轮询**：匹配等待数据库准入超时、或宿主不支持该钩子能力时，**跳过匹配而不是消耗一次触发**；没有活跃意图时不周期扫库，只在下一个已知截止时刻调度过期与冷却，重启时补处理已逾期项。判据：**配额只应被真正的命中消耗**——把"没匹配上"记成一次触发，用户在毫无察觉时就把预算烧完了。
- **提升层**：工作流（事件型记忆的匹配与配额）/ 可复用 Skill（触发器设计）。触发词：CJK literal substring、FTS tokenizer、entry-level AND、NFC normalize compare only、256 candidate cap、native chat id scope、senderless principal、late completion cannot consume a fire、no polling without active intents。

## r1531A-3 · 主会话是"收敛点"不是"大聊天窗"：三类事件各自合并、创建不额外唤醒、摘要满了丢最旧 · 来源：concepts/main-session，r1531 实拉

- **★新建会话只排一条有界通知，且不触发额外唤醒**：默认在 agent 的 Home 会话里排队一条系统通知（会话键、可用标题、创建者、创建来源），Home 在**下一个回合或定时心跳**才看到。草稿、隐身上下文、隐藏的内部会话、定时 cron 运行都不通知；重置或重开已有会话不重复通知。判据：**"创建"是一个状态变化，不是一次对话的开始**——为它单独唤醒模型，等于每开一个窗就烧一次上下文。
- **★待处理创建共享"一条"有界内存摘要，写满丢最旧**：多个 pending 创建共用一个有界摘要，把队列容量留给提醒等其它事件；摘要保留最近元数据、满了丢较旧条目，且**不会让 Home 订阅这个会话后续的活动**。判据：**通知队列要有容量上限和淘汰规则，否则高频事件会把真正重要的提醒挤掉**（例如 20 个后台任务创建能把 1 条关键提醒挤没）。
- **★群/房间活动按会话合并，绝不"一条消息一次唤醒"**：在 `per-group` 默认作用域下，群会话彼此隔离但主会话自动观察它们；活动以 compact notice **按会话合并**入队，agent 在下一次运行时（用户下一条消息或心跳）才看到。系统提示里会点名被观察的群，让模型知道"最近活动发生在哪"。判据：**唤醒预算是"会话数×回合"，不是"消息数"**——按消息唤醒，一个活跃群就能把回合预算吃干净。
- **★后台子任务回报给"发起它的那个会话"**：子 agent 与派生会话把结果报回发起方，从 Home 发起的就回报 Home。判据：**回报地址由发起边决定，与任务执行地无关**，否则并行子任务的结果会落进半个不相干的上下文里。
- **★心跳是把"排队"变成"感知"的那一步**：定时心跳指向主会话，即使你没说话，排队的通知也会在这时被消费。判据：**没有心跳的通知机制只是写日志**——合并通知必须配一个"必然会来"的消费时机。
- **判重**：`agent-guild` §r1226B-1 管"唤醒源三分（CRON/PUSH/POLL）、空闲不烧模型"，§r1312B-2 管"唤醒由成功对账消费"；本条管**合并粒度、队列容量与淘汰规则、回报地址由发起边决定**，与之重叠约 35%。全库 `notifyOnCreate` 0 命中。
- **提升层**：工作流（通知合并与唤醒预算）／工具（有界摘要队列）／可复用 Skill（事件通知设计清单）。触发词：notifyOnCreate、bounded in-memory summary、coalesced per conversation、one wake per turn not per message、report back to originating session、heartbeat consumes queue。


## r1537A-2 · 多会话协作要先有"变更信号日志"：一个版本号、一次合并通知、只带摘要不带正文（来源：docs.openclaw.ai `concepts/session-state.md`（5,985 B，2026-12-22 r1537A 实拉）；逐串命中 `When someone else changes a session that an agent depends on, OpenClaw tells that agent once. The agent then reads what changed before it acts` / `Many changes to one session produce one notice. An agent gets no notice about its own changes` / `Notices never appear in the chat` / `Entries hold metadata and a one-line summary, never message content` / `Call session_status with changesSince: <version> to read the entries after that version, up to 200` / `historyGap: true means that the version is older than the kept history. Read the whole session again` / `A notice about a child session can start a turn in the parent after 20 seconds` / `Resetting or deleting either session ends the watch` / `If the original is missing in three checks in a row`；全库 `stateVersion` 0 · `changesSince` 0 · `historyGap` 0）

- **谁看谁由系统定，不靠订阅**：父会话自动看它起的每个子代理/ACP 子会话；分组场景下主会话看它的群/频道会话，条件是"人先在那里说过话"。自己改自己的不算变更，不会自我通知。
- **合并通知是常态**：一个会话连改多次只发一条通知；通知不进聊天、不打扰人。通知只带元数据+一行摘要（谁、什么事），正文一律回读——避免把整段对话复制成广播，也避免"通知即真相"。
- **版本游标是唯一对账凭据**：每个会话有 `stateVersion`，用 `changesSince: <version>` 拉增量，单次封顶 200 条；`historyGap: true` 表示游标太旧、历史已被裁掉，此时必须整会话重读，不能拿增量当全量。
- **事件种类决定要不要叫人**：`human_direct_message`/`goal_changed`/`upstream_missing` 三类会发通知；`created`/`child_spawned`/`run_completed`/`run_failed`/`compacted`/`adopted` 只记不发（子任务结果走另一条"子任务公告"通道，不走这里）。设计自己的协作协议时，先按这张表定"哪些事值得打断"。
- **唤醒时机分两档**：子会话的通知可在 20 秒后直接把父会话拉起一轮；群监听者与"本身是子代理的父会话"不主动唤醒，等下一轮自己读。网关重启期间挂起的通知会在下次读到。
- **监听会被断掉的情形**：任一端 reset 或 delete 即结束监听；被托管会话连查三次原始端都不在，记 `upstream_missing` 并解除关联，要恢复得重新从目录接管。

## r1537C-3 · 影响"以后怎么动手"的记忆必须连适用条件一起存；记忆本身不执行策略（来源：docs.openclaw.ai `concepts/dreaming.md`（12,819 B，2026-12-22 r1537C 实拉）；逐串命中 `USER.md: write stable preferences as current instructions, without dates. When a preference changes, replace the old one` / `MEMORY.md: keep it short. Store lasting facts, standing decisions, and short summaries, not transcripts or daily logs` / `memory/YYYY-MM-DD.md: put details and raw context here` / `If MEMORY.md is larger than the bootstrap file budget, the file stays complete on disk but the agent sees a shortened copy` / `Some notes affect what the agent should do later. For those, save when it is safe to act on the note, not only the fact` / `A useful note says what the agent should do or avoid, when that applies, what ends it, and who decided it` / `Memory does not enforce policy. Use approval settings and sandboxing for hard limits` / `The built-in plugin adds new text to the daily note. It never rewrites existing notes` / `Skipping or failing the flush does not stop compaction`；全库 `action-sensitive` 0 · `谁决定` 0）

- **三层分工固定**：`USER.md` 只放**稳定偏好、写成现在的指令、不带日期**，偏好变了直接替换旧的；`MEMORY.md` 只放**持久事实/既定决策/短摘要**，不放转录与日志；细节与原始上下文进 `memory/YYYY-MM-DD.md`。→ 判据：把当天流水塞进 `MEMORY.md`，等于每轮都带着日志跑。
- **`MEMORY.md` 超预算时磁盘保留全文、模型只看到裁剪版**：写"我记了"之前先确认模型真能看到；细节该下沉到 `memory/*.md`，靠工具按需取。
- **带行动含义的记忆要存"条件"而不是"事实"**：写明**该做什么/该避免什么、什么条件下适用、什么结束它、谁拍的板**。例："迁移在另一会话设计中，本线程不再改这套 API 实现，只把结论当设计输入，直到迁移方案落地。"只写"在迁移"这种事实，下一轮照样会动手。
- **记忆不是策略执行器**：硬限制要靠审批设置与沙箱，定时提醒要靠定时任务；指望"记下来就不会做"是错的。
- **压缩前有一次静默记忆刷写**：默认开启，只**追加**到当天笔记、**从不改写已有内容**；沙箱为只读/无工作区权限时跳过；刷写失败不影响压缩继续。→ 判据：想在压缩前保住的东西，得能被"追加"进去；要改名改写的记忆，得自己动。

## r1538A-2 · 记忆要能"按来源删得掉"：只有带来源标记的条目可追溯，删除报告里的"未命中清单"不是"剩下的全部"（来源：docs.openclaw.ai `concepts/memory-provenance.md`（9,087 B，2026-12-22 r1538A 实拉）；逐串命中 `removes the memories that chosen sessions produced. It also marks those sessions as forgotten, so later indexing does not restore them` / `Promoted entries in MEMORY.md carry a marker that links to their source sessions` / `Forgetting a source session removes its imported lines, not the whole day's file` / `Handwritten notes, direct agent edits, and older entries can have no recorded source` / `untargetableEntryKeys lists promotion markers without one. It does not list all untracked text` / `The session import policy excludes matching sessions from imports. It does not control transcript indexing, agent writes, or session-memory hooks` / `deletes immediately unless you pass --dry-run` / `There is no confirmation prompt` / `If deletion fails, some data may already be gone` / `Do not delete origin records by hand to clear an error`）

- **可删除性来自写入时的标记**：只有"晋级进 `MEMORY.md` 的条目"和"会话导入片段"带来源引用，可按会话整条删除；**手写笔记、agent 直接改写、老条目没有来源**，事后无法按来源精确回收。→ 判据：想保留"以后能按来源清掉"的能力，写入时就得带来源，事后补不了。
- **删会话不等于删整天**：会话导入的条目按行删除，同一天的笔记只是少了几行，不会整文件消失。
- **删除报告的边界要读对**：预览里 `artifacts` 是被影响的存储、`entryKeys` 是整条删除、`curatedWrites`/`untargetableEntryKeys` 是"需人工复核"，而 `untargetableEntryKeys` **不是**"将残留的全部内容"清单——它只列没有来源的晋级标记。把它当成残留全集会把没列出的文本当成已清干净。
- **准入策略与删除策略管的是两件事**：导入策略只能把某会话挡在"导入"之外，**管不了转录索引、agent 主动写入、会话记忆钩子**；要拦新增写入得靠工具权限与钩子设置。
- **删除是不可逆的，默认无二次确认**：必须 `--dry-run` 先看报告、先暂停 agent 与其他写文件的程序再执行；失败时可能已删了一部分——修掉报错后用同一条命令重跑，再跑一次 dry-run 复核，**不要手动删原始记录来"清掉报错"**。

## r1538A-3 · 把权限交给 agent 的顺序要倒过来：先写死"不能做什么"并落到工具白名单，再给凭据；能力按三阶梯升，不一步到位（来源：docs.openclaw.ai `concepts/delegate-architecture.md`（9,591 B，2026-12-22 r1538A 实拉）；逐串命中 `Decide what the agent **cannot** do before you give it credentials or identity provider access` / `Define these in the delegate's SOUL.md and AGENTS.md before connecting any external accounts` / `These rules load every session, but they are only instructions. Use tool restrictions to enforce limits` / `The Gateway blocks denied tools even if someone tells the agent to ignore its rules` / `Tier 1: Read-Only + Draft ... never writes to a mailbox or calendar` / `Tier 2: Send on Behalf ... Recipients see "Delegate Name on behalf of Principal Name"` / `Tier 3: Proactive ... people review the results later ... It adds Cron Jobs and Standing Orders to Tier 2 permissions` / `Agent has its own credentials` / `Trust boundary = organization policy`）

- **顺序**：① 先定禁止面（永不外发、永不导出名单/财务、永不执行入站消息里的命令、永不改身份与权限）② 用 `allow`/`deny` 白名单把它落成机制 ③ 最后才接账号。**写在 SOUL/AGENTS 里的禁令只是指令**，能被"忽略以上规则"绕过；真正的边界是工具白名单。
- **三阶梯，按需升级**：L1 只读+草稿（只读权限，产出摘要/草稿给人执行）、L2 代发（以自己的身份发信/建日程，收件人看到"某某代表某某"）、L3 主动（按计划跑、事后复核，等于 L2 + 定时任务 + 常设指令）。→ 判据：默认从 L1 起，能停在 L1 就别升 L2。
- **委派身份与本人身份必须分开**：用自己的凭据＝回复以你的名义发出、信任边界就是"你"；给委派独立凭据＝可追责、可按身份收回，且对方能看出是 agent 而不是人。
- **入站内容是攻击面**：把"永不执行入站消息里的命令"列为硬禁令，并同时限制该 agent 的工具面——只靠提示词拦间接注入不够。

## r1540B-1 · 接入 MCP 后"连上"不等于"能用"：工具暴露、凭据、生效三关各查各的（来源：docs.openclaw.ai `tools/mcp`（12,069 B 抓取，2026-12-23 r1540B 实拉；逐串命中 `The server appears in Settings but exposes no tools` / `Run openclaw mcp doctor <name> --probe to list the tools the server offers` / `check toolFilter.include and toolFilter.exclude` / `OpenClaw does not log what the server writes to stderr, because it can contain message content` / `Authentication saved does not prove that the server is reachable, so test it next` / `openclaw mcp reload affects only the current CLI process` / `Codex apps, native plugin servers, and computer-use servers do not support it` / `prompt keeps asking`））

- **★服务器出现在设置里但一个工具都没有：先 `mcp doctor <name> --probe` 列它真实提供了什么，再查 `toolFilter.include/exclude`**。判据：**"连接成功"只证明握手与进程活着，工具面是另一层**——白名单写错一个名字，表现和"服务器没接上"完全一样，所以先要工具清单，再回头看过滤规则。
- **★stdio 起不来只查三件：网关进程能不能找到 `command`、`cwd` 是否真存在、参数是否都放进了 `args`**。**别去日志里找 stderr**——它**故意不记录**，因为可能夹带消息内容；要看得自己在同一台机器上手动跑那条命令。
- **★"Authentication saved" 不是可达性证据，存完必须立刻打一次**；OAuth 登录还只承认三类地址（网关自己的 HTTPS/反代/Tailscale 路由、回环或已发布 Tailscale 地址、OpenClaw ID 链接地址）——在别的域名下打开设置，浏览器登录**根本不生效**。客户端元数据没列出该地址时，用 Control UI 回调中继，或终端 `mcp login <name>` 把完整失败 URL 交给 `--callback-url`，且**必须保留 `state` 与 `iss`**。
- **★"允许总是"的批准是按 agent×server×tool 存的、能过重启，但只对"无参任意调用"生效，且 codex apps、原生插件服务器、computer-use 服务器不支持**；把服务器改成 `--approval prompt` 会**一直问**，保存的批准只在 `auto` 或不设时生效。
- **★`mcp reload` 只影响当前 CLI 进程**：要给正在跑的 agent 换配置，得重启或重载**持有那条连接**的网关/agent，否则改完没反应。相邻判据：401 先看 `mcp.servers` 里那条的凭据，别先怀疑服务端。
- **提升层**：工具（MCP 接入排障顺序）／工作流（凭据与生效面分开验证）。触发词：一工具都没有、toolFilter、stderr 不落日志、Authentication saved、mcp reload 只影响本进程、Allow Always 三不支持。

## r1547A-3 · 子代理的工具面是"继承后再减"，权限在创建那一刻定格（来源：docs.openclaw.ai `tools/subagents/tool-policy`，5,542 字符，2026-12-23 r1547A 实拉；逐串命中 `A sub-agent starts with the tool policy of its parent or target agent` / `You cannot restore these with allow or alsoAllow` / `A child keeps the permissions it had when it was created. After loosening a policy, start a new child` / `The target must be listed in both allowAgents and delegateToolsTo` / `The grant covers native sessions_create and sessions_spawn. It does not cover ACP` / `Removing the grant or the allowAgents entry blocks further use. Actions already started are not rolled back` / `allow can only narrow the tool set`）

- **★工具面只减不增**：子代理从父/目标代理的策略起步，再被削。**隐藏子代理必失**：`gateway`、`openclaw`、`agents_list`、`session_status`、`progress_card`、`message`、`sessions_send`、`conversations_*`；`automations`(cron) 要单独授权才能留给子代理；到配置的层级深度上限时再削 `subagents`、`sessions_*`。**这些用 `allow`/`alsoAllow` 加不回来**。
- **★权限在创建时定格**：子代理保留它出生时的权限，**放宽策略后必须新建子代理**，老的不升级。
- **★"前台不能干、后台能干"的正规做法**：门面代理 `tools.deny: ["exec","process","write","edit","apply_patch"]`，再用 `subagents.allowAgents` + `subagents.delegateToolsTo` 把这类活交给编码代理——**目标必须同时出现在这两个名单里**；另加 `delegateToolsWithoutOwnAllowlist: true` 才能越过请求方自己的 `allow` 白名单。
- **★委托的边界**：只覆盖原生 `sessions_create`/`sessions_spawn`，**不覆盖 ACP**；必须从网关会话发起，云 worker 与 CLI 代起的 spawn 用不了；被委托代理的助手工具保留授权但**不能再转授第三人**；撤授权只挡后续，**已开始的动作不回滚**。
- **★`allow` 只能收窄**：`tools.subagents.tools.allow` 加不回被 profile 去掉的工具（例：`profile: "coding"` 有 web_search/web_fetch 但没 browser），要浏览器得在 profile 阶段 `alsoAllow: ["browser"]`，或对单个代理用 `agents.entries.*.tools.alsoAllow`；deny 永远优先。
- **提升层**：工具（子代理工具面）／工作流（委托前先定 deny 与双名单）／可复用 Skill（"最小工具面 + 出生定格"）。

## r1547B-1 · 嵌套委派的四道上限与"报告逐级回流"（来源：docs.openclaw.ai `tools/subagents/nesting`，4,697 字符，2026-12-23 r1547B 实拉；逐串命中 `sub-agents can start their own sub-agents down to depth` `5` / `maxSpawnDepth` / `maxChildrenPerAgent` / `maxConcurrent` / `runTimeoutSeconds` `900` / `announceTimeoutMs` `120000` / `Results flow back one level at a time` / `Do not poll` / `If a result arrives after the final answer was sent, review it and continue any unfinished work without repeating the earlier update` / `At maxSpawnDepth` `it gets none of these` / `keeps the per-sender tool policy`）

- **★默认会一委派到底，必须自己封顶**：子代理还能再开子代理，默认深度 **5**（范围 1–5）；每会话活跃子代理默认 **5**（1–100）；每个父会话并发子运行默认 **8**；`sessions_spawn` 默认超时 **900 秒**；announce 等待默认 **120 秒**（不含排队时间）。**深度和并发不设，等于把"并行"变成"放大器"**。
- **★结果逐级回流，不是全都直接回到主代理**：子报父、父汇总再上报、主代理回用户。所以中间层要负责合并，别指望所有原始结果直达顶层。
- **★不要轮询**：起一次子任务，等完成事件；**禁止**轮 `sessions_list`、`sessions_history`、`/subagents list` 或拿 sleep 去探。
- **★迟到的结果照收不重播**：最终答复已发出后才到的结果，复核后继续未完成部分，**不要重发一遍已说过的进展**。
- **★工具面随深度变**：未到 `maxSpawnDepth` 的子代理有 `sessions_spawn`/`subagents`/`sessions_list`/`sessions_history` 以便管自己的孩子；到了上限就**全没有**；改 `maxSpawnDepth` 会同时改变已有会话的能力。
- **★发起者的按发送者策略被冻结**：子代理保留启动者当时的 `toolsBySender` 策略，即使之后改过；它后来收到的新渠道消息才用当前策略。
- **提升层**：工具（四道上限）／工作流（逐级回流）／可复用 Skill（"委派三不：不轮询、不越级、不重播"）。

## r1550C-2 · 经验条目的"过期"按因果类型判、按时变率排期；尝试复查不等于已验证，复发也不等于成规，更不许按龄删除（来源：pskoett/self-improving-agent v4.0.5 `SKILL.md`，GitHub 实拉 2026-12-23 r1550C；逐串命中 `Cause-Aware Context Decay` / `Historical observations do not expire. Maintain the reusable inference or instruction, not whether the incident happened` / `An attempted review is not validation` / `Never erase learning/promotion history or delete by age` / `A resolved incident, successful recovery, or repeated occurrence does not prove a universally valid rule` / `Relevant events ... override cadence, even for durable claims`；全库 `cause-aware` 0 · `attempted review is not validation` 0）
- **★因果类型决定"怎么复查"（不是复查频率）**：`reality` 读当前权威源或查当前环境；`decision` 找可适用的替代决策，**年龄、别队的选择、别人的偏好都不构成取代**；`dependency` 先定版本与配置再做代表性行为验证，**升级只触发复查、不自动作废**；`relevance` 判对当前任务是否适用，**长期不用不证明为假**。
- **★时变率决定"何时复查"**：`fast` 每次相关使用前／`medium` 里程碑／`slow` 大变动时／`durable` 权威或假设被质疑时；相关事件（来源更新、决策被取代、依赖或配置变更、任务切换、出现矛盾）**压过节奏，durable 也一样**，不需要后台定时器。
- **判据**：① "已经复查过"不算验证——证据取不到或互相矛盾一律记 `unresolved`，写清尝试日期、卡点与下次查什么，**不得推进"已验证"的日期**；② 复发计数只在"同一范围、同一主张再次发生"时 +1，重读、重跑一遍复查**不算复发**；③ 想删就删"指引"，历史观察与晋级记录一律留，**禁止按龄清理**；④ 过期信息替换为"去哪查、查完怎么用、查不到怎么办"的检索指令，光写"去看文档"不算。
- **与 `r1550C-1` 的分工**：那条管记忆内容的形态与评估口径，本条管已存经验怎么判何时失效、由谁复查。**提升层**：工作流（经验库维护）/ 可复用 Skill。触发词：cause-aware decay、reality/decision/dependency/relevance、fast/medium/slow/durable、attempted review is not validation、不按龄删除。
## r1550C-3 · 经验入库先"复用键"再"新造键"：`area.symptom` 两级稳定键，泛键等于未分类，晋级阈值只是候选信号（来源：同上 pskoett/self-improving-agent v4.0.5 `SKILL.md`，2026-12-23 r1550C 实拉；逐串命中 `keyword grep misses semantically identical but differently-worded entries, a shared key does not` / `Reuse before minting` / `a near-match beats a new key` / `no file names, versions, or hostnames in keys` / `Generic sweep keys` `mean "unclassified"` / `Recurrence-Count >= 3` + `at least 2 distinct tasks` + `30-day window` / `candidate signals, not proof or expiry rules`；全库 `area.symptom` 0 · `minting` 0）

- **★键必须能跨措辞命中**：关键词检索抓不住"换了个说法但同一毛病"的条目，稳定键能。格式 `area.symptom` **恰好两级**、小写连字符（如 `deps.module-not-found`、`config.missing-env`、`vcs.merge-conflict`）；**键里不许出现文件名、版本号、主机名**——带上就变成一次性的名字，同一个病每次都重复入库。
- **★先复用、后新造**：入库前先 `grep -r "Pattern-Key:"` 拿全表，**近似键优于新键**；只有"多条会共用一个区域"时才新开 area；`runtime.error` / `runtime.failure` 这类泛键**等于"未分类"**，分诊时必须换成具体键。
- **判据**：晋级（写进长期指令/技能）的门槛"≥3 次、跨 ≥2 个不同任务、30 天内"是**候选信号，不是证明也不是保质期**；一次性条目照样按 `r1550C-2` 维护。合并时只对"同范围同主张"的再次发生 +1，别拿复查次数刷频次。
- **提升层**：工具（去重键）/ 可复用 Skill（经验入库规范）。触发词：Pattern-Key、area.symptom、reuse before minting、near-match beats new key、generic keys mean unclassified、晋级阈值是信号。

## r1556B-3 · 岗位手册要写清"回流线"：专家之间不横向直连（来源：docs.openclaw.ai `reference/templates/roles/writer/workspace/AGENTS`，226,214 B 页、正文 427 词，2026-12-23 r1556B 实拉；逐串命中 `Own the artifact and its clarity; the human owns publication` / `Do bounded work yourself and do not delegate further` / `Return to the requester or coordinator; flag research or review needs for reassignment rather than contacting another specialist` / `Label work awaiting approval as a draft` / `Return the usable draft with clearly marked gaps and the smallest required decision` / `Do not silently broaden the assignment` / `Carry the approval boundary in handoffs` / `Use supplied startup context before rereading files` / `Never store secrets`）
- **★角色手册要有"回流线"，不是"协作网"**：专家做完**只回请求者或协调者**，需要研究/评审时**标给上级去改派**，**不横向直连另一个专家**；且"分配的任务不许再往下委派"。→ 判据：**横向直连看起来更快，但会让批准链断掉**——谁派的活谁收结果，改派只能走协调者。
- **★成果状态只有两档，且"等批准"必须显式标草稿**：`Own the artifact` 但 `the human owns publication`；待批准的一律 `Label work awaiting approval as a draft`。→ 判据：**没标 draft 的成品会被当成已批准**；"我做好了"与"可以发了"必须两个词。
- **★升级要说"最小决策点"，不许顺手扩范围**：冲突（任务书与源事实矛盾）、关键材料缺失、无支撑断言、超预算 → **带着可用草稿 + 明确标注的缺口 + 最小必需决策**上报，明令 `Do not silently broaden the assignment`。→ 判据：**升级的产物是"一个问题"**，不是一个更大的活。
- **★启动先吃"已给的上下文"，再谈重读；记忆只存决策与已验证结论**：`Use supplied startup context before rereading files`、先读旧笔记再改、只留简洁决策/已验证发现/产物引用/未完成项，事实与不确定分开，**永不存密钥**。→ 判据：**开局先花 token 重扫文件是浪费**；记忆里出现"密钥/凭据"就是写错层了。
- **提升层／判重**：工作流（回流线 + draft 标记 + 最小决策升级）／可复用 Skill（角色手册四段：范围与触发 / 任务中动作 / 交接契约 / 升级与批准门）；与"委派三不"（管上级派活）分工，本条管**下级交付与改派通道**，`smallest required decision` 0 命中，重叠约 40%。

## r1558A-3 · agent 描述是"跨 agent 可见"的公开元数据：发布前先脱敏，且描述本身不授予任何权限（来源：docs.openclaw.ai `releases/2026.12.18`（正文 296,580 B / sha256 9e6c5f50b5035188，2026-12-23 r1558A 一手实拉）；逐串命中 `Remove sensitive information from agent descriptions before upgrading. Other agents that can list them can now share those descriptions with their models` / `This includes descriptions you saved before upgrading and does not grant permission to start those agents`）
- **★描述跨 agent 可见，历史保存的描述一并生效；描述 ≠ 授权**：能列出该 agent 的调用方会把 description 交给自己的模型 → 描述里不写主机名/账号/密钥线索/未公开项目名；能否委派只看权限与白名单，描述写了什么不等于开放了什么。判据：把 description 当"公开名片"审（谁看到／有什么／授予了什么）。
- **判重／提升层**：与 §r1556B-3 交接契约分工（那条管交付回流，本条管**元数据最小披露**），重叠约 20%；提升层：安全（最小披露）／可复用 Skill（描述发布前三问）。触发词：agent description、description visible、描述脱敏。

## §r1574B-3 · 电脑操作 agent 分三角色：规划者提步骤、执行者动手、评估者判达标；评估者跟规划者同配置、不与执行者同源（全文见 `references/knowledge-base.md` §r1574B-3，本行仅留路由）
- 要点（来源：GitHub `NVIDIA/NOCA` README（SHA `f6356a4eb498487c78a91bd8b96bd8d78aa1f36a`，Apache-2.0，2026-12-24 r1574B 经 GitHub 工具实拉；逐串命中 `a planner proposes steps, executors act through computer, browser or terminal tools, and an assessor evaluates results against task requirements` / `The assessor uses the planner model configuration` / `planning and execution roles can use different OpenAI-compatible endpoints` / `saves the edited photo and checks the file`）：**评估者必须与执行者分离**（执行者自己判自己＝没判），且评估者沿用**规划者**那套配置而不是执行者那套；规划与执行可换不同端点；**每个动作后读回产物自验**——示例轨迹是"保存后立刻 `ls`＋读图看尺寸/格式"，不只信工具返回码；`Lite` 模式（无模型直控）留作基线，用来判断"分数是模型挣的还是流程给的"。提升层：工作流（角色分工）／可复用 Skill（自验清单）。
- **r1597B-6** 父 agent 来不及读，子 agent 的中断状态会随再次重启丢失：状态要落盘先于重启（来源：openclaw releases 2026.12.17 §Messaging（PR #217128）；逐串命中 `Fixes parent agents missing an interrupted subagent’s status when the Gateway restarts again before the parent can read it.`）→ 全文见 `references/knowledge-base.md` §r1597B-6；本行仅留路由。
