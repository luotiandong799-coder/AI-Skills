---
name: wb-media-forensics
description: 视频 / 图片类内容的取证与提取（反爬短链 → 拿到内容本体 → 抽帧读图）。当用户发来视频分享链接（抖音 / 快手 / B站 / 小红书 / 视频号短链）、要求"看看这个视频讲了什么""视频里推荐的工具/仓库是什么"、页面被反爬拦住拿不到正文、或视频没有可用字幕接口时使用。四步链路：短链解析 → Edge 无头渲染取播放地址 → 下载 + 本地解码抽帧 → 拼联络表多模态读图。触发词：抖音、快手、B站、小红书、视频链接、看看这个视频、视频讲了什么、逐帧、逐帧分析、口播、字幕、抓视频、video frames、media forensics。
agent_created: true
version: 1.6.1
module: VI
modules: VI
---

# wb-media-forensics（媒体内容取证：先取画面，再下结论）

**硬规则：画面 > 字幕 > 标题 > 评论区。** 拿不到正文时**先逐帧读图**（我本身是多模态），不要用标题 + 评论区的弱证据先下结论。
> 教训（2026-09-12，真实发生）：抖音视频任务里先用标题 + 评论区推断"视频主张 = 用 Skill 定框架"，改完技能、写完报告才去逐帧——结果画面显示视频讲的是具体仓库 `mattpocock/skills`，首轮结论错误。**有更强的证据手段却不用 = 违反证据优先。**

## 一、短链 → 真实地址
```bash
curl -sIL -A "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1" "<短链>" | grep -iE "^(HTTP|location)"
```
拿到 `iesdouyin.com/share/video/<aweme_id>` 或平台对应页 + ID。

## 二、反爬页面 → 取页面数据（不要硬爬官方 API）
抖音的 `iteminfo` / `comment/list` 等公开接口现已风控（返回空 / 403 / 需签名），`r.jina.ai` 代理同样无效。**可行路径 = Edge 无头渲染**：
```bash
"C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe" --headless=new --disable-gpu \
  --no-sandbox --virtual-time-budget=8000 --dump-dom "<分享页 URL>" > "<D盘tmp>/page.html"
```
- 页面数据在 `window._ROUTER_DATA`：定位后**按大括号配平**取出 JSON 再 `json.loads`
- 播放地址也可能直接出现在渲染后的 DOM 里，grep `douyinvod|mime_type=video_mp4|\.mp4`
- 连不上时先看 Edge 是否装在 `C:/Program Files (x86)/Microsoft/Edge/Application/`（另一处是 `Program Files`）

### 二·补：微信视频号（`weixin.qq.com/sph/<id>` 短链）——只有封面可取，视频流拿不到
实测（2026-09-19）：短链 301 → `https://channels.weixin.qq.com/finder-preview/pages/sph?id=<id>`。该页是 **QR 扫码登录墙**，结论明确：
- **可取**：封面图（公开 CDN，带 Referer `https://channels.weixin.qq.com/` 可直接下载）、发布时间（`.feed-create-time-wrap` → 如「2026年6月1日」）、画面右上/下方的**标题与字幕文字**（都在封面图里，读图即得）。
  - 封面 URL 在渲染后 DOM 的 `<img class="video-player" src="https://finder.video.qq.com/251/20304/stodownload?encfilekey=...">`；注意 HTML 里 `&amp;` 要还原成 `&` 再 curl。
- **取不到**：播放地址、视频本体、ASR 字幕。视频流由点击播放后凭登录态**动态签名**生成，DOM/`window.*`/内联 JSON 里都没有；`.qr-modal-overlay` 会拦截所有 pointer 事件（Playwright `element.click()` 超时；`eval_on_selector(e=>e.click())` 能绕过点击但 QR 弹层立刻重现、`<video>` 仍为空、无任何 video 流请求）。**别再反复重试，直接如实告知用户需要微信登录态。**
- 兜底：把封面图当 `wb-visual-gen` 不改、直接多模态读图（本次即靠封面读出了标题「用Agent找工作 这么炸裂么?」及一行字幕）；若需完整内容，请用户在微信里打开→转发/保存视频文件或录屏后发来。

