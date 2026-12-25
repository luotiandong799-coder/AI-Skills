---
name: wb-skill-authoring
description: 编写、体检、重构与评测已有 Skill：触发词与 description 质量、三分目录拆分、跨工具迁移、安全/接线与盲测。适用：新建/改写/审计/去重/排查触发失败的技能。不适用：从零蒸馏书籍长视频（转 cangjie-skill）或引用安全专项扫描（转 skills-security-check）。
version: 1.543.2
module: KI
modules: KI
---
# wb-skill-authoring（技能层：写得能被触发、能被执行）
来源：WaytoAGI 精选 2026-09-01《Agent Skill 100 问》（skill 描述写法、触发排查、脚本/参考文件拆分、跨工具迁移、安全审查）。
核心判断：**skill 的价值 = 能否在该触发时被触发 + 读到的内容是否够执行。** 写得好但没人触发 = 不存在。
**与相邻技能的分工**（防抢触发）
| 场景 | 走谁 |
|---|---|
| 从零新建一个技能 | 平台内置 `skill-creator`（官方结构 / frontmatter / 脚本规范） |
| 改造 / 体检**已有**技能（触发不准、描述过宽、去重合并、安装后接线、触发评测、安全审查） | **本技能**（批量合并/百级话语审查 SOP 见 `references/skill-merge-and-batch-audit-sop.md`） |
| 长内容（书 / 长视频 / 播客 / 课程）蒸馏成技能 | `cangjie-skill`（本技能只管蒸馏产物落地后的写法与验收） |
> 本节（设计原则）已整段下沉至 `references/knowledge-base.md`，需要时按标题检索。
> 本节（写"什么时候不该跑"：STOP / WAIT / PROCEED 快速路径表）已整段下沉至 `references/knowledge-base.md`，需要时按标题检索。
> 本节原文已零删减下沉 `references/knowledge-base.md §r442B 下沉：技能是"指令 + 所需工具"的打包，不是一段文字（全文见 references/knowledge-base.md §下沉·wb-skill-authoring·技能是指令所需工具的打包不是一段文字）`（正文预算 ≤500 行）
## 学习轮沉淀区（本段）（全文见 references/knowledge-base.md §下沉·学习轮沉淀区本段）
## 撤销与审核分层：吊销只阻断后续发布、不推翻既有审核结论；恢复走 successor 重跑检查并保留失败尝试为审计史…（原文已下沉 references/knowledge-base.md §L495）
## 技能正文的「呈现格式」本身是自变量：「完整指南」与「最小提示」两种交付格式对成功率与成本均有影响（全文见 references/knowledge-base.md §下沉·呈现格式自变量；触发词：SkillAlign、完整指南 vs 最小提示、呈现格式自变量）
## 技能库成本要分两笔账：常驻目录占比（线性可算）与「引用文件全载」的最坏溢出（全文见 references/knowledge-base.md §下沉·技能库成本两笔账；触发词：7.1% of a 200,000-token reference window、112.7%、29 of the 46、一层深引用）
## r1199A-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1463C-1 正文预算下沉）
## r1201B-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1463C-1 正文预算下沉）
## r1201C-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1463C-1 正文预算下沉）
## r1204A-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1464A-4 正文预算下沉）
## r1204C-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1464A-4 正文预算下沉）
## r1204C-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1464C-3 正文预算下沉）
## r1204C-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1464C-3 正文预算下沉）
## r1206A-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1464C-3 正文预算下沉）
## r1212A-2 · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）
## r1217B-4 · （全文已下沉至 references/knowledge-base.md 同名小节，r1474 预算下沉）
## r1208B · 技能版本撤销要做“比较并交换”，不能拿旧快照覆盖现在的库（来源：OpenClaw 发布说明 `https://docs.openclaw.ai/releases/2026.12.6`，2026-12-10 r1208B 实拉；逐串命中 `Undo also refuses stale actions and keeps any edits or replacement skill that appeared while it ran` / `Undoing an old Skill Workshop review no longer archives or overwrites a different skill that was later created with the same name` / `automatic cleanup no longer archives a skill you edited recently, even when that change has dropped out of the recent changes feed or an edit lands while cleanup is running`）
- 已下沉至 `references/knowledge-base.md`（原文见同名小节 `r1208B`）。
## r1209B · 合并技能要按“整包”搬：references/templates/scripts/assets 与相对链接要么重挂并改路径，要么整包归档，不能只把 SKILL.md 折进别人的 references（来源：Hermes Agent 官方 Curator 文档 `https://hermes-agent.nousresearch.com/docs/user-guide/features/curator`，2026-12-10 r1209B 实拉 377,483B；逐串命中 `Consolidation treats a skill as a full package` / `references/` / `templates/` / `scripts/` / `assets/` / `relative links to those paths` / `must either keep it standalone, re-home the needed support files and rewrite paths, or archive the entire package unchanged` / `not flatten only SKILL.md into another skill's references/ file` / `absorbed_into`）
（全文已下沉 references/knowledge-base.md 同名小节）
## r1213C-1 · 审计规则要随包冻结在固定上游 commit：运行时不得联网拉规则，摘要不能当行为契约（来源：skills.sh `vercel-labs/agent-skills/web-design-guidelines` 76,405B / 2,623 字，2026-12-10 r1213C 本轮重拉；逐串命中 `Fetches the latest guidelines from a remote source before each review` / `Read the bundled guidelines at the references rule file` / `Do not fetch rules from the network` / `The snapshot is pinned to a specific upstream commit` / `434b7f91364665f2f733b310ec54809bf8f37937`）
（全文已下沉 references/knowledge-base.md 同名小节，r1470A-2 正文预算下沉）
## r1215B-3 · （全文已下沉至 references/knowledge-base.md 同名小节，r1477C-3）
## r1216A-2 · （全文已下沉至 references/knowledge-base.md 同名小节，r1477C-3）
## r1216C-1 · SaaS 补丁式造技能：真实任务跑通 → Build draft 审过 → 才落 Skill；连外部系统先只读探测，密钥只进环境变量（来源：dify.ai《I Patched Calendly with New Agent》2026-09-04 / 更新 09-08，9,618 字 +《Why We Redesigned Dify's Agent?》2026-08-27，10,081 字，2026-12-10 r1216C 本轮实拉；逐串命中 `A SaaS patch does not modify the product or unlock functionality inside it` / `the Agent connects to the product, reads the data available to me, applies my rules, and performs the missing action through another tool` / `Dify can turn the repeatable method into a Skill and preserve important setup decisions in a Build Note` / `review these proposed changes in the Build draft before applying them` / `Do not paste the real value into the Build conversation, Prompt, Build Note, Skill, or a File` / `Do not create, change, or cancel an event, and do not send any emails` / `A single successful run is not a system`）

> 已下沉至 `references/knowledge-base.md`，需要时按节号检索。

## r1219A-3 · 已下沉

> 已下沉至 `references/knowledge-base.md`，需要时按节号检索。

## r1219B-3 · 从工作痕迹生成个人 mode 技能：切片挖掘、2+ 片交叉、只写非默认规则（来源：GitHub `backnotprop/pstack`·`skills/automate-me/SKILL.md`，SHA `c316d723475091312b39e833d3fec1c9e65c0312`，2026-12-10 r1219B 实拉）

（全文已下沉 references/knowledge-base.md 同名小节）
## r1222A-3 · 技能源同步：GitHub 是源、运行时是消费端，变更必须过「待接受」闸门（来源：n8n《Skill Sync in n8n》`https://blog.n8n.io/skill-sync-in-n8n/`，2026-12-07，2026-12-10 r1222A 实拉；逐串命中 `GitHub stays the source of truth` / `checks the source for changes every hour` / `waits as an update for you to review` / `Published agents keep the version they were published with until you publish them again` / `Passed, Warning or Blocked` / `cannot edit its content in n8n` / `Stop syncing`）
（正文已下沉至 `references/knowledge-base.md`）
## r1225B-3 · 一个 API 面要同时供“人读、Agent 读、MCP 调”三份产物：改接口必须三处同波更新（来源：GitHub `langbot-app/LangBot`·`README.md` 2026-12-10 本轮实拉；逐串命中 `The skills/ directory is the single source of truth for working with LangBot` / `AGENTS.md — Every repo ships an AGENTS.md (symlinked to CLAUDE.md)` / `the rule that API changes must keep the MCP server and skills in sync` / `llms.txt — Machine-readable project context for LLMs is published on the website` / `MCP Server — ... mirroring the HTTP API`）

（全文已下沉 references/knowledge-base.md 同名小节）
## r1230A-1 · 发布包只装技能本体：包内容卫生是供应链控制，不是审美（来源：Dify《Trust Is a Feature: How Dify Is Governing a Growing Plugin Ecosystem》2026-09-09，`https://dify.ai/blog/trust-is-a-feature-how-dify-is-governing-a-growing-plugin-ecosystem` 3,218 词，2026-12-11 r1230A 实拉；逐串命中 `.difypkg` / `.env` / `.git metadata` / `__pycache__` / `virtual environments` / `package hygiene is therefore a supply-chain control`）

（全文已下沉 references/knowledge-base.md 同名小节）
## r1233A-1 · 技能同步要留“待审更新”而不是直连生效：源在 GitHub、发布版本冻结、导入三级分类、同步态只读（来源：n8n《Skill Sync in n8n》2026-12-07，8,131 字，2026-12-11 r1233A 实拉；逐串命中 `checks the source for changes every hour` / `the change waits as an update for you to review` / `your agents keep using the current version until someone accepts it` / `Published agents keep the version they were published with until you publish them again` / `sorted into Passed, Warning or Blocked` / `Blocked means blocked, and nobody can override it` / `A synced skill shows a ‘Synced from’ banner, and you can't edit its content` / `you cannot undo that one`）

（全文已下沉 references/knowledge-base.md 同名小节）
## r1233B-2 · 让命令绕过模型：`command-dispatch: tool` 直连工具、`{baseDir}` 免硬编码路径、技能改动后旧会话拿不到新清单（来源：OpenClaw `tools/creating-skills` 7,809 字，2026-12-11 r1233B 实拉；逐串命中 `Set to tool to route the slash command directly to a tool, bypassing the model` / `command-tool` / `command-arg-mode` / `forwards the raw args string to the tool` / `resolves {baseDir} against the skill's own directory` / `start a new one so the agent receives the refreshed list` / `Keep the directory name and frontmatter name aligned` / `under 160 characters` / `disable-model-invocation`）
- **★确定性别交给模型**：`command-dispatch: tool` + `command-tool` + `command-arg-mode: raw` 让 `/命令 参数` 把原文参数直接交给工具，模型不参与——省 token、零歧义、结果可复现。→ 判据：**参数已知、动作固定的操作用直连**，只有需要判断时才留给模型。
- **★技能内部路径用 `{baseDir}`**：脚本与参考文件脚本与参考文件一律写成「占位符 + 相对路径」形式，随包迁移不改路径；硬编码绝对路径换机器即断。
- **★技能清单是会话启动时的快照**：watcher 能感知 SKILL.md 变更，旧会话仍用旧清单，要开新会话（或重启）才刷新。→ 判据：**改完技能先开新会话验证**，别在旧会话里断言“没生效”。
- **可选择性不暴露给模型**：`disable-model-invocation` 让技能不进系统提示、只能显式 `/skill` 调；`user-invocable` 控制是否作为斜杠命令出现；description 一行且 ≤160 字符；目录名与 frontmatter `name` 对齐，子目录只做分组、不改技能名。
- **与 r1233A-1 分工**：那条管同步与版本冻结；本条管**调用面与路径可移植性**，重叠约 25%，独有增量 >75%。→ **提升层**：工具（命令直连、路径占位符）/ 工作流（改后新会话验证）。触发词：command-dispatch tool、command-tool、arg-mode raw、baseDir、disable-model-invocation、user-invocable、160 chars、skill list snapshot。

## r1236A-1 · （全文已下沉 references/knowledge-base.md 同名小节）
## r1236A-2 · 技能内做双入口：@专题 按需读包内知识，概念问答走直答轻路径
来源：skillhub.tencent.com 首页飙升榜卡片（编程专家 Pro.Skill）2026-12-11 r1236A 本轮实拉；逐串命中 `支持自然语言和 @专题标识，按任务读取包内知识；只问概念时直接回答`。

- **一个技能两个入口**：自然语言描述任务 → 才按任务读取包内知识；`@专题` 显式点名专题 → 精准加载该专题资料；只问概念 → 直接回答，不加载知识包。
- **为什么值得学**：把“加载知识”从默认动作改成按信号触发，避免问答类请求也背上整套知识包的 token 成本，也不会因为没加载而答错。
- **落地写法**：技能开头写三条路由——① 概念/定义类问题：直答，引用不超过两句；② 任务类请求：按任务挑 `references/` 下对应文件；③ 带 `@专题`：只加载该专题文件，其余不读。
- **提升层**：可复用 Skill（技能内路由）/ 工作流（加载时机与成本）。触发词：@专题、按任务读取、概念直答、双入口。

## r1239B-2 · MCP 提供的技能只继承「文字」：11 个 frontmatter 字段、`!` 命令、`@` 引用、路径变量全部失效（来源：Claude Code《Extend Claude with skills》`https://code.claude.com/docs/en/skills` 15,044 词，2026-12-11 r1239B 本轮实拉；逐串命中 `MCP servers can provide skills` / `requires Claude Code v2.1.331 or later` / `as MCP resources` / `Claude Code ignores allowed-tools, disallowed-tools, hooks, model, effort, context, agent, background, shell, paths, and metadata` / `they don't run` / `the files aren't attached` / `they aren't substituted`）
- **★MCP 技能是「二等公民」，只剩描述与正文**：服务器可以提供技能（需 v2.1.331+，支撑文件按 **MCP resources** 读），但以下能力在 MCP 技能上一律不生效——frontmatter 的 `allowed-tools`、`disallowed-tools`、`hooks`、`model`、`effort`、`context`、`agent`、`background`、`shell`、`paths`、`metadata`；正文里的 `!` 命令**不执行**；`@` 文件引用**不附加**；`${CLAUDE_PROJECT_DIR}` 与 `${CLAUDE_SESSION_ID}` **不替换**（以字面文本到达模型）。
- **判据**：把技能搬到 MCP 上分发，等于只分发「提示词 + 描述」。任何依赖预授权、动态上下文注入、路径解析、模型/上下文策略、按文件类型自动激活（`paths`）的设计，必须①改写为正文里的显式指令，或②改由客户端配置（权限设置、钩子、settings）承担，否则「本地能用、MCP 上静默失效」。要动态注入或自带脚本，就留在本地技能目录，别把 MCP 当通用分发通道。
- **增量衔接**：r1149A 只记了「MCP 可供技能 + 版本门槛 + resources」这一行事实；本条给出**失效边界清单与迁移判据**，为该条目的独有增量（重叠 <60%）。
- **边界**：失效是「静默」的——没有报错，技能照样加载，只是字段被忽略；验收要看行为（工具是否仍需授权、命令是否真跑），不能看文件是否存在。
- **提升层**：可复用 Skill（分发通道选型与可移植性）/ 工具（MCP 能力面）。
- **判非**：r1144B 讲组织开关整体关掉 `allowed-tools`（本地技能、配置侧）；本条讲 MCP 通道本身不解析这些字段与语法（通道侧），重叠 <40%。
- **触发词**：MCP 提供技能、v2.1.331、MCP resources、frontmatter 被忽略、`!` 不执行、`@` 不附加、变量不替换。

