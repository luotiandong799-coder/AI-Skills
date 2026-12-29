# wb-skill-authoring — 知识库（下沉内容）

> SKILL.md 只保留执行决策级核心；本文件是完整知识库（方法论来源、判据推导、反模式、特殊场景、案例）。
> 按需加载：先 Grep 定位关键词，再读对应节，不要整文件常驻。
> 下沉时间：2026-09-26。

> **[kb-split-v2] 2026-12-26 两层索引改造**：原有 1500 节 / 2593705 B 正文已**逐字外置**到 `kb/` 下 45 个分片（单片 ≤60000 B，节不被切断），本文件只保留原始说明 + 分片索引。查法：先在本表定位片号 → `Grep` 该片 → 读 1 节。原文字未改、只换路径。

## 分片索引

| 片 | 文件 | 节数 | 字节 | 首节 | 末节 |
|---:|---|---:|---:|---|---|
| 1 | `kb/001.md` | 45 | 59,044 | 内容从哪来：喂真实专长，不要叫模型自造（来源：agentskills.io《Best pra | 技能生命周期五层管理：本机目录按状态分层，装完不等于在用（来源：OoderAgent，MIT |
| 2 | `kb/002.md` | 33 | 58,553 | 技能结构体检：目录里的每一样东西都要有存在理由（来源：GitHub `richtabor/a | 结构化输出可靠化：三技术组合 / 单示例 few-shot +5-8pp / schema  |
| 3 | `kb/003.md` | 30 | 58,599 | 系统提示工程强化：五段框架 / fallback 是失败主源 / 工具指令模式 / Arch | 能力面的三轴台账：声明了 / 写了文档 / 真跑过，分开记才看得见缺口（来源：GitHub  |
| 4 | `kb/004.md` | 21 | 57,660 | 目录的三态与第四态：从模型视角看，一个能力恰好处于三态之一，且两种处理故意相反（来源：Git | 评测对照要成对构造、变量要独立变化、拒绝率要单独计（来源：Scale AI + 韩国 AI  |
| 5 | `kb/005.md` | 37 | 58,577 | 跨版本分数不能直接连成趋势线：要 matched reruns + 版本-线束对照表 + 评 | 横切逻辑放全局钩子，局部逻辑放局部钩子；钩子只有三种返回语义，且全局优先会吞掉局部（来源：G |
| 6 | `kb/006.md` | 41 | 59,429 | 固化与检索是两种答案：记忆答"我们是谁/以前发生过什么"，检索答"权威来源现在怎么说"；接管 | 项目 check-in 技能可自授权：进仓库前先审 allowed-tools（来源：同上， |
| 7 | `kb/007.md` | 32 | 54,883 | 技能内动态注入与内容生命周期：注入失败会作废整次调用、渲染内容常驻但权限不常驻、`conte | 工具面分发的四道独立上限 + 答案整形要走纯函数不走提示词（来源：GitHub `cuga- |
| 8 | `kb/008.md` | 22 | 59,924 | 净新独点全量消化（2026-09-27 · r187–r310 · SKILL. | §r125 批（2026-09-29 r290 自 SKILL.md 下沉，原文零删减） |
| 9 | `kb/009.md` | 33 | 59,177 | 被别的技能引用时"静默没加载"的运行期信号：目标产物零改动，要在调用处显式点名（同来源 `d | 技能平台配额与信任面 2026：硬配额对照/技能健康五指标/分层评测/执行隔离/凭证边界（来 |
| 10 | `kb/010.md` | 43 | 59,596 | §r322C 并发写仲裁三件套与幂等契约四元组（2026-09-30 r322C WB 独立 | 易变上游规则只放链接不放副本，改链接时同步校正已漂移断言（来源：github.com/ant |
| 11 | `kb/011.md` | 45 | 59,254 | 封装层的向下告知义务：上游破坏性变更必须主动推给使用者并分级标注（来源：Make Help  | SecretRef 只承载静态凭据：OAuth 凭据禁止走引用，因为可变状态不能跨存储分裂（ |
| 12 | `kb/012.md` | 42 | 57,597 | 市场安全审计要给「状态」与「爆炸半径」两个独立轴，且官方必须写明"通过不是担保"（来源：do | description 怎么写（决定触发的唯一因素） |
| 13 | `kb/013.md` | 43 | 57,340 | 追加触发词只准加在末尾；加在开头会挤掉首句（2026-09-20 本仓库实修，来源：Work | r526C · 一份技能资产的多宿主适配是「独立 manifest 矩阵」，不是「一份声明  |
| 14 | `kb/014.md` | 24 | 57,964 | 宿主能力须前置声明并 fail-closed；同一插件的三类失败走三条不同处置路径（来源：d | 中心策略设的是「地板」不是默认值：局部只能更严不能更松；策略所有权归声明源（env/IaC） |
| 15 | `kb/015.md` | 21 | 58,536 | 供给源消失即本地自动清除：技能库要有「请求方溯源」字段，删依赖=删技能的判据来源（来源：ap | r535B · 模板装配先于注入：pristine 模板替换结构占位符后再注入用户代码到单一 |
| 16 | `kb/016.md` | 35 | 58,836 | 技能库只增不修会腐烂：把技能写成版本化「可证伪契约」，并让「契约评估与任务结果不一致」去驱动 | r589A 实证（GitHub issue 面八仓，created>=2026-10-09  |
| 17 | `kb/017.md` | 26 | 58,562 | r589B 实证（文档/规范面：claude skills.md + openclaw，20 | r601A · 技能发现面按「元数据优先」分级限读：搜索只读 name/descriptio |
| 18 | `kb/018.md` | 34 | 57,119 | r601A · 后台自学习的产物准入是负面清单：只收「可复现流程」，通知 opt-in，用过 | r610B 下沉（arXiv 一手：export.arxiv.org API 200 + a |
| 19 | `kb/019.md` | 31 | 58,727 | r611A 下沉（GitHub 一手：gh api 单页 20 仓 200，编号判重后逐篇读 | r632B · 候选集规模的代价是三重而非一重：token、延迟与干扰项（来源：arXiv  |
| 20 | `kb/020.md` | 29 | 59,201 | r632C · 钩子与自改进后台审阅都靠显式预算栈约束，不是「少写点」就能解决（来源：doc | r644B · harness 模块要按「对性能与效率的显著性」剪枝：反复修补会让复杂度只增 |
| 21 | `kb/021.md` | 24 | 58,498 | r644B · 外部策略记忆：把修正做成「路由局部的自然语言更新」并有界聚合，不动模型参数也 | r652A |
| 22 | `kb/022.md` | 39 | 59,726 | r652A-1 · 技能正文必须自带「哪一段从未实跑验证过」的声明，并把多项成功拆成可分别证 | r681C-1 · 技能目录的召回要用「全需命中率」度量，且第一手修法是先重写元数据而不是加 |
| 23 | `kb/023.md` | 36 | 58,167 | r681A-1 · 工具可见性三段式校验：list → describe → call 三次 | r705B 下沉：造新技能前先搜——五级召回 + 外部来源体检 + 三选项裁决（来源：Git |
| 24 | `kb/024.md` | 56 | 57,667 | r709A · ① 技能库双层分类：DAILY 与 LIBRARY 是「加载面」问题，不是价 | r720C · 触发面的四个硬格式：description 一行 ≤160 字符 · 两道方 |
| 25 | `kb/025.md` | 14 | 56,328 | r721C · 技能自学习的四道工序：触发计数 · 审阅者权限边界 · 托管 revisio | r968B2 · Hook 契约六条：注册同步而 handler 可异步 · 六类执行契约各 |
| 26 | `kb/026.md` | 17 | 59,060 | r974B2 · 插件能力声明六条：`contracts` 只放免导入的静态所有权 · 能力 | r1013A · 技能的"共享可变依赖"四契约：发布即全局生效、导出取草稿、回滚是两步、删除 |
| 27 | `kb/027.md` | 24 | 58,424 | r1016A · 参数化模板的空值与类型纪律：空要显式写 · 分隔符用分号 · 看起来像数字 | r1065A · 信息层级是三档不是两档：步骤 → 文内参考 → 披露参考；"要不要外置"的 |
| 28 | `kb/028.md` | 22 | 57,741 | r1065A · 完成判据的两根杠杆：清晰度防"提前收工"，需求度逼出"legwork"；藏 | r1090C · 技能不得制造"合规表演"：不要求清单/表格/回执，也不为新权限或演示性运行 |
| 29 | `kb/029.md` | 23 | 57,913 | r1091B · 技能包的版本治理：单源、派生镜像、逐次发布与冷却期 | r1103C · 技能要声明"必需产物"，由 Stop hook 缺件拦一次；共享库只读、改 |
| 30 | `kb/030.md` | 30 | 58,184 | r1104C · 造技能先写先验快照、封存考题；心智模型过三重门，原话与推演分库；盲测带/不 | r1147C 「坑点」的落位由能否说清加载条件决定，不由篇幅决定（来源：Agent Skil |
| 31 | `kb/031.md` | 45 | 58,628 | r1148A 钩子三层过滤：event → matcher（组级）→ if（handler  | 技能/工具按任务语义检索 + 诚实无匹配（来源：Activepieces `mcp/tool |
| 32 | `kb/032.md` | 46 | 58,364 | 技能自动修补的授权令牌三件套 + 所有权按目录判定 + 扫描分级只 critical 阻断（ | 派生 / 重写类制品必须附「与源的残留相似度读数」：把"我已重写"这句自陈降格为别人可复测的 |
| 33 | `kb/033.md` | 43 | 58,146 | 不可信元数据的解析器不得具备代码求值能力：解析器能力裁剪是与「来源白名单」「白名单键丢弃」并 | 技能供应链治理：immutable 发布 + 变更检测用内容寻址 + 更新是读变更之后做的决 |
| 34 | `kb/034.md` | 48 | 59,748 | Agent Skills 生态安全实证：stdout 捕获泄露 + 脚本捆绑 2.12x + | r726B · 个人技能库的四条边界：两个工具不混用 · 支撑文件只按需整读 · 没有草稿只 |
| 35 | `kb/035.md` | 13 | 59,981 | r727B · 安装准入的四条工程事实：策略协议是 JSON 进出 · 审批提示自己也有输出 | r985C · 插件的三层要分开授权：工具能力 · 系统提示引导 · 随包技能；装到运行中的 |
| 36 | `kb/036.md` | 18 | 59,533 | r991A · 工具的动作面治理：一个工具多个动作 · 误用先修元数据 · 固定入参是调试夹 | r1035B · 钩子"启用集"是收窄式选择：写进第一条 named entry 就会静默关 |
| 37 | `kb/037.md` | 22 | 58,213 | r1035C · 启动注入只认六个 basename 且有三档预算：放进去≠进上下文（来源： | r1096A · 安装判定分三档且必须有"只放行这一个"的出口、失效只能退到"未判定"、服务 |
| 38 | `kb/038.md` | 66 | 59,890 | r1096B · 检查器分"脚本报事实/模型作判断"、严重度用退出码固化、安装要分验清单与实 | r1000A · 技能脚本输出面七纪律：数据/诊断分流、幂等、拒绝歧义输入、dry-run、 |
| 39 | `kb/039.md` | 75 | 57,407 | 技能=调查路线，规范=wiki 页，安全=常驻 rules：三类知识三个家（r1010A，来 | r1178B-1 · Agent Template 的封装边界：打包配置，不打包状态与凭据（ |
| 40 | `kb/040.md` | 29 | 59,676 | r1179C-1 · 把网站变成可复用 CLI：五段适配器生产线 + 按站点持久化 reco | r1216A-2 · 市场指标先定义“数的哪一群人”：标签数≠在维护数、安装≠调用、缺计数的 |
| 41 | `kb/041.md` | 35 | 59,437 | r1216C-1 · SaaS 补丁式造技能与连接验证 | r1280B-3 · MCP 可把"工具清单 + 使用顺序"同源下发：技能按需读取，编排说明 |
| 42 | `kb/042.md` | 29 | 59,607 | r1282A-3 · 技能命令名按"共享菜单语义一致"解析冲突：内置名保留，撞名让位加后缀， | r1429B-2 · 能力卡必须写"会返回的假值"：成功但字段是 0 比报错更危险（来源：同 |
| 43 | `kb/043.md` | 38 | 57,486 | r1429B-3 · 开关要写"关闭代价"：关掉 A 会连带失去 B 和 C（来源：同上 ` | r1486C-2 · 见 SKILL.md 同名节（正文另存 references/r148 |
| 44 | `kb/044.md` | 33 | 59,421 | r1294A-1 · 写给代理看的文档：两种载荷、信息层级阶梯、完成判据的清晰与要求、引导词 | r1498C-2 · 新技能先走隔离道：<3 次不降级、≥3 次且成功率 ≥0.8 才毕业（ |
| 45 | `kb/045.md` | 8 | 20,212 | r1500A-1 · 技能包要有不可手改的源：片段编译 + 三命令校验 + 发布快照仓只读（ | r1616C-3 · 把成功跑过的计划存成可复用工作流：动作保通用、单终步收尾；缺凭据/审批 |

