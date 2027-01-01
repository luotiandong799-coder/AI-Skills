# 知识库镜像 · 模型可见文本分配

> **[kb-split-v2] 2026-12-26 两层索引改造**：原有 52 节 / 100003 B 正文已**逐字外置**到 `kb/` 下 2 个分片（单片 ≤60000 B，节不被切断），本文件只保留原始说明 + 分片索引。查法：先在本表定位片号 → `Grep` 该片 → 读 1 节。原文字未改、只换路径。

## 分片索引

| 片 | 文件 | 节数 | 字节 | 首节 | 末节 |
|---:|---|---:|---:|---|---|
| 1 | `kb/001.md` | 28 | 59,316 | r1344C-1 · 单个工具的用法写进它自己的 schema description，不写 | r1568B-2 · 引用的"出处"是有寿命的：来源标识两分钟过期、被编辑即作废（来源：do |
| 2 | `kb/002.md` | 24 | 40,755 | r1572C-1 · 凭据有两种交付姿态，只有一种真的不进模型可见文本（来源：docs.op | r1601B-7 · 预对话表单是硬门：必填填完 Start Conversation 才激 |

## r1528C-1 · 让"第二个和第一个人一样"：一致性靠喂料阶梯，不靠种子；基线全枚举 + 单一增量放尾句
- **阶梯是五级，成本递增**：提示基线 → 参考图 → 风格引用 → 控制图 → 训练模型（`the rising order of durability`）。判据：**先用最便宜的一级**，只有参考图撑不住规模（同一角色跨数百张、四人以上同框、每条都要同一画风）才训练；一次性任务上训练是浪费。
- **种子不传递一致性**：`it reproduces one generation and transfers nothing`。种子只用于把"同一个提示"再摇一次，别拿它当"保持一致"的手段。
- **模型之间没有记忆，"同上一条"等于没说**：`there is no memory between calls; restate the baseline in full each time`。每次都要把"不许变"的项全枚举：主体几何、机位高度与角度、主体在画面中的大小与位置、光向、每个命名子元素及其位置、按名或 hex 的调色板、嵌入文字。→ 判据：看不清的色号枚举不出来，先看基线图再写。
- **单点变化放最后一句，前面逐字节不动**：`Write out everything that must not change, then put the single change in a final clause`；同一批多条只改那一句。**全员都要变的**（换装、剪发）不算 delta：先当 hero 的 delta 跑一次、批准为新基线，再把集合锚到新基线，否则参考图与枚举描述的是两种样子。
- **永远锚到同一基线，不要串联输出**：`Chaining a set output to output: drift compounds`。第 N 条要用第 1 条（已批准基线）当参考，不是用第 N-1 条。
- **与 §r1485B（渐进摘要）/ 上下文类条分工**：那条管文本层压缩，本条管多模态生成层的"同一性"怎么锁。
来源：GitHub `scenario-labs/skills`·`skills/scenario-consistency/SKILL.md`（SHA `d5febb3ff43f7b64a387ab387341b4359cbd3985`，2026-12-22 r1528C 经 GitHub MCP 实拉；英文串逐字命中）。

