# 知识库（学习轮沉淀）


## r1208B · 标签页故障要分“渲染器崩了、连不上、在后台”三种，别都报成超时（来源：OpenClaw 发布说明 `https://docs.openclaw.ai/releases/2026.12.6`，2026-12-10 r1208B 实拉；逐串命中 `reports that tab as crashed and suggests opening a new one instead of showing a generic timeout` / `healthy tabs in the same browser keep working` / `logs the warning once instead of flooding the logs, and the tab can come back without reconnecting` / `Screenshots of a background tab ... no longer bring that tab to the front`）

- **★渲染器崩溃必须单独报“crashed”，并建议开新标签页；同一浏览器的其他健康标签继续可用**：崩溃页重试多少次都不会自己活过来，把它归进“超时/加载慢”会让人一直重试同一个死页。→ 判据：**“再等等”与“换一个”是两种处置**——崩溃给“开新页”，超时给“加预算/换等待策略”；并且故障范围只到那个标签，不要因为一个页崩了就判定整条浏览器通道不可用。
- **★Chrome 反复拒绝 attach 同一标签时，告警只记一次，标签恢复后不强制重连**：重复 attach 失败会刷爆日志、掩盖真正原因；标签自己回来时应直接继续用。→ 判据：**“连不上”要按标签记状态，不是按会话判死**——一次 attach 失败只说明这一刻这个标签不可接，不能推出整个浏览器会话失效。
- **★后台标签的截图是只读观察，不得把该标签提到前台**：截后台页是为了取证/比对，不是为了切换用户当前工作页；提到前台会改变用户界面状态，还可能触发页面的 visibility/focus 逻辑。→ 判据：**“看一眼”不能有副作用**——读后台状态用截图/DOM 查询，确需交互才显式切前台，且切换前说明。
- **与既有“借不抢”分工**：那条管借用户标签要先确认、用完归还；本条管**不借也能看**的后台只读观察，以及崩溃/attach 失败/超时三类故障的分流。→ **提升层**：工具（标签级故障状态）/ 工作流（后台取证不切页）/ 可复用 Skill（浏览器故障分流单）。

## r1283C-1 · 浏览 agent 的三条硬指标：会「不动」、整段轨迹单次判、记住最初请求（来源：Hugging Face Blog `https://huggingface.co/blog/allenai/molmoweb2`《Introducing MolmoWeb 2: Advancing open visual web agents with reinforcement learning》，2026-12-13 r1283C 实拉 11,640 字符；逐串命中 `recognize when not to act` / `refuses 95.5% of harmful requests on WebTailBench-Refusals` / `Each additional step increases the chances of making a mistake` / `remember the original request throughout` / `our judge evaluates an agent's entire browsing attempt in a single call` / `three times faster than a synchronous approach`；全库 `single call` 0、`记住最初` 0）

- **★「会不动」和「会做」要分开打分**：原文把能力拆成三段——知道何时该点/该输入/该滚，「navigate unfamiliar websites」，以及 `recognize when not to act`；安全侧单列基准 WebTailBench-Refusals，27B 做到 `refuses 95.5% of harmful requests`（如协助欺诈、散布不实信息）。→ 判据：验收浏览 agent 必须有一组「应当拒绝」的任务，与常规任务分开计分；只测「能不能点完」等于默认它什么都会答应。
- **★长程任务按「步数」算风险，不按「页面」算**：`Each additional step increases the chances of making a mistake`，所以要求 agent `remember the original request throughout`——原始诉求是整条轨迹的不变量。→ 判据：把一个浏览任务重写成「每一步都重新核对一次原始诉求与当前页面关系」；步数超过阈值就把任务切成子任务并回写目标，别指望它一路记住。
- **★判分只发一次模型调用，喂整段轨迹**：许多 web-agent 评审是「一张截图一次 LLM 调用」，MolmoWeb 2 反过来——`our judge evaluates an agent's entire browsing attempt in a single call`。→ 判据：自建评测时把「任务 + 全部动作 + 最终页面」打包成一次判定，既省调用也避免逐帧判分丢掉前后因果。
- **★异步采样才跑得动真实站点**：页面加载慢、任务长短不一，所以训练用异步 RL，让已完成的尝试先回灌，「approximately `three times faster than a synchronous approach`」。→ 判据：真实环境评测要么异步排队（完成的先判），要么显式设定单任务超时；同步等每个任务跑完会把吞吐压到十分之一。
- **与既有条分工**：`browser-use` 既有条管点击/输入/反爬/接管；本条补**验收口径**（该拒任务、长程不变量、整轨迹单判、异步吞吐），重叠约 30%。全库 `single call` 0 命中原句，`不该动` 6 处均为无关系境。
- **提升层**：工作流（浏览 agent 验收流程）／可复用 Skill（评测清单：拒绝集、原始诉求复读、整轨迹判定、异步队列）。触发词：when not to act、WebTailBench-Refusals、long-horizon browsing、original request、single-call judge、async rollout。

## r1308B-1 · 浏览器 agent 两种执行形态：逐步选动作 vs 长驻 REPL 写代码；批量活该编译成脚本（来源：GitHub `browser-use/browser-use`·`AGENTS.md`，SHA `4c296e9ab68ff251e6f088f135a3e360acb45842`，2026-12-14 r1308B 经 GitHub MCP 实拉；逐串命中 `The model does not pick one action per step from a DOM dump: it writes Python in one persistent REPL that has the browser-harness helpers and raw CDP` / `browser_use/skills/ ships the browser-use agent skill and its installer`；全库 `persistent REPL` 0 / `一次写代码` 0）
- **★两种形态分工，不要只用一种**：逐步选动作（每步看快照点一次）适合探索与不确定页面；长驻 REPL 写代码（harness helper + 原生 CDP 兜底）适合可枚举的批量活——一次编译成脚本，几十次点选变成一次执行。
- **★判据是“这活要不要我自己点三十下”**：要，就先问能不能写成一段脚本一次跑完；探索阶段照旧逐步，进了执行阶段就切脚本。
- **★留底层逃生口**：helper 覆盖不到的，直连原生接口（如 CDP），不要为了“接口统一”把能力砍掉。
- **提升层**：工具（执行器形态选择）／工作流（探索→批量切换）。

## r1308B-2 · 超时边界决定“什么必须能重建”：杀整棵进程树，文件与浏览器状态存活、内存变量不存活（来源：同上 `AGENTS.md`；逐串命中 `The REPL worker is a child process in its own process group: a cell timeout kills the tree and restarts it. Files and browser state survive, Python variables do not`）
- **★先写生存矩阵**：文件、浏览器会话状态——超时重启后仍在；进程内变量、临时句柄——全丢。
- **★可恢复状态一律外置**：中间结果、已完成清单、当前进度每步落盘或落到浏览器状态里，别只记在内存变量。
- **★超时按“整棵树”收**：杀子进程要连同它的子进程一起收，否则残留进程占着浏览器/端口，重启只会更乱。
- **判据**：**“重启后还能接着跑吗”**——答不出，就是状态放错了地方。
- **与既有条分工**：外部条管“中断恢复要能自己接着跑”；本条给**浏览器执行器的生存矩阵与进程树清理**。重叠约 40%，独有增量 >55%。→ **提升层**：工具（执行器生命周期）／工作流（可恢复状态外置）。

