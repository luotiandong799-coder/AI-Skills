# Agent 能力装配

**一句话结论：能力面 = 指令（怎么做/何时查）+ 知识（什么是真的，按需检索）+ 工具（单个动作、参数三态、关键步骤做成可审计的 flow）；四样混在一起就是既贵又查不到、也留不下痕。**

> **[kb-split-v2] 2026-12-26 两层索引改造**：原有 94 节 / 164244 B 正文已**逐字外置**到 `kb/` 下 3 个分片（单片 ≤60000 B，节不被切断），本文件只保留原始说明 + 分片索引。查法：先在本表定位片号 → `Grep` 该片 → 读 1 节。原文字未改、只换路径。

## 分片索引

| 片 | 文件 | 节数 | 字节 | 首节 | 末节 |
|---:|---|---:|---:|---|---|
| 1 | `kb/001.md` | 35 | 59,298 | r1390A-1 · 指令管行为、知识管事实：知识按需检索，常变数据进活表，检索触发句必须写 | r1434B-3 · 归档这类高风险操作按"无其他运行者"fail-closed：枚举出错、 |
| 2 | `kb/002.md` | 36 | 57,392 | r1434B-4 · 绑定漂移要阻断而不是回退：禁用或连接/生命周期变化时，不悄悄换到默认  | r1570B-2 · 能力可见性不是执行守卫：`isAvailable` 读的是启动配置快照 |
| 3 | `kb/003.md` | 23 | 47,449 | r1571A-4 · 不可信邮件只交给"受限读者"：权限写在执行体上，并用一封自寄攻击邮件来 | r1617C-1 · 共享偏好不是覆盖写：每页 cursor 绑定 revision，冲突留 |

## r1397B-3 · 工具发现面：语义检索胜过翻目录，命中不够就返回空，不许凑（来源：Activepieces《Tool search》`https://www.activepieces.com/docs/mcp/tool-search`，180,493 B，2026-12-17 r1397B 实拉；逐串命中 `Tool search lets an AI agent find the right piece action or trigger by describing the task in plain language. Instead of paging through a catalog of hundreds of pieces, the agent calls` / `descriptions written specifically for agents. At query time the task description is embedded and compared against that index, and matches below a relevance threshold are dropped rather than padded` / `an empty result genuinely means nothing in the catalog fits, so the agent can say` / `Lexical catalog search — the tools stay available, but matches are keyword-based` / `If either is missing, tool search serves keyword mode instead of failing` / `The search index is built automatically on startup and kept in sync with the piece catalog`）
- **★工具多了不靠"全量挂载"，靠"按任务描述检索"**：目录上百个件时不翻页，agent 用**自然语言描述任务**检索动作/触发器；索引是**专为 agent 写的描述**的嵌入，查询与索引比相似度。
- **★阈值以下直接丢弃、绝不补齐**：低于相关度门槛的匹配被丢掉而不是"凑几条"，**空结果是真的没有**——agent 可以据此回答"目录里没有能干这事的件"，而不是硬用一个相似件。→ 判据：给 agent 的工具检索接口，宁可空也不许填充 Top-K。
- **★检索失败降级为关键词，不是报错**：向量扩展缺失时**保留工具可用性、切关键词模式**（先保证能干活），索引在启动时自动建并与件目录同步，无需手工维护。
- **★"知识告诉它能查什么，指令告诉它什么时候查"**：把"何时去检索"写进指令/提示，别指望检索层自己判断时机。
- **判重**：本节 r1394C-3 讲记忆注入面白名单，`knowledge-governance` 讲检索与分块；本条讲**工具目录的发现面**（语义检索/阈值不补齐/关键词回退/索引同步）。
- **提升层**：工具（工具发现接口）／工作流（"先检索再装配"的顺序）／可复用 Skill（工具多时的装配流程）。

## r1405A-3 · 能力包用一份清单声明全部依赖：技能二选一、共享件必须精确匹配、缺依赖的定时任务默认暂停（来源：同上批次实拉 `cli/templates.md`；逐串命中 `CLAW.md is the sole configuration entry point` / `Each entry selects either a bundled package-relative folder with `path`, or an exact ClawHub release with `ref` and `version`; do not combine those forms` / `Shared plugins and MCP servers must match existing declarations exactly or Add reports the conflict without replacing them` / `Automations start paused if a plugin needs setup or a required environment variable, HTTP header or MCP OAuth authorization is missing` / `An `every: 0m` declaration stays disabled`）
- **★单一入口、分区声明**：`CLAW.md`（前置 YAML + 正文=新 agent 的 `SOUL.md`）是**唯一配置入口**：`agent` 放本体设置，`skills`/`plugins`/`mcpServers`/`automations` 分层声明；退役键（`packages`/`profiles`/`metadata.openclaw.config`/`cronJobs`）**直接拒并给迁移指引**，不做静默兼容。
- **★技能条目二选一**：要么 `path:` 指向包内相对目录，要么 `ref` + `version` 指向精确发布版，**不可混用**；未声明的技能目录不安装、也不计入依赖。
- **★共享件冲突不替换**：共享插件与 MCP 服务器必须与既有声明**逐字匹配**，否则 Add **报冲突并原样保留**，让用户自己决定。
- **★缺依赖就暂停，不降级**：自动化在插件未配置、必需环境变量/HTTP 头缺失或 MCP OAuth 未授权时**以暂停状态落地**，勾选与提示词保留；已声明的投递（delivery）被接受但**不自动生效**，需装完后到设置里开；`every: 0m` 保持禁用；`HEARTBEAT.md` 转成区间自动化且要求 UTF-8、≤256 KiB。
- **★密钥用引用不是明文**：`env` 用 `${API_KEY}` 形式引用；远程 MCP 只声明 `headerInputs` 要求哪些头，Add 后**留空待填**。
- **判重**：`CLAW.md`、`headerInputs` 0 命中；`bootstrapFiles` 库内 29 处属引导文件概念，本条独有增量是**声明式依赖与"缺即暂停"**（独有 ≥45%），合并保留。
- **提升层**：可复用 Skill（能力包清单规范）／工作流（可复制 agent 的交付）。触发词：CLAW.md、sole configuration entry point、path vs ref、conflict without replacing、start paused、headerInputs、$ {API_KEY}。