## 三、下载 + 抽帧（本机无 ffmpeg 也能做）
1. 下载 mp4 **必须带 Referer**，否则 403：
   `curl -sL -A "<桌面端 UA>" -H "Referer: https://www.douyin.com/" "<播放地址>" -o "<D盘tmp>/v.mp4`
2. 本机无 ffmpeg → 用隔离 venv 的 **PyAV**：
   `"C:/Users/26719/.workbuddy/binaries/python/envs/default/Scripts/python.exe" -m pip install --quiet av pillow numpy`
3. 抽帧策略（省 token 的关键，别逐帧全读）：
   - **秒级采样 + 帧差去重**：只有相邻帧差异超过阈值才留（滚动字幕/静态画面不会重复占位）
   - 每帧缩到约 360px 宽，拼 **N×M 联络表**（实测 36s / 1024×576 → 26 帧 → 5 张 2×3 足够覆盖）
   - 先读联络表定位关键时段 → 再对关键秒**单独抽单帧放大细看**（命令 / 仓库名 / 报错文字）

## 四、读图、提取、归档
- 直接读取联络表（多模态），提取：屏幕上的工具名 / 仓库名 / 安装命令 / 字幕原文 / 网址
- 产物归档 `D:\腾讯AI\yt\outputs\<日期>_<主题>\`；临时 mp4 / HTML / 解码脚本落 `D:\腾讯AI\yt\tmp`，**用完即清，不落 C 盘**

## 反模式
- 只拿到标题 + 评论区就下结论（弱证据 → 结论错，本技能的第 0 条硬规则就是为此）
- 反复重试已封的官方 API / 代理站（浪费轮次）
- 逐帧全量读图（烧 token）→ 应先联络表、后单帧
- 中文路径写 `.ps1` 脚本（编码损坏）→ 用 python 脚本 + 绝对路径参数
- 下载不带 Referer / UA 就直接判定"下不到"

## 与相邻技能的分工
| 场景 | 走谁 |
|---|---|
| 只是打开网页 / 取 DOM / 截图 / 填表 | `browser-automation`（本技能只在"要拿到媒体内容本体"时用） |
| 已拿到 transcript / 长文，要蒸馏成一堆可执行技能 | `cangjie-skill` |
| 要生成图片 / 视频（不是取证） | `wb-visual-gen` |
| 取到画面后，把里面的方法吸收进自身工作流 | 走当前标准流程（自动学习那套：先查同类 → 合并 / 新建 → git → memory） |

## 多模态处理纪律：视频抽帧采样 / 长视频三段式 / 图像上下文外置（来源：Ayi NEDJIMI《Multimodal RAG 2026》PDF + arXiv《Omni-Modal Long Videos》2512.16978 + arXiv《Cognitive-structured Multimodal Agent》2607.08497 实拉，与 §视觉提取三纪律 互补——那条管「从图提取文字/数据」，本条管「视频/图像作为记忆与索引怎么处理」）
- **视频抽帧采样按内容类型定帧率**：训练/教学视频 1 帧/秒、会议录 1 帧/5 秒；关键帧提取用色彩直方图或 SSIM 感知差异捕捉信息量大的帧；音频引导采样——在转写主题变化处取帧。
- **长视频理解三段式**：①预处理分镜（shot-boundary 检测）+ 统一多模态索引（帧嵌入 + ASR 转写 + 音频描述存同一向量库）→ ②自适应检索（orchestrator 按 query 定位相关时间段）→ ③只把相关段送高成本模型——计算集中在最该花的地方。
- **图像上下文外置（PAE 模式）**：图像先进感知抽象引擎→结构化语义（描述性 caption + 属性标签 + 缩略图）存外部视觉记忆，不占对话窗口；需要时跨模态检索召回。判据：**图像是记忆不是对话内容**——塞窗口的只是抽象，不是像素。
- 判据：**多模态的成本大头在输入 token 与检索**——视频别整段塞、图像别最高清、帧别均匀抽；先采样与索引，再送理解。
## 二·补二、真伪核验的证明边界（r739B 实拉 · 2026-11-14）

> 本技能原有硬规则是「画面 > 字幕 > 标题 > 评论区」，回答的是**怎么取到证据**；本节补的是**取到之后能证明什么、不能证明什么**。与 `engineering/vi-fact-verification`（单条声称三态 / 证据充分度门）、`engineering/wb-agent-evaluation`（SRM 与实验可信度）分工：那两条管「判据是否够、实验是否有效」，本条管「图像/视频这类证据对象的能力边界与结论分级」。豆包自留地曾把 C2PA 作为「水印双轨 / 移除工具」提及，本轮不搬水印机制，只取官方规范里的断言语义与检出边界。

### 11.1 有效凭证只证明三件事，不证明内容为真；缺失是默认态不是危险信号
C2PA 官方 Security Considerations v2.4 逐字定义：**Assertion** = 「a statement **asserted by an actor** concerning the asset」；**Claim** = 「digitally signed and tamper-evident ... references a set of assertions」；信任根是「the identity of the claim generator associated with the cryptographic signing key」。同篇自陈边界：「C2PA **does not offer any protection against the complete removal of C2PA manifests** from assets」，且 2.0 起 identity assertion 可为「a human actor, a pseudonym, completely anonymous, or ... a service」，规范「no longer defines how identity must be expressed」——签的是「谁签的」，不是「画面是真的」。useosint 的一句最直白：「一张经过签名的摆拍场景照片仍然是签名照片」。

阴性同样不能反推：多数相机不签名、多数编辑流程不保留清单、平台重编码会剥离凭证，故「缺少凭证是默认状态，**而非危险信号**」；IPTC 数字源类型字段与厂商隐形水印同理——**阳性可验才强，阴性只说明没找到某一供应商的标记**（aiimagedetector 2026-08-27：「A missing credential does not prove manipulation ... Treat the absence as a gap in provenance」）。

判据：验证报告必须分两栏写「这个凭证证明了什么」（签名链完整 / 文件自签名后未改 / 可追责主体）与「它不证明什么」（场景是否摆拍 / 标注是否真实 / 事件是否发生）。禁止把「无 C2PA / 无水印」列入「疑似伪造」的证据列；也禁止把「有 C2PA」直接写成「内容属实」。

### 11.2 ELA 与检测器分数都不得单独升格为结论
ELA 四种误用（useosint SKILL 中文全文逐字）：① 它对**内容**有反应，边缘纹理必然高亮、平坦天空皮肤必然暗，「每张图像都有可疑亮区」；② 一次重新保存即失效，社媒下载件测到的只是平台编码器特性；③ 内容感知填充 / 生成式编辑 / 完整重存不留可检差异史；④ **双向都错**——未篡改出亮区、被篡改输出干净都常见。仅剩的窄适用场景是「直接来自相机的单代 JPEG + 从不同压缩来源粘贴」。aiimagedetector 独立交叉逐字：「ELA **detects compression differences, not "fakeness" itself**」。

检测器分数同理：对压缩 / 缩放 / 放大 / 低光真实照片误报，对训练数据之后的新生成器漏报，轻微重压缩即改分；NewsGuard 实测主流工具把真实图误标 AI 达 **13.33%**、其中一款 **40%**。useosint 的判据是「如果你的证据只是网站给出的百分比，那你没有任何证据」。另有基线率问题：对真实图跑六个取证工具，总有一个结果看起来异常——**异常是真实图像的正常状态**；平台处理产生的 artifacts 常被误认成篡改痕迹。

判据：像素级信号只能作弱输入，且必须声明「可用副本的处理历史」与「哪些测试因此无效」；报告不得出现「分析显示这是假的」这类整体判断。优先基于物理与结构的**持久特征**（阴影汇聚、光影方向、透视、接触与遮挡、相机噪声/色差/景深），不依赖会被模型迭代修复的过时特征（手指/牙齿数、耳朵不对称、面部过度对称）。

### 11.3 结论按「主张」分级而非二值，且「未检出篡改」是对测试的陈述
先分流再动手（useosint 分流表）：主张是「这展示了 X 地 Y 事件」→ 先查最早副本与地理定位，**任何取证滤镜都要避开**（重新语境化不留像素痕迹）；是「这是一张未被篡改的照片」→ 只对最少处理版本做信号级分析；是「这张截图是真的」→ 查布局/字体/界面版本与底层记录，而非图像取证。绝大多数有欺骗性的媒体是**标注错误的真实素材**——像素是真的，年份/地点/事件是错的。

置信度六档分别对每个主张评级（一张图可同时「来源已确认」+「标注被反驳」+「真实性未确认」）：已确认原版且标注正确 / **已确认重新语境化** / 可能被篡改 / 可能是合成的 / **未确认**（多数案例终态）/ **无法评估**（副本过度处理，须说明哪些测试无效及原因）。「未检测到篡改」只是对测试结果的陈述，不是对图像的判断（「未确认」是合法终态，不得为求确定强行下结论）。

报告标准固定四件事：验证了什么、无法验证什么、每个结论的依据、跑过的测试及其阴性结果；并写出文件处理历史与所依据的假设。**画面取到了 ≠ 主张被证明了**——这是本技能第 0 条硬规则在「结论侧」的对应面。

**来源（r739B 独立实拉 2026-11-14，≥2 独立域交叉）**：
- `c2pa.org/specifications/` + `spec.c2pa.org/specifications/specifications/2.4/security/Security_Considerations.html`（C2PA 官方规范 2.4，WebFetch 200 全文逐字：Assertion asserted by an actor / 不防 complete removal of manifests / 匿名 identity assertion / Trust List）
- `www.skill4agent.com/zh/skill/useosint-skills/is-this-photo-real`（useosint/skills `is-this-photo-real` 中文译版 SKILL 全文逐字，原始来源 `github.com/useosint/skills`，添加于 2026-08-24；ELA 四误用、C2PA 三段语义、置信度六档、分流表、报告标准）
- `www.aiimagedetector.com/blog/what-is-image-verification`（2026-08-27 独立一手全文逐字：missing credential does not prove manipulation / ELA detects compression differences / 13.33%·40% 误报 / 三层模型）
- `skillselion.com/skills/useosint/osint-skills/is-this-photo-real`（英文原文镜像，搜索快照逐串交叉）；`timestampcamera.net/photo-guides/how-to-detect-ai-generated-images`（2026 指南，仅作 C2PA opt-in 交叉）
- 立场登记：`timestampcamera.net` / `aiimagedetector.com` 均为检测器厂商内容，其产品段落一律判非不采信；C2PA 主页为倡导方立场，凡「adoption/成员数」类宣传数字不搬。

## r1128A · 容器里的四个「看不见的字段」（r1128A 实拉 · 2026-12-06）

> 前面 §11 讲「取到的画面能证明什么」；本节讲**还没看画面之前，容器已经写下了什么、又隐瞒了什么**。取证时先读这几个字段，能避免把「播放器显示的样子」当成「文件里存的样子」。与 r1127A（`rg-ffmpeg-tools` 的剪切/拼接）分工：那条管切点，本条管读数。

### A1 播放起点与时长由 edit list 与 sample table 决定，不由「文件看起来多长」决定
mov/mp4 demuxer 的两个默认值决定了这件事：`ignore_editlist` 默认 **false**，`advanced_editlist` 默认 **true**——即「modify the stream index to reflect the timeline described by the edit list」，包括初始 dwell time 与起始时间戳。也就是说，**样本表里有几帧 ≠ 播放器会播几帧**；前段被 edit list 跳过的帧仍在文件里，取帧取证时能抽到「观众没看到」的画面。
时长本身是算出来的：`duration = (sample_count₁×delta₁ + … + sample_countₙ×deltaₙ) / timescale`。VFR 素材下这个值是采样表的合计，不是墙钟。
判据：取证报告写「容器声明时长 / 首帧 PTS / edit list 是否非空」三行；只写一个 duration 等于放弃了「观众实际看到哪一段」的解释权。

### A2 时基有三个，`movie_timescale` 默认 1000 会把秒四舍五入到毫秒
muxer 侧 `movie_timescale` 默认 **1000**（只作用于 `mvhd`），`video_track_timescale` 默认 **0**（= 按流原生 time base 自动定）。所以同一文件里 mvhd 用毫秒、trak 用原生时基，`ffprobe` 的 `format.duration` 与 `stream.duration_ts × time_base` 可以不等。
判据：跨段对齐时间必须用 `stream.time_base` 换算后的 PTS，不要拿 `format.duration` 做减法；差几毫秒在 30fps 上就是一帧。

### A3 `creation_time` 名义上是 UTC，实际上经常是本地时间，且没有时区可依
ExifTool 官方 QuickTime 页逐字：「According to the specification, integer-format QuickTime date/time tags **should be stored as UTC**. Unfortunately, digital cameras often store **local time** values instead (presumably because they don't know the time zone). For this reason, by default ExifTool **does not assume a time zone**」。同页 `MediaCreateDate` 等标签注明「converted from UTC to local time if the QuickTimeUTC option is set」。
EXIF 侧同样分裂：`DateTimeOriginal` 本身不带时区，时区另存于 `OffsetTimeOriginal`（0x9011）/`OffsetTime`（0x9010）。
判据：时间线证据只能写「文件声明时间 + 是否带偏移 + 由哪个标签给出」；**没有偏移的时间不能换算成绝对时刻**，也不能据此判定两地先后。

### A4 旋转是元数据不是像素；转码会把它「烧进画面」并丢掉原字段
`-display_rotation` 官方定义：「amount in degree by which the video should be rotated **counter-clockwise** before being displayed」，且「overrides the rotation/display transform metadata stored in the file」。`-autorotate` **默认开启**：转码时在 filter 阶段真的转像素；不转码（copy）时则把 metadata 写进支持的容器。
判据：`-c copy` 出来的文件「看起来正了」可能只是播放器读了 display matrix，像素仍是横的；一旦再转码一次，旋转被烘进像素、原 metadata 消失，两次操作的字节与像素都不同。做画幅/构图取证必须声明走的是哪条路。

### A5 重编码会静默改写元数据，取证副本必须 `-map_metadata -1` 或 `-bitexact`
官方手册：重编码时「certain metadata keys that are likely to become stale (such as `iTunSMPB` or `encoded_by`) are **automatically discarded**」；`major_brand`/`minor_version`/`compatible_brands` **always removed**；`-map_metadata` 默认「global metadata is copied from the first input file」，且**任何一种 mapping 都会关掉该类型的默认拷贝**。
`iTunSMPB` 丢失的后果不只是「少个标签」：它属于编码器填充/无缝播放补偿类字段，丢了可能让音频多出填充时长的静音，使「第几秒说了什么」整体偏移（该字段精确语义本轮未从一手规范核实，只作风险提示，不作为结论依据）。
判据：任何「转码后再分析」的链路，先 `ffprobe -show_format -show_streams` 存一份原始快照；要可复现就加 `-bitexact`，要去源就显式 `-map_metadata -1`，不要依赖默认。

### A6 颜色是三组独立标签，缺一组就无法确定该按哪个标准解释
`color_primaries`（bt709/bt470m/bt470bg/smpte170m/bt2020/…）、`color_trc`（bt709/gamma22/gamma28/linear/log/bt2020_10/arib-std-b67/…）、`colorspace`（rgb/bt709/fcc/bt470bg/…）在 ffmpeg 里是**三个独立 codec 参数**，且存在「未知/未指定」状态（VP9 的 `colorspace` 可选 `unspecified`）。
判据：HDR/SDR 判断不能只看分辨率或位深；读不到 trc 就写「传输函数未声明」，不要默认 bt709。转码时三组标签要么显式继承、要么显式重设，漏一组就是让下游播放器自己猜。

**来源（r1128A 独立实拉 2026-12-06）**：`ffmpeg.org/ffmpeg-formats.html`（mov demuxer `ignore_editlist`/`advanced_editlist` 默认值；muxer `movie_timescale` 1000、`video_track_timescale` 0、`use_editlist auto`、`write_tmcd auto`、faststart 二次扫描）；`ffmpeg.org/ffmpeg.html`（`-display_rotation` 逆时针定义与覆盖语义、`-autorotate` 默认开、`-map_metadata` 默认映射、`-keep_metadata` 与 stale key 自动丢弃、`major_brand` 恒移除、`-bitexact`）；`ffmpeg.org/ffprobe.html`（`show_entries` 语法；MOV timecode 只来自 tmcd 轨）；`ffmpeg.org/ffmpeg-codecs.html`（color_primaries / color_trc / colorspace 三组独立枚举，含 unspecified）；`exiftool.org/TagNames/QuickTime.html`（UTC 规范 vs 相机存本地时间、默认不假设时区、QuickTimeUTC 选项）；`exiftool.org/TagNames/EXIF.html`（Orientation 八值、OffsetTime/OffsetTimeOriginal 分列）；`wiki.multimedia.cx/index.php/QuickTime_container`（mdhd 结构、stts 时长公式、moov/mdat 顶层结构）；`developer.apple.com/.../QTFFChap2/qtff2.html`（QTFF 是 MP4/JPEG-2000 基础，atom 容器模型）；`agentskills.io/specification`、`skills.sh`、`ghtrends.dev/daily/2026-12-06/`、`docs.n8n.io/.../binary-data/`、`pipedream.com/docs/code/nodejs/working-with-files/`（生态面交叉，无同主题增量）。

## r1241C-3 · 复刻成片：原片决定画布与时间，逐刀口读连续帧，差值报告收尾（来源：GitHub `heygen-com/hyperframes` `skills/reverse-any-video/SKILL.md`（SHA `3c3fd29bf87`），2026-12-11 r1241C 一手实拉；逐串命中 `the root composition is that size exactly, data-fps is its rate` / `its duration is the video's frames ÷ fps, not the audio's length` / `every cut with its frame, including jump cuts and punch-ins inside one take, which ffmpeg's scene score misses` / `Write times as frame ÷ fps rounded down` / `Read consecutive frames wherever something changes`）

