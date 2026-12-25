# r1604-B 学习留痕（2026-12-25 · Dify Agent KB 访问断流 / MCP 与 CLI / classic 升级 / Tidy 冲突治理）

## 一、信源实拉

14 站全量逐站重新实拉：B 轮 14/14 成功（全部首跑 200，attempts=1）。文件 `/tmp/r1604/B/`，记录 `/tmp/r1604/B_meta.json`：

| 站点 | 字节 | sha256 前12 | 尝试 |
|---|---:|---|---:|
| dify | 180378 | 434338f1bc84 | 1 |
| n8n | 521571 | b64103455385 | 1 |
| langflow | 45779 | 2bba65999a96 | 1 |
| activepieces | 237393 | 41f2966d9aaa | 1 |
| pipedream | 178008 | 3790384cb441 | 1 |
| anthropic-skills | 823097 | bdf8a6353acb | 1 |
| skills-sh | 943937 | 9381a540412d | 1 |
| skillhub | 348717 | 226f56885b25 | 1 |
| deeplearning | 71366 | 52b803cf66f5 | 1 |
| trending | 625550 | 71d12da3a9ea | 1 |
| topics-ai | 544312 | 258074379170 | 1 |
| openclaw | 291054 | bb62e8240469 | 1 |
| waytoagi | 380705 | 6f14c5eb11a5 | 1 |
| deepseek-plugin | 118093 | 34b6d3a7d84a | 1 |

深挖 Dify 官方文档 5 页：`knowledge-base/create-knowledge-base.md`（3,982B `f5668323a3f4`）、`knowledge-base/overview.md`（3,622B `8ed593999d5e`）、`knowledge-base/use-knowledge-in-apps.md`（7,143B `b3fd24f9147f`）、`knowledge-base/upgrade-from-classic.md`（5,918B `2546dea2dd99`）、`knowledge-base/maintain-knowledge-base.md`（4,891B `e5cbea3edfc8`）。`create` 的“先小后全/同步频率/15MB”与 r990C 重叠 70% 不落；本轮只收新段（访问开关、MCP/CLI、升级合同、Tidy）。其余 13 站首页均抓取并核对，无可新增独点。

## 二、双键查重

按「来源标识（Dify `knowledge-base/*` + r1604B）＋概念词」全库 `rg -F`：
- 0 命中且入库：`Workflow access`、`Personal agents`、`Allow members to connect personal agents`、`from the agent's next request`、`always at the Fast retrieval depth`、`KNOWLEDGE_MCP_TOKEN`、`knowledge_fs`、`Member connections`、`Upgrading builds`、`fails the whole upgrade`、`All Knowledge Bases`、`a scoped key doesn't`、`Enable Tidy`、`Detect factual conflicts`、`Use this statement`、`Copies & overlap`、`conflicting facts`。
- 旧命中核对：`API access` 仅命中 OAuth/delegated access 语境；`MCP Connector` 仅命中 Anthropic Messages API 直连文档；`personal access tokens` 仅指登录令牌、不涉 Agent KB。均与本轮知识库控制面无关。
- 明确不重复落：`create-knowledge-base` 的先小后全/自定义同步间隔 1h–30d/15MB 与 r990C 重叠约 70% 淘汰；`overview` 的 beta 与 retrieval depth 概念已在 r1178B；`maintain` 的 stale 7 天/低置信度/黄金问题/同名新增等已在 r1396A/r718C，本轮仅收新增的 Tidy 段。

## 三、落地点（4 点 / 1 宿主）

| 编号 | 宿主 | 提升层 | 独点 |
|---|---|---|---|
| r1604B-1 | meta/knowledge-governance | 工作流 / 工具 | Workflow access 关闭连测试运行一起断、已接工作流节点失败；API access 同时断 new Agent 与 Service API；Personal agents 控 MCP；工作区总闸暂停全体成员连接；改动从下一次请求生效；new Agent 检索恒 Fast |
| r1604B-2 | meta/knowledge-governance | 工具 / 可复用 Skill | MCP Connector 语义检索可挑库结果回链，令牌走 `KNOWLEDGE_MCP_TOKEN`、深搜消耗库系统推理模型；Dify CLI `knowledge_fs` 像文件夹精确词、能读全部可见 Agent KB、只读登录时打开的工作区 |
| r1604B-3 | meta/knowledge-governance | 工作流 / 工具 | classic 升级是旁路复制：原库不动、全量重索引、sections/summaries/chunks 全新；All Knowledge Bases key 通、scoped key 不通；新推理模型 default+Fast、换模型不自动重建；任一超 15MB/不支持文件整次失败；数据源默认 manual sync；Chatbot/legacy Agent/Text Generator 留旧库 |
| r1604B-4 | meta/knowledge-governance | 工作流 / 工具 | Tidy 查重/重叠不花 token、事实冲突花库系统推理模型 token；`Use this statement` 把对方 passage 改写且不可撤销，只有重索引/改源同步才还原源文；决定可在状态筛选 Undo |

## 四、改动文件

- `meta/knowledge-governance/SKILL.md` 1.22.0→**1.22.4**（+4 条路由）+ `references/knowledge-base.md`（+r1604B-1 至 r1604B-4）
