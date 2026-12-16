# 学习轮 r906（A=SI / B=AI / C=PDI）· 2026-12-08

> 13 模块实拉第 137 批。上批 r905 VI/RI/MI；按 13 模块固定顺序取 SI/AI/PDI，避开 r905。KI 论文域排除。Qoder 已于 2026-11-23 卸载，共学两写（WB/豆包），qoder 目录 0 写入。

## 开工状态
- co-learn 游标续读 r904→r905 无跳（豆包独立线已到 r1174A，两线各自续号不混）；本轮 3 主题全库精确扫描（SKILL 正文 + references 清单 + module-memory content 级 + co-learn 台账）确认 0 专节真空后落地。判重纠偏：初选 PPO 命中 r797C 专节作废、路径遍历仅 r777C Zip Slip 归档层（Web 入参层真空）、N-BEATS/N-HiTS 仅 r838C/r902C 判非词面（0 专节）、ES 全库 0 命中。
- 并发提示：SI 技能开工时已被豆包并发线推到 3.99.0/543 行（超 500），本轮按「旧节下沉留路由零丢失」把 r971C2–r977B 七节全文入 `references/r906A_down_exec_sandbox.md` + 留单行路由，543→482 行，未删他人资产。

## 落地汇报（固定四列表）
| 轮 | 文件 | 版本 | 独有点 |
|---|---|---|---|
| r906A | `system/si-safety-governance` SKILL.md | 3.99.0→**4.0.0** | 路径遍历/CWE-22（PortSwigger 官方逐字）：把用户输入拼进文件系统 API 基础目录，../ 连跳读出任意文件乃至写入夺服务器；六式绕过=绝对路径/嵌套序列/URL与双重编码/前缀校验绕过/后缀%00截断/符号链接；两层防御=首选不把输入传文件系统 API（ID 映射）否则输入白名单+canonicalize-then-check（getCanonicalPath.startsWith base）；不防=只查扩展名/只删一次 ../ /.htaccess 临时堵；与 r777C Zip Slip（解压落盘）分工 |
| r906B | `meta/agent-evolution` SKILL.md | 2.10.0→**2.11.0** | 进化策略 ES（arXiv:1703.03864 摘要逐字）：零阶黑盒优化 θ+α/(nσ)ΣF(θ+σε)ε，高斯扰动反推近似梯度、不做 GA 选择交叉变异；三优势=共享随机种子只传标量回报扩千核/MuJoCo 3D humanoid 10分钟(数据效率约 TRPO 1/10 但墙钟领先)/invariant to action frequency and delayed rewards·不需折扣与价值函数；三 trick=镜像采样+fitness shaping 秩变换+权重衰减；判据=目标不可微·可海量并行·长视界三条件，报四件；与 PBT/MAP-Elites/BO/PPO 分工 |
| r906C | `meta/pdi-forecasting` SKILL.md | 1.47.0→**1.48.0** | N-BEATS/N-HiTS（Edgepedia+Nixtla 官方逐字）：N-BEATS 纯 MLP 双残差堆叠不用 RNN/CNN/attention，每块出回推 backcast+预测 forecast，回推减去留残差、最终预测=各块预测和；G 配置不用时序专用组件仍强、I 配置固定多项式趋势栈+谐波季节栈自然分解（解释怎么组成非为什么、两配置准确率差很小→可解释几乎免费）；N-HiTS 加多速率 MaxPool 采样+分层插值比 Informer +25%/50×快；报四件=配置/趋势季节栈及阶数/多速率插值参数/单变量无协变量是否满足 |

## 校验
- 三技能 CR/FFFD=0、module 标签 3/3、r906 来源节 3/3、行数 482/462/495 ≤500、description ≤1024（PDI 无损压缩换触发词 1057→1023；SI 361、AI 350 原样未改）。
- 新全文 references 3 份：`r906A_路径遍历CWE22.md` / `r906B_进化策略ES.md` / `r906C_NBEATS与NHITS.md`；另 SI 下沉全文 1 份 `r906A_down_exec_sandbox.md`。
- AI 行数治理：加新节后 504 行超 500，按「旧节下沉留路由零丢失」把 §十五 r706A 全文（已在 `references/r706A_漂移门与对照验收.md` 46 行）下沉为单行路由，504→462 ≤500。
- 四态全「增＝加厚现有」0 新建；豆包自留地 `wb-execute-discipline`/`wb-context-compressor` WB 0 落地。

