# wb-workspace-architecture 细则下沉 · 知识库

## r1236C-1 · 浅克隆边界是共享的：链接工作树跟着基库一起浅；修浅只能在维护窗口里做，且未修完不能撤边界

来源：docs.openclaw.ai `concepts/managed-worktrees` 27,442 词，2026-12-11 r1236C 本轮实拉；逐串命中 `Linked worktrees share the base's shallow boundary.` / `Do not run git fetch or git pull with --depth, --shallow-since, or --shallow-exclude in a managed base or its linked worktrees.` / `Git has no repository setting that prevents an explicit depth fetch, so an already-running agent can still make the shared clone shallow until an operator repairs it.` / `The shallow boundary is removed only after complete history arrives, with Git's shallow lock held for the maintenance operation.`

- **一个基库一套历史边界**：所有链接工作树共享基库的浅边界——基库被弄浅，所有工作树跟着浅，工作树里“历史不全”不是它自己的问题。
- **禁止在受管基库/工作树里带深度拉取**：不要用 `--depth`、`--shallow-since`、`--shallow-exclude`；要某个 ref 就整取，blob 过滤器照样生效。
- **Git 拦不住**：没有仓库级设置能阻止显式深度拉取，所以“已经跑起来的 agent”仍可能把共享克隆弄浅，只能靠人工修。
- **修浅是维护窗口操作**：整史拉取可能耗时数分钟并一直持有 checkout 生命周期租约，失败会留浅（含认证失败）；只有完整历史到齐、且持有 Git shallow 锁时，才移除浅边界；上游本身是浅的，原边界保持不变。
- **落地口径**：工作区“历史不全”先看基库边界，不要在工作树里反复 fetch 补历史；要修就停下来做一次整史维护，不要边跑边补。
- **提升层**：工具（clone/worktree 配置）/ 工作流（维护窗口与租约）。触发词：shallow boundary、linked worktree、--depth、checkout lifecycle lease。
