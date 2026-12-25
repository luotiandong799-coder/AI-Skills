---
name: wb-storage-audit
description: 只读扫描磁盘空间并按绿（可清）/黄（人工判）/红（勿手删）三灯分级，确认后才清理并标注估算值。适用：磁盘/C 盘满了、空间不够、查占用大户或清理空间。不适用：按文件内容查重复（转 local-file-dedup）或按语义归档目录（转 file-semantic-filing）。
agent_created: true
version: 1.17.44
module: SI
modules: SI,EI
---
# wb-storage-audit（存储只读审计与三灯分级）
来源：GitHub `KKKKhazix/khazix-skills`·`storage-analyzer/SKILL.md`（7,941B，2026-11-08 一手实拉）+ 本机清理纪律。只取方法层，不复制其脚本。
## 一、铁律
- **扫描全程只读**：只跑 `df`、`du`、`stat`、`ls`、`os.scandir` 这类统计/列目录/读元信息命令；扫描阶段不删除、不移动、不清空回收站、不改权限。
- **清理必须逐对象授权**：用户说"看看什么占地方"只等于分析；要删必须点名具体路径并确认。已批准的对象可在同一边界内代为操作，不重复索取批准。
- **估算必须标注**："可释放约 X GB"一律是估算，受硬链接、压缩、回收站保留影响。
- **路径与命令保留原文**，不翻译、不改写。
## 二、三灯分级＝清理决策清单，不是全盘点
只把"存在要不要动它这个决策"的项放进三灯；日常在用的正常应用、操作系统本身、海量零碎小文件不进三灯，归"系统及其他"。

| 灯 | 判据 | 处置 |
|---|---|---|
| 🟢 可自动清理 | 纯缓存、临时文件、安装包残留、明确可再生且不丢用户数据（浏览器缓存、pip/uv/npm/cargo 缓存、Xcode DerivedData） | 给预估释放量 + 需先关闭的进程 + 可一键复制的安全命令 |
| 🟡 需人工判断 | 含用户数据或有判断成本（离线视频、文档、node_modules、聊天记录、设计稿） | 给内容画像 + 至少 3 条处置路径（应用内清理 / 系统工具 / 文件管理器手动审查）+ 风险提示；**只允许移到废纸篓（可逆），绝不直接删** |
| 🔴 有决策但不建议手删 | 重复安装的应用、想卸载的大应用、运行中应用的核心数据 | 给"为什么不建议手删"+ 具体卸载步骤（自带卸载器/启动台长按/右键移废纸篓/清残留）；**不给删除按钮** |

## 三、删除的安全边界（白名单）
- `rm`（不可逆）**只允许绿灯项的具体路径**；🟡 永远只可 `trash`（移废纸篓）。
- 拒绝主目录、盘符根、数据根目录、符号链接本身、项目/worktree 目录；应用安装目录只允许"打开"不允许删。
- 每次删除前先确认对象仍存在、仍在授权范围内；删后回读确认（删除报错后命令仍可能继续执行）。

## 四、绝不能当缓存的东西
- 项目目录、git worktree（含 `.git` 指针文件）、项目依赖、整个开发工具安装目录。
- Windows 二次统计大小要排除 junction / symlink，不能只看目录名或体积判断可删。
- 包管理器缓存走自身命令：`pnpm store prune`、`go clean -modcache`、`npm cache clean --force`（明确缓存子目录时才用 `rm`）。

## 五、符号链接与口径

- 清理目标被别的路径以符号链接引用时（如 `~/.cache` → `~/.dev-cache/cache`），**只清空内容、保留目录**（`find <dir> -mindepth 1 -delete`），不给整目录删除或移废纸篓，避免链接悬空。
- 顶层分组存在父子包含关系，**不能直接相加**；读不到的目录标 `denied` 并在报告里列出，说明遗漏体量。
- 挂载点/虚拟文件系统（如模拟器设备镜像）可能显示几十 GB 但不占本盘，不能当清理项。

## 六、报告阅读流（固定顺序）

现状 → 诊断 → 处方 → 操作 → 预防：

1. 磁盘总览（容量 + 已用/可用 + 三灯分段）；
2. 占用排行 Top 5（类型判定：系统资产/应用本体/应用数据/缓存/开发缓存/用户文件/媒体/下载/虚拟机镜像/回收站）；
3. 执行建议（一句话洞察：最大占用是什么、能释放多少）+ 优先级清单；
4. 三灯可折叠卡片（每项带命令，可一键复制）；
5. 长期建议（定期清理项、可视化工具、大文件归档）。

对话里只给结论先行摘要：总可释放估算、最该先清的 2–3 项、风险最高的一项；细节留给报告。

## 七、判据

**每条清理建议都必须同时具备：具体路径 + 可逆路径（废纸篓优先）+ 明确授权。** 三者缺一，就只能作为候选列出，不能执行。

## r981B · 会话库维护的物理预算与删除时序七条（来源：docs.openclaw.ai `reference/session-management-compaction/maintenance` 286,883B / sha256 1c54cdf0eea1，2026-11-20 r981B 本轮实拉；逐串命中 `enforcement uses physical bytes` / `It never estimates row JSON sizes` / `This is a cleanup budget, not a guaranteed physical ceiling` / `in the same transaction that removes` / `remains in SQLite for retry` / `at most 128 outstanding claims` / `A second recovery within five minutes is report-only`）

- **预算按物理字节算，绝不按行 JSON 估**：计量口径是**每 agent 的 SQLite 主文件 + WAL + 会话目录内被计入的文件**，**从不估算行 JSON 大小、也不从总量里减逻辑行大小**；并且明确**这是清理预算、不是物理上限**——受保护历史与暂不可回收的页会让实际占用高于目标值。→ 判据：**"我删了 1000 行应该腾出 X MB"是假账**——物理页、WAL 与索引投影都占空间。
- **先 dry-run 看政策，再动手**：维护入口能**只报告年龄/数量/磁盘预算三类政策命中而不执行**；零值解析为默认值，负数非法。
- **reset 是"开新窗口"不是"删旧行"**：重置边界**开一个新的历史窗口而不删旧 transcript 行**；session rollover 推进 live 映射后，**旧的 SQLite session / transcript / trajectory / search 行仍在**，普通列表只显示 live 映射；保留的重置历史**受磁盘预算约束，而不是受归档老化策略约束**（后者只管归档产物）。
- **删除必须"同事务存档 + 派生文件读回"才算成功**：显式删除在**移除会话行的同一个事务里**写入并校验压缩 transcript 存档，然后**发布、sync、读回**派生文件才报成功（有 zstd 时）；**导出失败则存档留在 SQLite 待重试**，**创建无关新会话不会替它重试、也不因此失败**——修好文件错误后**重跑删除**才把保留的存档发出去。
- **归档/对账有租约与退出语义**：归档准入**最多 128 个未结 claim**；对账任务**三分钟请求退休**，**FIFO 槽位、数据库租约与临时文件归 worker 所有直到进程真正退出**；**五秒后仍未退休、且跑在受验证的原生服务里**才可请求"新进程重启"；**五分钟内第二次恢复只做报告**；非托管/不支持的部署**永远只报告**；报过载时**先让在途任务跑完再重试**。
- **保护清单是分类的，不是"都别删"**：pinned 会话、活跃或已准入的工作、model-locked 会话、以及**durable 外部会话指针（群会话、线程域会话）受保护**；**合成运行时条目（cron / hooks / heartbeat / ACP / sub-agents）可被淘汰**——唯一例外是**子代理 run 仍在跑或完成结果仍欠发起方**，**在发起方结算前一直受保护**（即使子代理自身清理已完成）。
- **回收顺序有层级，删前要复核身份**：先回收可 checkpoint 的库空间 → 再按最旧优先删保留的重置/删除归档 → 仍超预算才按最旧优先**永久删除"归档原因是 cleanup"的会话**；manual / legacy / age-retention / stale-dashboard / recovery 归档**保护每一个历史世代**；**删除时重新校验 entry 身份与准入引用、每删一个重新测物理占用、到线即停**；WAL 先尝试截断，被读阻塞则等 PASSIVE checkpoint 把已观察帧刷进主库后才继续，**部分 checkpoint 则推迟清理**。
→ **提升层**：工具（会话库运维）/ 工作流（清理预算与恢复）。触发词：物理字节预算、WAL 计入、dry-run 政策、reset 不删行、同事务存档、读回校验、128 claim、三分钟退休、五分钟只报告、子代理欠完成保护、cleanup 归档才可永久删。

## r1103B · "可再生"要逐文件证明而不是按类别假设；删除前先写意图日志、事后给回执（来源：raw.githubusercontent.com/misakichan/disk-guardian-skill/main/README.md 13,306B `4f81563b1994`，2026-12-05 r1103B 一手 raw 实拉；逐串命中 `Only three cache types are eligible for automatic proof-based cleanup` / `verifies the .py source still exists, and compiles the source in an isolated subprocess (compile() only, never executing module code) to confirm the bytecode hash matches byte-for-byte` / `checks that the embedded v3 source map sourcesContent matches the on-disk source file byte-for-byte` / `Only deletes content-v2 blobs when you pass an independent .tgz recovery archive` / `Unbacked blobs are reported and left untouched` / `The other 18 recognized categories ... are report-only and include the official maintenance command` / `Batch intents are synced to journal.jsonl before source mutations` / `run receipt to inspect state and recover to restore any staged files rather than re-running blindly by path` / `Protected path components (.git, .ssh, .sessions, .Trash, $RECYCLE.BIN, CloudStorage, Mobile Documents) are always excluded` / `Symlinks, reparse points, cloud placeholders, cross-device mounts, and hard links (nlink != 1) are skipped`）

- **★"可再生"是逐文件的证明题，不是类别标签**：官方只允许三类缓存进自动清理，且每类都有逐文件证据——`__pycache__` 要求 `.py` 源仍在、并用隔离子进程只 `compile()`（不执行模块代码）重编，字节码哈希逐字节一致；babel 缓存要求 source map 的 `sourcesContent` 与磁盘源文件逐字节一致；npm 缓存只有在你提供同范围、哈希匹配的独立 `.tgz` 恢复包时才删 blob，无备份的 blob 只报告不动；其余 18 类一律 report-only，并附官方维护命令。→ 判据：**"这是缓存所以能删"是按名字下结论，而缓存与用户数据经常同名同路径**——证明链要落到"删了能从现存源重建出同一份字节"，证不出来就只能报告；与既有三灯模型的增量：🟢 灯的判据从"明确可再生"收紧为"**逐文件可复算**"，🟡/🔴 不变。→ **提升层**：工具（清理资格判定）/ 工作流（清垃圾三步）。触发词：逐文件证明、byte-for-byte、隔离子进程 compile、sourcesContent 比对、恢复包哈希、report-only、官方维护命令。
- **★破坏性批处理先写意图日志再动手，异常后用回执恢复而不是按路径重删**：批次意图在改动源文件之前同步进 `journal.jsonl`；掉电或进程被杀后先 `receipt` 看状态、再 `recover` 把暂存文件放回，禁止凭路径重跑删除。删除走同卷 `0700` 暂存目录 + 原子 rename，被占用则由内核拒绝并放回。→ 判据：**"删到一半"是清理工具最危险的状态**——重跑会二次删掉已恢复的文件，不重跑又不知道删到哪；所以状态必须先落盘，动作必须可逆到最后一步。同时把 `.git`/`.ssh`/`.sessions`/`.Trash` 等受保护路径恒排除，符号链接、云占位、跨设备挂载、硬链接（`nlink != 1`）一律跳过：这些不是"少删一点"，而是删了会穿透到别处。→ **提升层**：工具（事务化删除）/ 工作流（异常恢复顺序）。触发词：journal.jsonl、write-ahead、receipt、recover、不按路径重删、暂存目录、受保护路径、nlink、云占位。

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

## r1291C-3 · 备份的三条真话：显示层转义不碰数据、恢复最后才"启用"、回滚用升级前那次备份（来源：OpenClaw `cli/backup` 正文 103,206 字符，2026-12-13 r1291C 实拉；逐串命中 `preserve leading and trailing whitespace` / `strip terminal escape sequences` / `publishes verified matching anchors with the recovered family selections last` / `keep a verified PostgreSQL backup made with the release you might roll back to`；全库 前三条均 0）

- **★消毒只做"给人看"的那一层**：报告里把内嵌换行/制表/回车显示成 `\n` `\t` `\r`、剥掉终端转义序列，但 `Quoted archive paths and restore targets preserve leading and trailing whitespace in file and directory names`，JSON 与恢复数据保留原值。→ 判据：**把清洗逻辑写进数据通路，就会改坏合法文件名**（首尾空格、带换行的路径）；转义只在渲染时做。
- **★恢复的顺序是"先校验、再落到新命名空间、最后才发布启用"**：离线托管下校验归档里的配置，恢复进全新命名空间，`publishes verified matching anchors with the recovered family selections last`。→ 判据：**未校验的数据任何时刻都不该进入运行时**；"先启用再修"是事故最常见的开头。
- **★回滚只能用"升级前那次备份"**：新版能读旧格式（format-1 快照仍可读、缺行摘要标识也能校验恢复），但旧版会拒新格式——`Older releases such as 2026.11.3 reject typed-v1 exports before writing PostgreSQL data`。→ 判据：**升级前先用老版本做一次已验证备份**；指望降级后拿新格式恢复，等于喂给过去版本它读不懂的东西。
- **★说不清的一律"当文件留着，不进恢复流程"**：未列入 manifest 的导出保留为普通文件、`never imported or consumed`；manifest 不含 DSN。→ 判据：**恢复器只吃"账上有名"的东西**；对来源不明的产物"先导进去试试"是拿生产做实验。
- **与既有条（每库 REPEATABLE READ 一致、跨库不同刻）分工**：那两条管一致性口径；本条管**显示/数据分层、恢复发布顺序、回滚版本匹配**，重叠约 25%、独有增量 >70%。
- **提升层**：工作流（备份/恢复/回滚三步纪律）／工具（离线校验、命名空间隔离）／可复用 Skill（备份检查单：显示层转义 → 恢复末位启用 → 升级前同版本备份 → 账外产物不导入）。触发词：terminal escape sequences、leading and trailing whitespace、offline custody、verified matching anchors last、reject typed-v1 exports、keep a verified backup before upgrade、never imported。