## r1225B-3 · 一个 API 面要同时供“人读、Agent 读、MCP 调”三份产物：改接口必须三处同波更新（来源：GitHub `langbot-app/LangBot`·`README.md` 2026-12-10 本轮实拉；逐串命中 `The skills/ directory is the single source of truth for working with LangBot` / `AGENTS.md — Every repo ships an AGENTS.md (symlinked to CLAUDE.md)` / `the rule that API changes must keep the MCP server and skills in sync` / `llms.txt — Machine-readable project context for LLMs is published on the website` / `MCP Server — ... mirroring the HTTP API`）
（全文已下沉 references/knowledge-base.md 同名小节）

## r1230A-1 · 发布包只装技能本体：包内容卫生是供应链控制，不是审美（来源：Dify《Trust Is a Feature: How Dify Is Governing a Growing Plugin Ecosystem》2026-09-09，`https://dify.ai/blog/trust-is-a-feature-how-dify-is-governing-a-growing-plugin-ecosystem` 3,218 词，2026-12-11 r1230A 实拉；逐串命中 `.difypkg` / `.env` / `.git metadata` / `__pycache__` / `virtual environments` / `package hygiene is therefore a supply-chain control`）
（全文已下沉 references/knowledge-base.md 同名小节）

## r1233A-1 · 技能同步要留“待审更新”而不是直连生效：源在 GitHub、发布版本冻结、导入三级分类、同步态只读（来源：n8n《Skill Sync in n8n》2026-12-07，8,131 字，2026-12-11 r1233A 实拉；逐串命中 `checks the source for changes every hour` / `the change waits as an update for you to review` / `your agents keep using the current version until someone accepts it` / `Published agents keep the version they were published with until you publish them again` / `sorted into Passed, Warning or Blocked` / `Blocked means blocked, and nobody can override it` / `A synced skill shows a ‘Synced from’ banner, and you can't edit its content` / `you cannot undo that one`）
（全文已下沉 references/knowledge-base.md 同名小节）

## r1233B-2 · 让命令绕过模型：`command-dispatch: tool` 直连工具、`{baseDir}` 免硬编码路径、技能改动后旧会话拿不到新清单（来源：OpenClaw `tools/creating-skills` 7,809 字，2026-12-11 r1233B 实拉；逐串命中 `Set to tool to route the slash command directly to a tool, bypassing the model` / `command-tool` / `command-arg-mode` / `forwards the raw args string to the tool` / `resolves {baseDir} against the skill's own directory` / `start a new one so the agent receives the refreshed list` / `Keep the directory name and frontmatter name aligned` / `under 160 characters` / `disable-model-invocation`）
- **★确定性别交给模型**：`command-dispatch: tool` + `command-tool` + `command-arg-mode: raw` 让 `/命令 参数` 把原文参数直接交给工具，模型不参与——省 token、零歧义、结果可复现。→ 判据：**参数已知、动作固定的操作用直连**，只有需要判断时才留给模型。
- **★技能内部路径用 `{baseDir}`**：脚本与参考文件脚本与参考文件一律写成「占位符 + 相对路径」形式，随包迁移不改路径；硬编码绝对路径换机器即断。
- **★技能清单是会话启动时的快照**：watcher 能感知 SKILL.md 变更，旧会话仍用旧清单，要开新会话（或重启）才刷新。→ 判据：**改完技能先开新会话验证**，别在旧会话里断言“没生效”。
- **可选择性不暴露给模型**：`disable-model-invocation` 让技能不进系统提示、只能显式 `/skill` 调；`user-invocable` 控制是否作为斜杠命令出现；description 一行且 ≤160 字符；目录名与 frontmatter `name` 对齐，子目录只做分组、不改技能名。
- **与 r1233A-1 分工**：那条管同步与版本冻结；本条管**调用面与路径可移植性**，重叠约 25%，独有增量 >75%。→ **提升层**：工具（命令直连、路径占位符）/ 工作流（改后新会话验证）。触发词：command-dispatch tool、command-tool、arg-mode raw、baseDir、disable-model-invocation、user-invocable、160 chars、skill list snapshot。

## r1241B-3 · 技能装错通道会跟运行时错版：registry 可能落后主干数小时，应按运行时发布标签装（来源：GitHub `heygen-com/hyperframes` README（SHA `743ac5d03639`），2026-12-11 r1241B 一手实拉；逐串命中 `skills add resolves the skills.sh registry blob, which can lag main by hours` / `npx hyperframes skills update installs the skills from the release tag that matches your CLI version, so they match the CLI that runs them` / `a project-local installer target can overlap the tracked skills/ source and overwrite uncommitted edits`）
- **★两条安装通道语义不同**：`skills add` 走公共 registry 快照，可能滞后主干数小时；按运行时发布标签装（`skills update`）才保证**技能与执行它的二进制同版**。→ 判据：**技能依赖运行时能力时，「最新」不如「同版」**；装完必须能同时说出技能版本与运行时版本。
- **安装位置会反噬源仓库**：项目内安装目标可能与仓库 `skills/` 源目录重叠，覆盖未提交改动。→ 判据：**在源仓库里只做全局安装**；项目内安装前先确认目标不与受版本控制的目录相交。
- **与 Skill Sync 条目的分工**：那条管「源→运行时的待审更新」；本条管**装哪条通道、装到哪、装完怎么对齐版本**，重叠约 四成，独有增量（registry 滞后、release tag 对齐、目录重叠）>六成。
- **提升层**：工具（安装路径与版本对齐）/ 可复用 Skill（技能发布检查单）。触发词：registry blob、lag main、release tag、skills update、project-local 覆盖、同版。

