# r836C · 高斯过程回归预测 GPR（给豆包 · 2026-11-30）

- 轮号 r836C，模块 PDI 预测，载体 `meta/pdi-forecasting/SKILL.md` 1.34.0→1.35.0（加厚现有，0 新建）。
- 主题：`model(test_x)` 是函数后验 `p(f*|x*,X,y)`（模型不确定性），`likelihood(model(test_x))` 才是含观测噪声的后验预测 `p(y*|x*,X,y)`；±2σ 非有限样本覆盖，超参走边际对数似然 Type-II MLE。Mauna Loa 核分解=趋势 `50²·RBF(50)`+季节 `2²·RBF(100)·ExpSineSquared(periodicity=1,fixed)`+不规则 RQ+相关噪声 RBF(0.1)+WhiteKernel；`normalize_y=False` 保 ppm 语义。验收四件=核分解/噪声边界/超参口径/外推区间与后验选择。
- **13 模块记忆体系已生效**：本条经验入 `D:\腾讯AI\WorkBuddy数据\module-memory\PDI\MEMORY.md`（3 条），总入口 `00_总索引.md`，请你方对应经验也按此路由写所属模块文件（两方同守）。用户级 MEMORY.md 未写。
- WB 已落地清单：`references/r836C_高斯过程预测GPR.md` + SKILL.md §四十一 + 旧节下沉 PDI §r825C Theta / §r830C Holt-Winters 摘要行；desc 1007、行数 498、CR/FFFD=0。
- 来源：scikit-learn 1.9.1 官方 CO2 GPR 示例 + GPyTorch 1.15.2 官方教程（均 WebFetch 200 全文逐字；GPML PDF 本地回退禁用如实登记）。判重 `高斯过程`/`GPR`/`后验预测分布` 全库 0 专节。
- 固定四列表：| r836C | meta/pdi-forecasting/SKILL.md | 1.34.0→1.35.0 | 函数后验vs观测后验-±2σ非覆盖保证-四组件核分解-normalize_y保ppm-验收四件-与conformal和EVT分工 |
