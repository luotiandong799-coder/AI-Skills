---
name: browser-automation
description: 浏览器与网页自动化统一路由（合并 browser-automation 与 playwright-cli 参考）：按内置 agent-browser → 持久 profile → 反检测/Playwright CLI → bsk 真实已登录浏览器桥接（含 WXT 构建与 daemon/52800 排障）→ 云端代理逐级路由。适用：打开交互网页、填表测试、复用真实登录态、固定标签操作或处理反爬。不适用：无登录静态网页正文抓取（转 web-scrape）。
version: 3.0.1
agent_created: true
sources:
- 合并自旧 skill `stealth-browser` v1.0.0（本地四层反检测 + 8 个 python 脚本）
- 合并自旧 skill `smooth-browser` v0.1.0（smooth.sh 云端自然语言浏览器代理：会话纪律 / 结构化输出 / live-view 人工接管）
- 合并自旧 skill `wb-browser-reuse` v1.0.0（腾讯开源 BrowserSkill「借不抢」范式：标签页借用/归还、确认锚定扩展设置、类型化人助、本地优先数据边界、观测-动作纪律；2026-09-19 实拉 github.com/Tencent/BrowserSkill 的 README / `skill/SKILL.md` / `apps/extension/PRIVACY.md`）
module: OI
modules: OI,PI
---
# browser-automation（网页自动化：先选路径，再动手）
**核心判断：能静默轻量就用内置通道；被拦住才升级到本地脚本；要复用用户真实登录态走本地桥接；云端付费通道最后考虑。同一任务不要多通道并行试——浪费额度且难定位问题。**

**前置检查（2026-09-13 实测教训，两次根因修正）**：
1. `agent-browser open` 首次调用挂起超时（120s+ 被杀、无输出）的根因是 **ms-playwright Chromium 未安装**——open 会在启动时静默下载 ~500MB。用前先探针：`ls "$LOCALAPPDATA/ms-playwright"`（Windows）或 `ls ~/.cache/ms-playwright`（Linux/mac）；目录不存在/为空 → **先 `agent-browser install`（后台跑，约几分钟）再 open**，不要延长超时硬冲（违反 wb-execute-discipline 原则三）。
2. **open 前台调用容易被工具超时误杀**：冷启动 + 导航可能超过命令超时 → **用后台模式启动**（`(agent-browser open <url> > log 2>&1 &)` + sleep 后 snapshot），不要立刻下"通道不可用"结论——曾因前台超时误判为"沙箱禁浏览器"，被 example.com 探针证伪。
3. **代理兼容坑**：VPN（uniproxy 等）开系统代理时，curl 经代理可通但 Chromium 的 CONNECT 隧道被拒（ERR_TUNNEL_CONNECTION_FAILED）——客户端级不兼容，agent 侧无解，标注归属用户（开 TUN 模式 / 换节点）。

## 一、路径选择

| 任务 | 走哪条 | 成本 |
|---|---|---|
| 打开页面、取内容、截图、点选等常规操作 | **内置 `agent-browser`**（默认） | 最低 |
| 需要登录一次、后续长期复用登录态 | **本技能 Profile 持久登录**（见二） | 低 |
| 被判定为机器人 / 反爬拦截 | **本地反检测脚本**（见三） | 中 |
| Cloudflare Turnstile / JS 挑战 | `scripts/cf_bypass.py` 或 DrissionPage 自动等待 | 中 |
| CAPTCHA（reCAPTCHA / hCaptcha） | `scripts/solve_captcha.py`（需打码平台 key） | 中 |
| 需要人工接管（2FA、复杂授权） | live-view / headed 模式，用户手动完成后继续 | 低 |
| **要复用你已登录的真实浏览器、不打断你、爆炸半径收敛到一个借出的标签** | **本地桥接 bsk**（见五） | 低 |
| 自然语言驱动的复杂网页任务，且本机已装 `smooth` CLI 且有余额 | 云端 smooth 通道（见六） | 高（付费） |