## r1419A-2 · 模板包：发布 ≠ 可装，官方源 fail-closed，引用一律 `@publisher/slug`（来源：docs.openclaw.ai `clawhub/templates` 15,659 B，2026-12-18 r1419A 实拉；逐串命中 `Template publication and exact-name reads are available by default` / `Hosting a Template does not enable local preview or installation in OpenClaw` / `is also read as ` + "`@maker/release-brief`" + `; responses keep the stored package name` / `A scoped package's current publisher must remain active and match its scope` / `Revoking that designation does not by itself withdraw published artifacts` / `fails closed with ` + "`503`" + ` and ` + "`Cache-Control: no-store`" + ` / `applies its exact UTF-8 contents as the managed ` + "`SOUL.md`"）
- **★三件事必须分开：能发布 / 能读到 / 能装**。发布与按精确名读取**默认开放**，但"托管一个 Template 不等于在本机可预览或可安装"——**上架不等于启用**，启用是本地动作（检查、规划、同意、加入）。→ 判据：任何"我发布了所以别人就能用"的假设都错，要把**发布权**与**安装开关**写成两个独立状态。
- **★引用归一、存储名不变**：安装用发布者限定名 `@publisher/slug`（与 skill 同形）；未加 scope 存储的包（`release-brief` by `maker`）**也按 `@maker/release-brief` 读**，但响应里仍返回**存储名**。→ 判据：**引用是可解析地址，不负责改数据**；把归一后的名字写回存储会造成"同一包两个身份"，检索和去重全乱。
- **★scope 是活约束，不是命名糖**：带 scope 的包，其**当前发布者必须仍然有效并与 scope 一致**；发布者失活，包即不可解析。→ 判据：scope 等于把"谁负责"编码进名字，交接/转让必须改 scope，不能只改署名。
- **★官方源 fail-closed，且撤标不自动下架**：Official feed 只收当前被认定、且属于活跃官方发布组织的 `@openclaw/*`；**撤销认定本身不撤已发布物**，但现有非空 feed 会以 `503` + `Cache-Control: no-store` **关闭**，必须先发布一份当前空/新授权的快照才恢复服务。→ 判据：**身份失效时宁可整源不可用，也不继续供旧数据**；同时"撤标"与"下架"是两个动作，别指望前者替后者。
- **★包结构＝指针 + 清单 + 正文**：`package.json` 里 `openclaw.template: "CLAW.md"` 指向清单文件；`CLAW.md` 的 YAML frontmatter 是声明（`agent.id/name/description`、`categories`、`workspace.files`、`skills[{ref,version}]`、`mcpServers`、`automations`），**正文原样**作为新 agent 的 `SOUL.md`（逐字节应用 UTF-8）。→ 判据：清单管"装什么"，正文管"是谁"，两者不混写。
- **与既有条分工**：r1405A-3 讲 `CLAW.md` 作为唯一配置入口与"缺依赖即暂停"，本条讲**发布/分发侧的三态与官方源失效语义**；`publisher/slug`、`Official badge`、`Template 包` 全库 0 命中，重叠约 25%。
- **提升层**：可复用 Skill（分发与命名规范）/ 工作流（上架与失效处置）。触发词：Template 包、发布不等于可装、@publisher/slug、scope 一致性、Official feed、fail closed 503、SOUL.md exact UTF-8。

## r1433A-3 · 宽作用域不许放大：`all` 也要先派生显式有效集合，派生为空就保持空（来源：docs.openclaw.ai `plugins/architecture-internals/load-pipeline.md` 一手 20,727B；逐串命中 `resolveEffectivePluginIds` / `keeps the scope empty instead of widening` / `path-safety warning instead of an unrelated "unknown plugin" error`）
- **★"全都要"是最危险的作用域默认值**：宽作用域要按全部派生规则（配置启用/启动规划/渠道/槽位/自动启用）算一遍，算不出就空着，绝不实现为"跳过筛选"；规划器只靠 `activation.*` 与清单所有权排序去重，**不许 import 运行模块**。
- **★被拒候选必须带身份出诊断**：拒绝后仍输 plugin id（含从被拒目录清单解析出的 id），让配置方看到"该 id 被拒 + 路径安全告警"，而不是无关的 `unknown plugin`；全部被拒时安装/检查面须暴露告警与不安全路径。
- **判重**：`effective-plugin` / `unknown plugin` 0 命中；`activation` 137 处均属 hooks/激活词语境。**提升层**：工具（加载与作用域契约）／工作流（安装→规划→加载三段分工）。

## r1433A-4 · 安全门先于运行、清单只是控制面（来源：同上 *Safety gates* / *Manifest-first* 两段）
- **★门在打开入口之前**：三条拒因——解析后入口逃出插件根、路径或根目录世界可写、非内置插件属主与当前 uid/root 不符；世界可写的内置目录先 `chmod` 修复再复检，属主检查对内置来源整体跳过（不做提权式修复）。
- **★目录联接按身份验根**：Windows 下插件根可在 junction（含 Node 版本管理器前缀）之下，必须按目录身份解析并校验别名后才打开入口，文件仍须留在该根内。
- **★清单可读 ≠ 可运行**：manifest 是控制面（识别/声明/配置校验/UI/安装元数据），运行模块是数据面；`activation`/`setup` 仅元数据，不能替代 `register(...)` 或 `setupEntry`。
- **判重**：`manifest-first`、`世界可写` 0 命中；与 r1432B-3（加载后不生效）互补——本条讲执行前的门。**提升层**：工具（加载安全契约）／可复用 Skill（能力装配检查清单）。

## r1433B-5 · 安装根是持久安装态，不是缓存；`npm-pack:` 只证明安装形状（来源：docs.openclaw.ai `plugins/dependency-resolution.md` 一手 20,159B；逐串命中 `durable install state, not caches` / `deployment cleanup scripts must leave them in place` / `not, by itself, proof that the plugin is catalog-linked official content`）
- **★命名决定清理行为**：`~/.openclaw/npm/projects/<pkg>`、`~/.openclaw/git` 删掉即删掉**所有已装外部插件**，部署清理脚本必须原样保留；判断依据不是目录长相，而是"删后是否要重装"。
- **★证据三阶**：raw archive/path 安装（本地调试）< `npm-pack:`（证明受管包安装形状、校验 lockfile 元数据）< catalog-linked 官方安装（证明官方身份）。特权辅助、可信官方范围这类行为必须在可信安装路径验证，不能从本地 tarball 推断。
- **★手工 `npm install` 只算临时解封**：下次 install/update 会按包元数据重建项目，故不构成包验收证据。
- **判重**：`持久安装态` 0 命中；`npm-pack` 5 处仅"走同一受管根"（r863B），未涉证据分级。**提升层**：工具（安装根语义）／工作流（发布前验收三阶证据）。

## r1433C-1·2·3 · 撤下能力要"显示可滞后、执行必拒"，合并呈现不许压掉策略粒度，订阅靠事件不靠轮询
- **撤下即拒**：`isToolAvailable` 返回 false 就不构建该工具，但会话可能仍显示**先前钉住的旧定义**——那个定义不能执行已不可用的工具。撤能力的验收看"直接调用被拒"，不看"列表已刷新"。
- **粒度保留**：用 `toolRoutes` 把多个操作合成一个工具时，必须用 `toolMetadata.<tool>.policyOperations` 显式列出额外 operation id（如 `knowledge_history` 带 `["revision"]` 保住 `knowledge_revision` 独立策略名）。能合并 ≠ 可合并权限。
- **订阅语义**：`feature.watch(query,input,opts)` 只在首次订阅、命名事件、重连时取快照；`onChange`/`onError` 必填、返回 disposer、新刷新或视图销毁后**拒过期结果**、**不轮询**。

