# 00 · DeepLearning.AI 每日学习规则（两方共学专用 SOP）

## ★★★ 最高法则：可复用方法必走技能化链（2026-12-30 用户定·永久·全体同守）

所有学习/复盘/调研所得方法只要能复用，一律遵循 **方法可以复用 → skill 化 → 本地化 skill → 同类组合成新 skill**，禁止只写笔记/日记/记忆或只留外部插件；入库前先查本地主库 + GitHub 同类（GH 找同类），无同类新建本地技能、功能重叠 >50%（2026-12-31 用户定，覆盖旧 60% 阈值）按 §0.7 整包合并双方独有点与触发词成一个新的更强技能并同轮删除被覆盖旧技能（删后四维查引用顺移），落主技能库 8 大类 + 13 模块 + AFSS v1.0（SKILL.md ≤24KB，过转介存活与重叠机检硬门）；重叠纯方法外部插件抽完独有点后一并停用，不可无损本地化的原生工具/账号桥/运行时引擎保留本体但其可复用方法仍须抽成 skill；安全合规底线与 §0.0 当期明确指令除外；Git 写入仍守 §0.23 learning_loop.py integrate 唯一集成闭环（不直写 main）。全文真身：主数据 AGENTS.md 顶部「最高法则：可复用方法必走技能化链」。


> 本规则是共学学习轮（**豆包 / WorkBuddy 两方同守、同一份本体**）每天做 DeepLearning.AI / waytoagi 学习时的**内容侧 SOP**。
> 入口纪律见 [`00_做前预读_共学三方纪律.md`](00_做前预读_共学三方纪律.md)（开工必读）；信源：deeplearning.ai + waytoagi + 用户投喂的 GitHub 仓库 / 项目主页（§十）。
> **与「共学三方纪律」的关系**：本规则管「学什么 / 怎么学」；`00_做前预读` 的 §3 / §3.5 / §4（判重、不落地判非清单、重叠 >60% 不写全文）管「流程纪律」。二者并行不冲突——去重 / 不重复产出以 `00_做前预读` 为准，本规则在其之上再加「学习侧」的具体做法。
> 目标**不是**「学完多少门课」，而是：在不重复学习前提下，让 AI / Agent / Skill 实战能力持续增加。

---

## 〇、每日学习闭环总纲（2026-12-28 用户强制 · 最高执行框架 · 优先于下文一切冲突旧口径）

> 用户原话：「把正确的留下，不完善的补充」「把你和豆包的每日学习改了，推送 GH 与本地，然后你们都知道」「少造模块，多证明增益」「主要学习薄弱点」。
> 执行细则对应 `AGENTS.md` §0.23（单源铁律）、`00_做前预读_共学三方纪律.md`、`_tools/learning_loop.py` 源码实现。下方 §零（GH 找同类）与 §十（GitHub 仓库固定一类）继续有效，但产出与写入一律服从本节闭环。

### 0.1 三引擎职责与 Git 唯一写入者
| 引擎 | 谁在跑 | 能做什么 | 绝对不能做 |
|---|---|---|---|
| **生产引擎**（Learning） | WorkBuddy 学习会话、豆包本地会话、豆包云端实例 | `precheck` / `heartbeat` / `problem` / `weakness` → 在基于 `origin/main` 的临时 worktree 改动 → `submit` 产出 `DRAFTED` 候选包；或云端推 `learn/cloud-*` 候选分支 | 直 commit/push `main`；主 checkout `git add -A` / `git pull --rebase`；自分配正式 `rXXXX`（只用 `prov-*`）；「共学两写」；直接改 D 盘 `module-memory` 或仓库 `module-memory/`；改 `.github/workflows/`、`.githooks/`、`_learning_manifest.json` 以外钩子路径 |
| **独立验收引擎**（Validation） | 独立 Python 子进程（`learning_loop.py validate`） | 在 `origin/main` 干净临时 worktree 跑 L1 证据 → L2 查重/problem → L3 git apply+仓库全门禁+py_compile → L4 行为测试/eval_suite → L5 回归安全，全过才给 `VALIDATED` 并快照 `validated_snapshot/` | 给无测试的 `behavior_rule` 发 `VALIDATED`；采信生产者自报「已测过」；把冲突自动选边覆盖远端 |
| **唯一写入集成引擎**（Integration） | **仅授权 Windows 本机**（`writer_identity.json` 的 `authorized_host == socket.gethostname()`） | `integrate`：集成锁内应用 `validated_snapshot` → 复核门禁 → 分配正式 `rXXXX` 并写 `memory/co-learn/<source_host对应side>/<日期>/<日期>_rXXXX_<主题>.md` → 精确 `git add --` → 单次非强推 `git push origin <sha>:refs/heads/main` + `git ls-remote` 核实 → 核实后落 D 盘模块记忆（先备份、幂等）并 FF 对齐干净主 checkout | 非授权机执行；`--force`/`-f`/`--force-with-lease`；脏主 checkout 上 rebase；push 失败后当场重试（守 `rules/06`，保留 `prepared_push` 待下周期幂等续推同一 `commit_sha`）；`dry-run` 写 D 盘真身 |

