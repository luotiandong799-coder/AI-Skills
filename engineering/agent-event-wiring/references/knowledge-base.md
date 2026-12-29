# 知识库镜像 · Agent 事件接线

> **[kb-split-v2] 2026-12-26 两层索引改造**：原有 71 节 / 143163 B 正文已**逐字外置**到 `kb/` 下 3 个分片（单片 ≤60000 B，节不被切断），本文件只保留原始说明 + 分片索引。查法：先在本表定位片号 → `Grep` 该片 → 读 1 节。原文字未改、只换路径。

## 分片索引

| 片 | 文件 | 节数 | 字节 | 首节 | 末节 |
|---:|---|---:|---:|---|---|
| 1 | `kb/001.md` | 30 | 58,608 | r1344B-1 · 轮询 Agent 状态的循环是"缺事件"的设计信号：四宗罪与判定定义（ | r1511C-2 · 把"我不会"做成一个工具：兜底升级要带联系方式、要通知到人、要回告用户 |
| 2 | `kb/002.md` | 29 | 57,952 | r1512A-1 · 关掉一个能力时的状态语义：在跑的能跑完、排队的作废不补、定时的漏跑不补 | r1570B-3 · 回调是加速器不是事实源：签收不下发、幂等窗按 ID、上游会丢回调、限流 |
| 3 | `kb/003.md` | 12 | 26,736 | r1571A-2 · 回调通路的可达性要三层同时成立，探活只认"方法错"不认"不存在"（来源 | r1618C-1 · 侧边栏缓存配置：动态可见性开关、归属作用域、轮询生命周期与不透明游标（ |

## r1358B · OpenClaw HTTP 入口的路由归属：第一个匹配独占、204 不建回执、同键串行（来源：docs.openclaw.ai/gateway/config-hooks，2026-12-15 r1358B 实拉；逐串命中 `Custom mappings run in array order before presets` / `The first match owns the request, including a transform that returns null` / `when no actions remain the response is 204, before any run, task, execution identity, or audit receipt is created` / `Requests sharing a normalized logical key are serialized through completion` / `A fixed defaultSessionKey therefore orders those requests but can make a later single request hit the admission timeout` / `Hook tokens grant ingress access, not an authenticated sender identity`）
- **★路由是"首个匹配独占"**：自定义 mappings 按数组序先于 presets；第一个命中的 mapping 拥有该请求（其 transform 返回 null 也算命中并跳过），后续不再尝试。→ 判据：入口规则要按"最具体在前"排，否则泛规则会把具体规则永久遮蔽。
- **★被丢弃的请求不会留下运行/审计回执**：所有动作都被跳过时直接 204，且此时尚未创建 run、task、执行身份或审计记录。→ 判据：入口 204 代表"合规地没做"，不是"做了但没回执"。
- **★同逻辑键串行到完成，固定键会撞准入超时**：共享一个 normalized logical key 的请求依次跑完；把 `defaultSessionKey` 钉死能保证顺序，但前一件还在跑时后来的单请求可能直接撞准入超时。→ 判据：要顺序就别指望并发，要并发就别钉同一个键。
- **★hook token 只买"能进来"，不买"是谁"**：令牌授予的是入口访问权，不是已认证的发送者身份；载荷必须当不可信数据处理，并另行限制目标 agent 的工具与工作区。
- **提升层**：工作流（入口路由）+ 工具（身份边界）。触发词：mappings before presets、first match owns、204 no receipt、normalized logical key、defaultSessionKey、hook token。

## r1409B-2 · 回调的可信边界：签名只证来源、验签对原始字节、去重按源作用域
- **★签名证明"谁发的"，不证明"内容可信"**：验签通过的 payload 仍然是数据，绝不能因为"签名有效"就把它里面的文字当指令执行——签名与提示注入是两条正交的防线。
- **★验签必须对原始请求字节做**：先 `JSON.parse` 再 `JSON.stringify` 重算，字节序、转义、空白、数字精度都可能变，验签会时好时坏；正确姿势是拿收到的 raw body 直接算 HMAC。
- **★去重键是事件 id，作用域是"源绑定"**：不同源出现相同 id 不互相抑制；把去重表做成全局集合会吞掉另一家的合法事件。
- **★`null` 游标 = 该源不支持重放**：这时"漏了就重放补齐"根本不成立，只能本地持久化已处理位 + 与权威源对账；游标也不能当整数比先后（可能乱序、可能跳过被放弃的事件）。
- **★重放的三种失败要分开报**：无重放能力、重放被截断、重放乱序——合成一句"同步失败"会让排障方向全错。
- **判据**：能回答"这条事件凭什么可信（来源）/ 处理过没有（id 作用域）/ 漏了能不能补（游标语义）"三问，回调才算接对。**提升层**：工作流（事件接入可靠性）／可复用 Skill（回调接入三问清单）。触发词：signature、raw body、eventId、source binding、null cursor、replay order。

