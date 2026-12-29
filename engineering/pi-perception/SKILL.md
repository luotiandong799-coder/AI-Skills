---
name: pi-perception
description: 把控真实环境感知与多模态管线：防桌面路径虚拟化、媒体理解预算三件套、MIME 优先序与说话人分离 DER/JER 评测。适用：需先核实真实桌面/环境再动手，或做感知评测设计。不适用：单张截图/PDF 看懂读字（转 multimodal-intelligence）或具体 GUI 点击（转 computer-use-windows）。
version: 1.28.0
module: PI
modules: PI
---

# PI · 环境感知与多模态（Perception Intelligence）

> 本技能是 13 模块中 **PI（感知智能）** 的载体。完整经验日志在 D 盘：`ph_mfk9uqgrp72c\ph_ab0nqzcsns0g\module-memory\PI\MEMORY.md`。关联子技能：`engineering/multimodal-intelligence`、`media/image-processor`、`media/pi-audio`、`media/rg-ffmpeg-tools`、`media/wb-visual-gen`、`system/computer-use-windows`、`system/win-native-app-automation`、`system/windows-automation`。

## 一、真实环境优先（本模块最硬的一条）

- 动手前先确认"用户所见真实环境"在哪，**沙箱视图 ≠ 真实环境**：
  - Bash/Git-Bash 与 Python 沙箱把 `C:\Users\<user>\Desktop` **虚拟化**，经沙箱写该绝对路径，文件落不到用户真实桌面（用户看不到）。
  - ⇒ 任何"交付到桌面"必须用**原生 PowerShell**：`$d=[Environment]::GetFolderPath('Desktop')` 取当前真实值 + `Copy-Item -Force` 落盘；不得在 Bash/Python 里直接写桌面绝对路径。
- 桌面路径每次现取不缓存（OneDrive 接管等会让旧值失效，rules/01 旧值已过时不可信）。
- 屏幕 / 截图理解、GUI 自动化优先用专用子技能与 Windows 原生能力，不靠猜坐标。

## 二、触发与协作

- 何时加载：要操作真实桌面 / 文件、要理解屏幕或图像、要做音视频生成 / 处理、要 Windows 应用自动化时。
- 与 OI（编排）：环境操作是 agent 对外动作的一类；与 SI（安全）：操作个人文件前先过安全闸。

## 三、说话人分离评测方法论（实拉 r708C，2026-11-08）

> 来源：`pyannote.ai/blog/how-to-evaluate...`（200/464,580B，命中 Missed Speech / False Alarm / Confusion / collar / overlap）；`pixldata`、`aicassindra` 交叉；`theneuralbase.com`（200/214,348B，no_speech_prob 35 处命中）；`gitcode` / `transcribeall` 交叉；落地 `media/pi-audio/SKILL.md` →1.1.0 末节。

- **（1）DER 是三分量之和，只报总数不知道修哪**：DER = (Missed + False Alarm + Confusion) / 总参考语音时长。三分量指向**不同修法**——Missed→VAD/重叠处理、False Alarm→噪声门限、Confusion→嵌入聚类。⇒ 用 `detailed=True` 分列报告，禁止只给一个总 DER 数字。
- **（2）缺 collar 与重叠口径的数字不可跨来源比较**：报告必须同时写明 forgiveness collar（常用 ±0.25s；注意 pyannote 的 collar 参数是**总宽**，0.5≈双边 0.25；DIHARD 用零 collar）与**重叠语音是否计分**。两项缺一，数字没有可比性。
- **（3）指标按用途选，均值会掩盖失效**：
  - DER 按时长加权，对少数说话人不敏感 ⇒ 少数说话人场景并报 **JER**（每说话人等权 Jaccard，DIHARD 引入）；下游是带说话人标签的转写稿用 **WDER**（按词界）。
  - 必须看**逐文件分数**并核对估计说话人数：均值会掩盖"一类录音三倍失效"；一个被拆成两人的说话人几乎不抬 DER，却毁掉分人摘要。
  - 标签置换歧义先用 **Hungarian 算法**求最优映射再算分。
