# 学习轮 r1519A：写入时清单与harness归因（2026-12-22）

## 一、22 站实拉台账（本轮重新逐站实拉，成功 18/22）

| 站点 | 状态 | 正文字符 |
|---|---|---|
| dify | 200 | 430033 |
| n8n | 200 | 521471 |
| langflow | 200 | 45757 |
| activepieces | 200 | 145808 |
| make | 200 | 252865 |
| pipedream | 200 | 183584 |
| anthropic_skills | 200 | 530818 |
| skills_sh | 200 | 901326 |
| skillsmp | HTTP 403 len=5214 | 0 |
| fullstackskills | HTTP 503 len=91 | 0 |
| skillhub | 200 | 256886 |
| xiaxiaobao | ConnectionError | 0 |
| agentmore | 200 | 6231 |
| dlai | 200 | 147472 |
| gh_trending | 200 | 593393 |
| gh_ai | 200 | 544827 |
| openclaw | 200 | 247872 |
| agentskills | HTTP 503 len=91 | 0 |
| waytoagi | 200 | 358038 |
| deepseek_plugin | 200 | 117453 |
| hf_blog | 200 | 312170 |
| modelscope | 200 | 142479 |

打不开：skillsmp, fullstackskills, xiaxiaobao, agentskills

## 二、本轮深挖子页

| 子页文件 | 字节 |
|---|---|
| dify_ai_blog_asqav_joins_dify_marketplace_to_make_every_agent_action_verifiable.md | 116721 |
| dify_ai_blog_dify_1_5_0_real_time_workflow_debugging_that_actually_works.md | 136229 |
| dify_ai_blog_the_missing_infrastructure_for_real_world_state.md | 127064 |
| docs_n8n_io_build_integrate_ai_ai_examples_subworkflows_md.md | 2328 |
| docs_n8n_io_data_pin_data_md.md | 2125 |
| huggingface_co_blog_adaptionlabs_a_better_harness_can_unlock_smaller_models.md | 134878 |
| huggingface_co_blog_adaptionlabs_automated_data_quality_control_agentic_checklist.md | 169251 |
| huggingface_co_blog_adaptionlabs_better_agent_memory_starts_before_retrieval.md | 136877 |
| huggingface_co_blog_adaptionlabs_cloudflare_adaption_self_improving_intelligence.md | 138810 |
| huggingface_co_blog_nvidia_nemotron_decide_handoff.md | 185568 |
| huggingface_co_blog_training_swarms_part_2.md | 186912 |

## 三、落地表（3 点，均带来源串）

| 编号 | 落点 | 文件（版本变化） | 提升层 |
|---|---|---|---|
| r1519A-1 | 验收清单四件套（域标签 / 两段式判定 / 任一适用项不过即否决 / 按域阈值；清单由 agent 从失败评语自长） | `engineering/wb-review-gate` 1.4.18→1.4.19（208→217 行） | 可复用 Skill + 工作流 |
| r1519A-2 | 同模型换 harness +18.82pp（67.10→85.92）；先清四类执行/交付失败，剩下才是能力缺口 | `engineering/agent-capability-assembly` 1.48.0→1.48.1（487→495 行） | 工作流 |
| r1519A-3 | harness 横向比要双轴（分数 × 输入 token）：8.06M/84.13% vs 17.48M/84.92% vs 6.38M/75.40% | `defaults/ci-context` 2.31.6→2.31.7（223→230 行） | 工作流 + 工具 |

## 四、双键查重（来源标识 + 概念词）

| 候选 | 双键检索结果 | 判定 |
|---|---|---|
| ECC SKILL-PLACEMENT-POLICY 四类货架 | 命中 `meta/knowledge-governance` §r1502A-2（同文档同 SHA） | 纯重复，淘汰 |
| ECC instinct 注入门控（默认 6 条 / 0.7 门槛） | 命中 `meta/mi-memory` §r1269A-2（原子条目 + 0.7 阶梯 + 2 项目/0.8 晋级）、`wb-context-compressor`「每回合最多三条」 | 重叠>60%，增量不足 40%，淘汰 |
| ECC memory body 只走 stdin/body-file | 命中 r1431A-3（KB） | 纯重复，淘汰 |
| dify Asqav 签名回执 | 命中 `engineering/execution-intelligence` §r1506B-3（ML-DSA-65 / 哈希链 / allow 与 deny 都签） | 纯重复，淘汰 |
| dify 1.5.0 飞行记录仪与单点重跑 | `defaults/wb-flow-automation` 已有节点级保留与 pin data（r1354A-2） | 重叠>60%，淘汰 |
| HF 记忆写入时优化（叙事/原子双表示） | 命中 `meta/mi-memory` §r1493C-2（含同一组数字） | 纯重复，淘汰 |
| HF swarm 等预算阶梯 / 证据转发 | 命中 `engineering/wb-subagent-delegation` §r1283B-2 | 纯重复，淘汰 |
| HF Nemotron handoff（能力模型→小模型） | 属模型路由/多模型切换方向（用户明确不投入） | 方向剔除 |
| HF Cloudflare 推理服务调优 | 属推理基建/serving，非个人可用 | 方向剔除 |
| **HF agentic checklist** | `agentic checklist` / `适用域标签` / `两段式判定` 全库 0 专节 | 增量 >60%，落 |
| **HF harness vs model 归因** | `Harvey LAB` / `67.10` / `85.92` / `Missing-path write failures` 全库 0 命中 | 增量 >60%，落 |
| **harness 双轴（分数×token）** | `Token volume alone did not explain performance` 类表述全库 0；`ci-context` 只讲上下文预算，不讲横向对比口径 | 增量 >60%，落 |

## 五、淘汰清单（本轮不落）

- ECC README 的 AgentShield 五类扫描、GateGuard、安装不可叠加：分别与 `si-safety`/`wb-tool-governance`/`wb-release-maintain` 重叠 >60%，且属"企业安装治理"面，本轮不落。
- dify `the-missing-infrastructure-for-real-world-state`（data≠state 四性质）：概念有价值但无可执行判据，且与 `mi-memory` 现有"记录≠状态"表述重叠度高，暂不落。
- GitHub Trending 新仓（scenario-labs/skills、knolo-core 等）：分别属模型路由与知识镜像分发方向，本轮读后不落。

## 六、功能套件体检

`wb-ponytail` 489 行 / `wb-max-token-saver` 495 行 / `wb-context-compressor` 498 行：三件套覆盖面完整（做减法、token 经济、上下文压缩），本轮无新增缺口，不增不删；`wb-max-token-saver` 已近顶（495/500），下轮起新 token 类内容优先落 `defaults/ci-context`（230 行）。