## r1292B-3 · 工作区越限恢复的三条判据：搬走不删、旧报错不是授权、“像构建产物”不是可删证明（来源：OpenClaw `cli/sandbox` 正文 13,064 字符，2026-12-13 r1292B 实拉；逐串命中 `a stale error is not relocation authority` / `Project names and Git ignore rules are not proof that files are disposable` / `the remote workspace becomes the source of truth` / `do not guess a key`；全库 上述四条均 0）

- **★恢复动作是"搬出去"，不是"删掉"**：单个文件超 64 MiB、或变更与符号链接目标合计超 768 MiB 时，同步会挂起并保留待处理的 checkpoint；`sandbox recover --session … --path …` 只把选定文件**移出同步**，其他改动与 checkpoint 原样保留，之后重试会话把剩下的变更结清；产物落在 `<state-dir>/workspace-recovery/…`，**后续存储与清理归操作者**。→ 判据：**越限时的第一动作是"隔离"，不是"清理"**；先保住字节，再决定要不要它。
- **★旧报错不构成搬移授权**：`a stale error is not relocation authority`——恢复前要**重新核对现场总量**；只有"新近保留的普通文件"且要么单文件超限、要么非空并计入当前超量总量才合格；已准入的源文件、被排除的缓存、Git 元数据、符号链接与硬链接一律拒绝。→ 判据：**授权要绑定"现在的事实"**，拿十分钟前的报错去动文件，等于用过期证据改现状。
- **★"看起来像构建产物"不是可删证明**：`Project names and Git ignore rules are not proof that files are disposable`——.NET 项目的 `bin/` `obj/` 里可能放着作者文件或被准入的输入，MSBuild 还能改输出位置，所以不自动排除；要丢就直接指向 checkout 根的 `.openclaw/tmp/`，或显式选文件恢复。→ 判据：**目录名和 ignore 规则都不算证据**，判断"可删"要看它是不是由本次构建产生。
- **★重建远程后端=删远端数据，所以要先看 scope**：ssh / 远程后端在初始 seed 之后，`the remote workspace becomes the source of truth`，`recreate` 会删掉该 scope 的远端工作区、下次运行再从本地重新 seed。→ 判据：**"重建"在本地是缓存、在远端是数据**；同一条命令换个后端，语义就从"刷新"变成"删库"。
- **★重建要独占所有权，`--force` 也不绕过**：网关在跑时命令在检查/删除运行时之前就拒绝，要先按服务所有者停掉；`--force` 只跳过确认提示，`does not bypass this ownership check`。→ 判据：**"确认"与"所有权"是两把锁**，跳过确认不等于可以越过独占。
- **★不知道确切 scope 就别猜**：`do not guess a key, broaden to --all, or rewrite its recorded target to bypass validation`；范围化重建先选注册表条目再查后端，另一条 Podman 连接上的无关运行时不会阻塞 `--session/--agent`。→ 判据：**范围要精确到可验证的键**；猜键或放大到 all，会把"修一个"变成"改一片"。
- **与 `wb-storage-audit` 的 r1291C-3「备份三真话」分工**：那条管备份/恢复/回滚；本条管**同步越限时的隔离式恢复、授权时效、可删性证明、重建的远端语义与所有权**，重叠约 20%、独有增量 >70%。
- **提升层**：工作流（越限处置流程）／工具（sandbox recover / recreate 的语义）／可复用 Skill（存储处置检查单：先隔离 → 现场复核 → 判可删性 → 看后端语义 → 精确 scope → 独占所有权）。触发词：sandbox recover、64 MiB、768 MiB、stale error、not proof disposable、remote source of truth、do not guess a key、--force。

## r1349C-2 · 压缩是"先落盘、再动历史、留谱系"：记忆先 flush、工具对不拆、生成子会话 lineage（来源：同上 `agent-loop.md` 实拉；逐串命中 `Memory is flushed to disk first (preventing data loss)` / `Tool call/result message pairs are kept together (never split)` / `A new session lineage ID is generated (compression creates a "child" session)` / `the last N messages are preserved intact`）

- **★顺序固定：先 flush 记忆 → 再摘要中部 → 最后才切谱系**。先把持久记忆写盘，是因为压缩会覆盖"还没落盘的记忆增量"，顺序反了就是数据丢失。
- **★工具调用与其结果成对保留，永不拆开**：拆开会出现"有 tool_call 无 tool 结果"或反向孤儿，provider 直接判非法；这是压缩切点优先级高于"按 token 数均分"的硬约束。
- **★压缩产生新的会话 lineage ID（父会话 + 子会话）**：压缩不是"原地改写同一条历史"，而是在谱系上开一代；后续诊断/续跑/审计要能顺着 lineage 找到压缩前后两段，而不是在同一会话里猜哪段被换过。
- **与既有条分工**：`wb-context-compressor` KB 已有 `threshold 0.50 / protect_last_n 20` 的一组参数（本条不重复），本条只补**执行顺序、工具对不拆的优先级、谱系代际**，与 r1348C-1 的"压缩两代 active=0/1"重叠约 35%（那条讲存储层归档行，本条讲会话谱系）。
- **判据**：压缩后"记忆里少了一段本该记住的事"⇒ 查 flush 是否在压缩之后；"续跑接上了错的历史"⇒ 查有没有 lineage 代际可追。**提升层**：工作流（压缩执行序）／可复用 Skill（谱系与切点）。触发词：先 flush 再压、工具对不拆、lineage、child session、压缩代际。

## r1350A-4 · 后台进程的输出按"每进程一份原子回执"存放：归属父进程不可改写、读取要活动会话授权、保留按年龄与数量双限（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/tools-runtime.md`，SHA `a0972d30064ecd98f1ed6cafe1e3f452ff56a57c`，2026-12-15 r1350A 经 GitHub MCP 实拉全文；逐串命中 `one atomic, redacted receipt per process under the agent's logs/process-results/` / `Producers cannot overwrite another parent's results by rewriting the shared PID checkpoint` / `The registry persists the receipt before releasing its completion event` / `Reads require the commissioning durable session or its compression continuation; knowing a handle alone does not authorize a retained result read` / `Receipt redaction is forced independently of live-output opt-out; retention is bounded by age and count`）

- **★运行态与成品分两条路**：PID 检查点只管"还在跑"（含 PID 安全接管），完成输出另写**每进程一份原子回执**——共享检查点被多方重写就会互相覆盖，成品必须独立落盘且一次写整份。
- **★先落回执、再放完成事件**：注册表在释放完成事件**之前**持久化回执；一次性等待（one-shot linger）等的是这个事件——顺序反了，等到的进程会读不到自己的输出。
- **★读取权限跟着"发起者"而不是"句柄"**：只有发起该进程的持久会话（或其压缩续体）能读留存的回执；光知道一个 handle 不足以授权读取。读接口还要保留生产者上下文，不做 PID 接管、不重发通知。
- **★脱敏与保留是两条独立硬规则**：回执脱敏**强制**，不因"实时输出已关"而免除；保留同时受**年龄与数量**上限约束（双维，任一触顶即回收）。
- **判据**：后台任务"跑完了但读不到输出/读到别人的输出"⇒ 查回执归属与写入时序；"历史回执无限膨胀"⇒ 缺数量维上限。**提升层**：工具（进程输出存储）／工作流（后台任务取证链）。触发词：process-results、atomic receipt、persist before completion event、commissioning session、retention by age and count。

## r1352C-1 · 规范数据与派生索引分级：派生坏了只能"摘"，不能拿全量重建去救（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/state-db-recovery.md`，SHA `959081ca08c9754832e38e899aea508052a96d59`，2026-12-15 r1352C 经 GitHub MCP 实拉全文；逐字命中 `are the canonical transcript` / `are derived search indexes` / `records the durable fts_stale marker` / `removes the FTS sync triggers in the same transaction` / `serves searches from canonical rows through the LIKE fallback` / `never runs FTS5('rebuild')`）

- **★先给每个表定级**：`sessions`/`messages` 是规范数据，FTS 表与同步触发器只是派生索引。故障处置的优先级顺序由这个分级决定，不然后面所有取舍都会做反。
- **★派生索引报错时，一次事务内做四件事**：打持久标记（`fts_stale`）→ 摘掉同步触发器 → 规范写不再经过派生 sink 继续成功 → 搜索降级走 `LIKE` 扫规范行。四条缺一条，要么写被拖死，要么检索悄悄不可用。
- **★出错的在线操作**绝不**跑全量重建**：重建属于"带跨进程准入锁与外部持有者守卫的打开路径"，是恢复流程的事，不是本次请求的事。在线路径一旦重建，等于把一次写/搜变成无界的全库扫描。
- **★严禁为了消掉派生索引的报错去删规范行**：修复失败时保留活库与报告出的备份，行数不许减少；"错误消失"不等于"数据还在"。
- **判据**：检索坏掉后写入也跟着失败 ⇒ 没摘触发器；报错后 CPU/IO 长时间飙 ⇒ 在线路径跑了重建；修复后行数变少 ⇒ 用删数据换干净。**提升层**：工作流（故障处置顺序）／可复用 Skill（规范 vs 派生分级）。触发词：canonical transcript、derived index、fts_stale、LIKE fallback、no online rebuild。

## r1352C-2 · 结构性损坏先"停手"：隔离句柄、不重试、不重开、跳过关闭时 checkpoint（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/state-db-recovery.md`，SHA `959081ca08c9754832e38e899aea508052a96d59`，2026-12-15 r1352C 经 GitHub MCP 实拉全文；逐字命中 `quarantines that handle` / `nothing is retried` / `later writes on the handle fail immediately without touching the file` / `never reopens its connection after` / `close() skips its explicit WAL checkpoint` / `kept writing for ~50 minutes` / `15 pages under the wrong page numbers` / `turned a damaged-but-readable file into one that no longer opened at all`）

- **★两类错误要分开处置**：带派生索引来源的损坏 → 可摘索引继续跑；裸 `SQLITE_CORRUPT`/`SQLITE_NOTADB`（"malformed"/"not a database"）无派生来源 ⇒ 伤在 B-tree/schema/freelist，属于结构性损坏，唯一正确的动作是**立刻停写**。
- **★隔离句柄的四条硬语义**：失败写按类型错误原样抛出且**不重试**；后续写**立刻失败且不碰文件**；句柄 `close()` 后**永不重开**；`close()` **跳过显式 checkpoint**。最后一条是第二道防线——坏页号下的 checkpoint 会把"损坏但可读"变成"彻底打不开"。
- **★现场反例值钱**：一次首报结构错误后仍继续写约 50 分钟、关停时把 15 页写到错误页号（page 1 被写成 FTS trigram 叶节点），文件从此不可打开。结论：**结构性错误后的每多一次写入都在扩大不可恢复面**。
- **★保住取证材料**：Python 3.12+ 隔离同时关掉 SQLite 关闭时的最后一次 checkpoint（`SQLITE_DBCONFIG_NO_CKPT_ON_CLOSE`），让 `-wal` 在 `close()` 后存活；3.11 没有这个开关，必须**把 `state.db`、`-wal`、`-shm` 三件套一起拷**再重启任何东西。
- **★隔离是进程级的**：同一共享句柄对该进程内所有持有者一律毒化，重启（在修复/恢复后的文件上）才解除；**网关还活着时不要跑修复命令**。
- **判据**：坏库"越修越打不开" ⇒ 损坏后仍在写或仍在 checkpoint；取证拿不到 wal ⇒ 单拷了主文件。**提升层**：工作流（损坏应急处置）／工具（SQLite 隔离与 checkpoint 配置）。触发词：StoreQuarantined、SQLITE_NOTADB、stop writing、skip checkpoint、copy the triple。

## r1352C-3 · 恢复与修复要"带守卫地做"，收尾用四查验收（来源：GitHub `NousResearch/hermes-agent`·`apps/docs/content/en/developer-guide/state-db-recovery.md`，SHA `959081ca08c9754832e38e899aea508052a96d59`，2026-12-15 r1352C 经 GitHub MCP 实拉全文；逐字命中 `cross-process admission lock and foreign-holder guard` / `creates a SQLite backup by default` / `Keep them stopped for the complete repair and verification window` / `the marker query should return no row` / `canonical row counts must not decrease`）

- **★先停全部门再修**：凡是能打开该库的进程（网关、agent、脚本）都要停，并**在整个修复+验收窗口内保持停止**；一边跑一边修等于自己制造第二轮损坏。
- **★修复走"快照-提升"受守卫路径**，默认先建 SQLite 备份；不要用 `cp` 分别拷 `state.db`/`-wal`/`-shm`——三个文件是**同一个活的 SQLite 镜像**。
- **★验收四查，缺一不算修好**：① 健康探针（`repair --check-only`）通过；② `fts_stale` 标记查不到行；③ 三个 FTS 同步触发器齐在；④ 规范行数（sessions/messages）**不下降**。
- **★先 `--inspect-only` 判可恢复性，再决定恢复还是回滚快照**：可恢复走 `recover --source … --output …` 另存新库，不可恢复才回退 `state-snapshots/` 里最新快照；两条路都不允许在坏库上原地"修一修试试"。
- **判据**：修完检索仍不可用 ⇒ 触发器没回；行数对不上 ⇒ 恢复时丢了规范数据；修复窗口里还有进程连着 ⇒ 流程没闭环。**提升层**：工作流（恢复流程）／可复用 Skill（修复验收检查单）。触发词：admission lock、snapshot-and-promotion、--inspect-only、four checks、row counts must not decrease。

## r1401C-3 · 状态修复要可重入：先报因再报路径、有界批+游标完成后推进、中断可对同一状态重跑、移植前 preflight 直接拒（来源：docs.openclaw.ai `gateway/doctor/state-and-sessions.md`，50,328 B，2026-12-17 r1401C 实拉；逐串命中 `Doctor reports the cause before the database location so path redaction preserves the diagnosis` / `preserve the database and its SQLite sidecars, resolve the reported cause, then rerun openclaw doctor --fix against the same state and configuration` / `repair scans compressed events without retaining the whole scan in the JavaScript heap` / `Repairs commit bounded batches and advance the existing resume cursor only after a session finishes` / `An interrupted repair can be rerun against the same state` / `adds no schema change and needs no larger Node heap` / `Port preflight names any pending declared legacy migrations and refuses until they are complete` / `Doctor records an intentional non-outcome for these SQLite-only migrations and leaves the engine anchor alone`；全库 `可重入修复` 0 · `resume cursor` 0 · `先报因再报路径` 0）

