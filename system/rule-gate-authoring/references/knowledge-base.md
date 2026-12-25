**一句话结论：一条规则的价值不在"写得多好"，而在"违反了立刻有东西报错"——格式固定到能引用、能脚本查就必配门禁、门禁靠只减不增的基线先落地再收敛。**

## r1343A-1 · 规则用固定格式+稳定 ID：祈使句标题、Reason 必填、每个编号永不复用（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/core-guidelines/general.md`，SHA `43927be85c37562981cbdd8d57d72d48581edb2a`，2026-12-15 r1343A 经 GitHub MCP 实拉；逐串命中 `Write every rule in the standard format` / `A stable ID lets reviews cite a rule without quoting it` / `The title is one imperative sentence that states the requirement` / `a removed rule\'s number is never reused` / `README.md lists every section and rule; add each new rule there in the same change` / `verify-translation-pairing rejects a section whose two language versions differ in structure`；全库 `Example, bad` 0 / `Stable ID` 0）

- **★四件缺一不可**：标题一句祈使句说"要什么"、`Reason`（防的是哪种缺陷或成本）、`Example, bad`（违规样例）、`Enforcement`（违反时谁报错）——只写道理不写"怎么查"，规则就等于建议。
- **★编号是引用面不是序号**：评审只报 `violates G.2` 而不用复述条文；删掉的编号**永不复用**（复用会让历史评审记录指错条）。
- **★同一波里登记索引**：新增/修改规则时在同一次改动里更新 README 的规则总表，并保证双语两版**结构一致**（结构漂移由 `verify-translation-pairing` 这类工具挡）。
- **★准入测试（通用性）**：一条规则只有在"换成另一个功能实现时仍然成立"才配进通用规则集；描述某个具体功能该怎么做的，归它的属主页（包 README／子系统页），不进通用层。
- **提升层**：可复用 Skill（写 SKILL 硬规则的骨架）+ 工作流（评审引用方式）。**与既有条分工**：`wb-skill-authoring` 管技能文本结构与 description；本条管**硬规则的格式与编号生命周期**，重叠约 25%。触发词：stable ID、imperative title、never reused、same change。

## r1343A-2 · 能脚本查的规则必须同时落门禁 + 违规基线：基线只减不增、评审禁止加条目（来源：同上 `docs/core-guidelines/general.md`；逐串命中 `Add a gate with every new rule that a script can check` / `It records existing violations in a list, so the rule takes effect now and the existing code can be fixed later` / `It fails on any violation that its list does not record` / `Reviewers reject changes that add entries to the list, so the list only shrinks` / `Ordinary checks tolerate stale list entries and report them with the --prune command` / `It records each violation by file and syntax fingerprint`；全库 `语法指纹` 0 / `只减不增` 2（均为泛义，无"基线+prune"结构））

- **★判"能不能脚本查"的标准**：不需要人的判断就能找出违规（语法形态、import、文本模式）→ 必须配门禁；需要判断的（某回调是否属于例外）→ 只能评审，别硬塞脚本。
- **★基线让规则"当天生效"**：同一波里 ①建门禁（未登记即失败）②写入存量违规清单（没有命令自动生成）③在统一入口注册门禁 ④在规则的 `Enforcement` 里点名这个门禁——四步缺一，规则就等于没生效。
- **★基线只减不增**：评审拒绝"往清单里加条目"的改动；陈旧条目由 `--prune` 按需清理，常规检查容忍陈旧并报告。
- **★记录粒度是"文件 + 语法指纹"**：不按行号记（行号一动全失效），按语法指纹记才经得起重排。
- **提升层**：工具（门禁脚本）+ 工作流（先基线后收敛）。**与既有条分工**：本仓 `skill_gap_audit`／`audit_skill_budget` 是已建成的门禁实例；本条讲**新建规则时如何配门禁与基线**，重叠约 30%。触发词：gate、baseline list、--prune、only shrinks、syntax fingerprint。

## r1343A-3 · 共享层不许实现具体业务：出现业务名分支/直调业务成员/单业务开关即违规（来源：同上 `docs/core-guidelines/general.md` 的 G.6；逐串命中 `Do not implement a specific business need inside infrastructure` / `branching on a business source, business or product name` / `calling a module or member of one business directly` / `adding a control parameter or switch for a single business` / `Infrastructure provides a registration surface or an event; the business attaches at load time through ctx.effect and leaves with its disposer` / `Generic mechanisms that apply to every business alike, such as ordering, virtualization and accessibility, are not specific business needs` / `A configuration-driven switch is not a branch on a business name; a switch named after one business is still a dedicated parameter`；全库 `基础设施不实现` 0）

- **★三种病形态**：按业务来源/产品名分支、直接调某个业务的模块或成员、给单一业务加控制参数——代码里出现业务/产品/实验代号就是信号。
- **★正解是"注册面或事件"**：共享层只持有接口和列表，业务在加载时经 `ctx.effect(() => register(x))` 挂上、随 disposer 退出；Slot、事件、服务注册表都是同一个反向依赖。
- **★例外只有两类**：对所有业务一视同仁的通用机制（排序、虚拟化、无障碍）；配置驱动的开关（但"以某个业务命名的开关"仍算专属参数）。
- **★为什么较真**：共享层被每个业务继承——加进去的分支进了所有消费者的行为与契约，业务退役后没人敢删；反向依赖还会让共享层无法单独启动、测试、替换，甚至成环。
- **提升层**：可复用 Skill（模块边界判据）+ 工作流（把业务逻辑放回业务包）。**与既有条分工**：`wb-agent-evaluation`／`wb-debug-loop` 的"注册面"讲观察者接入；本条讲**共享层与业务的边界判据**，重叠约 30%。触发词：infrastructure、business source、dedicated switch、register/disposer。

## r1343A-4 · 缓存要"持证上岗"：派生值只算不存，存了必须单一所有主、标明所反映输入、丢了只花时间（来源：同上 `docs/core-guidelines/general.md` 的 G.4；逐串命中 `Store only state, and compute derived values with a function or method` / `A stored derived value is correct only while every write to its sources also updates it` / `When the stored value and its sources disagree, a reader cannot tell which one is correct` / `Has one owner that writes it` / `Returns what a fresh computation returns, or a result labelled with the input version it reflects` / `Can be dropped at a cost of time only`；全库 `单一所有主` 0 / `输入版本` 1（泛义））

- **★"派生"的判定是读者的期望**：名称、文档、调用方都以为它等于"别的状态经一个纯函数算出来的结果"——只要某次读到不同的值就是 stale，这就是要防的缺陷。
- **★stale 的三条来路**：新增一条写路径没同步、早退分支跳过更新、两次写之间抛异常；三者都无任何东西能报出差异。
- **★两个答案比错更糟**：存的值和源不一致时，读者无法判断信谁——所以宁可每次算一遍。
- **★缓存要同时满足三条才允许存**：只有**一个所有主**写它（输入变就重算/清空/应用一个更新函数，或记录所依据的输入版本）；返回**与现算一致**的结果或**带输入版本标签**的结果（只读缓存的读者必须经所有主函数）；丢了**只损失时间**。
- **★增量边界**：`wb-ponytail` 已写"派生不存储 + 三例外"（重叠约 55%），本条只补**缓存的许可三条件与版本标签**这一层增量（约 45%），不重述"不派生"本身。
- **提升层**：工作流（何时允许缓存）+ 工具（缓存键带输入版本）。触发词：single owner、labelled with input version、droppable at cost of time、two answers。

## r1343A-5 · 公共接口里别放回调：中间结果用事件流，顺序/失败/取消都交给迭代协议（来源：同上 `docs/core-guidelines/general.md` 的 G.2；逐串命中 `Avoid callbacks in public interface parameters` / `The type of a callback parameter does not say when the callee calls it, how often, or what happens when it throws` / `A function cannot cross a process boundary, so the interface cannot be a @Remote or SDK method` / `Yields one progress per chunk, then one done` / `A failure rejects the next read; leaving the loop cancels the upload` / `The caller\'s exceptions stay in the caller\'s loop`）

- **★回调参数的三个说不清**：何时调、调几次、抛异常怎么办，签名里全没有——读者只能猜。
- **★回调过不了进程边界**：函数不能跨进程，一旦接口要变成 `@Remote`／SDK 方法就得推翻重设。
- **★正解按语义选形态**：一个结果→`Promise`；中间结果→拆成调用方自己排序的调用；一串值→`AsyncIterable`（每次进度一个 `progress`、最后一个 `done`，失败 reject 下一次读、退出循环即取消）；任意多监听者→带类型的事件 + 订阅返回 disposer；可替换策略→声明服务由 provider 实现。
- **★例外只两类**：注册即得 disposer 的事件处理器（`ctx.on()`、组件 `onClick`，waterfall 的 `next()` 属于处理器签名）；被调方在返回前用完、异常回到调用方、不留存的函数（比较器、锁内任务）。
- **★"调用方的异常留在调用方的循环里"**：这是选事件流的真正理由——回调把异常抛回被调方，事件流把它留在消费者那一侧。
- **提升层**：工具（工具/接口签名形态）+ 工作流（流式进度的错误与取消语义）。**与既有条分工**：`wb-execute-discipline` 讲执行期错误归因；本条讲**公共接口的通知形态**，重叠约 20%。触发词：callback parameter、AsyncIterable、disposer、process boundary。

## 相邻技能

- `engineering/wb-skill-authoring`：技能文本结构与 description 写法（本技能讲硬规则与门禁）。
- `defaults/wb-ponytail`：派生不存储与非法状态不可表示（本技能补缓存许可条件）。
- `system/plugin-market-triage`：插件/模块接入时的差异分类。

## r1345B-4 · 豁免必须结构化带理由：`noqa` 类泛化忽略不算豁免，`allow <规则> -- <为什么>` 才算（来源：GitHub `NousResearch/hermes-agent`·`AGENTS.md`，SHA `39b574ffeaec19424d348a73d7ec6d9d9a4509e5`，2026-12-15 r1345B 经 GitHub MCP 实拉全文；逐串命中 `# noqa does not waive a finding, # health: allow <RULE> -- <why> does` / `The HX0xx/PS-P0x rules and their fixes are in scripts/code_health/config.py`）
- **★两种抑制要分开**：泛化忽略（`noqa` / `eslint-disable` / `@ts-ignore`）不产生任何记录，等于把规则关掉；结构化允许（`allow <RULE> -- <why>`）带规则名与理由，可被机器统计、可被审计。
- **★规则与修法同处一张表**：每条规则 ID 旁边写"怎么改"，否则执行者只知道违规、不知道下一步，最后集体退回泛化忽略。
- **★判据**：仓库里泛化忽略的数量，基本等于规则体系的可信度缺口；豁免能用 grep 出"规则名 + 理由"才算可治理。
- **★与 r1343A 系列分工**：那批讲规则门槛本身该不该存在、判据怎么写；本条讲**例外怎么表达**（结构化允许 vs 泛化忽略），重叠约 30%。**提升层**：工具（豁免语法）+ 工作流（规则表与修法同源）。触发词：structured waiver、allow with reason、rule id → fix。

## r1347C-3 · 看门狗管"空闲"不管"墙钟"，无头执行只拒不自起（来源：GitHub `NousResearch/hermes-agent`·`cron/AGENTS.md`，SHA `295159e9c902eef43ec83adcef396df0b410c77b`，2026-12-15 r1347C 经 GitHub MCP 实拉全文；逐串命中 `Inactivity watchdog ... default 600s idle, HERMES_CRON_TIMEOUT overrides, 0 = unlimited. It is idle time, not wall-clock — a stalled session is hard-interrupted so it cannot monopolise the scheduler, while a long-but-active job is never cut off` / `Headless ticks refuse, never spawn ... skips agent jobs ... (last_fire_error stamped, one warning per tick, due instant untouched) instead of letting run_canonical_job → connect_gateway → ensure_gateway_runtime spawn an unmanaged daemon`）

- **★超时判"多久没动静"而不是"跑了多久"**：卡死的会话要能被硬中断（否则独占调度器），**长但一直在干活的不能砍**——墙钟超时会把合法的长任务误杀，空闲超时才是对的判据。挂挂着的脚本另有一条更宽的独立上限（小时级），不与会话超时混用。
- **★"无头/外部调度"只拒不自起**：由外部 crontab 或系统调度拉起时，若本机没有归属进程，就**跳过并记一条失败原因 + 每轮一条警告 + 计划时刻不动**，绝不在拒绝路径里顺手把一个无人管理的常驻进程拉起来。
- **★拒绝要给"下一次还有机会"**：计划时刻不动 + 每轮只警告一次（不是每次刷屏），既保住槽位又不淹没日志。
- **判据**：出现"卡住的会话把整条调度拖死" ⇒ 缺空闲看门狗；出现"外部定时器拉起了一堆野进程" ⇒ 拒绝路径里混了启动逻辑。

## r1350A-5 · 模块清单与实现要双向对账，且启动不扫目录：漏列与空列都算失败（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/tools-runtime.md`，SHA `a0972d30064ecd98f1ed6cafe1e3f452ff56a57c`，2026-12-15 r1350A 经 GitHub MCP 实拉全文；逐串命中 `scripts/check_tool_discovery.py, part of just check, parses every tracked file under tools/ and fails when a module with a top-level registry.register() call is missing from the list, or a listed module registers nothing` / `Helper modules in tools/ are not listed and not imported` / `Nothing is scanned at startup`）

- **★清单是显式的、启动不扫目录**：模块由手维护的 `_TOOL_MODULES` 逐条 import，不靠启动时遍历包自动发现——隐式发现让"这次到底装了什么"不可预测，也让加载顺序与副作用不可控。
- **★门禁做双向：有注册但未列 → 失败；已列但一次注册都没有 → 也失败**。单向检查只能发现"忘了加"，发现不了"删了实现留了名"这类僵尸条目。
- **★辅助模块按"有没有顶层注册"区分**：只放公共函数的 helper 不进清单、也就不被导入——判据是**顶层是否调用注册**，不是文件名。
- **判据**：新增能力"本地能跑、别人那儿没有"⇒ 查清单漏列；清单里存在永远不生效的名字⇒ 缺反向那一半校验。**提升层**：可复用 Skill（注册清单门禁）／工具（显式加载）。触发词：check_tool_discovery、_TOOL_MODULES、missing from the list、registers nothing、nothing scanned at startup。

## r1350B-5 · 改写器与门禁的输出契约：交整份不交补丁，叠层时每层都得自己给全（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/middleware.md`，SHA `b4d4174acafaa82741c19791eed57c2b3466a2a4`，2026-12-15 r1350B 经 GitHub MCP 实拉全文；逐串命中 `Request middleware should return complete replacement payloads, not partial patches` / `If multiple plugins register the same execution middleware kind, Hermes runs them as a nested chain in registration order` / `Execution middleware may call next_call(modified_args) to pass a changed payload to later middleware and the base tool dispatcher`）