- **（4）引擎迁移使阈值过滤规则整体失效**：`no_speech_prob` 仅 OpenAI whisper 库 `transcribe()` dict 输出提供，faster-whisper / streaming API / whisper.js 都没有 ⇒ 换引擎后原过滤规则**不可移植**，须用自有信号重测。
- **（5）阈值不可抄，须按本域分布定**：不抄 0.5；取 50+ 份本域真实转写、人工标"静音区幻觉 vs 真实语音"、画分布后选阈值（语音密集域 0.6–0.75，示例 0.65），且过滤须**可配置**（音频编辑、带时间空档的字幕要保留静音段）。段级平均置信度会掩盖段内一整句臆造，须下钻**词级**。

## 四、感知层通用纪律

- 多模态输入（图/音/视频）先分辨"内容层"与"元数据层"：截图里看到的是渲染结果，不代表文件真实属性（与桌面虚拟化同构——**看到的 ≠ 真实的**）。
- 评测类输出永远带三件套：口径定义、比较前提（collar/重叠计不计）、逐样本明细，否则数字不可复核。

## 五、来源（2026-11-08 实拉）

- pyannote.ai/blog/how-to-evaluate-speaker-diarization（DER 三分量 / collar / overlap / JER / WDER）
- theaicompendium.com/8-audio/speaker-diarization.html（JER / Jaccard 交叉）
- theneuralbase.com（no_speech_prob / 0.65 / 50+ / configurable）
- pixldata / aicassindra / gitcode / transcribeall（交叉验证）
- 本会话实测：沙箱桌面虚拟化（2026-11-08 ph_u8wy3pca0xr3交付事故复盘）

## r945A · 感知管线五条：先描述后路由 · 预算三件套与首个附件 · 合规即原样 · MIME 强弱证据序 · 自述与机读分栏（来源：OpenClaw 官方《Media understanding》`docs.openclaw.ai/nodes/media-understanding.md` 30,941 B / `96ddae49c9a2` +《Image and media support》`docs.openclaw.ai/nodes/images.md` 8,735 B / `eb0bfa21be3b`，2026-11-18 实拉）

- **（r945A-1）先描述、后路由：媒体要在回复管线之前压成短文本，让命令解析跑文字而不是跑原始字节**：原文 "OpenClaw can summarize inbound media (image/audio/video) **before the reply pipeline runs**, so command parsing and routing work off **short text instead of raw bytes**"。在托管回复路径里，**成功描述过的图片以文本表示、不再作为原生图像重复附加**；而"失败、禁用或未选中的图片"仍可走正常原生投递——**理解出错不阻塞回复**。→ 判据：**感知结果要就地降维成文本进决策链，同时保留原生回退**；把原始字节一路带到决策层，既贵又让路由不可控。**提升层**：工作流。
- **（r945A-2）预算要写成"字节 / 字符 / 时间"三件套，默认只取第一个附件**：默认额度——`maxBytes` **图片 10MB、音频 20MB、视频 50MB**；`maxChars` **图片/视频 500**（音频不设）；`timeoutSeconds` **图片音频 60s、视频 120s**；`attachments` 默认 `{mode:"first", maxAttachments:1}`；`concurrency` 默认 2。选模型按"**尺寸 → 能力 → 鉴权**"三个条件挑第一个可用条目，**报错/超时/超 maxBytes 就顺延下一条**。→ 判据：**没有三个预算的感知配置等于没有配置**；"多附件全处理"应当是显式选择，不能是默认。**提升层**：工具。
- **（r945A-3）图片优化："合规就别动，不合规才梯度降"**：出站图片先塞进 `channels.whatsapp.mediaMaxMb`（默认 50MB）；**不透明图重压成 JPEG，边长从 2048px 起阶梯下降**；**带透明度的保 PNG**；源本身已是可接受的 JPEG/PNG/WebP 且"字节与边长都在预算内"，**原字节保持不变、不重压**；GIF 与动画 WebP **保原字节**；**超字节上限或模型显式尺寸上限的图直接拒绝，不压成单帧**。→ 判据：**重编码是有损的，先测是否合规，合规就原样**；"把动图压成一张静帧"是静默丢信息，宁可失败也不许悄悄发生。**提升层**：工具。
- **（r945A-4）MIME 判定要有优先级，弱证据不许推翻强证据**：顺序是"**嗅探魔数 → 扩展名 → 响应头**"，并且"**a generic sniffed container (`application/octet-stream`, `zip`) never overrides a more specific extension mapping**（例如 XLSX vs ZIP）"。→ 判据：**判定链里每一级都要能"让位"**：嗅探出泛容器时，具体的扩展名映射优先——否则一张表格会被当成压缩包解析，后续全部感知结果作废。**提升层**：工具（感知入口）。
- **（r945A-5）用户自述与机器描述必须分栏存：caption 进块内叫 `User text:`，音频另设 `{{Transcript}}`**：媒体理解产出 `[Image]`/`[Audio]`/`[Video]` 块；**音频同时设置 `{{Transcript}}`**，命令解析**先看 caption、没有才用转录**；**caption 作为 `User text:` 保留在块内**；图片/视频描述也保留 caption 供命令解析。→ 判据：**"他说的"与"模型看出来的"要能分开引用**；一旦合并成一段自然语言，后面再也无法区分谁给的证据、谁在做推断。**提升层**：模型（证据分层）。