- **★画布与时长由原片决定，不由音频决定**：根组合尺寸取探测值，`data-fps` 取原片帧率（NTSC 保留分数如 `30000/1001`），时长 = 总帧数 ÷ fps。→ 判据：**按音频长度定时长，最后一个镜头会被拉长或截断**。
- **★切点检测要含"跳切与推近"**：ffmpeg 场景分数会漏掉同一条长镜头内的跳切和推镜，必须用专门的切点测量逐条列出帧号。→ 判据：**漏一个跳切，整段节奏就错**。
- **时间写法向下取整**：`frame ÷ fps` 取到毫秒时向下取整（30fps 第 83 帧 = `2.766666`，写 `2.767` 会晚一帧）。→ 判据：**四舍五入等于固定晚一帧**。
- **声音用原片整轨**：把原视频作为一条覆盖全片的音轨，所有画面片段静音；不抽轨、不重编码。→ 判据：**重编码会把声画偏移变成不可比**。
- **读连续帧而非抽帧表**：每个切点、入出场、转场前后各读几帧；1 秒或 0.25 秒一张的抽帧表会漏 1–3 帧的时序、进出方向、叠化与单帧闪。→ 判据：**抽帧只能看"有什么"，连续帧才能看"怎么动"**。
- **收尾用差值报告，只修看得见的**：报告列漏切/多切、时长、声画偏移、内容缺失段、最差时刻并排；改完再渲一次就停。→ 判据：**不设停止条件会无限重渲**。
- **一个 agent 看全片，胜过多个子 agent 各看一遍**：复刻依赖跨镜头的连贯判断，切碎会丢上下文。
- **交付说明（REVERSE.md）四栏**：重建了什么、裁切了什么、重拍了什么、哪里是近似（如替换字体）+ 最后一次差值的数字；里面只记方法不记价格，命令只作备注、恢复时按配方重建并先 `--plan` 校验，不照抄执行。
- **提升层**：工作流（视频复刻）/ 工具（切点与差值）/ 可复用 Skill（复刻检查单）。触发词：reverse video、frame ÷ fps、measure cuts、jump cuts、consecutive frames、diff report、REVERSE.md。

