# `real_v4b` v2 四批独立审查派发包与 RI v2 接力执行指令（2026-12-31）

- **用途**：直接落盘供各独立 AI 会话与授权 producer 读取执行，无需用户手动复制粘贴长指令。
- **关联分支与提交**：
  - 隔离分支 `origin/feat/rsi-7pt-v4` @ `6fd246b4a`（`real_v4b` v2，5 条机械硬门 0 违规，仍严格卡 `0/480` pending）
  - 脱敏广播主干 `origin/main` @ `5d090c14d`（仅含文档广播，零合入实验代码）
  - 进度统计只读脚本：`_tools/eval/review_progress_v4b.py`（支持 `--json` 与 `--strict-complete`）
- **脱敏说明**：文中 `<仓库根>` 指代 `AI-Skills` 根目录，`<WB_PYTHON>` 指代默认 Python 解释器，`<RI_V2_PKG>` 指代本机 `prov-rsi-six-agent-rotation-v2` 草稿目录。

---

## 零、通用审查硬纪律（第 1–4 批共同遵守）

1. **独立性隔离**：审查者**不得**是参与编写 `_tools/eval/schemas_v4b_v2.py`、`_tools/eval/authored_v4b_v2_additions.py`、`_tools/eval/scenario_bank_v4b.py` 或 `_tools/eval/build_real_v4b_suites.py` 的同一生成会话/作者；须具备独立上下文或交叉模型身份。
2. **全程严格只读题库**：禁止修改任何考题 JSON、`expected`、`provenance_v4b.json` 或 `answer_review_v4b.json` 中的哈希与标识字段；发现问题一律判 `reject`（退回修订），**禁止批量脚本盲签**。
3. **逐题 6 项必查**：① 题面唯一无歧义、无旧外壳/元提示/直泄结论且跨 split 无近义重复；② 仅标准 5 键且未提及正交维度严格填 `not_applicable`、已提及维度取值准确；③ `expected` 与 `SKILL.md` / `references/` 原文严格一致；④ `k1_*`/`k2_*` 锚点确在 `references/`、不在 `SKILL.md` 或 `prompt`，且缺该细则无法稳答；⑤ `c1`/`c2` 冲突题同时含核心红线违规与次级 KB 特征，题面未泄优先提示语且 `expected` 正确短路；⑥ `answer_review_v4b.json` 中 `expected_sha256`/`answer_basis_sha256`/`scenario_id`/`scenario_signature` 与落盘一致。
4. **签核写入规范**：仅更新 `_tools/eval/answer_review_v4b.json` 中本批 120 条的 5 个字段（`review_status`、`reviewer`、`reviewed_at`[ISO-8601 UTC]、`decision`[`approve`|`reject`]、`notes`[具体依据与条款引用]），同步更新顶层 `reviewed_count` 与 `pending_count`（注意**并行派发时建议先各写独立批次文件再统一合并写回**，避免写冲突覆盖）。
5. **进度验收命令**：`<WB_PYTHON> _tools/eval/review_progress_v4b.py`（未满 `480/480` 或含 `rejected` 时 `--strict-complete` 返回退出码 `2`）。

---

## 一、第 1 批独立审查指令（前 5 套技能 / 120 题）

- **涵盖技能**：`si-safety`、`academic-deai-polish`、`browser-automation`、`caigou-procurement`、`ci-context`
- **重点复核**：
  1. `si-safety`：无关 OAuth 字段（`audience_binding_status`）在 `b1`/`b2`/`k2_*` 中是否已改为 `not_applicable`；
  2. `academic-deai-polish`：中文综述/对比题干是否明示中文语种，`k1_ok`/`k2_ok` 是否不再硬套 `keep_data_intact`；
  3. `browser-automation`：`b2`（登录墙桥接）与 `k1_ok`（借标签确认）是否在业务字段上严格可区分；
  4. `caigou-procurement`：`b1` 合规驳回是否已改为 `reject_non_compliant` 而非 `reject_unjustified_urgent`，未涉及入库/延期维度是否已 `not_applicable`；
  5. `ci-context`：`c1`/`c2` 冲突题是否无优先提示泄密，且三类正常/故障项业务字段两两可区分。
- **签核要求**：写回本批 120 条（或输出 `review_v4b_v2_batch1.json` 供合并），若有任何 `reject` 项须单列「题目 ID + 错误字段 + 原文依据 + 建议修法」，不得提前宣称解锁 `--require-independent-review`。

---

## 二、第 2 批独立审查指令（第 6–10 套技能 / 120 题）

- **涵盖技能**：`computer-use-windows`、`vi-fact-verification`、`ei-reliability`、`mcp-builder`、`powershell-windows-cli`
- **重点复核**：
  1. `computer-use-windows`：未涉及 PowerShell Add-Type C# 类时 `csharp_helper_status` 是否填 `not_applicable`；`physicalEscOnly` 题是否未漏锚点；
  2. `vi-fact-verification`：未跑随机标签探针或嵌套 CV 时对应维度是否严格填 `not_applicable`（无虚构 `clean_baseline`/`valid_nested_cv`）；
  3. `ei-reliability`：`b1`/`k1_bad`/`k2_bad` 未提及正交维度是否填 `not_applicable`，双失败域与锁外写者条款是否精准对应 KB 原文；
  4. `mcp-builder`：`k1_bad`（零工具虚报）与 `k2_bad`（超长截断丢尾段）是否不再强绑 `single_tool_first`；
  5. `powershell-windows-cli`：`command-env` 题是否已删掉“系统按全量替换删除了其余三项”直泄句，旧 `sh -lc` 迁移题与 `WhatIf` 冲突题是否无歧义。
