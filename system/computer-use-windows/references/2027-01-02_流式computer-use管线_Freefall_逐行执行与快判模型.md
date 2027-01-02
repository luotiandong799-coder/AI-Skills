# 2027-01-02 · 流式 computer-use 管线：门控屏幕帧流 × 逐行下发（StreamGuard）× 快判模型五问 × 风险门与流并行

> 来源：GitHub `walidboulanouar/freefall`（2027-01-02 GitHub 工具实拉：48,957★ / 7,935 forks / MIT / 主要语言 Python / 建库 2026-12-15）。实读 HEAD：`README.md`（63,513B，blob `d7f736c9`）、`src/freefall/brain/stream_guard.py`（5,235B，blob `8a2cc5c1`）、`src/freefall/decide/base.py`（9,440B，blob `26de0a00`）、`src/freefall/decide/__init__.py`（blob `45f76703`）。线索：微信视频号「柚子Ai情报局」《12月收官，AI开源项目飙升月榜》第 03 名「开源语音屏控代理 +46,675」（只取到封面+描述，视频正文未取到）——封面的「说话即可操控屏幕，自由接入主流模型」与 freefall 自述 "Talk, it clicks" / "works with any model" 对上。

## 一、管线总览：五段都在流上跑

README「How it works」原图：`Screen stream (change-gated, timestamped)`（屏幕一变才送帧，带时间戳）＋语音 partial transcript → Planner（**one command per line**，一行一条命令）→ Safety gate（rules + risk + confirmation）→ Executor（mouse and keyboard）→ 新帧回流。语音另走快判 Decision model（for me? done? risky?）再进 Planner / Safety gate。人这一路两条：Esc 两次停一切；动鼠标或打字即暂停。

「Why it feels fast」四条原文（作者自测、单次测量不是基准）：
- **Continuous screen, not screenshot turns**：屏幕一变就送帧，不等「截一张图→问一次」这一轮。
- **Commands dispatched line by line**：第一行 click 在模型还在写第二行时就执行。
- **Quick judgments on a decision model**：是/否、选一个这类小问题给专用快判模型，不塞给 planner；同一张截图 5 个 typed judgment 736 ms（OpenAI Decisions API）对 2,619 ms 首 token（Responses API）。
- **Risk checks overlap with streaming**：每行一到就评风险，不等整段回复写完。

延迟账（README）：模型首 token 中位 1.2 s（Gemini 3.1 Flash Lite / OpenRouter）；像素点击还要等一次安全判定 ~0.4 s（OpenAI Decisions API）；普通文本框打一行字本地判、微秒级；不经模型的即时命令（scroll down / next tab / press cmd+t / 一次 "again" 15 秒内重复上次滚动）23 ms p50 / 27 ms p95。

## 二、快判契约：有界、类型化的 Question → Answer（decide/base.py）

`Question(name, kind ∈ predicate|choice|score, instructions, options?, levels?)`，一次给若干问、一问一答（predicate→概率，choice→选项，score→0..levels-1 可小数；levels 2–10）。后端可换：OpenAI Decisions API、Gemini Decisions API、structured（任意 provider 的结构化输出）、Jev、自托管 nemotron、离线本地启发式 `local`——契约统一。

标准五问（原文要点）：

| 问 | 类型 | 判什么 |
|---|---|---|
| addressed_to_agent | predicate | 这段语音转写是给电脑助手的指令，还是背景说话 / 打电话 / 跟别人说话 |
| target(options) | choice | 用户说「这个 / 那个」时指屏幕上哪个候选元素 |
| step_done | predicate | 看最新截图，「文本里描述的期望效果」发生了吗；text 尾部附 `Lines that ran (oldest first)`（最近 12 条已确认命令的 JSON，密码 / 卡号经 scrub_secrets 成占位） |
| risk(levels=5) | score | 只有 发消息 / 邮件 / 帖子、删文件或数据、购买支付、输密码或凭据 判 High；其余一律 low，哪怕改了东西（打开、导航、滚动、普通输入、改草稿、保存、关窗退出、拖拽、复制粘贴） |
| needs_replan | predicate | 看最新截图 + 计划：屏幕变化（弹窗、报错、登录墙、换了 app）是否让剩下的步骤作废 |

settle 三问（动手前先问「现在能不能动」，由代码按答案决定动手或等）：page_loading（还在转圈 / 半张 / 灰块占位？报错页算 No）、sheet_opening（弹窗 / 菜单卡在半开半关？）、agent_acting（对面的 AI 还在打字 / thinking / 有 stop 按钮？）——每问只问一件事。

**fail-closed 两条路**（同一文件）：
- 后端答复但不可用（错误状态、无 JSON、空 / 缺答案、类型错、越界）→ `MalformedDecision`：安全门**去问用户**，不回落离线检查；消息不携带回复正文与 URL，只留状态码。
- 408 / 429（非无额度）/ 5xx → `ProviderError`（可重试、尊重 Retry-After，门用离线检查）。402 或 429 insufficient_quota（余额 / 额度类）→ 仍按 MalformedDecision 问人——等下去不会有钱。

## 三、逐行下发：StreamGuard 的「每条已执行行只跑一次」（stream_guard.py，128 行）

docstring 原文说的问题：planner 的回复按 text delta 到达，brain 每收齐一行就执行；传输层可能重复投递同一块、乱序、断线重连或一轮重试从头再写——没有 guard，解析器会再看见一次 `click 10 20` 就点第二次。

