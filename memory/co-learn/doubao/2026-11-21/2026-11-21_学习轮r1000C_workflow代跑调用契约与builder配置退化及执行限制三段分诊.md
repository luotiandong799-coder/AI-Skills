# 学习轮 r1000C · Connect workflow 代跑调用契约 · builder 配置退化与测试契约 · 执行面限制与账户错误三段分诊

日期：2026-11-21 ｜ 批次：r1000 第 3 轮（C）｜ 判重基准：r1000A/B + r999/r998/r997/r993 各 SKILL.md 尾节 + workbuddy 721 条（无新增）

## 十站实拉哈希（全量逐站重新实拉）

| # | 站点 | 结果 | 字节 | 哈希 | 备注 |
|---|---|---|---|---|---|
| 1 | dify | OK | 233194 | 1471f196c206 | 同 A/B |
| 2 | n8n | OK | 494314 | 89e10005e957 | 同 |
| 3 | langflow | OK | 34883 | 3c62b479245d | 同 |
| 4 | activepieces | OK | 235663 | 858f3be02432 | 同 |
| 5 | pipedream | OK | 212288 | c25891945dc9 | 同 |
| 6 | agentskills | OK（重试后） | 248044 | c8d9523b7d59 | 首拉 504 重试 200；哈希变经核=Discord banner/构建元数据，正文无新增 |
| 7 | skills.sh | OK（重试后） | 915763 | 5a72b6ebd190 | 首拉 504 重试 200，同 A/B |
| 8 | openclaw | OK | 305380 | cf03d34c9e45 | 同 |
| 9 | modelscope | OK | 4683 | e2ea9477c2b1 | 恒空壳 |
| 10 | waytoagi | OK | 232680 | 426b3114ab3b | 变（无收获） |

## 深挖实拉

| 文件 | 字节 | 哈希 | 判定 |
|---|---|---|---|
| pd connect/workflows.md | 19560 | c4ba2c25013c | 调用契约/配置退化/执行限制 0 命中→3 点落地 |
| pd connect/managed-auth/users.md | 3451 | 62ad1a7f6274 | 与 r993C 同哈希纯重复（si478-480），不落 |
| pd connect/managed-auth/customization.md | 1940 | 9320690e6630 | 品牌化 UI 配置（名称/邮箱/logo），数量堆积不落 |
| agentskills docs/llms.txt | 404 | - | 索引不在 GitHub docs 根 |

## 判重表（双键）

| 候选点 | 既有锚点 | 判定 |
|---|---|---|
| invokeForExternalUser/urlOrEndpoint/双账户模式/运行时 auth lookup | 全库 0 命中（mcp427/435=MCP 面、cc3010/3040=透传理念） | 新，落地 |
| builder 动态下拉失效/手动配置/invoke body 传参或检索步骤/test event 两头/custom response | 全库 0 命中 | 新，落地 |
| 单执行单用户/身份必须在触发事件/三段账户错误分诊 | si478 只覆盖最近创建优先；执行限制+错误三段 0 命中 | 增量，落地 |
| 同 app 多账户最近创建、删用户连带资源 | si478-480（r993C 同哈希） | 纯重复，不落 |
| agentskills spec 正文（name 规则/渐进披露/500行） | cc/sa 已覆盖；哈希变=banner | 无新增，不落 |

## 落地点（3 点，2 文件）

| # | 文件 | 独有点 | 提升层 |
|---|---|---|---|
| 1 | wb-execute-discipline 3.955.0 | invokeForExternalUser（endpoint ID 或 URL）+HTTP 三头+步骤双账户模式（静态 vs end-user auth 运行时按 externalUserId 查）+两条触发路 | 工具/工作流 |
| 2 | wb-execute-discipline 3.955.0 | end-user auth 使 builder 动态配置失效→invoke body 全传或加检索步骤+test event 必带 x-pd-environment/external-user-id 两头否则 lookup 不工作+custom response 排障开关 | 工作流/工具 |
| 3 | si-safety-governance 3.35.0 | 代跑三硬限制（单执行单用户 fan-out 归调用方/身份必须在触发事件不能 timer 运行时查/多账户最近创建引用）+账户错误三段分诊（没传 ID 修代码/无此用户修数据/缺 app 账户修引导） | 工作流/可复用 Skill |

## 套件核查

ponytail 1.100.0 / mts 1.149.0 / cc 3.962.0：本批增量落 ed/si，三核心无适用增量，不升版。

## 清理

C1000-* 临时文件（含 C1000-spec.txt）跑完即删；保留抓取工具与留痕/技能产物。