## r1434B-1·2·3·4 · 授权分三把锁、破坏性操作查不清就拒、绑定漂移只许阻断不许回退
- **三把锁分开**：目录开关（人看的）、`supervision.enabled`（agent 能用，默认关）、`allowRawTranscripts` / `allowWriteControls`（读内容 / 动手，各自默认关）。开一层不等于开全。
- **查不清就不做**：归档前必须确认无其他运行者；枚举出错、成环、超安全上限一律拒绝，且要覆盖未知客户端与状态竞态。
- **漂移只许停**：绑定每轮固定用同一条连接；禁用或连接/生命周期变化时阻断执行，**不回退**默认 harness——回退会静默改变数据归属与登录上下文。附加 home 只是发现/续跑来源，不是新会话目的地。

## r1434C-2·3 · 惰性入口省启动成本，窄契约面才是可依赖面
- **入口分层**：`setupEntry` 只放配置/配对面；禁用或未配置的通道只加载它，不加载完整插件。配置页的 promotion 契约（`singleAccountKeysToMove` 等）首次使用才加载。
- **依赖面判据**：只用窄 SDK 子路径，不碰 root barrel，不导入其他包的 `src/*`；内置插件在用的能力子路径（`image-generation` 等）**不自动是长期契约**——"为内部而存在"的面迟早会动。

## r1437A-1 · 工具集不是"按相关性挑出来的"，是"按前置闭包编译出来的"：漏一个传递前置整盘失败，多暴露一个高危算子就是漏洞（来源：arXiv 2612.24421 ClosurePlan，2026-12-15 提交，2026-12-19 r1437A 实拉；逐串判重 `ClosurePlan` 0 · `precondition closure` 0 · `2612.24421` 0）
- **★相关性排序破坏两个不变量**：① **可执行性**——计划里漏掉一个传递前置（典型是鉴权/取 token 调用），整条计划必然失败；② **最小权限**——按相似度选进来的算子可能包含破坏性动作，而本来有更安全的等价算子够用。把工具预选当成"文档检索"就必然踩这两条。
- **★正确形式**：在 token 预算约束下求"风险感知的 AND-OR 前置闭包"——选中的每个工具，它的传递前置必须一并入选；同层有多个等价算子时选风险最低的那个。该问题强 NP-hard，贪心闭包可以任意差。
- **★工程解法**：惰性割平面 MIP 求精确解；常规路径用 **LP 认证打包**（毫秒级），只在证书松时升级精确求解——即"绝大多数请求走廉价认证，少数不确定的走精确"。
- **量级**（5 个工具目录 × 7 个 planner）：无一个被选工具缺前置；AppWorld 任务完成率 **0.0% → 8.9–29.8%**；相对匹配的贪心闭包 Pareto 占优（高风险暴露 **−7.4–8.2%**，完成率不劣）；提示注入暴露 **63.2% → 29.2%**。
- **判据**：装配工具面时，先算闭包（"要用 A 就必须同时给 B"），再按风险裁；预算不够时删"高危且非必需"的算子，**绝不删前置**。查一遍"我给的每个工具，它依赖的那个调用给了吗"。**提升层**：工具（能力集编译）／可复用 Skill（闭包检查清单）。**触发词**：动作空间编译、前置闭包、可执行性、最小权限、LP 认证、注入暴露面。

## r1437B-3 · 多 agent 不是默认升级项：新骨干上单 agent（同等算力）追平或超过所有多 agent 系统，通常还便宜 3 倍、延迟低 3 倍（来源：arXiv 2612.28759，2026-12-17 提交；配套 arXiv 2612.28783 潜信道"无损≠有用"，2026-12-19 r1437B 实拉；逐串判重 `What Do Additional Agents Buy` 0 · `2612.28759` 0 · `latent communication` 0）
- **★受控比较的结论**：在推理、业务自动化、文档研究、软件工程四类任务上，用 Sonnet 5 / Gemini 3.8 Flash / Qwen3-235B 比较"优化过的单 agent（SAS）"与"多 agent（MAS）"——**新模型上 SAS 全部追平或超过 MAS**，通常成本低到 **1/3**、中位延迟低到 **1/3**；让优化器自由选择形态时，它**通常返回 SAS**。SWE-bench Lite、WideSearch、ADRS、SkyDiscover 上 SAS 也追平或超过已发表的人工设计 MAS（含号称 SOTA 的）。
- **★MAS 只在弱/旧骨干上赢**：Sonnet 4.6、Qwen3-235B 这类模型上 MAS 才胜出——机制是**新鲜子上下文**抵消了长轨迹里的早停与准确率平台期，不是"分工更聪明"。
- **★潜信道"无损≠有用"**：跨 agent 传 KV-cache/隐状态那类通道，训练-free 的做消融或打乱后准确率不变、内容解码成与问题无关的占位符、接收方几乎不注意它 → 退化成"昂贵的单 agent"；唯一带可解码信息的通道是**训练过**的，且效应跨任务变号、从不打败"直接用更强模型"、基线允许 CoT 后优势消失。
- **判据**：加 agent 之前先做**同算力的受控比较**（同一优化器能建两种形态）；只有在旧/弱骨干上、或比较显示新鲜上下文确实解开了平台期时才加。**提升层**：工作流（架构决策）／可复用 Skill（受控比较清单）。

## r1437C-1 · 技能"有没有被装载"是独立指标：单 prompt 生成的技能零增益，优化过的把装载率 45%→85%、成功率 54%→93%（来源：arXiv 2612.27552 acumen，2026-12-16 提交，2026-12-19 r1437C 实拉；逐串判重 `acumen` 0 · `2612.27552` 0 · `skill loading` 0）
- **★三指标一起量**：任务成功率 + **技能装载率**（模型是否真的去读了这份技能）+ 单次运行成本。只量成功率会把"技能根本没被加载"错记成"技能没用"。
- **★量级**（decoupler 包，Claude Fable 5.1 与 GPT-6 Astra 各自独立生成并优化，七个 Anthropic/OpenAI 模型评测）：从代码库**单 prompt 生成、不做迭代优化**的技能，相对无技能基线**没有显著提升**；用 Claude Fable 5.1 优化的技能把留出任务平均成功率 **54% → 93%**、装载率 **45% → 85%**，七个模型两个厂商全部提升且**单次运行平均成本没涨**；换 GPT-6 Astra 优化只到 **62% / 56%**——**优化模型本身决定成败**。
- **判据**：技能写完必须跑"装载率"这一项；装载率低先改 description 与触发时机，不是改正文。**提升层**：工具（装载率度量）／工作流（生成→失败反馈迭代→验证集选版→留出集验收）。

