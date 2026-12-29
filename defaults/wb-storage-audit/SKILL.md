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

## r1125C · 删了不等于释放：剪枝的四个盲区与"免疫记录（全文见 references/knowledge-base.md）
## r1174A-2 · 备份的可信度来自「单一根清单 + 逐条载荷验证 + 拒绝覆盖」（全文见 references/knowledge-base.md）
## r1211B-3 · 清理所有权按作用域：带状态目录/profile 只清本状态（全文见 references/knowledge-base.md）
## r1291C-3 · 备份的三条真话：显示层转义不碰数据、恢复最后才"启用（全文见 references/knowledge-base.md）
## r1292B-3 · 工作区越限恢复的三条判据：搬走不删、旧报错不是授权（全文见 references/knowledge-base.md）
## r1349C-2 · 压缩是"先落盘、再动历史、留谱系"：记忆先 flush、工具对不拆（全文见 references/knowledge-base.md）
## r1350A-4 · 后台进程的输出按"每进程一份原子回执"存放：归属父进程不可改写（全文见 references/knowledge-base.md）
## r1352C-1 · 规范数据与派生索引分级：派生坏了只能"摘"，不能拿全量重建去救（全文见 references/knowledge-base.md）
## r1352C-2 · 结构性损坏先"停手"：隔离句柄、不重试、不重开、跳过关闭时（全文见 references/knowledge-base.md）
## r1352C-3 · 恢复与修复要"带守卫地做"，收尾用四查验收（全文见 references/knowledge-base.md）
## r1401C-3 · 状态修复要可重入：先报因再报路径、有界批+游标完成后推进（全文见 references/knowledge-base.md）
## r1406B-3 破坏性本地清理要独占所有权，且清理作用域有明确边界（全文见 references/knowledge-base.md）
## r1508C-2 · 临时目录里的文件默认会消失：要外链就同步成 30 分钟的无鉴权链接（全文见 references/knowledge-base.md）
## r1509B-1 · 工作树容量是"全局一个池"：淘汰先合并后 LRU，运行中的永不淘汰（全文见 references/knowledge-base.md）
## r1509B-2 · 清理要按"证据"删，不按"看着没用"删：scratch 24h、跑完双空（全文见 references/knowledge-base.md）
## r1509C-3 · 事件轨迹是"滚动窗口＋分级上限"，且未决结果不许记成成功（全文见 references/knowledge-base.md）
## r1510A-3 · 单写者所有权 + "有限准入≠完整性裁决"：启动不跑全库检查（全文见 references/knowledge-base.md）
## r1510B-2 · schema 只前向迁移 + "读者地板"：低版本读到高版本库只能退出（全文见 references/knowledge-base.md）
## r1515A-1 · 破坏性替换/重置前先做"路径包含关系"校验：源∩目标（全文见 references/knowledge-base.md）
## r1524C-1 · 删除记忆/文件的验收线只有一条：清掉的与"看起来清掉了"要分得开——空预览（全文见 references/knowledge-base.md）
## r1525A-1 · "撤下"不是删除：知识记录的生命周期变更要留原文与撤销权，且没有反撤下（全文见 references/knowledge-base.md）
## r1530B-2 · 删记忆不是撤销一条事实：两种血缘记录、按会话整条移除、忘掉后永久排除（全文见 references/knowledge-base.md）
## r1531B-3 · 容量淘汰的正确顺序是"先可恢复，再删"：活跃对象永不淘汰、快照失败就不删（全文见 references/knowledge-base.md）
## r1538B-3 · "加一个存储位置"不等于"有了备份"：它只是登记一个目的地，不排期（全文见 references/knowledge-base.md）
## r1539B-2 · "会话多久换一次"和"会话留多久"是两套独立配置，混着调只会一边生效（全文见 references/knowledge-base.md）
## r1540A-3 · 备份目的地要"显式初始化 + 五态诊断"：只配路径不 init 等于没建（全文见 references/knowledge-base.md）
## r1541B-2 · 配置迁移只在四个入口发生，普通读写一概不修：先备份成 .bak 链（全文见 references/knowledge-base.md）
## r1543C-3 · 预热快照只装"已提交内容"：凭据不入镜像、捕获要机器活够 45 分钟（全文见 references/knowledge-base.md）
## r1544A-2 · 状态迁移要先过"中间版本"，被归档的投递队列不是待发消息（全文见 references/knowledge-base.md）
## r1544B-3 · 中断的 provisioning 会留下"无人认领的机器（全文见 references/knowledge-base.md）
## r1545A-1 · 云端回传不是"同步目录"：三类边界 + 冲突保留网关版（全文见 references/knowledge-base.md）
## r1547B-3 · 删记忆删的是"来源会话"，不是"关于某人的事实（全文见 references/knowledge-base.md）
## r1548A-3 · 删完不归还空间：SQLite 归还要停机 compact，且（全文见 references/knowledge-base.md）
## r1550A-1 · 知识库配额按"操作次数"计，循环里的检索节点每轮都扣：批量导入前先算账（全文见 references/knowledge-base.md）
## r1551A-3 · 知识库有两把不同的尺子：文档数按"条"算、索引数据按"chunk（全文见 references/knowledge-base.md）
## r1551B-2 · 运行次数与请求频率是两把尺子：一次"运行"从请求到达就算，失败与测试都算（全文见 references/knowledge-base.md）
## r1553B-3 · 压缩数据库要先停服务并验证备份；只有三种只读模式能在运行中跑（全文见 references/knowledge-base.md）
## r1556A-2 · 库"坏了"要分三层判：没有证明≠损坏、准备中≠损坏、隔离库不许删（全文见 references/knowledge-base.md）
## r1566A-2 · "状态目录"是凭据而不是数据：明文令牌、网络盘 SQLite（全文见 references/knowledge-base.md）
## r1573A-4 · 迁移后的降级是"单向门"：备份不等于可回退，回退前须用新版 CLI（全文见 references/knowledge-base.md）
## r1574A-4 · 拿不到独占权就不许删、删身份必须连带清缓存令牌：破坏性动作的两条硬线（全文见 references/knowledge-base.md）
## r1575C-1 · 备份成功的判据是"提交树==准备快照"，不是命令退出码（全文见 references/knowledge-base.md）
## r1576A-1 · 备份还要过"可还原"这一关：指针不是内容，并发提交要重试不许覆盖（全文见 references/knowledge-base.md）
## r1577A-4 · 删除前置检查：目录"混装"就停手，预览与真执行必须同一套检查（全文见 references/knowledge-base.md）
## r1578A-3 · 后台维护不能被「永远有活」饿死：触发条件不能是"空闲"（全文见 references/knowledge-base.md）
## r1578B-1 · 破坏性批量操作的标识解析失败必须中止，不得回退到"默认对象"（全文见 references/knowledge-base.md）
## r1578C-2 · 批量操作卡住要能超时重试并回退到逐条处理，而不是整批失败（全文见 references/knowledge-base.md）
## r1579A-3 · 备份可排除"可重建的缓存"，但必须写清回填路径（全文见 references/knowledge-base.md）
## r1580A-5 索引身份绑权重指纹：同路径不等于同模型（全文见 references/knowledge-base.md）
## r1582A-5 · 阈值守卫按可逆性选形态：可逆的只告警，批量合法操作不许被“会缩太多”挡住（来源：docs.openclaw.ai/releases/2026.12.17.md（同上）；逐串命中 `Fixes the CLI refusing to remove many or all of an agent’s message routes because the configuration file would shrink too much` / `openclaw agents unbind can still log a size warning` / `Routes you did not select stay in place` / [#227157]；全文见 `references/knowledge-base.md` §r1582A-5，本行仅留路由）
## r1583A-1 · 删除的判据是“谁还在用”和“名字是否真匹配”，不是年龄；保护条款还带生效条件（来源：docs.openclaw.ai/releases/2026.12.14（Updates and Maintenance 段，38,366 B / 3,227 词，2026-12-24 r1583A 实拉）；逐串命中 `still uses`／`older custom logs`／`release that a node host`；全文见 references/knowledge-base.md §r1583A-1，本行仅留路由）
## r1583B-5 · 忙时被跳过的维护必须留补偿窗口：不能让“空闲才做”变成“永远不做”（来源：docs.openclaw.ai/releases/2026.12.11（Updates and Maintenance 段，活动 trace 清理被跳过条）；逐串命中 `repeatedly skipping cleanup`／`activity traces`／`when the disk is busy`；全文见 references/knowledge-base.md §r1583B-5，本行仅留路由）
## r1584A-4 · 备份/校验要区分“可重建产物”与“真实数据”：可重建的锁文件不该挡住备份（来源：docs.openclaw.ai/releases/2026.12.8（Updates and Maintenance 段，Windows EBUSY 备份条）；逐串命中 `EBUSY`／`regenerable`／`sqlite-maintenance.lock`；全文见 references/knowledge-base.md §r1584A-4，本行仅留路由）
## r1585A-5 · 恢复记录只列临时文件是“记录残缺”，不是“实体不存在”（全文见 references/knowledge-base.md）
## r1613A-3 · SQLite 大库瘦身：FTS5 contentless 去影子表 + 触发器同步 + 就绪后延迟建索引 + 大行不压二进制（全文见 `references/knowledge-base.md` §r1613A-3；提升层：工具／工作流）
