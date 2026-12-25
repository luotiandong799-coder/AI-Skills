---
name: browser-automation
description: "浏览器与网页自动化统一入口（合并 stealth-browser、smooth-browser 与 wb-browser-reuse）。当需要打开网页、填表、抓取网页数据、测试站点、登录后复用会话、绕过反爬/Cloudflare/验证码、跑无头自动化，或复用用户已登录的真实浏览器时使用：内置 agent-browser（默认）→ 持久登录 profile → 本地反检测脚本 → 真实登录态桥接 bsk → 云端浏览器代理。"
version: 2.9.16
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
- **从源码构建扩展、打通 daemon↔Edge 连接**（WXT 构建 exit 0 但 dist 缺 html、daemon 起不来、浏览器掉线、扩展侧载）→ 读 `bsk-local-build-and-connect`（2026-09-19 实战沉淀：根因是 pnpm hoisted linker + 需清 `.wxt`；daemon/Edge 进程需脱离任务树防回收）。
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

## 四、任务粒度：给目标，不给步骤

无论走哪条通道，指令粒度决定成功率：

- ✅ 好：「在 LinkedIn 找 5 个 Amazon 的 SDE，返回主页链接」「查 iPhone 17 在 Amazon 的价格」
- ❌ 太细：「点搜索按钮」——过度指挥，把决策权收走了
- ❌ 太粗：「找适合我们公司的软件工程师」——这是目标不是任务，需自己先拆成可执行子任务

**结构化输出**：需要可解析结果时给 schema，而不是让它写一段话。纯取数且已在正确页面时用 `extract`（不走 agent 步数，更省更快）；需要先导航/交互再用 `run`。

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

## 六、云端通道（smooth.sh，可选）

仅当 `smooth` CLI 已安装且账号有余量时使用；提供 `create-profile` / `start-session --url` / `run --metadata --response-model` / `extract` / `evaluate-js` / `live-view` / `close-session` 等命令，支持 `--json`。
**若未安装或余额不足 → 直接用上面的本地通道，不要为了用它去装依赖。**

## 七、反模式
- 简单取页面却启动重通道（云端付费 / 反检测脚本），费钱且慢
- 命中反爬先换 IP / 上代理，却没检查是否是选择器或等待时机写错
- 一个会话塞多个不相关任务，状态互相污染
- 任务指令写到"点第几个按钮"这种粒度，或反过来只说一个宏大目标
- 登录态不保存，每次都重新登录（还触发风控）
- 会话不关，留着僵尸会话占额度、状态不落盘
- **碰用户已开的浏览器不先借标签、用完不还，或编造 tab ID**（见 5.1）
- **试图用参数 / 改浏览器设置绕过确认开关，或在用户拒绝后重复请求人助**（见 5.2 / 5.3）
- **导航完就宣布任务完成**，或失败后换后端绕限制、在同种失败上死循环（见 5.3）

## 八、站点专用适配器模式（site adapter · 来自 bb-browser/bb-sites 的方法论，非照搬）

**何时写适配器**：通用抓取（web-scrape / agent-browser）能稳定拿到结构化数据 → 不写；只有「某站点高频、需复用登录态、要 JSON 而非 Markdown、且通用通道常被反爬/反解」时才值得沉淀一个**站点专用适配器**。

**一个适配器 = 一个 JS/py 函数，在真实浏览器页内 `eval` 执行，返回结构化 JSON**（不返原始 HTML）。元信息 `@meta` 规范（直接复用 bb-sites 约定）：

```javascript
/* @meta
{
  "name": "platform/command",
  "description": "一句话",
  "domain": "www.example.com",
  "args": {"q": {"required": true, "description": "查询词"}},
  "capabilities": ["network"],
  "readOnly": true,
  "example": "bsk eval '<adapter>'"
}
*/
async function(args){ if(!args.q) return {error:'Missing arg: q'};
  const r = await fetch('/api/x?q='+encodeURIComponent(args.q), {credentials:'include'});
  return r.ok ? await r.json() : {error:'HTTP '+r.status, hint:'登录态失效?'}; }
```

**复杂度分档（自动选方案，依站点 API 复杂度）**：

| Tier | 认证方式 | 做法 | 例 |
|---|---|---|---|
| 1 | 仅 Cookie | 页内 `fetch()` 直调 `credentials:include` | Reddit/GitHub/V2EX |
| 2 | Bearer + CSRF | `eval` 里从 `document.cookie` 取 token 手动拼 header | Twitter/Zhihu |
| 3 | 请求签名（X-s 等） | 调页内 Pinia/Vuex store action，或拦截 XHR 抓 response | 小红书 |

**决策树**：`fetch` 直调能拿数据 → T1；复制 network 抓到的 header 后能拿 → T2；都不行但站点 Vue+Pinia → T3；全不行 → 退回 UI 操作（click/scroll）+ 读结果，**不做 adapter**。

**执行位**：适配器在真实浏览器页内跑 → 用五（bsk）的 `bsk evaluate` 执行（见 bsk 技能 §11）。headless 通道（agent-browser）也能 eval 但**无登录态**，只适合 T1 公开 API。

