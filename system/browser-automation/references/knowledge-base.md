# 知识库（学习轮沉淀）

> **[kb-split-v4] 2026-12-26 两层索引改造**：原有 53 节 / 94,941 B 正文已**逐字外置**到 `kb/` 下 2 个分片（单片 ≤60,000 B，节不被切断），本文件只保留原始说明 + 分片索引。原文字未改、只换路径。

## 分片索引

| 片 | 文件 | 节数 | 字节 | 首节 | 末节 |
|---:|---|---:|---:|---|---|
| 1 | `kb/001.md` | 36 | 59,931 | r1208B · 标签页故障要分“渲染器崩了、连不上、在后台”三种，别都报成超时（来源：Op | 十、执行前检查（含 Windows CDP / Profile 兼容性检测） |
| 2 | `kb/002.md` | 17 | 35,090 | 十一、失败降级策略（失败不出新 Skill） | r1552A-3 · 点击超时但元素在快照里＝新标签页视口零尺寸，resize 后再点；ex |

## 四、任务粒度：给目标，不给步骤

无论走哪条通道，指令粒度决定成功率：

- ✅ 好：「在 LinkedIn 找 5 个 Amazon 的 SDE，返回主页链接」「查 iPhone 17 在 Amazon 的价格」
- ❌ 太细：「点搜索按钮」——过度指挥，把决策权收走了
- ❌ 太粗：「找适合我们公司的软件工程师」——这是目标不是任务，需自己先拆成可执行子任务

**结构化输出**：需要可解析结果时给 schema，而不是让它写一段话。纯取数且已在正确页面时用 `extract`（不走 agent 步数，更省更快）；需要先导航/交互再用 `run`。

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
