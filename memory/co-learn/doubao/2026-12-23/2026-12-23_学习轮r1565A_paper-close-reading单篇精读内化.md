# r1565A · 单篇论文批判性精读补缺（Norman-Skill 核验 + GitHub 同类内化）

- 日期：2026-12-23｜轮号 `r1565A`（全库 md `r1565` 0 命中后选定）。来源：抖音「AI情报站」视频 `7722393069923994930`（短链 `https://v.douyin.com/rfVD_qKkXQ8/`）。
- 基线核对：`D:\AI技能仓库` 与 `ph_a8hhi6lj1nle\skills` 经 `git remote -v` 实测均为同一 GitHub 仓库 `ph_o64aruju5wpz/AI-Skills` 的本地克隆；`memory/memory.md` 字面路径不存在，模块基线改读 `module-memory/00_总索引.md` 与 `module-memory/KI/MEMORY.md`。本轮在 vm 用独立干净 worktree（base `7b734eba`）作业，避开 vm 主工作区并行轮未推送提交与 Windows 本地未提交改动。
- 四态查重：全库 `SKILL.md` 键组A（`paper[-_]reading` / `name: paper-close-reading` / `研究过程重建` / `批判性证据审查`）0 命中，键组B（`证据卡` / `claim-evidence` / 四模式组合）0 命中；`wb-hv-research` 描述指向 `paper-close-reading` 但全 git 历史从未有该目录实体，外部 `doubao-critical-reading-companion` 与 `paper-spine` 亦路由到未安装的单篇精读技能 → 判**新建补缺** `research/paper-close-reading` v1.0.0（`module: KI`，`modules: KI,VI`）。

## 落地与防重复要点

1. 许可与供应链：目标仓 `N-tongxue/norman-skill`（1233★）无 LICENSE，`norman-paper-reading` v1.4.0 只有 SKILL/README + 3 个闭源 exe，未下载未执行其二进制，只按公开 SKILL.md 方法思想原创改写。
2. 事实纠错：README 的「关闭 Fast mode」属于 `norman-fig2ppt`（图片矢量化），不是精读前提；精读规则是 speed 只改执行不改覆盖。
3. 4 个真独点：覆盖契约三元组（`ABSTRACT_ONLY_MODE_OVERFLOW` / `no_extension` / `coverage_note`）；D-卡理由三态溯源与反后视镜替代代价；C-卡四层分离 + 等效界值硬校验 + 未报告≠未做；A-卡缺口可追溯 + 双向判据 + `stop_or_drop_condition`，以及自研 `audit_reading.py` 修复 `lucas-paper-read` 的 `check_imgs.py` 断链漏检、`notes[0]` 只查首篇、远程子串洗白孤儿三缺陷（另修复其 `glob` 不排序与子目录名比对缺陷）。
4. 同类与跨模型剔除：ARIS（21.2k★）目录已实拉，但其跨模型审稿回路属用户明确剔除的多模型/路由方向，本轮不吸收未展开正文（已标未核实）。
5. 验证：纯标准库 `selftest_paper_reading.py` 23 组断言在 vm 输出 `SELFTEST_PAPER_READING OK (23 checks)`；三表、十三模块、pre-push KB 同步全部通过。D 盘实体 `KI\MEMORY.md` 已按同条目追加。
