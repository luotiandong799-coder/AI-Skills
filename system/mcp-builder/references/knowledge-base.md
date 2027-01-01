
> **[kb-split-v2] 2026-12-26 两层索引改造**：原有 191 节 / 392073 B 正文已**逐字外置**到 `kb/` 下 7 个分片（单片 ≤60000 B，节不被切断），本文件只保留原始说明 + 分片索引。查法：先在本表定位片号 → `Grep` 该片 → 读 1 节。原文字未改、只换路径。

## 分片索引

| 片 | 文件 | 节数 | 字节 | 首节 | 末节 |
|---:|---|---:|---:|---|---|
| 1 | `kb/001.md` | 21 | 59,184 | r999B · Gemini MCP 集成是手动转换循环（无原生 MCP 支持）：MCP S | r1007A · piece auth 声明契约与连接标识回调：类型推断靠 auth 参数、 |
| 2 | `kb/002.md` | 17 | 58,095 | r1007A · 语义工具检索服务契约：三段工作流+connected 标志、阈值丢弃不硬凑 | r1109B · 给 agent 的工具面要可预测：参数四件套 + CLI 六件套（来源：d |
| 3 | `kb/003.md` | 35 | 59,886 | r1109C · 把工作流暴露成 MCP 工具：默认全开与 owner 凭据内嵌是两个前置风 | 隔离能划多细，取决于重建这个边界要多久（来源：Activepieces《AI Agent S |
| 4 | `kb/004.md` | 16 | 59,951 | 「可用工具集」与「执行授权」是两个平面：full profile ≠ Full Access | r997C · MCP 不逐个注册工具工作流：发现-调用两步与上下文文件登记 · 包装器构建 |
| 5 | `kb/005.md` | 15 | 52,211 | r998B · Folder 管理能力边界与协议（注册态/无删除/项目只读/批量部分成功）  | 控制主体决定授权检查点，清单集合不随连接漂移（来源：MCP 官方 `specificatio |
| 6 | `kb/006.md` | 63 | 59,149 | 跨边界上下文传播用 W3C Trace Context：两个字段分工、断裂静默、baggag | r1270B-1 · MCP 服务器供给的技能是“正文-only”：七个 frontmatt |
| 7 | `kb/007.md` | 24 | 43,997 | r1270C-3 · 控制面收敛成一个 Service API，CLI 与 MCP 只是两个 | r1618B-2 · managed-mcp.json 下的 MCP relay：allow |

## r1264B-2 · 词表组合：overrides 整体替换、别名只是查询图、一个父清单（来源：OpenClaw 官方《Knowledge records and ontology》`https://docs.openclaw.ai/plugins/knowledge/records-and-ontology`（11,522 字符，2026-12-12 r1264B 实拉；逐串命中 `One parent per manifest. Precedence is child, then borrowed, then nearest parent, then earlier ancestors` / `An override replaces the whole definition. Fields, aliases, prefixes, endpoint constraints, and flags are not deep-merged` / `aliases form a symmetric, transitive query graph. They do not rename records, activate types, widen endpoint constraints` / `Page and relationship names share one namespace. Changing an inherited name's kind is rejected` / `directory is the primary filing location. Filing elsewhere is a diagnostic, not a move or an invalid record` / `chains longer than eight manifests prevent activation... no last-known-good fallback`；全库 `borrow_from` 0 命中））
- **★继承优先级固定**：一个清单只能有一个父；解析顺序 **child → borrowed → 最近父 → 更早祖先**；`borrow_from` 只读捐赠方自身声明，请求不存在的定义直接拒。
- **★overrides 是整体替换**：字段、别名、路径前缀、端点约束、标志位**都不深合并**；改一个字段就等于重写整条定义——想"加一个字段"要复制全部原字段再改。
- **★别名的边界**：别名构成**对称、传递的查询图**，它不重命名记录、不激活类型、不放宽端点约束、也不表示"子类型"；page 与 relationship 名字**共用一个命名空间**，把继承来的名字改 kind 会被拒。
- **★目录只是归档位置**：定义里的 `directory` 是首选归档处，**放到别处只是诊断**，不是移动也不是无效记录。
- **★激活失败不回退**：畸形清单、缺依赖、重名、环、**超过 8 层链**都会**阻止激活**，且**没有网络导入、没有 last-known-good 回退**——上线前先在本地验证整条链。
- **提升层**：工具（schema/词表组合规则）／工作流（改定义前的兼容检查）。触发词：one parent per manifest、override replaces whole definition、aliases are a query graph、eight manifests、no last-known-good

