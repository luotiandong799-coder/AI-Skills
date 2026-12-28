# r1646 学习轮交接记录

- 轮号：r1646
- 日期：2026-12-27（UTC+8）
- 仓库：luotiandong799-coder/AI-Skills（本地 `/home/user/Doubao/chats/auto-learn/AI-Skills`）
- Commit：`eb2f8c73580c285f2984af9e1464138c062ec9ab`
- Author: doubao <doubao@local>
Date: Sun Dec 27 14:57:03 2026 +0800
Subject: learn(r1646): Microreboot与AAR与DrawingEffect 3独点
- 改动规模：16 files changed，388 insertions(+)，29 deletions(-)
- 推送：`git push origin main` 仅尝试 1 次，exit 128（`fatal: could not read Username for 'https://github.com': No such device or address`）；无 GitHub 写凭证，按要求停止，不重试、不强推。**待本机实例/WB 并入**。

## 改动文件清单

```
M	"00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md"
M	"00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md"
M	engineering/ei-reliability/SKILL.md
M	engineering/ei-reliability/references/knowledge-base.md
A	"engineering/ei-reliability/references/r1646A_\345\276\256\351\207\215\345\220\257\344\270\216\346\201\242\345\244\215\345\257\274\345\220\221\350\256\241\347\256\227ROC.md"
A	"memory/co-learn/doubao/2026-12-27/2026-12-27_\345\255\246\344\271\240\350\275\256r1646_\344\270\211\350\275\256\345\256\236\346\213\211_EI_RI_MI_Microreboot\344\270\216AAR\344\270\216DrawingEffect.md"
M	meta/mi-memory/SKILL.md
M	meta/mi-memory/references/knowledge-base.md
A	"meta/mi-memory/references/r1646C_\347\224\237\346\210\220\347\273\230\345\233\276\346\225\210\345\272\224DrawingEffect.md"
M	meta/ri-retrospective/SKILL.md
M	meta/ri-retrospective/references/knowledge-base.md
A	"meta/ri-retrospective/references/r1646B_\350\241\214\345\212\250\345\220\216\345\244\215\347\233\230AAR.md"
M	"module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md"
M	module-memory/EI/MEMORY.md
M	module-memory/MI/MEMORY.md
M	module-memory/RI/MEMORY.md
```

## 收尾机检

| 检查 | 结果 |
|---|---|
| `python3 _tools/skill_gap_audit.py` | exit 0；126 个 SKILL.md，硬缺口 0，软告警 0 |
| `python3 _tools/module_classify.py --check` | exit 0；13 模块主标签 126 个 / 全库 126 个 SKILL.md |
| `python3 _tools/verify_skill_index.py` | exit 0；磁盘 126 技能，§3/§4/附录C 各 126 条，版本不符 0、差异 0，全部 [OK] |
| `python3 _tools/two_layer_audit.py --staged` | exit 0；7154 个 md，已拆自洽 3，HARD 0 / WARN 0 |
| `git diff --cached --check` | exit 0（提交前无空白错误） |

## 留痕全文

# 2026-12-27 学习轮 r1646｜三轮实拉｜EI / RI / MI｜Microreboot 与 ROC · 行动后复盘 AAR · 生成绘图效应 Drawing Effect

> 轮号：**r1646**（上一轮 r1645，2026-12-27；本轮 = r1645+1）。环境：云主机 `vm`。仓库：`/home/user/Doubao/chats/auto-learn/AI-Skills`，HEAD 起始 `aa97dbb`（`main` 已含 r1645，领先 `origin/main`）。
> 同步：本地仓已存在，先 `git pull --ff-only origin main` 返回 Already up to date（未强推、未改写历史）；未再 `clone`。
> 预读：已依次读仓库根 `00_做前预读_共学三方纪律.md`（AFSS v1.0/判重 0/机检/提交纪律）、`memory/co-learn/doubao/00_做前预读_指针.md`、`00_DeepLearningAI每日学习规则.md`、`memory/co-learn/doubao/00_换号继承_先读我.md`，并读继承包落地指针与最新留痕 `memory/co-learn/doubao/2026-12-27/2026-12-27_学习轮r1645_*.md`。
> 轮转：固定顺序 `TI→DI→EI→VI→RI→MI→KI（论文域排除）→CI→OI→PI→SI→AI→PDI`。最近轮次 r1642 EI/RI/MI、r1643 TI/DI/VI、r1644 EI/RI/MI、r1645 TI/DI/VI；取“最近一轮未用到”的下一组 3 个模块 = **EI / RI / MI**。

## 一、判重基线（写前）

- 全库扫描：`git grep -I -i -l` 覆盖 **7,983** 个文本文件；近 3 日（2026-12-25/26/27）豆包 + workbuddy 留痕共 **127** 份（doubao 73/29/15；workbuddy 0/10/0；WB 近 3 日无新增“不落地判非清单”；已读 WB 2026-12-26 RSI 受控自改进评测门禁留痕，不冲突）。
- **双键 0 命中（写前）**：
  - EI：`microreboot` = 0；`recovery-oriented computing` = 0。
  - RI：`after-action review` = 0；`AAR 4 questions` = 0。
  - MI：`drawing effect` = 0；`绘图效应` = 0。
- 旁查：`micro-reboot` 0；`after action review`（无连字符）1 命中（`meta/thinking-model-router/references/thinking-model-cards.md:207`，仅一行名称提及，无正文落地）；`drawing-to-learn` 0、`生成绘图` 0、`绘图` 39（泛词）；`ROC` 1,725（缩写误撞，不作判重键）；`Wammes` 0、`Fernandes` 0。
- 旧点边界：r1644 EI/RI/MI 为 Kingman/VUT、Howie/Etsy、meta-d′；r1642 为 fsyncgate、SEA、enactment effect；r1645 为 OR 非折叠性、CBC、SIFT；均与本次三条不同题。写前记录见 `r1646_sources/dedup_before.txt`。

## 二、信源实拉总表（逐站 URL / HTTP / 字节 / SHA1 前 12 位）

- 本轮共 **68** 条抓取/检索记录：**web 56 条**（HTTP 200×37、503×5、404×4、403×4、000×4、500×1、202×1；其中 200 里 31 条可用、6 条 200 但不可用单列 §七）、**GitHub Search 9 条全部 200**、**repo API 3 条均 403**。采用 **31 条网页/PDF/API + 9 条 GitHub Search = 40 条**；其余 28 条失败/弃用单列 §七。
- 原始响应 `.bin`、解析文本 `.txt` 与 TSV 均在 `~/Doubao/chats/auto-learn/r1646_sources/`（`fetch_web.tsv` 34 条、`fetch_web2.tsv` 22 条、`gh_search.tsv` 9 条、`gh_repos.tsv` 3 条）。SHA1-12 为响应原始字节 SHA1 前 12 位。

### EI · Microreboot 与 Recovery-Oriented Computing（8 条）

| ID | URL | HTTP | 字节 | SHA1-12 | 采用内容/判读 |
|---|---|---:|---:|---|---|
| E1 | https://www.usenix.org/event/osdi04/tech/full_papers/candea/candea.pdf | 200 | 764854 | `57698907adda` | OSDI 2004 原型：microreboot 分离进程/数据恢复；EJB 411–601ms、全应用 7,699ms、JVM/JBoss 19,083ms；8 节点集群 162 vs 2,280 失败请求；边界=JVM/下层故障、共享非原子状态、外部资源泄漏、长流程需 microcheckpoint |
| E2 | https://arxiv.org/html/cs/0406005v2 | 200 | 276965 | `eca34044578e` | arXiv 全文：微重启可恢复多数 full reboot 故障、快一个数量级/丢工作更少；无故障稳态吞吐损失 <1% |
| E3 | https://arxiv.org/html/cs/0403007v1 | 200 | 169612 | `d729c7887bcc` | arXiv 全文：三层互联网应用端到端，vs 进程重启失败请求 −65%、感知停机 −78%；调用级透明重试略增延迟 |
| E4 | https://www2.eecs.berkeley.edu/Pubs/TechRpts/2002/Archive/CSD-02-1175.pdf | 200 | 226050 | `9c3a4c2d03e0` | UC Berkeley TR UCB/CSD-02-1175：ROC 把 MTTR 作优化口径；六技术；五案例；人工操作是重要故障源 |
| E5 | https://dslab.epfl.ch/pubs/tiers.pdf | 200 | 334116 | `845129b836d7` | IEEE Computer 2004：A=MTTF/(MTTF+MTTR)；EJB 微重启 <600ms vs 进程重启 ~20s；会话外置吞吐降 <2%；“When in doubt, microreboot”；多层防线 |
| E6 | https://pages.cs.wisc.edu/~remzi/Classes/838/Fall2001/Papers/hpts01.pdf | 200 | 73871 | `efb9e46f7a40` | HotOS position：承认故障不可避免，强调恢复/修复而非只容错；恢复机制自身必须测试 |
| E9 | https://arxiv.org/abs/cs/0406005 | 200 | 41722 | `62322b68c827` | arXiv 摘要页（补充，不计独立实证） |
| E10 | https://arxiv.org/abs/cs/0403007 | 200 | 42073 | `152796ab84e0` | arXiv 摘要页（补充，不计独立实证） |

### RI · 行动后复盘 After-Action Review（12 条）

| ID | URL | HTTP | 字节 | SHA1-12 | 采用内容/判读 |
|---|---|---:|---:|---|---|
| R3 | https://portal.cops.usdoj.gov/resourcecenter/content.ashx/cops-w0878-pub.pdf | 200 | 3477252 | `36b1c8b76c80` | National Police Foundation 2020（COPS）：20 份 AAR（1999–2017，19 国内+1 国际）约 700 条 findings/13 主题；从 hot wash 到正式报告 8 步；明确提出非追责/不找替罪羊 |
| R4 | https://files.eric.ed.gov/fulltext/ED609070.pdf | 200 | 976515 | `9c8792c5c121` | National Comprehensive Center《After Action Review Guide》：四问、事件后 1–2 周、组织级≥4h/团队约2h/非正式可15min；facilitator/timekeeper/notetaker、ground rules、行动项 |
| R5 | https://z8m9c9k2.rocketcdn.me/wp-content/uploads/2010/03/U.S.-Army-AARs-Jan10.pdf | 200 | 130896 | `ae4422942303` | Garvin 2000 美陆军 AAR 摘录：四问、25%/25%/50%、参与者发言约75%、no report cards/no reprisals、主持人不得主导、文化扩散约10年 |
| R11 | https://schlr.cnki.net/zn/Detail/index/GARJ2020/SJPD72C538107B724B44C5395D609B49B8A1 | 200 | 31472 | `19f078c55a33` | CNKI 摘要页：Keiser & Arthur 2021 J. Appl. Psychol. 106(7):1007–1032 摘要（与 T4/T22 交叉核验） |
| T4 | https://api.openalex.org/works/https://doi.org/10.1037/apl0000821 | 200 | 15359 | `13ee6b95833f` | OpenAlex 记录：Keiser & Arthur 2021 元分析摘要（61 研究/107 d、915 团队+3,499 个体、总体 d=0.79；对齐/客观绩效回放/情境交互） |
| T5 | https://api.openalex.org/works/https://doi.org/10.1177/0018720812448394 | 200 | 17243 | `ad28ca0bc812` | OpenAlex 记录：Tannenbaum & Cerasoli 2013 元分析摘要（46 样本/N=2,136；debrief d=.67≈25%提升） |
| T11 | https://raw.githubusercontent.com/coopersimson96/aar-loop/main/README.md | 200 | 5895 | `d43daf11f122` | `coopersimson96/aar-loop` README：四问→修技能/规则、写 LESSONS.md、需批准；MIT（GitHub Search 显示★129） |
| T12 | https://raw.githubusercontent.com/Ultra-Smashed/reflexion-skill/main/README.md | 200 | 5184 | `046e3bf9d61c` | `Ultra-Smashed/reflexion-skill` README：德文 /reflexion 四问；重复≥40% 命中提示、≥70% 拒写；状态 notiert/vorgeschlagen/angewendet；MIT（★10） |
| T15 | https://github.com/coopersimson96/aar-loop | 200 | 232552 | `afde4bc27b31` | GitHub 页面 `coopersimson96/aar-loop`（补充元数据/仓库存在性） |
| T16 | https://github.com/Ultra-Smashed/reflexion-skill | 200 | 246498 | `61e5332d0b1e` | GitHub 页面 `Ultra-Smashed/reflexion-skill`（补充元数据/仓库存在性） |
| T18 | https://api.crossref.org/works/10.1037/apl0000821 | 200 | 2102 | `41e4d6def3b3` | Crossref 元数据：DOI 10.1037/apl0000821（作者/卷期/页） |
| T22 | https://api.semanticscholar.org/graph/v1/paper/DOI:10.1037/apl0000821?fields=title,abstract,year,authors,venue,externalIds | 200 | 2673 | `e87c47461ee3` | Semantic Scholar 摘要：Keiser & Arthur 2021（与 T4/R11 交叉核验） |

### MI · 生成绘图效应 Drawing Effect（11 条）

| ID | URL | HTTP | 字节 | SHA1-12 | 采用内容/判读 |
|---|---|---:|---:|---|---|
| M2 | https://dcir.org/wp-content/uploads/2021/03/1-Fernandes-et-al-2018.pdf | 200 | 772506 | `5bb6f0b96623` | Fernandes, Wammes & Meade 2018 Current Directions 全文：40s/试次 → 4s 仍有效；画>写/意象/看图/列语义特征/描摹；转述可相当；机制=语义+视觉+运动整合 |
| T6 | https://api.openalex.org/works/https://doi.org/10.1080/17470218.2015.1094494 | 200 | 21876 | `9f9b8102e9bb` | OpenAlex 记录：Wammes/Meade/Fernandes 2016 QJEP 69(9):1752–1776 摘要（7 自由回忆实验；排除深加工/视觉意象/图片优势；限时/长列表/纯列仍成立） |
| T7 | https://api.openalex.org/works/https://doi.org/10.1177/02762374241303266 | 200 | 14096 | `22b5ae017ccf` | OpenAlex 记录：Mykoniatis/Smith/Drake 2024 摘要（n=91；术语+定义纯列，drawing/paraphrasing/writing 三组无差异；绘画能力/工作记忆/熟悉度预测回忆） |
| T8 | https://api.openalex.org/works/https://doi.org/10.1177/1747021819869188 | 200 | 16873 | `fc705b522d07` | OpenAlex 记录：Meade/Klein/Fernandes 2020 摘要（画图提高 hits，也提高 DRM 关键诱饵 false alarm；vs 列特征 FA 更低） |
| T9 | https://api.openalex.org/works/https://doi.org/10.1016/j.cognition.2019.04.024 | 200 | 19322 | `6f0040dbe67e` | OpenAlex 题录（无摘要；作者/期刊/年份核验，不作独立统计源） |
| M4 | https://devpsy.bnu.edu.cn/CN/10.16187/j.cnki.issn1001-4918.2024.01.04 | 200 | 78632 | `d7d9c1234ff4` | 谢和平等 2024《心理发展与教育》40(1):29–43：65 文献/110 效应量/7,921 人，总体 d=0.65；老年、简单词、有训练、手指屏绘的调节证据 |
| T13 | https://raw.githubusercontent.com/mhwen/ResearchProject2020/master/README.md | 200 | 339 | `85c282aef50c` | `mhwen/ResearchProject2020` README（339B）：复现 Experiment 1A，链接见 LinkedIn/ResearchGate；非成熟教学/评测实现 |
| T17 | https://github.com/mhwen/ResearchProject2020 | 200 | 215361 | `8fb3d9861c66` | GitHub 页面 `mhwen/ResearchProject2020`（补充仓库存在性/元数据） |
| T19 | https://api.crossref.org/works/10.1080/17470218.2015.1094494 | 200 | 11408 | `60587a07ca2e` | Crossref 元数据：DOI 10.1080/17470218.2015.1094494（作者/卷期/页） |
| T20 | https://api.semanticscholar.org/graph/v1/paper/DOI:10.1177/02762374241303266?fields=title,abstract,year,authors,venue,externalIds | 200 | 1852 | `2ec94a67bb7f` | Semantic Scholar 摘要：Mykoniatis 等 2024（与 T7 交叉核验） |
| T21 | https://api.semanticscholar.org/graph/v1/paper/DOI:10.1080/17470218.2015.1094494?fields=title,abstract,year,authors,venue,externalIds | 200 | 2433 | `94658129fc16` | Semantic Scholar 摘要：Wammes 等 2016（与 T6/T19 交叉核验） |

### GitHub 找同类（Search API 9 条）

| 模块 | 查询 | 结果 | HTTP | 字节 | SHA1-12 |
|---|---|---|---:|---:|---|
| EI | `microreboot` | total 0；无同题仓 | 200 | 55 | `119407a3b745` |
| EI | `recovery-oriented computing` | total 0 | 200 | 55 | `119407a3b745` |
| EI | `recovery oriented computing` | total 0 | 200 | 55 | `119407a3b745` |
| RI | `after-action review` | total 76；top `coopersimson96/aar-loop`★129 MIT、`OCAP2/OCAP`★70、`Ultra-Smashed/reflexion-skill`★10 MIT、`OCAP2/web`★7 | 200 | 56197 | `50f065184151` |
| RI | `after action review` | total 181；噪声大（FTC SDK 等），不用于选仓 | 200 | 594481 | `ed59dc9385ae` |
| RI | `after action review facilitation` | total 27；噪声大 | 200 | 530002 | `20096c910675` |
| MI | `drawing effect memory` | total 1；`mhwen/ResearchProject2020`★0 | 200 | 5438 | `02fa67148656` |
| MI | `drawing memory recall` | total 2；`mhwen/ResearchProject2020`★0 + 无关仓 | 200 | 17488 | `c4ef9d9f64fe` |
| MI | `sketch memory psychology` | total 0 | 200 | 55 | `119407a3b745` |

| repo | URL | HTTP | 字节 | SHA1-12 | 结果 |
|---|---|---:|---:|---|---|
| coopersimson96/aar-loop | https://api.github.com/repos/coopersimson96/aar-loop | 403 | 280 | `82b7f9c2f629` | GitHub core API 403 限流，未采信；改用 HTML/raw README |
| Ultra-Smashed/reflexion-skill | https://api.github.com/repos/Ultra-Smashed/reflexion-skill | 403 | 280 | `76042c1809b0` | GitHub core API 403 限流，未采信；改用 HTML/raw README |
| mhwen/ResearchProject2020 | https://api.github.com/repos/mhwen/ResearchProject2020 | 403 | 280 | `f618c6963faf` | GitHub core API 403 限流，未采信；改用 HTML/raw README |

**GitHub 检索结论**：
- EI：`microreboot` / `recovery-oriented computing` / `recovery oriented computing` 三个查询均 **0 仓**（GitHub Search 200，55B）；无成熟微重启/ROC 实现仓，不能把“无代码仓”当作无理论依据（以 OSDI/IEEE/UCB 一手为准）。
- RI：`after-action review` 76 仓，top `coopersimson96/aar-loop`（★129，MIT）、`OCAP2/OCAP`（★70）、`Ultra-Smashed/reflexion-skill`（★10，MIT）；`after action review` 181 仓但混入 FTC SDK 等噪声；`after action review facilitation` 27 仓多为无关仓。AI 落地参考只作同类实现，不作疗效证据。
- MI：`drawing effect memory` 1 仓、`drawing memory recall` 2 仓（均为 `mhwen/ResearchProject2020`★0，README 仅 339B 复现 Experiment 1A）；`sketch memory psychology` 0 仓；无成熟教学/评测实现。
- 限流：repo API 3 次全部 403（GitHub core rate limit，未重试）；改用 T15/T16/T17 HTML 页面与 T11/T12/T13 raw README，均 200。

## 三、深挖来源与核验（关键数值/机制）