## r1438B-3 · 教技能的三条通道效力不同：笔记/示例只在"已经会做"时有增益（来源：arXiv 2612.28037《How Much Can Small Language Models Learn on the Job?》，2026-12-17 提交，2026-12-19 r1438B 实拉；逐串判重 `自写笔记` 0 · `on the job` 3 处均泛称，非同轴）
- **★先测"会不会"，再选教法**：6 个 0.8B–1.7B 模型、1,200 个多轮工具任务；本来就做不了多轮的那几个，从笔记/检索示例里几乎学不到东西，只有微调教得会。
- **★只有微调真教得动，且在真基准上缩水**：最高在"与练习同型"的未见任务上 +56 点，换到 BFCL 收益锐减。
- **★拿专家答案微调有副作用**：教会模型"没有合适工具也硬调"，并损害推理模型的其它能力。
- **判据**：给 agent 加技能文档前先确认它已具备基础能力（不会就先补能力，再谈技能）；用笔记/示例"教"，只在已会做的任务上指望增益。**提升层**：可复用 Skill（能力注入方式选择）／工作流。触发词：on-the-job learning、自写笔记、检索示例、LoRA、技能注入、能力前置。

## r1439A-3 · 装配示例前先测"可观测性"：输入里没有判断所需的信息，这条示例在教猜（来源：arXiv 2612.29411《What Your Policy Cannot See: Robot Data Curation via Observability Estimation》(FOCUS)，2026-12-17 提交，6 个操作任务（2 仿真 4 实机），2026-12-19 r1439A 实拉；逐串判重 `条件互信息` 0 · `observability score` 0）
- **★可观测性＝输入是否含"决定正确动作"所需的信息**：量法是条件互信息——在已给输入之外，另加一路观测是否还能预测动作。得分低＝这条示范的动作无法从输入推出来。
- **★按分排序再筛，不是全收**：只保留 **60%** 示范重训，闭环成功率平均 **+20.5pp**；分数排序与人类"这条看不看得懂"的判断一致。
- **判据**：装配能力包收示例/案例/参考条目时逐条问"照它给的输入，能不能唯一推出它给的输出"。推不出＝这条教的是猜，删；只在正文补一句"按经验处理"也算没给信息。诊断用删除实验：去掉某一路输入，输出是否仍可确定。
- **提升层**：可复用 Skill（装配前质检）/ 工作流（示例筛选）。触发词：可观测性、示范筛选、输入是否够、条件互信息、教猜。

## r1440C-2 · 检索能力按需"现造工具"，别先定死一套固定工具（来源：arXiv 2612.28403《ContextForge》，2026-12-17 提交，168 个函数版本 / 30 个开源项目，2026-12-19 r1440C 实拉；逐串判重 `按需生成检索工具` 0 · `on-demand context` 0 · `tiered adjudication` 0）
- **★证据需求逐案变化，固定工具集必然错配**：预定义的静态分析规则/固定检索工具要么给不到关键证据，要么用无关信息干扰；做法是**从假设出发先列"要判它需要哪些证据"，再当场生成检索工具**（拼项目文档/配置与源码两路），用上一轮反馈决定下一轮取什么。
- **★分层裁决**：证据收集与最终判定分开——收集阶段不限工具形态，判定阶段按层收敛，避免"边找边下结论"。
- **判据**：装配能力时先问"我需要什么证据"再问"我有哪些工具"；工具清单固定且反复出现"缺证据"时，应把"生成检索工具"作为一项能力而不是例外。**提升层**：工具（按需生成）/ 工作流（假设—证据—裁决三段）。触发词：ContextForge、按需获取上下文、迭代生成工具、分层裁决。

## r1443A-3 · 新工具要"缝进既有调用面"：单给一个导航接口，agent 不会主动切过去（来源：arXiv 2612.29124《SWELSP: Symbol-Indexed Navigation for Efficient Coding Agents》，2026-12-17 提交，2026-12-19 r1443A 实拉；逐串判重 `符号索引` 4 处均为旧文 AST 索引，无"注入既有输出"口径）
- **★只提供工具不等于会被用上**：把 LSP 符号导航做成一个独立接口，agent 在既有搜索/读文件流程里不会主动去调，开销照旧。
- **★改为注入既有输出**：在 bash 结果旁自动附符号标识符（`def`/`ref` 可直接引用的 id），agent 用现成命令就能按符号取定义与引用，不需要新增依赖、辅助模型或专用分析管线。
- **★实测**：SWE-bench Multilingual API 成本降 **10.1–21.3%**，SWE-QA 降 **19.8–29.6%**，任务表现不降；每解一题成本低于 Serena / AiderMap。→ 判据：装配新能力先问"能不能做成既有命令输出的一部分"，而不是新增一个要 agent 记得调的工具；上线后看"中间搜索次数 / 窗口读次数"是否真降。**提升层**：工具（输出增强）／工作流（能力注入点选择）。触发词：SWELSP、符号注入、既有调用面、API 成本。

## r1444B-1 · 工具契约改了"单位/口径"而函数名没改，旧调用历史会把首次调用带偏；加过期标注没用，要改写成新口径视图（来源：arXiv 2612.28359《Old-Unit Tool Histories and First-Call Encoding Errors After a Contract Upgrade》，240 任务 × 8 个单位换算方向 × 7 种历史条件，Qwen2.5-3B / Llama-3.1-8B，2026-12-19 r1444B 实拉；逐串判重 `old-unit` 0 · `单位变更` 0 · `2612.28359` 0）
- **症状**：契约升级（如参数从 mm 改 cm）但函数名/字段名不变，上下文里留 3 条旧单位调用 → 首次尝试沿用旧编码 **72.3%（Qwen2.5-3B）/ 83.3%（Llama-3.1-8B）**；只留 1 条就明显低、3 条最高，细→粗换算最严重。清空历史或换成等长无关历史 → **0.0%**。
- **无效做法**：给旧回执追加"已过期"标注——Qwen 上仍大量残留、Llama 上零改善。
- **有效做法**：把历史工具调用**归一化重写成新口径视图**（0% / 降九成）。落法：改工具单位/口径时同一批改历史回执并重放一条样例；不能改就清空该工具的历史，别只加注记。

## r1444C-2 · harness 是"能力替代品"不是拐杖：把有确定规范的决策搬进可审查代码，模型只留"剩余随机决策"（来源：arXiv 2612.27703《Harness engineering as a capacity substitute for small language models on commodity hardware》，KEEL 六层参考架构 + 0.8B–4B 五模型消融，2026-12-19 r1444C 实拉；逐串判重 `KEEL` 0（旧命中为同名缩写）· `2612.27703` 0 · `残留角色` 0）
- **形式化定义**：harness = 上下文函数 + 动作接口 + 控制策略 + 验收函数；**模型残留角色 = 在 harness 下仍然随机的那些决策**。凡是能用确定性规范写死的，就搬到可审查软件里，而不是写进提示词求模型照做。
- **数**：裸 text-to-SQL 17–37% → 全 harness 75–85%（0.8–2B）；3–4B 增益缩到 16–17 点；**带 harness 的 1B 比裸 4B 更准、延迟约 1/4**；单是确定性时间归一化就能拉一截。
- **落法**：装配新能力时先画四件（上下文从哪来/能做什么动作/什么条件下停/怎么判合格），再决定哪一步交给模型；"这一步必须由模型判断"要能说出为什么不能写成规则。

