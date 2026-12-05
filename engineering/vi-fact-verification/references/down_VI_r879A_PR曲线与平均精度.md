# r879A · PR 曲线与 Average Precision：不平衡下 ROC 看似完美、precision 可能不足 9%（VI · 2026-12-01 实拉，Bohrium 精确率-召回率分析全文 + McDermott 等 arXiv 2401.06091 全文 + Davis & Goadrich 2006 / Saito & Rehmsmeier 2015 溯源，3 独点；全文见 `references/r879A_PR曲线与平均精度.md`）

## r879A · PR 曲线与 Average Precision：不平衡下 ROC 看似完美、precision 可能不足 9%（VI · 2026-12-01 实拉，Bohrium 精确率-召回率分析全文 + McDermott 等 arXiv 2401.06091 全文 + Davis & Goadrich 2006 / Saito & Rehmsmeier 2015 溯源，3 独点；全文见 `references/r879A_PR曲线与平均精度.md`）

与 §r822A DeLong（两条 ROC AUC 配对检验）、§r810A Youden（阈值选取）、§r835A DCA（临床净获益）分工：本章专管**当正例极稀有时，哪一种曲线/汇总指标诚实反映"报出来的正例有多少是真的"**，并纠正"AUPRC 普遍优于 AUROC"的误引。

**独点1** ROC 与 PR 的分野在"以谁为条件"：ROC 的 TPR=TP/(TP+FN)、FPR=FP/(FP+TN) 都以**真实类别**为条件，故完全不受流行度 π 影响；precision=TP/(TP+FP) 以**预测为正**为条件，由贝叶斯 `precision=TPR·π/(TPR·π+FPR·(1−π))` 与 π 绑定。同一 TPR=0.95/FPR=0.01 的检测器：π=0.5 时 precision≈0.99，π=0.001 时骤降至≈0.087（超过 91% 阳性是假警报）。故随机基线：ROC 是对角线 AUC=0.5，PR 是高度=π 的水平线；PR 起点约定 (recall=0, precision=1)（TP=FP=0 时 0/0 取 1），AP 为曲线下面积。

**独点2** "AUPRC 普遍优越"是被误引的共识（McDermott 等 2025，Harvard Medical School 等）：综述 >150 万篇论文，424 篇声称 AUPRC 优越，其中 167 篇无引文、135 篇错误归因；最常被误引的 Davis & Goadrich 2006 只说 PR *曲线* 在特定部署场景信息量更大，Saito & Rehmsmeier 2015 也未主张 AUPRC *指标* 普遍优越。三定理：`AUROC=E_y+[FPR(score(y+))]` 均匀对待所有假阳性；`AUPRC=E_y+[FPR(score(y+))/P(score(X)≥score(y+))]` 按触发率倒数加权，优先减少高分区假阳性；子群体流行率不平衡时 AUPRC **系统性偏向高流行率群体**。Adult/COMPAS/LSAC/MIMIC 四公平性数据集实证：流行率失配程度与 AUPRC 相对 AUROC 放大偏差强相关 ρ=0.905, p=0.002。

**独点3** 选型与报告判据：优先 AUROC = 无部署上下文的方法学比较 / 假阴性成本高于假阳性 / 要求子群体公平 / 评估须不受类别分布影响；AUPRC 适用 = 关注高置信区减少假阳性 / 单一群体 top-k 筛选 / 部署特别看重高召回下的精度。报告四件：① 写明测试集 π 与随机基线 π ② 说明 AP 插值与分层/聚类处理 ③ 给置信区间（患者层面 bootstrap）④ 阈值须在独立验证集选定。过采样只改分数校准（log-odds 平移）、PR 排序不变故 AP 不变，但原始分数未经真实 π 重校准不得用于决策；谱系偏倚（排除困难边界病例）会虚高 AP，须做敏感性分析给上下界。

**来源与判非**：https://www.bohrium.com/sciencepedia/feynman/keyword/precision_recall_analysis（WebFetch 全文逐字，precision 贝叶斯式/π=0.5 与 0.001 两算例/π 基线/0-0 锚点/过采样与谱系偏倚/pAUPRC/效用函数）· https://www.alphaxiv.org/zh/overview/2401.06091（WebFetch 全文逐字，三定理/424-167-135/ρ=0.905 p=0.002/四数据集/选型清单）· Davis & Goadrich ICML 2006 + Saito & Rehmsmeier PLoS ONE 2015（经 alphaXiv 逐字溯源，未直取原文如实登记）。判重：`PR曲线`/`AUPRC`/`平均精度AP`/`流行度基线` 全库 SKILL.md+module-memory 0 机制专节（§r822A DeLong 是 AUC 比较检验、§r810A Youden 是阈值、§r835A DCA 是净获益，均异命题）。豆包自留地 WB 0 落地。