**私有适配器收纳**：放 `~/.workbuddy/browser-adapters/<platform>/<command>.js`，同名覆盖社区版，不入仓（含登录态/私有站点）。

## 九、站点任务自动路由（统一执行顺序）

用户说「查 XX 站的热榜 / 搜 XX」时，按此顺序短路，命中即停、不并行试多通道：

```
1. 专用 Skill（已有针对该站/该任务的技能，如 wechat / wb-media-forensics）→ 直接用
2. Workflow（已沉淀的可复用工作流）→ 用
3. MCP（如 playwright / westock / neodata 等专用数据 MCP）→ 用
4. 真实浏览器站点适配器（bb 范式：复用你登录态、返 JSON）→ bsk eval 跑适配器
5. 通用浏览器（agent-browser / web-scrape）→ 无登录态需求的取数/取正文
6. 新建（以上都不行才考虑写新适配器/新 Skill；先走 §八 决策树，别一上来就造）
```

**路由判据**：要登录态 + 要 JSON + 高频 → 4；纯公开取数/取正文 → 5；有现成专用工具 → 1/2/3。判据不清时问「要不要你的登录态、要不要结构化数据」。

## 十、执行前检查（含 Windows CDP / Profile 兼容性检测）

动手前必查，失败早停别硬冲：

- **浏览器在跑？** 复用真实浏览器前先 `bsk status --json`，看 `browsers` 非空；**本沙箱 `tasklist` 看不到用户进程，以 bsk 状态为准**（勿用 tasklist 判）。
- **登录态有效？** 别假设「用户登录过 = 能访问」；先 `bsk evaluate "document.cookie.includes('session')"` 或导航一次实测，再下结论（实测 Agent Window 登录态 ≠ 用户标签登录态）。
- **Profile 可复用？** Windows 上 Edge/Chrome 的 User Data 目录（`%LOCALAPPDATA%\Microsoft\Edge\User Data\Default` / `...\Chrome\User Data\Default`）可被 CDP 复用；bsk 已封装，勿自己起 `--remote-debugging-port=0.0.0.0` 的裸 Chrome（暴露风险）。
- **目标站点反爬等级？** 先看通用通道是否够；被拦再上适配器/反检测，最后才云端。
- **写权限？** 私有适配器目录 `~/.workbuddy/browser-adapters` 不存在先建；别写进技能仓库（含登录态）。

## 十一、失败降级策略（失败不出新 Skill）

任一层失败，**降级而非新建**：

```
T1 fetch 失败 → T2 补 header → T2 失败 → T3 store action → T3 失败
→ 退回 UI 操作(click/scroll)+读结果（bsk 路径）
→ 仍不行 → 通用浏览器 agent-browser / web-scrape
→ 仍不行 → request-help 交人（登录/CAPTCHA/OTP）
→ 全部失败 → 如实报告，不编造「已完成」，不为此新建 Skill
```

铁律：导航/点击本身不算完成（同 §5.3）；同种失败不换后端绕限制死循环；不伪造成功。

## 十二、安全规则（高风险浏览器工具 · 强化 §5.4）

- **daemon 默认 loopback**：bb 类 daemon 默认绑 `127.0.0.1`（bsk 用 52800 loopback）。**禁止绑 `0.0.0.0` 或开远程 CDP**，除非用户显式要做 Tailscale/ZeroTier 远程且已知风险；一旦远程必须显式配对 + 确认。
- **外部动作需确认**：发消息/提交/付款/删东西等写操作，走 request-help 或扩展确认开关（锚定在 Agent 够不到处，prompt/参数盖不掉）。
- **隐私不落盘**：不枚举历史/书签/密码/自动填充；适配器只回结构化业务数据，不 dump cookie/ token 全文；审计日志不含输入值与截图。
- **用完清理**：session stop 归还标签；私有适配器与登录态留本地不入仓；不 `rm` 运行时文件。
- **本地优先**：数据不出机器，远程模式须用户选定 daemon。

## 十三、未来 GitHub 浏览器项目学习机制（复用 co-learn 纪律）

再来类似 bb-browser/bb-sites 的 GitHub 项目，按此判是否融入：

1. **先查功能位重叠**：本仓库浏览器能力 = browser-automation(入口) + bsk(真实浏览器) + web-scrape(取正文) + playwright MCP + media-forensics。**重叠 >60% 即不新建 Skill**，只吸收独有点。
2. **看有没有 llms.txt / 机器可读索引**：有则直拉，成本低一数量级（co-learn 铁律）。
3. **独有点判定**：只落「WB 现有能力没有」的方法（如 bb 的 site-adapter 范式、Tier 决策树、network 逆向流程）——且落进已有技能对应功能位，不另开文件。
4. **不照搬、不装 npm 包当 Skill**：方法论蒸馏进 SKILL.md；要真用某 CLI 走 MCP/命令接入，不在仓库里复制其源码。
5. **落地后必跑**：52 文件 PyYAML 机检（CRLF/STRAY_CR/FFFD/desc≤1024）+ repo↔live sha256 一致。

---

