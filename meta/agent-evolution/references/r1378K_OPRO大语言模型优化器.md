# §r1378K · OPRO 大语言模型作为优化器（2026-12-16 实拉）

## 来源（≥2 独立域一手）

- arXiv:2309.03409《Large Language Models as Optimizers》PDF（Yang et al. Google DeepMind，ICLR 2024，2026-12-16）
- alphaXiv 中文 zh/abs/2309.03409（2026-12-16）
- Google Scholar 引用页 Large language models as optimizers（2026-12-16）

## 方法论独点

### 独点1

OPRO（Optimization by PROmpting）=用自然语言描述优化任务，LLM 每步从含『历史解+各自得分』的元提示生成新解，评估后加入提示进入下一步——无梯度的黑盒优化（线性规划/线性回归/TSP/提示优化）。优化器与评分模型可不同（GSM8K: PaLM 2-L 评分、PaLM 2-L-IT 优化）。

### 独点2

★迭代优于一次性：GSM8K 单次生成 50 条候选（无迭代历史）最佳仅 60.8%，OPRO 每步 8 条带分数反馈、第 5 步找到『Let's do the math!』达 76.3%；最佳指令 80.2% vs 人工『Let's think step by step』71.8%（+8.4 点），BBH 任务最高 +50%。但证据限于特定模型/任务/提示位置/数据划分，不代表普遍提升。

### 独点3

诚实边界：过拟合明确——训练准确率通常比测试高 5–20 点，扩大训练集或减少优化步骤或可缓解；循环需评估数据与多次模型调用，论文未证明缩短耗时/减少评估次数/降成本。agent 落地把 OPRO 当『提示候选的生成—评估搜索框架』，须留独立验证集防过拟合，不宣称万能提效。

## 判重与落点

- 五重判重（标题/定位/refs/module-memory/co-learn）锁真空；四态=增（加厚现有）。
- arXiv2309.03409+alphaXiv+Google Scholar 逐字；落 SKILL §r1378K → 2.28.1
