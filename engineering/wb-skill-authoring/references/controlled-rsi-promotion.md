# 受控技能自改进评测与晋升协议（RSI Gate v1）

> 定位：改技能的**行为规则或 description 触发边界**时，不靠「读起来更顺」宣布变强，而是用**外置验证器 + 独立留出集 + 前后真跑分 + 可回滚晋升**证明增益。
> 引擎真身：`_tools/eval/rsi_eval.py`（纯标准库；HTTP API 模式与跨 AI 离线作答模式双通道）。
> 适用协作方：**WorkBuddy + 豆包 + DSH**（以及同机互通的 Codex / 反重力AI）。

## 1. 什么改动必须走 / 不必走

- **必须走评测门禁**：新增或改写行为规则（决策/路由/验收判据）、改写 `description` 触发边界、合并删减规则。
- **不必走跑分门禁（如实标注改动类型，禁冒称跑分增益）**：
  - 纯规则/指针文档补全（版本号照常 bump，说明「规则补全，非跑分增益主张」）；
  - 事实性错字/断链/版本表修正；
  - 纯参考文件新增（SKILL.md 仅加索引行指向，不改变执行判据）。
- **基线已饱和（train/val 接近或达到 100%）→ 不强改**：按 `r1494C` 断言四分体检，两版都过不计价值；模型选了别的技能时先人工核对是不是**题目标签本身有歧义**（错标签不是技能缺陷），禁靠把 description 写成「什么都管」硬抢分。扩权 description 会被负例对照与 holdout `lost=0` 门拦截。

## 2. 四条件与硬门槛（与主线 §四对齐）

| 环节 | 硬规则 | 引擎实现 |
|---|---|---|
| 验证器外置 | 判分用确定性字段比对，不用「模型自己评自己」；契约字段严格匹配 | `score_case` |
| 物理隔离 | `train.json`（可看失败改稿）、`val.json`（不劣化闸）、`holdout.json`（一次性判决）；跨 split 4-gram Jaccard ≥0.78 判泄漏 FAIL | `audit_suite` |
| 改稿禁看 holdout | `feedback` 子命令拒绝导出 holdout 失败详情；改写只允许参考 train/val 诊断 | `feedback` |
| 统计显著 | holdout **精确双侧 McNemar/符号检验** `p < 0.05`（在 `m=wins+losses` 不一致对上做精确双侧二项检验，二元配对下与精确双侧配对置换数值等价；默认 alpha=0.05），净增 ≥1；基线 pass 丢失 `lost ≤ 0`；输出绝对/相对效应量 `effect_size` 与 Wilson 95% CI `confidence_interval` | `compare_runs` |
| 多重比较校正 | 一次假设族比多个候选时用 `--num-comparisons N`（Bonferroni 校正后阈值 `adjusted_alpha = alpha / N`）或用 `holm_reject(p_values, alpha)`（Holm 步降法） | `compare_runs(num_comparisons=...)` / `holm_reject` |
| 功效预检与防刷卷 | 跑 holdout 前若 `min_holdout > 0` 且题量不足 → **rc=7**（不调模型不耗 holdout；V2 缺省 `min_holdout=12`，显式 `0` 关闭）；开 `--strict-holdout` 后同一 `candidate_sha256` 重复刷同一 holdout → **rc=8**（不调模型）；访问记 `holdout_access.jsonl` | `promote` |
| 实验全量留痕 | 每次实验（含静态/val 失败、功效拦截、刷卷拦截、holdout 拒判、dry-run 通过、应用与回滚）均写 `ledger/experiments.jsonl`，带 `mutation_operator`、`holdout_sha256`、`gate_relaxed`、`regression_count` | `_log_early_exp` / `_log_exp` / `v2_milestone_status` |
| 不完整拒判胜 | 任一侧 run 存在 error（网络/HTTP/超时/`finish_reason=length` 截断/空响应）→ 直接拒判胜；外部作答 `null`/`error` 计入 `errors`、缺 id/多未知 id/重复 id/非字符串 `response`/`split_sha256` 不符直接拒收；`compare_runs` 校验 `split_sha256` 与 `max_tokens` 一致 | `call_llm` / `run_from_answers` / `compare_runs` |
| 同作答模型对照 | 基线与候选必须由同一模型作答；JSONL 逐行必填 `"model"`（禁部分行缺失），不一致直接拒比并在账本标 `provenance: self_reported` | `responder_model` 校验 |
| 静态+合规闸 | SKILL.md ≤500 行、行数与字节增幅均 ≤20%（字节 +128B buffer）、CRLF=0、U+FFFD=0、semver 递增、name/module/modules 不变、代码/路径 token 或纯文字核心行保留率 ≥80%；description ≤320 字（AFSS 硬顶，>260 软告警）、无尖括号/营销禁用词、含中文与明确触发/负向边界（无单字「非/仅」误放行，对齐 `skill_gap_audit.py`）；包内 `.py` 在隔离临时副本编译通过 | `static_check` |
| 人审 + 原子晋升 | 默认 dry-run 只出 `PROPOSED_PASS`（对 applied 毕业链中性，不计入）；`--apply` 必须带 `--approve-by` 才发布精确测试字节并记 `APPLIED`；写前 CAS 校验 live sha256 未被并发改动 → preimage 快照 → `os.replace` 原子写 → 写后 sha 校验失败自动回滚 | `promote` |
| 人审应用账本 | 历史/人工落盘记录写 `_tools/eval/ledger/applications.jsonl`（核心字段 `candidate_sha256` / `applied_sha256` / `human_revision` / `applied_commit` 等，是人审落盘记录，不是绕过人审的自动发布）；`record-application` 须带 `--approve-by` 人审署名，并校验 `experiment_id`、40 位 hex `applied_commit` 且该 commit 触及目标技能；`v2_milestone_status()` 合并已提交记录并视为 `APPLIED` | `record-application` / `v2_milestone_status` |

