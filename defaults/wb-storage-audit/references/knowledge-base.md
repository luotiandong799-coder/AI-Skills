# wb-storage-audit — 知识库（下沉内容）

> SKILL.md 只保留执行决策级核心；本文件是清理所有权与存储审计的细则真身。
> 按需加载：先 Grep 定位关键词，再读对应节。

> **[kb-split-v2] 2026-12-26 两层索引改造**：原有 58 节 / 123736 B 正文已**逐字外置**到 `kb/` 下 3 个分片（单片 ≤60000 B，节不被切断），本文件只保留原始说明 + 分片索引。查法：先在本表定位片号 → `Grep` 该片 → 读 1 节。原文字未改、只换路径。

## 分片索引

| 片 | 文件 | 节数 | 字节 | 首节 | 末节 |
|---:|---|---:|---:|---|---|
| 1 | `kb/001.md` | 23 | 58,133 | r1211B-3 · 清理所有权按作用域：带状态目录/profile 只清本状态，共享缓存只 | r1539B-2 · "会话多久换一次"和"会话留多久"是两套独立配置，混着调只会一边生效（ |
| 2 | `kb/002.md` | 32 | 59,747 | r1540A-3 · 备份目的地要"显式初始化 + 五态诊断"：只配路径不 init 等于没 | r1598A-3 · 写超存储上限时回报占用最大的前 10 项（名字+大小），让 agent |
| 3 | `kb/003.md` | 3 | 5,807 | r1598B-5 · 长转写分批小批落盘；单条仍超存储上限就跳过并告警继续，不能因一条超限中 | r1613A-3 · SQLite 大库瘦身三件：contentless 去影子表、外部内容 |

## r1125C · 删了不等于释放：剪枝的四个盲区与"免疫记录"（来源：n8n《Execution data》`docs.n8n.io/hosting/scaling/execution-data/` + 《Executions environment variables》，2026-12-06 r1125C 实拉；逐串命中 `pruning first marks targets for deletion, and then later permanently removes them` / `the disk space of any pruned data isn't automatically freed up but rather reused` / `Annotated executions ... are never pruned`）
1. **★剪枝是"标记→硬删"两段，且只回收逻辑空间，不回收物理文件**：n8n 默认软删（60 分钟一轮）+ 硬删（15 分钟一轮，另有 1 小时缓冲），但这些只对数据库"行"生效。SQLite 下被删数据的磁盘空间**不会自动归还**，只会被后续执行复用；要真正缩小文件，得开 `DB_SQLITE_VACUUM_ON_STARTUP` 或手动 `VACUUM`。判据：**"清理完成"的验收看磁盘占用，不看删除条数**。
2. **★打过标/评分的记录永久免疫剪枝**：`Annotated executions (for example, executions with tags or ratings) are never pruned`——数量上限也删不掉它。判据：**排障时随手打的 tag 等于给这条记录上了"永久保留"**；临时标记要有回收动作，否则库里会积累一批谁也删不掉的旧记录。
3. **★剪枝有两把尺，满足其一就删：age 或 count**：默认 `EXECUTIONS_DATA_MAX_AGE=336`（14 天）、`EXECUTIONS_DATA_PRUNE_MAX_COUNT=10000`。判据：**只想按时间保留时，必须同时把 count 调大或设 0**，否则量一冲高，14 天内的记录也会被"从旧到新"删掉。
4. **★只剪"当前存储模式"里的二进制**：从 S3 切到 filesystem 后，剪枝只扫 filesystem，S3 里的旧对象成为孤儿。判据：**换过存储后端，就要单独做一次旧后端盘点**；把"已开剪枝"当成"全清"是常见误判。
5. **★"留什么"由保存开关决定，且默认值与直觉相反**：`SAVE_ON_SUCCESS` 默认可关、`SAVE_ON_ERROR` 默认全留、`SAVE_ON_PROGRESS` 默认不存、`SAVE_MANUAL_EXECUTIONS` **默认存**。注意这与计费口径相反——手动执行不计配额，却默认落盘。判据：**省空间先关"成功执行"和"节点进度"，别关"错误执行"**；排查用的证据链在错误侧。
6. **★"它突然不跑了"可能是自动停用**：`N8N_WORKFLOW_AUTODEACTIVATION_ENABLED` 开启后，连续 3 次崩溃执行会自动下线工作流。判据：**排障顺序先看工作流是否还 active，再看节点**；否则会在一个已停用的流程里找逻辑错误。