## r1265A-2 · 工具上下文里"事实≠授权"：守卫放在效果前最后一个同步写口（来源：OpenClaw 官方《Tool plugins》`https://docs.openclaw.ai/plugins/tool-plugins`（31,915 字符清洗正文，2026-12-12 r1265A 实拉；逐串命中 `It is a capability fact, not authority` / `Plugins must consume this prepared value and must not infer memory authority from senderIsOwner, session-key patterns, or session lookups` / `Tools that retain or use memoryAudience across awaited work must call both currency guards immediately before releasing data or performing an effect` / `requesterProfile?.id ... is attribution, not permission` / `Origin does not grant owner permissions, and a missing origin does not prove human input` / `a wake is never an owner turn`；全库 `assertInvocationCurrent` 0 命中、`capability fact` 0 命中、`attribution, not permission` 0 命中））
- **★能力事实不是授权**：`browser.allowLocalLoopback` 只记录"宿主为本轮准备了无限制执行"，是**能力事实**；还要叠加 `assertInvocationCurrent`、operator 策略与本地 Chrome 的实时归属才算可执行——**不能从模型参数推导，也不能套用到远端浏览器传输**。
- **★记忆受众只能消费不能推断**：`memoryAudience` 由宿主解析（`{kind:"owner-private",agentId}` 或 `{kind:"conversation",agentId,sessionKey,sessionId}`）；插件**必须原样消费**，**不得**从 `senderIsOwner`、session-key 形态或会话查询反推记忆权限；宿主证明不了受众时该字段缺席，就按无权处理。
- **★守卫时机在效果前**：跨 await 持有或使用受众的工具，必须在**释放数据或产生效果之前的最后一个同步写口**调用 `assertInvocationCurrent()` 与 `assertMemoryAudienceCurrent?.()`——不是开工前调一次，也不是返回后补调：会话换代或生命周期变更之后，早先那次检查仍然会放行。
- **★归属不是权限**：`requesterProfile.id` 是"谁发起了这一轮"，**不是权限**，也不是后来操纵该轮的人的身份；`inputProvenance` 是宿主盖的输入来源，**不授予 owner 权限**，字段缺失也**不能证明是人输入的**；后台 exec 完成唤醒 `{kind:"internal_system"}` **永远不是 owner turn**（`senderIsOwner` 不为 true）。
- **提升层**：工具（工具上下文与守卫契约）／可复用 Skill（守卫调用点清单）。触发词：capability fact not authority、memoryAudience、assertInvocationCurrent、attribution not permission、wake is never an owner turn