## 3. 命令速查（在 `ph_7mb3tuc6d3j3\skills` 下执行）

### 3.1 有本机 API 环境（WorkBuddy / DSH 本机）

```bash
python _tools/eval/rsi_eval.py self-test
python _tools/eval/rsi_eval.py audit-suite _tools/eval/suites/<suite>
python _tools/eval/rsi_eval.py run _tools/eval/suites/<suite> --skill-md <技能目录>/SKILL.md --split train --out train_base.json
python _tools/eval/rsi_eval.py feedback train_base.json   # 只导出非 holdout 失败，据此改候选
# 写候选副本到 scratch（version bump），先 dry-run：
python _tools/eval/rsi_eval.py promote --skill-dir <技能目录> --candidate <候选.md> --suite _tools/eval/suites/<suite> --model deepseek-v4.1-flash-1214
# dry-run 返回 PROPOSED_PASS 且人审同意后落盘：
python _tools/eval/rsi_eval.py promote --skill-dir <技能目录> --candidate <候选.md> --suite _tools/eval/suites/<suite> --model deepseek-v4.1-flash-1214 --apply --approve-by YT
```

### 3.2 无本机 HTTP API 的外部/云端 AI（豆包云端实例等）

1. 导出不含答案的干净 prompt（`expected` 绝不导出）：
   ```bash
   python _tools/eval/rsi_eval.py export-prompts _tools/eval/suites/<suite> --skill-md <基线或候选 SKILL.md> --split val --out prompts_val_base.jsonl
   ```
   基线与候选分别导出（`--skill-md` 不同，messages 内的 description/正文才不同）。
2. 外部 AI 在自己的干净上下文里逐条作答，保存为 JSONL，每行格式：
   `{"id": "题目id", "response": "{\"字段\":\"值\"}", "model": "<真实作答模型名，如 doubao-seed-xxx>"}`
