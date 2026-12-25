# r1606-C 学习留痕（2026-12-25 · Dify OTel 入站 trace 关联 / Tracing 采集开关作用域 / 多模态检索文件格式边界）

## 一、信源实拉

14 站全量逐站重新实拉（C 轮，独立抓取，未复用前轮）：14/14 成功（dify 2 次、anthropic-skills 3 次、deeplearning 3 次、trending 4 次，其余首跑成功）。文件 `%TEMP%\r1606\C\raw\`，记录 `%TEMP%\r1606\C\meta.json`：

| 站点 | 字节 | sha256 前12 | 尝试 |
|---|---:|---|---:|
| dify | 180378 | 2f8517c69e0b | 2 |
| n8n | 521571 | b64103455385 | 1 |
| langflow | 45779 | 2bba65999a96 | 1 |
| activepieces | 237393 | 5c326f7de60d | 1 |
| pipedream | 178008 | 3790384cb441 | 1 |
| anthropic-skills | 237886 | e8b899f8a418 | 3 |
| skills-sh | 943937 | 6d5d63d14069 | 1 |
| skillhub | 339960 | 299ff02d4135 | 1 |
| deeplearning | 145089 | fd66fa2af74f | 3 |
| trending | 625543 | e79c255a8619 | 4 |
| topics-ai | 544305 | c2e3fc2efcd6 | 1 |
| openclaw | 291054 | bb62e8240469 | 1 |
| waytoagi | 380705 | 6f14c5eb11a5 | 1 |
| deepseek-plugin | 118093 | 34b6d3a7d84a | 1 |

深挖 Dify 官方文档（复用本批 130 篇独立缓存 `%TEMP%\r1606\docs_all\`）：`monitor/integrations/integrate-opentelemetry.md`（13,429B `d5d1eae565ee`）、`monitor/analysis.md`（4,824B `8f96c5c23d0d`）、`knowledge-base/multimodal-retrieval.md`（2,976B `290e80f93c63`）。其余 13 站首页已抓取逐站核对，未发现本轮新增独点。

## 二、双键查重

按「来源标识（Dify `monitor/integrations/integrate-opentelemetry`、`monitor/analysis`、`knowledge-base/multimodal-retrieval` + r1606C）＋概念词」全库 `rg -F`（排除 `memory/co-learn` 旧留痕）：
- 0 命中且入库：`join your own service's trace`、`always get a trace of their own instead`、`as OpenTelemetry's HTTP instrumentation does`、`32 hexadecimal characters or a UUID`、`OpenTelemetry trace IDs take the first form`、`Dify computes a trace ID from the value`、`second root in the trace`、`Authorize App content capture`、`It also lets the external agents the app calls send their inputs and outputs.`、`these switches have no effect.`、`editor runs and tests included.`、`the call also goes to the app's provider.`、`Text inside images in PDF files is read when either model accepts images.`、`Text inside images in Word, PowerPoint, and Excel files isn't read`、`searchable regardless of model choice`、`Office files: no.`。
- 边界校正：r1602A-2 是 `X-Trace-Id` 决定导出根 run ID 派生、r1602B-2 是 Langfuse 对 trace ID 归一、r1601C-8 是 `X-Trace-Session-Id` 顶掉会话检索键，均不是 OTel 入站 trace context join；r1601C-10 已落 Agent 两采集开关与 new Agent node 跟随 workflow，本条 C-2 只补 `Authorize App content capture` 改名、外部 Agent I/O 授权传播、classic 节点无效、编辑器/测试发 trace 与调用方 provider 双写；r990B-2/3 已落多模态三向矩阵、双文本仅 caption/alt、Fast 图找文不支持与换模型 Re-index，本条 C-3 只收文件格式边界；r1605C-1 是上传抽图为 chunk 附件而非读图内文字。

## 三、落地点（3 点 / 2 宿主）

| 编号 | 宿主 | 提升层 | 独点 |
|---|---|---|---|
| r1606C-1 | engineering/wb-agent-evaluation | 工具 / 工作流 | 仅 API 启动的 Workflow/Chatflow 可 join 调用方 trace，含 new Agent node 的 workflow 永远单独 trace；W3C `traceparent` 自动 join，否则 `X-Trace-Id` 或 `trace_id`；32 hex/UUID → join，≤128 位字母数字 `-` `_` → 不 join 但同值同 trace，其他忽略；Dify spans 共享 trace ID 但在后端显示为 second root |
| r1606C-2 | engineering/wb-agent-evaluation | 工作流 / 可复用 Skill | Agent Monitoring tracing 只作用自身 runs；进 Workflow/Chatflow 改用该 app 设置；Agent apps/new Agent node workflow 用 Capture Agent internals 与 Capture content（每步 I/O，会外发 prompt/消息/回复）；Workflow/Chatflow 顶部改叫 `Authorize App content capture` 且授权外部 Agent 发 I/O；classic Agent node 的 workflow 开关无效；外部 Agent tracing 需 Owner/Admin、每次调用含编辑器/测试都发 trace、双写调用方 provider |
| r1606C-3 | meta/knowledge-governance | 工作流 / 可复用 Skill | PDF 图片内文字在 embedding 或 reasoning 任一支持视觉时会被读；Word/PowerPoint/Excel 图片内文字永不读，需写进图片周围正文；Markdown/HTML 的 caption/alt 任何模型组合都可搜；双文本模型时 Markdown/HTML 只留 caption/alt、Office 完全不抽图 |

## 四、改动文件

- `engineering/wb-agent-evaluation/SKILL.md` 1.287.3→**1.287.5**（+2 条路由）+ `references/knowledge-base.md`（+r1606C-1、+r1606C-2）
- `meta/knowledge-governance/SKILL.md` 1.22.8→**1.22.9**（+1 条路由）+ `references/knowledge-base.md`（+r1606C-3）
- 留痕：本文件。

## 五、功能套件检查

wb-ponytail / wb-max-token-saver / wb-context-compressor 三件覆盖完整，无增删；本轮无套件升级。

## 六、自检

3 个 id 未落地前全库 0 命中；每条逐串命中均在源文件空白归一化后命中（10/10、16/16、5/5）；SKILL.md 行数均 ≤500（agent-evaluation 388、knowledge-governance 496）；版本末位按落点数递增。