### 0.2 节奏、产出上限与合法零产出
- **触发节奏（2026-12-29 用户改）**：**取消固定钟表时刻窗口**，按时间间隔触发（`DEFAULT_INTERVAL_HOURS=2.5`，即 150 分钟，全天不设夜间关；WB 自动化 `070cce0c` 受调度器最低 1 小时粒度限制为 `FREQ=HOURLY;INTERVAL=3`，3h ≥ 2.5h 故每次触发均放行）。`precheck` 默认改为**间隔闸门**：距同 host 上次 `start` 不足 `2.5 小时 - 10 分钟容差` 返回 `SKIPPED_TOO_SOON`，否则 `GO`（slot 记 `interval-2.5h`）；心跳租约互斥与全局每日 DEPLOYED ≤3 不变。手动调试可用 `--ignore-window` 跳过间隔，或显式传 `--slots` 恢复旧固定窗口模式。
- **三层上限**：单 host 每日 ≤10 runs、≤10 提交知识点（`--max-runs-per-day 10` / `--max-insights-per-day 10` 已设为默认）；主库全局（WB + 豆包合计）每日 `DEPLOYED` ≤3 个知识点（`daily_deploy_limit=3`，**未随节奏放宽**）；**每轮/每候选严格 `insight_count == 1`**（>1 直接 `REJECTED_MULTI_INSIGHT`）。
- **去重与互斥**：`run_id` 幂等重入；`insight_id`/`patch_checksum` 多重幂等防重复入库；`precheck` 在 OS 文件锁临界区内原子完成检查+建租约，未关闭且未超 TTL（默认 40 分钟）的同 host 心跳租约使并发任务判 `SKIPPED_ALREADY_RUNNING`；非 manual slot 当日完成后重触发判 `SKIPPED_SLOT_ALREADY_DONE`；完成收尾跑 `heartbeat` 续租或 `finish-run` / `submit` 自动关租约。
- **合法零产出**：`no_actionable_insight` 是一等合法结论（`finish-run --outcome no_actionable_insight`）。没有真实问题、没有可核证据或全部判重时**必须零产出收尾**；不以产量、入库率或文件数考核学习方。

### 0.3 主要学习薄弱点（选题第一依据，替代「按主技能数机械刷最薄模块」）
先跑 `python _tools/learning_loop.py weakness --top-n 8`（实测脚本，可 `--sync` 把薄弱点写进问题池）与 `problem sync-sources` / `problem list`。选题严格按三梯队：
1. **梯队 1（最高优先）**：
   - **真实行为失败**：`_tools/eval/ledger` 中非饱和卷的拒判/失败（如 `_tools/eval/ledger` 中某 route 卷的 `regression`/`negative` 记录）、实际任务追踪出现 `regression`/`negative`。
   - **测量盲区**：考卷基线 `pass_rate ≥ 0.95`（当前如 `wb-skill-authoring` 正文卷基线 1.0 饱和）测不出任何改动差异——**先补能区分能力的 `context_mode=body_only` 独立挑战集或可执行测试**（先跑基线筛真实易错题 pass<0.8、独立 judge 判歧、sha256 确定性切 train/val/holdout），不在饱和卷硬改技能。
