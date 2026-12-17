# wb-instruction-prior · 知识库

## r1150C · 确定性/非确定性指令二分原文段

来源：`https://code.claude.com/docs/en/best-practices.md`，2026-12-07 r1150C 一手 curl 实拉（52,474B，正文 52,095 字符）。

- `Every instruction you give Claude Code is one of these:`
- `Non-deterministic: you write the instruction, and Claude (the model) reads it.`
- `Deterministic: you configure the instruction, and Claude Code (the harness) has to execute this.`
- 五轴对照：`What it does`（`Prompt` / `CLAUDE.md` / `a skill Claude picks up` ↔ `hooks` / `a skill only the user can start`）；`What it can touch`（`The auto-mode classifier` ↔ `Deny rules` / strict sandbox / `managed settings`）；`When it's done`（ask for evidence / `/goal` / `/code-review` ↔ tests / type-check / Stop hook / CI）；`How much it spends`（effort / self-paced ↔ `--max-turns` / `--max-budget-usd`）；`Who has the last word`（Claude's summary ↔ branch protection / human review）
- `If you keep adding emphasis to a CLAUDE.md line and Claude still misses it, that's a sign the line belongs in a hook. The reverse holds too: if you have hooks for things that are only preferences, delete them and let Claude decide.`
- `"All tests pass" on its own tells you very little`
- `pnpm tsc --noEmit 1>&2 || exit 2`
- `If the hook blocks eight stops in a row with no tool call between them, Claude Code overrides the next block and ends the turn.`（与 hooks-guide 的 8 次上限互补：条件是"连续且中间无工具调用"）
- `Only write down what Claude can't find by reading the repo` / `Could it find this by reading the code?` / `Would it actually go and look?`
- `Skills are also lighter on context than CLAUDE.md for this kind of thing.`

## r1209C · 子目录指令要“走到才加载、每目录只查一次、父目录逐级回溯”；git 外只查当前目录，防止 /tmp 或 $HOME 的指令泄漏进来（来源：Hermes Agent 官方 Context Files 文档 `https://hermes-agent.nousresearch.com/docs/user-guide/features/context-files`，2026-12-10 r1209C 实拉 239,397B；逐串命中 `Prompt cache preservation` / `Each subdirectory is checked at most once per session` / `walks up parent directories` / `Each file gets its own provenance header` / `identical copies along the chain are deduplicated` / `Outside a git repository, only the working directory itself is checked` / `parents are never consulted` / `can't leak into unrelated sessions` / `same security scan as startup context files`）

- **★启动只装当前目录的指令，子目录的等“真读到那里”再装**：这样 `No system prompt bloat`，且 `Prompt cache preservation`——系统提示跨轮保持稳定。→ 判据：**别在启动时把整棵树扫进来**；按需注入既省 token，又不破坏前缀缓存。
- **★每个子目录一个会话只查一次，但要向父目录逐级回溯**：`Each subdirectory is checked at most once per session`；读 `backend/src/main.py` 时，即便 `backend/src/` 自己没有指令文件，`walks up parent directories` 也会找到 `backend/AGENTS.md`。→ 判据：**“只查一次”防重复，“向上回溯”防漏层**——两者一起，才既不会反复注入，也不会因为中间目录缺文件就断链。
- **★加载顺序按“越深越后”，每份带来源头，相同副本去重**：Deeper files appear later，更具体的指导优先；`Each file gets its own provenance header`（如 `## ../../AGENTS.md`），`identical copies along the chain are deduplicated`。→ 判据：**冲突时先看来源路径再判优先级**；没有出处头的“更具体”，很容易变成“不知道哪份在说话”。
- **★git 仓库外只查当前目录，父目录一律不看**：`Outside a git repository, only the working directory itself is checked`，`parents are never consulted`，所以 `/tmp` 或 `$HOME` 里放的 `AGENTS.md` `can't leak into unrelated sessions`。→ 判据：**没有仓库边界就没有可信的父链**；把家目录当父目录，会把无关项目的规则带进当前会话。
- **★子目录指令与启动指令过同一道安全扫描**：`same security scan as startup context files`，恶意文件直接拦。→ 判据：**按需加载不是免检通道**；晚进来的文件同样能注入，扫描不能只在启动时做一次。
- **与 §r1134A 分工**：§r1134A 讲“子目录指令不在启动时加载、首次读写该目录文件才加载”；本条补**每目录只查一次、父目录回溯、来源头与去重、git 外父链禁用、同扫描**五个边界。→ **提升层**：工作流（按需发现与优先级）/ 工具（来源头与去重）/ 可复用 Skill（上下文文件加载检查单）。


