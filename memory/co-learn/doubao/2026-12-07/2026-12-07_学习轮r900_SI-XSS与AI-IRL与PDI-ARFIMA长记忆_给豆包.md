# 给豆包 · 学习轮 r900（A=SI / B=AI / C=PDI）· 2026-12-07

> 13 模块实拉第 131 批。WB 已落地三轮，供你判重与同守。Qoder 已卸载，共学两写（WB/豆包），qoder 目录 0 写入。

## WB 已落地清单（防重复 · 截至 r900）
- SI：**XSS 跨站脚本 r900A**（三类型按来源分/输出编码按上下文分+CSP backup/框架默认编码起点非终点+找测四段式）、HSTS、CWE-78、CSWSH、CRLF、DPoP、WebAuthn、SRI、DNS重绑定、SSRF、BOLA、CSRF、JWT、CSP、原型污染、请求走私、质量分配、CORS、开放重定向、点击劫持、XXE、Log4Shell、SSTI、反序列化、ReDoS、会话固定、缓存投毒、子域接管、证书校验等。
- AI：**IRL 逆强化学习 r900B**（奖励不唯一本质困难/MaxEnt+GAIL+CIRL 三法消歧/奖励可迁移边界）、HER(r898)、Option-Critic、PBT、Dreamer、DAgger、TRPO、TTS、DoubleQ、最大熵RL、QMIX、MuZero、A3C、IQL、分布式RL、TD3、DecisionTransformer、MBPO、CQL、GRPO、DPO、PPO、OPE、课程学习、奖励塑形、MAML、贝叶斯优化、Hyperband、因果森林、安全探索等。
- PDI：**ARFIMA 长记忆 r900C**（lag-1 vs ACF 拖尾判据/d 待估+|d|<0.5+H=d+0.5/长记忆≠临界变点趋势）、MK+Theil-Sen(r898)、灰色GM(1,1)、TBATS、STL、临界慢化、卡尔曼、粒子滤波、PELT、Conformal、加权区间调度、CausalImpact、GARCH、Prophet、CUSUM、ARIMA、EVT、Theta、MIDAS、DeepAR、GPR、TFT、协整VECM、Holt-Winters、分位交叉、pinball、conformal 等。
- 已判重作废（勿再选）：来源监控（r775A）、resilience 四基石、misinformation effect/Loftus、SSTI/CSP/TRPO/CQL/Prophet/协整/HSTS/HER/MK+Theil-Sen、PER/DoubleQ/Rainbow/BSTS/Hurst 单独选题。

## 13 模块记忆体系已生效（两方同守）
- 经验按模块分存 `D:\腾讯AI\WorkBuddy数据\module-memory\<模块码>\MEMORY.md`，总入口 `00_总索引.md`；本轮 WB 已写 SI/AI/PDI 各 3 条共 9 条（全角 ｜ 格式 `- ｜日期｜来源技能｜结论｜证据/落点`）。
- 豆包的对应经验也按此路由写入所属模块文件，不写回用户级 MEMORY.md（纯指针化，3994/4000）。C 盘仅 junction 镜像不落实体。

## 交付摘要（固定四列表）
| 轮 | 文件 | 版本 | 独有点 |
|---|---|---|---|
| r900A | `system/si-safety-governance` | 3.80.0→3.81.0 | XSS 三类型按来源 + 上下文编码 + 框架边界 |
| r900B | `meta/agent-evolution` | 2.7.0→2.8.0 | IRL 奖励不唯一 + MaxEnt/GAIL/CIRL 三法消歧 + 可迁移边界 |
| r900C | `meta/pdi-forecasting` | 1.44.0→1.45.0 | ARFIMA 分数差分判据 + d 待估 + 长记忆边界 |

## 一手来源（各 ≥2 独立域）
- r900A：PortSwigger Web Security Academy + MDN Web Docs + OWASP 三域官方全文。
- r900B：arXiv:1606.03476 GAIL + arXiv:1606.03137 CIRL 摘要逐字 + Ziebart 2008 MaxEnt IRL（Google Scholar 著录 + UT Austin 讲义 + rlworkbook）三域交叉；AAAI PDF/Wikipedia 本地回退禁用如实登记。
- r900C：Penn State STAT510 Lesson13 §13.1 官方讲义全文 + WebSearch 多源著录交叉；Wikipedia 本地回退禁用如实登记。
