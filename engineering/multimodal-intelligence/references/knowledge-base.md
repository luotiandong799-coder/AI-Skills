---

# 下沉批次（来自 SKILL.md r1283C-2，原文搬运零改写）

## r1283C-2 · 多向量检索的对抗面：页面上的字就能劫持排序，改打分修不好（来源：Hugging Face Blog `https://huggingface.co/blog/k21993/spike-hijacking`《How late-interaction retrieval scores a page, and why one well-placed patch can take over the whole query》，2026-12-13 r1283C 实拉 45,985 字符；逐串命中 `takes it from rank 630 to rank 1` / `the one-line footer wins rank 1 for 54% of them` / `never reached rank 1, in more than 10,000 tries` / `every query token keeps only its single best-matching patch` / `easy fixes don't work` / `top-k pooling` / `flagging suspicious patches` / `top 3 for 13 of 30 queries` / `0.59 to 0.14`）

- **★在页面上「写出问题里的话」就能把无关文档顶到第一**：ColPali v1.3 上，一张讲弹性蛋白的幻灯片对「皮肤再生」类问题原本排 630/1016；把它「query 自己的词」写成一行页脚（占页面 1.9% 的浅灰字也算），直接 `rank 630 to rank 1`；89 个合规查询里 `the one-line footer wins rank 1 for 54% of them`。对照组同样面积填别的查询词，`never reached rank 1, in more than 10,000 tries`。→ 判据：多向量/晚交互索引里，文档的可检索性不止来自内容，还来自**页面上任何可见文字**；入库前必须把「与水印/页眉页脚/表格外的自由文本」当可疑区域处理。
- **★MaxSim 的机制性漏洞：一个补丁可以同时当很多 token 的最佳匹配**：打分规则是 `every query token keeps only its single best-matching patch, and the scores are summed`，它既不禁止同一 patch 被多个 token 选中，也只奖励最佳匹配；攻击者用若干 query token 向量的平均造一个「spike」补丁，对每个 token 只是中等相似，却足以成为它们的最佳匹配，于是少量 spike 就能盖过相关页。实测在 50 个无关页植入 spike，把 ColQwen2.5 的 Hit@1 从 `0.59 to 0.14`，六个多向量检查点全部中招。→ 判据：评估检索质量时必须加一组「植入页」负样本；Hit@1 掉一半以上说明索引可被廉价污染。
- **★换打分方式救不了，因为攻击走的是「渲染文本」这条路**：`easy fixes don't work`——`top-k pooling`、等精度的 softmax pooling、限制单 patch 可赢 token 数、`flagging suspicious patches`，都没挡住「把字印在页面上」这版攻击；单向量检索器对「四分一页面的大字块」只有 17–26% 上当，多向量反而 43–100%（讲义）/46–100%（经济报告）。→ 判据：修不了就打分层防御：入库侧做页面文字异常检测（大片与查询词重合的自由文本）、查询侧对高分段做来源抽查，而不是继续调相似度公式。
- **★重排器能挡大半，但挡不住「进候选池」**：7B 重排器能止住多数 rank-1 夺取，可植入页仍 `top 3 for 13 of 30 queries`。→ 判据：重排是必需的第二道闸，不是终点；引用给用户时必须回显**命中片段原文**让人肉眼看一眼，别只报「来自某文档」。
- **与既有条分工**：`wb-context-compressor` KB 已有 ColPali/MaxSim 机制四段（机制/适用/选型），本条只补**对抗面与防御**，重叠约 25%。全库 `adversarial retrieval` / `page 注入` / `rank 630` 均 0。
- **提升层**：工作流（检索索引的入库前检查与引用回显）／可复用 Skill（植入页负样本集 + 页面文字异常检测 + 命中片段回显）。触发词：spike hijacking、MaxSim patch、rank 630、planted page、rendered-text attack、top-k pooling、flag suspicious patches、Hit@1 drop。

## r1468A-3 · 不可重开的视觉项要存截图而非文字转述：caption 更贵仍低约 20 点（来源：arXiv 2612.16433《Screenshot or Text Memory for GUI Agents?》，2026-12-20 实拉 abs 摘要）

