# 2026-12-19 GitHub 仓库侧十三模块分类镜像（module-memory 入仓）

## 起因

用户先问「给我的 gh 仓库也这样整理了吗」→ 答：仓库侧只同步了 `00_总目录_所有AI入口.md` §3.6 表，13 个模块的 `MEMORY.md` 与 `00_总索引.md` 实体只在本地 D 盘、未纳入 git；用户随即指令「把 gh 仓库的也按照这样分类」。

## 做法（仓库侧，不改 8 类物理归档）

1. **镜像入仓** `module-memory/`（仓库根目录）：
   - `00_总索引.md`（与 `ph_ze8seobdxqsu\ph_56mnvqocqnzz\module-memory\00_总索引.md` 逐字节一致）
   - 13 个模块 `MEMORY.md`（TI DI EI VI RI MI KI CI OI PI SI AI PDI）+ `KI/daily/2026-11-20.md`
   - `README.md`（说明：GitHub 侧为只读镜像、本地 D 盘为实体、同步命令与口径）
   - `00_技能分类总表.md`（**自动生成**：① 13 模块主分类 ② 次模块跨模块索引 ③ 未纳入十三模块的 30 个技能清单）
2. **新增工具** `_tools/module_classify.py`（纯标准库）：
   - 扫 8 类目录全部 `SKILL.md` 的 `module:` / `modules:` / `version:`
   - `--fix` 重生成 `module-memory/00_技能分类总表.md`；`--check` 对账（总表是否最新 + `00_总索引.md` 13 行主技能数是否等于盘面实测）；`--mirror <源目录>` 从本地真身镜像到仓库再重生成
3. **计数刷新**：盘面实测全库 136 个 SKILL.md、十三模块主标签 106 个（TI6/DI1/EI16/VI7/RI3/MI3/KI22/CI4/OI20/PI10/SI12/AI1/PDI1），未标 21 + 旧标签 9 = 30。D 盘 `00_总索引.md` KI 21→22、口径行 105/135→106/136；仓库 `00_总目录_所有AI入口.md` §3.6 同步改 KI22/106/136 并加 `module-memory/` 指针；根 `README.md` 加「十三模块逻辑分类」段。
4. **校验**：`module_classify.py --check` OK；`verify_skill_index.py` 全绿（136/136，三表一致）；`audit_skill_budget.py` / `skill_gap_audit.py --full` 通过（未新增 SKILL.md）。
5. **同步**：本地 Windows `ph_ze8seobdxqsu\skills` commit（只显式 add 本任务 4 个路径，不扫并发任务的 `media/visio-image-rebuilder/`）→ push origin main → 云主机 `git fetch && git merge --ff-only origin/main` 同基。

## 注

- `module-memory/` 不含 SKILL.md，`verify_skill_index.py` 的「8 类之外游离」不会误报。
- 敏感扫描：无手机号/邮箱/身份证/密钥命中；`26719` 路径与 WorkBuddy UUID 仓库原本已公开出现，未新增暴露面。
- 以后新增/改标签/写新经验后：本地 `python _tools/module_classify.py --mirror <D盘源> && python _tools/module_classify.py --check` → commit → push。