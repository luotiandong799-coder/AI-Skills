# PI · 知识库（按轮次条目）

> 本文件收录 PI（感知智能）技能的逐轮独点条目，供判重与门禁对账；详细方法见 `SKILL.md` 同名小节。

## r1266A-1
- **（r1266A-1）摄入进度存私有 store 的 state.sqlite**：一源一条小账（channel/thread/meeting/reviewed page），按 agent 分开，不写 vault 页，不占 body 预算、不进 Browse，随 store 备份恢复；Slack/Mail 线程条目在线程最新消息后 90 天丢弃，纯日期过期过完命名那一天（按传入的 IANA 时区，缺省 UTC）；旧 checkpoint 页升级后首次运行导入一次即冻结。（来源 OpenClaw《Knowledge scribes》）

## r1420A-3 · 系统通知的上下文注入规则（来源：docs.openclaw.ai `automation/cron-jobs/delivery` 31,033 B，2026-12-18 r1420A 实拉；逐串命中 `are display rows` / `grants no permission` / `is also not added`）
- **★显示行不重放**；用户紧接回复时以引用数据块给一次，标注来源与时间。
- **★是上下文不是指令**，不授予权限。
- **★负向清单**：已处理/更早/后接其它通知/其它插件/其它会话/脚本 notify 均不注入；脚本通知永不成轮次输入。
- **提升层**：工具 / 工作流。触发词：显示行、引用数据块、通知不授权。

## r1421A-1 · 运行中漂移干预的五类信号与一次性纠正（来源：docs.openclaw.ai `plugins/reference/advisor` 6,710 B，2026-12-18 r1421A 实拉；逐串命中 `steps in while the agent goes off course` / `repeating failing steps, waiting on finished work, working around a blocker it could fix, drifting beyond what you asked, or claiming results the tools do not show` / `steers the active run with one short correction` / `If the run already ended, the correction is dropped` / `There is no second verification pass` / `The fork cannot run tools or send replies`）
- **★五类漂移**：重复失败步骤 / 等已完成的工作 / 绕开能修的阻塞 / 超出要求 / 声称工具没显示的结果。
- **★纠正一次一句、无二次复核、过期即弃**：无工具分叉产出 `NO_CHANGE` 或 `CORRECTION`，纠正标为建议、在执行者下一步前注入；run 已结束则丢弃。
- **★评审等工具结果、单会话串行、失败也重置间隔**；纠正后同任务再评审保持沉默，除非发现不同问题。
- **提升层**：工作流 / 工具。触发词：Advisor、五类漂移、一次一句、NO_CHANGE、CORRECTION。

## r1573A · FAST 角点检测：用中心像素与半径 16 像素圆周的连续亮度差做分段测试，以决策树加速实时检测（PI · 2026-12-23 实拉，3 独立域一手；全文 `references/r1573A_FAST.md`）
- 独点1：Rosten & Drummond（ECCV 2006）：对比中心像素与圆周 16 点的亮度，若连续 N 个像素均显著更亮或更暗则判角点；用机器学习训练决策树把比较次数压到极少
- 独点2：实测 PAL 视频上仅用 <7% 可用处理时间，而 Harris 需 120%、SIFT 检测阶段需 300%；在 3D 场景对应性上反而优于传统检测器
- 独点3：边界：对高噪声不鲁棒、特定角度 1 像素细线可能因圆周量化漏检/误检、依赖阈值；ORB 用方向修正与 BRIEF 描述子补齐旋转与描述能力
- 来源标注（2026-12-23）：https://baike.sogou.com/v193443223.htm；https://docs.opencv.tw/5.0/py_tutorials/py_features/py_fast/py_fast.html；https://homepages.inf.ed.ac.uk/rbf/CVonline/LOCAL_COPIES/AV1011/AV1FeaturefromAcceleratedSegmentTest.pdf ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。

