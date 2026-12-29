# wb-workspace-architecture 细则下沉 · 知识库

> **[kb-split-v2] 2026-12-26 两层索引改造**：原有 54 节 / 92845 B 正文已**逐字外置**到 `kb/` 下 2 个分片（单片 ≤60000 B，节不被切断），本文件只保留原始说明 + 分片索引。查法：先在本表定位片号 → `Grep` 该片 → 读 1 节。原文字未改、只换路径。

## 分片索引

| 片 | 文件 | 节数 | 字节 | 首节 | 末节 |
|---:|---|---:|---:|---|---|
| 1 | `kb/001.md` | 34 | 59,823 | r1236C-1 · 浅克隆边界是共享的：链接工作树跟着基库一起浅；修浅只能在维护窗口里做， | r1337B-4 · 归属以记录的顺序账为准、不从 cwd 反推；目录"查不到"保留既有归属 |
| 2 | `kb/002.md` | 20 | 33,082 | r1340A-1 · 标签页认领按“优先带→最长匹配→注册序”三级排序；一个 kind 可同 | r1557C-2 · 自动化的会话归属：后续请求排进正在跑的那一次，摘要换版也不许跳到别的会 |

## r1274B-3 · 外来工具与导入产物的落位：自带副本不替换系统、第三方进独立子目录、密钥显式开关（来源：GitHub `NousResearch/hermes-agent`·`README.md`，SHA `0bb5282dcf5b0daa162a5d843782eb39e5da0499`，2026-12-12 r1274B 经 GitHub contents API 实拉；逐串命中 `it stages the verified Git for Windows archive in Hermes' tool store. It does not replace your system Git` / `user-created skills → ~/.hermes/skills/openclaw-imports/` / `allowlisted secrets ... only with --migrate-secrets` / `--dry-run preview what would be migrated`；全库 `tool store` 0、`openclaw-imports` 0、`migrate-secrets` 0、`不替换系统` 0）
- **★安装器要自带依赖，不覆盖系统副本**：缺 Git 时把它 stage 在 `Hermes' tool store`，并明说 `It does not replace your system Git`。→ 判据：**系统工具是别人的契约**（别的程序按旧版本写的），安装器只该在自己的目录里放一份受控副本；覆盖系统副本是把“我的依赖”变成“所有人的依赖”。
- **★导入产物进独立子目录，不与自有资产混层**：`~/.hermes/skills/openclaw-imports/`。→ 判据：**导入即分类**——独立命名空间让“整体回滚/重新导入/只读审阅”都变成一次目录操作，而不是逐条挑。
- **★密钥迁移默认关闭、显式开关加白名单**：`allowlisted secrets ... only with --migrate-secrets`。→ 判据：**迁移默认只搬结构与内容，不搬凭据**；要搬就点名白名单（原文只列 5 类），不做“全搬”。
- **★迁移先预览**：`--dry-run preview what would be migrated`。→ 判据：**先看清单再动手**；导入是覆盖式风险操作，预览是唯一低成本的后悔药。
- **与既有条分工**：`wb-workspace-architecture` 已有三层配置面与目录约定；本条管**依赖副本落位、导入命名空间、密钥迁移开关**，重叠约 30%，独有增量 >65%。
- **提升层**：工具（安装/迁移落位）／工作流（先预览后导入）／可复用 Skill（迁移四答：自带还是覆盖、放哪个命名空间、密钥搬不搬、预览了吗）。
- **触发词**：tool store、does not replace your system Git、openclaw-imports、migrate-secrets、dry-run 预览、导入即分类。

