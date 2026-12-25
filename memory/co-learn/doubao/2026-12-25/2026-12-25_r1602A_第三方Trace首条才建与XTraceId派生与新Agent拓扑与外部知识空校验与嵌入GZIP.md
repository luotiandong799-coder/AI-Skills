# r1602-A 学习留痕（2026-12-25 · Dify 追踪集成与外部知识接口深挖）

## 一、信源实拉

14 站全量逐站实拉：A 轮 14/14 成功（langflow 第 2 次尝试成功，首跑 503；其余 13 站首跑 200）。文件 `/tmp/r1602/sites/A_*.html`，记录 `/tmp/r1602/fetch_A.json`：

| 站点 | 字节 | sha256 前12 | 尝试 |
|---|---:|---|---:|
| dify | 180378 | 434338f1bc84 | 1 |
| n8n | 521571 | b64103455385 | 1 |
| langflow | 45779 | 2bba65999a96 | 2 |
| activepieces | 5707 | 4f577cab807b | 1 |
| pipedream | 178008 | 3790384cb441 | 1 |
| anthropic-skills | 237892 | 5f0e89f9f544 | 1 |
| skills-sh | 943937 | 5f66c436372e | 1 |
| skillhub | 348832 | dea6345e0343 | 1 |
| deeplearning | 163580 | 006aed91d87b | 1 |
| trending | 625543 | 9bb6b80503ed | 1 |
| topics-ai | 544313 | 2654e4cdb7f8 | 1 |
| openclaw | 291054 | bb62e8240469 | 1 |
| waytoagi | 380633 | c33c47933eee | 1 |
| deepseek-plugin | 117726 | b1597591ba68 | 1 |

深挖：Dify 官方索引 `https://docs.dify.ai/_llms/en/cloud.txt`（20,770B，131 URL / 130 篇 .md）中本轮新鲜实拉 18 篇并逐篇读完：
- `/tmp/r1602/docs/A/` 6 篇：`debug/error-type.md` 4,137B `210b0bbf68a5`、`debug/step-run.md` 2,473B `36647cef2866`、`debug/variable-inspect.md` 2,817B `52003e238a15`、`knowledge-base/review-indexed-documents.md` 3,630B `a45b1fe87573`、`knowledge-base/test-and-tune.md` 4,953B `90b45d634d20`、`monitor/annotation-reply.md` 3,711B `d86e83e18f89`。
- `/tmp/r1602/docs/A2/` 12 篇：`knowledge/create-knowledge/chunking-and-cleaning-text.md` 5,773B `b3de821de4cc`、`setting-indexing-methods.md` 12,910B `7e9d30dfdf97`、`import-text-data/sync-from-website.md` 4,986B `2ec093baf7c5`、`connect-external-knowledge-base.md` 6,260B `3bed335a6895`、`external-knowledge-api.md` 6,369B `ea2bc0599a2e`、`publish/publish-mcp.md` 3,225B `dc80cf05d225`、`publish/webapp/embedding-in-websites.md` 9,321B `3f644e274393`、`monitor/integrations/integrate-langsmith.md` 19,180B `2b6462caa054`、`integrate-opik.md` 16,751B `852073ce9a86`、`build/additional-features.md` 7,885B `52c5bdda1c3c`、`build/workflow-collaboration.md` 1,935B `27a5f3e91885`、`nodes/tools.md` 1,386B `d469fb645c65`。

## 二、双键查重

