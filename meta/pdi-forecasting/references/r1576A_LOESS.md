# r1576A · LOESS / LOWESS 局部加权回归（PDI · 2026-12-23 真实来源实拉）

- 载体：`meta/pdi-forecasting/SKILL.md` v1.78.0
- 模块：PDI｜判重五重锁：SKILL.md / module-memory / KB / co-learn / 文件名 0 专节；四态=增（加厚现有，0 新建）；豆包自留地 0 落地；GH 自用仓 `luotiandong799-coder/AI-Skills` 0 同主题专节。
- 核心判据：每个预测点只用邻近窗口加权拟合低阶多项式，带宽与权重核决定平滑与非平稳跟踪

## 三独点
1. Cleveland LOWESS/LOESS：对每个目标 x0 取邻域，用 tricube 权重 w(d)=max(0,1−(|d|/h)^3)^3 与距离成反比加权拟合局部线性/二次模型，只取 x0 处拟合值
2. 带宽 h 是核心偏见—方差旋钮：h 小紧跟突变但易过拟合噪声，h 大平滑稳定但滞后于结构变化；稳健迭代（bisquare 降权离群）可防尖峰带偏曲线
3. 与全局回归/STL 的分工：LOESS 是非参数局部平滑、无显式季节分解，边界处外推不可靠（故预测应停在样本内或改配趋势模型）

## 一手证据与 URL（2026-12-23）
- https://www.jmp.com/support/help/ja/17.2/jmp/kernel-smoother-report.shtml
- https://vsp.pnnl.gov/help/vsample/LOWESS_Plot.htm
- https://charlescforgy.github.io/time-series-book/loess

## 模块记忆落点
- LOESS/LOWESS 对每个 x0 用 tricube 核按距离给邻域加权，局部拟合低阶多项式，只取该点值
- 带宽 h 控制偏差—方差与突变滞后，配稳健迭代 bisquare 降权可抑制离群点拉偏局部曲线
- 非参数局部平滑不具备外推能力，样本边界与未来预测须切给趋势/季节模型，勿直接把平滑曲线当预测