## r1310C-3 · 浏览器会话三档与容器/沙箱改写（来源：同上 docs/core/subagents.md，SHA e8dbc425，2026-12-14 实拉）
- `persistent`（保留 cookie/历史，适合登录态任务）／`isolated`（每次删 profile，干净复现）／`existing`（接管已在跑的实例）。
- 容器内无 Chrome：只能 `existing` 连宿主 `host.docker.internal:9222`，端口写死；macOS seatbelt 强制 `isolated + headless`，`existing` 不被覆盖。触发词：sessionMode、9222、seatbelt 改写。


## r1311A-1 · 元素定位链：AX 树优先，坐标只作末端执行器（来源：browser-use `skills/browser-use/SKILL.md`，SHA a3155e104，2026-12-14 实拉）
- `Accessibility.getFullAXTree`→按 role/name/`backendDOMNodeId` 过滤→`DOM.getBoxModel` 取盒子中心→点击→**定点复核**（js/页面信息，不靠截图）。裸 HTML 只在 AX 缺元素（canvas/怪组件）时用；截图只在“看图/看布局”本身是目的时用。全库 `getFullAXTree`/`backendDOMNodeId`/`getBoxModel` 0 命中。

## r1311A-2 · 标签页所有权协议：you/None/taken + 标记留页 + 归还时机（来源：同上）
- `None`=用户页，`switch_tab` 才算借；`taken`=别的 agent 的，禁碰（`tab-taken` 报错自带处置）。`mark_tab("deliverable"|"handoff")` 才留页，未标记收尾一并关；`release_tabs()` 只在整活结束且无后续/待批时调；`activate_tab` 只在用户要求看时调（否则抢焦点）。

## r1311A-3 · CDP 权限收窄的天花板：减速带不是安全边界（来源：同上）
- 白名单域/方法、禁取响应体与 cookie 的方法、拒 `devtools:`/`chrome:`/扩展/浏览器 UI target、上传下载限目录、丢 `*ExtraInfo`；但页面 JS 仍能读到页面可见内容，同机对手可绕过 → 原文 `It is a speed bump, not a security boundary`。真安全＝在浏览器外替换值且响应不回显。全库 `speed bump`/`BH_CDP_DENY` 0 命中。

## r1339B-1 · 浏览器供应商只有一个槽位：同名再注册也算冲突，释放前必须先停工具并等在途工作（来源：deepseek-harness docs/subsystems/browser-use.md，SHA 93b3a4f841d0）

- **★注册是「占唯一槽」，不是「加一个」**：服务只记一个名字，第二个 provider 注册**即使复用当前名字也失败**；想换实现必须先释放旧的，不能并存两个（Playwright MCP / Chrome DevTools MCP / Stagehand 三选一）。
- **★释放有顺序**：provider 关闭时**先停工具准入**，再等在途工作与资源清理收尾，最后才交回共享注册。反序（先摘注册再收尾）会让已受理的调用落空或压在别人的通道上。
- **★取消不能撤销已交付的动作**：一旦动作已送达浏览器，取消只影响后续；这跟「crash 后重试」不同，重试可能把同一动作做第二遍。
- **判据**：接新浏览器工具时，先问「旧的释放了吗、在途调用等完了吗」；回答不出就还在双通道并行，故障将无法定位到具体 provider。
- **提升层**：工具（注册与关闭序）／可复用 Skill（单例资源替换协议）。

## r1339B-2 · 浏览器绑定「确切的活会话」：重载/分叉得全新浏览器状态，登录态不从会话日志复活（来源：同上，SHA 93b3a4f841d0）

- **★启动的浏览器属于某一个 live Agent + Session**：跨轮复用同一个，**Session runtime 销毁即关闭它启动的资源**；`reload`/`fork` 得到**全新浏览器状态**——cookie 与登录态**不会从 Session 日志里恢复**。
- **★附加的浏览器是「外部所有权」**：provider 只在自己的实例内**为一个 Session 保留**它，保留其既有状态，**拒绝另一个 Session 同时 attach**；teardown 只断开、**不杀外部浏览器**；其他进程与客户端在该保留之外。
- **判据**：把「登录态」当成**易失资源**规划——恢复会话 ≠ 恢复登录，事后要么重新走人助登录，要么走借标签；别指望日志/快照能替你把 cookie 带回来。
- **与既有条分工**：§5.4/§十 管「Agent Window 的登录态不保证等于用户标签」；本条管**生命周期**（重载即失效、附加要独占）。重叠约 40%，独有增量是处置判据。
- **提升层**：工作流（会话恢复前置检查）／工具（附加预留）。

## r1339B-3 · 浏览器客户端串行挂在「Agent 已创建」上：连不上就创建/恢复即失败，不带着空壳继续跑（来源：同上，SHA 93b3a4f841d0）

- **★MCP provider 为 provider 加载后新建的每个 live Agent 建一个 client**，初始化串在**串行 `agent/created` 事件**里：**连接与发现完成后，创建/恢复才算完成**，排队输入才开始跑。
- **★启动失败或取消 → 拒绝创建/恢复并清理 client**，不是「先起来再补浏览器」；client 随 Session 跨轮存活。
- **判据**：多 provider 并存时，浏览器初始化是**启动期阻塞项**——把它当懒加载会让第一条指令跑在没有浏览器的会话里，错误出现得比原因晚很多。
- **提升层**：工具（启动期初始化）／工作流（依赖就绪再放行输入）。

## r1339B-4 · 附加忙就「这一轮没有浏览器」且不重试；重载 provider 也不接管已活跃会话（来源：同上，SHA 93b3a4f841d0）

- **★忙即降级为无浏览器**：目标浏览器已被占用时，**该次激活照常继续、只是没有浏览器能力**，并且**后续轮不自动重试**；只有等占用释放后**新建或恢复**的激活才能拿到它。
- **★加载/重载 provider 不「认领」已在跑的会话**（这是浏览器 runtime 的规则）：重载只影响之后创建的 Agent。
- **★浏览器 MCP 的资源调用走该会话自己的队列并拒绝其他 Session**；server instructions 也**只为拥有它的 Session 组装**——不存在「一个会话的浏览器指令污染另一个会话」。
- **判据**：把「这轮没有浏览器」写成**可见的能力降级**并告知用户；静默重试或偷偷换实例，会让后续点击落在错的状态上。
- **提升层**：工作流（降级可见、不重试）／可复用 Skill（会话隔离清单）。

