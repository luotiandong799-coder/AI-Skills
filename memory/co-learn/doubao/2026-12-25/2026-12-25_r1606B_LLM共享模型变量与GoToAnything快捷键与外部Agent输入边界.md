# r1606-B 学习留痕（2026-12-25 · Dify LLM 共享模型变量 / Go to Anything 与画布快捷键 / 外部 Agent 节点输入边界）

## 一、信源实拉

14 站全量逐站重新实拉（B 轮，独立抓取，未复用前轮）：14/14 成功（n8n 2 次、trending 2 次、topics-ai 3 次，其余首跑成功）。文件 `%TEMP%\r1606\B\raw\`，记录 `%TEMP%\r1606\B\meta.json`：

| 站点 | 字节 | sha256 前12 | 尝试 |
|---|---:|---|---:|
| dify | 180378 | 2f8517c69e0b | 1 |
| n8n | 521571 | b64103455385 | 2 |
| langflow | 45779 | 2bba65999a96 | 1 |
| activepieces | 237393 | 37915dffd97b | 1 |
| pipedream | 178008 | 3790384cb441 | 1 |
| anthropic-skills | 237885 | a12a6c49b444 | 1 |
| skills-sh | 943937 | 6d5d63d14069 | 1 |
| skillhub | 339954 | ae4eaa95465c | 1 |
| deeplearning | 145089 | 8e6f1902688f | 1 |
| trending | 625543 | 54802b9f50ae | 2 |
| topics-ai | 544305 | a19e900ebbe6 | 3 |
| openclaw | 291054 | bb62e8240469 | 1 |
| waytoagi | 380705 | 6f14c5eb11a5 | 1 |
| deepseek-plugin | 118093 | 34b6d3a7d84a | 1 |

深挖 Dify 官方文档（复用本批 130 篇独立缓存 `%TEMP%\r1606\docs_all\`）：`nodes/llm.md`（8,739B `f4b6bb3c760e`）、`build/goto-anything.md`（2,558B `69a17a107486`）、`build/shortcut-key.md`（2,322B `8cb9590e18ec`）、`nodes/agent.md`（22,035B `8d7d98ed3558`）。其余 13 站首页已抓取逐站核对，未发现本轮新增独点。

## 二、双键查重

按「来源标识（Dify `nodes/llm`、`build/goto-anything`、`build/shortcut-key`、`nodes/agent` 外部 Agent 段 + r1606B）＋概念词」全库 `rg -F`（排除 `memory/co-learn` 旧留痕）：
- 0 命中且入库：`LLM` 类型变量 + `variable mode`、`model selection in an environment variable`、`The variable carries the provider, model, and model parameters`、`updates every node bound to it`、`Go to Anything`、`Ctrl + K`、`@knowledge`、`Comment mode`、`Organize nodes`、`Zoom to fit`、`Click outside the field first`、`only when one is open`、`Default input formats`、`PDF, TXT, MD, PNG, and JPEG`、`200 KB`（外部 Agent 语境）、`what reaches the agent each turn is the task`、`insert query`、`Any other file makes the node fail`。
- 边界校正：r1602B-8 已落 User Input Hidden 非机密、凭证放 Environment Variables，本轮 B-1 是 LLM 类型变量承载模型与参数，只共用入口；r1602B-5 已落 A2A 请求 5 文件/15MB/10MB/30MB 限额，本轮 B-3 不重述限额，只补 200 KB task、文件类型白名单与 Chatflow `query`/`files` 显式引用；r1603A-5/6 已落 wait limit 与共享预算，本轮只作边界引用。

## 三、落地点（3 点 / 1 宿主）

| 编号 | 宿主 | 提升层 | 独点 |
|---|---|---|---|
| r1606B-1 | defaults/wb-flow-automation | 工具 / 工作流 | 多 LLM 节点共用同一模型：Environment Variables 建 **LLM 类型**变量并选模型参数；各 LLM 节点 Model 字段切 **variable mode** 绑定；变量承载 provider/model/参数，prompt 留各节点；改变量同步更新全部绑定节点 |
| r1606B-2 | defaults/wb-flow-automation | 工具 / 工作流 | `⌘/Ctrl+K` 开 Go to Anything，文本框内快捷键不响应须先点外面；`@app`/`@knowledge`·`@kb`/`@plugin`/`@agents`/`@node`；`/create`·`/new`、`/refine`·`/improve`（仅画布打开时）及 `/go`/`/docs` 等命令；`V/H/C` 模式、`Shift` 高亮变量连线、`Ctrl/Cmd+O` 整理节点、`Ctrl/Cmd+1`、`Shift+1/5`、`Alt/Option+R`、`Ctrl/Cmd+D`、撤销/重做 |
| r1606B-3 | defaults/wb-flow-automation | 工作流 / 工具 | 外部 Agent task 文本+已填文本变量 ≤200 KB，超长节点失败且不到 Agent；Chatflow 每轮只发 task，要传用户消息须 `/` 插 `query`（User Input）与 `files`；仅发 PDF/TXT/MD/PNG/JPEG 且须被 Agent overview 的 Default input formats 按名或 `image/*` 覆盖，其他文件节点失败；User Input 文件字段 Support File Types 要对齐 |

## 四、改动文件

- `defaults/wb-flow-automation/SKILL.md` 1.32.4→**1.32.7**（+3 条路由）+ `references/knowledge-base.md`（+r1606B-1、+r1606B-2、+r1606B-3）
- 留痕：本文件。

## 五、功能套件检查

wb-ponytail / wb-max-token-saver / wb-context-compressor 三件覆盖完整，无增删；本轮无套件升级。

## 六、自检

3 个 id 未落地前全库 0 命中；每条逐串命中均在源文件空白归一化后命中（5/5、18/18、9/9）；SKILL.md 行数 427 ≤500；版本末位 +3。