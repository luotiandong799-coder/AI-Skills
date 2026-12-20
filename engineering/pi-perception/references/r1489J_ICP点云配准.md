# r1489J · ICP 点云配准（PI · 2026-12-20 实拉）

> 判重五重锁：SKILL 节标题 + refs 目录（12 篇无同名）+ module-memory/PI + co-learn 全库 0 专节；四态=增（加厚现有 pi-perception）。与 r1411C 光束法平差（联合优化所有相机与点）、r1382B RANSAC（概率假设-验证）正交：本条专管"对应关系未知时的迭代最近点刚体对齐"。

## 一、算法两步交替（Besl & McKay 1992）
- ICP 对齐源点云 P 与目标点云 Q，求旋转 R∈SO(3) 和平移 t；Besl & McKay 1992 提出（Chen & Medioni 同期独立提出 point-to-plane 相关方法），是 LiDAR 里程计、扫描匹配、3D 重建、物体位姿精修的基础（robotics.growbotics.ai/zh/glossary/terms/iterative-closest-point；百度百科 ICP）。
- 目标函数 `E(R,t) = (1/n) Σ_i min_j |R p_i + t − q_j|²`（最近点均方距离）；交替两步：
  1. **建对应**：当前变换下，源点每个点在目标点云找最近邻（k-d 树加速），得到暂定对应；
  2. **求刚体变换**：给定对应，最小化 Σ‖q_i − (Rp_i+t)‖² 有 SVD 闭式解——去中心化点 `p'_i=p_i−p̄`、`q'_i=q_i−q̄`，互协方差 `H=Σ p'_i (q'_i)^T`，`H=USV^T`，最优 `R=VU^T`；**det(R)=−1 时是反射而非合法旋转，须翻转 V 最后一列符号重算**；平移 `t=q̄ − R p̄`（guyuehome.com/wap/detail?id=2074028542389153794；cv-learn.com）。
- 施加变换后重找最近点、重复直到收敛（两次迭代误差相对变化/变换参数变化低于阈值或达最大迭代）。工程上用累积变换矩阵而非反复改原始点坐标，避免坐标漂移（guyuehome）。
- **单调收敛定理**：每轮 E(R_{k+1},t_{k+1}) ≤ E(R_k,t_k)，有限点集迭代在有限步到达不动点（algorithm.tamnd.com/iterative-closest-point；cv-learn）。

## 二、局部极小：最关键的边界
- **ICP 只收敛到局部极小值，需要好的初始位姿**（来自里程计/IMU/粗全局配准）。初始错位大时最近邻关联错误，算法锁定错误对齐；结果在局部误差最小但全局完全错（robotics.growbotics.ai；guyuehome；cv-learn）。
- **退化几何**：平坦地面、长隧道等场景某些方向不受约束，结果漂移；标准 ICP 只估刚体变换，不处理缩放与形变（robotics.growbotics.ai 常见误解条目）。
- **必须保证足够重叠区域**，否则对应无意义（guyuehome）。
- **与相关算法分工**：Kabsch/四元数/Wahba 只解"给定对应求最优刚体"，ICP 多了"搜索对应"这一步（algorithm.tamnd.com）。

## 三、变体与工程要点
- **点到平面 ICP（point-to-plane）**：测每个点到其匹配点处切平面的距离，结构化场景收敛更快（Chen & Medioni 同期；robotics.growbotics.ai；百度百科）。
- **Generalized ICP**：对两个点云都建模局部表面协方差；point-to-line（PL-ICP）、NICP 等改进针对初值敏感/收敛慢/噪声离群敏感（robotics.growbotics.ai；百度百科）。
- **实用管线**：降采样 + k-d 树近邻搜索 + 剔除距离过远或法线不一致的点对（robotics.growbotics.ai）；求解从四元数/SVD 解析解发展到非线性优化、多尺度技术（百度百科）。
- **应用**：LiDAR 里程计/扫描匹配、SLAM 回环验证、抓取前物体位姿精修、多扫描合并 3D 模型、实时传感器对先验地图定位（robotics.growbotics.ai）。
- **与 PI 既有条目分工**：r1385C 张正友标定求相机内参/畸变，r1411C BA 联合优化位姿与 3D 点，r1382B RANSAC 从离群中稳健估模型；ICP 是"已有合理初值时的精细配准"，与粗配准（RANSAC/特征匹配）串联使用。

## 来源（≥5 独立域一手逐字，均 2026-12-20 检索）
1. Open Source Robotics Hub ICP 词条 https://robotics.growbotics.ai/zh/glossary/terms/iterative-closest-point
2. 百度百科 ICP 算法 https://baike.baidu.com/item/ICP/4950351
3. 古月居 ICP 详解（SVD 与 det 校验）https://guyuehome.com/wap/detail?id=2074028542389153794
4. algorithm.tamnd.com（收敛定理与问题定义）https://algorithm.tamnd.com/iterative-closest-point
5. cv-learn Visual SLAM Roadmap https://www.cv-learn.com/visual-slam-roadmap/zh/level-04-rgbd-slam/icp