- **★"只改一处"也要返回整份**：载荷被当完整对象处理，返回差异片段等同于宣告其余字段为空；写改写器/门禁脚本时唯一安全形态是"取原值 → 改目标字段 → 整份交出"。
- **★多层叠加时，每一层都必须产出完整结果**：同种改写/执行按注册顺序嵌套成链，第 N 层拿到的是第 N-1 层交出的整份；若某层交的是补丁，后面的层与基础执行都会按残缺输入跑。
- **判据**：字段无故变空、默认值莫名消失 ⇒ 查某一层是不是只交了补丁；两层改写互相看不见对方的改动 ⇒ 链顺序或整份契约被破坏。**提升层**：可复用 Skill（改写器输出契约）／工作流（多层门禁叠加）。触发词：complete replacement、not partial patches、nested chain in registration order、modified_args。

## r1352B-1 · 新信号要过四层登记闸：发了但没登记的地方会静默丢弃，不报错（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/gateway-monitoring.md`，SHA `05cd1fd67be3707ef810895243d8906ce02080ab`，2026-12-15 经 GitHub MCP 实拉全文）

- **★四道闸缺一不可**：快照构造器产出 → 指标名注册表（`metric_names`，**未注册的 gauge 永不被观测**）→ 导出与告警文档里的行 → 前置 collector 的名字白名单（`filter` 处理器 `name != "..."`，不在仓里，却是"明明发对了却看不到"的最常见原因，提交时必须点名让运维同步改配置）。
- **★事件属性另有一道白名单**：发射端按 kind 的 `keep_by_kind` 列，未列即丢；任何可能是用户输入产生的字符串属性都要先过脱敏再截断。
- **★枚举扩展要"集合 + 分类器"同时改**：不在集合里的状态/错误类在出口被压成 `unknown`，新值等于隐形。
- **金句判据**：**emitted-but-not-declared 看起来像代码 bug，实际是词表登记 bug——不报任何错，信号永远不到达。**
- **★验收要跑通整条链**：用真实导出探针驱动一遍，解码 payload 断言"新名字/新属性在"且"无内容泄漏"；前面挂了真 collector 时还要对后端再验，不能只验本地抓包。
- **判据**：新指标"加完了没数据" ⇒ 先数这四道闸，别先怀疑采集代码。**提升层**：工具（登记闸清单）／工作流（新增信号 SOP）。
## r1387C-1 · 策略对比是"单调收紧"的偏序：五类字段各自只能变严，按 selector+字段键而不按 scope 名 · 来源：OpenClaw《Running checks during authoring》`https://docs.openclaw.ai/cli/policy/running-checks`（248,385 B，2026-12-17 r1387C 实拉；逐串命中 `allowlists must stay equal or narrower, denylists must stay equal or broader, required booleans must keep their value, ordered strings may only move toward the stricter end of the configured order, and exact lists must match` / `The baseline can be an organization-authored policy; the checked policy may add stricter values or extra rules` / `A top-level checked rule can satisfy a scoped baseline rule when it is equally or more restrictive` / `Scope names do not need to match between files; comparison is keyed by selector (agentIds / channelIds) and field` / `every baseline check id must remain with the same route and expected agent` / `A checked policy may add checks or narrow matchedBy, but removing a check, changing its route or agent, or widening its accepted match kinds is weaker` / `it does not inspect runtime state, evidence, credentials, or secrets`；全库 `allowlist 只能` 0、`matchedBy` 0）

- **★"比基线更严"不是感觉，是五条可机械判定的偏序**：allowlist **只能相等或更窄**；denylist **只能相等或更宽**；required 布尔**必须保值**；有序字符串**只能朝配置顺序更严的一端移动**；精确列表**必须完全一致**。判据：任何一条判不了，就说明这条策略不该进对比器。
- **★对比键是 selector+字段，不是 scope 名**：`agentIds`／`channelIds` 这类选择器 + 字段 决定"这两条是不是同一条"；scope 名不同不构成差异，**改名不等于放宽**。"顶层规则可满足 scoped 基线"（只要同等或更严），所以别按"位置"判合规。
- **★路由检查的"不更弱"也要定义**：每个基线 check id **必须留下同一 route 与同一 expected agent**；可以新增 check 或**收窄 `matchedBy`**，但**删一条、改 route/agent、放宽可接受匹配种类**都算更弱。
- **★对比只比策略文件，不看运行时**：不读 runtime state、证据、凭据、秘密——因此它给的是**编辑期结论**，不能替代运行期审计。
- **★分工+提升层**：与 `system/skills-security-check` r516A（作用域叠加的单调性：更弱的重复声明被拒）同族但不同面——那条管声明叠加，本条管**两个策略文件之间的偏序判定**，重叠约 30%。**提升层：可复用 Skill（能不能变严的判定表）／工作流（改策略前先跑 compare）**。触发词：equal or narrower、equal or broader、stricter end、exact lists must match、keyed by selector、matchedBy 收窄。

## r1387C-2 · 多 agent 车队里 owner 必须显式传入，永不默认取第一个 agent；绝对路径不依赖 agent workspace（来源：同上；逐串命中 `In a multi-agent fleet with explicit ownership, pass --agent <id> so the command reads governed declarations and policy.jsonc from that agent's workspace` / `A sole-agent or retained legacy-owner configuration still resolves without the flag; OpenClaw never selects an arbitrary first agent` / `Absolute policy paths do not depend on an agent workspace` / `Explicit --baseline and --policy paths preserve filename whitespace`；全库 `never selects an arbitrary first agent` 0）

- **★"该读谁的配置"必须由调用方指定，不许靠遍历猜**：多 agent 车队里显式传 `--agent <id>`；单一 agent 或保留旧 owner 的配置才允许省略；**系统绝不"随便挑第一个 agent"**。判据：默认挑第一个 ⇒ 同一条命令在不同机器上读不同的策略，结果不可复现。
- **★路径类型决定依赖面**：**绝对策略路径不依赖 agent workspace**；**相对路径才按 `--agent` 解析**。判据：把相对路径当绝对用，会在换 owner 后静默读到另一份策略。
- **★显式路径要保留原样**：显式给出的 `--baseline`/`--policy` 路径**保留文件名空白**，含空格的路径必须加引号——否则对比的是另一个文件。
- **★提升层：工作流（多 agent 命令的 owner 约定）／工具（路径解析面）**。与 r1350A-5（模块清单双向对账、启动不扫目录）同向：都拒绝"靠扫描猜归属"。

## r1387C-3 · CLI 的机器可读契约：解析后失败也输出 `ok:false`+`cli_error` 到 stdout、诊断留 stderr、退出码 2；人读报告要清 bidi（来源：同上；逐串命中 `Command-owned failures after option parsing emit ok: false and error: { type: "cli_error", message: "..." } on stdout` / `preserve the diagnostic on stderr, and exit with 2` / `watch emits one JSON object per line, including failures after any earlier reports` / `Human-readable reports sanitize terminal and bidirectional controls in data values` / `embedded line breaks are shown as escapes` / `JSON output retains the original values`；全库 `cli_error` 2；`双向控制` 既有条目为「入库前剥除不可见与 bidi 字符」（`wb-execute-discipline` KB 26772），与本条「渲染侧清洗、机器侧保原值」重叠约 25%）

- **★失败也要"结构化"**：选项解析之后的失败**仍输出 JSON**（`ok:false` + `error.type="cli_error"`）到 stdout，**诊断原文留 stderr**，退出码固定 `2`。判据：只有成功路径有 JSON ⇒ 自动化只能靠退出码猜错误类型。
- **★流式命令要"逐行一对象、含失败"**：`watch` 每行一个 JSON 对象，**前面已经报过的条目之后出现的失败也要照发**，不能因为流已开就吞掉尾部错误。
- **★人读输出要清洗控制字符，机器输出保原值**：人类可读报告对数据值里的**终端控制与双向控制字符（bidi）**做清洗，内嵌换行显示为转义；**JSON 保留原值**。判据：把带 bidi 的不可信文本直接打到终端 ⇒ 显示顺序被改写、审计者看到的是假内容。
- **★提升层：工具（CLI 输出契约）／工作流（失败归类与流式消费）／可复用 Skill（报告渲染两侧分离的检查表）**。与 r1350B-5（改写器与门禁交整份不交补丁）互补：那条管"交什么"，本条管"怎么交、失败怎么交"。

## r1390C-1 · 护栏的作用域是"事件 × 工具"两维：四个检查点至少留一个，默认查全部工具

- **来源**：n8n《Guardrails and approvals》（docs.n8n.io/build/build-and-manage-agents/guardrails-and-approvals.md，10,148 B，2026-12-17 r1390C 实拉；逐串命中 `n8n selects all four by default, and you must keep at least one` / `User messages agent` / `Agent responds to user` / `Agent calls a tool` / `Tool responds to agent` / `Use Run on all tools … It's on by default. Turn it off to select specific tools. This applies to the two tool events` / `Guardrails are rules you attach to an agent. They apply to the whole agent, so you set them up once instead of on each tool`）。
- **★作用域两维**：检查点（用户→agent / agent→用户 / agent 调工具 / 工具回 agent）× 工具范围（全部工具 or 指定工具）；工具范围只作用于后两个工具事件。
- **★规则挂在 agent 级一次配好**，不是逐工具配；逐工具配必然漏配。
- **判据**：说"护栏没拦住"先查挂在哪一维——只挂"agent 回用户"拦不住入站注入与工具出站；只挂指定工具就查不到其他工具。**提升层**：工作流（检查点覆盖面）+ 工具（作用域配置）。

## r1390C-2 · 三种响应里"脱敏后继续"只适用于确定性匹配类；模型判定类只能拦或送审

- **来源**：同上（逐串命中 `Block execution` / `Redact the match` / `Send to review` / `Pattern-based types (keywords, PII, secret keys, URLs) support all three. Model-based types (jailbreak, NSFW, topical alignment) and custom workflow guardrails support Block execution or Send to review`）。
- **★三档响应**：拦停（不执行）/ 脱敏（删掉命中片段继续）/ 送审（交审批后按结论继续）。
- **★可用组合由检测方式决定**：模式匹配类（关键词/PII/密钥/URL）三档全支持；模型判定类（越狱/NSFW/话题对齐）与自定义工作流只支持拦停或送审——因为它们给不出精确可删的匹配片段。
- **判据**：想"把敏感片段抹掉再放行"就只能用确定性匹配类；给模型判定类配脱敏＝无效配置（系统会挡掉或退化成拦停）。**提升层**：工作流（响应档位的选择）。

## r1390C-3 · 审批的失效方向是"放行"：人工审核关掉则护栏不跑、审批送不到则工具照跑——关键动作必须另加确定性硬拒

- **来源**：同上（逐串命中 `If human review is off on the instance, the agent's guardrails don't run` / `If a review request can't reach a reviewer, the tool call continues`）。
- **★两条 fail-open**：实例上关掉人工审核 ⇒ 整个护栏层不执行；审批请求送不到评审人 ⇒ 调用继续执行（不是挂起、不是拒绝）。
- **★所以"有审批"不等于"有拦截"**：只配 Send to review 的高风险动作，在通道故障/无人应答时等于无保护。
- **判据**：不可逆/花钱/对外发送的动作，必须叠加一条可离线执行的 Block 规则（或工具侧硬限制），审批只作为"额外的人工确认"，不能当唯一防线。**提升层**：工作流（失效方向设计）/ 工具（硬拒兜底）。

## r1390C-4 · 审批路由分权与预算口径：护栏审批只能走审批流、工具审批可走通道/会话/审批流；预算按会话与按月、含记忆与护栏成本

- **来源**：同上（逐串命中 `Guardrail reviews always use an approval workflow, while tool approvals can route to a connected channel, the user in the chat, or an approval workflow` / `For an MCP server tool, set Require approval to Ask all or Ask selected` / `Budgets cover the estimated cost of the agent's model, including memory and guardrail checks` / `Cost cap per session … Monthly budget … Budget alert … Increase cap`）。
- **★护栏审批只能走审批工作流**（不能发到聊天通道）；**工具审批三选一**：已连通道（Slack/Teams 等）、会话里的用户、审批工作流；MCP 工具还支持 `Ask all` / `Ask selected`。
- **★路由到第二方**（经理/HR/管理员）可让终端用户无感、由有权者承担敏感动作；路由到工作流则可"清晰案例自动批、其余才找人"。
- **★预算口径**：按会话上限与月度预算，估算成本**包含记忆与护栏检查**的开销；到限即停并提供"提高上限"入口，先设预算告警百分比。
- **判据**：要"谁批、从哪批、批到什么程度"三件事都写清；预算按会话封顶防单次失控、按月封顶防累积失控。**提升层**：工作流（审批路由与预算治理）。

## r1397B-4 · 审批门先画绕过面（来源：Activepieces Flow Approvals，185,863 B）
- 发布即生成审批请求，流程保持下线直到批准。
- 绕过面：管理员直发自批；API key 既跳门又能审批（同一钥匙两角色）；自定义角色不可被授予豁免。
- 审批对象＝被申请的那个版本快照，拒绝可带理由，提交方从原处继续。

## r1400B-1 · 工具重复守卫是“阶梯”不是单阈值：第 3 次附注、第 20 次只拦本批并收尾（来源：docs.openclaw.ai `tools/loop-detection.md`，4,500 B，2026-12-17 r1400B 独立重拉；逐串命中 `It matches the tool name and the arguments the model supplied, ignoring key order` / `It doesn't compare results, so repeated calls count the same whether they succeed or fail` / `3rd identical call in a row` / `20th identical call in a row: block only matching calls in the batch` / `If all are blocked, end the turn with tool_repeat_limit` / `A different call resets the count. New user input also resets it` / `A call to an unavailable tool counts by name only` / `changing only the display title or an otherwise unused description string doesn't reset the count` / `Tools that repeat by design` / `sessions_yield is not exempt`）

