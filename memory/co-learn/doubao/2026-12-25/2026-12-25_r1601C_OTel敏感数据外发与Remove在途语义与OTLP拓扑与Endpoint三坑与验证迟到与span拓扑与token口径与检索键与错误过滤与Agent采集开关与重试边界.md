# r1601-C 学习留痕（2026-12-25 · Dify OpenTelemetry 可观测性深挖）

## 一、信源实拉

14 站全量逐站实拉（C 轮独立重抓）：14/14 成功；dify 首跑未成第 2 次 200，其余 13 站 attempts=1。文件 `/tmp/r1601/sites/C_*.html`，记录 `fetch_C.json`：

| 站点 | 字节 | sha256 前12 | 尝试 |
|---|---:|---|---:|
| dify | 180378 | 434338f1bc84 | 2 |
| n8n | 521571 | b64103455385 | 1 |
| langflow | 45779 | 2bba65999a96 | 1 |
| activepieces | 5707 | 4f577cab807b | 1 |
| pipedream | 178008 | 3790384cb441 | 1 |
| anthropic-skills | 237893 | d6e8f5992e28 | 1 |
| skills-sh | 943937 | 5f66c436372e | 1 |
| skillhub | 348784 | 243896e98ccc | 1 |
| deeplearning | 163580 | 3f77bb7f0e94 | 1 |
| trending | 625550 | 40c0b95033b7 | 1 |
| topics-ai | 544311 | a4e24001b83a | 1 |
| openclaw | 291054 | bb62e8240469 | 1 |
| waytoagi | 380705 | 6f14c5eb11a5 | 1 |
| deepseek-plugin | 117726 | b1597591ba68 | 1 |

动态站 B→C 哈希变动 6 站，`href` 均无新增链接。Dify 深挖：C 轮新鲜实拉 3 篇 .md 到 `/tmp/r1601/docs/C/`：`integrate-opentelemetry`（200，13,429B，sha d5d1eae565ee）本轮采用；`integrate-langfuse`（503×2 后 200，19,633B）与 `knowledge-pipeline-orchestration`（503 后 200，30,291B）备存未落地。全 130 篇索引中本轮只取 OTel 页，11 个点均来自同一手文档不同事实面。

## 二、双键查重

来源标识（Dify docs URL 路径 + r1601C 编号）＋概念词，逐条 `q.py` 全仓 `*.md` 子串检索（跳 `memory/co-learn/doubao`）：`doesn't mask values that look like secrets` / `over HTTP, not gRPC` / `one tracing provider at a time` / `transport headers` / `Dify never shows saved headers again` / `Some collectors accept Save's test without checking them` / `Testing a single node doesn't send the app's trace` / `dify.metadata` / `dify.cost.amount` / `only on LLM spans` / `X-Trace-Session-Id` / `Up to 128 letters` / `second root` / `Capture content` / `Capture Agent internals` / `generic message` / `keeps trying for about five minutes` / `even after Remove` 均 0 命中。

既有相邻条目的边界：wb-agent-evaluation 只提过 Langfuse/OpenAI Agents SDK 的 OTLP 迁移和 n8n `traceparent` 审计，不含 Dify 的端点/headers/span 拓扑/采集开关；wb-debug-loop 旧条是通用排障与 Dify 单节点调试，不含 OTel 错误 span 与重试丢弃规则；wb-max-token-saver 为输出压缩域，但 token/cost 计量口径（C-7）归其成本账本。均非重复。

## 三、落地点（11 点 / 5 宿主）

| # | 独点 | 宿主 | 提升层 |
|---|---|---|---|
| r1601C-1 | OTel trace 原样带输入输出/prompt 且不脱敏密钥，只能发允许存该数据的后端 | system/si-safety-governance | 安全边界/工具 |
| r1601C-2 | 关闭/Remove tracing 只取消待发重试，在途 Agent 仍按旧设置发完；改 standby 也不跟随 | system/si-safety-governance | 安全边界/外发止损 |
| r1601C-3 | Dify 用 OTLP over HTTP 非 gRPC，HTTP receiver 常 4318；须公网可达；每应用一次只发一个 provider，多后端靠 Collector | engineering/wb-agent-evaluation | 工具/可观测接入 |
| r1601C-4 | 裸 Endpoint 自动补 /v1/traces、其他路径原样；别填传输头；保存后 headers 不回显且改 Endpoint 清空 | engineering/wb-agent-evaluation | 工具/连接配置 |
| r1601C-5 | Save & Enable 通过≠收到 trace：部分 Collector 不验凭证；须整应用跑一次；重试可迟 5 分钟以上 | engineering/wb-artifact-verification | 验证/工具 |
| r1601C-6 | span 拓扑按应用类型：Workflow 阶梯、Chatflow message→workflow、Chatbot llm span 覆盖整条消息、Agent 调 workflow 单独 trace | engineering/wb-agent-evaluation | 工具/可观测模型 |
| r1601C-7 | token/cost 属性只在 LLM span，全量读 workflow 或节点 span 的 dify.metadata.total_tokens/total_price | defaults/wb-max-token-saver | 成本核算/工具 |
| r1601C-8 | X-Trace-Session-Id 顶掉 gen_ai.session.id 致 conversation ID 查不到；Agent 忽略；Agent 需独立 Service name | engineering/wb-debug-loop | 工具/trace 检索 |
| r1601C-9 | 按 error status 筛 span 会含被 Error Handling 接住的步骤，run 仍可成功：error span≠失败 run | engineering/wb-debug-loop | 工作流/可观测判读 |
| r1601C-10 | Agent tracing 两开关：关 internals 丢模型/token/cost，关 content 输入输出为空且错误被换通用文案；new Agent node 跟随工作流设置 | engineering/wb-agent-evaluation | 工具/排障定位 |
| r1601C-11 | OTel 端点故障：连接失败重试约 5 分钟（Agent 约 10），拒绝/超 30 秒/发送后断连不重试；standby 须重填 headers | engineering/wb-debug-loop | 工作流/可观测容错 |

## 四、功能套件检查

wb-ponytail 1.118.3 / wb-max-token-saver 1.237.13 / wb-context-compressor 4.111.26 三件覆盖输出压缩、输入聚焦、守纪律省步数；本轮仅 wb-max-token-saver 因承接 token/cost 计量口径自然 +1 版本，无增删。判据=功能覆盖完整非固定数量。

## 五、自检

land.py dry：11 个 id 未落地、每条 hit 在 C 轮新鲜源文件空白归一化后逐串存在、body 均含提升层；落地后版本末位 +1、路由行单行、行数 ≤499（si-safety 450、agent-evaluation 380、artifact 414、max-token 414、debug-loop 407）。commit 见 git log。