## r1276A-1 · 工作区状态拆成「事实图 + 探索图」两张：程序算去重与包含、agent 只交原始观测，靠锚点算覆盖（来源：GitHub `BaaRai/ARTEX`·`README.md`，SHA `24d499c575526e23939e5c47afabca907a2bebb1`，2026-12-12 r1276A 经 GitHub contents API 实拉；逐串命中 `one for what you know about the target, one for how the test is progressing` / `Parent-child relationships and deduplication keys are computed by the program; agents only submit raw observations` / `goal / intent / fact / finding / hint` / `spawns / derived_from / yields / proves` / `exploration_anchors(node_id, asset_id)` ties intents, facts and findings to concrete assets` / `This also powers asset test coverage`）
- **两张表各管一件事**：资产图是跨任务共享的**事实源**（`root_domain / subdomain / ip / service / app / endpoint`），父子关系与**去重键由程序算**，agent 只交原始观测；探索图是每任务的血缘链（`goal / intent / fact / finding / hint`，边为 `spawns / derived_from / yields / proves`）。
- **锚点把两图接起来才算覆盖**：`exploration_anchors(node_id, asset_id)` 记录「哪条 intent 碰过哪个资产」，覆盖度 = 有锚点的资产 ÷ 在范围资产；只看「做了多少步」永远算不出漏了什么。
- **落地**：长任务台账拆「事实表 + 轨迹表」——事实表只收原子观测（对象、属性、证据 id），去重与归类交给脚本；轨迹表记 intent→fact→finding 的派生边；两边用同一对象 id 做锚点，交付前先跑覆盖清单。
- **提升层**：工作流（状态分层）/ 可复用 Skill（台账两表 + 锚点覆盖）。
- **触发词**：事实图、探索图、anchors、asset coverage、只交原始观测、去重键程序算、覆盖分母。

## r1278A-3 · 工作目录三分与「带起止标记的忽略段」：共享工件入库、报告默认本地、截图缓存一律忽略（来源：GitHub `pbakaus/impeccable`·`README.md`，SHA `a7227e8cf1af591264f72b9827f60529bf8a17e2`，2026-12-12 r1278A 经 GitHub contents API 实拉；逐串命中 `Shared artifacts stay tracked: config.json, live/config.json, design.json, surfaces/*.md, critique/ignore.md.` / `Critique reports stay local unless reports.commit is true.` / `The rest is screenshots, caches, and runtime state.` / `# impeccable-ignore-start` / `# impeccable-ignore-end` / `A .gitignore can't untrack a file git already tracks; if you committed one earlier, run git rm --cached <path>.`）
- **三类分家**：①配置与规格类共享工件随仓库走（他人拿到就能复现同一套设置）；②报告默认留本地，要入库必须显式开关；③截图、缓存、运行时状态一律忽略。
- **忽略段用起止标记包住**：`*-ignore-start` / `*-ignore-end` 之间只放本工具的条目，重复注入幂等，也不会把用户自己的规则卷进去。
- **忽略对已跟踪文件无效**：早先提交过的得先 `git rm --cached`，并在同一提交里把忽略段加好，否则别人本地继续是脏的。
- **落地**：新建工作区先列三张清单（入库 / 开关后入库 / 忽略），忽略段带标记；交付前跑一次 `git status --porcelain`，出现截图或报告路径就是分类错了。
- **提升层**：工作流（目录与版本控制治理）/ 可复用 Skill（三张清单）。
- **触发词**：共享工件入库、报告默认本地、ignore 起止标记、git rm --cached、运行时状态忽略。