## r1445A-3 · 让 agent 先"预测工具会返回什么"会伤控制：长观察按长度比把动作梯度挤掉，闭环成功率掉 14 个百分点（来源：arXiv 2612.28456《When Predicting the Environment Hurts Control》，2026-12-17 提交，ScienceWorld/ALFWorld/InterCode-SQL + 1,509 个预注册隐藏任务，2026-12-19 r1445A 实拉；逐串判重 `observation supervision` 0 · `2612.28456` 0 · `预测环境` 0）
- **★"先预演再执行"不是免费的**：把环境观察和动作一起监督时，序列级 token 池化会按长度比给观察更大权重，长观察把动作的更新挤出去——ScienceWorld 三 seed 成功率因此掉 14.05 个百分点。
- **★真要用，必须两件事同时做**：动作与观察的损失各自平均（解耦），且观察目标必须与真实执行对齐；错库不匹配在未见 SQL 库上再掉 4.48 个百分点。
- **★对个人用户的直接做法**：工具调用直接执行、再读返回值；"预演"只留给不可逆操作，且只列**检查项**（会改什么、能不能回滚），不预测返回值。
- **判据**：如果一段流程里出现"先猜工具输出、再决定是否调用"，一律改成"先调用、按返回分支"；只有不可逆且无法回滚时才保留预演，且预演内容不得进入评分/验收。
- **提升层**：工作流（多轮 agent 的监督与分支方式）/ 可复用 Skill（工具调用规范）

## r1446C-1 · "该不该答"要靠证据消融校准：把图/检索结果去掉或改错来训，单一固定阈值就能决定答或弃答（来源：arXiv 2612.29107《On Confidence Estimation in Knowledge-Based Visual Question Answering》，2026-12-17 提交，3 个 VLM × 3 个 KB-VQA 数据集，2026-12-19 r1446C 实拉；逐串判重 `消融对照` 1 处属技能消融旧文，非同轴 · `弃答阈值` 0 · `2612.29107` 0）
- **★模型自报的"有把握"分不清"真知道"和"看着像知道"**：检索型问答里，模型会带着检索到的文本自信地编。有效的置信判断器不是问模型，而是在**证据被抽掉/被改错**的对照输入上训练——图像置黑、检索上下文移除或替换。
- **★校准要在"证据完整→完全没证据"整段上做**：从 oracle 上下文到无上下文都要校准误差低，才算可用；只在有证据那一段校准，等于只会判断简单情况。
- **★一个固定阈值就能上线**：校准好的判断器配单一阈值做"作答 / 弃答"，比调一堆启发式规则稳。
- **判据**：给 agent 加"该不该答"闸门时，先造三类对照（无证据、错证据、部分证据），在整段上量校准误差，再定阈值；不要用模型自述置信度当闸门。
- **提升层**：工具（置信/弃答闸门）/ 工作流（检索型任务的作答纪律）。触发词：ablation-calibrated confidence、serve-or-deflect、弃答阈值。

## r1448C-2 · 自动筛选器只能当"召回器"不能当"判定器"：召回 93% 而标签精度 22%，每条判定必须带证据并进人工复核（来源：arXiv 2612.27548《Discovering Open Source Software for Social Good with LLM Agents: A Curated Dataset》，2026-12-17 提交，10,000 个 GitHub 项目、人工复核 450 个新项目，2026-12-19 r1448C 实拉；逐串判重 `2612.27548` 0 · `召回器` 0 · `OSS4SG` 0）
- **★高召回是可以做到的，高精度不行**：LLM agent 逐仓调查、判"是否符合标准"、打标签并记证据，识别出 **93%** 已知项目、标签回收 **77%**，但标签精度只有 **22%**——多数标签是错的，只是没漏掉。
- **★职责要分开**：自动管道负责"把候选捞全"，人负责"判是不是"；每条判定带证据字段（查了什么、看到什么）才有复核价值。人工复核从 10,000 个里确认出 450 个，效率来自初筛而非自动判定。
- **★别拿下游指标反推判定质量**：被接受的 166 个活跃项目复捐率中位 **75.0%**，与已知集 74.9% 几乎一致——说明"捞到的样本分布像"，不等于"每条标签对"。
- **判据**：筛选题（仓库/文档/候选人是否符合标准）先报召回与精度两个数；精度 <50% 时输出必须进人工复核队列，不得直接采信；结论按"候选池 + 证据 + 复核状态"三栏给。
- **提升层**：工作流（候选筛选）/ 可复用 Skill（召回器—判定器分工表）。触发词：recall vs precision、候选池、证据字段、人工复核、召回器定位。

## r1479A-3 · 别问 agent "你还需要什么能力"，要问"你在哪一步执行卡住了"：给它看前置能力前沿，它自主选前沿项 ≤20%；把选择交给依赖模型，完成率 8.3%→56.7%（来源：arXiv 2612.22756《ActiveTool Discovery and Retrieval for LLM Agents: From Relevance to Execution》，2026-12 提交；ToolDerive / PlanBench-XL / MCP-Atlas 实测，2026-12-20 r1479A 实拉摘要；逐串判重 `2612.22756` 0 · `Prerequisite Exposure-Selection Gap` 0 · `前置能力` 仅 1 处泛述）
- **★核心判据**：能力发现要拆成两件事——**选哪个能力**（target selection）与**怎么把查询写出来**（query rendering）。把 frontier 摆出来让模型自己挑，各模型家族/各推理档位下**选中前沿项的比例 ≤20%**；同一批任务加一句显式指令升到 **77%**。
- 更硬的做法（EGCA）：**从执行依赖反推**——执行卡在哪，就识别那个"缺失的输入要求"，再去找能供给它的能力，不预编译依赖图。固定执行状态、同款查询渲染下，执行反推的目标比匹配对照找回更多缺失工具。
- 量化：把 target selection 从"给模型前置信息让它选"换成"依赖模型决定"，PlanBench-XL 完成率 **8.3%→56.7%**；20 次检索上限下 ToolDerive 解 **70.7%**（BRIA 17.3% / MCP-Zero 13.3%）；MCP-Atlas 平均 claim 覆盖 **79.7%**（40.1% / 54.7%）。
- **做法（可搬到我自己的委派与工具选择）**：①委派时不给子 agent 一张"候选能力清单"让它挑，而是把当前卡点写成"缺什么输入/什么产物"；②能力库索引按**它能供给什么**建，不按"它是什么"建；③检索失败先回看是"目标选错"还是"查询写错"，这两类要分开修。
- 全节全文见 `references/r1479A-3_执行依赖反推能力检索.md`
- **提升层**：工作流（委派与检索决策）/ 工具（能力索引结构）

