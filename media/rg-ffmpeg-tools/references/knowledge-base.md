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