## r1445C-3 · 停机开关必须配"证据通道"：看得到伤害的人没有权限、有权限的人没有证据，开关就翻不下去（来源：arXiv 2612.29291《Coordinating AI Agent Emergency Shutdowns》，2026-12-17 提交，2026-12-19 r1445C 实拉；逐串判重 `kill switch` 2 处为旧文泛称 · `2612.29291` 0 · `事件清算所` 0）
- **★"有停止按钮"不等于"停得下来"**：危险往往跨多个服务、跨数小时到数天累积；受影响方能看到异常但没有控制权，控制方看不到证据。
- **★两个配套件**：①私有上报通道——受影响方能把自己看到的证据直接送到有权限的一方；②事件清算所——把多源证据合并、去重、按严重度路由到"能翻开关的那个人"。
- **★个人版落地**：给自己的自动化配三件——异常判定规则（什么算异常）、证据留存位置（日志/回执）、停止入口（谁能停、怎么停）；缺"证据怎么送到能停的人手里"这一环，等于没装开关。
- **判据**：能回答"谁在什么条件下、凭哪条证据、按哪个入口停"，才算有停机能力；只写"可随时停止"不算。
- **提升层**：工作流（自动化治理）/ 工具（上报与路由）

## r1585C-3 · 进度播报不是轮次结束；无事可等时完成通知也不得吞掉最终消息（来源：docs.openclaw.ai/releases/2026.12.19.md（130,102 B / 12,087 词，2026-12-24 r1585C 实拉），Web UI 段；逐串命中 `Keeps WebChat waiting for a subagent after a progress update instead of asking the model for another reply too soon` / `When there is nothing left to wait for, a completion notice no longer suppresses the final message`；全文见 references/knowledge-base.md §r1585C-3，本行仅留路由）
- **r1586C-3** 排队事件出队前复检发起方：Gateway 关停或设备失权即作废，不许幽灵执行（来源：openclaw releases 2026.12.11 §Automations and Scheduling（PR #218348）；逐串命中 `Prevents queued system events submitted through the SDK from starting after their Gateway shuts down or the submitting device loses access`）→ 全文见 references/knowledge-base.md §r1586C-3；本行仅留路由。
- **r1587A-3** 重启后恢复授权要回查发起者当前权限，不能因重启记录缺身份字段判无权（来源：openclaw releases 2026.12.14 §Other Bug Fixes（PR #223728）；逐串命中 `subagents failing to resume after a planned Gateway restart when their original requester still has access but the restart record omits their identity`）→ 全文见 references/knowledge-base.md §r1587A-3；本行仅留路由。
- **r1588A-4** 委托人失权要停掉正在跑的委派工作及它的后台命令；存过的角色不能单独重启工作（来源：openclaw releases 2026.12.20 §Security and Privacy；逐串命中 `Stops delegated work and its background commands when the person they run for loses the required access. / You can also stop work running on your behalf. / a saved chat can’t restart work on your role alone. / Disabled channels and disabled linked accounts do not count.`）→ 全文见 references/knowledge-base.md §r1588A-4；本行仅留路由。
- **r1600B-7** 迁移生成的数据源默认是手动同步：不补排期就会静默停更（来源：Dify docs 2026-12-25 r1600-B 实拉 https://docs.dify.ai/en/cloud/use-dify/knowledge-base/upgrade-from-classic.md；逐串命中 `The sources the upgrade creates are set to manual sync, so give each one a schedule if the content should keep refreshing`）→ 全文见 `references/knowledge-base.md` §r1600B-7；本行仅留路由。

