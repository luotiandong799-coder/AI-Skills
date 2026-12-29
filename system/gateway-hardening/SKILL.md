---
name: gateway-hardening
display_name: 网关与本地服务加固
version: 1.18.43
agent_created: true
module: SI
modules: SI
description: 加固自建/自托管 AI 网关、文档服务与本地 API：最小暴露面、限流边界、硬体积上限、哈希存令牌与安全 Cookie/CSP/HSTS。适用：部署对外/本地 API 服务做安全评审或排截断/代理 IP 误判。不适用：本地技能文件审计（转 skills-security-check）。
---
# 网关与本地服务加固
**一句话结论：加固不是"多开几个开关"，而是先把暴露面收到"只有必要方能到"，再承认自带限流只防猜不防量、体积上限必须硬失败、令牌只在哈希与安全 cookie 里。**
## r1389B-1 · 暴露面先收窄：默认不必公开可达，只对三方可达
- **来源**：Pipedream《Security Hardening》（pipedream.com/docs/conduit/deploy/hardening，176,820 B，2026-12-17 r1389B 实拉；命中 `Nothing in Conduit requires public reachability` / `reachable by exactly three parties … browsers, their AI clients, and (if used) the identity provider` / `only the user's browser needs to reach the provider` / `set CONDUIT_TRUSTED_PROXIES so audit records and per-IP limits attribute requests to real clients`）。
- **★内部工具的正确默认是私网/VPN**：服务只需被三类主体访问——用户的浏览器、他们的 AI 客户端、（若用）推 SCIM 的身份提供商；公开可达是例外不是前提。
- **★身份登录不要求整站公网**：OIDC 是浏览器跳转，只要用户浏览器能到 IdP 即可，服务本身留在私网。
- **★前置代理必须声明可信代理**：否则审计记录与按 IP 限流会把所有人算成代理那一个 IP——**日志"全是一个 IP"先查这条**，不是先查攻击。
- **判据**：把服务挂公网只为"方便测试" ⇒ 暴露面从 3 方变成全网。**提升层**：工作流（部署前暴露面清单）。
## r1389B-2 · 自带限流只管"猜/灌/探"，认证后的工具调用不设吞吐配额
- **来源**：同上（命中 `Every surface where an unauthenticated caller could guess, flood, or probe is throttled per client IP` / `Password failures are counted per account and per IP` / `on the PostgreSQL tier those counters are shared across replicas` / `the other limiters are per-replica by design (≈N× …)` / `Conduit does not impose sustained throughput quotas on authenticated tool calls` / `rate_limited reason in the auth-failure metrics`）。
- **★限流对象是"未认证可猜面"**：登录与 IdP 重定向、全部 OAuth 端点（注册/授权/同意/令牌/设备批准）、失败的 MCP 认证、失败的 SCIM 认证、CSP 违规上报、CLI 下载；有效流量不受影响。
- **★计数作用域要分清**：密码失败按"账号+IP"计；认证失败计数在 PG 档**跨副本共享**（跑 N 个副本不会把猜解速率放大 N 倍），其他限流器按副本各算（集群上限≈N×）。
- **★别给 agent 加吞吐配额**：认证后的工具调用不做持续速率限制——合法的 agent 突发是业务不是滥用，量级型限制（RPS、地理规则）应放边缘；被限流的调用以 `rate_limited` 原因进失败指标，便于区分"猜解"与"业务高峰"。
- **判据**：高峰期限流误伤 agent ⇒ 是把"量"错当"猜"。**提升层**：工作流（限流分层：边缘管量、网关管猜）。

## r1389B-3 · 体积上限硬失败：预认证 1 MiB、认证面 10 MiB，超限是错误不是截断
- **来源**：同上（命中 `Requests on pre-authentication surfaces are capped at 1 MiB` / `Requests on authenticated surfaces … are capped at 10 MiB` / `Responses from upstreams … are capped when read` / `A body over its cap is an error, never a truncation — a short read cannot pass for a complete one anywhere in the gateway`）。
- **★两个档位**：未认证面 1 MiB；已认证面（MCP 端点、API、SCIM）10 MiB；上游响应在读取时封顶。
- **★超限必须报错**：截断会让"半个响应"冒充完整响应，下游无法分辨——这与"读取超时/分页"是两种语义，不能混用。
- **判据**：下游偶发"数据少一段"却无报错 ⇒ 查是否被静默截断。**提升层**：工具（网关默认值）／工作流（大响应的分页而非截断）。