## r1059A · 代理凭据的优先级链与"只解码一次"（来源：agent-browser.dev/proxy 6,182B / `1d4c8ed4a519`，2026-12-03 r1059A 实拉；逐串命中 `AGENT_BROWSER_PROXY takes precedence over standard proxy variables` / `percent-decoded once` / `so p@ss is written p%40ss and a literal percent is written %25` / `A + stays a literal +` / `If the decoded bytes are not valid UTF-8, the entire credential is kept as written` / `The response should show the proxy egress address`）

- **★专用代理变量压过通用变量，回退链要背下来**：`AGENT_BROWSER_PROXY` > `HTTP_PROXY`/`HTTPS_PROXY`；bypass 同理 `AGENT_BROWSER_PROXY_BYPASS` > `NO_PROXY`；SOCKS 走 `ALL_PROXY`。→ 判据：**环境里同时存在两套代理变量时，先看专用变量**——否则会误判"代理没生效"。
- **★URL 内嵌凭据只做一次百分号解码**：`p@ss` 必须写成 `p%40ss`、字面 `%` 写 `%25`，`+` 保持字面 `+`；解码后不是合法 UTF-8 就整串按原样保留，不二次解码、不猜。→ 判据：**凭据里出现 `%` 或 `+` 时，先确认是"编码值"还是"字面值"**，二次解码会把密码悄悄改错。
- **★代理是否生效必须实测出口，不看配置**：`open https://httpbin.org/ip` + `get text body`，返回的应是代理出口地址而不是本机地址；bypass 用 `localhost,127.0.0.1,*.internal.com` 逐项列全，内网域名漏一个就会出现"外网通、内网挂"。
- **★代理密钥不进配置与日志**：凭据走环境变量/密钥库，不写进 `agent-browser.json`、`args` 或仓库；HAR 与网络日志可能包含带代理鉴权的请求，按敏感文件处理。
- **提升层**：工具（代理链）/ 工作流（出口验证）。触发词：AGENT_BROWSER_PROXY precedence、percent-decoded once、p%40ss、literal plus、invalid UTF-8 kept as written、httpbin/ip、egress address、NO_PROXY。

## r1059A · CA 证书的互斥矩阵与重载语义（来源：同上 `agent-browser.dev/proxy`；逐串命中 `cannot be combined with --profile, --cdp, --auto-connect, providers, Lightpanda, or --ignore-https-errors` / `The same certificate content reuses the current browser even when supplied from a different path` / `A different certificate or --no-ca-cert relaunches Chromium without restarting the daemon` / `a selection given on the command line stays in effect for the session until close, including across daemon restarts` / `read never launches or relaunches a browser because of these options`）

- **★`--ca-cert` 有六类互斥对象**：`--profile`、`--cdp`、`--auto-connect`、providers、Lightpanda、`--ignore-https-errors` 都不能同时用。→ 判据：**浏览器信任只覆盖"自己启动的 Linux Chromium"**；接入别人的浏览器就换用该通道自己的信任链，别指望注入 NSS。
- **★同内容换路径复用，换内容才重启**：同一张证书从不同路径给进来仍复用当前浏览器；内容不同或 `--no-ca-cert` 会重启 Chromium，但**daemon 不重启**。→ 判据：**"证书换了"不等于"会话没了"**，不必重建整个会话；反之也别以为换路径会重载。
- **★`read` 的 CA 选择是会话级状态**：命令行选定后跨 daemon 重启保持，直到 `close`；`--no-ca-cert` 或 `--use-system-ca false` 才关闭；`read` 不会因为这些选项启动或重启浏览器。→ 判据：**一次选择会延续到后续 read**，临时信任要显式收回。
- **★HTTPS 被代理拦截时，双件套一起给**：`--proxy` + 代理自己的 `--ca-cert`；缺失就证书链失败。→ 判据：**不要用 `--ignore-https-errors` 当解法**——那是关校验，不是信任代理 CA。
- **提升层**：工具（证书装载）/ 工作流（信任生命周期）。触发词：--ca-cert conflicts、--profile、--cdp、--auto-connect、providers、Lightpanda、--ignore-https-errors、same content reuse、relaunch without daemon restart、until close。

## 合并说明
原 `stealth-browser`（本地反检测四层 + 脚本）与 `smooth-browser`（云端自然语言代理 + 会话纪律 / 结构化输出 / live-view）是同一功能位的两个重复技能 → 合并为 v1.2.0：**保留 stealth 的全部脚本与反检测能力，同时把 smooth 的会话纪律、任务粒度原则、结构化输出与人工接管流程吸收进来**。
2026-09-19 再把 `wb-browser-reuse`（腾讯 BrowserSkill 方法论蒸馏）并入本技能 v2.0.0：它覆盖的是同一功能位下的第五条路径「复用你已登录的真实浏览器」，与已有四条路径共享触发词空间（「浏览器自动化 / 抓网页」），独立成 skill 会造成路由二义。并入后**其五条方法论（借不抢 / 确认锚定 / 类型化人助 / 本地优先 / 观测-动作纪律）原样保留**，见五；`browser-automation` 自此是浏览器自动化的**唯一入口**，bsk 的命令细节由 `bsk-drive-logged-in-browser` 及其分册 `system/bsk-drive-logged-in-browser/references/bsk-official-semantics.md` 承载（2026-12-02 原 `system/browser-skill` 并入）。
三个旧目录已删除（git 历史可回溯）。常规任务仍优先用内置 `agent-browser`。

