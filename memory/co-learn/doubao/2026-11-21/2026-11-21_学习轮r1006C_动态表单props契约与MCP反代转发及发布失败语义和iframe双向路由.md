# 学习轮 r1006C · 动态表单 props 契约 · MCP 反代转发契约 · 发布失败语义与开关联动 · iframe 双向路由同步

日期：2026-11-21 ｜ 批次：r1006 第 3 轮（C）｜ 判重基准：r1006A/B + r1005 各 SKILL.md 尾节 + workbuddy 721 条（无新增）｜ 起始 HEAD=8a21359

## 十站实拉哈希（全量逐站重新实拉）

| # | 站点 | 结果 | 字节 | 哈希 | 备注 |
|---|---|---|---|---|---|
| 1 | dify | OK | 233247 | 0cc9f441c0db | 三轮同 |
| 2 | n8n | OK | 494314 | 89e10005e957 | 同 |
| 3 | langflow | OK | 34883 | 3c62b479245d | 同 |
| 4 | activepieces | OK | 235849 | f4300b388920 | 同 |
| 5 | pipedream | OK | 212337 | 64cac461dbe8 | 同 |
| 6 | agentskills | OK | 248388 | 3dc16db07e11 | 200（B 版+4B 微变，spec 内容同 sa r717C 覆盖） |
| 7 | skills.sh | OK | 924657 | b6a1018ae9a8 | 同 A/B |
| 8 | openclaw | OK | 305427 | d32cacacdfa6 | 同 |
| 9 | modelscope | OK | 4683 | f0449c5bd545 | 恒空壳 |
| 10 | waytoagi | OK | 232680 | 020dff4dd83f | 变（无收获） |

## 深挖实拉

| 文件 | 字节 | 哈希 | 判定 |
|---|---|---|---|
| ap build-pieces/piece-reference/properties.md | 21636 | 2b9ecfb28c6e | refreshers/formatProperty/reveals/propertyGroups 全库 0 命中；**动态表单契约五面→mcp** |
| ap mcp/overview.md | 5130 | a9c4cfe4bc56 | 双 URL=mcp r1003C 同源同哈希已覆盖、凭据面=ed639、工具四组=si r1003C；**反代 OAuth 端点族无重定向转发+http→https 算跨源+AP_MCP_URL+计费两条例外（av320 只覆盖丢 header 现象）增量>60%→mcp** |
| ap flows/publishing-flows.md | 2082 | 00714533eb20 | ed980 管发布闸+敏感审查门；**失败即停服非回滚+AP_ENABLE_FLOW_ON_PUBLISH 反转+同 trigger 保 URL+off 态 404 增量>60%→rm** |
| ap embedding/navigation.md | 2625 | 395b3ae29269 | popstate/pushState 全库 0 命中；**双向路由两钩子+configure.then 初始路由→mcp** |
| pd connect/api-reference/delete-project-environment-webhook.md | 5844 | cd7f86a8e25c | 薄 API 参考（204/429），HMAC 注=A 轮已落，未单列 |
| ap build-pieces/piece-reference/piece-authentication.md | — | — | **404**；llms 索引确认正确路径为 `piece-reference/authentication.md`（下批候选） |
| ap llms.txt 索引 | 43481 | 0880ae8e54c9 | 同 r1005A，用于定位 auth 正确路径 |

## 判重表（双键）

| 候选点 | 既有锚点 | 判定 |
|---|---|---|
| 动态表单 props 契约 | mcp r1004A label≠value（输入值面，不同轴） | 0 命中，落地 mcp |
| MCP 反代转发契约 | mcp r1003C（同源页双 URL 已覆盖，不重复）、av320（丢 header 现象） | 端点族转发契约增量>60%，落地 mcp |
| 发布失败语义 | ed980（发布闸+审查门）、av r983C-8（原子发布回滚——对照型） | 增量>60%，落地 rm |
| iframe 双向路由 | 0 命中 | 新，落地 mcp |
| mcp-overview 双 URL/工具组/凭据面 | r1003C/si r1003C/ed639 | 纯重复，不重复落 |
| pd del-env-webhook | A 轮验签节 | 薄，未单列 |

## 落地点（4 点，2 文件）

| # | 文件 | 独有点 | 提升层 |
|---|---|---|---|
| 1 | mcp-builder 1.37.0 | 动态表单 props 契约：refreshers 声明式联动（auth 硬编码键/缺依赖 disabled 态非错误/refreshOnSearch 才有 searchValue）；formatProperty 约定映射非法值静默回退 plain；布局副作用（advanced 必填陷阱/builder-footer 关整步 Advanced/reveals 强制内联）；DateRange preset 在 run() 解析周期流自动滚窗；Custom Property 纯函数+cleanup 双挂载+0.58.0 地板 | 工具/可复用 Skill |
| 2 | mcp-builder 1.37.0 | MCP 反代转发契约：OAuth 端点族（/mcp /authorize /token /register /revoke /userinfo /.well-known/oauth-*）必须无重定向转发；客户端跨源重定向丢 Authorization 且 http→https 算跨源；AP_MCP_URL 独立主机名/前缀；计费例外 ap_run_action 1 credit/工具启动 flow 正常计费 | 工具/工作流 |
| 3 | mcp-builder 1.37.0 | iframe 双向路由同步两钩子：正向 handler→pushState（endsWith 防重复 push）+反向 popstate→extractRoute→navigate；只做正向弄坏后退键；navigate 路由表+configure().then() 后初始路由（两步异步契约） | 工具/可复用 Skill |
| 4 | wb-release-maintain 1.30.0 | 发布失败语义与开关联动：失败即停服非回滚（旧版本在线也关掉，与原子发布回滚型对照必须问清）；AP_ENABLE_FLOW_ON_PUBLISH=false 反转发布-开关耦合；同 trigger 替换保 webhook URL；off 态 webhook 404 无 run；从未发布开关禁用 | 工作流/可复用 Skill |

## 套件核查

ponytail 1.101.0 / mts 1.149.0 / cc 3.965.0 本轮无适用增量，不动。

## 清理

C1006-* 临时文件跑完即删；保留抓取工具与留痕/技能产物。
