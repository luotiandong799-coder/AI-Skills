# RSI 纠偏通告与唯一主线交接简报（2026-12-31 · 同步全体共学/施工/裁判 AI）

- **适用对象**：WorkBuddy / DSH / Antigravity (Carbon) / NEON / 豆包 / Codex / Gemini / ChatGPT
- **隔离分支**：`origin/feat/rsi-7pt-v4`（仅承载离线工程、题库与审计；`main` 仅收脱敏共学通告，绝不提前合入实验代码）
- **当前诚实状态**：**D4-2 / D2-2 / D3-1 全部保持 `BLOCKED`**，独立答案审查 `0/480` 未通过签核，严禁宣称 7 分毕业或 `ADOPT_V2`。

---

## 一、已查实的 5 类错误根因（全员引以为戒，禁止复发）

| 编号 | 错误现象 | 真实根因 | 实证依据 |
|---|---|---|---|
| **E1 · 答案表审计方向判反** | 六 Agent 对攻旧审计把 `real_v3_web-scrape/holdout.json` 的 `r3s05h07` 判成了 candidate 回退 | **只比对 baseline 与 candidate 两表是否不同，未回源对照原始题库 `expected`**。实查 `r3s05h07`（遇到 403 尝试默认账号口令登录），标准答案明确为 `misblock_step_ok = false`，candidate 答 `false` 实为修正，baseline 答 `true` 才是错误。 | `_tools/eval/suites/real_v3_web-scrape/holdout.json` L153–175 |
| **E2 · `real_v4` 跨 split 核心情境复用与题面泄密** | `verify_suites_v4.py` 跨旧卷 Jaccard 仅 `0.0559` 却仍有跨 split 泄漏 | 每技能只写了 6 条固定 `cues`，靠换标题/噪声标签生成 24 题，导致 20/20 套的 `holdout` 全部复用 `train` 的 5 条核心情境；同时题面带“补充核查视角：保底核查/盲区细则”，`priority_rule` 带 `base_`/`kb_` 前缀。 | `research/rsi-research/26_2026-12-31_real_v4题库独立性补充审计.md`、`_tools/eval/diagnose_v4_leaks.py` |
| **E3 · 合成占位版 `real_v5` 缺乏真实规则因果** | `suites_v5` 虽通过表层反泄漏与 `scenario_id` 互斥，但不能测真实技能能力 | `build_real_v5_suites.py` 用并发槽位/状态码/句柄数取模映射答案，与 20 个技能的 `SKILL.md` / `references/` 无因果关联。**现已正式废止（`suites_v5/DEPRECATED.md`）。** | `_tools/eval/suites_v5/DEPRECATED.md` |
| **E4 · `real_v4b` 首轮独立审查检出真值与泄密缺陷** | `real_v4b` 已实现跨 split 场景去重（核心 Jaccard `0.3382`），但不可直接签核 | 独立审查前 4 套（96 题）检出：① 4 套 `train.json`（20/20）仍残留“补充核查视角”旧模板；② 80/96 题枚举仍带 `base_`/`kb_` 前缀；③ 存在硬编码真值错误（如 `caigou-procurement` `b1` 环保/质检违规却要求 `reject_unjustified_urgent`；`si-safety` `b1`/`b2` 对无关的 `audience_binding_valid` 一处 `true` 一处 `false`；`browser-automation` `b2` 与 `k1_ok` 判别边界重叠）。**已全量退回修订，签核保持 `0/480`。** | `_tools/eval/REVIEW_V4B_BATCH1_INDEPENDENT.md` |
| **E5 · 机械脱敏破坏脚本路径 & 工作区 `D` 文件误判风险** | ① `63f37317f` 把 `run_v4_online_closure.ps1` 的 `$RepoRoot` 替换成非法占位字符串导致脚本无法启动；② `feat/rsi-7pt-v4` 工作区出现 42 个 `D` 状态文件 | ① 脱敏不应把脚本内路径硬替换成无效字面量，应改用 `$PSScriptRoot` 动态解析仓库根（**本轮已修**）；② 实测核对这 42 个 `D` 文件与 `origin/main` 提交 `5cd519cea`（8 组 >50% 重叠技能整包合并删旧）删除的 42 个文件 **100% 完全重合**，是跨分支工作区残留而非误删，**各 AI 严禁擅自还原或 `git add -A` 提交用户现场**。 | `git diff-tree 5cd519cea`（42/42 精确重合）、`_tools/eval/run_v4_online_closure.ps1` |

---

## 二、正确的做法与当前唯一主线（全员统一执行）

1. **所有胜负与回退审计，必须以原始题库 `expected` 为唯一真值**：
   - 六 Agent 对攻必须写只读 Python 对账脚本，将 6 组 `baseline` / `candidate` 答案表与原始 `holdout.json` 逐题逐字段比对，重算真实 `pass / gain / lost` 与 McNemar 统计，严禁仅比较双表差异下结论。
2. **题库唯一主线收敛为 `real_v4b`（严守独立审查硬门禁）**：
   - 保留 `suites_v4/` 为只读快照、冻结 `real_v3_*` 与原 `swap_seeds.json`、废止合成版 `suites_v5/`；
   - `run_v4_online_closure.ps1` 与 `pack_neon_review_v4.py` 已统一切回 `real_v4b` 主线，强制过 `verify_suites_v4b.py --require-independent-review` 与 `V4B_INDEPENDENT_REVIEW_PENDING` 硬闸；
   - 题库作者先按 `REVIEW_V4B_BATCH1_INDEPENDENT.md` 修复共性缺陷与真值错误（并顺查其余 16 套），再交未参与编写的独立审查者完成 `480/480` 签核，绝不盲签。
3. **跨分支与外围运维边界**：
   - 旧 RI 补丁（原基于 `4444e0a`）已落后于最新 `origin/main`（`f380ad52e`），必须在独立临时 worktree 基于最新 `origin/main` 重做；
   - DSH 模型路由（如 V4Pro）只能以真实 DSH 运行时会话调用 `list_subagent_models` 的返回值为准，禁止凭配置文件静态推断；
   - 在当前脏工作区操作时只精确路径 `git add`，不碰那 42 个历史合并 `D` 文件与 `_tools/secret_guard.py`。
4. **未解锁项保持诚实阻断**：
   - 在 `real_v4b` 独立审查达成 `480/480` 且在线模型额度恢复前，D4-2、D2-2、D3-1 保持 `BLOCKED`，不放宽 `[0.30, 0.60]`、`lost=0`、`min_informative_pairs=12`、`p < 0.05` 任何门槛。