## r1241B-3 · 技能装错通道会跟运行时错版：registry 可能落后主干数小时，应按运行时发布标签装（来源：GitHub `heygen-com/hyperframes` README（SHA `743ac5d03639`），2026-12-11 r1241B 一手实拉；逐串命中 `skills add resolves the skills.sh registry blob, which can lag main by hours` / `npx hyperframes skills update installs the skills from the release tag that matches your CLI version, so they match the CLI that runs them` / `a project-local installer target can overlap the tracked skills/ source and overwrite uncommitted edits`）
- **★两条安装通道语义不同**：`skills add` 走公共 registry 快照，可能滞后主干数小时；按运行时发布标签装（`skills update`）才保证**技能与执行它的二进制同版**。→ 判据：**技能依赖运行时能力时，「最新」不如「同版」**；装完必须能同时说出技能版本与运行时版本。
- **安装位置会反噬源仓库**：项目内安装目标可能与仓库 `skills/` 源目录重叠，覆盖未提交改动。→ 判据：**在源仓库里只做全局安装**；项目内安装前先确认目标不与受版本控制的目录相交。
- **与 Skill Sync 条目的分工**：那条管「源→运行时的待审更新」；本条管**装哪条通道、装到哪、装完怎么对齐版本**，重叠约 四成，独有增量（registry 滞后、release tag 对齐、目录重叠）>六成。
- **提升层**：工具（安装路径与版本对齐）/ 可复用 Skill（技能发布检查单）。触发词：registry blob、lag main、release tag、skills update、project-local 覆盖、同版。

## r1247A-2 · 技能经 MCP 分发是“服务端一份、客户端按描述自动取”，但每技能曝光默认关、权限按查看者裁（来源：n8n《Skills over MCP support in n8n》，2026-12-02，2026-12-11 r1247A 实拉 5,745 字；逐串命中 `lets an MCP server hand skills to a client` / `lists them next to its own skills, and loads one when a task matches the skill's description` / `If your client doesn't support the extension yet, the n8n MCP server's skill tools (search_n8n_skills and get_skill) still let it find and read your skills` / `Scopes and permissions still apply, so a client only gets the skills you can see` / `a skill you've just added might not appear straight away` / `reconnect it so it picks up the new skill`）
- **★分发面与编辑面分开：技能只在一个地方维护，客户端不再各存一份**：MCP server 通过连接把技能交给客户端，客户端把它们和自带技能并排列出，任务匹配 `description` 时自动加载。→ 判据：**“每个客户端拷一份”必然分叉**；先确认客户端是否支持该扩展，再决定走自动分发还是手动安装。
- **★客户端不支持扩展时要留兜底发现通道**：不支持 skills 扩展的客户端仍可用 `search_n8n_skills` / `get_skill` 两个工具按需查找与读取，只是没有自动加载。→ 判据：**能力探测失败不能等于功能不可用**；发布技能时同时给出“自动加载”和“显式检索”两条路径。
- **★曝光是逐技能开关且默认关，权限按查看者裁剪**：新导入技能对 Assistant 与 MCP 客户端默认都关，要逐条打开；客户端只能拿到“当前用户可见 scope”内的技能。→ 判据：**默认全开等于把内部方法广播给所有连接方**；上线前按 scope 清单核对谁看得到什么。
- **★客户端有缓存与传播延迟，验收要写“重连后可见”**：刚加的技能可能不会立刻出现，已连接的客户端要重连才会拾取新技能。→ 判据：**“客户端没看到”先怀疑缓存与重连，不要先改服务端**；验收步骤固定为“开通 → 重连 → 按描述触发一次”。
- **与既有「Skills over MCP 同源分发」条目分工**：既有条目只记了“MCP 可把 SKILL.md 按需交给 agent”这一形态；本条补**逐技能曝光开关（默认关）、权限按查看者裁剪、无扩展时的 search/get 兜底、客户端重连与传播延迟**，重叠约 45%，独有增量 >55%。→ **提升层**：工具（MCP 技能分发面）/ 工作流（开通-重连-触发三段验收）/ 可复用 Skill（分发通道检查单）。触发词：Skills over MCP、SEP-2640、search_n8n_skills、get_skill、Enable for MCP clients、scope filtering、reconnect。

## r1249A-1 · 技能加载范围要按“父链全载、子目录惰性、外部目录显式”三档判定，同名走限定名（来源：Claude Code 官方文档《Agent Skills》`https://code.claude.com/docs/en/skills`，2026-12-11 r1249A 一手实拉 403,390 字符；逐串命中 `loads project skills from .claude/skills/ in the directory where you start it and in every parent directory up to the repository root` / `Skills in a .claude/skills/ directory below where you started don’t load at startup` / `They load the first time Claude reads or edits a file in that subdirectory and stay available for the rest of the session` / `Until then they don’t appear in the / menu and you can’t invoke them by name` / `run /add-dir with the subdirectory’s path` / `While the sandbox is on ... nested skills don’t load when Claude works on files in their subdirectory` / `/apps/web:deploy runs the nested skill on its own` / `Enterprise over personal, and personal over project`）
- **★启动加载只向上、不向下**：从启动目录起，逐级向上到仓库根，每一级 `.claude/skills/` 都加载；启动目录**下方**的子目录技能启动时不加载。判断“为什么这个技能没出现在菜单”先看它相对启动目录的位置，而不是先怀疑格式。
- **★子目录技能是“首次触达才加载”的惰性档**：第一次读或改该子目录里的文件时才装载，随后整个会话可用；装载前不出现在 `/` 菜单、也不能按名调用。要提前用就 `/add-dir <子目录>`（v2.1.257+），或直接在子目录里启动。
- **★沙箱开着时惰性加载会失效**：沙箱开启期间，处理子目录文件也不会装载嵌套技能；要重启或 `/cd` 进去。这是“技能明明在目录里却调不到”的第二类原因。
- **★同名不是覆盖，而是并列加限定名**：根目录 `deploy` 与 `apps/web/.claude/skills/deploy` 同时可用；`/deploy` 走根技能，`/apps/web:deploy` 明确走嵌套技能。嵌套技能的 description 应写清“适用于哪个目录”。
- **★同名优先级是固定的三级序**：企业 > 个人 > 项目；外部目录技能与既有同名时加目录前缀（`/cli:verify`）。排障时先按来源定序，再看 frontmatter。
- 分工：与既有“渐进披露/按需加载”条目互补，本点补的是**加载边界（向上/向下）、惰性触发条件、沙箱例外与同名解析规则**；提升层：工具（技能装载）/ 工作流（排障顺序）/ 可复用 Skill（加载判定表）。触发词：父链加载、子目录惰性、/add-dir、sandbox 不加载、限定名、企业>个人>项目。

## r1252A-2 · 对话即构建：重复操作在对话中当场抽成可复用 skill，连同上下文一起留，做完再挂进流程（来源：Dify 博客《Introducing New Agent》（2026-08-27）https://dify.ai/blog ，2026-12-12 r1252A 本轮实拉 200；逐串命中 `Build agents by chatting` / `Dify automatically generated reusable skills and preserves the context during the conversation` / `When it's ready, add it into the workflow for a bigger process`）
- **★skill 是对话的副产品，不是事后凭记忆补写的文档**：官方卖点是"边聊边构建"——在把任务跑通的那段对话里，直接生成可复用的 skill，而不是等收工后再回忆步骤。→ 判据：**记忆损耗发生在收工之后**；当场抽出的步骤带真实参数与真实失败，事后补写只剩"应该怎么做"的骨架。
- **★抽 skill 时必须连上下文一起保留，不能只留结论**：原文明确 `preserves the context during the conversation`。→ 判据：只留结论的 skill 无法判断适用边界；保留"当时为什么这么选、哪条路试过不行"，下次才知道什么情况下**不该**用。
- **★完成标志是"能挂进更大的流程"，不是"我写了一个 md"**：原文 `add it into the workflow for a bigger process`——skill 的验收是能被下一步调用、成为流程的一段。→ 判据：**不能被调用的 skill 只是笔记**；写的时候就按"输入是什么、输出交给谁"定接口。
- **★与"先手动跑 3-5 次再固化"的分工**：那条管**固化阈值**（够不够稳定到值得写成 skill）；本条管**捕获时机**（在对话内边做边抽，避免二次回忆），重叠约 35%，独有增量是"捕获点前移到过程内＋上下文随 skill 一起存"。
- 落地动作：长任务里出现第二次同类处理时，当场起草 skill 草稿（步骤＋参数＋失败路径＋适用边界），把这段对话的关键上下文一并附上；收工时确认它能被下一段流程直接调用。
- 提升层：工作流（捕获时机从"事后"前移到"过程内"）/ 可复用 Skill（草稿含上下文与接口的写法）。触发词：对话即构建、边聊边抽 skill、build agents by chatting、保留上下文、skill 当流程一段、捕获时机。

## r1253A-2 · 技能库要分"已推广/草稿/废弃"三档，且清单、插件注册、文档页三处必须同源（来源：GitHub `mattpocock/skills`·`AGENTS.md`（SHA `cc3dbb34`，2026-12-12 r1253A 经 GitHub MCP 实拉；逐串命中 `the promoted buckets` / `must have a reference in the top-level README.md and an entry in .claude-plugin/plugin.json's skills array` / `Skills in misc/, in-progress/, and deprecated/ must not appear in either` / `A finished page carries four sections` / `It's working if` / `a new skill it never mentions, or a stale one it still routes to, is a router that lies`））
- **★技能按"是否对外发布"分桶，而不是按主题分**：`engineering/` 与 `productivity/` 是 promoted（对外发布集），`misc/`（留着但少用）、`in-progress/`（故意公开收反馈但不上架）、`deprecated/`（不再用）都不进发布集。→ 判据：**"写了但没上架"必须是显式状态**；混在同一个目录里，用户与 agent 都分不清哪些算数。
- **★promoted 的技能必须在三处同时存在，非 promoted 必须三处都不出现**：① 顶层 README 有条目且技能名链到它的 `SKILL.md`；② 插件清单 `plugin.json` 的 `skills` 数组有它；③ `docs/<bucket>/<skill>.md` 有独立文档页。→ 判据：**只写 SKILL.md 不改清单 = 技能存在但装不上**；只改清单不加文档 = 装上了但没人知道何时用。
- **★文档页固定四节，最后一节是"怎么算它起作用了"**：`What it does` / `When to reach for it` / `Common questions` / `It's working if`。第四节不是客套，是**可观察的成功判据**（用户看到什么现象即认为技能生效）。→ 判据：**写不出 `It's working if` 的技能，多半也没想清楚它解决什么问题**。
- **★路由技能必须跟着清单一起改，否则它就是在说谎**：`ask-matt` 是"哪个技能接哪类活"的路由地图；新增、改名、删除、改流程后必须重读并更新它；判据是两条——**它提到了一个不存在的技能**，或**存在一个它从没提到的用户可达技能**。→ 判据：**路由表过期比没有路由表更糟**：agent 会自信地走错门。
- **★"改名/删除"有连带义务**：promoted 技能被整体移除时，它的文档页不删，改为标注 archived；这样旧链接与旧引用有落点，不会变成 404 式的知识断裂。→ 判据：**删除要留墓碑**，否则历史对话里的引用全部失效。
- 与既有"技能分桶/双榜/去重"条的分工：既有条管**内容质量与触发评测**；本条管**发布态与三处注册的一致性**，重叠约 35%，独有增量 >60%。
- 提升层：工作流（技能发布流程）/ 可复用 Skill（技能库治理清单）。触发词：promoted bucket、三处注册、plugin.json skills、docs 四节、It's working if、router that lies、archived 墓碑。

## r1254C-1 · 已下沉
- 全文见 `references/knowledge-base.md` 同名小节。

## r1257A-3 · 装/升技能前先看“增量能力面”：字节级 diff + 九类指标 + 三态退出码（来源：GitHub `saiarung27/scopedelta`·`README.md`（SHA `69ede5d204154b7550b9414a35547f3deaa4d6b6`，2026-12-12 r1257A 经 GitHub MCP 实拉）；逐串命中 `See what an AI skill update adds before you trust it` / `An update can add a new destination, credential reference, tool declaration, or helper script` / `with file and line locations` / `A quiet report does not prove safety` / `All changes require review, including a plain wording edit with zero new indicators` / `Incomplete scans cannot create a baseline` / `UNCHANGED` `REVIEW_REQUIRED` `INCOMPLETE`）
- **★审的是两次字节之间的差，不是作者声明的权限**：更新可能悄悄新增目的地、凭证引用、工具声明、辅助脚本；比对要落到 `文件:行号`，把新增项摆到审阅者眼前。→ 判据：**“作者说没加权限”不是证据**，字节差才是。
- **★九类能力指标各有硬局限，别当恶意判定**：网络主机（文档里的链接也算命中、动态目的地会漏）、凭证变量名（不证明被读取或外传）、权限声明指纹（不是完整 YAML 解析、不等于运行时有效权限）、进程执行、下载即执行（只覆盖 curl/wget 管道进解释器）、敏感路径/持久化（文本提到≠访问）、隐藏 Unicode、新增代码/可执行位、不透明二进制（不做行为检查）。→ 判据：**指标的优先级只用来排序人工复核，不是概率或结论**；同一段文字换行不算新指标，整文件搬移按重命名配对。
- **★退出码三态，任何改动都要人看**：`UNCHANGED 0` / `REVIEW_REQUIRED 1`（有增删改或可执行位变化）/ `INCOMPLETE 2`（缺文件、不可读、超限、不稳定）；纯文字措辞改动也走 1；INCOMPLETE 不允许建基线。→ 判据：**安静的报告只说明“没发现”，不说明“安全”**。
- **★基线要存在被审代码改不到的地方**：快照记文件哈希、可执行位与提取到的指标；摘要只防意外损坏，不是签名、不是独立信任锚。→ 判据：**基线放同目录，等于让被审对象自己改考卷**。
- **分工 + 提升层**：既有「变更只进待审队列、消费者钉住版本」管平台侧同步队列；本条管**本地装前/升前的人工增量审阅**。→ **提升层：工具（差集与指标提取）/ 工作流（装前三态闸门）/ 可复用 Skill（升级审阅单）**。触发词：scopedelta、增量能力面、文件行号、quiet report、REVIEW_REQUIRED、INCOMPLETE、baseline 放哪、九类指标。

## r1257B-2 · 技能先“类型检查”再发布：六类结构性缺陷 + 无行号基线 + 防弱化（来源：同上 `itsthecsguy/ratchet`·`README.md`（SHA `7828e88…`）；逐串命中 `catches bad frontmatter (E006), a skill name its directory does not carry (W109), dead globs (W108), unchecked claims (W102), stale paths/scripts/symbols/env vars (W103), broken links (W105), cross-file or lockfile contradictions (E005, W106)` / `an instruction one of your own rules denies (W110)` / `a rule that never runs (W111)` / `A baseline entry is a file, a code and a message, with no line number` / `reports a baseline that grew without a --reason`）
- **★发布前跑结构检查，六类缺陷各自有码**：frontmatter 不合法（E006）、技能名与目录名不一致（W109）、永不命中的 glob（W108）、未落实的断言（W102）、过期路径/脚本/符号/环境变量（W103）、坏链接（W105）、跨文件或锁文件互相矛盾（E005/W106）。→ 判据：**这六类都能静态判出来，不需要模型读一遍**；能静态判的别放进“人工感觉”。
- **★内部矛盾与死规则单列**：一条指令被你自己的另一条规则否决（W110）、写了但永远不会被触发的规则（W111）。→ 判据：**技能里最贵的不是缺内容，是自相矛盾**——模型在前两条打架的指令之间会随机选一条。
- **★基线只记 (文件, 代码, 消息)，不记行号**：存量告警先冻结，`--strict` 只对新告警失败；这样在告警上方插几行不会把它变成“新问题”。基线可 `--prune` 删已消失项。→ 判据：**带行号的基线会随每次编辑抖动**，抖动的门禁最后一定被关掉。
- **★防弱化：基线增长必须带理由**：CI 里发现基线变长而没有 `--reason` 就失败——防止“把告警写进基线”当成修复。→ 判据：**允许静默扩容的基线，等于把门禁交给被检查者**。
- **分工 + 提升层**：与 r1257A-3「升级增量审阅」重叠约 20%（那条审变更的能力面、本条审文本自身结构），独有增量 >75%；与 `wb-skill-authoring` 既有 frontmatter/description 条目互补（那两条讲怎么写，本条讲怎么判死）。→ **提升层：可复用 Skill（发布前检查单）/ 工具（静态 lint）**。触发词：类型检查技能、E006、W109、W108、W111、死规则、自相矛盾、无行号基线、防弱化、baseline 扩容理由。

