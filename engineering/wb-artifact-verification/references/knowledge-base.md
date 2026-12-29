# wb-artifact-verification — 知识库（下沉内容）

> SKILL.md 只保留执行决策级核心；本文件是完整知识库（方法论来源、判据推导、反模式、特殊场景、案例）。
> 按需加载：先 Grep 定位关键词，再读对应节，不要整文件常驻。
> 下沉时间：2026-09-26。

> **[kb-split-v2] 2026-12-26 两层索引改造**：原有 1335 节 / 2304135 B 正文已**逐字外置**到 `kb/` 下 41 个分片（单片 ≤60000 B，节不被切断），本文件只保留原始说明 + 分片索引。查法：先在本表定位片号 → `Grep` 该片 → 读 1 节。原文字未改、只换路径。

## 分片索引

| 片 | 文件 | 节数 | 字节 | 首节 | 末节 |
|---:|---|---:|---:|---|---|
| 1 | `kb/001.md` | 29 | 54,515 | 发现要有边界与结果：缺一项就不算发现（来源：cloudflare/security-audi | 评测任务的强弱决定它到底在测什么：单步任务测不到"会不会用工具"；副指标要能指回具体改动（来 |
| 2 | `kb/002.md` | 26 | 59,590 | 基准/验证的 rigor 五则：测到真对象 · 断言不过严 · 饱和指标换二级 · 检测器跨 | 面向 agent 的安全验证：假定模型必被骗（来源：DeepLearning.AI The  |
| 3 | `kb/003.md` | 31 | 59,521 | 验证闸以"证据"为准，不以"状态位/记忆"为准；异步动作后必须回查（来源：topaiskil | trace 重放回归：全量记录三类数据，重放用确定性 stub，生产失败变确定性测试（来源： |
| 4 | `kb/004.md` | 40 | 59,549 | 评测数据集治理：golden set 语义化版本+发布后不可变，分数下降三归因（来源：MLf | 评测载荷的形状决定能评什么；结构检查至少三态（来源：Opik / Comet 官方 `www |
| 5 | `kb/005.md` | 35 | 59,625 | 检索类评测分三层，先问「我在测哪一层」；金标集的来源决定分数能不能信（来源：Qdrant 官 | 评测维度不只有质量：token / 延迟 / 输出长度要和正确性并列进同一份评测（来源：Fl |
| 6 | `kb/006.md` | 46 | 59,456 | 评审时写的"验收标准"要存成断言，不是手写一份正确答案（来源：LangSmith 官方 do | §r321C — 失效有两种模型：周期型（重扫周期）与事件型（失陷时点切片）；旧结论在时点前 |
| 7 | `kb/007.md` | 32 | 59,198 | §r322A 扫描覆盖三轴与证据可达性时效（第三个时钟）（2026-09-30 r322A  | 环境变量的可见性有三个独立面：删掉不报错只返 undefined、分享只带引用不带值、第三方 |
| 8 | `kb/008.md` | 10 | 20,993 | 扫描预算耗尽只允许「降档验证」，不允许判为通过；应用层不隔离要作正面申报，不能让集成方靠缺位 | 终态必须由显式信号声明而不是从「内容看着完整」推断；该信号要落成含「缺席」档的独立字段；投递 |
| 9 | `kb/009.md` | 8 | 59,534 | 评测要接回优化器才叫闭环：观测 → AI 评测器 → AI 优化器 → 自动验证；Harne | 降档/资格判定按成因分档，且只有一类会告警：配置意图 / 角色封顶 / 后端能力矩阵缺项（来 |
| 10 | `kb/010.md` | 36 | 59,637 | 投递验收必须双字段分列，且二者可同时矛盾：外发成功 ≠ 回合完成，超时=Unknown 且不 | r442C 下沉：评测 harness 是「多件」不是「一件」：构建评测 / 成本爬升 /  |
| 11 | `kb/011.md` | 55 | 59,693 | r442C 下沉：任务成功不是安全信号；技能自带的非文本资产是扫描器看不到的指令载体（来源： | r519C · 多数决审批的缺省失败方向是「永远等」而非「拒绝」；门槛是精确值；拒绝与超时默 |
| 12 | `kb/012.md` | 23 | 58,467 | 并发配额必须声明「适用范围」：故障重跑与人工运维路径常天然在配额外；排队作业不可重试、放弃即 | 监视器信号也须可验证：静默失败≠健康、去重靠持久态而非记忆、检测只读（来源：docs.ope |
| 13 | `kb/013.md` | 25 | 59,926 | 空结果只在「陈旧标记缺席」时才构成结论；功能禁用要返回成功态而非错误；检测器扫不出来的东西要 | 数值断言必须「回原文核语义」而非「只核字符串是否存在」：同一事实两处口径不同（OWASP A |
| 14 | `kb/014.md` | 39 | 58,023 | 入口守卫的失败方向必须写明，且「拦下」可以是不留痕的：不匹配回什么码、表达式本身报错时放行还 | 选择技能的依据是候选间的差异文本，不是共享指令：按查询相关性选文本会留下共性、抹掉区分条件（ |
| 15 | `kb/015.md` | 17 | 57,263 | 有损压缩的保真契约：切点必须避开不可分割对、缺口必须标注且禁止模型猜内容、预算按信息价值分层 | 缓存要存「可重放的输入」而非「派生态」，并把用途与精度分离：同一份派生态服务两种用途时，精度 |
| 16 | `kb/016.md` | 17 | 57,607 | r552A · 外部无类型契约的键名漂移：只读旧键的消费方会在服务端改名后静默降级，回退链与 | r557A · 授权判定缓存的键必须覆盖「决定答案的全部输入」；且拒绝方向不得缓存（来源：a |
| 17 | `kb/017.md` | 20 | 58,007 | r557C · 未识别的东西不得给出任何描述，连形态都不许猜："不臆造"要按「存在性未知」与 | r562A · 成功响应的 schema 同样会与实现漂移，而 `additionalPro |
| 18 | `kb/018.md` | 24 | 59,012 | r562C · 为「生成视图」而做的读取必须与执行读隔离可变上下文——否则前一个实体的替换会 | r574A 下沉条目（2026-10-15，GitHub issue 面八仓 gh api  |
| 19 | `kb/019.md` | 40 | 56,063 | r574C 下沉条目（2026-10-15，GitHub issue/PR 面 gh api | r592C · **工具会「说谎」：验证器的可用性与验证策略是两个独立组件，可选验证只在模型 |
| 20 | `kb/020.md` | 33 | 57,948 | r593A（GitHub 八仓 issue 面 · 直连 repos/issues 换面实拉 | r605B · 覆盖盲区集中在 harness 的"模型输出→行为"段：LLM 依赖型 ha |
| 21 | `kb/021.md` | 18 | 58,698 | r606B · 每种证据方法只决定一种语言片段并返回带型声明，台账要把残余显式暴露（来源：a | r612A 主会话实拉（GitHub 一手：gh api 单页实拉 20 仓 2,000 条 |
| 22 | `kb/022.md` | 22 | 59,974 | r612A 主会话实拉（GitHub 一手：gh api 单页实拉 20 仓 2,000 条 | r627A · 自动生成的名字不走与手填名相同的校验：构建通过、运行才炸，等于把错误推迟到最 |
| 23 | `kb/023.md` | 36 | 59,616 | r627A · 序列化保留可变对象引用，put 之后检查点内容还会变：「已保存」不等于「已冻 | r637C 下沉条目 · 参数契约要有"是否秘密值"位，且示例/引导不得占用默认值字段（来源 |
| 24 | `kb/024.md` | 37 | 57,744 | r640A · 终态写入的有界重试，与超时后引擎间"保存了什么"的分裂（一手：dify#44 | r647（2026-10-29 三轮共学落地） |
| 25 | `kb/025.md` | 32 | 58,965 | r648 三轮共学新增（20 点） | r656B-5 · **终值正确掩盖中间产物互不一致：顺序执行体的多类产物要分层一致性审计， |
| 26 | `kb/026.md` | 35 | 59,209 | r656C-2 · **验证结果与制品指纹解耦；验证动作读快照而非触发新扫描**（来源：do | r683B · 审计结论要走「独立端点」与技能正文分通道，且结论带分态而非布尔（来源：ski |
| 27 | `kb/027.md` | 32 | 58,920 | r683C · 扫描器的阴性处置不止「拒绝」：检出 → 自动生成缓解 → 复验 → 放行是一 | r709B · 目标环境验收与本地检查是两件事：本地全绿只证明"本地成立"（来源：GitHu |
| 28 | `kb/028.md` | 30 | 59,933 | r709C · 跨产物一致性：先有单一事实源，再写第二份材料（来源：GitHub `affa | r690B 下沉条目（1 点，KB-only：评审无收敛保证——findings 是待核假设 |
| 29 | `kb/029.md` | 38 | 59,145 | r690C 下沉条目（1 点，KB-only：验收两个假信号——过程痕迹≠过程发生（看 tr | r1035A · 校验器要按"能查什么/不查什么"分两级列清单：单级通过不等于可运行（来源： |
| 30 | `kb/030.md` | 29 | 59,560 | r1045B · 版本号相同不等于同一份代码：显式工件必须按内容校验后再安装（来源：docs | r1091A · 破坏性操作的一次性批准要绑定确切身份，能力缺失要报 blocked |
| 31 | `kb/031.md` | 32 | 59,654 | r1092A · 并行取证：一个总截止、三种可用性、证据顺序按请求序重排 | 检索类能力降级要「机器可读自证」：响应体自带 mode 声明，采集侧按 mode 分档记可信 |
| 32 | `kb/032.md` | 65 | 59,560 | 验证环节要「定向且完整」，否则只能换来高误封：单条边被篡改即把误放率推到 15.3–48.9 | 扫描「标记率」不等于风险规模：报告必须固定为「标记数 / 带上下文复核后可疑数」双列，一手漏 |
| 33 | `kb/033.md` | 41 | 57,919 | 依赖图审计只看「集中度和冲突率」不够：含环率、隐形继承率、放大倍数是三个独立的图结构风险轴（ | 目录内容哈希的三态语义：`hash: string / null` 的规范释义是「无快照」而 |
| 34 | `kb/034.md` | 38 | 45,086 | 工具的自述标注是不可信输入：规范明文「客户端必须把 tool annotations 视为不 | r557A 下沉条目：授权判定缓存的键必须覆盖「决定答案的全部输入」（权限来源字段最易漏）， |
| 35 | `kb/035.md` | 72 | 59,561 | r557C 下沉条目：**未识别的东西不得给出任何描述，连形态都不许猜**——「不臆造」须按 | r1077C · 聚合相似度会掩盖"关键实体错"：并列实体匹配率（来源：huggingfac |
| 36 | `kb/036.md` | 52 | 59,778 | r1078A · 验收环境的权限按"阶段"配、重跑到"判分"为止、分数与成本同时报（来源：h | r1219B-2 · 为项目生成可反复驱动真应用的验证技能（来源：GitHub `backn |
| 37 | `kb/037.md` | 38 | 59,395 | r1219C-1 · 验证技能按“功能”定期维护：源码波 + 活体波，一次只出一个已证 PR | r1415B-3 · 自动保留的输入必须有"生产者签名"，同名目录不算数；要交付就显式复制到 |
| 38 | `kb/038.md` | 32 | 59,696 | r1416A-3 · 门禁要能区分"按政策延后"与"没跑成"：显式 false 选标 + 预 | r1263A-1 · 审计台账要少存：不存正文、缺席不证明、成功不等于授权（来源：OpenC |
| 39 | `kb/039.md` | 35 | 60,018 | r1263B-3 · 证据胜过日志：签名要落在不可逆动作之前，且由"非行动者的第三方"持钥（ | r1570B-4 · 产物要自证完整性：降级账写进产物本身、预演与实跑共用取数路径、输出边界 |
| 40 | `kb/040.md` | 34 | 56,524 | r1570C-2 · 对外发布默认丢弃：显式成功令牌 + 发布时二次鉴权 + 失败路径单向不 | r1615B-1 · 视觉对照门禁的证据完整性：原始判决≠生效判决、收据绑哈希、强制放行须用 |
| 41 | `kb/041.md` | 1 | 3,643 | r1615B-2 · Agent 配置安装/卸载是写前事务：漂移即冲突、共享资源按认领计数、 | r1615B-2 · Agent 配置安装/卸载是写前事务：漂移即冲突、共享资源按认领计数、 |