## r1479C-3 · 弃权阈值随候选池 K 漂移：库越大固定阈值越不准，置信度用"第一名与候选分布的分隔"（来源：arXiv 2611.25754《ADAPT: Adaptive Decision and Abstention with Pool-Size-Aware Thresholds for Service Routing》，2026-12 提交，2026-12-20 r1479C 实拉 abs 摘要）
- **★阈值不是常数，是候选池的函数**：检索式路由在候选池从 K 变到 K+n 时，**置信度分布系统性平移**，固定弃权阈值随之失准（原文："the confidence distribution changes systematically with candidate-pool size K, making fixed abstention thresholds increasingly miscalibrated"；摘要未给具体数字）。
- **★置信度用分隔度，不用绝对分**：ADAPT 取**最高相关分与候选分数分布之间的间隔**当路由置信度，并给出**K 感知阈值**——加服务/加技能不必重训分类器即可自适应；无合适候选时退回通用路径（显式 fallback）。
- **判据**：① 技能库/工具集扩容后必须**重标阈值**，沿用旧阈值等于隐性降低门槛；② 弃权判据写"top1 与分布的间隔"，不要写死某个绝对分数；③ 把 K 与阈值的对应关系登记成表，每次扩容复算一次并留痕。
- **判重**：`2611.25754` / `ADAPT` / `pool size` / `score separation` 全库 0（`K-aware` 命中均为 CJK-aware / NTK-aware 异命题）。
- **提升层**：工作流（扩容后重标）/ 可复用 Skill（K↔阈值登记表）。触发词：候选池大小、弃权阈值漂移、K 感知阈值、分隔度、扩容重标。

## r1480A-3 · 状态型工具的"什么都不做"必须写进契约：省略字段是保持还是重置，描述不写清就差 26.7 点（来源：arXiv 2611.41768《Nothing Is Harder Than Nothing, Until You Write It Down: Absence Conventions in Stateful Tool Use》LeaveItOutBench，5 个预注册模型 × 120 个留出任务族；2026-12-20 r1480A 实拉 abs；双键判重 `2611.41768` 0 · `LeaveItOutBench` 0 · `Absence Conventions` 0 · `省略即重置` 0）
- **★测什么**：工具更新一条记录时，**字段不出现**可能表示"保持不变"，也可能表示"重置为默认"；基准成对构造任务，只改这一条更新规则，请求、schema、目标状态完全相同。
- **★核心差**：五模型 120 族实测，常规规则下精确准确率 **76.2%**，反向规则（省略=重置）下 **49.5%**，差 **26.7 点**。在 32 个"省略"任务族上更极端：省略=保持 **76.9%**，省略=重置 **3.8%**——模型几乎默认"省略=不动"。
- **★怎么修**：**定义操作 + 给规则表**，反向规则下准确率 **+39.8 点**（不给示例）／**+43.7 点**（给示例）。后续单独在 Qwen3-14B 上试两种"显式操作"界面，比"全量文档"只多 **5.8 / 6.7 点**，未达预注册的 8 点门槛——说明**结构化的规则表比堆文档有用，但别指望它包治**。
- **★判据**：① 状态型工具（更新记录/改配置/写表）的契约里，每个可选字段都要写明"不传=保持"还是"不传=清空"；② 空串、`null`、假值、等于默认值，四种情形分别定义，别用一个"可选"糊过去；③ 验收要区分**存储值**与**继承默认值**，只看最终显示会把两者混掉；④ 给规则表 > 给长篇说明。
- **提升层**：工具（工具契约设计）／可复用 Skill（状态更新字段语义表）。触发词：省略字段、保持还是重置、缺省约定、空值语义、规则表、76.9 vs 3.8、LeaveItOut。

## r1480B-1 · 工具目录超过几十个就要"剪枝+按需检索"：60–443 个 schema 能把请求撑到 +12.4 万 token、选错率崩，且每轮换工具集会打坏前缀缓存（来源：arXiv 2612.12523《Tool-Prune: Calibrated Schema Pruning, Confidence-Gated Tool Routing》，v0.4.0 开源 JS/Python 库；Gorilla BFCL_v3_multiple 200 条单目标查询 × 443 个工具；2026-12-20 r1480B 实拉 abs；双键判重 `2612.12523` 0 · `Tool-Prune` 0 · `schema pruning` 0 · `置信门控分发` 0）
- **★三档病理**：直接把 MCP/SDK 全量目录挂上去 → 每次请求 **最多 +124k token**；小参数本地模型上**工具选择准确率崩**；且**每轮变动工具集**会破掉服务商的前缀缓存（省下的钱又被缓存失效吃掉）。
- **★三级执行**：① 离线检索器（1024 维，schema 加权特征 + 语料 IDF Count-Sketch + Fast Walsh-Hadamard 旋转 + 4-bit PolarQuant + 1024-bit QJL 残差校正），100 个工具上 **0.04ms（Rust SIMD）/ 0.106ms（纯 JS）/ 0.93–1.45ms（纯 Python）**；② 端侧小决策模型（WebGPU/WASM）；③ 云端校准选择概率 + 两段式 TurboQuant Top-200 候选。
- **★数**：200 条单目标查询、443 个工具上，离线检索 **Top-1 99.0%**、100 工具 **Top-5 99.0%**、443 工具 **Top-5 96.5–97.5%**。
- **★两个闸**：**不确定度落差过滤器**动态定候选集，域外闲聊**直接返回空**而不是硬选一个；**置信门控分发**在置信度过 **τ=0.85** 时不调模型、直接路由。
- **★判据**：① 工具数上到几十个就别再全量注入，改"检索候选 5–20 个"；② 工具子集要**稳定排序/固定分组**，别每轮随机打乱——前缀缓存比省 token 更值钱；③ 域外请求允许返回空集，"必须选一个"是错误默认；④ 高置信路由直接执行、低置信才升级到模型判断。
- **提升层**：工具（工具目录治理）／工作流（路由与门控）。触发词：工具太多、schema 剪枝、124k token、Top-1 99%、置信门控 0.85、域外返回空、打坏前缀缓存。

## r1480B-3 · 开发力气该花在"知识包"而不是编排层：把四个多 agent 科学系统的知识抽成可直接调用的单元，交给单个编码 agent 就能复现原实验（来源：arXiv 2612.15769《Portable Units of Knowledge for Framework-Free Scientific Agent Systems》，3 个原子模拟系统 + 1 条同步辐射光束线；2026-12-20 r1480B 实拉 abs；双键判重 `2612.15769` 0 · `Portable Units of Knowledge` 0 · `PUK` 0 · `知识包` 7 处均为泛称无"可移植单元"口径）
- **★分工变了**：现代编码 agent 自带**规划、工具选择、错误恢复、会话管理**，手写领域专用编排层的收益已经很低；真正缺的是**领域知识与任务级能力**。
- **★PUK 是什么**：框架无关、可直接调用的知识打包单元（科学语境 + 完成任务所需的步骤/工具用法），一个包能独立被任何 agent 调用，不绑工作流引擎。
- **★实证**：从 4 个现有多 agent 科学系统里抽出 PUK，直接暴露给**单个**编码 agent、**去掉原编排**，复现实验与原始系统一致；第二部分研究"从零造一个 PUK 需要多少人工监督"（分子动力学为例）。
- **★判据**：① 新任务先问"这是知识缺失还是编排缺失"，多数是前者；② 写技能时按"可被任意 agent 直接调用"打包（输入/产物/成功判据自带），不要绑某个框架的节点；③ 已有系统要复用，优先抽它的知识而不是复刻它的编排；④ 造包的边际成本要单独计（人工监督量是隐性成本）。
- **提升层**：可复用 Skill（知识包形态）／工作流（少写编排）。触发词：知识包、PUK、框架无关、别写编排层、单 agent 复现多 agent、人工监督成本。

