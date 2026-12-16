# 学习轮 r1008B · Delay 环 postmortem 增量 · QueueEvents 广播风暴 · pd Run 面契约 · K8s 迁移回滚纪律

日期：2026-11-21 ｜ 批次：r1008 第 2 轮（B）｜ 判重基准：r1008A 尾节 + r1007 各尾节 + workbuddy 721 条（无新增）｜ 起始 HEAD=aa75490

## 十站实拉哈希（全量逐站重新实拉）

| # | 站点 | 结果 | 字节 | 哈希 | 备注 |
|---|---|---|---|---|---|
| 1 | dify | OK | 233247 | 0cc9f441c0db | 同 |
| 2 | n8n | OK | 494314 | 9f2b27eaf267 | 同 A |
| 3 | langflow | OK | 34883 | 3c62b479245d | 同 |
| 4 | activepieces | OK | 235849 | b824bbd592a7 | **变**（字节同 A，Mintlify 构建元数据/toggles 变化，welcome 正文 lastModified 2026-11-08 无方法增量；导航暴露未挖 postmortems/playbooks） |
| 5 | pipedream | OK | 212337 | 64cac461dbe8 | 同 |
| 6 | agentskills | FAIL 504 | — | — | raw .mdx 绕法 OK b9079c0c10b7（spec=sa r717C 纯重复） |
| 7 | skills.sh | OK | 927028 | e45d4c49a737 | 同 A |
| 8 | openclaw | OK | 305427 | d32cacacdfa6 | 同 |
| 9 | modelscope | OK | 4683 | 420375380c67 | 恒空壳 |
| 10 | waytoagi | OK | 232680 | fa34c9b67f77 | 变（无收获） |

## 深挖实拉

| 文件 | 字节 | 哈希 | 判定 |
|---|---|---|---|
| ap postmortems/2026-03-19-redis-and-delay-overload.md | 3797 | adb9106a316e | ed r547A 同源（BEGIN/RESUME 标记已覆盖）；**超时粒度 bypass+双不变量守卫+监控盲区增量>40%→ed 合并保留增量** |
| ap postmortems/2026-03-redis-queue-events-overload.md | 3495 | be0032d038fd | QueueEvents/输出缓冲全库 0 命中→**ei** |
| ap postmortems/2026-03-16-infrastructure-upgrade.md | 7770 | a53c2ad498a6 | trustedEnvironment/PVC/Kamal/短暂恢复启发全 0 命中（回滚计划既有命中均技能/prompt 域）→**rm** |
| pd components/contributing/api.md（剩余段重拉） | 54092 | ffa332ccfedf | dedupe 缓存语义/$emit 元数据/$ 函数族/$.context/npm bundle 全 0 命中→**mcp**（env vars/secret props=cc r608B 已覆盖不重复） |
| ap admin-guide/guides/workers.md | 1468 | d5a0e8fec70d | 薄监控页（status/CPU/RAM/disk/last seen）；指向 install/architecture/workers.md（sizing/scaling/sandboxing 未挖，C 候选） |
| ap audit-logs/connection-upserted.md / connection-deleted.md | 324/323 | c8d427ef1a9c/f54923993b00 | 空壳（仅 Mintlify 模板） |

## 判重表（双键）

| 候选点 | 既有锚点 | 判定 |
|---|---|---|
| Delay 环超时 bypass+双不变量+监控盲区 | ed r547A（同源边界标记） | 增量>40%，合并落地 ed |
| QueueEvents N×N 广播+输出缓冲 | ei r1007B（inline 阈值异域）、cc1456（重放衔接） | 0 命中，落地 ei |
| pd dedupe 缓存语义+Run 面 | ed273/ed r1008A（优先级纪律）、mcp r1007C（创作机制） | 语义/机制 0 命中，落地 mcp |
| K8s 迁移回滚+配置测试+诊断启发 | cc580/prompt registry（资产版本异域）、rm r1006C（衔接） | 0 命中，落地 rm |
| ap workers 监控页 | si r1007B（worker 并发已覆盖） | 薄，未单列 |
| audit-logs 两页 | — | 空壳 |

## 落地点（4 点，4 文件）

| # | 文件 | 独有点 | 提升层 |
|---|---|---|---|
| 1 | wb-execute-discipline 3.970.0 | Delay 环增量：per-execution 超时拦不住"每轮都短"的环（守卫粒度错位）；RESUME⇔非空态/BEGIN⇔空态双不变量把 bug 签名做成非法输入；队列告警要含增速不只水位 | 工具/工作流 |
| 2 | ei-reliability 2.50.0 | QueueEvents 广播风暴：N×N 扇出观测反杀执行；per-client 输出缓冲隐性增长（Redis 满三分法：本体/payload/缓冲）；消费 lag 先于水位告警；积压可重放=可用性事故非数据事故 | 工具/工作流 |
| 3 | mcp-builder 1.42.0 | pd Run 面：unique=100 id FIFO/greatest 数值/last 失配全发+必须 emit id；$emit name 频道+ts 毫秒排序；return/$.export/$.respond/$.flow.exit/$.send 异步 destination；$.context deadline/JIT/run；npm 免 install bundle latest 版本浮动 | 工具/可复用 Skill |
| 4 | wb-release-maintain 1.32.0 | K8s 迁移回滚纪律：回滚计划先于迁移演练（架构 revert 需代码再适配）；PVC 生产压测+无 shell 死角；短暂恢复复发=资源签名+果断 revert；trustedEnvironment 配置路径测试；次生故障被主因掩盖须重扫；高价值租户先隔离+canary 标配 | 工作流/可复用 Skill |

## 套件核查

ponytail 1.101.0 / mts 1.149.0 / cc 3.965.0 本轮无适用增量，不动。

## 清理

B1008-* 临时文件跑完即删；保留抓取工具与留痕/技能产物。