## r1586B · STFT 短时傅里叶变换：加窗切段后逐段做 FFT，用窗长换时间分辨率、用 Hop 换重叠与计算量（PI · 2026-12-23 实拉，3 独立域一手；全文 `references/r1586B_STFT.md`）
- 独点1：STFT 把长信号按固定窗 w[n] 与帧移 hop 切成短段，逐段做 DFT 得 X(t,f)=Σ x[n]w[n−t]e^{−j2πfn/N}，再取幅度谱得声谱图
- 独点2：海森堡式权衡：长窗频率分辨率高但时间定位模糊，短窗时间准但频率展宽；窗型（Hann/Hamming）在旁瓣抑制与主瓣宽度间折中，hop 越小重叠越多越平滑且计算量越大
- 独点3：与 MFCC/滤波器组分工：STFT 给出时频表示，Mel 滤波器组与 DCT 在其上做听觉尺度压缩；固定窗长对多尺度瞬态信号需改小波或自适应窗
- 来源标注（2026-12-23）：https://baike.baidu.com/item/stft；https://nvlpubs.nist.gov/nistpubs/Legacy/TN/nbstechnicalnote1381.pdf；https://zh.wikipedia.com/wiki/%E8%81%B2%E8%AD%9C%E5%9C%96 ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。

## r1599C · Harris 角点检测：用结构矩阵 M 的两个特征值刻画邻域梯度方向，两特征值都大即角点（PI · 2026-12-23 实拉，3 独立域一手；全文 `references/r1599C_Harris.md`）
- 独点1：结构矩阵 M=Σ_{(x,y)∈W} w(x,y)[Ix²,IxIy; IxIy,Iy²]；λ1,λ2 均≈0 为平坦、一大一小为边缘、均大为角点；高斯窗加权使响应各向同性且抗噪
- 独点2：Harris 响应 R=det(M)−k(trace(M))²（k≈0.04–0.06）免显式求特征值；Shi–Tomasi「Good Features to Track」改用 min(λ1,λ2)，在仿射形变假设下跟踪质量更优
- 独点3：落地边界：窗口过小则噪声大、过大则邻近角点粘连并偏移；全局响应阈值在纹理密度不均 scenes 失效，SLAM 前端通常按网格每格取最优角点＋亚像素细化
- 来源标注（2026-12-23）：https://baike.baidu.com/view/2956084.htm；https://ecse.monash.edu/staff/twd/Research/Rosten-ECCV06.pdf；https://github.com/Astik-2002/visual-slam-roadmap/blob/main/level-01-beginner/corner-detector.md ｜ 判重五重锁 0 专节、四态=增（加厚现有）、GH 自用仓 0 命中、豆包自留地 0 落地。
## r1568C-1 · 感知精度以"系统实际授予"为准：降级要如实报、已发出的不回溯、`isPrecise` 不是跨平台字段（来源：docs.openclaw.ai `nodes/location-command`，520 词，2026-12-24 r1568C 一手实拉；逐串命中 `The operating system makes the final decision. If it grants less than you asked for, the app shows the level you actually have` / `With Precise Location off, shared positions are blurred to a 2 km grid, without altitude, speed, or direction` / `Locations that were already shared are not changed` / `LOCATION_BACKGROUND_UNAVAILABLE: app is backgrounded but only While Using is granted` / `On Linux, source is always unknown, and isPrecise is true only when the accuracy is 100 meters or better` / `desiredAccuracy`）

- **请求 ≠ 授予**：调用方传 `desiredAccuracy: coarse|balanced|precise` 只是**意愿**；**操作系统做最终裁决**，给得少就按实际等级展示与使用。
- **降级的三重削减**：关精确位置后坐标**模糊到 2 km 网格**，并**去掉高度、速度、方向**——不是简单"精度变差"，是**可用维度变少**。
- **不可追溯**：**已经分享出去的位置不会被修改**。事后收紧权限只能约束以后，不能撤回过去——这条决定了"先给精确、再改回粗"没有救场作用。
- **`isPrecise` 是平台定义的阈值**：Linux 上当且仅当精度 **≤100 m** 才为 true，且 `source` 恒为 `unknown`；跨平台比较"精不精确"要看 `accuracyMeters`，不要看布尔位。
- **错误要分层**：`LOCATION_DISABLED`（选择器没开）／`LOCATION_PERMISSION_REQUIRED`（缺权限）／`LOCATION_BACKGROUND_UNAVAILABLE`（后台但只给了 While Using）／`LOCATION_TIMEOUT`（没定到位）／`LOCATION_UNAVAILABLE`（系统故障）。把它们混成"取不到位置"，人会一直重试一个不可能成功的路径。
- **判重**：`2 km` 0、`isPrecise` 0；全库 `blurred` 3 处均指图像/文本模糊；与 PI 既有"真实环境优先"重叠约 25%（那条讲"先看清再动手"，本条讲"看清到什么程度要如实说"）。
- **提升层**：工具（字段判读）／工作流（降级告知）／可复用 Skill（精度是契约不是常量）。触发词：desiredAccuracy、2 km 网格、已分享不回溯、isPrecise 平台差异、LOCATION_BACKGROUND_UNAVAILABLE。

