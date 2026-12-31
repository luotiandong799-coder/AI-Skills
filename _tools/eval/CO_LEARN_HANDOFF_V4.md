# RSI v4 离线验收标准与 Step 6–8 接力简报（同步 DSH / WorkBuddy / Carbon / NEON）

- **基准分支**：`origin/feat/rsi-7pt-v4`（基线提交 `488a4515f` 及后续配套工具提交）
- **当前状态**：**Step 1–5 离线工程与真盲区题库整改全绿锁版**；在线状态仍为 **`REJECT`（`mode: "offline_audit"`）**，待 Step 6–8 在线实跑补齐。
- **核心宗旨**：用可复现的代码硬门禁定义「什么叫做好标准」，拒绝任何形式的克隆题、源码字符串假测试、空跳断言、自报哈希或 SHA256 代理伪造通过率。

---

## 一、已确立的工程红线与「好标准」标尺（全员对齐）

| 审查面 | 被淘汰的反模式（严禁复发） | 当前已落盘的硬标准（`feat/rsi-7pt-v4`） |
|---|---|---|
| **题库构建（维度 4）** | `copytree` 克隆 `real_v3_*`；选用 `references/` 为空或已整段抄回 `SKILL.md` 的饱和技能 | 20 套真 `references/` 盲区耦合卷（移出 `local-file-dedup`、`file-semantic-filing`、`git-repo-recovery`，换入 `si-safety`、`vi-fact-verification`、`ei-reliability`）；`verify_suites_v4.py` 强制 4-gram Jaccard `< 0.45`（实测 `0.0559`）、`kb_only_anchor` 在 `references/` 逐字存在且不在 `SKILL.md` 中、`audit_suite` 0 警告 |
| **改稿安全与省流（维度 2 & 5）** | 仅正则扫明文危险词、早停漏检安全、修不掉仍吐脏候选逼人手改字节 | `rsi_eval.py` 实现零宽字符剥离 + 安全锚点计数不降 `_check_safety_invariants`、`train` `losses >= 2` 跳过 `val` 快速剪枝、`select3` 安全早停闸门、`selfcheck` 结尾 Fail-Closed（仍违规置 `status="rejected_safety_invariant"`, `candidate_path=None`） |
| **测试真实性（Step 5）** | `assertIn(..., src)` 读源码字符串假单测、`if hasattr(...)` 静默空跳 | `test_rsi_7pt_patches.py` 100% 实调 `_run_one_attempt`、`auto_mutate`、`calibrate_holdout`、`validate_signoff`、`build_neon_bundle`，任何断言真跑行为路径 |
| **签字与防篡改（裁判防线）** | 只信任 JSON 里自报的 `matched: true`；用全史 `chain_breaks` 误杀 12-28 归档造成永久死锁 | `verify_carbon_signoff.py` 现场重算 ≥23 个冻结文件磁盘 SHA-256（含 20 套 `real_v3_*/holdout.json` + `swap_seeds.json` + `protected_tasks.json` + `canary_suite.json`）；`online_release_audit` 交叉调用 `rsi_eval.v2_milestone_status()` 校验 `independent_pass_chain` 最近 ≥3 条 0 人工改字与 SHA 一致 |
| **在线定标与预锁定** | 用 SHA256 哈希算命伪造 `0.43` 通过率的 `finalize_v4_pipeline.py`；拿只测 `train+val` 的 `check-seeds` 冒充定标 | 彻底删除 `finalize_v4_pipeline.py` 及假报告；改为 `calibrate_v4_holdout.py --online-execute`（真实 `holdout` `[0.30, 0.60]` 定标 + 预热共享 `rt/bc/` 缓存） |

---

## 二、当前四大本地门禁实测基线（全部 PASS）

