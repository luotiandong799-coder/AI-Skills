# 学习轮 r1005C · webhook trigger 生命周期与握手策略矩阵 · 工具契约 semver 分类清单 · pieceSet key 静默回退与首 tag 语义

日期：2026-11-21 ｜ 批次：r1005 第 3 轮（C）｜ 判重基准：r1005A/B + r1004 各 SKILL.md 尾节 + workbuddy 721 条（无新增）｜ 起始 HEAD=3bfb42c

## 十站实拉哈希（全量逐站重新实拉）

| # | 站点 | 结果 | 字节 | 哈希 | 备注 |
|---|---|---|---|---|---|
| 1 | dify | OK | 233247 | 0cc9f441c0db | 同 A/B |
| 2 | n8n | OK | 494314 | 89e10005e957 | 同 |
| 3 | langflow | OK | 34883 | 3c62b479245d | 同 |
| 4 | activepieces | OK | 235849 | f4300b388920 | 同 B（页面层更新后稳定） |
| 5 | pipedream | OK | 212337 | 64cac461dbe8 | 同 |
| 6 | agentskills | **FAIL 504** | — | — | 间歇复发（A/B 200 后 C 504）；**raw .mdx 绕法 OK** 7166B b9079c0c10b7（同 r1004A，spec=sa r717C 覆盖纯重复） |
| 7 | skills.sh | OK | 917997 | 9bf4ecfca43b | 同 |
| 8 | openclaw | OK | 305427 | d32cacacdfa6 | 同 |
| 9 | modelscope | OK | 4683 | dcb203d3e283 | 恒空壳 |
| 10 | waytoagi | OK | 232680 | fcb15f537646 | 变（无收获） |

## 深挖实拉

| 文件 | 字节 | 哈希 | 判定 |
|---|---|---|---|
| agentskills raw specification.mdx | 7166 | b9079c0c10b7 | 绕法稳定，spec=sa r717C 全覆盖纯重复 |
| ap build-pieces/piece-reference/triggers/webhook-trigger.md | 4544 | 19530c857e6f | openclaw 握手=ed r764C/r825A 不同域、pd deactivate=cc1939 覆盖；**注册/注销 store-id 配对+握手五策略矩阵+Test Flow 静态边界 0 命中→ed** |
| ap build-pieces/piece-reference/piece-versioning.md | 1656 | 299dc32d0e6a | ed2737 只有通用 SemVer 一行；**契约面逐类清单（删可选 prop 也 breaking/输出加属性非 breaking/拇指规则）增量>50%→release-maintain** |
| ap embedding/customize-pieces.md | 2755 | d27a75569a65 | si r1004C 管 v3/v4 分叉；**未匹配 key 回退默认集+v3 首 tag 按 set-key 匹配 增量>40%→si** |
| pd connect/api-reference/update-project.md | 7219 | 321a31200b59 | connect_require_key_auth_test=si r1003B 同字段纯重复；app_name/support_email 展示面薄，不落 |
| ap ai/chat.md | 1711 | 60e3bb086613 | 描述产出非步骤/Chat 产普通 flow 无锁定/MCP 同能力=ed r846C 族覆盖，薄未单列 |

## 判重表（双键）

| 候选点 | 既有锚点 | 判定 |
|---|---|---|
| webhook 生命周期+握手矩阵 | ed r764C/r825A（openclaw WS 挑战，不同域）、cc1939（pd deactivate）；onHandshake/五策略 0 命中 | 新，落地 ed |
| 契约 semver 分类清单 | ed2737 通用 SemVer 一行、ed3461 prompt 边界表（不同资产）；逐类清单 0 命中 | 增量>50%，落地 release-maintain |
| pieceSet 回退+首 tag | si r1004C v3/v4 分叉；回退默认集/首 tag 0 命中 | 增量>40%，落地 si |
| pd update-project key-auth-test | si r1003B 同字段 | 纯重复，不落 |
| ai/chat | ed r846C 族 | 薄/覆盖，不落 |
| agentskills spec | sa r717C | 纯重复，不落 |

## 落地点（3 点，3 文件）

| # | 文件 | 独有点 | 提升层 |
|---|---|---|---|
| 1 | wb-execute-discipline 3.965.0 | webhook trigger 生命周期：onEnable 注册存 webhookId/onDisable 取 id 注销（外部资源配对清理，衔接 B 轮升级跳过 onDisable 按 id 复用）；握手五策略 NONE/HEADER_PRESENT/QUERY_PRESENT/BODY_PARAM_PRESENT/HEAD_REQUEST+paramName+onHandshake 回显挑战（独立第三入口）；Test Flow 用静态 sampleData 不能实测 webhook，验收须真发外部请求 | 工具/工作流/可复用 Skill |
| 2 | wb-release-maintain 1.28.0 | 工具契约 semver 分类清单：MAJOR=删 action/trigger、加必填 prop、删任何 prop（含可选）、改名/改类型、删输出属性、改行为；MINOR/PATCH=新增 action、加可选 prop、输出加属性、无面 bug 修；拇指规则"任何删除 breaking、任何必填新增 breaking"；删可选 prop 也 breaking（可选≠没人用）、输出加属性非 breaking（additive 安全） | 工作流/可复用 Skill |
| 3 | si-safety-governance 3.46.0 | pieceSet key 静默回退：未匹配 key→平台默认 set 不报错（白名单静默失效，验收断言 set 真被赋值）；v3 只认首 tag 且按 set-key 匹配（多 tag 并集错觉，tags 实为 set-key 别名）；SDK 每次用 token 赋值 set；key 留空按 name 生成；set 细到 action/trigger 级可见性 | 治理/工具 |

## 套件核查

ponytail 1.101.0 / mts 1.149.0 / cc 3.965.0 本轮无适用增量，不动。

## 清理

C1005-* 临时文件跑完即删；保留抓取工具与留痕/技能产物。