2. **梯队 2（高优先）**：`description` 承诺了某机制但正文没有对应可执行章节的「承诺断层」；已 `DEPLOYED` 长期未 `PROVEN` 的知识——优先在真实任务中调用并用 `track-usage` 积累证据，而不是再学新理论。
3. **梯队 3（有条件做）**：结构载体薄（主技能数 ≤3 的 `DI/AI/PDI/RI/MI`）——**仅当**其现有载体正文存在具体不可执行步骤、未覆盖分支或臃肿稀释触发时才改（允许正文去冗、合并同义段、补判定分支）；**禁止**再按「主技能数=1」隔轮交替给 `DI/AI/PDI` 已 95–153KB 的 `MEMORY.md` 追加第 200 条纯外部理论。
   - **为什么纠正「主技能数=1=最薄弱」**：实测 `DI/AI/PDI` 虽各只有 1 个主技能载体，但模块记忆已 95,610 / 145,111 / 153,306 B（243–248 条经验）；相反 `KI` 有 31 个技能但 `MEMORY.md` 仅 59,128 B（均摊 1.9KB/技能）。主技能数只反映载体集中度，不等于行为能力差；且饱和的正文卷证明大量理论堆砌**没有转化为可测的执行增益**。
   - **模块码辨读**：`OI` = 编排（Orchestration），截图/OCR 里的「喂」是 `OI` 被误识别（源文件写的是 `OI`）；`README.md` §二 计数 2026-12-28 已按实测修正为 126/126（`KI 31 / OI 22 / PI 12 / SI 12`）。一切以 SKILL.md `module:` 实测与 `module-memory/00_总索引.md` 为准。

### 0.4 问题池权重与优先级公式（权重是偏好，不是配额）
- **来源权重**：`eval_ledger`（评测账本失败）0.40 / `skill_gap_audit`（结构与规范审计缺口）0.30 / `task_feedback`（真实任务反馈）0.20 / `external_research`（外部研究）0.10。权重用于排序与打破平分，**严禁为凑满 40/30/20/10 配额编造任务或硬找外源**。
- **优先级公式**：`priority_score = (0.30*impact + 0.25*frequency + 0.20*evidence_strength + 0.15*gap_relevance + 0.10*verifiability) × 20`（各维 0–5 分）；薄弱点通过 `impact`/`gap_relevance` 与 `weakness_tier`（同分时小者 tier 优先）体现优先。

### 0.5 候选包规范与独立测试硬门
- `submit` 支持 `--manifest` + `--worktree`（自动导出 `git diff --binary base_sha`）或 `--patch`。**manifest JSON 放在 worktree 之外**，避免被打进 patch。
- 必填/关键字段：`run_id`、`insight_id`、`insight_count: 1`、`problem_id`（可空，填了则 L2 校验其存在于问题池）、`base_commit_sha`、`change_kind`（`behavior_rule | doc_only | reference_only | bugfix`）、`source_host`（`workbuddy` / `doubao-cloud` / `doubao-local`）、`title`、`evidence_refs`（http(s) URL 或存在的本地/仓库路径）、`evidence_text`（与 root_cause/summary 合计 ≥30 字，L1 硬检）、`test_command` 或 `eval_suite`、`claims_gain`（`doc_only`/`reference_only` 声明 `claims_gain=true` 会被如实降级不计跑分增益）。
- **`behavior_rule` 必带验证**：`test_command` 推荐 **JSON 数组 argv**（如 `["python", "-c", "..."]`，跨平台不经 shell 引号转义，在验收 worktree 根目录跑退出码 0 才算过；也可传字符串走 shell）；或 `eval_suite`（非 routing 目录，调 `rsi_eval.py promote` 同模型 dry-run 过门禁）。
- 通过后集成**只复制 `validated_snapshot/` 中验收过的文件快照**，不重新取生产者工作树（防测后篡改）；若基线 `origin/main` 已前进导致冲突 → `PENDING_CONFLICT` 保留原 `changes.patch` 待人工/下轮基于新基线重做。