- **★诊断信息顺序也是设计**：报错**先说原因再给数据库路径**，这样路径被脱敏（出于隐私）时诊断仍然成立——"路径打码把病因一起打掉"是常见自伤。
- **★修复必须可重入**：扫描不把整段历史读进内存、**分有界批提交**，游标**只在一个会话真正完成之后才推进**；被打断的修复**可以对同一份状态重跑**（不是"再修一遍就得从头来"）。
- **★修复不升级形态**：这类历史修复**不加 schema 变更、不需要更大的运行时堆**——要扩堆才能跑完，说明修复设计错了。
- **★先停服务、保留副文件、再重跑**：停网关、保留数据库与它的 SQLite sidecar 文件、解决报出的原因，然后对**同一状态与配置**重跑 `doctor --fix`；先删 sidecar 或换目录，等于把可修变成不可修。
- **★移植前 preflight 只做一件事：拒绝**：有未完成的声明式历史迁移时，移植预检**直接拒绝**并点名那些迁移；对已迁到新引擎的家族则记一条**有意为之的 non-outcome**，不动引擎锚点。
- 判据：任何"修复脚本"先问四句——**失败时先说的是原因还是路径、批有没有界、游标何时推进、能不能对同一状态重跑**；与 r1352C-3（恢复带守卫+四查验收）分工：那条管修复前后守卫与验收，本条管**修复过程本身的可重入性与诊断顺序**，重叠约 30%。**提升层**：工具（修复执行器）／工作流（故障处置顺序）／可复用 Skill（可重入修复清单）。触发词：cause before path、bounded batches、resume cursor after a session、rerun same state、no schema change、preflight refuses、intentional non-outcome。

## r1406B-3 破坏性本地清理要独占所有权，且清理作用域有明确边界

来源：docs.openclaw.ai 的 `cli/sessions.md` cleanup 段。

**独占是硬前提**：本地破坏性清理要求**独占的离线维护所有权**；若 Gateway 或其他在线持有者占着状态，命令**点名那个持有者并拒绝执行**，不排队、不降级。预演（dry-run）在 Gateway 运行时仍可用——**这是"先看后动手"的唯一合法窗口**。

**作用域要敢说"不管什么"**：清理维护会话存储、transcript、轨迹行与遗留轨迹旁车，**不剪 cron 运行历史**（cron 自己按终态保留 7 天、lost 行 24 小时、每作业每历史类别 2000 行上限）。跨系统清理必须显式列出不属于自己的那部分，否则用户会以为一次清理管了全部。

**计数口径与字节口径分离**：符合条件的**空文件也算作"已移除产物"计入摘要，尽管它释放 0 字节**——报告里的"移除数"和"省下多少空间"是两回事，别用一个数当两个结论。

**被引用的不删**：只剪早于保留线且**未被 SQLite 会话行引用**的遗留/归档 transcript 产物、压缩检查点与旁车；仍被引用的产物一律保留。按年龄归档是**就地归档**，保住 ID 与全部 transcript 代次，只改可见性。

## r1508C-2 · 临时目录里的文件默认会消失：要外链就同步成 30 分钟的无鉴权链接，判断"这是不是文件入参"要看 `format`（来源：pipedream.com/docs/connect/components/files，12,032 字符，2026-12-21 r1508C 实拉；逐串命中 `When a trigger or action downloads files to the /tmp directory in Pipedream's execution environment` / `those files normally only exist within Pipedream's execution environment` / `Files created in /tmp during execution are synced with File Stash when you pass stashId in the action execution payload` / `Each file is assigned a presigned URL that remains valid for 30 minutes` / `These URLs allow anyone with the link to download the file directly` / `Props with format set to "file-ref" accept both a URL of a file and a path to a file in /tmp` / `Some file-related props may not have format: "file-ref" set`；全库 `File Stash` 0 · `stashId` 0）

- **★执行环境里的 `/tmp` 是一次性的**：动作跑完，写进 `/tmp` 的文件**只存在于那次执行环境**，不传 `stashId` 就等于没留下。→ 判据：任何"跑完再取文件"的设计都必须显式带 `stashId`，否则成功执行也拿不到产物。
- **★外链是"无鉴权 + 30 分钟"的**：同步后每个文件拿到一条 presigned URL，**30 分钟有效**，且**任何拿到链接的人都能直接下载**。→ 判据：这是**临时交接通道，不是归档**——别把它写进交付文档、别贴进群里长期留着；30 分钟后失效要重新生成，涉及隐私/合同的文件不要走这条路。
- **★判断"这是文件入参"的唯一可靠依据是 `format: "file-ref"`**：带这个 format 的 prop **同时接受文件 URL 和 `/tmp` 路径**；不带的可能只收 URL、也可能只收 `/tmp` 路径（`not necessarily both`）。→ 判据：靠名字/描述猜"这个字段要文件"会踩空；从组件定义（Retrieve/List components）里读 `format` 再决定传什么。
- **落地顺序**：先读组件定义确认 `format` → 有 `file-ref` 就按需给 URL 或 `/tmp` 路径 → 需要把产物交出去时在 payload 里加 `stashId` → 拿到 presigned URL 后**当次用完即弃**，并记下 30 分钟这一硬期限。
- **与 §r1406B-3（破坏性清理要独占所有权）、§r1506A-2（交付前核实产物）分工**：那两条管本地清理与产物核实，本条管**跨执行环境的临时产物如何外化、以及外化后的暴露面**。→ **提升层**：工具（文件入参与产出外化）/ 工作流（临时链接的时效与保密纪律）。触发词：File Stash、stashId、presigned URL、30 minutes、/tmp、file-ref、format。

## r1509B-1 · 工作树容量是"全局一个池"：淘汰先合并后 LRU，运行中的永不淘汰（来源：docs.openclaw.ai `concepts/managed-worktrees.md`，52,759 字符，2026-12-21 r1509B 实拉；逐串命中 `worktreeMaxCount limits live managed worktrees and pending creations across all agents, repositories, and owners sharing the state directory` / `The default is 4096` / `There is no per-agent or per-repository cap` / `Eviction prefers branches merged into the default branch, then squash-landed branches, then idle worktrees from least recently used` / `up to 8 attempts or about 5 seconds` / `Active runs are never evicted` / `Removed worktrees with retained snapshots do not count` / `background cleanup frees 5% of slots (16 to 256)` / `Lowering the setting evicts existing worktrees. Raising it does not bypass disk-space checks`；全库 `worktreeMaxCount` 0 · `squash-landed` 0）

- **★配额是共享池，不是按 agent/仓库分**：`worktreeMaxCount` 默认 **4096**，统计所有 agent、仓库、owner 共用一个状态目录的活工作树与**待创建**；没有 per-agent / per-repo 上限。→ 判据：某个 agent 把池占满，别的 agent 一样创建失败——排查要看全局 live 数，不是看自己项目。
- **★淘汰有确定优先级，不是随机**：先淘汰**已合入默认分支**的，再**squash-landed** 的，最后按 **LRU 空闲**的；到上限时创建/恢复会尝试空闲工作树最多 **8 次 / 约 5 秒**，然后报容量错误。→ 判据：想让自己那份不被淘汰，就得让分支处于"未合并且近期用过"。
- **★运行中的绝不淘汰**：如果创建需要牺牲一个在跑的 run，OpenClaw **直接拒绝**并点名上限与占用者；已移除但保留快照的不计入配额。→ 判据：报"cap"时先看是不是有并发 run 占着，而不是急着调大上限。
- **★上限 ≥32 时后台会主动腾 5%**：达到上限后后台清理释放 **5%（16–256）** 个槽位；**降上限会立即淘汰既有工作树，升上限不会绕过磁盘空间检查**。→ 判据：调大配额不等于能装下，磁盘检查是另一道闸。
- **★创建有共享竞争预算**：容量与"仓库正忙"共用一个 **30 分钟**竞争预算，同一 GitHub 仓库的另一次克隆另等最多 **30 分钟**；请求保持 pending 且可取消，超时后给出检查与清理命令。**创建者进程崩溃**时，下一次分配或 `worktrees gc` 释放槽位，但**保留未完成的检出并报出路径**供人工恢复。**提升层**：工具（容量与淘汰）/ 工作流（报 cap 时的排查顺序：live owners → 合并态 → 磁盘）。触发词：worktreeMaxCount 4096、共享池、merged→squash→LRU、8 次 5 秒、active 不淘汰、5% 释放、降上限即淘汰、崩溃留检出。

## r1509B-2 · 清理要按"证据"删，不按"看着没用"删：scratch 24h、跑完双空、空闲 7 天（来源：同上，52,759 字符，2026-12-21 r1509B 实拉；逐串命中 `After 24 hours unchanged, cleanup deletes .openclaw/tmp/ entries` / `Not configurable` / `removes the worktree without force only when git status --porcelain is empty and git log HEAD --not --remotes --oneline is empty` / `After 7 idle days (allow an extra hour), cleanup snapshots and removes even dirty workboard and session checkouts` / `snapshots stay restorable for 30 days` / `If the snapshot fails, removal stops unless --force allows losing it` / `Removal never runs git worktree prune` / `releases the checkout name first and deletes the files in the background` / `keeps the worktree as branch-moved`；全库 `scratch cleaned after 24 h` 0 · `--if-lossless` 0）

- **★三档清理各有一条硬判据**：**scratch** —— `.openclaw/tmp/` 下内容 **24 小时未变**即删（含 `node-coverage-*`），**不可配置**，只有 live/排队 run 能保护它；**跑完** —— 仅当 `git status --porcelain` 与 `git log HEAD --not --remotes` **双空**才无强制删除，否则记录为什么留；**空闲** —— 满 **7 天（+1 小时）** 连脏的 workboard/session 检出也**先快照再删**，但 live/排队工作仍保护。
- **★快照是删除的前置条件，不是可选项**：普通移除前先存恢复点（脏的存 snapshot commit，干净的把 HEAD 钉在 `clean-v1`），**快照失败就停止移除**，除非 `--force` 明示放弃；要"保留脏/未推送工作"的非强制删除用 `--if-lossless`（不能与 `--force` 同用）。→ 判据：把"删了但能恢复"当默认，`--force` 才是例外。
- **★分支还有别人没有的提交就不删分支**：记录的 branch 若含 HEAD 缺失的提交、在别处被检出、或被改名分支挡住，工作树保留为 `branch-moved`；删除时用 `git branch -d`（不是 `-D`），**且清理永远不跑 `git worktree prune`**。
- **★释放名字在前、删文件在后**：普通移除先放开检出名，文件在后台删——磁盘空间可能**稍后**才回来；宿主 I/O 压力、仍有进程占用、Btrfs 元数据预留都会让删除暂停（Linux 上 Btrfs 子卷可整卷删）。
- **★保留期与重试是分级的**：快照可恢复 **30 天**；保留型工作树的自动重试按原因分档——Git 超时 **2 小时起、翻倍至 24 小时**，缺对象/`EACCES`/`EPERM` **2、4 小时后停止**，嵌套仓库、被拒沙箱检查点、**超 64 MiB 的文件**、不安全路径**不自动重试**（须人工搬走/改名）；一次失败不影响同仓其他检出。**提升层**：工具（保留/删除判据）/ 可复用 Skill（清理前的"证据三问"：有未推送提交吗、快照成功吗、有 live 占用吗）。触发词：scratch 24h、双空判据、7 天 idle、快照失败即停、if-lossless、branch-moved、不跑 worktree prune、30 天保留、64 MiB 上限。

## r1509C-3 · 事件轨迹是"滚动窗口＋分级上限"，且未决结果不许记成成功（来源：docs.openclaw.ai `tools/trajectory.md`，16,425 字符，2026-12-21 r1509C 实拉；逐串命中 `the live capture is a rolling window capped at 10 MiB, dropping the oldest events` / `export accepts up to 50 MiB of runtime data` / `runtime events per export: 200,000` / `total exported events: 250,000` / `persisted runtime records are capped at 256 KiB each` / `A tool that is still running or has an unknown outcome omits success; it is not recorded as a successful completion` / `These are per-source limits, not a bound on total process memory` / `Oversized sources fail with a size error before an export bundle is created` / `Redaction is best-effort` / `Trajectory export is an owner command`；全库 `events.jsonl` 0 · `rolling window capped` 0）

- **★默认在采，而且是覆盖式**：agent run 的轨迹捕获**默认开启**（连纯 CLI 后端会话也记：会话生命周期、提交的 prompt、工具调用与结果、模型完成与用量），但**更早的 CLI 轮次不回填**；实时捕获是**上限 10 MiB 的滚动窗口，满了丢最旧事件**。→ 判据："事后去导出全量历史"是错的，超出窗口的已经不在。
- **★导出的上限是分级的，且先判大小再解析**：运行时数据导出上限 **50 MiB**、会话 transcript 源 **50 MiB**、每次导出运行时事件 **200,000 条**、总事件 **250,000 条**、单条持久化记录 **256 KiB**、字符串上限 **65,536 个 UTF-16 码元**；超限源在解析前就以尺寸错误失败、**不产出半份 bundle**。**这些是单源上限，不是内存上限**——解析/投影/脱敏/序列化还会多份拷贝。
- **★`success` 只在"已结清"时出现**：仍在运行或结果未知的工具**省略 `success`**，不会被记成成功完成。→ 判据：统计成功率必须同时数"缺 success"的条数，否则把未决算成了失败或漏算。
- **★脱敏是尽力而为，不是保证**：导出前替换凭据与已知秘密字段、图片数据、本地状态路径、工作区路径（`$WORKSPACE_DIR`）与家目录；但**redaction 不知道每个业务自己的秘密**——对外分享前必须人工过一遍。导出命令本身是 **owner 命令**（要常规命令授权＋渠道 owner 校验）。
- **★要关要在启动前关**：`OPENCLAW_TRAJECTORY=0` 必须**在启动 OpenClaw 之前**设，运行中改无效；关闭后 `/export-trajectory` 仍能导 transcript 分支，但编译后上下文、provider artifacts、prompt 元数据会缺。慢盘上用 `OPENCLAW_TRAJECTORY_FLUSH_TIMEOUT_MS`（默认 **10,000 ms**）延长冲刷等待——它只影响超时日志，**不改尺寸上限**。bundle 由 `manifest.json` + `events.jsonl` + 分支/元数据/artifacts/prompts/系统提示/工具定义等文件组成，会话没采到的部分会缺文件而非空文件。**提升层**：工具（轨迹采集与导出限额）／工作流（排障取证的取数顺序）。触发词：10 MiB 滚动窗口、50 MiB 导出、200k/250k 事件、256 KiB 记录、success 只给结清、redaction best-effort、导出要 owner、启动前关采集。

