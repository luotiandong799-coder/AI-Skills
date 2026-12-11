# 知识库


### r1241B-2
- **★结构就是时间表**：外层 stage 带 `data-composition-id` / `data-width` / `data-height`；每个元素用 `data-start` / `data-duration` / `data-track-index` 声明起止与轨道，音频同法。→ 判据：**时间写在元素属性上，渲染器才能任意跳到某一帧重建画面**。
- **动画必须「可寻址」**：动画对象先 `paused: true` 建时间线，注册到 `window.__timelines[compositionId]`，由渲染器按帧设置进度。→ 判据：**依赖真实时钟的 setTimeout / requestAnimationFrame / 壁钟 CSS 动画不可复现，不能进回归**。