## r1247A-2 · 技能经 MCP 分发是“服务端一份、客户端按描述自动取”，但每技能曝光默认关、权限按查看者裁（来源：n8n《Skills over MCP support in n8n》，2026-12-02，2026-12-11 r1247A 实拉 5,745 字；逐串命中 `lets an MCP server hand skills to a client` / `lists them next to its own skills, and loads one when a task matches the skill's description` / `If your client doesn't support the extension yet, the n8n MCP server's skill tools (search_n8n_skills and get_skill) still let it find and read your skills` / `Scopes and permissions still apply, so a client only gets the skills you can see` / `a skill you've just added might not appear straight away` / `reconnect it so it picks up the new skill`）
- **★分发面与编辑面分开：技能只在一个地方维护，客户端不再各存一份**：MCP server 通过连接把技能交给客户端，客户端把它们和自带技能并排列出，任务匹配 `description` 时自动加载。→ 判据：**“每个客户端拷一份”必然分叉**；先确认客户端是否支持该扩展，再决定走自动分发还是手动安装。
- **★客户端不支持扩展时要留兜底发现通道**：不支持 skills 扩展的客户端仍可用 `search_n8n_skills` / `get_skill` 两个工具按需查找与读取，只是没有自动加载。→ 判据：**能力探测失败不能等于功能不可用**；发布技能时同时给出“自动加载”和“显式检索”两条路径。
- **★曝光是逐技能开关且默认关，权限按查看者裁剪**：新导入技能对 Assistant 与 MCP 客户端默认都关，要逐条打开；客户端只能拿到“当前用户可见 scope”内的技能。→ 判据：**默认全开等于把内部方法广播给所有连接方**；上线前按 scope 清单核对谁看得到什么。
- **★客户端有缓存与传播延迟，验收要写“重连后可见”**：刚加的技能可能不会立刻出现，已连接的客户端要重连才会拾取新技能。→ 判据：**“客户端没看到”先怀疑缓存与重连，不要先改服务端**；验收步骤固定为“开通 → 重连 → 按描述触发一次”。
- **与既有「Skills over MCP 同源分发」条目分工**：既有条目只记了“MCP 可把 SKILL.md 按需交给 agent”这一形态；本条补**逐技能曝光开关（默认关）、权限按查看者裁剪、无扩展时的 search/get 兜底、客户端重连与传播延迟**，重叠约 45%，独有增量 >55%。→ **提升层**：工具（MCP 技能分发面）/ 工作流（开通-重连-触发三段验收）/ 可复用 Skill（分发通道检查单）。触发词：Skills over MCP、SEP-2640、search_n8n_skills、get_skill、Enable for MCP clients、scope filtering、reconnect。

## r1249A-1 · 技能加载范围要按“父链全载、子目录惰性、外部目录显式”三档判定，同名走限定名（来源：Claude Code 官方文档《Agent Skills》`https://code.claude.com/docs/en/skills`，2026-12-11 r1249A 一手实拉 403,390 字符；逐串命中 `loads project skills from .claude/skills/ in the directory where you start it and in every parent directory up to the repository root` / `Skills in a .claude/skills/ directory below where you started don’t load at startup` / `They load the first time Claude reads or edits a file in that subdirectory and stay available for the rest of the session` / `Until then they don’t appear in the / menu and you can’t invoke them by name` / `run /add-dir with the subdirectory’s path` / `While the sandbox is on ... nested skills don’t load when Claude works on files in their subdirectory` / `/apps/web:deploy runs the nested skill on its own` / `Enterprise over personal, and personal over project`）
- **★启动加载只向上、不向下**：从启动目录起，逐级向上到仓库根，每一级 `.claude/skills/` 都加载；启动目录**下方**的子目录技能启动时不加载。判断“为什么这个技能没出现在菜单”先看它相对启动目录的位置，而不是先怀疑格式。
- **★子目录技能是“首次触达才加载”的惰性档**：第一次读或改该子目录里的文件时才装载，随后整个会话可用；装载前不出现在 `/` 菜单、也不能按名调用。要提前用就 `/add-dir <子目录>`（v2.1.257+），或直接在子目录里启动。
- **★沙箱开着时惰性加载会失效**：沙箱开启期间，处理子目录文件也不会装载嵌套技能；要重启或 `/cd` 进去。这是“技能明明在目录里却调不到”的第二类原因。
- **★同名不是覆盖，而是并列加限定名**：根目录 `deploy` 与 `apps/web/.claude/skills/deploy` 同时可用；`/deploy` 走根技能，`/apps/web:deploy` 明确走嵌套技能。嵌套技能的 description 应写清“适用于哪个目录”。
- **★同名优先级是固定的三级序**：企业 > 个人 > 项目；外部目录技能与既有同名时加目录前缀（`/cli:verify`）。排障时先按来源定序，再看 frontmatter。
- 分工：与既有“渐进披露/按需加载”条目互补，本点补的是**加载边界（向上/向下）、惰性触发条件、沙箱例外与同名解析规则**；提升层：工具（技能装载）/ 工作流（排障顺序）/ 可复用 Skill（加载判定表）。触发词：父链加载、子目录惰性、/add-dir、sandbox 不加载、限定名、企业>个人>项目。

## r1253A-2 · 技能库要分"已推广/草稿/废弃"三档，且清单、插件注册、文档页三处必须同源（来源：GitHub `mattpocock/skills`·`AGENTS.md`（SHA `cc3dbb34`，2026-12-12 r1253A 经 GitHub MCP 实拉；逐串命中 `the promoted buckets` / `must have a reference in the top-level README.md and an entry in .claude-plugin/plugin.json's skills array` / `Skills in misc/, in-progress/, and deprecated/ must not appear in either` / `A finished page carries four sections` / `It's working if` / `a new skill it never mentions, or a stale one it still routes to, is a router that lies`））
- **★技能按"是否对外发布"分桶，而不是按主题分**：`engineering/` 与 `productivity/` 是 promoted（对外发布集），`misc/`（留着但少用）、`in-progress/`（故意公开收反馈但不上架）、`deprecated/`（不再用）都不进发布集。→ 判据：**"写了但没上架"必须是显式状态**；混在同一个目录里，用户与 agent 都分不清哪些算数。
- **★promoted 的技能必须在三处同时存在，非 promoted 必须三处都不出现**：① 顶层 README 有条目且技能名链到它的 `SKILL.md`；② 插件清单 `plugin.json` 的 `skills` 数组有它；③ `docs/<bucket>/<skill>.md` 有独立文档页。→ 判据：**只写 SKILL.md 不改清单 = 技能存在但装不上**；只改清单不加文档 = 装上了但没人知道何时用。
- **★文档页固定四节，最后一节是"怎么算它起作用了"**：`What it does` / `When to reach for it` / `Common questions` / `It's working if`。第四节不是客套，是**可观察的成功判据**（用户看到什么现象即认为技能生效）。→ 判据：**写不出 `It's working if` 的技能，多半也没想清楚它解决什么问题**。
- **★路由技能必须跟着清单一起改，否则它就是在说谎**：`ask-matt` 是"哪个技能接哪类活"的路由地图；新增、改名、删除、改流程后必须重读并更新它；判据是两条——**它提到了一个不存在的技能**，或**存在一个它从没提到的用户可达技能**。→ 判据：**路由表过期比没有路由表更糟**：agent 会自信地走错门。
- **★"改名/删除"有连带义务**：promoted 技能被整体移除时，它的文档页不删，改为标注 archived；这样旧链接与旧引用有落点，不会变成 404 式的知识断裂。→ 判据：**删除要留墓碑**，否则历史对话里的引用全部失效。
- 与既有"技能分桶/双榜/去重"条的分工：既有条管**内容质量与触发评测**；本条管**发布态与三处注册的一致性**，重叠约 35%，独有增量 >60%。
- 提升层：工作流（技能发布流程）/ 可复用 Skill（技能库治理清单）。触发词：promoted bucket、三处注册、plugin.json skills、docs 四节、It's working if、router that lies、archived 墓碑。

## r1254C-1 · 已下沉
- 全文见 `references/knowledge-base.md` 同名小节。

## r1257A-3 · 装/升技能前先看“增量能力面”：字节级 diff + 九类指标 + 三态退出码（来源：GitHub `saiarung27/scopedelta`·`README.md`（SHA `69ede5d204154b7550b9414a35547f3deaa4d6b6`，2026-12-12 r1257A 经 GitHub MCP 实拉）；逐串命中 `See what an AI skill update adds before you trust it` / `An update can add a new destination, credential reference, tool declaration, or helper script` / `with file and line locations` / `A quiet report does not prove safety` / `All changes require review, including a plain wording edit with zero new indicators` / `Incomplete scans cannot create a baseline` / `UNCHANGED` `REVIEW_REQUIRED` `INCOMPLETE`）
- **★审的是两次字节之间的差，不是作者声明的权限**：更新可能悄悄新增目的地、凭证引用、工具声明、辅助脚本；比对要落到 `文件:行号`，把新增项摆到审阅者眼前。→ 判据：**“作者说没加权限”不是证据**，字节差才是。
- **★九类能力指标各有硬局限，别当恶意判定**：网络主机（文档里的链接也算命中、动态目的地会漏）、凭证变量名（不证明被读取或外传）、权限声明指纹（不是完整 YAML 解析、不等于运行时有效权限）、进程执行、下载即执行（只覆盖 curl/wget 管道进解释器）、敏感路径/持久化（文本提到≠访问）、隐藏 Unicode、新增代码/可执行位、不透明二进制（不做行为检查）。→ 判据：**指标的优先级只用来排序人工复核，不是概率或结论**；同一段文字换行不算新指标，整文件搬移按重命名配对。
- **★退出码三态，任何改动都要人看**：`UNCHANGED 0` / `REVIEW_REQUIRED 1`（有增删改或可执行位变化）/ `INCOMPLETE 2`（缺文件、不可读、超限、不稳定）；纯文字措辞改动也走 1；INCOMPLETE 不允许建基线。→ 判据：**安静的报告只说明“没发现”，不说明“安全”**。
- **★基线要存在被审代码改不到的地方**：快照记文件哈希、可执行位与提取到的指标；摘要只防意外损坏，不是签名、不是独立信任锚。→ 判据：**基线放同目录，等于让被审对象自己改考卷**。
- **分工 + 提升层**：既有「变更只进待审队列、消费者钉住版本」管平台侧同步队列；本条管**本地装前/升前的人工增量审阅**。→ **提升层：工具（差集与指标提取）/ 工作流（装前三态闸门）/ 可复用 Skill（升级审阅单）**。触发词：scopedelta、增量能力面、文件行号、quiet report、REVIEW_REQUIRED、INCOMPLETE、baseline 放哪、九类指标。

