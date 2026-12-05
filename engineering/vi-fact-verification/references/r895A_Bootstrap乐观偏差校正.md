# r895A | VI | Bootstrap 乐观偏差校正：同一数据训练又评估必然乐观，校正的是「训练=测试」这个偏差

> 独立实拉 2026-12-05，≥2 独立域一手交叉（PMC 7789544 全文 + BMC Med Res Methodol 全文）。module: VI。

## 三独点

1. **乐观偏差的来源是「推导集上既是训练样本又是评估样本」**：PMC 原文「their "apparent" predictive performances ... calculated in the derivation dataset are better than the actual performance for an external population」「This bias is known as 'optimism' in prediction models」。TRIPOD 等指南推荐 split-sample / CV / bootstrap 校正；split-sample「provides a relatively imprecise estimate」、CV「is not suitable for some performance measures」，bootstrap「provide stable estimates for performance measures with low biases」。验收先问「这个分数是不是在训练同一份数据上算的」，是则标记 apparent 不可直接外推。

2. **三种 bootstrap 校正与公式**：Harrell 法=B 个 bootstrap 重采样→每个样本建模型并在原样本评估得 θ_boot 与 θ_orig→乐观 Λ=mean(θ_boot−θ_orig)→校正分数=θ_app−Λ（PMC 逐字「Subtracting the estimate of optimism from the apparent performance ... θapp − Λ」）。Efron .632=apparent 与外部（out-of-bag）表现的加权平均，权重 0.632「derives from the approximate proportion of subjects included in a bootstrap sample」，可视为 CV 的扩展；.632+ 引入相对过拟合率 R（无过拟合趋近 .632、强过拟合趋近外部样本估计），γ「no information performance」（C-statistic 理论值 0.50）。pminternal CRAN 官方给出 .632 optimism=0.632×(Sapp−mean(Somit×w))。关键：**model_fun 必须实现完整建模流程**（含超参调优/变量选择/插补），否则低估不确定性。

3. **小样本下三法都有偏，不能盲信单一校正**：PMC 结论「Under relatively large sample settings (roughly, events per variable ≥ 10), the three bootstrap-based methods were comparable and performed well」「However, under small sample settings, all the methods had biases」；Harrell/.632 随事件占比增大出现 upward bias，.632+ 在极低事件分数（0.0625）反而轻微 downward bias，且正则化方法下 .632+ 的 RMSE 可能更大。BMC 对缺失数据补充：bootstrap 0.632+「representing a reliable method to correct for optimism」，MI 组合时先插补全数据再重采样（MI-Val）乐观偏倚，须 Val-MI（插补嵌在重采样内）或 MI(-y)-Val。落点：报模型性能须写明 apparent / 校正方法 / B 次数 / EPV，缺一则降结论强度。

## 来源与判非
- PMC7789544《Re-evaluation of the comparative effectiveness of bootstrap-based optimism correction methods》HTML 全文逐字 WebFetch 200（2026-12-05）。
- BMC Med Res Methodol doi:10.1186/s12874-016-0239-7 HTML 全文逐字 WebFetch 200（2026-12-05）。
- pminternal CRAN 官方 PDF（WebFetch 本地回退禁用如实登记；WebSearch 逐字摘要：boot_optimism/.632/Harrell 公式）。
- 与 §r884A 嵌套交叉验证（选择偏差 / 两层 CV 分离）、§r888A 多重插补（缺失值合并）、§r835A DCA（阈值净获益）分工：本条专管 bootstrap 乐观偏差校正的三法与公式、小样本边界。