## r1417C-3 · 浏览器动作的"归属即失败域"，以及 allowProfiles 留空等于"全部可达"（来源：https://docs.openclaw.ai/tools/browser/remote.md，11,952B，2026-12-18 r1417C 实拉；逐串命中 `Once an action reaches the node, its follow-up snapshot or settings stay on that node instead of switching browsers` / `Automatic host fallback from a selected node is allowed only before the selected node handles a request` / `The proxy command never allows persistent profile mutations` / `Leave it empty for the legacy/default behavior: all configured profiles remain reachable through the proxy`；全库 `allowProfiles` 1 处为节点工具语境，非本义）
- **★归属一旦确定就不迁移**：动作到达某个节点后，后续快照与设置都留在该节点，**不在另一台机器重放**；只有在"选中节点还没处理任何请求"之前，才允许回退到主机；`target="host"` 永远留在主机。
- **★失败也算归属**：启动失败、可执行路径无效、权限错误、页面动作失败都留在归属方，**不换机器重试**——"换一台再试"是人的决定，不是路由的自动行为。
- **★代理不改持久状态**：节点浏览器代理**一律不允许** `create-profile`/`delete-profile`/`reset-profile`，无论 `allowProfiles` 怎么配；这些必须去节点本机做。
- **★空 `allowProfiles` 是"全部可达"不是"全禁"**：默认遗留行为是所有已配置 profile 都可经代理访问；**只有显式给出名单时它才变成最小权限边界**——想要最小权限必须写名单，别留空。
- **★停止语义按模式分**：本地托管 profile 的 stop 会杀进程；attach-only 与远程 CDP 的 stop 只是关控制会话并释放视口/配色/时区等模拟覆盖，不会关浏览器进程。
- **判据**：多机浏览器场景先定"谁拥有这次动作"，再谈重试；给代理配权限时先问"空值意味着什么"。
- **提升层**：工具（多机浏览器路由）／安全（默认放开 vs 最小权限）。
- 触发词：浏览器节点、失败重放、target=host、allowProfiles、attachOnly、remote CDP、stop 语义。


## r1426B-4 · "操作成了"要用内容指纹证明，不用界面征候（来源：GitHub `ycnaFancy/douyin-auto-publish` README，2026-12-18 r1426B 实拉）

- **★图像类结果校验＝64 位 dHash + 汉明距离 ≤8**：本地 png 与平台槽位缩略图各算一次 dHash，距离 ≤8 才算同图。被实测证伪的三种"看起来成功"：**弹窗关了 / 按钮亮了 / 尺寸对了**。→ 判据：凡是"上传了图/换了封面/贴了附件"，比内容，不比界面。
- **★输入通道按控件类型选，错了就是静默失败**：React + Ace 这类 SPA 里 `el.value = x` 写不进去、`execCommand` 也不认，必须走真实输入通道（逐键/合成事件）。
- **★点击通道按目标选**：点封面块用**页内合成 click**，点弹窗「完成」必须用**真鼠标**；反过来就"点了没反应"。
- **★同构元素靠结构定位**：横竖两个封面槽 className 完全相同，按选择器必错位，要按位置/结构取。
- **★默认停在不可逆动作前**：填完标题/简介/封面/合集后停在发布按钮，用户当轮明说"发"才点，点完核对结果。
- **★凭据与运行态不入库**：专用 profile、含明文 `sessionid` 的 cookie 备份、闸门计数都首跑生成并 gitignore；doctor 的登录态检查会给**假阴性**，以"能读到内容管理页正文/作品数"为准。
- **判重**：`像素指纹`/`汉明距离`/`合成 click`/`execCommand` 全库 0；`感知哈希` 既有 7 处是缓存/前缀哈希语境。**提升层**：工具（校验手法）/ 工作流（不可逆前停手）/ 可复用 Skill（判据表）。
- 触发词：像素指纹、64 位 dHash、汉明距离 8、弹窗关了不算成功、execCommand 不认、合成 click vs 真鼠标、同 className 两槽位、停在发布前、doctor 假阴性。

## r1426C-1 · "界面画完了"的判据是锚点 + 平台期，节点数只当空白页挡板（来源：GitHub `ycnaFancy/dshlauncher` README 36,066B，2026-12-18 r1426C 实拉）

- **★锚点是输入框，不是节点数**：一次读回五个量（`readyState` / DOM 节点数 / `contenteditable` 数 / body 高度 / 标题）。就绪要 `readyState==='complete'`、`contenteditable>=1` **或** `textarea>=1`、节点数 `>=200`、body 高度 `>=200` 四条同时成立。实测：骨架屏 243–2208 节点且 `contenteditable=0`；主界面 7742–8058 节点、`contenteditable=1`、283 个 button。→ 判据：找"只有真界面才有、骨架屏没有"的元素当锚点。
- **★节点数阈值只用来挡空白页，别当主判据**：门槛曾按本机 12,137 节点标成 5,000，换到 752 高的小屏机真实界面只有 2,134 节点，判据直接把正常页面报成"渲染超时"。→ 判据：绝对数量阈值必须按目标机器标定或压到极低，否则是过拟合。
- **★四条命中只是"够得上"，还要等平台期**：命中后每 400ms 复核一次，**连续 2 轮节点数不再增长**才判就绪。实测后段是 2610 → 2619 → 10094 → 10358 → 12137 这种跳变，只复核一次会正好采到涨势中的稳定间隙（v2.4 因此在 2617 节点误判完成）。代价约 2–3 秒。
- **判重**：`平台期` 既有 23 处均在上下文/路由语境；r1037A 讲服务级"多探针共享总预算"，本条讲**页面级锚点与增长平台**，分工不同。**提升层**：工具（就绪探针）/ 工作流（自动化启动串行）。
- 触发词：界面画完没有、contenteditable 锚点、节点数阈值过拟合、连续两轮不增长、2610 到 12137 跳变、骨架屏有句柄、等平台期。

## r1505A-1 · 代操作浏览器按"人是否在场"选模式：默认隔离档、人不在走扩展、人在电脑前才等附加弹窗（来源：docs.openclaw.ai `/tools/browser/profiles`（13,858 字符，2026-12-21 r1505A 实拉）；逐串命中 `Default: use the isolated openclaw browser` / `Prefer profile="chrome" (extension) when existing logged-in sessions matter and the user is away from the computer` / `Prefer profile="user" (Chrome MCP) when existing logged-in sessions matter and the user is at the computer to approve the attach prompt` / `The managed openclaw profile uses a dedicated user data directory that never touches your personal browser profile, and dedicated CDP ports that avoid 9222 so it does not collide with dev workflows` / `Automated logins often trigger anti-bot defenses and can lock the account` / `headless shell cannot show a login window` / `Do not reuse its data directory across shell/full distributions` / `Keep the same profile when switching between headed and headless modes of the same full browser. Do not use reset-profile, which removes its saved browser data` / `Keep credentials out of chat and replies` / `Status and profile listing are passive: they never start a browser, attach Chrome MCP, or open a CDP WebSocket`）