## 源码合并不等于运行版本：验收要打正在跑的那个制品（r1205B-2）
来源：GitHub `BitterSecurity/Decepticon`·`README.md`（SHA `fa62db1fd2b3a7f7f29e9110c7ac50f7d4e18b76`，2026-12-10 r1205B 实拉）；逐串命中 `A source merge does not update installed images` / `See version history` / `upgrade behavior`
- **合并进主干的代码不会自动进入已安装镜像**：安装时的镜像固定了当时的构建；`git pull`/merge 只改源码树，正在跑的服务仍是旧字节。把它当“已修复”是典型的验错对象。
- **验收对象三选一，必须说清**：源码树、构建产物、正在运行的进程。声称“修好了”时，要给出后两者的证据（构建 ID / 镜像 digest / 运行中 `/version` 返回），不能只给 commit。
- **升级是显式动作**：重建镜像/重装包/重启服务是三步；只做其中一步会出现“新代码旧进程”或“旧镜像新配置”。版本历史与升级说明是独立于源码的第二个账本。
- → 判据：**先问“我验的是哪一层”，再拿该层的版本标识**；拿不到运行中版本时，只能报“源码已改，运行态未证”。
- **提升层**：工作流（部署验收分层）/ 工具（版本端点与镜像 digest）/ 可复用 Skill（运行态验收单）。

## 验收清单按触发器取子集：39 条只跑命中的 3–10 条（r1210B-1）
来源：Anthropic `claude.dev/blog/how-the-claude-code-team-thinks-about-verification/`（2026-11-16，2026-12-10 r1210B 本轮重拉 289,591B）；逐串命中 `We maintain a reliability checklist with 39 items, each with a trigger that can be read from a diff, a check, and the incidents or PRs behind it` / `Claude reads the diff and checks only the items whose trigger matches–usually 3 to 10–so nobody has to memorize past outages`
- **每条检查必须是三件套**：触发器（从本次改动本身就能读出的信号）、检查动作、它背后的真实事故/变更记录。缺触发器就只剩“每次都全跑”，缺事故记录就不知道为什么留着。
- **只跑触发器命中的子集**：39 条清单常规只命中 3–10 条；清单是外部记忆，不是每次都要背一遍的仪式。触发器读不出来，说明这条检查还没被写成可执行形态。
- **触发器要能从“改了什么”直接判断**：改会话存储 → 查旧记录能否安全加载；改序列化 → 查往返；改权限 → 查越权路径。不能从改动判断的条目，要么改写触发器，要么降级为定期巡检。
- → 判据：**全量清单每轮都跑＝成本固定、注意力稀释；没有清单＝同类事故反复发生**。正确形态是“改动 → 命中触发器 → 只跑命中项”。
- **提升层**：工作流（按改动取检查子集）/ 可复用 Skill（触发器索引清单）。

## 判据不能由被验对象改，规则从基线读、验收钉在具体版本（r1210B-2）
来源：同上，2026-12-10 r1210B 实拉；逐串命中 `If a change can modify the check that judges it, the check is broken` / `Code Review reads the REVIEW.md file from the base or default branch, never from the pull request's changes` / `reserves reviews for commits` / `A passing review on an out-of-date commit means nothing` / `Claude runs the tests, build, and linter before opening a pull request`
- **判据与被判物必须分层**：验收脚本、评分规则、检查清单放在被验产物之外，并由基线/默认分支读取，绝不从本次改动里读。被验对象能改判它的尺子，尺子已经失效。
- **验收钉在具体版本**：只认已提交的快照；验收后又改内容，原结论作废。“在过期版本上通过”不等于通过。
- **先跑便宜的自检，再占共享门禁**：本地测试、构建、静态检查先过，再开 PR/提交评审；否则把本可自捕的问题转成共享 CI 的排队成本。
- → 判据：**“谁有权改判据”是验收设计的第一个问题**；判据可写、可版本化，但不能由本次交付物写入。报告要同时写清 `判据版本 / 被验版本`，两者任一变动都重验。
- **提升层**：工作流（判据分层与版本钉住）/ 工具（基线读取与提交级验收）/ 可复用 Skill（验收权限面清单）。

## 验收戳要能表示 none；新门禁先 observe 再 enforce，连续两次拦截后放行一次（r1210B-3）
来源：同上，2026-12-10 r1210B 实拉；逐串命中 `We stamp each commit with how it was verified. The stamp even includes "none" so we can query for commits that weren't verified` / `commit gate ... off, observe, and enforce modes` / `Observe mode will log what would have been blocked` / `Enforce mode will block the commit` / `Any commit can carry an explanation in its message as to why it didn't get verified` / `If commits have been blocked twice in the session, the next one will be allowed through so Claude doesn't get stuck`
- **验收状态不是二值**：至少 `verified / unverified(none) / waived(理由)` 三态；必须能查询“哪些交付没验过”。只记“验过”的账本，会把未验的静默混进已验。
- **新门禁三档上线**：`off` → `observe`（只记录“本来会拦什么”，先看假阳性）→ `enforce`（真拦）。跳过 observe 直接强制，通常先拦住正常工作而不是风险。
- **强制档要留两个出口**：允许在交付说明里写“为什么本次未验”；同一会话连续被拦两次后，下一次放行，避免流程把自己锁死。
- → 判据：**没有 none 态的验收账＝不可审计；没有 observe 的门禁＝拿生产试假阳性；没有放行出口的门禁＝必然被绕过**。
- **提升层**：工作流（门禁三档与豁免）/ 工具（验收戳与查询）/ 可复用 Skill（门禁上线检查单）。