## r1266B-1 · 检索工具的三模式契约：默认 all→any 重试，显式模式永不重试，被取代命中会掐掉重试（来源：OpenClaw 官方《Knowledge retrieval and dates》`https://docs.openclaw.ai/plugins/knowledge/retrieval`（11,946 字符正文，2026-12-12 r1266B 实拉；逐串命中 `Knowledge has no embeddings, remote search services, query expansion, answer synthesis, or regex search` / `mode: "all" Every word token must match; never falls back` / `Explicit modes never retry` / `A match through superseded wording prevents the retry` / `Queries accept 1–64 word tokens within 500 characters` / `Punctuation separates tokens; OR, NOT, column syntax, and quotes are not executed as FTS syntax` / `Exact lookup accepts up to 200 characters` / `names and aliases are normalized (NFKC, lowercase, trimmed, whitespace collapsed) but never fuzzy-matched` / `Ambiguity is computed across all matches, not from one returned hit`；全库 `phrase mode` 0、`never retries` 0））
- **★三模式与默认重试**：`knowledge_grep` 走 FTS5/BM25（标题/别名/正文）；**`all`=每个词都要命中，且从不回退**；**`any`=任一词可命中**；**`phrase`=词按顺序且在同一字段内相邻**。**不带 mode 时**：先按 all，**失配后改用 any（且只保留非停用词）重试**；`where/is/the` 这类常见英文词单查**默认零结果**。**显式给了模式就永不重试**；**若命中来自被取代记录的旧措辞，也不重试**（避免把"旧话"当弱匹配再放宽）；重试会在 `queryMode: "any"` 回报，共享 Gateway API `memory.search` 没有 mode 入参，改在 `warning` 里报。
- **★查询面是"词袋"，不是 SQL**：**1–64 个词 token、总长 ≤500 字符**；**标点只作分隔**，`OR` / `NOT` / 列语法 / 引号**不按 FTS 语法执行**；大小写不敏感。→ 判据：**别把检索框当正则或布尔查询用**，写复杂语法不会报错，只会静默变成词袋。
- **★精确查与模糊查是两个工具**：`knowledge_lookup` 只认 **精确 ID、完整标题或别名**，返回 found / ambiguous / missing；**上限 200 字符**；**ID 区分大小写**，**名称与别名归一（NFKC、小写、去首尾空白、压空白）但永不模糊匹配**；**歧义按"全部命中"算，不是按返回的第一条算**。列表另有限制：`limit 1–50`、`offset 0–500`，续页要**带着不变过滤条件**跟 `nextOffset`。
- **提升层**：工具（检索接口契约）／模型（查询构造与结果解读）。触发词：knowledge_grep、mode all/any/phrase、Explicit modes never retry、1–64 word tokens、never fuzzy-matched

## r1267B-1 · 工具入参 schema 的 128 层红线：超深子 schema 降级成宽松 {} 保可调用，截断后校验不可用（来源：OpenClaw 官方《Tool plugins》`https://docs.openclaw.ai/plugins/tool-plugins`（31,734 字符 main 正文，2026-12-12 r1267B 实拉；逐串命中 `OpenClaw bounds tool input schemas to 128 nested schema levels` / `Deeper subschemas become permissive {} schemas so the tool remains callable` / `A one-time warning names the affected tool` / `validation beyond the cutoff is unavailable` / `Keep schemas shallow enough to describe useful arguments to the model` / `This applies to MCP tools too`；全库 `128 nested` 0、`permissive` 仅 16 且非本义））
- **★超深即降级，不是拒绝**：入参 schema 最多 **128 层嵌套**（**含展开后的本地引用**）；**更深的子 schema 一律变成宽松的 `{}`**，让工具**仍可被调用**，同时发**一次性警告点名受影响的工具**。→ 判据：**注册期宁可"放宽"也不要"报错下线"**——把工具弄坏比少校验一段更糟。
- **★降级是有代价的，所以 schema 必须故意做浅**：**越过红线之后的校验不可用**（宽松 `{}` 什么都收）；因此**schema 深度要浅到还能把"有用的参数"讲给模型听**；**这条对 MCP 工具同样适用**。
- **提升层**：工具（schema 深度与降级策略）／工作流（工具定义评审项）。触发词：128 nested schema levels、permissive {}、one-time warning、validation beyond the cutoff、applies to MCP tools