> 激活策略：按需启动（仅浏览器/网页任务加载，非常规任务默认不加载）。

## r1059B · Firefox 的"不可用"是平台级的：Windows 禁自启、Snap 不支持、Zen 只做兜底（来源：agent-browser.dev/engines/firefox 9,533B / `682a878c34bb`，2026-12-03 r1059B 实拉；逐串命中 `Owned Firefox launches are disabled on Windows because its DevTools transport cannot isolate local accounts` / `The Snap package is not supported because it cannot use temporary profiles` / `Zen is only a fallback: an installed Firefox always wins, and an explicit --executable-path bypasses discovery entirely` / `requires Firefox 150 or newer`）

- **★Windows 上不要规划"自启 Firefox"**：受管启动在 Windows 被禁用，原因是其 DevTools 传输**无法隔离本地账户**；Windows 走 Chrome，Firefox 只在 macOS/Linux 自启。→ 判据：**这是平台隔离能力缺失，不是配置问题**——换 flag 不会解锁，别在 Windows 上反复试。
- **★Snap 版 Firefox 不可用**：Snap 无法使用临时 profile，直接用会失败；改用 Mozilla tarball 并 `--executable-path` 指过去。→ 判据：**同一"Firefox 150+"在不同分发形态下能力不同**，版本号满足不等于可用。
- **★Zen 只做后备，显式路径优先于一切**：装了 Firefox 就永远选 Firefox；Zen 仅在 PATH/标准位置被发现时兜底；`--executable-path` 直接绕过发现。→ 判据：**"装了 Zen 却跑成 Firefox"是预期行为**；要强制 Zen 必须给显式路径。
- **提升层**：工具（引擎可用性判定）/ 工作流（跨平台选型）。触发词：owned Firefox launches disabled on Windows、cannot isolate local accounts、Snap not supported、temporary profiles、Zen only a fallback、explicit executable-path bypasses discovery、Firefox 150。

## r1059C · 实时预览的帧投递三档：要"最新画面"就接受丢帧，要"逐帧完整"就付往返延迟（来源：agent-browser.dev/streaming 12,743B / `73f62007a22c`，2026-12-03 r1059C 实拉；逐串命中 `Frames are delivered latest-first` / `the server holds only the newest frame` / `skipped instead of queued` / `opt into ack pacing` / `keeps at most one frame in flight` / `Acks are cumulative` / `under one frame is in flight at a time` / `Send {"type":"config","pacing":"push"}`）

- **★默认 push 是"最新帧优先"，中间帧直接丢**：服务端只保留最新一帧，发送时读取；上一帧还在写时产生的帧被跳过而不是排队，应用层永不积压。→ 判据：**看实时画面要的是"现在的页面"，不是"每一帧历史"**；要求不丢帧就必须换 ack pacing。
- **★ack pacing 用带宽换新鲜度**：客户端回 `{"type":"ack","seq":N}`，服务端最多一帧在飞；未确认期间新帧互相替换，卡顿十秒后恢复拿到的是当前页而不是十秒历史。ack **累积**（确认新 id 覆盖更旧）；客户端停止 ack 只是停止收帧，`status/tabs/url/console` 仍走独立有序通道。→ 判据：**ack 的代价是"一帧传输 + 一个往返"**，带宽延迟积大于一帧的链路会跑不满；代理链路必须逐跳转发 renderer 的 ack，代理自己生成 ack 会让远端继续积压。
- **★`maxFps` 与 pacing 是两个独立维度**：`maxFps` 1–120（0=不限）只限速率，pacing 限在飞量；受限链路通常两者都要。首帧在连接时立即发送，`config` 覆盖不到，所以要在 URL 上写 `?pacing=ack&maxFps=10`。→ 判据：**"限帧率"不等于"限积压"**，慢客户端两个都要设。
- **提升层**：工具（实时预览）/ 工作流（链路预算）。触发词：latest-first、holds only the newest frame、skipped instead of queued、ack pacing、one frame in flight、cumulative ack、maxFps 1-120、?pacing=ack、forward renderer acks。

## r1059C · 帧的大小与坐标都要按"页面真实尺寸"算，不按配置视口（来源：同上 `agent-browser.dev/streaming`；逐串命中 `quality 80 costs about 54 KB per frame, quality 20 about 25 KB, and quality 20 at 640x360 about 9 KB` / `AGENT_BROWSER_STREAM_QUALITY` / `scale it by the latest frame's metadata.deviceWidth and metadata.deviceHeight` / `Do not scale by viewportWidth and viewportHeight from the status message` / `seq` / `keeps climbing across browser relaunches`）

