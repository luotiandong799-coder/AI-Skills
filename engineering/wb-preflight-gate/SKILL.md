---
name: wb-preflight-gate
description: 高成本/多步操作动手前的双闸预检：闸一先算数学天花板（把验收数字对现实数据，不可达即停不烧额度），闸二再跑最小真跑冒烟（最小种子走全链路验算子可赢+链路零错+成本可承），全过才放行放大。适用：高额评测/基准/swap、批处理、迁移、学习任务、自动化流程，或用户说『先试试水/能跑通吗/先算算/划不划算/小样/冒烟』。不适用：低成本可逆操作、单步小改动、无数值验收线的写作研究任务（无需闸门，转 wb-agent-evaluation 或直接做）。
version: 1.0.1
agent_created: true
module: VI
modules: VI,OI
---

# 高成本操作动手前先过双闸：先算天花板，再跑最小冒烟

对任何要烧额度/时间/不可逆资源、且带数值验收线的操作，动手前依次过两道闸；任一闸不过就停手报用户，不得擅自放宽参数绕过。

## 闸一 · 数学天花板预检（不花一分钱）

1. 把验收数字摆出来：目标是什么数字、判定公式是什么（写清每条验收线的来源与口径）。
2. 把现实数据对上：按精确双侧配对检验算三数并写清来源路径——`alpha_adj = alpha / num_comparisons`（Bonferroni，默认 alpha=0.05、num_comparisons=1）、`d_min = min{k : exact_paired_p_value(k, 0) < alpha_adj}`（lost=0 时最小净胜不一致对数，即官方 `min_discordant_wins_for_alpha(alpha_adj)`：alpha_adj=0.05 时 d_min=6，alpha_adj≈0.01667 时 d_min=7）、`W_max = n − baseline_pass`（基线错题数，即 lost=0 下候选最多可赢题数）。核对只用官方 `_tools/eval/rsi_eval.py` 的 `exact_paired_p_value` / `min_discordant_wins_for_alpha`（单源，禁自造统计器，禁沿用旧 α=0.05 的 d>=6 覆盖多重比较场景）。
3. 判可达：必须同时满足 `W_max >= d_min` 且 `W_max >= 净增目标` 才放行；否则判数学不可达并停手，报「W_max / d_min / 净增目标 / 缺口」四数，把缺口只能靠放宽哪条线或补哪类资产列成方案交用户等裁决；禁在不可达时烧额度硬凑。示例：holdout=24、基线 18/24、num_comparisons=3 时 W_max=6 < d_min=7，不可证提升；基线错题仅 1-2 道同理。
4. 天花板从真实数据来，不从记忆来：数字以当场实测与磁盘产物为准（引用文件路径+数值），并复核 alpha、num_comparisons 与作答模型一致。

## 闸二 · 最小真跑冒烟（花小钱验证全链路）

1. 构造最小种子：取能代表全链的最小规模（如 swap 只跑 4 个目标种子、每臂限 1-2 个候选），保留与全量一致的优先级、目录、账本、判定代码、观测路径。
2. 四个验收点：全链跑通（进-判-落账本）、管线零错（pipeline_errors==0）、算子可赢（存在真实晋升案例）、成本可承（实测 token/额度记档）。
3. 冒烟只给 go/no-go，不碰真身：失败不动任何真实产物与冻结资产，回到方案层重构；得不出结论就终止并报数；通过也只代表放行，不代表最终结论。
4. 放大前查缓存：核对关联读写的源哈希与新鲜度，防旧缓存被当新证据；冒烟记录带产物路径与校验值。

## 与相邻技能的分工（防抢触发）

| 场景 | 转哪 |
|---|---|
| 评测/基准门禁细则与统计门（McNemar/Wilson/怀档等 RSI 口径） | wb-agent-evaluation |
| 用户点名的整批执行纪律（零省略/换路径/根因诊断） | wb-execute-discipline |
| 任务停止条件、权限分级、清理收尾（0.11） | meta/personal-ai-os |
| 多 agent 轮换造题/作答/交叉复核环比 | multi-agent-duel-rotation |
| 评审门与改动视图契约 | wb-review-gate |

## 证据案例（2026-12/2027-01 实拉）

- 闸一样例：v4b 定标 20 套仅 4 套入 [0.30,0.60]，数学上限 13，目标 >=16 不可达 - 停手交裁决（D:\rsi_rt_v4\online_logs\S1_summary.json）。
- 闸二样例：swap 对 4 个 0.50 种子双臂冒烟，平 4 局 p=1.0，pipeline_errors=0，且存在真晋升（credential-scoping V1/V2 双 PROPOSED_PASS）（D:\rsi_rt_v4\live\smoke4\smoke4_summary.json）。
- 换操作时换用该操作自己的数字与产物，不照抄上述数值。