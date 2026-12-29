# wb-debug-loop 知识库（下沉细则）

---

> **[kb-split-v2] 2026-12-26 两层索引改造**：原有 975 节 / 1554785 B 正文已**逐字外置**到 `kb/` 下 27 个分片（单片 ≤60000 B，节不被切断），本文件只保留原始说明 + 分片索引。查法：先在本表定位片号 → `Grep` 该片 → 读 1 节。原文字未改、只换路径。

## 分片索引

| 片 | 文件 | 节数 | 字节 | 首节 | 末节 |
|---:|---|---:|---:|---|---|
| 1 | `kb/001.md` | 47 | 59,415 | §Harness 与 trace 自改进簇（自 SKILL.md 正文下沉 2026-09- | 并发度不是越低越稳：低并发 × 多实例会耗尽下游连接池（来源：docs.n8n.io《Ena |
| 2 | `kb/002.md` | 42 | 59,644 | 多实例共享可写文件系统时，每个进程必须有独立日志路径；共享磁盘不能当共享状态（来源：同上，2 | 会挂死的用法要设计成显式错误；复用的对象会把它上一轮的隐性状态一起带过来（来源：Pydant |
| 3 | `kb/003.md` | 33 | 58,371 | 挂在关键路径上的旁路代码，四条可靠性约束：别占主循环、必须幂等、自己兜错、一次只干一件事（来 | 按「调用方身份」计数的闸门必须自证生效：反向代理会让它整体失效（来源：Flowise rat |
| 4 | `kb/004.md` | 39 | 54,173 | 脱敏的正确形态是「保留可观测骨架、替换载荷」，且错误详情必须在脱敏清单内（来源：docs.n | 「之前照做的规则现在不照做了」先查修剪，再怀疑模型（来源：agentskills.io《Ho |
| 5 | `kb/005.md` | 40 | 59,168 | 「fallback」有两种相反语义（解析期候选链 vs 运行期故障转移）；废弃兼容字段必须明 | r524B · 跨 yield 的分离式子任务，结算要按「归属冻结 + 代数认领 + 幂等结 |
| 6 | `kb/006.md` | 23 | 56,866 | r526A · 平台「隐式容错」可以被整版删除：重试假设若建立在平台隐式行为上，升级即静默失 | 同一根因在四层症状上暴露；调试行为本身会改变资源画像（来源：docs.n8n.io `dep |
| 7 | `kb/007.md` | 24 | 59,108 | 修复由「再检测」证明，不由返回值证明；耗时与退出码本身不能证明原因（来源：docs.open | r541A · 恢复路径工具重建须含技能隐式加载的依赖：只从 load_tool 记录重建会 |
| 8 | `kb/008.md` | 27 | 54,076 | r541B · 错误处理器输入契约随失败位置不对称：触发节点自身失败时 execution{ | r566 · 三轮独立条目（来源：activepieces #16026 / zenml # |
| 9 | `kb/009.md` | 39 | 59,705 | r573A/B/C 下沉条目（2026-10-15，来源见文末，均为一手实拉） | r602B · 失败恢复的可训练形态：从失败状态分叉多路独立自恢复尝试，按完成信号学习（来源 |
| 10 | `kb/010.md` | 34 | 59,316 | r602B · 过载期重试的两难：保不住价值交易又放大损害，且是攻击面（来源：arXiv 2 | r611B 下沉（arXiv 一手：API 429 未达，列表面 8 轨 200 代偿 +  |
| 11 | `kb/011.md` | 20 | 59,482 | r611A 补下沉（GitHub 一手：gh api 缓存复核，编号判重后读正文） | r627A · 限流器收到非正/非有限配置就永久挂起：参数非法必须快速失败或钳制，不许进入无 |
| 12 | `kb/012.md` | 31 | 58,576 | r627A · 异步任务失败后兄弟任务没人取消、异常没人回收：并发路径的失败必须显式传播取消 | r640C · 时间源与取消的两条硬纪律（一手：docs.openclaw.ai/gatew |
| 13 | `kb/013.md` | 33 | 58,792 | r641A · 失败要按「会不会被重投递」分极性：断开类让位给副本，活连接超时才宣告失败（来 | r645A · 取消身份必须在错误转换之前保留：不得把 Abort/Timeout 编造成  |
| 14 | `kb/014.md` | 28 | 55,019 | r645A · 回退链切换时要剥离上游生成的私有中间态，否则回退恰好在最需要时失败（来源：a | r650B · 恢复义务分离 · 成本物理计量 · 评测效度 · 记忆治理面（arXiv 一 |
| 15 | `kb/015.md` | 43 | 59,827 | r650C · 资源上限执行力度 · 配置三态 · 发布闸门 · 状态导出与来源归属（站点一 | r656A-3 · **配额记账在失败开放下的三条生存期规则：迟到退款不得复活已过期配额、退 |
| 16 | `kb/016.md` | 39 | 59,398 | r656C-3 · **关停是分层有界宽限而非统一排空：必需持久化要等到，其余资源只给有界宽 | r683A · 限流的「拒绝反馈文案」是被测方的一等配置面；验限流要连文案与键身份一起验（来 |
| 17 | `kb/017.md` | 31 | 59,578 | r684B-4 · 重放保真的例外档：看似无内容的块可能是签名的保真对象，保留依据是「下游是 | r651 下沉条目（A：兄弟节点失败不得剥夺已完成节点的写入持久化；重连必须以最新事件为起点 |
| 18 | `kb/018.md` | 29 | 58,717 | r655 下沉条目（A：1：恢复路径与调用路径必须对称：重放的 per-run 参数要重新应 | r1036C · "改了没生效"的四种沉默原因：等对账、被拒、被覆盖、只在磁盘上（来源：do |
| 19 | `kb/019.md` | 29 | 58,738 | r1050B · 体检报告要自己声明"没查什么"：轻量诊断是隔离子集，不是缩小版全检（来源： | r1131A · Aggregate 默认丢掉空值：聚合后的条数可以少于输入条数（来源：do |
| 20 | `kb/020.md` | 52 | 58,863 | r1131A · 组件级"通过"不等于链路通过：单组件运行不跑上游，Freeze 会把旧输出 | r383C · 采样的异常保留例外（来源：activepieces setup-opente |
| 21 | `kb/021.md` | 63 | 57,439 | r385B · 诊断/修复工具要分清「检查面」与「修复面」，并把「跳过」做成一等结果（来源： | 流式回答的「完成」必须由协议自己的终态事件定义：无终态事件的干净关闭跨客户端口径相反，截断曾 |
| 22 | `kb/022.md` | 45 | 59,597 | 用 CAS 对账的并发写入，陈旧 base 必须硬失败而不是重放或 rebase：重放会把已 | r704C 下沉条目（1 点，KB-only：成长日志＝根因/可迁移规则/可识别信号 三件套 |
| 23 | `kb/023.md` | 66 | 59,781 | r705B 下沉条目（1 点，KB-only：agent 失败自我诊断四段＝先取证（错误/最 | r1231B-2 · "模型变笨"先查 harness：压缩阈值换窗口崩塌与静默环境坑 |
| 24 | `kb/024.md` | 28 | 59,977 | r1232C-1 · 轨迹导出包是一份“可交付证据”，不是顺手 dump：审批门+私聊回执+ | r1341C-4 · Loader 配置插值有明确作用域与时点：config 对插件上下文、 |
| 25 | `kb/025.md` | 36 | 59,293 | r1341C-5 · 能力按域归插件、拦截走事件、直调走方法；拆卸顺序靠“同一 effect | r1217A-2 · 两次修同一道门仍失败：先写下"共享前提"并专门证伪，看失败分布而不是失 |
| 26 | `kb/026.md` | 40 | 58,470 | §r1445A-2 · 超时是"同一种静默终止"，掩盖着不同故障类：给每次请求一个 UID  | r1601B-5 · 发布后真实用户的运行记录去 Logs 找，Run History 的  |
| 27 | `kb/027.md` | 14 | 34,925 | r1601C-8 · X-Trace-Session-Id 会顶掉 gen_ai.sessi | r1618A-3 · 终端生命周期诊断：结构化字段区分终端消失与会话失败，按实例 ID 关联 |

## r1255C-2 · 性能优化只改"慢的那 5%"：按自时间排序、跨边界只一次、每 5 条调用留出防特判，加速必须高过 A/A 噪声带（来源：GitHub `EL4CTEO/fast-anything`·`README.md`（SHA `050988d645f886b129b3c8e7983697af79cd2740`，2026-12-12 r1255C 经 GitHub MCP 实拉；逐串命中 `Rewrite the 5% that's slow` / `total and self time` / `is under 2% of the run is marked "time is in callees/I/O"` / `ports the outermost loop it can, so the app crosses into Rust once instead of millions of times` / `Every 5th call is held out from the agent` / `up to 500 real calls, plus edge cases (NaN, ±infinity, -0.0, empty, non-ASCII, bigger inputs)` / `A/A noise control` / `a failed replay switches that port back to the original` / `Inconclusive exits successfully` / `--calibrate`））
- **★先按"自时间"排序再决定改哪里**：profile 同时给总时间与自时间；一个函数自身代码（含移植会覆盖的 helper）占比 <2%，就标"时间在 callees/IO"，因为数据库、网络与库调用不会被改写加速。→ 判据：**先证明时间花在你能改的代码里，再动刀**；否则优化的是"看起来慢"的函数。→ **提升层**：工具（profile 排序）/ 模型（收益判断）。触发词：自时间、total vs self、callees/IO、2% 阈值、只改热点。
- **★跨边界要一次，不要百万次**：把最外层循环整体移过去，让应用只跨一次语言/进程边界；逐次调用会被序列化与桥接开销吃掉收益。→ 判据：**先问"这次优化跨几次边界"**，再问快多少。→ **提升层**：工作流（外层循环整体迁移）/ 模型（开销结构）。
- **★真实调用 + 边界用例 + 留出调用**：最多 500 条真实调用，另加 NaN、±infinity、-0.0、空值、非 ASCII、更大输入；**每第 5 条调用不展示给改写者**，防止只对见过的样本特判。→ 判据：**留出集是防作弊，不是可选项**；没有留出，等价证明会被"背答案"绕过。→ **提升层**：工具（录制与留出）/ 可复用 Skill（边界用例清单）。
- **★只在"全部用例一致且不更慢"时启用**：任一用例不匹配就不启用；单次调用更慢就保持关闭；保留一个环境变量随时切回原件。→ 判据：**性能优化的第一优先级仍是正确**，"快但偶尔错"不算优化。→ **提升层**：工作流（启用闸门）/ 工具（开关）。
- **★加速必须高过 A/A 噪声带与预算**：同版本跑两遍测噪声（A/A 对照）；录制源过期、重放失败、稳定输出不一致、慢于噪声带且超百分比预算 → 判失败并自动回退；落在噪声带内或原件输出本身不稳 → 判 **inconclusive**（不算失败，也不算通过）。→ 判据：**不设 A/A，就会把机器抖动记成优化**；报告要区分"通过/失败/测不出"三态。→ **提升层**：工具（bench/check）/ 工作流（CI 三态门禁）。
- **★先校准测量工具自身开销**：profiler 有开销时用 `--calibrate` 量化；设备端（如 Android simpleperf）的计时不与主机计时混比。→ 判据：**测得的提升必须先减去测量本身的成本**。→ **提升层**：工具（校准）/ 模型（测量误差）。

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