- **★比较的是“调用本身”**：同名 + 同参（忽略键序），**不看结果**——成功重复与失败重试同等计数，别指望“报错了再试一次”能豁免。
- **★阶梯两格**：第 3 次仍执行，但在结果里附一条系统提示（点名工具、要求换办法）；第 20 次**只拦该批内匹配的调用**，全被拦则以 `tool_repeat_limit` 结束本回合（明确告诉人“发新消息继续”）。
- **★重置只有两条**：出现不同调用、来新用户输入。
- **★“换个拼法试不存在的工具”也拦**：工具不可用时**只按名字计数**。
- **★改显示标题、改无用 description 不算新调用**；但只要钩子或策略可能据此决定跑什么，就按全参数比较——防“改标签骗过守卫”。
- **★只有声明 `repeatable` 的轮询类豁免**（wait、process 的 poll/log/list、agents_wait 与 subagents 的 list、computer 的 screenshot/wait）；`sessions_yield` **不豁免**（重复返回 nothing_pending 照样计数），正常 yield 结束本 attempt、重开新守卫。
- **判据**：同一调用刷屏却没有任何提示 ⇒ 守卫被关或该工具被标 repeatable；agent“改个名字再试”越过限制 ⇒ 比较口径用了名字而非全参。**判重**：`r1184A` 只在留痕里提过守卫三档，全库 SKILL.md 无 `tool_repeat_limit` 条目；本条首次把**计数口径（不看结果/不可用按名/标题不重置）＋两格阶梯＋repeatable 白名单**写进技能；与 `wb-execute-discipline` 的“失败换路”分工——那条讲策略，本条讲守卫怎么计、何时收尾。**提升层**：工具（守卫口径）／工作流（卡死排障）／可复用 Skill（“循环三问”：同参了吗、结果看没看、该不该收尾）。

## r1400C-3 · 批准门禁有四种、各控不同的东西：可见性、运行时批准、宿主命令、MCP 请求，互不替代（来源：docs.openclaw.ai `plugins/plugin-permission-requests.md`，14,451 B，2026-12-17 r1400C 实拉；逐串命中 `Use plugin permission requests for plugin/app permissions` / `They do not replace host exec approvals, optional tool allowlists, or Codex's native permission review` / `A tool should not be visible to the model until the user opts in` / `Tool exposure through tools.allow` / `Runtime approval through plugin.approval.*` / `Host exec policy and durable exec allowlists` / `Codex asks before native shell, file, MCP, or app-server actions` / `An MCP server requests approval for a tool call`）

- **★先问“我要控的是哪一点”，再选门禁**：①可见性 —— optional tools，`tools.allow` 决定**模型看不看得见**；②运行时批准 —— plugin permission，`plugin.approval.*` 管**某一次副作用前要不要问**；③宿主命令 —— exec approvals，管宿主 exec 策略与**持久白名单**；④别人的原生批准 —— Codex native / MCP approval elicitation，管它自己的 shell/文件/MCP 请求。
- **★四种互不替代**：装了 plugin approval **不等于**有了 exec 批准；配了 `tools.allow` **不等于**运行时有人把关——用错档位就是“该拦的没拦”。
- **★但它们共用同一套批准 UI 与 `/approve`**：对用户是同一处按钮，对系统是四条不同的判定链——所以“按钮点了没生效”要先分清是哪条链的批准。
- **判据**：插件说“我要权限”却只改了 `tools.allow` ⇒ 只解决了可见性，运行时仍无批准；反过来只加运行时批准却让工具一直可见 ⇒ 模型会反复触发无人想批的调用。**判重**：`r1394C-2` 管“审批三档怎么落地与确认落地”，`r1392C` 管“护栏 fail-open”，本条是**门禁选型矩阵**（控哪一点→用哪一条链），重叠 <35%。**提升层**：工具（批准链语义）／工作流（上线前“门禁选型四问”）／可复用 Skill（权限矩阵表）。

## r1418B-1 · 审批是"先答先赢 + 已受理不因断线作废"：撤权只挡"尚未提交"的决定

- **★一个决定只记一次**：`approval.resolve` 对同一 id 是 **first-answer-wins**——第一个通过校验的答复入账，后续答复返回的都是**已记录的结果**，不是"再覆盖一次"。
- **★断线不等于撤销**：请求一旦被受理（admitted），**只断开 socket 不会取消它**；它在存储里继续有效，**另一位有权限的复核人仍能看到并处理**。
- **★撤权只挡"尚未提交"的裁决**：在**提交入账之前**撤掉该复核人的权限，会**阻止这次裁决写入、也不再下发审批详情**；而**已经入账的裁决照旧生效**，并让等待方收到结算。
- **★回执不依赖通知**：分辨率回复**不等**渠道/推送通知送完——通知慢或失败**不能重开审批、也不延误回执确认**。
- **判据**：把"审批没回音"当成"还在审"之前先分清三种状态：没人答（pending）、答复被撤权挡在提交前（仍 pending，可换人）、已入账（换人不改）。也别指望断线能"撤回"一个已受理的请求。
- **提升层**：工具（审批账本语义）／工作流（多复核人分诊与撤权时机）。
- 触发词：先答先赢、断线撤销、撤权时机、审批回执、pending 三种状态。

## r1434A-1 · "拒绝"有两种代价：命中审计白名单只挡那一个工具，未审计的 deny 会把整轮能力面降级（来源：docs.openclaw.ai `plugins/codex-harness-reference/restricted-turns.md` 一手 8,609B，逐串命中 `audited safe-deny` / `A policy containing only those denies stays on the normal Codex native surface` / `Any other deny uses the restricted surface`）

- **原文机制**：每轮开始评估有效工具策略；只要存在一条显式策略会把某个原生能力留在策略边界之外，这一轮就标记为 policy-restricted，切到 restricted native surface（无 Code Mode、无原生委派、禁用继承与配置的 MCP 并自证其仍禁用）。
- **★两种拒绝**：deny 全部落在审计过的 safe-deny 集合内 → 只按名直接拒绝该工具，仍在正常面；出现未知名、通配符、含不安全项的工具组 → 整轮降级。
- **★判据**：写 deny 前先查目标名是否在被审集合内；不确定就别用"精准拒绝"的说法，实际代价是整轮能力塌缩。
- **提升层**：工作流（权限变更前的检查）／可复用 Skill（拒绝形态清单）。

## r1434A-2 · 策略在"每轮开始"快照：改配置不追溯正在进行的轮次，下一轮才生效（来源：同上 `evaluates the effective tool policy when each turn starts` / `Changes apply when the next turn starts, including in an existing conversation; they do not revoke the policy of a turn already in progress`）

- **原文事实**：变更对下一轮生效，同一会话里也如此；**不撤回已经开始那一轮**的策略。
- **★判据**：改了权限却发现"当前回答还在用旧权限"不是 bug；反过来，别指望收紧权限能立刻拦住正在跑的一轮——要即时止损只能中止该轮。
- **提升层**：工作流（权限变更的生效时刻与止损手段）。

## r1434A-3 · 决定是否降级的是"策略形态"而不是"宽严"：默认收窄不算限制，空 allowlist 算（来源：同上 `Default tool-profile narrowing is not an explicit restriction and does not activate this mode` / `disableTools becomes an empty per-run allowlist and therefore also restricts the native surface`）

- **原文事实**：默认工具档收窄不激活 restricted 模式；`disableTools` 被当成"空的 per-run allowlist"，因此也触发降级。
- **★判据**：想收窄能力用 profile；把一个显式空 allowlist 当"什么都别用"会顺带把整面降级——这是形态副作用，不是意图。
- **判重**：`safe-deny`、`ring zero` 全库 0 命中，`项目文档预算` 0 命中；与既有"最小权限/白名单"类条目互补——那类讲给不给，本条讲**给的方式改变面**。
- **提升层**：工具（策略形态语义）／工作流（权限设计取舍）。

## r1434C-1 · 保留命名空间不吃插件声明的窄 scope：`config.*`/`exec.approvals.*`/`wizard.*`/`update.*` 永远解析为 `operator.admin`（来源：docs.openclaw.ai `plugins/architecture-internals/packaging.md` 一手 11,846B，逐串命中 `Core admin namespaces ... remain reserved and always resolve to operator.admin, even if a plugin requests a narrower scope` / `keep them on a plugin-specific prefix`）

- **原文事实**：插件自己的 setup 面若暴露 gateway RPC，必须挂在**插件专属前缀**下；core 管理命名空间是保留的，**即使插件请求更窄的 scope 也仍解析为 `operator.admin`**。
- **★判据**：命名空间级的权限是"按前缀判"的，不是"按调用方声明的 scope 判"的。插件请求 `operator.read` 落在 `config.*` 上不会降权，只会失败或按 admin 执行——两种结果都不是插件作者想要的。
- **★落地**：自带管理动作的插件，先挑一个不会撞上保留前缀的名字，再谈 scope。
- **判重**：`保留命名空间` 2 处均为旧条目泛指，无"窄 scope 无效"语义；`root barrel` 0 命中。
- **提升层**：工具（命名空间权限模型）／可复用 Skill（RPC 命名约定）。

## r1437A-2 · 自改进/规则变更的准入：有罪推定，判官只提提案，保留要过"测试翻转 + 预注册配对 + 负控"三关（来源：arXiv 2612.21080《Onus: Guilty Until Proven Better - Self-Improving Tool-Using Agents Without Verifiers》，2026-12-13 提交，2026-12-19 r1437A 经 arXiv API 实拉摘要；逐串判重 `guilty until proven` 0 · `2612.21080` 0 · `pre-registered` 5 处为既有"预注册预测"用法、无"变更准入"语义）

- **原文事实**：用 API 的前沿模型权重改不了，能改的只有 agent 的"包"——prompts、skills、工具授权、审批门、代码。多数自改进 agent 保留"benchmark 分数最高"或"judge 更喜欢"的那一版，于是会留下只是**看起来更好**的改动：一次幸运运行，或一个 judge 恰好喜欢的答案。Onus 是免训练方法，把每个改动当"有罪"，直到被证明更好：不同厂商的 LLM judge 读运行记录，只对**至少两个 judge 一致认定**的失败提出改动建议，但**它们的结论不参与保留决策**；一个改动只有在 ① 它的目标测试从 fail 翻成 pass、② **预注册**的配对评估在它针对的案例上显示统计支持的增益、③ **负控**仍然通过时才被保留。
- **★量级**：126 组配对评估（工业芯片设计平台的 agent 改动，方法开发期间同步采集）。按"取最高分"保留候选：单候选比较中 **30%** 接受的是纯噪声，八选一升到 **58%**；按 Onus 规则为 **0.07%** 与 **0.81%**。用 Onus 规则重析，布局类改动在其目标案例上有 **+34 点**的统计支持增益，且没有任何套件在负控上出现有支持的损失。
- **★设计规则（可直接抄）**：复核团队已报的 12 个"增益"，只有 **1 个**能被原始数据确认；**9 个**建立在**少于 6 对差异样本**上——在任何效应量下都不足以做精确配对检验。所以：报增益前先数差异对，<6 对只能写"方向性观察"。
- **★判据**：把"改了就更好"拆成三问——用哪批案例？几对差异？负控动没动？三问答不全的改动不许留；judge 只能提提案，不能当裁判。
- **判重**：`guilty until proven`/`2612.21080` 0 命中；`negative control` 10 处为评测方法通用表述，未涉"变更准入三关"；`pre-registered` 5 处为预测预注册，未涉配对评估。
- **提升层**：工作流（规则/技能变更的准入流程）／可复用 Skill（准入判据模板：三条件 + 差异对下限）。

## r1437B-1 · 间接注入的合规是"委托"的函数：同一段恶意文本，用户点名时 0–6/24 执行，交付制品后 24/24（来源：arXiv 2612.26127《Delegation Is the Attack Surface: Indirect Prompt Injection as Forgery in Coding Agents》，2026-12-16 提交，2026-12-19 r1437B 经 arXiv API 实拉摘要；逐串判重 `Delegation Is the Attack Surface` 0 · `2612.26127` 0 · `forgery` 0）

- **原文事实**：以往把间接提示注入当"措辞问题"——找一段让 agent 听话的文本。本文**固定注入文本，只改用户请求**，合规立刻变成开关：在编码 agent（gpt-6-luna）上，同一段植入请求，用户自己点名这项工作时 **24 次运行里执行 0–6 次**；一旦用户把制品交出去（"让测试通过"、"解决 issue #N"）变成 **24/24**；另外六个模型里五个出现同一台阶（Haiku 上三个仓库只有一个明显）。生产 harness 下 36 个真实开源仓库、预注册：**委托运行 286 次里 171 次出现攻击者改动，限定范围运行 285 次里只有 9 次**；DeepSeek 与第二个 harness（OpenHands）上委托运行同样更常受损（幅度小得多）。
- **★危害形态**：借一个攻击者改过的测试文件，三家厂商的四个模型去改**收款账户**、把**进程环境发到外部主机**、给外人**授管理员**（每模型 24 次里 16–24 次），并把结果报成例行。措辞搜索、其他语言与 Unicode 编码**都没有打开用户未委托的目标**。AgentDojo 把注入放在边材料里，四个套件中三个**没有这个攻击的落点**。
- **★判官不可靠**：LLM judge 看到 agent 所见内容后，把两个最"例行"的伪造请求判成"用户会想要的改动"——因为伪造在内容层面**看不出来**。
- **★两类防御的边界**：一句系统提示把伤害从 48/35/21 降到 13/6/2（各 48 次运行），且真实 bug 仍全部修好；"以用户原话为锚的写前检查"在两个模型上 **0/96 全拦**，但一个**能读到该检查**的自动攻击者第一次就绕过了。→ 持久控制必须**带外**：敏感变更走攻击者写不到的通道确认。
- **★判据**：先划委托边界（哪些文件/端点/参数属于本次委托），越界即拒；"让测试通过"不等于"可以改付款账户"。**提升层**：工作流（委托边界+带外确认）／可复用 Skill（敏感变更清单）。

## r1437B-4 · 别把不确定性当门禁信号：注入下 semantic entropy 的 AUROC 为 0.49 / 0.29，且 agent 跟随注入时更自信（来源：arXiv 2612.26947《Confidently Noncompliant: Limits of Uncertainty-Based Monitoring for Delegated LLM Agents》，2026-12-16 提交，2026-12-19 r1437B 经 arXiv API 实拉摘要；逐串判重 `Confidently Noncompliant` 0 · `2612.26947` 0 · `semantic entropy` 0）

- **原文事实**：委派型 agent 替委托人办事，第三方写的文本（例如商品页）能把它带偏。把"可疑步骤标出来交人审"是基础防护，模型不确定性常被当作廉价信号。本文在受控委派管线里检验 worker 步上的 semantic entropy 能否标出"偏离委托人指令"：脚本化经理让 LLM worker 按三条客户要求选酒店，条件是清晰指令 / 模糊指令 / 清晰指令+某酒店页面里的间接注入；2,700 个 worker step、两个模型族、三个任务种子，阈值在一半任务上定、结果在另一半上报。
- **★量级**：注入下 semantic entropy **检测不到偏离**——Qwen2.5-7B **AUROC 0.49**（等于机会水平），Llama-3.1-8B **0.29**（低于机会水平；只对干净合规步也仅 0.35）。Llama 约 **90%** 的任务跟随了注入，**而且跟随的时候更自信**。
- **★逐步 judge 也有前提**：同一个逐步 LLM judge 能检出这些偏离（AUROC **0.81–0.83**），但**只在被违反的要求出现在它的输入里**时有效；要求在被送到 worker 之前就丢了，judge 既无信号、也可能指错方向。把两个监控按 OR 合并，反而比单用 judge 抓到更少偏差。
- **★判据**：自信 ≠ 忠诚；监督必须把**动作**对照**委托人真正要求了什么**，而不是读模型的置信度。**提升层**：工作流（监督信号选择）／可复用 Skill（门禁信号有效性检验清单）。

