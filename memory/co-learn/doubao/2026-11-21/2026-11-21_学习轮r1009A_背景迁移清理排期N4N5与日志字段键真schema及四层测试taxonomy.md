# 学习轮 r1009A · 背景迁移清理排期纪律 · 结构化日志字段契约 · 四层测试 taxonomy

日期：2026-11-21 ｜ 批次：r1009 第 1 轮（A）｜ 判重基准：workbuddy 721 条无新增（最新 r731）+ r1008 各尾节 ｜ 起始 HEAD=258321e（ahead 1043，树干净）

## 十站实拉哈希（全量逐站重新实拉）

| # | 站点 | 结果 | 字节 | 哈希 | 备注 |
|---|---|---|---|---|---|
| 1 | dify | OK | 233225 | 8ab9b76a1904 | **变**（r1008=0cc9f441c0db/233247B）；txt 核实正文仍标准 LLM node 内容（Structured 标签警告等 ed2177/cc1883 已覆盖），22B 差=构建元数据，无方法增量 |
| 2 | n8n | OK | 494314 | 9f2b27eaf267 | 同 |
| 3 | langflow | OK | 34883 | 3c62b479245d | 同 |
| 4 | activepieces | OK | 235849 | b824bbd592a7 | 同 r1008B/C |
| 5 | pipedream | OK | 212317 | 8f58208fa4c4 | **变**（r1008=64cac461dbe8/212337B）；lastModified 2026-11-11 正文无方法增量；**导航重要事实：Workflows and String Are Shutting Down on March 31, 2027**（pd Workflows 产品 2027-03-31 停服，Connect 存续）；Component API 正确路径=/components/contributing/api（components/api-reference.md 404 已证） |
| 6 | agentskills | FAIL 504 | — | — | raw .mdx 绕法 OK b9079c0c10b7（spec=sa r717C 纯重复） |
| 7 | skills.sh | OK | 927028 | ff7f19313ba7 | 变（字节同，榜单数字） |
| 8 | openclaw | OK | 305427 | d32cacacdfa6 | 同 |
| 9 | modelscope | OK | 4683 | 7cf89f7fa6cf | 恒空壳 |
| 10 | waytoagi | OK | 232680 | 9b7594446606 | 变（无收获） |

## 深挖实拉

| 文件 | 字节 | 哈希 | 判定 |
|---|---|---|---|
| ap handbook/engineering/playbooks/database-migration.md | 7088 | e62c4c37693d | N+4/N+5/清理工单/永不同release/CI三字段/PGlite 全 0 命中→**rm**（r533A=执行侧机制，本点=清理侧排期，概念不同） |
| ap handbook/engineering/playbooks/structured-logging.md | 3994 | a82ebadce2fd | evlog/wide event/一个概念一个字段/实体分组 全 0 命中→**ei**（cc1308=LLM调用日志字段集异域、r967B-3=hook分级异域） |
| ap handbook/engineering/playbooks/testing-strategy.md | 5616 | 838b271b2db2 | 四层taxonomy/mock上移/分类债/纵深非重复 全 0 命中→**av**（ei r946A-5=验收三问异域、av355=flaky修复异域） |
| pd components/api-reference.md | FAIL 404 | — | 正确路径=/components/contributing/api（下轮挖） |

## 判重表（双键）

| 候选点 | 既有锚点 | 判定 |
|---|---|---|
| 背景迁移清理排期 | rm r533A（双轨/catchup/assertBackgroundMigrationComplete 执行侧）、rm r1008C（canary 无独立回滚） | 守卫函数名共享但概念=清理排期非执行机制；N+4/N+5/工单/CI三字段 grep 0 命中，真独点落 rm |
| 日志字段键契约 | cc1308（LLM调用8字段）、ei r967B-3（hook分级脱敏）、guild199（审计join键） | 全异域，0 命中，落 ei |
| 四层测试 taxonomy | ei r946A-5（边界/红/成本三问）、ed8752（四层纵深校验=修复形态）、ed466（snapshot+flag） | 层选择 taxonomy 0 命中，落 av |
| dify Structured 标签 | ed2177（Dify LLM Node 节）、cc1883（constrained decoding） | 已覆盖+构建元数据变化，不落 |

## 落地点（3 点，3 文件）

| # | 文件 | 独有点 | 提升层 |
|---|---|---|---|
| 1 | wb-release-maintain 1.34.0 | 背景迁移清理排期：merge 即开清理工单（列符号+文件+双目标版本）；删代码 N+4（五 release 支持窗口推导，N+3 太早因 N-1 仍支持）+阻塞迁移 assertBackgroundMigrationComplete 清理门；删 schema N+5 且晚于删代码≥1 release+breaking 标签；**永不同 release 删代码删 schema**（Cloud 回滚=旧镜像×新 schema 不跑 down）；CI 强制 breaking/release/down 三字段；PGlite CONCURRENTLY 条件分支+transaction=false | 工作流/可复用 Skill |
| 2 | ei-reliability 2.52.0 | 结构化日志字段契约：字段键（非 message）是真 schema；一个概念=一个字段（别名→关联静默断裂）；实体分组 entity:{id,attrs} 禁顶层裸 id/name/status；单位后缀 Ms/Bytes/Count；两层封顶；保留字段自动注入禁手动；**约定只管日志键不管 DTO**（出口映射） | 工具/工作流 |
| 3 | wb-artifact-verification 2.474.0 | 四层测试 taxonomy：Unit/Integration/E2E/Smoke 各拥一种失败模式；选错层=慢/冗余/静默无效；**mock 近乎重实现真物→上移一层**；纵深防御非重复（判重看失败模式非对象名）；分类债 backlog 顺手修；进程内守卫 unit 可测、特权测试层随实现简化移除 | 工作流/可复用 Skill |

## 套件核查

ponytail 1.101.0 / mts 1.149.0 / cc 3.965.0 本轮无适用增量，不动。

## 清理

A1009-* 临时文件跑完即删；保留抓取工具与留痕/技能产物。
