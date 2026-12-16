# 学习轮 r1008C · 队列 Prometheus 端点 · canary 共享 DB 三约束 · 沙箱模式安全架构 · 网络 egress 双表面

日期：2026-11-21 ｜ 批次：r1008 第 3 轮（C）｜ 判重基准：r1008A/B 尾节 + r1007 各尾节 + workbuddy 721 条（无新增）｜ 起始 HEAD=e297d1d

## 十站实拉哈希（全量逐站重新实拉）

| # | 站点 | 结果 | 字节 | 哈希 | 备注 |
|---|---|---|---|---|---|
| 1 | dify | OK | 233247 | 0cc9f441c0db | 同 |
| 2 | n8n | OK | 494314 | 9f2b27eaf267 | 同 |
| 3 | langflow | OK | 34883 | 3c62b479245d | 同 |
| 4 | activepieces | OK | 235849 | b824bbd592a7 | 同 B |
| 5 | pipedream | OK | 212337 | 64cac461dbe8 | 同 |
| 6 | agentskills | FAIL 504 | — | — | raw .mdx 绕法 OK b9079c0c10b7（spec=sa r717C 纯重复） |
| 7 | skills.sh | OK | 927028 | e45d4c49a737 | 同 |
| 8 | openclaw | OK | 305427 | d32cacacdfa6 | 同 |
| 9 | modelscope | OK | 4683 | 1253663b4412 | 恒空壳 |
| 10 | waytoagi | OK | 232680 | 9209c1c4c5ae | 变（无收获） |

## 深挖实拉

| 文件 | 字节 | 哈希 | 判定 |
|---|---|---|---|
| ap handbook/engineering/playbooks/queue-metrics.md | 2297 | 027fa0dcb713 | 端点/六状态/KEDA 全库 0 命中（grep KEDA 命中为 checkedAt 假阳性，已排除）→**ei** |
| ap handbook/engineering/playbooks/canary-deployment.md | 6441 | f8ec0eae2c5d | canaryRouting/platform_plan/canaryWorkerJobs/promote-production 全 0 命中→**rm** |
| ap install/architecture/sandboxing.md | 3782 | 91d0f96850e1 | CAP_SYS_ADMIN 逃逸链/V8 保证边界/节点池 0 命中（ed988 仅模式名、av365 内存域、cc3401 自定义代码域）→**si** |
| ap install/architecture/network-security.md | 6373 | ecdc12a88a0d | AP_NETWORK_MODE/双表面/多记录 DNS/best-effort 声明 0 命中（ed6914 OpenClaw 异域）→**si** |
| ap install/architecture/workers.md | 2847 | 86bf2ea4c144 | **ponytail r349C 同页已覆盖**（默认 5 vs 推荐 1/transitional/one flow per worker）；stateless=cc557、crash replay=cc2128、1:10 sizing=cc1150；残余增量<40% 不落 |
| pd connect/api-reference/retrieve-account.md | 15842 | 48a3e542ff40 | **ed r1001B 同哈希已覆盖**（healthy/dead/error/next_refresh_at 全语义）；authorized_scopes/include_credentials 为小字段增量<40% 不落 |
| pd connect/api-reference/create-connect-token.md | 9816 | fc1bc1ef01dc | expires_in 1s–14400s=si551 已覆盖；webhook_uri/4h 单次=ed9390；allow_progressive_scopes=mcp469 已引；redirect_uri/429 头小增量<40% 不落 |

## 判重表（双键）

| 候选点 | 既有锚点 | 判定 |
|---|---|---|
| 队列 Prometheus 端点契约 | ei r1008B（监控盲区衔接）、ed r550B（退避异域） | 0 命中，落地 ei |
| canary 共享 DB 三约束 | rm r1008B（无 canary 教训衔接）、cc580（资产版本异域） | 0 命中，落地 rm |
| 沙箱四模式安全架构 | ed988（模式名）、av365（内存）、cc3401（自定义代码缺口） | 安全架构 0 命中，落地 si |
| egress 双表面+守卫强度声明 | ed6914（OpenClaw beforeRequest 异域）、cc1436（假开关同族引用） | 0 命中，落地 si |
| arch-workers 页 | ponytail r349C 同页 | 纯重复+薄增量，不落 |
| pd account/token API | ed r1001B 同哈希/si551/ed9390/mcp469 | 已覆盖，不落 |

## 落地点（4 点，3 文件）

| # | 文件 | 独有点 | 提升层 |
|---|---|---|---|
| 1 | ei-reliability 2.51.0 | 队列 Prometheus 端点：仅 self-hosted/组队列逐组抓/bullmq_job_count 六状态/404=未初始化非故障/per-instance 非全局/JSON 变体 waiting+active 供 KEDA | 工具/工作流 |
| 2 | wb-release-maintain 1.33.0 | canary 架构：DB 名单+Redis 缓存运行时切换免重启；执行队列组隔离+全局队列双消费靠 BullMQ 恰好一次；Socket.IO Redis adapter 免 WS 代理；共享 DB 三约束（启动即 migration→无每日构建/breaking 检查+promote-production 锁串行/无独立回滚 down 删数据）；canary 非晋升通道 | 工作流/可复用 Skill |
| 3 | si-safety-governance 3.50.0 | 沙箱安全架构：四模式两族（V8 isolate 128MB 禁 npm 保温 vs ioi/isolate 四 namespace 冷启动允 npm）；CAP_SYS_ADMIN≈privileged→内核逃逸→service-account token→横移全集群 vs 单 pod；CODE_ONLY 多租户唯一非特权；privileged 专用节点池；V8 不防宿主被陷（宿主完整性显式前提） | 工具/工作流 |
| 4 | si-safety-governance 3.50.0 | egress 双表面：用户代码默认 UNRESTRICTED/服务端恒过滤（OAuth 刷新 Vault Conjur pager MCP 校验）；STRICT=monkey-patch dns.lookup+Socket.connect、A/AAAA 全查封多记录绕过；best-effort 非硬边界（worker_threads/child_process/native addon 可绕）→基础设施层立真实边界；共享 allow-list 改后重启；元数据 IP 验证探针；放宽 TLS 不放宽 SSRF | 工具/工作流 |

## 套件核查

ponytail 1.101.0 / mts 1.149.0 / cc 3.965.0 本轮无适用增量，不动（ponytail r349C 作为判重锚点使用）。

## 清理

C1008-* 临时文件跑完即删；保留抓取工具与留痕/技能产物。