## r1322A-1 · 一回合“改了什么”要两路取证：git 树差 + 文件工具整文件捕获；列表可截、统计不可截（来源：GitHub `deepseek-ai/deepseek-harness`·`docs/subsystems/deliverables.md`，SHA `078c2f9ba90ac6e87d6ad22f77195f977c3cb671`，2026-12-14 r1322A 经 GitHub 工具实拉全文；逐串命中 `summarized from git working-tree snapshots taken at turn start and turn end plus whole-file captures around each file-tool edit for the paths git does not cover` / `Changed files in \`display\` order, capped at the plugin's \`maxFiles\`` / `Complete changed-file count, including files omitted by the cap` / `a \`../\` path for repository files above it, a \`~\` path under the home directory, otherwise the absolute path. Always slash-separated` / `Present when git reported the file as binary, or when a captured side holds a NUL byte` / `the file is listed without counts or comparison` / `a move contributes a deleted source and an added destination; a stopped commit contributes only actual net file changes`；全库 `maxFiles` 0 · `oversized` 0 · `display 排序` 0 · `整文件捕获` 0 · `净变化` 0）
- **★两路取证，缺一路就会漏文件**：git 覆盖的路径用回合起止两次工作树快照做差（快照以 `snapshot.before/after` 两个树 id 落档）；git 管不到的路径（被忽略目录、仓库外文件）用**每次文件工具编辑前后各存一份整文件**再算行数。→ 判据：**只跑 `git diff` 报“本回合改了 3 个文件”＝被忽略目录里的产物全漏**。
- **★列表可截断，统计不许截断**：`files` 按 `maxFiles` 截到前 N 条，但 `total / added / deleted` 必须覆盖**包含被截掉的全部文件**。→ 判据：**用列表长度当改动数 = 永远报得比实际少**。
- **★排序键与展示标签共用一个字段**：`display` 同时是排序键和给人看的标签——工作目录内相对路径、仓库内上层文件用 `../`、家目录下用 `~`、其余绝对路径，分隔符永远是 `/`。→ 判据：**排序与展示各算一套 = 同一份清单在不同平台排得不一样**。
- **★不可算的就要标出来，不要给 0 冒充行数**：git 判为二进制、或捕获侧含 NUL 字节 → 打 `binary` 标；单侧超 `maxFileBytes` → 打 `oversized` 标且只列不算行。→ 判据：**二进制文件给 added:0 = 让人以为没改动**。
- **★移动与中断提交按净变化算**：路径外的一次移动记成“删源 + 增目标”两条；被中止的提交只算实际净变，不把中间态算进清单。→ 判据：**把 rename 算成一次修改 = 少报一条删除**。
- **分工**：r1318A-3 管派生物保留窗口、r1319A-2 管替换跨度记账；本条管**一回合改动清单的取证口径与展示边界**，重叠约 15%。→ **提升层**：工作流（交付前拿清单自查“到底动了哪些文件”）／工具（两路采集与全量统计）／可复用 Skill（三问：git 覆盖到了吗、统计含截断项吗、不可算的标了吗）。触发词：turn-start snapshot、whole-file capture、maxFiles cap、complete total、display key、binary / oversized marker。

## r1398B-2 · 可复用片段的契约：没有进出点、外部变量要声明、只有发布版被引用、插入即拷贝（来源：docs.dify.ai/en/cloud/use-dify/build/snippet.md，4,234 B，2026-12-17 r1398B 实拉；逐串命中 `it has no Start node (User Input or Triggers) and no end node (Output for Workflows, Answer for Chatflows)` / `Knowledge Retrieval and Human Input aren't supported yet either` / `Any external variables they reference ... become the snippet's Input Variables` / `an LLM node that takes its model from an environment variable keeps that model configuration as a fixed setting` / `A workflow always uses the published version, never a draft` / `The snippet is added to your canvas as a copy` / `Editing the original snippet later won't change workflows that already use it` / `Members with the Normal role don't see the snippet list`）
- **★片段是"没有进出点的中间段"**：无 Start（用户输入/触发器）、无 End（Output/Answer），Knowledge Retrieval 与 Human Input 暂不支持。→ 判据：**能被复用的恰是"纯中间逻辑"**；带入口、带检索、带人工停点的段不要抽成片段，抽了也用不上。
- **★边界靠"输入变量"显式声明，不靠上下文**：被选节点之外引用的所有东西（上游节点输出、环境变量）自动提升为片段的 Input Variables，插入后逐个接到本工作流的对应变量。→ 判据：片段里出现"隐式依赖某个全局配置"，插到别的流就会静默取空——依赖必须显式化成入参。
- **★唯一不跟随的例外是"模型"**：LLM 节点若从环境变量取模型，该配置随片段**冻结为固定值**。→ 判据：想让人换模型就别让它从环境变量取；想钉死模型就反过来利用这条。
- **★只认发布版，草稿永不生效**：编辑自动存草稿，`Publish` 后才可用，插入菜单只列已发布片段；每次发布进版本历史可回滚。→ 判据：改完忘了发布＝以为改了其实没改，排障先看目标用的是哪个发布版本。
- **★插入是拷贝，双向不联动**：改原片段不影响已用它的流，改流也不回写片段。→ 判据：把"统一升级"当卖点就会翻车；要统一就得重新插入或另建版本。
- **★可见性 ≠ 可编辑**：Normal 角色看不到片段列表，删除仅 Owner/Admin，但**任何能编辑目标工作流的人都能插入已发布片段**。→ 判据：片段等于"组织级已审代码"，谁能编辑流谁就能把它搬进自己的流。
- **提升层**：可复用 Skill（复用单元的接缝设计）／工作流（片段库治理：发布、版本、拷贝语义）。