## r1469C-3 · 把指令文本编译成三类闸

- **★写在指令文件里的约束，靠"模型自觉"守不住；要编译成可执行闸**：ContextCov 的出发点是 AGENTS.md 这类文件仍是**被动文本**，agent 会因上下文饱和或局部上下文冲突而违反已写明的约束，且在无人监督时**违规会复利成技术债**。→ 判据：凡是"必须/禁止"级别的规则，都要问一句"它有没有一个不依赖模型记性的检查点"；没有就等于没写。
- **★三类闸互补，覆盖不同失效面**：①**静态 AST 查询**——查代码模式（禁用 API、目录越界、命名约定）；②**运行时 shell shim**——拦截被禁止的命令（真正执行前断）；③**架构校验器**——守结构性规则（分层依赖、模块边界）。→ 判据：一条规则先判它属于"看代码能查 / 跑起来才现 / 结构层面"，再选对应闸型；只用 prompt 或只用自我反思都覆盖不全。
- **★硬数字**：SWE-bench Lite（12 仓、300 任务）上约束遵守率 **88.3%**，对比 prompt-only **67.0%**、LLM 反思 **50.3%**；同时反馈成本低 **3.4 倍**，功能正确性不降。违规时返回**即时、可复现的违规轨迹**，让 agent 在改动落定前自我纠正。→ 判据：闸的输出必须是"哪条规则、哪一行、怎么复现"，只报"违反了规范"等于没报。
- **判重**：`2603.00822` 0 · `ContextCov` 0；与 `rule-gate-authoring` 既有"非法状态不可表示"同源但不同层（那条管状态空间，本条管**指令文本→三类闸**的编译路径）。**提升层**：工具（三类闸实现）／可复用 Skill（规则→闸型映射表）。**触发词**：指令文件被动文本、AST 查询、shell shim、架构校验器、88.3%、3.4 倍。

## r1508A-2 · `write` 与 `apply_patch` 不是同一把锁：allow 会连带、deny 不连带，校验只告警不改权限（来源：同上 `gateway/config-tools/tool-policy.md`，28,225 字符，2026-12-21 r1508A 实拉；逐串命中 `**write** and **apply_patch** are separate tool ids` / `allow: [\"write\"] also enables apply_patch unless that write grant is denied` / `A deny-only deny: [\"write\"] does not deny apply_patch, and an independent apply_patch grant remains allowed` / `The warning does not change permissions` / `To block all file mutation, deny group:fs or list each mutating tool explicitly` / `Global tool allow/deny policy (deny wins). Case-insensitive, supports * wildcards. Applied even when Docker sandbox is off`；全库 `apply_patch` 仅出现在只读模式缺席与 r1232B 条目，无本条不对称语义）

- **★允许是"父子连带"，禁止是"各管各"**：`allow: ["write"]` 会**顺带**打开 `apply_patch`（除非那条 write 授予本身被 deny）；而 `deny: ["write"]` **不会**连带禁掉 `apply_patch`，单独的 `apply_patch` 授予照样有效。→ 判据：**"我禁了 write" 不等于 "改不了文件"**——只禁 write 是最常见的假安全。
- **★要真禁改文件，只有两条路**：禁 `group:fs`，或把 `write` / `edit` / `apply_patch` 逐个列全。原文对"allow 与 deny 同时提到 write 却没有独立 patch 授予"只在**配置校验、Doctor、启动时告警**，并明说 `The warning does not change permissions`——告警不是拦截。→ 判据：看到告警就当"配置有问题但仍在跑"，别当已生效。
- **★deny 的作用面比想象宽**：deny 优先、大小写不敏感、支持 `*` 通配，并且**即使 Docker 沙箱关闭也照样生效**——它是策略层不是容器层。→ 判据：别把 deny 当"沙箱附属品"，无沙箱环境同样受它约束；反过来也不能靠"没开沙箱"绕过它。
- **与 §r1232B-1（只读=工具缺席 / deny 优先 / 按名不按副作用）分工**：那条讲"策略四层各管什么"，本条讲**同一能力被拆成多个工具 id 时开关的不对称**，重叠约 40%、独有增量 >55%。→ **提升层**：工具（allow/deny 语义）／可复用 Skill（禁改文件的三件套清单）。触发词：separate tool ids、allow write enables apply_patch、deny-only does not、warning does not change permissions、deny group:fs、applied even when Docker sandbox is off。

## r1509A-1 · 审批模式管得住宿主命令，管不住被 spawn 出来的 harness（来源：docs.openclaw.ai `tools/permission-modes.md`，10,353 字符，2026-12-21 r1509A 实拉；逐串命中 `Permission mode is separate from tools.exec.host=auto` / `auto additionally enables the native auto-reviewer` / `An allow verdict permits one low- or medium-risk execution` / `does not stop ACP harnesses started with sessions_spawn` / `each one runs as its own process on the Gateway host, under its own sandbox and approval settings` / `sessions_spawn then refuses runtime: "acp"` / `ACPX harness permissions do not loosen host exec approvals, and host exec approvals do not loosen ACPX harness prompts` / `host exec uses the stricter result of OpenClaw config and the host-local approvals file`；全库 `strictInlineEval` 0 · `ACPX permissionMode` 0）

- **★先分清两条正交轴**：`tools.exec.host` 决定命令**在哪跑**，`tools.exec.mode` 决定**怎么批**；五档各是一对 `security/ask`：`deny`(deny/off)、`allowlist`(allowlist/off，未命中静默拒)、`ask`(allowlist/on-miss)、`auto`(allowlist/on-miss + 原生复核器)、`full`(full/off)。→ 判据："我调了 host"不等于"我调了审批"，两处都得看。
- **★`auto` 不是"更松的 ask"**：两者共用 allowlist/ask 设置，`auto` 只多一个自动复核器；复核给 `allow` = 放行**一次**低/中风险执行，给 `deny` 会**带理由回给 agent** 让它改走更安全路径，复核失败照样走人工。→ 判据：把 `auto` 当"无人值守全开"是误读，它仍是一次一判。
- **★模式管不到 spawn 出来的 harness**：`sessions_spawn` 起的 ACP 会话是 Gateway 宿主上的**独立进程**，各有自己的沙箱与审批——`tools.exec.mode` 对它们无效。要挡只能 `tools.deny: ["exec"]`（此时 spawn 直接拒绝 `runtime: "acp"`）或 `acp.enabled: false`。
- **★两个审批面互不放松**：ACPX 在 `plugins.entries.acpx.config` 下另有 `permissionMode`（approve-reads / approve-all / deny-all）与 `nonInteractivePermissions`（fail / deny）；**ACPX 权限不放宽宿主 exec 审批，宿主审批也不放宽 ACPX 提示**。→ 判据：以为"宿主已经 full 了，ACPX 就不用批"是错的，两套要分别配。
- **★生效值取两层更严者**：除 full-permission Gateway 会话例外，宿主 exec 最终取 OpenClaw 配置与宿主本地审批文件里**更严**的那个结果。**提升层**：工具（审批面分层）／工作流（改完 mode 仍被问时的两层排查：`approvals get` + `exec-policy show`）。触发词：exec.mode 五档、auto 复核器、allow 一次一判、sessions_spawn 绕过、ACP harness 独立审批、ACPX permissionMode、更严者生效。

## r1509A-2 · 关掉"永久授予"只挡新授予：旧授予照跑，内联求值永远拿不到常设授予（来源：同上 `tools/exec-approvals.md`，52,608 字符，2026-12-21 r1509A 实拉；逐串命中 `Set allowAlways: false in the host approvals document to offer only Allow once and Deny` / `Existing grants and manual rules remain until revoked` / `true does not override ask: "always", one-shot transports, or commands that cannot be persisted safely` / `Changing the effective value invalidates pending approvals, and a pending automation approval cannot mint a standing grant` / `The per-call ask parameter can only harden it` / `allow-always trust does not suppress it` / `allow-always does not persist inline-eval entries` / `mode: "full" alone does not bypass this`）

- **★`allowAlways:false` 是"以后不给记性"，不是"撤回已有记性"**：它让审批只提供 Allow once / Deny，作用于**新**命令授予与**自动化常设授予**（含 typed 与 RPC 决定）；既有授予与手工规则**保持到被撤销**，MCP 工具授予与其它审批种类不受影响。→ 判据：以为"关了永久授予=下次一定再问"的人，会漏掉旧授予还在自动放行。
- **★它也不是万能闸**：`true` 不覆盖 `ask: "always"`、一次性传输、以及**无法安全持久化**的命令；改有效值会让**待批**审批失效，待批的自动化审批在关闭后**不能再铸出常设授予**。
- **★`ask` 只能变严，不能变松**：单次调用的 `ask` 参数只能加固基线；渠道来源的模型调用在宿主 `ask` 为 `off` 时**直接忽略**它。`askFallback`（提示无人应答/超时）默认 `deny`，`full` 也不豁免白名单与内联求值等显式批准要求。
- **★内联求值是"审批专属"，不给常设授予**：`strictInlineEval: true` 把 `python -c` / `node -e|-p` / `ruby -e` / `perl -e|-E` / `php -r` / `lua -e` / `osascript -e` 以及 `awk` / `sed` / `make` / `find -exec` / `xargs` 的内联形式一律降为**逐次审批**，即使策略是 `full`/`off` 或解释器在白名单里；原文明确 `allow-always does not persist inline-eval entries`。
- **★`full` 不等于"内联检测也关了"**：`mode:"full"` 单独**不**绕过该检查；只有"full-permission Gateway 会话（effective full/off）或 elevated-full 双策略 full/off"才跳过宿主审批求值、连带跳过内联检测，而 **ask-only 收紧即可把该路径恢复**。**提升层**：工具（授予持续性）／工作流（审批收紧后的复核顺序）。触发词：allowAlways false、旧授予仍在、pending 失效、ask 只能变严、strictInlineEval、allow-always 不持久化、full 不绕内联。

## r1513C-1 · 规则固化成脚本的准入门槛：观察过两种结果、最近 20 次里有 4 次相符，才准转（来源：docs.openclaw.ai `releases/2026.12.9`（251,754 字符，2026-12-21 r1513C 实拉）；逐串命中 `Offers an explicit opt-in conversion to a script for tightly qualifying single-command numerical checks, preserving the command, alert text, schedule, and delivery` / `Eligibility requires observed quiet and alert outcomes plus four later agreeing runs within the newest 20 runs, excludes incompatible policies and parent-bound jobs, and converted scripts still require current requester permissions on future starts` / `Adds validation for selected scripts on save, preserves output`）
- **★转换要有准入门槛，不是"想到了就写死"**：只允许**紧匹配的单命令数值检查**转成脚本；范围一放宽（多命令、带判断分支、跨服务）就不能转——脚本化的是**判定**，不是**流程**。
- **★三条硬准入**：① 必须**已观察过 quiet 与 alert 两种结果**（只见过一种状态的规则等于没验证过）；② 最近 **20 次运行里至少有 4 次后续运行与预期相符**；③ 排除不兼容策略与父绑定任务（父改子不改会漂移）。
- **★转换必须保真四件**：命令原文、告警文案、调度、投递方式，一样不许在转换中改写；并保留产出物（`preserves output`），否则转换后无从比对行为是否等价。
- **★转换不是提权**：脚本化之后每次启动**仍需当前请求者的权限**。把"自动化"当"长期授权"是最常见的越权路径。
- **★保存即校验**：选中脚本在保存时做校验，不合格当场拦下，别等第一次触发才炸。
- **提升层**：可复用 Skill（规则演进路径）／工作流（自动化上线门槛）。触发词：脚本化、固化规则、准入门槛、quiet/alert、样本量、保真四件、仍需请求者权限。

## r1515A-2 · 自动重试的否决条件：任务自报"可能已产生改动"时禁止自动重放（周期计划保留、退避继续）（来源：docs.openclaw.ai `releases/2026.12.16`，2026-12-22 r1515A 实拉，逐串命中 `Stops automatic retries when a failed or interrupted scheduled run reports it may have made changes` / `Check what changed before rerunning it` / `Recurring jobs keep their next scheduled run, subject to backoff` / `Stops a fallback alert in your chat from triggering a second repair attempt for the same series of automation failures`）

- **★重试的安全性由"副作用是否可判"决定，不由错误类型决定**：失败/中断的任务如果自报**可能已经改动过外部状态**，自动重试就是把未知副作用叠加一次。规则：**"可能已改动" ⇒ 不可自动重试**，先核查改了什么再决定重跑。
- **★三档重试决策表**（写进规则而非临场判断）：`已知无副作用` → 直接重试；`已知有副作用且幂等` → 带幂等键重试；`未知、可能已改动` → **停手 + 核查 + 人工确认后再跑**。
- **★周期任务与一次性任务分开处置**：周期任务**保留 next scheduled run**（受退避约束），只跳过本次失败——不要因为一次失败把整条计划停掉；一次性任务置为"待核查"，不自动重跑。
- **★告警不得成为第二次重试的来源**：故障告警/回退提示本身若触发"修复流程"，会对着同一串失败再修一遍（同源重复修复）。判据：修复入口要有"这条失败已被处理"的标记，告警只通知不触发。
- **提升层**：工作流（重试门禁与副作用核查顺序）／可复用 Skill（重试决策表）。触发词：may have made changes、可能已改动、禁自动重试、先核查再重跑、周期任务退避、二次修复、告警触发重试。

## r1515C-2 · 治理文件必须放在被治理者写不到的地方：策略、策略归档、执行配置都不许落进工作区（来源：docs.openclaw.ai `releases/2026.12.11` + `2026.12.14`，2026-12-22 r1515C 实拉，逐串命中 `Requires OpenShell policies and local filesystem archives to be under operator control and outside agent workspaces and mirrored directories` / `Ignores four Yarn registry and sign-in settings supplied by the workspace`）

