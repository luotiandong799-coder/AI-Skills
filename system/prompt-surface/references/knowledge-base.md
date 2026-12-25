# 知识库镜像 · 模型可见文本分配

## r1344C-1 · 单个工具的用法写进它自己的 schema description，不写进系统提示段（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/core-guidelines/prompt.md`，SHA `58af06663209fafa80d4ae1fed86782b485f5d79`，2026-12-15 r1344C 经 GitHub MCP 实拉；逐串命中 `One tool's usage lives in one place, next to its parameters, instead of being split between the tool schema and a separately named and ordered system prompt section` / `A tool's description is added, removed, and filtered with the tool. A section follows the tool set only when its text callback reads toolSet` / `otherwise a step whose tool set excludes the tool still sends the section` / `The model reads a tool's usage together with the tool it applies to`）

- **★三个收益一次拿到**：用法与参数在同一处（不用在 schema 和另一个具名有序的段之间来回找）；描述随工具的增删与过滤一起变；模型读到用法时就读到它所适用的那个工具。
- **★系统段不自动跟随工具集**：段的文本只有在回调里**读 `toolSet`** 时才会随工具集变化——否则某个步骤把该工具过滤掉了，段里的说明照样发送。
- **★判据**：为一个工具新建一个具名段（还自带 order 与生命周期）⇒ 工具被裁掉后"说明还在、工具已无"；同一句用法在两处维护 ⇒ 改一处漏一处。
- **★提升层**：工具（schema 描述面）+ 工作流（上下文按工具集裁剪）。**与 `wb-context-compressor` 分工**：那边管"什么进常驻、什么按需"，本条管"同一段话该落在哪一层"。触发词：tool description、single-tool guidance、toolSet-aware section、description follows tool。

## r1344C-2 · 跨工具的关系指导才进系统段；跨调用习惯留在该工具自己的段（来源：同上；逐串命中 `Guidance about the relation between two or more tools belongs in a system prompt section` / `such as "read a file before you edit it" or "use search for ordinary navigation and lsp when textual matches are ambiguous"` / `A habit that applies across calls of one tool, such as checking the bash exit-code marker on every result, also stays in that tool's section`）

- **★分层判据只有两个问题**：这段话管**几个**工具？管两个以上（"先读后改"、"普通导航用 search、文本匹配模糊才用 lsp"）⇒ 系统段，因为没有哪个工具的描述能独占它；只管一个工具但管**每次调用**（"每个结果都要看 bash 的退出码标记"）⇒ 留该工具的段。
- **★"习惯"不等于"关系"**：跨调用的习惯属于单工具的段（它随该工具一起出现/消失）；跨工具的顺序与选型属于系统段。
- **★判据**：把"先读后改"写进 read 工具的 description ⇒ 只拿到 edit 工具的步骤看不到这条；把"每次检查退出码"写进系统段 ⇒ 不跑 bash 的步骤白付 token。
- **提升层**：可复用 Skill（两层判据）+ 工作流（上下文预算）。触发词：relation between tools、read before edit、search vs lsp、habit stays in tool section。

## r1344C-3 · 涉及"别人提供的工具"的规则要放进 harness 插件注册的段：信任层级高于那些描述本身（来源：同上；逐串命中 `Tools can also come from users, MCP servers, or third-party plugins, so a rule that involves them belongs in a section that a harness plugin registers, which is more trusted than those descriptions`）

- **★规则的可信度取决于它写在哪**：工具描述可能来自用户、MCP server 或第三方插件（不可信面），所以"约束这些工具怎么用"的规则不能写在它们的描述里——应写在 harness 插件注册的系统段。
- **★这同时是注入防线**：把规则留给不可信来源写，等于让被约束方自己写约束（工具描述可被注入 payload 携带，既有条目已论证）；放在 harness 段意味着规则与工具内容分离。
- **★判据**：把"调用第三方 MCP 工具前必须先确认参数"写进该 MCP 的工具描述 ⇒ 换一个 server 就丢；写进 harness 段 ⇒ 对所有来源一致生效。
- **★与 `wb-tool-governance` 分工**：那边管工具调用的授权与审计（执行面），本条管**规则文本该落在哪一层（可信面）**，重叠约 30%。
- **★提升层**：工具（可信来源分层）+ 可复用 Skill（规则归属判断）。触发词：third-party tool rules、harness-registered section、more trusted than descriptions。


## r1348B-2 · 可变面（平台/界面）不进身份字段：切界面不改存储字节，指导以一次性注记走当轮用户消息（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/prompt-assembly.md`，SHA `f51608d4bbb2a8a1c4693788bc52cc84df879c76`，2026-12-15 r1348B 经 GitHub MCP 实拉全文；逐串命中 `Platform: is deliberately not an identity field` / `a surface switch (desktop ↔ TUI) keeps the stored bytes and delivers the current surface's guidance as a one-shot note on the per-turn user-message channel` / `so the cached prefix survives` / `the runtime boundary follows all project, operator, memory and plugin text, so examples in those blocks do not masquerade as the runtime cwd`；全库 `表面切换` 0）

- **★平台/界面不是身份**：桌面↔终端切换时**存储的提示字节不变**，当前界面的指导作为**一次性注记**追加到当轮用户消息——缓存前缀因此存活。
- **★"存储提示是否仍匹配运行时"要用显式边界解析**：读运行时边界后的第一段当主机信息，尾部用闭合标记区分新布局与旧散文布局；模型/提供商在读边界**之前**取，并排除嵌入器描述——**不要靠散文匹配**（示例块里出现同一标题就会被误判）。
- **★运行时边界必须排在项目/操作者/记忆/插件文本之后**：否则那些块里的示例路径会被当成真实工作目录。
- **判据**：提示里出现"当前目录/当前平台"这类每会话必变的字段 ⇒ 它属于 volatile 尾端，且**不参与身份判定**。**提升层**：工具（提示装配）/工作流（界面切换不打断上下文）。触发词：Platform not identity、surface switch、one-shot note、stored_prompt_matches_runtime、runtime boundary marker、闭合标记。

## r1350A-2 · 同名工具跨 toolset 默认不许顶，插件覆盖内置另要操作者显式开关（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/tools-runtime.md`，SHA `a0972d30064ecd98f1ed6cafe1e3f452ff56a57c`，2026-12-15 r1350A 经 GitHub MCP 实拉全文；逐串命中 `A registration that would shadow an existing tool from a different toolset is rejected (with an error log) unless the caller passes override=True` / `plugin overrides of built-in tools additionally require the operator opt-in plugins.entries.<plugin_id>.allow_tool_override: true`；全库 `allow_tool_override` 0 / `override=True` 0）

- **★"谁盖谁"要显式声明，不能由导入顺序决定**：跨 toolset 重名注册默认被拒并记一条错误日志，只有调用方显式 `override=True` 才允许——同名不报错地互相顶掉，等于工具行为随安装顺序漂移。
- **★越过"内置工具"这一层要加第二道人类开关**：插件覆盖内置工具，除了 `override=True` 还要在配置里为**该插件**单独打开 `allow_tool_override`——权限粒度落在插件条目上，不是一个全局布尔。
- **判据**：工具"昨天好的今天变行为"⇒ 先查有没有静默重名；插件更新后内置能力被改写 ⇒ 查覆盖开关是不是被批量打开了。**提升层**：工具（注册表覆盖治理）／工作流（升级回归的首查项）。触发词：shadow different toolset、override=True、allow_tool_override、静默顶掉。

## r1350A-3 · 派发型工具的引用清单必须按"本次真通过过滤"的工具回填，否则模型幻想不可用工具（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/tools-runtime.md`，SHA `a0972d30064ecd98f1ed6cafe1e3f452ff56a57c`，2026-12-15 r1350A 经 GitHub MCP 实拉全文；逐串命中 `Dynamic schema patching` / `schemas such as execute_code, browser_cdp and delegate_task are dynamically adjusted to only reference tools that actually passed filtering` / `prevents model hallucination of unavailable tools` / `Check results are cached per-call` / `Exceptions in check_fn() are treated as "unavailable" (fail-safe)`）

- **★会"代调别的工具"的工具（执行代码、浏览器、派发子任务）其 schema 里列出的可调用清单要动态回填**：过滤完可用集之后，把它们描述里提到的工具名裁到**这次真的通过过滤的那些**，否则模型照描述去调一个本轮没暴露的工具，必然失败。
- **★可用性探测语义两条：同一次构建里同一 `check_fn` 只跑一次（结果按次缓存）；探测抛异常一律判"不可用"**——失败朝安全侧倒，不能因为探测代码崩了就把工具放出去。
- **判据**：出现"模型调用的工具压根不在本轮工具面里"⇒ 查派发型工具的描述有没有跟着可用集收缩；出现"没配的 key 也让工具露出来"⇒ 查 `check_fn` 异常分支是不是被判成可用。**提升层**：工具（工具面一致性）／可复用 Skill（派发型工具描述生成规则）。触发词：dynamic schema patching、passed filtering、hallucination of unavailable tools、check_fn 缓存、异常即不可用。

## r1387A-3 · AI 可写的常驻规则要"三问齐全"

- **★常驻层是可写状态**：会话里一句话即可写成偏好，作用域默认"只你·所有项目"，一次会话改以后每个任务默认。
- **★三问**：谁能写（管理员可把"从聊天保存"设 Block，已存偏好照旧生效）／写了算谁的（`Created by` 带 `(MCP)` 等来源后缀）／谁能撤（AI 只撤自己写的；人工建的要在设置里删）。
- **★写入必经复核表单，"不说话≠撤销"**：可改文本、可提作用域、可拒绝（拒绝即删）；关掉表单＝按已保存保留。
- **★限额**：单条 2,000 字符／单作用域 50 条／同作用域重复文本拒收。
- 来源：https://docs.n8n.io/build/agentic-context-management/preferences.md（18,044 B，2026-12-17 r1387A 实拉）

## r1414A-1 · 指令文件装入口径是"白名单 + 工作区内 + 三档体积上限 + 子代理最小集"（来源：https://docs.openclaw.ai/automation/hooks/bundled-hooks.md，9,033B，2026-12-18 r1414A 实拉；逐串命中 `Only these basenames load` / `Paths resolve relative to the event's workspace and must remain inside it, including after symlink resolution` / `Injection defaults to 20,000 characters per file and 60,000 total` / `USER.md` has a separate 4,000-character cap / `Subagents retain only AGENTS.md` / `` `paths` is preferred. If it is empty, the handler tries `patterns`, then `files` ``；全库 `basename` 白名单式表述 0）
- **★只认白名单文件名**：`AGENTS.md / SOUL.md / IDENTITY.md / USER.md / BOOTSTRAP.md / MEMORY.md`，其余名字（如 `TOOLS.md`）**不是运行期入口**，会被静默跳过（每个进程只告警一次），需要时合并进 `AGENTS.md`。
- **★路径必须落在工作区内（含符号链接解析后）**：越界即跳过，避免"用软链把外部文件塞进提示"。
- **★三档预算**：单文件读取 ≤2 MiB、单文件注入 ≤20,000 字符、总量 ≤60,000 字符；`USER.md` 另有 4,000 字符独立上限。重复路径先去重。
- **★按角色收缩可见面**：子代理**只保留 `AGENTS.md`**；定时任务与非私密会话再叠隐私/上下文过滤。
- **★三种配置键互斥且有优先级**：`paths` 优先，为空才看 `patterns`，再退到 `files`——**不合并**；两者都没配等于该钩子不做任何事。
- **判据**：往提示里塞文件前先答四问——名字在不在白名单、路径是不是真在工作区、撞哪个上限、这个角色该不该看见。
- **提升层**：工具（提示装配面）／可复用 Skill（指令文件装载检查表）。
- 触发词：指令文件、AGENTS.md、bootstrap 文件、注入上限、子代理最小集、软链越界。