3. 用**同一判分器**出分并做门禁（作答文件内 `model` 不一致或基线/候选作答模型不同会直接拒绝）：
   ```bash
   python _tools/eval/rsi_eval.py promote --skill-dir <技能目录> --candidate <候选.md> --suite _tools/eval/suites/<suite> \
     --baseline-answers <基线作答目录>/{split}.jsonl --candidate-answers <候选作答目录>/{split}.jsonl \
     --answer-model-label doubao-seed-xxx
   ```
   或者分步 `score-answers` + `compare` 自查。

### 3.3 可改层：自动变异 mutate / 自动闭环 evolve（2026-12-27 新增）

```bash
# 自动改稿：只读 train/val 失败诊断 → LLM 出最小 edit → 精确替换 → version 末位 +1 → 静态闸 → 候选文件
python _tools/eval/rsi_eval.py mutate --skill-dir <技能目录> --suite _tools/eval/suites/<suite> --model deepseek-v4.1-flash-1214
# 自动闭环：mutate → promote（同一条门禁；默认仍 dry-run，--apply 仍需 --approve-by）
python _tools/eval/rsi_eval.py evolve --skill-dir <技能目录> --suite _tools/eval/suites/<suite> --model deepseek-v4.1-flash-1214
# 带 V2 与统计/防刷卷参数的完整示例（V2 只准用于非 routing 卷）：
python _tools/eval/rsi_eval.py evolve --skill-dir <技能目录> --suite _tools/eval/suites/<body-suite> \
  --mutation-level V2 --mutate-max-tokens 8000 --min-holdout 12 --strict-holdout --num-comparisons 1 --model deepseek-v4.1-flash-1214
```
- 新增/调整参数（2026-12-28）：`--mutation-level {V1,V2}`（默认 V1 兼容旧行为）、`--mutate-max-tokens`（默认 **8000**，修旧写死 1600 导致推理模型 `finish_reason=length` 截断假失败）、`--min-holdout`（默认 `None`：V2 自动取 12、V1 取 0；显式传 `0` 关闭）、`--strict-holdout`、`--num-comparisons`（默认 1）、`--hypothesis`。
- 自测基线：`python _tools/eval/rsi_eval.py self-test` 现为 **62/62 passed**（以该命令实测为准；覆盖 V2 routing 零 LLM 拒、偷改 description 拦截、V2 闭环写账本、功效预检 rc=7、刷卷 rc=8、Holm/Bonferroni/CI、样本量与独立性、V2 缺省功效预检与早期失败打断连续链等）。

- 可改对象**只有技能文本**（`description` / 正文）；判分器、门禁阈值、holdout 一律不在可改范围（验证器外置红线）。
- `mutate` 的输入只有 train/val 失败诊断（绝不读 holdout）；train/val 无失败 → 直接返回 `saturated_no_visible_failure`，不为凑改而改。
- LLM 出的每条 edit 的 `old` 必须在当前 SKILL.md 中逐字出现且恰好 1 次；`static_check` 不过则带拒因重试（≤ `--max-attempts`，默认 3，可用 `--max-edits` 限条数）；`version` 由引擎自动 +1（LLM 不许改 version）。
- 产物：`_tools/eval/ledger/mutations/<skill>_<ts>_<sha8>/{candidate_SKILL.md, mutation.json}`；账本 `runs.jsonl` 记 `stage: mutate`。
- `evolve` = mutate 产候选 → 直接喂 `promote`；不绕开任何既有门禁，也不改 holdout 一次性判决纪律。**它不会造题**——现有 12 套考卷 holdout 要么饱和要么基线 ≥7/12 数学死锁，没有 headroom 时自动闭环照样被拒（`rc=3`）。

### 3.4 造题链 + 五段式主循环（2026-12-27 晚新增）

五段式：失败分类① → 自动造题②前半 → 独立验题②后半 → 动态挑战集 → `auto_mutate` → 门禁判决 `promote`⑤。四件各管一段、互不越权：