### EI · Microreboot 与 ROC（r1646A）
- **ROC 口径（E4/E5）**：可用性 `A = MTTF / (MTTF + MTTR)`；当 `MTTR→0`，可用性逼近 100%。ROC 的六项技术：①恢复实验 ②在线诊断辅助 ③分区 ④可逆/撤销 ⑤纵深防御 ⑥冗余+fail-fast。核心不是“永不失败”，而是让失败后恢复便宜、正确、可测。
- **microreboot 定义（E1/E5）**：把进程恢复与数据恢复分离；重启细粒度组件，数据在 crash-safe transactional store。前提是 well-isolated/stateless components、少依赖、状态外置、外部资源经平台统一回收；否则共享非原子状态或资源泄漏会导致恢复后不一致。
- **性能数值（E1/E2/E3/E5）**：500 并发客户端持续负载、10 次/组件平均：单 EJB 恢复 411–601 ms；整个应用 7,699 ms；JVM/JBoss 进程重启 19,083 ms。8 节点 10 分钟压测：JVM 重启 2,280 失败请求 vs 微重启 162（不 failover 平均 78）；换算六西格玛可用性，JVM 重启容许约 23 次/年 vs 微重启约 683 次/年。三层应用端到端：失败用户请求 −65%、感知停机 −78%。稳态吞吐损失 `<1%`（E2）；会话状态外置到专用 crash-safe store 使吞吐降 `<2%`、延迟增量人不可感知（E5）。
- **恢复策略**：先微重启再升级到 JVM/节点/集群 failover；调用级透明重试+幂等可隐藏短暂失败（代价是延迟略增）；恢复机制必须自身可测，误报可接受因为微重启机会成本低（“When in doubt, microreboot”）。
- **限制（E1/E5）**：JVM/应用服务器/OS/硬件故障修不了；跨组件共享状态、非原子更新、绕过平台的外部资源是危险区；长流程需 microcheckpoint；组件依赖多会扩大恢复组。不能用于数据损坏/确定性 bug/安全漏洞。
- **本地落盘**：`engineering/ei-reliability` v3.98.0（500 行，≤500），新 reference 53 行，KB 路由 1 条，module-memory +3 条。

### RI · 行动后复盘 AAR（r1646B）
- **四问与时间（R5/R4）**：What did we set out to do? → What actually happened? → Why did it happen? → What are we going to do next time?（或 sustain/improve）；美陆军时间预算 25%/25%/50%；参与者应发言约 75%；主持人不主导；无责、no report cards、no reprisals。
- **形式/时长（R4/R3）**：正式组织/分部级 ≥4 小时，团队/办公室约 2 小时，非正式可短至 15 分钟但不可 rushed；应在事件后 1–2 周内（条件允许立即做）；可 hot wash 到完整报告；正式 AAR 设 facilitator、timekeeper、notetaker；ground rules 与 action plan（owner/时限）。
- **效果证据（T4/T5）**：Keiser & Arthur 2021 元分析 61 研究/107 个 d（915 团队+3,499 个体），总体 d=0.79；对齐个体/团队目标与客观绩效回放媒介是关键；自引导+团队对齐、自引导+客观媒介条件最优；军事情境高结构更优，医疗高/低结构化相当。Tannenbaum & Cerasoli 2013 元分析 46 样本/N=2,136，debrief d=.67（约 25% 改善），团队/个人、模拟/真实、医疗/非医疗效应相近。
- **真实 AAR 元分析（R3）**：NPF 检查 1999–2017 年 20 份 AAR（1 国际+19 国内），约 700 条 findings/recommendations/lessons learned/promising practices，归入 13 主题；从 planning/leadership/training/command & control 到 internal/external comms/officer safety/wellness/community relations。指南 8 步（Scope→Lead/team→Collect→Analyze→Findings→Recs→Report→Implement）。
- **AI/软件同类（T11/T12/T15/T16）**：`aar-loop` 把四问用于 AI 会话收尾，修技能/规则、写 LESSONS.md、需批准；`reflexion-skill` 有四问、重复检测 40%/70% 阈值与 notiert/vorgeschlagen/angewendet 状态。两者为同类实现，不提高实证等级。
- **边界**：不替代重大事故 RCA/责任调查；缺心理安全、领导垄断或无可验证 action item 会退化为仪式；高结构不是医疗情境的必然优势；效果 d 值为跨结果合并，不等于每个任务都提升。
- **本地落盘**：`meta/ri-retrospective` v2.72.0（499 行，≤500），新 reference 56 行，KB 路由 1 条，module-memory +3 条。

### MI · 生成绘图效应 Drawing Effect（r1646C）
- **经典证据（T6/T19/T21）**：Wammes/Meade/Fernandes 2016 QJEP 69(9):1752–1776，7 个自由回忆实验：画 > 写；深加工、视觉意象、图片优势均不能解释；限时/长列表、被试间纯列仍有效；机制指向语义/视觉/运动整合。
- **机制与策略比较（M2）**：40 秒/试次为经典；缩短至 4 秒仍有效；画 > 书写/视觉想象/看图片/逐条列语义特征/描摹；转述定义可与画图相当；绘画天赋不是门槛；初始机制主张 elaborative + motoric + pictorial 三成分整合。
- **元分析（M4）**：65 条文献/110 个独立效果量/7,921 人；总体 d=0.65；老年人>其他年龄；简单词>复杂文本；有训练/支持>最少指导；手指屏绘>笔/鼠标；边界条件为年龄、言语材料、绘图指导、绘图方式。
- **反例与代价（T7/T8）**：T7（n=91，2024）用术语+定义、纯列表随机比较 drawing / paraphrasing / writing，三组无差异，绘画能力/工作记忆/熟悉度预测回忆；T8（DRM）画图相对书写/想象提高 hits，也提高关键诱饵 false alarm；相对逐条列对象特征，画图反而降低 FA。
- **GH 同类（T13/T17）**：`mhwen/ResearchProject2020`★0 仅复现 Experiment 1A；无可复用教学/评测仓。
- **落地边界**：简单离散词/短概念最稳；复杂文本、纯列表、长时量、低熟悉度勿盲信；若用画图，让学习者自己生成并同时测延迟回忆 + 再认辨别（hits/FA 分报）；不要把人类记忆效应外推成 AI 权重机制。
- **本地落盘**：`meta/mi-memory` v1.20.0（499 行，≤500），新 reference 45 行，KB 路由 1 条，module-memory +3 条。

## 四、本轮独点（每模块 1 个真独点 + 3 个可用判据要点）

- **EI r1646A｜Microreboot 与 Recovery-Oriented Computing（ROC）**：把故障视作常态，以 `MTTR` 而非只涨 `MTTF` 为优化口径；六技术=恢复实验/在线诊断/分区/可逆撤销/纵深防御/冗余+fail-fast；microreboot 将进程恢复与数据恢复分离，在隔离、无状态、状态外置到 crash-safe 事务存储的组件上做细粒度微重启；OSDI 2004：EJB 411–601 ms vs 全应用 7,699 ms vs JVM/JBoss 19,083 ms；端到端失败请求 −65%、感知停机 −78%。**边界**：下层故障、跨组件非原子共享状态、长流程不可靠微重启解决。**提升层**：工作流/可复用 Skill。**触发词**：`microreboot`、`recovery-oriented computing`、`ROC`、`MTTR`、`microrejuvenation`、`component restart`、`recovery experiments`、`fail-fast`。
- **RI r1646B｜行动后复盘 After-Action Review（AAR）**：标准四问+25/25/50 时间预算+参与者约 75% 发言+无责规则；Keiser & Arthur 2021 元分析 61 研究/107 d（915 团队+3,499 人）总体 d=0.79；Tannenbaum & Cerasoli 2013（46 样本/N=2,136）d=.67；20 份真实 AAR 约 700 条发现；效果受目标对齐、客观绩效回放、 facilitation 与情境调节（军事高结构更优、医疗高低相当）。**边界**：不替代重大事故 RCA；无心理安全/无行动闭环即仪式。**提升层**：工作流/可复用 Skill。**触发词**：`after-action review`、`AAR`、`行动后复盘`、`AAR 4 questions`、`sustain/improve`、`no report cards`、`debrief`、`行动闭环`。
- **MI r1646C｜生成绘图效应 Drawing Effect**：把待记词/概念自己画出来优于书写/想象/看图片/列语义特征/描摹；Wammes 2016 七实验排除深加工、视觉意象、图片优势；元分析 65 文献/110 效应量/7,921 人总体 d=0.65；调节：老年>其他、简单词>复杂文本、训练支持>最少指导、手指屏绘>笔/鼠标；反例 T7 复杂定义纯列表三组无差异，代价 T8 提高 hits 也提高 DRM 关键诱饵假报。**边界**：复杂文本/纯列/低熟悉度勿盲信；验收看延迟回忆与再认辨别。**提升层**：工作流/可复用 Skill。**触发词**：`drawing effect`、`drawing-to-learn`、`生成绘图`、`绘图效应`、`画图记忆`、`draw vs write`、`paraphrase`、`DRM`、`false alarm`。

## 五、落盘清单（精确本轮回改）

| 文件 | 变更 |
|---|---|
| `engineering/ei-reliability/references/r1646A_微重启与恢复导向计算ROC.md` | 新增（53 行，AFSS v1.0；6 个一手来源 + 元数据/GH 检索） |
| `engineering/ei-reliability/SKILL.md` | v3.97.0 → v3.98.0；尾部追加路由+3 独点+来源行；500 行（≤500） |
| `engineering/ei-reliability/references/knowledge-base.md` | 追加 1 条 KB 路由 |
| `module-memory/EI/MEMORY.md` | 追加 3 条独点行（194 行） |
| `meta/ri-retrospective/references/r1646B_行动后复盘AAR.md` | 新增（56 行，AFSS v1.0；8 个一手来源 + 元数据/GH 检索） |
| `meta/ri-retrospective/SKILL.md` | v2.71.0 → v2.72.0；尾部追加路由+3 独点+来源行；499 行（≤500） |
| `meta/ri-retrospective/references/knowledge-base.md` | 追加 1 条 KB 路由 |
| `module-memory/RI/MEMORY.md` | 追加 3 条独点行（308 行） |
| `meta/mi-memory/references/r1646C_生成绘图效应DrawingEffect.md` | 新增（45 行，AFSS v1.0；6 个一手来源 + 元数据/GH 检索） |
| `meta/mi-memory/SKILL.md` | v1.19.0 → v1.20.0；尾部追加路由+3 独点+来源行；499 行（≤500） |
| `meta/mi-memory/references/knowledge-base.md` | 追加 1 条 KB 路由 |
| `module-memory/MI/MEMORY.md` | 追加 3 条独点行（313 行） |
| 根表 3 张（`module-memory/00_技能分类总表.md`、`00_总目录_所有AI入口.md`、`00_做前预读_共学三方纪律.md`） | 由 `module_classify.py --fix` + `verify_skill_index.py --fix` 同步版本/索引 |

## 六、收尾机检（三项缺一不许 commit）

- `python3 _tools/skill_gap_audit.py`：**exit 0**，126 个 SKILL.md，硬缺口 0，软告警 0；通过 frontmatter / name / description / 本地引用 / 重复标题 / KB 同步。
- `python3 _tools/module_classify.py --check`：**exit 0**，十三模块分类一致，13 模块主标签 126 个 / 全库 126 个 SKILL.md。
- `python3 _tools/verify_skill_index.py`：**exit 0**，磁盘 126 技能，§3/§4/附录C 各 126 条，版本不符 0、差异 0；集合/版本/三表互账/8 类归档/description/旧路径全部 [OK]。
- 附加：`python3 _tools/two_layer_audit.py` 与 `--staged`、`git diff --cached --check` 在 commit 前执行并记入交接记录。

## 七、失败/弃用记录（25 条网页/PDF 失败/弃用，另 3 条 repo API 403 见 §二；不含已采用 40 条）

| ID | URL | HTTP | 字节 | SHA1-12 | 处置 |
|---|---|---:|---:|---|---|
| E8 | https://www.usenix.org/conference/osdi-04/microreboot-technique-cheap-recovery | 404 | 16398 | `676578a41c4e` | 404（会议详情页；用 E1 PDF） |
| R2 | https://www.publichealthontario.ca/-/media/documents/a/2023/aar-after-action-reporting.pdf?rev=7f74d20fa5a54aab9e7e7b49e1698c12 | 404 | 112218 | `a96148948b27` | 404 |
| R6 | https://knowledge.wharton.upenn.edu/article/after-action-reviews-how-to-learn-from-experience/ | 403 | 425 | `91ded0939af1` | 403 Wharton |
| R7 | https://nap.nationalacademies.org/read/10235/chapter/9 | 403 | 409 | `01ed6eb46b2c` | 403 National Academies |
| R8 | https://www.cambridge.org/core/journals/disaster-medicine-and-public-health-preparedness/article/enhancing-reporting-of-afteraction-reviews-aar-in-healthcare-literature-review-and-methodology-appraisal/7284F69667022B16E2AB829E74D8B9D4 | 500 | 637922 | `61cbc763a972` | 500 Cambridge |
| R9 | http://www.shturl.cc/9f77b12657e7dcef5bb668a9e64d4ad4 | 000 | 0 | `-` | 000 网络失败 |
| R10 | https://journals.sagepub.com/doi/abs/10.1177/0018720812448394 | 503 | 91 | `24b9a495b95c` | 503 SAGE |
| R12 | https://dynamic-positioning.com/wp-content/uploads/2025/12/Design-and-Operations-Milne-paper.pdf | 503 | 95 | `93142bb03de5` | 503 |
| M3 | https://researchnow.flinders.edu.au/files/140292791/Maddox_Drawing_P2024_2_.pdf | 403 | 5477 | `06ff9fc88f62` | 403 Flinders |
| M5 | https://www.ondersteunendtekenen.nl/wp-content/uploads/2021/04/Artikel-4.-Onthouden-door-tekenen.pdf | 000 | 0 | `-` | 000 网络失败 |
| M6 | http://www.shturl.cc/958c83c38dc5b6d4b3738b39029e18c2 | 000 | 0 | `-` | 000 网络失败 |
| M7 | https://journals.sagepub.com/doi/10.1080/17470218.2015.1094494 | 503 | 91 | `24b9a495b95c` | 503 SAGE |
| M8 | https://www.tandfonline.com/doi/full/10.1080/17470218.2015.1094494 | 403 | 5376 | `d26b5d6f9124` | 403 Taylor & Francis |
| M9 | https://journals.sagepub.com/doi/abs/10.1177/02762374241303266 | 503 | 91 | `24b9a495b95c` | 503 SAGE |
| M10 | https://www.semanticscholar.org/paper/Drawing-improves-memory%3A-The-importance-of-encoding-Wammes-Jonker/41f79e309fe4fa8fbb3783c90dd0588a45860471 | 202 | 0 | `da39a3ee5e6b` | 202 0B（S2 页面壳） |
| M12 | https://journals.sagepub.com/doi/abs/10.1177/1747021819869188 | 503 | 91 | `24b9a495b95c` | 503 SAGE |
| T1 | https://www.acq.osd.mil/dpap/ccap/cc/jcchb/Files/Topical/After_Action_Report/resources/tc25-20.pdf | 000 | 0 | `-` | 000（DoD TC25-20 PDF） |
| T2 | https://www.who.int/publications/i/item/9789241516351 | 404 | 181759 | `3e4b8da50c8e` | 404 WHO 页 |
| T14 | https://raw.githubusercontent.com/mhwen/ResearchProject2020/main/README.md | 404 | 14 | `78fb38f212fa` | 404 main 分支 README（改用 master T13） |
| E7 | https://inst.eecs.berkeley.edu/~cs61c/fa05/lectures/13.02/L24-dp-ROC.pdf | 200 | 23352 | `cdd32274d5a9` | 200 但为登录跳转 HTML，非论文正文 |
| R1 | https://iris.who.int/bitstream/handle/10665/331432/WHO-WHE-CPI-2019.9-eng.pdf?isAllowed=y&sequence=1 | 200 | 755 | `eb3ea1e479c4` | 200 但仅 755B DSpace 应用壳 |
| T3 | https://iris.who.int/bitstream/handle/10665/331432/WHO-WHE-CPI-2019.9-eng.pdf | 200 | 755 | `eb3ea1e479c4` | 200 但仅 755B DSpace 应用壳 |
| T10 | https://api.openalex.org/works/https://doi.org/10.1037/xlm0000475 | 200 | 22860 | `35a2685c1b9a` | 200 但抓到另一篇论文（xlm0000475，语义工作记忆），不是 drawing 论文 |
| M1 | https://uwspace.uwaterloo.ca/bitstream/handle/10012/12114/Wammes_Jeff.pdf | 200 | 7674 | `aec12386aa30` | 200 但为 UWaterloo 机器人验证页 |
| M11 | https://www.hsredesign.org/wp-content/uploads/2019/04/Impact-of-drawing-on-memory.pdf | 200 | 772506 | `573efdc5683d` | 200 但为 M2 同文镜像重复 |

- 主要替代：BMC/Sage/Cloudflare/Wiley/OUP/WHO 等 403/503/404 未硬撞，改用 arXiv/OSDI/UCB/EPFL/Wisconsin/ERIC/COPS 等可达版本与 OpenAlex/Crossref/S2 摘要；E7 UI claim 重定向为登录页、M1 为机器人墙、M11 为 M2 同文镜像、R1/T3 为 DSpace 空壳、T10 为错误 DOI 论文，均弃用未采信。
- 未重试原则：对 403/503 只做有限替代；GitHub core API 403 后不重试；Google/GitHub Search 结果异常噪声未拿来选仓。

## 八、待办与交接

- 本轮提交后 `git push origin main` 只试 1 次；云端无 GitHub 写凭证预期失败即停，不强推、不重试。
- 生成 `~/Doubao/chats/auto-learn/r1646.patch`（`git format-patch -1 --stdout`）与 `r1646_record.md`（commit 元信息、改动清单、留痕全文、patch 输出），在本机实例/WB 并入。


## git format-patch -1 --stdout