## r1434A-4 · 系统修复轮要能"关掉环境指令"：零项目文档预算 + 抑制 AGENTS.md 载体 + 单工具白名单（来源：docs.openclaw.ai `plugins/codex-harness-reference/restricted-turns.md` 8,609B，逐串命中 `Ring zero is not a configurable policy profile` / `zero project-document budget` / `suppresses ... AGENTS.md developer-instruction carrier` / `ambient workspace instructions cannot enter the setup/repair turn`）

- **原文事实**：ring zero 不是可配置策略档，而是宿主作用域的系统代理路径：宿主必须激活系统代理权限并给出精确单工具 allowlist `["openclaw"]`；它叠加受限工具面、宿主自撰的基础指令、**零项目文档预算**，并抑制 `AGENTS.md` 开发者指令载体。
- **★要点**：让环境里的工作区指令（AGENTS.md、项目文档）无法进入安装/修复轮——否则一个被改坏的环境会把自己的坏指令带进修复流程。
- **★判据**：凡是"修环境"的轮次，指令来源必须是宿主自撰且可审计的，项目内文本一律不参与。
- **判重**：`项目文档预算`、`零项目` 0 命中；`AGENTS.md` 既有条目讲"写成指令非文档"，本条讲**修复轮如何把项目指令整体隔离**。
- **提升层**：工具（修复轮的指令隔离）／可复用 Skill（自举修复流程的入口条件）。

## r1521B-3 · 工具参数当模型界面设计：标签用用户语言、能给默认值就别让人填、要 ID 就给可选列表

- **来源**：Pipedream Docs《Components Guidelines and Patterns》`https://pipedream.com/docs/components/contributing/guidelines.md`（43,819 B 原文 markdown，2026-12-22 r1521B 实拉；逐串命中 `The label should mirror the name users of an app are familiar with` / `the Twitter API property for search keywords is "q", but its label is set to "Search Term"` / `Enclose sample input values in backticks` / `Refer to other props using bold` / `Use optional props whenever possible to minimize the input fields required` / `Provide default values whenever possible` / `the best default for a source doesn't always map to the default recommended by the app` / `Avoid asking users to enter ID values. Use async options (with label/value definitions)` / `Async options should also support pagination`）
- **★标签写"应用界面上的名字"，不写 API 字段名**：字段叫 `q`，标签必须是 `Search Term`。工具的参数名是给人（和模型）读的，不是数据库列名。
- **★描述只补三件事**：示例值用反引号包起来、引用其它参数用粗体、复杂结构给文档链接。其余交给默认值，不要靠长描述。
- **★默认值按本场景最优，不必等于官方默认**：原文例子——Twitter API 默认按"新近+热度"混合排序，但本场景该默认"最新"。
- **★能不填就不填**：尽可能设成可选；要选 ID 时改用下拉（label=人可读名称，value=真实 ID），并支持分页——把"抄一串数字 ID"这种易错动作从人身上移走。
- **★工具第一次跑必须有东西可看**：轮询型首跑就发事件、webhook 型在创建时回捞历史（≤50 条）；没有历史就给一条**脱敏**的静态样例事件，让人先看清数据结构再接线。→ 判据：新接入一个工具，第一次调用能否直接看到"一条合法样例输出"。
- **提升层**：工具（参数 schema 与默认值）／可复用 Skill（工具接口设计检查单）。触发词：prop label、async options、default 不等于官方默认、sample event、首跑可看。

## r1522A-1 · 事件源的三个契约字段：id（去重键）、summary（下游唯一可读的一行）、name（频道）——选错去重策略会静默重复或静默丢弃（来源：pipedream.com/docs/components/contributing/guidelines.md 43,629 B + `contributing/api.md` 54,352 B，2026-12-22 r1522A 实拉；逐串命中 `To use a dedupe strategy, you must emit an id as part of the event metadata` / `unique`: `Pipedream maintains a cache of 100 emitted id values` / `greatest`: `Only events with larger id values are emitted` / `last`: `If no id values match, then all events will be emitted` / `Always emit a summary for each event` / `If no sensible summary can be identified, submit the event payload in string format`）

- **★三种去重策略对应三种数据形状，别混用**：`unique`＝缓存最近 100 个 id、先进先出淘汰（适合 RSS 这类总量 <100 的源）；`greatest`＝只放行比历史最大值更大的**数字** id（适合自增序号/时间戳）；`last`＝记住上次发出事件的 id，只放行它之后的——**但"找不到匹配 id 时全部放行"**，等于回退成不去重。→ 判据：先用 `unique` 兜底；只有 id 单调递增才用 `greatest`；`last` 必须确认 id 一定能在新批次里被找到，否则会重复推送。
- **★去重的前提是发出 id，而 id 的来源决定可靠性**：官方要求 `id` 为第三方唯一 ID、时间戳或**数据哈希**。→ 判据：没有天然 id 的源就用内容哈希（去掉易变字段后的规范化 JSON），不要用"抓取时间"当 id（每次都不一样＝等于没去重）。
- **★summary 是给下游模型/人看的唯一字段，不是可选装饰**：官方要求每个事件都必须发 summary；实在没有合适的摘要，就把 payload 转成字符串当 summary。→ 判据：summary 写成"谁+做了什么+关键数值"的一行；不要塞整段 JSON 进 summary（下游一读就爆上下文），也不要留空（下游只能猜）。
- **★"实时"要在名字里说清**：官方约定源名以 `New` 开头、单数、首字母大写、不带应用名；实时源要加 `(Instant)` 后缀，因为平台不区分实时与轮询。→ 判据：给事件源/触发器命名时把"是否实时、抓的是什么新东西"写进名字，别让使用者在文档里找。
- **与 §r1521B-3（工具参数即界面）分工**：那条管"参数怎么填给人看"，本条管**事件源的输出契约（id/summary/name）与去重语义**。→ **提升层**：工具（事件契约字段）／工作流（去重策略选型）／可复用 Skill（源接入检查表）。触发词：dedupe strategy、unique/greatest/last、emit id、summary 必填、New + (Instant)、静默重复。

## r1526A-1 · 常设指令写成"程序"而非叮嘱：触发器、升级条款、输出位置、不要做什么四件齐；自动化只引用不复述（来源：docs.openclaw.ai `automation/standing-orders`，页面 269,245 B，2026-12-22 r1526A 逐站实拉后深挖子页；逐串命中 `you define programs with clear scope, triggers, and escalation rules` / `For an ephemeral CI or scripting entry point` / `when to execute (schedule, event, or condition)` / `The automation job prompt should reference the standing order rather than duplicating it` / `Standing orders without triggers become suggestions` / `Include "What NOT to do" sections - boundaries matter as much as permissions` / `All posts require owner review for first 30 days, then standing approval` / `Do not skip delivery if metrics look bad - report accurately` / `If still fails: report failure with diagnosis. Never silently fail.` / `This pattern prevents the most common agent failure mode: acknowledging a task without completing it`）

- **★常设指令的最小结构是六字段**：何时执行（日程/事件/条件）→ 做什么（步骤）→ 产出落哪（如 `Reports/weekly/YYYY-MM-DD.md`）→ 什么时候停下问人（升级条款）→ 审批级别 → **不要做什么**。"不要做什么"与授权同等重要：只写允许项，等于把边界交给模型即兴发挥。
- **★指令与触发器分离，自动化只引用不复述**：原文要求自动化任务的 prompt 引用常设指令（"Execute inbox triage per standing orders"）而不是把步骤抄一份。抄一份 ⇒ 两处维护、改一处漏一处，漂移后以哪份为准无人能答。
- **★没有触发器的常设指令只是建议**：原文 `Standing orders without triggers become suggestions`。判据：写完一份常备规则，能否指出"哪条定时/事件触发会读它"，指不出就是装饰。
- **★审批随信任成熟降级，但要有明确期限与条件**：示例"头 30 天每篇都人工审，之后转为常设批准"。判据：任何"临时收紧"的审批都要写清解除条件（时间或次数），否则永久收紧。
- **★执行闭环四步，最后一律"带诊断报失败"**：真做（不是只回一句"收到"）→ 核实结果（文件存在 / 消息已送达 / 数据解析成功）→ 失败重试一次 → 仍失败则报失败+诊断，**永不静默失败**。原文点名这防的是"acknowledging a task without completing it"这种最常见失败模式。
- **★坏消息照报**：`Do not skip delivery if metrics look bad - report accurately`；异常阈值（示例 >2σ）与"数据源不可用"是升级条件，不是沉默条件。
- **★按域拆程序，周度回看日志**：一个程序一个关注域（agent 要能说清一个程序在哪里结束、另一个从哪里开始）；每周读日志验证常设指令是否被真正执行，并把它当活文档改。
- **判重**：全库 `常设指令` 0 命中，`standing order` 仅 1 处非此义；与 `prompt-surface` 既有三条（单工具说明归 schema、跨工具关系归系统段、第三方规则归 harness 段）互补——那三条判"写哪一层"，本条判**常驻指令本身要写成什么形状、以及被自动化引用而不是复制**。
- **提升层**：工作流（无人值守程序的边界与闭环）／可复用 Skill（常设指令六字段模板）。触发词：standing orders、program、escalation clause、what not to do、reference not duplicate、trigger or suggestion、report accurately。

## r1528C-1 · 让"第二个和第一个人一样"：一致性靠喂料阶梯，不靠种子；基线全枚举 + 单一增量放尾句

- **阶梯是五级，成本递增**：提示基线 → 参考图 → 风格引用 → 控制图 → 训练模型（`the rising order of durability`）。判据：**先用最便宜的一级**，只有参考图撑不住规模（同一角色跨数百张、四人以上同框、每条都要同一画风）才训练；一次性任务上训练是浪费。
- **种子不传递一致性**：`it reproduces one generation and transfers nothing`。种子只用于把"同一个提示"再摇一次，别拿它当"保持一致"的手段。
- **模型之间没有记忆，"同上一条"等于没说**：`there is no memory between calls; restate the baseline in full each time`。每次都要把"不许变"的项全枚举：主体几何、机位高度与角度、主体在画面中的大小与位置、光向、每个命名子元素及其位置、按名或 hex 的调色板、嵌入文字。→ 判据：看不清的色号枚举不出来，先看基线图再写。
- **单点变化放最后一句，前面逐字节不动**：`Write out everything that must not change, then put the single change in a final clause`；同一批多条只改那一句。**全员都要变的**（换装、剪发）不算 delta：先当 hero 的 delta 跑一次、批准为新基线，再把集合锚到新基线，否则参考图与枚举描述的是两种样子。
- **永远锚到同一基线，不要串联输出**：`Chaining a set output to output: drift compounds`。第 N 条要用第 1 条（已批准基线）当参考，不是用第 N-1 条。
- **与 §r1485B（渐进摘要）/ 上下文类条分工**：那条管文本层压缩，本条管多模态生成层的"同一性"怎么锁。

来源：GitHub `scenario-labs/skills`·`skills/scenario-consistency/SKILL.md`（SHA `d5febb3ff43f7b64a387ab387341b4359cbd3985`，2026-12-22 r1528C 经 GitHub MCP 实拉；英文串逐字命中）。

## r1529A-2 · 记忆召回的可见面要按"追问依赖度"分级：三档查询模式 × 六档提示风格，共用 4,000 字符预算