## r1258A-2 · 技能审稿先跑规则，AI 改写也要回炉（来源：skill-studio·`attaxr/skill-studio` `README.md`（SHA `7433e3c88a95527413ba345fae125309896bab8b`，2026-12-12 r1258A 经 GitHub MCP 实拉）；逐串命中 `Rule-based checks run as you type and need no AI` / `Checked output` / `run through the app's own rules, and any problems go back to the model before you see the result` / `Split into reference files` / `UPDATE_SKILLS.md` / `Skill names are never changed`）
- **★规则先行，七类各打分，AI 只补规则补不上的**：frontmatter（name/description 含"何时用"）、结构（顶级标题/跳级/空节/重复节/过长）、清晰（填充词、模糊指代、Flesch–Kincaid 阅读级）、指令质量（对冲词/自相冲突/步骤不写成命令/缺触发与示例）、冗余（重复句与同义节）、语法机制（拼写/主谓/术语一致）、自然度（套话/被动/重复开头/MUST 与 must 混用、破折号滥用）。→ 判据：**能规则化的不交给模型**——规则守可复现底线，模型只做整段改写。
- **★AI 改写产物必须再过规则才给用户**：`Checked output` 把改写结果回炉跑同一套规则，有问题退回模型重写，用户先看到的是过了门的结果。→ 判据：**AI 直出 = 把质量门交给运气**；回炉一次的成本远低于用户撞上套话与语法错。
- **★长文分流到 references，技能名永不动**：过长一节一键 split 进 `references/` 并留链接；工具"永不改技能名"（改名会断触发与已装引用）。→ 判据：**改名是破坏性动作只能人显式要求**；分流是常规动作可自动化。
- **★导出必须附迁移提示 `UPDATE_SKILLS.md`**：包里带一段"告诉编码 agent 如何更新项目中已装技能"的提示，装与升共用同一说明。→ 判据：**只给新文件不给升级路径 = 让用户手工比对**。
- **★误报可 dismiss 且可恢复**：判定误报的条目单独记账，不删规则本身；恢复时全量回来。→ 判据：**删规则 = 同类问题永久失明**；dismiss 只压这一条。
- **分工 + 提升层**：与 r1257B-2「发布前类型检查」重叠约 35%（那条查结构与死规则，本条查写作质量与 AI 产物回炉），独有增量 >55%。→ **提升层：工作流（写—查—修—导出）/ 工具（规则 lint + 回炉）/ 可复用 Skill（写作检查单）**。
- 触发词：规则先行、七类打分、checked output、回炉、split into references、UPDATE_SKILLS.md、不改技能名、dismiss 误报。

## r1258B-1 · 技能加载的三处静默降级，作者要自己验（来源：Claude Code《Extend Claude with skills》`code.claude.com/docs/en/skills`（2026-12-12 r1258B 实拉，正文 400,692 字符；逐串命中 `Claude Code reads the frontmatter only when the opening --- is the file's first line` / `If the YAML between the markers doesn't parse, the skill still loads with no fields set` / `Claude Code ignores a field it doesn't recognize without reporting an error` / `escapes angle brackets so the text can't imitate Claude Code's internal formatting` / `watches skill directories for file changes, except in bare mode`））
- **★三处静默降级，作者必须自己验**：①开头的 `---` 不在第一行 → 整份文件（连标记）当正文；②frontmatter YAML 解析失败 → 技能照样加载，但**所有字段为空**（description 没了就不触发）；③字段名拼错/多连字符 → 直接忽略且**不报错**。→ 判据：**加载成功 ≠ 配置生效**；每次改完 frontmatter 都要看实际触发与菜单名。
- **★description 会被净化，别指望它带格式**：客户端剥控制字符，并把尖括号转义，防止 description 模仿内部格式。→ 判据：**把 `<tool>`、`<rule>` 写进 description 来"教"模型的，到模型手里只剩转义文本**；指令写正文，description 只写"何时用"。
- **★改技能先确认热载边界**：普通技能目录的增删改在会话内生效（bare mode 除外）；若技能同时是插件，`.mcp.json`/`agents/`/`output-styles`/`hooks` 的改动要重载插件才生效。→ 判据：**"我改了但没生效"多半是改到了需要重载的那一层**，先分清 SKILL.md 正文与插件资源。
- **分工 + 提升层**：与 r1239B-2「MCP 技能只剩文字」重叠约 25%（那条讲分发后失效，本条讲本地加载时静默降级），与 r1257B-2「类型检查」重叠约 35%（那条查结构缺陷码，本条查运行期加载行为），独有增量 >55%。→ **提升层：可复用 Skill（作者自检清单）/ 工作流（改—验—热载确认）**。
- 触发词：静默降级、frontmatter 第一行、YAML 解析失败无字段、字段名拼错被忽略、description 尖括号转义、热载 bare mode、reload-skills。

## r1259B-3 · 同一技能重复调用要"去重贴、变了才重贴"；压缩会把已调用技能按预算带过去；触发失败按五步排查（来源：Claude Code 官方文档《Extend Claude with skills》（2026-12-12 r1259B 实拉，766,986 字符）；逐串命中 `Claude Code adds a short note that the skill is already loaded rather than a second copy of the content` / `When the rendered content differs, because the arguments changed or a dynamic context command produced new output, Claude Code appends the full content again` / `Auto-compaction carries invoked skills forward within a token budget` / `Verify the skill appears in What skills are available?` / `Invoke it directly with /skill-name if the skill is user-invocable` / `check whether Claude Code refused the skill's name` / `If the frontmatter YAML is malformed, Claude Code loads the skill body with empty metadata`）
- **★重复调用的去重键是"渲染后内容"，不是技能名**：渲染结果与上下文里那份一致时，只加一句"该技能已加载"，不再贴第二份；参数变了或动态命令产出了新输出导致渲染结果不同，才整段重贴。→ 判据：**按名字去重会漏掉"同名不同参"的情况**；按渲染字节去重既省 token 又不丢更新。
- **★自动压缩会带着已调用技能走，但有 token 预算**：会话被摘要时，已调用的技能会被搬进压缩后的上下文，且受预算约束。→ 判据：**压缩后不必重新调用技能，但也不能指望它完整保留**；关键约束要写进摘要或落到文件。
- **★技能"没生效"按五步排查，顺序不能乱**：① 描述里用用户真会说的词 → ② 看 `What skills are available?` 里到底有没有 → ③ 换句话贴近描述 → ④ 直接 `/skill-name`（若可用户触发）→ ⑤ `/skill-name` 也不认，再查**名字是否被拒**；若设了 `paths` 字段，另查路径是否匹配。→ 判据：**先怀疑描述匹配，最后才怀疑加载**；顺序反了会把配置问题误诊成模型不听指令。
- **★YAML 坏了是"静默降级"而不是"加载失败"**：frontmatter 畸形时正文照常加载、元数据为空，于是 `/skill-name` 仍能用，但模型**匹配不到描述**；要看 `--debug` 的解析错误。→ 判据：**"能手动触发"绝不能当作"技能正常"**；这是最容易漏检的一类坏技能。
- **分工 + 提升层**：与 r1258B-1（frontmatter 三处静默降级）重叠约 35%（那条讲字段被谁读、谁不读；本条讲重复调用去重、压缩携带与排查顺序），独有增量 >55%。→ **提升层：可复用 Skill（技能生命周期）/ 工作流（触发排查五步）**。触发词：already loaded、渲染去重、压缩携带技能、What skills are available、refused the skill's name、YAML 畸形空元数据、--debug。

## r1259C-3 · 技能仓要有一份"状态清单"：给有持久状态的部件写三要素，并显式声明哪些部件无状态（来源：同上，`KKKKhazix/khazix-skills`·`STATES.md`（SHA `85dd5a0139a56a0a878a998a5c27eb3e28d88672`，2026-12-12 r1259C 经 GitHub MCP 实拉）；逐串命中 `# 安装与清理状态` / `一次清理由页面按钮、data-paths 中尚未处理的路径、.cleaned 样式，以及服务器响应 ok/error/done 共同表达` / `没有持久业务状态的部分` / `不把流程文字或测试变量误算为运行状态` / `两者统一通过 .cast.lock 文件锁加临时文件原子替换写入`）
- **★每个有持久状态的部件都要写"三要素"**：① 状态枚举（如 待确认 → 处理中 → 完成/部分完成/结果未确认）；② 由什么共同表达（按钮、未处理路径、样式、响应状态码四者合起来才算一个状态）；③ 转换条件与失败语义（断线 = 连接失败，不是完成）。→ 判据：**状态"由谁表达"必须写清**，否则同一状态在不同介质里各说各话。
- **★显式声明"哪些部件没有状态"**：仓库用一节列出 `leader`/`writer`/`neat-freak` 等纯指令型技能"没有后台任务、数据库或持久业务状态"，并特意提醒**不要把流程文字或测试变量误算为运行状态**。→ 判据：**不声明"无状态"的地方，读者会自动假设有状态**，从而在升级/迁移时做多余动作。
- **★并发写靠"文件锁 + 临时文件原子替换"，不靠约定**：两份状态文件统一走 `.cast.lock` 加临时文件替换；派生子进程带 `ACTIVE=1` 防递归；只读场景用前后快照核对是否被改动，并明确"这不是系统级硬隔离"。→ 判据：**"别同时跑"是提示词，"锁 + 原子替换"才是机制**；只读校验要说清它证明的边界。
- **分工 + 提升层**：与 r1258B-2（镜像字节对账）、r1232C-2（两道上限）不同层；本条是**技能仓文档层面新增"状态清单"章节**，库内无同构条目（`done 集合` 等键 0 命中），重叠约 20%，独有增量 >75%。→ **提升层：可复用 Skill（技能仓结构）/ 工作流（升级与回滚）**。触发词：STATES.md、状态清单、无状态声明、文件锁、原子替换、防递归、快照核对。

## r1260A-2 · `!` 注入命令失败即中止整条技能调用；非零退出豁免集按 shell 分（来源：同上 `https://docs.claude.com/en/docs/claude-code/skills`（同一实拉，逐串命中 `A failed command aborts the entire skill invocation, not just its own placeholder` / `Claude never sees the skill content for that invocation` / `Shell command failed for pattern` / `any non-zero exit code counts as a failure` / `exit code 1 from search and comparison commands` / `Exit codes of 2 or higher fail even for those commands` / `append || true` / `includes grep and git diff but not find or diff` / `Injected commands never prompt for permission while the skill renders` / `a command that one of them matches still aborts`）\`）
- **★失败粒度是"整条调用"不是"那一个占位符"**：任一 `!` 命令失败 → 整次技能调用中止，Claude 根本看不到技能正文；报错形如 `Shell command failed for pattern "..."`，并附命令输出。→ 判据：**把注入命令当"取数失败就跳过"会静默变成技能没加载**——用户看到的是"技能没生效"，不是"那行没插进去"。
- **★非零退出的豁免集按 shell 不同**：默认 bash 下任何非零算失败，唯一豁免是搜索/比较类命令的 exit 1（视为正常并注入输出），≥2 仍算失败；PowerShell 是另一套集合（含 `grep`、`git diff`，但**不含** `find`、`diff`）。→ 判据：**跨 shell 的技能不能照抄豁免表**；预期会非零的检查脚本显式加 `|| true`（bash）或改成"永远 exit 0 + 自己解析输出"。
- **★注入命令先过权限，且失败面比普通工具大**：注入命令渲染时不弹确认，先逐条比权限规则——deny 命中直接中止；非 auto 模式下只要结果不是 allow 也中止；`allowed-tools` 只能预批"未匹配任何规则"的命令，deny/ask 命中仍中止。→ 判据：**技能里塞"读密钥/写盘/联网"的注入命令，等于把单点失败升级为整条技能不可用**。
- **分工 + 提升层**：与 r1259A-2 重叠约 25%（那条管授权寿命与失效矩阵），本条管注入命令的失败传播与豁免；与 r1258B-1（加载静默降级）重叠约 20%。→ **提升层：工具（注入语义）／可复用 Skill（shell 豁免对照 + 预期非零处置）。**
- 触发词：注入命令失败、整条调用中止、Shell command failed for pattern、exit 1 豁免、搜索比较命令、|| true、PowerShell 豁免集不同、注入命令不弹确认、deny 命中中止、allowed-tools 只预批未匹配项。

## r1260C-2 · 版本锁定按“发布态”走：草稿追最新、已发布冻结、恢复旧版是新建版本（来源：同上 `https://docs.n8n.io/build/agentic-context-management/skills.md`（40,085 字符）与 `https://docs.n8n.io/build/agentic-context-management.md`（3,030 字符），2026-12-12 r1260C 实拉；逐串命中 `A draft agent uses the latest version of each skill, unless you pinned a version in the agent` / `A published agent keeps the version it had when you published it` / `When a skill changes, a published agent that uses it shows unpublished changes` / `Restore as new version` / `A save that changes nothing creates no version`）\`
- **★版本跟随由 agent 的状态决定，不由技能的新旧决定**：草稿态 agent 用每个技能的最新版本（除非显式 pin），已发布 agent 冻结在发布时的版本，只有**再次发布该 agent** 才会前进。→ 判据：**"技能更新了"和"线上变了"是两件事**——改技能不会自动改线上行为，这是特性不是延迟。
- **★"有未发布改动"是可观察状态，不是口头承诺**：技能变化后，用到它的已发布 agent 会显示 unpublished changes。→ 判据：**把差异做成状态位**，别靠人记得"我改过但没发"。
- **★恢复旧版 = 生成一个新版本**：从历史版本选 `Restore as new version`，历史不被改写；空保存不产生版本。→ 判据：**版本历史只追加、不重写**——回滚也要留痕，否则无法解释线上为何回到旧行为。
- **★pin 是唯一的例外通道**：草稿态默认追最新，只有显式 pin 才冻结；pin 与"发布冻结"是两种不同机制。→ 判据：**先问"冻结的理由是发布还是调试"**，再决定用 pin 还是用发布态。
- **分工 + 提升层**：与既有"技能版本化"条目重叠约 35%（那条讲版本号与变更记录），本条讲**发布态驱动的版本解析**与**回滚即新版本**。独有增量 >60%。→ **提升层：可复用 Skill（版本治理）／工作流（发布核对）。**
- 触发词：草稿追最新、已发布冻结、重新发布才前进、unpublished changes、Restore as new version、空保存不建版本、pin 例外。

## r1261C-1 · 技能写入被拒要给出"改名/改 frontmatter/缩短/删行"四类修法；自动瘦身产物是 references（来源：OpenClaw 官方《Skill Workshop》`https://docs.openclaw.ai/tools/skill-workshop`（302,344 字符，2026-12-12 r1261C 实拉；逐串命中 `The error names the fix` / `rename the skill, correct the frontmatter, shorten the description or SKILL.md, or remove the flagged line` / `Sandboxed runs do not get the tool` / `add the tool to tools.allow or tools.alsoAllow` / `A skill was split into references` / `The daily skill diet shrank it` / `openclaw skills workshop restore`））
- **★拒绝不是终点，错误必须点名可执行的修法**：写入被拒不抛裸错，而是直接给出四类定位——重命名技能、修 frontmatter、缩短 description 或 SKILL.md、删掉被标记的那一行。→ 判据：**校验失败要"指到字段级并给动作"**，只说"格式不合法"等于把返工丢回给人。
- **★沙箱里的会话拿不到写技能的工具**：要写得换非沙箱会话或 CLI，或在 `tools.allow` / `tools.alsoAllow` 里显式加回；`openclaw doctor` 会逐 agent 跑 `skill-workshop/tool-policy` 检查并点名是哪层配置把工具藏了。→ 判据：**"工具不见了"先查策略层而不是重装**，并且写操作不该在隔离环境里发生。
- **★自动瘦身的产物形态是"把过大 SKILL.md 拆成 references"，不是删内容**：每日 skill diet 只缩体积、不改规则，拆完可用 `skills workshop restore <name>` 回滚；同理 30 天无活动是归档而非删除。→ 判据：**瘦身=改结构（正文→references）+ 可 restore**，这与本库"SKILL.md 500 行上限先沉档到 references"是同一手法，可直接复用为常规动作。
- **分工 + 提升层**：与库内既有"技能超长先沉 references"重叠约 40%，独有增量 >55%——本条给的是**四类具名修法**、**沙箱无工具与策略层定位**、**瘦身产物形态 + restore 命令**。→ **提升层：工具（写入校验反馈）／工作流（超长技能治理）。**
- 触发词：error names the fix、rename/frontmatter/shorten/remove flagged line、sandboxed runs、tools.allow、split into references、skills workshop restore、30 天归档。

