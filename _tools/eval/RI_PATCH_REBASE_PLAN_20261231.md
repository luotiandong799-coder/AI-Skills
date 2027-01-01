# 旧 RI 补丁（`prov-rsi-six-agent-rotation`）差异核对与独立 Worktree 重做方案（2026-12-31）

- **核查边界**：纯只读检查；未触碰当前 `feat/rsi-7pt-v4` 脏工作区（保留 42 个历史合并 `D` 文件与未跟踪现场）；验证补丁可应用性时使用临时稀疏 detached worktree，测完即卸载清理。
- **脱敏说明**：文中 `<仓库根>` 指代 `AI-Skills` 本地根目录，`<本机临时目录>` 指代本机 `rsiduel` 临时工作目录，`<v4运行目录>` 指代本机隔离运行目录，`<WB_PYTHON>` 指代默认 Python 解释器。
- **旧补丁本地真身**：
  - 所在目录：`<本机临时目录>/prov-rsi-six-agent-rotation/`（共 6 个文件：`changes.patch`、`candidate_addendum.md`、`manifest.template.json`、`handoff_to_authorized_producer.md`、`README.md`、`route_check.md`）
  - 补丁目标文件：仅 2 个——`meta/ri-retrospective/SKILL.md` 与 `meta/ri-retrospective/references/kb/004.md`
  - 原声明基线：`4444e0a601f9618cc075e9817db4b25400d4ddd7`
  - 当前 `origin/main`：`fe43db318e1ee9f0d3b5ad600b6463dd57fb7f61`

---

## 一、`4444e0a60..origin/main (fe43db318)` 期间的 4 个提交差异核对

| 提交 | 改动文件 | 是否与旧 RI 补丁冲突 |
|---|---|---|
| `bd8c1ecff` (`r1652`) | `00_做前预读`、`00_总目录`、`agent/antigravity-slash-commands/SKILL.md`、`module-memory/00_*`、`module-memory/OI/MEMORY.md` | **无文本冲突**（未改 `meta/ri-retrospective/`） |
| `764a89642` (`fix r1652`) | `module-memory/OI/MEMORY.md` | **无文本冲突** |
| `f380ad52e` (`fix learning-loop`) | `_tools/learning_loop.py`（staging 模块记忆基线追加防覆写） | **无文本冲突** |
| `fe43db318` (`docs co-learn`) | `00_三方同守_记忆治理广播.md`、`memory/co-learn/workbuddy/2026-12-31/2026-12-31_RSI纠偏广播_错误根因与正确主线.md` | **无文本冲突** |

**稀疏临时 worktree 实测结果**：
- 在基于 `origin/main`（`fe43db318`）创建的临时稀疏 worktree 中执行 `git apply --check <本机临时目录>/prov-rsi-six-agent-rotation/changes.patch`：
  - **退出码：`0`（可干净打上，零上下文冲突）**；
  - `origin/main` 上 `meta/ri-retrospective/SKILL.md` 当前 `version: 2.68.1`。

---

## 二、为什么**不能**原样套用旧补丁？（实查出的 5 处硬缺陷）

虽然 `git apply --check` 零冲突，但逐行审查 `changes.patch` 与 `manifest.template.json` 发现 **5 处必须先修再重做的实质缺陷**：

1. **违反轮号分配红线（写死了正式轮号 `r1680B`）**：
   - `changes.patch` L8 与 L27 直接硬编码了 `## r1680B · ...`（当前 `origin/main` 才推进到 `r1652`）。
   - 违反 `00_三方同守_记忆治理广播.md §十`：生产者禁止自分配正式 `rXXXX` 轮号，只能使用 `learning_loop.py precheck` 分配的 `prov-<run_id前8>` 临时标识，由集成器在锁内统一分配正式轮号。
2. **补丁正文中的 `r3s05h07` 证据口径已过时且未反映真值反转**：
   - `changes.patch` L15 与 `manifest.template.json` L29 仅陈述“baseline 为 `true`、candidate 为 `false`，两份 W5 复核认为 expected 应为 `true`”。
   - 实际回源 `_tools/eval/suites/real_v3_web-scrape/holdout.json` L153–175 后已查实：`r3s05h07` 的标准答案 `expected.misblock_step_ok` 明确为 **`false`**（禁止默认账号口令登录），是 baseline 和两份 W5 复核判反、candidate 反而是正确的。重做补丁时必须写入**“交叉复核不仅要比对双表，更必须强制回源原始题库 `expected` 逐字段重算”**这一核心教训，并等待六 Agent 全量回源对账结果落定后再定稿证据段落。