## r1389B-4 · 令牌与浏览器面：只存哈希、只在安全 cookie、只信精确源
- **来源**：同上（命中 `HttpOnly, Secure, host-only cookie` / `no session token ever appears in a response body` / `256-bit random value stored only as a one-way hash` / `MCP tokens are additionally audience-bound` / `X-Content-Type-Options: nosniff, X-Frame-Options: DENY, and X-Robots-Tag: noindex` / `require the exact Conduit origin; sibling subdomains and merely CORS-allowed origins are not trusted` / `host-only: … does not request browser preload`）。
- **★会话只在 cookie 里**：HttpOnly+Secure+host-only，令牌绝不出现在响应体（防脚本、HAR、代理日志）。
- **★所有 bearer 都是 256-bit 随机且只存单向哈希**；MCP 令牌额外绑 audience（换服务即无效）；静态密钥（连接器凭据、客户端密钥、提供商 key）加密存、API 只写不读。
- **★浏览器面四条头必发**：`nosniff`、`X-Frame-Options: DENY`、`X-Robots-Tag: noindex`（私有网关不该被索引）、CSP 绑自有资产（外部源逐指令列举，图片是唯一例外）；CSP 违规上报要**丢弃无关报告**（浏览器扩展注入的、以及不在 base URL 内的——未认证端点谁都能投）。
- **★cookie 认证的 GET 只信精确 origin**：兄弟子域与"仅 CORS 允许"的源都不算；HSTS 只对本 host、不预加载。
- **判据**：把"同公司子域"当可信源 ⇒ 一个子域被控即全站被读。**提升层**：工具（安全默认头与 cookie 属性）／可复用 Skill（评审清单）。

## r1389C-1 · 出站走"单客户端 + DNS 后判定"：私网/回环/特殊地址一律拒、不跟随重定向
- **来源**：Pipedream《Network Access》（pipedream.com/docs/conduit/deploy/network，212,841 B，2026-12-17 r1389C 实拉；命中 `goes through a single hardened client` / `checked after DNS resolution` / `never follows redirects` / `requires https` / `a reply over the cap is refused rather than truncated`）。
- **★出站收敛到一个客户端**：所有 HTTP 出站（固定主机与管理员配置的）都过同一客户端，规则只在一处维护。
- **★私网判定在 DNS 之后**：拒绝私网、回环、链路本地与其他特殊用途地址——**按解析结果判**，所以"域名解析到内网"同样被拦；NAT64（`64:ff9b::/96`）与 6to4（`2002::/16`）要取出它承载的 IPv4 再判，local-use NAT64 / IPv4-compatible / IPv4-translated / Teredo 无论带什么 IPv4 都拒。
- **★另三条固定纪律**：不跟随重定向、必须 https、响应超上限直接拒收（不截断）。
- **判据**：内网服务偶发被拦、报 `blocked: connection to special-use address …` ⇒ 这是 SSRF 防护在起作用，不是 bug。**提升层**：工具（出站客户端默认值）。

## r1389C-2 · 私网放行是"精确主机名例外"，不是可调模式：非法即拒启动、改了要重启
- **来源**：同上（命中 `CONDUIT_SAFEHTTP_ALLOWED_PRIVATE_HOSTS lists exact hostnames` / `Hostnames only. No URLs, ports, IP addresses, CIDR ranges, or wildcards` / `an invalid entry refuses to boot rather than silently weakening the protection` / `Subdomains are not covered` / `Read at boot` / `CONDUIT_SAFEHTTP_ALLOW_LOCALHOST is for development only`）。
- **★白名单只收主机名**：不许 URL、端口、IP、CIDR、通配；**匹配精确、子域不自动覆盖**（要逐个列）。
- **★非法条目拒绝启动**：宁可起不来，也不静默放宽——这是"配置错误必须响亮"的典型实现。
- **★放行不等于降级**：仍必须 https 且证书须匹配该主机名（保留公网 DNS 名的私有端点天然满足）。
- **★启动时读取**：改环境变量后必须重启容器；"重新保存连接器"不够。`ALLOW_LOCALHOST` 只用于开发（允许 http 到回环），生产永不开。
- **判据**：放行后仍 404/证书错 ⇒ 查 https 与证书是否匹配该主机名，别去关校验。**提升层**：工作流（私网访问的申请与重启）。

