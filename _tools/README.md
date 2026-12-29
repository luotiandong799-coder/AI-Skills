# WorkBuddy 工程工具层（`skills/_tools/`）

> 2026-10-12 全量部署：将吸收包中「仅规则层、无底层能力」的项落地为可运行工程。
> 2026-11-07 增补：`execution_intelligence.py`（EDG / GDR / CCS，HarnessMM 思想落地）。
> 所有工具低依赖，由 personal-ai-os / 主会话按需调用。规则层单源：`rules/07 §十`。

| 工具 | 能力 | 验证 | 依赖 |
|---|---|---|---|
| `memory_tx.py` | 记忆原子写 / 版本快照 / 回滚 / 跨副本同步状态 | ✅ 已验证 | 标准库 |
| `semantic_search.py` | 本地语义检索（chromadb 向量引擎） | ✅ 真语义+降级向量均验证通过 | chromadb + sentence-transformers（modelscope 镜像已落地 `models/`，自动检测启用） |
| `model_router.py` | 任务级模型路由决策 + 子任务 `model` 参数 | ✅ 已验证 | 标准库 |
| `context_budget.py` | 上下文动态预算裁剪（优先级序） | ✅ 已验证 | 标准库 |
| `guardian_precheck.py` | 运行时安全前置检查（No-Go 路径 / L2 确认门） | ✅ 已验证 | 标准库 |
| `capability_probe.py` | 「有没有这个能力」的唯一可核实口径：技能真身/junction 探测 · pip 包实装 · 同名资产副本查找 | ✅ 2026-12-09 三类误判场景实测（正例/负例均正确） | 标准库 |
| `ocr_tool.py` | 独立离线 OCR（图片不外传） | ✅ 已实测（RapidOCR，中文图识别通过） | `pip install rapidocr-onnxruntime pillow`（走 http://mirrors.aliyun.com/pypi/simple）；备选 paddleocr / Tesseract |
| `dag_scheduler.py` | 多 Agent DAG 状态机底座：依赖/就绪队列/并行分层/循环依赖检测/质量门禁/重试上限/检查点恢复 | ✅ 已验证 | 标准库 |
| `execution_intelligence.py` | EDG 编译校验 + Guard 求值 + GDR 决策复用 + CCS 执行证书账本 + Token 估算统计 | ✅ 自测 8/8 + 验收对照通过 | 标准库 |
| `eval/rsi_eval.py` | 受控技能自改进评测与晋升门禁：外置确定性判分 + train/val/holdout 隔离防泄漏 + **精确双侧 McNemar/符号检验 p<0.05**（Wilson 95% CI、效应量、Bonferroni/Holm 多重比较校正）与 lost=0 不劣化 + 截断/空响应判 error 与 split_sha256 绑定 + 防过拟合/作答模型一致性 + AFSS 静态闸（含字节增幅与纯文字保留率） + dry-run/CAS/原子写/回滚 + **V1/V2 双算子 mutate / evolve**（V2 改正文流程禁改 description、routing 卷零 LLM 预检拒绝、缺省 mutate_max_tokens=8000）+ **min_holdout 功效预检 rc=7（V2 缺省 12）+ strict_holdout 刷卷拦截 rc=8 + experiments.jsonl 全实验账本 + applications.jsonl 人审应用账本（record-application）与 v2_milestone_status 仅认 APPLIED 的连续 3 独立实验毕业判据（PROPOSED_PASS 为 dry-run 提案，对 applied 链中性，另计 proposed_consecutive 并列 awaiting_apply）**；支持外部 AI 离线作答 JSONL | ✅ 自测 **62/62** + 真模型 dry-run 拒判饱和增益实测 | 标准库（PyYAML 推荐） |
| `eval/failure_miner.py` | 失败分类器（五段式①）：只读 train/val；TRUNCATED→infra_truncation / JSON_PARSE_FAIL→format_error / 其余→infra_error 零 API 确定性分类；路由错选交独立 judge **多数票**（`--judge-votes` 默认 3，平票按 ambiguous）分 model_error / label_ambiguity / expected_wrong | ✅ 自测 6/6 + 真跑 route126_workbuddy-claw-wechat-send | 标准库 |
| `eval/test_miner.py` | 自动造题器（五段式②前半）：routing catalog → target + 近邻小目录（`--catalog-k`）→ 分批 LLM 出候选题（chunk=5 防截断）→ **只出题不判合格**（判定交 test_validator） | ✅ 自测 5/5 + 真跑 12 条候选 | 标准库 |
| `eval/test_validator.py` | 独立验题器（五段式②后半）：schema / 毒题注入 / 4-gram 0.78 去重 / 独立 judge 判歧义 / 真跑基线定难度（pass_rate ≥0.8 → too_easy 弃）→ 按 sha256 确定性切 train/val/holdout 组装动态挑战集 + `audit_suite` | ✅ 自测 7/7 + 真跑 | 标准库 |
| `eval/rsi_loop.py` | 五段式主循环（段⑤）：默认「失败分类 → 自动造题 → 独立验题 → 动态挑战集 → `auto_mutate` → `promote`」；传 `--challenge-suite` 时跳过 routing 造题链直接用预校准挑战集进 mutate（V2 正文卷必走）；`--mutation-level V2` 在 routing 卷零 LLM 停 `stop_v2_routing_body_invisible`；V2 缺省 `min_holdout=12`；输出带 `milestone` | ✅ 真跑 + V2 routing 预检零 LLM 拦截冒烟实测 | 标准库 |

