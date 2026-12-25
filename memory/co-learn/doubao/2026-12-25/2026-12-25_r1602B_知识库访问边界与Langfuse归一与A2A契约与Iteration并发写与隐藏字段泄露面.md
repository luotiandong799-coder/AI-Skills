# r1602-B 学习留痕（2026-12-25 · Dify 知识库访问边界 / 观测后端 / 外部 A2A Agent / Iteration 与 User Input）

## 一、信源实拉

14 站全量逐站实拉：B 轮 14/14 成功（skills-sh 第 3 次尝试成功，其余 13 站首跑 200）。文件 `/tmp/r1602/sites/B_*.html`，记录 `/tmp/r1602/fetch_B.json`：

| 站点 | 字节 | sha256 前12 | 尝试 |
|---|---:|---|---:|
| dify | 180378 | 434338f1bc84 | 1 |
| n8n | 521571 | b64103455385 | 1 |
| langflow | 45779 | 2bba65999a96 | 1 |
| activepieces | 5707 | 4f577cab807b | 1 |
| pipedream | 178008 | 3790384cb441 | 1 |
| anthropic-skills | 237893 | 84d055b0e779 | 1 |
| skills-sh | 943937 | 5f66c436372e | 3 |
| skillhub | 348713 | 0ebc987ea7bb | 1 |
| deeplearning | 163579 | 1663b1838aff | 1 |
| trending | 625548 | b51e6484970d | 1 |
| topics-ai | 544312 | e1a96e9ede37 | 1 |
| openclaw | 291054 | bb62e8240469 | 1 |
| waytoagi | 380705 | 6f14c5eb11a5 | 1 |
| deepseek-plugin | 117726 | b1597591ba68 | 1 |

深挖：Dify 官方索引 `https://docs.dify.ai/_llms/en/cloud.txt`（20,770B，131 URL / 130 篇 .md）中本轮新鲜实拉 18 篇并逐篇读完：
- `/tmp/r1602/docs/B/` 9 篇：`knowledge/knowledge-storage-limit.md` 5,050B `a452c68b65d1`、`knowledge/knowledge-request-rate-limit.md` 4,026B `148a2abfad6d`、`knowledge-base/maintain-knowledge-base.md` 4,891B `e5cbea3edfc8`、`knowledge-base/retrieval-settings.md` 3,124B `e24da2f7446f`、`knowledge-base/multimodal-retrieval.md` 2,976B `290e80f93c63`、`knowledge-base/use-knowledge-in-apps.md` 7,143B `b3fd24f9147f`、`knowledge-base/create-knowledge-base.md` 3,982B `f5668323a3f4`、`knowledge/test-retrieval.md` 1,538B `5fb2ef5afa4e`、`monitor/integrations/integrate-langfuse.md` 19,633B `942e8513fcf7`。
- `/tmp/r1602/docs/B2/` 9 篇：`monitor/integrations/integrate-weave.md` 13,977B `1ec635580423`、`integrate-phoenix.md` 19,610B `9ffabf3f7907`、`integrate-arize.md` 16,879B `9ede7d5396ae`、`integrate-aliyun.md` 12,352B `5affe3c5013d`、`build/new-agent/prepare-external-agents.md` 19,420B `8c414890b04d`、`build/new-agent/a2a-endpoint-example.md` 25,488B `943673d1cf37`、`nodes/loop.md` 4,300B `ecd9ad58e808`、`nodes/iteration.md` 6,710B `ad286a5c0de8`、`nodes/user-input.md` 9,034B `98f45a6c6e79`。

## 二、双键查重

