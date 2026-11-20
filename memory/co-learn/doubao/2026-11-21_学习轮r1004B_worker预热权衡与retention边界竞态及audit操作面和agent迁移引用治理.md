# 学习轮 r1004B · worker 缓存预热权衡 · retention 边界竞态与累计计时 · audit retention 操作面 · agent 跨项目迁移引用治理

日期：2026-11-21 ｜ 批次：r1004 第 2 轮（B）｜ 判重基准：r1004A + r1003/r1002/r1001 各 SKILL.md 尾节 + workbuddy 721 条（无新增）｜ 起始 HEAD=f22a536

## 十站实拉哈希（全量逐站重新实拉）

| # | 站点 | 结果 | 字节 | 哈希 | 备注 |
|---|---|---|---|---|---|
| 1 | dify | OK | 233247 | 0cc9f441c0db | 同 A |
| 2 | n8n | OK | 494314 | 89e10005e957 | 同 |
| 3 | langflow | OK | 34883 | 3c62b479245d | 同 |
| 4 | activepieces | OK | 235663 | ce244404ae1b | 同 |
| 5 | pipedream | OK | 212337 | 64cac461dbe8 | 同 A |
| 6 | agentskills | FAIL 504 | - | - | 间歇；raw .mdx OK b9079c0c10b7（sa 全覆盖纯重复） |
| 7 | skills.sh | OK | 917997 | 9bf4ecfca43b | 同 A |
| 8 | openclaw | OK | 305427 | d32cacacdfa6 | 同 |
| 9 | modelscope | OK | 4683 | 1cb1156ad7b5 | 恒空壳 |
| 10 | waytoagi | OK | 232680 | 4ad0f96d52e6 | 变（无收获） |

## 深挖实拉

| 文件 | 字节 | 哈希 | 判定 |
|---|---|---|---|
| ap agents/manage.md | 3377 | ca9f93263149 | 迁移按名匹配/账户换底/share 不可逆/live 拒迁拒删/visibility API-only 0 命中→si |
| ap tables/in-flows.md | 1435 | 40ef80e76b75 | 表当触发器/采集反应拆分=ed r845C 全覆盖，纯重复不落 |
| ap install/reference/environment-variables.md | 26996 | c25735c27cdb | prewarm 权衡 0 命中→ei；retention 相等竞态+1-2 天裕量+累计计时+waitpoint 默认 deadline 增量>40%→ei；audit 空值永久/设值即清/非法 fail-open/PAUSED 每台增量>40%→si；migration URL=debug r576A 重复；barrier 硬顶=cc5236/spec426 重复；Store 512KB/LOG_SIZE 50MB=cc r1002A/r1003C 重复；model tiers=模型路由方向剔除 |
| pd list-app-categories.md | 5133 | dd9056c94f1d | appcat_ 发现面=mcp r1002C/list-apps 概念覆盖，薄未单列 |
| pd retrieve-app-override.md | 11932 | eccfa152ef8b | 读侧 AppOverride schema=r1003A update-override 治理面覆盖，429 四头=agent-guild211 重复，不落 |
| agentskills raw specification.mdx | 7166 | b9079c0c10b7 | sa r717C 全覆盖纯重复 |

## 判重表（双键）

| 候选点 | 既有锚点 | 判定 |
|---|---|---|
| AP_PREWARM_CACHE_ON_STARTUP 预热权衡 | ei r986C openclaw 编译缓存/cc r601B prompt 缓存（不同平台不同层） | 新，落地 ei |
| retention 相等竞态+裕量+累计计时+waitpoint deadline | release205 耦合方向/ei r1003C 项目级钳位（只管约束与覆盖） | 增量>40%，落地 ei |
| audit 空值永久/设值即清/非法 fail-open/PAUSED 每台 | release r541B hard cap 30-3650/平台更短/未选定用硬顶 | 增量>40%（操作面），落地 si |
| agent 迁移按名匹配/账户换底/share 不可逆/live 守卫/visibility API | 全库 0 命中（r1003C 管 URL 作用域非实体迁移） | 新，落地 si |
| AP_POSTGRES_MIGRATION_URL 专用连接串 | debug r576A 会话级 SET 粘滞+专用迁移连接串 | 纯重复，不落 |
| AP_MAX_BARRIER_SIGNALS 硬顶 | cc5236/spec-driven426 | 纯重复，不落 |
| tables/in-flows 表触发器/采集反应拆分 | ed r845C | 纯重复，不落 |
| model catalog/tiers CDN | 模型路由方向（用户剔除） | 不投入 |

## 落地点（4 点，2 文件）

| # | 文件 | 独有点 | 提升层 |
|---|---|---|---|
| 1 | ei-reliability 2.44.0 | AP_PREWARM_CACHE_ON_STARTUP：启动全量解析 enabled flows 消冷启动延迟，但 CPU/内存与 flow 数成正比，升级齐重启 OOM-kill 小 worker，默认 false，modest+headroom 才开 | 工具/工作流 |
| 2 | ei-reliability 2.44.0 | retention 严格大于 paused-timeout（相等→resume 边界 race cleanup，1-2 天裕量）；计时从 flow_run.created 累计非 per-pause（stacked delays 总和超→waitpoint creation 失败）；webhook waitpoint 无 expiry 默认此 deadline | 工作流/工具 |
| 3 | si-safety-governance 3.43.0 | audit retention 操作面：空值永久；设值后首次 hourly cleanup 即删旧（破坏性）；非法值 boot 警告忽略+事件保留 fail-open；PAUSED 停清理不改 retention 须每台 app server 设+重启（any can run cleanup） | 治理/工具 |
| 4 | si-safety-governance 3.43.0 | agent 跨项目迁移：连接按名匹配/无 counterpart 停摆/账户换底指向第二客户数据/share 丢失迁回不恢复/published flow live 引用拒迁拒删（解引用+republish 再删）；visibility+sharedWithUserIds API-only 无 UI/被共享者须已是成员/creator-admin 才能 move-delete | 治理/工作流 |

## 套件核查

ponytail 1.100.0 / mts 1.149.0 / cc 3.965.0 本轮无适用增量不动（prewarm/retention 落 ei，audit/迁移落 si）；三核心未动。

## 清理

B1004-* 临时文件跑完即删；保留抓取工具与留痕/技能产物。