- **★模式选择的第一变量是"人在不在"**：默认走隔离档；**要用已登录会话且人不在电脑前** → 走浏览器扩展通道（不弹"允许远程调试"）；**人在电脑前能点允许** → 才走 Chrome MCP 附加。→ 判据：把"要不要人点一下"当选择条件，而不是随机挑一条能连上的路。
- **★隔离档必须真的隔离**：独立 user-data 目录（永不碰个人浏览器 profile）+ 专用 CDP 端口避开 `9222`，避免撞上自己的开发进程。
- **★登录只能人工在可见窗口完成**：自动登录常触发反机器人并可能锁号；headless shell 根本弹不出登录窗，需要**完整版 Chrome 单独建档**，且**shell 版与完整版不得共用同一数据目录**。
- **★切 headed/headless 只切形态、不换档**：同一完整浏览器保持同一 profile；**不要 `reset-profile`**（会清掉已保存的浏览器数据）。凭证走 owner 授权填表，**绝不进聊天与回复**。
- **★状态查询是被动的**：列 profile / status 不会启动浏览器、不会附加、不会开 CDP 连接——所以"查状态成功"不等于"浏览器能用"，要动必须显式 start 或动作调用。
- **判重**：库内 §r1310C-3 只给"持久 / 每次干净 / 接管已在跑"三档的并存关系，§r1058C 讲自动登录的来源一致校验；本条给**在场性作为选档变量 + 隔离档端口/目录 + 登录形态约束 + 同档切换 + 被动查询**，重叠约 35%。
- **提升层**：工作流（选档判据）/ 可复用 Skill（登录与切档检查单）。触发词：isolated default、extension when away、approve attach prompt、dedicated user data dir、avoid 9222、headless shell no login window、same profile、reset-profile、credentials out of chat。

## r1517B-3 · 读要绑定"那一页的那一版"，探活超时不等于会话已死：探测结果三分且禁止跨路由静默重放（来源：同上；逐串命中 `Stops browser page text reads from returning text from a new page when a tab navigates or reloads while the read is waiting` / `Keeps remote and attachOnly browser tabs usable over slow tunnels or proxies when a short CDP health probe times out while the open Playwright session is still healthy` / `Profile discovery reports unavailable or disabled node discovery separately from an empty list and never silently replays actions on another route`）

- **★读取必须绑到"发起时那一页那一版"**：等待期间 tab 导航或重载，返回的若是新页正文，就等于把 A 页的读取接到 B 页内容上——宁可失败重读，不可串页。绑定物用导航 id／快照版本，不用 URL（同 URL 重载也算换版）。
- **★短探活超时≠会话死亡**：慢隧道／代理下 CDP 健康探测超时，而 Playwright 会话仍健康——此时重开会话会丢登录态与已开标签；探活只用来"提示可疑"，判死要另有一条更重的判据。
- **★探测结果必须三分**：可用／不可用或被禁用／空列表。把"禁用"说成"空"，人就会去新建一个本该被禁的配置；把动作静默重放到另一条路由，等于在没批准的路由上执行。
- **★提升层**：工具（浏览器读一致性）／工作流（探活与判死分离）／可复用 Skill（跨路由重放禁令）。触发词：navigated during read、stale page text、probe timeout vs dead session、unavailable vs empty、silent replay on another route。

## r1524B-2 · 凭证不走命令行、填表前再验一次现场：进程列表会泄露参数，挂三分钟的审批卡期间页面可能已被改写（来源：同上《从第一性原理构建 Personal Agent》`https://www.waytoagi.com/kb/ai-agents/personal-agent-first-principles`，2026-12-22 r1524B 实拉；逐串命中 `要把凭证输入浏览器，运行时会通过标准输入管道传入脚本，而不是在会出现在进程列表中的命令行参数里传值` / `已保存的登录信息在输入之前还会重新检查实时页面：'input[type="password"]:visible'` / `如果一张登录审批卡片在我手机上停留了三分钟我才点击，页面 JavaScript 就有时间把标签页重定向，或把密码输入框切换成明文，这样下一次快照就会把密码泄露回模型` / `在填充之前于 stdin 脚本内部同时检查这两点就能阻止它` / `工具输出会经过一个清洗器，把存储密钥的原始、Base64、URL 编码和 JSON 转义副本脱敏` / `Fak 默认使用带元素 ID 的无障碍树，而不是原始截图`）；全库 `进程列表` 0 · `无障碍树` 见 `pi-perception`（不同轴：那条管感知通道选择依据））

- **★凭证走 stdin，不走 argv**：`ps` 一开就能看到命令行参数；把密码/OTP/API token 写进命令行等于公开。→ 判据：任何"命令行里带密钥"的做法都是泄漏，不管有没有日志。
- **★审批卡挂一会儿，现场就变了**：卡片在你手机上停三分钟，页面 JS 可能已重定向或把密码框切成明文，下一次快照就把密码带回模型。→ 修法：**在填充脚本内部、填之前同时复验** ① 目标 origin 未变 ② `input[type="password"]:visible` 仍在。
- **★工具输出要脱敏到"结构级"**：密钥的原始串、Base64、URL 编码、JSON 转义四种形态都要洗，只洗一种等于没洗。
- **★驱动页面优先用无障碍树而非截图**：带元素 ID 的无障碍树可点击、可定位；截图只在被未标注弹窗挡住时作为回退（先截带注释的图，再退坐标点击，再退回 ID）。
- **★提升层**：工具（凭证与页面操作）／工作流（审批卡时效校验）。触发词：stdin 传密钥、argv 泄漏、填表前复验、origin 绑定、脱敏四形态、无障碍树优先。

## r1524B-3 · 凭证不走命令行、填表前再验一次现场：进程列表会泄露参数，挂三分钟的审批卡期间页面可能已被改写（来源：同上《从第一性原理构建 Personal Agent》`https://www.waytoagi.com/kb/ai-agents/personal-agent-first-principles`，2026-12-22 r1524B 实拉；逐串命中 `要把凭证输入浏览器，运行时会通过标准输入管道传入脚本，而不是在会出现在进程列表中的命令行参数里传值` / `已保存的登录信息在输入之前还会重新检查实时页面：'input[type="password"]:visible'` / `如果一张登录审批卡片在我手机上停留了三分钟我才点击，页面 JavaScript 就有时间把标签页重定向，或把密码输入框切换成明文，这样下一次快照就会把密码泄露回模型` / `在填充之前于 stdin 脚本内部同时检查这两点就能阻止它` / `工具输出会经过一个清洗器，把存储密钥的原始、Base64、URL 编码和 JSON 转义副本脱敏` / `Fak 默认使用带元素 ID 的无障碍树，而不是原始截图`）；全库 `进程列表` 0 · `无障碍树` 见 `pi-perception`（不同轴：那条管感知通道选择依据）

- **★凭证走 stdin，不走 argv**：`ps` 一开就能看到命令行参数；把密码/OTP/API token 写进命令行等于公开。→ 判据：任何"命令行里带密钥"的做法都是泄漏，不管有没有日志。
- **★审批卡挂一会儿，现场就变了**：卡片在你手机上停三分钟，页面 JS 可能已重定向或把密码框切成明文，下一次快照就把密码带回模型。→ 修法：**在填充脚本内部、填之前同时复验** ① 目标 origin 未变 ② `input[type="password"]:visible` 仍在。
- **★工具输出要脱敏到"结构级"**：密钥的原始串、Base64、URL 编码、JSON 转义四种形态都要洗，只洗一种等于没洗。
- **★驱动页面优先用无障碍树而非截图**：带元素 ID 的无障碍树可点击、可定位；截图只在被未标注弹窗挡住时作为回退（先截带注释的图，再退坐标点击，再退回 ID）。
- **★提升层**：工具（凭证与页面操作）／工作流（审批卡时效校验）。触发词：stdin 传密钥、argv 泄漏、填表前复验、origin 绑定、脱敏四形态、无障碍树优先。