## r1566A-3 · 频道历史是"每轮现取 + 三过滤"，拿到的条数天然少于上限；读失败不进阻断（来源：docs.openclaw.ai `channels/discord/sessions-and-events` 272,287 B HTML / 12,124 字正文，2026-12-23 r1566A 一手实拉；逐串命中 `Recent history comes from Discord on each turn, also after a Gateway restart` / `Messages before the session started, the bot's own output, and requests already answered are left out, so you can get fewer messages than the limit` / `If a history read fails, OpenClaw logs it and continues the turn` / `Channel topics reach the model as untrusted context. Allowlists control who can trigger the agent; they do not redact supplemental context` / `Thread turns read the thread, not its parent`）
- **★历史是重建的，不是回放的：每轮现取，且固定三类排除。**Discord 侧"每轮都从平台现取最近历史"（网关重启后也照样现取），然后**剔除①会话开始之前的消息、②机器人自己的输出、③已经回答过的请求**——因此**实际进 prompt 的条数经常少于配置的 limit**，这是设计而非故障。→ 判据：看到"历史比预期短"先想三过滤，**不要靠调大 limit 补**；反过来，跨渠道搬这套逻辑时，**"自己的输出不回灌"和"已答的不重问"是省 token 的第一步**，比截断更有效。
- **★线程读线程、不读父频道：上下文边界由容器决定。**`Thread turns read the thread, not its parent`，且线程默认**不复制父转录**（要复制得显式打开继承）。→ 判据：**"我在父频道说过"不等于子会话知道**；要在子会话里用父上下文，必须显式把摘要注入，而不是指望继承。
- **★历史读取失败只记日志、继续本轮：可观测性缺陷不能升级成对话阻断。**`If a history read fails, OpenClaw logs it and continues the turn`。→ 判据：**上下文补齐是"尽力而为"的一层**，缺历史时按"信息不足"继续，并在回答里标注不确定，而不是把整轮判失败。
- **★触发白名单不负责脱敏：补充上下文按不可信内容对待。**频道 topic 这类"顺带塞进来的补充上下文"**以 untrusted 身份进入模型**，而 allowlist 只管"谁能触发 agent"。→ 判据：**准入控制与内容净化是两层**，别用"我开了白名单"当成"上下文已消毒"（包裹/剥离那一层另见 `wb-execute-discipline` 的 `EXTERNAL_UNTRUSTED_CONTENT` 条款）。
- **提升层**：工作流（历史重建三过滤、线程边界）／可复用 Skill（"补齐失败继续跑 + 标注不确定"的降级范式）。
- **判重**：全库 `before the session started` 0 · `already answered are left out` 0 · `fewer messages than the limit` 0 · `continue the turn` 0；与 §r1562B-2（轮内插入消息的合并语义）分工：那条管**同一轮内新消息怎么进**，本条管**轮与轮之间历史怎么重建成 prompt**，重叠约 20%。

## r1567B-2 · 安静模式三必留：审批、自写进度、计划行；中间失败藏、最终错误照常投递；进度回调 true 只在"真被看见"时返回（来源：docs.openclaw.ai `plugins/sdk-channel-plugins/message-adapter`，762 词，2026-12-23 r1567B 实拉；逐串命中 `When tool rows are turned off, still show approval requests, authored progress text, and plan rows` / `Hide intermediate tool failures and nonzero command exits` / `Final task errors use normal error delivery` / `void counts as visible`）
- **★关工具行也要露**：审批请求 / 自写进度文本 / 计划行——用户可以不看细节，但必须知道"在等谁批"和"要做什么"。
- **★失败分两级**：中间工具失败与非零退出隐藏；**最终任务错误走正常错误投递**（不可藏）。
- **★进度回调事实化**：`true` 仅在可见进度被接受后；无可见或投递挂起返回 `false`；`void` 视为可见——固定返回 true 会让上层误判用户已看到。
- **★草稿默认开时静默回合须声明需回复**（`progressRequiresReply`），审批与媒体照常投递。
- **提升层**：工作流／输出校验／可复用 Skill。触发词：安静模式、tool rows off、approval 仍显示、中间失败隐藏、void counts as visible。

## r1568B-2 · 引用的"出处"是有寿命的：来源标识两分钟过期、被编辑即作废，删了它等于把陈旧指令当新指令（来源：docs.openclaw.ai `plugins/google-meet/tool-and-modes`，1,068 词，2026-12-24 r1568B 一手实拉；逐串命中 `When the request comes from meeting chat or captions, pass the sourceId from the context. Do not remove it` / `Direct operator commands may omit it` / `A sourceId expires two minutes after OpenClaw first sees the message` / `Edits and page changes also make it invalid` / `Call participation_context again for a new one` / `An empty list means none are available`）
- **★来源标识是"这条指令从哪来"的证据链，不是可选装饰**：转述别人在聊天/字幕里说的话，必须带 `sourceId`；**只有操作者本人直接下的命令才可以省**——省了就分不清"人让我做"和"某条消息里有人让我做"。
- **★它会过期**：两分钟、被编辑、页面变化，任一发生即失效；失效后**重新取上下文要一个新的**，不许拿旧标识凑。
- **★"可用动作列表为空"就是"此处不能做"**，不是"再试试别的参数"。
- **判重**：`participation_context` 0 命中、`sourceId` 相关表述库内 0；与既有"间接注入／把外部内容当数据"类条款（全库 89 个文件、219 处）重叠约 30%，**增量在"来源标识本身的寿命与失效条件"这一层**，既有条款只讲"当数据看"，没讲"这条数据两分钟后就不能再当依据"。
- **提升层**：工作流（输入准入）／工具（sourceId 传递）／可复用 Skill（引用会过期）。触发词：sourceId、来源两分钟过期、编辑即失效、operator 可省、空列表即不可做。

