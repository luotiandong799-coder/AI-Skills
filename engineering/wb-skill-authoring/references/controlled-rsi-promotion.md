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
| 统计显著 | holdout 精确双侧配对置换检验 `p < 0.05`（默认 alpha=0.05），净增 ≥1；基线 pass 丢失 `lost ≤ 0` | `compare_runs` |
| 不完整拒判胜 | 任一侧 run 存在 error（网络/HTTP/超时/`finish_reason=length` 截断/空响应）→ 直接拒判胜；外部作答 `null`/`error` 计入 `errors`、缺 id/多未知 id/重复 id/非字符串 `response`/`split_sha256` 不符直接拒收；`compare_runs` 校验 `split_sha256` 与 `max_tokens` 一致 | `call_llm` / `run_from_answers` / `compare_runs` |
| 同作答模型对照 | 基线与候选必须由同一模型作答；JSONL 逐行必填 `"model"`（禁部分行缺失），不一致直接拒比并在账本标 `provenance: self_reported` | `responder_model` 校验 |
| 静态+合规闸 | SKILL.md ≤500 行、行数与字节增幅均 ≤20%（字节 +128B buffer）、CRLF=0、U+FFFD=0、semver 递增、name/module/modules 不变、代码/路径 token 或纯文字核心行保留率 ≥80%；description ≤320 字（AFSS 硬顶，>260 软告警）、无尖括号/营销禁用词、含中文与明确触发/负向边界（无单字「非/仅」误放行，对齐 `skill_gap_audit.py`）；包内 `.py` 在隔离临时副本编译通过 | `static_check` |
| 人审 + 原子晋升 | 默认 dry-run 只出 `PROPOSED_PASS`；`--apply` 必须带 `--approve-by`；写前 CAS 校验 live sha256 未被并发改动 → preimage 快照 → `os.replace` 原子写 → 写后 sha 校验失败自动回滚 | `promote` |

## 3. 命令速查（在 `D:\腾讯AI\skills` 下执行）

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
```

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
| ⑤ 主循环 | `_tools/eval/rsi_loop.py` | `FM.mine → TM.mine → TV.validate → TV.assemble_challenge_suite → R.auto_mutate → R.promote`；停止条件：`max_rounds` / `stop_mine_empty` / `stop_too_few_accepted` / `stop_suite_audit_failed` / `stop_mutate_*` / 连续被拒 `max_rejects` / `proposed_pass` / `promoted` | 全走既有门禁（holdout 零退化 + p<0.05 + `--approve-by` 人审 + CAS 回滚）；账本 `ledger/loop_runs.jsonl`；候选与验题报告 `ledger/loop_artifacts/<ts>/` |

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