### 0.6 云端豆包标准动作（GitHub MCP 推候选分支，零本地 push 凭据依赖）
1. 读 `memory/co-learn/doubao/00_做前预读_指针.md` §0.23 与执行令 `memory/co-learn/doubao/2026-12-28/2026-12-28_每日学习闭环与RSI改造_执行令.md`；首行回执 `DOUBAO-ACK-20261228 已读`。
2. 云端 VM `git fetch origin main`（只读），以 `origin/main` 为基点建临时 worktree（不往本地积压的脏 `main` merge/rebase），完成 1 个知识点的最小改动并写根部 `_learning_manifest.json`（内容与本地 submit manifest 同构，`_learning_manifest.json` 本身**绝不落入 `main`**，集成器 ingest 时会自动剔除）。
3. 用 GitHub MCP：`create_branch`（建 `learn/cloud-doubao-<时间戳>`）→ `push_files`（**`branch` 参数必填该 `learn/cloud-*` 分支**，一次 commit 推全部改动文件 + `_learning_manifest.json`）→ 可选 `create_pull_request`（`draft=True`），**绝不 merge 自己的 PR、绝不向 `main` 调 `create_or_update_file` 或 `push_files`、绝不创建/修改 `.github/workflows/`**。
4. Windows 集成端在三次调度或手动跑：`python _tools/learning_loop.py integrate --ingest-remote-branches --validate-pending --approve-by policy:wb-auto-daily-20261228 --push`（自动发现新 `learn/cloud-*` 及同分支新 tip → ingest 成 `DRAFTED` → 独立子进程 `validate` → 在全局每日 ≤3 上限内集成推 `main`）。

### 0.7 状态机、PROVEN 与历史资产纪律
- 状态机：`DISCOVERED → TRIAGED → DRAFTED → VALIDATED → APPROVED_TO_MERGE → DEPLOYED → PROVEN`；异常/旁路态：`REJECTED / NEEDS_EVIDENCE / PENDING_CONFLICT / ROLLED_BACK / DEPRECATED`（每次流转记 `state.json` history 与 `ledger.jsonl`）。
- `DEPLOYED` ≠ `PROVEN`：`PROVEN` 必须累计 **≥3 个不同 `task_id`** 的实际任务 `positive` 结果且 `regression_count == 0`（`track-usage` 记录，重复同 `task_id` 不重复计数）；`PROVEN` 后再出现 `regression` 退回 `DEPLOYED` 并打 `review_flag`。
- 7 天未被真实任务引用只打 `review_flag=True`（`review-stale`），**绝不自动删除**（低频高价值知识不因短期冷启动被误杀）。
- **历史资产先审计后动**（适用豆包云 VM 的 32 个本地提交 / 46 个 `auto-learn/*.patch` / 6 个落后提交）：先跑只读 `python _tools/learning_loop.py rescue-audit --repo <云VM仓库路径> --out <报告目录>`——自动产出 `--all` 全引用 bundle（`git bundle verify` 须 `is okay`）、refs 快照、未推 patch 副本、`ahead/behind` 与 `patch-id` 对账、revert 检测与 7 类 patch 分类（`UNIQUE/DUPLICATE/ALREADY_APPLIED/CONFLICT/STALE/INVALID/NEEDS_REVIEW`）。**严禁把 `ahead 提交数` 与 `patch 数` 直接相加**（重叠项会标 `in_ahead_commits`）；审计完成前**绝不 `git reset --hard`、绝不 `git clean`、绝不删 patch、绝不强推**。审计后 `UNIQUE` 资产用 `submit --patch` 走正常候选验收流程，绝不整包硬塞 `main`。**2026-12-28 实测闭环**：豆包云端积压（auto-learn 99 文件含 61 patch、repo1 ahead 47/behind 11）已只读审计打包 → Windows 校验 sha256 并归档到 GitHub `archive/cloud-doubao-backlog-20261228` → 云端 mv 进 `_archived_20261228/` 且 repo1 对齐 `origin/main`（0/0，11 个 backup-* 保留），未删一字。