## r1579A-4 · 分享预览的美化只改外观，不得改变谁能看；图片来源只收内联编码，禁路径与远程地址
- 要点（来源：docs.openclaw.ai `releases/2026.12.18`，46,131 词，2026-12-24 r1579A 一手实拉；逐串命中 `without changing who can read the session` / `The PNG can be up to 256 KiB and 2048 pixels per side` / `File paths and remote URLs are unsupported` / `Sites may cache older previews`）：**① 装饰与权限解耦**——换背景色/封面图只是展示层，读写范围不变；某个“美化”若顺手把预览变成公开，那是一次权限变更，必须单独确认；**② 图片来源只接受内联 base64 data URI**（≤256 KiB、边长 ≤2048），**不接受文件路径与远程 URL**：路径等于让服务端代读本地文件，远程 URL 等于让服务端代发请求（SSRF 入口）；**③ 预览会被缓存**，“改了别人还看到旧的”属预期，验收按缓存过期算。反例：允许填 `file:///` 或 `https://` 当封面。**提升层：工具（展示层权限边界与图片来源限制）／工作流（分享前检查项）**。触发词：公开预览、封面图、data URI、禁止远程地址、缓存旧图。

## r1585A-1 · 保留命令与普通消息同形时只能走一条通道，且必须可观测（来源：docs.openclaw.ai/releases/2026.12.11（56,392 B / 4,700 词，2026-12-24 r1585A 实拉），Web UI 段；逐串命中 `Fixes “wait” stopping an active chat instead of being sent as a message`）
- **实证**：`wait` 既是停止当前回应的命令词，也是常见的普通留言，旧实现一律当命令处理，用户想发“等我一下”的消息被吞掉。
- **★判据：同形冲突按“整条输入精确等于该词 + 上下文允许”裁定，且只走一条通道**——要么执行、要么作为消息发出，不允许“先执行顺带发”或“既不执行也不发”。
- **★带任何附加文本即降级为普通消息**：命令通道只接受裸词；“wait 一下我看看日志”是消息，不是命令。
- **★通道选择必须可观测**：回执/日志要说清走了哪条，否则用户无法判断消息是否到达。
- **★正反用例成对写**：裸词→命令、带附加文本→消息、上下文不允许时（如已在停止中）裸词也应回执“已停止，未发送”。
- **提升层**：工作流（输入消歧与回执）／可复用 Skill（保留词清单与降级规则）。触发词：保留词、同形冲突、wait、命令吞消息、单通道裁定、降级为消息。