## r1510A-3 · 单写者所有权 + "有限准入≠完整性裁决"：启动不跑全库检查，损坏页可能一直没被读到（来源：docs.openclaw.ai `reference/database-schemas/integrity-and-recovery`，29,876 字符，2026-12-21 r1510A 实拉；逐串命中 `The Gateway process owns every OpenClaw database and its state` / `either go through the Gateway or hold exclusive ownership while the Gateway is stopped` / `On Windows, path casing and extended-length prefixes do not create separate owners` / `Bounded admission is not a full integrity verdict. Damaged pages that no request has read can exist while the Gateway runs` / `Recorded corruption never receives bounded admission and refuses later reads and writes until Doctor verifies and clears it` / `never run `PRAGMA integrity_check`, `PRAGMA quick_check`, or a whole-file `PRAGMA foreign_key_check` on a live database`）

- **★所有权是排他的、按进程而不是按路径**：Gateway 拥有所有库；CLI / Doctor / cron / 插件子进程要么走 Gateway，要么在 **Gateway 停止时**独占。Windows 上**大小写与长路径前缀不产生第二个 owner**。所以"修库/恢复库"必须先停 Gateway，否则拿到的是 `undergoing offline maintenance`（别人持有状态）或 `Internal state ownership error`（本次命令丢了维护范围）。
- **★启动只做"有限准入"，不是完整性结论**：常规启动只做 WAL 恢复、schema/所有权检查、有界头部检查；普通打开记录 `deferred`/`pending` 且**没有任何东西会去调度它**。全库 `integrity_check`/`quick_check`/外键检查**只在显式 `openclaw doctor`、备份、复制、恢复时跑**——活库上跑全库检查本身是被禁止的。
- **★"没报错"不等于"没坏"**：损坏页只要没被请求读到，Gateway 就能一直跑。反过来，**已记录损坏永不获得有限准入**，在 Doctor 校验并清除前拒绝读写。判据：感觉数据可疑就走显式校验，别指望启动日志。
- **★大库要绕开冻结快照**：库与 journal 合计超过 **64 MiB** 时 `database ownership status` 会跳过冻结 SQLite 快照；要查所有权就改用**已合并备份**跑 `preflight <path> --json`。冷归档会话要先恢复，否则启动维护无法重建其投影。
- **提升层**：工具（本地库体检）／工作流（"先停写者再修库"的顺序纪律）。触发词：single writer、数据库所有权、bounded admission、integrity_check、quick_check、PRAGMA、quarantine、offline maintenance、冷归档。

## r1510B-2 · schema 只前向迁移 + "读者地板"：低版本读到高版本库只能退出，降级要按地板判断而不是按版本号（来源：docs.openclaw.ai `reference/database-schemas/versioning`，26,783 字符，2026-12-21 r1510B 实拉；逐串命中 `Migrations run forward only` / `Each store also records a reader floor: the oldest schema reader that can safely use its content` / `A missing or null floor means the writer version` / `Never lower a floor or a version marker by hand` / `The Gateway exits with status 78` / `Two databases at the same version can have different shapes`）

- **★两个标记各管一件事**：`PRAGMA user_version` + `schema_meta.schema_version` 记**写者版本**（还记 `role`/`agent_id`/最后写入者 `app_version`）；`min_reader` 记**读者地板**——"能安全使用这份内容的最老 reader"。开库判据是"我这个 build 支持的版本 ≥ 地板"，而不是"版本相等"；地板缺失或为 null 时**默认等于写者版本**（等价于最严格）。
- **★拒绝是可识别的终态**：不兼容时 Gateway **退出码 78**（systemd 用 `RestartPreventExitStatus=78` 停止重启；launcher 托管版按 1/2/5/10 秒后每 30 秒重试；macOS 会把 LaunchAgent 停泊）。此时**老版本不能靠 `doctor --fix` 修库**，要用支持地板的 build 起；Doctor 在停服务前就会拒绝更新 schema，若本 build 能读地板（如 launcher 回滚后）会明说"不必恢复备份"。`openclaw update` 的目标检查比写者版本并列出全部不兼容库但不改；launcher 回滚按地板判断。
- **★同版本 ≠ 同形状**：一个 release 可以在**不升版本**的情况下加"首次使用建表/启动修复"的表、列、索引、触发器。所以"版本号相同"不能当作"结构相同"，要靠运行期校验本 release 自己拥有的定义。
- **★什么时候必须升版本**：只有当老 reader 仍安全时才可不升。**可兼容列**＝可空 + SQLite `STRICT` 类型（ANY/BLOB/INT/INTEGER/REAL/TEXT）+ 无默认值或默认 NULL + 列内 `CHECK` 必须接受 NULL、且不依赖其他列或非确定性函数。**永不可兼容**：主键/唯一键、引用、生成列、非空列、非 NULL 默认值。
- **★地板要按"最老读者也能安全"来定**：每个 agent 发布者走 `agentReaderFloor(previous, targetVersion)`；PostgreSQL 取"已存地板"与"本步地板"的较大者；**没有 `minReader` 的步骤按严格处理**。地板只能升不能降，且"升到某值"要对**该值及以上的所有 reader** 都安全（包括启动中断后重开的情形）。
- **提升层**：工具（本地库/技能库版本治理）／工作流（升级-回滚决策顺序：先看地板再看版本）。触发词：schema version、user_version、reader floor、min_reader、exit 78、前向迁移、降级、同版本不同形状、STRICT、兼容列。

## r1515A-1 · 破坏性替换/重置前先做"路径包含关系"校验：源∩目标、保留集⊂待删集都在动手前拦住（来源：docs.openclaw.ai `releases/2026.12.16`，2026-12-22 r1515A 逐站实拉后深挖子页，逐串命中 `Stops plugin, hook and skill replacements before they can delete or modify the local files you're installing from` / `The error explains which folders overlap` / `Stops a reset before it deletes anything if the credentials folder also contains a workspace or database you're keeping`）

- **★两类真实毁坏**：①**装的时候把源拆了**——替换 skill/plugin/hook 时，安装源目录与目标目录重叠，替换过程会删改"正在读取的源文件"，装到一半源没了；②**重置把保留物一起清了**——reset 只看"要清的目录"，不看"这个目录里是否还放着你保留的 workspace/数据库"，一次重置连带清空。
- **★校验要在动手前、按规范绝对路径算三种关系**：`源 ⊂ 目标` 或 `目标 ⊂ 源`（重叠）／`待删集 ⊂ 保留集`（误删）／待删目录的**祖先链**上存在跨用途内容（牵连）。命中任一即**中止**，不许"先删了再说"。
- **★报错必须点名重叠的两个目录**：只说"路径无效/参数错误"，用户无法自助修复；要给出"哪两个文件夹重叠 + 先把它移到单独位置再试"的可执行下一步。判据：错误信息里能不能直接读到两个路径名。
- **★默认值也要守这条**：新建/上传的落点默认放在共享目录之外，已存在的旧副本不擅自搬动——"默认不进入共享区"比事后审计便宜。
- **提升层**：工具（破坏性操作前置校验与可读报错）／可复用 Skill（delete/move/replace 前的三关系检查）。触发词：源目录重叠、安装来自的目录、reset 前检查、保留集、祖先链、删除前校验、which folders overlap。

## r1524C-1 · 删除记忆/文件的验收线只有一条：清掉的与"看起来清掉了"要分得开——空预览不是干净证明，跨 agent 要分别复核（来源：docs.openclaw.ai `concepts/memory-provenance`，2026-12-22 r1524C 实拉；逐串命中 `Exact corpus quotations can be removed, but untracked paraphrases, exports, external backups, other plugins' stores, and independently copied files are outside this cleanup` / `An empty preview means no more artifacts were found by those selectors and matching rules. It is not a certificate that no related information remains` / `A reported curated file can still lose lines that match a tracked entry or exact quotation` / `Selection and forgotten-session records are per agent` / `Repeat the review for each relevant agent, including agents sharing a workspace; one agent's report does not establish that every index is clean` / `Verify the resolved session IDs before removing`）

- **★清理范围必须写死在验收线上**：可清的是"精确语料引用"；**未追踪的改写/导出/外部备份/其他插件库/被独立复制的文件不在清理范围**。→ 判据：承诺"已彻底删除"之前，先列出这五类残留，能补则补，补不了就如实标注，而不是当成已清。
- **★空结果 ≠ 干净**：预览为空只说明"按当前选择器和匹配规则没再找到"，**不构成"相关信息已不存在"的证明**。→ 判据：把空预览当证书，是最容易在复查时翻车的假设。
- **★精修过的文件也会被牵连**：一份 curated 文件里若含与已追踪条目或精确引用相同的行，删条目会连带削掉这些行。→ 判据：删除前先看命中行在文件里的语义角色，不是只看"命中了"。
- **★按 agent 分别复核，共享工作区也不例外**：选择与"遗忘的会话"记录是 per-agent 的；一个 agent 的报告不能证明所有索引都干净。
- **★删之前先核对会话 ID**：按参与者或来源（hook 标识）定位，**先核实解析出的 session ID 是否真是那些会话**，再删由该会话派生的条目。
- **★提升层**：工作流（删除/遗忘的验收流程）／可复用 Skill（残留五类清单）。触发词：记忆删除、遗忘会话、空预览、curated 文件连带、per-agent 复核、session ID 核对。

## r1525A-1 · "撤下"不是删除：知识记录的生命周期变更要留原文与撤销权，且没有反撤下（来源：docs.openclaw.ai `plugins/knowledge/corrections`，2026-12-22 r1525A 实拉；逐串命中 `Withdrawal is not erasure` / `Originals, evidence, history, Git, exports, and backups keep their content` / `There is no unwithdraw` / `A withdrawn record rejects new withdrawal requests` / `Withdrawing one relationship never withdraws others with the same endpoints` / `Nothing rewrites prose copies, cascades, or deletes` / `These are unresolved impacts, not automatic repairs` / `stale Markdown file cannot bring a record back` / `restoring only Markdown or Git cannot rebuild these guards`）

- **★撤下只加状态位，不动物证**：撤回一条知识时，原文、证据、历史、Git、导出、备份全部保留内容；撤下是"标为不生效"，不是"清空"。→ 判据：任何"删除知识"的动作，先分清要的是**失效**还是**抹除**；前者留全量，后者才走清理流程。
- **★单向且拒绝重复**：没有 unwithdraw——已撤下的记录**拒绝再次撤下**，撤销要走新记录。→ 判据：把"恢复"设计成再点一次，会把状态机做成来回翻的开关，最后没人知道当前真值。
- **★撤一个关系不带动同端点其他关系**：同两端点之间可能并存多条关系，撤下只作用于被点名的那一条。→ 判据：批量撤回要先按"端点对"列出全部关系，逐条点名，不能按端点匹配一把梭。
- **★影响面是"未解决的冲击"而不是自动修复**：依赖通过关系端点列出，报告只负责列，不级联重写、不删除、不改正文副本。→ 判据：撤下之后必须有人看那张影响清单；"系统会自动处理"是这句话里最危险的部分。
- **★护栏存在别处，重建 Markdown/Git 也补不回**：撤下与替代的护栏单独存储，因此"从 Git 恢复一个旧 Markdown 文件"不能让记录复活；反过来，只恢复 Markdown 也重建不出护栏。→ 判据：备份策略里必须把**护栏状态**和**正文**当成两类数据分别备份，只备正文等于只备了一半。
- **判重**：库内 `撤下` · `withdrawal is not erasure` · `反撤下` 均 0；与 §r1524C-1（删除验收五类残留）互补——那条管"物理清理的边界"，本条管"逻辑失效的语义"。**提升层**：工作流（知识失效流程）／可复用 Skill（失效 vs 抹除二选一前置问句）。触发词：撤回、失效、撤下、unwithdraw、影响清单、护栏备份。

## r1530B-2 · 删记忆不是撤销一条事实：两种血缘记录、按会话整条移除、忘掉后永久排除 · 来源：concepts/memory-provenance，r1530 实拉

- **★先分清两种血缘，它们回答的不是同一个问题**：`chunk provenance`（索引块级，索引时由分类代码写入，用于**信任门控与召回框定**）vs `entry origins`（条目级，来自历次导入与晋升，用于**找出某次会话派生出的条目**）。判据：**问"这条记忆可不可信"查块级，问"这条记忆从哪场对话来"查条目级**；拿块级血缘去做删除，会漏掉整条条目。
- **★删除的粒度是会话，不是事实**：`--participant` 选的是"记录里带这个 actor ID 的会话"，**不会去记忆正文里搜名字**；带任一被选来源的条目**整条删除**，即使它还混着别的来源。判据：**"只删某个人的那部分"在合并过的散文里做不到**——系统不会让模型去减，只会整条拿掉；要按人隔离，写入时就该分开写。
- **★默认真删，预览不是计划**：不加 `--dry-run` 立即执行，且**没有二次确认**；预览是按当前状态算的、不会被保存成计划。判据：**"先预览再执行"必须当成两次独立动作**——中间有写入就会不一致，所以敏感清理期间要停掉直接编辑与外部写入方（它们不共享同一把变更锁）。
- **★覆盖面不是普遍的，未覆盖项要单独核**：手写笔记、agent 直接编辑、早于血缘追踪的条目可能没有 origin；报告里的"无法按血缘定位的条目"只等于"该 store 里没 origin 的晋升标记"，**不等于全部未追踪正文**。判据：**把报告的覆盖范围读成"全清了"是典型误判**。
- **★忘掉之后是永久排除，但排除的是那几个会话 ID**：真删会先记录"这些会话已忘"，后续索引（含强制重建）都会检查；**重复执行不会解禁**，且不波及同一人未来的新会话。判据：**"重新索引一次把数据捞回来"不会发生**，但"同一个人的下一次对话"照样会被记住——两者别混。
- **★删除不覆盖原始转写，且证据不能手工清**：原始会话转写与归档、扫描范围外的副本都不在清理内；而语料与来源证据要留到依赖产物清完，出错时**不要手工删证据**去消错。判据：**要真删原始转写得单独做**，把记忆清理当"数据全删"会留下大量原文。
- **提升层**：工作流（记忆清理与验收）/ 工具（按会话 purge）/ 可复用 Skill（删除边界清单）。触发词：chunk provenance vs entry origins、delete by session not by fact、mixed lineage removed whole、dry-run is not a saved plan、forgotten sessions stay forgotten、deletion does not cover transcripts。

