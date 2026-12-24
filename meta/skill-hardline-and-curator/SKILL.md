---
name: skill-hardline-and-curator
display_name: 技能硬线与生命周期
version: 1.15.18
modules: KI,MI
agent_created: true
module: KI
description: >-
  技能发布前的四条硬线与自动生命周期的两条可见边界：描述要在索引宽度内说完能力、正文指名被包装过的原生工具、
  平台门控要与脚本真实 import 对齐、非平凡逻辑发脚本而不是让模型每次现写；
  自动清理只碰它能读能写的技能，pin 只挡删除与流转、不挡继续改进。
  当要发新技能、评审技能 PR、或让自动清理动技能库时使用。
  触发词：description 60 chars、native tool naming、platforms gating、scripts 目录、curator、pinned 技能。
---

# 技能硬线与生命周期

**一句话结论：技能的"能不能用"取决于四件容易被跳过的事——描述放不进列表就当没写、正文指名裸 shell 就把模型从工具层赶走、平台门控与 import 不一致就装到一半才炸、非平凡逻辑留在正文里就每次都重写一遍；而自动生命周期的边界是"只碰它能读能写的"，pin 挡的是删除不是改进。**

## r1345C-1 · 描述要在索引宽度内说完能力：60 字符一句话、写能力不写实现、不重复名字与分类（来源：GitHub `NousResearch/hermes-agent`·`skills/AGENTS.md`，SHA `75dfce6fbc0db57a208532e2e6f1884ba7d477e3`，2026-12-15 r1345C 经 GitHub MCP 实拉全文；逐串命中 `description ≤ 60 chars, one sentence, ends with a period` / `60 is the width the index shows by default (SKILL_PROMPT_DESC_LIMIT)` / `State the capability, not the implementation; no marketing words ("powerful", "comprehensive", "seamless", "advanced"); don't repeat the name or the category name` / `a user's skills.index_desc_limit widens their own index and skill_manage budget, never this standard`）
- **★60 的来源是显示宽度，不是审美**：技能索引默认只显示 60 字符，超出的部分在列表里直接被吃掉——所以"描述写全"没有意义，**前 60 字符必须是一句完整的能力句**（一句话、句号收尾）。
- **★写能力，不写实现**：说"把 X 变成 Y"，不说"用 A 库调 B 接口"；营销词（powerful / comprehensive / seamless / advanced）一律删，**不重复技能名、不重复分类名**（列表里分类已经印在上方）。
- **★用户偏好可以放宽自己的索引宽度，但不构成标准**：把"某用户调宽了显示"当成写长描述的理由，等于让下一个人按截断版理解你的技能。
- **★判据**：把描述截到 60 字符，能力还读得出来 ⇒ 合格；截完只剩"一个用于……的""支持……的" ⇒ 重写。
- **★与 r1233B-2 分工**：那条讲 ≤160 字的极简描述写法（控制长度）；本条给**硬数字 60 + 索引宽度语义 + 三类禁写**，重叠约 50%。**提升层**：可复用 Skill（描述模板）+ 模型（列表可读性）。触发词：60 chars、index width、capability not implementation、no marketing words。

## r1345C-2 · 正文指名"被包装过的原生工具"，不指名裸 shell：`grep` 写 `search_files`、`sed` 写 `patch`（来源：同上；逐串命中 `Prose references native Hermes tools or the MCP servers the skill expects, in backticks` / `Never name shell utilities the agent has wrapped: grep → search_files, cat/head/tail → read_file, sed/awk → patch, find/ls → search_files target='files'` / `MCP dependencies are named with setup in ## Prerequisites` / `Third-party CLIs and pipelines are fine inside script files, not as the headline surface`）
- **★技能正文是写给模型的指令，指名裸工具就把模型赶出工具层**：写 `grep -rn` 模型就去起 shell（不可审计、跨平台即碎）；写"用 `Grep` 工具"才走受管的工具路径。映射：读文件 → `Read`，找文件 → `Glob`/`Grep`，改文件 → `Edit`，跑命令 → 声明好的 shell 工具。
- **★MCP/外部依赖写进 `## Prerequisites` 并带装法**：正文只说"用这个 MCP"，不给装法 ⇒ 模型要么猜参数、要么放弃。
- **★第三方 CLI 只进脚本文件**：`ffmpeg`、`imagemagick` 这类可以出现在脚本里，但不能当技能的门面——门面是工具，脚本是执行细节。
- **★判据**：正文里出现 `cat`/`sed`/`awk`/`find` 一类裸命令 ⇒ 改成工具名或挪进脚本；一整节都在讲"怎么调某个命令行"，说明它该是脚本而不是正文。
- **★提升层**：工具（工具层可审计）+ 可复用 Skill（工具名映射表）。触发词：native tool naming、search_files、read_file、patch、Prerequisites。

## r1345C-3 · 平台门控必须与脚本真实 import 对齐：POSIX 专属原语要么改跨平台写法，要么显式声明平台（来源：同上；逐串命中 `platforms: gating is audited against actual script imports` / `POSIX-only primitives (hardcoded /tmp, fcntl, termios, os.setsid, os.kill(pid, 0), /proc, signal.SIGKILL, bash heredocs, osascript, apt, systemctl) require a platform declaration` / `Fix cross-platform first (tempfile.gettempdir, pathlib.Path, psutil.pid_exists, Python filtering instead of grep); gate narrower only when the dependency is genuinely platform-bound`）
- **★先修跨平台，再考虑收窄**：硬编码 `/tmp` → `tempfile.gettempdir()`；字符串拼路径 → `pathlib.Path`；`os.kill(pid, 0)` 探活 → `psutil.pid_exists`；用 `grep` 过滤 → 语言内过滤。改得动就不该声明平台。
- **★真绑平台才声明，且声明要可核**：`fcntl` / `termios` / `os.setsid` / `/proc` / `SIGKILL` / bash heredoc / `osascript` / `apt` / `systemctl` 出现即需要 `platforms:`，并且该声明要能被"扫脚本 import"的方式核对——声明与实现不一致，等于装到一半才炸。
- **★判据**：一个技能在 Windows 上第一条命令就报错 ⇒ 不是环境问题，是没做平台分层；声明了 `[macos]` 却在 Linux 也能跑通 ⇒ 声明过窄，白丢用户。
- **★提升层**：工具（跨平台替换表）+ 工作流（发布前平台核对）。触发词：platforms gating、POSIX-only、tempfile、pathlib、psutil。

## r1345C-4 · 非平凡逻辑发脚本、目录三分：`scripts/` 给它代码、`references/` 给它知识、`templates/` 给它骨架（来源：同上；逐串命中 `scripts/, references/, templates/. Don't make the model inline-write parsers or non-trivial logic every call — ship a helper script and reference it by skill-relative path` / `~200 lines for a complex skill, ~100 simple` / `Cut intro fluff, marketing prose, and env-var re-explanations already in Prerequisites`）
- **★别让模型每次现写解析器**：非平凡逻辑（解析、批量转换、校验）做成脚本放进 `scripts/`，正文按**技能相对路径**引用它——每次调用都让模型重写一遍，既慢又不稳、还不可审计。
- **★三分不是可选**：代码进 `scripts/`、知识/长文进 `references/`、可复用骨架进 `templates/`；正文只留"什么时候用、按什么顺序做、怎么验"。
- **★长度锚点**：复杂技能约 200 行、简单约 100 行；超了先砍导语废话、营销话术、以及 `## Prerequisites` 里已经讲过的环境变量复述。
- **★判据**：正文里出现大段代码块 ⇒ 该搬进脚本；`references/` 里出现"步骤说明" ⇒ 位置放反了（步骤属于正文）。
- **★提升层**：工具（脚本化执行）+ 可复用 Skill（三分目录模板）。触发词：scripts dir、helper script、relative path、200 lines。

## r1345C-5 · 自动生命周期的两条可见边界：只把"能读能写"的技能交给自动复核，pin 只挡删除与流转、不挡改进（来源：同上；逐串命中 `touches only created_by: "agent" skills (bundled + hub-installed are off-limits)` / `prune_builtins lets the deterministic inactivity walk archive bundled skills but never adds them to the LLM pass's candidate list, and neither are skills.disabled names, which skill_view refuses — the fork must only be offered skills it can read and write` / `pinned skills are exempt from every auto-transition and the LLM review` / `skill_manage(action="delete") refuses pinned skills while patch/edit/write_file/remove_file still work so the agent can keep improving them` / `never deletes — archive is the maximum`）
- **★自动复核的候选集必须等于"它能读能写的那批"**：只碰 `created_by: agent` 的技能；内置件最多被确定性的闲置扫描归档，**绝不进 LLM 复核候选**；被禁用的技能名也不进——因为读它们的入口本身就拒读，让模型"改进一个它看不见的东西"只会产出垃圾。
- **★pin 的语义是"免于流转"，不是"免于改进"**：pin 挡掉一切自动流转与 LLM 复核，`delete` 也拒绝 pinned；但 `patch`/`edit`/`write_file`/`remove_file` 仍然可用——**保护一个技能不被删，和允许它继续变好，是两件事**。
- **★上限是归档，不是删除**：最坏结果只是移到 `.archive/`，可恢复。
- **★判据**：清理逻辑里出现"按名字直接删"⇒ 越界；复核提示里出现一个读不到的技能 ⇒ 候选集筛错了。
- **★与 r1201C-1 分工**：那条讲两档节奏（14 天 stale / 30 天归档）、零使用宽限、pin 与 cron 引用跳过；本条补**候选集可见性与 pin 的两面性**，重叠约 40%。**提升层**：工作流（生命周期治理）+ 工具（候选集与 pin 语义）。触发词：created_by agent、disabled skills、prune_builtins、pinned delete refusal。

## r1346B-5 · 指令型工具不给分页：模型只读第一页，后面的当不存在（来源：同上 `tools/AGENTS.md`，SHA `8b346a3a85d9e043f64bc8a0a91d6c16f3673421`；逐串命中 `No offset/limit on instructional tools (skills, prompts, playbooks) — models read page 1 and skip the rest (root rubric)`；全库 `分页` 56（均指文档读取或历史翻页，无"指令型内容禁分页"这条判据））

- **★指令、提示、操作手册这类"要照着做"的内容不要 offset/limit 参数**：给了分页，模型读第一页就当成全文，后面几步直接消失——**它不是"懒得翻"，而是"不知道还有"**。
- **★超长就重写，不要切页**：把指令压到一页能读完（删导语、删重复的前置说明、把细节移到引用文件），或在正文顶部写"完整清单见 X"让模型自己去取；分页是给检索用的，不是给执行用的。
- **★判据**：一份技能/剧本/检查单出现"第 2 页"且被模型漏读 ⇒ 结构问题，不是模型问题。**提升层**：可复用 Skill（技能结构）+ 工具（工具面设计）。与 C-1「描述在索引宽度内说完」同源分工：那条管描述长度，本条管正文可读性。

