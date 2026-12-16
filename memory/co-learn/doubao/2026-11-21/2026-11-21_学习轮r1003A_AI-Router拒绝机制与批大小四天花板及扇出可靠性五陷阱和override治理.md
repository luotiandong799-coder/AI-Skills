# 学习轮 r1003A · AI Router 拒绝机制与逐路由提问 · 批大小四天花板与拐点 · 扇出批可靠性五陷阱 · App Override 治理四面

日期：2026-11-21 ｜ 批次：r1003 第 1 轮（A）｜ 判重基准：r1002 各 SKILL.md 尾节 + workbuddy 721 条（无新增，最新 r731）｜ 起始 HEAD=d5ebbff 领先 1025

## 十站实拉哈希（全量逐站重新实拉）

| # | 站点 | 结果 | 字节 | 哈希 | 备注 |
|---|---|---|---|---|---|
| 1 | dify | OK | 233194 | 1471f196c206 | 同 r1002 |
| 2 | n8n | OK | 494314 | 89e10005e957 | 同 |
| 3 | langflow | OK | 34883 | 3c62b479245d | 同 |
| 4 | activepieces | OK | 235663 | ce244404ae1b | 同 |
| 5 | pipedream | OK | 212288 | 05c9902f51fb | 同 |
| 6 | agentskills | OK | 248384 | 3ec2d05190c1 | 恢复 200（r1002C 504 后），哈希较 r1002A/B 变（页面层） |
| 7 | skills.sh | OK | 918088 | 5dc328b292b0 | 变（榜单计数层） |
| 8 | openclaw | OK | 305427 | d32cacacdfa6 | 同 |
| 9 | modelscope | OK | 4683 | 74fc7e65bac6 | 恒空壳 |
| 10 | waytoagi | OK | 232680 | befc34305338 | 变（无收获） |

## 深挖实拉

| 文件 | 字节 | 哈希 | 判定 |
|---|---|---|---|
| pd update-app-override.md | 13044 | b2b3ab45dc88 | cfmap 敏感字段 400/null 清绑定/owner 两级 0 命中→si；429 四头=agent-guild211 已覆盖不落；delete 不影响已连接账户（索引描述）→si 增量 |
| pd create-project.md（projects/子目录） | 404 | - | 路径错，正确=connect/api-reference/create-project.md（无 projects/子目录），llms.txt 证实 |
| pd get-project-environment-webhook.md（projects/子目录） | 404 | - | 同上路径错 |
| ap flows/ai-router.md | 8291 | a18a11c0cc49 | Otherwise 真选项/every-route 逐路由/失败不静默/分布可观测 0 命中→cc 增量（r612A 四路由+置信度分级重叠~50%） |
| ap flows/process-in-batches.md | 9504 | 323753136dde | 四天花板/knee 公式/10000 顶自动抬升/signals 全量→cc 增量（cc1147 batchSize 重叠~40%）；重试爆炸半径/不可停/幽灵写/告警去重/嵌套无界 0 命中→ei |
| pd llms.txt 索引 | 35687 | 3553a8aa1c45 | 定位 projects/app-override 正确路径 |

## 判重表（双键）

| 候选点 | 既有锚点 | 判定 |
|---|---|---|
| AI Router Otherwise 拒绝+every-route+失败语义+分布 | cc r612A 四路由+置信度分级+handoff（重叠~50%），Otherwise 机制/逐路由提问/失败不静默/分布可观测增量>40% | 增量合并，落地 cc |
| 批大小四天花板+knee+10000 顶+signals | cc1147 SplitInBatches batchSize（重叠~40%），四约束排序/拐点公式/自动抬升/全量信号增量>40% | 增量合并，落地 cc |
| 扇出重试爆炸半径/不可停/幽灵写/告警去重/嵌套无界 | 全库 0 命中（ei r1002B 管队列不管扇出批） | 新，落地 ei |
| override 敏感字段/null 清除/删不撤授权/owner 两级 | si r339A 吊销传播概念+r1002C 读侧 null≠absent（面不同），写侧机制增量>40% | 增量合并，落地 si |
| 429 限流四头 | agent-guild211 已覆盖 | 纯重复，不落 |
| AI Router 判断/事实分工本身 | ponytail 确定性条件优先+subagent-delegation r232 意图路由双轨 | 已覆盖，只落增量机制 |

## 落地点（4 点，3 文件）

| # | 文件 | 独有点 | 提升层 |
|---|---|---|---|
| 1 | wb-context-compressor 3.964.0 | AI Router Otherwise 真选项拒绝机制（hi→Sales vs Otherwise）+every-route 逐路由提问/Otherwise 本地判定+失败不静默兜底+全路由置信度分布可观测+20k 截断 | 工作流/可复用 Skill |
| 2 | wb-context-compressor 3.964.0 | 批大小四天花板（下游限流最先/大批减压）+knee=list÷并发（低于 knee wall-clock 持平）+单批容于 timeout+10000 顶自动抬升不丢项+signals 全量/signalsTruncated>100 | 工作流 |
| 3 | ei-reliability 2.41.0 | 扇出五陷阱：重试重跑已成功批（99 批副作用重演）+运行中批不可停（嵌套 approval 不可取消）+ContinueOnFailure 超时幽灵写（timedOut/stillRunning/barrierId）+告警去重批静默父 24h+嵌套 callable flow 扇出无界（per-step≠per-tree） | 工作流/工具 |
| 4 | si-safety-governance 3.40.0 | override 治理：cfmap 敏感 password 字段 400 不可预填+oauth_app_id null 写侧清除（vs 读侧 null≠absent）+删 override 不撤已连接账户授权（配置删除不传播）+owner workspace/project 两级继承 | 工具/工作流 |

## 套件核查

ponytail 1.100.0 / mts 1.149.0 / cc 3.964.0（本轮 AI Router+批大小增量升级）；ei/si 非三核心。

## 清理

A1003-* 临时文件跑完即删；保留抓取工具与留痕/技能产物。
