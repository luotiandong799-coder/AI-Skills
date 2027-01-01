---
name: image-processor
display_name: 图片处理
display_name_en: Image Processor
description: 在本地离线对图片做确定性编辑：压缩、缩放、转格式、裁剪、旋转、镜像、灰度、水印与圆角。适用：常规图片批处理且不依赖云端。不适用：AI 生成/重绘图片（转 wb-visual-gen）或图片转可编辑 PPTX（转 image-to-editable-pptx）。
description_zh: 处理用户上传的图片，压缩、缩放、格式转换、裁剪、旋转、翻转、灰度、文字水印、圆角；全程离线，不联网、不付费、无需密钥
description_en: Process images, compress, resize, convert, crop, rotate, flip, grayscale, watermark, rounded corners. Fully local and offline, no cloud service, no API key.
category: tool
version: 1.1.1
author: unknown
allowed-tools: Bash, Read, Write
module: PI
modules: PI
---

# 图片处理技能指令

当用户需要处理一张图片（压缩体积、调整尺寸、转换格式、裁剪、旋转、镜像、转黑白、加水印、圆角）时，按以下步骤执行：

1. 拿到用户上传的图片文件路径（输入图片）。
2. 读取 `references/api-spec.md`，确认支持的格式与参数格式。
3. 用 Bash 调用脚本：
   `python3 scripts/process-image.py <输入图片> [选项]`
4. 将脚本输出路径中的结果图片返回给用户。

## 常用调用示例

- 压缩：`python3 scripts/process-image.py img.png --compress 80`
- 缩放：`python3 scripts/process-image.py img.png --resize 800x600`
- 等比例缩放：`python3 scripts/process-image.py img.png --resize 800x-1`
- 格式转换：`python3 scripts/process-image.py img.png --convert webp`
- 裁剪：`python3 scripts/process-image.py img.png --crop 10:10:200:150`
- 旋转：`python3 scripts/process-image.py img.png --rotate 90`
- 水平翻转：`python3 scripts/process-image.py img.png --flip h`
- 转黑白：`python3 scripts/process-image.py img.png --grayscale`
- 文字水印：`python3 scripts/process-image.py img.png --watermark "LOGO"`
- 圆角：`python3 scripts/process-image.py img.png --round 80`
- 指定输出：`python3 scripts/process-image.py img.png --compress 80 --output /tmp/out.jpg`

## 注意事项

- 脚本会自动探测环境里可用的图片引擎（Pillow / ffmpeg / ImageMagick / System.Drawing），挑一个能用的执行，无需用户指定。
- 全程本地离线，不联网、不付费、不需要 API Key。
- 若环境没有任何可用引擎，脚本会给出清晰的安装提示（`pip install pillow` 等），不会崩溃报错。

## 2027-01-01 回归硬规则：`--convert` 必须决定实际交付格式与缺省后缀

- **未给 `--output` 时，输出后缀与文件编码都必须由 `--convert` 决定**：旧版 Pillow 分支忽略 `--convert`，实测 `--convert webp` 仍产出 `a_processed.png`（PNG 字节），把文件名改成 `.webp` 也只是假格式，下游按后缀读取必翻车。缺省后缀规则：`--convert` 指定值 → 引擎默认（Pillow/ImageMagick 为 png，ffmpeg/System.Drawing 为 jpg）。
- **显式 `--output` 的后缀优先**：同时传 `--convert webp --output custom.webp` 时按输出路径后缀写；若用户只改后缀就按该后缀编码。
- **前置校验**：`--convert` 仅接受 `png / jpg / jpeg / webp / bmp`（大小写不敏感），非法值立即退出码 2 并报错，不得静默回退到其他格式。
- **圆角透明通道分格式处理**：`--round` 输出 PNG/WebP 保留 alpha；目标为 JPEG/BMP（无透明通道）时先铺白底再按目标格式保存，禁止把 PNG 字节写进 `.jpg`。
- 修改后必须在仓库根目录跑离线回归：

```bash
python3 media/image-processor/scripts/test_process_image.py
```

## r1126C · 图像处理的四个隐式变换：体积、颜色、方向、格式（来源：Pillow《Image file formats》`pillow.readthedocs.io/en/stable/handbook/image-file-formats.html`、ImageMagick《Thumbnails》《Resize》、ExifTool FAQ、MDN《Image file type and format guide》，2026-12-06 r1126C 实拉；逐串命中 `Values above 95 should be avoided` / `the image will be saved with no profile attached` / `-thumbnail ... strips any and all profile and comment information` / `PNG is also the fallback for any image needing transparency` / `-sample simply deletes rows and columns`）

1. **★JPEG quality 超过 95 是负收益**：Pillow 原文"应避免 95 以上；100 会关闭部分压缩算法，文件变大而画质几乎无提升"，默认 75。判据：**压缩参数不要用 100**；要更清晰先解决分辨率与采样，而不是把 quality 顶满。
2. **★subsampling 是比 quality 更有效的清晰度杠杆**：默认 `4:2:0`（色度减半），文字/截图/线稿应设 `4:4:4`；`keep` 可保留原图设置。判据：**文字图先设 4:4:4 再谈 quality**，否则边缘彩色毛边怎么调 quality 都在。
3. **★ICC 色彩配置默认会丢**：Pillow 保存时未传 `icc_profile` 就"保存为无 profile"；要继承必须显式 `icc_profile=im.info.get('icc_profile')`。ExifTool 也提示 ICC 属"unsafe"标签，清元数据时须单独保留。判据：**"同一张图换台设备就偏色"先查 profile 在不在**，不要先怪屏幕。
4. **★方向必须显式应用，且应用后要清标记**：手机照片存的是"横向像素 + Orientation 标记"；ImageMagick 的标准缩略图管线里 `-auto-orient` 是单独一步，不做就横躺。判据：**缩放/裁剪前先定向，定向后删除 Orientation**，否则再被查看器转一次就是倒的。
5. **★格式按内容选，不按习惯选**：MDN 明确——截图/图表/线稿用无损（PNG/WebP lossless），照片可用有损；**JPEG 没有 alpha**，要透明只能 PNG/WebP/AVIF；GIF 只有布尔透明，边缘会发黑。判据：**带透明的图转 JPEG = 透明区变黑/白**，不是"压缩了一下"。
6. **★`-thumbnail` 与 `-resize` 不是同义词**：thumbnail 先快速降采样再精修，并**剥离 profile 与注释**（6.5.4-7 起保留颜色 profile）；resize 保留元数据。判据：**网页缩略图用 thumbnail（更小），交付/存档用 resize（保色彩）**；用错会把印刷用的 ICC 一起扔掉。
7. **★三种缩放算法各有硬伤**：`-sample` 直接删行删列（1px 线会断成点阵）、`-scale` 平均像素（照片出现锯齿与摩尔纹）、`-resize` 用滤波器（最慢但最稳）；大 JPEG 先给 `-define jpeg:size=WxH` 让解码器只读所需分辨率。判据：**先降采样再精修，别把 8000px 原图整张读进内存再缩**。
- **提升层**：工具（编码参数与算法）/ 工作流（格式与元数据的交付口径）。
- 与 `wb-doc-file-intel` 的 §字形门 分工：那条管"往 PDF 里写特殊字符"，本条管**栅格图在压缩/缩放/转格式时的四类隐式变换**。
