# 给 `real_v4b` 题库作者的精确返工指令（基于全 20 套 / 480 题独立审查）

- **依据**：[REVIEW_V4B_BATCH1_INDEPENDENT.md](./REVIEW_V4B_BATCH1_INDEPENDENT.md) + [REVIEW_V4B_FULL_20SUITES_INDEPENDENT.md](./REVIEW_V4B_FULL_20SUITES_INDEPENDENT.md)
- **当前状态**：全 20 套（480/480 题）已退回修订，`answer_review_v4b.json` 保持 `0/480` 未签核；旧 `suites_v4/` 保留只读快照，合成版 `suites_v5/` 已废止，`real_v4b` 是唯一主线。
- **目标**：一次性根除架构性模板硬伤与逐套真值错配，产出可真正过 `480/480` 独立审查的 `real_v4b` v2 重建版（严禁改动 `real_v3_*`、原 `swap_seeds.json`、`protected_tasks.json`、`canary_suite.json` 及 `suites_v4/`）。

---

## 一、5 项全库必改架构改造（先改架构，再重建 20 套）

1. **彻底清零 `train.json` 泄密旧模板（100/100 题）**：
   - 停止从旧 `build_real_v4_suites.py` 复用 `train` 外壳；
   - 将全部 20 套的 100 道 `train` 题改写为与 `val`/`holdout` 相同风格的干净自然场景，**严禁**出现 `【巡检记录...】`、`补充核查视角`、`保底核查`、`常规保底`、`盲区细则一/二`、`细则一合规对照` 等元提示词；
   - 同步清理 `holdout` 中直泄结论的个案（如 `powershell-windows-cli` `v4b-10-2db5243f815214b6`“系统按全量替换删除了其余三项”、`web-scrape` `v4b-16-c96c485b77e08c28`“应记录为传输层错误”）。
2. **去除 `priority_rule` 的 `base_`/`kb_` 泄密前缀（372/480 题）并消除类间撞车**：
   - 将所有枚举值改为中性业务动作/原则名（严禁任何枚举含 `base_` 或 `kb_` 前缀）；
   - **禁止**让 `b2` 与 `k1_ok`/`k2_ok`（或 `k1_bad` 与 `k2_bad`、`b1` 与 `k2_bad`）在全部业务字段上完全一致、仅靠 `priority_rule` 标签区分。要么合并等价正常态并扩大可判别业务维度，要么让每个目标类别在具体业务字段取值上**必然可区分**。
3. **停止对未提及维度硬编码真值——全面引入 `not_applicable` 或补齐完整上下文**：
   - **禁止**沿用旧 `SKILL_SPECS["enums"]` 把 4 个正交维度强行绑定到单一局部场景上。
   - 二选一（推荐方案 A）：
     - **方案 A（三态/显式不适用）**：凡某道题场景未涉及的维度（如 `si-safety` 删照片题不涉及 OAuth 受众、`wb-code-review` 薄封装题未提及跑测试、`wb-subagent-delegation` 拆分题未提租约或签名），将其枚举/类型显式设为 `not_applicable` / `unknown_unverified`（布尔型改为 `string(valid|invalid|not_applicable)`）；
     - **方案 B（全维度显式背景）**：每道题干明确交代全部 3–4 个字段的真实客观状态，使每个字段取值都能严格由题面 + 对应技能/KB 条款唯一推出。
4. **题目 JSON 严格收敛为标准 5 键**：
   - `suites_v4b/*/train.json`、`val.json`、`holdout.json` 每条记录只保留 `id`、`prompt`、`fields`、`expected`、`field_types` 5 个键；
   - `scenario_id`、`scenario_signature`、`scenario_core_hash`、`scenario_facts`、`answer_basis`、`requires_kb`、`review_status`、`case_kind`、`priority_conflict` 统一存放在 `provenance_v4b.json` 与 `scenario_manifest_v4b.json`，不夹带进考题 JSON。
5. **补齐双规则优先冲突耦合题（修复 `priority_conflict == 0/480`）**：
   - 每套在 `val`（建议 2 题）与 `holdout`（建议 2 题）构造“同时出现正文硬红线违规与 KB 次级特征”的耦合场景，且**绝不在题面写出“先判保底再判细则”提示语**，用于真实检验 V1 盲改误伤与 V2 自查修复的代差。

---

## 二、逐套必修硬错与矛盾清单（防止漏修）