## r1219A-1 · 任务要变深不变量大：改写提示前先过四问，再按“可实验 / 偏好”分路（来源：GitHub `backnotprop/pstack`·`skills/sharpen/SKILL.md`（SHA `2a03402b704012a626e9351b4db9c05cfd3afd20`），2026-12-10 r1219A 实拉；逐串命中 `Say what a top professional in this field would do here that I am not asking for` / `Name the rawest material they would start from instead of what has already been digested for me` / `Name the specific methods and tools they would use` / `Say what, other than you or me, would show the result is right` / `Then rewrite my prompt to ask for exactly that` / `prototype any choice an experiment can settle and recommend an option based on what it observed` / `Leave product or preference choices that no experiment can settle for me to make`）

- **★“更深”不是“更大”**：改写前先答四问——① 这个领域的高手会多做哪一步（而我没要求）；② 他们会从什么**最原始的材料**起步，而不是我已经嚼过的二手总结；③ 会用哪些**具体方法与工具**；④ 除了你我之外，**什么能证明结果是对的**。判据：**只增加页数、步骤、交付物，四项一问没变，就是变大不是变深**。
- **★按四问重写提示，不按“多写一点”重写**：新提示要明确要求“高手会做的那一步 + 原始材料 + 具体方法 + 独立验证物”，并删掉原来那些只增加工作量的部分。判据：**改写后任务范围可以不变，但输入层级、方法密度、验收独立性必须至少一项上移**。
- **★能靠实验定的先做原型，靠偏好定的留给人**：任何可以用一次小实验分出优劣的选择（格式、阈值、检索策略、交互路径），要求先做最小原型并按观察结果推荐；产品取舍、审美、风险偏好这类实验定不了的，列成待用户拍板项。判据：**把偏好伪装成实验结论，是越权；把可实验项丢给用户选，是偷懒**。
- **与既有“一句话需求扩 brief”的分工**：既有条目管把模糊需求扩成可验收的八格 brief；本条管**在扩写之前先把任务的专业深度提上去**，并明确哪些选择该实验、哪些该由人定，重叠约 35%，独有增量 >65%。
- **提升层**：模型（任务定义从“做完”上移到“做深”）/ 工作流（四问→重写→实验/偏好分路）/ 可复用 Skill（提示锐化模板）。触发词：sharpen、deeper not bigger、top professional、rawest material、specific methods、independent proof、prototype what an experiment can settle、leave preferences to the user。

## r1238A-3 · 指令分两类：模型自觉 vs harness 必执行；判据是“反复强调仍漏就搬进钩子”，但 prompt/agent 钩子仍是另一个模型在判断，不算确定性