按「来源标识（Dify 文档路径 + r1602B 编号）＋概念词」全库 Grep：
- 0 命中且入库：`Personal agents`、`KNOWLEDGE_MCP_TOKEN`、`Allow members to connect personal agents`、`always at the Fast retrieval depth`、`browses documents like files`、`without /api/public`、`3.63.0`、`32 hexadecimal characters`、`otlp.arize.com`、`Do not append /v1/traces`、`gRPC port 8090`、`adapt_<key>`、`existing, writable Project`、`default entity`、`Could not verify the Agent Card.`、`extendedAgentCard`、`A2A 1.0 schema exactly`、`any extension marked as required, other than Traceability`、`always comes first, even when empty`、`defaultInputModes` 忽略 skill 级类型、`Dify sends no history`、`Dify never resends a call`、`acceptedOutputModes is always empty`、`Required output text was not provided.`、`without the "task" wrapper`、`Checks come about every 5 seconds`、`Answer 501 if you can't stop the work`、`Dify reads a stream only when you close it or after 30 seconds`、`Append can lose items`、`assign the variable once after the Iteration node instead`、`Hidden fields are not secret`、`browser address bar, browser history, and network traffic`、`These two options are mutually exclusive`、`Single File and File List fields do not support this feature`。
- 边界校正：`Workflow access` 仅 r1600C-9 迁移段提及（升级保留权限），未记运行期总开关连带停用与 Coding Agent 通道；`conversation variable` 旧 4 条（r1130A 变量分层/跨轮持久/记忆模式）均未提并行覆盖；A2A 通用协议旧条（r384A/r1113A/r1122A/r1148C 等）不记 Dify External Agent 适配器的准入/请求/结果契约；r1601C-4 OTel 裸地址补 `/v1/traces` 是 Dify 自建 OTel，非第三方 SaaS 端点矩阵；r1601C-10 仅记 new Agent Capture content 默认关，不再重复。
- 明确不重复落：知识库配额/存储计量（r1551A-3/r1180A-2）、限流按操作计数与免计白名单（r1550A-1）、维护页 7 天 stale/失败新版仍服务旧版/Tidy 耗推理 token（r990B/r1175A-3/r1396A/r1600A-6）、检索深度 Fast/Deep/Research 与换模型成本（r1553A-1/r1175A-1/r1178B-2）、多模态三向检索（r1178A-1/r990B）、检索测试页（r1019C）、Iteration 并行上限 10（r1032A/r1133C/r1130B）、User Input 单 Canvas 一个与 `userinput.files` legacy（r1030B）。

## 三、落地点（8 点 / 3 宿主）

