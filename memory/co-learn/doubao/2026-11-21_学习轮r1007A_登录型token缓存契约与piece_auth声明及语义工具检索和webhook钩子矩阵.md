# 学习轮 r1007A · 登录型 API token 缓存契约 · piece auth 声明与连接标识 · 语义工具检索服务契约 · aiMetadata/audience 增量 · webhook 侧钩子矩阵

日期：2026-11-21 ｜ 批次：r1007 第 1 轮（A）｜ 判重基准：r1006 各 SKILL.md 尾节 + workbuddy 721 条（无新增，最新 r731）｜ 起始 HEAD=44b2875（ahead 1037）

## 十站实拉哈希（全量逐站）

| # | 站点 | 结果 | 字节 | 哈希 | 备注 |
|---|---|---|---|---|---|
| 1 | dify | OK | 233247 | 0cc9f441c0db | 连续第五批稳定 |
| 2 | n8n | OK | 494314 | 89e10005e957 | 同 |
| 3 | langflow | OK | 34883 | 3c62b479245d | 同 |
| 4 | activepieces | OK | 235849 | f4300b388920 | 同 |
| 5 | pipedream | OK | 212337 | 64cac461dbe8 | 同 |
| 6 | agentskills | FAIL 504 | — | — | raw .mdx 绕法 OK b9079c0c10b7（7166B，spec=sa r717C 纯重复） |
| 7 | skills.sh | OK | 924657 | d3cd5595a1e5 | 哈希变（榜单计数 1,486,811 与排名数字更新，无方法内容，判无收获） |
| 8 | openclaw | OK | 305427 | d32cacacdfa6 | 同 |
| 9 | modelscope | OK | 4683 | d492a097ec7a | 恒空壳 |
| 10 | waytoagi | OK | 232680 | d7be5d64ef59 | 变（无收获） |

## 深挖实拉

| 文件 | 字节 | 哈希 | 判定 |
|---|---|---|---|
| ap build-pieces/piece-reference/authentication.md | 7555 | cb97634c1e05 | refresh.generate/defaultExpiresIn/getConnectionIdentifier 全库 0 命中；**token 缓存契约→ei、auth 声明+标识契约→mcp** |
| ap mcp/tool-search.md | 4159 | f7b5b1e4fd1d | cc86 管 RAG abstain、ci r955A-3 管降级显式失败、cc r576A 管 audience 概念；**mode 恒回显+connected 标志+pgvector 顺序+live flag 增量>40%→mcp** |
| ap mcp/tools.md | 30562 | 66ddbeea0faa | **与 r1004A 同源同哈希，读改分离/校验两面/链式解析/label≠value/模式限定参数全部已覆盖，纯重复不落** |
| ap flows/flow-approvals.md | 2645 | 8a531347ff8b | **Enterprise/Cloud（Environments plan）前置，企业级按四象限拒收**；核心门=ed980 已覆盖 |
| pd connect/components/actions.md | 20545 | 8b6fe5adf5dc | configure 累积态/reloadProps/dyp_=mcp374 r994A、actions.run/authProvisionId=ed r1000A、错误签名=ed r1000B 已覆盖，重叠>60% 增量<40%，不落 |
| ap build-pieces/piece-reference/ai-metadata.md | 4450 | 985f4cb9a398 | cc r576A 管 changelog 三概念；**发现过滤≠权限+idempotent 仅声明+消歧句喂索引+四原则增量>40%→mcp** |
| ap build-pieces/piece-reference/triggers/overview.md | 5764 | 7c5b5b67817b | polling 四态矩阵=ed r1005B；**webhook 侧必跑双钩子+失败不对称+patch/minor inputs 规则增量>40%→ed** |

## 判重表（双键）

| 候选点 | 既有锚点 | 判定 |
|---|---|---|
| 登录型 token 服务端缓存 | 0 命中（OIDC 命中均异域） | 新，落地 ei |
| auth 声明+连接标识 | ed639（凭据永不返回，不同轴）、av255（验收前移同族引用） | 新，落地 mcp |
| 语义工具检索契约 | cc86 abstain、ci r955A-3、cc r576A | 增量>40% 合并，落地 mcp |
| aiMetadata/audience 完整契约 | cc r576A（changelog 版） | 增量>40% 合并，落地 mcp |
| webhook 钩子矩阵 | ed r1005B（polling 侧）、rm r1006C（flow 级） | 增量>40% 合并，落地 ed |
| mcp/tools.md 全部 | mcp r1004A 同哈希 | 纯重复，不落 |
| pd configure 协议 | mcp374/ed r1000A/B | 纯重复，不落 |
| flow-approvals | ed980 + EE 前置 | 企业级拒收 |

## 落地点（5 点，3 文件）

| # | 文件 | 独有点 | 提升层 |
|---|---|---|---|
| 1 | ei-reliability 2.47.0 | 登录换 token 型 API 服务端缓存契约：每 action 前登录=自造 429；refresh.generate 缓存注入 access_token；续期窗到期前 15min 钳到半寿命；defaultExpiresIn 3300；opt-in 不破坏存量；generate 收扁平 auth 非包装 | 工具/工作流 |
| 2 | mcp-builder 1.38.0 | piece auth 声明契约：auth 参数类型推断/同类型唯一/validate {valid,error}；getConnectionIdentifier best-effort 永不抛可 undefined/OIDC claims 自动派生/仅自定义才加 | 工具/可复用 Skill |
| 3 | mcp-builder 1.38.0 | 语义工具检索服务契约：三段工作流+connected 标志/阈值丢弃不硬凑空结果真信号/mode 恒回显（降质续服 vs 显式失败两形态）/live flag 关则不注册/pgvector 先于迁移否则索引静默跳过 | 工具/工作流 |
| 4 | mcp-builder 1.38.0 | aiMetadata/audience 增量：发现过滤≠权限不拦执行/idempotent 仅声明不控制重试/description 喂检索索引消歧句决定命中/原子优于复合四原则/trigger 无 audience | 工具/可复用 Skill |
| 5 | wb-execute-discipline 3.968.0 | webhook 侧钩子矩阵：重发布必跑双钩子（vs polling 未变不跑）/注册注销需求选 webhook 型/onDisable 失败忽略 onEnable 失败拦发布（清理容错建立严格）/patch 保 inputs minor-major 重置/发布值决定 isRepublish/升级不清 store | 工具/工作流 |

## 套件核查

ponytail 1.101.0 / mts 1.149.0 / cc 3.965.0 本轮无适用增量，不动。

## 清理

A1007-* 临时文件跑完即删；保留抓取工具与留痕/技能产物。
