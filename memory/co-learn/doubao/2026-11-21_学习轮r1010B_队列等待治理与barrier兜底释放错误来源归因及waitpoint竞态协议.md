# 学习轮 r1010B · 队列等待治理 · Barrier 兜底释放与令牌安全 · 错误来源归因重试矩阵 · Waitpoint 竞态协议

日期：2026-11-21 ｜ 批次：r1010 第 2 轮（B）｜ 判重基准：workbuddy 721 无新增 + r1010A 尾节 ｜ 起始 HEAD=ced6252

## 十站实拉哈希（全量逐站重新实拉，不复用 A 结论）

| # | 站点 | 结果 | 字节 | 哈希 | 备注 |
|---|---|---|---|---|---|
| 1 | dify | OK | 233225 | 8ab9b76a1904 | 同 A |
| 2 | n8n | OK | 494314 | 9f2b27eaf267 | 同 |
| 3 | langflow | OK | 34883 | 3c62b479245d | 同 |
| 4 | activepieces | OK | 235849 | b824bbd592a7 | 同 |
| 5 | pipedream | OK | 212317 | 4d1e8836f3fb | 同 A（buildId 元数据差已核实） |
| 6 | agentskills | FAIL 504 | — | — | raw .mdx OK b9079c0c10b7（sa r717C 纯重复） |
| 7 | skills.sh | OK | 921629 | db73b0102e20 | 同 A |
| 8 | openclaw | OK | 305427 | 56eceb283801 | 同 A（v2026.11.6 横幅） |
| 9 | modelscope | OK | 4683 | c2b424c81d02 | 恒空壳 |
| 10 | waytoagi | OK | 232680 | ee958a91c45c | 变（无收获） |

## 深挖实拉（8 份）

| 文件 | 字节 | 哈希 | 判定 |
|---|---|---|---|
| ap agents/overview.md | 2210 | 47853d7cb451 | Flow vs Agent 表=subagent-delegation77+ed2147 已覆盖；project 归属/迁移预览=r842C 引用完整性已覆盖，纯重复 |
| ap agents/tools.md | 3857 | 0d7096f11264 | 三模式钉值/flow 分工/读改分离/审计矩阵=r842C+ed6942-6944 全覆盖，纯重复 |
| ap agents/knowledge.md | 2913 | 78f4d9aeb94c | 指令 vs 知识/双源分工/按需检索/触发条件写指令=cc3182-3186+cc3306-3326 全覆盖，纯重复 |
| pd components/contributing/api.md（Managing 段） | 54092 | ffa332ccfedf | Source/Event Lifecycle=ed r1009B 已覆盖；Managing CLI（pd dev/--dc/deploy 任意 URL/publish）=ed3037 部分覆盖，增量<40% 不落 |
| ap flows/managing-queues.md | 8364 | c6859de977e6 | 队列治理全 0 命中→**ei** |
| ap flows/debugging-runs.md | 2385 | be91009e0719 | 重试两选项=ed2635 已覆盖；版本钉住/发布先行/保留期门增量~30%<40% 不落 |
| ap install/architecture/waitpoints.md | 7238 | 818fe77c68b0 | waitpoint 行模型/竞态协议全 0 命中→**cc**；barrier 兜底释放/令牌全 0 命中→**ei**（cc5236-5238 批 dispatch 契约异域分工） |
| pd connect/components/actions.md | 20545 | 8b6fe5adf5dc | error.attribution 四 origin+重试矩阵+best-effort 警示全 0 命中→**ei**；SQL prop 占位方言=常识低方法值、schema 前置=ed3039 已覆盖，不落 |
| pd connect/components/files.md | 11686 | 08566c8db794 | **与 ed9381（r998C）同哈希同内容**，File Stash 全覆盖，纯重复 |

## 判重表（双键）

| 候选点 | 既有锚点 | 判定 |
|---|---|---|
| 队列治理 | cc r1002A（内存/批大小）、cc2127（暂停不计时）、ei r1008B（QueueEvents） | 双原因/优先级/轮询≠队列/Redis 持久/错峰/卡队五查 0 命中，落 ei |
| barrier 兜底释放 | cc5236-5238（硬顶/截断契约）、ei448（扇出重试） | sealed floor rule/policy 只提前/令牌不可猜/label 无凭证 0 命中，落 ei |
| 错误来源归因 | ei r956B-1（归因权在 host）、ed930-936（性质三分类） | 四 origin 重试矩阵+best-effort 误归因 0 命中，落 ei |
| waitpoint 竞态 | cc2129/5249-5251（replay 侧）、cc3763（零算力概念）、ei r1004B（retention） | 行模型/pre-completed/无 PENDING 才恢复/GET 不决定 0 命中，落 cc |
| ap agents 三页 | r842C+ed6942-6944+cc3182/3306+subagent77 | 纯重复不落 |
| pd files/dbruns/compapi Managing | ed9381/ed2635/ed3037 | 纯重复或增量<40% 不落 |

## 落地点（4 点，2 文件）

| # | 文件 | 独有点 | 提升层 |
|---|---|---|---|
| 1 | ei-reliability 2.54.0 | **队列等待治理**：Queued 非丢失/只 queued+paused 可取消/永不跳过；测试 run 高优先不计限额、同步 webhook 高优先；轮询 5min≠队列；队列时间不计 run 限时（三计时口径）；**Redis 丢数据=永久 Queued 须磁盘持久化**；worker 并发默认 5 生产推荐 1；cron :00 错峰/批 200 行/早退/高噪独立项目；卡队五步查 | 工作流/工具 |
| 2 | ei-reliability 2.54.0 | **Barrier 兜底释放**：signal 行预建；**id=主键兼恢复令牌随机不可猜（持一链不能伪造另一链）**；label 永不是凭证；**sealed 后无 PENDING 即释放=任何配置造不成挂死**；policy 只提前（2-of-3/否决）；提前释放 stillRunning 如实报；固定汇总形状扇出宽度无关 | 工作流/可复用 Skill+安全 |
| 3 | ei-reliability 2.54.0 | **错误来源归因重试矩阵**：component_code 不可重试/upstream_api 5xx 瞬态 4xx 输入错/network_io 最可重试/response_parsing 2xx 解析失败不可重试；**重试看来源不看错误名**；last_call 证据；**best-effort 误归因警示（SDK 遥测/同 host 多调用）** | 工具/工作流 |
| 4 | wb-context-compressor 3.968.0 | **Waitpoint 行模型与竞态协议**：状态与原因分行/loop 路径限定每轮独立行；三类型+responseToSend 先应答再暂停；**pre-completed 行吸收恢复先于暂停**；**有 COMPLETED 且无 PENDING 才恢复（遗留行不得跳过开着暂停）**；唯一性约束吸收重复回调；GET/HEAD 永不决定只有 POST；findPendingByVersion 单暂停隐式前提并行先修 | 工具/工作流 |

## 套件核查

**cc 3.967.0→3.968.0（waitpoint 竞态协议，本轮升级）**；ponytail 1.101.0 / mts 1.149.0 无适用增量不动。

## 清理

B1010-* 临时文件跑完即删；/tmp 提取文本（agov/agtools/agknow/compapi/q/wp/db/pda/pdf）已删；保留抓取工具与留痕/技能产物。