### 0.8 RSI V2 与毕业硬里程碑（配合锐评「少造模块，多证明增益」）
- 全学习闭环**只新增 `_tools/learning_loop.py` 一个脚本**；RSI 只增强既有 `rsi_eval.py` / `rsi_loop.py`，不新建平行评测器或新学习技能壳。
- **V2 正文流程突变**：`--mutation-level V2` 改的是正文执行步骤/顺序、分支判据、前置参数校验、异常恢复与结果校验（禁改 `description`，偷改会被 `v2_constraint_failed` 拒）；`call_llm` 默认 `mutate_max_tokens=8000`（修推理模型在旧 1600 token 下 `finish_reason=length` 截断的假失败）。
- **routing 卷物理失明预检**：`spec.json` 含 `"mode": "routing"` 时模型看不到正文，V2 改动物理无效——`auto_mutate` 零 LLM 返回 `rejected_v2_on_routing_suite`、`evolve` 返回 `rc=9`、`rsi_loop.py` 零 LLM 返回 `stop_v2_routing_body_invisible`。V2 必须用正文可见卷（`"context_mode": "body_only"` 或 `"full_skill"`）+ 预校准挑战集 `--challenge-suite`。
- **统计与功效门禁（全部默认开启，不放宽）**：
  - 检验正名：二元配对下的 `exact_paired_p_value` = 在 `m = wins + losses` 个不一致对上的**精确双侧 McNemar / 符号检验**（数值等价于精确双侧配对置换检验）；要求 `p < alpha`、净增 ≥1、`lost=0`、无 error、同作答模型、同 `max_tokens`。
  - 新增报告：绝对/相对效应量 `effect_size`、Wilson 95% 置信区间 `confidence_interval`、多重比较校正 `--num-comparisons`（Bonferroni `adjusted_alpha`）与工具函数 `holm_reject`。
  - **功效预检 `min_holdout`**：在 `promote` / `evolve` / `rsi_loop.py` 中 **V2 缺省默认 `12`**（`--min-holdout` 不填即 `None` 时自动取 12；显式传 `--min-holdout 0` 可关闭；V1 默认 0），不足返回 **rc=7 `STOP_UNDERPOWERED_HOLDOUT`**（不跑模型、不消耗 holdout）。注：`lost=0` 且 `alpha=0.05` 精确双侧检验至少需 **6 个净胜不一致对**（`2*(1/2)^6 = 0.03125 < 0.05`）才可能在统计上通过；V2 想毕业，holdout 规模须按目标效应预估留足（常用 ≥12–24 题）。
  - **防刷卷 `strict_holdout`**：同一 `candidate_sha256` 重复跑 holdout 判 **rc=8 `BLOCKED_HOLDOUT_CANDIDATE_REUSE`**；每次 holdout 访问记 `holdout_access.jsonl`，每次实验结果记 `experiments.jsonl`（含 `mutation_operator`、`holdout_sha256`、`p_value`、`regression_count`、`gate_relaxed` 等）。