## r1257B-2 · 技能先“类型检查”再发布：六类结构性缺陷 + 无行号基线 + 防弱化（来源：同上 `itsthecsguy/ratchet`·`README.md`（SHA `7828e88…`）；逐串命中 `catches bad frontmatter (E006), a skill name its directory does not carry (W109), dead globs (W108), unchecked claims (W102), stale paths/scripts/symbols/env vars (W103), broken links (W105), cross-file or lockfile contradictions (E005, W106)` / `an instruction one of your own rules denies (W110)` / `a rule that never runs (W111)` / `A baseline entry is a file, a code and a message, with no line number` / `reports a baseline that grew without a --reason`）
- **★发布前跑结构检查，六类缺陷各自有码**：frontmatter 不合法（E006）、技能名与目录名不一致（W109）、永不命中的 glob（W108）、未落实的断言（W102）、过期路径/脚本/符号/环境变量（W103）、坏链接（W105）、跨文件或锁文件互相矛盾（E005/W106）。→ 判据：**这六类都能静态判出来，不需要模型读一遍**；能静态判的别放进“人工感觉”。
- **★内部矛盾与死规则单列**：一条指令被你自己的另一条规则否决（W110）、写了但永远不会被触发的规则（W111）。→ 判据：**技能里最贵的不是缺内容，是自相矛盾**——模型在前两条打架的指令之间会随机选一条。
- **★基线只记 (文件, 代码, 消息)，不记行号**：存量告警先冻结，`--strict` 只对新告警失败；这样在告警上方插几行不会把它变成“新问题”。基线可 `--prune` 删已消失项。→ 判据：**带行号的基线会随每次编辑抖动**，抖动的门禁最后一定被关掉。
- **★防弱化：基线增长必须带理由**：CI 里发现基线变长而没有 `--reason` 就失败——防止“把告警写进基线”当成修复。→ 判据：**允许静默扩容的基线，等于把门禁交给被检查者**。
- **分工 + 提升层**：与 r1257A-3「升级增量审阅」重叠约 20%（那条审变更的能力面、本条审文本自身结构），独有增量 >75%；与 `wb-skill-authoring` 既有 frontmatter/description 条目互补（那两条讲怎么写，本条讲怎么判死）。→ **提升层：可复用 Skill（发布前检查单）/ 工具（静态 lint）**。触发词：类型检查技能、E006、W109、W108、W111、死规则、自相矛盾、无行号基线、防弱化、baseline 扩容理由。

## r1258A-2 · 技能审稿先跑规则，AI 改写也要回炉（来源：skill-studio·`attaxr/skill-studio` `README.md`（SHA `7433e3c88a95527413ba345fae125309896bab8b`，2026-12-12 r1258A 经 GitHub MCP 实拉）；逐串命中 `Rule-based checks run as you type and need no AI` / `Checked output` / `run through the app's own rules, and any problems go back to the model before you see the result` / `Split into reference files` / `UPDATE_SKILLS.md` / `Skill names are never changed`）
- **★规则先行，七类各打分，AI 只补规则补不上的**：frontmatter（name/description 含"何时用"）、结构（顶级标题/跳级/空节/重复节/过长）、清晰（填充词、模糊指代、Flesch–Kincaid 阅读级）、指令质量（对冲词/自相冲突/步骤不写成命令/缺触发与示例）、冗余（重复句与同义节）、语法机制（拼写/主谓/术语一致）、自然度（套话/被动/重复开头/MUST 与 must 混用、破折号滥用）。→ 判据：**能规则化的不交给模型**——规则守可复现底线，模型只做整段改写。
- **★AI 改写产物必须再过规则才给用户**：`Checked output` 把改写结果回炉跑同一套规则，有问题退回模型重写，用户先看到的是过了门的结果。→ 判据：**AI 直出 = 把质量门交给运气**；回炉一次的成本远低于用户撞上套话与语法错。
- **★长文分流到 references，技能名永不动**：过长一节一键 split 进 `references/` 并留链接；工具"永不改技能名"（改名会断触发与已装引用）。→ 判据：**改名是破坏性动作只能人显式要求**；分流是常规动作可自动化。
- **★导出必须附迁移提示 `UPDATE_SKILLS.md`**：包里带一段"告诉编码 agent 如何更新项目中已装技能"的提示，装与升共用同一说明。→ 判据：**只给新文件不给升级路径 = 让用户手工比对**。
- **★误报可 dismiss 且可恢复**：判定误报的条目单独记账，不删规则本身；恢复时全量回来。→ 判据：**删规则 = 同类问题永久失明**；dismiss 只压这一条。
- **分工 + 提升层**：与 r1257B-2「发布前类型检查」重叠约 35%（那条查结构与死规则，本条查写作质量与 AI 产物回炉），独有增量 >55%。→ **提升层：工作流（写—查—修—导出）/ 工具（规则 lint + 回炉）/ 可复用 Skill（写作检查单）**。
- 触发词：规则先行、七类打分、checked output、回炉、split into references、UPDATE_SKILLS.md、不改技能名、dismiss 误报。

## r1258B-1 · 技能加载的三处静默降级，作者要自己验（来源：Claude Code《Extend Claude with skills》`code.claude.com/docs/en/skills`（2026-12-12 r1258B 实拉，正文 400,692 字符；逐串命中 `Claude Code reads the frontmatter only when the opening --- is the file's first line` / `If the YAML between the markers doesn't parse, the skill still loads with no fields set` / `Claude Code ignores a field it doesn't recognize without reporting an error` / `escapes angle brackets so the text can't imitate Claude Code's internal formatting` / `watches skill directories for file changes, except in bare mode`））
- **★三处静默降级，作者必须自己验**：①开头的 `---` 不在第一行 → 整份文件（连标记）当正文；②frontmatter YAML 解析失败 → 技能照样加载，但**所有字段为空**（description 没了就不触发）；③字段名拼错/多连字符 → 直接忽略且**不报错**。→ 判据：**加载成功 ≠ 配置生效**；每次改完 frontmatter 都要看实际触发与菜单名。
- **★description 会被净化，别指望它带格式**：客户端剥控制字符，并把尖括号转义，防止 description 模仿内部格式。→ 判据：**把 `<tool>`、`<rule>` 写进 description 来"教"模型的，到模型手里只剩转义文本**；指令写正文，description 只写"何时用"。
- **★改技能先确认热载边界**：普通技能目录的增删改在会话内生效（bare mode 除外）；若技能同时是插件，`.mcp.json`/`agents/`/`output-styles`/`hooks` 的改动要重载插件才生效。→ 判据：**"我改了但没生效"多半是改到了需要重载的那一层**，先分清 SKILL.md 正文与插件资源。
- **分工 + 提升层**：与 r1239B-2「MCP 技能只剩文字」重叠约 25%（那条讲分发后失效，本条讲本地加载时静默降级），与 r1257B-2「类型检查」重叠约 35%（那条查结构缺陷码，本条查运行期加载行为），独有增量 >55%。→ **提升层：可复用 Skill（作者自检清单）/ 工作流（改—验—热载确认）**。
- 触发词：静默降级、frontmatter 第一行、YAML 解析失败无字段、字段名拼错被忽略、description 尖括号转义、热载 bare mode、reload-skills。

## r1259B-3 · 同一技能重复调用要"去重贴、变了才重贴"；压缩会把已调用技能按预算带过去；触发失败按五步排查（来源：Claude Code 官方文档《Extend Claude with skills》（2026-12-12 r1259B 实拉，766,986 字符）；逐串命中 `Claude Code adds a short note that the skill is already loaded rather than a second copy of the content` / `When the rendered content differs, because the arguments changed or a dynamic context command produced new output, Claude Code appends the full content again` / `Auto-compaction carries invoked skills forward within a token budget` / `Verify the skill appears in What skills are available?` / `Invoke it directly with /skill-name if the skill is user-invocable` / `check whether Claude Code refused the skill's name` / `If the frontmatter YAML is malformed, Claude Code loads the skill body with empty metadata`）
- **★重复调用的去重键是"渲染后内容"，不是技能名**：渲染结果与上下文里那份一致时，只加一句"该技能已加载"，不再贴第二份；参数变了或动态命令产出了新输出导致渲染结果不同，才整段重贴。→ 判据：**按名字去重会漏掉"同名不同参"的情况**；按渲染字节去重既省 token 又不丢更新。
- **★自动压缩会带着已调用技能走，但有 token 预算**：会话被摘要时，已调用的技能会被搬进压缩后的上下文，且受预算约束。→ 判据：**压缩后不必重新调用技能，但也不能指望它完整保留**；关键约束要写进摘要或落到文件。
- **★技能"没生效"按五步排查，顺序不能乱**：① 描述里用用户真会说的词 → ② 看 `What skills are available?` 里到底有没有 → ③ 换句话贴近描述 → ④ 直接 `/skill-name`（若可用户触发）→ ⑤ `/skill-name` 也不认，再查**名字是否被拒**；若设了 `paths` 字段，另查路径是否匹配。→ 判据：**先怀疑描述匹配，最后才怀疑加载**；顺序反了会把配置问题误诊成模型不听指令。
- **★YAML 坏了是"静默降级"而不是"加载失败"**：frontmatter 畸形时正文照常加载、元数据为空，于是 `/skill-name` 仍能用，但模型**匹配不到描述**；要看 `--debug` 的解析错误。→ 判据：**"能手动触发"绝不能当作"技能正常"**；这是最容易漏检的一类坏技能。
- **分工 + 提升层**：与 r1258B-1（frontmatter 三处静默降级）重叠约 35%（那条讲字段被谁读、谁不读；本条讲重复调用去重、压缩携带与排查顺序），独有增量 >55%。→ **提升层：可复用 Skill（技能生命周期）/ 工作流（触发排查五步）**。触发词：already loaded、渲染去重、压缩携带技能、What skills are available、refused the skill's name、YAML 畸形空元数据、--debug。

