# 学习轮 r1007B · 同步 webhook 响应码与 KV 存储机制 · 并发治理层级 · Required Actions 发布内容门 · pd 多账户静默选择 · embed 域名与来源白名单

日期：2026-11-21 ｜ 批次：r1007 第 2 轮（B）｜ 判重基准：r1007A + r1006 各尾节 + workbuddy 721 条（无新增）｜ 起始 HEAD=42ac768

## 十站实拉哈希（全量逐站重新实拉）

| # | 站点 | 结果 | 字节 | 哈希 | 备注 |
|---|---|---|---|---|---|
| 1 | dify | OK | 233247 | 0cc9f441c0db | 同 A |
| 2 | n8n | OK | 494314 | 89e10005e957 | 同 |
| 3 | langflow | OK | 34883 | 3c62b479245d | 同 |
| 4 | activepieces | OK | 235849 | f4300b388920 | 同 |
| 5 | pipedream | OK | 212337 | 64cac461dbe8 | 同 |
| 6 | agentskills | OK | 248388 | 3dc16db07e11 | **恢复 200**（A 轮 504），spec=sa r717C 已覆盖 |
| 7 | skills.sh | OK | 924657 | d3cd5595a1e5 | 同 A（榜单数字，无方法） |
| 8 | openclaw | OK | 305427 | d32cacacdfa6 | 同 |
| 9 | modelscope | OK | 4683 | c899363a8b03 | 恒空壳 |
| 10 | waytoagi | OK | 232680 | 0bcc0b881aa1 | 变（无收获） |

## 深挖实拉

| 文件 | 字节 | 哈希 | 判定 |
|---|---|---|---|
| ap install/reference/limits.md | 8337 | 931340ed6374 | Files 段=cc r1003C、Execution 保留期段=ei r1003C 已覆盖（同源同哈希）；**Webhooks 段（500/408/inline）+KV 段（jsonb 全量读写）0 命中→ei；Concurrent runs 段+worker 内存等价增量>40%→si** |
| ap admin-guide/guides/manage-pieces.md | 6712 | 7e7106067fa2 | Required Actions/检查面/五边界全库 0 命中；**发布内容门→rm**；piece set 可见性=si r1006A 同族引用不重复落 |
| pd connect/managed-auth/users.md | 3451 | 62ad1a7f6274 | most recently created/删用户级联 0 命中；**多账户静默选择+删除级联→mcp** |
| ap embedding/configure-embedding.md | 2894 | a1667052b015 | _acme-challenge/AP_ALLOWED_EMBED_ORIGINS 0 命中；**双 ACME TXT+白名单 merge→mcp** |
| ap connections.md | — | — | **404**（正确路径待 llms 索引确认，下批候选） |

## 判重表（双键）

| 候选点 | 既有锚点 | 判定 |
|---|---|---|
| sync webhook 500/408+inline | cc4791/5155（摘要超时 408/504 异域）、cc r1002A（Return Response 子流语境） | 新，落地 ei |
| KV jsonb 全量读写 | cc r1002A（512KB 小值纪律） | 机制层增量，并入 ei 节 |
| 并发 plan 天花板+排队+执法默认 | si r1004C（池 claim/null 语义）、cc1456（OOM 双保证）、cc r1002A（子流排队提及） | 增量>40% 合并，落地 si |
| Required Actions 内容门 | ed980（发布闸+审查门）、rm r1006C（失败语义） | 0 命中，落地 rm |
| pd 多账户选择+删除级联 | agent-guild Cap42（n8n 执行身份，异平台） | 新，落地 mcp |
| embed 双 ACME+白名单 merge | ed r1000A（pd token allowedOrigins 异域）、mcp r1004C（JWT） | 新，落地 mcp |
| limits Files/保留期段 | cc r1003C / ei r1003C 同哈希 | 纯重复，不落 |

## 落地点（5 点，4 文件）

| # | 文件 | 独有点 | 提升层 |
|---|---|---|---|
| 1 | ei-reliability 2.48.0 | 同步 webhook 响应码契约：失败→500 立即；408 仅超时窗内从未产出响应（还在跑/缺 Return Response，排障先查配置再查慢）；inline 阈值护 Redis 大载荷 offload；KV store jsonb 直存无 offload 每次全量读写 key128/value512KB | 工具/工作流 |
| 2 | si-safety-governance 3.48.0 | 并发治理层级：plan 天花板 5/10/20/30+超限排队非失败+项目只降不升；self-hosted 执法默认关（RATE_LIMITER false/单值 5）；worker 并发 1→1GB 容器帽=flow 预算扣 300MB warm 开销+OOM requeue | 治理/工作流 |
| 3 | wb-release-maintain 1.31.0 | Required Actions 发布内容门：At least one/All 两规则、只 action 非 trigger；API/MCP/releases/Git sync 全通道+审批前检查+换连接不查；skipped 不计/被删动作忽略/AI-only 忽略/新动作不自动 required/隐藏移除先确认；已发布继续跑下次发布生效 | 工作流/可复用 Skill |
| 4 | mcp-builder 1.39.0 | pd 多账户静默选择：同 app 多账户 workflow 用最新创建（新连账户静默切换执行身份）；删账户细粒度 vs 删用户永久级联全部账户+部署资源 | 工具/工作流 |
| 5 | mcp-builder 1.39.0 | embed 域名契约：双 _acme-challenge TXT 缺一不可、单记录 DNS 商顺序加（验证消失再加第二条）；AP_ALLOWED_EMBED_ORIGINS 与 UI merge 非替换；Cloud 四步 EE 两步 | 工具/工作流 |

## 套件核查

ponytail 1.101.0 / mts 1.149.0 / cc 3.965.0 本轮无适用增量，不动。

## 清理

B1007-* 临时文件跑完即删；保留抓取工具与留痕/技能产物。