```diff
From eb2f8c73580c285f2984af9e1464138c062ec9ab Mon Sep 17 00:00:00 2001
From: doubao <doubao@local>
Date: Sun, 27 Dec 2026 14:57:03 +0800
Subject: [PATCH] =?UTF-8?q?learn(r1646):=20Microreboot=E4=B8=8EAAR?=
 =?UTF-8?q?=E4=B8=8EDrawingEffect=203=E7=8B=AC=E7=82=B9?=
MIME-Version: 1.0
Content-Type: text/plain; charset=UTF-8
Content-Transfer-Encoding: 8bit

---
 ...11\346\226\271\347\272\252\345\276\213.md" |   6 +-
 ...\346\234\211AI\345\205\245\345\217\243.md" |  10 +-
 engineering/ei-reliability/SKILL.md           |  12 +-
 .../references/knowledge-base.md              |   2 +
 ...345\220\221\350\256\241\347\256\227ROC.md" |  53 +++++
 ...44\270\216AAR\344\270\216DrawingEffect.md" | 190 ++++++++++++++++++
 meta/mi-memory/SKILL.md                       |  12 +-
 meta/mi-memory/references/knowledge-base.md   |   2 +
 ...6\346\225\210\345\272\224DrawingEffect.md" |  45 +++++
 meta/ri-retrospective/SKILL.md                |  12 +-
 .../references/knowledge-base.md              |   2 +
 ...345\220\216\345\244\215\347\233\230AAR.md" |  56 ++++++
 ...06\347\261\273\346\200\273\350\241\250.md" |   6 +-
 module-memory/EI/MEMORY.md                    |   3 +
 module-memory/MI/MEMORY.md                    |   3 +
 module-memory/RI/MEMORY.md                    |   3 +
 16 files changed, 388 insertions(+), 29 deletions(-)
 create mode 100644 "engineering/ei-reliability/references/r1646A_\345\276\256\351\207\215\345\220\257\344\270\216\346\201\242\345\244\215\345\257\274\345\220\221\350\256\241\347\256\227ROC.md"
 create mode 100644 "memory/co-learn/doubao/2026-12-27/2026-12-27_\345\255\246\344\271\240\350\275\256r1646_\344\270\211\350\275\256\345\256\236\346\213\211_EI_RI_MI_Microreboot\344\270\216AAR\344\270\216DrawingEffect.md"
 create mode 100644 "meta/mi-memory/references/r1646C_\347\224\237\346\210\220\347\273\230\345\233\276\346\225\210\345\272\224DrawingEffect.md"
 create mode 100644 "meta/ri-retrospective/references/r1646B_\350\241\214\345\212\250\345\220\216\345\244\215\347\233\230AAR.md"

diff --git "a/00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md" "b/00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md"
index 57759ae..537982a 100644
--- "a/00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md"
+++ "b/00_\345\201\232\345\211\215\351\242\204\350\257\273_\345\205\261\345\255\246\344\270\211\346\226\271\347\272\252\345\276\213.md"
@@ -129,7 +129,7 @@
 | 1.18.37 | `engineering/agent-event-wiring/SKILL.md` |
 | 1.2.5 | `engineering/data-insight-analysis/SKILL.md` |
 | 2.2.1 | `engineering/distill-cat/SKILL.md` |
-| 3.97.0 | `engineering/ei-reliability/SKILL.md` |
+| 3.98.0 | `engineering/ei-reliability/SKILL.md` |
 | 1.12.0 | `engineering/execution-intelligence/SKILL.md` |
 | 1.12.2 | `engineering/improve-codebase-architecture/SKILL.md` |
 | 2.8.0 | `engineering/multimodal-intelligence/SKILL.md` |
@@ -162,11 +162,11 @@
 | 1.59.0 | `meta/di-decision-tradeoff/SKILL.md` |
 | 1.0.9 | `meta/doc-for-agents/SKILL.md` |
 | 1.22.13 | `meta/knowledge-governance/SKILL.md` |
-| 1.19.0 | `meta/mi-memory/SKILL.md` |
+| 1.20.0 | `meta/mi-memory/SKILL.md` |
 | 1.83.0 | `meta/pdi-forecasting/SKILL.md` |
 | 1.21.8 | `meta/personal-ai-employees/SKILL.md` |
 | 3.5.2 | `meta/personal-ai-os/SKILL.md` |
-| 2.71.0 | `meta/ri-retrospective/SKILL.md` |
+| 2.72.0 | `meta/ri-retrospective/SKILL.md` |
 | 1.0.0 | `meta/shendeng-psychology/SKILL.md` |
 | 1.15.18 | `meta/skill-hardline-and-curator/SKILL.md` |
 | 1.0.0 | `meta/thinking-model-router/SKILL.md` |
diff --git "a/00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md" "b/00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md"
index c1d6f63..fac9e99 100644
--- "a/00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md"
+++ "b/00_\346\200\273\347\233\256\345\275\225_\346\211\200\346\234\211AI\345\205\245\345\217\243.md"
@@ -49,9 +49,9 @@
 | --- | --- | --- | --- |
 | `agent/` | 4 | 跨 agent 协作 / 拷问 / 提示词库 / 输入原则 | `agent/agent-guild` 1.215.19 · `agent/ai-input-enhancement` 1.6.0 · `agent/grill-me` 1.6.1 · `agent/prompt-library-40` 1.0.0 |
 | `defaults/` | 6 | 默认长期开启 / 上下文与存储审计 / 事件工作流 | `defaults/ci-context` 2.32.0 · `defaults/wb-context-compressor` 4.111.3 · `defaults/wb-flow-automation` 1.32.18 · `defaults/wb-max-token-saver` 1.237.5 · `defaults/wb-ponytail` 1.118.3 · `defaults/wb-storage-audit` 1.17.44 |
-| `engineering/` | 33 | 工程方法（调试 / 规格 / 验证 / 评审门 / 发布 / 技能工程 / QA / 教学 / 蒸馏 / 架构 / 工单） | `engineering/agent-capability-assembly` 1.48.26 · `engineering/agent-event-wiring` 1.18.37 · `engineering/data-insight-analysis` 1.2.5 · `engineering/distill-cat` 2.2.1 · `engineering/ei-reliability` 3.97.0 · `engineering/execution-intelligence` 1.12.0 · `engineering/improve-codebase-architecture` 1.12.2 · `engineering/multimodal-intelligence` 2.8.0 · `engineering/pi-perception` 1.28.0 · `engineering/to-tickets` 1.3.1 · `engineering/vi-fact-verification` 1.90.0 · `engineering/wb-agent-evaluation` 1.287.11 · `engineering/wb-agent-native-cli` 1.17.18 · `engineering/wb-artifact-verification` 2.607.4 · `engineering/wb-code-review` 1.17.8 · `engineering/wb-debug-loop` 1.471.16 · `engineering/wb-doc-file-intel` 1.24.6 · `engineering/wb-execute-discipline` 1.562.16 · `engineering/wb-harness-audit` 1.28.2 · `engineering/wb-instruction-prior` 1.15.9 · `engineering/wb-job-search` 1.4.1 · `engineering/wb-questionnaire` 1.0.0 · `engineering/wb-release-maintain` 1.225.7 · `engineering/wb-review-gate` 1.4.54 · `engineering/wb-skill-authoring` 1.544.1 · `engineering/wb-skill-sync` 1.1.23 · `engineering/wb-spec-driven` 1.178.4 · `engineering/wb-subagent-delegation` 2.85.9 · `engineering/wb-tdd` 1.6.8 · `engineering/wb-teaching` 1.6.0 · `engineering/wb-ui-visual-qa` 1.41.6 · `engineering/wb-workspace-architecture` 1.19.2 · `engineering/wb-xlsx-delivery` 1.23.4 |
+| `engineering/` | 33 | 工程方法（调试 / 规格 / 验证 / 评审门 / 发布 / 技能工程 / QA / 教学 / 蒸馏 / 架构 / 工单） | `engineering/agent-capability-assembly` 1.48.26 · `engineering/agent-event-wiring` 1.18.37 · `engineering/data-insight-analysis` 1.2.5 · `engineering/distill-cat` 2.2.1 · `engineering/ei-reliability` 3.98.0 · `engineering/execution-intelligence` 1.12.0 · `engineering/improve-codebase-architecture` 1.12.2 · `engineering/multimodal-intelligence` 2.8.0 · `engineering/pi-perception` 1.28.0 · `engineering/to-tickets` 1.3.1 · `engineering/vi-fact-verification` 1.90.0 · `engineering/wb-agent-evaluation` 1.287.11 · `engineering/wb-agent-native-cli` 1.17.18 · `engineering/wb-artifact-verification` 2.607.4 · `engineering/wb-code-review` 1.17.8 · `engineering/wb-debug-loop` 1.471.16 · `engineering/wb-doc-file-intel` 1.24.6 · `engineering/wb-execute-discipline` 1.562.16 · `engineering/wb-harness-audit` 1.28.2 · `engineering/wb-instruction-prior` 1.15.9 · `engineering/wb-job-search` 1.4.1 · `engineering/wb-questionnaire` 1.0.0 · `engineering/wb-release-maintain` 1.225.7 · `engineering/wb-review-gate` 1.4.54 · `engineering/wb-skill-authoring` 1.544.1 · `engineering/wb-skill-sync` 1.1.23 · `engineering/wb-spec-driven` 1.178.4 · `engineering/wb-subagent-delegation` 2.85.9 · `engineering/wb-tdd` 1.6.8 · `engineering/wb-teaching` 1.6.0 · `engineering/wb-ui-visual-qa` 1.41.6 · `engineering/wb-workspace-architecture` 1.19.2 · `engineering/wb-xlsx-delivery` 1.23.4 |
 | `media/` | 9 | 图像 / 音视频 / 生图 / 取证 / 科研绘图 / 可编辑 PPT 与 Visio | `media/image-processor` 1.1.0 · `media/image-to-editable-pptx` 1.0.1 · `media/pi-audio` 1.11.0 · `media/rg-ffmpeg-tools` 1.9.1 · `media/scientific-figure-plotting` 1.2.0 · `media/visio-image-rebuilder` 1.2.0 · `media/wb-media-forensics` 1.6.1 · `media/wb-ppt-production` 1.22.2 · `media/wb-visual-gen` 1.50.1 |
-| `meta/` | 13 | 仓库元信息 / 治理 / 进化 / 推理 / 决策 / 预测 / 心理洞察 | `meta/agent-evolution` 2.46.0 · `meta/di-decision-tradeoff` 1.59.0 · `meta/doc-for-agents` 1.0.9 · `meta/knowledge-governance` 1.22.13 · `meta/mi-memory` 1.19.0 · `meta/pdi-forecasting` 1.83.0 · `meta/personal-ai-employees` 1.21.8 · `meta/personal-ai-os` 3.5.2 · `meta/ri-retrospective` 2.71.0 · `meta/shendeng-psychology` 1.0.0 · `meta/skill-hardline-and-curator` 1.15.18 · `meta/thinking-model-router` 1.0.0 · `meta/ti-critical-reasoning` 2.28.0 |
+| `meta/` | 13 | 仓库元信息 / 治理 / 进化 / 推理 / 决策 / 预测 / 心理洞察 | `meta/agent-evolution` 2.46.0 · `meta/di-decision-tradeoff` 1.59.0 · `meta/doc-for-agents` 1.0.9 · `meta/knowledge-governance` 1.22.13 · `meta/mi-memory` 1.20.0 · `meta/pdi-forecasting` 1.83.0 · `meta/personal-ai-employees` 1.21.8 · `meta/personal-ai-os` 3.5.2 · `meta/ri-retrospective` 2.72.0 · `meta/shendeng-psychology` 1.0.0 · `meta/skill-hardline-and-curator` 1.15.18 · `meta/thinking-model-router` 1.0.0 · `meta/ti-critical-reasoning` 2.28.0 |
 | `research/` | 12 | 调研 / 平台检索 / 知网全流程 / 单篇精读 / 知识图谱 / 实验设计 | `research/agent-reach` 1.6.3 · `research/bailian-mcp` 1.1.1 · `research/citation-fabrication-guard` 1.1.2 · `research/cnki-researcher` 2.0.0 · `research/ki-knowledge-graph` 1.1.7 · `research/last30days-cn` 3.4.0-cn · `research/local-semantic-search` 1.15.2 · `research/paper-close-reading` 1.0.0 · `research/user-centric-research` 1.0.1 · `research/wb-experiment-design` 1.7.4 · `research/wb-hv-research` 1.0.0 · `research/web-scrape` 1.1.13 |
 | `system/` | 32 | 系统 / 文件 / GitHub / 浏览器与 Windows 自动化 / 微信通道 / 安全治理 | `system/automation-delivery-contract` 1.40.34 · `system/browser-automation` 2.9.10 · `system/bsk-drive-logged-in-browser` 1.4.0 · `system/computer-use-windows` 1.2.2 · `system/credential-scoping` 1.23.53 · `system/edge-pwa-shortcut` 1.0.0 · `system/file-semantic-filing` 1.0.2 · `system/gateway-hardening` 1.18.43 · `system/git-repo-recovery` 1.2.3 · `system/github` 1.0.0 · `system/github-ssh-over-443` 1.2.1 · `system/harness-decision-reuse` 1.7.7 · `system/local-file-dedup` 1.2.0 · `system/mcp-builder` 1.92.5 · `system/plugin-market-triage` 1.18.18 · `system/powershell-windows-cli` 1.3.0 · `system/prompt-surface` 1.5.47 · `system/remote-desktop-access` 1.1.1 · `system/remote-exec-world` 1.10.28 · `system/rule-gate-authoring` 1.23.34 · `system/session-context-audit` 1.23.5 · `system/si-safety` 1.68.6 · `system/skills-security-check` 1.0.3 · `system/smart-message-autoreply` 1.10.8 · `system/wb-tool-governance` 1.23.25 · `system/wechat-desktop-claw-automatic-control` 1.1.2 · `system/win-native-app-automation` 1.3.2 · `system/windows-agent-workstation` 1.2.3 · `system/windows-automation` 1.1.0 · `system/windows-migrate-to-d-via-junction` 1.0.0 · `system/windows-ops-experience` 1.0.2 · `system/workbuddy-claw-wechat-send` 1.0.1 |
 | `writing/` | 17 | 写作 / 文档 / 去 AI 味 / 简历 / 采购 / 合同 / 供应链本科论文 | `writing/academic-deai-polish` 2.3.0 · `writing/academic-humanizer-zh` 1.0.1 · `writing/aigc-reduce` 1.0.3 · `writing/caigou-procurement` 2.15.2 · `writing/cangjie-skill` 2.5.4 · `writing/career-ops-resume` 1.0.0 · `writing/contract-clause-review` 1.0.0 · `writing/defensive-writing-audit` 1.1.1 · `writing/humanizer-zh` 1.7.0 · `writing/resume-ai-help` 2.1.0 · `writing/supply-chain-thesis-master` 1.8.0 · `writing/thesis-logic` 2.0.0 · `writing/visual-report-html` 1.5.4 · `writing/wb-content-origin` 1.1.0 · `writing/wb-doc-writing` 1.64.4 · `writing/wb-outreach` 1.3.0 · `writing/workplace-expression` 1.0.0 |
@@ -89,7 +89,7 @@
 | 1.18.37 | `engineering/agent-event-wiring/SKILL.md` |
 | 1.2.5 | `engineering/data-insight-analysis/SKILL.md` |
 | 2.2.1 | `engineering/distill-cat/SKILL.md` |
-| 3.97.0 | `engineering/ei-reliability/SKILL.md` |
+| 3.98.0 | `engineering/ei-reliability/SKILL.md` |
 | 1.12.0 | `engineering/execution-intelligence/SKILL.md` |
 | 1.12.2 | `engineering/improve-codebase-architecture/SKILL.md` |
 | 2.8.0 | `engineering/multimodal-intelligence/SKILL.md` |
@@ -122,11 +122,11 @@
 | 1.59.0 | `meta/di-decision-tradeoff/SKILL.md` |
 | 1.0.9 | `meta/doc-for-agents/SKILL.md` |
 | 1.22.13 | `meta/knowledge-governance/SKILL.md` |
-| 1.19.0 | `meta/mi-memory/SKILL.md` |
+| 1.20.0 | `meta/mi-memory/SKILL.md` |
 | 1.83.0 | `meta/pdi-forecasting/SKILL.md` |
 | 1.21.8 | `meta/personal-ai-employees/SKILL.md` |
 | 3.5.2 | `meta/personal-ai-os/SKILL.md` |
-| 2.71.0 | `meta/ri-retrospective/SKILL.md` |
+| 2.72.0 | `meta/ri-retrospective/SKILL.md` |
 | 1.0.0 | `meta/shendeng-psychology/SKILL.md` |
 | 1.15.18 | `meta/skill-hardline-and-curator/SKILL.md` |
 | 1.0.0 | `meta/thinking-model-router/SKILL.md` |
diff --git a/engineering/ei-reliability/SKILL.md b/engineering/ei-reliability/SKILL.md
index 7d47dd5..d76145e 100644
--- a/engineering/ei-reliability/SKILL.md
+++ b/engineering/ei-reliability/SKILL.md
@@ -3,7 +3,7 @@ name: ei-reliability
 description: 设计可失败长流程的可靠性机制：Saga 补偿、幂等键、断点续跑、有界重试+抖动、死信队列与错误预算燃烧率告警。适用：多步写操作、跨系统调用、崩溃续跑或防雪崩。不适用：任务开跑前 EDG 规划与 CCS 证书（转 execution-intelligence）或单次 bug 排障（转 wb-debug-loop）。
 module: EI
 modules: EI,VI
-version: 3.97.0
+version: 3.98.0
 ---
 # EI · 执行可靠性（Reliability Engineering）
 > 本技能是 Personal AI OS 13 模块中 **EI（执行智能）** 的可靠性载体（与 `engineering/execution-intelligence` 互补：后者管 EDG 依赖图 / Guard 风险门禁 / GDR 复用判定 / CCS 证书；本技能管"失败后怎么不丢状态、能续、能回"）。
@@ -478,15 +478,10 @@ version: 3.97.0
 ## r1617B-1 · 异步写入先落服务端意图与回执：pending≠失败、取消轮询≠取消写入（全文见 `references/knowledge-base.md` 与 `references/kb/019.md` §r1617B-1，本行仅留路由）
 ## r1618B-1 · Runner 恢复测量：connected≠ready≠recovered；按 outage_id 精确链键，缺行不是成功，recovered 与 give-up 并存记 conflict（全文见 `references/knowledge-base.md` 与 `references/kb/019.md` §r1618B-1，本行仅留路由）
 - **r1586A-4 / r1587B-6 / r1587C-5 / r1589A-1 / r1589B-1** 旧 worker 失效、follow-up 补齐、长会话摘要归因、重启等待与备份续跑（历史路由合并）→ 全文见 `references/knowledge-base.md`。
-
 ## r1632B · 自稳定 Self-Stabilization（全文见 `references/r1632B_自稳定SelfStabilization.md`，本行仅留路由）
-
 ## r1634B · 灰故障 Gray Failure（全文见 `references/r1634B_灰故障GrayFailure.md`，本行仅留路由）
-
 ## r1636B · Fail-Slow at Scale（全文见 `references/r1636B_FailSlowAtScale.md`，本行仅留路由）
-
 ## r1638B · φ Accrual Failure Detector（全文见 `references/r1638B_PhiAccrual故障检测器.md`，本行仅留路由）
-
 ## r1642A · fsync 失败不可重试：fsyncgate 与「重试成功≠已落盘」（EI · 2026-12-27 实拉，10 站实拉；全文 `references/r1642A_fsync失败不可重试FsyncGate.md`）
 - 独点1：写回失败后不能重试 fsync：Linux 可能把脏页/错误标记清掉，第二次 fsync 可返回成功但数据未落盘；USENIX ATC 2020 测 ext4/XFS/Btrfs 均把失败页标 clean，PostgreSQL/LMDB/LevelDB/SQLite/Redis 五种应用无一充分处理；XFS AS_EIO 被清旗标曾致 PG checkpoint 推进+WAL 截断丢数据。
 - 独点2：PostgreSQL commit 9ccdd7f（2018-11-19）改为首次 fsync 失败即 PANIC（WAL 同策略）；`data_sync_retry` 默认 off，失败抛 PANIC 并 crash，文档明确重试可能假成功、唯一免丢数据是从 WAL 恢复；on 仅限确认 OS 不丢 dirty data 或测试用途。
@@ -498,3 +493,8 @@ version: 3.97.0
 - 独点2：边界＝稳定、单台或可聚合、ρ<1、有限矩、一致单位；约 ρ>0.65 重交通最准；`te` 必须含故障/换型/返工/中断；ρ≥1 分母失效、队列按 Bc=μ−λ 线性增长，ρ=1 后小故障无法自愈；多服务台/有限缓冲/优先级/阻塞/返工回路/共享资源需专门近似或仿真；零变异的确定性能力差也会积压。
 - 独点3：判据＝用事件时间戳量 ρ、Ca²、Ce² 与有效 `te`，先判稳定；先保 slack、再降到达/服务变异（限流、削峰、标准化、减故障/返工、WIP cap），最后加容量；只承诺均值不承诺 p95；反模式＝把 ρ 推到 1 当效率、用纯触摸时间、把 M/M/1 表套有限队列/优先级、忽略 burstiness；agent 任务/工具/审核队列同样适用。
 - 来源标注（2026-12-27）：https://www.informs-sim.org/wsc15papers/076.pdf；https://cs.wmich.edu/alfuqaha/spring17/cs6570/lectures/QueueingPart2-rev5.pdf；https://mgkay.github.io/ise754f26/1-introduction/1-intr-3.html；https://projectproduction.org/technical-conference/beyond-variability-designing-and-controlling-capital-project-production-systems/；https://www.columbia.edu/~ww2040/interpolation_OR_1989.pdf；https://engineersuniverse.com/studios/industrial/queuing-theory-guide ｜ 判重双键 `Kingman`/`VUT equation` 均 0 命中；提升层：工具/工作流/可复用 Skill；触发词：Kingman、VUT equation、VUT 方程、G/G/1、G/G/m、utilization wall、利用率墙、SCV、Ca²、Ce²、有效过程时间、容量规划。
+## r1646A · Microreboot 与恢复导向计算 ROC：把 MTTR 压近零，先组件微重启再升级（EI · 2026-12-27 实拉，6 站一手 + GitHub 同类；全文 `references/r1646A_微重启与恢复导向计算ROC.md`）
+- 独点1：ROC 以 MTTR 而非只涨 MTTF 为核心（`A=MTTF/(MTTF+MTTR)`），六技术=恢复实验/在线诊断/分区/可逆撤销/纵深防御/冗余+fail-fast；microreboot 将进程恢复与数据恢复分离，前提是组件隔离、无状态/状态外置到 crash-safe 事务存储、资源走平台、调用重试+幂等。
+- 独点2：OSDI 2004 原型 411–601 ms/EJB vs 7,699 ms 全应用 vs 19,083 ms JVM/JBoss；8 节点集群 162 失败请求 vs JVM 2,280；端到端失败请求 −65%、感知停机 −78%；无故障稳态吞吐损失 <1%（E2）；会话外置吞吐降 <2% 且延迟不可感知（E5）。
+- 独点3：判据＝先拆 MTTR 构成（组件→进程→整机 failover），每级设阈值/升级次数/总超时；微重启后核对数据一致性、外部资源回收、错误率/升级率/复发率；边界＝修不了下层故障、跨组件非原子共享状态、长流程；反模式＝全量重启当第一反应、对有状态组件不先外置就套、把恢复快当不丢数据。
+- 来源标注（2026-12-27）：https://www.usenix.org/event/osdi04/tech/full_papers/candea/candea.pdf；https://arxiv.org/html/cs/0406005v2；https://arxiv.org/html/cs/0403007v1；https://www2.eecs.berkeley.edu/Pubs/TechRpts/2002/Archive/CSD-02-1175.pdf；https://dslab.epfl.ch/pubs/tiers.pdf；https://pages.cs.wisc.edu/~remzi/Classes/838/Fall2001/Papers/hpts01.pdf ｜ 判重双键 `microreboot`/`recovery-oriented computing` 0 命中；提升层：工作流/可复用 Skill；触发词：microreboot、ROC、recovery-oriented computing、MTTR、microrejuvenation、component restart、recovery experiments、fail-fast。
diff --git a/engineering/ei-reliability/references/knowledge-base.md b/engineering/ei-reliability/references/knowledge-base.md
index 921e92a..c75c0ae 100644
--- a/engineering/ei-reliability/references/knowledge-base.md
+++ b/engineering/ei-reliability/references/knowledge-base.md
@@ -35,3 +35,5 @@
 
 ## r1642A · fsync 失败不可重试：fsyncgate 与「重试成功≠已落盘」（正文见 `references/r1642A_fsync失败不可重试FsyncGate.md`；零丢失，保留路由不掉链）
 ## r1644A · Kingman/VUT 队列近似：等待≈变异×利用×服务时间，ρ→1 时等待爆炸（正文见 `references/r1644A_KingmanVUT队列近似.md`；零丢失，保留路由不掉链）
+
+## r1646A · Microreboot 与恢复导向计算 ROC（正文见 `references/r1646A_微重启与恢复导向计算ROC.md`；零丢失，保留路由不掉链）
diff --git "a/engineering/ei-reliability/references/r1646A_\345\276\256\351\207\215\345\220\257\344\270\216\346\201\242\345\244\215\345\257\274\345\220\221\350\256\241\347\256\227ROC.md" "b/engineering/ei-reliability/references/r1646A_\345\276\256\351\207\215\345\220\257\344\270\216\346\201\242\345\244\215\345\257\274\345\220\221\350\256\241\347\256\227ROC.md"
new file mode 100644
index 0000000..db70318
--- /dev/null
+++ "b/engineering/ei-reliability/references/r1646A_\345\276\256\351\207\215\345\220\257\344\270\216\346\201\242\345\244\215\345\257\274\345\220\221\350\256\241\347\256\227ROC.md"
@@ -0,0 +1,53 @@
+# r1646A · Microreboot 与恢复导向计算 ROC：把 MTTR 压近零，先组件微重启再升级恢复（EI · 2026-12-27 实拉）
+
+> 定位：Recovery-Oriented Computing（ROC）把故障视作常态，优化目标是缩短平均恢复时间 MTTR（而非只提高平均无故障时间 MTTF）；microreboot 是其代表机制：把“进程恢复”与“数据恢复”拆开，先重启细粒度、隔离、无状态组件，而不是重启整台服务器或 JVM（E1；E4；E5）。
+> 相邻分工：§r1632B 自稳定管运行时内生收敛；§r1634B 灰故障、§r1636B Fail-Slow、§r1638B φ 检测器管发现与观测；§r1642A fsync 管持久化失败语义；§r1631C Crash-Only 管“崩溃即恢复”的设计假设。本条管**组件级微重启恢复策略与 ROC 的 MTTR 工程判据**。
+
+## 一、定义与机制
+
+- **ROC 出发点（E4）**：硬件会坏、软件有 bug、操作员会犯错，且操作员失误是宕机主因之一；系统可用性 `A = MTTF / (MTTF + MTTR)`，当 `MTTR→0` 可用性即可逼近 100%。六个技术方向：恢复实验、在线诊断辅助、分区隔离、可逆/撤销、纵深防御、冗余与 fail-fast。
+- **microreboot 定义（E1）**：`microreboot = reboot component + preserve rest of system + data stored in crash-safe store`；核心是**进程状态恢复与持久数据恢复分离**。恢复对象为 EJB 等单组件，数据放在 crash-safe transactional store 或在调用前显式保存。
+- **前提条件（E5）**：组件需良好隔离、持有最少资源、少外部依赖；组件状态外置到容错持久存储、通过事务访问共享状态；如果组件共享未原子更新的内存状态、绕过平台拿外部资源，则微重启会留下不一致/泄漏，不能安全使用。
+- **一线恢复策略（E1）**：先微重启，失败才升级到更大范围（递归到 JVM/节点/集群 failover）；调用级重试 + 幂等性可掩盖短暂失败；微重启即使误报也成本很低——“When in doubt, microreboot”（E5）；运行中可在告警早期做预防性 microrejuvenation（组件级“回春”）。
+- **规模效应（E1）**：节点级 failover 与组件级恢复粒度错配会闲臵可服务容量并打爆好节点，因此先微重启、后 failover；若微重启不行，再 failover 并重启坏节点。
+
+## 二、一手实验数据
+
+- **OSDI 2004 原型（E1）**：类 eBay J2EE 拍卖应用（JBoss/eBid），500 并发客户端持续负载、每组件 10 次试验。单 EJB 微重启恢复 411–601 ms；整个应用微重启 7,699 ms；JVM/JBoss 进程重启 19,083 ms（期间服务为零）。
+- **集群失败请求（E1）**：8 节点 10 分钟压测，JVM 重启平均 2,280 个失败请求，微重启 162 个；微重启不 failover 时每次平均 78 个失败。按 24 节点外推的六西格玛（六 nines）目标：JVM 重启只容许约 23 次失败/年，微重启容许约 683 次/年。
+- **开销与端到端效果（E2；E3）**：无故障稳态吞吐损失 `<1%`；常见故障恢复快一个数量级且丢失工作更少；三层互联网应用端到端实验相对进程重启，微重启减少 65% 失败用户请求、降低 78% 用户感知宕机时间（调用级透明重试会略增延迟）。
+- **ROC 多层系统（E5）**：微重启比完整进程重启快 1–2 个数量级：EJB 微重启 <600 ms，而应用服务器进程重启近 20 s；会话状态外置到专用 crash-safe 存储使吞吐下降 <2%，延迟增量人不可感知；微重启比进程重启丢失更少用户工作。恢复不仅是快，还必须正确，故需多层恢复防线。
+
+## 三、边界、反模式与失效条件
+
+- **不能修下层缺陷**：JVM、应用服务器、操作系统或硬件故障无法靠组件微重启修复，需要更大粒度恢复；递归升级路径必须存在并演练（E1）。
+- **共享状态是雷区**：组件之间共享细粒度可变状态、或数据跨组件非事务更新，微重启单个组件可制造跨组件不一致；共享状态必须经 crash-safe store/事务、或加一致性检查后再恢复（E5）。
+- **外部资源泄漏**：文件锁、套接字、DB 连接、第三方租约必须由平台统一分配/回收，否则重启组件不释放资源，重复累积仍会拖垮系统（E5）。
+- **长流程/顽固故障**：适合细粒度、短时、相互独立的请求/组件；长运行任务需要微检查点，确定性重放 bug 会立即复发；不能把 microreboot 当作数据损坏、逻辑错误或安全漏洞的修复。
+- **误报与成本**：为了低恢复成本，可接受较高误报（“先微重启再观察”）；但需要记录触发原因、升级次数、恢复失败率；否则把系统性故障误当瞬时故障而掩盖根因。
+- **反模式**：全量重启当第一反应；对持有本地状态的有状态服务直接套；不做状态外置/幂等就宣称“微重启”；把恢复时间短等同于不丢数据。
+
+## 四、可用判据（系统/Agent 运行可靠性）
+
+1. **先量 MTTR 构成**：把故障发现、诊断、等待、重启、数据恢复、用户可见失败时间分开；先降低 MTTR 与失败请求，不要只看 MTTF/可用性口号。
+2. **切组件边界**：至少按可独立重启的隔离单元划分（无状态 worker/单工具执行器/单会话处理器）；持久状态外置到幂等、事务化存储，所有外部资源走统一租约/回收。
+3. **实现分级恢复**：先组件微重启（清局部缓存、重载模块、重连连接）→ 再进程级 → 最后整机/集群 failover；限定每级阈值、最大升级次数与总超时。
+4. **用重试掩盖瞬断**：调用层重试需幂等键/回执，设次数与退避；重试不能把全局故障放大为风暴（接 §r1644A 队列与 §r1642A 持久化边界）。
+5. **量验收**：失败请求数、端到端感知停机时间、恢复后数据一致性、吞吐开销、组件重启耗时（p50/p95）、升级率、误报率、同一故障复发率；上线前做故障注入（接 §r777B 混沌工程）。
+6. **安全边界**：跨组件共享可变状态未建事务前禁用该组件微重启；数据损坏/一致性异常直接进入可逆存储恢复或人工处置；把每次 microreboot 作为一次可观测事件（组件、版本、触发、影响面）。
+
+## 五、来源（2026-12-27 实拉；本组选中 E1/E2/E3/E4/E5/E6）
+
+- E1 Candea, Kawamoto, Fujiki, Friedman & Fox (2004). *Microreboot – A Technique for Cheap Recovery.* OSDI 2004（764,854B，`57698907adda`）：https://www.usenix.org/event/osdi04/tech/full_papers/candea/candea.pdf
+- E2 Candea et al. (2004). *A Microrebootable System – Design, Implementation, and Evaluation.* arXiv cs/0406005v2（276,965B，`eca34044578e`）：https://arxiv.org/html/cs/0406005v2
+- E3 Candea et al. (2004). *End-User Effects of Microreboots in Three-Tiered Internet Systems.* arXiv cs/0403007v1（169,612B，`d729c7887bcc`）：https://arxiv.org/html/cs/0403007v1
+- E4 Patterson, Brown, Broadwell, Candea et al. (2002). *Recovery Oriented Computing (ROC): Motivation, Definition, Techniques, and Case Studies.* UC Berkeley Tech Report UCB/CSD-02-1175（226,050B，`9c3a4c2d03e0`）：https://www2.eecs.berkeley.edu/Pubs/TechRpts/2002/Archive/CSD-02-1175.pdf
+- E5 Candea, Brown, Fox & Patterson (2004). *Recovery-Oriented Computing: Building Multitier Dependability.* IEEE Computer（334,116B，`845129b836d7`）：https://dslab.epfl.ch/pubs/tiers.pdf
+- E6 *Embracing Failure: A Case for Recovery-Oriented Computing (ROC).* HotOS position paper（73,871B，`efb9e46f7a40`）：https://pages.cs.wisc.edu/~remzi/Classes/838/Fall2001/Papers/hpts01.pdf
+- GitHub 检索（2026-12-27）：`microreboot`＝0 仓、`recovery-oriented computing`＝0 仓、`recovery oriented computing`＝0 仓（HTTP 200，55B，`119407a3b745`）；无成熟微重启/ROC 实现仓，不能把“无代码仓”当成无理论依据。
+
+## 六、判重与落地
+
+- 写前全库（7,983 个文本文件；另扫近 3 日豆包 117 份/ WB 10 份留痕）双键 `microreboot`＝0、`recovery-oriented computing`＝0；旁查 `micro-reboot`＝0、`software rejuvenation`＝0、`crash-only` 有旧条（只作相邻边界，不混算本条）。
+- **提升层**：工作流（恢复分级/MTTR 拆分）／可复用 Skill（组件隔离+状态外置+分级重启检查单）。
+- **触发词**：microreboot、microrebootable、ROC、recovery-oriented computing、恢复导向计算、MTTR、MTTF、microrejuvenation、component restart、recovery experiments、fail-fast、crash-only、进程恢复、数据恢复、组件微重启。
diff --git "a/memory/co-learn/doubao/2026-12-27/2026-12-27_\345\255\246\344\271\240\350\275\256r1646_\344\270\211\350\275\256\345\256\236\346\213\211_EI_RI_MI_Microreboot\344\270\216AAR\344\270\216DrawingEffect.md" "b/memory/co-learn/doubao/2026-12-27/2026-12-27_\345\255\246\344\271\240\350\275\256r1646_\344\270\211\350\275\256\345\256\236\346\213\211_EI_RI_MI_Microreboot\344\270\216AAR\344\270\216DrawingEffect.md"
new file mode 100644
index 0000000..ebcb75c
--- /dev/null
+++ "b/memory/co-learn/doubao/2026-12-27/2026-12-27_\345\255\246\344\271\240\350\275\256r1646_\344\270\211\350\275\256\345\256\236\346\213\211_EI_RI_MI_Microreboot\344\270\216AAR\344\270\216DrawingEffect.md"
@@ -0,0 +1,190 @@
+# 2026-12-27 学习轮 r1646｜三轮实拉｜EI / RI / MI｜Microreboot 与 ROC · 行动后复盘 AAR · 生成绘图效应 Drawing Effect
+
+> 轮号：**r1646**（上一轮 r1645，2026-12-27；本轮 = r1645+1）。环境：云主机 `vm`。仓库：`/home/user/Doubao/chats/auto-learn/AI-Skills`，HEAD 起始 `aa97dbb`（`main` 已含 r1645，领先 `origin/main`）。
+> 同步：本地仓已存在，先 `git pull --ff-only origin main` 返回 Already up to date（未强推、未改写历史）；未再 `clone`。
+> 预读：已依次读仓库根 `00_做前预读_共学三方纪律.md`（AFSS v1.0/判重 0/机检/提交纪律）、`memory/co-learn/doubao/00_做前预读_指针.md`、`00_DeepLearningAI每日学习规则.md`、`memory/co-learn/doubao/00_换号继承_先读我.md`，并读继承包落地指针与最新留痕 `memory/co-learn/doubao/2026-12-27/2026-12-27_学习轮r1645_*.md`。
+> 轮转：固定顺序 `TI→DI→EI→VI→RI→MI→KI（论文域排除）→CI→OI→PI→SI→AI→PDI`。最近轮次 r1642 EI/RI/MI、r1643 TI/DI/VI、r1644 EI/RI/MI、r1645 TI/DI/VI；取“最近一轮未用到”的下一组 3 个模块 = **EI / RI / MI**。
+
+## 一、判重基线（写前）
+
+- 全库扫描：`git grep -I -i -l` 覆盖 **7,983** 个文本文件；近 3 日（2026-12-25/26/27）豆包 + workbuddy 留痕共 **127** 份（doubao 73/29/15；workbuddy 0/10/0；WB 近 3 日无新增“不落地判非清单”；已读 WB 2026-12-26 RSI 受控自改进评测门禁留痕，不冲突）。
+- **双键 0 命中（写前）**：
+  - EI：`microreboot` = 0；`recovery-oriented computing` = 0。
+  - RI：`after-action review` = 0；`AAR 4 questions` = 0。
+  - MI：`drawing effect` = 0；`绘图效应` = 0。
+- 旁查：`micro-reboot` 0；`after action review`（无连字符）1 命中（`meta/thinking-model-router/references/thinking-model-cards.md:207`，仅一行名称提及，无正文落地）；`drawing-to-learn` 0、`生成绘图` 0、`绘图` 39（泛词）；`ROC` 1,725（缩写误撞，不作判重键）；`Wammes` 0、`Fernandes` 0。
+- 旧点边界：r1644 EI/RI/MI 为 Kingman/VUT、Howie/Etsy、meta-d′；r1642 为 fsyncgate、SEA、enactment effect；r1645 为 OR 非折叠性、CBC、SIFT；均与本次三条不同题。写前记录见 `r1646_sources/dedup_before.txt`。
+
+## 二、信源实拉总表（逐站 URL / HTTP / 字节 / SHA1 前 12 位）
+
+- 本轮共 **68** 条抓取/检索记录：**web 56 条**（HTTP 200×37、503×5、404×4、403×4、000×4、500×1、202×1；其中 200 里 31 条可用、6 条 200 但不可用单列 §七）、**GitHub Search 9 条全部 200**、**repo API 3 条均 403**。采用 **31 条网页/PDF/API + 9 条 GitHub Search = 40 条**；其余 28 条失败/弃用单列 §七。
+- 原始响应 `.bin`、解析文本 `.txt` 与 TSV 均在 `~/Doubao/chats/auto-learn/r1646_sources/`（`fetch_web.tsv` 34 条、`fetch_web2.tsv` 22 条、`gh_search.tsv` 9 条、`gh_repos.tsv` 3 条）。SHA1-12 为响应原始字节 SHA1 前 12 位。
+
+### EI · Microreboot 与 Recovery-Oriented Computing（8 条）
+
+| ID | URL | HTTP | 字节 | SHA1-12 | 采用内容/判读 |
+|---|---|---:|---:|---|---|
+| E1 | https://www.usenix.org/event/osdi04/tech/full_papers/candea/candea.pdf | 200 | 764854 | `57698907adda` | OSDI 2004 原型：microreboot 分离进程/数据恢复；EJB 411–601ms、全应用 7,699ms、JVM/JBoss 19,083ms；8 节点集群 162 vs 2,280 失败请求；边界=JVM/下层故障、共享非原子状态、外部资源泄漏、长流程需 microcheckpoint |
+| E2 | https://arxiv.org/html/cs/0406005v2 | 200 | 276965 | `eca34044578e` | arXiv 全文：微重启可恢复多数 full reboot 故障、快一个数量级/丢工作更少；无故障稳态吞吐损失 <1% |
+| E3 | https://arxiv.org/html/cs/0403007v1 | 200 | 169612 | `d729c7887bcc` | arXiv 全文：三层互联网应用端到端，vs 进程重启失败请求 −65%、感知停机 −78%；调用级透明重试略增延迟 |
+| E4 | https://www2.eecs.berkeley.edu/Pubs/TechRpts/2002/Archive/CSD-02-1175.pdf | 200 | 226050 | `9c3a4c2d03e0` | UC Berkeley TR UCB/CSD-02-1175：ROC 把 MTTR 作优化口径；六技术；五案例；人工操作是重要故障源 |
+| E5 | https://dslab.epfl.ch/pubs/tiers.pdf | 200 | 334116 | `845129b836d7` | IEEE Computer 2004：A=MTTF/(MTTF+MTTR)；EJB 微重启 <600ms vs 进程重启 ~20s；会话外置吞吐降 <2%；“When in doubt, microreboot”；多层防线 |
+| E6 | https://pages.cs.wisc.edu/~remzi/Classes/838/Fall2001/Papers/hpts01.pdf | 200 | 73871 | `efb9e46f7a40` | HotOS position：承认故障不可避免，强调恢复/修复而非只容错；恢复机制自身必须测试 |
+| E9 | https://arxiv.org/abs/cs/0406005 | 200 | 41722 | `62322b68c827` | arXiv 摘要页（补充，不计独立实证） |
+| E10 | https://arxiv.org/abs/cs/0403007 | 200 | 42073 | `152796ab84e0` | arXiv 摘要页（补充，不计独立实证） |
+
+### RI · 行动后复盘 After-Action Review（12 条）
+
+| ID | URL | HTTP | 字节 | SHA1-12 | 采用内容/判读 |
+|---|---|---:|---:|---|---|
+| R3 | https://portal.cops.usdoj.gov/resourcecenter/content.ashx/cops-w0878-pub.pdf | 200 | 3477252 | `36b1c8b76c80` | National Police Foundation 2020（COPS）：20 份 AAR（1999–2017，19 国内+1 国际）约 700 条 findings/13 主题；从 hot wash 到正式报告 8 步；明确提出非追责/不找替罪羊 |
+| R4 | https://files.eric.ed.gov/fulltext/ED609070.pdf | 200 | 976515 | `9c8792c5c121` | National Comprehensive Center《After Action Review Guide》：四问、事件后 1–2 周、组织级≥4h/团队约2h/非正式可15min；facilitator/timekeeper/notetaker、ground rules、行动项 |
+| R5 | https://z8m9c9k2.rocketcdn.me/wp-content/uploads/2010/03/U.S.-Army-AARs-Jan10.pdf | 200 | 130896 | `ae4422942303` | Garvin 2000 美陆军 AAR 摘录：四问、25%/25%/50%、参与者发言约75%、no report cards/no reprisals、主持人不得主导、文化扩散约10年 |
+| R11 | https://schlr.cnki.net/zn/Detail/index/GARJ2020/SJPD72C538107B724B44C5395D609B49B8A1 | 200 | 31472 | `19f078c55a33` | CNKI 摘要页：Keiser & Arthur 2021 J. Appl. Psychol. 106(7):1007–1032 摘要（与 T4/T22 交叉核验） |
+| T4 | https://api.openalex.org/works/https://doi.org/10.1037/apl0000821 | 200 | 15359 | `13ee6b95833f` | OpenAlex 记录：Keiser & Arthur 2021 元分析摘要（61 研究/107 d、915 团队+3,499 个体、总体 d=0.79；对齐/客观绩效回放/情境交互） |
+| T5 | https://api.openalex.org/works/https://doi.org/10.1177/0018720812448394 | 200 | 17243 | `ad28ca0bc812` | OpenAlex 记录：Tannenbaum & Cerasoli 2013 元分析摘要（46 样本/N=2,136；debrief d=.67≈25%提升） |
+| T11 | https://raw.githubusercontent.com/coopersimson96/aar-loop/main/README.md | 200 | 5895 | `d43daf11f122` | `coopersimson96/aar-loop` README：四问→修技能/规则、写 LESSONS.md、需批准；MIT（GitHub Search 显示★129） |
+| T12 | https://raw.githubusercontent.com/Ultra-Smashed/reflexion-skill/main/README.md | 200 | 5184 | `046e3bf9d61c` | `Ultra-Smashed/reflexion-skill` README：德文 /reflexion 四问；重复≥40% 命中提示、≥70% 拒写；状态 notiert/vorgeschlagen/angewendet；MIT（★10） |
+| T15 | https://github.com/coopersimson96/aar-loop | 200 | 232552 | `afde4bc27b31` | GitHub 页面 `coopersimson96/aar-loop`（补充元数据/仓库存在性） |
+| T16 | https://github.com/Ultra-Smashed/reflexion-skill | 200 | 246498 | `61e5332d0b1e` | GitHub 页面 `Ultra-Smashed/reflexion-skill`（补充元数据/仓库存在性） |
+| T18 | https://api.crossref.org/works/10.1037/apl0000821 | 200 | 2102 | `41e4d6def3b3` | Crossref 元数据：DOI 10.1037/apl0000821（作者/卷期/页） |
+| T22 | https://api.semanticscholar.org/graph/v1/paper/DOI:10.1037/apl0000821?fields=title,abstract,year,authors,venue,externalIds | 200 | 2673 | `e87c47461ee3` | Semantic Scholar 摘要：Keiser & Arthur 2021（与 T4/R11 交叉核验） |
+
+### MI · 生成绘图效应 Drawing Effect（11 条）
+
+| ID | URL | HTTP | 字节 | SHA1-12 | 采用内容/判读 |
+|---|---|---:|---:|---|---|
+| M2 | https://dcir.org/wp-content/uploads/2021/03/1-Fernandes-et-al-2018.pdf | 200 | 772506 | `5bb6f0b96623` | Fernandes, Wammes & Meade 2018 Current Directions 全文：40s/试次 → 4s 仍有效；画>写/意象/看图/列语义特征/描摹；转述可相当；机制=语义+视觉+运动整合 |
+| T6 | https://api.openalex.org/works/https://doi.org/10.1080/17470218.2015.1094494 | 200 | 21876 | `9f9b8102e9bb` | OpenAlex 记录：Wammes/Meade/Fernandes 2016 QJEP 69(9):1752–1776 摘要（7 自由回忆实验；排除深加工/视觉意象/图片优势；限时/长列表/纯列仍成立） |
+| T7 | https://api.openalex.org/works/https://doi.org/10.1177/02762374241303266 | 200 | 14096 | `22b5ae017ccf` | OpenAlex 记录：Mykoniatis/Smith/Drake 2024 摘要（n=91；术语+定义纯列，drawing/paraphrasing/writing 三组无差异；绘画能力/工作记忆/熟悉度预测回忆） |
+| T8 | https://api.openalex.org/works/https://doi.org/10.1177/1747021819869188 | 200 | 16873 | `fc705b522d07` | OpenAlex 记录：Meade/Klein/Fernandes 2020 摘要（画图提高 hits，也提高 DRM 关键诱饵 false alarm；vs 列特征 FA 更低） |
+| T9 | https://api.openalex.org/works/https://doi.org/10.1016/j.cognition.2019.04.024 | 200 | 19322 | `6f0040dbe67e` | OpenAlex 题录（无摘要；作者/期刊/年份核验，不作独立统计源） |
+| M4 | https://devpsy.bnu.edu.cn/CN/10.16187/j.cnki.issn1001-4918.2024.01.04 | 200 | 78632 | `d7d9c1234ff4` | 谢和平等 2024《心理发展与教育》40(1):29–43：65 文献/110 效应量/7,921 人，总体 d=0.65；老年、简单词、有训练、手指屏绘的调节证据 |
+| T13 | https://raw.githubusercontent.com/mhwen/ResearchProject2020/master/README.md | 200 | 339 | `85c282aef50c` | `mhwen/ResearchProject2020` README（339B）：复现 Experiment 1A，链接见 LinkedIn/ResearchGate；非成熟教学/评测实现 |
+| T17 | https://github.com/mhwen/ResearchProject2020 | 200 | 215361 | `8fb3d9861c66` | GitHub 页面 `mhwen/ResearchProject2020`（补充仓库存在性/元数据） |
+| T19 | https://api.crossref.org/works/10.1080/17470218.2015.1094494 | 200 | 11408 | `60587a07ca2e` | Crossref 元数据：DOI 10.1080/17470218.2015.1094494（作者/卷期/页） |
+| T20 | https://api.semanticscholar.org/graph/v1/paper/DOI:10.1177/02762374241303266?fields=title,abstract,year,authors,venue,externalIds | 200 | 1852 | `2ec94a67bb7f` | Semantic Scholar 摘要：Mykoniatis 等 2024（与 T7 交叉核验） |
+| T21 | https://api.semanticscholar.org/graph/v1/paper/DOI:10.1080/17470218.2015.1094494?fields=title,abstract,year,authors,venue,externalIds | 200 | 2433 | `94658129fc16` | Semantic Scholar 摘要：Wammes 等 2016（与 T6/T19 交叉核验） |
+
+### GitHub 找同类（Search API 9 条）
+
+| 模块 | 查询 | 结果 | HTTP | 字节 | SHA1-12 |
+|---|---|---|---:|---:|---|
+| EI | `microreboot` | total 0；无同题仓 | 200 | 55 | `119407a3b745` |
+| EI | `recovery-oriented computing` | total 0 | 200 | 55 | `119407a3b745` |
+| EI | `recovery oriented computing` | total 0 | 200 | 55 | `119407a3b745` |
+| RI | `after-action review` | total 76；top `coopersimson96/aar-loop`★129 MIT、`OCAP2/OCAP`★70、`Ultra-Smashed/reflexion-skill`★10 MIT、`OCAP2/web`★7 | 200 | 56197 | `50f065184151` |
+| RI | `after action review` | total 181；噪声大（FTC SDK 等），不用于选仓 | 200 | 594481 | `ed59dc9385ae` |
+| RI | `after action review facilitation` | total 27；噪声大 | 200 | 530002 | `20096c910675` |
+| MI | `drawing effect memory` | total 1；`mhwen/ResearchProject2020`★0 | 200 | 5438 | `02fa67148656` |
+| MI | `drawing memory recall` | total 2；`mhwen/ResearchProject2020`★0 + 无关仓 | 200 | 17488 | `c4ef9d9f64fe` |
+| MI | `sketch memory psychology` | total 0 | 200 | 55 | `119407a3b745` |
+
+| repo | URL | HTTP | 字节 | SHA1-12 | 结果 |
+|---|---|---:|---:|---|---|
+| coopersimson96/aar-loop | https://api.github.com/repos/coopersimson96/aar-loop | 403 | 280 | `82b7f9c2f629` | GitHub core API 403 限流，未采信；改用 HTML/raw README |
+| Ultra-Smashed/reflexion-skill | https://api.github.com/repos/Ultra-Smashed/reflexion-skill | 403 | 280 | `76042c1809b0` | GitHub core API 403 限流，未采信；改用 HTML/raw README |
+| mhwen/ResearchProject2020 | https://api.github.com/repos/mhwen/ResearchProject2020 | 403 | 280 | `f618c6963faf` | GitHub core API 403 限流，未采信；改用 HTML/raw README |
+
+**GitHub 检索结论**：
+- EI：`microreboot` / `recovery-oriented computing` / `recovery oriented computing` 三个查询均 **0 仓**（GitHub Search 200，55B）；无成熟微重启/ROC 实现仓，不能把“无代码仓”当作无理论依据（以 OSDI/IEEE/UCB 一手为准）。
+- RI：`after-action review` 76 仓，top `coopersimson96/aar-loop`（★129，MIT）、`OCAP2/OCAP`（★70）、`Ultra-Smashed/reflexion-skill`（★10，MIT）；`after action review` 181 仓但混入 FTC SDK 等噪声；`after action review facilitation` 27 仓多为无关仓。AI 落地参考只作同类实现，不作疗效证据。
+- MI：`drawing effect memory` 1 仓、`drawing memory recall` 2 仓（均为 `mhwen/ResearchProject2020`★0，README 仅 339B 复现 Experiment 1A）；`sketch memory psychology` 0 仓；无成熟教学/评测实现。
+- 限流：repo API 3 次全部 403（GitHub core rate limit，未重试）；改用 T15/T16/T17 HTML 页面与 T11/T12/T13 raw README，均 200。
+
+## 三、深挖来源与核验（关键数值/机制）
+
+### EI · Microreboot 与 ROC（r1646A）
+- **ROC 口径（E4/E5）**：可用性 `A = MTTF / (MTTF + MTTR)`；当 `MTTR→0`，可用性逼近 100%。ROC 的六项技术：①恢复实验 ②在线诊断辅助 ③分区 ④可逆/撤销 ⑤纵深防御 ⑥冗余+fail-fast。核心不是“永不失败”，而是让失败后恢复便宜、正确、可测。
+- **microreboot 定义（E1/E5）**：把进程恢复与数据恢复分离；重启细粒度组件，数据在 crash-safe transactional store。前提是 well-isolated/stateless components、少依赖、状态外置、外部资源经平台统一回收；否则共享非原子状态或资源泄漏会导致恢复后不一致。
+- **性能数值（E1/E2/E3/E5）**：500 并发客户端持续负载、10 次/组件平均：单 EJB 恢复 411–601 ms；整个应用 7,699 ms；JVM/JBoss 进程重启 19,083 ms。8 节点 10 分钟压测：JVM 重启 2,280 失败请求 vs 微重启 162（不 failover 平均 78）；换算六西格玛可用性，JVM 重启容许约 23 次/年 vs 微重启约 683 次/年。三层应用端到端：失败用户请求 −65%、感知停机 −78%。稳态吞吐损失 `<1%`（E2）；会话状态外置到专用 crash-safe store 使吞吐降 `<2%`、延迟增量人不可感知（E5）。
+- **恢复策略**：先微重启再升级到 JVM/节点/集群 failover；调用级透明重试+幂等可隐藏短暂失败（代价是延迟略增）；恢复机制必须自身可测，误报可接受因为微重启机会成本低（“When in doubt, microreboot”）。
+- **限制（E1/E5）**：JVM/应用服务器/OS/硬件故障修不了；跨组件共享状态、非原子更新、绕过平台的外部资源是危险区；长流程需 microcheckpoint；组件依赖多会扩大恢复组。不能用于数据损坏/确定性 bug/安全漏洞。
+- **本地落盘**：`engineering/ei-reliability` v3.98.0（500 行，≤500），新 reference 53 行，KB 路由 1 条，module-memory +3 条。
+
+### RI · 行动后复盘 AAR（r1646B）
+- **四问与时间（R5/R4）**：What did we set out to do? → What actually happened? → Why did it happen? → What are we going to do next time?（或 sustain/improve）；美陆军时间预算 25%/25%/50%；参与者应发言约 75%；主持人不主导；无责、no report cards、no reprisals。
+- **形式/时长（R4/R3）**：正式组织/分部级 ≥4 小时，团队/办公室约 2 小时，非正式可短至 15 分钟但不可 rushed；应在事件后 1–2 周内（条件允许立即做）；可 hot wash 到完整报告；正式 AAR 设 facilitator、timekeeper、notetaker；ground rules 与 action plan（owner/时限）。
+- **效果证据（T4/T5）**：Keiser & Arthur 2021 元分析 61 研究/107 个 d（915 团队+3,499 个体），总体 d=0.79；对齐个体/团队目标与客观绩效回放媒介是关键；自引导+团队对齐、自引导+客观媒介条件最优；军事情境高结构更优，医疗高/低结构化相当。Tannenbaum & Cerasoli 2013 元分析 46 样本/N=2,136，debrief d=.67（约 25% 改善），团队/个人、模拟/真实、医疗/非医疗效应相近。
+- **真实 AAR 元分析（R3）**：NPF 检查 1999–2017 年 20 份 AAR（1 国际+19 国内），约 700 条 findings/recommendations/lessons learned/promising practices，归入 13 主题；从 planning/leadership/training/command & control 到 internal/external comms/officer safety/wellness/community relations。指南 8 步（Scope→Lead/team→Collect→Analyze→Findings→Recs→Report→Implement）。
+- **AI/软件同类（T11/T12/T15/T16）**：`aar-loop` 把四问用于 AI 会话收尾，修技能/规则、写 LESSONS.md、需批准；`reflexion-skill` 有四问、重复检测 40%/70% 阈值与 notiert/vorgeschlagen/angewendet 状态。两者为同类实现，不提高实证等级。
+- **边界**：不替代重大事故 RCA/责任调查；缺心理安全、领导垄断或无可验证 action item 会退化为仪式；高结构不是医疗情境的必然优势；效果 d 值为跨结果合并，不等于每个任务都提升。
+- **本地落盘**：`meta/ri-retrospective` v2.72.0（499 行，≤500），新 reference 56 行，KB 路由 1 条，module-memory +3 条。
+
+### MI · 生成绘图效应 Drawing Effect（r1646C）
+- **经典证据（T6/T19/T21）**：Wammes/Meade/Fernandes 2016 QJEP 69(9):1752–1776，7 个自由回忆实验：画 > 写；深加工、视觉意象、图片优势均不能解释；限时/长列表、被试间纯列仍有效；机制指向语义/视觉/运动整合。
+- **机制与策略比较（M2）**：40 秒/试次为经典；缩短至 4 秒仍有效；画 > 书写/视觉想象/看图片/逐条列语义特征/描摹；转述定义可与画图相当；绘画天赋不是门槛；初始机制主张 elaborative + motoric + pictorial 三成分整合。
+- **元分析（M4）**：65 条文献/110 个独立效果量/7,921 人；总体 d=0.65；老年人>其他年龄；简单词>复杂文本；有训练/支持>最少指导；手指屏绘>笔/鼠标；边界条件为年龄、言语材料、绘图指导、绘图方式。
+- **反例与代价（T7/T8）**：T7（n=91，2024）用术语+定义、纯列表随机比较 drawing / paraphrasing / writing，三组无差异，绘画能力/工作记忆/熟悉度预测回忆；T8（DRM）画图相对书写/想象提高 hits，也提高关键诱饵 false alarm；相对逐条列对象特征，画图反而降低 FA。
+- **GH 同类（T13/T17）**：`mhwen/ResearchProject2020`★0 仅复现 Experiment 1A；无可复用教学/评测仓。
+- **落地边界**：简单离散词/短概念最稳；复杂文本、纯列表、长时量、低熟悉度勿盲信；若用画图，让学习者自己生成并同时测延迟回忆 + 再认辨别（hits/FA 分报）；不要把人类记忆效应外推成 AI 权重机制。
+- **本地落盘**：`meta/mi-memory` v1.20.0（499 行，≤500），新 reference 45 行，KB 路由 1 条，module-memory +3 条。
+
+## 四、本轮独点（每模块 1 个真独点 + 3 个可用判据要点）
+
+- **EI r1646A｜Microreboot 与 Recovery-Oriented Computing（ROC）**：把故障视作常态，以 `MTTR` 而非只涨 `MTTF` 为优化口径；六技术=恢复实验/在线诊断/分区/可逆撤销/纵深防御/冗余+fail-fast；microreboot 将进程恢复与数据恢复分离，在隔离、无状态、状态外置到 crash-safe 事务存储的组件上做细粒度微重启；OSDI 2004：EJB 411–601 ms vs 全应用 7,699 ms vs JVM/JBoss 19,083 ms；端到端失败请求 −65%、感知停机 −78%。**边界**：下层故障、跨组件非原子共享状态、长流程不可靠微重启解决。**提升层**：工作流/可复用 Skill。**触发词**：`microreboot`、`recovery-oriented computing`、`ROC`、`MTTR`、`microrejuvenation`、`component restart`、`recovery experiments`、`fail-fast`。
+- **RI r1646B｜行动后复盘 After-Action Review（AAR）**：标准四问+25/25/50 时间预算+参与者约 75% 发言+无责规则；Keiser & Arthur 2021 元分析 61 研究/107 d（915 团队+3,499 人）总体 d=0.79；Tannenbaum & Cerasoli 2013（46 样本/N=2,136）d=.67；20 份真实 AAR 约 700 条发现；效果受目标对齐、客观绩效回放、 facilitation 与情境调节（军事高结构更优、医疗高低相当）。**边界**：不替代重大事故 RCA；无心理安全/无行动闭环即仪式。**提升层**：工作流/可复用 Skill。**触发词**：`after-action review`、`AAR`、`行动后复盘`、`AAR 4 questions`、`sustain/improve`、`no report cards`、`debrief`、`行动闭环`。
+- **MI r1646C｜生成绘图效应 Drawing Effect**：把待记词/概念自己画出来优于书写/想象/看图片/列语义特征/描摹；Wammes 2016 七实验排除深加工、视觉意象、图片优势；元分析 65 文献/110 效应量/7,921 人总体 d=0.65；调节：老年>其他、简单词>复杂文本、训练支持>最少指导、手指屏绘>笔/鼠标；反例 T7 复杂定义纯列表三组无差异，代价 T8 提高 hits 也提高 DRM 关键诱饵假报。**边界**：复杂文本/纯列/低熟悉度勿盲信；验收看延迟回忆与再认辨别。**提升层**：工作流/可复用 Skill。**触发词**：`drawing effect`、`drawing-to-learn`、`生成绘图`、`绘图效应`、`画图记忆`、`draw vs write`、`paraphrase`、`DRM`、`false alarm`。
+
+## 五、落盘清单（精确本轮回改）
+
+| 文件 | 变更 |
+|---|---|
+| `engineering/ei-reliability/references/r1646A_微重启与恢复导向计算ROC.md` | 新增（53 行，AFSS v1.0；6 个一手来源 + 元数据/GH 检索） |
+| `engineering/ei-reliability/SKILL.md` | v3.97.0 → v3.98.0；尾部追加路由+3 独点+来源行；500 行（≤500） |
+| `engineering/ei-reliability/references/knowledge-base.md` | 追加 1 条 KB 路由 |
+| `module-memory/EI/MEMORY.md` | 追加 3 条独点行（194 行） |
+| `meta/ri-retrospective/references/r1646B_行动后复盘AAR.md` | 新增（56 行，AFSS v1.0；8 个一手来源 + 元数据/GH 检索） |
+| `meta/ri-retrospective/SKILL.md` | v2.71.0 → v2.72.0；尾部追加路由+3 独点+来源行；499 行（≤500） |
+| `meta/ri-retrospective/references/knowledge-base.md` | 追加 1 条 KB 路由 |
+| `module-memory/RI/MEMORY.md` | 追加 3 条独点行（308 行） |
+| `meta/mi-memory/references/r1646C_生成绘图效应DrawingEffect.md` | 新增（45 行，AFSS v1.0；6 个一手来源 + 元数据/GH 检索） |
+| `meta/mi-memory/SKILL.md` | v1.19.0 → v1.20.0；尾部追加路由+3 独点+来源行；499 行（≤500） |
+| `meta/mi-memory/references/knowledge-base.md` | 追加 1 条 KB 路由 |
+| `module-memory/MI/MEMORY.md` | 追加 3 条独点行（313 行） |
+| 根表 3 张（`module-memory/00_技能分类总表.md`、`00_总目录_所有AI入口.md`、`00_做前预读_共学三方纪律.md`） | 由 `module_classify.py --fix` + `verify_skill_index.py --fix` 同步版本/索引 |
+
+## 六、收尾机检（三项缺一不许 commit）
+
+- `python3 _tools/skill_gap_audit.py`：**exit 0**，126 个 SKILL.md，硬缺口 0，软告警 0；通过 frontmatter / name / description / 本地引用 / 重复标题 / KB 同步。
+- `python3 _tools/module_classify.py --check`：**exit 0**，十三模块分类一致，13 模块主标签 126 个 / 全库 126 个 SKILL.md。
+- `python3 _tools/verify_skill_index.py`：**exit 0**，磁盘 126 技能，§3/§4/附录C 各 126 条，版本不符 0、差异 0；集合/版本/三表互账/8 类归档/description/旧路径全部 [OK]。
+- 附加：`python3 _tools/two_layer_audit.py` 与 `--staged`、`git diff --cached --check` 在 commit 前执行并记入交接记录。
+
+## 七、失败/弃用记录（25 条网页/PDF 失败/弃用，另 3 条 repo API 403 见 §二；不含已采用 40 条）
+
+| ID | URL | HTTP | 字节 | SHA1-12 | 处置 |
+|---|---|---:|---:|---|---|
+| E8 | https://www.usenix.org/conference/osdi-04/microreboot-technique-cheap-recovery | 404 | 16398 | `676578a41c4e` | 404（会议详情页；用 E1 PDF） |
+| R2 | https://www.publichealthontario.ca/-/media/documents/a/2023/aar-after-action-reporting.pdf?rev=7f74d20fa5a54aab9e7e7b49e1698c12 | 404 | 112218 | `a96148948b27` | 404 |
+| R6 | https://knowledge.wharton.upenn.edu/article/after-action-reviews-how-to-learn-from-experience/ | 403 | 425 | `91ded0939af1` | 403 Wharton |
+| R7 | https://nap.nationalacademies.org/read/10235/chapter/9 | 403 | 409 | `01ed6eb46b2c` | 403 National Academies |
+| R8 | https://www.cambridge.org/core/journals/disaster-medicine-and-public-health-preparedness/article/enhancing-reporting-of-afteraction-reviews-aar-in-healthcare-literature-review-and-methodology-appraisal/7284F69667022B16E2AB829E74D8B9D4 | 500 | 637922 | `61cbc763a972` | 500 Cambridge |
+| R9 | http://www.shturl.cc/9f77b12657e7dcef5bb668a9e64d4ad4 | 000 | 0 | `-` | 000 网络失败 |
+| R10 | https://journals.sagepub.com/doi/abs/10.1177/0018720812448394 | 503 | 91 | `24b9a495b95c` | 503 SAGE |
+| R12 | https://dynamic-positioning.com/wp-content/uploads/2025/12/Design-and-Operations-Milne-paper.pdf | 503 | 95 | `93142bb03de5` | 503 |
+| M3 | https://researchnow.flinders.edu.au/files/140292791/Maddox_Drawing_P2024_2_.pdf | 403 | 5477 | `06ff9fc88f62` | 403 Flinders |
+| M5 | https://www.ondersteunendtekenen.nl/wp-content/uploads/2021/04/Artikel-4.-Onthouden-door-tekenen.pdf | 000 | 0 | `-` | 000 网络失败 |
+| M6 | http://www.shturl.cc/958c83c38dc5b6d4b3738b39029e18c2 | 000 | 0 | `-` | 000 网络失败 |
+| M7 | https://journals.sagepub.com/doi/10.1080/17470218.2015.1094494 | 503 | 91 | `24b9a495b95c` | 503 SAGE |
+| M8 | https://www.tandfonline.com/doi/full/10.1080/17470218.2015.1094494 | 403 | 5376 | `d26b5d6f9124` | 403 Taylor & Francis |
+| M9 | https://journals.sagepub.com/doi/abs/10.1177/02762374241303266 | 503 | 91 | `24b9a495b95c` | 503 SAGE |
+| M10 | https://www.semanticscholar.org/paper/Drawing-improves-memory%3A-The-importance-of-encoding-Wammes-Jonker/41f79e309fe4fa8fbb3783c90dd0588a45860471 | 202 | 0 | `da39a3ee5e6b` | 202 0B（S2 页面壳） |
+| M12 | https://journals.sagepub.com/doi/abs/10.1177/1747021819869188 | 503 | 91 | `24b9a495b95c` | 503 SAGE |
+| T1 | https://www.acq.osd.mil/dpap/ccap/cc/jcchb/Files/Topical/After_Action_Report/resources/tc25-20.pdf | 000 | 0 | `-` | 000（DoD TC25-20 PDF） |
+| T2 | https://www.who.int/publications/i/item/9789241516351 | 404 | 181759 | `3e4b8da50c8e` | 404 WHO 页 |
+| T14 | https://raw.githubusercontent.com/mhwen/ResearchProject2020/main/README.md | 404 | 14 | `78fb38f212fa` | 404 main 分支 README（改用 master T13） |
+| E7 | https://inst.eecs.berkeley.edu/~cs61c/fa05/lectures/13.02/L24-dp-ROC.pdf | 200 | 23352 | `cdd32274d5a9` | 200 但为登录跳转 HTML，非论文正文 |
+| R1 | https://iris.who.int/bitstream/handle/10665/331432/WHO-WHE-CPI-2019.9-eng.pdf?isAllowed=y&sequence=1 | 200 | 755 | `eb3ea1e479c4` | 200 但仅 755B DSpace 应用壳 |
+| T3 | https://iris.who.int/bitstream/handle/10665/331432/WHO-WHE-CPI-2019.9-eng.pdf | 200 | 755 | `eb3ea1e479c4` | 200 但仅 755B DSpace 应用壳 |
+| T10 | https://api.openalex.org/works/https://doi.org/10.1037/xlm0000475 | 200 | 22860 | `35a2685c1b9a` | 200 但抓到另一篇论文（xlm0000475，语义工作记忆），不是 drawing 论文 |
+| M1 | https://uwspace.uwaterloo.ca/bitstream/handle/10012/12114/Wammes_Jeff.pdf | 200 | 7674 | `aec12386aa30` | 200 但为 UWaterloo 机器人验证页 |
+| M11 | https://www.hsredesign.org/wp-content/uploads/2019/04/Impact-of-drawing-on-memory.pdf | 200 | 772506 | `573efdc5683d` | 200 但为 M2 同文镜像重复 |
+
+- 主要替代：BMC/Sage/Cloudflare/Wiley/OUP/WHO 等 403/503/404 未硬撞，改用 arXiv/OSDI/UCB/EPFL/Wisconsin/ERIC/COPS 等可达版本与 OpenAlex/Crossref/S2 摘要；E7 UI claim 重定向为登录页、M1 为机器人墙、M11 为 M2 同文镜像、R1/T3 为 DSpace 空壳、T10 为错误 DOI 论文，均弃用未采信。
+- 未重试原则：对 403/503 只做有限替代；GitHub core API 403 后不重试；Google/GitHub Search 结果异常噪声未拿来选仓。
+
+## 八、待办与交接
+
+- 本轮提交后 `git push origin main` 只试 1 次；云端无 GitHub 写凭证预期失败即停，不强推、不重试。
+- 生成 `~/Doubao/chats/auto-learn/r1646.patch`（`git format-patch -1 --stdout`）与 `r1646_record.md`（commit 元信息、改动清单、留痕全文、patch 输出），在本机实例/WB 并入。
diff --git a/meta/mi-memory/SKILL.md b/meta/mi-memory/SKILL.md
index a0cb918..ac7c553 100644
--- a/meta/mi-memory/SKILL.md
+++ b/meta/mi-memory/SKILL.md
@@ -1,7 +1,7 @@
 ---
 name: mi-memory
 description: 治理长期记忆（MEMORY.md 与模块记忆）的分层、容量、检索权衡、隐私不入、按来源级联删除与评测。适用：写入/整理/检索/清理长期记忆，处理记错了或记忆膨胀。不适用：跨代理日常收发交接（转 agent-guild）或技能去重（转 knowledge-governance）。
-version: 1.19.0
+version: 1.20.0
 module: MI
 modules: MI,AI
 ---
@@ -468,15 +468,10 @@ modules: MI,AI
 ## 正文下沉 r1569A（见 `references/r1569A_位置记忆术.md` 与 `references/kb/009.md`，零丢失）
 
 ## 正文下沉 r1582B（见 `references/r1582B_情节未来思考.md` 与 `references/kb/010.md`，零丢失）
-
 ## r1595C · 语义启动（MI · 2026-12-23 实拉；正文已下沉 `references/r1595C_语义启动.md`，零丢失，本行仅留路由）
-
 ## 正文下沉 r1619C（见 `references/r1619C_既视感.md` 与 `references/kb/010.md`，零丢失）
-
 ## r1622C · 谷歌效应 Google effect（正文见 `kb/010.md`；零丢失，保留路由不掉链）
-
 ## r1624C · 协作抑制 Collaborative Inhibition：协作回忆高于任何个人却低于同等人数的名义组并集（正文见 `references/r1624C_协作抑制.md`；零丢失，保留路由不掉链）
-
 ## r1626C · 过度矫正效应 Hypercorrection：高置信错误经反馈后反而更易被改正（正文见 `references/r1626C_过度矫正效应.md`；零丢失，保留路由不掉链）
 ## r1633C · 回忆高峰 Reminiscence Bump（正文见 `references/r1633C_回忆高峰ReminiscenceBump.md`；零丢失，保留路由不掉链）
 
@@ -497,3 +492,8 @@ modules: MI,AI
 - 独点2：Maniscalco & Lau 2012 的 27 人空间 2IFC：平均 d′=1.78、meta-d′=1.37（t(26)=3.0, p=.006）、平均 M-ratio=.77、d′–meta-d′ r=.68；HMeta-d（MATLAB/JAGS，须 JAGS 3.4.0）已 deprecated；推荐 hmetad（R/brms/Stan，多层+试次级+response-specific+meta-Δ，M-ratio 默认 log link 保证非负）；Python 用 metadpy（MLE+PyMC NUTS）；注意模型可辨识性/收敛诊断警告。
 - 独点3：判据＝必须试次级正确性+至少 2–3 级信心；先报 d′/c 再报 meta-d′/M-ratio（附区间），d′≈0 时不拿比值做组统计；小样本用层级贝叶斯并查 Rhat/ESS；反模式＝拿平均信心或一次自评当元认知、忽略 bias、把 meta-d′ 当意识真值；AI 记忆评测分开验收“记得”与“知道自己记得”，M-ratio 低时加检索/核验而非堆 prompt。
 - 来源标注（2026-12-27）：https://www.columbia.edu/~bsm2105/type2sdt/metad.pdf；https://www.frontiersin.org/articles/10.3389/fnhum.2014.00443/full；https://metacoglab.github.io/hmetad_tutorial/index.pdf；https://github.com/metacoglab/hmetad；https://github.com/embodied-computation-group/metadpy ｜ 判重双键 `metacognitive efficiency`/`HMeta-d` 均 0 命中；提升层：工具/工作流/可复用 Skill；触发词：meta-d′、M-ratio、M-diff、metacognitive efficiency、元认知效率、type-2 ROC、HMeta-d、hmetad、metadpy、meta-Δ。
+## r1646C · 生成绘图效应 Drawing Effect：自己画图促自由回忆，简单词稳、复杂文本有反例（MI · 2026-12-27 实拉，6 站一手 + GitHub 同类；全文 `references/r1646C_生成绘图效应DrawingEffect.md`）
+- 独点1：drawing effect=把待记词/概念自己画出来优于书写/想象/看图片/列语义特征/描摹；Wammes 2016 七实验排除深加工、视觉意象、图片优势，限时/长列表仍有效（M2：短至 4s 也有效）；机制=语义/视觉/运动多成分整合；转述在定义材料上可与画图相当。
+- 独点2：M4 元分析 65 文献/110 效应量/7,921 人，总体 d=0.65；老年人>其他、简单词>复杂文本、有训练>最少指导、手指屏绘>笔/鼠标；反例 T7（n=91，术语+定义纯列，画/转述/书写三组无差异）；代价 T8：画图提高 hits 也提高 DRM 关键诱饵假报（vs 列特征假报更低）。
+- 独点3：判据＝离散词/短概念用 4–60s 自画草图（不评画技、不拿看现成图替代），复杂文本以转述/讲解为主；验收同时看延迟自由回忆与再认辨别（hits 与 false alarm 分报）；反模式＝宣布无条件 drawing effect、只测即时记忆、把人类效应直接套到 AI 权重。
+- 来源标注（2026-12-27）：https://api.openalex.org/works/https://doi.org/10.1080/17470218.2015.1094494；https://dcir.org/wp-content/uploads/2021/03/1-Fernandes-et-al-2018.pdf；https://devpsy.bnu.edu.cn/CN/10.16187/j.cnki.issn1001-4918.2024.01.04；https://api.openalex.org/works/https://doi.org/10.1177/1747021819869188 ｜ 判重双键 `drawing effect`/`绘图效应` 0 命中；提升层：工作流/可复用 Skill；触发词：drawing effect、drawing-to-learn、生成绘图、生成绘图效应、绘图效应、画图记忆、draw vs write、paraphrase、DRM、false alarm、Wammes。
diff --git a/meta/mi-memory/references/knowledge-base.md b/meta/mi-memory/references/knowledge-base.md
index b396881..8547dbf 100644
--- a/meta/mi-memory/references/knowledge-base.md
+++ b/meta/mi-memory/references/knowledge-base.md
@@ -32,3 +32,5 @@ SKILL.md 的 `## rNNN 下沉条目` 索引指向本文件的 `## §rNNN` 小节
 
 ## r1642C · 动作记忆效应 Enactment Effect（正文见 `references/r1642C_动作记忆效应EnactmentEffect.md`；零丢失，保留路由不掉链）
 ## r1644C · meta-d′ 元认知效率：type-2 ROC 剥离任务表现，M-ratio=meta-d′/d′（正文见 `references/r1644C_meta-d元认知效率M-ratio.md`；零丢失，保留路由不掉链）