- **查询模式选"还答得上追问的最小一档"**：`message`（只给最新用户消息，最快、最偏稳定偏好）→ `recent`（加最近几轮尾巴）→ `full`（全部历史在预算内任取）。官方建议 `Pick the smallest mode that still answers follow-ups well`，超时随档位放大（message 起 3000–5000ms，recent/full 约 15000ms）。→ 判据：追问简单就降档，别默认给全量历史。
- **所有模式共用 4,000 UTF-16 字符预算，且"当前消息优先且完整保留"**：先保当前消息原文，剩余空间给**最新**的合格历史；放不下时先丢更老的，并在只放进一部分历史时留**显式省略标记**；若当前消息本身就超预算，则**留开头和结尾、中间打省略标记**。→ 判据：只给召回子代理截断、给答题模型的仍是原始请求，所以"截断"不能改变用户问题本身。
- **提示风格是"要多想给"的旋钮，六档**：`balanced`（默认）/`strict`（最不主动，最少串味）/`contextual`（最看重连续性）/`recall-heavy`（较弱但合理的匹配也给）/`precision-heavy`（不明显就答 `NONE`）/`preference-only`（只记喜好、习惯、口味、反复出现的个人事实）。
- **档位有默认映射，显式配置可覆盖**：`message → strict`、`recent → balanced`、`full → contextual`。→ 判据：先按映射起步，再按"漏召回还是串味"单向调一档，不要一次改两处。
- **模型解析是一条有序链，链断就整轮跳过召回**：`config.model` → 当前会话模型 → agent 主模型 → `config.modelFallback`（仅是最后兜底，不是出错时的运行时切换）。一个都没解析出来就跳过本轮召回，不硬凑。→ 判据：召回这条支线可以"宁可没有"，不能"用错模型乱给"。
- **与 §r1528C-1 分工**：那条管生成内容的一致性提示，本条管"检索侧给模型看多少、看多严"。

## r1530B-1 · 用户偏好文件的三条写作纪律与"从中间截断"的真实后果 · 来源：concepts/user-model，r1530 实拉

- **★一条一项、祈使句开头、只写会改变行为的**：每条当前指令一行，以 `Always` / `Never` / `Prefer` 这类祈使词起头，一条只含一个行为指令；只存"能提升协助质量"的细节，不把文件写成档案，更不存秘密。判据：**观察式描述（"用户似乎喜欢简洁"）无法执行**，写成"Prefer concise progress updates"才有约束力。
- **★改偏好要就地取代，不许并存矛盾**：新偏好替换原有小节里的那条旧指令；历史要留就落到当日记忆文件。判据：**两条互相矛盾的指令同时在场，模型会按上下文随机选一条**——这类漂移最难复盘。
- **★配额统计包含注释与已被取代的条目**：上限 4000 字符，**HTML 注释和旧条目一并占额**；超预算的共享文件**从中间截断**（活跃指令可能正好落在那段被切掉），个人文件则**整体不加载**。判据：**"把旧条目注释掉"不省额度**，注释掉的条目仍在吃预算、仍在把真指令往切口推。
- **★共享文件与个人文件是两个加载源，覆盖关系单向**：默认各自 workspace 一份；要多 agent 共用就把文件放在自己的目录并用 `sharedUserDir` 指过去——但**workspace 文件工具与 UI 都看不见它**，缺失时 agent 静默无偏好文件、只留一条警告。加载顺序是共享 → 属主/创建者，**个人偏好只覆盖偏好，项目规则与安全策略不动**。判据：**"改了却不生效"先查加载源**，再去怀疑模型。
- **★这是提示选择，不是文件系统保密**：workspace 工具、受信插件、共享转写、历史回复都可能把它暴露出来。判据：**任何"只给模型看"的说法都不成立**，凭据与隐私信息一律不进这类文件。
- **提升层**：工作流（偏好文件维护）/ 可复用 Skill（用户档案写作规范）。触发词：imperative directive、one behavioral instruction、supersede in place、4000-character cap、truncated from the middle、sharedUserDir invisible to file tools、prompt selection not filesystem secrecy。

## r1532B-3 · 时间不要写进系统提示词：日期与时区走"当轮运行时上下文"，实时钟留给工具 · 来源：docs.openclaw.ai `concepts/timezone`（2,976 B），r1532B 实拉

- **★全系统只给模型一个参考时间**：原文 `standardizes timestamps so the model sees a single reference time instead of a mix of provider-local clocks`。→ 判据：**同一轮里出现两个时区的时间戳，模型就会算错间隔**；要么统一，要么明确标注每个时间戳的来源时区。
- **★三个面各管一件事，别混成一个**：① 消息信封（`[Signal +1555 Sun 2026-01-18 00:19:42 PST] hello`）给的是**人类可读的本地时间**，默认取宿主时区；② 工具载荷**永远同时给 UTC 字段与 provider 原生时间**，不可配置；③ 运行时上下文的 `Temporal Context` 块只给**当轮本地日期与时区**。→ 判据：**要算时间差用 UTC，要跟用户对话用本地时间**，别拿一个面去顶另一个面的活。
- **★日期与时区走当轮上下文，不进系统提示词——为了前缀缓存能复用**：原文 `The date and zone travel in the current-turn runtime context, outside the system prompt. Day rollover updates that context while preserving the complete system prompt and earlier conversation bytes for prefix-cache reuse`。→ 判据：**会随时间变的字段一律放到"每轮可变的尾部"**；塞进系统提示词，日切一次就把整个缓存前缀作废。
- **★上下文里故意不给实时钟**：需要精确当前时间时**调工具**（`session_status` 之类）拿，而不是让提示词里挂一个会过期的时钟。→ 判据：**"日期"可以预置，"时刻"必须现查**——预置的时刻在长回合里必然失真。
- **★不配置就运行时解析宿主时区，不写配置**：`userTimezone` 未设时用 `Intl.DateTimeFormat().resolvedOptions().timeZone` 解析，**同一解析结果**同时用于消息信封、排队的系统事件、提示里的本地日期、心跳活跃时段。→ 判据：**一处解析、四处一致**；四个地方各自算，跨零点必然互相打脸。
- **★12/24 小时制没有独立开关**：渲染跟随宿主操作系统与区域设置。→ 判据：**别为显示格式造配置项**，宿主已经有答案。
- **判重**：本条管**时间在提示面上的放置位置（运行时上下文 vs 系统提示词）、三个时间面分工、实时钟现查**；与 §"平台/界面不是身份"（切换界面用一次性注记保前缀）同族但不同轴：那条管**身份类可变信息**，本条管**时间类可变信息**，重叠约 25%。
- **提升层**：工具（时间面设计）／工作流（时区一致性）／可复用 Skill（可变信息放置决策单）。触发词：single reference time、envelopes vs tool payload vs runtime context、Temporal Context 不进系统提示词、day rollover 保前缀缓存、实时钟现查、userTimezone 未设走宿主、无 12/24 开关。

## r1532C-3 · 工具面要有"使用频次排序 + 每轮按需裁剪"，但裁剪只能减可选、不能加权限 · 来源：docs.openclaw.ai `concepts/experimental-features`（30,970 B），r1532C 实拉

- **★索引列不全时按"常用＋最近"排序，且必须留新工具的位置**：有界提示索引装不下全部工具时，把高频与近期用过的排前面；**每个索引都预留一部分位置给最近 14 天内首次提供的工具**，核心编码工具位置固定。→ 判据：**纯按频次排序会造成马太效应**——新装的好工具永远排不上队，也就永远攒不到频次。
- **★只有成功调用计分，半衰期 14 天**：失败、取消、待定、由客户端代为执行、隐身会话里的调用**都不计分**；MCP 工具按**精确的目录 ID**（如 `mcp:granola:granola__list_meetings`）计分，**改个服务名就等于从零开始攒历史**。→ 判据：**把失败也算进"常用"，等于奖励爱报错的工具**。
- **★子 agent 继承父的排序，但只限自己有的工具**：它的调用记在**运行它的那个 agent** 名下。→ 判据：**继承排序可以，继承工具面不行**——子 agent 仍然只看到自己的工具。
- **★排名是"冻结"的，不是实时的**：直到新会话/重置、压缩、模型或路由变化、harness 变化才重新计算；**开关的切换也要等到这些时点才生效**，关掉开关**保留已存的分数**。→ 判据：**排序变化要绑在明确的边界上**，否则同一轮里工具顺序抖动，会破坏前缀缓存也破坏可复现性。
- **★统计只存 ID、分数、时间戳**：不带参数、不带结果、不带会话 ID；行在最后一次计分后 **90 天**过期；**重复导入不会重复计数**，实时记录过的调用会被跳过；报告里要列出**排除项、错误、未知工具、以及扫不到的历史**，名字有歧义的 MCP 调用按未知工具上报。→ 判据：**统计面本身就是隐私面**；"扫不到的历史"必须显式报出来，否则用户会以为统计是全量的。
- **★对话式工具裁剪：先问"这条消息需要工具吗"，只减不加**：在主语料请求之前，让决策模型判断最新消息是否需要工具；**明确不需要时**才省略可选工具，**永不授予被拒的工具、也不移除必需工具**，下一轮恢复常规工具集；判定阈值是**两个答案的概率都低于 0.35** 才省略。→ 判据：**裁剪是省 token 的手段，不是权限手段**——两者一旦混在一起，就会出现"这次没给工具所以做不了"的假故障。
- **★不确定就保留，且有硬预算**：请求＋保留对话 **6,000** UTF-16 单元、加上 hook 文本 **8,000** 单元、时间预算 **500 ms** 不可配；**超时、报错、答案不确定、请求超限一律保留常规工具**；跳过续写、内部事件、排队中的 steer、待定工具工作、以及 hook 设了 `toolsAllow` 的回合。→ 判据：**裁剪失败必须回落到"全量工具"**，任何"裁错了就少个能力"的默认都是把省 token 变成功能故障。
- **判重**：本条管**工具索引排序的新工具保留位、计分口径、冻结时机、统计隐私面、按轮裁剪的只减不加**；与 §r1264B-3（注入面字段契约）、§r1502B-1（权限层定位）不同轴：那条管权限在哪一层被关，本条管**工具怎么被看见与被排序**，重叠约 25%。
- **提升层**：工具（工具面排序与裁剪）／工作流（每轮工具面决策）／可复用 Skill（工具面预算与保留位设置单）。触发词：usage-ranked index、14 天保留位、只算成功调用、14 天半衰期、MCP 精确 ID、排名冻结时点、90 天过期、重复导入不重算、conversational tool filtering、只减可选不加权限、0.35 双阈值、超时就保留。

## r1536A-1 · 缓存不是一个开关而是有寿命的资源：保活、空闲摘要、剪枝、压缩各按"缓存还剩多久"排程（来源：docs.openclaw.ai `reference/prompt-caching.md`，18,829 B，2026-12-22 r1536A 实拉；逐串命中 `When a provider does not, its hit rate is unknown, not zero` / `OpenClaw fixes the tool list and definitions at the first request of a session` / `A tool that the current turn does not allow stays listed, and the call is refused with a message` / `The last prompt was at least 50,000 tokens and the session is not near its compaction limit` / `It stops when you send a message, after a cache miss or error, after 12 hours, or when its cost would reach half the cost of writing the cache again` / `When a session with a last prompt of at least 150,000 tokens stays idle, OpenClaw writes a summary while the cache is still warm` / `The cache has expired: OpenClaw compacts the session with that summary` / `The cache is still warm: OpenClaw discards the summary and uses the full history` / `Automatic compaction sends its summary request as the session's next normal request, so it reads the cached history` / `Removes old tool results from context after the cache expires, so the next request does not cache them again`）