## r1253C-3 · 用户给的素材先体检再策划：逐个探参数、转成策划含义，绝不从文件名猜内容（来源：同上 `OpenMontageInc/OpenMontage` README（SHA `add26aa3313c`）；逐串命中 `the system probes every file (resolution, codec, audio channels, duration) and builds planning implications before a single creative decision is made` / `No hallucinating content from filenames`）

- **★素材一到手先探四项：分辨率、编码、声道、时长**：这四项决定"能做什么、不能做什么"，且都不需要看画面就能拿到。→ 判据：**不探参数就开始策划，等于在假设上做方案**——竖屏素材被当横屏剪，返工从第一刀开始。
- **★探完要翻译成"策划含义"，不是列参数表**：1080×1920 竖屏 → 只能做竖版短视频；单声道 → 不能做立体声分离；23.976fps → 与 30fps 素材混剪要处理帧率；时长 8 秒 → 撑不起 30 秒段落。→ 判据：**参数本身没用，参数对方案的约束才有用**。
- **★禁止从文件名推断内容**：`final_v2_ok.mp4` 不告诉你画面是什么；内容判断只能来自抽帧读图或转录文本。→ 判据：**文件名是命名者当时的心理状态，不是素材事实**。
- **★体检结果要写进策划文档，成为后续决策的前提**：哪条素材可用、哪条要补拍、哪条只能当空镜，全部落到文档里。→ 判据：**只在对话里说过一次的约束，下一轮就消失了**。
- **★和"抽帧读内容"配合，不互相替代**：参数探的是"能不能用"，抽帧读的是"讲了什么"；前者用 ffprobe，后者用视觉。→ 判据：**两项都做才算体检完**。
- 与 `wb-media-forensics` 既有"画面 > 字幕 > 标题"条的分工：那条管**内容证据优先级**；本条管**技术参数前置体检与策划含义转换**，重叠约 30%，独有增量 >65%。
- 提升层：工具（ffprobe 四项）/ 工作流（体检→策划含义→写入文档）。触发词：素材体检、probe、分辨率/编码/声道/时长、策划含义、不从文件名推断。

