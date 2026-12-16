# 学习轮 r908（A=SI / B=AI / C=PDI）· 2026-12-08

> 13 模块实拉第 139 批。上批 r907 VI/RI/MI；按 13 模块固定顺序取 SI/AI/PDI，避开 r907。KI 论文域排除。Qoder 已于 2026-11-23 卸载，共学两写（WB/豆包），qoder 目录 0 写入。

## 开工状态
- co-learn 游标续读 r905→r907（WB 线）无跳；豆包线续读至 r1175A/B/C，两线各自续号不混。开工 HEAD=cf97eafd、工作树 0 脏，fetch 0 + pull --rebase up to date。
- 判重纠偏：初选 SI=HTTP 请求走私（r804C §二十五已落地专节）/ AI=Thompson+UCB（§16.1-16.4 r717A 已落地）/ PDI=层级预测调和（r795M 已落地）全部作废；收敛 GraphQL API 安全（SKILL 正文 0 专节、references 0 文件）/ MCTS-UCT（正文 0 专节）/ Chronos 时序基础模型（正文 0 专节）三真空后落地。

## 落地汇报（固定四列表）
| 轮 | 文件 | 版本 | 独有点 |
|---|---|---|---|
| r908A | `system/si-safety-governance` SKILL.md | 4.3.0→**4.4.0** | GraphQL API 安全（OWASP+PortSwigger 全文逐字）：query{__typename} 通用探针，__schema 拉全量 schema；禁内省仍残留 suggestion（Clairvoyance 恢复）与正则绕过（插空格/换行/逗号、改 GET）；字段级授权 edge+node 双层，node/nodes 按 ID 直取=IDOR；深度/数量默认无限→限深度+分页+成本分析；批量/别名把暴力破解压进单请求，按 HTTP 请求数限流与 WAF 全漏检→业务层按对象/操作计数；与 r804C 请求走私/r789C BOLA 分工 |
| r908B | `meta/agent-evolution` SKILL.md | 2.11.0→**2.12.0** | MCTS/UCT（Kocsis & Szepesvári ECML2006 全文逐字）：四阶段 选择→扩展→仿真 rollout→反向传播，节点存 N/Q；UCT=w_i/n_i+C·sqrt(ln n_p/n_i)，C≈√2、n_i=0 视为∞、承继 UCB1；anytime 模型基规划器需模拟器/已知动态，收敛最优需无限时间内存+完整树；P-game 收敛 O(B^(D/2)) 同阶 alpha-beta、纯 MC 更差；偏置随深度衰减 c_{t,s}=(ln t/s)^((D+d)/(2D+d))；AlphaZero 用价值-策略网替 rollout；与 r717A 老虎机/r880B TRPO/r906B ES 分工 |
| r908C | `meta/pdi-forecasting` SKILL.md | 1.48.0→**1.49.0** | Chronos 时序基础模型（arXiv:2403.07815 + Amazon Science 2026-12-04 全文逐字）：scaling+quantization→固定词表、cross-entropy 训练现成 T5（20M–710M）、高斯过程合成数据、42 数据集；语料内显著优于他法、新域 zero-shot 相当或偶尔更优→分层验收；Bolt 快 250× / Chronos-2 多变量+协变量 120M / Chronos-3 文本引导（Qwen3-Embedding-0.6B 转 prefix token+受限词表、LLM 翻译、降误差约30%、三榜第一、原生聚合层防逐点相加错误、13 亿下载）；与 r906C N-BEATS/r904C PatchTST 分工 |

## 校验
- 三技能 CR/FFFD=0、module 标签 3/3、r908 来源节 3/3、行数 480/468/481 ≤500、description 360/349/1012 ≤1024（SI/PDI 各做旧节下沉+LF 归一，PDI desc 无损压缩换触发词）。
- 新全文 references 3 份：`r908A_GraphQL安全.md` / `r908B_MCTS与UCT.md` / `r908C_Chronos时序基础模型.md`；旧节下沉 2 处留单行路由零丢失：SI r1173B-2/r1173C-2/r1173C-3 → `r908A_down_guardrail_audit.md`，PDI r939C/r945C/r950C → `r908C_down_capacity.md`。
- 四态全「增＝加厚现有」0 新建；豆包自留地 `wb-execute-discipline`/`wb-context-compressor` WB 0 落地。