## r1531B-3 · 容量淘汰的正确顺序是"先可恢复，再删"：活跃对象永不淘汰、快照失败就不删、改上限有方向性 · 来源：concepts/managed-worktrees，r1531 实拉

- **★淘汰是四级阶梯，不是"随便删一个"**：到达上限时依次淘汰——已合入默认分支的 → squash 落地的 → 最久未用的 → 都不行就**拒绝创建**，并在错误里给出当前上限与还占着名额的活跃持有者。判据：**"拒绝"是一个合法终态**，比偷偷删掉一个正在用的目录安全得多。
- **★删前先做恢复快照，快照失败就不删**：手工创建的 worktree、已移动分支都可能被淘汰，但每条都先落一份恢复快照；快照失败就保留原对象。判据：**"可恢复"必须在删除之前被证明，不能事后补**。
- **★被保留的快照不再占名额**：删除后仍留有快照的对象不计入上限。判据：**否则删了等于没腾**——预算统计口径必须与"实际占用"一致。
- **★改上限有方向性**：**降低**上限会立刻淘汰现存对象；**提高**上限不能绕过磁盘空间检查。判据：**配置变更也是破坏性操作**，调低前必须预告会清掉哪些。
- **★磁盘检查是"四卷 + 双份估计"，移除也要留空间**：创建前分别检查目的卷、Git 元数据卷、源卷、状态卷——各留 4 GiB，再加两倍"预计检出 + 供给文件"大小；带 setup 脚本要再加 max(4 GiB, 估计值)；**移除操作本身**需要 128 MiB + 预计快照大小，塞不下就保留而不是硬删。判据：**删除是有成本的**，空间不足时"删掉腾地方"会先把磁盘写满。
- **★等待有上限、可取消、崩溃可回收**：创建最多等 30 分钟拿容量、另最多 30 分钟等同仓的另一份克隆，期间可取消；超时报出检查与清理命令；创建者崩溃由 `gc` 释放槽位并报出未完成检出的路径。判据：**长等待必须可中断，僵死槽位必须有回收路径**。
- **判重**：`defaults/wb-storage-audit` §73-76 管会话库回收层级（128 个未结 claim、三分钟退休、删前复核身份）；本条管**文件系统侧的容量淘汰序、快照前置、磁盘预算公式**，重叠约 25%。
- **提升层**：工作流（磁盘预算与淘汰）／工具（gc 与快照）／可复用 Skill（清理前预算表）。触发词：eviction ladder、merged then squash-landed then LRU、refuse creation with cap、recovery snapshot first、snapshot-failed keep、lowering the cap evicts、4 GiB per volume、128 MiB to remove。

## r1538B-3 · "加一个存储位置"不等于"有了备份"：它只是登记一个目的地，不排期、不迁移；目标目录必须先自己建好（来源：docs.openclaw.ai `concepts/storage-locations.md`（7,727 B，2026-12-22 r1538B 实拉）；逐串命中 `A storage location is a named destination for OpenClaw files such as backups, with its own encryption setting. Adding one does not schedule a backup or move existing data` / `OpenClaw never creates the configured root directory` / `Mount the intended disk and create the destination directory on it before initializing storage` / `Use an absolute path as seen by the process running the CLI or Gateway` / `Set OPENCLAW_STORAGE_PASSPHRASE in that process's environment and keep a recoverable copy of its value in your secret manager`）

- **三件事要分开判**：登记目的地 / 排备份计划 / 迁移存量数据。第一件做了，后两件仍然是"没做"；看到"已配置存储位置"就以为有备份是典型误判。
- **目录与挂载要先就绪，程序不会替你建**：先把盘挂上、把目标目录建好，再初始化；路径要写"运行进程看到的绝对路径"（容器/远程运行时里宿主机路径不成立）。
- **口令从环境注入，且必须另存可恢复副本**：加密口令走环境变量/密钥管理，副本丢了＝备份打不开——备份单点不在盘上，在口令上。
- **验证口径**：配完不是看配置项存在，而是跑一次真实写入 + 一次恢复演练；没有恢复演练的备份只能算"有副本"。

## r1539B-2 · "会话多久换一次"和"会话留多久"是两套独立配置，混着调只会一边生效（来源：docs.openclaw.ai `concepts/session.md`（13,871 B，2026-12-22 r1539B 实拉）；逐串命中 `No automatic reset (default, \`mode: "none"\`)` / `a new session at \`session.reset.atHour\` (0-23, default \`4\`), in the Gateway host's local time` / `Heartbeats, cron, and background commands do not count as activity` / `If both daily and idle resets are configured, the first one to expire wins. The message that triggers a reset continues in the new conversation` / `Config validation rejects \`dm\` and \`session.idleMinutes\`` / `pruneAfter` **30d** / `archiveDashboardAfter` **7d** / `maxEntries` **5000** / `maxDiskBytes` **10gb** / `preserveRecent` **false** / `\`warn\` skips it; Doctor and \`openclaw status\` still report overages` / `A compressed archive that would expand past 4 GiB fails to open` / `If the Gateway finds an older \`sessions.json\` store, it does not become ready` / `A restart cannot prove that an external action happened exactly once`）

- **★重置策略与保留策略管的是不同问题**：重置（reset）决定"什么时候开新会话、上下文清零"，保留（maintenance）决定"旧会话多久归档/删除"。→ 判据：**"上下文太长"要用重置/压缩解决，"磁盘太大"才用保留策略**；拿 pruneAfter 去治上下文是无效操作，反过来靠每日重置省空间也会失望。
- **★三种重置模式的坑各一个**：默认 `none`（只靠压缩）；`daily` 按**网关宿主机本地时区**的 `atHour`（默认 4 点）切；`idle` 只在**真人消息**后计时，心跳、cron、后台命令**都不算活动**——所以"我一整天没说话但定时任务一直在跑"仍会触发空闲重置。→ 判据：写长篇时先看会不会被 4 点或空闲阈值切断。
- **★两条都配时"先到期者胜"，且触发重置的那条消息进新会话**：不会丢消息，但**前文的语境已经没了**。→ 判据：跨天续写要主动把要点落到记忆/文件，别指望会话自己接上。
- **★保留策略有四个旋钮 + 一个隐身开关**：`pruneAfter 30d`、`archiveDashboardAfter 7d`、`maxEntries 5000`、`maxDiskBytes 10gb`；`mode: warn` **不执行清理**、只是让 Doctor 与状态页继续报超限。→ 判据：看到"磁盘在涨"先确认 mode 是 enforce 还是 warn，warn 下改阈值毫无作用。
- **★归档不是无限可读**：压缩包展开后超过 4 GiB 会**打不开并报错、文件保持原样**；旧版 `sessions.json` 存储会让网关**直接起不来**（打印 doctor 命令），正确顺序是停网关 → 备份 → `doctor --fix` → 再启动。→ 判据：换机器/升级前先看存储形态，别在"起不来"时才找备份。
- **★重启恢复不保证"外部动作只发生一次"**：网关会要求被打断的会话自查文件、进程、子代理与外部动作后再继续，但**它自己也无法证明外部动作发生过几次**。→ 判据：重启后凡是发过消息、下过单、推过 commit 的，先核外部事实再续跑；这条与"重试判据"是同一根因的两端。
- **判重**：`defaults/wb-storage-audit` §r1538B-3 管"存储位置≠备份"，本条管**会话生命周期与保留预算**，重叠约 15%；全库 `pruneAfter`/`maxEntries`/`atHour`/`idleMinutes` 均 0 命中。
- **提升层**：工作流（会话生命周期配置）/ 可复用 Skill（保留预算清单）。触发词：reset mode none/daily/idle、atHour 4、heartbeat is not activity、first to expire wins、pruneAfter 30d、maxEntries 5000、maxDiskBytes 10gb、warn skips cleanup、4 GiB archive、sessions.json blocks startup、exactly once unprovable。

## r1540A-3 · 备份目的地要"显式初始化 + 五态诊断"：只配路径不 init 等于没建，wrong-key 不许换标记掩盖（来源：docs.openclaw.ai `concepts/storage-locations.md`（7,727 B），2026-12-23 r1540A 实拉；逐串命中 `OpenClaw never creates the configured root directory` / `Only init creates this file, so an unmounted disk does not silently become storage on the system disk` / `writes, reads, and deletes a temporary `.openclaw-probe-<uuid>` file` / `Never initialize an unexpected empty mountpoint` / `Do not replace the marker to hide the mismatch` / `Changing the passphrase does not re-encrypt existing data` / `Losing either can make encrypted objects unreadable` / `The first upload claims the namespace for that installation` / `two hosts with the same name do not delete each other's backups`；全库 `openclaw-storage.json` 0 · `claim-namespace` 0）

- **★"配了路径"不等于"建了存储"**：根目录从不自动创建；只有 `init` 会在目的地根写 `openclaw-storage.json` 标记，所以**盘没挂上时不会静默把数据写到系统盘**。同加密设置与同口令重跑 `init` 是安全的；`test` 会写读删一个探针文件，比 `list` 更可信。
- **★五态各有唯一正确动作**：`ok`；`unavailable`（先查 CLI 与网关看到的是不是同一路径与凭据）；`uninitialized`（**先确认这是想要的新目的地**再 init，绝不初始化意外的空挂载点）；`wrong-key`（恢复原口令或修 SecretRef，**不许替换标记掩盖不匹配**）；`error`（读返回消息再改设置/权限）。
- **★加密是"口令 + 标记"双件套，丢一件即不可读**：文件离开主机前用 AES-256-GCM + scrypt 派生密钥加密；口令错直接 `wrong-key`；**改口令不会重加密旧数据**；备份可能含凭据，除了"目的地本身已全盘加密"都应显式开加密。
- **★多机共用一个目的地靠 namespace 认领**：首次上传把 namespace 归属本机，别的安装同名写入会被拒并记一次失败尝试（防两台同名机互删备份）；搬迁接管用 `--claim-namespace`；`list/verify/restore` 不改归属；克隆副本必须单独 namespace。
- **判重**：`§r1538B-3` 只做"存储位置≠备份"的概念区分，本条管**初始化标记、五态处置、加密双件套、namespace 归属**，重叠约 25%、独有增量 >65%。
- **提升层**：工具（存储初始化与诊断）/ 工作流（搬迁与多机共用目的地的正确顺序）。触发词：storage init marker、never creates root、probe file、uninitialized mountpoint、wrong-key no marker swap、scrypt AES-256-GCM、namespace claim、claim-namespace。

## r1541B-2 · 配置迁移只在四个入口发生，普通读写一概不修：先备份成 .bak 链，插件修不好就跳过继续（来源：docs.openclaw.ai `gateway/doctor/config-migrations`，54,347 B，2026-12-23 r1541B 实拉；逐串命中 `Applies every repair on this page. It saves the original first, in openclaw.json.bak and .bak.1 through .bak.4` / `Runs the new version's Doctor before using the new config` / `Direct Git, package-manager, or binary upgrade` / `Doctor does not run automatically. Run openclaw doctor --fix before normal commands or Gateway startup` / `Runs safe automatic migrations. It stops with an openclaw doctor --fix hint when the config is still invalid` / `Ordinary config reads and writes` / `Require the current format and repair nothing` / `If one plugin's repair fails, Doctor leaves its config alone and continues` / `If a migration changes how a model is billed ... Doctor reports the model and both routes` / `Doctor backs up the agent database, then deletes stored A2UI widgets. It does not convert them to HTML` / `An allowlist that named only this plugin becomes empty, which allows all plugins`）

- **★谁能修配置，只有四个入口**：`doctor --fix`（改前先存原文件到 `openclaw.json.bak` 与 `.bak.1`~`.bak.4`）、`openclaw update`（**用新版本的 Doctor** 先修再启用新配置）、网关启动（只跑安全迁移，仍旧非法就停下提示 `doctor --fix`）、节点侧 `node run`。**直接 git/pip/二进制升级不会自动跑 Doctor**，普通配置读写**只要求当前格式、什么都不修**。判据：手动升级后先 `doctor --fix` 再启动，别指望"读的时候自动兼容"。
- **★备份是有限链条，不是无限历史**：只留 `.bak` + `.bak.1..4`，第六次修复开始挤掉最早的。判据：要保更早的形态得自己另存。
- **★插件修不好不阻塞整体**：某个插件的修复失败，**Doctor 原样保留它的配置并继续**，修好插件再重跑。判据：看修复是否成功要**按插件分别核**，不要只看整体退出码。
- **★迁移会动"怎么计费"**：模型计费方式变了会点名模型并给两条路；2026.11.6 及更早且没有主模型的配置会被写入当时在用的默认模型并打印改法。判据：升级后先看这两条提示，避免账单口径被悄悄改变。
- **★退役项是"删"不是"转"**：A2UI 控件调用报 `A2UI widgets were removed; use kind "html"`，Doctor **先备份 agent 数据库再删**存储的控件、**不会转成 HTML**；退役插件从 allow/deny/entries 移除后，**只点名它的白名单会变成空——空白名单等于允许所有插件**。判据：清理后必须复查白名单是否被清空。
- **提升层**：工作流（升级/迁移的操作顺序与验收）／工具（备份链与白名单副作用）。触发词：四个入口、.bak.1~4、普通读写不修、插件失败继续、计费方式变更、白名单变空。

