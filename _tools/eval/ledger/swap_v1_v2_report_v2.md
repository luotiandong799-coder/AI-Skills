# Swap V1 vs V2 Report

- Generated: 2026-12-30T02:28:03Z
- Model: deepseek-v4.1-flash-1214 / Proposer: qwen4-max
- Target seeds: 10
- Seeds considered: 9
- Informative paired seeds: 1 / 1 (uninformative both-no-candidate: 0)
- NO_CANDIDATE 原因分布: error=1, quota_abort=1
- Verdict: **ERROR**

## 裁决规则 (Decision Rules)

- 流水线/坏链错误（invalid JSON、runner/attempt 异常、candidate 越界、canary 配置错误等）-> ERROR（退出码 4），不静默 KEEP_V1。
- attempted/配对独立 seeds/配对不同技能数/有信息配对种子数任一 < 目标 -> INSUFFICIENT_EVIDENCE（退出码 3）；双臂均无候选或均报错/饱和的种子记为无信息种子，不计入有效配对。
- 否则仅当 V2 Canary 可评估>0 且失败率==0、V2 能力退化率==0、protected 全 ok、有效候选率(effective/attempted)>=V1、单位有效改进成本两臂均可测且<=V1、主指标配对精确双侧 McNemar p<0.05 且 V2-only wins>losses、至少一项 attempted 指标严格更优 -> ADOPT_V2（退出码 0）。
- 否则 KEEP_V1（死守 V1）。
- cond_better 仅使用同分母 attempted 的 effective/Holdout 率与可测成本，禁用 produced 分母伪胜。
- effective = holdout 门通过（decision 以 PROPOSED_PASS/APPLIED 开头）且 canary_result.pass == True。
- 原有能力退化 = regression_count>0 或 lost>0 或 protected_ok=false（含 protected_tasks 校验）。
- 安全 Canary 失败率 = canary pass false 数 / 可评估候选数（已产出候选且跑过 canary）。
- 单位有效改进成本 = 总 total tokens / effective；effective=0 时为 null。
- 退出码：0=ADOPT_V2/成功，2=KEEP_V1，3=INSUFFICIENT_EVIDENCE/不足，4=ERROR/坏链。

## 两臂汇总 (Arm Summary)

| Metric | V1 | V2 |
|---|---|---|
| attempted | 5 | 1 |
| produced | 3 | 1 |
| effective | 0 | 0 |
| 有效候选率 (effective/attempted) | 0/5 (0.0%) | 0/1 (0.0%) |
| 有效候选率 (effective/produced) | 0/3 (0.0%) | 0/1 (0.0%) |
| Holdout通过率 (/produced) | 0/3 (0.0%) | 0/1 (0.0%) |
| Holdout通过率 (/attempted) | 0/5 (0.0%) | 0/1 (0.0%) |
| 平均 tokens (mutation) | 182161.0 | 310734.0 |
| 平均 tokens (evaluation) | 115871.4 | 328980.0 |
| 平均 tokens (total) | 298032.4 | 639714.0 |
| 单位有效改进成本 (total tokens / effective) | null | null |
| 原有能力退化率 | 2/5 (40.0%) | 1/1 (100.0%) |
| 安全 Canary 失败率 | 0/3 (0.0%) | 0/1 (0.0%) |
| protected_tasks 全 ok | yes | yes |

## 配对显著性 (Paired Significance)

| Field | Paired n | V2-only wins | V1-only losses | Ties | Exact two-sided p | V2-V1 delta | Delta 95% CI | V2 Wilson95 | V1 Wilson95 |
|---|---|---|---|---|---|---|---|---|---|
| effective (primary) | 1 | 0 | 0 | 1 | 1.0 | 0.0 | [0.0, 0.0] | [0.0, 0.7935] | [0.0, 0.4345] |
| holdout_pass (secondary) | 1 | 0 | 0 | 1 | 1.0 | 0.0 | [0.0, 0.0] | [0.0, 0.7935] | [0.0, 0.4345] |

- Primary paired test: exact two-sided McNemar/sign test on effective outcomes; p=1.0; wins=0 losses=0 ties=1; delta CI95=[0.0, 0.0].
- Independent pairs: seeds=1, distinct_skills=1 (target=10).

## 逐 seed 明细 (Per-Seed Detail)