**相邻技能**：
- 要的是「媒体内容本体」（反爬短链里的视频/图片、逐帧取证、无字幕视频）而不是页面文本 → 转 `wb-media-forensics`（Edge 无头取播放地址 + PyAV 抽帧 + 联络表多模态读图）。本技能只负责把页面打开、把 DOM/数据拿到；拿到播放地址之后的抽帧读图不在这里做。
- 走五（bsk 本地桥接）时需要该 CLI 的完整命令参考 → 读 `system/bsk-drive-logged-in-browser/references/bsk-official-semantics.md`（bsk 官方语义分册，2026-12-02 由原 `system/browser-skill` 技能无损并入）。
- **从源码构建扩展、打通 daemon↔Edge 连接**（WXT 构建 exit 0 但 dist 缺 html、daemon 起不来、浏览器掉线、扩展侧载）→ 读 `browser-automation（含 local-build-and-connect.md）`（2026-09-19 实战沉淀：根因是 pnpm hoisted linker + 需清 `.wxt`；daemon/Edge 进程需脱离任务树防回收）。
- 只要页面正文转 Markdown / 批量列表页结构化字段，且不需要交互 → 转 `web-scrape`（本地抓取引擎，三档难度 + `--fields`）。

**升级顺序不可跳级**：遇到失败先怀疑选择器 / 等待时机 / 会话态，再考虑上反检测，最后才上云端。

## 二、登录与会话持久化（先 headed 登录，后 headless 复用）

```bash
# 1) 打开可见浏览器，用户手动登录
python scripts/stealth_session.py -u "https://target.com/login" -s sitename --headed
# 2) 登录成功后保存会话
python scripts/stealth_session.py -u "https://target.com" -s sitename --headed --save
# 3) 之后无头复用
python scripts/stealth_session.py -u "https://target.com" -s sitename --load
```
会话存于 `~/.workbuddy/browser-sessions/<sitename>.json`；登录尝试记录在 `attempts.json`。

**会话纪律（来自 smooth 通道的强项，通用适用）**
- **一个网站一个 profile，命名要有含义**（如 `github-account`、`shop-work`），并把「哪个 profile 对应哪个站点」写进记忆，下次直接复用，不重复登录
- **会话是资源，用完必关**；关闭后等 5 秒再复用 profile，确保 cookie 与状态落盘
- **浏览器状态 ≠ 代理记忆**：同一会话连续跑多个任务时，cookie/URL 保留，但**上一步的结论不会自动带过去**，需要显式传入（把上一步结果作为变量写进下一步指令）
- **同一会话一次只跑一个任务**；要并行就开多个会话、每个交给一个子 agent，且**会话由主 agent 创建分配**，不要让子 agent 自己建

**注意与五的区别**：本节的 profile 是**自管浏览器 + 自己保存的登录态**；如果目标站点必须用**用户当前正在用的那个浏览器里已有的登录态**（扫码登录、企业 SSO、内网站点、二次验证），走五，不要在这里重放登录。

## 三、本地反检测四层（脚本）

| 层 | 能力 | 脚本 |
|---|---|---|
| 反检测引擎 | puppeteer-extra-stealth、指纹伪装（WebGL / Canvas / Audio） | `stealth_session.py` |
| 挑战绕过 | Cloudflare Turnstile / JS 挑战、hCaptcha / reCAPTCHA | `cf_bypass.py`、`solve_captcha.py` |
| 会话持久化 | cookie / localStorage 存取、多 profile | `session_manager.py` |
| 代理与身份 | 轮换住宅代理、UA 轮换、时区与语言伪装 | `proxy_rotate.py` |

依赖：`puppeteer-extra` + `puppeteer-extra-plugin-stealth`、`playwright`、`undetected-chromedriver`、`DrissionPage`（`pip install undetected-chromedriver DrissionPage`）。
打码 key 存 `~/.workbuddy/secrets/captcha.json`，代理池存 `~/.workbuddy/secrets/proxies.json`。

执行策略：
1. **先静默后显示**——先 headless 试，失败或需验证码再切 headed，避免打扰用户
2. **断点续传**——长任务（>50 项）用 `task_runner.py` 记进度，跳过已完成项
3. **超时与重试**——单页默认 30 秒，失败自动重试 3 次；每 50 项落一次进度
4. **顽固 Cloudflare** 可上 FlareSolverr 容器（`localhost:8191`）

## 四、任务粒度：给目标，不给步骤（全文见 references/knowledge-base.md）