## r1543C-3 · 预热快照只装"已提交内容"：凭据不入镜像、捕获要机器活够 45 分钟、pinned 永不被自动清（来源：docs.openclaw.ai `gateway/cloud-workers/warm-images`，10,526 B，2026-12-23 实拉）
- **★快照内容有硬边界**：**只有已提交内容进快照**，会话内的临时改动、入组凭据、GitHub 凭据**都不进**；Linux 且有 machine class 时默认开启（`settings.warmImage: false` 关闭），macOS/Windows 永远冷启；快照**含仓库内容与机器缓存，只应在互信的工作负载之间共享**；私有仓需要网关侧临时磁盘，**传输上限 4 GiB**。
- **★捕获有寿命门槛**：**保存快照最长 45 分钟，机器必须活到那一刻**；租约不够时向平台请求延长，**被拒则"可选快照"跳过、"必需快照"直接失败并给原因**；固定生命周期的后端（如 Daytona）只能在 profile 里设更长的寿命。
- **★保留策略三键与"pinned 例外"**：`refreshAfter` 默认 24h、`retainUnused` 默认 14d、`keepPrevious` 默认 0（0=替换即删，1=留一代）；数值须写成"一个数字+一个单位"；**pinned 快照永不自动刷新、过期或删除**，被替换时移到 Previous 可回滚；**被运行中 worker 使用的快照保留到该 worker 停止**；删除失败会重试；当前与上一代都 pinned 时，想发布新的必须先 unpin 一个。
- **★复用判据分两类**：新提交、网关升级、profile 改名、租约设置变化 → **复用**；后端、machine class、操作系统、桌面设置、setup 命令或 setup secret、仓库 setup recipe、同一本地仓库的另一个克隆（linked worktree 除外）→ **新快照**；**依赖只在 manifest/lockfile/包管理器设置/Node 版本/`patches/` 变化时重装**，若安装脚本依赖别的文件，必须声明成 `updateContentCommand`，只在 `onCreateCommand` 里装的依赖会过时。
- **★预备 worker 是"按小时烧钱"的**：`readyWorkers` 默认 1（0 关闭），`preparedPool.maxTotal` 默认 4 且**包含正在准备与清理中的**；**空转也在计费，直到机器被删除**，空闲超时由供应商回收；Control UI 打开时可为默认仓库保活，**最后一个浏览器断开 15 分钟后才停**；`environments.prepare` 只准备**本地检出已提交的 HEAD**、需 `operator.admin` 且池内有位，返回 `{environmentId, preparationKey, reused}`。
- **判重**：`readyWorkers`、`preparedPool`、"只装已提交内容"、捕获 45 分钟与 pinned 例外全库 0 命中；与既有 warmImage/refreshAfter 条目分工：那批讲**开关与三键默认值**，本条讲**内容边界、捕获寿命、复用判据与空转成本**。**提升层**：工作流（快照预算与复用判断）／工具（保留与池上限）／可复用 Skill（"快照里到底有什么"的自检）。

## r1544A-2 · 状态迁移要先过"中间版本"，被归档的投递队列不是待发消息（来源：docs.openclaw.ai `gateway/doctor/state-and-sessions`，13,246 B，2026-12-23 实拉）
- **★旧格式有"必须经过的中间版本"**：2026 年 6 月前的 `tasks/runs.sqlite`、`flows/registry.sqlite`、`plugin-state/state.sqlite` 要**先装 `2026.9.5` 跑一次 `doctor --fix` 再升**；需要 `room`→`groupChannel` 转换的会话行同理；**跳过中间版本，旧记录直接不导入**。
- **★迁移范围有盲区**：只导入 2026-07-01 之后版本写出的状态；**老目录 `~/.openclaw/sessions/` 不会被发现**，必须先把它配成 session-store 路径；身份文件迁入 `client/credentials.sqlite`，**导入完成前网关与节点都不启动**（这是硬前置，不是警告）。
- **★备份 ≠ 待发消息**：`delivery-queue/`、`session-delivery-queue/` 下的旧 JSON 被归档而**不发送**（可能早已发过），需要就自己重发；`.migrated` 文件与 `.media.migrated` 目录**是备份、永远不删**，**不要改名塞回队列**。
- **★库归属冲突的结果分两档**：某库属于**别的 agent** → 那个 agent 不可用、其余照跑；属于**默认 agent、系统 agent 或共享状态库** → **整个网关不启动**；处置顺序是查数据 → 停 OpenClaw → 跑 Doctor 打印的隔离命令 → 重启，**Doctor 只对"精确副本"自行隔离**。
- **★不覆盖、不复活**：重跑 Doctor 不会覆盖更新的编辑，也不会把已删会话找回来；`endedAt` 非法只留给你改；同一会话在两个库里有冲突历史时**两边的原始与备份都保留**。
- **判重**：`.migrated`、`identity/device.json`、`delivery-queue` 在技能库均未覆盖；与 `wb-storage-audit` §r1352C-2（损坏先停手的单写者纪律）分工：那条讲**坏了怎么办**，本条讲**搬的时候哪些会丢、哪些不能复活**。**提升层**：工作流（升级顺序）／工具（doctor 迁移）／可复用 Skill（"归档物不是待办"的判定）。

## r1544B-3 · 中断的 provisioning 会留下"无人认领的机器"，而重试不该造第二台（来源：docs.openclaw.ai `gateway/cloud-workers/per-project-default-profiles`，1,837 B，2026-12-23 实拉）
- **★网关重启会取消"仍在启动"的机器并释放它们**，但**不会自动重派**那次派发——先去会话里看状态再决定重发，否则同一条消息发两遍。
- **★重试复用同一个 lease ID**：所以重试**不会**多造一台机器；真正危险的是**老版本上被中断的派发可能留下没有记录 lease ID 的机器**，OpenClaw 找不到它，**必须自己去 provider 里认领并释放**，否则它在后台持续计费。
- **★"启动中"阶段取消 = 首条消息不发**：与 Stop 语义一致，恢复要靠 Retry；失败 worker 还没清掉时不要直接起新的，先停旧的。
- **★删 profile 会连带删掉指向它的项目默认**：`projectProfiles` 的键是规范化小写 `host/owner/repo`（不带 `.git`），显式 `profileId`/`deviceId` 永远优先；**无目标派发才用默认，且需要 `operator.admin`**；profile 不存在时派发停止并点名仓库与缺失 profile；无 `origin` 或无匹配项返回 `INVALID_REQUEST` 且什么都不启动。
- **判重**：`projectProfiles` 的键格式与"显式优先/无目标需 admin"已在 `wb-execute-discipline` KB §r879B 覆盖（约 50%），本条只保留**中断与泄漏治理**这 40%+ 增量；"重试复用 lease ID""老版本遗留无 lease ID 机器""删 profile 连带默认"为新增。**提升层**：工作流（中断处置顺序）／工具（provider 侧认领释放）／可复用 Skill（"重试前先对账"的自检）。

## r1545A-1 · 云端回传不是"同步目录"：三类边界 + 冲突保留网关版

来源：docs.openclaw.ai `gateway/cloud-workers/session-lifecycle.md`（15,573 B，2026-12-23 r1545A 实拉）。

- **回传只认四类**：已跟踪文件、已 stage 文件、`.worktreeinclude` 列出的文件、消息引用到的 `.artifacts/` 报告与截图。其余被忽略的文件（如新生成的 `dist/`）**留在机器上不回来**；空目录不保留。
- **checkout 根目录下有七个路径永不上传**：`.cache/vitest/`、`.cache/openclaw/bun/`、`.cache/ms-playwright/`、`.local/share/pnpm/store/`、`artifacts/task-environment/local/share/pnpm/store/`、`.artifacts/vitest-workers/`、`.artifacts/dist-artifacts.lock/`。
- **改 `.gitignore` 或 `.worktreeinclude` 会让原本被忽略的文件变成可回传**——密钥类 `.env` 必须放会话 worktree 之外，不要指望"它被 ignore 了所以安全"。
- **冲突一律保留网关版**：只在聊天里发通知，列出文件与一个指向 worker 版本的 Git ref。用 `git show :<path>` 看 worker 版本（路径不存在说明 worker 删了它），`git checkout -- <path>` 取 worker 版；**ref 已失效说明通知过期，不要再动那个文件**。
- **技能是只读副本，每回合重建、用完即删**：后台命令（`nohup`/`&`）不能依赖这些路径。技能内符号链接只允许指向同一技能内的文件；目录链接、断链、指向 Git 或依赖目录的链接一律拒绝；硬链接只在自带技能与 Nix store 里可用。
- **判据**：把云端会话当"临时沙箱 + 显式回传清单"，不要当双向同步盘；要长期留存的文件必须在网关侧 `git add`，下一次回合才会带上机器。
- **提升层**：工具（回传边界）/ 工作流（冲突裁决与恢复命令）/ 可复用 Skill（"改 ignore 前先想回传面"的检查项）。

## r1547B-3 · 删记忆删的是"来源会话"，不是"关于某人的事实"（来源：docs.openclaw.ai `concepts/memory-provenance`，9,087 字符，2026-12-23 r1547B 实拉；逐串命中 `You select sessions, not facts about a person` / `--participant selects sessions with that recorded actor ID. It does not search memory text for a name` / `An entry with any selected source is removed whole` / `A forgotten session stays out of the index, even with memory index --force` / `An empty preview means nothing more matched. It does not prove that no related information remains` / `deletes immediately unless you pass --dry-run` / `Original transcripts and archives` / `Reminders` / `Paraphrases and other copies` / `Other agents` / `curatedWrites` / `If deletion fails, some data may already be gone`）

- **★删除的粒度是会话，不是事实**：`--participant` 选的是"有该参与者记录的会话"，**不会按名字去搜记忆正文**；命中会话的**全部内容**都会被清（不只是那个人的话）。要按人清干净，得逐个代理先 `--dry-run` 看解析出的会话列表。
- **★带任一被选来源的条目整条删**：哪怕它还有别的来源；导入行、搜索索引、短期记忆、被精确引用的整行、嵌入缓存都会连带清理，其他笔记仍可搜但可能要重建嵌入。
- **★删了就留不住的只有索引侧**：被忘记的会话**即使 `memory index --force` 也不会回来**——但仅限该代理该会话 ID，不等于"同一个人以后不再产生记忆"。
- **★"删不干净"的清单要提前说**：原始 transcript 与归档、提醒/自动化里抄走的文字、无来源记录的记忆、自由编辑（`curatedWrites` 只列尝试、不删文件也不标出哪几行）、转述与其他副本（导出、备份、别的插件库、拷贝文件）、**其他代理**——都得单独处理。**预览为空只代表"没更多匹配"，不代表没有残留**。
- **★默认无确认、默认真删**：不加 `--dry-run` 就直接删除；敏感清理前先暂停代理与其他写入方，事后**再跑一次预览**核对。
- **★失败后不许手删原始记录**：修好报错的存储/文件系统问题，重跑同一条命令，再用 `--dry-run` 复核；**删除失败时可能已经删掉一部分**。
- **提升层**：工作流（先预览再删、删后复查）／可复用 Skill（"记忆删除=来源审计 + 残留清单"）。

## r1548A-3 · 删完不归还空间：SQLite 归还要停机 compact，且 schema 不匹配会静默什么都不做（来源：docs.openclaw.ai `cli/doctor/sqlite-maintenance`，14,186 B，2026-12-23 r1548A 实拉；逐串命中 `SQLite keeps the space freed by deletes inside the database file` / `Stop the Gateway before any repair or compaction` / `Only the inspect, dry-run, and validate session modes are safe while it runs` / `Compaction keeps your data and does not change retention settings` / `Later updates, Gateway startup, and openclaw doctor --fix do not` / `If an update cannot convert a database because disk space is low or another process has it open, it prints the compaction command to run later` / `Compaction changes nothing when the schema does not match the installed version` / `A missing database is reported as skipped and exits successfully` / `Doctor and updates refuse to run while child processes remain`）

- **★"删了"与"瘦了"是两件事，归还只有一条路**：SQLite 把删掉的空间留在文件里，要 `doctor --state-sqlite compact` 才还给磁盘；**compact 不改 retention 设置、不删数据**。→ 判据：清理验收看文件大小与 `reclaimed bytes`，不看删除条数。
- **★必须停机，运行期只有三个安全动作**：任何修复/压缩前先 **停网关**；网关在跑时只有 `inspect` / `dry-run` / `validate` 安全。→ 判据：热库上跑 compact 是在赌锁。
- **★auto_vacuum 转换是一次性的，别指望后续自动修好**：只有 `openclaw update repair` 与 2026.12.1 之前的更新会顺手把 `auto_vacuum=NONE` 改成可回收；**之后的更新、网关启动、`doctor --fix` 都不做**；磁盘不足或数据库被占用时，更新只打印命令让你后跑。
- **★schema 不匹配时它是"什么都不做"而非报错**：旧 schema 先 `doctor --fix`，新 schema 要么升级要么恢复兼容备份；**数据库不存在记 skipped 且退出码成功**——别把 skipped 当失败，也别把成功当已压缩。
- **★busy 先查残留进程**：报 busy 就停掉剩余 OpenClaw 进程再重试；Linux 上服务停了但子进程还在，Doctor 与更新会直接拒绝运行。JSON 输出给 db/WAL 大小、freelist pages、page size、auto_vacuum 前后值、reclaimed bytes 与 `quick_check`/`integrity_check` 结果，正好当验收证据。
- **判重**：`auto_vacuum`、`freelist`、`state-sqlite` 全库 0 命中；与 §「标记→硬删两段」分工：那条讲**为何删了不瘦**，本条讲**怎么真正归还 + 三道前置（停机/schema/进程）**，重叠约 35%。
- **提升层**：工具（compact 前提与输出字段）／工作流（清理→停机回收→验收三段）／可复用 Skill（"清理验收看字节，不看条数"）。

## r1550A-1 · 知识库配额按"操作次数"计，循环里的检索节点每轮都扣：批量导入前先算账（来源：docs.dify.ai `use-dify/knowledge/knowledge-request-rate-limit`，4,026 B，2026-12-23 r1550A 一手实拉；逐串命中 `classic and agent knowledge bases share it` / `Each run of a Knowledge Retrieval node, or each pass when the node sits inside an Iteration or Loop. A loop over many items can reach the limit on its own` / `Each uploaded file, twice: once when you add it, and once when processing starts` / `Each retrieval test, change to golden questions, and evaluation. Opening a golden question to edit it counts too, even without saving` / `Searches from your apps, through the Agent Knowledge Retrieval node or the new Agent` / `A streaming query counts once, when you start it`）
- **★配额是把尺子，量的是"操作次数"不是"文档数"**：经典库与 agent 库**共用**同一份每分钟限额；建/删库、改设置、文档增删改与下载、处理暂停恢复重试、chunk 增删改（含子 chunk 与批量导入）、每次检索测试、每次 Service API 调用（**流式按启动算一次**）都计。
- **★循环会把配额吃光**：`Knowledge Retrieval` 节点**每运行一次算一次，放在 Iteration/Loop 里每轮都算**——"一个循环跑 50 条"不是一次查询，是 50 次。→ 判据：批量任务先在库外合并条件、缩到少量检索，或改成一次检索多次复用，别在循环体里挂着检索节点。
- **★上传算两次、打开即算一次**：agent 库每个上传文件**添加时一次、开始处理时一次**；golden question **点开编辑就算，不保存也算**。→ 判据：批量上传/编审前排好批次，别用"点开看看"代替浏览。
- **★不计入的白名单**（可用于省配额）：应用侧搜索（Agent Knowledge Retrieval 节点、新 Agent）、定时同步、查看库与文档、CLI 读取、Chatbot/文本生成/旧版 Agent 的搜索、Notion/网站同步、重命名文档、平台内元数据管理（走 Service API 的元数据改动作算）。
- **提升层**：工作流（配额预算与循环设计）／工具（省配额的读法）。触发词：知识库配额、Knowledge Retrieval 循环、上传算两次、共享限额。

