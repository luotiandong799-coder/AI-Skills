---
name: wb-debug-loop
description: 按「复现→最小化→假设→观测→修复→回归」纪律定位 bug、报错、性能回归、内存泄漏与静默失败根因。适用：崩溃/白屏/500/超时/卡顿/stack trace 排障。不适用：写码前需求规约（转 wb-spec-driven）或批量任务零省略执行（转 wb-execute-discipline）。
version: 1.472.0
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
## r1255C-2 · 性能优化只改"慢的那 5%"：按自时间排序、跨边界只一次、每 5（全文见 references/knowledge-base.md）
## r1282B-3 · 取证/审计类排障按"证据强度×成本"分三档：无 OS 级沙箱不得升档（全文见 references/knowledge-base.md）
## r1285C-1 · 认证失败要按「状态桶 + 稳定原因码」分诊：过期不等于要重新登录（全文见 references/knowledge-base.md）
## r1286B-2 · （全文已下沉至 references/knowledge-base.md 同名小节，r1479B）
## r1301C-3 · 遥测要自证：先写 2–4 个“值班会问的问题”，再人为制造一次故障（全文见 references/knowledge-base.md）
## r1307A-2 · 判 bug 之前先验两件事：断言与意图；"缺失"常是承重的（全文见 references/knowledge-base.md）
## r1307B-1 · 修复准入：七种"容错机器"一律拒绝，规模必须与错因成正比（全文见 references/knowledge-base.md）
## r1310B-2 · 验收前先把环境归零：不卸旧版、不清缓存，你测的是缓存里的旧包（全文见 references/knowledge-base.md）
## r1314C-2 · 缺陷类规则库的写法：一条规则 = 一个真实发过（或差点发版）的缺陷类 +（全文见 references/knowledge-base.md）
## r1315A-3 · 宿主会改写你的命令：跨平台语义陷阱与 EDR 静态评分（全文见 references/knowledge-base.md）
## r1317B-2 · 崩溃恢复是读者的事：持久层只交回物理有效前缀，补尾由恢复方在写所有权下做（全文见 references/knowledge-base.md）
## r1318B-3 · 超时只在“确实在等”的那段计时，自带超时与外部取消分开归因（全文见 references/knowledge-base.md）
## r1323B-1 · 拼写错误必须炸得很响：组合子重抛 fatal，`null（全文见 references/knowledge-base.md）
## r1326B-3 · 转换类失败先分四码再谈换后端：unsupported-format /（全文见 references/knowledge-base.md）
## r1328A-3 · MCP 失败码先答“结果是否已知”，列表刷新失败保留旧代际（全文见 references/knowledge-base.md）
## r1328B-1 · 拒绝≠故障：先用 runner 失败规则剥掉“命令根本没跑”（全文见 references/knowledge-base.md）
## r1329A-3 · （全文已下沉 references/knowledge-base.md 同名小节）
## r1329C-3 · 已发出的运行永不重放：取消与断线不回滚已完成副作用，进行中不换注册（全文见 references/knowledge-base.md）
## r1336B-3 · 错误合成三规则：主因保码、次因附言、无码降级聚合（全文见 references/knowledge-base.md）
## r1336B-4 · 只读查询才允许“换新进程重试一次”，条件是干净退出；路径相对化只认（全文见 references/knowledge-base.md）
## r1337A-1 · 失败是结果对象上的字段，异常通道只留给"调用方用错契约（全文见 references/knowledge-base.md）
## r1341C-1 · 插件五概念骨架：服务按 key 认领、依赖用 inject 声明（全文见 references/knowledge-base.md）
## r1341C-2 · 五种派发模式是事件公开契约：await 与否、顺序、有无返回值三轴定死（全文见 references/knowledge-base.md）
## r1341C-3 · waterfall 是 around-middleware：不调（全文见 references/knowledge-base.md）
## r1341C-4 · Loader 配置插值有明确作用域与时点：config 对插件上下文（全文见 references/knowledge-base.md）
## r1341C-5 · 能力按域归插件、拦截走事件、直调走方法；拆卸顺序靠“同一 effect（全文见 references/knowledge-base.md）
## r1345B-3 · 判"这是 bug"之前先证主张与意图：隔离常是设计、缺席可能承重（全文见 references/knowledge-base.md）
## r1346A-1 · 相位即文件：先给 bug 命名阶段，再决定改哪个文件（全文见 references/knowledge-base.md）
## r1347B-2 · 注册表发现是"副作用 + 幂等短路"：读之前要显式发现（全文见 references/knowledge-base.md）
## r1348C-4 · 写竞争的"短超时 + 预算 + 抖动"三件套（全文见 references/knowledge-base.md）
## r1349B-3 · 回合结束事件直接内联「失败四字段」，别让消费者去拼逐次错误（全文见 references/knowledge-base.md）
## r1349B-4 · 工具生命周期用四态观察值，blocked/cancelled 也必须发（全文见 references/knowledge-base.md）
## r1349C-1 · 「空转三连」是独立失败类 incomplete_response（全文见 references/knowledge-base.md）
## r1349C-5 · 中断即弃响应、并发工具按「原始调用顺序」回插、交互型工具强制串行（全文见 references/knowledge-base.md）
## r1350B-3 · 执行型中间件的四条失败语义：`next_call` 恰好一次、前抛继续（全文见 references/knowledge-base.md）
## r1350B-4 · 同因失败只报一次 WARNING 之后降 DEBUG（全文见 references/knowledge-base.md）
## r1352A-3 · 压缩失败冷却按失败类分梯：超时停摆 60→300→900 秒（全文见 references/knowledge-base.md）
## r1352A-4 · 反复停摆降到确定性摘要；持续过载三次后才允许有界丢中段（全文见 references/knowledge-base.md）
## r1352B-3 · 缺席检测必配显式状态；调度器要看两条年龄，不是一条（全文见 references/knowledge-base.md）
## r1352B-4 · 死亡归因按最强证据排序；证据过期一律报 unknown，不报 ok（全文见 references/knowledge-base.md）
## r1396B-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1447A 正文预算下沉）
## r1397A-4 · 错误细节按执行主体分档：自家人看堆栈、外人看固定文案（全文见 references/knowledge-base.md）
## r1400A-3 · （全文已下沉 references/knowledge-base.md 同名小节，r1446A 正文预算下沉）
## r1400A-4 · （全文已下沉 references/knowledge-base.md 同名小节，r1444A 正文预算下沉）
## r1433A-1·2 · 结算层失败不吞答案、读失败不证写失败（全文见 references/knowledge-base.md）
## r1444A-1 · （全文已下沉 references/knowledge-base.md 同名小节，r1447A 正文预算下沉）
## r1445A-2 · （全文已下沉 references/knowledge-base.md 同名小节，r1449A 正文预算下沉）
## r1447A-1 · "再修一次"不等于"再试一次"：同一稿上连着修，候选高度同源（全文见 references/knowledge-base.md）
## r1448A-2 · 长时程根因要一条"阶段化理由链"：异构遥测拆成可迁移阶段逐段自纠（全文见 references/knowledge-base.md）
## r1449C-1 · 修 bug 先改可疑行、测试不过再重写：门控级联＋"何时才该重写"的判定条（全文见 references/knowledge-base.md）
## r1450A-3 · 一个缺陷要配三份可互校的参照物：根因陈述／能抓违规的断言／正负刺激（全文见 references/knowledge-base.md）
## r1458B-2 · 别让模型"口头自诊"：用结果监督定位坏步骤，改动必须重跑验证才留（全文见 references/knowledge-base.md）
## r1460B-1 · 模型"自己说出矛盾还照做"是轨迹级提前失败信号：被标记轨迹 94% 失败（全文见 references/knowledge-base.md）
## r1461A-2 · 同一个报错放在哪决定 agent 重试还是停手：新用户轮保留失败对话（全文见 references/knowledge-base.md）
## r1465A-2 · 复用旧修复前先验因果支持：诊断按信息增益与成本排序（全文见 references/knowledge-base.md）
## r1470B-1 · 根因逐出与反向定位：症状不是错误点（全文见 references/knowledge-base.md）
## r1478C-3 · 验证"你的检查器能不能抓到错"：往自造数据里注入已知信号，再让同一套流程跑密封变体（全文见 `references/r1478C-3_注入已知信号与密封变体.md`，零丢失）；★检查器本身要先被检查：不注入已知错误，就不知道它是"真会抓"还是"只会说通过"。来源 arXiv 2611.28194《HEP-Ex-Bench》；判重 `sealed worlds`/`injection test`/`密封变体` 全库 0；提升层 工作流／工具。
## r1479B-1 · 重试别让模型"在失败稿上改"：让它另起一版独立重采（全文见 references/knowledge-base.md）
## r1487B-2 · 诊断要把错误追到"起始阶段"，只接受能在现场找到的引用证据（全文见 references/knowledge-base.md）
## r1494B-2 · 停下来的原因要分六类并带"该不该查"：normal 只证明提供方正常结束（全文见 references/knowledge-base.md）
## r1494C-2 · 编译成功证明不了生效：长驻进程握着旧二进制，符号链接不重指+不重启（全文见 references/knowledge-base.md）
## r1498B-3 · 复现要能离线重放：录制一次真实会话，再用脚本化 provider（全文见 references/knowledge-base.md）
## r1501C-2 · 错误归因只认「生产者元数据」：页面标题、被引用的报错文本（全文见 references/knowledge-base.md）
## r1512A-2 · "0 行"在管道里常常是"1 个空 item"：计数要双判据（全文见 references/knowledge-base.md）
## §r1574A-3 · 诊断建议要分级：读不到 ≠ 坏了，破坏性修复先关掉、只读诊断仍要跑完（全文见 references/knowledge-base.md）
## §r1575B-2 · 只读检查不许取独占写锁；要写库的活先做冷校验再取锁（全文见 references/knowledge-base.md）
## r1581A-5 缺 token 的报错不要一律叫你重新生成：先探现状再给非破坏动作（全文见 references/knowledge-base.md）
## r1582A-3 · 重发安全判定要多路取证，且去重依赖“失败已持久化”；证明不了就保持 pending（来源：docs.openclaw.ai/releases/2026.12.17.md（同上）；逐串命中 `Retries queued messages after WhatsApp reconnects when OpenClaw can confirm nothing went out before the connection dropped` / `It won’t automatically resend a message that may have arrived in whole or in part` / `If a media reply and its text fallback both fail, OpenClaw checks both attempts before deciding whether a retry is safe` / `Reduces duplicate replies after an interrupted send when the channel confirms delivery but OpenClaw cannot clear the reply from the queue` / `The queue must save the failure for this protection to work` / `If the next delivery check is inconclusive, the reply may stay pending` / [#227753] / [#218867]；全文见 `references/knowledge-base.md` §r1582A-3，本行仅留路由）
## r1584A-3 · 报错要指向真能解决的动作：别让用户为了一个“缺 token”去生成新 token（来源：docs.openclaw.ai/releases/2026.12.8（Web UI 段，缺失 token 报错指引条）；逐串命中 `missing-token error`／`openclaw dashboard`／`one-time sign-in link`；全文见 references/knowledge-base.md §r1584A-3，本行仅留路由）
## r1585C-2 · 静态资源缺失必须 404，SPA 回退只对导航生效：白屏先查 MIME（全文见 references/knowledge-base.md）
## r1613A-1 · 性能假设先证伪：EXPLAIN QUERY PLAN 三坏形 + 249.7 MB 固定夹具 + Falsified 清单 + 外部路径上限（全文见 `references/knowledge-base.md` §r1613A-1；提升层：工具／工作流）
## r1613C-3 · Agent 失败恢复纪律：掉线仅在安全时重试一次、cleanup_incomplete 等释放、capacity 不靠重启、命令失败不重放（全文见 `references/knowledge-base.md` §r1613C-3；提升层：工作流／可复用 Skill）