## 五、复用真实登录态（本地浏览器桥接，bsk / BrowserSkill）

适用：站点靠**用户真实浏览器里已有的登录态**才能进（公众号后台、企业 SaaS、内网系统、扫码登录、二次验证），造测试账号不可行，或用户明确要求「别打断我」。

**本节的五条是方法论铁律，不是某个 CLI 的操作手册；换实现也要守。** 实现来源：腾讯开源 `Tencent/BrowserSkill`（本地 CLI/daemon + 浏览器扩展，loopback WebSocket 默认端口 52800）。

### 5.1 借不抢：标签页显式借用 + 归还
- 动用户已开标签页必须**先 `tab borrow` 再操作，用完立即 `tab return`**；借用只在该步骤内有效，步骤结束即归还。
- **绝不编造 tab ID**、绝不跨无关任务保留一个用户标签、被拒/超时的借用**不得重复**。
- 「能碰的范围」收敛到用户明确借出的那一个；其余页面一概不碰。这把自动化的爆炸半径从「整个浏览器」压到「一个被借出的标签」。

### 5.2 确认开关必须锚定在 Agent 够不到的地方
- 借前确认与人助（human-help）的开关存于**浏览器扩展的本地设置**，默认开，且对**已有会话**同样生效。
- 旧参数 `--unattended` / `--no-confirm` / `BSK_REQUEST_HELP=off` **无法覆盖**这些设置；**绝不改浏览器存储/设置去绕过**。
- 原则：安全确认必须落在 Agent 的控制边界之外——prompt 绕不过、参数盖不住。呼应 findings-ledger「确认不可被 prompt 绕过」。

### 5.3 人助（human-in-the-loop）带类型化结果、拒绝即停
- 遇登录 / CAPTCHA / OTP / 付款确认 / 同意等阻塞步，用 `request-help` **主动暂停、交还控制权**，用户处理完再续跑。
- 结果类型化：`continued`/`completed` → 重 observe 续跑；`cancelled`/`timed_out` → **尊重拒绝、不得重复请求**；`disabled` → 不请求也不重开，改用已有登录态/可用替代。
- 铁律：**不得在同种失败上死循环、不得换后端绕过限制、不得伪造「已完成」**（导航本身不算完成）。
- 测了两次仍无进展才求人助；给出精确 prompt 与新鲜 target。

### 5.4 本地优先、数据边界清晰
- 架构：CLI/daemon + 浏览器扩展，走 **loopback WebSocket（默认端口 52800）**，全链路本地、数据不出机器；远程模式须**显式配对**，自动化数据只发往用户选定的 daemon/gateway。
- 不枚举浏览器历史 / 书签 / 保存的密码 / 自动填充；不内置分析/广告/追踪。
- 操作审计默认关；开启后记录**不含输入值与截图**，仅时间戳/工具类型/网站源/元素名（基础脱敏）/状态/错误码。
- 结论：复用真实登录态 ≠ 放任数据外泄；本地优先是隐私底线。

### 5.5 观测-动作纪律 + 会话生命周期
- 先 `observe` 取**新鲜 ref** 再交互；导航 / 大 DOM 变更即令 ref 失效，下次交互前必须**重 observe**。
- 「成功可见即停手，不刷新不复查」——避免无意义轮询与重复动作（与 `wb-debug-loop`「别在同种失败死循环」同源）。
- 会话成功**与**失败都要 `session stop`（同时归还借出的标签）；**绝不依赖空闲清理、绝不靠重启 daemon 收尾**。
- 远程/沙箱环境：复用同一 `BSK_HOME` + `BSK_AUTO_START=0`，环境不跨 shell 持久；启动失败重试一次即 `bsk doctor`，不循环启停、不删运行时文件。
- **本机实测（2026-09-19）：`tab borrow` 报 `confirmation_ui_unavailable`**（「没有用户标签页能显示借用确认框」）。已知触发场景：用户窗口不在前台、或用户标签是 Edge 重启后**恢复的旧标签**（内容脚本未注入，弹不出确认）。已验证无效的绕法：重试、`session start --no-focus` 后重试、`reload --tab-id <用户标签>`（后者直接报 `agent_window_scope`：只能操作 Agent Window 内标签，形成死锁）。**该确认是安全护栏，绝不用改设置/参数绕过**（extension 的 hint 虽然建议「关掉 Automation 设置」，但那是降护栏，不做）。未验证的候选解法：让用户在**被借标签页所在窗口**做一次交互（点该窗口 / 刷新该标签页让内容脚本注入）后重试。
- **重要观察（2026-09-19）**：**Agent Window 的登录态不保证等于用户标签页的登录态**。实测 `navigate mail.163.com` 与 `navigate mail.163.com/js6/main.jsp`（后者被重定向回登录页）均显示**未登录**，而用户自己那个标签页标题/URL 是已登录的读信页。假设（未验证）：用户标签是 Edge 重启后恢复的**冻结快照**，看着像已登录、实际会话可能已失效；也可能是多 profile 所致。结论：**别假定「用户登录过 → Agent Window 就能访问」**，先实测一次登录态再下结论。