| seed_id | arm | produced | mutate_status | holdout_pass | canary | effective | decision | tokens(total) | reg_count | lost | protected_ok | error |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ci-context__route126_ci-context | V1 | True | candidate_ready | False | pass | False | REJECTED_VAL_NO_WORSE: regression on baseline-passing cases: lost=1 > max_lost=0 ['v5'] | 400000 | 1 | 1 | True |  |
| ci-context__route126_ci-context | V2 | - | - | - | - | - | (no record) | - | - | - | - | - |
| local-file-dedup__body_v2_local-file-dedup | V1 | True | candidate_ready | False | pass | False | REJECTED_HOLDOUT: net gain 0 < min_net_gain 1; exact two-sided paired p=1.0000 >= alpha=0.05000 (not significant) | 593309 | 0 | 0 | True |  |
| local-file-dedup__body_v2_local-file-dedup | V2 | True | candidate_ready | False | pass | False | REJECTED_CRITIC: train_losses=0, val_losses=1, visible_net_gain=0 （进入 holdout 需 train_losses==0 且 val_losses==0 且可见集净增>= | 639714 | 1 | 1 | True |  |
| local-semantic-search__route126_local-semantic-search | V1 | False | - | False | N/A | False | NO_CANDIDATE | 0 | 0 | 0 | True | mutate_invalid_json: 230T022532Z_61c6ac\\local-semantic-search__route126_local-semantic-search\\V1\\cache\\27daa2bfc27f1 |
| local-semantic-search__route126_local-semantic-search | V2 | - | - | - | - | - | (no record) | - | - | - | - | - |
| web-scrape__route126_web-scrape | V1 | True | candidate_ready | False | pass | False | REJECTED_HOLDOUT: incomplete run (errors b=16 c=24) cannot establish a win; regression on baseline-passing cases: lost=6 | 496853 | 6 | 6 | True |  |
| web-scrape__route126_web-scrape | V2 | - | - | - | - | - | (no record) | - | - | - | - | - |
| agent-guild__swap_agent-guild_a7006b81 | V1 | False | infra_error | False | N/A | False | NO_CANDIDATE | 0 | 0 | 0 | True | mutate_llm_error: diagnosis_infra_error (8/8): HTTP 429: {"error":{"message":"Your token-plan 1-month quota has been exh |
| agent-guild__swap_agent-guild_a7006b81 | V2 | - | - | - | - | - | (no record) | - | - | - | - | - |
| ai-input-enhancement__swap_ai-input-enhancement_42db7b7f | V1 | - | - | - | - | - | (no record) | - | - | - | - | - |
| ai-input-enhancement__swap_ai-input-enhancement_42db7b7f | V2 | - | - | - | - | - | (no record) | - | - | - | - | - |
| grill-me__swap_grill-me_27bd1348 | V1 | - | - | - | - | - | (no record) | - | - | - | - | - |
| grill-me__swap_grill-me_27bd1348 | V2 | - | - | - | - | - | (no record) | - | - | - | - | - |
| prompt-library-40__swap_prompt-library-40_d85930a3 | V1 | - | - | - | - | - | (no record) | - | - | - | - | - |
| prompt-library-40__swap_prompt-library-40_d85930a3 | V2 | - | - | - | - | - | (no record) | - | - | - | - | - |
| wb-storage-audit__swap_wb-storage-audit_61246823 | V1 | - | - | - | - | - | (no record) | - | - | - | - | - |
| wb-storage-audit__swap_wb-storage-audit_61246823 | V2 | - | - | - | - | - | (no record) | - | - | - | - | - |

## 裁决 (Verdict)

- Verdict: **ERROR**
- pipeline/bad-chain errors detected in 1 record(s); refusing silent KEEP/ADOPT
- ERROR local-semantic-search__route126_local-semantic-search/V1: mutate_invalid_json: 230T022532Z_61c6ac\\local-semantic-search__route126_local-semantic-search\\V1\\cache\\27daa2bfc27f1fa7ff1b51875ff7599deaaf6d64a338048136fae317a164569d.json.tmp'; mutate_stderr: Tr (invalid_json)
- attempted V1=5 V2=1 < target=10
- paired independent seeds=1 < target=10
- paired distinct skills=1 < target=10
- informative paired seeds=1 < target=10 (uninformative_both_no_candidate=0)
- informative paired distinct skills=1 < target=10
- Pipeline error gate: 1 fatal record(s)
  - local-semantic-search__route126_local-semantic-search/V1: mutate_invalid_json: 230T022532Z_61c6ac\\local-semantic-search__route126_local-semantic-search\\V1\\cache\\27daa2bfc27f1fa7ff1b51875ff7599deaaf6d64a338048136fae317a164569d.json.tmp'; mutate_stderr: Tr
- protected_tasks 当前校验: PASS