+
+## r1646C · 生成绘图效应 Drawing Effect（正文见 `references/r1646C_生成绘图效应DrawingEffect.md`；零丢失，保留路由不掉链）
diff --git "a/meta/mi-memory/references/r1646C_\347\224\237\346\210\220\347\273\230\345\233\276\346\225\210\345\272\224DrawingEffect.md" "b/meta/mi-memory/references/r1646C_\347\224\237\346\210\220\347\273\230\345\233\276\346\225\210\345\272\224DrawingEffect.md"
new file mode 100644
index 0000000..0a67478
--- /dev/null
+++ "b/meta/mi-memory/references/r1646C_\347\224\237\346\210\220\347\273\230\345\233\276\346\225\210\345\272\224DrawingEffect.md"
@@ -0,0 +1,45 @@
+# r1646C · 生成绘图效应 Drawing Effect：自己画图促进自由回忆，但受材料与设计边界约束（MI · 2026-12-27 实拉）
+
+> 定位：drawing effect（生成绘图效应/绘画效应）指把待记词/概念**自己画出来**（比书写、想象、看现成图片）更能促进后续记忆，尤其是自由回忆；它是一种多成分生成编码策略，不是“图像更直观”的同义语（T6；M2）。
+> 相邻分工：§r1642C 动作记忆效应（enactment effect）管“做动作 vs 看/读”，本条管“画图 vs 写/想象/看图片”；§r1535C PDP、§r1626C 过度矫正、§r1595C 语义启动分别管加工分离、错误反馈与启动，不混算。
+
+## 一、定义与机制
+
+- **经典范式（T6）**：7 个自由回忆实验，被试对词表逐词“画出来”或“写出来”，画过的词回忆优于写过的词；效应在降低编码时间、加长词表后仍成立，也在被试间纯词表（pure list）设计中显著，不能用“区分性（distinctiveness）”或深加工/视觉表象/图片优势单独解释。
+- **多成分机制（M2）**：生成绘图同时调动**语义加工 + 视觉表征 + 运动编码**；与书写相比，关键不是美观或绘画天赋；后续成分实验（描摹/盲画等，M2 引 T9）提示动作编码是形成整合痕迹的必要成分之一。绘画要求把意义转成具体可画形式，形成可提取的视觉/语境痕迹。
+- **对比策略（M2）**：画图 > 书写、画图 > 视觉想象、画图 > 看现成图片、画图 > 逐条列语义特征；描摹（tracing）没有带来同样收益；“给定义做转述（paraphrase）”在概念定义任务上可与画图相当。
+- **时间与能力（M2）**：最初多为每项 40 秒；缩短至 **4 秒**仍见收益（但不能无限制缩短）；绘画能力不是门槛；单词项、名词/动词/形容词均可用，甚至生造词也有；材料越不熟悉/越具体，越容易画。
+- **元分析（M4）**：65 条文献/110 个独立效应量/7,921 人；整体 **d = 0.65**（中到大的正向效应）；调节因素：**老年人 > 其他年龄**、**简单词记忆 > 复杂文本**、**有绘画训练/指导 > 最少指导**、**触屏指绘 > 笔绘/鼠标绘**；研究者倾向用多成分模型解释。
+
+## 二、代价与边界：主效应不等于万能
+
+- **错误记忆代价（T8）**：DRM 范式下画图比书写、心理想象提高 hits，也提高对**关键诱饵（critical lures）**的 false alarm；相比逐条列对象特征，画图的 FA 更低；机制是更丰富的视觉语境回忆，副作用是更容易把语义相关但未出现的内容当见过。
+- **纯词表/复杂定义的反例（T7）**：2024 年随机对照 n=91，用科学术语+定义比较 drawing / paraphrasing / writing，纯词表被试间设计**三组无显著差异**；真正预测回忆的是绘画能力、工作记忆与材料熟悉度；作者提醒不能把“drawing effect”当成对复杂文本无条件成立。
+- **与 T6 的关系（T6 vs T7）**：T6 的纯词表证据是**单词**且 7 个实验；T7 是**术语+定义**的复杂材料；因此边界是“简单离散词/混合词表最稳；复杂文本、纯词表、长时量、低熟悉度需谨慎，转述可打平”。
+- **个体与材料调节**：M4 显示年龄、材料复杂度、训练指导、绘制设备都显著调节；低工作记忆/不熟悉材料者可能更需要先理解再画；图画太复杂会占用编码资源（M2 提醒权衡）。
+- **不混淆的概念**：看图片/照片不等于生成绘图；描摹轮廓不等于自主生成；把内容用文字列出来不等于画图；在课堂上让学生“画一张漂亮图”也不等于本范式的快速示意草图。
+
+## 三、可用判据（学习/培训/内容设计）
+
+1. **先判材料**：离散词、术语、事实、短概念 → 可优先用“自己画一张 4–60 秒的示意图”；长篇文章、抽象理论、密集定义 → 以转述/讲解为首，画图作为理解检查而非唯一策略。
+2. **设计动作**：让学习者**生成**图画（可纸笔、触屏手指、简笔均可）；不要用看现成图替代生成；给 4 秒以上，必要时 40 秒；不评价画得好不好，强调把意义画出来。
+3. **混合而非纯列**：练习时混入画图与其他策略（交替/混合设计），不要用单一纯列表自评；复杂定义做“先画图后解释”或“转述 vs 画图”小试比较。
+4. **按人群调节**：老年学习者可更积极用画图；低先验知识者先给简要概念支架；工作记忆负担高时减少同时信息量；触屏手指绘画优于鼠标/笔控（M4，环境允许时）。
+5. **验收双指标**：自由回忆/延迟保持 + 再认辨别（hits 与 false alarm 分开报）；不能只看“记住了更多”而忽略把相关诱饵记成真；用延迟测验，不用当场满意度。
+6. **反模式**：把 drawing effect 当万能定律；只给学习者看图片；强迫写实绘画；对复杂文本纯词表盲信效果；只看 hits 不看 false alarm；把人类学习效应直接外推为“AI 画图即会记住”。
+
+## 四、来源（2026-12-27 实拉；本组选中 T6/M2/T8/M4/T7 及元数据）
+
+- T6 Wammes, Meade & Fernandes (2016). *The drawing effect: Evidence for reliable and robust memory benefits in free recall.* Quarterly Journal of Experimental Psychology 69(9):1752–1776（OpenAlex 21,876B，`9f9b8102e9bb`）：https://api.openalex.org/works/https://doi.org/10.1080/17470218.2015.1094494
+- M2 Fernandes, Wammes & Meade (2018). *The Surprisingly Powerful Influence of Drawing on Memory.* Current Directions in Psychological Science（PDF 772,506B，`5bb6f0b96623`）：https://dcir.org/wp-content/uploads/2021/03/1-Fernandes-et-al-2018.pdf
+- T8 Meade, Klein & Fernandes (2019/online 2020). *The benefit (and cost) of drawing as an encoding strategy.* Quarterly Journal of Experimental Psychology 73(2):199–210（OpenAlex 16,873B，`fc705b522d07`）：https://api.openalex.org/works/https://doi.org/10.1177/1747021819869188
+- M4 谢和平, 王燕青, 王福兴, 周宗奎, 邓素娥, 段朝辉（2024）. 《记忆的生成绘图效应及其边界条件：一项元分析》. 心理发展与教育 40(1):29–43（页面 78,632B，`d7d9c1234ff4`）：https://devpsy.bnu.edu.cn/CN/10.16187/j.cnki.issn1001-4918.2024.01.04
+- T7 Mykoniatis, Smith & Drake (2024). *The Drawing Effect: Does Drawing Really Enhance Recall Memory?* Empirical Studies of the Arts 43(2):968–990（OpenAlex 14,096B，`22b5ae017ccf`）：https://api.openalex.org/works/https://doi.org/10.1177/02762374241303266
+- 元数据核验：Crossref T19（11,408B，`60587a07ca2e`）https://api.crossref.org/works/10.1080/17470218.2015.1094494；Semantic Scholar T20/T21 摘要（1,852B/2,433B，`2ec94a67bb7f`/`94658129fc16`）；OpenAlex T9 *Drawing improves memory: The importance of multimodal encoding context*（19,322B，`6f0040dbe67e`，仅元数据，未作为独立统计源）。
+- GitHub 检索（2026-12-27）：`drawing effect memory`＝1 仓、`drawing memory recall`＝2 仓、`sketch memory psychology`＝0 仓；命中仅零散复现实验代码（如 `mhwen/ResearchProject2020`，README 339B，`85c282aef50c`），无成熟教学/评测实现。
+
+## 五、判重与落地
+
+- 写前全库（7,983 个文本文件；另扫近 3 日豆包 117 份/WB 10 份留痕）双键 `drawing effect`＝0、`绘图效应`＝0；旁查 `drawing-to-learn`＝0、`生成绘图`＝0、`Wammes`＝0；`绘图` 39 命中均为通用词，不构成该条。
+- **提升层**：工作流（学习/培训材料设计中的生成绘图任务）／可复用 Skill（记忆编码策略选择与验收）。
+- **触发词**：drawing effect、drawing-to-learn、生成绘图、生成绘图效应、绘图效应、画图记忆、draw vs write、paraphrase、视觉编码、运动编码、elaborative encoding、false alarm、DRM、Wammes、Fernandes。
diff --git a/meta/ri-retrospective/SKILL.md b/meta/ri-retrospective/SKILL.md
index 7b7b329..2055fe5 100644
--- a/meta/ri-retrospective/SKILL.md
+++ b/meta/ri-retrospective/SKILL.md
@@ -3,7 +3,7 @@ name: ri-retrospective
 description: 在任务完成或失败后做经验复盘：预期与实际对照、根因分析、跨事故聚合并提议规则/工作流改进（未授权不改核心）。适用：事后总结、教训沉淀或反复踩坑治理。不适用：正在报错的实时调试（转 wb-debug-loop）或技能库容量治理（转 knowledge-governance）。
 module: RI
 modules: RI,EI
