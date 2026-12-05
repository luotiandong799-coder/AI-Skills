# 学习轮 r1005B · embeddable MCP 双轨授权与三级票据寿命 · release 凭据占位 · republish 钩子矩阵 · validateZod 版本地板

日期：2026-11-21 ｜ 批次：r1005 第 2 轮（B）｜ 判重基准：r1005A + r1004 各 SKILL.md 尾节 + workbuddy 721 条（无新增）｜ 起始 HEAD=3685e33

## 十站实拉哈希（全量逐站重新实拉）

| # | 站点 | 结果 | 字节 | 哈希 | 备注 |
|---|---|---|---|---|---|
| 1 | dify | OK | 233247 | 0cc9f441c0db | 同 A |
| 2 | n8n | OK | 494314 | 89e10005e957 | 同 |
| 3 | langflow | OK | 34883 | 3c62b479245d | 同 |
| 4 | activepieces | OK | 235849 | f4300b388920 | **变**（A ce244404ae1b→+186B 页面层更新） |
| 5 | pipedream | OK | 212337 | 64cac461dbe8 | 同 |
| 6 | agentskills | OK | 248388 | 3dc16db07e11 | **微变**（+4B） |
| 7 | skills.sh | OK | 917997 | 9bf4ecfca43b | 同 |
| 8 | openclaw | OK | 305427 | d32cacacdfa6 | 同 |
| 9 | modelscope | OK | 4683 | bfc8af11a295 | 恒空壳 |
| 10 | waytoagi | OK | 232680 | 3af6ab5bd2fc | 变（无收获） |

## 深挖实拉

| 文件 | 字节 | 哈希 | 判定 |
|---|---|---|---|
| ap embedding/embeddable-mcp.md | 7672 | b3b4022be169 | 15 分钟票概念=av r542A、PKCE 理念=cc1640 覆盖；**双轨选型/三级寿命阶梯/authRequestId 10min/redirect manual/client_name 弹窗身份 0 命中→mcp** |
| ap admin-guide/guides/project-releases.md | 9204 | 9df6cebf48bd | **release 占位连接重连/三源/选择性变更集/push published-only 0 命中→si** |
| ap build-pieces/piece-reference/triggers/polling-trigger.md | 5793 | 91ebd2d78dd2 | 概念=ed r565A⑤、pd dedup=ed273 覆盖；**ap 四态钩子矩阵/isRepublish 守卫位置/TIMEBASED-LAST_ITEM 0 命中→ed** |
| pd connect/api-reference/get-project-environment-webhook.md | 7214 | 764f5beae534 | HMAC-SHA256 签名=av r531B provider 特定验签覆盖、x-pd-environment=mcp427 四维 header 覆盖，薄未单列 |
| ap build-pieces/piece-reference/properties-validation.md | 2817 | 2dd9a124db53 | **validateZod/minimumSupportedRelease 0.36.1 版本地板 0 命中→mcp** |

## 判重表（双键）

| 候选点 | 既有锚点 | 判定 |
|---|---|---|
| embeddable MCP 双轨+三级寿命 | av r542A（15min 票寿命匹配事故）、cc1640（OWASP PKCE/redirect 理念）、si r998B（pd COOP/tokenCallback） | 增量>60%，落地 mcp |
| release 凭据占位+三源+published-only | si r1004B 迁移连接按名匹配（不同轴）、全库占位连接 0 命中 | 新，落地 si |
| republish 四态钩子矩阵+守卫位置 | ed r565A⑤ 只有"复发布丢 checkpoint"概念；isRepublish/四态 0 命中 | 增量>70%，落地 ed |
| validateZod 版本地板 | mcp r1004A 平台 dry-run（不同层）；validateZod/minimumSupportedRelease 0 命中 | 新，落地 mcp |
| pd env-webhook HMAC/环境头 | av r531B、mcp427 | 纯重复/薄，不落 |

## 落地点（4 点，3 文件）

| # | 文件 | 独有点 | 提升层 |
|---|---|---|---|
| 1 | mcp-builder 1.34.0 | embeddable MCP 双轨授权：app 持客户端+已登录→generateMcpToken（无注册/PKCE/弹窗，externalProjectId 限定，15min）；第三方长期可撤销→OAuth refresh；三级寿命阶梯 authRequestId 10min→access 15min→refresh 可 revoke；/authorize redirect:manual 读 Location 不跟随；redirect_uri 三处一致；client_name=弹窗信任面；mcpSettings 用户自管 | 工具/工作流 |
| 2 | mcp-builder 1.34.0 | piece 运行时校验层：validateZod 在 run() 内执行期再验（区别平台配置期 dry-run）、自定义错误消息；minimumSupportedRelease≥0.36.1 版本地板不够则校验静默不生效——验收须在最低版本实测非法输入被拒 | 工具/可复用 Skill |
| 3 | si-safety-governance 3.45.0 | project release 治理：新连接是占位符应用后必须重连（凭据不跨环境，晋升验收含重连）；三源 Git/Project/Rollback（回滚一等发布源）；选择性变更集勾选；Push Everything/单件 push 只推 published（草稿不进 Git，仓库≠全量备份） | 治理/工作流 |
| 4 | wb-execute-discipline 3.964.0 | polling republish 四态钩子矩阵：未变→无钩子 store 不动；版本升级同 inputs→isRepublish=true 保 checkpoint+外部资源按 id 复用；换 trigger/inputs→两钩子从头；关再开→从头（坏状态官方重置路径）；isRepublish 守卫必须先于 pollingHelper.onEnable（helper 仍拉 items，后置快照覆盖检查点）；DedupeStrategy TIMEBASED vs LAST_ITEM 选型 | 工具/工作流/可复用 Skill |

## 套件核查

ponytail 1.101.0 / mts 1.149.0 / cc 3.965.0 本轮无适用增量，不动。

## 清理

B1005-* 临时文件跑完即删；保留抓取工具与留痕/技能产物。