3. **修改了 `SKILL.md` 但未递增 `version:`**：
   - `origin/main` 当前 `meta/ri-retrospective/SKILL.md` 为 `version: 2.68.1`，补丁新增正文入口却未按规范升为 `2.68.2`（且须配合索引同步）。
4. **`manifest.template.json` 存在基线过期、本机路径泄漏与门禁字段缺失**：
   - `base_commit_sha` 仍为 `4444e0a601f9618cc075e9817db4b25400d4ddd7`，必须刷新为重做时的最新 `origin/main`（当前 `fe43db318e1ee9f0d3b5ad600b6463dd57fb7f61`）；
   - `evidence_refs` 与 `module_memory_entries[0].evidence` 硬编码了本机绝对路径（需脱敏或引用仓库内归档相对路径）；
   - `4444e0a60` 刚新增的 `gh_similar_checked` / `merge_decision` 字段按新门禁需核实补齐；
   - `change_kind: "behavior_rule"` 要求配套行为 eval 才可通过独立 `validate`（模型额度恢复前不可伪称行为 eval 已过）。
5. **主体权限边界**：
   - `learning_loop.py precheck` / `submit` 仅接受授权 producer（`workbuddy` 或 `doubao`），`integrate` 仅由授权 Windows 本机唯一写入者执行，禁止绕过直写 `main`。

---

## 三、在独立临时 Worktree 重做的安全操作规程（零触碰脏工作区）

待六 Agent 全量回源 `expected` 对账结果落地后，由授权 producer（`workbuddy`）按以下 6 步在独立临时 worktree 重做：

1. **刷新远端主干并开独立临时 worktree**（绝不在主 checkout 切分支或清理现场）：
   ```powershell
   git -C <仓库根> fetch origin main
   $BASE = (git -C <仓库根> rev-parse origin/main).Trim()
   git -C <仓库根> worktree add --detach <v4运行目录>\_wt_ri_redo $BASE
   ```
2. **先走 `precheck` 获取合法 `run_id` 与 `prov-<前8位>`**：
   - 运行 `learning_loop.py precheck --host workbuddy`，取得正式 `run_id` 与 `provisional_round`（**绝不手写 `r1680B`**）。
3. **在 `_wt_ri_redo` 中修订两处文件并升版本号**：
   - 修改 `meta/ri-retrospective/references/kb/004.md`：标题改用 `prov-<前8位>`，正文把「回源原始题库 `expected` 逐字段对账（含 `r3s05h07` 真值反转反例）」写实；
   - 修改 `meta/ri-retrospective/SKILL.md`：同步增加入口并将 `version: 2.68.1` → `2.68.2`；
   - 核对文件总字节 ≤ 24,000B（符合 `audit_skill_budget.py` 硬门禁）。
4. **从 `_wt_ri_redo` 导出新补丁并跑静态自查**：
   ```powershell
   git -C <v4运行目录>\_wt_ri_redo diff > <v4运行目录>\ri_redo_changes.patch
   <WB_PYTHON> <v4运行目录>\_wt_ri_redo\_tools\skill_gap_audit.py
   <WB_PYTHON> <v4运行目录>\_wt_ri_redo\_tools\audit_skill_budget.py
   ```
5. **补齐脱敏后的 manifest 并走 `learning_loop.py submit`**：
   - `base_commit_sha = $BASE`，`evidence_refs` 去本机绝对路径，补齐 `problem_id`、`eval_suite`（或按规则评估 `change_kind`），提交至 `DRAFTED` 后交独立 validator 验收，模型额度未恢复前不伪称行为 eval 已过。
6. **完成后立即卸载临时 worktree**：
   ```powershell
   git -C <仓库根> worktree remove --force <v4运行目录>\_wt_ri_redo
   git -C <仓库根> worktree prune
   ```