## r1399B-3 · 同一份清单文本，用户级与工作区级解析到两个不同目录（来源：GitHub `openai/plugins`·`plugins/plugin-eval/README.md` 8,271 B，SHA `052a1761`，2026-12-17 r1399B 经 GitHub MCP 实拉；逐串命中 `in ~/.agents/plugins/marketplace.json, ./plugins/plugin-eval resolves to ~/plugins/plugin-eval` / `in <workspace>/.agents/plugins/marketplace.json, ./plugins/plugin-eval resolves to <workspace>/plugins/plugin-eval` / `This makes the plugin available across workspaces` / `Restart Codex so it reloads the local marketplace` / `make sure ./plugins/plugin-eval exists relative to the workspace root, or update the source.path accordingly`）
- **★`source.path` 是相对"清单所在层的父目录"，不是相对仓根**：`~/.agents/plugins/marketplace.json` 里的 `./plugins/x` → `~/plugins/x`；`<workspace>/.agents/plugins/marketplace.json` 里的**同一字符串** → `<workspace>/plugins/x`。→ 判据：**同一段清单文本换位置就变义**；搬清单必须同步改 `source.path`，否则装完指向空目录。
- **★只有两档作用域**：用户级（`~/plugins` + `~/.agents/plugins`，跨工作区可用）与工作区级（`<workspace>/plugins` + `<workspace>/.agents/plugins`，只在该仓）。→ 判据：先定"给谁用"再选目录，不存在第三档折中。
- **★装的是符号链接，不是副本**：把包目录 symlink 进 `~/plugins` 或 `<workspace>/plugins`，改一处全端生效；改完要**重启客户端**才重载清单。→ 判据：复制安装＝以后每次升级都要逐处同步。
- **判重**：`~/plugins` 全库 0 命中；`00_总目录` 里的用户级/工作区级条目讲的是**技能仓库层**（`ph_grbn077wv0zw\skills` 与工作区），与本条讲的**插件清单解析层**不同轴，重叠约 30%。
- **提升层**：工具（安装位置与路径解析）／工作流（分发作用域选择）。

## r1557C-2 · 自动化的会话归属：后续请求排进正在跑的那一次，摘要换版也不许跳到别的会话（来源：docs.openclaw.ai `releases/2026.12.16`（60,156 B，2026-12-23 r1557C 一手实拉）；逐串命中 `Queues eligible follow-ups for the automation run that's already working, even when you can't steer it directly` / `They follow the same conversation through successive summaries without switching to an unrelated session`）
- **★后续请求排队，摘要不算换会话**：同一自动化正在跑时新来的后续项并入当前这次运行的队列（即使无法直接 steer，否则并行两份互相覆盖）；会话被反复摘要后，定时/钩子触发仍绑定**同一条会话**，只跟随摘要版本前移，不落到无关会话。
- **判据**：自动化的一切"上下文延续"都以会话 id 为锚，不以"当前最新会话/最新摘要"为锚。→ **提升层**：工作流（自动化会话归属）。触发词：queues eligible follow-ups、already working、follow the same conversation、successive summaries。