- **★命中率未知≠0**：只有 provider 回报 `cacheRead` / `cacheWrite` 才有读数；provider 不报时命中率是**未知**，不能写成 0 去论证"缓存没用"。
- **★前缀的稳定期由会话决定**：工具清单与定义在会话**首个请求**就定型，之后不增删——本轮不允许的工具仍列在表里，调用被**拒绝**而不是被摘掉；`toolsAllow`、按组、按发送者的限制同理。改了工具定义要等压缩、`/new`、换模型或换策略才生效。
- **★重建提示只有这几种触发**：`/new` 或 `/reset`；会话被压缩；换模型/供应商/API/base URL/runtime/工具模式/个人配置；会话从默认工作区迁进项目。改技能、工作区文件、权限只是"追加一条更新"，想让模型拿到全新提示要 `/compact` 或 `/new`。同 agent、同路由、同凭据的新会话可以复用上一会话缓存的系统提示与工具。
- **★保活是有门槛的省钱动作，不是常态化**：上一轮提示 ≥ 50,000 tokens、路由缓存寿命在 5 分钟到 1 小时之间、用内置 runtime、`cacheRetention` 非 `none`、fast mode 非 `auto`、且最近真有人用过，才发保活请求；发消息、未命中、报错、满 12 小时、或保活成本将达"重写缓存的一半"即停。保活不写进转录。
- **★空闲摘要走双分支**：提示 ≥ 150,000 tokens 的会话空闲时**趁缓存还热**先写摘要（并做记忆刷写）；下次回来时——缓存已过期就用摘要压缩（日志 `Idle compaction applied`），缓存仍热就**丢弃摘要**改用全历史。等于"提前算、用不用看现场"。
- **★压缩请求站在缓存上还是另起一刀，成本差一截**：自动压缩把摘要请求当成会话的**下一条普通请求**发出，因此读到缓存历史；手动 `/compact` 与会话溢出恢复是**独立请求**，不读缓存。
- **★`cache-ttl` 剪枝与缓存对齐**：缓存过期后再剔除旧工具结果，避免这些内容在下一轮被**重新缓存**一次。
- **判据**：把"何时压缩、何时保活、何时新开会话"当**排程问题**算，别当 prompt 措辞问题调。要换模型/思考档就新开会话，别在长会话里改。
- **提升层**：工具（缓存寿命读数与开关）／工作流（压缩与保活的时机编排）／可复用 Skill（会话排程清单）。

## r1557B-1 · 侧问看到的是"最后一个已完成回复"的快照，不是活上下文（来源：docs.openclaw.ai `releases/2026.12.17`（68,535 B，2026-12-23 r1557B 一手实拉）；逐串命中 `If your agent is busy, the copy ends at the last completed reply` / `Show context reveals earlier messages the agent can see even when hidden` / `Neither your question nor the answer goes back to the original chat automatically` / `Closing the pane doesn't delete a saved Side chat`）
- **★旁路提问复制的是快照，边界落在"最后一个已完成回复"**：主任务还在跑时开侧问，拿到的上下文**止于上一条完整回复**——不会截在半个工具调用或半段流里。判据：任何"旁路问答"都要先定这条切点，否则子问题会基于残缺现场。
- **★可见范围要能显式展开**：`Show context` 把"agent 实际能看到但界面隐藏"的早期消息也翻出来；默认不展开时，用户以为的上下文往往比真实的小。
- **★问答默认不回流**：侧问的问题与回答都不会自动写回原会话；关面板也不删已保存的侧聊，仅 Incognito 只存内存。
- **判据**：侧问 = 只读快照 + 默认不回灌 + 可显式查看真实可见集。三件缺一件就会污染主线或让用户误判模型知道什么。
- → **提升层**：工具（旁路问答边界）/ 工作流（不打断主任务的自查）。触发词：side chat、Ask in side chat、last completed reply、Show context、不回灌主会话。

## r1557C-3 · 提示里被省略的技能不等于不可用：计划/钩子触发的运行要能自己检索回读（来源：docs.openclaw.ai `releases/2026.12.16`（60,156 B，2026-12-23 r1557C 一手实拉）；逐串命中 `Scheduled and hook-triggered runs can search and read their saved skills again when resuming a session, even if the shortened prompt omits those skills`）
- **★精简提示省略技能清单，但技能仍须可查回**：恢复会话时，计划任务/钩子触发的运行即使提示里没列这些技能，也应能**搜索并读取已保存的技能**。判据：能力可用性由"能不能检索到"决定，不由"提示里写没写"决定。
- **★因此技能描述要能被检索命中**：description/触发词是唯一的检索入口，写成空话等于自废入口（与"description 非空"门禁同源）。
- **★反过来说：提示里列了但取不到，比没列更糟**——模型会按名字硬编调用，失败后反复重试。
- **判据**：把"技能可见性"与"技能可获取性"分开设计——可见性可裁，可获取性不可裁。
- → **提升层**：工具（技能检索入口）／工作流（压缩提示下的能力兜底）。触发词：shortened prompt、omits skills、search saved skills、技能可获取性。

## r1558A-2 · 检索命中的是"索引摘要"不是"指令正文"：先打开命中文件读全文再动手，只有文件读取器时按命中给出的路径读（来源：docs.openclaw.ai `releases/2026.12.18`（正文 296,580 B / sha256 9e6c5f50b5035188，2026-12-23 r1558A 一手实拉）；逐串命中 `Directs agents to read a matching skill's full instructions before acting on a search result, using its file location when only a file reader is available`）
- **★命中 ≠ 已读**：检索结果只证明"有这条技能"，**不证明你已经知道它要求什么**；照摘要就动手，等于拿目录当正文。→ 判据：任何"按某某技能做"的动作之前，必须打开该技能文件读全文。
- **★只有文件读取器时的回退路径要写死**：模型若没有搜索工具、只有 file reader，就用命中里**给出的文件位置**直接读，不要退回"凭记忆复述"。→ 判据：能力降级时给的是**替代取数路径**，不是替代承诺。
- **★这条与"description 是唯一检索入口"配对**：入口负责"找得到"，全文负责"做得对"；只优化 description 而不保证读全文，命中率越高错得越快。
- **判据**：把技能使用拆成三段可查证据——命中记录、读到的文件路径、按其中哪条做的；缺第二段就是没读。
- **判重**：§r1557C-3 管"提示省略仍可检索回读"（可获取性），本节管**命中之后必须取正文**（读取闭环），重叠约 35%。
- → **提升层**：工作流（命中→读全文→执行的三段证据）／可复用 Skill（技能调用自检三问）。触发词：search result ≠ skill instructions、read full skill file、file location fallback。

## r1559A-3 · 让摘要型工具"抽字段"而不是"逐字转录"：要求原样返回，等于要它复述全文（来源：GitHub `google/skills`（官方 Agent Skills 集合）·`skills/developers/finding-google-skills/SKILL.md`（SHA 7dc7d1d3d57ae0cd278e33b05a8a033289f5bbd2，2026-12-23 r1559A 经 GitHub MCP 实拉全文）；逐串命中 `If only a summarizing fetch tool is available, phrase the request as extraction, not transcription` / `List every entrypoint field in this document, one per line, exactly as written` / `Requesting it verbatim returns nothing usable`）
- **★两种问法的差别**：`把这份文档原样返回`（transcription）→ 摘要型工具会压缩、改写、给"要点"，结果不可用；`列出文档里每个 entrypoint 字段，每行一个，原样照抄`（extraction）→ 它只做抽取，反而能逐字拿到。
- **★判据**：需要机器可用的字面量（URL、ID、字段名、命令）时，指令必须写成**"抽哪个字段 + 每行一个 + 原样"**三件套；写成"给我全文/原样返回"是自找压缩。
- **★同一份内容换个工具就换问法**：有原生下载就走文件；只有摘要型抓取工具时，先降维成字段清单再抽，不要指望它搬运长文本。
- **判重**：r1558A-2 讲"命中≠正文、要打开文件读全文"（读哪里的问题）；本条讲**只有摘要工具时怎么问才拿得到字面量**（怎么问的问题），`extraction, not transcription` 全库 0，重叠约 25%。
- → **提升层**：工具（抓取提问模板）／可复用 Skill（字段抽取句式）。触发词：extraction not transcription、每行一个、原样照抄、summarizing fetch。

## r1560B-2 · 分层规格用"全局真相 + 局部只写偏差"，禁改主文件的开关要显式授权（来源：同上（`ui-ux-pro-max-skill`·SKILL.md Step 2b，2026-12-23 r1560B 实拉）；逐串命中 `MASTER.md - Global Source of Truth` / `Folder for page-specific overrides` / `a new page file is created without changing Master` / `an existing page file is skipped unless --force is explicitly authorized` / `Read design-system/<project-slug>/MASTER.md` / `its rules override Master` / `Otherwise use Master rules exclusively` / `always pass --output-dir pointed at the project root` / `files are written relative to whatever directory the tool happens to run from` / `Never use --force without explicit user authorization`；全库 `MASTER.md` 0 · `只写偏差` 0）

- **★一份主文件当唯一真相，页面级文件只写"与主文件的偏差"**：`MASTER.md` 存全项目决策，`pages/<page>.md` 只记该页不同之处；取用时**先读主文件，再读页面文件，页面规则覆盖主文件**，没有页面文件就只用主文件。→ 判据：**每页各存一份完整规格**必然漂移，改主文件时改不到副本。
- **★新建局部文件不得动主文件**：生成页面覆盖时，主文件已存在就**原样跳过**；页面文件已存在也跳过，除非显式 `--force`。→ 判据：**"重新生成"默认等于"保留既有决策"**，否则一次重跑会静默覆盖别人定的东西。
- **★`--force` 是人工授权项，不是默认便利**：条文写明"未获明确授权不得使用"；用前必须先读现有主文件，判断覆盖是否有据。
- **★持久化必须显式给输出根**：不给 `--output-dir` 时，文件落在"工具碰巧运行的那个目录"，会写歪到子目录或临时路径——落盘路径要由调用方指定到项目根。
- **判重**：与 `prompt-surface` 既有条目（谁该写进系统段/工具描述/harness 段）主题相邻但**维度不同**：那几条按"可信度与工具集"分层，本条按"作用域（全局 vs 单页）"分层并只保留偏差；`override` 在库内 80 文件多为覆盖语义，无"只写偏差 + 已存在即跳过"组合。**提升层**：工作流（分层规格读写顺序）/ 可复用 Skill（主从规格模式 + `--force` 门）。触发词：MASTER.md、Global Source of Truth、page overrides、只写偏差、skip unless --force、output-dir 必给。

## r1562A-1 · 指令面不是一条通道：人设/技能/记忆/用户档案各走各的注入路径，超限是拒不是缩（来源：docs.openclaw.ai `plugins/codex-harness/workspace-bootstrap-files`（正文 28,317 字符，2026-12-23 r1562A 一手实拉）；逐串命中 `OpenClaw replaces Codex's default model prompt with its own instructions` / `Codex loads it. On restricted turns, OpenClaw sends a copy` / `Lightweight cron turns omit skills` / `Copies in the turn are sent when a thread starts, resumes after a restart, or compacts, and when the content changes` / `Edits apply on the next turn` / `OpenClaw reloads an idle thread with the new instructions and keeps its history` / `OpenClaw adds the new text as a message instead` / `Older persona text and instructions stay in the history` / `A new subagent without inherited history can get the older text` / `Added context over 256 KiB, or a request over 32 MiB, is rejected, not shortened` / `They stay in the cached prompt and survive compaction` / `When you remove a file, OpenClaw tells Codex that it no longer applies`）