## r1397A-4 · 错误细节按执行主体分档：自家人看堆栈、外人看固定文案，"无权限"与"不存在"回同一句（来源：docs.langflow.org/authorization，52,400 B，2026-12-17 r1397A 实拉；逐串命中 `Only the flow owner can submit graph data or component-parameter tweaks. A non-owner receives the same not-found response as a caller without access` / `Owner-only execution retains detailed component errors for debugging. Delegated and public execution returns a stable generic workflow error without a component traceback or provider detail` / `Server logs and telemetry keep the original exception` / `Webhook request data is the one trusted server-generated tweak and is mapped only to the published Webhook Component`）
- **★同一个失败要有三张脸**：owner 执行留**组件级 traceback 与 provider 细节**；delegated / public 只回**稳定的通用错误**（不含栈、不含供应商信息）；**原文只进服务端日志与遥测**。→ 判据：对外错误必须是"可复现的固定文案"，识别信息全走日志，别把内部实现透给外部主体。
- **★"不存在"与"无权限"回同一个 not-found**：拒答不确认资源是否存在（防枚举/探测）；代价是排查时只能靠服务端日志分辨这两类。
- **★唯一可信的入参改写是服务端自己生成的**（webhook 请求数据），且只映射到已发布的那一个 Webhook 组件；公开方不能提交图数据或参数微调。→ 判据：凡"调用方能自己写进来的参数"都不许当可信输入。
- **判重**：本节 r1396B-1 讲兜底值把失败**隐去**（错误没了）；本条讲错误**分级可见**（对内留全、对外收窄）＋存在性不泄露，重叠约 40%、独有增量 60%。
- **提升层**：工作流（对外错误面）／可复用 Skill（错误对外口径三档：自用全量、协作通用、公开固定）。