| `sink_budget.py` | 超预算 SKILL.md 机械下沉（预算 TARGET=470 行 / BYTE_TARGET=22000 UTF-8 字节 / DESC_LIMIT=320 字符）：整节搬进本技能 KB、原位留合规索引行（全文见…）、description 超限折行+全文入正文末节；幂等 | ✅ 2026-12-06 全库 78 项缺陷清零实测 | 标准库 |
| `batch_sink.py` | 小节数本身超预算的巨型技能：连续下沉节合并为批量索引行（默认 40 节/行），保留头部主干节 | ✅ 同上（1514 节/780 节两例） | 标准库 |

## 诚实边界（不得宣称已解决）

1. **LocalSearch 真语义已落地**：sentence-transformers 多语言模型（paraphrase-multilingual-MiniLM-L12-v2，1.9GB）已通过 modelscope 国内镜像下载至 `skills/_tools/models/`，引擎自动检测启用，无需联网即可真语义检索（已验证排序正确）；字符 n-gram 降级向量保留作离线兜底。
2. **OCR 已可用但别当权威**：`ocr_tool.py` 默认 RapidOCR 后端（离线、模型随包），实测中文图可识别；单字仍有错（"拣"→"掠"），**关键字段（姓名/金额/日期/编号）必须人工复核**，不能直接引用。
3. **Model Router 主会话不自切**：仅生成路由建议 + 子任务 `model` 参数分派，受 WB 产品限制。
4. **Guardian 非进程级拦截**：规则 + precheck 形态，非系统级沙箱。
5. **执行智能引擎不代宿主跳过模型回调**：`plan` 只输出「该步是否需要模型重新判断」，真实跳过由宿主执行；`tokens_saved_estimate` 为估算口径（默认 1200 输入 + 300 输出/次），非实测计数。
6. **严格 RSI（无边界递归自改验证器/目标本身）仍未实现**；已落地的是**受控有界自精炼闭环**（2026-12-26，`_tools/eval/rsi_eval.py`）：验证器外置、train/val/holdout 物理隔离与改稿禁看 holdout、留出集 p<0.05 且 lost=0、默认 dry-run + 人审 `--approve-by` + CAS/回滚。2026-12-27 增补**可改层**：`mutate`（train/val 失败诊断 → LLM 出最小文本 edit → version 自增 → static_check → 候选）与 `evolve`（mutate → promote 一条命令闭环）——只改技能文本，验证器/门禁阈值/holdout 不可被改；**不造题**（考题仍人写；现存 12 套考卷 holdout 要么饱和、要么基线 ≥7/12 数学死锁，自动闭环实跑仍是拒判）。基线饱和时不强行改稿。2026-12-27 晚增补**造题链**（五段式②）与**主循环**（段⑤）：`test_miner.py`（自动造题，只出候选题）→ `test_validator.py`（独立验题：毒题/去重/歧义/难度校准 → 动态挑战集）→ `rsi_loop.py`（失败分类→造题→验题→`auto_mutate`→`promote` 一条龙，停止条件齐全）；`failure_miner.py` 负责失败分类（judge 多数票防抖）。验题器有**基线难度闸**：基线 pass_rate ≥0.8 判 `too_easy` 弃——现行路由题池（基线近饱和）仍可能 0 条入池（loop 记 `stop_too_few_accepted`），不得据此放松闸门。