- **★同一个"指令"在宿主里至少四条通道，别当成一段文本**：`AGENTS.md` 由 CLI 自己加载（受限轮由宿主送一份副本）；人设 `SOUL.md`/`IDENTITY.md`/`USER.md` 走 thread instructions；技能清单与记忆插件指引也走 thread instructions，但**轻量 cron 轮直接省略技能**；个人 `users/<profile-id>/USER.md` 只在托管连接上逐请求追加。→ 判据：写"全局规则"前先问它属于哪条通道——写错通道会出现"主对话生效、定时任务里不生效"这种半生效。
- **★副本只在四类时点重发**：线程开始、重启后恢复、压缩后、内容变更时。没变就不重发，所以"改了文件但没到重发时点"不会立刻生效。→ 判据：**别把"文件已改"当成"模型已知"**，验收要等到对应时点或触发一次内容变更。
- **★编辑生效有三条路径，必须知道自己在哪条**：空闲线程→**带新指令重载并保留历史**；线程正被后台命令/子代理占用或在 incognito→**把新文本当一条消息追加**（不是替换指令）；旧人设文本**仍留在历史里**，且"没有继承历史的新子代理"可能拿到**旧版本**。→ 判据：改完规则要确认"是重载还是追加"，涉及子代理时还要确认它继承的是新还是旧。
- **★超限直接拒，不静默缩短**：新增上下文 >256 KiB 或整请求 >32 MiB 会被拒绝（`rejected, not shortened`），处理办法是**减预算/少挂附件**，不是让它自己截。→ 判据：长指令面要在写入前算体积，别指望运行时帮你压。
- **★技能/人设/记忆指引留在缓存提示里并活过压缩，删文件要显式告知"不再适用"**：这类内容不随压缩丢失；删掉后宿主会主动告诉模型该文件失效——所以"删了就等于没教过"是错的，历史里还在。
- **判重**：`rejected, not shortened` 0 · `Older persona text` 0 · `Lightweight cron turns omit skills` 0 · `survive compaction` 仅本条；与 §r1235A-1（cron scratch 的 256 KiB 上限）同为体积闸但对象不同（静默上下文 vs 注入指令面），重叠约 20%；与 §r1557C-3（提示省略仍可回读）分属"注入通道"与"可获取性"两轴。**提升层**：工作流（改指令前的通道判定 + 生效路径确认）／可复用 Skill（注入面自检四问）。触发词：bootstrap files、thread instructions、reload idle thread、rejected not shortened、256 KiB、轻量 cron 省略技能。

## r1562B-2 · 运行中插入的消息是"并进当前轮"，不是"下一轮的第一句"：静默窗合并、拒收退回、确认不重发（来源：docs.openclaw.ai `plugins/codex-harness/queue-and-feedback`（正文 27,398 字符，2026-12-23 r1562B 一手实拉）；逐串命中 `With the default messages.queue.mode: "steer"` / `a message you send during a turn goes to the running Codex turn` / `OpenClaw waits for a short quiet period, then sends the messages together, in order, with their images` / `If Codex rejects the message or an attachment can't be prepared, the message waits for the next turn` / `During /codex review and manual compaction, messages wait until the turn ends` / `During automatic compaction, steering still works` / `If OpenClaw can't confirm that Codex recorded a message, it doesn't send it again` / `Recorded doesn't mean the model has read it yet` / `To queue messages by default, use /queue followup`）
- **★默认是"插话"不是"排队"**：`messages.queue.mode` 默认 `steer`，回合中发的消息进入**正在跑的那一轮**；宿主等一小段静默期，把这段时间的消息**按序合并**（连同图片）一起送。→ 判据：连续补充几句会被合并成一段，别按"每句独立生效"来写指令。
- **★两条"退回下一轮"的路径**：模型拒收该消息、或附件准备失败 → 消息等下一轮；`/codex review` 与**手动压缩**期间消息也等到回合结束（**自动压缩期间 steer 仍生效**）。→ 判据：关键补充发出后要确认是"已并入"还是"还挂着"，别假设已看到。
- **★确认不了就不重发，但"记录 ≠ 已读"**：宿主无法确认模型是否记录该消息时**不会重发**（避免重复）；原文明确 `Recorded doesn't mean the model has read it yet`。→ 判据：怀疑丢消息时先看会话记录再决定是否补发，盲目重发会造成重复指令。
- **★要真排队得显式切换**：`/queue followup`、`/queue collect` 才把默认行为改成排队。→ 判据：多步任务想"等这轮完了再按序处理"，先改队列模式。
- **★诊断上传是可审计的向外发送**：批准 `/diagnostics` 时会把该线程（及其子代理）日志经 harness 的 feedback 功能发给厂商，回复里列出通道、会话 ID、线程 ID 与 `resume` 命令；拒绝或忽略则**什么都不发、也不显示 ID**。→ 判据：把"诊断"当本地操作是错的，它是一次带清单的外发。
- **判重**：`queue-and-feedback` 0 · `steer` 0 · `Recorded doesn't mean` 0；与 §r1562A-1（注入通道）分属"静态指令面"与"运行期消息流"，重叠 <15%。**提升层**：工具（队列模式与退回条件）／工作流（补发前的确认顺序）。触发词：steer、/queue followup、quiet period、waits for the next turn、recorded not read、diagnostics upload。

## r1566A-3 · 频道历史的重建口径：每轮现取 + 三类排除 + 读失败不阻断（来源：docs.openclaw.ai `channels/discord/sessions-and-events`，272,287 B HTML，2026-12-23 r1566A 一手实拉）

- 每轮从平台现取最近历史（重启后亦然），剔除会话起点前消息、自身输出、已回答请求 → 常少于 limit，属设计。
- 线程只读线程不读父转录；父频道上下文不会自动继承。
- 历史读取失败：记日志、继续本轮；缺历史按信息不足回答并标注。
- 频道补充上下文（topic 等）按 untrusted 进入；白名单只管触发权，不做脱敏。
- **提升层**：工作流／可复用 Skill。

## r1567B-2 · "安静模式"不是全关：工具行可以藏，审批、自写进度、计划行必须露（来源：docs.openclaw.ai `plugins/sdk-channel-plugins/message-adapter` 285,410 B HTML / 762 词，2026-12-23 r1567B 一手实拉；逐串命中 `When tool rows are turned off, still show approval requests, authored progress text, and plan rows` / `Hide intermediate tool failures and nonzero command exits` / `Final task errors use normal error delivery` / `Return true after visible progress was accepted, and false when nothing was visible or delivery is still pending` / `void counts as visible` / `progressRequiresReply: true in the reply options when drafts are on by default, so quiet turns stay private`）

- **★安静模式的"必留三样"**：工具行关掉时，**审批请求、自写的进度文本、计划行**仍然要露出。→ 判据：**用户看不到工具细节可以，看不到"它在等谁批准"和"它打算做什么"不行**。
- **★"中间失败"与"最终错误"分级处置**：**中间的工具失败与非零退出码隐藏**；**最终任务错误走正常错误投递**（不能也藏）。→ 判据：把中间失败全藏会让过程看起来完美、结论却错；把最终错误也藏则是欺骗。
- **★"进度可见"的返回值是事实声明，不是习惯**：`true` 只在**可见进度确实被接受**后返回；什么都没露出来、或投递仍挂起时返回 `false`；**返回 void 视为可见**。→ 判据：**用固定 `true` 糊过去，会让上层以为用户已经看到**。
- **★草稿默认开着时，静默回合要显式声明"需要回复"**（`progressRequiresReply: true`），否则"安静"会变成不回复；审批与媒体仍照常投递。
- **提升层**：工作流（可观测性分级）／输出校验（进度声明的真假）／可复用 Skill（"安静模式三必留"）。
- **判重**：`quiet progress` 0 · `tool rows` 0；与既有"工具行/进度呈现"条款（§r1512 系列）分工：那些管**是否呈现**，本条管**关掉之后哪些必须留、返回值怎么算**，重叠 <20%。

## r1568B-2 · 引用的"出处"是有寿命的：来源标识两分钟过期、被编辑即作废（来源：docs.openclaw.ai `plugins/google-meet/tool-and-modes`，1,068 词，2026-12-24 r1568B 一手实拉；逐串命中 `When the request comes from meeting chat or captions, pass the sourceId from the context. Do not remove it` / `Direct operator commands may omit it` / `A sourceId expires two minutes after OpenClaw first sees the message` / `Edits and page changes also make it invalid` / `Call participation_context again for a new one`）

- **规则**：动作请求若来自"会议聊天/字幕"这类**转述来源**，必须把上下文里的 `sourceId` 带上、不许剥掉；**只有操作者本人直接下的命令可以省**。
- **寿命**：`sourceId` 在系统首次看到消息后**两分钟**过期；**消息被编辑、页面发生变化**都会让它失效。失效后要重新取上下文拿一个新的，不能沿用。
- **为什么值得抄**：这是"把外部内容当数据"的**时间维度补充**——既有条款解决了"谁说的"（身份），这条解决"什么时候说的"（时效）。陈旧的引用被当新指令，等于让两分钟前的一句话获得永久授权。
- **配套**：空动作清单＝当前不可做（不是重试信号），与 §r1567B-2 的"安静模式"分层：那条管"该不该说"，本条管"该不该信这条来源"。
- **判重**：`participation_context` 0；全库 `sourceId` 7 文件（均为接口字段名）；"间接注入/把外部内容当数据"89 文件 219 处，重叠约 30%，**增量是"来源标识自身失效条件"**。
- **提升层**：工作流（输入准入）／工具（sourceId 透传）／可复用 Skill（引用会过期）。触发词：sourceId、两分钟过期、编辑即失效、operator 可省、空清单。

## r1572C-1 · 凭据有两种交付姿态，只有一种真的不进模型可见文本（来源：docs.openclaw.ai `releases/2026.8.1/security-and-privacy`，8,384 词，2026-12-24 r1572C 一手实拉；逐串命中 `separates Protected values from Agent-readable environment values` / `destination-bound substitution can keep a protected credential out of plaintext configuration and model-visible text` / `Agent-readable values are a separate grant for Gateway-hosted commands and can still be printed or transmitted by the command that receives them` / `Secret Store values are not encrypted at rest` / `Raw sockets, containers, remote nodes, provider-native harnesses, plain HTTP, and WebSockets stay outside that path` / `Common credential and signed-parameter patterns are now redacted`）
- **★"受保护值"与"agent 可读值"是两种授权，别混用**：受保护值只经**目的地绑定替换**注入到**已批准的网关侧 HTTPS 请求**里，**不进明文配置、不进模型可见文本**；agent 可读值则是**直接授予进程**，接收它的命令**照样可以打印或外传**。要"模型见过但拿不到"，只能用前者。
- **★目的地绑定替换的覆盖范围很窄**：只对**网关托管、其子进程遵守代理设置**的 HTTPS 命令生效。**裸 socket、容器、远端节点、厂商原生 harness、明文 HTTP、WebSocket 全在这条路径之外**——这些通道里出现的凭据就是明文。
- **★密钥库本身不加密落盘**：安全性**取决于状态目录的文件系统权限**。所以"用了 Secret Store"不等于"泄露已防住"，机器被人拿到就等于密钥没了。
- **★遮蔽是分层的，且要覆盖"失败面"**：常见凭据与签名参数在**日志、诊断、agent 错误、Control UI 失败提示**里统一脱敏；会话历史还会**移除内联媒体字节、本地路径、私有 shell 行、复制的提示上下文、投递失败载荷**。最容易漏的正是错误信息与失败载荷。
- **★敏感能力默认关，且要双门**：额外功能统计、已装应用明细、健康摘要都要求**显式选择**（健康类还压两道默认关闭的门）；位置类默认开但要能关。判据：**"默认关"才是敏感项的默认姿态**，默认开的东西必须写进隐私说明。
- **判重**：`Secret Store` 0 · `destination-bound` 0 · `model-visible text` 0 · `redacted` 0。与 `credential-scoping`（"agent-readable env / write-only / no reveal RPC"）分工：那边讲**凭据作用域与写入方向**，本条讲**交付姿态与替换边界**。重叠约 25%。**提升层**：工具（凭据交付选型）／工作流（隐私清单）／可复用 Skill（"受保护 vs 可读"两档）。
- 触发词：Protected vs Agent-readable、destination-bound substitution、替换只限网关 HTTPS、密钥库不加密、失败载荷也要脱敏。

