# 学习轮 r999C · Connect webhook 签名验证与凭据隔离 · API Proxy 免存凭据代调 · Connect Link 生成工序与时效

日期：2026-11-20 ｜ 批次：r999 第 3 轮（C）｜ 判重基准：r999A/B + r998A/B/C + r997A/B/C 各 SKILL.md 尾节 + workbuddy 721 条（无新增）

## 十站实拉哈希（全量逐站重新实拉）

| # | 站点 | 结果 | 字节 | 哈希 | 与 B 轮比对 |
|---|---|---|---|---|---|
| 1 | dify | OK | 233194 | 1471f196c206 | 同 |
| 2 | n8n | OK | 494314 | 89e10005e957 | 同 |
| 3 | langflow | OK | 34883 | 3c62b479245d | 同 |
| 4 | activepieces | OK | 235663 | 858f3be02432 | 同 |
| 5 | pipedream | OK | 212288 | c25891945dc9 | 同 |
| 6 | agentskills | FAIL 504 | - | - | 本批 B/C 均 504（A 曾 200），间歇 |
| 7 | skills.sh | OK | 921021 | 361e2ab397ab | 同 |
| 8 | openclaw | OK | 305380 | cf03d34c9e45 | 同 |
| 9 | modelscope | OK | 4683 | 8f8ee16c52ad | 恒空壳（哈希变） |
| 10 | waytoagi | OK | 232680 | b084c6b7b29e | 变（无收获） |

## 深挖实拉

| 文件 | 字节 | 哈希 | 备注 |
|---|---|---|---|
| pipedream connect/webhooks.md | 7853 | 1d5c058e8e64 | .md alternate；签名格式/凭据隔离 0 命中→落地 |
| pipedream connect/api-proxy.md | 11731 | 0923cbd7f56d | .md alternate；proxy 代调机制 0 命中→落地 |
| pipedream connect/managed-auth/connect-link.md | 2032 | 7d12a61311fd | .md alternate；mcp368 已覆盖理念，生成工序/时效增量→落地 |
| n8n LOOP_OVER_ITEMS.md | 12290 | 7bd2da449d4b | loops references；batchSize/output 索引 cc 已覆盖，本轮未落 |

## 判重表（双键）

| 候选点 | 既有锚点 | 判定 |
|---|---|---|
| webhook Raw body+HMAC+恒时+防重放通用三件套 | ed1113（Matheus） | 理念已覆盖 |
| x-pd-signature t=,v1=/{timestamp}.{raw_body}/signing key 一次性/凭据不进 payload/Retrieve Account/trigger 优先 | 全库 0 命中 | 增量（Pipedream 具体契约），合并落地 |
| API Proxy proxy.post/x-pd-proxy-/Base64 URL/动态域名相对路径 | 全库 0 命中（ed9347 base64 指 binary 无关） | 新，落地 |
| Connect Link URL 形态/ctok_/app 参数/失败带修复入口 | mcp368 | 理念已覆盖 |
| Connect Link 4h 过期/connect_link_url 提取/success·error_redirect_uri/无 JS iFrame 场景 | 全库 0 命中 | 增量，合并落地 |
| Loop Over Items batchSize/output(0) done/Split Out 前置 | cc1147/4451 batchSize 热路径 | 已覆盖，不落 |

## 落地点（3 点，3 文件）

| # | 文件 | 独有点 | 提升层 |
|---|---|---|---|
| 1 | si-safety-governance 3.33.0 | Connect webhook 两类（connection/trigger，trigger-level 优先）+ signing key 只显示一次 + HMAC-SHA256 x-pd-signature t=,v1= {timestamp}.{raw_body} 恒时比较防 timing + raw body + 防重放 300s + 凭据不进 payload 须 Retrieve Account | 工具/工作流（安全） |
| 2 | wb-execute-discipline 3.952.0 | API Proxy 免存凭据代用户调任意集成 API：proxy.post 动态插 auth、REST URL 须 URL-safe Base64（SDK 不用）、x-pd-proxy- 前缀转发、动态域名 Zendesk/Zoho/GitLab 用相对路径 PD 解析 | 工具/工作流 |
| 3 | mcp-builder 1.25.0 | Connect Link 生成工序：token 响应提取 connect_link_url 追加 app 参数、scoped 端用户 4h 过期、success/error_redirect_uri 缺省 PD 托管页、适用无 JS/iFrame 或 email/SMS | 工具/工作流 |

## 套件核查

ponytail 1.100.0 / mts 1.149.0 / cc 3.962.0：本轮增量落领域技能（si/ed/mcp），三核心无适用增量，不升版。

## 清理

C999-* 临时文件跑完即删；保留抓取工具与留痕/技能产物。
