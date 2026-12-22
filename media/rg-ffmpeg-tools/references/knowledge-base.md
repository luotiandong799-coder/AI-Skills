# 知识库


### r1241B-2
- **★结构就是时间表**：外层 stage 带 `data-composition-id` / `data-width` / `data-height`；每个元素用 `data-start` / `data-duration` / `data-track-index` 声明起止与轨道，音频同法。→ 判据：**时间写在元素属性上，渲染器才能任意跳到某一帧重建画面**。
- **动画必须「可寻址」**：动画对象先 `paused: true` 建时间线，注册到 `window.__timelines[compositionId]`，由渲染器按帧设置进度。→ 判据：**依赖真实时钟的 setTimeout / requestAnimationFrame / 壁钟 CSS 动画不可复现，不能进回归**。

## r1253B-3 · 视频交付前四件套：参数校验、四点抽帧、音频电平、字幕存在性，任一失败不交付（来源：同上 `OpenMontageInc/OpenMontage` README（SHA `add26aa3313c`）；逐串命中 `ffprobe validation` / `extracts frames at 4 positions to check for black frames and broken overlays` / `analyzes audio levels for silence and clipping` / `checks subtitle presence` / `If the review fails, the video is not presented`）

- **★四条检查各管一类"看不出来的坏"**：① `ffprobe` 校验时长/分辨率/编码/音轨是否符合交付规格；② 在 4 个位置抽帧，专查黑帧与坏叠层（片头片尾中间最容易露）；③ 音频电平淡查"全程静音"和"削波失真"；④ 字幕存在性（有承诺字幕却没烧进去，肉眼在静音播放时最容易漏）。→ 判据：**黑帧、静音、丢字幕是三种"文件能打开但片子废了"**。
- **★抽帧位置要固定且分散，不能只抽第一帧**：4 个分散位置是有意设计——第一帧正常、中段黑屏的片子，只看首帧永远发现不了。→ 判据：**抽帧是抽样审计，采样点要覆盖全片**。
- **★电平要查两端，不查平均**：静音看"是否长期低于阈值"，削波看"是否顶到上限"；平均音量正常不代表没有一段全静或一段爆音。→ 判据：**平均值是最会骗人的指标**。
- **★失败即不呈现，而不是"先给用户再修"**：原文是 `the video is not presented`。→ 判据：**把未过检的成片推给用户，会让用户变成你的 QA**；交付前的沉默比交付后的解释便宜。
- **★这套检查可以作为固定脚本，不必每次手敲**：把四件套写成一条命令（ffprobe 断言 + `-ss` 四点抽帧拼联络表 + `volumedetect`/`astats` 阈值 + 字幕流或烧录检测），每次交付跑同一份。→ 判据：**同一份检查跑两次结果一致，才叫验收**。
- 与 `rg-ffmpeg-tools` 既有"元数据/抽帧/转码"条的分工：既有条讲**工具怎么用**；本条讲**交付前的固定检查组合与失败处置**，重叠约 35%，独有增量 >60%。
- 提升层：工具（ffprobe/抽帧/电平命令组合）/ 工作流（交付前固定自检）。触发词：交付前自检、四点抽帧、黑帧、削波、静音、字幕存在性、ffprobe 断言。

## r1256A-3 · 审片看“事先写好的契约”，不看“看着还行”（来源：GitHub `EH-bitcoin/true-story-video`·`README.md`（SHA `c4859cd8e77d33a1f2179e047dc8031b25297da1`，2026-12-12 r1256A 经 GitHub MCP 实拉，157★）；逐串命中 `a way to check the exported film` / `review_cut.py ... --contract` / `288 frames, 12 seconds and four English caption cues` / `--frames review-stills` / `a clean picture, the sound layers used in the film, an editable timeline, covers, evidence and assembly instructions` / `a timed handoff and identify the remaining render step`）

- **★把预期先写成契约文件，再让脚本核对**：`cut.json` 声明帧数/时长/字幕条数，`review_cut.py --contract` 对导出片逐项核，产出 JSON 报告；`--frames` 把标记时刻抽成静帧当证据。→ 判据：**“审过了”必须是“与契约逐项对上”**，不是“播放了一遍没看出问题”；契约同时是回归基线。
- **★抽样点按契约挑，不按手感挑**：示例固定 288 帧/12 秒/4 条字幕——数字可复核，换片换自己的契约。→ 判据：**没有数字的审片无法证明“这次和上次一样”**。
- **★交付两件套：可播成片 + 可改工程包**（干净画面、用到的声音层、可编辑时间线、封面、证据、装配说明）；只能写文本的 agent 应交付“定时交接单 + 剩余渲染步骤”，不许假装成片。→ 判据：**用户拿到只能看不能改的片子，等于把返工推给他**。
- **★素材要标性质：实测 / 由测量派生 / 替身**：镜头记录明确区分“实测脉冲”“由该测量合成的音”“另一天体的光学照片”。→ 判据：**把替身当实测画面用是事实性造假**，不是“素材不够”。
- 与 §r1253B-3 交付四件套分工：那条查“文件坏没坏”（黑帧/静音/丢字幕），本条查“内容对不对得上预期与素材性质”，重叠约 50%，独有增量 >55%。
- 提升层：工具（契约核对脚本与静帧证据）/ 工作流（两件套交付）/ 可复用 Skill（素材性质标注单）。触发词：cut.json、审片契约、静帧证据、工程包交付、实测/派生/替身。

