---
name: wb-debug-loop
description: 按「复现→最小化→假设→观测→修复→回归」纪律定位 bug、报错、性能回归、内存泄漏与静默失败根因。适用：崩溃/白屏/500/超时/卡顿/stack trace 排障。不适用：写码前需求规约（转 wb-spec-driven）或批量任务零省略执行（转 wb-execute-discipline）。
version: 1.471.16
agent_created: true
module: RI
modules: RI,TI
---
# wb-debug-loop（排障：按纪律走，不靠猜）
来源：mattpocock/skills 的 `diagnose` 技能（重现 → 最小化 → 假设 → 工具 → 修复 → 回归测试）+ 通用调试纪律。提纯为本地循环。
**核心判断：改不动的 bug，几乎都是"还没复现就先改了"。** 定位是证据工作，不是灵感工作。
> 正文预算管理：「数据钉定（input pinning）与局部执行（partial execution）：」（全文已零删减下沉 references/knowledge-base.md §下沉·数据钉定（input pinning）与局部执行（partial execution）：）
> 正文预算管理：「读侧先行的灰度升级律；原文已下沉 references/knowledge-base.m」（全文已零删减下沉 references/knowledge-base.md §下沉·读侧先行的灰度升级律；原文已下沉 references/knowledge-base.m）
## 守卫读不懂载荷时须「阻塞」而非「跳过」：序列化失败属 fail-closed 于工具门，跳过等于默认放行（全文见 references/knowledge-base.md §下沉·守卫读不懂载荷；触发词：守卫读不懂阻塞、序列化失败阻塞、PreToolUse 跳过改阻塞、v2.1.288）
## 为「不丢数据」而加的持久化兜底层，在多进程共享时会自己变成丢数据源；显式配置会取消平台自动保护并把唯一性责任转移给编排方（全文见 references/knowledge-base.md §下沉·多进程共享事件日志；触发词：多进程共享日志、并发追加损坏、兜底层自伤、唯一性归编排方）
## r1212A-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1458B-2 正文预算下沉）
## r1217A-2 · 两次修同一道门仍失败：先写下"共享前提"并专门证伪，看失败分布而不是失败幅度（来源：GitHub `backnotprop/pstack`·`skills/principle-attack-the-premise/SKILL.md` SHA `b5042111923c99c03c87b637ce3609a0a286533d`，2026-12-10 r1217A 实拉） · （全文已下沉 references/knowledge-base.md 同名小节，r1448A 正文预算下沉）
## 触发词与适用场景（全量）
有纪律的排障循环（诊断 bug / 报错 / 性能回归的根因）。当出现报错、崩溃、白屏、500、失败、失败原因、找不到原因、查不出、定位、排查、排障、根因、复现、回归、性能变慢、卡顿、内存泄漏、超时、内存溢出、debug、troubleshooting、root cause、stack trace、崩溃日志、模型行为、幻觉、选型、补丁、修复验证、patch、变体、这算 bug 吗、加固算修复吗、兜底不是修复、重试掩盖、静默降级、缓解不是修复、改指令算修了吗、装了不生效、静默失败、幻影字段、声明但未写入。不适用：只是"该不该写这段代码"的取舍（走 wb-ponytail）、多步实现任务的规划与交付（走 wb-spec-driven）、任务级"点名目标全量覆盖 / 失败换路攻坚"纪律（走 wb-execute-discipline）、卡住运行恢复、同标识嵌套事件开合计数、completion event replaced、stayed in Running、partial success 映射、NodeStart 优先级、僵尸运行、重放安全按操作分面、502 禁重放创建类、Retry-After 不是重放许可、custom retry 重置耗尽预算、进程级共享态清理归属、cleanup 越界清 startup 态、concurrent invocations race、跳过非本职钩子、overlapping invocations 回归测试、过期注释 thread-local、失败汇总逐项带原因、理由与标记同检查器产出、validateProps 同源、不怪 schema 接受的引用、每步 invalid 理由、误导性原因比没原因更贵、原因清单逐条可达、把读者引向没坏的东西、原因按目标形态裁剪、错误文案是契约、词面回归测试、按 ID watch 改名不触发、403 不进 404 分支、TTL seconds*1000、absolute deletion date、valid date in the future、7-day minimum、alreadyDeleted、audience human、AI 孪生动作、消费者退出生产者仍跑、关闭要传播到下层流、shield 异步关闭、后台清理任务只跑在 leader 内存定时器、durable system task、跨进程取消、幽灵取消、调度冲突三档、控制台缓冲上限、8MiB 淘汰、64KiB 截断、跨域 iframe 日志、console --json、console --clear、对话框自动接受、confirm 需显式、no-auto-dialog、dialog warning
## r1214B-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1460B-1 正文预算下沉）
## r1222B-2 · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）
## r1230B-2 · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）
## r1231A-1 · 自愈提案的三条契约：只由生产失败触发、只交审阅不自动发、越界清单要一并给（来源：n8n《Introducing self-healing workflows》2026-12-01，`https://blog.n8n.io/introducing-self-healing-workflows/`，2026-12-11 r1231A 本轮实拉；逐串命中 `Investigate and draft a fix` / `Never publishes automatically` / `Fix ready` / `Needs attention` / `Could not fix`）
（全文已下沉 references/knowledge-base.md 同名小节，r1470B-1 正文预算下沉）
## r1231B-2 · "模型变笨"先查 harness：压缩阈值换窗口崩塌与静默环境坑
（全文已下沉 references/knowledge-base.md 同名小节）
## r1232C-1 · 轨迹导出包是一份“可交付证据”，不是顺手 dump：审批门+私聊回执+只认“已结算”结果+硬上限（来源：docs.openclaw.ai《Trajectory bundles》`https://docs.openclaw.ai/tools/trajectory.md` 1,668 词，2026-12-11 r1232C 本轮实拉；逐串命中 `Trajectory bundles can contain prompts, model messages, tool schemas, tool results, runtime events, and local paths, so the chat command always runs through exec approval. Approve the export once when you intend to create the bundle; do not use allow-all` / `In group chats, OpenClaw sends the approval prompt and export result to the owner privately instead of posting trajectory details back to the shared room. The room receives only a status notice that distinguishes confirmed, pending, and suppressed private delivery` / `Absolute paths and `~` paths are rejected` / `Native tool results include `success` only for a settled outcome. A tool that is still running or has an unknown outcome omits `success`; it is not recorded as a successful completion` / `model.fallback_step`, including the source model, next model, failure reason/detail, chain position, and whether the chain advanced, succeeded, or was exhausted` / `Each session keeps a rolling 10 MiB runtime window. Global retention removes complete runs older than 14 days, then the oldest remaining runs to target a 512 MiB total` / `persisted runtime records are capped at 256 KiB each` / `workspace paths, replaced with `$WORKSPACE_DIR`` / `A process crash before a flush can lose the pending diagnostic events`）
- 正文已下沉 `references/knowledge-base.md` 同名节（腾行 2026-12-20）。
## r1254C-3 · 账本式闭环：入口锁范围、失败回上游、出口三段证据齐了才许出结论（来源：GitHub `aels/redcat`·`README.md`（SHA `5cf01299ebbe7656b3eb5da600db848df1351f4c`，2026-12-12 r1254C 经 GitHub MCP 实拉）；逐串命中 `scope locked` 写前 0 / `RECON <-> ENUMERATE <-> VALIDATE -> EXPLOIT` / `append-only case ledger` / `SHA-256 hashed artifacts` / `every confirmed finding has observation + reproduction + impact` / `no provisional verdicts may remain` / `verify --report`）
（全文已下沉 references/knowledge-base.md 同名小节）
## r1255C-2 · 性能优化只改"慢的那 5%"：按自时间排序、跨边界只一次、每 5 条调用留出防特判，加速必须高过 A/A 噪声带（来源：GitHub `EL4CTEO/fast-anything`·`README.md`（SHA `050988d645f886b129b3c8e7983697af79cd2740`，2026-12-12 r1255C 经 GitHub MCP 实拉；逐串命中 `Rewrite the 5% that's slow` / `total and self time` / `is under 2% of the run is marked "time is in callees/I/O"` / `ports the outermost loop it can, so the app crosses into Rust once instead of millions of times` / `Every 5th call is held out from the agent` / `up to 500 real calls, plus edge cases (NaN, ±infinity, -0.0, empty, non-ASCII, bigger inputs)` / `A/A noise control` / `a failed replay switches that port back to the original` / `Inconclusive exits successfully` / `--calibrate`））
- **★先按"自时间"排序再决定改哪里**：profile 同时给总时间与自时间；一个函数自身代码（含移植会覆盖的 helper）占比 <2%，就标"时间在 callees/IO"，因为数据库、网络与库调用不会被改写加速。→ 判据：**先证明时间花在你能改的代码里，再动刀**；否则优化的是"看起来慢"的函数。→ **提升层**：工具（profile 排序）/ 模型（收益判断）。触发词：自时间、total vs self、callees/IO、2% 阈值、只改热点。
- **★跨边界要一次，不要百万次**：把最外层循环整体移过去，让应用只跨一次语言/进程边界；逐次调用会被序列化与桥接开销吃掉收益。→ 判据：**先问"这次优化跨几次边界"**，再问快多少。→ **提升层**：工作流（外层循环整体迁移）/ 模型（开销结构）。
- **★真实调用 + 边界用例 + 留出调用**：最多 500 条真实调用，另加 NaN、±infinity、-0.0、空值、非 ASCII、更大输入；**每第 5 条调用不展示给改写者**，防止只对见过的样本特判。→ 判据：**留出集是防作弊，不是可选项**；没有留出，等价证明会被"背答案"绕过。→ **提升层**：工具（录制与留出）/ 可复用 Skill（边界用例清单）。
- **★只在"全部用例一致且不更慢"时启用**：任一用例不匹配就不启用；单次调用更慢就保持关闭；保留一个环境变量随时切回原件。→ 判据：**性能优化的第一优先级仍是正确**，"快但偶尔错"不算优化。→ **提升层**：工作流（启用闸门）/ 工具（开关）。
- **★加速必须高过 A/A 噪声带与预算**：同版本跑两遍测噪声（A/A 对照）；录制源过期、重放失败、稳定输出不一致、慢于噪声带且超百分比预算 → 判失败并自动回退；落在噪声带内或原件输出本身不稳 → 判 **inconclusive**（不算失败，也不算通过）。→ 判据：**不设 A/A，就会把机器抖动记成优化**；报告要区分"通过/失败/测不出"三态。→ **提升层**：工具（bench/check）/ 工作流（CI 三态门禁）。
- **★先校准测量工具自身开销**：profiler 有开销时用 `--calibrate` 量化；设备端（如 Android simpleperf）的计时不与主机计时混比。→ 判据：**测得的提升必须先减去测量本身的成本**。→ **提升层**：工具（校准）/ 模型（测量误差）。
## r1282B-3 · 取证/审计类排障按"证据强度×成本"分三档：无 OS 级沙箱不得升档，产物写目标目录之外（来源：同 `cloudflare/security-audit-skill`·`README.md` 的 `Which setup to use` 与 `Choose a workflow` 段，SHA `fb9ea87ae968`；同批 n8n/Pipedream 实拉佐证"只读单 pass 是默认档"；逐串命中 `One read-only reviewer, one pass` / `120-150 agents, 6-9 h` / `It must disable external networking, use a sanitized allowlisted environment, enforce resource limits, and allow writes only to assigned scratch paths` / `an unspecified output directory defaults to ~/security-audit-skill/ /run- ` / `writes inside the target repository only when you explicitly select a directory that version control ignores` / `advise.cjs --repo` reads a repository and prints which steps to run, the estimate, and what to ask the user）
- **★三档按"证据强度换成本"分**：① 单点评审＝一个只读 reviewer、一遍（默认档）；② 变更评审＝CI 内单 pass 只读 reviewer，输出评论/SARIF；③ 深审＝隔离子代理复现 + 覆盖账本 + 独立校验，**120–150 个 agent、6–9 小时**。→ 判据：**默认永远是只读单 pass**，升档必须先说清"要证明什么、为什么单 pass 不够"。
- **★升档有硬前提，缺一项就降档**：深审要求 OS 强制沙箱——禁外网、净化后的白名单环境、资源上限、只允许写指定 scratch 路径。原文写明缺这些"就不能跑"。→ 判据：**没有隔离环境时不是"先跑再说"，而是退回只读档并说明证据等级下降**。
- **★产物不落目标仓**：默认输出到 `~/security-audit-skill/<run>`；只有显式指定、且被版本控制忽略的目录才写进目标仓。→ 判据：**取证会写文件，写错位置就把证据污染成改动**。
- **★只能仓外回答的问题单列移交**：`NEEDS-VALIDATION.md` 把"需要 owner 才能答"的项与仓内已证 findings 分开；开工前 `advise.cjs --repo` 先打印"该跑哪几步 + 估算 + 要向用户确认什么"。
- **与既有条分工**：`r1217A-2` 管账本三段（observation/reproduction/impact）与出口闸；本条管**查多深的分档选择、升档前置条件、产物落点与移交清单**，重叠约 30%。
- **提升层**：工作流（分档与前置检查）/ 可复用 Skill（三档选择表 + 降档说明模板）。触发词：unit review、diff review、six-phase、120-150 agents、OS 沙箱前提、scratch 路径、产物仓外、`advise.cjs`。
## r1285C-1 · 认证失败要按「状态桶 + 稳定原因码」分诊：过期不等于要重新登录，配额耗尽也不是掉登录（来源：OpenClaw `auth-credential-semantics` 正文 75,855 字符，2026-12-13 r1285C 实拉；逐串命中 `Credentials rejected and takes precedence over expiry information` / `Provider-reported quota exhaustion and temporary rate-limit errors remain usage or connection results, not sign-out instructions` / `Externally managed credentials remain identified as such` / `reasonCode`；全库 `reasonCode` 0 命中）
- **★结果先分桶再读原因码**：状态桶固定为 `ok / auth / rate_limit / billing / timeout / format / unknown / no_model`，未进模型调用的检查另带稳定 `reasonCode`（`missing_credential`、`expired`、`refresh_failed`、`unresolved_ref`、`ineligible_profile`、`no_model` 等）。→ 判据：**只报"失败"无法分层修**；先看桶，再看码。
- **★OAuth access-token 过期 ≠ 登录失效**：token 到期只说明短期令牌过期，页面不得由此推断需要重新登录；只有"缺少 OAuth 凭据"才显示 Sign in again；刷新标记但结果不明时只能说 Sign-in unavailable。→ 判据：**别把"token 过期"直接翻译成"让用户重登"**，那是两种修复动作。
- **★提供商拒绝优先于过期信息**：`Credentials rejected and takes precedence over expiry information`。→ 判据：**同时出现两种信号时按更硬的那个分类**，避免用户白重登。
- **★配额耗尽与限流是"用量/连接"结果，不是登出指令**：`remain usage or connection results, not sign-out instructions`。→ 判据：**限流报错不要触发换账号**，先降速或换时段。
- **★外部托管的凭据不能因为"别的工具在管"就判健康**：`Externally managed credentials remain identified as such`。→ 判据：**托管来源要单独标出**，健康判定只认本地证据。
- **与 `r1283B-3`（来源链三档）、`wb-harness-audit` r1285A-2（壳选择）分工**：那条管记忆来源可信度、A-2 管壳怎么选；本条管**运行时凭据失败的诊断分类**，重叠 <20%，独有增量 >75%。→ **提升层**：工作流（故障分诊表）／可复用 Skill（桶+码对照）。触发词：status bucket、reasonCode、token expired vs sign-in、quota exhaustion、externally managed。
## r1286B-2 · （全文已下沉至 references/knowledge-base.md 同名小节，r1479B）
## r1301C-3 · 遥测要自证：先写 2–4 个“值班会问的问题”，再人为制造一次故障、只用遥测定位（来源：GitHub `addyosmani/agent-skills`·`skills/observability-and-instrumentation/SKILL.md`，SHA `7cfd593d226bf66bdd557a2f248e6f95780d618e`，2026-12-13 r1301C 实拉；全库 `制造故障` 0 / `仅凭遥测` 0 / `先定义问题` 0）
- **★先有问题再埋点**：动手前写下 2–4 个排障时会问的问题（首次成功率、失败原因分布、依赖是否变慢），每个信号必须对应其中一问。→ 判据：**答不出问题的信号是噪声**；先埋后想等于把日志变成垃圾场。
- **★信号按问题选**：指标回答“有没有/多频繁”，trace 回答“时间花在哪一跳”，日志回答“这一例为什么”。→ 判据：**用日志回答聚合问题=每次都要重算**。
- **★相关 ID 在边界生成，入口点要单独打**：同一日志汇被定时器、重放接口、手工 CLI 共写时，相关 ID 只标识“某一次运行”，不标识“从哪进来”；在 run 起点同时写 `entryPoint` 并按同一通道透传。→ 判据：**靠字段相关性反推入口=把归因建立在巧合上**。
- **★告警只报症状，原因进看板**：错误率、p99、队列积压才呼叫；CPU/磁盘/单 pod 重启只上看板。每条告警带三行 runbook（是什么、先查什么、找谁）。→ 判据：**会自愈的告警要删**，噪声会训练人忽略真告警。
- **★验收是“自证”而非“已埋”**：staging 人为制造一次故障，然后**只用遥测**定位到它，不读源码；四个探针——字段结构化可查、指标序列出现且值合理、trace 跨服务无断 span、告警真触发且 runbook 链接可用。→ 判据：**没被故障验证过的可观测性等于没有**。
- **与 `wb-debug-loop` 分工**：那条管“坏了怎么修”；本条管“下次能不能快”，重叠约 20%、独有增量 >70%。→ **提升层**：工作流（可诊断性验收）／可复用 Skill（自证探针单）。触发词：observability、on-call questions、entryPoint、symptom-based alert、runbook、induce a failure。
## r1307A-2 · 判 bug 之前先验两件事：断言与意图；"缺失"常是承重的，指不出显形行就是前提未验证（来源：同上 `NousResearch/hermes-agent`·`AGENTS.md`，SHA `39b574ffeaec19424d348a73d7ec6d9d9a4509e5`，2026-12-14 r1307A 实拉；逐串命中 `Before you call it a bug, verify the claim AND the intent (\`git log -p -S "<symbol>"\`)` / `the isolation is often the design (profiles are islands on purpose)` / `an absence can be load-bearing` / `a fix that cannot point to the line where the bug manifests has an unverified premise`；全库 `git log -S` 0 / `load-bearing absence` 0）
- **★立案三关，任一关不过就不许改**：①**断言关**——能在当前主干上复现，并指出**它实际显形的那一行**；②**意图关**——`git log -p -S "<symbol>"` 查这个符号/这段"缺失"当初是谁、为什么这么写；③**归因关**——补丁要能解释"为什么这行会坏"，而不是"这样写更稳"。→ 判据：**指不出显形行的修复，前提未验证**；说不清当初意图的修复，很可能在拆别人的设计。
- **★"缺失是承重的"**：没有报错、没有校验、没有默认值、没有共享状态、彼此隔离——这些"没有"经常是有意设计（隔离就是目的，不是遗漏）。→ 判据：**把"没有"当 bug 补上，等于拆掉别人故意留的墙**；先问"如果这里什么都不做，系统会怎样"，再问"该不该补"。
- **★重复隔离不是冗余**：两个看起来一样但各自独立的实现/配置/profile，往往是被刻意隔开的（改一处影响另一处才是 bug）。→ 判据：**"合并去重"在隔离面上是风险动作**，先看有没有跨面共享状态的代价。
- **★解释"当初为什么这么写"比解释"现在为什么坏"更能防回归**：意图一旦落成文字（这条日志/这行注释），下次同形态的"疑似 bug"就能直接判非。
- **落地**：排障记录里固定三栏——复现与显形行、意图证据（commit/符号历史）、为何这样补；三栏空一栏就停在"疑似"，不进修复。
- **提升层**：工作流（排障立案前置门）／可复用 Skill（bug 立案三关检查单）。触发词：git log -S、意图核查、承重的缺失、load-bearing absence、显形行、前提未验证、隔离是设计、profile 是有意隔开的岛。
## r1307B-1 · 修复准入：七种"容错机器"一律拒绝，规模必须与错因成正比（来源：GitHub `thedotmack/claude-mem`·`docs/merge-rubric.md`，SHA `c868488939ebcda82ccfb1bd036fda0e380a33e4`，2026-12-14 r1307B 经 GitHub MCP 实拉；逐串命中 `does it correct the logic at the root cause, or does it notice a failure and arrange to survive it` / `A guard's defining property: after it fires, the failure still exists and is now quieter` / `Any module whose line count dwarfs the logic error it addresses` / `the bug must still exist on current main`；与既有「兜底不是修复/缓解不是修复」重叠约 45%、独有增量 >55%）
- **★先把"bug"的定义收紧到可证伪**：bug = **今天真实存在的错误行为**（错输出、丢数据、崩溃、错状态码、永不匹配的路径、从未被传的 flag）。→ 反面清单：功能新增、加固（说不出用户今天撞到的错误行为＝"给没伤的伤口穿甲"）、性能/成本调优、可观测性（**记日志不是修**）、提示词调优（**加强指令是缓解**，且作者通常自己承认"不能消除问题"）、**已被修过的重复修复**（当前主线上不存在＝no-op 穿着 `fix:` 前缀）。
- **★七种"容错机器"，判据只有一句：这段条件是在根因处纠正逻辑，还是察觉失败后设法存活？** 后者一律拒：①**guard**（`try/catch` 记日志继续、永不抛的包装、"best-effort by design"、容忍 N 次后丢弃的计数）——守卫的定义性特征是"触发之后失败仍在，只是更安静"；②**熔断**（失败预算、冷却态、隔离账本、持久重启配额：唯一职责是记住坏到什么程度的**状态**）；③**回退**（X 坏了换 Y、首源空时换次源、真实内容缺时合成占位、在更差输入上继续跑的降级模式）——回退存在本身就是"X 坏了且没人修 X"的承认；④**重试**（当韧性加的重试循环：对确定性失败重试＝慢速失败，对瞬时失败重试＝掩盖使之要紧的那个缺陷）；⑤**fail-open / fail-soft**（优雅降级、永不阻塞、吞掉并告警：错误必须响亮地浮出来，否则下一次排障要付利息）；⑥**自愈**（孤儿清扫、内存轮询回收进程、启动扫进程表、卡死自重启：这些在**生产里管理** bug，而不是把它从代码里删掉）；⑦**截断**（封顶、切片、静默丢数据让症状变小——输出太大/错/重复要修**生产者**；按显式 `limit` 参数在正确位置截断属语义，不算截断）。
- **★允许并鼓励的三种 diff**：**删掉**上面任一项（删一个重试、一个回退、一个静默 catch 是最好的补丁）；把静默容忍改成边界处**响亮的带类型错误**（fail-fast 迁移）；纯正确性（对排序、对路径展开、对引号、对 flag、对操作顺序、对 WHERE 里那一列）。
- **★"第二系统"禁令**：修复必须活在**有 bug 的那个系统里**。新增后台进程/轮询/定时清扫、新增锁/标记/状态文件、与既有路径并排的"backstop"生命周期管理器或恢复模块、**env 变量驱动的备用模式**（保留旧坏行为作逃生舱＝作者自己都不信这个修复）、行数远超它所修的错（一个错误比较不需要 350 行账本来变对）——全部按原样驳回。**测试豁免**：回归测试属于修复本身，不算第二系统。
- **★规模比**：一行错别 ≈ 一行改动 + 测试；一行缺陷夹在 400 行 diff 里，那多出来的 399 行必是七种伪装之一——先指认是哪一种，再拒。半份合格就把那**一半**重提，不接受"整体虽大但大部分是对的"。
- **与既有条分工**：既有"兜底不是修复/缓解不是修复"是口号级判据；本条给的是**可枚举的拒绝清单 + 第二系统禁令 + 规模比**，重叠约 45%、独有增量 >55%。→ **提升层**：工作流（补丁准入评审）／可复用 Skill（修复准入检查单：bug 定义 → 七伪装 → 第二系统 → 规模比）。触发词：merge rubric、guard、circuit breaker、fallback、fail-open、self-healing、truncation、second system、escape hatch、fix scale、no-op wearing fix prefix。
## r1310B-2 · 验收前先把环境归零：不卸旧版、不清缓存，你测的是缓存里的旧包（来源：同上 `docs/release-confidence.md`，SHA `7b6bd06249049075c3ddc7f0a7026f9c77ec8431`，2026-12-14 r1310B 实拉；逐串命中 `Uninstall any existing global version: npm uninstall -g` / `Clear npx cache (optional but recommended): npm cache clean --force` / `Install the preview version` / `Verify version`）
- **★受测环境的身份必须先确定**：卸载既有全局版本 → 清包缓存 → 装目标版本 → **先跑 `--version` 确认装的是哪个**，四步之后才开始验收。
- **★"可选但推荐"的步骤恰恰是最容易骗人的一步**：缓存命中会让"装了新版"变成"跑着旧包"，症状是"改了没生效"式假 bug。
- **★验收轨迹要写版本号**：每份验收记录带被验版本；版本对不上，结论整体作废。
- **判据**：说"我装的是最新版"而不出示 `--version` 输出的，等于没装。→ **提升层**：工作流（验收前置）／工具（安装与缓存边界）。触发词：卸载旧版、cache clean、--version 确认、环境归零。
## r1314C-2 · 缺陷类规则库的写法：一条规则 = 一个真实发过（或差点发版）的缺陷类 + 一条判定问句 + 一条明确边界；判定只看"消费者能不能看出来"（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/defensive-patterns/general.md`，SHA `7bf80d79dc9508167f6d8465fc5cadf4a300a037`，2026-12-14 r1314C 经 GitHub 工具实拉全文；逐串命中 `a class of defect that actually shipped or nearly shipped here` / `The judged condition is whether ...` / `The boundary is ...` / `Surface each independent fact (`timedOut`, `signal`, `exitCode`) on its own` / `A discriminated union or an explicit enum value`；全库 `判定问句` 0 / `正交结果` 0）
- **★规则必须来自事故**：每条写成"这类缺陷真的上线过或差点上线"，规则就是防它复发的那一句。没有事故来源的规则只是风格偏好，会挤掉真正的红线。
- **★每条必带判定问句，且问"审查者能看见的形状"**：不是"你怎么杀的进程"，而是"这几个事实能不能各自独立为真、能不能不进入别的分支就读到"。→ 判据：**问句问不到可见面，就等于没有判据**。
- **★每条必写边界（什么不算、什么豁免）**：如"等失败的超时预算不算依赖时序""只为节奏服务的延迟不算""纯基础设施、无外部输入的在进程内代码不适用"。
- **★正反例成对，并写明"错的在什么条件下才炸"**：`queueMicrotask(()=>{if(!ready)refresh()})` 轻载正常、忙载或批处理变化时丢刷新；`setTimeout(()=>setMounted(true),0)` 等一个从未被排序的渲染。→ 判据：**只写"别这么做"不写"何时会炸"，下一个人照样会写**。
- **★三个可直接套的高发实例**：①**正交结果各自直报**——超时、信号、退出码各自独立暴露，绝不把一个标志塞进另一个分支（"被信号截断"被读成"干净成功"）；②**一个值只承载一个事实**——未知 / 查过为空 / 无法判定用三态判别式，不用一个 `null` 兼表三义；③**时序不承载正确性**——正确性来自具名调用点与显式状态，不来自回调落在事件循环哪一格。
- **★规则绑"消费者跨越的那条边界"，不绑每个函数**：内部 helper 可以抛，公共 API 必须归一（把 provider 抛错 / 结束块 / 包装层缺陷归一成终端 finish 块），让调用方只看公共契约就能说出失败来源。
- **分工**：本技能既有节管复现与定位流程；`wb-tdd` 管测试准入；本条管**缺陷类规则的写法与判定问句库**。→ **提升层**：模型（判据化）／工作流（评审问句）／可复用 Skill（"事故→判定→边界"三段式规则模板）。触发词：defect class、judged condition、boundary is、orthogonal outcomes、timedOut/signal/exitCode、one value one fact、timing does not carry correctness。
## r1315A-3 · 宿主会改写你的命令：跨平台语义陷阱与 EDR 静态评分（来源：GitHub `stablyai/orca`·`docs/agents-md-refs/cross-platform-support.md`，SHA `955b4a7beb1d9bbacfcb89851b73cc55df0abe1b`，2026-12-14 r1315A 经 GitHub 工具实拉全文；逐串命中 `--shell picks the shell a terminal is; --command is typed into whatever shell the host spawned` / `MSYS rewrites the /c` / `under --, wsl.exe expands $name in every argument` / `behavioural EDR scores each of those, and being signed does not clear them` / `the interactive login shell prints the distro banner to stdout` / `Never hardcode e.metaKey`；全库 `EDR` 0 · `ExecutionPolicy Bypass` 0 · `EncodedCommand` 3（均在守卫 deny 清单，非本条语境））
- **★平台差异一律运行时判定**：快捷键不硬编码 `metaKey`（Mac 用 `⌘`、其他用 `Ctrl+`），路径用 `path.join`/`Join-Path`，不假设 `/` 或 `\`；标签也跟着平台换。
- **★"选 shell"和"发命令"是两条通道**：`--shell` 决定这个终端**是什么** shell；`--command` 只是把文本**键入**宿主已经生成的那个 shell。用"选 shell"的方式传命令，会静默多出一层子进程——排障先分清走的是哪条。
- **★命令看起来对、行为不对，先怀疑宿主改写**：Git Bash(MSYS) 面板里 `cmd.exe /c` 的 `/c` 会被改写成路径；`wsl --` 之后的参数里 `$name` 会被展开成空，脚本被悄悄改写；解析 `wsl.exe` 的 stdout 时必须走"捕获式登录壳"，否则 distro 横幅混进输出。
- **★脚本要过 EDR 静态评分**：`-ExecutionPolicy Bypass`、`-EncodedCommand`、每次操作新起解释器、运行期 `Add-Type` 编译，都会被行为评分逐项记账，**签名也不会清除**——优先写成静态、一次性、可读的脚本。
- **落地**：排障清单加一问"这条命令在它真正的宿主里是什么语义"；写 Windows 自动化时先避开上面四种写法，再谈功能。
- **分工**：`wb-execute-discipline` 管作用域与不可逆边界；本条管**命令在具体宿主上的真实语义**。→ **提升层**：工具（跨平台命令构造）／工作流（平台陷阱排查清单）／可复用 Skill（"宿主改写了什么"三问）。触发词：metaKey、Join-Path、--shell vs --command、MSYS /c、wsl $ 展开、EDR 行为评分、Add-Type、login shell banner。
## r1317B-2 · 崩溃恢复是读者的事：持久层只交回物理有效前缀，补尾由恢复方在写所有权下做（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/persistence.md`，SHA `73ff865358113648f52848de189b3cad6c7664c2`，2026-12-14 r1317B 经 GitHub 工具实拉全文；逐串命中 `Repair is the reader's job: resume (agent-loop) reads the stored log through its write handle, computes interruptedTurnClosers — missing tool errors, any open step/end, and a synthetic turn/end { reason: { kind: 'interrupted' } } — and appends them through the same handle as an ordinary batch` / `Repair therefore writes only under write ownership` / `a concurrent open(id, 'write') rejects with SessionAlreadyOwnedError instead of racing repair against a live turn` / `Read-only observers ... balance an interrupted cold log with the same closers in memory only, writing nothing back`；全库 `single-writer` 0 · `撕裂` 0 · `turn/end` 1 处属 r1317A-2 的取消原因记账、语境异）
- **★恢复不是"能打开就行"，要补齐三类收尾**：缺失的 tool error、任何 open 的 `step/end`、以及合成的 `turn/end{interrupted}`，按普通批次追加；缺这三样，后续回合会看到"上一步工具没有结果"的幻觉上下文。
- **★补尾只能由写所有权持有者做**：恢复方通过该会话的写句柄补；并发的第二个 write open 直接 `SessionAlreadyOwnedError`，**不是排队等锁**——否则就会与活着的回合抢写。
- **★只读观察者只在内存里配平**：读句柄可以把冷日志配平成可读回合，但**一个字节都不回写**；观察与修复是两条路径，混在一起等于让只读方偷偷改历史。
- **★恢复写入也是"普通批次"**：走同一条 append + flush 通道，不搞特权写入；这意味着恢复动作同样要过 durability barrier，崩在恢复中也不会留下半个补尾。
- **分工**：r1317A-2 管正常路径的取消原因与运行区间记账；本条管**崩溃后修复的归属与写权限**，重叠约 30%。→ **提升层**：工作流（恢复三件套）／工具（写所有权闸门）／可复用 Skill（一问：谁有权补这条尾巴）。触发词：repair is the reader's job、interruptedTurnClosers、write ownership、SessionAlreadyOwnedError、in-memory balancing、no privileged write。
## r1318B-3 · 超时只在“确实在等”的那段计时，自带超时与外部取消分开归因，重试要成为可见的新回合（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/llm-streaming.md`，SHA `5746c4d93b8dc68001a2b53a835d41dcd6c4e542`，2026-12-14 r1318B 经 GitHub 工具实拉全文；逐串命中 `The watchdog arms only while iterator next() is outstanding` / `uses one stable signal for the whole request` / `maps its own expiry to TIMEOUT, and keeps an earlier caller abort as ABORTED` / `Both shipping remote adapters expose positive finite streamIdleTimeoutMs with a five-minute default` / `One adapter call is one provider attempt` / `Adapters disable library retries` / `Agent-level recovery opens another durable numbered turn`；全库 `稳定信号` 0；`看门狗` 3 处属运行预算超时叙述、语境异；`ABORTED` 4 处属补位合成输出，语境异）
- **★看门狗只在 `next()` 悬空时上弦**：计时覆盖的是“我正在等下一个事件”，不是整个请求生命周期；拿到事件就解除，下一次等待再上弦。→ 判据：**把整段耗时当流空闲 = 把干活时间误判成卡死**。
- **★一个请求只用一个稳定信号**：超时、取消、失败都通过同一个 signal 传播，不得每次重试/每次等待换一个新 signal（换信号会让下游监听者跟丢）。→ 判据：**信号在请求内变化 = 监听者收到的是别人家的取消**。
- **★自己的到期与别人的取消必须分开归因**：看门狗到期映射为 `TIMEOUT`；调用者先前的 abort 保持 `ABORTED`，不许被后面的超时覆盖。→ 判据：**两种终止混成一个码 = 复盘时分不清“我们太慢”还是“用户不等了”**。
- **★超时必须是一个正的有界值**：远程流给有限空闲阈值（示例默认 5 分钟），不允许“无限等”或 0 值冒充关闭。→ 判据：**没有上界的等待 = 一次网络抖动就永久挂住**。
- **★重试不藏在底层**：一次适配器调用只算一次供应商尝试，库级自动重试关闭；恢复要由上层**开一个新的、持久编号的回合**，让重试在日志里可见、可计价。→ 判据：**底层偷偷重试 = 账单与失败次数都对不上**。
- **分工**：r1317A-2 管取消原因与运行区间记账；本条管**等待期计时、终止归因与重试可见性**，重叠约 25%。→ **提升层**：工具（看门狗上弦条件与终止码）／工作流（恢复开新回合而非库内重试）／可复用 Skill（三问：这段在等吗、谁终止的、重试看得见吗）。触发词：watchdog arms on next()、one stable signal、own expiry TIMEOUT、earlier abort ABORTED、finite idle timeout、one call one attempt、new numbered turn。
## r1323B-1 · 拼写错误必须炸得很响：组合子重抛 fatal，`null` 只留给子级失败；code 由引擎给、退出码分四档（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/workflow.md`，SHA `3ff585b05146ff68928e78bde433450507796673`，2026-12-14 r1323B 经 GitHub 工具实拉全文；逐串命中 `The `parallel()`/`pipeline()` combinators RE-THROW fatal errors instead of mapping the item to `null`` / `a typo'd option must kill the script loudly, never dissolve into something that reads as an ordinary child failure` / `The per-item `null` is reserved for child-run failures (a non-`completed` stop reason) and ordinary in-stage script errors` / `the engine reports its code as `WorkflowResult.errorCode`` / `a run that settled as `error` without one ... fails with `RUN_FAILED`` / `when the calling step itself was aborted, the tool runtime's `AbortError` `ABORTED` result applies instead`；全库 `fatal` 24 处均属三桶分类与评分门槛短路，`重抛` 9 处属子进程退出码与跨层归因，`per-item` 12 处属批事务/评测配对，均无“组合子必须重抛 fatal、per-item null 只留子失败”的判据）
- **★组合子不许把 fatal 溶进 `null`**：脚本里的 hook 误用——坏参数、未知或延迟的 `agent()` 选项、超出结构化输出子集的 schema、触顶上限、接缝启动失败、取消——一律抛 `fatal: true`；`parallel()` / `pipeline()` **必须重抛**，不许映射成"这一项返回 null"。→ 判据：**一个拼错的选项溶进项级 null**＝报告里出现"某子任务失败"，人花半天查子任务，其实是自己写错了参数。
- **★`null` 的语义面要收窄并写死**：per-item `null` 只表达两件事——子运行没到 `completed`、以及阶段内的普通脚本错误；其余一律走 fatal。→ 判据：**"任何异常都变 null"**＝错误分类退化成"有没有值"，重试/降级全都无从判断。
- **★失败码由引擎给，缺省由消费者补，谁都不许自拟**：fatal 结束时 `WorkflowResult.errorCode` 带上引擎码（如触顶 `AGENT_CAP`）；脚本自身异常或引擎运行时失败（没有码）→ `RUN_FAILED`；`cancelled` → `CANCELLED`；**调用步自身被中止**时以工具运行时的 `AbortError`/`ABORTED` 覆盖。→ 判据：**把"没码"当"成功的一部分"**＝工具层报 `isError` 却给不出可分流的原因。
- **★`stopReason` 是闭集，非 completed 一定带 error**：`completed | cancelled | error` 由引擎拥有、消费者只可穷举；`value` 只在 `completed` 时有意义，非 completed 必须带 `error` 并映射成 `isError` 结果，**禁止把部分输出当成功返回**。→ 判据：**"跑了一半也算完成"**＝下游把残缺产物当成品入库。
- **分工**：r626A 管跨层重抛保留 stage、`wb-artifact-verification` r524C 管致命项短路计分；本条管**组合子对 fatal 的传播义务与 per-item null 的语义边界**，重叠约 25%。→ **提升层**：工具（错误分流与码映射）／工作流（并行阶段别吞错）／可复用 Skill（三问：这是配置错还是子级错、该重抛还是该变 null、失败码从哪来）。触发词：rethrow fatal、per-item null reserved、errorCode engine-owned、AGENT_CAP、RUN_FAILED、CANCELLED、ABORTED、closed stopReason union。
## r1326B-3 · 转换类失败先分四码再谈换后端：unsupported-format / unavailable / invalid-request / output-too-large，对外只给分类不带诊断（来源：deepseek-harness docs/subsystems/office-kit.md，SHA 35fcc126）
- **★四个码回答四个不同问题**：`unsupported-format`＝这个后端根本不支持该输入（如 poppler 收非 PDF）；`unavailable`＝后端跑不起来（请求或兜底项不可用）；`invalid-request`＝引擎拒绝了这次选择/格式/工作表；`output-too-large`＝选出内容超出张数/单张/总量限额。混成一个"转换失败"，排障只能靠猜。
- **★超限不是故障**：图像渲染按张数、单张字节、总字节三重限额；超限报 `output-too-large` 并**按限额裁剪或要求缩小选择**，不是重试。
- **★对外只给分类原因**：尺寸与引擎失败只暴露分类码，**不带内部诊断**；诊断留日志。
- **★排障顺序写死**：先核对请求（格式/选择/限额）→ 再确认后端可用 → 最后才怀疑引擎；**不允许用"换个后端再试"当第一手段**。
- **判据**：把 `invalid-request` 当引擎故障＝永远修不好的重试循环；把超限当失败＝调用方反复重跑同一超大选择。
- **分工**：r1326B-2 管后端选择与不换后端，本条管**失败分类与排障顺序**，重叠约 25%。→ **提升层**：工作流（失败分类驱动的排障）／可复用 Skill（四码判据）。
## r1328A-3 · MCP 失败码先答“结果是否已知”，列表刷新失败保留旧代际：重试前先判这一问（来源：deepseek-harness docs/subsystems/mcp.md，SHA a2a93941）
- **★错误码的第一职责是回答"这次到底做没做"**：server 返回的 `isError` 与请求本身失败都统一抛 `McpToolError`，但 code 区分结果已知/未知——`MCP_TOOL_ERROR`（server 说这次失败了，结果已知）、`MCP_CONNECTION_CLOSED`（连接中途断，结果未知）、`MCP_TIMEOUT`（等超时，结果未知）。
- **★未知一律当"可能已执行"**：连接断/超时这类结果未知的失败，重试前必须先想副作用；只有结果已知的失败才允许直接重试同一请求。
- **★刷新失败保留旧代际，不空掉工具集**：工具列表刷新（legacy 通知或现代订阅触发）失败时，**沿用上一版工具代际**；不会因为一次发现失败让调用方面对一个空工具箱。
- **★富内容不支持要出文本诊断，不静默丢**：图像走附件面，其他不支持的富内容生成显式文本说明；策略失败与被替换结果仍以工具注册表为准，不由 MCP 客户端改写。
- **判据**：把所有失败都当"没执行" ⇒ 重放写操作；刷新失败就清空工具 ⇒ 一次抖动引发连锁不可用。
- **分工**：r1326B-3 管转换类四码，r1323B-1 管致命错误重抛，本条管**MCP 失败码的"结果已知性"与发现失败的回退代际**，重叠约 20%。→ **提升层**：工作流（重试前的副作用判定）／工具（发现失败不降能力）。
## r1328B-1 · 拒绝≠故障：先用 runner 失败规则剥掉“命令根本没跑”，再用本后端自己的 denial 方言判拦截（来源：deepseek-harness docs/subsystems/sandbox.md，SHA 24c6a358）
- **★两类失败必须先分家**：runner 失败 = 沙箱在自己的外壳里就挂了，**被包的命令根本没执行**；denial = 沙箱正常工作、把某次文件效果拦住了。两者的处置完全不同：前者是基础设施故障，后者是边界生效。
- **★判 runner 失败要三件套，退出码不单独作证**：① 非零退出（若规则给了 `allowedExitCodes` 就用它收窄）；② 先按**整行精确相等**（大小写不敏感）剔除 `informationalLines`，良性 runner 提示不能自己证明失败；③ 在剩余 stderr 的**单行内**匹配 `fatalSignatures`（大小写不敏感）。仅凭退出码永远不能判定 runner 失败。
- **★denial 只用本后端的方言，绝不取并集**：`denialSignatures` 是选中后端自己吐的字符串（bwrap 只读绑定下是 EROFS 文本、Landlock 是 EACCES、Seatbelt 是 EPERM）。用跨后端并集去匹配，会把"这个后端从来不会产生的拒绝"也算成可能，归因直接失真。
- **★分类不重写 stderr**：命中行原样留作错误详情，分类只做判定不改字节——否则用户看到的错误信息被二次加工，复现时对不上原文。
- **判据**：把 denial 当任务失败 ⇒ 反复改命令却永远改不动（边界本来就不许）；把 runner 失败当 denial ⇒ 让人去查权限，实际是沙箱没装起来。
- **分工**：r1326B-3 管转换类四码，r1328A-3 管 MCP 失败码结果已知性，本条管**沙箱两类失败的分诊顺序与方言匹配**，重叠约 15%。→ **提升层**：工作流（失败归因顺序）／可复用 Skill（denial vs runner 双判据）。
## r1329A-3 · （全文已下沉 references/knowledge-base.md 同名小节）
## r1329C-3 · 已发出的运行永不重放：取消与断线不回滚已完成副作用，进行中不换注册（来源：deepseek-harness docs/subsystems/exec-host.md，SHA 15974ac0）
- **★只有"还没发出去"的工作可以重连一次**：队列里未发送的条目在连接恢复后允许再试一次；**已经发出的 run 绝不重放**——重放等于把副作用做两遍。连接在第一次调用时打开、关闭后下次调用再开，但在途 run 随连接关闭而失败，不补跑。
- **★取消/连接失败不回滚已完成的副作用**：只能如实报"做了一部分"，不能宣称撤销。
- **★进行中的 run 不会切到同 handle 的新注册**：替换注册只影响之后的 run；否则一次执行会跨两套语义。
- **★与 r1328A-3 的增量关系**（重叠约 45%：都讲"结果未知要先想副作用"）：那一条管 MCP 失败码归类，本条补**重试边界的三种状态**——未发送可重连、已发送不可重放、在途不换注册；后者是前者的执行侧落地。
- **判据**：把断线当"没执行"再发一遍 ⇒ 副作用翻倍；把取消当"撤销" ⇒ 记录与事实不符；把重试当万能 ⇒ 幂等性被悄悄丢弃。
- **提升层**：工作流（重试边界）／模型（结果未知时的推断纪律）。
## r1336B-3 · 错误合成三规则：主因保码、次因附言、无码降级聚合；错误码空间开放必须容忍未知码（来源：同上，SHA 647fd292）
- **★有码失败叠加 teardown 失败时，保留主因的 `name`/`code`，把 teardown 追加到 message**：否则“进程挂了”会顶掉“查询为什么失败”。
- **★无码失败（如用户取消）与 teardown 一起时，以 `AggregateError` 浮出且不带 `error.info`**：没有码就不伪造码。
- **★`code` 空间是开放的**（provider 与消费者都会加码），消费者**必须容忍不认识的码**，并用 `code` 路由而不是解析 message 文案；底层错误保留自己的码并**加操作数前缀**（如 `FS_NOT_FOUND` → LSP 侧仍是该码，message 前缀标明操作）。
- **判据**：把外层 teardown 当主因 ⇒ 真因被替换、监控指标指向错误组件；用 message 前缀判类型 ⇒ 服务端改一句文案就全线失灵。
- **提升层**：工具（错误合成与码路由）／可复用 Skill（主因/次因判定）／工作流（告警归因）。
## r1336B-4 · 只读查询才允许“换新进程重试一次”，条件是干净退出；路径相对化只认 provider 给的权威工作区 URI（来源：同上，SHA 647fd292）
- **★重试谓词是两个而不是一个**：传输类失败（启动失败／服务退出／协议破框／消息超限）**且旧进程干净 teardown**，才对**只读**查询在新进程上重试一次；写操作一律不重试（与 r1329C-3“已发出的 run 不重放”一致）。
- **★相对化位置必须用 `resolvedWorkspaceUri`**：那是 provider 归一化后的工作区 `file:` URI；拿请求里的根（可能经符号链接、可能不同平台）套宿主路径规则，会把工作区内的文件算成“工作区外”。
- **判据**：按“失败了”就重试 ⇒ 脏退出的残留被复用、副作用被再做一遍；用请求根算相对路径 ⇒ 符号链接下凭空产生越界判定。
- **提升层**：工作流（重试谓词）／工具（权威坐标）。
## r1337A-1 · 失败是结果对象上的字段，异常通道只留给"调用方用错契约"；八类失败正交且各归其位（来源：deepseek-harness `docs/subsystems/ptc-runtime.md`，SHA `7c02957e8c54f9b7eff5ec2b7790449bdf85e5dc`，2026-12-15 r1337A 经 GitHub 工具实拉全文；逐串命中 `An error is a FIELD on a resolved result, never a rejection of run()` / `reporting a failed program is the caller's job, not an exception path` / `only Service Definition contract misuse rejects, with PtcRuntimeError` / `a budget expiry is not an exception, an abort is not a timeout, and a substrate death (e.g. OOM) is neither`）
- **★两条通道各管一类事**：**被调用对象的失败**（程序抛错/解析或转换失败、超预算、超输出上限、非法控制流量、沙箱起不来、执行基质死亡）一律作为**已 resolve 结果上的 `error` 字段**返回；**只有调用方违约**（请求形态不合法、请求了 provider 不支持的选项、Service Definition 误用）才 reject。→ 上层拿到的每个 `run()` 结果都可直接决策，不必先猜"这次是不是抛了"。
- **★八类 `kind` 不许合并**：`exception` / `timeout` / `abort` / `worker-exit` / `invalid-output` / `output-limit` / `protocol` / `sandbox-unavailable`。**与 r1314C-2 的分工**：那条要求"超时/信号/退出码各自直报"（形状层）；本条补**归属层**——输出非法、输出超限、协议违例、沙箱不可得**不属于上面任何一条**，硬塞进 `exception` 会让重试策略与告警归因全错（重叠约 35%，独有增量 65%）。
- **★`message` 的用途是回喂模型自纠**（`suitable for feeding back to a model to self-correct`）：失败文案是给模型的输入，不是给日志的修辞——写清"哪条预算、哪个上限、哪个选项不被支持"。
- **判据**：把"算太久"塞进异常通道 ⇒ 上层无法区分超时与算错、重试与降级都做错；把 `invalid-output` 当成功 ⇒ 下游拿渲染后的字符串冒充真值；只报"失败"不报 kind ⇒ 监控只能看总量。
- **提升层**：工作流（重试/降级/告警决策）／工具（结果契约与异常边界）／可复用 Skill（失败通道划分判据）。
## r1341C-1 · 插件五概念骨架：服务按 key 认领、依赖用 inject 声明、注册即可逆效果（来源：deepseek-harness docs/cordis-primer.md，SHA 2e5a48745cf9）
- **★插件是“实现 Service 的对象”**：可以是有 `inject` 与 `apply(ctx)` 的函数，也可以是生命周期被 Cordis 挂进当前上下文的 `Service` 子类——形态不同，契约同一个。
- **★上下文是服务仓库**：一个服务从上下文里认领稳定键 `ctx.<key>`（`ctx.tools`/`ctx.llm`/`ctx.sessions`），其他插件按 key 查找而不是 import 具体实现。→ 换实现、加装饰、跑测试都不动调用方。
- **★依赖用 `inject` 声明，加载顺序由服务需求表达**：声明了必需服务的插件会一直等到那些服务存在，不靠手工 boot 序列。
- **★注册是可逆效果**：prompt 分节、工具 schema、adapter、provider、listener 都经 `ctx.effect()` 或 `ctx.on()` 装入，使 reload 与 teardown 可预期地回卷。
- **判据**：用手工排序“先起 A 再起 B” ⇒ 顺序一改就白屏；import 具体实现 ⇒ 该能力不可替换、测试必须带全依赖；注册不留 disposer ⇒ 重载后重复注册。
- **提升层**：工作流（插件依赖与启动归因）／可复用 Skill（“按 key 查找、按需求排序、注册必可逆”）。
## r1341C-2 · 五种派发模式是事件公开契约：await 与否、顺序、有无返回值三轴定死（来源：同上，SHA 2e5a48745cf9）
- **★五模式逐项**：`emit` 不 await、按注册序观察、无返回值；`waterfall` 不 await、按注册序、有返回值；`parallel` await、全部并行观察、无返回值；`serial` await、按注册序、有返回值；`bail` 不 await、按注册序直到某个 listener 交出 bail 值、有返回值。
- **★模式属于事件的公开契约**，新事件用 `@mode` 标注，生成目录据此校验“声明”与“派发点”一致——写错模式在文档层就被抓出来。
- **★一个事件只能用与它契约一致的方法派发**：用 `emit` 求结果永远拿不到，用 `parallel` 表达“按序”纯属假设。
- **判据**：靠 listener 注册顺序隐式表达优先级 ⇒ 后装插件永远垫底且不可见；把 `serial` 与 `waterfall` 混用 ⇒ 短路语义与顺序语义互相污染。
- **分工**：`wb-harness-audit` 的多条讲的是“某个具体事件（如 `workspace/session-activity` 准入）怎么用 waterfall 组成可组合询问”，本条讲模式表本身与契约校验，重叠约 30%。
- **提升层**：工具（事件契约与派发方法对应）／工作流（“事件没触发/返回值丢了”的排查第一问）／可复用 Skill。
## r1341C-3 · waterfall 是 around-middleware：不调 next 即短路，只有“必须先跑”才用 prepend（来源：同上，SHA 2e5a48745cf9）
- **★签名与传播**：listener 收 `(...args, next)`；调 `next()` 把可能被包裹的结果交给下一个服务，值经 `next()` 的返回值冒泡；不调 `next()` 直接 return 就是短路。
- **★协作式 listener 的默认写法是“改共享的 request/decision 对象再委托”**；也可以整体替换结果，下游只看到替换后的值。
- **★短路是单决策事件的设计**：拥有决策的 policy listener 可以不调 `next()`；只注解或只观察的 listener **必须委托**，否则后续策略全部消失。
- **★`prepend: true` 只在“必须早于普通注册”时使用**，不是通用优先级手段。
- **判据**：观察型 listener 忘了 `next()` ⇒ 表现为“某些策略时灵时不灵”，且日志里没有任何错误；用 `prepend` 到处插队 ⇒ 注册序语义失效、审计无法解释顺序。
- **提升层**：工作流（策略链排查）／可复用 Skill（“拦截者负责委托、决策者负责短路”）。
## r1341C-4 · Loader 配置插值有明确作用域与时点：config 对插件上下文、disabled 每次 mount 对 loader 上下文（来源：同上，SHA 2e5a48745cf9）
- **★`!!js` 被解析成表达式节点**：只有声明为表达式的片段参与求值。
- **★`config` 的求值时点**：在声明的注入激活之后、对**该插件自己的上下文**（`ctx.serviceName`）插值——所以它能读到刚注入的服务。
- **★`disabled` 的求值时点**：在**每次 mount 决策**时、对 loader 上下文插值——环境变了就重新判定。
- **★Include 保留嵌套 row 表达式直到目标激活**；其余 entry 元数据保持字面（不是模板）。
- **★环境选择插件用 overlay**，不要把环境判断写进每个 entry 的 `disabled` 表达式。
- **判据**：把 `config` 表达式当加载器上下文求值 ⇒ 注入还没激活、读到 undefined；只算一次 `disabled` ⇒ 热重载/换环境后仍然禁用。
- **提升层**：工具（配置插值作用域）／工作流（“插件读不到配置/服务”的两问：作用域对不对、时点对不对）。
## r1341C-5 · 能力按域归插件、拦截走事件、直调走方法；拆卸顺序靠“同一 effect 内”保证（来源：同上，SHA 2e5a48745cf9）
- **★行为按域封装**：工具流水线事件归 `ctx.tools`、模型流归 `ctx.llm`、活体 agent 协同归 `ctx.agents`。
- **★拦截与策略优先用事件，直接能力调用优先用服务方法**：反过来做，后装插件无法参与策略，策略也无法被审计。
- **★每个注册都要 disposer**：从 `ctx.effect()` 返回，或用 Cordis 的 helper 自动给。
- **★拆卸顺序重要时把相关工作放进同一个 effect**：同一 effect 的清理按预期顺序 unwind；散在多个 effect 里就变成“谁先卸载看运气”。
- **判据**：拿服务方法做“策略” ⇒ 拦截点不可组合、不可枚举；用散装 `ctx.on()` 装一个整体功能 ⇒ 半卸载状态（监听还在、provider 已走）。
- **提升层**：工作流（插件分层与拆卸）／可复用 Skill（“事件管拦截、方法管直调、生命周期同一 effect”）。
## r1345B-3 · 判"这是 bug"之前先证主张与意图：隔离常是设计、缺席可能承重、指不出行号就是前提未证（来源：同上；逐串命中 `Before you call it a bug, verify the claim AND the intent (git log -p -S "<symbol>"): the isolation is often the design (profiles are islands on purpose), an absence can be load-bearing, and a fix that cannot point to the line where the bug manifests has an unverified premise` / `Never give up on the right solution`）
- **★两步验证**：**主张**（真能复现吗）+ **意图**（这块为什么长这样）。查意图用 `git log -p -S "<符号>"` 顺历史看它是被谁、为什么加进来的——只看当前代码永远看不出"故意缺席"。
- **★三类"像 bug 其实是设计"**：隔离（各档故意互不可见）、缺席（某段校验或某层封装是承重的，删了才出事）、重复（两处相似是为解耦/独立演进）。
- **★指不出"bug 在哪一行显形"的修复，前提一律算未验证**：定位不到显形点，说明机制还没找到，改完只是把症状挪了个位置。
- **★判据**：报告能写"第 N 行/第 M 步出现 X，期望 Y"才立案；只能写"感觉不对 / 应该更好"的，先降级为待观察，不许直接改。
- **★提升层**：工作流（立案门槛）+ 可复用 Skill（两步验证问句）。触发词：verify intent、git log -S、isolation is design、load-bearing absence。与 r1310B-2（验收前先把环境归零）分工：那条管复现环境，本条管"结论该不该成立"。
## r1346A-1 · 相位即文件：先给 bug 命名阶段，再决定改哪个文件（来源：GitHub `NousResearch/hermes-agent`·`agent/AGENTS.md` 10,559 B，SHA `8602289b4e361852d97b8671488e13181deebfe9`，2026-12-15 r1346A 经 GitHub MCP 实拉全文；逐串命中 `Each phase of an iteration is its own sibling, so a change to (say) overflow handling touches one ~600-line file` / `turn_preflight*` / `turn_response_intake` / `turn_empty_response` / `Find the phase with search_files for def X, file_glob="turn_*.py"` / `INLINE_TOOL_EXECUTORS`；全库 `INLINE_TOOL_EXECUTORS` 0 / `turn_empty_response` 0）
- **★一个阶段一个兄弟文件，改动面是"一个 ~600 行文件"**：一次迭代被切成 preflight（工前闸）→ iteration_prep → request_assembly/api_request → api_call → api_error → response_intake/response_check → empty_response → tool_round/tool_validation → overflow → truncation → context_compaction → recovery/recovery_autorecover → retry_state → stop_gates → liveness → usage → final_response/finalizer/summary。判据：**改"溢出怎么处理"不该动主循环文件**；要动主循环，说明这条逻辑还没从循环里拆出来。
- **★先命名相位，再谈修法**："模型返回空内容"到底算 response_intake（收就异常）还是 empty_response（收进来但空）决定改哪、以及该不该重试——相位判错，修法必错位（与 r1314A-3 的循环层/适配器层之争同源）。
- **★定位靠"符号 + 文件名模式"，不靠通读**：`search_files` 搜 `def X`、`file_glob="turn_*.py"`，先拿到相位文件再读，别在一个 10 万行的 `conversation_loop.py` 里 grep 关键词。
- **★新增工具走注册表，不打 if 链**：agent 级工具（todo/memory 一类）由执行器经 `INLINE_TOOL_EXECUTORS` 表拦截，加一个就是注册一行；写 `if name == ...` 链等于把分发表塞回热路径。
- **★判据**：报告里先写"这事发生在哪个相位 / 哪个文件"，再写根因；写不出相位的，按 r1345B-3 降级为待观察。**提升层**：工作流（定位纪律）+ 可复用 Skill（相位清单）。触发词：phase sibling、turn_preflight、empty_response、response_intake、INLINE_TOOL_EXECUTORS。与 r1345B-3 分工：那条管"该不该立案"，本条管"立案后改哪"。
## r1347B-2 · 注册表发现是"副作用 + 幂等短路"：读之前要显式发现，中途加载必须强制重扫（来源：GitHub `NousResearch/hermes-agent`·`plugins/AGENTS.md`，SHA `fa49dc66c24056d94ee9512f16b5ca0870b6b86e`，2026-12-15 r1347B 经 GitHub MCP 实拉全文；逐串命中 `discover_plugins() runs only as a side effect of importing tools/schemas.py` / `Code that reads plugin state without importing tools/schemas.py first must call discover_plugins() explicitly (idempotent)` / `A non-forced discover_plugins() short-circuits on _discovered: every mid-run load path ... runs discover_plugins(force=True)` / `Never emit that event from an RPC`）
- **★"已注册"是隐式副作用，不是事实**：发现逻辑常挂在某个模块导入上；任何"读注册表现状"的代码没经过那条导入路径，就会看到空表——此时必须**显式调用一次发现**（且该函数要幂等）。
- **★中间态加载走强制重扫**：首次扫描后有 `_discovered` 短路，中途装/启/更/重载插件若不强制重扫，新能力永远不出现。**"装完没反应"多数是短路没绕开**。
- **★激活摘要要按生效时机分级**：钩子立即生效、工具与提示下一会话生效、MCP 服务器要等显式 reload；把这三档混成一句"已安装"，用户必然在下一轮问"为什么没变"。
- **判据**：诊断"插件/技能装了不生效"时，先查发现是否被短路、再看摘要说的生效档位，别先怀疑代码。
## r1348C-4 · 写竞争的"短超时 + 预算 + 抖动"三件套：确定性退避会让所有写者同间隔重试，形成护航（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/session-storage.md`，SHA `f5c4a2568e9a43f5a9c06ebe7c1091cebf61e3d7`，2026-12-15 r1348C 经 GitHub MCP 实拉全文；逐串命中 `Short SQLite timeout (1 second) instead of the default 30s` / `Time-budgeted application-level retry with random jitter (20-150ms for the first 2s, then 250ms-1s): 20s for routine writes, 60s for transcript writes, 0.5s for observation-only activity writes` / `BEGIN IMMEDIATE transactions to surface lock contention at transaction start` / `This avoids the "convoy effect" where SQLite's deterministic internal backoff causes all competing writers to retry at the same intervals` / `Periodic WAL checkpoints every 50 successful writes (PASSIVE mode)` / `logs a WARNING naming the process that held the lock ... read from /proc/locks`；全库 `护航` 0、`SQLITE_BUSY` 0）
- **★默认 30s 超时是错误默认**：多进程共享一个库时用 1s 超时，把"等"从驱动层挪到应用层——**应用层才知道这次写值不值得等**。
- **★预算按用途分档**：常规 20s、必须成功的转写 60s、只写观测数据 0.5s（观测失败不该拖住回合）。
- **★抖动是必需的**：SQLite 内部退避是确定性的，所有写者会在**同一间隔**重试（护航效应）；加 20–150ms 起步、2s 后 250ms–1s 的随机抖动才能散开。
- **★`BEGIN IMMEDIATE` 把锁竞争提前到事务开始**，别等到提交才失败。
- **★每 50 次成功写做 PASSIVE checkpoint**，防止 WAL 无限增长。
- **★失败要指名持锁者**：Linux 上读 `/proc/locks` 按字节偏移解码（`state.db-shm` 120=WAL 写、121=checkpoint、123–127=读槽；主库 1GiB 待定页=回滚日志 PENDING/RESERVED/SHARED）——**扫打开的文件描述符没用，每个进程都开着库**。
- **判据**：`database is locked` 出现，先查预算与抖动，再查谁持锁。**提升层**：工具（写重试策略）/工作流（并发诊断）。触发词：convoy effect、1s timeout、time-budgeted retry、random jitter、BEGIN IMMEDIATE、PASSIVE checkpoint、/proc/locks、session_persistence_failed:locked。
## r1349B-3 · 回合结束事件直接内联「失败四字段」，别让消费者去拼逐次错误（来源：同上 `observer-hooks.md` 实拉；逐串命中 `Every on_session_end also carries four failure fields` / `failure_class` / `failure_retryable` / `failure_resets_at` / `failure_attempts` / `a closed set (rate_limit, billing, auth_permanent, server_error, overloaded, timeout, context_overflow, ...)` / `A turn that recovers after retries ... has all four null` / `a fallback switch starts a new count` / `Reconnects inside one request ... count as that one request` / `never carry provider response text`）
- **★四字段各管一件事**（闭集）：`failure_class` = 分类器判因，`failure_retryable` = 分类器自己的可重试结论，`failure_resets_at` = 供应商明确给出的限额重置时刻（epoch 秒），`failure_attempts` = **最后失败的那条路由上**发出的失败请求数——含 repair、client rebuild、auto-recovery 等待之后的重试；**切换 fallback 重新计数**；同一请求内的重连（流断了重开、5xx 后改非流式重发）只算一次。
- **★状态组合要读得懂**：重试后恢复（两次 429 后拿到答案）= 四字段全 `null`；重试等待期间被打断 = `interrupted: true` 且无失败类；本地原因失败（进程关停、持久化失败）也全 `null`，此时读 `turn_exit_reason`。
- **★四字段永不携带供应商响应正文**——只有分类名与计数，避免把错误页/PII 带进遥测。
- **判据**：要回答"这一回合到底因何失败、重试了几次"时，**不该让下游把 N 条 `api_request_error` 拼起来算**；结束事件给结论，逐次事件给过程。**提升层**：工具（错误遥测口径）／工作流（失败归因）。触发词：failure_class、failure_attempts、fallback 重计数、恢复后全 null、本地失败读 turn_exit_reason。
## r1349B-4 · 工具生命周期用四态观察值，blocked/cancelled 也必须发 post 事件以闭合跨度（来源：同上 `observer-hooks.md` 实拉；逐串命中 `status is the observer-grade lifecycle outcome` / `ok` / `error` / `blocked` / `cancelled` / `post_tool_call is emitted for blocked and cancelled paths so telemetry plugins can close spans cleanly` / `pre_tool_call ... Before guardrail-approved tool dispatch` / `transform_tool_result ... before the result is appended to model context`）
- **★四态定义**：`ok` 正常完成；`error` 跑了但返回/抛出错误；`blocked` 被 `pre_tool_call` 拦下；`cancelled` 正常完成前被取消。这个 `status` 是**观察级生命周期结果**，不等于工具内部返回值。
- **★被拦下和取消也要发 `post_tool_call`**：否则下游跨度永远开着，轨迹里出现"调了但没结束"的幽灵调用；`post_tool_call` 必须覆盖派发、取消、拦截、出错四条出口。
- **★钩子边界三段要一致**：`pre_tool_call` 在 guardrail 放行之后、派发之前；`post_tool_call` 在派发/取消/拦截/出错之后；`transform_tool_result` 在 `post_tool_call` 之后、结果进模型上下文之前——**这是唯一允许改结果内容的窗口**，观察者不许在这里改。
- **★身份字段贯穿**：`tool_call_id`（供应商给的 id，有才给）、`turn_id`、`api_request_id`、`session_id`、`task_id` 五个都要带上，才能和 provider 事件、回合事件对上。
- **判据**：轨迹里工具调用"有开始没结束"⇒ 先查 blocked/cancelled 路径有没有发 post；想把"被策略拦下"记成"工具报错"⇒ 归因会错到工具侧。**提升层**：工具（工具遥测）／工作流（守卫与观测协同）。触发词：status 四态、blocked、cancelled、闭合跨度、transform_tool_result 窗口。
## r1349C-1 · 「空转三连」是独立失败类 incomplete_response：先判不完整再切源，吃光预算只给一次有界 grace（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/agent-loop.md`，SHA `296e3da51e4e664c2240d06f0eac9c8fdde0abac`，2026-12-15 r1349C 经 GitHub MCP 实拉全文；逐串命中 `A Codex Responses turn that stalls on reasoning-only output (three consecutive continuations with no visible text or tool call) also fails over to the next fallback with reason incomplete_response` / `if the stall consumed the iteration budget, the fallback gets exactly one bounded grace call` / `On 401/403, attempt credential refresh before failing over`）
- **★把"没有产出"单列成一类失败，而不是当成"还没说完"**：连续 **3 次**继续调用后，既没有可见文本也没有工具调用（只有 reasoning）⇒ 判 `incomplete_response`，切下一个 fallback。判据是**可见产出**（text 或 tool_calls），不是 token 数、也不是"还在想"。
- **★空转吃光预算时，新源只给"一次有界宽限"**：已经耗尽迭代预算的空转不允许 fallback 无限续命，只放行一次 grace call；成功就继续，失败就收尾。
- **★鉴权错误先刷凭据再切源**：401/403 走"credential refresh → 仍失败才 failover"，别把可修的令牌问题当模型故障。
- **★辅助任务各有独立 fallback 链**：vision / compression / title 各自配 `auxiliary.*`，主链挂了不影响辅助路径。
- **判据**：日志里"一直在推理、迟迟没有答案"却记成 `timeout` 或"成功" ⇒ 归因错档；判断"这轮算不算跑完"要先看有没有可见产出。**提升层**：工作流（失败分类与切源）／可复用 Skill（空转判据）。触发词：incomplete_response、空转三连、reasoning-only、一次 grace、401 先刷凭据。
## r1349C-5 · 中断即弃响应、并发工具按「原始调用顺序」回插、交互型工具强制串行（来源：同上 `agent-loop.md` 实拉；逐串命中 `runs the actual HTTP call in a background thread while monitoring an interrupt event` / `The API thread is abandoned (response discarded)` / `No partial response is injected into conversation history` / `Results are reinserted in the original tool call order regardless of completion order` / `tools marked as interactive (e.g., clarify) force sequential execution`）
- **★可中断调用是"主线程等、API 线程跑"**：主线程同时等三件事——响应就绪、中断事件、超时；用户发新消息、`/stop`、收到信号都算中断。
- **★中断后丢弃整个响应，绝不把半截塞进历史**：API 线程被弃、响应作废；这样历史里不会出现"说到一半的 assistant 消息"，下一次请求的前缀仍然干净。
- **★多个工具并发跑，但结果按原始调用顺序回插**：完成顺序 ≠ 回插顺序；按完成顺序写会打乱 id 与调用的一一对应，provider 侧直接对不上。
- **★交互型工具（如 `clarify`）强制串行**：它们要等人，混在并发池里会卡住同批其它工具，也会让审批/提问顺序错乱。
- **判据**：并发工具后历史里 `tool_call_id` 与结果错位 ⇒ 回插顺序错了；"用户打断后模型接着半句话往下说" ⇒ 半截响应被写进了历史。**提升层**：工作流（并发与中断语义）／工具（结果回插）。触发词：interruptible call、丢弃响应、原始调用顺序回插、交互型串行、半截不入历史。
## r1350B-3 · 执行型中间件的四条失败语义：`next_call` 恰好一次、前抛继续、后抛保结果不重跑、下游失败不得转成功（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/middleware.md`，SHA `b4d4174acafaa82741c19791eed57c2b3466a2a4`，2026-12-15 r1350B 经 GitHub MCP 实拉全文；逐串命中 `Execution middleware should call next_call(...) exactly once unless it is intentionally short-circuiting execution` / `If execution middleware raises before calling next_call(...), Hermes treats that as middleware failure and continues with the remaining middleware chain and base execution` / `If execution middleware calls next_call(...) successfully and then raises during post-processing, Hermes preserves the downstream result and does not run the provider or tool a second time` / `Hermes does not convert downstream failure into a successful None result`）
- **★"抛在哪一步"决定后果，三种位置三种语义**：**调用前**抛 = 当作中间件自身失败，链继续、基础执行照跑（不因装饰层坏掉就停摆）；**调用成功后**抛 = 保留下游结果、**绝不重跑**（后处理炸了不能导致同一个工具有副作用地执行第二次）；短路（不调 `next_call`）是唯一允许的"不执行"方式，且必须是有意的。
- **★下游失败原样传播，不许被"翻译成成功的空值"**：把 provider/工具错误折成 `None` 或空结果，会让上层把失败当成功继续走，错误延后到更难查的地方爆发。
- **★链式语义**：多个插件注册同种执行中间件时按注册顺序嵌套成一条链，每层决定是否调下一层——**顺序就是语义**，短路点位置决定后面谁跑不到。
- **判据**：一次工具调用在日志里出现两次副作用 ⇒ 查有没有"后抛重跑"；错误被吞成空结果 ⇒ 查中间件有没有把异常转成 `None`。**提升层**：工作流（包装层失败语义）／可复用 Skill（中间件契约检查表）。触发词：next_call exactly once、raises before next_call、preserves downstream result、no second run、not convert to None。
## r1350B-4 · 同因失败只报一次 WARNING 之后降 DEBUG，插件重载才重置——装饰层不能把日志淹掉（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/middleware.md`，SHA `b4d4174acafaa82741c19791eed57c2b3466a2a4`，2026-12-15 r1350B 经 GitHub MCP 实拉全文；逐串命中 `A callback that fails the same way on every call (typically a signature naming a field the middleware does not send) is reported once at WARNING — the message lists the fields it does provide — and identical repeats go to DEBUG` / `so a mis-declared middleware cannot flood the log; a plugin reload resets the report` / `a callback without **kwargs receives only the fields its signature names`）
- **★装饰层最典型的故障是"签名点错字段"，它会每次调用都错**：因此第一次报 WARNING（且**把实际提供的字段名列出来**，让人一眼看出该写哪个名字），相同重复降为 DEBUG，**插件重载时重置**才开始重新提醒。
- **★与 fail-open 的分工**：r1349B-1 那条管"失败不能挡住主流程"，本条管"失败不能刷屏"——两条合起来才是可用的装饰层：既不中断，也不淹没。
- **★签名容错规则顺带定下**：回调不带 `**kwargs` 就只收到签名点名的字段 ⇒ 载荷以后加字段不会破坏旧回调，但**加了字段而回调没改签名，就永远收不到**——这正是"同因失败"的来源。
- **判据**：日志里同一条错误刷了几百行 ⇒ 缺"一次 WARNING + 降级"；改了签名仍收不到新字段 ⇒ 没写 `**kwargs`。**提升层**：工作流（日志降噪）／可复用 Skill（回调签名纪律）。触发词：reported once at WARNING、identical repeats to DEBUG、plugin reload resets、fields it does provide、**kwargs。
## r1352A-3 · 压缩失败冷却按失败类分梯：超时停摆 60→300→900 秒，输出截断单独计数（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/context-compression-and-caching.md`，SHA `a338d3e786870e261693cf81d7c2d7c21f43a4c6`，2026-12-15 经 GitHub MCP 实拉全文）
- **★冷却阶梯按同一类失败累计**：超时与停摆共用一个计数器，`60s → 300s → 900s`（且不短于配置的摘要超时）；`finish_reason=length`（输出撞上限、原文仍完整）**单独一个计数器**走同一组台阶——否则"后来才到的异步委派完成"会每 30 秒重发同一条注定被截断的请求。
- **★其余失败类保持平频 30s**：JSON 解码失败、流被关、空内容属确定性／环境类，30 秒平冷却即可，不要跟着升梯。
- **★冷却要落 `state.db`**：进程重启后仍然生效，避免"重启即重置重试节奏"。
- **三条路可绕过冷却但各有边界**：手动 `/compress`（force，顺手清冷却）；同回合 `fallback_chain` 换路由重试（被取消的主路由自己的停摆冷却不得压住它）；provider 证明溢出（见下条）。
- **判据**：日志里同一会话每 30 秒一条摘要失败 ⇒ 缺按类计数；重启后立刻又炸 ⇒ 冷却没落盘。**提升层**：工作流（重试节奏）／工具（冷却表）。
## r1352A-4 · 反复停摆降到确定性摘要；持续过载三次后才允许有界丢中段（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/context-compression-and-caching.md`，SHA `a338d3e786870e261693cf81d7c2d7c21f43a4c6`，2026-12-15 经 GitHub MCP 实拉全文）
- **★第二次停摆不再等 LLM**：同一轮里停摆类失败已 ≥1 时，重试阶梯最后一格是"跳过摘要 LLM、写静态兜底摘要"，仍走同一套 lease／fence／watermark 提交流水线——而不是"这轮先不压、下轮再撞一次静默流"。每次真正提交压缩会重置阶梯，所以每个压缩周期只给 LLM 路由一次停摆机会。
- **★过载是"中止并保原文"**：摘要调用报 overloaded／at capacity／HTTP 529，且主模型一次性重试也失败 ⇒ 中止压缩、原文一字不动，`failure_class=summary_overload_failure`，等容量恢复后 `/compress` 再试；鉴权、配额、网络、空内容失败同样中止。
- **★但持续过载要降级**：同一会话连续 3 次过载中止后，过载不再算终局，改为提交确定性兜底摘要（`summary_overload_degraded`）——用"有界丢中段"换掉"撑到 `compression_exhausted` 后网关整会话重置"。
- **判据**："每次过载都保原文、最后整段会话被重置" ⇒ 缺持续过载降级；"一停摆就静默丢中段" ⇒ 少了第一次机会。**提升层**：工作流（降级阶梯）／可复用 Skill（失败处置表）。
## r1352B-3 · 缺席检测必配显式状态；调度器要看两条年龄，不是一条（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/gateway-monitoring.md`，SHA `05cd1fd67be3707ef810895243d8906ce02080ab`，2026-12-15 经 GitHub MCP 实拉全文）
- **★死掉的进程不会自己发 0**：`up == 0`（显式失败）与 `absent_over_time(up[5m])`（整箱消失/停发）必须两条都配，缺席窗口要**大于上报间隔 + collector 重试余量**，否则正常抖动就被判死。
- **★调度器要两条年龄**：`heartbeat_age` 看线程是否还在转，`last_success_age` 看它有没有真的成功过——只看心跳，会把"空转但每 30 秒跳一下"的调度器判成健康。
- **★补跑要单独计数**：滞后窗口折叠后补跑一次，用单调递增的 `catch_up_occurrences` 增量证明"确实补过"，而不是靠日志推断。
- **判据**：告警只有 `up == 0` ⇒ 断电/停发这类最常见故障永远不报；只有心跳 ⇒ 空转算健康。**提升层**：工具（告警口径）／工作流（巡检清单）。
## r1352B-4 · 死亡归因按最强证据排序；证据过期一律报 unknown，不报 ok（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/gateway-monitoring.md`，SHA `05cd1fd67be3707ef810895243d8906ce02080ab`，2026-12-15 经 GitHub MCP 实拉全文）
- **★上一个生命周期怎么死的，按证据强度排序**：cgroup 内 OOM → 看门狗在高内存压力下杀死 → 看门狗（泛指）→ 主机 OOM → 疑似 OOM（最后一次心跳已 critical）→ unclean → none → unknown。OOM 计数只在"死去那轮的最后心跳 ≤15 分钟"时才比较，且容器/systemd 重启会把 cgroup 计数清零，此时只能降级为主机口径。
- **★过期证据要降级为 unknown**：心跳超过 150 秒没更新，内存压力一律 `unknown`，不能沿用上一次的 `ok`。
- **★看门狗触发当刻不上报，由下一次启动携带**：进程硬退 + emitter 异步，那一瞬的记录发不出去；所以要查"上一次死因"就去下一次启动的 `previous_exit` 里找，而不是等一条永远不会来的告警。
- **判据**：把"没收到告警"当"没出事" ⇒ 硬退类故障全漏；把 stale 指标当当前值 ⇒ 压力判断滞后一整个心跳周期。**提升层**：模型（证据链归因）／工具（生命周期台账）。
## r1396B-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1447A 正文预算下沉）
## r1397A-4 · 错误细节按执行主体分档：自家人看堆栈、外人看固定文案，"无权限"与"不存在"回同一句（来源：docs.langflow.org/authorization，52,400 B，2026-12-17 r1397A 实拉；逐串命中 `Only the flow owner can submit graph data or component-parameter tweaks. A non-owner receives the same not-found response as a caller without access` / `Owner-only execution retains detailed component errors for debugging. Delegated and public execution returns a stable generic workflow error without a component traceback or provider detail` / `Server logs and telemetry keep the original exception` / `Webhook request data is the one trusted server-generated tweak and is mapped only to the published Webhook Component`）
- **★同一个失败要有三张脸**：owner 执行留**组件级 traceback 与 provider 细节**；delegated / public 只回**稳定的通用错误**（不含栈、不含供应商信息）；**原文只进服务端日志与遥测**。→ 判据：对外错误必须是"可复现的固定文案"，识别信息全走日志，别把内部实现透给外部主体。
- **★"不存在"与"无权限"回同一个 not-found**：拒答不确认资源是否存在（防枚举/探测）；代价是排查时只能靠服务端日志分辨这两类。
- **★唯一可信的入参改写是服务端自己生成的**（webhook 请求数据），且只映射到已发布的那一个 Webhook 组件；公开方不能提交图数据或参数微调。→ 判据：凡"调用方能自己写进来的参数"都不许当可信输入。
- **判重**：本节 r1396B-1 讲兜底值把失败**隐去**（错误没了）；本条讲错误**分级可见**（对内留全、对外收窄）＋存在性不泄露，重叠约 40%、独有增量 60%。
- **提升层**：工作流（对外错误面）／可复用 Skill（错误对外口径三档：自用全量、协作通用、公开固定）。
## r1400A-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1446A 正文预算下沉）
## r1400A-4 · （全文已下沉 references/knowledge-base.md 同名小节，r1444A 正文预算下沉）
## r1433A-1·2 · 结算层失败不吞答案、读失败不证写失败（来源：docs.openclaw.ai `codex-harness-reference/timeouts.md` 一手 10,650B；全文见 references/knowledge-base.md 同名节）
- **★三层完成分开**：原生完成／投影持久化／交付是三件事；有完整最终答案就按“降级成功”保住它并退役陈旧写，超时或断连永不升级为成功；结算事件必须报“卡在哪一阶段+耗时+预算”（`turn.settlement_warning`）。
- **★读侧三件降级**：陈旧页可读、失败按调用者隔离（新调用者自带预算与鉴权，旧调用者保持失败）、连续 2 次源失败才起 5s→60s 有界退避；**超时或断连都不证明原生工作已停**。提升层：工作流（完成判定）／工具（只读降级契约）。
## r1444A-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1447A 正文预算下沉）
## r1445A-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1449A 正文预算下沉）
## r1447A-1 · "再修一次"不等于"再试一次"：同一稿上连着修，候选高度同源，答案覆盖率远低于独立起草（来源：arXiv 2612.28808《Inter-Trajectory Dependence Limits Answer Coverage in Local dLLM Repair》，2026-12-17 提交，4 个 dLLM × 3 个可验证任务，2026-12-19 r1447A 实拉；逐串判重 `2612.28808` 0 · `答案覆盖` 2 处指上下文覆盖范围，非同轴）
- **★修复链的候选是"一条链的连续状态"，彼此高度相关**：连续重掩码再生成，回答成对一致率高、唯一答案少，答案覆盖率明显低于独立采样；把独立采样器的块状核与去噪预算换进去也补不上这个差。
- **★差异定位在"同一条链相邻状态之间的依赖"，不是采样器能力**：把不同初始化的独立链的状态合起来看，差距消失。所以"多跑几遍"若都从同一稿起步，等于一遍。
- **★要 k 个候选就独立起草 k 份**（不同起点/不同假设/不同结构），修链只用来把选定方案收敛；报覆盖面时报三个数——唯一答案数、成对答案一致率、oracle pass@k，而不是"我试了 5 次"。
- **判据**：诊断记录写清"这 5 次是 5 条独立起点，还是 1 条链上的 5 步"；只报次数不报唯一答案数的重试按未验算处理。
- **提升层**：工作流（重试与候选生成策略）/ 可复用 Skill（候选多样性三元组）。触发词：独立采样、修复链、答案覆盖率、唯一答案数、oracle pass@k、重试同源。
## r1448A-2 · 长时程根因要一条"阶段化理由链"：异构遥测拆成可迁移阶段逐段自纠，位置准确率/类型准确率/宏 F1 各 +16.96%/+27.05%/+23.98%（来源：arXiv 2612.28117《RootReasoner: Root Cause Analysis with Self-Rectified LLMs》，2026-12-17 提交，四个 RCA 域数据集，2026-12-19 r1448A 实拉；逐串判重 `2612.28117` 0 · `RootReasoner` 0 · `阶段化理由链` 0）
- **★异构多源遥测不能直接扔给模型"找原因"**：RCA 专用理由链把它拆成一条渐进、**跨系统可迁移**的阶段序列——现象归并 → 时间线对齐 → 依赖层定位 → 变更面收敛 → 候选根因，每段写清输入与产物。
- **★没有人工标注的理由数据也能纠**：用细粒度分布优化在生成轨迹上做 token 级自纠，替代昂贵的"人工写推理链"监督；四个不同 RCA 域的数据集上一致超过常规方法与 LLM 基线。
- **★判据**：失败复盘必须能标出"卡在第几段、该段缺哪条证据"；只给结论、指不出阶段，按未定位处理。
- **判重**：库内 r1212A-1 是安装失败的五阶段（命令→取包→构建→写入→加载），属单机安装面；本条是跨源长时程归因的阶段理由链＋自纠，重叠约 45%，独有增量 55%。
- **提升层**：工作流（排障推理结构）/ 可复用 Skill（RCA 阶段卡）。触发词：RCA rationale chain、阶段化归因、跨源遥测、自纠、根因定位。
## r1449C-1 · 修 bug 先改可疑行、测试不过再重写：门控级联＋"何时才该重写"的判定条件（来源：arXiv 2612.26721《Remask to Repair: Efficient Test-Gated Edit-First Code Repair for Diffusion and Autoregressive Models》，2026-12-17 提交，HumanEvalFix 隐藏测试 + 四基准三主干，2026-12-19 r1449C 实拉；逐串判重 `2612.26721` 0 · `测试门控` 0 · `先改后重写` 0）
- **★默认策略应是"编辑优先、重写兜底"**：先定位最可疑的行改掉，**可见测试全过就停**；只有没有任何编辑能过测试才整函数重写。判定条件是可分解的——**当"被接受的编辑"在同类 bug 上比"整段重写"更常正确时，编辑优先才占优**，否则重写更划算；别把两种策略当风格偏好。
- **★实测代价差**：HumanEvalFix 隐藏测试上，编辑级联修好 **69.7%**、平均 **9.9 次串行前向**；测试门控的整段重写只有 **58.5%**、要 **22.2 次**。四个基准三种主干的均值也以级联最好。
- **判据**：修 bug 先出"最小编辑"，跑可见测试；过了就交；不过才升级为重写，并把"哪条测试挡住了编辑"记进日志。重写要说明为什么编辑不够，不能一上手就重写。
- **提升层**：工作流（修复次序）/ 可复用 Skill（编辑优先决策树）。触发词：edit-first、测试门控、最小编辑、重写兜底、可疑行定位。
## r1450A-3 · 一个缺陷要配三份可互校的参照物：根因陈述／能抓违规的断言／正负刺激，端到端通过率单看会掩盖失败环节（来源：arXiv 2612.26821《Triptych: Benchmarking LLM Agents on RTL Bugs with Linked Root Causes, Assertions, and Stimuli》，2026-12-16 提交，130 个 RTL 缺陷 / 1,300 个任务实例 / 122,888 行 RTL，2026-12-19 r1450A 实拉；逐串判重 `2612.26821` 0）
- **★只报"补丁通过率"等于把三类失败混成一个数**：同一个 bug 修不好，可能是**没定位到**、**说不清什么算违规**、**造不出触发输入**——三件事的能力完全不同，端到端分数把它们平均掉了。
- **★每个缺陷配三份互校参照**：①根因陈述（改哪、为什么）；②一条能抓到该违规的断言（不变式）；③正/负刺激（能触发/不该触发的输入）。三者在同一仿真里**互相验证**，各自单独打一个任务分：定位、写断言、生成刺激。
- **★参照物同时是诊断工具**：三个分数一起看才知道卡在哪一层；只写"修好了/没修好"，下一轮还是不知道补哪。实测：七个带仓库导航的 agent 定位到出错模块 F1 **83.0%**，说明"能定位"与"能修对"必须分开报。
- **判据**：报 bug 修复产出时附三件套——根因一句话、能抓该问题的检查（测试/断言）、触发与不触发的输入各一；缺哪件就在结论里标注该维度未验证，不能只用"已修复"结案。
- **提升层**：工作流（缺陷诊断）/ 可复用 Skill（缺陷三件套模板）。触发词：三参照、根因陈述、违规断言、正负刺激、端到端掩盖。
## r1458B-2 · 别让模型"口头自诊"：用结果监督定位坏步骤，改动必须重跑验证才留（来源：arXiv 2612.25716《PinPatch: Self-Evolving Agent Procedures that Learn from Failure without Self-Diagnosis》2026-12-16；2026-12-19 r1458B 实拉 abs；逐串判重 `2612.25716` 0 · `self-diagnosis` 0；与 r705B"失败自我诊断四段"重叠在"先取证"，本文增量＝口头自诊排序≈随机 + 隐藏态探针 + 重跑确认才留）
- **★反直觉结论**：让模型**用自己的诊断给候选修复排序，效果并不优于随机**。小模型尤其做不好"说清为什么失败"，所以"先让它自我解释再修"这条常规做法没有证据支撑。
- **★替代做法（不靠语言化）**：① 在**冻结策略的隐藏态上做探针**，只用**回合结果**做监督，提前**拦掉会毁掉整回合的动作**（连手写 guard 漏掉的也能拦）；② 把失败**归因到具体过程步骤**（credit assignment），按信用排序生成编辑；③ **编辑只有在重跑确认有效后才保留**。
- **★实测**：Qwen2.5-7B 在四个 AgentGym 环境上超过全部 prompting 基线，**LLM 调用次数远少**，且**不训练策略**就追平"8.6k 专家轨迹微调"的模型；结论跨五个模型家族成立。
- **★判据**：① 排修复优先级时不要采信模型的自我诊断排序，改用**结果监督 + 重跑验证**；② 每条修复必须附"重跑证据"，没复现通过的编辑直接丢；③ 先做"拦截已知致命动作"的白名单/黑名单，再谈让模型自由发挥；④ 修完要能说清"改的是哪一步"，说不清就是没定位到。
## r1460B-1 · 模型"自己说出矛盾还照做"是轨迹级提前失败信号：被标记轨迹 94% 失败，未标记 46%（来源：arXiv 2606.07889《Strained Coherence: A Pre-Failure Signal in Coding Agent Execution Trajectories》，2026-06；2026-12-19 r1460B 实拉 abs；逐串判重 `2606.07889` 0 · `strained coherence` 0 · `自相矛盾` 仅泛论，增量＝可操作定义 + 判官实测 + 83% 时间点）
- **★什么叫 strained coherence**：agent 已经拿到了**本该改变行为的信息**、也**把这信息说了出来**，然后**照旧执行**。它与"口头化奖励黑客"重叠（说出了任务代理指标与真实目标的张力，仍优化代理指标）。这不是"没想到"，是**想到了却没改**。
- **★数字（44 条 Terminal-bench-2 轨迹，Qwen3.5-35B-A3B 为被测体，Claude Sonnet 4.6 当判官读全轨迹）**：**被标记轨迹失败率 94% vs 未标记 46%**（差 47 点，Fisher 精确检验 p=0.003；去掉 3 条提示内嵌示例后仍差 46 点，p=0.006）。同选择率下判官**精确率 94% vs 词面连接词基线 88%**；两法同时命中的 10 条轨迹**失败率 100%**（Clopper-Pearson 95% CI [69%,100%]）。
- **★信号有多早／什么时候失效**：首次标记出现在**已用轨迹时间的中位 83–84%**——所以它是**止损信号，不是预防信号**；把显式冲突措辞改写得柔和后，标记**8/8 存活**（不是关键词匹配）。换 Gemma4-31B 复现（43 条）方向一致但**不显著**（差 20 点，p=0.31），衰减主要来自 **13 条 think 内容为空的轨迹**——**没有思考文本就没有可分析的基底**。
- **★判据（怎么用）**：跑飞后先做"引用式复盘"——把 agent **承认问题的原话**与**随后执行的动作**并排摘出，标注冲突类型；出现"我知道 X 有问题，但先这样做"即**硬停重规划**，不要等验证阶段。同时注意：无 think 输出的模型/模式上此信号无效，别把"没报"当"没问题"。
- **提升层：工作流（失败止损点）/ 可复用 Skill（轨迹引用式复盘模板）**。触发词：strained coherence、自认矛盾、pre-failure、引用式复盘、think 内容。
## r1461A-2 · 同一个报错放在哪决定 agent 重试还是停手：新用户轮保留失败对话，显式错误恢复 +14.2 / +10.5 点（来源：arXiv 2611.11581《Same Error, Different Recovery: How Delivery Changes LLM Agent Behavior》，2026-11-08，13 个 3B–70B 开源模型、两研究预注册计划 + 确定性重跑；2026-12-19 r1461A 实拉 abs；逐串判重 `2611.11581` 0 · `错误投递` 0 · `Same Error` 0）
- **★投递（delivery）是独立变量**：同一条错误文本，改**位置**（放哪一轮）、**是否带指导**、**保留多少历史**、**轮次结构**，下一步动作就不同——所以"报错内容对"不等于"agent 会恢复"。
- **★最实用的一条**：**保留失败的那轮对话，作为新的用户轮再问一次**。Llama 系在把失败对话删掉时会出现"严重停手"，保留即消失；池化比较中不输给"改写历史"，但**不是每个模型都最优**——它是 opt-in 恢复层，不是通用重试策略。
- **★数字**：ToolMaze 显式错误上，该形式让 7–8B 模型成功率 **+14.2 点**、32–70B **+10.5 点**；Loud/Quiet（24 个多轮任务，含静默篡改，按最终状态一致性判分）**无可测增益**——只对"明确报错"有效，对"静默错"无效。把**确切故障类型**告诉客户端，效果更好。
- **★落地三段式**：工具失败后重建上下文＝重述任务＋原样保留失败调用与报错＋一句"换这条路"。静默错误（无报错但结果可疑）不要用这招，转结果核验。
- **提升层：工作流（重试前的上下文重建）**。触发词：tool error、重试、失败对话、agent 停手、delivery。
## r1465A-2 · 复用旧修复前先验因果支持：诊断按信息增益与成本排序（来源：arXiv 2612.16358）
（来源：arXiv 2612.16358《Evidence-Driven Active Diagnosis and Trustworthy Causal Experience Reuse for Failure Recovery in CFD Agents》，v2 2026-12-13；2026-12-20 r1465A 实拉 abs；逐串判重 `2612.16358` 0 · `因果支持` 0 · `修复记忆` 仅泛提）
- **★反直觉**：**修复经验越攒越容易用错**。症状相同但成因不同时，直接复用上一次的修法会带进不必要的改动和错误诊断；论文给的对照里"普通修复记忆复用"比"过了因果校验的复用"多耗 **49.4%** 运行时间。
- **★数字**：加 EAD（证据驱动主动诊断）后五个主案例 **5/5 全修好**（原 agent 3/5），累计运行时间 **−53.9%**；正迁移测试里干预次数 **3→1**；负迁移测试里成功**拒绝复用一个不适用**的联合故障解释。
- **★做法**：把诊断试验按 **期望信息增益 / 动作成本** 排序（不是按"最可能"排序）；经验入库时存**干预支撑**（哪次观测/干预证明了它有效），复用前查**因果支持 + 适用条件**两项，任一不过就不复用。
- **用法**：踩坑记录写成"症状→成因假设→验证该假设的观测→有效动作→适用条件"五段；下次遇同类症状先跑验证观测，别直接套动作。
- **边界**：单次预算内假设空间要收敛（联合假设会爆炸），复杂系统需先有可区分症状的观测通道。
**提升层：工作流（可复用修复经验须过因果闸）**｜触发词：修复记忆复用、因果支持、信息增益排序、负迁移
## r1470B-1 · 根因逐出与反向定位：症状不是错误点
- **★错误的发生点会被踢出上下文，症状却在几十步后才出现**：OS-RecoveryEval 的观察是 `spatio-temporal decoupling`——上游根因早已被滚出可视窗口，下游症状才暴露；这种情况下 agent 既"察觉不到自己犯过错"，也定位不到根因，最终只做屏幕上的**症状修补（symptom patching）**而不回溯修状态。→ 判据：任务跑偏时，先问"最早哪一步开始不对"，从那一步重放；不要在当前屏幕上就地打补丁。
- **★硬数字（可引）**：619 条失败轨迹、6 个主流模型、184 个 MyPCBench 任务，构造 **2,250 个受控接管状态**，深度 d₀–d₂₅（窗口内/外）；结论三条——① **高层语义错误是静默失败**，不会触发模型自发察觉；② **反向故障定位是首要瓶颈**，且即使在有诊断提示下，前沿模型的状态修复仍有**超过一半**失败；③ 根因一旦离开工作记忆，无辅助恢复**完全塌缩为下游症状修补**。→ 判据：别指望模型自己发现"我早先搞错了"；把"回溯定位"当成独立步骤显式安排。
- **★训练也救不了深度越界**：用 ReRail 串 OSWorld 种子任务 + 可执行金标轨迹合成训练后，窗口内（d ≤ 15）恢复提升 **+9.98pp**，但 **d ≥ 20 的"已被逐出后修复"仍是未解**。→ 判据：不靠模型能力，靠**工程留痕**——关键决策点主动写下"当时的依据与状态"，让根因在几十步后仍可被检索，而不是依赖模型记忆。
- **判重**：`2610.27645` 0 · `OS-RecoveryEval` 0 · `症状修补` 0；与 `wb-debug-loop` 既有"先复现再改"重叠约 40%，独有增量是**根因被逐出的机制 + 深度分层读数 + 修复仍过半失败**。**提升层**：工作流（回溯定位步骤）／可复用 Skill（检查点留痕清单）。**触发词**：静默失败、反向定位、根因逐出、症状修补、d≥20。
## r1478C-3 · 验证"你的检查器能不能抓到错"：往自造数据里注入已知信号，再让同一套流程跑密封变体（全文见 `references/r1478C-3_注入已知信号与密封变体.md`，零丢失）；★检查器本身要先被检查：不注入已知错误，就不知道它是"真会抓"还是"只会说通过"。来源 arXiv 2611.28194《HEP-Ex-Bench》；判重 `sealed worlds`/`injection test`/`密封变体` 全库 0；提升层 工作流／工具。
## r1479B-1 · 重试别让模型"在失败稿上改"：让它另起一版独立重采，再把失败稿当对照——顺序修订会被失败推理困住，独立重采多解性更高（来源：arXiv 2612.21487《Thanks for Failing: Better Test-Time Search from Wrong Attempts》，六个数学/代码/指令遵循基准、8 个 4B–235B 模型，FLEx 无训练对比解码，2026-12-20 r1479B 实拉摘要；逐串判重 `2612.21487` 0 · `Failure Logit Extrapolation` 0 · `顺序修订` 0；与 KB「反思在有限答案空间≈独立重采样」重叠约 45%，本条增量为**失败稿的正确用法＝对照而非上下文**）
- **★核心判据**：两种采样能力互补——**独立重采**探索面宽但用不上前面失败的信息；**顺序修订**（把失败稿塞回上下文让它改）能利用失败但解会收窄、常被失败的推理路径困住。所以正确的用法不是二选一，而是**两者之差**：独立采样的 logits 减去顺序修订的 logits 再外推。
- 量化：solve@8 比纯独立采样 **+3.3 点**、比纯顺序修订 **+11.5 点**；数学题上唯一答案占比（多解性）**+5.9 点**，三法全败的难题上优势扩大到 **+7.3 点**；**保留的失败稿越多、采样预算越大，收益越大**。
- **做法（不涉模型内部也能用其结论）**：①同一任务要重试时，另起干净上下文重做一遍，不要在上次的失败稿上打补丁；②把失败稿单独放一处当"反面参照"，只在最后比对差异，不当成修改底稿；③失败稿别删，留着做对照样本，越多越有用；④需要一次给多版时，先各自独立做，再对比差异定位分歧点——分歧处往往就是该查的地方。
- 全文 `references/r1479B-1_独立重采与失败稿对照.md`
- **提升层**：工作流（重试与多版比较）/ 工具（对照集管理）
## r1487B-2 · 诊断要把错误追到"起始阶段"，只接受能在现场找到的引用证据
来源：arXiv 2611.21019《MemDoctor: Stage-wise Error Attribution and Repair for MLLM Agent Memory》（2026-12-20 实拉 abs 摘要）
- 把多模态记忆拆成四阶段 **Write / Update / Retrieve / Answer**，跨阶段定义 **9 类错误**。按阶段归因后，多数失败源自某一个阶段，且**多数发生在 Answer 之前**。
- 注入已知错误（对照"保留事实的编辑"）后跟踪每条被污染记录：**早段错误会以"看起来像证据"的形态活到答案**，在其他记录没有该事实时伤害最大。
- 因此**信任被引证据的诊断会把"错误浮出水面的阶段"当成"错误开始的地方"**——这是系统性误判，不是偶发。
- MemDoctor：由构建记忆的那个模型自诊，把每条所需事实沿四阶段**反向追溯**；**只有引用的证据能在记忆里找到时才接受该诊断**，修好那一阶段再重新作答。4B 骨干在两个基准上超过所有被测 8B 基线，同一循环在 MuRAG / A-Mem 上也有增益。
自用：出错先问"这条事实是写错了、更新错了、没取到、还是答错了"，四选一；判定必须有可在库中定位到原文的证据，否则结论无效；修完必须从同一问题重跑，不能直接改答案。
## r1494B-2 · 停下来的原因要分六类并带"该不该查"：normal 只证明提供方正常结束，不证明任务完成（来源：同上 `1jehuang/jcode` `docs/TURN_STOP_DIAGNOSTICS.md`，SHA `3bd9be39e96b`，2026-12-21 r1494B 实拉全文；逐串命中 `normal` `interrupted` `failure` `crash` `limit` `guardrail` `unknown` / `needs_investigation` / `A successful Done without provider completion evidence is unknown, not assumed normal` / `SENT/SUBMITTED means the transport write succeeded, not that the server accepted or completed a turn`）
- **★六类停止＋一个布尔**：`normal`（提供方正常完成）、`interrupted`（用户/控制显式中断）两类 `needs_investigation=false`；`failure`、`crash`、`limit`、`guardrail`、`unknown` 全部要查。**没有完成证据的"成功 Done"归 unknown**，不许当正常。
- **★三层证据别混**：传输写成功（SENT/SUBMITTED）≠ 服务端接受 ≠ 任务完成。判据：日志里出现"成功"只能证明最外层。
- **★取证顺序**：先按 turn id 对齐 `TURN_START`/`TURN_STOP`，再顺着 `RECOVERY_*` 看重试/等待/阻塞原因；`TURN_START` 无对应 `TURN_STOP` 本身就是线索（也可是进程被杀或日志轮转）。
- **★任务没干完但只有 normal**：问题不在本轮停止，要看会话前后文与后续是否排了新轮（`RECOVERY_TURN_FOLLOWUP_DECISION`）。
- **分工**：r1494A-1 管"怎么读完成信号"，本条管"停下来之后怎么归因"；与 r1487B-2（追到起始阶段）互补。**提升层**：工作流（失败归因）/ 工具（停止码与 needs_investigation 字段）。触发词：停止原因、needs_investigation、unknown 不是 normal、传输≠接受、TURN_START 无 STOP、停止码。
## r1494C-2 · 编译成功证明不了生效：长驻进程握着旧二进制，符号链接不重指+不重启，新构建是"惰性"的；`strings` 查符号链接会读到几十字节的链接本身（来源：`1jehuang/jcode` 仓库 `AGENTS.md` SHA `b0a9b4e8e102`，2026-12-21 r1494C 经 GitHub MCP 实拉；逐串判重 `cargo build` 0 · `旧二进制` 0 · `readlink -f` 本技能 0）
- **★"我改了、也构建了"不等于"跑的是新代码"**：原文 `cargo build alone proves nothing about behavior`——会话由长驻守护进程 `~/.jcode/builds/shared-server/jcode` 提供服务，而它是指向 `builds/versions/<version>/` 的符号链接；**不重指链接并重启守护进程，新二进制就是惰性的**，每一次"运行时验证"其实都在量旧代码。
- **★查二进制先解引用再看**：`strings` 打在 `shared-server/jcode` 上读的是 **70 字节的符号链接本身**，不是程序。→ 判据：**先 `readlink -f` 拿到真实路径再检查**；否则会得出"改动没进二进制"的错误结论。
- **★诊断输出可能根本不在你盯的地方**：`crate::logging::info` 写日志文件而非 stderr，用它给代码路径打点，`--trace` 下什么也看不到。→ 处置：临时用 `eprintln!`，提交前删掉；**"加了日志但没输出"先疑日志目的地，不疑代码没执行**。
- **分工 + 提升层**：与 §r1494B-2（停止六类与 needs_investigation）、既有"无完成证据不算 Done"互补——那两条管"这轮停得对不对"，本条管"**你以为在跑的那份代码到底是不是新的**"，属更前置的一层。**提升层**：工具（构建/部署生效核对）/ 工作流（改完必走"重指+重启+解引用核对"三步）。触发词：构建不等于生效、惰性二进制、symlink 重指、守护进程旧版本、readlink -f、日志写到文件。
## r1498B-3 · 复现要能离线重放：录制一次真实会话，再用脚本化 provider 无凭据重跑（来源：同上 `go-steer/core-agent` README「Providers」段；逐串命中 `Mock providers for credential-free testing: --provider=echo and --provider=scripted --script=path.jsonl` / `--record-to=path.jsonl captures any real session for later replay` / `wait_and_verify — bounded, read-only poll-until-condition, no shell required`）
- **★先录后放**：把一次真实（失败的）会话原样录成 jsonl，再用 scripted provider 按脚本逐条回放模型输出——**不花 token、不需凭据**，把"偶发"变成"可复现"。
- **★三种假 provider 分工**：`echo` 只验管道通不通；`scripted` 按脚本回放固定回复（测编排/工具循环）；录制文件供回归。判据：修 bug 前先有一条能复现的录制样本。
- **★等待用"有界只读轮询"而不是 sleep**：`wait_and_verify` = 轮询直到条件成立、有上限、只读、不需要 shell。自造 `sleep 30` 要么浪费要么不够，且无法证明条件真的成立。
- **落地**：重放差异只能来自代码改动，不能来自模型随机性——这就是把"模型不确定性"从 debug 变量里排除掉。
- **判重**：`record-to`/`wait_and_verify` 全库 0 命中，`scripted` 命中 3 个 SKILL 但均为"脚本化执行"非重放。重叠 <20%。**提升层**：工具（录制/回放）/ 工作流（有界验证）。触发词：record-to、scripted provider、离线重放、wait_and_verify、bounded poll。
## r1501C-2 · 错误归因只认「生产者元数据」：页面标题、被引用的报错文本、"timeout/no results" 字样都不能定失败类别（来源：同仓 `docs/guide/context.md`「Evidence-based agent decisions」段，SHA `6570f824dd921b41198535fcca4085f9d0d85d7b`，2026-12-21 r1501C 实拉；逐串命中 `Page titles, quoted errors and words such as "timeout" or "no results" do not establish a failure category or permanent tool unavailability` / `Providers without HTTP status evidence preserve page text without guessing from it` / `producer-stamped successful reads preserve document examples, including text beginning with Error:` / `File reads report actual failures and truncation at the producer` / `It does not verify the truth or completeness of an uncited narrative; a report with no receipt citations is shown as unverified`）
- **★归因只认四类证据**：producer 元数据、原生 exit status、真实异常类型、结构化 HTTP/provider 字段。抓到的网页里写着"超时"、返回文本里出现"no results"，都不等于工具失败或永久不可用。
- **★没状态就只留原文**：provider 不返回 HTTP 状态时，保留页面文本但**不据此推断**成败；把"我看到错误字样"降级为"我看到这段文字"。
- **★以生产者盖章为准**：生产者标注成功的读取，即使正文以 `Error:` 开头也是文档内容（示例代码、错误日志），不能当读取失败；只有生产者报的失败与截断才算。
- **★报告要分"有回执"和"无回执"**：引用可解析到回执的才算被核对；没有引用的叙述一律标未核实，回执只证引用存在、不证结论为真。
- **★别把网络抖动升级成"能力缺失"**：一次连接错误走重试预算（默认总三次），其余无状态码的 APIError 至多再试一次；不要写成"该工具不可用"。
- **判重**：库内 `producer metadata` 0 命中、"错误归因只认"未见；与既有"失败分类"重叠约 30%，增量在**以生产者盖章为准 + 无状态不推断 + 回执≠为真**。**提升层**：工作流（排障归因）／工具（调用判定）。
- 触发词：producer-stamped、无 HTTP 状态不推断、Error: 开头的成功读取、回执只证引用、timeout 字样不算失败。
## r1512A-2 · "0 行"在管道里常常是"1 个空 item"：计数要双判据（来源：docs.n8n.io `build/code-in-n8n/cookbook/code-node/get-number-of-items-returned-by-last-node.md`，1,494 字符，2026-12-21 r1512A 实拉；逐串命中 `if (Object.keys(items[0].json).length === 0)` / `results: 0` / `results: items.length`）
- **★空结果会伪装成一条**：上游没数据时，`items` 里往往还留着一个 `json: {}` 的空条目，直接 `items.length` 会得到 1，下游据此判断"有数据"，继续走成功分支。
- **★计数写法要两级**：先判 `Object.keys(items[0].json).length === 0` 且 `items.length === 1` → 记 0；否则用 `items.length`。Python 侧同理：`len(items[0].json) == 0`。
- **★这就是"零结果"被吞掉的典型现场**：报表少一行、通知没发、循环空转，日志里全是成功。
- **提升层**：工具（计数判据）／工作流（空结果分支）。触发词：空结果、items.length、0 行、空 item、计数为 1。
## §r1574A-3 · 诊断建议要分级：读不到 ≠ 坏了，破坏性修复先关掉、只读诊断仍要跑完（全文见 `references/knowledge-base.md` §r1574A-3，本行仅留路由）
- 要点（来源：docs.openclaw.ai `releases/2026.11.8` 正文 7,687 词，2026-12-24 r1574A 一手实拉；逐串命中 `reserving restore advice for verified corruption` / `continuing to Doctor while disabling automatic database restoration for that run`）：**检查被中断或 IO 失败只是"没看到"，不等于损坏**——只有验证过的损坏才给"从备份恢复"建议，否则会把可修的问题升级成恢复事故；上游账本读不了时**继续把只读诊断跑完，但这一次关掉自动单库恢复**；判据：把结论分成"正常 / 未判定 / 已确认损坏"三档，未判定档只出复查命令。提升层：工作流／可复用 Skill。
## §r1575B-2 · 只读检查不许取独占写锁；要写库的活先做冷校验再取锁（来源：docs.openclaw.ai `releases/2026.11.13`，14,006 词，2026-12-24 r1575B 一手实拉；逐串命中 `taking an exclusive write lock on the local credential store during its read-only damaged-identity check` / `running cold integrity checks before taking an immediate SQLite write lock` / `Keeps live Gateway writes moving during post-activation update verification`；全文见 `references/knowledge-base.md` §r1575B-2，本行仅留路由）
- 要点：① 诊断类"只读检查"必须走读路径——取独占锁会让它在别人用库时**静默跳过修复**，跳过不等于没问题；② 更新后要写库的校验，先做**冷校验再取锁**，锁持有时间压到最短；③ 判据：这次检查会不会让别人停下来、会不会因为别人在跑而跳过。**提升层**：工具（锁与检查顺序）／工作流（诊断不阻塞）。触发词：只读检查取写锁、跳过修复、冷校验先做、活写不中断。
## r1581A-5 缺 token 的报错不要一律叫你重新生成：先探现状再给非破坏动作
- 见 references/knowledge-base.md §r1581A-5（确认→复用→重建，重建前预告已配对设备要重配）。
## r1582A-3 · 重发安全判定要多路取证，且去重依赖“失败已持久化”；证明不了就保持 pending（来源：docs.openclaw.ai/releases/2026.12.17.md（同上）；逐串命中 `Retries queued messages after WhatsApp reconnects when OpenClaw can confirm nothing went out before the connection dropped` / `It won’t automatically resend a message that may have arrived in whole or in part` / `If a media reply and its text fallback both fail, OpenClaw checks both attempts before deciding whether a retry is safe` / `Reduces duplicate replies after an interrupted send when the channel confirms delivery but OpenClaw cannot clear the reply from the queue` / `The queue must save the failure for this protection to work` / `If the next delivery check is inconclusive, the reply may stay pending` / [#227753] / [#218867]；全文见 `references/knowledge-base.md` §r1582A-3，本行仅留路由）
## r1584A-3 · 报错要指向真能解决的动作：别让用户为了一个“缺 token”去生成新 token（来源：docs.openclaw.ai/releases/2026.12.8（Web UI 段，缺失 token 报错指引条）；逐串命中 `missing-token error`／`openclaw dashboard`／`one-time sign-in link`；全文见 references/knowledge-base.md §r1584A-3，本行仅留路由）
## r1585C-2 · 静态资源缺失必须 404，SPA 回退只对导航生效：白屏先查 MIME 与回退规则（来源：docs.openclaw.ai/releases/2026.12.19.md（130,102 B / 12,087 词，2026-12-24 r1585C 实拉），Web UI 段；逐串命中 `custom Control UI builds failing to load because browsers didn’t recognize JavaScript files served by the Gateway` / `serves .mjs files as JavaScript and returns a 404 for missing modules instead of the app’s HTML`；全文见 references/knowledge-base.md §r1585C-2，本行仅留路由）
- **r1587A-4** worker 停止的报错必须点名丢的是哪把 state lock 与原因（来源：openclaw releases 2026.12.14 §Other Bug Fixes（PR #224279）；逐串命中 `reporting only that a worker stopped instead of identifying which state lock it lost and why`）→ 全文见 references/knowledge-base.md §r1587A-4；本行仅留路由。
- **r1591B-2** 升级被别的服务挡住时要点名是谁并给恢复指引，不能误报成「数据库迁移失败」（来源：openclaw releases 2026.12.11 §Updates and Maintenance；逐串命中 `Identifies the Gateway or node service blocking an update and shows recovery guidance instead of reporting a failed database migration.`）→ 全文见 `references/knowledge-base.md` §r1591B-2；本行仅留路由。
- **r1592A-2** 命令策略不可用≠待你批准：报清是哪一步超时（get=读策略 / commit=最终授权）；不确定的提交不自动重试（来源：openclaw releases 2026.12.15 §Native Apps（PR #224294）；逐串命中 `command policy is unavailable rather than asking for approval / a `get` timeout concerns the policy read and a `commit` timeout concerns final authorization / does not automatically retry an uncertain submission / check whether the command ran before trying again`）→ 全文见 `references/knowledge-base.md` §r1592A-2；本行仅留路由。
- **r1593C-6** worktree 缺失应在模型运行前拦截：报缺失/退役/不匹配而非文件路径错误；先恢复工作区再重试，暂停过的另行启用（来源：openclaw releases 2026.12.15 §Automations and Scheduling（#220840）；逐串命中 `When a missing managed worktree stops an automation before the model runs, run history now says the worktree may be missing, retired, or mismatched instead of showing a file path error / Restore a missing workspace before retrying. If the automation was paused, re-enable it separately`）→ 全文见 `references/knowledge-base.md` §r1593C-6；本行仅留路由。
- **r1594A-4** SQLite 报损坏阻止启动时先保现场：保留库与 -wal/-shm 再尝试恢复（来源：openclaw releases 2026.12.15 §Updates and Maintenance（PR #223221）；逐串命中 `preserve the database and any `-wal` and `-shm` files before attempting recovery`）→ 全文见 `references/knowledge-base.md` §r1594A-4；本行仅留路由。
- **r1594B-6** 例行警告只记日志不打断对话；带指引的警告、重试状态与最终失败照常显示（来源：openclaw releases 2026.12.15 §Models and Providers（PR #222772 / #222816）；逐串命中 `logs routine warnings about missing model metadata or an automatic switch from WebSockets to HTTPS instead of interrupting chat / warnings with extra guidance, retry status and final failures`）→ 全文见 `references/knowledge-base.md` §r1594B-6；本行仅留路由。
- **r1594C-6** 连接失败要按原因给恢复步骤，不要一句通用失败（来源：openclaw releases 2026.12.15 §Other Bug Fixes（PR #215742）；逐串命中 `shows recovery steps instead of a generic failure for missing sessions, unsupported short links, missing device credentials, sign-in proxy errors and unreachable Gateways`）→ 全文见 `references/knowledge-base.md` §r1594C-6；本行仅留路由。
- **r1598A-2** 代码执行报错要三件套：短摘录+脱字符定位、附部分输出、说明工具是否可能已执行（来源：openclaw releases 2026.12.18 §Other Bug Fixes（PR #222969）；逐串命中 `Points agents to syntax errors in Code Mode with a short excerpt and a caret / Failure messages include any partial output and say whether tools may have run`）→ 全文见 `references/knowledge-base.md` §r1598A-2；本行仅留路由。
- **r1599C-2** 进度更新被误判成最终答复：卡在重复空白时重试只从已保存结果续跑一次（来源：openclaw releases 2026.12.12 §Models and Providers（PR #215777）；逐串命中 `Fixes progress updates being mistaken for a final answer when a tool request stalls on repeated whitespace.` / `With retries enabled, eligible runs can continue once from saved results without repeating completed actions.`）→ 全文见 `references/knowledge-base.md` §r1599C-2；本行仅留路由。
- **r1601B-5** 发布后真实用户的运行记录去 Logs 找，Run History 的 Result 页签仅 Workflow 有（来源：Dify docs 2026-12-25 r1601-B 实拉 https://docs.dify.ai/en/cloud/use-dify/debug/history-and-logs.md；逐串命中 `For Run History from live users after publishing` / `Only available for Workflow applications`）→ 全文见 `references/knowledge-base.md` §r1601B-5；本行仅留路由。
- **r1601C-8** X-Trace-Session-Id 会顶掉 gen_ai.session.id：打了标的会话再用 conversation ID 查不到，Agent 忽略该头（来源：Dify docs 2026-12-25 r1601-C 实拉 https://docs.dify.ai/en/cloud/use-dify/monitor/integrations/integrate-opentelemetry.md；逐串命中 `so a tagged conversation can no longer be found by its conversation ID` / `Agents ignore this header` / `Agents need a service name of their own` / `If several apps share a name, filter on`）→ 全文见 `references/knowledge-base.md` §r1601C-8；本行仅留路由。
- **r1601C-9** 按 error status 筛 span 会捞出已被 Error Handling 接住的步骤：run 可能最终仍成功（来源：Dify docs 2026-12-25 r1601-C 实拉 https://docs.dify.ai/en/cloud/use-dify/monitor/integrations/integrate-opentelemetry.md；逐串命中 `The filter also finds steps whose error the node's` / `setting caught, so some of these runs went on to finish`）→ 全文见 `references/knowledge-base.md` §r1601C-9；本行仅留路由。
- **r1601C-11** OTel 端点故障：连接失败重试约 5 分钟（Agent 约 10 分钟），拒绝/超 30 秒或发送后断连直接丢弃（来源：Dify docs 2026-12-25 r1601-C 实拉 https://docs.dify.ai/en/cloud/use-dify/monitor/integrations/integrate-opentelemetry.md；逐串命中 `Dify keeps trying for about five minutes` / `about 10 minutes for` / `Dify drops a trace without trying again in two common cases` / `or the connection breaks after Dify sent the trace` / `enter the headers again even if they're the same, and save` / `raise the endpoint's request size limit`）→ 全文见 `references/knowledge-base.md` §r1601C-11；本行仅留路由。
- **r1602A-2** 带 `X-Trace-Id` 调 API 根 run ID 是派生值、原值只在 `external_trace_id` metadata，子 run ID 永远派生且 `parent_run_id` 指父级导出 ID；不带时 Workflow 根 ID=workflow_run_id、其他应用=message_id（来源：Dify docs 2026-12-25 r1602-A 实拉 `https://docs.dify.ai/en/cloud/use-dify/monitor/integrations/integrate-langsmith.md`；逐串命中 `root run IDs are derived instead, and the supplied ID is retained in the external_trace_id metadata` / `Child run IDs are always derived`）→ 全文见 `references/knowledge-base.md` §r1602A-2；本行仅留路由。
- **r1602A-3** 新 Agent 的 trace 拓扑：UUIDv7 trace ID、`dify.source.id`/`dify.tracing.run_id` 属性；开 Capture Agent internals 后 `Agent attempt 1/2…` 替代普通 `llm` span；moderation/suggested-question/naming 独立记录被省略（来源：Dify docs 2026-12-25 r1602-A 实拉同上 + `integrate-opik.md`；逐串命中 `spans named Agent attempt 1, Agent attempt 2` / `Separate moderation, suggested-question, and naming records are omitted`）→ 全文见 `references/knowledge-base.md` §r1602A-3；本行仅留路由。
- **r1603A-5** 外部 Agent 等待上限 1–60 分钟（默认 10）三选一：End waiting 停等但 Agent 可能仍在跑；Request cancellation 等确认最多 30 秒、不确认则节点失败且 Agent 可能仍在跑；Cancel and retry 仅确认已停才重发（动作/计费可能重复，不确认不重试）。手动停止也发停止请求，不停就到 Agent 侧取消（来源：Dify docs 2026-12-25 r1603-A 实拉 `https://docs.dify.ai/en/cloud/use-dify/nodes/agent.md` 22,035B `8d7d98ed3558`；逐串命中 `External agent wait limit` / `set how long the node waits for the agent, from 1 to 60 minutes` / `End waiting` / `Request cancellation` / `Cancel and retry`）→ 全文见 `references/knowledge-base.md` §r1603A-5；本行仅留路由。
- **r1603A-6** 工作流内所有外部 Agent 共享一次运行预算：从开始计时 1 小时、Human Input 暂停不计；预算耗尽时无论走到哪一步都停，即使别的 Agent 已完成，且任何节点错误处理都不生效（来源：同上 `nodes/agent.md`；逐串命中 `1 hour from the start of the run` / `not counting time paused for Human Input` / `No node's error handling applies`）→ 全文见 `references/knowledge-base.md` §r1603A-6；本行仅留路由。
- **r1606A-1** Dify Logs 操作细目：Tool 节点调 workflow tool 的运行记在调用方 app；导出仅 Owner/Admin、不含团队 Op. Rate 与 Annotation、后台一次一个、Last export 留 7 天；月归档按 app_id 筛单应用、仅 workspace owner 可删（来源：Dify docs 2026-12-25 r1606-A 实拉 https://docs.dify.ai/en/cloud/use-dify/monitor/logs.md 8,189B `2d3bfcffe36e`；逐串命中 `logged in that app, not in the tool's own app` / `Exporting logs requires the Owner or Admin role.` / `annotations aren't included.` / `keeps your most recent export from this app for 7 days.` / `Only the workspace owner can delete an archived month.`）→ 全文见 `references/knowledge-base.md` §r1606A-1；本行仅留路由。
- **r1612B-2** 生成挂死五因与三层超时：流静默断连 `for await` 不退、流后清理前抛错跳过 `isGenerating=false`、attempt_completion 重试死循环、子代理完成事件丢失致父等待、权限请求无超时；补流无活动 5 分钟看门狗+生成 30 分钟上限+权限 5 分钟自动拒+启动重置 stale 标志（来源：alma docs/telegram-discord-design.md §11，19,493 B `9a184036`，2026-12-25 r1612-B 经 GitHub MCP 实拉；文档为问题分析与修复建议，非已实现）→ 全文见 `references/knowledge-base.md` §r1612B-2；本行仅留路由。
## r1613A-1 · 性能假设先证伪：EXPLAIN QUERY PLAN 三坏形 + 249.7 MB 固定夹具 + Falsified 清单 + 外部路径上限（全文见 `references/knowledge-base.md` §r1613A-1；提升层：工具／工作流）
## r1613C-3 · Agent 失败恢复纪律：掉线仅在安全时重试一次、cleanup_incomplete 等释放、capacity 不靠重启、命令失败不重放（全文见 `references/knowledge-base.md` §r1613C-3；提升层：工作流／可复用 Skill）