## r1569B-2 · 标识可信度分四级：verified / asserted / unverified / mutable——分级不是授权，"名字"从来不是身份证据（来源：docs.openclaw.ai `plugins/sdk-channel-ingress`，同上页，2026-12-24 r1569B 一手实拉；逐串命中 `IdentifierAuthentication grades how far you can trust an identifier for channel authorization. It is not a grant` / `verified: A trusted transport or session bound this exact identifier to this sender` / `asserted: A trusted boundary vouched for the sender, but not for this exact identifier` / `unverified: The identifier is exact and stable, but ownership was not proved` / `Names are not identity evidence` / `Participation does not grant access` / `Neither unknown nor unsupported means allowed`）
- **★四级阶梯要分清**：`verified`＝可信传输/会话把这个**具体标识**绑到了这个发送者；`asserted`＝可信边界为**发送者**担保，但**没为这个标识**担保；`unverified`＝标识本身精确稳定但**没证明归属**；`mutable`＝可被改。拿 `asserted` 当 `verified` 用，等于把"某人在这条链上"升级成"这个 ID 就是某人"。
- **★分级不是授予**：等级只回答"这个标识有多可信"，**能不能放行要另外判**；`meetsIdentifierAuthentication(actual, minimum)` 才是比较姿势，别自己写 `>=`。
- **★三条不许当证据**：显示名（`Names are not identity evidence`）、参与过（`Participation does not grant access`）、审计里的 `unknown`/`unsupported`（`Neither unknown nor unsupported means allowed`——两者都不是"允许"）。
- **落地用法**：凡是靠"昵称/群成员/曾出现过"认人的流程，一律先取一个 `verified` 级标识（会话绑定的账号 ID）；拿不到就降级处理（要二次确认），不要在文案层"看起来是同一个人"就放行。
- **判重**：`verified/asserted` 0 命中 · `不可用不等于拒绝` 0 命中 · `身份证据` 3 处均为"谁能读身份证据"的权限语境；与既有"错误码五分流"（§r1568C-1 同族）重叠约 35%，增量在**四级可信度阶梯 + 分级≠授权 + 三类伪证据**。**提升层**：工具（等级比较 API）／可复用 Skill（认人先认证）。
- 触发词：IdentifierAuthentication、verified vs asserted、names are not identity evidence、participation ≠ access、unknown 不等于 allowed。