-version: 2.71.0
+version: 2.72.0
 ---
 
 # RI · 经验复盘与持续改进（Reflection Intelligence）
@@ -467,13 +467,9 @@ Trio 三要素（事件/对象/变更代理）AND 门串成树，从最后正常
 ## §r1538B · Kelley 三维归因/共变模型（正文已下沉 `references/r1562B_down_r1538B.md`，零丢失）
 ## 正文下沉 r1560B（见 `references/knowledge-base.md` §r1560B，零丢失）
 ## 正文下沉 r1562B（见 `references/knowledge-base.md` §r1562B，零丢失）
-
 ## r1568A · 行动研究 Lewin（全文见 `references/r1568A_行动研究.md`；零丢失，保留路由不掉链）
-
 ## 正文下沉 r1581B（见 `references/r1581B_无责复盘.md` 与 `references/kb/002.md`，零丢失）
-
 ## 正文下沉 r1594C（见 `references/r1594C_后见之明偏差.md` 与 `references/kb/002.md`，零丢失）
-
 ## r1619B · 团队反思 Team Reflexivity（正文见 `kb/002.md`；零丢失，保留路由不掉链）
 
 ## r1622B · Why-Because Analysis (WBA)（正文见 `kb/002.md`；零丢失，保留路由不掉链）
