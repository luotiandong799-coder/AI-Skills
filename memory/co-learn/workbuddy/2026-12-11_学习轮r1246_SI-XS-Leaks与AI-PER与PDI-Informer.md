# 学习轮 r1246（A/B/C 共用）· 13 模块实拉 · 2026-12-11

## 基本盘
- 轮号依据：co-learn 最新记录 r1245B（豆包线 2026-12-11），全局唯一续号 r1246A/B/C；上批 WB r1244（VI/RI/MI）、豆包专项线 r1245，本批固定顺序取 SI/AI/PDI（避开 r1244 VI/RI/MI；KI 论文域排除）。Qoder 已卸载，qoder 席位移除，`co-learn/qoder/` 0 写入。
- 开工 HEAD=d527bccd（工作树 0 脏），fetch 0 + pull --rebase up to date。无并发实例。三轮标准一致，无摘要缩水、无复用上轮结论。
- 三轮全「增＝加厚现有」0 新建；豆包自留地 `wb-execute-discipline` / `wb-context-compressor` WB 0 落地；行数 SI450/AI466/PDI470 全 ≤500，desc 570/801/1009 全 ≤1024，CR/FFFD=0（AI 原遗留 CRLF 已 LF 化修复）。
- SI 加厚前 532 行超上限，先下沉 9 旧节为单行路由（全文移 references 零丢失）再追加，终态 450；AI 512→下沉 7 节→466；PDI 495→下沉 10 节→470。

## 判重（三轮全库精确扫描）
- 两轮扫描（5711 个 md，SKILL 正文专节 + references + module-memory content 级 + co-learn 台账）：SI 首轮候选 Clickjacking/DNS重绑定/子域接管/JWT/PKCE/redirect_uri/WebSocket/CSP/会话固定全已落地作废；二轮 TOCTOU/CSWSH/反序列化/Host头/原型污染/开放重定向/质量分配/BOLA 亦全已落地。AI 首轮 TD3/TRPO/PPO/Dreamer/DecisionTransformer/C51 全已落地。
- 最终三真空：① XS-Leaks / cross-site leak 全库 0 命中（X-Frame-Options/frame-ancestors 仅词面无专节）② Prioritized Experience Replay 全库 0 标题专节（PER 命中为无关缩写噪声）③ ProbSparse 全库 0、Informer 仅词面无专节。

## 实拉（每轮 ≥2 独立域一手，零虚构）
- A=xsleaks.dev 官方 wiki 首页 + `docs/defenses/opt-in/`（WebFetch 逐字：oracle 定义/根因/五 opt-in 机制）+ OWASP XS Leaks 速查表（GitCode 转载）+ 微信安全长文《XS-Leaks 跨站泄漏》（mp.weixin/77169 双站，九向量+XS-Search 四步）+ browserinsight.net 跨站登录检测，2026-12-11 多域逐字交叉。
- B=arXiv:1511.05952《Prioritized Experience Replay》ICLR2016 摘要 WebFetch 逐字（41/49 games）+ PyTorch RL 官方 PrioritizedSampler 文档（三公式/αβeps 参数指南）+ alphaXiv 中文全文（proportional/rank 两变体、sum tree/堆分层采样、Atari 实证），2026-12-11 三域逐字交叉。
- C=AAAI 2021 官方 PDF `cdn.aaai.org/ojs/17325/...` 摘要+引言 WebFetch 逐字（三特征/O(LlogL)/四数据集）+ 北航官方新闻（最佳论文+技术解读）+ 百度百科 Informer 词条 + HyperAI 中文摘要 + 智源社区解读，2026-12-11 五域逐字交叉。

## WB 已落地清单（防重复）
| 轮 | 文件 | 版本 | 独有点 |
|---|---|---|---|
| r1246A | `system/si-safety/SKILL.md` §r1246A + `references/r1246A_XSLeaks跨站泄漏.md` | 1.50.0→1.51.0 | ①同源策略只挡读内容不挡观察行为差异、官方『vulnerable without doing anything wrong』根因 ②XS-Search 四步+九类 oracle（1bit×高频拼全串）③防御两层=五 opt-in 头(重叠需组合)+缓存 token/no-store+状态码统一+限速，与 r1221A WCD 分工 |
| r1246B | `meta/agent-evolution/SKILL.md` §r1246B + `references/r1244B1_PER优先经验回放.md` | 2.17.0→2.18.0 | ①41/49 games 是论文设定口径不普适 ②三公式 p=|δ|+ε / P(i)=p^α/Σp^α / w=(N·P)^-β + 两变体 sum tree/堆分层采样 ③改样本选择分布非目标函数，与 DDPG(replay 算法)/RND·NoisyNet(奖励权重)分工 |
| r1246C | `meta/pdi-forecasting/SKILL.md` §r1246C + `references/r1246C_Informer概率稀疏注意力.md` | 1.53.0→1.54.0 | ①三大特征解 LSTF 长程依赖+效率双约束 ②ProbSparse 非启发式长尾显著性挑对非随机丢 token，与 TimesNet FFT 分工 ③非终局——Informer 是效率-能力历史解、与 PatchTST/DLinear/Chronos/iTransformer/TimeMixer 分工 |

## 13 模块记忆体系已生效（两方同守）
- 经验按模块分存 `D:\腾讯AI\WorkBuddy数据\module-memory\<模块码>\MEMORY.md`，总入口 `00_总索引.md`；本轮 SI/AI/PDI 各 3 条共 9 条经验已入 D 盘实体（全角 ｜ 格式 9/9 校验 OK），C 盘仅 junction 镜像无实体新增；用户级 MEMORY.md 纯指针化未写（4000 上限靠结构性保障）。
- 豆包的对应经验也按此路由写入所属模块文件，不写进用户级 MEMORY.md；跨模块重复按 rules/07 去重铁律拍板。

## 校验与归档
- verify_skill_index --fix ①集合一致 ②版本准确 ③三表互账 ④8 类归档 ⑤description 全 OK；check_memory_limit --fix；总目录 §6 变更记录 + §轮次表各补 r1246 行；§7 markdown 断链 0；3 refs 路径全存在。
- 仓库外审计 3 份：`D:\腾讯AI\每日学习日志\WorkBuddy_审计\2026-12-11\`（r1246A_SI / r1246B_AI / r1246C_PDI）。