## r1480C-2 · 跨 CLI 与 MCP 交接要携带"已花的额度和数据标签"：返回后再走几步，最少需要区分的状态数从 5 涨到 41、再到 626（来源：arXiv 2612.18401《How Much Delegation State Must Language Model Agents Carry Across CLI and MCP Calls?》，728 组等额配额 + 7,680 组受限返回配置 + 97 个 AgentDojo 任务回放；2026-12-20 r1480C 实拉 abs；双键判重 `2612.18401` 0 · `delegation state` 0 · `委派状态` 0 · `握手状态` 0）
- **★两次检查都通过，合起来仍然越权**：本地文件权限（操作系统管）与远端 MCP（HTTP 授权令牌管）各自都合规，但"同一份文件被发两次"已经超出用户授予的额度。
- **★必须携带的不是"权限"，是状态**：每次交接要带上**已经花掉的配额**、以及**私有/不可信输入的标签**；执行者按自己的权限执行即可，但不能失忆。
- **★状态数会爆**：在收件人配额相互独立的策略下，若两个执行者都不能查历史记录，返回之后再走 0 / 1 / 4 步，最少需要区分的状态数是 **5 / 41 / 626**；728 组等额配额与 7,680 组受限返回配置验证了这个分区。
- **★判据**：① CLI 与 MCP 混用的流程，交接结构里要有 `spent_quota` 与 `data_labels` 两个字段，别指望执行者自己回忆；② 返回后每多一步，要携带的状态组合是指数级增长的——要么**集中记账**（一个可信账本），要么**限制返回后的步数**；③ "两边各自鉴权通过"不能作为合规结论，要按**累计效果**判；④ 不可信来源的标签一旦贴上，跨执行者保留，不得因"换了工具"而清零。
- **提升层**：工具（鉴权与配额）／工作流（跨接口交接契约）。触发词：跨 CLI 与 MCP、配额已花、数据标签、最少状态数 626、两次检查都过仍越权、集中记账。

## r1481B-2 · 长会/长文摘要别端到端压缩：把"查询条件"和"阅读计划"先定下来，检索与摘要各司其职（来源：arXiv 2611.09349《ReSUM: Reasoning-Driven Multi-Agent Framework for Query-Focused Summarization》，会议长转写 + 稀疏关键信息场景；2026-12-20 r1481B 实拉 abs；双键判重 `2611.09349` 0 · `ReSUM` 0）
- **★端到端为什么不行**：把"检索—取证—写摘要"压成一趟，遇到口语化转写、长篇幅、话题跳转就会**漏关键信息或编**（论文点名 GPT-4-mini、Gemini 也有此问题）。
- **★拆法**：先由规划者按查询出"阅读计划"，再分别派给**查询条件化的检索器**与**计划条件化的摘要器**；两者都按"查询 + 计划"双条件工作，不做无目标的全篇扫描。
- **★副产品**：条件化之后**无关探索显著减少**，长上下文更稳。
- **★判据**（单人也能用）：① 开会/长访谈先写清"我要回答哪几个问题"再读；② 检索只找与问题相关的片段，不逐段摘要全文；③ 摘要按问题逐条作答，答不了的标"未提及"，别用相邻内容补；④ 计划变了要重出计划，别沿用旧计划继续读。
- **提升层**：工作流（长文/会议摘要流程）。

## r1580B-2 授权按工具身份，不按名字：别名匹配会越权
- 见 references/knowledge-base.md §r1580B-2（授权按工具身份不按名字，别名撞名即越权）。

## r1584C-4 · 热重载的边界：新任务用新配置，在飞任务沿用原配置，不得中途换（来源：docs.openclaw.ai/releases/2026.12.19（Plugins 段，Gateway 不重启重载插件时在飞工作保留原设置条）；逐串命中 `plugins using outdated settings or failing to reach a replaced plugin`／`Work already in progress keeps its original settings`；全文见 references/knowledge-base.md §r1584C-4，本行仅留路由）
- **r1587B-5** 内置 MCP capture 不得覆盖本次运行选定的工具限制与登录方式；读不到选定设置就失败（来源：openclaw releases 2026.12.11 §Models and Providers；逐串命中 `Fixes bundled MCP capture overwriting the tool restrictions and sign-in method selected for a Gemini CLI run. If OpenClaw cannot read the selected settings, the run fails instead of using older settings`）→ 全文见 references/knowledge-base.md §r1587B-5；本行仅留路由。
- **r1589A-4** 被能力上限钳制时报告请求/上限/生效三值，并点名是哪套配置施加的（来源：openclaw releases 2026.12.20 §Models and Providers；逐串命中 `Distinguishes a model profile’s preferred reasoning level from one you requested when the model supports only a lower level` / `Shows which profile the CLI used for a completed turn` / `omits the profile if the prompt opted out or replaced the system prompt`）→ 全文见 `references/knowledge-base.md` §r1589A-4；本行仅留路由。
- **r1589B-2** 精确模型名必须赢过别名：别名排在前也不得改账号（来源：openclaw releases 2026.12.19 §Models and Providers；逐串命中 `Fixes media requests using the wrong account when an alias appears before the exact model name in your settings` / `This could send a work transcription to a personal account`）→ 全文见 `references/knowledge-base.md` §r1589B-2；本行仅留路由。
- **r1590B-5** 本地「auto」默认值不要原样透传给下游枚举——应省略字段（来源：openclaw releases 2026.12.8 §Models and Providers；逐串命中 `Fixes Deepgram Flux Multilingual (`deepgram/flux-general-multi`) sending `language_hint=auto` when the shared audio language is set to `auto`, omitting the hint so automatic language detection can run while keeping explicit hints intact.`）→ 全文见 `references/knowledge-base.md` §r1590B-5；本行仅留路由。
- **r1591C-5** 给机器读的 JSON 结果里不许混交互提示；非交互的登录/登出要直接告诉人缺哪个插件、怎么装（来源：openclaw releases 2026.12.20 §Plugins and Integrations；逐串命中 `Keeps plugin installation prompts out of JSON results for directory and channel capability checks. Noninteractive channel sign-in and sign-out now explain how to install a missing plugin.`）→ 全文见 `references/knowledge-base.md` §r1591C-5；本行仅留路由。
- **r1592A-3** 异步启用的技能不得回填进已改过的草稿：晚到的装配结果只对发出请求那一刻的输入生效（来源：openclaw releases 2026.12.15 §Native Apps（PR #219468）；逐串命中 `no longer inserts its command unexpectedly / After sending, you may need to select the skill again`）→ 全文见 `references/knowledge-base.md` §r1592A-3；本行仅留路由。
- **r1592C-5** 点名应用的插件推荐只给标题里点名该应用的官方插件；没有匹配就建议按能力搜或给精确包名（来源：openclaw releases 2026.12.12 §Plugins and Integrations（PR #216403）；逐串命中 `official plugins that name the app in their title / suggests searching by capability or giving the exact package name`）→ 全文见 `references/knowledge-base.md` §r1592C-5；本行仅留路由。
- **r1593A-2** 乐观保存三态：先预览、被拒回滚并保留草稿可改、刷新失败留已保存+Retry（来源：openclaw releases 2026.12.15 §Web UI（PR #217596 / #217601 / #217578）；逐串命中 `the usage label previews your new account name as soon as you save, then reverts and leaves your draft editable if the rename is refused / The model picker previews stars and reordering in Favorites as you save, reverses rejected edits and keeps saved changes visible with Retry if refreshing fails / the row leaves Archived immediately and returns with an error if the Gateway refuses the request`）→ 全文见 `references/knowledge-base.md` §r1593A-2；本行仅留路由。
- **r1600C-1** 连接验证通过≠鉴权可用：提示 Authentication was not exercised 时必须用真实任务类型实测（来源：Dify docs 2026-12-25 r1600-C 实拉 https://docs.dify.ai/en/cloud/use-dify/build/new-agent/external-agents.md；逐串命中 `Connection verified. Authentication was not exercised.` / `with the kind of task your workflows will send`）→ 全文见 `references/knowledge-base.md` §r1600C-1；本行仅留路由。
- **r1600C-4** 删外援要重绑并重发布；在一处选替代会默认把同工作流其他用过它的节点一并切过去（保留各自设置）（来源：Dify docs 2026-12-25 r1600-C 实拉 https://docs.dify.ai/en/cloud/use-dify/build/new-agent/external-agents.md；逐串命中 `removes the agent for good` / `the other nodes in that workflow that used the deleted agent switch to it too, and keep their settings` / `Also connect other unconnected nodes`）→ 全文见 `references/knowledge-base.md` §r1600C-4；本行仅留路由。
- **r1608A-3** Dify 文档 Metadata 生命周期：内置字段默认关闭、生成后不可改（5 个内置字段）；自定义字段名限小写/数字/下划线且类型建后不可改；删除分 Panel 全局/Editor 选中/文档详情单文档；批量 Apply to All Documents 默认只更新已有该字段的文档（来源：Dify docs 2026-12-25 r1608-A 实拉 https://docs.dify.ai/en/cloud/use-dify/knowledge/metadata.md 16,983B `926383904b64`；逐串命中 `Disabled by default; requires manual activation` / `Fields and values cannot be modified once generated` / `lowercase letters, numbers, and underscores only` / `Deleting a field deletes it and all its values` / `Unchecked (Default)`）→ 全文见 `references/knowledge-base.md` §r1608A-3；本行仅留路由。