## 漏检要升级成规则，规则要有准入门槛和淘汰机制（r1210B-4）
来源：同上，2026-12-10 r1210B 实拉；逐串命中 `These must occur in at least two PRs and be identifiable from a diff to be considered a potential rule` / `Three agents will try to disprove them` / `they will be reviewed and approved by a human in a PR` / `If at least two find the bug, it's a detectable bug` / `If the bug is missed on a small diff, this is a gap that is worth turning into a rule` / `Claude can't skip them, add sleeps or retry until they pass` / `If it can't find the root cause, it deletes the test and writes down why` / `Rules need cleaning up too`
- **单次事故不立规则**：候选规则要至少在两次真实变更里出现，且能从改动本身识别；再由三个独立检查者尝试反证，最后人工批准。一次例外就写死规则，会把偶然当规律。
- **“可检出”要用复现验证**：拿已知事故对应的变更，让三个找 bug 的 agent 各自跑；至少两个找到才算这条规则真能检出。小改动上仍漏，就是规则缺口。
- **不稳定的检查不许靠重试变绿**：不能跳过、不能加 sleep、不能“重跑到过为止”；找不到根因就删掉该检查并写下删除原因，留着它只会训练出“重试即通过”。
- **规则要定期清理**：测试、验收步骤、说明文件只会越长越多，按固定周期合并、降级、删除；清理记录与新增记录同等重要。
- → 判据：**规则库的质量由“准入反证 + 复现检出 + 定期淘汰”三件事决定**；只加不减的规则库，最终会让所有检查都失去可信度。
- **提升层**：工作流（规则准入/复现/淘汰）/ 可复用 Skill（规则生命周期单）。

## 只报有回执的状态：sent / generated / published 未确认前一律中性（r1211A-1）
来源：OpenClaw `docs.openclaw.ai/releases/2026.12.6`（2026-12-10 r1211A 实拉 395,843B）；逐串命中 `they only claim a message was sent, a result was generated, or a change was published when the recorded receipt confirms it` / `Refused, dry-run and unconfirmed actions stay neutral` / `collapsed rows hide routing details and private captions` / `Labels change presentation only, so tool execution and permissions are unchanged`
- **状态动词要有回执才配用**：`已发送 / 已生成 / 已发布 / 已完成` 只允许在拿到记录回执时出现；没有回执时写 `已发起 / 待确认 / 结果未知`，不要把“动作已调用”升格成“结果已达成”。
- **拒绝、预演、未确认都是中性态**：`refused`（被拒）、`dry-run`（仅预演）、`unconfirmed`（未确认）必须保留各自词，不得合并成“完成”或只留一个灰色图标；三种状态对应的下一步不同（改权限 / 直接执行 / 补确认）。
- **折叠视图不丢身份与隐私**：收起时隐藏路由细节、私有说明，但保留“这是哪个动作、处于哪一态”；展开才给参数与路径。隐藏的是噪声，不是状态。
- **标签只改呈现，不改权限与执行**：换一种更顺眼的说法不等于放宽校验；报告里的措辞与工具的真实权限必须分开治理。
- → 判据：**先说“我有没有回执”，再决定用哪个动词**；`已发送` 必须能追到源会话回执（与 r969B-1 同一条证据链），`已生成` 必须能追到产物路径/哈希，`已发布` 必须能追到发布记录。
- **提升层**：工作流（状态措辞与回执绑定）/ 可复用 Skill（交付状态词汇表）。

## 完整性契约：部分输出=坏输出，先禁截断模式再谈交付（r1212C-1，全文见 references/knowledge-base.md）
来源：skills.sh `full-output-enforcement`（401.1K installs / 127.6K stars），2026-12-10 r1212C 实拉。
- **按请求形态启用**：用户要整份文件、5 个组件、全套章节时，部分输出就是坏输出；普通问答仍走简洁，不拿“完整性”灌水。
- **硬禁三类截断**：代码占位（`// ...`、`// TODO`、`// rest of code`、裸 `...`）；话术推迟（“需要的话可以继续”“篇幅所限”“其余同理”）；结构偷工（只给骨架、只给首尾、一个示例加“其余类似”、用描述代替实现）。
- **交付前自检三问**：禁用串清没清？点名的交付物全不全？代码能跑还是只是说明？三问有一否，不算完成。
- **边界**：完整的是产物，不是废话；解释与风险仍简短。
- **提升层**：工作流（交付前完整性自检）/ 工具（禁用串扫描）/ 可复用 Skill（完整件验收单）。触发词：partial is broken、// TODO、for brevity、skeleton、完整件、交付前自检。

## r1258A-1 · 发布声称要绑摘要，通过态要写清"不管什么"（来源：attestwright·`QidarSarhan/attestwright` `README.md`（SHA `843711297ce9bcee6a46c3ebd7fcd77f861d8e93`，2026-12-12 r1258A 经 GitHub MCP 实拉）；逐串命中 `checks a marked release claim against a signed JUnit summary and a reviewer-selected artifact` / `VERIFIED covers the signature under the supplied key, the claim body, the selected artifact bytes, and the summary policy` / `The reviewer judges signer trust, report provenance, and whether the evidence supports the claim wording` / `TAMPERED` / `CLAIM_DIGEST_MISMATCH` / `compare the seven bundled demo files against pinned SHA-256 digests`）
- **★声称与证据用摘要绑定，改一个字就报不一致**：把对外结论写成可独立摘取的 claim 文本，claim 正文摘要、证据摘要、所选产物字节一起进校验；只改措辞（哪怕只加强语气）立刻 `CLAIM_DIGEST_MISMATCH`。→ 判据：**能被悄悄改写的结论 = 没绑定**；绑定后"改文案"与"改证据"都留痕。
- **★通过态必须列覆盖四项、免责三项**：`VERIFIED` 只覆盖"签名（给定钥匙）/claim 正文/所选产物字节/汇总策略"，签署人可信度、报告来源、证据是否支撑措辞三项明确交人判。→ 判据：**把"机器验过的"和"人还要判的"写在同一段**，才不会让一次 VERIFIED 被当成"全部可信"。
- **★没跑过的写 UNPROVEN，不许删**：CLI 输出、演示耗时、打包、宿主兼容性标为未证实；打包只做语法编译不执行，并比对固定 SHA-256。→ 判据：**删掉未证实项 = 把未知伪装成已知**；留着才能下轮补证。
- **★状态码分因**：`TAMPERED`（证据被改）与 `CLAIM_DIGEST_MISMATCH`（声称被改）分开报，处置路径不同（重取证据 vs 重写声称）。→ 判据：**一个码盖两种因，修的人一定修错一半**。
- **分工 + 提升层**：与 r1257C-2「声称两栏」重叠约 40%（那条管"能写/暂不可写"的话术分级，本条管声称与证据的绑定与免责边界），独有增量 >55%。→ **提升层：工具（摘要绑定校验）/ 工作流（发版复核路径）/ 可复用 Skill（验收话术）**。
- 触发词：claim digest、CLAIM_DIGEST_MISMATCH、VERIFIED 覆盖范围、UNPROVEN、发布声称、证据绑定、免责三项、pinned SHA-256。