## r1267B-2 · 跨 provider 的 schema 规整：显式声明开放字典，应用级约束只在 prepareArguments 里校验（来源：同页 Provider-portable dictionaries 小节，2026-12-12 r1267B 实拉；逐串命中 `compatibility normalization turns a nested { type: "object" } or Type.Object({}) without additionalProperties or non-empty patternProperties into a closed empty object` / `rejecting every key` / `Plain Type.Record(Type.String(), valueSchema) retains keys` / `Other pattern maps admit only matching keys after normalization` / `listing up to 12 nested schema paths` / `Gemini cleanup removes additionalProperties and flattens mixed unions` / `does not promise strict-mode support on every provider` / `Validate application-specific constraints in the concrete tool's prepareArguments(args)` / `Only this typed error thrown by prepareArguments(args) is classified as errorKind: "argument-validation"`；全库 `prepareArguments` 0、`Gemini cleanup` 0）
- **★"空对象"会被不同 provider 规整成不同东西**：在原生 OpenAI Responses 路由上，**没有 `additionalProperties` 也没有非空 `patternProperties` 的嵌套 `{type:"object"}` / `Type.Object({})` 会被兼容性归一成"封闭空对象"——拒绝任何 key**；`Type.Record(Type.String(), valueSchema)` 才能保住被 patternProperties 匹配的 key；**其他 pattern map 归一后只放行匹配的 key**。**Gemini 侧会删掉 `additionalProperties`、拍平混合 union**。→ 判据：**要开放字典就显式写**（`additionalProperties: true` 或 SDK 的 `openRecord()`），别指望默认值在每个 provider 上都一样。
- **★跨 provider 没有"严格模式"的统一承诺**：显式开放字典在 OpenAI 兼容归一后能保住 key，**但不保证每个 provider 都支持 strict-mode**；所以**应用层约束必须放到具体工具的 `prepareArguments(args)` 里、在执行之前校验**，不要全押在 JSON Schema 上。
- **★只有那一种错误算"参数校验失败"**：**只有 `prepareArguments` 抛出的 `ToolArgumentValidationError`** 才被归为 `errorKind: "argument-validation"`（参与参数准入与工具循环记账，模型无回复时提示语是 "failed: invalid arguments" 而不是 "blocked"）；**通用准备失败与 `execute` 抛的错误保持原分类**。→ 判据：**错误类型是分诊契约**——乱抛异常会把"参数错"误报成"被拦截"。
- **★警告只覆盖经 `registerTool` 的工具**：注册时每个受影响工具发一条警告、**最多列 12 条嵌套 schema 路径**及剩余条数；静态工具警告进 `plugins inspect --runtime` 与 doctor，**工厂 schema 只在工厂真产出工具时才检查**；**归一化后的原生 OpenAI 运行时检查不发 open-object 警告**；警告**不拒绝注册、不改归一化**。
- **提升层**：工具（schema 可移植写法与错误分诊）／模型（"默认值不可跨 provider 假设"的判断）。触发词：additionalProperties、openRecord、Gemini cleanup、prepareArguments、ToolArgumentValidationError、argument-validation

## r1268B-3 · 后端选择的三种状态：有偏好顺序、未钉住可轮转、钉住即锁定（来源：同页《Logbook plugin》节点选择与排障段，2026-12-12 r1268B 实拉；逐串命中 `prefers a connected app node exposing screen.snapshot, then falls back to a headless node exposing logbook.snapshot` / `In an unpinned setup, a failed node rotates behind other eligible nodes` / `If nodeId is configured, confirm it matches the node id or display name`；全库 `rotates behind` 0、`prefers a connected` 0）
- **★能力优先的偏好顺序**：不指定后端时，**先选"暴露首选能力"的已连节点（app node 的 `screen.snapshot`），再退到"暴露兜底能力"的节点（headless 的 `logbook.snapshot`）**。→ 判据：**偏好按"能力形态"排，不按"谁先连上"排**；兜底能力要单独声明，不能假装等价。
- **★未钉住 = 失败可轮转**：没有 `nodeId` 时，**某节点失败会自动轮到其它合格节点**；**一旦钉住，失败就停在原地等修**（排障要确认 id 与名称匹配）。
- **★把选择策略写进契约**：工具/插件文档要明确三态——**偏好序 / 可轮转 / 锁定**；否则用户以为"钉住"是优化，实际是在故障时放弃自愈。
- **提升层**：工具（后端选择契约）／工作流（故障自愈 vs 可复现的取舍）／可复用 Skill。触发词：prefers a connected app node、unpinned setup、rotates behind、nodeId configured