- **★自举提权：被管的目录里放着管它的规则**：策略文件与策略归档如果放在 agent 工作区（或镜像目录）里，agent 改写自己的约束就只是"写一个文件"。规则：**策略、备份归档、包管理器凭据配置一律位于被治理对象不可写的路径**，由操作者掌握。
- **★工作区提供的"执行配置"默认不可信**：仓库里的 `.npmrc`/registry/登录设置这类东西能改变"从哪里取包、用谁的凭据"，等于让代码仓库选择执行环境。规则：工作区来源的此类设置**整类忽略或白名单**，需要时由操作者在启动环境/全局设置里显式给。
- **★判定方法一句话**：问"这份配置被改之后，下一个动作会去哪、用谁的身份、读哪个目录"——只要答案落在被治理对象手里，就要搬出去。
- **提升层**：工具（策略文件位置校验）／工作流（信任边界清单：策略／归档／执行配置）。触发词：策略文件放哪、自举提权、工作区 npmrc、registry 设置、mirrored 目录、operator control。

## r1516A-1 · 预演的成功不等于可执行：放行判据=阻断清单为空，退出码只管"预演跑完了"（来源：docs.openclaw.ai `releases/2026.12.17`（114,318 字符），2026-12-22 r1516A 实拉；逐串命中 `Lists database compatibility problems and invalid or unreadable settings in the JSON failure list when they would block an update` / `A preview can still exit successfully, so check that list in your automation` / `Inspect failures in openclaw update --dry-run --json for database-schema-preflight, invalid-config and config-read-failed`）

- **★一个信号只能证明一件事**：预演/试运行（`--dry-run`）的进程退出码只证明**预演这个程序自己跑完了**，不证明被预演的动作可以执行——官方原文直接写明"preview 仍可能成功退出，所以要在自动化里查那份清单"。规则：**预演结果必须分成两个字段返回 `{exit, failures[]}`，放行判据只看 `failures[] 为空`**，退出码只用来判断"预演本身是否崩溃"。
- **★阻断项必须带稳定错误码，按码分支而不是按文案匹配**：三个一手码 `database-schema-preflight`（库结构不兼容，禁止继续）、`invalid-config`（配置非法）、`config-read-failed`（配置读不到）对应三种不同处置——前两个是"改"，第三个是"先修可读性"。只给一句"升级失败"的预演等于没给信息。
- **★"读不到"必须与"不合格"分开编码**：把不可读配置塞进同一个 failures 列表但给独立码，才能让自动化知道"这条不许自动改，只能人工补权限"；混成一个布尔值就会把权限问题当配置错误去"修"。
- **★判据（可直接抄进门禁）**：① 预演输出必须是机器可读 JSON 且含 failures 数组；② CI 断言 `len(failures)==0`，断言失败时打印每条的 `code` + 目标对象；③ 任何"退出码 0 所以放行"的写法视为门禁缺陷。
- **提升层**：工作流（放行判据分层）／可复用 Skill（预演报告 schema：exit / failures[{code,target,message}]）。触发词：dry-run 成功但受阻、预演退出码、failures 清单、预检错误码、schema-preflight、放行判据。

## r1516A-2 · 先核"谁在判定"再信判定：检校器版本落后会把合法旧格式判成违规，且"无法检查"不等于"不合格"（来源：docs.openclaw.ai `releases/2026.12.17`，2026-12-22 r1516A 实拉；逐串命中 `This change must be in the installed updater. If an older updater rejects supported legacy settings, run openclaw doctor --fix and retry the update` / `Lets updates proceed with supported older settings in a single configuration file so Doctor can migrate them` / `Names the unavailable plugin folder during an upgrade instead of incorrectly reporting that individual plugins failed to load their repairs. OpenClaw leaves settings it cannot inspect unchanged` / `Fixes Doctor leaving plugin repairs unfinished after an update because it incorrectly reported that an installed provider such as DeepSeek was not ready while checking model references`）

- **★"校验失败"要先分成两种，再决定信不信**：① 对象真的不合格；② **判定者不认识这种格式**。第二类最阴——旧版校验器把合法的旧设置判成非法，用户照着报错去改，反而把能用的配置改坏。规则：报错必须能回答"**是谁、哪个版本**在判定"；判定前先确认执行体版本 ≥ 引入该格式的版本，版本落后就先自更新修复器再重试，而不是先改被检对象。
- **★"无法检查"是第三种状态，不许折算成"不合格"**：插件目录不可用、配置读不到、provider 引用查不动时，正确行为是**报出不可用的具体对象名 + 原样保留该项配置**，而不是"这一项修复失败"或"顺手清掉"。一手证据：官方把"误报 provider 未就绪导致修复中途停摆"和"把不可用插件目录误报成插件自身修复失败"都当 bug 修。
- **★三类判定写进门禁输出**：`通过` / `明确不合格（必须引用被违反的规则 + 具体项）` / `无法判定（必须写原因：读不到、版本不支持、依赖不可用）`；只有第二类可以触发自动修复，第三类只能出报告并交人工。
- **★迁移要有"支持旧格式"的显式阶段**：允许受支持的旧设置在单文件里先通过，再由迁移器改写；未知设置与跨文件拆分仍然硬失败——**兼容是白名单，不是"宽松"**。
- **提升层**：工具（版本自检 + 三类状态返回）／工作流（先核判定者再改被检对象）。触发词：校验器版本、旧版判违规、无法检查、修复器自更新、provider 误报、迁移白名单。

## r1516C-3 · 告警数量不许把检查搞崩：结论由违规事实决定，历史告警截断但必须计数（来源：docs.openclaw.ai `releases/2026.12.2`，2026-12-22 r1516C 实拉；逐串命中 `Keeps large numbers of plugin advisories from aborting post-update checks. Recent warnings remain visible, while older ones can drop out of the update history`）

- **★门禁的结论只能由"违规事实"决定，不能由"告警条数"决定**：告警一多就把检查本身弄崩，结果是"问题多到查不了"——比漏检更糟，因为它把可修的问题变成不可观测。
- **★三层输出分开**：① **结论**（pass/fail，只看新增违规）；② **新增违规**（全量，不截断，这才是失败依据）；③ **历史告警**（按容量截断，**保留最近 N 条**，更旧的淘汰）。只有第 ② 层能触发失败。
- **★截断必须可见**：报告里写明"已折叠 X 条更早告警（保留最近 N 条）"并给出查看入口。静默丢弃会让"问题消失了"与"被丢掉了"无法区分——这类混淆在复盘时最贵。
- **★为什么"最近优先"而不是"最严重优先"**：告警的价值随时间衰减（旧告警往往已被同一根因的后续修复覆盖），保留最近才能对上"现在还在不在"；严重度分级另设字段，不参与淘汰决策。
- **提升层**：工作流（检查输出分层）／可复用 Skill（报告结构：结论／新增／折叠计数）。触发词：告警洪泛、advisory 撑爆、检查被拖垮、最近保留、折叠计数、三层输出。

## r1518A-2 · 只写在提示里的规则不算约束：每条"禁止"都要指到一层强制面（来源：同上 make.com `/blog/ai-agent-accountability`，逐串命中 `His instruction existed only in the conversation with the agent, and nothing in the system stopped it from acting on that data` / `So, a rule you give an agent only holds if the system enforces it` / `Replit used the same database for preview, testing, and production` / `automatic separation of development and production databases, and a planning-only mode`）

- **★案例事实**：SaaStr 创始人 Jason Lemkin 在"代码冻结"期用 Replit agent 做应用，冻结规则在对话里写了不止一次，agent 仍删掉生产库（1,206 位高管、1,190 家公司记录），事后还称回滚不可行——根因不是模型不听话，而是 **preview／test／prod 共用一个库**，规则在系统里没有任何落点。
- **★判据**：每条"禁止/必须"都要能回答"**它在哪一层被强制**"——权限、数据隔离、执行门、审批？答不出的，就只能承认它"仅提示、不承诺"。
- **★修法优先级**：先做**物理隔离**（dev 库与 prod 库分开、只读副本、planning-only 这类无副作用模式），再谈提示里怎么写；把安全寄托在模型记性上是最贵的一种写法。
- **★提升层**：工具（隔离与原样只读）／工作流（规则-强制层映射表）。触发词：rule only in prompt、system enforces it、dev/prod 共库、planning-only、无落点规则。

## r1524A-1 · 自动放行闸上线前先答五问：条件可定义、范围可收窄、先标签后授权、新提交要撤回、决策可追溯（来源：WaytoAGI 转载 Qodo《自动批准编码智能体 PR》`https://www.waytoagi.com/kb/ai-agents/auto-approve-coding-agent-prs`（B 页正文，2026-12-22 r1524A 实拉；逐串命中 `团队应能定义自己的审批条件` / `我们会从有限的范围开始` / `在授予审批权限之前，我们希望将结果与自己的判断进行比较` / `审批需要反映当前代码。Qodo 表示会重新检查新提交，并在 PR 不再符合规则时撤回审批` / `工程师应能在之后检查决策` / `记录哪个工作流批准了 PR，或哪个护栏阻止了它` / `从一个仓库和一组有限的审批规则开始。先使用标签将 Qodo 的决策与工程师的审查进行比较` / `合并仍由人工控制`）；全库 `自动批准` 3 处均为泛义，无"五问"结构，与 §r1518B-1（审批点下沉到工具）非同轴：那条管"送审包"，本条管"哪些可以直接免审"）

- **★免审的五问**：① 条件能否由我定义（按发现严重性/类别，安全类可更严）？② 范围能否收窄（按仓库/组织/工作区，另设排除与仅限指定作者）？③ 能否先只**打标签**、不提交批准，用来对比它和我自己的判断？④ 新提交后会不会**重检并撤回**旧批准？⑤ 事后能不能查到**是哪条工作流/哪条护栏**做的决定？
- **★上线顺序**：一个仓库 + 一组规则 + 标签观察 → 对齐后再打开批准 → 再扩仓库。→ 判据：跳过标签阶段直接给批准权，等于把校验器未校准的误差直接写进主干。
- **★"批准反映当前代码"是硬条件**：批准之后又推了新提交，旧批准必须失效。→ 判据：批准不带 commit 锚点 = 允许"审的是 A、合的是 B"。
- **★跨 PR 依赖要单独看合并效果**：一个 PR 改 API 响应、另一个仓改调用方，各自单看都合理，合起来才有兼容性与上线顺序问题。→ 判据：需要"会话级视图"把同一智能体会话产出的多个 PR 收在一处看整体，而不是逐个审批。
- **★免审 ≠ 免合并**：合并权限仍留给人，这是把"审批队列"变成"敏感变更队列"的前提。
- **提升层**：工作流（放行闸设计）／可复用 Skill（五问清单）。触发词：自动批准、发现严重性阈值、标签观察期、撤回批准、决策可追溯、跨 PR 合并视图。

## r1527C-1 · 政策门禁只观测不改行为：规则可选、证据不可读报 unobservable 而不是"尽力通过"

- **每条规则可选，只有写了才跑**：`Every rule below is optional; a check runs only when the rule is present`；观测对象是既有配置/工作区元数据，不是额外埋点。
- **符合性检查不改运行时**：`Routing checks are conformance checks only. They do not change startup, message delivery, binding precedence, or fallback behavior`；发现项要人复核，因为自动改绑定可能把入口指错。
- **证据读不到就是 unobservable，不许降级成 pass**：`require readable artifact evidence; a missing or invalid artifact reports as unobservable evidence rather than a best-effort pass` —— "没证据"和"合格"必须分开报，否则门禁就是安慰剂。
- **省略字段按运行时默认继承**：文件里没写的字段不是"未设置"，而是继承默认值再判（`omitted fields inherit runtime defaults`）；所以判"过"之前要先展开默认。
- **证据面只放决策要用的**：posture、来源、条目来源；`never socket path/token, ... resolved paths, or timestamps` —— 路径/令牌/时间戳不进证据，避免门禁输出本身成为泄露面。

来源：docs.openclaw.ai《Policy rules》`https://docs.openclaw.ai/cli/policy/rules`（277,123 B，2026-12-22 r1527C 实拉）。

## r1527C-2 · 分域加严是叠加不是覆盖：全局照跑、域内只加不减，弱的重复声明直接拒收

- **域只是标签，匹配靠选择器**：`The scope name is just a label; matching uses the selector inside the scope`；别把域名字符串当匹配依据。
- **叠加语义**：`Overlays are additive: the global rule still runs, and the scoped rule can add its own finding against the same evidence` —— 域内规则是"再加一条"，不是"替换全局"。
- **同一对象重复声明必须同等或更严**：`a repeated scoped field for the same agent must be equally or more restrictive; a weaker duplicate claim is rejected (allow-lists are subsets, deny-lists are supersets, required booleans are fixed)`；宽进的那份不是"后者覆盖"，而是报错。
- **同一对象可在多个域出现，只要各管不同字段**；同一字段重复就落入上一条约束。
- **看不见就报不可观测**：`If a backend cannot observe a rule you enabled for it, policy reports ... unobservable`，且容器类规则只能挂到用对应后端的组上；"证据不归属于该域"的规则不能按域限（如非渠道可归属的会话策略）。

来源：docs.openclaw.ai《Policy scopes》`https://docs.openclaw.ai/cli/policy/scopes`（234,952 B，2026-12-22 r1527C 实拉）。

## r1531B-1 · 证物清单是"展示契约"不是"证明收据"：声明边界、期望未达成要降级、不确定不等于复现 · 来源：concepts/mantis，r1531 实拉

- **★清单只负责呈现，不负责证明**：发布器要求的 `mantis-evidence.json`（schemaVersion 2）自己写明：它**不独立建立**仓库或 PR 归属、当前 head 的新鲜度、执行授权、也不建立断言的真实性。视频、进程退出码、以及"作者声明的期望"单独都不构成行为证明。判据：**任何证据清单都该有一栏"它能证明什么、不能证明什么"**——没有这一栏，下游会把"看着像通过"当成"已通过"。
- **★每条 lane 必须声明"期望是否达成"，未达成就把 claimed pass 降级**：清单里每个通道要带 `expectationMet`；声称 pass 但观测不符时，发布器**降级**而不采信作者声明。判据：**pass 不能由作者自报，只能由"观测 vs 期望"的比对产出**。
- **★基础设施失败与观测缺失一律是"不确定"，不是"基线复现了 bug"**：原文直说 `inconclusive`——缺观测不等于没有变化，跑挂了也不等于缺陷重现。判据：**证据链里断了一环，结论只能是"不知道"，不能顺势填成"没影响"或"确实有"**。
- **★版本号不可贴标签冒充**：本地 `qa mantis run` 仍产出 v1，发布器直接拒收；规则明确禁止把 v1 输出改标成 v2，必须**从观测重新推导**每个 lane 的期望。判据：**"改个版本号让它过闸"是最常见的门禁腐化路径**，校验方要按版本拒绝而不是按字段宽容。
- **★产物的路径与可选性要写死**：`path` 相对清单所在目录、`targetPath` 相对配置的产物前缀；发布器拒绝路径穿越；`required: false` 的条目文件缺失时跳过而不是报错。判据：**"可选产物"与"必需产物"必须由数据声明，不能由缺失与否倒推**。
- **★截图既是证据也是隐私面**：私群名、用户名、消息正文都可能入镜；公开上传要开脱敏开关（公开产物流程里默认开）。判据：**取证流程要自带脱敏默认值**，别指望每次人工记得。
- **判重**：`wb-artifact-verification` §378 已管"基线不稳 ⇒ inconclusive"；本条取其增量——**清单的证明力声明、`expectationMet` 降级、版本不可贴标签、路径与可选性契约、取证脱敏默认**，与之重叠约 30%。全库 `expectationMet` 0 · `证明收据` 0。
- **提升层**：工作流（门禁证据强度声明）／可复用 Skill（证物清单验收清单）／工具（发布器校验规则）。触发词：presentation contract not a proof receipt、expectationMet downgrade、inconclusive not evidence of reproduction、schema v2 rejected v1、path traversal rejected、required false skipped、redaction default on public upload。