| 段 | 脚本 | 干什么 | 硬规则 |
|---|---|---|---|
| ① 失败分类 | `_tools/eval/failure_miner.py` | 只读 train/val 的失败；TRUNCATED / JSON_PARSE_FAIL / HTTP 错误零 API 确定性分类；路由错选交独立 judge **多数票**（`--judge-votes` 默认 3，平票按 ambiguous）分 model_error / label_ambiguity / expected_wrong | 只读 train/val，绝不碰 holdout；只有 `actionable_model_failures` 可当种子 |
| ② 造题 | `_tools/eval/test_miner.py` | 取 target + 近邻小目录（`--catalog-k`，默认 4；给 125 = 全量 126 目录，与 route126 同口径），分批（chunk=5）让 LLM 出候选题；`--seed-failures` 把已知 model_error 当种子写同机理变体 | **只出候选题，绝不自己判合格**；出题 4-gram 0.78 预去重；deepseek/qwen4 都是 reasoning 型，miner 预算 ≥12000、judge 预算 ≥2000，否则 `finish_reason=length` 截断 |
| ② 验题 | `_tools/eval/test_validator.py` | 独立 judge 判唯一性（ok/ambiguous/wrong）→ schema + 毒题/注入过滤 → 与既有 12 套 + 已接受题 4-gram 0.78 去重 → 真跑基线定难度（pass_rate ≥0.8 判 too_easy 弃）→ 按 sha256 确定性切 train/val/holdout 组装挑战集 + `audit_suite` | 出题模型不能当裁判；难度闸不放松；`too_easy` 不得回收 |
| ⑤ 主循环 | `_tools/eval/rsi_loop.py` | 默认链：`FM.mine → TM.mine → TV.validate → TV.assemble_challenge_suite → R.auto_mutate → R.promote`；**传 `--challenge-suite <dir>` 时跳过 routing 专用造题链，直接审计预设挑战集并进入 `auto_mutate`（供 V2 正文卷使用）**；停止条件：`max_rounds` / `stop_mine_empty` / `stop_too_few_accepted` / `stop_suite_audit_failed` / `stop_mutate_*` / `stop_v2_routing_body_invisible` / `stop_holdout_guard_rc7|rc8` / 连续被拒 `max_rejects` / `proposed_pass` / `promoted` | 全走既有门禁（holdout 零退化 + p<0.05 + `--approve-by` 人审 + CAS 回滚）；账本 `ledger/loop_runs.jsonl`；候选与验题报告 `ledger/loop_artifacts/<ts>/`；返回 JSON 带 `milestone` |

```bash
python _tools/eval/failure_miner.py  --suite _tools/eval/suites/<suite> --skill-dir <dir> --judge-model qwen4-max --out triage.json
python _tools/eval/test_miner.py     --suite _tools/eval/suites/<suite> --skill-dir <dir> --n 12 --catalog-k 6 --out cand.json
python _tools/eval/test_validator.py --candidates cand.json --suite _tools/eval/suites/<suite> --skill-dir <dir> --out valid.json
python _tools/eval/rsi_loop.py       --skill-dir <dir> --suite _tools/eval/suites/<suite> --n 12 --catalog-k 6 --min-accepted 4
```