## 用法

```bash
python memory_tx.py write <path> "<content>" --actor yt --note "重要更新" --source-type user --verified
python memory_tx.py list  <path>
python memory_tx.py rollback <path> [--vid V]
python memory_tx.py sync <path> <replica> <status>
python memory_tx.py status <path> [--set deprecated --reason "被取代"]
python memory_tx.py delete <path> --actor yt --reason "用户要求删除" --cascade "idx:foo,replica:bar"
python memory_tx.py dep <path> add "rules/07#M22"

python semantic_search.py <root> index  <file> [--st]
python semantic_search.py <root> search <query> [n] [--st]

python model_router.py "分析架构设计并给出多步推理方案"
python context_budget.py
python guardian_precheck.py "删除文件" "C:/Users/ph_skn1iy9n0rcu/Desktop/x"   # → deny
python guardian_precheck.py "执行支付"                              # → confirm_required

python capability_probe.py                              # 总览：技能根 junction / 技能数 / 关键包
python capability_probe.py --skill agent-reach            # 技能真装没装、真身在哪
python capability_probe.py --pkg PIL rapidocr_onnxruntime # 包实装状态
python capability_probe.py --find 技能库                   # 同名资产已有几份（拉取前必查）
python capability_probe.py --tool _tools/ocr_tool.py      # 工具脚本是否存在

python execution_intelligence.py selftest                            # 8 组内置用例
python execution_intelligence.py compile spec.json edg.json          # 结构/权限/参数三重校验
python execution_intelligence.py plan    edg.json facts.json          # GDR 五态判定
python execution_intelligence.py certify edg.json facts.json --ledger certs.jsonl
python execution_intelligence.py run     edg.json facts.json [--apply] [--write-facts out.json]
python execution_intelligence.py stats   certs.jsonl
python execution_intelligence.py schema

python _tools/eval/rsi_eval.py self-test                                  # 62 组离线门禁自测（含 V2/功效预检/防刷卷/里程碑）
python _tools/eval/rsi_eval.py audit-suite _tools/eval/suites/<suite>     # 考卷格式与跨集泄漏审计
python _tools/eval/rsi_eval.py promote --skill-dir <dir> --candidate <md> --suite _tools/eval/suites/<suite>  # 默认 dry-run
python _tools/eval/rsi_eval.py mutate  --skill-dir <dir> --suite _tools/eval/suites/<suite>   # 可改层：train/val 失败 → LLM 自动改稿
python _tools/eval/rsi_eval.py evolve  --skill-dir <dir> --suite _tools/eval/suites/<suite>   # 可改层闭环：mutate → promote
python _tools/eval/failure_miner.py --suite _tools/eval/suites/<suite> --skill-dir <dir> --judge-model qwen4-max   # 五段式①：失败分类（多数票）
python _tools/eval/test_miner.py   --suite _tools/eval/suites/<suite> --skill-dir <dir> --n 12 --out cand.json    # 五段式②前半：自动造题（不判合格）
python _tools/eval/test_validator.py --candidates cand.json --suite _tools/eval/suites/<suite> --skill-dir <dir> --out valid.json   # ②后半：独立验题
python _tools/eval/rsi_loop.py --skill-dir <dir> --suite _tools/eval/suites/<suite> --n 12 --min-accepted 4     # 段⑤：五段式主循环（默认 V1）
python _tools/eval/rsi_loop.py --skill-dir <dir> --suite <挑战集目录> --challenge-suite <挑战集目录> --mutation-level V2 --min-holdout 12 --strict-holdout  # V2 正文卷闭环（默认 dry-run）

# ---- 每日学习闭环（learning_loop.py；全局参数 --state-dir / --repo 放在子命令之前，默认即本机正式路径）----
python _tools/learning_loop.py selftest                                # 49 项全离线闭环自测
python _tools/learning_loop.py weakness --top-n 8 [--sync]             # 只读扫描当前主要薄弱点（--sync 同时写入问题池）
python _tools/learning_loop.py precheck --host workbuddy               # 默认按 2.5h 间隔放行（SKIPPED_TOO_SOON）+租约+日限；显式 --slots 可恢复固定窗口
python _tools/learning_loop.py heartbeat --run-id <id>                 # 续心跳（默认 TTL 40 分钟）
python _tools/learning_loop.py problem sync-sources                    # 从 eval ledger 与 skill_gap_audit 同步问题池
python _tools/learning_loop.py submit --manifest <外部m.json> --worktree <wt>  # 提交 DRAFTED 候选（自动关租约）
python _tools/learning_loop.py validate --candidate-id <cid>           # 独立进程 L1–L5 验收
python _tools/learning_loop.py integrate --candidate-id <cid> --approve-by policy:<名> --push  # 唯一写入者推 main
python _tools/learning_loop.py integrate --ingest-remote-branches --validate-pending --approve-by policy:<名> --push  # 拉取豆包候选分支并验收集成
python _tools/learning_loop.py track-usage --insight-id <ins> --task-id <t> --outcome positive  # 真实任务效果追踪
python _tools/learning_loop.py rescue-audit --repo <待审计库路径> --out <报告目录>  # 只读历史资产审计（绝不改原库）
python _tools/learning_loop.py report --period daily                   # 日报（含 V2 里程碑与薄弱点 Top5）
# 外部 AI（无本机 API）离线作答接入见 wb-skill-authoring/references/controlled-rsi-promotion.md §3.2
```