## r1573C-1 · 拦截点要卡在"进模型之前"与"动作之间"：附加内容（图片）先过策略、页面导航先判策略地址，例外必须写死（来源：docs.openclaw.ai `releases/2026.11.4`，7,562 词，2026-12-24 r1573C 一手实拉；逐串命中 `Adds image inspection to policy plugins so they can block a run before those images reach the model` / `Blocks page-initiated document navigation to policy-blocked addresses between actions in connected browser tabs where OpenClaw has performed a guarded navigation or action, subject to the same-origin exception below` / `On direct connections, HTTP(S) documents can still navigate to the current frame or page origin between actions, even if a later policy change blocks that origin. This exception does not apply with an explicitly configured browser proxy` / `Actions in progress use their own checks; fetches and other subresources are outside this document-navigation check`）
- **★"进模型前"才算拦截点**：策略要在**图片还没到模型**时就能阻断整次运行——等到模型侧再过滤，内容已经进了上下文。判据：**附加内容（图片/附件）与文本同一道闸，且位置在网关侧、模型之前**。
- **★"动作之间"是第二个拦截窗口**：受控导航/动作之后、下一个动作之前，**策略所禁地址的页面自发起跳转**要挡住。不是只在"发起动作的那一刻"检查。
- **★例外要写死三层，不许解释成"基本都放行"**：① **同源例外**——直连时 HTTP(S) 文档仍可跳到当前帧/页的同源地址，即便后续策略已禁该源；② **配了浏览器代理则同源例外失效**；③ **进行中的动作走它自己的检查；fetch 与子资源不在这条文档导航检查范围内**。
- **★判据**：把拦截点画成时间线——"内容进模型前 / 动作发起时 / 动作之间 / 子资源"四格，每一格必须明确"查/不查"，空格子就是漏洞。
- **判重**：`policy-blocked` 0 · `same-origin` 18 处均为浏览器同源策略的泛用语境、无"策略禁址+同源例外"判据 · `image inspection` 0。与 §r1572C-1（受保护值不进可见文本）分工：那条管**秘密外泄**，本条管**内容与导航的准入**。重叠约 20%。**提升层**：工具（策略拦截点）／可复用 Skill。
- 触发词：进模型前拦截、图片先过策略、动作之间导航、同源例外、代理使例外失效、fetch 不在检查内。

## r1574A-1 · 能力与提示必须同源：给"对象参数形状"而不是工具名，只读态不写保存指引，能力探测回调用者真值（来源：docs.openclaw.ai `releases/2026.11.8`（正文 7,687 词，2026-12-24 r1574A 一手实拉）；逐串命中 `Includes explicit object argument shapes for Knowledge lookup, search, and remember tools in the memory prompt so agents invoke them reliably` / `while omitting save guidance in read-only prompts` / `Fixes knowledge_status reporting writesEnabled as false on a brand-new unprovisioned Knowledge store` / `reflecting the caller's actual write access so models do not stop before saving` / `Fixes Memory Wiki searches ending with a period returning no pages while keeping internal dots such as config.yaml intact`）

- **★给"形状"而不是给"名字"**：记忆提示里要写出 lookup / search / remember 三个工具**各自的对象参数形状**，模型才稳定调得对；只写"用 search 工具查"，模型仍会自己编参数名与嵌套层级。
- **★提示与权限必须同源**：**只读提示里删掉保存指引**——写了"记得保存"而实际不可写，等于每轮埋一次必然失败的动作，还会让模型把失败归因到别处。
- **★能力探测报"调用者视角"的真值**：全新未初始化的存储不能把 `writesEnabled` 报成 false，要报**调用者实际有没有写权限**，否则模型在动手保存之前就自我阻断（探测接口是决策输入，不是体检报告）。
- **★归一化按位置不按字符**：以句号结尾的检索词要先剥尾部标点才能命中，但 `config.yaml` 里的内部点必须保留——先剥尾、再解码，别做全局清洗。
- **判重**：全库 `explicit object argument shapes` 0 · `read-only prompts` 0 · `writesEnabled` 0。与 §r1344C-1（单工具用法写进它自己的 schema 描述）分工：那条管"放哪一层"，本条管**形状写不写、只读态写不写保存、探测报谁的权限**，重叠约 35%（增量：形状 / 只读 / 探测口径三点再加尾部归一化）。**提升层**：模型（提示与工具契约一致）／工具（能力探测口径）。
- 触发词：参数形状、对象参数、只读提示别写保存、writesEnabled、能力探测报谁、句末点号归一化。
## r1575A-1 · 一次性上下文的作用域是"下一条消息"，且随草稿与重试存活、但不重复注入（来源：docs.openclaw.ai `releases/2026.12.9`，14,194 词，2026-12-24 r1575A 一手实拉；逐串命中 `Lets you attach app resources and one-time plugin context for your next message directly from the composer` / `keeping captured context with saved drafts and retries without repeating it on later messages`）
- **★作用域＝下一条消息，不是整个会话**：从输入框挂上的应用资源与一次性插件上下文，只为**接下来那一条**消息服务；把它当会话级注入，会让后面每轮都带着一份过期材料。
- **★要活过草稿与重试**：保存草稿后上下文跟着走，发送失败重试时复用同一份，**不因重试而重复叠加**；后续消息不再重复注入。
- **★判据三问**：①这份上下文对几条消息有效？②存草稿后还在不在？③重试会不会变两份？答不全就别让它进发送链路。
- **判重**：全库 `一次性上下文` 3 处均为"缓存写入/记忆写选"轴（一次性上下文不要写缓存、临时材料别永久化），重叠约 35%。**提升层**：模型（注入边界）／工作流（草稿与重试的重放语义）。触发词：下一条消息、一次性上下文、草稿携带、重试不重复。

## r1576A-3 · 多 agent 并行时草稿按 agent 隔离：切走不丢、也不串（来源：docs.openclaw.ai `releases/2026.12.19`，11,782 词，2026-12-24 r1576A 一手实拉；逐串命中 `Keeps personal instructions marked as saved when you switch agents during a save. Any edits you make while waiting stay in the draft for the original agent` / `Choosing the current model or runtime again no longer triggers an unnecessary save or dims the picker` / `The current runtime stays visible even if it is no longer offered for new selections`）

- **★草稿的归属是"发起编辑的那个 agent"，不是"当前页面的 agent"**：保存过程中切到别的 agent，正在改的内容必须落回**原 agent 的草稿**，且原 agent 的"已保存"标记不能被这次切换抹掉。判据：草稿键 = (agent, 字段)，不是 (会话, 字段)。
- **★切换不能顺手触发一次保存**：把正在用的模型/运行时**再选一遍**不应产生写入，也不应把选择器置灰——"选同一个值"是空操作。反例：每次重选都写一遍配置，等于给审计日志灌噪声。
- **★当前值即使已不在候选里也要显示**：被下线的运行时/模型仍要作为"当前值"可见可解释，否则界面会显示空白，用户以为配置丢了。
- **★并行编辑的冲突面在"等待期间"**：保存是异步的，等待回执期间用户还能继续切 agent 继续打字；这段窗口的编辑必须留痕到发起方，否则会静默丢弃。
- **判重**：全库无"草稿按 agent 隔离"条目；与 §r1574A-1（归一化按位置）分属"输入归一"与"草稿归属"两件事，重叠 <15%。**提升层：工作流（多 agent 并行编辑）／工具（表单状态归属）**。
- 触发词：草稿归属、切 agent 不丢、再选同一值不写入、当前值不可选仍显示、保存等待期编辑。

## r1576B-3 · 历史召回与未发草稿必须分仓：召回不许顶掉草稿，取数期间不许发出陈旧文本（来源：docs.openclaw.ai `releases/2026.12.18`，46,134 词，2026-12-24 r1576B 一手实拉；逐串命中 `chat retries once if a long prompt fails to load and blocks sending stale text during the lookup` / `Keeps your unsent draft and selected mention when you queue an earlier prompt during a reply` / `Prevents an earlier prompt from replacing your unsent draft and mentions when you recall it with Arrow Up, switch through several chats in the same pane and return`）

- **★召回是"借来用"，不是"换掉"**：按上键取历史提示时，当前未发送的草稿与已选 @ 提及必须**原样保留**；下键回到的应是这份草稿，而不是被历史覆盖后的空框。
- **★取数期间的发送要拦住**：历史还没加载完就允许发送，会把**上一次的旧文本**发出去。正确做法是**锁发送直到取数完成**，失败一次自动重试，两次都失败则**退回可编辑草稿**而不是清空。
- **★"排队"与"召回"是两种动作，别混写**：回复进行中把一条更早的提示排进队列，只有**被召回的那条**进队列，草稿与提及原地不动。
- **★跨会话往返也要保持归属**：同一窗格切到别的会话再回来，召回动作不得改写当前会话的草稿与提及。
- **判重**：全库无"召回与草稿分仓"；与 §r1576A-3（草稿按 agent 归属）分工：A-3 管**跨 agent**，本条管**同 agent 内历史与草稿的边界**，重叠 <20%。**提升层：工作流（输入态保护）／工具（发送闸门）**。
- 触发词：召回不顶草稿、取数期间禁发、旧文本误发、两次失败回草稿、切会话保草稿。

## r1576C-3 · 中断三律：停前先查最新历史、部分保存不吃历史、未发的动作留在输入框（来源：docs.openclaw.ai `releases/2026.12.17`，10,396 词，2026-12-24 r1576C 一手实拉；逐串命中 `Selecting Stop checks the latest history and restores Send without losing your draft if no new run is active` / `Fixes the main chat losing earlier context on your next message when OpenClaw saves a partial reply after you press Stop` / `The unsent approval stays in the composer for you to review or retry`）

- **★"停止"要先读一次真实状态再决定界面**：点停时先查最新历史——若实际已无活跃运行，就恢复为可发送，而不是把界面钉在"停止中"。判据：**按钮状态服从运行事实，不服从用户上一次点击**。
- **★部分保存不得吃掉既有上下文**：中断时代码保存了半条回复，下一次提问不能因此丢掉之前的上下文；已排队的修正保持原位，除非用户显式取消。
- **★未发出的动作（审批、发送）要留在输入框**：停止/改模型期间尚未提交的审批不得被自动发出，应回退到输入框供复查或重试——**"我点过"不等于"我确认过"**。
- **★三条合起来的判据**：中断只能**停在边界**（不产生半条副作用），不能**回退已有成果**，也不能**顺手提交待确认项**。
- **判重**：与 §r1576B-3（召回与草稿分仓）同属输入态保护，但那条管"取历史"，本条管"中断时"，重叠约 30%；全库无"停止前先查运行事实"条目。**提升层：工作流（中断语义）／工具（按钮状态机）**。
- 触发词：停止先查历史、部分保存、未发审批留框、排队修正不动、点过≠确认过。

## r1577A-1 · 排队中的消息只在内存里时，"刷新一下看看"就是最坏动作（来源：docs.openclaw.ai `releases/2026.12.16`，8,511 词，2026-12-24 r1577A 一手实拉；逐串命中 `Fixes queued web chat messages getting stuck during history updates or disappearing on reconnect` / `If browser storage is unavailable, keep the tab open without reloading until the message sends`）

