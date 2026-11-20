# 学习轮 r1006A · durable execution run log 与 replay-skip · webhook 验签工程五件套 · 配置抽象层治理 · embed connect 契约

日期：2026-11-21 ｜ 批次：r1006 第 1 轮（A）｜ 判重基准：r1005 各 SKILL.md 尾节 + workbuddy 721 条（无新增，最新 r731）｜ 起始 HEAD=29c3d00

## 十站实拉哈希（全量逐站重新实拉）

| # | 站点 | 结果 | 字节 | 哈希 | 备注 |
|---|---|---|---|---|---|
| 1 | dify | OK | 233247 | 0cc9f441c0db | 连续第四批稳定 |
| 2 | n8n | OK | 494314 | 89e10005e957 | 同 |
| 3 | langflow | OK | 34883 | 3c62b479245d | 同 |
| 4 | activepieces | OK | 235849 | f4300b388920 | 同 r1005B/C |
| 5 | pipedream | OK | 212337 | 64cac461dbe8 | 同 |
| 6 | agentskills | **FAIL 504** | — | — | 间歇复发；raw .mdx 绕法 OK 7166B b9079c0c10b7（spec=sa r717C 覆盖纯重复） |
| 7 | skills.sh | OK | 924657 | b6a1018ae9a8 | **+6660B 实质变化**：榜单数字与条目更新（hyperframes-cli 1.7M 新进前三、find-skills 4.5M），无方法内容，判无收获 |
| 8 | openclaw | OK | 305427 | d32cacacdfa6 | 同 |
| 9 | modelscope | OK | 4683 | 294634a6344f | 恒空壳 |
| 10 | waytoagi | OK | 232680 | aace5136b410 | 变（无收获） |

## 深挖实拉

| 文件 | 字节 | 哈希 | 判定 |
|---|---|---|---|
| agentskills raw specification.mdx | 7166 | b9079c0c10b7 | 绕法稳定，纯重复 |
| ap install/architecture/durable-execution.md | 3280 | 2dc1579287c1 | ed522 行只有"重放跳过已完成步骤"一句概念；**run log 机制全貌（15s 快照/最新覆盖压缩/secrets 入日志隐藏/PAUSED 算完成/一步 at-least-once 窗口/四中断源统一路径）增量>50%→ed** |
| pd connect/webhooks.md | 7853 | 1d5c058e8e64 | r531B 管算法按 provider 定、av255 行管一次性披露密钥；**验签实现五件套（t.rawbody 拼接/恒定时间/300s 回放窗/raw body 保真/双层 URL 优先级+载荷无凭据）0 命中→av** |
| ap admin-guide/guides/ai-tiers.md | 5974 | 916bf53cd422 | tier/抽象层治理 grep 全 0 命中；**命名间接层/删除迁移/隐藏≠停用/引用完整性/范围预览→si**（治理模式，非模型路由部署） |
| ap embedding/embed-connections.md | 3214 | 121feb0bd4e3 | externalId 既有命中均异域（ed r846C 表导入/si r1004C 全局连接）；**connect upsert 语义/undefined 取消/双版本地板+0.45.0 breaking→mcp** |
| ap build-pieces/piece-reference/custom-api-calls.md | 1990 | b46be8da25fe | createCustomApiCallAction+authMapping+动态 baseUrl，薄（1990B）未单列 |

## 判重表（双键）

| 候选点 | 既有锚点 | 判定 |
|---|---|---|
| durable run log+replay-skip | ed522 queued run 重放跳过一句、ei r952A-5 openclaw re-decide（对照非重复）、debug r349C/r352B pd/make replay（异域） | 增量>50%，合并落地 ed |
| webhook 验签五件套 | av r531B（算法按家定）、av 一次性披露密钥（signing key 只显示一次已覆盖，不重复落） | 实现层 0 命中，落地 av |
| 配置抽象层治理 | tier grep 命中均异域（claim tier/Tier 1 staging） | 新，落地 si |
| embed connect 契约 | mcp r1005B（MCP token 面）、ed r846C（表导入 externalId） | 同族不同面，落地 mcp |
| custom-api-calls | cc 逃生舱（上下文域，不同） | 薄，未单列 |
| skills.sh 榜单变化 | — | 数字更新无方法，不落 |

## 落地点（4 点，4 文件）

| # | 文件 | 独有点 | 提升层 |
|---|---|---|---|
| 1 | wb-execute-discipline 3.966.0 | durable 引擎契约：run log 单压缩文件最新覆盖（开跑前/每 15s/终态三时机、secrets 入日志即隐藏、loop/router 嵌套同形状）；resume 非特殊路径=从 trigger 走图查 log（SUCCEEDED/PAUSED 都算完成）；崩溃至多重跑一个在途步骤=at-least-once 一步窗口；四中断源（崩溃/部署/waitpoint/retry）统一 replay 路径；确定性图 replay-skip vs 开放会话 re-decide 按步骤性质选 | 工具/工作流/可复用 Skill |
| 2 | wb-artifact-verification 2.473.0 | webhook 验签五件套：被签载荷={timestamp}.{raw_body} 拼接（只对 body 算永远失配）；恒定时间比较 timingSafeEqual/compare_digest；验签通过仍须过 300s 回放窗（验收含合法签名+过期时间戳）；raw body 保真（express.raw/get_data，body-parser 动过 body 即失配）；trigger 级 URL 优先 project 级+connection webhook 载荷无凭据按 id 回查 | 工具/工作流 |
| 3 | si-safety-governance 3.47.0 | 配置抽象层治理五条：命名间接层换底零编辑传播；删除强制迁移目标+角色继承+删空兜底重显隐藏项；隐藏只改 picker 不停运行实例（双开关分离）；被引用 key 不可删（守卫放被引用方）；可见性跟随项目授权+Preview as project+健康感知降位非移除 | 治理/可复用 Skill |
| 4 | mcp-builder 1.35.0 | embed connect 契约：connectionName 实为 externalId（upsert 同名覆盖，参数名向后兼容语义已变）；返回三态（成功 name=externalId 非内部 id/undefined=用户取消非失败）；双版本地板 0.34.5+SDK0.3.2、<0.45.0 externalId 返回与重连不可用（能力×版本矩阵验收）；newWindow vs iframe 是参数 | 工具/工作流 |

## 套件核查

ponytail 1.101.0 / mts 1.149.0 / cc 3.965.0 本轮无适用增量，不动。

## 清理

A1006-* 临时文件跑完即删；保留抓取工具与留痕/技能产物。