## r951C · 感知管线五条：去重键含路由 · 防抖是启发式不是保证 · ack≠交出 · 解析体与生成体分开 · 批量摄入是一次原子快照（来源：OpenClaw 官方《Messages》`docs.openclaw.ai/concepts/messages.md` 23,546 B / `c3003430f8e4`、《Knowledge ingestion workflows》10,495 B / `7880b3704582`，2026-11-19 实拉）

- **（r951C-1）入站去重键必须包含"哪条路由"**：频道重连后会重投同一条消息，去重缓存按 **agent scope + 频道路由（channel + peer + account + thread）+ message id** 三元组建键，命中就不再触发第二次 run；条目 **20 分钟**或**跟踪到 5000 条**先到者过期。→ 判据：**只拿 message id 去重，会把不同群/不同账号下的同 id 消息当成重复丢掉**；去重键的粒度=你愿意接受"被合并"的最小单元。**提升层**：工具/工作流。
- **（r951C-2）防抖是"安静窗口启发式"，不是"消息一定齐了"的保证**：按 **channel + conversation** 作用域批量、**用最新一条做回复线程与 ID**；**只对纯文本生效**，媒体/附件**立即 flush**；**控制命令（stop/abort/status）绕过防抖立即派发**；`byChannel.<name>` 优先于全局 `debounceMs`，设 `0` 关突发批处理。Telegram 普通文本默认 **300ms** 安静窗；**≥4000 字符的非转发文本允许最多 1500ms 等待续写**，长短可同批、**不要求消息 ID 连续**，且这条长粘贴组装**在普通批处理关闭后仍生效**。**改配置不会重排已挂起的批**，只影响新入站；后续消息可在**原最大截止内**更新空闲延迟。→ 判据：**"等 2 秒攒齐"这句话本身就是错的**；要按"安静窗口 + 最大截止"描述，并把命令与媒体排除在外。**提升层**：模型/工作流。
- **（r951C-3）adopt 之后所有权不转移：ack 只表示收到**：消息一旦被 adopt，**派发归 Gateway 直到完成**——即使 webhook 请求或持久 ingress 已返回 ack。会话**归 gateway 所有而不是客户端**：直聊坍缩到 agent 主会话键、群/频道各自成键、存储与转录都在 gateway 主机；多设备可映射同一会话但**历史不会完整回同步到每个客户端**（长对话用一个主设备避免上下文分叉），Control UI / TUI 显示 gateway 转录才是真源。若 live transcript 更新发布失败，**已保存消息保留并记 warn，失败通知不自动重放**。→ 判据：**"已确认"与"已完成"两回事**；拿 ack 当完成会让重试重复干活。**提升层**：工作流。
- **（r951C-4）解析用"干净体"，生成用"完整提示体"，两者不能混**：入站上下文有多层文本字段，优先序 **`BodyForAgent`（模型看到的当前轮）→ `BodyForCommands`（指令/命令解析用的干净文本）→ `CommandBody` → `RawBody` → `Body`（可能含 channel envelope 与历史包裹）**。历史用两个标记包裹 `[Chat messages since your last reply - for context]` 与 `[Current message - respond to this]`，**标记是运行时上下文、不改保存的用户消息**；**指令剥离只作用于当前消息段，历史保持完整**；非直聊当前消息**前缀发送者标签**；历史缓冲**只含未触发 run 的待处理消息**（被 mention 门挡住的也在），**不含已在转录里的**。群历史长度用 `messages.groupChat.historyLimit` 或按频道覆盖（`0` 关闭）。→ 判据：**拿带 envelope 的 Body 去解析命令会误触发**；解析体与生成体必须显式分开。**提升层**：模型/工具。
- **（r951C-5）批量摄入是"一次授权快照 + 一条 journal"，不进半成品**：`knowledge_publish_batch` 一次发布 **1–25 项、≤1 MiB**，作为**一条 journaled mutation**：所有项**对同一份授权快照统一校验**、整体接受进同一条 journal；**文件顺序安装，但永不暴露部分目录**。item key **1–40 字符、小写字母开头、只允许小写字母/数字/`_`/`-`**；用 `@key` 引用另一项、正文里用 `[[@key|label]]` 建链；**重复 key/重复目标/缺失引用在保存前整体拒绝**；**页超预算则整批 `rejected`（连 claim 一起不存）**，要改提交单 claim 或用 `knowledge_remember`。不确定结果时**同 UUID + 同 payload 重试**，`knowledge_resume` 处理全部项；**批被接受或冲突时不存在逐项成功**。源变更检查用 `source:{provider,key,sha256}`（sha256 是原始字节）：`unchanged` 直接返回旧 receipt、**不应用新 payload**；`changed` 要显式对账并带 `expectedPreviousRequestId`；**`missing` 不等于"从未摄入过"**（可能只是没在上次范围内）。→ 判据：**"部分成功"是最难恢复的状态**，宁整批拒绝也不要半套目录；`missing` 是未知不是否定。**提升层**：工作流/工具。

