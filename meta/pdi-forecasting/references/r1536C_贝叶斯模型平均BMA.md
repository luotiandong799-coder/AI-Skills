# r1536C · 贝叶斯模型平均 BMA（Bayesian Model Averaging）· PDI 模块 · 2026-12-22 实拉

> 主题：把「用哪个模型」本身当未知量积分掉，给可结算预测分布。3 独点。判重五重锁全库「Bayesian Model Averaging / 贝叶斯模型平均」仅 r1534C 判非行 1 处提及、0 专节；与 §r795M 层级协调（加总一致）、§r706B 评分规则（评尺）、KB 中 forecast combination puzzle（简单平均强基线）分工不复用，四态=增＝加厚 `meta/pdi-forecasting`；豆包自留地 0 落地。

## 来源（2026-12-22 检索，≥5 独立域一手逐字）

1. `https://javiermeseguer.me/wiki/econometrics/concepts/bayesian-model-averaging`（WebFetch 200 逐字）— BMA 恒等式、Bayes factor、Occam's window、MC³、对数评分最优、与连续收缩区分、先验敏感性。
2. `https://javiermeseguer.me/wiki/econometrics/sources/hoeting-madigan-raftery-volinsky-1999`（Hoeting/Madigan/Raftery/Volinsky 1999 教程逐字摘录）— 两大计算瓶颈、Occam's window / MC³ / Laplace、软件与实证。
3. `http://mopl.as.ntu.edu.tw/web/ASJ/46/46-2-3.pdf`（陳昱璁等《應用貝氏模型平均法發展颱風路徑機率預報指引》，《大氣科學》46(2)，2018）— 台风路径四模式 BMA 实证、显著性分段与误差数字。
4. `https://conf.cwa.gov.tw/media/cwa_past_conferences/105/1.%E5%A4%A7%E6%B0%A3%E7%9B%A3%E6%B8%AC%E8%88%87%E5%88%86%E6%9E%90/1-18.pdf`（陳翠玲等《應用貝氏模型平均法整合ENSO海溫統計預報模型》，中央氣象局 2016 研討會）— CCA/CA/CLIPER 三模式、适用条件与失效点。
5. `https://ledger-investing-bayesblend.readthedocs-hosted.com/en/latest/user-guide/blending`（BayesBlend 用户指南，WebFetch 逐字）— BMA 两缺点、M-open 塌缩、pseudo-BMA / pseudo-BMA+。
6. `https://ima.qq.com/wiki/?shareId=a93df396e8a595c65ea7004f3352eeca4e6b1ae14175996a085d18d9382a1dc1&mediaId=pdf_c5f38db67293ba090248a7be266b8c83_740cf720172884ebed2e0604b04c17557310143750418100&action=openDetailDrawer&webFrom=10000171`（Yao et al. 2018 章节逐字）— M-closed 渐近最优与 collapse。

## §r1536C · 独点1 · 恒等式与预测最优性：把模型选择的不确定性算进区间

- Hoeting 1999 逐字：`Data analysts typically select a model from some class of models and then proceed as if the selected model had generated the data. This approach ignores the uncertainty in model selection, leading to over-confident inferences and decisions that are more risky than one thinks they are.` `Bayesian model averaging (BMA) provides a coherent mechanism for accounting for this model uncertainty.`
- 恒等式：`p(Δ|y) = Σ_{k=1}^{K} p(Δ|M_k,y) p(M_k|y)`，`p(M_k|y) = p(y|M_k)p(M_k) / Σ_l p(y|M_l)p(M_l)`，边际似然 `p(y|M_k) = ∫ p(y|θ_k,M_k) p(θ_k|M_k) dθ_k`；两两权重之比是 Bayes factor `B_kl = p(y|M_k)/p(y|M_l)`。模型选择取 `argmax`，BMA 取**全混合**。
- **★理论性质**：在适当对数评分下 BMA 的期望预测损失优于任一单模型（Madigan & Raftery 1994）；混合方差含 `between-model` 项，单模型条件推断会系统性低估不确定性。spike-and-slab Gibbs 的后验纳入概率本身就是「include/exclude」决策的 BMA 权重。
- 与连续收缩分工：BMA 在**离散模型空间**混合；horseshoe / Lasso 在**单一包容模型内**压系数；二者可组合但回答不同问题。与 §r795M 层级协调（同一模型内各层加总一致）正交。

## 独点2 · 两大计算瓶颈与三条可行路线

- 变量选择有 `2^p` 个模型，穷举与边际似然是两大瓶颈（Hoeting 1999）：
  1. **Occam's window**（Madigan & Raftery 1994）：两段剪枝——剔除预测远差于最优者（后验优势比 < C），可选剔除被更简单嵌套子模型支配的复杂模型，通常留 <100（常 <10）个模型。
  2. **MC³**（Markov chain Monte Carlo model composition，Madigan & York 1995）：在模型空间跑 Metropolis 链，add/drop 一项作邻域提议，平稳分布 `p(M|D)`。
  3. **边际似然近似**：共轭闭式、bridge sampling、Chib (1995) 恒等式、Laplace–Metropolis（Lewis & Raftery 1997）。R 生态 `BMA` 工具包。
- **★先验敏感性（不可忽略）**：边际似然可被模型内先验散布主导，如何设稳健的 within-model 先验仍有争议（g-prior 混合是一种答案）。

## 独点3 · M-closed / M-open 边界与实证反例

- **★渐近最优的前提是 M-closed**：真数据生成过程属于候选模型集 `{M_1..M_K}` 时，N→∞ 后验模型概率 collapse 到 KL 距离最小的真模型（Yao et al. 2018）。BayesBlend 逐字指出 BMA 两缺点：①各候选模型边际似然难算；②`BMA allocates weights as if the candidate models were the only plausible models`。在 **M-open** 下 N→∞ 权重仍全压在 KL 最近的候选上，不等于识别了真机制。
- **★M-open 替代**：pseudo-BMA（Yao et al. 2018）用 PSIS-LOO 的 ELPD（expected log pointwise predictive density）归一化取权重，而非边际似然；pseudo-BMA+ 先对 ELPD 作 Bayesian bootstrap 以纳入信息准则不确定性。
- 气象实证两例（一手 PDF）：①台风路径（NCEP/ECMWF/JMA/TWRF，2016 案例）：`p(y|f_k)·p(f_k|y^T)` 混合密度，012–048h 显著优于等权共识（T 检验 p<0.05），060–120h 不显著、084/096h 等权略佳；24h/48h 路径误差 65km / 110km，纬度改善大于经度（模式离散更大）。②ENSO 海温（CCA/CA/CLIPER，1980–2014 四指标）：BMA 在**信息明朗、模式间差异大（含偏估与变异量差异）**时较等权集成（EWE）有优势；短预报期因 `a_k + b_k f_k` 假设遇低相关模式失效，且 BMA 强依赖条件概率密度函数能否准确描述观测分布。
- **判据**：报 BMA 写四件——候选模型集与 `p(M_k)` 先验、边际似然近似法或 pseudo-BMA 的 ELPD 口径、权重与是否报 between-model 方差、M-closed / M-open 口径；只报「平均权重」不报先验与候选集完备性判不通过。触发词：BMA、Bayesian model averaging、posterior model probability、marginal likelihood、Bayes factor、Occam's window、MC³、pseudo-BMA、PSIS-LOO、M-open、between-model variance。
