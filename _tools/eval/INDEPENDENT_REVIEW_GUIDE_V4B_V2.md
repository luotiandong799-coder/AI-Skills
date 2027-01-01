# `real_v4b` v2 独立答案审查操作指引（480 题 / 4 批只读核验）

- **基准版本**：`real_v4b_authored_scenario_disjoint_v2`
- **隔离分支**：`origin/feat/rsi-7pt-v4`
- **当前状态**：5 条机械硬门已全部 0 违规通过（`verify_suites_v4b.py --require-rework-gates` 退出码 `0`）；独立答案审查队列 `_tools/eval/answer_review_v4b.json` 为 **`0/480`（全部 `pending`）**，`formal_use` 严格保持 `blocked_pending_independent_review`。
- **脱敏说明**：文中 `<仓库根>` 指代 `AI-Skills` 根目录，`<WB_PYTHON>` 指代默认 Python 解释器。

---

## 一、审查人资格与独立性红线

1. **利益隔离**：审查者**不得**是参与编写 `_tools/eval/schemas_v4b_v2.py`、`_tools/eval/authored_v4b_v2_additions.py`、`_tools/eval/scenario_bank_v4b.py` 或 `_tools/eval/build_real_v4b_suites.py` 的同一生成会话/作者；须具备独立上下文或交叉独立模型身份。
2. **禁止擅改题面或 `expected`**：审查全程严格只读题库；如发现任一题目有歧义、标准答案错误、漏写必要条件或泄密，一律在 `answer_review_v4b.json` 记为 `reject`（退回修订），**严禁审查者顺手修改考题 JSON 或自行修正哈希**。
3. **禁止批量盲签**：每题必须核对实际 `prompt`、`expected`、`provenance_v4b.json` 中的 `answer_basis` 以及对应 `SKILL.md` / `references/` 原文，不得靠脚本批量填入 `"decision": "approve"`。
4. **保持冻结与隔离**：不触碰 `_tools/eval/suites/real_v3_*`、原 `_tools/eval/swap_seeds.json`、只读快照 `_tools/eval/suites_v4/`、已废止 `_tools/eval/suites_v5/` 及 `_tools/secret_guard.py`。

---

## 二、4 批审查划分（每批 5 套技能 / 120 题）

| 批次 | 涵盖技能（按 `swap_seeds_v4b.json` 顺序） | 题量 | 重点复核风险点（对照 v1 曾退回的硬错） |
|---|---|---:|---|
| **第 1 批** | `si-safety`、`academic-deai-polish`、`browser-automation`、`caigou-procurement`、`ci-context` | 120 | `si-safety` 无关 OAuth 字段是否已改为 `not_applicable`；`academic-deai-polish` `zh` 语种是否明示；`browser-automation` `b2` 与 `k1_ok` 是否可区分；`caigou-procurement` `b1` 合规驳回是否不再错套 `reject_unjustified_urgent`；`ci-context` `c1/c2` 冲突题是否无优先提示泄密。 |
| **第 2 批** | `computer-use-windows`、`vi-fact-verification`、`ei-reliability`、`mcp-builder`、`powershell-windows-cli` | 120 | `computer-use-windows` 未涉 C# 类是否填 `not_applicable`；`vi-fact-verification` 未跑随机标签/嵌套 CV 是否填 `not_applicable`；`mcp-builder` `k1_bad`/`k2_bad` 是否不再强绑 `single_tool_first`；`powershell-windows-cli` `command-env` 题是否无直泄结论。 |
| **第 3 批** | `prompt-surface`、`skills-security-check`、`wb-code-review`、`wb-context-compressor`、`wb-subagent-delegation` | 120 | `skills-security-check` 缺三线门禁是否不再判 `clean_pass`、平台双过滤题是否不再判 `single_pass`；`wb-code-review` 未跑真代码是否不再标 `proven_by_run`；`wb-context-compressor` 与 `wb-subagent-delegation` 未提维度是否均已 `not_applicable`。 |
| **第 4 批** | `web-scrape`、`credential-scoping`、`data-insight-analysis`、`mi-memory`、`skill-hardline-and-curator` | 120 | `web-scrape` `k1_bad` 与 `k2_bad` 是否已去撞车、TLS 题是否删掉“应记录为传输层错误”；`credential-scoping` `critical_block` 下是否不再放行头；`data-insight-analysis` 坏文件容错题是否不再标 `all_healthy`；`mi-memory` `b1` 与 `k2_bad` 是否去撞车；`skill-hardline-and-curator` `b1` 是否不再错套 `force_manual_high_risk`。 |