## r1256C-2 · 旁白先定镜头长度，再对齐鼓点；人声一出现就压低音乐（来源：GitHub `fulln/cinevlog-agent`·`README.md`（SHA `30c0ea1f65066657221fadb913c1b0164c44e9c2`，2026-12-12 r1256C 经 GitHub MCP 实拉）；逐串命中 `先算好每句配音有多长，自动把镜头时长对齐到音乐鼓点上` / `人声出来时背景音乐还会自动变小` / `自动避开拍天空、模糊、乱晃的废片` / `零标记全自动` / `网页点选` / `examples/quickstart_demo.py`）

- **★时长分配顺序：配音 → 镜头 → 鼓点**：先测每句旁白的实际时长，按它切镜头，再把切点吸附到最近鼓点。→ 判据：**反过来（先卡点再配音）必然把话截断**；"踩点"和"讲完"冲突时，话优先。
- **★人声段自动压低 BGM（ducking），不做全程恒定音量**：混音时按旁白区间降音乐电平。→ 判据：**恒定音量下，要么人声听不清，要么音乐像没放**；这是"能听"与"好听"的分界线。
- **★选片按可测的画面质量排除废片**：避开拍天空、模糊、乱晃片段，并在选中片段上做平滑防抖，而不是全片统一加滤镜。→ 判据：**废片进片尾，观众只会觉得"手抖"**；先筛后稳，比事后调色便宜。
- **★两个入口共用一个渲染器**：全自动（丢文件夹即出片）与人工点选（网页勾选 + 写备注进 `roadmap.json`）最后都走同一份 EDL 渲染。→ 判据：**两条路径各写一套渲染，成片风格必然分叉**；共用渲染器时，人工只决定"选什么"，不重写"怎么剪"。
- **★先跑 10 秒自检再上真素材**：自带 demo 脚本现场造测试视频，验证"防抖 + 字幕 + 卡点 + 封面"整条管线，看到两个产物才算环境就绪。→ 判据：**拿真素材第一次试跑，失败时分不清是素材问题还是管线问题**。
- 与 §r1256A-3 契约审片 / 交付四件套分工：本条管**剪辑节奏与混音规则**，那两条管交付前核对；重叠约 30%，独有增量 >65%。
- 提升层：工具（时长测量与 ducking 混音）/ 工作流（配音优先的剪辑顺序）/ 可复用 Skill（两入口共用 EDL）。触发词：旁白优先、鼓点吸附、ducking、废片筛除、共用 EDL、10 秒自检。

## r1278B-2 · 回归基线用 LFS 托管、默认跳过下载：几百 MB 的成片不该待在普通历史里（来源：GitHub `heygen-com/hyperframes`·`README.md`，SHA `a2b8272917380c3b8e5346b60c59094bf5bb1156`，2026-12-12 r1278B 经 GitHub contents API 实拉）
- **基线是二进制，存储要与代码分开**：约 240MB 的黄金成片基线走 Git LFS 托管，普通 clone 不再把这堆 mp4 拖进对象库——否则每次拉代码都在为「只是改一行」付几百 MB。
- **默认不落地、按需再拉**：只读源码时用 `GIT_LFS_SKIP_SMUDGE=1` 跳过 LFS 内容，拿到的是指针文件；要跑逐帧回归的人才真正下载基线，读与跑的成本分开。
- **每台机器一次初始化**：`git lfs install` 是全局钩子，装一次即可；漏装时拉下来的仍是占位文本，回归会报「文件损坏」而不是「基线缺失」，容易误判成渲染坏了。

### r1298A-1 · 静帧扫描 + 事件密度两把尺（来源：`heygen-com/hyperframes-community-skills`·`skills/vox-explainer/SKILL.md`，SHA `f33835e7d7ce`）
- 渲染成片逐相邻帧算 MAD，连续低差并成静段；**静段 >3s 判规划缺陷**，返工回节拍表加分步揭示，不给画面加抖动。
- MAD 抓不到 creep，补**事件密度**：任意节拍内已写入的动作事件最大间隔 ≤3.0s。
- 阈值按体裁定（60–90s 解释片 3s；短广告 1.5–2s；口播长片放宽），不写死一套。
- 提升层：工具 / 工作流。触发词：dead-time sweep、still run、event density。