**真跑现状（2026-12-27 晚，route126_workbuddy-claw-wechat-send）**：失败分类 → `t4` model_error（多数票 3 票）；`--catalog-k 125`（全量 126 目录）后 accepted 率约 17%（n=24 → 4；n=72 被 guard 截到 60 → 10；10 + 补挖 15 → 13）。两次走到门禁、**两次诚实拒判**：
- n=24 → accepted 4 → 挑战集 train1/val1/**holdout2** → auto_mutate 2 条 description 收窄 → promote：val 并列过，holdout 1/2→2/2（wins1/losses0/net+1，**p=1.0**）→ rc3 拒判——holdout 只 2 题，最小 p=0.5，统计上过不了。
- accepted 13 → 挑战集 train5/val2/**holdout6** → auto_mutate 2 条 description 改稿（v1.0.2）→ promote：**基线 0/13、候选 0/13**（p=1.0，net 0）→ rc3 `REJECTED_HOLDOUT`，四象限 `both_fail_suspect_assertion=6/6`。
**结论**：门禁没坏，0 次误晋升。当前瓶颈不是 holdout 功效，而是**可学性**：accepted（基线错的题）全是「description 边界过宽、但改 description 也救不动」的题——基线 0/13、改稿后仍 0/13，说明这类 routing 错不在 description 文本、在模型对边界语义的判定（或断言本身可疑）。不放松 too_easy 闸，不回收被拒题。

### 3.5 V2 正文流程改进（2026-12-28 新增：解决「V2 改正文在 routing 卷物理无效」）

**根因实证**：routing 卷的 `build_messages` 只把各技能的 `description` 给模型选技能（模型看不到 SKILL.md 正文），旧 `build_mutation_messages` 对 routing 硬编码「只改 description，禁止改正文」。因此「改执行流程」的 V2 在 routing 卷上**无论怎么改都无法影响输出**，跑了也是白耗 token。

引擎新增硬约束：
- `spec.json` 含 `"mode": "routing"` 且 `mutation_level == "V2"`：
  - `auto_mutate` → 零 LLM 调用立即返回 `status="rejected_v2_on_routing_suite"`；
  - `evolve` → 返回 **rc=9**；
  - `rsi_loop.py`（`run_loop` 预检）→ 零 LLM 返回 `{"rounds_run": 0, "stop_reason": "stop_v2_routing_body_invisible", ...}`（2026-12-28 已冒烟实测通过）。
- 正文可见卷判定：`spec.json` 写 `{"context_mode": "body_only", "max_tokens": 1800}`（或 `"full_skill"`），**不要写 `"mode": "routing"`**。
- V2 改稿内容边界：`MUTATION_SYS_V2` 只改**执行步骤/顺序、分支判据、前置参数校验、异常恢复、结果校验与退出条件**；代码强校验 `description` 逐字未变、正文非空白有真实差异且含流程关键词，否则 `v2_constraint_failed` 带拒因重试；输出带 `hypothesis`、`modified_sections`、`modified_files`（`mutate` 已支持 `hypothesis` 字段透传，`promote` 记录进实验账本）。
- `static_check` 所有旧闸**原样生效、不放松**：`max_growth=0.2`（行数/字节增幅 ≤20%）、`retention_min=0.8`（核心行保留率 ≥80%）、行数 ≤500 等。正文减法/去冗只能在不跌破保留率下限且 holdout 零回归的前提下做（对应 SkillProx 近端收缩思想的安全边界）。

**标准 V2 闭环命令（预设已校准挑战集，跳过 routing 造题链）**：
```bash
# 默认 dry-run（只出 PROPOSED_PASS 与实验账本，绝不写 live）；--apply 仅限用户当场明确人审维护时另加 --approve-by：
python _tools/eval/rsi_loop.py \
  --skill-dir <8类目录>/<技能名> \
  --suite <挑战集目录> --challenge-suite <挑战集目录> \
  --mutation-level V2 --min-holdout 12 --strict-holdout --num-comparisons 1 \
  --mutate-max-tokens 8000 --model deepseek-v4.1-flash-1214 --rounds 1
```
（`--challenge-suite` 会先跑 `R.audit_suite` 查格式/泄漏，`audit_pass=False` 立即 `stop_suite_audit_failed`，不烧后续模型调用。）

**如何从零建一套「有 headroom」的 V2 正文挑战集（重要前置）**：
- **现有 12 套正式 suite 的真实状态（2026-12-28 代码与台账核实）**：9 套是 routing 卷；3 套是 `body_only` 正文卷（`wb-artifact-verification`、`wb-execute-discipline`【豆包自留地勿动】、`wb-skill-authoring`），**3 套正文卷基线 `pass_rate` 全为 `1.0`（满分饱和，零 headroom）**。因此**不能拿现有卷硬跑 V2 宣称改进**，必须先建新正文行为卷：
  1. 从 `python _tools/learning_loop.py weakness` 的真实薄弱点（执行失败/边界误判/异常恢复缺失）出发，写出 `spec.json`（`context_mode: "body_only"`，字段化可确定性判分的 `fields`）与候选题池（每题 `id/prompt/fields/expected`，`fields == expected.keys()`）。
  2. **先在 clean 基线技能上实跑测难度**：用 `rsi_eval.py run --split train` 或小批量试跑统计基线正确率，**筛基线 `pass=false` 的真实易错场景**（整体 pass_rate 目标 <0.8，避免全是模型本来就会的题）。
  3. **独立判歧与查重**：用与出题模型分离的 judge 复核 `expected` 是否唯一正确（防 `both_fail_suspect_assertion` 标签可疑题），按 4-gram Jaccard 0.78 去重、过 `audit_suite`（跨 split 泄漏闸）。
  4. **确定性切分与功效设计**：按题目 `id` 的 `sha256` 确定性切 train/val/holdout（holdout 封存、不进任何改稿 prompt）；**holdout ≥12 题**只是入场券，统计上 `lost=0` 且 `alpha=0.05` 至少需要 **6 个净胜不一致对**（`2×0.5^6=0.03125`）——若预期只提升 1–2 题，把 holdout 扩到 24–40 题才 realistic 能过显著性。预算有限时不要伪造 holdout，宁可先记 `STOP_UNDERPOWERED_HOLDOUT` 攒题。

### 3.6 `promote` / `evolve` 返回码对照与 V2 毕业里程碑（2026-12-29 按 APPLIED-only 口径更新）

| rc | 含义与 `decision` 前缀 | 是否调用 holdout 模型 | 是否写 `experiments.jsonl` |
|---:|---|---|---|
| 0 | `PROPOSED_PASS ...`（dry-run 通过；对 applied 毕业链中性，只计 `proposed_consecutive` 并列 `awaiting_apply`，不计入毕业）或 `APPLIED ...`（`--apply --approve-by` 通过并已发布精确测试字节） | 是 | 是（仅 `APPLIED` 计入 applied 里程碑链） |
| 2 | `STATIC_OR_SUITE_AUDIT_REJECTED` / `STATIC_SCRIPT_COMPILE_REJECTED`（静态 AFSS/增幅/保留率/审计或脚本编译失败） | 否 | 是（非通过，打断连续链） |
| 3 | `REJECTED_VAL_NO_WORSE: ...`（val 不劣化闸失败）或 `REJECTED_HOLDOUT: ...`（holdout 显著性/净增/lost/overfit 闸失败；`evolve` mutate 失败无候选亦 rc=3） | val 失败否；holdout 失败是 | 是（非通过，打断连续链） |
| 4 | `BLOCKED: --apply requires explicit --approve-by ...`（dry-run 已过 holdout，但 apply 缺人审署名） | 是 | 是（非 APPLIED，不计入通过链） |
| 5 | `ABORT: candidate bytes mutated after test` / `CAS_CONFLICT: ...`（测后字节变动或并发 CAS 冲突，未写 live） | 是（已过 holdout） | 否（未发布，不冒称 APPLIED，也不误判为实验负结果） |
| 6 | `ROLLED_BACK after write error: ...`（写后 sha 校验失败，已用 preimage 自动回滚） | 是 | 是（`rollback_status=ROLLED_BACK`，打断连续链） |
| 7 | `STOP_UNDERPOWERED_HOLDOUT: ...`（holdout 题量 `< min_holdout` 功效预检拦截） | 否（省预算） | 是（非通过，打断连续链） |
| 8 | `BLOCKED_HOLDOUT_CANDIDATE_REUSE: ...`（`strict_holdout` 拦截同 `candidate_sha256` 重复刷卷） | 否（防刷卷） | 是（非通过，打断连续链） |
| 9 | （仅 `evolve`）V2 用于 routing 卷被 `rejected_v2_on_routing_suite` 预检拒绝 | 否（零 LLM） | 否（未进入实验，零成本预检） |

**V2 毕业硬里程碑（锐评原话落地）**：**「V2 连续完成至少 3 个相互独立的有效改进实验，每次都通过预先设计的独立评估，且不依靠更换题目或放宽门禁获得成功」**。
- 计算入口：`python -c "import sys; sys.path.insert(0,'_tools/eval'); import rsi_eval as R, json; print(json.dumps(R.v2_milestone_status(), ensure_ascii=False, indent=2))"`（读取 `ledger/experiments.jsonl` 并合并已提交 `ledger/applications.jsonl` 的人审应用记录；`learning_loop.py report` 也已内嵌）。
- 判定规则（合并 `ledger/experiments.jsonl` 中 `mutation_operator == "V2"` 的记录与已提交 `ledger/applications.jsonl` 人审应用记录，按 `ts` 排序；人审应用记录只对其 `experiment_id` 对应实验标 APPLIED）：
  - 只有 **APPLIED** 通过项（`--apply --approve-by` 发布，或由已提交人审应用记录合并出的 APPLIED）、无 `rollback_status`、`regression_count == 0`、`gate_relaxed == False`、时间戳合法且 `holdout_sha256` 未在当前连续链出现过，才使 `streak + 1`；`PROPOSED_PASS` 是 dry-run 提案，对 applied 链中性（不清零也不累加），另计 `proposed_consecutive`，未进 applied 链的列在 `awaiting_apply`；
  - **同一 `holdout_sha256` 重复通过**：忽略该条，不增加计数也**不清零**（防重复刷同一题集刷满 3 次）；
  - **其余一切记录**（早期失败、拒判、回滚、`gate_relaxed=True`、坏时间戳、同 holdout 重复未过）：`streak = 0`、清空当前链 `chain` 与 `seen_holdouts` 重新起算；`best_consecutive` 记录历史最高连续数供审计。
- **历史与实测（2026-12-29 核账）**：2026-12-28 三个不同 holdout 指纹连续 dry-run `PROPOSED_PASS`：`file-semantic-filing` v1.0.3 基线 0.6667→1.0 wins=8 p=0.00781；`caigou-procurement` v2.15.3 0.5→1.0 wins=12 p=0.00049；`local-file-dedup` v1.2.1 0.5→0.9583 wins=11 p=0.00098；均 num_comparisons=3（Bonferroni α=0.01667）、lost=0、gate_relaxed=False、strict_holdout。三份候选经人工审查于 2026-12-28 13:31 以 commit `016003451889bad357ac0464a0dea508345f01c4`（r1637）落盘：filing 精确一致；dedup 人工删掉候选危险句「首选缺失则顺延到次优存在项」并收紧守卫；caigou 人工细化绿灯定义（后续隐私占位符脱敏不算应用差异）；三份候选均经 train/val 复验。失败记录 `V2-EXP2-git-repo-recovery`（基线 2 题截断判 incomplete 拒判）保留在账本未删、未换卷重刷，不计入 V2 pass。上述人工审查应用已凭 `applications.jsonl` 的 `record-application` 记录合并为 APPLIED，补记后 `rsi_eval.v2_milestone_status()` 实测：`graduated=true`、`consecutive_independent_passes=3`、`proposed_consecutive=3`、`awaiting_apply=[]`；**毕业只证明这 3 个正文卷上受控增益成立，不写成「已证明通用能力提升」**。
- **外部机制参考（2026-12-28 `gh api` 实拉 README 核实）**：
  - CoEvoSkills（COLM 2026，arXiv:2604.01687，`https://github.com/Zhang-Henry/CoEvoSkills`）：Generator 与 Surrogate Verifier 分离、验证器不见 protected answers；最终技能由 fresh Agent 在 **Skill-only 模式**做独立迁移测试——与本库「独立子进程验收 + `body_only` 正文卷 + 干净临时 worktree」同构。
  - SkillProx（arXiv:2608.07449，`https://github.com/Steven011018/SkillProx`）：Forward 补丁须在训练批硬精度严格增益且不回归才保留；Backward leave-one-out 效用审计后收缩低效单元，要求**结构合法、正文更短、过验证门**——支持本库「薄弱点优先改正文/做去冗而非堆理论」，但收缩幅度仍受本库 `retention_min`（≥0.8）约束。

### 3.7 与每日学习闭环（`learning_loop.py`）的分工（防两套机制互相绕过）

| 问题 | 由谁管 | 怎么衔接 |
|---|---|---|
| 统计上这次改动有没有真实增益？ | `rsi_eval.py promote`（**默认 dry-run**）/ `rsi_loop.py` | `learning_loop.py` 的 `validate` 对 `behavior_rule` 且声明 `eval_suite` 的候选，会在临时 worktree 调 `rsi_eval.py promote`（dry-run）作 L4/L5 判据；候选也可提供 `test_command` 做确定性行为测试 |
| 这个候选能不能写进 `main`？ | **只能由 `learning_loop.py integrate`（授权 Windows 本机）** | 学习轮**禁止**用 `rsi_eval.py promote --apply` 直接改主 checkout 的 live SKILL.md；`promote --apply` 只保留给用户当场点名维护的独立单点场景。学习候选的写入一律走「DRAFTED → 独立 validate → APPROVED_TO_MERGE → integrate → DEPLOYED」 |


## 4. 新建评测集规范

- 目录：`_tools/eval/suites/<技能或任务名>/{spec.json,train.json,val.json,holdout.json}`。
- 每题必填 `id / prompt / fields / expected`，且 `set(fields) == set(expected.keys())`。
- 常规技能正文模式：`spec.json` 写 `{"context_mode": "body_only", "max_tokens": 1600}`（题量建议 train ≥6 / val ≥4 / holdout ≥12；**精确双侧检验下 `lost=0` 仍需 ≥6 题净胜才过 `p<0.05`，因此 12 题 holdout 基线 ≥7/12 即数学死锁，建议 ≥24 题**，基线 100% 的题海不可能出显著增益）。
- 路由触发模式：`spec.json` 写 `{"mode": "routing", "max_tokens": 1600, "catalog": [{"name":..., "description":...}, ...]}`。`catalog` 是**快照**，候选仅替换自身 name 对应的 description，其余技能保持不变，保证对照干净；必须掺入**硬 `none` 负例与近邻负例**（`audit-suite` 会校验 `expected.selected ∈ catalog ∪ {"none"}` 并对 0 条 `none` 负例告警）防 description 无限扩权。
- 公开仓隐私与盲测红线：GitHub `AI-Skills` 为 **public 仓**——**禁止**在考卷/账本/样例中出现真实个人姓名、路径或凭据；涉及重要主张的最终盲测 holdout 集建议放本地/私有目录（公开仓内的 `holdout.json` 不具备防云端污染隔离性）。
- 建卷后先跑 `audit-suite` 与 train 基线；**不要为了凑 p<0.05 反复改 holdout 题或偷看 holdout 错题改稿**——同一 `suite` 的 holdout 晋升判决 ≥3 次引擎自动给出 freshness 告警。

## 5. 晋升后连带动作（缺一即该轮无效）

1. 若 `promote --apply` 已 bump version，仍需跑 `python _tools/verify_skill_index.py --fix` 同步 `00_总目录` §3/§4 与 `00_做前预读_共学三方纪律.md` 附录 C；更新 `00_总目录` §0 指针表涉及文件的「字节」列。
2. 跑 `python _tools/skill_gap_audit.py --full`、`python _tools/module_classify.py --check`、`python _tools/two_layer_audit.py`。
3. 若 SKILL.md 新增 `## rXXXX` 小节，同步进 `references/knowledge-base.md`（KB 分片）或挂载索引，跑 `python _tools/skill_gap_audit.py --full --kb-diff origin/main` 确认 pre-push 通过。
4. 分阶段精确 `git add`（禁 `git add -A` 卷入并发进程产物），commit 前 `git fetch` + `git pull --rebase`（禁强推，push 失败一次即停）。