**提升层**：工作流（保留策略与验收口径）/ 工具（VACUUM、存储后端盘点）。
**判非**：仓库已有"可再生逐文件证明"（r1103B）与"删除同事务存档"（r981B），本条只补"平台剪枝的物理/逻辑差、免疫记录、两把尺"三层，重叠 <50%。

## r1174A-2 · 备份的可信度来自「单一根清单 + 逐条载荷验证 + 拒绝覆盖」，不是文件存在（来源：OpenClaw 官方《Backup》`https://docs.openclaw.ai/cli/backup`，2026-12-08 r1174A 一手实拉 420,339B；逐串命中 `exactly one root manifest` / `Existing archive files are never overwritten` / `changes ... during capture fail creation`）
- **要解决什么**：备份脚本跑完、文件也在，就以为能还原；实际可能缺载荷、被路径穿越、或抓到一半变动中的配置。
- **★做法**：归档在 Gateway 服务中创建，覆盖 state/config/auth/credentials/sessions，工作区可选；`--dry-run --json` 先预演、`--verify` 建后即验、`--only-config` / `--no-include-workspace` 收窄范围。
- **★`verify` 四道门**：归档里**恰好一个**根 manifest；拒绝路径穿越式条目与不安全符号链接；manifest 声明的**每一项载荷都存在**；哈希校验通过。
- **防自吞与防覆盖**：输出路径落在源 state/workspace 树内**直接拒绝**；已有归档文件**绝不覆盖**。
- **抓取一致性**：配置保留作者字节、注释、环境占位符，但**不写入已解析密钥**；符号链接配置保留链接并单独抓解析目标与 `$include`；`$include` 图解析不了、抓取期间文件变动、别名无法安全表示——**直接失败**，不产出半份备份。
- **检查点不等于灾备**：`local-companion` 重启检查点可回滚本地文件，但 **PostgreSQL 行不回滚**；restore 时该 profile 必须在解包前校验，并拒绝普通归档。
- **判据**：验收看"能否独立还原出清单里每一项且哈希一致"，不看 tar.gz 大小；"文件在"不等于"数据在"（与 r953A-4 的 WAL-aware 互补）。
- **提升层**：工具（归档格式 / verify）/ 工作流（备份验收门）。
- **判非**：已有 r953A-4 讲 WAL 与离线还原，本条补归档结构、拒绝策略、抓取一致性、检查点≠灾备，重叠 <50%。

## r1211B-3 · 清理所有权按作用域：带状态目录/profile 只清本状态，共享缓存只有无作用域默认清理才可动（来源：OpenClaw 官方《2026.12.7》`https://docs.openclaw.ai/releases/2026.12.7` 420,647B，2026-12-10 r1211B 一手实拉；逐串命中 `Scoped Doctor runs now clean only legacy caches inside the selected state, while unscoped default runs keep cleaning the shared legacy cache` / `inspecting or deleting shared session archive read-cache files used by another installation on the same host` / `OPENCLAW_STATE_DIR` / `OPENCLAW_PROFILE`）
- **★带作用域的清理只能清“本状态内”的东西**：用 `OPENCLAW_STATE_DIR` 或命名 `OPENCLAW_PROFILE` 跑 scoped Doctor 时，旧版本会去检查/删除**同机另一套安装正在用的共享 session 归档 read-cache**；修复后 **scoped 跑只清所选状态内的 legacy cache，只有 unscoped 默认跑才继续清共享 legacy cache**。
- **判据：清理权 = 作用域 × 所有权**：一个缓存目录可能被多套安装/多个 profile 共用。先问三件事——这次清理绑定的是哪个 state/profile、目标是否在它之内、目标是否被别的实例引用；三问答不全就只能报告不能删。
- **不要把“默认清理”当“安全清理”**：unscoped 默认跑清共享缓存，是因为它假定自己管整机；一旦你是“我只修这一套”的 scoped 场景，沿用默认路径就会误删别人的在途数据。**收窄作用域时，清理范围必须同步收窄**，不能只换状态目录、清理逻辑还扫全局。
- **与既有清理纪律的增量**：r1103B 管“这个文件是否可再生”，r981B 管“删了怎么留档”，本条管“**这块地是不是归我清**”——三者是资格、事务、所有权三个独立门；缺所有权门，前两道全过也会删到别人的数据。
- → **提升层**：工具（state/profile 作用域）/ 工作流（清理前所有权三问）/ 可复用 Skill（多实例同机清理）。
- **判非**：既有条目均未按“作用域×所有权”判清理资格，本条补第三道门，重叠 <40%。触发词：scoped Doctor、共享 legacy cache、OPENCLAW_STATE_DIR、OPENCLAW_PROFILE、清理所有权、收窄作用域同步收窄清理范围。