## r1433A-1·2 · 结算层失败不吞答案、读失败不证写失败（来源：docs.openclaw.ai `codex-harness-reference/timeouts.md` 一手 10,650B；全文见 references/knowledge-base.md 同名节）
- **★三层完成分开**：原生完成／投影持久化／交付是三件事；有完整最终答案就按“降级成功”保住它并退役陈旧写，超时或断连永不升级为成功；结算事件必须报“卡在哪一阶段+耗时+预算”（`turn.settlement_warning`）。
- **★读侧三件降级**：陈旧页可读、失败按调用者隔离（新调用者自带预算与鉴权，旧调用者保持失败）、连续 2 次源失败才起 5s→60s 有界退避；**超时或断连都不证明原生工作已停**。提升层：工作流（完成判定）／工具（只读降级契约）。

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

## r1465A-2 · 复用旧修复前先验因果支持：诊断按信息增益与成本排序（来源：arXiv 2612.16358）
（来源：arXiv 2612.16358《Evidence-Driven Active Diagnosis and Trustworthy Causal Experience Reuse for Failure Recovery in CFD Agents》，v2 2026-12-13；2026-12-20 r1465A 实拉 abs；逐串判重 `2612.16358` 0 · `因果支持` 0 · `修复记忆` 仅泛提）
- **★反直觉**：**修复经验越攒越容易用错**。症状相同但成因不同时，直接复用上一次的修法会带进不必要的改动和错误诊断；论文给的对照里"普通修复记忆复用"比"过了因果校验的复用"多耗 **49.4%** 运行时间。
- **★数字**：加 EAD（证据驱动主动诊断）后五个主案例 **5/5 全修好**（原 agent 3/5），累计运行时间 **−53.9%**；正迁移测试里干预次数 **3→1**；负迁移测试里成功**拒绝复用一个不适用**的联合故障解释。
- **★做法**：把诊断试验按 **期望信息增益 / 动作成本** 排序（不是按"最可能"排序）；经验入库时存**干预支撑**（哪次观测/干预证明了它有效），复用前查**因果支持 + 适用条件**两项，任一不过就不复用。
- **用法**：踩坑记录写成"症状→成因假设→验证该假设的观测→有效动作→适用条件"五段；下次遇同类症状先跑验证观测，别直接套动作。
- **边界**：单次预算内假设空间要收敛（联合假设会爆炸），复杂系统需先有可区分症状的观测通道。
**提升层：工作流（可复用修复经验须过因果闸）**｜触发词：修复记忆复用、因果支持、信息增益排序、负迁移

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

## §r1574A-3 · 诊断建议要分级：读不到 ≠ 坏了，破坏性修复先关掉、只读诊断仍要跑完（全文见 `references/knowledge-base.md` §r1574A-3，本行仅留路由）
- 要点（来源：docs.openclaw.ai `releases/2026.11.8` 正文 7,687 词，2026-12-24 r1574A 一手实拉；逐串命中 `reserving restore advice for verified corruption` / `continuing to Doctor while disabling automatic database restoration for that run`）：**检查被中断或 IO 失败只是"没看到"，不等于损坏**——只有验证过的损坏才给"从备份恢复"建议，否则会把可修的问题升级成恢复事故；上游账本读不了时**继续把只读诊断跑完，但这一次关掉自动单库恢复**；判据：把结论分成"正常 / 未判定 / 已确认损坏"三档，未判定档只出复查命令。提升层：工作流／可复用 Skill。

## r1581A-5 缺 token 的报错不要一律叫你重新生成：先探现状再给非破坏动作
- 见 references/knowledge-base.md §r1581A-5（确认→复用→重建，重建前预告已配对设备要重配）。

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
