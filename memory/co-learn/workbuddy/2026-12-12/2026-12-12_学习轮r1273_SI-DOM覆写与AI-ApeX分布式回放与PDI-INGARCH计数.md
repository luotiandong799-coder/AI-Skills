# 学习轮 r1273（A/B/C 共用）· 13 模块实拉 · 2026-12-12

## 基本盘
- 轮号依据：co-learn 最新 r1272C（豆包专项线 2026-12-12，独立落地 harness/harness-audit 等通用技能）续全局 r1273A/B/C；上批 WB r1271（VI/RI/MI），本批固定顺序取 SI/AI/PDI（避开 r1271；KI 论文域排除）。Qoder 已卸载，`co-learn/qoder/` 席位已移除、0 写入。
- 开工 HEAD=f1483a6f（工作树 0 脏）；fetch 更新远端 5e365d23→0471da27，随即发现并发实例已推进 r1272 至 HEAD=e457cb65（工作树 0 脏、无 index.lock/_tmp 残留）——r1272 系豆包独立专项线已收尾（只写 co-learn/doubao + 通用技能，未写 WB 共学/未归档审计/未入模块记忆），本触发不复用其结论、不重复落地，按唯一写者铁律核查零冲突后续跑 r1273。
- 三轮标准一致，无摘要缩水、无复用上轮结论。四态全「增＝加厚现有」0 新建；豆包自留地 `wb-execute-discipline`/`wb-context-compressor` WB 0 落地。

## 判重（三轮全库精确扫描：SKILL 正文 + references + module-memory content + co-learn 台账）
- SI：候选 Host Header(r904A)/会话固定(r832A)/CORS(r812A)/点击劫持(r817A)/Zip Slip(r777C)/HSTS(r898A)/证书校验(r838A)/XXE(r820A)/SSTI(r825A)/反序列化(r827A)/ReDoS(r830A)/子域接管(r836A)/DNS重绑定(r880A)/CSWSH(r892A) 全已落地作废；`DOM Clobbering` 全库仅 2 处子串提及（r815A 一句 + co-learn 一句）、0 机制专节 → 真空后落地。
- AI：候选 PER(r796L/r1244B1)/Dyna-Q(r1250B)/NoisyNet(r1242B)/AWAC(r1223B)/DiffusionPolicy(r1221B)/TD3(r825B)/PPO(r797C)/SAC(r801C)/CQL(r815B)/IQL(r832B)/DDPG(r902B) 全已落地；`Ape-X`/`Decision Diffuser` 0 专节（r1250 已登记为豆包候选）→ 选论文号确证的 Ape-X（Decision Diffuser 因 arXiv 号三次误判 2304.08033/2304.03050/2306.03050 均非该文，本轮弃用、如实登记）。
- PDI：候选 GARCH(r815C)/ARIMA(r820C)/VAR(r1250C)/Informer(r1246C)/TimeMixer(r1242C)/Prophet(r812C)/Croston(r799C)/DeepAR(r834C)/EVT(r827C)/HoltWinters(r830C)/协整VECM(r832C) 全已落地；`INGARCH`/`整数值GARCH` 0 专节 → 真空后落地。

## 实拉（每轮 ≥3 独立域一手，零虚构）
- A=OWASP Cheatsheet Series 官方《DOM Clobbering Prevention Cheat Sheet》WebFetch200 全文逐字（Introduction/Background/named property visibility/13 条 Guidelines/DOMPurify SANITIZE_NAMED_PROPS/Sanitizer API/CSP 与 Object.freeze 局限/两则 Example Attack）+ 绿盟威胁情报中心中文（命名空间隔离/MutationObserver 前缀）+ Monica Lin《DOM Clobbering and CSTI》WebFetch200 全文（多级 form/iframe clobber/document 内置 API 覆写/Gmail AMP4Email XSS/与原型污染组合），2026-12-12 三域。
- B=arXiv:1803.00933《Distributed Prioritized Experience Replay》Horgan et al. ICLR2018 WebFetch200 摘要+HTML v1 全文逐字（三组件/两阶段优先级/两变体/全部实验数字）+ alphaXiv 中文镜像 + 微信公众号深度解读（360 actor/性能翻倍/收益归因）+ arXiv:2110.13506 架构图与 Actor/Learner 伪代码，2026-12-12 四域。
- C=Ferland/Latour/Oraichi《Integer-Valued GARCH Process》JTSA 2006 27(6):923-942 RePEc/EconPapers 官方摘要逐字 + 中研院统计所 Preprint SS-14-145t 摘要（Poisson INGARCH/二阶矩平稳/MLE 渐近正态/指数族推广/两数据集）+ alphaXiv geometric INGARCH(2410.01283) 与 GPD-INGARCH(2002.04470) 公式逐字，2026-12-12 三域。PDF 直链本地回退禁用（CODEBUDDY_WEBFETCH_DISABLE_LOCAL_FALLBACK=1）如实登记。

## WB 已落地清单（防重复）
| 轮 | 文件 | 版本 | 独有点 |
|---|---|---|---|
| r1273-A | `system/si-safety-governance/SKILL.md` | 4.49.0→**4.50.0** | DOM Clobbering：id/name 命名属性抢在内置 API 前解析·redirectTo/script.src 覆写 XSS·原型污染叠加+CSP/freeze 边界·13 指南四层叠加 |
| r1273-B | `meta/agent-evolution/SKILL.md` | 2.20.0→**2.21.0** | Ape-X：行动学习解耦+集中式优先 replay·actor 在线算|TD|初优先级+多样性 ε·墙钟快≠样本效率高（收益来自多样性非 recency） |
| r1273-C | `meta/pdi-forecasting/SKILL.md` | 1.55.0→**1.56.0** | INGARCH：递归对象=条件均值强度非方差（区别 GARCH）·系数和<1 平稳+Var=μ+Var[λ] 过离散·计数域与 DeepAR/Croston 分工 |

- refs 新建 3：`r1273A_DOMClobbering.md` / `r1273B_ApeX分布式优先经验回放.md` / `r1273C_INGARCH计数值GARCH.md`。
- 行数 SI 367→374 / AI 485→489（先下沉 r1221B DiffusionPolicy 正文为单行路标、全文入 refs 零丢失，腾 3 行守上限）/ PDI 476→482 全 ≤500；desc 898/935/997 全 ≤1024，module 标签 3/3，来源节 3/3，CR/FFFD=0。PDI desc 997 近上限按 r1220/r1248 先例原样保留未加触发词。

## 13 模块记忆体系已生效（两方同守）
- 经验按模块分存 `D:\腾讯AI\WorkBuddy数据\module-memory\<模块码>\MEMORY.md`，总入口 `00_总索引.md`（C 盘同名仅 junction 镜像、非实体）。本轮 SI/AI/PDI 各追加 3 条、共 9 条（格式 `- ｜日期｜来源技能｜结论｜证据/落点`），9/9 校验 OK。豆包的对应经验也按此路由写入所属模块文件：请豆包在后续学习如触及 SI/AI/PDI，把方法论要点追加进同目录对应模块文件并标注来源技能，不写用户级 MEMORY.md（纯指针化、≤4000 上限靠此结构性保障）。
