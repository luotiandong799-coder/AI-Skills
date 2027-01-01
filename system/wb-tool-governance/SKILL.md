---
name: wb-tool-governance
description: 设计工具调用执行管线（pre/post-execute）：守卫单调只降不升、一次性放行、参数不可改写与结果替换机密边界。适用：自研工具/钩子/审批链或排查「插件打架致拦截失效」。不适用：写通用代码规范（转 rule-gate-authoring）或单技能发布（转 skill-hardline-and-curator）。
version: 1.24.0
agent_created: true
module: EI
modules: EI,TI
---
# wb-tool-governance（工具调用执行管线治理）
**核心判断：拦截体系的可靠性不在"谁拦得狠"，而在管线的阶段顺序与每种决策的权限方向——放行可以是默认，拒绝必须不可撤销，改写参数必须有唯一权威。**
来源：`deepseek-ai/deepseek-harness`·`docs/subsystems/tools.md`（SHA `e09822597394d784db4dbcff4f258d3d3477d7ed`，2026-12-13 r1305A 经 GitHub MCP 实拉；逐串命中 `Its return type deliberately has no allow result` / `only 'allowed-once' proceeds` / `Arguments cannot be rewritten because history, audit, UI, and execution must agree` / `must be total and must not throw`）。本条只取管线的判据与权限方向，不搬其字段清单。
## r1305A-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1453A 正文预算下沉）
## r1305A-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1458B-3 正文预算下沉）
## r1305A-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1460C-2 正文预算下沉）
## r1305A-4 · （全文已下沉 references/knowledge-base.md 同名小节，预算下沉）
## r1305B-3 · 根被卸载后仍保持选中并"大声失败"，绝不静默回退到别的根
（全文已下沉 references/knowledge-base.md 同名小节）
## r1305B-4 · 每个模型步在请求前冻结工具清单：本步之后才出现的工具一律 UNKNOWN_TOOL
（全文已下沉 references/knowledge-base.md 同名小节）
## r1305C-1 · （全文已下沉 references/knowledge-base.md 同名小节）
## r1305C-2 · 超时是宿主元数据、永不发给模型；声明超时等于承诺"能响应取消"
- **★超时预算不写进模型可见 schema**：它由执行管线的包装层实施（超时策略包在 `tools/execute` 外面），模型看不到也不需要看到。
- **★声明超时是一项契约，不是一句配置**：声明即断言"这个工具会把取消信号转发给一个能收敛的实现"——信号中止后工作要能真正静止。→ 判据：**没有取消传播能力的工具不许挂超时**，否则超时只是让调用方提前放弃、后台上还在跑。
- **★取消结果的错误身份由"工具体到底有没有启动"决定**：启动前中止与启动后中止给不同错误码，便于区分"没花时间"和"跑了半截"。
- **落地**：自建工具时，要么不设超时，要么把 signal 一路传到底、并在中止点做清理；状态里记"是否已启动"，让失败可归因。
- **提升层**：工具（超时与取消传播）／工作流（长任务可中止）。触发词：timeoutMs never sent、host-only metadata、cooperative cancellation、ABORTED_BEFORE_DISPATCH。
## r1305C-3 · 并发安全要"明确选择加入"，默认独占；加入者不得改父状态
- **★只有返回 `true` 才算并发安全**：省略、抛异常、返回非 `true`、参数校验失败——**一律按独占处理**。→ 判据：**并发是白名单式的显式声明，默认安全的是"不并发"**。
- **★选择加入就要背三条义务**：不得修改父级持有的状态；共享状态必须能承受并发派发；记录写入类的竞态只在"可交换"或"失败关闭"时允许。
- **★调度按声明形成屏障**：独占调用单独运行并构成顺序屏障，并发调用才进入滚动池并行。
- **落地**：给工具打并发标记时按"是否读写共享状态"逐条判断；只读/纯计算才标并发安全，写文件、改配置、发消息默认独占。
- **提升层**：工具（并发标记）／工作流（批次调度）。触发词：isConcurrencySafe、opt-in only true、exclusive barrier、parent-owned state。
## r1305C-4 · 上下文要"挂在自己的结果上"延迟交付；结束回合只能由权威成功转达
- **★别在调用未结束时往会话里注入**：需要补充上下文的工具，把上下文挂到**本次执行的结果**上，由循环在 `tool/result` 之后再追加；这样外层调用还没返回时，会话不会先被塞进半成品信息。
- **★复合工具代收子调用的上下文，只有权威的子成功才能替父结束回合**：`concludeTurn` 标记只存在于成功结果，复合工具转发它时与转发上下文一样——**必须来自嵌套的权威成功**，不能自己造。
- **★上下文按调用顺序发出，各自保留来源与元数据**：不合并、不覆盖，便于回放时看清"哪条信息从哪来"。
- **落地**：写"补充说明/后续指令"类工具时延迟交付；写聚合工具时，把"结束回合"当成需要转发的凭据，不是自己的权限。
- **提升层**：工具（结果附带上下文）／工作流（回合结束权归属）。触发词：deferContext、after tool/result、concludeTurn forwarding、authoritative nested success。
## r1307A-1 · 工具面是"每次调用都整批重发"的窄腰：新核心工具有硬门槛，工具面/schema 变更要连带渲染快照（来源：GitHub `NousResearch/hermes-agent`·`AGENTS.md`，SHA `39b574ffeaec19424d348a73d7ec6d9d9a4509e5`，2026-12-14 r1307A 经 GitHub MCP 实拉；逐串命中 `Every model tool is sent on every API call, so the bar for a new *core* tool is high` / `The core is a narrow waist; capability lives at the edges` / `check_fn answers reachability/opt-in, never per-session surface` / `fails tests/ci/test_prompt_surface.py until scripts/ci/prompt_surface.py render is committed with it`；全库 `prompt_surface` 0 / `提示面快照` 0）
- **★工具面的成本模型是"每次 API 调用全量重发"，不是"用到才付"**：所有模型可见工具在每一轮都进请求体，所以工具面每加一项都在给**所有**会话加固定前缀成本。→ 判据：**加核心工具的门槛不是"有用"，而是"基础性 + 广泛有用 + 不这么加就到不了"**，三条齐了才进核心面；其余一律走边缘（CLI 命令 + 技能、服务门控工具、插件）。
- **★"服务门控"只回答可达性与是否加入，绝不按会话改工具面**：`check_fn` 的语义是"这个能力此刻可达吗/用户 opt-in 了吗"，**不是"这轮少发几个工具"**。→ 判据：**只要有"按会话裁剪工具面"的路径，工具面就不再可预测、前缀缓存也被打断**；工具集合要在一会话内稳定，变的只能是"能不能用"。
- **★提示面变更必须连带可 diff 的渲染快照**：改动股票 system prompt 或 `tools[]` 时，必须同 PR 提交 `render` 出来的快照产物，否则 CI 直接红；快照文件本身的合并还要走更高一级审批。→ 判据：**"提示面改了什么"不能靠口头说明或读 diff 脑补，要有一份能机器比对的前后渲染件**——技能正文、工具描述、schema 同属提示面。
- **★落地到自己的技能库**：新增/改写技能时，同步在 `references/` 留一份"提示面片段"（description + 触发词 + 关键约束），改技能即改该片段；工具/宿主侧则对 system prompt 与工具表做一次快照，纳入交付前检查。
- **提升层**：工具（工具面成本模型与门控语义）／可复用 Skill（提示面快照门：改提示必交渲染件）。触发词：narrow waist、every model tool sent every call、core tool bar、check_fn reachability、never per-session surface、prompt surface snapshot、提示面快照、渲染快照。
## r1309A-2 · 工具授权按"单个动作"切、不按"整个应用"切（全文见 references/knowledge-base.md）
## r1309B-1 · 审批卡上的"依据"不会自己出现：平台只给工具名与参数（全文见 references/knowledge-base.md）
## r1309B-3 · 一条 deny 挡住的集合取决于"你写的是哪一种名字（全文见 references/knowledge-base.md）
## r1309C-3 · 守卫要按两轴评（漏放 + 误报），且"会问"在无人值守时等于放行（全文见 references/knowledge-base.md）
## r1312A-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1452 正文预算下沉）
## r1314C-3 · 生成类 CLI 的交付阶段契约：验证失败返回"机器可读修复回执（全文见 references/knowledge-base.md）
## r1315A-2 · 门禁红了只许改被指名的对象：放宽扫描、删掉失败段都是拆门禁（全文见 references/knowledge-base.md）
## r1316A-1 · 调用者只从调用上下文读、资源要逐个点名：`@Remote（全文见 references/knowledge-base.md）
## r1316B-2 · 三条数据通路按路径分流审查档位：外发面严、可观测面轻、实例库免审（全文见 references/knowledge-base.md）
## r1317A-1 · 已下沉 references/knowledge-base.md（全文见 references/knowledge-base.md）
## r1317C-3 · 工具的"可见面"和"已知面"是两套：校验拼写用全集，判可用用当次可见集（全文见 references/knowledge-base.md）
## r1318A-1 · 截断与中断的同一个“保留刀”：内容与元数据同删，可疑调用绝不落地（全文见 references/knowledge-base.md）
## r1318B-1 · 作用域例外必须登记：例外只给审计上下文，不给权限，也不改配置与正式记录（全文见 references/knowledge-base.md）
## r1319A-3 · 工具结果裁剪三条硬规：按码点切、替换只改 content 并前置影子计价（全文见 references/knowledge-base.md）
## r1319B-2 · 落盘句柄不透明：只回传句柄 + 检索提示，消费方不许解析路径也不许硬编码（全文见 references/knowledge-base.md）
## r1322B-2 · 已下沉（全文见 references/knowledge-base.md）
## r1323B-3 · 展示类记录：追加失败就停写这一条 run、日志保持"空或合法连续前缀（全文见 references/knowledge-base.md）
## r1324B-1 · 查询词永远当数据、游标绑定归一化后的完整请求（全文见 references/knowledge-base.md）
## r1324C-1 · 提及是结构化引用：id 权威、label 只做展示（全文见 references/knowledge-base.md）
## r1326A-2 · 后台任务准入先问"有没有控制面"：无人能收/能停就不许启动（全文见 references/knowledge-base.md）
## r1326B-2 · 后端选择 fail-fast：显式指定独占、末位兜底不探活（全文见 references/knowledge-base.md）
## r1328A-1 · MCP 工具名以 server 为命名空间：可见性由 scope 决定（全文见 references/knowledge-base.md）
## r1329A-1 · 配置面三种写入语义不能互换：update 合并 / replace 先归位继承值 / mutate 按路径（全文见 `references/knowledge-base.md` 同名节，r1481C 下沉）

