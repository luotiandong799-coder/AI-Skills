# 学习轮 r998C · AI Agent maxIterations/温度/流式/binary · Webhook 路径全局/responseMode · Respond 双重编码/200 陷阱 · File Stash 跨动作 · OpenAI 原生 MCP v3

日期：2026-11-20 ｜ 批次：r998 第 3 轮（C）｜ 判重基准：r998A/B 各 SKILL.md 尾节 + r997A/B/C + workbuddy 721 条（无新增）

## 十站实拉哈希（全量逐站重新实拉）

| # | 站点 | 结果 | 字节 | 哈希 | 与 B 轮比对 |
|---|---|---|---|---|---|
| 1 | dify | OK | 233194 | 1471f196c206 | 同 |
| 2 | n8n | OK | 494314 | 89e10005e957 | 同 B |
| 3 | langflow | OK | 34883 | 3c62b479245d | 同 |
| 4 | activepieces | OK | 235663 | 858f3be02432 | 变（内容轮换，同尺寸） |
| 5 | pipedream | OK | 212288 | c25891945dc9 | 同 |
| 6 | agentskills | FAIL 504 | - | - | 本批三轮均 504，走 GitHub .mdx 绕法 |
| 7 | skills.sh | OK | 921021 | 2aca96944501 | 同 |
| 8 | openclaw | OK | 305380 | cf03d34c9e45 | 同 |
| 9 | modelscope | OK | 4683 | fd0d1064f49c | 恒空壳 |
| 10 | waytoagi | OK | 232680 | bc9d97d4fa49 | 变（无收获） |

## 深挖实拉

| 文件 | 字节 | 哈希 | 备注 |
|---|---|---|---|
| AI_NODES.md | 3273 | 882ef07417df | node-configuration references |
| WEBHOOK_NODES.md | 3024 | 7c4961c6987f | node-configuration references |
| pipedream connect/components/files.md | 11686 | 08566c8db794 | .md alternate 清洁文本 |
| pipedream connect/mcp/ai-frameworks/openai.md | 6239 | b199b12d4afb | .md alternate |
| agentskills specification.mdx | 7166 | b9079c0c10b7 | 504 绕法成功；frontmatter 规则已被 sa/cc 覆盖，不落 |
| validation-subworkflow.ts | 404 | - | examples 路径不存在或改名，未挖到 |
| agentskills client-implementation/adding-skills-support | 404 | - | skill-creation 与 docs 根均 404，正确路径待探 |

## 判重表（双键）

| 候选点 | 既有锚点 | 判定 |
|---|---|---|
| maxIterations 默认 10 偏低须升 30-50+/cap hit 抛错 | ed 1634 "10 防无限循环"、cc 289 "熔断可能返回 Success" | n8n Agent 具体默认值+抛错语义=增量合并，落地 |
| temperature 0 确定性/get_node_types 活形状/options.batching | cc 1147/4451 管 SplitInBatches 热路径 | Agent 内置 batching 不同轴+温度/活形状=新，落地 |
| 流式三对齐/passthroughBinaryImages 仅模型可见 | 全库 0 命中 | 新，落地 |
| Webhook 路径全局唯一/responseMode 四模式/输出结构 | 全库 0 命中 | 新，落地 |
| Respond 双重编码/responseCode 200 错误路径/多 Respond 先触发 | av r564C 序列化往返泛化；ed r997A 4xx5xx 分治 | 具体 Respond 参数陷阱=增量，落地 |
| File Stash stashId/presigned 30min/2GB/file-ref/跨动作 | 全库 0 命中 | 新，落地 |
| OpenAI responses.create type:mcp/v3 端点/require_approval | cc 3010/3040/3906 管 x-pd headers/v2/per-user | SDK 形状+v3+审批设置=增量，落地 |
| 模型路由成本段（小模型分类/大模型推理/frontier） | 用户偏好剔除模型路由 | 不落 |
| agentskills specification frontmatter name/description | sa/cc 已覆盖 | 纯重复，不落 |
| Webhook 入站鉴权走触发器 authentication 非 IF | si r997B 已覆盖 | 纯重复，仅引用 |

## 落地点（6 点，2 文件）

| # | 文件 | 独有点 | 提升层 |
|---|---|---|---|
| 1 | wb-execute-discipline 3.949.0 | Agent maxIterations 默认 10 偏低升 30-50+/cap 抛错、temperature 0 确定性、get_node_types 活形状、options.batching | 工具/工作流 |
| 2 | wb-execute-discipline | 流式三对齐（trigger/agent/responder）、passthroughBinaryImages 仅模型可见工具不可收 | 工具/工作流 |
| 3 | wb-execute-discipline | Webhook 路径实例全局唯一、responseMode 四模式行为表、输出结构 executionMode | 工具/工作流 |
| 4 | wb-execute-discipline | Respond json 传对象防双重编码、responseCode 默认 200 含错误路径 worst-of-both、多 Respond 先触发者赢 | 工作流/工具 |
| 5 | wb-execute-discipline | File Stash stashId 三态/复用 24h/presigned 30min//tmp 总 2GB/file-ref/多动作同 stashId 跨隔离环境 | 工作流/工具 |
| 6 | mcp-builder 1.22.0 | OpenAI 原生 MCP responses.create type:mcp/v3 端点区别 v2/header 四维/require_approval never 须审批门 | 工具/工作流 |

## 套件核查

ponytail 1.100.0 / mts 1.149.0 / cc 3.962.0：本轮增量落领域技能，三核心无适用增量，不升版。

## 清理

C998-* 临时文件跑完即删；保留抓取工具与留痕/技能产物。