**dsh_sync.py** — DSH(DeepSeek Harness) 与 WorkBuddy 指令/技能一致性（2026-12-05 接入）：
```
python dsh_sync.py            # 同步 AGENTS.md 到 ~/.dsh/AGENTS.md + 打印技能一致性
python dsh_sync.py --check    # 只检查，漂移/重名/遮蔽即 exit 1（可挂巡检）
```
口径：DSH 技能根优先级 project-dsh 100 > project-agents 200 > custom 300 > user-dsh 400 > user-agents 500 > bundled 600；本机 customSkillDirs 指向 `ph_flr6bcc7dnd7\skills` 的 8 类目录，与 WB 共用同一物理源。

**decision_model.py** — 千问 Token Plan 决策模型封装（2026-12-05 接入，`/compatible-mode/v1/systemone`）：
```
python decision_model.py --items a.txt --criteria '{"pass":"正常讨论","spam":"广告导流"}'   # 多条并行二分类
python decision_model.py --json '{"state":...,"questions":...}'                        # 完整请求体
python decision_model.py --file req.json --raw                                         # 原样返回
```
口径：输出 choice / confidence / probabilities，无自然语言包裹；一次请求可混合 choice / noul / score。**不进 models.json**——返回结构非 OpenAI chat 协议，聊天客户端不兼容。实测 3 条判定 ≈148ms、423 tokens。

**skill_gap_audit.py** — 全库技能缺口硬门（2026-12-09 接入）：
```
python skill_gap_audit.py                                  # 结构硬缺口，exit 1
python skill_gap_audit.py --full --kb-diff origin/main      # 加三表与 KB 同步门
```
口径：硬失败只认 YAML 合法、name=目录名、description≤320（推荐≤260；>260 软告警）、无重名、无重复 H2、无本地断链、本次新增 r 条目已进 KB；行数 >500 与无 version 只告警。`pre-commit` 跑结构门，`pre-push` 跑全量门。

**harness_distill.py** — 个人 Harness 周蒸馏（2026-12-09 接入）：
```
python harness_distill.py                  # 只出提案，不改手册
python harness_distill.py --apply 1,3,5    # 用户点头后只并入选中的
```
口径：收件箱一行一条 `- [ ] 日期 | 成员 | 纠正/确认 | 内容 | 目标手册`；提案落 `inbox/_蒸馏提案_YYYY-MM-DD.md/.json`；未选中保持 `[ ]`，已并入标 `[x]` 留审计。

**proxy_dead_guard.py** — 死代理守卫（2026-12-19 接入，防豆包白屏复发）：
```
python proxy_dead_guard.py            # 检查并修复：ProxyEnable=1 且本地代理端口无监听 → 置 0 + WinINet 刷新
python proxy_dead_guard.py --check    # 只检查不改，死代理 rc=1（任务收尾自检用）
python proxy_dead_guard.py --quiet    # 无输出（计划任务用）
```
口径：`ProxyEnable=1` 且 `ProxyServer` 指向 127.0.0.1/localhost/::1 的端口、`socket.connect` 失败（失败后等 2s 重试一次，避免误杀「刚启动还没 listen」）→ 判死代理 → 置 `ProxyEnable=0` + `InternetSetOptionW(39/37)`；修复写日志 `ph_flr6bcc7dnd7//ph_k3k1qnpzntxv//主数据//logs//proxy_dead_guard.log`。计划任务 `WB_ProxyDeadGuard` 每 5 分钟跑 `pythonw ... --quiet`（LogonType=InteractiveToken）。规则出处 `rules/02`「Clash Verge」段。