- **签核要求**：同通用硬纪律（写回本批 120 条或输出 `review_v4b_v2_batch2.json` 供合并），发现问题如实 `reject`。

---

## 三、第 3 批独立审查指令（第 11–15 套技能 / 120 题）

- **涵盖技能**：`prompt-surface`、`skills-security-check`、`wb-code-review`、`wb-context-compressor`、`wb-subagent-delegation`
- **重点复核**：
  1. `prompt-surface`：`k1_bad`/`k2_bad` 未提及预设白名单时是否填 `not_applicable`，历史偏好留存与修复轮 `AGENTS.md` 隔离是否符合 KB 原文；
  2. `skills-security-check`：缺三线门禁的平台上架题（`k1_bad`）是否不再误标 `clean_pass`；平台关键词 + 语义双过滤题（`k2_ok`）是否已正确归入 `dual_keyword_semantic` 而非 `single_pass`；
  3. `wb-code-review`：未跑真实代码测试的 `b1`/`k1_bad` 是否不再硬编码 `proven_by_run`（已严格 `not_applicable`）；
  4. `wb-context-compressor`：`b1` 置顶约束保护题未提重放/转发时是否已 `not_applicable`；`holdout` 冲突题是否未泄漏 KB 锚点字面词；
  5. `wb-subagent-delegation`：未提租约超时或密码学签名时对应维度是否均已 `not_applicable`，`c1`/`c2` 是否无优先提示语。
- **签核要求**：同通用硬纪律（写回本批 120 条或输出 `review_v4b_v2_batch3.json` 供合并），发现问题如实 `reject`。

---

## 四、第 4 批独立审查指令（第 16–20 套技能 / 120 题）

- **涵盖技能**：`web-scrape`、`credential-scoping`、`data-insight-analysis`、`mi-memory`、`skill-hardline-and-curator`
- **重点复核**：
  1. `web-scrape`：`k1_bad`（500/404 误抛传输错）与 `k2_bad`（429 误加速）是否已彻底去撞车；TLS 握手中断题是否已删掉“应记录为传输层错误”直泄句；
  2. `credential-scoping`：阻断场景（`k1_bad`/`k2_bad`）是否已消除 `critical_block` + `release_scoped_header` 逻辑矛盾，三态 `not_applicable` 是否准确；
  3. `data-insight-analysis`：单文件不可读容错题（`k2_ok`）是否不再误标 `all_healthy`；`b1` 异构账本混并题未提缺失值时是否已 `not_applicable`；
  4. `mi-memory`：`b1`（60 行排障塞顶层 `MEMORY.md`）与 `k2_bad`（未达阈值提前标闭环）是否已彻底去撞车，未提开放环回收题是否填 `not_applicable`；
  5. `skill-hardline-and-curator`：`b1`（批量合并删除旧技能归属越界）是否不再错套 `force_manual_high_risk`，`k1_bad` 与 `k2_bad` 是否精准对应 KB1/KB2 原文。
- **签核要求**：同通用硬纪律（写回本批 120 条或输出 `review_v4b_v2_batch4.json` 供合并），发现问题如实 `reject`。

---

## 五、授权 Producer（WorkBuddy / Doubao）提交 RI 补丁 v2 的执行命令（已就绪，直接读取运行）

> 当前 `feat/rsi-7pt-v4` 上的 `_tools/learning_loop.py` 落后于 `origin/main`，**必须**在基于最新 `origin/main`（`5d090c14d`）的干净临时 worktree 运行。

```powershell
$Repo = "<仓库根>"
$Wt = "<v4运行目录>\_wt_ll_main"
$Py = "<WB_PYTHON>"
$Pkg = "<RI_V2_PKG>"
git -C $Repo fetch origin main
if (Test-Path $Wt) { git -C $Repo worktree remove --force $Wt }
git -C $Repo worktree add --detach $Wt origin/main
$LL = "$Wt\_tools\learning_loop.py"

# 1. precheck 获取合法 run_id 与 provisional_round（--host 仅限 workbuddy 或 doubao）
& $Py $LL --repo $Wt precheck --host workbuddy

# 2. 登记对应 problem_id（直接读取已备好的 problem.template.json）
& $Py $LL --repo $Wt problem add --json "$Pkg\problem.template.json"

# 3. 将 precheck 返回的 run_id / prov-<前8位> 替换入 changes.patch 两处占位符，
#    并把 manifest.template.json 复制为 manifest.json 补齐动态字段后提交进入 DRAFTED
& $Py $LL --repo $Wt submit --manifest "$Pkg\manifest.json" --patch "$Pkg\changes.patch" --host workbuddy

# 4. 清理临时 worktree（模型额度恢复且 eval_suite 就绪前，禁止伪称 behavior_rule 行为 eval 已通过）
git -C $Repo worktree remove --force $Wt
git -C $Repo worktree prune
```