## r1534B-2 · 端到端自动化要有"取证清单"而不是截图：每道 lane 自报是否达预期，声明不等于证据 · 来源：docs.openclaw.ai `concepts/mantis.md`（31,888B，2026-12-22 r1534B 直连实拉；含 `mantis-evidence.json` schema v2 与 run outcomes）
- **产物是 manifest，不是截图堆**：报告旁必须有 `mantis-evidence.json`（schema v2），逐 lane 写 `expected` 与 **`expectationMet`**；发布方在 lane 未达预期时**把声称的 pass 降级**——"我说通过"不构成通过。
- **baseline / candidate 双 lane 对比**：同一场景跑改前与改后两条 lane，各自记 sha、状态与预期串（如 `queued-only` vs `queued -> thinking -> done`），对比结论单独一个 `comparison.pass`。
- **★manifest 只是展示契约，不是鉴权凭证**：它不证明仓库/PR 归属、head 新鲜度、执行权限或断言为真；**视频、进程退出码、自己声明的预期，单独都不足以作为行为证据**——必须回看底层观测与执行来源。
- **三态判定**：① bug reproduced（基线按场景预期的方式失败）② **harness failure（环境/凭据/传输 API/浏览器/服务商在"判据有意义"之前就挂了）** ③ inconclusive。→ 判据：**基础设施故障与缺失观测是"未定"，不是"基线复现了 bug"**。
- **产物路径语义**：manifest 内 `path` 相对 manifest 目录，`targetPath` 是发布后的位置；每条 artifact 要带 kind/lane/label/alt/宽度，供报告直接排版。
- **判重**：与 §r1439A-2 / §r1442C-3（抓取交付三轴）、wb-artifact-verification（产物验收）分工——那几条管"抓回来的内容合不合格"，本条管**桌面/端到端自动化跑完后如何留证、如何防"假通过"与"假复现"**；全库 `expectationMet` 0 命中、`evidence manifest` 0 命中、`inconclusive` 作为独立结局 0 命中。
- **★提升层**：工作流（双 lane + 取证清单 + 三态收尾）／可复用 Skill（桌面自动化验收检查表）。触发词：evidence manifest、expectationMet、baseline/candidate、harness failure、inconclusive。

## r1540C-1 · 浏览器快照 ref 不跨导航有效：失效就重拍，别按显示名自建定位符；batch 遇导航即中止（来源：docs.openclaw.ai `tools/browser-control`，18,255 B，2026-12-23 r1540C 实拉；逐串命中 `Refs are not stable across navigations` / `If an action fails, take a new snapshot and use the new ref` / `Unknown or stale axN refs fail immediately` / `Do not build locators from display names` / `names may be empty or longer than 900 UTF-16 units` / `returns an empty snapshot immediately if no element matches` / `stops after a main-frame navigation, reload, or close and reports aborted` / `marks the new ref lines [new]` / `newElements` / `existing-session` / `--continue` / `stopOnError=false` / `1,000,000 bytes` / `ACT_TARGET_ID_MISMATCH` / `ACT_EXISTING_SESSION_UNSUPPORTED`）

- **★`axN` ref 只对"拍它的那个文档"有效**：主框架导航后旧 ref 全部作废，**动作失败的正确反应是重拍快照取新 ref**，不是复用旧 ref 重试；未知/过期 ref **立即失败**（不猜、不模糊匹配）。判据：**ref 是快照内的临时编号，不是元素身份**——任何"先抓一批 ref 存起来后面接着点"的做法都会在跳转后集体失效。
- **★不要用可见名字自建定位符**：名字可能为空，也可能超过 **900 个 UTF-16 单元**，按名字匹配会既漏又误。要稳定就**按角色/结构定位**，或直接用一次快照里的 ref 完成整个动作链。
- **★`--selector` 快照对"还不存在的元素"立刻返回空快照，不等待**：目标元素是异步出现的页面，先 `wait` 再拍，否则把空快照误读成"页面没这个元素"。
- **★batch 一旦发生主框架导航/刷新/关页就停下并回 `aborted`**（带动作序号与跳过数）：多步脚本要按"每段一导航"切分，第一段提交表单、第二段重新拍快照再点；首次错误即停，`--continue` 等于把 `stopOnError` 关掉、失败条目仍会让命令非零退出。
- **★batch 的边界是刻意收窄的**：只接受 click/clickCoords/type/press/hover/scrollIntoView/drag/select/fill/resize/wait/evaluate/close/batch，**不允许 open/navigate/snapshot**；`existing-session`（含接管用户 profile）**不支持 batch**；`--actions-file`/stdin 上限 **1,000,000 字节**；嵌套 `targetId` 冲突在**任何动作执行前**即拒绝（`ACT_TARGET_ID_MISMATCH`）。
- **★重复快照会标注增量**：同一文档再拍一次 AI/角色快照，新出现的 ref 行标 `[new]` 并回 `newElements`（existing-session 与 `--format aria` 不返回）——"页面变了没有"可以不比对全文，只看这个增量字段。
- **★错误码先分类再动手**：400 类（`ACT_KIND_REQUIRED` / `ACT_INVALID_REQUEST` / `ACT_SELECTOR_UNSUPPORTED`）是自己参数写错，重试无用；403 类（`ACT_EVALUATE_DISABLED` / `ACT_TARGET_ID_MISMATCH`）是策略/目标不允许；501 `ACT_EXISTING_SESSION_UNSUPPORTED` 说明这个模式压根不支持该调用；只有 500 `ACT_OPERATION_FAILED` 才是可考虑重拍的执行失败。
- **提升层**：工具（浏览器自动化调用契约）／可复用 Skill（失败后的重拍—重定位顺序）。触发词：refs not stable、stale axN、900 UTF-16、empty snapshot immediately、aborted、newElements、batch 白名单、ACT_ 错误码。

## r1545B-1 · 浏览器传文件是双沙箱：进只能从收件区、出只能落下载区

来源：docs.openclaw.ai `cli/browser-files-state-debugging.md`（4,362 B，2026-12-23 r1545B 实拉）。

- **上传只认两个来源**：OpenClaw 上传目录（默认 `/tmp/openclaw/uploads`）与入站媒体 `media://inbound/<name>`；**其它本地路径、符号链接、硬链接一律拒绝**。同名两文件不能放在同一层，要各自建子目录（`job-a/report.pdf`）。
- **三种上传姿势别混**：`--ref` 点开文件选择器并选文件一步完成；`--input-ref` / `--element` 直接设文件输入框；只给路径则等"下一次文件选择器"打开时才用。
- **下载只能落到下载区**：默认 `/tmp/openclaw/downloads`，输出路径必须留在该目录内；`/tmp/openclaw` 不可用时退到系统临时目录下的 `openclaw` 文件夹。`waitfordownload` 返回**最早一个还没被任何动作取走的**下载，若报"已移动/已删除"就再跑一次取下一个；**动作失败产生的文件不会出现在这里**。
- **对话框要先挂再点**：在触发弹窗的点击或按键**之前**跑 `dialog`；若已被弹窗卡住，则用 `--dialog-id` 回答（ID 在文本输出与 JSON 的 `browserState.dialogs.pending` 里）。
- **失败排查四步**：`snapshot --interactive` 取 role ref 重试 → `highlight <ref>` 确认打的是哪个元素 → `errors --clear` 与 `requests --filter api --clear` → `trace start` 复现后 `trace stop`（trace 必须留在 `/tmp/openclaw`）。`responsebody` 会截断长响应并 stderr 警告，用 `--max-chars` 放宽，JSON 里看 `truncated`。
- **判据**：自动化上传下载要按"收件区→下载区"设计，别指望任意路径读写；点击型动作失败时先换 role ref，不要反复点同一坐标。
- **提升层**：工具（上传下载围栏与调试命令）/ 工作流（弹窗与 trace 时序）/ 可复用 Skill（"先挂 dialog 再点"的操作序）。

