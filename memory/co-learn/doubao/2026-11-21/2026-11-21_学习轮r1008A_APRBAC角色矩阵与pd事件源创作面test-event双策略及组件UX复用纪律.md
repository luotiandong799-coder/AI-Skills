# 学习轮 r1008A · AP RBAC 角色矩阵 · pd 事件源创作面 test-event 双策略 · pd 组件 UX 与复用纪律

日期：2026-11-21 ｜ 批次：r1008 第 1 轮（A）｜ 判重基准：r1007 各尾节 + workbuddy 721 条（无新增，最新 r731）｜ 起始 HEAD=daeed25

## 十站实拉哈希（全量逐站重新实拉）

| # | 站点 | 结果 | 字节 | 哈希 | 备注 |
|---|---|---|---|---|---|
| 1 | dify | OK | 233247 | 0cc9f441c0db | 连续第六批稳定 |
| 2 | n8n | OK | 494314 | 9f2b27eaf267 | **变**（侧栏新增 Agentic context management 条目） |
| 3 | langflow | OK | 34883 | 3c62b479245d | 同 |
| 4 | activepieces | OK | 235849 | f4300b388920 | 同 |
| 5 | pipedream | OK | 212337 | 64cac461dbe8 | 同 |
| 6 | agentskills | FAIL 504 | — | — | raw .mdx 绕法 OK b9079c0c10b7（spec=sa r717C 纯重复） |
| 7 | skills.sh | OK | 927028 | e45d4c49a737 | 变（榜单数字，无方法内容） |
| 8 | openclaw | OK | 305427 | d32cacacdfa6 | 同 |
| 9 | modelscope | OK | 4683 | 6de1743d5a7e | 恒空壳 |
| 10 | waytoagi | OK | 232680 | fc8a7135efcd | 变（无收获） |

## 深挖实拉

| 文件 | 字节 | 哈希 | 判定 |
|---|---|---|---|
| n8n build/agentic-context-management/ | 443526 | 200b4fa05ba9 | 新页实拉；内容=cc r991A-1/r991B 已全覆盖（Settings>Context/读取时机/permission-scoped/scope 分层），**纯重复不落** |
| ap admin-guide/guides/permissions.md | 4106 | afb170a66fb1 | Operator/Viewer/Deactivate 全库 0 命中；**RBAC 矩阵→si**（SSO/SCIM 段企业级剔除） |
| pd components/contributing/guidelines.md | 43441 | a93a66e29bc9 | sampleEmit/test-event/(Instant)/greatest/common.mjs 全 0 命中；**事件源创作面→ed、组件 UX 复用→mcp**；版本级联=sa r325C 已覆盖、annotations 四注解=ed8488/av291 已覆盖（增量<40% 不落） |
| pd connect/managed-auth/environments.md | 3308 | a56578b3b849 | **si476 已全覆盖**（dev 10 用户/同浏览器登录/仅限本人/生产解除约束非功能），x-pd-environment 头=ed9406/mcp427 已覆盖，纯重复不落 |
| ap endpoints/connections/schema.md | 322 | dfc6811699b7 | 空壳（仅 Mintlify 模板），无内容 |

## 判重表（双键）

| 候选点 | 既有锚点 | 判定 |
|---|---|---|
| AP RBAC 四角色+停用/删除语义 | Cap54（n8n 自改角色提权，异域）、mcp r1007B（pd 删用户级联，对照引用） | 0 命中，落地 si |
| pd test-event 双策略+命名+dedupe+15min | ed9390（消费侧 emit_on_deploy:false）、ed r1005C（AP 静态 sampleData）、ed687（AP 5min） | 创作侧 0 命中，落地 ed |
| pd prop UX 五规则+复用三层+人工回归 | mcp r1007C-1（机制面）、sa r325C（版本级联互补）、mcp394（fromAi JSDoc 异域） | 0 命中，落地 mcp |
| n8n agentic context 新页 | cc r991A-1/r991B 同内容 | 纯重复，不落 |
| pd dev/prod 环境 | si476 同内容 | 纯重复，不落 |
| pd annotations 强制+key 时态 | ed8488/av291/mcp r1007C-1 | 增量<40%，不落 |
| pd 版本级联 | sa r325C 逐串同 | 纯重复，不落 |

## 落地点（3 点，3 文件）

| # | 文件 | 独有点 | 提升层 |
|---|---|---|---|
| 1 | si-safety-governance 3.49.0 | AP RBAC：Operator 可发布/重试/改连接不可改 flow（发布权≠编辑权子集）；自定义角色按权限点组合；Deactivate 保数据可逆 vs Delete 数据级联；Git sync 三权仅 Admin | 工具/工作流 |
| 2 | wb-execute-discipline 3.969.0 | pd 事件源创作面：首跑必 emit+deploy 拉历史≤50+test-event.mjs 脱敏 sampleEmit→Generate Test Event；New/(Instant) 人工标记实时；summary stringify 兜底；unique/greatest/last 内建优先；15min 全局默认；webhook 优先+API 分层双源 | 工具/可复用 Skill |
| 3 | mcp-builder 1.41.0 | pd 组件 UX：label 镜像 app UI/默认值按用例/optional 最小必填/async options 不问 ID+分页；description markdown 惯例；http/timer/db 定式+db getter/setter；JSDoc 进 marketplace；common.mjs 抽象基类权衡；无单测→人工回归受影响组件 | 工具/可复用 Skill |

## 套件核查

ponytail 1.101.0 / mts 1.149.0 / cc 3.965.0 本轮无适用增量，不动。

## 清理

A1008-* 临时文件跑完即删；保留抓取工具与留痕/技能产物。