## r1272B-1 · 发现层公开、调用层鉴权：MCP 工具面的“两档门”（来源：GitHub `koala73/worldmonitor`·`README.md`，SHA `31f6b899f0e05caaeea2d0d59db8290291a64b51`，2026-12-12 r1272B 经 GitHub contents API 实拉；逐串命中 `Public tools/list` / `tools/call authenticates with a X-WorldMonitor-Key header or OAuth` / `no API key needed`（终端看板））
- **★把“能看见”和“能调用”分成两档**：原文 `Public tools/list; tools/call authenticates with a X-WorldMonitor-Key header or OAuth`。→ 判据：① 列表公开，接入方能先判断“有没有我要的工具”，不必先拿凭证；② 公开列表本身就是泄漏面——tool 名、描述、参数里不要塞内部地址、示例密钥、未上线能力；③ 调用鉴权要写清“游客 / 持钥 / OAuth”三档谁能做什么。
- **★免费入口与收费入口必须在同一处标明**：终端看板写着 `No API key needed`，而 API 调用要 key。→ 判据：**同一产品里“哪些面免费、哪些面要凭证”不写清，用户会以为全免费或全收费**；文档里把这两类入口放在相邻段落，别分到两页。
- **与既有条分工**：`mcp-builder` 已有 `tools/list` 确定性排序、协议会话移除、handle 自持状态；本条管**访问分级（公开发现 / 鉴权调用）与免费面标注**，重叠约 25%，独有增量 >70%。
- **提升层**：工具（MCP 暴露面设计）／可复用 Skill（两档门清单：list 公开面、call 鉴权面、免费面）。
- **触发词**：public tools/list、tools/call 鉴权、X-...-Key、OAuth、no API key needed、发现层与调用层、免费入口标注。

## r1491C-2 · 本机只读 MCP 是同一份数据的最省事出口：stdio、不开端口、不外发（来源：fastrepl/anarlog README（SHA 82f7a361，2.0/GPUI，2026-12-21 r1491C 经 GitHub MCP 实拉）；逐串命中 `CLI and a local MCP server in one executable` / `opens no port and sends no meeting data`）（全文见 references/knowledge-base.md §r1491C-2，本行仅留路由）
- **r1604C-3** Dify 接 MCP 只支持 HTTP transport；OAuth 默认走 Dynamic Client Registration，服务器不支持或须用团队现有 OAuth 应用时关 DCR、填 Client ID/Secret 并把 Dify 显示的 redirect URL 登记到应用；request timeout 与 SSE read timeout 只在超时报错时调（来源：Dify docs 2026-12-25 r1604-C 实拉 https://docs.dify.ai/en/cloud/use-dify/workspace/tools.md 5,849B `803b5eb2ad17`；逐串命中 `Only MCP servers with HTTP transport` / `Use Dynamic Client Registration` / `register the redirect URL Dify shows` / `SSE read timeout`）→ 全文见 `references/knowledge-base.md` §r1604C-3；本行仅留路由。