按「来源标识（Dify 文档路径 + r1602A 编号）＋概念词」全库 Grep：
- 0 命中且入库：`project reads and trace writes`、`LangSmith creates it when the first trace arrives`、`Default Project`（仅无关命中）、`ending in /api/`、`earlier usage history is not backfilled`、`external_trace_id`、`root run IDs are derived`、`UUIDv7`、`Agent attempt`、`dify.source.id`、`dify.tracing.run_id`、`moderation, suggested-question, and naming records are omitted`、`Dify only passes the key`、`does not validate it`、`metadata_condition`、`Dify does not reject records with missing fields`、`compressed using GZIP`、`truncated if its length exceeds`、`thread_id (trace)`、`usage (llm spans only; absent from trace body)`。
- 边界校正：旧 `X-Trace-Id` 条是 Dify API after_request hook 注入 HTTP 响应头（`wb-execute-discipline KB:9508`），与本次 LangSmith 导出根 run ID 语义不同；旧嵌入条只记 `window.difyChatbotConfig.inputs` 动态注入（KB:3026），未记 GZIP/base64、截断与类型规则；r1601C-7 仅记 OTel token 只挂 LLM span，本条 r1602A-6 与其重叠约 30%，增量是 LangSmith/Opik 字段落点与派生 ID。
- 明确不重复落：`error-type` / `step-run` / `variable-inspect` / `review-indexed-documents` / `test-and-tune` / `annotation-reply` / 文本分块与索引方法 / 外部知识库基本契约 / MCP URL 即凭据 / additional-features 的 Show thinking、审核、TTS、More Like This 均已被 r990A–r1396A 与 r1014A–r1180B 覆盖；`workflow-collaboration.md` 属团队/管理员向，按偏好不投入。

## 三、落地点（6 点 / 4 宿主）

| 编号 | 宿主 | 提升层 | 独点 |
|---|---|---|---|
| r1602A-1 | engineering/wb-agent-evaluation | 工具 / 工作流 | LangSmith 项目名首条 trace 才创建、拼错静默新建，key 要 project reads+trace writes，自定义 Endpoint 必须 HTTPS；Opik 空 Project=Default Project、空 Workspace=账号默认、自托管无认证可空 key、URL 以 `/api/` 结尾、历史不回填 |
| r1602A-6 | engineering/wb-agent-evaluation | 工具 / 可复用 Skill | Session ID 在 LangSmith=extra.metadata.session_id、Opik=thread_id；ID 从 Dify 标识派生；Opik usage 只在 llm span、trace body 无；导出为裁剪字段非原始全量记录 |
| r1602A-2 | engineering/wb-debug-loop | 工具 / 工作流 | 不带 X-Trace-Id：Workflow 根 ID=workflow_run_id、其他应用=message_id；带 X-Trace-Id 调 Chatflow/Workflow API 时根 run ID 派生、原值放 external_trace_id metadata；子 run ID 永远派生；parent_run_id 指父级导出 ID |
| r1602A-3 | engineering/wb-debug-loop | 工具 / 工作流 | 新 Agent / 含新 Agent 节点 workflow：UUIDv7 trace ID、dify.source.id/dify.tracing.run_id 属性；开 Capture Agent internals 时 Agent attempt 1/2…（含内部 model/tool 调用）替代 llm span；moderation/suggested-question/naming 独立记录对 collected runs 省略 |
| r1602A-4 | engineering/wb-artifact-verification | 工具 / 可复用 Skill | 外部知识 API：Dify 只转发 API key 不验真；缺字段不拒收但缺 content/score 会产生不完整或不排序结果；metadata_condition 当前无 UI、仅编程可用 |
| r1602A-5 | defaults/wb-flow-automation | 工具 / 工作流 | Web App 嵌入 inputs：embed.js 把每个值 GZIP+base64 后拼 URL query；text-input/paragraph 超长静默截断；number 用 Number() 转数字字符串；options 必须命中预置项；嵌入对象是已发布 Web App |

## 四、改动文件

- `engineering/wb-agent-evaluation/SKILL.md` 1.287.6→**1.287.8**（+2 条路由）+ `references/knowledge-base.md`（+r1602A-1、r1602A-6）
- `engineering/wb-debug-loop/SKILL.md` 1.471.28→**1.471.30**（+2 条路由）+ `references/knowledge-base.md`（+r1602A-2、r1602A-3）
- `engineering/wb-artifact-verification/SKILL.md` 2.607.29→**2.607.30**（+1 条路由）+ `references/knowledge-base.md`（+r1602A-4）
- `defaults/wb-flow-automation/SKILL.md` 1.31.19→**1.31.20**（+1 条路由）+ `references/knowledge-base.md`（+r1602A-5）