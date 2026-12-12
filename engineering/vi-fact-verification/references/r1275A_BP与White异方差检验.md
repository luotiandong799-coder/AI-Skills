# r1275A · Breusch-Pagan / White 异方差检验（VI · 2026-12-12 实拉）

## 来源（≥5 独立域一手，2026-12-12）
- Boston College 经济系 EC228 Chapter 8: Heteroskedasticity（fmwww.bc.edu/ec-c/F2003/228/EC228.f2002.nn08.pdf 与 f2012 版）：辅助回归 e_i²=d₀+d₁x₁+…+d_kx_k+v；`LM = n×R²`，H0 下 ~χ²_k；BP 可由 ANOVA F 或 LM 做；`bpagan`/`whitetst`（Baum/Cox/Wiggins STB v10 2000）；White = BP 加平方与交叉积（3 变量例 mpg²/weight²/length²/mpg×weight/mpg×length/weight×length 共 9 regressors，χ²(9)）；拒绝后用 robust SE；WLS 当 Var(u|x)=σ²h(x) 已知；robust 标准误 = White/Huber-White 三明治。
- 布里斯托大学 heteroTests vignette（stats.bris.ac.uk/R/web/packages/heteroTests/vignettes/statistical_theory_and_implementation.html）：LM=½σ̂⁻²êᵀX(XᵀX)⁻¹Xᵀê 等价 ê² 对 X 回归的 nR²；Koenker(1981) 学生化用 ê² 样本方差替代 normality-only 的 2σ̂⁴，同 χ²_k 参照但 heavy-tail 下 Type I 更稳；Park: log(ê²)=α+βlog x（t 比）；Harvey: ESS/(π²/2)~χ²_q。
- MetricGate 中文《如何解讀 Breusch-Pagan 檢定輸出結果》/《BP vs White 比較》/《什麼是異質變異性》：BP=nR²aux~χ²(k)；原始版(1979)除 σ̂²、假设正态、厚尾误拒；学生化(Koenker 1981)不除、多数软件默认（R bptest）；p<0.05 拒 H0、p≥0.05 只是未检出，须配残差对配适值图；修正顺序 稳健SE→WLS→变换反应变量→重设模型。
- GitCode《Statsmodels 回归诊断与设定检验实战指南》：het_breuschpagan 定义 diagnostic.py L1153，robust=True 默认 Koenker 学生化取 nobs*rsquared、robust=False 原始取 ess/2；返回 (lm, lm_pvalue, fvalue, f_pvalue)，F 版本中小样本更保守可靠；het_white L1233 用 np.triu_indices 生成 xi·xj，interaction_terms 默认 True；_check_het_test 要求 exog_het 至少两列含常数。
- EconometricsTutor《Breusch-Pagan Test Step by Step》：检测先残差散点图（wedge）再正式检验；三理由=报告清晰/效率判定(BLUE 则无需 WLS)/方差函数本身是研究对象的实质兴趣；四法定位 残差图→BP（默认）→White（BP 未拒仍可疑）→Goldfeld-Quandt（分组方差跳变）。
- 中文实证论文（pdf.hanspub.org/ass20170800000_56050135.pdf）：异方差下 OLS 仍无偏一致、R² 与调整 R² 不变，但 t/F/LM 失效；F=(R²/k)/[(1−R²)/(n−k−1)]~F(k,n−k−1)。

## 独点
1. BP/White 同 LM=nR² 架构、差异只在辅助回归右侧变量集；BP 不拒≠同方差，残差图可疑时上 White。
2. 原始 BP(1979) vs Koenker(1981) 学生化：厚尾误拒 vs 不依赖正态；默认报学生化，小样本优先 F 版。
3. 异方差不偏系数但毁推断、未拒≠证明；修正链稳健SE→WLS→log→重设模型。