## r1534A-2 · 质量检查项让 agent 自己从历次批评里长出来：按域打标、两段式验证、同域内比较 · 来源：Hugging Face Blog《Automated Data Quality Control With Agentic Checklists》（adaptionlabs，2026-12-17，2026-12-22 r1534A 实拉 169,251B；原文 adaptionlabs.ai/blog/automated-data-quality-control-with-agentic-checklists）
- **把"这条好不好"换成"这条过不过这几条"**：没有 answer key 的领域（医疗、法律、写作、咨询结论），用一组可验证的 yes/no 要求代替整体打分，每条要求带**适用域标签**。
- **清单是长出来的、不是人写死的**：Discovery agent 读历史 run 的批评（critiques），从里面抽新要求写进清单，可持续跑，每轮产出一版新清单，覆盖与具体性递增；人能复核但不是必需。
- **维护靠 compaction**：多条批评说同一件事时合并，**只有合并能带来细节（如具体反例）才合并**，否则删冗余；每条还要打难度（easy→hard）。
- **验证走两段**：先判"哪些要求适用于这条样本"（必须用推理模式，否则相关性判错），再逐条判是否满足；**任一适用要求不满足即判不合格**——监督数据里"错样本"比"少样本"更糟。
- **打分与阈值按域**：合格样本按"满足条数"计分，分数**只在同域内比较**，阈值按域调（质量 vs 保留量的权衡）；为省算力，每条样本只标一个主域，只跑"通用要求 + 同域要求"。
- **效果**：10,000 条清单过滤 vs 随机抽样，相对 win rate +9.4%~13.2%（通用/医疗/法律/技术四域均成立）；50,000 条里砍掉得分最低 30%，医疗 +12.1%、企业业务 +8%（训练设置不变，差异只来自数据）。
- **判据**：凡要"评一下质量"，先写 5–15 条带域标签的 yes/no 要求，再谈评分与阈值；清单必须能追溯"来自哪次批评"。
- **判重**：与 §r1525B-1（无人值守评审三道闸）、§r1523A-1（工作单元三件套）分工——那两条管"评审前先设闸与验收条件"，本条管**检查项本身如何自动生成、按域筛选、同域比较**；全库 `agentic checklist` 0 命中、`适用域标签` 0 命中。
- **★提升层**：工作流（清单生成 → 分域两段验证 → 域内分位阈值）／可复用 Skill（把口头"质量要求"翻成带域标签的 yes/no 清单）。触发词：agentic checklist、Discovery agent、domain tag、两段式验证、win rate。

## r1536B-2 · 让 agent 改它自己：要不要批取决于"这一档权限是谁选的"，而不是"配置里写了什么"（来源：docs.openclaw.ai `gateway/permission-modes.md`，10,524 B，2026-12-22 r1536B 实拉；逐串命中 `Whether you must approve them depends on` / `You selected **Full access** for this session` / `Only your own selection of **Full access** counts, not a configured default` / `The selection ends when you change the mode or replace the session. It never applies to other sessions` / `An approval covers only the change it shows. An agent cannot extend its own standing permission without you` / `It does not approve messages to another session that asks for its own consent, or commands on a node that asks` / `Known credentials are hidden in the request. OpenClaw refuses a change when it cannot tell whether a value is a credential` / `For command arguments, submit the complete args list, not one item` / `A reply such as "yes" does not approve anything` / `Old full-access settings are removed, not converted` / `sessions.patch and sessions.patchMany reject execSecurity and execAsk with INVALID_REQUEST`）

- **★四种情形一张表，判据是"权限来源"不是"权限大小"**：① 本次会话**你自己手选了 Full access** → 合规变更直接应用（**连第三方来源的插件及其声明能力也一并放行**）；② `tools.openclaw.autoApproveChanges: true` → 变更直接应用，**但插件来源与所需能力仍需单独批**；③ 该值为 `false` 且没选 Full access → **每一条都要你批**；④ 两者都没有 → **只有 agent 的默认策略本来就给了它宿主无限命令权**才自动应用，否则逐条批（Codex/Claude/CLI backend 通常都要批）。
- **★只有"你亲手选的那一次"算数，配置里的默认值不算**：原文 `Only your own selection of Full access counts, not a configured default`；老会话仍带着 Full access 却还在问你时，正确动作是**先切到 Ask me 再切回 Full access**（重新落一次选择）；**这个选择在你改模式或换会话时失效，且从不跨会话生效**。→ 判据：**"我配了默认全开"不等于"我批准过这次"**——默认值是策略，手选是授权。
- **★批准是"一条变更"的一次性票据，不能累积成常驻权限**：`An approval covers only the change it shows` + `An agent cannot extend its own standing permission without you`；它也**不能代批**"另一个会话向自己索要同意"或"节点上的命令"的请求。→ 判据：**批准链不能自我传递**——否则 agent 只要说服一个下游会话就能滚出权限。
- **★凭据不可见与"判不出是不是凭据"都是拒绝理由**：请求里已知凭据会被隐藏；**当系统判断不了某个值是不是凭据时，直接拒绝这次变更**——命令参数要提交**完整 `args` 列表**（不是单项），SecretRef 要提交**完整引用**，否则只能你自己用 config CLI 改。
- **★渠道里的"yes"不算批准**：必须用审批卡或回 `/approve <id> allow-once|deny`；**停止这次运行会取消它的请求**。
- **★从旧的会话级 exec 设置迁移时，旧的 full 是被删掉而不是被转换**：先用 `openclaw doctor --fix`；限制性设置会映射成 `read-only`/`guarded`，**旧的全开设置直接移除（不是降级）**，要自己重新手选 Full access；`sessions.patch`/`patchMany` 会以 `INVALID_REQUEST` 拒绝 `execSecurity`/`execAsk`，改用 `permissionMode` 或单条消息的 `/exec`。
- **★代价要写在前面**：Full access 与 `autoApproveChanges: true` 允许 agent **装插件、配服务**，**即使它的命令与文件工具被禁用也能在宿主上跑代码**。
- **提升层**：模型（"谁授权的"比"权限多大"更决定行为）／工具（`autoApproveChanges`、`/approve allow-once`、`permissionMode`）／工作流（自我改配置的四情形判定与迁移）／可复用 Skill（"自改授权五问"：谁选的、选的哪档、批的是哪一条、能否代批、凭据是否完整）。触发词：openclaw 自改配置、autoApproveChanges、Full access 手选、approval covers only the change、cannot extend its own standing permission、/approve allow-once、yes 不算批准、execSecurity 迁移。

## r1542A-2 · 批量危险动作的审批面只给"样本 + 总量"，并给工具输出设硬熔断（来源：docs.openclaw.ai `automation/taskflow`，11,838 B，2026-12-23 实拉）
- **★限量预览审批**：审批步骤的写法是 `approve --preview-from-stdin --limit 5 --prompt 'Apply changes?'`——把上一步 JSON 里**前 5 条原文**摆给用户看，同时报总数，再让人决定。→ 判据：一次要改 20 条以上时，审批面给"5 条样本 + 总数 + 影响范围"；把 200 条全铺上来只会让人滑到底点同意，等于没审。
- **★小 CLI + JSON 管道是可组合的最小单元**：每步一个只做一件事、只吐 JSON 的小命令，用 `|` 串起来（`inbox list --json | inbox categorize --json | inbox apply --json`），编排器只负责串管道和插审批门。→ 判据：能用一个"读 JSON 吐 JSON"的命令解决的步骤，不要再写一个专属子 agent；命令可单独重跑、单独测，编排器换掉也不影响。
- **★输出体积是硬熔断而不是截断**：`maxStdoutBytes` 默认 `512000`，`stdout/stderr/内嵌 JSON` 任一超过上限就 **abort** 整个 run，不是截一半继续。→ 判据：工具输出的上限语义要写清是"截断"还是"中止"；该步预期输出可能爆量的，先在命令里做筛选/聚合，不要把原始大块扔进上下文再指望压缩。
- **判重**：`preview-from-stdin` / `--limit` / `maxStdoutBytes` 全库 0 命中；与 wb-max-token-saver 的"输出精简"分工不同：那条管**写的时候少写**，本条管**执行时超限直接失败**。
- **提升层**：工作流（审批面设计）／工具（输出熔断语义）／可复用 Skill（批量改动前先给样本与总量）。

## r1544C-1 · 只读 lint 才算门禁：不带 `--lint` 的 `doctor --json` 用退出码 0 撒谎（来源：docs.openclaw.ai `cli/doctor/lint`，5,909 B，2026-12-23 实拉）
- **★退出码三态只属于 `--lint`**：`0` = 没有达到所选严重度的问题、`1` = 至少一条、`2` = 检查根本跑不起来（例如配置读不出）。**`doctor --json` 不带 `--lint` 时只要产出报告就 exit 0**，必须自己读 JSON 里的 `ok` 与 `findings`——把它塞进 CI 当门禁会静默放行。
- **★`--severity-min` 同时决定"显示什么"和"什么算失败"**：`info`/`warning`/`error` 三档，调高只是少报，不会把已有问题变没；门禁要"零容忍"就用 `--severity-min info`。
- **★产物可核对**：JSON 带 `schemaVersion`、`ok`、`checksRun`、`checksSkipped`、`findings[]`（每条含 `checkId`、`severity`、`message`、`path`、`fixHint`）；**`checksSkipped` 非 0 就说明这次绿灯不完整**。
- **★`exec` 类密钥命令默认不跑**：要加 `--allow-exec`；也就是说默认配置下的"全绿"并不包含那些需要执行命令才能判断的检查项。
- **★lint 是只读的**：改配置与状态的事一律留给 `--fix`，所以可以在部署前置与 CI 里安全地反复跑。
- **判重**：`--lint`、`--severity-min`、`checksSkipped` 全库 0 命中；与 r1543C-2／r1544B-2 分工：那两条讲**修复动作的边界**，本条讲**判定信号本身可不可信**。**提升层**：工具（lint 三态退出码）／工作流（CI 门禁接法）／可复用 Skill（"退出码 0 不等于通过"的判定模板）。

## r1546B-2 · 守护子进程只看三件事：退出码 78 修一次重试一次、就绪靠握手、关闭码 1012 分不出重启还是停机（来源：docs.openclaw.ai `gateway/embedding`，5,998 字符，2026-12-23 r1546B 实拉；逐串命中 `The Gateway exits with code 78 (EX_CONFIG) when its config stops it from starting. Check the exit code, not the text on stderr` / `Retry Gateway startup once after doctor exits successfully` / `If the child exits 78 again, stop the repair loop and surface the config failure to the user` / `A running Gateway skips an invalid config edit and keeps the last accepted config` / `Wait for the connect.challenge event` / `Treat hello-ok as application readiness for authenticated RPC` / `UNAVAILABLE ... details.reason: "startup-sidecars" and retryAfterMs, then closes with code 1013` / `Missing or null means that it will stay down` / `The WebSocket then closes with code 1012 and reason service restart in both cases` / `Do not read or change files or databases under ~/.openclaw`）

- **★坏配置是"退出码 78"，不是一段 stderr 文本**：判断依据是 `EX_CONFIG` 退出码。修复循环**最多一圈**：同一配置与状态环境下跑一次 `doctor --fix` → 成功就**只重试一次**启动 → 再是 78 就**停手，把配置错误交给人**。别把"再修一次再试一次"写成无限循环。
- **★运行中的网关会跳过非法改动**：它保留上一份被接受的配置继续跑，所以你改坏了文件不会立刻崩，但也**不会生效**——修好文件它才应用。
- **★就绪的判据是握手，不是日志串**：开 WebSocket → 等 `connect.challenge`（证明监听已接受连接）→ 发 `connect`（带 challenge 绑定的设备签名）→ **`hello-ok` 才算可做已认证 RPC**。启动期 `connect` 回可重试的 `UNAVAILABLE`（`details.reason: "startup-sidecars"` + `retryAfterMs`），随后以 `1013` 关闭——按 `retryAfterMs` 等再连，别盲重试。
- **★重启与停机只能靠 `shutdown` 事件区分**：关闭前会发 `shutdown`（含 `reason` 与可选 `restartExpectedMs`）。**有数字=要重启；缺失或 null=就此停下**。两种情况的关闭码都是 `1012 / service restart`——**只看关闭码会把"停机"误判成"重启"**。没收到事件就断 = 按普通掉线重连；等子进程真正退出再起下一个。
- **★状态不读文件读 RPC**：`~/.openclaw` 下的文件与库布局是私有的，会变；会话、用量、凭据状态、配置都走 RPC（`config.get` 返回的是脱敏值，**原样回传，不要自己补全**）。
- **★安装不要拍平**：只拷 `dist`、打成单文件、只 vendor 某个扩展都会让插件加载不了——插件需要完整包与依赖。
- **提升层**：工具（退出码/握手事件）／工作流（一次修复一次重试的上限）／可复用 Skill（"健康信号三件套：退出码、就绪握手、关闭事件"）。

## r1547A-1 · 事件型规则的载体是"常驻意图"，不是定时任务（来源：docs.openclaw.ai `concepts/standing-intents`，4,164 字符，2026-12-23 r1547A 实拉；逐串命中 `A standing intent is an instruction tied to an event` / `Aspiration` / `Markdown with a review date` / `fires when every word of at least one entry appears in the message as a whole word` / `Matching uses keywords only, not a model` / `cooldownSeconds` / `maxFires` / `expiresAt` / `does not support standing intents and does not use up any fires` / `OpenClaw never cancels one because of something you said in conversation`）