## r1585B-3 · 命令嗅探要前缀短路：长消息不做全量解析，别把别的会话拖慢（来源：docs.openclaw.ai/releases/2026.12.14.md（38,366 B / 3,227 词，2026-12-24 r1585B 实拉），Messaging 段；逐串命中 `Fixes delays in other chats when the Gateway checks a long incoming message with many blank lines or unfinished memory blocks for commands`）
- **实证**：网关为判断一条入站消息里有没有命令，对含大量空行、未闭合记忆块的长消息做了重解析，结果**其他会话一起变慢**。
- **★判据：命令识别先做 O(1) 前缀判定，再看是否需要深入**——首字符/前缀/长度任一不匹配就直接判“无命令”，不进解析器。
- **★解析要有代价上限**：单条消息只允许一次线性扫描；出现“未闭合块”这类需要回溯的结构，直接放弃深入并退回“按纯文本处理”。
- **★一条慢消息不得影响别的会话**：嗅探放在每个会话自己的执行单元里，不做全局锁或全局限速点。
- **★验收**：喂 1 MB、10 万个空行、未闭合记忆块三种输入，其他会话的首字延迟不得变化。
- **提升层**：工具（前缀短路与代价上限）／工作流（隔离慢输入）。触发词：命令嗅探、前缀短路、长消息、未闭合块、O(1) 判定、旁路拖慢。
- **r1598A-5** 同名工具集在不同顺序下列出时，提示里的工具说明顺序要保持稳定（护住缓存前缀）（来源：openclaw releases 2026.12.18 §Plugins and Integrations（PR #225672）；逐串命中 `Keeps tool instructions in the same order in the agent’s prompt when a plugin lists the same tool names in a different order`）→ 全文见 `references/knowledge-base.md` §r1598A-5；本行仅留路由。
- **r1599C-4** 嵌套提示历史对插件只读：谁改就记插件名、继续下一个钩子但不让改动生效（来源：openclaw releases 2026.12.12 §Models and Providers（PR #217738）；逐串命中 `Plugins must treat nested prompt history as read-only.` / `OpenClaw logs attempts to change it with the plugin’s name and continues to the next hook.`）→ 全文见 `references/knowledge-base.md` §r1599C-4；本行仅留路由。
- **r1600A-1** 知识库说明写「何时用/何时不用」而非内容摘要，按使用者词汇另起不重名（来源：Dify docs 2026-12-25 实拉 https://docs.dify.ai/en/cloud/use-dify/build/new-agent/build.md；逐串命中 `Write the description as guidance on when to use the knowledge base, not a summary of its contents` / `keep each name distinct within the agent`）→ 全文见 `references/knowledge-base.md` §r1600A-1；本行仅留路由。
- **r1601A-7** 对话里的快捷回复按钮：data-link 优先于 data-message，独立按钮样式值不校验（来源：Dify docs 2026-12-25 r1601-A 实拉 https://docs.dify.ai/en/cloud/use-dify/nodes/template.md；逐串命中 `Sends the text as the end user's next chat message` / `Opens the URL in a new tab. Must be a valid URL` / `A button with neither renders but performs no action when clicked` / `An unrecognized value can leave the button rendered as plain text rather than a styled button`）→ 全文见 `references/knowledge-base.md` §r1601A-7；本行仅留路由。
- **r1601B-6** Web 输入占位提示最长 64 字符且仅聊天类可用；应用描述压到 160 字符内（来源：Dify docs 2026-12-25 r1601-B 实拉 https://docs.dify.ai/en/cloud/use-dify/publish/webapp/web-app-settings.md；逐串命中 `Replace the default hint text in the chat input box with a prompt of your own, up to 64 characters` / `Available for chat-style apps (Chatbot, Agent, and Chatflow)` / `leave it empty to keep the default` / `Keep it under 160 characters for best results`）→ 全文见 `references/knowledge-base.md` §r1601B-6；本行仅留路由。
- **r1601B-7** 预对话表单是硬门：必填填完 Start Conversation 才激活，每多一栏都在加摩擦（来源：Dify docs 2026-12-25 r1601-B 实拉 https://docs.dify.ai/en/cloud/use-dify/publish/webapp/chatflow-webapp.md；逐串命中 `When your Chatflow uses variables, users complete a form before chatting starts` / `activates only after required fields are filled` / `Every form field adds friction. Only ask for information that meaningfully improves responses`）→ 全文见 `references/knowledge-base.md` §r1601B-7；本行仅留路由。

## dsh-purge-community · 注入图层治理（合并自 1.8.23，2026-12-29 插件本地化；来源逐行摘证）

### 三层开关配置（docs/granular-injection.md L24-67）

```yaml
- id: dsh-purge
  config:
    enabled: true          # 总开关：false 压过一切
    excludePresets: []     # 原有字段，语义不变
    excludeSessions: []    # 可选：按会话 id 精确排除
    layers:                # 可选：按层关闭；不写的层保持开启
      main: true           # 主注入（prompt-inject.md）
      boost: true          # 尾部强化段（不再追加 dsh-purge-boost 段）
      protocol: true       # 能力协议说明（不再追加 capability 段）
```

- excludeSessions：精确匹配会话 id（区分大小写、不做子串匹配），命中则三层全部不注入；session id 拿不到（context 缺失）就不会触发排除，避免误伤；子 Agent 使用自己的会话 id 判定，与 excludePresets 一致。
- layers 三层共用同一 enabled 总开关的旧现状（1.7.20）：要么全开要么全关、排除粒度只有预设——分层开关正是要解决「只想关 boost 段，保留主注入和能力协议」与「单会话受敏感内容影响，其他会话照常」。