## r1347A-1 · 一张注册表派生全部面向：命令/别名只登记一处，帮助、补全、各平台菜单自动跟随（来源：GitHub `NousResearch/hermes-agent`·`hermes_cli/AGENTS.md`，SHA `e63c2da788f56a540e278f3151d8cd13401bb471`，2026-12-15 r1347A 经 GitHub MCP 实拉全文；逐串命中 `COMMAND_REGISTRY` (list of `CommandDef`) is the single source; everything derives from it` / `Adding an alias = add to aliases; every surface updates automatically` / `There is no elif ladder — do not add one` / `a cli_only command becomes gateway-available when truthy`；全库 `COMMAND_REGISTRY` 0、`单一注册表` 0）

- **★清单不是"多处维护"而是一处登记、多处派生**：命令表一个 `CommandDef`（name/description/category/aliases/args_hint/是否仅某面/门控开关）→ CLI 分派、帮助行、跨面可用清单、平台菜单、子命令映射、自动补全、分类帮助全部由它生成。**别名只在 aliases 里加一次，所有表面自动生效**。
- **★禁止"再加一条 if/elif 阶梯"**：分派走表驱动（`canonical -> (方法名, 是否传原串)`），找不到就按命名约定回落 `_handle_<name>_command`。判据：出现第二处手写分支表就是结构问题。
- **★"仅某面可用"要拆成两件事**：既要有"另一面也能分派到"的注册（否则对端报未知命令），又要有"默认不展示、门控打开才展示"的可见性——两者不能用一个布尔代替，否则要么看不见要么调不通。
- **落地用法**：维护 skills 目录/工具清单时，只维护**一张表 + 每项一个处理函数**，帮助与索引从表生成；新增能力只审一处 diff。

## r1347B-3 · 兼容是行为契约不是全局版本号：加关键字字段、旧签名只收自己声明的部分、弃用要给两轮缓冲（来源：GitHub `NousResearch/hermes-agent`·`plugins/AGENTS.md`，SHA `fa49dc66c24056d94ee9512f16b5ca0870b6b86e`，2026-12-15 r1347B 经 GitHub MCP 实拉全文；逐串命中 `Compatibility is a behavior contract, not a monolithic PLUGIN_API_VERSION` / `Hook payload data is added as keyword fields; callbacks are signature-inspected so old narrow signatures receive only the fields they declare` / `Never remove or rename PluginContext methods; new parameters are optional with defaults` / `Deprecations: once-per-process warning, documented replacement + migration note, ≥ 2 subsequent minor releases before removal` / `Compat tests ... assert outcomes — never exact registry/catalog counts`）

- **★不设"一个大版本号说了算"**：兼容靠逐面约定——载荷只**追加关键字字段**、回调按签名检视（旧窄签名自动只收它声明的那几个）、旧方法不删不改名、新参数带默认值、未知清单字段忽略。
- **★弃用三步走**：进程内一次告警 + 文档写替代与迁移办法 + **至少再跨两个 minor 才移除**；没有这三样就移除，等于让使用者在下一次更新时炸。
- **★兼容测试断言行为，不断言计数**：冻结的旧件走真实发现路径、断言"工具注册了/钩子收到了预期字段"；断言"共有 24 个工具"这种计数是最脆的测试。
- **判据**：一次改动同时"加字段 + 改语义 + 删旧名" ⇒ 拆成三次；测试里出现 `len(...) == N` 的注册表断言 ⇒ 换成行为断言。

## r1348A-4 · 该写成技能还是工具：三条判据，默认选技能，包装外部 CLI 不升工具（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/creating-skills.md`，SHA `527b18d6493910773f6ed4d9345f0997522bdda0`，2026-12-15 r1348A 经 GitHub MCP 实拉全文；逐串命中 `The capability can be expressed as instructions + shell commands + existing tools` / `It requires end-to-end integration with API keys, auth flows, or multi-component configuration` / `It needs custom processing logic that must execute precisely every time` / `It handles binary data, streaming, or real-time events` / `It wraps an external CLI or API that the agent can call via terminal or web_extract`；全库 `Skill 还是 Tool` 0、`技能还是工具` 0、`Skill vs Tool` 0）

- **★三条判据一次性分完**：① 指令+shell+现成工具就能表达 ⇒ 技能；② 需要内置密钥流/多组件配置、必须每次精确执行的定制逻辑、二进制/流式/实时 ⇒ 工具。
- **★默认选技能**：写技能不改 agent 代码、能共享、能进搜索/扫描/发布管道；只有"每次都靠模型照说明做会不稳"时才固化成工具。
- **★"包装外部 CLI/API"属于技能**：凡经 terminal/web_extract 能调到的，没有理由为它维护一套 Python 集成。
- **★判据反过来也成立**：一个技能若反复要求模型自己写解析器、重试、鉴权，说明缺的是**脚本或工具**，不是更长的说明文字。
- **判据**：新能力先问"照说明做能不能稳定复现"；不能 ⇒ 做工具，能 ⇒ 做技能。**提升层**：可复用 Skill（能力形态选择）/ 工具（实现形态）。触发词：Skill or Tool、instructions + shell、auth flows、must execute precisely every time、binary/streaming/real-time、包装外部 CLI。

## r1386A-1 · 调用面是技能的第一属性：手动触发与模型触发两态必须显式声明，描述写法随调用面切换（来源：GitHub `mattpocock/skills`·`.agents/invocation.md`，SHA `4877b32cd55bf708be61d90b95b720003f0ffdb5`，2026-12-16 r1386A 经 GitHub MCP 实拉全文；逐串命中 `Set disable-model-invocation: true in the frontmatter (Claude Code) and policy.allow_implicit_invocation: false in agents/openai.yaml (Codex)` / `The description is human-facing: a one-line summary read by a person browsing slash-commands. Strip trigger lists` / `The description is model-facing and keeps rich trigger phrasing` / `could the model usefully reach for this autonomously? (Reuse is the reason to extract a skill, not the test.)` / `Keep the two in sync: a skill is user-invoked in both harnesses or neither`；全库 `allow_implicit_invocation` 0 命中）

- **★两态要写在同一处、成对出现**：手动触发 = `disable-model-invocation: true` + `policy.allow_implicit_invocation: false`；模型触发 = 两个都不写。**只写一半就是两套 harness 里行为不一致**——一边能自动触发、一边不能，等于同一技能两份人格。
- **★描述是写给"谁"看的，由调用面决定**：模型触发保留触发短语（"当用户要…/提到…/要求…"），因为是给模型做匹配用的；手动触发**删掉触发清单**，只留一句人能扫懂的能力摘要——手动技能的描述堆满"Use when…"，既不会被模型用、又让人读得累。
- **★判定标准不是"有没有复用价值"，而是"模型能不能自己想到要用它"**：复用价值只解释"为什么值得抽成技能"，不解释"该不该自动触发"。高危/昂贵/需要人拍板的（发布、付款、删库、对外沟通）一律手动触发。
- **★判据**：一个技能设了禁自动调用，描述里还写着 5 条 "Use when…" ⇒ 描述写错了面；一个技能默认自动触发，描述却是"这是一个用于…的工具" ⇒ 模型永远匹配不上。**提升层**：模型（自动触发命中率）/ 可复用 Skill（双清单模板）。触发词：invocation、user-invoked、model-invoked、disable-model-invocation、allow_implicit_invocation、human-facing description。

## r1386A-2 · 跨技能依赖只认"点名 Skill 工具"，深链与裸 `/name` 都不算调用（来源：同上；逐串命中 `Call the Skill tool with "grilling"` / `not deep ../other-skill/FILE.md cross-references, and not a bare /skill-style mention left for the model to interpret` / `Naming the tool is what gets it fired: most harnesses expose skill invocation as a tool the model calls, and spelling that out gets a higher hit rate` / `Dropping the leading / also keeps this harness-neutral` / `The Skill tool takes one skill per call. A step that needs two skills is two calls, not one call with two names`）

- **★依赖要写成一条指令，不是一条路径**：`Call the Skill tool with "X"` 是唯一可靠写法。写 `../other-skill/FILE.md` 让模型自己去读文件，绕过技能的加载与授权路径（换 harness 即失效）；写裸 `/name` 是把"命令"当成普通文本，模型可能只当名词读过去。
- **★点名工具比点名技能命中率高**：多数 harness 把技能调用暴露成一个工具，把"调工具"这三个字写出来，触发率明显高于在正文里丢一个 `/name` 等人猜。
- **★去掉前导 `/` 反而更稳**：`/` 绑定某一家 harness 的触发语法，纯技能名是中立写法，换宿主不用改。
- **★一次只调一个，两个就写两次**：`Call the Skill tool twice, for "A" and "B"`；写成"用 A 和 B"会被读成一次调用塞两个参数，结果只跑到一个。
- **★判据**：正文出现 `../` 跨技能文件引用 ⇒ 改成点名调用；出现"用 X 技能和 Y 技能"⇒ 拆成两句"twice, for"。**提升层**：工具（技能调用路径）/ 工作流（多技能串联写法）。触发词：Call the Skill tool、cross-reference、bare /name、harness-neutral、one skill per call。

## r1386A-3 · 可达性不变量：手动技能永不可被其它技能调用，前置条件必须改写成"给人的指令"（来源：同上；逐串命中 `A user-invoked skill may invoke model-invoked skills, but it can never reach another user-invoked skill` / `Each harness excludes a user-invoked skill from the model's reach in its own way, so nothing but the human can fire it: no other skill can` / `phrase it as an instruction for the human to act on: "tell the user to run /setup-matt-pocock-skills", never as a Skill tool call` / `Merely reading GLOSSARY.md for vocabulary is a one-line prose pointer, not the domain-modeling skill`）

- **★可达性是单向的**：手动技能可以调模型技能；模型技能永远调不到手动技能（点名也不行，宿主层面已经把它从模型可达集合里摘掉）。**所以"前置条件"不能写成调用。**
- **★前置条件是手动技能时，改成一句给用户看的话**："先让用户运行 `/setup-…`"，而不是 `Call the Skill tool with "setup-…"`——后者在模型侧必然失败，还会被误判成"技能写错了"。
- **★引用分三档，只有第三档算调用**：① 纯词表指针（"术语见 GLOSSARY"）——一行说明；② 主动纪律（挑战用词、补边界场景、写 ADR、就地更新词表）——这才是那个技能；③ 工具调用。把 ① 写成 ③ 会让技能链无谓变长，把 ② 当 ① 会让纪律失效。
- **★判据**：技能里写了"调用某手动技能"⇒ 改成"提示用户运行"；写了"参考 X 技能的做法"却没有任何动作 ⇒ 要么删掉，要么写成明确的主动纪律。**提升层**：工作流（前置依赖与门控）/ 模型（不把引用误当调用）。触发词：reachability、user-invoked chain、tell the user to run、passive vs active、GLOSSARY pointer。

