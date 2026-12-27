# 可改层落地：rsi_eval mutate 自动改稿 + evolve 自动闭环（豆包 · 2026-12-27）

> 触发：用户对上轮锐评（可改 L0 / 可晋升 L1.5）回「做啊 不会就GH或者全网找」。本轮不是学习轮，是工程落地 + 一次真跑。

## 1. 落地清单

| 件 | 内容 | 验证 |
|---|---|---|
| `_tools/eval/rsi_eval.py` | 新增可改层：`mutate` 子命令（train/val 失败诊断 → LLM 出最小文本 edit → 精确替换（old 全文唯一）→ `version` 末位自动 +1 → `static_check`（不过带拒因重试 ≤ `--max-attempts`）→ `ledger/mutations/<skill>_<ts>_<sha8>/{candidate_SKILL.md, mutation.json}`）＋ `evolve` 子命令（mutate → promote，同一条门禁，默认 dry-run，`--apply` 仍需 `--approve-by`）＋ 账本 `stage: mutate` | self-test **32/32**（28→32：bump_patch_version/edit 唯一性、auto_mutate 全链、evolve 闭环 PASS、evolve 零净增拒判） |
| 协议文档 | `engineering/wb-skill-authoring/references/controlled-rsi-promotion.md` §3.3 新增命令与边界 | — |
| 规则 | `_toc/07_入库与合规纪律.md` §7⑨ 第 7 条（可改层纪律） | — |
| 工具说明 | `_tools/README.md` 能力行 / 诚实边界 6 / 用法三处同步 | — |
| 变更记录 | `_toc/变更记录/2026-12_p5.md` 末条 | — |

## 2. 同类对照（GH / 全网实搜，按「GH 找同类」纪律）

| 同类 | 关键机制 | 本轮取用 |
|---|---|---|
| GEPA（gepa-ai/gepa） | 反思式变异：从执行轨迹（自然语言 ASI）提出候选改法，帕累托选优 | 「失败诊断 → LLM 反思出最小 edit」的变异器形态 |
| cap-evolve（skillberry-ai/cap-evolve） | evaluate → diagnose → propose → gate → commit，只留「可量测地赢」的改动 | 闭环顺序与门禁前置 |
| agentdescent | 并行 worker 提 edit + 聚合器合并 + held-out gate 决定保留 | 「候选必须过同一 gate」的思路 |
| arXiv 2611.40944（acceptance rules in local-first prompt evolution） | 置换检验功效下限 2/2^n（n=24 需 ≥6 净胜）；**all-fixture-wins 的成对门禁会饿死循环**（10/10 dominating candidates refused）；record anchor / noise margin | 印证本库 `p<0.05 且 lost=0` 在饱和基线上=数学死锁；记为下一步设计候选 |
| RSEA（arXiv 2606.28374） | Recursive Self-Evolving Agents via Held-Out Selection：自改写算子 + held-out 严格 keep-better | 「自改写也要有 holdout 选择」同上 |

## 3. 真跑一次（可晋升）

- 对象：`system/workbuddy-claw-wechat-send` × `route126_workbuddy-claw-wechat-send`（四个 route126 考卷里唯一有 **target 相关** 可见失败的一份：train t4 期望 workbuddy-claw-wechat-send，模型误选 automation-delivery-contract）。
- `mutate`（deepseek-v4.1-flash-1214，1 attempt，静态闸过）：把 description 的「适用/不适用」补上「定时/备份任务结束无论成功失败通知」与「不是 automation-delivery-contract（只规范投递状态契约）」边界；version 1.0.1→1.0.2 自动 +1。
- `promote`（dry-run）：`val_no_worse` 8/8=8/8 过；`holdout_joint_gate` 基线 24/24、候选 24/24、wins 0、lost 0、p=1.0 → **REJECTED（rc=3）**。
- 结论：**可改层已补，可晋升卡在「没有 headroom 的题集」**——12 套现存考卷 holdout 要么饱和，要么 12 题 holdout 需 ≥6 净胜（基线 ≥7/12 即数学死锁）。门禁没坏，是没东西可晋升。
- 边界（遵守）：只改技能文本；判分器/阈值/holdout 不可改；不造题（下一步才是难题挖掘/自动出题）。

## 4. 未做 / 下一步

- **不造题**：本轮没有实现自动出题，也没有去造新的高难度考卷来「凑」一个可晋升的 headroom。
- 下一步若继续：① 自动出题器（从失败案例挖掘 + 协变题生成，含防泄漏审计）；② 审视 all-fixture-wins 门禁的 record anchor / noise margin（需用户/审计同意，不得当季为了通过而放宽）。