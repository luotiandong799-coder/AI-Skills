# r1601-B 学习留痕（2026-12-25 · Dify Web App/可观测性深挖）

## 一、信源实拉

14 站全量逐站实拉（B 轮重新抓取，不沿用 A 结论）：14/14 成功，全部 attempts=1。文件 `/tmp/r1601/sites/B_*.html`，记录 `fetch_B.json`：

| 站点 | 字节 | sha256 前12 | 尝试 |
|---|---:|---|---:|
| dify | 180378 | 434338f1bc84 | 1 |
| n8n | 521571 | b64103455385 | 1 |
| langflow | 45779 | 2bba65999a96 | 1 |
| activepieces | 5707 | 4f577cab807b | 1 |
| pipedream | 178008 | 3790384cb441 | 1 |
| anthropic-skills | 237893 | e3bad6df2b40 | 1 |
| skills-sh | 943937 | d94c6aa1adbc | 1 |
| skillhub | 348773 | f2310f4d42e3 | 1 |
| deeplearning | 163579 | 5b6f21c1c7b1 | 1 |
| trending | 625550 | 681b99758ce2 | 1 |
| topics-ai | 544307 | c141c7d769dc | 1 |
| openclaw | 291054 | bb62e8240469 | 1 |
| waytoagi | 380705 | 6f14c5eb11a5 | 1 |
| deepseek-plugin | 117726 | b1597591ba68 | 1 |

动态站对比：anthropic-skills / skillhub / deeplearning / trending / topics-ai / waytoagi 相对 A 仅计数/nonce 级变化，`href` 无新增链接。
Dify 深挖：B 轮重新实拉 9 篇 .md（`/tmp/r1601/docs/B/`）：web-app-settings（503×3 后第 4 次 200）、workflow-webapp、chatflow-webapp、history-and-logs、workspace/tools、goto-anything、shortcut-key 成功；nodes/llm、nodes/start 3 次 503 未采用。本轮落地引用的 4 篇均来自 B 轮新鲜副本。

## 二、双键查重

来源标识（Dify docs URL 路径 + r1601B 编号）＋概念词，逐条 `q.py` 全仓 `*.md` 子串检索（跳 `memory/co-learn/doubao`）：`Web apps are public by default` / `Anyone with the URL can access them` / `Disabling features in your app configuration immediately removes them` / `changes automatically update embedded versions` / `Each row becomes one workflow execution` / `Unicode (UTF-8)` / `a workflow tool called from a Tool node shows up as that one node` / `Each workflow run creates a complete log entry` / `Only available for Workflow applications` / `up to 64 characters` / `Start Conversation` / `Every form field adds friction` 均 0 命中。

查重淘汰的旧覆盖：export-import-apps（r1014C 已落导出草稿/九类依赖/明文 secret/web 外观导入即生效）、app-run-limits（r1551B-2 已落请求到达即计/两把尺子/429 两因）、nodes/llm 结构化输出不支持回退 prompt 与推理标签分离（wb-execute-discipline 已落）、workspace/tools MCP 标识符/工具刷新/Workflow 冻结版本/header 缺省差异（r1019A）、start 节点决定发布形态（r1026B、r1144C）、Document Extractor 输出形状与表格转 Markdown/chardet/VTT（r1023A）。以上均不重复落地。

## 三、落地点（7 点 / 5 宿主）

| # | 独点 | 宿主 | 提升层 |
|---|---|---|---|
| r1601B-1 | Web App 默认公开，任何拿 URL 者可访问；内部用途先配 IP access control 再分享 | system/si-safety-governance | 安全边界/发布检查 |
| r1601B-2 | Web App 设置点 Publish 即上线，但停用功能立即从已发布应用移除；嵌入页自动同变 | engineering/wb-release-maintain | 工作流/发布生效时延 |
| r1601B-3 | Workflow 批量一行一跑；CSV 必须 UTF-8；失败行标错且照样占 run 配额 | defaults/wb-flow-automation | 工作流/批量输入契约 |
| r1601B-4 | Workflow 工具在 Tracing 折叠为一个 Tool 节点，看内部节点须点该节点 TRACING | engineering/wb-debug-loop | 工具/嵌套追踪 |
| r1601B-5 | Run History 管自测、Logs 管线上用户；Result 仅 Workflow，Detail 看输入输出元数据、Tracing 看耗时流向 | engineering/wb-debug-loop | 工具/可观测性分流 |
| r1601B-6 | Web 输入占位提示上限 64 字符且仅聊天类应用；应用描述建议 160 字符内 | system/prompt-surface | 提示工程/界面文案约束 |
| r1601B-7 | 预对话表单是硬门：必填全填 Start Conversation 才激活，每多一栏增加摩擦 | system/prompt-surface | 提示工程/对话入口设计 |

## 四、功能套件检查

wb-ponytail / wb-max-token-saver / wb-context-compressor 覆盖完整（省步数、输出压缩、输入聚焦），本轮无增删；判据为功能覆盖完整非固定数量。B 轮未改其版本。

## 五、自检

land.py dry：7 个 id 未落地、每条 hit 在 B 轮新鲜源文件空白归一化后逐串存在、body 含提升层；落地后版本末位 +1、路由行单行、行数 ≤499（si-safety 448、release 415、flow 408、debug-loop 404、prompt-surface 307）。commit 见 git log。