- **原文事实**（Claude Code《Best practices for Claude Code》`https://code.claude.com/docs/en/best-practices.md` 7,914 词，2026-12-11 r1238A 实拉；逐串命中 `Non-deterministic: you write the instruction, and Claude (the model) reads it` / `Deterministic: you configure the instruction, and Claude Code (the harness) has to execute this. This can be a hook, a deny rule, or a managed setting` / `A prompt or agent hook asks another model to decide, so it isn't deterministic either` / `If you keep adding emphasis to a CLAUDE.md line and Claude still misses it, that's a sign the line belongs in a hook. The reverse holds too: if you have hooks for things that are only preferences, delete them` / `add onFailure: "block" if the action should also be stopped when the hook itself crashes or times out` / `Keep "$defaults" in every list you set, because without it your entries can replace that list's built-in rules` / `If you ever find yourself at forty of them, most are probably preferences` / `sends Claude back to work if the script exits with code 2`）
- **判据**：① **两类指令不同层**：提示词/CLAUDE.md/技能是“模型读到后决定”，钩子/deny 规则/托管设置是“harness 每轮都执行”；只有后者能保证“每次都发生/永不发生”。② **搬迁判据双向**：加了 IMPORTANT 还反复漏 → 该进钩子；反过来给纯偏好配钩子 → 删掉，交回模型判断（钩子有误触发与维护成本）。③ **钩子类型也有确定性差异**：`prompt`/`agent` 钩子是“再问一个模型”，仍属非确定性；要硬保证就用 `command`/`http`/`mcp_tool`，并配 `onFailure: "block"`，否则钩子崩溃/超时=该项检查被跳过（安全扫描这类场景宁可拦下）。④ **列表要带 `"$defaults"`**：写 allow / soft_deny / environment 时若整表替换，会丢掉内置的“禁强推、禁生产部署”等块。⑤ **规模有上限**：到四十条钩子时多数其实是偏好；Stop 钩子用退出码 2 把模型打回继续干活，是“自检未过不放行”的标准接法。

## r1264B-3
- **（r1264B-3）自动注入只留 summary**：recall.summary（1–500 字符）是唯一可注入文本；triggers ≤20×1–100 字符禁换行/分号/竖线；importance 1–10；projects ≤20 禁换行/尖括号；带 approved_by/approved_at；非法块出 invalid-recall 诊断且永不注入；署名只来自 journaled provenance。（来源 OpenClaw《Knowledge records and ontology》）

## r1307A-3 · 指令入口文件按"单文件预算 + 根到叶链预算"两级管：根 ≤12k 字符、整链 ≤30k，长文外推到文档（来源：同上 `NousResearch/hermes-agent`·`AGENTS.md`，SHA `39b574ffeaec19424d348a73d7ec6d9d9a4509e5`，2026-12-14 r1307A 实拉；逐串命中 `python scripts/check caps this file at 12k chars and every root-to-area chain at 30k: long form goes in apps/docs/content/en/developer-guide/` / `This root file is a hub: what applies everywhere, then a routing table` / `Each area's AGENTS.md loads automatically when you work in that directory`；与既有"渐进披露/字数预算"重叠约 45%，独有增量 >55%）

- **★预算是两级的，不是一级**：单文件上限（12k 字符）挡"一个入口文件写爆"；**根→叶整链上限（30k 字符）**挡"每层都合规、加起来超支"——因为链上每层在工作到该区域时都会自动加载，真实注入成本是**链的和**。→ 判据：**只查单文件预算的治理，在多目录仓库里必然漏**。
- **★入口文件是 hub，不是文档**：根文件只写"处处适用的规则 + 一张路由表（哪块工作读哪份子文件）"；区域细则放在各自的子入口文件里，按目录自动加载（渐进披露的落地形态），长文一律外推到 `docs/`，入口只留"指令 + 指路"。
- **★预算必须由脚本强制**：写进 `check` 的 cap 里，超限即构红；口头约定或"记得别写太长"等于没有预算。→ 判据：**能被人绕过的预算不是预算**。
- **★移动内容要连带修指路**：把细则从根搬到子文件时，同一 PR 内把路由表、其他入口文件里的旧路径一起改掉，否则链上出现断链/双份。
- **落地**：给自己的入口文件（AGENTS.md / 技能根目录说明 / 项目指令）各标一行预算；新增内容先问"这是处处适用还是仅本区域"，仅本区域就下沉；超预算先迁移再新增。
- **提升层**：可复用 Skill（入口文件两级预算 + 路由表模板）／工作流（渐进披露的目录级落地）。触发词：12k chars、30k chain budget、hub file、routing table、long form goes to docs、入口文件名副其实、链预算、路由表断链。