## r1258C-2 · 判定"这是怎么做的"：硬证据压观感，冲突挂起送复核，转码过的样本必须补视觉（来源：rea-video·`JuneYaooo/rea-video` `README.md`（SHA `af0fe6416a67558864d57b1e68b497c0acfbe2f7`，2026-12-12 r1258C 经 GitHub MCP 实拉）；逐串命中 `Gather evidence: measure (frame cadence, sensor noise, whether the whole image moves as one flat plane, AIGC tags in the metadata), look (hands, text, physics) and listen (BPM, key, singing vs speech)` / `hard evidence like AIGC tags and frame cadence beats "looks like"` / `Conflicts get flagged for the agent to check visually` / `Videos downloaded from platforms have been recompressed, which wipes out the noise evidence`）
- **★三分证据再裁决**：先分「量」（帧频、传感器噪声、整幅画面是否作为一个平面整体移动、元数据里的 AIGC 标签）、「看」（手、文字、物理）、「听」（BPM、调性、唱还是说），再定谁有裁决权。→ 判据：**先把证据分类，再谈权重**；一上来就把三类混在一起，最后必然变成投票。
- **★硬证据优先于观感**：原文 `hard evidence like AIGC tags and frame cadence beats "looks like"`。冲突项不折中、不取平均，标出来交给视觉复核。→ 判据：**折中等于把两种不可比的证据相加**；挂起 + 指定复核者才是正确处置。
- **★转码会抹掉硬证据，样本来源决定结论强度**：平台下载的片子被重压缩，噪声证据消失——离线工具判 88.6%，加视觉模型 99.6%，再加 agent 复核 100%；原始文件本身 98.3%–99.6%。→ 判据：**对二手样本，"工具说 X%"要降级成"需复核"**，不是同一个命题。
- **★准确率按集合分开报，不合并成一个数**：调参集 / 留出集 / 重编码集三列并排，镜头边界照实写 95% 召回、94% 精确。→ 判据：合并成一个数会隐藏分布差异；分列才能回答"能不能用在我的样本上"。
- **★能力边界写进产物**：拆解用于学结构、节奏与技法，重制只能用自有素材，不复用他人画面、音乐、角色与肖像。→ 判据：**能力越强越要写边界**，否则默认被当成搬运工具。
- **分工 + 提升层**：与 r1258A-1「声称绑摘要」重叠约 30%（那条管声称与证据的绑定格式，本条管多源证据的裁决顺序与样本失真），与 r1258B-3「审计分档」重叠约 25%。独有增量 >60%。→ **提升层：工作流（证据裁决三问）/ 工具（离线量测 + 视觉复核）/ 可复用 Skill（判定清单）**。
- 触发词：硬证据压观感、冲突挂起、转码抹证据、分集合报准确率、镜头边界召回、逆向拆解边界。

## r1264A-3 · "删除观察"只在完整快照范围内成立：部分快照不能推断删除（来源：OpenClaw 官方《Knowledge ingestion》`https://docs.openclaw.ai/plugins/knowledge/ingestion`（9,928 字符，2026-12-12 r1264A 实拉；逐串命中 `one canonical page per provider and key, plus bounded snapshots with exact coverage, observation time, manifest hash, item count, completeness, and watermark` / `compares stable item IDs and hashes against the previous manifest` / `Complete snapshots can support deletion observations within their range; partial snapshots cannot`））
- **★快照六要素**：每个 provider+key 一个**规范页** + 有界快照，快照必须带 **coverage / 观测时间 / manifest hash / item 数 / completeness / watermark**；比对靠**稳定 item ID + hash** 对上一份 manifest。
- **★删除推断的硬边界**：**只有完整（complete）快照**能支持其覆盖范围内的删除观察；**部分（partial）快照不能**得出"某条被删了"的结论。
- **★判据**：任何"这次比上次少了几条"的结论，先看快照是否完整、覆盖范围是否包含该条目；否则只是抓取缺口，不是删除。
- **提升层**：工作流（增量同步判定）／可复用 Skill（快照完整性门槛）。触发词：complete snapshots、partial snapshots cannot、deletion observation、manifest hash、watermark

## r1267C-1 · 截断不是"小一号的完整"：身份与元数据永不裁，跨块比 hash，绝不拿不完整正文替换（来源：OpenClaw 官方《Knowledge tools》`https://docs.openclaw.ai/plugins/knowledge/tools`（28,492 字符 main 正文，2026-12-12 r1267C 实拉；逐串命中 `maxChars (default 12,000) bounds the whole response by shortening the text; identity and metadata are never cut` / `Compare hashes across chunks and restart if the record changes` / `Never replace a page from an incomplete body` / `Evidence previews left out to fit are named in omitted` / `Each call re-authorizes and re-verifies the source` / `Continue citations from nextEvidenceOffset, 20 per response`；全库 `identity and metadata are never cut` 0、`incomplete body` 0、`nextEvidenceOffset` 0））
- **★预算只砍正文，不砍身份**：`maxChars`（默认 12,000）**限制整个响应，靠缩短正文实现**；**record 身份与元数据永不被裁**——ID、revision、hash、类型、别名、生命周期这些"认人"的字段永远完整。→ 判据：**截断只能截内容，不能截"这是谁"**；被截掉身份的片段无法再核对，等于废件。
- **★跨块必须对 hash，变了就从头再来**：分页读同一 record 时**每块比较 hash；记录在两次读之间变了就重头**；原文点睛：**绝不用不完整的正文去替换整页**。**放不下的证据预览要列在 `omitted` 里点名**（不是静默丢）。→ 判据：**"读了一半"不能当成"读完了"**——要么补齐、要么明确列出缺了什么。
- **★证据读取每次重授权重验源**：`knowledge_evidence_read({id,path,sha256})` 每次调用**重新授权并重新校验来源**，按 `nextCursor` 用同一 id/path/hash 续读；二进制走 attachment；聚合来源必须经其 claim ID 读。
- **提升层**：工具（分页/截断契约）／工作流（完整性判定）／可复用 Skill（"截断即降级"的写法）。触发词：maxChars、identity never cut、restart if the record changes、incomplete body、omitted

## r1268C-3 复现三锁：同参、换域换目录、禁网防泄题（同源 README · 2026-12-12 实拉 · 3 独点）
- **★同参才可归因**：「Judging and reporting must use the same benchmark, executor, subset, `--k`, `--mode`, and seed as the refinement run」。六项里任一变了，"提升"就无法归因到改动本身。
- **★换模型或换任务选择必须换结果目录**：「Use a new `HARNESS2_RUNS_DIR` when changing models or task selection」——否则旧结果被 resume 混进新结论；resume 只对同配置有效。
- **★禁网防泄题**：「Executor network access is unrestricted, and Codex runs with its sandbox disabled. Public benchmark rubrics may be accessible online. Before evaluation, configure network restrictions to prevent access to benchmark answers and grading criteria」。凡用公开题库/公开评分标准做自评，先断网或屏蔽评分页，否则测的是"能不能查到答案"。
- **提升层：工具 / 工作流**。判据：报告列出这六项参数｜结果目录与配置一一对应｜自评在断网条件下完成。

## r1272B-2 · 生成式 UI 用“注册过的组件”而不是散文：渲染前回查三态、数据权限按组件授予（来源：GitHub `CopilotKit/OpenBot`·`README.md`，SHA `74f08c649b4b2023f010d906c2b8d910c7310316`，2026-12-12 r1272B 经 GitHub contents API 实拉；逐串命中 `Components instead of prose` / `asks the server whether the component exists, is published, and is not withheld from that Bot` / `Data functions are granted per component` / `sandboxed ones are authored in /admin/playground and published with no deployment`）
- **★输出形态受控：模型不产任意 HTML/脚本，只从 gallery 里挑已编译组件**（`Components instead of prose`）。→ 判据：注入面从“模型能写什么”收敛成“模型能选哪些组件”；样式漂移、脚本逃逸、依赖缺失同时被消掉。
- **★每次渲染回查三态：存在 / 已发布 / 未对该 Bot 撤销**（`exists, is published, and is not withheld from that Bot`）。→ 判据：**不信客户端缓存**——“组件已下线”必须下一次调用就生效；三态里任何一态不满足就退回纯文本，而不是带病渲染。
- **★数据权限的最小单位是组件，不是会话**（`Data functions are granted per component`）。→ 判据：能渲染一张图表 ≠ 能读它背后的数据源；审批时要按“组件+数据函数”逐对授予，别按“这个 Bot 能看报表”一把给。
- **★草稿在 playground，发布才进 gallery，且发布无需重新部署**：`authored in /admin/playground and published with no deployment`。→ 判据：**草稿区与生产区分离**，发布是一次显式动作；把它做成“保存即上线”会把半成品直接暴露给用户。
- **与既有条分工**：`wb-artifact-verification` 已有“交付通道保真 / 预览重压缩 / as_document 全或无”；本条管**渲染形态受控与组件级权限**，重叠约 25%，独有增量 >70%。
- **提升层**：工具（受控渲染）／工作流（组件发布闸）／可复用 Skill（三态回查清单）。
- **触发词**：components instead of prose、exists/published/withheld、per component grant、playground publish、组件三态、渲染形态。

