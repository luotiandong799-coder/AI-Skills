## Examples
### Literature Review

Before:

> 国内外学者围绕平台治理开展了大量研究，主要集中在治理主体、治理机制和治理效果三个方面，取得了丰富成果，但仍存在不足。

After:

> 平台治理研究已经积累了不少成果，但争议并不在于是否需要治理，而在于治理责任如何分配。现有文献一部分强调政府监管，另一部分更关注平台自我约束；两类讨论之间仍有一个空白：当平台规则与公共利益发生冲突时，责任边界究竟如何划定。

### Empirical Result

Before:

> 回归结果充分证明，数字金融显著促进了企业创新，具有重要现实意义。

After:

> 回归结果显示，数字金融变量与企业创新投入之间呈正相关，并在当前模型设定下通过显著性检验。这个结果支持了数字金融可能缓解融资约束的解释，但是否能够推出稳定的因果关系，还取决于内生性处理和样本稳健性检验。

### Conclusion Without Grand Claim

Before:

> 综上所述，本文研究具有重要理论意义和实践价值，为相关领域提供了新思路。

After:

> 本文的主要工作，是把此前分散讨论的三个因素放入同一分析框架中，说明它们如何共同影响样本中的结果差异。这个解释仍受样本范围限制，但为后续比较不同地区或不同群体提供了一个较清晰的切入点。

### No Unmeasured Data

Before:

> 经过 5 次实验，系统平均准确率达到 92.3%，响应时间低于 200 ms，验证了方法的有效性。

After:

> 当前实验材料主要能说明系统流程已经跑通，模型能够完成基本识别和响应。准确率、响应时间等指标若要作为结论，需要统一测试集、重复次数和统计方法；在这些记录不足时，不宜保留具体数值。

## Final Self-Check
Before returning revised text, check:

- Did the rewrite preserve the original argument?
- Did any claim become stronger?
- Were data, citations, samples, or methods invented?
- Did the text avoid both AI templates and repetitive anti-AI disclaimers?
- Does the style match the discipline?
- Is the paragraph still academic, not casual chat?
- Did the re-scored AI率 actually drop — **and is the drop from real structural/reasoning changes, not just deleted trigger words**?
- After rewriting, re-run `score.py`; if a paragraph is still 中高/高, revise it again rather than reporting it as done.
- **被改写的段落分数必须真的下降，且没有任何一段比改前更高**：若某段改了却分数不变甚至升高，多半是把一个触发词换成了另一个同类触发词（如「第一/第二/第三」换成「一是/二是」都算 S2 排比），或顺手写进「已有研究」「研究表明」「不是…而是…」等被规则盯上的词。回改那一段，别交付"白改"或"越降越高"的结果。

## 与库内同族的分工（2026-12-18 本地入库登记）
- **本技能**＝双轨评分（表层 S1–S9 脚本分 + 语义 C1–C3 带证据）+ 前后对比报告；分数是「可解释的 AI 痕迹风险率」，**不等于**知网/维普读数（原文已声明）。
- 维普/知网/万方标红抢救与 `--diff-check` 保真验收走 `writing/academic-deai-polish`；知网红段快速改走 `writing/academic-deai-polish`；生成阶段防线走 `writing/academic-deai-polish`；通用中文去 AI 味走 `writing/humanizer-zh`。
