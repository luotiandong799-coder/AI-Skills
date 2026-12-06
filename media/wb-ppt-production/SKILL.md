---
name: wb-ppt-production
description: >-
  数据驱动型 PPT 的批量生产工作流（Windows + WPS/Office COM）。当用户要做汇报/答辩/院校介绍/机构展示类 PPT，要求"按模板批量生成""数据图表自动排版""JSON 驱动出 PPTX/PDF"，或已有模板底图想复用版式时使用。核心是母版底图 + 图表脚本 + 构建脚本三文件分离、960×540 坐标网格、元素类型路由、字号阶梯与一组 WPS COM 兼容坑；产出可编辑 PPTX 与 PDF。不适用于飞书幻灯片在线文档、纯 HTML 幻灯片、单页海报。触发词：做PPT、批量生成PPT、数据汇报PPT、答辩PPT、院校介绍PPT、模板复用、WPS COM、pptx 自动生成。
version: 1.0.0
agent_created: true
sources:
  - GitHub `yb2460/harness-anything` · `WPS/README.md`（PPT 自动化架构、布局规范、图表规范）
  - GitHub `yb2460/harness-anything` · `WPS/PPT制作/WPS-PPT自动化制作-完整工作流.md`（三文件分离、坐标表、元素规范、报错表）
  - GitHub `yb2460/harness-anything` · `WPS/ppt-engine/README.md`（引擎化封装、七个 WPS 兼容坑）
module: PI
modules: PI
---

# wb-ppt-production（数据驱动 PPT 生产）

适用：**版式固定、内容变化**的 9–15 页演示（院校/机构介绍、数据汇报、答辩）。先定版式与坐标，再灌数据；不做"一页一页手工调"。

## 一、三文件分离（先立骨架）

```
work/
├── template_bg.png   # 母版底图：从用户 PPTX 的 media 里取一张 16:9 图
├── gen_charts.py     # 所有图表，输出到 images/，透明底
├── build_ppt.py      # 只做两件事：读 slides 数据 → 按 type 路由画元素
├── images/           # chart_*.png
└── out/              # output.pptx / output.pdf
```

判据：**改内容只动 slides 数据，改品牌只动顶部 3 个颜色常量，改图表只重跑 gen_charts.py**。三者互相不 import，任何一处改动不需要读另外两个文件。

## 二、五步工序

1. **提母版**：解压 PPTX，取 `ppt/media/*.png` 中最大的一张另存 `template_bg.png`；确认 16:9。没有模板就让用户给一版，不凭空设计母版。
2. **定品牌与事实**：查品牌色 HEX、排名/规模/年份等数据，逐条留来源；查不到就标待核实，不编数。
3. **出图表**：matplotlib，`transparent=True`、`dpi≥250`、文字 `#333333`、品牌色只用于柱/块填充；每张图单独存 PNG。
4. **装页面**：先写页面清单（页标题 + 每页 elements），再按坐标表填；每页 ≤80 中文字、≥2 种视觉元素（图/表/卡/编号圆）。
5. **构建与目视**：先 `taskkill` 掉 wps/wpp 释放锁，再跑构建；WPS 可见模式逐页看一眼，导出 PDF 核对页数与溢出。

## 三、坐标网格（960×540 pt）

| 元素 | x | y | w | h | 规格 |
|---|---|---|---|---|---|
| 顶部品牌条 | 0 | 0 | 960 | 4–6 | 品牌色 |
| 页面标题 | 60 | 14 | 840 | 38–44 | SimHei 40–48，品牌色，居中，无装饰线，≤4 字 |
| 内容起始 | — | **≥90** | — | — | 标题下至少留 24pt；宁多勿少 |
| 左图 | 30–50 | 90–100 | 440–520 | 210–260 | 等比，不压标题 |
| 右文每行 | 545–580 | 92 起 | 350–420 | 22–26 | 行距 34–36，一行一个文本框 |
| 底部总结条 | 30 | 498 | 900 | 28 | 品牌色底 + 白字 14pt |
| 安全下边界 | — | ≤518 | — | — | 任何元素不得越界 |
| 2×3 卡片 | 22/332/642 | 80/225 | 295 | ≈145 | 仅顶部 4–5pt 彩线，无灰底 |

## 四、字号阶梯

H1 40–48（SimHei，品牌色）/ H2 24–26 / H3 20–22 / 正文 18–20（#333）/ 卡片说明 16–17 / 注释 14–15（#666）/ 表格 13–15 / 大数字 28–36（Arial）/ 数字标签 13（#666）/ 底条 14（白）。

## 五、元素路由（type → 一个绘制函数）

`text`（x/y/w/h/text/fs/color/bold/align/font/line_spacing）、`image`、`shape`（rect/circle/line）、`table`（rows/cols/data/header_color）、`card_list_wide`（目录：编号圆+标题+副标题）、`num_big`（数字 40% + 间隙 10% + 标签 50%，防重叠）、`tagline_bar`（固定 y=498）。

判据：**新增版式=新增一个 type 和一个函数**，不改主循环；主循环只有"遍历 slides → 遍历 elements → `ROUTERS[type]`"。

## 六、设计铁律

- 标题居中、无下划线、≤4 字；标题与首个内容至少隔 24pt。
- 每页一个主张：≤80 中文字；图表/表格/卡片至少两种。
- 表格：≤10 行（含表头）、≤3 列、行高 ≥28；长文本先缩写或拆页，不靠缩字号硬塞。
- 图表：透明底、黑字、无白字/浅灰字；品牌色只做色块；同一页图表风格统一。
- 背景母版铺满，任何元素不遮挡底图关键区。

## 七、WPS COM 七个坑（引擎层已内置规避）

1. `Adjustments.Item(1)=x` 在 Python 里语法错误，写 `sp.Adjustments[1] = x`。
2. `Bold` 只在 `True` 时赋值；部分 WPS 版本赋 `False` 会抛异常。
3. `WordWrap=False` 与居中/右对齐同用会让文字跑出页面；**默认用 `True` + 控制列宽/字数**，只有左对齐短文本才考虑 `False`。
4. 多行 + 垂直居中在 WPS 会算错；改顶对齐 + 手动下移。
5. `AddTable` 的单元格边框 API 不稳定；表格用矩形拼接（表头色块 + 交替底色 + 文本框）。
6. 生成前必须 `taskkill` 释放 WPS 锁，否则 `SaveAs` 可能静默失败、产出 0KB。
7. 中文字体固定"微软雅黑"/SimHei；系统缺字体会显示方块。

## 八、交付前验收

- PPTX 能打开、页数与清单一致、PDF 页数一致；
- 逐页看：标题未压内容、右文未越界、表格未换行遮挡、数字与标签不重叠、图表未盖住母版；
- 数据页能指回来源；待核实项有标记；
- 保留 `slides` 数据与 `template_bg.png`，便于下一版只换数据重跑。

详细坐标表、元素 JSON 结构、图表模板与报错对照见 `references/knowledge-base.md`。