## r1551A-3 · 知识库有两把不同的尺子：文档数按"条"算、索引数据按"chunk 与向量"算，删了不会立刻还（来源：docs.dify.ai `use-dify/knowledge/knowledge-storage-limit`，5,050 B，2026-12-23 r1551A 一手实拉；逐串命中 `Every document counts, including ones that are disabled, archived, or failed to process` / `Your original files don't count` / `Documents indexed with the Economical method use keyword indexing instead, which doesn't count toward knowledge data storage` / `every chunk is stored both as a vector, for matching by meaning, and as text, for matching by keywords` / `a vision-capable embedding model adds a vector for each image` / `The usage figure isn't live and can take several minutes to catch up after an upload or deletion` / `The refused document stays in the list with an Error status` / `enabling, disabling, archiving, and restoring documents are blocked too, though the Service API can still change their status` / `Searching and deleting keep working` / `nothing is deleted, and your apps can still search these knowledge bases`）
- **★两把尺子分开算**：文档配额数**条数**（禁用、归档、处理失败**全算**）；知识数据存储算**索引产物**（chunk 的文本+向量），**原始文件大小不计**。→ 判据：想省"存储"要减 chunk/换索引方式，想省"配额"只能删文档。
- **★省存储的三个杠杆**：经典库用 `Economical`（纯关键词）**不占**知识数据存储；`High Quality` 每个 chunk（父子模式含子 chunk）各存一条向量；agent 库每个 chunk **向量+文本都存**；视觉 embedding 每张图再加一条向量；embedding 模型越大向量越长（`text-embedding-3-large` 默认是 small 的两倍）。
- **★删完别立刻重试**：用量数字**不是实时**的，agent 库删除在后台跑，空间要几分钟才回来；先看用量确实低于上限再重试，否则照旧失败。被拒的文档会留在列表里标 `Error`，不是静默丢弃。
- **★满了之后的行为要分清**：经典库连"启停/归档/恢复/改 chunk 重索引"都禁，但 **Service API 仍可改文档状态**；agent 库停的是"处理/同步/重索引/换 embedding 模型"，**搜索与删除照常**；降级或订阅过期导致超额时**不删数据**，搜索可用、只禁新增。
- **★被拒的替代路径有代价**：删掉重传时把 chunk 调大能减少 chunk 数，但**检索片段更长、精度下降**——省存储换召回质量，要写进取舍记录。
- **提升层**：工具（配额面板与索引方式选择）／工作流（上传前估 chunk 数、清理后等用量回落再重试）／可复用 Skill（"两把尺子"判据：先判断卡的是条数还是索引数据）。

## r1551B-2 · 运行次数与请求频率是两把尺子：一次"运行"从请求到达就算，失败与测试都算（来源：docs.dify.ai `use-dify/workspace/app-run-limits`，3,137 B，2026-12-23 r1551B 一手实拉；逐串命中 `A run counts as soon as its request reaches Dify, so failed and stopped runs count too` / `Runs count even when the app uses your own model provider API key` / `In a chat app, each message starts a new run` / `A workflow run counts once, however many nodes it runs` / `Running an app's unpublished draft from the Dify CLI` / `Testing a single node on its own` / `Runs started by a trigger, which have their own quota` / `A burst of traffic can hit this limit even when monthly runs remain` / `runs already in progress finish`）
- **★计量点在"请求到达"，不在"成功"**：失败、被停止的运行**照样计数**；用自己的模型 Key 也照算；聊天应用**每条消息一次**，工作流**整条只算一次**（节点多少无关）。→ 判据：调试时别用正式入口刷；用单节点测试与草稿 CLI 跑（这两种不计）。
- **★两条限额同时管**：月度总量（每月 1 日 00:00 UTC 重置）与**每分钟请求数**；即使月度还有余，突发也会被分钟闸拦下，超出时新请求被拒最多一分钟，**已在跑的会跑完**。
- **★不计数的三类**：触发器发起的运行（另有配额）、单节点测试、CLI 跑未发布草稿；管理会话/上传文件/知识库等普通 API 调用也不计。
- **★429 要按两种原因分开处理**（月度用尽 vs 分钟超限），错误码不同——别把"这个月没了"当成"稍等重试"。
- **提升层**：工具（限额面板与 429 分支）／工作流（调试走不计入口、批量任务错峰）／可复用 Skill（"先判断卡的是次数还是频率"）。

## r1553B-3 · 压缩数据库要先停服务并验证备份；只有三种只读模式能在运行中跑（来源：docs.openclaw.ai `cli/doctor/sqlite-maintenance`，266,131 B / 1,808 词，2026-12-23 r1553B 一手实拉；逐串命中 `Stop the Gateway before any repair or compaction` / `Only the inspect, dry-run, and validate session modes are safe while it runs` / `SQLite keeps the space freed by deletes inside the database file` / `lets a database that uses auto_vacuum=NONE return freed space on its own later` / `accepts no other path and is not part of` / `prints the compaction command to run later` / `Doctor and updates refuse to run while child processes remain from a stopped Gateway service` / `A missing database is reported as skipped`；全库 `auto_vacuum` 0）

- **★顺序写死：停服务 → 验证备份 → 压缩 → 起服务**：`compact` 不是热操作，运行中只允许 `inspect`/`dry-run`/`validate` 三种只读模式；压缩后还要**校验完整性并恢复"仅属主可读写"权限**。→ 判据：边跑边压＝拿唯一副本赌，先备份再动手。
- **★压缩是"把已删空间还给磁盘"，不是"删更多数据"**：SQLite 把删除释放的空间**留在文件内部**复用，所以"清理完成"要看文件大小而不是删除条数（与既有 `r1229?` VACUUM 条目同一根因，本条补操作窗口）。
- **★压缩会顺带把库改成"以后自动归还"**：对 `auto_vacuum=NONE` 的库执行压缩后，**后续释放的空间会自动归还**；某些历史更新/修复会自动完成这次转换，而**之后的更新、启动、`doctor --fix` 都不会**。
- **★转换失败不阻断升级，但会把命令打给你**：磁盘不足或库被占用时，升级会**打印待执行的压缩命令并继续**；Linux 上若服务停止后仍有残留子进程，Doctor 与更新会**拒绝执行**，要先清掉子进程。
- **★命令作用域是钉死的单一路径**：压缩只接受 `<state-dir>/state/openclaw.sqlite` 这一条，**不接受别的路径**，也不属于 `doctor --fix` 的一部分；库不存在时报 `skipped` 而不是报错。
- **提升层**：工具（compact 前置条件与命令）／工作流（清理与压缩的窗口划分）／可复用 Skill（"删完再看文件大小"的验收）。

## r1556A-2 · 库"坏了"要分三层判：没有证明≠损坏、准备中≠损坏、隔离库不许删（来源：docs.openclaw.ai `reference/database-schemas/integrity-and-recovery`，276,651 B HTML / 2,145 词，2026-12-23 r1556A 一手实拉；逐串命中 `Gateway startup, updates, and automatic maintenance do not scan a whole database for corruption` / `Damaged pages can stay unnoticed until something reads them` / `no-proof in diagnostics means that this process has not fully verified the file. It does not mean corruption` / `Old <database>.seal files are ignored` / `refuses to use that database until Doctor verifies it` / `openclaw doctor --fix --full-integrity-check` / `Use the full check to find an index that does not match its table` / `Slow preparation alone does not mean corruption` / `503 Service Unavailable with Retry-After: 1` / `Do not delete openclaw-quarantine.sqlite. It records which databases are damaged` / `If the shared database is missing but its -wal or -shm files remain, Doctor refuses to migrate sessions` / `btrfs, copy-on-write can fragment SQLite databases and slow writes` / `chattr +C`；全库 NOCOW / openclaw-quarantine 均 0 命中；与 §r1510B-2（前向迁移与读者地板）分工——那条管版本能不能读，本条管读不了时怎么判是不是真坏，重叠 <20%）
- **★三层判定顺序**：① **"没有证明"不是"损坏"**——诊断里的 `no-proof` 只表示本进程没把文件验完，旧的 `<db>.seal` 一律忽略；② **"准备中"不是"损坏"**——多 agent 主机上某库在后台准备时只标 `degraded`：HTTP 回 503 + `Retry-After: 1`，写 RPC 返回可重试错误，消息最多等 5 分钟，日志每 60 秒报进度；③ 只有**真记录到损坏**才拒绝使用，直到 Doctor 验过。
- **★启动不全量扫，"平时没事"不能当证明**：启动/更新/自动维护都不整库扫描，坏页要等被读到才暴露；日常 `doctor` 是快检＋对将迁移的表全检；要查**索引与表不一致**必须显式跑 `--full-integrity-check`。
- **★修复纪律**：先停 Gateway 再 `doctor --fix` 或还原；`openclaw-quarantine.sqlite`（记录哪些库损坏）不许删；主库丢了但 `-wal`/`-shm` 还在，要先补回主库再迁移；btrfs 上用 `chattr +C`（NOCOW）防 CoW 碎片拖慢写入。
- → **提升层**：工作流（损坏排查判定顺序）／工具（full-integrity-check、preflight）／可复用 Skill（"先分级再动手"检查项）。触发词：no-proof≠损坏、degraded、503 Retry-After、quarantine 不许删、-wal/-shm 孤儿、NOCOW、full-integrity-check。

## r1566A-2 · "状态目录"是凭据而不是数据：明文令牌、网络盘 SQLite、单属主三条红线（来源：docs.openclaw.ai `install/docker/networking-and-storage` 242,117 B HTML / 5,921 字正文，2026-12-23 r1566A 一手实拉；逐串命中 `OAuth tokens are stored as plaintext in the config directory. Treat it and its backups as credentials` / `OPENCLAW_AUTH_PROFILE_SECRET_DIR` / `Keep it separate from the config directory` / `Network mounts (NFS, SMB, or CIFS) can corrupt SQLite databases, and a named volume can still use a network driver` / `Run only one Gateway per state volume` / `stop the Gateway, back up the state, move the whole state directory and any custom database paths to local storage, then start again` / `If the disk fills up, check media/, logs/, the SQLite databases, and installed plugins in the config directory`）

- **★配置目录要当凭据审计，不是当数据目录审计。**`openclaw.json` 同目录里放着 **明文 OAuth token、`.env`、数据库、登录态与已装插件**——官方原话是"把它和它的备份当凭据对待"；唯一加密的旧 OAuth 恢复钥放在**另一个目录**（`OPENCLAW_AUTH_PROFILE_SECRET_DIR`，`/home/node/.config/openclaw`），且**要刻意与配置目录分开**。→ 判据：报"磁盘占用"时，凡是落在这个目录里的文件，**报告措辞要按敏感处理**（不贴内容、不外传备份、不把备份丢进同步盘）；"备份配置目录"等于"备份凭证"。
- **★SQLite 不许住网络盘，命名卷也不安全。**`NFS / SMB / CIFS` 会**损坏 SQLite 数据库**，而"命名卷"仍可能由网络驱动提供——所以"用了 volume 就没事"是错的。迁移顺序固定：**停服务 → 备份状态 → 整目录＋自定义库路径一起搬到本地盘 → 再启动**。→ 判据：盘满/库坏之前先看这条路径是不是挂在网络存储上；doctor 对网络路径会告警，别当噪音。
- **★一个状态卷只服务一个实例，磁盘满按固定顺序查。**`Run only one Gateway per state volume`——同卷双实例即并发写同一 SQLite；盘满排查顺序是 **`media/` → `logs/` → SQLite 库文件 → 配置目录里的已装插件**。→ 判据：报"空间不够"时先按这四处定位大户，再谈清理；同卷双开属于"结构性冲突"不是"偶发占用"。
- **提升层**：工作流（容量审计的敏感面判定、迁移四步、盘满排查顺序）／可复用 Skill（"状态目录 = 凭据 + 单写者 + 本地盘"三红线）。
- **判重**：全库 `Treat it and its backups as credentials` 0 · `can corrupt SQLite databases` 0 · `one Gateway per state volume` 0；与 §r1553B-3（压缩库前先停服）/§r1556A-2（库坏了怎么判）分工：那两条管**库的操作与健康判定**，本条管**库放在哪、谁能写、目录算什么等级**，重叠约 20%。

## r1573A-4 · 迁移后的降级是"单向门"：备份不等于可回退，回退前须用新版 CLI 把旧格式工件导出，迁移后新数据在旧版不可见（来源：docs.openclaw.ai `releases/2026.8.1/installation-and-onboarding`，5,069 词，2026-12-24 r1573A 一手实拉；逐串命中 `This release changes how sessions and transcripts are stored by moving them into SQLite` / `Before downgrading to an older file-backed release, use the current CLI to restore archived legacy transcript artifacts; sessions created after the migration will not appear in older releases` / `Create a verified backup before upgrading to protect broader OpenClaw state, and review downgrading across the session SQLite migration before rolling back`）
- **★"有备份"≠"能回退"**：存储后端换代（文件 → SQLite）之后，旧版本只认旧格式。要回退，**必须先用当前版本 CLI 把归档的 legacy 工件恢复出来**，再装旧版。
- **★迁移后的新数据在旧版里"不存在"，不是"损坏"**：迁移之后创建的会话在旧版本里根本不会被读到——回退看到"少了东西"要先怀疑**格式代差**，不要当数据丢失去修。
- **★把"回退路径"写进升级前置条件，而不是写进事故预案**：升级前一次性做三件事——**可验证的备份** + **确认旧格式工件可导出** + **评估跨存储迁移的回退影响**。
- **★判据**：能降级的前提是"旧格式的产物已经在手上"，不是"数据库文件拷过一份"。数据库文件是**新格式**的，拷它解决不了旧版本的读取问题。
- **判重**：`restore archived legacy` 0 · `file-backed` 0 · `will not appear in older releases` 0；§r1505A-2 讲"构建拒绝打开比自己新的库、不降级"，本条讲**真要降级时先导旧格式**，重叠约 35%（增量：导出动作 + 新数据不可见的判据）。**提升层**：工具（回退手续）／工作流。
- 触发词：存储迁移、能不能降级、legacy 工件导出、新数据旧版不可见、升级前备份三件。