## r1546A-3 · 浏览器故障按三层排除：CDP 不可达、导航策略、页面本身（来源：docs.openclaw.ai `tools/browser/troubleshooting`，12,620 字符，2026-12-23 r1546A 实拉；逐串命中 `start or tabs fails | OpenClaw cannot reach the browser over CDP. Fix this first` / `Only open or navigate fails | The browser works. The navigation policy or the page itself is the problem` / `All three work | The browser is healthy. Another address can still be blocked by policy` / `OpenClaw blocks private destinations by default, even without a browser.ssrfPolicy block` / `add it to browser.ssrfPolicy.allowedHostnames` / `Invalid path: must stay within output directory` / `OpenClaw never starts an attachOnly browser. It waits up to about 30 seconds` / `OpenClaw does not automatically repeat the browser action` / `Retry the inspection once with the same profile and target ID. If it still fails, run openclaw browser doctor and look at a screenshot before you restart the Gateway` / `a browser may still use the profile. Close that browser and check the profile's Chromium lock` / `Port is in use for profile ... but not by openclaw`）

- **★三条命令定层**：`start` → `tabs` → `open https://example.com`。**`start` 或 `tabs` 失败 = CDP 不可达，先修这个**；**只有 `open`/`navigate` 失败 = 浏览器是好的，问题在导航策略或页面本身**；三条都通 = 浏览器健康，但**换一个地址仍可能被策略拦**——"刚才那个站点能开"不能推"现在这个也能开"。
- **★私有地址默认就是拦的**：即使没配 `browser.ssrfPolicy` 也拦私有目的地；放行要显式加 `browser.ssrfPolicy.allowedHostnames`；`dangerouslyAllowPrivateNetwork: true` 只在对环境有信任时开。被拦的典型形态是 `ERR_BLOCKED_BY_CLIENT` 拦截页。
- **★输出目录不许穿符号链接**：`Invalid path: must stay within output directory` 说明输出路径里有符号链接，改成**解析后的真实路径**（macOS 的 `/tmp`、`/var` 别名除外）。
- **★两种"没起来"要分开**：`attachOnly` 的浏览器**从不代启**，最多等约 30 秒，连接被拒就自己起；限流 429 **不会自动重放**动作，按错误里给的延迟等，或等一个 session 释放。
- **★检查超时但截图正常 ⇒ 别急着重启**：用**同 profile、同 target** 只重试一次，仍失败就跑 `browser doctor`，**先看截图**再决定重启网关。
- **★profile 被占用会挡住 reset/delete**：拒绝移动数据说明还有浏览器在用该 profile，关掉它并检查 Chromium 锁；**机器改过名之后旧锁同样会挡**。`Port is in use ... but not by openclaw` 表示回环端口被自己的 CDP 服务占了，该 profile 应设 `attachOnly`。
- **提升层**：工具（CDP/策略/锁的区分）／工作流（分层排障顺序）／可复用 Skill（"先证链路再用链路"的排除法）。

## r1546B-1 · 浏览器按"要什么证据"选引擎：隔离 profile、你已登录的会话、轻量引擎各有硬边界（来源：docs.openclaw.ai `tools/browser/lightweight`（10,559 字符）与 `tools/browser/existing-session`（6,456 字符），2026-12-23 r1546B 实拉；逐串命中 `OpenClaw does not download, launch, or bundle either engine` / `Keep a Chromium profile for visual work, PDF output, and sites that need full browser support` / `Disconnecting loses all pages, so do not use this profile to keep logins` / `PDF, downloads, uploads, dialogs, emulation, logs` / `The Lightpanda engine is AGPL` / `If your deployment excludes copyleft software, do not select this engine` / `The agent acts inside your signed-in browser session. This is riskier than the isolated openclaw profile` / `Use it only when you are at the computer to approve the attach prompt`）

- **★三种浏览器身份，先选身份再谈配置**：`openclaw`（托管 Chromium，独立数据目录与 CDP 端口，**隔离**）、`remote`（给定 CDP URL）、`user`/`existing-session`（接你自己已登录的 Chrome/Edge/Brave，通过 Chrome DevTools MCP）。删除 profile 是把本地数据目录移进回收站，不是清缓存。
- **★轻量引擎是"文本与 DOM 专用"**：Lightpanda / Kitesurf 要自己跑、自己起端点（`attachOnly: true`），**OpenClaw 不下载不启动**；支持导航/标签/文本/`refs: "aria"` 快照/点击输入等，**不支持 PDF、下载、上传、dialog、emulation、日志**。所以**视觉活、PDF 输出、需要完整浏览器的站点必须留一个 Chromium profile**——用轻量引擎跑这些不是慢，是根本不支持。
- **★轻量 profile 不能存登录**：断开即丢所有页面，**别拿它维持登录态**；Kitesurf 上游无鉴权，部署到公网要自己加防护，别把服务令牌塞进 CDP URL。
- **★授权风险要写进判断**：用 Lightpanda 前先看许可（AGPL，排除 copyleft 的部署不许选；改并在网络上提供服务还要按 AGPL 第 13 条处理）。
- **★借用自己的登录会话=把风险搬进你的账号**：`existing-session` 在你的已登录浏览器里动作，**比隔离 profile 危险**，**只在人在电脑前能确认附加提示时用**；非默认 Chrome 用 `userDataDir` 指定，并在该浏览器里打开 `chrome://inspect/#remote-debugging` 启用远程调试。
- **判据**：先问"这一步要什么样的证据"——要真实登录态用既有会话（有人在场）；要渲染保真用 Chromium；只要文本与 DOM 结构才换轻量引擎。**提升层**：工具（引擎能力矩阵）／工作流（选型顺序）／可复用 Skill（"能力边界先于性能"选型表）。

## r1549C-2 · 浏览器里的凭证：默认不给、受限策略强制关掉、审批闸也不管浏览器工具（来源：docs.openclaw.ai `gateway/cli-backends` §Claude browser tools and 1Password sign-in，25,751 B，2026-12-23 r1549C 实拉；逐串命中 `The bundled backend does not enable it` / `appends --chrome to the launch args` / `OpenClaw forces --no-chrome on runs with a restricted tool policy` / `Its exec policy does not gate the browser tools; use a before_tool_call plugin to restrict them` / `Someone must be at the Gateway host to approve credential use`）