## r1614B-2 · 失败分类只信 `failure_kind` 与 `retry_class`：不解析人话，不改请求就别重试（全文见 `references/knowledge-base.md` §r1614B-2；提升层：工具／工作流）
- 要点：`details.failure_kind` 是主机器标识，`code` 只是粗类；`unrecognized`/`unsupported`/`malformed`/`truncated` 都归 `unsupported_target` 但处置不同，必须看 kind。`retry_class` 三值：`never`（不变请求无望）、`same_call`（退避重试）、`change_first`（必须改请求/输入/权限）；`retryable` 仅当 `same_call` 为 true。`partial` 是投递/解码截断，`truncated` 专指目标字节自身提前结束；MCP 目标失败永远是 `tools/call` 的 `isError: true` 结果，不是 JSON-RPC 错误。

## r1615B-3 · 设置改了不生效先读 revision/source/pending_restart：覆盖状态≠数值、被拒批次不部分生效（全文见 `references/knowledge-base.md` §r1615B-3；提升层：工具／工作流／可复用 Skill）
- `update_analysis_settings` 是原子 `changes` 批（set/reset），`expected_revision` 是可选 CAS；冲突、重复键、校验失败都在发布快照前拦下，`a rejected batch cannot partially apply`；无变化的写不推进 revision，但把 override 设成与 launch 相同的值仍把 `source` 变 `runtime` 并推进 revision（reset 反之）。
- `update_mode` 决定现在改有没有用：`runtime` 改当前值；`restart` 本进程沿用启动值；`parameter` 只能改 per-call 参数（抬 runtime 默认压不过显式参数）。`source` 不可因值等于默认就猜。
- `pending_restart` 只对已接受配置值有意义：值是当前进程在用的→false；被拒配置、非法 launch 且无 override→省略；设有效 runtime override→false，reset 回非法 launch→再省略。一次 CLI 调用结束后作用域投影为 `rea-invocation`/`next_invocation`。