## r1308A-2 · 只留一个权威工作流面，旧入口只在“迁移未完成/跨载体对齐”时维护（来源：GitHub `affaan-m/ECC`·`AGENTS.md`，SHA `77775009ddfee07b2068da82bb77e5b136a6616d`，2026-12-14 r1308A 经 GitHub MCP 实拉；逐串命中 `skills/ is the canonical workflow surface` / `New workflow contributions should land in skills/ first` / `commands/ is a legacy slash-entry compatibility surface and should only be added or updated when a shim is still required for migration or cross-harness parity`）
- **★单一权威面**：新工作流一律先进权威面（技能），再谈别的入口；同一件事在两套入口各写一遍，必然漂移。
- **★旧入口只是兼容层**：只有当“还有迁移没走完”或“跨载体对齐需要 shim”时才动它；说不出这个理由，就不许往里加新东西。
- **判据**：“旧入口也得同步才对称”＝**把兼容层当正式入口，永远拆不掉**；先写清 shim 的移除条件，再决定要不要加。
- **与既有条分工**：既有的两级预算管体积与路由；本条管**入口的权威归属与兼容层退役**。重叠 <25%。→ **提升层**：可复用 Skill（入口治理）／工作流（兼容层退役）。

## r1346A-3 · 指令文件的加载时点与来源边界：只在启动从工作目录读，安装树与他人 home 一律不认（来源：同上 `agent/AGENTS.md`，SHA `8602289b4e361852d97b8671488e13181deebfe9`；逐串命中 `Context files (agent/prompt_builder.py) load from the CWD only at startup and are capped` / `CONTEXT_FILE_MAX_CHARS` / `Never load an install-tree AGENTS.md as project context (PR #64611)` / `subdirectory hints reject paths outside the working dir so ~/.codex/AGENTS.md / ~/.claude/CLAUDE.md never mix in` / `head+tail truncated past _MAX_HINT_CHARS = 32_000` / `the truncation is logged, never queued as a chat status warning` / `context_file_max_chars does not raise that cap`；全库 `install-tree` 0 / `CONTEXT_FILE_MAX_CHARS` 0）

- **★加载时点=仅启动**：工作目录的指令文件只在会话开始时读一次并施加字符帽（`CONTEXT_FILE_MAX_CHARS`、按上下文窗口的动态帽、配置项三者取紧）；**中途重读=主动打掉提示缓存**，所以"改完指令想立刻生效"应换会话，而不是热重载。
- **★来源边界两道**：① 安装树里的 `AGENTS.md` 不得当项目上下文（否则一份仓库自带文件就能改你的行为，PR #64611 就是为此）；② 子目录提示拒绝工作目录之外的路径，`~/.codex/AGENTS.md`、`~/.claude/CLAUDE.md` 不会因为"正好在上级目录"混进来。判据：**"从哪读"与"读不读"是两条独立规则**，只做帽长不做来源校验，等于给外来文件开后门。
- **★超帽行为要可预期**：回合内追加的指令提示按**头+尾**截断（中段丢弃）到 32k，截断只记日志、不排队成聊天里的状态警告（不打断对话）；且这个 32k 帽**不被 `context_file_max_chars` 抬高**——两个帽管两件事。
- **★判据**：审计一条"总是莫名其妙遵守某规则"的会话，先查它有没有从安装树或他人 home 读进指令文件，再查是否中途热加载过（缓存被反复打断的另一半症状）。
- **★提升层**：工作流（指令来源治理）+ 工具（帽与截断策略）。与 r1345B-5 分工：那条管"根/局部怎么分层与 12k/30k 帽"，本条管**加载时点与来源白名单**，重叠约 40%。