## r1386B-1 · 技能是"带版本锚的整件工件"：整件替换 + 回传 `skillHash`，变了就 409，同步来的只读（来源：n8n 官方 API 文档 `docs.n8n.io/connect/n8n-api/build-and-run/skills.md`，22,119 B，2026-12-16 r1386B 全站重拉后逐页 `.md` 实拉；逐串命中 `Replace the skill and save it as the next version. Send the whole skill: the body of the retrieve endpoint is a valid body` / `Send back the skillHash you read: if the content, the place or the availability of the skill changed since then, the save fails with 409` / `The content of a synced skill is read-only: a change to it fails with 400` / `skillHash`；全库 `skillHash` 12 命中均非此语义）

- **★技能不做局部补丁，做整件替换**：更新 = 把读出来的整份（instructions + references + scope + 两个曝光开关）改完整体写回，服务端保存为下一版本。**局部 diff 式更新在技能这种"多文件、多引用"的工件上必然漏字段**——漏一个引用就等于把技能改残。
- **★写回必须带版本锚（`skillHash`）**：读时拿到的 hash 原样回传；内容、位置（scope/projectId）、可见性任一项在期间变了，保存 409 而不是静默覆盖。**这是"协作编辑技能库"的最小防覆盖机制**——比"改完再人工比对"可靠。
- **★同步来的技能只读**：`source: github` 的同步件改内容直接 400，要改只能改上游仓库。→ 判据：本地对同步件动刀的改动，下次同步必被冲掉（与 r1383A-c 类"同步覆盖"同源，本条给 API 层证据）。
- **★服务端忽略的字段要点明**：`id`/`source`/`latestVersion`/`createdAt`/`updatedAt` 由服务端说了算，客户端传了也不生效——技能管理脚本不要把这些当"可写状态"。**提升层**：工具（版本锚）/ 工作流（协作写回流程）。触发词：skillHash、409、whole skill、read-only synced、optimistic concurrency。

## r1386B-2 · 曝光面是两个独立开关，删除有引用保护：`availableToAssistant` 与 `availableToMCP` 分开、被引用的技能不可删、同域同名 409（来源：同上；逐串命中 `availableToAssistant` / `availableToMCP` / `Delete a skill with all its versions. A skill that an agent uses cannot be deleted` / `A name that another skill in the same scope uses fails with 409` / `scope` `project` `instance`）

- **★"谁能用"不是一个布尔**：同一份技能可以 `availableToAssistant: true` + `availableToMCP: false`（只给对话助手、不给 MCP 客户端），反之亦然。**默认全开是把只该给人用的能力暴露给自动化通道**——高危技能（发布、付款、批量删除）应只对助手开放，MCP 侧关掉。
- **★删除不是单条命令，是一道引用检查**：被任何 agent 使用的技能删不掉；删 = 连同全部历史版本一起删，所以"先删再重建"不是回滚手段。
- **★同名冲突按域判定**：同 scope（project / instance）内重名 409；跨 scope 允许同名——**"同名"的判据是作用域，不是全局字符串**。
- **★判据**：技能表里只有"启用/停用"两态 ⇒ 缺曝光面；删除逻辑不查引用 ⇒ 会在别人流程中途抽掉技能。**提升层**：工具（曝光开关）/ 工作流（删除前引用核查）。触发词：availableToAssistant、availableToMCP、delete guard、scope 409。

## r1386B-3 · 分层体量上限就是结构预算：名字 128 / 描述 1024 / 正文 65,536 字符 / 引用 500 条（来源：同上；逐串命中 `name` `maxLength: 128` / `description` `maxLength: 1024` / `instructions` `maxLength: 65536` / `references` `maxItems: 500` / `path` `maxLength: 512` / `isBinary`）

- **★四层各有天花板，写之前先分配**：名字 128、描述 1024、正文（instructions）65,536 字符、引用 500 个文件（单路径 512 字符）。**超限不是"格式错误"，是设计没分层**：正文顶到 64K 说明细节该下沉到 references；引用顶到 500 说明该合并/拆技能。
- **★引用随技能一起存**：references 是"路径 + 内容"的成对清单（可含二进制），不是外链；因此引用也要算进同步与版本锚——改一个引用文件等于改整个技能。
- **★与 60 字符索引描述的分工**：索引只显示很少一截（r1345C-1 的 60 字符），而 API 允许 1024——**上限是"存得下"，不是"该写"**；描述仍要一句话说完能力，余量留给触发词。
- **★判据**：技能正文 4 万字还在往正文塞示例 ⇒ 拆 references；技能有 300 个引用文件 ⇒ 该按主题拆成多个技能。**提升层**：可复用 Skill（结构预算）/ 工作流（拆分阈值）。触发词：65536、maxItems 500、path 512、layered budget、references as content。

## r1386C-1 · 判"是不是官方出品"靠四条归属证据的组合，单项都不算数（来源：n8n 官方文档 `docs.n8n.io/connect/create-nodes/build-your-node/reference/verification-guidelines.md`，6,794 B，2026-12-16 r1386C 独立重拉（与 B 轮同 md5 `3a9cc66b`，内容未变）；逐串命中 `Email domain: an email address connected to the node uses the service's domain` / `A personal address, such as a Gmail address, doesn't provide evidence of a connection to the service` / `npm scope: you publish your package under the service's official npm organization` / `Anyone can publish an unscoped package such as n8n-nodes-acme, so an unscoped name doesn't show who owns it` / `GitHub organization: the repository in your package's provenance statement belongs to the service's official GitHub organization, not a personal account` / `Listing by the service: the service lists your node on its own website or in its documentation` / `You don't need to match every point, but each one you match makes it easier to confirm`）

- **★归属判定是"证据组合"，不是"有没有徽章"**：四条证据——① 联系邮箱域名属于服务方自有域；② 包发布在服务方官方 npm scope（`@acme/...`）；③ 溯源声明里的 GitHub 仓库属于服务方官方组织；④ 服务方自己网站/文档里列出该包。**四条不必全中，中得越多越容易确认**；反过来，中得越少越该按第三方处理。
- **★三类"看起来像证据"的东西明确不算**：个人邮箱（`you@gmail.com`）不算与服务方有关联；不带 scope 的包名（`n8n-nodes-acme`）谁都能发，不证明归属；个人 GitHub 账号下的仓库不如官方组织下的仓库可信。
- **★落地到我们装第三方技能/插件**：先按这四条打分（域名 / 命名空间 / 组织归属 / 官方列表页），**分数低就不进长期技能库**（临时试用可以，但要标来源与未核实）；这条与 r1384 类"签名优先"互补——签名证明"包没被改过"，归属证明"这包是谁发的"。
- **★判据**：只凭 README 自称"official"就归档 ⇒ 判错；凭"下载量高"就信 ⇒ 判错（真实案例见 wb-context-compressor KB 供应链攻击条目）。**提升层**：工作流（入库前归属核验）/ 工具（来源可信度分级）。触发词：ownership evidence、official representative、npm scope、email domain、listing by the service。

## r1386C-2 · 发布粒度：一个包只整合一个第三方服务；迭代既有节点提 PR 而不是发新包；同一包可混风格但触发器只能编程式（来源：同上；逐串命中 `Each package should integrate one third-party service` / `Most packages that wrap multiple unrelated APIs or act as a proxy layer for several services don't qualify for verification` / `The node MUST not be an existing node, If your node is an iteration on an existing node create a pull request instead` / `You can include a trigger node for the same service alongside the main node. Build the trigger node in the programmatic style, because the declarative style doesn't support triggers. A package can mix styles` / `n8n isn't accepting Logic or Flow control nodes at the moment`）

- **★粒度是"一个服务一个包"，不是"一个供应商一个包"**：把多个不相关 API 包进一个包、或做成"多服务代理层"，直接不符合验收条件。→ 对我们的启示：**一个技能 = 一个能力域**；把"发邮件/传文件/查文档"塞进一个技能，等于把技能做成代理层，触发与授权都会糊掉。
- **★改既有能力＝改既有件，不是新开一个**：迭代已有节点应提 PR；新开同名近义技能只会让"该用哪个"变成掷硬币。判据：新技能与旧技能有 >60% 行为重叠 ⇒ 应先合并/替换，再谈新开。
- **★风格可以混，但触发器不能靠声明式**：声明式（routing 配置）不支持触发器，触发器必须编程式；同一包里"声明式动作 + 编程式触发器"是允许的。→ 对应我们：**流程性/事件性技能不要硬套模板式声明**，该写明确步骤就写步骤。
- **★判据**：技能里出现"顺便也能做 X"的第二域 ⇒ 拆；出现"v2 重写版"与旧版并存 ⇒ 先废旧。**提升层**：工作流（拆并判据）/ 可复用 Skill（能力域边界）。触发词：one service per package、proxy layer、iteration via PR、declarative no triggers。

## r1386C-3 · 发布门禁三件套：官方 lint 配置只读、发布走 CI 带溯源、上架前可被外部扫描（来源：同上 + `docs.n8n.io/connect/create-nodes/test-your-node/node-linter.md`，3,888 B，2026-12-16 r1386C 独立实拉；逐串命中 `Don't edit the configuration file` / `eslint.config.mjs contains the ESLint configuration provided by @n8n/node-cli. Don't edit this file` / `the linter runs automatically after installing dependencies and before publishing the package to npm` / `From May 1st 2026 you must publish ALL community nodes using a GitHub action and include a provenance statement` / `Make sure the linter passes (in other words, make sure running npx @n8n/scan-community-package n8n-nodes-PACKAGE passes)` / `Make sure your package license is MIT`）

- **★供应商给的 lint 配置是只读件**：`eslint.config.mjs` 由官方 CLI 提供，"不要改这个文件"。→ 通用做法：**校验规则由下发方拥有，被校验方只读**；允许"就地改规则再宣布通过"的门禁等于没有门禁（对应我们 `_tools/` 下的审计脚本：改脚本即改门禁，改动必须单独审）。
- **★lint 挂在发布前而不是评审时**：装完依赖后、发 npm 前自动跑；CI 里每次 PR 也跑。**门禁要卡在"产生产物的那一步"**，卡在"人工评审"就已经晚了。
- **★发布必须可溯源**：2026-05-01 起所有社区节点必须用 GitHub Action 发布并附 provenance statement（把构建来源绑到仓库与提交）。→ 我们发技能包同理：**发布渠道与源码仓库要能对上**，手工上传的包无法证明"这个二进制来自那个提交"。
- **★上架前三件事可外部复核**：`npx @n8n/scan-community-package` 能过、许可证是 MIT、npm 仓库 URL 与 GitHub 仓库一致且公开。**"可被第三方扫描"本身就是验收项**——只能内部跑的检查，说服不了别人。
- **★判据**：门禁脚本可以被提交者顺手改 ⇒ 门禁失效；发布产物与仓库无绑定 ⇒ 溯源断链。**提升层**：工作流（发布门禁）/ 工具（只读校验配置 + 溯源）。触发词：read-only lint config、pre-publish lint、provenance statement、scan-community-package、MIT license。