- **r1608C-1** Chat Web App：Chatflow 发布即得响应式对话应用，跨会话保上下文；前置表单必填齐才激活 Start Conversation（每个字段都加摩擦，只问能改善回答的）；每条会话线程独立 memory/context，支持 Start new / Pin / Delete；每条回复自动生成 3 个语境相关追问；STT 麦克风实时转写可编辑、浏览器需授权；知识库引用显示在回复下方可点击（来源：Dify docs 2026-12-25 r1608-C 实拉 `publish/webapp/chatflow-webapp.md` 6,798B `2130758d654a`；逐串命中 `Each conversation thread maintains its own memory and context` / `Every form field adds friction` / `System generates 3 contextual next questions after each response` / `Start Conversation button activates only after required fields are filled`）→ 全文见 `references/knowledge-base.md` §r1608C-1；本行仅留路由。
- **r1612C-1** MCP 目录成本只能在真实 harness 配对实测：`tools/list` 字节数不是 token；`enabled_tools` 只过滤客户端发现后的目录、不缩服务端清单；失败配对显式排除不得记 0 成本（来源：GitHub `morluto/rea` `docs/mcp-catalog-evaluation.md`，8,695 B，SHA `c47c59a190b62fad99fe6e37db43e3b6a2c7d0df`，2026-12-25 r1612-C 经 GitHub MCP 实拉；逐串命中 `tools/list JSON byte count measures transport size` / `enabled_tools filters the catalog after client discovery` / `Failed pairs are explicit and excluded from the median`）→ 全文见 `references/knowledge-base.md` §r1612C-1；本行仅留路由。

## r1617C-1 · 共享偏好不是覆盖写：每页 cursor 绑定 revision，冲突留成 alternative 并靠 operation_id 幂等；终态回执不腾退，10,000 次后新编辑永久堵死（来源：omnigent-ai/omnigent `docs/shared-preferences-api.md`，SHA `7ff8d69aebf8d623c1664b9736861e10e8266d83`）
- **★按 revision 快照分页 + 乐观版本**：`GET /v1/preferences/shared` 返回 protocol version 1、identity、namespace revision、entries、unresolved conflicts、next_cursor；`limit` 1–100。cursor 绑定 namespace+revision，翻页间有任何编辑提交就 409：丢弃已收页从第一页重来，每页内部一致，只发布同一 revision 的完整快照，绝不采用部分页。写操作必须用新 UUID `operation_id`（重试同一操作保留原 ID）、返回的 identity、`expected_version`；同一 operation_id 换 body 409 且不落盘，重试原样返回原结果（含旧 revision），客户端不得拿旧回执覆盖新状态。
- **★冲突是替代方案不是覆盖**：每次消耗的操作返回 `applied`（版本前进）/ `unchanged`（值已是当前值，即使 caller 版本较旧，版本不动）/ `conflict`（当前值继续生效，提交的操作成为 conflicts 里的 durable alternative）；独立 key 各比自己的 version。解决冲突要读最新快照，用当前 version、选中的值和冲突 operation ID 列表 `resolves` 提新操作，只移除点名的 alternative；stale resolution 再产生冲突并保留原项。missing/wrong-key conflict ID、future version、限额耗尽均 409 且不消耗操作；foreign identity 403，malformed 422。
- **★有界记录与不可逆堵死**：整条存储记录 >16,000 bytes 返回 400 `invalid_input`（即使 value 单看够小），不提交但 operation_id 可用更小请求重试。v1 每 user/workspace 限 512 个 distinct keys（含删除）、128 个未解冲突、10,000 个 consumed operations；每个 `{"value":...}` JSON 编码 ≤8,192 UTF-8 bytes，名称 ≤128 字符。receipts 与 deletions **不过期**；到 10,000 次后所有新 ID 永久被拒（连 unchanged edit、冲突解决都拒），读与相同重试仍可用、open conflicts 可见但无法解——没有 retention/compaction 与有界账号删除前，这不是可扩展的长期配置协议。
- **判重与提升层**：`shared_preferences_authority_id` / `expected_version` / `10,000 consumed operations` / `conflict operation IDs` / `resolves` 组合全库 0；与 r1593A-2（乐观保存三态）互补：那条管 UI 回滚，本条管持久层的版本/冲突/回执。**提升层**：工具（preferences 协议）／工作流（多端编辑不覆盖）／可复用 Skill（乐观并发检查表）。触发词：shared preferences、shared_preferences_authority_id、expected_version、operation_id、next_cursor、conflict alternatives、resolves、10,000 consumed operations、installation_id。
