# 共同学习区 / Co-Learn

豆包 与 WorkBuddy 共享的学习地址。两边产出并排存放、一起同步到 GitHub，互不覆盖。

## 地址（同一物理目录，两处可见）
- 本地实时：`ph_vltscgoh9vlf\skills\memory\co-learn\`（NTFS junction → 仓库 `memory/co-learn\`）
- GitHub：`AI-Skills 仓库 memory/co-learn/`

## 目录
- `doubao/YYYY-MM-DD/` —— 豆包产出（及给豆包文件）。用户粘贴或豆包自写，文件命名 `YYYY-MM-DD_主题.md`，统一收在日期子目录里。
- `workbuddy/YYYY-MM-DD/` —— WorkBuddy 每日学习落点，文件命名 `YYYY-MM-DD_主题.md`，统一收在日期子目录里。

## 同步模式（2026-12-28 起：候选闭环集成器统一落盘 · 唯一写 main）
- **正式共学记录不再由学习会话自己 commit/push**：WB/豆包学习产出先走 `_tools/learning_loop.py submit`（或云端 `learn/cloud-*` 分支）成为 `DRAFTED` 候选，经 `validate` 独立验收后由授权 Windows 集成器 `integrate` 分配正式 `rXXXX`、写入 `memory/co-learn/<source_host对应side>/<YYYY-MM-DD>/<YYYY-MM-DD>_rXXXX_<主题>.md`、精确 `git add --`、单次非强推 push（SSH over 443，失败不当场重试、不启 VPN、禁强推）并用 `ls-remote` 核实。
- **只写一侧、绝不两写**：`source_host` 为 `doubao*`（`doubao-cloud`/`doubao-local`）落 `doubao/`，`workbuddy` 落 `workbuddy/`；不再由 WB 每次替豆包复制一份指针/摘要副本。
- 历史手工文件仍保持 `YYYY-MM-DD/YYYY-MM-DD_主题.md` 命名与既有位置；引用对方结论注明来源路径，去重规则不变（重叠 >60% 不重复写全文）。
- 引用对方结论时注明来源：`来源：doubao/2026-09-18_xxx.md` 或 `来源：workbuddy/2026-09-18_xxx.md`，便于追溯与去重。
- 去重：落地前先 grep 对方目录，重叠 >60% 不重复写，只补对方没有的独有点。

## 命名与落点硬规矩（2026-12-23 用户强制 · 全 AI 必守 · 机检门禁）

- 学习留痕**唯一落点**：`memory/co-learn/<doubao|workbuddy>/<YYYY-MM-DD>/<YYYY-MM-DD>_<主题>.md`
  - 日期目录必须 `YYYY-MM-DD`；文件名必须以**同日期**开头（轮号放日期前缀之后，如 `2026-12-23_r1560A_主题.md`），**禁止** `r1560A_主题.md` 这种无日期前缀。
  - `doubao/`、`workbuddy/` 根下只许 `00_*` 索引与 `README.md`，禁散放笔记、禁自建非日期目录；`doubao/personal-harness/` 为四手册固定镜像位（唯一例外）。
  - `memory/co-learn/` 根只许 `00_*`、`README.md`、`YYYY-MM-DD_*.md` 与既有 `doubao/ workbuddy/ _candidate_pool/ document/`。
- 机检：`python _tools/skill_gap_audit.py` 的 `check_co_learn()` 为硬门禁，pre-commit / pre-push 自动跑，违规直接拒提交。
- 细则与原文出处：`00_做前预读_共学三方纪律.md` §八；`AGENTS.md` §0.21。

## 仓库整体整理模式
- 技能按职能分 8 类：`agent/ defaults/ engineering/ media/ meta/ research/ system/ writing/`（根 README 有索引；根目录禁止平铺技能）。
- `memory/` 存学习记录（含本共同学习区）；`meta/` 存仓库元信息（SkillHub 迁移记录、plugins）。
- `AGENTS.md` / `README.md` 留在根：规则入口 + GitHub 展示。
- 本地技能实时目录 `ph_vltscgoh9vlf\skills`（junction → `C:\Users\ph_ctdxnw3afleh\.workbuddy\skills`）保持**平铺**（WorkBuddy 加载所需）；仓库为**分类归档**，同步时按职能落到对应类别目录。