### r1298A-2 · 接缝量化 30px / 10%
- 换场前最后一帧 vs 换场后第一帧，同检测器找载体，比较中心与包围尺寸；中心差 ≤~30px、尺寸差 ≤~10%（1080p）。
- 超线即跳变；中心偏调下一镜锚点，尺寸偏调推镜终点 scale，不回改上一镜。
- 提升层：工具 / 工作流。触发词：pre-swap、post-swap、carrier。

### r1298A-3 · 字幕时钟：提前 0.2s + 15fps 网格
- `fr(t)=2·round((t−0.2)·15)`；文字 15fps 定格、底板逐帧动；字距≈一个空格 advance；字幕压暗部、跨皮肤加描边、屏上无句末句号。
- 提升层：工作流 / 工具。触发词：lead 0.2s、posterize、word gap、halo。

### r1298A-4 · 运镜前镜像外扩画板
- 左右 240px、上 480px、下 240px 反射填充，甩镜/横移/拉远不露边；镜像不拉伸。
- 扩完核对尺寸/帧率/帧数，不一致直接失败（静默补帧会让字幕与口型错位）。
- 提升层：工具 / 工作流。触发词：reflect pad、never show an edge。

## r1529C-2 · 短片先"只念字"再渲染：文案要能独立讲清、时长按品类给区间、静音可解、首两秒必须有与本主题相关的可见变化（来源：GitHub `Leonxlnx/cinetic`·`skills/cinetic-studio/SKILL.md`（SHA `2dea636ee251aeac719be75251f10c242456eba6`），2026-12-22 r1529C 经 GitHub MCP 实拉；逐串命中 `Make its point clear on mute` / `Give the first two seconds a visible change specific to the subject` / `Play the words alone at the planned pace, with UI and directions hidden` / `Could a viewer explain the product to a friend` / `Shorten it before considering a wrap` / `Earn the running time ... 16–22 s for a single feature, 20–28 s for an update, 22–32 s for a launch, or 25–38 s for a visual article` / `For an explicit duration, preserve it and deepen the story with new consequences` / `A three-second screen with just a cursor, slow reveal, camera drift or decorative loop needs another cut, another consequence or a shorter stay` / `Compare the weakest passage to the strongest at playback speed`；与 r1298A-1/2（静止段扫描、接缝测量）、r1298A-3（字幕提前 0.2s）分工：那三条管**成片像素与字幕**，本条管**渲染前的文案与时长契约**）

- **★渲染前先"只念字"：关掉画面与标注，按计划节奏把旁白/字幕念一遍**，念完问一句"听完能向朋友解释这是什么吗"。答不出就改文案，不要改画面。判据：**文案的合格线是听觉独立可解**——画面能补的量远小于写作者以为的；反过来，画面再炫也救不回一句没人听得懂的话。
- **★时长按品类给区间，开口稿不许无限拉长**：单功能 16–22s、更新 20–28s、发布 22–32s、图文解读 25–38s；用户明确指定时长时**保留该时长并把故事加深**（补新的后果/证据），禁止把同一段演示拖长或把已完成片加速。判据：**"凑时长"是唯一必然被看出来的偷工**——加的是同一件事的重复播放。
- **★静音可解是硬指标**：把声音关掉，画面仍要能说出核心主张；配套的还有"首两秒必须有一次与本主题相关的可见变化"（不是转场、不是装饰）。判据：**两秒内没有与主题相关的变化 = 观众已经划走**。
- **★三秒不动就剪**：三秒里只有光标移动、缓慢揭示、镜头漂移或循环装饰，就必须再加一刀、再给一个后果、或直接缩短停留。落地口径：粗剪阶段把**最弱的段落与最强的段落同速对比播放**，差异会立刻显形；有意的呼吸感要能被说明，否则就是"意外的等待"。
- **★一行一句，先缩短再考虑换行**：一句短话占满整个舞台（常见一到五个词），能缩短就不换行；换行等于承认这句太长。判据：**排版问题常常是文案问题**——句子能在不换行的情况下说清，就说明它够短。
- **与既有分工**：`pi-audio` 管音频侧（VAD/ASR/静音），本条管**开拍前的文字与节奏契约**；成片阶段的像素级复核仍走 r1298A-1/2/3。
- **提升层**：工作流（短视频前期文案与时长）/ 可复用 Skill（短片验收清单）。触发词：play the words alone、clear on mute、earn the running time、first two seconds、shorten before wrapping、weakest vs strongest at playback speed、three-second dead screen。