- **★浏览器自动化默认是关的**：要让 CLI 后端驱动 Chrome（含用 1Password 自动填登录），得自己注册一个 CLI 后端插件、在启动参数里**追加 `--chrome`**；内置后端不会替你打开。
- **★受限策略会把它强制关掉**：工具策略受限的回合，框架**强制 `--no-chrome`**——这不是配置错，是设计。→ 判据：收紧工具策略后"浏览器突然不能用了"，先看是不是被这条压掉了。
- **★审批闸不管浏览器工具**：`exec` 策略**不 gate 浏览器工具**，要拦只能写 `before_tool_call` 插件。→ 判据：以为"命令都要审批所以点不了事"是错的，浏览器动作是另一条路。
- **★凭证使用必须有人在机器前批准**：原话是"必须有人在 Gateway 主机上批准凭证使用"。→ 判据：无人值守场景不要开这条通道；与 r1505A-1 的"人在场才用已有登录档"是同一条纪律的两端（那条讲选 profile，本条讲开不开浏览器通道）。
- **判重**：`--no-chrome` / `--chrome` 全库 0 命中；与 r1505A-1 重叠约 40%（都涉及"人在场"），独有增量是**开关位置与三层闸门的分工**（插件参数 / 受限策略强制 / before_tool_call）。
- **提升层**：工具（开关与闸门落点）／工作流（凭证动作的人工批准点）。触发词：`--chrome`、`--no-chrome`、before_tool_call 管浏览器、approve credential use。

## r1550A-2 · 浏览器自动化的取权限粒度在"标签组"，不在 profile：暂停活不过重启，选组模式才是可撤销的授权（来源：docs.openclaw.ai `tools/chrome-extension`，15,513 B，2026-12-23 r1550A 一手实拉；逐串命中 `Selected tabs exposes only tabs in the OpenClaw tab group` / `Pauses end when you restart Chrome` / `Fresh automatic pairings use All tabs` / `ready means the extension is connected, not that it can access any tabs` / `Not available: incognito tabs, internal pages such as chrome:// and chrome-extension://, existing blank tabs, and other tabs without a usable URL` / `Only one client can intercept requests in a tab` / `Clients share pause-on-attach; the latest change wins` / `After a dropped connection, take a fresh snapshot before you use refs` / `Failed commands are not repeated`）

- **★两档授权模型**：**All tabs** 暴露该 profile 全部可用标签（弹窗里"本页暂停/本页允许"是临时开关，**Chrome 一重启就失效**）；**Selected tabs** 只暴露落在 OpenClaw 标签组里的页，移进=授权、移出=撤销——要可审计、可撤销的授权，用选组模式，别用暂停开关。
- **★配好不等于能访问**：`ready` 只表示扩展连上了，不代表有任何标签权限；`storeInstallRequests=missing/foreign/invalid` 与 `storeDiscovered` 也不证明连接可用。→ 判据：报告"浏览器已就绪"之前必须**列一次可操作标签**。
- **★天然不可用的页面**：隐身窗口、`chrome://` / `chrome-extension://`、空白页、无可解析 URL 的页；`file://` 还要 Chrome 侧单独允许。→ 判据：别把"打不开"一律当脚本 bug，先判页面类型。
- **★多客户端共用一个标签就互相踩**：同一标签**只能有一个客户端拦截请求**；**暂停-附着是共享状态，后改的赢**；一端导航会让另一端的元素引用全部失效。→ 判据：并发自动化要么各占标签、要么串行；掉线/导航后**先重新快照再引用**，失败的命令不做自动重放（重放可能双击）。
- **提升层**：工具（浏览器授权粒度）／工作流（并发协作纪律）。触发词：tab group、Selected tabs、pause-on-attach、CDP ref 失效、ready 不等于可用。

## r1552A-3 · 点击超时但元素在快照里＝新标签页视口零尺寸，resize 后再点；executablePath 只影响"它自己启动的"浏览器（来源：docs.openclaw.ai `tools/browser/chromium-browsers.md`，3,116 B，2026-12-23 r1552A 一手实拉；逐串命中 `If clicks time out even though the element is in the snapshot, the new tab may have a zero-size viewport` / `resize 1280 720 --target-id TAB_ID` / `only affects browsers that OpenClaw launches, not existing-session or remote CDP profiles` / `PLAYWRIGHT_BROWSERS_PATH=0` / `.local-browsers`）

- **★"元素在快照里却点不动"有专门一种病因：视口零尺寸**。新开的标签页可能拿到 **zero-size viewport**，元素算得出位置却落不进可点区域，于是点击超时——**重试、换选择器、加等待全无效**。处置：拿 `open` 返回的 `TAB_ID` 先 `resize 1280 720 --target-id TAB_ID`，再点一次。→ 判据：快照有、点击超时，先量视口再怀疑元素。
- **★`executablePath` 的生效边界：只对"它自己拉起的浏览器"有效**。`existing-session`（接管你已登录的浏览器）与**远端 CDP profile** 都不受它影响——想换这两个场景里的浏览器，只能改会话来源本身，改配置没用。
- **★找不到浏览器时按平台清单自查**：macOS 看 `/Applications`、`~/Applications`；Linux 看 `/usr/bin`、`/snap/bin`、`/opt/google`、`/opt/brave.com`、`/usr/lib/chromium`、`/usr/lib/chromium-browser`，外加 Playwright 托管的那份（`PLAYWRIGHT_BROWSERS_PATH` 或 `$XDG_CACHE_HOME/ms-playwright`，默认 `~/.cache/ms-playwright`）；**`PLAYWRIGHT_BROWSERS_PATH=0` 指已安装 Playwright 包内的 `.local-browsers`**。→ 判据："自动检测选错/选不到"先对着这份清单查，别先改配置。
- **★带界面是为了手动登录，无人值守就该用默认托管 Chromium**：headed profile 要 display，且会用自己的数据目录、**不继承你已登录的 Ardia/浏览器会话**；无人值守跑批用默认托管 Chromium，别拿 headed profile 冒充"有登录态"。
- **提升层**：工具（resize/target-id、executablePath 边界、检测目录清单）／工作流（浏览器点不动的分诊顺序）。触发词：zero-size viewport、点击超时、resize --target-id、executablePath、PLAYWRIGHT_BROWSERS_PATH、自动检测不到浏览器。

## r1587C-6 · 记住的 tab 不在了就报缺，不许把动作重放到别的 tab（来源：openclaw releases 2026.12.19 §Browser and Computer Use；逐串命中 `Keeps browser actions on the tab your session last used, even if another session uses a different tab in the same profile` / `reports the missing tab without repeating the action elsewhere` / `clears the saved selection and retries the action once without a specific tab`）

- **同一个 profile 里别的会话在用别的 tab，不影响本会话记住的 tab**；没有记忆时采用 profile 默认。
- **浏览器还在、记住的 tab 没了 → 报 missing tab，绝不换别处重放动作**；若浏览器是被 OpenClaw 之外停掉的 → 清掉已存选择、无指定 tab 重试一次。
- **判据**：删掉记住的 tab 再发动作，应报错且其他 tab 未被操作。
- **与“借不抢”条分工**：那条管借用户标签页的流程，本条管会话级 tab 记忆与失效处置，重叠约 20%。
- **提升层**：工具（浏览器自动化）／可复用 Skill（tab 记忆检查）。触发词：remembered tab、missing tab、profile default、不重放、clears the saved selection。