- **毕业硬里程碑（锐评原话落地）**：**「V2 连续完成至少 3 个相互独立的有效改进实验，每次都通过预先设计的独立评估，且不依靠更换题目或放宽门禁获得成功」**。由 `rsi_eval.v2_milestone_status()` 合并 `_tools/eval/ledger/experiments.jsonl` 与已提交 `_tools/eval/ledger/applications.jsonl` 的人审应用记录计算：只认 `APPLIED`（`--apply --approve-by` 精确字节发布，或人审应用记录合并出的 APPLIED；记录含核心字段 `candidate_sha256` / `applied_sha256` / `human_revision` / `applied_commit` 等，由 `record-application` 校验 `experiment_id`、40 位 hex commit 且该 commit 触及目标技能）连续 ≥3 条、未回滚、`regression_count=0`、`gate_relaxed=False`、时间戳合法且 **`holdout_sha256` 互不相同** 才报 `graduated=true`。`PROPOSED_PASS` 只是 dry-run 提案，对 applied 链中性（不清零也不累加），另计 `proposed_consecutive`，未进 applied 链的列在 `awaiting_apply`；同一 holdout 重复通过忽略且不清零；**静态/脚本编译失败 rc=2、val 不劣化失败 rc=3、功效不足 rc=7、同候选刷卷拦截 rc=8、holdout 拒判、回滚与坏时间戳都会真实写入 `experiments.jsonl` 并打断连续链**——防「pass-失败-pass-pass」被误算成连续通过。**历史与实测**：2026-12-28 三个不同 holdout 指纹连续 dry-run `PROPOSED_PASS`：`file-semantic-filing` v1.0.3 基线 0.6667→1.0 wins=8 p=0.00781；`caigou-procurement` v2.15.3 0.5→1.0 wins=12 p=0.00049；`local-file-dedup` v1.2.1 0.5→0.9583 wins=11 p=0.00098；均 num_comparisons=3（Bonferroni α=0.01667）、lost=0、gate_relaxed=False；三份候选经人工审查于 2026-12-28 13:31 以 commit `016003451889bad357ac0464a0dea508345f01c4`（r1637）落盘：filing 精确一致；dedup 人工删掉候选危险句「首选缺失则顺延到次优存在项」并收紧守卫；caigou 人工细化绿灯定义（后续隐私占位符脱敏不算应用差异）；三份候选均经 train/val 复验。此前失败记录 `V2-EXP2-git-repo-recovery`（基线 2 题截断判 incomplete 拒判）保留在账本未删、未换卷重刷，不计入 V2 pass。补记人审应用后 `v2_milestone_status()` 实测：`graduated=true`、`consecutive_independent_passes=3`、`proposed_consecutive=3`、`awaiting_apply=[]`；**禁止把「已毕业」夸写成「RSI 已自主进化成功」**（毕业只代表这 3 个技能正文卷上的受控增益成立）。
- **外部同类机制交叉印证（2026-12-28 GitHub 实拉）**：
  - `Zhang-Henry/CoEvoSkills`（COLM 2026，arXiv:2604.01687，`https://github.com/Zhang-Henry/CoEvoSkills`）：Skill Generator 与 Surrogate Verifier 分离（验证器独立构造可执行检查、不见受保护答案）；最终技能由全新 Agent 在 **Skill-only 模式**（只见任务与技能正文、不见演化背景对话）做独立迁移测试——对应本库 `body_only` 正文卷与独立进程 `validate` 设计。
  - `Steven011018/SkillProx`（arXiv:2608.07449，`https://github.com/Steven011018/SkillProx`）：近端正文梯度下降，Forward 严格硬精度增益且不回归才保留补丁，Backward 对可审计单元做 leave-one-out 效用审计并**收缩/删除低效单元（正文变短且过验证门才提交）**——印证「薄弱点优先做正文去冗与精准修补，而非无限堆理论」；本库执行时仍须满足既有 `retention_min`（默认 0.8 核心行保留率）与 `max_growth`（20%）静态闸，禁止借「精简」名义删光有效内容。

---

## 零、GH 找同类 = 所有学习的根本（2026-12-23 用户定·永久 · 两方共学同守）

任何找 / 搜 / 学 / 装技能或学习任务，**开工第一步**：除本地技能库与技能市场外，必须同时搜 GitHub 同类——自用仓库 `ph_c7411pvk7bcq/AI-Skills`（`gh search code` / repo 树）+ 外部同类 skill / agent / workflow。不先找同类就开做等于重复造轮子；本地与技能市场不是穷尽。与 §一「严格去重」并行：先找同类，再判重。

真身：`AGENTS.md`「★★ GH 找同类 = 所有学习的根本」/ `MEMORY.md` 五条不可降级铁律第 4 条 / 总线 `rules/universal.md` 红线 9。**配套止损**：同一任务连续失败 3 次即停，转 GH 找同类或重新思考根因，禁止盲目重试（`MEMORY.md` 铁律 5 / `AGENTS.md`「★★ 同一任务做错 3 次即停转向」/ 总线红线 10）。

---

## 一、最高优先级：严格去重（先于一切）

排当天内容前，**先查历史学习台账**（`memory/co-learn/*` 的「已学 / 已掌握 / 已实践 / 已沉淀」记录）。以下一律**不重排**：

- 已学过的课程 / 章节
- 已系统掌握的知识点
- 已做过相同或高度相似的实践
- 已沉淀进 Agent / Skill / WB 的能力
- 已验证过、无需再学的内容
- **仅换了课程名、核心知识已学过 → 仍算重复，跳过**