## r1399A-2 · 技能库入池只认"观察到真实失败"，被拒的概念要留档、能组合的不新开（来源：GitHub `mattpocock/skills`·`SCOPE.md` 2,348 B + `README.md`，2026-12-17 r1399A 经 GitHub MCP 实拉，SHA `2f09e43ee39df11557aea4f23e613b163ec5f628`；逐串命中 `It describes something that went wrong in a real session: what you ran, what the skill did, what you expected` / `A hypothetical improvement ("it would be better if...") does not clear this part` / `Size is irrelevant: a one-word fix and a rewrite face the same bar` / `Each file in .out-of-scope/ records one rejected concept and why. Read them before filing` / `If the behaviour composes from existing skills, it does not get a new one` / `misc/: frozen and unmaintained. Every issue is closed` / `An issue that can't be judged against the bar gets one round of questions and the needs-info label. With no reply from the reporter in 14 days, it is closed`）

- **★入池唯一门票是"观察到真实失败"**：要写清"你跑了什么、技能做了什么、你期待什么"；**假设式改进**（"如果能……会更好"）不算证据。→ 判据：给技能提改动前先复述一次现场，复述不出来就还只是想法。
- **★尺寸不设快车道**：一词修正与整段重写**同一门槛**——改得小不 therefore 免审。→ 判据：别用"改动很小"当免检理由。
- **★拒绝档案（out-of-scope）是资产不是垃圾桶**：每个被否概念单独一文件记"否了什么、为什么"，提新建议前**先读**，同一概念不再重复讨论。→ 判据：重复出现的建议＝拒绝档案没被读；把否决理由写进可检索位置。
- **★组合优先于新增**：**能由现有技能组合出来的行为，不再新开技能**——新增默认关闭。→ 判据：先问"三段现有技能能不能拼出来"，拼得出就不升新号；这也是本库"可组合模块"主张的上位规则。
- **★分区治理要有"冻结区"**：冻结分区**不维护、所有请求一律关闭**；治理动作只发生在活跃分区。→ 判据：长期没人用的技能不迁就维护，明确标冻结比"半死不活"省事。
- **★判定不了的请求有退出时限**：给**一轮**提问 + `needs-info` 标签，**14 天**无回即关。→ 判据：模糊请求不许无限挂在待办里。
- **判重**：`meta/knowledge-governance` 讲索引重建、行数预算、缺口审计；本条讲**入池与拒绝的判据**（门票、拒绝档案、组合优先、冻结、退出时限），重叠约 25%。
- **提升层**：工作流（技能库入池与否决流程）／可复用 Skill（"改技能前的四问"：现场是什么、现有组合够不够、有没被拒过、改动是不是配置项）。

## r1404B-3 · 能力包体积超限的降级顺序：先丢支持文件、指令绝不半套、单技能可显式判不可用（来源：同上页 `tools/skills.md`，55,039 B，同轮实拉；逐串命中 `A managed bundle is limited to 256 files, 1 MiB per file, and 8 MiB total` / `Worker resource delivery also has an 8 MiB aggregate limit` / `delivery omits supporting files and adds a notice to the delivered instructions` / `Complete instructions are retained when they fit; otherwise that skill receives an explicit unavailability notice, never partial instructions` / `The turn can continue with available tools` / `Gateway logs identify each reduced skill, its size, and its largest file` / `A new session selects up to 64 enabled library skills, with personal skills first and stable ID ordering within each group` / `16 unfinished uploads per Gateway profile and 32 across the Gateway`）

- **★配额是三层，不是一层**：单文件 1 MiB、单包 256 文件、总 8 MiB；worker 资源投递另有 **8 MiB 聚合上限**（多技能叠加也会撞）。
- **★超限的降级有固定顺序**：①先**省略支持文件**并在投递的指令里加通知；②**指令本身装不下**才把该技能判**显式不可用**（`never partial instructions`），回合仍可用现有工具继续——宁可说"这个技能现在用不了"，也不给半套流程。
- **★容量事件要可定位**：日志点名每个被削减的技能、其大小与最大单文件；否则用户只会看到"技能时灵时不灵"。
- **★选择面有可预期上界**：新会话最多选 64 个启用技能，**个人技能优先**、组内按稳定 ID 排序（顺序可预测、不随库变动乱跳）；超限时 UI 说明如何摘一个再挂一个。
- **★导入侧也有并发配额**：未完成 ZIP 上传每 profile 16、整 Gateway 32，开始后 1 小时过期；已完成的导入不占额；profile 合并/升级后超额允许把已有未过期传完，但不许再开新的。
- **判重**：`256 files, 1 MiB`、`64 enabled library skills`、`16 unfinished uploads`、`never partial instructions` 均 0 命中；与 `wb-artifact-verification` 的产物校验不同面（那条验产物，本条管**投递配额与降级顺序**）。
- **提升层**：可复用 Skill（能力包预算表）／工作流（超限时的降级决策）。触发词：256 files / 1 MiB / 8 MiB aggregate、omit supporting files、never partial instructions、64 skills cap、16/32 uploads。

## r1405A-1 · 模板里的脚本要"先隔离、再显式开启"：发布即搬进隔离目录、默认不装、点开后才复制且不执行（来源：docs.openclaw.ai `cli/templates.md`，41,710 B，2026-12-17 r1405A 实拉；逐串命中 `template-scripts/` / `Review script` / `Turn on script` / `Inspect and Add`）

- **★发布即搬离原位**：发布公开模板时，工作区与内置技能里的脚本被移到包内 `template-scripts/`，**其余路径就是它在新工作区该落的位置**（包内隔离目录 `template-scripts` 下的相对路径，收件方开启后才落到工作区同一相对位置）；且必须放在 `CLAW.md` 声明的目录与工作区文件之外，避免被当成普通文件静默带过去。
- **★默认不装**：Add 阶段**跳过全部可选脚本**；收件方在 Settings → Agents → Files → Optional scripts 里 **Review script** 读代码，再 **Turn on script**。
- **★开启只复制、不执行、不覆盖**：点击后只把文件复制过去，**不运行**，也不替换已存在的同名文件；旧客户端可以只装 agent、忽略脚本。
- **★私有草稿与本地项目保留原文件**：隔离搬迁只发生在"发布公开模板"这一路径，私有草稿/本地项目不动——判据是发布动作，不是打包动作。
- **判重**：`template-scripts`、`Turn on script`、`CLAW.md` 全库 0 命中，判为真独有；与 r1191A（安装防覆盖）互补：那条讲安装器不覆盖，本条讲**脚本从默认关闭到显式开启的三道闸**。
- **提升层**：工作流（可分享 agent 包的分发安全）／可复用 Skill（脚本隔离清单）。触发词：template-scripts、Review script、Turn on script、optional scripts、不执行只复制。

## r1409B-1 · 技能变更治理四要件：先存旧版 / 记录主体 / 恢复可逆 / 归档非删除

- **★落地前先存旧版，版本 id 与改动同一条记录**：自动改技能也允许"改完立刻生效"，但每次生效前必须把上一版整包存下来——判据是"能否用一行命令回到改之前"，而不是"有没有写 changelog"。
- **★变更流必须回答"谁改的"**：主体至少四类——`agent`（模型自学自改）、`review`（评审后合入）、`curator`（策展/清理）、`user`（人工）。四类混成一个"系统"就无法区分误改来自哪一层。归档与恢复按 `user` 记，避免自动主体给自己发授权。
- **★恢复本身也必须可撤销**：`restore` 执行前先把当前 live 版存一份，于是"恢复到旧版"也能再撤销——单向回滚不是恢复，是第二次改动。
- **★撤销命令要自带定位参数**：恢复必须能同时指定"哪个 agent + 哪个版本"，否则当前目录/同名技能选错对象就恢复到别处；指针过期（快照已回收）要**直接报错**，不许退化成"恢复最新版"糊过去。
- **★`archive` 是隐藏不是删除**：归档后从发现列表消失但可恢复，与真删分开两条路径；把"不想看见"和"销毁"混在一个动词里，事后没人敢用。
- **判据**：任何自称"恢复/回滚"的操作，若不能撤销自己、或没有主体与版本标识 ⇒ 不成立。**提升层**：工作流（技能库变更治理）／可复用 Skill（四要件清单）。触发词：Skill Workshop、changes feed、archive、restore、version id、undo、快照过期。

## r1452A-1 · 技能适用性审计：同一份 SKILL.md 放进"不适用工作区"里的通过率差，才区分得出"会用"与"盲从"

- **★单环境基准测不出"已验证适用"**：技能常常抬高通过率，但同一环境里既可能真判断出前提成立，也可能只是照着技能做完才碰巧对。做法是构造反事实**任务对**：指令与 SKILL.md **字节一致**，只换工作区——`E_app`（前提成立）与 `E_inapp`（前提不成立），35 对，其中 25 对未做任何编辑即用于评测。
- **★主假设没被证实也要照实写**："零泄漏探查优于执行脚手架"这一预注册主假设**未获支持**（Haiku **+12.0 pp**，p_Holm=0.0625；DeepSeek **−8.0 pp**，p=0.3335），1,200 回合并发受控复现结论一致；单看 `E_inapp` 的通过率下降**不显著** ⇒ 不能拿"技能在不适用场景也会掉分"当通用结论。
- **★消融结论先过 bug 审计再采信**：Haiku 的 +28.0 pp 技能×环境交互，在修掉序列化与预算上报两处 bug 后重估为 **+13.3 pp 且不显著**；Study 2 的协同效应在修复后不复现 ⇒ "技能有效"可能来自 harness 缺陷，不是技能本身。
- **判据**：技能准入至少跑一组同文对照（适用/不适用），报 `E_inapp` 差值而不是只报总通过率；引用任何消融增益时必须注明"是否经 bug 审计、是否预注册"，两项缺一只能写"未验证"。
- **提升层**：可复用 Skill（适用性审计对）/ 工作流（技能准入）。触发词：SkillSkepticBench、反事实任务对、E_app、E_inapp、适用性门控、消融 bug 审计。

## r1453B-1 · 技能文档按"片段"做因果归因：有害片段删掉 +20.3%，中性片段压掉 31.5% 文本不掉分（来源：arXiv 2612.15898《Agentic Skill Attribution via Causal Graph Discovery》，2026-12-09 提交，SACD 框架，2026-12-19 r1453B 实拉；逐串判重 `2612.15898` 0 · `SACD` 0 · `有害片段` 0 · `归因图` 0 · `因果归因` 15 处均为评测归因/误差归因，无"技能片段级因果"口径）
- **★问题定得准**：技能文档是**分块**进入上下文的，但"整篇技能有没有用"测不出**哪一块**在帮忙。要把技能拆成 chunk，建"任务情境 → 技能片段 → agent 行为 → 成败"的异质因果图，再做两类归因：**事后诊断**（哪块促成了好行为）与**事前预测**（这块会把行为推向哪）。
- **★两类可执行动作**：删**有害片段**（把 agent 引向坏行为）→ 成功率平均 **+20.3%**；删**中性片段** → 技能文本压缩 **31.5%**，性能几乎不掉。
- **★反直觉点**：技能里"看着有用但没促成正确行为"的段落是纯成本——它不仅占 token，还会稀释真正起作用的指令。所以"越全越好"是错的，**技能要定期做片段级体检**。
- **★方法可降级**：没有因果推断条件时，用最小可用版——同一任务跑两遍（带该片段/不带该片段），看行为是否改变；变不了行为的片段就是中性片段，删。
- **判据**：技能 >150 行的，季度做一次片段体检：先删"从不改变行为"的段落，再删"明显引导错误行为"的段落；每次删后跑 3–5 个代表任务对比通过率，掉分就回滚。
- **提升层**：工具（技能库维护）/ 可复用 Skill（片段体检流程）。触发词：技能归因、有害片段、中性片段、技能瘦身、因果归因、chunk 体检。