## r1348B-4 · 项目指令文件"首个命中胜"：只加载一种；注入前扫描、截断、剥 frontmatter（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/prompt-assembly.md`，SHA `f51608d4bbb2a8a1c4693788bc52cc84df879c76`，2026-12-15 r1348B 经 GitHub MCP 实拉全文；逐串命中 `only one project context type is loaded (first match wins)` / `.hermes.md` / `HERMES.md` (walks to git root)` / `AGENTS.md` (cwd only)` / `A hit replaces a project file with a [BLOCKED: …] marker; the user's own SOUL.md ... is warned about and loaded anyway` / `capped at context_file_max_chars characters using a 70/20 head/tail split with a truncation marker` / `The cap scales with the model's context window (20,000-char floor, 500K ceiling)` / `YAML frontmatter stripped`；全库 `70/20` 2 处均为预算比例，`首个命中` 3 处均为选择器语义）

- **★优先级链只取一个**：`.hermes.md`/`HERMES.md`（走到 git 根）→ `AGENTS.md`（仅当前目录）→ `CLAUDE.md`（仅当前目录）→ `.cursorrules` / `.cursor/rules/*.mdc`；**首个命中即停**——四份叠加会互相打架，也会白付 token。
- **★注入前必过三件**：安全扫描（隐形字符/"忽略前述指令"/凭据外传 ⇒ 该项目文件被替换成 `[BLOCKED: …]` 标记）；截断（头 70% + 尾 20% + 截断标记）；剥 YAML frontmatter（`.hermes.md` 的 frontmatter 留给未来配置用）。
- **★信任类决定"警告还是拦"**：用户自己写的身份文件（在宿主配置根）**只警告、仍然加载**——它与配置文件同属"写入即人工批准"的信任类；来自项目目录的文件才可能被替换。
- **★上限随模型窗口缩放**：下限 2 万字、上限 50 万字，显式配置永远优先——不要用固定字符数卡所有模型。
- **判据**：指令"两套规则互相矛盾"⇒ 查是不是加载了不止一种；"某条规则莫名其妙"⇒ 查源文件有没有被 BLOCKED 或截断。**提升层**：工作流（指令优先级）/工具（注入前置处理）。触发词：first match wins、.hermes.md、AGENTS.md、CLAUDE.md、.cursorrules、BLOCKED marker、70/20 head/tail、context_file_max_chars、frontmatter stripped。

## r1399C-1 · 技能包的 token 记成三个桶，禁自动调用的单独一桶且不计分（来源：GitHub `openai/plugins`·`plugins/plugin-eval/references/technical-design.md`，SHA `73495568`，2026-12-17 r1399C 经 GitHub MCP 实拉；逐串命中 `trigger_cost_tokens` / `invoke_cost_tokens` / `deferred_cost_tokens` / `explicit_only_invoke_cost_tokens` / `skill payloads marked policy.allow_implicit_invocation: false in agents/openai.yaml; these remain visible as explicit load ceilings but are excluded from implicit trigger/invoke scoring`）

- **★三桶按"什么时候进上下文"分**：`trigger`＝名字/描述/起始提示（**调用前就占**，每个技能都在付）、`invoke`＝调用时加载的核心指令正文、`deferred`＝references/脚本（**后续才拉**）。→ 判据：想省常驻成本就先砍 trigger（描述别堆触发清单），想省单次成本就砍 invoke（正文别塞清单），references 再大也不算常驻。
- **★禁自动调用的是"可见上限"不算计分成本**：`policy.allow_implicit_invocation: false` 的技能单列一桶，**只作为显式加载的上限展示，不参与隐式触发/调用计分**。→ 判据：把手动技能混进常驻开销里算，会把"永远不自动加载"的东西误判为贵；两类要分开记账。
- **★必须先承认"估算就是估算"**：本地按文件内容算、确定性可重复、分档对着已发布技能语料标定，标签写明 `estimated-static` / `estimated-static-policy-aware`。→ 判据：没有宿主级遥测就别假装有；标签漏写＝把估算当实测。
- **判重**：`trigger_cost` / `invoke_cost` / `deferred_cost` / `explicit_only` 全库 **0 命中**；`allow_implicit_invocation` 仅在本技能 r1386A-1 讲"调用面两态"，那条讲**声明与描述写法**，本条讲**成本分桶与是否计分**，重叠 <35%。
- **提升层**：工作流（成本记账口径）／可复用 Skill（技能包预算三问：常驻多少、调用多少、延迟多少）。