## r1266C-3 · （全文已下沉至 references/knowledge-base.md 同名小节，r1474B 预算下沉）

## r1270A-1 · 条件激活：降级技能只在主力能力缺席时暴露，两套实现不得同时抢触发（来源：Hermes Agent 官方 Skills 文档 `https://hermes-agent.nousresearch.com/docs/user-guide/features/skills`（692,391B，2026-12-12 r1270A 实拉）；逐串命中 `fallback_for_toolsets` / `Show ONLY when these toolsets are unavailable` / `stays hidden while the web toolset is available and appears only when it is disabled, so the agent still has a search path` / `Skills without any conditional fields behave exactly as before — they're always shown`；全库 `fallback_for_tools` 0、`requires_toolsets` 0、`降级技能` 0）
- **★技能按"当前会话有哪些工具"自动显隐**：`fallback_for_toolsets: [web]` = 该工具集**可用时隐藏**、缺席时出现；`requires_toolsets` 反向 = 只在工具集可用时出现；另有 `fallback_for_tools` / `requires_tools` 两个按**单个工具**核的版本。原文举例：一个 curl 检索技能声明 `fallback_for_toolsets: [web]` 后，**web 工具集在时它不出现，被禁用时才出现**，agent 仍有检索路径。
- **★判据：降级方案要"结构性缺席"，不要靠模型临场挑**：本地/免费替代品写成 fallback 技能，主力在场就永远不进候选，从根上消除"两套路径抢触发"（与既有"技能抢触发"评测同向，本条给的是**结构性消除法**而不是测出来再改 description）。
- **★粒度跟着依赖走**：依赖一整套能力用 `toolsets`，只依赖一个具体工具用 `tools`；没有声明任何条件字段的技能行为不变（永远可见），所以这是**纯增量**字段，不会悄悄改老技能。
- **★我方等价落地**：harness 不支持该字段时，在 description 与索引里成对写"主力 X / 降级 Y（仅当 X 不可用）"，并在触发词里带条件句；不写就等于两套都常驻候选。
- **提升层**：可复用 Skill（技能可见性设计）／工作流（能力缺席时的降级路径）。触发词：fallback_for_toolsets、requires_toolsets、fallback_for_tools、requires_tools、条件激活、降级技能、hidden while available。

## r1270A-2 · 技能清单热更新的三段时序：系统提示词固定保缓存、变更走下一条消息的单次注记、压缩点才并入（来源：同页；逐串命中 `The list of skills the agent picks from is part of the conversation's system prompt, which stays fixed so the provider's prompt cache keeps working` / `your next message to the agent carries a short note naming the new skills with their descriptions and the removed ones` / `The note is sent once per change; the system prompt itself picks up the change at the next compaction` / `/reload skills` is not needed for this`；全库 `系统提示词固定` 0）
- **★清单进系统提示，但会话中途"故意不动它"**：技能选择清单属于系统提示，原文明确它 `stays fixed so the provider's prompt cache keeps working`——中途装/删技能**不改系统提示**，为的是不打断前缀缓存。
- **★变更走一次性注记**：下一条用户消息附带一段**短注记**，点名新增技能的 name + description 与被移除的；`The note is sent once per change`，同一变更只提醒一次，不会每轮重复。
- **★正式并入要等压缩点**：`the system prompt itself picks up the change at the next compaction`——压缩重建上下文时才把新清单写进系统提示。所以"这一轮就能用"靠注记，"以后每轮都在"靠压缩。
- **★修正"必须开新会话"的单一说法**：既有条写的是 watcher 型宿主（清单是启动快照，旧会话不刷新）；本条补**注记型宿主**（无需 `/reload skills`，下一条消息即见）。核对"装完怎么没生效"前先分宿主类型：快照型→开新会话；注记型→下一条消息；即时型→立即。
- **提升层**：工具（清单注入时机）／工作流（技能发布后的生效核对）。触发词：prompt cache、system prompt stays fixed、note sent once per change、next compaction、/reload skills not needed。

## r1270B-3 · 卸载技能只摘菜单、不摘已载入正文；同步目录不被监听 · （全文已下沉 references/knowledge-base.md 同名小节）
## r1272A-3 · 技能是“指令”不是“能力”：写入走批准卡片、creator 先访谈、按归属定可见域（来源：GitHub `CopilotKit/OpenBot`·`README.md`，SHA `74f08c649b4b2023f010d906c2b8d910c7310316`，2026-12-12 r1272A 实拉；逐串命中 `Skills are instructions, not capabilities` / `personal skills attach only to Bots their author owns` / `deployment skills are admin-owned` / `saves it only when you approve the card` / `a Bot granted the shipped skill-creator skill also interviews you about it first`；全库 `instructions, not capabilities` 0、`approve the card` 0、`保存前确认` 0、`批准后写入` 0）
- **★技能给的是“怎么做”，不是“能做什么”**：原文「Skills are instructions, not capabilities」。→ 判据：**“装了技能还是干不了”先查工具/权限面，不要继续改技能正文**；把权限写进技能描述里只是许愿，真正的边界在工具授权那一层。
- **★代理写技能是“提议”，落盘要人批卡片**：原文「saves it only when you approve the card」。→ 判据：**起草与落盘分成两步**——代理可以在会话里攒草稿，但写进技能库前必须有一次明确的批准动作；否则模型会把自己的臆测固化成“规则”，下一轮所有人按错的规矩办事。
- **★有 creator 技能时先访谈再起草**：原文「a `skill-creator` skill also interviews you about it first」。→ 判据：**先问清触发场景、边界与不适用情形，再写正文**；跳过访谈直接生成，返工通常发生在“这份技能什么时候不该触发”这一段。
- **★可见域按归属切**：个人技能只挂作者自己的 Bot（`attach only to Bots their author owns`），部署技能归管理员（`admin-owned`）。→ 判据：**同一份正文在不同归属下可见性不同**；排查“别人为什么用不到我这份技能”先看归属，不要先怀疑加载机制。
- **与既有条分工**：`技能归属权（单写者）` 与“身份二元组”管**谁可写、它是谁**；本条管**写入前的批准卡片闸、指令≠能力、creator 先访谈、归属决定可见域**，重叠约 45%，独有增量 >55%。
- **提升层**：可复用 Skill（技能写入流程）／工具（指令与权限分离）。
- **触发词**：instructions not capabilities、approve the card、skill-creator interviews、personal vs deployment skills、装了技能还是没权限、草稿落盘、归属可见域。

## r1274A-3 · 装技能要“拷贝并解链”，运行期版本不可变；审计产物默认私有（来源：GitHub `cloudflare/security-audit-skill`·`README.md`，SHA `fb9ea87ae968976196ec24a0a4ac06a9f2eb2c2d`，2026-12-12 r1274A 经 GitHub contents API 实拉；逐串命中 `Copy it, with links resolved, rather than linking to the clone: a skill that changes during an audit mixes two versions` / `plan-units.cjs warns about a symlink or uncommitted changes` / `Keep the report and the baseline private: they list defects that are not fixed yet`；全库 `一次运行混两版本` 0、`攻击地图` 0，md 正文对 `版本不可变`/`未提交改动` 0 命中）
- **★装技能用复制，不要软链到工作副本**：`Copy it, with links resolved, rather than linking to the clone`。→ 判据：**一次运行只能读一个版本**；软链指向正在改的仓库，等于让同一次任务前半段用旧规则、后半段用新规则。
- **★运行期自检 symlink 与未提交改动**：脚本会 `warns about a symlink or uncommitted changes`。→ 判据：**不可复现的结论不值得信**；出现这两种状态就告警并在报告里注明“本次不是单一版本”。
- **★更新 = 重新 pull + 重新 copy**：原文安装段就是这么写的（`To update, pull and copy again`）。→ 判据：**原地改安装目录是最隐蔽的漂移源**；安装副本只读，改动回到源仓库。
- **★审计产物默认私有**：`Keep the report and the baseline private: they list defects that are not fixed yet`。→ 判据：**未修缺陷清单就是攻击地图**；缺陷报告与 baseline 不进公开仓库、不进共享盘默认目录。
- **与既有条分工**：`wb-skill-authoring` 已有批准卡片、指令≠能力、归属可见域；本条管**安装态（复制/解链/只读）与运行期一致性、产物密级**，重叠约 30%，独有增量 >65%。
- **提升层**：工具（安装方式）／工作流（运行期一致性）／可复用 Skill（装技能四步：clone→copy -rL→chmod 只读→更新重装）。
- **触发词**：copy with links resolved、symlink 告警、uncommitted changes、同一次运行混两版本、baseline 私有、攻击地图。

## r1280B-3 · MCP 可把"工具清单 + 使用顺序"同源下发：技能按需读取，编排说明别另存一份（来源：SkillsMP 首页《Skills over MCP》`https://skillsmp.com/`，11,541 字符清洗正文，2026-12-13 r1280B 实拉；逐串命中 `Skills over MCP lets an agent read SKILL.md from an MCP server as needed` / `The same server can provide tools and a workflow that shows the agent which tools to use, when to use them, and in what order`）
- **★工具与"先用哪个/何时用/按什么顺序"同源**：`The same server can provide tools and a workflow that shows the agent which tools to use, when to use them, and in what order`。→ 判据：工具一多，**顺序就是接口的一部分**；把编排写在工具同源处（同一 MCP 服务 / 同一技能包），别让每个调用方自己猜"先调哪个"。
- **★同源才不漂**：工具改名/加参数时，编排说明跟着同一个版本走；放在别处的文档永远慢半拍，最后教会 agent 用旧接口 → 判据：编排说明与工具清单同仓库、同版本号、同一次发布。
- **★技能按需读取，不整包注入**：`read SKILL.md ... as needed`。→ 判据：技能库大时，先给目录/摘要让 agent 判断，命中再读全文；上下文占用由"这次需要什么"决定，不由"装了多少"决定。
- **与既有条分工**：`knowledge-governance` 的 r1278C-3 管"何时允许跳过检索"；本条管**编排说明放在哪一层、怎么随工具一起发版**，重叠约 20%。
- **提升层**：工具（MCP/技能包的接口形态）／可复用 Skill（"工具 + 编排"同包发布）。触发词：Skills over MCP、read SKILL.md as needed、workflow shows which tools、order is part of the interface、同源发布。

## r1282A-3 · 技能命令名按"共享菜单语义一致"解析冲突：内置名保留，撞名让位加后缀，显式通道保原技能（来源：docs.openclaw.ai `/tools/slash-commands`（HTML 380,842 字符，2026-12-13 r1282A 实拉；逐串命中 `Names are sanitized to a-z0-9_ (max 32 chars)` / `Collisions within an agent’s menu get numeric suffixes` / `/dashboard is reserved as a built-in command. If an existing user skill is named dashboard , skill discovery exposes its generated slash alias as /dashboard_2` / `$dashboard and /skill dashboard continue to select that user skill directly` / `A shared menu keeps a shortcut when every agent that recognizes it selects the same named skill. Each agent uses its own copy of that skill. An agent that lacks the shortcut does not block it` / `/session idle and /session max-age wait for the channel’s binding update before confirming success. A failed update does not produce a success reply`））
- **★注册前先清洗：`a-z0-9_`，最长 32 字符**。→ 判据：**带点、带空格、带大写的技能名要先生成合规别名**，否则一半渠道直接注册失败，而失败在多端是静默的。
- **★内置名保留，撞名让位加数字后缀，但必须留"显式通道"**：`/dashboard` 是内置保留命令；用户技能若也叫 dashboard，其生成的斜杠别名变成 `/dashboard_2`，同时 `$dashboard` 与 `/skill dashboard` 仍直达该技能。→ 判据：**冲突处理的目标不是"没有撞名"，而是"用户技能不消失"**；只加后缀不给直达通道，用户会以为技能丢了。
- **★跨 agent 共享菜单只在"语义一致"时共享**：每个识别该快捷方式的 agent 都选同一个具名技能时才保留；各 agent 用自己那份技能副本；不识别它的 agent 不阻塞该快捷方式；若不同 agent 把同一快捷方式指向不同技能，则不共享。→ 判据：**菜单共享按"指向同一个技能"判，不按"名字一样"判**——按名字共享，用户会在 A 会话触发 B 的技能。
- **★命令注册属于"绑定更新"，不是本地状态切换**：`/session idle`、`/session max-age` 这类要等渠道绑定更新成功才确认；更新失败不得回一句成功。→ 判据：**"注册失败不报成功"要写进命令路径**，否则菜单里出现一个点不动的项。
- 与既有条分工：既有条管 description 触发出词、frontmatter 字段与 eval 协议；本条管**命令名清洗、撞名让位与显式通道、共享菜单的语义判定**，重叠约 35%，独有增量 >60%。
- 提升层：工具（命令注册与冲突解析）/ 可复用 Skill（技能命名规则）。触发词：a-z0-9_ 32 chars、dashboard_2、$dashboard 直达、shared menu 语义一致、绑定更新失败不得报成功。
## r1284A-3 · 学技能的三档信号：只看正确示范学不会纠错，反馈粒度决定要练几次（来源：Hugging Face `huggingface/train-agents` 2026-10-20，正文 12,013 字符，2026-12-13 r1284A 本轮实拉；逐串命中 `The model only sees correct traces, never its own attempts` / `it has not learned how to recover from it` / `one number for the whole answer instead of one per token` / `samples several answers, scores them all`；全库 `curriculum` / `post-training` 0 命中）
- **★只喂正确轨迹＝学不会纠错**：SFT 只看更强模型留下的完整轨迹（每次工具调用与结果），原文写明 `When it makes a mistake while solving a task, it has not learned how to recover from it`。→ 判据：**只写"标准动作"的 SKILL 不完整，必须写失败模式与恢复路径**；否则执行者一遇偏差就无解。
- **★反馈粒度决定练习量**：蒸馏每 token 给一个值（dense），样本需求少；RL 整条答案只给一个分（sparse），所以 `the model needs many attempts to learn`。→ 判据：**能给逐步判据的技能，比只给"做好/做对"的技能省数倍练习**；只写成败的技能等于逼人盲试。
- **★没有老师也能学，前提是可判分**：RL 用"能判断答案对不对"的评分函数替代老师；再往上是给有状态、多轮、能验证最终结果的环境（跑测试）。→ 判据：**自学的门槛是"可判定"，不是"有专家"**；写技能时先把判定条件钉死。
- **★组内比较取代外部评审**：GRPO 对同一 prompt `samples several answers, scores them all`，只提高高于组均值的那些，不必另训评审模型。→ 判据：**同一任务多方案横向比，比请一个裁判更省**；基准是组内均值而非绝对线。
- **★多轮一开，最慢的是采样**：episode 比单次回答长，生成 rollout 成为训练瓶颈。→ 判据：**多轮技能的迭代成本按轮数乘**，先跑顺单轮再扩多轮。
- **与既有条分工**：本技能既有条管 description 触发出词、frontmatter 字段与 eval 协议；本条补**学习信号粒度与纠错样本的取材规则**，重叠约 20%，独有增量 >75%。→ **提升层**：工作流（技能取材：示范＋失败＋恢复＋判据四件套）／可复用 Skill（失败-恢复模式库）。触发词：correct traces only、recover from it、dense vs sparse reward、GRPO group average、rollout bottleneck、curriculum。
## r1284B-1 · 技能清单吃的是 1% 上下文的描述预算：超预算从最少调用的技能开始丢描述（来源：Claude Code 官方《Extend Claude with skills》`docs.claude.com/en/docs/claude-code/skills`，400,972 字符，2026-12-13 r1284B 本轮实拉；逐串命中 `The budget scales at 1% of the model's context window` / `drops descriptions starting with the skills you invoke least` / `Enterprise over personal, and personal over project` / `your skill replaces the built-in command, but not its aliases`；全库 `skill-doctor` 0 命中）
- **★description 不是免费的：预算按上下文窗口的 1% 算**：姓名全保留，描述按预算裁，`The budget scales at 1% of the model's context window`。→ 判据：**触发词堆到几百个不等于更容易命中**；先算总清单字符，超了就是有一批技能的描述在裸奔。
- **★超预算的丢弃顺序是"最少调用优先"**：`drops descriptions starting with the skills you invoke least`，常用的保住全文。→ 判据：**低频技能的触发词最先消失**，于是更低频、更死循环；要么压短描述，要么把入口收进少数高频技能。
- **★同名技能按来源定胜负**：`Enterprise over personal, and personal over project`；项目技能可以顶掉内置命令，但顶不掉它的别名（`your skill replaces the built-in command, but not its aliases`）。→ 判据：**命名要避开内置命令与别名**，否则出现"主名是我的、别名还是旧的"的半接管。
- **★描述要写"何时用"，不是"能做什么"**：官方把描述定位成匹配关键词的来源，裁掉描述即裁掉匹配能力。→ 判据：**每条描述都要能被一句话说出触发场景**，形容词与内部术语对匹配无贡献。
- **与既有条分工**：本技能 `r1284A-3` 管学习信号粒度、`r1.508` 那条管命令名清洗与撞名让位；本条补**描述预算的数值与丢弃顺序、同名优先级与别名不覆盖**，重叠约 25%，独有增量 >70%。→ **提升层**：工作流（技能清单预算核算与裁剪）／可复用 Skill（描述写法与命名避让清单）。触发词：1% context window、least-invoked descriptions dropped、enterprise over personal、aliases still bundled、description budget。
## r1284C-1 · description 有 1,536 字符硬顶，when_to_use 也计入，尖括号会被转义（来源：Claude Code 官方《Extend Claude with skills》`docs.claude.com/en/docs/claude-code/skills` 400,972 字符，2026-12-13 r1284C 本轮重拉；逐串命中 `counts toward the 1,536-character cap` / `Angle brackets in the text show as < and >` / `Appended to description in the skill listing`；全库 `1,536` 0 命中）
- **★描述总长有硬顶 1,536 字符**：`when_to_use` 追加到 description 后一起 `counts toward the 1,536-character cap`。→ 判据：**触发词串不是越长越好**；先把"何时用"写清，再算总字符，超顶的部分等于没写。
- **★描述里不要出现尖括号**：官方明说文本里的尖括号会显示成 `&lt;` `&gt;` 转义。→ 判据：**写 `<repo>`、`<file>` 这类占位符会污染描述**；参数示例改写 `[repo]` 或自然语言。
- **★"何时用"与"能做什么"分两栏放**：description 讲能力，when_to_use 讲触发场景（触发短语、示例请求）。→ 判据：**匹配靠场景词，不靠能力词**；两条混写会让描述既长又难命中。
- **与既有条分工**：本技能 `r1284B-1` 管 1% 上下文预算与丢弃顺序、`r1233B-2` 管 ≤160 字的极简描述写法；本条补**1,536 字符的字段级硬顶、when_to_use 计入、尖括号转义**，重叠约 30%，独有增量 >65%。→ **提升层**：工作流（描述字段核算）／可复用 Skill（描述模板：能力句 + 场景句）。触发词：1,536-character cap、when_to_use、angle brackets escaped、description budget。
## r1285B-1 · 描述触发要拿 20 条正负样本实测：spec 硬顶 1024 字符，简单任务本来就不该触发（来源：agentskills.io `skill-creation/optimizing-descriptions.md` 13,719 字符，2026-12-13 r1285B 首次拉到该站；逐串命中 `Aim for about 20 queries` / `hard limit of 1024 characters` / `only consult skills for tasks that require knowledge` / `even if they don't explicitly mention`；全库 `should_trigger` 0 命中）
- **★描述能不能触发，靠一组带标签的实测题判定**：`Aim for about 20 queries`，8–10 条应触发、8–10 条不应触发；应触发的要跨"措辞（正式/口语/错字）""明说程度（点名领域 vs 只描述需求）""细节量与步数"三轴分布。→ 判据：**凭感觉写描述等于没测**；描述改一次就重跑这 20 条。
- **★description 硬顶按客户端取更严的 1024**：Agent Skills spec 写 `hard limit of 1024 characters`，Claude Code 侧是 1,536；同一份描述要按更严的那个写。→ 判据：**多端分发取交集**，别按某个客户端放宽。
- **★简单一步任务本来就不会触发，这是设计不是 bug**：`agents typically only consult skills for tasks that require knowledge or capabilities beyond what they can handle alone`。→ 判据：**拿"读这个 PDF"测触发会说描述失灵**；测试题要选"模型单独做会做错"的那类。
- **★描述要"往前推"而不是"守边界"**：主动列适用场景，包括用户没点名领域的说法（"even if they don't explicitly mention 'CSV'"）。→ 判据：**触发率低先加场景句**，不是加关键词堆。
- **与 `r1284B-1`/`r1284C-1` 分工**：那两条管预算与字段硬顶（1%/1,536）；本条管**触发准确率的实测方法与 1024 下限**，重叠约 30%，独有增量 >65%。→ **提升层**：工作流（描述回归测试）／可复用 Skill（20 条 eval 模板）。触发词：should_trigger、trigger eval queries、1024 characters、pushy description。