- **★"看过的东西"要用截图留证，文字描述会输约 20 分**：审计 **5,152** 个任务 / **14** 个公开 GUI 基准发现，几乎没有一个测"不可重开的视觉项"——大多数题里的视觉元素都能重新打开，所以榜分根本测不出截图与文字谁更强。
- **在真正不可恢复的项上差距很大**：在配对构造的"画出来/拍下来、无法重开"的视觉项上，**截图显著优于 OCR 与前沿 caption**；12 个外观相近商品的屏幕上，专门为区分而写的 caption **更贵仍低约 20 点**，换前沿或开源读图模型都救不回来。
- **判据**：需要事后复用的界面/图片，存**截图 + 可定位坐标（或屏幕区域）**；只写"我看到某按钮是灰色"这类文字记录，在无法重开时等于失效。
- **边界**：能一键重开的页面截图是浪费；只有"不可重开 + 当时没有可检索文字"时截图才值钱。
- **提升层**：工具（视觉取证）/ 工作流（截图优先于转述）。触发词：像素记忆、不可重开、截图 vs OCR、caption 差 20 点、视觉取证。

## r1469B-3 · 答得出不等于指得准：读数必须带坐标

- **★"答得出"和"指得准"是两种能力，差距可以到 50–70 个百分点**：REGARD 在文档/表格/图表/信息图/界面/实景照片六类富文本图上做多目标定位与关系指代，最刺眼的是同一模型两列数字——Gemini 3.8 Flash 答题准确率 **90.9**，框定位 **22.7**、证据 F1 **20.5**；Claude Fable 5 为 80.5 / 40.0 / 37.8；GPT-6 Sol 77.0 / 62.6 / 57.2。→ 判据：凡是要"从图里取数、取字段、取位置"，别只问答案，必须同时要坐标/区域并核完整性。
- **★三条系统性弱项**：完整**多目标**定位（不是单框）、**跨区域**视觉推理（比较/量化/校验）、**扭曲场景文字**（拍歪、反光、透视）。整页问答强的模型在这三项上一起掉。→ 判据：多目标查询要显式列清单（"把这 5 项各自的位置给我"），逐项核；物理拍照件先矫正再读，别指望模型自带矫正。
- **★不能靠"给测试时裁剪"补定位**：消融里给冻结教师喂测试时裁剪（`+ Test-time crops`）只把参考答案分从 60.0 提到 73.1，定位分**没有一起上来**；要定位就得用带裁剪特权的策略自蒸馏 + 集合感知的多任务 GRPO（Box F1 39.8→72.8、Evid F1 35.7→67.5）。→ 判据：这条对个人用户的可操作含义是**别指望换提示词或加裁剪就能让模型指准**，要定位就换专门支持 grounding 的模型/接口。
- **判重**：`2612.20606` 0 · `REGARD` 0 · `多目标定位` 0；与 `multimodal-intelligence` r1468A-3（截图 vs 文本、不可重开项留截图）不同轴（那条讲"用什么载体"，本条讲"载体上的定位与证据"）。**提升层**：工作流（读图取数必须带坐标）／工具（选支持 grounding 的模型）。**触发词**：多目标定位、答案对但指不准、证据 F1、跨区域推理、场景文字。