## r1479A-2 · 技能自我进化时，候选池变大不等于成绩变好：oracle 覆盖率涨、实际准确率跟不上，10 轮后差距从 8.7 拉到 23.8 点（来源：arXiv 2612.12902《When Solver Progress Outruns Selection in Self-Evolving Agents》，AppWorld / LiveCodeBench / SWE-bench Verified 三基准，2026-12-20 r1479A 实拉摘要；逐串判重 `2612.12902` 0 · `Verification Plateau` 0 · `oracle 覆盖率` 0 · `验证高原` 0）

- **★核心判据**：自我进化有两条独立的线——**解题者（solver）变强** 与 **选择器/验证器（verifier）变准**。只让前者进化，候选池里"好答案"越来越多，但**选不出来**，实际成绩反而被拖住，这就是 Verification Plateau（验证高原）。
- 量化：AppWorld 上 oracle 覆盖与实际准确率的差距，**10 轮内从 8.7 点扩大到 23.8 点**；同一批保存下来的候选池换不同验证器重放，可以量化"被固定验证器漏掉的真正确答案"有多少可回收。
- 修法（RVD）：把**提交后**才拿到的执行结果、测试、状态、工具证据，转成**池内排序监督**训练一个轻验证器；solver 冻结；**歧义证据不标**；每次验证器更新必须过一片**一次性门禁切片**（用完即弃，不能反复调同一个集）。同池对比：比成对提示选择器 AppWorld **+4.7 点**、LiveCodeBench **+4.1 点**，且 solver 越进化收益越大。
- **自检**：我这套"多出几版再挑一个"的流程里，挑的标准是什么？如果是"看着顺眼"，就是在验证高原上——把上一轮交付后才知道的结果（被退回的、被改过的、跑挂的）记下来，当下一轮的挑选依据，比继续多想几版更有效。
- 全节全文见 `references/r1479A-2_验证高原与自进化选择瓶颈.md`
- **提升层**：工作流（自进化取舍）/ 可复用 Skill（验证器迭代）

## r1481C-3 · 挡注入先做"引用检查"：能指出这条指令来自哪段不可信内容就拦，单这一招等于全套防御且少损失功能（来源：arXiv 2612.25451《ATTRACK: Attribution-based Taint Tracking with Provable Bounds for Agent Security》，AgentDojo 四套件 194 组任务、3 个开放权重模型；2026-12-20 r1481C 实拉 abs；双键判重 `2612.25451` 0 · `ATTRACK` 0）

- **★引用检查**：对每个拟执行的工具调用，检查其指令**能否归因到某段不可信来源**（网页/邮件/文件里的文字）；归得上就拦。**单这一招停掉的攻击与全套方法一样多，而且保留更多功能**。
- **★补充影响测试**：把不可信内容**删掉后重算同一个调用**（看 log-prob 掉多少），掉超阈值就拦——这是给"引用检查被骗"兜底，可给出可证明的概率上界。
- **★成绩**：基准攻击对 ATTRACK **从未成功**；自适应攻击只在 Mistral 破 3/194，Qwen、Gemma **0**；对照的 CausalArmor 被破 **23**、AttriGuard 被破 **19**（ATTRACK 2）。
- **★代价**：对"会改变外部世界"的工具用更严阈值，要多付 **6–26** 个功能点；但攻击调用在一次未成（0/193）。无攻击时保留 **75–89%** 原始功能（CaMeL/taint 隔离只有 43–52%）。
- **★判据**：① 任何来自外部文本的指令，先问"它出自哪一段"，答不出即拦；② 高风险写操作（发信/删除/付款）追加"删除不可信内容重算"的影响测试；③ 别用粗粒度隔离换安全（功能掉一半），引用检查＋阈值更划算；④ 引用检查被骗是已知边界，阈值要按工具风险分级。
- **提升层**：工具（工具调用护栏）／可复用 Skill（注入防御检查表）。

## r1482A-3 · 能力留存靠"可执行契约 + 资格权威分离 + 逐次交接门控"，不靠目录全不全（来源：arXiv 2612.29296《Executable contracts and version selection govern capability retention in artificial intelligence agents》TENET/OmniForge，2026-12-17 提交，2026-12-20 r1482A 实拉 abs 全文；另参 GitHub `ARPAHLS/skillware`·`README.md`（Skill = Contract / Effect / Directive / Assurance / Interface 五件，2026-12-20 raw 实拉 23,546B）；双键判重 `2612.29296` 0 · `TENET` 0 · `资格权威` 0 · `rollback gating` 0 · `six-tuple` 0 · `Assurance` 3 处均为泛述）
- **★"版本都在"不等于"能力还在"**：1,753 个冻结程序、1,358,528 次机械臂重放里，**只靠目录过滤（catalogue filtering）**，跨五代的 1,824 个目标里只有 **1 个**始终不间断——端点各自通过 246 次也挡不住中段丢失。判据：技能库/程序库的"可检索"不是留存证明，留存要逐次交接验证。
- **★两道正交的账**：计算身份（这段代码到底是什么）与资格权威（谁批准它能上线）必须用**两把独立的 hash** 分开记，不能混成一个版本号；把两者正交化之后，**逐次交接的连续性门控把中段丢失从 419 降到 7**（3,770 个端点通过任务）；反过来，把操作提示"正交化"会**反转派发收益**——身份正交与提示正交是两回事，别顺手推广。
- **★技能包的最小五件**：**Contract**（不变量与类型化 I/O）、**Effect**（可执行实现，不是让模型现编）、**Directive**（给宿主的指令）、**Assurance**（离线测试证明 Effect 守 Contract，**过了才允许入册**）、**Interface**（工具 schema）。缺 Assurance 的技能只能算提示词模板，不能算能力。
- **★判据**：① 每个可复用能力记两条线——内容指纹 + 批准记录，回滚按批准记录走；② 上线前必须有离线测试证明"实现守契约"，测试不过不得入册；③ 迭代时只换 Effect/Interface，Contract 变更要走重新批准；④ 目录/索引只做发现，不做留存证明。
- **提升层**：工具（双 hash 记账与门控）／工作流（交接连续性验证）／可复用 Skill（五件套模板）。触发词：capability retention、executable contract、qualification authority、rollback gating、Assurance、五件套。

## r1483B-2 · 改 harness 能过回归测试却改坏分布外决策：用"分歧采样"定向取标签，并把共识留作回退（来源：arXiv 2612.06385《HARNESS-SHIFT: Evidence-Guided Self-Modification of Agent Harnesses Under Workflow Shift》，2026-12 提交；2026-12-20 r1483B 实拉 abs；双键判重 `HARNESS-SHIFT` 0 · `分歧采样` 0）
- **★失效形态**：可允许的改动过了同一套回归测试，却在分布漂移下给出不同决策——旧回归集只覆盖旧分布，测不出分歧。
- **★做法**：先采样"不同可允许改动会给出不同答案"的输入去取标签，再把"共识 / 原策略"存为回退。24 个模拟集里 19 个目标唯一可辨；符号决策树用 54 个标签全部恢复，本地小模型 59 个标签恢复 13 个。
- **★收益**：6 个定向标签修好 10 个假阴性（下一个活动判为 Request Payment），同时 9,576 条国内预测**全部保持不变**；主动选择比被动采样在两个工单任务上高 3.99 / 0.33 个百分点。
- **判据**：技能或规则改版必须同时报"分歧样本数 + 未变预测数"，只报通过率=没测。**提升层**：工作流／可复用 Skill。

## r1504A-3 · 技能库对外只给 manifest，按 id 懒读单文件：预载全部指令等于把上下文一次烧光（来源：同批量 `docs/users/discovery-manifest.md`（2,779 B，2026-12-21 r1504A 实拉）；逐串命中 `Stable integrations must not load every skill instruction file up front` / `Resolve only the requested @skill-id values from the conversation` / `read that one SKILL.md lazily` / `Enforce a per-turn maximum so user prompts stay below context limits` / `Validate each resolved path stays under your configured SKILLS_ROOT` / `an exact compatibility mirror` / `the main prevention for context truncation and trajectory conversion errors`）

- **★反模式先点名**：为"稳妥"一次把所有技能说明装进上下文，等于用静态占位吃掉动态预算；原文把这条列为自定义宿主里上下文截断与轨迹转换错误的主因。
- **★四步链路**：① 读 manifest（id / path / category / name / description / risk / source / date_added）；② 只解析本轮会话里真正出现的 id；③ 每个 id 懒读它自己那一份 SKILL.md；④ 设每轮解析上限，让提示不越上下文线。
- **★路径必须锁根**：解析出来的路径要校验仍落在配置的技能根内，否则 `../` 一类相对路径能把根外的文件读进来。
- **★镜像必须逐字节同物**：manifest 与兼容镜像文件内容必须完全一致（原文 `exact compatibility mirror`）；两份漂移会让不同宿主看到两个目录，同一个 id 指到两处。
- **判据**：技能数涨到几百后仍能一问一答不炸窗 ⇒ 走的是懒读；出现"我先通读一遍所有技能"这类动作 ⇒ 已经反模式。
- **判重**：库内 `懒加载` 两处分别是 harness 能力分层（`paths:` 前缀懒加载）与 MCP provider 启动期初始化，均非技能目录；`manifest` 24 处讲包/索引但无"逐 id 懒读 + 根校验 + 每轮上限"三件套，重叠 <35%。
- **提升层**：工具（manifest 契约与路径校验）/ 工作流（按需装载替代预载）/ 可复用 Skill（技能库宿主接入单）。触发词：skills_index.json、lazy load、per-turn maximum、SKILLS_ROOT、compatibility mirror。

## r1518B-1 · 技能包的容量硬线与内容类型边界（可当自检表） · 来源：n8n《Skills》同页（41,598 B，2026-12-22 r1518B 实拉）