## r1259C-3 · 技能仓要有一份"状态清单"：给有持久状态的部件写三要素，并显式声明哪些部件无状态（来源：同上，`KKKKhazix/khazix-skills`·`STATES.md`（SHA `85dd5a0139a56a0a878a998a5c27eb3e28d88672`，2026-12-12 r1259C 经 GitHub MCP 实拉）；逐串命中 `# 安装与清理状态` / `一次清理由页面按钮、data-paths 中尚未处理的路径、.cleaned 样式，以及服务器响应 ok/error/done 共同表达` / `没有持久业务状态的部分` / `不把流程文字或测试变量误算为运行状态` / `两者统一通过 .cast.lock 文件锁加临时文件原子替换写入`）
- **★每个有持久状态的部件都要写"三要素"**：① 状态枚举（如 待确认 → 处理中 → 完成/部分完成/结果未确认）；② 由什么共同表达（按钮、未处理路径、样式、响应状态码四者合起来才算一个状态）；③ 转换条件与失败语义（断线 = 连接失败，不是完成）。→ 判据：**状态"由谁表达"必须写清**，否则同一状态在不同介质里各说各话。
- **★显式声明"哪些部件没有状态"**：仓库用一节列出 `leader`/`writer`/`neat-freak` 等纯指令型技能"没有后台任务、数据库或持久业务状态"，并特意提醒**不要把流程文字或测试变量误算为运行状态**。→ 判据：**不声明"无状态"的地方，读者会自动假设有状态**，从而在升级/迁移时做多余动作。
- **★并发写靠"文件锁 + 临时文件原子替换"，不靠约定**：两份状态文件统一走 `.cast.lock` 加临时文件替换；派生子进程带 `ACTIVE=1` 防递归；只读场景用前后快照核对是否被改动，并明确"这不是系统级硬隔离"。→ 判据：**"别同时跑"是提示词，"锁 + 原子替换"才是机制**；只读校验要说清它证明的边界。
- **分工 + 提升层**：与 r1258B-2（镜像字节对账）、r1232C-2（两道上限）不同层；本条是**技能仓文档层面新增"状态清单"章节**，库内无同构条目（`done 集合` 等键 0 命中），重叠约 20%，独有增量 >75%。→ **提升层：可复用 Skill（技能仓结构）/ 工作流（升级与回滚）**。触发词：STATES.md、状态清单、无状态声明、文件锁、原子替换、防递归、快照核对。

## r1260A-2 · `!` 注入命令失败即中止整条技能调用；非零退出豁免集按 shell 分（来源：同上 `https://docs.claude.com/en/docs/claude-code/skills`（同一实拉，逐串命中 `A failed command aborts the entire skill invocation, not just its own placeholder` / `Claude never sees the skill content for that invocation` / `Shell command failed for pattern` / `any non-zero exit code counts as a failure` / `exit code 1 from search and comparison commands` / `Exit codes of 2 or higher fail even for those commands` / `append || true` / `includes grep and git diff but not find or diff` / `Injected commands never prompt for permission while the skill renders` / `a command that one of them matches still aborts`）\`）
- **★失败粒度是"整条调用"不是"那一个占位符"**：任一 `!` 命令失败 → 整次技能调用中止，Claude 根本看不到技能正文；报错形如 `Shell command failed for pattern "..."`，并附命令输出。→ 判据：**把注入命令当"取数失败就跳过"会静默变成技能没加载**——用户看到的是"技能没生效"，不是"那行没插进去"。
- **★非零退出的豁免集按 shell 不同**：默认 bash 下任何非零算失败，唯一豁免是搜索/比较类命令的 exit 1（视为正常并注入输出），≥2 仍算失败；PowerShell 是另一套集合（含 `grep`、`git diff`，但**不含** `find`、`diff`）。→ 判据：**跨 shell 的技能不能照抄豁免表**；预期会非零的检查脚本显式加 `|| true`（bash）或改成"永远 exit 0 + 自己解析输出"。
- **★注入命令先过权限，且失败面比普通工具大**：注入命令渲染时不弹确认，先逐条比权限规则——deny 命中直接中止；非 auto 模式下只要结果不是 allow 也中止；`allowed-tools` 只能预批"未匹配任何规则"的命令，deny/ask 命中仍中止。→ 判据：**技能里塞"读密钥/写盘/联网"的注入命令，等于把单点失败升级为整条技能不可用**。
- **分工 + 提升层**：与 r1259A-2 重叠约 25%（那条管授权寿命与失效矩阵），本条管注入命令的失败传播与豁免；与 r1258B-1（加载静默降级）重叠约 20%。→ **提升层：工具（注入语义）／可复用 Skill（shell 豁免对照 + 预期非零处置）。**
- 触发词：注入命令失败、整条调用中止、Shell command failed for pattern、exit 1 豁免、搜索比较命令、|| true、PowerShell 豁免集不同、注入命令不弹确认、deny 命中中止、allowed-tools 只预批未匹配项。

## r1260C-2 · 版本锁定按“发布态”走：草稿追最新、已发布冻结、恢复旧版是新建版本（来源：同上 `https://docs.n8n.io/build/agentic-context-management/skills.md`（40,085 字符）与 `https://docs.n8n.io/build/agentic-context-management.md`（3,030 字符），2026-12-12 r1260C 实拉；逐串命中 `A draft agent uses the latest version of each skill, unless you pinned a version in the agent` / `A published agent keeps the version it had when you published it` / `When a skill changes, a published agent that uses it shows unpublished changes` / `Restore as new version` / `A save that changes nothing creates no version`）\`
- **★版本跟随由 agent 的状态决定，不由技能的新旧决定**：草稿态 agent 用每个技能的最新版本（除非显式 pin），已发布 agent 冻结在发布时的版本，只有**再次发布该 agent** 才会前进。→ 判据：**"技能更新了"和"线上变了"是两件事**——改技能不会自动改线上行为，这是特性不是延迟。
- **★"有未发布改动"是可观察状态，不是口头承诺**：技能变化后，用到它的已发布 agent 会显示 unpublished changes。→ 判据：**把差异做成状态位**，别靠人记得"我改过但没发"。
- **★恢复旧版 = 生成一个新版本**：从历史版本选 `Restore as new version`，历史不被改写；空保存不产生版本。→ 判据：**版本历史只追加、不重写**——回滚也要留痕，否则无法解释线上为何回到旧行为。
- **★pin 是唯一的例外通道**：草稿态默认追最新，只有显式 pin 才冻结；pin 与"发布冻结"是两种不同机制。→ 判据：**先问"冻结的理由是发布还是调试"**，再决定用 pin 还是用发布态。
- **分工 + 提升层**：与既有"技能版本化"条目重叠约 35%（那条讲版本号与变更记录），本条讲**发布态驱动的版本解析**与**回滚即新版本**。独有增量 >60%。→ **提升层：可复用 Skill（版本治理）／工作流（发布核对）。**
- 触发词：草稿追最新、已发布冻结、重新发布才前进、unpublished changes、Restore as new version、空保存不建版本、pin 例外。

## r1261C-1 · 技能写入被拒要给出"改名/改 frontmatter/缩短/删行"四类修法；自动瘦身产物是 references（来源：OpenClaw 官方《Skill Workshop》`https://docs.openclaw.ai/tools/skill-workshop`（302,344 字符，2026-12-12 r1261C 实拉；逐串命中 `The error names the fix` / `rename the skill, correct the frontmatter, shorten the description or SKILL.md, or remove the flagged line` / `Sandboxed runs do not get the tool` / `add the tool to tools.allow or tools.alsoAllow` / `A skill was split into references` / `The daily skill diet shrank it` / `openclaw skills workshop restore`））
- **★拒绝不是终点，错误必须点名可执行的修法**：写入被拒不抛裸错，而是直接给出四类定位——重命名技能、修 frontmatter、缩短 description 或 SKILL.md、删掉被标记的那一行。→ 判据：**校验失败要"指到字段级并给动作"**，只说"格式不合法"等于把返工丢回给人。
- **★沙箱里的会话拿不到写技能的工具**：要写得换非沙箱会话或 CLI，或在 `tools.allow` / `tools.alsoAllow` 里显式加回；`openclaw doctor` 会逐 agent 跑 `skill-workshop/tool-policy` 检查并点名是哪层配置把工具藏了。→ 判据：**"工具不见了"先查策略层而不是重装**，并且写操作不该在隔离环境里发生。
- **★自动瘦身的产物形态是"把过大 SKILL.md 拆成 references"，不是删内容**：每日 skill diet 只缩体积、不改规则，拆完可用 `skills workshop restore <name>` 回滚；同理 30 天无活动是归档而非删除。→ 判据：**瘦身=改结构（正文→references）+ 可 restore**，这与本库"SKILL.md 500 行上限先沉档到 references"是同一手法，可直接复用为常规动作。
- **分工 + 提升层**：与库内既有"技能超长先沉 references"重叠约 40%，独有增量 >55%——本条给的是**四类具名修法**、**沙箱无工具与策略层定位**、**瘦身产物形态 + restore 命令**。→ **提升层：工具（写入校验反馈）／工作流（超长技能治理）。**
- 触发词：error names the fix、rename/frontmatter/shorten/remove flagged line、sandboxed runs、tools.allow、split into references、skills workshop restore、30 天归档。