- **★带宽预算有实测锚点**：1280×720 下 quality 80 ≈ **54 KB/帧**、quality 20 ≈ **25 KB/帧**、quality 20 + 640×360 ≈ **9 KB/帧**；`AGENT_BROWSER_STREAM_QUALITY`（0–100）/`_MAX_WIDTH`/`_MAX_HEIGHT` 按 daemon 设。→ 判据：**实时预览是持续计费**——按帧率×单帧大小先算预算，再决定画质，不要先开最高档再看卡不卡。
- **★输入坐标按 `frame.metadata.deviceWidth/deviceHeight` 缩放**：这是页面真实尺寸；`status.viewportWidth/Height` 是**配置视口**，浏览器实际内容区可能更小。→ 判据：**用错基准会让点击整体偏移**，越靠边缘越明显；映射前先取最新帧的 metadata。
- **★`seq` 单调且跨浏览器重启继续递增**：客户端用它做 ack 与乱序判断，不能假设"重启归零"；`metadata.timestamp` 是采集时刻，和绘制时刻相减得到**帧龄**，这是受限链路上真正该盯的指标。→ 判据：**"画面在动"不等于"画面是新的"**；用帧龄而不是帧率判断实时性。
- **提升层**：工具（流参数与坐标）/ 工作流（带宽预算）。触发词：54 KB per frame、quality 20、640x360 9 KB、STREAM_QUALITY、deviceWidth、deviceHeight、not viewportWidth、seq monotonic across relaunch、frame age。

## r1060A · batch 的"默认继续"、provider 的停机语义、Lightpanda 能力矩阵与 a11y 审计实现（来源：agent-browser.dev/commands 69,267B / `c3c37068380b`、providers/browser-use 3,147B / `3ab320fb6b54`、providers/browserless 1,733B / `2e08771acc60`、engines/lightpanda 3,255B / `69d48fba4d9b`，2026-12-03 r1060A 实拉；逐串命中 `Stop on first error (default: continue all commands)` / `does not make output safe for secrets` / `run the command outside the batch instead` / `limited to 18 seconds, with up to 4 more seconds for cleanup` / `the outcome is unknown` / `does not treat 404 as proof of a successful stop` / `Not supported` / `vendored engine works without a CDN request and runs under strict page CSP` / `page-provided window.axe values remain intact`）

- **★`batch` 默认不是 fail-fast**：不加 `--bail` 时**一条失败也会继续跑完剩余命令**，最后才汇总。→ 判据：多步操作里后一步依赖前一步产物时必须显式 `--bail`，否则"填了空表单还点了提交"这类连锁副作用会照样发生。另：`close --all` / `quit --all` / `exit --all` **禁止放进 batch**，必须在批外单独执行；全局 flag（`--init-script`、`--enable`）只能放外层，放 item 里不生效。
- **★`--omit-command` 只隐藏命令、不脱敏输出**：它把每个 item 的 command 数组换成稳定的零基 `index`，但 `type` 回显键入文本、`get value`/`eval` 可能返回输入值。→ 判据：**它不是 secret 保护开关**；要传密码就用 auth vault 或环境变量，别把"日志里看不到命令"当成"日志里看不到密码"。stdin JSON 模式适合运行时拼装命令，`--json` 输出为结果数组。
- **★云 provider 的停机是"远端确认制"，不是本地 close 成功**：Browser Use 整套 setup 预算 **18s**（创建 10s + CDP attach 8s），每次 stop 最多 4s；创建在拿到 browser id 前失败 = **outcome unknown**，必须先去云控制台看是否已创建再重试。stop 连续 404 **不等于已停**；`close` 只有在云端确认 stopped 后才算成功，失败会保留 session id 以便重试同一浏览器，且**在 pending 释放前禁止新 launch**。Browserless 侧默认 `TTL=300000ms`、`stealth=true`，`BROWSERLESS_API_URL` 可指向自建/区域端点。→ 判据：**云浏览器按"远端资源"管理**——计费与泄漏点在远端，本地进程退出不代表会话结束；daemon 异常退出要去控制台手动停。
- **★Lightpanda 是"能力子集换速度"，不是 Chrome 替代**：扩展、持久化 profile、storage state、文件访问、headed 全部**不支持**，截图取决于其 CDP 实现；与不支持 flag 组合会返回明确错误。定位是高并发抓取/CI/低内存。→ 判据：**要登录态、扩展、可视化调试就别选它**；同一脚本换引擎前先跑一遍能力清单，别把"命令相同"当成"语义相同"。
- **★a11y 审计是内置 axe、按 frame 私有分片合并**：引擎随包内置，**不发 CDN 请求**，在严格页面 CSP 下也能跑；按 frame tree 分别跑私有 partial audit 再合并序列化结果，**不通过页面消息传递**，所以页面自带的 `window.axe` 不被覆盖；iframe 违规保留 frame selector 路径；仅 CDP 可用（Safari/iOS/Ladybird WebDriver 不支持）；`--json` 的 `target` 是嵌套数组，用于表达 shadow DOM 边界与多 frame 入口。→ 判据：**审计结果要按 selector 路径回放到具体 frame/shadow 根**，只取规则名会丢失定位信息。
- **提升层**：工具（批处理/provider 生命周期/引擎选型/审计）/ 工作流（失败即停与远端资源收尾）。触发词：batch --bail default continue、omit-command not safe for secrets、close --all outside batch、18 seconds setup、outcome unknown、404 not proof、pending browser blocks launch、Lightpanda unsupported flags、vendored axe、strict CSP、window.axe intact。