## r1570A-4 · 策略时效分两档：单次 turn 保留捕获时策略，长生命周期会话在重连/重启时按当前策略复检并终止（来源：docs.openclaw.ai `plugins/voice-call/tts-and-inbound-calls` 891 词 ＋ 同站 `plugins/voice-call/realtime-and-streaming`，2026-12-24 r1570A 一手实拉；逐串命中 `When the Gateway restarts, it checks active inbound calls against the current policy again and hangs up those it no longer admits` / `inboundPolicy: "allowlist" is a low-assurance caller-ID screen` / `Webhook verification authenticates provider delivery and payload integrity, but it does not prove PSTN/VoIP caller-number ownership` / `The other party on a call is always a guest` / `Treat allowFrom as caller-ID filtering, not strong caller identity`）
- **★策略变更的追溯范围，看"会话有多长"**：一次性 turn **保留捕获时的策略**（库内 r968A-6 已立：改白名单不抑制已准入 turn 的回复）；而**长生命周期会话（通话/长连接）在网关重启时按当前策略复检，不再准入者立即挂断**。同一条"策略变了"，对短 turn 不追溯、对长会话追溯——因为它还活着，能被执行到。
- **★传输层验签 ≠ 身份归属**：webhook 签名只证明"投递方是 provider、载荷没被改"，**不证明 PSTN/VoIP 主叫号码归谁**；`allowFrom` 是**来电显示筛选**，属低保障等级，不能当强身份。
- **★低保障身份不得升权**：远程对端**一律按 guest 处理**，owner-only 工具即使用配置写了 `owner`、或号码在 owner 名单里，也仍然不可用——身份来源的等级封住了权限上限，配置改不动它。
- **★落地用法**：设计"策略收紧"时先问两句——这条策略影响的是"即将发生的请求"还是"已经在跑的会话"？后者必须在重连/重启/配置热载时**主动复检并终止**，否则收紧只是心理安慰。
- **判重**：`已准入` 38 处中 r968A-6 讲"新规则不追溯已准入 turn"，与本条"长会话重启复检"构成**互补分档**而非重复；`caller-ID`／`号码归属`／`来电显示` 全库 0 · `低保障` 3 处均为无关语境。重叠约 35%。**提升层**：工作流（策略时效分档）／可复用 Skill（低保障身份的使用边界）。
- 触发词：policy re-check on restart、caller-ID 不是身份、long-lived session 追溯、remote party always guest。

## r1572A-3 · 通道 ID 不自带类型，默认值还会"看配置段在不在"而翻转（来源：docs.openclaw.ai `channels/zalo`，923 词，2026-12-24 r1572A 一手实拉；逐串命中 `Zalo chat IDs do not show whether a chat is a group, so a bare ID is a direct chat` / `Prefix a group chat ID with group:` / `When groupPolicy is unset, it is open if channels.zalo is configured. Without a channels.zalo block, it is allowlist` / `Zalo does not allow polling and a webhook at the same time` / `120 requests / 60s per path and client IP, then HTTP 429` / `The secret must be 8-256 characters` / `X-Bot-Api-Secret-Token`）
- **★寻址歧义要靠前缀消解，不靠猜**：Zalo 的 chat ID **不体现是群还是单聊**，裸 ID 一律按**私聊**投递，群必须写 `group:<id>`。把群 ID 直接塞给发送接口＝悄悄发给了私聊（或发错人）。跨平台统一的教训：**目标标识不含类型时，投递接口必须要求显式类型前缀**。
- **★默认值会随"配置段是否存在"翻转**：`groupPolicy` 未设时，**配了 `channels.zalo` 就是 `open`，没配这段就是 `allowlist`**。同名字段在"存在/不存在"两种语境下默认相反——写文档与审计都不能只记一个默认值。
- **★两种接收方式互斥**：Zalo **不允许同时开 long-polling 和 webhook**；换 webhook 必须关轮询，否则"另一进程正在用同一 token 轮询"会变成排障第一嫌疑。
- **★webhook 三件套缺一不可**：URL 必须 HTTPS；secret **8–256 字符**；密钥走 `X-Bot-Api-Secret-Token` 头，**反代必须原样透传该头与 `Content-Type: application/json`**。
- **★配额是按"路径 + 客户端 IP"算的**：120 请求/60 秒，超了直接 429。多实例共用一个出口 IP 会**互相吃配额**，扩容前先算这道账。
- **★能力矩阵要按平台写死，不要假设通用**：群内**永远要求 @提及且不可改**；reaction／thread／投票／原生命令**不支持**；链接预览**只取文本，无文本事件只记日志、不回复**；文本按 2,000 字分块。判据：**"别的通道能做"不是理由**，接新平台先把这张表抄下来。
- **判重**：`Zalo` 全库 0 命中 · `group:` 48 处均为示例串 · `120 requests` 0 命中 · `X-Bot-Api-Secret-Token` 0 命中。与本技能 §策略追溯（通道准入）互补：那条讲"策略变更追溯范围"，本条讲"寻址与默认值翻转"。重叠约 10%。**提升层**：工具（跨平台通道接入清单）／可复用 Skill（类型前缀消解寻址歧义）。
- 触发词：chat ID 不带类型、group: 前缀、默认值随配置段翻转、轮询与 webhook 互斥、120/60s 429、能力矩阵写死。