@@ -491,9 +487,13 @@ Trio 三要素（事件/对象/变更代理）AND 门串成树，从最后正常
 - 独点2：证据边界＝Bowie 2008 综述 27 项研究：改善沟通/团队/认知且有情绪共鸣，但可靠性因缺稳健标准方法受质疑、对医疗质量影响证据严重不足（期望与证据「chasm」）；可作团队教育工具、不宜当严重/复杂安全事件可靠调查；191 份 SEA 中 286 提交 33% 判不合格，95.3% 有学习点但常非特异，80.1% 有行动，非医疗人员参与伤害事件改变更少（S10/S4）。
 - 独点3：判据＝30–60 分钟、定期+临时会议、全体临床/行政可提名、结构化 contributory factors/PAcE、报告至少含事件/因素/学习/行动/行动落实、下次会先复核上次 action、行动有编号+负责人+时限（Delphi 15 条，10/24=37.5% 完成）；反模式＝把 SEA 当严重事件唯一根因调查、医疗主导、只选负面事件、只报开会次数。
 - 来源标注（2026-12-27）：https://learn.nes.nhs.scot/66567；https://pmc.ncbi.nlm.nih.gov/articles/PMC12258299/；https://pmc.ncbi.nlm.nih.gov/articles/PMC2744665/；https://gmpcb.org.uk/general-practice/gp-excellence/resources/significant-event-audit-guidance-primary-care-teams/；https://gmpcb.org.uk/wp-content/uploads/RCGP-Report-and-Learn-Patient-Safety-Guide.pdf ｜ 判重双键 `significant event audit`/`重大事件审核` 0 命中；提升层：工作流/可复用 Skill；触发词：significant event audit、significant event analysis、SEA、learning event analysis、LEA、重大事件审核、重大事件分析、PAcE、contributory factors。