## r1528C-2 · 抽帧评审的三条硬规矩：按帧率定密度、按命名部件判缺陷、结论必须留"没查什么"

- **抽帧密度跟帧率挂钩，单点抽查必漏**：按约每秒 2 帧扫（`frameInterval` 取源帧率的一半，24fps → 12）。实例：`a spot check of one frame per shot read clean at 10.5 seconds on a clip whose defect appeared at 11.0`。→ 判据：别用"我看了一眼首帧/末帧是好的"当结论；漂移常在中段淡入，前后帧同时干净不构成证据。
- **判缺陷要按"命名部件清单"逐项过，分清漂移与动画**：命名部件增加 / 缺失 / 换色 / 变形 = 漂移（缺陷）；随动作摆动的部件（斗篷甩动、天线倾斜）= 动画（正常）。→ 判据：动手看片前先把该出现的部件列成一张表，再逐帧对照，否则只能凭"感觉不对劲"。
- **联络表（contact sheet）只能发现问题，不能排除问题**：`Sheets at this size cannot rule out a fault, only find one`；判手指、脸这类细节必须裁切放大。弱替代会骗人——红像素统计在烛光上同样触发，`it ranked nothing`。→ 判据：先用联络表扫全片定位可疑点，再对可疑点裁切复看；不要用单一像素指标当验收。
- **每条评审结论要带三样东西**：缺陷时间戳、按变体分别排名、以及"哪些检查没做"的明示。→ 判据：只有"通过/不通过"的报告无法复核也无法回归；缺"未检项"声明就是把不确定性藏起来了。
- 与 `engineering/wb-review-gate` §r1528B-2（判定取最坏值）配套：本条管"怎么取样"，那条管"取样结果怎么定性"。
