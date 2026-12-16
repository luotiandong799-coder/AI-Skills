# 学习轮 r1009C · 告警→agent 派单闭环 · 夜间基准回归基线纪律 · 漏洞响应全生命周期 · durable checkpoint 参数

日期：2026-11-21 ｜ 批次：r1009 第 3 轮（C）｜ 判重基准：workbuddy 721 无新增 + r1009A/B 尾节 ｜ 起始 HEAD=ee2200e

## 十站实拉哈希（全量逐站重新实拉）

| # | 站点 | 结果 | 字节 | 哈希 | 备注 |
|---|---|---|---|---|---|
| 1 | dify | OK | 233225 | 8ab9b76a1904 | 同 A/B |
| 2 | n8n | OK | 494314 | 9f2b27eaf267 | 同 |
| 3 | langflow | OK | 34883 | 3c62b479245d | 同 |
| 4 | activepieces | OK | 235849 | b824bbd592a7 | 同 |
| 5 | pipedream | OK | 212317 | 8f58208fa4c4 | 同 |
| 6 | agentskills | FAIL 504 | — | — | B 轮恢复后本轮又 504（间歇性证实）；raw .mdx OK b9079c0c10b7（sa r717C 纯重复） |
| 7 | skills.sh | OK | 927028 | ff7f19313ba7 | 同 |
| 8 | openclaw | OK | 305427 | d32cacacdfa6 | 同 |
| 9 | modelscope | OK | 4683 | 27c28a432454 | 恒空壳 |
| 10 | waytoagi | OK | 232680 | 552f9632b6fb | 变（无收获） |

## 深挖实拉

| 文件 | 字节 | 哈希 | 判定 |
|---|---|---|---|
| ap handbook/engineering/playbooks/alerts.md | 5766 | 50be3f9630fe | fingerprint/ignore 永久静默/空 prompt/中位数 14/5%×2/基线吸收/manual 不证明/MEMORY_LIMIT_EXCEEDED 全 0 命中→**ei 两点**（r566C③关闭时机已覆盖仅引用；av443 心跳判生死异域） |
| ap handbook/engineering/playbooks/security-advisory-response.md | 6773 | e153d753738c | embargo/private fork/CVSS/披露 lead time 全 0 命中→**si**（cc3887 ClawBleed=传输侧风险事实非响应流程） |
| ap install/architecture/durable-execution.md | 3280 | 2dc1579287c1 | cc2128 已覆盖 replay-skip 概念；15s 三写点/单文件覆盖/PAUSED 跳过/四触发枚举/最多丢单步为增量≥40%→**cc 合并保留增量**（套件升级） |
| pd connect/managed-auth/tokens.md | 2142 | 4ba43336f262 | 4h 单次=ed9390/si551、webhook_uri=ed9390、external_user_id+environment scope=si476 全覆盖，纯重复不落 |

## 判重表（双键）

| 候选点 | 既有锚点 | 判定 |
|---|---|---|
| 告警聚合派单治理 | r566C③（修复上线才关闭）、av443（心跳活性）、ei r1008B（消费 lag 告警） | fingerprint/ignore/prompt 即能力面/数据边界/job 自监控/OOM 盲区 0 命中，落 ei |
| 基准回归基线纪律 | av r724C（分段可重跑）、cc r1003C（日志预算） | 中位数基线/连续 2 次/基线吸收/manual 绿≠定时绿 0 命中，落 ei |
| 漏洞响应生命周期 | cc3887（ClawBleed 事实）、si r1008C（沙箱/egress 架构） | 响应流程全 0 命中，落 si |
| durable checkpoint 参数 | cc2128（replay-skip 单一机制） | 概念重叠~60%，写时机/存储形态/PAUSED/保证边界增量≥40%，合并落 cc |
| pd tokens | ed9390/si551/si476 | 纯重复，不落 |

## 落地点（4 点，3 文件）

| # | 文件 | 独有点 | 提升层 |
|---|---|---|---|
| 1 | ei-reliability 2.53.0 | 告警→agent 派单闭环：fingerprint 聚合只对新 issue/复发派单；**ignore=永久静默**（共享 issue 一次 ignore 整面哑）；每源自有 prompt 空=零知识（prompt 即能力面）；客户名字只进 private artifact 外发 id+链接；heartbeat 监控告警 job 自身；**MEMORY_LIMIT_EXCEEDED 非 failed queue job=队列告警结构性盲区**须独立日报 | 工作流/可复用 Skill |
| 2 | ei-reliability 2.53.0 | 基准回归基线纪律：14 次中位数×>5%×连续 2 次；<3 次历史沉默；信号自带 investigation prompt+SHA；**接受的回归等基线吸收（~7 夜）才 resolve**（提前 resolve=重开+重复派单）；**手动 run 跳过写入与信号步骤→绿不证明定时路径**；阈值贴 kill 线留余量（950MB vs 1GB）按负载分档（event-loop worker 90s vs app 5s） | 工作流/工具 |
| 3 | si-safety-governance 3.51.0 | 漏洞响应生命周期：ack 先于复现评分；7 工作日时钟从报告 timestamp 起；CVSS 4.0 四档；temporary private fork+security/ 分支；**embargo 毁于一次公开 push（remote URL double-check）**；永远 patch bump 不捆绑 feature；staging 实证后才批 Cloud；**披露 7 天 lead+补丁必须已在产线+与报告者复确认日期**；feed 缓存 15 分钟先等再排障；postmortem 按严重度分级 | 工作流/可复用 Skill |
| 4 | wb-context-compressor 3.966.0 | durable checkpoint 参数（cc2128 增量合并）：开始/每 15s 后台 loop/终态三写点；单压缩文件覆盖只留最新；input secrets hidden；loop/router 嵌套同形状；**SUCCEEDED 或 PAUSED 都跳过**；replay 是每次启动常规路径非特殊分支；**崩溃最多丢正在跑的单步**；四触发（crash 改派/waitpoint fires/retry 复用 log/正常推进）同一路径 | 工具/工作流 |

## 套件核查

ponytail 1.101.0 / mts 1.149.0 本轮无适用增量不动；**cc 3.965.0→3.966.0（durable 参数增量合并，本轮升级）**。

## 清理

C1009-* 临时文件跑完即删；保留抓取工具与留痕/技能产物。