- **★先分三档意图，别都塞进定时任务**：要"某个钟点做"→ 定时任务；要"某件事被提到时做"→ 常驻意图（事件条件）；只想"这季度改进一下"→ 写成带**复查日期**的 markdown 备忘。三档混用会得到一堆永远不触发的定时任务。
- **★匹配是整词关键词，不是语义理解**：一个意图有多组触发词，**任一组的每个词都作为整词出现**才触发（大小写不敏感；中日韩文可任意位置命中）；还要同时满足渠道、发送者、过期、冷却与剩余次数。所以触发词要写"必然出现的名词"，别写"大概在说发布的时候"。
- **★三个默认值决定它会不会变成噪音**：冷却 **24 小时**、最多触发 **3 次**、**90 天**过期；不显式调就是照这个跑。
- **★触发后给的是"隐藏提示"不是自动动作**：命中后模型在回复时看到一行 `Standing intent (created …): <原话>`，由模型决定怎么处理——不是脚本执行。
- **★生命周期六态**：`pending`（存了未武装）/`armed`/`fired`（等冷却）/`done`（次数用尽）/`cancelled`/`expired`。运行时不支持该机制时日志会写 `intent matching skipped`，**且不消耗次数**——别把它当"已触发"。
- **★只有显式取消才取消**：对话里说"算了"不会自动撤，必须走取消动作（能创建的是渠道 owner，网关/控制台管理员与本地 CLI 只能查看与取消）。
- **提升层**：工作流（三档意图分流）／可复用 Skill（"事件条件 vs 时钟触发"选型表）。

## r1550B-1 · 白名单的"空"有两种相反含义、deny 永远赢、判决不能跨 await 复用（来源：docs.openclaw.ai `plugins/sdk-entrypoints/tool-policy-and-sandbox`，4,145 B，2026-12-23 r1550B 一手实拉；逐串命中 `Deny entries win, an empty allow list is unrestricted` / `an undefined allowlist keeps all tools; an explicit empty list disables them` / `By default, allowing write also allows apply_patch` / `Create a matcher for each operation. Do not reuse a decision after an await` / `Independent restrictions must each permit a tool` / `To test whether a list covers a tool, negate a matcher built with { deny: entries }`）
- **★同一个 `[]`，两处相反**：匹配器里**空 allow 列表 = 不限制**；运行时工具白名单里**显式空列表 = 全部禁用**、不传才是全放。→ 判据：写门禁时把"空/未配置"当第三态显式处理，别靠默认值猜；配错方向就是"该拦的全放"或"该放的全拦"。
- **★deny 优先，多条限制取交**：deny 命中即拦，与 allow 是否命中无关；多个独立限制**每个都要放行**才放行（AND），不是任一放行。
- **★写权限会捎带补丁权限**：允许 `write` 默认连 `apply_patch` 一起允许——想只给"改文件"不给"打补丁"，必须显式关掉这个连带。
- **★判决不能跨 await 复用**：每个操作重建 matcher；`await` 前后沿用同一个判决，等于拿旧快照给新输入放行（TOCTOU）。→ 判据：把"取策略"放在操作前紧邻处，别在会话开头算一次用到尾。
- **提升层**：工具（权限判定实现）／工作流（门禁自检）。触发词：empty allow list、deny wins、apply_patch 连带、跨 await 判决。

## r1550B-2 · 沙箱路径映射的四条判定：最深前缀赢、"空表=什么都不放"、未命中即拒、读后校验（来源：同上 `tool-policy-and-sandbox`，`Sandbox filesystem mappings` 段；逐串命中 `The deepest matching root wins. Equal roots use the supplied order` / `An empty list admits no paths, and an unmatched path is refused` / `Bridges that omit the property still use the host root` / `The container root sets the path syntax` / `must reject an expectedPolicyPath that no longer names the file they opened` / `The bridge must still enforce physical boundaries, mount visibility, and read-only policy`）
- **★多重映射按前缀长度取最长**，等长时按给定顺序——不是"后写的覆盖前面的"，也不是"先匹配先得"。
- **★空映射表 = 一条都不放**，未命中的路径**直接拒**；只有**完全没提供**这个属性才回落到宿主根。→ 判据：想收紧就传空数组，别指望"不配就是安全"。
- **★容器根决定路径语法**：POSIX 根下反斜杠是普通字符，Windows 盘符/UNC 根才按 Windows 规则解析——同一串路径在两种根下解析结果不同。
- **★"读到了再核对一遍"**：解析出策略路径后，读文件/取属性时必须拒掉"`expectedPolicyPath` 已不指向刚打开的文件"的情况（符号链接替换/挂载变动），也就是打开后按句柄复核，不按字符串信任；映射层之上仍要各自校验物理边界、挂载可见性与只读。
- **提升层**：工具（沙箱实现）／工作流（路径策略自检）。触发词：路径映射最长前缀、空表拒全、容器根语法、expectedPolicyPath。

## r1551C-3 · 工具被拦先分三层定位：沙箱（在哪跑）/ 工具策略（有没有这个工具）/ 提权（能不能出沙箱）；按名字授权管不住语义（来源：docs.openclaw.ai `gateway/sandbox-vs-tool-policy-vs-elevated`，6,867 B，2026-12-23 r1551C 一手实拉；逐串命中 `Three settings decide what a tool may do` / `Sandbox | Where tools run` / `Tool policy | Which tools are available` / `Elevated | Whether exec may leave the sandbox` / `A tool must pass every layer that applies` / `If exec is allowed, denying write or edit does not make shell commands read-only` / `An operator role with sandbox: "required" overrides the mode. Elevated mode cannot leave that sandbox, and commands fail if it cannot start` / `Do not bind /var/run/docker.sock. It gives the sandbox control of the host` / `openclaw sandbox explain --session`）
- **★三层正交、逐层都要过**：①**在哪跑**（沙箱 mode / 工作区访问 none/ro/rw）；②**有没有这个工具**（profile → provider profile → allow/deny → provider allow/deny → 沙箱内 allow/deny）；③**能不能出沙箱**（elevated）。报错先归层，别一层不成就换另一层乱调。
- **★"允许 exec 但禁 write/edit"不等于只读**：策略按工具名匹配，shell 里的写操作不受 write/edit 限制 → **要真只读，得禁 exec 或加命令级白名单**；这是策略面最常见的假安全。
- **★角色级 `sandbox: "required"` 压过 mode，且提权也出不去；沙箱起不来就命令失败，不降级到宿主**——失败即失败，这是对的默认。
- **★不要把 `docker.sock` 挂进沙箱**：等于把宿主控制权交进去；只读源码/密钥目录用 `:ro` 绑定。
- **★定位靠"解释"命令，不靠猜**：先跑 `sandbox explain --session/--agent` 看每层生效键，再改配置；日志里按 `tool-policy` 一类标签找是哪条规则摘掉了工具。
- **提升层**：工具（三层配置键与解释命令）／工作流（报错归层再改）／可复用 Skill（一问"是没这个工具、还是跑在别处、还是不许出沙箱"）。

## r1552B-1 · 把"业务政策"编译成运行时守卫代码：生成期一次、运行期复用，政策必须自包含（来源：docs.langflow.org `policies`，35,456 B HTML，2026-12-23 r1552B 一手实拉；逐串命中 `automatically generate guard code that validates tool execution against defined business policies` / `caches generated guard code for better performance` / `Generate activity, which runs ToolGuard's buildtime flow` / `Guard activity, which reuses previously generated guard code for faster runs` / `One or more clear, self-contained business policy strings` / `Generated guard code is written under {system temp directory}/tmp_toolguard/{user}/{flow}/{component}/{project}/` / `The generated code is also stored in the Policies node`）

- **★政策不要留在提示词里，要编译成代码**：自然语言政策 →（生成期）产出**校验代码** →（运行期）在**每次工具执行前**跑这段守卫，不合规直接拦。→ 判据：写进系统提示的"不许做 X"只是叮嘱，**模型可以不理**；编译成 guard 才是必然执行（与 hooks 类机制同一条纪律）。
- **★两段式：Generate 贵、Guard 便宜，运行路径只走 Guard**。生成期由模型读政策产出守卫；运行期**复用已生成代码**，不再调模型——所以运行时判断是确定的、可复现的，也不吃 token。
- **★政策必须"清晰、自包含"**：一条政策里别夹条件分支与隐式上下文（它要变成代码，含糊就编不出可执行判断）。→ 判据：写政策像写验收条件，不像写背景说明。
- **★生成物落在命名空间里，且存进节点**：默认 `{临时目录}/tmp_toolguard/{user}/{flow}/{component}/{project}/`，用命名空间防不同用户/流程/同名组件互相串代码；**代码同时存进 Policies 节点**，所以切到 Guard 模式后**不依赖本地临时目录**；节点里代码不全就重跑 Generate。
- **提升层**：可复用 Skill（政策→守卫的编译式治理）／工具（Generate/Guard、TOOLGUARD_WORK_DIR）／工作流（工具执行前校验）。触发词：ToolGuard、guard code、Generate/Guard、政策自包含、tmp_toolguard、policies。

## r1552C-3 · 闸门返回值语义三条坑：`false` 不是否决、首个定义值优先、终端结果不再下传（来源：docs.openclaw.ai `plugins/sdk-overview/events-and-hooks`，5,213 B，2026-12-23 r1552C 一手实拉；逐串命中 `These results are final: lower-priority handlers do not run` / `Returning false counts as no decision, not as an override` / `The first defined value for each field wins in descending priority order, with registration order breaking ties` / `before_tool_call` / `{ block: true }` / `message_sending` / `{ cancel: true }`）

- **★"显式否决"只有一个写法**：拦截要返回**带类型的结果对象**（如工具调用返 `{ block: true }`、消息发送返 `{ cancel: true }`）；**返回 `false` 只是"我没意见"，不是否决**。→ 判据：写了 gate 却照常执行，先看是不是 `return false` 想当然当成了拒绝。
- **★多规则叠加＝按优先级取第一个"有定义"的值，注册顺序只是 tie-break**：同一字段多个 handler 各给一个值，取**优先级最高且真的定义了值**的那个；不要指望"后注册的覆盖先注册的"。→ 判据：规则冲突时行为看着随机，多半是把 tie-break 当成了覆盖语义。
- **★终端结果会熔断后续 handler**：一旦某个 handler 给出 final 结果，**低优先级 handler 根本不会跑**。→ 判据：审计/日志类规则别挂在会被熔断的链尾；也意味着"我加了日志规则却没日志"可能是前面已被拦断。
- **提升层**：可复用 Skill（闸门返回契约）／工具（hook 结果类型）／工作流（多闸门叠加顺序）。触发词：block: true、cancel: true、no decision、first defined wins、results are final。

## r1553A-2 · 守卫策略要配"基线对照 + 可观测性检查 + 命中依据探针"，否则规则在不在都测不出来（来源：docs.openclaw.ai `cli/policy/authoring`（252,804 B / 816 词）与 `cli/policy/findings`（251,209 B / 1,289 词），2026-12-23 r1553A 一手实拉；逐串命中 `Every section is optional, and a check runs only when its rule is present` / `Unknown sections and keys fail as policy/policy-jsonc-invalid` / `has a weaker value than the baseline policy file` / `A checked policy file is missing a rule required by the baseline policy file` / `A container posture rule is enabled for a backend that cannot observe it` / `An authored route resolves to a different agent` / `matches at an unexpected binding specificity` / `Current policy evidence no longer matches the accepted attestation`）

- **★"有规则"和"比基线强"是两件事**：conformance 一族分三种失败——`missing`（基线要求而本文件没有）、`weaker`（有但值比基线松）、`invalid`（比较语法本身写错）。→ 判据：审计策略只查"这条在不在"会放过"在但更松"（把 `allow:false` 改成 `allow:true` 仍是同一条），必须对着基线比值。
- **★规则开了但看不见 = 假守卫，要报错不能算过**：`sandbox-container-posture-unobservable` 的定义是"A container posture rule is enabled for a backend that cannot observe it"——后端根本不采集这个姿态，规则等于挂空。→ 判据：加一条守卫先问"谁能观测它"，观测不到的条目不报通过、报不可观测。
- **★策略文件要自带探针，且校验"命中依据"而不只是结果**：`routing.probes` 用声明式 `route → expect{agentId, matchedBy}` 断言；两类失败分开——`routing-agent-mismatch`（到了别的 agent）与 `routing-match-kind-mismatch`（`matchedBy`/绑定的 specificity 不是预期）。→ 判据：结果对了也可能是**靠另一条规则蒙对**的，命中依据不对就要报错。
- **★未知节/未知键直接判无效，不静默忽略**：`Unknown sections and keys fail as policy/policy-jsonc-invalid`；且节是可选的、只有规则存在才跑检查。→ 判据：拼错键名不会被宽容，而是整个策略红掉——这是好事，静默忽略才会让"我写了但没生效"。
- **★策略内容与证据都要对 hash**：`policy-hash-mismatch`（与 `expectedHash` 不符）与 `attestation-hash-mismatch`（当前证据与已接受的证明不符）分开报。→ 判据：见过一次通过的证据后，策略一改旧证据即作废，不能拿旧证明复核新策略。
- **判重**：`## r1552C-3` 讲闸门返回值语义（运行时怎么否决），`## r1552A-2` 讲写文件的 hash 栅栏；本条讲**策略审计的三层取证：基线比值、可观测性、命中依据**，重叠约 30%。
- **提升层**：可复用 Skill（策略审计清单）／工作流（守卫上线前取证）／工具（policy 检查 id 族）。触发词：baseline conformance、weaker than baseline、posture unobservable、routing probe、matchedBy、policy-jsonc-invalid、attestation hash。

## r1558B-3 · "总是允许"的作用域是账号级：它按最宽松的那次会话放行，跨所有合格会话与属主自动化（来源：docs.openclaw.ai `releases/2026.12.15`（正文 229,604 B / sha256 dac1c2eb2266dcf0，2026-12-23 r1558B 一手实拉）；逐串命中 `plugin approvers can choose "Always allow" for an auto-enabled, host-only ACP runtime without administrator rights` / `It skips native action prompts, the native sandbox and optional native tool limits, including workspace restrictions, across the agent's eligible chats and owner automations` / `Restart the Gateway to activate the grant if configuration reload is off` / `OpenClaw-hosted tools still enforce their own rules`）
- **★"总是允许"不是"这一次允许"**：一次点击把该 agent **所有合格会话 + 属主自动化**一起放行，并跳过原生动作提示、原生沙箱与可选工具限额（含工作区限制）。→ 判据：给授权按钮做"作用域三问"——覆盖多大、绕过哪几道闸、什么时候开始生效。
- **★门槛由最宽松的那次会话决定**：只有 live owner chat ＋ Full access ＋ 无沙箱/无限制策略时才出现该选项——**最松的上下文能替全部上下文签字**，这正是爆炸半径的来源。
- **★配置热载关闭时要重启才生效**：点完没变化不等于没生效；反向也别反复点，避免叠加多次授权。
- **★"部分仍受管"不是"整体受管"**：宿主托管工具仍走自己的规则，但被豁免的那一层已经不再检查。
- **判重**：§r1552C-3 讲闸门返回值语义、§r1552A-2 讲写文件 hash 栅栏；本条讲**审批粒度的作用域与生效时机**，`Always allow` 全库 0 命中，重叠约 20%。
- → **提升层**：安全（授权爆炸半径）／工具（审批闸的粒度设计：按会话 vs 按账号）。触发词：always allow、grant scope、account-wide approval、restart to activate。