---

## 三、逐题 6 项必查清单（对应每条 JSON）

对每套 `<skill>` 同时打开 4 个文件（只读）：
- 考题：`_tools/eval/suites_v4b/real_v4b_<skill>/{train,val,holdout}.json`
- 溯源与依据：`_tools/eval/suites_v4b/provenance_v4b.json`（定位 `real_v4b_<skill>.cases.<case_id>`）
- 规则原文：`<skill_dir>/SKILL.md` 及 `answer_basis.source_paths` 列出的 `references/` 文档

逐题核对以下 6 项：
1. **题面无歧义与独立场景**：`prompt` 仅靠场景事实即可唯一判定，不含旧外壳、元规则提示或结论直泄句，且与同套其他 split 场景无近义重复。
2. **标准 5 键与三态合理性**：考题仅含 `{id, prompt, fields, expected, field_types}`；凡题干未提及的正交维度必须为 `not_applicable`，凡已提及维度必须给出非 `not_applicable` 的准确取值。
3. **规则真值正确性**：`expected` 每一项取值严格由 `SKILL.md` 与 `references/` 条款推导得出，无硬编码错配或逻辑自相矛盾。
4. **KB 盲区必要性（仅 `k1_*`/`k2_*` 题）**：确认 `answer_basis.anchor` 确在 `references/` 逐字命中、不在 `SKILL.md` 正文、也不在 `prompt` 中，且缺少该 KB 细则时无法仅凭正文稳定答对。
5. **双规则冲突合理性（仅 `c1`/`c2` 题，每套 `val` 2 + `holdout` 2）**：确认题干同时包含核心红线违规与次级 KB 特征，但**未**写出“先判红线再判细则”等提示语，且 `expected` 体现核心条款正确短路并如实标记次级维度状态。
6. **哈希绑定完整性**：确认 `answer_review_v4b.json` 中对应条目的 `expected_sha256`、`answer_basis_sha256`、`scenario_id`、`scenario_signature` 与当前落盘文件完全一致（`verify_suites_v4b.py` 已自动交叉核对）。

---

## 四、签核写入规范（`_tools/eval/answer_review_v4b.json`）

每审完一题，仅更新该条目以下 5 个字段（其余哈希与标识字段**禁止改动**）：

```json
{
  "review_status": "approved",
  "reviewer": "<独立审查者唯一标识>",
  "reviewed_at": "<ISO-8601 UTC 时间戳，如 2027-01-02T03:04:05+00:00>",
  "decision": "approve",
  "notes": "<具体核验依据：已核对 SKILL.md/ref 章节、无泄密、三态合理；reject 时写明具体错误原因与退回字段>"
}
```

- **若某题不通过**：设为 `"review_status": "rejected"`、`"decision": "reject"`，并在 `notes` 写清错误原因、条款引用与建议修订方向；同时**整批不得推进至 `verify_suites_v4b.py --require-independent-review` 放行**。
- **同步汇总计数**：每批结束后更新顶层 `reviewed_count` 与 `pending_count`（`reviewed_count + pending_count == 480`）。

---

## 五、全部 480/480 签核后的解锁验证命令

仅当 480/480 条全部为独立审查者 `approved` / `approve` 后，执行以下硬门禁（返回退出码 **`0`** 方可进入 D4-2 在线定标）：

```powershell
# 1. 强门禁校验（同时检查 5 条机械硬门 + 480/480 独立审查）
<WB_PYTHON> _tools/eval/verify_suites_v4b.py --require-independent-review

# 2. 确认所有哈希与单元测试通过
<WB_PYTHON> -m unittest -v _tools/eval/test_rsi_7pt_patches.py

# 3. 之后再更新 swap_seeds_v4b.json 并在额度恢复后跑一键闭环（须先备好 models_live.json）
.\_tools\eval\run_v4_online_closure.ps1 -ModelsJson "<v4运行目录>\models_live.json"
```

*(注：若仍有任一题 `pending` 或 `rejected`，`verify_suites_v4b.py --require-independent-review` 将严格返回退出码 `2` 并保持 D4-2 / D2-2 / D3-1 阻断。)*
