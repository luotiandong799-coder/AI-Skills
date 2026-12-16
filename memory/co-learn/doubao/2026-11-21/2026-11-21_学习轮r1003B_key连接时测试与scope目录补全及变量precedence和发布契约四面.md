# 学习轮 r1003B · key-based 连接时上游测试 · scope 封闭目录补全 · 变量 precedence 与敏感隔离 · 发布契约四面

日期：2026-11-21 ｜ 批次：r1003 第 2 轮（B）｜ 判重基准：r1003A + r1002/r1001/r1000/r999 各 SKILL.md 尾节 + workbuddy 721 条（无新增）｜ 起始 HEAD=1c4f3f2

## 十站实拉哈希（全量逐站重新实拉）

| # | 站点 | 结果 | 字节 | 哈希 | 备注 |
|---|---|---|---|---|---|
| 1 | dify | OK | 233194 | 1471f196c206 | 同 A |
| 2 | n8n | OK | 494314 | 89e10005e957 | 同 |
| 3 | langflow | OK | 34883 | 3c62b479245d | 同 |
| 4 | activepieces | OK | 235663 | ce244404ae1b | 同 |
| 5 | pipedream | OK | 212288 | 05c9902f51fb | 同 |
| 6 | agentskills | FAIL 504 | - | - | 间歇（A 200、B 504）；raw .mdx 绕法 OK b9079c0c10b7 已覆盖 |
| 7 | skills.sh | OK | 918088 | 5dc328b292b0 | 同 A |
| 8 | openclaw | OK | 305427 | d32cacacdfa6 | 同 |
| 9 | modelscope | OK | 4683 | a09bee66029d | 恒空壳 |
| 10 | waytoagi | OK | 232680 | 73c354936931 | 变（无收获） |

## 深挖实拉

| 文件 | 字节 | 哈希 | 判定 |
|---|---|---|---|
| pd retrieve-action.md | 38959 | f1d1fc164c2c | ToolAnnotations 四 hint=ed8488/mcp123/av291 全覆盖纯重复；ComponentStash/dir sync=ed9381 覆盖；discriminated prop=$.interface 等 ed1122/9390 覆盖；version query=r1002B/C 覆盖；均不落 |
| pd create-project.md | 7023 | a0904a68721c | connect_require_key_auth_test 0 命中→si；scope 目录 oauth_apps/app_overrides 0 命中→si 补全；429 四头=agent-guild211 重复 |
| pd get-project-info.md | 6828 | f67d5e8feb8b | deprecated:true+x-pd-environment header+ProjectEnvironment dev/prod；environment scoping=ed9390 概念覆盖，deprecated 标记小增量并入 si 环境面（未单列） |
| pd projects/secrets.md | 937 | 1947f454a97b | project 变量覆盖 workspace+敏感变量下沉 0 命中→si |
| pd projects/access-controls.md | 3635 | eacb53a6e37d | 权限矩阵（creator vs member）+Business plan 限制=企业级多成员面，不投入 |
| ap flows/versioning.md | 1607 | 0eb6bf69f358 | draft/published 锁+Use as Draft=cc1950/cc1446/debug434/592 覆盖，近重复不落 |
| ap flows/publishing-flows.md | 2082 | 00714533eb20 | AP_ENABLE_FLOW_ON_PUBLISH/webhook URL 稳定/off=404/publish 失败保持 off 增量>40%（r567A/r568C 管 bug 面）→ed |
| ap tables/fields.md | 1595 | 723e9582b064 | 字段类型/Dropdown/删字段无 undo=ed r845C 六点全覆盖，纯重复不落 |
| agentskills specification.mdx（绕法） | 7166 | b9079c0c10b7 | sa r717C/r486B 覆盖，纯重复不落 |

## 判重表（双键）

| 候选点 | 既有锚点 | 判定 |
|---|---|---|
| connect_require_key_auth_test | 全库 0 命中（r1001B 实授预检管 OAuth 非 key 型） | 新，落地 si |
| scope 目录 oauth_apps/app_overrides 补全 | si549/r1001A 封闭清单缺这两族 | 增量纠正，落地 si |
| project 变量覆盖 workspace+敏感下沉 | 全库 0 命中（mcp446/si575 管 app override 非环境变量） | 新，落地 si |
| 发布契约四面 | r567A 假生效/r568C 半发布（bug 面，重叠~50%），设计契约面增量>40% | 增量合并，落地 ed |
| ToolAnnotations 四 hint | ed8488/mcp123-126/av291 | 纯重复，不落 |
| ComponentStash/dir sync | ed9381 File Stash | 纯重复，不落 |
| ap fields 字段类型/Dropdown | ed r845C | 纯重复，不落 |
| ap versioning draft/published | cc1950/cc1446/debug434/592 | 近重复，不落 |
| access-controls 权限矩阵 | 企业级多成员/Business plan | 不投入，不落 |

## 落地点（4 点，2 文件）

| # | 文件 | 独有点 | 提升层 |
|---|---|---|---|
| 1 | si-safety-governance 3.41.0 | connect_require_key_auth_test：key-based app 连接时发上游测试请求验证 key 真能用（失败前移配置期，区别 OAuth 实授预检） | 工具/工作流 |
| 2 | si-safety-governance 3.41.0 | scope 封闭目录补全：oauth_apps:read\|write + app_overrides:read\|write 是独立资源族，si549 原清单遗漏（connect:apps:* 不覆盖） | 工具 |
| 3 | si-safety-governance 3.41.0 | 变量 precedence：project 覆盖 workspace 同名（窄覆盖宽，反于 override 父兜底）+workspace 级全员可见故敏感变量须下沉 project | 工具/工作流 |
| 4 | wb-execute-discipline 3.962.0 | 发布契约：AP_ENABLE_FLOW_ON_PUBLISH 默认开启可配反+版本替换 webhook URL 不变+off=404 不跑+publish 失败保持 off 即便旧版曾 live（设计行为非 bug） | 工作流 |

## 套件核查

ponytail 1.100.0 / mts 1.149.0 / cc 3.964.0：本轮增量落 si/ed，三核心无适用增量不动。

## 清理

B1003-* 临时文件跑完即删；保留抓取工具与留痕/技能产物。
