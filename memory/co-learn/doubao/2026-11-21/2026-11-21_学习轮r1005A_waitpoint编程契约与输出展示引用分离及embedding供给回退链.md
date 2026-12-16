# 学习轮 r1005A · waitpoint 编程契约 · 输出展示与引用分离 · embedding 供给三级回退链

日期：2026-11-21 ｜ 批次：r1005 第 1 轮（A）｜ 判重基准：r1004 各 SKILL.md 尾节 + workbuddy 721 条（无新增）｜ 起始 HEAD=a464d77

## 十站实拉哈希（全量逐站重新实拉）

| # | 站点 | 结果 | 字节 | 哈希 | 备注 |
|---|---|---|---|---|---|
| 1 | dify | OK | 233247 | 0cc9f441c0db | 同 r1004 三轮 |
| 2 | n8n | OK | 494314 | 89e10005e957 | 同 |
| 3 | langflow | OK | 34883 | 3c62b479245d | 同 |
| 4 | activepieces | OK | 235663 | ce244404ae1b | 同 |
| 5 | pipedream | OK | 212337 | 64cac461dbe8 | 同 |
| 6 | agentskills | OK 200 | 248384 | 3ec2d05190c1 | 连续第二轮可达（r1004C 恢复后保持） |
| 7 | skills.sh | OK | 917997 | 9bf4ecfca43b | 同 |
| 8 | openclaw | OK | 305427 | d32cacacdfa6 | 同 |
| 9 | modelscope | OK | 4683 | 90a8cfc48b2d | 恒空壳 |
| 10 | waytoagi | OK | 232680 | 5a08a971f8f5 | 变（无收获） |

## 深挖实拉

| 文件 | 字节 | 哈希 | 判定 |
|---|---|---|---|
| ap docs/llms.txt 索引 | 43481 | 0880ae8e54c9 | 导航用，定位未挖页 |
| pd docs/llms.txt 索引 | 35687 | 3553a8aa1c45 | 导航用 |
| ap agents/knowledge.md | 2913 | 78f4d9aeb94c | 主体=cc3182/3307/3308/3312+ed7018 覆盖；**embedding 供给三级回退链 0 命中→ei** |
| pd connect/api-reference/list-projects.md | 8954 | b667a74c7a0c | 发现面薄（after/before/q+429 四头=agent-guild211 覆盖） |
| pd connect/api-reference/list-app-overrides.md | 14781 | a554905dfd20 | override 列表面=r1003A/r1004 重复族，薄未单列 |
| pd ai-tooling.md | 4074 | 347af5e75924 | Docs MCP=cc r610B 同源覆盖；llms.txt 直拉=browser-automation233 覆盖；llms-full  flattened 仅作过源（r490C），方法增量薄未单列 |
| ap build-pieces/piece-reference/flow-control.md | 6215 | dd6b617800bb | 概念=ed r547A 覆盖；**API 编程契约（两钩子/两次调用/responseToSend/sync/DELAY 硬顶/V0 保在途）0 命中→ed** |
| ap build-pieces/piece-reference/persistent-storage.md | 1596 | 2eafd2dca784 | StoreScope 隔离薄，cc Store512 族部分覆盖，未单列 |
| ap admin-guide/guides/trigger-health.md | 894 | ed38a52f88c7 | 极薄（按 piece 分组+14 天窗口），未单列 |
| ap build-pieces/piece-reference/output-schema.md | 4639 | 56054c19e995 | **labelKey/dynamicKey/itemLabel/展示引用分离 0 命中→mcp（r1004A 输出侧延展）** |

## 判重表（双键）

| 候选点 | 既有锚点 | 判定 |
|---|---|---|
| waitpoint 编程契约 | ed r547A 只有 BEGIN/RESUME 概念；createWaitpoint/responseToSend/PausedFlowTimeoutError 全库 0 命中 | 增量>60%，落地 ed |
| 输出展示契约 | mcp r1004A 输入侧 label≠value；mcp106 泛化 outputSchema；r977A-2 错误通道；labelKey/itemLabel 0 命中 | 新，落地 mcp |
| embedding 供给回退链 | cc3312/ei r1004A 管 tool-search keyword 降级；chat key 复用+AI credits 链 0 命中 | 新，落地 ei |
| knowledge 页主体（instructions vs knowledge/何时查写指令/file vs table/pgvector 隐藏） | cc3182/3307/3308/3312、ed7018 | 纯重复，不落 |
| Docs MCP/llms.txt 直拉 | cc r610B（同源 AI Tooling 页）、browser-automation233 | 纯重复，不落 |
| pd list-projects/list-app-overrides | agent-guild211、r1003A 族 | 薄/重复，不落 |

## 落地点（3 点，3 文件）

| # | 文件 | 独有点 | 提升层 |
|---|---|---|---|
| 1 | wb-execute-discipline 3.963.0 | waitpoint 编程契约：createWaitpoint/waitForWaitpoint 两钩子、action 返回后才 PAUSED、同一 action 两次调用按 executionType 分支、resumePayload 三字段（DELAY 空）、buildResumeUrl queryParams 透传+sync:true 同步恢复响应、responseToSend 即时回执再暂停、DELAY resumeDateTime 超 AP_PAUSED_FLOW_TIMEOUT_DAYS 抛 PausedFlowTimeoutError 请求级拒绝、V0 pause 废弃为在途 paused runs 保留 | 工具/工作流/可复用 Skill |
| 2 | mcp-builder 1.33.0 | 输出展示契约：outputSchema 驱动双展示面但表达式路径零影响；labelKey 条目内属性做展示名（嵌套路径可用）、dynamicKey UUID 键展示改名不断链；顶层数组 fields 描述单 item+itemLabel {dotPath} 模板+空回退 Item N；format 枚举/value 路径覆写；引用稳定键展示人类标签两层永不互替 | 工具/可复用 Skill |
| 3 | ei-reliability 2.45.0 | embedding 供给三级回退链：显式配置→chat key 复用（OpenAI/Google/Azure/OpenRouter 支持嵌入）→AI credits 静默计费；未配置≠不可用≠免费；knowledge 与 tool-search 缺 embedding 行为不同（回退链 vs keyword 降级），验收每功能单独问 | 工具/工作流 |

## 套件核查

ponytail 1.101.0（"标识与文案分离"理念已有，输出侧机制落 mcp 不重复升级）/ mts 1.149.0 / cc 3.965.0 本轮无适用增量，不动。

## 清理

A1005-* 临时文件跑完即删；保留抓取工具与留痕/技能产物。