- **★排队消息的持久化不是天然的**：队列平时落在浏览器本地存储里，历史刷新与断线重连是两个会把队列冲掉/卡死的时机；一旦本地存储不可用，队列就只剩内存态——**刷新标签页或关页等于丢弃尚未发出的消息**。
- **★存储不可用时的降级指令是"别动"**：官方给的处置是保持标签页打开、不刷新，直到消息发出。判据：**界面上"没反应"时，刷新是唯一 100% 丢数据的动作**，先看队列状态再决定等或重开。
- **★队列卡住与队列丢失要分开诊断**：历史更新导致的是"卡住"（还在，只是不动），重连导致的是"消失"（已丢）；前者等或重试，后者只能重打——不要用同一个动作处理两种症状。
- **判重**：全库无"前端发送队列持久化"条目；与 §r1576B-3/§r1576C-3（草稿与中断）分工：那两条管**输入框文本**，本条管**已提交待发队列**，重叠 <20%。**提升层：工具（前端队列语义）／工作流（发送纪律）**。
- 触发词：队列消息、历史刷新卡住、重连丢消息、存储不可用别刷新、待发未发。

## r1577B-2 · 边跑边纠偏只作用于"还没做的部分"：已落盘的改动不会被纠回来（来源：docs.openclaw.ai `releases/2026.12.15`，1,231,235 B / 33,919 词，2026-12-24 r1577B 一手实拉；逐串命中 `undo edits already made` / `choose Steer this reply` / `wait for a follow-up`）

- **★纠偏是前向约束，不是撤销**：运行中发一条文字消息可以改方向，但官方明说**不会撤销已经做出的编辑**。判据：纠偏话术写成"从现在起……"，别写"你刚才做错了……"——后者模型无法回滚已落盘的改动，只会嘴上认错然后继续。
- **★"插进当前回合"要显式选**：浏览器把后续消息排队时，要选 `Steer this reply` 才插进正在跑的回合，否则它只是下一轮输入。判据：想让 agent 当轮转向就选插话，想让它跑完再改就别插。
- **★不是所有输入都能实时纠正**：图片、以及不支持实时纠正的 agent，只能等 follow-up 排队。判据：指望"发图就地改方向"会落空，改成先文字定方向再补图。
- **★能说话 ≠ 能调工具**：纠偏消息走的是对话面，工具访问是另一套授权。判据：纠偏里要求"用某工具重做"之前，先确认该工具对本会话可用，否则只是让它口头答应。
- **判重**：全库无"运行中纠偏"条目；与 §r1576C-3（中断三律）分工：那条管"停"，本条管"不停但转向"，重叠约 15%。**提升层：工作流（人机协同）／可复用 Skill（纠偏话术模板）**。
- 触发词：边跑边改、纠偏不回滚、Steer this reply、发图不能实时纠、能说话≠能调工具。

## r1578B-4 · 进度与状态只报有回执的事实：不宣称"已保存/已清除"，无计划不报步数，断连要标"可能过期"

- 要点（来源：同上 `releases/2026.12.12`；逐串命中 `Fixes progress messages that claimed an update was saved or a clear failed without confirmation` / `The card also warns when a lost Gateway connection may leave activity out of date` / `Stops session status, new summaries and Side chat from showing invented step counts for work without a plan` / `Planned work still shows actual progress`）：状态显示的三条硬线——**① 没有回执就不说完成**："已保存""已清除"只能在拿到确认后出现，失败同理（"清除失败"也要有确认）；**② 没有计划就不给分母**：有步骤计划的任务才显示第几步/百分比，无计划的探索性工作显示"进行中"即可，编出来的步数是假精度；**③ 连接断了要就地标注"可能过期"**，不能静默沿用最后一次快照当现状。判据：任何状态文案都要能回答"这个结论来自哪次确认"。反例：进度卡写"已保存 3 项"但实际只发出请求。**提升层：输出校验（状态真值）／可复用 Skill（进度文案模板）**。触发词：已保存、已清除、进度百分比、假精度、断连状态、activity out of date。

## r1579A-4 · 美化不改可见性 + 图片来源白名单（docs.openclaw.ai `releases/2026.12.18`，46,131 词，2026-12-24 r1579A 一手实拉）

- 要点（来源：docs.openclaw.ai `releases/2026.12.18`，46,131 词，2026-12-24 r1579A 一手实拉；逐串命中 `without changing who can read the session` / `The PNG can be up to 256 KiB and 2048 pixels per side` / `File paths and remote URLs are unsupported` / `Sites may cache older previews`）：**① 装饰与权限解耦**——换背景色/封面图只是展示层，读写范围不变；某个“美化”若顺手把预览变成公开，那是一次权限变更，必须单独确认；**② 图片来源只接受内联 base64 data URI**（≤256 KiB、边长 ≤2048），**不接受文件路径与远程 URL**：路径等于让服务端代读本地文件，远程 URL 等于让服务端代发请求（SSRF 入口）；**③ 预览会被缓存**，“改了别人还看到旧的”属预期，验收按缓存过期算。反例：允许填 `file:///` 或 `https://` 当封面。**提升层：工具（展示层权限边界与图片来源限制）／工作流（分享前检查项）**。触发词：公开预览、封面图、data URI、禁止远程地址、缓存旧图。

## r1581B-1 · 通知发出前必须重查状态：已应答、已取消、已被替换、已过期的审批一律不发（来源：docs.openclaw.ai `releases/2026.12.13`，42,000 B / 3,404 词，2026-12-24 r1581B 一手实拉；逐串命中 `Stops browser and linked chat alerts for questions and message approvals that were answered, canceled, replaced or expired before the Gateway sent the alert`）

- **★告警是有延迟的，延迟窗口里状态会变**：问题/审批在“决定发提醒”和“真正发出”之间被人在别处回答了、被取消、被新问题替换、或已超时——这时再推一条提醒，用户看到的是一条**已经不存在的待办**，会把人拉回去处理一个空壳，并掩盖真正的当前待办。
- 判据：**发送前重查一次权威状态**（不是查缓存/查快照），四类终态一律丢弃：answered / canceled / replaced / expired。丢弃是**静默**的（不发“已取消”通知），否则等于用两条通知换一条噪音。
- 反向要求：**“替换”要能被识别**——同一槽位上有更新的问题，旧问题的提醒必须死掉，否则用户会同时看到两条互相矛盾的待办。
- 落地形态：通知管道写成 `选候选 → 发前复核 → 只发仍在待办态者`；复核与发送尽量同一次事务/同一个读，中间不再插入等待。
- **提升层：工作流（通知生命周期）／工具（发送前状态复核）**。触发词：提醒、审批通知、待办、过期告警、去重、静默丢弃。

## r1581C-5 · 长回复自动分片的三条形态约束：同线程、交互件只在首片、每片自洽（来源：同上 `releases/2026.12.16`，逐串命中 `Mattermost now splits long text replies even without an uploaded file, reducing rejected posts` / `Each part stays in the thread, with buttons on the first post`）

- 平台对单条消息有长度上限，长回复必须分片。三条约束：**① 所有分片留在同一线程/同一会话**（漂到别的线程等于把上下文劈开）；**② 交互件（按钮/卡片）只挂在第一片**，否则用户会在第 3 片点到同一组按钮；**③ 每片要能独立读懂**——不要在半句处切，宁可多一片。
- 判据：分片不是“按字符数截断”，是**按语义边界切**（段落 > 句子 > 词），并保证编号连续（1/n）。
- 反例：为绕过长度限制把长文塞进附件发——接收方拿不到可读正文，搜索与引用都失效。
- **提升层：工具（输出分片）／可复用 Skill（长回复形态规则）**。触发词：消息长度上限、分片、线程、按钮只在首片、按语义切。


## r1582C-5 · 界面里的“内联提示”是内容不是命令：控件不得上升为 operator 命令通道（来源：docs.openclaw.ai/releases/2026.12.9.md（251,756 B / 12,255 词，2026-12-24 r1582C 一手实拉）；逐串命中 `inline widget prompts cannot execute operator commands` / [#210082] / [#210098] / [#210111]）

- **★控件是渲染面，不是命令面**：内联挂件（inline widget）里的提示文本**不得执行 operator 命令**。→ 判据：**渲染路径与执行路径必须物理分开**——同一段文字进 UI 是内容，进执行器才成命令；能让它跨过去的接口就是洞。
- **★“看起来像系统提示”不等于有权限**：挂件里可以写出任何样式的字（`system:`、`operator:`、命令行样式），这些只是**字符**。→ 判据：**权限来自调用方身份，不来自文本样式**；按样式判权等于让 UI 文案决定授权。
- **★这类漏洞的入口是“渲染即执行”**：把富文本/挂件里的链接、按钮、片段直接交给执行通道（shell、工具调用、审批），就等于把展示层变成提权面。
- **★落地三问**：① 这段文字从哪来（用户/第三方页面/模型）？② 它去哪（渲染/日志/执行器）？③ 有没有一条路径让它**不经过身份校验**就到达执行器？
- **提升层**：工具（渲染与执行的隔离）／工作流（来源三问）／可复用 Skill（UI 注入面清单）。触发词：inline widget、内联提示、挂件执行命令、渲染即执行、operator 命令、UI 注入面。

## r1582B-2 · 脱敏要按路由逐条枚举：failover 会绕开屏蔽，“已屏蔽”不等于全链路（来源：docs.openclaw.ai/releases/2026.12.19.md（130,102 B / 12,087 词，2026-12-24 r1582B 一手实拉）；逐串命中 `Lets authorized plugins mask or block text in background requests for chat titles and spoken summaries` / `A block stops retries, but if a masked request fails for another reason, a backup model can still receive the original text` / `A blocked spoken summary leaves the written reply visible` / `Screening does not cover every route` / `External agents, cloud workers, direct provider calls, media analysis and embeddings are outside this check` / `Screening is off by default` / [#229298]）

- **★“已屏蔽”只在被检查的那条路由上成立**：原文 `Screening does not cover every route`——**外部 agent、云 worker、直连 provider、媒体分析、嵌入**全部在检查范围之外，且筛查**默认关闭**。→ 判据：说“我开了脱敏”之前，先列出**哪些请求根本不走这个钩子**。
- **★failover 是脱敏的暗门**：被 mask 的请求若因**其他原因失败**，**备用模型仍会收到原文**。→ 判据：**脱敏必须与重试策略一起设计**——换目标就等于换了一套（可能没有的）过滤。
- **★block 与 mask 的语义不同**：`block` 会**停止重试**（终态）；`mask` 只是改写，失败后仍可能带着原文走别的路。→ 判据：真实敏感内容只许用 block，mask 只用于降级可见性。
- **★部分阻断不动其他输出面**：语音摘要被 block，**文字回复照旧可见**；阻断要按“出口”分别确认，别以为一个出口关了就全关。
- **★实现前提**：要在 `register` 阶段初始化处理器（服务与会话细节此时可能还不可用），后台请求由 `requestKind=background` 标识。
- **提升层**：工具（筛查钩子与路由矩阵）／工作流（脱敏×重试的联合设计）／可复用 Skill（出口清单）。触发词：脱敏、mask、block、failover 绕过、route 覆盖、requestKind、background。

## r1583B-3 · 策略检查放在处理链最前端：音频规则先于“语音里是否提到我”，转录一发生就要守会话规则

（来源：docs.openclaw.ai/releases/2026.12.11（Messaging 段，WhatsApp/Discord 音频规则与早期转录条）；逐串命中 `Applies your audio rules before checking voice notes`／`during early transcription`）

- **实证**：语音留言此前是**先做“里面有没有提到我”的判定，再套音频规则**；修法把音频规则提到前面。同时 Telegram／飞书的**早期转录**此前不守会话规则，修成转录阶段就遵守。
- **★判据**：**策略必须前置到“第一个会看到内容或产生费用/副作用的环节”**，不是等识别完了再过滤。一旦转录/识别已经发生，内容已经进了会话、进了日志、进了计费——后面再拦只是“事后补救”。
- **★顺序错误的三类代价**：①隐私（不该被转写的内容已经落文本）；②成本（为被禁止的输入付了识别费）；③合规（日志里已存在不该存在的内容）。
- **★判据问法**：这条规则如果放到链尾才生效，前面已经发生了什么？凡是“已经落盘/已经计费/已经发给第三方”的，就必须前移。
- **★与“审批在后果边界”不冲突**：审批管的是**不可逆动作**（要靠近后果），过滤/规则管的是**内容进入系统**（要尽量靠前）。两条方向相反，因为防护对象不同。
- **提升层**：工具（前置校验点）／工作流（处理链顺序）／可复用 Skill（“前置还是后置”判定问法）。触发词：转录、语音留言、内容过滤、规则顺序。
## r1585A-1 · 保留命令与普通消息同形时只能走一条通道，且必须可观测