## r1574A-4 · 拿不到独占权就不许删、删身份必须连带清缓存令牌：破坏性动作的两条硬线（来源：docs.openclaw.ai `releases/2026.11.8`（正文 7,687 词，2026-12-24 r1574A 一手实拉）；逐串命中 `keeping selected state intact until the Gateway stops while preserving --dry-run previews` / `leaving its cached login token behind` / `re-adding the account signs in fresh instead of reusing a revoked token`）
- **★独占权被拒 ⇒ 保持原状**：重置/清理在拿不到常驻进程独占权时**不得删配置或凭据**，所选状态要原样保留到常驻进程停止，`--dry-run` 预览也必须保留——"删一半"比"没删"更难收拾。
- **★删身份 ≠ 删干净**：移除账号时只删配置、留下缓存的登录令牌，重新添加会**复用已撤销的令牌**，于是"重新登录"其实是拿着废票进场；必须连带清缓存凭据，重加才走全新登录。
- **★判据**：任何"删"动作先问两句——我拿到独占权了吗？它派生的凭据/缓存清了吗？任一为否就停手。
- **判重**：全库 `exclusive Gateway ownership` 0 · `revoked token` 3 处均为 JWT 撤销窗口与 MCP token 语境，无"删账号连带清缓存"判据；§r1573A-4 讲降级单向门（升级与回退顺序），本条讲**破坏性动作的前置权与派生凭据清理**，重叠约 25%。**提升层**：工具（删除语义）／工作流。
- 触发词：独占权、reset 不动配置、删账号清令牌、撤销令牌复用、dry-run 保留。

## r1575C-1 · 备份成功的判据是"提交树==准备快照"，不是命令退出码（来源：docs.openclaw.ai `releases/2026.11.12`，4,413 词，2026-12-24 r1575C 一手实拉；逐串命中 `Fixes Git backups reporting success when a repository hook alters or unstages snapshot files, failing the backup instead so you can fix the hook and create a clean backup` / `OpenClaw verifies that the committed tree matches the prepared snapshot and leaves any incomplete commit in the local repository for inspection without rewriting history`）

- **★把"备份成功"定义成一个可验证的等式**：`提交树 == 准备快照`。命令 `git commit` 返回 0 只说明它跑完了，不说明进库的东西和你准备的一致——**中间可能被仓库钩子改写或取消暂存**。判据：备份类脚本的最后一步必须做内容比对，而不是检查退出码。
- **★被钩子篡改就算失败，并且失败要指名"是钩子干的"**：报失败时同时提示"修好 hook 再来一次"，否则用户会把失败归因为磁盘/权限，永远查不到钩子。
- **★失败要留现场，不许"清理干净"**：不完整的那次提交**留在本地仓库里供检查**，且**不重写历史**（不用 `reset --hard`、不 amend）。判据：失败路径允许留下半成品，因为半成品本身就是证据；把它删掉等于把证据删掉。
- **★"不改写历史"是备份系统的硬约束**：备份/快照工具一旦 `amend` 或 force-push，就同时毁掉了"哪次是原始点、哪次是修补"的区分能力。要重做就新建一次提交。
- **判重**：全库 `committed tree` 0 · `prepared snapshot` 0；与本技能既有「删身份 ≠ 删干净」（破坏性动作前置权与派生凭据）讲的是**动作前的权与面**，本条讲**动作后的成功判据与失败现场**，重叠约 25%。**提升层：输出校验（成功判定）／可复用 Skill（备份脚本收尾模板）**。
- 触发词：提交树、快照比对、hook 改动快照、备份假成功、不改写历史、留下半成品待查。

## r1576A-1 · 备份还要过"可还原"这一关：指针不是内容，并发提交要重试不许覆盖（来源：docs.openclaw.ai `releases/2026.12.19`，11,782 词，2026-12-24 r1576A 一手实拉；逐串命中 `Stops Git backups reporting success when Git LFS replaces data with pointers that OpenClaw cannot restore` / `If another commit appears while files are being copied, OpenClaw asks you to retry instead of overwriting it` / `Stops updates and Doctor from counting ordinary files such as WhatsApp credentials as databases and setting excessively long backup timeouts`）

- **★"提交树==快照"只证明结构一致，不证明内容可还原**：开 LFS 的仓库里，文件确实在库里，但正文被换成一串指针（oid 文本），恢复时拿不回来。判据：备份完成后的验证必须**读回内容**（长度/首字节/能否解析），不是只看文件存在；用 LFS 就把备份路径排除出 LFS 规则，或换仓库。
- **★历史假备份不能就地修补**：已经带指针的备份**需要重建并重新验证**——"再 push 一次"不会把指针变回内容。
- **★拷贝过程中出现新提交，重试而不是覆盖**：备份正在复制时仓库被别人推进了，此时"直接覆盖"会得到一个不完整的快照且看不出来；正确做法是**要求重试**，让本次作废。
- **★别把普通文件当数据库**：凭据文件之类被误判成库，会设出离谱的超时并拖慢备份；恢复备份仍要包含它们（"算不算数据库"和"要不要备份"是两个判断）。判据：备份清单按**内容类型**分类，超时策略只跟着真库走。
- **判重**：与 §r1575C-1（提交树==快照、失败留现场）同源同站，重叠约 55%；本条独有增量为「**可还原性验证**」「**指针态不可就地修补**」「**并发提交要重试**」三点，按增量判定合并保留。**提升层：输出校验（内容级验证）／可复用 Skill（备份验收清单）**。
- 触发词：LFS 指针、假备份、读回内容、并发提交重试、别把凭据当库。
## r1577A-4 · 删除前置检查：目录"混装"就停手，预览与真执行必须同一套检查（来源：docs.openclaw.ai `releases/2026.12.16`，8,511 词，2026-12-24 r1577A 一手实拉；逐串命中 `Stops a reset before it deletes anything if the credentials folder also contains a workspace or database you're keeping` / `Move credentials to a separate location before trying again` / `The same check runs during previews and covers retired SQLite databases and leftover companion files`）

- **★重置类动作先验"作用域假设"**：工具默认"这个目录只放凭据"，一旦里面还混着要保留的工作区或数据库，**在删任何东西之前中止**，并给出"先分离再重试"的动作——不是"帮你挑着删"。
- **★预览与真执行共用同一检查**：preview 跑一套、执行跑另一套，是最典型的"预览安全、执行危险"。判据：预览报的冲突集必须与执行时的拦截集完全同源。
- **★"已退役"与"伴生文件"也算要保留的数据**：旧版 SQLite 库、`-wal`/`-shm` 之类残留伴生文件同样在检查范围内——它们不在主路径上，最容易被当成垃圾。
- **判重**：与 §r1576A-1（备份可还原）分工：那条管"备份是否真能恢复"，本条管"删除前作用域是否干净"，重叠约 20%；全库无"混装目录删除前中止"条目。**提升层：工具（删除前置检查）／可复用 Skill（清理脚本模板）**。
- 触发词：混装目录、reset 前中止、先分离再重试、预览同源、退役库与伴生文件。

## r1578A-3 · 后台维护不能被「永远有活」饿死：触发条件不能是"空闲"

- 要点（来源：同上 `releases/2026.12.13`；逐串命中 `Prevents steady chat activity from indefinitely delaying background database cleanup and updates to cached session usage` / `Reduces delays saving chat messages and session changes when cleanup removes at least 64 session entries from a large SQLite database`）：把清理/维护挂在"空闲时执行"上，等于在持续有流量的系统里**永不执行**——而它清理的正是流量产生的垃圾，于是库越写越大、每次写入越来越慢，形成"越忙越烂"的正反馈。判据——**① 后台维护要有独立的推进保证**（时间片/配额/低优先级并发），不能只依赖空闲窗口；**② 排队中的维护任务要能"边跑边让"**：长任务按条数分批提交，别一次删几万行把写锁按住；**③ 可观测**：记录上次实际执行时间，超过 N 倍周期就报警——"从未执行"必须能被看见，否则问题只表现为整体变慢。反例：以"系统不忙时清理"为设计前提。**提升层：工作流（维护调度）／工具（批量删除分批）**。触发词：空闲触发、后台清理不跑、越忙越慢、维护 starvation、分批删除、写锁。

## r1578B-1 · 破坏性批量操作的标识解析失败必须中止，不得回退到"默认对象"

- 要点（来源：docs.openclaw.ai `releases/2026.12.12`（39,290 词，2026-12-24 r1578B 一手实拉）；逐串命中 `Rejects invalid agent IDs such as --- when listing or cleaning up sessions instead of silently selecting main and risking deletion of its transcripts` / `Use openclaw agents list to find the right ID`）：列会话/清会话这类**批量且可能删除**的动作，一旦 ID 解析不了，正确结果是**报错中止**，而不是"那就选默认那个"。判据——**① 默认对象是最不该被顺手选中的那一个**：`main` 往往是唯一原份、不可替代，静默回退等于把"参数写错"升级成"删错对象"；**② 解析失败与"没匹配到"要分开报**：前者是调用错误（改参数），后者是结果为空（正常）；**③ 错误信息要给取证路径**（用 `agents list` 拿正确 ID），让人一步能改对。反例：`ID` 为空/含非法字符时取 `main` 兜底。**提升层：工具（参数校验与删除安全）／可复用 Skill（破坏性命令前置校验清单）**。触发词：无效 ID、静默选 main、兜底默认对象、删错转录、清理会话。

## r1578C-2 · 批量操作卡住要能超时重试并回退到逐条处理，而不是整批失败

- 要点（来源：同上；逐串命中 `Fixes memory indexing hanging when an OpenAI embedding batch stalls during submission or download, so indexing can retry and fall back to regular embeddings`）：批量接口把"提交"和"取回"拆成两段，任一段卡住都会让整批挂死。判据——**① 批量必须带超时**，且超时被判为"这批不可用"而非"数据坏了"；**② 失败要有降级路径**：回退到逐条调用（慢但能出结果），而不是整批标记失败等人处理；**③ 超时后可重试，但要先确认这批到底写没写**（提交超时 ≠ 未提交），否则重试会造重复；**④ 索引类任务允许"部分成功"**：已入库的不回滚，只补未完成的。反例：一个 embedding 批次卡住就整库索引挂起。**提升层：工具（批接口超时与降级）／工作流（批量任务的失败语义）**。触发词：批量卡住、索引挂起、超时重试、降级逐条、partial success。

## r1579A-3 · 备份可排除"可重建的缓存"，但必须写清回填路径；配置在缓存目录里的工作区不能跟着排掉

- 要点（来源：docs.openclaw.ai `releases/2026.12.18`，46,131 词，2026-12-24 r1579A 一手实拉；逐串命中 `Skips the reinstallable pnpm cache at the top of the state folder` / `Configured workspaces inside it stay included` / `refill .pnpm-store after restoring`）：把包缓存排除在备份外是对的（体积大、可重下），但它成立有两个前提。判据——**① "可重建"必须给出重建命令与前提**（联网执行 `pnpm install` 回填，离线环境就得单独留缓存），没写回填路径的排除等于删数据；**② 排除粒度按"顶层已知缓存目录"**，不能因某目录大就整棵砍——用户配置在里面的工作区必须保留；**③ 排除项要能被识别为"预期缺失"**，否则下次巡检会把它报成损坏。反例：为省空间把整个 state 减去缓存目录，恢复后工作区也没了。**提升层：工作流（备份范围判定）／工具（可重建性证明）**。触发词：可重建缓存、pnpm store、排除备份、回填命令、配置工作区。

## r1580A-5 索引身份绑权重指纹：同路径不等于同模型
- **★`rebuilds the index when the weights change`**（来源：https://docs.openclaw.ai/releases/2026.12.12（466,006 B / 41,565 词）；逐串命中 `rebuilds the index when the weights change` / `replacing a managed llama.cpp embedding model at the same URL or file path`）：在同一 URL 或文件路径上替换嵌入模型，旧向量与新向量不在同一空间，检索结果会变成“看起来有结果但都不相关”。→ 判据：**索引身份必须绑权重指纹（hash/版本），不能绑路径或模型名**；换权重即失效重建，旧的自定义索引需一次性重建（会产生 provider 成本，要提前告知）。**提升层**：工具（索引失效判据）／工作流（换模型即重建）。触发词：embeddings、weights change、同路径替换、索引重建、向量空间不一致。
## r1582A-5 · 阈值守卫按可逆性选形态：可逆的只告警，批量合法操作不许被“会缩太多”挡住（来源：docs.openclaw.ai/releases/2026.12.17.md（同上）；逐串命中 `Fixes the CLI refusing to remove many or all of an agent’s message routes because the configuration file would shrink too much` / `openclaw agents unbind can still log a size warning` / `Routes you did not select stay in place` / [#227157]；全文见 `references/knowledge-base.md` §r1582A-5，本行仅留路由）
## r1583A-1 · 删除的判据是“谁还在用”和“名字是否真匹配”，不是年龄；保护条款还带生效条件（来源：docs.openclaw.ai/releases/2026.12.14（Updates and Maintenance 段，38,366 B / 3,227 词，2026-12-24 r1583A 实拉）；逐串命中 `still uses`／`older custom logs`／`release that a node host`；全文见 references/knowledge-base.md §r1583A-1，本行仅留路由）
## r1583B-5 · 忙时被跳过的维护必须留补偿窗口：不能让“空闲才做”变成“永远不做”（来源：docs.openclaw.ai/releases/2026.12.11（Updates and Maintenance 段，活动 trace 清理被跳过条）；逐串命中 `repeatedly skipping cleanup`／`activity traces`／`when the disk is busy`；全文见 references/knowledge-base.md §r1583B-5，本行仅留路由）
## r1584A-4 · 备份/校验要区分“可重建产物”与“真实数据”：可重建的锁文件不该挡住备份（来源：docs.openclaw.ai/releases/2026.12.8（Updates and Maintenance 段，Windows EBUSY 备份条）；逐串命中 `EBUSY`／`regenerable`／`sqlite-maintenance.lock`；全文见 references/knowledge-base.md §r1584A-4，本行仅留路由）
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
## r1613A-3 · SQLite 大库瘦身：FTS5 contentless 去影子表 + 触发器同步 + 就绪后延迟建索引 + 大行不压二进制（全文见 `references/knowledge-base.md` §r1613A-3；提升层：工具／工作流）
