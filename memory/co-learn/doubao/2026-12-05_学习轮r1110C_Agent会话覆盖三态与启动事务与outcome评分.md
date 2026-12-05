# 学习轮 r1110C · Agent 会话覆盖三态 / 启动事务 / outcome 必须可评分

- 日期：2026-12-05
- 轮次：r1110-C（本批第 3 轮）
- 判重方式：来源标识 + 概念词双键，检索范围 `**/SKILL.md`
- 信源实拉：13 站有真实内容（含 3 站 link dead / 3 站区域或安全限制）

## 一、逐站实拉记录

| # | 站点/页面 | 结果 | 抓到的核心内容 |
|---|---|---|---|
| 1 | docs.dify.ai/en/guides/workflow/node/knowledge-retrieval | 2,551B | 知识库层=初始池、节点层=rerank/收窄；多库并行后合并；Weighted Score 仅全 High Quality 可用；多模态库必须配 Vision rerank，否则图被排除；选 rerank 后 Top K 按模型最大输入自动调整 |
| 2 | docs.langflow.org/traces | 642B | trace/span 存库；flow trace + component span + LangChain span；HITL Approved/Rejected span 记在同一条 trace；span 含 token/模型/延迟/错误；可下载 JSON、走 /monitor/traces |
| 3 | docs.langflow.org/human-in-the-loop | 374B | HITL 暂停→建 checkpoint→人工决定→从 checkpoint 续跑，已完成步骤不重跑；Human Input 组件=按 User Action 分支；Agent 工具"Requires approval"=只闸该工具、不加分支 |
| 4 | www.anthropic.com/engineering/building-effective-agents | 13,891B | workflow（预定义代码路径）vs agent（模型自驱）的架构分界；先用最简单方案，复杂度按需加 |
| 5 | docs.dify.ai/en/guides/knowledge-base | 944B | Agent KB vs Classic KB 对照：前者自动组织索引、可选 Fast/Deep/Research 检索深度、源自刷新、内置检索测试/黄金问题/评测、Dify CLI 可读；后者自控分块/索引/检索、支持 Knowledge Pipeline 与外部知识库、单文件上限更高；classic 可升 agent，反向不可 |
| 6 | docs.dify.ai/en/guides/knowledge-base/knowledge-pipeline | 435B | 知识流水线四段：数据源→抽取→处理→入库；可模板或空白编排，发布后才处理文档 |
| 7 | github.com/topics/ai-agents | 12,831B | 生态位：harness 优化系统、插件化 harness、自改进 agent 等；ECC 以 skills/instincts/memory/security 为骨架 |
| 8 | github.com/affaan-m/ECC | 38,437B | 仓库结构与安装渠道警示；README 强调官方源、npm 包与插件 slug，第三方镜像有恶意风险 |
| 9 | github.com/deepseek-ai/deepseek-harness | 2,570B | everything-is-a-plugin，基于 Cordis 的时空可组合范式；developer preview 会有破坏性变更 |
| 10 | github.com/NousResearch/hermes-agent | 5,335B | 自改进闭环：任务后自主建技能、使用中自改进、周期性 nudge 持久化知识、FTS5 会话检索 + LLM 摘要、跨会话用户建模 |
| 11 | platform.claude.com/docs/en/managed-agents/overview | 1,719B | 四概念：Agent（模型/提示/工具/MCP/skills）、Environment（运行环境）、Session（运行实例）、Events（消息）；agent 建一次按 ID 复用；stateful session 存对话/沙箱状态/产物，因此不合 ZDR/HIPAA（自托管除外）；web fetch 可配域名 allow/block |
| 12 | platform.claude.com/docs/en/managed-agents/sessions | 2,915B | agent 是版本化资源、session 可钉版本；覆盖三态（省略继承 / null 清空 / 赋值整体替换）；清空有依赖约束；session 预算创建时挂、请求间检查、budget_reached；initial_events 50 条上限、all-or-nothing、无 turn 时禁确认/中断；define_outcome 必须带 rubric 且每 session 一个 |
| 13 | www.anthropic.com/engineering（索引） | 1,083B | 工程博客定位：build/evaluate/deploy agent 的实践分享 |

失败站点：hf.co/blog（link fetch error）、docs.dify.ai/.../create-knowledge-base（link dead）、docs.n8n.io/advanced-ai/examples/what-is-a-tool（link dead）、docs.dify.ai/.../agent-knowledge-base（link dead）、docs.dify.ai/.../external-knowledge-api-documentation（link dead）、docs.langflow.org/require-approval-for-agent-tools（link dead）、platform.claude.com/.../outcomes（区域不可用）。

## 二、落地（3 文件 / 10 个编号独点）

| 轮 | 文件 | 独有点 |
|---|---|---|
| r1110-C | engineering/wb-subagent-delegation（2.20.0→2.21.0） | ① agent 版本化 + session 钉版本，运行可追溯到版本；② 覆盖三态 omit/null/赋值=整体替换不合并；③ 清空依赖闭包（model 不可清、tools 与 skills 冲突、mcp_servers 与 toolset 引用冲突）；④ 覆盖不产生新版本，临时试验 vs 稳定变更分道；⑤ 预算只能创建时挂、请求间检查、可能略超、budget_reached |
| r1110-C | engineering/wb-execute-discipline（4.103.0→4.104.0） | ⑥ initial_events all-or-nothing，任一非法则整个 session 不建；⑦ 事件类型有状态机前置条件（无 turn 禁 confirmation/result/interrupt）；⑧ 种子事件不回显，必须回读事件列表验证 |
| r1110-C | engineering/wb-agent-evaluation（1.184.0→1.185.0） | ⑨ define_outcome 必须带 rubric，缺失即 400；⑩ 一个 session 只能一个 outcome，验收标准随启动事件同批提交 |

提升层归属：①-⑤ 工作流/工具/可复用 Skill；⑥-⑧ 工作流/工具；⑨-⑩ 可复用 Skill/工作流。

## 三、判非（不落地）

- Dify 两层检索与多模态 rerank：`多模态 rerank`、`Weighted Score`、`Top K`、`Score Threshold` 已在 wb-context-compressor / wb-execute-discipline / knowledge-governance 覆盖，重叠超 60% 且无 ≥40% 独有增量。
- Langflow HITL checkpoint 不重跑：wb-execute-discipline 已有 checkpoint run log 与断点注入两条，判定重复。
- Dify Agent KB vs Classic KB：`检索深度`、`Economical`、`golden question` 已在 knowledge-governance，属选型复述。
- Hermes 自改进闭环、周期 nudge、FTS5 会话检索：agent-evolution / mi-memory / ci-context 已有对应条目。
- ECC / deepseek-harness：仅生态与架构口号，无独立可执行判据，不落。

## 四、来源

- https://docs.dify.ai/en/guides/workflow/node/knowledge-retrieval
- https://docs.dify.ai/en/guides/knowledge-base
- https://docs.dify.ai/en/guides/knowledge-base/knowledge-pipeline
- https://docs.langflow.org/traces
- https://docs.langflow.org/human-in-the-loop
- https://www.anthropic.com/engineering/building-effective-agents
- https://platform.claude.com/docs/en/managed-agents/overview
- https://platform.claude.com/docs/en/managed-agents/sessions
- https://github.com/topics/ai-agents
- https://github.com/affaan-m/ECC
- https://github.com/deepseek-ai/deepseek-harness
- https://github.com/NousResearch/hermes-agent
- https://modelscope.cn/home