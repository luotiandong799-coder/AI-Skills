# wb-storage-audit — 知识库（下沉内容）

> SKILL.md 只保留执行决策级核心；本文件是清理所有权与存储审计的细则真身。
> 按需加载：先 Grep 定位关键词，再读对应节。

## r1211B-3 · 清理所有权按作用域：带状态目录/profile 只清本状态，共享缓存只有无作用域默认清理才可动（来源：OpenClaw 官方《2026.12.7》`https://docs.openclaw.ai/releases/2026.12.7` 420,647B，2026-12-10 r1211B 一手实拉；逐串命中 `Scoped Doctor runs now clean only legacy caches inside the selected state, while unscoped default runs keep cleaning the shared legacy cache` / `inspecting or deleting shared session archive read-cache files used by another installation on the same host` / `OPENCLAW_STATE_DIR` / `OPENCLAW_PROFILE`）

- **带作用域的清理只能清“本状态内”的东西**：用 `OPENCLAW_STATE_DIR` 或命名 `OPENCLAW_PROFILE` 跑 scoped Doctor 时，旧版本会去检查/删除同机另一套安装正在用的共享 session 归档 read-cache；修复后 scoped 跑只清所选状态内的 legacy cache，只有 unscoped 默认跑才继续清共享 legacy cache。
- **判据：清理权 = 作用域 × 所有权**：一个缓存目录可能被多套安装/多个 profile 共用。先问三件事——这次清理绑定哪个 state/profile、目标是否在它之内、目标是否被别的实例引用；三问答不全只能报告不能删。
- **不要把“默认清理”当“安全清理”**：unscoped 默认跑清共享缓存，是因为它假定自己管整机；一旦是“只修这一套”的 scoped 场景，沿用默认路径就会误删别人的在途数据。收窄作用域时，清理范围必须同步收窄。
- **与既有清理纪律的增量**：r1103B 管“文件是否可再生”，r981B 管“删了怎么留档”，本条管“这块地是不是归我清”——资格、事务、所有权三个独立门；缺所有权门，前两道全过也会删到别人的数据。
- **提升层**：工具（state/profile 作用域）/ 工作流（清理前所有权三问）/ 可复用 Skill（多实例同机清理）。触发词：scoped Doctor、共享 legacy cache、OPENCLAW_STATE_DIR、OPENCLAW_PROFILE、清理所有权、收窄作用域同步收窄清理范围。