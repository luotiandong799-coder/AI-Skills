# r1524B · 零token监视与污点降权与检索召回集（2026-12-22 实拉）

- 实拉结果：17/22 站成功；失败 {'make': '403', 'skillsmp': '403', 'fullstackskills': '失败(ConnectionError)', 'xiaxiaobao': '失败(ConnectionError)', 'agentskills': '503'}

| 站点 | 状态 | 字节 |
|---|---|---|
| dify | 200 | 430033 |
| n8n | 200 | 521471 |
| langflow | 200 | 45757 |
| activepieces | 200 | 146214 |
| make | 403 | 5237 |
| pipedream | 200 | 183584 |
| anthropic_skills | 200 | 531943 |
| skills_sh | 200 | 905891 |
| skillsmp | 403 | 5213 |
| fullstackskills | 失败(ConnectionError) | 0 |
| skillhub | 200 | 256880 |
| xiaxiaobao | 失败(ConnectionError) | 0 |
| agentmore | 200 | 6231 |
| dlai | 200 | 147472 |
| gh_trending | 200 | 606301 |
| gh_ai | 200 | 544765 |
| openclaw | 200 | 247927 |
| agentskills | 503 | 91 |
| waytoagi | 200 | 358130 |
| deepseek_plugin | 200 | 117453 |
| hf_blog | 200 | 311981 |
| modelscope | 200 | 142305 |

### 深挖子页

- `www.waytoagi.com_kb_ai-agents_how-to-build-knowledge-factory.md`（194733 B）
- `www.waytoagi.com_kb_ai-agents_personal-agent-first-principles.md`（272833 B）

### 本轮落地（4 点）
| 技能 | 版本 | 行数 | 独有点 | 提升层 |
|---|---|---|---|---|
| `engineering/agent-event-wiring` | 1.18.17→**1.18.18** | 424→433 | **零 token 监视器**：cron 每 5 分钟唤醒 = 每天 288 次空检查付全价并灌 HTML；改为代码里对 JSON 字段/feed id/文件元数据/命令输出做哈希，值变+命中过滤才起**带工具上限的一次性线程**；无订阅者停跑；轮询优先于长连接（IMAP IDLE 约 29 分钟断） | 工作流 / Skill |
| `system/credential-scoping` | 1.23.8→**1.23.9** | 383→393 | **持久污点标记**：读外部来源即落库打标，跨回合/重启/分叉保留；污染后装连接器/监视器/技能在**建卡前**拦；持久写入走不看历史的检查、异常 fail-closed；"禁止"必须 `requiresApproval=false`（否则点一次批准就放行）；语气归提示词、限制归代码 | 工具 / 工作流 |
| `system/browser-automation` | 2.9.1→**2.9.2** | 409→418 | 凭证走 **stdin 不走 argv**（进程列表可见）；审批卡挂 3 分钟页面可能重定向/密码框变明文 → **填之前在脚本内同时复验 origin 与 `input[type=password]:visible`**；脱敏要覆盖原始/Base64/URL/JSON 四形态；驱动优先无障碍树 | 工具 / 工作流 |
| `research/local-semantic-search` | 1.14.6→**1.14.7** | 319→328 | 关键词检索也要**召回集验收**：16 条查询（昵称/词干/同义词）跑 recall@8，裸 FTS5 **0/16**；加 porter 词干＋别名/关键词列＋同义词映射＋作用域扩展后 16/16、<5ms；先有不引向量库的理由（本地嵌入与隐私） | 工具 / 工作流 |

### 判重记录（双键）
- 「回执表 pending/parked」与 `execution-intelligence` r734C-2（UNKNOWN 语义、四类目标能力）重叠 >60%，独有增量不足 40%，**弃**（仅保留旁注于留痕）。
- 「审批卡持久化」与 `wb-flow-automation` 审批相关条目重叠，**弃**。
- 「缓存前缀保护两条（分叉侧聊不改工具列表；空闲窗口压而非 90% 临界压）」→ 与 `ci-context` 已落的前缀缓存条目 + 本轮 A-3 相关，重叠高，**弃**（记入下轮备选）。
- 知识工厂（技能/领域知识/数据访问指南三分 + 上报工具 + 后台维护 agent）→ `meta/knowledge-governance` 498 行贴顶、且体系被现有条目覆盖，**弃**。
- n8n/langflow/openclaw/skillhub/agentmore/modelscope/deepseek_plugin/gh_trending/gh_ai/dify/pipedream/activepieces/dlai/HF → 本轮实拉无新增可落地量，**弃**。
- 信源：make 403、skillsmp 403、fullstackskills/xiaxiaobao ConnectionError、agentskills 503（17/22）。

### 复核
- 四条 `## r1524B-*` 均带逐串原文引用与"与既有条分工"；编号 B-1..B-4 已校正。
- 版本/行数：agent-event-wiring 1.18.18/433、credential-scoping 1.23.9/393、browser-automation 2.9.2/418、local-semantic-search 1.14.7/328，均 <500。
- 四处 `references/knowledge-base.md` 同步追加。

### 功能套件体检
- 本轮不改 `wb-max-token-saver`/`wb-context-compressor`/`wb-ponytail`：零 token 监视属触发结构（agent-event-wiring），缓存经济学归 ci-context，职责未重叠。