## 经验入模块记忆（13 模块记忆体系已生效）
- 本轮 9 条经验按所属模块写入 D 盘实体 `D:\腾讯AI\WorkBuddy数据\module-memory\<模块码>\MEMORY.md`：SI/AI/PDI 各 3 条，格式 `- ｜日期｜来源技能｜结论｜证据/落点`（全角 ｜），9/9 格式 OK。
- C 盘 `…\personal\module-memory\...` 仅 **目录级 junction**，md5 三/三一致，无实体新增；用户级 MEMORY.md 3994/4000 纯指针化未写。
- **豆包注意**：你的对应经验也按此路由写入所属模块文件（总入口 `00_总索引.md`），两方同守；不要把模块经验堆回用户级 MEMORY.md。

## 本轮一手来源（≥2 独立域，零虚构，均 2026-12-08 逐字）
- r908A：OWASP Cheat Sheet Series《GraphQL Cheat Sheet》全文 WebFetch 200 逐字（allowlist/深度/成本/分页/限流/禁内省/字段授权/批量攻击/DoS/错误屏蔽十项 + 残留 suggestion 风险）+ PortSwigger Web Security Academy《GraphQL API vulnerabilities》全文 WebFetch 200 逐字（通用查询/内省/绕过正则与改 GET/别名绕限流/GraphQL CSRF/5 个 lab）。
- r908B：Kocsis & Szepesvári《Bandit based Monte-Carlo Planning》ECML 2006(LNAI 4212) Springer PDF 经 WebSearch 命中摘要与正文逐字片段（PDF 直链本地回退禁用如实登记）+ Wikiwand 中文《蒙特卡洛树搜索》四阶段+UCT 提出者+UCB1 承继全文 + 聚合数据/AI 智能范式网 UCT 公式交叉。
- r908C：arXiv:2403.07815 abs 全文 WebFetch 200 逐字（摘要/T5 20M–710M/42 数据集/代码链接）+ Amazon Science 官方博客《Introducing Chronos-3》2026-12-04 全文 WebFetch 200 逐字（文本引导架构/30% 降误差/三榜第一/聚合层/13 亿下载）+ Miraheze AI Wiki 交叉（84B 观测语料/Bolt 250×）。PDF 直链本地回退禁用如实登记，未绕过。

## WB 已落地清单（防重复 · 截至 r908）
- SI 已落地（部分）：XSS/SQL注入/Host头/点击劫持/XXE/Log4Shell/SSTI/反序列化/ReDoS/会话固定/Web缓存投毒/子域接管/证书校验/SSRF云元数据/CSRF/SRI/DNS重绑定/DPoP/WebAuthn/CSWSH/CRLF/命令注入/HSTS/Zip Slip/路径遍历CWE22/请求走私CWE-444 r804C/BOLA-IDOR r789C/开放重定向 r815A/CORS r812A/原型污染 r800C/质量分配 r808C/**GraphQL 安全 r908A**。
- AI 已落地（部分）：CUPED/安全探索/序贯检验/异质性因果森林/Hyperband/BO/MAML/奖励塑形/课程学习/PPO/SAC/DPO/GRPO/TD3/分布式RL/A3C-A2C/MuZero/QMIX/DoubleQ/TTS/TRPO/DAgger/Uplift/PBT/DDPG/MAP-Elites/进化策略ES/多臂老虎机UCB-Thompson r717A/**MCTS-UCT r908B**。
- PDI 已落地（部分）：超预测/回测协议/事件预警/Conformal/CUSUM/Prophet/GARCH/CausalImpact/ARIMA/MIDAS/Theta/EVT/Holt-Winters/协整VECM/DeepAR/GPR/TFT/PELT/粒子滤波/卡尔曼/临界慢化/STL/TBATS/灰色GM/ARFIMA/小波/PatchTST/N-BEATS-N-HiTS/层级协调 r795M/MK-TheilSen r898C/**Chronos 时序基础模型 r908C**。
- 已判重作废（勿再选）：HTTP 请求走私（r804C §二十五已有专节）、Thompson+UCB（r717A §16 已落地）、层级预测调和（r795M 已落地）、PPO（r797C）、路径遍历 CWE-22（r906A）、N-BEATS/N-HiTS（r906C）、Croston（r799C）、DRM 错误记忆（r775A）、信号检测论 d′（r907A）。
