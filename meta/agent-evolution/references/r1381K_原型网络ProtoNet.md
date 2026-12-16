# r1381K · 原型网络 Prototypical Networks（AI 模块 · 2026-12-16）

## §r1381K · 原型网络 Prototypical Networks（AI · 2026-12-16 实拉，≥2 独立域一手，3 独点；全文见 `references/r1381K_原型网络ProtoNet.md`）

- **独点1 · ** ★小样本分类=学一个度量空间：神经网络 f_φ 把输入映射到嵌入空间，每类原型 = 支持集嵌入的均值 c_k=1/|S_k|Σf_φ(x_i)；查询点按到各原型的欧氏距离取最近类，softmax over -d 得概率，最小化负对数损失。
- **独点2 · ** ★简单归纳偏置反而是优势：在数据极少时，比复杂架构/元学习（Matching Networks 注意力加权近邻、LSTM meta-learner）更稳； episodic 训练（每 episode 模拟小样本任务）提升泛化；可扩展到零样本（原型从类别元数据向量导出）在 CU-Birds 达 SOTA。
- **独点3 · ** 与 OPRO（§r1381 前 §r1378K）分工——那条管自然语言提示搜索优化，本条管少样本度量学习；对 agent 的启示=新类适配无需重训，用少量样例的均值原型即可分类（非参数、天然适配新数据）。

> 来源：NeurIPS 2017 论文 PDF papers.neurips.cc（Snell/Swersky/Zemel） · arXiv:1703.05175v1 全文 · 腾讯云开发者社区 ProtoNet 中文精读（公式）。判重：全库 0 命中，四态=增。
