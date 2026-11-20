# 学习轮 r1003C · MCP 双 URL 作用域隔离 · 工具四级组与平台天花板 · 日志原量计费陷阱 · retention 项目级覆盖钳位

日期：2026-11-21 ｜ 批次：r1003 第 3 轮（C）｜ 判重基准：r1003A/B + r1002/r1001/r1000/r999/r977 各 SKILL.md 尾节 + workbuddy 721 条（无新增）｜ 起始 HEAD=8f06e90

## 十站实拉哈希（全量逐站重新实拉）

| # | 站点 | 结果 | 字节 | 哈希 | 备注 |
|---|---|---|---|---|---|
| 1 | dify | 首拉 FAIL 504→重试 OK | 233194 | 1471f196c206 | 本轮首次 504（代理隧道网关超时），重试恢复同哈希 |
| 2 | n8n | OK | 494314 | 89e10005e957 | 同 |
| 3 | langflow | OK | 34883 | 3c62b479245d | 同 |
| 4 | activepieces | OK | 235663 | ce244404ae1b | 同 |
| 5 | pipedream | OK | 212288 | 05c9902f51fb | 同 |
| 6 | agentskills | FAIL 504 | - | - | 间歇（A 200/B 504/C 504）；raw .mdx 绕法稳定 b9079c0c10b7 |
| 7 | skills.sh | OK | 918088 | 5dc328b292b0 | 同 |
| 8 | openclaw | OK | 305427 | d32cacacdfa6 | 同 |
| 9 | modelscope | OK | 4683 | 409844550eb9 | 恒空壳 |
| 10 | waytoagi | OK | 232680 | 2fa8c7338eb8 | 变（无收获） |

## 深挖实拉

| 文件 | 字节 | 哈希 | 判定 |
|---|---|---|---|
| ap mcp/overview.md | 5130 | a9c4cfe4bc56 | 双 URL 作用域/ap_set_project_context/MCP Tool 触发器只 project URL 0 命中→mcp；四级组+平台天花板 0 命中→si；凭据永不返回/ap_setup_guide=ed639 重复；redirect 丢 Authorization=av319 覆盖（http→https 增量小未单列） |
| ap install/reference/limits.md | 8337 | 931340ed6374 | LOG_SIZE_EXCEEDED 原量计费/降 slice 不买 headroom/input 截断 vs output 切片 0 命中→cc；retention 项目级覆盖钳位/null 回退/动态重钳增量>40%（release205 只管耦合）→ei；paused≤retention 耦合=release205 重复；sync webhook 500/408=debug205 重复；Store 512KB jsonb=cc r1002A 覆盖；worker concurrency/300MB overhead=cc1150 部分覆盖 |
| ap ai/chat.md | 1711 | 60e3bb086613 | NL 建流/产出普通 flow 无锁定/MCP 同能力=产品描述薄，无独点不落 |
| pd list-apps.md | 14715 | 0da53d9d0893 | q/sort_key featured_weight/category_ids appcat_/has_actions/has_triggers/after-before 游标；发现面参数=mcp r1002C remote-options 检索概念部分覆盖，has_* 能力过滤增量薄未单列 |
| pd delete-account.md | 6007 | 111197478dec | 删账户移除关联凭据 204+x-pd-environment；=r1003A"删配置≠撤授权须走账户删除"的具体实例，近重复不落 |

## 判重表（双键）

| 候选点 | 既有锚点 | 判定 |
|---|---|---|
| MCP 双 URL 作用域+ap_set_project_context+MCP Tool 只 project URL | 全库 0 命中（ed639 管凭据非 URL 作用域） | 新，落地 mcp |
| 工具四级组+平台天花板项目不能重开 | 全库 0 命中（白名单理念偏好有，具体分层+天花板无） | 新，落地 si |
| LOG_SIZE_EXCEEDED 原量计费+降 slice 不买 headroom+input/output 两套 | 全库 0 命中（mts132 n8n 机制不同，cc r1002A 管资源预算非日志计费） | 新，落地 cc |
| retention 项目级覆盖区间钳位+null 回退+动态重钳 | release205 耦合约束（重叠~40%），项目级覆盖机制增量>40% | 增量合并，落地 ei |
| paused≤retention 耦合 | release-maintain205 | 纯重复，不落 |
| sync webhook 500/408 | debug-loop205 | 纯重复，不落 |
| 凭据永不返回/ap_setup_guide | ed639 | 纯重复，不落 |
| redirect 丢 Authorization | av319-322 | 覆盖（http→https 增量薄），不单列 |
| Store 512KB jsonb | cc r1002A | 覆盖，不落 |
| delete-account 移除凭据 | r1003A 删配置≠撤授权 | 近重复，不落 |
| ap chat NL 建流 | 产品描述薄 | 无独点，不落 |

## 落地点（4 点，4 文件）

| # | 文件 | 独有点 | 提升层 |
|---|---|---|---|
| 1 | mcp-builder 1.31.0 | MCP 双 URL 作用域：/mcp/platform 跨项目+ap_set_project_context 选项目 vs /mcp 单项目钉死；MCP Tool 触发器 flow 只在 project URL 暴露为工具；每次调用项目级角色 | 工具/工作流 |
| 2 | si-safety-governance 3.42.0 | 工具四级组（View 恒开/Edit/Publish-run/Delete）按破坏性分层+平台天花板（项目不能重开平台已关工具，上层 deny 恒赢）+piece sets 第三层 | 工具/治理 |
| 3 | wb-context-compressor 3.965.0 | LOG_SIZE_EXCEEDED 按 offload 前原量计费（卸载不減账）+降 slice 阈值不买 headroom 只有升 max log size+input 截断 2KB placeholder 运行时全量 vs output 切片 32KB offload+re-hydrate 两套机制 | 工具/工作流 |
| 4 | ei-reliability 2.42.0 | retention 项目级覆盖 executionDataRetentionDays 须落 [paused-timeout, instance-retention] 区间+null 回退 instance+变量变更后清理时动态重钳（retention 漂移查变量变更史） | 工作流/工具 |

## 套件核查

ponytail 1.100.0 / mts 1.149.0 / cc 3.965.0（本轮日志原量计费增量升级）；mcp/si/ei 非三核心。

## 清理

C1003-* 临时文件跑完即删；保留抓取工具与留痕/技能产物。
