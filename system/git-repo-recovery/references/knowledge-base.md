# 知识库（Knowledge Base）

## r1525C-1 · 迁移的六条硬规矩：先验证再改写、回执可追溯、新值优先、独立迁移不互相阻断而修复失败必须中止（来源：docs.openclaw.ai `cli/doctor/state-migrations`，2026-12-22 r1525C 实拉；逐串命中 `records a migration receipt` / `Existing SQLite values win` / `Independent migrations continue` / `Repair failures` / `Malformed sources are skipped` / `verified backup` / `.migrated.<sha256>.<unique-id>` / `Not imported` / `run its migrations first`）

- **★单源迁移四步固定**：校验源 → 写入并**回读验证**新格式 → 记一条迁移回执 → 归档或删除源。缺"回读验证"就等于把"写成功"当"写对了"。
- **★归档要带内容哈希和唯一 id**：命名 `<source>.migrated.<sha256>.<unique-id>`，事后能查出"是哪一次迁移把这份文件搬走的"。
- **★冲突时新值优先**：已存在的新格式值胜过旧的遗留值，迁移不覆盖更新过的东西。→ 判据：迁移脚本默认"旧值覆盖新值"是灾难，方向必须反过来。
- **★失败分级不是一刀切**：**独立迁移之间互不阻断**（一个源卡住，其余继续），但**修复失败必须中止整个流程**，不能降级成一条警告了事。
- **★畸形源跳过并告警，恢复原文只能来自"已验证的备份"**：不要就地猜编码或猜结构；重写敏感数据（凭证、会话行）前先做已验证备份并报出备份位置。
- **★明确"不导入"也是一种结果**：不迁移的源保留原文件，并指路"先去把它的迁移跑完"，而不是静默丢弃。
- **判重**：库内 `迁移回执` · `现有值优先` 均 0；与 §r1524C-1（删除验收）不同轴——那条管删，本条管搬。**提升层**：工作流（数据/技能库迁移流程）／可复用 Skill（迁移六问清单）。触发词：迁移、回执、现有值优先、畸形源、已验证备份、不导入。

## r1536C-2 · "提交丢了"多半是克隆形态的假象：共享克隆里 git 只看本地对象，浅克隆的 worktree 还会拒深度参数（来源：docs.openclaw.ai `tools/exec.md`，28,157 B，2026-12-22 r1536C 实拉；逐串命中 `OpenClaw adds a Git wrapper to the agent's PATH` / `It is not a security boundary` / `git cat-file -e/-t` / `git rev-parse --verify` / `git merge-base --is-ancestor` check only local objects / `git fetch origin <sha> --negotiation-tip=origin/main` / `git rev-parse --verify <sha>^{commit}` / `Put -- before paths and use a narrower path` / `Heavy commands in the same clone wait up to 30 seconds for each other` / `In clones with linked worktrees that share .git/shallow, git fetch and git pull refuse --depth, --deepen, --shallow-since, --shallow-exclude, --unshallow, and --update-shallow` / `Shared partial clones also refuse --no-filter` / `For a second checkout, use git worktree add` / `openclaw doctor --fix`）

- **★现象一："某个提交像是丢了"**：`git cat-file -e/-t`、`git rev-parse --verify`、`git merge-base --is-ancestor` **只检查本地对象**——partial clone 里远端有、本地没拉过的提交，这三个命令统统说"没有"，看起来像历史被改写。正确验法是**先按提示拉那一个对象**：`git fetch origin <sha> --negotiation-tip=origin/main`，再 `git rev-parse --verify <sha>^{commit}` 复核。→ 判据：**"查不到"要先分"本地没有这个对象"和"这个提交不存在"**，前者是拉取问题，不是历史问题。
- **★现象二：历史/嫌疑命令因"文件缺失"中断**：不是仓库坏了，是 path 过滤把对象裁掉了。加 `--` 再给**更窄的路径**，或用 `--since`、或给 `blame` 一个修订区间。→ 判据：**partial clone 下的路径查询要显式收窄**，别用全仓路径扫。
- **★现象三：命令"卡住"**：同一克隆里的重命令会**互相排队，最多等 30 秒**——不是死锁，是包装器在避免共享克隆被并发拖死。→ 判据：**共享克隆里的"慢"是排队语义**，重试只会加长队列。
- **★现象四：深度/浅克隆参数被拒**：在**共享 `.git/shallow` 的 linked worktree** 里，`git fetch`/`git pull` 会拒绝 `--depth`、`--deepen`、`--shallow-since`、`--shallow-exclude`、`--unshallow`、`--update-shallow`；**共享 partial clone 还会拒 `--no-filter`**。去掉这些参数再拉；要更老的历史跑 `openclaw doctor --fix`。→ 判据：**"参数被拒"是共享状态的结构限制，不是权限问题**。
- **★要第二个检出就用 `git worktree add`**，别在同一目录再 clone 一份——包装器明确说它**不是安全边界**，它的作用只是避免 partial clone 里的慢下载、并让共享克隆里的重命令排队。
- **与既有条分工**：`system/git-repo-recovery` 现有内容管 **`.git` 真损坏**（refs/pack 丢失、`not a git repository` 却有 `.git`）的取证与恢复；本条管 **`.git` 完好但"看起来丢了"** 的四类假象（重叠约 25%）。**提升层**：工具（`--negotiation-tip`、`--`、worktree）／工作流（"提交丢了"的四步分诊：先判本地有没有对象 → 再判路径过滤 → 再判排队 → 再判 shallow 参数）／可复用 Skill（把"查不到"拆成"没拉到 / 被裁掉 / 在排队 / 参数不合法"）。触发词：partial clone、commit seems missing、negotiation-tip、rev-parse --verify、merge-base --is-ancestor、--shallow-exclude 被拒、30 秒排队、git worktree add、共享克隆不是安全边界。
