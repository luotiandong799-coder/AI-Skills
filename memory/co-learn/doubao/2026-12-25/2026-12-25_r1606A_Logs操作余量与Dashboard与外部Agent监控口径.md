# r1606-A 学习留痕（2026-12-25 · Dify Logs 增量操作面 / Dashboard 四指标 / 外部 Agent 监控口径）

## 一、信源实拉

14 站全量逐站重新实拉（A 轮，独立抓取，未复用前轮）：14/14 成功。文件 `%TEMP%\r1606\A\raw\`，记录 `%TEMP%\r1606\A\meta.json`（trending 的 meta 误记失败，实际由 `curl.exe --noproxy '*' -L --http1.1` 成功抓取 625543B）：

| 站点 | 字节 | sha256 前12 | 尝试 |
|---|---:|---|---:|
| dify | 180378 | 2f8517c69e0b | 2 |
| n8n | 521571 | b64103455385 | 1 |
| langflow | 45779 | 2bba65999a96 | 1 |
| activepieces | 237393 | 05df9dcf9cea | 1 |
| pipedream | 178008 | 3790384cb441 | 1 |
| anthropic-skills | 237885 | 6814142371e5 | 1 |
| skills-sh | 943937 | 6d5d63d14069 | 1 |
| skillhub | 339969 | 6edfcc4b7139 | 1 |
| deeplearning | 145089 | 8e6f1902688f | 1 |
| trending | 625543 | 1b20ff8de730 | 5（urllib 4 次 IncompleteRead，curl 回退成功） |
| topics-ai | 544306 | 6f0c03aae23b | 2 |
| openclaw | 291054 | bb62e8240469 | 1 |
| waytoagi | 380705 | 6f14c5eb11a5 | 1 |
| deepseek-plugin | 118093 | 34b6d3a7d84a | 2 |

深挖 Dify 官方文档：`https://docs.dify.ai/_llms/en/cloud.txt` 索引解析 130 篇 `.md` 全量下载至 `%TEMP%\r1606\docs_all\`（130/130 成功，947,010B）。本轮取 `cloud/use-dify/monitor/logs.md`（8,189B `2d3bfcffe36e`）、`monitor/analysis.md`（4,824B `8f96c5c23d0d`）两页落地；其余 13 站首页已抓取逐站核对，未发现本轮新增独点。

## 二、双键查重

按「来源标识（Dify `monitor/logs`、`monitor/analysis` + r1606A）＋概念词」全库 `rg -F`（排除 `memory/co-learn` 旧留痕）：
- 0 命中且入库：`logged in that app, not in the tool's own app`、`session ID for web app and API usage`、`search words from its messages or the end user's session ID`、`search its inputs or outputs, or paste the run ID`、`raw prompt, an Agent app's tool iterations`、`Exporting logs requires the Owner or Admin role`、`annotations aren't included`、`one at a time in your workspace`、`most recent export from this app for 7 days`、`filter by the app_id column`、`Only the workspace owner can delete an archived month`、`Total Messages`、`Average User Interactions`、`Engagement depth per session`、`Reported tokens`、`Token reporting coverage`、`Average call duration`、`more than one exchange`、`Runs in the app editor and tests on the agent's overview page don't count.`、`each resend counts.`。
- 边界校正：r408B 已落 Preview/Test Run 排除、TRIGGER BY 四值、User Rate/Op. Rate 会话级聚合、归档 24h/CSV 六表/offload，本轮 Logs 只补当前 8,189B 页新增操作面，重复项不重述；r1600B-4 已落“搜索框不收窄导出”，本轮仅在 Logs 条中作已知边界引用；r1602A/B 系列只涉第三方 tracing 接入，与 Dashboard/外部 Agent 监控口径无关。

## 三、落地点（3 点 / 2 宿主）

| 编号 | 宿主 | 提升层 | 独点 |
|---|---|---|---|
| r1606A-1 | engineering/wb-debug-loop | 工作流 / 工具 / 可复用 Skill | workflow tool 运行记调用方 app；会话搜消息词/session ID、workflow run 搜 inputs/outputs/run ID；hover 看 token/latency 与 raw prompt/tool iterations/逐节点 trace；导出仅 Owner/Admin、不含 Op. Rate 与 annotations、后台串行、Last export 留 7 天；归档按 `app_id` 列筛单应用、仅 workspace owner 可删归档月 |
| r1606A-2 | engineering/wb-agent-evaluation | 可复用 Skill / 工作流 | Dashboard 四指标：Total Messages=Conversation volume；Active Users 只算 >1 次 exchange 的用户；Average User Interactions=每会话互动深度；Token Usage=资源消耗与成本；时间选择器看趋势，外部深挖接 Langfuse/LangSmith |
| r1606A-3 | engineering/wb-agent-evaluation | 工具 / 可复用 Skill | 外部 Agent 监控只计发布入口生产调用，编辑器与 overview 测试不计；Calls 含 failed/timeout/canceled，Cancel and retry 每次重发另计；Reported tokens 仅 Agent 自报、Dify 不自测；Average call duration 到 Dify 停止等待；Token reporting coverage 为上报调用占比 |

## 四、改动文件

- `engineering/wb-debug-loop/SKILL.md` 1.471.9→**1.471.10**（+1 条路由）+ `references/knowledge-base.md`（+r1606A-1）
- `engineering/wb-agent-evaluation/SKILL.md` 1.287.1→**1.287.3**（+2 条路由）+ `references/knowledge-base.md`（+r1606A-2、+r1606A-3）
- 留痕：本文件。

## 五、功能套件检查

wb-ponytail / wb-max-token-saver / wb-context-compressor 三件覆盖完整，无增删；本轮无套件升级。

## 六、自检

3 个 id 未落地前全库 0 命中；每条逐串命中均在源文件空白归一化后命中（38/38）；SKILL.md 行数均 ≤500；版本末位按落点数递增。