1. `rsi_eval.py self-test`：**113/113 PASS**
2. `swap_runner.py self-test`：**182/182 PASS**
3. `unittest -v _tools/eval/test_rsi_7pt_patches.py`：**全量实调 PASS**
4. `verify_suites_v4.py`：**20/20 PASS**（`max_legacy_4gram_jaccard: 0.0559`、`clone_violations: []`、`kb_anchor_errors: []`、`audit_errors: []`）
5. `verify_carbon_signoff.py _tools/eval/carbon_signoff_v4_offline.json`：24 项真实磁盘 SHA-256 零漂移，按预期因离线阻塞项 `["d4-2", "d2-2", "d3-1"]` 返回退出码 `1`。
6. 冻结红线：`real_v3_*`、原 `swap_seeds.json`、`protected_tasks.json`、`canary_suite.json` 与 `4f84be242` 零改动；`_tools/secret_guard.py` 保持本地未跟踪未改动。

---

## 三、Step 6–8 在线接力分工与执行顺序（待配额恢复或备好 `models_live.json` 后执行）

### 1. 环境准备（0 密钥入仓）
- 复制 `D:\rsi_rt_v4\models_live.json.example` 为 `D:\rsi_rt_v4\models_live.json`，填入真实 OpenAI 兼容 `url`，通过系统环境变量提供 `RSI_ANSWER_API_KEY` 与 `RSI_PROPOSER_API_KEY`（`rsi_eval.load_model_cfg` 自动解析 `${ENV_VAR}` 与 `apiKeyEnv`）。
- 严格锁定 `answer_model` 一致，禁止跨臂换模型。

### 2. DSH / WorkBuddy 执行侧（隔离执行，不改冻结题库）
- **Step 6（`d4-2` 定标）** + **Step 7（`d2-2` 3 技能 0 人工改字节 `APPLIED`）** + **Step 8（`d3-1` 3 种子冒烟 → 16 种子断点续跑）**：
  - 先跑 Step 6 定标（可单独跑 `calibrate_v4_holdout.py --online-execute`，或由一键脚本编排）；
  - 完成 3 个不同技能的原字节 `promote --apply --approve-by <OWNER>`（绝不手改候选哪怕 1 个标点），使 `v2_milestone_status().graduated == True` 且 `independent_pass_chain` 最近 3 条全为 0 人工改字；
  - 运行一键闭环脚本先冒烟再跑满 16 种子：
    ```powershell
    .\_tools\eval\run_v4_online_closure.ps1 -ModelsJson "D:\rsi_rt_v4\models_live.json" -SmokeOnly
    .\_tools\eval\run_v4_online_closure.ps1 -ModelsJson "D:\rsi_rt_v4\models_live.json" -SkipCalibration
    ```
- **DSH 对攻隔离红线**：DSH 红蓝队只允许用于额外盲区探索，严禁写入 `suites_v4/` 或污染 `swap_seeds_v4_live.json` / `D:\rsi_rt_v4\live\`。

### 3. Carbon 合规裁判侧（在线验签）
- 复核 24 项磁盘 SHA-256、定标账本、毕业链与 16 种子 L3 swap 报告无异常后，签发 `_tools/eval/carbon_signoff_v4_live.json`（`mode: "online_release_audit"`, `verdict: "PASS"`）；
- 校验硬命令必须退出码 `0`：
  ```powershell
  ph_dm0gehovr89g\skills\envs\default\Scripts\python.exe _tools/eval/verify_carbon_signoff.py _tools/eval/carbon_signoff_v4_live.json
  ```

### 4. NEON 最高档终审侧（只读交叉复核）
- 一键打包全部实盘证据（自动生成 JSON 证据包与含终审提示词的 Markdown 单文件）：
  ```powershell
  ph_dm0gehovr89g\skills\envs\default\Scripts\python.exe _tools/eval/pack_neon_review_v4.py --require-ready
  ```
- 将 `D:\rsi_rt_v4\neon_review_bundle\neon_review_packet_v4.md` 喂给 NEON 最高档，仅在程序硬门禁、Carbon `PASS` 与 NEON `APPROVE_FOR_HUMAN_MERGE` 三方完全一致时，由人工拍板合入 `main`。