## r1572C-2 · 浏览器批处理的新鲜度规则：换页就暂停、快照要与最终视图对齐、下载不许认领别人的文件（来源：docs.openclaw.ai `releases/2026.8.1/browser-and-computer-use`，3,355 词，2026-12-24 r1572C 一手实拉；逐串命中 `Navigation now returns a compact fresh view of the page for the next action, and snapshot references stay aligned with the content that appears in the final bounded snapshot` / `Multi-action batches pause after moving to a new document or closing a page so the next step can use fresh state` / `Page-controlled text and diagnostics remain untrusted` / `choose whether a failure stops the batch or allows the remaining actions to finish` / `Cancelled or timed-out downloads stop without claiming a later request's file or publishing unwanted partial output`）
- **★换文档/关页必须打断批处理**：多动作批在**跳到新文档或关闭页面后暂停**，等下一步用新状态；一次批里的后续动作**不能沿用旧页面的句柄**。判据：**"批"是同一文档内的优化，不是跨页的快进**。
- **★快照引用要对齐"最终有界快照"**：导航返回的是**紧凑的新视图**，快照引用必须指向**最终快照里真实出现的内容**；引用与内容错位就是"点了没反应"的根因。
- **★页面文本与诊断一律不可信**：受页面控制的文本、网络请求记录、未捕获错误都可能被页面伪造；**已有会话 profile 收集不到页面错误日志**（能力本身受限），别把它当"没有错误"。
- **★批内失败策略要显式选**：可以"一处失败即停"，也可以"继续跑完剩余动作并保序返回"；默认值不写清，重试就会把已成功的那几步再做一遍。
- **★下载的取消边界是"未落盘"**：取消或超时的下载**不会去认领后续请求的文件、不产出半截输出**；但**已经进入最终保存阶段的下载仍可能完成**——所以"取消了"不等于"没生成文件"，收尾要自己查。
- **★cookies 迁移不等于登录态迁移**：只搬 cookie，**不搬 localStorage / IndexedDB**；设备绑定型会话仍可能要求重新登录。
- **判重**：`snapshot ref` 1 处（本技能 §快照句柄，讲"stale ref/动作前重快照"）· `page-error` 0 · `bounded snapshot` 0。与既有 §快照句柄 分工：那条讲**单步句柄失效**，本条讲**批处理跨页、失败策略与下载归属**。重叠约 30%。**提升层**：工具（浏览器批处理参数）／工作流（下载收尾）／可复用 Skill（新鲜度规则）。
- 触发词：批处理换页暂停、snapshot 对齐最终视图、页面诊断不可信、批内失败策略、取消下载仍可能落盘、cookies≠登录态。
## r1575B-1 · 附件是独立实体：改说明文字不许重写附件，来源服务器消失要连带回收（来源：docs.openclaw.ai `releases/2026.11.13`，14,006 词，2026-12-24 r1575B 一手实拉；逐串命中 `Tracks attachment identity separately from text revisions so unchanged attachments stay intact across caption edits` / `Fixes saved chat draft attachments disappearing when you edit a caption and quickly reload the page` / `Removes stale app-resource results when their supplying MCP server disappears so attachments cannot be labeled with a different server`）
- **★身份与修订分离**：附件按**独立身份**跟踪，说明文字（caption）是文本修订；改说明不得触发附件重写，也不得让附件在快速重载后消失。把"编辑消息"实现成"重建整条消息"，附件就在这一步被重新上传或丢掉。
- **★来源消失要回收结果**：提供附件的 MCP server 不在了，必须把**陈旧的应用资源结果删掉**，否则附件会挂着另一个 server 的标签——"文件还在，归属已经错了"比丢文件更难查。
- **★判据**：改一次说明、重载一次页面、停一次来源服务，三个动作后附件是否仍是同一份、归属是否仍对。
- **判重**：`附件身份` 2 处均为"数组位置即身份 / mediaStagingPending"（入站事实与暂存态），本条管**编辑语义与来源回收**，重叠约 35%。**提升层**：工具（附件生命周期）／工作流（编辑与回收）。触发词：附件身份、改说明不重传、来源消失回收、草稿附件丢失。