## r1060B · 未知 flag 直接拒、表单先校验再写、后台标签三态（来源：agent-browser.dev/changelog 100,569B / `951ab4c7a03c`（v0.44.0 / v0.42.0 条目），2026-12-03 r1060B 实拉；逐串命中 `Unknown flags are rejected across command parsers instead of being read as selectors or file paths, or ignored` / `Arguments after -- stay literal in the CLI and MCP` / `fill, type, check, uncheck, and select check the target first and refuse with a stable code (not_editable, read_only, disabled, not_checkable, option_not_found, ambiguous, not_multiple, malformed_value) without changing the field` / `reported as a warning` / `tab keep live` / `tab keep frozen` / `daemon unfreezes a tab before any command runs on it`）

- **★拼错的 flag 现在会直接报错，不再被当成 selector/路径**：旧版把未知 `--xxx` 当普通参数吞掉，容易"命令成功但什么也没做"；现在 CLI 与 MCP 统一拒绝，`--` 之后的参数保持字面值。→ 判据：**看到参数被当数据吃掉的历史脚本要重跑**；要传以 `-` 开头的字面值必须显式放在 `--` 后。
- **★表单命令是"先校验、后写入"，错误码稳定可分支**：`fill/type/check/uncheck/select` 先检查目标，不可编辑/只读/禁用/不可勾选/选项不存在/歧义/非多选/值格式错分别返回 `not_editable`、`read_only`、`disabled`、`not_checkable`、`option_not_found`、`ambiguous`、`not_multiple`、`malformed_value`，**且不改动字段**；写入后页面又改值只报 warning。→ 判据：**自动化脚本按 code 分支（重试/换选择器/报人工），不要只看 success**；"填完再读回"仍是必要校验，warning 不算失败。
- **★后台标签有三态，冻结的标签在执行前会被自动解冻**：`tab keep live [tab]` 全速、`tab keep throttled` 回默认节流、`tab keep frozen` 暂停到切回；daemon 在**任何命令落到该标签前**解冻，会话关闭时也解冻。→ 判据：**多标签并行时"后台标签不动"可能是节流不是失效**；要后台持续跑（轮询/长任务）用 `keep live`，要省资源用 `frozen`，别用 `sleep` 硬等。
- **提升层**：工具（参数契约/错误码/标签调度）/ 工作流（并行标签编排）。触发词：Unknown flags rejected、arguments after -- literal、not_editable、option_not_found、ambiguous、not_multiple、malformed_value、without changing the field、tab keep live、tab keep frozen、unfreezes before command。

## r1060C · 抓取走三层降级并记住成功层：直连 → 页内 → 命令重放（来源：agent-browser.dev/network 30,752B / `5c9b0d2051d8`，2026-12-03 r1060C 实拉；逐串命中 `A run tries, in order: 1. direct HTTP, with cookies from the live session 2. the same request sent from the page, which adds the browser's own headers 3. a replay of the recorded commands, which reads the request the page sends` / `The next run starts at the tier that worked` / `Each request must stay on the flow's site, whatever --allowed-domains says` / `A direct request is sent only to a public address, checked when its host resolves and again on every redirect`）

- **★同一抓取任务按"最轻可行层"降级，成功层要记住**：① 直连 HTTP（带活会话 cookie）→ ② 页面内发同一请求（自动补浏览器头）→ ③ 重放录制命令（读页面真正发出的请求）。下一轮**从上次成功的层开始**；传输错误或"被跳过"不算降级依据，只有站点侧原因（形状变了、4xx）才下移。→ 判据：**能直连就别开浏览器，直连被反爬/签名挡住再逐层加重量**；每次都从第一层重试等于白付浏览器成本。
- **★站点边界是 flow 自己记的，不是 allowlist 给的**：每个请求必须留在录制时的站点内；`flow save` 按 public suffix 记 base domain，`a.vercel.app` 不放行 `b.vercel.app`；命令重放里每个 URL 都按浏览器解析方式检查（tab/换行/控制字符藏不住 host）。→ 判据：**"allowlist 放行"≠"这个 flow 可以跨站"**，重定向出站要拒绝。
- **★直连只发公网地址，解析时与每次重定向各查一次**：解析到 loopback/私网/link-local（如 `169.254.169.254` 云元数据）直接拒绝、一个字节都不发；录制在 localhost 的 flow 只跑回环，本地 IP 的只跑本地，文件里记 `reach: loopback|local`。→ 判据：**SSRF 防护要卡"解析后的地址"而不是"域名字符串"**，DNS 重绑定与 302 都要复查。
- **提升层**：工作流（抓取分层与预算）/ 工具（flow 复用）。触发词：direct HTTP first、in-page request、replay recorded commands、starts at the tier that worked、stay on the flow's site、public address only、169.254.169.254 refused、reach loopback。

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