## r1570B-1 · 附件取回的顺序就是安全边界：先授权 → 只从已知主机取 → 再入库，超限降级为"不可用"（来源：docs.openclaw.ai `channels/sms`，1,806 词，2026-12-24 r1570B 一手实拉；逐串命中 `Inbound media is downloaded only after the sender is authorized, and only from Twilio hosts` / `Inbound: 10 attachments, 5 MiB total. Others produce an unavailable notice` / `mediaMaxMb applies on top of these` / `One Twilio number can serve both SMS and Voice Call. Their webhooks are separate in Twilio and on the Gateway`）
- **★顺序即边界**：授权发送者 → 再从**已知主机**下载 → 再交给模型/工具。反过来（先下载再判断是谁发的）等于给任何陌生人一次 SSRF、带宽与磁盘写入机会；文件已落本地，事后撤销也撤不回。
- **★主机白名单不可省**：URL 来自消息体，可被任意伪造；只允许渠道供应商域名，重定向后同样复核。这条落在"下载入口"，与出网侧的 SSRF 守卫是一对，缺一不可。
- **★超限是降级不是失败**：单条 10 个附件 / 合计 5 MiB，超出的生成"不可用"占位，其余照常处理；`mediaMaxMb` 在此之上再收一层。整条因一个附件超限而失败，是把可控降级做成了可用性事故。
- **★同号码的两条 webhook 都要配**：语音与短信在同一号码下是两条独立路由，少配一条＝一条静默失效（不报错、不告警，只是永远收不到）。
- **判重**：`先授权后下载` 0 命中 · `已知主机` 0 命中 · `授权…下载` 5 处均为"附件可下载性绑定可见消息"等无关语境。**提升层**：工作流（取回顺序）／工具（下载入口守卫）。
- 触发词：download after authorization、known-host only、unavailable notice、separate webhooks。
## r1571B-3 · 媒体准入是独立闸门，且"拒文件"不等于"拒内容"：文字仍会进上下文（来源：docs.openclaw.ai `channels/nextcloud-talk`，1,658 词，2026-12-24 r1571B 一手实拉；逐串命中 `mediaAllowFrom lists the user IDs whose attachments may be downloaded. When omitted or empty, no attachments are accepted` / `If only the media rule denies a file, its caption still reaches the agent` / `Uploading it only to Nextcloud Files does not notify the bot` / `the file link must use the exact baseUrl origin` / `Incomplete or failing API credentials produce an error, not a fallback link` / `If OpenClaw reports uncertain delivery, check the room before retrying. A retry can post a duplicate`）
- **★媒体白名单与发送者白名单是两道闸，语义还不同**：`mediaAllowFrom` 省略或为空 = **不接受任何附件**（空=全拒），`["*"]` 才放开；而发送者/频道/提及规则先独立放行。同一份配置里"空"有两种意思，必须逐字段确认。
- **★部分放行是真实存在的中间态**：只有媒体规则拒绝时，文件被拒但**它的说明文字仍进上下文**。做数据边界评估时，"附件不进"不等于"这段内容不进"——caption 也是一条通道。
- **★共享动作才通知，上传不算**：文件必须**分享到会话**；只上传到 Files 不会通知 bot。要求用户"把文件发我"时，必须说清是分享到会话，否则对方照做而系统沉默。
- **★链接必须同源**：文件链接必须用与 `baseUrl` **完全一致的 origin**（Talk 的"隐藏下载"限制同样被遵守）。跨源链接一律按不可用处理。
- **★缺凭据要报错，不要回退**：仅 bot 账号只能发 HTTP(S) 链接；原生文件、本地文件、语音需要 `apiUser` + `apiPassword`，**凭据不全直接报错，不回退成链接**。与 r1570C-2"附件失败不得降级成纯文本"同向：降级会让人以为东西送到了。
- **★"投递不确定"先查再重试**：报告不确定投递时先看房间，重试会发重复；上传到 API 用户 `OpenClaw/` 的文件**不会自动清理**，属于要手动收尾的残留。
- **判重**：`mediaAllowFrom` 0 命中 · `caption 仍` 0 命中 · `baseUrl origin` 0 命中 · `fallback link` 0 命中。与 `multimodal-intelligence` §r1570B-1（附件取回顺序即安全边界）分工：那条管**取回顺序**，本条管**准入闸门与部分放行**。重叠约 20%。**提升层**：工作流（媒体准入分级）／可复用 Skill（空集语义分字段）。
- 触发词：mediaAllowFrom 空即全拒、caption 仍进上下文、分享到会话而非上传、同源链接、凭据缺即报错。