## r1290B-2 · 远端提供的技能只剩内容：执行特性全部失效（来源：code.claude.com `docs/en/skills.md` §Skills from MCP servers / Skill features that don't apply，111,582 字符，2026-12-13 r1290B 重拉判据；逐串命中 `MCP resources` / `they don't run` / `aren't attached` / `aren't substituted`；全库四串均 0）
- **★同叫 SKILL.md，来源决定能力边界**：MCP 服务器把技能作为 `MCP resources` 提供，Claude 读的是服务端给的内容；因此本地技能的这些特性**不适用**：frontmatter 的 `allowed-tools`、`disallowed-tools`、`hooks`、`model`、`effort`、`context`、`agent`、`background`、`shell`、`paths`、`metadata` 被忽略。→ 判据：**远程技能不能声明权限，也不能声明运行环境**——写在这些字段里的约束到了远端等于没写。
- **★三类"执行占位"到远端全部空转**：`` !`命令` `` 不执行（`they don't run`）、`@` 引用不附带文件（`aren't attached`）、`${CLAUDE_PROJECT_DIR}` 与 `${CLAUDE_SESSION_ID}` 不做替换（`aren't substituted`）。→ 判据：**移植到远端的技能必须自包含**——凡是靠"现场读文件/现场跑命令/现场取路径"的内容，要在文本里写死或改成对话内索取。
- **★可移植写法：内容型与执行型分两包**：内容型（约定、清单、模板、判定标准）天然可远端分发；执行型（跑命令、读仓库、写文件）只能留本地技能。→ 判据：**同一套方法论拆成"知识包 + 执行包"**，知识包给远端/共享，执行包留本机，别指望一份文件两头通吃。
- **与既有条分工**：`wb-skill-authoring` 既有条管**frontmatter 六字段可移植性与越界字段硬报错**、`skills-security-check` 管**安装前扫描**；本条管**执行特性在远端全部失效这一整类边界**，重叠约 30%、独有增量 >65%。→ **提升层**：可复用 Skill（远端/本地双包拆分）／工作流（分发前自检：有没有 `!`、`@`、路径变量）。触发词：MCP-provided skills、features that don't apply、`!` 命令不执行、`@` 不附带、${CLAUDE_PROJECT_DIR}、知识包与执行包。

## r1294A-1 · 写给代理看的文档：两种载荷、信息层级阶梯、完成判据的清晰与要求、引导词与否定陷阱（来源：GitHub `mattpocock/skills`·`skills/productivity/writing-for-agents/SKILL.md`（SHA a37608da），2026-12-13 r1294A 经 GitHub contents API 实拉；逐串命中 `Every document and pointer you add spends one of two budgets` / `Context load` / `Cognitive load` / `the human is the index` / `information hierarchy, a ladder ranked by how immediately the agent needs the material` / `Progressive disclosure is the move down the ladder` / `premature completion` / `sharpen the bound first` / `Hiding only works across a real context boundary` / `Leading words` / `steering by prohibition drags the forbidden behaviour into context` / `no-op`）
（正文已下沉至 `references/knowledge-base.md`）
## r1300A · 用户修正沉淀成规则：五信号 / 三档层级 / 检查优先（1 点，正文在 references/knowledge-base.md）

## r1303B-4 · （全文已下沉 references/knowledge-base.md 同名小节，r1446B 正文预算下沉）

## r1306A-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1444A 正文预算下沉）
## r1348B-5 · 技能索引发差量不发重建（全文已下沉 `references/knowledge-base.md` 同名小节）

## r1409A-1 · 技能库更新：单文件保留支撑文件、目录整体替换、支撑文件计入版本（全文见 `references/r1409A-1_技能库部分更新与版本校验.md`，本行仅留路由）
## r1440C-3 · 技能"写好了"不等于"用上了、有用了"：先证被加载，再证有增益（来源：arXiv 2612.27668《Governing an AI-Built Evaluation: audit-xls》，2026-12-17 提交，13 阶段协议、36 次运行 18 对配对，2026-12-19 r1440C 实拉；逐串判重 `审计型基准` 0 · `变异测试的评分器` 0 · `13 阶段` 0）
- **★最常见的"技能无效"其实是没被加载**：客户端一个选项把该技能从每次请求里静默移除，前面所有评测都在测"没装技能"。→ 判据：技能上线前先打一条**加载断言**（日志/回执里能看到它被选中），再谈效果。
- **★配对实测可以是"零增益、更贵"**：同一提示、开/关技能各 18 次，检出与定位两边都到顶，结构化诊断反而 15/18 < 18/18，单次 API 成本 **+25.2%**、耗时 **+14.0%**。作者据此判定"继续优化不值得"——**技能不是越多越好，先证增益再迭代**。
- **★评测系统本身要独立造**：真值 oracle 独立实现、评分器做变异测试、沙箱设预算上限；分上下文复核 + 模拟运行资格认证各抓到过前一层漏掉的缺陷。**提升层**：工作流（技能验收）/ 工具（加载断言与独立 oracle）。触发词：加载断言、零增益更贵、变异测试评分器、13 阶段协议。

## r1444A-3 · 自改进要"双层嵌套 + 可见反馈/封存留出分离"，改进阈值必须显著高于测量噪声（来源：arXiv 2612.29132《Recurva: Explicit Recursive Self-Improvement via Nested Loops》，2026-12-17 提交，Harness² 双层案例，2026-12-19 r1444A 实拉；逐串判重 `Recurva` 0 · `封存留出` 0 · `2612.29132` 0）
- **协议**：内层跑一个自足的自改进环，外层优化"改进机制本身"，且内层只能用可见反馈 X、评估只用封存留出 Y——两者物理隔离，否则"改得更快"与"变得更好"分不开。
- **可诊断的负结果**：CyberGym 复现率 28.47%→42.87%，但在无客观在线反馈、基线余量小的 Harvey LAB 上无显著增益；A/B 显示筛选阈值落在测量噪声内、内层更新过拟合可见反馈而不泛化——**阈值落在噪声里就等于没设阈值**。
- **落到技能库**：每次改 SKILL.md 的"改进"要先声明阈值与噪声带（同内容重跑 3 次的波动幅度），提升小于噪声带即记为"未证明改进"；留出集（历史真实任务）不得参与改写决策。

## r1446B-2 · （全文已下沉至 references/knowledge-base.md 同名小节，r1475A）

## r1458A-2 · 失败只能"提议修改"，不能"授权合并"：技能库改动要在隔离副本上回放五类用例才准入（来源：arXiv 2612.13341《EvoSkillQA: Failure-Driven, Regression-Gated Evolution of Web Question Answering Skill Libraries》2026-12-08；2026-12-19 r1458A 实拉 abs；逐串判重 `2612.13341` 0 · `regression-gated` 0 · `回放准入` 0 · `候选库版本` 0）
- **★核心分离**：一次失败**可以触发变更提案**，但**不能授权准入**。技能库是共享状态，任何"被接受的编辑"都会波及历史行为与相邻技能，所以准入必须是独立的第二道门。
- **★三阶段**：失败观察 → 候选构造 → 变更准入。局部修复产出**类型化约束**（必须做什么 / 禁止做什么两类），证据积累够了才升级为**结构性提案**。
- **★准入方式**：每个改动先在**隔离的候选库版本**里实例化，然后回放五类用例——**目标用例、同族未见过用例（触发族的留出成员）、历史用例、聚类相邻用例、通用用例**；结构性提案另加覆盖度检查。只有全过才提交。
- **★实测（135 个技能 / 1,275,341 条真实查询；120 个配对修复任务 × 3 seeds）**：只改目标用例的"整篇重写"修触发更凶（96.67% vs 94.72%），但 EvoSkillQA 把**整体回放通过率 88.35%→94.05%**、**历史回归 10.58%→5.10%**；400 条人工评审冻结集通过率 **82%→94%**、幻觉 **5%→1.75%**；2 万条时间隔离机器审计 **85.80%→90.22%**；固定 160 事件流上"回放门控" **93.08%** vs 无门控 **88.08%**。
- **★判据**：① 修一个失败样例时，先问"这条改动会不会打坏同族的其他样例"，只测触发样例是自欺；② 技能改动必须留**候选版本**，能一键回到上一版；③ 用"整体回放通过率 + 历史回归率"两个指标验收，单看触发修复率会奖励过拟合。

## r1460C-1 · 91.8% 的公开 SKILL.md 至少有一处缺陷，且主因是"打包"不是"攻击"：路由元数据弱、正文臃肿不可执行、资源摆放乱（来源：arXiv 2608.08453《What Keeps Agent Skills from Being Reusable? Evidence from 138K SKILL.md Files》，2026-08；2026-12-19 r1460C 实拉 abs；逐串判重 `2608.08453` 0 · `138K` 0 · `路由元数据` 0，最近邻是"description 写法"旧条，本文增量＝全量缺陷分布 + 2 万技能路由压力测试）
- **★规模与结论**：**138,133 份**公开 SKILL.md、**20,556 个仓库**，按官方规范与最佳实践建两级缺陷分类；**91.8% 至少命中 1 类缺陷**（宽/严阈值下 88.8–94.6% 稳定）。**主因不是投毒或花招，而是普通打包问题**：**路由元数据弱**、**正文臃肿或不可执行**、**资源组织差**。
- **★路由缺陷有功能后果**：对 **20,000 个技能**做确定性路由压力测试——**路由元数据合格的技能，从启动描述里被检索到的可靠性显著更高**。也就是说"description 写不好"不是审美问题，是**该技能根本不会被想起**。
- **★来源差异值得记住**：**懂规范的技能缺陷更少**；**AI 标记生成的技能在安全性与可移植性上问题更多**——AI 批量产技能要额外过安全与移植检查，别把"能跑"当"能用"。
- **★可用工作流（作者实测的四段）**：**规范感知提示 → 轻量 lint → 自动修复 → 安全闸门**。落地到本仓：新增/改动技能后跑一次自检——① description 是否写清"何时用/何时不用"；② 正文每条是否可直接执行（删背景铺垫）；③ 引用资源是否分 `references/`、`scripts/`、`assets/` 摆放；④ 是否有可被外部内容触发的执行路径。
- **提升层：可复用 Skill（技能包四查）/ 工作流（生成后 lint → 修复 → 安全闸门）**。触发词：SKILL.md 缺陷、路由元数据、可复用性、打包质量、AI 生成技能。

## r1463C-1 · 技能"可用"不等于"被用"：只有 44.5% 会去翻资源、9.2% 会真跑，验收要量发现-理解-执行三段（来源：arXiv 2612.01715《From Availability to Utility: Auditing Skill Uptake and Conversion in LLM Agents》，2026-12-01，87 任务 × 4 个模型家族，348 组配对（2,088 次主跑）+ 1,044 次诊断跑；2026-12-19 r1463C 实拉 abs；逐串判重 `2612.01715` 0 · `skill uptake` 0 · `技能采用` 0）

