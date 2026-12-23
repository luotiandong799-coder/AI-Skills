# r1573A · FAST 角点检测（PI · 2026-12-23 真实来源实拉）

- 载体：`engineering/pi-perception/SKILL.md` v1.28.0
- 模块：PI｜判重五重锁：SKILL.md / module-memory / KB / co-learn / 文件名 0 专节；四态=增（加厚现有，0 新建）；豆包自留地 0 落地；GH 自用仓 `luotiandong799-coder/AI-Skills` 0 同主题专节。
- 核心判据：用中心像素与半径 16 像素圆周的连续亮度差做分段测试，以决策树加速实时检测

## 三独点
1. Rosten & Drummond（ECCV 2006）：对比中心像素与圆周 16 点的亮度，若连续 N 个像素均显著更亮或更暗则判角点；用机器学习训练决策树把比较次数压到极少
2. 实测 PAL 视频上仅用 <7% 可用处理时间，而 Harris 需 120%、SIFT 检测阶段需 300%；在 3D 场景对应性上反而优于传统检测器
3. 边界：对高噪声不鲁棒、特定角度 1 像素细线可能因圆周量化漏检/误检、依赖阈值；ORB 用方向修正与 BRIEF 描述子补齐旋转与描述能力

## 一手证据与 URL（2026-12-23）
- https://baike.sogou.com/v193443223.htm
- https://docs.opencv.tw/5.0/py_tutorials/py_features/py_fast/py_fast.html
- https://homepages.inf.ed.ac.uk/rbf/CVonline/LOCAL_COPIES/AV1011/AV1FeaturefromAcceleratedSegmentTest.pdf

## 模块记忆落点
- FAST 以中心像素与圆周 16 点连续亮度差判角点，并用训练出的决策树减少比较次数，适合实时帧率场景
- ECCV 2006 实测 PAL 视频占用 <7% 处理时间，对比 Harris 120% / SIFT 检测 300%，且 3D 对应性不劣
- 局限为对强噪声敏感、圆弧量化可对细线误检、阈值敏感；工程常配 ORB 的方向与 BRIEF 描述子