只有这 4 种情况可重学，且必须当场说明「为什么以前学过现在还值得学 / 新增了什么 / 和以前有何不同」：

1. 实践证明其实没掌握；2. 新课给了明显不同的新方法；3. 以前只懂概念现在要实战；4. 出现新问题需针对性补强。

否则**直接跳过**。

---

## 二、每天先做进度判断

先判九态：`已学过 / 已掌握 / 已实践 / 已沉淀 / 正在学 / 掌握薄弱 / 真正缺口 / 待学习 / 已跳过`。
流转：**历史已学 → 去重 → 排除低价值 → 找当前缺口 → 选当天「一个」最值得学的主题**。
**不机械按课程目录顺序**——可跳章节 / 跳课程 / 跨课程 / 直接进入实践。

---

## 三、重点方向（仅方向，非必学清单）

AI/LLM · Agent · Agent Workflow · Skill · MCP/Tools · Agent Routing · Memory · Agent Evaluation · LLM-as-a-Judge · Agent Trace / Observability · 自动化测试 · Agent Reliability · Agent Safety · 权限与风险控制 · Prompt / Context Engineering · AI 产品与商业应用。
每天仍按「实际缺口 + 历史记录」动态选，不贪多、不堆课。

---

## 四、每日优先级

`当前明显能力缺口` > `正在学主题的关键下一步` > `能直接解真实 Agent 问题的新知` > `能直接用于 WB/Skill 的新能力` > `重要进阶` > `补充知识`。
已掌握的 → 直接跳过。

---

## 五、以实践为主（时间配比）

陌生且重要 **50/50** · 熟悉主题 **20/80** · 默认 **30/70**（学习 / 实践）。别长时间只看课。

---

## 六、每日必须包含（只选一个主内容）

1. **今日最值得学**：课程 / 章节 / 学习时间 / 为什么今天学 / 与以前内容的区别。
2. **今天新增知识**：只提炼真正新增的；必须答「新增了什么 / 解决什么问题 / 为什么现在学」。
3. **核心知识**：可复用的 方法 / 规则 / 思维，不抄课程介绍。
4. **动手实践**：真实 Agent / Skill / Workflow / WB 场景里的真任务，不做无价值玩具 Demo。
5. **验收**：可执行的硬标准（例：完成 N 个真实任务 + 至少发现 1 个问题 + 解释原因 + 改方案 + 重跑 + 确认有效）；禁用「基本掌握 / 认真学习 / 理解即可」这类不可验标准。
6. **复盘**：今天真新增掌握了什么 / 哪个知识可用到 Agent·WB / 实践发现什么 / 什么值得沉淀 / 什么该跳过；结果进第二天判断。

---

## 七、与 WB / Agent 的结合（不盲目造 Skill）

新知识可用于 Agent / Skill / WB 时，**优先实践**：课程知识 → 实际问题 → 场景 → 实践 → 验收 → 判断是否沉淀。
**不因学到新知就新建 Skill**：先查「已有 Skill 是否已覆盖 / 已有规则是否覆盖 / 是否该合并 / 是否重复 / 是否有长期价值」，始终 **先复用 → 再合并 → 最后才新增**（与 rules/07 去复、技能库 `00_总目录` §7 入库门禁一致）。

---

## 八、历史台账维护

持续维护：`已学课程 / 已学章节 / 已掌握 / 已实践 / 已沉淀 / 薄弱 / 待学 / 已跳过`，每天学习后更新（落各自 `memory/co-learn/<工具名>/YYYY-MM-DD/` 地盘，文件名 `YYYY-MM-DD_主题.md`；分类与命名硬规矩见 `00_做前预读_共学三方纪律.md` §八、`AGENTS.md` §0.21，收尾跑 `python _tools/skill_gap_audit.py`）。
若以前学过但实践明显不会：不整门重学 → 定位薄弱点 → 只补那一点 → 立即实践验证。

---

## 九、输出格式（研究笔记模板 · 入库仍走 §〇 submit 候选）