- **★主数字**：技能从"不在"到"在"，通过率 **32.2% → 42.0%**（+9.8），但 **77.0%** 的配对毫无变化；有 57 次 fail→pass，也有 **23 次回归**；分模型增益 **3.4–21.8 个百分点**，只有 Claude 的模型特异提升达到统计显著。
- **★瓶颈在采用，不在供给**：带技能单元里只有 **44.5%** 去查看技能资源、**43.4%** 真的读了文档、**9.2%** 执行了其中代码。发现（找得到）与转换（读懂并落成动作）**两段都卡**。
- **用法**：技能验收别只看"加载成功/命中率"，要三段计数——① 发现：模型有没有主动看这条技能；② 阅读：有没有读到关键段（不是只读描述）；③ 执行：有没有按里面的步骤/代码做。三段任一为 0，改的都是技能入口与措辞，不是能力。
- **边界**：87 任务偏短程、单技能；组合场景的采用率只会更低，别把这里的 +9.8 当上限。

**提升层：可复用 Skill（技能验收三段计数）+ 工作流（技能改动前后各测一次采用率）**｜触发词：技能采用率、发现-阅读-执行、技能验收、uptake

## r1464A-4 · 以错误类别为技能修订单位：一类错误一个细粒度技能，避免混修互扰（来源：arXiv 2611.37670《SkillACE: Fine-Grained Agent Skill Evolution via an Adaptive Error Taxonomy》，2026-11-27，四个 agentic 基准 + 跨模型迁移；2026-12-20 r1464A 实拉 abs；逐串判重 `2611.37670` 0 · `SkillACE` 0 · `误差分类` 0）
（正文已下沉至 `references/knowledge-base.md`）

## r1464C-3 · 工具描述是选错工具的瓶颈：按触发场景/取值范围/返回与失败/区分句四件套改写，150+ 候选下降退化 29.23%（来源：arXiv 2602.20426《Learning to Rewrite Tool Descriptions for Reliable LLM-Agent Tool Use》，2026-04-29 v2，StableToolBench + 跨域迁移；2026-12-20 r1464C 实拉 abs；逐串判重 `2602.20426` 0 · `Trace-Free` 0 · `工具描述` 215 处均为泛述命名，无改写四件套）
（正文已下沉至 `references/knowledge-base.md`）

## r1467A-3 · 同型任务把编排编译成预制件：归纳期做一次，测试期只选与填槽（来源：arXiv 2612.07398《SkillRSI》，2026-12-20 实拉 abs 摘要）
- **★同型任务反复做时，"编排"应该编译一次而不是每次重来**：观察是同一任务类型的成功执行**组合高度一致**，所以组合可以放到**归纳期**做一次，产出 **prefab（预制件）= 槽位化的任务级流程 + 对轨迹验证过的规则**；测试期只做"选匹配的 prefab + 填槽"，不再重新规划编排。
- **数字与边界**：ALFWorld / ScienceWorld / WebShop / MedCalc-Bench 四个基准、DeepSeek-V3.2 下全设置优于既有方法，且交互步数少于最强基线；用更强调出的 prefab 可被更小模型直接复用（**跨模型蒸馏**），等于把编排成本摊薄到多次执行。
- **★复用前先判"够不够格固化"**：①同一任务类型重复 **≥3 次**才值得；②产物必须是槽位化流程 + 经轨迹校验的规则，不是自然语言教程；③选中成本必须低于重新编译成本（能一句话命中）；④规则凭空写会把错误固化——没被轨迹验证过的规则不进 prefab。
- **反例**：一次性任务、跨类型混合任务不要预制，否则预制件退化成误配模板；把"上次怎么做的"直接抄成固定流程，等于把偶然步骤制度化。
- **提升层**：可复用 Skill（预制件结构）/ 工作流（归纳期编译 + 测试期填充）/ 模型（prefab 跨模型迁移，不动主干）。触发词：预制件 prefab、槽位化流程、归纳期编译、技能级自改进、强到弱蒸馏、够不够格固化。

## r1470A-2 · 技能即服务单元：元数据与预算打包
- **★技能不是"文档"，是带运行约束的"服务单元"**：SkillSelect-Serve 主张把技能画像成结构化 `Skill Service`——除功能外必须暴露 **input-output 假设、工具依赖、上下文成本（context cost）、风险元数据（risk metadata）**；任务侧则转成结构化需求对象，再做匹配。→ 判据：每个技能头部除了"能干什么"，至少补三行：`需要什么工具` / `大概吃多少上下文` / `出错代价多大`；缺这三项的技能无法被负责任地自动选择。
- **★固定 Top-k 会撞墙，而且撞得很早**：在 **35,353** 个技能的注册表上，**未加约束的 Top-5 推荐只有 9.1% 的任务能塞进现实的 4,000 token 上下文**。→ 判据：按相关性取前 k 个再拼上下文，是"必然超预算"的做法；必须先算预算再选，不是选完再截断。
- **★加约束后几乎不损失命中，却修好交付性**：约束投影（token 预算 + 聚合风险 + 工具可用性）把**可交付率恢复到 100%**，命中率只掉 **1.14 个点**；同时把风险暴露**减半**，并**消除工具无关推荐带来的 44–81% 工具违规率**；在同样"三个服务"的预算下命中率由 **0.8864 提升到 0.9091**（对比固定 Top-3）。→ 判据：选技能的正确顺序是"先过三道硬约束（预算/风险/工具），再在可行集里排相关性"；反过来做再截断，会把"能用的"截掉、留下"违规的"。
- **★只需部署可观测特征**：整套排序与打包只用运行时可观测的特征，不依赖训练标签。→ 判据：个人使用可以直接用"技能体积 + 声明工具 + 风险等级"三列手算预算，不必建模。
- **判重**：`2607.00011` 0 · `SkillSelect` 仅 1 处（Strands 的选择准确性评测，讲"判选得对不对"，本条讲**元数据字段与预算打包算法**，增量 >60%）；`risk metadata` 0。**提升层**：工具（技能元数据 schema）／可复用 Skill（预算打包清单）。**触发词**：技能服务单元、上下文成本、风险元数据、预算投影、9.1%、44–81% 工具违规。

## r1471C-3 · 过程逻辑出文档：技能拆成可编辑程序+描述性知识（全文已下沉至 references/knowledge-base.md 同名小节，r1488D 正文预算下沉）

## r1474B-1 · （全文已下沉至 references/knowledge-base.md 同名小节，r1475A）

## r1475C-3 · （全文已下沉至 references/knowledge-base.md 同名小节，r1476A）

## r1476A-2 · 没有语料也能造技能：从一句任务描述出发，先推任务规格、再自造或找数据、最后闭环反思改稿，四个域平均 +10.8（来源：arXiv 2609.38593《Prompt2Skill: Unsupervised Skill Optimization From Natural Language Instructions》，2026-09 提交；2026-12-20 r1476A 实拉摘要；逐串判重 `2609.38593` 0 · `Prompt2Skill` 0） · （全文已下沉至 references/knowledge-base.md 同名小节，r1476A-2）

## r1476C-3 · 没有标准答案时也能进化技能，但要拆成两步：批评质量决定"改得对不对"，验证环节决定"留不留"；后者才是瓶颈（来源：arXiv 2612.13587《Reference-Free Skill-Based Self-Evolution for Professional Work》，2026-12 提交；2026-12-20 r1476C 实拉摘要；与既有 SkillOpt 条目重叠约 45%，保留 reference-free 与两步拆分增量）

- **原文戳的假设**：现有"技能自演化"方法都依赖**外部验证器**判定哪条轨迹成功、哪条失败。但大量真实职业任务的成功是**定性的、隐含的、难以验证的**，这个假设直接失效。
- **SkillOpt-GDP 的做法**：**完全无参考**——用 LLM 自己批评轨迹、生成技能、并**验证拟议更新**，不用 ground-truth 也不用 rubric。结果：GDPval 上加权 rubric 分**最高 +5.0 绝对分**；学到的技能**迁移到没见过的 JobBench 任务**仍 **+4.3**。作者另建 **GDPJudgeBench** 诊断benchmark，发现：**批评质量决定候选技能更新有没有用**，**验证环节决定更新是否被正确保留**，并明确把 **LLM 自我验证**列为可扩展自演化的**关键瓶颈**。
- **判据（没有标准答案还要改自己的技能/流程时）**：① 把"**改什么**"与"**留不留**"分成两个独立步骤，别在同一次思考里既提改动又拍板保留；② 批评要具体到"哪一步、哪句输出、错在哪类失败"，笼统评"整体还行/不太好"不产生可用更新；③ 保留判据要**独立再评一次**，且优先看"这条改动是否解释了已知的失败案例"；④ 承认自我验证是短板：重要改动加一次**外部信号**（用户反馈、真实任务结果、他人复核），纯自评只用于低风险流程；⑤ 迁移性要测——把技能用到**没见过的任务**上，掉分说明它只记住了原任务的表面特征。
- **边界**：GDPval / JobBench 是职业任务基准，+5.0 / +4.3 为绝对分提升，任务域不同不可直接套用；无参考不等于无成本，自我批评调用次数会增加。
- **提升层**：可复用 Skill（改动-保留两段式）／工作流（无真值场景下的验证补位）。

## r1477C-3 · 把理论写成技能的五步：规则原子化→语义合并→机制抽象→单一事实源→分层披露（来源：arXiv 2609.15188《MUSE: A Theory-Harnessed Story Engine for Vibe Narrativizing》，2026-09 提交；2026-12-20 r1477C 实拉摘要；判重 `rule atomization`/`layered disclosure`/`规则原子化` 全库 0）

- **★五步是"把一套理论变成可执行规则"的通用工序**（原文用 Robert McKee 的故事理论做示范）：① **规则原子化**（一条规则只说一件事）② **语义合并**（同义/近义规则并成一条，去掉重复表述）③ **机制抽象**（把具体例子背后的因果抽出来，写成可迁移的机制句）④ **单一事实源**（同一约束只在一处定义，别处引用）⑤ **分层披露**（按需要逐步展开，不是一次倒完）。→ 判据：技能文件里一条规则塞了三个条件、两处重复定义同一约束，就是没做①②④。
- **★典型例子负责"判边界"**：原文说典型例子用来澄清**依赖语境与审美目的**的判断——凡是靠"看情况"的规则，必须配 1 个正例 + 1 个会被误判的反例，否则规则不可执行。
- **★中间交付物承载决策**：harness 把故事决策保存在设计、角色、场景、修订四个中间产物里，后面每一步都读前面的产物而不是重述。→ 判据：多步任务要落**中间产物**，不要靠"记得前面说过什么"。
- **★效果（论文自述，未独立复核）**：四个基座模型上 WritingBench **+1.1~6.2 分**，是同类多阶段系统里唯一全面涨的；LongStoryEval 在其中三个模型上涨 **10 分以上**；消融显示**结构设计贡献最大**，人物线带来"声音"层面的效果，修订环节再加一层。
- **边界**：指标是故事写作，但五步工序与写作域无关；本库用它写技能文件，比用它写小说价值大。
- **提升层**：可复用 Skill（技能文件编写工序）／工作流（中间产物承载决策）。

## r1479A-1 · Skill 的价值三段式：给模型不知道的信息 + 排成顺序步骤 + 每步在本环境能执行；留一消融显示只有 procedure 改变行动路径（来源：arXiv 2612.12725《What Makes an Agent Skill Effective?》，Claude Haiku 4.5 / Sonnet 5 在 Claude Code 内、12 个 SWE-bench Lite issue + 12 个注入 QuixBugs 的自建仓、1,728 次全记录运行，2026-12-20 r1479A 实拉摘要；逐串判重 `2612.12725` 0 · `leave-one-out ablation` 0 · `skill component` 0）
- **★核心判据**：整份 skill 把解决率 **30.6%→88.9%**（Haiku）、**80.6%→100%**（Sonnet），机理是**直接把 agent 指到要改的文件**（弱模型带 skill 胜强模型不带）；但 issue 本身已点名受影响包时 skill **无可测效果** → 只写模型猜不到的，别复述任务里已有的。
- 单段删除对通过率影响 **≤6.9 点**（12 任务分辨不出），换轨迹指标才分开：删 procedure 使"首次编辑命中目标文件"**延迟最多（p<0.001）**——procedure 是把"定位到缺陷"变成"动手修"的那一步。**自检三问**：这条信息模型原本知道吗？排成第 1→2 步了吗？每步在当前环境（工具/权限/路径）能执行吗？有一否就别放进正文。全文 `references/r1479A-1_Skill四段留一消融.md`
- **提升层**：可复用 Skill / 工作流

## r1483A-3 · 技能要"测量门控"地长：修正是可重放任务、一次只加一条、净增益且无任务变差才留（来源：arXiv 2610.14216《Cortex: Measurement-Gated Evolution and Pruning of Coding-Agent Skills and Rules》，2026-10 提交，Claude Haiku 4.5 实测；2026-12-20 r1483A 实拉 abs；双键判重 `measurement-gated` 0 · `Cortex` 0 · `net gain` 0）
- **★harness 三件**：项目文件 / 按需打开的 skill / 读匹配文件就自动加载的 rule；开发者每次纠正都往里加，但"成功一次"不算证据——同一 agent 这次过、下次可能挂。
- **★加入流程**：把会话里的修正存成**可重放任务** → 找出反复出现的修正 → **一次只写一条** skill 或 rule → 有/无各跑多次，**净收益为正且没有任何任务明显变差**才保留。
- **★删除也走同一套**：旧文本先跑对照再删；**从未被 agent 读到的文本不加也不删**（不许凭感觉增删）。
- **★投放方式决定收益**：自动加载的 rule 干了大部分活；skill 只在"随该任务会读到的文件一起提供"时有用；**每轮都提供的 skill 很少被用**。
- **判据**：每加一条先写清"替代哪次重复修正 / 对照怎么跑 / 允许的最大劣化"，三项缺一不入库。**提升层**：工具（技能治理）／工作流。

## r1484A-1 · 技能合并别整篇糅：保留主技能骨架，只把差异行为按"适用条件"选择性激活（来源：arXiv 2611.36142《History-Based Behavior Transfer》）

- **来源**：arXiv 2611.36142，2026-12 提交，2026-12-20 r1484A 实拉 abs；逐串判重 `2611.36142` 0 · `History-Based Behavior Transfer` 0 · `行为迁移` 仅 wb-execute-discipline 泛提 · `适用条件` 4 处均非"条件-行为对"口径。
- **★两个优化过的技能合并，直接糅会踩三个坑**：指令冲突、行为粒度不匹配、上下文无关的行为搬运（某个技能里"先列三个方案"的好行为被搬到不需要方案的场景就成噪声）。
- **★做法（四步）**：① 从候选技能里选**一个主技能**立骨架；② 把其余技能与主技能的**行为差异单独抽出来**；③ 把每条差异挂回它自己优化史里的**收益/回归证据**；④ 对比正反效果，为每条行为推出**显式适用条件**，以「条件-行为对」形式写进主技能，按条件选择性激活。
- **判据**：合并两条经验时，先问"这条在什么条件下才该生效"，答不出条件就说明它只是主技能默认行为的一部分，不要单列；答得出就写成 `当 <条件> 时 <行为>`，并附上它在原技能里带来过什么收益或回归。**提升层**：可复用 Skill（条件化合并）/ 工作流（多版技能收敛）。

## r1486C-1 · 技能库的系统性浪费有实测分布：26.4% 没写路由描述、正文六成不可执行、引用文件一次注入上万 token（SA · 2026-12-20 实拉；全文 `references/r1486C_SkillReducer_技能瘦身两段式.md`）

- **★先量化再改**：55,315 个公开技能的大样本实测——26.4% 完全没有路由描述（模型不知道何时该用它），正文超过 60% 是"背景/说明"而非可执行规则，引用文件单次调用可注入数万 token。
- **两段式做法**：① 路由层——压缩冗长描述，缺描述的用对抗式差分调试（把描述当被逼近的补丁，反复删改看路由命中是否掉）生成；② 正文层——先按类型分类，再把"可执行核心规则"与"补充材料"用渐进披露拆开，补充材料按需加载；改完做忠实性校验（改后的规则是否仍与原意等价）+ 自纠循环。
- **对我们的直接用法**：本库 140 个技能贴 500 行上限、KB 极巨，正是这个分布的样本。每条规则问一句"这是可执行指令还是背景说明"，背景下沉到 references，SKILL.md 只留能照做的句子；frontmatter 的 description 必须写"何时用"而不只是"是什么"。
- **提升层**：可复用 Skill（技能写作与瘦身）；与 r1484C 过度工程量化分工：那条管"要不要加抽象"，本条管"已写的字该不该在这层"。
- 来源：arXiv 2603.29919《SkillReducer: Optimizing LLM Agent Skills for Token Efficiency》摘要实拉（2026-12-20）。判重：`SkillReducer` 0 · `路由描述` 0，四态=增。