## r962C2 · 实时语音五条：权限与文字同源 · steer 四分类 · 受理≠送达（全文见 references/knowledge-base.md）
## r963C2 · 消息与投递契约六条：claim 不是改写 API · 取消是终局而（全文见 references/knowledge-base.md）
## r964B2 · 投递确认六条：2xx 才算送达 · 响应丢失记未知且不重放（全文见 references/knowledge-base.md）
## r966A2 · 环境房间六条：安静上下文与用户请求分型 · 两个静默失效条件 · 缺（全文见 references/knowledge-base.md）
## r968A · 群聊准入六条：群访问/回复触发/投递方式三件事分家 · 未提及只存上下文（全文见 references/knowledge-base.md）
## r969A · 消息终止与恢复六条：会话归 Gateway · 已接纳未开轮的消息可在后续轮读取（全文见 references/knowledge-base.md）
## r978C · 屏幕工作日志六条：默认关且要系统录屏权限 · 15 分钟窗口最多 16 帧（全文见 references/knowledge-base.md）
## r982B · 入站文本的三档与显示历史的元数据边界（全文见 references/knowledge-base.md）
## r989B · 多人共用同一 agent 的归属语义：能力不是隔离 · 归档/恢复锚在创建者（全文见 references/knowledge-base.md）
## r1052A · 感知要产出"可引用的句柄"，而不是一句"页面大概长这样（全文见 references/knowledge-base.md）
## r1052C · 动作生效要用"结构 diff"证明，而不是相信动作返回值（全文见 references/knowledge-base.md）
## r1052C · 重名控件用"hint"消歧而不改编号；快照先过滤再入上下文（全文见 references/knowledge-base.md）
## r1053A · 实时画面要"最新帧优先 + 单帧在飞确认"，慢客户端看当前页而不是补历史（全文见 references/knowledge-base.md）
## r1054B · 自动填凭据前要"按 origin 再校验一次"，字段被替换就失败不提交（全文见 references/knowledge-base.md）
## r1057C · 标注截图是"图和 ref 的同一张索引"：编号即 @eN，且截图失败不毁旧（全文见 references/knowledge-base.md）
## r1057C · 快照的"保真度"按后端分档：角色/名字可能是工具自己算的，不是浏览器给的（全文见 references/knowledge-base.md）
## r1061A · 跨源 iframe 的点击是"坐标命中 + 接收者校验"：按盒模型取点（全文见 references/knowledge-base.md）
## r1061A · hint 不是可访问名：`find role --name` 与（全文见 references/knowledge-base.md）
## r1061B · 实时帧是"最新优先、可丢"的观感流：只留最新一帧、序号跨重启单调（全文见 references/knowledge-base.md）
## r1061C · 选择器命中不等于"能填"：登录字段要过尺寸/可见性/透明度/禁用态四道过滤（全文见 references/knowledge-base.md）
## r1062A · 模拟设备的"生效时机"分两档：viewport 立即且跨重启保持（全文见 references/knowledge-base.md）
## r1062C · 自定义下拉要按"控件协议"驱动：打开控件再点 role=option（全文见 references/knowledge-base.md）
## 五、视觉输入保真与坐标回算（实拉 r732A，2026-11-11）（全文见 references/knowledge-base.md）
## 六、来源（全文见 references/knowledge-base.md）
## r848A · 卡尔曼滤波：预测放宽、观测收窄，增益在两种不确定间权衡（全文见 references/knowledge-base.md）
## r861B · MFCC：把音频压成模拟人耳听觉的低维特征，八步流水线的每一步都有取舍（全文见 references/knowledge-base.md）
## r874C · 锁相环 PLL：负反馈把本地时钟锁到参考，带宽是抖动与响应的权衡（全文见 references/knowledge-base.md）
## r882C · 光流法：亮度恒常推位移场，LK 靠角点、HS 靠平滑（全文见 references/knowledge-base.md）
## r1115C · 多 agent 共享观测：reducer 定合并、时间戳定对齐、终止条件定收口（全文见 references/knowledge-base.md）
## r1266A-1 · 摄入进度存"私有 store 的 state.sqlite（全文见 references/knowledge-base.md）
## §r1378I · SIFT 尺度不变特征变换（全文见 references/knowledge-base.md）
## §r1381I · 霍夫变换 Hough Transform（全文见 references/knowledge-base.md）
## §r1382B · RANSAC 随机采样一致（全文见 references/knowledge-base.md）
## §r1385C · 张正友平面相机标定（全文见 references/knowledge-base.md）
## §r1408C · 极线几何与立体匹配：二维搜索降一维 + E/F 位姿链路（全文见 references/knowledge-base.md）
## §r1411C · 光束法平差 BA：联合精调位姿与三维点，稀疏性 + Schur 补才使它可算（全文见 references/knowledge-base.md）
## §r1414C · EPnP 位姿估计：4 虚拟控制点 + 12×12 矩阵零空间 +（全文见 references/knowledge-base.md）
## r1420A-3 · 系统通知进入模型上下文的三条纪律：显示行不重放、只以引用数据块给一次（全文见 references/knowledge-base.md）
## r1421A-1 · 运行中漂移干预：五类信号 · 一次性纠正 · 无二次复核（全文见 references/knowledge-base.md）
## §r1485C · 早期/晚期融合选择：多模态感知的融合层判据（全文见 references/knowledge-base.md）
## §r1489J · ICP 点云配准：对应未知时的迭代最近点刚体对齐（全文见 references/knowledge-base.md）
## r1573A · FAST 角点检测：用中心像素与半径 16 像素圆周的连续亮度差做分段测试（全文见 references/knowledge-base.md）
## r1586B · STFT 短时傅里叶变换：加窗切段后逐段做 FFT，用窗长换时间分辨率、用（全文见 references/knowledge-base.md）
## r1599C · Harris 角点检测：用结构矩阵 M 的两个特征值刻画邻域梯度方向（全文见 references/knowledge-base.md）
## r1568C-1 · 感知精度以"系统实际授予"为准：降级要如实报、已发出的不回溯（全文见 references/knowledge-base.md）
## r1569B-2 · 标识可信度分四级：verified / asserted /（全文见 references/knowledge-base.md）
## r1570A-4 · 策略时效分两档：单次 turn 保留捕获时策略（全文见 references/knowledge-base.md）
## r1572A-3 · 通道 ID 不自带类型，默认值还会"看配置段在不在"而翻转（全文见 references/knowledge-base.md）
## r1572C-2 · 浏览器批处理的新鲜度规则：换页就暂停、快照要与最终视图对齐（全文见 references/knowledge-base.md）
## r1575B-1 · 附件是独立实体：改说明文字不许重写附件（全文见 references/knowledge-base.md）