## r1270A-1 · 条件激活：降级技能只在主力能力缺席时暴露，两套实现不得同时抢触发（来源：Hermes Agent 官方 Skills 文档 `https://hermes-agent.nousresearch.com/docs/user-guide/features/skills`（692,391B，2026-12-12 r1270A 实拉）；逐串命中 `fallback_for_toolsets` / `Show ONLY when these toolsets are unavailable` / `stays hidden while the web toolset is available and appears only when it is disabled, so the agent still has a search path` / `Skills without any conditional fields behave exactly as before — they're always shown`；全库 `fallback_for_tools` 0、`requires_toolsets` 0、`降级技能` 0）
- **★技能按"当前会话有哪些工具"自动显隐**：`fallback_for_toolsets: [web]` = 该工具集**可用时隐藏**、缺席时出现；`requires_toolsets` 反向 = 只在工具集可用时出现；另有 `fallback_for_tools` / `requires_tools` 两个按**单个工具**核的版本。原文举例：一个 curl 检索技能声明 `fallback_for_toolsets: [web]` 后，**web 工具集在时它不出现，被禁用时才出现**，agent 仍有检索路径。
- **★判据：降级方案要"结构性缺席"，不要靠模型临场挑**：本地/免费替代品写成 fallback 技能，主力在场就永远不进候选，从根上消除"两套路径抢触发"（与既有"技能抢触发"评测同向，本条给的是**结构性消除法**而不是测出来再改 description）。
- **★粒度跟着依赖走**：依赖一整套能力用 `toolsets`，只依赖一个具体工具用 `tools`；没有声明任何条件字段的技能行为不变（永远可见），所以这是**纯增量**字段，不会悄悄改老技能。
- **★我方等价落地**：harness 不支持该字段时，在 description 与索引里成对写"主力 X / 降级 Y（仅当 X 不可用）"，并在触发词里带条件句；不写就等于两套都常驻候选。
- **提升层**：可复用 Skill（技能可见性设计）／工作流（能力缺席时的降级路径）。触发词：fallback_for_toolsets、requires_toolsets、fallback_for_tools、requires_tools、条件激活、降级技能、hidden while available。

## r1272A-3 · 技能是“指令”不是“能力”：写入走批准卡片、creator 先访谈、按归属定可见域（来源：GitHub `CopilotKit/OpenBot`·`README.md`，SHA `74f08c649b4b2023f010d906c2b8d910c7310316`，2026-12-12 r1272A 实拉；逐串命中 `Skills are instructions, not capabilities` / `personal skills attach only to Bots their author owns` / `deployment skills are admin-owned` / `saves it only when you approve the card` / `a Bot granted the shipped skill-creator skill also interviews you about it first`；全库 `instructions, not capabilities` 0、`approve the card` 0、`保存前确认` 0、`批准后写入` 0）
- **★技能给的是“怎么做”，不是“能做什么”**：原文「Skills are instructions, not capabilities」。→ 判据：**“装了技能还是干不了”先查工具/权限面，不要继续改技能正文**；把权限写进技能描述里只是许愿，真正的边界在工具授权那一层。
- **★代理写技能是“提议”，落盘要人批卡片**：原文「saves it only when you approve the card」。→ 判据：**起草与落盘分成两步**——代理可以在会话里攒草稿，但写进技能库前必须有一次明确的批准动作；否则模型会把自己的臆测固化成“规则”，下一轮所有人按错的规矩办事。
- **★有 creator 技能时先访谈再起草**：原文「a `skill-creator` skill also interviews you about it first」。→ 判据：**先问清触发场景、边界与不适用情形，再写正文**；跳过访谈直接生成，返工通常发生在“这份技能什么时候不该触发”这一段。
- **★可见域按归属切**：个人技能只挂作者自己的 Bot（`attach only to Bots their author owns`），部署技能归管理员（`admin-owned`）。→ 判据：**同一份正文在不同归属下可见性不同**；排查“别人为什么用不到我这份技能”先看归属，不要先怀疑加载机制。
- **与既有条分工**：`技能归属权（单写者）` 与“身份二元组”管**谁可写、它是谁**；本条管**写入前的批准卡片闸、指令≠能力、creator 先访谈、归属决定可见域**，重叠约 45%，独有增量 >55%。
- **提升层**：可复用 Skill（技能写入流程）／工具（指令与权限分离）。
- **触发词**：instructions not capabilities、approve the card、skill-creator interviews、personal vs deployment skills、装了技能还是没权限、草稿落盘、归属可见域。

## r1274A-3 · 装技能要“拷贝并解链”，运行期版本不可变；审计产物默认私有（来源：GitHub `cloudflare/security-audit-skill`·`README.md`，SHA `fb9ea87ae968976196ec24a0a4ac06a9f2eb2c2d`，2026-12-12 r1274A 经 GitHub contents API 实拉；逐串命中 `Copy it, with links resolved, rather than linking to the clone: a skill that changes during an audit mixes two versions` / `plan-units.cjs warns about a symlink or uncommitted changes` / `Keep the report and the baseline private: they list defects that are not fixed yet`；全库 `一次运行混两版本` 0、`攻击地图` 0，md 正文对 `版本不可变`/`未提交改动` 0 命中）
- **★装技能用复制，不要软链到工作副本**：`Copy it, with links resolved, rather than linking to the clone`。→ 判据：**一次运行只能读一个版本**；软链指向正在改的仓库，等于让同一次任务前半段用旧规则、后半段用新规则。
- **★运行期自检 symlink 与未提交改动**：脚本会 `warns about a symlink or uncommitted changes`。→ 判据：**不可复现的结论不值得信**；出现这两种状态就告警并在报告里注明“本次不是单一版本”。
- **★更新 = 重新 pull + 重新 copy**：原文安装段就是这么写的（`To update, pull and copy again`）。→ 判据：**原地改安装目录是最隐蔽的漂移源**；安装副本只读，改动回到源仓库。
- **★审计产物默认私有**：`Keep the report and the baseline private: they list defects that are not fixed yet`。→ 判据：**未修缺陷清单就是攻击地图**；缺陷报告与 baseline 不进公开仓库、不进共享盘默认目录。
- **与既有条分工**：`wb-skill-authoring` 已有批准卡片、指令≠能力、归属可见域；本条管**安装态（复制/解链/只读）与运行期一致性、产物密级**，重叠约 30%，独有增量 >65%。
- **提升层**：工具（安装方式）／工作流（运行期一致性）／可复用 Skill（装技能四步：clone→copy -rL→chmod 只读→更新重装）。
- **触发词**：copy with links resolved、symlink 告警、uncommitted changes、同一次运行混两版本、baseline 私有、攻击地图。

## r1285B-1 · 描述触发要拿 20 条正负样本实测：spec 硬顶 1024 字符，简单任务本来就不该触发（来源：agentskills.io `skill-creation/optimizing-descriptions.md` 13,719 字符，2026-12-13 r1285B 首次拉到该站；逐串命中 `Aim for about 20 queries` / `hard limit of 1024 characters` / `only consult skills for tasks that require knowledge` / `even if they don't explicitly mention`；全库 `should_trigger` 0 命中）
- **★描述能不能触发，靠一组带标签的实测题判定**：`Aim for about 20 queries`，8–10 条应触发、8–10 条不应触发；应触发的要跨"措辞（正式/口语/错字）""明说程度（点名领域 vs 只描述需求）""细节量与步数"三轴分布。→ 判据：**凭感觉写描述等于没测**；描述改一次就重跑这 20 条。
- **★description 硬顶按客户端取更严的 1024，本库执行更严的 320（推荐 ≤260）**：Agent Skills spec 写 `hard limit of 1024 characters`，Claude Code 侧是 1,536；同一份描述要按更严的那个写。本库 `skill_gap_audit.py` 硬限 ≤320 字符（`audit_skill_budget.py` / `sink_budget.py` / `rsi_eval.py` 静态闸同为 320，>260 软告警），因此在本库写作与机检以 320（推荐 260）为准。→ 判据：**多端分发取交集，本库取更严的 320**，别按某个客户端放宽。
- **★简单一步任务本来就不会触发，这是设计不是 bug**：`agents typically only consult skills for tasks that require knowledge or capabilities beyond what they can handle alone`。→ 判据：**拿"读这个 PDF"测触发会说描述失灵**；测试题要选"模型单独做会做错"的那类。
- **★描述要"往前推"而不是"守边界"**：主动列适用场景，包括用户没点名领域的说法（"even if they don't explicitly mention 'CSV'"）。→ 判据：**触发率低先加场景句**，不是加关键词堆。
- **与 `r1284B-1`/`r1284C-1` 分工**：那两条管预算与字段硬顶（1%/1,536）；本条管**触发准确率的实测方法**（外部 spec 引文 1024 字符；本库执行硬限 320 / 推荐 260），重叠约 30%，独有增量 >65%。→ **提升层**：工作流（描述回归测试）／可复用 Skill（20 条 eval 模板）。触发词：should_trigger、trigger eval queries、1024 characters、320 字符上限、pushy description。

## r1294A-1 · 写给代理看的文档：两种载荷、信息层级阶梯、完成判据的清晰与要求、引导词与否定陷阱（来源：GitHub `mattpocock/skills`·`skills/productivity/writing-for-agents/SKILL.md`（SHA a37608da），2026-12-13 r1294A 经 GitHub contents API 实拉；逐串命中 `Every document and pointer you add spends one of two budgets` / `Context load` / `Cognitive load` / `the human is the index` / `information hierarchy, a ladder ranked by how immediately the agent needs the material` / `Progressive disclosure is the move down the ladder` / `premature completion` / `sharpen the bound first` / `Hiding only works across a real context boundary` / `Leading words` / `steering by prohibition drags the forbidden behaviour into context` / `no-op`）
（正文已下沉至 `references/knowledge-base.md`）

## r1440C-3 · 技能"写好了"不等于"用上了、有用了"：先证被加载，再证有增益（来源：arXiv 2612.27668《Governing an AI-Built Evaluation: audit-xls》，2026-12-17 提交，13 阶段协议、36 次运行 18 对配对，2026-12-19 r1440C 实拉；逐串判重 `审计型基准` 0 · `变异测试的评分器` 0 · `13 阶段` 0）
- **★最常见的"技能无效"其实是没被加载**：客户端一个选项把该技能从每次请求里静默移除，前面所有评测都在测"没装技能"。→ 判据：技能上线前先打一条**加载断言**（日志/回执里能看到它被选中），再谈效果。
- **★配对实测可以是"零增益、更贵"**：同一提示、开/关技能各 18 次，检出与定位两边都到顶，结构化诊断反而 15/18 < 18/18，单次 API 成本 **+25.2%**、耗时 **+14.0%**。作者据此判定"继续优化不值得"——**技能不是越多越好，先证增益再迭代**。
- **★评测系统本身要独立造**：真值 oracle 独立实现、评分器做变异测试、沙箱设预算上限；分上下文复核 + 模拟运行资格认证各抓到过前一层漏掉的缺陷。**提升层**：工作流（技能验收）/ 工具（加载断言与独立 oracle）。触发词：加载断言、零增益更贵、变异测试评分器、13 阶段协议。