## r1276B-2 · 交付物自带证据行（PR receipt）：正文列 commit SHA + 跑了哪些测试 + 二审结论，可核不可辩（来源：GitHub `garrytan/gstack`·`README.md`，SHA `12bdc2bb4fc865b0ee49cb368ed095fd77578d16`，2026-12-12 r1276B 经 GitHub contents API 实拉（旧版 SHA `e7aee22106da` 为 r1093B 已采）；逐串命中 `a PR that carries its own evidence` / `opens a PR whose body shows what was checked` / `for a commit-bound check line` / `pr_receipt_footer` / `Shipped check record from PR 4923 with commit SHA, tests, and second-model review`）
- **证据行写进交付物本身，不写进对话**：PR/交付说明正文里固定三格——绑定到哪个 commit（SHA）、跑过哪些测试（数量与前后变化）、谁做过第二遍审查（模型或人）。
- **可切换的收据脚注**：`pr_receipt_footer` 打开后每条提交带一行 check record；关掉就没有，说明这是**默认关闭的可追溯增强**，不是强制门禁。
- **为什么有用**：读者不必相信「已验证」这句话，能自己按 SHA 复跑；评审的争论点从「你说没问题」变成「这条记录对不对」。
- **落地**：任何交付（PR、报告、脚本产物）末尾加 `证据：<commit/文件哈希> · 测试 <N→M> · 复核 <谁/方式>` 一行；没有第二遍复核就写「单遍」，不写「已验证」。
- **提升层**：工作流（交付格式）/ 可复用 Skill（三格证据行模板）。
- **触发词**：PR receipt、check record、commit-bound、测试前后数、二审结论、证据行。

## r1278C-2 · 解析器猜错语言不报错：图里有内容、真符号全缺——歧义扩展名必须显式声明（来源：GitHub `Graphify-Labs/graphify`·`README.md`，SHA `c4ff173c91421d2f38a4cbf859de3cc9a2c4991d`，2026-12-12 r1278C 经 GitHub contents API 实拉；逐串命中 `Some extensions mean different languages in different projects: .inc is PHP on pfSense, Pascal in a Delphi tree, SQL or assembly elsewhere; .h is C or C++, .m is Objective-C or MATLAB.` / `when it picks wrong the file does not fail: it parses as the wrong language and yields a handful of incidental nodes, so the graph looks populated while the real symbols are missing.` / `Declare what the extension means in your repo` / `A typo is reported once on stderr and the scan continues with the defaults.` / `a file re-parsed under a different language never reuses the old entry`）
- **假成功的一种典型形态**：`.inc` 在 A 项目是 PHP、B 项目是 Pascal、C 项目是 SQL；`.h` 可能是 C 或 C++；`.m` 可能是 Objective-C 或 MATLAB。解析器只能选一个全局默认，**选错不会报错**——文件按错误语言解析出零星几个无关节点，索引看着是满的，真正的符号却一个都没进来。
- **判据：覆盖数量不是覆盖质量**。声称「已索引 N 个文件」而抽检若干文件的关键符号缺失，就是语言错配；验证要抽「该文件本该有的符号」而不是数节点。
- **修正方式是把歧义写进项目配置**（`language.inc=php` 这类显式声明），并让声明贯穿分类、抽取、语法、导入与缓存——**同一文件换语言重解析必须换缓存键**，否则旧结果会被复用。
- **配置项拼错只报一次并继续用默认**：这是有意为之（不让一个笔误阻断全仓扫描），但也意味着**拼错等于静默失效**；验证时要单独核对「声明是否真的被读到」，别只看扫描成功。
- **落地**：多语言仓库先列歧义扩展名清单并逐个声明；索引完成后抽 3–5 个文件核「本该有的符号在不在」；把声明项与缓存键的一致性写进自检。
- **提升层**：工具（语言声明与缓存键）/ 工作流（按符号抽检验覆盖）/ 可复用 Skill（歧义扩展名清单模板）。
- **触发词**：歧义扩展名、.inc/.h/.m、language.inc、静默错配、图里有内容符号全缺、配置拼错静默失效、AST 缓存键。

## r1437B-2 · 规则是状态的函数，不是静态文本：同一动作的裁定会从"满足"翻成"违反"再翻成"不生效"，项级准确率 >80% 的 judge 配对准确率只有 18.6%（来源：arXiv 2612.25888 C-Bench，2026-12-16 提交，2026-12-19 r1437B 实拉；逐串判重 `C-Bench` 0 · `2612.25888` 0 · `state-conditional` 0）
- **★静态 rubric 必错**：授权过期、订单发货、退款完成——表层动作没变，正确裁定却在 satisfied / violated / **inactive** 三值间翻转。把 rubric 当"写一次套每一步"的判据，等于把状态机压成常量。
- **★可审计谓词四件套**：每条规则必须显式带 **trigger / prerequisite / scope / expiry**，judge 逐步先解"哪条在生效、作用域到哪、何时失效"，再给三值裁定。
- **★验收要用最小对照对**：两条轨迹只差**一个决定性状态**，只有两侧都判对才计分（pair-exact）。四域（银行/临床/网购/代码）实测最佳 judge 平均 **18.6%**，而同一批 judge 的项级准确率 **>80%**——项级分严重高估审计能力。
- **判据**：审轨迹时先问"这一步受哪条规则管、它还生效吗"；报分数必须报配对指标，不报项级。**提升层**：工具（规则谓词化）／工作流（配对验收）／可复用 Skill（状态条件 rubric 模板）。

## r1441B-3 · 固定 rubric 换成"每题现写检查"，但检查本身要先过空转与变异双验：会说该查什么，不等于会写查的代码（来源：arXiv 2612.28801《Beyond Fixed Rubrics: An LLM-Written Per-Problem Verifier for Math Diagrams》，2026-12-17 提交，225 道中学几何题、462 条 LLM 写的属性，2026-12-19 r1441B 实拉；逐串判重 `per-problem` 0 · `vacuity` 5 处为 r590A 机械校验旧文（只提"要防空转"），本条落增量：属性/代码分层与双验数字）
- **★三步现写检查**：① 先列"这道题的正确答案必须具备哪些属性"；② 为每个属性写检查代码；③ 代码报某属性违规时再复核一次。**只有代码与判官同时判违规才拒**。
- **★检查自身要验两件事**：**空转检测（vacuity）**——对每张图都通过的检查等于没检查，实测 **1/8** 的检查是空转；**变异测试**——往正确结果里注入错误造错样本，只保留专家确认为错的 **58** 个当真值，看检查能否抓到。
- **★核心落差**：专家只判定 **5/462** 条属性写错（"该查什么"几乎都对），但**代码只测到属性所说内容的 27%**——瓶颈在把属性翻译成可执行检查，不在想属性。→ 判据：属性质量与代码质量分开评分，别因为属性说得漂亮就给检查器放行。效果对照：现写检查误杀 **20%** 正确图（固定 rubric 40%）、抓到 **57%** 错图（28%）。
- **提升层**：工作流（验收器设计：属性层→代码层→双确认）／可复用 Skill（空转＋变异双验清单）。触发词：per-problem verifier、现写检查、vacuity、变异测试、属性与代码分层。

## r1442A-3 · 校验器要输出"该改哪一段"，且能在最终测试前给反馈：只给不合格的判定等于把返工全推回人（来源：arXiv 2612.29253《Generative Verification of Evolving Code States for Early Feedback and RL Rewards》，2026-12-17 提交，2026-12-19 r1442A 实拉；逐串判重 `CodeVerifier` 0 · `可修区域` 0 · `repair-relevant` 0）
- **★输出三件套，不是单标量**：判一个中间态时同时给**结论（verdict）+ 理由（rationale）+ 与修复相关的行区域（line regions）**。只回"不合格/0.3 分"，下一步该动哪里全靠猜；给出区域，返工才可执行。
- **★两个字段要分开监督**：执行结果只告诉我们"这状态成不成"；**成功修复**才告诉我们"失败状态必须改哪里"。把这两类证据分别投影成结构化目标、对 verdict 与 regions 用**字段级信号**优化，比合成一个损失更有效。
- **★早期反馈能替代一部分最终测试**：LiveCodeBench 残余错误上，**一次 9B 判官判断 ≈ 8 个额外测试**；TACO 最难切片上，同等召回的执行要慢 **6.5×**（即使 64 路并行）。9B 版本反超 397B 教师，比同规模 prompt 判官高 **3.2 点**、比近规模标量奖励模型高 **12+ 点**。→ 判据：写校验器/评审器时固定三问——结论外是否给了可修区域、区域是否有证据来源（失败→修好前后的 diff）、能不能在最终验收前跑一次当早期反馈。**提升层**：工具（校验器输出契约）／工作流（早期反馈替代重测）。触发词：verdict+regions、early feedback、字段级监督、替代测试。