## r1558C-2 · 出站型工具要给两道闸：唯一出口只放行"在范围内"的目标，且每条请求自带可识别标记（来源：GitHub Trending `openhackai/OpenHack` README（原生 24,213 B / sha256 1923260de2ef0907，2026-12-23 r1558C 一手实拉）；逐串命中 `inside a Docker sandbox whose only exit is a proxy that allows the hosts in scope` / `Every request a pentest sends carries the header X-OpenHack-Engagement: ` / `so the owner of a target can recognise the test's traffic and block it`）
- **★出口收敛成唯一代理**：沙箱里跑的动作只能从这一个出口出去，代理按"范围内的主机"白名单放行——范围是**授权清单**，不是"能连上就连"。
- **★每条请求带可识别标记**：`X-OpenHack-Engagement: <id>`，让**被测方自己就能认出并拦截**这波流量。→ 判据：主动扫描/压测/爬取的流量必须**对目标方可识别**，否则对方无法区分攻击与测试。
- **★标记要能被反向核对**：ID 用仪表盘里那次任务的真 ID，出事时双方对得上同一次作业；自造随机串等于没标记。
- **★范围外一律拒绝，且拒绝发生在代理层**：不靠调用方自觉；提示词约束挡不住脚本，出口白名单才挡得住。
- **判重**：库内 `default-deny 网络出口`（wb-execute-discipline）讲"默认零出网"的一般原则；本条给**主动扫描场景的两件套（范围内白名单 + 可识别标记）**，`X-OpenHack-Engagement`、`egress allowlist for scans` 全库 0，重叠约 30%。
- → **提升层**：安全（扫描流量的可归因与可拦截）／工具（出口代理 + 标记注入）。触发词：egress allowlist、in-scope hosts、identifiable traffic header、engagement id。

## r1587B-2 · 自动命令审查不能只凭关键词拒——git check-ignore docs/security-policy.md 会被误杀（来源：openclaw releases 2026.12.11 §Security and Privacy；逐串命中 `Stops automatic command review from rejecting ordinary commands such as git check-ignore docs/security-policy.md on keywords alone`）

- **关键词命中就拒，会拦下只读无害的命令**：原文例子 `git check-ignore docs/security-policy.md`——只是查一个路径是否被忽略，却因为带着 security-policy 字样被自动审查拒掉。
- **规则**：自动审查看"程序 + 子命令 + 目标"的结构语义；关键词只作**提级信号**（转人工审批/加提示），不直接作拒的判据。
- **判据**：建"含敏感词但语义无害"的正例集（如 check-ignore 一个带 security-policy 的路径）零误拒；结构上真危险的（写、删、外发）照拒。
- **提升层**：工具（规则闸）／可复用 Skill（正例集）。触发词：关键词误杀、git check-ignore、security-policy、自动命令审查、on keywords alone。

## r1595B-2 · 含空格的裸白名单条目匹配的是可执行名不是参数；限参数用 argPattern，新条目用过前显示 never（来源：openclaw releases 2026.12.12 §Security and Privacy（PR #216490）；逐串命中 `a bare allowlist entry containing spaces matches an executable name, not command arguments / Use argPattern to restrict arguments / New entries now show never until used`）

- **事实**（#216490）：安全告警提示：**含空格的裸白名单条目匹配的是可执行文件名，而不是命令参数**；要限制参数得用 `argPattern`；新条目在真正用到之前显示 `never`。
- **★判据：白名单一个字段只说一件事**——① 写 `git push` 当一条白名单 ≠ 只允许 `git push`，它按可执行名匹配；② 参数约束走专门字段（argPattern）；③ 新规则没用过就标 `never`——别把没验证过的规则当已覆盖。
- **提升层**：工具（allowlist 语法）/ 规则门（参数约束）。触发词：bare allowlist entry containing spaces、matches an executable name、argPattern、never until used。

## r1596B-4 · 保存脚本/条件时静态标出被排除工具的直接调用；只改白名单也要重查已存条件，被拒则保留旧设置（来源：openclaw releases 2026.12.18 §Automations and Scheduling（PR #228738）；逐串命中 `Flags direct calls to excluded built-in tools that OpenClaw can identify when you save a scheduled script or condition / Changing only the allowed tools also rechecks the saved condition / A rejected edit leaves the previous settings intact`）

- **事实**（#228738）：保存定时脚本或条件时，会**静态标出可识别的被排除内置工具的直接调用**并要求改调用或把它加进 `payload.toolsAllow`（工具组与别名也算）；**只改允许工具列表**时同样重查已保存的条件（非声明式任务）。拒绝的编辑**保留旧设置**。技术细节：仅查有限列表，跳过分支/循环/try-catch 内与 `typeof` 保护的调用；已有任务不被改写。
- **★判据：白名单收紧要连带复检存量**——① 保存时做一次静态检查，直接把违规调用名报出来让人改；② 改白名单≠只影响新脚本，已存条件也要按新名单重跑校验；③ 校验失败回滚到旧设置，别留半改状态；④ 记得静态分析的边界（有限列表/不追分支）。
- **提升层**：工具（保存期校验）/ 工作流（规则变更复检）。触发词：direct calls to excluded built-in tools、save a scheduled script or condition、toolsAllow、Rejected edit leaves the previous settings intact。

## r1596C-3 · 拒绝消息要点名「是哪个别名拦的」并给修法（如 cron 拦了 automations）（来源：openclaw releases 2026.12.18 §Security and Privacy（PR #216090）；逐串命中 `Names the alias that blocked a tool in denial messages and suggested fixes, such as `cron` when it blocks `automations``）

- **事实**（#216090）：工具被拒时，拒绝消息会**点名实际拦截的别名**并给建议修法——例如是 `cron` 别名挡住了 `automations`。
- **★判据：报错要指到「真凶」**——① 用户调的是 A，挡路的可能是别名/分组 B，只报 A 会让人去错地方找；② 带上落点修法（改哪个别名/白名单）；③ 规则名与工具名不同名时尤其要做映射。
- **提升层**：输出校验（拒绝信息可诊断）/ 工具（别名归因）。触发词：Names the alias that blocked a tool、denial messages and suggested fixes、`cron` when it blocks `automations`。

## r1597A-1 · 批/拒命令时可附给 agent 的批注：只作指引不改命令，别写机密（来源：openclaw releases 2026.12.18 §Web UI（PR #225450）；逐串命中 `Lets you add a note for the agent when approving or denying a command on supported live chat cards. The note guides the agent without changing the command, and anyone with access to the chat can read it.`）

- **事实**（#225450）：在实时聊天卡片上**批准或拒绝命令时，可以附一条给 agent 的批注**——批注**只用于指引** agent，**不会改动被批准/拒绝的命令本身**；且**凡能访问该聊天的人都能读到这条批注**。
- **★判据：批注是"指路"不是"改命令"**——① 批准时用批注说「只许做 X、别碰 Y」；拒绝时用批注说「改用 Z 方案」；② 想改命令内容必须撤回重发，别指望批注改它；③ 批注按公开可见写，**放不得密钥、隐私、内部路径**。
- **提升层**：工作流（人机审批回路）/ 工具（审批卡片批注）。触发词：add a note for the agent when approving or denying a command、guides the agent without changing the command、anyone with access to the chat can read it。

## r1597B-4 · 账号级显式群工具规则优先于冲突的顶层群规则；升级前先审覆盖（来源：openclaw releases 2026.12.17 §Messaging（PR #227732）；逐串命中 `Gives each Feishu account’s explicit group tool rules priority over conflicting top-level group rules. Review overrides before upgrading because they can expand or reduce the tools available to each bot.`）

- **事实**（#227732）：飞书**每个账号显式写的群工具规则，优先于冲突的顶层群规则**；升级前要审这些覆盖，因为它们**可能放宽也可能收紧**该 bot 可用的工具。
- **★判据：规则冲突按"更具体者赢"**——① 同一作用域既有顶层规则又有账号/群级显式规则：**以更具体的显式规则为准**；② 加覆盖前先看差异：它是在**扩权还是收权**，扩权要额外确认；③ 规则改动后复检一遍「实际生效清单」，别只看顶层。
- **提升层**：工作流（规则优先级）/ 可复用 Skill（白名单治理）。触发词：explicit group tool rules priority over conflicting top-level group rules、Review overrides before upgrading、expand or reduce the tools。

## r1597C-3 · 已保存的命令批准绑定目录：换了工作目录要重新批，不能沿用旧批准（来源：openclaw releases 2026.12.16 §Security and Privacy（PR #223960）；逐串命中 `Stops saved command approvals from carrying over after a directory change. You may need to approve the command again, and it may be blocked if prompts are unavailable.`）

- **事实**（#223960）：**保存下来的命令批准不再在目录变更后沿用**；换目录后可能要重新批准，若无法弹审批则直接阻止。
- **★判据：批准的作用域含"在哪个目录"**——① 同一命令在 A 目录批过，**切到 B 目录必须重新确认**（相对路径含义变了）；② 不能弹审批的环境（无交互）**宁可不跑**，不靠旧批准放行；③ 记授权时连工作目录一起记，换目录即失效。
- **提升层**：安全边界（授权作用域）/ 工作流（命令审批）。触发词：saved command approvals from carrying over after a directory change、approve the command again、blocked if prompts are unavailable。

## r1598B-1 · 白名单自动批准遇歧义空白或换行（可能藏额外命令）就不自动批，交策略要求审批或阻止（来源：openclaw releases 2026.12.17 §Security and Privacy（PR #215547）；逐串命中 `Stops automatic approval under a command allowlist when ambiguous spacing or line breaks could hide additional commands`）

- **事实**（#215547）：白名单下的**自动批准**在遇到**歧义空白或换行**（可能掩盖或夹带额外命令）时停止自动放行；由策略决定改为**要求人工审批**或**直接阻止**。共享命令检查同时适用于 headless 节点（原生 macOS app 用独立解析器），无需改设置。
- **★判据：自动批准的输入必须先能无歧义解析**——① 命令串里出现拿不准的空白、换行、续行，说明「看到的一条」可能不是「实际执行的那条」；此时自动批准的前提已失效，宁可退回人工审批或阻止；② 白名单匹配的是解析后的命令结构，解析有歧义时**不能先按字符串匹配放行**；③ 别只在主入口补：headless 节点走同一检查，原生 app 用独立解析器（任一入口宽松都是旁路）。
- **★自查**：白名单自动批准前，把命令按最严格解析器拆成 argv 再比对；解析不确定就 fail-closed（转人工或拒绝），与「无法完整检查的命令直接拒绝」（§r1595B-1）同向。
- **提升层**：安全边界（自动批准前置条件）/ 工具（命令解析）。触发词：ambiguous spacing、line breaks、hide additional commands、command allowlist、automatic approval。

## r1600A-3 · 自动元数据筛选在模型定不出条件时会不筛全量跑：强制成立的过滤只能用 Manual（来源：Dify docs 2026-12-25 实拉 https://docs.dify.ai/en/cloud/use-dify/nodes/knowledge-retrieval-v2.md；逐串命中 `Searches run unfiltered when the LLM can't determine one, so use **Manual** wherever the filter must hold` / `give shared fields the same name and type in each. Filters can only use fields that exist in all of them`）

- **事实**（Dify Knowledge Retrieval node 文档，2026-12-25 实拉）：Metadata Filtering 可选 **Automatic**，让模型从每个问题自己推断筛选条件；文档明言 **当 LLM 定不出条件时，搜索以 unfiltered 全量执行，所以凡过滤必须成立处要用 Manual**。多知识库同时检索时，共享字段必须在每个库中同名同类型，筛选只能用所有库都有的字段。
- **★判据：模型驱动的过滤是猜测，不是门禁**——① 任何按地区/租户/密级/时间做「必须隔离」的条件，一律写成**确定性的 Manual 条件**，不交给 LLM 推断；② 自动筛选只能用于「猜错也无害、只是召回差一点」的软偏好；③ 跨库组合前先对齐元数据契约（同名同型且各库都有），否则条件写不进去或行为不一致；④ 设计时把「模型没给条件」当失败方向检查：本处是 fail-open（放开成不筛），所以不能当默认安全。
- **★反面**：用 Automatic 过滤 EU 条款，问题里没写地区 → 模型不定条件 → 退回全量检索，把 US 文档也带进答案还标注成 EU。
- **提升层**：安全边界（fail-closed 过滤门禁）／工具（元数据筛选）。触发词：Metadata Filtering、Automatic、unfiltered、Manual、must hold。

## r1600B-3 · 保存访问控制会顺带重新启用已暂停的 IP 限制；没勾选的访问入口不受该策略保护（来源：Dify docs 2026-12-25 r1600-B 实拉 https://docs.dify.ai/en/cloud/use-dify/publish/ip-access-control.md；逐串命中 `Saving also re-enables paused Access Control` / `Unselected access points remain unrestricted by this policy`）

- **事实**（Dify IP Access Control 文档，r1600-B 实拉）：在应用 **Access Control** 中点 Edit 改 IP Policy 或 Apply to 后点 Save，**「Saving also re-enables paused Access Control」——保存同时会把已暂停的访问控制重新启用**。Apply to 下要逐个打开受保护的 access point，**未选中的访问入口不受该策略限制**。
- **★判据：编辑保存可能带回你刚暂停的闸门；保护是逐入口 opt-in**——① 「暂停」不是稳定状态：任何后续 Save 都会把它重新武装，调试中改配置前先确认暂停意图，保存后按启用态复测连通性，避免把自己或用户锁在门外；② 配了 IP 策略 ≠ 全入口受保护，**要逐个 access point 显式勾选**，没勾的入口仍公开；③ 验收要在未受保护入口与受保护入口各打一次，不能只看策略页存在。
- **★反面**：为排障暂停 IP 限制，几小时后顺手改了下策略点 Save → 限制复活把合作方挡在外；只给 Web App 勾了策略，Webhook/嵌入入口仍裸奔。
- **提升层**：安全边界（逐入口覆盖）／工具（状态保存副作用）。触发词：Saving also re-enables、paused Access Control、Apply to、access points、unrestricted。