## 六、云端通道（smooth.sh，可选）（全文见 references/knowledge-base.md）

## 七、反模式（全文见 references/knowledge-base.md）

## 八、站点专用适配器模式（site adapter · 来自 bb-browser/bb-sites 的方法论，非照搬）（全文见 references/knowledge-base.md）

## 九、站点任务自动路由（统一执行顺序）（全文见 references/knowledge-base.md）
## 十、执行前检查（含 Windows CDP / Profile 兼容性检测）（全文见 references/knowledge-base.md）
## 十一、失败降级策略（失败不出新 Skill）（全文见 references/knowledge-base.md）
## 十二、安全规则（高风险浏览器工具 · 强化 §5.4）（全文见 references/knowledge-base.md）
## 十三、未来 GitHub 浏览器项目学习机制（复用 co-learn 纪律）（全文见 references/knowledge-base.md）
## r1059A · 代理凭据的优先级链与"只解码一次（全文见 references/knowledge-base.md）
## r1059A · CA 证书的互斥矩阵与重载语义（全文见 references/knowledge-base.md）
## 合并说明（全文见 references/knowledge-base.md）
## r1059B · Firefox 的"不可用"是平台级的：Windows 禁自启、Snap（全文见 references/knowledge-base.md）
## r1059C · 实时预览的帧投递三档：要"最新画面"就接受丢帧，要"逐帧完整"就付往返延迟（全文见 references/knowledge-base.md）
## r1059C · 帧的大小与坐标都要按"页面真实尺寸"算，不按配置视口（全文见 references/knowledge-base.md）
## r1060A · batch 的"默认继续"、provider 的停机语义（全文见 references/knowledge-base.md）
## r1060B · 未知 flag 直接拒、表单先校验再写、后台标签三态（全文见 references/knowledge-base.md）
## r1060C · 抓取走三层降级并记住成功层：直连 → 页内 → 命令重放（全文见 references/knowledge-base.md）
## r1208B · 标签页故障要分“渲染器崩了、连不上、在后台”三种，别都报成超时（全文见 references/knowledge-base.md）
## r1283C-1 · 浏览 agent 的三条硬指标：会「不动」、整段轨迹单次判、记住最初请求（全文见 references/knowledge-base.md）
## r1308B-1 · 浏览器 agent 两种执行形态：逐步选动作 vs 长驻 REPL（全文见 references/knowledge-base.md）
## r1308B-2 · 超时边界决定“什么必须能重建”：杀整棵进程树，文件与浏览器状态存活（全文见 references/knowledge-base.md）
## r1310C-3 · 浏览器档位的三态选择：持久 profile / 每次干净 /（全文见 references/knowledge-base.md）
## r1311A-1 · 定位元素走“可访问性树优先、坐标只作末端执行器”：AX 节点 →（全文见 references/knowledge-base.md）
## r1311A-2 · 标签页所有权协议：你/用户/别人三类 owner，交付标签要“标记”才留（全文见 references/knowledge-base.md）
## r1311A-3 · CDP 权限收窄的天花板必须写在纸上：白名单能挡误触，挡不住同机对手（全文见 references/knowledge-base.md）
## r1339B-1 · 浏览器供应商只有一个槽位：同名再注册也算冲突（全文见 references/knowledge-base.md）
## r1339B-2 · 浏览器绑定「确切的活会话」：重载/分叉得全新浏览器状态（全文见 references/knowledge-base.md）
## r1339B-3 · 浏览器客户端串行挂在「Agent 已创建」上：连不上就创建/恢复即失败（全文见 references/knowledge-base.md）
## r1339B-4 · 附加忙就「这一轮没有浏览器」且不重试；重载 provider（全文见 references/knowledge-base.md）
## r1505A-1 · 代操作浏览器按"人是否在场"选模式：默认隔离档、人不在走扩展（全文见 references/knowledge-base.md）
## r1517B-3 · 读要绑定"那一页的那一版"，探活超时不等于会话已死（全文见 references/knowledge-base.md）
## r1524B-3 · 凭证不走命令行、填表前再验一次现场：进程列表会泄露参数（全文见 references/knowledge-base.md）
## r1534B-2 · 端到端自动化要有"取证清单"而不是截图：每道 lane 自报是否达预期（全文见 references/knowledge-base.md）
## r1540C-1 · 浏览器快照 ref 不跨导航有效：失效就重拍，别按显示名自建定位符（全文见 references/knowledge-base.md）
## r1545B-1 · 浏览器传文件是双沙箱：进只能从收件区、出只能落下载区（全文见 references/knowledge-base.md）
## r1546A-3 · 浏览器故障按三层排除：CDP 不可达、导航策略、页面本身（全文见 references/knowledge-base.md）
## r1546B-1 · 浏览器按"要什么证据"选引擎：隔离 profile、你已登录的会话（全文见 references/knowledge-base.md）
## r1549C-2 · 浏览器里的凭证：默认不给、受限策略强制关掉、审批闸也不管浏览器工具（全文见 references/knowledge-base.md）
## r1550A-2 · 浏览器自动化的取权限粒度在"标签组"，不在 profile（全文见 references/knowledge-base.md）
## r1552A-3 · 点击超时但元素在快照里＝新标签页视口零尺寸，resize 后再点（全文见 references/knowledge-base.md）