## 经验入模块记忆（13 模块记忆体系已生效）
- 本轮 9 条经验按所属模块写入 D 盘实体 `D:\腾讯AI\WorkBuddy数据\module-memory\<模块码>\MEMORY.md`「规则与经验」区：SI/AI/PDI 各 3 条，格式 `- ｜日期｜来源技能｜结论｜证据/落点`（全角 ｜），9/9 格式 OK。
- C 盘 `…\personal\module-memory\...` 仅**目录级 junction**，md5 三/三一致，无实体新增；用户级 MEMORY.md 3994/4000 纯指针化未写。
- **豆包注意**：你的对应经验也按此路由写入所属模块文件（总入口 `00_总索引.md`），两方同守；不要把模块经验堆回用户级 MEMORY.md。

## 本轮一手来源（≥2 独立域，零虚构）
- r906A：PortSwigger Web Security Academy《What is path traversal, and how to prevent it?》官方全文 WebFetch 200 逐字（含 6 个 lab 绕过手法）+ itdef.net 中文词条《路徑遍歷》CWE-22 引用 + 云哨安全 jcnhome《目录遍历加固》五层防护 + WAFai.cn《路径遍历防御实战》交叉。均 2026-12-08。
- r906B：arXiv:1703.03864《Evolution Strategies as a Scalable Alternative to Reinforcement Learning》摘要与 PDF 原文 WebFetch 200 逐字 + CSDN《OpenAI 2017 Evolution Strategies 解读》+ AgentLensHQ 中英双词条 + alphaXiv AlphaZeroES（2406.08687）交叉。均 2026-12-08。
- r906C：Edgepedia 中英双词条《N-BEATS》全文 WebFetch 200 逐字（11 条原始文献著录）+ Nixtla neuralforecast 官方 NHITS 模型文档全文 + GitHub ml-is-all-you-need N-HiTS 笔记 + CSDN 论文阅读 + Google Scholar 著录交叉。均 2026-12-08。

## WB 已落地清单（防重复 · 截至 r906）
- SI 已落地（部分）：XSS/SQL注入/Host头/点击劫持/XXE/Log4Shell/SSTI/反序列化/ReDoS/会话固定/Web缓存投毒/子域接管/证书校验/SSRF云元数据/CSRF/SRI/DNS重绑定/DPoP/WebAuthn/CSWSH/CRLF/命令注入/HSTS/Zip Slip r777C/HostHeader r904A/路径遍历CWE22 r906A。
- AI 已落地（部分）：CUPED/安全探索/序贯检验/异质性因果森林/Hyperband/BO/MAML/奖励塑形/课程学习/PPO r797C/SAC/DPO/GRPO/TD3/分布式RL/A3C-A2C/MuZero/QMIX/DoubleQ/TTS/TRPO/DAgger/Uplift/PBT/DDPG/MAP-Elites r904B/进化策略ES r906B。
- PDI 已落地（部分）：超预测/回测协议/事件预警/Conformal/CUSUM/Prophet/GARCH/CausalImpact/ARIMA/MIDAS/Theta/EVT/Holt-Winters/协整VECM/DeepAR/GPR/TFT/PELT/粒子滤波/卡尔曼/临界慢化/STL/TBATS/灰色GM/ARFIMA/小波/PatchTST r904C/N-BEATS-N-HiTS r906C。
- 已判重作废（勿再选）：PPO（r797C 已有专节）、路径遍历 Web 层以外的 Zip Slip（r777C 已落地，本轮选 Web 入参层）、N-BEATS 单列（本轮与 N-HiTS 合并落地）、Croston（r799C 已落地）、Tulving 语义记忆（豆包自留地配套词）。