## r1617B-3 · 发前队列放客户端：排队=未 POST 的可编辑草稿，POST 即升气泡；steer≠interrupt，按 harness 如实说明能否中途折入（来源：omnigent-ai/omnigent `docs/QUEUE_STEER_DESIGN.md`，SHA `2764f94bed2920396ad77fa129bca188dd0b845d`）
- **★队列是客户端 pre-POST 草稿缓冲**：agent `sessionStatus` 忙时消息只进客户端队列并显示 “Queued”，此时尚未 POST；可客户端 edit（拉回 composer，跨导航/刷新保留）、delete、reorder、steer。空闲时自动 FIFO flush 队首；队列按 session 存 `localStorage`，硬刷可恢复、但无跨设备同步。**消息一旦 POST（flush 或 steer）立即升为普通聊天气泡，不等 agent 消费**——strip 只代表可编辑客户端缓冲，不再依赖服务端消费时机。
- **★steer 是“立即发送”不是打断**：steer 总是立即 POST，但落点依 harness：claude-sdk/codex-sdk/pi-sdk 走 runner live injection（`_live_response_id` 门）且确定；codex-native 用显式 `turn/steer` RPC 且确定；claude-native `send-keys` 到 live pane 最佳努力；cursor/copilot-sdk 只能缓冲到下一轮；其余 native 仅代码确认未 live 验证。UI 应说“现在发送；能折入就会折入”，不要对未验证 native 承诺确定中途可达。steer 绝不取消当前 turn，只在下一个工具/步骤自然断点折入；Interrupt 才调用 `turn.cancel()` 真正取消。
- **★忙闲信号与边角**：SDK 由 `response.created`/`response.completed` 驱动 `_live_response_id`；native 由 `UserPromptSubmit` hook 与 `Stop`/`StopFailure` hook 经 transcript forwarder 上报，二者统一成 `sessionStatus`（绑定 snapshot 时正确恢复，跨 tab 一致）。SDK live injection 门要求 `not native && not _awaiting_approval && conversation_id in _live_response_id`；native `run_turn` 粘贴完即返回、`_active_turns` 早清，长原生 turn 用 `_native_pane_status` 判活。edge：POST 失败把气泡退回队列或标错；编辑中 agent 空闲会 pin 住不自动 flush；native 回显要按 id 对账防双渲染。
- **判重与提升层**：`pre-POST` / `Steer is not interrupt` / `supports_live_message_queue` / `promote-to-bubble` / `client-side queue` 全库 0；与 r1584C-1（按会话保序）、r1585A-2（已投递终态）同属消息队列但互补（本条管客户端草稿与 steer 交互）。**提升层**：工具（排队/升气泡协议）／工作流（能折入就折入，不中断）／可复用 Skill（harness 能力表）。触发词：client-side queue、Queued、promote to bubble、steer vs interrupt、turn/steer、_live_response_id、sessionStatus、supports_enqueue、localStorage queue。

## r1618C-1 · sidebarConfig 这类动态开关是事件源：开关翻转即切换数据归属与轮询生命周期，身份未就绪时先加载后校正、不重发列表请求（来源：omnigent-ai/omnigent `docs/sidebar-cache-configuration.md` SHA `c08573488bcc2abe985f2d9cf0269ec17abfd3a9`，2026-12-26 r1618-C 经 GitHub MCP 实拉；逐串命中 `sidebarConfig` / `sharedDisplayPageSize` / `inboxIncludesShared` / `pinsIncludeShared` 全库 0）
- **★开关必须同时改数据归属与请求**：`sharedAvailable=false` 隐藏 Shared 并禁用所有消费者；`inboxIncludesShared=false` 时 Inbox 的 rows/comments/badge/loading/errors/retry/pagination 全部只读 owned，My sessions 不得再发 `visibility=shared` 请求；`pinsIncludeShared=false` 时 pins 只发 `pinned=true&visibility=mine`，缓存/乐观更新/legacy migration 同守归属。`/v1/me` 未解析时已加载的 shared/pins 要在身份解析后原地校正（polling 关闭也要），且不靠重发列表请求；默认轮询 Mine 60s / Shared 180s，设 `false` 只禁 timer，初始/refresh/view-entry 仍要取数；Inactive Shared 停 polling/focus/reconnect/invalidation/pending pagination，重入立即刷新并恢复 interval。
- **★分页与游标是展示/传输两层**：`sharedDisplayPageSize` 只管 Shared 首次显示 N 行并转手动 Load more，背景刷新保留已展开行数，离开或尺寸变更重置；不碰 Inbox/pins/agent discovery/API 分页。`sessionPageSize` 同时增长 Mine/Shared 的 refresh window，`maxRefreshSessions` 默认 100 只限后续 refresh、不清旧缓存。cursor 的 `last_id` 原样回传为 `after`，只有与未过滤原始页的 ID 精确匹配才允许 legacy row-ID 修复，绝不 decode。提升层：工具（缓存归属）／工作流（开关翻转）／可复用 Skill（列表状态验收表）。触发词：sidebarConfig、sharedAvailable、inboxIncludesShared、pinsIncludeShared、sharedDisplayPageSize、maxRefreshSessions、last_id cursor、inactive shared polling。全文见 `references/knowledge-base.md` §r1618C-1。
