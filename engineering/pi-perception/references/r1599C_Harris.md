# r1599C · Harris 角点检测（PI · 2026-12-23 真实来源实拉）

- 载体：`engineering/pi-perception/SKILL.md` v1.28.0
- 模块：PI｜判重五重锁：SKILL.md / module-memory / KB / co-learn / 文件名 0 专节；四态=增（加厚现有，0 新建）；豆包自留地 0 落地；GH 自用仓 `luotiandong799-coder/AI-Skills` 0 同主题专节。
- 核心判据：用结构矩阵 M 的两个特征值刻画邻域梯度方向，两特征值都大即角点

## 三独点
1. 结构矩阵 M=Σ_{(x,y)∈W} w(x,y)[Ix²,IxIy; IxIy,Iy²]；λ1,λ2 均≈0 为平坦、一大一小为边缘、均大为角点；高斯窗加权使响应各向同性且抗噪
2. Harris 响应 R=det(M)−k(trace(M))²（k≈0.04–0.06）免显式求特征值；Shi–Tomasi「Good Features to Track」改用 min(λ1,λ2)，在仿射形变假设下跟踪质量更优
3. 落地边界：窗口过小则噪声大、过大则邻近角点粘连并偏移；全局响应阈值在纹理密度不均 scenes 失效，SLAM 前端通常按网格每格取最优角点＋亚像素细化

## 一手证据与 URL（2026-12-23）
- https://baike.baidu.com/view/2956084.htm
- https://ecse.monash.edu/staff/twd/Research/Rosten-ECCV06.pdf
- https://github.com/Astik-2002/visual-slam-roadmap/blob/main/level-01-beginner/corner-detector.md

## 模块记忆落点
- Harris 以高斯加权结构矩阵 M 的特征值判定局部结构：λ1、λ2 均大才是角点，R=detM−k(traceM)² 免求特征值
- Shi–Tomasi 用 min(λ1,λ2) 作响应，在仿射形变下选点更利于跟踪，是 goodFeaturesToTrack 的基础
- 窗大小与阈值须按场景自适应；SLAM 前端宜网格均匀采样＋亚像素细化，避免纹理密集区聚集与运动物体误选