## r1443A-1 · 验收套件按"有效约束数"计，不按用例条数：同质用例只是同一条约束的副本（来源：arXiv 2612.29096《Count the constraints, not the tests》，2026-12-17 提交，2026-12-19 r1443A 实拉；逐串判重 `约束多样性` 0 · `effective constraint` 0 · `distinct column` 0）
- **★先量"套件真正能区分什么"**：把每条测试对 20 个固定程序的通过/失败列拿出来归类，列相同＝同一约束；"有效约束数"＝去重后的不同列数，常常远小于用例数。
- **★同质比例惊人**：在一套 5 条测试里，能过其中一条的生成中约 **3/4 全过五条**，三个模型都一样——多出来的四条没多给信息。
- **★抽检要跨簇才涨分**：任务/提示/测试数全固定、只换"奖励读哪三条"，9,535 题（1,907 留出）上，三条同簇 pass@1 **9.5%**，三条跨三簇 **11.0%**，pass@20 只动 **0.4 点**——收益在"一次就对"，不在多试。
- **判据**：验收器交付时同时报两个数——用例条数 + 有效约束数（去重失败列数）；抽样自检必须跨簇，同簇抽样只能证明"同一件事又过了一遍"。**提升层**：工作流（验收设计）／可复用 Skill（套件去重与跨簇抽样）。触发词：effective constraint、distinct column、用例同质、跨簇抽样。

## r1443C-3 · 判定用"决策模型取概率"，不要用"生成一段理由"：一次前向换 1/70 成本（来源：arXiv 2612.15773《DecisionScore》，2026-12-19 r1443C 实拉；逐串判重 `DecisionScore` 0 · `decision-as-a-judge` 0）
- **★决策模型直接返回答案概率**，不做自回归生成：一条判断一次前向，成本与延迟都跟生成长度脱钩。
- **★量级**：零样本版在总体忠实度上超过所有基线，API 成本约为 G-Eval 的 **1/70**；微调 2B 本地版每条一次前向，超过所有本地基线，在 LLM 生成摘要的独立基准上与人判断一致性最强。
- **判据**：验收/评审里凡是"通过不通过、够不够格"的判定，先用决策模型取概率定阈值；只有需要**可读理由**给返工用时才上生成式判官，两者分开计成本。**提升层**：工具（低成本判分器）／工作流（判定与解释分离）。

## r1444B-2 · "读得到"不等于"用得上"：判"是否真用了某信息"要改值看输出是否跟随，不是探测它存在（来源：arXiv 2612.28565《SightLine: What a Vision-Language Model Reads From an Image Is Not What It Answers From》，3 个模型族、图例查表与真实图表任务，2026-12-19 r1444B 实拉；逐串判重 `SightLine` 0 · `2612.28565` 0）
- **现象**：把符号的标签从内部状态里探测出来准确率 100%，但模型仍按别处读到的标签作答——中间层会**覆写**；在每层重新植入该值也改不动答案，答案走的是另外 8 个注意力头的通路。结论句：**覆写才是"用"的检验，读取不是**。
- **落法**：验收"它是否用了这份证据/这个字段/这条记忆"时，做**改值实验**——把该值替换成一个明显不同的值，若答案不跟随变化，就判"未被使用"；只在日志/激活里"能看到"不算证据。反向同理：报告"模型注意到了 X"之前，先过这一关。

## r1447C-3 · 没法枚举全部正确答案时，验"必要条件"；评分必须含成本项，否则奖励蛮力（来源：arXiv 2612.27619《MDOBench: A Coding Benchmark for Multidisciplinary Design Optimization》，2026-12-17 提交，66 个优化问题由 98 个人工核验的可复用组件组合而成，2026-12-19 r1447C 实拉；逐串判重 `2612.27619` 0 · `必要条件校验` 0）
- **★用必要条件替代全量真值**：候选解不必对照"所有局部最优解清单"，只要用参考实现算出的梯度验一阶必要条件——不满足即错，满足即可接受。判据可执行，且不需要穷举答案。
- **★题目由可复用组件组合生成**：98 个核验组件 → 50 个模型 → 66 道题；扩题不动判据，改组件才动判据。
- **★评分带成本项**：榜单分 = 完成度 × 相对参考实现的运行时间，另有独立效率分。只判对错不判代价，会奖励暴力搜索。
- **判据**：验收器固定三件——必要条件清单、参考实现、成本项；缺成本项的评分不能用来比较"哪个方案更好"。
- **提升层**：工作流（验收设计）/ 可复用 Skill（必要条件验收模板）。触发词：必要条件、参考实现、成本项、组件化题库、暴力刷分。

## r1450A-2 · 验收要分两轴：程序行为正确 ≠ 领域结果正确，禁止用"能跑通"或 LLM 判官代替独立真值（来源：arXiv 2612.26678《SciProgramBench: Can Coding Agents Rebuild Scientific Software from Scratch?》，2026-12-16 提交，25 个真实科学软件产品 / 6 个领域 / 32,708 条隐藏用例，2026-12-19 r1450A 实拉；逐串判重 `2612.26678` 0 · `科学正确` 0）
- **★"能跑、接口对、数值看着合理"是最容易骗过验收的三件套**：科学软件可以正常构建运行、返回**貌似合理但错的数值**。旧基准只查 build/run/接口，等于把领域正确性整块漏掉。
- **★双轴分开评、各自独立真值**：一轴判程序行为（命令/库/GUI 的功能面），一轴判领域结果是否与**独立真值**一致——32,708 条隐藏用例覆盖 1,886 项能力，其中 **4,825 条**用独立真值查科学正确性；**明确不用 LLM 判官**。最强 agent（Claude Opus 5.5）通过 **62.8%**，GPT-6 Astra **59.0%**。
- **★给参考实现的权限要最小**：起点是空仓库＋公开文档，"可执行但不可读源码"的只执行访问作为可选条件，避免抄实现冒充重建。
- **判据**：交付验收表拆两行——"行为/接口通过率"与"领域真值通过率"，各自写清真值来源；任一轴缺失就写"未验证"，不能用另一轴的分数顶替；LLM 判官只能做筛查，不能当唯一真值。
- **提升层**：工作流（验收）/ 可复用 Skill（双轴验收表）。触发词：双轴验收、独立真值、能跑通不等于对、只执行参考、LLM 判官边界。

## r1451A-2 · 派生文本（转录/纪要/访谈稿）验收必须拆三项：整体字错率会同时放过"谁说的错了"和"否定被抹掉"（来源：arXiv 2612.28286《DIALOG DeID: Role and Privacy Aware Transcription for Clinical Interviews Beyond WER》，2026-12-17 提交，PSYCHS-Bench 长程临床对话，ASR + diarization + 角色映射 + 去标识一体化，2026-12-19 r1451A 实拉；逐串判重 `2612.28286` 0 · `sWER` 0 · `字错率` 0 · `说话人归属` 4 处均指"有真名时归属更可靠"的操作经验，非指标拆解）
- **★一个总分掩盖两层错误**：最佳整体 WER **13.3±1.4**，但按角色归属算的 **sWER 仍 33.1±6.7**——字对了、人错了，纪要和访谈结论就会反。（"他说不会延期"被记成"客户说不会延期"，字错率几乎不动。）
- **★意义关键线索要单独计**：否定、模态/不确定性、时间锚点三类别单列保持率（QTP-F1）；语义审计发现 **20–24%** 片段丢线索、**2–4%** 出现硬否定翻转（"没有风险"→"有风险"）。这类错误在字错率里只占个位数百分比，却直接改结论。
- **★用词表级线索做可审计指标**：先把线索词表定死（否定词/情态词/时间词），再统计保持与翻转；不要用 LLM 判官给一个总分——翻转点必须能逐条回到原音频片段复核。
- **判据**：转录/纪要/访谈稿交付前三项都要报——整体字错率、说话人归属错误率、否定·情态·时间线索保持率；缺一项只能写"未验收"；否定翻转**单独计数**，不得摊进字错率。
- **提升层**：工作流（派生文本验收）/ 可复用 Skill（三项验收表）。触发词：sWER、说话人归属、否定翻转、线索保持、纪要验收、访谈转录。

## r1452A-3 · "校验通过"只证明到观测层：把需求 / 观测 / 验收规则 / 放行策略拆成四件，并写明这条检查分不清什么
- **★pass 不等于可用**：已公开事故里常见"检查通过但数据不可用"；对 250 条流水线数据校验记录的评述中，10 篇最近的综述按六条判据比对，**无一**研究"一次通过究竟确立了什么"。原因是四件事常被压成一句"检查过了"。
- **★四分离**：**consumer requirement**（下游要什么）／**observation**（这条检查实际看到什么）／**acceptance rule**（看到什么算接受）／**release policy**（谁有权放行）。检查只能比较观测，规则决定接受，策略才决定发布；三者混写时，一次"通过"会被误读成"满足需求"。
- **★两个命题划出硬边界**：① 两个不同数据集可以产生**同一观测**，所以该检查**无法区分**这些等价类；② 随机化校验器的功效被**总变差距离**上界约束——想靠抽样把漏放压到很低，先算这条界。
- **★八个人工构造＝验收反例库**：覆盖 **6 种**"pass 掩盖违规"（如观测与需求维度错位、规则只覆盖已观测字段）与 **2 种**"检查误拒合法数据"；另 7 项"生成/推断校验规则"研究里只有 5 项写明比较基准、2 项报了在合法数据上的误报率。
- **判据**：验收报告必须写三行——该检查**区分不了的等价类**、acceptance rule 与 release policy **分别由谁定**、误拒/漏放的**实测值或"未测"**；只写"通过/不通过"的验收单视为未完成。
- **提升层**：工作流（验收契约四件套）/ 可复用 Skill（等价类与放行责任表）。触发词：validation oracle、pass 不等于可用、四分离、等价类、总变差上界、误拒合法数据。

