---
name: rule-gate-authoring
display_name: 规则与门禁编写
version: 1.23.34
modules: EI,VI
agent_created: true
module: EI
description: 把规范要求写成固定格式、稳定 ID 的可执行规则并配脚本门禁与只减不增违规基线。适用：新增/修改 SKILL.md 硬规则、把文字纪律落成自动检查或修「写了没人查」。不适用：只改一次业务文案或普通需求规约（转 wb-spec-driven）。
---

# 规则与门禁编写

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

## r1350A-5 · 模块清单与实现要双向对账，且启动不扫目录：漏列与空列都算失败（全文见 references/knowledge-base.md）
## r1350B-5 · 改写器与门禁的输出契约：交整份不交补丁，叠层时每层都得自己给全（全文见 references/knowledge-base.md）
## r1352B-1 · 新信号要过四层登记闸：发了但没登记的地方会静默丢弃，不报错（全文见 references/knowledge-base.md）
## r1387C-1 · 策略对比是"单调收紧"的偏序：五类字段各自只能变严，按（全文见 references/knowledge-base.md）
## r1387C-2 · 多 agent 车队里 owner 必须显式传入，永不默认取第一个（全文见 references/knowledge-base.md）
## r1387C-3 · CLI 的机器可读契约：解析后失败也输出 `ok:false`+`cli_（全文见 references/knowledge-base.md）
## r1390C-1 · 护栏的作用域是"事件 × 工具"两维：四个检查点至少留一个，默认查全部工具（全文见 references/knowledge-base.md）
## r1390C-2 · 三种响应里"脱敏后继续"只适用于确定性匹配类；模型判定类只能拦或送审（全文见 references/knowledge-base.md）
## r1390C-3 · 审批的失效方向是"放行"：人工审核关掉则护栏不跑（全文见 references/knowledge-base.md）
## r1390C-4 · 审批路由分权与预算口径：护栏审批只能走审批流（全文见 references/knowledge-base.md）
## r1397B-4 · 审批门先画"绕过面"：管理员直发、API key 既能发布又能审批（全文见 references/knowledge-base.md）
## r1400B-1 · 工具重复守卫是“阶梯”不是单阈值：第 3 次附注、第 20（全文见 references/knowledge-base.md）
## r1400C-3 · 批准门禁有四种、各控不同的东西：可见性、运行时批准、宿主命令、MCP（全文见 references/knowledge-base.md）
## r1418B-1 · 审批是"先答先赢 + 已受理不因断线作废"：撤权只挡"尚未提交"的决定（全文见 references/knowledge-base.md）
## r1434A-1·2·3 · 拒绝的代价不对称：审计内只挡一个工具，未审计降整轮；策略按轮快照（全文见 references/knowledge-base.md）
## r1434C-1 · 保留命名空间压过插件声明的 scope：管理前缀永远是 admin（全文见 references/knowledge-base.md）
## r1437A-2 · 变更默认"有罪"：判官只提提案不裁决，保留必须同时满足"目标测试翻转 +（全文见 references/knowledge-base.md）
## r1437B-1 · 注入面不在措辞，而在"用户把活交出去"的那一刻：同一段恶意文本（全文见 references/knowledge-base.md）
## r1437B-4 · 不确定性不能当门禁信号：semantic entropy 在注入下（全文见 references/knowledge-base.md）
## r1438B-4 · 增益声明要带"决策过程卡"，否则不知道改的是哪一面（全文见 references/knowledge-base.md）
## r1438C-4 · 验证也被自动化之后，人的控制点必须上移（全文见 references/knowledge-base.md）
## r1439B-2 · 需求会变的活，门禁要三查：新增落实 / 旧行为保留 / 已撤销的无残留（全文见 references/knowledge-base.md）
## r1440A-3 · 验一条规则要三层：合规 / 迁移 / 判官可信（全文见 references/knowledge-base.md）
## r1443B-3 · "完成"不等于"按批准程序完成"：等待越久，绕道越多（全文见 references/knowledge-base.md）
## r1469C-3 · 把指令文本编译成三类闸（全文见 references/knowledge-base.md）
## r1508A-2 · `write` 与 `apply_patch` 不是同一把锁：allow（全文见 references/knowledge-base.md）
## r1509A-1 · 审批模式管得住宿主命令，管不住被 spawn 出来的 harness（全文见 references/knowledge-base.md）
## r1509A-2 · 关掉"永久授予"只挡新授予：旧授予照跑，内联求值永远拿不到常设授予（全文见 references/knowledge-base.md）
## r1513C-1 · 规则固化成脚本的准入门槛：观察过两种结果、最近 20 次里有 4 次相符（全文见 references/knowledge-base.md）
## r1515A-2 · 自动重试的否决条件：任务自报"可能已产生改动"时禁止自动重放（周期计划保）（全文见 references/knowledge-base.md）
## r1515C-2 · 治理文件必须放在被治理者写不到的地方：策略、策略归档（全文见 references/knowledge-base.md）
## r1516A-1 · 预演的成功不等于可执行：放行判据=阻断清单为空，退出码只管"预演跑完了（全文见 references/knowledge-base.md）
## r1516A-2 · 先核"谁在判定"再信判定：检校器版本落后会把合法旧格式判成违规（全文见 references/knowledge-base.md）
## r1516C-3 · 告警数量不许把检查搞崩：结论由违规事实决定，历史告警截断但必须计数（全文见 references/knowledge-base.md）
## r1518A-2 · 只写在提示里的规则不算约束：每条"禁止"都要指到一层强制面（全文见 references/knowledge-base.md）
## r1524A-1 · 自动放行闸上线前先答五问：条件可定义、范围可收窄、先标签后授权（全文见 references/knowledge-base.md）
## r1527C-1 · 政策门禁只观测不改行为：规则可选、证据不可读报 unobservable（全文见 references/knowledge-base.md）
## r1527C-2 · 分域加严是叠加不是覆盖：全局照跑、域内只加不减，弱的重复声明直接拒收（全文见 references/knowledge-base.md）
## r1531B-1 · 证物清单是"展示契约"不是"证明收据"：声明边界、期望未达成要降级（全文见 references/knowledge-base.md）
## r1534A-2 · 质量检查项让 agent 自己从历次批评里长出来：按域打标、两段式验证（全文见 references/knowledge-base.md）
## r1536B-2 · 让 agent 改它自己：要不要批取决于"这一档权限是谁选的（全文见 references/knowledge-base.md）
## r1542A-2 · 批量危险动作的审批面只给"样本 + 总量"，并给工具输出设硬熔断（全文见 references/knowledge-base.md）
## r1544C-1 · 只读 lint 才算门禁：不带 `--lint` 的 `doctor（全文见 references/knowledge-base.md）
## r1546B-2 · 守护子进程只看三件事：退出码 78 修一次重试一次、就绪靠握手、关闭码（全文见 references/knowledge-base.md）
## r1547A-1 · 事件型规则的载体是"常驻意图"，不是定时任务（全文见 references/knowledge-base.md）
## r1550B-1 · 白名单的"空"有两种相反含义、deny 永远赢、判决不能跨 await（全文见 references/knowledge-base.md）
## r1550B-2 · 沙箱路径映射的四条判定：最深前缀赢、"空表=什么都不放"、未命中即拒（全文见 references/knowledge-base.md）
## r1551C-3 · 工具被拦先分三层定位：沙箱（在哪跑）/ 工具策略（有没有这个工具）/（全文见 references/knowledge-base.md）
## r1552B-1 · 把"业务政策"编译成运行时守卫代码：生成期一次、运行期复用，政策必须自包含（全文见 references/knowledge-base.md）
## r1552C-3 · 闸门返回值语义三条坑：`false` 不是否决、首个定义值优先（全文见 references/knowledge-base.md）
## r1553A-2 · 守卫策略要配"基线对照 + 可观测性检查 + 命中依据探针（全文见 references/knowledge-base.md）
## r1558B-3 · "总是允许"的作用域是账号级：它按最宽松的那次会话放行（全文见 references/knowledge-base.md）
## r1558C-2 · 出站型工具要给两道闸：唯一出口只放行"在范围内"的目标（全文见 references/knowledge-base.md）
