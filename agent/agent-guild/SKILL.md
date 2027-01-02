---
name: agent-guild
description: 管理本机多 AI 共享身份、规则、长期记忆与跨成员交接（纯本地 Markdown/JSON）。适用：用户问「我是谁/记得吗/上次聊到哪/帮我记住」，或执行跨 agent 交接、收件箱读写与归档。不适用：单技能写法体检（转 wb-skill-authoring）或记忆容量压缩治理（转 mi-memory）。
slug: agent-guild
protocol_version: "1.153.0"
version: 1.215.20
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
- **机检**：CRLF / STRAY_CR / FFFD；description 上限分层：本库门禁由本仓 `_tools/audit_skill_budget.py` / `_tools/skill_gap_audit.py` 执行 ≤320 字符（推荐≤260）；上方旧托管脚本 `skill_eval.py` 阈值仍为 1024（待同步）。异常即 LF 化修复（repo 与 live 同步），修后重跑 sha256。
- **重叠处置**：运行时治理 vs 编写期 ≠ 重复保留；同功能层 Jaccard>0.6 才列合并/淘汰候选。**淘汰/合并属 L2，须用户确认才执行，不擅自强删。**
- **调度**：不另建自动化；作为本学习技能的职责，随现有学习循环（agent-guild 上下文）每次运行附带或周期性触发。
- 参考方法：wb-skill-authoring（评估/去重合并）、meta/skill-hardline-and-curator（重叠/归档）、agent-evolution（生命周期治理）。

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

