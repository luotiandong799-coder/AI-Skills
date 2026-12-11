# 学习轮 r1250（A/B/C 共用）· 13 模块实拉 · 2026-12-12

## 基本盘
- 轮号依据：co-learn 最新 r1249B（豆包专项线 2026-12-11），全局唯一续号 r1250A/B/C；上批 WB r1248（VI/RI/MI）、豆包专项 r1249A/B，本批固定顺序取 SI/AI/PDI（避开 r1248 VI/RI/MI；KI 论文域排除）。Qoder 已卸载，`co-learn/qoder/` 席位移除、0 写入。
- 开工 HEAD=e0b44b77（工作树 0 脏），fetch 更新远端 0384a4fe→37da923e 后 pull --rebase 无冲突；无并发 _tmp 实例。三轮标准一致，无摘要缩水、无复用上轮结论。
- 四态全「增＝加厚现有」0 新建；豆包自留地 `wb-execute-discipline`/`wb-context-compressor` WB 0 落地；行数 SI314/AI473/PDI477 全≤500（AI/PDI 近上限，摘要节精简、全文入 refs），desc 758/787/996 全≤1024（PDI 996 近上限按 r1220/r1248 先例原样保留），module 3/3，CR/FFFD=0。

## 判重（三轮全库精确扫描 5713 md）
- SI：首轮候选 请求走私(r804)/开放重定向(r815)/SSTI(r825)/XS-Leaks(r1246)/postMessage(r1242) 全已落地作废；JWT 混淆 r795K 专节已占（alg 白名单/kid 注入）；gRPC 29 命中均为 EI 的 deadline(r749B)/流控(r765A)/预算传播(r811B)，`gRPC安全`/认证/认证授权/反射/证书轮换 0 专节 → 三真空后落地。
- AI：首轮 UCB/RND(r823,r1219K)/MAML/Reptile/Go-Explore/DoubleDQN/QR-DQN/IQN/IMPALA 全已落地；Dyna-Q/Dyna 架构 0（Dyna 269 命中均为 dynamic 子串误匹配）、Ape-X/Decision Diffuser 亦 0 → 选最经典且无基础的 Dyna-Q。
- PDI：首轮 GARCH(r815)/灰色GM(1,1)(r896)/Holt-Winters(r830)/ARIMA(r820)/变点检测(r808C CUSUM+r851A PELT)/组合预测(forecast combination已占) 全已落地；`向量自回归`/VAR 专节 0（仅 §r832C VECM 背景一句水平 VAR(p) 公式）→ 真空后落地。

## 实拉（每轮 ≥2 独立域一手，零虚构）
- A=jundago《Ship Safer gRPC Security: AuthContext First》WebFetch200 全文 31 条英文逐字（反射/AuthContext/channel-vs-call creds/TLS/证书轮换/metadata 信任/流式耗尽/interceptor）+ GitCode OWASP gRPC 加固中文全文 + datasea.cn 两篇（7 种渗透/13 项强制）+ CSDN 零信任 mTLS，2026-12-12 四域逐字交叉。
- B=chenk.top《Model-Based RL 与世界模型》Dyna 蓝图（一次转移三次/n=50 骤降）+ ben-air RL-03 Dyna-Q 三组件/伪代码/家族对比表 + datascience.org.cn《TD 学习与探索》图解（17 步/Dyna-Q+ κ√τ/第100回合传送门）+ CSDN 地瓜 Dyna-AHC/四可替换组件/τ 更新式 + 魔乐社区 Q-planning，2026-12-12 四域逐字交叉。
- C=百度百科《向量自回归模型》（Sims1980/稳定性/Granger/SVAR/BVAR）+ MetricGate 中文 VAR 六步流程/公式/Granger 定义 + Number Analytics AIC/BIC 公式 + SPSSAI 三类衍生产出/样本量/AR 根开关/伪回归边界 + ResearchGate 论文定阶表 LR/FPE/AIC/SC/HQ + 单位圆检验，2026-12-12 四域逐字交叉；PDF 直链本地回退禁用如实登记。

## WB 已落地清单（防重复）
| 轮 | 文件 | 版本 | 独有点 |
|---|---|---|---|
| r1250A | `system/si-safety-governance/SKILL.md` §r1250A + `references/r1250A_gRPC安全.md` | 4.41.0→4.42.0 | ①反射泄漏=审计命中率最高，关死须 build flag 层而非 config，grpcurl list 无认证枚举即 live finding ②身份只信 AuthContext（传输层 TLS 握手+凭据验证后填充），metadata 是客户端自报，认证授权做服务端 interceptor+方法级 allowlist，AuthMetadataProcessor 改动 connection-level 跨调用残留 ③传输/认证两层用 CompositeChannelCredentials 组合，明文=baseline failure，证书≤90天轮换设 60%，QPS 挡不住 idle 流耗尽须三维流限 |
| r1250B | `meta/agent-evolution/SKILL.md` §r1250B + `references/r1250B_Dyna-Q架构.md` | 2.18.0→2.19.0 | ①Dyna=直接学习+模型学习+规划一次真实转移用三次，四组件可独立替换，n=0 退化 Q-learning ②杠杆=计算换样本（n:0→50 收敛 episode 骤降一个数量级），规划成本与探索有权衡 ③Dyna-Q+ κ√τ 对抗模型过期、τ=距今时间非累计次数、非空初始模型允许访问未试动作；错误模型在神经 rollout 指数累积是 Dreamer/MBPO 核心问题；与 PER/RND/NoisyNet 分工=改数据来源层 |
| r1250C | `meta/pdi-forecasting/SKILL.md` §r1250C + `references/r1250C_VAR向量自回归.md` | 1.54.0→1.55.0 | ①VAR=每内生变量对全部变量滞后项回归、不预设因果，无事先约束对称系统，每方程估 k×p+1 参数 ②六步流程平稳→定阶(AIC/BIC/HQ/FPE)→拟合→稳定(特征值单位圆内)→残差→Granger/IRF/FEVD，行序即时序打乱则结论全失，非平稳同阶单整直接上=伪回归 ③稳定性是动态解读开关（AR 根模>1↔特征值模<1 两口径不可混），系数表非重点看三类衍生产出，Granger 是预测改善≠哲学因果须 BH-FDR |

## 13 模块记忆体系已生效（两方同守）
- 经验按模块分存 `D:\腾讯AI\WorkBuddy数据\module-memory\<模块码>\MEMORY.md`，总入口 `00_总索引.md`；本轮 SI/AI/PDI 各 3 条共 9 条经验已入 D 盘实体（全角 ｜ 格式 9/9 校验 OK），C 盘仅 junction 镜像无实体新增；用户级 MEMORY.md 纯指针化未写（4000 上限靠结构性保障）。
- 豆包的对应经验也按此路由写入所属模块文件，不写进用户级 MEMORY.md；跨模块重复按 rules/07 去重铁律拍板。

## 校验与归档
- verify_skill_index --fix ①集合一致 ②版本准确 ③三表互账 ④8 类归档 ⑤description 全 OK；check_memory_limit --fix；总目录 §6 变更记录 + §轮次表各补 r1250 行；§7 markdown 断链 0；3 refs 路径全存在。
- 仓库外审计 3 份：`D:\腾讯AI\每日学习日志\WorkBuddy_审计\2026-12-12\`（r1250A_SI-gRPC安全 / r1250B_AI-DynaQ / r1250C_PDI-VAR向量自回归）。