## r1444A-3 · 自改进要"双层嵌套 + 可见反馈/封存留出分离"，改进阈值必须显著高于测量噪声（来源：arXiv 2612.29132《Recurva: Explicit Recursive Self-Improvement via Nested Loops》，2026-12-17 提交，Harness² 双层案例，2026-12-19 r1444A 实拉；逐串判重 `Recurva` 0 · `封存留出` 0 · `2612.29132` 0）
- **协议**：内层跑一个自足的自改进环，外层优化"改进机制本身"，且内层只能用可见反馈 X、评估只用封存留出 Y——两者物理隔离，否则"改得更快"与"变得更好"分不开。
- **可诊断的负结果**：CyberGym 复现率 28.47%→42.87%，但在无客观在线反馈、基线余量小的 Harvey LAB 上无显著增益；A/B 显示筛选阈值落在测量噪声内、内层更新过拟合可见反馈而不泛化——**阈值落在噪声里就等于没设阈值**。
- **落到技能库**：每次改 SKILL.md 的"改进"要先声明阈值与噪声带（同内容重跑 3 次的波动幅度），提升小于噪声带即记为"未证明改进"；留出集（历史真实任务）不得参与改写决策。

## r1464A-4 · 以错误类别为技能修订单位：一类错误一个细粒度技能，避免混修互扰（来源：arXiv 2611.37670《SkillACE: Fine-Grained Agent Skill Evolution via an Adaptive Error Taxonomy》，2026-11-27，四个 agentic 基准 + 跨模型迁移；2026-12-20 r1464A 实拉 abs；逐串判重 `2611.37670` 0 · `SkillACE` 0 · `误差分类` 0）
（正文已下沉至 `references/knowledge-base.md`）

## r1464C-3 · 工具描述是选错工具的瓶颈：按触发场景/取值范围/返回与失败/区分句四件套改写，150+ 候选下降退化 29.23%（来源：arXiv 2602.20426《Learning to Rewrite Tool Descriptions for Reliable LLM-Agent Tool Use》，2026-04-29 v2，StableToolBench + 跨域迁移；2026-12-20 r1464C 实拉 abs；逐串判重 `2602.20426` 0 · `Trace-Free` 0 · `工具描述` 215 处均为泛述命名，无改写四件套）
（正文已下沉至 `references/knowledge-base.md`）

## r1476C-3 · 没有标准答案时也能进化技能，但要拆成两步：批评质量决定"改得对不对"，验证环节决定"留不留"；后者才是瓶颈（来源：arXiv 2612.13587《Reference-Free Skill-Based Self-Evolution for Professional Work》，2026-12 提交；2026-12-20 r1476C 实拉摘要；与既有 SkillOpt 条目重叠约 45%，保留 reference-free 与两步拆分增量）
- **原文戳的假设**：现有"技能自演化"方法都依赖**外部验证器**判定哪条轨迹成功、哪条失败。但大量真实职业任务的成功是**定性的、隐含的、难以验证的**，这个假设直接失效。
- **SkillOpt-GDP 的做法**：**完全无参考**——用 LLM 自己批评轨迹、生成技能、并**验证拟议更新**，不用 ground-truth 也不用 rubric。结果：GDPval 上加权 rubric 分**最高 +5.0 绝对分**；学到的技能**迁移到没见过的 JobBench 任务**仍 **+4.3**。作者另建 **GDPJudgeBench** 诊断benchmark，发现：**批评质量决定候选技能更新有没有用**，**验证环节决定更新是否被正确保留**，并明确把 **LLM 自我验证**列为可扩展自演化的**关键瓶颈**。
- **判据（没有标准答案还要改自己的技能/流程时）**：① 把"**改什么**"与"**留不留**"分成两个独立步骤，别在同一次思考里既提改动又拍板保留；② 批评要具体到"哪一步、哪句输出、错在哪类失败"，笼统评"整体还行/不太好"不产生可用更新；③ 保留判据要**独立再评一次**，且优先看"这条改动是否解释了已知的失败案例"；④ 承认自我验证是短板：重要改动加一次**外部信号**（用户反馈、真实任务结果、他人复核），纯自评只用于低风险流程；⑤ 迁移性要测——把技能用到**没见过的任务**上，掉分说明它只记住了原任务的表面特征。
- **边界**：GDPval / JobBench 是职业任务基准，+5.0 / +4.3 为绝对分提升，任务域不同不可直接套用；无参考不等于无成本，自我批评调用次数会增加。
- **提升层**：可复用 Skill（改动-保留两段式）／工作流（无真值场景下的验证补位）。

## r1477C-3 · 把理论写成技能的五步：规则原子化→语义合并→机制抽象→单一事实源→分层披露（来源：arXiv 2609.15188《MUSE: A Theory-Harnessed Story Engine for Vibe Narrativizing》，2026-09 提交；2026-12-20 r1477C 实拉摘要；判重 `rule atomization`/`layered disclosure`/`规则原子化` 全库 0）
- **★五步是"把一套理论变成可执行规则"的通用工序**（原文用 Robert McKee 的故事理论做示范）：① **规则原子化**（一条规则只说一件事）② **语义合并**（同义/近义规则并成一条，去掉重复表述）③ **机制抽象**（把具体例子背后的因果抽出来，写成可迁移的机制句）④ **单一事实源**（同一约束只在一处定义，别处引用）⑤ **分层披露**（按需要逐步展开，不是一次倒完）。→ 判据：技能文件里一条规则塞了三个条件、两处重复定义同一约束，就是没做①②④。
- **★典型例子负责"判边界"**：原文说典型例子用来澄清**依赖语境与审美目的**的判断——凡是靠"看情况"的规则，必须配 1 个正例 + 1 个会被误判的反例，否则规则不可执行。
- **★中间交付物承载决策**：harness 把故事决策保存在设计、角色、场景、修订四个中间产物里，后面每一步都读前面的产物而不是重述。→ 判据：多步任务要落**中间产物**，不要靠"记得前面说过什么"。
- **★效果（论文自述，未独立复核）**：四个基座模型上 WritingBench **+1.1~6.2 分**，是同类多阶段系统里唯一全面涨的；LongStoryEval 在其中三个模型上涨 **10 分以上**；消融显示**结构设计贡献最大**，人物线带来"声音"层面的效果，修订环节再加一层。
- **边界**：指标是故事写作，但五步工序与写作域无关；本库用它写技能文件，比用它写小说价值大。
- **提升层**：可复用 Skill（技能文件编写工序）／工作流（中间产物承载决策）。

## r1479A-1 · Skill 的价值三段式：给模型不知道的信息 + 排成顺序步骤 + 每步在本环境能执行；留一消融显示只有 procedure 改变行动路径（来源：arXiv 2612.12725《What Makes an Agent Skill Effective?》，Claude Haiku 4.5 / Sonnet 5 在 Claude Code 内、12 个 SWE-bench Lite issue + 12 个注入 QuixBugs 的自建仓、1,728 次全记录运行，2026-12-20 r1479A 实拉摘要；逐串判重 `2612.12725` 0 · `leave-one-out ablation` 0 · `skill component` 0）
- **★核心判据**：整份 skill 把解决率 **30.6%→88.9%**（Haiku）、**80.6%→100%**（Sonnet），机理是**直接把 agent 指到要改的文件**（弱模型带 skill 胜强模型不带）；但 issue 本身已点名受影响包时 skill **无可测效果** → 只写模型猜不到的，别复述任务里已有的。
- 单段删除对通过率影响 **≤6.9 点**（12 任务分辨不出），换轨迹指标才分开：删 procedure 使"首次编辑命中目标文件"**延迟最多（p<0.001）**——procedure 是把"定位到缺陷"变成"动手修"的那一步。**自检三问**：这条信息模型原本知道吗？排成第 1→2 步了吗？每步在当前环境（工具/权限/路径）能执行吗？有一否就别放进正文。全文 `references/r1479A-1_Skill四段留一消融.md`
- **提升层**：可复用 Skill / 工作流

## r1483A-3 · 技能要"测量门控"地长：修正是可重放任务、一次只加一条、净增益且无任务变差才留（来源：arXiv 2610.14216《Cortex: Measurement-Gated Evolution and Pruning of Coding-Agent Skills and Rules》，2026-10 提交，Claude Haiku 4.5 实测；2026-12-20 r1483A 实拉 abs；双键判重 `measurement-gated` 0 · `Cortex` 0 · `net gain` 0）
- **★harness 三件**：项目文件 / 按需打开的 skill / 读匹配文件就自动加载的 rule；开发者每次纠正都往里加，但"成功一次"不算证据——同一 agent 这次过、下次可能挂。
- **★加入流程**：把会话里的修正存成**可重放任务** → 找出反复出现的修正 → **一次只写一条** skill 或 rule → 有/无各跑多次，**净收益为正且没有任何任务明显变差**才保留。
- **★删除也走同一套**：旧文本先跑对照再删；**从未被 agent 读到的文本不加也不删**（不许凭感觉增删）。
- **★投放方式决定收益**：自动加载的 rule 干了大部分活；skill 只在"随该任务会读到的文件一起提供"时有用；**每轮都提供的 skill 很少被用**。
- **判据**：每加一条先写清"替代哪次重复修正 / 对照怎么跑 / 允许的最大劣化"，三项缺一不入库。**提升层**：工具（技能治理）／工作流。