## r1330A-1 · 权限预设=两个独立旋钮的打包，custom/auto（全文见 references/knowledge-base.md）
## r1330B-2 · 后台输出两个读者：readOutput 消费式增量不重投（全文见 references/knowledge-base.md）
## r1330C-2 · 外部投递先校验、脱离并冻结整份值，再分发给多条规则（全文见 references/knowledge-base.md）
## r1331A-2 · 进程结局只报 exit facts，等的是整个受管范围而不是顶层命令（全文见 references/knowledge-base.md）
## r1331B-1 · 目录不是模型可写的：只有宿主操作能搬，目录消失就回原项目而不是报错（全文见 references/knowledge-base.md）
## r1331C-3 · 出口脱敏只改副本、seam 自带零规则，抛异常扣单条且不触达主循环（全文见 references/knowledge-base.md）
## r1332A-1 · 会话「结束」是两个正交维度：send 为什么返回 ≠ 顶层 shell（全文见 references/knowledge-base.md）
## r1332A-3 · 会话发布有门槛：setup 成功才发布，清理失败保留而不替换取消原因（全文见 references/knowledge-base.md）
## r1332B-2 · 批量先全验后发布、拒绝不留半成品；引用是自校验的句柄而不是路径（全文见 references/knowledge-base.md）
## r1332C-3 · intent 只改呈现、不改协议：批准项按名字命名，绝不靠选项位置推断裁决（全文见 references/knowledge-base.md）
## r1332C-4 · 审批永远不许变成"可迟答"：一次定时化就把决定权交给了共享读者（全文见 references/knowledge-base.md）
## r1333A-1 · 读授权按"文件版本新鲜"发放，不按"读全了"发放（全文见 references/knowledge-base.md）
## r1333B-1 · 授权单位是"应用"不是"操作"：撤销不打断在用会话，重试只重问不补权（全文见 references/knowledge-base.md）
## r1333C-1 · 反馈写入是版本 CAS：no-op 也要对版本，冲突回传权威当前值（全文见 references/knowledge-base.md）
## r1334A-1 · 凭据只存引用不存值：每操作重解析是热更新机制，空值一律视为未配置（全文见 `references/knowledge-base.md` 同名节，r1481C 下沉）