### 预设白名单默认关闭（README.zh-CN.md L84-88）

- Purge → 预设 → 白名单：勾选允许的 Agent 预设并「保存并生效」；列表取自当前 DSH，按预设 ID 记住选择。
- 未选、新建或无法识别的预设默认不启用；空名单不启用任何会话。
- 切换范围不会打开已关闭的注入总开关；只改名单且没有文件变更时无需重启；升级沿用已有的全部或排除模式。
- 保存时保留已有的 5 项桌面外壳修复、还原可核实的共享宿主改动；需要重启时弹窗提醒。

### 送达验证与漂移诊断四命令（README.zh-CN.md L249-264）

- selfcheck [--json]：逐层状态与证据；不适用项单独标注。
- diagnose：锚点漂移诊断，给出文件、行号与候选落点。
- reanchor …：把确认过的新锚点钉成本地覆盖，可撤销。
- probe [new]：生成运行时探针，验证注入确实送达模型。
- 配套命令：status（宿主路径与计数）、host-status（只读看安装布局与当前入口，不换包不重启）、audit [--limit n]（最近动作记录）、boost [on|off]（尾部强化段开关）、backup / rollback id（快照/回滚）。
- 本机桥：dsh_sync.py 的 check_inject 校验 8 个锚点 + md5（AGENTS §0.14/§0.17）；AGENTS 改过而内联段未重生成时直接报 DRIFT。

### 备份与回滚证据纪律（README.zh-CN.md L96-99、L196-203）

- 设计原则：本机优先（不动云端账号、不上传提示词或配置）/ 可见（每个动作都有状态与证据，不靠「应该生效了」）/ 可回滚（应用/安装/回滚前自动快照，保留原文件与校验清单）/ 不替你做决定。
- 安装会改什么：迁移前备份，调用当前实例官方 dsh plugin --profile … add …，再核对安装版本和入口；保留提示词、规则、更新偏好及其他插件设置；脚本和 bootstrap 自官方仓库下载，Release 包另做 SHA256 校验。
- 命令退出码非零就视为失败；安装成功后记录 backup_id、核对磁盘版本；运行中的 DSH 仍可能显示旧版。dry-run 成功、备份存在或市场卡片出现都不能替代安装成功证据。
- 回滚优先用「Purge → 状态 → 本机备份」选本次安装前的备份；不要假设 purge-community 已加入系统 PATH。

### 压缩失败记录纪律（docs/compaction-guard.md L23-27）

- 「仅记录压缩失败」记录明确的摘要拒绝：CONTENT_REFUSED 和供应商返回的 content_filter；超时、限流和普通网络故障不计入；诊断不生成摘要、不代替原生重试或切换会话。
- 记录存 $DSH_HOME/dsh-purge/compaction-guard.json：最多 64 条，含匿名会话标识、失败类别、时间、次数、回合及消息结构计数，不含正文和原始错误；后续压缩成功会清除该会话记录，也可手动清除单条；关闭功能不会删除已有文件。