## r1618B-2 · managed-mcp.json 锁死工具面时：清单外服务器全忽略、`${VAR}` 项缺 allowlist 会静默丢、relay 调用 300s active-work 超时后结果未知（来源：omnigent-ai/omnigent `docs/CLAUDE_MANAGED_MCP.md` SHA `fc5d646c4dfb3c72dfcc0cab5a5d0bd4d761ab96`，2026-12-26 r1618-B 经 GitHub MCP 实拉；增量落点）
- **★静默失败要查 allowlist**：存在 `managed-mcp.json` 时 Claude Code 只加载其中服务器，user/project/plugin 与 `--mcp-config` 全忽略；要保留 Omnigent 工具须静态加 `omnigent` entry（`${OMNIGENT_MCP_RELAY_PYTHON}` 调 `-I -m omnigent.harnesses.claude_native.bridge serve-mcp --bridge-dir ${OMNIGENT_MCP_RELAY_BRIDGE_DIR}`，env 带 `OMNIGENT_HARNESS_TMP_PARENT`）。`allowedMcpServers` 必须含 `{"serverName":"omnigent"}`，否则含 `${VAR}` 的 entry 被静默丢；denylist 优先也静默；缺 entry 会话照常启动但无工具、无警告。
- **★安全边界与超时**：该 entry 把 executable 与工具面交给启动环境，独立 Claude 可换 env 冒名，需要管理员固定工具目录的组织不要采用。每次工具调用 relay 预算 300s active work（审批等待不计）；超时返回“cancellation requested; completion is unknown”，重试前先核实副作用；`sys_os_shell` 自带更长 timeout 时取该值 +15s、上限 7215s，Claude 更短的 `MCP_TOOL_TIMEOUT` 先到。提升层：工具／可复用 Skill。触发词：managed-mcp.json、allowedMcpServers、serverName omnigent、relay 300s、cancellation requested completion unknown。全文见 `references/knowledge-base.md` §r1618B-2。

## 2026-12-30-glmh · 本机 MCP 中枢（gemini-local-master-hub）：多端权限只许收紧、改码气囊三件套、反向派单靠回执（来源核验 + 生成逻辑四件套）

### 来源与核验状态
- 原始检索路径：GitHub 搜索 `gemini-local-master-hub`（repo 搜索 0 结果，用户 `441777523` 0 结果，contents API 404），同作者 `agy-ask-gemini`／`agy-quota-guard`／`agy-memory` 亦 404；故改由 npm 实拉：`npm pack gemini-local-master-hub@2.11.8` 解包 36 文件逐一核对源码（maintainers `cxbxujia`，license AGPL-3.0-only，`has_attestations=false`，29 个版本，最新发布 2026-12-23，unpackedSize 1,212,235）。
- 已核实（源码逐串命中：`PROFILE_RANK`、`mergeSecurityProfile`、`normalizeToolGroups`、`expectedSha256`、`rollbackOnFail`、`dryRun`、`DEFAULT_TIMEOUT_SEC`、`MCP_HOST_MAX_TOTAL_SEC`、`RECEIPT_TTL_DAYS`、`maxCheckpoints`、`ASK_GEMINI_USE_MSAA`）。
- 未核实（仅 README 声称）：114/114 测试数、Antigravity 三插件本体与 npm 包同源一致性、Node `0xC0000409` 崩溃复现、`CalculateNativeWinOcclusion` 参数（源码未检索到该串）、OAuth 同源中转可行性的实机验证。

### 生成逻辑（为什么会这样设计）
1. **云端模型想动本机，最省事的形态是一个本机进程开 MCP stdio**：同一可执行文件里放工具组＋安全档位＋（可选）反向派单给桌面 AI 客户端；默认 `--stdio` 不开监听端口，要远程才开隧道再加认证。
2. **多入口必然带来多来源策略**：本地配置、单次调用 policyOverrides、桌面/远程端各自都能带一份授权；合并规则只能做"与"，否则最弱的一环决定整体安全。因此出现 `PROFILE_RANK` 取低档、`enabledToolGroups` 取交集、列表空值两极分化（空数组=全开，乱填=全禁）这套写法。
3. **AI 批量改本地代码的错误后果不可逆**：所以把写操作做成"先验哈希→预演→备份→执行→跑 verify→非零则整批还原→留 checkpoint 供事后撤销"的流水线；每个环节都是独立可选参数，调用方按风险自己装配。
4. **同步 RPC 撑不住长任务**：宿主（MCP client）有自己的调用超时，所以反向派单拆成"提交任务→落盘回执→调用方凭 waitSec 续等→TTL 到期清理"；新会话开关用于避免把任务排在旧会话长队列后。