规则（照代码）：
1. 后端产出带位置的 `Delta(text, offset, attempt)`；同 offset 同文本 → 丢（repeats++）；同位置文本不同 → `_stop("the same part of the reply arrived with different text")`。
2. offset 超前（前面有洞）→ 进 `_pending` 等洞补齐（`MAX_PENDING=256`，超了 `_stop("too many chunks out of order")`），补齐后 `_drain()`。
3. `attempt` 变大（重试 / 重连）→ 新 attempt 必须与「已经跑过的文本 self.text」前缀一致，只放行超出部分；不一致 → `_stop("the model started its reply over with different lines")`，置 `diverged` 并停本轮——让 planner 重新看屏幕，而不是「旧计划半份 + 新计划半份」都跑。
4. 旧 attempt 迟到的块 → 计数后丢；负 offset → 停。
5. 纯 `str` delta（无位置）原样放行：模型可能故意写两遍同一行（scroll down，再 scroll down）。——所以幂等不在命令层做 de-dup，在**流层做位置对账**。

## 四、安全门与打断（README §Safety）

- **Esc 两次**（1 秒内）停一切并释放按住的键；`--live` 若监听不了这个按键就拒绝启动。
- **人的输入优先**：CLI 与 App 的 Drive / Dry-run 模式，动鼠标或打字即停；Background 模式（默认）不抢指针，可边干活边用别的 app，Esc×2 仍停；辅助指针（手柄 / 头控）可在 Settings > Safety > Pointer tolerance 设 Assistive，免指针漂移误停。
- **只问不可逆**：发消息 / 邮件、删除、购买支付、输凭据，以及退出 app、关窗 / 关标签，先问；Settings 可关掉这些确认，但**登录、签名、支付永远问**，Cmd+Q / Cmd+W 也永远问。
- **密码不进帧**：密码与安全字段的值永不读、永不送；App 与 Windows / Linux X11 客户端把密码管理器桌面窗口的可见部分涂黑（1Password、Bitwarden、KeePassXC、Dashlane、LastPass、Proton Pass、Keychain Access 及系统密码窗），可关；浏览器扩展弹窗与 Linux Wayland 不管。
- **打的字不进日志**：只在内存里给当前任务用；日志与历史只留长度与类型（如 `[typed 12 chars: password]`）。
- **无遥测**：计时日志只在本地 `runs/`；帧只发给你选的模型方。**MCP 只绑 127.0.0.1 且要 bearer token**。
- 三档模式：Dry-run（只出计划，不点）/ Background（在目标 app 内做，指针不动）/ Drive（真键鼠，须在 Settings 显式开）；命令行默认 dry-run，`--live` 要确认。

## 五、验收口径（README §How we test）

- 每个数字都来自仓内一条命令，可自己重跑；没测的格子写 `not measured yet`，不手填。
- **通过 = 查 app 真实状态**（一条带正确文本的笔记存在 / 某设置是开的 / 页面存了），不是「模型说 done」。
- 表里写明：100-case macOS 真机套件（`scripts/e2e_suite.py --backend tart --live --provider <model> --json`）各格 not measured yet；离线 scripted agent 跑同一套 100/100（验证的是套件与 loop，不代表模型水平）。每步耗时 = 从「模型规划所看的屏」到「动作后屏变了」的中位毫秒（含模型时间），`--json` 打印 `p50.step_ms` 与 `pass_rate`。
- CI 每次 main 变更在 macOS / Windows / Linux 三平台跑。

## 六、判重与在本库怎么用

- 全库检索（2027-01-02，main 28191af7）：`StreamGuard` 0、`needs_replan` 0、`addressed_to_agent` 0、`change-gated` 0、`逐行下发` 0、`快判模型` 0；「急停 / 人工接管」「执行确认四步循环」「高危动作单独执行」已有（本 SKILL.md），讲的是单步确认与急停，不讲「边生成边执行的位置对账」与「快判问题清单 / 风险五档」。
- 与本技能 §执行确认四步循环 的分工：那条管单步 observe→确认→做→验；本条管**流式**下的顺序、幂等与快判分工。
- 落库：`system/computer-use-windows`（PI/OI/SI）「流式 computer-use 管线」小节。要在本库 / 豆包接 GUI 循环或官方 Computer Use 时照做：
  1. 「是不是对我说的 / 点哪个 / 做成了吗 / 风险多高 / 要不要重规划 / 页面还在加载吗」做成固定问题集给便宜快判（本地规则或小模型），不塞给主 planner；
  2. 风险分只把四类不可逆动作判 High（发送、删除、付款、凭据），其余低——减少确认疲劳；
  3. 边生成边执行必须配 offset+attempt 位置对账，`diverged` 就停本轮重看，不跑半份计划；
  4. 判 done 看最新截图 + 已跑行列表，不信模型自称；decider 给不出合法答案就 fail-closed 问人；
  5. 日志只记「打了几个字、什么类型」，密码 / 安全字段不进帧、不进日志。
- 不适用：照搬它的 macOS SwiftUI 客户端、OpenAI / Gemini Decisions API 账号或具体 provider 名；也注意它 macOS 全量、Windows / Linux 仅 preview（v0.6.0 MSI 未签名）——学机制，不搬实现。