## r1401C-3 · 状态修复要可重入：先报因再报路径、有界批+游标完成后推进、中断可对同一状态重跑、移植前 preflight 直接拒（来源：docs.openclaw.ai `gateway/doctor/state-and-sessions.md`，50,328 B，2026-12-17 r1401C 实拉；逐串命中 `Doctor reports the cause before the database location so path redaction preserves the diagnosis` / `preserve the database and its SQLite sidecars, resolve the reported cause, then rerun openclaw doctor --fix against the same state and configuration` / `repair scans compressed events without retaining the whole scan in the JavaScript heap` / `Repairs commit bounded batches and advance the existing resume cursor only after a session finishes` / `An interrupted repair can be rerun against the same state` / `adds no schema change and needs no larger Node heap` / `Port preflight names any pending declared legacy migrations and refuses until they are complete` / `Doctor records an intentional non-outcome for these SQLite-only migrations and leaves the engine anchor alone`；全库 `可重入修复` 0 · `resume cursor` 0 · `先报因再报路径` 0）
- **★诊断信息顺序也是设计**：报错**先说原因再给数据库路径**，这样路径被脱敏（出于隐私）时诊断仍然成立——"路径打码把病因一起打掉"是常见自伤。
- **★修复必须可重入**：扫描不把整段历史读进内存、**分有界批提交**，游标**只在一个会话真正完成之后才推进**；被打断的修复**可以对同一份状态重跑**（不是"再修一遍就得从头来"）。
- **★修复不升级形态**：这类历史修复**不加 schema 变更、不需要更大的运行时堆**——要扩堆才能跑完，说明修复设计错了。
- **★先停服务、保留副文件、再重跑**：停网关、保留数据库与它的 SQLite sidecar 文件、解决报出的原因，然后对**同一状态与配置**重跑 `doctor --fix`；先删 sidecar 或换目录，等于把可修变成不可修。
- **★移植前 preflight 只做一件事：拒绝**：有未完成的声明式历史迁移时，移植预检**直接拒绝**并点名那些迁移；对已迁到新引擎的家族则记一条**有意为之的 non-outcome**，不动引擎锚点。
- 判据：任何"修复脚本"先问四句——**失败时先说的是原因还是路径、批有没有界、游标何时推进、能不能对同一状态重跑**；与 r1352C-3（恢复带守卫+四查验收）分工：那条管修复前后守卫与验收，本条管**修复过程本身的可重入性与诊断顺序**，重叠约 30%。**提升层**：工具（修复执行器）／工作流（故障处置顺序）／可复用 Skill（可重入修复清单）。触发词：cause before path、bounded batches、resume cursor after a session、rerun same state、no schema change、preflight refuses、intentional non-outcome。

## r1524C-1 · 删除记忆/文件的验收线只有一条：清掉的与"看起来清掉了"要分得开——空预览不是干净证明，跨 agent 要分别复核（来源：docs.openclaw.ai `concepts/memory-provenance`，2026-12-22 r1524C 实拉；逐串命中 `Exact corpus quotations can be removed, but untracked paraphrases, exports, external backups, other plugins' stores, and independently copied files are outside this cleanup` / `An empty preview means no more artifacts were found by those selectors and matching rules. It is not a certificate that no related information remains` / `A reported curated file can still lose lines that match a tracked entry or exact quotation` / `Selection and forgotten-session records are per agent` / `Repeat the review for each relevant agent, including agents sharing a workspace; one agent's report does not establish that every index is clean` / `Verify the resolved session IDs before removing`）
- **★清理范围必须写死在验收线上**：可清的是"精确语料引用"；**未追踪的改写/导出/外部备份/其他插件库/被独立复制的文件不在清理范围**。→ 判据：承诺"已彻底删除"之前，先列出这五类残留，能补则补，补不了就如实标注，而不是当成已清。
- **★空结果 ≠ 干净**：预览为空只说明"按当前选择器和匹配规则没再找到"，**不构成"相关信息已不存在"的证明**。→ 判据：把空预览当证书，是最容易在复查时翻车的假设。
- **★精修过的文件也会被牵连**：一份 curated 文件里若含与已追踪条目或精确引用相同的行，删条目会连带削掉这些行。→ 判据：删除前先看命中行在文件里的语义角色，不是只看"命中了"。
- **★按 agent 分别复核，共享工作区也不例外**：选择与"遗忘的会话"记录是 per-agent 的；一个 agent 的报告不能证明所有索引都干净。
- **★删之前先核对会话 ID**：按参与者或来源（hook 标识）定位，**先核实解析出的 session ID 是否真是那些会话**，再删由该会话派生的条目。
- **★提升层**：工作流（删除/遗忘的验收流程）／可复用 Skill（残留五类清单）。触发词：记忆删除、遗忘会话、空预览、curated 文件连带、per-agent 复核、session ID 核对。