## r1387A-3 · AI 可写的常驻规则要"三问齐全"：写入带复核表单、来源标到人、撤销权按写入者划分 · 来源：n8n《Preferences》`https://docs.n8n.io/build/agentic-context-management/preferences.md`（18,044 B，2026-12-17 r1387A 实拉；逐串命中 `If your MCP client supports MCP elicitation, n8n shows you a review form after save_user_preference saves a preference` / `Change the scope to Everyone on this n8n instance` / `Decline the form to remove the preference` / `Closing the form without answering keeps the preference as saved` / `followed by its origin in parentheses when an AI tool saved it, for example "Jane Doe (MCP)"` / `undo_user_preference can't remove a preference you wrote in settings` / `set Save preferences from chat to Allow or Block` / `Length of one preference 2,000 characters` / `Preferences in one scope 50` / `n8n refuses a preference whose text matches one already saved in the same scope`；全库 `save_user_preference` 0、`来源标注 (MCP)` 0）
- **★常驻层是可写状态，不是只读配置**：会话里说一句"以后都这样"，工具就能把它写成偏好，作用域默认"只你·所有项目"——**一次会话能改以后每个任务的默认**。
- **★三问齐全才算治理住**：**谁能写**（实例管理员可把"从聊天保存"设 Block，但已存的偏好照旧生效）／**写了算谁的**（`Created by` 带来源后缀 `(MCP)`、`(n8n assistant)`，人工建的无后缀）／**谁能撤**（AI 只能撤自己写的 `undo_user_preference`；人工在设置里建的在设置界面删，AI 撤不掉）。
- **★写入必经复核表单，且"不说话≠撤销"**：支持 MCP elicitation 的客户端在保存后弹表单——可改文本、可提作用域（仅实例管理员能提到全员）、可拒绝（拒绝即删除）；**关掉表单不给答案＝按已保存保留**。
- **★限额挡规则膨胀**：单条 2,000 字符／单作用域 50 条／同作用域重复文本拒收；满额先删再加。→ 判据：**常驻层不是记事本**，超限就是把本该进技能的东西堆成了偏好。
- **★分工+提升层**：与 r1260C-3（`wb-max-token-saver` 偏好/技能/提示词三层）分工——那条管"什么该进常驻层"，本条管"常驻层可写时怎么不失控"，重叠约 35%。**提升层：工具（持久规则写入面）／工作流（写入→复核→来源登记）／可复用 Skill（常驻层三问检查表）**。触发词：preference elicitation、来源标注 (MCP)、undo 权限按写入者、Save preferences from chat Block、单作用域 50 条。

## r1414A-1 · 指令文件装入口径是"白名单 + 工作区内 + 三档体积上限 + 子代理最小集"（来源：https://docs.openclaw.ai/automation/hooks/bundled-hooks.md，9,033B，2026-12-18 r1414A 实拉；逐串命中 `Only these basenames load` / `Paths resolve relative to the event's workspace and must remain inside it, including after symlink resolution` / `Injection defaults to 20,000 characters per file and 60,000 total` / `USER.md` has a separate 4,000-character cap / `Subagents retain only AGENTS.md` / `` `paths` is preferred. If it is empty, the handler tries `patterns`, then `files` ``；全库 `basename` 白名单式表述 0）
- **★只认白名单文件名**：`AGENTS.md / SOUL.md / IDENTITY.md / USER.md / BOOTSTRAP.md / MEMORY.md`，其余名字（如 `TOOLS.md`）**不是运行期入口**，会被静默跳过（每个进程只告警一次），需要时合并进 `AGENTS.md`。
- **★路径必须落在工作区内（含符号链接解析后）**：越界即跳过，避免"用软链把外部文件塞进提示"。
- **★三档预算**：单文件读取 ≤2 MiB、单文件注入 ≤20,000 字符、总量 ≤60,000 字符；`USER.md` 另有 4,000 字符独立上限。重复路径先去重。
- **★按角色收缩可见面**：子代理**只保留 `AGENTS.md`**；定时任务与非私密会话再叠隐私/上下文过滤。
- **★三种配置键互斥且有优先级**：`paths` 优先，为空才看 `patterns`，再退到 `files`——**不合并**；两者都没配等于该钩子不做任何事。
- **判据**：往提示里塞文件前先答四问——名字在不在白名单、路径是不是真在工作区、撞哪个上限、这个角色该不该看见。
- **提升层**：工具（提示装配面）／可复用 Skill（指令文件装载检查表）。
- 触发词：指令文件、AGENTS.md、bootstrap 文件、注入上限、子代理最小集、软链越界。

## r1434A-4 · 修复环境的轮次必须隔离环境里的指令：零项目文档预算 + 抑制 AGENTS.md 载体 + 单工具白名单
- **自举修复的入口条件**：宿主激活系统代理权限、只给一个工具（`["openclaw"]`）、工具面走受限版、指令由宿主自撰。
- **三层隔离**：项目文档预算归零、`AGENTS.md` 开发者指令载体被抑制、环境里的工作区指令一律不进这一轮——坏环境不能把坏指令带进修复。
- **判据**：看到"先修配置再继续"的流程，先问它的指令来源是不是宿主自撰；靠读取项目文件来修项目，等于让故障内容参与决策。
