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
