# r1607-C 学习留痕（2026-12-25 · Dify Agent 单次运行硬上限 / Agent 检索三条隐性收窄 / 文档不活跃自动停用与 chunk 结构锁定）

## 一、信源实拉

14 站全量逐站重新实拉（C 轮，独立抓取，未复用前轮）：14/14 成功，全部首跑成功（attempts 14）。文件 `%TEMP%\r1607\C\raw\`，记录 `%TEMP%\r1607\C\meta.json`：

| 站点 | 字节 | sha256 前12 | 尝试 |
|---|---:|---|---:|
| dify | 180378 | 2f8517c69e0b | 1 |
| n8n | 521571 | b64103455385 | 1 |
| langflow | 45779 | 2bba65999a96 | 1 |
| activepieces | 237032 | 242fe440400d | 1 |
| pipedream | 178008 | 3790384cb441 | 1 |
| anthropic-skills | 237886 | d1ff5524c39e | 1 |
| skills-sh | 943937 | 5691b2dd1b20 | 1 |
| skillhub | 339957 | c8d2b64d5f2a | 1 |
| deeplearning | 144728 | 5b03da1ff57b | 1 |
| trending | 625543 | b7a9e755731a | 1 |
| topics-ai | 544305 | c66853124b1c | 1 |
| openclaw | 291054 | bb62e8240469 | 1 |
| waytoagi | 380797 | 1d3860430f31 | 1 |
| deepseek-plugin | 117726 | 50638e901d81 | 1 |

逐站核对：activepieces / anthropic-skills / skillhub / deeplearning / trending / topics-ai 与 B 轮哈希不同但可见文本差异为 0（动态渲染/缓存差异）；waytoagi 新增 12-24 日榜 3 条标题（Hello Mona 图文教程 / Agent Eval 全景图 2026.12 / MiniMax Bunny Harness 工程拆解）并替换 2 条旧标题，未形成本轮注入点。其余 7 站哈希与 B 轮一致，逐站实拉重新确认无新增。深挖 Dify 官方文档：`build/new-agent/build.md`（22,358B `bc9fb54196ec`）、`knowledge/manage-knowledge/maintain-knowledge-documents.md`（7,641B `7e4f92168a21`）。

## 二、双键查重

按「来源标识（Dify `build/new-agent/build`、`knowledge/manage-knowledge/maintain-knowledge-documents` + r1607C）＋概念词」全库 `rg -F`/`rg -i`（排除 `memory/co-learn` 旧留痕）：
- 0 命中且入库：`stopped after 1 hour`、`unfinished reply is discarded`、`cap of 500 per run`、`500 model requests`、`The agent always searches at Fast`、`single Economical knowledge base`、`Weighted Score appears only`、`same embedding model from the same provider`、`none is external`、`automatically disabled to optimize performance`、`inactivity period varies by subscription plan`、`Sandbox: 7 days`、`Professional & Team: 30 days`、`re-enabled with one click`、`chunk structure is shared`、`cannot be changed once set`、`Each document can have its own chunking settings`。
- 主动剔除的重复候选：Webhook Trigger 的 Content-Type 矩阵/响应码 200–399/Header 连字符转下划线已在 r1026C、r1033A；Integration Trigger 的 10 订阅/监听态/输出变量不可改已在 r1024B；Parent-child 子块作检索钩子/编辑单向传播/文档三态已在 r1018C；检索 2,000/12,000 字符双层预算已在 r1018A/r1179B；关 API access 只挡已发布 agent、Build/Preview 仍可查已在 r1600A-7；回复文件 50MB 上限已在 r1603A-3；上述均不重复落地。

## 三、落地点（3 点 / 2 宿主）

| 编号 | 宿主 | 提升层 | 独点 |
|---|---|---|---|
| r1607C-1 | defaults/wb-max-token-saver | 工具 / 工作流 | Dify Agent 单次 run 满 1 小时即停（Web/Service API/Workflow 均同）且未完成回复丢弃；每次 run 最多 500 次模型请求，重度推理与高频工具调用更快耗尽 |
| r1607C-2 | meta/knowledge-governance | 工具 / 可复用 Skill | Dify Agent 检索固定走 Fast（调深 retrieval depth 无效）；单挂一个 Economical 知识库时 Score Threshold 完全无效；Weighted Score 仅在全部 High Quality + 同 provider 同 embedding 模型 + 无外部知识库时才出现 |
| r1607C-3 | meta/knowledge-governance | 工作流 / 可复用 Skill | Dify 文档长期未更新/未检索会被自动禁用（Sandbox 7 天、Professional & Team 30 天，Pro/Team 可一键重新启用）；chunk 参数可按文档设，但 chunk 结构全库共享且设定后不可更改 |

## 四、改动文件

- `defaults/wb-max-token-saver/SKILL.md` 1.237.2→**1.237.3**（+1 条路由）+ `references/knowledge-base.md`（+r1607C-1）
- `meta/knowledge-governance/SKILL.md` 1.22.11→**1.22.13**（+2 条路由）+ `references/knowledge-base.md`（+r1607C-2、+r1607C-3）
- 留痕：本文件。

## 五、功能套件检查

wb-ponytail / wb-max-token-saver / wb-context-compressor 三件覆盖完整，无增删；本轮无套件升级。

## 六、自检

3 个 id 未落地前全库 0 命中；每条引文均在对应 Dify 源文件去 Markdown 装饰/空白归一化后命中；SKILL.md 行数均 ≤500（knowledge-governance 恰 500 行）。