## r1572A-2 · 入站附件默认不进来，群消息要过两把锁，而"迁移配置"最常死在 key 语义变了（来源：docs.openclaw.ai `channels/imessage-from-bluebubbles`，1,265 词，2026-12-24 r1572A 一手实拉；逐串命中 `A group message must pass two gates` / `Entries but no "*" : only the listed chat_id keys pass, even under groupPolicy: "open"` / `Entries copied verbatim never match, so every group message is dropped` / `Off by default. Set it explicitly, or inbound photos and media are silently dropped` / `Sends need Automation permission for Messages.app` / `grant Full Disk Access to the process that launches` / `Linux can inspect a copied chat.db but cannot send or watch live messages`）
- **★附件进不进是独立开关，默认是关**：`includeAttachments` 默认 off，**入站图片与媒体被静默丢弃**（只留文字）。判据：换通道先查这一项，否则"用户发了图但 agent 说没看到"会被误判成模型问题。
- **★群消息两把锁，缺一即静默丢**：第一把是发送者/会话白名单（`groupAllowFrom`，回落 `allowFrom`，可写 `chat_id:` / `chat_guid:` / `chat_identifier:`）；第二把是群登记表 `groups`。登记表**有块但没有 `"*"` → 只放行列出的 `chat_id`，即使 `groupPolicy` 是 `open`**；只有 `"*"` 在才全过。同一个 `open` 在这里不代表"全通"。
- **★迁移配置时 key 的语义会变，照抄即全丢**：旧实现用 chat GUID／identifier 做 `groups` 的键，新实现用**数字 `chat_id`**；原样复制**永远匹配不上**，且表现是**每个群消息都被丢**——不是报错。改通道前先 `imsg chats` 拿真实 chat_id 重排键。
- **★丢弃要能查**：两条 `warn` 分别是**启动时一次**（"有 allowlist 但没配发送者白名单"）与**每个会话一次**（"chat_id 不在 groups 白名单"）。静默丢弃必须配这两级日志，否则用户只看到"机器人不说话"。
- **★读权限与发权限是两套**：读要 **Full Disk Access**（给发起 `imsg` 的那个进程，改完要重启进程）；发要 **Automation（AppleEvents）**。典型现场是"能读不能发、报 `-1743`"——别去重装插件。
- **★富交互能力挂在私有 API 桥上**：回复引用、tapback、特效、投票、附件回复、已读回执、正在输入、群管理都依赖 `imsg launch` 起的桥（需关 SIP、放宽库校验）；**基础发送/历史/监听不需要**。评估"能不能做某动作"要先问桥在不在。
- **★跨机只做只读**：Linux 可以检查复制过来的 `chat.db`，但**不能发也不能实时监听**；远程模式下附件靠 SSH/SCP 传输，`mediaMaxMb` 默认 16 MB（旧实现 8 MB），附件根目录要显式配。
- **判重**：`includeAttachments` 2 处均为清单式列举，未讲"默认关即静默丢" · `chat_guid` 1 处仅列举 · `groupAllowFrom` 15 处均为配置示例，未涉及"登记表第二把锁" · `-1743` 0 命中。与 §r1571B-3（mediaAllowFrom 空即全拒 + caption 仍进上下文）分工：那条讲**闸门语义**，本条讲**双锁串联、迁移断链与权限二分**。重叠约 35%，保留增量为双门 AND 语义、GUID→chat_id 迁移陷阱、读写权限分离。**提升层**：工具（通道排障顺序）／工作流（迁移前 key 重排）／可复用 Skill（"默认关的开关要当不存在"）。
- 触发词：includeAttachments 默认关、groups 两把锁、chat_guid 迁移断链、AppleEvents -1743、私有 API 桥、只读 chat.db。