## r1484A-1 · 技能合并别整篇糅：保留主技能骨架，只把差异行为按"适用条件"选择性激活（来源：arXiv 2611.36142《History-Based Behavior Transfer》）
- **来源**：arXiv 2611.36142，2026-12 提交，2026-12-20 r1484A 实拉 abs；逐串判重 `2611.36142` 0 · `History-Based Behavior Transfer` 0 · `行为迁移` 仅 wb-execute-discipline 泛提 · `适用条件` 4 处均非"条件-行为对"口径。
- **★两个优化过的技能合并，直接糅会踩三个坑**：指令冲突、行为粒度不匹配、上下文无关的行为搬运（某个技能里"先列三个方案"的好行为被搬到不需要方案的场景就成噪声）。
- **★做法（四步）**：① 从候选技能里选**一个主技能**立骨架；② 把其余技能与主技能的**行为差异单独抽出来**；③ 把每条差异挂回它自己优化史里的**收益/回归证据**；④ 对比正反效果，为每条行为推出**显式适用条件**，以「条件-行为对」形式写进主技能，按条件选择性激活。
- **判据**：合并两条经验时，先问"这条在什么条件下才该生效"，答不出条件就说明它只是主技能默认行为的一部分，不要单列；答得出就写成 `当 <条件> 时 <行为>`，并附上它在原技能里带来过什么收益或回归。**提升层**：可复用 Skill（条件化合并）/ 工作流（多版技能收敛）。

## r1486C-1 · 技能库的系统性浪费有实测分布：26.4% 没写路由描述、正文六成不可执行、引用文件一次注入上万 token（SA · 2026-12-20 实拉；全文 `references/r1486C_SkillReducer_技能瘦身两段式.md`）
- **★先量化再改**：55,315 个公开技能的大样本实测——26.4% 完全没有路由描述（模型不知道何时该用它），正文超过 60% 是"背景/说明"而非可执行规则，引用文件单次调用可注入数万 token。
- **两段式做法**：① 路由层——压缩冗长描述，缺描述的用对抗式差分调试（把描述当被逼近的补丁，反复删改看路由命中是否掉）生成；② 正文层——先按类型分类，再把"可执行核心规则"与"补充材料"用渐进披露拆开，补充材料按需加载；改完做忠实性校验（改后的规则是否仍与原意等价）+ 自纠循环。
- **对我们的直接用法**：本库 140 个技能贴 500 行上限、KB 极巨，正是这个分布的样本。每条规则问一句"这是可执行指令还是背景说明"，背景下沉到 references，SKILL.md 只留能照做的句子；frontmatter 的 description 必须写"何时用"而不只是"是什么"。
- **提升层**：可复用 Skill（技能写作与瘦身）；与 r1484C 过度工程量化分工：那条管"要不要加抽象"，本条管"已写的字该不该在这层"。
- 来源：arXiv 2603.29919《SkillReducer: Optimizing LLM Agent Skills for Token Efficiency》摘要实拉（2026-12-20）。判重：`SkillReducer` 0 · `路由描述` 0，四态=增。

## r1488D-1 · 验证出口要独立成文件：每条检查＝命令＋「什么算通过」＋严重度＋何时跑，且禁止 LLM 当判官（来源：GitHub `muratcankoylan/BACKPRESSURE` SHA `eb84a13`，README 9,246B / SKILL.md 4,187B / BACKPRESSURE.md 2,111B，2026-12-23 经 GitHub MCP 实拉；逐串命中 `how to know they are wrong` / `Mixing verification checks into agent instructions buries them` / `Deterministic over probabilistic` / `Soft enforcement is not enforcement` / `No LLM-as-judge checks` / `Max 15-20 checks total`；全文 `references/r1488D_验证出口BACKPRESSURE.md`）
- **★三类关注点分文件**：`AGENTS.md`/`CLAUDE.md` 管"该怎么干"、`SKILL.md` 管"某能力怎么用"、验证文件管"怎么知道自己错了"——混进指令里会被埋掉（逐字 `buries them`），单列才把"我们凭什么判定它对了"写成显式合同。
- **每条检查五字段**：`<命令> — <什么算通过>` + `severity: blocking|warning` + `when: after-every-change|before-commit|on-demand` + `notes: 为什么存在`；命令必须能从项目根复制执行、不得虚构，单文件 15–20 条封顶；节序 Build→Types→Tests→Lint→Architecture→Contracts→Performance→Custom（原文 SKILL.md 把 Lint 写在 Tests 前，两处不一致，以 README 表格为准）。
- **★三条铁律**：确定性优先（同一输入同一结果，"检查要有观点就不是检查"）；blocking 必须真拦（`Soft enforcement is not enforcement`）；起步只用现成的——已有 test/lint/typecheck 就是检查，不新建基建。
- **★按事故长大**：只在"发生了没被抓住的错误"时加一条，文件靠事故生长不靠事前设计；`Contracts` 节放 learning tests（对读不到源码的外部 API/SDK/CLI 写断言，升依赖重跑）。人审设计、机器审正确性。
- **与反合理化表成对**：反合理化表（r698A）管"别找借口"，验证出口管"做完的证据是什么"——只前者把纪律写成口号，只后者漏掉绕过路径。**落地判据**：本库技能若产出可机械判定物，正文加 `## 验证出口`，列 3–6 条真能跑的命令（如 `python3 _tools/audit_skill_budget.py`、`python3 _tools/skill_gap_audit.py --full`），不写"确认无误"。**提升层**：可复用 Skill（自检契约）/ 工作流（改完即跑 blocking）。

## r1501A-1 · 描述触发率要按「触发率协议」量化：20 条含近邻负例、每条 3 跑、60/40 固定切分、按验证集成效选最优（来源：agentskills.io `/skill-creation/optimizing-descriptions.md`，13,719 字符，2026-12-21 r1501A 实拉；逐串命中 `An under-specified description means the skill won't trigger when it should; an over-broad description means it triggers when it shouldn't` / `Aim for about 20 queries: 8-10 that should trigger and 8-10 that shouldn't` / `queries that share keywords or concepts with your skill but actually need something different` / `Run each query multiple times (3 is a reasonable starting point)` / `A should-trigger query passes if its trigger rate is above a threshold (0.5 is a reasonable default)` / `queries you set aside and only use to check whether improvements generalize` / `Only use train set failures to guide your changes` / `an earlier iteration might have a higher validation pass rate than later ones that overfit to the train set` / `Avoid adding specific keywords from failed queries` / `Five iterations is usually enough` / `descriptions tend to grow during optimization`）
- **★描述管的是"该不该载入"，不是"好不好用"**：启动时只加载 name 与 description，描述欠具体则该触发不触发，描述过宽则会误触发；此外简单一步任务本来就不该触发技能（agent 自己能做），写描述别指望它抢简单活。
- **★测试集要 20 条、正负各 8–10**：负例必须是**近邻误触发**（共享关键词但要做别的事，如"改 Excel 预算表公式"之于 CSV 分析），"写个斐波那契""今天天气"这类零重叠负例测不出精度。
- **★判定按触发率而非单次**：每条 query 跑 3 次，触发率 >0.5 判过（正例）；负例 <0.5 判过。每条只跑一次会把随机性当结论。
- **★60/40 固定切分防过拟合**：约 60% 训练集用于找失败并改描述，40% 验证集只用来检验泛化；切分后**固定不动**（且两边正负比例一致）。修改只允许依据训练集失败，看验证集去调＝自己给自己判卷。
- **★按验证集通过率选版本，最优未必是最后一版**：迭代 5 轮左右够；描述会在优化中变长，每轮都要查本库 320 字符上限（推荐 ≤260；外部 spec 的 1024 字符仅作引用上限）；改完再拿 5–10 条**从未参与优化**的新 query 做一次诚实检验。
- **★别把失败 query 的关键词塞进描述**：那是记答案不是泛化；应抽象成"这类需求"再补适用场景。
- **判重**：库内 `trigger rate` 0、`validation set` 0；与 §r1282A-3「描述往前推」互补（那条给加场景句的方向，本条给可复现的量化判据），重叠约 30%。**提升层**：可复用 Skill（触发率评测协议）／工作流（描述迭代五步）。
- 触发词：trigger rate、should_trigger、near-miss 负例、20 queries、train/validation 切分、best iteration not last、5 轮上限、1024 字符膨胀（外部 spec 引文）、description 320 字符膨胀（本库硬限）。

## r1580A-3 写技能先三分：长期要求 / 示例 / 一次性绕行
- 见 references/knowledge-base.md §r1580A-3（长期要求／示例／一次性绕行三分，绕行不得升格为规则）。
- **r1599A-1** 技能校验报错要指到文件:行:目标，并分清「结果不可得」「技能不可用」「链接未验证」「链接无效」（来源：openclaw releases 2026.12.12 §Skills（PR #216252）；逐串命中 `English Skills notices now identify the file, line and target of a broken reference` / `They also distinguish an unavailable security result from an unavailable skill and an unverified ClawHub link from an invalid one`）→ 全文见 `references/knowledge-base.md` §r1599A-1；本行仅留路由。
- **r1610B-1** 服务型 Skill 薄适配与对照评测：skill 复制≠安装、保留已有配置、provider/model/endpoint/key env 四项匹配、OAuth 不能当 key、最小 JSON completion 验连通；helper 透传原生参数不另造 schema，--describe 只读、ok:true 仅代表返回；评测在带 skill 与全新无 skill 会话用同模型/工具/输入跑，含 non-trigger 样例，mock 与 live 分开报（来源：Thysrael/Horizon docs/agent-skill.md 1,709 字符，2026-12-25 r1610-B 实拉；逐串命中 `--describe` / `non-trigger examples` / `same model, tools, and inputs`）→ 全文见 `references/knowledge-base.md` §r1610B-1；本行仅留路由。
