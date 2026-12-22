# r1542A · 2026-12-23 · 22 站全量实拉（A 轮）

## 一、逐站实拉记录（22 站，15 站 200）

| 站点 | URL | 结果 |
|---|---|---|
| Dify | docs.dify.ai | **503** |
| n8n | docs.n8n.io | 200 · 521,600B |
| LangFlow | docs.langflow.org | 200 · 45,757B |
| Activepieces | www.activepieces.com/docs | 200 · 237,371B |
| Make | www.make.com/en/help | **403** |
| Pipedream | pipedream.com/docs | 200 · 183,584B |
| Anthropic Skills | docs.anthropic.com/en/docs/claude-code/skills | 200 · 817,009B |
| skills.sh | skills.sh | 200 · 908,614B |
| SkillsMP | skillsmp.com | **403** |
| Full Stack Skills | fullstackskills.dev | **DNS 不解析** |
| 腾讯 SkillHub | skillhub.tencent.com | 200 · 258,663B |
| 阿里虾小宝 | xiaobao.alibaba.com | **DNS 不解析** |
| 智谱 AgentMore | agentmore.zhipuai.cn | **503** |
| deeplearning.ai | www.deeplearning.ai/community/ | 200 · 73,455B |
| GitHub Trending | github.com/trending | 200 · 644,953B |
| GitHub topics/ai | github.com/topics/ai | 200 · 544,799B |
| docs.openclaw.ai | 首页 | 200 · 290,435B |
| agentskills.io | agentskills.io | **503** |
| WaytoAGI | waytoagi.com | 200 · 358,481B |
| deepseek-plugin.org | deepseek-plugin.org | 200 · 117,820B |
| Hugging Face | huggingface.co | 200 · 183,400B |
| ModelScope | modelscope.cn/models | 200 · 4,532B（JS 壳 21 字符） |

深挖（`docs.openclaw.ai/<path>.md` 取正文；先用 `sitemap.xml` 15,501 条 `<loc>` 减去已引用页面，得 3,882 个未挖路径，排除 40 种语言副本后选页）：

| 页面 | 字节 | 结论 |
|---|---|---|
| `automation/taskflow` | 11,838 | **采用**（2 点） |
| `concepts/agents-and-templates` | 6,246 | **采用**（1 点） |
| `concepts/multi-agent` | 23,968 | 弃用：`allowAgents`/并发上限已由 r1219 落 `personal-ai-employees` |
| `automation/tasks` | 5,474 | 弃用：机制选型表与 `wb-flow-automation` 重叠 >60% |
| `tools/steer` | 3,598 | 弃用：`/steer` 与 `queue-steering` 重叠 |
| `reference/session-management-compaction/resident-history` | 2,039 | 弃用：`Status: proposed design`，无配置无实现 |
| `maturity/taxonomy` | 28,746 | 弃用：M0–M5 与 `agent-evolution` 晋升四道门重叠 >60% 且无 ≥40% 独有增量 |
| `reference/AGENTS.default` | 5,736 | 弃用：仅有"先查现成方案/工作区当记忆"两条，已属常识与既有条目 |

## 二、落地（3 点 / 3 文件）

1. `engineering/wb-review-gate` 1.4.27→**1.4.28**（317 行）§r1542A-1：审批门必须在副作用之前；resume 不重跑前置步骤；**token 不绑用户与会话、编排器无法列出待批清单** → 待批队列必须调用方自维护；超时/失败不自动重试（动作可能已发生）。
2. `system/rule-gate-authoring` 1.23.12→**1.23.13**（396 行）§r1542A-2：批量危险动作审批面只给"前 5 条样本 + 总数"；小 CLI + JSON 管道是最小可组合单元；`maxStdoutBytes`（默认 512,000）超限是 **abort 而非截断**。
3. `meta/personal-ai-employees` 1.21.3→**1.21.4**（474 行）§r1542A-3：单开 agent 三门槛（反复要且每次重讲／独有指令工具日程／怕污染主 agent 记忆）、一次性任务不配 agent；工作四件套（Instructions/Skills/Plugins+MCP/Automations）；Template 只带设置不带记忆与会话、不跟随更新、装两次出两个。

双键查重：`resumeToken` / `preview-from-stdin` / `maxStdoutBytes` / `agents-and-templates` / "不重跑前置步骤" / "token 不绑会话" 均 0 命中；`delegationMode` 0 命中但判定为与 r1219 `allowAgents` 同族（重叠 >60%、独有增量 <40%）不落。

## 三、功能套件检查

`wb-ponytail` 498 / `wb-max-token-saver` 495 / `wb-context-compressor` 498 —— 全在 500 线内且功能覆盖完整（检索兜底、输出精简、上下文压缩三块无缺口），本轮不增不删；`maxStdoutBytes` 的"abort 语义"已落 `rule-gate-authoring`，不重复塞进 token-saver。

## 四、清理

本机 `/tmp/r1542/html/*` 为抓取缓存，轮末统一删；无 `__pycache__`/`*.log`/`*.tmp` 产生。