## r1474B-2 · 让 agent 产物"可读"要靠双标注＋按引用行对齐＋第三模型仲裁，不是让一个模型写总结（来源：arXiv 2612.28639《Agentic Data Integration: Towards Understanding Agent-generated Code》（MaDI-Lens），2026-12-17 提交，42 次 agent 运行 / 30 个抽样单元人工核，2026-12-20 r1474B 实拉；逐串判重 `2612.28639` 0 · `MaDI-Lens` 0 · `third LLM` 0）
（正文已下沉至 `references/knowledge-base.md`）

## r1481A-3 · 文档编辑验收要分"原子"和"组合"两层：642 例里所有系统组合题都比原子题差，且差多少因系统而异（来源：arXiv 2611.10475《WordEval》，15 个 Word 功能区、546 原子例覆盖 231 条命令、96 组合例；2026-12-20 r1481A 实拉 abs；双键判重 `2611.10475` 0 · `WordEval` 命中 1 处为另一篇 SpreadsheetBench 讨论，非同轴）
（正文已下沉至 `references/knowledge-base.md`）

## r1554A-2 · 内容寻址与哈希指纹前先“规范化序列化”：set 必须排序成列表，否则跨进程哈希漂移
- **★`sort_keys=True` 只排字典键、不排列表**：`json.dumps(..., sort_keys=True)` 不会重排 list 元素；若列表由 `set` 迭代生成（如变更组件槽位 `[x for x in set(c)|set(a) ...]`），顺序受进程哈希种子 `PYTHONHASHSEED` 影响，同一逻辑对象在不同进程序列化出不同字节。
- **★实测后果**：两次逻辑完全相同的 `negative_result` 因 `changed_component_slots` 顺序不同，生成 `78fa8019…` 与 `94fc5836…` 两个不同内容寻址文件，“不可变结果复用/去重”失效；`sorted(...)` 修复后跨进程文件名、字节与 mtime 全部不变。
- **★硬规则**：凡写入指纹、内容寻址文件名或 manifest 的数据，先递归归一化（集合/无序迭代一律 `sorted(set(...))`），再 `json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)`；交付前用两个不同 `PYTHONHASHSEED` 子进程复算哈希相等作验收。
- **提升层**：工具（确定性哈希与不可变快照）。触发词：PYTHONHASHSEED、canonical JSON、sorted(set、内容寻址漂移。

## r1580A-4 完成状态只能在读完全部分页后置位
- 见 references/knowledge-base.md §r1580A-4（完成位须全分页覆盖；判定改过要显式重置重跑）。

## r1581A-4 静态检查要按文件类型收窄作用域：md 里散文不是代码
- 见 references/knowledge-base.md §r1581A-4（代码类规则只在 code span/fence 内生效，误报会改写文档）。

## r1585B-5 · 附件按接收方读权限逐个过滤：剔除不可读的，正文照发并明示失败（来源：docs.openclaw.ai/releases/2026.12.14.md（38,366 B / 3,227 词，2026-12-24 r1585B 实拉），Messaging 段；逐串命中 `Leaves out local files the requesting room cannot read when a reply goes back to that room in the same session` / `The room still gets the text and a failure notice`；全文见 references/knowledge-base.md §r1585B-5，本行仅留路由）
- **r1591C-1** 补丁以空行开头时，空行是用来定位锚点的：锚点行不在就整次编辑失败、文件一字不改，不能把改动落到文件末尾（来源：openclaw releases 2026.12.20 §Other Bug Fixes；逐串命中 `Fixes file edits landing at the end of a file when a patch starts with blank lines that should locate the insertion. If those lines are missing, the edit now fails without changing the file.`）→ 全文见 `references/knowledge-base.md` §r1591C-1；本行仅留路由。
- **r1592C-2** 重开对话看到的是存档不是现场：Gateway 重启后 MCP App 卡片以只读显示已保存内容，不重新跑工具（来源：openclaw releases 2026.12.12 §Plugins and Integrations（PR #214496）；逐串命中 `show saved content in read-only mode without running the tool again / blank MCP App cards when you reopen a conversation after a Gateway restart`）→ 全文见 `references/knowledge-base.md` §r1592C-2；本行仅留路由。
- **r1593A-3** 存档回滚可放宽历史附件上限（16 MiB），重发草稿仍按现行上传上限重验（来源：openclaw releases 2026.12.15 §Web UI（PR #221364）；逐串命中 `Fork and Rewind now restore larger videos up to 16 MiB when they fit alongside other attachments, but the current upload limit still applies when you resend the draft`）→ 全文见 `references/knowledge-base.md` §r1593A-3；本行仅留路由。
- **r1593B-2** 自动化成功≠子任务成功：计 Scribe 失败，已验证保存与自报保存分列（来源：openclaw releases 2026.12.15 §Memory（PR #219340）；逐串命中 `Knowledge now counts Scribe failures even when the automation succeeded and shows verified saves separately from reported saves in shared chats when it can match the job and run times`）→ 全文见 `references/knowledge-base.md` §r1593B-2；本行仅留路由。
- **r1594A-3** 备份校验/恢复的硬顶：全局+agent 的 SQLite 未压缩合计超 64 GiB 即失败（来源：openclaw releases 2026.12.15 §Updates and Maintenance（PR #221924）；逐串命中 `exceed 64 GiB uncompressed / even when the archive is smaller / --no-include-workspace still includes the databases`）→ 全文见 `references/knowledge-base.md` §r1594A-3；本行仅留路由。
- **r1594B-4** 视频/音乐生成重试认「同路径的替换素材」：重试前别删，直链不做变更检查（来源：openclaw releases 2026.12.15 §Models and Providers（PR #223923）；逐串命中 `replacement images, clips and audio saved at the same local path / checks for changed reference images / Keep those files available for retries / Video links sent directly to providers are not checked for changes`）→ 全文见 `references/knowledge-base.md` §r1594B-4；本行仅留路由。
- **r1594C-4** 最后一次 shell 校验之后又改了文件：提醒一次重跑校验，或明说「未测」（来源：openclaw releases 2026.12.15 §Other QOL Improvements（PR #222542）；逐串命中 `edit files after their last completed shell command can get one reminder to rerun a check or say the edits are untested`）→ 全文见 `references/knowledge-base.md` §r1594C-4；本行仅留路由。
- **r1595A-3** 「进程在跑」≠「已接请求」：健康校验在超时内重试，且不顺手启动已停的服务（来源：openclaw releases 2026.12.12 §Updates and Maintenance（PR #215660）；逐串命中 `replacement Gateway is running but not yet accepting connections / checks can retry within the timeout without starting a stopped service`）→ 全文见 `references/knowledge-base.md` §r1595A-3；本行仅留路由。
- **r1595C-4** 命令超 deadline 不能报成功：先请求停止、清理后返回超时；压缩超时先查改动防双跑（来源：openclaw releases 2026.12.12 §Other QOL Improvements（PR #218312）；逐串命中 `reporting success when a command outlasts its deadline / requests a stop and returns a timeout after cleanup / Compaction timeouts warn you to check for changes before retrying work that could run twice`）→ 全文见 `references/knowledge-base.md` §r1595C-4；本行仅留路由。
- **r1597B-2** 分叉/回退消息可能弄丢草稿里的大附件：发送前检出缺失先让补挂（来源：openclaw releases 2026.12.17 §Native Apps（PR #218649 / #227793）；逐串命中 `Fixes larger documents disappearing from drafts when you fork or rewind a message on iOS or macOS. If the app detects a missing attachment, it asks you to reattach it before sending.`）→ 全文见 `references/knowledge-base.md` §r1597B-2；本行仅留路由。
- **r1600A-7** 关掉知识库 API 访问只挡已发布 agent，Build/Preview 照样能查：预览通过验不出发布态权限（来源：Dify docs 2026-12-25 实拉 https://docs.dify.ai/en/cloud/use-dify/build/new-agent/build.md；逐串命中 `stops the published agent from searching it` / `so testing there won't catch it`）→ 全文见 `references/knowledge-base.md` §r1600A-7；本行仅留路由。
- **r1600B-4** 日志导出不被搜索框收窄：关键字只筛屏幕列表，导出的仍是满足筛选条件的全部记录（来源：Dify docs 2026-12-25 r1600-B 实拉 https://docs.dify.ai/en/cloud/use-dify/monitor/logs.md；逐串命中 `A keyword you type in the search box above the log list doesn't narrow the export` / `You still get every record that matches the filters, even ones your search left out`）→ 全文见 `references/knowledge-base.md` §r1600B-4；本行仅留路由。
- **r1601A-2** Run all triggers 只验证先激活的那条，不等于逐条验过（来源：Dify docs 2026-12-25 r1601-A 实拉 https://docs.dify.ai/en/cloud/use-dify/nodes/trigger/overview.md；逐串命中 `The first trigger that activates will initiate the workflow, and the others will then be ignored` / `When a workflow has multiple triggers`）→ 全文见 `references/knowledge-base.md` §r1601A-2；本行仅留路由。
- **r1601A-3** Schedule Trigger：Run this step 立即跑无视排期，Test Run 才等下次排期（来源：Dify docs 2026-12-25 r1601-A 实拉 https://docs.dify.ai/en/cloud/use-dify/nodes/trigger/schedule-trigger.md；逐串命中 `The schedule trigger runs immediately, ignoring the configured schedule` / `The schedule trigger waits for its next scheduled execution time`）→ 全文见 `references/knowledge-base.md` §r1601A-3；本行仅留路由。
- **r1601C-5** Save & Enable 通过不等于收到 trace：须整应用真跑一次，重试可迟 5 分钟以上（来源：Dify docs 2026-12-25 r1601-C 实拉 https://docs.dify.ai/en/cloud/use-dify/monitor/integrations/integrate-opentelemetry.md；逐串命中 `Dify tests the endpoint before saving` / `Dify couldn't reach the endpoint, or the endpoint refused the test` / `a field breaks one of the rules above` / `Some collectors accept Save's test without checking them` / `Testing a single node doesn't send the app's trace` / `A trace that Dify is retrying can take five minutes or more to arrive`）→ 全文见 `references/knowledge-base.md` §r1601C-5；本行仅留路由。
- **r1602A-4** 外部知识 API 的 200 不是契约通过：Dify 只转发 API key 不验真、缺 content/score 不拒收但结果不完整或不排序、`metadata_condition` 当前无 UI 仅编程可用（来源：Dify docs 2026-12-25 r1602-A 实拉 `https://docs.dify.ai/en/cloud/use-dify/knowledge/external-knowledge-api.md`；逐串命中 `Dify only passes the key—it does not validate it` / `Dify does not reject records with missing fields, but omitting content or score will produce incomplete or unranked results`）→ 全文见 `references/knowledge-base.md` §r1602A-4；本行仅留路由。
- **r1603A-3** Agent 节点输出与选路契约：默认只回 `text`，命名输出在 Agent task 里用 `/` → New output 声明（别用 Output Variables 按钮）、单文件≤50MB；Output Routes 与任务同跑且必选恰好一条，无路由/路由名不存在即节点失败，兜底接 Fail Branch；路由描述可引用上游字符串/数字变量（来源：Dify docs 2026-12-25 r1603-A 实拉 `https://docs.dify.ai/en/cloud/use-dify/nodes/agent.md` 22,035B `8d7d98ed3558`；逐串命中 `Each file the agent returns is capped at 50 MB` / `The agent always picks exactly one route` / `The node fails if the model's answer has no route`）→ 全文见 `references/knowledge-base.md` §r1603A-3；本行仅留路由。
- **r1603A-4** 外部 Agent 输出验收：返回 JSON 只保留显式声明的 key（未声明即丢弃）；文件返回无匹配 file/array[file] 输出即失败；缺 Required 或类型不符即失败；默认可兜底但只对 Required 开启的缺失输出生效、文件无默认值且未声明文件不被默认值兜住（来源：同上 `nodes/agent.md`；逐串命中 `Keys you don't add are dropped` / `Without a matching file output, the node fails` / `File outputs don't take a default`）→ 全文见 `references/knowledge-base.md` §r1603A-4；本行仅留路由。

- **r1603B-1** Dify 审核扩展现行契约（替代 r349B 的 100 字符分段）：输出只送上次请求后的新增文本，流式每累计 300 新字符发一次、结束补发余量，非流式每次最多 2,000 字符；输入 `inputs` 只送 string 值、`query` 固定参数；`action=direct_output` 回 `preset_response`，`overridden` 输入可改 `inputs`/`query`、输出可改 `text`（来源：Dify docs 2026-12-25 r1603-B 实拉 https://docs.dify.ai/en/cloud/use-dify/workspace/api-extension/moderation-api-extension.md 8,199B `e64a80f9aea7`；逐串命中 `300 new characters` / `up to 2,000 characters` / `Only string values are sent`）→ 全文见 `references/knowledge-base.md` §r1603B-1；本行仅留路由。

## r1614A-1 · 重建义务账本：静态候选不是证明，闭环要唯一归属 + 全案例夹具 + 同级验证器 + 当前版本适用（全文见 `references/knowledge-base.md` §r1614A-1；提升层：工作流／可复用 Skill）
- 要点：静态事实只生候选义务；闭环须同时满足唯一 owner、要求的 parser/schema/domain type、全部 required case 夹具、权威级别相当且明确枚举义务 ID 的通过验证器；真实性／权威性／适用性三查分开，`owner_sha256` 或义务版本一变旧证明即失效；残余 unknown 的 ID 在解决后仍阻断，除非重建时定义删掉它；`blocked`/`out-of-scope` 不算已验收。

## r1614B-1 · 目录身份摘要：排序+类型+精确名字字节的内容寻址；权限位另查，partial walk 不算身份（全文见 `references/knowledge-base.md` §r1614B-1；提升层：工具／工作流）
- 要点：目录身份用 `rea-directory-tree` v1，对“类型字节+长度前缀路径字节+文件内容 SHA-256/符号链接目标字节”的排序记录做 SHA-256；mtime/属主/权限位与列举顺序不影响。空目录也入账、链接不跟随、设备不打开；非 UTF-8 名或任一成员读不到即 `root_digest.status=partial` 且没有目录摘要，`root_sha256` 只是已见子项的规范摘要、不能当身份。可执行位/读写位不入根摘要，必须单独比。

## r1615B-1 · 视觉对照门禁：原始判决≠生效判决、收据绑哈希、强制放行要用户原话（全文见 `references/knowledge-base.md` §r1615B-1；提升层：工作流／工具）
- 分数与硬伤分开：高分/重试/已有旧图都不能抵消缺区；`raw-report.json` 留原始判决，`report.json` 加 `rawVerdict` 与门禁真正用的 `verdict`，`gate.ok/reasons` 列全部阻断，`blocking:null` 表示无归属阻断不可给该区开健康证明。
- 测量失败就写 `measurementsAvailable:false` 且不拿上一轮截图当当前证据；每次尝试清上一轮 raw/PNG/crops，被移除 region 不能留旧 crop；清理/写入失败一律关门，残余改名 `invalid-comparison-*` 并记隔离 manifest（不跟 symlink）。
- 收据 SHA-256 绑资产字节+region+comp，任一改动即失效；PNG 能解码不等于 plate 有效；资产通过后仍查渲染在场；`--force --reason` 必须直接引用用户对对照权威的降级授权，泛泛委托不算，解析器不能认证引文须调用方保留真实答复。

## r1615B-2 · Agent 配置 apply/undo 是写前事务：漂移即冲突、共享资源按 claim 计数（全文见 `references/knowledge-base.md` §r1615B-2；提升层：工具／工作流）
- 账号根显式传、不从项目猜；缺 server / `features.hooks=false` / 人改过 approval 模式分别 `server_missing`/`hooks_disabled`/`approval_drift` 拒；`/hooks` 与 folder trust 只报告不代答。
- 指令块被改过：undo 留原地报 conflict，apply 要覆盖非上次写且非本次请求的块→写前 `instruction_drift`；无 journal 但磁盘仍有本安装块/hook 条目→`journal_missing`，全无才 `removed:false`。
- 多账号共享物理文件按 claim 计数：文件仍等于上次写且无其它 claim 才还原原字节；共享 MCP server 最后一个 claim 释放才删。写用同目录独占 temp+fsync+hash 复核+原子 rename+写后验证；写前事务让 `recover` 只回滚仍在 before/after 态的目标，变了就报 conflict。`list` 只读无锁且不带路径/命令/账号根/正文。