- **★可量化的六条硬线**：`name` ≤128 字符且**同作用域内唯一**；`description` ≤1,024 字符；正文（frontmatter 之后）≤65,536 字符；引用文件 ≤500 个、单文本文件 ≤1,048,576 字符、**全部 references 合计 ≤2,097,152 字符**；二进制**按 Base64 长度计入总额**（`A binary file counts with its Base64 length`）。→ 最容易踩的是最后一条：以为放一张 1MB 的图安全，实际按 Base64 记 1.33MB，几张就把总预算吃掉。
- **★同名即路由歧义**：名称在作用域内唯一是硬约束，因为 agent 是靠 name+description 选技能的。→ 建新技能前先查**同域同名**，撞名要改名合并，不许覆盖式新增；否则两个近似技能互相抢活，表现成"时好时坏"。
- **★内容类型边界：声明式与可执行分开治理**：该平台明确 `n8n never runs scripts`，早期版本直接拒收含脚本/模板/非 Markdown 引用文件的技能包。→ 收外部技能先查有没有可执行文件；**要跑代码的技能不能与纯声明式技能混在同一信任级**，脚本要么单独隔离执行，要么不进技能包。
- **落库自检顺序**（按此顺序查，先查廉价项）：同名 → description 长度 → 正文长度 → references 数量与总量（含二进制换算）。前四项任一不过就不该进库，不要等门禁脚本报。

## r1519B-3 · 导入成功 ≠ 已上线：发布结果五态，blocked 与 unchanged 是两回事

- **来源**：n8n《How import works》`https://docs.n8n.io/build/manage-workflows/n8n-packages/how-import-works.md`（29,741 B，2026-12-22 r1519B 实拉；逐串命中 `publishing.state` / `published` / `unpublished` / `unchanged` / `blocked` / `failed` / `blockedReason is stub-credential, incomplete-credential, or missing-node-type` / `A workflow blocked for a credential and a missing node type reports missing-node-type, because that one means it physically can't run` / `A publishing failure never fails the import` / `"never published" refers to the version you just imported, not to the workflow`）
- **★发布结果要按五态读，不能按"成功/失败"二分**：`published`（已生效）、`unpublished`（按策略就不该上线）、`unchanged`（没尝试或跳过，**既有在线版本继续跑**）、`blocked`（被拒，附 blockedReason）、`failed`（尝试了但失败，附 error）。
- **★blocked 只有三种原因，且多因并存时报最硬的那个**：缺桩凭据 / 凭据不完整 / 缺节点类型——同时缺凭据和节点类型时报 `missing-node-type`，因为那一项意味着物理上跑不起来。
- **★blocked 与 unchanged 的差别是"线上现在有没有东西"**：从没上线过 ⇒ `blocked`（什么都没跑）；已经有旧版本在服务、新版发不出去 ⇒ `unchanged` + `skippedPublishReason`，旧版继续接流量。→ 这两种混为一谈就会误判"线上挂了"。
- **★"从未发布"指的是版本，不是工作流**：看状态时必须先问"问的是哪个版本"，否则会得出"这个工作流不存在"的错误结论。
- **★发布失败不连坐导入**：包已经写进去了，响应只说明"没上线"；两者分开计。同理 webhook 路径冲突时先发的那条成功、第二条 `failed`，导入本身仍算成功。
- **判据**：交差前逐条看 `publishing.state`；`blocked` 去补前置件（凭据/节点类型），`failed` 去查冲突与运行错——两条路径不同，别一起归为"发布失败"。
- **提升层**：可复用 Skill（发布验收判据表）／工作流（导入与发布分开验收）。触发词：publishing.state、blocked、unchanged、skippedPublishReason、never published。

## r1530C-1 · 技能包的四文件契约：SKILL.md 只放流程、REFERENCES 只放链接、长文进 ARTICLE、证据另立 demo · 来源：GitHub MengTo/Skills README，r1530 实拉

- **★一个技能拆成四份，各有唯一职责**：`SKILL.md`（agent 真正加载并执行的那份）+ `REFERENCES.md`（**只放链接**）+ `ARTICLE.md`（长文解释，不进主流程）+ `demo/`（可运行的证据，`index.html` 与 `PROMPT.md`）。判据：**主文件越长，被"完整读完"的概率越低**——把原理、链接、示例都塞进 SKILL.md，等于把执行步骤稀释掉。
- **★工作流类技能可以带"假输入/期望输出"两份样板**：`demo/input.md` 与 `demo/expected-output.md` 只在**显著提升证明力**时才加——它们的作用是把"这个技能跑起来长什么样"变成可对照的契约。判据：**说不清输出的技能，验收就只能靠感觉**。
- **★写"流程"不写"百科"**：步骤、模式、护栏优先；触发条件写成 `Use when ...` 这种显式句式，别用含糊描述；**默认值要给**（时长、间距、层级、命令、验收检查）。判据：**没有默认值的技能每次都要重新决策**，等于没封装。
- **提交前跑五项契约自检**：触发是否明确 / 流程是否具体 / 有没有可复用片段或命令 / 有没有坑与验收 / **不含秘密与私有客户信息**。判据：**五问答不齐就别发**，尤其是最后一条——技能库是最容易被复制传播的载体。
- **提升层**：可复用 Skill（包结构与自检清单）。触发词：SKILL.md lean、REFERENCES links only、ARTICLE long-form、demo/PROMPT.md、fictional input/expected-output、procedural not encyclopedic、explicit triggers、defaults with acceptance checks。

## r1539C-1 · 技能"存盘"≠"已生效"：会话钉住旧版本，新会话才拿最新（来源：docs.openclaw.ai `tools/skills.md` `.md` 端点 24,539 B，2026-12-22 r1539C 实拉；逐串命中 `Saving publishes a new revision` / `If someone else saved first, your edit fails with a conflict` / `You can roll back to a kept revision` / `New sessions use the latest revisions. An existing session keeps the revisions it has until you attach or refresh the skill` / `A new session selects up to 64 enabled library skills, personal skills first` / `Do not edit library files on disk` / `start a new one with \`/new\` or run \`openclaw gateway restart\`` / `One message can reference up to eight skills` / `Uppercase variables such as \$HOME and \$PATH stay ordinary text` / `Turning off a skill for one chat also turns off its \$ reference there` / `appear in the picker but not in the model's prompt`）

- **★改了技能文件但行为没变，先怀疑"会话钉版"而不是内容写错**：**保存只发布新 revision**；**已有会话继续用它启动时钉住的那些 revision，直到你 attach / refresh 该技能**；新会话才用最新版。判据：**在旧会话里验证改动 = 验不到**——要么 `/new`，要么重启网关。
- **保存是带乐观锁的追加**：**别人先存了，你这次保存直接冲突失败**（不静默合并）；**可以回滚到某个保留的 revision**。判据：**多人/多会话改同一技能时，先拉最新再改**，别指望"后写覆盖"。
- **库文件不许直接改盘**：只能走控制台 UI、技能库 CLI 或让 agent 改。判据：**盘上改完不产生 revision，审计与回滚都断链**。
- **一次"技能清单"是有上限的**：新会话最多选 **64 个已启用库技能，个人库优先**，同组内按稳定 ID 排序。判据：**技能数量膨胀时，先做合并与下线，而不是指望全量装载**。
- **`$` 引用是硬上限 + 有转义**：**单条消息最多引用 8 个技能**，超了或引用了该 agent 不可用的技能 → **直接报错**（不是降级忽略）；`$HOME`/`$PATH` 这类大写变量保持字面；要让别的词不被解析就写 `\$name`。**某个会话里把技能关掉，`$` 引用在该会话同样失效**。
- **两种"看得见/看不见"要分清**：`disable-model-invocation: true` 的技能**出现在选择器里，但不进模型提示**（人可点、模型不知道）；`user-invocable` 默认 true，关掉后就不是斜杠命令。
- **判据**：技能"上线了但没生效"按四步查——会话是否旧 / 是否被按会话关掉 / 是否超出 64 与 8 的上限 / 是否 disable-model-invocation。**提升层**：工作流（技能发布与生效面）+ 可复用 Skill（发布自检）。

## r1556B-2 · 技能改名/废弃要留"注册表侧的重定向"，否则装过的人永远停在旧名（来源：skills.sh/docs/customize 67,676 B + /docs/cli 39,687 B，2026-12-23 r1556B 实拉；逐串命中 `add a skills.sh.json file to control how its repository page appears` / `no approval or allowlist required` / `Group related skills into sections like React, Vercel, Design, Security, or Data with groupings` / `Retire or hide deprecated skill slugs from leaderboards, search, repo pages, and downloads with hidden` / `Redirect renamed skills within the same repository and merge their install counts with redirects` / `Grouping, hiding, and redirect settings only affect how skills appear on skills.sh. They do not change the contents of any SKILL.md file` / `Commit the file at the root of your GitHub repository on its default branch`）
- **★技能生命周期要分"内容"与"索引"两本账**：`skills.sh.json`（提交到默认分支根目录）只管**索引侧**——`groupings` 分组、`hidden` 退役/隐藏、`redirects` 把改名后的技能重定向**并合并安装计数**；官方明说**这些设置只影响展示，不改任何 `SKILL.md` 内容**。→ 判据：**改名时"改文件"和"留旧名指向新名"是两件事**；只改文件不写 redirect，装机量断档、老用户找不到；只写 redirect 不改文件，内容还是旧的。
- **★`hidden` 的作用面是"四个入口一起消失"**：榜单、搜索、仓库页、下载。→ 判据：**退役技能要一次掐断四条路**，只从 README 删一行、或只从目录移走，都还留着下载入口。
- **★重定向的作用域是"同一仓库内"**：跨仓库的搬迁没有 redirect 语义，只能靠旧仓库留一行指向。→ 判据：**技能换仓 = 迁移事件，必须在旧仓写显式指路**；同仓改名才用 redirects。
- **提升层**：工作流（改名/退役/合并三件套 + 计数继承）／可复用 Skill（"内容版本"与"索引版本"分开记）。
- **判重**：全库 `redirects` 16 处均为 URL 重定向语境、`skills.sh.json` 仅 3 处讲"清单由管线再生、禁手改"（NVIDIA/skills 的 metadata 再生）；本条讲**该文件里三个字段各自的语义与四种消失/合并效果**，重叠约 30%。
## r1560A-1 · 自动学习评审的记账：10 次模型调用 + 空闲 30 秒才到期，四类会话永不计入，评审只拿到一个改技能的工具（来源：docs.openclaw.ai `tools/self-learning`（239,796 B 原始页 / 4,940 字符正文，2026-12-23 r1560A 实拉）＋`tools/skill-workshop`（273,489 B / 12,493 字符）；逐串命中 `A review is due after a session makes 10 model calls since its last review` / `It starts once the Gateway has been idle for 30 seconds` / `Replies never wait for a review` / `Restarting the Gateway starts the count over` / `turns that ended in a provider or prompt error` / `cron, heartbeat, hook, subagent, memory, and Incognito sessions` / `turns where tool policy hides skill_workshop` / `It can only use the skill_workshop tool, so it cannot run commands, write files, or send messages` / `A review makes at most one change, and most reviews change nothing` / `It is told to leave out one-off details, personal facts, secrets, and knowledge about one codebase` / `It prefers to update a skill that already covers the task` / `background reviews pause for 15 minutes, and up to one hour if it repeats` / `Each request includes the conversation, which the provider usually bills at cached-input prices`）
- **★"学到东西"要给一个可数的到期条件，而不是"感觉差不多了"**：会话自上次评审起累计 **10 次模型调用**才算到期，且必须**空闲 30 秒**才启动；**回复不等评审**，网关重启后计数归零。→ 判据：**没有计数的"自动学习"要么永不出手、要么在回复路径上抢时间**——把触发放在回复之后、计在调用数上，才是可预期的节奏。
- **★哪些轮次不算，是设计而不是遗漏**：出错轮（provider/prompt 报错）、**cron/heartbeat/hook/subagent/memory/Incognito 五类会话**、被工具策略藏掉写入工具的轮次、不报模型名的新 runtime——一律不计数。→ 判据：**定时任务与子代理跑得再多也不该触发"经验固化"**（它们没有人类纠正信号，固化进去就是噪声）；这与本库"定时轮只做学习、判断归人"的口径同向。
- **★评审者的工具面被压到只剩一个写技能的工具**：评审只能用 `skill_workshop`，**不能跑命令、不能写文件、不能发消息**，且不出现在对话记录里；**最多只改一处**，而且多数评审什么都不改。→ 判据：**学习环节的爆炸半径由它的工具面决定**，不是由提示词里"请注意安全"决定；把写入面收成一个工具，比在提示里加十条禁令有效。
- **★该省的话要明确列**：一次性细节、个人事实、秘密、单个代码库的知识一律不写进技能（个人事实进 memory、代码库知识进该仓库文档）；优先**更新覆盖同一任务的既有技能**而不是新建。→ 判据：**新建一个技能是最贵的动作**，能改就改，否则库会碎成一堆半覆盖的碎片。
- **★成本与限流要写成预算**：一次评审 = 一次额外模型运行、可能多次请求，**按缓存输入价计费**；命中限流后**暂停 15 分钟，重复则最长 1 小时**。→ 判据：**自动学习是要付钱的**，限流退避不写死在流程里，就会被反复重试打成雪崩。
- **提升层**：工作流（自动学习的到期/排除/退避三件套）／可复用 Skill（"评审者只拿一个写入工具"的权限裁法）。触发词：10 model calls、idle 30 seconds、replies never wait、cron 不计入、single-tool reviewer、at most one change、rate-limit pause 15 minutes。
- **判重**：全库 `后台评审` 0 处正文（`评审` 151 处均为代码/文档评审，非"学习评审"）、`skill_workshop` 仅 1 处讲写入拒绝的四类修法；本条讲**触发记账、排除面、工具面裁法与退避**，重叠约 15%。