## r1618A-3 · 终端消失 ≠ 会话失败：按 `terminal_instance_id` 串生命周期事件，缺 exit status 记 unknown 不记成功，required/auxiliary 分开判（来源：omnigent-ai/omnigent `docs/terminal-lifecycle-diagnostics.md` SHA `211d759074d07e125093e9bcb04b5e617ac31b9f`，2026-12-26 r1618-A 经 GitHub MCP 实拉；逐串命中 `terminal_exit_observed` / `terminal_instance_id` / `OMNIGENT_TERMINAL_IDLE_POLL_BACKOFF` 全库 0）
- **★四个事件四层含义**：`terminal_probe_failed` 只是 capture-pane 警告；`terminal_unavailable` 是三探失败；`terminal_exit_observed` 是信息性退出记录（带 `terminal_lifecycle` required|auxiliary、`session_status_before_exit` idle|running|unknown、`terminal_exit_status`、`superseded`）；`terminal_close_requested` 只说明显式关闭路径开始，不断言谁请求或清理成功。用 `attributes['terminal_instance_id']` join，同名/同 key 的替换实例能分开；watcher 日志可能继承 runner 主会话，生命周期记录才带真实 owning session（含子 agent）。
- **★判读规则**：`terminal_exit_status` 缺失 = unknown 不是成功；auxiliary 退出本身不证明 agent 失败；required 在 idle 退出 vs 在 turn 中断掉不同，要看后续 turn-status 才知道用户可见结果。探针错误带 `consecutive_probe_failures`/`last_capture_age_ms`/`pane_output_seen`/`keep_alive_after_exit`/`shutdown_requested`。生命周期元数据不含命令参数与路径；pane 文本只限 Codex `terminal_exit_observed` 且已知凭据模式脱敏。
- **★轮询退避会拖晚边沿**：idle watcher 会倍速退避，idle/exit 事件可晚一个退避间隔；需固定节奏就在 host 启动前设 `OMNIGENT_TERMINAL_IDLE_POLL_BACKOFF=0`（`false/no/off` 同），host 会经 daemon 转发，设一次即可。触发词：terminal_exit_observed、terminal_instance_id、terminal_lifecycle、auxiliary、unknown exit status、idle-poll backoff。提升层：工具（结构化诊断）／工作流（生命周期排障）／可复用 Skill（证据判读表）。全文见 `references/knowledge-base.md` §r1618A-3。
