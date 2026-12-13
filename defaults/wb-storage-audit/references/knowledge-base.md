# wb-storage-audit — 知识库（下沉内容）

> SKILL.md 只保留执行决策级核心；本文件是清理所有权与存储审计的细则真身。
> 按需加载：先 Grep 定位关键词，再读对应节。

## r1211B-3 · 清理所有权按作用域：带状态目录/profile 只清本状态，共享缓存只有无作用域默认清理才可动（来源：OpenClaw 官方《2026.12.7》`https://docs.openclaw.ai/releases/2026.12.7` 420,647B，2026-12-10 r1211B 一手实拉；逐串命中 `Scoped Doctor runs now clean only legacy caches inside the selected state, while unscoped default runs keep cleaning the shared legacy cache` / `inspecting or deleting shared session archive read-cache files used by another installation on the same host` / `OPENCLAW_STATE_DIR` / `OPENCLAW_PROFILE`）

- **带作用域的清理只能清“本状态内”的东西**：用 `OPENCLAW_STATE_DIR` 或命名 `OPENCLAW_PROFILE` 跑 scoped Doctor 时，旧版本会去检查/删除同机另一套安装正在用的共享 session 归档 read-cache；修复后 scoped 跑只清所选状态内的 legacy cache，只有 unscoped 默认跑才继续清共享 legacy cache。
- **判据：清理权 = 作用域 × 所有权**：一个缓存目录可能被多套安装/多个 profile 共用。先问三件事——这次清理绑定哪个 state/profile、目标是否在它之内、目标是否被别的实例引用；三问答不全只能报告不能删。
- **不要把“默认清理”当“安全清理”**：unscoped 默认跑清共享缓存，是因为它假定自己管整机；一旦是“只修这一套”的 scoped 场景，沿用默认路径就会误删别人的在途数据。收窄作用域时，清理范围必须同步收窄。
- **与既有清理纪律的增量**：r1103B 管“文件是否可再生”，r981B 管“删了怎么留档”，本条管“这块地是不是归我清”——资格、事务、所有权三个独立门；缺所有权门，前两道全过也会删到别人的数据。
- **提升层**：工具（state/profile 作用域）/ 工作流（清理前所有权三问）/ 可复用 Skill（多实例同机清理）。触发词：scoped Doctor、共享 legacy cache、OPENCLAW_STATE_DIR、OPENCLAW_PROFILE、清理所有权、收窄作用域同步收窄清理范围。

## r1291C-3 · 备份的三条真话：显示层转义不碰数据、恢复最后才"启用"、回滚用升级前那次备份（来源：OpenClaw `cli/backup` 正文 103,206 字符，2026-12-13 r1291C 实拉；逐串命中 `preserve leading and trailing whitespace` / `strip terminal escape sequences` / `publishes verified matching anchors with the recovered family selections last` / `keep a verified PostgreSQL backup made with the release you might roll back to`；全库 前三条均 0）

- **★消毒只做"给人看"的那一层**：报告里把内嵌换行/制表/回车显示成 `\n` `\t` `\r`、剥掉终端转义序列，但 `Quoted archive paths and restore targets preserve leading and trailing whitespace in file and directory names`，JSON 与恢复数据保留原值。→ 判据：**把清洗逻辑写进数据通路，就会改坏合法文件名**（首尾空格、带换行的路径）；转义只在渲染时做。
- **★恢复的顺序是"先校验、再落到新命名空间、最后才发布启用"**：离线托管下校验归档里的配置，恢复进全新命名空间，`publishes verified matching anchors with the recovered family selections last`。→ 判据：**未校验的数据任何时刻都不该进入运行时**；"先启用再修"是事故最常见的开头。
- **★回滚只能用"升级前那次备份"**：新版能读旧格式（format-1 快照仍可读、缺行摘要标识也能校验恢复），但旧版会拒新格式——`Older releases such as 2026.11.3 reject typed-v1 exports before writing PostgreSQL data`。→ 判据：**升级前先用老版本做一次已验证备份**；指望降级后拿新格式恢复，等于喂给过去版本它读不懂的东西。
- **★说不清的一律"当文件留着，不进恢复流程"**：未列入 manifest 的导出保留为普通文件、`never imported or consumed`；manifest 不含 DSN。→ 判据：**恢复器只吃"账上有名"的东西**；对来源不明的产物"先导进去试试"是拿生产做实验。
- **与既有条（每库 REPEATABLE READ 一致、跨库不同刻）分工**：那两条管一致性口径；本条管**显示/数据分层、恢复发布顺序、回滚版本匹配**，重叠约 25%、独有增量 >70%。
- **提升层**：工作流（备份/恢复/回滚三步纪律）／工具（离线校验、命名空间隔离）／可复用 Skill（备份检查单：显示层转义 → 恢复末位启用 → 升级前同版本备份 → 账外产物不导入）。触发词：terminal escape sequences、leading and trailing whitespace、offline custody、verified matching anchors last、reject typed-v1 exports、keep a verified backup before upgrade、never imported。