## r1566A-2 · "状态目录"是凭据而不是数据：明文令牌、网络盘 SQLite、单属主三条红线（来源：docs.openclaw.ai `install/docker/networking-and-storage` 242,117 B HTML / 5,921 字正文，2026-12-23 r1566A 一手实拉；逐串命中 `OAuth tokens are stored as plaintext in the config directory. Treat it and its backups as credentials` / `OPENCLAW_AUTH_PROFILE_SECRET_DIR` / `Keep it separate from the config directory` / `Network mounts (NFS, SMB, or CIFS) can corrupt SQLite databases, and a named volume can still use a network driver` / `Run only one Gateway per state volume` / `stop the Gateway, back up the state, move the whole state directory and any custom database paths to local storage, then start again` / `If the disk fills up, check media/, logs/, the SQLite databases, and installed plugins in the config directory`）
- **★配置目录要当凭据审计，不是当数据目录审计。**`openclaw.json` 同目录里放着 **明文 OAuth token、`.env`、数据库、登录态与已装插件**——官方原话是"把它和它的备份当凭据对待"；唯一加密的旧 OAuth 恢复钥放在**另一个目录**（`OPENCLAW_AUTH_PROFILE_SECRET_DIR`，`/home/node/.config/openclaw`），且**要刻意与配置目录分开**。→ 判据：报"磁盘占用"时，凡是落在这个目录里的文件，**报告措辞要按敏感处理**（不贴内容、不外传备份、不把备份丢进同步盘）；"备份配置目录"等于"备份凭证"。
- **★SQLite 不许住网络盘，命名卷也不安全。**`NFS / SMB / CIFS` 会**损坏 SQLite 数据库**，而"命名卷"仍可能由网络驱动提供——所以"用了 volume 就没事"是错的。迁移顺序固定：**停服务 → 备份状态 → 整目录＋自定义库路径一起搬到本地盘 → 再启动**。→ 判据：盘满/库坏之前先看这条路径是不是挂在网络存储上；doctor 对网络路径会告警，别当噪音。
- **★一个状态卷只服务一个实例，磁盘满按固定顺序查。**`Run only one Gateway per state volume`——同卷双实例即并发写同一 SQLite；盘满排查顺序是 **`media/` → `logs/` → SQLite 库文件 → 配置目录里的已装插件**。→ 判据：报"空间不够"时先按这四处定位大户，再谈清理；同卷双开属于"结构性冲突"不是"偶发占用"。
- **提升层**：工作流（容量审计的敏感面判定、迁移四步、盘满排查顺序）／可复用 Skill（"状态目录 = 凭据 + 单写者 + 本地盘"三红线）。
- **判重**：全库 `Treat it and its backups as credentials` 0 · `can corrupt SQLite databases` 0 · `one Gateway per state volume` 0；与 §r1553B-3（压缩库前先停服）/§r1556A-2（库坏了怎么判）分工：那两条管**库的操作与健康判定**，本条管**库放在哪、谁能写、目录算什么等级**，重叠约 20%。