-
 ## r1644B · Howie 八步事后调查与 Etsy 引导式复盘：校准文档前置、问 how 不问 why（RI · 2026-12-27 实拉，8 站一手 + GitHub 同类；全文 `references/r1644B_Howie八步事后调查与Etsy引导式复盘.md`）
 - 独点1：Howie（Maguire/Jones/Huerta Granda，Jeli→PagerDuty）= `Assign→Identify→Analyze→Interview→Calibrate→Meet→Report→Distribute` 八步工具箱，可按严重度/成熟度裁剪；`Performance Improvement = Error Reduction + Insight Generation`；blame-aware 替代 blameless；会前把 calibration document（interim findings，含已审数据/访谈对象/初步主题）发给参与者校正；会中只优先讨论 2–5 个主题（正文可 20 页）；action items meeting 与 learning review 分离，先学习再定行动；基础标签仅 `narrative` / `participant follow-up`。
 - 独点2：Allspaw《The Infinite Hows》四步访谈＝先请故事且不先回放记录“刷新记忆”→复述确认→标关键节点→逐节点重建当事人当时所见/预期/选项/求助；Etsy 指南＝中立外部 facilitator + co-facilitator + note-taker、邀请时间线上所有人、时间线由最接近事件者建、开场声明 HOW not WHY、追求 descriptions 非 explanations；成功指标＝至少 1 人学到一件会改变未来工作的事 + 至少一半参与者愿再参加。
 - 独点3：判据＝单一可核实机制用 §r831B 5 Whys，多主体/信息不全/重复事件用 Howie+Etsy；小事件可合并访谈/校准/会议但保留会前时间线+邀请全员+开场规则+2–5 主题+行动分账；反模式＝blame-aware 只当口号、会上拿日志突袭、让修复项占满学习会、缺 note-taker；AI 任务按调用时间线重建关键节点并分账学习/修复。
 - 来源标注（2026-12-27）：https://www.kitchensoap.com/2014/11/14/the-infinite-hows-or-the-dangers-of-the-five-whys/；https://uploads-ssl.webflow.com/62b736053d21d0538c6fbcaf/62d45a62fc49d729baf5fa51_Howie-the-Post-Incident-Guide.pdf；https://www.jeli.io/howie/welcome；https://github.com/etsy/DebriefingFacilitationGuide ｜ 判重双键 `Howie guide`/`debriefing facilitation guide` 均 0 命中；提升层：工具/工作流/可复用 Skill；触发词：Howie、How we got here、Infinite Hows、Debriefing Facilitation Guide、Etsy 复盘、blame-aware、calibration document、2–5 themes、learning review、action items meeting、引导式复盘。
+## r1646B · 行动后复盘 AAR：四问 + 25/25/50 时间分配；结构化与对齐才转化为绩效（RI · 2026-12-27 实拉，8 站一手 + GitHub 同类；全文 `references/r1646B_行动后复盘AAR.md`）
+- 独点1：AAR 标准四问＝预期/实际/差异原因/下次怎么办；美陆军口径：前两问 25%、第三问 25%、最后一问 50%；参与者说话约 75%，无责（no report cards/no reprisals）、主持人不主导；正式组织级 ≥4h、团队约 2h、非正式可短至 15 min，但应在 1–2 周内且不可草率。
+- 独点2：证据：Keiser & Arthur 2021 元分析 61 研究/107 d（915 团队+3,499 人）总体 d=0.79，对齐目标与客观绩效回放是关键；Tannenbaum & Cerasoli 2013（46 样本/N=2,136）d=.67（约 25% 改善）；军事情境高结构更优，医疗高/低结构化相当；20 份真实 AAR 约 700 条发现、13 主题（NPF 2020）。
+- 独点3：判据＝先 25% 还原“预期 vs 实际”事实，再 25% 找差异，最后 50% 产 sustain/improve 行动项（owner+时限+验证）；会前发材料并先独立写下；主持人中立+计时/记录；AI 任务用日志/diff 当“实际”，不能拿模型自述；边界＝不替代重大事故 RCA，无心理安全/无行动闭环即退化为仪式。
+- 来源标注（2026-12-27）：https://portal.cops.usdoj.gov/resourcecenter/content.ashx/cops-w0878-pub.pdf；https://files.eric.ed.gov/fulltext/ED609070.pdf；https://z8m9c9k2.rocketcdn.me/wp-content/uploads/2010/03/U.S.-Army-AARs-Jan10.pdf；https://api.openalex.org/works/https://doi.org/10.1037/apl0000821；https://api.openalex.org/works/https://doi.org/10.1177/0018720812448394 ｜ 判重双键 `after-action review`/`AAR 4 questions` 0 命中；提升层：工作流/可复用 Skill；触发词：after-action review、AAR、行动后复盘、行动后回顾、AAR 4 questions、sustain/improve、no report cards、debrief、行动闭环。
diff --git a/meta/ri-retrospective/references/knowledge-base.md b/meta/ri-retrospective/references/knowledge-base.md
index 25bc445..7f630f3 100644
--- a/meta/ri-retrospective/references/knowledge-base.md
+++ b/meta/ri-retrospective/references/knowledge-base.md
@@ -26,3 +26,5 @@
 
 ## r1642B · 重大事件审核 SEA（正文见 `references/r1642B_重大事件审核SEA.md`；零丢失，保留路由不掉链）
 ## r1644B · Howie 八步事后调查与 Etsy 引导式复盘：校准文档前置、问 how 不问 why（正文见 `references/r1644B_Howie八步事后调查与Etsy引导式复盘.md`；零丢失，保留路由不掉链）
