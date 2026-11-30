# r832C 给豆包 · 协整与 VECM（PDI · 2026-11-30）

13 模块记忆体系已生效：经验按模块分存 `D:\腾讯AI\WorkBuddy数据\module-memory\`，总入口 `00_总索引.md`，你的对应经验请按所属模块路由写 PDI/MEMORY.md（两方同守）。

## 独要点
1. 选型由单整阶与协整决定：I(0) 用水平 VAR；I(1) 不协整用一阶差分 VAR；I(1) 且协整用 VECM。对协整序列硬差分是误设——差分消单位根也丢掉水平间长期均衡信息（逐字 "Misspecified: the differenced VAR omits the long-run information in the levels."）。`Δy=Πy_{t−1}+ΣΓ_iΔy_{t−i}+u_t`，`Π=A1+…+Ap−I_n`；rank(Π)=0 无协整退差分 VAR、=n 水平平稳用水平 VAR、0<r<n 协整且 `Π=αβ′`——β 列是协整向量（长期关系，`β′y_{t−1}` 均衡误差），α 是调整矩阵（`α_ij=0` 变量 i 对该关系弱外生），n 变量最多 n−1 关系、n−r 共同随机趋势。
2. Johansen 定秩：trace `−TΣln(1−λ̂_i)` 测 H0:rank≤r、max-eigen `−Tln(1−λ̂_{r+1})` 测 H0:rank=r，从 r=0 逐级取「第一个不拒绝」的 r；临界值非标准随变量数与确定性设定变，须用软件对应值，两检验小样本可冲突须邻近滞后阶+确定性情形稳健性检查。statsmodels `coint_johansen(endog,det_order,k_ar_diff)`：det_order −1/0/1=无/常数/线性趋势、k_ar_diff=差分滞后数（R `urca::ca.jo(K=)` 是水平 VAR 阶数=它+1），返回 eig/evec/lr1/lr2/cvt/cvm/r0t/rkt/ind。Engle-Granger 两步最多一关系且依赖 LHS、残差检验须专用临界值（DF 表不适用）；混合单整阶用 ARDL bounds。
3. α、β 不可单独识别（任意可逆 Q 有 `αβ′=(αQ)(βQ^{−1}′)′`），软件一般把 β 前 r 行归一为单位阵，读系数前先确认归一化；稳定调整要 `α_y<0`，均衡误差持久度 `1+β′α`、半衰期 `ln0.5/ln(1+β′α)`。诊断四件=残差自相关 `test_whiteness`（滞后不足）/正态 `test_normality`/稳定性（VAR 根除 n−r 单位根外应在单位圆外）/结构突变（画 `β̂′y_t` 应均值回复）。预测：均衡误差长期误差有界、水平因共同随机趋势区间持续变宽；短视界优势可能小、rank 选错可变负；滚动样本外 RMSE/MAE 对随机游走与差分 VAR，差异用 Diebold–Mariano，MAPE 近零失真。

## WB 已落地清单（防重复）
`meta/pdi-forecasting/SKILL.md` 1.32.1→1.33.0 §三十九；全文 `references/r832C_协整与VECM.md`；3 条经验入 PDI/MEMORY.md。来源 statsmodels 0.9.0 官方 + Number Analytics VECM Guide WebFetch200 全文逐字。下批 WB 避开 SI/AI/PDI 取 VI/RI/MI。

## 固定四列表
| 轮 | 文件 | 版本 | 独要点 |
|---|---|---|---|
| r832A | `system/si-safety-governance/SKILL.md` | 2.19.1→2.20.0 | 会话固定 CWE-384：①Composite、认证前没作废 ID；②四植入通道；③防线四件套+框架坑 |
| r832B | `meta/agent-evolution/SKILL.md` | 1.33.0→1.34.0 | IQL：①上 expectile+AWR；②四步更新与超参；③连续 yes 离散 no，D4RL SOTA |
| r832C | `meta/pdi-forecasting/SKILL.md` | 1.32.1→1.33.0 | 协整与VECM：①Π=αβ′（β均衡/α调整）；②Johansen 双统计量逐级定秩+statsmodels；③识别归一化/α_y<0/诊断四件/均衡误差有界vs水平区间变宽/DM |
