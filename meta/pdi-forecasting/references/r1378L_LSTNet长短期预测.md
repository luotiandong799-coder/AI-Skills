# §r1378L · LSTNet 长短期时序预测（2026-12-16 实拉）

## 来源（≥2 独立域一手）

- arXiv:1703.07015v3《Modeling Long- and Short-Term Temporal Patterns with Deep Neural Networks》（Lai et al.，2018，2026-12-16）
- 《科学技术与工程》VMDLSTNet 水质预测模型（stae.com.cn/jsygc，2026-12-16）
- 《双向数据扩充和 LSTNet 的户用光伏发电预测》castjournals.cast.org.cn（2026-12-16）

## 方法论独点

### 独点1

LSTNet=CNN（无池化，抓短期局部依赖与变量间关系）+RNN（抓长期趋势）+Skip-RNN（按周期 p 跳步抓更长周期依赖，p=24 用于小时级电力/交通，非季节需调）+Temporal Attention（周期动态时替代固定 p，对输入窗口隐态学加权组合）。

### 独点2

★AR 线性分量解决尺度不敏感：CNN/RNN 非线性使输出尺度不随输入尺度变，而真实序列尺度常非周期变化致精度下降；仿 highway 把最终预测拆『线性 AR 部分 h_t,i^L=Σ W_k^ar y_{t−k,i}+b（所有维共享参数）』+『非线性循环部分』相加，让输出响应输入尺度变化。

### 独点3

应用验证：与 VMD 分解组合（VMD-LSTNet）处理长期短期混合信息，水质溶解氧 MAE 0.0931/准确率 95%、户用光伏预测，均优于 BPNN/SVR/TCN/GRU/LSTM-AT；局限=p 需预设或调、非季节序列 Skip-RNN 不利由 attention 缓解。与 §r1351C TCN/§r1355C DCRNN 分工——那些是纯卷积/图卷积，本条是卷积+循环+AR 混合加周期跳。

## 判重与落点

- 五重判重（标题/定位/refs/module-memory/co-learn）锁真空；四态=增（加厚现有）。
- arXiv1703.07015+VMDLSTNet水质+光伏预测 逐字；落 SKILL §r1378L → 1.63.1
