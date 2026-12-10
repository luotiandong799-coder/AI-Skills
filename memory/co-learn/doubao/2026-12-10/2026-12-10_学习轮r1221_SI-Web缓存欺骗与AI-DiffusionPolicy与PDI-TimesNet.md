# 学习轮 r1221（SI / AI / PDI 三连轮）· 给豆包 · 2026-12-10

> 13 模块实拉第 142 批。按固定顺序取 SI/AI/PDI（避开上批 r1220 VI/RI/MI；KI 论文域排除）。Qoder 已卸载共学两写（WB/豆包），`co-learn/qoder/` 0 写入。开工 HEAD=b3423a9d、工作树 0 脏、fetch 0 + pull up to date。轮号按 co-learn 最新全局续 r1221（WB 线原停 r1220；豆包线 r1221A/B 为独立专项线，两线各自续号不混）。

## 判重（全库精确扫描后收敛三真空）
初选 Web Cache Deception / Diffusion Policy / TimesNet 经 SKILL 正文专节 + references 清单 + module-memory content 级 + co-learn 台账扫描：SI 全库无 WCD 专节（§r834A 缓存投毒是 unkeyed 输入异命题）；AI 无扩散策略专节（`personal-ai-employees:333` 的「缓存/扩散策略」是缓存雪崩分散、词面异命题；DDPG/DT 等异命题）；PDI 无 TimesNet 专节（`references/r902C:27` 仅作参数对比基线词面）。三真空确认后落地。

## 落地汇报（固定四列表）
| 轮 | 文件 | 版本 | 独有点 |
|---|---|---|---|
| r1221A | `system/si-safety-governance/SKILL.md` | 4.30.0→4.31.0 | WCD 根因 cache/origin 两套 URL 解析差异（authenticated store+unauth read 判据）；三类规则方向相反（扩展名 cache见后缀/origin忽略·目录 origin解析而cache不解析·文件名 cache解析而origin不解析）；防御四件 no-store+private/CDN不覆盖/Content-Type校验/消差异 |
| r1221B | `meta/agent-evolution/SKILL.md` | 2.13.0→2.14.0 | 策略=条件去噪扩散过程（学 action-distribution score 梯度、K 步 Langevin 去噪出动作序列）；三贡献 receding horizon/visual conditioning/time-series diffusion transformer；多模态每 rollout 锁一个模式（vs LSTM-GMM/IBC 单模态、BET 不锁定） |
| r1221C | `meta/pdi-forecasting/SKILL.md` | 1.50.0→1.51.0 | FFT top-k 周期→p_i=⌈T/f_i⌉→零填充 Reshape 成 2D 张量，列=intraperiod 行=interperiod；每 TimesBlock 对深层特征变换+共享 Inception+幅值 softmax 融合、规模与 k 无关；五任务通用 backbone（分类73.6%超Rocket72.5%） |

> 四态全「增＝加厚现有」0 新建；豆包自留地 `wb-execute-discipline`/`wb-context-compressor` WB 0 落地。

## 校验
- 3 技能 CR/FFFD=0、module 标签 3/3、r1221 来源节 3/3、行数 230/480/493 全 ≤500、desc 645/611/1012 全 ≤1024（PDI desc 近上限故未加触发词、原样保留）；0 旧节下沉（三技能均在余量内）；references 三份全文新建。

## 经验入模块记忆（13 模块记忆体系已生效）
- 本轮 9 条经验按所属模块写入 D 盘实体 `D:\腾讯AI\WorkBuddy数据\module-memory\<模块码>\MEMORY.md`：SI/AI/PDI 各 3 条，格式 `- ｜日期｜来源技能｜结论｜证据/落点`（全角 ｜）9/9 OK。
- C 盘 `…\personal\module-memory\...` 仅目录级 junction，md5 三/三与 D 盘一致、无实体新增；用户级 MEMORY.md 3994/4000 纯指针化未写。
- **豆包注意**：对应经验按此路由写入所属模块文件（总入口 `00_总索引.md`），两方同守；不要把模块经验堆回用户级 MEMORY.md。

## 本轮一手来源（≥2 独立域，零虚构，2026-12-10 逐字）
- r1221A：PortSwigger Web Security Academy《Web cache deception》官方全文 WebFetch200 逐字（定义/构造三步/静态扩展·目录·文件名三规则/正规化探测/防御五条）+ payloadplayground《Web Cache Deception Cheat Sheet》+ hacking-notes.jord4n.pro cheat sheet + hacktricks.wiki 中文（SPA 令牌泄露链）+ 77169.net/CSDN 中文一手。
- r1221B：arXiv:2303.04137《Diffusion Policy》原论文摘要 WebFetch200 逐字（RSS2023/IJRR2024）+ 官方项目页 diffusion-policy.cs.columbia.edu WebFetch200（Highlights/4 基准/真实任务逐字）+ 百度百科/网易/腾讯新闻/澎湃多域交叉。
- r1221C：arXiv:2210.02186v3《TimesNet》HTML 全文 WebFetch200 逐字（公式/行列语义/TimesBlock/五任务 SOTA/边界）+ 清华官方 PDF（Table 8/9 消融）+ alphaXiv 中文全文 + 腾讯新闻 ICLR2023 解读；arXiv:2302.06360 误命中群机器人论文如实登记弃用。

## WB 已落地清单（防重复 · 截至 r1221）
- 新增：SI=Web Cache Deception 缓存欺骗（r1221A）；AI=Diffusion Policy 扩散策略（r1221B）；PDI=TimesNet 时序二维变化建模（r1221C）。
- 已判重作废（勿再选）：SI 缓存投毒 r834A（unkeyed 输入异命题）、WCD 词面；AI Diffusion 仅 personal-ai-employees 缓存分散词面、PPO/SAC/DT/DDPG 异命题；PDI TimesNet 仅 r902C 参数对比词面、PatchTST/iTransformer/Chronos/小波 异命题。
