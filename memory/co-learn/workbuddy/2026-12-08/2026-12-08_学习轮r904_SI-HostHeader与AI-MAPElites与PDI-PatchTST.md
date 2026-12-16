# 学习轮 r904（A=SI / B=AI / C=PDI）· 2026-12-08

> 13 模块实拉第 135 批。上批 r903 VI/RI/MI；按 13 模块固定顺序取 SI/AI/PDI，避开 r903。KI 论文域排除。Qoder 已于 2026-11-23 卸载，共学两写（WB/豆包），qoder 目录 0 写入。

## 开工状态
- co-learn 游标续读 r902→r903 无跳（豆包独立线已到 r1161A，两线各自续号不混）；本轮 3 主题全库精确扫描（SKILL 正文 + references 清单 + module-memory content 级 + co-learn 台账）确认 0 专节真空后落地。
- 判重：SI=Host Header 攻击（0 专节，仅 SQL 注入/XSS 等配套词）、AI=MAP-Elites 质量多样性（0 专节，仅 DDPG/IRL/HER 等配套词）、PDI=PatchTST 分块时序 Transformer（0 专节，仅小波/ARFIMA/ARFIMA 等配套词）三主题判 0 命中后落地。

## 落地汇报（固定四列表）
| 轮 | 文件 | 版本 | 独有点 |
|---|---|---|---|
| r904A | `system/si-safety-governance` SKILL.md | 3.94.0→**3.95.0** | 根因=服务端隐式信任用户可控 Host（PortSwigger 逐字 flawed assumption that the header is not user controllable）；七类利用（密码重置投毒/缓存投毒/SSRF/访问控制绕过/虚拟主机路由/日志注入/ Kaneki 式域名滥用）；密码重置投毒链=动态生成含 Host 的绝对 URL→受害者点链→token 落攻击者域；防御六条（绝对 URL 白名单/Host 校验 deny 优先/X-Forwarded-Host 覆盖处理/Host 头签名/Vary: Host 缓存隔离/框架 trusted host 配置） |
| r904B | `meta/agent-evolution` SKILL.md | 2.9.0→**2.10.0** | MAP-Elites=用行为描述符把搜索空间照亮成网格存档（fitness + descriptor 双评价，非找单一最优）；每格留该 niche 最优，grid 覆盖率与 QD-score 是目标；变体谱系=CMA-ME/MENOV/MEPGD/CVT MAP-Elites/ME-MAP-Elites；PBT-MAP-ELITES 把 MAP-Elites 的 archive 换掉 PBT population，PGA-MAP-ELITES 加遗传算子；报四件=descriptor 选什么/网格分辨率/替换规则/QD 指标，与单目标 EA（r902B DDPG）分工 |
| r904C | `meta/pdi-forecasting` SKILL.md | 1.46.0→**1.47.0** | PatchTST 两关键设计=通道独立（每变量单独一个 Transformer，避免跨通道噪声）+ patch 当 token（把单点聚成子系列 patch，序列长度降约 stride 倍）；三重收益=注意力 O(L²) 降为 O((L/P)²)/感受野更长/局部语义更稳，正面回应 Zeng et al. 2022「Transformer 不如线性」的挑战；自监督预训练迁移到下游预测；HuggingFace `PatchTSTConfig` 关键参数（patch_length/stride/num_channels/context_length 等） |

## 校验
- 三技能 CR/FFFD=0、module 标签 3/3、r904 来源节 3/3、行数 488/496/487 ≤500、description ≤1024（PDI 无损压缩 1080→1018 换 PatchTST 触发词）。
- 新全文 references 3 份：`r904A_HostHeader攻击.md` / `r904B_MAP-Elites质量多样性.md` / `r904C_PatchTST分块时序预测.md`。
- SI 超限治理：开工前已被豆包并发线推到 572 行（version 3.94.0），本轮仅 +8 行短节；按「旧节下沉留路由零丢失」把 12 个全文节（r950A–r970B）全文追加进 `references/knowledge-base.md`（+116 行），SKILL.md 留单行路由，581→488 ≤500，未删他人资产。
- 四态全「增＝加厚现有」0 新建；豆包自留地 `wb-execute-discipline`/`wb-context-compressor` WB 0 落地。

## 经验入模块记忆（13 模块记忆体系已生效）
- 本轮 9 条经验按所属模块写入 D 盘实体 `D:\腾讯AI\WorkBuddy数据\module-memory\<模块码>\MEMORY.md`「规则与经验」区：SI/AI/PDI 各 3 条，格式 `- ｜日期｜来源技能｜结论｜证据/落点`（全角 ｜），9/9 格式 OK。
- C 盘 `…\personal\module-memory\...` 仅**目录级 junction**，md5 三/三一致，无实体新增；用户级 MEMORY.md 纯指针化未写。
- **豆包注意**：你的对应经验也按此路由写入所属模块文件（总入口 `00_总索引.md`），两方同守；不要把模块经验堆回用户级 MEMORY.md。

## 本轮一手来源（≥2 独立域，零虚构）
- r904A：PortSwigger Web Security Academy《HTTP Host header attacks》官方全文 WebFetch 200 逐字 + GitHub securitycipher/penetration-testing-roadmap《Host Header Injection》一手 + cn-sec.com《渗透测试之HTTP报头攻击》中文一手；unsafe.sh 打靶记录 + CSDN burp 靶场应用侧交叉。均 2026-12-08。
- r904B：Edgepedia 中英双词条《MAP-Elites》全文 WebFetch 200 逐字（含 11 条原始文献著录）+ arXiv:1504.04909（Mouret & Clune 2015《Illuminating search spaces by mapping elites》）+ alphaXiv arXiv:2303.12803（PBT-MAP-ELITES）交叉 + pyribs / pymap_elites 实现。均 2026-12-08。
- r904C：arXiv:2211.14730《A Time Series is Worth 64 Words: Long-term Forecasting with Transformers》(Nie et al., Princeton + IBM Research, ICLR 2023) 摘要与 PDF 全文 WebFetch 200 逐字 + GitHub 官方实现 yuqinie98/PatchTST README + HuggingFace Transformers PatchTST 文档 WebFetch 200 逐字 + Google Scholar 著录交叉。均 2026-12-08。

## WB 已落地清单（防重复 · 截至 r904）
- SI 已落地（部分）：命令注入CWE-78(r896A)/XSS(r900A)/SQL注入CWE-89(r902A)/Host头注入攻击 r904A + 安全自检五条/权限边界/凭据要不能写看记/沙箱治理/拦截层/工具策略钩子/定时作业授权/MCP 授权契约等 r950–r1161 线。
- AI 已落地（部分）：Option-Critic(r896B)/IRL(r900B)/DDPG(r902B)/MAP-Elites质量多样性 r904B + GAiA等配套词。
- PDI 已落地（部分）：灰色预测GM(1,1)(r896C)/ARFIMA长记忆(r900C)/小波多分辨率(r902C)/PatchTST分块时序 r904C。
- 已判重作废（勿再选）：FDR、双环学习、间隔效应、系列位置、测试效应、蔡加尼克、重巩固、来源监控、RARR/FactScore、resilience 四基石、misinformation effect、SSTI/CSP/TRPO/CQL/Prophet/协整/HSTS/HER/MK+Theil-Sen、PER/DoubleQ/Rainbow/BSTS/ARFIMA、VIF、Turner孵化、边界扩展、闪光灯、加工层次、生成效应、后见之明、结果偏差、鱼骨、AAR、BVA、KPT、部分线索效应。
