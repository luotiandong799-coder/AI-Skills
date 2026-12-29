# r1646 · Orchestrator 调度架构研究（只作 RSI 参考 · 不移植 · 必须适配本机）

- 日期：2026-12-29｜来源：WorkBuddy｜类型：external_research（只研究，未改任何代码）
- 报告全文：<WB_WORKSPACE>/orchestrator_research.md（当日工作区）（正文 + 附录 A 补搜 + 附录 B 复核）
- 用户定调（16:08）：**所有关于 RSI 的都只是当作 RSI 的调度架构参考，我的 RSI 必须适应我自己的电脑——这是根本。**

## 一、四仓库核验（全部真实存在）

| 仓库 | Star | 语言 | 判定 |
|---|---|---|---|
| OrchestratorInc/agent-orchestrator | **16,287** | TypeScript + Go | ✅ 唯一有工程纵深、活跃（当日在推） |
| this-rs/project-orchestrator | 142 | Rust | 功能属实但小众 |
| yashasviudayan-py/the-orchestrator | 3 | Python | 演示级，不投入 |
| MdAhbab/OrchestratorCLI | 3 | TypeScript | 演示级，不投入 |

## 二、Orchestrator 调度架构（深挖 docs/architecture.md + backend/internal）

- **OBSERVE → UPDATE → DERIVE**：持久化的会话事实只有 activity_state / is_terminated / hibernated_at / session_mode+generation / PR 事实；展示状态 working/needs_input/ci_failed/mergeable **永不入库**，读取时现算。
- **generation fencing**：`UpdateSessionFromActivitySignal(rec, expectedRevision)` 窄写带版本期望，过期写入返回 false 丢弃。
- **CDC**：SQLite 触发器 → change_log → CDC Poller → Broadcaster → SSE；前端不轮询库。
- **review run 独立生命周期**（`review/run_lifecycle.go`）：LaunchTimeout 2m / FirstActivityWindow 2m / IdleGrace 60s / MaxDuration 60m / CancelTimeout 30s / SuspendGap 1m；**机器睡眠的时间不计入任何时限**；`force_stop.go` 拆除前先抓整棵进程树（pid+启动时间防复用）。
- **autoreview**（`autoreview/coordinator.go`）：每次评估带结果与**原因码**（no_pr / review_running / already_approved / changes_requested_same_sha / missing_reviewer_harness / planner_ineligible / trigger_failed）；`policyFingerprint` 状态没变不重复触发；`idleThreshold=1min`；`AutoReviewFailedRetryLimit=3`（`domain/review.go:363`）。
- **plan 5 态收敛**（`review/planner.go`）：needs_review / running / up_to_date / changes_requested / ineligible；草稿不自动评审；**失败/取消的评审不算通过**。
- **ReviewerHarness 与 AgentHarness 是两套独立词汇表**（`domain/reviewerharness.go`）：只做 review 的工具不能当 worker，worker 也不自动成 reviewer。
- **boot pass**：daemon 重启后第一轮 reaper 把上一代残留中间态 run 标 `failed: daemon_restarted` 并清理 reviewer。
- **attention 租约**：桌面端 30s 续租、TTL 75s 上限 2min，崩溃/断网自愈。
- 其他：分支两段式 `orchestrator/<session-id>/root` → `orchestrator/<slug>/root`（slug ≤24 字符）；TUI↔Chat 热切换以 session 行为提交点、失败 CAS 回滚；多 PR 完成规则（无 open 且至少 1 merged 才终止）。

## 三、Project Orchestrator（只借指标思想，不引图数据库）

- Rust 1.75+ / Neo4j / Meilisearch / Tree-sitter / NATS / MCP 33 工具；依赖 Docker。
- `homeostasis.rs` 纯算术温控器：synapse_health>3.0 → 衰减 0.02、剪枝阈值 0.15；<0.2 → 补连；note_density>2.5 → 新笔记能量 0.5；**每周期最多 2 个纠偏动作**；无 LLM 调用。
- 5 比率 + pain_score(0–1, <0.3 健康, >0.6 动作)：note_density 0.3–2.0 / decision_coverage 10–80% / synapse_health 0.2–3.0 / churn_balance 30–100% / scar_load 0–15%。
- `neurons/` 突触加权与遗忘、`reflex/` 伤疤（失败负强化）与情景召回、`episodes/` 蒸馏、`epistemic/` 认知修订。

## 四、补搜 RSI 本体项目（上一轮遗漏，已更正"都不是 RSI 系统"只对原四个成立）

| 项目 | Star | 本机可用性 |
|---|---|---|
| **NousResearch/hermes-agent-self-evolution** | 6,167 | ✅ 纯 Python 3.10+ / MIT / 当日推送 / Windows 支持 —— 与本机 `learning_loop.py + rsi_eval.py` **同构度最高** |
| Human-Agent-Society/reef | 7,626 | ⚠️ 权重路径需 2 GPU + Docker，本机 15.7GB 无 GPU 不可行；harness 优化路径只借思路 |
| jennyzzt/dgm | 2,654 | 自改代码+benchmark 实证；已停更 |
| Nexting-ai/nexting | 2,323 | 调度器（配额路由/交叉评审 diff/手机审批），平台限 macOS/Linux |
| Gen-Verse/RSI-Anything | 1,283 | 论文向 |
| facebookresearch/HyperAgents | 3,017 | 研究向 |