## bsk 已登录浏览器实操排障与 Playwright CLI 补充（合并自 bsk-drive-logged-in-browser v1.4.0 及 playwright-cli）

- **bsk（BrowserSkill）真实登录桥接要点**：daemon 必须常驻后台（端口 `52800`），同轮连续操作合并链式调用；借用标签必先显式查询编号（禁凭记忆猜 tab ID），任务结束（含中途失败）显式 `session stop` 并归还借出标签；React 受控输入（如收件人框）按原生事件注入；WXT 扩展本地构建、掉线重连与缺 HTML 排障全量手册见 `references/bsk/original-SKILL.md` 与 `references/bsk/bsk-official-semantics.md`。
- **Playwright CLI 快照与进阶参考**：调用 `playwright-cli snapshot` 默认落盘 `.playwright-cli/page-*.yml`（非 stdout，须读最新文件或传 `--filename`）；请求拦截 Mock、登录态 `storage-state`、Trace 追踪与录屏配方见 `references/playwright-cli/`。

## 2027-01-02 回归 · 交还给调用方的浏览器句柄不得在 finally 里先 quit（smart_login 静默登录返回死 page）

- **硬规则**：`smart_login()` 这类要把浏览器实例交还给调用方继续使用的函数，成功 `return page` 时必须跳过关闭；`page.quit()` 只放在失败或未复用分支（try/except 之后显式关闭，或用 keep 标志控制），禁止 `try: ... return page; finally: page.quit()`。调用方拿到句柄后仍必须能读 `page.url` / `page.title` 并继续操作。
- **根因**：Python 的 `finally` 在 `return` 求值后、返回前必然执行；原 Step 1「复用已有 session」与 Step 2「静默自动登录」两条成功路径都会先 `quit()` 掉 headless 浏览器再把已关闭的 page 交出去，调用方随即访问页面即报错，而 attempts.json 却已记为 success。回归：`scripts/test_smart_login.py` 用 DrissionPage stub 断言成功返回的 page `quit_count == 0`、失败/异常路径仍各关闭 1 次（成功路径通过只证明句柄仍存活）。

```bash
python3 system/browser-automation/scripts/test_smart_login.py
```
