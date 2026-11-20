# 学习轮 r1001A · OAuth client private_key_jwt 私钥认证 · Connect 双 token 权限差集与 TTL · SDK type-only release 迁移判定

日期：2026-11-21 ｜ 批次：r1001 第 1 轮（A）｜ 判重基准：r1000 各 SKILL.md 尾节 + workbuddy 721 条（无新增，最新 r731）｜ 起始 HEAD=05fa461（ahead 1019）

## 十站实拉哈希（全量逐站）

| # | 站点 | 结果 | 字节 | 哈希 | 备注 |
|---|---|---|---|---|---|
| 1 | dify | OK | 233194 | 1471f196c206 | 同 r1000 |
| 2 | n8n | OK | 494314 | 89e10005e957 | 同 |
| 3 | langflow | OK | 34883 | 3c62b479245d | 同 |
| 4 | activepieces | OK | 235663 | 858f3be02432 | 同 |
| 5 | pipedream | OK | 212288 | 5f6ccf16f036 | 哈希变，首页文案/Changelog 链接层无方法新增 |
| 6 | agentskills | FAIL 504×2 | - | - | .mdx 绕法：raw specification.mdx OK 7166B b9079c0c10b7（内容已被 sa/cc 覆盖） |
| 7 | skills.sh | OK | 915763 | cce6d35dfd8c | 哈希变=榜单计数，无新方法 |
| 8 | openclaw | OK | 305427 | d32cacacdfa6 | +47B 导航层变化，正文无新增 |
| 9 | modelscope | OK | 4683 | 185fd43d0ed1 | 恒空壳 |
| 10 | waytoagi | OK | 232680 | 74013377d209 | 变（无收获） |

## 深挖实拉

| 文件 | 字节 | 哈希 | 判定 |
|---|---|---|---|
| pd connect/api-reference/authentication.md | 22393 | c5516d39d715 | private_key_jwt/scope 目录/TTL 0 命中→2 点落地 |
| pd connect/api-reference/rate-limits.md | 5036 | d97c702e477c | 429 四头=agent-guild211、rate_limit_token=wb-spec-driven411-414 已覆盖；token 复用纪律并入 si 点 |
| pd connect/api-reference/sdk-migration.md | 1918 | f858a204e799 | 索引页，指向 GitHub MIGRATE.md |
| pd-sdk-typescript MIGRATE.md | 17500 | 4af976e758d3 | v3 type-only release 0 命中→1 点落地 |
| pd llms.txt | 35687 | 3553a8aa1c45 | 同 r1000，用于定位 api-reference 真路径 |
| agentskills best-practices.mdx | 14608 | a729bc1d7463 | r933B/C、r975A、r992C、r998A 已挖，纯重复不落 |
| agentskills specification.mdx（绕法） | 7166 | b9079c0c10b7 | 规范正文已覆盖，不落 |
| pd api-reference/accounts/list-accounts.md | 404 | - | 正确路径=list-accounts-for-external-user.md（llms.txt 核正） |

## 判重表（双键）

| 候选点 | 既有锚点 | 判定 |
|---|---|---|
| private_key_jwt/jti 一次性/aud=issuer/双钥轮换 | skills-security-check480=Windmill HSM（域不同）；全库 0 命中 | 新，落地 mcp |
| scope 封闭目录/invalid_scope 签发期/Connect token 七 scope 差集/TTL 1s-4h | ed690-695=app 授权 scope_profiles（面不同）、ed9390=4h 默认（增量：可定制+差集） | 新+增量，落地 si |
| SDK v3 type-only/判别联合扁平化/构造须补 type | 全库 0 命中（ed r1000A actions.run 属 v2 方法面，v3 声明不变） | 新，落地 ed |
| 429 四头/自定义限流 rate_limit_token | agent-guild211、wb-spec-driven411-414 | 纯重复，不落 |
| agentskills best-practices/specification | r933/r975/r992/r998 多轮已挖 | 纯重复，不落 |

## 落地点（3 点，3 文件）

| # | 文件 | 独有点 | 提升层 |
|---|---|---|---|
| 1 | mcp-builder 1.28.0 | private_key_jwt：secret/私钥互斥+aud=issuer 非 token URL（Authlib/Spring 坑）+jti 一次性重试必重签+exp≤1h 建议 60s+错误三分 400/401/503+双公钥零停机轮换（kid 显式+Last used≤10min 粒度） | 工具/工作流 |
| 2 | si-safety-governance 3.36.0 | 双 token 权限面：scope 封闭目录无 :read/:write 变体+invalid_scope 签发期即报+Connect token 不能 * 且七个服务端 scope 请求即 400+TTL 1s–14400s 可缩+OAuth token 1h 复用禁每调用换新 | 工具/工作流/可复用 Skill |
| 3 | wb-execute-discipline 3.956.0 | SDK 迁移判定：type-only release 回归面=编译期（不 import 受影响类型零改动）+判别联合扁平化三件套+读加法/构造减法（mock 夹具须补字面量 type）+v2 deprecated 仅安全修复 | 工作流/工具 |

## 套件核查

ponytail 1.100.0 / mts 1.149.0 / cc 3.962.0：本轮增量落 mcp/si/ed，三核心无适用增量，不升版。

## 清理

A1001-* 临时文件跑完即删；保留抓取工具与留痕/技能产物。