## r1310C-3 · 浏览器档位的三态选择：持久 profile / 每次干净 / 接管已在跑的那个，容器里只剩接管一条路（来源：同上 `docs/core/subagents.md`，SHA `e8dbc4251442995965c8fe1b5364ea295023e57c`，2026-12-14 r1310C 实拉；逐串命中 `persistent` profile stored at `~/.gemini/cli-browser-profile/` / `isolated` temporary profile that is deleted after each session / `existing` attaches to an already-running Chrome instance / `Chrome is not available inside the container` / `The agent automatically connects to Chrome on the host via host.docker.internal:9222`）

- **★先选档位再谈自动化**：`persistent`（保留 cookie/历史，适合要登录态的日常任务）／`isolated`（每次删 profile，适合干净态复现）／`existing`（接管已在跑的实例，不动用户会话）。
- **★容器里没有浏览器**：Docker/Podman 内 Chrome 不可用，只能 `existing` 连宿主 `host.docker.internal:9222`，端口写死不可改；此时任务是"接力"而不是"启动"。
- **★沙箱会改你的档位**：macOS seatbelt 下 `persistent`/`isolated` 被强制成 `isolated + headless`（profile 目录受沙箱限制），`existing` 不覆盖 → 计划里要写"沙箱下档位可能被改写"。
- **判据**：登录态任务用 `isolated` 会每轮掉登录；干净复现用 `persistent` 会把上一轮 cookie 当本轮前提。→ **提升层**：工具（浏览器会话档位）／工作流（自动化前置选择）。触发词：persistent profile、isolated、existing 接管、host.docker.internal:9222。

## r1311A-1 · 定位元素走“可访问性树优先、坐标只作末端执行器”：AX 节点 → 盒子中心 → 点击 → 定点复核，截图与裸 HTML 都是退路（来源：GitHub `browser-use/browser-use`·`skills/browser-use/SKILL.md`，SHA `a3155e104947aba8f718b0d2f82a2c94bde4ede9`，2026-12-14 r1311A 经 GitHub 工具实拉全文；逐串命中 `Prefer to find elements with the accessibility tree, not screenshots` / `cdp("Accessibility.getFullAXTree")["nodes"] has every element's role, name, and backendDOMNodeId` / `filter in Python before printing (it is thousands of nodes)` / `DOM.getBoxModel ... sum(q[0::2])/4 ... negative/oversized means scroll first` / `AX node -> box center -> click_at_xy(x, y) -> verify with a targeted js(...)/page_info() check` / `only when the AX tree lacks the element (canvas, exotic widgets); screenshot when layout or imagery matters`；全库 `getFullAXTree` 0 / `backendDOMNodeId` 0 / `getBoxModel` 0）
- **★四级优先序写死**：AX 树（角色/名称/节点 ID）→ 几何盒子中心（viewport 像素，负值或超界意味着先滚动）→ 点击 → **点完必须定点复核**（针对该元素做 `js(...)`/页面信息核对，不是截一张图就说成功）。裸 HTML 只在 AX 里没有该元素时用（canvas、怪组件）；截图只在“看布局/看图”本身是目的时用。
- **★AX 树要先过滤再打印**：动辄几千个节点，直接打印等于把上下文烧光——在脚本里按 role/name 过滤，只输出候选 3~5 个。
- **★坐标来自盒子而不是猜**：以模型目测估算坐标是常见错法；坐标应当由节点几何算出来，才有“点击落了空还是点歪了”的可判定性。
- **判据**：同一个元素，你能说出“它在 AX 里的 role+name”吗？说不出就说明你还在靠截图猜。→ **提升层**：工作流（元素定位链）／工具（可判定点击）。

## r1311A-2 · 标签页所有权协议：你/用户/别人三类 owner，交付标签要“标记”才留，归还只在整活收尾且无待批事项（来源：同上；逐串命中 `list_tabs() shows each tab's owner: "you", None (the person's; switch_tab() takes it) or "taken" (another agent's, off limits)` / `Errors such as tab-closed or tab-taken say what to do next` / `Parallel agents and sub-agents each prefix commands with their own BH_OWNER=<name>` / `mark_tab(tab, "deliverable") ... ("handoff": they should act in it now)` / `Call release_tabs() only when the whole task is finished and no follow-up or approval is pending` / `Nothing closes by itself`；全库 `mark_tab` 0 / `release_tabs` 0 / `tab-taken` 0）
- **★三态 owner 决定“能不能碰”**：`you`（自己开的，随便动）／`None`（用户本人开的，`switch_tab` 才算借到）／`taken`（别的 agent 正占着，越界就是打架）。并行 agent 各自带自己的 owner 前缀，同名等于共享标签。
- **★留下什么靠显式标记**：`deliverable`＝用户该留着看的结果页；`handoff`＝用户现在就该在里面操作。**不标记的，收尾时一起关掉**——"没有任何东西会自己关"。
- **★归还的时机是判据**：整任务结束、且**没有后续动作、没有待批事项**才 `release_tabs()`；有一步等着用户确认就归还，等于把还没走完的流程拆了。
- **★前台化要用户开口**：`activate_tab` 只在用户要求看时调；为了"看得清"自己把窗口提到前台＝抢焦点，与“不打断用户”直接冲突。
- **与既有条分工**：bsk 条讲“借不抢”的单用户语义；本条补**多 agent 并行的所有权状态机与标记/归还判据**，重叠约 35%。→ **提升层**：工作流（并行浏览协作）／可复用 Skill（标签页协议）。