### 可复用判据（★）
- **★授权合并只取交或取低档**：`PROFILE_RANK = { readonly: 0, standard: 1, power: 2 }`，`mergeSecurityProfile` 取较低档；`policyOverrides.enabledToolGroups` 与全局 `enabledToolGroups` 取交集，override 不能放宽。
- **★缺省与拼错的两种极端**：空值→`power`；拼错未知值→`readonly`；`normalizeToolGroups([])`→`null`（全开）；非空却无有效组名→`[]`（全禁）。文档要写明缺省实际档位，别让用户以为没配置=只读。
- **★改码气囊三件套 + 一个兜底**：`expectedSha256` 冲突中止、`dryRun` 预览、`rollbackOnFail` 失败整批还原（`verify.command` 超时 5–55s，默认 30s），`checkpoint` 上限 50 份供事后恢复。
- **★反向派单单次同步上限与续等**：默认 150s（15–600）可调，宿主硬上限 170s，超时用 `waitSec` 续等；`newChat` 防阻塞；回执默认保留 7 天（1–90），摘要 ≤300 字 + 文件清单。
- **★暴露面与坑**：9 组 53 工具（14/3/6/7/3/15/3/1/1）；远程访问需 SecretPath 或 OAuth2.1+PIN；Windows 桌面自动化走 UIA/MSAA；README 记录的 Chrome OAuth 回调同源中转、Node 24.x junction `fs.cpSync` 崩溃、PS 5.1 `-EncodedCommand`/28KB 脚本落盘、8.3 短路径与 `\\?\`、`::$DATA` 绕过均按未核实处理。

### 与既有条分工
- `r1272B-1`：发现层公开、调用层鉴权两档门；`gateway-hardening`：网关暴露面收口；`si-safety`：提示注入防护。本条主攻**多来源策略合并（交集/低档）、写操作回滚流水线、反向派单回执协议**，与上述重叠约 20%，独有增量 >70%。

### 提升层与触发词
- **提升层**：工具（权限合并函数、batch_edit 三参数、ask-gemini 回执参数）／工作流（约束先行、改码带气囊、长任务异步回执）／可复用 Skill（写进 mcp-builder 常驻手册）。
- **触发词**：gemini-local-master-hub、本机 MCP 中枢、mergeSecurityProfile、rollbackOnFail、expectedSha256、ask-gemini 回执、waitSec、CalculateNativeWinOcclusion。

## r1231A-3 · 连接器授权的三道边界：单开关跨域是反例、写权限按创建者收窄、体积上限决定走链接（来源：Activepieces《How to Use Claude Connectors: A 2026 Guide》2026-12-11，`https://www.activepieces.com/blog/how-to-use-claude-connectors-a-2026-guide`，2026-12-11 r1231A 本轮实拉；逐串命中 `can't change files it didn't create` / `require your approval by default` / `12MB`）

- **★单开关跨域授权就是最小权限缺口**：Drive 与 Gmail 由同一个 Enable 按钮一次授权，等于“同意读文件”同时“同意读邮件”。判据：自己配连接器按数据域拆授，别用一个开关换省事。
- **★写权限按对象归属收窄，不按“能否写”一刀切**：允许创建新文件、经批准发送或修改**自己创建的**文件，但不能改不是它创建的文件——把“写权限”变成“对自己产物的权限”，爆炸半径天然受限。
- **默认逐次批准 + 组织级可禁用**：连接器动作默认要人工确认；管理端能按组织禁用某个连接器，并审计“谁把账号连了上来”。
- **体积上限决定路径而不是报错**：Gmail 附件 12MB 上限，超限时正文可读、附件解析失败——先给“改用云链接”的替代路径，别让失败暴露成“AI 读不懂”。
- **提升层**：工具（连接器授权拆分）/ 可复用 Skill（权限三分法：数据域 / 对象归属 / 体积上限）。触发词：single toggle cross-domain、files it didn't create、approval by default、12MB attachment cap。