## r1389C-3 · 出站面要能枚举：固定主机 + 按功能触发；豁免必须逐项说明理由
- **来源**：同上（命中 `Conduit needs no inbound access beyond the port it listens on` / `no phone-home, license check, or update poll` / `Each is contacted only when the feature next to it is in use` / `Three exemptions bypass this client` / `They are tenant-supplied, so they are not exempt`）。
- **★能回答"它到底连谁"**：固定主机清单（各自用途 + 何时被联系）+ 管理员配置的主机（IdP、上游 MCP、OpenAPI/GraphQL、SMTP、遥测导出器、OAuth 客户端元数据）；不用该功能就永不解析该主机。
- **★没有回连家**：无 phone-home、无 license check、无 update poll——出站面越小越可审计。
- **★豁免要写清边界与理由**：SMTP 直连（非 HTTP）、实例级 OTLP collector（通常在内网私地址）、AWS SDK 固定端点；而**租户自供的 OTLP 端点不豁免**，照样过加固客户端——"谁能配这个地址"决定要不要加固。
- **判据**：出口过滤配不出来 ⇒ 说明出站面没被枚举过。**提升层**：工作流（出站清单）／可复用 Skill（豁免审批表）。

## r1394C-1 · 重建沙箱是"删数据"动作：远端工作区被删后按本地重播种，--force 也不绕所有权检查
- **来源**：docs.openclaw.ai/cli/sandbox（270,917 B，2026-12-17 r1394C 独立重拉；逐串命中 `For ssh and OpenShell remote, recreate matters more than with Docker: the remote workspace becomes the source of truth after the initial seed, recreate deletes that remote workspace for the selected scope, and the next run reseeds it from the current local workspace` / `Recreation requires exclusive offline ownership of the selected state directory` / `If its Gateway is running, the command refuses before inspecting or removing runtimes` / `--force does not bypass this ownership check` / `Pass exactly one of --all, --session, or --agent` / `If you do not know the exact scope, keep the registry intact; do not guess a key, broaden to --all, or rewrite its recorded target to bypass validation` / `An unrelated runtime on another Podman connection or an unavailable backend does not block --session or --agent`）。
- **★recreate 在 ssh / OpenShell 远端上是破坏性操作**：首次播种后**远端工作区才是真相**；recreate 会**删掉该作用域的远端工作区**，下一次运行再从当前本地工作区重新播种——远端做过的工作直接丢。
- **★`--force` 只跳过确认，不跳所有权**：必须独占离线持有状态目录；**Gateway 还在跑就直接拒绝**（连检查都不做）。正确顺序是：由服务所有者停掉 Gateway → 等所有权释放 → 再跑。
- **★作用域必须三选一且不许猜**：`--all` / `--session <精确 key>` / `--agent <id>`（后者含 `agent:<id>:*` 子会话）。不知道确切 scope 时**保持注册表不动**，别猜 key、别扩到 `--all`、别改记录的 target 去绕过校验。
- **★列不出不等于坏**：`sandbox list` 不带作用域时，若记录里的 Podman 目标连接已变，列表本身会 fail；先用精确 scope key + `--session` 单独处理。
- **判据**：agent 在远端沙箱里跑过东西（生成文件、装包、改配置）后要"重建环境"，先确认远端有没有需要带回的产物，再决定是否 recreate。
- **提升层**：安全（破坏性操作边界）+ 工具（CLI 语义）。