hermes 的验证门（值得抄的 4 件）：
1. **四臂 edit-effect**：`before`（现文）/ `edit`（改后）/ **`noop`（现文+等量无关改动）** / `reject`（不采纳）；区分"这次编辑有效" vs "任何改动都涨分"；含 `retire` 与 `preserve` 成对案例、terms 泄题词检测。
2. **预注册 commitment + `--prior` 拒绝复用**：先冻结计划+哈希，`--prior old-plan old-rows` 拒绝重跑已看过结果的 case/cluster。
3. **budget-quality 美元门**：候选每解题成本降幅 ≥ min_saving_pct（家族中位数+精确单侧界）、更差家族比例上界 ≤ max_loss_points；零价收据直接拒，不视为免费。
4. **paired-gain 的缺失值诚实界**：`[A−B−b, A+a−B]`，不可评分按最差值计入不作缺失丢弃。

## 五、本机实测（只读，未改任何数据）

- 硬件：20 逻辑核 / 15.7 GB / Windows 11 / 无 Go / 无 Docker / node 22 / python 3.13 / git / **psutil 7.2.2 已装**（可用 `create_time()` 防 pid 复用，不必调 Win32 API）。
- RSI 真身：`<WB_DATA>/learning-loop/`（**不是** `主数据/learning-loop`）；`active_leases` 3 个文件**全部 `closed:true` 且有 closed_at**，无泄漏租约。
- 台账：`runs.jsonl` 12 行 / `ledger.jsonl` 46 / `usage_ledger.jsonl` 4；`eval/ledger/`：`experiments.jsonl` 5 / `loop_runs.jsonl` 12 / `applications.jsonl` 3 / `holdout_access.jsonl` 5；`candidates/` 9 个。
- **本机已有**（此前误判为缺，已更正）：`protected_tasks.json`（3 条，schema v1）+ `swap_runner.py` 的 `protected_tasks_sha256/protected_ok` 校验；`rsi_eval.audit_suite` 的 `cross-split leak sim>=0.78`；`holdout_access.jsonl` 台账。
- **本机真缺 4 样**：① noop 安慰剂臂；② 预注册 commitment / `--prior` 拒绝复用；③ edit-effect 探针；④ 美元成本硬门（只有 token 比 `candidate_to_baseline_ratio`）。
- **Windows 计划任务里没有 RSI 入口**（只有 `WB_ProxyDeadGuard`、`WB_CleanRestartWorkBuddy`）→ RSI 靠 WorkBuddy automation（`<REPO>/.workbuddy/memory/automations/` 3 条）驱动，不是 OS 级定时。
- **发现一处断链**：`runs.jsonl` 第 12 行 `submitted` 的 `run_id=...f94f`，文件里无对应 `start` 行（仅 `...f94e` 有 start）；候选 `cand-20261229-4a1de5dff6` 的 `state.run_id` 也是 f94f 且已是 PROVEN（3/3/0）。疑似当时手工 `submit --run-id` 抄错末位或补录未开租约。**未改数据**；建议 submit/ingest 侧校验 run_id 必须在 runs.jsonl 有 start 行，fail-closed。

## 六、可借鉴 5 条（脱离原技术栈）

| # | 机制 | 本机落点 |
|---|---|---|
| 1 | 持久事实 + 派生状态（状态现算） | 只追加事件，展示状态读取时算 |
| 2 | 原因码必填 + 指纹去重 | 套 `validate_candidate`：同候选同配置不重复评审 |
| 3 | 分阶段硬超时 + SuspendGap 休眠豁免 + 强杀前抓进程树（psutil） | 现有 lease/heartbeat 扩阶段超时 |
| 4 | 重启 boot pass 结算残留 | `active_leases` 未关闭租约结算 `failed: daemon_restarted` |
| 5 | 纯算术温控 + 每周期 ≤2 动作 + pain_score | 新独立函数，不碰核心，不调 LLM |

**明确不做**：不装 Go、不装 Docker、不引 Neo4j/Meilisearch、不搬 Rust 代码。

## 七、建议优先级（待用户拍板，尚未动手）

| 优先级 | 动作 |
|---|---|
| P0 | ① 评估指纹去重；② 分阶段超时 + SuspendGap 豁免 |
| P1 | ③ boot pass；④ `--prior` 拒绝复用（用现成 `holdout_access.jsonl` sha 台账）；⑤ pain_score 纯算术自愈 |
| P2 | ⑥ noop 安慰剂臂；⑦ edit-effect 探针；⑧ 美元成本硬门；⑨ submit 侧 run_id 校验 |

## 独有点（提升层）
| 轮 | 文件(落点) | 版本 | 独有点 |
|---|---|---|---|
| r1646 | `memory/co-learn/workbuddy/2026-12-29/2026-12-29_r1646_Orchestrator调度架构研究与hermes对比_给豆包与DSH.md` | 新建 | Go daemon 调度范式 5 条 + hermes 验证门 4 件（noop 臂/commitment+prior/budget-quality/缺失值诚实界）+ 本机实测 4 缺 + run_id 断链 |