（来源：docs.openclaw.ai/releases/2026.12.11（56,392 B / 4,700 词，2026-12-24 r1585A 实拉），Web UI 段；逐串命中 `Fixes “wait” stopping an active chat instead of being sent as a message`）

- **实证**：`wait` 既是停止当前回应的命令词，也是常见的普通留言，旧实现一律当命令处理，用户想发“等我一下”的消息被吞掉。
- **★判据：同形冲突按“整条输入精确等于该词 + 上下文允许”裁定，且只走一条通道**——要么执行、要么作为消息发出，不允许“先执行顺带发”或“既不执行也不发”。
- **★带任何附加文本即降级为普通消息**：命令通道只接受裸词；“wait 一下我看看日志”是消息，不是命令。
- **★通道选择必须可观测**：回执/日志要说清走了哪条，否则用户无法判断消息是否到达。
- **★正反用例成对写**：裸词→命令、带附加文本→消息、上下文不允许时（如已在停止中）裸词也应回执“已停止，未发送”。
- **提升层**：工作流（输入消歧与回执）／可复用 Skill（保留词清单与降级规则）。触发词：保留词、同形冲突、wait、命令吞消息、单通道裁定、降级为消息。

## r1585B-3 · 命令嗅探要前缀短路：长消息不做全量解析，别把别的会话拖慢

（来源：docs.openclaw.ai/releases/2026.12.14.md（38,366 B / 3,227 词，2026-12-24 r1585B 实拉），Messaging 段；逐串命中 `Fixes delays in other chats when the Gateway checks a long incoming message with many blank lines or unfinished memory blocks for commands`）

- **实证**：网关为判断一条入站消息里有没有命令，对含大量空行、未闭合记忆块的长消息做了重解析，结果**其他会话一起变慢**。
- **★判据：命令识别先做 O(1) 前缀判定，再看是否需要深入**——首字符/前缀/长度任一不匹配就直接判“无命令”，不进解析器。
- **★解析要有代价上限**：单条消息只允许一次线性扫描；出现“未闭合块”这类需要回溯的结构，直接放弃深入并退回“按纯文本处理”。
- **★一条慢消息不得影响别的会话**：嗅探放在每个会话自己的执行单元里，不做全局锁或全局限速点。
- **★验收**：喂 1 MB、10 万个空行、未闭合记忆块三种输入，其他会话的首字延迟不得变化。
- **提升层**：工具（前缀短路与代价上限）／工作流（隔离慢输入）。触发词：命令嗅探、前缀短路、长消息、未闭合块、O(1) 判定、旁路拖慢。


## r1598A-5 · 同名工具集在不同顺序下列出时，提示里的工具说明顺序要保持稳定（护住缓存前缀）（来源：openclaw releases 2026.12.18 §Plugins and Integrations（PR #225672）；逐串命中 `Keeps tool instructions in the same order in the agent’s prompt when a plugin lists the same tool names in a different order`）

- **事实**（#225672）：当插件以**不同的顺序**列出**同一批工具名**时，agent 提示里的工具说明**保持原来的顺序**——不随插件返回次序抖动。
- **★判据：提示是前缀缓存，顺序也是内容**——① 工具说明段处在系统提示前缀里，**同一集合换顺序 = 换了前缀**，整段缓存失效、每轮全价重算；② 组装提示时对工具集做**规范化排序**（或沿用上一次的稳定顺序），不要直接用插件/字典的遍历序；③ 与「工具清单在会话首个请求定型、不随轮次增删」（§r1536A-1）互补：**成员固定 + 顺序固定**才是真稳定前缀。
- **★自查**：两次相同工具集的提示做字节 diff，不为空就说明排序或序列化有抖动。
- **提升层**：工具（提示组装规范）/ 工作流（缓存友好输出）。触发词：same order in the agent’s prompt、same tool names in a different order、prompt caching、tool instruction order。

## r1599C-4 · 嵌套提示历史对插件只读：谁改就记插件名、继续下一个钩子但不让改动生效（来源：openclaw releases 2026.12.12 §Models and Providers（PR #217738）；逐串命中 `Plugins must treat nested prompt history as read-only.` / `OpenClaw logs attempts to change it with the plugin’s name and continues to the next hook.`）

- **事实**（#217738）：准备长 Codex 对话时，嵌套的 prompt history 对插件必须是**只读**的；OpenClaw 会**记录试图修改它的插件名**，并**继续执行下一个 hook**。
- **★判据：把提示历史设为插件只读区**——① 只读边界内的结构（nested prompt history）不允许插件原地修改，要改只能产出显式补丁或新对象；② 违规尝试带插件名写入审计日志；③ 不因单个插件违规中断整条 hook 链，继续下一个 hook，但违规改动不生效。
- **★反面**：把可变引用直接交给插件，嵌套历史被改坏却无记录；或一出错就中止所有 hook，拖垮整条流水线。
- **提升层**：工具（只读边界 + 审计）/ 工作流（hook 隔离）。触发词：nested prompt history、read-only、logs attempts、plugin’s name、continues to the next hook。

## r1600A-1 · 知识库说明写「何时用/何时不用」而非内容摘要，按使用者词汇另起不重名（来源：Dify docs 2026-12-25 实拉 https://docs.dify.ai/en/cloud/use-dify/build/new-agent/build.md；逐串命中 `Write the description as guidance on when to use the knowledge base, not a summary of its contents` / `keep each name distinct within the agent`）

- **事实**（Dify build new-agent 文档，2026-12-25 实拉 .md）：给 agent 挂知识库时可设仅对该 agent 生效的展示项——知识库自带名字说不清里面有什么时改 **Agent-facing name**，且同一 agent 内各库名称不得重复；**描述要写成「何时使用该库」的指引，不是内容摘要**：哪些问题/任务该来这里答，哪些不该。文档给出的例子：`Use for questions about employee benefits, leave, and expense policy. Don't use for IT...`
- **★判据：工具/知识库的 description 是路由提示面，不是简介**——① 写**正负双向范围**（该答什么 + 不该答什么），用调用者/agent 会遇到的问法词汇；② 名称按使用者的词汇起、同一作用域内唯一，避免两个库名字都叫「产品文档」让模型猜；③ 若发现没查或查错库，先改描述，或在 prompt 里用 `/` 点名该知识库强制路由；不要把描述写成目录摘要，那会让模型按关键词字面碰运气。
- **★反面**：描述写成「公司制度汇编」这类摘要 → 模型不知道问报销该不该查它；两个库同名/近名 → 自动路由随机偏。
- **提升层**：提示工程（路由描述面）／工作流（知识库自动路由）。触发词：when to use the knowledge base、agent-facing name、knowledge base description、何时用何时不用。

## r1601A-7 · 对话里的快捷回复按钮：data-link 优先于 data-message，独立按钮样式值不校验（来源：Dify docs 2026-12-25 r1601-A 实拉 https://docs.dify.ai/en/cloud/use-dify/nodes/template.md；逐串命中 `Sends the text as the end user's next chat message` / `Opens the URL in a new tab. Must be a valid URL` / `A button with neither renders but performs no action when clicked` / `An unrecognized value can leave the button rendered as plain text rather than a styled button`）

- **事实**（Dify Template 节点 .md 原文）：独立的 `<button>`（不在 `<form>` 内）在聊天里渲染为快捷回复按钮：`data-message` 把文本作为用户下一条消息发回；`data-link` 在新标签页打开 URL（必须有效）；两者都设时**`data-link` 优先**；两者都无的按钮仍渲染但点击无动作。与表单按钮不同，独立按钮的 `data-variant`/`data-size` 原样传给组件**不做校验**，不识别的值可能退化成纯文本按钮。
- **★判据：消息里的按钮是交互契约，不是装饰**——① 一个按钮只做一件事；既要发消息又要开链接时拆成两个按钮，别指望 `data-message` 在有 `data-link` 时生效；② 样式只用受支持枚举（primary/warning/secondary/ghost 等及 small/medium/large），写错会静默退化成纯文本；③ 快捷回复必须是真的可发送文本，不传空串。
- **★反面**：把“确认并打开文档”做成一个双属性按钮 → 只打开链接、确认消息根本没发，流程停在等输入。
- **提升层**：工具（对话交互属性）／提示工程（输出面按钮契约）。触发词：快捷回复按钮、data-message、data-link takes precedence、standalone button、data-variant、快捷按钮退化纯文本。

## r1601B-6 · Web 输入占位提示最长 64 字符且仅聊天类可用；应用描述压到 160 字符内（来源：Dify docs 2026-12-25 r1601-B 实拉 https://docs.dify.ai/en/cloud/use-dify/publish/webapp/web-app-settings.md；逐串命中 `Replace the default hint text in the chat input box with a prompt of your own, up to 64 characters` / `Available for chat-style apps (Chatbot, Agent, and Chatflow)` / `leave it empty to keep the default` / `Keep it under 160 characters for best results`）

- **事实**（Dify Web App Settings .md 原文）：`Input Placeholder` 用来替换聊天输入框默认提示，**上限 64 字符**，只对聊天类应用（Chatbot、Agent、Chatflow）可用，留空则保留默认提示；应用描述显示在着陆页与搜索结果里，**建议控制在 160 字符以内**。
- **★判据：输入框占位符是“引导用户怎么问”的短提示面，不是系统指令位**——① 64 字符只够写一个具体示例或动作（如“贴入物料编号查库存”），别塞长段政策；② 占位符一输入就消失，关键约束必须放在页面说明/对话开场白，不能只靠 placeholder；③ 工作流表单型 Web App 不适用这个设置。
- **★反面**：把 200 字提示词塞进 placeholder 被截断，用户只看到半句；或以为 Workflow 表单也有同样占位提示。
- **提升层**：提示工程（界面引导文案）／工具（Web App 配置约束）。触发词：Input Placeholder、64 characters、chat-style apps、160 characters、输入框占位提示。

## r1601B-7 · 预对话表单是硬门：必填填完 Start Conversation 才激活，每多一栏都在加摩擦（来源：Dify docs 2026-12-25 r1601-B 实拉 https://docs.dify.ai/en/cloud/use-dify/publish/webapp/chatflow-webapp.md；逐串命中 `When your Chatflow uses variables, users complete a form before chatting starts` / `activates only after required fields are filled` / `Every form field adds friction. Only ask for information that meaningfully improves responses`）

- **事实**（Dify Chatflow Web App .md 原文）：Chatflow 使用变量时，用户在开聊前先填表单采集上下文；**必填字段全部填完 `Start Conversation` 按钮才激活**；官方明确提醒**每个表单字段都增加摩擦，只问真正能改善回答的信息**。
- **★判据：预对话表单是把上下文前移，不是把问卷前移**——① 只留会改变回答质量/路由的关键字段，能默认值/会话中追问的别放表单；② 必填门槛会直接挡住开始对话，设计时按“用户愿不愿意填完才聊”审视；③ 收集到的变量在对话开始前就注入，适合放身份/场景/权限等全程不变的上下文。
- **★反面**：把十项偏好全设必填，用户卡在表单进不了对话；或把随时会变的临时需求放预填表单，后面还要改。
- **提升层**：提示工程（预对话上下文采集）／工作流（对话入口设计）。触发词：pre-conversation form、Start Conversation、required fields、form field friction、预对话表单。