7. **V2 受控改进已毕业（APPLIED-only；`graduated=true`，连续 3/3）**：`rsi_eval.py` 自测 62/62（以 `python _tools/eval/rsi_eval.py self-test` 实测为准）只证明门禁与统计防线逻辑正确；毕业只看 **APPLIED** 连续链：`--apply --approve-by` 精确字节发布，或已提交 `_tools/eval/ledger/applications.jsonl` 里的人审应用记录（`candidate_sha256` / `applied_sha256` / `human_revision` / `applied_commit`，由 `record-application` 校验 experiment_id、40 位 hex commit 且该 commit 触及目标技能）合并为 APPLIED。`PROPOSED_PASS` 只是 dry-run 提案，对 applied 链中性（另计 `proposed_consecutive`，未进 applied 链的列入 `awaiting_apply`）；同一 holdout 重复通过忽略；失败/拒判/回滚/坏时间戳打断链。2026-12-28 三条独立 holdout dry-run `PROPOSED_PASS`（`file-semantic-filing` v1.0.3 基线 0.6667→1.0 wins=8 p=0.00781；`caigou-procurement` v2.15.3 0.5→1.0 wins=12 p=0.00049；`local-file-dedup` v1.2.1 0.5→0.9583 wins=11 p=0.00098；均 num_comparisons=3、Bonferroni α=0.01667、lost=0、gate_relaxed=False、strict_holdout）经人工审查于 2026-12-28 13:31 以 commit `016003451889bad357ac0464a0dea508345f01c4`（r1637）落盘：filing 精确一致；dedup 人工删掉候选危险句「首选缺失则顺延到次优存在项」并收紧守卫；caigou 人工细化绿灯定义（后续隐私占位符脱敏不算应用差异）；三份候选经人审落盘为 live `SKILL.md` 并以 train/val 复验；失败的 `git-repo-recovery` 实验（基线 2 题截断判 incomplete 拒判）保留在账本未删，不计入 V2 pass。补记人审应用后 `v2_milestone_status()` 实测：`graduated=true`、`consecutive_independent_passes=3`、`proposed_consecutive=3`、`awaiting_apply=[]`；**毕业只代表这 3 个技能正文卷上受控增益成立，不等于「已证明通用能力提升」**。
8. **`learning_loop.py` 安全与信任边界（不夸大）**：
   - 本机 `OSFileLock` 与 `active_leases` 心跳租约只约束**共用同一 `--state-dir`** 的本机进程；跨机 `main` 一致性依赖「只有一台授权机执行 `integrate --push` + 非强推 fast-forward push（远端 CAS）」，不在不同机器间共享文件锁。
   - `writer_identity.json` 的 `authorized_host == socket.gethostname()` 是**流程防误写边界**（防豆包本地/其他会话/其他机器跑错写入命令），不是抵御本机恶意篡改的安全沙箱；`validate` 中的 `test_command` 在隔离临时 worktree 与超时内执行，但并非 OS 级沙箱，因此候选仍须经 `test_command` 审查或走 `eval_suite` 门禁。
   - Windows 无法直接远程改豆包云 VM（`/home/user/skills-work/AI-Skills`）的 `crontab` 或清掉其 32 ahead / 46 patch：本批已把执行令、候选分支自动 ingest/验收/集成通道与只读 `rescue-audit` 工具推送上 GitHub 并在本机/总线下达，**云 VM cron 修改与积压审计须豆包云端实例自行执行并用 `DOUBAO-ACK-20261228` 回执证据闭环**。
   - `dsh_sync.py` 已对宿主父目录不存在（如 `C:\Users\ph_skn1iy9n0rcu\.codex`）的目标记 `SKIP`（客户端已不在该路径），不再误报 FAIL；同时新增 0.23 全学习入口锚点与副本同源校验。