+
+## r1646B · 行动后复盘 AAR：四问、25/25/50 时间分配与绩效边界（正文见 `references/r1646B_行动后复盘AAR.md`；零丢失，保留路由不掉链）
diff --git "a/meta/ri-retrospective/references/r1646B_\350\241\214\345\212\250\345\220\216\345\244\215\347\233\230AAR.md" "b/meta/ri-retrospective/references/r1646B_\350\241\214\345\212\250\345\220\216\345\244\215\347\233\230AAR.md"
new file mode 100644
index 0000000..7ba70e1
--- /dev/null
+++ "b/meta/ri-retrospective/references/r1646B_\350\241\214\345\212\250\345\220\216\345\244\215\347\233\230AAR.md"
@@ -0,0 +1,56 @@
+# r1646B · 行动后复盘 AAR：四问、25/25/50 时间分配，结构化引导才转化为绩效（RI · 2026-12-27 实拉）
+
+> 定位：After-Action Review（AAR，行动后复盘）是任务/项目/演练结束时，由参与者用结构化问题对照目标与实际、寻找差异原因、把经验转成下一次可执行改进的团队学习流程（R4；R5；R3）。本条管日常任务与项目复盘的**标准四问、时间分配、主持规则与证据边界**。
+> 相邻分工：§r1644B Howie 八步/Etsy 引导式复盘管重大事故与复杂多主体事后调查；§r1642B SEA 管单一重大事件团队回顾；§r1636C Hot/Cold Debriefing 管医疗现场复盘；§r1638C PEARLS 管模拟教学复盘；§r1626B EMT 管错误管理培训；§r1646B 本条管通用 AAR 四问与绩效证据。
+
+## 一、标准流程与四问
+
+- **AAR 的四问（R5；R4）**：① What was supposed to happen?（目标/原计划/标准）② What actually happened?（事实/实际结果）③ Why were there differences?（原因/障碍）④ What can we do better next time?（保留什么、改进什么、行动项）；R5 版本：What did we set out to do? → What did we actually do? → Why was there a difference? → What are we going to do next time?
+- **时间预算（R5，David Garvin 记述美陆军用法）**：前两问占 **25%**，第三问占 **25%**，最后一问占 **50%**；不要只回顾过去，必须把一半时间用在下次行动/可持续改进；第四问可拆为“维持优势（sustain）”与“改进（improve）”。
+- **形式与举办时间（R4）**：正式 AAR 由组织/分部约 ≥4 小时、团队/办公室约 2 小时；非正式 AAR 短至 15 分钟但不能草率；一般应在事件后 1–2 周内、趁记忆鲜明时做（如条件允许可立即做）。正式 AAR 需要主持人、计时者、记录者，可邀请外部观察员；非正式由团队自己开。
+- **主持人规则（R4；R5）**：先给每人纸笔写下看法再讨论；问具体问题而非“大家有什么想法”；复述/归纳以确认理解；把讨论锚定事实，不让情绪或权威压过证据；每组员都发言；每个观察都连到建议，建议需具体可执行（谁/何时/如何验证）。
+- **AAR 不是审判（R5）**：无责、无“report cards”；军队规则明确 AAR 期间出的错误不事后惩罚（no reprisals）；领导者不能先定调，参与者应说约 **75%** 的时间；必须用对话而非讲座/辩论。
+- **起点与输出（R3；R4）**：可从一个“hot wash”到完整书面 AAR；核心是发现（findings）、建议（recommendations）、教训（lessons learned）与可推广做法，并进入实施/跟踪；没有行动闭环的 AAR 只是仪式。
+
+## 二、证据与效果边界
+
+- **Keiser & Arthur（2021，Journal of Applied Psychology 106(7):1007–1032）元分析（T4）**：61 项研究、107 个效应量（915 个团队 + 3,499 名个体）；AAR/debrief 对多类结果总体 **d = 0.79**；关键调节因素是**目标/标准对齐**（个体/团队一致）与**采用客观绩效回顾媒介**；自引导 + 团队对齐、自引导 + 客观媒介等条件更佳；高度结构化的收益在军事情境更明显，医疗情境与低结构化相当（存在交互，不是“越结构化永远越好”）。
+- **Tannenbaum & Cerasoli（2013，Human Factors 55(1):231–245）元分析（T5）**：46 个样本、N = 2,136；团队与个人、模拟与真实、医疗与非医疗均有提升，整体 **d = .67（约 25% 改善）**；提示需与后续实施/对齐及结构化引导配套。
+- **20 份真实 AAR 的元分析（R3，National Police Foundation 2020，COPS 出版）**：纳入 1999–2017 年 20 份重大事件 AAR（1 份国际案例作对照），汇集约 **700 条 findings/recommendations/lessons learned/promising practices**，归入 **13 个主题领域**；步骤包含界定范围、收集事实、分析发现、写建议并跟踪实施；说明 AAR 可正式可简（hot wash 到完整报告）。
+- **AI/软件同类实现（T11；T12）**：GitHub 检索 `after-action review` 76 仓、`after action review` 181 仓；高星同类 `coopersimson96/aar-loop`（129★，MIT）把四问写成 AI 会话结束的自省循环，并写 LESSONS.md/改进规则；`Ultra-Smashed/reflexion-skill`（10★）做类似复盘。它们可作为工作流借鉴，**不是疗效证据**。
+
+## 三、边界、反模式与证据限制
+
+- **AAR ≠ RCA/事故调查**：AAR 重点在团队学习与下一次行动，不替代重大事故的根因调查、证据保全或责任认定；复杂事故用 Howie/Etsy、SEA 或正式 RCA（相邻分工）。
+- **结构化要匹配情境**：元分析显示军事环境高结构化收益更明显，医疗情境与低结构化相近；不要因“流程更重”就期待更高效果；小团队可用非正式 AAR，但保留四问与全员发言。
+- **心理安全是前置条件**：若承认错误会被追责、领导控场或只许歌功颂德，参与者就会隐藏真实差异，AAR 退化为表演；必须有“no report cards/no reprisals”与主持人中立。
+- **效果不等于士气**：d=.79 是跨结果（学习/绩效/态度等）的合并效应，不能承诺每个任务都提升；Tannenbaum & Cerasoli 的 25% 也受研究设计/结果指标调节；应报自己的前后指标与行动闭环率。
+- **常见反模式**：只开 15 分钟“走过场”；前两问不复盘清楚就急着进入方案；领导垄断发言；只列“加强沟通/提高重视”等不可执行建议；无负责人/时限/验证；不完成 action item 还反复开 AAR。
+- **AI 任务注意**：绝不能拿模型的自我总结当“实际发生”；第二问必须用工具日志/测试结果/diff 等客观材料，第四问行动项要有 owner 与验证方式；与 §r1619B 团队反思、§r1644B Howie 区分使用。
+
+## 四、可用判据（开 AAR 的检查单）
+
+1. **触发**：任务/项目/演练/反复异常结束或达到检查点时开；紧急安全/重大事故先做事故处置与专项调查；AAR 不晚于事件后 1–2 周（最好立即）。
+2. **材料**：会前给四问与事实材料（时间线、日志、指标、交付物）；不预设立场；让每位参与者先独立写 3 分钟，再轮流说。
+3. **四问与时间**：先 25% 预期/实际，再 25% 差异原因，最后 50% 下一次行动；差异原因区分个人/流程/环境/工具，不只归因个人。
+4. **主持**：指定主持人（可外部）+记录者+计时者；开场立规则（无责、保密、每人发言、事实优先、不打断）；主持人计发言分布，让非领导发言占多数（R5 参考约 75%）。
+5. **输出**：Sustain（保持）/Improve（改进）/Try（试验）三栏；每项行动有 owner、截止时间、验证证据；把结果写入下一版 SOP/训练/提示词/代码并设复查日期。
+6. **验收**：行动闭环率、下次同类任务复发/偏差、参与者发言分布、是否引用客观证据；记录 AAR 有无改变至少一项工作决策。
+
+## 五、来源（2026-12-27 实拉；本组选中 R3/R4/R5/T4/T5/T11/T12/T18/T19）
+
+- R3 National Police Foundation (2020, updated 2025). *How to Conduct an After Action Review.* Washington, DC: COPS Office（3,477,252B，`36b1c8b76c80`）：https://portal.cops.usdoj.gov/resourcecenter/content.ashx/cops-w0878-pub.pdf
+- R4 Layland, Koehler & Simpson (2020). *After Action Review Guide.* National Comprehensive Center at Westat（976,515B，`9c8792c5c121`）：https://files.eric.ed.gov/fulltext/ED609070.pdf
+- R5 Garvin, D. A. (2000). *The U.S. Army's After Action Reviews: Seizing the Chance to Learn.* Learning in Action excerpt（130,896B，`ae4422942303`）：https://z8m9c9k2.rocketcdn.me/wp-content/uploads/2010/03/U.S.-Army-AARs-Jan10.pdf
+- T4 Keiser & Arthur (2021). *A meta-analysis of the effectiveness of the after-action review (or debrief) and factors that influence its effectiveness.* J Appl Psychol 106(7):1007–1032（OpenAlex 15,359B，`13ee6b95833f`）：https://api.openalex.org/works/https://doi.org/10.1037/apl0000821
+- T5 Tannenbaum & Cerasoli (2013). *Do Team and Individual Debriefs Enhance Performance? A Meta-Analysis.* Human Factors 55(1):231–245（OpenAlex 17,243B，`ad28ca0bc812`）：https://api.openalex.org/works/https://doi.org/10.1177/0018720812448394
+- T11 `coopersimson96/aar-loop`（129★，MIT）README（5,895B，`d43daf11f122`）：https://raw.githubusercontent.com/coopersimson96/aar-loop/main/README.md
+- T12 `Ultra-Smashed/reflexion-skill`（10★，MIT）README（5,184B，`046e3bf9d61c`）：https://raw.githubusercontent.com/Ultra-Smashed/reflexion-skill/main/README.md
+- 元数据交叉核验：Crossref T18（2,102B，`41e4d6def3b3`）https://api.crossref.org/works/10.1037/apl0000821；OpenAlex T4 摘要；OpenAlex T5 摘要；GitHub Search `after-action review`（76 仓，56,197B，`50f065184151`）与 `after action review`（181 仓，594,481B，`ed59dc9385ae`）。
+- 失败/弃用：R1 WHO IRIS PDF 链接仅返回 755B 页面（200 但非正文，弃用）；R2 Ontario 链接 404；R7–R10 等未返回可用正文（403/503/404），未采信。
+
+## 六、判重与落地
+
+- 写前全库（7,983 个文本文件；另扫近 3 日豆包 117 份/WB 10 份留痕）双键 `after-action review`＝0、`AAR 4 questions`＝0；旁查 `after action review`（无连字符）仅 1 处为思维模型卡提及，未成条；不把旧有 `SEA`/`Howie`/`Hot-Cold Debriefing`/`PEARLS` 计作本条。
+- **提升层**：工作流（任务结束四问复盘）／可复用 Skill（AAR 主持与行动闭环模板）。
+- **触发词**：after-action review、AAR、行动后复盘、行动后回顾、AAR 4 questions、sustain、improve、what was supposed to happen、what actually happened、why differences、next time、debrief、no report cards、学习复盘、行动闭环。
diff --git "a/module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md" "b/module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md"
index 313b027..b12d8c6 100644
--- "a/module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md"
+++ "b/module-memory/00_\346\212\200\350\203\275\345\210\206\347\261\273\346\200\273\350\241\250.md"
@@ -24,7 +24,7 @@
 ### EI 执行｜计划/约束/复用/验收（18 个主模块技能）
 
 - `engineering/agent-event-wiring` · 1.18.37 · 标签 EI
-- `engineering/ei-reliability` · 3.97.0 · 标签 EI,VI
+- `engineering/ei-reliability` · 3.98.0 · 标签 EI,VI
 - `engineering/execution-intelligence` · 1.12.0 · 标签 EI
 - `engineering/improve-codebase-architecture` · 1.12.2 · 标签 EI,TI
 - `engineering/to-tickets` · 1.3.1 · 标签 EI
@@ -58,13 +58,13 @@
 ### RI 复盘｜经验/根因/改进（3 个主模块技能）
 
 - `engineering/wb-debug-loop` · 1.471.16 · 标签 RI,TI
-- `meta/ri-retrospective` · 2.71.0 · 标签 RI,EI
+- `meta/ri-retrospective` · 2.72.0 · 标签 RI,EI
 - `research/citation-fabrication-guard` · 1.1.2 · 标签 RI,KI
 
 ### MI 记忆｜长期记忆治理（3 个主模块技能）
 
 - `meta/knowledge-governance` · 1.22.13 · 标签 MI,KI
-- `meta/mi-memory` · 1.19.0 · 标签 MI,AI
+- `meta/mi-memory` · 1.20.0 · 标签 MI,AI
 - `meta/personal-ai-os` · 3.5.2 · 标签 MI,AI
 
 ### KI 知识｜知识组织/检索/写作产出（31 个主模块技能）
diff --git a/module-memory/EI/MEMORY.md b/module-memory/EI/MEMORY.md
index 4078bab..d029c0d 100644
--- a/module-memory/EI/MEMORY.md
+++ b/module-memory/EI/MEMORY.md
@@ -189,3 +189,6 @@
 - ｜2026-12-27｜engineering/ei-reliability v3.97.0（r1644A）｜Kingman/VUT 队列近似：稳定 G/G/1 的 `E[Wq] ≈ ((Ca²+Ce²)/2)×(ρ/(1−ρ))×te`；M/M/1 时精确，ρ=0.8 得 Lq=3.2/L=4；L=ρ/(1−ρ) 在 .90/.95/.99 为 9/19/99；V=变异、U=利用因子、T=有效时间｜证据：WSC 2015 Babin/Greenwood + WMU 讲义 + EngineersUniverse；落 §r1644A 独点1
 - ｜2026-12-27｜engineering/ei-reliability v3.97.0（r1644A）｜边界：稳定/单台或可聚合/ρ<1/有限矩；ρ>0.65 重交通最准；te 必含故障/换型/返工/中断；ρ≥1 分母失效，队列按 Bc=μ−λ 线性增长，ρ=1 后无法自愈；多服务台/有限缓冲/优先级/阻塞/返工回路/共享资源需专门近似或仿真；零变异能力失衡也积压｜证据：PPI Beyond Variability；落 §r1644A 独点2
 - ｜2026-12-27｜engineering/ei-reliability v3.97.0（r1644A）｜判据=用事件时间戳量 ρ/Ca²/Ce²/有效 te，先判稳定；先保 slack、再降到达/服务变异（限流/削峰/标准化/减故障返工/WIP cap）、最后加容量；只承诺均值不承诺 p95；反模式=把 ρ 推 1 当效率/用纯触摸时间/套 M/M/1 到有限或优先级队列/忽略 burstiness；agent 队列同用｜证据：同上 + E4；落 §r1644A 独点3
+- ｜2026-12-27｜engineering/ei-reliability v3.98.0（r1646A）｜ROC 把故障当常态：A=MTTF/(MTTF+MTTR)，优化 MTTR 而非只涨 MTTF；六技术=恢复实验/在线诊断/分区/可逆撤销/纵深防御/冗余+fail-fast；microreboot 分离进程恢复与数据恢复，前提供组件隔离、无状态或状态外置 crash-safe 事务存储、资源走平台、调用重试幂等｜证据：USENIX OSDI2004 + UC Berkeley TR + IEEE Computer 2004 + arXiv cs/0406005/0403007；落 §r1646A 独点1
+- ｜2026-12-27｜engineering/ei-reliability v3.98.0（r1646A）｜OSDI 2004 原型：单 EJB 微重启 411–601ms vs 全应用 7,699ms vs JVM/JBoss 19,083ms；8 节点集群 162 vs 2,280 失败请求；端到端失败请求 −65%、感知停机 −78%；稳态吞吐损失 <1%；会话外置吞吐降 <2% 且延迟不可感知｜证据：E1 Table3/§5 + E2 摘要 + E3 摘要 + E5；落 §r1646A 独点2
+- ｜2026-12-27｜engineering/ei-reliability v3.98.0（r1646A）｜判据＝先拆 MTTR（组件→进程→整机 failover）并设每级阈值/升级次数/总超时；核对数据一致性、外部资源回收、失败请求/升级率/复发率；边界=修不了 JVM/下层故障、跨组件非原子共享状态、长流程；反模式=全量重启当第一反应、状态不外置直接套、恢复快当不丢数据｜证据：E1/E4/E5；落 §r1646A 独点3
diff --git a/module-memory/MI/MEMORY.md b/module-memory/MI/MEMORY.md
index 89f1fb3..fe5e3ef 100644
--- a/module-memory/MI/MEMORY.md
+++ b/module-memory/MI/MEMORY.md
@@ -308,3 +308,6 @@
 - ｜2026-12-27｜meta/mi-memory v1.19.0（r1644C）｜meta-d′=与观察到的 type-2 ROC 最大似然拟合的“理想 type-1 SDT 观察者”d′，与 d′ 同尺度（理想时相等）；M-ratio=meta-d′/d′（1=理想，0.7=70% 效率、约 30% 证据丢失）；d′ 很小时比值不稳，改用 M-diff=meta-d′−d′ 或 log 比值；raw confidence–accuracy/phi/gamma 受 bias 污染，一次自评拆不开 bias/sensitivity/efficiency｜证据：Maniscalco & Lau 2012 + Fleming & Lau 2014；落 §r1644C 独点1
 - ｜2026-12-27｜meta/mi-memory v1.19.0（r1644C）｜Maniscalco & Lau 2012：27 人空间 2IFC，平均 d′=1.78、meta-d′=1.37（t(26)=3.0, p=.006）、M-ratio=.77、r=.68；HMeta-d（MATLAB/JAGS，须 JAGS 3.4.0）deprecated；推荐 hmetad（R/brms/Stan，多层+试次级+response-specific+meta-Δ，M-ratio 默认 log link）；Python 用 metadpy（MLE+PyMC NUTS）；注意模型可辨识性/收敛诊断｜证据：M1/M2/hmetad 教程 + hmetad/hmetad history + metadpy README；落 §r1644C 独点2
 - ｜2026-12-27｜meta/mi-memory v1.19.0（r1644C）｜判据=逐试次正确性+至少 2–3 级信心；先报 d′/c 再报 meta-d′/M-ratio（附区间），d′≈0 时不拿比值做组统计；小样本用层级贝叶斯并查 Rhat/ESS；反模式=拿平均信心或一次自评当元认知/忽略 bias/把 meta-d′ 当意识真值；AI 记忆评测分开验收“记得”与“知道自己记得”，M-ratio 低时加检索/核验而非堆 prompt｜证据：Fleming & Lau 2014 + hmetad 论文；落 §r1644C 独点3
+- ｜2026-12-27｜meta/mi-memory v1.20.0（r1646C）｜drawing effect=把待记词/概念自己画出来优于书写/想象/看图片/列语义特征/描摹；Wammes 2016 七实验排除深加工、视觉意象、图片优势，限时/长列表仍有效（M2：短至4s也有效）；机制=语义/视觉/运动多成分整合，转述在定义材料上可相当｜证据：QJEP 69(9) + Current Directions 2018；落 §r1646C 独点1
+- ｜2026-12-27｜meta/mi-memory v1.20.0（r1646C）｜M4 元分析 65 文献/110 效应量/7,921 人：总体 d=.65，老年>其他年龄、简单词>复杂文本、有训练>最少指导、手指屏绘>笔/鼠标；T7 反例 n=91 术语+定义纯列三组无差异；T8 代价：画图提高 hits 也提高 DRM 关键诱饵假报（vs 列特征假报更低）｜证据：心理发展与教育 40(1) + Empirical Studies of the Arts + QJEP 73(2)；落 §r1646C 独点2
+- ｜2026-12-27｜meta/mi-memory v1.20.0（r1646C）｜判据＝离散词/短概念用4–60s自画草图（不评画技、不拿看现成图替代），复杂文本以转述/讲解为主；验收同时看延迟自由回忆与再认辨别（hits与false alarm分报）；反模式=无条件 drawing effect、只测即时记忆、把人类效应直接套到 AI 权重｜证据：T6/M2/T8/M4/T7；落 §r1646C 独点3
diff --git a/module-memory/RI/MEMORY.md b/module-memory/RI/MEMORY.md
index a8aa2c8..0658138 100644
--- a/module-memory/RI/MEMORY.md
+++ b/module-memory/RI/MEMORY.md
@@ -303,3 +303,6 @@
 - ｜2026-12-27｜meta/ri-retrospective v2.71.0（r1644B）｜Howie（Maguire/Jones/Huerta Granda，Jeli→PagerDuty）八步：Assign→Identify→Analyze→Interview→Calibrate→Meet→Report→Distribute，是可按严重度/成熟度裁剪的工具箱；Performance Improvement=Error Reduction+Insight Generation；blame-aware 替代 blameless；会前 calibration document（interim findings）给参与者校正；会中只优先谈 2–5 个主题；action items meeting 与 learning review 分离；基础标签 narrative/participant follow-up｜证据：Howie PDF + PagerDuty/Jeli Howie Guide；落 §r1644B 独点1
 - ｜2026-12-27｜meta/ri-retrospective v2.71.0（r1644B）｜Allspaw《The Infinite Hows》四步：先请故事且不先回放记录刷新记忆→复述确认→标关键节点→逐节点重建当事人所见/预期/选项/求助；Etsy 指南：中立外部 facilitator+co-facilitator+note-taker、邀请时间线全员、时间线由最接近事件者先建、开场 HOW not WHY、追求 descriptions 非 explanations；成功指标=至少 1 人学到会改变未来工作的事 + 至少一半愿再参加｜证据：Kitchen Soap + Etsy Debriefing Facilitation Guide；落 §r1644B 独点2
 - ｜2026-12-27｜meta/ri-retrospective v2.71.0（r1644B）｜判据=单一可核实机制用 §r831B 5 Whys，多主体/信息不全/重复事件用 Howie+Etsy；小事件可合并访谈/校准/会但保留会前时间线+邀请全员+开场规则+2–5 主题+行动分账；反模式=blame-aware 当口号/会上日志突袭/修复项占满学习会/缺 note-taker；AI 任务按调用时间线重建关键节点并把学习与修复分开｜证据：Howie Appendix A + R8/R19；落 §r1644B 独点3
+- ｜2026-12-27｜meta/ri-retrospective v2.72.0（r1646B）｜AAR 四问＝预期/实际/差异原因/下次怎么办；美陆军时间预算 25%/25%/50%；参与者发言约 75%，无责（no report cards/no reprisals）、主持人不主导；正式组织级≥4h、团队约2h、非正式可15min，但宜事件后1–2周内且不可草率｜证据：Garvin 2000 摘录 + National Comprehensive Center AAR Guide；落 §r1646B 独点1
+- ｜2026-12-27｜meta/ri-retrospective v2.72.0（r1646B）｜Keiser & Arthur 2021：61 研究/107 d、915 团队+3,499 人，总体 d=.79；对齐目标/结果与客观绩效回放是调节因素，自引导+团队对齐/客观媒体更佳；军事高结构更优、医疗高/低相当；Tannenbaum & Cerasoli 2013：46 样本/N=2,136，debrief d=.67≈25%提升；NPF 20 份 AAR≈700 条发现/13 主题｜证据：JAP 106(7) + Human Factors 55(1) + COPS PDF；落 §r1646B 独点2
+- ｜2026-12-27｜meta/ri-retrospective v2.72.0（r1646B）｜判据＝先25%还原预期vs实际事实、再25%找差异、最后50%产 sustain/improve 行动项（owner+时限+验证）；会前发材料并先独立写；中立主持人+计时/记录；AI 任务用日志/diff 当实际不拿模型自述；边界=不替代重大事故 RCA，无心理安全/无行动闭环即仪式｜证据：R3/R4/R5 + T4/T5/T11/T12；落 §r1646B 独点3
-- 
2.34.1


```