## r1311A-3 · CDP 权限收窄的天花板必须写在纸上：白名单能挡误触，挡不住同机对手；“减速带不是安全边界”（来源：同上；逐串命中 `BH_CDP_DENY=tokens` / `only allowlisted CDP domains/methods` / `refuses sessions on devtools:, chrome:, extension and browser-UI targets` / `limits uploads/downloads to BH_UPLOAD_DIR/BH_DOWNLOAD_DIR` / `It is a speed bump, not a security boundary` / `the real value is only safe if the swap happens outside Chrome and responses never echo it`；全库 `speed bump` 0 / `BH_CDP_DENY` 0）
- **★收窄清单可照抄成模板**：只放白名单域与方法；禁掉能取响应体/请求体/cookie 的方法（`Fetch`、`Tracing`、`IO`、`Security`、`openDevTools`、`createBrowserContext`、`setAutoAttach`）；拒绝对 `devtools:`、`chrome:`、扩展、浏览器 UI 这些 target 开会话；上传下载限目录；事件流丢掉带额外信息的 `*ExtraInfo`。
- **★但必须同时声明它的上限**：页面 JS 仍能读到“页面自己看得到的东西”，同机能改 Chrome 的人就能绕过——所以它是**减速带**，作用是挡误触与顺手外带，不是隔离。
- **★真正的安全靠“换在外面、回声为零”**：敏感值在浏览器进程之外替换、且任何响应都不把它回显，才谈得上安全；把密钥塞进页面变量再用 CDP 收窄来“保护”，是自欺。
- **判据**：写权限模式时同时写两行——拦住了什么、**拦不住什么**。只写前者，等于把减速带当城墙。→ **提升层**：工具（权限模式设计）／可复用 Skill（安全边界声明模板）。触发词：BH_CDP_DENY、speed bump、allowlisted CDP、devtools target 拒绝。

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
- **r1587C-6** 记住的 tab 不在了就报缺，不许把动作重放到别的 tab（来源：openclaw releases 2026.12.19 §Browser and Computer Use；逐串命中 `Keeps browser actions on the tab your session last used, even if another session uses a different tab in the same profile` / `reports the missing tab without repeating the action elsewhere` / `clears the saved selection and retries the action once without a specific tab`）→ 全文见 references/knowledge-base.md §r1587C-6；本行仅留路由。
- **r1588C-4** 同一 agent 沙箱里新开 chat 或 job 不得把已在跑的浏览器任务连接挤掉：按任务隔离会话（来源：openclaw releases 2026.12.20 §Browser and Computer Use；逐串命中 `Keeps a browser task connected when another chat or job starts in the same agent’s Docker sandbox.`）→ 全文见 references/knowledge-base.md §r1588C-4；本行仅留路由。
- **r1595B-6** web_fetch 静默返回「Loading…」要当失败：换浏览器渲染或文档 provider，重试跳过带自定义头的请求（来源：openclaw releases 2026.12.12 §Browser and Computer Use（PR #217313）；逐串命中 `web_fetch silently returning ‘Loading…’ on some JavaScript pages / suggest using the browser or retry through your configured provider / This retry skips requests with custom headers`）→ 全文见 `references/knowledge-base.md` §r1595B-6；本行仅留路由。
- **r1596C-5** 浏览器快照要服从节点上限，截了内容必须标明「有省略」（来源：openclaw releases 2026.12.18 §Browser and Computer Use（PR #225989）；逐串命中 `default AI browser snapshots ignoring the node limit you set / Snapshots now indicate when they leave content out`）→ 全文见 `references/knowledge-base.md` §r1596C-5；本行仅留路由。
- **r1596C-6** 列窗口/查光标成功后可直接复用同一张桌面截图去点；失败、换图、有输入或切屏则必须重截（来源：openclaw releases 2026.12.18 §Browser and Computer Use（PR #228835）；逐串命中 `click using the same desktop screenshot after successfully listing windows or checking the cursor without taking another image / Failed checks, new images, input or switching screens still require a fresh screenshot`）→ 全文见 `references/knowledge-base.md` §r1596C-6；本行仅留路由。
- **r1597C-5** 快照文本脱敏不等于没泄露：截图像素与链接目的地仍可能带出密码和验证码（来源：openclaw releases 2026.12.16 §Security and Privacy（PR #222600）；逐串命中 `Masks copies of detected passwords, one-time codes and payment details in browser snapshot text and labels. Screenshot pixels and link destinations can still reveal them.`）→ 全文见 `references/knowledge-base.md` §r1597C-5；本行仅留路由。
- **r1598C-6** 页面导航或被替换后，新页面不得复用旧 MCP App 连接、不得接收其待定回复；重试去 Control UI 或重启应用（来源：openclaw releases 2026.12.16 §Plugins and Integrations（PR #223459）；逐串命中 `Stops a replacement page from using an MCP App’s connection or receiving its pending replies after navigation`）→ 全文见 `references/knowledge-base.md` §r1598C-6；本行仅留路由。