## r1572B-2 · 附件取不到时"降级投递"优于"整条丢弃"，但三级覆盖顺序要先背下来（来源：docs.openclaw.ai `channels/zalouser`，957 词，2026-12-24 r1572B 一手实拉；逐串命中 `An account's own mediaMaxMb overrides it, and agents.defaults.mediaMaxMb is the fallback` / `the agent gets the message with a notice that the attachment is unavailable` / `Cancelling a send does not recall messages that were already submitted` / `Zalo may suspend or ban the account`）
- **★媒体上限是三级覆盖，不是一处配置**：`channels.<ch>.mediaMaxMb` 是通道默认，**账号级 `accounts.<id>.mediaMaxMb` 压过它**，`agents.defaults.mediaMaxMb` 是兜底。排障顺序＝账号 → 通道 → 全局，从外往里猜一定猜错。
- **★附件下载失败要"降级投递"而不是"丢整条"**：下载不到时 agent 仍收到消息正文，并附一句"附件不可用"。判据：**正文与附件是两个交付物**，附件失败不该让正文一起消失——这与"附件失败不得降级成纯文本"（r1570C-2）不冲突：那条管**发送侧**不许假装成功，本条管**接收侧**不许丢正文。
- **★取消只是停止本地等待**：`取消发送` **不会召回已经提交的消息**。所以"先发后确认"的流程里，撤回要靠平台能力，不能靠本地取消。
- **★非官方通道要标注封号风险**：走非官方客户端自动化（如个人号）时官方文档明写"账号可能被停用或封禁"；这类通道只用于低价值场景，不进关键链路。
- **★目标 ID 带类型前缀**：同一平台的个人号通道用 `group:<id>` 表示群、`user:<id>`／裸 id 表示单聊，且 agent 侧叫 `threadId`——命名不一致时以"投递接口要什么"为准。
- **判重**：`mediaMaxMb` 12 处均为单点配置示例，无"三级覆盖顺序" · `was already submitted` 0 命中 · `附件不可用` 0 命中。与 §r1571B-3（mediaAllowFrom 空即全拒）分工：那条是**准入**，本条是**取不到之后怎么办**。重叠约 40%，保留增量 ≥60%。**提升层**：工作流（降级投递）／可复用 Skill（正文与附件分离计成败）。
- 触发词：mediaMaxMb 三级覆盖、附件不可用降级投递、取消不召回、非官方通道封号风险、threadId。

## r1586C-4 · 截图点击坐标必须显式给缩放比，且只对视口截图成立（来源：openclaw releases 2026.12.11 §Browser and Computer Use（PR #211475）；逐串命中 `Helps agents click the right spot on resized browser viewport screenshots by showing how to scale coordinates` / `Full-page, element and pinch-zoomed captures are excluded`）

- 截图会被缩放（模型侧降采样、界面缩放），点击坐标必须按 `scale = 原图尺寸 / 显示尺寸` 换算，并把比例**写进提示**，不要让模型猜。
- 适用范围写死：只有**视口截图**可用这个比例；整页截图、单元素截图、捏合缩放截图**不适用**，须另取原点与比例。
- 判据：同一元素在 1x / 2x / 50% 三张图上点击落点一致；整页截图套视口比例必然偏移，属预期排除。
- 实现建议：优先使用相对坐标（0–1000）而非像素，缩放无关。
- 与 pi-perception（模型实际看到的分辨率）分工：那条管降采样，本条管点击坐标怎么换算，重叠约 30%。
- **提升层**：工具（坐标换算）／工作流（截图操作）。触发词：viewport screenshot、scale coordinates、full-page、pinch-zoomed、相对坐标。

## r1599C-6 · 有图打不开别拖垮整轮：文本与可读图照常送达，点名不可用图并请重发（来源：openclaw releases 2026.12.12 §Models and Providers（PR #215164）；逐串命中 `If an image can’t be opened, CLI and plugin agents can still receive your text and the other images.` / `OpenClaw asks the agent to tell you an image was unavailable and request a resend.`）

- **事实**（#215164）：某张图打不开时，CLI 与插件 agent **仍能收到文本和其他可读图片**；OpenClaw 会让 agent 告知「有一张图不可用」并请用户重发。
- **★判据：部分输入损坏不拖垮整轮**——① 可读部分（文本 + 其余图片）照常送达并继续处理；② 明确点名哪张不可用，绝不静默当作没附；③ 请用户重发；若任务依赖该图且无法继续就标阻塞。
- **★反面**：一张图失败整条消息报错丢弃，其他图和正文也丢了；或静默只处理文本，答非所问。
- **提升层**：工具（多模态输入降级）/ 工作流（缺失项披露）。触发词：image can’t be opened、still receive your text and the other images、image was unavailable、request a resend。