## r1488C-2 · 指令强度按"脆弱度"校准：灵活处讲为什么、脆弱处写死命令；多方案只给一个默认 + 逃生口（SA · 2026-12-20 实拉；全文 `references/r1488C_指令强度校准与Gotchas.md`）
- **官方把这条写成 "Match specificity to fragility"**：多路都对、任务容得下变化时**给自由 + 解释 why**（agent 理解目的后能在上下文里做更好判断）；操作脆弱、必须固定顺序时**写死**——逐字示范 `Run exactly this sequence` / `Do not modify the command or add additional flags.`
- **★同一份技能里要分段校准**：不是整篇都硬或都软，按每段自己的脆弱度决定。
- **★给默认，不给菜单**：逐字 "pick a default and mention alternatives briefly rather than presenting them as equal options"；反例是把 pypdf / pdfplumber / PyMuPDF / pdf2image 并列丢给 agent。
- **★读轨迹诊断三类病因**：指令太模糊（agent 反复试几种做法才成功）／指令不适用当前任务（agent 照样照做）／选项太多没默认。看到这三种行为就先改指令，别怪模型。
- **判重**：`fragility` 2 处（非本节口径）、`defaults, not menus` 1 处（弱）；与既有"description 触发词"条互补（那条管被不被激活，本条管激活后写多硬）。**提升层**：可复用 Skill（写作校准表）。

## r1488D-1 · 验证出口要独立成文件：每条检查＝命令＋「什么算通过」＋严重度＋何时跑，且禁止 LLM 当判官（来源：GitHub `muratcankoylan/BACKPRESSURE` SHA `eb84a13`，README 9,246B / SKILL.md 4,187B / BACKPRESSURE.md 2,111B，2026-12-23 经 GitHub MCP 实拉；逐串命中 `how to know they are wrong` / `Mixing verification checks into agent instructions buries them` / `Deterministic over probabilistic` / `Soft enforcement is not enforcement` / `No LLM-as-judge checks` / `Max 15-20 checks total`；全文 `references/r1488D_验证出口BACKPRESSURE.md`）

- **★三类关注点分文件**：`AGENTS.md`/`CLAUDE.md` 管"该怎么干"、`SKILL.md` 管"某能力怎么用"、验证文件管"怎么知道自己错了"——混进指令里会被埋掉（逐字 `buries them`），单列才把"我们凭什么判定它对了"写成显式合同。
- **每条检查五字段**：`<命令> — <什么算通过>` + `severity: blocking|warning` + `when: after-every-change|before-commit|on-demand` + `notes: 为什么存在`；命令必须能从项目根复制执行、不得虚构，单文件 15–20 条封顶；节序 Build→Types→Tests→Lint→Architecture→Contracts→Performance→Custom（原文 SKILL.md 把 Lint 写在 Tests 前，两处不一致，以 README 表格为准）。
- **★三条铁律**：确定性优先（同一输入同一结果，"检查要有观点就不是检查"）；blocking 必须真拦（`Soft enforcement is not enforcement`）；起步只用现成的——已有 test/lint/typecheck 就是检查，不新建基建。
- **★按事故长大**：只在"发生了没被抓住的错误"时加一条，文件靠事故生长不靠事前设计；`Contracts` 节放 learning tests（对读不到源码的外部 API/SDK/CLI 写断言，升依赖重跑）。人审设计、机器审正确性。
- **与反合理化表成对**：反合理化表（r698A）管"别找借口"，验证出口管"做完的证据是什么"——只前者把纪律写成口号，只后者漏掉绕过路径。**落地判据**：本库技能若产出可机械判定物，正文加 `## 验证出口`，列 3–6 条真能跑的命令（如 `python3 _tools/audit_skill_budget.py`、`python3 _tools/skill_gap_audit.py --full`），不写"确认无误"。**提升层**：可复用 Skill（自检契约）/ 工作流（改完即跑 blocking）。

## r1490B-1 · 发布物必须是"刚被 eval 跑过的那一份副本"：测试对象与发布对象同一份（来源：`Leonxlnx/cinetic` v3.0.0 'motion design skill for coding agents'，`README.md` SHA `1a61ba4c23b1` + `skills/cinetic-studio`，2026-12-20 r1490B 经 GitHub MCP 实拉；全库 `--pack` 0、`决策索引` 1 处为异义、`pace.json` 0）
- **★三层交付同源**：同一个文件夹既是技能源目录、也是 ZIP、也是 `.skill` 单文件包，`Keep the folder name and contents intact`——不要为发布另存一份。
- **★eval 在隔离副本上跑、打包打已测副本**：`python evals/studio.py` 测的是 Studio 的 isolated copy，加 `--pack cinetic-studio.zip` 把**这份测过的文件夹**保存到新路径。判据：**测的就是发的**——先在副本上改、测、再打包，禁止"测 A 发 B"。
- **$HOME `.skill` 单文件形态**：`npx skills add <repo> --skill <name>` 精确取单个技能（跟 `skills.sh` 的 CLI 同一路径），也可直接 copy 目录。
- **判据**：任何"发布/交付技能或模板"的动作收尾问三件：测的是不是这份、包里有没有测试残留、三形态是否同源。**提升层**：可复用 Skill（发布纪律）/ 工作流。

## r1490B-2 · references 按"要做哪个决策"切，不按功能罗列；SKILL.md 只当决策索引（来源：`Leonxlnx/cinetic` v3.0.0 'motion design skill for coding agents'，`README.md` SHA `1a61ba4c23b1` + `skills/cinetic-studio`，2026-12-20 r1490B 经 GitHub MCP 实拉；全库 `--pack` 0、`决策索引` 1 处为异义、`pace.json` 0）
- **★切分单位是创作决策，不是能力模块**：`什么先动`→`launch.md`、`跨剪辑什么保持不变`→`type-and-vfx.md`、`一镜如何变另一镜`→`effects.md`、`哪段配乐`→`tools.md`；README 用一张表把"决策 → 该读哪份"直接摆出来。
- **★每个决策文件自带可跑的验证口**：节奏问题指向"review the weak seconds"、并给 `tempo.py`、`fx_preview.py` 现成命令，读完能立刻验证而不是只读结论。
- **判据**：扩写技能的 references 时先问"用户此刻要做的决策是什么"；按决策建文件、每个文件末尾挂一条可执行验证，SKILL.md 只留决策索引与硬规则。**提升层**：可复用 Skill（文档结构）。

## r1494C-1 · 断言要按"两版对照"四分体检：两边都过的断言删掉（只抬通过率不证明价值）、两边都失败先疑断言本身、只 with_skill 过的才是技能价值所在；PASS 必须带可引用证据（来源：agentskills.io 官方 `skill-creation/evaluating-skills.md`，2026-12-21 r1494C 全文实拉 17,101 字符；逐串判重 `both configurations` 0 · `always pass` 0 · `evidence` 仅 1 处异义；与 §r513C（双跑/干净上下文/断言后置）、§r941B-1（基线取改前快照）分工：那两条管"怎么跑"，本条管"跑完怎么看结果"）

- **★只看总通过率会被"白送断言"骗**：官方原话 `Remove or replace assertions that always pass in both configurations`——两版都过的断言不区分能力，只是把 with_skill 的分母撑好看。→ 判据：**一条断言如果"不装技能也能过"，它对该技能的价值为零**，留着只会让 benchmark 虚高。
- **★两版都失败，先怀疑断言而不是模型**：原文给了三条并列原因——断言本身坏了（要求模型做不到的事）、用例太难、断言测错了对象。→ 判据：**先改断言再改用例**，否则会把"考纲错"记成"技能差"。
- **★"只 with_skill 过"的断言才值得读全文**：这类差异点要追问"是哪条指令/哪个脚本造成的"，把归因写回技能；反之两版都过的点不要浪费迭代预算。
- **★PASS 必须能引用证据，不能凭印象**：原文例子是"有 Summary 标题但只有一句空话"应判 FAIL。→ 判据：**评级输出里必须能贴出产出中的具体行/段**；贴不出证据的 PASS 视为未评。
- **★stddev 高＝评测不稳或指令有歧义**：同一用例时而过时而不太平（benchmark 里 `stddev` 偏大），要么模型随机，要么技能说明含糊到模型每次理解不同。→ 处置：补例子或写得更具体，而不是判它"运气不好"。
- **★停迭代的条件要事先写**：三选一——结果满意、人工反馈持续为空、相邻两轮无实质提升。→ 判据：**没有停止条件的 eval 循环会无限打补丁**。
- **分工 + 提升层**：与 §r513C 重叠约 45%（都涉及双跑与断言），本条独有增量为"四分体检判据 + 证据制 PASS + stddev 处置 + 停止条件"，增量 >55%。**提升层**：工作流（评测结果解读）/ 可复用 Skill（断言体检清单）。触发词：断言体检、both configurations、always pass、stddev 高、PASS 要证据、停止条件、iteration 平台期。

## r1495A-2 · 技能能不能被选中是 description 的评分题：A–F 分档、稀有词覆盖、碰撞簇，error 级才挂门禁（来源：`mishanefedov/skill-issue` 的 `skills/skill-issue/SKILL.md`（SHA `f005e6170582`，2026-12-21 r1495A 经 GitHub MCP 实拉）；逐串命中 `grades each description A–F` / `reports collisions where two skills compete and one silently never runs` / `rarity-weighted vocabulary` / `Exit code is 1 when any skill has an error-level defect`；全库 `rarity-weighted` 0 命中）

- **★F 级只有两种成因，且都是死技能**：空 description 或重复 description 的技能**永远无法被区分**；无 `Use when …` 从句、太模糊、太单薄/太重、复述名字只是 B–D 警告。判据：**先清 F（可自动化），再改措辞（需判断）**——把两者混在一个"描述不够好"里，就永远修不完。
- **★用"稀有词覆盖率"解释选型，而不是看谁形容词多**：`--why` 把 prompt 里**显著且稀有**的词按覆盖度给每个技能打分，标 `← would fire`；**与第二名差距小=歧义**（该拆成互斥触发词），**`no skill reliably fires`=描述里缺了用户真的会说的词**。判据：新增技能前先拿 3–5 条真实问法跑一遍，别等上线后"怎么不触发"。
- **★碰撞簇里只有一个能赢，其余静默变死技能**：`--collisions` 把共享触发词的技能聚成簇——同一个意图只有一个会被选中，其它技能不是"偶尔触发"而是**永不触发**。判据：**一簇一主入口**，其余要么合并、要么改写成互斥触发词；"多写几个近义技能提高命中率"是反向操作。
- **★error 级才挂牌，警告级不拦提交**：退出码 1 只在存在 error 级缺陷时出现，可直接挂成 commit 前门禁；B–D 是分级警告不进退出码。判据：**门禁只拦"必然失效"，风格问题留给评审**，否则门禁会被绕过。
- **★它是离线启发式，只预测 picker 读的那点元数据**：v1 明说不跑真实 agent 循环，`--llm` 也仍是判断题。判据：**评分是"为什么不触发"的诊断，不是"一定会触发"的证明**，最终仍要用真实输入验一次。
- **判重**：本技能既有条管 description 长度硬顶（1,536）、1% 列表预算与描述写法；本条补**激活面可测化**（分档、稀有词覆盖、碰撞簇、error 门禁），重叠约 40%，独有增量 >55%。
- **提升层**：可复用 Skill（激活审计流程）／工具（离线评分与门禁）。触发词：skill-issue、A–F、rarity-weighted、would fire、collision cluster、exit code 门禁、死技能。

## r1495C-3 · （全文已下沉 references/knowledge-base.md 同名小节）
## r1496C-2 · 技能包的可检索面是有限预算：整包 50MB 上限，但语义检索只吃 SKILL.md + 约 40 个 UTF-8 文本文件（来源：docs.openclaw.ai `/clawhub/skill-format` 原文 9,493 字符，2026-12-21 r1496C 实拉；逐串命中 `Total bundle size: 50MB` / `Embedding text includes SKILL.md + up to ~40 bounded UTF-8 files (best-effort cap)` / `Other files keep their exact bytes and are available to download` / `text detection is a rendering and analysis concern, not an upload allowlist`）
- **★"存得下"不等于"搜得到"**：包体上限 50MB 是**存储**口径；能被嵌入/检索的只有 `SKILL.md` 加**最多约 40 个 UTF-8 文本文件**（best-effort 上限）。非 UTF-8（图片、二进制、压缩包）只保原字节可供下载，不进检索面。
- **★推论（自建技能库同样适用）**：关键方法、触发词、判据必须留在 `SKILL.md` 或前 40 个文本文件里；把核心规则埋在 `references/` 深处第 41 个文件之后，等于"写了但搜不到"。
- **★上传不做扩展名白名单**：接受任意普通文件，安全检查交给扫描器而不是靠后缀拦。判据：**过滤靠扫描，不靠后缀**。
- **落地口径**：技能包按"检索预算"排布——`SKILL.md` 放触发词与判据，紧随其后的少量文本放核心方法，长尾与二进制放后面并接受"只存不索引"。**提升层：可复用 Skill（包体与可发现性预算）**。触发词：50MB、40 个文件、可检索面、存得下搜不到、后缀不是安全边界。

## r1498A-2 · 一份技能正文，多客户端适配器由脚本生成：手改适配器就是制造第二真相（来源：同上 `bodenberg/appdimens-skills` README；逐串命中 `Works with Claude Code, OpenAI Codex, Gemini CLI, OpenClaw, Hermes Agent, Cursor, GitHub Copilot, Windsurf` / `npm run build:adapters — regenerate adapters/ after editing any SKILL.md` / `npm run check — adapters in sync + tests (CI, prepublish)` / `152 concrete claims of these skills (install lines, versions, packages, imports, setup calls, token and API names) are checked against the library sources with scripts/verify-upstream.mjs`）
- **★单一源 + 生成适配器**：正文只写一份 `SKILL.md`，Claude/Cursor/Copilot/AGENTS.md 等目标格式由 `build:adapters` 生成；**适配器目录禁止手改**，要改就改源再重生成。
- **★"同步"要能被 CI 判死**：`check` = 适配器与源一致 + 测试通过，不一致直接 fail；否则几周后每个客户端跑的是不同版本的技能。
- **★技能里的事实断言要机检**：安装命令、版本号、包名、import 路径、API/参数名这类"会过期的事实"（该仓库 152 条）用 `verify-upstream.mjs` 对着上游源码校验——技能最贵的错不是写得不好，是**写着一个已经不存在的 API**。
- **落地判据**：一份技能新增 ≥5 条外部事实，就必须有一条可重跑的上游核验（脚本或命令），结果进 CI；核不了的事实标"未核实"而不是省略。
- **判重**：库内"适配器/上游"命中多（24/48 个文件），但均为单客户端适配或阅读上游；本条是**单一源生成 + 同步即失败 + 事实机检**三件套。重叠约 35%。**提升层**：工具（生成与校验脚本）/ 工作流（CI 同步门）。触发词：build:adapters、适配器同步、verify-upstream、事实断言机检。

