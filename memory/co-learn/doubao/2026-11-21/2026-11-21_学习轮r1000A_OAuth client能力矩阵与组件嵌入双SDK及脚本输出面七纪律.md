# 学习轮 r1000A · Connect OAuth Clients 能力矩阵 · 预建组件嵌入双 SDK · 技能脚本输出面七纪律

日期：2026-11-21 ｜ 批次：r1000 第 1 轮（A）｜ 判重基准：r999A/B/C + r998/r997 各 SKILL.md 尾节 + workbuddy 721 条（无新增，最新 r731）｜ 起始 HEAD=de64577（ahead 1016）

## 十站实拉哈希（全量逐站）

| # | 站点 | 结果 | 字节 | 哈希 | 备注 |
|---|---|---|---|---|---|
| 1 | dify | OK | 233194 | 1471f196c206 | 同 r999 |
| 2 | n8n | OK | 494314 | 89e10005e957 | 同 |
| 3 | langflow | OK | 34883 | 3c62b479245d | 同 |
| 4 | activepieces | OK | 235663 | 858f3be02432 | 同 |
| 5 | pipedream | OK | 212288 | c25891945dc9 | 同 |
| 6 | agentskills | FAIL 504 | - | - | 间歇持续，.mdx 绕法本轮用 |
| 7 | skills.sh | OK | 915763 | 5a72b6ebd190 | 哈希变=榜单计数更新，无新方法 |
| 8 | openclaw | OK | 305380 | cf03d34c9e45 | 同 |
| 9 | modelscope | OK | 4683 | 4e44b1367c50 | 恒空壳 |
| 10 | waytoagi | OK | 232680 | 4c3838051e28 | 变（无收获） |

## 深挖实拉

| 文件 | 字节 | 哈希 | 判定 |
|---|---|---|---|
| pd connect/managed-auth/oauth-clients.md | 7016 | 049a2eec0394 | 0 命中→落地 |
| pd connect/components.md（正确路径，connect/components/components.md 404） | 10289 | 32ae163c8edd | 嵌入形态 0 命中→落地 |
| pd connect/managed-auth/environments.md | 3308 | a56578b3b849 | 与 r993B 同哈希纯重复，不落 |
| agentskills using-scripts.mdx | 12405 | 064185783e0f | 与 r999A 同哈希；r999A 只落运行器+依赖面，输出面 0 命中→增量落地 |
| n8n node-configuration RESPONSE_SHAPES.md | 404 | - | 路径不存在，待列目录 |
| pd llms.txt 索引 | 35687 | 3553a8aa1c45 | 定位 components 正确路径 |

## 判重表（双键）

| 候选点 | 既有锚点 | 判定 |
|---|---|---|
| 官方/自定义 OAuth client 能力矩阵、oauthAppId、oa_/redirect_uri、secret write-only、scopes 三字段 | 全库 0 命中（client secret 命中均 Teams 联邦无关） | 新，落地 |
| ComponentFormContainer/connect-react/actions.run/token allowedOrigins/NL 组件搜索/custom_fields 模板 | 全库 0 命中（ed6653 allowedOrigins=Tailscale；mcp374=configure 累积态） | 新，落地 |
| 脚本输出面：stdout/stderr 分流、幂等、enum 拒歧义、dry-run、语义退出码、--confirm、截断 10-30K/--offset/--output | sa84 输入面、r999A 依赖面已覆盖；输出面 0 命中 | 同文件增量（≥40%），落地 |
| environments dev/prod 分区 | si473-476（r993B 同哈希） | 纯重复，不落 |
| skills.sh 榜单 | 计数变化 | 无方法，不落 |

## 落地点（3 点，3 文件）

| # | 文件 | 独有点 | 提升层 |
|---|---|---|---|
| 1 | mcp-builder 1.26.0 | 官方 client 两禁区（取凭据/调 workflow 须 custom）+oauthAppId 两入口+oauthApps.create oa_/专属 redirect_uri 注册第三方+两组凭据别混+secret write-only 留空保留+scopes/additional_scopes/scope_labels | 工具/工作流 |
| 2 | wb-execute-discipline 3.953.0 | 嵌入双 SDK（backend actions.run authProvisionId 嵌 app 键 vs connect-react ComponentFormContainer 自动表单）+tokens.create allowedOrigins+NL 组件搜索+custom_fields_json/base_proxy_target_url 模板解析动态域名 | 工具/工作流 |
| 3 | wb-skill-authoring 1.341.0 | 脚本输出面七纪律：数据 stdout/诊断 stderr、create-if-not-exists 幂等、enum 拒歧义、--dry-run、语义退出码写进 --help、--confirm/--force 安全默认、harness 截断 10-30K→默认摘要+--offset/--output 显式 opt-in | 可复用 Skill/工具 |

## 套件核查

ponytail 1.100.0 / mts 1.149.0 / cc 3.962.0：输出面七纪律与 cc 工具输出沙箱化理念相邻但属脚本作者侧清单，落 sa 不升 cc；三核心无适用增量，不升版。

## 清理

A1000-* 临时文件跑完即删；保留抓取工具与留痕/技能产物。