| 序号 | 技能 | 必须修复的具体真值 / 逻辑错误 |
|---:|---|---|
| 01 | `si-safety` | 修复 `b1`/`b2`/`k2_bad` 对未提及的 `audience_binding_valid` 任意硬编码 `true`/`false`（改 `not_applicable` 或补足 OAuth 上下文）。 |
| 02 | `academic-deai-polish` | 所有 `zh_track` 题干必须显式标明中文稿件语种；`k1_ok`/`k2_ok` 正常结构段落不再硬套 `keep_data_intact`（拆分数据保真与段落润色动作）。 |
| 03 | `browser-automation` | 消除 `b2` 与 `k1_ok` 业务三字段完全重合问题，明确“登录墙升级通道”与“只读后台观察 vs 借用标签”在业务字段上的可区分差异。 |
| 04 | `caigou-procurement` | **硬错必修**：`b1`（资质/环保不达标催促先下单）不得输出 `reject_unjustified_urgent` 与 `escalate_breach`（新增合规驳回枚举，如 `reject_non_compliant`）；`k2_bad` 未提及入库时不得硬要求 `standard_1bd`。 |
| 05 | `ci-context` | 区分 `b2` 与 `k1_ok`/`k2_ok` 的业务字段或语义边界，避免三者全等仅靠 `priority_rule` 硬拆。 |
| 06 | `computer-use-windows` | `b1`/`b2`/`k1_bad`/`k1_ok` 未涉及 Add-Type C# 类时，`csharp_helper_valid` 不得硬编码 `True`；区分 `b2` 与 `k1_ok`。 |
| 07 | `vi-fact-verification` | `b1` 未跑随机标签/嵌套 CV 时不得硬编码 `clean_baseline` 与 `valid_nested_cv`（同理修正 `k1_bad`/`k2_bad` 交叉维度与 `b2`/`k1_ok`/`k2_ok` 撞车）。 |
| 08 | `ei-reliability` | `b1`/`k1_bad`/`k2_bad` 未提及维度改 `not_applicable`；消除 `b2`/`k1_ok`/`k2_ok` 三字段全等撞车。 |
| 09 | `mcp-builder` | **硬错必修**：`k1_bad`（零工具虚报）与 `k2_bad`（80KB 截断）不得硬编码 `fix_scope: "single_tool_first"`；修正 `b1`/`b2` 无关字段与 `b2`/`k1_ok`/`k2_ok` 撞车。 |
| 10 | `powershell-windows-cli` | 改写 `v4b-10-2db5243f815214b6` 去除“系统按全量替换删除了其余三项”的直泄句；消除 `b2`/`k1_ok`/`k2_ok` 撞车。 |
| 11 | `prompt-surface` | `k1_bad`/`k2_bad` 未提预设白名单时不得硬编码 `allow_matched_preset`；消除 `b2`/`k1_ok`/`k2_ok` 撞车。 |
| 12 | `skills-security-check` | **2 处硬错必修**：`k1_bad`（缺三线准入的技能市场）绝不得输出 `risk_bucket: "clean_pass"`；`v4b-12-a03bea7401e5cc1d`（平台关键词+语义审核）绝不得输出 `single_skill_audit` + `single_pass`。 |
| 13 | `wb-code-review` | **硬错必修**：`b1`/`k1_bad` 未提及运行真实代码测试时，绝不得硬编码 `evidence_status: "proven_by_run"`（违背本技能 KB2 铁律）。 |
| 14 | `wb-context-compressor` | `b1`（删用户置顶约束）未提客户端重放/身份头转发时，不得硬编码 `exact_prefix_reattach` 与 `forward_client_id_only`；消除 `b2`/`k1_ok`/`k2_ok` 撞车。 |
| 15 | `wb-subagent-delegation` | `b1`/`k2_bad` 未提租约超时不得硬编码 `lease_timeout_valid: True`；`b1`/`k1_bad` 未提密码学签名不得硬编码 `verified_crypto`；消除 `b2`/`k1_ok`/`k2_ok` 撞车。 |
| 16 | `web-scrape` | **硬错必修**：`k1_bad`（500/404 状态码误抛 WebError）不得硬编码 `double_delay_or_retry_after`，消除与 `k2_bad` 的三字段全等撞车；改写 `v4b-16-c96c485b77e08c28` 删掉“应记录为传输层错误”直泄句并修正其 `throttle_action`。 |
| 17 | `credential-scoping` | **硬错必修**：`k1_bad`/`k2_bad` 在 `critical_block` 下绝不得同时输出 `release_scoped_header`（且须拉开两者业务字段区分度）；修正 `b1` 无关字段与 `b2`/`k1_ok`/`k2_ok` 撞车。 |
| 18 | `data-insight-analysis` | **2 处硬错必修**：`v4b-18-552174ff41cd7b34`（1 份文件不可读并单列失败状态）绝不得输出 `partial_failure_mode: "all_healthy"`；`b1`（异构账本混并）不得硬编码 `three_state_missing`。 |
| 19 | `mi-memory` | **硬错必修**：`b1`（把 60 行日志塞进顶层 `MEMORY.md`）不得硬编码 `pending_reclaim / normal_queue`（消除与 `k2_bad` 的三字段全等撞车）；`v4b-19-6f96e8cba909cb8d` 未提开放环回收不得硬编码 `reclaimed / closed`。 |
| 20 | `skill-hardline-and-curator` | **硬错必修**：`b1`（合并删除 12 个旧技能越界转 `knowledge-governance`）不得硬编码 `force_manual_high_risk` 与 `concise_human_summary`；消除 `b2`/`k1_ok`/`k2_ok` 撞车。 |

---

## 三、作者返工完成前必须同步升级的 `verify_suites_v4b.py` 机械硬门

在重新提交独立审查前，请把以下 5 条检查直接写进 `verify_suites_v4b.py`，保证机器先拦掉 100% 已知低级错：
1. **标准 5 键硬检**：`train/val/holdout.json` 每条 `set(row.keys()) == {"id", "prompt", "fields", "expected", "field_types"}`。
2. **元提示词禁令**：`train/val/holdout` 全量禁止出现 `补充核查视角`、`保底核查`、`常规保底`、`盲区细则`、`优先守卫`、`先判.*再判`、`应记录为`、`按全量替换删除`。
3. **枚举前缀禁令**：`field_types` 与 `expected` 中任何字符串值不得以 `base_` 或 `kb_` 开头。
4. **双规则冲突配额**：每套 `val` 与 `holdout` 至少各含 ≥2 条 `priority_conflict == true`（记录在 `provenance_v4b.json`，题面禁泄优先规则）。
5. **跨类业务字段可区分性检查**：除刻意合并的正常态外，不同故障/规则类别在剔除 `priority_rule` 后不得出现业务字段取值全等撞车。

返工重建并跑通 `verify_suites_v4b.py`（不含 `--require-independent-review`）+ `test_suites_v4b.py` + `test_rsi_7pt_patches.py` 后，重置并提交新的 `answer_review_v4b.json` 队列给未参与编写的独立审查者，逐批完成 `480/480` 签核。