## 2026-12-30 · 本机 MCP 中枢（云端 AI 接本机手眼）：权限只能逐级收紧、改码验证失败即回滚、反向派单走文件回执（来源：npm `gemini-local-master-hub@2.11.8` 实拉解包核对源码，维护者 cxbxujia，AGPL-3.0-only，无 provenance attestation；GitHub `441777523/gemini-local-master-hub` 当日 API 404、搜索作者 0 结果，故以 npm 包为唯一实证；README 声称的 114/114 测试与 Antigravity 三插件本体未核实）

- **★多来源权限合并只能取交或取低档，不能相加放宽**：`security-core.mjs` 定义 `PROFILE_RANK = { readonly: 0, standard: 1, power: 2 }`，`mergeSecurityProfile` 对各方档位取较低者；`server.mjs` 的 `policyOverrides.enabledToolGroups` 只与全局 `enabledToolGroups` 取交集。判据：哪一端"给权即放行"就是越权口子。
- **★缺省全开的前提是"显式写错就关死"**：空或未配置的 profile 回落最宽的 `power`，拼成未知字符串则回落最窄的 `readonly`；`normalizeToolGroups` 把空数组当 `null`（全开），非空但无一个有效组名则成空数组（全禁，fail-closed）。判据：默认值要在文档里写明实际档位，别让使用者以为没写等于只读。
- **★批量改本机文件要有气囊三件套**：`batch_edit` 提供 `expectedSha256`（改前哈希不符即中止）、`dryRun`（只验匹配数与字节差）、`rollbackOnFail`（verify 命令非零时从改前备份还原全部被改文件），`verify.command` 超时 5–55 秒、默认 30 秒；`lib/storage-memory.mjs` 另有 checkpoint（`maxCheckpoints = 50`）与恢复接口兜底。判据：并发冲突检测、预演、失败回滚缺一项都不算可放手。
- **★反向派单用"落盘回执 + 续等"收口**：`ask-gemini-mcp.mjs` 默认超时 150 秒（可调 15–600），宿主总上限 `MCP_HOST_MAX_TOTAL_SEC = 170`，超时后以 `waitSec` 异步续等；`newChat` 显式开新会话防占线；回执保留默认 7 天（1–90 天），内容限 ≤300 字加文件清单；桌面调 Gemini.exe 走 UIA/MSAA 层，可用 `ASK_GEMINI_USE_MSAA`。判据：长任务别塞进一次同步调用，拆成"回执落盘、轮询续等、过期清理"三段。
- **暴露面与 Windows 坑（README 记录、源码未逐条复现）**：9 组 53 工具（core 14／git 3／exec 6／agents 7／memory 3／desktop 15／browser 3／cocos 1／mcp_hub 1），`--stdio` 默认不开端口；远程接入按 SecretPath 或 OAuth2.1+PIN，隧道可选 Tailscale Funnel、Cloudflare Named Tunnel、ngrok。Chrome `form-action` 策略会拦 Google OAuth 回调，需同源 HTML 中转；`--disable-features=CalculateNativeWinOcclusion` 仅在 README 出现；Node 24.x 遇循环 junction 调 `fs.cpSync` 崩 `0xC0000409`（改用 Node 22.24+）；PS 5.1 `-EncodedCommand` 走 UTF-16LE、脚本超 28KB 应落 UTF-8 BOM 的 `.ps1`；8.3 短路径、`\\?\` 前缀、`::$DATA` 流名可绕过朴素路径检查。
- **与既有条分工**：`r1272B-1` 管发现层与调用层两档门，`gateway-hardening` 管网关暴露，`si-safety` 管注入防护；本条补多来源授权合并、改码回滚、反向派单回执三件本机控制面机制，重叠约 20%。
- **提升层**：工具（本机 MCP 中枢的权限合并／回滚／回执参数）／工作流（先交约束再交执行）／可复用 Skill。触发词：gemini-local-master-hub、本机 MCP 中枢、mergeSecurityProfile、rollbackOnFail、expectedSha256、ask-gemini 回执、waitSec。
- 全文见 `references/knowledge-base.md` §2026-12-30-glmh。