## r1588C-4 · 同一 agent 沙箱里新开 chat 或 job 不得把已在跑的浏览器任务连接挤掉：按任务隔离会话（来源：openclaw releases 2026.12.20 §Browser and Computer Use；逐串命中 `Keeps a browser task connected when another chat or job starts in the same agent’s Docker sandbox.`）

- **故障形态**：在同一个 agent 的 Docker 沙箱里，另开一个聊天或定时任务启动 → 原来那个浏览器任务**掉线**（新任务重启/抢占了浏览器进程或 profile）。
- **规则**：沙箱内浏览器连接按**任务/会话**隔离（各自 endpoint 或引用计数），新任务不得踢掉旧任务；否则并行自动化会互相踩。
- **判据**：同一沙箱并发两个任务各开一个页面，互不影响；若你的实现是「一个沙箱一个浏览器全局单例」，就要排队而不是抢占。**判重**：沙箱 浏览器连接 0 命中。与 r1586 系列「tab 缺不重放」（r1587C-6）分工：那条管标签页消失后的重试，本条管**并行任务之间的连接隔离**。重叠约 15%。
- **提升层**：工具（沙箱浏览器多路复用）／工作流（并行任务隔离）。触发词：browser task connected、Docker sandbox、another chat or job starts、连接被挤掉。

## r1595B-6 · web_fetch 静默返回「Loading…」要当失败：换浏览器渲染或文档 provider，重试跳过带自定义头的请求（来源：openclaw releases 2026.12.12 §Browser and Computer Use（PR #217313）；逐串命中 `web_fetch silently returning ‘Loading…’ on some JavaScript pages / suggest using the browser or retry through your configured provider / This retry skips requests with custom headers`）

- **事实**（#217313）：部分 JavaScript 页面会让 `web_fetch` **静默返回「Loading…」**；现在会识别并建议改用浏览器或经配置的 provider 重试；即便短小的完整页面也可能每个缓存窗口触发一次额外请求；**带自定义请求头的请求会跳过这次重试**。
- **★判据：抓到的可能是「加载中的壳」不是正文**——① 像 `Loading…` 这种占位文本要当失败信号，别当正文去总结；② 给替代路线（浏览器渲染 / 文档 provider），而不是重试同一个坏结果；③ 重试划边界：只对无自定义头的请求做、受缓存窗口约束。
- **提升层**：工具（web_fetch 失败识别）/ 工作流（抓取回落链）。触发词：silently returning Loading…、JavaScript pages、suggest using the browser、retry through your configured provider、skips requests with custom headers。

## r1596C-5 · 浏览器快照要服从节点上限，截了内容必须标明「有省略」（来源：openclaw releases 2026.12.18 §Browser and Computer Use（PR #225989）；逐串命中 `default AI browser snapshots ignoring the node limit you set / Snapshots now indicate when they leave content out`）

- **事实**（#225989）：AI 浏览器默认快照此前忽略用户设置的节点上限；已修——**超出被省略时会明确标出**。技术细节：`--limit` 统计节点（带不带引用都算），但不为 AI 快照设新的默认上限。
- **★判据：截断要留痕**——① 用户设了上限就照办；② 省略了内容必须让读的人知道「这不全」，否则把残页当全页做判断；③ 分清「每次传入的 limit」与「全局默认上限」两回事。
- **提升层**：工具（快照参数）/ 输出校验（截断标注）。触发词：browser snapshots ignoring the node limit、indicate when they leave content out、--limit counts nodes。

## r1596C-6 · 列窗口/查光标成功后可直接复用同一张桌面截图去点；失败、换图、有输入或切屏则必须重截（来源：openclaw releases 2026.12.18 §Browser and Computer Use（PR #228835）；逐串命中 `click using the same desktop screenshot after successfully listing windows or checking the cursor without taking another image / Failed checks, new images, input or switching screens still require a fresh screenshot`）

- **事实**（#228835）：agent 在**成功列出窗口**或**检查光标**之后，可以直接用**同一张桌面截图**点击，不必重新截图；但**检查失败、来了新图、有输入、切换屏幕**时仍必须用新截图。
- **★判据：截图复用要有前提条件**——① 只是只读核对（列窗/查光标）且成功、画面没动 → 同一张图可以接着点，省一步；② 一旦有输入、换图、切屏或核对失败，旧图的坐标就不再可信，必须重截；③ 别把「可以复用」泛化成「一直用旧图」。
- **提升层**：工具（桌面操作省步）/ 工作流（截图失效条件）。触发词：same desktop screenshot、listing windows or checking the cursor、require a fresh screenshot、switching screens。

## r1597C-5 · 快照文本脱敏不等于没泄露：截图像素与链接目的地仍可能带出密码和验证码（来源：openclaw releases 2026.12.16 §Security and Privacy（PR #222600）；逐串命中 `Masks copies of detected passwords, one-time codes and payment details in browser snapshot text and labels. Screenshot pixels and link destinations can still reveal them.`）

- **事实**（#222600）：浏览器快照会把检测到的**密码、一次性验证码、支付信息在文本与标签里打码**；但**截图像素与链接目的地仍可能泄露它们**。
- **★判据：脱敏要按"载体"逐个堵**——① 文本快照打码后，**别把原样截图直接外传/贴进上下文**（像素里仍有）；② 带凭据的 **URL（token/otp 参数）**要剥掉再引用或分享；③ 上线前自测三种载体：文本、图像、链接，缺一项都算没脱干净。
- **提升层**：安全边界（多模态脱敏）/ 工具（浏览器快照）。触发词：browser snapshot text and labels、Screenshot pixels and link destinations、still reveal them。

## r1598C-6 · 页面导航或被替换后，新页面不得复用旧 MCP App 连接、不得接收其待定回复；重试去 Control UI 或重启应用（来源：openclaw releases 2026.12.16 §Plugins and Integrations（PR #223459）；逐串命中 `Stops a replacement page from using an MCP App’s connection or receiving its pending replies after navigation`）

- **事实**（#223459）：页面**导航或替换**之后，**替换后的页面不能再使用 MCP App 的连接、也不能接收它的待定回复（pending replies）**；需要重试时到 Control UI 里重试，或重新启动独立应用。
- **★判据：连接与待定回调要绑定到「同一个页面实例」**——① 页面已经不是原来那个了，旧连接与旧请求的回包就属于另一个上下文，继续交付等于串台或泄漏；② 导航即失效：旧页面的句柄、订阅、待回复全部作废；③ 恢复路径要写清楚：换页后重试或重启应用，而不是让旧页面「等着收」。
- **★自查**：嵌入式 WebView 或自定义页面的 postMessage/RPC 通道，绑定页面实例 ID 或 generation；导航后递增 generation，旧 generation 的回包直接丢弃。
- **提升层**：安全边界（UI 上下文隔离）/ 工具（连接生命周期）。触发词：replacement page、MCP App’s connection、pending replies、navigation、Control UI、relaunch。