## r1334A-2 · 两个键空间两套规则：记录不可分层，唯一写路径是加锁的读改写（全文见 references/knowledge-base.md）
## r1334A-3 · 授权一键一并发：第二个调用者被拒而非合并，settled（全文见 references/knowledge-base.md）
## r1345B-2 · 能力放置六级阶梯：先扩现成代码，新核心工具是最后一格（全文见 `references/r1345B-2_能力放置六级阶梯.md`，本行仅留路由）
## r1358A-3 · 审批类型必须端到端保留：exec 与 plugin 不得从 ID 反推（全文见 references/knowledge-base.md）
## r1358C · flow 暴露成 MCP 工具时的四个环境开关（全文见 references/knowledge-base.md）
## r1407A-2 · 启动级硬闸：读配置的人能改回去的限制不是闸门（全文见 `references/r1407A-2_启动级硬闸.md`，本行仅留路由）
## r1438B-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1452 正文预算下沉）

## r1452B-1 · 用 LLM 护栏抵审批额度，本质是选择"允许多少被拒请求被放行（全文见 references/knowledge-base.md）
## r1453A-1（全文见 references/knowledge-base.md）
## r1456C-2（全文见 references/knowledge-base.md）
## r1458B-3（全文见 references/knowledge-base.md）
## r1460C-2（全文见 references/knowledge-base.md）
## r1466A-2 · 审计要给可核对证据：verdict+触发词+来源，拦截后摘除重跑（全文见 references/knowledge-base.md）
## r1470C-1 · 任务级权限信封与事前事后双审（全文见 references/knowledge-base.md）
## r1471A-3 · 审批绑定运行指纹：漂移即拒与结构性缺席（全文见 references/knowledge-base.md）
## r1480A-2 · 工具描述按"生产失败目录"迭代：instrument→observe→di（全文见 references/knowledge-base.md）
## r1480B-2 · 工具 schema 里多一个"必填参数"就能让 agent（全文见 references/knowledge-base.md）
## r1481C-1 · 脱敏会把"串号错误"一起抹掉：用 `<EMAIL>` 全遮（全文见 references/knowledge-base.md）
## r1483B-1 · 技能里的自然语言规格不会自己生效：要编译成运行时监控（全文见 references/knowledge-base.md）
## r1486A-3 · 写路径也是权限边界：只做读隔离的共享记忆库（全文见 references/knowledge-base.md）
## r1487A-3 · 记忆包在生成前先量"方向性暴露"：相关性高不等于中立（全文见 references/knowledge-base.md）
## r1491A-1 · 凭据只管 API、大文件走一次性授权链接：令牌绝不能跟进上传通道（全文见 references/knowledge-base.md）
## r1491C-1 · 采集要旁路：不进被观测系统的名单、不改它的状态（全文见 references/knowledge-base.md）
## r1492A-3 · 托管端读不到你的文件、也装不了技能：发现与安装必须分权（全文见 references/knowledge-base.md）
## r1495A-3 · 目录工具只检索不排序，校验器必须自带免责四轴：结构合法不等于语义适配（全文见 references/knowledge-base.md）
## r1495C-2 · 容器校验要 fail-closed：九类畸形一律拒收（全文见 references/knowledge-base.md）
## r1496C-1 · 装第三方技能看两条正交轴：status 说"该怎么办"、risk（全文见 references/knowledge-base.md）
## r1498B-1 · 把"先计划后执行"做成门，不是写成叮嘱：要求模式下没记录计划就拒绝改数据的（全文见 references/knowledge-base.md）
## r1502B-1 · 权限"改了没生效"先问是哪一层把它关掉的：一条 explain（全文见 references/knowledge-base.md）
## r1511B-2 · 工具参数可以"半自动填充"：`$fromAI(key,...)` 里（全文见 references/knowledge-base.md）
## r1572A-4 · 通道自己也是一个"可写配置面"和一个"可冒用身份"（来源：docs.openclaw.ai `gateway/config-channels/workplace-chat`，1,071 词，2026-12-24 r1572A 一手实拉）→ 全文见 `references/knowledge-base.md` §r1572A-4。要点：`postAs: "user"` 以授权者身份发言并读取（凭据换 `userToken`，审计须标"发言主体是人"）；`joinIntro` 进放行频道读最多 100 条再播报；`configWrites` 默认 true＝聊天平台可改配置；覆盖优先级 频道>账号>全局；无回复线程时 `progress` 只出最终答案。**提升层**：工具（通道权限面清单）／可复用 Skill（通道即可写面）。触发词：postAs user、joinIntro、configWrites、频道级压账号级。
## r1573C-4 · 审批落在发起处、新发现对象默认待批、策略钩子须拿可信请求者身份（全文见 `references/knowledge-base.md` §r1573C-4，本行仅留路径）
## §r1576B-4 · 审批旁注只引导不改参数；参数披露按渠道分级（全文见 references/knowledge-base.md）
## §r1577A-2 · 审批要能读到"全文 + 不可见字符"，摘要与位移都能骗人（全文见 references/knowledge-base.md）
## r1580A-2 批准粒度：批准“程序”不等于批准它被包管理器拉起（全文见 references/knowledge-base.md）
## r1582B-5 · 审批前的命令解析必须引号感知：引号里的 `<<` 是文本，不是输入重定向（来源：docs.openclaw.ai/releases/2026.12.19.md（130,102 B / 12,087 词，2026-12-24 r1582B 一手实拉）；逐串命中 `Allowed commands also no longer trigger an extra prompt just because quoted text looks like shell input redirection` / `Quoted << text alone no longer triggers a prompt` / `Actual input redirection still follows the approval rules` / `Stops unattended Gateway commands from waiting for approval when the rules require an immediate refusal` / [#230674]；全文见 `references/knowledge-base.md` §r1582B-5，本行仅留路由）
## r1583A-4 · 名称和地址不构成信任：本地 MCP 叫 openclaw、地址是回环，也不能自动批准（来源：docs.openclaw.ai/releases/2026.12.14（Security and Privacy 段，Codex 本地 MCP 自动批准条）；逐串命中 `uses the name`／`local MCP server`／`automatically approving`；全文见 references/knowledge-base.md §r1583A-4，本行仅留路由）
## r1584C-3 · 共享 MCP 服务的限流不得传染成“工具面消失”：保留最后完整列表，恢复后按当前策略重滤（来源：docs.openclaw.ai/releases/2026.12.19（Plugins 段，MCP 工具分页限流隔离条 + 恢复后按当前限制过滤条）；逐串命中 `Stops a chat from requesting more pages of tools when another chat reaches the same MCP server’s rate limit`／`The last complete tool list stays available`／`offering a model tools that the chat now blocks`；全文见 references/knowledge-base.md §r1584C-3，本行仅留路由）