| 编号 | 宿主 | 提升层 | 独点 |
|---|---|---|---|
| r1602B-1 | research/local-semantic-search | 工具 / 安全边界 / 工作流 | Agent 知识库访问边界：Chatbot/legacy Agent/Text Generator 搜不了须重建；关 Workflow access 停全部工作流（含 test runs）且已用节点失败直到重开；关 API access 同时断已发布 Agents 与 Service API；新 Agent 按库名/描述自决且始终 Fast 深度；Coding Agent 走 MCP Connector（语义、只选开 Personal agents 的库、可 `KNOWLEDGE_MCP_TOKEN`、深深度耗系统推理模型 token）或 Dify CLI（像文件夹、只精确词不语义、可读你有权看的全部库）；撤权路径与下一次请求生效 |
| r1602B-2 | engineering/wb-agent-evaluation | 工具 / 工作流 | Langfuse：要 Secret/Public Key+Host；Host 是不含 `/api/public` 的区域/自托管 base URL，Dify 走 OTel 到 `/api/public/otel/v1/traces`，自托管须 ≥v3.63.0、新部署 v4；trace ID 在 Langfuse 为 32 位无横线 hex：UUID/32hex 保留数字去横线，其他 X-Trace-Id 取 hash、原值存 metadata `external_trace_id` |
| r1602B-3 | engineering/wb-agent-evaluation | 工具 / 工作流 | 观测后端 Endpoint 协议矩阵：Phoenix 自托管须公网可达、无认证可空 key、填 base URL 不追加 `/v1/traces`、Phoenix Cloud 填完整 space URL；Arize AX 默认 `https://otlp.arize.com` 必须 OTLP/gRPC collector、不用 path；阿里云 ARMS 只选 HTTP 导出、填 HTTP(S) base URL 保留端口、token 单独 License Key、禁 `adapt_<key>` 与 gRPC 端口 `8090`；Weave 项目须已存在且可写、Entity 留空用 key 默认 entity（可能是 team） |
| r1602B-4 | defaults/wb-flow-automation | 工作流 / 工具 | Dify 外部 A2A Agent 准入：公网 HTTPS:443 + 公共 CA + 无重定向；Card 在 `/.well-known/agent-card.json` 且严格匹配 A2A 1.0（未定义字段/类型错/除 Traceability 外 required extension 都拒）；`extendedAgentCard=true` 时须在 interface URL 下同 token 可取合法卡否则 `Could not verify the Agent Card.`；任务不得反问（INPUT_REQUIRED/AUTH_REQUIRED 会挂到 wait limit） |
| r1602B-5 | defaults/wb-flow-automation | 工作流 / 工具 / 可复用 Skill | Dify→外部 A2A 请求：文本 part 永远第一且 `mediaType: text/plain`（空也发）；文件 base64 `raw` 逐个 part，最多 5 个、文档 15MB/图 10MB/总 30MB；只发 Card `defaultInputModes` 五类（skill 级忽略；`text/plain` 也收 TXT）；`contextId` 仅已发布 Chatflow 第二回合并 agent 曾返回时带（Cancel and retry 也带；Iteration/Loop、换 agent 重发布、改 connection/Card 后不带），Dify 不发历史，无 contextId 即新会话，Preview/debug 每回合新起；`messageId` 每次新且不自动重发；`acceptedOutputModes` 恒空、Dify 不挑 skill |
| r1602B-6 | defaults/wb-flow-automation | 工作流 / 工具 / 可复用 Skill | Dify←外部 A2A 结果：30 秒内可回 `message` 否则 `task`，首响应须 30 秒内 HTTP 2xx JSON；只从 completed Task artifacts 或 Message parts 读结果（`status.message`/history 不算），默认必填 `text` 缺则 `Required output text was not provided.`；JSON 对象 text parts 被忽略；文件仅 PDF/TXT/MD/PNG/JPEG、HTTPS URL 无 token 无重定向，多文件需 artifact `name`；Message 须 `ROLE_AGENT`+`contextId`，拒绝 A2A 0.3 `kind` 与无 messageId 的 status message；`GET tasks/{id}` 约 5 秒一次、裸 Task 同 id；取消确认 30 秒须真停才报 CANCELED，不能停回 501；停 test 最长 10 分钟 |
| r1602B-7 | defaults/wb-flow-automation | 工作流 / 可复用 Skill | Iteration 并行模式写同一 conversation variable 会互相覆盖，连 Append 都可能丢 items；要么关闭 Parallel Mode，要么在 Iteration 节点之后用其输出一次性赋值 |
| r1602B-8 | defaults/wb-flow-automation | 安全边界 / 工具 / 工作流 | User Input Hidden & Pre-Filled 不是 secret：值走 URL query，可见于地址栏/浏览历史/网络流量，凭证应放 Environment Variables；与 Required 互斥；Single File/File List 不支持；可设默认回退值；Preview 仍显示；需先发布 app 再预填 |

## 四、改动文件

- `research/local-semantic-search/SKILL.md` 1.14.26→**1.14.27**（+1 条路由）+ `references/knowledge-base.md`（+r1602B-1）
- `engineering/wb-agent-evaluation/SKILL.md` 1.287.8→**1.287.10**（+2 条路由）+ `references/knowledge-base.md`（+r1602B-2、r1602B-3）
- `defaults/wb-flow-automation/SKILL.md` 1.31.20→**1.31.25**（+5 条路由）+ `references/knowledge-base.md`（+r1602B-4~6、r1602B-7、r1602B-8）
