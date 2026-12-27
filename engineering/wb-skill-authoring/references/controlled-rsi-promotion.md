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
