# 学习轮 r1002C · 组件 sc_→key 迁移与发布前置 · remote options 检索契约 · app 元数据判别与缺省语义

日期：2026-11-21 ｜ 批次：r1002 第 3 轮（C）｜ 判重基准：r1002A/B + r1001/r1000/r994/r842 各 SKILL.md 尾节 + workbuddy 721 条（无新增）

## 十站实拉哈希（全量逐站重新实拉）

| # | 站点 | 结果 | 字节 | 哈希 | 备注 |
|---|---|---|---|---|---|
| 1 | dify | OK | 233194 | 1471f196c206 | 同 A/B |
| 2 | n8n | OK | 494314 | 89e10005e957 | 同 |
| 3 | langflow | OK | 34883 | 3c62b479245d | 同 |
| 4 | activepieces | OK | 235663 | ce244404ae1b | 同 |
| 5 | pipedream | OK | 212288 | 05c9902f51fb | 同 |
| 6 | agentskills | FAIL 504 | - | - | 间歇（A/B 200，C 又 504）；raw .mdx 绕法 OK b9079c0c10b7 已覆盖 |
| 7 | skills.sh | OK | 918088 | bf3bf994716f | 同 |
| 8 | openclaw | OK | 305427 | d32cacacdfa6 | 同 |
| 9 | modelscope | OK | 4683 | 4aabaf4d63e4 | 恒空壳 |
| 10 | waytoagi | OK | 232680 | 5674270fc47a | 变（无收获） |

## 深挖实拉

| 文件 | 字节 | 哈希 | 判定 |
|---|---|---|---|
| pd configure-action-prop.md | 13863 | 6e8f0fb5146a | sc_ 弃用/key@version/未发布 403 0 命中→ed；query/page/prev_context/blocking/202 0 命中→mcp 增量（mcp374 只管累积态/reload） |
| pd reload-action-props.md | 39843 | eace31be96d6 | reload 机制/dyp_/configured_props=mcp374+ed r1000B 已覆盖；version 默认 latest=r1002B 已落；纯重复不落 |
| pd retrieve-app.md | 9804 | 8817b01c62ed | auth_type 三分/id OAuth-only/oauth_app_id 桥/scope_profiles 固定 enum/null vs absent 0 命中→mcp 增量（r568C 概念分档/r1000A scopes 三字段定义已覆盖部分） |
| ap agents/tools.md | 3857 | 0d7096f11264 | 三档钉死/flow 工具分工/自修改守卫/审计矩阵/缺查找面=ed r842C 六点全覆盖；纯重复不落 |
| ap tables/with-agents.md | 1665 | 4bc0d0f39744 | 两版本真相/live table/何时查指令=cc3306+knowledge 页已覆盖；纯重复不落 |
| ap flows/flow-approvals.md | 2645 | 8a531347ff8b | Enterprise/Cloud 功能（Environments plan）→企业级不投入；旧版本继续跑/发布引用面=ed r842C 已覆盖理念；不落 |
| agentskills specification.mdx（绕法） | 7166 | b9079c0c10b7 | sa r717C/r486B 已覆盖；纯重复不落 |

## 判重表（双键）

| 候选点 | 既有锚点 | 判定 |
|---|---|---|
| sc_ 弃用→key/key@version+未发布 403 | 全库 0 命中；ed r1000A/B 管嵌入与错误签名（面不同） | 新，落地 ed |
| remote options query/page/prev_context/blocking/202 | mcp374 累积态/reloadProps（重叠~40%），检索/分页/异步面增量>40% | 增量合并，落地 mcp |
| app auth_type/id OAuth-only/oauth_app_id 桥/scope_profiles enum/null vs absent | ed r568C 概念分档+mcp r1000A scopes 三字段（重叠~50%），类型判别/标识/桥/enum/缺省语义增量>40% | 增量合并，落地 mcp |
| reload 机制/dyp_ 全链 | mcp374+ed r1000B | 纯重复，不落 |
| ap tools 六点 | ed r842C | 纯重复，不落 |
| ap tables/knowledge | cc3306 | 纯重复，不落 |
| flow-approvals | 企业级+ed r842C 理念 | 不投入，不落 |

## 落地点（3 点，2 文件）

| # | 文件 | 独有点 | 提升层 |
|---|---|---|---|
| 1 | wb-execute-discipline 3.961.0 | sc_ 弃用→key（公共 slug/~/自定义）+key@version 钉版本+未发布组件 403 须先 publish（创建≠可运行，草稿不是引用目标） | 工具/工作流 |
| 2 | mcp-builder 1.30.0 | remote options 检索契约：query 过滤+page/prev_context 游标+blocking/202 异步双模（202≠失败，大选项集当检索接口） | 工具/工作流 |
| 3 | mcp-builder 1.30.0 | app 元数据：auth_type keys/oauth/none 三分决定连接流+id 仅 OAuth/name_slug 通用+oauth_app_id 发现桥+scope_profiles 固定 read_only/read_write/admin enum 传回 oauth_scope_profile+null≠absent（嵌入省略） | 工具/工作流 |

## 套件核查

ponytail 1.100.0 / mts 1.149.0 / cc 3.963.0：本轮增量落 ed/mcp，三核心无适用增量不动。

## 清理

C1002-* 临时文件跑完即删；保留抓取工具与留痕/技能产物。