## r1498B-2 · 技能自己声明前置能力，装载时验不过就摘掉：别让指令去要求一个跑不了的环境（来源：同上 `go-steer/core-agent` README「Instructions, tools, MCP, skills」段；逐串命中 `A skill may declare requires: [shell, kubectl, gcloud] in its frontmatter` / `one whose requirements this runtime can't meet is withheld from the toolset at startup and named on stderr` / `instead of instructing the model to do something a distroless image cannot do`）
- **★frontmatter 里写 `requires`**：技能声明它依赖的可执行物/工具（shell、git、python、某 CLI、某 MCP server），而不是在正文里写"请先安装"。
- **★装载期判定，不满足就摘除**：运行时能验则验（命令存在、工具在场），验不过的技能**从工具集中移除**，并在启动日志点名——比让模型调用时撞墙省一整轮。
- **★失败要可解释**：摘除时输出"缺什么"，而不是静默消失；否则用户以为技能不存在。
- **★与"可选依赖"分开**：必备依赖缺失 = 摘除；可选依赖缺失 = 降级并在正文标注"此步不可用"。
- **落地到自己**：技能顶部加 `requires:`（工具名/命令名），CLI 有 `which` 就验；无法验的（联网、账号）不写进 requires，改写"前置检查"一步。
- **判重**：`requires` 命中 44 个 SKILL（多为正文表述"需要…"），无 frontmatter 声明位与"装载期摘除 + 点名"机制。重叠约 25%。**提升层**：工具（装载期校验）/ 可复用 Skill（依赖声明位）。触发词：requires、frontmatter 依赖、装载期摘除、stderr 点名。

## r1498C-2 · 新技能先走隔离道：<3 次不降级、≥3 次且成功率 ≥0.8 才毕业（来源：同上 `Greatbeing/SkillsEco` README「Selection-pressure policy」与「Evidence」段；逐串命中 `cold-start protection (skills with <3 runs are never demoted or retired)` / `a quarantine lane for self-generated skills without ledger evidence: exploration trials only, graduation at ≥3 runs, ≥0.8 success, 0 regressions` / `60 self-generated skills hijacked 3/10 tasks without quarantine, 0/10 with it` / `min_runs: 3, min_success_rate: 0.8, max_regressions: 0`） · （全文已下沉 references/knowledge-base.md 同名小节）
## r1499A-3 · 会"改不回来"的技能必须禁止自动触发，且清单与 frontmatter 要双向机检（来源：GitHub `khasky/agent-skills` 的 `README.md`，SHA `c102066bbf1d19216177968407c728902311728a`，2026-12-21 r1499A 经 GitHub MCP 实拉；逐串命中 `Some skills never start on a matching request and run only when you name them. Each one changes something a wrong guess cannot take back, or costs far more than the request that would have set it off` / `In Claude Code these carry disable-model-invocation: true` / `scripts/lint.py fails when this list and the skills' frontmatter disagree, and when a skill tells the agent to start one of them itself` / `The field is Claude Code's, not part of the Agent Skills specification, so an agent that does not read it still matches these skills by description; there the confirmation gates inside each skill are what holds`；全库 `命令专属` 0 / `仅手动` 0）
- **★判据要可判，不要形容词**：只有两条能进"命令专属"——① 一次错误猜测就收不回来的动作（重写已发布历史、发到真实账号、批量删除）；② 成本远大于触发它那句话（跨多会话的长任务）。其余一律保持自然触发，否则技能等于不存在。
- **★清单与 frontmatter 双向机检**：README 里那张命令专属清单与各技能 frontmatter 不一致 → lint 失败；**技能正文里教模型"自己去启动某个命令专属技能" → 也失败**。后半条是关键：光打标记不够，还要禁止文档诱导绕过。
- **★字段是宿主专有的，跨 agent 会静默降级**：`disable-model-invocation` 只有 Claude Code 读；别的 agent 仍按 description 匹配。所以"标记 + 技能内部确认门"必须同时存在——标记管本宿主，确认门管其它宿主，缺一个就在某处失守。
- **落地口径**：我给技能定"命令专属"，就同时写清触发条件、写明"不要自行启动"、并在技能内部留确认门；三件齐了才算落地，只加一个字段不算。
- **判重**：`r1233B-2` 管字段语义（怎么把技能藏起来、`user-invocable`、description 长度）；本条补**哪些必须藏、怎么机检不许绕过、跨 agent 失效时靠什么兜底**，重叠约 45%，独有增量 >50%。**提升层**：可复用 Skill（技能发布口径）/ 工具（lint 双向校验）。
- 触发词：command-only skills、disable-model-invocation、wrong guess cannot take it back、lint 双向一致、skill tells agent to start it、Claude-only field。

## r1500A-1 · 技能包要有不可手改的源：片段编译 + 三命令校验 + 发布快照仓只读（来源：GitHub `edithatogo/authentext` `README.md`，SHA `5f2c6abf1d6d03a40a8185ae0583bf7d3559f3d3`，2026-12-21 r1500A 经 GitHub MCP 实拉；逐串命中 `The repo is organized around the source fragments in src/, the compiled root skill files, and the maintenance scripts that rebuild and validate them` / `SKILL_PROFESSIONAL.md (generated, non-discoverable routing reference)` / `npm run sync` / `npm run validate` / `npm test runs the Node test suite, the sync check, and the skill tests` / `a pinned v3.2.0 compatibility snapshot, not a development source` / `Do not edit or release the snapshot independently`）
- **★技能包只能有一个可手改的源**：正文写在 `src/` 片段，`npm run sync` 编译出根 `SKILL.md` 与 `references/`；编译产物手改过就再也说不清哪份是真的。
- **★校验拆三件事，各证一件事**：`sync` 重建、`validate` 校文档面、`test` 同时跑单测 + sync check + skill tests——第三条才证明「产物 == 源」，前两条都不证明。
- **★重内容与发现面分开**：额外生成的 `SKILL_PROFESSIONAL.md` 明确标注 generated、non-discoverable，把长参考挡在路由之外，发现面只留 `SKILL.md`。
- **★发布快照仓只读**：dist 仓是 pinned v3.2.0 兼容快照，"not a development source"，禁止独立编辑发布；改动一律回源仓。
- **判据**：一个技能若同时存在「手改版」和「生成版」就是双真源；先加 sync check 再允许生成，否则宁可不生成。
- **判重**：库内已有「生成物须可复现」「快照仓只读」零散条目；本条补**片段→编译→三命令校验→dist 快照**整条链与「哪些命令各证什么」，重叠约 35%，独有增量 >55%。**提升层**：可复用 Skill / 工作流。
- 触发词：src 片段编译、sync check、non-discoverable 变体、dist 快照只读、双真源、三命令校验。

## r1501A-1 · 描述触发率要按「触发率协议」量化：20 条含近邻负例、每条 3 跑、60/40 固定切分、按验证集成效选最优（来源：agentskills.io `/skill-creation/optimizing-descriptions.md`，13,719 字符，2026-12-21 r1501A 实拉；逐串命中 `An under-specified description means the skill won't trigger when it should; an over-broad description means it triggers when it shouldn't` / `Aim for about 20 queries: 8-10 that should trigger and 8-10 that shouldn't` / `queries that share keywords or concepts with your skill but actually need something different` / `Run each query multiple times (3 is a reasonable starting point)` / `A should-trigger query passes if its trigger rate is above a threshold (0.5 is a reasonable default)` / `queries you set aside and only use to check whether improvements generalize` / `Only use train set failures to guide your changes` / `an earlier iteration might have a higher validation pass rate than later ones that overfit to the train set` / `Avoid adding specific keywords from failed queries` / `Five iterations is usually enough` / `descriptions tend to grow during optimization`）
- **★描述管的是"该不该载入"，不是"好不好用"**：启动时只加载 name 与 description，描述欠具体则该触发不触发，描述过宽则会误触发；此外简单一步任务本来就不该触发技能（agent 自己能做），写描述别指望它抢简单活。
- **★测试集要 20 条、正负各 8–10**：负例必须是**近邻误触发**（共享关键词但要做别的事，如"改 Excel 预算表公式"之于 CSV 分析），"写个斐波那契""今天天气"这类零重叠负例测不出精度。
- **★判定按触发率而非单次**：每条 query 跑 3 次，触发率 >0.5 判过（正例）；负例 <0.5 判过。每条只跑一次会把随机性当结论。
- **★60/40 固定切分防过拟合**：约 60% 训练集用于找失败并改描述，40% 验证集只用来检验泛化；切分后**固定不动**（且两边正负比例一致）。修改只允许依据训练集失败，看验证集去调＝自己给自己判卷。
- **★按验证集通过率选版本，最优未必是最后一版**：迭代 5 轮左右够；描述会在优化中变长，每轮都要查 1024 字符上限；改完再拿 5–10 条**从未参与优化**的新 query 做一次诚实检验。
- **★别把失败 query 的关键词塞进描述**：那是记答案不是泛化；应抽象成"这类需求"再补适用场景。
- **判重**：库内 `trigger rate` 0、`validation set` 0；与 §r1282A-3「描述往前推」互补（那条给加场景句的方向，本条给可复现的量化判据），重叠约 30%。**提升层**：可复用 Skill（触发率评测协议）／工作流（描述迭代五步）。
- 触发词：trigger rate、should_trigger、near-miss 负例、20 queries、train/validation 切分、best iteration not last、5 轮上限、1024 字符膨胀。
## r1503A-1 · 技能自带脚本要"零安装"：PEP 723 内联依赖 + `uv run`，一次性命令按运行时钉版本，复杂到写不对就搬进 scripts/（来源：agentskills.io `/skill-creation/using-scripts`，10,697 字符，2026-12-21 r1503A 实拉；逐串命中 `PEP 723 defines a standard format for inline script metadata` / `uv run creates an isolated environment, installs the declared dependencies, and runs the script` / `uv lock --script` / `Pin versions with PEP 508 specifiers` / `When a command grows complex enough that it's hard to get right on the first try, a tested script in scripts/ is more reliable` / `Pin versions (e.g., npx eslint@9.0.0)` / `If a node_modules directory exists anywhere up the directory tree, auto-install is disabled` / `An existing Gemfile or BUNDLE_GEMFILE env var in the working directory can interfere`；全库 `PEP 723` 0 命中、`uv run` 0 命中）
- **★脚本自己声明依赖，别让用户先装环境**：Python 用 PEP 723 的 `# /// script` TOML 块写 `dependencies`/`requires-python`，之后在技能根目录用 `uv run` 直接跑那个脚本，一条命令建隔离环境、装依赖、跑；版本用 PEP 508 区间（`"beautifulsoup4>=4.12,<5"`），要完全可复现就 `uv lock --script` 落锁。→ 判据：**技能里出现"请先 pip install X"就是把可执行性外包给环境**，那一步迟早在不同的机器上失败。
- **★一次性命令按运行时钉版本**：`uvx ruff@0.8.0`、`pipx run 'black==24.10.0'`、`npx eslint@9.0.0`、`bunx`、`deno run npm:pkg@1.0.0`（Deno 用 `--allow-*` 且 `--` 分隔工具自身参数）、`go run pkg@v1.0.0`。前置条件写进 SKILL.md 或 frontmatter `compatibility`，不要假设环境已有。
- **★三条"自动装依赖"的暗坑**：Bun 在工作目录树里**任何** `node_modules` 存在时关闭自动安装、回落到普通 Node 解析；Ruby `bundler/inline` 无锁文件，且已有 `Gemfile` 或 `BUNDLE_GEMFILE` 会干扰；`uvx`/`pipx` 不随 Python 附带，需要单独安装。
- **★切换阈值**：命令只是"一个工具 + 几个 flag"→ 留成一次性命令；**第一次就写不对的复杂命令**→ 搬进 `scripts/` 目录并用真实输入跑通过一次再写进技能。反过来把简单命令写成脚本，只增加维护面。
- **判重**：库内 `--dry-run`/退出码分型/输出体积三件属 §r1282C-1（脚本接口契约），`非交互优先`属 §r1074A；本条只补**依赖自描述与运行时钉版本**这一层包装问题，重叠约 35%。**提升层**：工具（脚本可移植性）／可复用 Skill（技能包依赖契约）。
- 触发词：PEP 723、`# /// script`、uv run、uv lock --script、uvx/pipx、npx@version、deno npm:、bundler inline、node_modules 禁用自动装、一次性命令 vs scripts。
## r1510B-1 · 技能描述要按"触发率"评测而不是凭感觉改：20 条近失负例＋每条跑 3 次＋train/val 分割（全文见 `references/r1510B-1_描述触发率评测.md` 与 KB 同名小节）

## r1580A-3 写技能先三分：长期要求 / 示例 / 一次性绕行

- 见 references/knowledge-base.md §r1580A-3（长期要求／示例／一次性绕行三分，绕行不得升格为规则）。
- **r1599A-1** 技能校验报错要指到文件:行:目标，并分清「结果不可得」「技能不可用」「链接未验证」「链接无效」（来源：openclaw releases 2026.12.12 §Skills（PR #216252）；逐串命中 `English Skills notices now identify the file, line and target of a broken reference` / `They also distinguish an unavailable security result from an unavailable skill and an unverified ClawHub link from an invalid one`）→ 全文见 `references/knowledge-base.md` §r1599A-1；本行仅留路由。
- **r1610B-1** 服务型 Skill 薄适配与对照评测：skill 复制≠安装、保留已有配置、provider/model/endpoint/key env 四项匹配、OAuth 不能当 key、最小 JSON completion 验连通；helper 透传原生参数不另造 schema，--describe 只读、ok:true 仅代表返回；评测在带 skill 与全新无 skill 会话用同模型/工具/输入跑，含 non-trigger 样例，mock 与 live 分开报（来源：Thysrael/Horizon docs/agent-skill.md 1,709 字符，2026-12-25 r1610-B 实拉；逐串命中 `--describe` / `non-trigger examples` / `same model, tools, and inputs`）→ 全文见 `references/knowledge-base.md` §r1610B-1；本行仅留路由。

## r1616C-3 · 把成功跑过的计划存成可复用工作流：动作保通用、单终步收尾；缺凭据/审批是运行要求，不是编写阻塞（来源：GitHub `omnigent-ai/omnigent` `docs/session-journal.md` §Saving and reusing a workflow，SHA `3191ac92c117754769397c06bb11bf5ac06036c4`，2026-12-26 r1616C 经 GitHub MCP 实拉；逐串命中 `keeps the steps worth repeating and ends them in a single final step, such as a report` / `leaving out the details that change from run to run` / `description that explains input discovery, defaults and any required inputs or permissions` / `Missing run targets, credentials or execution approvals do not prevent authoring; they become run requirements` / `Workflows have no versions: an edit rewrites the workflow, and each run's journal keeps the plan it ran`）

- **★只留值得重复的步骤，并用单个终步收尾**：保存前删掉一次性探索/排障支线，把每次都要走的主干留下，最后统一收在一个终步（如 report）；步骤写成通用动作，去掉每次会变的路径、文件名、具体对象。→ 判据：**保存的是可复用流程，不是这次会话的完整操作录像**。
- **★description 写清“运行时会怎么补齐输入”**：描述要说明输入发现、默认值、必需输入与权限；缺少运行目标、凭据或执行审批**不阻止编写**，它们只是该次运行的 requirements。→ 判据：**把“现在没有 key/审批”写进运行要求，不要把流程设计成只有环境齐全才能保存**。
- **★作者先读懂被引用的 SOP/runbook，再定步骤**：写计划前读相关 SOP/runbook/链接流程，把其中的 actions、constraints、有用 references 带进计划；学习流程本身不保存成未来每次运行都要做的工作。依赖会变输入的动态发现（今天的源码版本、当前失败测试）留在执行期；来源不可用就报为 planning gap，别藏进未来的 research step。→ 判据：**固定知识进计划，变化信息留执行**；把“先去研究怎么做”写进每次运行就是浪费。
- **★保存工作流不执行步骤，且它没有版本**：创建只是落一份命名计划，真正跑它才执行；编辑保存的工作流是原位覆盖，没有版本号，但每次 run 的 journal 保留它当时运行的 plan。→ 判据：**要留历史差异就靠 run journal，不要假设有 workflow 版本可回滚**；改流程前先想清楚正在跑/以后会跑的差异。
- **判重**：与 `r1252A-2`（对话中当场抽 skill）互补：那条管捕获时机，本条管保存前如何抽象步骤、写描述、处理缺失运行条件与无版本语义；全库 `save-workflow`、`planning gap`、`run requirements` 0 命中，重叠约 35%。**提升层**：工作流（可复用流程抽取）／可复用 Skill（save-workflow 作者检查单）。
- 触发词：save-workflow、单终步、generic steps、run requirements、planning gap、动态发现留执行、workflows have no versions、run journal 保留 plan。