## r1394C-2 · 审批三档 + 宿主策略才是最终真相：保存用快照哈希 CAS（全文见 references/knowledge-base.md）
## r1397A-1 · 声明式权限不等于生效：RBAC 表在、API 照样 200（全文见 references/knowledge-base.md）
## r1397A-2 · 审计与变更同一事务：事件写不进就回滚；删资源不删事件，排除清单只改未来（全文见 references/knowledge-base.md）
## r1398A-1 · 请求级参数覆盖默认全开：UI 上的"API"标记只是生成示例（全文见 references/knowledge-base.md）
## r1399A-3 · 接自有系统＝能力被静默砍掉六项；挂起动作被新消息作废（全文见 references/knowledge-base.md）
## r1400A-1 · MCP 接入两形态：挂人的窗口 vs 自起无窗口（全文见 references/knowledge-base.md）
## r1402A-1 · trace 上下文按"请求"绑定而不是按"连接"：长连接上每帧自带（全文见 references/knowledge-base.md）
## §r1403C-2 · 工具结果配对的三种结局：移动、丢弃、补合成错误（全文见 references/knowledge-base.md）
## r1404A-2 · 失败告警的三层解析与事件归并：恢复只在成功完成时成立，跳过与投递未知都不算（全文见 references/knowledge-base.md）
## r1405A-2 · 打包边界是硬约束：只准常规文件、限大小层数条目、确定性产物拒覆盖（全文见 references/knowledge-base.md）
## r1405C-3 身份文件导入的三道硬边界（全文见 references/knowledge-base.md）
## r1406A-2 归档的环境证明闸：拿不到"环境已消失"的证据就不许归档（全文见 references/knowledge-base.md）
## r1406C-3 诊断输出的三态：能证明、不能证明、以及"不可测但为 false"（全文见 references/knowledge-base.md）
## r1502C-2 · 审计台账的四条工程硬约束：只存元数据、键控假名只算相关性（全文见 references/knowledge-base.md）
## r1507B-1 · 隔离优先于密度：并发度就是隔离开关，调高并发等于把"单任务故障域"换成"共（全文见 references/knowledge-base.md）
## r1508A-3 · MCP 工具在沙箱里要过第二道门：服务器加载成功 ≠ 工具到了模型手里（全文见 references/knowledge-base.md）
## r1509A-3 · 改文件的工作区边界是五层叠加，任何一层单独清掉都不算解开（全文见 references/knowledge-base.md）
## r1509B-3 · 会话短链只认 UUID 前缀：slug 是装饰，歧义只给十个候选、绝不自选（全文见 references/knowledge-base.md）
## r1509C-2 · 安装闸要写成"JSON 契约 + 三态决定"，且默认失败关闭（全文见 references/knowledge-base.md）
## r1512A-3 · 多目录挂载的覆盖顺序与生效时机：同目标后写覆盖前写、浏览器容器单独一套（全文见 references/knowledge-base.md）
## r1514C-1 · 启动期"限制未就绪"要拒绝并让调用方重试，不许先跑（全文见 references/knowledge-base.md）
## r1514C-2 · 重试边界按"副作用是否已发生"切：工具已启动就不许换模型重跑（全文见 references/knowledge-base.md）
## r1514C-3 · 短期凭据绑定签发者生命周期，不只靠 TTL（全文见 references/knowledge-base.md）
## r1517B-2 · 解释器的启动期变量与选项是审批盲区：`BASH_ENV`/`ENV` 经（全文见 references/knowledge-base.md）
## r1519C-3 · 护栏按"检查点 × 响应"两维配：模型类检查只能拦或送审，不能定点遮盖（全文见 references/knowledge-base.md）
## r1520B-1 · 审批要分作用域：一次 / 整会话 / 带理由拒绝（全文见 references/knowledge-base.md）
## r1521C-1 · 隔离只挡"禁止的动作"，挡不住"可写的共享面"——agent（全文见 references/knowledge-base.md）
## r1521C-2 · "未列出链接"不是访问控制：标题即 URL、DNS（全文见 references/knowledge-base.md）
## r1524C-3 · 降级要分级：404/405/501 记下来别再试（全文见 references/knowledge-base.md）
## r1527A-3 · 热重载的生效边界：先校验后应用、失败保留旧运行时、重载期 webhook（全文见 references/knowledge-base.md）
## r1527C-3 · 重试预算要和后备预算切一刀：半个超时就停止重试（全文见 references/knowledge-base.md）
## r1529C-3 · 对外动作要能被对端"认出来并拦住"：可归因标记、按范围放行的唯一出口（全文见 references/knowledge-base.md）
## r1531C-1 · 协议演进三件套：版本范围不可降级、未知帧原样保留、生成物不进仓库（全文见 references/knowledge-base.md）
## r1533B-3 · "选了某个人"不是"他批准了"：参与者身份只借权限、不借意愿（全文见 references/knowledge-base.md）
## r1536B-1 · 会话权限模式管的是"文件面"，管不住"命令能碰到什么（全文见 references/knowledge-base.md）
## r1537B-3 · 跨会话来的话是"数据"不是"指令"：发送权限、被代表权（全文见 references/knowledge-base.md）
## r1538A-1 · 重试的判据不是"失败了就重试"，而是"这一步重放会不会多出一次副作用（全文见 references/knowledge-base.md）
## r1539C-3 · 环境门禁查的是宿主，跑的是容器：沙箱里还会缺二进制、拿不到注入的密钥（全文见 references/knowledge-base.md）
## r1540B-3 · 三个健康端点各证一件事：进程活着不代表能接活，"能发不能收"是独立故障（全文见 references/knowledge-base.md）
## r1541A-1 · 钩子的选择是"具名白名单"，加第一个具名条目会把原来宽泛发现收窄（全文见 references/knowledge-base.md）
## r1541B-1 · 钩子"能跑"要三态全真：资格、启用、加载；CLI 只证前两态（全文见 references/knowledge-base.md）
## r1541C-1 · 日志文件本身不脱敏：脱敏只在"日志离开文件"那一刻发生；排查慢回复看三类行（全文见 references/knowledge-base.md）
## r1541C-3 · 支持包/诊断包的边界是"删身份、留形状"：聊天文本、提示、工具输出、ID（全文见 references/knowledge-base.md）
## r1547C-3 · 沙箱的三轴与两个坑：/new 不换容器、撤权不杀共享容器（全文见 references/knowledge-base.md）
## §r1566C-2 · 崩溃重启＝退避序列＋五连败熔断＋健康一分钟清零；归属不可判定就停手（全文见 references/knowledge-base.md）
## r1567B-3 · 渠道健康三档：connected / recovering（两分钟宽限，仍可整体 ready）/ blocked（仅"必须人去修"）；断连时间记第一次并保留到恢复（全文见 `references/knowledge-base.md` §r1567B-3，本行仅留路由）
## §r1575A-3 · 本地页面与 Gateway 的信任边界：禁打自有端口、剥离身份头（全文见 references/knowledge-base.md）
## r1580B-4 网络特权选项：同意只是放行，告警不消（全文见 references/knowledge-base.md）
## r1581B-3 · 附件按“谁要读”过滤，正文照发并回失败说明；相对路径不得绕过发送者读权限（全文见 references/knowledge-base.md）
## r1582A-1 · 队头阻塞的破法：缺外部依赖的消息必须让位，乱序代价要写明（来源：docs.openclaw.ai/releases/2026.12.17.md（114,456 B / 10,644 词，2026-12-24 r1582A 一手实拉）；逐串命中 `Fixes readable Matrix messages getting stuck behind a message waiting for decryption keys` / `keeps the older message across restarts and may process it after newer ones when the keys arrive` / [#227420]；全文见 `references/knowledge-base.md` §r1582A-1，本行仅留路由）
## r1582C-4 · 身份保真四则：转发不继承 owner、批量不抹平发送者、广播只给有读权限者、群规则不压个人覆盖（来源：docs.openclaw.ai/releases/2026.12.9.md（251,756 B / 12,255 词，2026-12-24 r1582C 一手实拉）；逐串命中 `forwarded Android notifications cannot inherit human owner authority` / `inline widget prompts cannot execute operator commands` / `large inbound batches over 16 messages preserve linked sender roles` / `heartbeat broadcasts stay restricted to read-capable operators` / `IRC groups honor toolsBySender overrides instead of falling back to group rules` / [#210082] / [#210098] / [#210111]；全文见 `references/knowledge-base.md` §r1582C-4，本行仅留路由）
## r1583B-4 · 替代标识不得参与按类型设计的校验：没有手机号时的 sender ID 不能当手机号去比白名单（来源：docs.openclaw.ai/releases/2026.12.11（Messaging 段，WhatsApp 群 sender ID 条）；逐串命中 `Keeps WhatsApp group sender IDs when no phone number`／`without treating the ID as a phone number for allowlist checks`；全文见 references/knowledge-base.md §r1583B-4，本行仅留路由）
## r1584A-5 · 显式断开要终止“链式”后续调度：在飞的一次可完成，但不得再排下一次（来源：docs.openclaw.ai/releases/2026.12.8（Native Apps 段，iOS 断开后仍排后台刷新条）；逐串命中 `explicitly disconnect`／`chaining another`；全文见 references/knowledge-base.md §r1584A-5，本行仅留路由）
## r1585C-1 · 撤销的粒度必须与被授予的粒度一致：移设备不等于退成员，无发送者事件默认拒绝（全文见 references/knowledge-base.md）