> 注：当轮确有价值产出学习笔记时使用下方模板留档说明；它**不替代** `_learning_manifest.json` 候选包，也**不构成**「每天必须产出一篇笔记」的凑数义务——无可靠新增时按总纲记 `no_actionable_insight`。

```markdown
# 今日 AI 学习
## 1. 今日最值得学习
- 课程：- 章节：- 学习时间：- 为什么今天学：- 和以前内容的区别：
## 2. 今天新增知识
- …
## 3. 核心知识
- …
## 4. 动手实践
### 实践任务
（具体任务）
### 实践目标
（通过实践真正解决什么问题）
## 5. 验收
1. … 2. … 3. …
## 6. 复盘
1. 今天真正新增掌握了什么？ 2. 哪个知识可用于 Agent/WB？ 3. 实践发现了什么？ 4. 什么值得沉淀？ 5. 什么以后可跳过？
## 今日完成标准
新增知识 + 实际实践 + 可验证验收 + 复盘沉淀
```

---

## 十、GitHub 仓库（AI Agent / Skill 类开源项目）= 每日学习固定一类（2026-12-26 用户强制 · 两方同守）

> 用户原话：「按照规则学习 **这类 gh 仓库必须加入每日学习中**」；同日纠正：「我的意思是**这类 gh 仓库** 不是这类视频」，并给样例 **`hyperresearch.ai` / `github.com/jordan-gibbs/hyperresearch`**——「可以直接去这两处找源码和文档」。

用户投喂 GitHub 仓库链接（`github.com/...`）或项目主页（如 `hyperresearch.ai`）时，**不是一次性问答，必须按每日学习轮走完全流程**：

1. **实拉取料（两处都要去）**：GitHub 仓库的 README / docs / skills / src / CHANGELOG，加项目主页的说明文档——直接拉原文（GitHub API `contents` + base64 等），不靠二手转述、不靠视频口播。
2. **实拉证据表**：仓库元数据（owner/repo、stars、created_at / pushed_at、license、language、topics、HEAD sha）＋ README / docs 关键条款原文 ＋ 关键源码文件（path + sha 前 8 位），逐项写进留痕。
3. **判重**：按 §一 严格去重，全库 grep 关键串（重叠 >60% 不写全文，只留一行指向）。
4. **独点（2026-12-28 适配闭环 `insight_count=1`）**：实拉可列出 1–3 条候选独点（每条标「提升层 + 来源（文件 path + sha / 原文行）」），但**当轮 `submit` 入库只准挑最痛、最可验证的 1 条**（严格 `insight_count=1`）；其余独点写入 manifest `summary` 或问题池 `problem add` 作为 backlog，后续轮次重新 `precheck` 通过再学，禁止一轮打包多条塞进主库。
5. **落盘（走候选，不直写 main / 不直写 D 盘记忆）**：十三模块归类写 manifest `module`；模块经验写 manifest `module_memory_entries`（由唯一写入集成器在远端 push 核实后统一落 D 盘 `module-memory` 并同步仓库镜像）；**正式 `rXXXX` 与共学留痕文件由集成器统一生成**（生产者不写正式轮号、不自建 `co-learn` 双份文件）。
6. **收尾（走独立验收与集成器门禁）**：生产端只需在临时 worktree 跑 `python _tools/skill_gap_audit.py` 自查后 `learning_loop.py submit`；`validate` 自动跑 L1–L5 与仓库门禁（`skill_gap_audit` / `module_classify` / `verify_skill_index` / `two_layer_audit`），`integrate` 负责精确 `git add --`、单次非强推 push 与正式 `rXXXX` 留痕；`_toc/变更记录` 涉及规则结构变更时由当次基建/维护任务记录，学习候选不手改 `_toc`。
7. **不擅自装**：仓库给的 `pip install` / 插件 / skill 安装命令不因推荐就执行（插件本地化优先，见 `00_做前预读_共学三方纪律.md` §五）。

---

## 最重要规则

> 以前学过的别再排；以前掌握的别再讲基础；以前实践过的别再做同样 Demo。
> 只有出现**新知识 / 新问题 / 新应用场景 / 掌握不牢**，才重新进入学习。