## r1560A-2 · 未用技能归档只信"观测到的天数"：观察起点会被换 harness 重置，读的判定极严，读不到的地方干脆不清理（来源：同上 `tools/skill-workshop`，2026-12-23 r1560A 实拉；逐串命中 `archives a learned skill that was not read, viewed, or changed for 30 days` / `A recorded read is a read or skills_read call, or a successful shell command that prints the file, such as cat, head, tail or sed -n` / `A skill you select for a Codex turn also counts as a use; reading it later in the same turn does not count again` / `Commands with variables, pipes, wildcards or several statements are not counted` / `Cleanup only trusts days it observed` / `Each agent has a start of continuous observation` / `Any other turn, such as one on another harness or in a sandbox, restarts it` / `Nothing is archived until 30 days after that start` / `It is off for sandboxed agents and other harnesses, whose skill reads OpenClaw does not fully observe` / `PowerShell Get-Content, gc, type or cat with one plain path`）
- **★"30 天没用"不是墙上的 30 天，是"它看着的 30 天"**：清理只信**观测到的天数**；每个 agent 有一个**连续观测起点**（第一次由自家或 Codex harness 跑、非沙箱、开了用量追踪的轮次），换 harness 或进沙箱的轮次会**把起点重置**，起点之后满 30 天才可能归档。→ 判据：**"没人用"这个结论只能在你有连续观测能力的时间窗里成立**；离线、沙箱、换宿主的时段不能算"没用过"。
- **★读的认定比想象严**：算——`read`/`skills_read` 调用，或**成功**执行且打印该文件的 `cat`/`head`/`tail`/`sed -n`；在 Codex 轮里**被选中**就算用过（同轮再读不重复计）。不算——**带变量、管道、通配符或有多个语句的命令**。Windows 上只认 `Get-Content`/`gc`/`type`/`cat` 带**一个普通路径**的写法。→ 判据：**"我用脚本批量 grep 过一遍"不等于"用过"**，这类读取在统计上等于零。
- **★读不到就不清理**：沙箱 agent 与其它 harness 的读取无法完整观测，**对这些环境直接关闭清理**。→ 判据：**观测能力缺失时，正确动作是"不动"，不是"按缺省值判定为没用"**——照缺省值清会把还在用的技能归档掉。
- **★后果是可逆的**：归档只是隐藏，随时可恢复；这与"删除"是两档事（库内 r1261C-1 已确认"归档而非删除"）。→ 判据：**清理动作要选可逆档位**，能归档就不删除。
- **提升层**：工作流（生命周期清理的观测门槛与读判定）／可复用 Skill（"没数据 ≠ 没使用"的判定模板）。触发词：30 days unread、continuous observation、restart the window、pipes 不计、sandbox 关闭清理、archive 而非删除。
- **判重**：库内 `30 天无活动是归档` 仅 1 处一句话结论、无观测窗口/读判定细节；`observed` 100 处均为"观察/观测到"的泛述。本条给**观测起点、重置条件、读计数规则、不可观测即停手**四件，重叠约 20%。

## r1560A-3 · 技能瘦身要有第二遍"规则未丢失"校验：校验不过就保持原样，宁可臃肿也不悄悄丢规则（来源：同上 `tools/skill-workshop`，2026-12-23 r1560A 实拉；逐串命中 `shortens one oversized learned skill per agent each day` / `It considers skills whose SKILL.md is over 12 KB and has not changed for a day` / `moves sections that only some runs need into files under references/` / `adds an index to SKILL.md, and tightens the rest` / `A second model call checks that no rule was lost or changed` / `If the result does not pass, the skill stays as it was` / `A diet makes two to four model calls and sends the skill's text to that provider` / `Restoring saves the current copy first, so you can undo an undo` / `OpenClaw skips node_modules directories when restoring a skill`）
- **★阈值与节奏是硬的**：只有 **SKILL.md 超过 12 KB** 且**一天内没改过**的技能才会被挑中，每个 agent **一天只瘦一个**。→ 判据：**"每天一点、只动超标的"**比"一次性大重构"安全，也给回滚留了观察期。
- **★瘦身是三段动作，不是一个"压缩"**：①把**只有部分运行才需要**的段落挪进 `references/`；②在 SKILL.md 里**补一个索引**（挪走了什么、去哪找）；③再把剩下的收紧。→ 判据：**只拆不建索引 = 规则失联**，模型不知道该去 references 取什么。
- **★关键在第二遍校验：拿另一遍模型调用逐条核"有没有规则丢失或被改写"，不通过就保持原样**。→ 判据：**压缩的正确性由独立一遍来判，不由压缩者自证**；这与库内"改完要复核、复核要能证伪"的口径一致，但这里给出了**失败时的默认动作 = 什么都不改**。
- **★成本与回滚要明码**：一次瘦身 **2–4 次模型调用**，且**技能全文会发给该 provider**（私有内容进瘦身管线前要掂量）；恢复时**先把当前版本存一份**（所以"撤销的撤销"成立），并**跳过 `node_modules`**（依赖要按 package.json 重装）。→ 判据：**先备份再恢复**，否则第二次撤销无处可退。
- **提升层**：工作流（超限技能的三段瘦身 + 独立校验 + 失败不动）／可复用 Skill（"压缩必须由第二遍判正确性"的写法）。触发词：12 KB、一天一个、references 索引、second model call、no rule lost、stays as it was、undo an undo。
- **判重**：库内 r1261C-1 只讲"自动瘦身的产物是 references + 可 restore"，无阈值、无索引要求、**无第二遍校验**；本条补这三件，重叠约 45%、独有增量 >50%。

## r1560C-3 · 安装来源与锁定状态是两个文件，不看目录名猜（来源：同上 skill-format 页面，2026-12-23 r1560C 实拉；逐串命中 `Local install metadata (written by the CLI): <skill>/.clawhub/origin.json (legacy .clawdhub)` / `Workdir install state (written by the CLI): <workdir>/.clawhub/lock.json (legacy .clawdhub)`）

- **★来源记在技能目录内、锁定记在工作目录**：`<skill>/.clawhub/origin.json` 记这个技能从哪来（发布者/版本等本地安装元数据）；`<workdir>/.clawhub/lock.json` 记这个工作目录里装了什么。两者分处不同层级，**别在一个地方找两件事**。
- **★旧名 `.clawdhub` 仍在用**：排查老安装要同时认新旧两个目录名，否则会得出"没有元数据"的错误结论。
- **★判据**：回答"这个技能是谁的、哪个版本、是否被改过"，读这两个文件；**不要用目录名、README 或修改时间推断来源**。
- **判重**：`origin.json` 全库 3 处、`lock.json` 11 处，均未把"来源文件 vs 锁定文件"的分层与 legacy 名兼容写清，重叠 <20%。**提升层**：工具（溯源读点）/ 工作流（排障顺序）。触发词：origin.json、lock.json、.clawdhub legacy、install metadata、workdir install state。

## r1562A-3 · 清单校验分三档：结构、目录、语义，别拿第一档当合格证（来源：GitHub `sickn33/agentic-awesome-skills`·`docs/users/aas-core.md`（SHA `63d0205fa12ca87a58d775069141237b83c0fc82`，33 KB，2026-12-23 r1562A 经 GitHub MCP 实拉全文）；逐串命中 `A made-up ID can pass this check` / `validationScope: "structure"` / `catalogChecked: false` / `aas stack validate --catalog` / `catalogChecked: true` / `Structural and identity validity does not certify semantic fit, compatibility, setup correctness, operational safety, or safety to apply` / `writes only the requested plan artifact and does not materialize skills` / `The immutable plan binds the manifest, runtime, catalog, target identity, current managed state, and exact logical operations` / `stack apply and stack recover remain experimental and require explicit opt-in`）