## r1579A-3 · 备份可排除"可重建的缓存"，但必须写清回填路径；配置在缓存目录里的工作区不能跟着排掉
- 要点（来源：docs.openclaw.ai `releases/2026.12.18`，46,131 词，2026-12-24 r1579A 一手实拉；逐串命中 `Skips the reinstallable pnpm cache at the top of the state folder` / `Configured workspaces inside it stay included` / `refill .pnpm-store after restoring`）：把包缓存排除在备份外是对的（体积大、可重下），但它成立有两个前提。判据——**① "可重建"必须给出重建命令与前提**（联网执行 `pnpm install` 回填，离线环境就得单独留缓存），没写回填路径的排除等于删数据；**② 排除粒度按"顶层已知缓存目录"**，不能因某目录大就整棵砍——用户配置在里面的工作区必须保留；**③ 排除项要能被识别为"预期缺失"**，否则下次巡检会把它报成损坏。反例：为省空间把整个 state 减去缓存目录，恢复后工作区也没了。**提升层：工作流（备份范围判定）／工具（可重建性证明）**。触发词：可重建缓存、pnpm store、排除备份、回填命令、配置工作区。

## r1585A-5 · 恢复记录只列临时文件是“记录残缺”，不是“实体不存在”（来源：docs.openclaw.ai/releases/2026.12.11（56,392 B / 4,700 词，2026-12-24 r1585A 实拉），Web UI 段；逐串命中 `Restores missing agents in Agents settings when an old recovery record lists only temporary database files`）
- **实证**：旧恢复记录里只登记了临时数据库文件，系统据此判定 agent 不存在，把它从设置里抹掉；实际主体数据还在，只是没写进这份记录。
- **★判据：残缺记录只能推出“这份记录不完整”，推不出“对象不存在”**——删除/隐藏实体的依据必须是正面证据（主库与目录确无），不能是“清单里没看到”。
- **★恢复清单要标完整度**：每条记录标来源与覆盖范围（完整／仅临时件），不完整的降级为“待补证”，不得作为删除依据。
- **★与 r1584A-4 分工**：那条管“备份校验时可重建产物可跳过”，本条管“记录残缺不得反证不存在”；前者是可再生性，后者是证据充分性。
- **★验收**：拿一份只列临时文件的旧记录跑一遍，实体必须仍可见，且报告写明“记录不完整、已按待补证处理”。
- **提升层**：工具（恢复清单与完整度标记）／工作流（删除前的正面证据）。触发词：恢复记录残缺、临时数据库文件、实体被抹掉、待补证、正面证据、不得反证。
- **r1586C-1** 结果落盘失败 ≠ 执行失败：空间恢复后补写结果，不重跑已完成的工作（来源：openclaw releases 2026.12.11 §Automations and Scheduling（PR #217505 / #218264）；逐串命中 `Fixes recurring automations staying stuck as running after a full disk prevented saving the result` / `resume the schedule without repeating the completed job` / `without running the command again`）→ 全文见 references/knowledge-base.md §r1586C-1；本行仅留路由。
- **r1587A-5** 受保护文件被误归因为“所有权变更”——恢复冲突要按真实原因分类（来源：openclaw releases 2026.12.14 §Other Bug Fixes（PR #224285）；逐串命中 `workspace restore blaming an ownership change when a missing checkout leaves local files protected` / `Restore still won't overwrite those files`）→ 全文见 references/knowledge-base.md §r1587A-5；本行仅留路由。
- **r1598A-3** 写超存储上限时回报占用最大的前 10 项（名字+大小），让 agent 自己删再重试（来源：openclaw releases 2026.12.18 §Other Bug Fixes（PR #214619）；逐串命中 `names and sizes of up to ten of the largest saved entries / exceeds the session storage limit / 1 MiB per session and 256 KiB per value`）→ 全文见 `references/knowledge-base.md` §r1598A-3；本行仅留路由。
- **r1598B-5** 长转写分批小批落盘；单条仍超存储上限就跳过并告警继续，不能因一条超限中断整次保存（来源：openclaw releases 2026.12.17 §Models and Providers（PR #228385）；逐串命中 `Saves long Codex transcripts in smaller batches / skips it in chat history, logs a warning and continues`）→ 全文见 `references/knowledge-base.md` §r1598B-5；本行仅留路由。
- **r1598C-4** 迁移后目标库又被替换过，清理预览要标记原库保留待人工核验，不能照常当旧副本删（来源：openclaw releases 2026.12.16 §Updates and Maintenance（PR #225540）；逐串命中 `flag originals to keep for manual verification if the destination database has been replaced since migration`）→ 全文见 `references/knowledge-base.md` §r1598C-4；本行仅留路由。