## r1400C-2 · `/steer` 改当前这轮、`/followup` 另起一轮：投不进去就退回普通 prompt，绝不丢消息（来源：docs.openclaw.ai `tools/steer.md`，5,082 B，2026-12-17 r1400C 实拉；逐串命中 `It is for "adjust this run while it is still working" moments` / `If the current runtime cannot accept steering, OpenClaw sends the message as a normal prompt instead of dropping it` / `Works independently of the session's /queue mode` / `Starts a normal turn with the same message when the session is idle` / `queues quietly as a separate turn under the sender's identity and current policy` / `Set messages.queue.collaborativeSteeringFallback: "reject" to refuse instead and offer /followup` / `It does not answer a pending question, join a collect batch, or change the saved /queue mode` / `A queued notice means the message entered the queue, not that it changed the active run`）

- **★`/steer`（=`/tell`）只改“正在跑的那一轮”**：与 `/queue` 模式无关，空闲时以同一条消息起普通回合；runtime 不支持 steer 时**退回普通 prompt 而不是丢弃**——用户的话永远有落地。
- **★替别人 steer 有两种收口**：协作 steer 关闭时按**发送者身份与当前策略**静默排队成独立回合；或设 `collaborativeSteeringFallback: "reject"` 直接拒并引导用 `/followup`。
- **★`/followup` 是另起一轮，不是改动当前**：排在当前与已排队工作之后；空闲且无排队立即准入；**不回答待答问题、不加入 collect 批、不改已存的 `/queue` 模式**；提交者与策略按准入时算。
- **★系统只回报 queued／started／rejected**：`queued` 只代表进队，**不代表改了正在跑的那一轮**——把回执照当“已生效”是典型误读。
- **判据**：想改当前任务却把消息排到下一轮 ⇒ 该用 `/steer`；想让旧回合顺带回答等待中的问题 ⇒ 用错工具（`/followup` 不管待答）。**判重**：`r1263B-2`／`r1282C-3` 讲人工提问的首答与分支结局，本条讲**输入以何种身份进入运行（steer 当前／followup 后一轮）**，重叠 <40%。**提升层**：工具（会话输入通道语义）／工作流（“改这轮还是下一轮”的二选一）。

## §r1401A-4 · harness 十层：提示词拿不到的那部分（2026-12-17 实拉，claude-code-best-practice 一手）
- **★"prompt"一词两义**：用户敲进去的 ~6–60 tokens vs 推理时实际可见的 ~5k–50k tokens；后者由 harness 组装。**输出质量是对 (b) 的函数**，不是对 (a) 的函数——所以"把提示词写强一点"改不动大头。
- **★十层提示词永远拿不到的能力**：①子代理独立上下文（N 个≈N 倍有效窗口）②`allowed-tools` 硬拦（提示词是建议，模型可忽略；deny 规则不可忽略）③`paths:` 前缀按路径懒加载规则 ④hooks 在生命周期事件可**阻断**工具调用 ⑤`model:` 换端点 ⑥并行调度 ⑦跨会话持久化 ⑧110+ 模块化系统提示片段按特性条件装载 ⑨`skills:` 预载子代理起始上下文 ⑩`auto` 后台分类器预审权限。
- **★使用判据**：原子问答→提示词≈全部，直接用聊天即可；真仓级任务→质量=f(有效上下文, 模型能力, 迭代环)，用户只控有效上下文里的一小片。别拿"都是提示词"当不学 harness 的借口。
- 来源：`claude-code-best-practice/reports/why-harness-is-important.md`（SHA f6149e56）。判重：`harness 十` 0 命中；与 r1285A「harness 选路」不重叠（那条讲选哪个 harness，本条讲哪些能力只在 harness 层存在）。