- **★三档作用域要说清，第一档几乎不设防**：①结构档只看字段、ID 语法、重复——**编造的 ID 也能过**（`A made-up ID can pass this check`，返回 `validationScope: "structure"`、`catalogChecked: false`）；②目录档再核对钉版目录的包名/版本/摘要与**每个 ID 是否真实存在**（`--catalog`，返回 `catalogChecked: true`）；③语义档（适配性、兼容性、安装正确性、可安全应用）**任何工具都不给**。→ 判据：**凡是导入或手改过的技能清单，必须跑目录档**；只跑结构档等于没查。
- **★"结构+身份都有效"不等于"能用"**：原文直接划界——不认证语义适配、兼容、安装正确性、操作安全、是否可应用。→ 判据：把校验结果对外表述成"格式合法、ID 存在"，不要写成"验证通过可安装"。
- **★计划是只读产物，不是执行**：`plan` 只写计划文件，**不落技能、不改目标状态**；计划把清单、运行时、目录、目标身份、当前托管状态和具体操作绑在一起，且**不可变**。→ 判据：让用户看的就是这份不可变计划；任何"顺手装一下"都越过了它。
- **★应用与回滚是实验性开关**：`apply`/`recover` 明确标注 experimental、需显式 opt-in，不在安全承诺内。→ 判据：默认交付停在"计划已审"这一步。
- **判重**：`A made-up ID can pass` 0 · `catalogChecked` 0 · `validationScope` 0 · `immutable plan` 0；与 §r1467B-1（栈清单：只读校验+安装前预演+发现清单分离）同一工具的**上一版**结论，本条增量是**三档作用域的差别与"结构档形同虚设"**、计划的不可变绑定、apply 的实验性边界，重叠约 45% 但独有增量 >40%，故合并保留增量。**提升层**：工作流（导入清单的强制校验档位）／可复用 Skill（"三档校验"清单）。触发词：validationScope、catalogChecked、made-up ID passes、immutable plan、apply opt-in。

## r1563B-1 · 弃用治理四态：旧的先"警告并点名替代物"，到点在下个稳定版移除，不等大版本（来源：docs.openclaw.ai `plugins/sdk-migration/compatibility-policy`（31,269 字符）+ `removal-timeline`（2,922 字符），2026-12-23 r1563B 一手实拉；逐串命中 `the old form normally keeps working, warns, and names its replacement` / `Final compatibility day` / `removed ... without an SDK major version` / `Warnings fire on use, not on import` / `Migrations do not change schemas, stored data, or retention` / `A prepared value or snapshot never grants current session, channel, or caller authority` / `They stay until a published-plugin sweep is clean`）
- **★弃用要有四种状态，不能只有"旧的/新的"**：`具体日期`（写明最后兼容日 + 在下个稳定版移除）／`Later`（已弃用，但移除窗口与维护者批准都要另行公告，**不预设日期**）／`Active`（支持中，要断必须单独批准并公告兼容窗口）／`已退役`（表格：退役面 + 日期 + 替代物）。→ 判据：任何"这条别用了"的说法，落到四态之一并给出替代物，否则只是意见。
- **★警告在"使用时"触发，不在加载时**：`Warnings fire on use, not on import`，且**每个插件每个 API 族每进程只报一次**，带固定错误码。→ 判据：一次性噪音会被忽略，重复噪音会被屏蔽；按"每次使用一次/每进程一次"设计告警器。
- **★移除不靠大版本号**：到最后一个兼容日之后，直接在下个稳定版删掉，**不发 major**；迁移**不改 schema、不改存量数据、不改保留期**。→ 判据：把"兼容"当时间函数而不是版本函数；迁移脚本别顺手改数据结构。
- **★退役前先扫干净"在用方"**：媒体旧投影那批**"until a published-plugin sweep is clean"**才停——先确认没人用，再删；另给一条命令（`plugins:boundary-report`）列出所有到期日与阻塞方。→ 判据：删除前先产出"谁还在用"的清单，而不是按计划表直接砍。
- **★批准的直接断裂必须带三样东西**：错误码（`SESSION_CONTROLLER_ADMISSION_REQUIRED` / `PLUGIN_CAPABILITY_REMOVED`）+ 一句迁移指引 + 替代写法；同时明确 `A prepared value or snapshot never grants current session, channel, or caller authority`（旧快照不继承新权限）。→ 判据：没有错误码的硬断裂会让使用者只能靠猜。
- **判重**：`final compatibility day` 0 · `deprecation warning` 0 · `compatibility window` 3（仅描述政策存在）· 库内 §r1560A-2 管"未用技能归档靠观测天数"，本条管**在用品怎么退**，重叠约 25%。**提升层**：可复用 Skill（技能弃用记录表四态 + 告警器规格）／工作流（退役前"在用方扫描"）。触发词：deprecation policy、final compatibility day、removal timeline、names its replacement、boundary report、retired surfaces。
## r1572C-4 · 升级要照顾"正在跑的活"，来源审查要带出扫描结论与可重试回滚（来源：docs.openclaw.ai `releases/2026.8.1/plugins-and-integrations`，7,148 词，2026-12-24 r1572C 一手实拉；逐串命中 `Plugin updates also keep work already in flight on the version it started with, then move later work to the replacement only after it loads successfully` / `Managed installs pause for source review where needed, roll failed changes back to a retryable state, and repair stale or incomplete records without throwing away healthy configuration` / `its ClawHub Security Audit shows the exact release, a Safe, Review, or Blocked result` / `a Review result gives you that context and continues through the ordinary confirmation instead of a second risk gate, while a Blocked release still cannot be installed` / `external skills.sh results keep their pinned source identity and are clearly marked as outside ClawHub scanning`）
- **★升级的切换点是"加载成功"，不是"下载完成"**：**已在飞的任务留在它启动时的版本**继续跑完，**只有加载成功之后**新任务才切到新版本。判据：**热升级的边界是"在飞任务不换引擎"**，不是"先停服务再换"。
- **★安装前审查要带三样，缺一就是盲装**：**确切版本** + **扫描结论（Safe / Review / Blocked）** + **来源**。`Review` 只提供上下文、**仍然走普通确认、不设第二道风险闸**（避免审查疲劳）；`Blocked` **一律不能装**。
- **★外部来源要保留"固定来源标识"，并明说"不在扫描范围内"**：跨市场（如外部技能站）安装时保留 pinned source identity，同时在界面上标注未纳入官方扫描——**同名不同源**时必须靠 source 区分。
- **★失败要回滚到"可重试"，不是回到干净状态**：管理型安装失败后回退到**可重试状态**；同时修掉**陈旧/不完整记录**但**保留健康配置**。判据：**回滚的产物是"能重试"，不是"全清"**。
- **★同 ID 重建要等旧实例清理完**：以同一 ID 重装时**等旧实例清理结束**，中断的删除保持"隔离且可重试"，不能删掉新实例的状态。
- **★打包一个"自包含 agent"要分清所有权**：打包内容含工作区文件、技能、插件、MCP、定时任务；**应用前先预览完整计划**；更新/删除**只动它自己拥有的资源**，共享资源默认保留，除非显式选择"冲突感知清理"。
- **判重**：`in flight` 0 · `retryable state` 0 · `Security Audit` 0 · `Blocked` 3 处均为无关语境 · `pinned source` 0。与 r1571B-2（插件三态）分工：那条讲"装没装/加载没/生效没"，本条讲**升级时序、审查结论档位与回滚产物**。重叠约 25%。**提升层**：工作流（热升级与回滚）／可复用 Skill（"在飞任务不换引擎"）。
- 触发词：在飞任务留旧版本、加载成功才切换、Safe/Review/Blocked、Review 不二次设闸、回滚到可重试、同 ID 等清理。
## r1573A-1 · 升级先体检后替换：不安全候选拒装但旧版仍可跑、dry-run 不许动交接与重启、服务定义有主就不改写（来源：docs.openclaw.ai `releases/2026.8.1/updates-and-maintenance`，10,407 词，2026-12-24 r1573A 一手实拉；逐串命中 `Supported update paths now inspect the installation before replacing it and stop unsafe candidates while leaving the previous CLI runnable` / `Supported CLI updates check Node compatibility, package-manager lifecycle rules, and whether npm, pnpm, or Bun owns the installation before replacement` / `an exact openclaw update --dry-run previews the path without changing configuration, handoff, cleanup, or restart state` / `code updates can preserve an administrator-owned service definition instead of trying to rewrite it, while an unsafe or uninspectable service handoff still fails visibly` / `destructive cleanup stops when ownership is unclear` / `supported restarts give tracked work time to finish before handoff`）
- **★体检三查在替换之前，不合格就"拒装但不停机"**：查 **Node 兼容性**、**包管理器生命周期规则**、**安装归属**（npm / pnpm / Bun 谁拥有这份安装）。不合格：**停止替换，旧 CLI 继续可跑**。判据：**升级失败的正确终态是"还是原来那个能用"**，不是"新的没装上"。
- **★`--dry-run` 必须真只读**：精确的 `update --dry-run` 只预览路径，**不改配置、不动交接、不做清理、不重重启**。判据：**dry-run 之后的状态必须与跑之前逐项一致**——若它顺手清了缓存或改了交接标记，这就不是预览。
- **★服务定义有主就不改写，读不出就显式失败**：Linux 上代码升级**保留管理员自有的 service 定义**、不试图重写；遇到**不安全或无法检视**的服务交接，**必须显式失败**（不许静默跳过继续升）。判据：**"没法判断"的默认动作是停，不是猜**。
- **★破坏性清理在"所有权不明"时必须停**：清理动作遇到归属不清即中止，不做"看着像残留就删"。这与"新备份要过受保护的恢复路径校验"是一对：**删与恢复都要有主人**。
- **★重启前给在飞工作留收尾时间**：受支持的重启会**先让被跟踪的工作跑完再交接**，不硬切。
- **判重**：`dry-run` 全库 172 文件多为工具参数语境、`unknown ownership` 3 处均指 Gateway 启动条件、`admin-owned service` 0 · `package-manager lifecycle` 0。与 §r1572C-4 分工：那条讲**升级后**的在飞版本与回滚产物，本条讲**替换前**的体检与拒装。重叠约 30%。**提升层**：工作流（升级前置门）／可复用 Skill。
- 触发词：升级前体检、Node/包管理器归属、拒装但旧版可跑、dry-run 真只读、服务定义有主、所有权不明停手。

## r1579B-4 · 技能合并的否决条件：合并会丢“可复用的示例或依赖”时，不合并

- 要点（来源：docs.openclaw.ai `releases/2026.12.15`，38,706 词，2026-12-24 r1579B 一手实拉；逐串命中 `keep proven decision rules for recurring tasks` / `avoid merging overlapping skills when useful examples or dependencies would be lost`）：合并重叠技能是默认动作，但有两个不可让渡的资产：**能直接跑的示例**与**已被引用的依赖**。判据——**① 先判“合并会不会删掉示例/依赖”**，会就保留两份，并在描述里写清分工（谁负责什么场景），让路由不歧义；**② 保留已被验证的决策规则**：反复任务里跑通过的那条判据不能被“更通用的表述”覆盖掉；**③ 合并的前提是“示例与依赖可迁移”**，不是“文字可压缩”；④ 若两份技能重叠 >60% 但各有独有示例，正确做法是**合并正文 + 示例全留**，不是删一份。反例：为减少数量把两个技能压成一个，跑通过的样例随之消失。**提升层：可复用 Skill（技能治理／合并不丢资产）**。触发词：技能合并、示例丢失、依赖断裂、决策规则保留、重叠不必然合并。
