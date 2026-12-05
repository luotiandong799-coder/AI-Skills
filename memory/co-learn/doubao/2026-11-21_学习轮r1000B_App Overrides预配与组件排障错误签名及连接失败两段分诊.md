# 学习轮 r1000B · App Overrides 管理员预配 · 组件排障错误签名映射 · 账户连接失败两段分诊

日期：2026-11-21 ｜ 批次：r1000 第 2 轮（B）｜ 判重基准：r1000A + r999/r998/r997 各 SKILL.md 尾节 + workbuddy 721 条（无新增）

## 十站实拉哈希（全量逐站重新实拉）

| # | 站点 | 结果 | 字节 | 哈希 | 备注 |
|---|---|---|---|---|---|
| 1 | dify | OK | 233194 | 1471f196c206 | 同 A |
| 2 | n8n | OK | 494314 | 89e10005e957 | 同 |
| 3 | langflow | OK | 34883 | 3c62b479245d | 同 |
| 4 | activepieces | OK | 235663 | 858f3be02432 | 同 |
| 5 | pipedream | OK | 212288 | c25891945dc9 | 同 |
| 6 | agentskills | OK | 248335 | be35d974aab9 | 本轮恢复 200（A 轮 504），与 r999A 同哈希 |
| 7 | skills.sh | OK | 915763 | 5a72b6ebd190 | 同 A（榜单计数） |
| 8 | openclaw | OK | 305380 | cf03d34c9e45 | 同 |
| 9 | modelscope | OK | 4683 | 5f0cca8287d3 | 恒空壳 |
| 10 | waytoagi | OK | 232680 | 42f691b4ae16 | 变（无收获） |

## 深挖实拉

| 文件 | 字节 | 哈希 | 判定 |
|---|---|---|---|
| pd connect/managed-auth/app-overrides.md | 9244 | 864240893530 | cfmap/override 0 命中→落地 |
| pd connect/components/troubleshooting.md | 4003 | c4a202f115b6 | 错误签名/dynamicPropsId 执行面 0 命中→增量落地 |
| pd connect/managed-auth/troubleshooting.md | 2590 | 1362a7642095 | 两段分诊/devtools 入口 0 命中→增量落地 |
| pd connect/components/files.md | 11686 | 08566c8db794 | 与 r998C 同哈希纯重复（ed9381 全覆盖），不落 |

## 判重表（双键）

| 候选点 | 既有锚点 | 判定 |
|---|---|---|
| cfmap 预配/oauth_app_id 可选/o_ proj_ 归属父级可见/name per owner 唯一 | 全库 0 命中（toolOverrides=OpenClaw 无关） | 新，落地 |
| app prop 精确 camelCase 名、oauth_access_token 错误签名、dynamicPropsId 须带进 runAction/deployTrigger | mcp374 只管 configure 面 dyp_；执行面+签名 0 命中 | 增量，落地 |
| 创建 token 401 vs iFrame 校验段分诊、devtools 过滤 connect/tokens、popup 关闭病因 | si532 COOP 已覆盖、ed9390 token 4h 已覆盖；分诊工序+入口+消息映射 0 命中 | 增量（≥40%），落地 |
| File Stash stashId/presigned/file-ref | ed9381（r998C 同哈希） | 纯重复，不落 |
| COOP same-origin-allow-popups | si532（r998B） | 已覆盖，不重复落 |

## 落地点（3 点，3 文件）

| # | 文件 | 独有点 | 提升层 |
|---|---|---|---|
| 1 | mcp-builder 1.27.0 | App Overrides：cfmap 管理员一次预配 custom fields 端用户只答剩余、不需要 OAuth client（key-based 也可）、oauth_app_id 可选省略用默认认证、o_/proj_ 归属+父 workspace 可见、name per owner 唯一 | 工具/工作流 |
| 2 | wb-execute-discipline 3.954.0 | 错误签名→病因：oauth_access_token undefined=app prop 名错（须 configurable_props 精确 camelCase name 非 slug）；array-like/endpoint=漏 dynamicPropsId——dyp_ 携带义务贯穿 configure→runAction/deployTrigger 全链 | 工具/工作流 |
| 3 | si-safety-governance 3.34.0 | 连接失败三段分诊：创建段 401=PD client 凭据 / iFrame 校验段=token 过期单次/slug 错 / 用户行为段=关 OAuth popup；诊断第一动作=devtools Network 过滤 connect/tokens 看响应体（错误不在前端异常里） | 工作流/工具 |

## 套件核查

ponytail 1.100.0 / mts 1.149.0 / cc 3.962.0：本批增量均落领域技能（mcp/ed/si），三核心无适用增量，不升版。

## 清理

B1000-* 临时文件跑完即删；保留抓取工具与留痕/技能产物。