## r1217C-3 · 共享写入先拆后串行：默认各写各的文件/键，读时合并（全文见 references/knowledge-base.md）
## r1226A-1 · 多 Agent 先算“协调税”，只在判断确有价值处开自治；80%（全文见 references/knowledge-base.md）
## r1226B-1 · 主动型 Agent 把“唤醒与播报”放在模型外：事件层决定是否启动（全文见 references/knowledge-base.md）
## r1228B-3 · 跨会话消息不是“远程指令”：纯文本、命令不执行、不能代批权限；接收方按（全文见 references/knowledge-base.md）
## r1228C-1 · worktree 只隔离文件、不隔离仓库状态：`.git`、项目插件（全文见 references/knowledge-base.md）
## r1228C-2 · worktree 清理只认 git 可见的工作：被 gitignore（全文见 references/knowledge-base.md）
## r1231C-2 · 审批的可靠性是"送达 + 身份 + 记录"三件套，不是"有个审批按钮"（全文见 references/knowledge-base.md）
## r1243C-3 · 身份、准入、所有权是三本账：谁是谁 / 谁能发消息 / 谁能管安装（全文见 references/knowledge-base.md）
## r1286C-3 · 每人一个 agent 不是安全边界：它是「消息上下文隔离」（全文见 references/knowledge-base.md）
## r1312B-1 · 后台空闲不是"间隔调大"：先选触发源再选机制，扫描搬进调度器仍是轮询（全文见 references/knowledge-base.md）
## r1312B-2 · 唤醒由"成功对账"消费，不由"收到通知"消费；事务内先登记意图（全文见 references/knowledge-base.md）
## r1312B-3 · 三种"安静"是三个不同断言：worker 静默 / 数据库断开 /（全文见 references/knowledge-base.md）
## §r1378H · 编排器-工人模式 Orchestrator-Workers（全文见 references/knowledge-base.md）
## §r1381H · Gossip 协议与 SWIM 故障检测（全文见 references/knowledge-base.md）
## §r1384B · 服务网格 Service Mesh：治理与业务解耦（全文见 references/knowledge-base.md）
## §r1398A · 领导者选举与脑裂防护（全文见 references/knowledge-base.md）
## r1400C-1 · 递归派发有硬顶：深度 5 是叶子、单 agent 5 个活子（全文见 references/knowledge-base.md）
## §r1413A · 工作窃取调度 Work Stealing（全文见 references/knowledge-base.md）
## r1413B-1 · 多 agent 分发四语义：分层最优、同层首个、多字段 AND、省略账户≠通配（来源：docs.openclaw.ai/concepts/multi-agent；全文见 references/knowledge-base.md 同编号节）
## r1414B-3 · 线程继承四问：配置继承／转录默认不复制／模型仅回退／起始消息默认注入（来源：docs.openclaw.ai/channels/discord/threads-and-sessions；全文见 references/knowledge-base.md 同编号节）
## r1440B-1 · 多 agent 的收益要在"受控对比"里证：新骨干上单 agent（全文见 references/knowledge-base.md）
## r1442B-1 · 多 agent 讨论先把"谁手里有什么"广播出来：共享事实会被回声放大（全文见 references/knowledge-base.md）
## r1457B · Petri 网：并发工作流的库所-变迁建模与性质判定（全文见 references/knowledge-base.md）
## r1473C-2 · 记忆策略要拆成六个可枚举旋钮，而不是一段自由提示（全文见 references/knowledge-base.md）
## §r1489I · 一致性哈希：节点增删只搬 K/N 键（全文见 references/knowledge-base.md）
## r1504B-1 · 并行的收益只在"减少争用"时成立：先写车道契约，再谈开几条（全文见 references/knowledge-base.md）
## r1520C-3 · 监控/可观测/评估是三件事；"跑成功"与"任务成功"必须分开记（全文见 references/knowledge-base.md）
## r1523A-1 · 交给执行体的每个工作单元必须先过"三件套"：验收条件、修改范围、放行档位（全文见 references/knowledge-base.md）
## r1523C-3 · 子任务要"就地挂起等回复"，不要"拆掉重开再问一次"：RPC（全文见 references/knowledge-base.md）
## r1525B-1 · 无人值守评审 agent 的三道闸：工具策略前置、单次改动配额（全文见 references/knowledge-base.md）
## r1529C-1 · 前瞻意图的匹配器要按"中文不分词"重写规则：CJK 走字面子串（全文见 references/knowledge-base.md）
## r1531A-3 · 主会话是"收敛点"不是"大聊天窗"：三类事件各自合并、创建不额外唤醒（全文见 references/knowledge-base.md）
## r1537A-2 · 多会话协作要先有"变更信号日志"：一个版本号、一次合并通知（全文见 references/knowledge-base.md）
## r1537C-3 · 影响"以后怎么动手"的记忆必须连适用条件一起存；记忆本身不执行策略（全文见 references/knowledge-base.md）
## r1538A-2 · 记忆要能"按来源删得掉"：只有带来源标记的条目可追溯（全文见 references/knowledge-base.md）
## r1538A-3 · 把权限交给 agent 的顺序要倒过来：先写死"不能做什么"并落到工具白名（全文见 references/knowledge-base.md）
## r1540B-1 · 接入 MCP 后"连上"不等于"能用"：工具暴露、凭据、生效三关各查各的（全文见 references/knowledge-base.md）
## r1547A-3 · 子代理的工具面是"继承后再减"，权限在创建那一刻定格（全文见 references/knowledge-base.md）
## r1547B-1 · 嵌套委派的四道上限与"报告逐级回流（全文见 references/knowledge-base.md）
## r1550C-2 · 经验条目的"过期"按因果类型判、按时变率排期；尝试复查不等于已验证（全文见 references/knowledge-base.md）
## r1550C-3 · 经验入库先"复用键"再"新造键"：`area.symptom（全文见 references/knowledge-base.md）
## r1556B-3 · 岗位手册要写清"回流线"：专家之间不横向直连（全文见 references/knowledge-base.md）
## r1558A-3 · agent 描述是"跨 agent 可见"的公开元数据：发布前先脱敏（全文见 references/knowledge-base.md）
## §r1574B-3 · 电脑操作 agent 分三角色：规划者提步骤、执行者动手、评估者判达标（全文见 references/knowledge-base.md）

## 2027-01-02 回归 · RETENTION.md 阈值只认正整数：0/负值必须回落默认，groom 不得据此归档新数据（ag.py）

- **根因**：`load_retention()` 对 `key = value` 只做 `int(v)`，负数和 0 原样生效。`focus_days = -1` 把 cutoff 推到未来、`focus_blocks = -1` 把上限降到负值，下一次 `ag groom`（含 `ag bootstrap` 尾部的自动 groom）就会把刚写入的 current-focus 块全部归档；`daily_log_days = -1` 会把当天日志也转进 log/archive，`audit_max_lines = -1` / `audit_keep_lines = -5` 会照样触发审计轮转。这违反 SPEC §7.1「Conservative by default」与「非法值回落默认」的既有口径。
- **硬规则**：`load_retention()` 只接受 `int(v) > 0` 的阈值；0、负数与不可解析字符串一律回落 `RETENTION_DEFAULTS`（缺失/非法键回落默认，不保留上一行或负数）。改 RETENTION.md 后先 `ag groom --dry-run` 看影响面，再决定是否实跑。
- **回归测试**：新增同目录脚本 test_ag_retention.py，覆盖负/零 focus_days 与 focus_blocks、daily_log_days 与 audit 阈值、bootstrap 自动 groom、正整数阈值仍只归档过期块、load_retention 混合合法与垃圾值（修复前 6 处断言失败）。

```bash
python3 agent/agent-guild/scripts/test_ag_retention.py
```
