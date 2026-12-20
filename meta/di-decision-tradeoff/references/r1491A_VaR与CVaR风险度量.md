# r1491A · VaR / CVaR / ES：风险度量与尾部严重度（DI · 2026-12-21）

> 六独立域一手逐字检索（2026-12-21）：长桥 Longbridge、GaiaEx（简/繁）、Trading Metrics Documentation（引 Hull《Risk Management and Financial Institutions》5th ed. 2017 Wiley）、Quant Decoded、InsiderFinance CFA Glossary。全库 SKILL 正文/refs/module-memory 0 独立专节（agent-evolution refs 仅"risk-sensitive CVaR 目标函数异命题留给后续"词面），四态=增。

## 独点1 · 定义与三要素：VaR 定位阈值，ES/CVaR 量尾部深度

- **VaR（Value at Risk）**：给定置信水平 α 与持有期，损失分布的分位点——"在 α 置信下仅 (1−α) 概率被超过的亏损"。每个 VaR 陈述必带三件：**持有期 + 置信水平 + 损失额**（InsiderFinance/CFA 定义）。例：50 万美元账面、日波动 1.5%，1 日 95% VaR = 1.6449×1.5%×500000 ≈ $12,337.50，即约每 20 个交易日有一天损失超过该值。
- **CVaR / ES（Conditional VaR = Expected Shortfall = expected tail loss）**：损失已突破 VaR 之后的**条件平均损失**，连续分布下 `ES_α = E[X | X ≥ VaR_α]`（Trading Metrics 引 Hull；长桥同式）。95% 置信即最差 5% 交易日的平均亏损。
- **关系**：同一置信水平下 ES 恒 ≥ VaR（VaR 是尾部起点，ES 是尾部平均深度）。95% 单日 VaR=100 万、CVaR=180 万，意味最差 5% 日平均亏 180 万（GaiaEx）。**CVaR/VaR 比值揭示尾部严重度**：≈1.28 正态、1.5–2.0 Student-t(5–10df)、>2.0 极值/经验厚尾（Quant Decoded）。

## 独点2 · 三估算方法

| 方法 | 做法 | 优势 | 边界 |
|---|---|---|---|
| 历史模拟 | 排序历史收益，取分位(VaR)或尾部均值(ES)，无需分布假设 | 直观、自然反映偏度厚尾 | 样本窗口若不含尾部事件则低估；窗口过平稳低估 |
| 参数法 | 假设正态/Student-t，解析算尾部期望；正态 `ES_α=σ·φ(z_α)/(1−α)−μ` | 大组合计算效率高 | 高度依赖分布假设；真实尾部多比正态厚→低估极端损失 |
| 蒙特卡洛 | 拟合风险因子模型生成大量情景，逐情景重估组合 | 适用期权/结构性产品等非线性组合 | 计算贵；相关性/波动率/跳跃设定不当带来模型风险 |

- 正态下倍数表（Trading Metrics）：95% VaR 1.645σ / ES 2.063σ；97.5% 1.960σ / 2.338σ；99% 2.326σ / 2.665σ。历史法例：100 个日收益最差 5 天 −6.1/−4.8/−4.2/−3.9/−3.5%，VaR≈3.5%（$3,500），ES=均值 4.5%（$4,500）。
- 实务：多数风控系统一次运行同时产 VaR 与 ES；VaR 读分位、ES 对分位之外求平均（InsiderFinance）。

## 独点3 · 一致性、监管转向与决策判据

- **次可加性（coherence）**：ES 满足单调性、正齐次、平移不变、**次可加**——合并组合 ES ≤ 各部分 ES 之和，正确反映分散化收益；VaR 一般不满足次可加，会惩罚分散化（GaiaEx/InsiderFinance/Quant Decoded）。
- **VaR 套利（VaR arbitrage）**：旧框架（Basel II/II.5）用 99% VaR，交易员卖深度虚值期权收小额稳定权利金（VaR 看不见）却背灾难尾部；Basel III FRTB 改用 **97.5% ES**，尾部平均损失把套利空间消掉（Quant Decoded）。
- **VaR 四大缺陷**（GaiaEx）：非可加性、模型风险（回看期/分布/相关性稍变数值剧变）、顺周期性（平静期 VaR 缩小鼓励加仓、波动飙升时被迫最差时点去杠杆）、对流动性视而不见（2020-03 COVID 连美国国债都价格脱节）。
- **可回测性反差**（InsiderFinance）：VaR 易回测（每期是否突破=二元计数，Fed 对 2020-03 银行例外数即如此跟踪）；ES 难验证——99% 置信下一年日样本只 handful 尾部观测，单个新极端即可显著移动估计。
- **决策框架**（Quant Decoded / InsiderFinance）：日常限额监控用 VaR（ES 补充）；组合优化/监管资本/压力测试用 ES（凸优化、一致、捕尾部）；期权等非线性敞口用 ES（VaR 漏掉 payoff 尾部）；多头线性股票组合 VaR 常够用。**报风险必须同时给 VaR 与 ES + 同一持有期/置信/损失情景 +  payoff 形状**；单报 VaR 在肥尾（商品/新兴市场/加密）会危险误导。

## 与其他条目分工

- 本条管**风险度量指标**（阈值 vs 尾部严重度，怎么算/怎么报）；§r1459B Ellsberg 管**概率表征是否可信**（风险已知 vs 模糊未知）；§r1378B 贝叶斯决策管**给定表征下选动作**；§r1398C Kelly 管**按 edge/赔率定投入比例**；§r1412A D-S 管**多源证据合成**。均异命题。

## 来源

- https://longbridge.com/zh-CN/learn/conditional-value-at-risk--102128 （长桥：CVaR 定义/三估算法/四应用/保险 TVaR）
- https://www.gaiaex.com/zh_CN/academy/value-at-risk （GaiaEx：VaR 四缺陷/CVaR 一致性/Basel III/加密肥尾峰度 15–30）
- https://docs.tradingmetrics.com/en/technical-analysis/trading-metrics/risk-metrics/expected-shortfall （Trading Metrics：ES 公式/正态闭式/倍数表/历史法逐字，引 Hull 2017 Wiley）
- https://quantdecoded.com/en/var-vs-cvar-choosing-the-right-risk-measure （Quant Decoded：VaR 套利/FRTB 97.5% ES/决策框架/CVaR-VaR 比值分档）
- https://www.insiderfinance.io/finance-glossary/compare/value-at-risk-var-vs-conditional-value-at-risk-cvar （InsiderFinance：CFA 三要素/ES 四公理/可回测性反差/用法对照）
- https://www.gaiaex.com/zh_TC/academy/value-at-risk （GaiaEx 繁体：25-sigma 事件/非可加性/流动性脱节，与简体同源交叉）