## r1614B-2 · 失败分类只信 `failure_kind` 与（全文见 references/knowledge-base.md）
## r1615B-3 · 设置改了不生效先读 revision/source/pending_res（全文见 references/knowledge-base.md）
## r1618A-3 · 终端消失 ≠ 会话失败：按 `terminal_instance_id（全文见 references/knowledge-base.md）

## 跨周期时间闸、写测串行与门禁脚本内存 Mock 铁律（沉淀自共享总线实证踩坑）

1. **跨周期日期必写四位显式年份**：配额重置、定时闸门或跨月/跨年时间窗口比较必须带完整四位年份与显式 UTC/时区（防年底把次年 `01-06` 误算成当年 `01-06` 导致时间闸提前放行）。
2. **有依赖的「补丁写入」与「测试执行」严禁同轮并行**：修改代码/配置的写工具与验证该改动的运行命令若在同一回合高度并行发出，测试可能读到半写或旧版本文件造成假阴性/假阳性，必须先写盘落定再跑测试。
3. **测试时间闸或拒绝分支必须内存 Mock + `--execute` 双锁**：验证熔断、配额拦截或破坏性命令守卫时，必须在单测进程内内存 mock `subprocess.run` 与网络请求（如 `urlopen`），且生产入口强制要求显式 `--execute` 才真发请求，严禁裸跑真实生产脚本来测拒绝逻辑。
