# 学习轮 r999A · 技能脚本自包含运行器/内联依赖 · Anthropic Claude MCP beta 契约 · n8n comms Block Kit 静默失败/显示名陷阱/横切纪律

日期：2026-11-20 ｜ 批次：r999 第 1 轮（A）｜ 判重基准：r998A/B/C 各 SKILL.md 尾节 + r997A/B/C + workbuddy 721 条（无新增）

## 十站实拉哈希（全量逐站重新实拉）

| # | 站点 | 结果 | 字节 | 哈希 | 与 r998C 比对 |
|---|---|---|---|---|---|
| 1 | dify | OK | 233194 | 1471f196c206 | 同 |
| 2 | n8n | OK | 494314 | 89e10005e957 | 同 |
| 3 | langflow | OK | 34883 | 3c62b479245d | 同 |
| 4 | activepieces | OK | 235663 | 858f3be02432 | 同 |
| 5 | pipedream | OK | 212288 | c25891945dc9 | 同 |
| 6 | agentskills | OK | 248335 | be35d974aab9 | **恢复 200**（r998 三轮均 504） |
| 7 | skills.sh | OK | 921021 | 361e2ab397ab | 变（榜单刷新） |
| 8 | openclaw | OK | 305380 | cf03d34c9e45 | 同 |
| 9 | modelscope | OK | 4683 | 3dde85021cef | 恒空壳（哈希变尺寸同） |
| 10 | waytoagi | OK | 232680 | 7b17a6936661 | 变（无收获） |

## 深挖实拉

| 文件 | 字节 | 哈希 | 备注 |
|---|---|---|---|
| agentskills optimizing-descriptions.mdx | 13151 | 5d6f72364f81 | **与 r997C 同哈希纯重复**，sa r997C 已覆盖，不落 |
| agentskills evaluating-skills.mdx | 16755 | 20e53ee90859 | **与 r997C 同哈希纯重复**，sa r997C+agent-eval r76-79 已覆盖，不落 |
| agentskills using-scripts.mdx | 12405 | 064185783e0f | headless 契约 sa84 已覆盖；one-off 运行器+内联依赖声明 0 命中→落地 |
| agentskills adding-skills-support.mdx | 20254 | e1a788f85876 | client-implementation 正确路径找到（docs/client-implementation/）；本轮未深挖落地 |
| pipedream connect/mcp/ai-frameworks/anthropic.md | 3899 | 1bd5b1f21ecf | .md alternate；Anthropic beta 形状 0 命中→落地 |
| pipedream connect/components/custom-tools.md | 6027 | 74f637d37b42 | Business plan 企业级门控，按"企业级不投入"不落 |
| n8n COMMS_NODES.md | 6294 | 64b6935ff7be | node-configuration references；comms 陷阱 0 命中→落地 |

## 判重表（双键）

| 候选点 | 既有锚点 | 判定 |
|---|---|---|
| specification 渐进披露三层 token/500 行/单层引用 | cc 207/564/623/728/761 | 纯重复，不落 |
| optimizing-descriptions train-val/trigger rate/near-miss | sa r997C（同哈希 5d6f72364f81）+sa80/235/250 | 纯重复，不落 |
| evaluating-skills with/without/快照/timing/三信号 | sa r997C（同哈希 20e53ee90859）+agent-eval r76-79+sa r941B | 纯重复，不落 |
| using-scripts headless 非交互契约 | sa84 | 纯重复，不落 |
| using-scripts one-off 运行器+PEP 723 内联依赖 | 全库 0 命中（uvx/PEP 723/uv run grep=0） | 新，落地 |
| Anthropic beta.messages mcp_servers/authorization_token/betas | mcp r998C 管 OpenAI 形状；anthropic 0 命中 | 新（跨宿主形状增量），落地 |
| Slack blocksUi 裸数组静默丢富内容 | 全库 0 命中 | 新，落地 |
| comms 显示名≠值/判别字段/placement/Telegram/attribution/SMTP | ed r998C get_node_types 通用+ed1948 retry 通用；具体 comms 0 命中 | 新，落地 |
| custom-tools ~/前缀/key@version/pd publish | Business plan 企业级门控 | 企业级不投入，不落 |

## 落地点（4 点，3 文件）

| # | 文件 | 独有点 | 提升层 |
|---|---|---|---|
| 1 | wb-skill-authoring 1.339.0 | 脚本自包含运行：one-off 运行器 uvx/pipx/npx/bunx/deno/go 钉版本+声明前置+复杂移入脚本；内联依赖 PEP 723/Deno npm:/Bun 自动装/Ruby bundler/inline 单命令无 manifest | 可复用 Skill/工具 |
| 2 | mcp-builder 1.23.0 | Anthropic Claude MCP beta.messages.create mcp_servers type:url+authorization_token+betas mcp-client-2025-04-04+v3 query-string 范围（区别 OpenAI headers） | 工具/工作流 |
| 3 | wb-execute-discipline 3.950.0 | Slack Block Kit blocksUi 必须包 {blocks:[...]}，裸数组静默接受→富内容丢发 plain text 无错误无警告；活数组表达式禁字符串化混合 | 工具/工作流 |
| 4 | wb-execute-discipline | comms 显示名≠内部值(post/getAll)+判别字段(select/thread_ts/webhook-oauth/emailFormat)+顶层vs options placement+Telegram parse_mode snake_case/MarkdownV2+横切(attribution 默认移除/幂等 Data Table/retryOnFail/SMTP 兜底/body 就地建) | 工具/工作流 |

## 套件核查

ponytail 1.100.0 / mts 1.149.0 / cc 3.962.0：本轮增量落领域技能（sa/mcp/ed），三核心无适用增量，不升版。

## 清理

A999-* 临时文件跑完即删；保留抓取工具与留痕/技能产物。
