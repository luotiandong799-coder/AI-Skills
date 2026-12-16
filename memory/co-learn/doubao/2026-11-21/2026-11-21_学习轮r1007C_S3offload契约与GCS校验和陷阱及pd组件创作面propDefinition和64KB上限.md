# 学习轮 r1007C · S3 offload 契约 · GCS 互操作校验和陷阱 · pd 组件创作面 propDefinition/additionalProps · pd prop 64KB 帽与表单元素

日期：2026-11-21 ｜ 批次：r1007 第 3 轮（C）｜ 判重基准：r1007A/B + r1006 各尾节 + workbuddy 721 条（无新增）｜ 起始 HEAD=c9307c3

## 十站实拉哈希（全量逐站重新实拉）

| # | 站点 | 结果 | 字节 | 哈希 | 备注 |
|---|---|---|---|---|---|
| 1 | dify | OK | 233247 | 0cc9f441c0db | 三轮同 |
| 2 | n8n | OK | 494314 | 89e10005e957 | 同 |
| 3 | langflow | OK | 34883 | 3c62b479245d | 同 |
| 4 | activepieces | OK | 235849 | f4300b388920 | 同 |
| 5 | pipedream | OK | 212337 | 64cac461dbe8 | 同 |
| 6 | agentskills | FAIL 504 | — | — | 间歇（B 200/C 504）；raw .mdx 绕法 OK b9079c0c10b7（spec=sa r717C 纯重复） |
| 7 | skills.sh | OK | 924657 | d3cd5595a1e5 | 三轮同（榜单数字无方法） |
| 8 | openclaw | OK | 305427 | d32cacacdfa6 | 同 |
| 9 | modelscope | OK | 4683 | ffeda60e0bb1 | 恒空壳 |
| 10 | waytoagi | OK | 232680 | 15edaf5db2b8 | 变（无收获） |

## 深挖实拉

| 文件 | 字节 | 哈希 | 判定 |
|---|---|---|---|
| ap install/configure-operate/setup-s3.md | 3962 | 04e71681dda2 | AP_S3_USE_SIGNED_URLS/IRSA/pre-signed/永久文件全库 0 命中；**S3 offload 契约→ei、GCS 校验和陷阱→debug** |
| pd components/contributing/api.md | 54092 | ffa332ccfedf | propDefinition/additionalProps/ConfigurationError/64KB/http_request/alertType 全库 0 命中；**创作面契约+prop 硬上限两节→mcp**（消费侧 configure=mcp374 已覆盖不重复） |
| ap build-pieces/piece-reference/triggers/webhook-trigger.md | 4544 | 19530c857e6f | **与 ed r1005C 同源同哈希，握手矩阵/Test Flow 边界/store-id 注销全部已覆盖，纯重复不落** |
| ap admin-guide/guides/connections.md | 2242 | d8f87c3b7b5f | B 轮 404 的正确路径（llms 索引确认）；内容为管理台概览（连接=个体账户/owner 过滤离职盘点），与 si r1004C/agent-guild Cap42 重叠>60% 增量<40%，薄未单列 |
| ap llms.txt 索引 | 43481 | 0880ae8e54c9 | 同前批，用于定位 connections 正确路径 |

## 判重表（双键）

| 候选点 | 既有锚点 | 判定 |
|---|---|---|
| S3 offload 契约 | ei r1006B（流式/S3 概念）、av320（重定向丢头对照） | 0 命中，落地 ei |
| GCS SignatureDoesNotMatch | debug r349C/r352B（重放语义异域） | 0 命中，落地 debug |
| pd 创作面 propDefinition/additionalProps | mcp374 r994A（消费侧 configure）、ed r1001A（类型扁平化） | 创作侧 0 命中，落地 mcp |
| pd 64KB/http_request/alert | ed r1000A（嵌入形态）、wb-doc-file-intel 64KB（缓存分块异域） | 0 命中，落地 mcp |
| webhook-trigger 全部 | ed r1005C 同哈希 | 纯重复，不落 |
| connections 概览 | si r1004C/Cap42 | 薄，未单列 |

## 落地点（4 点，3 文件）

| # | 文件 | 独有点 | 提升层 |
|---|---|---|---|
| 1 | ei-reliability 2.49.0 | S3 offload 契约：DB→S3 免迁移+过期清理；执行数据 vs 永久文件两组分流（永久文件恒 Postgres，切 S3 不搬）；签名 URL 307 直传 app 不代理字节+bucket 私有+query 签名不怕重定向（对照 av320 header 认证）；IRSA 免静态密钥 | 工具/工作流 |
| 2 | wb-debug-loop 1.385.0 | 错误签名反查：GCS 互操作 SignatureDoesNotMatch=AWS SDK≥3.729 CRC32+aws-chunked 默认变更非密钥错；WHEN_REQUIRED 两变量 app+worker 都要设；签名类报错先查 SDK 版本与请求形状 | 工具/工作流 |
| 3 | mcp-builder 1.40.0 | pd 创作面契约：propDefinition 三元组+显式上下文映射（漏映射静默空下拉）；reloadProps→additionalProps 动态生成+双形状 value 兼容；ConfigurationError 可行动指引（配置错误非运行崩溃）；name slug 自动递增/key registry 唯一/semver 强制 | 工具/可复用 Skill |
| 4 | mcp-builder 1.40.0 | pd prop 硬上限与表单元素：静态 raw text 值 64KB 帽（base64 撞限，大载荷走引用）；http_request 可执行 prop（结构化请求非裸代码）；alert prop 表单级前置告知（alertType 四值+markdown） | 工具/可复用 Skill |

## 套件核查

ponytail 1.101.0 / mts 1.149.0 / cc 3.965.0 本轮无适用增量，不动。

## 清理

C1007-* 临时文件跑完即删；保留抓取工具与留痕/技能产物。