## r1613B-3 · 契约解析只报声明事实：不碰端点/外链/示例，未知 YAML 标签拒收，partial 不可升级，已附证据不被后哈希替换（全文见 `references/knowledge-base.md` §r1613B-3；提升层：工具／工作流）
## r1616A-2 · 启动探针策略语义：普通 DENY/ASK 不会阻止 agent 启动（全文见 references/knowledge-base.md）
## r1618B-3 · 直接文件访问的路线与授权：本机 socket→SSH→server（全文见 references/knowledge-base.md）

## CLI 工具命名空间读写前缀隔离与单向门护栏（合并自 gdrive/gmail 权限模型）

- **读写双命名空间前缀白名单**：封装供 Agent 调用的外部资源 CLI 时，将全部子命令显式收口在 `readonly <cmd>` 与 `mutate <cmd>` 两个顶层命名空间下——使沙箱策略可直接按 `readonly` 前缀自动放行全部只读操作，同时对任何 `mutate` 逐次或按资源范围弹窗鉴权；严禁跨命名空间偷挂写动作。
- **两道隐蔽单向门必核**：① 公开链接分享（如 `share --type anyone`）仅在用户逐字明确要求公开链接时才允许调用；② 将文件移出共享目录会**静默剥夺**原目录协作者的继承访问权且无告警输出，移动前必须先核查目标父目录权限边界。
