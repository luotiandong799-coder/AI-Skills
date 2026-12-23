### r1522C 常驻Agent五原语与凭证边界与缓存TTL — 22 站实拉台账

| 站点 | 链接 | 状态 | 字节 |
|---|---|---|---|
| dify | https://dify.ai/blog | 200 | 430033 |
| n8n | https://docs.n8n.io/ | 200 | 521471 |
| langflow | https://docs.langflow.org/ | 200 | 45757 |
| activepieces | https://www.activepieces.com/blog | 200 | 146214 |
| make | https://www.make.com/en/blog | 失败(403) | 0 |
| pipedream | https://pipedream.com/docs | 200 | 183584 |
| anthropic_skills | https://www.anthropic.com/news/skills | 200 | 531943 |
| skills_sh | https://skills.sh/ | 200 | 905891 |
| skillsmp | https://skillsmp.com/ | 失败(403) | 0 |
| fullstackskills | https://fullstackskills.com/ | 失败(503) | 0 |
| skillhub | https://skillhub.tencent.com/ | 200 | 256871 |
| xiaxiaobao | https://xiaxiaobao.aliyun.com/ | 失败(ConnectionError) | 0 |
| agentmore | https://agentmore.bigmodel.cn/ | 200 | 6231 |
| dlai | https://www.deeplearning.ai/the-batch/ | 200 | 147511 |
| gh_trending | https://github.com/trending | 200 | 593818 |
| gh_ai | https://github.com/topics/ai | 200 | 544759 |
| openclaw | https://docs.openclaw.ai/releases/ | 200 | 247927 |
| agentskills | https://agentskills.io/ | 失败(503) | 0 |
| waytoagi | https://waytoagi.com/ | 200 | 358130 |
| deepseek_plugin | https://deepseek-plugin.org/ | 200 | 117453 |
| hf_blog | https://huggingface.co/blog | 200 | 312382 |
| modelscope | https://modelscope.cn/ | 200 | 142305 |

成功 17/22；失败：make, skillsmp, fullstackskills, xiaxiaobao, agentskills

### 深挖子页

| 子页 | 字节 |
|---|---|
| docs.openclaw.ai_automation_cron-jobs_delivery.md | 303441 |
| docs.openclaw.ai_automation_cron-jobs_payloads.md | 297689 |
| docs.openclaw.ai_automation_standing-orders.md | 269578 |
| docs.openclaw.ai_channels_bot-loop-protection.md | 242685 |
| huggingface.co_blog_adaptionlabs_automated-data-quality-control-agentic-checklist.md | 168843 |
| huggingface.co_blog_adaptionlabs_better-agent-memory-starts-before-retrieval.md | 136895 |
| huggingface.co_blog_adaptionlabs_invent-a-dataset-measuring-generation-capabilities.md | 141765 |
| huggingface.co_blog_training-swarms-part-2.md | 186717 |
| www.waytoagi.com_kb_ai-agents_przjwgk0difdijk7tcocmyvsnsg.md | 806308 |

### 本轮落地（3 点）
| 技能 | 版本 | 行数 | 独有点 | 提升层 |
|---|---|---|---|---|
| `engineering/agent-event-wiring` | 1.18.15→**1.18.16** | 409→417 | 常驻 Agent 五原语各守一条不变量（inbox 事件不丢且不并发执行）；"常驻是体验不是运行方式"（休眠→唤醒→短 run→状态外置）；**定时直开 session 造成第二入口**，触发源必须收敛；发送量靠 eval 调、"先安静再赢得注意力" | 工作流 / 可复用 Skill |
| `system/credential-scoping` | 1.23.7→**1.23.8** | 375→383 | 凭证"用得到但拿不到"：注入代理在安全边界外，Agent 发不带凭证的请求；网络隔离要"物理到不通"（无网容器+Unix socket 或 vsock）；沙箱 env 只是占位符，出站替换 + `allowed_hosts` + `injection_location` 双向收窄；凭证按终端用户分仓（`mcp_oauth`/`static_bearer`/`environment_variable`） | 工具 / 工作流 / 可复用 Skill |
| `defaults/ci-context` | 2.31.8→**2.31.9** | 241→249 | 排期间隔 vs 缓存 TTL（5 分钟 / 1 小时）绑死：超 TTL 每轮重写固定前缀；固定开销单列记账；排期抖动约 15%（5 秒–9 分钟）故不许依赖精确时刻；记忆仓硬上限（单条 100 KB / 每仓 1 万条 / 每会话 8 仓） | 工具 / 工作流 |

### 判重记录（双键：来源标识 + 概念词）
- openclaw `standing-orders`（五件套 + Execute-Verify-Report）→ 已由 **r1148C-②**（AGENTS.md 注入 + "按常设指令执行"引用不复制）与 **r958A-3 / ei-reliability**（三拍）覆盖，**弃**。
- openclaw `channels/bot-loop-protection`（参与者对双向计数、换 topic 不重置、4 轮/32 回合）→ 已由 **r1148C-①** 整点落地，`agent-event-wiring` 亦有条目，**弃**。
- openclaw `cron-jobs/payloads`（最终回复即交付物、blocker 不算失败、error 字段仍成功、state 16 KB、scratch 不放密钥）→ 已由 **r1503B-2**、**r1425B-3**、**r1420B-1/2**、`automation-delivery-contract` 多处覆盖，**弃**。
- openclaw `cron-jobs/delivery`（告警按事故聚合、必达投递失败≠执行失败、owner targeting）→ **r1420A-1/2** 已落，**弃**。
- HF《Better Agent Memory Starts Before Retrieval》（叙事 vs 原子双表示、写时抽取、LongMemEval 90.6 vs 60.6）→ `meta/mi-memory` 已有"叙事记忆/原子记忆/LongMemEval"，**弃**。
- HF《Automated Data Quality Control With Agentic Checklists》（自演化检查清单、按域/难度标签、合并去重）→ 与 `wb-review-gate` 现有清单化复核重叠 >60%，独有增量 <40%，**本轮不落**（列出备下次深挖）。
- HF《Invent a Dataset》/《Training Swarms II》/《A Better Harness》/《Programmatic Inference》→ 训练侧或已落（r1519A-2、r1520A），**弃**。
- dify 博客、n8n 首页、langflow 首页、skillhub/agentmore/modelscope/deepseek_plugin/gh_trending/gh_ai → 本轮实拉后无新增量，**弃**。
- 作废并回滚两处：openclaw `standing-orders` 与 `bot-loop-protection` 曾各写成一节并已 `land`，判重后 `git checkout --` 回滚（`system/gateway-hardening`、`engineering/wb-instruction-prior`、`system/rule-gate-authoring` 三个目录恢复原状），未进提交。

### 复核
- 三个文件的 `## r1522C-*` 小节均含原文逐串引用与"与既有条分工"一行。
- 版本行核对：agent-event-wiring 1.18.16 / credential-scoping 1.23.8 / ci-context 2.31.9。
- 行数核对：417 / 383 / 249，均 <500。
- `references/knowledge-base.md` 三处已同步追加原文段。

### 功能套件体检
- `wb-ponytail` / `wb-max-token-saver` / `wb-context-compressor` 覆盖仍完整（缓存前缀稳定、压缩触发阈、token 预算），本轮无新增可拆分的独立职责，**不增不减**；`ci-context` 本轮补的"间隔 vs TTL"与 `wb-max-token-saver` 的"稳定前缀字节一致"互为正反面，无需合并。
